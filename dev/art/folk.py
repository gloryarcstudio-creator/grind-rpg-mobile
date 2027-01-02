"""Жители у очагов: лесник Мирон, дозорная Рада, рудокоп Марта, следопыт Тойво, караванщица Зарина и кузнец Кузьма.
Лица из исходных моделей (Quaternius), тела из body.py, наряды в smocks.py, волосы и бороды в kin.py, шапки, инструмент и поклажа отлиты в settlers.py. folk.py [имена] собирает только нужных."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from desert import *
import smocks,kin,settlers,capes
def fur(H,c,rx,rz,bone,cols,n=13,r=.055,wob=.02,tris=460,seed=1):
    """меховой валик кольцом"""
    m=sculpt(H,[ell((c[0]+rx*np.cos(q),c[1]+wob*np.sin(q*4),c[2]+rz*np.sin(q)),(r*1.12,r*.95,r*1.05),cols[i%len(cols)],bone,k=.022) for i,q in enumerate(np.linspace(0,2*np.pi,n+1)[:-1])],.017,tris,noise=.007,nf=26,seed=seed)
    return ruff(H,m,L=r*1.35,gap=.5,seed=seed)
def beard(H,c1,c2,L=.24,w=.085,mus=None):
    """борода из прядей: рот и нос остаются видны"""
    mus=mus or c2;o=[ell((0,1.566,.062),(w*1.10,.050,.060),c1,'Head',k=.03)]
    for s in(-1,1): o+=[ell((s*.088,1.615,.040),(.024,.055,.042),c1,'Head',k=.025),cone((s*.062,1.560,.082),(s*.072,1.575-L*.58,.120),.040,.012,c2,'Head',k=.022),cone((s*.028,1.550,.100),(s*.034,1.565-L*.86,.142),.044,.012,c1,'Head',k=.022),cone((s*.006,1.634,.126),(s*.080,1.600,.108),.017,.008,mus,'Head',k=.010)]
    return beardy(H,sculpt(H,o+[cone((0,1.550,.104),(-.008,1.565-L,.150),.046,.012,c2,'Head',k=.022)],.0125,680),(c1,c2,mus),L=.4*L+.02)
def sleeves(m,skin,col,hand,x=.590):
    """голые руки исходной модели красит в рукав, кисти в перчатку"""
    c=np.abs(m.v[m.f].mean(1)[:,0]);k=(np.abs(m.fc-hexc(skin)).sum(1)<1e-3)&(c>.17);m.fc[k&(c<x)]=hexc(col);m.fc[k&(c>=x)]=hexc(hand);return m
def cuffs(H,col,trim,r=.05): return [rod(H,[V(s*.36,1.433,.01),V(s*.45,1.425,.018),V(s*.545,1.41,.032),V(s*.56,1.408,.034)],[r*.92,r*1.12,r*1.34,r*1.25],[col,col,trim],'LowerArm'+sd,9,crease=24) for sd,s in(('.L',1),('.R',-1))]
def apron(H,ap,edge,trim,back,wide=1.,out=0.):
    """кожаный фартук на груди и бёдрах; out — насколько низ отходит вперёд, чтобы лечь поверх юбки"""
    v=[];f=[];fc=[];rows=((1.36,.080,.152),(1.24,.105,.150),(1.10,.125,.146),(1.02,.140,.146),(.86,.150,.172),(.70,.155,.190),(.56,.145,.198))
    for y_,w_,z_ in rows:
        for t in np.linspace(-1,1,5): v.append((t*w_*wide,y_,z_*wide-.030*t*t+out*min(1,max(0,(1.10-y_)/.24))))
    for r in range(len(rows)-1):
        for c_ in range(4): a_=r*5+c_;f+=[[a_,a_+5,a_+6],[a_,a_+6,a_+1]];fc+=[hexc(trim if r==len(rows)-2 else ap if c_ in(1,2) else edge)]*2
    v=np.array(v);f=np.array(f);nn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if nn[2]>0 else f[:,::-1];k_=len(v);v2=np.vstack([v,v-[0,0,.012]]);W=np.zeros((len(v2),len(H.names)));yy=v2[:,1]
    up=np.clip((yy-1.02)/.3,0,1);lo=np.clip((1.02-yy)/.45,0,1)*.62;W[:,H.i('Chest')]=up*.6;W[:,H.i('Torso')]=up*.4;W[:,H.i('Hips')]=(1-up)*(1-lo);mid=1/(1+np.exp(-v2[:,0]*22));W[:,H.i('UpperLeg.L')]=(1-up)*lo*mid;W[:,H.i('UpperLeg.R')]=(1-up)*lo*(1-mid)
    return M(v2,np.vstack([f,f[:,::-1]+k_]),np.array(fc+[hexc(back)]*len(fc)),W/W.sum(1,keepdims=True),None,55)
def lantern(H,c,b,k=1.,glow=0xFFC45A):
    """фонарь висит под точкой c"""
    c=V(*c);I=0x3A3238;o=[rod(H,[c,c-V(0,.05*k,0)],[.006,.006],I,b,5)]
    o.append(loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.05,.012),(.075,.055),(.088,.058))],[0xB9822F,0x8A5E22],b,crease=15));g=loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.09,.040),(.13,.046),(.18,.040))],glow,b,crease=15);g.em[:]=1;o.append(g)
    for i in range(6): a=i*np.pi/3;d=V(np.cos(a),0,np.sin(a));o.append(rod(H,[c-V(0,.086*k,0)+d*.05*k,c-V(0,.186*k,0)+d*.05*k],[.006*k,.006*k],I,b,4))
    o.append(loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.182,.056),(.196,.060),(.206,.040))],[0x8A5E22,I],b,crease=15));return o
def miron(H,S):
    a=S['a'];dk=0x46532B;fe=0x9A6A40
    b=smocks.miron(H)
    hd=kin.head(H,'miron')
    settlers.put(capes.mantle,H,dk,fe,0x262B18,bot=.50,w0=.16,w1=.29,jag=.09,wrap=.10,z1=-.33,seed=21,cord=0xD9A441,dots=0xE8C070,tris=2400)
    settlers.dress('miron',H,b)
    return M.join([b,hd]),springs(True)
def rada(H,S):
    h=S['h'];bl=0x2F5F8A;hair=0x5A2C1C;sk=0xF5C09A
    b=smocks.rada(H)
    hd=kin.head(H,'rada')
    settlers.put(capes.mantle,H,bl,0xDCE4EC,0x1B3850,bot=.44,w0=.18,w1=.31,jag=.07,seed=23,cord=0xE0B04A,dots=0xE0B04A,tris=2400)
    settlers.dress('rada',H,b)
    return M.join([b,hd]),springs(True,True,.16)
def marta(H,S):
    h=S['h'];ye=0xF2B632;sk=0xE8AE84;hair=0xC4602E
    b=smocks.marta(H)
    hd=kin.head(H,'marta')
    settlers.dress('marta',H,b)
    return M.join([b,hd]),springs(False)
def toivo(H,S):
    a=S['a'];co=0x9A5E38;fu=[0xEDE6DA,0xD8CDBC,0xF7F3EB];sk=0xF2BE98;hr=0xC27A38
    b=smocks.toivo(H)
    hd=kin.head(H,'toivo')
    coat=skirt(H,co,0xEDE6DA,top=1.05,bot=.44,r0=.178,r1=.295,n=18,rows=5,seed=9,dz=.88,inner=0x4A3224,front=.06)
    a_=np.linspace(0,2*np.pi,37);hm=rod(H,[V(.292*np.cos(q),.452,.258*np.sin(q)) for q in a_],[.036]*37,0xDDD0BC,'Hips',8);k_=np.clip(.5+hm.v[:,0]*5,0,1);hm.w[:]=0;hm.w[:,H.i('UpperLeg.L')]=k_;hm.w[:,H.i('UpperLeg.R')]=1-k_
    settlers.put(settlers.pelted,H,hm,.080,(0xF6F0E4,0xDDD0BC,0xFFFBF2),lambda b,p,q:V(p[0]*2,-1.,p[2]*2)+q*.35,seed=6)
    settlers.dress('toivo',H,b)
    return M.join([b,hd,coat,belt(H,1.04,.190,0xC23B2E,GOLD,dz=.84,h=.036)[:1]]),springs(False)
def zarina(H,S):
    h=S['h'];pk=0xB8336A;cr=0xF6EAD0;tq=0x1FA39C;sk=0xB07248;hair=0x2A1A1E
    b=smocks.zarina(H)
    hd=kin.head(H,'zarina')
    sk1=skirt(H,tq,GOLD,top=1.03,bot=.16,r0=.146,r1=.325,n=18,rows=6,seed=12,dz=.88,inner=0x0E4F4C);sk2=skirt(H,cr,pk,top=1.04,bot=.62,r0=.152,r1=.268,n=16,rows=3,seed=13,dz=.88,inner=0xB8A982,front=-.10)
    rl=[]
    for s in(-1,1): rl.append(rod(H,[V(s*.125,1.462,.045),V(s*.128,1.492,.0),V(s*.125,1.44,-.13),V(s*.125,1.36,-.29),V(s*.125,1.12,-.27),V(s*.110,1.05,-.10)],[.014]*6,0x6B3A24,'Chest',5))
    settlers.dress('zarina',H,b)
    return M.join([b,hd,sk2,sk1,rl]),springs(False,True,.18)
def kuzma(H,S):
    """кузнец у подножия огненной горы: чёрная борода, повязка, фартук, клещи с раскалённой заготовкой и молот на поясе"""
    a=S['a'];sk=0xD9986A;hr=0x3A2E30
    b=smocks.kuzma(H)
    hd=kin.head(H,'kuzma')
    settlers.dress('kuzma',H,b)
    return M.join([b,hd]),springs(False)
SD_=(('.L',1),('.R',-1))
def finish(H,m):
    """отлитые вещи (settlers.py) несут свой свет и блеск: рельеф лепится только на теле, одежде и волосах"""
    L=[relief(headscale(H,m))];L[0].calm=1.
    for x in settlers.pour(): headscale(H,x);L.append(x)
    cv=np.concatenate([np.full(len(x.v),x.calm) for x in L]);q=M.join(L);q.cv=cv;return q
LIGHT=.40          # сила тени по вершинам: при обычных .55 лица и одежда жителей серели (версия 410)
def one(n): H,S=load();m,s=globals()[n](H,S);return n,write_model(f"{os.environ.get('OUT','out')}/folk_{n}.bytes",H,finish(H,m),'human',2.0,s,LIGHT)
if __name__=='__main__':
    L=sys.argv[1:] or ['miron','rada','marta','toivo','zarina','kuzma']
    with ProcessPoolExecutor(2) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
