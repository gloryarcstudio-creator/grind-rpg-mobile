"""Великаны, отлитые по формулам. Голем: сколотые глыбы со слоями породы, щели до самой лавы, мох шапками, друзы и янтарное сердце в груди.
Оси героя, метры, поза с разведёнными руками. Кость -> список камней, каждый кусок отливает forge.cast; тело, движения и пружины прежние (monsters.py)."""
import numpy as np,forge
from scipy.spatial.transform import Rotation as Rot
from kiln import *
from sculpt import V
F=np.float32;import os;LOG=os.environ.get('LOG')
E=lambda x,y,z:Rot.from_euler('xyz',[x,y,z],degrees=True)
def smax(a,b,k): return -blend(-a,-b,k)
def low(*a): return np.minimum.reduce(a)
class Rock:
    """глыба: скруглённый ящик, сколотый плоскостями"""
    def __init__(s,c,h,seed,rot=None,n=26,cut_=(.80,1.0),k=.016,soft=.30,rough=1.):
        s.a=rough;
        g=np.random.default_rng(seed*13+5);s.c=np.array(c,F);s.h=np.array(h,F);s.R=(rot.as_matrix() if rot is not None else np.eye(3)).astype(F);s.k=k*(min(h)/.2);s.r=soft*min(h);s.f=g.uniform(-9,9,3).astype(F)
        u=g.normal(size=(n,3));u/=np.linalg.norm(u,axis=1)[:,None];s.U=[(a.astype(F),F(np.linalg.norm(a*s.h)*(1+.30*(np.abs(a).max()<.8))*g.uniform(*cut_))) for a in u]
    def __call__(s,p):
        q=[p[i]-s.c[i] for i in range(3)];q=[q[0]*s.R[0,j]+q[1]*s.R[1,j]+q[2]*s.R[2,j] for j in range(3)];m=float(min(s.h))
        d=box(q,(0,0,0),tuple(s.h-s.r),s.r)
        for u,o in s.U: d=smax(d,q[0]*u[0]+q[1]*u[1]+q[2]*u[2]-o,s.k)
        x,y,z=(q[i]/m*.16+s.f[i] for i in range(3));X,Y,Z=(p[i]+s.f[i] for i in range(3))
        lay=Y*13+X*3.2+1.6*fbm(X*3.5,Y*3.5,Z*3.5,2);t=lay%1;step=sm(.0,.10,t)*(1-sm(.80,1.,t));amp=sm(.42,.60,fbm(X*4.1+7,Y*4.1,Z*4.1,2));pit=sm(.62,.76,fbm(X*21,Y*21,Z*21,2))
        return d-m*(.13*(fbm(x*7,y*7,z*7,2)-.5))+s.a*(.013*(1-step)*amp+.012*pit)-s.a*.010*(fbm(X*17,Y*30,Z*17,2)-.5)
class Veins:
    """щели: границы ячеек, рваные шумом; heat(p) от 0 до 1 говорит, где они раскрыты"""
    def __init__(s,lo,hi,n,seed,heat,w=.022):
        s.g=np.random.default_rng(seed);s.c=(np.array(hi)+lo)/2;s.r=(np.array(hi)-lo)/2*.86;u=s.g.normal(size=(n*9,3));u/=np.linalg.norm(u,axis=1)[:,None];k=[0]      # центры ячеек лежат на оболочке, поровну друг от друга
        while len(k)<n: k.append(int(np.argmax(np.min(np.linalg.norm(u[:,None]-u[k][None],axis=2),1)*s.g.uniform(.72,1,len(u)))))
        s.P=(s.c+u[k]*s.r).astype(F);s.heat=heat;s.w=w;s.o=seed*1.7
    def __call__(s,p):
        t=[(p[i]-s.c[i])/s.r[i] for i in range(3)];k=np.maximum(np.sqrt(sum(v*v for v in t)),.05);p0=p;p=[(s.c[i]+t[i]*s.r[i]/k).astype(F) for i in range(3)]      # щель идёт вглубь, к середине куска
        q=[p[i]+.040*(noise(p[0]*9+s.o+i*5,p[1]*9+i*3,p[2]*9)-.5)+.010*(noise(p[0]*26+i*7,p[1]*26+s.o,p[2]*26+i)-.5) for i in range(3)]
        d1=np.full(p[0].shape,1e9,F);i1=np.zeros(p[0].shape,int)
        for k,c in enumerate(s.P): d=(q[0]-c[0])**2+(q[1]-c[1])**2+(q[2]-c[2])**2;a=d<d1;d1=np.where(a,d,d1);i1=np.where(a,k,i1)
        e=np.full(p[0].shape,9.,F);A=s.P[i1]
        for k,c in enumerate(s.P): e=np.where(i1==k,e,np.minimum(e,((q[0]-c[0])**2+(q[1]-c[1])**2+(q[2]-c[2])**2-d1)/(2*np.maximum(np.linalg.norm(A-c,axis=1),1e-3))))
        h=np.clip(s.heat(p0),0,1);return e*np.minimum(k,1.),h*(0 if os.environ.get('NOV') else 1)
def near(c,r0,r1): return lambda p:1-sm(r0,r1,ball(p,c,0))
def patch(f,seed,lo=.46,hi=.62): return lambda p:sm(lo,hi,fbm(p[0]*f+seed,p[1]*f+seed*.7,p[2]*f,2))
def glowgem(a,b,c,lit): m=ice(a,b,c);m.lit=lit;m.haze=.8;return m
HOT=(0xC8340A,0xFF7E18,0xFFCC58)
def rockmat(c1,c2,c3,veins=None,seed=1,tilt=.25,lichen=.5,wet=0.):
    """порода слоями; у раскрытых щелей камень раскалён"""
    a,b,c=(rgb(x) for x in(c1,c2,c3));sp=rgb(0xB9B48A)
    def col(p):
        x,y,z=p;s=(y+tilt*x-.15*z)*11+3.2*fbm(x*3.1+seed,y*3.1,z*3.1,3);t=.5+.5*np.sin(s);u=.5+.5*np.sin(s*2.7+1.3);q=mix(mix(a,b,sm(.30,.72,t)[:,None]),c,(sm(.70,.95,u)*.55)[:,None])
        q=q*(.80+.42*fbm(x*17+seed,y*17,z*17,3))[:,None]
        if lichen: k=sm(.60,.70,fbm(x*9+seed*3,y*9,z*9+4,3))*lichen;q=mix(q,sp,k[:,None])
        return q
    m=Mat(col,shine=.2,edge=.95)
    if veins:
        def glow(p):
            e,h=veins(p);k=np.exp(-np.maximum(e-veins.w*h,0)/.020)*sm(.12,.7,h);return np.clip(k,0,1)[:,None]*np.array([.95,.34,.04],F)*.60
        m.glow=glow;m.warm=True
    return m
def lavamat(at=None):
    def col(p):
        n=fbm(p[0]*8,p[1]*8+2,p[2]*8,3);return mix(mix(rgb(HOT[0]),rgb(HOT[1]),sm(.30,.52,n)[:,None]),rgb(HOT[2]),sm(.52,.72,n)[:,None])
    m=Mat(col,shine=.1,edge=0.);m.lit=.95;return m
MOSS_=(0x3F6A22,0x7FAE34,0xC6DE62)
def mossmat():
    def col(p): n=fbm(p[0]*13,p[1]*13,p[2]*13,3);f=fbm(p[0]*48,p[1]*30,p[2]*48,2);return mix(mix(rgb(MOSS_[0]),rgb(MOSS_[1]),sm(.30,.55,n)[:,None]),rgb(MOSS_[2]),sm(.50,.75,n*.6+f*.4)[:,None])
    return Mat(col,shine=.05,edge=.55)
def moss(up,p,seed,cover,thick=.045,slope=.42):
    """up(y) — расстояние до камня, сдвинутого на y; под навесом мох не растёт"""
    """d_up — тот же камень, опущенный под мох: сверху выступает шапка, края рваные и свисают прядями"""
    x,y,z=p;m=fbm(x*5+seed,z*5+1.,y*3+seed,2);r=.020*(fbm(x*22,y*14,z*22,2)-.5)+.012*(noise(x*52,y*30,z*52)-.5);m=m-.6*sm(.03,-.02,np.minimum(up(-.11),up(-.26)));return np.maximum(up(thick)+thick*slope-r,(cover-m)*.16)
def strands_(p,L):
    """свисающие пряди: L = [(точка, длина, толщина, снос)]"""
    o=[]
    for i,((x,y,z),l,r,(dx,dz)) in enumerate(L):
        for k,(a,b,f) in enumerate(((0,0,1.),(.030,-.012,.66),(-.024,.022,.80))[:2+i%2]):
            q=.012*(-1)**(i+k);tx,tz=(a,b) if abs(dx)<abs(dz) else (b,a);X,Z=x+tx,z+tz;o.append(horn(p,[(X,y+.03,Z),(X+dx*.4+q,y-l*f*.35,Z+dz*.5),(X+dx*.8-q,y-l*f*.7,Z+dz*.9),(X+dx,y-l*f,Z+dz)],[r*.75,r*.72,r*.5,.0015],9))
    return low(*o)
def lift(p,dy): return (p[0],p[1]-dy,p[2])
JOBS=[]
def shoot(H,bone,f,m,lo,hi,tris,cell=.016,colour=.06,**k):
    """ставит кусок в очередь, отливает pour()"""
    if os.environ.get('JUST') and bone not in os.environ['JUST']: lo=np.array(lo);hi=lo+.05;f=lambda q:[(ball(q,tuple(lo+.025),.02),next(iter(m)))];cell=.01
    JOBS.append(((H,bone,f,m,(np.eye(3),np.zeros(3)),lo,hi,tris,cell,colour),dict(dict(bury=.03,even=.88,tone=.22,ao=.85),**k)));return len(JOBS)-1
def _one(i):
    if isinstance(i,list): return i
    a,k=JOBS[i];m=forge.cast(*a,**k);return m,(a[1],a[7],*forge.cast.log)
def pour(o):
    """отливает очередь в четыре руки"""
    import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as P: r=P.map(_one,[x for x in o if isinstance(x,int)],1)
    if LOG: [print(*x[1]) for x in r]
    r=iter(r);JOBS_=[next(r)[0] if isinstance(x,int) else x for x in o];JOBS.clear();return JOBS_
def tree(H,p0,bone,k=1.,seed=4,cols=(0xF0801E,0xFFB03A,0xD8481E,0xFFD05A)):
    """кривое деревце: ствол с корой отлит, листья острые, с изломом по жилке"""
    from weapons import bark
    from sculpt import M,wrow
    g=np.random.default_rng(seed);p0=np.array(p0,float);T=[([(0,-.07,0),(.025,.09,-.012),(-.022,.21,.012),(.026,.33,0),(.030,.41,0)],[.040,.030,.023,.014,.004]),([(-.018,.19,.01),(-.075,.255,.02),(-.135,.32,.03)],[.017,.012,.003]),([(.004,.25,.0),(.070,.295,-.015),(.140,.345,-.03)],[.016,.011,.003]),([(.012,.13,0),(.055,.165,.025),(.100,.215,.05)],[.014,.010,.003]),([(0,-.03,0),(.055,-.060,.05),(.105,-.12,.08)],[.026,.017,.004]),([(0,-.03,0),(-.060,-.055,.03),(-.115,-.12,.04)],[.025,.017,.004]),([(0,-.03,0),(-.01,-.05,-.06),(-.02,-.11,-.11)],[.024,.016,.004])]
    o=[shoot(H,bone,lambda q:[(low(*[horn(q,[tuple(p0+V(*a)*k) for a in P],[r*k for r in R],10) for P,R in T]),'w')],dict(w=bark(0x9A7050,0x55392A)),p0+V(-.19,-.17,-.18)*k,p0+V(.19,.45,.15)*k,900,.0095*k)]
    v=[];f=[];c=[];n=[];tone=[rgb(x) for x in cols];lit=np.array([-.35,.80,.50])/np.linalg.norm([-.35,.80,.50])
    for q,R,m in((V(.03,.42,0),.135,230),(V(-.135,.34,.03),.105,140),(V(.145,.37,-.03),.105,140),(V(.105,.235,.05),.065,60)):
        t=tone[int(g.integers(4))]
        for i in range(m):
            z=1-2*(i+.5)/m;a=i*2.39996;d=V(np.sqrt(1-z*z)*np.cos(a),z,np.sqrt(1-z*z)*np.sin(a))+g.normal(size=3)*.18;d/=np.linalg.norm(d);x=p0+(q+d*R*V(1,.85,1)*g.uniform(.74,1.04))*k;u=np.cross(d,g.normal(size=3));u/=np.linalg.norm(u);u=u+d*.55+V(0,-.35,0);u/=np.linalg.norm(u);s=np.cross(u,d);s/=np.linalg.norm(s);up=np.cross(s,u);L=.066*k*g.uniform(.8,1.25);W=L*.32;b=len(v)
            up=up if up@d>0 else -up;v+=[x,x+u*L*.42+s*W+up*W*.35,x+u*L,x+u*L*.42-s*W+up*W*.35,x+u*L*.48-up*W*.05];h=.5+.5*(d@lit);cc=np.clip((mix(t,tone[int(g.integers(4))],.45))*(.62+.55*h)*g.uniform(.9,1.1),0,1);e=[np.clip(cc*j,0,1) for j in(.76,1.,1.18,1.,.86)];nn=d*.75+up*.5;nn/=np.linalg.norm(nn)
            for tr in((0,1,4),(1,2,4),(2,3,4),(3,0,4)):
                A,B,C=(v[b+j] for j in tr);tr=tr if np.cross(B-A,C-A)@nn>0 else tr[::-1];f.append([b+j for j in tr]);c.append([e[j] for j in tr]);n.append([nn]*3)
    c=np.array(c);m=M(np.array(v),np.array(f),c.mean(1),wrow(H,len(v),bone),None,20,np.array(n),c);m.calm=0.;m.cast=True;return o+[m]
# ================================================================ голем
G1,G2,G3=0x97795E,0x68503F,0xC8A67C
def stones(L): return [Rock(*a[:4],**(a[4] if len(a)>4 else {})) for a in L]
def slab(R,veins=None,depth=.034,mossy=None,extra=None,cutters=(),seed=1):
    """сцена куска: камни R, щели до лавы, мох; cutters — что вырезать"""
    def f(p):
        d=low(*[r(p) for r in R]);raw=d
        for c in cutters: d=np.maximum(d,-c(p))
        o=[]
        if veins is not None:
            e,h=veins(p);w=.021+(veins.w-.017)*sm(.5,.95,h);on=h>.5;gap=np.where(on,w-e,-.05);o.append((np.maximum(raw+depth,np.where(on,e-w-.012,.05)),'lava'));d=smax(d,gap*.9,.010)
        o.append((d,'rock'))
        if mossy: cover,th=mossy;o.append((moss(lambda y:low(*[r(lift(p,y)) for r in R]),p,seed,cover,th),'moss'))
        return (o+extra(p)) if extra else o
    return f
def crystals(p,L,n=6): return low(*[crystal(p,a,b,r,n,.42,k*1.7,.18,.86) for k,(a,b,r) in enumerate(L)])
def golem(H,p,h):
    """H — скелет, p(кость) — её место, h — середина головы"""
    c=p('Chest');M_={};o=[];amber=glowgem(0xD85A08,0xFFA81C,0xFFE88C,.70);honey=glowgem(0xF08A14,0xFFCB4E,0xFFFBDC,.85)
    def mats(v,seed,**k): return dict(rock=rockmat(G1,G2,G3,v,seed,**k),lava=lavamat(),moss=mossmat(),amber=amber,honey=honey)
    # грудь: две плиты, ворот, горб; в середине дупло с сердцем
    hc=c+V(0,-.02,.255);R=stones([(c+V(0,.00,-.01),(.47,.36,.33),1,E(6,0,0)),(c+V(-.265,.075,.20),(.235,.235,.185),2,E(-6,-16,9)),(c+V(.265,.070,.20),(.235,.240,.185),31,E(-6,16,-7)),(c+V(0,.235,.235),(.215,.090,.120),4,E(18,0,3)),(c+V(-.13,-.225,.19),(.165,.115,.145),5,E(0,-10,6)),(c+V(.13,-.230,.19),(.165,.110,.145),25,E(0,12,-8)),(c+V(-.10,.24,-.20),(.27,.23,.23),6,E(-14,8,6)),(c+V(.20,.22,-.18),(.20,.20,.21),26,E(-10,-14,-10))])
    heat=near(hc,.16,.46);noise_=patch(3.4,2.);v=Veins(c+V(-.55,-.42,-.4),c+V(.55,.45,.45),13,8,lambda q:np.maximum(heat(q)*1.2,.75*noise_(q)),.024)
    A=np.linspace(0,2*np.pi,12)[:-1];rng=np.random.default_rng(4);rim=[(hc+V(np.cos(a)*.128,np.sin(a)*.128,-.085),hc+V(np.cos(a)*(.150+.03*(i%2)),np.sin(a)*(.150+.03*(i%2)),.045+.055*(i%2)),.030+.010*(i%2)) for i,a in enumerate(A+.1)]
    heart=[(hc+V(0,0,-.12),hc+V(0,.012,.150),.066),(hc+V(-.055,.040,-.12),hc+V(-.088,.075,.095),.043),(hc+V(.058,.032,-.12),hc+V(.095,.058,.085),.044),(hc+V(.020,-.062,-.12),hc+V(.030,-.104,.090),.043),(hc+V(-.048,-.046,-.12),hc+V(-.076,-.078,.070),.036)]
    pit=lambda q:egg(q,tuple(hc+V(0,0,.05)),(.158,.158,.200))-.020*(noise(q[0]*20,q[1]*20,q[2]*20)-.5)
    back=[(c+V(x,.34,z),c+V(x,.34,z)+V(x*.9,1,-.62+z*.3)/np.linalg.norm(V(x*.9,1,-.62+z*.3))*l,r) for x,z,l,r in((-.27,-.24,.44,.072),(-.10,-.32,.62,.092),(.10,-.28,.46,.076),(-.19,-.13,.27,.050),(.03,-.17,.31,.052),(-.35,-.14,.24,.044),(.21,-.22,.28,.050),(-.01,-.41,.34,.050))]
    ex=lambda q:[(egg(q,tuple(hc+V(0,0,-.10)),(.150,.150,.060)),'lava'),(crystals(q,rim[::2]+heart[1:]),'amber'),(crystals(q,rim[1::2]+heart[:1]),'honey'),(crystals(q,back[::2]),'amber'),(crystals(q,back[1::2]),'honey')]
    o.append(shoot(H,'Chest',slab(R,v,.040,(.50,.050),ex,(pit,),3),mats(v,1),c+V(-.62,-.45,-.72),c+V(.62,1.02,.56),7600,.0165))
    # живот и таз
    t=p('Abdomen');R=stones([(t+V(0,.02,.03),(.29,.20,.245),7),(t+V(-.02,.20,.02),(.25,.13,.21),101,E(0,12,4)),(t+V(.02,.36,.0),(.27,.13,.21),103,E(4,-10,-3))]);v=Veins(t+V(-.35,-.3,-.3),t+V(.35,.4,.35),5,3,patch(3.,5.,.40,.56),.022);o.append(shoot(H,'Torso',slab(R[1:],v,.03),mats(v,4),t+V(-.36,-.02,-.30),t+V(.36,.54,.32),1300,.018));o.append(shoot(H,'Abdomen',slab(R[:1],v,.03),mats(v,5),t+V(-.36,-.26,-.30),t+V(.36,.28,.36),1100,.018))
    b=p('Body');R=stones([(b+V(0,.05,.03),(.37,.185,.27),8,E(4,0,0)),(b+V(0,-.02,.235),(.150,.150,.075),28,E(-10,0,45)),(b+V(-.25,.06,.17),(.13,.13,.10),29,E(0,-24,10)),(b+V(.25,.06,.17),(.13,.13,.10),30,E(0,24,-8))]);v=Veins(b+V(-.45,-.25,-.35),b+V(.45,.3,.4),6,6,lambda q:.8*patch(3.,9.)(q),.022);o.append(shoot(H,'Body',slab(R,v,.03),mats(v,6),b+V(-.50,-.28,-.36),b+V(.50,.30,.40),2000,.018))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd);k=0 if s>0 else 50
        # плечо: глыба с плитой сверху и мхом
        R=stones([(a+V(s*.03,.06,0),(.285,.255,.290),14+k,E(0,0,-s*12)),(a+V(s*.02,.225,-.02),(.255,.105,.250),15+k,E(4,s*10,-s*20)),(a+V(s*.16,-.02,.17),(.150,.140,.120),16+k,E(0,s*24,0))]);v=Veins(a+V(-.4,-.35,-.4),a+V(.4,.45,.4),6,11+k,lambda q:1.05*patch(2.6,3.+k)(q),.026)
        st=[(a+V(s*(.02+.205*np.cos(z)),.15-.06*abs(np.cos(z)),.235*np.sin(z)),l_*.62,r_,(s*.05*np.cos(z),.05*np.sin(z))) for z,l_,r_ in((1.9,.15,.017),(1.5,.24,.021),(1.15,.17,.018),(.7,.25,.020),(.35,.16,.016),(2.4,.17,.016),(-.2,.2,.018),(-.9,.22,.020),(-1.5,.18,.018))]
        o.append(shoot(H,'Shoulder'+sd,slab(R,v,.036,(.36,.052),lambda q:[(strands_(q,st)-.010*(noise(q[0]*40,q[1]*16,q[2]*40)-.5),'moss')],(),7+k),mats(v,7+k),a+V(-.40,-.32,-.44),a+V(.44,.46,.44),3600,.0165))
        R=stones([((a+e)/2+V(s*.08,0,0),(.19,.145,.155),17+k)]);o.append(shoot(H,'UpperArm'+sd,slab(R),mats(None,8+k),(a+e)/2+V(-.32,-.22,-.24),(a+e)/2+V(.32,.22,.24),420,.018))
        # локоть: раскалённый сустав в крошке
        ch=[(e+V(np.cos(z)*.10,np.sin(z)*.135,np.sin(z*2.1)*.125),(.055,.045,.05),80+i+k,E(i*40,i*70,0),dict(n=12,rough=.45)) for i,z in enumerate(np.arange(7)*.9+s)];R=stones(ch);o.append(shoot(H,'LowerArm'+sd,lambda q,R=R:[(low(*[r(q) for r in R]),'rock'),(ball(q,tuple(e),.118),'lava')],mats(None,9+k),e+V(-.22,-.22,-.22),e+V(.22,.22,.22),900,.014))
        m_=(e+w)/2+V(s*.06,0,0);R=stones([(m_,(.265,.190,.210),20+k,E(0,0,s*4)),(m_+V(s*.06,.115,.02),(.190,.090,.170),21+k,E(6,0,-s*7)),(m_+V(s*.13,-.03,.15),(.120,.120,.085),22+k,E(0,s*10,0))]);v=Veins(m_-.34,m_+.34,6,12+k,lambda q:1.1*patch(3.2,7.+k,.42,.56)(q),.025);o.append(shoot(H,'LowerArm'+sd,slab(R,v,.034,(.60,.040),None,(),9+k),mats(v,10+k),m_+V(-.34,-.28,-.28),m_+V(.34,.28,.30),2400,.0165))
        # кулак: ладонь, костяшки и большой палец отдельными камнями
        g=w+V(s*.22,-.02,0);R=stones([(g,(.215,.195,.235),23+k)]+[(g+V(s*.155,-.030,-.165+.112*i),(.105,.110,.058),40+i+k,E(0,0,-s*(6+4*i%3)),dict(n=11)) for i in range(4)]+[(g+V(s*.02,-.10,.22),(.135,.075,.075),46+k,E(0,s*28,0),dict(n=11))]);v=Veins(g-.32,g+.32,5,14+k,lambda q:1.05*patch(3.6,11.+k,.42,.56)(q),.022);o.append(shoot(H,'Wrist'+sd,slab(R,v,.030),mats(v,11+k),g+V(-.32,-.28,-.36),g+V(.32,.26,.36),2600,.0165))
        # ноги
        R=stones([((u+l)/2+V(0,.02,0),(.190,.265,.200),30+k),(u+V(s*.03,.03,.05),(.175,.155,.165),95+k)]);o.append(shoot(H,'UpperLeg'+sd,slab(R),mats(None,12+k),l+V(-.28,-.06,-.30),u+V(.28,.26,.30),1100,.018))
        q_=(l+f)/2;R=stones([(q_+V(0,.02,0),(.215,.255,.215),33+k),(l+V(0,.01,.115),(.145,.125,.110),92+k,E(-10,0,45),dict(n=11)),(q_+V(0,-.04,.135),(.135,.150,.090),93+k)]);v=Veins(q_-.36,q_+.36,6,16+k,lambda q:1.1*patch(3.,2.+k,.42,.56)(q),.025);o.append(shoot(H,'LowerLeg'+sd,slab(R,v,.034,None,lambda q,l=l:[(ball(q,tuple(l+V(0,.03,.02)),.128),'lava')]),mats(v,13+k),q_+V(-.30,-.32,-.30),q_+V(.30,.46,.32),2200,.0165))
        R=stones([(f+V(0,.105,-.02),(.190,.115,.190),98+k),(f+V(0,.060,.10),(.200,.075,.235),36+k)]+[(f+V(-.130+.130*i,.048,.300-.03*abs(i-1)),(.066,.055,.085),70+i+k,None,dict(n=12,rough=.45)) for i in range(3)]);o.append(shoot(H,'Foot'+sd,slab(R),mats(None,14+k),f+V(-.30,-.05,-.30),f+V(.30,.26,.46),1500,.017))
    # голова: лоб нависает, глаза глубоко в глазницах, нос клином, скулы плитами
    m=mats(None,20,tilt=.05,lichen=.35);m['eye']=lavamat();m['eye'].color=lambda q:mix(rgb(0xFF8A14),rgb(0xFFF3B0),(1-sm(.012,.045,np.hypot(abs(q[0])-(.100),(q[1]-h[1]-.030)*1.3)))[:,None]);m['eye'].lit=1.;m['tusk']=BONE
    X=lambda q:(abs(q[0]),q[1],q[2])
    skull=stones([(h+V(0,.035,-.025),(.200,.185,.205),9,None,dict(cut_=(.88,1.0),rough=.5)),(h+V(0,.165,-.06),(.150,.070,.150),109,E(-8,0,4)),(h+V(0,-.052,.165),(.135,.036,.070),47,None,dict(n=12,rough=.45)),(h+V(0,.030,.205),(.038,.080,.052),46,E(-16,0,0),dict(n=11,rough=.45)),(h+V(.160,.120,.02),(.060,.070,.120),62,E(0,0,-20)),(h+V(-.165,.110,.02),(.060,.075,.120),63,E(0,0,16))])
    brow=stones([(h+V(.098,.107,.180),(.120,.040,.066),49,E(0,16,17),dict(n=12,rough=.45)),(h+V(.150,-.022,.125),(.062,.062,.082),55,E(0,24,-8),dict(n=12,rough=.45))])
    sock=lambda q:egg(X(q),(.092+h[0],h[1]+.034,h[2]+.205),(.066,.038,.060))
    def f(q):
        qx=X(q);d=low(*[r(q) for r in skull]);br=low(*[r(qx) for r in brow]);d=np.maximum(d,-sock(q));d=low(d,br);x,y,z=q
        sign=low(rod(qx,(.0,h[1]+.186,h[2]+.17),(.034,h[1]+.150,h[2]+.19),.008),rod(qx,(.0,h[1]+.158,h[2]+.18),(.022,h[1]+.135,h[2]+.20),.006));mo=moss(lambda y:low(*[r(lift(q,y)) for r in skull[:2]]),q,31,.34);mo=np.maximum(mo,(z-h[2]-.115-.03*noise(x*20,y*20,z)))
        hang=[(h+V(sx*.205,.10-.02*i,.05-.07*i),.10+.03*((i*7+(sx>0))%3),.018,(sx*.015,-.01)) for sx in(-1,1) for i in range(4)]+[(h+V(xx,.10,-.235),.13+.03*(i%2),.021,(0,-.02)) for i,xx in enumerate((-.13,-.04,.05,.14))]
        tk=horn(qx,[(.074,h[1]-.070,h[2]+.205),(.078,h[1]-.110,h[2]+.222),(.070,h[1]-.150,h[2]+.222)],[.022,.018,.002],8)
        return [(d,'rock'),(egg(qx,(.092,h[1]+.030,h[2]+.176),(.056,.027,.034)),'eye'),(low(mo,strands_(q,hang)-.010*(noise(x*40,y*16,z*40)-.5)),'moss'),(tk,'tusk')]
    o.append(shoot(H,'Head',f,m,h+V(-.32,-.30,-.32),h+V(.32,.34,.32),6200,.0115,colour=.03))
    jw=stones([(h+V(0,-.168,.055),(.172,.066,.160),11,None,dict(cut_=(.86,1.),rough=.4)),(h+V(0,-.215,.165),(.098,.062,.062),48,E(10,0,0),dict(n=12,rough=.45)),(h+V(.105,-.245,.11),(.050,.075,.045),64,E(0,0,8),dict(n=11,rough=.45)),(h+V(-.105,-.240,.11),(.050,.070,.045),65,E(0,0,-8),dict(n=11,rough=.45)),(h+V(0,-.290,.150),(.048,.075,.040),66,None,dict(n=11,rough=.45))])
    def f(q):
        qx=X(q);tk=low(horn(qx,[(.112,h[1]-.130,h[2]+.175),(.122,h[1]-.070,h[2]+.205),(.108,h[1]-.004,h[2]+.212)],[.030,.024,.002],10),horn(qx,[(.044,h[1]-.130,h[2]+.200),(.046,h[1]-.090,h[2]+.216),(.042,h[1]-.055,h[2]+.216)],[.020,.016,.002],8))
        return [(low(*[r(q) for r in jw]),'rock'),(egg(q,tuple(h+V(0,-.108,.075)),(.125,.022,.105)),'lava'),(tk,'tusk')]
    o.append(shoot(H,'Maw',f,m,h+V(-.24,-.42,-.16),h+V(.24,.04,.28),2600,.0115,colour=.03));return pour(o+tree(H,p('UpperArm.L')+V(.10,.33,-.04),'Shoulder.L',1.4))
# ================================================================ Хозяин Стужи
from crowns import SILVER,bright
from plates import enamel
def N_(v): v=np.array(v,float);return v/np.linalg.norm(v)
def hair(a,b,c,f=17.,k=1.):
    """волос: тёмный в глубине, светлый по гребню пряди"""
    def col(p): s=strands((p[0],p[1],p[2]),f);return mix(mix(rgb(a),rgb(b),sm(.30,.52,s)[:,None]),rgb(c),sm(.50,.72,s)[:,None])
    return Mat(col,shine=.38,rise=lambda p:.034*k*(strands(p,f)-.55),edge=.6)
def rime(p,k=1.): return k*(.016*fbm(p[0]*16,p[1]*16,p[2]*16,3)-.008)
def spikes(p,L,n=6,tip=.44): return low(*[crystal(p,c,tuple(np.array(c)+N_(d)*l),r,n,tip,i*1.3,.24,.9) for i,(c,d,l,r) in enumerate(L)])
def frostmats(m):
    m.update(ice=ice(0x1670BC,0x5CC8F6,0xF0FDFF),pale=ice(0x6CC2F0,0xC4F2FF,0xFFFFFF),steel=Mat(0x74A4E8,metal=True,rise=hammered(1.2),rough=.2),dark=enamel(0x34568C,0x1E3560),silver=SILVER,rime=Mat(cloudy(0xFFFFFF,0xC2E2F8,9),shine=.35,edge=.6),cloth=Mat(cloudy(0x24406E,0x182C50,5),shine=.15),fur=Mat(lambda p:mix(mix(rgb(0x8FAECB),rgb(0xDCE9F5),sm(.28,.50,strands(p,20))[:,None]),rgb(0xFFFFFF),sm(.48,.70,strands(p,20))[:,None]),shine=.1,rise=lambda p:.040*strands(p,20),edge=.5),
        hair=hair(0x5C86B4,0xB4D0EA,0xF6FBFF),brow=hair(0x7EA2C8,0xD2E3F2,0xFFFFFF,26.,.35));m['ice'].lit=.50;m['pale'].lit=.72;m['ice'].haze=.8;m['pale'].haze=.8;return m
def fluff(p,c,d,R,r,L,n,seed,rows=2):
    """меховое кольцо: вокруг оси d, клочья в rows рядов, концы врозь"""
    g=np.random.default_rng(seed);d=N_(d);x=N_(np.cross(d,[.3,.2,1.]));y=np.cross(d,x);c=np.array(c,float);R=np.array(R,float)*np.ones(2);o=[]
    for k in range(rows):
        for i in range(n):
            a=2*np.pi*(i+.5*k)/n+g.uniform(-.08,.08);e=x*np.cos(a)*R[0]+y*np.sin(a)*R[1];u=N_(e);q=c+e+d*(k-.5*(rows-1))*r*.9;l=L*g.uniform(.8,1.2);t=N_(u*1.0+d*(.55 if k else -.45)+np.array([0,-.35,0]));s=N_(np.cross(u,d))*g.uniform(-.25,.25)
            o.append(horn(p,[tuple(q-u*r*.4),tuple(q+u*r*.35),tuple(q+u*r*.6+(t+s)*l*.5),tuple(q+u*r*.5+(t+s)*l)],[r,r*.95,r*.60,.003],6))
    return low(*o)
def tube_at(P,Q,r0,r1,p,cap=.01):
    """муфта вокруг отрезка: расстояние до оси минус радиус, торцы ровные"""
    P=np.array(P,float);Q=np.array(Q,float);d=N_(Q-P);L=np.linalg.norm(Q-P);v=[p[i]-P[i] for i in range(3)];t=sum(v[i]*d[i] for i in range(3));R=np.sqrt(np.maximum(sum(v[i]**2 for i in range(3))-t*t,0));k=np.clip(t/L,0,1);return R,t,L,(r0+(r1-r0)*k)
def frost(H,p,h,grip):
    o=[];h=np.array(h,float);mats=lambda:frostmats({});X=lambda q:(abs(q[0]),q[1],q[2])
    # корона: обруч с камнями, лёд растёт из него сам
    y0=h[1]+.118;zc=h[2]-.004;R=[]
    for i in range(7): a=np.pi/2+(i-3)*.60;l=(.52,.44,.36,.26)[abs(i-3)];R.append(((np.cos(a)*.158,y0+.005,zc+np.sin(a)*.168),(np.cos(a)*.40,1,np.sin(a)*.28-.10),l,.050-.004*abs(i-3)))
    S_=[]
    for i in range(12): a=np.pi/2+(i-5.5)*.42;S_.append(((np.cos(a)*.166,y0,zc+np.sin(a)*.178),(np.cos(a)*(.75+.3*(i%2)),1,np.sin(a)*.6),(.15,.21)[i%2]*(1-.03*abs(i-5.5)),(.022,.028)[i%2]))
    def f(q):
        x,y,z=q;u=np.sqrt((x/.168)**2+((z-zc)/.182)**2);d=(u-1)*.172;wave=.010*np.sin(np.arctan2(z-zc,x)*6)
        band=plate(d-.022,0*d,9.,.0)if False else np.maximum(np.maximum(d-.020,-d-.012),abs(y-y0-.004)-.034);t1=np.sqrt((d-.016)**2+(y-y0-.038-wave*.5)**2)-.0125;t2=np.sqrt((d-.016)**2+(y-y0+.030)**2)-.0115
        g=[];
        for i in range(9): a=np.pi/2+(i-4)*.40;c=(np.cos(a)*.188,y0+.004,zc+np.sin(a)*.203);r=.024 if i==4 else (.0165 if i%2 else .0125);g.append((c,r))
        st=low(*[egg(q,c,(r,r*1.2,r)) for c,r in g]);bz=low(*[egg(q,c,(r*1.3,r*1.5,r*.72)) for c,r in g]);cr=low(*[np.maximum(egg(q,(c[0]*.985,c[1]-.012,zc+(c[2]-zc)*.985),(.034,.026,.034)),-.5) for c,_,_,_ in R])-rime(q,1.6)
        return [(band-.0*d,'dark'),(low(t1,t2,bz),'silver'),(st,'pale'),(spikes(q,R[::2]+S_[1::2]),'ice'),(spikes(q,R[1::2]+S_[::2]),'pale'),(np.maximum(cr,-(d+.03)),'rime')]
    m=mats();o.append(shoot(H,'Head',f,m,(-.46,y0-.06,zc-.44),(.46,y0+.60,zc+.44),4200,.0125,colour=.03,ao=1.))
    # волосы из-под обруча, брови вразлёт
    g=np.random.default_rng(3);L=[]
    for i,a in enumerate(np.linspace(-2.62,2.62,21)):
        a0=np.pi/2*0+a;sx,cz=np.sin(np.pi-a0),np.cos(np.pi-a0);l=.44+.10*np.cos(a0*.5)+g.uniform(-.03,.05);w=.036+.006*(i%2);b=np.array([sx*.160,h[1]+.105,zc+cz*.170]);wv=g.uniform(-.02,.02)
        if abs(a0)>1.75: l*=.80
        L.append(([tuple(b),tuple(b+[sx*.030+wv,-l*.35,cz*.026]),tuple(b+[sx*.052-wv,-l*.72,cz*.052]),tuple(b+[sx*.075+wv*.6,-l,cz*.075+.0])],[w*.8,w,w*.78,.004]))
    def f(q):
        cap=egg(q,(0,h[1]+.075,zc-.012),(.166,.150,.172));lk=low(*[horn(q,P,R_,8) for P,R_ in L]);face=egg(q,(0,h[1]-.05,h[2]+.16),(.138,.185,.165));z=q[2];qx=X(q)
        br=low(horn(qx,[(.008,h[1]+.045,h[2]+.200),(.050,h[1]+.066,h[2]+.200),(.100,h[1]+.092,h[2]+.168),(.165,h[1]+.150,h[2]+.120)],[.012,.024,.019,.002],10),horn(qx,[(.030,h[1]+.052,h[2]+.204),(.080,h[1]+.066,h[2]+.190),(.140,h[1]+.090,h[2]+.142)],[.010,.017,.002],8))
        return [(np.maximum(low(cap,lk),-face),'hair'),(br,'brow')]
    o.append(shoot(H,'Head',f,m,(-.30,h[1]-.54,zc-.32),(.30,h[1]+.23,h[2]+.26),4400,.0115,colour=.06,relief=('hair','brow')))
    # борода до груди: крупные пряди внахлёст, на концах наледь; усы
    B=[];I=[]
    for lay,(n,yy,zz,l,out,w) in enumerate(((7,-.115,.085,.44,.030,.040),(7,-.120,.125,.52,.070,.042),(6,-.122,.158,.60,.110,.042),(3,-.140,.176,.50,.140,.040))):
        for i in range(n):
            x=((i+.5)/n-.5)*2;a=x*(.100 if lay<3 else .055);b=h+[a,yy+.042*abs(x)**1.5,zz-.080*abs(x)**1.6];L_=l*(1-.36*abs(x)**1.4)*g.uniform(.92,1.08);wv=.020*(1 if i%2 else -1);P=[b,b+[a*.50+wv,-L_*.26,out*.80],b+[a*.62-wv,-L_*.55,out*1.12],b+[a*.40+wv*.8,-L_*.82,out*1.02],b+[a*.16,-L_,out*.92]]
            B.append(([tuple(q) for q in P],[w*.7,w*1.05,w*.92,w*.55,.004]))
            if lay in(1,2): I.append((tuple(P[4]+[0,.055,0]),(-a*.3,-1,.04),.150,.0155))
    def f(q):
        qx=X(q);mu=low(horn(qx,[(.006,h[1]-.052,h[2]+.205),(.055,h[1]-.064,h[2]+.212),(.108,h[1]-.112,h[2]+.190),(.138,h[1]-.200,h[2]+.180),(.128,h[1]-.280,h[2]+.200)],[.012,.021,.022,.016,.003],14),horn(qx,[(.020,h[1]-.062,h[2]+.204),(.070,h[1]-.092,h[2]+.210),(.092,h[1]-.170,h[2]+.205)],[.010,.016,.003],8))
        return [(low(*[horn(q,P,R_,9) for P,R_ in B]),'hair'),(spikes(q,I,5,.2),'pale'),(mu,'brow')]
    o.append(shoot(H,'Maw',f,m,(-.24,h[1]-.86,h[2]-.02),(.24,h[1]-.01,h[2]+.40),5400,.0115,colour=.06,relief=('hair','brow')))
    # грудь: кираса с килем, иней ветвями, ледяное сердце в оправе
    c=np.array(p('Chest'),float);cy=[1.68,1.80,1.95,2.08,2.18,2.27];ax=[.205,.212,.232,.252,.262,.250];az=[.172,.180,.196,.206,.206,.190];zz=.018;hc=c+[0,-.345,.196]
    def body(q,up=0.): y=q[1];a,b=np.interp(y,cy,ax)+up,np.interp(y,cy,az)+up;u=np.sqrt((q[0]/a)**2+((q[2]-zz)/b)**2);return ((u-1)*np.minimum(a,b)-.020*np.exp(-(q[0]/.045)**2)*(q[2]>0)*sm(1.75,2.0,y)).astype(F)
    def f(q):
        x,y,z=q;d=body(q,.022);arm=np.sqrt(((abs(x)-.335)/1.)**2+((y-2.30)/1.05)**2+((z-.06)*.30)**2)-.150;neck=np.sqrt(x*x*.55+(y-2.40)**2+((z-.05)*.4)**2)-.150;low_=1.90+.070*np.clip(1-abs(x)/.24,0,1)*0-.050*np.exp(-(x/.09)**2)*(z>0);edge=np.maximum(np.maximum(low_-y,-arm),-neck);sh=np.maximum(np.maximum(d,-d-.030),edge)
        rim=np.maximum(np.sqrt(np.maximum(d+.002,0)**2+edge**2)*0+np.hypot(d-.002,edge+.010)-.0125,-9);la=[]
        for i in range(3): yy=1.705+.070*i;dd=body(q,.030-.006*i);e=np.maximum(yy-.040-y+.016*np.exp(-(x/.10)**2)*(z>0),y-yy-.046);la.append((np.maximum(np.maximum(dd,-dd-.028),e),np.hypot(dd-.002,yy-.030-y+.016*np.exp(-(x/.10)**2)*(z>0))-.0085))
        qq=(x,y,z);bez=np.sqrt((np.hypot((x-hc[0])/1.,(y-hc[1])/1.25)-.074)**2+(z-hc[2]+.012)**2)-.0175;claw=low(*[horn((abs(x),y-hc[1],z-hc[2]),[(.066,s*.070,-.02),(.052,s*.060,.035),(.026,s*.030,.058)],[.017,.013,.002],6) for s in(-1,1)])
        he=crystal((x,(y-hc[1])/1.22+hc[1],z),tuple(hc+[0,0,-.04]),tuple(hc+[0,0,.078]),.070,6,.50,.52,-.1)
        return [(low(sh,*[a for a,_ in la]),'steel'),(low(rim,bez,claw,*[b for _,b in la]),'silver'),(he,'pale')]
    o.append(shoot(H,'Chest',f,m,(-.32,1.63,-.24),(.32,2.40,.36),4400,.0135,colour=.03,skip=(),ao=1.,bury=.02))
    # ворот: белый мех кольцом
    fc=c+[0,.115,-.015];f=lambda q:[(low(np.maximum(np.sqrt((np.sqrt((q[0]/1.22)**2+(q[2]-fc[2])**2)-.165)**2+((q[1]-fc[1]+.10*sm(.0,.30,q[2]-fc[2]))/1.0)**2)-.066,-9),fluff((q[0],q[1]+.10*sm(.0,.30,q[2]-fc[2]),q[2]),fc,(0,1,0),(.165,.195),.050,.110,20,4,3)),'fur')]
    o.append(shoot(H,'Chest',f,m,(-.42,fc[1]-.32,fc[2]-.36),(.42,fc[1]+.18,fc[2]+.36),2800,.0145,colour=.05,relief=('fur',)))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=(np.array(p(n+sd),float) for n in('UpperArm','LowerArm','Wrist'))
        # наплечник: три пластины внахлёст, кант, наледь сверху и друза
        C=[((.02,.120,-.01),(.10,1,-.10),.46,.058),((.085,.100,-.045),(.55,1,-.25),.40,.052),((.145,.060,.0),(1.0,.85,-.05),.32,.045),((.055,.105,.060),(.35,1,.55),.27,.040),((-.045,.115,-.055),(-.10,1,-.40),.28,.040),((.120,.075,.085),(.8,.8,.75),.20,.032),((.110,.070,-.110),(.7,.8,-.9),.22,.034),((-.030,.115,.055),(-.12,1,.35),.17,.027),((.185,.010,-.055),(1.2,.45,-.4),.19,.030)]
        def f(q,a=a,s=s):
            x,y,z=(q[0]-a[0])*s-.015,q[1]-a[1]+.005,q[2]-a[2];Q=(x,y,z);o_=[];r_=[]
            for i,(rx,ry,yo,cut_) in enumerate(((.195,.150,0,-.010),(.215,.165,-.045,-.075),(.225,.170,-.095,-.140))):
                d=egg((x-.012*i,y-yo,z),(0,0,0),(rx,ry,.205+.008*i));e=(cut_-y)*.9+.10*np.maximum(-x-.02,0)+.10*(x>9);sh=np.maximum(np.maximum(d,-d-.022),e);o_.append(sh);r_.append(np.hypot(d+.004,e+.008)-.0115)
            sn=np.maximum(egg((x,y,z),(.015,.070,0),(.150,.105,.165))-.012-rime(Q,1.7),-(y-.052-.030*fbm(x*13,z*13,y*3,2)));dr=low(*[thorn(Q,(np.cos(t)*.205+.024,-.135,np.sin(t)*.200),(np.cos(t)*.215+.024,-.135-l,np.sin(t)*.210),.015) for t,l in((-1.1,.10),(-.6,.075),(-.15,.13),(.35,.09),(.85,.12),(1.35,.08))])
            return [(low(o_[0],o_[2]),'steel'),(o_[1],'dark'),(low(*r_),'silver'),(sn,'rime'),(spikes(Q,C[::2]),'ice'),(low(spikes(Q,C[1::2]),dr),'pale')]
        o.append(shoot(H,'Shoulder'+sd,f,m,a+[-.24 if s>0 else -.46,-.34,-.32],a+[.46 if s>0 else .24,.60,.32],3400,.0135,colour=.03,ao=1.))
        # наруч с гребнем льда и мехом на обоих концах
        A_,Bw=e+[s*.055,0,0],w-[s*.030,0,0];U=N_(Bw-A_)
        G=[(tuple(A_+(Bw-A_)*t+np.array([0,.090,-.030])),(s*-.50,1,-.35),l,r) for t,l,r in((.22,.22,.036),(.42,.27,.040),(.62,.20,.034),(.80,.14,.027))]
        def f(q,A_=A_,Bw=Bw,G=G):
            R,t,Ln,r=tube_at(A_,Bw,.112,.098,q);k=t/Ln;d=R-r-.010*np.exp(-((k-.5)/.30)**2);sh=np.maximum(np.maximum(d,-d-.026),np.maximum(-t+.02,t-Ln+.02));y=q[1]-A_[1]-(Bw[1]-A_[1])*k;z=q[2]-A_[2]-(Bw[2]-A_[2])*k;ri=low(*[np.hypot(d-.002,t-Ln*u)-.0115 for u in(.10,.36,.64,.90)]);sp=np.maximum(np.maximum(d-.012,-d-.01),np.maximum(abs(z*.8+y*.0)-.030,np.maximum(-y,abs(k-.5)*Ln-.42*Ln)))
            return [(sh,'dark'),(sp,'steel'),(ri,'silver'),(spikes(q,G),'ice')]
        o.append(shoot(H,'LowerArm'+sd,f,m,np.minimum(A_,Bw)-[.05,.16,.17],np.maximum(A_,Bw)+[.05,.36,.16],1500,.0125,colour=.03,ao=1.))
        for P,d,nm,sd_ in((A_,U*-1,'LowerArm',5),(Bw,U,'LowerArm',6)): o.append(shoot(H,nm+sd,lambda q,P=P,d=d,z_=sd_:[(low(np.hypot(tube_at(P-d*.5,P+d*.5,0,0,q)[0]-.108,tube_at(P-d*.5,P+d*.5,0,0,q)[1]-.5)-.034,fluff(q,P,d,.106,.021,.100,18,z_,2)),'fur')],m,P-.235,P+.235,900,.0135,colour=.05,relief=('fur',)))
    # секира: ледяной полумесяц в стальной оправе, шип позади, древко в обмотке
    g0,z,x,bn=grip;A=np.stack([x,z,np.cross(x,z)],1)
    big=Shape(np.array(smooth([(.10,.10),(.26,.20),(.42,.38),(.56,.50),(.66,.30),(.70,.0),(.66,-.30),(.55,-.52),(.40,-.36),(.25,-.20),(.10,-.12)],8)),420,1.0);bk=Shape(np.array(smooth([(-.08,.09),(-.20,.13),(-.34,.24),(-.48,.20),(-.42,.02),(-.47,-.17),(-.33,-.22),(-.20,-.12),(-.08,-.09)],8)),420,1.0)
    m2=mats();m2['core']=Mat(lambda q:mix(mix(rgb(0x1464B4),rgb(0x5CC6F6),sm(.16,.44,abs(q[0])+.16*(fbm(q[0]*7,(q[1]-.86)*7,q[2]*7+3,3)-.5))[:,None]),rgb(0xF2FDFF),sm(.40,.66,abs(q[0])+.42*np.maximum(-q[0],0)+.10*(fbm(q[0]*13,q[1]*13,q[2]*7+3,3)-.5))[:,None]),shine=1.,edge=1.2);m2['core'].lit=.50;m2['wrap']=Mat(cloudy(0x3A5C8C,0x1C3058,8),shine=.2);yh=.86
    def f(q):
        x_,y,z=q;az_=abs(z);Y=y-yh;jag_=.018*(noise(x_*22,Y*22,3+0*z)-.5)+.010*(noise(x_*48,Y*48,1+0*z)-.5)
        d1=big(x_,Y)+jag_*sm(.35,.6,x_);d2=bk(x_,Y)+jag_*sm(-.25,-.4,x_);fac=.006*np.sin(np.arctan2(Y,x_+.05)*13)+.010*(noise(x_*9,Y*9,5+0*z)-.5);bl=low(blade(d1,z,.052+fac,.42),blade(d2,z,.040+fac,.40))
        pl=low(np.maximum(plate(Shape_A(x_,Y),z,.062,.010),-9));R=np.hypot(x_,z);sh=np.maximum(R-.034-.003*np.sin(y*3),np.maximum(-.62-y,y-1.02));wr=np.maximum(R-.041-.004*np.sin((y*40+np.arctan2(z,x_))*1.),abs(y-.02)-.20);co=low(*[np.maximum(R-r,abs(y-c)-hh)-.004 for c,r,hh in((yh+.19,.050,.022),(yh-.19,.050,.022),(.245,.044,.012),(-.205,.044,.012),(-.58,.048,.030),(.50,.042,.010))])
        gm=low(egg((x_,Y,az_),(0,0,.050),(.052,.062,.034)));bz=np.sqrt((np.hypot(x_,Y/1.2)-.054)**2+(az_-.058)**2)-.010
        L=[((0,yh+.17,0),(0,1,0),.44,.056),((.05,yh+.15,0),(.45,1,.1),.22,.032),((-.05,yh+.15,0),(-.5,1,-.1),.24,.034),((0,-.58,0),(0,-1,0),.20,.036)]
        rm=np.maximum(np.minimum(np.abs(np.where(x_>0,Shape_A(x_,Y),9)),9)-.012,az_-.066)
        return [(bl,'core'),(pl,'steel'),(low(co,bz,rm),'silver'),(sh,'dark'),(wr,'wrap'),(gm,'pale'),(spikes(q,L),'pale')]
    Shape_A=Shape(np.array(smooth([(.0,.19),(.09,.145),(.16,.165),(.25,.27),(.215,.11),(.25,.0),(.215,-.12),(.245,-.29),(.15,-.175),(.08,-.145),(-.04,-.17),(-.12,-.10),(-.21,-.115),(-.165,.0),(-.215,.125),(-.12,.10)],8)),420,1.0)
    JOBS.append(((H,bn,f,m2,(A,np.array(g0,float)),(-.56,-.82,-.10),(.76,1.36,.10),4200,.0125,.05),dict(bury=.02,even=.90,tone=.22,up=(0,1,0))));return pour(o+[len(JOBS)-1])
