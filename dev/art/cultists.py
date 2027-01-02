"""Люди Огненной горы, отлитые по формулам: личины, свечной венец, серпы, шлем-бомба, корзина с горшками, лица кузнеца и горнового, борода из огня, топка, молоты.
Вещи набираются в очередь put(...) и льются разом pour(), как в ruffians.py и revenants.py. Чертежи голов начинаются в середине головы. Зовут его cult.py и fire.py."""
import numpy as np,forge,capes
import outlaws
from kiln import *
from ruffians import *
from ruffians import _run,un
import ruffians as RF,settlers as ST,revenants as RV
from settlers import THINGS,turned
from crowns import hornmat,bright
from weapons import stock,along,tongue
from greenskins import cut,TOOTH,ry
F=np.float32
HOTC=(0xFFF2B4,0xFFA62C,0xE2420C)
# ================================================================ краски и мелочи
def ember_(lit=.92,f=7.,c=(0xD8380A,0xFF8A1C,0xFFE48A)):
    """раскалённое нутро: пятнами от вишнёвого до соломенного"""
    def col(p): n=fbm(p[0]*f,p[1]*f,p[2]*f,2);return mix(mix(rgb(c[0]),rgb(c[1]),sm(.30,.52,n)[:,None]),rgb(c[2]),sm(.55,.75,n)[:,None])
    return bright(col,lit)
def flamemat(y0,y1,lit=.95,c=HOTC):
    q=lambda p:np.clip((p[1]*K-y0)/(y1-y0),0,1);return bright(lambda p:mix(mix(rgb(c[0]),rgb(c[1]),sm(.05,.45,q(p))[:,None]),rgb(c[2]),sm(.50,1.,q(p))[:,None]),lit)
def flamelet(x,y,z,h,w,lean=0.,wave=.10):
    """язык пламени, основание в нуле"""
    t=np.clip(y/h,-.1,1.1);r=np.hypot(x-lean*h*t*t-wave*h*np.sin(t*5)*t,z);R=w*np.interp(t,[0,.12,.22,.34,.55,.80,1.],[.40,.80,.97,1.,.68,.28,.02]);return np.maximum(r-R,np.maximum(-y,y-h))/K*.7
def seam(x,y,L):
    """расстояние до ломаных трещин на плоскости"""
    o=np.full_like(x,9.)
    for P in L:
        n=len(P)-1
        for j,(a,b) in enumerate(zip(P[:-1],P[1:])): e=(b[0]-a[0],b[1]-a[1]);t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e[0]**2+e[1]**2),0,1);o=np.minimum(o,np.hypot(x-a[0]-e[0]*t,y-a[1]-e[1]*t)-.0052*(1-(j+t)/n*.75))
    return o
FIRE=Shape(smooth([(0,-.80),(.44,-.66),(.60,-.26),(.44,.14),(.20,.34),(.16,.92),(-.14,.52),(-.32,.24),(-.42,.40),(-.62,-.10),(-.50,-.60)],8))
GOLD_=lambda:brass(0xF2B24A,0x9A581A)
SOOTY=lambda:black(0x5C5A68,0x2B2934,.6,1.3)
# ================================================================ огнепоклонник: личина, капюшон, свечной венец
RF.cowl('emberhood',0xB03024,0x5E1216,(0x2A1014,0x16080C),(0xF0AE48,0x9A581C))
@thing('embermask',(-.185,-.205,-.10),(.185,.205,.235),5200,cell=.0112)
def embermask(m):
    """чугунная личина: злые брови языками огня, клин носа, решётка рта; внутри горит, на скуле трещина"""
    e0=ember_().color;m.update(ir=SOOTY(),go=GOLD_(),so=bright(lambda p:mix(e0(p),rgb(0xFFD458),(.85*sm(.040,.012,np.hypot((abs(p[0])*K-.058)*.6,p[1]*K-.002))*sm(-.02,.0,p[1]*K+.03))[:,None]),.97),nail=brass(0xFFDC88,0xB07E2C));CR=[[(-.030,.142),(-.052,.108),(-.040,.080)],[(-.052,.108),(-.086,.104)],[(.112,-.004),(.088,-.030),(.092,-.056),(.066,-.078)],[(.088,-.030),(.062,-.034)]]
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;D=blend(i.egg((0,.040,-.012),(.142,.156,.156)),i.egg((0,-.062,.028),(.100,.112,.122)),.12);D=blend(D,i.egg((.072,-.026,.082),(.042,.030,.042),True),.05)
        D=blend(D,i.horn([(0,.078,.140),(0,.012,.176),(0,-.030,.190),(0,-.046,.164)],[.013,.0165,.0200,.008],10),.014);d=D*K
        ex,ey=x*.91+(y-.014)*.42,(y-.014)*.91-x*.42;eye=(np.hypot((ex-.056)/.040,(ey+.018)/.0165)-1)*.0165
        ln=-.058+3.2*x*x;mo=np.maximum(np.maximum(y-ln,-.132+.10*x-y),x-.074);bars=np.min([abs(x-a) for a in(0.,.0215,.0430,.0640)],0)-.0052;op=np.minimum(eye,np.maximum(mo,-bars));op=np.where(z>.02,op,.3);ck=np.where(z>.0,seam(X,y,CR),.3)
        sh=np.maximum(np.maximum(d,-(d+.0150)),-np.minimum(op,ck));sh=np.maximum(sh,-z-.045);inn=np.maximum(np.maximum(d+.0135,-(d+.0225)),-z-.02)
        ed=np.where(z>0,np.hypot(d+.001,mo-.004)-.0055,9.);ed=np.maximum(ed,-(eye-.004));bz=np.hypot(d+.004,z+.040)-.0095
        br=i.horn([(.006,.026,.168),(.046,.044,.164),(.092,.082,.128),(.128,.140,.076),(.140,.186,.044)],[.0085,.0165,.0165,.0110,.0012],14,True);b2=i.horn([(.030,.052,.158),(.066,.092,.142),(.088,.146,.104)],[.0070,.0100,.0010],9,True)
        nl=np.sqrt((x-.100)**2+(y+.070)**2+(d-.002)**2)-.0095;nl=np.minimum(nl,np.sqrt((x-.118)**2+(y+.012)**2+(d-.002)**2)-.0085);nl=np.minimum(nl,np.sqrt(x**2+(y-.108)**2+(d-.002)**2)-.0120)
        return [(sh/K*.85,'ir'),(inn/K*.85,'so'),(low(low(ed,bz)/K*.8,br,b2),'go'),(nl/K*.8,'nail')]
    return s
@thing('candlecrown',(-.225,-.055,-.235),(.225,.245,.235),6400,cell=.0122)
def candlecrown(m,R=.158):
    """чёрный обруч с шипами, в чашечках оплывшие свечи"""
    m.update(ir=SOOTY(),go=GOLD_(),wax=Mat(cloudy(0xFFF4DA,0xE2C08E,7.),shine=.5,edge=.35),fl=flamemat(.05,.225,c=(0xFFF0A0,0xFFB834,0xF0560E)),wk=Mat(0x2A1A16,shine=.05))
    def s(i):
        x,z=i.x,i.z/1.06;a=np.arctan2(x,z);r=np.hypot(x,z);y=i.y;ho=np.maximum(abs(r-R)-.0085,abs(y)-.0185)-.0025;rg=low(np.hypot(r-R-.008,y-.0185)-.0072,np.hypot(r-R-.008,y+.0185)-.0072)
        W=[];FL=[];CU=[];WK=[];SP=[]
        for n,ph,hh in((4,0.,.112),(4,np.pi/4,.066)):
            u,_,w=around(i,n,R+.012,1.06,0.,ph);rr=np.hypot(u,w);p=np.arctan2(w,u);h=hh+.010*np.sin(a*3+1);y1=.012
            CU.append(np.maximum(np.hypot(np.maximum(rr-.020,0),y-y1)-.0100,-9)/K*.8);dr=y1+.012+.55*hh*(.5+.5*np.sin(p*3+a*2));wx=np.maximum(rr-(.0205+.0048*sm(dr-.006,dr+.010,y)+.004*sm(.03,.0,y-y1)),np.maximum(y1-y,y-h))-.0015;W.append(np.maximum(wx,-(np.hypot(rr,y-h-.004)-.0125))/K*.8);WK.append(np.maximum(rr-.0030,np.maximum(h-.012-y,y-h-.014))/K)
            FL.append(flamelet(u,y-h-.004,w,.088 if hh>.1 else .074,.0185 if hh>.1 else .0165,.14))
        u,_,w=around(i,8,R+.002,1.06,0.,np.pi/8);SP.append(np.maximum(np.hypot(u,w*1.2)-np.interp(y,[.010,.022,.050,.066],[.024,.0210,.0062,.0006]),np.maximum(.010-y,y-.066))          # зубец растёт из обруча вверх: сквозной выглядел крестиком
                /K*.75)
        return [(ho/K*.85,'ir'),(low(rg/K*.8,*SP,*CU),'go'),(low(*W),'wax'),(low(*WK),'wk'),(low(*FL),'fl')]
    return s
@thing('embersickle',(-.105,-.22,-.05),(.44,.58,.05),3600,cell=.0118)
def embersickle(m):
    """серп: клинок волной, лезвие раскалено, на обухе шипы, у пяты золотая голова огня"""
    c0=(.175,.305);R=.205;m.update(st=Mat(cloudy(0x6A6878,0x34323E,6.),shine=.75,edge=.9,rise=hammered(1.2)),hot=bright(lambda p:mix(rgb(0xF04A0C),rgb(0xFFE890),sm(-.020,-.052,np.hypot(p[0]*K-c0[0],p[1]*K-c0[1])-R)[:,None]),.95),go=GOLD_(),wrap=wrap(0x9A2A22,0x42100E,11.,1.),ir=SOOTY())
    def s(i):
        X,Y=i.x-c0[0],i.y-c0[1];q=np.hypot(X,Y);th=np.arctan2(Y,X);u=(np.radians(222)-np.where(th<-np.radians(105),th+2*np.pi,th))/np.radians(236);t=np.clip(u,0,1);w=.076*np.minimum(1,.55+t*2.6)*np.maximum(1-t**2.4,0)**.70;v=q-R
        out=w*.40+.0075*np.sin(t*26)*(1-t);inn=-w*.62;e=np.maximum(v-out,inn-v);k=np.clip((v-inn)/(.030),0,1);th_=.0030+.0080*k;d=np.maximum(np.maximum(e,abs(i.z)-th_),np.maximum(-u,u-1)*R);hb=np.maximum(d,v-inn-.0215*(1-t*.45));st=np.maximum(d,-(v-inn-.0195*(1-t*.45)))
        sp=[]
        for a in(168,128,88): b=np.radians(a);n=np.array([np.cos(b),np.sin(b),0]);tt=np.array([np.sin(b),-np.cos(b),0]);o=np.array([c0[0],c0[1],0])+n*(R+.014);sp.append(i.horn([tuple(o-n*.012),tuple(o+n*.018+tt*.006),tuple(o+n*.034+tt*.026)],[.0125,.0085,.0010],6))
        sh=i.rod((0,-.165,0),(0,.120,0),.0165,.0175);wr=np.maximum(i.helix(.0175,9.,.0070,-.125,.070),-9.);pm=turned(i,[-.212,-.200,-.176,-.160],[.006,.024,.027,.017]);co=low(turned(i,[.076,.088,.108,.118],[.020,.0275,.0275,.020]),turned(i,[-.150,-.142,-.132,-.126],[.018,.0240,.0240,.018]));nk=blend(i.horn([(0,.105,0),(-.004,.140,0),(.010,.176,0)],[.0220,.0270,.0230],8),i.egg((.004,.158,0),(.030,.026,.020)),.01)
        return [(st/K*.75,'st'),(hb/K*.75,'hot'),(low(*sp),'ir'),(sh,'ir'),(wr,'wrap'),(low(co,pm,nk),'go')]
    return s
@thing('emberchain',(-.215,1.24,-.18),(.215,1.58,.235),4000,cell=.0118)
def emberchain(m):
    """тяжёлая цепь по плечам, на груди горячий уголь в золотых языках"""
    m.update(go=GOLD_(),so=ember_(.95,9.),dk=brass(0xA8682A,0x5E3212));T=np.linspace(0,2*np.pi,27)[:-1];C=[]
    P=lambda t:np.array([np.sin(t)*.172,1.462-.086*(.5+.5*np.cos(t))**1.5+.020*np.sin(t)**2,-.010+np.cos(t)*np.where(np.cos(t)>0,.158,.128)])
    for k,t in enumerate(T): a,b=P(t-.085),P(t+.085);C.append((tuple(a),tuple(b),k%2))
    def s(i):
        A=low(*[i.rod(a,b,.0128) for a,b,k in C if k]);B=low(*[i.rod(a,b,.0128) for a,b,k in C if not k]);x,y,z=i.x,i.y-1.330,i.z-.172+.25*(i.y-1.330);u,v=x/.062,(y+.004)/.062;fo=FIRE(u,v)*.062;fr=np.maximum(abs(fo-.002)-.0060,abs(z)-.0125)-.002;bk=np.maximum(fo,abs(z+.004)-.006);ge=np.sqrt(x*x+((y+.020)/1.0)**2+(z-.006)**2)-.0230;lp=np.hypot(np.hypot(x,y-.066)-.0125,z)-.0050
        return [(A,'go'),(B,'dk'),(low(fr,lp)/K*.8,'go'),(bk/K*.8,'dk'),(ge/K*.8,'so')]
    return s
@thing('firetab',(-.105,-.44,-.045),(.105,.045,.055),2000,cell=.0122)
def firetab(m,a=(0xC23424,0x6A1418)):
    """полотнище спереди: складки, золотая кайма, пламя шитьём, низ языками"""
    m.update(cl=cloth(*a,3.5,.15),go=GOLD_(),lin=cloth(0x2E1014,0x1A080C),em=Mat(cloudy(0xFFC24A,0xF0781C,9.),shine=.5,edge=.5))
    def s(i):
        x,y=i.x,i.y;z=i.z-.010*np.cos(x*42)*sm(.0,-.30,y)-.030*(-y)-.004*np.sin(y*22);W=.068+.024*sm(0,-.36,y);bt=-.330-.075*np.maximum(np.cos(x*34),0)**1.3+.10*(x/.09)**2*0;e=np.maximum(abs(x)-W,np.maximum(bt-y,y-.030));d=np.maximum(e,abs(z)-.0055);ed=np.maximum(abs(e+.0085)-.0085,abs(z-.001)-.0080)-.001;fo=np.maximum(FIRE(x/.052,(y+.165)/.070)*.055,abs(z-.0055)-.0042)
        return [(d/K*.7,'cl'),(ed/K*.7,'go'),(fo/K*.7,'em')]
    return s
def zealot(H,h):
    put(lay,H,'Head','embermask',h,1.);put(wear,H,'emberhood');put(lay,H,'Head','candlecrown',h+np.array([0,.128,-.012]),1.,rx(-7))
    for sd in('.R','.L'): put(hold,H,'embersickle',sd)
    for s in(-1,1): put(shoulder,H,s,'dark',3,2,.13,1.02)
    put(lay,H,'Chest','emberchain');put(lay,H,'Hips','warbelt',(0,1.020,0),1.,None,(0x4A2A26,0x241012),(0xF0AE48,0x9A581C),.176,.86,False);put(lay,H,'Hips','firetab',(0,1.000,.176),1.)
    put(capes.mantle,H,0xA02A22,0xF0A83E,0x2E0E10,top=1.47,bot=.56,w0=.17,w1=.31,jag=.15,wrap=.10,z1=-.27,seed=19,cord=0xF0A83E,tris=2300)
# ================================================================ поджигатель: шлем-бомба, очки, оскал на платке, корзина и горшок
@thing('bombcap',(-.205,-.12,-.215),(.205,.47,.205),6400,cell=.0122)
def bombcap(m):
    """чугунный шар с клёпаным поясом, по нему языки пламени, сверху горит фитиль; уши и назатыльник кожаные"""
    m.update(ir=SOOTY(),go=GOLD_(),nail=brass(0xFFDC88,0xB07E2C),f1=Mat(cloudy(0xF06A1C,0xC83A12,8.),shine=.6,edge=.7),f2=Mat(cloudy(0xFFC84A,0xF09A24,8.),shine=.6,edge=.6),le=hide(0x7A4A2E,0x42261A),fur=Mat(cloudy(0xD8B888,0x9A7850,14.),shine=.05,rise=lambda p:.030*fbm(p[0]*22,p[1]*12,p[2]*22,2)),rope=Mat(cloudy(0xE0CA98,0x9A8054,16.),shine=.1),fl=flamemat(.330,.455,c=(0xFFF0A8,0xFFB834,0xF0560E)))
    TG=[Shape(smooth(P,8)) for P in([(-.46,0),(.46,0),(.44,.22),(.26,.46),(.14,.66),(.12,1.0),(-.10,.76),(-.22,.52),(-.38,.42),(-.50,.20)],[(-.30,0),(.30,0),(.28,.18),(.12,.36),(.04,.64),(-.10,.42),(-.28,.24)])]
    def s(i):
        x,y,z=i.x,i.y,i.z;d=i.egg((0,.052,-.008),(.1560,.1560,.1640))*K;a=np.arctan2(x,z+.008);t=2*np.pi/9;b=(a+t/2)%t-t/2;dm=np.maximum(d,.036-y);bn=np.maximum(np.maximum(d-.0125,-d-.02),abs(y-.044)-.0200)-.0025;rm=low(np.hypot(d-.011,y-.066)-.0070,np.hypot(d-.011,y-.022)-.0075)
        q=(a+np.pi/14)%(np.pi/7)-np.pi/14;nl=np.sqrt((d-.0135)**2+(q*.164)**2+(y-.044)**2)-.0098;hh=.112;v=(y-.062)/hh;w=b*.150/.056
        f1=np.maximum(TG[0](w,v)*.056,abs(d-.002)-.0062);f2=np.maximum(TG[1](w+.02,v+.02)*.056,abs(d-.004)-.0082)
        ne=low(turned(i,[.196,.202,.224,.232],[.050,.050,.040,.034]),turned(i,[.226,.232,.246,.250],[.026,.032,.032,.026]));P=[(0,.232,0),(.004,.270,.002),(.026,.302,.010),(.052,.326,.014)];rp=i.horn(P,[.0125,.0120,.0115,.0110],16)*K;rp=rp-.0028*np.sin(y*300+x*180+np.arctan2(z,x)*1.)
        fl=flamelet(x-.054,y-.318,z-.014,.150,.036,.05,.16);s1=np.maximum(flamelet(x-.054-.020,y-.322,z-.020,.080,.018,.55,.1),-9)
        X=abs(x);ea=np.maximum(np.maximum(abs(d-.002-.006*sm(.02,-.08,y))-.0085,np.hypot((z+.004)/.058,(y+.030)/.082)*.06-.060),-(X-.07))-.003;ea=np.maximum(ea,y-.034);fu=np.maximum(np.maximum(abs(d+.006)-.0100,np.hypot((z+.004)/.062,(y+.034)/.088)*.06-.062),y-.028)-.002;bk=np.maximum(np.maximum(abs(d-.001)-.0075,np.maximum(-.066+.02*np.cos(x*30)-y,y-.032)),z+.075)-.002;st=np.sqrt((X-.156)**2+(y+.060)**2+(z+.002)**2)-.0135
        return [(dm/K*.9,'ir'),(low(bn/K*.85),'le'),(low(rm/K*.8,ne),'go'),(low(nl,st)/K*.8,'nail'),(f1/K*.75,'f1'),(f2/K*.75,'f2'),(rp/K*.8,'rope'),(low(fl,s1),'fl'),(low(ea,bk)/K*.85,'le'),(fu/K*.85,'fur')]
    return s
@thing('smokegog',(-.165,-.050,-.165),(.165,.055,.215),3200,cell=.0102)
def smokegog(m,g=(0xFF7A14,0xFFF0A0)):
    """очки литейщика: латунные стаканы, горящие стёкла, ремень"""
    m.update(go=GOLD_(),ln=bright(lambda p:mix(rgb(g[0]),rgb(g[1]),sm(-.012,.030,(p[1]*K)+(abs(p[0])*K-.052)*.35)[:,None]),.80),le=hide(0x5E3826,0x301A14),nail=brass(0xFFE09A,0xB88830));n=un([.24,-.02,1.])
    def s(i):
        q=At((i.q[0],i.p[1],i.p[2]));p,l=disk_(q,(.0540,0,.136),n,.04,.03);cu=low(np.maximum(p-.0430,abs(l+.008)-.0260)-.002,np.hypot(p-.0435,l-.020)-.0085,np.hypot(p-.0450,l+.022)-.0070);cu=np.maximum(cu,-np.maximum(p-.0350,-(l-.004)));ln=np.sqrt(p*p+((l-.004)/.42)**2)-.0365
        x=abs(i.x)-.054;a=np.arctan2(i.y,x);t=np.pi/4;b=(a+t/2)%t-t/2;rv=np.sqrt((p*np.cos(b)-.0450)**2+(p*np.sin(b))**2+(l+.004)**2)-.0068;br=q.rod((0,.004,.150),(.020,.002,.150),.0095);r=np.hypot(i.x/.142,(i.z+.006)/.150)-1;sr=np.maximum(np.maximum(abs(r*.146)-.0065,abs(i.y)-.0170),i.z-.124)-.002
        return [(low(cu/K*.85,br),'go'),(rv/K*.8,'nail'),(ln/K*.5,'ln'),(sr/K*.8,'le')]
    return s
@thing('grinscarf',(-.155,-.235,-.13),(.155,-.005,.20),3400,cell=.0108)
def grinscarf(m,a=(0xE2902C,0x9A5018)):
    """платок на пол-лица, по нему вышит оскал"""
    m.update(cl=cloth(*a,4.,.15),hem=cloth(0x8A2A1C,0x541410,5.,.2),wh=Mat(cloudy(0xFFF2D4,0xD8BC8E,9.),shine=.3,edge=.4),dk=Mat(0x3A1610,shine=.1));T=(( -.0660,.026),(-.0440,.031),(-.0220,.034),(0,.035),(.0220,.034),(.0440,.031),(.0660,.026))
    def s(i):
        X,y,z=i.x,i.y,i.z;x=abs(X);D=blend(i.egg((0,-.062,.018),(.128,.092,.132)),i.rod((0,-.100,.108),(0,-.200,.132),.066,.020),.22);D=blend(D,i.rod((0,-.012,.128),(0,-.052,.156),.026,.032),.10);an=np.arctan2(y+.02,x+.012);D=D-.0036/K*np.sin(an*13+x*26)*sm(.03,.07,np.hypot(x,y+.04))
        top=-.022-.06*np.maximum(x-.030,0)+.010*sm(.022,0,x);d=np.maximum(np.maximum(D,(y-top)/K*.95),-(z+.10)/K);he=np.maximum(np.maximum(D-.0050/K,(abs(y-top+.006)-.0100)/K),-(z+.10)/K)
        c=-.098+5.0*x*x*(1-3*x);g=np.maximum(np.maximum(abs(y-c)-.0200*np.maximum(1-(x/.088)**2,0)**.5,x-.088),-z);dk=np.maximum(D-.0034/K,g/K*.8)
        te=[]
        for a_,l in T:
            for sg in(1,-1): u=(X-a_-(.011 if sg<0 else 0));e=c+sg*.0195*np.maximum(1-(x/.090)**2,0)**.5;h=(e-y)*sg;te.append(np.maximum(abs(u)-.0105*np.clip(1-h/(l*.62),0,1)-.0002,np.maximum(-h-.001,h-l*.62)))
        te=np.maximum(np.maximum(low(*te),-z),x-.082);wh=np.maximum(D-.0060/K,te/K*.75);return [(d,'cl'),(he,'hem'),(dk,'dk'),(wh,'wh')]
    return s
def potform(i,c,k,seed=0,fire=True,cr=True):
    """глиняный горшок: (глина, пояс, жар в трещинах, тряпка, огонь) в точке c"""
    x,y,z=(i.x-c[0])/k,(i.y-c[1])/k,(i.z-c[2])/k;r=np.hypot(x,z);a=np.arctan2(x,z)+seed;R=np.interp(y,[-.092,-.080,-.050,-.010,.030,.052,.066,.080,.092],[.040,.060,.086,.096,.078,.054,.046,.058,.062]);cl=np.maximum(r-R,np.maximum(-.092-y,y-.092))
    if cr: sm_=np.minimum(seam(((a+1.)%2.09-1.)*.09,y,[[(-.050,.046),(-.030,.018),(-.040,-.012),(-.014,-.040),(-.020,-.070)],[(-.030,.018),(.004,.010),(.026,-.018)]]),.3);cl=np.maximum(cl,-np.maximum(sm_-.0012,-(r-R)-.012))
    so=np.maximum(r-R+.009,np.maximum(-.080-y,y-.060));bd=low(np.hypot(r-.0555,y-.056)-.0085,np.hypot(r-.0550,y-.070+.004*np.sin(a*3))-.0075);rg=np.hypot(np.maximum(r-.030-.010*np.sin(a*3),0),y-.092-.006*np.sin(a*2))-.0145;fl=np.minimum(flamelet(x-.004,y-.092,z,.190,.040,.06,.16),flamelet(x+.026,y-.094,z+.008,.115,.024,-.35,.12)) if fire else np.full_like(x,9.)
    return cl*k/K*.8,so*k/K*.8,bd*k/K*.8,rg*k/K*.8,fl*k
CLAY=lambda:Mat(cloudy(0xB86440,0x74341F,6.),shine=.35,edge=.7,rise=lambda p:.008*np.sin(p[1]*70+2*fbm(p[0]*3,p[1]*3,p[2]*3,2)))
@thing('firepot',(-.125,-.11,-.12),(.125,.31,.12),2600,cell=.0112)
def firepot(m):
    m.update(cl=CLAY(),so=ember_(.95,9.),ro=Mat(cloudy(0xE0CA98,0x9A8054,14.),shine=.1),rg=cloth(0xF0E0BC,0xB49A6C,8.),fl=flamemat(.095,.285,c=(0xFFF0A8,0xFFB834,0xF0560E)))
    def s(i): a,b,c,d,e=potform(i,(0,0,0),1.,.6);return [(a,'cl'),(b,'so'),(c,'ro'),(d,'rg'),(e,'fl')]
    return s
@thing('potcrate',(-.215,-.235,-.20),(.215,.42,.185),7600,cell=.0142)
def potcrate(m):
    """плетёный короб за спиной: обод косой, железные скобы, внутри четыре горшка, один уже горит"""
    m.update(wi=Mat(cloudy(0xC89458,0x7E5230,7.),shine=.25,edge=.8),dk=Mat(0x2E1C12,shine=.05),rim=hide(0x8A5A34,0x4E2E1A),ir=SOOTY(),nail=brass(0xFFDC88,0xB07E2C),cl=CLAY(),so=ember_(.95,9.),ro=Mat(cloudy(0xE0CA98,0x9A8054,14.),shine=.1),rg=cloth(0xF0E0BC,0xB49A6C,8.),wax=Mat(cloudy(0xD83A28,0x8E1A14,7.),shine=.6),fl=flamemat(.215,.385,c=(0xFFF0A8,0xFFB834,0xF0560E)))
    POT=[((-.066,.135,.045),.78,.2,False),((.070,.145,.030),.80,1.7,True),((-.012,.150,-.070),.80,3.1,False)]
    def s(i):
        x,y,z=i.x,i.y,i.z/.92;r=np.hypot(x,z);a=np.arctan2(x,z);R=np.interp(y,[-.21,-.18,.0,.12],[.112,.130,.154,.166]);n=11;rw=np.floor((y+.21)/.027);wv=np.cos(a*n+np.pi*rw);row=((y+.21)/.027)%1-.5;h=.0085*np.sqrt(np.maximum(1-(row/.5)**2,0))*(.45+.55*wv);d=np.maximum(np.maximum(r-R-h,-(r-R+.016)),np.maximum(-.215-y,y-.120));bt=np.maximum(r-R+.008,abs(y+.200)-.012);fill=np.maximum(r-R+.012,abs(y-.060)-.010)
        P=low(*plait(i,.1700,.124,9,.0135,.0070,.0105,.92,0.));fo=low(*plait(i,.1180,-.208,8,.0105,.0055,.0085,.92,0.));t=np.pi/2;b=(a+np.pi/4+t/2)%t-t/2;ir=np.maximum(np.maximum(abs(b)*r-.0165,abs(r-R-.006)-.0095),abs(y+.040)-.160)-.002;nl=low(*[np.sqrt((b*r)**2+(r-np.interp(yy,[-.21,-.18,.0,.12],[.112,.130,.154,.166])-.0165)**2+(y-yy)**2)-.0095 for yy in(-.150,-.050,.060)])
        A=[[],[],[],[],[],[]]
        for c,k,sd,f in POT:
            q=potform(i,c,k,sd,f,f)
            for j,v in enumerate(q): A[j].append(v)
            if not f: x_,y_,z_=(i.x-c[0])/k,(i.y-c[1])/k,(i.z-c[2])/k;rr=np.hypot(x_,z_);aa=np.arctan2(x_,z_);A[5].append(np.maximum(rr-.058-.006*np.sin(aa*5+sd),np.maximum(.074-y_-.010*np.sin(aa*4),y_-.104+.3*rr))*k/K*.8);A[3][-1]=np.full_like(x_,9.)
        return [(low(d,bt)/K*.7,'wi'),(fill/K,'dk'),(low(P,fo),'rim'),(ir/K*.8,'ir'),(nl/K*.8,'nail'),(low(*A[0]),'cl'),(low(*A[1]),'so'),(low(*A[2]),'ro'),(low(*A[3]),'rg'),(low(*A[4]),'fl'),(low(*A[5]),'wax')]
    return s
def pyro(H,h):
    put(lay,H,'Head','bombcap',h+np.array([0,.022,.0]),1.,rx(-4));put(lay,H,'Head','smokegog',h+np.array([0,.002,.004]),1.);put(lay,H,'Head','grinscarf',h+np.array([0,-.008,.0]),1.)
    put(lay,H,'Chest','potcrate',(0,1.245,-.275),1.,rx(-6));put(hold,H,'firepot','.R',(0,.035,.03),.98);put(shoulder,H,1,'leather',3,0,.12,1.02);put(shoulder,H,-1,'leather',2,0,.12,.94)
RF.KINDS['sooty']=lambda:dict(a=hide(0x6E4632,0x38221C),b=hide(0x523428,0x2A1A16),rim=brass(0xD8A244,0x8E5E1E),nail=brass(0xF0C060,0xA8742A))
# ================================================================ кузнец пекла и горновой: лица
def hidemat(main,dark,light,rosy,spots=(),soot=0.,seed=0.):
    """кожа: румянец на носу и скулах, тень в глазницах, копоть пятнами"""
    A,B,L_,N=[rgb(c) for c in(main,dark,light,rosy)]
    def col(p):
        x,y,z=abs(p[0])*K,p[1]*K,p[2]*K;n=fbm(p[0]*6+seed,p[1]*6,p[2]*6,3);o=mix(mix(B,A,.55),A,sm(.28,.56,n)[:,None]);o=mix(o,L_,(.50*sm(.60,.80,fbm(p[0]*3+5,p[1]*3,p[2]*3+seed,2)))[:,None])
        for c,r,k,q in spots: o=mix(o,rgb(q),(k*sm(r,r*.35,np.sqrt((x-c[0])**2+(y-c[1])**2+(z-c[2])**2)))[:,None])
        if soot: o=mix(o,rgb(0x2A1A1A),(soot*sm(.56,.70,fbm(p[0]*4+9,p[1]*4+seed,p[2]*4,3)))[:,None])
        return o
    return Mat(col,shine=.42,edge=.5,rise=lambda p:.0032*fbm(p[0]*18,p[1]*18,p[2]*18,2))
@thing('smithface',(-.185,-.165,-.185),(.185,.20,.235),5200,cell=.0104)
def smithface(m):
    """бритая голова в старых ожогах: тяжёлые брови, нос сломан, скулы, уши"""
    m.update(sk=hidemat(0xCE8A64,0x9A5C3E,0xEEB48E,0xD06A4C,(((0,-.020,.185),.050,.75,0xC8583E),((.074,-.026,.105),.045,.60,0xC8583E),((.050,.014,.130),.038,.70,0x5A3024),((.0,.140,.05),.075,.35,0xE0A27A)),.15),ln=Mat(0x5A2E24,shine=.3),bw=Mat(cloudy(0xB8BAC8,0x6A6A7C,18.),shine=.25,rise=lambda p:.012*np.sin(p[0]*70+p[1]*50)),ho=ember_(.9,9.))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.036,-.016),(.136,.146,.150)),i.egg((0,-.072,.042),(.106,.082,.100)),.07);d=blend(d,i.egg((.076,-.022,.080),(.038,.028,.038),True),.045)
        d=blend(d,i.horn([(0,.040,.140),(.044,.048,.148),(.094,.060,.112),(.126,.050,.050)],[.018,.025,.020,.008],12,True),.016);no=i.horn([(.0,.048,.132),(.004,.020,.166),(-.003,-.010,.188),(-.002,-.030,.186)],[.0145,.0190,.0270,.0170],12);no=blend(no,i.egg((.024,-.028,.166),(.0160,.0145,.0190),True),.010);d=blend(d,no,.014);d=cut(d,i.egg((.0150,-.043,.176),(.0070,.0060,.0085),True))
        d=cut(d,i.egg((.0520,.012,.142),(.0310,.0200,.0300),True),.010);bag=i.horn([(.026,-.010,.142),(.054,-.018,.138),(.084,-.006,.108)],[.004,.0080,.004],8,True);d=blend(d,bag,.006)
        ea=i.egg((.142,-.002,-.012),(.0170,.0400,.0290),True);ea=cut(ea,i.egg((.160,-.001,.000),(.0120,.0250,.0170),True),.006);d=blend(d,ea,.012)
        for yy,w in((.098,.055),(.116,.045)): d=d+.0040/K*np.exp(-((y-yy+.10*x*x*4-.004*np.sin(X*60))/.0045)**2)*sm(w,w*.6,x)*sm(.05,.09,z)
        sc=i.horn([(-.082,.128,.098),(-.062,.082,.140),(-.054,.040,.156),(-.074,-.020,.126)],[.0020,.0046,.0046,.0016],10);d=cut(d,sc,.004)
        b=i.horn([(.012,.046,.172),(.040,.062,.172),(.080,.076,.146),(.118,.070,.088)],[.0095,.0170,.0145,.0030],12,True);b=cut(b,i.egg((-.066,.074,.156),(.0060,.030,.030)));sp=low(*[i.horn([(a,.066+.2*(a-.03),q),(a+.012,.084+.2*(a-.03),q-.002),(a+.026,.094+.2*(a-.03),q-.012)],[.0090,.0065,.0008],6,True) for a,q in((.040,.172),(.064,.160),(.088,.138))])
        return [(d,'sk'),(low(b,sp),'bw')]
    return s
def lockset(i,L): return low(*[i.horn(P,R,8) for P,R in L])
@thing('forgebeard',(-.175,-.62,-.03),(.175,.055,.300),6600,cell=.0118,relief=('ha','h2'))
def forgebeard(m):
    """чёрная борода лопатой, усы вразлёт, три косы в золотых кольцах, концы тлеют"""
    g=np.random.default_rng(12);m.update(ha=Mat(lambda p:mix(cloudy(0x46343A,0x1C1418,6.)(p) if callable(cloudy(0x46343A,0x1C1418,6.)) else rgb(0x2E2226),rgb(0xE8541A),sm(-.40,-.56,p[1]*K)[:,None]),shine=.35,edge=.7,rise=lambda p:.022*np.sin(p[0]*34+1.5*np.sin(p[1]*7))),h2=Mat(cloudy(0x5C464C,0x2A1E22,6.),shine=.4,edge=.7,rise=lambda p:.018*np.sin(p[1]*46+p[0]*20)),go=GOLD_(),lip=Mat(0x8A4636,shine=.5),tip=ember_(.85,9.))
    B=[]
    for lay_,(n,yy,zz,l,out,w) in enumerate(((7,-.060,.070,.17,.030,.036),(6,-.074,.115,.21,.055,.036),(5,-.090,.148,.20,.070,.034))):
        for k in range(n): x=((k+.5)/n-.5)*2;a=x*(.122,.100,.074)[lay_];b=np.array([a,yy+.060*abs(x)**1.6,zz-.075*abs(x)**1.7]);L_=l*(1-.30*abs(x)**1.4)*g.uniform(.94,1.06);wv=.012*(1 if k%2 else -1);B.append(([tuple(b),tuple(b+[a*.22+wv,-L_*.35,out*.8]),tuple(b+[a*.10-wv,-L_*.70,out]),tuple(b+[-a*.10,-L_,out*.75])],[w*.75,w,w*.75,.004]))
    BR=[((-.074,-.165,.158),(-.110,-1,.18),.27),((0,-.205,.192),(0,-1,.12),.36),((.074,-.165,.158),(.110,-1,.18),.27)]
    def s(i):
        d=lockset(i,B);mu=low(i.horn([(.006,-.050,.190),(.046,-.062,.194),(.094,-.086,.156),(.132,-.090,.110),(.158,-.060,.086)],[.0140,.0215,.0200,.0125,.0012],14,True),i.horn([(.014,-.060,.186),(.056,-.088,.180),(.096,-.130,.150),(.122,-.176,.128)],[.0110,.0175,.0140,.0012],10,True));R_=[];T=[];BD=[]
        for c,dr,l in BR:
            e=un(dr);u=(i.x-c[0])*e[0]+(i.y-c[1])*e[1]+(i.z-c[2])*e[2];t=np.clip(u/l,0,1);ax=[i.x-c[0]-e[0]*t*l,i.y-c[1]-e[1]*t*l,i.z-c[2]-e[2]*t*l];w=.034*(1-.55*t);ph=u*2*np.pi/.105;S=[np.sqrt((ax[0]-w*.52*np.cos(ph+q))**2+(ax[2]-w*.52*np.sin(ph+q)*.8)**2+np.where((u<0)|(u>l),ax[1]**2,0))-w*.62 for q in(0,2.094,4.189)];BD.append(low(*S)/K*.6)
            for a_ in(.30,.72): h=l*a_;rr=np.sqrt(np.maximum((i.x-c[0]-e[0]*h)**2+(i.y-c[1]-e[1]*h)**2+(i.z-c[2]-e[2]*h)**2-(u-h)**2,0));ro=.036*(1-.52*a_)+.008;R_.append((np.maximum(rr-ro,abs(u-h)-.0150)-.004)/K*.85)
        lip=i.horn([(0,-.094,.186),(.030,-.094,.180),(.050,-.090,.166)],[.0085,.0090,.0030],8,True);return [(low(d,*BD),'ha'),(mu,'h2'),(low(*R_),'go'),(lip,'lip')]
    return s
@thing('forgehammer',(-.215,-.52,-.27),(.215,1.17,.27),7400,cell=.0165)
def forgehammer(m,L=.90,W=.150,D=.225,vein=1):
    """кузнечный молот: торцы раскалены, по граням трещины, посередине бронзовый пояс, рукоять в коже"""
    m.update(ir=SOOTY(),i2=black(0x7A7888,0x403E4C,.6,1.2),so=ember_(.95,6.),br=brass(0xE0A048,0x8A4E1A),nail=brass(0xFFDC88,0xB07E2C),pole=pole(0x7A4E34,0x38201A),wrap=wrap(0x8E3222,0x3E1410,12.,1.));CR=[[(.05,.07),(.10,.03),(.09,-.02),(.15,-.06)],[(.10,.03),(.16,.055)],[(-.06,-.08),(-.10,-.02),(-.15,-.03)],[(-.10,-.02),(-.12,.05),(-.17,.07)]]
    def s(i):
        x,y,z=i.x,i.y-L,i.z;bev=np.interp(abs(z),[0,D*.55,D*.62,D*.86,D],[.80,.80,1.,1.,.86]);b=W*bev;q=np.maximum(np.maximum(abs(x),abs(y))-b,(abs(x)+abs(y)-1.62*b)*.72);hd=np.maximum(q,abs(z)-D);ck=np.minimum(np.where(abs(x)>abs(y),seam(z,y,CR),seam(z,-x,CR)),.3) if vein else np.full_like(x,.3);ins=np.maximum(q+.012,abs(z)-D+.02);hd=np.maximum(hd,-np.maximum(ck-.0025,-(q+.018)))
        fa=np.maximum(np.maximum(abs(x),abs(y))-b*.72,(abs(x)+abs(y)-1.62*b*.72)*.72);face=np.maximum(fa,abs(abs(z)-D+.004)-.0125)-.004;fr=np.maximum(np.maximum(abs(fa-.014)-.0100,abs(abs(z)-D)-.0130),-9)-.002
        bd=np.maximum(np.maximum(np.maximum(abs(x),abs(y))-W*.80-.012,(abs(x)+abs(y)-1.62*W*.80-.018)*.72),abs(z)-.052)-.003;ri=np.maximum(np.maximum(np.maximum(abs(x),abs(y))-W*.80-.019,(abs(x)+abs(y)-1.62*W*.80-.028)*.72),abs(abs(z)-.050)-.0100)-.002
        nl=low(*[np.minimum(np.sqrt((abs(x)-W*.80-.014)**2+(abs(y)-a)**2+(abs(z)-c)**2),np.sqrt((abs(y)-W*.80-.014)**2+(abs(x)-a)**2+(abs(z)-c)**2))-.0135 for a,c in((.052,.022),)]);sp=low(turned(i,[L+W*.80,L+W*.80+.018,L+W*.80+.040,L+W*.80+.105],[.052,.050,.030,.002]))
        sh=i.rod((0,-.44,0),(0,L-.02,0),.0290,.0310);wr=np.maximum(i.helix(.0305,11.,.0115,-.200,.200),-9.);pm=turned(i,[-.505,-.488,-.450,-.425],[.012,.046,.050,.032]);co=low(turned(i,[.230,.240,.268,.278],[.033,.042,.042,.033]),turned(i,[-.262,-.252,-.224,-.214],[.033,.042,.042,.033]),turned(i,[L-W-.060,L-W-.045,L-W*.70],[.034,.052,.058]))
        return [(hd/K*.8,'ir'),(ins/K*.8,'so'),(face/K*.8,'so'),(fr/K*.8,'i2'),(bd/K*.8,'br'),(low(ri,nl)/K*.8,'nail'),(sp,'i2'),(sh,'pole'),(wr,'wrap'),(low(pm,co),'br')]
    return s
def _limb():
    f,lo,hi,tris,kw=THINGS['limbplate'];THINGS['forgeplate']=(swap(f,dict(br=SOOTY(),dk=black(0x7A7888,0x403E4C,.6,1.2),go=GOLD_(),sp=ember_(.9,8.))),lo,hi,tris,kw)
_limb()
def plate_(H,bn,a,b,face,k=1.,*w):
    a=np.array(a,float);y=un(np.array(b,float)-a);z=un(np.array(face,float)-y*(np.array(face,float)@y));return lay(H,bn,'forgeplate',a,k,np.stack([np.cross(y,z),y,z],1),*w)
@thing('bellows',(-.235,-.34,-.13),(.235,.36,.15),5600,cell=.0150)
def bellows(m):
    """кузнечные мехи за спиной: две доски сердцем, между ними кожа гармошкой, сопло вниз горит"""
    m.update(wo=Mat(grain(0xB87A46,0x6E4426,1,5.),shine=.3,edge=.8),le=hide(0x7A3E2A,0x3E1E16),go=GOLD_(),nail=brass(0xFFDC88,0xB07E2C),ir=SOOTY(),so=ember_(.9,9.))
    O=Shape(smooth([(0,-.86),(.30,-.62),(.78,-.10),(.92,.36),(.62,.74),(.0,.70),(-.62,.74),(-.92,.36),(-.78,-.10),(-.30,-.62)],8))
    def s(i):
        x,y,z=i.x,i.y,i.z;e=O(x/.215,(y-.02)/.260)*.225;w=.045*np.interp(y,[-.24,.24],[.35,1.25]);t=np.clip(z/w,-1.2,1.2);fo=abs(((t*1.5+.25)%1)-.5)*.034;bg=np.maximum(e+.018+fo,abs(z)-w)
        A=np.maximum(e,abs(z+w+.010)-.0115)-.002;rb=np.maximum(abs(e+.012)-.010,abs(z+w+.021)-.0065)-.002;t2=np.arctan2(y-.02,x);n=np.round(t2/(np.pi/7))*(np.pi/7);nl=np.sqrt(((t2-n)*.17)**2+(e+.012)**2+(z+w+.028)**2)-.0095;Bk=np.maximum(e,abs(z-w-.010)-.0115)-.002
        c=(0,.075);p=np.hypot(x-c[0],y-c[1]);rg=np.hypot(p-.052,z+w+.024)-.0105;hole=np.maximum(p-.046,abs(z+w+.018)-.008);fl=np.maximum(FIRE((x)/.044,(y-.068)/.044)*.040,abs(z+w+.026)-.008)
        nz=i.rod((0,-.185,0),(0,-.300,0),.034,.022);nb=low(i.torus(-.200,.0330,.0105),i.torus(-.298,.0230,.0085));gl=i.egg((0,-.304,0),(.0170,.0120,.0170));hd=low(i.rod((.0,.205,-.050),(0,.330,-.062),.0190,.0175),i.rod((-.055,.332,-.062),(.055,.332,-.062),.0170))
        return [(low(A,Bk,)/K*.8,'wo'),(hd,'wo'),(bg/K*.6,'le'),(low(rb,rg)/K*.8,'ir'),(nl/K*.8,'nail'),(hole/K*.8,'ir'),(fl/K*.8,'so'),(nz,'ir'),(nb,'go'),(gl,'so')]
    return s
f_,lo_,hi_,t_,k_=THINGS['goggles'];THINGS['forgegog']=(swap(f_,dict(cop=GOLD_(),ln=bright(lambda p:mix(rgb(0xFF7A14),rgb(0xFFF0A0),sm(-.02,.10,(p[1]*K-1.445)*2+.02)[:,None]),.7),le=hide(0x5E3826,0x301A14))),lo_,hi_,t_,k_)
def smith(r,h,g,z,x,bn,P):
    """h — середина головы, g, z, x — хват молота, P — места костей"""
    put(lay,r,'Head','smithface',h,1.);A=rx(-24);k=1.17;put(lay,r,'Head','forgegog',h+np.array([0,.098,-.020])-A@np.array([0,1.445,0])*k,k,A)
    put(lay,r,bn,'forgehammer',g,1.,np.stack([x,z,np.array([0,1.,0])],1))
    a=P('UpperArm.L');put(shoulder,r,1,'dark',4,3,.14,1.62,(abs(a[0])+.030,a[1]+.066,a[2]),-14);a=P('UpperArm.R');put(shoulder,r,-1,'sooty',3,0,.13,1.52,(abs(a[0])+.030,a[1]+.060,a[2]),-14)
    a,e,w=P('UpperArm.L'),P('LowerArm.L'),P('Wrist.L');put(plate_,r,'UpperArm.L',a+(e-a)*.34,e,(0,1,-.1),1.34,.175,.082,.076,1.05,0);put(plate_,r,'LowerArm.L',e+(w-e)*.02,w,(0,1,-.1),1.40,.215,.080,.070,1.08,1)
    put(lay,r,'Chest','bellows',P('Chest')+np.array([0,.020,-.300]),1.12,rx(-8)@rz(18))
# ================================================================ горновой: морда, челюсть с клыками, борода из огня, котелок, топка, трубы
def scowl(i): return -.086+1.6*i.x**2
OGRE=lambda:hidemat(0xA48EBC,0x6A5688,0xC8B4DC,0xB05A8A,(((0,-.022,.215),.060,.60,0xC06A90),((.104,-.040,.110),.055,.45,0xB06292),((.064,.014,.150),.046,.75,0x3A2448)),.20,3.)
@thing('ogreface',(-.30,-.115,-.215),(.30,.215,.275),6000,cell=.0124)
def ogreface(m):
    """горновой: низкий лоб складками, нос картошкой, обвислые щёки, рваные уши, верхние зубы"""
    m.update(sk=OGRE(),tooth=TOOTH,ro=ember_(.85,8.),bw=Mat(cloudy(0x2E2224,0x161012,18.),shine=.2),ring=GOLD_())
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.036,-.012),(.170,.160,.172)),i.egg((0,-.066,.082),(.124,.060,.104)),.06);d=blend(d,i.egg((.100,-.046,.082),(.054,.050,.062),True),.05)
        d=blend(d,i.horn([(0,.044,.164),(.056,.052,.176),(.116,.074,.134),(.160,.070,.062)],[.022,.033,.027,.010],12,True),.02);no=i.horn([(0,.052,.160),(0,.016,.194),(0,-.020,.218),(0,-.034,.212)],[.018,.026,.0400,.030],12);no=blend(no,i.egg((.036,-.030,.196),(.0240,.0205,.0260),True),.012);d=blend(d,no,.018);d=cut(d,i.egg((.0230,-.050,.212),(.0100,.0080,.0120),True))
        d=cut(d,i.egg((.0640,.014,.170),(.0370,.0230,.0340),True),.012);bag=low(i.horn([(.030,-.012,.172),(.064,-.022,.168),(.104,-.006,.128)],[.004,.0100,.004],8,True),i.horn([(.040,-.030,.170),(.070,-.038,.158),(.102,-.024,.126)],[.003,.0075,.003],8,True));d=blend(d,bag,.008)
        for yy,w in((.104,.075),(.126,.062),(.148,.040)): d=d+.0055/K*np.exp(-((y-yy+.30*x*x-.005*np.sin(X*52))/.0055)**2)*sm(w,w*.6,x)*sm(.05,.09,z)
        ea=i.horn([(.148,.012,-.020),(.196,.030,-.044),(.244,.066,-.062),(.274,.100,-.070)],[.030,.036,.024,.003],12,True);ea=cut(ea,i.horn([(.176,.022,-.006),(.218,.048,-.024),(.250,.076,-.040)],[.012,.020,.008],8,True),.01);ea=cut(ea,i.egg((-.236,.036,-.05),(.018,.020,.04)));d=blend(d,ea,.018)
        d=np.maximum(d,np.where(z>.0,(scowl(i)-y)/K,-1.));d=np.maximum(d,(-.100-y)/K);te=low(*[i.horn([(a,-.078,q),(a,-.078-l*.6,q+.006),(a,-.078-l,q)],[w,w*.86,.0014],6) for a,q,l,w in((-.074,.152,.030,.0125),(-.042,.174,.024,.0115),(-.012,.180,.020,.0115),(.020,.180,.028,.0120),(.052,.170,.022,.0110),(.082,.146,.032,.0125))]);ro=np.maximum(i.egg((0,-.084,.072),(.104,.012,.100)),(scowl(i)+.002-y)/K)
        bw=low(*[i.horn([(a,.060+.18*(a-.03),q),(a+.012,.082+.22*(a-.03),q+.004),(a+.032,.094+.25*(a-.03),q-.010)],[.0135,.0100,.0010],6,True) for a,q in((.030,.196),(.056,.196),(.084,.180),(.110,.160))]);rg=np.maximum(np.hypot(np.hypot(X-.250,y-.030)-.0210,z+.060)-.0062,-9)/K*.8;return [(d,'sk'),(te,'tooth'),(ro,'ro'),(bw,'bw'),(rg,'ring')]
    return s
@thing('ogrejaw',(-.155,-.215,-.05),(.155,.075,.245),2600,cell=.0118)
def ogrejaw(m):
    m.update(sk=OGRE(),tooth=TOOTH,lip=Mat(0x5A2A22,shine=.5),so=ember_(.95,8.),ring=GOLD_())
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=blend(i.egg((0,-.128,.066),(.128,.056,.118)),i.egg((0,-.158,.146),(.062,.040,.048)),.05);d=blend(d,i.egg((.094,-.104,.040),(.046,.042,.062),True),.03);d=np.maximum(d,(y-scowl(i)+.006)/K);d=cut(d,i.egg((0,-.092,.076),(.086,.022,.084)));d=cut(d,i.egg((0,-.186,.186),(.006,.022,.02)),.006)
        lp=i.horn([(0,-.098,.184),(.040,-.096,.176),(.080,-.086,.146),(.112,-.070,.092)],[.0085,.0100,.0090,.0040],12,True);tk=i.horn([(.078,-.098,.156),(.096,-.062,.178),(.102,-.024,.180),(.098,.006,.170)],[.0215,.0190,.0125,.0014],10,True);te=low(*[i.horn([(a,-.098,q),(a,-.098+l,q+.006)],[w,.0030],4) for a,q,l,w in((-.042,.174,.028,.0115),(-.014,.182,.022,.0115),(.016,.182,.026,.0120),(.044,.174,.020,.0110))]);so=np.maximum(i.egg((0,-.098,.074),(.080,.016,.080)),-9);b=np.maximum(np.hypot(np.hypot(abs(i.x)-.098,z-.179)-.0190,y+.048)-.0065,-9)/K*.8
        return [(d,'sk'),(lp,'lip'),(low(tk,te),'tooth'),(so,'so'),(b,'ring')]
    return s
@thing('firebeard',(-.255,-.60,-.02),(.255,-.075,.37),5600,cell=.0135)
def firebeard(m):
    """борода: языки огня в три ряда, у подбородка белые, на концах красные"""
    g=np.random.default_rng(7);q=lambda p:np.clip((-.115-p[1]*K)/.40+.22*(fbm(p[0]*4,p[1]*4,p[2]*4,2)-.5),0,1);m.update(a=bright(lambda p:mix(mix(rgb(0xFFF2B0),rgb(0xFFAE30),sm(.02,.30,q(p))[:,None]),rgb(0xE23A0A),sm(.34,.86,q(p))[:,None]),.93),b=bright(lambda p:mix(mix(rgb(0xFFC23C),rgb(0xF46A14),sm(.02,.40,q(p))[:,None]),rgb(0xB4260A),sm(.40,.95,q(p))[:,None]),.90));A=[];B=[]
    for lay_,(n,yy,zz,l,out,w,wd) in enumerate(((11,-.105,.060,.33,.050,.034,.156),(10,-.128,.110,.41,.110,.034,.136),(8,-.150,.158,.35,.150,.031,.100))):
        for k in range(n): x=((k+.5)/n-.5)*2;a=x*wd;b=np.array([a,yy+.070*abs(x)**1.6,zz-.085*abs(x)**1.7]);L_=l*(1-.38*abs(x)**1.5)*g.uniform(.74,1.12);wv=.028*(1 if (k+lay_)%2 else -1);(A if (k+lay_)%2 else B).append(([tuple(b),tuple(b+[a*.35+wv*.7,-L_*.30,out*.8]),tuple(b+[a*.55-wv,-L_*.60,out*1.05]),tuple(b+[a*.60+wv*.4,-L_*.85,out*.95]),tuple(b+[a*.50+wv*1.1,-L_,out*.80])],[w*.62,w,w*.80,w*.40,.002]))
    return lambda i:[(lockset(i,A),'a'),(lockset(i,B),'b')]
@thing('boilercap',(-.245,.02,-.24),(.245,.40,.24),4800,cell=.0145)
def boilercap(m):
    """крышка от котла: сварные листы, болты, два рога-отвода и клапан"""
    m.update(ir=SOOTY(),i2=black(0x7A7888,0x403E4C,.6,1.2),go=GOLD_(),nail=brass(0xFFDC88,0xB07E2C),hr=hornmat(0x3A2A2C,0xB08A60,0xFFF0CC,lambda p:abs(p[0])*1.,.75,.95),rd=Mat(cloudy(0xD8402A,0x8A1C14,8.),shine=.6,edge=.8))
    def s(i):
        x,y,z=i.x,i.y,i.z;r=np.hypot(x,z/1.03);a=np.arctan2(x,z);dm=turned(i,[.070,.095,.150,.190,.214,.222],[.186,.186,.160,.118,.066,.010]);t=np.pi/3;b=(a+t/2)%t-t/2;sm_=np.maximum(dm-.0060/K,(abs(b)*r-.0125)/K*.8);br=np.maximum(np.maximum(r-.206,-(r-.150)),abs(y-.078)-.0135)-.003;q=(a+np.pi/18)%(np.pi/9)-np.pi/18;nl=np.sqrt((r-.198)**2+(q*.198)**2+(y-.090)**2)-.0100
        for yy,rr in((.130,.172),(.176,.137)): nl=np.minimum(nl,np.sqrt((b*rr)**2+(r-rr)**2+(y-yy)**2)-.0088)
        H_=i.horn([(.150,.120,-.010),(.200,.140,-.012),(.222,.190,-.010),(.206,.250,.0)],[.0300,.0265,.0170,.0015],12,True);cu=i.rod((.140,.112,-.010),(.178,.130,-.012),.0360,.0335,True);st=i.rod((0,.205,0),(0,.300,0),.0135);wh=np.minimum(np.hypot(np.hypot(x,z)-.050,y-.296)-.0095,np.maximum(np.maximum(np.minimum(abs(x),abs(z))-.0065,abs(y-.296)-.0065),np.hypot(x,z)-.050));kn=i.egg((0,.304,0),(.0175,.0150,.0175))
        return [(dm,'ir'),(sm_,'i2'),(br/K*.8,'i2'),(nl/K*.8,'nail'),(H_,'hr'),(low(cu,kn),'go'),(st,'go'),(wh/K*.8,'rd')]
    return s
@thing('furnace',(-.295,-.275,-.16),(.295,.335,.155),7800,cell=.0165)
def furnace(m):
    """топка в животе: чугунная рама на болтах, решётка, за ней угли, сверху бьют языки"""
    m.update(ir=SOOTY(),i2=black(0x7A7888,0x403E4C,.6,1.2),go=GOLD_(),nail=brass(0xFFDC88,0xB07E2C),so=bright(lambda p:mix(mix(rgb(0xFF3C04),rgb(0xFF8010),sm(.30,.52,fbm(p[0]*4+2,p[1]*4,p[2]*4,2))[:,None]),rgb(0xFFB428),(.75*sm(.130,.03,np.hypot(p[0]*K,p[1]*K+.03)))[:,None]),.93),co=Mat(cloudy(0x4A3A3A,0x1E1618,9.),shine=.2,edge=.5),fl=flamemat(.08,.32));g=np.random.default_rng(3);CO=[(x,-.128+.05*abs(np.sin(x*31))-.1*(abs(x)-.05)*0+.6*x*x*4,.022+.010*np.cos(x*50),r) for x,r in((-.112,.030),(-.070,.036),(-.022,.040),(.030,.036),(.076,.038),(.116,.028))]+[(-.046,-.062,.016,.030),(.052,-.066,.018,.032)]
    def s(i):
        x,y,z=i.x,i.y,i.z;r=np.hypot(x/1.10,y);a=np.arctan2(x/1.10,y);fr=np.maximum(np.maximum(r-.232,-(r-.158)),abs(z+.030)-.062)-.004;r1=np.hypot(r-.162,z-.034)-.0165;r2=np.hypot(r-.228,z-.022)-.0140;q=(a+np.pi/10)%(np.pi/5)-np.pi/10;nl=np.sqrt((q*.196)**2+(r-.196)**2+((z-.036)*1.2)**2)-.0170;back=i.egg((0,-.010,-.050),(.186,.172,.075))*K+.030*(fbm(i.p[0]*4+2,i.p[1]*4,i.p[2]*4,2)-.5)
        ba=low(*[np.maximum(np.hypot(x-c,z-.044-.020*np.cos(y*9))-.0118,r-.165) for c in(-.098,-.049,0,.049,.098)],np.maximum(np.hypot(y-.030,z-.060)-.0100,r-.165));co=low(*[i.egg((c[0],c[1],c[2]),(c[3],c[3]*.8,c[3])) for c in CO]);co=np.maximum(co+.10*fbm(i.p[0]*3,i.p[1]*3,i.p[2]*3,2)-.05,(r-.160)/K)
        F_=low(*[flamelet(x-u,y-v,z-w_,h_,h_*.24,ln,.14) for u,v,w_,h_,ln in((-.105,.085,.030,.190,-.10),(.0,.105,.040,.225,.06),(.105,.085,.030,.180,.14),(-.052,.060,-.010,.235,-.05),(.056,.060,-.010,.215,.10))]);hg=low(*[np.maximum(np.hypot(x-.268,z-.0)-.0165,abs(y-yy)-.034) for yy in(-.080,.080)],*[np.maximum(np.maximum(abs(x-.245)-.030,abs(y-yy)-.0165),abs(z-.012)-.010) for yy in(-.080,.080)]);lt=low(np.maximum(np.maximum(abs(x+.246)-.030,abs(y)-.026),abs(z-.018)-.014),np.hypot(np.hypot(x+.262,y+.010)-.024,z-.036)-.0070)
        return [(fr/K*.8,'ir'),(low(r1,r2)/K*.8,'i2'),(nl/K*.8,'nail'),(back/K*.8,'so'),(low(ba)/K*.8,'i2'),(co,'co'),(F_,'fl'),(low(hg,lt)/K*.8,'go')]
    return s
@thing('flue',(-.165,-.10,-.165),(.165,1.02,.165),5000,cell=.0170)
def flue(m,L=.62):
    """труба: клёпаные кольца, вмятины, раструб с зубцами, внутри огонь"""
    m.update(ir=SOOTY(),i2=black(0x7A7888,0x403E4C,.6,1.2),go=brass(0xD89A48,0x7E4A1C),nail=brass(0xFFDC88,0xB07E2C),so=ember_(.96,6.),fl=flamemat(L-.02,L+.32))
    def s(i):
        x,y,z=i.x,i.y,i.z;r=np.hypot(x,z);a=np.arctan2(x,z);R=np.interp(y,[-.05,L-.12,L-.04,L+.03],[.094,.084,.096,.118]);pi=np.maximum(np.maximum(r-R+.003*np.sin(a*3+y*14),-(r-R+.018)*(y>.2)-.02*(y<=.2)),np.maximum(-.06-y,y-L-.012*np.cos(a*7)));sl=np.maximum(np.hypot(np.where(abs(a)<1.,a*.09,9.),(y-L*.42+.0)*.36)-.0170,-(r-.05));pi=np.maximum(pi,-sl);ins=np.maximum(r-R+.024,np.maximum(-.04-y,y-L+.030))
        rg=low(*[np.maximum(abs(r-np.interp(yy,[-.05,L-.12],[.094,.084])-.004)-.0095,abs(y-yy)-.0165)-.002 for yy in(.02,L*.70)]);tp=np.hypot(r-.1155,y-L+.004)-.0155;q=(a+np.pi/7)%(2*np.pi/7)-np.pi/7;nl=low(*[np.sqrt((r-np.interp(yy,[-.05,L-.12],[.094,.084])-.0165)**2+(q*.09)**2+(y-yy)**2)-.0110 for yy in(.02,L*.70)]);F_=low(flamelet(x,y-L+.05,z,.330,.076,.10,.14),flamelet(x-.040,y-L+.04,z-.02,.200,.042,.40,.12),flamelet(x+.044,y-L+.04,z+.01,.220,.044,-.30,.12))
        return [(pi/K*.8,'ir'),(ins/K*.8,'so'),(rg/K*.8,'i2'),(tp/K*.8,'go'),(nl/K*.8,'nail'),(F_,'fl')]
    return s
@thing('boiler',(-.325,-.215,-.215),(.325,.215,.135),5600,cell=.0170)
def boiler(m):
    """котёл поперёк спины: обручи, болты, окошко с жаром и манометр"""
    m.update(ir=SOOTY(),i2=black(0x7A7888,0x403E4C,.6,1.2),go=GOLD_(),nail=brass(0xFFDC88,0xB07E2C),so=ember_(.95,7.),wh=Mat(0xF6EAD0,shine=.5),rd=Mat(0xD8301E,shine=.5))
    def s(i):
        x,y,z=i.x,i.y,i.z+.030;r=np.hypot(y,z);a=np.arctan2(y,-z);X=abs(x);R=.158*np.sqrt(np.maximum(1-(np.maximum(X-.170,0)/.135)**2,0));bd=np.maximum(r-R,X-.300)*.8;ho=low(*[np.maximum(abs(r-.160)-.0110,abs(X-xx)-.0190)-.002 for xx in(.060,.165)]);q=(a+np.pi/10)%(np.pi/5)-np.pi/10;nl=low(*[np.sqrt((q*.17)**2+(r-.1735)**2+(X-xx)**2)-.0115 for xx in(.060,.165)])
        w=np.hypot(x,y-.020);fr=np.maximum(np.hypot(w-.046,z+.158)-.0130,z);gl=np.maximum(w-.044,abs(z+.150)-.016);cr=np.maximum(np.maximum(np.minimum(abs(x),abs(y-.020))-.0065,w-.044),abs(z+.168)-.006);c=(.112,.062);g_=np.hypot(x-c[0],y-c[1]);ga=np.maximum(np.maximum(g_-.034,abs(z+.158)-.022),-np.maximum(g_-.027,-(z+.172)+-.0));gf=np.maximum(g_-.028,abs(z+.166)-.006);nd=np.maximum(np.maximum(abs((x-c[0])*.8-(y-c[1])*.6)-.0035,np.maximum(-((x-c[0])*.6+(y-c[1])*.8)-.004,(x-c[0])*.6+(y-c[1])*.8-.022)),abs(z+.173)-.004)
        return [(bd/K*.8,'ir'),(low(ho)/K*.8,'i2'),(nl/K*.8,'nail'),(low(fr,cr,ga)/K*.8,'go'),(gl/K*.8,'so'),(gf/K*.8,'wh'),(nd/K*.8,'rd')]
    return s
def stoker(r,h,g,z,x,bn,P,q,R0):
    """q — середина топки, R0 — её наклон"""
    put(lay,r,'Head','ogreface',h,1.);put(lay,r,'Maw','ogrejaw',h,1.);put(outlaws.firebeard,r,h);put(lay,r,'Head','boilercap',h+np.array([0,.030,-.014]),1.,rx(-6));put(lay,r,'Torso','furnace',q,1.06,R0)
    put(lay,r,bn,'forgehammer',g,1.,np.stack([x,z,np.array([0,1.,0])],1),.84,.158,.235)
    a=P('UpperArm.L');put(shoulder,r,1,'dark',4,3,.16,1.86,(abs(a[0])+.030,a[1]+.080,a[2]),-15);a=P('UpperArm.R');put(shoulder,r,-1,'sooty',3,0,.13,1.66,(abs(a[0])+.030,a[1]+.066,a[2]),-15)
    c=P('Chest');put(lay,r,'Chest','boiler',c+np.array([0,.055,-.305]),1.06,rx(-6))
    for s,L in((1,.62),(-1,.46)): put(lay,r,'Chest','flue',c+np.array([s*.190,.100,-.330]),1.06,rx(-11)@rz(-s*5),L)
