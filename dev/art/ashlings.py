"""Пепельники, огневик и мясник, отлитые по формулам: морды, рога, огненные гребни, каменная личина, свиная маска, дубины, тесак, крюк.
Вещи набираются в очередь put(...) и льются разом pour(), как в cultists.py. Чертежи голов начинаются в середине головы. Зовут его monsters.py, fire.py и dead.py."""
import numpy as np,forge,capes
from kiln import *
from cultists import *
from cultists import _limb
import ruffians as RF,revenants as RV
from revenants import stuck
from ruffians import un
from fiend import eyes_at
F=np.float32
# ================================================================ краски
ASH=lambda:hidemat(0xDC5A3C,0xA43432,0xF08A5C,0xF0704A,(((0,.0,.17),.070,.55,0xE2683E),((.10,-.03,.10),.05,.35,0xD8502E),((.052,.018,.13),.055,.66,0x3A1018)),.12,3.)          # версия 408: кожа как раскалённый уголь, раньше пепельная терялась на камне
EMB=lambda lit=.93:bright(lambda p:mix(rgb(0xFF4A08),rgb(0xFFC23A),sm(.38,.66,fbm(p[0]*5,p[1]*5,p[2]*5,2))[:,None]),lit)
HORN=lambda a,b:hornmat(0x3A2420,0xA8865C,0xF2DCAE,lambda p:p[1]*1.,a,b)
def groove(d,s,z,w=0.,deep=.0085):
    """прорезать трещину s в теле d и положить на дно жар: (тело, жар)"""
    c=np.where(z>0,s-w,.3);return np.maximum(d,-np.maximum(c,-(d*K+deep))/K*.9),np.maximum(np.maximum(c-.0012,d*K+.0030),-(d*K+deep+.004))/K*.8
# ================================================================ пепельник: морда, челюсть, рога
def snarl(i): return -.078+2.6*i.x**2
CR=[[(.020,.150),(.034,.118),(.026,.094)],[(.034,.118),(.060,.112)],[(-.052,.146),(-.064,.116),(-.050,.094)],[(.112,-.004),(.092,-.024),(.098,-.050)],[(-.116,.004),(-.096,-.018),(-.102,-.040),(-.088,-.058)],[(-.096,-.018),(-.074,-.024)]]
@thing('impface',(-.36,-.10,-.19),(.36,.23,.235),7600,cell=.0112)
def impface(m,wide=1.):
    """череп, надбровный гребень, нос летучей мыши, скулы, уши-паруса, верхние клыки; на лбу и скулах раскалённые трещины"""
    m.update(sk=ASH(),so=EMB(),tooth=TOOTH,ro=ember_(.90,8.),ring=GOLD_(),inn=Mat(cloudy(0x8E3440,0x541A2A,6.),shine=.35,edge=.4))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.042,-.014),(.134,.120,.142)),i.egg((0,-.046,.062),(.090,.046,.086)),.035);d=blend(d,i.egg((.080,-.022,.076),(.042,.030,.044),True),.03)
        d=blend(d,i.horn([(0,.040,.140),(.040,.048,.146),(.088,.084,.112),(.128,.128,.050)],[.014,.0260,.0230,.007],12,True),.014)
        no=blend(i.horn([(0,.044,.128),(0,.016,.158),(0,-.008,.172)],[.015,.020,.024],10),i.egg((.022,-.016,.164),(.0230,.0185,.0240),True),.014);no=blend(no,i.horn([(0,.006,.180),(0,.036,.180),(0,.064,.164)],[.0130,.0110,.0020],8),.010);d=blend(d,no,.016);d=cut(d,i.egg((.0165,-.013,.188),(.0082,.0098,.0130),True),.004)
        d=cut(d,i.egg((.0520,.017,.134),(.0350,.0240,.0360),True),.008);d=blend(d,i.horn([(.024,-.008,.150),(.054,-.018,.142),(.088,-.002,.108)],[.004,.0085,.004],8,True),.006)
        for zz,h_ in((.070,.0035),(.092,.0035),(.114,.003)): d=d-h_/K*np.exp(-((z-zz)/.0065)**2)*sm(.095,.120,y)*sm(.060,.02,x)
        L=[(.112,.020,-.012),(.170,.060,-.034),(.246,.112,-.060),(.318,.182,-.092)];ea=i.horn(L,[.034,.058,.044,.003],14,True);cup=i.horn([(.140,.040,.030),(.190,.078,.010),(.250,.124,-.016),(.296,.166,-.050)],[.020,.045,.033,.004],12,True);ea=cut(ea,cup,.006);ea=cut(ea,i.egg((-.262,.076,-.05),(.022,.022,.05)));ea=cut(ea,i.egg((.226,.166,-.05),(.016,.020,.05)));ri=low(*[i.horn([(.150,.040+.012*k,.000),(.200,.072+.020*k,-.030),(.262,.120+.022*k,-.058)],[.004,.0060,.002],8,True) for k in(-1,0,1)])
        lin=np.maximum(np.maximum(blend(ea,ri,.004),cup-.0040/K),-(ea+.03));d=blend(d,ea,.016);d=np.maximum(d,np.where(z>.0,(snarl(i)-y)/K,-1.));d=np.maximum(d,(-.090-y)/K)
        d,so=groove(d,seam(X,y,CR),z-.02)
        te=low(*[i.horn([(a,-.070,q),(a+e*.4,-.070-l*.6,q+.008),(a+e,-.070-l,q+.004)],[w,w*.84,.0012],6) for a,q,l,w,e in((-.066,.112,.046,.0115,-.004),(-.042,.136,.020,.0082,.0),(-.020,.146,.024,.0088,.0),(.004,.149,.020,.0084,.0),(.026,.145,.026,.0090,.0),(.066,.112,.050,.0118,.004),(.046,.134,.019,.0080,.0))]);ro=np.maximum(i.egg((0,-.076,.055),(.078,.012,.086)),(snarl(i)+.001-y)/K)
        rg=low(np.maximum(np.hypot(np.hypot(X-.244,y-.052)-.0190,z+.052)-.0055,-9),np.hypot(np.hypot(X-.276,y-.094)-.0150,z+.066)-.0048)/K*.8;return [(np.minimum(d,i.egg((9,0,0),(.01,.01,.01))),'sk'),(so,'so'),(te,'tooth'),(ro,'ro'),(rg,'ring'),(lin-.0012/K,'inn')]
    return s
@thing('impjaw',(-.115,-.245,-.04),(.115,.03,.20),2700,cell=.0100)
def impjaw(m,beard=True):
    """нижняя челюсть: клыки вверх, жар в пасти, под подбородком козья бородка из огня"""
    m.update(sk=ASH(),tooth=TOOTH,lip=Mat(0x2A1E26,shine=.5),so=ember_(.95,8.),fl=flamemat(-.235,-.120,c=(0xD8300A,0xFF8A1C,0xFFDC70)))
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=blend(i.egg((0,-.104,.052),(.088,.034,.086)),i.egg((0,-.120,.108),(.036,.026,.032)),.03);d=np.maximum(d,(y-snarl(i)+.005)/K);d=cut(d,i.egg((0,-.084,.058),(.066,.018,.066)))
        lp=i.horn([(0,-.086,.143),(.030,-.083,.137),(.060,-.072,.112),(.084,-.056,.070)],[.0066,.0076,.0068,.0030],12,True);tk=i.horn([(.050,-.088,.122),(.062,-.060,.140),(.066,-.030,.142),(.062,-.008,.134)],[.0150,.0130,.0085,.0012],10,True);te=low(*[i.horn([(a,-.086,q),(a,-.086+l,q+.005)],[w,.0016],4) for a,q,l,w in((-.030,.134,.022,.0078),(-.011,.140,.017,.0074),(.010,.140,.020,.0078),(.030,.134,.018,.0074))]);so=i.egg((0,-.088,.056),(.062,.012,.062));o=[(d,'sk'),(lp,'lip'),(low(tk,te),'tooth'),(so,'so')]
        if beard: o.append((lockset(i,[([(q*.8,-.108,.092-abs(q)*.5),(q*1.1,-.146,.120-abs(q)*.5),(q+w_,-.176-l*.5,.130-abs(q)*.5),(q*.8-w_*.5,-.180-l,.124-abs(q)*.5)],[.0165,.0160,.0100,.0012]) for q,l,w_ in((-.036,.012,-.006),(-.018,.034,.006),(0,.052,-.004),(.018,.036,.006),(.036,.010,.005))]),'fl'))
        return o
    return s
@thing('imphorns',(-.30,.02,-.20),(.30,.50,.10),4600,cell=.0118)
def imphorns(m,big=1.,crest=True):
    """рога в кольцах, концы раскалены, по темени три шипа"""
    m.update(hr=HORN(.30,1.5*big+.3),so=EMB(.95),go=GOLD_())
    P=[(.062,.098,.022),(.118,.170*1.,.040),(.176,.262*big+.02,.020),(.186,.352*big+.03,-.040),(.150,.420*big+.03,-.098)];R_=[.040,.038,.031,.020,.0016]
    def s(i):
        d=i.horn(P,R_,20,True);x=abs(i.x);t=np.hypot(x-.062,i.y-.098);d=d-.0036/K*np.maximum(np.sin(t*150),-.2)*sm(.03,.06,t)*sm(.30*big,.22*big,t);e=i.horn(P[-2:],[.0196,.0010],8,True);cutt=(i.y-P[-2][1]-.012-.006*np.sin(np.arctan2(i.z,x-.18)*4))/K;so=np.maximum(e,-cutt);d=np.maximum(d,cutt);cu=i.rod((.112,.163,.038),(.126,.182,.041),.0425,.0415,True)
        o=[(d,'hr'),(so,'so'),(cu,'go')]
        if crest: o[0]=(low(d,*[i.horn([(0,.128-.010*k*k,.052-.070*k),(0,.182-.012*k*k,.040-.090*k),(0,.226-.018*k*k,.006-.112*k)],[.0215,.0150,.0012],7) for k in range(3)]),'hr')
        return o
    return s
def imphead(r,h,k,big=1.,crest=True,beard=True):
    """голова пепельника целиком: глаза с веками ставятся сразу, остальное в очередь"""
    put(lay,r,'Head','impface',h,k);put(lay,r,'Maw','impjaw',h,k,None,beard);put(lay,r,'Head','imphorns',h,k,None,big,crest)
    return eyes_at(r,tuple(h+np.array([.0525,.0170,.1265])*k),.0315*k,0xFFB21E,out=15,up=2,glow=.85,lid=0x7A2224,frown=22,open_=22,pupil=(9,23),white=0xFFE2A0)
# ================================================================ пепельник: обугленная дубина, огонь на хвосте
@thing('cinderclub',(-.20,-.26,-.20),(.20,.92,.20),6400,cell=.0150,relief=('wd',))
def cinderclub(m):
    """головня: обугленный ствол в кольцах, внутри тлеет, наверху огонь"""
    m.update(wd=Mat(lambda p:mix(rgb(0x5A4038),rgb(0x1E1618),sm(.34,.60,fbm(p[0]*7,p[1]*2.2,p[2]*7,3))[:,None]),shine=.2,edge=.9,rise=lambda p:.020*fbm(p[0]*12,p[1]*3,p[2]*12,3)),so=EMB(.95),ir=black(0x6A6878,0x363441,.6,1.4),nail=brass(0xE8A048,0x8E5420),sp=hornmat(0x5A4636,0xD8C49A,0xFFF4DC,lambda p:np.hypot(p[0],p[2]),.35,.75),wr=wrap(0x9A3426,0x4A1410,9.),fl=flamemat(.62,.90))
    Y=[-.24,-.20,-.05,.16,.36,.54,.64,.68];R=[.022,.029,.026,.032,.064,.088,.080,.050];g=np.random.default_rng(5);S=[(.34+.040*k,k*2.4+.4,g.uniform(.060,.082)) for k in range(8)]
    def s(i):
        x,y,z=i.x,i.y,i.z;t=np.arctan2(z,x);b=np.hypot(x,z);yy=np.clip(y,Y[0],Y[-1]);rr=np.interp(yy,Y,R)+(.0065*np.sin(t*3+y*7)+.004*np.sin(t*5-y*11))*sm(.15,.35,y);w=np.maximum(b-rr,np.maximum(Y[0]-y,y-Y[-1]))*.75
        v=np.full_like(x,9.)
        for a0,y0,y1 in((.3,.30,.60),(2.2,.36,.66),(4.1,.28,.58),(5.4,.44,.66)): a=a0+.45*np.sin(y*21+a0*3);da=(t-a+np.pi)%(2*np.pi)-np.pi;v=np.minimum(v,np.maximum(abs(da)*rr-.0085*np.sin(np.pi*np.clip((y-y0)/(y1-y0),0,1)),np.maximum(y0-y,y-y1)))
        co=np.maximum(b-rr+.010,np.maximum(.20-y,y-Y[-1]+.012));w=np.maximum(w,-v);w=np.maximum(w,-(np.maximum(b-.042,.655-y)));bd=low(*[np.maximum(abs(b-np.interp(c,Y,R)-.007)-.0095,abs(y-c)-.0185)-.0025 for c in(.315,.545)]);nl=[]
        for c in(.315,.545): q=np.interp(c,Y,R)+.0185;k=np.round(t/(np.pi/4))*(np.pi/4);nl.append(np.sqrt((b-q)**2+((t-k)*q)**2+(y-c)**2)-.0088)
        sp=[];
        for y_,a,L in S: q=np.interp(y_,Y,R);d=np.array([np.cos(a),.25,np.sin(a)]);c=np.array([np.cos(a)*q*.82,y_,np.sin(a)*q*.82]);sp.append(i.horn([tuple(c),tuple(c+d*(q*.2+L*.5)),tuple(c+d*(q*.2+L)+[0,.012,0])],[.0165,.0125,.0010],6))
        F_=low(flamelet(x,y-.640,z,.250,.050,.08,.14),flamelet(x-.034,y-.645,z-.012,.165,.030,.30,.12),flamelet(x+.036,y-.645,z+.010,.180,.031,-.25,.12),flamelet(x+.004,y-.640,z+.038,.140,.028,.10,.12))
        return [(w/K,'wd'),(co/K*.8,'so'),(low(bd)/K*.8,'ir'),(low(*nl)/K*.8,'nail'),(low(*sp),'sp'),(np.maximum(i.helix(.0275,8.,.0085,-.170,.100),-9.),'wr'),(turned(i,[-.262,-.250,-.216,-.196],[.010,.034,.036,.028]),'ir'),(F_,'fl')]
    return s
@thing('taillight',(-.075,-.03,-.075),(.075,.24,.075),1300,cell=.0125)
def taillight(m):
    """кисть хвоста: железное кольцо и язычок огня"""
    m.update(ir=black(0x6A6878,0x363441,.6,1.4),fl=flamemat(.0,.21))
    return lambda i:[(np.maximum(abs(np.hypot(i.x,i.z)-.020)-.009,abs(i.y)-.013)/K*.8,'ir'),(low(flamelet(i.x,i.y,i.z,.215,.040,.10,.16),flamelet(i.x-.018,i.y+.005,i.z,.135,.024,.36,.12),flamelet(i.x+.020,i.y+.005,i.z-.01,.120,.022,-.3,.12)),'fl')]
def imp(r,h,g,z,x,bn,P,tail):
    """tail — (конец хвоста, куда он смотрит)"""
    e=imphead(r,h,1.18);put(lay,r,bn,'cinderclub',g,1.,np.stack([x,z,np.array([0,1.,0])],1))
    for s,sd in((1,'.L'),(-1,'.R')): a=P('UpperArm'+sd);put(shoulder,r,s,'dark',3,3,.12,1.02,(abs(a[0])+.024,a[1]+.044,a[2]),-14)
    d=un(np.array(tail[1],float));u=un(np.cross(d,[1.,0,0]));put(lay,r,'Tail3','taillight',tail[0],1.,np.stack([np.array([1.,0,0]),d,u],1));return e
# ================================================================ пепельный стрелок: гребень из огня, лук из рога, колчан с тлеющими стрелами
@thing('firemane',(-.13,-.18,-.52),(.13,.42,.20),7600,cell=.0145)
def firemane(m,k=1.):
    """гребень: железная дуга по темени, из неё в три ряда языки огня назад"""
    c=(HOTC[0],0xFFA02A,0xD8300A);q=lambda p:np.clip((np.hypot(p[1]*K-.02,p[2]*K+.01)-.145)/.24,0,1)
    m.update(ir=black(0x5C5662,0x2C2831,.6,1.3),nail=brass(0xE8A048,0x8E5420),a=bright(lambda p:mix(mix(rgb(c[0]),rgb(c[1]),sm(.03,.36,q(p))[:,None]),rgb(c[2]),sm(.42,.95,q(p))[:,None]),.94),b=bright(lambda p:mix(mix(rgb(0xFFD050),rgb(0xF87418),sm(.03,.40,q(p))[:,None]),rgb(0xAA200A),sm(.42,.98,q(p))[:,None]),.90));g=np.random.default_rng(8);A=[];B_=[]
    for j in range(10):
        a=np.radians(-26+j*16.5);d=np.array([0,np.cos(a),-np.sin(a)]);b=np.array([0,.022,-.012])+d*np.array([0,.138,.150]);fl=un(d+np.array([0,.25,-.60]));L=.15+.13*np.sin(np.pi*min(1,j/9*1.05+.10))
        for n,(x0,l,w) in enumerate(((0,1.,.034),(.030,.70,.024),(-.030,.74,.024))):
            l_=L*l*g.uniform(.9,1.1);wv=(1 if (j+n)%2 else -1)*.018;t=np.cross(fl,[1.,0,0]);p0=b+np.array([x0*.6,0,0]);P=[p0,p0+fl*l_*.34+np.array([x0*.5,0,0])+t*wv,p0+fl*l_*.68+np.array([x0*.8,0,0])-t*wv*.8,p0+fl*l_+np.array([x0*.7,.012,0])+t*wv];((A if (j+n)%2 else B_)).append(([tuple(v) for v in P],[w*.8,w,w*.58,.002]))
    def s(i):
        r=np.sqrt(((i.y-.022)/.138)**2+((i.z+.012)/.150)**2);x=abs(i.x);a=np.degrees(np.arctan2(-(i.z+.012),i.y-.022));rim=np.maximum(np.maximum(abs(x-.030)-.0095,abs(r-1.03)*.144-.0100),np.maximum(-34-a,a-128)*.0022)-.002;q=(a+9)%18-9;nl=np.sqrt((x-.040)**2+((r-1.05)*.144)**2+(q*.0026)**2)-.0072;return [(rim/K*.8,'ir'),(np.maximum(nl,np.maximum(-32-a,a-126)*.0022)/K*.8,'nail'),(lockset(i,A),'a'),(lockset(i,B_),'b')]
    return s
RF.armed('emberbow','longbow',dict(wood=hornmat(0x2A2026,0x54424A,0xD8743A,lambda p:abs(p[1])*1.,.8,2.6),gold=brass(0xE8A048,0x8E5420),wrap=wrap(0x9A3426,0x4A1410,10.,1.)),('leaf','gem'),3300)
RF.QUIV['ember']=dict(hide=hide(0x54383A,0x2A1A1E),gold=brass(0xE8A048,0x8E5420),f1=feather_mat(0xFF9A34,0xC23A14),f2=feather_mat(0x5A4A54,0x2A222A),gem=gem(0xFF8A2A))
def imp_archer(H,r,h):
    """H — обычный скелет, r — ужатый: колчан и лук вещи ужатого"""
    e=imphead(r,h,1.08,.78,False,False);put(lay,r,'Head','firemane',h,1.10);put(RF.strung,r,'emberbow','.L');a=r.pos[r.i('UpperArm.R')];put(shoulder,r,-1,'sooty',3,0,.13,.88,(abs(a[0])+.020,a[1]+.036,a[2]),-14);a=r.pos[r.i('UpperArm.L')];put(shoulder,r,1,'dark',2,2,.10,.84,(abs(a[0])+.020,a[1]+.036,a[2]),-14);return e
# ================================================================ огневик: базальтовая личина вокруг живого огня
from colossi import Rock,Veins,rockmat,lavamat,patch
from make_heroes import E
def rk(c,h,seed,rot=None,**k): return Rock(np.array(c,float)/K,np.array(h,float)/K,seed,None if rot is None else E(*rot),**{**dict(n=14,rough=.55,cut_=(.84,1.0)),**k})
BAS=(0x574C56,0x322A33,0x8A7674)
def mirror(p): return (abs(p[0]),p[1],p[2])
def molten(m,v=None,seed=1): m.update(rock=rockmat(*BAS,v,seed,tilt=.05,lichen=0.),lava=lavamat(),tip=EMB(.96),tooth=rockmat(0xA08A7C,0x6E5A54,0xD0BCA8,None,seed+1,lichen=0.))
def cracked(d,v,p,deep=.034):
    """раскрыть в породе щели до огня: (камень, огонь)"""
    e,h=v(p);w=.021+(v.w-.017)*sm(.5,.95,h);on=h>.5;return -blend(-d,-np.where(on,w-e,-.05)*.9,.010),np.maximum(d+deep,np.where(on,e-w-.012,.05))
def shard(i,L):
    """осколки, концы раскалены: (камень, огонь)"""
    A=[];B_=[]
    for k,(a,b,r) in enumerate(L):
        a,b=np.array(a,float),np.array(b,float);d=b-a;l=np.linalg.norm(d);t=((i.x-a[0])*d[0]+(i.y-a[1])*d[1]+(i.z-a[2])*d[2])/l;c=crystal(i.p,tuple(a/K),tuple(b/K),r/K,5,.62,k*1.7,.18,.9);q=(t-l*.70-.006*np.sin(np.arctan2(i.z-a[2],i.x-a[0])*3))/K;A.append(np.maximum(c,q));B_.append(np.maximum(c+.012,-q-.02))
    return low(*A),low(*B_)
@thing('pyromask',(-.27,-.10,-.20),(.27,.34,.185),8200,cell=.0115)
def pyromask(m):
    molten(m,None,3);ONE=[rk((0,.104,.026),(.094,.036,.070),3,(8,0,0)),rk((0,-.004,.108),(.0235,.052,.030),4,(-14,0,0)),rk((0,.050,-.128),(.100,.078,.040),7),rk((0,-.050,-.100),(.082,.046,.048),8)]
    TWO=[rk((.062,.064,.096),(.070,.0240,.040),5,(0,18,22)),rk((.092,-.030,.062),(.036,.058,.046),6,(0,28,-15)),rk((.112,.052,-.030),(.032,.062,.066),9,(0,0,-8)),rk((.046,-.060,.102),(.042,.0165,.024),10,(0,20,-9)),rk((.086,-.042,-.062),(.038,.046,.052),11)]
    H_=[(.088,.092,.012),(.156,.128,.026),(.212,.202,.008),(.216,.306,-.046)]
    def s(i):
        p=i.p;X=mirror(p);d=low(*[r(p) for r in ONE]+[r(X) for r in TWO]);d=np.maximum(d,-i.egg((.051,.016,.112),(.0310,.0185,.0400),True));x=abs(i.x);core=i.egg((0,.012,-.040),(.108,.132,.112))
        ho=i.horn(H_,[.042,.036,.023,.0014],14,True)+.10*(fbm(p[0]*5,p[1]*5,p[2]*5,2)-.5);q=(i.y-.232-.007*np.sin(np.arctan2(i.z,x-.2)*4))/K;hot=np.maximum(ho+.012,-q-.02);ho=np.maximum(ho,q)
        te=low(*[i.horn([(a,-.066,z),(a*.98,-.066-l*.6,z+.006),(a*.96,-.066-l,z+.003)],[w,w*.8,.0010],6,True) for a,z,l,w in((.016,.122,.028,.0092),(.040,.114,.022,.0082),(.064,.100,.040,.0110))]);return [(low(d,ho),'rock'),(core,'lava'),(hot,'tip'),(te,'tooth')]
    return s
@thing('pyrojaw',(-.13,-.22,-.05),(.13,-.02,.16),2600,cell=.0112)
def pyrojaw(m):
    molten(m,None,5);ONE=[rk((0,-.134,.036),(.080,.027,.062),12),rk((0,-.158,.092),(.036,.034,.026),13,(12,0,0)),rk((.010,-.186,.050),(.026,.026,.024),14)];TWO=[rk((.082,-.112,.020),(.024,.038,.048),15,(0,10,8))]
    def s(i): p=i.p;d=low(*[r(p) for r in ONE]+[r(mirror(p)) for r in TWO]);te=low(*[i.horn([(a,-.112,z),(a,-.112+l*.6,z+.005),(a*.98,-.112+l,z+.003)],[w,w*.8,.0010],6,True) for a,z,l,w in((.030,.094,.030,.0092),(.060,.080,.036,.0100))]);return [(d,'rock'),(i.egg((0,-.102,.034),(.068,.020,.056)),'lava'),(te,'tooth')]
    return s
@thing('pyrohair',(-.20,.02,-.40),(.20,.50,.10),6200,cell=.0148)
def pyrohair(m):
    """волосы из огня: языки встают вокруг темени и тянутся назад"""
    q=lambda p:np.clip((np.hypot(p[1]*K-.05,p[2]*K+.03)-.10)/.30,0,1);m.update(a=bright(lambda p:mix(mix(rgb(0xFFF2B0),rgb(0xFFA82C),sm(.02,.34,q(p))[:,None]),rgb(0xE03A0A),sm(.40,.92,q(p))[:,None]),.95),b=bright(lambda p:mix(mix(rgb(0xFFCC48),rgb(0xF87216),sm(.02,.40,q(p))[:,None]),rgb(0xB0240A),sm(.42,.98,q(p))[:,None]),.91));g=np.random.default_rng(4);A=[];B_=[]
    for j in range(17):
        a=j*2.39996;u=np.sqrt((j+.5)/17);x,z=np.sin(a)*u*.095,-.035+np.cos(a)*u*.085;b=np.array([x,.118-.055*u*u,z]);fl=un(np.array([x*3.2,1.,-.55+z*1.6]));L=(.31-.13*u)*g.uniform(.88,1.12);t=un(np.cross(fl,[np.cos(a),0,np.sin(a)]));wv=.022*(1 if j%2 else -1);w=.040-.010*u;(A if j%2 else B_).append(([tuple(b),tuple(b+fl*L*.32+t*wv),tuple(b+fl*L*.66-t*wv*.8+[0,0,-.018]),tuple(b+fl*L+t*wv+[0,0,-.052])],[w*.8,w,w*.58,.002]))
    return lambda i:[(lockset(i,A),'a'),(lockset(i,B_),'b')]
@thing('rockpad',(-.18,-.12,-.18),(.24,.30,.18),4200,cell=.0142)
def rockpad(m,seed=0):
    """наплечник: две глыбы с раскалёнными щелями, три осколка"""
    v=Veins((-.62,-.42,-.60),(.72,.52,.60),7,11+seed,lambda q:1.1*patch(2.2,3.+seed,.40,.56)(q),.030);molten(m,v,7+seed);R_=[rk((.0,.0,0),(.118,.070,.112),20+seed,(0,0,-10),n=20),rk((-.010,.056,-.006),(.092,.034,.088),21+seed,(4,20,-14)),rk((.085,-.040,.030),(.050,.046,.060),22+seed,(0,30,-20))]
    def s(i): p=i.p;d=low(*[r(p) for r in R_]);d,l=cracked(d,v,p);a,b=shard(i,[((-.02,.050,.055),(.030,.180,.085),.027),((.000,.055,-.005),(.070,.270,-.030),.034),((-.01,.050,-.065),(.036,.190,-.115),.026)]);return [(low(d,a),'rock'),(l,'lava'),(b,'tip')]
    return s
@thing('rockchest',(-.25,-.24,-.29),(.25,.23,.235),9000,cell=.0158)
def rockchest(m):
    """грудь и спина: плиты вокруг огненной щели, по хребту осколки"""
    v=Veins((-.95,-.85,-.9),(.95,.85,.9),11,5,lambda q:1.05*patch(1.8,6.,.42,.58)(q),.028);molten(m,v,9);ONE=[rk((.004,.100,-.128),(.070,.060,.050),31),rk((-.006,-.010,-.140),(.058,.050,.046),32),rk((.004,-.110,-.120),(.050,.048,.044),33)]
    TWO=[rk((.090,.040,.112),(.094,.068,.044),34,(-8,24,-16),n=26,cut_=(.70,.90)),rk((.070,-.085,.118),(.054,.040,.038),35,(4,16,6)),rk((.060,-.170,.108),(.044,.036,.036),36,(6,12,4)),rk((.108,.060,-.104),(.070,.078,.044),37,(0,-18,10),n=18),rk((.090,-.070,-.108),(.052,.056,.040),38,(0,-16,4)),rk((.092,.130,.070),(.052,.030,.050),39,(16,10,-14))]
    def s(i): p=i.p;d=low(*[r(p) for r in ONE]+[r(mirror(p)) for r in TWO]);d,l=cracked(d,v,p,.030);a,b=shard(i,[((0,.105,-.150),(0,.215,-.270),.026),((0,.0,-.160),(0,.085,-.280),.024),((0,-.105,-.140),(0,-.045,-.245),.020)]);return [(low(d,a),'rock'),(l,'lava'),(b,'tip')]
    return s
@thing('rockcuff',(-.15,-.12,-.13),(.13,.17,.13),3000,cell=.0135)
def rockcuff(m,seed=0):
    """наруч: глыба вокруг предплечья, осколки от локтя назад"""
    v=Veins((-.6,-.5,-.5),(.55,.5,.5),6,21+seed,lambda q:1.15*patch(2.4,1.+seed,.40,.55)(q),.030);molten(m,v,15+seed);R_=[rk((0,.004,0),(.094,.066,.070),40+seed,n=20),rk((.070,.018,.0),(.030,.062,.066),41+seed),rk((-.030,.056,.004),(.058,.026,.052),42+seed,(4,14,6))]
    def s(i): p=i.p;d=low(*[r(p) for r in R_]);d,l=cracked(d,v,p);a,b=shard(i,[((-.040,.050,.020),(-.125,.125,.030),.022),((-.010,.060,-.025),(-.070,.155,-.050),.024)]);return [(low(d,a),'rock'),(l,'lava'),(b,'tip')]
    return s
@thing('fireorb',(-.115,-.09,-.115),(.115,.24,.115),2600,cell=.0135)
def fireorb(m):
    """шар огня в ладони"""
    m.update(co=ember_(.96,5.,(0xFF6A10,0xFFB43A,0xFFF4C0)),fl=flamemat(-.02,.205,.95))
    def s(i):
        a=np.arctan2(i.z,i.x);r=i.egg((0,0,0),(.066,.066,.066))+.012*np.sin(a*3+i.y*46);return [(r,'co'),(low(*[flamelet(i.x-np.cos(q)*.040,i.y+.010-.004*k,i.z-np.sin(q)*.040,h,.026,ln,.14) for k,(q,h,ln) in enumerate(((.3,.150,.10),(1.4,.120,-.05),(2.5,.165,-.12),(3.6,.125,-.10),(4.7,.150,.06),(5.6,.115,.12)))],flamelet(i.x,i.y,i.z,.215,.036,.04,.14)),'fl')]
    return s
def cinder(r,h,P):
    e=[eyes_at(r,tuple(h+np.array([.0500,.0170,.0890])),.0290,0xFFC62E,out=14,lid=0x3A343C,frown=26,open_=24,glow=1.,pupil=(5,18),white=0xFF7A10)]
    put(lay,r,'Head','pyromask',h,1.);put(lay,r,'Maw','pyrojaw',h,1.);put(lay,r,'Head','pyrohair',h,1.);put(lay,r,'Chest','rockchest',P('Chest')+np.array([0,.0,.004]),np.array([1.16,1.08,1.20]))
    for s,sd in((1,'.L'),(-1,'.R')):
        a,b,w=P('UpperArm'+sd),P('LowerArm'+sd),P('Wrist'+sd);M_=np.diag([s*1.,1,1]);n=0 if s>0 else 50;put(lay,r,'Shoulder'+sd,'rockpad',a+np.array([s*.018,.064,0]),1.12,M_,n);put(lay,r,'LowerArm'+sd,'rockcuff',(b+w)/2+np.array([s*.010,0,0]),1.26,M_,n);put(lay,r,'Wrist'+sd,'fireorb',w+np.array([s*.078,.082,0]),1.,M_)
    return e
# ================================================================ мясник: сшитая свиная маска, тесак, крюк на цепи, колода с сосисками
PIG=lambda:hidemat(0xD8977C,0x8E5646,0xF0BEA2,0xB4604E,(((0,-.030,.235),.060,.55,0xC46A5C),((.064,.046,.13),.052,.55,0x5E3630),((0,-.09,.10),.07,.35,0x9A5648)),.30,6.)
SACK=lambda a=0xC29A62,b=0x7E5C34:Mat(lambda p:mix(rgb(b),rgb(a),(.55*(.5+.5*np.sin(p[0]*70)*np.sin(p[1]*70+p[2]*40))+.45*fbm(p[0]*5,p[1]*5,p[2]*5,3))[:,None]),shine=.08,edge=.5,rise=lambda p:.006*np.sin(p[0]*70)*np.sin(p[1]*70+p[2]*40))
CORD=lambda:wrap(0xD8BC8A,0x6E4E2C,22.,.8)
def sutures(u,v,d,step,half,r=.0042):
    """стежки поперёк шва: u вдоль, v поперёк, d до поверхности (метры)"""
    q=(u+step/2)%step-step/2;return np.hypot(np.maximum(np.hypot(q-.18*v,np.maximum(abs(v)-half,0))-0,0),d-.0035+.30*np.maximum(abs(v)-half*.45,0))-r
def maw(i): return -.080+1.3*i.x**2
@thing('hogmask',(-.29,-.17,-.20),(.29,.30,.30),9600,cell=.0132)
def hogmask(m):
    """маска из свиной шкуры и мешковины: пятак, обвислые уши, прорези в верёвочной кайме, заплата, шов по темени"""
    m.update(sk=PIG(),pa=SACK(),pb=SACK(0x9A6A4A,0x573420),co=CORD(),dk=Mat(0x2A1816,shine=.2),tooth=TOOTH,go=GOLD_(),ro=wrap(0xB08A54,0x5E4224,12.,1.))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;D=blend(i.egg((0,.040,-.014),(.154,.158,.164)),i.egg((0,-.064,.040),(.130,.072,.118)),.07);D=blend(D,i.egg((.090,-.052,.076),(.048,.044,.058),True),.05)
        D=blend(D,i.horn([(0,.076,.142),(.052,.086,.150),(.108,.074,.118)],[.018,.0270,.0100],10,True),.02);t=np.clip((z-.13)/.11,0,1);sn=np.maximum(np.hypot(x/1.10,(y+.026+.012*t)/.88)-(.066-.012*t),np.maximum(-z+.08,z-.232))/K*.85;D=blend(D,sn,.030)
        w=.0040*np.sin(z*230+x*20)*sm(.145,.160,z)*sm(.225,.205,z)*sm(-.06,-.02,y);D=D-w/K;disc=np.maximum(np.hypot(x/1.12,(y+.040)/.94)-.0590,abs(z-.236+.05*(y+.04))-.0115)-.0065;D=blend(D,disc/K*.85,.012);D=cut(D,i.egg((.0225,-.038,.252),(.0118,.0170,.0230),True),.006)
        e=np.hypot((x-.063)/.0360,(y-.036-.18*(x-.063))/.0235);D=cut(D,i.egg((.0630,.036,.150),(.0340,.0225,.0600),True),.004);D=np.maximum(D,np.where(z>-.02,(maw(i)-y)/K,-1.));D=np.maximum(D,(-.150-y)/K)
        d=D*K;face_=(z>0)&(z<.158)&(np.hypot(x,y+.032)>.050);ri=np.where(face_,np.hypot((e-1.10)*.027,d-.0015)-.0058,9.);st=np.where(face_,np.maximum(sutures(np.arctan2(y-.036,x-.063)*.034,(e-1.42)*.030,d,.0214,.0075,.0032),-1),9.)
        E1=np.hypot((X+.086)/.074,(y-.112)/.066);pa=np.maximum(d-.0052,np.maximum((E1-1)*.06,-(d+.006)));pa=np.where((z>-.05)&(e>1.05),pa,9.);s1=np.where((z>-.04)&(z<.150)&(e>1.35),sutures(np.arctan2(y-.112,X+.086)*.068,(E1-1)*.066,d-.003,.0275,.0125),9.);pa=np.maximum(pa,-(e-1.24)*.03)
        E2=np.maximum(abs(y+.030+.25*(X-.128))-.044,abs(z-.012)-.052)-.010;pb=np.where(X>0,np.maximum(d-.0050,np.maximum(E2,-(d+.006))),9.);a2=np.arctan2(y+.030,z-.012);s2=np.where(X>.06,sutures(a2*.056,E2,d-.003,.0290,.0120),9.)
        th=np.arctan2(z+.014,y-.040);top=np.where(y>-.02,sutures(th*.162,X-.004*np.sin(th*7),d,.0330,.0165),9.);top=np.where((th<.78)&(th>-1.9),top,9.);li=np.where((th<.80)&(th>-1.9)&(y>-.02),np.hypot(X-.004*np.sin(th*7),d-.001)-.0032,9.)
        ea=i.horn([(.092,.138,-.012),(.146,.206,.000),(.200,.216,.044),(.226,.160,.098),(.222,.118,.118)],[.034,.052,.050,.030,.004],16,True);cup=i.horn([(.140,.186,.030),(.190,.194,.070),(.214,.146,.118)],[.028,.036,.016],12,True);ea=cut(ea,cup,.010);ea=cut(ea,i.egg((-.246,.196,.070),(.026,.020,.05)));ea=cut(ea,i.egg((-.236,.128,.110),(.018,.014,.05)));D=blend(D,ea,.022);tag=np.maximum(np.hypot(np.hypot(X-.222,y-.128)-.0195,z-.120)-.0055,-9)
        dk=np.maximum(i.egg((0,.0,.0),(.138,.120,.128)),-9);te=low(*[i.horn([(a,-.072,q),(a,-.072-l*.6,q+.006),(a,-.072-l,q)],[r,r*.86,.0012],6) for a,q,l,r in((-.078,.128,.026,.0110),(-.050,.146,.020,.0100),(.030,.152,.022,.0105),(.058,.142,.026,.0100),(.084,.124,.020,.0105))])
        en=low(*[i.horn([(a,-.060,q),(a+b*.4,-.074,q+.014),(a+b,-.094-l,q+.012),(a+b*1.6,-.108-l,q+.004)],[.0040,.0044,.0040,.0034],8) for a,q,b,l in((-.066,.142,-.006,.010),(-.022,.160,.004,.018),(.018,.160,-.004,.006),(.066,.142,.008,.016))]);nk=np.hypot(np.hypot(X/1.02,(z-.006)/1.0)-.142,y+.140+.006*np.sin(np.arctan2(X,z)*3))-.0150
        kn=low(i.egg((.070,-.152,.130),(.026,.021,.021)),i.horn([(.074,-.156,.136),(.090,-.166,.146)],[.0110,.0120],4));return [(D,'sk'),(pa/K*.8,'pa'),(pb/K*.8,'pb'),(low(ri,st,s1,s2,top,li)/K*.75,'co'),(dk,'dk'),(low(te),'tooth'),(en,'co'),(tag/K*.8,'go'),(low(nk/K*.8,kn),'ro')]
    return s
@thing('hogjaw',(-.16,-.185,-.05),(.16,.03,.235),2800,cell=.0118)
def hogjaw(m):
    m.update(sk=PIG(),tooth=TOOTH,lip=Mat(0x7A3A34,shine=.5),dk=Mat(0x3A1A1A,shine=.3),go=GOLD_())
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=blend(i.egg((0,-.122,.048),(.124,.046,.108)),i.egg((0,-.134,.124),(.062,.032,.044)),.05);d=np.maximum(d,(y-maw(i)+.006)/K);d=cut(d,i.egg((0,-.092,.060),(.088,.020,.084)));lp=i.horn([(0,-.092,.166),(.040,-.090,.156),(.080,-.082,.126),(.108,-.066,.080)],[.0080,.0095,.0085,.0040],12,True)
        tk=i.horn([(.078,-.092,.136),(.100,-.066,.164),(.118,-.030,.172),(.122,.006,.158)],[.0200,.0185,.0125,.0014],12,True);te=low(*[i.horn([(a,-.092,q),(a,-.092+l,q+.005)],[w,.0026],4) for a,q,l,w in((-.044,.150,.022,.0098),(-.016,.160,.018,.0100),(.014,.160,.024,.0100),(.044,.150,.016,.0096))]);rg=np.maximum(abs(np.sqrt((x-.090)**2+(y+.078)**2)-.0)-.0225,abs((y+.078)*.6+(z-.150)*.8)-.0062);return [(d,'sk'),(lp,'lip'),(low(tk,te),'tooth'),(i.egg((0,-.096,.058),(.084,.014,.080)),'dk'),(rg/K*.8,'go')]
    return s
@thing('bigcleaver',(-.16,-.30,-.055),(.33,.98,.055),4600,cell=.0150)
def bigcleaver(m):
    """тесак: тяжёлый клинок с зарубками, заточка светлая, дыра, рукоять в заклёпках"""
    m.update(bl=Mat(lambda p:mix(mix(rgb(0x5E6676),rgb(0xA2ABBC),sm(.30,.66,fbm(p[0]*3,p[1]*3,p[2]*3,3))[:,None]),rgb(0x8E4A28),(.85*sm(.62,.72,fbm(p[0]*2.2+4,p[1]*2.2,p[2]*2.2,3)+.10*sm(.0,-.3,p[0])))[:,None]),shine=.65,edge=.8,rise=hammered(1.2)),ed=Mat(cloudy(0xE8F0F8,0xA8B4C4,9.),metal=True,shine=.9,rough=.22,edge=.6),wd=Mat(grain(0x8A5634,0x4A2A18,1,7.),shine=.4,rise=woody(1,7.),edge=.5),go=brass(0xE0A848,0x8E5A20),ir=black(0x6A7282,0x343A48,.6,1.4));N_=[(.232,.38,.020),(.236,.56,.014),(.228,.74,.024)]
    def s(i):
        x,y,z=i.x,i.y,abs(i.z);X0=-.072+.018*np.sin((y-.2)*3);xe=.232+.030*np.maximum(np.sin(np.clip((y-.22)/.62,0,1)*np.pi),0)**.7;t=np.clip((x-X0)/(xe-X0),0,1);e=xe-x;pr=np.maximum(np.maximum(y-.850-.05*(x-.08)-.030*sm(.10,-.06,x),.215+.030*sm(.02,.18,x)-y),X0-x);pr=np.maximum(pr,-e)
        for a,b,r in N_: pr=np.maximum(pr,r-np.hypot((x-a-.018)*.9,y-b))
        pr=np.maximum(pr,.030-np.hypot(x-.014,y-.740));h=.0210-.0050*t;bod=np.maximum(np.maximum(pr,z-h),.046-e);ed=np.maximum(np.maximum(pr-.001,z-np.minimum(h*.92,np.maximum(e,0)*.40+.0010)),e-.050);sp=np.maximum(np.maximum(abs(x-X0+.004)-.0135,z-.0270),np.maximum(.205-y,y-.80))-.002
        hd=np.maximum(np.sqrt((x/.0300)**2+(z/.0215)**2)-1.-.10*np.sin(y*24),np.maximum(-.235-y,y-.150))*.022;co=np.maximum(np.maximum(abs(x-.0)-.044,z-.0320),abs(y-.178)-.034)-.004;pm=np.maximum(np.maximum(abs(x)-.036,z-.0270),abs(y+.247)-.0170)-.005;rv=low(*[np.maximum(np.hypot(x,y-c)-.0110,z-.0255) for c in(-.170,-.060,.050)],*[np.maximum(np.hypot(x-a,y-b)-.0100,z-.0400) for a,b in((-.024,.178),(.024,.178))],*[np.maximum(np.hypot(x-X0+.004,y-b)-.0085,z-.0330) for b in(.29,.45,.61,.76)]);rg=np.hypot(np.hypot(x,y+.276)-.0150,z)-.0055
        return [(bod/K*.8,'bl'),(ed/K*.7,'ed'),(sp/K*.8,'ir'),(hd/K*.7,'wd'),(low(co,pm)/K*.8,'ir'),(low(rv,rg)/K*.8,'go')]
    return s
@thing('meathook',(-.10,-.10,-.10),(.31,.76,.10),3600,cell=.0135)
def meathook(m):
    """цепь, намотанная на кулак, и крюк"""
    m.update(ir=RV.rusty(0x8A92A2,0x565E6E,0xA85A2A,0x5E2C16,.46,.55),hk=Mat(cloudy(0xC8D0DC,0x7E8898,7.),metal=True,shine=.8,rough=.28,rise=hammered(1.),edge=.8),go=brass(0xE0A848,0x8E5A20))
    def link(u,v,w,L=.018,R=.0190,r=.0080): return np.hypot(np.hypot(u,np.maximum(abs(w)-L,0))-R,v)-r
    def s(i):
        x,y,z=i.x,i.y,i.z;C=[link(x if k%2 else z,z if k%2 else x,y-.075-.052*k) for k in range(5)]+[np.hypot(np.hypot(x,z)-.050,y-c-.12*x)-.0110 for c in(-.052,-.018,.016,.050)];sw=turned(i,[.318,.326,.366,.378],[.012,.0285,.0285,.016]);hk=i.horn([(0,.350,0),(-.012,.450,0),(.010,.560,0),(.085,.635,0),(.180,.625,0),(.232,.545,0),(.222,.450,0),(.176,.385,0)],[.0200,.0225,.0260,.0275,.0265,.0225,.0160,.0014],26);bb=i.horn([(.190,.440,0),(.160,.470,0),(.130,.475,0)],[.0130,.0085,.0010],6);return [(low(*C)/K*.8,'ir'),(low(hk,bb),'hk'),(sw,'go')]
    return s
@thing('chopblock',(-.34,-.40,-.10),(.34,.36,.25),9800,cell=.0170,relief=('ba',))
def chopblock(m):
    """колода за спиной: спил с кольцами и трещинами, обруч, в ней тесак и нож; через край связка сосисок"""
    def rings(p): r=np.hypot(p[0]*K,p[1]*K*1.04)+.014*(fbm(p[0]*3,p[1]*3,p[2]*3,3)-.5);a=np.arctan2(p[1],p[0]);o=mix(rgb(0xE8C48C),rgb(0xB07C46),sm(.30,.85,.5+.5*np.sin(r*230))[:,None]);o=mix(o,rgb(0x7A4C28),(.8*sm(.030,.008,r))[:,None]);return mix(o,rgb(0x8A5A34),(.6*sm(.60,.76,fbm(p[0]*2+3,p[1]*2,p[2]*2,3)))[:,None])
    m.update(wd=Mat(rings,shine=.15,edge=.5),ba=bark(0x8A6244,0x463020),ir=black(0x6A7282,0x343A48,.6,1.4),go=brass(0xE0A848,0x8E5A20),bl=Mat(cloudy(0xC8D0DC,0x7E8898,7.),metal=True,shine=.8,rough=.26,rise=hammered(1.),edge=.8),hd=Mat(grain(0x9A5A34,0x54301C,1,7.),shine=.4),sa=Mat(cloudy(0xC8603C,0x8A3420,7.),shine=.75,edge=.5),tw=CORD())
    U=np.linspace(0,1,9);Q=np.array([(-.020,.246,.010),(-.075,.232,.088),(-.150,.165,.112),(-.196,.080,.112),(-.206,-.020,.112),(-.190,-.110,.112),(-.150,-.190,.108),(-.120,-.262,.082),(-.110,-.345,.060)]);C=Q
    def knife(i,c,a,L,W,hl):
        n=np.array([np.cos(a),np.sin(a)]);u=(i.x-c[0])*n[0]+(i.y-c[1])*n[1];v=-(i.x-c[0])*n[1]+(i.y-c[1])*n[0];z=i.z;bl=np.maximum(np.maximum(abs(v)-.0065,np.maximum(-u,u-L)),np.maximum(.03-z,z-.075-W));hd=np.maximum(np.hypot(v*1.3,z-.075-W*.72)-.0170-.003*np.sin(u*60),np.maximum(L-.005-u,u-L-hl));gd=np.maximum(np.maximum(abs(v)-.0170,abs(z-.075-W*.72)-.0250),abs(u-L)-.0085)-.002;return bl/K*.8,hd/K*.7,gd/K*.8
    def s(i):
        x,y,z=i.x,i.y,i.z;r=np.hypot(x,y*1.04);a=np.arctan2(y,x);R=.226+.0065*np.sin(a*3+1)+.0045*np.sin(a*7);cr=low(*[np.maximum(abs((a-q+np.pi)%(2*np.pi)-np.pi)*r-.0045*sm(.05,.2,r),.05-r) for q in(.7,2.4,3.9,5.2)]);b=np.maximum(np.maximum(r-R,abs(z)-.078),-np.maximum(cr,.050-z));fa=np.maximum(np.maximum(r-R+.022,abs(z-.010)-.074-.0030*np.sin((r+.006*np.sin(a*3))*165)),-np.maximum(cr,.056-z));ho=np.maximum(abs(r-R-.004)-.0085,abs(z+.018)-.0215)-.0025;q=(a+np.pi/8)%(np.pi/4)-np.pi/8;nl=np.sqrt((r-R-.0150)**2+(q*.23)**2+(z+.018)**2)-.0105
        k1=knife(i,(-.095,-.055),1.12,.175,.080,.125);k2=knife(i,(.060,-.135),.30,.120,.045,.100);L=[];T=[]
        for k in range(8): p,q_=C[k],C[k+1];d=q_-p;L.append(i.horn([tuple(p+d*.06),tuple(p+d*.28+[0,-.004,.010]),tuple(p+d*.72+[0,-.004,.010]),tuple(p+d*.94)],[.0085,.0285,.0285,.0085],8));T.append(i.egg(tuple(q_),(.0115,.0115,.0115)))
        return [(b/K*.8,'ba'),(fa/K*.8,'wd'),(ho/K*.8,'ir'),(nl/K*.8,'go'),(low(k1[0],k2[0]),'bl'),(low(k1[1],k2[1]),'hd'),(low(k1[2],k2[2]),'go'),(low(*L),'sa'),(low(*T),'tw')]
    return s
def butcher(r,h,R_,L_,P,back):
    """R_ и L_ — (хват, древко, вбок, кость) правой и левой руки; back — оси колоды на спине"""
    k=1.16;h=h+np.array([0,.012,.0]);e=eyes_at(r,tuple(h+np.array([.0630,.0350,.1130])*k),.0310*k,0xFFD83A,out=14,up=1,glow=.75,lid=0x8A5444,frown=20,open_=20,pupil=(9,18),white=0xF0E2C0);put(lay,r,'Head','hogmask',h,k);put(lay,r,'Maw','hogjaw',h,k);U=np.array([0,1.,0])
    g,z,x,bn=R_;put(lay,r,bn,'bigcleaver',g,1.06,np.stack([x,z,U],1));g,z,x,bn=L_;put(lay,r,bn,'meathook',g,1.,np.stack([x,z,U],1));x,u,z,o=back;put(lay,r,'Chest','chopblock',o,1.,np.stack([x,u,z],1))
    a=P('UpperArm.L');put(shoulder,r,1,'rust',3,3,.15,1.60,(abs(a[0])+.030,a[1]+.074,a[2]),-15);return e
