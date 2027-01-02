"""Снаряжение мертвецов старого погоста, отлитое по формулам: черепа, ржавый шлем со стрелой, щербатый меч и щит, латы стража склепа,
щит-надгробие, булава с душой, олений череп с рогами, костяной лук, венец и ворот из рёбер, посох с черепом в холодном огне.
Оси как в settlers.py. Черепа в осях своей головы (0 — середина, лицо в +z). Наряды в конце файла, зовёт их dead.py."""
import numpy as np,forge,crowns,weapons,capes
from kiln import *
from ruffians import *
from ruffians import _run,un
import ruffians as RF,settlers as ST
from crowns import hornmat,bright
from weapons import stock,along,tongue
from gravelord import bone,soul,groove,VOID_
F=np.float32
mir=lambda p:(np.abs(p[0]),p[1],p[2])
def smax(a,b,k): return -blend(-a,-b,k)
def g_(e,w): return np.exp(-(e/w)**2)
# ================================================================ краски
def rusty(a=0x8A92A2,b=0x565E6E,r1=0xB8602C,r2=0x6E3218,cover=.52,s=.5):
    """железо в ржавчине: пятна крупные, у края ржавчина светлее"""
    def c(p):
        n=fbm(p[0]*5+3,p[1]*5+1,p[2]*5,3);m=fbm(p[0]*14,p[1]*14,p[2]*14,2);A=mix(rgb(b),rgb(a),sm(.3,.7,m)[:,None]);R=mix(rgb(r2),rgb(r1),sm(.30,.72,m)[:,None]);return mix(A,R,sm(cover-.05,cover+.05,n+.10*(m-.5))[:,None])
    return Mat(c,shine=s,edge=.9,rise=lambda p:.020*fbm(p[0]*10,p[1]*10,p[2]*10,3))
def bronzed(a=0xD08048,b=0x7E3E22,g1=0x5CC0A4,g2=0x2C7A68,cover=.60,s=.65):
    """старая бронза: тёплая на буграх, зелёная патина пятнами"""
    def c(p):
        n=fbm(p[0]*4+7,p[1]*4+2,p[2]*4,3);m=fbm(p[0]*11,p[1]*11,p[2]*11,2);A=mix(rgb(b),rgb(a),sm(.28,.68,m)[:,None]);R=mix(rgb(g2),rgb(g1),sm(.3,.7,m)[:,None]);return mix(A,R,sm(cover-.05,cover+.06,n+.12*(.5-m))[:,None])
    return Mat(c,shine=s,edge=.95,rise=hammered(1.6))
OGOLD=lambda:brass(0xF0BE56,0x9A6620)
GREEN=(0x1FC47A,0x6CFFA4,0xF0FFE8)
def fire(y0,y1,a=GREEN[2],b=GREEN[1],c=GREEN[0]):
    q=lambda p:np.clip((p[1]*K-y0)/(y1-y0),0,1);return bright(lambda p:mix(mix(rgb(a),rgb(b),sm(.0,.36,q(p))[:,None]),rgb(c),sm(.40,1.,q(p))[:,None]),.92)
def spirit(lit=.85): return bright(lambda p:mix(rgb(0x22CC78),rgb(0xA8FFC4),sm(.35,.75,fbm(p[0]*5,p[1]*5,p[2]*5,2))[:,None]),lit)
# ================================================================ череп
EYE=(.0475,.010,.112)
def headbone(kind=0):
    """0 — рядовой с трещиной и дырой во лбу, 1 — лучник: узкий, 2 — чародей: высокий лоб, 3 — страж: тяжёлые надбровья"""
    CR=[[[(.020,.176),(.034,.140),(.022,.112),(.046,.086),(.040,.064)],[(.034,.140),(.066,.126)],[(-.092,.080),(-.066,.062),(-.074,.040)]],[[(-.030,.170),(-.018,.130),(-.040,.100)]],[[(-.060,.160),(-.036,.126),(-.050,.092),(-.030,.066)],[(-.036,.126),(-.008,.112)]],[[(.052,.120),(.036,.090),(.056,.066)]]][kind]
    hi=(0,0,.012,0)[kind];br=(1.,.9,1.05,1.25)[kind]
    def f(p):
        q=mir(p);x,y,z=q;d=blend(egg(q,(0,.050+hi,-.020),(.126,.120+hi,.142)),egg(q,(0,.066+hi,.048),(.100,.082,.086)),.04)
        d=blend(d,egg(q,(0,-.040,.076),(.066,.058,.060)),.035)                                                     # верхняя челюсть
        d=blend(d,horn(q,[(.004,.022,.146),(.034,.034,.150),(.074,.066,.126),(.106,.060,.076)],[.0135*br,.0195*br,.0170*br,.010],10),.013)      # нахмуренные надбровья
        d=blend(d,horn(q,[(.054,-.036,.114),(.088,-.030,.088),(.114,-.016,.044),(.122,-.004,.004)],[.0205,.0190,.0130,.0115],10),.012)       # скуловая дуга
        d=blend(d,horn(q,[(0,.026,.142),(0,.002,.158),(0,-.010,.160)],[.0150,.0115,.0070],7),.010)                                        # носовые косточки
        d=smax(d,-egg(q,(.150,.026,.052),(.030,.044,.046)),.02);d=smax(d,-egg(q,(.100,-.078,.070),(.032,.034,.050)),.018)                     # виски и щёки ввалились
        d=smax(d,-egg((x*.96-y*.28,y*.96+x*.28,z),(.042,.0215,.146),(.0345,.0285,.060)),.007)                                             # глазницы
        d=smax(d,-egg((x-.012+.22*(y+.02),y,z),(0,-.034,.154),(.0105,.0235,.036)),.004)                                                   # носовая дыра сердечком
        for P in CR: d=groove(d,p[0]+9*(z<.0),y,P,.0040,.012)
        if kind==0: d=smax(d,-egg(p,(-.062,.128,.092),(.024,.020,.030)),.004)
        # зубы ведут дугой, корни рельефом, одного не хватает
        T=np.linspace(-1.02,1.02,8);te=low(*[blend(egg(p,(np.sin(a)*.0605,-.092+.005*abs(a),.0745+np.cos(a)*.0575),(.0098,.0185,.0088)),egg(p,(np.sin(a)*.0600,-.070,.0725+np.cos(a)*.0560),(.0075,.0140,.0075)),.006) for k,a in enumerate(T) if not(kind in(0,3) and k==2)])
        vo=low(egg(q,(0,-.066,.056),(.054,.044,.060)),egg(q,(.044,.016,.094),(.030,.026,.034)))
        eb=low(ball(q,EYE,.0200),horn(q,[(.052,.014,.120),(.080,.036,.122),(.108,.074,.086)],[.0125,.0092,.0010],7))
        return [(d,'bo'),(te,'to'),(vo,'vo'),(eb,'so')]
    tone=(1.,.96,1.04,.90)[kind];m=dict(bo=bone([(EYE,.070)],tone),to=Mat(cloudy(0xF6E9C6,0xCDB182,40),shine=.55,edge=.5),vo=VOID_,so=soul(EYE,.075));return f,m,(-.16,-.13,-.18),(.16,.21,.19)
def jawbone(kind=0):
    def f(p):
        q=mir(p);x,y,z=q;d=horn(q,[(.094,-.036,-.002),(.092,-.080,.016),(.076,-.118,.058),(.042,-.136,.108),(0,-.140,.124)],[.0125,.0180,.0190,.0205,.0225],16);d=blend(d,egg(q,(.018,-.146,.126),(.022,.016,.014)),.012);d=smax(d,-egg(q,(0,-.118,.150),(.030,.006,.012)),.008)
        te=low(*[blend(egg(p,(np.sin(a)*.0565,-.113+.004*abs(a),.0705+np.cos(a)*.0530),(.0090,.0165,.0085)),egg(p,(np.sin(a)*.0565,-.128,.0690+np.cos(a)*.0520),(.0070,.0110,.0070)),.006) for k,a in enumerate(np.linspace(-.9,.9,7)) if not(kind==0 and k==4)]);return [(d,'bo'),(te,'to')]
    return f,dict(bo=bone((),(.92,.89,.96,.84)[kind]),to=Mat(cloudy(0xEBDCB4,0xBFA272,40),shine=.55,edge=.5)),(-.12,-.18,-.02),(.12,-.02,.16)
CASTING=dict(bury=.02,even=.86,tone=.22,ao=.9)
def skull(H,h,k=1.,kind=0,tris=(2900,1000)):
    PL=(np.eye(3)*k,np.array(h,float));f,m,lo,hi=headbone(kind);put(forge.cast,H,'Head',f,m,PL,lo,hi,tris[0],.0062,.04,**CASTING);f,m,lo,hi=jawbone(kind);put(forge.cast,H,'Maw' if 'Maw' in H.names else 'Head',f,m,PL,lo,hi,tris[1],.0062,.04,**CASTING)
# ================================================================ скелет: ржавый шлем с пробоиной, в нём застряла стрела
@hat('rusthelm',(-.21,1.64,-.23),(.27,2.16,.21),4600,cell=.0125)
def rusthelm(m):
    m.update(iron=rusty(0x93A6BC,0x5E6E86,0xB4643A,0x7E3E20,.63),dark=rusty(0x5E6A80,0x3A4458,0x9A5028,0x5E2C16,.66),nail=brass(0xE8B04A,0x8E5A1E),inn=Mat(0x241A18,shine=.05),pad=hide(0x7A5236,0x432A1C),wood=Mat(grain(0xD8B07A,0x8E6238,1,6.),shine=.3),f1=feather_mat(0xE84A3A,0x8E1E22),f2=feather_mat(0xF8EEDC,0xBCAA8C))
    c=(0,1.752,-.014);a0=np.array([.060,1.840,-.050]);d0=un([.40,1.,-.62]);a1=a0+d0*.330
    def s(i):
        x,y,z=i.x,i.y,i.z;pl=y-(1.762+.24*z);E=lambda e:i.egg(c,(.1495+e,.1530+e,.1660+e));O=E(0);jag=.010*np.sin(np.arctan2(y-1.86,x+.105)*7+1.)+.006*np.sin(np.arctan2(y-1.86,x+.105)*13)
        bite=np.sqrt(((x+.108)/.062)**2+((y-1.862)/.066)**2+((z-.062)/.090)**2);bite=(bite-1)*.062+jag*.55;bite=np.minimum(bite,(np.hypot((x-.02)*.9+(z-.13)*.2,(y-1.795))-.016)+9*(z<0))
        sh=np.maximum(np.maximum(O,-(O+.012/K)),-pl/K);sh=np.maximum(sh,-bite/K);inn=np.maximum(np.maximum(O+.011/K,-(O+.020/K)),-(pl+.004)/K);inn=np.maximum(inn,-(bite+.004)/K)
        ri=np.maximum(np.maximum(E(.0075),-(O+.004/K)),np.minimum(abs(x)-.0150,abs(z+.014)-.0150)/K*.95);ri=np.maximum(np.maximum(ri,-(pl-.012)/K),-(bite-.004)/K);bd=(np.sqrt(np.maximum(abs(O*K+.0)-.0065,0)**2+np.maximum(abs(pl-.010)-.0145,0)**2)-.0045)/K;bd=np.maximum(bd,-(bite-.002)/K)
        t=np.arctan2(x,z+.014);q=np.round(t/(np.pi/8))*(np.pi/8);r=np.hypot(x,z+.014);nl=np.sqrt((O*K-.0095)**2+((t-q)*r)**2+(pl-.010)**2)-.0088
        for a in np.radians((36,62,90,118)): nl=np.minimum(nl,np.sqrt((x)**2+(y-c[1]-.1625*np.sin(a))**2+(z-c[2]-.1755*np.cos(a))**2)-.0076)
        nl=np.maximum(nl,-(bite-.006));kn=low(i.egg((0,1.911,-.014),(.026,.018,.026)),i.crystal((0,1.905,-.014),(.004,1.962,-.022),.0150,6,.75))
        nz=i.horn([(.0,1.800,.156),(.004,1.765,.170),(.016,1.728,.166),(.030,1.700,.150)],[.0135,.0125,.0120,.0085],8);nz=np.maximum(nz,-(z-.10)/K)      # погнутое переносье
        ck=np.maximum(np.maximum(abs(np.hypot((z-.030)*1.0,(y-1.700)*.72)-.0)-.052,abs(x-.146+.20*(1.760-y))-.0075),-9)/K*.9      # уцелел один наушник
        at=lambda u:tuple(a0+d0*u);w=low(i.rod(at(-.05),at(.330),.0066));T=[[],[]]
        for k in range(3): q=k*2.094+.4;n=un(np.cross(d0,[0,0,1.]))*np.cos(q)+un(np.cross(d0,np.cross(d0,[0,0,1.])))*np.sin(q);T[k%2].append(i.leaf(at(.200),tuple(d0+n*.16),tuple(np.cross(d0,n)),.140,.0270,.0))
        return [(sh,'iron'),(inn,'inn'),(low(bd,ri),'dark'),(ck,'pad'),(nl*.8/K,'nail'),(low(kn,nz),'dark'),(w,'wood'),(low(*T[0]),'f1'),(low(*T[1]),'f2')]
    return s
# ================================================================ меч с зазубринами и щит с выломанным краем
@thing('oldsword',(-.13,-.17,-.05),(.13,.86,.05),3000,cell=.0118)
def oldsword(m,L=.80,W=.052):
    m.update(iron=rusty(0xA8B6CC,0x6E7C94,0xB4643A,0x7E3E20,.66),bit=Mat(0xDCE4EC,metal=True,rise=hammered(.7),rough=.2),dk=rusty(0x5E6676,0x343A48,0x8E4420,0x4E2212,.6),wrap=wrap(0x6A4030,0x2E1814,11.,1.),br=brass(0xE0A848,0x8E5A1E))
    N=[(1,.255,.017),(1,.440,.023),(1,.600,.014),(-1,.345,.015),(-1,.555,.020)]
    def s(i):
        x,y,z=i.x-.012*np.sin((i.y-.1)*4.4),i.y,abs(i.z);w=W*(1-.10*np.clip((y-.1)/L,0,1));e=w-abs(x);tp=(L-y-.55*x-.018*abs(((x*38)%1)-.5));e=np.minimum(e,tp*.85)
        for sg,yy,r in N: e=np.minimum(e,(np.maximum(abs(y-yy-.2*(w-sg*x))*.92-r*.0,0)*0+np.hypot((w-sg*x)*.80,(y-yy)*1.15)-r))
        pr=np.maximum(-e,.118-y);h=.0125*(1-.28*np.clip(y/L,0,1));fu=.0045*np.exp(-(x/.011)**2)*sm(.60,.52,y);bl=np.maximum(pr,z-np.minimum(h,.0030+e*.62)+fu)*.85/K;ed=np.maximum(bl-.0006/K,(e-.0125)/K);bd=np.maximum(bl,-(e-.0125)/K)
        gu=low(i.horn([(-.118,.128,0),(-.062,.098,0),(0,.100,0),(.060,.106,0),(.104,.084,.004)],[.0100,.0140,.0165,.0145,.0110],14),i.egg((0,.102,0),(.030,.022,.024)));kn=low(i.egg((-.118,.130,0),(.0165,.0165,.0165)),i.egg((.106,.082,.004),(.0165,.0165,.0165)),i.torus(.068,.0190,.0052),i.torus(-.076,.0190,.0052))
        gr=i.rod((0,-.080,0),(0,.085,0),.0165,.0185);pm=low(i.egg((0,-.108,0),(.031,.031,.023)));cp=low(i.egg((0,-.108,0),(.0165,.0165,.0270)))
        return [(bd,'iron'),(ed,'bit'),(gu,'dk'),(low(kn,cp),'br'),(gr,'wrap'),(pm,'dk')]
    return s
def stuck(i,a,d,L,k0=.4):
    """застрявшая стрела: (древко, перья чётные, перья нечётные)"""
    a=np.array(a,float);d=un(d);at=lambda u:tuple(a+d*u);T=[[],[]];n0=un(np.cross(d,[0,1.,.2]));n1=np.cross(d,n0)
    for k in range(3): q=k*2.094+k0;n=n0*np.cos(q)+n1*np.sin(q);T[k%2].append(i.leaf(at(L-.115),tuple(d+n*.16),tuple(np.cross(d,n)),.120,.0235,.0))
    return i.rod(at(-.02),at(L),.0062),low(*T[0]),low(*T[1])
@thing('oldshield',(-.34,-.34,-.06),(.34,.34,.34),5000,cell=.0150)
def oldshield(m):
    base=RF.THINGS['roundshield'][0](m,(0xD0701E,0x8E3E12),(0xEADCBC,0xB49C74))
    m.update(iron=rusty(0x8494AA,0x505E74,cover=.63),boss=rusty(0xAEBCD0,0x6E7C92,cover=.68),nail=brass(0xE0A848,0x8E5A1E),raw=Mat(cloudy(0xE4BC82,0xB0824E,9),shine=.15),wood=Mat(grain(0xD8B07A,0x8E6238,1,6.),shine=.3),f1=feather_mat(0xE84A3A,0x8E1E22),f2=feather_mat(0xF8EEDC,0xBCAA8C))
    def s(i):
        x,y,z=i.x,i.y,i.z;j=.020*np.sin(x*62+1.)+.012*np.sin(x*117+y*30);b1=np.sqrt(((x-.205)/.112)**2+((y-.215)/.120)**2)*.112-.112+j*.7;b2=np.sqrt(((x+.265)/.060)**2+((y+.165)/.055)**2)*.058-.058+j*.35;b3=np.maximum(abs(x-.086-.02*np.sin(y*30))-.0075,-(y+.02))+9*(y>.33);b=np.minimum(np.minimum(b1,b2),b3);L=[]
        for d,n in base(i): L.append((np.maximum(d,-(b+(.0 if n!='iron' else .004))/K),n))
        wd=next(d for d,n in base(i) if n=='a');wd=np.minimum(wd,next(d for d,n in base(i) if n=='b'));rw=np.maximum(np.maximum(wd+.0012/K,-(b-.0005)/K),(b-.0085)/K);L.append((rw,'raw'))
        A=stuck(i,(-.150,.110,.030),(-.22,.30,1.),.300);B=stuck(i,(.050,-.190,.030),(.30,-.16,1.),.270,1.3);return L+[(low(A[0],B[0]),'wood'),(low(A[1],B[1]),'f1'),(low(A[2],B[2]),'f2')]
    return s
def armshield(H,name,sd='.L',k=1.02,at=(.500,1.500,-.012),**o):
    s=1 if sd=='.L' else -1;N=np.array([0,.94,-.34]);X=np.array([1.,0,0]);return lay(H,'LowerArm'+sd,name,(s*at[0],at[1],at[2]),k,np.stack([X,np.cross(N,X),N],1),**o)
RF.KINDS['rust']=lambda:dict(a=rusty(0x93A6BC,0x5E6E86,0xB4643A,0x7E3E20,.63),b=rusty(0x6A7890,0x424E64,0x9A5028,0x5E2C16,.64),rim=hide(0x5E3C28,0x301C14),nail=brass(0xE0A848,0x8E5A1E))
RF.KINDS['bronze']=lambda:dict(a=bronzed(),b=bronzed(0xA85C34,0x5E2A18,cover=.56),rim=OGOLD(),nail=brass(0xFFDC88,0xB07E2C))
# ================================================================ ремни: перевязь по рёбрам и боевой пояс
@thing('baldric',(-.21,.98,-.18),(.21,1.55,.21),2600,cell=.0125)
def baldric(m,a=0x7A4C30,b=0x3E2418,met=(0xE8B04A,0x945E20),flip=1):
    m.update(le=hide(a,b),ed=hide(b,0x20120C),br=brass(*met),po=hide(0x5E3A26,0x301C12))
    def s(i):
        x,y,z=i.x*flip,i.y,i.z;rx=np.interp(y,[1.00,1.10,1.22,1.32,1.46,1.53],[.158,.150,.172,.181,.178,.120]);rz=np.interp(y,[1.00,1.10,1.22,1.32,1.46,1.53],[.128,.120,.142,.153,.143,.105]);r=np.sqrt((x/rx)**2+((z+.006)/rz)**2);h=(r-1)*np.where(abs(x)/rx>abs(z)/rz,rx,rz)*.86;q=x*.872+(y-1.290)*.489;u=-x*.489+(y-1.290)*.872
        st=np.maximum(abs(h)-.0062,abs(q)-.0230)-.0025;e=np.hypot(np.maximum(abs(h)-.002,0),abs(q)-.0230)-.0062;front=z>0;k=np.round(u/.058)*.058;nl=np.where(abs(u-.03)<.21,np.sqrt((u-k)**2+q*q+(h-.0085)**2)-.0100,9.)
        # пряжка на груди и две сумки у пояса
        f0=(.0,1.290);bu=np.where(front,np.maximum(abs(np.maximum(abs(u-.0),abs(q)*1.0)-.034)-.0065,abs(h-.0115)-.0050)-.0020,9.);tg=np.where(front,np.maximum(np.maximum(abs(q)-.0045,abs(u)-.036),abs(h-.0145)-.004),9.)
        P=[];C=[]
        for u0 in(-.150,-.085): b=np.where(front,np.sqrt(np.maximum(abs(u-u0)-.016,0)**2+np.maximum(abs(q)-.018,0)**2+np.maximum(abs(h-.022)-.010,0)**2)-.0100,9.);P.append(b);C.append(np.where(front,np.sqrt((u-u0)**2+(q+.004)**2+(h-.0425)**2)-.0080,9.))
        nl=np.where((abs(u)<.045)&front,9.,nl);return [(st/K*.85,'le'),(e/K*.85,'ed'),(low(*P)/K*.85,'po'),(low(bu,tg,nl,*C)/K*.8,'br')]
    return s
@thing('warbelt',(-.24,-.21,-.20),(.24,.075,.24),3000,cell=.0125)
def warbelt(m,le=(0x7A4C30,0x3E2418),met=(0xE8B04A,0x945E20),R=.166,zk=.86,skullb=True):
    """широкий пояс: прострочка, череп вместо пряжки, сбоку кошель и связка костей на шнуре"""
    m.update(le=hide(*le),ed=hide(le[1],0x20120C),br=brass(*met),po=hide(0x8A5E3C,0x4A2E1C),bo=bone(),vo=Mat(0x1A1210,shine=.05),so=spirit())
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z/zk);r=np.hypot(x,z/zk);h=(r-R)*np.interp(abs(np.cos(a)),[0,1],[1.,zk]);b=np.maximum(abs(h)-.0075,abs(y)-.0290)-.0025;e=np.hypot(np.maximum(abs(h)-.003,0),abs(y)-.0290)-.0072;t=np.round(a/(np.pi/9))*(np.pi/9);nl=np.sqrt(((a-t)*R)**2+y*y+(h-.0105)**2)-.0092;nl=np.where(abs(a)<.36,9.,nl)
        o=[(b/K*.85,'le'),(e/K*.85,'ed')];G=[nl/K*.8]
        if skullb:
            q=(abs(x)/.62,(y-.002)/.62,(z-R*zk-.004)/.62);d=blend(egg(q,(0,.016,.0),(.056,.052,.044)),egg(q,(0,-.034,.014),(.034,.030,.026)),.016);d=smax(d,-egg(q,(.022,.006,.044),(.0165,.0155,.022)),.004);d=smax(d,-egg(q,(0,-.020,.044),(.006,.011,.014)),.003)
            for k in(-1,0,1): d=smax(d,-(np.hypot(x/.62-k*.011,(z-R*zk-.004)/.62-.043)-.0028+np.maximum(abs(y/.62+.052)-.013,0)),.003)
            o.append((d*.62/K,'bo'));o.append((low(ball(q,(.022,.004,.026),.0125))*.62/K,'so'));G.append((np.maximum(abs(np.hypot(x,(y+.002)*1.05)-.046)-.0060,abs(z-R*zk-.0045)-.0065)-.002)/K*.8)
        cx,cz=np.sin(-1.25)*(R+.030),np.cos(-1.25)*(R+.030)*zk;p=blend(i.egg((cx,-.075,cz),(.038,.044,.032)),i.egg((cx,-.034,cz),(.024,.020,.020)),.05);o.append((np.minimum(p,i.torus(-9.,.01,.01)),'po'));G.append(low(i.egg((cx*1.13,-.052,cz*1.13+.004),(.0100,.0100,.0100))))
        X,Z=np.sin(1.05)*(R+.016),np.cos(1.05)*(R+.016)*zk;B=[]
        for k,(dx,l,t0) in enumerate(((-.022,.105,-.10),(.004,.140,.05),(.028,.090,.20))): p0=(X+dx*.6,-.034,Z-dx*.35);p1=(X+dx+t0*.06,-.040-l,Z-dx*.5+.008);B+=[i.rod(p0,p1,.0078,.0064),i.egg((p1[0]-.007,p1[1],p1[2]),(.0105,.0100,.0095)),i.egg((p1[0]+.007,p1[1],p1[2]),(.0105,.0100,.0095)),i.egg(p0,(.0105,.0095,.0095))]
        o.append((low(*B),'bo'));o.append((low(*G),'br'));return o
    return s
# ================================================================ страж склепа: шлем, гребень, кираса, наручи и поножи
@thing('crypthelm',(-.22,-.24,-.24),(.22,.30,.24),5600,cell=.0135)
def crypthelm(m):
    """глухой бронзовый шлем: глаза и щель для рта прорезаны, по прорезям и брови золотая кайма, внизу шея в пластинах"""
    m.update(br=bronzed(),dk=bronzed(0xA85C34,0x5E2A18,cover=.54),go=OGOLD(),nail=brass(0xFFE09A,0xB88830),inn=Mat(0x140E12,shine=.05))
    def s(i):
        x,y,z=abs(i.x),i.y,i.z;D=blend(i.egg((0,.072,-.018),(.170,.170,.186)),i.egg((0,-.045,-.012),(.158,.170,.176)),.16);d=D*K
        # прорези в плане: глаза косые, щель расходится книзу
        ex,ey=x*.90+(y-.018)*.43,(y-.018)*.90-x*.43;eye=(np.hypot((ex-.060)/.046,(ey+.022)/.0225)-1)*.0225;sl=np.maximum(x-(.0135+.050*sm(-.055,-.150,y)),y+.012);op=np.minimum(eye,sl);op=np.where(z>0,op,.3)
        bot=-.158+.040*sm(.02,.15,z)*sm(.02,.11,x)+.030*sm(-.02,-.14,z);sh=np.maximum(np.maximum(d,-(d+.0150)),-op);sh=np.maximum(sh,bot-y);inn=np.maximum(np.maximum(d+.0145,-(d+.0215)),-(op+.004));inn=np.maximum(inn,bot+.012-y)
        rim=np.hypot(d+.001,op-.0040)-.0052;rim=np.maximum(np.where(z>.0,rim,9.),bot+.004-y);low_=np.hypot(d+.002,y-bot-.006)-.0088;low_=np.maximum(low_,-(op-.006))
        bw=np.where(z>0,np.sqrt(np.maximum(abs(eye-.0215)-.0065,0)**2+np.maximum(abs(d-.004)-.0085,0)**2)-.0035,9.);bw=np.maximum(bw,-ey-.018);bw=np.maximum(bw,x-.118)
        nz=np.maximum(np.maximum(x-.0125*(1-.3*sm(.02,.09,y)),np.maximum(y-.110,-.004-y)),abs(d-.004)-.0095)*.9
        rg=np.maximum(np.maximum(x-.0155,abs(d-.006)-.0130),-(y-.105)+.9*np.maximum(-z-.05,0)*0)-.0025;rg=np.maximum(rg,-(z+.0)*0-(y+.02));rg=np.where((z>0)&(y<.105),9.,rg)
        t=np.arctan2(x,z);q=np.round((t-.28)/.42)*.42+.28;nl=np.sqrt((d-.0060)**2+((t-q)*.165)**2+(y-.118+.05*(1-np.cos(t))*.5)**2)-.0085;bd=np.maximum(abs(d-.001)-.0055,abs(y-.118+.05*(1-np.cos(t))*.5)-.0165)-.0020
        w=np.where(x>.095,np.sqrt((d-.0045)**2+(y+.045)**2+(z-.040)**2)-.0135,9.)
        return [(sh/K*.85,'br'),(inn/K*.85,'inn'),(bd/K*.85,'dk'),(low(rim,low_,bw,nz,rg)/K*.8,'go'),(low(nl,w)/K*.8,'nail')]
    return s
@thing('crypthair',(-.075,.02,-.42),(.075,.45,.24),4200,cell=.0135)
def crypthair(m,cols=(0x0E4A48,0x2AA08E,0xB4FFD8)):
    """гребень: жёсткая грива из прядей по золотому гнезду, кончики светятся душой"""
    A,B,C=[rgb(c) for c in cols];q=lambda p:(np.hypot(p[1]*K-.05,p[2]*K+.02)-.19)/.17
    m.update(ha=Mat(lambda p:mix(mix(A,B,sm(.05,.55,q(p))[:,None]),C,sm(.55,1.,q(p))[:,None])*(.80+.4*strands((p[0]*1.,p[1],p[2]),9.))[:,None],shine=.25,edge=.4),go=OGOLD(),dk=bronzed(0xA85C34,0x5E2A18,cover=.54));g=np.random.default_rng(5);S=[]
    for k,a in enumerate(np.radians(np.linspace(62,-52,15))):
        u=np.array([0,np.cos(a),np.sin(a)]);b=np.array([0,.066,-.018])+u*np.array([1,.176,.192]);t=np.array([0,-np.sin(a),np.cos(a)]);L=(.150+.045*np.sin(k/14*np.pi))*g.uniform(.92,1.1)
        for s_ in((-1,1) if k%2 else (0,)): sx=s_*.012;S.append(([tuple(b-u*.02+[sx,0,0]),tuple(b+u*L*.45-t*.004+[sx*1.7,0,0]),tuple(b+u*L*.80-t*.030+[sx*2.2,0,0]),tuple(b+u*L-t*(.085+.02*(k%3))+[sx*2.0,0,0])],[.0150,.0200,.0160,.0012]))
    def s(i):
        x,y,z=abs(i.x),i.y,i.z;d=i.egg((0,.066,-.018),(.170,.176,.192))*K;a=np.arctan2(z+.018,y-.066);ba=np.maximum(np.maximum(x-.0230,abs(d-.010)-.0160),abs(a-.06)-1.10)-.003;tp=np.maximum(np.hypot(x-.0215,d-.0270)-.0062,abs(a-.06)-1.12);k=np.round(a/.24)*.24;nl=np.sqrt((x-.0250)**2+((a-k)*.19)**2+(d-.010)**2)-.0070;nl=np.maximum(nl,abs(a-.06)-1.08)
        return [(low(*[i.horn(P,R,6) for P,R in S]),'ha'),(ba/K*.85,'dk'),(low(tp,nl)/K*.8,'go')]
    return s
@thing('cuirass',(-.25,-.21,-.23),(.25,.20,.25),4800,cell=.0145)
def cuirass(m):
    """расколотая кираса: пластины грудных мышц, вдоль рёбер золотые прутья, посреди душа в оправе, низ выломан"""
    m.update(br=bronzed(),dk=bronzed(0xA85C34,0x5E2A18,cover=.54),go=OGOLD(),nail=brass(0xFFE09A,0xB88830),inn=Mat(0x1C1216,shine=.05),so=spirit(),le=hide(0x6A4028,0x36201A))
    def s(i):
        x,y,z=abs(i.x),i.y,i.z;X=i.x;D=blend(i.egg((0,-.010,-.004),(.222,.215,.178)),i.egg((.082,.040,.075),(.104,.078,.100),True),.12);d=D*K;nk=np.sqrt((x/.110)**2+((z-.020)/.115)**2);top=.120-.050*np.clip(nk-1,-1,1)*0;ho=np.maximum((np.hypot(x-.250,(y-.060)*.92)-.088),-9.)
        jag=.020*np.sin(X*46+.8)+.013*np.sin(X*91+z*20);bt=-.070+jag+.05*np.clip(abs(z),0,.2)-.030*np.exp(-(x/.05)**2)*(z>0);sh=np.maximum(np.maximum(d,-(d+.0140)),np.maximum(bt-y,-ho));sh=np.maximum(sh,y-.150);sh=np.maximum(sh,-((nk-1)*.11+9*(y<.085)));inn=np.maximum(np.maximum(d+.0135,-(d+.0205)),np.maximum(bt+.004-y,-ho-.004));inn=np.maximum(inn,y-.145)
        ne=np.where(y>.05,np.hypot(d-.0005,(nk-1.05)*.105)-.0095,9.);ne=np.maximum(ne,.085-y);ar=np.hypot(d+.001,ho-.005)-.0080;ar=np.maximum(ar,np.maximum(bt+.01-y,y-.150));ce=np.where(z>0,np.maximum(np.hypot(x,d-.001)-.0075,np.maximum(y-.090,bt+.006-y)),9.)
        rb=[]
        for k in range(3): yy=.052-.050*k+.33*x-1.5*np.maximum(x-.06,0)**2*2;rb.append(np.where(z>0,np.maximum(np.hypot(d-.0015,(y-yy)*.92)-.0062,np.maximum(.046-x,x-.150)),9.))
        c=[X,y-.018,z-.168];p=np.hypot(c[0],c[1]);go=low(np.maximum(p-.046,abs(c[2])-.012)-.003,np.hypot(p-.044,c[2]-.012)-.0075);ge=np.sqrt(p*p+((c[2]-.010)/.75)**2)-.0335
        for k in range(8): a=k*np.pi/4+np.pi/8;go=np.minimum(go,np.sqrt((c[0]-.057*np.cos(a))**2+(c[1]-.057*np.sin(a))**2+(c[2]-.002)**2)-.0098)
        st=np.maximum(np.where(z<.0,np.maximum(abs(d-.004)-.006,abs(y-.0)-.018),9.),-ho)-.002;nl=low(*[np.sqrt((x-a)**2+(y-b)**2+(d-.003)**2)-.0085 for a,b in((.120,.108),(.172,-.030),(.155,-.058))])
        return [(sh/K*.85,'br'),(inn/K*.85,'inn'),(low(ne,ar,ce,*rb,go)/K*.8,'go'),(ge/K*.8,'so'),(st/K*.8,'le'),(nl/K*.8,'nail')]
    return s
@thing('limbplate',(-.115,-.03,-.115),(.115,.36,.135),1700,cell=.0125)
def limbplate(m,L=.30,r0=.072,r1=.058,cop=1.,spike=1):
    """наруч или понож: ось y от локтя к кисти, на суставе чашка с шипом, по краям золото, вдоль ребро"""
    m.update(br=bronzed(),dk=bronzed(0xA85C34,0x5E2A18,cover=.54),go=OGOLD(),sp=hornmat(0x6A5442,0xD8C49A,0xFFF4DC,lambda p:p[2]*1.,.30,.52))
    def s(i):
        t=np.clip((i.y-.05)/(L-.05),0,1);r=np.hypot(i.x,i.z);R=r0+(r1-r0)*t+.012*np.maximum(np.sin(np.pi*t),0)**1.5;a=np.arctan2(i.x,i.z);e=r-R-.0075*np.exp(-(a/.24)**2);b=np.maximum(e,np.maximum(.055-i.y,i.y-L));bk=np.maximum(np.maximum(r-R-.0045,abs(((i.y-.05)/(L-.05)*3.)%1-.5)*(L-.05)/3-.0135+9*(abs(i.y-.05-(L-.05)*.5)>(L-.05)*.42)),-9)
        ri=low(np.hypot(e+.002,i.y-.058)-.0098,np.hypot(e+.002,i.y-L+.004)-.0098);cp=i.egg((0,.018,.030),(.058*cop,.056*cop,.056*cop));cr=(np.hypot(np.hypot(i.x,i.y-.018)-.046*cop,i.z-.056)-.0075);th=i.horn([(0,.018,.075),(0,.026,.105),(0,.044,.130)],[.0170,.0110,.0010],6)
        return [(b/K*.85,'br'),(bk/K*.85,'dk'),(cp,'br'),(low(ri,cr)/K*.8,'go')]+([(th,'sp')] if spike else [])
    return s
def limb(H,bn,a,b,face,k=1.,*w):
    """надеть пластину на кость от a к b, ребром наружу"""
    a=np.array(a,float);y=un(np.array(b,float)-a);z=un(np.array(face,float)-y*(np.array(face,float)@y));return lay(H,bn,'limbplate',a,k,np.stack([np.cross(y,z),y,z],1),*w)
# ================================================================ щит-надгробие
@thing('graveshield',(-.31,-.43,-.07),(.31,.40,.13),6200,cell=.0165,relief=('st','fi'))
def graveshield(m):
    """плита с погоста: дуга сверху, кайма, выбитый огонь горит душой, трещины, скол, мох, железные скобы"""
    m.update(st=Mat(cloudy(0xA4ACB6,0x6E7686,3.4),shine=.2,edge=.8,rise=lambda p:.022*fbm(p[0]*6,p[1]*6,p[2]*6,3)),fi=Mat(cloudy(0x868E9C,0x565E70,3.4),shine=.15,edge=.6,rise=lambda p:.026*fbm(p[0]*8,p[1]*8,p[2]*8,3)),dk=Mat(0x2A2C38,shine=.05),mo=Mat(cloudy(0x9CD050,0x3E7E2A,9),shine=.05,edge=.35),ir=rusty(0x6E7686,0x3C4250,cover=.52),nail=brass(0xE8B04A,0x945E20),so=spirit(.8))
    FL=Shape(smooth([(0,-.80),(.44,-.66),(.60,-.26),(.44,.14),(.20,.34),(.16,.92),(-.14,.52),(-.32,.24),(-.42,.40),(-.62,-.10),(-.50,-.60)],8));IN=Shape(smooth([(0,-.72),(.26,-.56),(.30,-.30),(.10,-.02),(.02,.22),(-.16,-.06),(-.30,-.34),(-.24,-.60)],8));CR=[[(.200,-.230),(.130,-.180),(.150,-.120),(.085,-.085)],[(.130,-.180),(.075,-.215)],[(-.215,.100),(-.150,.125),(-.135,.185),(-.080,.205)],[(-.235,-.140),(-.165,-.160),(-.150,-.205)]]
    def s(i):
        x,y,z=i.x,i.y,i.z;zc=-.20*x*x;Z=z-zc;W=.232;d2=np.where(y>.130,np.hypot(x,y-.130)-W,np.maximum(abs(x)-W,-y-.350));sk=.012*np.sin(y*23+1)*np.sin(x*17)
        chip=np.minimum(np.minimum(np.hypot(x-.235,y-.255)-.062+sk,np.hypot(x+.245,y+.010)-.030+sk),np.hypot(x-.215,y+.365)-.050+sk);d2c=np.maximum(d2,-chip*.9);be=np.clip(d2c+.020,0,.020)*.55
        sl=np.maximum(d2c,abs(Z)-.034+be);fr=np.maximum(np.maximum(abs(d2+.0290)-.0195,abs(Z-.034)-.0145),-chip*.9)-.003;fi=np.maximum(d2+.052,abs(Z-.0350)-.004)
        cr=np.full_like(x,9.)
        for P in CR:
            for a,b in zip(P[:-1],P[1:]): ax,ay=a;bx,by=b;ex,ey=bx-ax,by-ay;t=np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey),0,1);cr=np.minimum(cr,np.hypot(x-ax-ex*t,y-ay-ey*t))
        cv=np.maximum(cr-.0062,-(Z-.010));st=np.maximum(np.minimum(sl,fr),-cv);fi=np.maximum(fi,-cv);u,v=(x)/.150,(y-.045)/.200;fo=FL(u,v)*.150;fl=np.maximum(abs(fo+.004)-.0085,abs(Z-.0400)-.0085)-.0025;gl=np.maximum(IN(u,v)*.150,abs(Z-.0385)-.0060)-.0020
        pl=box((x,y,Z),(0,-.375,.004),(.262,.034,.046),.012);pl=np.maximum(pl,-(np.hypot(x-.262,y+.350)-.034+sk));p2=box((x,y,Z),(0,-.334,.002),(.247,.014,.041),.008);st=np.minimum(st,np.minimum(pl,p2))
        ir=[];nl=[]
        for yy in(-.262,): ir.append(np.maximum(np.maximum(abs(y-yy)-.0230,abs(Z)-.0475),abs(x)-.248)-.003);nl+=[np.sqrt((abs(x)-a)**2+(y-yy)**2+(Z-.0520)**2)-.0115 for a in(.070,.200)]
        ir.append(np.maximum(np.maximum(abs(x)-.024,abs(Z+.0)-.050),abs(y-.350)-.034)-.003);nl.append(np.sqrt(x*x+(y-.345)**2+(Z-.0540)**2)-.0120)
        M_=[]
        for a,b,r in((-.215,-.300,.040),(-.170,-.322,.034),(-.120,-.326,.026),(-.236,-.235,.024),(.170,.262,.036),(.125,.298,.034),(.205,.215,.026),(.080,.322,.022)): M_.append(np.sqrt((x-a)**2+(y-b)**2+((Z-.040)/.55)**2)-r)
        mo=M_[0]
        for q in M_[1:]: mo=blend(mo,q,.016)
        mo=(mo-.010*fbm(i.p[0]*17,i.p[1]*17,i.p[2]*17,2)+.005)*.7;gr=np.maximum(np.hypot(x,(z+.052))-.014,abs(y)-.10)
        return [(st/K*.85,'st'),(fi/K*.85,'fi'),(fl/K*.8,'nail'),(gl/K*.8,'so'),(low(*ir)/K*.85,'ir'),(low(*nl)/K*.8,'nail'),(mo/K,'mo')]
    return s
# ================================================================ булава: в сердцевине меж перьев тлеет душа
@thing('cryptmace',(-.16,-.31,-.16),(.16,.84,.16),4600,cell=.0135)
def cryptmace(m):
    m.update(ir=rusty(0x98A2B4,0x5A6478,cover=.62),ed=Mat(0xD6E0EA,metal=True,rise=hammered(.6),rough=.2),pole=pole(0x6A4838,0x33201C),wrap=wrap(0x4E3A68,0x241834,10.,1.),go=OGOLD(),so=spirit(.9))
    def s(i):
        r=np.hypot(i.x,i.z);y=i.y;j=i.fold(6);R=np.interp(y,[.440,.470,.540,.610,.680,.705],[.040,.090,.140,.126,.062,.034]);t=np.clip((j.x-.03)/.11,0,1);e=(R-j.x)*.85;f=np.maximum(np.maximum(-e,np.maximum(.440-y,y-.705)),abs(j.z)-np.minimum(.0125,.0025+np.maximum(e,0)*.55));f=np.maximum(f,-(np.hypot(j.x-.074,(y-.565)*1.)-.0195));ed=np.maximum(f-.0008,e-.011);fb=np.maximum(f,-(e-.011))
        co=np.maximum(r-(.034+.010*np.sin((y-.44)/.26*np.pi)),np.maximum(.445-y,y-.700));sh=i.rod((0,-.250,0),(0,.440,0),.0195,.0215);wr=np.maximum(i.helix(.0200,9.,.0078,-.200,.130),-9.);pm=turned(i,[-.300,-.288,-.246,-.226],[.010,.036,.038,.022]);tp=i.crystal((0,.715,0),(0,.820,0),.0300,6,.80)
        rg=low(*[i.torus(a,b,.0085) for a,b in((-.215,.0245),(.150,.0250),(.300,.0255),(.425,.0330),(.448,.0410),(.702,.0390))],turned(i,[.400,.410,.440,.452],[.026,.038,.040,.030]),turned(i,[.698,.704,.722,.732],[.030,.038,.036,.024]))
        return [(fb/K*.85,'ir'),(ed/K*.85,'ed'),(co/K*.85,'so'),(sh,'pole'),(wr,'wrap'),(low(rg),'go'),(low(pm),'ir'),(tp,'ed')]
    return s
# ================================================================ лучник: капюшон, олений череп, костяной лук
def peaked(name,a,b,l,h):
    """остроконечный капюшон: острый хвост на затылке, от него расходятся складки, по макушке прострочен золотой шов, у шеи сукно собрано"""
    f,lo,hi,tris,kw=crowns.ITEMS['foxhood'];g=RF.swap(f,dict(fox=cloth(a,b,3.,.12),lin=cloth(*l,4.),hem=brass(*h)),('ear','pale','tip','st','back','lace'))
    def made(m):
        s=g(m)
        def q(i):
            x,y,z=i.x,i.y,i.z;o=[];tail=i.horn([(0,1.835,-.100),(0,1.812,-.190),(.006,1.752,-.262),(.014,1.668,-.300)],[.084,.056,.029,.006],12);fa=np.arctan2(x,y-1.60);w=sm(.02,-.11,z)      # w: складки только сзади
            fo=(.0085*np.cos(fa*9+1.2*np.sin(z*22))*w*sm(1.56,1.70,y)+.0070*np.sin((y+.55*abs(x)-.30*z)*78)*w*sm(1.74,1.62,y)+.0040*np.cos(fa*17+2.)*w+.0125*w)/K          # складки только наружу: иначе сквозь них проступит подкладка
            inner=dict((n,d) for d,n in s(type(i)((x*1.08/K,((y-1.72)*1.08+1.72-Y0)/K,(z*1.08)/K))))['lin']      # подкладка отступает внутрь: грубая копия капюшона ею не протыкается
            for d,n in s(i):
                if n=='lin': d=inner
                if n=='fox':
                    d=blend(d,np.maximum(tail,(z+.02)/K),.13)-fo;D=d*K;o.append((np.maximum(np.maximum(np.maximum(abs(x)-.0105,abs(D-.0020)-.0062),1.53-y),z-.150)/K*.85,'hem'));k=np.round((z+y)/.036)*.036;o.append((np.maximum(np.hypot(abs(x)-.0195,(z+y-k)*.62)-.0036,abs(D-.0005)-.0040)/K*.8,'hem'))
                o.append((d,n))
            return o
        return q
    ST.HATS[name]=(made,(-.25,1.43,-.36),(.25,1.98,.21),5600,kw)
peaked('gravehood',0xC43E54,0x7E1E34,(0x33101C,0x1C0810),(0xE8B85A,0x9A6A20))
peaked('soulhood',0x309C80,0x165C4C,(0x0C2622,0x061614),(0xF0C868,0xA87626))
@hat('stagskull',(-.33,1.82,-.17),(.33,2.36,.30),6000,cell=.0135)
def stagskull(m):
    """череп оленя надо лбом: глазницы, нос, зубы, ветвистые рога с тёмным корнем, подвески"""
    m.update(bo=bone((),1.02),vo=Mat(0x1E1416,shine=.05),to=Mat(0xF2E4C0,shine=.5),so=spirit(.8),ho=hornmat(0x5A4032,0xB08C62,0xFFF0D0,lambda p:np.hypot(p[0]*.8,p[1]-.62)*1.,.10,1.75),go=OGOLD(),cd=hide(0x5A2A26,0x2A1212))
    m['ho'].rise=lambda p:.030*fbm(p[0]*20,p[1]*7,p[2]*20,2)
    M1=[(.042,1.962,-.010),(.088,1.998,-.050),(.160,2.045,-.070),(.222,2.130,-.055),(.240,2.225,-.015),(.205,2.325,.030)];TI=[[(.098,2.004,-.054),(.090,2.055,.000),(.070,2.120,.045)],[(.180,2.066,-.068),(.245,2.080,-.050),(.302,2.130,-.005)],[(.228,2.160,-.045),(.200,2.215,-.080),(.190,2.290,-.120)],[(.240,2.215,-.018),(.275,2.255,.010),(.292,2.320,.030)]]
    def s(i):
        x,y,z=abs(i.x),i.y,i.z;d=blend(i.egg((0,1.945,.030),(.070,.052,.082)),i.rod((0,1.935,.085),(0,1.880,.240),.050,.024),.12);d=blend(d,i.horn([(.030,1.955,.085),(.062,1.958,.075),(.074,1.930,.055)],[.018,.020,.016],7,True),.05);d=blend(d,i.horn([(.052,1.918,.110),(.042,1.900,.160),(.026,1.880,.215)],[.018,.014,.010],7,True),.04)
        d=smax(d,-i.egg((.058,1.936,.100),(.024,.021,.030),True),.02);d=smax(d,-i.egg((.012,1.896,.250),(.0085,.012,.030),True),.012);d=d+.012*np.exp(-(x/.0035)**2)*(z>.06);pe=blend(i.egg((.044,1.962,-.006),(.024,.018,.024),True),d,.05)
        te=low(*[i.egg((.026+.012*t,1.868+.030*t,.215-.075*t),(.0070,.0120,.0085),True) for t in np.linspace(0,1,5)]);vo=low(i.egg((.050,1.934,.092),(.018,.016,.020),True));ey=i.egg((.056,1.936,.104),(.0088,.0088,.0088),True)
        h=blend(i.horn(M1,[.0250,.0225,.0200,.0170,.0125,.0014],20,True),low(*[i.horn(P,[.0165,.0125,.0014],8,True) for P in TI]),.03);bu=low(*[i.egg((.044+.026*np.cos(a),1.972+.006*np.sin(a*2),-.012+.026*np.sin(a)),(.0095,.0085,.0095),True) for a in np.linspace(0,2*np.pi,9)[:-1]])
        co=low(i.rod((.215,2.114,-.058),(.224,2.140,-.052),.0215,.0210,True));cd=low(i.rod((.196,2.090,-.062),(.200,2.010,-.058),.0036,None,True),i.rod((.262,2.090,-.035),(.264,2.030,-.030),.0036,None,True));fe=low(i.egg((.200,2.000,-.058),(.0125,.0150,.0125),True),i.egg((.264,2.022,-.030),(.0105,.0125,.0105),True))
        return [(low(d,pe),'bo'),(vo,'vo'),(te,'to'),(ey,'so'),(low(h,bu),'ho'),(low(co,fe),'go'),(cd,'cd')]
    return s
RF.armed('bonebow','longbow',dict(wood=Mat(cloudy(0xF6E8C8,0xB89A6C,6.),shine=.5,edge=.8,rise=lambda p:.022*fbm(p[0]*14,p[1]*5,p[2]*14,2)),gold=Mat(cloudy(0x4FDC9A,0x1F7A64,6.),shine=.7,edge=.8),wrap=wrap(0x7A2436,0x360E18,10.,1.)),('leaf','gem'),3400)
QUIV=dict(hide=Mat(cloudy(0x5E3E34,0x2E1C1A,4),shine=.4,rise=lambda p:.012*fbm(p[0]*8,p[1]*8,p[2]*8,3)),f1=feather_mat(0x7CF0B0,0x23806A),f2=feather_mat(0xF4ECD8,0xB0A080),gem=gem(0x46E89A))
# ================================================================ чародей: венец и ворот из рёбер, рукава, посох
@hat('ribcrown',(-.36,1.70,-.22),(.36,2.24,.24),5000,cell=.0140)
def ribcrown(m):
    m.update(bo=hornmat(0x8A6E4E,0xE0CCA0,0xFFF6E0,lambda p:np.hypot(p[0],p[1]+.05),.75,1.75),go=OGOLD(),so=spirit(.9),dk=bronzed(0xB07038,0x5E3218,cover=.62));S=[];B=[]
    for a,l,r in((0,.225,.0250),(.42,.195,.0225),(.82,.165,.0205),(1.20,.135,.0185),(1.55,.105,.0160)):
        u=np.array([np.sin(a),np.cos(a),0]);b=np.array([np.sin(a)*.150,1.742+np.cos(a)*.186,.060-.030*abs(np.sin(a))]);S.append(([tuple(b-u*.02),tuple(b+u*l*.40+[0,0,-.022]),tuple(b+u*l*.78+[0,0,-.012]),tuple(b+u*l+[0,0,.034])],[r,r*.92,r*.62,.0014],a>0));B.append((tuple(b+u*.012),r,a>0))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,y-1.742);q=np.hypot(x/.152,(y-1.742)/.188);zz=z-.060+.030*abs(np.sin(a));bd=np.maximum(np.sqrt(np.maximum(abs(q-1)*.165-.0085,0)**2+np.maximum(abs(zz)-.0135,0)**2)-.0040,abs(a)-1.86);e=np.maximum(np.hypot((q-1)*.165-.004,abs(zz)-.0150)-.0056,abs(a)-1.88)
        co=low(*[np.maximum(i.egg(c,(r+.0085,r+.0060,r+.0085),t),-9) for c,r,t in B]);h=low(*[i.horn(P,R,9,t) for P,R,t in S])
        g,j=brooch(i,(0,1.930,.082),(0,.10,1),.0360);return [(bd/K*.85,'dk'),(low(e/K*.8,co,g),'go'),(h,'bo'),(j,'so')]
    return s
@thing('bonecollar',(-.30,-.10,-.26),(.30,.24,.27),4600,cell=.0150)
def bonecollar(m):
    m.update(bo=hornmat(0x9A7E5A,0xE6D4AA,0xFFF8E6,lambda p:p[1]*1.,-.05,.78),le=cloth(0x2A9070,0x114A3C,5.),go=OGOLD(),so=spirit(.85));S=[]
    for a in np.radians((28,62,96,130,163)):
        u=np.array([np.sin(a),0,np.cos(a)]);b=np.array([u[0]*.178,.0,u[2]*.138-.004]);l=.085+.095*sm(.4,2.2,np.array(a));l=float(l);S.append(([tuple(b-[0,.03,0]),tuple(b+u*.030+[0,l*.35,0]),tuple(b+u*.052+[0,l*.75,0]),tuple(b+u*.034+[0,l*1.12,0])],[.0175,.0195,.0145,.0012]))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x/.178,(z+.004)/.138);r=np.hypot(x/.178,(z+.004)/.138);h=(r-1)*.150;yy=y+.022*np.cos(a)+.010*np.cos(a*2);t1=np.sqrt(np.maximum(abs(h-.006)-.012,0)**2+np.maximum(abs(yy+.020)-.026-.006*np.cos(a*10),0)**2)-.0075;go=low(np.hypot(h-.012,yy-.012)-.0100,np.hypot(h-.016,yy+.052+.006*np.cos(a*10))-.0075)
        k=np.round((a-.0)/(np.pi/7))*(np.pi/7);st=np.sqrt((h-.024)**2+((a-k)*.155)**2+(yy+.020)**2)-.0105;g,j=brooch(i,(0,-.045,.168),(0,.12,1),.0390);return [(t1/K*.85,'le'),(low(go/K*.8,st/K*.8,g),'go'),(low(*[i.horn(P,R,9,True) for P,R in S]),'bo'),(j,'so')]
    return s
@thing('bellsleeve',(-.03,-.29,-.19),(.30,.17,.19),3000,cell=.0145)
def bellsleeve(m,a=(0x24826A,0x0E4238),hem=(0xF0C868,0xA87626),lin=0x0A201C):
    """широкий рукав: ось x от локтя к кисти, низ провисает, внутри темно, по краю кайма в два ряда"""
    m.update(cl=cloth(*a,4.),go=brass(*hem),li=Mat(lin,shine=.05),dk=cloth(a[1],0x07231E,4.))
    def s(i):
        L=.225;t=np.clip(i.x/L,0,1);R=.060+.044*t**1.4;yc=-.022*t**1.6;y=(i.y-yc);a=np.arctan2(i.z,-y);R=R*(1+.22*t**1.4*np.clip(np.cos(a),0,1)**1.6);r=np.hypot(y,i.z);fo=.0065*np.sin(a*8+t*2.)*sm(.15,.9,t);d=(r-R-fo)*.86;le=L+.030*np.sin(a*3+.6)*t+.020*np.clip(np.cos(a),0,1)
        sh=np.maximum(np.maximum(d,-d-.0125),np.maximum(-i.x-.012,i.x-le));li=np.maximum(np.maximum(d+.012,-d-.018),np.maximum(.02-i.x,i.x-le+.006));rm=np.hypot(d+.004,i.x-le+.002)-.0110;r2=np.hypot(d-.0015,i.x-le+.034)-.0060;cu=np.sqrt(np.maximum(abs(r-.060)-.010,0)**2+np.maximum(abs(i.x-.0)-.016,0)**2)-.005
        return [(sh/K*.85,'cl'),(li/K*.85,'li'),(low(rm,r2)/K*.85,'go'),(cu/K*.85,'dk')]
    return s
@thing('upsleeve',(-.03,-.13,-.13),(.20,.13,.13),1600,cell=.0135)
def upsleeve(m,a=(0x24826A,0x0E4238),hem=(0xF0C868,0xA87626)):
    m.update(cl=cloth(*a,4.),go=brass(*hem),dk=cloth(a[1],0x07231E,4.))
    def s(i):
        t=np.clip(i.x/.165,0,1);r=np.hypot(i.y,i.z);a=np.arctan2(i.z,i.y);R=.064+.022*np.sin(np.pi*np.clip(t*.92+.06,0,1))+.0045*np.sin(a*7+t*3)+.0050*np.sin(t*17+np.sin(a*2)*1.4);b=np.maximum(r-R,np.maximum(-i.x-.005,i.x-.172))*.85;go=low(np.hypot(r-.070,i.x-.170)-.0085,np.hypot(r-.072,i.x-.004)-.0095);return [(b/K,'cl'),(go/K*.85,'go')]
    return s
def topsleeve(H,s): return lay(H,'UpperArm'+('.L' if s>0 else '.R'),'upsleeve',(s*.158,1.433,.012),1.,np.diag([s*1.,1,1]))
def sleeve(H,s,at=.335,k=1.): return lay(H,'LowerArm'+('.L' if s>0 else '.R'),'bellsleeve',(s*at,1.432,.012),k,np.diag([s*1.,1,1]))
@thing('soulstaff',(-.17,-.80,-.17),(.19,1.14,.17),7000,cell=.0140,relief=('bark',))
def soulstaff(m):
    """посох: перевитый корень, четыре костяных когтя держат череп, из темени бьёт холодный огонь"""
    m.update(bark=weapons.bark(0x6A5060,0x2E2230),bo=bone((),1.02),sk=bone([((.047*.60,.010*.60,.112*.60),.05)],1.05),to=Mat(0xF2E4C0,shine=.5),vo=Mat(0x101812,shine=.05),so=spirit(.95),go=OGOLD(),fi=fire(.760,1.060),wrap=wrap(0x2A8A70,0x0E3A32,8.,1.));f0,_,_,_=headbone(2)
    Q=.60;c0=np.array([-.012,.715,0.])
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(z,x);W=[]
        for k in range(3): W.append([(np.cos(q+k*2.094)*.0115*(1+.5*(u>.8)),-.74+1.34*u,np.sin(q+k*2.094)*.0115*(1+.5*(u>.8))) for u,q in zip(np.linspace(0,1,12),np.linspace(0,7.5,12))])
        st=low(*[i.horn(P,[.004]+[.0150]*10+[.0180],30) for P in W]);st=blend(st,i.egg((0,.590,0),(.036,.046,.036)),.03);kn=low(i.egg((.020,-.20,.006),(.016,.022,.016)),i.egg((-.016,.36,-.012),(.017,.024,.017)));st=blend(st,kn,.03)
        # череп лицом к руке: в покое посох опущен, и лицо смотрит вверх, на игрока
        p=(z/Q,(y-c0[1])/Q,(c0[0]-x)/Q);sk=[(d*Q/K,n) for d,n in f0(p)];d=dict((n,q) for q,n in sk);C=[]
        for q,l in((.85,.165),(2.35,.190),(-2.35,.190),(-.85,.165)): u=np.array([np.cos(q),0,np.sin(q)]);C.append(i.horn([tuple(u*.018+[0,.585,0]),tuple(u*.085+[0,.610,0]),tuple(u*.128+[0,.610+l*.50,0]),tuple(u*.110+[0,.610+l,0])],[.0150,.0185,.0140,.0012],9))
        go=low(i.torus(.560,.0350,.0105),i.torus(.612,.0360,.0095),i.torus(-.120,.0270,.0065),i.torus(.110,.0270,.0065),turned(i,[-.785,-.770,-.725,-.705],[.004,.026,.030,.022]));wr=np.maximum(i.helix(.0245,10.,.0072,-.105,.098),-9.)
        fl=tongue(i,(.0,.775,.0),(0,1,0),.300,.056);f2=tongue(i,(.030,.770,.020),(.45,1,.25),.170,.032,-1);return [(st,'bark'),(d['bo'],'sk'),(d['to'],'to'),(d['vo'],'vo'),(d['so'],'so'),(low(*C),'bo'),(go,'go'),(wr,'wrap'),(low(fl,f2),'fi')]
    return s
# ================================================================ плакальщица: венок из терний с призрачными розами
@hat('thornwreath',(-.21,1.70,-.21),(.21,1.94,.21),5200,cell=.0115)
def thornwreath(m):
    m.update(st=Mat(cloudy(0x5E8E94,0x2E5660,8),shine=.3,edge=.8),lf=Mat(cloudy(0x8FD0CC,0x3E8088,8),shine=.3,edge=.6),ro=bright(lambda p:mix(rgb(0x4FC8D0),rgb(0xF0FFFC),sm(.35,.75,fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None]),.45),hr=spirit(.9));g=np.random.default_rng(8);T=[];Lf=[];RO=[]
    P=lambda a,dr=0.,dy=0.:np.array([np.sin(a)*(.128+dr),1.805+dy+.018*np.cos(a),np.cos(a)*(.140+dr)-.010])
    for k in range(17): a=k*2*np.pi/17+.1;u=un([np.sin(a),g.uniform(-.2,.9),np.cos(a)]);b=P(a);T.append((tuple(b),tuple(b+u*g.uniform(.030,.046))))
    for a,q in((.0,.030),(.62,.024),(-.66,.025),(1.55,.021),(-1.62,.022),(2.7,.022)): RO.append((P(a,.012,.010),un([np.sin(a),.35,np.cos(a)]),q));Lf+=[(P(a+w,.010,-.002),un([np.sin(a+w*3),.25*s_,np.cos(a+w*3)]),un([np.sin(a),.9,np.cos(a)]),q*2.0) for w,s_ in((q*7,1),(-q*7,-1))]
    def s(i):
        a=np.arctan2(i.x/.128,(i.z+.010)/.140);r=(np.hypot(i.x/.128,(i.z+.010)/.140)-1)*.134;y=i.y-1.805-.018*np.cos(a);S=[np.hypot(r-.0105*np.cos(a*5+q),y-.0105*np.sin(a*5+q))-.0070 for q in(0,2.09,4.19)];th=low(*[i.thorn(p,q,.0062) for p,q in T]);R_=[];H_=[]
        for c,n,q in RO:
            v=[i.x-c[0],i.y-c[1],i.z-c[2]];e=un(np.cross([0,1.,0],n));f=np.cross(n,e);U_,V_,W_=[sum(v[j]*w[j] for j in range(3)) for w in(e,f,n)];p=np.hypot(U_,V_);t=np.arctan2(V_,U_);d=9.
            for j,(rr,h,nn) in enumerate(((1.,.10,5),(.70,.34,4),(.42,.50,3))): k=np.abs(np.cos(t*nn/2+j*.9))**.5;rad=q*rr*(.72+.32*k);d=np.minimum(d,np.sqrt(np.maximum(p-rad*.86,0)**2+(W_-q*h-.30*np.clip(p-rad*.4,0,1))**2)-q*.125)
            R_.append(d);H_.append(np.sqrt(p*p+(W_-q*.62)**2)-q*.20)
        return [(low(*S)/K*.8,'st'),(th,'st'),(low(*[i.leaf(c,d,n,l,l*.30,.4) for c,d,n,l in Lf]),'lf'),(low(*R_)/K*.8,'ro'),(low(*H_)/K,'hr')]
    return s
@thing('mournshawl',(-.29,-.36,-.24),(.29,.13,.27),4600,cell=.0145)
def mournshawl(m):
    """рваная накидка на плечах: мягкие складки, край в лохмотьях, под горлом брошь со слезой"""
    A,B,C=rgb(0xE4FAF4),rgb(0x8CCCD0),rgb(0x3E8894)
    m.update(cl=Mat(lambda p:mix(mix(A,B,sm(-.10,-.75,p[1])[:,None]),C,sm(-.75,-1.35,p[1])[:,None])*(.86+.28*fbm(p[0]*5,p[1]*3,p[2]*5,2))[:,None],shine=.2,edge=.5),c2=Mat(lambda p:mix(B,C,sm(-.3,-1.35,p[1])[:,None]),shine=.15,edge=.5),li=Mat(0x24525E,shine=.05),si=Mat(cloudy(0xD8ECF0,0x86A6B4,6),shine=.8,edge=.9),so=bright(lambda p:mix(rgb(0x2CC8D0),rgb(0xE8FFFC),sm(.62,.70,p[2])[:,None]),.9))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x/1.18,z);r=np.hypot(x/1.18,z*1.02)
        def drape(y0,y1,off,n,ph,rag):
            t=np.clip((.075-y)/(.075-y1),0,1.1);R=np.interp(y,[-.36,-.20,-.10,-.03,.02,.055,.085],[.196,.192,.186,.166,.128,.096,.084])+off;fo=(.0085*np.sin(a*n+ph+1.2*np.sin(a*2))+.004*np.sin(a*n*2.3+ph))*sm(.15,.8,t);d=(r-R-fo)*.80;e=y1+rag*np.abs(np.sin(a*4.5+ph*1.7))**.7+.018*np.sin(a*13+ph);return np.maximum(np.maximum(d,-d-.0115),np.maximum(e-y,y-y0)),d,e
        s1,d1,e1=drape(.082,-.215,.004,8,.4,.095);s2,d2,e2=drape(.030,-.335,-.012,7,2.1,.120);li=np.maximum(np.maximum(d1+.012,-d1-.018),np.maximum(e1+.012-y,y-.07));nk=low(*[np.hypot(r-.092+.006*np.cos(a*2+k),y-.074+.014*k-.010*np.cos(a*3+k))-.0165 for k in(0,1)])
        g,j=brooch(i,(0,.005,.150),(0,.42,1),.0330);dr=blend(i.egg((0,-.052,.176),(.0135,.0170,.0110)),i.rod((0,-.045,.174),(0,-.018,.166),.0050,.0030),.02);return [(low(s1,nk)/K*.85,'cl'),(s2/K*.85,'c2'),(li/K*.85,'li'),(g,'si'),(low(j,dr),'so')]
    return s
def ghost(H,h): put(wear,H,'thornwreath');put(lay,H,'Chest','mournshawl',(0,1.455,-.006))
# ================================================================ кто что носит (зовёт dead.py; H — скелет фигуры, h — середина головы)
def skeleton(H,h):
    skull(H,h,1.06,0);put(wear,H,'rusthelm');put(hold,H,'oldsword',k=1.14);put(armshield,H,'oldshield');put(shoulder,H,-1,'rust',3,1,.12,1.02);put(lay,H,'Chest','baldric');put(lay,H,'Hips','warbelt',(0,1.020,0));put(scruff,H,(0,1.462,-.012),.126,.108,.040,(0xB85A1C,0x743010,0xEE9A3C),L=.088,seed=6);put(capes.mantle,H,0xB4481A,0xF0C060,0x3E1C10,top=1.46,bot=.74,w0=.16,w1=.29,jag=.17,wrap=.10,z1=-.24,seed=35,cord=0xC8D2E0,tris=2100)
def bonearcher(H,h):
    skull(H,h,1.02,1);put(wear,H,'gravehood');put(wear,H,'stagskull');put(RF.strung,H,'bonebow','.L');put(capes.quiver,H,(.03,1.26,-.24),-28,'klyk',QUIV);put(lay,H,'Chest','baldric',(0,0,0),1.,None,0x6A4030,0x341A16);put(lay,H,'Hips','warbelt',(0,1.020,0),1.,None,(0x6A4030,0x341A16),(0xE8B04A,0x945E20),.166,.86,False)
    put(capes.mantle,H,0xA02C42,0xE8B85A,0x3A0E1C,top=1.46,bot=.66,w0=.17,w1=.30,jag=.14,wrap=.10,z1=-.24,seed=33,cord=0xE8B85A,tris=2100)
def bonemage(H,h):
    skull(H,h,1.06,2);put(wear,H,'soulhood');put(wear,H,'ribcrown');put(lay,H,'Chest','bonecollar',(0,1.470,-.004));put(hold,H,'soulstaff')
    for s in(-1,1): put(sleeve,H,s);put(topsleeve,H,s)
    put(capes.mantle,H,0x1C6A58,0xF0C868,0x0C2A26,top=1.46,bot=.34,w0=.18,w1=.35,jag=.16,wrap=.10,z1=-.28,seed=37,cord=0xF0C868,tris=2600)
def graveguard(r,h,g,z,x,bn):
    skull(r,h+[0,.006,-.006],1.03,3);put(lay,r,'Head','crypthelm',h,1.);put(lay,r,'Head','crypthair',h,1.);p=lambda n:r.pos[r.i(n)];c=p('Chest');put(lay,r,'Chest','cuirass',c+[0,.020,.002],1.04)
    for s,sd in((1,'.L'),(-1,'.R')):
        a=p('UpperArm'+sd);put(shoulder,r,s,'bronze',4,2,.13,1.36,(abs(a[0])+.034,a[1]+.050,a[2]-.004),-13);e,w=p('LowerArm'+sd),p('Wrist'+sd);put(limb,r,'LowerArm'+sd,e+(w-e)*.02,w,(0,1,-.1),1.,.225);l,f=p('LowerLeg'+sd),p('Foot'+sd);put(limb,r,'LowerLeg'+sd,l,f,(0,0,1),1.12,.350,.078,.064,1.05,0)
    put(lay,r,bn,'cryptmace',g,1.18,np.stack([x,z,np.array([0,1.,0])],1));w=p('LowerArm.L')*.45+p('Wrist.L')*.55;N=np.array([0,.94,-.34]);X=np.array([1.,0,0]);put(lay,r,'LowerArm.L','graveshield',w+N*.085,1.,np.stack([X,np.cross(N,X),N],1))
    put(lay,r,'Hips','warbelt',(0,p('Hips')[1]+.145,p('Hips')[2]-.004),1.16)
