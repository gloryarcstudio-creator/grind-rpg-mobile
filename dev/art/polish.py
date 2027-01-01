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
FOES=set('skeleton bonearcher bonemage graveguard butcher necro imp imp_archer frost bandit robber hunter chief brute bowman raider goblin rider zealot pyro smith tomb stoker titan djinn king'.split())
# крашеная ткань, камень и кость холодного серого цвета: у этих врагов такие цвета не сталь
CLOTH=dict(bowman=(0x64708A,0x4C566C,0x40404E),raider=(0x3E4658,0x3E6288,0x2C4766),chief=(0x3A3034,),robber=(0x3E5C9C,),hunter=(0x3E5C9C,0x3A4E80,0x232E4C),zealot=(0x453E50,0x322C3C,0x2A2026,0x2A2226),pyro=(0x36323E,),butcher=(0x3E3A44,),
  graveguard=(0x767A80,0x9A9E9E,0x565C70,0xB9BCC6),frost=(0x2A4270,0x1B2C4E,0x26365C,0x22355A,0x1B2F57,0x3A5F9C,0x7FAEDA,0x4A78AA,0xA9D2F0,0x2C4266,0xDDF1FF,0xEAF2FA,0xC6D8E8),imp=(0x5A5660,0x3E3A44),imp_archer=(0x5A5660,0x3E3A44))
ALSO=dict(graveguard=(0xA05A38,0x6E3426),goblin=(0xC98A32,0xB4732A),frost=(0x4E9FD4,0xBCE4F8,0x9FDCF8),stoker=(0xC8743A,))      # медь, старая бронза и лёд клинка: тоже отражают
NOGOLD=dict(pyro=('Head',),bowman=('Head',),robber=('Head','Chest','Torso'))                                    # жёлтая ткань, перья, листья
NOSTEEL=dict(zealot=('Body','UpperLeg.L','UpperLeg.R','LowerLeg.L','LowerLeg.R'),hunter=('Chest','Head','LowerLeg.L','LowerLeg.R'),robber=('Chest','Head'),bowman=('Body','UpperLeg.L','UpperLeg.R','LowerLeg.L','LowerLeg.R'),raider=('Chest','LowerLeg.L','LowerLeg.R'))
RAG=('Body','UpperLeg.L','UpperLeg.R')                                                                          # истлевшие подолы погоста матовые
STONE={'golem','titan','imp','imp_archer','djinn','king'}            # каменная и рогатая шкура: блестит только золото
def like(c,q,far=.035):
    """тот же цвет, только светлее или темнее"""
    q=np.array([(q>>16)&255,(q>>8)&255,q&255])/255.;return np.abs(c/np.maximum(c.max(1),1e-6)[:,None]-q/q.max()).max(1)<far
def BUT(who,bone,y,n,c,share):
    """куски цвета металла, которые не металл: шарфы, волосы, мех, птица на плече"""
    if bone in('Chest','Shoulder.L','Shoulder.R') and n>=300 and who in('iskra','voron','sever','lisa','klyk'): return True   # вязаный шарф, меховой ворот
    if who=='veresk' and bone in HAIR: return True
    return False
def look(m,rig,who='',kind='hero',steel=None,leather=True):
    """ставит пометки; kind: hero тело, hat убор, star звёздная часть, gear вещь"""
    f=m.f;c=tint(m);h,s,v=hsv(c);em=m.em.reshape(len(f),-1).max(1);dull=em<.012;A=area(m);L=parts(m);bone=np.array(rig.names)[m.w[f[:,0]].argmax(1)] if m.w.shape[1]<=len(rig.names) else np.repeat('',len(f))
    gold=dull&(h>32)&(h<53)&(s>.60)&(v>.55);cold=dull&(((s<.34)&(h>195)&(h<265))|(s<.05))&(v>.27)
    foe=kind=='foe'
    if who=='voron' and kind=='hero': gold&=~(like(c,0xE0A92E,.045)|like(c,0xD9A02C,.03))          # жёлтый шарф и отвороты
    if who=='iskra' and kind=='hero': gold&=~like(c,0xE2AE2E,.045)           # горчичный шарф: ткань, а не золото
    if steel is None: steel=who in STEELY or kind=='gear' or foe and who not in STONE
    if foe:
        cold|=dull&(s<.10)&(v>.27)&(v<.86)&(h>0)&steel&(who not in('tomb',))
        for q in CLOTH.get(who,()): cold&=~like(c,q)
        gold&=~np.isin(bone,NOGOLD.get(who,()));cold&=~np.isin(bone,NOSTEEL.get(who,()))
        for q in ALSO.get(who,()): cold|=dull&like(c,q,.05)
        if who in STONE: leather=False;hide=np.zeros(len(f),bool)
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
                elif foe: q[I]=q[I] if S[l]>.25 else False
                elif S[l]<.40 and kind!='gear': q[I]=False                             # серый кусочек ткани или меха
                elif who=='voron' and b.startswith('Shoulder'): q[I]=False              # ворон на плече
                elif who=='klyk' and not(b.startswith('Wrist') or b.startswith('Limb') or b=='Nock'): q[I]=False
                elif who=='mara' and b in('UpperLeg.L','UpperLeg.R','Body','Cape1','Cape2','Cape3','Hips'): q[I]=False
    if who=='bulat' and kind!='gear':                                                  # алые латы и чешуя: крашеный металл
        cold|=dull&((h<16)|(h>345))&(s>.6)&(v>.35)&~np.isin(bone,['Cape1','Cape2','Cape3','Body'])
    if who in('iskra','voron','vikhr','grom') and kind!='gear':                         # синяя эмаль на наплечниках и наручах
        cold|=dull&(h>198)&(h<246)&(s>.40)&(v>.24)&np.isin(bone,['Shoulder.L','Shoulder.R']+(['LowerArm.L','LowerArm.R'] if who=='iskra' and kind=='star' else []))&~((who=='voron')&(y[L]>1.55))
    if who in('sever','frost') and kind!='gear':                                                  # ледяной доспех: светлый лёд отражает как металл, а клоки меха (по 18 треугольников) нет
        ice=dull&(h>175)&(h<215)&(s>.06)&(s<.62)&(v>.62)&~((n[L]==18)&(bone=='Chest'))&~np.isin(bone,['Cape1','Cape2','Cape3','Body','UpperLeg.L','UpperLeg.R']);k=np.bincount(L,A*ice,minlength=len(n))/np.maximum(T,1e-12)
        cold|=ice&(k[L]>.5)&~((n[L]>=250)&np.isin(bone,['Chest'])) if kind not in('hero','foe') else ice&(k[L]>.5)&~np.isin(bone,['Head','Tail1','Tail2','Mouth','Lids','Neck'])&~((n[L]>=250)&np.isin(bone,['Chest']))
    if foe and who in('skeleton','bonearcher','graveguard','bonemage','necro'): hide&=~np.isin(bone,RAG)
    if who=='frost': cold&=~(np.isin(bone,['LowerArm.L','LowerArm.R'])&(v>.80)&(s<.22))                # меховая опушка рукавов
    metal=gold|cold;hide&=~metal
    for l in np.unique(L[dull&~metal]):                                                # камни, бусины и глаза
        I=L==l
        if n[l]<=90 and T[l]<62e-4 and ((np.median(s[I])>.42 and 75<np.median(h[I])<300 and np.median(v[I])>.5) or (n[l]==60 and abs(y[l]-1.72)<.03 and bone[I][0]=='Head')): hide|=I&dull&~metal
    e=m.em if m.em.ndim>1 else np.repeat(m.em[:,None],3,1);e=e.copy();e[hide]=GLOSS;e[metal]=METAL;m.em=e if m.em.ndim>1 else e[:,0];return m
