"""Рисунок шкуры, который видно с высоты: ремень по спине, чепрак, полосы, светлый круп, пятна.
Граница рисунка не размывается по вершинам: шкура разрезается точно по линии, и у пятна чёткий край.
Место на звере задаётся двумя числами, поэтому рисунок не зависит от его размера: s идёт вдоль хребта
(0 круп, 1 холка, дальше шея и голова), a вокруг туловища (0 хребет, .5 бок, 1 брюхо)."""
from sculpt import *
from maw import cut,pairs
import trimesh,plush
def where(r,m):
    """переводит точки зверя в (s, a); середина туловища берётся по самой шкуре"""
    p={n:r.pos[i] for i,n in enumerate(r.names)};T=[p[n] for n in('Back','Torso','Torso2','Torso3') if n in p];N=[p[n] for n in('Neck1','Neck2','Neck3','Head') if n in p]
    leg=[i for i,n in enumerate(r.names) if 'Leg' in n or n.startswith('FF') or n.startswith(('Tail','Ear','Head','Maw','Neck'))];body=m.v[m.w[:,leg].sum(1)<.45];C=[]
    for q in T:
        k=body[(np.abs(body[:,2]-q[2])<.09*max(1.,p['Back'][1]))&(np.abs(body[:,0])<.12*p['Back'][1]+.05)];C.append(V(0,(k[:,1].min()+k[:,1].max())/2 if len(k)>3 else q[1],q[2]))
    e=V(0,C[0][1],min(body[:,2].min(),C[0][2]-.05));L=np.array([e]+C+N);d=np.linalg.norm(np.diff(L,axis=0),axis=1);S=np.r_[0,np.cumsum(d)];full=S[len(C)];S=S/full
    def f(v):
        v=np.atleast_2d(v);best=np.full(len(v),1e9);s=np.zeros(len(v));a=np.zeros(len(v));rad=np.zeros(len(v))
        for i in range(len(L)-1):
            t=np.clip(((v-L[i])@(L[i+1]-L[i]))/d[i]**2,0 if i else -1,1);c=L[i]+(L[i+1]-L[i])*t[:,None];D=np.linalg.norm(v-c,axis=1);u=(L[i+1]-L[i])/d[i];up=np.array([0,u[2],-u[1]]);k=D<best-1e-9
            best[k]=D[k];s[k]=(S[i]+(S[i+1]-S[i])*t)[k];a[k]=(np.arctan2(np.abs(v[:,0]),(v-c)@up)/np.pi)[k]
        return s,a
    f.top=S[-1];return f
def part(r,m,*heads):
    """доля костей, чьи имена начинаются так: 1 на самой шее, 0 в стороне"""
    i=[k for k,n in enumerate(r.names) if any(n.startswith(h) for h in heads)];return m.w[:,i].sum(1)
class Skin:
    """что знает рисунок о каждой точке: s, a, сторона x, высота y, доли костей и ровный шум"""
    def __init__(s,r,m,at): s.r=r;s.m=m;s.s,s.a=at(m.v);s.x,s.y,s.z=m.v.T;s.side=np.sign(s.x)
    def on(s,*h): return part(s.r,s.m,*h)
    def zig(s,n,ph=0.): t=(s.s*n+ph)%1;return np.abs(t-.5)*4-1                 # зубцы вдоль спины, от -1 до 1
    def wave(s,n,ph=0.): return np.sin(s.s*n*6.283+ph+s.side*.7)
def stripes(q,n,wide,low,lean=1.6,ph=0.,s0=-.15,s1=1.05):
    """поперечные полосы клином от хребта вниз"""
    t=(q.s*n+q.a*lean+ph)%1;return np.minimum(wide*(1-q.a/low)-np.abs(t-.5),np.minimum(q.s-s0,s1-q.s))
def lum(c): return np.asarray(c)@np.array([.3,.59,.11])
def corners(m):
    c=np.repeat(m.fc[:,None],3,1).astype(float)
    if m.cc is not None: k=np.isnan(m.cc);c=np.where(k,c,m.cc)
    return c
def tone(c,base,new,keep=.8):
    """новый цвет с прежними светом и тенью: где шкура была темнее своей масти, темнее и рисунок"""
    k=np.clip(lum(c)/max(.02,lum(base)),.62,1.35)**keep;n=hexc(new);return np.clip(n*k[...,None],0,1)
def refine(m,r,f,at,rounds=2):
    """дробит только те треугольники, внутри которых узор тоньше самого треугольника: иначе полоса между углами потеряется"""
    E=[(0,1),(1,2),(2,0)]
    for _ in range(rounds):
        val=lambda p,w:f(Skin(r,M(p,np.zeros((0,3),int),np.zeros((0,3)),w),at))
        d=val(m.v,m.w)[m.f];P=m.v[m.f];W=m.w[m.f];n=len(m.f);bad=np.zeros(n,bool)
        for i,j in E: q=val((P[:,i]+P[:,j])/2,(W[:,i]+W[:,j])/2);bad|=(np.sign(d[:,i])==np.sign(d[:,j]))&(np.sign(q)!=np.sign(d[:,i]))
        q=val(P.mean(1),W.mean(1));bad|=(np.abs(np.sign(d).sum(1))==3)&(np.sign(q)!=np.sign(d[:,0]))
        if not bad.any(): break
        B=np.array([[[1,0,0],[.5,.5,0],[.5,0,.5]],[[.5,.5,0],[0,1,0],[0,.5,.5]],[[.5,0,.5],[0,.5,.5],[0,0,1]],[[.5,.5,0],[0,.5,.5],[.5,0,.5]]]);g=lambda a:np.einsum('kab,nbc->nkac',B,a[bad]).reshape(-1,3,a.shape[-1]);o=len(m.v);k=bad.sum()*4;rep=lambda a:np.concatenate([a[~bad],np.repeat(a[bad],4,0)])
        nn=g(m.nn);nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-9)
        m=M(np.vstack([m.v,g(P).reshape(-1,3)]),np.vstack([m.f[~bad],o+np.arange(k*3).reshape(-1,3)]),rep(m.fc),np.vstack([m.w,g(W).reshape(k*3,-1)]),rep(m.em),rep(m.cr),np.concatenate([m.nn[~bad],nn]),np.concatenate([m.cc[~bad],g(m.cc)]))
    return m
def lay(f,col,em,fur,sk,lab,keep):
    """рисунок на настоящих клоках: каждый красится целиком по своему корню"""
    if sk is None: return
    on=f(sk)[lab]>0
    if on.any(): fur.cc=fur.cc.copy();fur.fc=fur.fc.copy();fur.em=fur.em.copy();fur.cc[on]=tone(fur.cc[on],fur.fc[on].mean(0),col,keep);fur.fc[on]=hexc(col);fur.em[on]=np.maximum(fur.em[on],em)
def cloud(r,b,marks,at,keep):
    """гладкая шкура (версия 372) не режется по рисунку: масть хранит облако точек, по нему kit.py красит каждую прядь. Цвет вершин плавный и не темнее половины самой светлой масти рядом, дальше лист не осветлит"""
    from fur import VEST;from scipy.spatial import cKDTree
    n=np.zeros(len(b.v));C=np.zeros((len(b.v),3))
    for j in range(3): np.add.at(C,b.f[:,j],b.cc[:,j]);np.add.at(n,b.f[:,j],1)
    v,f,w=b.v,b.f,np.c_[b.w,C/np.maximum(n,1)[:,None]]
    for _ in range(2): E=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,k=np.unique(E,axis=0,return_inverse=True);k=k.ravel();N=len(v);F=len(f);x,y,z=k[:F]+N,k[F:2*F]+N,k[2*F:]+N;v=np.vstack([v,(v[u[:,0]]+v[u[:,1]])/2]);w=np.vstack([w,(w[u[:,0]]+w[u[:,1]])/2]);f=np.vstack([np.c_[f[:,0],x,z],np.c_[x,f[:,1],y],np.c_[z,y,f[:,2]],np.c_[x,y,z]])
    C=w[:,-3:].copy();q=Skin(r,M(v,f[:1],np.zeros((1,3)),w[:,:-3]),at)
    for mk in marks:
        if len(mk)>2 and mk[2]: continue
        on=mk[0](q)>0
        if on.any(): C[on]=tone(C[on],C[on].mean(0),mk[1],keep)
    R=.30*VEST['L'];B=cKDTree(v).query_ball_point(b.v,R);S=np.array([np.maximum(C[i].mean(0),C[i].max(0)*.60) if len(i) else C[j] for j,i in enumerate(B)]);b.cc=S[b.f];b.fc=b.cc.mean(1);VEST['Q'],VEST['CQ']=v,C
def wear(r,b,fur,marks,at=None,keep=.8):
    """marks: [(поле, цвет[, свечение])]. Поле получает Skin и возвращает число в каждой точке: где оно больше нуля, там рисунок. Прядь красится целиком по своему корню, и край выходит ворсистым"""
    at=at or where(r,b);n=plush.soft(b);b.nn=n if b.nn is None else np.where(np.isnan(b.nn),n,b.nn);b.cc=plush.melt(b,corners(b),live=b.em<=0)
    if fur is not None and len(fur.f):
        lab=trimesh.graph.connected_component_labels(pairs(fur.f),node_count=len(fur.f));first=np.full(lab.max()+1,1<<30);np.minimum.at(first,lab,fur.f.min(1));root=M(fur.v[first],np.zeros((0,3),int),np.zeros((0,3)),fur.w[first]);fur.cc=corners(fur);sk=Skin(r,root,at)
    import fur as _f;soft=bool(_f.VEST)
    if soft: cloud(r,b,marks,at,keep)
    for mk in marks:
        f,col,*o=mk;em=o[0] if o else 0.
        if soft and not em: lay(f,col,em,fur,sk if fur is not None and len(fur.f) else None,lab if fur is not None and len(fur.f) else None,keep);continue
        b=refine(b,r,f,at);d=f(Skin(r,b,at));d=np.where(np.abs(d)<1e-5,1e-5,d);t=np.ones(len(b.f),bool);up,lo,_=cut(b,t,d);up=[q for q in up if q is not None and len(q.f)];lo=[q for q in lo if q is not None and len(q.f)]
        for q in up: q.cc=tone(q.cc,q.fc.mean(0),col,keep);q.fc=np.repeat(hexc(col)[None],len(q.f),0);q.em=np.maximum(q.em,em)
        b=M.join(up+lo)
        if fur is not None and len(fur.f):
            on=f(sk)[lab]>0
            if on.any(): fur.cc=fur.cc.copy();fur.fc=fur.fc.copy();fur.em=fur.em.copy();fur.cc[on]=tone(fur.cc[on],fur.fc[on].mean(0),col,keep);fur.fc[on]=hexc(col)
    return b,fur
def dabs(r,b,places,size,col,em=0.,at=None,n=6,seed=3,long=1.15):
    """пятна на шкуре: плоские многоугольники, прижатые к ней. places: [(s, a, сторона[, размер])]"""
    at=at or where(r,b);s,a=at(b.v);x=b.v[:,0];N=corner_normals(b.v,b.f,b.cr);vn=np.zeros_like(b.v)
    for k in range(3): np.add.at(vn,b.f[:,k],N[:,k])
    vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9);T=trimesh.Trimesh(b.v,b.f,process=False);rng=np.random.default_rng(seed);o=[];used=np.zeros(len(b.v),bool);used[b.f.ravel()]=True
    leg=part(r,b,*[q for q in r.names if 'Leg' in q or q[:2]=='FF'])
    for q in places:
        S,A,sg,*z=q;z=size*(z[0] if z else 1.);d=(s-S)**2*1.4+(a-A)**2*2.+(x*sg<-1e-3)*9+(leg>.6)*9;d[~used]=99;i=int(d.argmin());p=b.v[i];nn=vn[i];u=np.cross(nn,V(0,0,1.));u/=np.linalg.norm(u)+1e-9;w=np.cross(u,nn);t0=rng.uniform(0,6.28);pt=[]
        for k in range(n): g=t0+k*6.283/n;e=z*rng.uniform(.8,1.15);pt.append(p+u*np.cos(g)*e*.98/long+w*np.sin(g)*e*long)
        pt=np.array([p]+pt);c,_,_=trimesh.proximity.closest_point(T,pt);v=c+nn*size*.07;f=[[0,k+1,(k+1)%n+1] for k in range(n)]
        if np.cross(v[f[0][1]]-v[0],v[f[0][2]]-v[0])@nn<0: f=[t[::-1] for t in f]
        c=hexc(col);o.append(M(v,f,[c]*n,np.repeat(b.w[i][None],n+1,0),np.full(n,em),60,np.repeat(np.repeat(nn[None],3,0)[None],n,0)))
    return M.join(o)
