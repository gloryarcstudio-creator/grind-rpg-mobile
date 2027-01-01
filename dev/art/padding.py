"""Стёганая кожа и застёжки: ромбы выпуклые, по швам тёмная складка, на перекрестьях латунные шляпки. Раньше ромбы были только нарисованы и читались как сетка."""
from sculpt import *
from polish import METAL,GLOSS
rgb=lambda c:hexc(c) if np.isscalar(c) else np.asarray(c,float)
def quilt(A,u0,u1,half,col=0x4A302A,dark=0x1E1210,cell=.052,off=.012,puff=.0095,r=.070,n=4,swell=0.,stud=0xD8A040,front=0.,em=GLOSS):
    """A — поверхность руки, u0..u1 по её длине, half — на сколько градусов заходит вниз с обеих сторон, front — сдвиг вперёд. swell раздувает середину"""
    c=rgb(col);d=rgb(dark);V_=[];F=[];N=[];C=[];h=np.radians(half)*r;um=(u0+u1)/2;s=np.linspace(0,1,n+1);S_,T_=np.meshgrid(s,s,indexing='ij');bump=(16*S_*(1-S_)*T_*(1-T_))**.55
    K=int(np.ceil((h+(u1-u0))/cell))+2;q=[]
    for i in range(n):
        for j in range(n): a=i*(n+1)+j;q+=[[a,a+1,a+n+2],[a,a+n+2,a+n+1]]
    q=np.array(q);o=[];crossing=set()
    for i in range(-K,K):
        for j in range(-K,K):
            a=i+S_;b=j+T_;y=(a+b)*cell/2;x=(a-b)*cell/2
            if y.mean()<-h-cell*.3 or y.mean()>h+cell*.3 or x.mean()<u0-um-cell*.3 or x.mean()>u1-um+cell*.3: continue
            X=np.clip(um+x,u0,u1);Y=np.clip(y,-h,h);edge=np.minimum(np.minimum(X-u0,u1-X),np.minimum(Y+h,h-Y));k=bump*np.clip(edge/.010,0,1)**.5;O=off+puff*k+swell*np.sin(np.pi*np.clip((X-u0)/(u1-u0),0,1));P=A.at(X,np.degrees(Y/r)+front,O).reshape(-1,3);f=q+len(V_)*(n+1)**2
            for e,(aa,bb) in (((0,0),(i,j)),((1,0),(i+1,j)),((0,1),(i,j+1)),((1,1),(i+1,j+1))):
                yy=(aa+bb)*cell/2;xx=um+(aa-bb)*cell/2
                if abs(yy)<h-.012 and u0+.012<xx<u1-.012: crossing.add((round(xx,5),round(yy,5)))
            V_.append(P);F.append(f);C.append((d+(c*(1+.10*((i*7+j*3)%3-1))-d)*np.clip(bump*1.5,0,1)[...,None]).reshape(-1,3))
    v=np.vstack(V_);f=np.vstack(F);C=np.vstack(C);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(z,axis=1)>1e-9;f=f[ok];z=z[ok];nn=np.zeros_like(v)
    for k in range(3): np.add.at(nn,f[:,k],z)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;m=v[f].mean(1);ax=A.at(np.full(1,um),np.array([0.,90,180,270]),0.).mean(0)
    w=m-ax;w[:,0]=0
    if (z*w).sum()<0: f=f[:,::-1];nn=-nn
    o.append(M(v,f,C[f].mean(1),A.w(v),np.full(len(f),em),80,nn[f],C[f]))
    for xx,yy in crossing: o.append(A.stud(xx,np.degrees(yy/r)+front,.0046,.0044,stud,6,off+.0005+swell*np.sin(np.pi*(xx-u0)/(u1-u0)),METAL))
    return o
def piping(A,u,half,col,off,r=.0052,n=22,front=0.,em=GLOSS):
    """валик по краю накладки: поперёк руки на месте u"""
    t=np.linspace(-half,half,n)+front;c=A.at(np.full(n,u),t,off);N=A.normal(np.full(n,u),t);X=A.at(np.full(n,u+.005),t,off)-A.at(np.full(n,u-.005),t,off);X/=np.linalg.norm(X,axis=1)[:,None];q=np.linspace(0,2*np.pi,7)[:-1]
    P=np.stack([c+X*(np.cos(a)*r)+N*(np.sin(a)*r) for a in q],1);m=A.mesh(P,col,None,em,70,True);z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);ref=np.repeat(c,len(q),0)
    if (z*(m.v[m.f].mean(1)-ref[m.f[:,0]])).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
    return m
def fore(A,u0,u1,t,col,off,r=.0052,n=12,em=GLOSS):
    """такой же валик вдоль руки на угле t"""
    u=np.linspace(u0,u1,n);T=np.full(n,t);c=A.at(u,T,off);N=A.normal(u,T);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];X=np.cross(N,d);q=np.linspace(0,2*np.pi,7)[:-1];P=np.stack([c+X*(np.cos(a)*r)+N*(np.sin(a)*r) for a in q],1);m=A.mesh(P,col,None,em,70,True);z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);ref=np.repeat(c,len(q),0)
    if (z*(m.v[m.f].mean(1)-ref[m.f[:,0]])).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
    return m
def shoulder(A,lea=0x4A302A,dark=0x1E1210,gold=0xE0A83C):
    """стёганый наплечник из двух частей: накладка у шеи заходит на рукав, внизу золотой обод"""
    return [*quilt(A,.150,.272,118,lea,dark,off=.013,swell=.006),*quilt(A,.088,.166,112,lea,dark,off=.026,swell=.003,stud=gold,r=.074),piping(A,.166,114,dark,.029),piping(A,.088,114,dark,.029),fore(A,.088,.166,113,dark,.028),fore(A,.088,.166,-113,dark,.028),A.band(.279,.024,.019,gold,20,em=METAL)]
