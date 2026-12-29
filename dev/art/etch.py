"""Заполняет голые места готовых предметов: находит самый большой пустой круг (blank.py) и кладёт туда рисунок по материалу, потом
следующий, пока пустых мест крупнее GOAL не останется. Рисунок лежит точно на гранях, форма и тень предмета не меняются.

OUT=models python etch.py ИМЯ…      что и чем покрывать, описано в WHAT внизу

Запускается один раз последним: lean.py, trim.py, dusk.py, etch.py, press.py. Чтобы повторить, сначала верните файл до etch.py."""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from lean import surface,pack,merge
import blank
OUT=os.environ.get('OUT','out')+'/env'
H=lambda x:np.array([x>>16&255,x>>8&255,x&255],float)
def unit(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
class Thing:
    """поверхность, на которую кладут рисунок"""
    def __init__(s,name):
        s.name=name;s.b=open(f'{OUT}/{name}.bytes','rb').read();s.P,s.sc,s.N,s.C,s.S,s.T,s.end=surface(s.b,8,0);s.V=s.P*s.sc;s.N=unit(s.N);t=s.V[s.T];s.F=unit(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]))
        if (s.F*s.N[s.T].mean(1)).sum()<0: s.F=-s.F;s.flip=True
        else: s.flip=False
        s.v=[];s.n=[];s.c=[];s.t=[];s.k=0;s.t0=len(s.T);s.free=[]
    def put(s,v,n,c,t):
        s.v.append(np.asarray(v,float));s.n.append(np.asarray(n,float));s.c.append(np.asarray(c,float));s.t.append(np.asarray(t,int)+s.k);s.k+=len(v)
    def save(s):
        if s.k:
            v=np.vstack(s.v);r=max(1,np.abs(v).max()/s.sc/32700);s.sc*=r;s.P=np.round(s.P/r).astype(int);t=np.vstack(s.t);t=t[:,::-1] if s.flip else t;v=np.round(v/s.sc).astype(int);none=np.zeros((len(v),0),int)
            p,_,n,c,_,t=merge(v,s.sc,unit(np.vstack(s.n)),np.round(np.clip(np.vstack(s.c),0,255)).astype(int),none,t);P=np.vstack([s.P,p]);N=np.vstack([s.N,n]);C=np.vstack([s.C,c]);T=np.vstack([s.T,t+len(s.P)])
        else: P,N,C,T=s.P,s.N,s.C,s.T
        assert len(P)<65500;open(f'{OUT}/{s.name}.bytes','wb').write(s.b[:8]+pack(P,s.sc,N,C,np.zeros((len(P),0),int),T)+s.b[s.end:]);return s.name,s.t0,len(T),len(s.V),len(P)
class Spot:
    """место на предмете: точка, нормаль и две оси вдоль поверхности. up — ось, которая смотрит в гору (на крыше) или на север"""
    def __init__(s,thing,at,n,turn=0.,face=.45):
        s.o=thing;s.at=np.array(at,float);s.n=unit(np.array(n,float));up=np.array([0,1.,0]) if s.n[1]<.96 else np.array([0,0,-1.]);u=np.cross(up,s.n);u=unit(u);w=np.cross(s.n,u);c,q=np.cos(turn),np.sin(turn);s.u=u*c+w*q;s.w=w*c-u*q
        o=thing;d=o.V-s.at;s.q=np.c_[d@s.u,d@s.w,d@s.n];s.on=np.nonzero(o.F@s.n>face)[0];t=s.q[o.T[s.on]];s.lo=t.min(1);s.hi=t.max(1);s.tri=t
        e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0];s.det=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]
    def under(s,p,pad=0):
        """верхняя грань под точкой и высота"""
        m=np.nonzero((s.lo[:,0]<=p[0])&(s.hi[:,0]>=p[0])&(s.lo[:,1]<=p[1])&(s.hi[:,1]>=p[1])&(abs(s.det)>1e-12))[0]
        if not len(m): return None
        t=s.tri[m];e1,e2=t[:,1]-t[:,0],t[:,2]-t[:,0];x,y=p[0]-t[:,0,0],p[1]-t[:,0,1];a=(x*e2[:,1]-y*e2[:,0])/s.det[m];b=(e1[:,0]*y-e1[:,1]*x)/s.det[m];k=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1+1e-6)
        if not k.any(): return None
        z=(t[:,0,2]+a*e1[:,2]+b*e2[:,2]);z=np.where(k,z,-9e9);i=z.argmax();return m[i],z[i],a[i],b[i]
    def flat(s,poly,paint,tilt=(0,0),lift=.005,glow=None,deep=.05):
        """выпуклый многоугольник по граням. paint: число (во сколько раз темнее или светлее), цвет, или функция (цвет, места)"""
        poly=np.asarray(poly,float);lo,hi=poly.min(0),poly.max(0);o=s.o;a=((poly[:,0]*np.roll(poly[:,1],-1)-poly[:,1]*np.roll(poly[:,0],-1)).sum())
        if abs(a)<1e-9: return
        if a<0: poly=poly[::-1]
        for i in np.nonzero((s.lo[:,0]<hi[0])&(s.hi[:,0]>lo[0])&(s.lo[:,1]<hi[1])&(s.hi[:,1]>lo[1])&(abs(s.det)>1e-12))[0]:
            q=poly;t=s.tri[i];k=s.det[i]>0
            for j in range(3):
                A,B=t[j,:2],t[(j+1)%3,:2];h=((B[0]-A[0])*(q[:,1]-A[1])-(B[1]-A[1])*(q[:,0]-A[0]))*(1 if k else -1);r=[]
                for m in range(len(q)):
                    m2=(m+1)%len(q)
                    if h[m]>=0: r.append(q[m])
                    if h[m]*h[m2]<0: r.append(q[m]+(q[m2]-q[m])*h[m]/(h[m]-h[m2]))
                q=np.array(r)
                if len(q)<3: break
            if len(q)<3: continue
            if abs((q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)).sum())<3e-6: continue
            e1,e2=t[1]-t[0],t[2]-t[0];x,y=(q-t[0,:2]).T;a=(x*e2[1]-y*e2[0])/s.det[i];b=(e1[0]*y-e1[1]*x)/s.det[i];z=t[0,2]+a*e1[2]+b*e2[2];m=q.mean(0);g=s.under(m)
            if g is None or g[1]>z.mean()+.004 or z.mean()<-deep-9*deep*(np.abs(m).max()): continue
            I=o.T[s.on[i]];W=np.c_[1-a-b,a,b];n=unit(W@o.N[I]);c=W@o.C[I].astype(float);n=unit(n+s.u*tilt[0]+s.w*tilt[1]);v=s.at+q[:,:1]*s.u+q[:,1:]*s.w+z[:,None]*s.n+o.F[s.on[i]]*lift
            c[:,:3]=paint(c[:,:3],q) if callable(paint) else c[:,:3]*paint if np.isscalar(paint) else np.asarray(paint,float)
            if glow is not None: c[:,3]=glow
            o.put(v,n,c,[[0,j,j+1] for j in range(1,len(q)-1)])
    def band(s,p,w0,w1,paint,tilt=0,**k):
        """лента вдоль ломаной p от отступа w0 до w1 (числа или по точке). tilt наклоняет нормаль поперёк: валик или жёлоб"""
        p=np.asarray(p,float);n=len(p);d=unit(np.gradient(p,axis=0));x=np.c_[-d[:,1],d[:,0]];w0,w1=np.broadcast_to(w0,n),np.broadcast_to(w1,n);a,b=p+x*w0[:,None],p+x*w1[:,None]
        for i in range(n-1): m=unit(x[i]+x[i+1]);s.flat([a[i],b[i],b[i+1],a[i+1]],paint,m*tilt,**k)
    def lump(s,p,r,c,rng,h=.6):
        """камешек: шесть граней по кругу и макушка"""
        g=s.under(p)
        if g is None: return
        k=6;a=np.arange(k)*2*np.pi/k+rng.random();q=r*rng.uniform(.8,1.15,k);z=g[1];L=np.c_[p[0]+np.cos(a)*q,p[1]+np.sin(a)*q,np.full(k,z-.02)];M=np.c_[p[0]+np.cos(a)*q*.62,p[1]+np.sin(a)*q*.62,z+r*h*rng.uniform(.75,1.1,k)];top=np.array([[p[0],p[1],z+r*h*1.12]])
        w=lambda Q:s.at+Q[:,:1]*s.u+Q[:,1:2]*s.w+Q[:,2:]*s.n;L,M,top=w(L),w(M),w(top);ce=(L.mean(0)+top[0])/2
        for i in range(k):
            j=(i+1)%k
            for f,z in(([L[i],L[j],M[j],M[i]],.86),([M[i],M[j],top[0]],1.08)):
                f=np.array(f);n=unit(np.cross(f[1]-f[0],f[2]-f[0]));f=f if n@(f.mean(0)-ce)>0 else f[::-1];n=n if n@(f.mean(0)-ce)>0 else -n;s.o.put(f,np.tile(n,(len(f),1)),np.tile(np.r_[np.asarray(c)*z*rng.uniform(.94,1.06),255],(len(f),1)),[[0,q_,q_+1] for q_ in range(1,len(f)-1)])
    def blade(s,p,l,w,c,rng,lean=.5):
        """сухая травинка, видна с двух сторон"""
        g=s.under(p)
        if g is None: return
        a=rng.uniform(0,6.283);d=np.array([np.cos(a),0,np.sin(a)]);r=s.at+p[0]*s.u+p[1]*s.w+g[1]*s.n;x=np.array([-d[2],0,d[0]])*w;m=r+d*l*lean*.35+[0,l*.6,0];e=r+d*l*lean+[0,l,0];f=np.array([r-x,r+x,m+x*.8,m-x*.8,e]);T=np.array([[0,1,2],[0,2,3],[3,2,4]]);n=np.tile(unit(np.array([0,1.,0])+d*.3),(5,1));k=np.c_[np.outer([.62,.62,1,1,1.2],c),np.full(5,255)];s.o.put(f,n,k,T);s.o.put(f,n,k,T[:,::-1])
def walk(rng,a,b,n=6,j=.16):
    """ломаная трещины от a к b"""
    a,b=np.array(a,float),np.array(b,float);t=np.linspace(0,1,n);d=b-a;x=np.array([-d[1],d[0]]);k=np.r_[0,rng.uniform(-j,j,n-2),0];return a+t[:,None]*d+k[:,None]*x
def crack(s,rng,R,w=.020,dark=.55,edge=1.16,arms=2,glow=None,hot=None,turn=None):
    """трещина: тёмное дно, светлая кромка с одной стороны, один-два ответвления"""
    a=rng.uniform(0,6.283) if turn is None else turn;d=np.array([np.cos(a),np.sin(a)]);p=walk(rng,-d*R*1.02,d*R*.92,7);L=[(p,w)]
    for k in range(arms):
        i=(2,4,3)[k];g=a+(1 if k%2 else -1)*rng.uniform(.7,1.15);L.append((walk(rng,p[i],p[i]+np.array([np.cos(g),np.sin(g)])*R*rng.uniform(.5,.75),4),w*.7))
    for p,w in L:
        q=np.linspace(1,.12,len(p))*w
        if hot is not None: s.band(p,-q*1.9,q*1.9,lambda c,x:c*.55+np.asarray(hot)*.20);s.band(p,-q*.62,q*.62,hot,glow=glow,lift=.010)
        else: s.band(p,-q*.5,q*.5,dark,-.5);s.band(p,q*.5,q*1.25,edge,.35)
def chips(s,rng,R,n=2,k=(.90,1.10)):
    """сколы: неровные площадки, чуть иначе повёрнутые к свету"""
    for i in range(n):
        a=rng.uniform(0,6.283);r=R*rng.uniform(.30,.46);m=np.array([np.cos(a),np.sin(a)])*R*.52*(1 if i%2 else -1);t=np.sort(rng.uniform(0,6.283,6)+np.arange(6)*.0);t=np.arange(6)*np.pi/3+rng.uniform(-.35,.35,6);q=m+np.c_[np.cos(t),np.sin(t)]*(r*rng.uniform(.75,1.15,6))[:,None];g=rng.uniform(0,6.283);s.flat(q,k[i%2],np.array([np.cos(g),np.sin(g)])*.22,lift=.003)
def rock(s,rng,R,i): crack(s,rng,R,.017+.02*R);chips(s,rng,R)
def dusty(c): return lambda s,rng,R,i:(chips(s,rng,R,2,(.93,1.07)),crack(s,rng,R,.016+.02*R,.60))
def lava(s,rng,R,i): chips(s,rng,R,2,(.86,1.16));crack(s,rng,R,.012+.016*R,glow=70,hot=H(0xFF7A22),arms=2)
def ripple(s,rng,R,i,turn=0.,step=.19,soft=1.):
    """застывшие волны на снегу: длинные пологие валики, с одной стороны светлые, с другой голубоватые"""
    n=max(2,int(round(R*2/step)));f=rng.random()*6;m=5
    for k in range(n):
        y=-R+(k+.5+rng.uniform(-.18,.18))*2*R/n;h=np.sqrt(max(.12,1-(y/R)**2))*R*rng.uniform(.75,1.15);x=np.linspace(-h,h,m)+rng.uniform(-.2,.2)*R;p=np.c_[x,y+.045*np.sin(x*3.4+f+k*.5)];p=p@np.array([[np.cos(turn),np.sin(turn)],[-np.sin(turn),np.cos(turn)]]);w=np.sin(np.linspace(.10,np.pi-.10,m))**.8*.052*soft;s.band(p,-w*1.2,0*w,lambda c,q:c*.70+np.array([158,190,228])*.30,-.26);s.band(p,0*w,w*.8,lambda c,q:c*.55+np.array([250,253,255])*.45,.20)
def paws(s,rng,R,i,size=.055):
    """кошачьи следы через весь скат"""
    a=rng.uniform(-.35,.35)+.5;d=np.array([np.cos(a),np.sin(a)]);x=np.array([-d[1],d[0]]);n=int(R*2.3/.17);ink=lambda c,q:c*.45+np.array([112,146,196])*.55
    for k in range(n):
        m=d*(-R*1.15+(k+.5)*2*R*1.15/n)+x*(.055 if k%2 else -.055);o=lambda c,r,j=6:s.flat(c+np.c_[np.cos(np.arange(j)*2*np.pi/j),np.sin(np.arange(j)*2*np.pi/j)]*r,ink,-d*.25,lift=.006);o(m,size*.62)
        for g in(-1,0,1): o(m+d*size*(1.05-.18*abs(g))+x*size*.62*g,size*.27,5)
def snow(s,rng,R,i):
    if i==0 and R>.5: paws(s,rng,R,i)
    else: ripple(s,rng,min(R*1.1,.6),i,rng.uniform(-.12,.12))
def bare(s,rng,R,i):
    """снег съехал, видны доски крыши"""
    if i!=1: return snow(s,rng,R,i)
    W,Hh=min(R*.95,.62),min(R*.46,.30);n=11;t=np.arange(n)*2*np.pi/n;q=np.c_[np.cos(t)*W,np.sin(t)*Hh]*rng.uniform(.80,1.14,n)[:,None];s.flat(q*1.17,H(0x9DBBDF),lift=.004);s.flat(q,H(0x3A2418),lift=.008);rows=3
    for r in range(rows):
        y0,y1=-Hh+r*2*Hh/rows,-Hh+(r+1)*2*Hh/rows-.02;x=-W-rng.random()*.1
        while x<W:
            w=rng.uniform(.20,.34);k=[(x,y0),(x+w-.016,y0),(x+w-.016,y1),(x,y1)];p=cut(np.array(k),q*.97)
            if len(p)>2: s.flat(p,H((0x8A5A38,0x7A4C2E,0x9A6A44)[int(rng.integers(3))]),(0,-.12),lift=.013)
            x+=w
def cut(p,q):
    """часть многоугольника p внутри выпуклого q"""
    for i in range(len(q)):
        A,B=q[i],q[(i+1)%len(q)];h=(B[0]-A[0])*(p[:,1]-A[1])-(B[1]-A[1])*(p[:,0]-A[0]);r=[]
        for m in range(len(p)):
            m2=(m+1)%len(p)
            if h[m]>=0: r.append(p[m])
            if h[m]*h[m2]<0: r.append(p[m]+(p[m2]-p[m])*h[m]/(h[m]-h[m2]))
        p=np.array(r).reshape(-1,2)
        if len(p)<3: return p
    return p
def plaster(s,rng,R,i):
    """штукатурка отвалилась, видны кирпичи; от края идёт трещина"""
    if i%2: return crack(s,rng,R,.02,.62,1.10)
    W,Hh=min(R,.42)*.80,min(R,.42)*.62;n=9;t=np.arange(n)*2*np.pi/n;q=np.c_[np.cos(t)*W,np.sin(t)*Hh]*rng.uniform(.80,1.12,n)[:,None];s.flat(q*1.10,1.13,lift=.004);s.flat(q,H(0x7E5236),lift=.008);rows=max(3,int(Hh*2/.105))
    for r in range(rows):
        y0=-Hh*1.1+r*2.2*Hh/rows;y1=y0+2.2*Hh/rows-.016;x=-W*1.1-(.09 if r%2 else 0)
        while x<W*1.1:
            p=cut(np.array([(x,y0),(x+.165,y0),(x+.165,y1),(x,y1)]),q*.98)
            if len(p)>2: s.flat(p,H((0xC27A4E,0xB56C44,0xCE8A5A)[int(rng.integers(3))]),lift=.012)
            x+=.18
    a=rng.choice([.6,2.4,-.7]);d=np.array([np.cos(a),np.sin(a)]);p=walk(rng,d*W*.9,d*(W+R*.9),5);w=np.linspace(1,.1,5)*.016;s.band(p,-w,w,.62,-.4)
def ice(s,rng,R,i):
    """лёд: белая трещина с тонкими лучами и цепочки пузырьков, вмёрзших на глубине"""
    R=min(R,.85);a=rng.uniform(0,6.283);d=np.array([np.cos(a),np.sin(a)]);p=walk(rng,-d*R,d*R*.8,7,.10);L=[(p,.030)]
    for k in(1,2,3,4): g=a+(1 if k%2 else -1)*rng.uniform(.6,1.0);L.append((walk(rng,p[k],p[k]+np.array([np.cos(g),np.sin(g)])*R*rng.uniform(.35,.6),4,.10),.018))
    for p,w in L: q=np.linspace(1,.15,len(p))*w;s.band(p,-q*.5,q*.5,lambda c,x:c*.25+np.array([236,250,255])*.75,lift=.006)
    for k in range(9): c=rng.normal(size=2)*R*.45;r=rng.uniform(.018,.052);t=np.arange(7)*2*np.pi/7;s.flat(c+np.c_[np.cos(t),np.sin(t)]*r,lambda q,x:q*.55+np.array([214,242,252])*.45);s.flat(c+np.c_[np.cos(t),np.sin(t)]*r*.45+r*.2,lambda q,x:q*.3+np.array([250,255,255])*.7,lift=.009)
def split(s,rng,R,i): crack(s,rng,min(R,.4),.018,.62,1.10)
def nest(s,rng,R,i):
    """на колонне гнездо из прутьев с тремя яйцами, вокруг нанесло песка"""
    if i: return rock(s,rng,R,i)
    z=s.under((0,0))[1];w=lambda Q:s.at+Q[:,:1]*s.u+Q[:,1:2]*s.w+Q[:,2:]*s.n;m=np.array([.03,.02]);k=14;t=np.arange(9)*2*np.pi/9;s.flat(m+np.c_[np.cos(t),np.sin(t)]*(.36*rng.uniform(.8,1.1,9))[:,None],H(0xE2BC84),lift=.004);s.flat(m+np.c_[np.cos(t),np.sin(t)]*.17,H(0x4A3222),lift=.012)
    for j in range(26):
        a=j*2.4+rng.uniform(-.2,.2);r=.205+rng.uniform(-.035,.035);h=z+.015+.095*(j/26)+rng.uniform(0,.02);l=rng.uniform(.10,.17);d=np.array([-np.sin(a),np.cos(a)]);d=d*np.cos(.25)+np.array([np.cos(a),np.sin(a)])*np.sin(.25)*rng.choice([-1,1]);c=m+np.array([np.cos(a),np.sin(a)])*r;x=np.array([-d[1],d[0]])*.017;A,B=c-d*l,c+d*l;hh=h+rng.uniform(-.02,.02);v=w(np.array([[*(A-x),h],[*(B-x),hh],[*(B+x),hh],[*(A+x),h],[*A,h+.026],[*B,hh+.026]]));f=np.array([[0,1,5],[0,5,4],[2,3,4],[2,4,5]]);cc=H((0x9A7448,0x7C5834,0xB48C5A,0x6A4A2E)[j%4]);nn=np.array([-x*40,-x*40,x*40,x*40,[0,0],[0,0]]);n=unit(nn[:,:1]*s.u+nn[:,1:]*s.w+s.n);g=unit(np.cross(v[1]-v[0],v[5]-v[0]));f=f if g@n[0]>0 else f[:,::-1];s.o.put(v,n,np.c_[np.tile(cc,(6,1))*np.array([.7,.7,.7,.7,1.1,1.1])[:,None],np.full(6,255)],f)
    for j in range(3): a=j*2.094+.5;s.lump(m+np.array([np.cos(a),np.sin(a)])*.066,.056,H((0xF4ECD8,0xE6F0EC,0xF6E8D0)[j]),rng,1.35)
def grown(o,rng,n=3,peb=3,grass=(0xC8A858,0xA88A44,0xD8BE74),stones=(0xE8CBA0,0xC07C5C,0x7A444A)):
    """пучки сухой травы и камешки на плоских местах"""
    s=Spot(o,(0,0,0),(0,1,0));lo,hi=s.q.min(0),s.q.max(0);k=0
    for _ in range(300):
        if k>=n+peb: break
        p=rng.uniform(lo[:2],hi[:2]);g=s.under(p)
        if g is None or g[1]<.3 or o.F[s.on[g[0]]][1]<.88 or any(s.under(p+d) is None or abs(s.under(p+d)[1]-g[1])>.07 for d in np.array([[.09,0],[-.09,0],[0,.09],[0,-.09]])): continue
        if k<n: [s.blade(p+rng.normal(size=2)*.045,rng.uniform(.13,.26),.017,H(grass[j%3]),rng) for j in range(6)]
        else: s.lump(p,rng.uniform(.045,.085),H(stones[k%3]),rng)
        k+=1
GOAL=.17
# имя: чем заполнять, сколько мест самое большее, до какого радиуса, что положить сначала
WHAT=dict(drift=(ripple,3,.12,None),shed2=(bare,7,.22,None),house2=(bare,9,.22,None),tower4=(snow,4,.22,None),yurt0=(snow,3,.22,None),house3=(plaster,8,.26,None),lavarock0=(lava,5,.19,None),lavarock1=(lava,5,.19,None),column0=(nest,6,.09,None),
    sandrock0=(rock,2,.17,grown),sandrock1=(rock,2,.17,grown),pillar0=(rock,2,.18,grown),root0=(rock,2,.20,grown),root2=(rock,2,.18,grown),obelisk0=(rock,3,.17,None),
    statue0=(rock,4,.17,None),statue1=(rock,4,.17,None),statue2=(rock,4,.17,None),statue3=(rock,4,.17,None),dolmen0=(rock,4,.18,None),shrine0=(rock,5,.18,None),altar=(rock,6,.25,None),grave0=(rock,1,.18,None),basaltwall0=(rock,3,.18,None),basaltwall1=(rock,3,.18,None),
    house0=(split,3,.20,None),summit2=(ice,10,.60,None))
def spots(o,least):
    """самый большой пустой круг: место, нормаль, радиус"""
    best=(least,)
    for yaw in(np.pi/2,np.pi/2+2.1,np.pi/2+4.2):
        r=blank.empty(o,yaw)
        if r[0]>best[0]: best=r
    return best if len(best)>1 else None
def etch(name):
    o=Thing(name);fill,most,least,start=WHAT[name];rng=np.random.default_rng(sum(name.encode())*7);log=[]
    if start: start(o,rng)
    for i in range(most):
        r=spots(o,least)
        if r is None: break
        s=Spot(o,r[1],r[2]);log.append('%.2f'%r[0]);fill(s,rng,r[0]*1.12,i)
    e=spots(o,.01);return (*o.save(),' '.join(log),e[0])
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(etch,n) for n in(sys.argv[1:] or WHAT)]:
            try: print('%s: %d > %d треугольников, %d > %d точек; пустые места %s, осталось %.2f'%q.result())
            except Exception: import traceback;print(traceback.format_exc()[-900:])
