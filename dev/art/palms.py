"""Пальмы Знойных песков (palm0, palm1): кольчатый ствол с зубцами от старых листьев, перистые листья в три яруса, гроздья фиников, сухая юбка под кроной.
palms.py [palm0 palm1]; потом shades.py, trim.py 1, press.py."""
import os,sys
from lodes import *
B='Body';mix=tuple_mix
TRUNK=(0x4A3020,0x8A6240,0xC29A66);LEAF=((0x2C6A34,0x4E9A3E,0xA8D85A),(0x276030,0x458C3C,0x8CCB52),(0x336E30,0x5FA63E,0xC2E066));DRY=(0x6E4A28,0xA87A3E,0xD8B066);DATE=(0x8E3A1C,0xC8602A,0xF0A048)
def trunk(ax,H,K,r0,r1,n=9,seed=0):
    """ствол одной кожей: каждое кольцо кверху расходится зубцами, под ним тёмная щель"""
    rng=np.random.default_rng(seed);G=[];C=[];q=np.arange(n)*2*np.pi/n
    for k in range(K):
        r=r0+(r1-r0)*(k/(K-1))**.8;fl=.55*max(0,1-k/2.2)**2;ph=k*np.pi/6
        for u,m,c in((0,.84,.40),(.42,1.0,.98),(.84,1.18,1.22),(.98,1.10,1.0)):
            t=(k+u)/K;z=.5+.5*np.cos(q*3+k*np.pi);w=r*(m+(.10*z if .4<u<.95 else 0))*(1+fl*(1.15-u*.5));p=ax(t)+V(0,.035*(z.mean()),0)
            G.append(p+np.c_[np.cos(q+ph*0)*w,(z-.5)*.055*(u>.5),np.sin(q)*w]);C.append(ramp(np.clip(c*.5*(.82+.36*z)+rng.uniform(-.03,.03),0,1),TRUNK))
    m=sheet(RG,G,np.array(C),B);i=len(m.f)//2
    if m.nn[i,0]@((m.v[m.f[i,0]]-ax(.5))*V(1,0,1))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return m
def frond(s,base,d,L,rise,drop,pal,sw=.7,N=10,W=.50,rng=None,k0=.62,k1=1.12,twist=0.,ribc=None):
    """перистый лист: жилка дугой, по сторонам узкие листочки внахлёст, у основания тёмные, к концам светлые"""
    d=V(*d);d/=np.linalg.norm(d);side=np.cross(d,V(0,1,0));t=np.linspace(0,1,N+2);P=base+d*(L*t*(1-.10*t*t))[:,None]+V(0,1,0)*(rise*L*t-drop*L*t**2.2)[:,None]+side*(twist*L*t*t)[:,None];T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    for j in range(1,N+2):
        u=j/(N+1);x=np.cross(T[j],V(0,1,0));x/=np.linalg.norm(x)+1e-9;up=np.cross(x,T[j]);l=W*np.sin(np.pi*(.17+.72*u))**.75*(1+rng.uniform(-.07,.07));w=L/(N+1)*.86
        for sg in((-1,1) if j<N+1 else(0,)):
            if sg: v=x*sg*.90+T[j]*(.42+.55*u);v/=np.linalg.norm(v);y=T[j]*1.
            else: v=T[j];y=x;l=.34*L/1.5;w*=.95
            tone=k0+(k1-k0)*u+rng.uniform(-.05,.05);b=P[j]-T[j]*w*(.10 if sg else .95);h0=V(0,-.02,0);m1=b+v*l*.42+up*l*.10;m2=b+v*l*.76+up*l*.02-V(0,l*.12,0);e=b+v*l-V(0,l*.36,0)
            nn=up*.8+V(0,.5,0)+d*.25+x*sg*.30;c=lambda q,g=1.:np.clip(ramp([q],pal)[0]*tone*g,0,1);A=1-sw*(.25+.6*u)
            s.add([b-y*w*.34,b+y*w*.34,m1-y*w*.60,m1+y*w*.60,m2-y*w*.42,m2+y*w*.42,e],[nn]*7,[c(.05,.80),c(.12,.92),c(.42,.92),c(.52,1.10),c(.70,.96),c(.80,1.12),c(1.,1.06)],[A,A,A-.05,A-.05,A-.09,A-.09,A-.12],[[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,6]])
    n=len(P)-1;x=np.cross(T,V(0,1,0));x/=np.linalg.norm(x,axis=1)[:,None]+1e-9;up=np.cross(x,T);w=np.linspace(.034,.006,n+1);v=[];c=[];a=[];nr=[]
    rc=ribc or (pal[0],mix(pal[2],.95),mix(pal[2],1.05))
    for i in range(n+1):
        q=ramp([i/n],rc)[0]*(.75+.35*i/n)
        v+=[P[i]-x[i]*w[i]+up[i]*.004,P[i]+up[i]*(w[i]*.8+.008),P[i]+x[i]*w[i]+up[i]*.004];c+=[q*.78,q*1.05,q*.88];a+=[1-sw*(.1+.7*i/n)]*3;nr+=[up[i]-x[i]*.6,up[i],up[i]+x[i]*.6]
    s.add(v,nr,np.clip(c,0,1),a,[f for i in range(n) for k in(0,1) for f in([i*3+k,i*3+k+1,i*3+k+4],[i*3+k,i*3+k+4,i*3+k+3])])
def dates(top,a,rng,k=1.):
    """гроздь: ножка дугой и ком фиников"""
    d=V(np.cos(a),0,np.sin(a));e=top+d*.30-V(0,.16,0);o=[tube_([top+d*.06+V(0,.02,0),top+d*.24+V(0,.03,0),e],[.022,.018,.014],0xD89A3C)];P=[]
    for i in range(9): t=i/8;q=i*2.4;w=.085*np.sin(np.pi*(.18+.74*t))*k;P.append(e+V(np.cos(q)*w,-.02-.26*t*k,np.sin(q)*w))
    for i,p in enumerate(P): o.append(berry(p,.046*k*(1.12-.2*(i/8)),DATE,rng))
    return o
def tube_(pts,rs,col): return rod(RG,[V(*p) for p in pts],rs,[mix(col,.75),mix(col,1.1)],B,5,crease=60)
def berry(p,r,pal,rng):
    n=5;q=np.arange(n)*2*np.pi/n+rng.random()*2;G=[];C=[];k=rng.uniform(.85,1.12)
    for y,w,c in((-1.2,.12,.0),(-.35,.95,.35),(.45,.85,.8),(1.05,.12,1.)): G.append(p+np.c_[np.cos(q)*w*r,np.full(n,y*r),np.sin(q)*w*r]);C.append(np.tile(ramp([c],pal)*k,(n,1)))
    return sheet(RG,G,np.array(C),B)
def palm(i):
    rng=np.random.default_rng(900+i);s=S();H=3.1+.5*i;le=.55 if i==0 else -.75;ax=lambda t:V(le*t*t,H*t,.12*np.sin(t*3));top=ax(1.);ms=[trunk(ax,H,9+i,.185,.105,9,i)]
    ms.append(sculpt(RG,[ell(top+V(0,-.05,0),(.150,.17,.150),0x8A5A30,B,k=.03),ell(top+V(0,.10,0),(.085,.16,.085),0x7FA83E,B,k=.04)],.03,120,smooth=.01))
    for a in(.5,2.7): ms+=dates(top-V(0,.10,0),a+i*.9,rng,1.15)
    s.mesh(ms,.55)
    # сухая юбка, нижний, средний и верхний ярус
    for k in range(4): a=k*1.63+.7+i;frond(s,top-V(0,.12,0),(np.cos(a),0,np.sin(a)),.95,-.55,.55,DRY,.35,5,.26,rng,.70,.95)
    for k in range(6): a=k*2*np.pi/6+.2+i*.4+rng.uniform(-.12,.12);frond(s,top-V(0,.03,0),(np.cos(a),0,np.sin(a)),rng.uniform(1.60,1.80),.36,.80,LEAF[1],.75,8,.54,rng,.56,.92,rng.uniform(-.10,.10))
    for k in range(5): a=k*2*np.pi/5+.75+i*.4+rng.uniform(-.12,.12);frond(s,top+V(0,.04,0),(np.cos(a),0,np.sin(a)),rng.uniform(1.50,1.66),.62,.74,LEAF[k%2*2],.85,8,.52,rng,.70,1.08,rng.uniform(-.12,.12))
    for k in range(3): a=k*2.2+1.5+i;frond(s,top+V(0,.10,0),(np.cos(a),0,np.sin(a)),.98,.98,.62,LEAF[2],.9,6,.36,rng,.82,1.14)
    return s.save(f'palm{i}')
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or['palm0','palm1']: print(palm(int(n[-1])))
