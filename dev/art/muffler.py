"""Шарф и платок из ткани, как на портретах: широкий раструб вокруг шеи, по нему косо бегут складки с острым заломом. Складка заходит на соседнюю, к плечам сбегается в узел, спереди расходится веером.
Второй виток лежит поверх первого наискось. Свет на гранях складок ломается (нормали делятся по заломам), дно складки тёмное и тёплое, гребень светлый."""
from sculpt import *
import os
BOOK=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/cloth')
rgb=lambda c:hexc(c) if np.isscalar(c) else np.asarray(c,float)
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Mark:
    """точки вещи с весами костей: голову героя потом увеличивают, и метка должна вырасти вместе с ней"""
    def __init__(s,m): s.v=m.v.copy();s.w=m.w.copy()
FAIR=[]          # лицо лепят на скелете источника, а пишут на скелете героя, поэтому метки общие, их забирает write_model
def fair(r,m):
    """место, которое в вершинах не чернеть: нижнее веко рисует портрет, а роспись светлит не больше чем вдвое"""
    FAIR.append(Mark(m));return m
def note(r,m):
    """запомнить, где ткань со складками: сборщик не чернит её в вершинах, роспись красит мазками и тёплой тенью"""
    r.cloth=getattr(r,'cloth',[])+[Mark(m)];return m
def ease(a,m,rig,cloth,path):
    """вызывается из emdl.write_model: пишет точки ткани рядом с моделью и осветляет в них тени"""
    from scipy.spatial import cKDTree
    n=os.path.basename(path).split('.')[0];f=f'{BOOK}/{n}.npy'
    if FAIR: d,_=cKDTree(np.vstack([x.v for x in FAIR])).query(m.v);a=np.where(d<2e-4,np.maximum(a,.90),a);FAIR.clear()
    if not cloth:
        if os.path.exists(f): os.remove(f)
        return a
    os.makedirs(BOOK,exist_ok=True);c=np.vstack([x.v for x in cloth]);np.save(f,c.astype(np.float32));d,_=cKDTree(c).query(m.v);return np.where(d<2e-4,.74+.26*a,a)
def worn(name,P):
    """какие точки модели принадлежат ткани"""
    f=f'{BOOK}/{name}.npy'
    if not os.path.exists(f): return np.zeros(len(P),bool)
    from scipy.spatial import cKDTree
    return cKDTree(np.load(f)*[-1,1,1]).query(P)[0]<6e-4          # в файле модель отражена слева направо
# сечение одной складки сверху вниз: доля ширины, высота над тканью, свет (0 дно, 1 гребень)
FOLD=((.00,.08,.05),(.07,.60,.58),(.20,1.00,1.00),(.50,.86,.84),(.86,.58,.52),(.975,.34,.26))
def crisp(r,v,f,c,b,split=34.,em=0.):
    """сетка, у которой плавный свет обрывается на заломах острее split градусов"""
    v=np.asarray(v,float);f=np.asarray(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);A=np.linalg.norm(z,axis=1);ok=A>1e-10;f=f[ok];z=z[ok];u=z/A[ok][:,None];near=[[] for _ in v]
    for i,t in enumerate(f):
        for k in t: near[k].append(i)
    N=np.zeros((len(f),3,3));cs=np.cos(np.radians(split))
    for i,t in enumerate(f):
        for j,k in enumerate(t):
            q=near[k];w=u[q]@u[i]>cs;s=z[np.asarray(q)[w]].sum(0);N[i,j]=s/(np.linalg.norm(s)+1e-12)
    c=np.clip(c,0,1)[f];return M(v,f,c.mean(1),wrow(r,len(v),b) if isinstance(b,str) else b(v),np.full(len(f),float(em)),80,N,c)
def noise(rng,a,f=3,k=1.):
    """плавная волна по кругу"""
    o=0
    for i in range(1,f+1): o=o+np.sin(i*a+rng.uniform(0,6.28))*rng.uniform(.5,1)/i**.5
    return k*o/1.6
def kinks(rng,a,n):
    """ломаная по кругу: между изломами ткань плоская"""
    x=np.sort(rng.uniform(0,2*np.pi,n));y=rng.uniform(-1,1,n);return np.interp(a,np.r_[x[-1]-2*np.pi,x,x[0]+2*np.pi],np.r_[y[-1],y,y[0]])
def wrapped(r,c,top,hem,cols,b='Chest',pleats=5,seed=1,sag=(.02,.06),tilt=(0.,.10),depth=.015,rows=52,bulge=.010,lift=0.,knot=(.35,2.8),lip=.014,drift=1.3,way=1):
    """один виток. top и hem: полуоси и высота верхнего и нижнего края. knot: угол, где складки сбегаются, и насколько"""
    rng=np.random.default_rng(seed);c=V(*c);L,D=rgb(cols[0]),rgb(cols[1]);H_=np.clip(L*1.10+.03,0,1);A=np.arange(rows)*2*np.pi/rows
    fr=np.clip(np.sin(A),0,1)**1.5
    # складки ползут вдоль витка: справа видны одни, слева другие, поэтому спереди заломы идут наискось, а не кольцами
    n=int(round(pleats+2*drift));P=np.arange(n)[:,None];W=np.clip(1.25-np.abs(P-(n-1)/2-way*drift*np.cos(A+.25)[None])/(pleats/2),0,1)**.8*np.array([rng.uniform(.45,1.5)*np.clip(1+.55*noise(rng,A,3),.25,2) for _ in range(n)])
    W/=W.sum(0);E=np.vstack([np.zeros(rows),np.cumsum(W,0)]);deep=rng.uniform(.75,1.30,n);pleats=n
    K=np.array([kinks(rng,A,9) for _ in range(pleats)]);tight=1-.55*np.exp(-(((A-knot[0]+np.pi)%(2*np.pi)-np.pi)/.55)**2)
    ya=c[1]+top[2]-sag[0]*fr+tilt[0]*np.cos(A)*top[0];yb=c[1]+hem[2]-sag[1]*fr+tilt[1]*np.cos(A)*hem[0];G=[];C=[]
    for i,a in enumerate(A):
        e=V(np.cos(a),0,np.sin(a));t0=V(c[0]+np.cos(a)*top[0],ya[i],c[2]+np.sin(a)*top[1]);t1=V(c[0]+np.cos(a)*hem[0],yb[i],c[2]+np.sin(a)*hem[1]);d=t1-t0;d/=np.linalg.norm(d);n=e-d*(e@d);n/=np.linalg.norm(n);g=[];k=[]
        at=lambda v:t0+(t1-t0)*v+n*(bulge*np.sin(np.pi*min(max(v,0),1))+lift)
        nn=n;g+=[at(.10)-nn*(lip*1.6+lift)];k+=[D*.7]
        for p in range(pleats):
            h=depth*deep[p]*min(1.5,5.2*W[p,i]*(1-.9*W[p,i]))*tight[i]*(1+.35*K[p,i])
            for q,(u,z,s) in enumerate(FOLD):
                if p==0 and q==0: g.append(at(0)-n*(lift+.002));k.append(L*.75+D*.15);continue
                v=E[p,i]+(E[p+1,i]-E[p,i])*(u+(.05*K[p,i]*(0<q<5)));g.append(at(v)+n*h*z);s=np.clip(s+.16*K[p,i]*(q>1),0,1);col=D+(L-D)*s;k.append(col if q!=2 else col*.35+H_*.65)
        g+=[at(1.0)+n*depth*.25,at(.93)-n*(lift+.010)];k+=[D*.8,D*.5];G.append(g);C.append(k)
    G=np.array(G);C=np.array(C);m=G.shape[1];f=[]
    for i in range(rows):
        for j in range(m-1):
            a,b_,c_,d=i*m+j,i*m+j+1,((i+1)%rows)*m+j+1,((i+1)%rows)*m+j;f+=[[a,c_,b_],[a,d,c_]]
    v=G.reshape(-1,3);f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);mid=V(c[0],0,c[2]);q=v[f].mean(1)-mid;q[:,1]=0
    if (z*q).sum()<0: f=f[:,::-1]
    return note(r,crisp(r,v,f,C.reshape(-1,3),b))
def scarf(r,c,w=(.088,.082),cols=(0xE2AE2E,0x8E6D1D),seed=4,out=.046,high=.056,low=.040,sag=(.030,.064),side=1,pleats=(3.2,3.2),depth=.0145,b='Chest',over=.5,lean=1.,drift=1.3):
    """два витка: нижний раструб и верхний, накинутый наискось. side: на какое плечо он падает"""
    x,z=w;mx,mz=x+out*over,z+out*over
    a=wrapped(r,c,(x,z,high),(x+out*.86,z+out*.90,-low*.55),cols,b,pleats[0],seed,(sag[0],sag[1]*.80),(.06*side*lean,-.05*side*lean),depth,knot=(.30 if side>0 else 2.85,1.),drift=drift,way=side)
    o=wrapped(r,c,(mx,mz,high*.30),(x+out*1.04,z+out*1.10,-low),cols,b,pleats[1],seed+11,(sag[1]*.55,sag[1]),(-.34*side*lean,-.20*side*lean),depth,lift=.011,knot=(2.9 if side>0 else .25,1.),drift=drift,way=-side)
    return [a,o]
def tail(T,path,w,cols,off=.016,h=.013,fringe=8,rows=11,seed=3,hem=None,pleats=3,flare=(.50,.74,.92,1.06)):
    """конец шарфа на груди: складки сбегаются к шее и расходятся книзу, снизу бахрома. path: точки (u,t) на поверхности T"""
    rng=np.random.default_rng(seed);P=np.array(path,float);x=np.linspace(0,1,len(P));u=np.linspace(0,1,rows);U=np.interp(u,x,P[:,0]);TT=np.interp(u,x,P[:,1]);O=T.at(U,TT,off);N=T.normal(U,TT);d=np.gradient(O,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];X=np.cross(N,d);X/=np.linalg.norm(X,axis=1)[:,None];L,D=rgb(cols[0]),rgb(cols[1]);H_=None if hem is None else rgb(hem)
    R=w*np.interp(u,(0,.25,.6,1),flare);W=np.array([rng.uniform(.6,1.4)*(1+.30*np.sin(2.6*u+rng.uniform(0,6.28))) for _ in range(pleats)]);W/=W.sum(0);E=np.vstack([np.zeros(rows),np.cumsum(W,0)]);bend=np.interp(u,np.sort(np.r_[0,rng.uniform(.15,.9,3),1]),rng.uniform(-1,1,5));G=[];C=[]
    for i in range(rows):
        g=[O[i]-X[i]*R[i]*.96-N[i]*off*.8];k=[D*.6]
        for p in range(pleats):
            z_=h*(.55+1.3*W[p,i])*(1-.22*u[i])
            for a,z,s in FOLD:
                v=(E[p,i]+(E[p+1,i]-E[p,i])*a)*2-1;g.append(O[i]+X[i]*R[i]*(v+.05*bend[i])+N[i]*z_*(z-(.0 if a or p else -.3)));q=D+(L-D)*np.clip(s+.14*bend[i]*(z>.6),0,1)
                if H_ is not None and .78<u[i]<.96: q=H_*(.55+.55*s)
                k.append(q)
        g+=[O[i]+X[i]*R[i]*1.0+N[i]*h*.2,O[i]+X[i]*R[i]*.95-N[i]*off*.8];k+=[D*.8,D*.6];G.append(g);C.append(k)
    G=np.array(G);C=np.array(C);m=G.shape[1];f=[]
    for i in range(rows-1):
        for j in range(m-1): a,b_,c_,e=i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j;f+=[[a,b_,c_],[a,c_,e]]
    v=G.reshape(-1,3);f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (z*np.repeat(N,m,0)[f[:,0]]).sum()<0: f=f[:,::-1]
    o=[note(T.H,crisp(T.H,v,f,C.reshape(-1,3),T.w))]
    for j in range(fringe):
        a=(j+.5)/fringe*2-1;p=O[-1]+X[-1]*R[-1]*a*.94+N[-1]*h*.45;e=d[-1]+X[-1]*a*.12;q=rod(T.H,[p-e*.008,p+e*w*.34,p+e*w*rng.uniform(.58,.78)],[R[-1]*.80/fringe,R[-1]*.86/fringe,R[-1]*.14/fringe],cols[0] if hem is None else hem,'Chest',5,crease=80);q.w=T.w(q.v);o.append(q)
    return o
