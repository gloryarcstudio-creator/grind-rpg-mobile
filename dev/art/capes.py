"""Плащи героев: сукно с круглыми складками, широкая кайма с витым шнуром и литой знак на спине.
mantle(...) шьёт плащ и запоминает выкройку в LAST; crest(H,'имя') отливает знак и кладёт его на эту же выкройку, под знаком складки расправлены.
Оси знака: x вправо и y вверх для того, кто смотрит в спину, z к смотрящему, начало в середине знака, размеры в метрах."""
import numpy as np,forge
from kiln import *
from crowns import bright,hornmat,K,low,IRON,SILVER
from weapons import At,fire_mat,tongue,stud,feather_mat,bark
from wings import quill,curve
from sculpt import M,V,hexc
from fur import hue
from dress import tone_,chain
from polish import METAL,GLOSS
LAST=[None]
class Cut:
    """выкройка: точка плаща по доле ширины s от -1 до 1 и доле длины u от плеч до низа"""
    def __init__(c,top,bot,w0,w1,jag,z0,z1,seed,wrap,cols,at,R):
        r=np.random.default_rng(seed);c.top,c.bot,c.w0,c.w1,c.jag,c.z0,c.z1,c.wrap,c.ph=top,bot,w0,w1,jag,z0,z1,wrap,r.uniform(0,6.28);c.S=np.r_[-1,np.linspace(-.90,.90,max(9,cols+1)),1];c.J=r.random(len(c.S));c.at=at;c.R=R
    def w(c,u): return c.w0+(c.w1-c.w0)*np.maximum(u,0)**.8
    def fold(c,s,u,flat=True):
        """+1 — узкая глубина складки, −1 — широкий гребень"""
        a=(s*9.4+c.ph)/2;q=1.9*(1-np.sqrt(np.sin(a)**2+.030))-.72;k=np.maximum(u,0)**1.05*(1-.25*abs(s))
        if flat and c.at is not None: x=s*c.w(u);y=c.top+(c.bot-c.top)*u-c.at;k=k*(1-.88*np.exp(-((x*x+y*y)/(c.R*c.R))**2))
        return q*k
    def __call__(c,s,u,flat=True):
        s,u=np.broadcast_arrays(np.asarray(s,float),np.asarray(u,float));p=c.top+(c.bot-c.top)*u+.02*(1-abs(s))*(1-u);p=p+c.jag*(np.interp(s,c.S,c.J)-.3)*np.clip((u-.72)/.28,0,1)**1.6
        return np.stack([s*c.w(u),p,c.z0+(c.z1-c.z0)*np.maximum(u,0)**.7+c.wrap*(abs(s)**2.2)*(1-.35*u)+.046*c.fold(s,u,flat)],-1)
    def frame(c,s,u,e=.012):
        """касательные и нормаль наружу (от спины)"""
        a=c(s+e,u)-c(s-e,u);b=c(s,np.maximum(u-e,0))-c(s,u+e);n=np.cross(b,a);f=lambda q:q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1e-9);a,b,n=f(a),f(b),f(n);k=np.where(n[...,2:]>0,-1,1);return a,b,n*k
def sheet_(c,S,U,col,tn,out,lift=0.,lo=.60,light=None):
    """кусок ткани на выкройке: вершины, треугольники, нормали, цвета"""
    s,u=[q.ravel() for q in np.meshgrid(S,U)];a,b,n=c.frame(s,u);p=c(s,u)+n*lift;A=len(S);f=[]
    for r in range(len(U)-1):
        for k in range(A-1): i=r*A+k;f+=[[i,i+1,i+A+1],[i,i+A+1,i+A]] if (r+k)%2 else [[i,i+1,i+A],[i+1,i+A+1,i+A]]
    f=np.array(f);g=np.cross(p[f[0,1]]-p[f[0,0]],p[f[0,2]]-p[f[0,0]]);n=n if out else -n
    if g@n[f[0,0]]<0: f=f[:,::-1]
    L=(lo+(1.08-lo)*sm(0,.34,u))*(1-.30*np.clip(c.fold(s,u),-1,1))*(1-.10*sm(.72,1,u)) if out else .70+.40*u
    return p,f,n,np.array([hue(col,l,tn) for l in L])
def cord_(P,N,r,col,tn,n=6,twist=0.):
    """шнур по ломаной P; twist — на сколько витков скручены две пряди"""
    P=np.array(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;B=np.cross(T,N);B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-9;N=np.cross(B,T);v=[];nn=[];cc=[]
    for i in range(len(P)):
        for k in range(n):
            a=2*np.pi*k/n;d=N[i]*np.cos(a)+B[i]*np.sin(a);g=1+.16*np.cos(2*(a-twist*i));v.append(P[i]+d*r*g);nn.append(d);cc.append(hue(col,.86+.26*(g-.84)/.32,tn))
    f=[]
    for i in range(len(P)-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]]
    f=np.array(f);v=np.array(v);nn=np.array(nn);g=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
    return v,f if g@nn[f[0,0]]>0 else f[:,::-1],nn,np.array(cc)
def mantle(rig,col,trim,inner,top=1.455,bot=.42,w0=.2,w1=.36,jag=.05,z0=-.135,z1=-.27,seed=1,wrap=.13,rows=22,cols=10,at=None,R=.17,edge=.10,cord=None,dots=None,tris=3000,hem=True,bones=('Chest','Cape1','Cape2','Cape3')):
    """at — высота середины знака, R — радиус, на котором складки расправлены; cord — цвет витого шнура (металл), dots — цвет заклёпок на кайме"""
    c=Cut(top,bot,w0,w1,jag,z0,z1,seed,wrap,cols,at,R);LAST[0]=c;C0,T0,I0=[hexc(q) for q in(col,trim,inner)];t0,t1,t2=tone_(col),tone_(trim),tone_(inner);H=top-bot;ue=1-edge*.62/H*(w1+.12);se=1-edge*.30/((w0+w1)/2);G=[]
    Si=np.linspace(-se,se,27);Ui=np.linspace(0,ue,rows);a_=np.linspace(-1,-se,3);b_=np.linspace(se,1,3);uh=np.linspace(ue,1,4);SA=np.r_[a_[:-1],Si,b_[1:]]
    def add(q,m=0.): p,f,n,k=q;G.append((p,f,n,k,np.full(len(f),m)))
    gl=GLOSS if tone_(trim) is not None and T0.max()>.55 else 0.
    add(sheet_(c,Si,Ui,C0,t0,True));add(sheet_(c,a_,Ui,T0,t1,True,.0045),gl);add(sheet_(c,b_,Ui,T0,t1,True,.0045),gl);add(sheet_(c,SA,uh,T0,t1,True,.0045),gl);add(sheet_(c,SA[::2],np.r_[Ui[::2],1.],I0,t2,False,-.010))
    # подвернутый край: валик закрывает щель между сукном и подкладкой
    s=np.r_[np.full(18,-1.),np.linspace(-1,1,40)[1:-1],np.full(18,1.)];u=np.r_[np.linspace(0,1,18),np.ones(38),np.linspace(1,0,18)];a,b,n=c.frame(s,u);add(cord_(c(s,u)-n*.0035,n,.0095,T0,t1,5),gl)
    cd=hexc(cord if cord is not None else trim);s=np.r_[np.full(26,-se),np.linspace(-se,se,40)[1:-1],np.full(26,se)];u=np.r_[np.linspace(.0,ue,26),np.full(38,ue),np.linspace(ue,.0,26)]
    for s_,u_ in(((s,u),) if hem else ((s[:26],u[:26]*.9),(s[-26:],u[-26:]*.9))): a,b,n=c.frame(s_,u_);add(cord_(c(s_,u_)+n*.0055,n,.0072,cd,tone_(cd),6,1.05),METAL)      # hem=False: низ плаща закрыт перьями
    if dots is not None:      # гранёные ромбы и точки по кайме
        D=hexc(dots);td=tone_(dots);m=int(round(2*w1*se/.062));um=(ue+1)/2;hv=(1-ue)*H
        for i,s in enumerate(np.linspace(-se*.93,se*.93,2*m+1)):
            a,b,n=[q[0] for q in c.frame(np.array([s]),np.array([um]))];p=c(s,um)+n*.0045;x,y,z=(.0135,min(.024,hv*.36),.0085) if i%2 else (.0058,.0062,.0060);v=[p+a*x,p+b*y,p-a*x,p-b*y,p+n*z];nn=[];vv=[];ff=[];cc=[]
            for k in range(4): t=[v[k],v[(k+1)%4],v[4]];g=np.cross(t[1]-t[0],t[2]-t[0]);t=t if g@n>0 else t[::-1];g=g if g@n>0 else -g;g/=np.linalg.norm(g);ff.append([len(vv),len(vv)+1,len(vv)+2]);vv+=t;nn+=[g]*3;cc+=[hue(D,.80+.34*max(0,g[1])+.10*(k%2),td)]*3
            G.append((np.array(vv),np.array(ff),np.array(nn),np.array(cc),np.full(4,GLOSS)))
    o=np.cumsum([0]+[len(g[0]) for g in G]);v,n,k=[np.vstack([g[j] for g in G]) for j in(0,2,3)];f=np.vstack([g[1]+q for g,q in zip(G,o)]);e=np.concatenate([g[4] for g in G]);part=np.zeros(len(v));part[f.ravel()]=np.repeat(e,3)
    r=forge.thin(v,f,np.c_[k*.55,n*.030],(1.,)*6,tris);i,r=np.unique(r,return_inverse=True);r=r.reshape(-1,3);m=M(v[i],r,k[i][r].mean(1),np.zeros((len(i),len(rig.names))),np.repeat(part[i][r[:,0]][:,None],3,1),60,n[i][r],k[i][r]);m.cast=True;m.calm=1.
    c.ys=[top-.02,top-.3,top-.62,min(top-.63,bot-.1)];c.bones=bones
    if len(bones)==1: m.w[:,rig.i(bones[0])]=1;return m
    return chain(rig,m,c.ys,bones)
def lay(rig,m,at,gap=.003,k=1.):
    """кладёт отлитый знак на выкройку: x и y уходят в ткань, z в нормаль"""
    c=LAST[0];x=-m.v[:,0]*k;y=at+m.v[:,1]*k;u=np.clip((c.top-y)/(c.top-c.bot),0,1.15);s=x/c.w(u);a,b,n=c.frame(s,u);m.v=c(s,u)+n*(m.v[:,2:]*k+gap);q=m.nn;f=m.f;m.nn=-a[f]*q[...,:1]+b[f]*q[...,1:2]+n[f]*q[...,2:];m.nn/=np.maximum(np.linalg.norm(m.nn,axis=-1,keepdims=True),1e-9)
    if len(c.bones)==1: m.w[:]=0;m.w[:,rig.i(c.bones[0])]=1;return m
    return chain(rig,m,c.ys,c.bones)
def wear(H,name,*a,**k):
    """плащ героя с вышитым знаком: остаётся на герое как отлитая вещь, рельеф и polish его обходят"""
    from hero_defs import onhead
    o=[mantle(H,*a,**k)]+([crest(H,name)] if name in CRESTS and k.get('at') is not None else []);return onhead(*o)
CRESTS={}
def sign(name,lo,hi,tris,**kw):
    def put(f): CRESTS[name]=(f,lo,hi,tris,kw);return f
    return put
def crest(H,name,k=1.,at=None):
    f,lo,hi,tris,kw=CRESTS[name];m={};g=f(m)
    return lay(H,forge.cast(H,'Chest',lambda p:g(At(p)),m,(np.eye(3)*K,np.zeros(3)),At.P(lo),At.P(hi),tris,kw.get('cell',.016),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k_:v for k_,v in kw.items() if k_ not in('cell','colour','relief')}),LAST[0].at if at is None else at,gap=.016 if name.endswith('3') else .003,k=k)
# ---------------------------------------------------------------- вышитые знаки: плоский рисунок, набитый валиком
def poly_(i,P):
    P=np.array(P,float);d=np.full(i.x.shape,9.,F);w=np.zeros(i.x.shape,bool);n=len(P)
    for a in range(n):
        p,q=P[a],P[(a+1)%n];e=q-p;t=np.clip(((i.x-p[0])*e[0]+(i.y-p[1])*e[1])/(e@e),0,1);d=np.minimum(d,np.hypot(i.x-p[0]-e[0]*t,i.y-p[1]-e[1]*t));c=(p[1]>i.y)!=(q[1]>i.y);w^=c&(i.x<(q[0]-p[0])*(i.y-p[1])/((q[1]-p[1]) or 1e-9)+p[0])
    return np.where(w,-d,d)
def smooth_(P,n=8):
    """мягкий замкнутый контур через точки"""
    P=np.array(P,float);o=[]
    for a in range(len(P)):
        p0,p1,p2,p3=[P[(a+j-1)%len(P)] for j in range(4)]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    return o
def pad(i,d,h=.009,r=.012,z=0.): return (np.hypot(np.maximum(d+r,0)/r*h,i.z-z)-h)/K*.72        # подушка высотой h с округлым краем шириной r
def petal(i,x,y,a,L,w,bend=0.,k0=.30):
    """лепесток от точки (x,y) под углом a от вертикали: сырое расстояние в метрах"""
    a=np.radians(a);dx,dy=np.sin(a),np.cos(a);X,Y=i.x-x,i.y-y;u=X*dx+Y*dy;v=X*dy-Y*dx;t=np.clip(u/L,0,1);v=v-bend*L*t*t;W=w*np.where(t<k0,np.sqrt(np.maximum(1-((k0-t)/k0)**2,0)),np.cos(np.clip((t-k0)/(1-k0),0,1)*np.pi/2)**.9);return np.where((u<0)|(u>L),np.hypot(np.where(u<0,u,u-L),v),(abs(v)-W)*.86)
def bar(i,a,b,r,r1=None):
    a=np.array(a,float);b=np.array(b,float);e=b-a;t=np.clip(((i.x-a[0])*e[0]+(i.y-a[1])*e[1])/max(e@e,1e-12),0,1);return np.hypot(i.x-a[0]-e[0]*t,i.y-a[1]-e[1]*t)-(r if r1 is None else r+(r1-r)*t)
def path(i,P,r,r1=None):
    P=[np.array(p,float) for p in P];n=len(P)-1;f=lambda t:r if r1 is None else r+(r1-r)*t;return low(*[bar(i,P[k],P[k+1],f(k/n),f((k+1)/n)) for k in range(n)])
def spiral(cx,cy,r0,r1,a0,a1,n=16): return [(cx+(r0+(r1-r0)*t)*np.cos(a0+(a1-a0)*t),cy+(r0+(r1-r0)*t)*np.sin(a0+(a1-a0)*t)) for t in np.linspace(0,1,n)]
def silk(a,b=None): return Mat(cloudy(a,b if b is not None else a,3.),shine=.5,edge=.5,rise=lambda p:.006*np.sin((p[0]+p[1])*52))
def blot(i,r,th=.006,z=0.): return np.maximum(np.hypot(i.x,i.y)-r,abs(i.z-z)-th)/K*.9
def hoop(i,R,r,z=.006,zs=1.): return (np.hypot(np.hypot(i.x,i.y)-R,(i.z-z)/zs)-r)/K*.9
def fan(i,n,ph=0.):
    """одна точка вместо n по кругу: (x вдоль луча вверх)"""
    a=np.arctan2(i.x,i.y)-ph;t=2*np.pi/n;a=(a+t/2)%t-t/2;r=np.hypot(i.x,i.y);return At((r*np.sin(a)/K,r*np.cos(a)/K,i.p[2]))
from plates import enamel
from armory import VOID
B=(-.15,-.16,-.010);T_=(.15,.16,.017)
@sign('iskra',(-.12,-.13,-.01),(.12,.15,.017),700,cell=.018)
def _(m):
    m.update(a=silk(0xFF9A2E,0xE85A1A),b=silk(0xFFE9A8,0xFFC850))
    def s(i): d=low(petal(i,-.006,-.100,-4,.235,.048,.16,.34),petal(i,-.040,-.098,-10,.150,.030,-.26,.40),petal(i,.040,-.098,12,.172,.032,.26,.40),np.hypot(i.x,(i.y+.066)*1.25)-.052);return [(pad(i,d,.008),'a'),(pad(i,low(petal(i,.002,-.092,3,.120,.026,.14,.36),petal(i,.022,-.088,16,.076,.014,.2,.4)),.008,.010,.005),'b')]
    return s
@sign('veresk',B,T_,1100,cell=.018)
def _(m):
    m.update(a=silk(0x86F0BE,0x46C08C),g=GOLD,l=silk(0xD49CFF,0xA060E0))
    def s(i): st=path(i,[(-.012,-.135),(.002,-.05),(-.002,.03),(.006,.085)],.0060,.0040);lv=low(*[petal(i,(-.004,.002)[k%2],-.090+.040*k,sd*(62-5*k),.092-.012*k,.0200-.002*k,.12*sd) for k in range(4) for sd in(1,-1)]);bl=low(*[np.hypot(i.x-x,i.y-y)-r for x,y,r in((.006,.128,.0110),(-.012,.112,.0115),(.022,.110,.0110),(-.008,.090,.0115),(.018,.088,.0115),(.006,.105,.0120))]);return [(pad(i,lv,.007,.010),'a'),(pad(i,st,.007,.005,.004),'g'),(pad(i,bl,.010,.010,.002),'l')]
    return s
@sign('grom',B,T_,900,cell=.018)
def _(m):
    m.update(g=GOLD,w=silk(0xF2F6FF,0xB8C8E0))
    def s(i): bx=lambda x,y,w,h,r:np.hypot(np.maximum(abs(i.x-x)-w+r,0),np.maximum(abs(i.y-y)-h+r,0))-r;hd=np.maximum(bx(0,.062,.108,.044,.014),-(np.hypot(i.x,i.y-.130)-.040));return [(pad(i,low(bx(0,-.055,.0135,.082,.008),np.hypot(i.x,i.y+.138)-.017),.008,.008),'w'),(pad(i,hd,.010,.010),'g'),(pad(i,low(bx(-.050,.062,.009,.050,.004),bx(.050,.062,.009,.050,.004)),.008,.005,.006),'w')]
    return s
@sign('klyk',B,T_,700,cell=.018)
def _(m):
    m.update(a=silk(0xD8C49A,0xA88A5E))
    def s(i): return [(pad(i,low(*[petal(i,-.072+.048*k+.020,.115-.020*abs(k-1.4),190-2*k,.225-.030*abs(k-1.4),.0145,.06,.42) for k in range(4)]),.008,.008),'a')]
    return s
@sign('sever',(-.16,-.17,-.01),(.16,.17,.017),1100,cell=.018)
def _(m):
    m.update(a=silk(0xF8FDFF,0xBCE4F8),b=gem(0x58C8FF))
    def s(i): f=fan(i,6);x=abs(f.x);g=At((x/K,f.p[1],f.p[2]));d=low(bar(g,(0,0),(0,.142),.0075,.0050),bar(g,(0,.070),(.040,.108),.0058,.0038),bar(g,(0,.104),(.024,.128),.0050,.0034),bar(g,(0,.036),(.026,.050),.0055,.0050));return [(pad(i,d,.008,.006),'a'),(low(i.egg((0,0,.005),(.0175,.0175,.0110)),f.egg((0,.148,.004),(.0085,.0085,.0080))),'b')]
    return s
@sign('yara',(-.13,-.13,-.01),(.13,.13,.017),900,cell=.018)
def _(m):
    m.update(g=GOLD,c=silk(0xF6EAD0,0xE0C890),t=gem(0x22D8C4))
    def s(i): f=fan(i,7);h=fan(i,7,np.pi/7);return [(pad(i,petal(f,0,.048,0,.068,.0175),.008,.008),'g'),(pad(i,petal(h,0,.048,0,.050,.0130),.007,.007),'c'),(low(pad(i,np.hypot(i.x,i.y)-.044,.009,.010),hoop(i,.028,.0055,.010)),'g'),(i.egg((0,0,.008),(.0190,.0190,.0095)),'t')]
    return s
@sign('vikhr',B,T_,900,cell=.018)
def _(m):
    m.update(a=silk(0x3A6AE0,0x2340A0),b=silk(0x66C4FF,0x2E90E0))
    def s(i):
        w=lambda y,x0,x1,cx,cy,R,sg:[(x0,y),(.5*(x0+x1),y+.010*sg),(x1,y)]+spiral(cx,cy,R,R*.35,-sg*np.pi/2,sg*(np.pi*1.15),12)
        return [(pad(i,low(path(i,w(.030,-.130,.045,.045,.072,.042,1),.0115,.0070),path(i,w(-.062,-.120,.020,.020,-.096,.034,-1),.0110,.0065)),.008,.009),'a'),(pad(i,path(i,w(-.015,-.095,.085,.085,.012,.027,1),.0105,.0060),.008,.008),'b')]
    return s
@sign('zola',(-.12,-.12,-.01),(.12,.13,.017),800,cell=.018)
def _(m):
    m.update(a=silk(0xFF8A2A,0xE0481A),b=silk(0xFFE08A,0xFFB02E))
    def s(i): f=fan(i,7);return [(pad(i,petal(f,0,.012,0,.100,.0230,.18),.008,.009),'a'),(pad(i,petal(f,0,.012,0,.056,.0120,.16),.008,.007,.005),'b'),(i.egg((0,0,.008),(.0200,.0200,.0095)),'b')]
    return s
@sign('bulat',(-.15,-.17,-.01),(.15,.17,.020),1000,cell=.018)
def _(m):
    m.update(g=GOLD,r=silk(0xA02A1E,0x6A1614),y=silk(0xFFD25A,0xFFA02E),k=silk(0x3A0E10))
    S=smooth_([(-.108,.110),(-.112,.0),(-.072,-.090),(0,-.148),(.072,-.090),(.112,.0),(.108,.110),(.050,.128),(0,.112),(-.050,.128)])
    def s(i): d=poly_(i,S);e=np.hypot(i.x,abs(i.y-.006)+.050)-.092;f=low(abs(e)-.0055,*[petal(i,sg*.040,.050,sg*20,.062,.0125,-sg*.45) for sg in(1,-1)]);sl=petal(i,0,-.026,0,.064,.0095,0,.5);return [(pad(i,d,.006,.008),'r'),(pad(i,low(abs(d+.004)-.0062,f),.010,.006,.002),'g'),(pad(i,e+.012,.008,.010,.002),'y'),(pad(i,sl,.006,.006,.007),'k')]
    return s
@sign('mara',(-.14,-.15,-.01),(.14,.15,.017),900,cell=.018)
def _(m):
    m.update(a=silk(0xF0ECFA,0xB8B0D8),b=bright(lambda p:mix(rgb(0x2AC8B0),rgb(0xD8FFF4),sm(-.05,.05,p[1]*K)[:,None]),.8))
    def s(i): c=np.maximum(np.hypot(i.x,i.y+.004)-.112,-(np.hypot(i.x,i.y-.034)-.094));return [(pad(i,c,.009,.009),'a'),(pad(i,low(petal(i,0,-.030,0,.120,.0270,.10,.35),petal(i,-.012,-.026,-24,.060,.0130),petal(i,.012,-.026,24,.066,.0130)),.009,.009,.002),'b')]
    return s
@sign('voron',(-.13,-.16,-.01),(.13,.15,.017),800,cell=.018)
def _(m):
    m.update(a=silk(0xE0B44A,0xA87A28),b=silk(0xF6E7C2,0xD8BC84),am=gem(0xFFA826))
    def s(i): a=.62;x=i.x*np.cos(a)-i.y*np.sin(a);y=i.x*np.sin(a)+i.y*np.cos(a);j=At((x/K,y/K,i.p[2]));f=petal(j,0,-.090,0,.225,.0400,.05,.45);n=np.maximum(f,-(low(bar(j,(.010,-.010),(.050,.018),.0035),bar(j,(-.010,.028),(-.050,.052),.0035))));return [(pad(i,n,.008,.008),'a'),(pad(i,bar(j,(0,-.150),(.006,.085),.0065,.0030),.008,.005,.005),'b'),(j.egg((0,-.098,.006),(.0165,.0165,.0110)),'am')]
    return s
# ---------------------------------------------------------------- третья звезда: литые знаки
def dish(i,R,rim=.0115,z=.004): return blot(i,R-.002,.006),hoop(i,R,rim,z)
@sign('iskra3',(-.17,-.17,-.012),(.17,.21,.045),2600)
def _(m):
    m.update(blue=enamel(0x3A66E0,0x1A2C80),gold=GOLD,fire=fire_mat(-.19,.16),core=bright(0xFFF2C0,1.),gem=gem(0xFF7A1E))
    def s(i):
        D,_=dish(i,.128);f=fan(i,12,np.pi/12);rm=low(hoop(i,.133,.0125),np.maximum(hoop(i,.112,.0045,.008),-i.y*0-9));q=At((abs(i.p[0]),i.p[1],i.p[2]));fl=blend(blend(tongue(i,(0,-.082,.016),(.02,1,.10),.250,.050,1,.45),tongue(i,(-.048,-.062,.014),(-.42,1,.06),.150,.034,-1,.45),.03),tongue(i,(.048,-.062,.014),(.42,1,.06),.165,.034,1,.45),.03);st=low(*[i.egg((np.sin(a)*.133,np.cos(a)*.133,.012),(.0125,.0125,.0125)) for a in np.linspace(.75,2*np.pi-.75,7)]);o,g=stud(i,(0,-.133,.020),(0,0,1),.0230)
        return [(D,'blue'),(low(rm,o),'gold'),(fl,'fire'),(i.egg((0,-.040,.026),(.0230,.0360,.0140)),'core'),(low(g,st),'gem')]
    return s
@sign('veresk3',(-.19,-.18,-.012),(.19,.18,.045),2800)
def _(m):
    m.update(dark=enamel(0x5A3A8E,0x2C1A50),gold=GOLD,mint=Mat(cloudy(0xA8FFD8,0x42C890,5),shine=.6,edge=.8),lil=gem(0xC47CF8),gem=gem(0x5CF5B0))
    def s(i):
        D=blot(i,.122);cr=np.maximum(np.hypot(i.x,i.y)-.155,-(np.hypot(i.x+.012,i.y-.034)-.128));mo=pad(i,cr,.016,.016,.006);rm=hoop(i,.121,.0055,.004);st=i.horn([(-.010,-.100,.012),(.004,-.040,.018),(-.004,.020,.020),(.006,.075,.020)],[.0080,.0070,.0060,.0045],14);lv=low(*[i.leaf(((-.002,.002)[k%2],-.072+.036*k,.016),(sd*1.,.62+.06*k,.12),(0,0,1),.082-.010*k,.0205-.002*k,.5) for k in range(4) for sd in(1,-1)]);bl=low(*[i.egg((x,y,.022),(r,r,r)) for x,y,r in((.006,.112,.0125),(-.014,.096,.0130),(.024,.094,.0125),(-.010,.074,.0130),(.020,.072,.0130),(.006,.088,.0150))]);gs=low(*[i.egg((np.sin(a)*.139,-np.cos(a)*.139,.020),(.0120-.0025*abs(k),)*3) for k,a in zip(range(-2,3),np.arange(-2,3)*.52)])
        return [(D,'dark'),(low(mo,rm,st),'gold'),(lv,'mint'),(bl,'lil'),(gs,'gem')]
    return s
@sign('grom3',(-.19,-.19,-.012),(.19,.19,.048),2800)
def _(m):
    m.update(hide=Mat(cloudy(0x3E86C8,0x1E3E70,3),metal=True,rise=hammered(.8),rough=.25),gold=GOLD,bolt=bright(lambda p:mix(rgb(0x7AD0FF),rgb(0xFFFFFF),sm(.3,.7,fbm(p[0]*3,p[1]*3,p[2]*3,2))[:,None]),.9),st=IRON)
    Z=[(.040,.118),(-.052,.010),(-.010,.014),(-.040,-.118),(.052,.012),(.010,.008)]
    def s(i):
        r=np.hypot(i.x,i.y);D=np.maximum(i.egg((0,0,-.050),(.150,.150,.072)),(r-.132)/K);rm=low(hoop(i,.136,.0140,.006),hoop(i,.108,.0050,.012));f=fan(i,8);sp=low(f.rod((0,.136,.010),(0,.176,.014),.0125,.0020),f.egg((0,.136,.018),(.0165,.0165,.0110)));b=np.maximum(poly_(i,Z)-.004,abs(i.z-.030)-.0100+.05*np.maximum(poly_(i,Z)+.014,0))/K*.7
        return [(D,'hide'),(low(rm,sp),'gold'),(b,'bolt')]
    return s
@sign('klyk3',(-.19,-.19,-.012),(.19,.19,.046),2800)
def _(m):
    m.update(hide=Mat(cloudy(0x6A3A2A,0x3A1C18,4),shine=.4,rise=lambda p:.02*fbm(p[0]*7,p[1]*7,p[2]*7,3)),br=BRONZE,cut=bright(lambda p:mix(rgb(0xFF3A1E),rgb(0xFFD08A),sm(-.012,.012,.012-abs((p[0]*K+.05*p[1]*K+.024)%.048-.024))[:,None]),.75),bone=hornmat(0xB89A68,0xF0E0B8,0xFFFFFF,lambda p:p[1],-.5,.6))
    def s(i):
        D=blot(i,.126,.009);cl=low(*[petal(i,-.044+.050*k+.012,.100-.014*abs(k-1),187,.200-.024*abs(k-1),.0165,.05,.45) for k in range(3)]);D=np.maximum(D,-(np.maximum(cl,-(i.z-.002))/K));C=np.maximum(cl+.001,abs(i.z-.004)-.004)/K*.8;rm=hoop(i,.128,.0115,.006);f=fan(i,16);sti=f.rod((-.007,.106,.010),(.007,.106,.010),.0036);q=At((abs(i.p[0]),i.p[1],i.p[2]));t=low(q.horn([(.040,-.140,.010),(.120,-.110,.018),(.158,-.020,.020),(.130,.090,.016)],[.0185,.0200,.0145,.0014],14),q.horn([(.050,.150,.006),(.110,.120,.012),(.148,.080,.014)],[.0150,.0120,.0012],7));cp=low(i.rod((-.046,-.142,.010),(.046,-.142,.010),.0235),i.rod((-.054,.150,.006),(.054,.150,.006),.0180));return [(D,'hide'),(C,'cut'),(low(rm,cp,sti),'br'),(t,'bone')]
    return s
@sign('sever3',(-.20,-.20,-.012),(.20,.20,.046),3000)
def _(m):
    m.update(deep=enamel(0x2A7AC0,0x123A78),ice=ice(0x3AA0E0,0xB8ECFF,0xFFFFFF),sil=Mat(0xDCEAF8,metal=True,rise=hammered(.5),rough=.2),gem=gem(0x58C8FF))
    def s(i):
        f=fan(i,6);g=At((abs(f.p[0]),f.p[1],f.p[2]));h=fan(i,6,np.pi/6);D=blot(i,.112);rm=hoop(i,.114,.0090,.004);a=low(g.rod((0,.020,.014),(0,.150,.012),.0110,.0080),g.crystal((0,.140,.012),(0,.192,.010),.0170,6,.7),g.crystal((.004,.060,.014),(.054,.098,.012),.0100,6,.5),g.crystal((.004,.098,.013),(.044,.138,.011),.0090,6,.5));b=h.crystal((0,.105,.008),(0,.150,.008),.0130,6,.6);return [(D,'deep'),(low(rm,h.egg((0,.114,.010),(.0140,.0140,.0110))),'sil'),(low(a,b),'ice'),(i.egg((0,0,.016),(.0300,.0300,.0180)),'gem')]
    return s
@sign('yara3',(-.18,-.24,-.012),(.18,.18,.046),3000)
def _(m):
    m.update(gold=GOLD,tq=gem(0x22D8C4),en=enamel(0x1AA898,0x0A5A58),f1=feather_mat(0x2AD0BC,0x0E8078),f2=feather_mat(0xFF8A2E,0xE0481A),f3=feather_mat(0xFFF6DC,0xE8D09A))
    def s(i):
        D=np.maximum(i.egg((0,0,-.030),(.110,.110,.052)),(np.hypot(i.x,i.y)-.098)/K);f=fan(i,9);h=fan(i,9,np.pi/9);r1=f.crystal((0,.100,.006),(0,.172,.010),.0190,4,.85,0,0.,.8);r2=h.rod((0,.100,.006),(0,.140,.008),.0110,.0070);bd=low(hoop(i,.100,.0110,.006),hoop(i,.058,.0070,.022));o,g=stud(i,(0,0,.026),(0,0,1),.0340);bs=low(f.egg((0,.079,.018),(.0095,.0095,.0080)),h.egg((0,.144,.009),(.0105,.0105,.0100)));fe=[quill(At((i.p[0],i.p[1],i.p[2]+.004/K)),(x,-.085),180+a,L,.0260,.0090,.2,.10) for x,a,L in((0,0,.150),(-.045,18,.135),(.045,-18,.135))]
        return [(D,'en'),(low(r1,r2,bd,o),'gold'),(low(g,bs),'tq'),(fe[0],'f3'),(fe[1],'f1'),(fe[2],'f2')]
    return s
@sign('vikhr3',(-.18,-.18,-.012),(.18,.18,.046),2800)
def _(m):
    m.update(gold=GOLD,en=enamel(0x3458C8,0x182870),w1=Mat(cloudy(0xFFFFFF,0xC8E6FF,4),shine=.6,edge=.8),w2=Mat(cloudy(0x7AD0FF,0x2E88E8,4),shine=.6,edge=.8),gem=gem(0x46B0FF))
    def s(i):
        D=blot(i,.124);rm=hoop(i,.127,.0105,.005)
        def arm(a0,r0,L,w): return i.horn([(np.cos(a)*r,np.sin(a)*r,z) for a,r,z in((a0,r0,.018),(a0+.55,r0+L*.38,.024),(a0+1.15,r0+L*.70,.022),(a0+1.80,r0+L*.92,.016),(a0+2.45,r0+L,.012))],[w*.55,w*1.05,w,w*.6,.0014],12)
        A=[arm(k*2*np.pi/5,.030,.122,.0180) for k in range(5)];C=low(*[i.egg((np.cos(k*2*np.pi/5+2.35)*.151,np.sin(k*2*np.pi/5+2.35)*.151,.010),(.0130,.0130,.0120)) for k in range(5)]);o,g=stud(i,(0,0,.024),(0,0,1),.0270);return [(D,'en'),(low(rm,o,C),'gold'),(low(*A[::2]),'w1'),(low(*A[1::2]),'w2'),(g,'gem')]
    return s
@sign('zola3',(-.18,-.18,-.012),(.18,.20,.048),2800)
def _(m):
    r=lambda p:np.hypot(p[0],p[1])*K;m.update(iron=Mat(cloudy(0x4E444E,0x2A2028,3),metal=True,rise=hammered(2.),rough=.35),gold=Mat(0xF09A3A,metal=True,rise=hammered(.5),rough=.2),fire=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.03,.075,r(p))[:,None]),rgb(0xF2500E),sm(.075,.150,r(p))[:,None]),.9),gem=gem(0xFF6A1E))
    def s(i):
        D=blot(i,.112,.009);rm=hoop(i,.114,.0100,.006);f=fan(i,7);h=fan(i,7,np.pi/7);b=low(*[tongue(i,(np.sin(a)*.030,np.cos(a)*.030,.014),(np.sin(a),np.cos(a),.05),.138,.030,1,.45) for a in np.arange(7)*2*np.pi/7]);c=h.rod((0,.108,.006),(0,.162,.012),.0150,.0015);cl=h.egg((0,.114,.010),(.0175,.0130,.0130));o,g=stud(i,(0,0,.026),(0,0,1),.0340);return [(D,'iron'),(c,'iron'),(low(rm,cl,o),'gold'),(b,'fire'),(g,'gem')]
    return s
@sign('bulat3',(-.22,-.15,-.014),(.22,.18,.060),3400)
def _(m):
    m.update(sc=Mat(cloudy(0xD83A26,0x8A1A14,4),metal=True,rise=hammered(.8),rough=.25),gold=GOLD,eye=bright(lambda p:mix(rgb(0xFFF0A0),rgb(0xF26A12),sm(.012,.062,np.hypot(p[0],p[1])*K)[:,None]),.7),slit=VOID,horn=hornmat(0x4A2420,0xC07A2A,0xFFE6A0,lambda p:np.hypot(p[0],p[1]),.45,.85))
    def s(i):
        q=At((abs(i.p[0]),i.p[1],i.p[2]));ex=.150;d=np.hypot(i.x,abs(i.y)+.098)-.1795;D=np.maximum(d+.004,abs(i.z)-.008)/K*.85;ld=(np.hypot(d,i.z-.010)-.0130)/K*.9;w=np.maximum(np.hypot(i.x,abs(i.y)+.070)-.128,0);E=np.maximum(i.egg((0,0,-.016),(.078,.078,.052)),0*d-9);E=np.maximum(E,(d+.010)/K);sl=i.egg((0,0,.024),(.0085,.0520,.0170))
        ow=(np.hypot(np.hypot(i.x,i.y)-.066,i.z-.026)-.0050)/K;ow=np.maximum(ow,(d+.006)/K);H=low(*[q.horn([(x,y,.012),(x+a*.45,y+b*.55,.020),(x+a,y+b,.014)],[r_,r_*.8,.0014],8) for x,y,a,b,r_ in((.0,.082,.0,.085,.0150),(.050,.068,.024,.076,.0140),(.095,.042,.044,.058,.0125))]);L=low(*[q.horn([(x,-y,.012),(x+a*.5,-y-b*.5,.016),(x+a,-y-b,.010)],[r_,r_*.8,.0014],7) for x,y,a,b,r_ in((.030,.078,.010,.036,.0110),(.080,.052,.024,.030,.0100))]);cn=q.horn([(.142,.0,.012),(.178,.004,.016),(.206,.022,.010)],[.0150,.0120,.0014],8)
        S=low(*[q.leaf((x,y,.014),(x*.9,(1 if y>0 else -1)*.8,.25),(0,0,1),.046,.0190,-.3) for y in(.036,-.036) for x in(.074,.100)]+[q.leaf((.090,0,.016),(1,0,.1),(0,0,1),.048,.0170,-.3)]);return [(low(D,S),'sc'),(low(ld,ow,cn),'gold'),(E,'eye'),(sl,'slit'),(low(H,L),'horn')]
    return s
@sign('mara3',(-.19,-.17,-.014),(.19,.21,.085),3600)
def _(m):
    m.update(dark=enamel(0x5A3A9A,0x241450),sil=SILVER,bone=Mat(cloudy(0xF6EEDC,0xD2C4A6,4),shine=.4,rise=lambda p:.010*fbm(p[0]*8,p[1]*8,p[2]*8),edge=.6),soul=bright(lambda p:mix(rgb(0x2AC8B0),rgb(0xE0FFF6),sm(.05,.16,-p[1]*K+.20)[:,None]),1.))
    def s(i):
        G=1.72;q=At((i.p[0]/G,(i.p[1]+.012/K)/G,(i.p[2]+.036/K)/G));sk=q.egg((0,.010,-.012),(.0560,.0520,.0620));fc=q.egg((0,-.016,.026),(.0400,.0360,.0300));jw=box(q.p,q.P((0,-.045,.030)),(.0250/K,.0130/K,.0190/K),.010/K);ch=q.egg((.030,-.014,.032),(.0145,.0110,.0150),True);b=blend(blend(blend(sk,fc,.05),jw,.04),ch,.04);br=q.rod((.008,.016,.047),(.034,.013,.037),.0082,.0060,True);b=blend(b,br,.03)
        ey=q.egg((.0195,-.003,.050),(.0145,.0125,.0180),True);no=q.egg((0,-.020,.058),(.0050,.0085,.0100));tw=np.maximum(abs(((q.x+.004)%.008)-.004)-.0010,abs(q.x)-.022)/K;th=np.maximum(np.maximum(tw,abs(q.y+.0480)/K-.010/K),(.040-q.z)/K);b=cut(cut(cut(b,ey),no),th);b=np.maximum(b,-(i.z+.006)/K/G);gl=q.egg((.0190,-.002,.0415),(.0085,.0080,.0080),True)
        D=blot(i,.112);rm=hoop(i,.116,.0095,.004);w=At((abs(i.p[0]),i.p[1],i.p[2]));H=low(w.horn([(.040,-.128,.008),(.118,-.092,.014),(.156,.000,.014),(.140,.105,.010)],[.0110,.0210,.0170,.0014],14),w.horn([(.140,-.030,.010),(.172,.010,.012),(.176,.062,.008)],[.0110,.0095,.0012],7));kn=i.egg((0,-.124,.012),(.0220,.0180,.0160));F=low(*[tongue(i,(x,.088,.010),(x*4,1,0),h,.026,sg,.6) for x,h,sg in((-.062,.080,-1),(0,.110,1),(.062,.080,1))])
        return [(D,'dark'),(low(rm,H,kn),'sil'),(b*G,'bone'),(gl*G,'soul'),(F,'soul')]
    return s
@sign('voron3',(-.16,-.23,-.012),(.16,.14,.046),3000)
def _(m):
    m.update(gold=GOLD,navy=enamel(0x3A5AA8,0x182450),am=gem(0xFFA826),f1=feather_mat(0x5A86D8,0x24408E),f2=feather_mat(0xF0C050,0xB87A20),brz=BRONZE)
    def s(i):
        j=At((i.p[0],i.p[1]-.030/K,i.p[2]));D=blot(j,.086);rm=low(hoop(j,.088,.0110,.006),hoop(j,.058,.0055,.010));f=fan(j,12);te=f.rod((0,.092,.006),(0,.108,.006),.0095,.0080);g=np.maximum(j.egg((0,0,.0),(.054,.054,.034)),-(j.z)/K);n=j.horn([(-.030,-.030,.036),(.004,.004,.040),(.026,.034,.034)],[.0010,.0050,.0010],8);k=At((i.p[0],i.p[1],i.p[2]+.002/K));A=[quill(k,(x,-.030),180+a,L,.0270,.0090,.15,.12,z) for x,a,L,z in((0,0,.190,.004),(-.030,20,.180,.0),(.030,-20,.180,.0),(-.052,42,.150,-.003),(.052,-42,.150,-.003))];bd=low(*[i.egg((np.sin(np.radians(180+a))*r+x,-.030+np.cos(np.radians(180+a))*r,.012),(.0115,.0115,.0100)) for x,a,r in((-.030,20,.105),(.030,-20,.105))])
        return [(D,'navy'),(low(rm,te,bd),'gold'),(g,'am'),(n,'brz'),(low(A[0],A[3],A[4]),'f1'),(low(A[1],A[2]),'f2')]
    return s
@sign('plumage',(-.40,-.33,-.03),(.40,.12,.045),3600,cell=.020)
def _(m):
    g=lambda a,b,c:Mat(lambda p:mix(mix(rgb(a),rgb(b),sm(.05,-.14,p[1]*K)[:,None]),rgb(c),sm(-.14,-.30,p[1]*K)[:,None])*(.86+.28*fbm(p[0]*16,p[1]*4,p[2]*16,2))[:,None],shine=.5,edge=.6)
    m.update(f1=g(0x1E2438,0x2C3A66,0x5A86D8),f2=g(0x242C48,0x344A84,0x4468B8))
    def s(i):
        a=low(*[quill(i,(x,.075),180-x*42,.285,.046,.0100,.22,.16,.010) for x in np.linspace(-.245,.245,7)]);b=low(*[quill(i,(x,-.030),180-x*42,.290,.047,.0100,.22,.16,-.004) for x in np.linspace(-.275,.275,8)]);return [(a,'f1'),(b,'f2')]
    return s
@sign('morok',(-.17,-.19,-.01),(.17,.20,.017),1500,cell=.018)
def _(m):
    m.update(a=silk(0x8CFFB4,0x34C878),b=silk(0xF4FFE8,0xB4FFC4),h=silk(0xEAD9B0,0xB0945E))
    def s(i):
        X=At((abs(i.x)/K,i.y/K,i.z/K));fl=low(petal(i,-.010,-.080,-10,.250,.052,-.34,.30),petal(i,-.030,-.075,-34,.150,.034,-.62,.40),petal(i,.026,-.078,20,.190,.040,.50,.36),np.hypot(i.x,(i.y+.044)*1.1)-.056);hn=path(X,[(.010,-.128),(.066,-.112),(.114,-.060),(.132,.010),(.116,.070),(.082,.108)],.0230,.0040);pr=low(petal(X,.122,-.056,100,.046,.0110,.2,.2),petal(X,.136,.012,80,.034,.0095,.2,.2));dn=petal(i,0,-.120,180,.066,.016,0,.3)
        return [(pad(i,fl,.0085),'a'),(pad(i,low(petal(i,-.004,-.070,-6,.140,.026,-.30,.34),petal(i,.020,-.066,22,.086,.016,.4,.36)),.0045,.010,.0090),'b'),(low(pad(i,hn,.0085),pad(i,pr,.0065,.008)),'h'),(pad(i,dn,.0065,.008),'h')]
    return s
def brush(m,P,R,name='tail'):
    """лисий хвост в своей плоскости: x и y в плоскости, z поперёк; пряди лежат рядами и расходятся к кончику"""
    Q=curve(P,26)
    def near(x,y):
        D=np.full(x.shape,9.,F);U=np.zeros(x.shape,F);S=np.zeros(x.shape,F)
        for k in range(25): e=Q[k+1]-Q[k];t=np.clip(((x-Q[k,0])*e[0]+(y-Q[k,1])*e[1])/(e@e),0,1);dx=x-Q[k,0]-e[0]*t;dy=y-Q[k,1]-e[1]*t;d=np.hypot(dx,dy);w=d<D;D=np.where(w,d,D);U=np.where(w,(k+t)/25,U);S=np.where(w,np.sign(e[0]*dy-e[1]*dx),S)
        return D,U,S
    def tone(p): _,u,_2=near(p[0]*K,p[1]*K);j=.07*(fbm(p[0]*9,p[1]*9,p[2]*9,2)-.5)*2;c=mix(mix(rgb(0xD8601A),rgb(0xFFA22E),sm(.10,.55,u)[:,None]),rgb(0xFFF8E2),sm(.68,.74,u+j)[:,None]);return c*(.86+.28*fbm(p[0]*20,p[1]*20,p[2]*20,2))[:,None]
    m[name]=Mat(tone,shine=.35,edge=.7)
    def s(i):
        d,u,sg=near(i.x,i.y);r=np.hypot(d,i.z);th=np.arctan2(i.z,d*sg);R_=np.interp(u,np.linspace(0,1,len(R)),R);w=np.abs(((th*5/(2*np.pi))%1)*2-1);row=u*7.5+.55*w;f=row%1;env=np.clip(u*7,0,1)*np.clip((1-u)*6,0,1);return [((r-R_*(1+env*(.20*f-.10-.10*sm(.80,1.,f))))/K*.60,name)]
    return s
def hung(H,o):
    """хвост висит на тех же пружинах, что и плащ"""
    y=o.v[:,1];a=np.clip((y-.62)/.26,0,1);b=np.clip((y-.36)/.26,0,1);o.w[:]=0;o.w[:,H.i('Cape1')]=a;o.w[:,H.i('Cape2')]=(1-a)*b;o.w[:,H.i('Cape3')]=(1-a)*(1-b);return o
def tail(H):
    """свой хвост Лисы: плоскость поперёк спины"""
    m={};g=brush(m,[(.110,1.03),(.230,.92),(.325,.72),(.350,.52),(.335,.36),(.400,.235)],[.026,.058,.090,.098,.064,.004]);return hung(H,forge.cast(H,'Body',lambda p:g(At(p)),m,(np.array([[0,0,1.],[0,1,0],[-1,0,0]])*K,np.array([.0,0,0])),At.P((.05,.19,-.14)),At.P((.50,1.07,.14)),3400,.022,.03,up=(0,1,0)))
def tails(H):
    """третья звезда Лисы: ещё два хвоста по бокам"""
    o=[]
    for s in(1,-1): m={};g=brush(m,[(.030,.040),(.110,-.110),(.240,-.250),(.300,-.400),(.275,-.530),(.350,-.640)],[.026,.056,.084,.088,.056,.004]);o.append(forge.cast(H,'Cape2',lambda p:g(At(p)),m,(np.diag([s*1.,1.,1.])*K,np.array([0,1.02,-.205])),At.P((-.03,-.67,-.13)),At.P((.45,.10,.13)),2400,.022,.03,up=(0,1,0)))      # игра вешает их на Cape2 целиком, см. Models.Stars
    return o
def quiver(H,at,tilt,kind,cols=None):
    """колчан за спиной: кожа, оковка, стрелы с оперением. Начало чертежа у дна, y к устью, z от спины"""
    fox=kind=='fox';m=dict(hide=Mat(cloudy(*((0x9A5C30,0x5E3418) if fox else (0x5A3630,0x30191A)),4),shine=.4,rise=lambda p:.012*fbm(p[0]*8,p[1]*8,p[2]*8,3)),gold=GOLD if fox else BRONZE,wood=Mat(grain(0xD8B07A,0x9A6C3E,1,6.),shine=.3),f1=feather_mat(*((0xFFF4DA,0xE0C48E) if fox else (0xE84A3A,0x8E1E22))),f2=feather_mat(*((0xFF8A2E,0xC84A14) if fox else (0xE8DCC0,0xA8926A))),gem=gem(0x7CF07A if fox else 0xFF4A3A),lace=Mat(cloudy(0xE8D2A0,0xC0A060,4),shine=.3))
    m.update(cols or {})
    AR=[((-.026,.012),(-.10,1,.06),.585),((.024,.016),(.10,1,.05),.560),((.0,-.020),(.0,1,-.08),.600),((-.004,.026),(-.02,1,.12),.540),((.030,-.012),(.14,1,-.05),.545)]
    def s(i):
        j=At((i.p[0],i.p[1],i.p[2]*1.16));r=np.hypot(j.x,j.z);w=lambda y:np.interp(y,[0,.03,.20,.40],[.044,.052,.060,.071]);bd=np.maximum(np.maximum(r-w(i.y),-(i.y)),i.y-.402)/K*.85;ho=np.maximum(r-w(i.y)+.010,.330-i.y)/K;bd=np.maximum(bd,-ho);b=lambda y,h,t:(np.hypot(np.maximum(abs(i.y-y)-h,0),r-w(i.y)-.001)-t)/K*.85
        tr=low(b(.398,.0,.0085),b(.300,.0,.0050),b(.342,.0,.0050),b(.118,.0,.0060),b(.010,.004,.0075));a=np.arctan2(j.x,j.z);st=low(*[j.rod((np.sin(q)*.0665,.306,np.cos(q)*.0665),(np.sin(q+sg*.36)*.0685,.337,np.cos(q+sg*.36)*.0685),.0034) for q in np.linspace(-1.5,1.5,6) for sg in(1,)]);o,g=stud(i,(0,.215,.0545),(0,-.06,1),.0230);lf=low(*[i.leaf((x,.215+dy,.054),(sx,sy,.04),(0,0,1),L,.0165,.6) for x,dy,sx,sy,L in((.018,.0,1,.55,.052),(-.018,.0,-1,.55,.052),(0,.022,0,1,.058),(0,-.022,0,-1,.066))])
        sh=[];A=[];B_=[]
        for k,((x,z),d,L) in enumerate(AR):
            d=np.array(d,float);d/=np.linalg.norm(d);c=np.array([x,.24,z]);e=c+d*(L-.24);sh.append(i.rod(tuple(c),tuple(e),.0056));T=low(*[i.leaf(tuple(e-d*.120),tuple(d+np.array([np.sin(q),0,np.cos(q)])*.13),(np.cos(q),0,-np.sin(q)),.128,.0230,.0) for q in(k*.7,k*.7+2.09,k*.7+4.19)]);(B_ if k%2 else A).append(T)
        return [(bd,'hide'),(low(tr,o,lf),'gold'),(st,'lace'),(g,'gem'),(low(*sh),'wood'),(low(*A),'f1'),(low(*B_),'f2')]
    c,k=np.cos(np.radians(tilt)),np.sin(np.radians(tilt));R=np.array([[c,-k,0],[k,c,0],[0,0,1.]]);d=R@np.array([0,1.,0]);return forge.cast(H,'Chest',lambda p:s(At(p)),m,(R@np.diag([-1.,1.,-1.])*K,np.array(at,float)-d*.2),At.P((-.13,-.02,-.11)),At.P((.13,.64,.12)),3600,.0165,.03,up=(0,1,0))
if __name__=='__main__':
    import time
    from make_heroes import hrig,human
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp,sys
    def job(n):
        t=time.time();H=hrig(human()[1])
        try: mantle(H,0x2F5673,0xC9973A,0x1E3549,at=1.,cord=0xFFC84A,dots=0x46B0FF);L=[crest(H,n)];return n,sum(len(m.f) for m in L),round(time.time()-t,1),*forge.cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-600:]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[1:] or list(CRESTS)): print(*r)
