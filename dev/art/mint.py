"""Чеканка значков: рисунок складывается из деталей, у каждой высота от края и материал, свет слева сверху, снизу справа холодный отсвет.
Поле всегда 128×128 единиц, Art(size) — сколько точек в готовой картинке. Сами значки в signs.py"""
import re,contextlib,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
rgb=lambda c:np.array([(c>>16)&255,(c>>8)&255,c&255])/255. if isinstance(c,int) else np.asarray(c,float)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:rgb(a)*(1-t)+rgb(b)*t
L=np.array([-.50,-.70,.55]);L/=np.linalg.norm(L)
INK=rgb(0x15121C)
# ступени цвета: тень, полутень, цвет, свет, блик
RAMP=dict(steel=(0x1B1D2E,0x4A5675,0x93A5C4,0xD5E2F2,0xFFFFFF),gold=(0x3A1608,0x9A4E10,0xEFA22A,0xFFDD70,0xFFFCE2),bronze=(0x25120E,0x6E3E22,0xBE8040,0xF0C67C,0xFFF4D0),iron=(0x121320,0x30364C,0x5D6886,0x98A8C6,0xE8F0FF),
 wood=(0x22100C,0x5C3018,0xA0612E,0xD69A56,0xFBD9A0),bark=(0x1C0E0C,0x46281A,0x7A4A2A,0xAE7844,0xE4B880),bone=(0x3A2A2E,0x9A8272,0xE4D4B4,0xFBF3DC,0xFFFFFF),paper=(0x4A3020,0xB08A5C,0xEAD2A0,0xFBEFCC,0xFFFFF2),stone=(0x1E1D2C,0x4B4C64,0x86889E,0xBCC0D2,0xF2F4FF),
 red=(0x2C0612,0x8C1220,0xE5343C,0xFF8A72,0xFFF0DC),rose=(0x3A0820,0xB01C48,0xFF4A66,0xFF9CA0,0xFFF4F0),orange=(0x3A0C08,0xB03A0E,0xFF7E1E,0xFFBE58,0xFFF6D0),blue=(0x0C1236,0x22449C,0x3F8CF0,0x92CCFF,0xF4FCFF),sky=(0x0C2440,0x1E6E9E,0x4CC4EC,0xA8F0FF,0xFFFFFF),teal=(0x06222C,0x0E6A74,0x2CC6C2,0x92F6E4,0xFAFFFC),
 green=(0x0C2218,0x236A2E,0x55BE3C,0xB4F070,0xFCFFDC),violet=(0x1A0A36,0x55269E,0x9C5CEC,0xD4AEFF,0xFFF8FF),cream=(0x4A3436,0xB4937E,0xF4E4C4,0xFFF8E4,0xFFFFFF),white=(0x5A5E70,0xA6ACBC,0xEDF0F5,0xFFFFFF,0xFFFFFF),dark=(0x0B0A12,0x1D1B2A,0x373548,0x66647E,0xB8B8D4),leather=(0x1E0C0A,0x58281A,0x9C5030,0xD08A58,0xF8CFA0),plain=(0x9C9CA6,0xC6C6CE,0xF2F2F4,0xFFFFFF,0xFFFFFF))
FIRE=(0x7A1408,0xD8300C,0xFF6E12,0xFFAC20,0xFFE05A,0xFFFBD0);SOUL=(0x0A3A78,0x1470B8,0x24B4DC,0x62E4F0,0xB4FBF6,0xFFFFFF);GREENF=(0x063A2C,0x0E7A4E,0x24C478,0x74F0A0,0xC8FFC8,0xFFFFFF)
def ramp(c):
    if isinstance(c,str): return np.array([rgb(q) for q in RAMP[c]])
    if isinstance(c,int): b=rgb(c);return np.array([mix(b*.16,0x140A22,.5),mix(b*.52,0x2A1450,.22),b,mix(b,0xFFF0C8,.48),mix(b,0xFFFFFF,.88)])
    return np.array([rgb(q) for q in c])
def look(C,t): u=np.linspace(0,1,len(C));t=np.clip(t,0,1);return np.stack([np.interp(t,u,C[:,i]) for i in range(3)],-1)
# ---------- контуры ----------
TOK=re.compile(r'([MmLlHhVvCcSsQqTtAaZz])|(-?(?:\d*\.\d+|\d+\.?)(?:e-?\d+)?)')
def arc(p,rx,ry,phi,big,sweep,q):
    if rx==0 or ry==0: return [q]
    f=np.radians(phi);R=np.array([[np.cos(f),np.sin(f)],[-np.sin(f),np.cos(f)]]);a=R@((p-q)/2);k=(a[0]/rx)**2+(a[1]/ry)**2
    if k>1: rx*=k**.5;ry*=k**.5
    s=max(0,(rx*rx*ry*ry-rx*rx*a[1]**2-ry*ry*a[0]**2)/(rx*rx*a[1]**2+ry*ry*a[0]**2))**.5*(-1 if big==sweep else 1);c=s*np.array([rx*a[1]/ry,-ry*a[0]/rx]);o=R.T@c+(p+q)/2
    g=lambda v:np.arctan2(v[1]/ry,v[0]/rx);t0=g(a-c);t1=g(-a-c);dt=t1-t0
    if sweep and dt<0: dt+=2*np.pi
    if not sweep and dt>0: dt-=2*np.pi
    return [R.T@np.array([rx*np.cos(t),ry*np.sin(t)])+o for t in t0+dt*np.linspace(0,1,30)[1:]]
def flatten(d):
    T=[(a or float(b)) for a,b in TOK.findall(d)];i=0;out=[];cur=[];p=np.zeros(2);st=p;cmd=None;last=None
    def num(n):
        nonlocal i;v=T[i:i+n];i+=n;return v
    while i<len(T):
        if isinstance(T[i],str): cmd=T[i];i+=1
        r=cmd.islower();c=cmd.upper();o=p if r else np.zeros(2)
        if c=='M':
            if len(cur)>1: out.append(np.array(cur))
            p=o+num(2);st=p;cur=[p];cmd='l' if r else 'L';last=None;continue
        if c=='Z':
            cur.append(st);out.append(np.array(cur));p=st;cur=[p];last=None;continue
        if c=='L': p=o+num(2);cur.append(p);last=None
        elif c=='H': p=np.array([o[0]+num(1)[0],p[1]]);cur.append(p);last=None
        elif c=='V': p=np.array([p[0],o[1]+num(1)[0]]);cur.append(p);last=None
        elif c in 'CS':
            if c=='C': v=num(6);a=o+v[:2]
            else: v=[0,0]+num(4);a=2*p-last if last is not None else p
            b=o+v[2:4];q=o+v[4:6];t=np.linspace(0,1,22)[1:,None];cur+=list((1-t)**3*p+3*(1-t)**2*t*a+3*(1-t)*t*t*b+t**3*q);p=q;last=b
        elif c in 'QT':
            if c=='Q': v=num(4);a=o+v[:2];q=o+v[2:4]
            else: a=2*p-last if last is not None else p;q=o+num(2)
            t=np.linspace(0,1,18)[1:,None];cur+=list((1-t)**2*p+2*(1-t)*t*a+t*t*q);p=q;last=a
        elif c=='A': v=num(7);q=o+v[5:7];cur+=arc(p,v[0],v[1],v[2],v[3]>0,v[4]>0,q);p=q;last=None
    if len(cur)>1: out.append(np.array(cur))
    return out
PAD=20          # запас вокруг поля: если деталь вылезла, готовая картинка ужимается целиком, а не режется
class Art:
    def __init__(s,size=128,K=None): s.size=size;s.K=K or (6 if size==128 else max(4,round(size*4/128)) if size<=256 else 8);s.W=(128+2*PAD)*s.K;s.c=np.zeros((s.W,s.W,3));s.a=np.zeros((s.W,s.W));s.M=np.array([[1.,0,PAD],[0,1.,PAD],[0,0,1.]]);s.rng=np.random.default_rng(7)
    @contextlib.contextmanager
    def at(s,x=64,y=64,k=1.,r=0.,flip=False,sq=1.):
        """всё нарисованное внутри встаёт серединой в точку x,y: размер k, поворот r градусов"""
        old=s.M;f=np.radians(r);c,q=np.cos(f),np.sin(f);A=np.array([[c,-q,x],[q,c,y],[0,0,1.]])@np.diag([-k if flip else k,k*sq,1.])@np.array([[1,0,-64],[0,1,-64],[0,0,1.]]);s.M=old@A
        try: yield s
        finally: s.M=old
    @property
    def u(s): return abs(np.linalg.det(s.M[:2,:2]))**.5
    def _p(s,P): P=np.asarray(P,float);return ((P@s.M[:2,:2].T+s.M[:2,2])*s.K)
    def _img(s): return Image.new('1',(s.W,s.W),0)
    def path(s,d):
        m=None
        for P in flatten(d): i=s._img();ImageDraw.Draw(i).polygon([tuple(q) for q in s._p(P)],fill=1);b=np.asarray(i,bool);m=b if m is None else m^b
        return m
    def poly(s,*P): i=s._img();ImageDraw.Draw(i).polygon([tuple(q) for q in s._p(P)],fill=1);return np.array(i,bool)
    def disc(s,x,y,r,ry=None,rot=0): t=np.linspace(0,2*np.pi,96,endpoint=False);f=np.radians(rot);X=r*np.cos(t);Y=(ry or r)*np.sin(t);return s.poly(*np.stack([x+X*np.cos(f)-Y*np.sin(f),y+X*np.sin(f)+Y*np.cos(f)],1))
    def rect(s,x,y,w,h,r=0):
        if not r: return s.poly((x,y),(x+w,y),(x+w,y+h),(x,y+h))
        t=np.linspace(0,np.pi/2,10);P=[]
        for cx,cy,a in((x+w-r,y+h-r,0),(x+r,y+h-r,1),(x+r,y+r,2),(x+w-r,y+r,3)): P+=[(cx+r*np.cos(a*np.pi/2+q),cy+r*np.sin(a*np.pi/2+q)) for q in t]
        return s.poly(*P)
    def line(s,d,w,cap=True):
        i=s._img();g=ImageDraw.Draw(i);R=w*s.u*s.K/2
        for P in flatten(d) if isinstance(d,str) else [np.asarray(d,float)]:
            Q=s._p(P);n=[tuple(q) for q in Q]
            for a,b in zip(Q[:-1],Q[1:]):
                e=b-a;l=np.hypot(*e)
                if l<1e-6: continue
                e=np.array([-e[1],e[0]])/l*R;g.polygon([tuple(a+e),tuple(b+e),tuple(b-e),tuple(a-e)],fill=1)
            for k,q in enumerate(n):
                if cap or 0<k<len(n)-1: g.ellipse([q[0]-R,q[1]-R,q[0]+R,q[1]+R],fill=1)
        return np.array(i,bool)
    def cut(s,m,pad=9.):
        ys=np.where(m.any(1))[0];xs=np.where(m.any(0))[0]
        if not len(ys): return None
        p=int(pad*s.K);return slice(max(0,ys[0]-p),min(s.W,ys[-1]+p)),slice(max(0,xs[0]-p),min(s.W,xs[-1]+p)),ys[0],ys[-1]
    def over(s,sl,col,al):
        c=s.c[sl];a=s.a[sl][...,None];al=al[...,None];o=al+a*(1-al);s.c[sl]=(col*al+c*a*(1-al))/np.maximum(o,1e-6);s.a[sl]=o[...,0]
    def noise(s,sh,sx,sy=None):
        z=nd.gaussian_filter(s.rng.random(sh),((sy or sx)*s.K,sx*s.K));return (z-z.mean())/max(z.std(),1e-6)
    # ---------- деталь ----------
    def part(s,m,mat='steel',prof='bev',r=5.,k=1.,spec=.55,pw=16,gap=1.7,sh=.55,grad=.16,tex=None,rim=.42,rimc=0x86A8FF,t0=0.,H=None,on=False):
        """prof: bev — фаска r и ровный верх, dome — выпуклая, ridge — гребень посередине, flat. on=True: рисунок поверх, только там, где уже есть картинка"""
        q=s.cut(m)
        if q is None: return s
        sl=q[:2];M=m[sl];K=s.K;U=s.u;r=r*U;d=nd.distance_transform_edt(M)/K
        if H is None:
            if prof=='dome': R=min(max(d.max(),.5),r if r!=5.*U else 1e9);H=np.sqrt(np.maximum(0,1-(1-np.minimum(d/R,1))**2))*R*.92
            elif prof=='ridge': H=np.minimum(d*.95,r*3)
            elif prof=='flat': H=np.zeros_like(d)
            else: H=np.sin(np.clip(d/r,0,1)*np.pi/2)*r*.85
            w=nd.gaussian_filter(M*1.,.35*K*max(U,.5));H=nd.gaussian_filter(H,.35*K*max(U,.5))/np.maximum(w,.35)
        else: H=H[sl]
        gy,gx=np.gradient(H*k,1/K);n=np.stack([-gx,-gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=0);df=np.tensordot(L,n,1);y=np.arange(sl[0].start,sl[0].stop)[:,None];v=np.clip((y-q[2])/max(1,q[3]-q[2]),0,1)
        t=.44+.60*(df-L[2]*.72)/.9+grad*(.5-v)+t0
        if tex is not None: t=t+tex(s,M.shape,d)
        C=look(ramp(mat),t);rf=np.clip(2*df*n[2]-L[2],0,1);C=C+spec*(rf**pw)[...,None]*np.array([1,.97,.90])
        b=np.clip(n[0]*.66+n[1]*.60-.12,0,1)*np.exp(-d/(2.6*max(U,.4)));C=C+rim*b[...,None]*rgb(rimc)
        if on: s.over(sl,np.clip(C,0,1),M*np.minimum(1,s.a[sl]));return s
        if gap or sh:
            e=nd.distance_transform_edt(~M)/K;g=gap*max(U,.45)
            if sh: z=nd.gaussian_filter(np.roll(M*1.,(int(2.2*K*U),int(1.2*K*U)),(0,1)),2.2*K*max(U,.4));s.c[sl]*=(1-sh*np.clip(z,0,1)*(~M))[...,None]
            s.over(sl,np.broadcast_to(INK,C.shape),np.clip((g-e)*K+.5,0,1)*(s.a[sl]>0)*1.)
        s.over(sl,np.clip(C,0,1),M*1.);return s
    def paint(s,m,col,al=1.,soft=0.,on=True):
        """ровный цвет поверх (блик, тень, глаз); soft — размытый край"""
        M=m*1.
        if soft: M=nd.gaussian_filter(M,soft*s.K*s.u)
        A=M*al*(s.a if on else 1.);sl=(slice(None),slice(None));s.over(sl,np.broadcast_to(rgb(col),s.c.shape),A);return s
    def fire(s,m,C=FIRE,r=17.,low=.35,gap=1.7,sh=.0,core=1.,lean=0.):
        """пламя: светится само, жар растёт от края внутрь и книзу"""
        q=s.cut(m);sl=q[:2];M=m[sl];K=s.K;d=nd.distance_transform_edt(M)/K/s.u;d=nd.gaussian_filter(d,1.*K*s.u);y=np.arange(sl[0].start,sl[0].stop)[:,None];v=np.clip((y-q[2])/max(1,q[3]-q[2]),0,1)
        gx=nd.sobel(nd.gaussian_filter(d,1.2*K*s.u),axis=1)*K/8;t=np.clip(d/r,0,1)**.8*core*(.45+.75*v)+low*v**1.4*.6+.05-.10*np.clip(gx,-1,1);e=nd.distance_transform_edt(~M)/K
        if gap: s.over(sl,np.broadcast_to(INK,M.shape+(3,)),np.clip((gap*s.u-e)*K+.5,0,1)*(s.a[sl]>0)*1.)
        s.over(sl,look(np.array([rgb(c) for c in C]),t),M*1.);return s
    def gem(s,F,mat,gap=1.7,glow=.3,line=.45):
        """огранка: F — список (многоугольник, яркость 0..1). Каждая грань с переливом, рёбра светлые"""
        al=np.zeros((s.W,s.W),bool);C=ramp(mat);T=np.zeros((s.W,s.W));E=np.full((s.W,s.W),9e9);yy,xx=np.mgrid[0:s.W,0:s.W]
        for P,b in F:
            m=s.poly(*P);Q=s._p(P);c=Q.mean(0);R=max(np.hypot(*(Q-c).T).max(),1);g=((xx-c[0])*.5+(yy-c[1])*.85)/R;T=np.where(m,b+.13*np.clip(g,-1,1),T);al|=m;d=nd.distance_transform_edt(m)/s.K;E=np.where(m,d,E)
        q=s.cut(al);sl=q[:2];M=al[sl];d=nd.distance_transform_edt(M)/s.K;e=nd.distance_transform_edt(~M)/s.K
        s.over(sl,np.broadcast_to(INK,M.shape+(3,)),np.clip((gap*s.u-e)*s.K+.5,0,1)*(s.a[sl]>0)*1.);c=look(C,T[sl]);k=np.exp(-(E[sl]/(.8*s.u))**2)*np.clip((d-1.*s.u)/(1.*s.u),0,1)*line;c=c*(1-k[...,None])+C[4]*k[...,None];s.over(sl,np.clip(c,0,1),M*1.);return s
    def glint(s,x,y,r,al=1.,col=0xFFFFFF):
        """четырёхлучевой блик"""
        p=s._p([(x,y)])[0];R=r*s.u*s.K;yy,xx=np.mgrid[0:s.W,0:s.W];X=np.abs(xx-p[0])/R;Y=np.abs(yy-p[1])/R;g=np.clip(1-(X**.5+Y**.5),0,1);g=np.clip(g*3.4,0,1)+.55*np.exp(-(X*X+Y*Y)*9);s.over((slice(None),)*2,np.broadcast_to(rgb(col),s.c.shape),np.clip(g,0,1)*al*np.minimum(1,s.a));return s
    def done(s,ink=4.6,col=None):
        M=s.a>.5
        if ink: e=nd.distance_transform_edt(~M)/s.K;b=np.clip((ink-e)*s.K+.5,0,1);A=s.a[...,None];s.c=np.where(A>0,s.c*A+(1-A)*INK,INK);s.a=np.maximum(s.a,b)
        P=np.dstack([s.c*s.a[...,None],s.a]);n=s.size;ys=np.where(s.a.max(1)>.02)[0];xs=np.where(s.a.max(0)>.02)[0];p=PAD*s.K;F=128*s.K;y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1
        if min(y0,x0)>=p-1 and max(y1,x1)<=p+F+1: P=P[p:p+F,p:p+F]
        else:
            k=max(y1-y0,x1-x0,1);cy=np.clip((y0+y1)/2,max(y1-k/2,0),y0+k/2);cx=(x0+x1)/2;s.fit=k/F;q=int(k/2)+1;R=np.zeros((2*q,2*q,4));a,b=int(cy)-q,int(cx)-q;Y=slice(max(a,0),min(a+2*q,s.W));X=slice(max(b,0),min(b+2*q,s.W));R[Y.start-a:Y.stop-a,X.start-b:X.stop-b]=P[Y,X];P=R
        if P.shape[0]%n==0: k=P.shape[0]//n;P=P.reshape(n,k,n,k,4).mean((1,3))
        else: P=np.stack([np.asarray(Image.fromarray(P[...,i].astype('float32')).resize((n,n),Image.LANCZOS)) for i in range(4)],-1)
        P=P.copy();P[...,:3]/=np.maximum(P[...,3:],1e-4);return Image.fromarray((np.clip(P,0,1)*255+.5).astype('uint8'),'RGBA')
    def xy(s): y,x=np.mgrid[0:s.W,0:s.W]/s.K;return x-PAD,y-PAD
# ---------- фактуры ----------
def grain(ang=0,a=.10,s0=.5,s1=9.):
    """волокна дерева: вдоль — длинные, поперёк — частые"""
    def f(s,sh,d):
        z=s.rng.random((max(sh)*2,)*2);z=nd.gaussian_filter(z,(s0*s.K*s.u,s1*s.K*s.u));z=(z-z.mean())/z.std();z=nd.rotate(z,-ang,reshape=False,order=1);o=[(z.shape[i]-sh[i])//2 for i in(0,1)];return a*z[o[0]:o[0]+sh[0],o[1]:o[1]+sh[1]]
    return f
def rough(a=.07,s0=2.2): return lambda s,sh,d:a*s.noise(sh,s0*s.u)
