"""Шерсть рядами: грива, хвост, штаны и подол звериной шкуры из крупных клоков, уложенных как черепица.
Клок это пластинка с ребром и загнутым концом: корень утоплен и тёмный, конец светлый, ряды перекрывают друг друга, и сверху видно, куда шерсть растёт.
Место ряда задаётся по шкуре: s от крупа (0) к плечам (1) и дальше по шее, a от хребта (0) к брюху (1), как в coats.py. Раньше шерсть была россыпью ромбов (pelt в fur.py)."""
from fur import *
from fur import hue,unit,grow,coat,bones
from coats import where
from plush import tuft
def clump(p,n,d,L,W,lift,c,t,k,even=.45,bend=0.):
    """один клок: корень, два плеча, ребро и конец. Шесть точек, пять граней"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e));A=p-d*L*.14-n*L*.045
    v=[A+x*W*.72,A-x*W*.72,A+e*L*.46+x*W,A+e*L*.46-x*W,A+e*L*.42+u*W*.46,p+d*L*.86+n*L*lift*.62+x*L*bend]
    q=lambda s:unit(unit(u+x*s)*(1-even)+n*even);N=[q(.5),q(-.5),q(.8),q(-.8),q(0),unit(q(0)+d*.35)];C=[hue(c,z,t) for z in(k[0],k[0]*.96,k[1]*1.02,k[1]*.88,k[1]*1.06,k[2])]
    f=[[0,4,1],[0,2,4],[1,4,3],[2,5,4],[4,5,3]]
    if np.cross(v[4]-v[0],v[1]-v[0])@n<0: f=[z[::-1] for z in f]
    return v,f,[c]*5,[[N[i] for i in z] for z in f],[[C[i] for i in z] for z in f]
class Hide:
    """шкура, разложенная на точки: для каждой известны место (s, a), нормаль, кости и цвет"""
    def __init__(s,r,m,n=26000,seed=5):
        s.r=r;s.m=m;s.at=where(r,m);rng=np.random.default_rng(seed);a=m.v[m.f];c=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ar=np.linalg.norm(c,axis=1);vn=np.zeros_like(m.v)
        for k in range(3): np.add.at(vn,m.f[:,k],c)
        vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);live=np.where(m.em>0,0,ar);i=rng.choice(len(m.f),n,p=live/live.sum());u=rng.random((n,2));q=np.sqrt(u[:,0]);B=np.c_[1-q,q*(1-u[:,1]),q*u[:,1]]
        s.P=(a[i]*B[:,:,None]).sum(1);s.W=(m.w[m.f[i]]*B[:,:,None]).sum(1);N=(vn[m.f[i]]*B[:,:,None]).sum(1);s.N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);s.C=m.fc[i];s.s,s.a=s.at(s.P);s.b=s.W.argmax(1);s.nm=np.array(r.names);s.flow=grow(r)
        g=lambda *h:s.W[:,[j for j,x in enumerate(r.names) if x.startswith(h)]].sum(1);s.limb=g('Front','Back','FF')-g('Back')*0;s.leg=s.W[:,[j for j,x in enumerate(r.names) if 'Leg' in x or 'Shoulder' in x or x[:2]=='FF']].sum(1);s.tail=g('Tail');s.ear=g('Ear');s.head=g('Head','Maw','Lids')
def lay(h,want,L,W,lift,tone,k,rng,flow=None,mix=.05,stray=.05,even=.72,face=None,make=tuft):
    """клоки в заданных местах. want: [(номер точки шкуры, длина, ширина)]; face — один цвет на всех или правило (место, цвет шкуры) -> цвет"""
    vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0
    for i,l,w in want:
        p,n=h.P[i],h.N[i];d=unit((flow or h.flow)(h.nm[h.b[i]],p,n))+rng.normal(size=3)*stray;g=1+rng.uniform(-mix,mix)
        v,f,a,b,c=make(p,n,d,L*l*rng.uniform(.92,1.10),W*w,lift*rng.uniform(.75,1.25),h.C[i] if face is None else face(p,h.C[i]) if callable(face) else face,tone,[q*g for q in k],even,rng.uniform(-.10,.10));vs+=v;fs+=[[q+z for q in t] for t in f];cs+=a;ns+=b;cc+=c;ws+=[h.W[i]]*len(v);z+=len(v)
    return M(vs,fs,cs,np.array(ws),None,24,np.array(ns),np.array(cc)) if vs else M(np.zeros((0,3)),np.zeros((0,3),int),np.zeros((0,3)),np.zeros((0,len(h.r.names))))
def tiers(h,rows,L,W,lift=.14,tone=WARM,k=(.62,.98,1.20),seed=1,ok=None,flow=None,**o):
    """ряды вокруг туловища и шеи. rows: [(s, a от, a до, шаг по a[, длина])]. Соседние ряды сдвинуты на полшага"""
    rng=np.random.default_rng(seed);want=[];free=(h.leg<.55)&(h.tail<.3)&(h.ear<.2)
    if ok is not None: free&=ok(h)
    I=np.where(free)[0];side=np.sign(h.P[I,0])
    for j,(S,a0,a1,st,*q) in enumerate(rows):
        q=q[0] if q else 1.;A=a0+(st*.5 if j%2 else 0.)
        while A<=a1+1e-6:
            for sg in((0,) if A<.02 else (-1,1)):
                d=(h.s[I]-S)**2*2.2+(h.a[I]-A)**2+(side*sg<0)*9.+(np.abs(h.P[I,0])*4 if sg==0 else 0);i=I[d.argmin()]
                if d.min()<.012: want.append((i,q,1.))
            A+=st
    return lay(h,want,L,W,lift,tone,k,rng,flow,**o)
def brush(h,L,W,rows=6,n=6,tone=WARM,k=(.60,.98,1.22),lift=.22,grow_=(1.,1.35,1.),seed=2,names=('Tail1','Tail4','Tail6'),flare=1.,**o):
    """хвост: кольца клоков от корня к концу, к середине длиннее"""
    B=bones(h.r);p=[B[q] for q in names if q in B];T=unit(p[-1]-p[0]);I=np.where(h.tail>.5)[0];t=(h.P[I]-p[0])@T;t0,t1=np.quantile(t,.02),t.max();c=np.array([h.P[I][(t>=a)&(t<=b)].mean(0) if ((t>=a)&(t<=b)).any() else p[0] for a,b in zip(np.linspace(t0,t1,9)[:-1],np.linspace(t0,t1,9)[1:])]);rng=np.random.default_rng(seed);want=[];X=unit(np.cross(T,V(0,1,0)));Y=np.cross(X,T)
    for j in range(rows):
        u=j/max(1,rows-1);tt=t0+(t1-t0)*(.02+.88*u);o_=np.array([np.interp(tt,np.linspace(t0,t1,8),c[:,q]) for q in range(3)]);w=np.interp(u,(0,.5,1),grow_)
        for i in range(n):
            a=2*np.pi*(i+.5*(j%2))/n;e=X*np.cos(a)+Y*np.sin(a);d=np.abs(t-tt)*3-((h.P[I]-o_)@e)+np.linalg.norm((h.P[I]-o_)-((h.P[I]-o_)@e)[:,None]*e,axis=1)*.8;want.append((I[d.argmin()],w,w**.5))
    return lay(h,want,L,W,lift,tone,k,rng,lambda b,p_,n_:T+n_*.10*flare,**o)
def pants(h,L,W,spots_,tone=WARM,k=(.62,.98,1.18),lift=.20,seed=3,**o):
    """штаны и локти: клоки на заднем крае ног. spots_: [(начало имени кости, доля высоты, вбок)]"""
    rng=np.random.default_rng(seed);want=[]
    for nm,y,x,*q in spots_:
        for sg,sd in((1,'.L'),(-1,'.R')):
            j=[i for i,e in enumerate(h.r.names) if e.startswith(nm) and e.endswith(sd)];I=np.where((h.W[:,j].sum(1)>.35)&(h.N[:,2]<.1))[0]
            if len(I)<4: continue
            P=h.P[I];lo,hi=np.quantile(P[:,1],(.03,.97));c=(P[:,0].min()+P[:,0].max())/2;w=np.ptp(P[:,0])/2;d=np.abs(P[:,1]-(lo+(hi-lo)*y))*2+np.abs(P[:,0]-(c+sg*w*x))+h.N[I,2]*.10;want.append((I[d.argmin()],q[0] if q else 1.,1.))
    return lay(h,want,L,W,lift,tone,k,rng,lambda b,p,n:V(0,-.75,-.75),**o)
def sleek(r,m,tone,ok=None,paint=None,skip=('Ear',)):
    """гладкая шкура под рядами: цвет переливается, вдоль хребта темнее, к брюху светлее"""
    nm=r.names;coat(m,nm,[x=='Body' or x.startswith(skip) for x in nm],tone,ok,paint)
LEGS=[('BackUpper',.75,.5),('BackUpper',.75,-.4),('BackUpper',.35,.3),('BackLeg',.45,.7),('BackLower',.70,0,.8),('FrontUpper',.45,.3),('FrontUpper',.2,-.3,.8),('FrontLower',.80,0,.7)]
def fleece(r,m,L,W,tone=WARM,k=(.55,1.,1.40),ok=None,neck=(1.42,.89,5),arc=.88,step=.17,back=((.74,.40,.92),(.58,.26,.80),(.42,.18,.70)),belly=((.66,.74,.17),(.50,.76,.17),(.34,.78,.17)),hem=.58,down=.45,tail=(6,6,.85),legs=LEGS,leg=.67,lift=.15,throat=0.,n=26000,face=None):
    """вся шерсть зверя по одной записи: neck — от какой до какой доли s и сколько рядов, back — (s, до какой a, длина) по спине, belly — (s, от какой a, шаг) подол,
    tail — (рядов, клоков в кольце, длина), legs — клоки на ногах, throat — насколько длиннее шерсть на горле. ok(q,кость,нормаль) — где растёт"""
    H=Hide(r,m,n);I=None if ok is None else np.array([ok(H.P[i],H.nm[H.b[i]],H.N[i]) for i in range(len(H.P))]);f=None if I is None else lambda h:I;N=neck[2];S=np.linspace(neck[0],neck[1],N);o=[]
    rows=[(s,0.,arc*(.90 if j==0 else 1.),step*(1.15 if j==0 else 1.),.62+.42*min(1,j/max(1,N-2))) for j,s in enumerate(S)]+[(s,0.,a,step,q) for s,a,q in back]
    if N or back: o.append(tiers(H,rows,L,W,lift,tone,k,ok=f,face=face))
    if throat: o.append(tiers(H,[(s,.80,1.,.14,1.+throat) for s in S[1:]],L,W*.95,lift,tone,k,ok=f,seed=7,flow=lambda b,p,q:V(0,-1.,-.35)))
    if belly: o.append(tiers(H,[(s,a,.93,q) for s,a,q in belly],L*hem,W*.66,lift,tone,k,ok=f,seed=4,flow=lambda b,p,q:V(0,-down,-1)))
    if tail and (H.tail>.5).sum()>40: o.append(brush(H,L*tail[2],W*.8,tail[0],tail[1],tone,k,face=face))
    if legs: o.append(pants(H,L*leg,W*.72,legs,tone,k))
    return M.join(o)
