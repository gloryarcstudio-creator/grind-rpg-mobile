"""Истлевший подол Морока: два слоя ткани глубокими складками, край изорван полосами разной ширины и каждая полоса тлеет зелёным от своего конца.
Поверх лежит узкое полотнище с золотой тесьмой и знаком: три языка холодного огня над чашей."""
from heroes import *
from dress import sway_
import polish
GOLD=0x7E5020;COAL=hexc(0x0A3226);FIRE_=hexc(0x24B868);TIP=hexc(0x6CF0A4)
S_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
SWAY=(1.06,-.13)          # все слои качаются одинаково, иначе при шаге один протыкает другой
def torn(n,rng,lo,hi,deep):
    """длины лохмотьев по кругу: полосы от lo до hi столбцов, у каждой свой скос и своя длина, между ними разрывы"""
    d=np.zeros(n);i=0
    while i<n:
        w=min(int(rng.integers(lo,hi+1)),n-i);t=(np.arange(w)+.5)/w;a=rng.uniform(.25,.75);tooth=np.where(t<a,t/a,(1-t)/(1-a))**.7;d[i:i+w]=rng.uniform(.45,1.)*tooth+.10*rng.random(w);i+=w
    return d*deep
def burn(C,t):
    """ткань C, t от 0 (целая) до 1 (кончик)"""
    a=S_(.0,.45,t)[...,None];b=S_(.42,.95,t)[...,None];c=S_(.90,1.,t)[...,None];C=C*(1-a)+COAL*a;C=C*(1-b)+FIRE_*b;return np.clip(C*(1-c)+TIP*c,0,1),np.clip(S_(.38,.98,t)*.64,0,.64)
def sheet(H,G,T,col,inner,shade,w,close=True,thick=.006):
    """сетка точек G[ряд,столбец] → ткань с изнанкой. T — насколько точка истлела, shade — светотень складок"""
    R,n=T.shape;v=G.reshape(-1,3);f=[]
    for i in range(R-1):
        for j in range(n if close else n-1): p=i*n+j;q=i*n+(j+1)%n;f+=[[p,p+n,q+n],[p,q+n,q]] if (i+j)%2 else [[p,p+n,q],[q,p+n,q+n]]
    f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (z*((v[f].mean(1)-v.mean(0)*[1,0,0])*[1,0,1])).sum()<0: f=f[:,::-1];z=-z
    nn=np.zeros_like(v)
    for j in range(3): np.add.at(nn,f[:,j],z)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;t=T.reshape(-1);c,e=burn(np.clip(hexc(col)[None]*shade.reshape(-1)[:,None],0,1),t);ci,ei=burn(np.tile(hexc(inner),(len(v),1)),t*.9);A=len(v)
    V2=np.vstack([v,v-nn*thick]);F=np.vstack([f,f[:,::-1]+A]);C=np.concatenate([c[f],ci[f[:,::-1]]]);E=np.concatenate([e[f],ei[f[:,::-1]]*.8]);N=np.concatenate([nn[f],-nn[f[:,::-1]]])
    return M(V2,F,C.mean(1),w(V2),(lambda q:np.where(q>.04,q,0))(E.mean(1)),80,N,C)
def skirt(H,col,inner,top,bot,r0,r1,seed,folds=11,n=88,rows=15,deep=.20,strips=(4,9),glow_=.30,dz=.88,bell=.8,lift=None):
    rng=np.random.default_rng(seed);a=np.arange(n)*2*np.pi/n;ph=np.sort(rng.uniform(-.30,.30,folds)+np.arange(folds))/folds*2*np.pi;am=rng.uniform(.6,1.3,folds)
    x=np.interp(a,np.r_[ph[-1]-2*np.pi,ph,ph[0]+2*np.pi],np.arange(-1,folds+1));t=x-np.floor(x);pl=(1-2*np.abs(np.sin(np.pi*t))**.75)*np.interp(x%folds,np.arange(folds+1),np.r_[am,am[0]]);d=torn(n,rng,*strips,deep)
    U=np.linspace(0,1,rows)**.92;G=np.zeros((rows,n,3));T=np.zeros((rows,n));K=np.zeros((rows,n));end=bot-d+.5*deep
    if lift is not None: end=end+lift(a)
    for i,u in enumerate(U):
        y=top+(end-top)*u;q=np.clip((top-y)/(top-bot),0,1.3);rad=(r0+(r1-r0)*q**bell)*(1+(.010+.085*q)*pl);G[i]=np.c_[np.cos(a)*rad,y,np.sin(a)*rad*dz];T[i]=np.clip(1-(y-end)/glow_,0,1);K[i]=np.clip((.72+.34*np.minimum(1,q*2.2))*(1+(.10+.30*q)*pl),.3,1.4)
    return sheet(H,G,T,col,inner,K,lambda v:sway_(H,v,*SWAY))
def banner(H,sks,col,top,bot,w0,w1,seed=5,n=13,rows=26,lift=.016,deep=.13):
    """полотнище поверх всех слоёв подола и тесьма по бокам, знак"""
    import trimesh
    from scipy.spatial import cKDTree
    from scipy.interpolate import LinearNDInterpolator
    off=np.cumsum([0]+[len(s.v) for s in sks]);SV=np.vstack([s.v for s in sks]);SF=np.vstack([s.f+o for s,o in zip(sks,off)]);I=trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(SV,SF,process=False));rng=np.random.default_rng(seed)
    W=lambda v:sway_(H,np.array(v),*SWAY)
    x=np.linspace(-1,1,n);d=deep*(.25+.75*np.abs(np.sin((x+1)*np.pi*1.5+.4)))*(1.1-.45*np.abs(x))+.02*rng.random(n);U=np.linspace(0,1,rows);X=np.zeros((rows,n));Y=np.zeros((rows,n))
    for i,u in enumerate(U): X[i]=x*(w0+(w1-w0)*u);Y[i]=top+(bot-d-top)*u
    Z=np.full((rows,n),-9.)
    for e in(-.03,-.015,0,.015,.03):
        h,ir,_=I.intersects_location(np.c_[X.ravel()+e,Y.ravel(),np.full(X.size,2.)],np.tile([0,0,-1.],(X.size,1)),multiple_hits=False);np.maximum.at(Z.reshape(-1),ir,h[:,2])
    for i in range(1,rows): Z[i]=np.maximum(Z[i],Z[i-1]+.001)          # ткань висит, внутрь не заходит
    Z=(np.pad(Z,1,mode='edge')[:-2,1:-1]+2*Z+np.pad(Z,1,mode='edge')[2:,1:-1]+np.pad(Z,1,mode='edge')[1:-1,:-2]+np.pad(Z,1,mode='edge')[1:-1,2:])/6;wave=.007*np.cos(x*7.5+.6)*S_(.1,.6,U)[:,None];Z=Z+lift+wave+.010*S_(0,.2,U)[:,None]
    G=np.stack([X,Y,Z],-1);end=(bot-d)[None];T=np.clip(1-(Y-end)/.24,0,1);K=np.clip((.80+.3*U)[:,None]*(1+30*wave),.5,1.35);o=[sheet(H,G,T,col,0x140A1E,K,W,close=False,thick=.007)]
    P=LinearNDInterpolator(G[...,:2].reshape(-1,2),Z.ravel());gold=[]
    def strand(Q,rs,c,em,sides=8,flat=.55,up=.013):
        Q=np.array([[a,b,float(P(a,b))+up] for a,b in Q]);assert np.isfinite(Q).all();q=rod(H,list(Q),rs,c,'Body',sides,em=em);from_=cKDTree(Q[:,:2]).query(q.v[:,:2])[1];h_=P(q.v[:,0],q.v[:,1]);h_=np.where(np.isfinite(h_),h_+up,Q[from_,2]);q.v[:,2]=h_+(q.v[:,2]-Q[from_,2])*flat;q.w=W(q.v);o.append(q)
    metal=polish.METAL
    for s,k in((-1,.93),(1,.93),(-1,.70),(1,.70)):          # широкая тесьма по краю и тонкий шнур рядом
        m=int(rows*(.84 if k>.8 else .74));u=U[1:m];strand([(s*k*(w0+(w1-w0)*q),top+(bot-.5*deep-top)*q) for q in u],[(.0135 if k>.8 else .0052)*(1-.5*S_(.86,1,np.array(i/(len(u)-1)))) for i in range(len(u))],GOLD,metal,up=.011)
    yc=top+(bot-top)*.50;R=(w0+w1)*.5*.56
    def fl(x0,l,b): t=np.linspace(0,1,13);return [(R*(x0+b*.16*np.sin(a*3.6)*(1-.3*a)),yc+R*(-.55+l*a)) for a in t]
    wid=lambda m:[R*m*(.25+1.0*np.sin(np.pi*min(1,t*.95+.12))**1.2)*(1-t**3)+.0012 for t in np.linspace(0,1,13)]
    for x0,l,b,m in((0,2.25,1.,.17),(-.42,1.45,-1.,.115),(.42,1.55,1.,.115)): strand(fl(x0,l,b),wid(m),0x2CD07C,.60,flat=.35)
    t=np.linspace(np.pi*1.02,np.pi*1.98,15);strand([(R*.86*np.cos(a),yc+R*(-.62+.62*np.sin(a))) for a in t],[R*(.035+.075*np.sin(np.pi*i/14)) for i in range(15)],GOLD,metal,flat=.45)
    strand([(0,yc-R*1.24),(0,yc-R*1.42),(0,yc-R*1.66),(0,yc-R*1.9)],[R*.05,R*.10,R*.07,R*.012],GOLD,metal,flat=.45)
    return o
