"""Царь-скорпион по его портрету (версия 400): голова крупнее, маска гранёного старого золота, толстые надбровья, рога и жвалы из золота в кость,
корона из гранёных лучей, пурпурные уши, сливовый панцирь. Туловище, хвост, клешни и ноги отливает tyrants.py, здесь ему меняют материалы."""
import contextlib
import numpy as np
from scipy.spatial import ConvexHull
import tyrants as T
from tyrants import *
KH=1.24;PV=np.array([0,.36,.34]);UP=np.array([0,.045,.0])          # голова крупнее на столько, опора у загривка, и приподнята
TILT=np.radians(7.);_c,_s=np.cos(TILT),np.sin(TILT);TURN=np.array([[1,0,0],[0,_c,-_s],[0,_s,_c]])          # подбородок чуть вверх: сверху, из боя, видны глаза
def up(q): return tuple((np.array(q,float)-PV)@TURN*KH+PV+UP)
# ---------------------------------------------------------------- материалы
def rampmat(L,t,**k):
    C=np.array([rgb(x) for x in L])
    def col(p): v=np.clip(t(p),0,.999)*(len(C)-1);i=v.astype(int);return (C[i]*(1-(v-i))[:,None]+C[i+1]*(v-i)[:,None]).astype(F)
    return Mat(col,**k)
def cloud(p,f,a=.3): return a*(fbm(p[0]*f,p[1]*f,p[2]*f,3)-.5)
BRASS=Mat(cloudy(0xC88A34,0x94601F,8),metal=True,rise=hammered(.35),rough=.3);DARKGOLD=Mat(cloudy(0x8E5A22,0x5E3814,9),metal=True,rise=hammered(1.),rough=.3)
PLUM=[rgb(x) for x in(0x1A0E20,0x3A2148,0x5E3A78,0x8C62A8,0xD2AEDC)]
IV=(0x5E3E20,0x9A7446,0xC8AA78,0xE2CEA2)
IVORY=rampmat(IV,lambda p:.72+cloud(p,14,.5),shine=.35,edge=.4)
def joint(): return Mat(cloudy(0x140C1A,0x332040,9),shine=.45,edge=.5)
def gemmat(): return glowgem(0x06483F,0x1E9880,0x9CF4D8,.22)
class Thorns(Spines):
    """шипы: золото у корня, кость на острие"""
    def __init__(s,L,cols=None,ribs=0.): super().__init__(L,(0x5A3616,0xB47C30,0xCEAE78,0xE4D2A8),ribs)
@contextlib.contextmanager
def robes():
    """Царские материалы на время отливки: простому скорпиону (stinger.py) и остальным они не нужны"""
    new=dict(RAMP=PLUM,GOLD=BRASS,DGOLD=DARKGOLD,BONE_=IVORY,JOINT=joint,turq=gemmat,Spines=Thorns,TILE=(0x2A9C90,0x1E5A78,0x2A9C90,0xA83A2C),TIPS=(0xB47C30,0xE0CEA2),FING=fing_,shoot=T.shoot,TEAL=0xC08AC0)
    old={n:getattr(T,n) for n in new}
    for n,v in new.items(): setattr(T,n,v)
    try: yield
    finally:
        for n,v in old.items(): setattr(T,n,v)
def fing_(p,P):
    """пальцы клешней: сливовый хитин, к острию темнее, самый кончик костяной"""
    a=T.chitin(lambda p:.40+.38*sm(P(0,.36,0)[1],P(0,.44,0)[1],p[1]),4.).color(p);t=np.clip((p[2]-P(0,0,.98)[2])/(P(0,0,1.33)[2]-P(0,0,.98)[2]),0,1)[:,None];return mix(a*(1-.35*sm(.25,.8,t)),rgb(0xD8C498),sm(.84,.93,t))
# ---------------------------------------------------------------- гранёные куски
def hull(P,both=False,s=300.):
    """выпуклый гранёный кусок по точкам; рёбра чуть сбиты"""
    P=np.array(P,float);P=np.vstack([P,P*[-1,1,1]]) if both else P;e=np.unique(np.round(ConvexHull(P).equations,4),axis=0)
    def f(q):
        v=np.stack([q[0]*F(a)+q[1]*F(b)+q[2]*F(c)+F(o) for a,b,c,o in e]);m=v.max(0);return m+np.log(np.exp(np.clip((v-m)*s,-30,0)).sum(0))/s
    return f
def cutgem(c,a,b,t,n=6,turn=0.):
    """гранёный камень: пояс n-угольником a на b, площадка вперёд на t; n_ — куда смотрит (ось z)"""
    th=turn+np.arange(n)*2*np.pi/n;R=[(a*np.cos(x),b*np.sin(x),0) for x in th]+[(.55*a*np.cos(x+np.pi/n),.55*b*np.sin(x+np.pi/n),t) for x in th]+[(.6*a*np.cos(x),.6*b*np.sin(x),-t*.8) for x in th];return hull(np.array(R)+np.array(c),s=900.)
def hexring(u,v,w,a,b,r):
    """шестигранная оправа вокруг камня, вытянута вверх"""
    k=np.maximum.reduce([np.abs(u)/a*np.cos(i*np.pi/3)+0*v if i==0 else np.abs(np.abs(u)/a*.5+np.abs(v)/b*.866) for i in(0,1)]+[np.abs(v)/b*.92]);return np.hypot((k-1)*min(a,b),w)-r
# ---------------------------------------------------------------- голова
HORN=[(.188,.560,.520),(.262,.606,.535),(.342,.662,.520),(.384,.748,.482),(.366,.838,.436),(.318,.920,.398)];HR=[.047,.045,.041,.032,.019,.002]
MAND=[(.160,.372,.520),(.236,.352,.585),(.266,.306,.680),(.226,.262,.768),(.110,.238,.822)];MR=[.040,.051,.046,.033,.0025]
def face(H):
    brow=[hull([(.018,.420,.642),(.024,.482,.636),(.026,.448,.670),(.088,.466,.650),(.078,.552,.624),(.084,.508,.672),(.022,.44,.57),(.084,.50,.56)]),
          hull([(.084,.465,.648),(.076,.552,.622),(.081,.508,.672),(.154,.500,.616),(.136,.592,.590),(.147,.546,.638),(.084,.50,.55),(.146,.535,.52)]),
          hull([(.150,.498,.616),(.133,.592,.590),(.144,.546,.637),(.216,.534,.560),(.192,.622,.532),(.208,.580,.578),(.146,.545,.51),(.198,.580,.48)])]
    snout=[hull([(0,.484,.646),(.020,.474,.630),(.034,.440,.636),(0,.438,.700),(0,.408,.742),(.030,.404,.726),(.054,.390,.700),(.056,.424,.650),(0,.352,.726),(.026,.350,.706),(.056,.352,.684),(.03,.46,.56),(.05,.37,.58)],True),
           hull([(.030,.418,.650),(.078,.404,.650),(.044,.380,.692),(.088,.370,.676),(.030,.336,.690),(.078,.332,.676),(.110,.340,.652),(.106,.390,.632),(.05,.40,.56),(.10,.36,.56)],True)]
    cheek=[hull([(.066,.414,.642),(.116,.400,.632),(.100,.376,.652),(.150,.380,.620),(.104,.346,.642),(.146,.352,.606),(.168,.404,.588),(.10,.39,.55),(.16,.38,.53)]),
           hull([(.112,.402,.630),(.168,.418,.594),(.148,.376,.618),(.198,.410,.566),(.182,.372,.570),(.150,.350,.602),(.204,.440,.536),(.15,.39,.53),(.19,.40,.49)]),
           hull([(.176,.424,.580),(.206,.462,.538),(.232,.478,.500),(.198,.404,.564),(.240,.436,.500),(.214,.390,.530),(.19,.43,.48),(.21,.44,.45)]),
           hull([(.196,.408,.556),(.222,.398,.520),(.262,.420,.470),(.206,.380,.536),(.20,.41,.48)]),hull([(.206,.456,.528),(.232,.474,.496),(.272,.508,.452),(.228,.440,.500),(.21,.46,.46)]),hull([(.166,.372,.578),(.204,.376,.540),(.226,.350,.500),(.18,.38,.50)])]
    EO=np.array([(a,b,.488-.29*(a-.188)) for a,b in((.188,.512),(.192,.418),(.266,.402),(.392,.560),(.276,.526))]);em=EO.mean(0);EI=em+(EO-em)*.72+[0,0,0];ear=hull(list(EO)+[(.20,.47,.435),(.27,.465,.415),(.335,.512,.400)]);ein=hull(list(EI+[0,0,.05])+list(EI-[0,0,.012]))
    UT=[(.026,.338,.686,.042,.0135,.05),(.064,.337,.672,.050,.0145,.10),(.108,.344,.642,.096,.0215,.20),(.152,.356,.596,.054,.0145,.35)]
    def f(p):
        x,y,z=p;q=(np.abs(x),y,z);X=q[0];d,th=T.shield(p);d=d-.010*g_(np.abs(th)-1.15,.09)*(.6+.4*np.sin(z*150));d=np.maximum(np.maximum(np.maximum(d,.315-y),.285-z),z-.592)
        d=blend(d,egg(q,(0,.494,.528),(.165,.086,.082)),.03);d=blend(d,egg(q,(.120,.430,.515),(.085,.070,.072)),.015);d=np.maximum(d,-egg(q,(.116,.452,.594),(.068,.056,.062)))
        wr=.004*np.sin((X*.6+y)*190+2*np.sin(X*40))*g_(y-.520,.05)*(z>.5);d=d+wr          # складки лба
        m=low(*[h(q) for h in brow+snout+cheek]);no=egg(q,(.030,.386,.722),(.0100,.012,.024));m=np.maximum(m,-no)
        for a,b,c,l,r,k in UT: m=np.maximum(m,-egg(q,(a,b-.010,c+.004),(r*1.25,.017,.030)))          # дуги над зубами
        r0=horn(q,HORN,HR,15);t=X*0+y;tw=np.sin(X*55+y*95+z*30);r0=r0-.0055*np.clip(np.sin(X*70+y*92),-.2,1)**2*(1-sm(.66,.74,y))*(X>.24);jag=.722+.016*noise(x*60,y*20,z*60)+.010*np.sin(np.arctan2(z-.49,X-.36)*5);hg=np.maximum(r0,y-jag);hi=np.maximum(r0+.0025,jag-.004-y)
        col_=low(*[ringon(q,HORN,HR,u,o,r) for u,o,r in((.055,.010,.0135),(.115,.011,.0140),(.168,.006,.0090))])
        ge=cutgem((0,.515,.628),.025,.034,.017,6,np.pi/2)(p);bz=hexring(x,y-.515,z-.624,.0335,.0435,.0095)
        gum=np.maximum(horn(q,[(0,.352,.656),(.070,.354,.640),(.130,.366,.590)],[.016,.018,.012],7),-9)-.003*np.sin(X*130);hol=egg(p,(0,.325,.560),(.128,.058,.080))
        te=low(*[horn(q,[(a,b+.008,c),(a+.004,b-l*.45,c+.014),(a-.002*k,b-l,c+.004)],[r,r*.80,.0018],7) for a,b,c,l,r,k in UT])
        md=horn(q,MAND,MR,16);e1=.664+.006*np.sin(np.arctan2(y-.30,X-.24)*4);e2=.742+.014*(noise(x*50,y*50,z*20)-.5)+.008*np.sin(np.arctan2(y-.27,X-.22)*5);sp=low(*[horn(q,[(a,b,c),(a-.030,b+.004,c+.010),(a-.050,b+.006,c+.030)],[.014,.010,.0018],4) for a,b,c in((.236,.292,.716),(.212,.272,.756))]);bump=low(*[horn(q,[(a,b,c),(a+.012,b+.030,c-.002)],[.017,.002],3) for a,b,c in((.232,.385,.575),(.262,.366,.610),(.276,.340,.645))])
        mc=low(np.maximum(md-.0035*np.sin(z*120+X*30),z-e1),bump);mg=np.maximum(low(md,sp),np.maximum(e1-z,z-e2));mi=np.maximum(low(md+.002,sp),e2-.003-z);cf=low(*[ringon(q,MAND,MR,u,o,r) for u,o,r in((.400,.008,.0125),(.462,.008,.0120))])
        ea=ear(q);en=ein(q);er=ea;ei=np.maximum(en,ea-.007);hoop=np.hypot(np.hypot(X-.262,y-.398)-.016,z-.478)-.0045
        return [(low(d,er,mc),'ch'),(low(m,hg,mg),'go'),(low(col_,bz,cf,hoop),'dg'),(low(hi,mi,te),'bo'),(ei,'er'),(ge,'tq'),(gum,'gu'),(hol,'ho')]
    ho_=Mat(0x12080E,shine=.1,glow=lambda p:(sm(.64,.54,p[2])*sm(.345,.290,p[1]))[:,None]*np.array([.30,.62,.10],F)*.55,edge=0.);ho_.warm=True
    return [shoot(H,'Head',f,dict(ch=T.chitin(lambda p:.18+.42*sm(.34,.50,p[1])+.25*g_(p[0],.03)-.25*egg_(p),3),go=BRASS,dg=DARKGOLD,bo=IVORY,er=Mat(cloudy(0x8A2A30,0x541A28,12),shine=.2,edge=.5),tq=gemmat(),gu=Mat(0x5A1E34,shine=.5),ho=ho_),(-.42,.215,.275),(.42,.935,.84),7200,.0072,colour=.05,ao=.7)]
def egg_(p): X=np.abs(p[0]);return g_(np.sqrt(((X-.116)/.080)**2+((p[1]-.452)/.060)**2),1.)*(p[2]>.5)          # вокруг глаз кожа темнее
def jaw(H):
    G=[hull([(0,.272,.706),(.046,.276,.692),(.040,.226,.684),(0,.168,.712),(.030,.218,.694),(0,.235,.716),(0,.25,.63),(.04,.25,.62)],True),hull([(.040,.276,.694),(.112,.290,.652),(.096,.240,.640),(.036,.222,.686),(.072,.252,.680),(.05,.26,.61),(.10,.27,.58)],True),hull([(.106,.290,.654),(.160,.312,.574),(.150,.272,.560),(.094,.238,.642),(.132,.270,.622),(.09,.27,.56),(.13,.29,.51)])]
    LT=[(.030,.276,.682,.046,.0130),(.070,.280,.668,.070,.0165),(.106,.290,.636,.046,.0130),(.136,.302,.594,.040,.0115)]
    def f(p):
        x,y,z=p;q=(np.abs(x),y,z);X=q[0];b=blend(egg(p,(0,.277,.556),(.146,.036,.104)),egg(p,(0,.262,.632),(.080,.030,.050)),.03);b=np.maximum(b,-egg(p,(0,.318,.590),(.108,.030,.080)))
        g=low(*[h(q) for h in G]);g=np.maximum(g,-egg(q,(0,.325,.585),(.112,.055,.088)))
        te=low(*[horn(q,[(a,b-.010,c),(a+.004,b+l*.5,c+.010),(a,b+l,c+.002)],[r,r*.80,.0018],7) for a,b,c,l,r in LT]);to=egg((x,y-.010*np.sin(z*30),z),(0,.288,.605),(.050,.017,.066))+.006*g_(x,.008)
        return [(b,'ch'),(g,'go'),(te,'bo'),(to,'ve')]
    return [shoot(H,'Maw',f,dict(ch=T.chitin(lambda p:.28+0*p[0],6),go=BRASS,bo=IVORY,ve=venom(.62)),(-.18,.155,.44),(.18,.365,.735),1600,.0072,colour=.05,ao=.7)]
# ---------------------------------------------------------------- корона
def crown(H):
    zc=.392;K=4.2;big=Shape(np.array([(-.060,-.07),(.060,-.07),(.071,.09),(.046,.23),(.020,.34),(0,.44),(-.020,.34),(-.046,.23),(-.071,.09)])*K,420,2.10);L=[]
    for i in range(7): t=(i-3)*.385;L.append((np.array([np.sin(t)*.200,.525,zc+np.cos(t)*.086]),N_([np.sin(t)*.200,0,np.cos(t)*.120]),(.66,.50,.66,1.0,.66,.50,.66)[i]))
    gems=[cutgem((0,0,0),.0215,.036,.016,6,np.pi/2),cutgem((0,0,0),.0125,.0125,.010,4,0.)]
    def f(p):
        x,y,z=p;R=np.hypot(x/.206,(z-zc)/.090);d=(R-1)*.095;front=(zc-.055-z);hoop=np.maximum(np.maximum(np.abs(d)-.009,np.abs(y-.515)-.026),front);bd=np.maximum(low(np.hypot(d-.005,y-.538)-.0085,np.hypot(d-.005,y-.492)-.0095),front);go=[bd];pt=[hoop];cab=[]
        for i,(q,n,k) in enumerate(L):
            t=np.array([n[2],0,-n[0]]);u=(x-q[0])*t[0]+(z-q[2])*t[2];v=(y-q[1])/k;w=(x-q[0])*n[0]+(z-q[2])*n[2]-.034*np.sin(np.clip(v/.44,0,1)*2.4);kk=min(k*1.12,1.);D=big(u*K/kk,v*K)/K*kk;D=np.where((v>.49)|(v<-.10),.2,D)
            th=.0045+np.minimum(np.clip(-D,0,.05)*.42,.006+np.clip(-D-.016,0,.05)*.30);pt.append(np.maximum(np.maximum(np.abs(w)-th,D)*.85,-.09-v));go.append(np.maximum(np.maximum(np.abs(D+.0055)-.0055,np.abs(w-.004)-.0095)*.9,-.05-v))          # луч с рёбрами и толстый кант по краю
            if k>.55: c=(u,(v-.120)*k,w-.018);s=.72 if k<1 else 1.;cab.append(gems[0]((c[0]/s,c[1]/s,c[2]/s))*s);go.append(hexring(c[0],c[1],c[2]+.004,.0285*s,.0455*s,.0080*s))
        for i in range(7): t=(i-3)*.385;P=(np.sin(t)*.206,.514,zc+np.cos(t)*.092);n=L[i][1];cab.append(gems[1](((x-P[0])*n[2]-(z-P[2])*n[0],y-P[1],(x-P[0])*n[0]+(z-P[2])*n[2])))
        return [(low(*go),'go'),(low(*cab),'tq'),(low(*pt),'pt')]
    def pc(p): t=np.clip((p[1]-.50)/.42,0,1)+cloud(p,16,.20);return t
    return [shoot(H,'Head',f,dict(go=BRASS,tq=gemmat(),pt=Mat(rampmat((0x7A4C1A,0xA87028,0xC08A38,0xD0A458,0xE0C48A),pc).color,metal=True,rough=.3)),(-.27,.44,.285),(.27,1.01,.56),3600,.0074,colour=.05,ao=.45)]
def king(H,TP):
    """все части Царя; правые клешня и ноги получаются зеркалом, голова после отливки крупнее"""
    with robes():
        T.shoot=lambda H,b,f,m,lo,hi,tris,cell=.016,**k:shoot(H,b,f,m,lo,hi,int(tris*(.80 if b=='Body' else 1. if b[:4] in('Fore','Pinc') else .88)),cell,**k)
        pair=T.claw(H)+T.legs(H,H);body=T.back(H)+T.altar(H)+T.tail(H,TP);head=face(H)+jaw(H)+crown(H);R=pour([i for _,i in pair]+body+head);n=len(pair)
        for m in R[-len(head):]: m.v=(m.v-PV)@TURN*KH+PV+UP;m.nn=m.nn@TURN
        return R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]
