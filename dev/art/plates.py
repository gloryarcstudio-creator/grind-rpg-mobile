"""Наплечники, которые герой получает с первой звездой, отлитые по формулам: у каждого свои.
Оси чертежа: x от шеи наружу, y вверх от плеча, z вперёд; начало в середине пластины, размеры в метрах.
Новая пара: функция под @plate(герой, границы, треугольники на одно плечо, где стоит, наклон)."""
import numpy as np,forge,crowns
from plush import vane
from kiln import *
from armory import LEATHER,VOID,scale_mat
from crowns import bright,hornmat,cloth,K,low,IRON,SILVER
from weapons import At,fire_mat,tongue,stud,feather_mat
def enamel(a,b,f=2.5): return Mat(cloudy(a,b,f),metal=True,rise=hammered(.7),rough=.2)
class Sh(At):
    def tip(s,deg,c=(0,0)): return Sh(turn(s.p,np.radians(deg),2,(c[0]/K,c[1]/K,0)))
    def rad(s,rz=1.08): return np.hypot(s.x,s.z/rz)
    def dome(s,r,h,drop=.030,rz=1.08,y1=None):
        """купол с плоским низом на высоте -drop; y1 оставляет от него только нижний пояс"""
        d=np.maximum(s.egg((0,-drop,0),(r,h+drop,r*rz)),-(s.y+drop)/K);return d if y1 is None else np.maximum(d,(s.y-y1)/K)
    def rim(s,y,r,t,rz=1.08): return (np.hypot(s.rad(rz)-r,s.y-y)-t)/K*.95
    def studs(s,n,y,r,t,ph=0.,rz=1.08):
        a=np.arctan2(s.z/rz,s.x)-ph;w=2*np.pi/n;a=(a+w/2)%w-w/2;R=s.rad(rz);return (np.sqrt((R*np.cos(a)-r)**2+(R*np.sin(a))**2+(s.y-y)**2)-t)/K*.95
    def shell(s,r,h,drop=.030,belt=.030,lame=24,n=14,rz=1.08):
        """пластина, пояс каймы, заклёпки и нижняя пластина, выглядывающая из-под верхней"""
        at=lambda y:r*np.sqrt(max(0,1-((y+drop)/(h+drop))**2));D=s.dome(r,h,drop,rz)
        bl=low(s.dome(r+.0055,h+.0055,drop,rz,-drop+belt),s.rim(-drop,r+.004,.0090,rz),s.rim(-drop+belt,at(-drop+belt)+.004,.0048,rz));st=s.studs(n,-drop+belt*.52,at(-drop+belt*.52)+.0065,.0062,.2,rz)
        q=s.tip(lame,(0,-drop));r2=r*.955;L=np.maximum(np.maximum(q.dome(r2,h*.9,drop,rz),(-q.x+.02)/K),(s.y+drop)/K);e=np.maximum(q.rim(-drop,r2+.003,.0078,rz),(-q.x+.02)/K);return D,bl,st,L,e
    def crest(s,r,h,drop=.030,w=.012,t=.007,rz=1.08,ph=0.):
        """гребень по верху поперёк плеча"""
        z=s.z if not ph else s.z*np.cos(ph)-s.x*np.sin(ph);return np.maximum(s.dome(r+t,h+t,drop,rz),(abs(z)-w+.35*np.maximum(0,.0))/K*.95)
PLATES={}
def plate(name,lo,hi,tris,at=(.215,1.505),tilt=22,**kw):
    def put(f): PLATES[name]=(f,lo,hi,tris,at,tilt,kw);return f
    return put
def make(H,name):
    f,lo,hi,tris,at,tilt,kw=PLATES[name];o=[];t=np.radians(tilt)
    for s,sd in((1,'.L'),(-1,'.R')):
        m={};g=f(m);A=np.stack([[s*np.cos(t),-np.sin(t),0],[s*np.sin(t),np.cos(t),0],[0,0,1.]],1)*K
        o.append(forge.cast(H,kw.get('bone','Shoulder')+sd,lambda p:g(Sh(p)),m,(A,np.array([s*at[0],at[1],.006])),Sh.P(lo),Sh.P(hi),tris,kw.get('cell',.0145),kw.get('colour',.03),relief=kw.get('relief',()),up=(s*np.sin(t),np.cos(t),0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief','bone')}))
        R_=A/K;o+=plumes(H,name,s,sd,lambda q:np.array([s*at[0],at[1],.006])+R_@np.array(q,float),lambda q:R_@np.array(q,float))
    return o
# ================================================================ Искра: синяя эмаль и три языка пламени
def quilt(k=1.75,deep=.010):
    """стёганая кожа: подушечки ромбами, между ними гладкие ложбинки швов. Возвращает рельеф и ту же меру от шва (0) до середины подушечки (1)"""
    def g(p):
        a=np.arctan2(p[2],p[0]+.10);b=np.hypot(p[0]+.10,p[2])*2.2;u=(a*1.3+b*1.5)*k*.5;v=(a*1.3-b*1.5)*k*.5;return np.sqrt(np.clip(np.abs(np.sin(u*np.pi)*np.sin(v*np.pi)),0,1))
    return lambda p:deep*g(p),g
RISE,SEAM=quilt()
@plate('iskra',(-.16,-.13,-.17),(.27,.34,.17),3400,relief=('hide',))
def iskra(m):
    m.update(hide=Mat(lambda p:mix(rgb(0x1E100C),cloudy(0x443029,0x33231E,3)(p),np.full((len(p[0]),1),.8)),shine=.40,rise=lambda p:.005*fbm(p[0]*6,p[1]*6,p[2]*6,2)),gold=GOLD,fire=fire_mat(.06,.27),dark=Mat(cloudy(0x4E2E24,0x321C18,4),shine=.3,rise=lambda p:.020*fbm(p[0]*7,p[1]*7,p[2]*7,3)))
    def s(i):
        D,bl,st,L,e=i.shell(.126,.082);cr=i.crest(.126,.082,w=.0085,t=.005);f=low(*[tongue(i,(-.012+.046*k,.066-.016*k,0),(.10+.42*k,1,-.10),.225-.030*k,.052-.004*k,(-1)**k,.8) for k in range(3)])
        cp=low(*[(np.sqrt((i.x-(-.012+.046*k))**2+(i.y-(.074-.018*k))**2*1.6+i.z**2)-.0275)/K*.8 for k in range(3)])
        return [(D+.008,'hide'),(low(bl,cr,e,cp),'gold'),(st,'dark'),(L,'dark'),(f,'fire')]
    return s
# ================================================================ Вереск: листья и месяц
@plate('veresk',(-.16,-.13,-.18),(.24,.30,.18),2800)
def veresk(m):
    m.update(pu=enamel(0x9A5CD8,0x5E2E9A),gold=GOLD,gem=gem(0x46F0A0),leaf=Mat(cloudy(0x4FC488,0x1F7A56,5),shine=.12,edge=.3),dark=enamel(0x6A3AA8,0x3E2070))
    def s(i):
        D,bl,st,L,e=i.shell(.112,.072);lv=low(*[i.leaf((.018*np.cos(a),.070,.018*np.sin(a)),(np.cos(a),.10,np.sin(a)),(.25*np.cos(a),1,.25*np.sin(a)),.128,.036,.85) for a in(-1.15,-.38,.38,1.15,2.2,-2.2)])
        t=np.linspace(-1.75,1.75,9);mo=i.horn([(np.sin(q)*.066+.014,.146-np.cos(q)*.066,0) for q in t],[.0015,.0085,.0135,.0160,.0170,.0160,.0135,.0085,.0015],24);g=i.crystal((.014,.090,0),(.014,.196,0),.0210,6,.5,.3,.3);o,gm=stud(i,(.012,.086,0),(0,1,0),.026)
        return [(D,'pu'),(low(bl,e,mo,o),'gold'),(low(st,g,gm),'gem'),(L,'dark'),(lv,'leaf')]
    return s
# ================================================================ Гром: сталь, гребень, рога
@plate('grom',(-.17,-.17,-.18),(.27,.27,.18),3100,(.220,1.512))
def grom(m):
    m.update(steel=Mat(0xC4CEE0,metal=True,rise=hammered(1.6),rough=.25),gold=GOLD,blue=enamel(0x3A86C8,0x1C4E8A),horn=hornmat(0x9A7A50,0xE2CDA0,0xFFF8E6,lambda p:p[1],.35,1.05))
    def s(i):
        D,bl,st,L,e=i.shell(.142,.090,.030,.034,26,16);cr=i.crest(.142,.090,w=.0125,t=.0075);H=[];C=[]
        for k in range(2): x=.012+.062*k;b=(x,.080-.022*k,0);H.append(i.horn([b,(x+.030+.012*k,.135-.020*k,-.004),(x+.050+.028*k,.190-.024*k,-.010),(x+.046+.036*k,.240-.030*k,-.016)],[.0265,.0240,.0150,.0015],11));C.append(low(i.rod((x,.078-.022*k,0),(x+.013+.006*k,.108-.022*k,-.002),.0325,.0305),i.rod((x+.012+.005*k,.104-.022*k,-.002),(x+.015+.006*k,.112-.022*k,-.002),.0345,.0340)))
        z=low(*[i.studs(1,0,0,.0,0) for _ in()]) if 0 else None
        return [(D,'steel'),(low(bl,cr,e,*C),'gold'),(st,'steel'),(L,'blue'),(low(*H),'horn')]
    return s
# ================================================================ Клык: кожа, кость и клыки
@plate('klyk',(-.17,-.14,-.18),(.26,.28,.18),2900,relief=('red','dark'))
def klyk(m):
    m.update(red=Mat(cloudy(0x4C3A34,0x2E2220,3),shine=.45,rise=lambda p:.022*fbm(p[0]*5,p[1]*5,p[2]*5,3)),dark=Mat(cloudy(0x3E2C26,0x261A17,4),shine=.3,rise=lambda p:.020*fbm(p[0]*7,p[1]*7,p[2]*7,3)),bone=Mat(0x6E6664,metal=True,rise=hammered(1.4),rough=.4),iron=Mat(0xA8AEBC,metal=True,rise=hammered(),rough=.3),tusk=hornmat(0xB08C58,0xF0E0B8,0xFFFBEE,lambda p:p[1],.30,1.05))
    def s(i):
        D,bl,st,L,e=i.shell(.128,.080,.030,.028,24,12);T=[];C=[]
        for k in range(3): x=-.022+.052*k;y=.068-.014*k;z=.022-.026*k;T.append(i.horn([(x,y,z),(x+.034+.010*k,y+.065,z-.004),(x+.046+.022*k,y+.120-.012*k,z-.018),(x+.030+.034*k,y+.180-.026*k,z-.034)],[.0250,.0230,.0140,.0014],11));C.append(low(*[i.rod((x+.006*j,y+.008+.013*j,z),(x+.006*j+.004,y+.014+.013*j,z),.0295-.0012*j) for j in range(3)]))
        sm_=i.studs(9,.030,.096,.0085,.0)
        return [(D,'red'),(low(bl,e),'bone'),(low(st,sm_),'iron'),(low(L,*C),'dark'),(low(*T),'tusk')]
    return s
# ================================================================ Север: друза льда
@plate('sever',(-.17,-.14,-.19),(.32,.35,.19),2900)
def sever(m):
    m.update(ice=ice(0x2E92D8,0x78CCFA,0xF0FBFF),plate=Mat(0x8CCBEA,metal=True,rise=hammered(1.2),rough=.2),rime=Mat(cloudy(0xCDE8FA,0x8FC2E6,5),shine=.4),low=enamel(0x4AA0D0,0x2A6CA8));m['ice'].lit=.42;m['rime'].lit=.20
    G=[((-.014,.060,.006),(.10,1,.02),.165,.0310),((.036,.056,-.020),(.52,1,-.20),.150,.0280),((.066,.040,.018),(.92,1,.22),.125,.0250),((.094,.014,-.012),(1.30,.72,-.14),.105,.0220),((.012,.056,.050),(.26,1,.66),.080,.0185),((.014,.056,-.056),(.24,1,-.74),.090,.0190),((.068,.028,.064),(.80,.8,.80),.066,.0150)]
    def s(i):
        D,bl,st,L,e=i.shell(.130,.080);C=[]
        for n,(c,d,l,r) in enumerate(G): d=np.array(d)/np.linalg.norm(d);C.append(i.crystal(c,np.array(c)+d*l,r,6,.42,n*.7,.22))
        nz=(.010*fbm(i.p[0]*7,i.p[1]*7,i.p[2]*7,3)-.005)/K*1.6;ic=i.studs(11,-.030,.131,.0,.1);a=np.arctan2(i.z/1.08,i.x)-.1;w=2*np.pi/11;a=(a+w/2)%w-w/2;q=Sh((i.rad()*np.cos(a)/K,i.p[1],i.rad()*np.sin(a)/K));dr=q.thorn((.131,-.032,0),(.134,-.075,0),.0085)
        return [(D,'plate'),(low(bl,e)-nz*.35,'rime'),(low(dr,*C),'ice'),(L,'low'),(i.rim(.052,.088,.010)-nz,'rime')]
    return s
# ================================================================ Яра: солнечная бронза и перья
@plate('yara',(-.16,-.17,-.24),(.33,.22,.24),3300,relief=('gold',))
def yara(m):
    ray=lambda p:.007*fbm(p[0]*6,p[1]*6,p[2]*6,3)      # гладкий кованый купол, как на портрете
    m.update(gold=Mat(0xFFB836,metal=True,rise=ray,rough=.2),rim=GOLD,cream=Mat(cloudy(0xF6EAD0,0xD8C49A,4),shine=.4),tq=gem(0x22D8C4))
    def s(i):
        D,bl,st,L,e=i.shell(.126,.084,.030,.017,20,8)
        return [(D,'gold'),(bl,'cream'),(st,'rim'),(e,'rim'),(L,'gold')]
    return s
# ================================================================ Вихрь: завиток ветра
@plate('vikhr',(-.16,-.13,-.17),(.25,.22,.17),2800,relief=('cream',))
def vikhr(m):
    """светлый стёганый наплечник в синей кайме, посередине золотой гребень с камнем"""
    rise,seam=quilt(1.5,.012)
    m.update(cream=Mat(lambda p:mix(cloudy(0xF8EED8,0xE8DABA,2)(p),rgb(0xB89C6C)*np.ones((len(p[0]),1),F),(.55*seam(p))[:,None]),shine=.25,rise=rise,edge=.5),ind=enamel(0x3450C8,0x1C2C86),gold=GOLD,gem=gem(0x6CCBFF),dark=enamel(0x24348A,0x141E54))
    def s(i):
        D,bl,st,L,e=i.shell(.126,.082,.030,.030);D=D+.018;b2=low(bl);cr=i.crest(.126,.082,w=.0165,t=.006);o,g=stud(i,(.034,.060,.070),(.25,.8,.70),.0270)
        return [(D,'cream'),(low(b2,cr),'ind'),(low(e,o),'gold'),(low(g),'gem'),(low(st),'gold'),(L,'dark')]
    return s
# ================================================================ Зола: чугун с трещинами жара
@plate('zola',(-.17,-.13,-.18),(.27,.33,.18),2900)
def zola(m):
    m.update(iron=Mat(cloudy(0x4E444E,0x2E262E,3),metal=True,rise=hammered(2.),rough=.35),hot=bright(lambda p:mix(rgb(0xFF7A1E),rgb(0xFFD860),noise(p[0]*4,p[1]*4,p[2]*4)[:,None]),.9),rim=Mat(0xE8812E,metal=True,rise=hammered(.5),rough=.2),obs=Mat(cloudy(0x3A3040,0x16121A,3),shine=1.,edge=1.2),fire=fire_mat(.05,.25),dark=IRON)
    G=[((-.020,.052,.030),(.0,1,.18),.135,.0230),((.042,.048,-.030),(.42,1,-.20),.150,.0240),((.084,.026,.012),(1.0,1,.14),.130,.0215),((.030,.040,.062),(.35,1,.75),.080,.0165),((.108,-.004,-.030),(1.3,.7,-.3),.100,.0170)]
    def s(i):
        D,bl,st,L,e=i.shell(.128,.080,.030,.026);p=i.p;w=.35*fbm(p[0]*3,p[1]*3,p[2]*3,2);ck=np.maximum(D-.006,abs(fbm(p[0]*2.6+w,p[1]*2.6,p[2]*2.6+w,2)-.5)*.42-.0085);C=[]
        for n,(c,d,l,r) in enumerate(G): d=np.array(d)/np.linalg.norm(d);C.append(i.crystal(c,np.array(c)+d*l,r,5,.55,n*.9,.3))
        f=low(tongue(i,(.012,.062,.000),(.12,1,-.08),.200,.044,1,.8),tongue(i,(.066,.040,-.006),(.66,1,-.10),.165,.040,-1,.8))
        return [(D,'iron'),(low(bl,e),'rim'),(low(ck,st),'hot'),(L,'dark'),(low(*C),'obs'),(f,'fire')]
    return s
# ================================================================ Булат: чешуя и рога
def shield(s,r=.150,h=.100,low_=.060,rim=.027,horns=((-.038,.1),),hl=1.,hr=1.,gold=.0062):
    """наплечник Булата, как на портрете: гладкий купол, понизу и со стороны шеи широкая плоская золотая кайма углом, заклёпки вдоль каймы, сверху рога в тёмно-алых гнёздах"""
    x,y,z=s.x,s.y,s.z;E=s.egg((0,-.030,0),(r,h+.030,r*1.04))
    yb=lambda x,z:-low_*.55-low_*.75*np.maximum(0,1-abs(x-.015)/(r*.95))*sm(.15*r,.75*r,abs(z))-low_*.35*sm(.55*r,r,x)
    out=lambda x,y,z:np.maximum(-(x+r*.66+.30*(y+.03)),(yb(x,z)-y)*.86)
    o=out(x,y,z);sh=np.maximum(E,-(E+.0085/K));D=np.maximum(sh,o/K)
    lip=.0022*np.exp(-((o+.0035)/.0032)**2)+.0022*np.exp(-((o+rim-.003)/.0032)**2)
    G=np.maximum(np.maximum(E-(gold+lip)/K,-(E+.0085/K)),np.maximum(o-.0025,-(o+rim))/K*.9)
    pts=[]
    for a in np.radians((18,52,88,124,-18,-52,-88,-124)):          # заклёпки на красном вдоль каймы
        for t in np.linspace(.15,2.0,160):
            q=np.array([r*np.sin(t)*np.cos(a),-.030+(h+.030)*np.cos(t),r*1.04*np.sin(t)*np.sin(a)])
            if out(*[np.array([v]) for v in q])[0]>-(rim+.011): pts.append(q);break
    st=low(*[(np.sqrt((x-q[0])**2+(y-q[1])**2+(z-q[2])**2)-.0066)/K for q in pts]);H=[];B=[]
    for hx,hz in horns:
        yy=-.030+(h+.030)*np.sqrt(max(0,1-(hx/r)**2-(hz/r/1.04)**2));n=np.array([hx/r**2,(yy+.03)/(h+.03)**2,hz/r**2]);n/=np.linalg.norm(n);n=n*[1.5,1,1];n/=np.linalg.norm(n);c=np.array([hx,yy,hz]);L=.150*hl;u=np.array([.35,.55,-.12])
        P=[c-n*.012,c+n*L*.34,c+n*L*.68+u*L*.06,c+n*L*1.0+u*L*.20];H.append(s.horn([tuple(q) for q in P],[.0300*hr,.0240*hr,.0135*hr,.0012],12));B.append(s.rod(tuple(c-n*.030),tuple(c-n*.020),.0420*hr,.0370*hr))
    return D,G,st,low(*H),low(*B)
def dragonmats(m):
    m.update(red=enamel(0xA01A15,0x5A0B0E),gold=GOLD,horn=hornmat(0x6A4C34,0xD0B88C,0xF8ECD2,lambda p:p[1]+.5*p[0],.42,1.25),socket=enamel(0x7C1614,0x420A0D),gem=gem(0xFFB02E),dark=enamel(0x6A1618,0x3A0A0E))
@plate('grom_base',(-.17,-.14,-.18),(.24,.27,.18),3200,(.206,1.502),18)
def grom_base(m):
    """свой наплечник Грома: гладкая тёмная сталь двумя ступенями, широкая золотая кайма углом, сверху толстый золотой шип"""
    m.update(steel=Mat(0x808B9C,metal=True,rise=hammered(.9),rough=.25),gold=GOLD)
    def s(i):
        D,G,st,H,B=shield(i,.146,.090,.056,.031,((.008,.006),),.5,.5,.0098);x,y,z=i.x,i.y,i.z
        D=low(D,*[np.maximum(D-w/K,(x-q-.25*y-.9*z*z)/K*.9) for q,w in((.082,.0022),(.040,.0046))])          # ступени: верхняя пластина лежит на нижней
        c=np.array([.006,.084,0.]);n=np.array([.13,1.,-.06]);n/=np.linalg.norm(n);sp=low(i.rod(tuple(c-n*.010),tuple(c+n*.118),.0345,.0016),i.rod(tuple(c-n*.014),tuple(c-n*.002),.0385,.0375))
        return [(D,'steel'),(low(G,sp),'gold'),(st,'steel')]
    return s
@plate('bulat_base',(-.16,-.13,-.17),(.22,.20,.17),3000,(.204,1.500),18)
def bulat_base(m):
    """свой наплечник Булата: один короткий рог; три длинных приходят с первой звездой"""
    dragonmats(m);f=lambda i:shield(i,.136,.084,.052,.024,((.008,.006),),.66,.86)
    def s(i): D,G,st,H,B=f(i);return [(D,'red'),(low(G,st),'gold'),(H,'horn'),(B,'socket')]
    return s
@plate('bulat',(-.20,-.15,-.20),(.30,.32,.21),4600,(.214,1.520),18)
def bulat(m):
    """наплечник первой звезды закрывает свой целиком: шире, рога длиннее, на кайме спереди янтарь"""
    dragonmats(m);f=lambda i:shield(i,.166,.104,.074,.030,((-.060,.040),(.006,.006),(.074,-.032)),1.0,1.04)
    def s(i):
        D,G,st,H,B=f(i);o,g=stud(i,(.018,-.052,.150),(.12,.25,1.),.0225);return [(D,'red'),(low(G,st,o),'gold'),(H,'horn'),(B,'socket'),(g,'gem')]
    return s
# ================================================================ Мара: череп-страж
@plate('mara',(-.17,-.13,-.18),(.27,.28,.19),3800)
def mara(m):
    m.update(pu=enamel(0x6E46B8,0x3A2070),sil=SILVER,bone=Mat(cloudy(0xF6EEDC,0xD2C4A6,4),shine=.4,rise=lambda p:.010*fbm(p[0]*8,p[1]*8,p[2]*8),edge=.6),soul=bright(0x5CF5DC,1.),void=VOID,dark=enamel(0x46308A,0x241450),horn=hornmat(0x5A4A7A,0xB8B0D0,0xFFFFFF,lambda p:p[1],.0,.75))
    def s(i):
        D,bl,st,L,e=i.shell(.124,.074);a=.35;c,k=np.cos(a),np.sin(a);x=i.x-.006;z=i.z-.022;G=1.42;q=Sh(((x*c-z*k)/K/G,(i.y-.140)/K/G,(x*k+z*c)/K/G))     # лицом вперёд и чуть наружу
        sk=q.egg((0,.010,-.012),(.0560,.0520,.0620));fc=q.egg((0,-.016,.026),(.0400,.0360,.0300));jw=box(q.p,q.P((0,-.045,.030)),(.0250/K,.0130/K,.0190/K),.010/K);ch=q.egg((.030,-.014,.032),(.0145,.0110,.0150),True);b=blend(blend(blend(sk,fc,.05),jw,.04),ch,.04);br=q.rod((.008,.016,.047),(.034,.013,.037),.0082,.0060,True);b=blend(b,br,.03)
        ey=q.egg((.0195,-.003,.050),(.0145,.0125,.0180),True);no=q.egg((0,-.020,.058),(.0050,.0085,.0100));tw=np.maximum(abs(((q.x+.004)%.008)-.004)-.0010,abs(q.x)-.022)/K;th=np.maximum(np.maximum(tw,abs(q.y+.0480)/K-.010/K),(.040-q.z)/K);b=cut(cut(cut(b,ey),no),th)
        gl=q.egg((.0190,-.002,.0415),(.0085,.0080,.0080),True);H=low(*[i.horn([(x0,y0,z0),(x0+.052,y0+.030,z0-.012),(x0+.078,y0+.085,z0-.022),(x0+.066,y0+.142-.02*n,z0-.034)],[.0190,.0170,.0105,.0012],11) for n,(x0,y0,z0) in enumerate(((.070,.030,-.030),(.096,.002,.010),(.050,.034,-.078)))])
        return [(D,'pu'),(low(bl,e),'sil'),(st,'soul'),(L,'dark'),(b*G,'bone'),(gl*G,'soul'),(H,'horn')]
    return s
# ================================================================ Ворон: перья и янтарь
@plate('voron',(-.17,-.20,-.23),(.31,.17,.23),3300,(.205,1.462),27)
def voron(m):
    """янтарная застёжка на плече, под накидкой героя ещё два ряда длинных перьев с золотыми кончиками (plumes)"""
    m.update(gold=GOLD,am=gem(0xFFA826))
    def s(i):
        o,g=stud(i,(-.016,-.026,.126),(-.05,.35,1.),.0240);return [(o,'gold'),(g,'am')]
    return s
def plumes(H,name,s,sd,put,turn_,k=1.):
    """перья поверх литой пластины: острые, с разрывами по краю (plush.vane), рядами от кромки вверх"""
    rng=np.random.default_rng(4 if s>0 else 9);o=[]
    def row(n,y,r,L,w,up,sp,cols,edge,bend=.16,one=True,ph=0.):
        for j,a in enumerate(np.linspace(-sp,sp,n)+ph):
            c,e=cols[j%len(cols)],edge[j%len(edge)];g=rng.normal(0,.05,3);o.append(vane(H,put((r*np.cos(a)*.92,y+rng.normal(0,.003),r*np.sin(a))),turn_((np.cos(a)+g[0],up+g[1],np.sin(a)*1.08+g[2])),turn_((.35*np.cos(a),1,.35*np.sin(a))),L*k*(1-.18*abs(a/sp))*rng.uniform(.92,1.10),w*k,c,'Shoulder'+sd,edge=e,bend=-bend*rng.uniform(.7,1.3),sweep=rng.normal(0,.04),cuts=[(rng.choice((-1,1)),rng.uniform(.42,.58)),(rng.choice((-1,1)),rng.uniform(.68,.82))],one=one))
    if name=='mantle':
        C=[(0x0E111C,0x1E2640,0x182038),(0x10131F,0x2A3658,0x202A4A),(0x0C0F18,0x171C2E,0x11151F)];E=[(0x2A3350,0x40548C,0x5670AE),(0x2C3860,0x5069A4,0x6E8CC8),(0x20283E,0x323F64,0x40507E)]
        row(8,-.040,.074,.270,.0400,-.95,1.50,C,E,one=False);row(8,-.022,.076,.235,.0385,-.66,1.55,C[1:]+C[:1],E[1:]+E[:1],one=False,ph=.11);row(7,.004,.068,.190,.0350,-.38,1.55,C[2:]+C[:2],E[2:]+E[:2],one=False);row(6,.026,.052,.145,.0310,-.16,1.60,C,E,one=False,ph=.14)
    if name=='voron':
        D1,D2,G1,G2=(0x0E111C,0x1B2238,0x1E2640),(0x0C0F18,0x171C2E,0x1A2034),(0xD8962A,0xF2B848),(0xFFD27A,0xFFE6A8);C=[D1+(0x1E2640,0x1E2640)+G1];E=[(0x2A3350,0x40548C,0x40548C,0x4A609A,0x4A609A)+G2]
        row(9,-.040,.082,.335,.0400,-.80,1.50,C,E,one=False);row(8,-.022,.082,.285,.0385,-.48,1.50,[D1,D2],[(0x2A3350,0x40548C,0x6E8CC8),(0x2C3860,0x5069A4,0x86A8EC)],one=False,ph=.11)
    if name=='yara':
        C=[(0x0E6E6C,0x1FA99C,0x2AC4B4),(0xD8C49A,0xF6EAD0,0xFBF2DC),(0xB4461A,0xE8782E,0xFFA848)];E=[(0x22A094,0x4ADCCC,0x8CF4E4),(0xF0E2BE,0xFFF8E6,0xFFFFFF),(0xE07030,0xFFB060,0xFFD490)]
        row(9,-.046,.080,.150,.0235,-.95,1.35,C,E,one=False)
    return o
def mantle(H,name,at,tilt,k=1.):
    """те же перья без литой пластины: накидка самого героя"""
    o=[];t=np.radians(tilt)
    for s,sd in((1,'.L'),(-1,'.R')): R_=np.stack([[s*np.cos(t),-np.sin(t),0],[s*np.sin(t),np.cos(t),0],[0,0,1.]],1);o+=plumes(H,name,s,sd,lambda q:np.array([s*at[0],at[1],at[2]])+R_@(np.array(q,float)*k),lambda q:R_@np.array(q,float),k)
    return o
# ================================================================ Лиса: листва в три ряда
@plate('lisa',(-.15,-.15,-.21),(.29,.17,.21),2900,(.205,1.500),20)
def lisa(m):
    m.update(hide=Mat(cloudy(0x8A5A34,0x5A3820,4),shine=.3,rise=lambda p:.020*fbm(p[0]*7,p[1]*7,p[2]*7,3)),gold=GOLD,gem=gem(0x8CF25A),l1=Mat(cloudy(0x4E9A48,0x2A6A34,5),shine=.35,edge=.6),l2=Mat(cloudy(0x84C95A,0x4E9A40,5),shine=.35,edge=.6),l3=Mat(cloudy(0xCDEB78,0x8CC850,5),shine=.35,edge=.6))
    def row(i,n,y,r,L,w,up,sp,bend): return low(*[i.leaf((r*np.cos(a)*.9,y,r*np.sin(a)),(np.cos(a),up,np.sin(a)*1.08),(.35*np.cos(a),1,.35*np.sin(a)),L*(1-.14*abs(a/sp)),w,bend) for a in np.linspace(-sp,sp,n)])
    def s(i):
        D=i.dome(.108,.066);e=i.rim(-.030,.110,.0085);o,g=stud(i,(.0,.074,0),(0,1,0),.030)
        return [(D,'hide'),(low(e,o),'gold'),(g,'gem'),(row(i,5,-.022,.060,.205,.0470,-.10,1.45,.55),'l1'),(row(i,4,.014,.046,.170,.0420,.06,1.15,.75),'l2'),(row(i,5,.046,.028,.115,.0320,.20,2.0,.95),'l3')]
    return s
# ================================================================ Искра, вторая звезда: наручи с пламенем
@plate('iskra2',(-.20,-.09,-.15),(.14,.27,.10),2300,(.455,1.433),0,bone='LowerArm')
def iskra2(m):
    m.update(blue=enamel(0x3C68D8,0x1E3C9A),gold=GOLD,gem=gem(0xFF9A2A),fire=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.075,.115,np.hypot(p[1],p[2])*K)[:,None]),rgb(0xF2500E),sm(.115,.190,np.hypot(p[1],p[2])*K)[:,None]),.92))
    def s(i):
        zc=np.interp(i.x,[-.095,-.045,.045,.10],[.004,.006,.020,.028]);r=np.hypot(i.y,i.z-zc);R=np.interp(i.x,[-.095,-.050,.020,.095],[.0575,.0680,.0600,.0530]);T=lambda x0,t:(np.hypot(r-np.interp(x0,[-.095,-.050,.020,.095],[.0575,.0680,.0600,.0530]),i.x-x0)-t)/K*.9
        B=np.maximum(r-R,abs(i.x)-.092)/K*.8;b2=np.maximum(np.maximum(r-R-.0050,abs(abs(i.x)-.075)-.017),0*r-1)/K*.8;rm=low(T(-.092,.0085),T(-.057,.0050),T(.057,.0050),T(.092,.0080));cr=np.maximum(np.maximum(r-R-.0085,abs(np.arctan2(i.z-zc,i.y))*.062-.0230*np.clip(1-abs(i.x)/.085,.15,1)),abs(i.x)-.088)/K*.7
        o,g=stud(i,(.004,.074,.014),(0,1,0),.0260);st=low(*[(np.sqrt((abs(i.x)-.075)**2+(r-R-.006)**2+((np.arctan2(i.z-zc,i.y)-a)*.062)**2)-.0062)/K*.9 for a in(-1.1,1.1,1.9,-1.9)]);F=low(*[tongue(i,(-.020-.034*k,.052,-.022-.010*k),(-.55,1,-.52),(.165,.155,.130)[k],.0310,(-1)**k,.8) for k in range(3)])
        return [(B,'blue'),(low(b2,rm,cr,o),'gold'),(low(g,st),'gem'),(F,'fire')]
    return s
