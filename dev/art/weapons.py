"""Оружие героев, отлитое по формулам: посохи Вереск, Севера и Золы, коса Мары, копьё Яры, чакры Вихря, меч Булата, молот Грома.
Оси чертежа: y вдоль древка от кулака, x к кромке, z поперёк; размеры в метрах. Новая вещь: функция под @arm(имя, границы, треугольники)."""
import numpy as np,forge,crowns
from kiln import *
from armory import LEATHER,VOID
from scipy.interpolate import PchipInterpolator,CubicSpline
from crowns import bright,hornmat,cloth,K,low,IRON,SILVER
F=np.float32
class At(crowns.In):
    """то же, что In, только начало в кулаке"""
    Y0=0.;P=staticmethod(lambda c:(c[0]/K,c[1]/K,(c[2] if len(c)>2 else 0.)/K))
    def collar(s,y,h,r,rnd=.004): return tube(s.p,(0,y/K,0),r/K,h/K,1,rnd/K)
    def torus(s,y,R,r): return ring(s.p,(0,y/K,0),R/K,r/K,1)
    def spin(s,a):
        """те же точки, повёрнутые вокруг древка"""
        c,k=np.cos(a),np.sin(a);return At((s.p[0]*c+s.p[2]*k,s.p[1],-s.p[0]*k+s.p[2]*c))
    def fold(s,n,ph=0.):
        """один лепесток вместо n: точка поворачивается к ближайшему, поэтому n одинаковых частей стоят как одна"""
        a=np.arctan2(s.p[2],s.p[0])-ph;t=2*np.pi/n;a=(a+t/2)%t-t/2;r=np.hypot(s.p[0],s.p[2]);return At((r*np.cos(a),s.p[1],r*np.sin(a)))
    def helix(s,R,turns,r,y0,y1,ph=0.):
        q=np.hypot(s.x,s.z);a=np.arctan2(s.z,s.x);k=turns*2*np.pi/(y1-y0);d=(a-k*(s.y-y0)-ph+np.pi)%(2*np.pi)-np.pi;e=np.maximum(np.maximum(y0-s.y,s.y-y1),0);return (np.sqrt((q-R)**2+(d*R/np.sqrt(1+(k*R)**2))**2+e*e)-r)/K*.75
    def leaf(s,c,d,n,L,w,bend=.2):
        """лист: d вдоль, n лицом, кончик гнётся"""
        d=np.array(d,float);d/=np.linalg.norm(d);n=np.array(n,float);n-=d*(n@d);n/=np.linalg.norm(n);e=np.cross(n,d);q=[s.x-c[0],s.y-c[1],s.z-c[2]];u=sum(q[i]*d[i] for i in range(3));v=sum(q[i]*e[i] for i in range(3));h=sum(q[i]*n[i] for i in range(3));t=np.clip(u/L,0,1);h=h+bend*L*t*t-.18*abs(v)
        W=w*np.sin(np.pi*np.clip(t,0,1)**.75)**.8;return np.maximum(np.maximum(abs(v)-W,abs(h)-.0042),np.maximum(-u,u-L))/K*.7
    def feather(s,c,d,n,L,w,bend=.25,th=.0060):
        """перо: круглый кончик, желобок у стержня, кончик гнётся к телу"""
        d=np.array(d,float);d/=np.linalg.norm(d);n=np.array(n,float);n-=d*(n@d);n/=np.linalg.norm(n);e=np.cross(n,d);q=[s.x-c[0],s.y-c[1],s.z-c[2]];u,v,h=[sum(q[k]*a[k] for k in range(3)) for a in(d,e,n)];t=np.clip(u/L,0,1);h=h+bend*L*.5*t*t
        W=w*np.minimum(1,.45+t*1.6)*np.sqrt(np.maximum(1-(np.clip((t-.62)/.38,0,1))**2,0));a=np.clip(abs(v)/w,0,1);T=th*(1-.35*a)+.0030*np.clip(1-abs(v)/.005,0,1)*(1-t)
        return np.maximum(np.maximum(abs(v)-W,abs(h-.004*(1-a*a))-T),np.maximum(-u,u-L))/K*.7
ARMS={}
def arm(name,lo,hi,tris,**kw):
    def put(f): ARMS[name]=(f,lo,hi,tris,kw);return f
    return put
def make(H,name,sd='.R',bone=None,up=0.,back=False):
    """up — насколько начало чертежа выше кулака"""
    from hero_defs import hand,grasp
    f,lo,hi,tris,kw=ARMS[name];m={};g=f(m);g0,z,x,b=grasp(H,sd);A=np.stack([x,z,np.array([0,1.,0])],1)*K
    return forge.cast(H,bone or b,lambda p:g(At(p)),m,(A,g0+z*up),At.P(lo),At.P(hi),tris,kw.get('cell',.014),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief')})
def bark(a,b): return Mat(lambda p:mix(rgb(b),rgb(a),sm(.30,.70,fbm(p[0]*9,p[1]*1.6,p[2]*9,3))[:,None]),shine=.2,rise=lambda p:.030*fbm(p[0]*11,p[1]*2.0,p[2]*11,3),edge=.5)
def feather_mat(a,b): return Mat(cloudy(a,b,5),shine=.35,edge=.5)
def pole(a,b): return Mat(grain(a,b,1,7.),shine=.35,rise=woody(1,7.),edge=.4)
def fire_mat(y0,y1,a=0xFFF4C0,b=0xFFB62C,c=0xF2500E):
    q=lambda p:np.clip((p[1]*K-y0)/(y1-y0),0,1);return bright(lambda p:mix(mix(rgb(a),rgb(b),sm(.0,.32,q(p))[:,None]),rgb(c),sm(.34,.95,q(p))[:,None]),.92)
def tongue(i,c,d,h,w,s0=1,zs=.72):
    """язык пламени из точки c вдоль d: средний и два поменьше"""
    d=np.array(d,float);d/=np.linalg.norm(d);e=np.cross(d,[0,0,1.] if abs(d[2])<.8 else [1.,0,0]);e/=np.linalg.norm(e);n=np.cross(e,d);q=[i.x-c[0],i.y-c[1],i.z-c[2]];X=sum(q[j]*e[j] for j in range(3));Y=sum(q[j]*d[j] for j in range(3));Z=sum(q[j]*n[j] for j in range(3));o=[]
    for a,b,l,g in((0,0,1.,1),(.72,.02,.56,-1),(-.66,.06,.44,1)): v=h*l;o.append(wisp(((X-a*w*.9)/K,(Y-b*h)/K,Z/K),[-.014/K,v*.20/K,v*.55/K,v/K],[0,g*s0*.08*v/K,-g*s0*.14*v/K,g*s0*.16*v/K],[w*l*.5/K,w*(.55+.40*l)/K,w*.50*l/K,.0],zs))
    return blend(blend(o[0],o[1],.04),o[2],.04)
def turned(i,Y,R):
    """точёная деталь: радиус по высоте"""
    r=np.hypot(i.x,i.z);y=np.clip(i.y,Y[0],Y[-1]);return np.maximum(r-np.interp(y,Y,R),np.maximum(Y[0]-i.y,i.y-Y[-1]))/K*.75
def disk_(i,c,n,r,h):
    """шайба в точке c осью n"""
    n=np.array(n,float);n/=np.linalg.norm(n);q=[i.x-c[0],i.y-c[1],i.z-c[2]];l=sum(q[j]*n[j] for j in range(3));p=np.sqrt(np.maximum(sum(v*v for v in q)-l*l,0));return p,l
def stud(i,c,n,r):
    """кабошон в оправе: (оправа, камень)"""
    p,l=disk_(i,c,n,r,r);return low(np.hypot(p-r,l)-r*.30,np.maximum(p-r,abs(l)-r*.30))/K*.85,(np.sqrt(p*p+((l-r*.12)/.75)**2)-r*.84)/K*.7
# ================================================================ Вереск
@arm('branch',(-.17,-.78,-.17),(.17,1.03,.17),5200,relief=('bark',))
def branch(m):
    m.update(bark=bark(0x9A6C48,0x4E3020),gold=GOLD,gem=gem(0x46F0A0),leaf=Mat(cloudy(0x8EDC6A,0x3E8A3E,5),shine=.25),vine=Mat(cloudy(0x6FBF5A,0x3A7A3A,6),shine=.2))
    S=[(0,-.76,0),(.010,-.50,.004),(-.012,-.20,-.006),(.010,.10,.004),(-.010,.38,0),(0,.62,0)];R=[.011,.018,.0205,.0215,.0225,.030]
    def s(i):
        sh=i.horn(S,R,20);kn=low(*[i.egg((a,y,b),(.017,.020,.016)) for a,y,b in((.014,-.36,.008),(-.016,.24,.010),(.012,.44,-.012))]);sh=blend(sh,kn,.05);f=i.fold(3);cl=f.horn([(.012,.56,0),(.074,.68,.010),(.104,.80,.0),(.066,.915,-.014),(.022,.990,.0)],[.022,.0205,.0165,.0115,.0016],12);sh=blend(sh,cl,.06)
        tw=f.horn([(.098,.76,0),(.128,.80,.016),(.126,.860,.030)],[.010,.007,.001],6);sh=blend(sh,tw,.02);g=low(i.crystal((0,.655,0),(0,.925,0),.050,6,.38,.2,.35),i.fold(3,1.05).crystal((.022,.665,0),(.060,.790,0),.020,5,.5,.3,.2))
        bd=low(i.collar(.545,.016,.0315),i.torus(.529,.0295,.0065),i.torus(.561,.0300,.0065));vi=i.helix(.0235,3.2,.0052,-.30,.50)
        lv=low(*[i.leaf((.024*np.cos(a),y,.024*np.sin(a)),(np.cos(a)*1.0,.55,np.sin(a)*1.0),(-np.cos(a)*.55,1,-np.sin(a)*.55),L,.036*L/.14,.35) for a,y,L in((.6,.455,.150),(2.7,.480,.140),(4.8,.430,.155),(1.7,.10,.085),(4.2,-.10,.080))])
        return [(sh,'bark'),(g,'gem'),(bd,'gold'),(vi,'vine'),(lv,'leaf')]
    return s
# ================================================================ Север
@arm('frostaff',(-.20,-.80,-.20),(.20,1.04,.20),4800)
def frostaff(m):
    m.update(pole=Mat(0xC2DCEE,metal=True,rise=hammered(.6),rough=.2),band=Mat(0x4AA8D8,metal=True,rise=hammered(.5),rough=.2),ice=ice(0x2A86C8,0x7CD8F8,0xF0FDFF),rime=Mat(cloudy(0xFFFFFF,0xD0ECFA,5),shine=.4))
    def s(i):
        r=np.hypot(i.x,i.z);sh=turned(i,[-.62,-.60,-.10,-.02,.10,.30,.60],[.018,.0195,.0190,.0215,.0215,.0190,.0215])-.0016/K*np.sin(np.arctan2(i.z,i.x)*4+i.y*60)*sm(.12,.16,abs(i.y-.02));f=i.fold(6);bd=low(*[low(i.collar(a,.013,.0285),i.torus(a-.013,.0270,.0055),i.torus(a+.013,.0270,.0055)) for a in(-.32,-.10,.14,.32)])
        cup=low(turned(i,[.520,.545,.585,.620,.640],[.022,.030,.052,.058,.050]),i.torus(.622,.0560,.0075));pet=f.crystal((.040,.600,0),(.085,.700,0),.0165,4,.7,0,.0);G4=i.fold(4,.4)
        g=low(i.crystal((0,.62,0),(0,1.000,0),.056,6,.44,.2,.35),G4.crystal((.034,.625,0),(.135,.800,0),.029,5,.5,.3,.25),i.fold(4,1.18).crystal((.030,.620,0),(.100,.700,0),.018,5,.5,.1,.2),i.crystal((0,-.60,0),(0,-.775,0),.0215,6,.8,.3,.0))
        ic=i.fold(8).thorn((.056,.618,0),(.060,.560,0),.0085);rm=i.torus(.632,.0500,.0085)-(.006*fbm(i.p[0]*9,i.p[1]*9,i.p[2]*9,2)-.003)/K*2
        return [(sh,'pole'),(low(bd,cup),'band'),(pet,'band'),(g,'ice'),(low(ic,rm),'rime')]
    return s
# ================================================================ Зола
@arm('brazier',(-.18,-.88,-.18),(.18,1.20,.18),6000,relief=('coal',))
def brazier(m):
    m.update(pole=pole(0x6A3E34,0x3A2020),iron=Mat(0x7A7280,metal=True,rise=hammered(1.2),rough=.35),gold=GOLD,wrap=wrap(0xA83A22,0x5A1A12,9.,1.),coal=bright(lambda p:mix(rgb(0xFFB030),rgb(0x8A2408),sm(.42,.62,fbm(p[0]*13,p[1]*13,p[2]*13,2))[:,None]),.9),fire=fire_mat(.74,1.14),gem=gem(0xFF6A1E))
    m['coal'].rise=lambda p:.05*fbm(p[0]*13,p[1]*13,p[2]*13,2)
    def s(i):
        r=np.hypot(i.x,i.z);sh=low(i.horn([(0,-.80,0),(.006,-.30,0),(-.006,.20,0),(0,.60,0)],[.0205,.0210,.0215,.0225],12));tip=low(turned(i,[-.87,-.84,-.79,-.76],[.002,.018,.029,.022]));wr=i.collar(.0,.105,.0235,.006);bd=low(*[low(i.collar(a,.010,.0285),i.torus(a,.0285,.006)) for a in(-.125,.125,.50)],i.collar(-.42,.008,.0265),i.collar(.32,.008,.0265))
        out=turned(i,[.560,.590,.640,.700,.738],[.028,.050,.086,.108,.114]);inn=np.maximum(r-np.interp(i.y,[.60,.65,.70,.74],[.030,.068,.092,.100]),.612-i.y)/K*.7;bw=np.maximum(out,-inn);f8=i.fold(8,.2);hole=np.hypot(np.hypot(f8.z,(i.y-.672)*.72),0)-.0145;hole=np.maximum(hole,.060-f8.x)/K*.8;bw=np.maximum(bw,-hole)
        rim=low(i.torus(.738,.1075,.0085),i.torus(.592,.0480,.0075));f=i.fold(4,.4);cl=f.horn([(.092,.645,0),(.130,.735,0),(.138,.840,0),(.112,.930,0),(.080,.975,0)],[.0135,.0150,.0125,.0085,.0012],10);ck=f.egg((.140,.800,0),(.013,.018,.018))
        co=i.egg((0,.705,0),(.094,.052,.094));fl=low(tongue(i,(0,.735,0),(0,1,0),.385,.050,1),i.fold(5,.3).__class__ and low(*[tongue(i,(np.cos(a)*.052,.735,np.sin(a)*.052),(np.cos(a)*.30,1,np.sin(a)*.30),h,.031,(-1)**k) for k,(a,h) in enumerate(((.3,.24),(1.55,.20),(2.8,.26),(4.05,.19),(5.3,.23)))]))
        return [(sh,'pole'),(low(tip,rim,bd,ck),'gold'),(wr,'wrap'),(low(bw,cl),'iron'),(co,'coal'),(fl,'fire')]
    return s
# ================================================================ Мара
@arm('reaper',(-.22,-.90,-.07),(.80,1.14,.07),5200)
def reaper(m):
    P=[(-.050,.800),(.080,.945),(.270,.985),(.460,.930),(.620,.800),(.735,.610)];W=[.034,.058,.066,.058,.038,.0]
    B=Shape(np.array([((a-.34)/.52,(b-.80)/.52) for a,b in sweep(P,W,70)]),N=560,R=1.1);edge=lambda p:B((p[0]*K-.34)/.52,(p[1]*K-.80)/.52)*.52
    C=np.array(P);t=np.linspace(0,1,60);sp=np.stack([CubicSpline(np.linspace(0,1,6),C[:,k])(t) for k in(0,1)],1)
    def side(p):      # с какой стороны от хребта лежит точка: изнутри дуги кромка
        x,y=p[0]*K,p[1]*K;d=np.min(np.stack([(x-a)**2+(y-b)**2 for a,b in sp]),0);j=np.argmin(np.stack([(x-a)**2+(y-b)**2 for a,b in sp]),0);T=np.gradient(sp,axis=0)[j];return np.sign(T[:,0]*(y-sp[j,1])-T[:,1]*(x-sp[j,0]))*np.sqrt(d)
    m.update(steel=Mat(lambda p:mix(mix(rgb(0x5A4A8C),rgb(0xC9C0EC),sm(.030,-.004,side(p))[:,None]),rgb(0x66FFDC),(sm(.034,.010,-edge(p))*(side(p)<0))[:,None]),metal=True,rise=hammered(.8),rough=.2,glow=lambda p:rgb(0x3CFFD0)*(sm(.030,.006,-edge(p))*(side(p)<0)*.8)[:,None]),
        pole=pole(0x5A4872,0x2E2440),silver=SILVER,gem=gem(0x3CE8C8),wrap=wrap(0x7A5AB0,0x34245A,9.),spine=Mat(0x6A5A9A,metal=True,rise=hammered(.8),rough=.25))
    def s(i):
        x,y,z=i.x,i.y,i.z;d=edge(i.p)/K;sd=side(i.p);th=.0135*(1-.55*np.clip(x/.74,0,1));bl=np.maximum(d,(abs(z)-np.minimum(th,.0012-np.minimum(edge(i.p),0)*.42))/K*.9)
        rb=np.maximum(np.hypot(np.maximum(abs(sd-.030*(1-np.clip(x/.70,0,1)))-.004,0),z)-.0125*(1-.7*np.clip(x/.72,0,1)),np.maximum(-.03-x,x-.66))/K*.75
        sh=i.horn([(0,-.76,0),(.012,-.30,0),(-.010,.15,0),(.008,.52,0),(0,.86,0)],[.0205,.0205,.0205,.0205,.0230],16);wr=low(i.collar(.0,.100,.0245,.006));bd=low(*[low(i.collar(a,.010,.0290),i.torus(a,.0290,.0060)) for a in(-.125,.125,.60)],i.collar(-.40,.007,.0265),i.collar(.36,.007,.0265));sk=low(i.crystal((0,-.745,0),(0,-.880,0),.0240,4,.9,.0,.0),i.collar(-.745,.012,.029))
        sc=blend(i.egg((0,.835,0),(.042,.058,.036)),i.rod((-.030,.845,0),(.060,.880,0),.026,.018),.06);bs=low(i.horn([(-.020,.815,0),(-.085,.865,0),(-.150,.870,0),(-.200,.830,0)],[.022,.020,.012,.001],9),i.horn([(0,.880,0),(-.006,.985,0),(.028,1.110,0)],[.020,.013,.001],7));p1,g1=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(.002,.838,.034),(0,0,1),.0230)
        return [(bl,'steel'),(rb,'spine'),(sh,'pole'),(wr,'wrap'),(low(bd,sk,sc,bs,p1),'silver'),(g1,'gem')]
    return s
# ================================================================ Яра
@arm('leafspear',(-.17,-.98,-.09),(.17,1.44,.09),4600)
def leafspear(m):
    B=Shape([((a)/.25,(b-1.17)/.25) for a,b in smooth([(0,.955),(.030,.985),(.052,1.060),(.066,1.140),(.056,1.230),(.030,1.340),(0,1.432),(-.030,1.340),(-.056,1.230),(-.066,1.140),(-.052,1.060),(-.030,.985)],5)],N=420,R=1.15);e=lambda p:B(p[0],(p[1]*K-1.17)/.25)*.25
    m.update(steel=Mat(lambda p:mix(rgb(0x22B8A8),rgb(0xEFFFFA),sm(.030,.010,-e(p))[:,None]),metal=True,rise=hammered(.6),rough=.18,glow=lambda p:rgb(0x20E8D0)*(.22*sm(.024,.034,-e(p)))[:,None]),pole=pole(0xA0603A,0x5E3020),gold=GOLD,wrap=wrap(0x1E8A82,0x0C4A48,9.),gem=gem(0x24DCC0),cord=Mat(0xF0E2C0,shine=.2))
    def s(i):
        d=e(i.p);bl=np.maximum(d/K,(abs(i.z)-np.minimum(.0150,.0010-np.minimum(d,0)*.36))/K*.9);rb=np.maximum(np.hypot(i.x*.8,i.z)-.0150*np.interp(i.y,[.95,1.30],[1.,.25]),np.maximum(.93-i.y,i.y-1.31))/K*.8
        sh=i.horn([(0,-.86,0),(0,0,0),(0,.93,0)],[.0185,.0195,.0190],6);wr=low(i.collar(.0,.095,.0225,.006),i.collar(.70,.050,.0225,.006),i.collar(-.45,.040,.0220,.006));bd=low(*[i.torus(a,.0225,.0062) for a in(-.112,.112,.632,.768,-.505,-.395)]);pm=low(turned(i,[-.965,-.92,-.885,-.855],[.002,.022,.0295,.021]))
        co=low(turned(i,[.855,.880,.930,.965,.990],[.021,.032,.0300,.040,.018]),i.torus(.880,.0310,.0065));lg=i.horn([(.020,.945,0),(.072,.965,0),(.112,1.020,0),(.110,1.085,0)],[.0165,.0150,.0100,.0010],10,True);l2=i.horn([(.020,.930,0),(.062,.905,0),(.082,.865,0)],[.012,.009,.001],7,True);p1,g1=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(0,.985,.0165),(0,0,1),.0165)
        return [(bl,'steel'),(rb,'gold'),(sh,'pole'),(wr,'wrap'),(low(bd,pm,co,lg,l2,p1),'gold'),(g1,'gem')]
    return s
# ================================================================ Вихрь
@arm('chakram',(-.37,-.37,-.04),(.37,.37,.04),5200,cell=.0125)
def chakram(m):
    R0=.23;n=6;T=Shape([((a-.27)/.12,b/.12) for a,b in smooth([(.215,-.085),(.215,.040),(.250,.050),(.290,.070),(.345,.100),(.322,.040),(.288,-.018),(.252,-.062)],4)],N=300,R=1.3)
    def tooth(i): a=np.arctan2(i.y,i.x);t=2*np.pi/n;b=(a-np.pi/2+t/2)%t-t/2;r=np.hypot(i.x,i.y);return T((r*np.cos(b)-.27)/.12,r*np.sin(b)/.12)*.12
    rr=lambda p:np.hypot(p[0],p[1])*K
    m.update(steel=Mat(lambda p:mix(rgb(0x7FB4E8),rgb(0xF6FBFF),sm(.200,.232,rr(p))[:,None]),metal=True,rise=hammered(.5),rough=.18),gold=GOLD,gem=gem(0x46B0FF),wrap=wrap(0x4A62C4,0x26347A,9.,0.,.03,0))
    def s(i):
        r=np.hypot(i.x,i.y);d=np.maximum(r-R0*1.02,R0*.84-r);an=np.maximum(d,abs(i.z)-np.minimum(.0130,.001+np.maximum(R0*1.02-r,0)*.40))/K*.85;td=tooth(i);tt=np.maximum(td,abs(i.z)-np.minimum(.0085,.0008-np.minimum(td,0)*.42))/K*.85
        gd=np.maximum(abs(r-R0*.80)-.0150,abs(i.z)-.0115);gd=(np.hypot((r-R0*.80)/1.45,i.z)-.0125)/K;be=low(np.hypot(r-R0*.875,abs(i.z)-.0135)-.0038,np.hypot(r-R0*.725,i.z)-.0060)/K*.9
        q=At((i.p[0],i.p[1],abs(i.p[2])));P1=[];G1=[]
        for t in(np.pi/2,np.pi/2+2.094,np.pi/2-2.094): a,b=stud(q,(np.cos(t)*R0*.80,np.sin(t)*R0*.80,.0135),(0,0,1),.0150);P1.append(a);G1.append(b)
        a=np.arctan2(i.x,-i.y);wr=np.maximum((np.sqrt(((r-R0*.79)/1.15)**2+i.z**2)-.0185-.0022*np.abs(np.sin(a*24)))/K*.8,(abs(a)-.40)*R0*.8/K)
        return [(low(an,tt),'steel'),(low(gd,be,*P1),'gold'),(low(*G1),'gem'),(wr,'wrap')]
    return s
# ================================================================ Булат
@arm('embersword',(-.30,-.40,-.07),(.30,1.36,.07),5600)
def embersword(m):
    B=Shape([(a/.62,(b-.70)/.62) for a,b in [(0,1.335),(.048,1.225),(.060,1.130),(.052,1.020),(.058,.900),(.050,.780),(.060,.640),(.052,.500),(.064,.350),(.060,.200),(.050,.115),(-.050,.115),(-.060,.200),(-.064,.350),(-.052,.500),(-.060,.640),(-.050,.780),(-.058,.900),(-.052,1.020),(-.060,1.130),(-.048,1.225)]],N=640,R=1.08);e=lambda p:B(p[0]*K/.62,(p[1]*K-.70)/.62)*.62
    vein=lambda p:np.exp(-((p[0]*K+.007*np.sin(p[1]*K*31)+.004*np.sin(p[1]*K*77))/.0062)**2)*(p[1]*K>.17)*(p[1]*K<1.20)
    m.update(steel=Mat(lambda p:mix(mix(rgb(0x3A3440),rgb(0xFF9A2A),sm(.0135,.003,-e(p))[:,None]),rgb(0xFFC040),vein(p)[:,None]),metal=True,rise=hammered(1.4),rough=.25,glow=lambda p:rgb(0xFF7A14)*(np.maximum(sm(.0105,.002,-e(p))*.85,vein(p)))[:,None]),gold=GOLD,wrap=wrap(0x6A2420,0x2A0E10,9.),horn=hornmat(0x5A2A20,0xC8883A,0xFFE6B0,lambda p:abs(p[0])+p[1]*.3,.25,1.0),gem=gem(0xFF8A1E))
    def s(i):
        d=e(i.p);bl=np.maximum(d/K,(abs(i.z)-np.minimum(.0165,.0010-np.minimum(d,0)*.40)+.0045*np.exp(-(i.x/.0100)**2)*(i.y>.16)*(i.y<1.21))/K*.9);gr=i.collar(-.085,.185,.0200,.006);bd=low(*[i.torus(a,.0215,.0070) for a in(-.270,-.180,-.060,.060,.090)])
        gd=blend(i.rod((0,.105,0),(.105,.118,0),.0310,.0230,True),i.horn([(.095,.116,0),(.170,.150,0),(.222,.215,0),(.238,.300,0)],[.0240,.0210,.0130,.0012],12,True),.05);h2=i.horn([(.060,.130,0),(.098,.175,0),(.108,.245,0)],[.018,.013,.001],8,True);h3=i.horn([(.085,.100,0),(.140,.070,0),(.165,.020,0)],[.016,.012,.001],8,True);p1,g1=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(0,.112,.0280),(0,0,1),.0230)
        pm=low(turned(i,[-.300,-.285,-.272],[.026,.028,.022]),i.fold(4,.78).horn([(.018,-.285,0),(.036,-.318,0),(.022,-.358,0)],[.010,.010,.002],7));g2=i.crystal((0,-.288,0),(0,-.372,0),.0270,6,.6,.2,.0)
        return [(bl,'steel'),(gr,'wrap'),(low(bd,gd,p1,pm),'gold'),(low(h2,h3),'horn'),(low(g1,g2),'gem')]
    return s
# ================================================================ Гром
def slab(x,y,z,a,b,c,r,f=0.):
    """брусок с фаской f и скруглением r"""
    q=[abs(x)-a,abs(y)-b,abs(z)-c];d=np.maximum(np.maximum(q[0],q[1]),q[2])
    if f: d=np.maximum(d,np.maximum(np.maximum(q[0]+q[1],q[1]+q[2]),q[0]+q[2])*.7071+f*.7071)
    return d
@arm('stormmaul',(-.33,-.50,-.19),(.33,1.03,.19),6400)
def stormmaul(m):
    m.update(steel=Mat(0xA9B6CC,metal=True,rise=hammered(1.8),rough=.25),dark=Mat(0x5E6880,metal=True,rise=hammered(1.2),rough=.3),gold=GOLD,pole=pole(0x8A5C38,0x4A2E1C),wrap=wrap(0x6A4A3A,0x2E1E18,8.),ice=bright(0x8FE6FF,.9),gem=gem(0x46B0FF))
    def s(i):
        x,y,z=i.x,i.y-.78,i.z;X=abs(x);hd=slab(X-.205,y,z,.060,.128,.128,0,.040)/K*.95;hd=np.maximum(hd,-(np.maximum(abs(X-.205)-.0065,-(np.maximum(abs(y),abs(z))-.119)))/K);f0=slab(X-.268,y,z,.010,.092,.092,0,.026)/K*.95;nk=slab(X-.125,y,z,.060,.098,.098,0,.030)/K*.95
        cb=slab(x,y,z,.066,.112,.112,0,.034)/K*.95;rm=np.maximum(slab(x,y,z,.074,.121,.121,0,.036),-(abs(x)-.050))/K*.95;ch=np.minimum.reduce([abs(abs(y)-(.028+.045*k)-X*.62)-.0042 for k in(-1,0,1)]);face_=slab(x,y,z,.049,.1165,.1165,0,.036);vv=np.maximum(face_,np.where(np.maximum(abs(z),0)>.10,ch,9))/K*.8
        sl=low(*[np.maximum(np.maximum(abs(X-.128)-.030,abs(y-k)-.0050),abs(z)-.1015) for k in(-.040,.0,.040)])/K*.9;hs=np.maximum(np.maximum(abs(X-.128)-.034,np.min(np.stack([abs(y-k)-.0095 for k in(-.040,.0,.040)]),0)),-(abs(z)-.092))/K;nk=np.maximum(nk,-hs)
        rv=low(*[i.egg((a,.78+b,.128),(.0115,.0115,.0090),False) if False else (np.sqrt((X-.205)**2+(abs(y)-.090)**2+((abs(z)-.127)/.8)**2)-.0125)/K*.85 for a,b in((0,0),)])
        sh=i.horn([(0,-.42,0),(0,0,0),(0,.70,0)],[.0235,.0240,.0250],6);wr=i.collar(.02,.130,.0275,.006);bd=low(*[low(i.collar(a,.010,.0325),i.torus(a,.0325,.0060)) for a in(-.120,.160,.42)]);co=low(turned(i,[.590,.625,.660,.690],[.028,.040,.040,.060]),i.torus(.600,.0320,.0070));pm=low(turned(i,[-.495,-.480,-.445,-.420],[.012,.030,.036,.026]))
        tp=low(turned(i,[.885,.905,.935],[.062,.050,.030]),i.crystal((0,.925,0),(0,1.015,0),.0290,4,.9,.785,.0));p1,g1=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(0,.78,.119),(0,0,1),.0330)
        return [(low(hd,f0),'steel'),(nk,'dark'),(cb,'dark'),(low(rm,vv,rv,bd,co,pm,tp,p1),'gold'),(sl,'ice'),(sh,'pole'),(wr,'wrap'),(g1,'gem')]
    return s
# ================================================================ Стрелковое: ствол и ложе идут вдоль x, y вверх к большому пальцу, z вбок
def stock(i,X,Y,HH,HW,pw=3.2):
    """ложе: середина, полувысота и полуширина заданы по длине, края скруглены"""
    x=np.clip(i.x,X[0],X[-1]);t=np.linspace(X[0],X[-1],200);f=lambda v:np.interp(x,t,PchipInterpolator(X,v)(t));h,w=f(HH),f(HW);a=abs(i.y-f(Y))/h;b=abs(i.z)/w;e=np.maximum(X[0]-i.x,i.x-X[-1]);r=(a**pw+b**pw)**(1/pw);return np.maximum((r-1)*np.minimum(h,w),e)/K*.8
def along(i,y0,X,R):
    """точёное вдоль x: радиус по длине, ось на высоте y0"""
    r=np.hypot(i.y-y0,i.z);x=np.clip(i.x,X[0],X[-1]);return np.maximum(r-np.interp(x,X,R),np.maximum(X[0]-i.x,i.x-X[-1]))/K*.75
def hoop(i,x,y,R,t): return (np.hypot(np.hypot(i.y-y,i.z)-R,i.x-x)-t)/K*.95
def flat_(i,k): return At((i.p[0],i.p[1],i.p[2]*k))
BOW=[(-.13,-.625),(-.075,-.590),(.020,-.470),(.085,-.285),(.052,-.120),(.010,0),(.052,.120),(.085,.285),(.020,.470),(-.075,.590),(-.130,.625)]
@arm('longbow',(-.20,-.72,-.08),(.20,.72,.08),5200)
def longbow(m):
    m.update(wood=pole(0xA86A3C,0x5E3820),gold=GOLD,wrap=wrap(0x3E7A46,0x1E4428,10.,1.),leaf=Mat(cloudy(0x9ADA66,0x4E9A40,5),shine=.35,edge=.6),gem=gem(0x8CF25A),fox=Mat(cloudy(0xF08A34,0xC85A1C,4),shine=.3))
    from kiln import _spline
    u=np.linspace(0,1,len(BOW));P=np.array(BOW);t=np.linspace(0,1,300);cx=_spline(u,P[:,0],t);cy=_spline(u,P[:,1],t)
    def s(i):
        y=np.clip(i.y,-.625,.625);a_=abs(i.y);x=np.interp(y,cy,cx);sl=np.gradient(cx,cy);k=1/np.sqrt(1+np.interp(y,cy,sl)**2);a=abs(y);w=np.interp(a,[0,.09,.14,.30,.48,.60,.625],[.0190,.0190,.0250,.0225,.0165,.0110,.0080]);tw=.0016*np.sin(np.arctan2(i.z,(i.x-x))*3+i.y*52)*(a>.12)
        lm=np.maximum((np.sqrt(((i.x-x)*np.maximum(k,.62))**2+(i.z*.92)**2)-w-tw)/K*.8,(a_-.616)/K);q=At((i.p[0],abs(i.p[1]),i.p[2]))
        gr=np.maximum((np.hypot(i.x-x,i.z)-.0235-.0012*np.sin(i.y*330))/K,(abs(i.y)-.082)/K);b=lambda c,h,r:np.maximum((np.hypot((i.x-x)*k,i.z)-np.interp(a,[c-h,c-h*.4,c+h*.4,c+h],[r-.004,r,r,r-.004]))/K*.8,(abs(a-c)-h)/K)
        cu=q.horn([(-.118,.610,0),(-.150,.650,0),(-.140,.690,0),(-.108,.692,0),(-.100,.665,0)],[.0125,.0115,.0095,.0065,.0035],14);tip=b(.592,.022,.0150);kn=low(q.egg((.090,.230,.004),(.026,.034,.024)),q.egg((.046,.420,-.003),(.0200,.030,.0190)))
        sp=q.horn([(.098,.250,0),(.130,.275,.004),(.146,.315,.006)],[.0100,.0065,.0015],7);lv=low(*[q.leaf(c,d,n,L,.030,.35) for c,d,n,L in(((.138,.300,.004),(.55,1,.25),(-.6,.3,1),.105),((.118,.262,.0),(1,.35,-.5),(0,.5,1),.090),((.062,.395,.010),(.75,.9,.5),(-.4,.2,1),.085),((.060,.160,-.010),(.9,.5,-.6),(.1,.4,-1),.075))])
        z=At((i.p[0],i.p[1],abs(i.p[2])));p1,g1=stud(z,(.034,0,.0),(1,0,0),.0170)
        return [(blend(lm,low(kn,sp),.03),'wood'),(gr,'wrap'),(low(b(.104,.017,.0290),b(.455,.011,.0235),cu,tip,p1),'gold'),(lv,'leaf'),(g1,'gem')]
    return s
@arm('longbow2',(-.12,-.66,-.10),(.27,.66,.10),2700)
def longbow2(m):
    m.update(gold=GOLD,gem=gem(0x9CFF6A),leaf=Mat(cloudy(0xCDEB78,0x8CC850,5),shine=.35,edge=.7),l1=Mat(cloudy(0x6FBF50,0x3A8A3C,5),shine=.35,edge=.6))
    def s(i):
        q=At((i.p[0],abs(i.p[1]),i.p[2]));h=low(q.horn([(.050,.120,0),(.125,.150,0),(.185,.225,0),(.215,.330,0),(.190,.430,0)],[.0165,.0190,.0170,.0120,.0012],15),q.horn([(.176,.210,0),(.235,.235,0),(.255,.290,0)],[.0130,.0095,.0012],7),q.horn([(.060,.355,0),(.110,.420,0),(.125,.510,0),(.095,.600,0)],[.0140,.0145,.0105,.0012],11))
        g=low(q.egg((.150,.182,0),(.0250,.0250,.0270)),q.crystal((.066,.325,0),(.128,.352,0),.0190,6,.5,.2,.2));lv=low(*[q.leaf((.080,.140,0),d,n,L,.036,.4) for d,n,L in(((1,.05,.5),(-.3,.4,1),.140),((1,.05,-.5),(-.3,.4,-1),.140))]);l1=low(*[q.leaf((.070,.345,0),d,n,L,.030,.4) for d,n,L in(((.75,1,.6),(-.5,.2,1),.125),((.75,1,-.6),(-.5,.2,-1),.125))])
        return [(h,'gold'),(g,'gem'),(lv,'leaf'),(l1,'l1')]
    return s
@arm('crossbow',(-.42,-.10,-.45),(.70,.20,.45),6000)
def crossbow(m):
    m.update(wood=pole(0x8A5A3C,0x452A1E),iron=Mat(0x8A92A6,metal=True,rise=hammered(1.6),rough=.3),red=wrap(0xB83A32,0x661616,11.,.6,.03,0),gold=GOLD,bone=hornmat(0xB08C58,0xF0E0B8,0xFFFBEE,lambda p:abs(p[2])*.8+p[0]*.3,.2,1.6),gem=gem(0xFF4A3A),steel=STEEL)
    m['wood']=Mat(grain(0x8A5A3C,0x452A1E,0,7.),shine=.35,rise=woody(0,7.),edge=.4)
    def s(i):
        z=abs(i.z);q=At((i.p[0],i.p[1],abs(i.p[2])));st=stock(i,[-.350,-.325,-.24,-.14,-.03,.16,.34,.47,.530],[.026,.026,.038,.060,.072,.076,.078,.080,.082],[.064,.068,.060,.037,.032,.032,.030,.028,.022],[.026,.033,.034,.029,.031,.036,.033,.030,.022]);gv=np.maximum(abs(i.z)/K-.0075/K,(.104-i.y)/K);st=np.maximum(st,-np.maximum(gv,(-.18-i.x)/K))
        gp=blend(st,i.horn([(-.010,.055,0),(-.022,.010,0),(-.014,-.040,0),(-.004,-.075,0)],[.0200,.0195,.0175,.0190],9),.05);bt=stock(i,[-.366,-.352,-.336,-.325],[.025,.025,.026,.026],[.060,.072,.073,.069],[.026,.036,.037,.034]);rl=np.maximum(np.maximum(abs(i.x-.150)-.330,abs(z-.0165)-.0055),abs(i.y-.110)-.0055)/K*.9
        X=.503-.095*np.minimum(z/.402,1)**2;k=1/np.sqrt(1+(2*.095*z/.402**2)**2);w=np.interp(z,[0,.10,.25,.36,.402],[.0165,.0155,.0120,.0095,.0080]);hh=np.interp(z,[0,.10,.30,.402],[.0290,.0265,.0170,.0120]);ar=np.maximum((np.sqrt(((i.x-X)*k/w)**2+((i.y-.090)/hh)**2)-1)*np.minimum(w,hh),z-.402)/K*.75
        tk=q.horn([(.402,.090,.385),(.412,.092,.425),(.450,.094,.448),(.492,.096,.440)],[.0150,.0150,.0105,.0012],9);wr=np.maximum((np.sqrt(((i.x-X)*k/(w+.005))**2+((i.y-.090)/(hh+.005))**2)-1)*.018,abs(z-.115)-.035)/K*.75;cp=np.maximum((np.sqrt(((i.x-X)*k/(w+.0065))**2+((i.y-.090)/(hh+.0065))**2)-1)*.016,abs(z-.362)-.011)/K*.75
        lash=low(*[(np.maximum(abs((i.x-.487)*c+(i.y-.090)*.9)-.0085,0)+np.maximum(np.maximum(abs(i.y-.088)-.044,abs(i.z)-.047),0)+np.maximum(-(np.maximum(abs(i.y-.088)-.036,abs(i.z)-.039)),0)*.5-.002)/K*.6 for c in(1,-1)]);sr=np.maximum((np.hypot(np.hypot((i.x-.575),(i.z))-.052,i.y-.085)-.0085)/K,0*i.x-9)
        tr=(np.hypot(np.hypot((i.x-.020)*1.0,(i.y-.020)*1.0)-.036,i.z)-.0048)/K;tr=np.maximum(tr,(i.y-.045)/K);tg=i.horn([(.036,.045,0),(.030,.020,0),(.012,.000,0)],[.0065,.0055,.0040],5);nt=low(i.rod((.098,.108,-.026),(.098,.108,.026),.0165),0*i.x+9);bd=low(stock(i,[.300,.306,.324,.330],[.078]*4,[.033,.037,.037,.033],[.036,.040,.040,.036]),stock(i,[-.105,-.099,-.081,-.075],[.067,.067,.068,.068],[.034,.039,.039,.034],[.030,.034,.034,.030]))
        tu=q.horn([(.500,.050,.030),(.560,.020,.046),(.622,.022,.046),(.662,.056,.032)],[.0185,.0175,.0115,.0012],10);p1,g1=stud(q,(-.250,.040,.031),(0,.0,1),.0190);cc=q.rod((.495,.052,.028),(.520,.040,.036),.0215,.0210)
        return [(gp,'wood'),(low(bt,rl,sr,tr,tg,nt),'iron'),(ar,'iron'),(low(wr,lash),'red'),(low(cp,bd,p1,cc),'gold'),(low(tk,tu),'bone'),(g1,'gem')]
    return s
@arm('crossbow2',(-.40,-.06,-.68),(.98,.26,.68),3200)
def crossbow2(m):
    m.update(bone=hornmat(0xB08C58,0xF0E0B8,0xFFFBEE,lambda p:np.hypot(p[2],p[0]-1.6),.75,2.3),gold=GOLD,gem=gem(0xFF4A3A),steel=Mat(lambda p:mix(rgb(0x98A4B8),rgb(0xFFFFFF),sm(.018,.030,abs(p[1]*K-.036))[:,None]),metal=True,rise=hammered(.7),rough=.18))
    def s(i):
        q=At((i.p[0],i.p[1],abs(i.p[2])));T=low(q.horn([(.478,.095,.200),(.560,.100,.265),(.660,.105,.295),(.770,.108,.270)],[.0240,.0260,.0190,.0013],13),q.horn([(.445,.095,.285),(.470,.100,.390),(.555,.105,.465),(.660,.108,.470)],[.0220,.0245,.0180,.0013],13),q.horn([(.410,.095,.350),(.340,.100,.440),(.255,.103,.500),(.165,.104,.500)],[.0200,.0220,.0165,.0013],13))
        C=low(q.rod((.478,.095,.200),(.505,.097,.222),.0300,.0310),q.rod((.446,.095,.290),(.451,.097,.315),.0280,.0290),q.rod((.408,.095,.353),(.388,.097,.379),.0255,.0265));f=flat_(i,3.2);x=np.clip(i.x,.52,.92);w=np.interp(x,[.52,.60,.78,.92],[.022,.034,.026,.0]);bl=np.maximum(abs(i.y-.036-.02*(x-.52))-w,np.maximum(abs(i.z)-np.maximum(.0085-.0085*abs(i.y-.036-.02*(x-.52))/np.maximum(w,.002),.0008),np.maximum(.52-i.x,i.x-.92)))/K*.8
        cl=low(stock(i,[.505,.512,.545,.552],[.038]*4,[.024,.030,.030,.024],[.015,.021,.021,.015]));p1,g1=stud(q,(.390,.116,0),(0,1,0),.0290);p2,g2=stud(q,(.458,.118,.155),(0,1,0),.0170)
        return [(T,'bone'),(low(C,cl,p1,p2),'gold'),(low(g1,g2),'gem'),(bl,'steel')]
    return s
@arm('musket',(-.36,-.09,-.08),(.92,.20,.08),6000)
def musket(m):
    m.update(wood=Mat(grain(0x9A5E36,0x4E2C18,0,7.),shine=.55,rise=woody(0,7.),edge=.4),steel=Mat(0x98A4BC,metal=True,rise=hammered(1.),rough=.22),gold=GOLD,black=Mat(cloudy(0x3A4468,0x1A2036,5),shine=.5),eye=bright(0xFFB43A,1.),hot=bright(lambda p:mix(rgb(0xFF7A1E),rgb(0xFFE08A),noise(p[0]*9,p[1]*9,p[2]*9)[:,None]),.9),bore=VOID)
    def s(i):
        q=At((i.p[0],i.p[1],abs(i.p[2])));bt=stock(i,[-.305,-.285,-.225,-.160,-.095,-.030,.100,.280,.480,.565],[-.044,-.044,-.030,-.004,.026,.040,.050,.052,.056,.060],[.066,.074,.066,.050,.032,.028,.030,.026,.021,.013],[.021,.026,.027,.023,.0205,.0215,.0235,.0220,.0190,.0130]);pl=stock(i,[-.325,-.312,-.294,-.284],[-.046]*4,[.066,.078,.079,.074],[.020,.029,.030,.027])
        ba=along(i,.082,[-.060,-.040,.06,.38,.70,.735],[.0140,.0225,.0215,.0185,.0170,.0170]);oc=np.maximum(np.maximum(abs(i.y-.082),abs(i.z)),(abs(i.y-.082)+abs(i.z))*.7071)-.0208;oc=np.maximum(oc,np.maximum(-.040-i.x,i.x-.200))/K*.9;bl=along(i,.082,[.700,.722,.745,.800,.848,.872],[.0180,.0235,.0190,.0215,.0320,.0415]);bo=along(i,.082,[.700,.800,.874],[.0100,.0120,.0330]);mr=low(hoop(i,.870,.082,.0385,.0062),hoop(i,.722,.082,.0215,.0055),hoop(i,-.040,.082,.0200,.0060))
        bd=low(*[low(stock(i,[a-.014,a-.008,a+.008,a+.014],[.068]*4,[.034,.038,.038,.034],[.0225,.0265,.0265,.0225],2.6)) for a in(.175,.345,.515)]);rr=i.rod((.110,.030,0),(.640,.044,0),.0058);rt=i.rod((.636,.044,0),(.655,.0445,0),.0085)
        lk=low(np.maximum(np.maximum((np.hypot((i.x-.010)/2.6,i.y-.050)-.0270),0*i.x-1),abs(abs(i.z)-.0225)-.0050)/K*.8,np.maximum(np.maximum(abs(i.x-.070)-.022,abs(i.y-.052)-.014),abs(abs(i.z)-.0225)-.0050)/K*.8);cv=(np.hypot(np.hypot((i.x-.010),(i.y-.050))-.0150,abs(i.z)-.0275)-.0026)/K
        n=At((i.p[0],i.p[1],i.p[2]+.032/K));hd=blend(n.horn([(-.028,.056,0),(-.046,.090,0),(-.036,.120,0),(-.014,.134,0)],[.0100,.0125,.0165,.0180],9),n.egg((-.010,.136,0),(.0230,.0190,.0170)),.03);bk=n.horn([(.006,.138,0),(.030,.130,0),(.046,.110,0)],[.0115,.0080,.0012],7);cr=low(*[n.horn([(-.026,.140+.004*k,0),(-.046-.004*k,.152+.006*k,0),(-.062-.006*k,.150+.012*k,0)],[.0085,.0060,.0010],5) for k in range(2)]);ey=At((n.p[0],n.p[1],abs(n.p[2]))).egg((-.006,.140,.0145),(.0062,.0062,.0050))
        pan=low(i.egg((.054,.070,-.036),(.0230,.0095,.0150)));co=i.egg((.054,.079,-.036),(.0165,.0100,.0110));tr=np.maximum((np.hypot(np.hypot((i.x-.008)/1.35,i.y-.018)-.036,i.z)-.0055)/K*.8,(i.y-.030)/K);tg=i.horn([(.012,.026,0),(.010,.004,0),(-.004,-.010,0)],[.0062,.0052,.0035],5);sg=i.rod((.845,.112,0),(.852,.126,0),.0060,.0050);p1,g1=stud(q,(-.225,-.030,.0245),(0,0,1),.0200)
        return [(bt,'wood'),(low(ba,oc,rr),'steel'),(low(cut(bl,bo),mr,bd,pl,lk,cv,rt,tr,tg,sg,pan,p1),'gold'),(low(hd,cr),'black'),(bk,'steel'),(low(ey,g1),'eye'),(co,'hot'),(np.maximum(bo,(i.x-.85)/K)+.004,'bore')]
    return s
@arm('musket2',(-.36,-.12,-.14),(1.24,.30,.14),2900)
def musket2(m):
    m.update(steel=Mat(lambda p:mix(rgb(0x98A8C8),rgb(0xFFFFFF),sm(.014,.026,abs(p[1]*K-.020))[:,None]),metal=True,rise=hammered(.7),rough=.18),gold=GOLD,amber=bright(lambda p:mix(rgb(0xFFF0B8),rgb(0xFFA828),sm(.35,.65,noise(p[0]*7,p[1]*7,p[2]*7))[:,None]),.85),f1=feather_mat(0x4A66B0,0x1C2850),f2=feather_mat(0xF0C050,0xB87A20),fire=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.92,.99,p[0]*K)[:,None]),rgb(0xF2500E),sm(.98,1.10,p[0]*K)[:,None]),.92))
    def s(i):
        x=np.clip(i.x,.78,1.19);c=.020-.03*(x-.78)*0;w=np.interp(x,[.78,.84,1.02,1.19],[.016,.0265,.0230,0]);bl=np.maximum(abs(i.y-c)-w,np.maximum(abs(i.z)-np.maximum(.0080-.0080*abs(i.y-c)/np.maximum(w,.002),.0008),np.maximum(.78-i.x,i.x-1.19)))/K*.8
        so=low(along(i,.020,[.745,.752,.790,.797],[.0140,.0190,.0190,.0140]),i.horn([(.768,.030,0),(.770,.052,0),(.768,.066,0)],[.0110,.0095,.0110],5),hoop(i,.768,.082,.0235,.0075));am=low(*[low(hoop(i,a,.082,.0265,.0080),hoop(i,a+.024,.082,.0250,.0050)) for a in(.245,.420,.585)])
        F1=low(*[At((i.p[0],i.p[1],w*i.p[2])).feather((.105-.030*k,.020-.006*k,.020),(-1,-.30+.24*k,.50-.05*k),(0,.6,1),.215-.012*k,.0270,.35) for w in(1,-1) for k in range(2)]);F2=low(*[At((i.p[0],i.p[1],w*i.p[2])).feather((.112,.028,.022),(-1,.42,.45),(0,.6,1),.160,.0230,.35) for w in(1,-1)]);cl=stock(i,[.088,.096,.118,.126],[.040]*4,[.030,.036,.036,.030],[.0245,.0290,.0290,.0245])
        T=At(((i.p[0]),(i.p[1]),i.p[2]));fl=low(*[tongue(T,(.880,.082+.004*b,.014*b),(1,.18*a,.20*b),L,.030,b or 1,.8) for a,b,L in((0,0,.230),(1.6,1,.150),(-1.2,-1,.140))]);z=At((i.p[0],i.p[1],abs(i.p[2])));p1,g1=stud(z,(-.225,-.030,.0265),(0,0,1),.0290);wg=low(*[z.horn([(-.225+.018*k,-.030+.026*k,.028),(-.205+.040*k,.004+.040*k,.034),(-.165+.060*k,.030+.046*k,.034)],[.0095,.0080,.0010],6) for k in range(0)] or [0*i.x+9])
        return [(bl,'steel'),(low(so,cl,p1),'gold'),(low(am,g1),'amber'),(F1,'f1'),(F2,'f2'),(fl,'fire')]
    return s
def shooter(H,name):
    """лук и арбалет: плечи гнутся за костями LimbU и LimbD, тетива остаётся ниткой, её середину держит Nock"""
    import hero_defs as HD;sd='.L' if name=='longbow' else '.R';g,z,x,b=HD.grasp(H,sd) if sd=='.L' else HD.hand(sd);m=make(H,name,sd);n='Nock' in H.names
    if sd=='.L': P=lambda a,s:g+z*a+x*s;cord=HD.rod(H,[P(a,-.1) for a in((-.6,0,.6) if n else (-.6,.6))],[.0045]*(2+n),0xF3EAD8,b,4);at=lambda v:(v-g)@z
    else: P=lambda a,h,w:g+x*a+z*h+np.array([0,w,0.]);cord=HD.rod(H,[P(.408,.095,-.392),P(.1,.125,0),P(.408,.095,.392)],[.005]*3,0xF3EAD8,b,4);at=lambda v:v[...,1]-g[1]
    if n:
        a=at(m.v);far=np.clip(((m.v-g)@x-.33)/.05,0,1) if sd=='.R' else 1.;k=np.clip((abs(a)-(.07 if sd=='.L' else .055))/.09,0,1)*far;k=k*k*(3-2*k);m.w[:]=0;m.w[:,H.i(b)]=1-k;I=a>0;m.w[I,H.i('LimbU')]=k[I];m.w[~I,H.i('LimbD')]=k[~I]
        HD.bent(H,cord,lambda v:'LimbU' if at(v)>.11 else 'LimbD' if at(v)<-.11 else 'Nock')
    return HD.onhead(m)+[cord]
# ================================================================ Вторая звезда: украшения поверх оружия, в тех же осях
@arm('branch2',(-.24,.50,-.24),(.24,1.12,.24),2400)
def branch2(m):
    m.update(gold=GOLD,gem=gem(0x5CF5B0),leaf=Mat(cloudy(0xB6F7C8,0x5CCB98,5),shine=.35,edge=.7))
    def s(i):
        f=i.fold(4,.3);g=i.fold(4,.3+np.pi/4);mo=f.horn([(.030,.545,0),(.112,.570,0),(.186,.670,0),(.206,.800,0),(.172,.925,0),(.100,1.015,0)],[.0130,.0175,.0200,.0185,.0130,.0015],18);cr=low(g.crystal((.118,.800,0),(.158,1.030,0),.0250,6,.45,.2,.35),i.crystal((0,.900,0),(0,1.100,0),.0230,6,.5,.2,.3))
        bd=low(i.torus(.545,.0400,.0095),f.egg((.186,.670,0),(.0290,.0240,.0260)));lv=low(*[i.leaf((.036*np.cos(a),.545,.036*np.sin(a)),(np.cos(a),-.25,np.sin(a)),(.3*np.cos(a),1,.3*np.sin(a)),.130,.030,.5) for a in np.arange(5)*1.257])
        return [(low(mo,bd),'gold'),(low(cr,f.egg((.201,.670,0),(.0210,.0165,.0180))),'gem'),(lv,'leaf')]
    return s
@arm('frostaff2',(-.28,.54,-.28),(.28,1.26,.28),2400)
def frostaff2(m):
    m.update(ice=ice(0x2E92D8,0x78CCFA,0xF0FBFF),rime=Mat(cloudy(0xFFFFFF,0xD0ECFA,5),shine=.4),sil=Mat(0xBFE2F6,metal=True,rise=hammered(.8),rough=.2));m['ice'].lit=.42
    def s(i):
        a=i.fold(5,.2);b=i.fold(5,.2+np.pi/5);C=low(a.crystal((.045,.640,0),(.235,.880,0),.0370,6,.42,.2,.30),b.crystal((.050,.625,0),(.215,.700,0),.0270,6,.45,.2,.25),b.crystal((.045,.680,0),(.125,1.010,0),.0290,6,.45,.4,.25),i.crystal((0,.700,0),(0,1.235,0),.0560,6,.40,.2,.30))
        rm=low(i.torus(.618,.0800,.0120),i.torus(.652,.0820,.0130))-(.010*fbm(i.p[0]*9,i.p[1]*9,i.p[2]*9,2)-.005)/K*2;return [(C,'ice'),(rm,'rime'),(a.horn([(.050,.585,0),(.105,.590,0),(.140,.640,0),(.150,.710,0)],[.0130,.0150,.0110,.0012],8),'sil')]
    return s
@arm('brazier2',(-.26,.52,-.26),(.26,1.36,.26),2700)
def brazier2(m):
    m.update(horn=hornmat(0x3A2A30,0x6A4A40,0xFFC850,lambda p:p[1],2.7,4.1),gold=GOLD,fire=fire_mat(.76,1.30),gem=gem(0xFF7A1E))
    def s(i):
        f=i.fold(4,.4+np.pi/4);h=f.horn([(.066,.590,0),(.158,.650,0),(.214,.780,0),(.196,.930,0),(.120,1.045,0)],[.0230,.0290,.0250,.0150,.0015],16);c=low(f.rod((.084,.602,0),(.118,.622,0),.0330,.0345),f.rod((.118,.622,0),(.128,.628,0),.0370,.0370));a=[tongue(i,(np.cos(q)*.085,.760,np.sin(q)*.085),(np.cos(q)*.36,1,np.sin(q)*.36),.330,.046,(-1)**k) for k,q in enumerate(.4+np.arange(4)*np.pi/2)]
        return [(h,'horn'),(c,'gold'),(low(tongue(i,(0,.800,0),(0,1,0),.520,.062,1),*a),'fire'),(f.egg((.186,.700,0),(.0330,.0260,.0260)),'gem')]
    return s
@arm('reaper2',(-.28,.74,-.08),(.86,1.30,.08),2600)
def reaper2(m):
    C=np.array([(-.050,.800),(.080,.945),(.270,.985),(.460,.930),(.620,.800),(.735,.610)]);t=np.linspace(0,1,80);sp=np.stack([CubicSpline(np.linspace(0,1,6),C[:,k])(t) for k in(0,1)],1);T=np.gradient(sp,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.stack([-T[:,1],T[:,0]],1);W=np.interp(t,np.linspace(0,1,6),[.034,.058,.066,.058,.038,.0])
    far=lambda p:np.sqrt(np.min(np.stack([(p[0]*K-a)**2+(p[1]*K-b)**2 for a,b in sp]),0))
    m.update(soul=bright(lambda p:mix(rgb(0xF2FFFC),rgb(0x2AE0BE),sm(.06,.17,far(p))[:,None]),.95),silver=SILVER,gem=gem(0x5CF5DC))
    def at(u): k=int(u*79);return sp[k],T[k],N[k],W[k]
    def s(i):
        F=[];S=[]
        for k,u in enumerate((.16,.34,.52,.70,.86)): c,q,n,w=at(u);b=c+n*w*.55;d=n*.85+q*.75;F.append(tongue(i,(b[0],b[1],0),(d[0],d[1],0),(.200,.225,.215,.190,.150)[k],(.034,.037,.036,.032,.026)[k],1,.62))
        for k,u in enumerate((.25,.43,.61,.78)): c,q,n,w=at(u);b=c+n*w*.45;e=b+n*.070+q*.012;g=b+n*.118+q*.050;S.append(i.horn([(b[0],b[1],0),(e[0],e[1],0),(g[0],g[1],0)],[.0175,.0125,.0012],7))
        z=At((i.p[0],i.p[1],abs(i.p[2])));p1,g1=stud(z,(.002,.838,.042),(0,0,1),.0330);w2=i.horn([(-.020,.850,0),(-.110,.915,0),(-.190,.985,0),(-.225,1.080,0)],[.0240,.0220,.0140,.0012],11)
        return [(low(*F),'soul'),(low(p1,w2,*S),'silver'),(g1,'gem')]
    return s
@arm('leafspear2',(-.27,.68,-.27),(.27,1.30,.27),2900)
def leafspear2(m):
    m.update(gold=GOLD,gem=gem(0x24DCC0),f1=feather_mat(0x2AC4B4,0x0E7A78),f2=feather_mat(0xFF7A3C,0xC8381E))
    def s(i):
        a=i.fold(4,0.);b=i.fold(4,np.pi/4);bl=a.horn([(.030,.955,0),(.105,.965,0),(.178,1.035,0),(.200,1.150,0),(.176,1.260,0)],[.0190,.0225,.0205,.0130,.0012],15);bb=b.horn([(.028,.950,0),(.080,.945,0),(.125,.985,0),(.135,1.060,0)],[.0150,.0165,.0120,.0012],10)
        f=lambda n,ph,y,L,w,sl:low(*[i.feather((.022*np.cos(q),y,.022*np.sin(q)),(np.cos(q)*sl,-1,np.sin(q)*sl),(np.cos(q),.6,np.sin(q)),L,w,.5) for q in ph+np.arange(n)*2*np.pi/n])
        return [(low(bl,bb,i.torus(.925,.0420,.0100)),'gold'),(low(a.egg((.140,.985,0),(.0270,.0270,.0270)),b.crystal((.030,.930,0),(.092,.905,0),.0170,5,.5,.2,.1)),'gem'),(f(5,.0,.915,.185,.0310,.80),'f1'),(f(5,.63,.885,.205,.0310,.45),'f2')]
    return s
@arm('chakram2',(-.43,-.43,-.05),(.43,.43,.05),2700,cell=.0125)
def chakram2(m):
    m.update(ice=ice(0x1E6AD0,0x58B8FF,0xEAF8FF),gold=GOLD)
    def s(i):
        n=6;a=np.arctan2(i.y,i.x);t=2*np.pi/n;b=(a-np.pi/2-t*.42+t/2)%t-t/2;r=np.hypot(i.x,i.y);q=At((r*np.cos(b)/K,r*np.sin(b)/K,i.p[2]*2.0));w=q.horn([(.222,-.015,0),(.290,-.004,0),(.350,.040,0),(.385,.105,0),(.380,.170,0)],[.0260,.0275,.0230,.0140,.0012],14)*.6
        c=low(q.horn([(.215,-.030,0),(.262,-.036,0),(.300,-.018,0)],[.0200,.0180,.0015],7)*.6,(np.hypot(np.maximum(abs(r-.2465)-.0060,0),i.z)-.0075)/K*.9);return [(w,'ice'),(c,'gold')]
    return s
@arm('embersword2',(-.36,-.06,-.07),(.36,1.60,.07),3000)
def embersword2(m):
    m.update(fire=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.050,.085,abs(p[0])*K+np.maximum(p[1]*K-1.30,0)*.35)[:,None]),rgb(0xF2500E),sm(.080,.150,abs(p[0])*K+np.maximum(p[1]*K-1.28,0)*.45)[:,None]),.92),gold=GOLD,gem=gem(0xFFB02E))
    def s(i):
        q=At(i.q);F=[tongue(q,(.042,.230+.165*k,0),(.62,1,0),.190-.004*k,.034,1 if k%2 else -1,.55) for k in range(6)];F.append(tongue(i,(0,1.225,0),(.06,1,0),.330,.052,1,.45))
        g=low(q.horn([(.050,.105,0),(.140,.048,0),(.235,.040,0),(.310,.105,0),(.330,.200,0)],[.0220,.0245,.0205,.0125,.0012],15),q.horn([(.150,.050,0),(.185,-.005,0),(.245,-.030,0)],[.0150,.0110,.0012],7));z=At((i.p[0],i.p[1],abs(i.p[2])));p1,g1=stud(z,(0,.112,.036),(0,0,1),.0330)
        return [(low(*F),'fire'),(low(g,p1),'gold'),(low(g1,q.egg((.190,.040,0),(.0240,.0275,.0290))),'gem')]
    return s
@arm('stormmaul2',(-.48,.58,-.20),(.48,1.24,.20),3000)
def stormmaul2(m):
    m.update(gold=GOLD,ice=bright(lambda p:mix(rgb(0x4AB8FF),rgb(0xE8FAFF),sm(.3,.7,fbm(p[0]*4,p[1]*4,p[2]*4,2))[:,None]),.55),gem=gem(0x46B0FF))
    def s(i):
        X,Y,Z=abs(i.x),abs(i.y-.78),abs(i.z);q=At((X/K,Y/K,Z/K));fr=np.maximum(slab(X-.284,Y,Z,.0120,.118,.118,0,.030),.070-np.maximum(Y,Z))/K*.95;cl=q.horn([(.280,.092,.092),(.345,.128,.128),(.410,.128,.128),(.462,.094,.094)],[.0250,.0225,.0150,.0013],10);c4=q.crystal((.262,0,0),(.440,0,0),.0600,6,.55,.0,.2);c5=low(q.crystal((.268,.0,.050),(.365,.030,.088),.0200,5,.5,.2,.2),q.crystal((.268,.052,.0),(.375,.090,.026),.0200,5,.5,.2,.2))
        f=i.fold(4,np.pi/4);tp=low(f.horn([(.040,.915,0),(.090,.955,0),(.100,1.025,0),(.066,1.085,0)],[.0170,.0170,.0110,.0012],10),i.torus(.918,.0480,.0110));c6=i.crystal((0,.930,0),(0,1.200,0),.0420,6,.45,.2,.25)
        rv=np.sqrt((X-.284)**2+(np.maximum(Y,Z)-.094)**2+(np.minimum(Y,Z)-.0)**2)-.0135
        return [(low(fr,cl,tp),'gold'),(low(c4,c5,c6),'ice'),(rv/K*.9,'gem')]
    return s
if __name__=='__main__':
    # weapons.py ПАПКА [имена]: вещи отдельно, стоймя, для view.js (env/arm_ИМЯ)
    import sys,os,time,props,gear
    from make_heroes import hrig,human,hand
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T
    def job(n):
        t=time.time();H=hrig(human()[1])
        try: sd='.L' if 'bow' in n and 'cross' not in n else '.R';m=make(H,n,sd);g,z,x,_=hand(sd);m.v=m.v-g;gear.spin(m,np.stack([x,z,np.array([0,1.,0])]));k=len(m.f);m.v=m.v-np.array([0,m.v[:,1].min(),0]);r=gear.static(m,'arm_'+n);return n,k,round(time.time()-t,1),*forge.cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-900:]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[2:] or list(ARMS)): print(*r)
