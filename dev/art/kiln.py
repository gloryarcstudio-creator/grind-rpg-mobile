"""Печь для значков: вещь задана формулами (расстояние до поверхности), лучи идут по ним до поверхности, материал считает свет.
Гладкий металл отражает студию, дерево и камень с рельефом, лёд светится внутри, у каждой грани светлая потёртая кромка, вокруг тёмный контур.
Вещь лежит в кубе от -1 до 1: x вправо, y вверх, z на зрителя. Сами вещи в armory.py."""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
F=np.float32
def rgb(h): return np.array([(h>>16&255)/255,(h>>8&255)/255,(h&255)/255],F)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t
INK=rgb(0x15121C)
# ---------------------------------------------------------------- формы
def ball(p,c,r): return np.sqrt((p[0]-c[0])**2+(p[1]-c[1])**2+(p[2]-c[2])**2)-r
def egg(p,c,r):
    q=[(p[i]-c[i])/r[i] for i in range(3)];a=np.sqrt(q[0]**2+q[1]**2+q[2]**2);g=np.sqrt(sum((q[i]/r[i])**2 for i in range(3)));return a*(a-1)/np.maximum(g,1e-4)
def box(p,c,b,r=.02):
    q=[abs(p[i]-c[i])-b[i]+r for i in range(3)];o=np.sqrt(sum(np.maximum(v,0)**2 for v in q));return o+np.minimum(np.maximum(np.maximum(q[0],q[1]),q[2]),0)-r
def rod(p,a,b,ra,rb=None):
    """палка от a до b, толщина меняется от ra к rb"""
    rb=ra if rb is None else rb;d=[b[i]-a[i] for i in range(3)];L=sum(v*v for v in d);t=np.clip(sum((p[i]-a[i])*d[i] for i in range(3))/L,0,1)
    return (np.sqrt(sum((p[i]-a[i]-d[i]*t)**2 for i in range(3)))-ra-(rb-ra)*t)*(1 if ra==rb else .92)
def ring(p,c,R,r,axis=2,sq=1.):
    i,j=[k for k in range(3) if k!=axis];q=np.sqrt((p[i]-c[i])**2+(p[j]-c[j])**2)-R;return np.sqrt(q**2+((p[axis]-c[axis])/sq)**2)*min(1,sq)-r*min(1,sq)
def tube(p,c,R,h,axis=2,r=.02):
    """круглая шайба: радиус R, полувысота h"""
    i,j=[k for k in range(3) if k!=axis];q=np.sqrt((p[i]-c[i])**2+(p[j]-c[j])**2)-R+r;w=abs(p[axis]-c[axis])-h+r;return np.sqrt(np.maximum(q,0)**2+np.maximum(w,0)**2)+np.minimum(np.maximum(q,w),0)-r
def frame(a,b):
    """оси, у которых вторая смотрит от a к b"""
    y=np.array(b,float)-np.array(a,float);L=np.linalg.norm(y);y/=L;x=np.cross(y,[0,0,1.]);x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-3 else np.array([1.,0,0]);return x,y,np.cross(x,y),L
def crystal(p,a,b,r,n=6,tip=.35,turn=0.,taper=.15,sx=1.):
    """гранёный столбик от a до b с остриём; tip — доля длины на остриё"""
    x,y,z,L=frame(a,b);q=[p[i]-a[i] for i in range(3)];u=sum(q[i]*x[i] for i in range(3))/sx;v=sum(q[i]*y[i] for i in range(3));w=sum(q[i]*z[i] for i in range(3))
    h=np.maximum.reduce([u*np.cos(k*2*np.pi/n+turn)+w*np.sin(k*2*np.pi/n+turn) for k in range(n)]);t=v/L;R=r*(1-taper*(1-t));s=r/(L*tip);up=(h-r*(1-t)/tip)/np.sqrt(1+s*s)
    return np.maximum(np.maximum(h-R,up),-v)*min(1,sx)
def thorn(p,a,b,r): return rod(p,a,b,r,.004)
def cut(a,b): return np.maximum(a,-b)
def blend(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def turn(p,ang,axis=2,c=(0,0,0)):
    """повернуть вещь вокруг оси"""
    i,j=[(1,2),(2,0),(0,1)][axis];s,k=np.sin(ang),np.cos(ang);q=list(p);u,v=p[i]-c[i],p[j]-c[j];q[i]=u*k+v*s+c[i];q[j]=-u*s+v*k+c[j];return tuple(q)
def smooth(P,n=10):
    """замкнутая плавная линия через точки"""
    P=np.array(P,float);o=[]
    for i in range(len(P)):
        a,b,c,d=P[i-1],P[i],P[(i+1)%len(P)],P[(i+2)%len(P)];t=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.concatenate(o)
class Shape:
    """плоская фигура по точкам: расстояние до края посчитано заранее на сетке"""
    def __init__(s,P,N=420,R=1.55,soft=0):
        s.R,s.N=R,N;g=np.linspace(-R,R,N);X,Y=np.meshgrid(g,g);P=np.array(P,float);d=np.full(X.shape,1e9);w=np.zeros(X.shape,bool)
        for a,b in zip(P,np.roll(P,-1,0)):
            e=b-a;t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1])/max(e@e,1e-12),0,1);d=np.minimum(d,(X-a[0]-e[0]*t)**2+(Y-a[1]-e[1]*t)**2)
            c=(a[1]>Y)!=(b[1]>Y);w^=c&(X<(b[0]-a[0])*(Y-a[1])/(b[1]-a[1] if b[1]!=a[1] else 1e-9)+a[0])
        g=np.where(w,-1,1)*np.sqrt(d);s.G=(mix(nd.gaussian_filter(g,.6),nd.gaussian_filter(g,soft),sm(0,-.16,g)) if soft else nd.gaussian_filter(g,.6)).astype(F)
    def __call__(s,x,y):
        k=(s.N-1)/(2*s.R);u=np.clip((x+s.R)*k,0,s.N-1.001);v=np.clip((y+s.R)*k,0,s.N-1.001);i,j=u.astype(np.int32),v.astype(np.int32);a,b=u-i,v-j;G=s.G
        return (G[j,i]*(1-a)+G[j,i+1]*a)*(1-b)+(G[j+1,i]*(1-a)+G[j+1,i+1]*a)*b
def sweep(P,W,n=60):
    """лента вдоль плавной кривой: точки оси и полуширина в каждой; концы острые, если полуширина 0"""
    P=np.array(P,float);W=np.array(W,float);u=np.linspace(0,1,len(P));t=np.linspace(0,1,n);from_=lambda v:_spline(u,v,t);x,y,w=from_(P[:,0]),from_(P[:,1]),np.maximum(from_(W),0);dx,dy=np.gradient(x),np.gradient(y);L=np.hypot(dx,dy);a=np.stack([x-dy/L*w,y+dx/L*w],1);b=np.stack([x+dy/L*w,y-dx/L*w],1);return np.concatenate([a,b[::-1]])
from scipy.interpolate import PchipInterpolator,CubicSpline
def _spline(u,v,t): return PchipInterpolator(u,v)(t)
def horn(p,P,R,n=9):
    """рог: шарниры по плавной кривой, толщина по точкам"""
    P=np.array(P,float);u=np.linspace(0,1,len(P));t=np.linspace(0,1,n);X=[_spline(u,P[:,i],t) for i in range(3)];r=_spline(u,np.array(R,float),t);return np.minimum.reduce([rod(p,[X[k][i] for k in range(3)],[X[k][i+1] for k in range(3)],r[i],max(r[i+1],.004)) for i in range(n-1)])
def wisp(p,Y,X,R,zs=1.):
    """язык пламени: ось и радиус заданы по высоте, поверхность гладкая"""
    x,y,z=p;t=np.linspace(Y[0],Y[-1],160);cx=np.interp(y,t,_spline(Y,np.array(X,float),t));q=np.interp(y,t,np.maximum(_spline(Y,np.array(R,float),t),0));e=np.maximum(np.maximum(y-Y[-1],Y[0]-y),0);return np.sqrt((np.sqrt((x-cx)**2+(z/zs)**2)-q).clip(0)**2+e*e)*.62+np.minimum(np.sqrt((x-cx)**2+(z/zs)**2)-q,0)*.62
def scaly(u,v,k):
    """чешуя внахлёст в развёртке u,v: высота к нижнему краю растёт; возвращает высоту и долю до края"""
    u,v=u*k,v*k;h=np.zeros_like(u);g=np.zeros_like(u)
    for j in(0,1,2):
        r=np.floor(v)+j;s=.5*(r%2);c=np.floor(u+s)+.5-s;d=np.sqrt(((u-c)/.62)**2+((v-r)/1.35)**2);w=d<1;h=np.where(w,d,h);g=np.where(w,d,g)
    return h,g
def plate(d,z,h,r=.02):
    """пластина: d — расстояние до края фигуры, h — полутолщина"""
    w=abs(z)-h+r;q=d+r;return np.sqrt(np.maximum(q,0)**2+np.maximum(w,0)**2)+np.minimum(np.maximum(q,w),0)-r
def puff(d,z,h,R):
    """подушка: плоская фигура, надутая на h, скругление от края шириной R"""
    t=np.clip(-d/R,0,1);return np.where(d<0,abs(z)-h*np.sqrt(np.clip(1-(1-t)**2,0,1)),np.sqrt(d*d+z*z))*.55
def blade(d,z,h,slope): return (abs(z)-np.minimum(-d*slope,h))/np.sqrt(1+slope*slope)
# ---------------------------------------------------------------- шум
_T=np.random.RandomState(7).rand(32,32,32).astype(F)
def noise(x,y,z):
    i,j,k=np.floor(x).astype(np.int32),np.floor(y).astype(np.int32),np.floor(z).astype(np.int32);a,b,c=x-i,y-j,z-k;a,b,c=a*a*(3-2*a),b*b*(3-2*b),c*c*(3-2*c);i&=31;j&=31;k&=31;I,J,K=(i+1)&31,(j+1)&31,(k+1)&31
    return ((_T[i,j,k]*(1-a)+_T[I,j,k]*a)*(1-b)+(_T[i,J,k]*(1-a)+_T[I,J,k]*a)*b)*(1-c)+((_T[i,j,K]*(1-a)+_T[I,j,K]*a)*(1-b)+(_T[i,J,K]*(1-a)+_T[I,J,K]*a)*b)*c
def fbm(x,y,z,o=4): return sum(noise(x*2**i+i*7.3,y*2**i+i*3.1,z*2**i+i*5.7)/2**(i+1) for i in range(o))/(1-.5**o)
# ---------------------------------------------------------------- материалы
class Mat:
    """color — цвет или функция(p); rise — рельеф: функция(p) высоты; shine — блеск 0..1; metal, ice — особые; glow — свечение: цвет или функция(p)"""
    def __init__(s,color,shine=.3,metal=False,rise=None,deep=1.,glow=None,ice=None,edge=.5,rough=.25,spark=0.,haze=.55): s.spark,s.haze=spark,haze;s.color,s.shine,s.metal,s.rise,s.deep,s.glow,s.ice,s.edge,s.rough=color,shine,metal,rise,deep,glow,ice,edge,rough
def tint(c,p): return c(p) if callable(c) else np.broadcast_to(rgb(c) if isinstance(c,int) else c,(len(p[0]),3))
def grain(a,b,dirn=1,f=9.,k=3.):
    """дерево вдоль оси dirn"""
    A,B=rgb(a),rgb(b)
    def c(p):
        q=[v*f for v in p];q[dirn]=q[dirn]*.10;n=fbm(q[0]+3,q[1]+1,q[2]);t=.5+.5*np.sin((n*k+q[(dirn+2)%3]*.35)*6.28);m=fbm(p[0]*2,p[1]*2,p[2]*2,2);return mix(A,B,np.clip(t*.75+(m-.5)*.8,0,1)[:,None])
    return c
def woody(dirn=1,f=9.,k=3.):
    def h(p): q=[v*f for v in p];q[dirn]=q[dirn]*.10;n=fbm(q[0]+3,q[1]+1,q[2]);return .012*np.sin((n*k+q[(dirn+2)%3]*.35)*6.28)
    return h
def stony(k=1.): return lambda p: k*(.05*fbm(p[0]*5,p[1]*5,p[2]*5)+.012*fbm(p[0]*19,p[1]*19,p[2]*19,2))
def cloudy(a,b,f=4.):
    A,B=rgb(a),rgb(b);return lambda p: mix(A,B,sm(.3,.7,fbm(p[0]*f,p[1]*f,p[2]*f))[:,None])
def hammered(k=1.): return lambda p: k*(.010*fbm(p[0]*7,p[1]*7,p[2]*7,2)+.002*fbm(p[0]*30,p[1]*30,p[2]*30,2))
def strands(p,f): w=.10*fbm(p[0]*5,p[1]*5,p[2]*5,2);return fbm((p[0]+w)*f,(p[1]+w)*f*.17,(p[2]+w)*f,2)
def furry(f=34.,k=.10): return lambda p: k*strands(p,f)
def fur(a,b,f=34.,k=.10):
    """шерсть прядями вниз: тёмная у корней, светлая на гребнях"""
    A,B=rgb(a),rgb(b);return Mat(lambda p:mix(B,A,sm(.34,.66,strands(p,f))[:,None])*(.82+.4*noise(p[0]*3,p[1]*3,p[2]*3))[:,None],shine=.10,rise=furry(f,k),edge=.45)
STEEL=Mat(0xC4D0E2,metal=True,rise=hammered(.8),rough=.2);DARK=Mat(0x6E7A94,metal=True,rise=hammered(),rough=.3);GOLD=Mat(0xFFBA34,metal=True,rise=hammered(.35),rough=.2);BRONZE=Mat(0xC87A38,metal=True,rise=hammered(),rough=.3)
BONE=Mat(cloudy(0xF4E6C4,0xD8BE90,3),shine=.45,rise=lambda p:.012*fbm(p[0]*8,p[1]*8,p[2]*8),edge=.6)
MOSS=Mat(cloudy(0x9ADA3A,0x3E8A1E,9),shine=.05,rise=lambda p:.06*fbm(p[0]*22,p[1]*22,p[2]*22,3),edge=.35)
def gem(h): c=rgb(h);return Mat(c,shine=1.,ice=(c*c*.40,c,mix(c,np.ones(3,F),.30)),edge=.5)
def ice(a=0x0C4E9E,b=0x34AEEE,c=0xD4F6FF): return Mat(rgb(b),shine=1.,ice=(rgb(a),rgb(b),rgb(c)),edge=1.5,spark=.13)
def wrap(col,dark,f=16.,lean=1.,k=.03,axis=1):
    """обмотка рукояти: витки ремня наискосок"""
    A,B=rgb(col),rgb(dark)
    def ph(p): i,j=[q for q in range(3) if q!=axis];return p[axis]*f+np.arctan2(p[j],p[i])/6.283*lean
    def h(p): t=ph(p)%1;return k*np.sqrt(np.clip(1-(2*t-1)**2,0,1))
    return Mat(lambda p:mix(B,A,sm(.02,.3,np.minimum(ph(p)%1,1-ph(p)%1))[:,None])*(.85+.3*fbm(p[0]*14,p[1]*14,p[2]*14,2))[:,None],shine=.3,rise=h)
# ---------------------------------------------------------------- свет
KEY=np.array([-.52,.66,.62],F);KEY/=np.linalg.norm(KEY);RIM=np.array([.86,.16,-.30],F);RIM/=np.linalg.norm(RIM);WARM=np.array([1.10,1.0,.86],F);COLD=np.array([.52,.70,1.15],F)
def studio(r,rough):
    """что видит полированный металл: светлое небо, тёмный горизонт, тёплый пол, окно слева сверху и холодная полоса справа"""
    x,y,z=r[...,0],r[...,1],r[...,2];w=.10+rough;up=sm(-w,.55+w,y);sky=mix(np.array([.84,.86,.94],F),np.array([1.0,1.04,1.14],F),up[...,None]);flo=mix(np.array([.94,.86,.80],F),np.array([.80,.62,.52],F),sm(.05,.8,-y)[...,None]);flo=flo*(1-.45*np.exp(-((y+.50)/(.12+rough*.5))**2))[...,None]
    c=mix(flo,sky,sm(-w,w,y+.04)[...,None]);k=np.clip(r@KEY,0,1);c=c+WARM*(1.7*k**(90*(1-rough)+8)+.34*k**6)[...,None];s=np.clip(r@RIM,0,1);return c+COLD*(1.0*s**(10*(1-rough)+4))[...,None]
def bake(scene,mats,px=256,zoom=None,at=(0,0),fill=.99,**k):
    """снять вещь; без zoom она сама вписывается в картинку"""
    if zoom is None:
        a=np.asarray(shoot(scene,mats,150,.42,(0,0),N=150,**dict(k,ink=0)))[...,3]>128;y,x=np.where(a);x0,x1,y0,y1=x.min(),x.max()+1,y.min(),y.max()+1;t=max(x1-x0,y1-y0)/150;zoom=.42*(fill-2*k.get('ink',3.)/128)/t;at=(-((x0+x1)/150-1)*zoom/.42,((y0+y1)/150-1)*zoom/.42)
    return shoot(scene,mats,px,zoom,at,**k)
def shoot(scene,mats,px,zoom,at,yaw=0,pitch=0,roll=0,ink=3.,N=None,far=5.,halo=None,star=None):
    N=N or px*2;cy,sy,cp,sp,cr,sr=[f(np.radians(a)) for a in(yaw,pitch,roll) for f in(np.cos,np.sin)]
    R=np.array([[cr,-sr,0],[sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);R=R.astype(F) # вещь -> зритель
    g=(np.arange(N)+.5)/N*2-1;X,Y=np.meshgrid(g,-g);X,Y=((X-at[0])/zoom).ravel().astype(F),((Y-at[1])/zoom).ravel().astype(F)
    o=np.array([0,0,far],F);D=np.stack([X,Y,np.full_like(X,-far)],-1);D/=np.linalg.norm(D,axis=1)[:,None];o=o@R;D=D@R # строки: умножение справа на R равно повороту назад
    dist=lambda P:np.minimum.reduce([q[0] for q in scene((P[:,0],P[:,1],P[:,2]))]).astype(F)
    n=len(X);t=np.full(n,far-2.4,F);hit=np.zeros(n,bool);live=np.arange(n)
    for i in range(110):
        d=dist(o+D[live]*t[live][:,None]);t[live]+=d*.86;h=d<.0016;hit[live[h]]=True;live=live[~h&(t[live]<far+2.4)]
        if len(live)<40: break
    I=np.where(hit)[0];P=o+D[I]*t[I][:,None];parts=scene((P[:,0],P[:,1],P[:,2]));which=np.argmin(np.stack([q[0] for q in parts]),0);names=[q[1] for q in parts]
    def grad(f,e): return np.stack([f(P+np.eye(3,dtype=F)[k]*e)-f(P-np.eye(3,dtype=F)[k]*e) for k in range(3)],-1)/(2*e)
    nr=grad(dist,.004);nr/=np.maximum(np.linalg.norm(nr,axis=1),1e-5)[:,None];view=-D[I]
    # складки темнее, выпуклые кромки светлее
    ao=np.ones(len(I),F)
    for s,w in((.03,1.1),(.08,.8),(.16,.55),(.30,.35)): ao-=w*np.clip(s-dist(P+nr*s),0,s)/s*.42
    ao=np.clip(ao,.12,1);he=.028;edge=sm(.12,.75,np.clip(1+dist(P-nr*he)/he,0,1))
    key=KEY@R;rim=RIM@R;sh=np.ones(len(I),F);tt=np.full(len(I),.03,F)
    for i in range(22): d=dist(P+nr*.012+key*tt[:,None]);sh=np.minimum(sh,np.clip(9*d/tt,0,1));tt+=np.clip(d,.02,.14)
    col=np.zeros((len(I),3),F);emi=np.zeros((len(I),3),F);nn=nr.copy()
    for w,name in enumerate(names):
        k=np.where(which==w)[0]
        if not len(k): continue
        m=mats[name];p=P[k];q=(p[:,0],p[:,1],p[:,2]);nq=nr[k]
        if m.rise is not None:
            e=.004;gr=np.stack([m.rise(tuple(q[a]+(e if a==b else 0) for a in range(3)))-m.rise(tuple(q[a]-(e if a==b else 0) for a in range(3))) for b in range(3)],-1)/(2*e)*m.deep;nq=nq-(gr-nq*(gr*nq).sum(1)[:,None]);nq/=np.linalg.norm(nq,axis=1)[:,None]
        V=view[k];nl=nq@key;nv=np.clip((nq*V).sum(1),0,1);A=tint(m.color,q).astype(F);ao_=ao[k];s=sh[k]*sm(-.05,.15,nl);H=V+key;H/=np.linalg.norm(H,axis=1)[:,None];sp_=np.clip((nq*H).sum(1),0,1);cam=nq@R.T;refl=(2*(nq*V).sum(1)[:,None]*nq-V)@R.T;fr=(1-nv)**4;rl=np.clip(nq@rim,0,1)
        if m.metal:
            c=A*studio(refl,m.rough)*(.35+.65*ao_)[:,None]*(.62+.38*s)[:,None];c=c+(A*.6+.4)*WARM*(1.6*sp_**60*s)[:,None]+COLD*(.35*fr*ao_)[:,None];c=c*mix(np.array([.70,.66,.86],F),np.ones(3,F),(.35+.65*ao_)[:,None]);c=c+(A*.55+.45)*(m.edge*.75*edge[k]*(.35+.65*np.clip(nl+.3,0,1)))[:,None]
        elif m.ice is not None:
            a,b,l=m.ice;inn=fbm(p[:,0]*3.5+cam[:,0]*2,p[:,1]*3.5+cam[:,1]*2,p[:,2]*3.5);t_=np.clip(.30+.42*nl+.34*cam[:,1]-.30*cam[:,0]+m.haze*(inn-.5)+.16*(1-nv)+m.spark*np.sin(nr[k]@np.array([15.1,9.7,12.3],F)),0,1);c=mix(a,b,sm(.0,.55,t_)[:,None]);c=mix(c,l,sm(.55,1.15,t_)[:,None]);c=c+b*(.45*np.clip(-(nq@key),0,1))[:,None]
            c=c*(.55+.45*ao_)[:,None]+studio(refl,.05)*(.05+.55*fr)[:,None]*.5+(1.5*sp_**90*s)[:,None];c=c+l*(m.edge*.5*edge[k])[:,None]
        else:
            hemi=mix(np.array([.30,.24,.34],F),np.array([.50,.56,.72],F),(.5+.5*cam[:,1])[:,None]);c=A*(hemi*ao_[:,None]*.95+WARM*(1.05*np.clip(nl,0,1)*s)[:,None]+COLD*(.42*rl*ao_)[:,None]);c=c+WARM*(m.shine*(.9*sp_**(12+70*m.shine))*s)[:,None]+studio(refl,.3)*(m.shine*(.05+.5*fr)*ao_)[:,None];c=c+(A*.8+.12)*(m.edge*.55*edge[k]*(.4+.6*np.clip(nl+.3,0,1)))[:,None]
        if m.glow is not None: g_=tint(m.glow,q).astype(F);c=c+g_;emi[k]=g_
        col[k]=c;nn[k]=nq
    # холодный отсвет по правому нижнему краю, лёгкая тень книзу, мягкое сжатие яркости
    rimv=np.clip(nn@rim,0,1)**2*np.clip(1-abs((nn*view).sum(1)),0,1);col=col+COLD*(rimv*.55*ao)[:,None]
    full=np.zeros((N*N,4),F);full[I,:3]=col;full[I,3]=1;full=full.reshape(N,N,4);M=full[...,3]>0;c=full[...,:3]
    ys=np.where(M.any(1))[0];v=np.clip((np.arange(N)-ys[0])/max(1,ys[-1]-ys[0]),0,1)[:,None,None];c=c*(1.10-.20*v)
    E=np.zeros((N*N,3),F);E[I]=emi;E=E.reshape(N,N,3)
    if E.any(): c=c+sum(nd.gaussian_filter(E,(s,s,0))*w for s,w in((N/90,.6),(N/28,.55)))
    c=np.where(c>.72,.72+.28*(1-np.exp(-(c-.72)/.42)),c);g_=c.mean(-1,keepdims=True);c=np.clip(g_+(c-g_)*1.16,0,1)**.94
    d=nd.distance_transform_edt(~M);b=np.clip(ink*N/128-d+.7,0,1);A=np.maximum(M,b);c=np.where(M[...,None],c,INK)
    if star is not None: # блик-звёздочка: место и размер в долях картинки
        u=(np.arange(N)+.5)/N*2-1;X_,Y_=np.meshgrid((u-star[0])/star[2],(-u-star[1])/star[2]);k=np.clip(1-np.sqrt(abs(X_)+1e-9)-np.sqrt(abs(Y_)+1e-9),0,1);k=np.clip(k*3.2,0,1)+.55*np.exp(-(X_**2+Y_**2)*22);c=mix(c,np.ones(3,F),(np.clip(k,0,1)*M)[...,None])
    if halo is not None: h=np.clip(1-d/(N*.10),0,1)**2*halo[1]*(1-A);c=(c*A[...,None]+rgb(halo[0])*h[...,None])/np.maximum(A+h,1e-4)[...,None];A=A+h
    o_=np.dstack([c*A[...,None],A]).astype('float32');o_=np.stack([np.asarray(Image.fromarray(o_[...,i]).resize((px,px),Image.LANCZOS)) for i in range(4)],-1);o_[...,:3]/=np.maximum(o_[...,3:],1e-4)
    return Image.fromarray((np.clip(o_,0,1)*255+.5).astype('uint8'),'RGBA')
