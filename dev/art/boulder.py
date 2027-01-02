"""Голем каменоломни, второй заход: тело сложено из тёсаных глыб с ровными гранями и широкими фасками, крупная каменная голова сидит в плечах, мох лежит коврами и висит бородой,
в груди один большой янтарь. От каменоломни остались цепь на правой руке и кирка в спине. Оси героя, метры; отливка и материалы те же, что в colossi.py."""
import numpy as np
from kiln import *
from sculpt import V
from colossi import E,F,low,smax,lavamat,mossmat,glowgem,near,patch,strands_,lift,shoot,pour,tree,crystals,Veins,HOT
LIGHT_,MID_,DARK_=0xC8B898,0x988468,0x594A3C          # серо-бежевый известняк, как на портрете (версия 398)
ICES=[]          # кристаллы янтаря: (основание, остриё, толщина)
class Hewn:
    """тёсаная глыба: шесть граней чуть вразнобой, двенадцать фасок и восемь сколотых углов. bev — ширина фаски в долях меньшей стороны"""
    def __init__(s,c,h,seed,rot=None,bev=.26,tilt=5.,k=.010,rough=1.,oct_=0.,tone=None,chips=0):
        g=np.random.default_rng(seed*17+3);s.c=np.array(c,F);s.h=np.array(h,F);s.R=(rot.as_matrix() if rot is not None else np.eye(3)).astype(F);s.k=k;s.m=float(min(h));s.f=g.uniform(-9,9,3).astype(F);s.a=rough;s.tone=float(g.uniform(-1,1)) if tone is None else tone;s.U=[]
        def add(n,o): n=np.array(n,float);n/=np.linalg.norm(n);s.U.append((n.astype(F),F(o(n))))
        sup=lambda n:float(np.abs(n)@s.h)
        for i in range(3):
            for q in(-1,1):
                n=np.zeros(3);n[i]=q;n+=g.normal(size=3)*np.tan(np.radians(tilt))*(np.arange(3)!=i)*.7;add(n,lambda n,i=i:s.h[i]*g.uniform(.93,1.))
        for i,j in((0,1),(0,2),(1,2)):
            for a in(-1,1):
                for b in(-1,1):
                    n=np.zeros(3);t=np.radians(45+g.uniform(-13,13));n[i]=a*np.cos(t);n[j]=b*np.sin(t);n[3-i-j]=g.normal()*.10;w=s.m*bev*g.choice([.55,.8,1.,1.5],p=[.3,.3,.25,.15]);w=max(w,oct_*min(s.h[0],s.h[2])*g.uniform(.7,1.3)) if (i,j)==(0,2) else w;add(n,lambda n,w=w:sup(n)-w*.72)
        for a in(-1,1):
            for b in(-1,1):
                for d in(-1,1): w=s.m*bev*g.choice([1.2,1.7,2.6],p=[.4,.4,.2]);add(V(a,b,d)+g.normal(size=3)*.22,lambda n,w=w:sup(n)-w)
        for _ in range(chips):          # сколы: мелкие косые срезы по рёбрам, у каждой глыбы свои
            n=np.zeros(3);i,j=g.permutation(3)[:2];n[i]=g.choice([-1,1]);n[j]=g.choice([-1,1])*g.uniform(.35,1.1);n[3-i-j]=g.uniform(-.75,.75);add(n,lambda n:sup(n)-s.m*bev*g.uniform(.95,1.55)*np.abs(n).sum()*.62)
    def loc(s,p): q=[p[i]-s.c[i] for i in range(3)];return [q[0]*s.R[0,j]+q[1]*s.R[1,j]+q[2]*s.R[2,j] for j in range(3)]
    def __call__(s,p):
        q=s.loc(p);d=np.full(q[0].shape,-9.,F)
        for u,o in s.U: d=smax(d,q[0]*u[0]+q[1]*u[1]+q[2]*u[2]-o,s.k)
        X,Y,Z=(q[i]+s.f[i] for i in range(3));n=fbm(X*4.2,Y*4.2,Z*4.2,2)-.5;dent=sm(.66,.80,fbm(X*9+3,Y*9,Z*9,2))
        return d-s.a*(.016*n-.010*dent)
def hewn(L): return [Hewn(*a[:4],**{**dict(chips=7,rough=.45,k=.005),**(a[4] if len(a)>4 else {})}) for a in L]
def hewmat(R,veins=None,seed=1,base=(LIGHT_,MID_,DARK_),warm=.60):
    """камень: каждая глыба своего тона, сверху светлее, книзу темнее, слои породы еле видны; у раскрытой щели раскалён"""
    a,b,c=(rgb(x) for x in base);cool=rgb(0xA79C92);red=rgb(0xB49272)
    def col(p):
        D=np.stack([r(p) for r in R]);i=D.argmin(0);t=np.array([r.tone for r in R],F)[i];y=np.zeros(p[0].shape,F)
        for k,r in enumerate(R):
            w=i==k
            if w.any(): q=r.loc([v[w] for v in p]);y[w]=(q[0]*r.R[1,0]+q[1]*r.R[1,1]+q[2]*r.R[1,2])/max(.06,float(np.abs(r.R[1])@r.h))
        x,yy,z=p;s=np.sin((yy+.18*x-.12*z)*30+2.4*fbm(x*3+seed,yy*3,z*3,2));g=np.clip(.5+.34*y+.10*s+.30*(fbm(x*6+seed,yy*6,z*6,2)-.5),0,1);q=mix(c,b,sm(.0,.46,g)[:,None]);q=mix(q,a,(.85*sm(.48,1.,g))[:,None])
        q=mix(q,cool*(q.mean(1)/.60)[:,None],(.42*sm(.1,.9,t))[:,None]);q=mix(q,red*(q.mean(1)/.56)[:,None],(.34*sm(-.2,-.9,t))[:,None]);return np.clip(q*(1+.09*np.sin(t*9))[:,None],0,1)
    m=Mat(col,shine=.2,edge=1.25)
    if veins:
        def glow(p):
            e,h=veins(p);k=np.exp(-np.maximum(e-veins.w*h,0)/.022)*sm(.12,.7,h);return np.clip(k,0,1)[:,None]*np.array([.95,.34,.04],F)*warm
        m.glow=glow;m.warm=True
    return m
def rug(R,p,seed,cover=0.,thick=.045,drop=(.02,.17),low_=False):
    """ковёр мха: ровной подушкой облегает верх глыб, перевешивается через край и кончается круглыми языками; low_ — растёт снизу, бородой"""
    r0=R[0];raw=low(*[r(p) for r in R]);q=r0.loc(p);x,y,z=q;t=np.arctan2(z,x);w=np.stack([np.cos(t),np.sin(t)]);n=noise(w[0]*2.6+seed,w[1]*2.6+seed*.7,seed+0*t)*.62+noise(w[0]*6+seed,w[1]*6,seed+3+0*t)*.38;tongue=sm(.30,.72,n)
    edge=drop[0]+(drop[1]-drop[0])*tongue;X,Y,Z=p;puff_=.020*(fbm(X*8+seed,Y*8,Z*8,2)-.5)+.008*(noise(X*34,Y*26,Z*34)-.5);bare=.12*sm(cover,cover+.10,fbm(X*3.4+seed,Z*3.4,Y*3.4,2)) if cover else 0.
    side=(r0.h[1]-edge-y) if not low_ else (y+r0.h[1]-edge);return smax(raw-thick-puff_+bare,side+puff_,.035)
def lock(p,L):
    """пряди мха: полные у корня, к концу сходят на нет; L = [(точка, длина, толщина, снос)]"""
    o=[]
    for i,((x,y,z),l,r,(dx,dz)) in enumerate(L): b=.018*(-1)**i;o.append(horn(p,[(x,y+.05,z),(x+dx*.3+b,y-l*.35,z+dz*.4),(x+dx*.7-b*.5,y-l*.72,z+dz*.8),(x+dx,y-l,z+dz)],[r*.9,r,r*.66,.002],12))
    return low(*o)-.006*(noise(p[0]*50,p[1]*16,p[2]*50)-.5)
def caps(p,L):
    """грибы: L = [(точка, рост, шляпка)] -> ножки и шляпки"""
    a=[rod(p,(x,y-.03,z),(x,y+h_,z),r*.34,r*.26) for (x,y,z),h_,r in L];b=[np.maximum(egg(p,(x,y+h_,z),(r,r*.80,r)),(y+h_-r*.12)-p[1]) for (x,y,z),h_,r in L];return low(*a),low(*b)
def turf():
    def col(p): n=fbm(p[0]*13,p[1]*9,p[2]*13,3);f=fbm(p[0]*52,p[1]*20,p[2]*52,2);return mix(mix(rgb(0x35491A),rgb(0x66822C),sm(.30,.55,n)[:,None]),rgb(0x9DAE4C),sm(.52,.78,n*.55+f*.45)[:,None])
    return Mat(col,shine=.05,edge=.55)
def mats(R,v,seed,**k): return dict(rock=hewmat(R,v,seed,**k),lava=lavamat(),moss=turf(),amber=glowgem(0xC84A06,0xFF9414,0xFFD45E,.64),honey=glowgem(0xE0700C,0xFFB02C,0xFFEC98,.66),heart=glowgem(0xD65804,0xFFA818,0xFFE27A,.68),stem=Mat(rgb(0xF0DFC0),shine=.1,edge=.2),hat=Mat(lambda p:mix(rgb(0xC8431E),rgb(0xF6E3BE),sm(.70,.76,noise(p[0]*46,p[1]*46,p[2]*46))[:,None]),shine=.2,edge=.3))
def lump(R,veins=None,depth=.034,moss=None,extra=None,cutters=(),seed=1):
    """кусок: глыбы R, щели до лавы, мох moss=(сколько, толщина, какие глыбы)"""
    def f(p):
        d=low(*[r(p) for r in R]);raw=d
        for c in cutters: d=np.maximum(d,-c(p))
        o=[]
        if veins is not None:
            e,h=veins(p);w=.016+(veins.w-.012)*sm(.5,.95,h);on=h>.5;gap=np.where(on,w-e,-.05);o.append((np.maximum(raw+depth,np.where(on,e-w-.012,.05)),'lava'));d=smax(d,gap*.9,.006)
        o.append((d,'rock'))
        if moss: th,who,dr,cv=moss;o.append((low(*[rug([R[i]],p,seed+i,cv,th,dr) for i in who]),'moss'))
        return (o+extra(p)) if extra else o
    return f
def chain(H,bone,c,rad,ax,turns,size,seed=1,hang=()):
    """цепь: звенья через одно развёрнуты. c — середина, rad — полуоси в поперечнике, ax — вдоль чего намотана"""
    from sculpt import M,wrow
    P=[];n=int(round(2*np.pi*np.mean(rad)*turns/(size*1.42)));o=[];i0=[i for i in range(3) if i!=ax]
    for i in range(n):
        t=2*np.pi*turns*i/n;q=np.zeros(3);q[i0[0]]=rad[0]*np.cos(t);q[i0[1]]=rad[1]*np.sin(t);q[ax]=(i/n-.5)*size*2.3*turns;P.append(c+q)
    P=[np.array(P)]+[np.array([V(*a)+(V(*b)-V(*a))*u for u in np.linspace(0,1,max(2,int(np.linalg.norm(V(*b)-V(*a))/(size*1.42))))]) for a,b in hang];v=[];f=[];cc=[];nn=[];K_=0;iron=rgb(0x8A8078);rust=rgb(0x9A5A34);g=np.random.default_rng(seed);L=np.array([-.35,.80,.50]);L/=np.linalg.norm(L)
    for path in P:
        T=np.gradient(path,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
        for i,(p,t) in enumerate(zip(path,T)):
            out=p-c;out[ax]=0;out=out-t*(out@t);out/=max(1e-6,np.linalg.norm(out));b=np.cross(t,out);w=out if i%2 else b;up=b if i%2 else out;m1,m2=12,6;a=np.arange(m1)/m1*2*np.pi;B=np.arange(m2)/m2*2*np.pi;tone=mix(iron,rust,g.uniform(.0,.75))*g.uniform(.8,1.1);ring=[];nr=[]
            for u in a:
                d=t*np.cos(u)*size*1.0+w*np.sin(u)*size*.62;e=t*np.cos(u)*.62+w*np.sin(u);e/=np.linalg.norm(e)
                for q in B: n_=e*np.cos(q)+up*np.sin(q);ring.append(p+d+n_*size*.21);nr.append(n_)
            for j in range(m1):
                for k in range(m2):
                    A=[j*m2+k,((j+1)%m1)*m2+k,((j+1)%m1)*m2+(k+1)%m2,j*m2+(k+1)%m2]
                    for tr in((A[0],A[1],A[2]),(A[0],A[2],A[3])):
                        X=[ring[x] for x in tr];N=[nr[x] for x in tr];tr=list(tr)
                        if np.cross(X[1]-X[0],X[2]-X[0])@sum(N)<0: tr=tr[::-1]
                        f.append([K_+x for x in tr]);nn.append([nr[x] for x in tr]);cc.append([np.clip(tone*(.62+.5*max(0,nr[x]@L)+.18*max(0,nr[x]@out)),0,1) for x in tr])
            v+=ring;K_+=len(ring)
    c3=np.array(cc);m=M(np.array(v),np.array(f),c3.mean(1),wrow(H,len(v),bone),np.full((len(f),3),250/255.*0),20,np.array(nn),c3);m.calm=0.;m.cast=True;return m
def pick(H,bone,at,rot,k=1.):
    """кирка, что застряла в спине: рукоять торчит наружу, клюв в камне"""
    R=rot.as_matrix().astype(F);at=np.array(at,F)
    def f(p):
        q=[p[i]-at[i] for i in range(3)];q=[(q[0]*R[0,j]+q[1]*R[1,j]+q[2]*R[2,j])/k for j in range(3)];x,y,z=q
        h=np.maximum(np.sqrt((x/1.)**2+(z/.8)**2)-(.021+.006*sm(.45,.62,y)+.0015*np.sin(y*60)),abs(y-.30)-.36)
        hd=low(*[horn((abs(x)*1.,y,z),[(0,-.02,0),(.12,-.030,0),(.23,-.085,0),(.30,-.165,0)],[.030,.026,.019,.003],12)]);eye=box(q,(0,-.015,0),(.040,.040,.034),.008)
        return [(h*k,'wood'),(low(hd,eye)*k,'iron')]
    wood=Mat(lambda p:mix(rgb(0x7A4E2A),rgb(0xB88450),sm(.35,.7,fbm(p[0]*30,p[1]*6,p[2]*30,2))[:,None]),shine=.1,edge=.5);iron=Mat(rgb(0x868A90),metal=True,shine=.5,edge=.9);lo=at-.45*k;hi=at+.75*k
    return shoot(H,bone,f,dict(wood=wood,iron=iron),lo,hi,900,.0105,ao=.8)
def golem(H,p,h):
    """H — скелет, p(кость) — её место, h — середина головы"""
    c=p('Chest');o=[]
    # ---------- грудь: две тяжёлые плиты, рёбра, горб; между плитами дупло с янтарём
    hc=c+V(0,-.105,.310);R=hewn([(c+V(0,.05,-.10),(.47,.33,.30),1,E(5,0,0)),(c+V(-.315,.085,.155),(.265,.250,.225),2,E(-8,-17,7)),(c+V(.315,.080,.155),(.265,.255,.225),31,E(-8,17,-6)),
        (c+V(-.205,-.245,.150),(.190,.125,.180),5,E(4,-12,9)),(c+V(.205,-.250,.150),(.190,.120,.180),25,E(4,14,-10)),(c+V(0,-.330,.135),(.120,.095,.175),4,E(6,3,3)),(c+V(-.20,.300,-.20),(.27,.20,.24),6,E(-16,9,10),dict(oct_=.5)),(c+V(.21,.290,-.19),(.26,.20,.24),26,E(-12,-14,-12),dict(oct_=.5)),(c+V(0,.215,.200),(.175,.085,.130),7,E(16,0,2))])
    heat=near(hc,.20,.50);v=Veins(c+V(-.60,-.46,-.42),c+V(.60,.50,.48),11,8,lambda q:heat(q)*1.15,.026)
    pit=lambda q:egg(q,tuple(hc+V(0,.01,.05)),(.150,.225,.200))-.016*(noise(q[0]*16,q[1]*16,q[2]*16)-.5)
    big=[(hc+V(0,-.225,.010),hc+V(0,.235,.060),.112)];mid=[(hc+V(-.095,-.150,-.06),hc+V(-.135,.075,.075),.050),(hc+V(.100,-.165,-.06),hc+V(.140,.030,.070),.046)];sml=[(hc+V(.075,.045,-.08),hc+V(.125,.195,.050),.036),(hc+V(-.070,.070,-.08),hc+V(-.115,.205,.040),.033)]
    back=[(c+V(x,.36,z),c+V(x,.36,z)+V(x*.8,1,-.70+z*.3)/np.linalg.norm(V(x*.8,1,-.70+z*.3))*l,r) for x,z,l,r in((-.30,-.20,.52,.095),(-.12,-.30,.74,.118),(-.40,-.08,.34,.066),(-.20,-.40,.44,.070),(.03,-.36,.40,.066),(-.22,-.10,.32,.052))]
    ICES[:]=[(tuple(a),tuple(b),r) for a,b,r in big+mid+sml+back]
    ex=lambda q:[(egg(q,tuple(hc+V(0,.01,-.10)),(.150,.225,.060)),'lava'),(crystals(q,big),'heart'),(crystals(q,sml),'honey'),(crystals(q,mid),'amber'),(crystals(q,back[1::2]),'amber'),(crystals(q,back[::2]),'honey')]
    o.append(shoot(H,'Chest',lump(R,v,.040,(.045,(6,7),(.03,.20),.56),ex,(pit,),3),mats(R,v,1),c+V(-.68,-.50,-.80),c+V(.68,1.12,.62),8600,.0175))
    # ---------- пояс: три плиты стопкой, в швах жар
    t=p('Abdomen');R=hewn([(t+V(0,-.02,.03),(.310,.135,.250),9,E(0,7,2)),(t+V(-.01,.205,.03),(.270,.105,.225),10,E(2,-9,-3)),(t+V(.01,.400,.04),(.315,.110,.235),11,E(-3,6,3))]);core=lambda q:[(egg(q,tuple(t+V(0,.20,.03)),(.225,.34,.185)),'lava')]
    o.append(shoot(H,'Torso',lump(R[1:],None,extra=core),mats(R,None,4),t+V(-.38,.085,-.30),t+V(.38,.58,.36),1500,.0165));o.append(shoot(H,'Abdomen',lump(R[:1],None),mats(R,None,5),t+V(-.38,-.24,-.30),t+V(.38,.18,.36),700,.0165))
    # ---------- таз: глыба, плиты на бёдрах и передник из камня
    b=p('Body');R=hewn([(b+V(0,.03,.02),(.365,.165,.270),12,E(4,0,0)),(b+V(-.355,.00,.03),(.120,.205,.225),13,E(0,-10,-14)),(b+V(.355,.00,.03),(.120,.200,.225),14,E(0,10,15)),(b+V(0,-.105,.270),(.150,.200,.070),15,E(-9,0,2)),(b+V(0,.115,.265),(.215,.070,.070),16,E(-4,0,-2)),(b+V(0,-.10,-.250),(.170,.190,.070),17,E(9,0,-3))])
    o.append(shoot(H,'Body',lump(R,None),mats(R,None,6),b+V(-.54,-.36,-.40),b+V(.54,.26,.42),2600,.0165))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd);k=0 if s>0 else 50
        # плечо: валун, сверху плита козырьком, снизу щиток; мох лежит на плите
        R=hewn([(a+V(s*.090,.085,-.01),(.330,.275,.330),20+k,E(0,0,-s*9)),(a+V(s*.105,.330,-.02),(.310,.085,.300),21+k,E(5,s*8,-s*17),dict(oct_=.62,tilt=7.)),(a+V(s*.300,-.030,.045),(.110,.235,.255),22+k,E(0,s*5,s*13)),(a+V(s*.10,-.060,.285),(.200,.165,.085),23+k,E(-7,s*9,-s*5))])
        st=[(a+V(s*(.105+.315*np.cos(z)),.315-.09*np.cos(z),.300*np.sin(z)-.02),l_,r_,(s*.03*np.cos(z),.03*np.sin(z))) for z,l_,r_ in((1.75,.19,.040),(1.32,.12,.036),(.62,.22,.042),(-.45,.18,.040),(-1.35,.20,.042),(-2.0,.13,.036),(2.2,.13,.034))]
        mu=None if s>0 else [(a+V(-.04,.44,.11),.110,.082),(a+V(.08,.42,.16),.070,.056),(a+V(-.17,.46,.17),.060,.050),(a+V(-.27,.49,-.13),.090,.066)]
        v=Veins(a+V(-.45,-.35,-.45),a+V(.45,.45,.45),5,11+k,lambda q:1.05*patch(2.2,3.+k,.50,.60)(q)*sm(.30,.18,q[1]-a[1]),.024)
        o.append(shoot(H,'Shoulder'+sd,lump(R,v,.034,(.050,(1,),(.05,.185),.64 if s>0 else .455),lambda q,st=st,mu=mu:[(lock(q,st),'moss')]+([(caps(q,mu)[0],'stem'),(caps(q,mu)[1],'hat')] if mu else []),(),7+k),mats(R,v,7+k),a+V(-.50,-.36,-.46),a+V(.56,.56,.52),4300,.0165))
        m_=(a+e)/2+V(s*.13,0,0);R=hewn([(m_,(.170,.155,.170),24+k,E(s*8,0,0))]);o.append(shoot(H,'UpperArm'+sd,lambda q,R=R:[(R[0](q),'rock'),(ball(q,tuple(e),.120),'lava')],mats(R,None,8+k),m_+V(-.26,-.22,-.24),m_+V(.30,.22,.24),620,.0165))
        # предплечье: раструб к кулаку, сверху накладная плита, у локтя шип
        m_=(e+w)/2+V(s*.055,0,0);R=hewn([(m_+V(-s*.075,0,0),(.200,.195,.205),25+k,E(s*4,0,s*3)),(m_+V(s*.110,-.005,.005),(.185,.235,.250),26+k,E(-s*5,0,-s*2)),(m_+V(s*.030,.205,.0),(.265,.075,.190),27+k,E(4,0,-s*5)),(m_+V(-s*.170,.060,-.165),(.150,.130,.110),28+k,E(0,s*24,s*14))])
        v=Veins(m_-.38,m_+.38,5,12+k,lambda q:1.1*patch(2.6,7.+k,.46,.56)(q),.024);o.append(shoot(H,'LowerArm'+sd,lump(R,v,.034,(.034,(2,),(.0,.10),.44),None,(),9+k),mats(R,v,10+k),m_+V(-.38,-.32,-.36),m_+V(.36,.38,.34),2600,.0165))
        # кулак: ладонь, четыре крупных пальца, большой палец
        g=w+V(s*.215,-.01,.0);R=hewn([(g+V(-s*.02,0,0),(.195,.205,.240),29+k)]+[(g+V(s*.165,-.045+.014*(i%2),-.192+.128*i),(.118,.145,.057),30+i+k,E(0,(i-1.5)*3,-s*(6+4*(i%3))),dict(bev=.40)) for i in range(4)]+[(g+V(s*.045,-.085,.265),(.150,.085,.075),36+k,E(0,s*24,-s*8),dict(bev=.34))]+[(g+V(s*.02,.185,0),(.150,.055,.200),37+k,E(0,0,-s*8))])
        o.append(shoot(H,'Wrist'+sd,lump(R,None),mats(R,None,11+k),g+V(-.32,-.32,-.38),g+V(.36,.32,.42),2700,.0165))
        # ноги: бедро столбом, голень сапогом, на колене щиток
        R=hewn([((u+l)/2+V(s*.01,.03,0),(.205,.245,.215),40+k,E(0,s*5,0))]);o.append(shoot(H,'UpperLeg'+sd,lump(R,None),mats(R,None,12+k),l+V(-.28,-.06,-.30),u+V(.28,.20,.30),520,.0165))
        q_=(l+f)/2;R=hewn([(q_+V(s*.01,-.035,0),(.240,.225,.235),41+k,E(0,-s*6,0)),(l+V(s*.005,.020,.150),(.165,.155,.095),42+k,E(-9,0,s*4)),(q_+V(s*.215,.03,-.01),(.070,.170,.170),43+k,E(0,0,-s*7))]);v=Veins(q_-.36,q_+.36,5,16+k,lambda q:1.1*patch(2.6,2.+k,.48,.58)(q),.024)
        o.append(shoot(H,'LowerLeg'+sd,lump(R,v,.034,None,lambda q,l=l:[(ball(q,tuple(l+V(0,.02,-.01)),.150),'lava')]),mats(R,v,13+k),q_+V(-.32,-.32,-.32),q_+V(.36,.50,.36),2200,.0165))
        R=hewn([(f+V(0,.080,.02),(.240,.105,.245),44+k)]+[(f+V((-.155+.155*i),.052,.285-.02*abs(i-1)),(.084,.078,.105),45+i+k,E(0,(i-1)*7,0),dict(bev=.34)) for i in range(3)]);o.append(shoot(H,'Foot'+sd,lump(R,None),mats(R,None,14+k),f+V(-.34,-.06,-.32),f+V(.34,.26,.46),1300,.0165))
    # ---------- голова: лоб козырьком, глаза горят в глубоких впадинах, нос клином, скулы плитами, челюсть ковшом
    K=1.30;h=h+V(0,-.005,.045);Q=lambda x,y,z:h+V(x,y,z)*K;S=lambda *a:tuple(x*K for x in a);bev=dict(bev=.30,rough=.7,k=.008,tone=-.15)
    skull=hewn([(Q(0,.050,-.045),S(.205,.165,.190),60,None,bev),(Q(0,.190,-.055),S(.170,.060,.155),61,E(-9,0,3),dict(bev=.30,rough=.7,k=.008,oct_=.55)),(Q(-.172,.020,.035),S(.062,.110,.125),62,E(0,-9,-7),bev),(Q(.172,.020,.035),S(.062,.110,.125),63,E(0,9,7),bev),
        (Q(-.106,.108,.150),S(.132,.054,.092),64,E(10,-15,-20),bev),(Q(.106,.108,.150),S(.132,.054,.092),65,E(10,15,20),bev),(Q(0,.012,.200),S(.046,.092,.056),66,E(-18,0,0),dict(bev=.42,rough=.5,k=.008)),
        (Q(-.135,-.050,.130),S(.080,.052,.075),67,E(0,-26,10),bev),(Q(.135,-.050,.130),S(.080,.052,.075),68,E(0,26,-10),bev),(Q(0,-.098,.160),S(.120,.034,.070),69,E(-4,0,0),bev)])
    X=lambda q:(abs(q[0]-h[0]),q[1],q[2]);ey=(.092*K,h[1]+.022*K,h[2]+.158*K);rad=(.060*K,.034*K,.040*K)
    m=mats(skull,None,20);m['eye']=lavamat();m['eye'].color=lambda q:np.tile(rgb(0xFFFFF0),(len(q[0]),1));m['eye'].lit=1.;m['pit']=Mat(rgb(0x2A1810),shine=.05,edge=0.)
    sock=lambda q:egg(X(q),(ey[0],ey[1]+.000*K,ey[2]+.045*K),(.076*K,.046*K,.078*K))
    def f(q):
        d=np.maximum(low(*[r(q) for r in skull[:4]+skull[7:]]),-sock(q));d=low(d,*[r(q) for r in skull[4:7]])
        hang=[(Q(sx*(.200-.012*i),.175,.02-.085*i),.17+.07*((i*7+(sx>0))%3),.042,(sx*.03,-.01)) for sx in(-1,1) for i in range(3)]+[(Q(xx,.170,-.205),.24+.07*(i%2),.046,(xx*.1,-.03)) for i,xx in enumerate((-.145,-.050,.045,.140))]
        u=X(q);ear=np.maximum(horn((u[0],u[1],h[2]+(u[2]-h[2]-.035*K+(u[0]-.20*K)*.30)/.42),[(.180*K,h[1]+.015*K,h[2]),(.255*K,h[1]+.060*K,h[2]),(.325*K,h[1]+.125*K,h[2]),(.372*K,h[1]+.190*K,h[2])],[.056*K,.070*K,.042*K,.004],12)*.55,-horn((u[0],u[1],h[2]+(u[2]-h[2]-.078*K+(u[0]-.20*K)*.30)/.42),[(.215*K,h[1]+.022*K,h[2]),(.262*K,h[1]+.066*K,h[2]),(.325*K,h[1]+.128*K,h[2])],[.034*K,.044*K,.008],10)*.55);d=low(d,ear)          # уши: каменные лопухи острием вверх
        return [(d,'rock'),(egg(X(q),ey,rad),'eye'),(low(smax(rug(skull[1:2],q,31,0.,.036,(.02,.15)),(q[2]-(h[2]-.015*K)-.09*noise(q[0]*12,q[1]*3,q[2]*0+3)),.03),lock(q,hang)),'moss')]
    o.append(shoot(H,'Head',f,m,h+V(-.50,-.24,-.42),h+V(.50,.46,.42),6700,.0135,colour=.04))
    jaw=hewn([(Q(0,-.200,.035),S(.190,.080,.165),70,E(3,0,0),bev),(Q(0,-.205,.180),S(.120,.080,.058),74,E(-4,0,0),bev),(Q(-.168,-.165,.075),S(.056,.090,.105),72,E(0,-8,6),bev),(Q(.168,-.165,.075),S(.056,.090,.105),73,E(0,8,-6),bev)]);teeth=hewn([(Q(x,-.128,.190-.10*abs(x)),S(.026,.034,.022),80+i,None,dict(bev=.5,rough=.3,k=.006)) for i,x in enumerate((-.075,-.025,.026,.076))])
    mj=mats(jaw,None,21);mj['tusk']=Mat(lambda p:mix(rgb(0x9C7A50),rgb(0xF2DDB4),(sm(h[1]-.19*K,h[1]-.02*K,p[1])*(.86+.14*np.sin(p[1]*190+9*p[0])))[:,None]),shine=.2,edge=.6)
    def f(q):
        tk=horn(X(q),[(.128*K,h[1]-.165*K,h[2]+.165*K),(.152*K,h[1]-.105*K,h[2]+.200*K),(.152*K,h[1]-.050*K,h[2]+.212*K),(.142*K,h[1]-.005*K,h[2]+.208*K)],[.042*K,.037*K,.024*K,.004],14)
        bd=[(Q(x,-.245-.02*(1-abs(x)*4),.170-.55*x*x*4),l_,r_,(x*.20,.02)) for x,l_,r_ in((-.200,.24,.044),(-.145,.19,.048),(-.080,.12,.044),(-.015,.09,.042),(.050,.12,.044),(.115,.18,.048),(.175,.21,.048),(.212,.17,.040))]
        return [(low(*[r(q) for r in jaw]),'rock'),(egg(q,tuple(Q(0,-.125,.075)),(.135*K,.022*K,.095*K)),'lava'),(low(tk,*[r(q) for r in teeth]),'tusk'),(low(lock(q,bd),rug([jaw[0]],q,5,0.,.034,(.02,.09),True)),'moss')]
    o.append(shoot(H,'Maw',f,mj,h+V(-.32,-.66,-.24),h+V(.32,.12,.36),3400,.0135,colour=.04))
    a=p('LowerArm.R')*.45+p('Wrist.R')*.55;o.append(chain(H,'LowerArm.R',a+V(-.03,0,0),(.275,.290),0,2,.062,3,hang=[(a+V(-.10,-.27,.10),a+V(-.13,-.27,.42))]))
    o.append(pick(H,'Chest',c+V(.33,.44,-.26),E(-38,20,-34),1.05))
    import os;np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts/golem.npz'),a=np.array([q[0] for q in ICES]),b=np.array([q[1] for q in ICES]),r=np.array([q[2] for q in ICES]),eye=np.array([ey[0],ey[1],ey[2],h[0]],float),rad=np.array(rad,float))
    return pour(o+tree(H,p('UpperArm.L')+V(.25,.385,-.12),'Shoulder.L',1.4))
