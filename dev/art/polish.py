"""Из чего сделана вещь: помечает у героев и снаряжения металл и глянец, дальше их рисует шейдер (EmberMetal и EmberGloss в EmberCommon.cginc).
Пометка живёт в альфе вершины рядом с полной единицей: 250 металл, 251 глянец (кожа, рог, лак, камни, глаза). Свечения она не даёт.
Металл узнаётся по цвету треугольника: золото и медь по оттенку, сталь по холодному серому. Волосы, бороды, ткань и мех тех же
цветов отсеиваются по костям и по списку BUT у каждого героя."""
import numpy as np,colorsys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
METAL,GLOSS=5.2/255,4.2/255
def hsv(c):
    c=np.clip(c,0,1);M=c.max(1);d=M-c.min(1);s=d/np.maximum(M,1e-6);r,g,b=c.T;q=np.maximum(d,1e-6)
    h=np.where(M==r,((g-b)/q)%6,np.where(M==g,(b-r)/q+2,(r-g)/q+4))*60;return h,s,M
def tint(m): return m.fc if m.cc is None else np.where(np.isnan(m.cc[:,:1,0]),m.fc,np.nan_to_num(m.cc).mean(1))
def parts(m):
    """номер связного куска у каждого треугольника"""
    n=len(m.v);f=m.f;g=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),(n,n));return connected_components(g,False)[1][f[:,0]]
def area(m): f=m.f;v=m.v;return np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2
HAIR={'Head','Tail1','Tail2','Tail3','Mouth','Lids','Neck'}
STEELY={'grom','klyk','voron','mara','vikhr'}                       # у кого серое и холодное бывает сталью
def BUT(who,bone,y,n,c,share):
    """куски цвета металла, которые не металл: шарфы, волосы, мех, птица на плече"""
    if bone in('Chest','Shoulder.L','Shoulder.R') and n>=300 and who in('iskra','voron','sever','lisa','klyk'): return True   # вязаный шарф, меховой ворот
    if who=='veresk' and bone in HAIR: return True
    return False
def look(m,rig,who='',kind='hero',steel=None,leather=True):
    """ставит пометки; kind: hero тело, hat убор, star звёздная часть, gear вещь"""
    f=m.f;c=tint(m);h,s,v=hsv(c);em=m.em.reshape(len(f),-1).max(1);dull=em<.012;A=area(m);L=parts(m);bone=np.array(rig.names)[m.w[f[:,0]].argmax(1)] if m.w.shape[1]<=len(rig.names) else np.repeat('',len(f))
    gold=dull&(h>32)&(h<53)&(s>.60)&(v>.55);cold=dull&(((s<.34)&(h>195)&(h<265))|(s<.05))&(v>.27)
    if steel is None: steel=who in STEELY or kind=='gear'
    if not steel or who in('slab','tomb','shell','bearhood','hornskull','fang'): cold[:]=False       # каменный щит, плита, кость и мех не блестят
    hide=dull&leather&(h>=0)&(h<36)&(s>.30)&(s<.80)&(v>.13)&(v<.52)&~np.isin(bone,list(HAIR)+['Cape1','Cape2','Cape3'])
    low=np.isin(bone,['Torso','Abdomen','Hips','LowerLeg.L','LowerLeg.R','Foot.L','Foot.R'])
    hide|=dull&leather&low&(h>8)&(h<33)&(s>.45)&(s<.88)&(v>.13)&(v<.76)
    n=np.bincount(L);y=np.bincount(L,m.v[f].mean(1)[:,1])/n;T=np.bincount(L,A)
    for q,mark in((gold,'g'),(cold,'s')):
        S=np.bincount(L,A*q,minlength=len(n))/np.maximum(T,1e-12)
        for l in np.unique(L[q]):
            I=L==l;b=bone[I][0];hot=A[I&q].sum()
            if BUT(who,b,y[l],n[l],c[I&q].mean(0),S[l]): q[I]=False;continue
            if mark=='s':
                if b in HAIR and kind in('hero','under') : q[I]=False
                elif S[l]<.40 and kind!='gear': q[I]=False                             # серый кусочек ткани или меха
                elif who=='voron' and b.startswith('Shoulder'): q[I]=False              # ворон на плече
                elif who=='klyk' and not(b.startswith('Wrist') or b.startswith('Limb') or b=='Nock'): q[I]=False
                elif who=='mara' and b in('UpperLeg.L','UpperLeg.R','Body','Cape1','Cape2','Cape3','Hips'): q[I]=False
    if who=='bulat' and kind!='gear':                                                  # алые латы и чешуя: крашеный металл
        cold|=dull&((h<16)|(h>345))&(s>.6)&(v>.35)&~np.isin(bone,['Cape1','Cape2','Cape3','Body'])
    if who in('iskra','voron','vikhr','grom') and kind!='gear':                         # синяя эмаль на наплечниках и наручах
        cold|=dull&(h>198)&(h<246)&(s>.40)&(v>.24)&np.isin(bone,['Shoulder.L','Shoulder.R']+(['LowerArm.L','LowerArm.R'] if who=='iskra' else []))&~((who=='voron')&(y[L]>1.55))
    if who=='sever' and kind!='gear':                                                  # ледяной доспех: светлый лёд отражает как металл
        ice=dull&(h>175)&(h<215)&(s>.06)&(s<.62)&(v>.62)&~np.isin(bone,['Cape1','Cape2','Cape3','Body','UpperLeg.L','UpperLeg.R']);k=np.bincount(L,A*ice,minlength=len(n))/np.maximum(T,1e-12)
        cold|=ice&(k[L]>.5)&~((n[L]>=250)&np.isin(bone,['Chest'])) if kind!='hero' else ice&(k[L]>.5)&~np.isin(bone,['Head','Tail1','Tail2','Mouth','Lids','Neck'])&~((n[L]>=250)&np.isin(bone,['Chest']))
    metal=gold|cold;hide&=~metal
    for l in np.unique(L[dull&~metal]):                                                # камни, бусины и глаза
        I=L==l
        if n[l]<=90 and T[l]<62e-4 and ((np.median(s[I])>.42 and 75<np.median(h[I])<300 and np.median(v[I])>.5) or (n[l]==60 and abs(y[l]-1.72)<.03 and bone[I][0]=='Head')): hide|=I&dull&~metal
    e=m.em if m.em.ndim>1 else np.repeat(m.em[:,None],3,1);e=e.copy();e[hide]=GLOSS;e[metal]=METAL;m.em=e if m.em.ndim>1 else e[:,0];return m
