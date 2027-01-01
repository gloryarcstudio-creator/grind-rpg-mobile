"""Лисьи хвосты Лисы (версия 395): свой, два за третью звезду и шесть за пятую.
Хвост это пышный объём и длинные пряди поверх него: они бегут вдоль хвоста ярусами, прижаты к меху и только концами отходят наружу. Рыжие пряди заходят на белый кончик, поэтому граница рваная.
Короткие клоки рядами пробовали: хвост становился похож на шишку. Волоски вдоль хвоста рисует kit.py по осям из LOG."""
import numpy as np
from scipy.interpolate import CubicSpline
from sculpt import M,wrow
from kiln import rgb
unit=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
LOG=[]
RED=dict(body=(0xA84410,0xDC6A1E,0xF49A44),tip=(0xD8C0A0,0xF2E6D2,0xFFFAEE));GOLD_=dict(body=(0xBC5A14,0xEA8426,0xFFB050),tip=(0xE4CFAE,0xF6EAD6,0xFFFBF2))
SH=((0,.55),(.14,.92),(.32,1.06),(.52,1.02),(.70,.80),(.85,.48))
def tail(r,bone,P,R,cols=RED,seed=1,n=9,tiers=((.02,.26),(.12,.27),(.22,.28),(.32,.28),(.42,.27),(.52,.25)),whites=((.60,.22),(.70,.20),(.78,.18)),tip=.66):
    """P: точки оси хвоста от корня к кончику (3D), R: полуширина в этих точках, tiers: ярусы рыжих прядей (где начинаются и какой длины, в долях хвоста), whites: ярусы белых, tip: с какого места объём белый"""
    rng=np.random.default_rng(seed);P=np.array(P,float);k=np.linspace(0,1,len(P));S=CubicSpline(k,P);ts=np.linspace(0,1,200);Q=S(ts);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];LEN=l[-1];to=lambda u:np.interp(u*LEN,l,ts);Rf=CubicSpline(k,R);rad=lambda u:max(.003,float(Rf(to(min(u,1.))))*(1-max(0,u-1)*9));at=lambda u:S(to(min(u,1.)))+(dr(1.)*(u-1)*LEN if u>1 else 0);dr=lambda u:unit(S(to(min(u,1.)),1));x0=unit(np.cross(dr(.3),(0,0,1.) if abs(dr(.3)[2])<.8 else (0,1.,0)))
    def frame(u): d=dr(u);x=unit(x0-d*(x0@d));return d,x,np.cross(d,x)
    uu=np.linspace(0,1,120);LOG.append(np.array([np.r_[at(u),*frame(u)[:2],rad(u),u*LEN] for u in uu]))
    v=[];f=[];N=[];C=[];B=[np.array([rgb(c) for c in cols[q]],float) for q in('body','tip')];mid=lambda u:(lambda t:B[0][1]*(1-t)+B[1][1]*t)(np.clip((u-tip)/.07,0,1))
    U=np.r_[np.linspace(0,.94,15),.985];m=10
    for u in U:
        d,x,y=frame(u);q=rad(u)*.90
        for a in np.arange(m)*2*np.pi/m: e=x*np.cos(a)+y*np.sin(a);v.append(at(u)+e*q);N.append(e);C.append(mid(u)*(.80+.14*min(1,u*4)))
    for i in range(len(U)-1):
        for j in range(m): a,b=i*m+j,i*m+(j+1)%m;f+=[[a,b,b+m],[a,b+m,a+m]]
    def strand(u0,ln,a0,W,c,s,twist,flick):
        """прядь лежит на объёме: середина чуть выше, края утоплены, конец отходит наружу"""
        b=len(v);rows=[q for q in SH]
        for t,w in rows:
            u=u0+ln*t;d,x,y=frame(u);q=rad(u);a=a0+twist*t;up=.03+flick*max(0,t-.45)**1.6;g=W*w
            for z in(-1,0,1):
                e=x*np.cos(a+g*z)+y*np.sin(a+g*z);h=(1.03+up if z==0 else .885+up*.95);v.append(at(u)+e*q*h);N.append(unit(e+(x*-np.sin(a)+y*np.cos(a))*z*.16));p_=np.clip(t*1.15,0,1)*2;o=c[1]+(c[2]-c[1])*np.clip((t-.2)/.7,0,1)*.85;C.append(o*s*(1.02 if z==0 else .95))
        u=u0+ln;d,x,y=frame(u);a=a0+twist*1.08;e=x*np.cos(a)+y*np.sin(a);v.append(at(u)+e*rad(u)*(1.+flick*.50)+d*.10*ln*LEN*(u>1));N.append(unit(e+d*.3));C.append(c[2]*s*1.04);R_=len(rows)
        for i in range(R_-1):
            for j in(0,1): p=b+3*i+j;f.extend([[p,p+1,p+4],[p,p+4,p+3]])
        p=b+3*(R_-1);f.extend([[p,p+1,p+3],[p+1,p+2,p+3]])
    for T,c in((tiers,B[0]),(whites,B[1])):
        for i,(u0,ln) in enumerate(T):
            ph=rng.uniform(0,1)
            for j in range(n): strand(u0+rng.uniform(-.025,.025),ln*rng.uniform(.86,1.16),(j+.5*(i%2)+ph*.3+rng.uniform(-.12,.12))*2*np.pi/n,np.pi/n*rng.uniform(1.05,1.30),c,rng.uniform(.94,1.06),rng.uniform(-.35,.35)+.15,rng.uniform(.45,.95))
    d,x,y=frame(.95)          # кисточка: пять прядей сходятся за концом объёма
    for j in range(6): strand(.79,.27-.05*(j%2),j*2*np.pi/6+.3,.66,B[1],1.,.3,.02)
    v=np.array(v);f=np.array(f);N=np.array(N);C=np.clip(np.array(C),0,1);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];o=M(v,f,C[f].mean(1),wrow(r,len(v),bone),np.zeros(len(f)),80,N[f],C[f]);o.pen=True;return o
def find(p,Q):
    """место точки на хвосте: номер хвоста, вдоль (м), вокруг (м по дуге), глубина: расстояние до оси в долях полуширины"""
    from scipy.spatial import cKDTree
    best=np.full(len(p),9.);I=np.full(len(p),-1);A=np.zeros(len(p));B=np.zeros(len(p))
    for i,q in enumerate(Q):
        D,j=cKDTree(q[:,:3]).query(p);r=D/q[j,9];k=r<best;e=p-q[j,:3];x=q[j,6:9];y=np.cross(q[j,3:6],x);l=q[j,10]+(e*q[j,3:6]).sum(1);a=np.arctan2((e*y).sum(1),(e*x).sum(1))
        best[k]=r[k];I[k]=i;A[k]=l[k];B[k]=a[k]
    return I,A,B,best
def painted(p,c,Q):
    """волоски вдоль хвоста: крупные пряди, тонкие волоски, темнее у объёма и светлее на прядях"""
    from skins import fbm,sm
    I,l,a,r=find(p,Q);R=np.array([q[:,9].max() for q in Q])[I];n=5+I*17.3;x=np.c_[np.cos(a)*R+n,l,np.sin(a)*R];w=x+.010*np.c_[fbm(x*[1,.5,1],9.,1),0*l,fbm(x*[1,.5,1]+4,9.,1)]          # волоски чуть вьются
    g1=fbm(w*[1,.07,1],30.,1);g2=fbm(w*[1,.05,1]+3.1,68.,1);g3=fbm(w*[1,.5,1],11.,1)
    q=np.clip(1+.42*sm(-.5,.5,g1)-.21+.44*sm(-.5,.5,g2)-.22+.14*g3,.45,1.5)*(.74+.30*sm(.86,1.08,r));return np.clip(c*q[:,None]*np.where(q[:,None]<1,np.array([1.03,.96,.90]),1.),0,1)
SIDE=([(.02,-.34),(.10,-.12),(.170,.16),(.200,.44),(.260,.62),(.250,.80)],[(.03,-.36),(.20,-.20),(.380,.02),(.500,.26),(.610,.40),(.650,.56)],[(.04,-.40),(.24,-.34),(.480,-.24),(.680,-.08),(.810,-.01),(.880,.12)])
def six(H):
    """пятая звезда: веер из шести хвостов за спиной, начало осей как у крыльев"""
    from wings import ORIGIN
    return [tail(H,'Body',[ORIGIN+np.array([s*x,y,-.18*x-.034*(k-1)]) for x,y in P],[.026,.062,.092,.098,.070,.022],GOLD_,seed=k*2+(s>0)+1,n=8) for s in(1,-1) for k,P in enumerate(SIDE)]
def pair(H):
    """третья звезда: по хвосту с каждого бока"""
    return [tail(H,'Cape2',[np.array([s*x,1.02+y,-.205]) for x,y in((.030,.040),(.110,-.110),(.240,-.250),(.300,-.400),(.275,-.530),(.350,-.640))],[.028,.060,.090,.094,.066,.020],RED,seed=11+(s>0),n=9) for s in(1,-1)]
def own(H):
    """свой хвост: поперёк спины"""
    return tail(H,'Body',[np.array([0,y,-x]) for x,y in((.110,1.03),(.230,.92),(.325,.72),(.350,.52),(.335,.36),(.400,.235))],[.030,.062,.096,.104,.076,.022],RED,seed=21,n=10)
