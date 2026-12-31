"""Лепка моделей: гладкое объединение фигур, упрощение, цвета граней, затенение впадин и веса костей."""
import numpy as np, trimesh, fast_simplification
from skimage import measure
from scipy.spatial.transform import Rotation as R
def V(*a): return np.array(a,float)
def hexc(h): return np.array([(h>>16)&255,(h>>8)&255,h&255])/255.
def E(x,y,z): return R.from_euler('yxz',[y,x,z],degrees=True)
class P:
    """фигура: расстояние, цвет, кости"""
    def __init__(s,fn,lo,hi,col,bone,bone2=None,tfn=None,k=.06,bias=0,sub=False): s.fn=fn;s.lo=lo;s.hi=hi;s.col=hexc(col) if col is not None else None;s.b=bone;s.b2=bone2;s.t=tfn;s.k=k;s.bias=bias;s.sub=sub
def ell(c,r,col,bone,rot=None,k=.06,**o):
    c=np.array(c,float);r=np.array(r if np.ndim(r) else [r]*3,float);inv=rot.inv() if rot is not None else None
    def f(p):
        q=p-c
        if inv is not None:q=inv.apply(q)
        a=np.linalg.norm(q/r,axis=1);b=np.linalg.norm(q/(r*r),axis=1);return np.where(b>1e-9,a*(a-1)/np.maximum(b,1e-9),-r.min())
    m=r.max();return P(f,c-m,c+m,col,bone,k=k,**o)
def cone(a,b,ra,rb,col,bone,bone2=None,k=.06,flat=None,**o):
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=max(1e-9,d@d)
    S=np.ones(3) if flat is None else 1/np.array(flat,float)
    def t(p):return np.clip(((p-a)@d)/L,0,1)
    def f(p):
        h=t(p);q=(p-a-h[:,None]*d)*S;return (np.linalg.norm(q,axis=1)-(ra+(rb-ra)*h))/S.max()**.5
    m=max(ra,rb)*(1 if flat is None else max(flat));return P(f,np.minimum(a,b)-m,np.maximum(a,b)+m,col,bone,bone2,t,k=k,**o)
def box(c,h,col,bone,rot=None,rd=.02,k=.03,**o):
    c=np.array(c,float);h=np.array(h,float);inv=rot.inv() if rot is not None else None
    def f(p):
        q=p-c
        if inv is not None:q=inv.apply(q)
        q=np.abs(q)-h+rd;return np.linalg.norm(np.maximum(q,0),axis=1)+np.minimum(q.max(1),0)-rd
    m=np.linalg.norm(h);return P(f,c-m,c+m,col,bone,k=k,**o)
def tube(pts,rs,col,bone,k=.03,**o): return [cone(pts[i],pts[i+1],rs[i],rs[i+1],col,bone,k=k,**o) for i in range(len(pts)-1)]
def flatl(x):
    o=[]
    for a in x: o+=flatl(a) if isinstance(a,(list,tuple)) else [a]
    return o
class M:
    """сетка: v вершины, f треугольники, fc цвет треугольника, w веса костей, em свечение, cr угол сглаживания;
    nn и cc — свои нормали и цвета по углам треугольников (для шерсти), пусто там, где считаются сами"""
    def __init__(s,v,f,fc,w,em=None,crease=38,nn=None,cc=None): s.v=np.asarray(v,float);s.f=np.asarray(f,int);s.fc=np.asarray(fc,float);s.w=w;s.em=np.zeros(len(s.f)) if em is None else np.asarray(em,float);s.cr=np.full(len(s.f),float(crease)) if np.ndim(crease)==0 else crease;s.nn=nn;s.cc=cc
    def own(s,a): q=getattr(s,a);return np.full((len(s.f),3,3),np.nan) if q is None else q
    @staticmethod
    def join(ms):
        ms=[m for m in flatl(ms) if len(m.f)];wd=max(m.w.shape[1] for m in ms)      # кости морды дописаны в конец: у частей без них просто нули
        for m in ms:
            if m.w.shape[1]<wd: m.w=np.pad(m.w,((0,0),(0,wd-m.w.shape[1])))
        if len({m.em.ndim for m in ms})>1:
            for m in ms:
                if m.em.ndim<2: m.em=np.repeat(m.em[:,None],3,1)
        o=np.cumsum([0]+[len(m.v) for m in ms]);q=[None if all(getattr(m,a) is None for m in ms) else np.concatenate([m.own(a) for m in ms]) for a in('nn','cc')]
        return M(np.vstack([m.v for m in ms]),np.vstack([m.f+o[i] for i,m in enumerate(ms)]),np.vstack([m.fc for m in ms]),np.vstack([m.w for m in ms]),np.concatenate([m.em for m in ms]),np.concatenate([m.cr for m in ms]),*q)
    def xf(s,rot=None,t=(0,0,0),k=1): v=s.v*k; v=rot.apply(v) if rot is not None else v; s.v=v+np.array(t); s.nn=rot.apply(s.nn.reshape(-1,3)).reshape(-1,3,3) if rot is not None and s.nn is not None else s.nn; return s
def wrow(rig,n,bone,k=1.): w=np.zeros((n,len(rig.names)));w[:,rig.i(bone)]=k;return w
def evalp(ps,p): return np.array([x.fn(p) for x in ps])
def blend(D,ps):
    d=D[0].copy()
    for i in range(1,len(ps)):
        k=max(1e-4,ps[i].k);e=D[i]
        if ps[i].sub: h=np.clip(.5-.5*(d+e)/k,0,1);d=d*(1-h)-e*h+k*h*(1-h)
        else: h=np.clip(.5+.5*(d-e)/k,0,1);d=d*(1-h)+e*h-k*h*(1-h)
    return d
def split_(v,f,sel):
    """делит выбранные треугольники на четыре, соседей на два или три, чтобы не осталось щелей"""
    E=np.sort(np.stack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],1),-1);u,k=np.unique(E.reshape(-1,2),axis=0,return_inverse=True);k=k.reshape(-1,3);cut=np.zeros(len(u),bool);cut[k[sel]]=True;at=np.cumsum(cut)-1+len(v);o=[]
    for t,e in zip(f,k):
        m=[at[x] if cut[x] else -1 for x in e];n=sum(x>=0 for x in m)
        if n==0: o.append(t)
        elif n==3: o+=[[t[0],m[0],m[2]],[m[0],t[1],m[1]],[m[2],m[1],t[2]],m]
        elif n==1: i=[x>=0 for x in m].index(True);a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];o+=[[a,m[i],c],[m[i],b,c]]
        else: i=[x<0 for x in m].index(True);a,b,c=t[i],t[(i+1)%3],t[(i+2)%3];p,q=m[(i+1)%3],m[(i+2)%3];o+=[[p,c,q],[a,b,p],[a,p,q]]
    return np.vstack([v,v[u[cut]].mean(1)]),np.array(o,int)
def densify(v,f,ps,boxes):
    """сгущает сетку там, где нужна плавная форма (нос, губы), и сажает точки на саму фигуру. boxes — правила выбора по серединам треугольников"""
    F=lambda p:blend(evalp(ps,p),ps)
    for box in boxes:
        s=box(v[f].mean(1));v,f=split_(v,f,s);i=np.unique(f[box(v[f].mean(1))]);p=v[i]
        for _ in range(3): g=np.stack([F(p+d)-F(p-d) for d in np.eye(3)*.001],1)/.002;p=p-np.clip(F(p),-.004,.004)[:,None]*g/np.maximum((g*g).sum(1),.2)[:,None]
        v[i]=p
    return v,f
def sculpt(rig,parts,cell=.035,tris=1500,noise=0,seed=1,tau=.05,crease=38,em=None,jit=.05,nf=6.,smooth=0.,agg=(3,),fine=()):
    ps=flatl(parts);lo=np.min([p.lo for p in ps if not p.sub],0)-3*cell;hi=np.max([p.hi for p in ps if not p.sub],0)+3*cell
    n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=np.full(len(G),1e3);
    for i in range(0,len(G),400000): q=G[i:i+400000];d[i:i+400000]=blend(evalp(ps,q),ps)
    rng=np.random.default_rng(seed)
    if noise:
        ph=rng.random((5,3))*9;fr=(rng.random((5,3))-.5)*2*nf;d+=noise*sum(np.sin(G@fr[i]+ph[i].sum()) for i in range(5))/2.5
    v,f,_,_=measure.marching_cubes(d.reshape(n),0);v=v*cell+lo
    f=f[:,[0,2,1]] if trimesh.Trimesh(v,f,process=False).volume<0 else f
    if len(f)>tris:
        for a in agg:      # мелким фигурам нужно упрощать настойчивее, иначе остаётся вдвое больше граней
            q=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=a)
            if len(q[1])<=tris*1.12: break
        v,f=q[0].astype(float),q[1]
    if len(fine): v,f=densify(v,f,ps,fine)
    solid=[p for p in ps if not p.sub];C=v[f].mean(1);D=evalp(solid,C)-np.array([p.bias for p in solid])[:,None];b=D.argmin(0);fc=np.array([solid[i].col for i in b])*(1+(rng.random((len(f),1))-.5)*2*jit)
    D=evalp(solid,v);W=np.exp(-(D-D.min(0))/tau);w=np.zeros((len(v),len(rig.names)))
    for i,p in enumerate(solid):
        if p.b2 is None: w[:,rig.i(p.b)]+=W[i]
        else: t=p.t(v);w[:,rig.i(p.b)]+=W[i]*(1-t);w[:,rig.i(p.b2)]+=W[i]*t
    e=None if em is None else np.isin(b,[i for i,p in enumerate(solid) if getattr(p,'em',False)]).astype(float);nn=None
    if smooth:      # нормали от самой фигуры, а не от треугольников: мягкий свет и на редкой сетке
        g=np.stack([blend(evalp(ps,v+d),ps)-blend(evalp(ps,v-d),ps) for d in np.eye(3)*smooth],1);nn=(g/np.maximum(np.linalg.norm(g,axis=1),1e-9)[:,None])[f]
    return M(v,f,np.clip(fc,0,1),w/w.sum(1,keepdims=True),e,crease,nn)
# --- простые твёрдые детали: точная геометрия, одна кость
def solid(rig,v,f,col,bone,em=0,crease=20):
    f=np.asarray(f);v=np.asarray(v,float);t=trimesh.Trimesh(v,f,process=False)
    if t.is_watertight and t.volume<0: f=f[:,::-1]
    c=np.array([hexc(x) for x in col]) if np.ndim(col) else np.tile(hexc(col),(len(f),1));return M(v,f,c,wrow(rig,len(v),bone),np.full(len(f),float(em)),crease)
def loft(rig,rings,col,bone,cap=True,em=0,crease=30):
    """rings: список массивов (n,3); соединяет соседние кольца"""
    n=len(rings[0]);v=np.vstack(rings);f=[]
    for r in range(len(rings)-1):
        for i in range(n): a=r*n+i;b=r*n+(i+1)%n;c=a+n;d=b+n;f+=[[a,b,d],[a,d,c]]
    if cap:
        for r,fl in((0,1),(len(rings)-1,0)):
            v=np.vstack([v,rings[r].mean(0)]);k=len(v)-1
            for i in range(n): a=r*n+i;b=r*n+(i+1)%n;f.append([k,b,a] if fl else [k,a,b])
    c=col
    if np.ndim(col): c=[col[min(len(col)-1,r)] for r in range(len(rings)-1) for _ in range(2*n)]+([col[0]]*n+[col[-1]]*n if cap else [])
    if not cap:   # открытая оболочка: лицо наружу от своей середины
        f=np.array(f);t=v[f];o=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        if ((t.mean(1)-v.mean(0))*o).sum()<0: f=f[:,::-1]
    return solid(rig,v,f,c,bone,em,crease)
def ring(c,r,n=8,axis=(0,1,0),turn=0,sy=1):
    c=np.array(c,float);z=np.array(axis,float);z/=np.linalg.norm(z);x=np.cross(z,[0,0,1.] if abs(z[2])<.9 else [1.,0,0]);x/=np.linalg.norm(x);y=np.cross(z,x);a=np.arange(n)*2*np.pi/n+turn;return c+r*(np.cos(a)[:,None]*x+sy*np.sin(a)[:,None]*y)
def rod(rig,pts,rs,col,bone,n=7,em=0,crease=50,sy=1):
    pts=np.array(pts,float);d=np.gradient(pts,axis=0);return loft(rig,[ring(p,max(r,1e-3),n,t,sy=sy) for p,r,t in zip(pts,rs,d)],col,bone,em=em,crease=crease)
def blade(rig,a,dirv,side,L,w,t,col,edge,bone,em=0,tip=.25,curve=0):
    """клинок: светлая фаска по обеим кромкам, плоскость, посередине дол; к острию сужается плавно"""
    a=np.array(a,float);d=np.array(dirv,float);d/=np.linalg.norm(d);s=np.array(side,float);s-=d*(s@d);s/=np.linalg.norm(s);n=np.cross(d,s);v=[];f=[];c=[];q=[];K=8 if L>.26 else 5;N=8
    us=np.r_[np.linspace(0,1-tip,K-3 if K>5 else 3),1-tip+tip*np.array([.42,.74,.92] if K>5 else [.45,.82])]
    for u in us:
        e=max(0.,(u-1+tip)/tip);k=(1-.12*u)*(1-e**1.7);h=t*(1-.7*e);o=a+d*L*u+s*curve*u*u;v+=[o+s*w*k*x+n*h*y for x,y in((1,0),(.60,.92),(0,.66),(-.60,.92),(-1,0),(-.60,-.92),(0,-.66),(.60,-.92))]
    v.append(a+d*L+s*curve);T=len(v)-1;K=len(us);C=hexc(col)
    for i in range(K-1):
        for j in range(N): p=i*N+j;r=i*N+(j+1)%N;f+=[[p,r,r+N],[p,r+N,p+N]];E=j in(0,3,4,7);c+=[hexc(edge) if E else C]*2;q+=[np.tile(hexc(edge) if E else C*(.80+.30*us[i]),(3,1))]*2
    for j in range(N): f.append([(K-1)*N+j,(K-1)*N+(j+1)%N,T]);c.append(hexc(edge));q.append(np.tile(hexc(edge),(3,1)))
    f+=[[0,j+1,j] for j in range(1,N-1)];c+=[C]*(N-2);q+=[np.tile(C*.8,(3,1))]*(N-2);m=solid(rig,v,f,0xFFFFFF,bone,em,9);m.fc=np.array(c);m.cc=np.clip(np.array(q),0,1);return m
def ao(m,strength=.55,rays=40,dist=.45,ground=True):
    """затенение впадин и низа по вершинам"""
    t=trimesh.Trimesh(m.v,m.f,process=False);n=t.vertex_normals.copy();rng=np.random.default_rng(3);d=rng.normal(size=(rays,3));d/=np.linalg.norm(d,axis=1,keepdims=True)
    I=trimesh.ray.ray_pyembree.RayMeshIntersector(t);o=np.zeros(len(m.v));N=np.zeros(len(m.v))
    for r in d:
        s=np.sign(n@r);s[s==0]=1;D=r*s[:,None];c=np.abs(n@r);org=m.v+n*.012+D*.006;idx=I.intersects_first(org,D);hit=idx>=0
        if hit.any():
            loc=np.full(len(m.v),9.);tr=m.v[m.f[idx[hit]]].mean(1);loc[hit]=np.linalg.norm(tr-org[hit],axis=1);h=np.clip(1-loc/dist,0,1)**.5
        else: h=np.zeros(len(m.v))
        o+=c*h;N+=c
    a=1-strength*np.clip(o/np.maximum(N,1e-6)*1.5,0,1)
    return a
def corner_normals(v,f,cr):
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(fn,axis=1,keepdims=True);un=fn/np.maximum(ar,1e-12)
    key=np.round(v*2000).astype(int);_,ids=np.unique(key,axis=0,return_inverse=True);ids=ids.reshape(-1);inc={}
    for i,t in enumerate(f):
        for c in t: inc.setdefault(ids[c],[]).append(i)
    out=np.zeros((len(f),3,3));cs=np.cos(np.radians(cr))
    for i,t in enumerate(f):
        for k,c in enumerate(t):
            a=inc[ids[c]];g=un[a]@un[i]>=np.minimum(cs[i],cs[a])-1e-6;s=fn[a][g].sum(0);L=np.linalg.norm(s);out[i,k]=s/L if L>1e-12 else un[i]
    return out
# --- гладкие поверхности: цвет и свет по точкам, без граней
def sheet(r,G,C,b,em=0.,wrap=True,flip=False,crease=70):
    """гладкая поверхность по сетке точек G (ряды, точки): цвет C по точкам, нормали усреднены; em по рядам"""
    G=np.asarray(G,float);K,n=G.shape[:2];v=G.reshape(-1,3);C=np.asarray(C,float).reshape(-1,3);f=[];e=[];E_=np.broadcast_to(np.asarray(em,float),(K,)) if np.ndim(em)<2 else em
    for i in range(K-1):
        for j in range(n if wrap else n-1): a,b_=i*n+j,i*n+(j+1)%n;f+=[[a,b_,b_+n],[a,b_+n,a+n]];e+=[(E_[i]+E_[i+1])/2]*2
    f=np.array(f);f=f[:,::-1] if flip else f;z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.zeros_like(v)
    for k in range(3): np.add.at(nn,f[:,k],z)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;ok=np.linalg.norm(z,axis=1)>1e-9;f=f[ok];e=np.array(e)[ok];c=np.clip(C[f],0,1);m=M(v,f,c.mean(1),wrow(r,len(v),b),e,crease,nn[f],c);m.soft=np.repeat(E_,n)[f] if np.ndim(E_)==1 else None;return m
def ramp(u,cols): C=np.array([hexc(c) if np.isscalar(c) else c for c in cols]);x=np.linspace(0,1,len(C));u=np.clip(np.asarray(u,float),0,1);return np.stack([np.interp(u,x,C[:,i]) for i in range(3)],-1)
