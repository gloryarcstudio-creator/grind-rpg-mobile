"""Волосы лепкой: каждая прядь — объём вдоль гладкой линии, все пряди головы сливаются в одну фигуру, и она режется на треугольники.
Прядь круглая, между прядями честная складка, цвет идёт от корня к концу, по макушке ложится светлая полоса. Причёски описаны в coifs.py и kin.py."""
import numpy as np
from scipy import ndimage as nd
from sculpt import *
from fur import WARM
C0=V(0,1.735,-.004);RAD=V(.0985,.0945,.1105)      # череп под волосами
def curve(p,n):
    """гладкая линия через точки"""
    p=np.array(p,float)
    if len(p)==2: return p[0]+(p[1]-p[0])*np.linspace(0,1,n)[:,None]
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];o=[]
    for t in np.linspace(0,l[-1],n):
        i=min(len(p)-2,np.searchsorted(l,t,'right')-1);u=(t-l[i])/max(l[i+1]-l[i],1e-9);a,b,c,d=q[i:i+4];o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def weights(r,B,u):
    """веса вдоль пути: B — [(кость, доля пути)…], между соседними костями вес перетекает плавно"""
    u=np.asarray(u,float);w=np.zeros((len(u),len(r.names)))
    for i,(b,a) in enumerate(B):
        y=np.ones(len(u))
        if i: y=np.minimum(y,np.clip((u-B[i-1][1])/(a-B[i-1][1]),0,1))
        if i+1<len(B): y=np.minimum(y,np.clip((B[i+1][1]-u)/(B[i+1][1]-a),0,1))
        w[:,r.i(b)]+=y
    return w/w.sum(1,keepdims=True)
class Tress:
    """одна прядь: линия, развёрнутая спинкой наружу, ширина, толщина и цвета вдоль неё"""
    def __init__(s,pts,w,cols,t=.42,n=7,shape=(.55,.95,1.,.92,.74,.44,.04),bone='Head',out=None,twist=0.,tone=WARM,seed=0,k=1.,em=None,leaf=0.):
        s.leaf=leaf;s.bow=.5/leaf if leaf else 0.      # leaf — плоская прядь-лист, огибающая голову с таким радиусом
        s.args=(pts,w,cols,dict(t=t,n=n,shape=shape,bone=bone,out=out,twist=twist,tone=tone,seed=seed,k=k,em=em));s.hang=s.keep=False;s.free=shape[-1]<.12;s.cut=.13 if w>.012 else 0.;s.bone=bone;s.em=em
        m=max(9,min(34,int(n*2.6)));c=curve(pts,m);T=np.gradient(c,axis=0);T/=np.maximum(np.linalg.norm(T,axis=1),1e-9)[:,None];o=C0 if out is None else V(*out);u=np.linspace(0,1,m)
        N=c-o;N[:,1]*=np.where(c[:,1]<1.70,.35,1.);N-=T*(N*T).sum(1)[:,None];N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];N=nd.gaussian_filter1d(N,1.2,axis=0,mode='nearest');N-=T*(N*T).sum(1)[:,None];N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
        X=np.cross(T,N);a=np.radians(twist)*u[:,None];X,N=X*np.cos(a)+N*np.sin(a),N*np.cos(a)-X*np.sin(a)
        W=np.interp(u,np.linspace(0,1,len(shape)),shape);W=w*nd.gaussian_filter1d(W,.8,mode='nearest');W[-1]=min(W[-1],w*.05) if shape[-1]<.12 else W[-1]
        s.c,s.T,s.N,s.X,s.u=c,T,N,X,u;s.W=np.maximum(W,.0006);s.H=np.maximum(s.W*(t if leaf else max(t,.50))*.92,.0006);s.K=np.array([hexc(x) for x in cols]);g=np.random.default_rng(seed*7+int(abs(c[0]@[911,177,53])*1e3)%9973);s.g=1+g.uniform(-.085,.085);s.ph=g.uniform(0,6.28);s.w=w
        r=max(s.W.max(),s.H.max())+.012;s.lo,s.hi=c.min(0)-r,c.max(0)+r
    def at(s,p):
        """расстояние до пряди, доля пути, место поперёк (-1…1) и по толщине"""
        a=s.c[:-1];d=s.c[1:]-a;L=np.maximum((d*d).sum(1),1e-12);best=np.full(len(p),1e9);J=np.zeros(len(p),int);Tt=np.zeros(len(p))
        for i in range(len(a)):
            t=np.clip((p-a[i])@d[i]/L[i],0,1);q=p-a[i]-t[:,None]*d[i];e=(q*q).sum(1);k=e<best;best[k]=e[k];J[k]=i;Tt[k]=t[k]
        mx=lambda A:A[J]*(1-Tt.reshape((-1,)+(1,)*(A.ndim-1)))+A[J+1]*Tt.reshape((-1,)+(1,)*(A.ndim-1))
        q=p-mx(s.c);W,H=mx(s.W),mx(s.H);x=(q*mx(s.X)).sum(1);y=(q*mx(s.N)).sum(1);z=(q*mx(s.T)).sum(1);y=y+s.bow*x*x;H=np.where(y<0,H*.62,H);R=np.minimum(W,H);H=H*(1-s.cut*np.exp(-((np.abs(x/W)-.36)/.13)**2)*(y>0));a_=np.sqrt((x/W)**2+(y/H)**2+(z/R)**2);g=np.sqrt((x/W**2)**2+(y/H**2)**2+(z/R**2)**2);f=np.where(a_>1e-4,a_*(a_-1)/np.maximum(g,1e-6),-R)
        return f,mx(s.u),x/W,y/H
    def colour(s,u,x,y):
        q=np.clip(u,0,1)*(len(s.K)-1);j=np.minimum(q.astype(int),len(s.K)-2);b=s.K[j]+(s.K[j+1]-s.K[j])*(q-j)[:,None]
        x_=np.clip(np.abs(x),0,1.15);str_=-.16*np.exp(-((x_-.36)/.12)**2)*(s.cut>0)          # две борозды вдоль пряди и тёмный край
        return b*(s.g*(1.12-.46*x_**3+str_-.16*(y<-.15)))[:,None]
    def flat(s,r):
        from coifs import ribbon
        p,w,c,k=s.args;m=ribbon(r,p,w,c,**k)
        if s.hang: from mien import hang;hang(r,m)
        return m
def fine(L,least=.0185,tip=1.):
    """крупная прядь распадается на две или три узкие: идут рядом, чуть расходятся, концы разной длины и тона. Так волосы читаются волосами, а не жгутами"""
    o=[]
    for i,s in enumerate(L):
        pts,w,c,k=s.args
        if w<least or s.keep or s.leaf: o.append(s);continue
        q=3 if w>.0255 else 2;m=len(s.c);g=np.random.default_rng(i*31+7);u=np.linspace(0,1,max(6,min(9,len(pts)+2)));at=lambda A:np.stack([np.interp(u*(m-1),np.arange(m),A[:,z]) for z in range(3)],1) if A.ndim==2 else np.interp(u*(m-1),np.arange(m),A)
        C_,X_,N_,W_,H_=at(s.c),at(s.X),at(s.N),at(s.W),at(s.H);bone=k.get('bone','Head')
        for j in range(q):
            x=(j-(q-1)/2)*(1.16 if q==2 else .74);r_=g.uniform(-1,1,3);side=x*(1+.10*r_[0]*u)+.10*r_[1]*np.sin(u*np.pi*1.5);lift=(.30-.42*abs(x)**1.5)+.16*r_[2]*np.sin(u*np.pi);p=C_+X_*(W_*side)[:,None]+N_*(H_*lift)[:,None]
            if s.free: e=p[-1]-p[-2];p[-1]=p[-1]+e*(.35*g.uniform(-1,1)*tip)
            wd=w*(.64 if q==2 else .50);h=np.maximum(W_/w,.03);t=Tress(p,wd,c,**{**k,'shape':tuple(h),'t':min(1.,k.get('t',.42)*1.45),'seed':k.get('seed',0)*5+j+1});t.g=s.g*(1+.13*r_[2]-.05*(abs(x)>.3));t.hang=s.hang;t.bone=s.bone;t.free=s.free;o.append(t)
    return o
def lock(r,pts,w,cols,**k): return Tress(pts,w,cols,**k)
PH=np.radians([-150,-96,-66,-42,-21,0,21,42,66,96,150]);PL=np.radians([-150,-90,-45,0,45,90,150])      # точки сечения: у широкой пряди две борозды
def comb(r,L,tris=3000,ring=.20,err=.02):
    """все пряди головы: каждая — гладкое полотно вдоль линии, спрятанное внутри соседей и под кожей убрано, лишние треугольники сняты там, где форма ровная.
    tris — сколько треугольников оставить, ring — сила светлой полосы на макушке"""
    from forge import thin
    VV,FF,NN,CC,WW,EE,HG=[],[],[],[],[],[],[];k0=0
    def field(p,skip):      # ближайшая чужая прядь
        d=np.full(len(p),.05)
        for j,t in enumerate(L):
            if j==skip: continue
            k=np.where(((p>t.lo)&(p<t.hi)).all(1))[0]
            if len(k): d[k]=np.minimum(d[k],t.at(p[k])[0])
        return d
    head=lambda p:(np.linalg.norm((p-C0)/(RAD-.002),axis=1)-1)*.095
    for i,s in enumerate(L):
        ph=PH if s.cut else PL;m=len(s.c);x,y=np.sin(ph),np.cos(ph);h=np.where(y<0,.62,1.)*(1-s.cut*np.exp(-((np.abs(x)-.36)/.13)**2)*(y>0))
        P=s.c[:,None]+s.X[:,None]*(s.W[:,None]*x)[...,None]+s.N[:,None]*(s.H[:,None]*y*h-s.bow*(s.W[:,None]*x)**2)[...,None]
        q=np.linspace(-np.pi,np.pi,73);xx,yy=np.sin(q),np.cos(q);hh=np.where(yy<0,.62,1.)*(1-s.cut*np.exp(-((np.abs(xx)-.36)/.13)**2)*(yy>0));dx=np.gradient(xx);dy=np.gradient(yy*hh);dz=np.gradient(xx*xx)      # нормаль по гладкому сечению
        ax,ay=np.interp(ph,q,dx),np.interp(ph,q,dy);A=s.X[:,None]*(s.W[:,None]*ax)[...,None]+s.N[:,None]*(s.H[:,None]*ay-s.bow*s.W[:,None]**2*np.interp(ph,q,dz))[...,None];T=np.gradient(P,axis=0);N=np.cross(A,T);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-12);O=P-s.c[:,None];N*=np.where((N*O).sum(2)<0,-1,1)[...,None]
        n=len(ph);I=np.arange(m*n).reshape(m,n);J=np.roll(I,-1,1);f=np.stack([np.stack([I[:-1],J[:-1],J[1:]],-1),np.stack([I[:-1],J[1:],I[1:]],-1)],2).reshape(-1,3);v=P.reshape(-1,3);nr=N.reshape(-1,3);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=np.where(((fn*nr[f].mean(1)).sum(1)<0)[:,None],f[:,::-1],f);f=f[np.linalg.norm(fn,axis=1)>1e-10]
        d=np.minimum(field(v,i),np.where(v[:,1]>1.63,head(v),.05));f=f[~(d<-.0022)[f].all(1)]
        u=np.repeat(s.u,n);xr=np.tile(x,m);yr=np.tile(y,m);c=s.colour(u,xr,yr);ao=np.ones(len(v))
        for g,a in((.006,.8),(.013,.7),(.026,.5)): w=v+nr*g;ao-=a*np.clip(g-np.minimum(field(w,i),np.where(w[:,1]>1.60,head(w),.05)),0,g)/g*.36
        b=np.exp(-((nr[:,1]*.86+nr[:,2]*.10-.62)/.18)**2)*(v[:,1]>1.68);ao=1-(1-ao)*(.55 if s.leaf else 1.);c=c*np.clip(ao,.40,1)[:,None]*(.92+.14*np.clip(nr[:,1]*.6+nr[:,2]*.5,-1,1))[:,None];c=c+(c*.8+.10)*(ring*b*(yr>.2))[:,None]
        W=np.tile(s.bone,(len(v),1)) if isinstance(s.bone,np.ndarray) else weights(r,[(s.bone,0)] if isinstance(s.bone,str) else s.bone,u)
        if s.hang: from mien import chin;k=chin(v)*W[:,r.i('Head')];W[:,r.i('Mouth')]+=k;W[:,r.i('Head')]-=k
        VV.append(v+(i+1)*2.3e-6);FF.append(f+k0);NN.append(nr);CC.append(np.clip(c,0,1));WW.append(W);EE.append(np.clip((u-s.em+.10)/.20,0,1)*.8 if s.em is not None else np.zeros(len(v)));k0+=len(v)
    V_,F_,N_,C_,W_,E_=np.vstack(VV),np.vstack(FF),np.vstack(NN),np.vstack(CC),np.vstack(WW),np.concatenate(EE);n0=len(F_)
    T=thin(V_,F_,np.c_[C_,N_]*.30,(.05,)*3+(BEND,)*3,tris);i,f=np.unique(T,return_inverse=True);f=f.reshape(-1,3);v=V_[i];a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f[np.linalg.norm(a,axis=1)>1e-11];c3=C_[i][f];e=E_[i][f].mean(1);e=np.where(e<.08,0,e)      # свечение ровное на весь треугольник: на переходе прозрачность угла читалась бы как металл
    comb.log=(len(L),n0,len(f),round(thin.err*1000,2));return M(v,f,c3.mean(1),W_[i],e,52,N_[i][f],c3)
BEND=.05
