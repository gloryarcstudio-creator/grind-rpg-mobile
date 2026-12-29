"""Гранёные столбы и кристаллы со стёртыми рёбрами. Раньше столб был шестигранной призмой, а кристалл воронкой из одноцветных поясов.
Здесь у каждого угла две точки: между гранями остаётся узкая светлая фаска, свет на ней переходит с грани на грань плавно, а цвет вдоль грани меняется без ступенек.
edged собирает сетку по кольцам, column ставит базальтовый столб из кусков, gem растит кристалл."""
from sculpt import *
from props import RG,S
from own import EU
import props as PR
B='Body';unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def pairs(P,b):
    """углы многоугольника (n,2) раздваиваются: точка чуть до угла и точка чуть после, b — доля ребра"""
    P=np.asarray(P,float);Q=np.empty((2*len(P),P.shape[1]));Q[0::2]=P+(np.roll(P,1,0)-P)*b;Q[1::2]=P+(np.roll(P,-1,0)-P)*b;return Q
def edged(r,R_,face,edge,bone=B,em=None,cap=None,capem=0.):
    """R_ — кольца по 2n точек (пары у каждого угла); face и edge — цвета колец по граням и по углам (K,n,3); cap — цвет середины верха"""
    G=np.asarray(R_,float);K,m=G.shape[:2];n=m//2;v=G.reshape(-1,3);face=np.broadcast_to(face,(K,n,3));edge=np.broadcast_to(edge,(K,n,3));E_=np.zeros(K) if em is None else np.asarray(em,float);f=[];nn=[];cc=[];ee=[]
    # нормаль грани k между углами k и k+1: точки 2k+1 и 2k+2
    N=np.zeros((K-1,n,3))
    for s in range(K-1):
        for k in range(n): a,b_=2*k+1,(2*k+2)%m;x=np.cross(G[s,b_]-G[s,a],G[s+1,a]-G[s,a])+np.cross(G[s+1,b_]-G[s+1,a],G[s+1,b_]-G[s,b_]);N[s,k]=x/(np.linalg.norm(x)+1e-9)
    mid=G.mean((0,1))
    if sum(((G[s,(2*k+1)]-G[s].mean(0))@N[s,k]) for s in range(K-1) for k in range(n))<0: N=-N
    for s in range(K-1):
        for k in range(n):
            i,j=2*k+1,(2*k+2)%m;p=(k-1)%n;h=N[s,k];g=N[s,p]
            for q,no,co in(((i,j),(h,h),(face[s,k],face[s+1,k],face[s,k],face[s+1,k])),((2*k,2*k+1),(g,h),(edge[s,k],edge[s+1,k],edge[s,k],edge[s+1,k]))):
                a,b_=q;A,Bb,C,D=s*m+a,s*m+b_,(s+1)*m+b_,(s+1)*m+a
                for t,o,c in(((A,Bb,C),(no[0],no[1],no[1]),(co[0],co[2],co[3])),((A,C,D),(no[0],no[1],no[0]),(co[0],co[3],co[1]))): f.append(t);nn.append(o);cc.append(c);ee.append((E_[s]+E_[s+1])/2)
    if cap is not None:
        c=len(v);v=np.vstack([v,G[-1].mean(0)[None]]);u=np.zeros(3)
        for k in range(m): u+=np.cross(G[-1,k]-v[c],G[-1,(k+1)%m]-v[c])
        u=unit(u);u=-u if u@(v[c]-G[0].mean(0))<0 else u
        for k in range(m): f.append(((K-1)*m+k,(K-1)*m+(k+1)%m,c));nn.append((u,u,u));z=edge[-1,k//2];cc.append((z,z,cap));ee.append(capem)
    f=np.array(f);nn=np.array(nn);cc=np.clip(np.array(cc,float),0,1);x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(x,axis=1)>1e-9;bad=(x*nn.sum(1)).sum(1)<0;f[bad]=f[bad][:,::-1];nn[bad]=nn[bad][:,::-1];cc[bad]=cc[bad][:,::-1]
    return M(v,f[ok],cc[ok].mean(1),wrow(r,len(v),bone),np.array(ee)[ok],60,nn[ok],cc[ok])
# ---------- осколки и угли ----------
STONE=(0x5E5054,0x4A4044,0x6A5A5E,0x40373B);LAVA,SUN=0xFF5A14,0xFFC24A
def chip(rng,x,z,q,col=None,cuts=12,y=None,flat=.66):
    """обломок камня со стёртыми рёбрами. Мало плоскостей не всегда замыкают камень, тогда берём другие"""
    while True:
        try: m=PR.boulder((x,q*.34 if y is None else y,z),(q,q*flat,q*.86),STONE[int(rng.integers(4))] if col is None else col,int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=cuts,wear=1.10)[0]
        except Exception: continue
        return m
def ember(rng,x,z,q,y=None):
    """уголёк: снизу раскалён, сверху корка"""
    m=chip(rng,x,z,q,0x4A3438,11,y);h=m.v[m.f][...,1]-m.v[:,1].min();h=h/h.max();t=h[...,None];m.cc=np.where(t<.5,hexc(SUN)*(1-t*2)+hexc(LAVA)*t*2,hexc(LAVA)*(2-t*2)+hexc(0x5A2A26)*(t*2-1));m.em[:]=np.where(h.mean(1)<.62,.95,.55);return m
def pillow(x,y,z,r,rng,h=.42,lip=.10,cols=(0x8FB2DA,0xD4E3F2,0xFAFCFE),n=12,sz=1.,turn_=0.):
    """снежная шапка: мягкий купол с неровным краем, край свисает и синеет, макушка белая"""
    a=np.arange(n)*2*np.pi/n+rng.random()*6;p=rng.random(3)*6;g=1+.07*np.sin(a*2+p[0])+.06*np.sin(a*3+p[1]);dr=.5+.5*np.sin(a*3+p[2]);q=r*g;c,s_=np.cos(turn_),np.sin(turn_)
    def ring_(k,y_): X,Z=np.cos(a)*q*k,np.sin(a)*q*k*sz;return np.c_[x+X*c-Z*s_,np.full(n,y)+y_,z+X*s_+Z*c]
    G=[ring_(.86,-lip*r*(.6+1.6*dr)),ring_(1.03,-lip*r*(.3+1.5*dr)),ring_(1.05,h*r*.30),ring_(.84,h*r*.72),ring_(.48,h*r*.95),ring_(.02,h*r)]
    return sheet(RG,G,ramp(np.repeat(np.array([0,.25,.62,.9,1,1.])[:,None],n,1),cols),B,flip=True)
# ---------- базальт ----------
ROCKS=(0x564C5E,0x463E50,0x665A68,0x504658);HEAT,RIMS,ASHES=hexc(0xB8431E),hexc(0xA0909E),hexc(0xA39491)
def column(rng,x,z,r,h,lean=(0,0),y0=-.08,step=(.45,.85),dish=.035,chips=2,warm=.42,ash=.6,n=6,slope=.10,sink=.016,plain=False):
    """столб из кусков: на стыках тёмный желобок, рёбра стёрты, верх выбит чашей и присыпан пеплом, у земли камень прогрет"""
    a=np.arange(n)*2*np.pi/n+rng.uniform(-.13,.13,n)+(rng.uniform(-.09,.09));q=r*(1+rng.uniform(-.06,.05,n));P=np.c_[np.cos(a)*q,np.sin(a)*q];U=pairs(P,.17);base=hexc(ROCKS[int(rng.integers(4))]);tone=(.80+.40*rng.random(n))[:,None];ash=ash*rng.uniform(.35,1.15)
    tl=np.array([rng.uniform(-slope,slope),rng.uniform(-slope,slope)]);ys=[y0]
    while ys[-1]<h-.30: ys.append(min(ys[-1]+rng.uniform(*step),h))
    if h-ys[-1]>1e-6: ys[-1]=h
    drop=np.zeros(2*n)
    for _ in range(chips): k=int(rng.integers(n));d=rng.uniform(.04,.13);drop[[2*k,2*k+1]]+=d;drop[[(2*k-1)%(2*n),(2*k+2)%(2*n)]]+=d*.25
    R_=[];F=[];E_=[]
    def row(y,k,shade,lift=0.,off=(0,0),top=False):
        xz=U*k+off;Y=np.full(2*n,y)+((U@tl)*k-drop*np.clip(k*1.05,0,1) if top else 0);R_.append(np.c_[x+xz[:,0]+lean[0]*(Y/h)**1.0,Y,z+xz[:,1]+lean[1]*(Y/h)])
        t=np.clip(1-max(y,0)/warm,0,1)**1.6 if warm>0 else 0.;c=base*shade*tone*(.70+.40*np.clip(y/max(h,.6),0,1));c=c*(1-t*.85)+HEAT*(.55+.5*tone)*t*.85
        F.append(c*(1-lift)+ASHES*lift);e=c*1.10+RIMS*.09*(1-t);E_.append(e*(1-lift)+ASHES*1.04*lift)
    for i,(a0,a1) in enumerate(zip(ys[:-1],ys[1:])):
        o=rng.uniform(-.012,.012,2) if i else (0,0);k=rng.uniform(.965,1.02) if i else 1.;last=i==len(ys)-2
        if i: row(a0+.004,k-sink/r,.42,off=o);row(a0+.030,k,.92,off=o)
        else: row(a0,k,.80,off=o)
        if last:
            row(a1-.050,k,1.12,off=o,top=True);row(a1-.006,k*.90,1.34 if not plain else 1.22,.16*ash if not plain else ash*.55,off=o,top=True)
            if not plain: row(a1-dish,k*.58,.98,ash*.8,off=o,top=True)
        else: row(a1-.022,k,1.10,off=o)
    m=edged(RG,R_,np.array(F),np.array(E_),cap=ASHES*.95*ash+base*1.0*(1-ash))
    return m
# ---------- кристалл ----------
def gem(r,rng,c,d,L,w,cols,bone=B,n=5,edge=0xFFFFFF,face=.30,flat=.8,tip='blade',ems=None,bev=.13,glint=.55,at=None,rs=None):
    """кристалл из точки c вдоль d: цвет cols снизу вверх без ступенек, фаски цвета edge, одна грань ловит свет.
    tip: blade — косой скол, point — остриё, cut — плоский срез"""
    d=unit(d);c=np.asarray(c,float);x=unit(np.cross(d,V(.13,.05,1)));y=np.cross(d,x);a=(np.arange(n)+(rng.random(n)-.5)*(.44 if tip=='blade' else .14))*2*np.pi/n+rng.random()*6;P=pairs(np.c_[np.cos(a),np.sin(a)*flat],bev);way=rng.random()*6;s=P@V(np.cos(way),np.sin(way),0)[:2]
    at,rs=at or dict(blade=(0,.12,.62,.86,1.),point=(0,.14,.74,.80,1.),cut=(0,.35,.93,1.))[tip],rs or dict(blade=(.70,.96,.86,.60,.07),point=(.84,1.,.95,.90,.04),cut=(.92,1.,.98,.86))[tip]
    R_=[];F=[];E_=[];X=np.linspace(0,1,len(cols));C=np.array([hexc(q) for q in cols]);ph=rng.random()*6;tone=1+face*np.sin(np.arange(n)*2.4+ph);hi=int(np.argmax(np.sin((np.arange(n)+.5)*2*np.pi/n+a[0]-way)));e=hexc(edge)
    for i,(t,k) in enumerate(zip(at,rs)):
        h=t*L;q=c+d*h;slant=(.13*L*s*k if tip=='blade' and .5<t<1 else .045*L*s*k if tip=='cut' and t>.5 else 0)
        if tip=='blade': q=q+(x*np.cos(way)+y*np.sin(way))*w*.55*max(0,t-.62)/.38
        R_.append(q+w*k*(P[:,:1]*x+P[:,1:]*y)+d*(np.asarray(slant)[:,None] if np.ndim(slant) else 0))
        b=np.array([np.interp(t,X,C[:,j]) for j in range(3)]);f=b*tone[:,None];g=glint*np.clip((t-.10)/.7,0,1);f[hi]=f[hi]*(1-g)+e*g;F.append(f);z=(.14+.42*t)*glint/.55;E_.append(np.tile(b*(1-z)+e*z,(n,1)))
    ee=None if ems is None else np.interp(at,np.linspace(0,1,len(ems)),ems);tipc=hexc(cols[-1])*.45+e*.55
    return edged(r,R_,np.array(F),np.array(E_),bone,ee,tipc,0 if ee is None else ee[-1])
