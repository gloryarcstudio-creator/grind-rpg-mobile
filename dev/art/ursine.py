"""Шатун вблизи: голова с оскалом, баки, уши, лапы с когтями, ошейник и кандалы с обрывками цепей, пень с грибами на холке.
Всё описано формулами и отлито (colossi.shoot и pour); шкура в lords.py обрастает прядями shag отсюда же."""
from colossi import *
from colossi import _one
from tyrants import mirror,ringon,g_
from fur import hue,unit
from kiln import _spline
V3=lambda *a:np.array(a,float)
DEEP,COAT,WARM_,RUST,TAN,CREAM,GREY=[rgb(h) for h in(0x22110B,0x4C281A,0x744126,0x9A6038,0xCC9A64,0xF2D8AC,0xC8A888)]
def ramp(L):
    """цвет по ступеням: L = [(доля, цвет)…]"""
    t0=[a for a,_ in L];C=np.array([c for _,c in L]);return lambda t:np.stack([np.interp(t,t0,C[:,i]) for i in range(3)],-1).astype(F)
PELT=ramp([(0,DEEP),(.35,COAT),(.70,WARM_),(1,RUST)])
def shag(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.75,even=0.):
    """клок шерсти: из одного корня три выпуклые пряди, середина длиннее; спинка пряди светлая, края в тени, кончик загнут к шкуре"""
    d=unit(d-n*(d@n));x=np.cross(n,d);j=np.sin(p@np.array([91.,57.,73.]));j2=np.sin(p@np.array([37.,83.,41.]));v=[];f=[];C=[];N=[]
    for s,l,w,U,Wd in((0,1.,.60,(0,.36,.68,.90),(.80,1.,.86,.42)),(1,.78+.12*j,.50,(0,.45,.82),(.8,1.,.55)),(-1,.78-.12*j,.50,(0,.45,.82),(.8,1.,.55))):
        a=p-n*L*sink-d*L*.12+x*W*.46*s;h=unit(d+x*(.26*s+.10*j2));b0=len(v);rows=len(U)
        def at(u): return a+h*L*l*u+n*L*(lift*(2.1*u-1.75*u*u)*(1-.22*abs(s)))+x*W*.30*j*np.sin(u*3.6+.4)
        for u,ww in zip(U,Wd):
            q=at(u);e=unit(at(u+.05)-at(u-.05));y=unit(np.cross(n,e));m=unit(np.cross(e,y));wd=W*w*ww;z=(k[0]*(1-u/.40)+k[1]*u/.40) if u<=.40 else k[1]+(k[2]-k[1])*(u-.40)/.60
            v+=[q+y*wd-m*wd*.42,q+m*wd*.26,q-y*wd-m*wd*.42];N+=[unit(m*.7+y*round_+n*.6),unit(m+n*.8),unit(m*.7-y*round_+n*.6)];C+=[hue(c,z*.66,t),hue(c,z*1.08,t),hue(c,z*.66,t)]
        v.append(at(1.));e=unit(at(1.)-at(.9));N.append(unit(n+e*.35));C.append(hue(c,k[2]*1.05,t))
        for i in range(rows-1):
            r=b0+3*i;f+=[[r,r+3,r+4],[r,r+4,r+1],[r+1,r+4,r+5],[r+1,r+5,r+2]]
        r=b0+3*(rows-1);T=len(v)-1;f+=[[r,T,r+1],[r+1,T,r+2]]
    q=f[0]
    if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@N[q[2]]<0: f=[a[::-1] for a in f]
    return v,f,[c]*len(f),[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
def claw_mat(z0,z1,ax=2): c=ramp([(0,rgb(0x241814)),(.30,rgb(0x5C4636)),(.62,rgb(0xCDB48A)),(1,rgb(0xFFF4DA))]);return c
BONE_=Mat(lambda p:mix(rgb(0xE8D3A2),rgb(0xFFF8E6),sm(.35,.7,fbm(p[0]*30,p[1]*12,p[2]*30,2))[:,None]),shine=.6,edge=.5)
IRON=Mat(cloudy(0x8C909E,0x5C5E6C,14),shine=.6,rise=hammered(1.4),edge=.7);RIVET=Mat(0xA8AAB6,metal=True);RUSTY=Mat(cloudy(0x7A6A62,0x4A3C3A,12),shine=.4,rise=hammered(1.6))
# ---------------------------------------------------------------- голова
def face(H):
    o=[];X=lambda p:(np.abs(p[0]),p[1],p[2]);g=np.random.default_rng(5)
    def base(q):
        x,y,z=q;d=egg(q,(0,1.690,1.450),(.300,.262,.290));sn=rod((x/1.10,1.60+(y-1.60)/.92,z),(0,1.605,1.60),(0,1.572,1.985),.158,.108)*.92;d=blend(d,sn,.075);d=blend(d,egg(q,(.196,1.612,1.600),(.118,.108,.125)),.05)
        d=blend(d,rod(q,(0,1.735,1.68),(0,1.668,2.020),.060,.046),.035);d=blend(d,egg(q,(.080,1.548,1.985),(.078,.072,.098)),.028);return d
    def wr(q):      # складки оскала по бокам переносицы и у щёк
        x,y,z=q;k=np.sin((z*1.0+x*.9-y*.35)*62);return .0085*np.maximum(k,-.4)*g_(z-1.865,.080)*sm(.022,.050,x)*(1-sm(.095,.125,x))*sm(1.60,1.64,y)
    lipL=[(0,1.494,2.082),(.042,1.488,2.070),(.086,1.480,2.010),(.108,1.478,1.920),(.122,1.486,1.800),(.142,1.500,1.690),(.168,1.530,1.600)]
    TT=[(1.965,.150,.0265,.092),(2.020,.052,.0145,.060),(2.045,.046,.0125,.022),(1.880,.058,.0165,.108),(1.822,.064,.0175,.114),(1.765,.052,.0165,.120)]
    def f(p):
        q=X(p);x,y,z=q;d=base(q)-wr(q)-.0045*np.sin(fbm(x*22,y*22,z*6,2)*14)*(1-sm(1.93,2.0,z));d=np.maximum(d,np.where(z>1.62,1.500-.10*np.maximum(1.70-z,0)-y,-1.))
        d=np.maximum(d,-egg(q,(.164,1.739,1.800),(.088,.070,.086)));ph=egg(q,(0,1.503,1.985),(.0095,.050,.12));d=np.maximum(d,-ph)
        no=blend(egg(q,(0,1.640,2.080),(.074,.050,.046)),egg(q,(.050,1.622,2.072),(.036,.036,.040)),.02);no=blend(no,rod(q,(0,1.61,2.092),(0,1.555,2.080),.020,.012),.018);no=np.maximum(no,-horn(q,[(.024,1.632,2.130),(.040,1.622,2.112),(.066,1.634,2.085),(.080,1.650,2.062)],[.0125,.0170,.0120,.006],8));no=np.maximum(no,-(egg(q,(0,1.632,2.128),(.0045,.050,.010))))
        lp=horn(q,lipL,[.013,.014,.0165,.0165,.0165,.0165,.006],16)-.0030*np.sin(z*95);gum=horn(q,[(0,1.492,2.035),(.052,1.492,2.022),(.090,1.492,1.94),(.110,1.494,1.80),(.120,1.500,1.70)],[.022,.024,.026,.024,.016],12);te=low(*[horn(q,[(xx,1.500,z0),(xx+.006,1.500-l*.5,z0+.014),(xx-.004,1.500-l,z0+.000)],[r,r*.80,.002],7) for z0,l,r,xx in TT])
        br=low(horn(q,[(.016,1.768,1.855),(.075,1.795,1.835),(.150,1.832,1.792),(.225,1.882,1.700),(.275,1.940,1.585)],[.016,.036,.043,.036,.004],14),horn(q,[(.060,1.810,1.815),(.130,1.860,1.765),(.205,1.930,1.655),(.225,1.985,1.560)],[.010,.030,.024,.003],10),horn(q,[(.040,1.795,1.830),(.070,1.850,1.770),(.090,1.920,1.680)],[.010,.024,.003],8))
        sc=low(horn(p,[(.215,1.950,1.690),(.200,1.905,1.775),(.182,1.850,1.842)],[.004,.0085,.004],8),horn(p,[(.170,1.690,1.830),(.150,1.655,1.850),(.126,1.612,1.900),(.112,1.580,1.950)],[.004,.0085,.0085,.004],8),horn(p,[(.200,1.690,1.780),(.190,1.650,1.790),(.170,1.605,1.800)],[.004,.0080,.004],7))
        return [(d,'sk'),(no,'no'),(lp,'lp'),(gum,'gu'),(te,'bo'),(br,'br'),(np.maximum(sc,-9),'sc')]
    def skc(p):
        x,y,z=np.abs(p[0]),p[1],p[2];n=fbm(p[0]*11,p[1]*11,p[2]*11,2);st=fbm(p[0]*46,p[1]*46,p[2]*9,2);mz=sm(1.700,1.845,z+.30*(1.60-y)*(y<1.60));c=PELT(np.clip(.42+.42*sm(1.62,1.80,z)+.34*(st-.5)+.18*(n-.5)-.32*sm(1.80,1.92,y),0,1));t=ramp([(0,RUST),(.45,TAN),(1,rgb(0xE6C594))])(np.clip(.30+.55*sm(1.68,1.55,y)+.34*(st-.5)+.22*sm(1.95,2.06,z)-.30*g_(x,.030)*sm(1.62,1.68,y),0,1));c=mix(c,t,mz[:,None])
        c=mix(c,rgb(0x24120E),(.86*np.clip(1-ball((x,y,z),(.160,1.737,1.780),0)/.115,0,1)**.6)[:,None]);k=np.sin((z+x*.9-y*.35)*62);w=g_(z-1.865,.085)*sm(.022,.050,x)*(1-sm(.095,.125,x))*sm(1.60,1.64,y);return c*(1-.40*w*sm(.1,-.9,k))[:,None]
    def brc(p): x=np.abs(p[0]);t=np.clip((p[1]-1.77)/.20,0,1);return PELT(np.clip(.10+.42*t+.55*(fbm(p[0]*20,p[1]*44,p[2]*44,2)-.5),0,1))
    no=Mat(lambda p:mix(rgb(0x100C10),rgb(0x4A424E),sm(1.640,1.690,p[1])[:,None]),shine=.8,rise=lambda p:.004*fbm(p[0]*70,p[1]*70,p[2]*70,2));m=dict(sk=Mat(skc,shine=.1,edge=.30),no=no,lp=Mat(cloudy(0x2A1414,0x140A0C,20),shine=.55),gu=Mat(cloudy(0x9A3440,0x6A1E2A,20),shine=.55),bo=BONE_,br=Mat(brc,shine=.1,edge=.55,rise=lambda p:.012*fbm(np.abs(p[0])*16+p[1]*10,p[1]*46-np.abs(p[0])*26,p[2]*40,2)),sc=Mat(0xE0A090,shine=.4))
    o.append(shoot(H,'Head',f,m,(-.36,1.32,1.40),(.36,2.02,2.20),5600,.0125,colour=.06,only=('sk','no','lp','br','sc'),ao=.85,bury=.03,relief=('br',)));o.append(shoot(H,'Head',f,m,(-.20,1.30,1.60),(.20,1.60,2.16),1500,.0105,colour=.04,only=('gu','bo'),ao=.7))
    # баки и загривок: мягкий воротник, на нём клоки fur.fuzz (версия 375), раньше это были отлитые пряди и морда казалась вырезанной из дерева
    def f2(p): q=X(p);d=egg(q,(0,1.655,1.375),(.420,.400,.215));d=blend(d,egg(q,(.20,1.52,1.45),(.20,.22,.15)),.07);return [(blend(d,egg(q,(0,1.40,1.44),(.22,.20,.14)),.07),'fu')]
    def fuc(p): x,y,z=np.abs(p[0]),p[1],p[2];r=np.hypot(x,(y-1.665)/.92);t=np.clip((r-.24)/.24+(1.60-z)*.55,0,1);st=fbm(p[0]*40,p[1]*40,p[2]*16,2);c=PELT(np.clip(.10+.80*t+.55*(st-.5)-.28*sm(1.78,1.95,y),0,1));return mix(c,ramp([(0,RUST),(1,CREAM)])(np.clip(t*1.1,0,1)),(.75*sm(1.64,1.42,y+.10*(st-.5))*sm(.30,.85,t))[:,None])
    global MANE;MANE=fuc;FU=Mat(lambda p:fuc(p)*.86,shine=.1,edge=.3,rise=lambda p:.006*fbm(p[0]*44,p[1]*44,p[2]*14,2));o.append(shoot(H,'Head',f2,dict(fu=FU),(-.56,1.14,1.10),(.56,2.12,1.72),1500,.0200,colour=.06,relief=('fu',),ao=.5))
    # челюсть
    lj=[(0,1.432,2.032),(.040,1.434,2.018),(.074,1.440,1.955),(.094,1.450,1.830),(.112,1.462,1.700),(.125,1.480,1.600)];TJ=[(1.955,.118,.0215,.066),(2.010,.040,.0130,.024),(2.000,.044,.0130,.046),(1.870,.046,.0145,.082),(1.812,.052,.0155,.088),(1.755,.044,.0145,.094)]
    B=[(V3(x_,1.352+.03*x_/.1,z_),l_) for x_,z_,l_ in((.0,1.965,.150),(.042,1.930,.165),(.075,1.860,.150),(.0,1.880,.180),(.050,1.800,.180),(.100,1.760,.160),(.0,1.780,.190))]
    def j(p):
        q=X(p);x,y,z=q;d=rod((x/1.10,1.40+(y-1.40)/.66,z),(0,1.395,1.58),(0,1.378,1.955),.120,.074)*.66;d=blend(d,egg(q,(0,1.378,1.985),(.066,.046,.052)),.03);d=np.maximum(d,y-1.440-.10*np.maximum(1.75-z,0));d=np.maximum(d,-egg(q,(0,1.462,1.80),(.068,.036,.200)));d=d-.004*np.sin(fbm(x*22,y*22,z*6,2)*14)
        lp=horn(q,lj,[.012,.013,.014,.014,.014,.006],14)-.0025*np.sin(z*95);te=low(*[horn(q,[(xx,1.432,z0),(xx+.006,1.432+l*.5,z0+.010),(xx-.002,1.432+l,z0-.002)],[r,r*.80,.002],7) for z0,l,r,xx in TJ]);to=low(horn(q,[(.012,1.425,1.62),(.012,1.448,1.76),(.014,1.452,1.88),(.012,1.440,1.965)],[.046,.050,.042,.014],10))+.006*g_(x,.010)
        return [(d,'jw'),(lp,'lp'),(te,'bo'),(to,'to')]
    def jc(p): st=fbm(p[0]*46,p[1]*46,p[2]*9,2);return ramp([(0,WARM_),(.4,TAN),(1,CREAM)])(np.clip(.52+.5*(st-.5)-.7*sm(1.80,1.62,p[2]),0,1))
    def bc(p): return ramp([(0,COAT),(.45,RUST),(1,CREAM)])(np.clip((1.365-p[1])/.17+.4*(fbm(p[0]*40,p[1]*12,p[2]*40,2)-.5),0,1))
    o.append(shoot(H,'Maw',j,dict(jw=Mat(jc,shine=.1,edge=.3),lp=m['lp'],bo=BONE_,to=Mat(cloudy(0xC2505A,0x8E2E3A,14),shine=.6)),(-.17,1.22,1.52),(.17,1.60,2.08),2300,.0110,colour=.05,ao=.8))
    global BEARD;BEARD=bc
    return o
EAR=1.30
def ears(H):
    c=V3(.292,1.985,1.385)
    def f(p):
        q=((p[0]-c[0])/EAR,(p[1]-c[1])/EAR,(p[2]-c[2])/EAR);d=egg(q,(0,0,0),(.128,.146,.070));d=np.maximum(d,-egg(q,(-.008,-.012,.072),(.088,.104,.066)));inn=np.maximum(egg(q,(-.006,-.010,.0),(.100,.116,.040)),-(q[2]+.05))
        tf=low(*[horn(q,[(a,-.105,.035),(a*.9-.004,-.050,.058),(a*.7-.010,.030+l,.044)],[.022,.016,.002],6) for a,l in((-.052,-.050),(-.016,-.025),(.026,-.045))]);return [(d*EAR,'fu'),(inn*EAR,'in'),(tf*EAR,'tu')]
    st=lambda p:fbm(p[0]*40,p[1]*18,p[2]*40,2)
    m=dict(fu=Mat(lambda p:PELT(np.clip(.36+.45*(st(p)-.5)+.34*sm(1.95,2.16,p[1]),0,1)),shine=.1,edge=.7),tu=Mat(lambda p:ramp([(0,WARM_),(.5,RUST),(1,TAN)])(np.clip(.38+.7*(st(p)-.5)+.40*sm(1.98,2.18,p[1])-.10*sm(1.43,1.46,p[2]),0,1)),shine=.1,edge=.9));m['in']=Mat(lambda p:mix(rgb(0x8A5036),rgb(0x3A1A12),sm(2.06,1.90,p[1])[:,None]),shine=.1)
    return [('Ear1',shoot(H,'Ear1.L',f,m,c-[.30,.30,.20],c+[.30,.33,.19],1200,.0150,colour=.06))]
# ---------------------------------------------------------------- лапы
def paws(H,p):
    o=[]
    for bn,k,sp in(('FF',1.,1.),('FFB',.92,.94)):
        e=V3(*p(bn+'.L'));T=[(-.150,.165,-.30),(-.052,.215,-.08),(.052,.212,.10),(.150,.158,.32)]
        def f(q_,e=e,k=k):
            q=tuple((q_[i]-F(e[i]))/k for i in range(3));x,y,z=q;d=blend(egg(q,(0,.030,.02),(.205,.150,.215)),egg(q,(0,-.020,.125),(.198,.098,.150)),.06);cl=[]
            for a,z0,yw in T:
                t=blend(egg(q,(a,-.030,z0+.020),(.064,.072,.110)),egg(q,(a+yw*.04,-.052,z0+.085),(.050,.052,.055)),.03);d=blend(d,t,.020);b=V3(a+yw*.05,-.035,z0+.105);w=V3(yw*.35,0,1);w/=np.linalg.norm(w)
                cl.append(horn(q,[tuple(b-w*.03),tuple(b+w*.075+[0,.030,0]),tuple(b+w*.150+[0,.004,0]),tuple(b+w*.196+[0,-.066,0])],[.034,.034,.024,.0025],10))
            tf=[]
            for i,(a,z0,yw) in enumerate(T):
                for s in(-1,1): b=V3(a+s*.026,.018,z0+.060);tf.append(horn(q,[tuple(b-[0,.01,.05]),tuple(b+[0,.022,.030]),tuple(b+[s*.008,-.012,.098])],[.022,.024,.002],6))
            d=np.maximum(d,-(y+.104));return [(d,'fu'),(low(*tf),'tu'),(low(*cl),'cl')]
        st=lambda q_:fbm(q_[0]*34,q_[1]*34,q_[2]*12,2);CL=claw_mat(0,1)
        m=dict(fu=Mat(lambda q_,e=e:PELT(np.clip(.26+.55*(st(q_)-.5)+.30*sm(.05,.28,q_[2]-e[2]),0,1)),shine=.1,edge=.5,rise=lambda q_:.010*fbm(q_[0]*34,q_[1]*34,q_[2]*12,2)),tu=Mat(lambda q_,e=e:PELT(np.clip(.50+.8*(st(q_)-.5)+.8*(q_[2]-e[2]-.2),0,1)),shine=.1,edge=.8),
            cl=Mat(lambda q_,e=e,k=k:CL(np.clip((np.hypot(q_[2]-e[2],(q_[0]-e[0])*.6)/k-.225+.75*np.maximum(-.02-(q_[1]-e[1])/k,0))/.20+.18*(fbm(q_[0]*50,q_[1]*50,q_[2]*9,2)-.5),0,1)),shine=.6,edge=.4))
        o.append((bn,shoot(H,bn+'.L',f,m,e-[.27*k,.13*k,.24*k],e+[.27*k,.21*k,.47*k],1500,.0135,colour=.05,relief=('fu',),ao=.9)))
    return o
# ---------------------------------------------------------------- железо
def link(p,c,ax,up,L,W,r):
    """звено: овал в плоскости ax, up"""
    c=np.array(c,float);a=N_(ax);u=np.array(up,float);u=N_(u-a*(u@a));n=np.cross(a,u);q=[p[i]-F(c[i]) for i in range(3)];s=lambda v:sum(q[i]*F(v[i]) for i in range(3));y=np.maximum(np.abs(s(a))-(L-W),0);return np.hypot(np.hypot(y,s(u))-W,s(n))-r
def chest(H):
    """грудь под ошейником: пряди в пять рядов, по ним светлый полумесяц. Её видно, когда медведь встаёт на дыбы"""
    g=np.random.default_rng(9);L=[];Y=lambda x,z:np.interp(z,[.20,.45,.70,.90,1.02],[.655,.690,.775,.880,.955])+.95*x*x
    for z0,xs in((1.01,(.03,.13,.23,.33)),(.89,(.08,.18,.28,.38)),(.77,(.03,.13,.23,.33)),(.65,(.08,.18,.27)),(.53,(.03,.12,.21))):
        for x in xs:
            l=g.uniform(.24,.30);w=.050;P=[];d=x*.10+g.uniform(-.02,.02)
            for u,h in((-.10,-.03),(.25,.030),(.62,.034),(1.02,.012)): z=z0-l*u;q=x+d*u;P.append((q,Y(q,z)-h,z))
            L.append((P,[w*.7,w,w*.72,.003]))
    def f(p): q=(np.abs(p[0]),p[1],p[2]);return [(low(*[horn(q,P,R_,6) for P,R_ in L]),'fu')]
    def c(p):
        x,y,z=np.abs(p[0]),p[1],p[2];a=np.abs(np.hypot(x*.95,1.06-z)-.31);st=fbm(p[0]*40,p[1]*40,p[2]*14,2);m=1-sm(.09,.15,a+.05*(st-.5));k=PELT(np.clip(.62+.5*(st-.5)+.3*sm(.8,.4,z),0,1));return mix(k,ramp([(0,RUST),(1,TAN)])(np.clip(.55+.8*(st-.5)+.4*m,0,1)),.85*m[:,None])
    return [shoot(H,'Torso2',f,dict(fu=Mat(c,shine=.1,edge=.7,rise=lambda p:.008*fbm(p[0]*44,p[1]*44,p[2]*14,2))),(-.50,.52,.14),(.50,1.16,1.14),2300,.0150,colour=.06,relief=('fu',),ao=.5)]
def chain(p,P,L,W,r,k=0):
    """k — с какого звена счёт, чтобы половины цепи сходились плоскостями"""
    P=[np.array(a,float) for a in P];o=[]
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])): d=N_(b-a);x=np.cross(d,[.2,.1,1.]);x=N_(x) if (i+k)%2 else N_(np.cross(d,x));o.append(link(p,(a+b)/2,d,x,L,W,r))
    return low(*o)
HD=(-.62,.785)      # куда смотрит петля на кандалах: внутрь и вперёд, на поднятой лапе это низ, и цепь висит, не проходя сквозь руку
CHAIN=((HD[0]*.33,-.02,HD[1]*.33),(HD[0]*.405,-.105,HD[1]*.405))+tuple((HD[0]*.41,-.105-.096*i,HD[1]*.41) for i in range(1,8))
def cuffed(p): a=V3(*p('FrontLowerLeg.L'));return a+(V3(*p('FF.L'))-a)*.60
def collar(): C=V3(0,1.500,.900);n=N_([0,.34,1.]);u=np.cross(n,[1.,0,0]);u=N_(-u if u[1]<0 else u);return C-u*(.555+.13)
def irons(H,p):
    o=[];C=V3(0,1.500,.900);n=N_([0,.34,1.]);u=np.cross(n,[1.,0,0]);u=N_(-u if u[1]<0 else u);Rx,Ry=.555,.555
    def fr(q): v=[q[i]-F(C[i]) for i in range(3)];s=lambda a:sum(v[i]*F(a[i]) for i in range(3));return v[0],s(u),s(n)
    def f(q):
        x,y,z=fr(q);r=np.hypot(x/Rx,y/Ry);d=(r-1)*.565;a=np.arctan2(y,x);b=plate(np.abs(z)-.105,d,.030,.012);k=low(plate(np.abs(np.abs(z)-.105)-.021,d,.044,.010));i=np.round((a-np.pi/2)/(2*np.pi/14));aa=i*2*np.pi/14+np.pi/2;cx,cy=np.cos(aa),np.sin(aa);P=(x*cx/1.+y*cy-(Rx*Ry/np.sqrt((Ry*cx)**2+(Rx*cy)**2)),-x*cy+y*cx,z)
        spk=rod(P,(.015,0,0),(.150,0,0),.046,.004);bs=egg(P,(.030,0,0),(.022,.064,.064));st=low(egg((P[0],P[1],np.abs(P[2])),(.048,0,.105),(.018,.018,.018)))
        fl=low(ring((x,y+Ry+.075,z),(0,0,0),.060,.018,2),box((x,y+Ry+.020,z),(0,0,0),(.040,.030,.030),.01));return [(b,'le'),(low(k,bs),'ir'),(low(spk,st,bs),'ri'),(fl,'ir')]
    m=dict(le=Mat(cloudy(0x9A5228,0x5E2E18,12),shine=.35,rise=lambda q:.010*fbm(q[0]*26,q[1]*26,q[2]*26,2)),ir=IRON,ri=RIVET);o.append(shoot(H,'Neck1',f,m,(-.76,.80,.62),(.76,2.30,1.22),4200,.0150,colour=.04,ao=.9))
    b=C-u*(Ry+.13);ch=[b+[0,.02,.02],b+[.004,-.090,.012],b+[.010,-.200,.020],b+[.004,-.305,.004],b+[.024,-.405,.020]];o.append(shoot(H,'ChainC',lambda q:[(chain(q,ch,.072,.042,.0165),'ir')],m,b-[.12,.52,.12],b+[.12,.10,.14],900,.0110,colour=.04))
    # кандалы на левой передней лапе
    a=V3(*p('FrontLowerLeg.L'));e=V3(*p('FF.L'));k0=a+(e-a)*.60
    def g(q):
        x,y,z=[q[i]-F(k0[i]) for i in range(3)];r=np.hypot(x,z);b_=plate(np.abs(y)-.085,r-.262,.020,.010);rm=plate(np.abs(np.abs(y)-.085)-.018,r-.262,.032,.008);t=np.arctan2(z,x);i=np.round(t/(2*np.pi/9));aa=i*2*np.pi/9;st=egg((x*np.cos(aa)+z*np.sin(aa),y,-x*np.sin(aa)+z*np.cos(aa)),(.286,0,0),(.022,.026,.026));hx,hz=x*HD[0]+z*HD[1],-x*HD[1]+z*HD[0];hg=low(rod((hx,y,hz),(.300,-.110,.0),(.300,.110,.0),.030),egg((hx,y,hz),(.300,.125,0),(.040,.022,.040)),box((hx,y,hz),(.300,0,0),(.052,.046,.040),.01));return [(b_,'ru'),(low(rm,hg),'ir'),(st,'ri')]
    m2=dict(m,ru=RUSTY);o.append(shoot(H,'FrontLowerLeg.L',g,m2,k0-[.38,.16,.38],k0+[.38,.18,.38],1400,.0130,colour=.04))
    ch2=[k0+V3(*c) for c in CHAIN]
    for bn,A,B_ in(('ChainA',0,4),('ChainB',4,8)):
        P=ch2[A:B_+1];o.append(shoot(H,bn,lambda q,P=P,A=A:[(chain(q,P,.076,.044,.0175,A),'ir')],m2,np.min(P,0)-.09,np.max(P,0)+.09,760,.0110,colour=.04))
    return o
# ---------------------------------------------------------------- лес на холке
def toadstool(q,c,up,k,col,seed=0):
    """гриб: ножка с юбкой, шляпка с крапинами, пластинки снизу"""
    c=np.array(c,float);u=N_(up);x=N_(np.cross(u,[.3,.1,1.]));z=np.cross(x,u);v=[(q[i]-F(c[i]))/k for i in range(3)];s=lambda a:sum(v[i]*F(a[i]) for i in range(3));X,Y,Z_=s(x),s(u),s(z);r=np.hypot(X,Z_);a=np.arctan2(Z_,X)
    st=np.maximum(r-np.interp(Y,[-.10,.0,.06,.20],[.040,.040,.028,.024]),np.maximum(-.10-Y,Y-.20));sk=np.maximum(np.abs(Y-.118+.45*(r-.03))-.008,r-.058-.004*np.sin(a*9));cap=np.maximum(egg((X,Y,Z_),(0,.150,0),(.120,.110,.120)),-egg((X,Y,Z_),(0,.120,0),(.105,.062,.105)));cap=np.maximum(cap,-(Y-.135));gi=np.maximum(egg((X,Y,Z_),(0,.150,0),(.108,.070,.108))-.004*np.sin(a*26),-(Y-.146));g=np.random.default_rng(seed);sp=[]
    for i in range(11): t=i*2.4+g.uniform(-.2,.2);h=.16+.80*((i+.5)/11);w=np.sqrt(1-h*h);d=(w*np.cos(t)*.120,.150+h*.110,w*np.sin(t)*.120);sp.append(egg((X,Y,Z_),d,(.0165-.004*(i%3),)*3))
    return [(low(st,sk)*k,'stem'),(cap*k,col),(gi*k,'gill'),(low(*sp)*k,'dot')]
def forest(H):
    o=[]
    sod=[((-.02,2.150,.36),(.40,.150,.44)),((.15,2.075,.02),(.32,.150,.28)),((-.24,2.030,.66),(.24,.140,.22)),((.22,2.050,.62),(.24,.130,.22)),((-.22,2.075,.02),(.27,.14,.24))]
    S0=V3(.05,2.18,.40)     # пень
    def ground(q):
        d=egg(q,*sod[0])
        for c,r in sod[1:]: d=blend(d,egg(q,c,r),.07)
        return d
    def f(q):
        x,y,z=q;g=ground(q);X_,Z_=x-S0[0]-.10*(y-S0[1]),z-S0[2]+.16*(y-S0[1]);r=np.hypot(X_,Z_);a=np.arctan2(Z_,X_);t=np.interp(y,[2.10,2.24,2.36,2.62],[.235,.170,.142,.130]);bk=r-t-.014*np.sin(a*7+y*9)-.010*np.sin(a*13-y*16);top=y-2.515-.050*np.sin(a*3+.6)-.045*np.maximum(np.sin(a*8),-.2)*(r>.05);st=np.maximum(bk,top);rg=np.maximum(np.maximum(r-t*.86,y-2.505-.012*np.sin(r*150)),2.40-y)
        rt=low(*[horn(q,[tuple(S0+[np.cos(b)*.12,.10,np.sin(b)*.12]),tuple(S0+[np.cos(b)*.26,.02,np.sin(b)*.27]),tuple(S0+[np.cos(b+w)*.42,-.055+dy,np.sin(b+w)*.44]),tuple(S0+[np.cos(b+w*1.7)*.56,-.17+dy,np.sin(b+w*1.7)*.60])],[.070,.055,.038,.006],9) for b,w,dy in((.5,.25,-.02),(1.75,-.22,-.02),(2.9,.2,-.03),(3.9,-.25,.0),(5.2,.25,.0))])-.008*np.sin(x*60+z*47)
        br=low(horn(q,[tuple(S0+[.09,.20,.04]),tuple(S0+[.20,.31,.06]),tuple(S0+[.255,.42,.03]),tuple(S0+[.33,.50,.05])],[.034,.026,.018,.004],8),horn(q,[tuple(S0+[.235,.38,.04]),tuple(S0+[.235,.46,.10]),tuple(S0+[.265,.53,.13])],[.016,.011,.003],5));st=low(st,rt,br)
        sh=[]
        for b,yy,w in((2.2,2.30,.095),(2.55,2.385,.075),(1.75,2.41,.062)): c=(S0[0]+np.cos(b)*.150,yy,S0[2]+np.sin(b)*.150-.16*(yy-S0[1]));sh.append(np.maximum(egg(q,c,(w,.034,w)),-(y-yy+.012)))
        ms=np.maximum(blend(g,bk+.012,.05)-.060*fbm(x*12,y*12,z*12,2)-.018*noise(x*32,y*24,z*32)+.028,np.maximum(y-2.43,-egg(q,(S0[0],2.66,S0[2]),(.30,.30,.30))));return [(st,'bark'),(rg,'wood'),(low(*sh),'shelf'),(ms,'moss')]
    MO=mossmat()
    BK=Mat(lambda p:mix(rgb(0x3A2A22),rgb(0x8A6A4E),sm(.34,.70,fbm(p[0]*34,p[1]*7,p[2]*34,3))[:,None]),shine=.1,edge=.7,rise=lambda p:.014*fbm(p[0]*34,p[1]*7,p[2]*34,2));WO=Mat(lambda p:mix(rgb(0xD8B27A),rgb(0x9A6A3C),(.5+.5*np.sin(np.hypot(p[0]-S0[0]-.035,p[2]-S0[2]+.055)*150))[:,None]),shine=.2,edge=.4);SH=Mat(lambda p:mix(rgb(0xE89A3A),rgb(0xFFE6B0),sm(.12,.23,np.hypot(p[0]-S0[0],p[2]-S0[2]+.04))[:,None]),shine=.3)
    o.append(shoot(H,'Torso2',f,dict(bark=BK,wood=WO,shelf=SH,moss=MO),(-.58,1.80,-.30),(.60,2.80,1.00),5500,.0160,colour=.06,relief=('bark',),ao=.95))
    A=[((-.25,2.245,.50),(-.40,1,.30),1.45,'red'),((-.36,2.150,.36),(-.8,1,.0),.86,'red'),((-.12,2.25,.63),(-.1,1,.55),.80,'or'),((.27,2.200,.20),(.42,1,-.25),1.25,'or'),((.36,2.10,.42),(.8,1,.15),.80,'red'),((.13,2.225,.02),(.0,1,-.45),.90,'red'),((-.20,2.17,.02),(-.4,1,-.4),1.0,'or')]
    def f2(q):
        o_={}
        for i,(c,u,k,col) in enumerate(A):
            for d,n in toadstool(q,c,u,k,col,i): o_[n]=d if n not in o_ else np.minimum(o_[n],d)
        return [(o_[n],n) for n in('stem','red','or','gill','dot')]
    cap=lambda a,b:Mat(cloudy(a,b,9),shine=.55,edge=.5);m=dict(stem=Mat(cloudy(0xF6ECD2,0xD6C29A,16),shine=.2),red=cap(0xE23A26,0xB01E1C),gill=Mat(cloudy(0xF0DFB8,0xC8A878,30),shine=.1),dot=Mat(0xFFF8E6,shine=.2));m['or']=cap(0xF29A2C,0xD46A1A)
    o.append(shoot(H,'Torso2',f2,m,(-.62,2.02,-.18),(.62,2.62,.92),3700,.0110,colour=.05,ao=.9));return o
def shafts(H):
    """сломанное копьё и стрелы в боку"""
    o=[];a=V3(-.46,1.72,-.42);d=N_([-.62,.90,-.42]);x=N_(np.cross(d,[0,1,0]));y=np.cross(d,x);RD=Mat(cloudy(0xC8402C,0x8E241C,12),shine=.1,edge=.6)
    def loc(q,a,d,x,y): v=[q[i]-F(a[i]) for i in range(3)];s=lambda b:sum(v[i]*F(b[i]) for i in range(3));return s(x),s(d),s(y)
    def f(q):
        X_,Y,Z_=loc(q,a,d,x,y);r=np.hypot(X_,Z_);t=np.arctan2(Z_,X_);sh=np.maximum(np.maximum(r-.036-.002*np.sin(t*5),Y-.66-.085*np.maximum(np.sin(t*2+.5),0)-.05*np.maximum(np.sin(t*5),0)),-.16-Y);wr_=np.maximum(r-.048-.006*np.sin(Y*190+t),np.abs(Y-.42)-.070);kn=egg((X_,Y,Z_),(.045,.42,.0),(.028,.034,.030))
        cl=[]
        for s,l,w in((1,.34,.052),(-1,.26,.046)): v=(q[1]-F((a+d*.42)[1]));P=a+d*.42+x*.05;R_=P+x*(.10*s)+[0,-l,0]+y*.03;mid=(P+R_)/2+y*.035*s;cl.append(horn(q,[tuple(P),tuple(mid),tuple(R_)],[.020,w*.62,w*.50],8))
        return [(sh,'wo'),(low(wr_,kn,*cl),'rd')]
    WO=Mat(lambda q:mix(rgb(0x6A4426),rgb(0xC08A52),sm(.3,.7,fbm(*[loc(q,a,d,x,y)[i]*(40,6,40)[i] for i in range(3)],2))[:,None]),shine=.2,edge=.6);o.append(shoot(H,'Torso',f,dict(wo=WO,rd=RD),a+[-.72,-.20,-.50],a+[.24,.82,.20],1100,.0125,colour=.05))
    for i,(x_,y_,z_,bn) in enumerate(((.40,1.93,.40,'Torso2'),(.50,1.70,-.34,'Torso'),(-.52,1.62,.42,'Torso2'))):
        a1=V3(x_,y_,z_);d1=N_([x_*2.0,1,-.5]);x1=N_(np.cross(d1,[1,0,.3]));y1=np.cross(d1,x1)
        def g(q,a1=a1,d1=d1,x1=x1,y1=y1):
            X_,Y,Z_=loc(q,a1,d1,x1,y1);r=np.hypot(X_,Z_);s=np.maximum(np.maximum(r-.0165,Y-.50),-.12-Y);t=np.arctan2(Z_,X_);k=np.round(t/(2*np.pi/3))*(2*np.pi/3);u=X_*np.cos(k)+Z_*np.sin(k);w=-X_*np.sin(k)+Z_*np.cos(k);W=np.interp(Y,[.26,.31,.44,.49],[.0,.066,.074,.040])-.010*np.abs(np.sin((Y-u*.7)*70));fe=np.maximum(np.maximum(u-W,np.abs(w)-.0085),np.maximum(Y-.485,.26-Y));wr_=np.maximum(r-.022,np.minimum(np.abs(Y-.255),np.abs(Y-.495))-.014);return [(s,'wo'),(fe,'fe'),(wr_,'rd')]
        c=(0xE8502E,0xF0B030,0xE8502E)[i];FE=Mat(lambda q,a1=a1,d1=d1,x1=x1,y1=y1,c=c:mix(rgb(c),rgb(c)*.45,sm(.055,.015,np.hypot(*[loc(q,a1,d1,x1,y1)[j] for j in(0,2)]))[:,None]),shine=.1,edge=.5);o.append(shoot(H,bn,g,dict(wo=WO,fe=FE,rd=Mat(0xE8D8B0,shine=.1)),np.minimum(a1-d1*.14,a1+d1*.52)-.09,np.maximum(a1-d1*.14,a1+d1*.52)+.09,520,.0085,colour=.04))
    return o
def bear(H,p):
    import fur;from fur import twin
    pair=ears(H)+paws(H,p);solo=face(H)+chest(H)+irons(H,p)+forest(H)+shafts(H);R=pour([i for _,i in pair]+solo);n=len(pair);skull,mane,ear=R[n],R[n+2],R[0];tint=lambda f:lambda p_,c_:f(tuple(np.array([v]) for v in p_))[0]
    fur.FACE.clear();fur.FACE.update(nose=((0,1.640,2.080),(.082,.060,.058)),eye=((.160,1.737,1.80),(.082,.068,.090)),lip=[(0,1.494,2.082),(.042,1.488,2.070),(.086,1.480,2.010),(.108,1.478,1.920),(.122,1.486,1.800),(.142,1.500,1.690),(.168,1.530,1.600)],size=.17,reach=.45,deep=.85)
    low_=lambda y:np.clip((1.78-y)/.35,0,1);ruff=lambda p_,q_:np.hypot(p_[0],(p_[1]-1.655)/.95)>.235 and q_[2]>-.55 and not(p_[1]>1.90 and abs(p_[0])>.13)
    import mane as MN
    top=MN.shades((0,0x30170D),(.45,0x5E3320),(1,0xA87048));side=MN.shades((0,0x331810),(.42,0x6C3B24),(.76,0xAA7044),(1,0xE8BE88));chin=MN.shades((0,0x5A301C),(.35,0xA0683E),(.72,0xDDB47E),(1,0xF8E6C4))
    def tone(p_,t): a=float(sm(1.90,1.72,p_[1]));b=float(sm(1.70,1.46,p_[1])*sm(.60,.20,abs(p_[0])*.5));return (top(t)*(1-a)+side(t)*a)*(1-b)+chin(t)*b
    F=[MN.grove(H,mane,(0,1.68,1.66),.350,.155,.37,ruff,tone,3,size=lambda p_:(.62+.46*low_(p_[1]))*(1.12 if p_[2]<1.40 else .92),fall=(0,-.20,-.42)),
       MN.grove(H,skull,(0,1.72,1.95),.17,.17,.36,lambda p_,q_:p_[2]<1.72 and p_[1]>1.80 and abs(p_[0])<.19,lambda p_,t:top(t*.9),4,fall=(0,.10,-.3),drop=0.,strands=2),
       MN.grove(H,skull,(0,1.66,2.02),.155,.17,.38,lambda p_,q_:1.44<p_[2]<1.74 and p_[1]<1.72 and abs(p_[0])>.185,tone,5,fall=(0,-.20,-.5)),
       MN.grove(H,R[n+3],(0,1.56,1.84),.20,.17,.34,lambda p_,q_:q_[1]<.30 and p_[1]<1.415 and 1.60<p_[2]<2.07 and abs(p_[0])<.12,lambda p_,t:chin(.15+.85*t),8,bone='Maw',fall=(0,-1.6,-.10),drop=.1,wave=.12,face=(0,0,.5),stray=.05,lift=.42)]+brows(H,MN)
    c=V3(.292,1.985,1.385);rt=MN.shades((0,0x6A3A20),(.35,0xB07646),(1,0xF4D6A2));rim=MN.grove(H,ear,c,.185,.26,.34,lambda p_,q_:-.40<q_[2]<.72 and p_[1]>1.92 and np.hypot(p_[0]-c[0],p_[1]-c[1])>.135,lambda p_,t:rt(t),6,bone='Ear1.L',fall=(.10,.55,-.10),drop=-.05,strands=3,lift=.16,wave=.2)
    return R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]+F+[rim,twin(rim,H,'Ear1.R')]

def brows(H,MN):
    """брови Шатуна: по пять больших прядей от переносицы вверх и наружу, концы отстают от лба, как на портрете"""
    from sculpt import M,wrow
    from fur import twin
    rng=np.random.default_rng(12);v=[];f=[];N=[];C=[];S=MN.shades((0,0x3A1C10),(.40,0x6E3D24),(.8,0x9E6840),(1,0xCE9A66))
    for (p,d,n,L,W) in(((.030,1.790,1.862),(.75,.50,-.35),(0,.55,1),.175,.052),((.085,1.812,1.845),(.80,.55,-.45),(.1,.55,1),.190,.054),((.140,1.838,1.812),(.80,.62,-.60),(.25,.5,1),.190,.050),((.185,1.868,1.765),(.70,.70,-.60),(.4,.5,1),.165,.046),((.055,1.840,1.838),(.55,.80,-.40),(.0,.6,1),.150,.046)):
        o=MN.lock(V3(*p)+[0,.012,-.018],N_(n),V3(*d),L*.95,W,.20,0.,S,rng,3,.18);z=len(v);v+=o[0];f+=[[a+z for a in t] for t in o[1]];N+=o[2];C+=o[3]
    v=np.array(v);f=np.array(f);N=np.array(N);C=np.clip(np.array(C),0,1);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];m=M(v,f,C[f].mean(1),wrow(H,len(v),'Head'),np.full(len(f),MN.HAIR_),80,N[f],C[f]);return [m,twin(m,H,'Head')]
KB=1.24;PB=V3(0,1.60,1.24)          # голова крупнее на четверть, растёт от шеи
up=lambda q:PB+(np.asarray(q,float)-PB)*KB
def grown(r,m):
    """голова, челюсть, уши и глаза больше: всё, что сидит на костях головы, раздаётся от PB, вместе с костями, глазами и записями для росписи"""
    import fur
    from scipy.spatial import cKDTree
    L=[i for i,x in enumerate(r.names) if x.startswith(('Head','Maw','Lids','Ear'))];w=m.w[:,L].sum(1)[:,None];v0=m.v.copy();m.v=m.v+w*(up(m.v)-m.v)
    import mane,os;Q=np.array(mane.LOG);mane.LOG.clear();Q=np.vstack([Q,Q*np.r_[-1,1,1,-1,1,1,-1,1,1,1,1,1]+np.r_[np.zeros(11),1000]]);Q[:,:3]=up(Q[:,:3]);Q[:,9:11]*=KB;d_=os.path.dirname(os.path.abspath(__file__))+'/models/skin/tufts';os.makedirs(d_,exist_ok=True);np.savez_compressed(d_+'/bear.npz',Q=Q.astype('f4'))
    if 'P' in fur.VEST: d,i=cKDTree(v0).query(fur.VEST['P']);fur.VEST['P']=fur.VEST['P']+(m.v-v0)[i]
    for i,x in enumerate(r.names):
        if x.startswith(('Maw','Lids','Ear')): r.pos[i]=up(r.pos[i])
    for e in r.eyes: e['c']=(up(np.array(e['c'])*[1,1,1])).tolist();e['rad']*=KB
    F_=fur.FACE;F_.update(nose=(up(F_['nose'][0]),np.array(F_['nose'][1])*KB),eye=(up(F_['eye'][0]),np.array(F_['eye'][1])*KB),lip=[tuple(up(q)) for q in F_['lip']],size=F_['size']*KB,reach=F_['reach']*KB);return m
