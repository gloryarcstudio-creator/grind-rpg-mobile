"""Четыре черепахи, отлитые по формулам (shelled.py зовёт их отсюда): каменная с садом, песчаная с пирамидами, лавовая с вулканом, костяная с погостом.
Панцирь общий: купол, разбитый на тринадцать щитков, и кольцо краевых; у каждой свой рельеф щитка. Голова, шея, лапы и хвост в чешуе."""
from critters import *
from critters import bone_,soul_
from colossi import tree
from ursine import toadstool
from sculpt import M,wrow
W0,H0,L0,Y0_,Z0_=.47,.33,.575,.37,-.02
from shelled import dome,BZ,MID,ANG
def seeds(F_):
    """середины щитков: пять по хребту, по четыре с боков"""
    P=[F_(0,m) for m in MID]
    for i in range(4): a=np.radians((ANG[i]+ANG[i+1])/2);y=(MID[i]+MID[i+1])/2;x=(.27+.82*np.sin(a))/2+.02;P+=[F_(x,y*.5+.82*np.cos(a)*.5),F_(-x,y*.5+.82*np.cos(a)*.5)]
    return P
class Poly(Cells):
    """то же, но край — точное расстояние до ближайшего шва: ступени выходят прямыми"""
    def __call__(s,p):
        D=[(p[0]-c[0])**2+(p[1]-c[1])**2+(p[2]-c[2])**2 for c in s.P];a=np.full(np.shape(p[0]),9.,F);i=np.zeros(np.shape(p[0]),np.int32)
        for k,d in enumerate(D): w=d<a;i=np.where(w,k,i);a=np.where(w,d,a)
        c=s.P[i];e=np.full(np.shape(a),9.,F)
        for k,d in enumerate(D): l=np.sqrt(((c-s.P[k])**2).sum(-1));e=np.minimum(e,np.where(i==k,9.,(d-a)/np.maximum(2*l,1e-3)))
        return e.astype(F),i
class Shell:
    """купол со щитками: d — до купола, e — до шва, i — номер щитка; край — кольцо из n щитков"""
    def __init__(s,W=W0,H=H0,L=L0,n=22,low_=.452): s.W,s.H,s.L,s.n,s.y=W,H,L,n,low_;s.F=dome(H,W,L);s.C=Poly(seeds(s.F))
    def top(s,p):
        d=egg(p,(0,Y0_,Z0_),(s.W,s.H,s.L));e,i=s.C(p);return d,np.minimum(e,(p[1]-F(s.y))*F(1.05)),i
    def rim(s,p,h=.024,w=.016):
        """краевые щитки: пояс чуть шире купола; e — до их швов, j — номер"""
        a=np.arctan2(p[0]/F(s.W),(p[2]-F(Z0_))/F(s.L))/F(2*np.pi/s.n);j=np.floor(a);e=(.5-np.abs(a-j-.5))*F(.148);d=egg(p,(0,Y0_-.005,Z0_),(s.W+.032,.36,s.L+.034));e=np.minimum(e,F(.072)-np.abs(p[1]-F(Y0_-.004)));return smax(d-h*sm(0.,w,e)+h*.6,np.abs(p[1]-F(Y0_-.004))-F(.074),.02),e,np.mod(j,s.n).astype(int)
def plated(col,wear=.35,dark=.45):
    """чешуйчатая шкура: col(p) — (цвет, доля чешуи от 0 в шве до 1)"""
    def c(p): q,t=col(p);return q*(dark+(1-dark)*sm(.0,.45,t)+wear*g_(t-.75,.28))[:,None]
    return Mat(c,shine=.35,edge=.6)
def hide(c1,c2,seed=0.): a,b=rgb(c1),rgb(c2);return lambda p:mix(a,b,np.clip(1.5*fbm(p[0]*7+seed,p[1]*7,p[2]*7,3)-.25,0,1)[:,None])
def flesh(r,skin,skin2,nail,beak,horn_=None,low_=None):
    """всё, что выглядывает из панциря. Первым идёт голова — на неё садятся глаза"""
    L=[];SK=hide(skin,skin2);g=np.random.default_rng(3);U=[]
    for i in range(34): y=1-1.5*(i+.5)/34;a=i*2.39996;q=np.sqrt(max(0,1-y*y));U.append((q*np.cos(a)*.140,.455+y*.116,.700+q*np.sin(a)*.160))
    U=[u for u in U if u[2]<.86 and abs(u[0])>.0];C=Cells(U+[(-x,y,z) for x,y,z in U]);yl=lambda z:.417-.05*(z-.80)
    def rel(q): e,i=C(q);return sm(0,.012,e)*sm(.90,.84,q[2]),i
    def f(p_):
        q=X_(p_);x,y,z=q;d=blend(egg(q,(0,.462,.695),(.132,.108,.152)),egg(q,(0,.425,.800),(.103,.072,.095)),.05);d=blend(d,egg(q,(.082,.428,.735),(.058,.050,.070)),.04);t,_=rel(p_);d=d-.0095*t+.004;d=np.maximum(d,np.where(z>.70,yl(z)-y,-1.));d=np.maximum(d,-egg(q,(.112,.490,.782),(.047,.043,.044)))
        br=horn(q,[(.050,.545,.835),(.092,.548,.800),(.132,.532,.745),(.142,.512,.690)],[.012,.024,.024,.008],9);bk=horn(q,[(0,.468,.835),(0,.460,.888),(0,.424,.914),(0,.384,.906)],[.056,.042,.027,.0020],10);bk=np.maximum(bk,-ball(q,(.019,.478,.908),.0085));li=horn(q,[(.030,.424,.915),(.066,.420,.880),(.094,.424,.820),(.110,.434,.745)],[.014,.013,.012,.003],9);o=[(d,'sk'),(br,'br'),(low(bk,li),'bk')]
        if horn_: o.append((low(horn(q,[(.092,.530,.650),(.148,.585,.585),(.176,.625,.490)],[.038,.027,.0015],8),horn(q,[(.040,.560,.660),(.060,.605,.610),(.070,.625,.560)],[.026,.018,.0015],7)),'ho'))
        return o
    HM=Mat(lambda p:mix(rgb(nail)*.62,rgb(nail)*1.05,sm(.52,.61,p[1])[:,None]),shine=.5,edge=.6);m=dict(sk=plated(lambda p:(SK(p),rel(p)[0])),br=Mat(SK_dark(SK,.78),shine=.35,edge=.8),bk=Mat(cloudy(beak,beak,20),shine=.5,edge=.8),ho=HM);L.append(('=Head',big(r,'Head',f,m,(-.22,.33,.50),(.22,.66,.97),2300,.0090)))
    def j(p_): q=X_(p_);x,y,z=q;d=blend(egg(q,(0,.405,.755),(.098,.050,.120)),egg(q,(0,.395,.840),(.066,.036,.055)),.03);d=np.maximum(d,y-yl(z)+.012);to=egg(q,(0,.408,.800),(.050,.014,.085));b=horn(q,[(0,.400,.880),(0,.405,.915)],[.030,.006],5);return [(np.maximum(d,-egg(q,(0,.425,.80),(.062,.026,.085))),'sk'),(to,'to'),(b,'bk')]
    L.append(('=',big(r,'Maw',j,dict(sk=Mat(lambda p:SK(p)*1.12,shine=.3,edge=.5),to=Mat(0xD8706A,shine=.6),bk=m['bk']),(-.12,.32,.62),(.12,.44,.95),420,.0100)))
    # шея в складках
    def f(q): t=np.clip((q[2]-.34)/.30,0,1);d=horn(q,[(0,.300,.33),(0,.335,.44),(0,.395,.54),(0,.440,.64)],[.128,.128,.118,.104],10);w=(q[2]*.8+q[1]*.6)*17;return [(d-.014*np.abs(np.sin(w))**.6+.010,'sk')]
    L.append(('=',big(r,'Neck1',f,dict(sk=plated(lambda p:(SK(p),np.abs(np.sin((p[2]*.8+p[1]*.6)*17))))),(-.17,.14,.28),(.17,.58,.70),620,.0130)))
    # лапы: чешуя внахлёст, крупнее спереди; когти
    for n,z,b in(('LegF',.32,.03),('LegB',-.33,-.02)):
        A=(.315,.300,z);B=(.425,.075,z+b)
        def sc(q,A=A,B=B): t=(A[1]-q[1])/(A[1]-B[1]);cx=A[0]+(B[0]-A[0])*t;cz=A[2]+(B[2]-A[2])*t;return scl(np.arctan2(q[0]-cx,q[2]-cz)*.105,-q[1]+.02,8.8)
        def f(q,A=A,B=B,z=z,b=b):
            d=horn(q,[A,((A[0]+B[0])/2+.02,.19,z+b*.6),B],[.120,.112,.092],9);d=blend(d,egg(q,(.432,.052,z+b+.020),(.108,.054,.122)),.03);d=d-.026*sc(q)**1.3+.010;cl=[]
            for t in(-.066,0.,.066): cl.append(horn(q,[(.432+t,.048,z+b+.105),(.432+t*1.1,.046,z+b+.150),(.432+t*1.2,.008,z+b+.190)],[.031,.026,.0015],7))
            return [(np.maximum(d,-q[1]),'sk'),(low(*cl),'cl')]
        L.append((n,big(r,n+'L',f,dict(sk=plated(lambda p,sc=sc:(SK(p),sc(p))),cl=Mat(cloudy(nail,nail,20),shine=.5,edge=.7)),(.18,-.01,z-.17),(.57,.42,z+.25),900,.0120)))
    T=[(0,.275,-.48),(0,.225,-.60),(0,.170,-.71),(0,.140,-.82)];ts=lambda q:scl(np.arctan2(q[0],q[1]-.21-.35*(q[2]+.63))*.06,-q[2],17.);L.append(('=',big(r,'TailA',lambda q:[(horn(q,T,[.084,.062,.040,.003],10)-.013*ts(q)+.006,'sk')],dict(sk=plated(lambda p:(SK(p),ts(p)))),(-.11,.09,-.86),(.11,.38,-.40),420,.0115)))
    return L
def SK_dark(f,k): return lambda p:f(p)*k
def pour_(r,L):
    R_=pour([i for _,i in L]);return list(R_)+[mirror(r,m,b+'R') for (b,_),m in zip(L,R_) if b[0]!='='],R_[0]
def eyes(r,head,iris,lid,glow=0.):
    from maw import gaze
    return gaze(r,head,(.112,.490,.782),.043,iris,out=44,up=6,glow=glow,lid=lid,frown=12,open_=38,pupil=(15,28))
def garden(r):
    """каменная черепаха: щитки с годовыми кольцами, на спине мох, деревце, грибы, камень с янтарём и цветы"""
    import shelled
    S=Shell();g=np.random.default_rng(51);tt=g.uniform(.84,1.14,13).astype(F);mossy=np.isin(np.arange(13),(1,2,9))
    def rings(e): k=np.clip(e/.040,0,2.9);f=k-np.floor(k);return .036*sm(0,.018,e)+.018*(np.floor(k)+sm(.0,.26,f))-.008*g_(f-.02,.10)*(k>.9)
    def sh(q,y=0.):
        if y: q=(q[0],q[1]-F(y),q[2])
        d,e,i=S.top(q);return np.maximum(d-rings(e)+.020-.006*(fbm(q[0]*16,q[1]*16,q[2]*16,2)-.5),F(.36)-q[1]),e,i
    def f(q):
        d,e,i=sh(q);rd,_,_=S.rim(q);mo=moss(lambda y:sh(q,y)[0],q,8,.70,.036);md=sh(q)[0]-.026-.020*(fbm(q[0]*20,q[1]*20,q[2]*20,2)-.5);dd=np.full_like(d,-1.);dd=np.where(mossy[i],-1.,(.10-e)*1.);mo=low(mo,np.maximum(md,np.where(mossy[i],.010-e,.05)));return [(d,'ro'),(rd,'ri'),(mo,'mo')]
    ro=shadow(rockmat(0x8696AC,0x66768E,0xAEBCCE,None,4,tilt=.15,lichen=.5),lambda p:(lambda d,e,i:tt[i]*(.50+.50*sm(0,.016,e))*(1-.24*g_(np.mod(np.clip(e/.040,0,2.9),1.),.16)*(e>.030)))(*S.top(p)));ri=shadow(rockmat(0x7686A0,0x586880,0xA4B2C6,None,6,tilt=.3,lichen=.4),lambda p:(lambda d,e,j:(.86+.10*(j%3))*(.50+.50*sm(0,.012,e)))(*S.rim(p)))
    L=flesh(r,0x7F9152,0x566A38,0xE4DABC,0x4E4A38);L.append(('=',big(r,'Body',f,dict(ro=ro,ri=ri,mo=mossmat()),(-.58,.25,-.68),(.58,.78,.64),6200,.0130)))
    f_=S.F;am=glowgem(0xD8720A,0xFFB52E,0xFFF0A8,.70);cr=[]
    for p,q,l,w in((.30,-.34,.16,.040),(.40,-.24,.11,.030),(-.42,.32,.14,.038),(-.34,.42,.10,.028)): x=f_(p,q,.02);d=N_(N_(f_(p,q,.3)-x)+[0,.6,0]);cr.append((x-d*.03,x+d*l,w))
    st=f_(-.40,-.26,.03);R1=Rock(st+[0,.085,0],(.066,.150,.045),77,E(8,30,-10));TS=[(f_(.36,.32,.055),(.1,1,.15),.62,'c1',1),(f_(.45,.22,.05),(.35,1,.1),.44,'c1',2),(f_(.30,.42,.05),(.0,1,.4),.36,'c1',3)]
    def extra(q):
        o=[(low(crystals(q,cr),crystal(q,tuple(st+[-.03,.10,.030]),tuple(st+[-.045,.17,.075]),.024)),'am'),(np.maximum(R1(q),-9.),'ro')];b={}
        for c,u,k,col,sd in TS:
            for d,n in toadstool(q,c,u,k,col,sd): b.setdefault(n,[]).append(d)
        o+=[(low(*v),n) for n,v in b.items()];pe=[];mi=[]
        for (p_,q_),n in(((-.20,.48),(-.2,.9,.4)),((-.30,.10),(-.5,.9,.1)),((.16,-.52),(.2,.8,-.5)),((-.12,.56),(-.1,.8,.6))): a,b_=bloom_(q,f_(p_,q_,.085),n,.058);pe.append(a);mi.append(b_)
        return o+[(low(*pe),'pe'),(low(*mi),'mi')]
    L.append(('=',big(r,'Top',extra,dict(am=am,ro=rockmat(0x8696AC,0x66768E,0xAEBCCE,None,14,tilt=.2,lichen=.8),c1=Mat(cloudy(0xDC3A28,0xA42018,12),shine=.6,edge=.5),stem=Mat(0xF3E7CE),gill=Mat(0xE8D8B8),dot=Mat(0xFFF8E8),pe=Mat(cloudy(0xF4C6E4,0xE088C0,30),edge=.4),mi=Mat(0xFFC83A)),(-.52,.46,-.52),(.52,1.0,.52),2300,.0085)))
    o,head=pour_(r,L);TT=tree(r,f_(-.02,.02,.05)+V3(0,.02,0),'Top',1.42,9);T_=pour([i for i in TT if isinstance(i,int)]);tr=[i for i in TT if not isinstance(i,int)]
    rng=np.random.default_rng(5)
    gr=[]
    for p,q in((-.16,.34),(.14,-.30),(-.30,.02),(.30,.04),(.04,.46),(.10,.16),(-.12,-.24)): gr+=shelled.turf(r,f_(p,q,.06),7,rng,0x86B83A,.13)
    return o+T_+tr+gr+[shelled.under(r,0x2E3640,0x6A7650),eyes(r,head,0xF0A83A,0x55663C)]
def bloom_(p,c,n,R_):
    from whelps import bloom
    return bloom(p,c,n,R_)
def pyramids(r):
    """песчаный панцирник: щитки ступенчатыми пирамидами с золотыми вершинами, по краю глазурь, рожки и шипы"""
    import shelled
    S=Shell(.48,.31,.585,24);SP=[];SD=(0xCC9450,0xDDAA64,0xBE8644)
    for a,l in((36,.11),(64,.14),(96,.14),(128,.12),(154,.10)): a=np.radians(a);p=S.F(1.02*np.sin(a),1.02*np.cos(a),.035);SP.append((p,N_((np.sin(a),.42,np.cos(a)*.8)),l))
    def f(q): b=np.maximum(S.top(q)[0]+.012,.36-q[1]);rd,_,_=S.rim(q,.026);sp=low(*[horn(X_(q),[tuple(p-n*.03),tuple(p+n*l*.5),tuple(p+n*l+V3(0,.03,0))],[.044,.032,.0015],7) for p,n,l in SP]);return [(b,'sa'),(rd,'ti'),(sp,'sp')]
    TL=np.array([rgb(x) for x in(0x2FB8AC,0xC8602F,0x2FB8AC,0xEAD8AC,0x2C5CA6,0xEAD8AC)])
    def tic(p): d,e,j=S.rim(p);n=fbm(p[0]*24,p[1]*24,p[2]*24,2);return mix(TL[j%6]*(.80+.40*n)[:,None],rgb(0xF0BC48)*.8,sm(.0085,.0045,e)[:,None])
    IV=Mat(lambda p:mix(rgb(0xC09A66),rgb(0xFFF2D2),np.clip(1.6*fbm(p[0]*14,p[1]*14,p[2]*14,2)-.2,0,1)[:,None]),shine=.5,edge=.6);L=flesh(r,0xD0A868,0x9A6C3E,0xF4E6C6,0x63452C,True);L.append(('=',big(r,'Body',f,dict(sa=Mat(0x5E3A22,shine=.05,edge=.2),ti=Mat(tic,shine=.8,edge=.4),sp=IV),(-.68,.25,-.72),(.68,.90,.68),4200,.0125)));o,head=pour_(r,L)
    # пирамиды: каждая ступень — своя полка с тенью под ней и светлым ребром, на вершине золотой камень
    from chitin import pillow,rounded
    def steps(P,h,n,k):
        prof=[];b=0.
        for i in range(n):
            q=1-i*(.84/n);t=rgb(SD[(k+i)%3])*(1.05-.05*(i%2));l=b+h*(1.15-.25*i)/n;g=.965 if i==0 else .985;prof+=[(q*g,b-(.03 if i==0 else -.002),t*.40),(q*(g-.010),b+(l-b)*.45,t*.80),(q*(g-.018),l-.010,t*1.02),(q*(g-.060),l,np.clip(t*1.34,0,1)),(q*(g-.110),l+.001,t*1.06)];b=l
        G_=rgb(0xF6B83A);prof+=[(.205,b-.004,G_*.45),(.200,b+.020,G_*.92),(.165,b+.034,np.clip(G_*1.25,0,1)),(0.,b+.074,np.clip(G_*1.12,0,1))];o.append(pillow(r,S.F,np.array(P,float) if len(P)>=6 else rounded(P,.10),prof,'Body'))
    from shelled import spine,sides
    for i,P in enumerate(spine()): steps(P,(.13,.18,.20,.17,.12)[i],4,i)
    for i,P in enumerate(sides(R_=.90)): steps(P,(.12,.15,.14,.11)[i//2],4,i)
    return o+[shelled.under(r,0x4E2E1E,0xB89868),eyes(r,head,0xF0A030,0x8A5E36)]
def volcano(r):
    """лавовый панцирник: между базальтовыми щитками лава, на спине гора с озером огня и потоками"""
    import shelled
    S=Shell(.47,.32,.575,22,.472);g=np.random.default_rng(53);tt=g.uniform(1.05,1.5,13).astype(F);hh=g.uniform(-.008,.012,13).astype(F);la=lavamat();BS=lambda sd:rockmat(0x4A4460,0x322C46,0x76708E,None,sd,tilt=.2,lichen=0.)
    def f(q):
        d,e,i=S.top(q);pl=np.maximum(d-np.minimum(.052+hh[i],(e-.013)*2.2)+.010-.009*(fbm(q[0]*15,q[1]*15,q[2]*15,3)-.5),.355-q[1]);l=np.maximum(d+.004,.36-q[1]);rd,re,_=S.rim(q,.034,.022);sp=low(*[horn(X_(q),[tuple(p-n*.03),tuple(p+n*k*.5),tuple(p+n*k+V3(0,.03,0))],[.050,.036,.0015],7) for p,n,k in SP]);return [(pl,'ro'),(l,'la'),(rd-.006*(fbm(q[0]*18,q[1]*18,q[2]*18,2)-.5),'ri'),(sp,'sp')]
    SP=[]
    for a,l in((50,.13),(84,.16),(118,.14)): a=np.radians(a);p=S.F(1.0*np.sin(a),1.0*np.cos(a),.035);SP.append((p,N_((np.sin(a),.55,np.cos(a)*.7)),l))
    sc=Mat(lambda p:mix(mix(rgb(0x3A3448),rgb(0xE8762A),sm(.50,.60,np.abs(p[0]))[:,None]),rgb(0xFFE0A0),sm(.57,.66,np.abs(p[0]))[:,None]),shine=.4,edge=.6)
    L=flesh(r,0xA8402A,0x5E221E,0xF4D6A4,0x2A2430,True);L.append(('=',big(r,'Body',f,dict(ro=shadow(BS(4),lambda p:(lambda d,e,i:tt[i])(*S.top(p))),la=la,ri=shadow(BS(6),lambda p:1.15+0*p[0]),sp=sc),(-.68,.25,-.70),(.68,.80,.66),5600,.0130)))
    c=S.F(0,-.02,0.);JT=[(.5,1.),(2.3,.86),(3.7,1.),(5.2,.8)]
    def cone_(q): x,y,z=q[0]-F(c[0]),q[1]-F(c[1]),(q[2]-F(c[2]))/1.10;a=np.arctan2(z,x);R_=np.interp(y,[-.14,-.04,.08,.21,.34,.44],[.37,.285,.220,.170,.132,.118]).astype(F);return x,y,z,a,np.hypot(x,z),R_*(1+.11*np.sin(a*3+1)+.06*np.sin(a*7+y*6))
    def f(q):
        x,y,z,a,rr,R_=cone_(q);top=.405+.05*np.sin(a*2+.6)+.028*np.sin(a*5+2)+.02*np.sin(a*9);d=(rr-R_)*.80-.030*(fbm(q[0]*9,q[1]*5,q[2]*9,3)-.5);d=smax(d,(y-top)*.8,.012);d=np.maximum(d,-np.maximum(rr-.082,.27-y));lk=np.maximum(np.abs(y-.285)-.03,rr-.095);jt=[]
        for t,l in JT:
            dx,dz=np.cos(t),np.sin(t);P=[(.092,.400),(.140,.355),(.178,.235),(.235,.095),(.300,-.005),(.385*l,-.075),(.455*l,-.165)];jt.append(horn((x,y,z),[(dx*u-dz*.020*np.sin(i*1.7+t),v,dz*u+dx*.020*np.sin(i*1.7+t)) for i,(u,v) in enumerate(P)],[.026,.034,.031,.042,.046,.040,.014],18))
        lv=np.maximum(low(*jt),np.where(y>.02,d-.012,-1.));return [(d,'ro'),(low(lk,lv),'la')]
    def rc_(p): x,y,z,a,rr,R_=cone_(p);b=BS(9);q=tint_(b.color,p);return mix(q*1.15,rgb(0xC8603A),(.85*sm(.30,.42,y))[:,None])
    L.append(('=',big(r,'Top',f,dict(ro=Mat(rc_,shine=.1,edge=.9),la=la),c+V3(-.46,-.16,-.50),c+V3(.46,.52,.50),3600,.0130)));o,head=pour_(r,L)
    return o+[shelled.under(r,0x3A1E1A,0x5A302A),eyes(r,head,0xFFB03A,0x5A2622,.6)]
from kiln import tint as tint_
def drop(x,y):
    """знак свечи: капля остриём вверх"""
    return np.hypot(x*(1+.9*np.clip(y/.10,0,1.2)),y*.72)-.052
def skul(q,c,T,k,jaw=False):
    """маленький череп: лоб, скулы, глазницы, зубы"""
    A=T.as_matrix().astype(F);v=[(q[i]-F(c[i]))/F(k) for i in range(3)];l=[sum(v[j]*A[j,i] for j in range(3)) for i in range(3)];x=(np.abs(l[0]),l[1],l[2]);s=egg(x,(0,.115,-.010),(.118,.105,.128));s=blend(s,egg(x,(0,.060,.085),(.072,.058,.066)),.03);s=blend(s,egg(x,(.080,.066,.060),(.034,.022,.040)),.02);s=np.maximum(s,-egg(x,(.050,.100,.122),(.034,.033,.050)));s=np.maximum(s,-egg(x,(.009,.062,.150),(.012,.020,.026)));te=low(*[rod(l,((i-2)*.022,.028,.128-abs(i-2)*.008),((i-2)*.023,-.004,.132-abs(i-2)*.008),.0115,.0090) for i in range(5)]);return s*k,te*k
def graves_(r):
    """костяная черепаха: рёбра и позвонки поверх чёрной земли, надгробия со светящимся знаком, черепа, свечи с зелёным огнём; голова голый череп"""
    import shelled
    S=Shell(.46,.32,.565,20);BO=bone_();FL=hide(0x5E6A56,0x3C4638);GL=soul_([]);TO=Mat(cloudy(0xF6E9C6,0xCDB182,40),shine=.5,edge=.5);ST_=rockmat(0x8A88A4,0x66647E,0xAEACC6,None,5,tilt=.1,lichen=.6);SOIL=Mat(cloudy(0x3A3440,0x231F2A,18),shine=.05,edge=.5);DK=Mat(0x15131C,shine=.1,edge=0.);L=[]
    # голова первой
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.482,.690),(.150,.116,.165));d=blend(d,egg(q,(0,.448,.835),(.100,.072,.100)),.05);d=blend(d,horn(q,[(.055,.560,.820),(.110,.566,.770),(.150,.545,.690),(.152,.520,.610)],[.016,.028,.030,.012],9),.02);d=blend(d,egg(q,(.112,.420,.760),(.040,.026,.070)),.02);d=np.maximum(d,-egg(q,(.118,.492,.800),(.050,.046,.060)));d=np.maximum(d,-egg(q,(.034,.474,.925),(.015,.018,.034)));d=np.maximum(d,-egg(q,(.128,.500,.620),(.050,.034,.050)));d=np.maximum(d,.396-y);d=groove(d,p_[0],z,[(.02,.53),(.05,.60),(.02,.66),(.06,.72)],.005,.010);d=groove(d,p_[0],z,[(-.10,.58),(-.06,.64),(-.09,.69)],.005,.009)
        bk=horn(q,[(0,.466,.885),(0,.450,.945),(0,.400,.955),(0,.372,.945)],[.054,.040,.020,.0015],9);te=low(*[horn(q,[(.092-.010*i,.418,.770+.036*i),(.093-.010*i,.396,.774+.036*i),(.090-.010*i,.376,.776+.036*i)],[.0145,.0120,.0012],6) for i in range(4)]);hn=horn(q,[(.110,.555,.600),(.180,.610,.540),(.205,.665,.445)],[.044,.032,.0015],9);ey=egg(q,(.128,.493,.806),(.030,.028,.028));vo=egg(q,(.090,.486,.765),(.058,.052,.052));return [(blend(d,bk,.012),'bo'),(te,'to'),(hn,'hn'),(ey,'so'),(np.maximum(vo,-(d-.004)*0-.1),'vo')]
    m=dict(bo=BO,to=TO,hn=Mat(lambda p:mix(rgb(0x8E7450),rgb(0xFFF4D8),sm(.56,.66,p[1])[:,None]),shine=.5,edge=.6),so=GL,vo=DK);L.append(('=',big(r,'Head',f,m,(-.25,.34,.48),(.25,.70,.99),2700,.0090)))
    def f(p_): q=X_(p_);x,y,z=q;d=egg(q,(0,.372,.780),(.098,.032,.140));d=np.maximum(d,-egg(q,(0,.405,.78),(.064,.034,.115)));te=low(*[horn(q,[(.070-.012*i,.385,.810+.034*i),(.070-.012*i,.412,.814+.034*i)],[.012,.0015],5) for i in range(3)]);return [(d,'bo'),(te,'to')]
    L.append(('=',big(r,'Maw',f,m,(-.12,.32,.62),(.12,.43,.94),420,.0095)))
    def ver(P,r0,r1,n,w=1.):
        """цепочка позвонков с отростками"""
        P=np.array(P,float);o=[]
        for i in range(n): t=i/max(n-1,1)*(len(P)-1);k=min(int(t),len(P)-2);a=P[k]+(P[k+1]-P[k])*(t-k);d=N_(P[k+1]-P[k]);u=N_(np.cross(np.cross(d,(0,1,0)),d));R_=r0+(r1-r0)*i/max(n-1,1);o.append((a,d,u,R_))
        def f(q):
            s=[]
            for a,d,u,R_ in o: s.append(tube_at(tuple(a-d*R_*.42),tuple(a+d*R_*.42),R_,R_*.92,q,.012) if False else rod(q,tuple(a-d*R_*.26),tuple(a+d*R_*.26),R_*.90,R_*.80));s.append(horn(q,[tuple(a+u*R_*.5),tuple(a+u*R_*1.25-d*R_*.2*0),tuple(a+u*R_*1.75-V3(0,0,R_*.7))],[R_*.42,R_*.30,.003],6));s.append(low(*[rod(q,tuple(a),tuple(a+V3(sg*R_*1.35,R_*.2,0)),R_*.36,R_*.20) for sg in(-1,1)]))
            return low(*s)
        return f
    nk=ver([(0,.330,.36),(0,.375,.47),(0,.435,.58)],.070,.058,5);L.append(('=',big(r,'Neck1',lambda q:[(horn(q,[(0,.29,.34),(0,.33,.46),(0,.40,.60)],[.098,.088,.070],8),'fl'),(nk(q),'bo')],dict(fl=Mat(FL,shine=.2,edge=.5),bo=BO),(-.15,.17,.27),(.15,.60,.70),700,.0125)))
    tl=ver([(0,.285,-.50),(0,.230,-.62),(0,.175,-.74)],.054,.028,5);L.append(('=',big(r,'TailA',lambda q:[(low(tl(q),horn(q,[(0,.17,-.75),(0,.15,-.81),(0,.145,-.87)],[.028,.020,.0015],5)),'bo')],dict(bo=BO),(-.10,.09,-.89),(.10,.42,-.43),520,.0110)))
    # панцирь
    F_=S.F;RB=[]
    for k,(a,q0) in enumerate(((30,.62),(52,.36),(76,.12),(100,-.10),(124,-.34),(150,-.60))): e=np.array([np.sin(np.radians(a)),np.cos(np.radians(a))]);RB.append([tuple(F_(.06*(1-u)+e[0]*u*1.02,q0*(1-u)+e[1]*u,.030+.046*np.sin(np.pi*min(u,1.)))) for u in(0,.2,.42,.68,.95)])
    sp=ver([F_(0,.74,.030),F_(0,.36,.040),F_(0,0,.044),F_(0,-.36,.040),F_(0,-.80,.030)],.062,.056,9)
    def f(q):
        x=X_(q);d=S.top(q)[0];so=np.maximum(d-.016-.030*(fbm(q[0]*11,q[1]*11,q[2]*11,3)-.5),.36-q[1]);mo=np.maximum(np.maximum(d-.034-.030*(fbm(q[0]*24,q[1]*24,q[2]*24,2)-.5),(.54-fbm(q[0]*4.+3,q[1]*4.,q[2]*4.,2))*.2),.45-q[1]);rb=low(*[horn(x,P,[.040,.033,.030,.031,.036],14) for P in RB]);rd,_,_=S.rim(q,.030,.020);return [(so,'dk'),(mo,'mo'),(low(rb,sp(q)),'bo'),(rd-.005*(fbm(q[0]*20,q[1]*20,q[2]*20,2)-.5),'ri')]
    ri=bone_();ri=shadow(ri,lambda p:(lambda d,e,j:(.86+.10*(j%2))*(.45+.55*sm(0,.012,e)))(*S.rim(p)));L.append(('=',big(r,'Body',f,dict(dk=SOIL,mo=Mat(cloudy(0x5E8A4A,0x2F5236,16),shine=.05,edge=.5),bo=BO,ri=ri),(-.57,.25,-.67),(.57,.88,.63),6600,.0125)))
    # погост на спине: три надгробия, три черепа, пять свечей
    GR=[(F_(-.04,-.16,.02),.46,.135,.044,E(-10,14,3)),(F_(.34,.16,.0),.28,.088,.034,E(-14,-24,-6)),(F_(-.36,-.36,.0),.25,.082,.034,E(-8,34,7))];SK_=[(F_(-.28,.22,.015),E(-8,-18,4),1.05),(F_(.22,-.46,.015),E(-6,150,-8),.90),(F_(.17,.42,.015),E(-10,24,6),.82)];CN=[(F_(p,q,.01),h) for p,q,h in((-.12,.36,.14),(-.44,.02,.11),(.42,-.10,.15),(.30,-.24,.10),(.13,-.02,.09))]
    def f(q):
        st=[];gl=[];mo=[]
        for c,h,w,t,T in GR:
            A=T.as_matrix().astype(F);v=[q[i]-F(c[i]) for i in range(3)];x,y,z=[sum(v[j]*A[j,i] for j in range(3)) for i in range(3)];o=np.where(y>h-w,np.hypot(x,y-(h-w))-w,np.maximum(np.abs(x)-w,-.12-y));fr=np.where(y>h-w,np.hypot(x,y-(h-w))-w*.74,np.maximum(np.abs(x)-w*.74,.06-y));s=smax(o,np.abs(z)-t,.012)-.007*(fbm(q[0]*20,q[1]*20,q[2]*20,3)-.5);s=np.maximum(s,-np.maximum(fr,t*.72-np.abs(z)));k=.135/w;st.append(s);d2=drop(x*k,(y-h*.60)*k)/k;gl.append(np.maximum(np.maximum(np.abs(d2)-.0085,-(np.abs(d2*k+.030)-.007)/k*0-9),np.abs(z)-t*.86));gl.append(np.maximum(np.hypot(x,y-h*.57)-.012/k,np.abs(z)-t*.86));mo.append(np.maximum(s-.016,(y-.05-.10*fbm(q[0]*13,q[1]*3,q[2]*13,2))*.6))
        sk=[];te=[]
        for c,T,k in SK_: a,b=skul(q,c,T,k);sk.append(a);te.append(b)
        ca=low(*[blend(rod(q,tuple(c-[0,.03,0]),tuple(c+[0,h,0]),.030,.023),egg(q,tuple(c+[.012,h*.55,.012]),(.024,.040,.022)),.012) for c,h in CN]);fl=low(*[horn(q,[tuple(c+[0,h+.018,0]),tuple(c+[0,h+.045,0]),tuple(c+[.004,h+.078,0]),tuple(c+[.010,h+.120,0])],[.010,.022,.014,.0012],8) for c,h in CN]);return [(low(*st),'st'),(low(*gl),'gl'),(low(*mo),'mo'),(low(*sk),'bo'),(low(*te),'to'),(ca,'wx'),(fl,'gl2')]
    L.append(('=',big(r,'Top',f,dict(st=ST_,gl=GL,gl2=GL,mo=Mat(cloudy(0x6E9A54,0x37603C,16),shine=.05,edge=.5),bo=BO,to=TO,wx=Mat(cloudy(0xF8EED6,0xDCCBA2,16),shine=.4,edge=.4)),(-.48,.42,-.52),(.52,1.22,.50),5200,.0095)))
    # лапы: плоть, поверх кости и щитки
    for n,z,b in(('LegF',.32,.03),('LegB',-.33,-.02)):
        A=(.315,.300,z);B=(.425,.075,z+b)
        def f(q,A=A,B=B,z=z,b=b):
            d=horn(q,[A,(.385,.19,z+b*.6),B],[.104,.090,.074],9);d=blend(d,egg(q,(.432,.048,z+b+.020),(.100,.050,.115)),.03);bn=[]
            zz=z+b;bn.append(horn(q,[(.400,.300,zz+.03),(.470,.205,zz+.045),(.500,.095,zz+.040)],[.044,.028,.040],8));bn.append(horn(q,[(.330,.265,zz+.095),(.385,.180,zz+.105),(.420,.095,zz+.100)],[.036,.024,.034],8));kn=egg(q,(.450,.235,zz+.075),(.058,.050,.052));cl=[]
            for t in(-.066,0.,.066): cl.append(horn(q,[(.432+t,.052,zz+.070),(.432+t*1.1,.060,zz+.125),(.432+t*1.15,.040,zz+.165),(.432+t*1.2,.005,zz+.195)],[.024,.026,.022,.0015],8))
            return [(np.maximum(d,-q[1]),'fl'),(low(*bn,kn,*cl),'bo')]
        L.append((n,big(r,n+'L',f,dict(fl=Mat(FL,shine=.2,edge=.5),bo=BO),(.18,-.01,z-.16),(.57,.38,z+.25),900,.0120)))
    o,_=pour_(r,L);return o+[shelled.under(r,0x2A2630,0x4A5046)]
