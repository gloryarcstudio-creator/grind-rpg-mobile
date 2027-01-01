"""Остальные питомцы, отлитые по формулам: каменный малыш, дракончик, совёнок, жар-птица, костяной пёс (pets.py, dragon.py, graves.py зовут их отсюда).
Каменный малыш начерчен втрое крупнее, чем стоит в игре: так породы, мох и щели те же, что у боссов."""
from fauna import *
import wyrm
from wyrm import scl,ramp
from sculpt import M
def big(H,bone,f,m,lo,hi,tris,cell=.0165,z=1/3,colour=.05,**k):
    colossi.JOBS.append(((H,bone,f,m,(np.eye(3)*z,np.zeros(3)),np.array(lo,float),np.array(hi,float),tris,cell,colour),dict(dict(bury=.03,even=.88,tone=.22,ao=.85),**k)));return len(colossi.JOBS)-1
def both(H,L):
    """отлить; у пар (кость без стороны, номер) добавить правую, «=» — кусок на своём месте. Первый «=Head» — голова, на неё сядут глаза"""
    R=pour([i for _,i in L]);return R+[mirror(H,m,b+('.R' if b+'.R' in H.names else 'R')) for (b,_),m in zip(L,R) if b[0]!='='],R[[b for b,_ in L].index('=Head')]
class Boulder(Rock):
    """окатанный валун: h — настоящие полуоси, soft — скругление рёбер, углы срезаны яйцом в round_ раз больше"""
    def __init__(s,c,h,sd,rot=None,soft=.80,n=15,cut_=(.86,1.02),k=.030,rough=.40,round_=1.13): Rock.__init__(s,c,h,sd,rot,n,cut_,k,soft,rough);s.h=s.h+F(s.r);s.e=tuple(F(x*round_) for x in h)
    def __call__(s,p):
        q=[p[i]-s.c[i] for i in range(3)];q=[q[0]*s.R[0,j]+q[1]*s.R[1,j]+q[2]*s.R[2,j] for j in range(3)];return smax(Rock.__call__(s,p),egg(q,(0,0,0),s.e),.05*min(1.,min(s.e)/.3))
def leaf(p,a,d,up,L,W,bend=.30):
    """лист: выпуклый, с жилкой и опущенным концом"""
    d=N_(d);up=np.array(up,float);x=N_(np.cross(up,d));n=np.cross(d,x);r=[p[i]-F(a[i]) for i in range(3)];D=lambda v:sum(r[i]*F(v[i]) for i in range(3));u=D(d)/L;v=D(x);w=D(n)+bend*L*np.clip(u,0,1.2)**2;k=np.clip(u,0,1);hw=W*np.maximum(np.sin(np.pi*k**.62),0)**.8;w=w-.35*np.abs(v)+.010*g_(v,.012);return np.maximum(np.maximum(np.abs(w)-.016,np.abs(v)-hw)*.75,np.maximum(-u,u-1)*L)
def bloom(p,c,n,R_,k=6):
    """цветок: k круглых лепестков вокруг серединки"""
    n=N_(n);x=N_(np.cross(n,[0,0,1.]));y=np.cross(n,x);pt=[]
    for i in range(k): a=i*2*np.pi/k;q=np.array(c)+(x*np.cos(a)+y*np.sin(a))*R_*.62+n*R_*.10;pt.append(egg(p,tuple(q),(R_*.40,R_*.24,R_*.40)))
    return low(*pt),egg(p,tuple(np.array(c)+n*R_*.16),(R_*.30,R_*.24,R_*.30))
# ================================================================ каменный малыш
def stone(r):
    """тёсаные глыбы с широкими фасками, как у большого голема (boulder.py), только круглее; на груди в гнезде горит сердце, на макушке мох, росток и цветок"""
    S=3.;p=lambda n:V3(*r.pos[r.i(n)])*S;h=(V3(*r.pos[r.i('Head')])+[0,.13,.02])*S;amber=glowgem(0xD85A08,0xFFA81C,0xFFE88C,.70);honey=glowgem(0xF08A14,0xFFCB4E,0xFFFBDC,.85)
    from boulder import Hewn,hewmat
    def B_(c,h,sd,rot=None,n=0,cut_=None,rough=.8,round_=1.): return Hewn(c,np.array(h)*1.04*round_,sd,rot,bev=.30,tilt=4.,k=.026,rough=rough,oct_=.24,tone=float(np.sin(sd*2.7))*.45+.10)
    BASE=(0xF4E8D2,0xCDBBA2,0x8C7868)
    def mats(R_,sd,**k): return dict(rock=hewmat(R_,None,sd,BASE),lava=lavamat(),moss=mossmat(),amber=amber,honey=honey)
    X=lambda q:(np.abs(q[0]),q[1],q[2]);L=[]
    # туловище: груша из двух валунов, щели расходятся от сердца
    b=p('Torso');R=[B_(b+V(0,-.05,0),(.56,.42,.47),3),B_(b+V(0,-.24,.03),(.50,.26,.46),4),B_(b+V(-.26,.20,-.20),(.24,.20,.22),5),B_(b+V(.24,.17,-.22),(.26,.22,.22),6)];hc=b+V(0,-.055,.42)
    def heart(q,g=0.):
        x,y,z=abs(q[0]),q[1]-hc[1],(q[2]-hc[2])*1.25;return rod((x,y,z),(.092,.070,0),(.006,-.125,0),.106+g,.030+g)
    cr=[(b+V(x,y,-.33),b+V(x,y,-.33)+N_((x*2.1,.62,-.8))*l,w) for x,y,l,w in((-.24,.02,.50,.076),(-.02,-.16,.42,.072),(.25,-.02,.56,.086),(-.12,-.12,.32,.054),(.13,-.16,.36,.058),(-.36,-.06,.30,.052),(.37,-.10,.30,.050))]
    def f(q):
        d=low(*[a(q) for a in R]);d=np.maximum(d,-heart(q,.034));return [(d,'rock'),(heart(q)-.004,'amber'),(low(crystals(q,cr[::2])),'amber'),(crystals(q,cr[1::2]),'honey')]
    L.append(('=Torso',big(r,'Torso',f,mats(R,1),b+V(-.70,-.62,-.92),b+V(.70,.62,.62),2700)))
    # голова: один большой валун, нависшие брови, щёки, нос галькой
    H1=[B_(h+V(0,.10,-.02),(.70,.57,.60),9,None,cut_=(.86,1.0),n=20),B_(h+V(0,-.10,.12),(.60,.26,.48),10)];Br=[B_(h+V(.27,.330,.50),(.225,.075,.120),21,E(-6,18,-10),n=11),B_(h+V(.47,-.110,.42),(.150,.115,.150),22,E(0,30,0),n=11)];no=B_(h+V(0,.010,.665),(.105,.082,.085),24,n=9);cap=B_(h+V(0,.12,-.04),(.70,.57,.60),9,None,rough=.1,round_=1.06)
    rng=np.random.default_rng(7);hang=[]
    for i in range(22): a=i*2*np.pi/22+.1;s_=np.sin(a);x_=.60*np.cos(a);z_=.50*s_-.04;l_=(.15 if s_>.4 else .30)*rng.uniform(.7,1.25);hang.append((tuple(h+V(x_,.47,z_)),l_,rng.uniform(.036,.048),(x_*.20,z_*.22)))
    t=h+V(.03,.63,-.04);fl=h+V(-.34,.740,.30);FN=(-.35,.8,.60)
    def f(q):
        qx=X(q);d=low(*[a(q) for a in H1]);d=blend(d,low(*[a(qx) for a in Br]),.018);d=np.maximum(d,-egg(qx,(.294,h[1]+.085,h[2]+.665),(.185,.180,.150)));d=low(d,no(q));d=np.maximum(d,np.where(q[2]>h[2]-.05,h[1]-.285-q[1],-1.));mo=np.maximum(cap(q)-.030+.030*(fbm(q[0]*16,q[1]*12,q[2]*16,2)-.5),(h[1]+.44+.10*(noise(q[0]*7,q[2]*7,3.)-.5)-.10*sm(.1,-.4,q[2]-h[2])-q[1])*.8);mo=low(mo,strands_(q,hang)-.012*(noise(q[0]*36,q[1]*14,q[2]*36)-.5))
        st=horn(q,[tuple(t-V(0,.08,0)),tuple(t+V(.03,.12,0)),tuple(t+V(-.02,.30,.03))],[.034,.028,.020],8);lf=low(leaf(q,t+V(-.02,.27,.03),(1,.62,.25),(0,1,.2),.50,.165),leaf(q,t+V(-.02,.27,.03),(-1,.75,.20),(0,1,.2),.42,.145));pe,mi=bloom(q,fl,FN,.125);return [(d,'rock'),(mo,'moss'),(st,'stem'),(lf,'leaf'),(pe,'pet'),(mi,'mid')]
    lc=lambda q:mix(rgb(0x5C9A34),rgb(0xB4E06A),np.clip(sm(.05,.45,np.hypot(q[0]-t[0],q[2]-t[2]))+.5*(noise(q[0]*30,q[1]*30,q[2]*30)-.5),0,1)[:,None]);m=dict(mats(H1+Br+[no],20),stem=Mat(0x5C8A3A),leaf=Mat(lc,shine=.3,edge=.8),pet=Mat(lambda q:mix(rgb(0xF6A0B4),rgb(0xFFF0F0),sm(.02,.10,ball(q,tuple(fl),0))[:,None]),edge=.5),mid=Mat(0xFFC83A));lo_,hi_=h+V(-.92,-.42,-.84),h+V(.92,1.12,.90)
    L.append(('=Head',big(r,'Head',f,m,lo_,hi_,2900,.0150,colour=.04,only=('rock',))));L.append(('=',big(r,'Head',f,m,lo_,hi_,2300,.0150,colour=.05,only=('moss','stem','leaf','pet','mid'))))
    J=B_(h+V(0,-.400,.235),(.500,.150,.440),11,None,cut_=(.92,1.03))
    def f(q):
        qx=X(q);d=J(q);cup=egg(q,tuple(h+V(0,-.25,.30)),(.32,.080,.30));d=np.maximum(d,-cup);tk=low(horn(qx,[(.215,h[1]-.32,h[2]+.640),(.222,h[1]-.215,h[2]+.690),(.208,h[1]-.105,h[2]+.690)],[.066,.060,.012],8));to=egg(q,tuple(h+V(0,-.285,.34)),(.22,.055,.24))+.012*g_(q[0],.02);return [(d,'rock'),(tk,'tooth'),(to,'to')]
    L.append(('=Maw',big(r,'Maw',f,dict(mats([J],12),tooth=Mat(0xFFF4DC,shine=.6),to=Mat(0xF0805A,shine=.5)),h+V(-.72,-.70,-.36),h+V(.72,-.10,.84),1100,.0150,colour=.04)))
    # руки и ноги слева, справа зеркалом
    a,e,w=p('UpperArm.L'),p('LowerArm.L'),p('Wrist.L');u,l,ft=p('UpperLeg.L'),p('LowerLeg.L'),p('Foot.L');R1=[B_(a+V(.05,.02,0),(.265,.245,.265),14)];st=[(tuple(a+V(.05+.19*np.cos(z),.13,.20*np.sin(z))),.17*k,.026,(.03*np.cos(z),.03*np.sin(z))) for z,k in((1.8,.9),(1.2,1.3),(.6,.9),(0,1.1),(-.8,1.2),(-1.6,1.))]
    def sl(R_,mo=None,ex=None):
        def f(q):
            d=low(*[a_(q) for a_ in R_]);o=[(d,'rock')]
            if mo is not None: o.append((low(moss(lambda y:low(*[a_(lift(q,y)) for a_ in R_]),q,mo,.36,.050),strands_(q,st)-.010*(noise(q[0]*40,q[1]*16,q[2]*40)-.5)),'moss'))
            return o
        return f
    pair=lambda R_,sd:(sl(R_),mats(R_,sd))
    L.append(('Shoulder',big(r,'Shoulder.L',sl(R1,12),mats(R1,7),a+V(-.32,-.32,-.34),a+V(.40,.36,.34),720)));L.append(('UpperArm',big(r,'UpperArm.L',*pair([B_((a+e)/2+V(.07,0,0),(.20,.150,.160),17)],8),(a+e)/2+V(-.24,-.22,-.22),(a+e)/2+V(.34,.22,.22),170,.018)))
    m_=(e+w)/2+V(.06,0,0);L.append(('LowerArm',big(r,'LowerArm.L',*pair([B_(m_,(.300,.230,.245),20),B_(m_+V(.06,.12,.05),(.19,.12,.17),21)],10),m_+V(-.38,-.32,-.32),m_+V(.40,.34,.34),480)))
    g=w+V(.17,-.01,0);L.append(('Wrist',big(r,'Wrist.L',*pair([B_(g,(.200,.185,.215),23)]+[B_(g+V(.165,-.02,-.135+.135*i),(.105,.095,.070),40+i,n=9) for i in range(3)]+[B_(g+V(.03,-.05,.205),(.120,.075,.080),46,E(0,24,0),n=9)],11),g+V(-.28,-.28,-.34),g+V(.36,.28,.40),700)))
    q_=(u+l)/2+V(0,.03,0);L.append(('UpperLeg',big(r,'UpperLeg.L',*pair([B_(q_,(.225,.255,.240),30)],12),q_-.36,q_+.36,260,.018)));q_=(l+ft)/2;L.append(('LowerLeg',big(r,'LowerLeg.L',*pair([B_(q_+V(0,.02,0),(.245,.240,.250),33),B_(l+V(0,.02,.17),(.13,.12,.10),34,n=9)],13),q_-.38,q_+V(.38,.48,.42),420)));L.append(('Foot',big(r,'Foot.L',*pair([B_(ft+V(0,.075,.05),(.255,.130,.290),36)]+[B_(ft+V(-.150+.150*i,.055,.345-.03*abs(i-1)),(.082,.075,.095),70+i,n=9) for i in range(3)],14),ft+V(-.36,-.08,-.34),ft+V(.36,.28,.56),620)))
    return both(r,L)
# ================================================================ дракончик
RD=ramp((0x6E1420,0xB4261E,0xDE4426,0xF87838,0xFFB060));HR=ramp((0x5A2E2A,0xB07C4E,0xEFD29A,0xFFF8E4));BL=ramp((0xB4682A,0xEBA848,0xFFD884,0xFFF0C0));FILM=ramp((0x8A1E1E,0xC83A1E,0xF0702A,0xFFA84A,0xFFD880))
def film(H,P,W,K_,J,bulge,z=1/3):
    """перепонка: рисуется втрое крупнее, как у большого дракона"""
    m=wyrm.web(H,lambda u,v:P(u,v)/z,W,K_,J,FILM,V3(*bulge)/z);m.v=m.v*z;return m
def paw(r,bone,e,out,col,w=.040,ln=.052,clc=0xF6E2B4,tris=300):
    """лапка с тремя пальцами и коготками; e — середина ладони, out — разворот носка наружу"""
    e=V3(*e)
    def f(p_):
        x,y,z=[p_[i]-F(e[i]) for i in range(3)];x=x-out*z;d=egg((x,y,z),(0,0,ln*.20),(w*1.05,w*.78,w*1.35));cl=[]
        for t in(-.70,0.,.70): d=blend(d,egg((x,y,z),(t*w,-w*.20,ln*.95-abs(t)*w*.35),(w*.42,w*.50,w*.62)),.007);cl.append(claw((x,y,z),(t*w*1.06,-w*.22,ln*.95+w*.42-abs(t)*w*.35),(t*.3,-.05,1),w*.62,w*.22))
        return [(np.maximum(d,-(y+w*.70)),'sk'),(low(*cl),'cl')]
    return piece(r,bone,f,dict(sk=Mat(col,shine=.35,edge=.6),cl=Mat(clc,shine=.6)),e-[w*2.,w*.9,w*1.5],e+[w*2.,w*1.2,ln+w*2.],tris,.0050)
def drake(r):
    """маленький дракон: чешуя, рожки, веера за щеками, пузо щитками, крылья на косточках"""
    L=[];y0=lambda z:.545-.05*(z-.26);EC=(.090,.632,.284);ER=(.043,.046,.036)
    def rel(q):
        x,y,z=q;u=np.arctan2(x,y-.545);s=scl(u*.150,z,31.)*sm(.18,.34,u)*(1-sm(.225,.275,z-.35*np.maximum(y-.62,0)));k=(z-.13)*30;f=k-np.floor(k);t=(1-f)*(1-sm(.13,.24,u))*sm(.15,.19,z)*(1-sm(.355,.375,z))*sm(.56,.60,y);return s,t
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.607,.165),(.163,.147,.150));d=blend(d,egg(q,(.088,.565,.232),(.076,.064,.076)),.045);d=blend(d,rod((x,(y-.56)/.86,z),(0,.006,.265),(0,-.004,.345),.086,.068)*.86,.045);d=blend(d,egg(q,(.034,.592,.388),(.027,.022,.026)),.018);s,t=rel(q);d=d-.0052*s-.0048*t+.002
        d=np.maximum(d,np.where(z>.245,y0(z)-y,-1.));d=np.maximum(d,-egg(q,EC,ER));d=np.maximum(d,-egg(q,(.036,.596,.412),(.0085,.0065,.012)));lp=horn(q,[(0,.539,.412),(.026,.536,.405),(.050,.539,.384),(.070,.546,.350),(.088,.556,.306),(.106,.572,.270)],[.0052,.0058,.0058,.0056,.0050,.0018],12)
        br=horn(q,[(.030,.694,.262),(.062,.706,.268),(.100,.702,.252),(.142,.676,.205)],[.007,.0135,.0135,.004],10);te=horn(q,[(.034,.548,.392),(.035,.526,.397),(.033,.508,.394)],[.0085,.0070,.0010],6)
        P=[(.066,.700,.130),(.090,.768,.082),(.116,.836,.048),(.116,.905,.040)];R_=[.036,.031,.021,.002];tt=np.clip((y-.72)/.17,0,1);hn=horn(q,P,R_,14)-.0030*np.abs(np.sin(tt*15))**1.5*(1-sm(.6,.9,tt))
        fr=low(*[horn(q,[(.132,.598,.110),tuple((V3(.132,.598,.110)+b)/2+V3(.012,.006,0)),b],[.017,.011,.0016],7) for b in(V3(.252,.700,.020),V3(.276,.612,-.020),V3(.236,.536,-.010))]);return [(d,'sk'),(low(lp,br),'pl'),(te,'te'),(hn,'hn'),(fr,'fr')]
    def skc(p_):
        q=X_(p_);x,y,z=q;s,t=rel(q);n=fbm(p_[0]*22,p_[1]*22,p_[2]*22,2);c=RD(.30+.24*s+.32*t+.22*(n-.5)+.10*sm(.58,.70,y));w=sm(.600,.565,y-.10*np.maximum(z-.33,0))*sm(.235,.285,z);c=mix(c,BL(.62+.3*(n-.5)),(w*.9)[:,None]);c=mix(c,rgb(0xFF8E50),(.55*sm(.040,.012,np.hypot(x-.118,y-.568))*sm(.2,.26,z))[:,None]);return mix(c,rgb(0x4A1014),(sm(ER[0]*1.20,ER[0]*1.02,ball(q,EC,0))*.5)[:,None])
    hc=lambda p_:HR(.05+.95*np.clip((p_[1]-.71)/.18,0,1))*(1-.25*np.abs(np.sin(np.clip((p_[1]-.72)/.17,0,1)*15))**3*(p_[1]<.83))[:,None]
    m=dict(sk=Mat(skc,shine=.35,edge=.6),pl=Mat(0x8E1C1E,shine=.4,edge=.8),te=Mat(0xFFF6E2,shine=.6),hn=Mat(hc,shine=.45,edge=.5),fr=Mat(lambda p_:mix(RD(np.full(len(p_[0]),.25)),HR(np.full(len(p_[0]),.8)),sm(.19,.27,np.abs(p_[0]))[:,None]),shine=.4));lo,hi=(-.30,.46,-.05),(.30,.925,.44)
    L+=[('=Head',piece(r,'Head',f,m,lo,hi,2900,.0062,only=('sk','pl','te'))),('=',piece(r,'Head',f,m,lo,hi,900,.0062,only=('hn','fr')))]
    def f(p_):
        q=X_(p_);x,y,z=q;d=rod((x,.525+(y-.525)/.70,z),(0,.528,.225),(0,.520,.338),.074,.054)*.70;d=np.maximum(d,y-y0(z)+.007);k=z*52;d=d-.0022*(k-np.floor(k))*sm(.522,.505,y);lp=horn(q,[(0,.527,.390),(.024,.525,.384),(.044,.528,.360),(.060,.534,.326),(.072,.541,.285)],[.0044,.0052,.0052,.0046,.0014],10);to=horn(q,[(0,.531,.24),(0,.535,.32),(0,.532,.375),(0,.520,.402)],[.021,.024,.022,.012],9)+.0022*g_(x,.0035);tk=horn(q,[(.049,.525,.352),(.052,.550,.360),(.050,.572,.357)],[.0090,.0075,.0010],6);return [(d,'jw'),(lp,'pl'),(to,'to'),(tk,'te')]
    L.append(('=Maw',piece(r,'Maw',f,dict(m,jw=Mat(lambda p_:BL(.35+.5*((p_[2]*52)%1)),shine=.35,edge=.6),to=Mat(0xF08A78,shine=.6)),(-.10,.455,.135),(.10,.585,.43),520,.0052)))
    # пузо щитками
    def f(p_):
        q=X_(p_);x,y,z=q;k=y*27;t=k-np.floor(k);d=egg(q,(0,.288,.020),(.128,.142,.166))-.0070*(1-t)+.0012*np.cos(x*160)*t;w=.092*np.sqrt(np.clip(1-((y-.285)/.142)**2,.02,1));d=np.maximum(smax(d,(x-w)*.9,.010),.02-z);return [(d,'be')]
    L.append(('=Body',piece(r,'Body',f,dict(be=Mat(lambda p_:BL(.22+.62*(1-(p_[1]*27)%1)),shine=.4,edge=.7)),(-.14,.13,.0),(.14,.45,.21),620,.0058)))
    # лапки
    def limb_(A,R_): return lambda p_:[(low(*[horn(p_,A,R_,10)])-.0038*scl(np.arctan2(p_[0]-A[1][0],p_[2]-A[1][2])*.05,-p_[1],36.),'sk')]
    sk=lambda A:Mat(lambda p_:RD(.30+.40*scl(np.arctan2(p_[0]-A[1][0],p_[2]-A[1][2])*.05,-p_[1],36.)),shine=.35,edge=.6)
    A=[(.100,.262,-.090),(.112,.212,-.088),(.118,.160,-.074),(.120,.112,-.062)];L.append(('Leg',piece(r,'LegL',limb_(A,[.060,.064,.044,.034]),dict(sk=sk(A)),(.02,.07,-.18),(.20,.35,.02),260,.0060)));L.append(('Leg',paw(r,'LegL',(.122,.098,-.046),.15,lambda p_:RD(.16+.2*fbm(p_[0]*40,p_[1]*40,p_[2]*40,2)),.040,.050)))
    A=[(.080,.292,.085),(.104,.250,.112),(.118,.205,.132),(.120,.178,.142)];L.append(('Arm',piece(r,'ArmL',limb_(A,[.044,.042,.033,.026]),dict(sk=sk(A)),(.02,.13,.02),(.18,.35,.20),200,.0056)));L.append(('Arm',paw(r,'ArmL',(.121,.166,.146),.15,lambda p_:RD(.16+.2*fbm(p_[0]*40,p_[1]*40,p_[2]*40,2)),.031,.036,tris=240)))
    # крылья: плечо, пальцы с когтями, шип на сгибе
    A_=V3(.09,.43,-.03);E_=V3(.34,.56,-.03);T=[V3(.60,.54,-.06),V3(.52,.40,-.18),V3(.33,.33,-.25)];AR=[(.070,.415,-.03),(.150,.500,-.034),(.250,.548,-.034),tuple(E_)]
    L.append(('Wing',piece(r,'WingL',lambda p_:[(horn(p_,AR,[.044,.034,.026,.023],12)-.0032*scl(p_[1]*.6-p_[2]*.6,p_[0],36.),'sk')],dict(sk=Mat(lambda p_:RD(.26+.40*scl(p_[1]*.6-p_[2]*.6,p_[0],36.)),shine=.35,edge=.6)),(.02,.36,-.09),(.38,.60,.03),300,.0060)))
    def f(p_): b=low(*[horn(p_,[tuple(E_),tuple((E_+t)/2+V3(.012,.024,.008)),tuple(t+(t-E_)*.02)],[.020,.0125,.0045],10) for t in T]);k=low(*[horn(p_,[tuple(t-(t-E_)*.03),tuple(t+N_(t-E_)*.016+V3(0,.004,0)),tuple(t+N_(t-E_)*.034+V3(0,-.010,0))],[.0085,.0070,.0008],6) for t in T],horn(p_,[tuple(E_),tuple(E_+V3(.006,.034,.014)),tuple(E_+V3(.028,.066,.030))],[.017,.013,.001],7));return [(blend(b,ball(p_,tuple(E_),.026),.01),'sk'),(k,'cl')]
    L.append(('Tip',piece(r,'TipL',f,dict(sk=Mat(lambda p_:RD(.30+.3*fbm(p_[0]*30,p_[1]*30,p_[2]*30,2)),shine=.35,edge=.7),cl=Mat(0xF6E2B4,shine=.6)),(.27,.27,-.32),(.67,.66,.05),620,.0056)))
    # гребень по хребту и жало на хвосте
    for bn,Q in(('Head',[((0,.738,.215),(0,1,-.15),.075,.030,.35),((0,.750,.140),(0,1,-.40),.098,.038,.40),((0,.728,.058),(0,.9,-.8),.092,.038,.40),((0,.655,.015),(0,.45,-1),.076,.034,.40)]),('Neck1',[((0,.500,.035),(0,.55,-1),.066,.030,.35)]),('Body',[((0,.428,-.050),(0,1,-.55),.105,.046,.40),((0,.392,-.130),(0,1,-.65),.102,.046,.40)]),('TailA',[((0,.342,-.210),(0,1,-.7),.092,.041,.40),((0,.302,-.290),(0,1,-.7),.080,.036,.40)]),('TailB',[((0,.276,-.370),(0,1,-.8),.068,.031,.40),((0,.254,-.445),(0,1,-.8),.056,.026,.40)])):
        N=wyrm.Fins(Q,thick=.24);C=ramp((0x5A1420,0x9A2620,0xE0582A,0xFFA84A,0xFFE08E));a,b=wyrm.box_(N.L,.035)
        def co(p_,N=N):
            b=np.full(len(p_[0]),1e9);t=np.zeros(len(b))
            for i in range(len(N.L)): u,v,x,l,w=N.uv(p_,i);d=np.maximum(np.abs(v)-w,0)+np.maximum(u-1,0)*l+np.maximum(-u-.3,0)*l+np.abs(x)*.5;j=d<b;b[j]=d[j];t[j]=np.clip(u,0,1)[j]
            return C(.05+.95*t)
        L.append(('=',piece(r,bn,lambda p_,N=N:[(N(p_),'f')],dict(f=Mat(co,shine=.35,edge=.7)),a,b,110*len(Q),.0052)))
    tl=[(0,.220,-.52),(0,.224,-.58),(0,.243,-.635),(0,.262,-.680)];td=N_((0,.42,-1.));ta=V3(0,.250,-.660);tn=np.cross(V3(1,0,0),td)
    def f(p_):
        q=[p_[i]-F(ta[i]) for i in range(3)];u=sum(q[i]*F(td[i]) for i in range(3))/.150;v=np.abs(q[0]);w=sum(q[i]*F(tn[i]) for i in range(3));k=np.clip(u,0,1);W_=.072*np.where(u<.26,.35+.65*sm(0,.26,u),np.maximum(1-np.maximum((k-.26)/.74,0)**1.25,0));d=np.maximum(np.maximum(np.abs(w)-.004-.18*np.maximum(W_-v,0),v-W_)*.8,np.maximum(-u,u-1)*.150);return [(horn(p_,tl,[.041,.035,.026,.014],10)-.0030*scl(np.arctan2(p_[0],p_[1]-.24)*.04,-p_[2],36.),'sk'),(d,'sp')]
    L.append(('=',piece(r,'TailC',f,dict(sk=Mat(lambda p_:RD(.28+.40*scl(np.arctan2(p_[0],p_[1]-.24)*.04,-p_[2],36.)),shine=.35,edge=.6),sp=Mat(lambda p_:ramp((0x8E1E20,0xE0582A,0xFFA84A,0xFFE08E))(np.clip(((p_[2]*td[2]+p_[1]*td[1])-(ta@td))/.15+.25*np.abs(p_[0])/.06,0,1)),shine=.4,edge=.8)),(-.09,.165,-.83),(.09,.36,-.48),420,.0052)))
    K_,head=both(r,L)
    for s,sd in((1,'L'),(-1,'R')):
        g=V3(s,1,1);A,E,B_=A_*g,E_*g,V3(.092,.285,-.130)*g;Q=[t*g for t in T];one=lambda a,b,t:{a:1-t,b:t};W_,Tp='Wing'+sd,'Tip'+sd
        for a,b in((0,1),(1,2)): K_.append(film(r,lambda u,v,a=a,b=b:E+((Q[a]*(1-v)+Q[b]*v)-E)*u*(1-.24*np.sin(np.pi*v)),lambda u,v:{Tp:1.},7,8,(0,-.014,-.010)))
        K_.append(film(r,lambda u,v:(E*(1-v)+A*v)*(1-u*(1-.22*np.sin(np.pi*v)))+(Q[2]*(1-v)+B_*v)*u*(1-.22*np.sin(np.pi*v)),lambda u,v:{Tp:(1-v)*(.35+.65*u),W_:(1-v)*.65*(1-u)+v*(1-u*.8),'Body':v*u*.8},7,8,(0,-.016,-.012)))
        rt=V3(s*.128,.600,.112);F_=[V3(s*.248,.694,.022),V3(s*.272,.611,-.018),V3(s*.233,.538,-.008)]
        for a,b in((0,1),(1,2)): K_.append(film(r,lambda u,v,a=a,b=b:rt+((F_[a]*(1-v)+F_[b]*v)-rt)*(.10+.84*u*(1-.26*np.sin(np.pi*v))),lambda u,v:{'Head':1.},4,4,(s*.004,0,0)))
    return K_,head
def drakeskin(r,b):
    """чешуя по гибкому телу"""
    from fur import pelt,WARM
    return pelt(r,b,.056,.50,.17,.52,WARM,calm=0.,n=9000,k=(.46,.95,1.26),under=.62,mix=.10,crease=16,piece=wyrm.scute,stray=.05,seed=3,short={'TailC':.55,'TailB':.72,'TailA':.9,'Neck1':.85},ok=lambda q,b_,u:b_!='Head' and not(b_=='Body' and u[2]>.45 and abs(q[0])<.075 and q[1]<.42) and not(b_=='Neck1' and q[1]>.45) and b_!='TailC',flow=lambda b_,q,u:V3(q[0]*.4,-.35,-1.) if b_!='Neck1' else V3(0,-1.,-.35),order=lambda q,b_:-q[2]+q[1]*.3)
# ================================================================ птицы
def plume(p,n,d,L,W,lift,c,t,k=(.55,.98,1.22),sink=.04,round_=.75,spot=None,edge=None):
    """кроющее перо: круглое, выпуклое, со стержнем. spot — тёмная стрелка на стержне, edge — свой цвет каймы"""
    from fur import FLEECE
    if FLEECE:          # мягкое перо (версия 354): длиннее и острее, кайма и тень вдвое спокойнее, свет как у тела под ним, поэтому это оперение, а не рыбья чешуя
        mx=lambda q,z:None if q is None else np.asarray(c,float)*(1-z)+np.asarray(q,float)*z;spot=mx(spot,.75);edge=mx(edge,.50);k=(1+(k[0]-1)*.45,1+(k[1]-1)*.5,1+(k[2]-1)*.5);L=L*1.22;W=W*1.02;lift=lift*.62;soft=.9
    else: soft=0.
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(np.cross(x,e));u=u if u@n>0 else -u;A=p-n*L*sink-d*L*.16;v=[];C=[];N=[];sp=c if spot is None else spot;ed=c if edge is None else edge
    for q,w,h,z,m in((0,.50,.10,k[0],0.),(.38,.98,.17,(k[0]+k[1])/2,.0),(.72,.92 if soft else 1.,.13,k[1],1.),(.95,.66 if soft else .62,.05,k[2],.6)):
        a=A+e*L*q-u*L*.10*q*q
        for s in(-1,0,1): v.append(a+x*W*w*s+u*W*h*(1-abs(s)*1.35));b=(sp if spot is not None and s==0 and q>.3 else ed if edge is not None and (s or q>.9) and q>.5 else c);C.append(hue(b,z*(.92 if s==0 and spot is None else 1.),t));N.append(unit(u+n*soft+x*s*round_+d*.18*q))
    v.append(A+e*L*(1.13 if soft else 1.06)-u*L*.12);C.append(hue(ed,k[2],t));N.append(unit(u+n*soft+d*.6));f=[]
    for i in range(3):
        for j in(0,1): a=3*i+j;f+=[[a,a+3,a+4],[a,a+4,a+1]]
    f+=[[9,12,10],[10,12,11]];q=f[0]
    if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@n<0: f=[a[::-1] for a in f]
    return v,f,[c]*len(f),[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
def talon(r,bone,e,k,col,clc,up=.05,tris=300,cell=.0040):
    """птичья лапа: цевка в щитках, три пальца вперёд, один назад, когти"""
    e=V3(*e);T=[(t,1.) for t in(-.62,0.,.62)]+[(np.pi,.72)]
    def f(p_):
        q=[(p_[i]-F(e[i]))/k for i in range(3)];w=q[1]*70*k*8;d=horn(q,[(0,up/k,-.10),(0,.5*up/k,-.03),(0,.12,0)],[.150,.125,.150],8);cl=[]
        for a,l in T: s,c=np.sin(a),np.cos(a);P=[(0,.10,0),(s*.32*l,.17,c*.32*l),(s*.66*l,.03,c*.66*l),(s*.88*l,-.02,c*.88*l)];ph=(q[0]*s+q[2]*c);d=blend(d,horn(q,P,[.115,.120,.105,.085],8)-.010*np.sin(ph*34)*(ph>.1),.05);cl.append(horn(q,[(s*.80*l,.02,c*.80*l),(s*1.02*l,.05,c*1.02*l),(s*1.20*l,-.11,c*1.20*l)],[.078,.062,.006],7))
        return [(d*k,'sk'),(low(*cl)*k,'cl')]
    return piece(r,bone,f,dict(sk=Mat(lambda p_:rc(col)*(.88+.20*np.sin((p_[2]-e[2])/k*34))[:,None],shine=.4,edge=.6),cl=Mat(clc,shine=.6)),e-[k*1.1,k*.28,k*1.1],e+[k*1.1,max(up,0)+k*.25,k*1.4],tris,cell)
def owl(r):
    """совёнок: лицевые диски лучами, брови-ушки, крючковатый клюв, крап на груди"""
    LV,DP,CR,TN=(rgb(x) for x in(0x6E68AC,0x3A3468,0xF8EEDA,0xD0B490));EC=(.077,.482,.182);ER=(.048,.050,.032);L=[];D0=(.080,.478)
    TF=[([(.016,.566,.180),(.052,.588,.176),(.094,.598,.150),(.134,.600,.112),(.166,.610,.076)],.0130),([(.022,.578,.176),(.058,.603,.164),(.098,.618,.132),(.136,.632,.092),(.166,.660,.056)],.0140),([(.080,.604,.138),(.112,.636,.102),(.134,.670,.070),(.148,.706,.046),(.154,.740,.030)],.0175),([(.102,.600,.110),(.136,.632,.076),(.158,.662,.048),(.174,.694,.026),(.184,.722,.010)],.0155)]     # брови: пряди перьев от клюва к ушкам
    def pol(q): dx,dy=q[0]-D0[0],(q[1]-D0[1])*.96;return np.hypot(dx,dy),np.arctan2(dy,dx)
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.470,.032),(.190,.157,.158));ro,a=pol(q);ray=np.abs(np.sin(a*13));d=d+.016*(1-np.clip(ro/.092,0,1)**2)*sm(.02,.08,z)-.0016*ray*sm(.045,.06,ro)*(1-sm(.088,.094,ro));rf=horn(q,[(.012,.540,.182),(.050,.566,.172),(.112,.566,.150),(.160,.520,.118),(.168,.462,.108),(.140,.402,.122),(.086,.374,.140),(.030,.382,.156),(.004,.400,.160)],[.005,.0095,.0115,.0125,.0125,.0120,.0110,.0095,.006],18)-.0058*np.abs(np.sin(a*11.))**.7+.002
        d=np.maximum(d,-egg(q,EC,ER));fz=horn(q,[(.0,.560,.176),(.0,.525,.190),(.0,.496,.196)],[.010,.017,.008],8)-.0025*np.abs(np.sin(y*150))
        tf=[]
        for P,w in TF: u_=horn(q,P,[w*.55,w,w*.86,w*.50,.0010],12);tf.append(u_)
        bw=low(*tf[:2])-.0034*np.abs(np.sin((x*.9+y)*62+z*30));b2=low(*tf[2:])-.0034*np.abs(np.sin((x*.9+y)*62+z*30))
        ed=low(ro-.106,np.maximum(x-.070,np.abs(y-.470)-.090));d=np.maximum(d+.018*sm(-.016,0,ed),ed*.8)
        return [(np.maximum(d,.045+.065*sm(.105,.150,x)-z),'fc'),(rf,'rf'),(fz,'fz'),(bw,'bw'),(b2,'b2')]
    def fcc(p_):
        q=X_(p_);ro,a=pol(q);r_=.5+.5*np.sin(a*26);c=mix(CR*1.02,TN,(sm(.050,.088,ro)*(.45+.55*r_))[:,None]);c=mix(c,rgb(0xF2B9A0),(.5*sm(.034,.012,np.hypot(q[0]-.112,(q[1]-.418)*1.3)))[:,None]);return mix(c,DP*.7,(.80*sm(ER[0]*1.62,ER[0]*1.18,ball(q,(.078,.486,.182),0))*(.25+.75*sm(.470,.500,q[1])))[:,None])
    st=lambda p_,k=60:streak((p_[0],p_[2],p_[1]),k,24)-.5
    m=dict(fc=Mat(fcc,shine=.1,edge=.3),rf=Mat(lambda p_:mix(DP*1.2,LV*1.05,np.clip(.45+.55*np.sin(pol(X_(p_))[1]*18.),0,1)[:,None]),shine=.1,edge=.7),fz=Mat(lambda p_:CR*(.95+.3*st(p_))[:,None],edge=.5),bw=Mat(lambda p_:mix(mix(TN,CR,np.clip(.5+2.4*st(p_,90),0,1)[:,None]),LV*1.1,np.clip(sm(.055,.115,np.abs(p_[0]))+.9*st(p_),0,1)[:,None]),edge=.6),b2=Mat(lambda p_:mix(LV,DP,np.clip(sm(.60,.70,p_[1])+.8*st(p_),0,1)[:,None]),edge=.6));lo,hi=(-.22,.355,-.02),(.22,.735,.225)
    L.append(('=Head',piece(r,'Head',f,m,lo,hi,2300,.0054,only=('fc','fz'))))          # венчик, брови и ушки с версии 377 собраны из перьев: plumage.face
    BK=ramp((0xFFD06A,0xF2A032,0xB4661C,0x6A3A18))
    L.append(('=',piece(r,'Head',lambda q:[(np.maximum(horn(q,[(0,.500,.176),(0,.486,.208),(0,.455,.226),(0,.424,.220),(0,.410,.212)],[.0205,.0235,.0195,.0100,.0012],12)+.0016*g_(np.abs(q[0])-.011,.002),-(ball(X_(q),(.0095,.488,.231),.0035))),'bk')],dict(bk=Mat(lambda q:BK(np.clip((.500-q[1])/.09,0,1)),shine=.6,edge=.6)),(-.035,.40,.14),(.035,.53,.26),220,.0036)))
    L.append(('=',piece(r,'Maw',lambda q:[(horn(q,[(0,.448,.170),(0,.437,.198),(0,.424,.209)],[.0165,.0130,.0020],9),'bk'),(horn(q,[(0,.454,.170),(0,.448,.197)],[.0100,.0035],6),'to')],dict(bk=Mat(0xB4661C,shine=.6,edge=.6),to=Mat(0xE0707A,shine=.5)),(-.03,.405,.14),(.03,.475,.225),130,.0034)))
    L.append(('Leg',talon(r,'LegL',(.072,.046,.050),.066,0xEFA63C,0x3A2A34,.055)))
    return both(r,L)
def owlplumes(r,b):
    """перья по телу ровными рядами внахлёст (версия 377): спинка лиловая, грудь сливочная, на голове мелкие острые, назад от лица"""
    import plumage;from fur import COOL,WARM
    lv,dp,cr,tn=(rgb(x).astype(float) for x in(0x6E68AC,0x3A3468,0xF8EEDA,0xE2CBA4));bl=lambda p:sm(1.12,.94,(abs(p[0])/.140)**2+((p[1]-.215)/.200)**2)*(p[2]>.02);mx=lambda a,b_,t:a*(1-t)+b_*t
    def body(p): w=float(sm(.25,.75,bl(p)));return (mx(lv*(1.-.14*sm(.34,.12,p[1])),mx(cr,tn,.42*sm(.34,.14,p[1])),w),WARM if w>.5 else COOL)
    def head(p): return (mx(lv*1.04,dp,.34*sm(.02,-.10,p[2])),COOL)
    face_=lambda p:p[2]>(.060 if abs(p[0])<.115 else .100) and (np.hypot(abs(p[0])-.080,(p[1]-.478)*.96)<.098 or abs(p[0])<.06 and p[1]<.555)
    return [plumage.rows(r,'Body',b,(0,.250,.0),(0,1,0),(0,0,1),(168,152,136,121,106,91,76,61,47,34),.078,.62,body,ok=lambda p,n:p[1]<.372 and abs(p[0])<.168,tip=.05,lift=.09),plumage.rows(r,'Head',b,(0,.470,.022),(0,.10,1),(0,1,0),(174,160,146,132,118,105,92,80,68,56,44),.062,.50,head,ok=lambda p,n:not face_(p) and p[1]>.372,tip=.3,lift=.13,seed=4)]
def owlwings(r,feather):
    """маховые в полоску и рулевые веером"""
    from plumage import coverts
    c,d,l,k_=0x6E68AC,0x37335F,0xF4E9D4,0x8A84C4;o=[];C_=lambda a,b,t:rgb(a).astype(float)*(1-t)+rgb(b).astype(float)*t;up=[C_(c,l,.16),C_(c,l,.06),C_(c,d,.12),C_(c,d,.22)];dn=[C_(c,l,.42),C_(c,l,.30),C_(c,l,.12)]
    for s in(-1,1):
        A='L' if s>0 else 'R';o+=coverts(r,s,('Wing'+A,.115,.370,(.350,0.),(.024,.058)),('Tip'+A,.350,.525,(.358,-.005),(.019,.044)),up,dn)
        w,t=('WingL','TipL') if s>0 else ('WingR','TipR')
        for i in range(6): u=i/5;o.append(feather(r,(s*(.13+.21*u),.340,.004),(s*(.06+.22*u),-.03,-1),(0,1,0),.185+.03*u,.033,[d,c,d,k_,d,l],w,seg=5,prof=[.7,1,1.05,1.05,.95,.55]))
        for i in range(7): u=i/6;o.append(feather(r,(s*(.35+.15*u),.354,-.004-.006*u),(s*(.34+1.45*u),0,-1+.62*u),(0,1,0),.205+.035*np.sin(u*2.6),.030,[d,c,d,k_,d,l],t,seg=5,prof=[.7,1,1.05,1.05,.92,.45]))
    for i in range(7): a=(i-3)*.26;o.append(feather(r,(.010*(i-3),.19-.004*abs(i-3),-.115),(np.sin(a),-.28,-np.cos(a)),(0,1,-.2),.205-.012*abs(i-3),.036,[d,c,d,k_,d,l],'TailF',seg=5,prof=[.55,1,1.05,1.05,.95,.55]))
    return o
# ---------- жар-птица ----------
FR=ramp((0x7E1414,0xCC2A16,0xF2601A,0xFFA52C,0xFFE07A));
def fire(r):
    """жар-птица: узкая голова с золотой щекой, хохолок из капель, глазки на хвосте, когтистые лапки"""
    L=[];EC=(.050,.626,.270);ER=(.030,.032,.024)
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.612,.232),(.075,.071,.086));d=blend(d,rod(q,(0,.590,.190),(0,.520,.170),.060,.066),.035);d=blend(d,egg(q,(.030,.594,.285),(.034,.030,.036)),.020);sc=scl(np.arctan2(x,y-.60)*.075,z-y*.6,62.)*sm(.265,.235,z);d=d-.0034*sc;d=np.maximum(d,-egg(q,EC,ER));br=horn(q,[(.018,.668,.288),(.040,.676,.274),(.062,.668,.244),(.074,.650,.206)],[.0030,.0056,.0056,.0012],9);return [(np.maximum(d,.532-y),'sk'),(br,'br')]
    def skc(p_):
        q=X_(p_);x,y,z=q;sc=scl(np.arctan2(x,y-.60)*.075,z-y*.6,62.)*sm(.265,.235,z);n=fbm(p_[0]*40,p_[1]*40,p_[2]*40,2);c=FR(.16+.34*sc+.16*n);w=sm(.034,.020,np.sqrt((x-.040)**2+((y-.588)*1.1)**2+((z-.285)*.8)**2));c=mix(c,FR(.80+.2*n),w[:,None]);return mix(c,rgb(0x5A0E10),(.45*sm(ER[0]*1.25,ER[0]*1.02,ball(q,EC,0)))[:,None])
    L.append(('=Head',piece(r,'Head',f,dict(sk=Mat(skc,shine=.2,edge=.6),br=Mat(0x9E1F14,shine=.3,edge=.6)),(-.10,.50,.09),(.10,.70,.34),1500,.0042)))
    BK=ramp((0xFFE9A0,0xFFC040,0xD0781E,0x6A2E14))
    L.append(('=',piece(r,'Head',lambda q:[(np.maximum(horn(q,[(0,.606,.286),(0,.607,.312),(0,.594,.338),(0,.570,.352),(0,.557,.350)],[.0205,.0190,.0145,.0072,.0010],12)+.0014*g_(np.abs(q[0])-.010,.002),-(ball(X_(q),(.0090,.606,.324),.0028))),'bk')],dict(bk=Mat(lambda q:BK(np.clip(.18+(.622-q[1])/.075,0,1)),shine=.6,edge=.6)),(-.035,.54,.25),(.035,.645,.38),220,.0034)))
    L.append(('=',piece(r,'Maw',lambda q:[(horn(q,[(0,.582,.284),(0,.576,.312),(0,.568,.331)],[.0145,.0105,.0014],9),'bk'),(horn(q,[(0,.592,.284),(0,.587,.324)],[.0100,.0030],6),'to')],dict(bk=Mat(0xD0781E,shine=.6,edge=.6),to=Mat(0xE0504A,shine=.5)),(-.03,.545,.25),(.03,.61,.355),130,.0034)))
    # хохолок: пять стебельков с каплями пламени
    CS=[((0,.672,.232),(0,.90,-.42),.150,.046),((.016,.668,.218),(.42,.88,-.60),.125,.040),((-.016,.668,.218),(-.42,.88,-.60),.125,.040),((.010,.660,.190),(.24,.66,-.95),.120,.036),((-.010,.660,.190),(-.24,.66,-.95),.120,.036)]
    def cres(q):
        st=[];dr=[]
        for a,d,l,w in CS: a=V3(*a);d=N_(d);b=a+d*l;m_=(a+b)/2+V3(0,.012,.014);st.append(horn(q,[tuple(a-d*.02),tuple(m_),tuple(b)],[.0052,.0034,.0028],7));e=b+N_(d+V3(0,-.10,-.28))*w*2.5;t=horn(q,[tuple(b-d*w*.35),tuple(b+(e-b)*.30),tuple(b+(e-b)*.62),tuple(e)],[.002,w*.62,w*.40,.0008],9);dr.append(t)
        return [(low(*st),'st'),(low(*dr),'dr')]
    def dc(q):
        t=np.zeros(len(q[0]));b_=np.full(len(t),1e9)
        for a,d,l,w in CS: a=V3(*a);d=N_(d);b=a+d*l;k=ball(q,tuple(b+d*w*.7),0);j=k<b_;b_[j]=k[j];t[j]=(k/w)[j]
        return mix(FR(np.full(len(t),.86)),FR(np.clip(.74-.36*np.clip(t-.6,0,1.4),0,1)),sm(.25,.85,t)[:,None])
    # хвост: глазки из колец на концах пяти перьев
    TP=[(-.07,1.),(.07,1.),(0,1.18),(-.13,.8),(.13,.8)];E_=[]
    for x,l in TP: e=V3(x*1.7,.28,-.72);dv=N_(V3(x*1.4,-.06,-1));E_.append((e,dv,.30*l,.078))
    def loc_(q,i): e,dv,l,w=E_[i];x=N_(np.cross((0,1,0),dv));n=np.cross(dv,x);r_=[q[k]-F(e[k]) for k in range(3)];D=lambda v:sum(r_[k]*F(v[k]) for k in range(3));return D(dv)/l,D(x)/w,D(n),l,w
    def one(q,i):
        u,v,n,l,w=loc_(q,i);k=np.clip(u,0,1);W_=np.maximum(np.sin(np.pi*k**.80),0)**.75*.96+.10*(u<.2);bar=.10*np.abs(np.sin(u*34+np.abs(v)*5));d=np.maximum(np.maximum(np.abs(n-.010*np.sin(u*3)-.004)-.0045-.012*np.maximum(W_-np.abs(v),0)-.006*g_(v,.08),(np.abs(v)-W_+bar)*w)*.75,np.maximum(-u-.06,u-1.02)*l);ro=np.hypot((u-.46)*l,v*w);gm=np.sqrt(np.maximum(ro-.0,0)**2+((n-.010*np.sin(u*3)-.014)*1.6)**2)-.0260;ri=np.hypot(ro-.036,(n-.010*np.sin(u*3)-.013)*1.2)-.0062;return d,gm,ri
    def tail(q): a=[one(q,i) for i in range(5)];return [(low(*[t[0] for t in a]),'fe'),(low(*[t[1] for t in a]),'gm'),(low(*[t[2] for t in a]),'ri')]
    def fc(q):
        c=np.zeros((len(q[0]),3),F);b=np.full(len(c),1e9)
        for i in range(5): u,v,n,l,w=loc_(q,i);k=np.abs(v)*w+np.abs(n)*2+np.maximum(np.abs(u-.5)-.5,0)*l;j=k<b;b[j]=k[j];z=FR(np.clip(.30+.62*np.abs(v)+.16*np.sin(u*34+np.abs(v)*5)+.25*(u>.8)*(u-.8)*5,0,1));c[j]=z[j]
        return c
    gm=glowgem(0x0E7FA0,0x3AD0E8,0xD8FFFA,.55);fm=Mat(fc,shine=.2,edge=.7);L.append(('=',piece(r,'TailC',tail,dict(fe=fm,gm=gm,ri=Mat(0xFFD24A,shine=.6,edge=.6)),(-.42,.20,-1.12),(.42,.34,-.66),1500,.0058)))
    L.append(('Leg',talon(r,'LegL',(.055,.165,-.085),.046,0xFFC24A,0x5A2618,.070,tris=260,cell=.0032)))
    return both(r,L)
def fireplumes(r,b,head):
    """перья рядами внахлёст (версия 378): грудь золотая, к хвосту киноварь; голова в мелких перьях назад от клюва, золотая щека с бахромой, над глазами золотые брови"""
    import plumage as P,trimesh;from fur import WARM,fleece
    F_=lambda t:np.asarray(FR(np.array([float(np.clip(t,0,1))]))[0],float);rng=np.random.default_rng(8)
    body=lambda p:(F_(.24+.36*sm(-.04,.15,p[2])*sm(.45,.28,p[1])+.10*sm(-.10,-.24,p[2])+.03*np.sin(p[2]*90)),WARM)
    neck=lambda p:(F_(.24+.36*sm(.10,.22,p[2])*sm(.56,.44,p[1])+.03*np.sin(p[1]*120)),WARM)
    hd=lambda p:(F_(.17+.14*sm(.58,.52,p[1])+.03*rng.random()),WARM)
    o=[P.rows(r,'Body',b,(0,.35,-.01),(0,.25,1),(0,1,0),(172,164,155,146,136,126,115,104,92,80,68,56,44,32,21,11),.066,.56,body,rad=.15,ok=lambda p,n:abs(p[0])<.122 and p[2]>-.235,tip=.2,lift=.12,gap=.74,seed=3),
       P.rows(r,'Neck1',b,(0,.462,.158),(0,.92,.38),(0,0,1),(128,112,96,80,66,54,43,33),.052,.56,neck,rad=.085,ok=lambda p,n:p[1]>.405 and p[2]>.055,tip=.25,lift=.13,gap=.72,seed=5)]
    fc=lambda p:p[2]>.250 and p[1]>.565 or p[2]>.285 or np.hypot(abs(p[0])-.052,0)<.05 and np.hypot(p[1]-.626,(p[2]-.272)*.9)<.040
    o.append(P.rows(r,'Head',M.join([head,b]),(0,.606,.225),(0,-.10,1),(0,1,0),(172,158,144,130,117,104,92,80,69,58),.036,.56,hd,rad=.082,ok=lambda p,n:not fc(p) and p[1]>.535,tip=.35,lift=.14,gap=.72,seed=6))
    Q=[];t=trimesh.Trimesh(head.v,head.f,process=False)
    def at(p,c=(0,.606,.225)):
        c=np.array(c,float);u=np.array(p,float)-c;u/=np.linalg.norm(u);h,_,_=t.ray.intersects_location([c],[u]);return (h[np.linalg.norm(h-c,axis=1).argmax()] if len(h) else np.array(p,float)),u
    for i in range(9):          # золотая щека расходится назад и вниз
        a_=-2.5+2.3*i/8
        for k_,(R_,L_) in enumerate(((.026,.034),(.014,.030))): p,n=at((.046+.1*0+np.cos(a_)*-R_*.4,.590+np.sin(a_)*R_*.5-.002,.282-.012*(1-k_)-np.cos(a_)*0-.016*(i<7)));d=np.array([.55,np.sin(a_)*.75-.1,-.95]);Q.append(fleece(p,n,d+rng.normal(size=3)*.08,L_,L_*.42,.16,F_(.60+.08*rng.random()),WARM,(.90,1.,1.12),sink=.02,even=.4,tip=.5))
    for i in range(6): u=i/5;p,n=at((.020+.050*u,.664+.012*np.sin(u*2.6),.292-.075*u));Q.append(fleece(p+n*.003,n+np.array([0,.2,.3]),np.array([.65,.38-.15*u,-.80])+rng.normal(size=3)*.06,.046+.014*u,.016,.20,F_(.66-.16*u),WARM,(.86,1.,1.12),sink=.02,even=.35,tip=.6))
    lit=lambda m_,e:(setattr(m_,'em',np.full(len(m_.f),e)),m_)[1]          # перо светится само: ночью и в тени жар-птица не гаснет
    o=[lit(m_,.46) for m_ in o];m=lit(P.bunch(r,'Head',Q),.62);from fur import twin;v=twin(m,r,'Head');v.calm=0.;v.cast=True;o+=[m,lit(v,.62)]
    A=[];G=[F_(t_) for t_ in(.16,.28,.44,.62,.80)]          # хохолок: языки пламени от киновари к золоту, самый высокий посередине
    for i,(x,y,z,d,l,w_) in enumerate(((0,.655,.236,(0,1.,-.42),.185,.030),(.018,.653,.228,(.36,1.,-.52),.150,.027),(-.018,.653,.228,(-.36,1.,-.52),.150,.027),(.010,.655,.204,(.20,.86,-.90),.165,.028),(-.010,.655,.204,(-.20,.86,-.90),.165,.028),(.034,.646,.214,(.80,.80,-.62),.110,.023),(-.034,.646,.214,(-.80,.80,-.62),.110,.023),(.0,.652,.186,(0,.55,-1.2),.150,.027),(.012,.660,.246,(.25,1.,-.15),.088,.019),(-.012,.660,.246,(-.25,1.,-.15),.088,.019))):
        for nn in((d[0]*.3,.35,1.),(1. if x>=0 else -1.,.1,.45)): A.append(P.blade(np.array((x,y,z-.004*(nn[2]<1))),P.unit(np.array(nn)),np.array(d,float),l*(1 if nn[2]==1. else .86),w_,G[2],WARM,seed=i,back=.9,bend=-.22 if nn[2]==1. else .05,grad=G,k=(.92,1.,1.10)))
    o.append(lit(P.bunch(r,'Head',A),.70))
    for s in(-1,1):
        g='L' if s>0 else 'R';up=[F_(.20),F_(.24),F_(.30),F_(.40)];dn=[F_(.44),F_(.38),F_(.34)];o+=[lit(m_,.46) for m_ in P.coverts(r,s,('Wing'+g,.085,.350,(.421,.036),(.029,.046)),('Mid'+g,.335,.620,(.430,.022),(.020,.032)),up,dn,WARM,z=.86)]
    return o
def firewings(r,feather):
    """маховые: от киновари к белому золоту, концы горят; рулевые к глазкам"""
    o=[];re,o1,y,w,dk=0xC42A18,0xFF7A1E,0xFFC63A,0xFFF2B8,0x8E1A14
    for s,b in((1,'L'),(-1,'R')):
        W,Mi,T='Wing'+b,'Mid'+b,'Tip'+b
        for row,(L0,w0,c3,dy,em_) in enumerate(((.335,.043,[dk,re,o1,y,w],0,[0,0,.15,.5,.9]),(.205,.040,[dk,re,o1,y],.013,[0,0,0,.25]))):
            for i in range(5): u=i/4;o.append(feather(r,(s*(.09+.23*u),.412+dy,.02),(s*(.08+.12*u),-.02,-1),(0,1,0),L0,w0,c3,W,em=em_,seg=5,prof=[.7,1,1.05,1,.85,.1]))
            for i in range(5): u=i/4;o.append(feather(r,(s*(.36+.23*u),.427+dy,.015-.02*u),(s*(.22+.30*u),0,-1),(0,1,0),L0*(1.06+.05*u),w0,c3,Mi,em=em_,seg=5,prof=[.7,1,1.05,1,.85,.1]))
            for i in range(5 if row==0 else 3): u=i/4;o.append(feather(r,(s*(.61+.11*u),.427+dy,-.02-.03*u),(s*(.50+1.55*u),0,-1+.55*u),(0,1,0),L0*(1.12-.08*u),w0*.85,c3,T,em=em_,seg=5,prof=[.7,1,1.05,1,.8,.05]))
    for x in(-.07,.07,0,-.13,.13):
        P=[V3(x*.4,.33,-.20),V3(x,.31,-.44),V3(x*1.7,.28,-.74)]
        for a,c,bn,ww in((P[0],P[1],'TailA',.024),(P[1],P[2],'TailB',.026)): d=c-a;o.append(feather(r,a,d,(0,1,0),np.linalg.norm(d)*1.05,ww,[re,o1,re,o1],bn,em=.10,seg=3,prof=[.9,1,.8]))
    return o
# ================================================================ костяной пёс
def mosol(r):
    """щенок-скелет: большой череп со скулами, рёбра и позвонки по отдельности, внутри и на хвосте зелёный огонёк"""
    L=[];SK,HD=(.073,.668,.420),(.0,.620,.545);CL=ramp((0x4E3E34,0xA88E6A,0xE6D6B4,0xFFF8E8));q_=lambda n:V3(*r.pos[r.i(n)]);y0=lambda z:.572-.03*(z-.38)
    def bone(at=None,k=1.):
        def c(p_): n=fbm(p_[0]*24,p_[1]*24,p_[2]*24,3);s=streak((p_[0],p_[2],p_[1]),70,26);return CL(np.clip(.52+.62*(n-.42)+.22*(s-.5),0,1)*k)
        return Mat(c,shine=.15,edge=.85,rise=lambda p_:.0022*fbm(p_[0]*60,p_[1]*60,p_[2]*60,2))
    def soul(lit=.92):
        m=Mat(lambda p_:mix(rgb(0x18A868),rgb(0xB8FFD0),sm(.35,.62,fbm(p_[0]*26,p_[1]*18,p_[2]*26,2))[:,None]),shine=.1,edge=0.);m.lit=lit;return m
    B_=bone();D_=Mat(0x2A2226)
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.655,.285),(.158,.140,.150));d=blend(d,rod((x,(y-.603)/.90,z),(0,.012,.365),(0,-.010,.512),.088,.056)*.90,.040);d=blend(d,egg(q,(.066,.716,.388),(.044,.026,.036)),.022);d=blend(d,egg(q,(.026,.586,.512),(.034,.026,.040)),.016)
        zy=horn(q,[(.066,.606,.442),(.112,.606,.398),(.146,.622,.340),(.150,.640,.270)],[.0170,.0180,.0165,.0150],10);d=blend(d,zy,.012);d=np.maximum(d,-egg(q,(.128,.655,.318),(.030,.026,.046)));d=np.maximum(d,-egg(q,SK,(.054,.053,.062)))
        no=low(egg(q,(.0125,.622,.560),(.0140,.0170,.030)),egg(q,(0,.606,.566),(.0110,.0110,.024)));d=np.maximum(d,-no);d=np.maximum(d,np.where(z>.365,y0(z)-y,-1.))
        cr=horn(p_,[(-.030,.792,.350),(-.044,.782,.372),(-.036,.766,.392),(-.052,.748,.404),(-.046,.728,.414)],[.0060,.0052,.0046,.0036,.0012],12);cr=low(cr,horn(p_,[(-.036,.766,.392),(-.020,.756,.402),(-.014,.744,.410)],[.0040,.0030,.0008],7));d=np.maximum(d,-cr)
        d=np.maximum(d,-horn(q,[(.0,.798,.30),(.0,.806,.24),(.0,.780,.16)],[.0024,.0026,.002],8));te=low(*[horn(q,[(a,y0(z_)+.010,z_),(a+.001,y0(z_)-l*.5,z_+.003),(a-.001,y0(z_)-l,z_+.001)],[w,w*.85,.0012],5) for a,z_,l,w in((.012,.556,.014,.0072),(.030,.545,.032,.0098),(.046,.515,.013,.0074),(.054,.488,.016,.0084),(.062,.458,.017,.0092),(.068,.428,.014,.0084))])
        return [(d,'bo'),(te,'te'),(np.maximum(egg(q,(SK[0]*.98,SK[1],SK[2]-.030),(.050,.050,.040)),z-.400),'pit')]
    pt=Mat(0x123A2C);pt.lit=.30;m=dict(bo=B_,te=Mat(0xFFF8E4,shine=.6),pit=pt);lo,hi=(-.18,.505,.115),(.18,.815,.60);L.append(('=Head',piece(r,'Head',f,m,lo,hi,2700,.0060)))
    def f(p_):
        q=X_(p_);x,y,z=q;jl=horn(q,[(.018,.541,.530),(.040,.540,.470),(.062,.545,.400),(.082,.562,.340),(.094,.600,.300)],[.0165,.0185,.0190,.0190,.0125],14);jl=blend(jl,egg(q,(0,.540,.528),(.024,.017,.020)),.010);te=low(*[horn(q,[(a,.546,z_),(a+.001,.546+l*.55,z_+.004),(a,.546+l,z_+.002)],[w,w*.85,.0012],5) for a,z_,l,w in((.010,.540,.018,.0066),(.026,.532,.036,.0092),(.043,.490,.022,.0078),(.053,.452,.024,.0084),(.062,.415,.020,.0080))]);to=horn(q,[(0,.552,.40),(0,.560,.47),(0,.556,.53),(0,.538,.563)],[.020,.023,.021,.011],9)+.0020*g_(x,.0035);return [(jl,'bo'),(te,'te'),(to,'so')]
    L.append(('=Maw',piece(r,'Maw',f,dict(bo=bone(k=.93),te=m['te'],so=soul(.55)),(-.12,.51,.27),(.12,.63,.59),820,.0050)))
    # уши: тонкие костяные раковины, одно надломлено
    ear=lambda sd,s,T,b,cut_:piece(r,'Ear1'+sd,lambda p_:(lambda e:[(np.maximum(e[0][0],cut_(p_)) if cut_ else e[0][0],'bo')])(earf(p_,s,T,b)),dict(bo=bone(k=.97)),V3(min(s*.05,T[0])-.05,.70,.19),V3(max(s*.05,T[0])+.05,T[1]+.03,.36),300,.0050)
    def earf(p_,s,T,b):
        B=V3(s*.092,.735,.285);T=V3(*T);d=T-B;l=np.linalg.norm(d);u=np.clip(sum((p_[i]-F(B[i]))*F(d[i]) for i in range(3))/F(l*l),0,1);c=F(B[2])+F(d[2])*u;q=(p_[0],p_[1],c+(p_[2]-c)/.42);P=[tuple(B),tuple(B+d*.35+V3(*b)),tuple(B+d*.70+V3(*b)),tuple(T)];o=horn(q,P,[.046,.050,.033,.004],10)*.6;h=horn((q[0],q[1],q[2]-.050),P,[.036,.040,.025,.002],10)*.6;return [(np.maximum(o,-h),'bo')]
    L.append(('=',ear('.L',1,(.152,.905,.240),(.006,0,0),None)));L.append(('=',ear('.R',-1,(-.182,.850,.236),(-.012,.010,0),lambda p_:-(np.hypot(p_[0]+.168,p_[1]-.858)-.020))))
    # позвоночник и рёбра: каждый кусок на своей кости
    V_=[]
    for i in range(8): u=i/7;z=.17-.46*u;V_.append((V3(0,.452-.035*u+.018*np.sin(u*3),z),'Torso2' if u<.35 else 'Torso' if u<.65 else 'Back'))
    def vert(q,c,k=1.):
        x,y,z=abs(q[0]),q[1]-F(c[1]),q[2]-F(c[2]);b=rod((x,y,z),(0,0,-.017*k),(0,0,.017*k),.024*k);b=np.maximum(b,-(ring((x,y,z),(0,0,0),.030*k,.0075*k,2)));sp=horn((x*1.6,y,z),[(0,.010*k,.004*k),(0,.040*k,-.006*k),(0,.066*k,-.022*k)],[.017*k,.012*k,.007*k],6)*.75;tr=horn((x,y,z),[(.012*k,.004*k,0),(.036*k,.010*k,-.004*k),(.050*k,.006*k,-.012*k)],[.012*k,.0085*k,.006*k],6);return low(blend(b,sp,.008*k),tr)
    RB=[(.125,'Torso2',.108),(.062,'Torso2',.120),(-.004,'Torso',.118),(-.070,'Torso',.104)]
    def ribs(q,n):
        o=[]
        for z0,bn,w in RB:
            if bn!=n: continue
            a=np.linspace(0,1,7);P=[(w*np.sin(np.pi*(.05+.83*t)),.458-.196*t-.016*np.sin(np.pi*t),z0-.034*np.sin(np.pi*t)+.018*t) for t in a];o.append(horn((np.abs(q[0]),q[1],z0-.01+(q[2]-z0+.01)/1.5),P,[.0110,.0125,.0130,.0125,.0120,.0125,.0140],16))
        return low(*o)
    for n,a,b,t in(('Torso2',V3(-.16,.22,.0),V3(.16,.55,.215),1500),('Torso',V3(-.16,.22,-.17),V3(.16,.55,.06),1400)):
        vs=[c for c,bn in V_ if bn==n]
        def f(q,n=n,vs=vs):
            d=low(*[vert(q,c) for c in vs],ribs(q,n));d=low(d,rod((q[0]/1.3,q[1],q[2]),(0,.262,.130 if n=='Torso2' else .030),(0,.258,.045 if n=='Torso2' else -.040),.0165,.0145));return [(d,'bo')]
        L.append(('=',piece(r,n,f,dict(bo=B_),a,b,t,.0052)))
    def f(q):
        x,y,z=X_(q);d=low(*[vert(q,c) for c,bn in V_ if bn=='Back']);il=blend(egg((x-.55*(z+.20)*0,y,z),(.052,.425,-.205),(.017,.052,.060)),rod((x,y,z),(.060,.385,-.190),(.078,.335,-.190),.026,.030),.02);il=blend(il,horn((x,y,z),[(.072,.335,-.205),(.052,.330,-.265),(.020,.350,-.285)],[.022,.016,.012],8),.012);il=np.maximum(il,-egg((x,y,z),(.066,.350,-.240),(.05,.014,.018)));return [(low(d,il),'bo')]
    L.append(('=',piece(r,'Back',f,dict(bo=B_),(-.13,.27,-.34),(.13,.54,-.08),1100,.0052)))
    # огонёк под рёбрами
    fl=lambda q,c,k:low(*[horn(q,[tuple(V3(*c)+V3(*a)*k) for a in P],[w*k for w in W],9) for P,W in(([(0,-.030,0),(.004,.006,.004),(-.010,.040,-.004),(.004,.078,-.016)],[.026,.032,.018,.001]),([(.012,-.026,.002),(.030,.004,0),(.026,.036,-.006)],[.020,.017,.001]),([(-.012,-.026,-.002),(-.030,.0,.004),(-.034,.044,-.008)],[.020,.018,.001]))])
    L.append(('=',piece(r,'Torso',lambda q:[(fl(q,(0,.352,.030),1.05),'so')],dict(so=soul(.95)),(-.07,.29,-.03),(.07,.46,.10),260,.0050)))
    # хвост
    TL=[(V3(0,.424,-.305),'Tail1',.92),(V3(0,.466,-.362),'Tail1',.84),(V3(0,.522,-.410),'Tail4',.76),(V3(0,.584,-.440),'Tail4',.68),(V3(0,.645,-.452),'Tail6',.60)]
    for n in('Tail1','Tail4','Tail6'):
        c_=[(c,k,TL[min(i+1,4)][0]-TL[max(i-1,0)][0]) for i,(c,b,k) in enumerate(TL) if b==n]
        def f(q,c_=c_,n=n):
            o=[]
            for c,k,d in c_: d=N_(d);u=np.cross(V3(1,0,0),d);u=u if u[2]<0 else -u;w=[q[i]-F(c[i]) for i in range(3)];D=lambda v:sum(w[i]*F(v[i]) for i in range(3));o.append(vert((q[0],D(u)+F(c[1]),D(d)+F(c[2])),c,k*.92))
            a=[(low(*o),'bo')]
            if n=='Tail6': a.append((fl(q,(0,.712,-.452),1.15),'so'))
            return a
        a=np.min([c for c,_,_ in c_],0);b=np.max([c for c,_,_ in c_],0);L.append(('=',piece(r,n,f,dict(bo=B_,so=soul(.95)),a-[.07,.06,.09],b+[.07,.20 if n=='Tail6' else .06,.07],620 if n=='Tail6' else 420,.0048)))
    # лапы: лопатка, трубчатые кости с головками, пальцы по косточкам
    def tb(P,w,k=1.):
        """трубчатая кость: тонкая середина, на концах по две головки"""
        A,E=V3(*P[0]),V3(*P[-1]);d=N_(E-A)
        def f(q): x=horn(q,[tuple(a) for a in P],[w*1.05,w*.80,w*.74,w*.80,w*1.05],10) if len(P)>2 else rod(q,tuple(A),tuple(E),w*.8);return blend(x,low(*[egg(q,tuple(c+V3(s*w*.62,0,0)),(w*.92,w*1.15,w*1.15)) for c in(A,E) for s in(-1,1)]),w*.55)
        return f
    way=lambda a,b,m=(0,0,0):[a+(b-a)*t+V3(*m)*np.sin(np.pi*t) for t in(0,.28,.5,.72,1)]
    su,sl,sf=q_('FrontUpperLeg.L'),q_('FrontLowerLeg.L'),q_('FF.L');bl,bu,bo,bf=q_('BackLeg.L'),q_('BackUpperLeg.L'),q_('BackLowerLeg.L'),q_('FFB.L')
    def part(n,f,a,b,t,cell=.0050): a=np.min(a,0);b=np.max(b,0);L.append((n,piece(r,n+'.L',f,dict(bo=B_),a-.045,b+.045,t,cell)))
    g=tb(way(su+[0,.0,0],sl+[0,.004,0],(0,0,-.006)),.020);sc=lambda q:blend(egg((q[0]-F(.4)*(F(.40)-q[1]),q[1],q[2]-F(.5)*(q[1]-F(.36))),(.074,.372,.135),(.012,.066,.040)),egg(q,tuple(su+V3(0,.012,0)),(.024,.024,.026)),.016);part('FrontUpperLeg',lambda q:[(low(g(q),sc(q)),'bo')],[su,sl],[su+V3(0,.10,.03),sl],520)
    h_=[tb(way(sl,sf+V3(0,.020,0),(0,0,.006)),.0165),tb(way(sl+V3(.012,-.02,-.014),sf+V3(.008,.028,-.012),(0,0,-.004)),.0085)];part('FrontLowerLeg',lambda q:[(low(*[a(q) for a in h_]),'bo')],[sl,sf],[sl,sf],420)
    k1=tb(way(bl,bu,(0,0,.008)),.023);k2=tb(way(bu,bo,(0,0,0)),.0185);k3=tb(way(bo,bf+V3(0,.018,0),(0,0,-.004)),.0155);part('BackLeg',lambda q:[(k1(q),'bo')],[bl,bu],[bl,bu],360);part('BackUpperLeg',lambda q:[(low(k2(q),egg(q,tuple(bu+V3(0,.0,.022)),(.015,.019,.012))),'bo')],[bu,bo],[bu,bo],400);part('BackLowerLeg',lambda q:[(blend(k3(q),egg(q,tuple(bo+V3(0,.012,-.020)),(.013,.022,.016)),.01),'bo')],[bo,bf],[bo,bf],360)
    for n,e in(('FF',sf),('FFB',bf)):
        def f(q,e=e):
            o=[egg(q,tuple(e+V3(0,.004,-.002)),(.030,.024,.026))];cl=[]
            for t in(-1.,-.33,.33,1.):
                x=.024*t;z=.012-.006*abs(t);A=[e+V3(x*.7,.004,.010),e+V3(x*1.15,.002,.034+z),e+V3(x*1.35,-.014,.058+z)];o+=[rod(q,tuple(A[0]),tuple(A[1]),.0095,.0105),rod(q,tuple(A[1]+V3(0,0,.004)),tuple(A[2]),.0105,.0095)];cl.append(claw(q,A[2]+V3(0,-.002,.004),(t*.2,-.25,1),.026,.0075))
            return [(low(*o),'bo'),(low(*cl),'cl')]
        L.append((n,piece(r,n+'.L',f,dict(bo=B_,cl=Mat(0x5A4A44,shine=.5)),e-[.06,.036,.045],e+[.06,.05,.125],560,.0046)))
    return both(r,L)
