"""Гладкие части для панцирей и тел: трубка по кривой, членик, сустав, шип, пластина, ступень, щиток-подушка, камешек.
Свет на них берётся от самой фигуры, цвет идёт плавно, поэтому и редкая сетка не выглядит гранёной. Пользуются sting.py, shelled.py, briar.py."""
import wood
from own import *
from sculpt import sheet,ramp,sculpt as sculpt_
mix=tuple_mix;B='Body'
def tone(m,s=1.): m.fc=np.clip(m.fc*s,0,1);m.cc=None if m.cc is None else np.clip(m.cc*s,0,1);return m
def hose(r,pts,rs,cols,bone,n=8,sub=3,sy=1.,up=(0,1,0),keel=(),lit=.34,spots=None,flat=False):
    """гладкая трубка по кривой: толщина и цвет идут плавно, верх светлее низа. keel — (угол, высота, ширина) рёбер вдоль спины; spots(u, угол) — множитель цвета"""
    from scipy.interpolate import PchipInterpolator as PI
    pts=np.array(pts,float);k=np.arange(len(pts));X=pts if flat else wood.smooth(pts,sub);u=np.linspace(0,len(pts)-1,len(X));q=np.maximum(PI(k,rs)(u),.0015);z=np.gradient(X,axis=0);z/=np.linalg.norm(z,axis=1)[:,None]+1e-9
    t=np.arange(n)*2*np.pi/n;f=1+sum(h*np.exp(-(((np.degrees(t)-c+180)%360-180)/w)**2) for c,h,w in keel) if keel else np.ones(n);U=V(*up)[None]-z*(z@V(*up))[:,None];U/=np.linalg.norm(U,axis=1)[:,None]+1e-9;W=np.cross(U,z)
    G=X[:,None]+(q[:,None]*f)[...,None]*(np.sin(t)[None,:,None]*W[:,None]+np.cos(t)[None,:,None]*U[:,None]*sy);C=ramp(u/(len(pts)-1),cols)[:,None]*(1-lit*.55+lit*(np.cos(t)*.5+.5)+(f-1)*3.)[None,:,None]
    if spots: C=C*np.array([[spots(a/(len(pts)-1),(np.degrees(b)+180)%360-180) for b in t] for a in u])[...,None]
    m=sheet(r,G,C,bone)
    if (m.nn[0,0]@(m.v[m.f[0,0]]-X[0]))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return m
def bead(r,p0,p1,w,prof,cols,bone,n=14,sy=1.,up=(0,1,0),keel=(),spots=None,lit=.40):
    """членик: тело вращения вдоль p0-p1, prof — (место, толщина), цвет по месту: cols — (место, цвет)"""
    p0,p1=V(*p0),V(*p1);A=[q for q,_ in prof];X=np.array([p0+(p1-p0)*q for q in A]);z=(p1-p0)/np.linalg.norm(p1-p0);U=V(*up)-z*(z@V(*up));U/=np.linalg.norm(U);W=np.cross(U,z);t=np.arange(n)*2*np.pi/n;d=np.degrees(t);f=1+sum(h*np.exp(-(((d-c+180)%360-180)/q)**2) for c,h,q in keel) if keel else np.ones(n)
    G=np.array([x+w*k*f[:,None]*(np.sin(t)[:,None]*W+np.cos(t)[:,None]*U*sy) for x,(_,k) in zip(X,prof)]);cx=[q for q,_ in cols];cv=np.array([hexc(c) for _,c in cols]);C=np.stack([np.interp(A,cx,cv[:,i]) for i in range(3)],1)[:,None]*(1-lit*.55+lit*(np.cos(t)*.5+.5)+(f-1)*2.8)[None,:,None]
    if spots: C=C*np.array([[spots(q,(b+180)%360-180) for b in d] for q in A])[...,None]
    m=sheet(r,G,C,bone)
    if (m.nn[len(m.f)//2,0]@(m.v[m.f[len(m.f)//2,0]]-(p0+p1)/2))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return m
def ball(r,c,h,col,bone,top=1.25,low=.7,n=8,m_=4,rot=None):
    """гладкий сустав: шар с тёмным низом и светлым верхом"""
    c=V(*c);h=V(*h);t=np.arange(n)*2*np.pi/n;G=[];C=[]
    for i in range(m_+1): a=np.pi*i/m_;q=np.c_[np.sin(a)*np.cos(t),np.full(n,np.cos(a)),np.sin(a)*np.sin(t)]*h;G.append(c+(rot.apply(q) if rot is not None else q));C.append(np.tile(hexc(col)*(low+(top-low)*(np.cos(a)*.5+.5)),(n,1)))
    g=sheet(r,G,np.array(C),bone)
    if (g.nn[len(g.f)//2,0]@(g.v[g.f[len(g.f)//2,0]]-c))<0: g.f=g.f[:,::-1];g.cc=g.cc[:,::-1];g.nn=-g.nn[:,::-1]
    return g
def thorn(r,q,d,l,w,cols,bone,lean=(0,0,0),n=4):
    """шип: гладкий загнутый конус"""
    q,d,e=V(*q),V(*d),V(*lean);return hose(r,[q-d*w*.8,q+d*l*.55+e*.35,q+d*l+e],[w,w*.62,.0015],cols,bone,n,1,lit=.15,up=(.13,.2,1))
def plate(r,rows,C,bone,N=17,a=100,keel=((0,.06),(42,.05),(-42,.05)),back=.05,lip=3):
    """выгнутая пластина с плавным рисунком: rows — (z, полуширина, высота, низ), C[i](угол) — цвет ряда; последние lip рядов — загнутый край отдельной полосой"""
    t=np.linspace(-a,a,N);R0=np.radians(t);q=1+sum(d*np.exp(-((t-c)/9.)**2) for c,d in keel);G=np.array([np.c_[w*np.sin(R0)*q,y+h*np.cos(R0)*q,z-back*(np.abs(t)/a)**2] for z,w,h,y in rows]);K=np.array([[hexc(f(x)) if np.isscalar(f(x)) else f(x) for x in t] for f in C]);o=[];n=len(rows)
    for i,j in((0,n-lip),(n-lip-1,n)):
        m=sheet(r,G[i:j],K[i:j],bone,wrap=False);c=V(0,rows[0][3]-.05,(rows[0][0]+rows[-1][0])/2)
        if i==0 and (m.nn[len(m.f)//2,0]@(m.v[m.f[len(m.f)//2,0]]-c))<0 or i and o and flip: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1];flip=True
        elif i==0: flip=False
        o.append(m)
    return o
def step(r,c,prof,cols,bone,n=20,k=5.,em=0.):
    """ступень со скруглёнными углами: prof — (высота, полуширина), cols — цвет по рядам, грани чуть темнее рёбер"""
    t=(np.arange(n)+.5)*2*np.pi/n;x,z=np.sin(t),np.cos(t);q=(np.abs(x)**k+np.abs(z)**k)**(-1/k);e=.90+.22*((q-1)/(q.max()-1))**1.5;G=np.array([V(*c)+np.c_[x*q*w,np.full(n,y),z*q*w] for y,w in prof]);C=np.array([hexc(a)[None]*e[:,None] for a in cols])
    m=sheet(r,G,C,bone,em);i=n//2*2
    if (m.nn[i,0]@(m.v[m.f[i,0]]-V(*c)-V(0,prof[0][0],0)))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return [m]
def pebble(r,c,h,col,bone,seed=1,rot=None,j=.10,em=0.,n=8,m_=4,top=1.22,low=.66,flat=0.):
    """неровный гладкий камешек, шляпка или сустав: шар с волнами, тёмным низом и светлым верхом. flat поднимает дно"""
    rng=np.random.default_rng(seed);c=V(*c);h=V(*h);t=np.arange(n)*2*np.pi/n;w=[rng.random()*6 for _ in range(4)];G=[];C=[];K=hexc(col)
    for i in range(m_+1):
        a=np.pi*i/m_;f=1+j*(np.sin(2*t+w[0]+a*2)*.6+np.sin(3*t+w[1]-a)*.4);y=np.cos(a);y=y if y>0 else y*(1-flat);q=np.c_[np.sin(a)*np.cos(t)*f,np.full(n,y)*(1+j*.5*np.sin(t+w[2])),np.sin(a)*np.sin(t)*f]*h
        G.append(c+(rot.apply(q) if rot is not None else q));C.append(np.tile(K*(low+(top-low)*(np.cos(a)*.5+.5)),(n,1))*(1+.05*np.sin(2*t+w[3]))[:,None])
    g=sheet(r,G,np.array(C),bone,em);i=len(g.f)//2
    if (g.nn[i,0]@(g.v[g.f[i,0]]-c))<0: g.f=g.f[:,::-1];g.cc=g.cc[:,::-1];g.nn=-g.nn[:,::-1]
    return g
def pillow(r,F,poly,prof,bone,em=0.,tilt=None,c=None,crease=60):
    """щиток: многоугольник в развёртке F(p,q,подъём), prof — (доля размера, подъём, цвет) от края к середине; tilt(точка) добавляет подъём"""
    P=np.array(poly,float);n=len(P);c=P.mean(0) if c is None else np.array(c,float);tl=tilt or (lambda q:0.);G=[];C=[];E=[]
    for k,l,col in prof: Q=[c+(q-c)*k for q in P];G.append([F(*q,l+tl(q)*min(1,k*1.0)) for q in Q]);C.append(np.tile(col if isinstance(col,np.ndarray) else hexc(col),(n,1)))
    m=sheet(r,G,np.array(C),bone,em,crease=crease);i=len(m.f)-1;o=F(*c,-.25)
    if (m.nn[i,0]@(m.v[m.f[i,0]]-o))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return m
def rounded(P,k=.24,cut=.30):
    """скругляет углы многоугольника; длинные стороны получают точку посередине"""
    P=np.array(P,float);o=[]
    for a,b,c in zip(np.roll(P,1,0),P,np.roll(P,-1,0)): o+=[b+(a-b)*k,b+(c-b)*k]
    return np.array(o)
