"""Дух метели, джинн, страж гробницы и кактусник, отлитые по формулам: ледяное лицо в капюшоне, чалма с пером, бинты и полосатый платок, живой кактус с цветами.
Вещи набираются в очередь put(...) и льются разом pour(), как в cultists.py. Чертежи голов начинаются в середине головы. Зовут его monsters.py, desert.py и sting.py."""
import numpy as np,forge
from kiln import *
from kiln import sweep
from cultists import *
import revenants as RV,ruffians as RF,greenskins as GS
from ashlings import groove
from ruffians import un
from fiend import eyes_at
from snowbeast import ICE,frosthair
F=np.float32
def side(s): return np.diag([s*1.,1,1])
def prof(u,v,P):
    """ломаная (u,v): расстояние до неё и пройденная длина"""
    b=np.full(np.shape(u),9.,F);o=np.zeros(np.shape(u),F);L=0.
    for (a,c),(e,g) in zip(P[:-1],P[1:]):
        dx,dy=e-a,g-c;l=np.hypot(dx,dy);t=np.clip(((u-a)*dx+(v-c)*dy)/l**2,0,1);d=np.hypot(u-a-dx*t,v-c-dy*t);w=d<b;b=np.where(w,d,b);o=np.where(w,L+t*l,o);L+=l
    return b,o,L
# ================================================================ дух метели: лицо, борода из сосулек, капюшон, ледяной венец, ворот, рукава, корсет
COLD=lambda lit=.92:bright(lambda p:mix(rgb(0x2FA8F4),rgb(0xD4FFFF),sm(.36,.64,fbm(p[0]*5,p[1]*5,p[2]*5,2))[:,None]),lit)
RIME=lambda:hidemat(0xA6D6F8,0x4E86C4,0xF0FCFF,0x74B0EA,(((.043,.012,.110),.040,.80,0x1E3C74),((0,-.030,.140),.032,.50,0x5A8EDC),((.070,-.052,.062),.036,.45,0x4478B8),((0,.120,.03),.06,.35,0xE8FAFF)),0.,4.)
def frown(i): return -.066+2.2*i.x**2
FC=[[(.030,.150),(.040,.118),(.030,.094),(.036,.072)],[(.040,.118),(.066,.104)],[(-.084,.030),(-.092,-.004),(-.078,-.030),(-.084,-.056)],[(-.078,-.030),(-.056,-.040)]]
@thing('rimeface',(-.135,-.085,-.135),(.135,.170,.165),6200,cell=.0096)
def rimeface(m):
    """узкое лицо из старого льда: острые скулы, тонкий нос крючком, ледяные брови вразлёт, из трещин светит холод"""
    a,b=ICE();m.update(sk=RIME(),so=COLD(),ice=a,tooth=Mat(0xF0FCFF,shine=.7),bw=Mat(cloudy(0xFFFFFF,0xB4DCF8,14.),shine=.5,edge=.6))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.036,-.012),(.104,.126,.116)),i.egg((0,-.050,.036),(.070,.060,.072)),.05);d=blend(d,i.egg((.066,-.010,.070),(.031,.019,.032),True),.022)
        d=blend(d,i.horn([(0,.034,.106),(.032,.042,.112),(.072,.066,.092),(.100,.098,.040)],[.011,.0190,.0165,.004],12,True),.012);no=i.horn([(0,.046,.100),(0,.018,.128),(0,-.010,.148),(0,-.030,.146),(0,-.038,.134)],[.0100,.0128,.0140,.0100,.0050],14);no=blend(no,i.egg((.0125,-.026,.126),(.0115,.0090,.0135),True),.008);d=blend(d,no,.010)
        d=cut(d,i.egg((.0430,.011,.118),(.0290,.0165,.0300),True),.008);d=blend(d,i.horn([(.020,-.010,.112),(.044,-.016,.108),(.070,-.002,.086)],[.003,.0065,.003],8,True),.005);d=cut(d,i.egg((.076,-.052,.066),(.018,.026,.022),True),.016)
        d=np.maximum(d,np.where(z>0,(frown(i)-y)/K,-1.));d=np.maximum(d,(-.082-y)/K);d,so=groove(d,seam(X,y,FC),z-.02)
        br=low(*[i.horn([(.014+.022*k,.044+.008*k,.120-.008*k),(.030+.030*k,.056+.016*k,.126-.014*k),(.052+.038*k,.082+.030*k,.112-.030*k)],[.0085,.0095-.001*k,.0010],8,True) for k in range(3)]);mu=low(*[i.horn([(.008+.012*k,-.040,.140-.008*k),(.018+.017*k,-.058-.006*k,.142-.012*k),(.030+.020*k,-.092-.018*k*(2-k),.130-.018*k)],[.0070,.0085,.0008],8,True) for k in range(3)])
        te=low(*[i.horn([(a_,-.058,q),(a_,-.058-l*.6,q+.004),(a_*1.02,-.058-l,q+.002)],[w,w*.8,.0010],5) for a_,q,l,w in((-.050,.080,.036,.0080),(-.030,.098,.024,.0072),(-.010,.106,.028,.0072),(.012,.106,.024,.0072),(.032,.097,.030,.0074),(.051,.079,.034,.0080))])
        return [(d,'sk'),(so,'so'),(low(br,mu),'bw'),(te,'tooth')]
    return s
@thing('rimejaw',(-.105,-.36,-.04),(.105,-.030,.185),5200,cell=.0104)
def rimejaw(m):
    """подбородок и борода: сосульки в три ряда, посередине длинные"""
    a,b=ICE();a.lit=.42;b.lit=.84;m.update(sk=RIME(),ice=a,pale=b,tooth=Mat(0xF0FCFF,shine=.7),sn=Mat(cloudy(0xFFFFFF,0xB4DCF8,14.),shine=.5,edge=.6));g=np.random.default_rng(3);A=[];B_=[];S=[]
    for lay_,(n,yy,zz,l,w) in enumerate(((5,-.086,.030,.10,.0135),(6,-.098,.066,.155,.0150),(5,-.106,.096,.205,.0160))):
        for k in range(n): x=((k+.5)/n-.5)*2;p=np.array([x*(.076,.066,.046)[lay_],yy+.030*abs(x)**1.6,zz-.040*abs(x)**1.7]);L=l*(1-.42*abs(x)**1.3)*g.uniform(.9,1.1);e=p+[x*.012,-L,.030+.012*lay_];(A if (k+lay_)%2 else B_).append((tuple(p),tuple(e),w*g.uniform(.9,1.1),k*1.3));S.append((tuple(p),w*1.25))
    def s(i):
        y,z=i.y,i.z;d=blend(i.egg((0,-.094,.040),(.066,.030,.064)),i.egg((0,-.108,.080),(.030,.024,.026)),.03);d=np.maximum(d,(y-frown(i)+.005)/K);d=cut(d,i.egg((0,-.076,.046),(.050,.014,.050)));te=low(*[i.horn([(a_,-.082,q),(a_,-.082+l,q+.004)],[w,.0012],4) for a_,q,l,w in((-.038,.082,.030,.0076),(-.013,.098,.022,.0068),(.013,.098,.026,.0070),(.038,.082,.032,.0076))])
        sn=S and low(*[i.egg(p,(r,r*.9,r)) for p,r in S]);return [(d,'sk'),(te,'tooth'),(low(*[i.crystal(p,q,r,5,.80,t,.05) for p,q,r,t in A]),'ice'),(low(*[i.crystal(p,q,r,5,.80,t,.05) for p,q,r,t in B_]),'pale'),(sn,'sn')]
    return s
@thing('stormhood',(-.235,-.30,-.42),(.235,.265,.175),7600,cell=.0142)
def stormhood(m):
    """глубокий капюшон с хвостом назад: внутри темно, по краю иней и серебряная кайма, низ в лохмотьях"""
    A,B,C=rgb(0x3E82D6),rgb(0x17357C),rgb(0xD6F2FF);fr=lambda p:sm(-.16,-.27,p[1]*K+.02*fbm(p[0]*7,p[1]*7,p[2]*7,2));m.update(cl=Mat(lambda p:mix(mix(B,A,sm(.30,.70,fbm(p[0]*3,p[1]*2,p[2]*3,3))[:,None]),C,(fr(p)*.85)[:,None]),shine=.18,edge=.55),li=Mat(cloudy(0x122858,0x0A1636,4.),shine=.05),si=Mat(cloudy(0xE8F6FF,0x9CC0E0,6.),shine=.8,edge=.9),sn=Mat(cloudy(0xFFFFFF,0xBCE0FA,11.),shine=.4,edge=.5,rise=lambda p:.030*fbm(p[0]*13,p[1]*13,p[2]*13,3)))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z+.03);D=blend(i.egg((0,.052,-.030),(.160,.178,.172)),i.egg((0,-.12,-.030),(.166,.170,.150)),.14);D=blend(D,i.horn([(0,.150,-.120),(0,.185,-.205),(.006,.150,-.290),(.016,.060,-.345),(.010,-.020,-.355)],[.085,.062,.044,.026,.004],12),.12);fo=.006*np.sin(a*7+y*9)*sm(.10,-.10,y)+.0045*np.sin(y*46+abs(a)*3)*sm(-.02,-.09,z);d=D*K-fo
        op=(np.sqrt((x/.114)**2+(np.where(y>-.03,(y+.03)/.158,(y+.03)/.30))**2)-1)*.112;op=np.where(z>0,op,.3);bt=-.235-.030*np.abs(np.sin(a*4.5+.4))+.012*np.sin(a*11);sh=np.maximum(np.maximum(np.maximum(d,-d-.0125),-op),bt-y);li=np.maximum(np.maximum(np.maximum(d+.012,-d-.018),-op-.003),bt+.012-y)
        ri=np.hypot(d+.004,op-.004)-.0125;ri=np.maximum(ri,bt+.03-y);si=np.maximum(np.hypot(np.maximum(abs(op-.030)-.0050,0),d-.001)-.0040,bt+.03-y);return [(sh/K*.8,'cl'),(li/K*.8,'li'),(ri/K*.8,'sn'),(si/K*.8,'si')]
    return s
@thing('rimecrown',(-.255,-.045,-.235),(.255,.40,.235),6400,cell=.0132)
def rimecrown(m,R=.158):
    """венец: серебряный обруч, на лбу слеза в оправе, вокруг ледяные столбики, спереди самые высокие"""
    a,b=ICE();a.lit=.46;b.lit=.84;m.update(ice=a,pale=b,si=Mat(cloudy(0xF0FAFF,0x93B8DC,6.),shine=.85,edge=.9),dk=Mat(cloudy(0x4A76BE,0x24427E,6.),shine=.6,edge=.8),so=COLD(.94),sn=Mat(cloudy(0xFFFFFF,0xBCE0FA,11.),shine=.4,edge=.5,rise=lambda p:.024*fbm(p[0]*13,p[1]*13,p[2]*13,3)))
    A=[];B_=[];S=[];H_=(.245,.160,.205,.130,.160,.100,.125,.085,.095)
    for k,h in enumerate(H_):
        for s_ in((1,) if k==0 else (1,-1)): a_=np.radians(20.*k)*s_;o=np.array([np.sin(a_)*R,.004,np.cos(a_)*R*1.05]);d=un([np.sin(a_)*.34,1,np.cos(a_)*.20]);(B_ if k%2 else A).append((tuple(o-d*.02),tuple(o+d*h),(.0225 if k%2 else .0250)-.0009*k,k*.9));S.append(tuple(o+[0,.012,0]))
    def s(i):
        x,y,z=i.x,i.y,i.z;a_=np.arctan2(x,z/1.05);r=np.hypot(x,z/1.05)-R;yy=y+.020*np.exp(-(a_/.30)**2);b=np.maximum(abs(r)-.0055,abs(yy)-.0190)-.0020;e=np.hypot(r-.002,abs(yy)-.0190)-.0062;t=np.round(a_/.2618)*.2618;nl=np.where(abs(a_)>.30,np.sqrt(((a_-t)*R)**2+yy*yy+(r-.0075)**2)-.0085,9.)
        c=(0,-.018,R*1.05+.004);se=low(*[i.horn([(c[0],c[1]+.032,c[2]-.004),(c[0]+q*.024,c[1]+.004,c[2]+.002),(c[0],c[1]-.030,c[2]-.002)],[.0040,.0070,.0040],8) for q in(-1,1)]);ge=blend(i.egg((0,c[1]-.006,c[2]+.004),(.0150,.0170,.0110)),i.rod((0,c[1],c[2]+.004),(0,c[1]+.024,c[2]+.002),.0090,.0020),.02)
        return [(b/K*.85,'dk'),(low(e,nl)/K*.8,'si'),(se,'si'),(ge,'so'),(low(*[i.crystal(p,q,w,6,.40,t_,.22) for p,q,w,t_ in A]),'ice'),(low(*[i.crystal(p,q,w,6,.40,t_,.22) for p,q,w,t_ in B_]),'pale'),(low(*[i.egg(p,(.024,.013,.020)) for p in S]),'sn')]
    return s
@thing('stormruff',(-.40,-.16,-.36),(.40,.40,.24),7000,cell=.0168)
def stormruff(m):
    """ворот: наст валиком вокруг шеи, за плечами веером ледяные клинья"""
    a,b=ICE();a.lit=.44;b.lit=.84;m.update(ice=a,pale=b,sn=Mat(cloudy(0xFFFFFF,0xB6DAF8,8.),shine=.35,edge=.5,rise=lambda p:.034*fbm(p[0]*10,p[1]*10,p[2]*10,3)),si=Mat(cloudy(0xF0FAFF,0x93B8DC,6.),shine=.85,edge=.9),so=COLD(.94));A=[];B_=[]
    for k,(an,l,w,up) in enumerate(((180,.33,.040,1.),(152,.30,.038,.95),(126,.27,.036,.80),(102,.23,.034,.62),(80,.17,.030,.50),(166,.20,.030,.55),(139,.18,.030,.42),(113,.16,.028,.30))):
        for s_ in((1,) if k==0 else (1,-1)): q=np.radians(an);u=np.array([s_*np.sin(q),0,np.cos(q)]);o=np.array([0,.005,-.010])+u*[.158,1,.128];d=un(u*[.95,0,.75]+[0,up*1.15,0]);(B_ if k%2 else A).append((tuple(o-d*.03),tuple(o+d*l),w,k*1.1))
    def s(i):
        x,y,z=i.x,i.y,i.z;an=np.arctan2(x/1.18,z+.004);r=np.hypot(x/1.18,z+.004);sn=(np.hypot(r-.130,(y+.030*np.cos(an)*1.0-.004)*.86)-.046-.010*np.sin(an*9)*np.sin(an*4+1))*.8;ic=low(*[i.horn([(np.sin(q)*.150*1.18,-.030-.034*np.cos(q),np.cos(q)*.150),(np.sin(q)*.170*1.18,-.075-.034*np.cos(q),np.cos(q)*.172),(np.sin(q)*.176*1.18,-.045-l-.034*np.cos(q),np.cos(q)*.176)],[.0150,.0120,.0010],6) for q,l in [(k*2*np.pi/15+.1,.075+.030*((k*7)%5)/4) for k in range(15)]])
        g,j=brooch(i,(0,-.040,.186),(0,.30,1),.0330);return [(sn/K,'sn'),(low(*[i.crystal(p,q,w,5,.62,t,.25,.8) for p,q,w,t in A]),'ice'),(low(ic,*[i.crystal(p,q,w,5,.62,t,.25,.8) for p,q,w,t in B_]),'pale'),(g,'si'),(j,'so')]
    return s
@thing('frostsleeve',(-.03,-.40,-.19),(.32,.17,.19),3800,cell=.0142)
def frostsleeve(m):
    """широкий рукав: к краю белеет, по низу сосульки"""
    m0={};f=RV.bellsleeve(m0);A,B,C=rgb(0x3E82D6),rgb(0x17357C),rgb(0xD6F2FF);a,b=ICE();a.lit=.42;b.lit=.84;m.update(cl=Mat(lambda p:mix(mix(B,A,sm(.30,.70,fbm(p[0]*3,p[1]*3,p[2]*3,3))[:,None]),C,(sm(.11,.23,p[0]*K+.03*fbm(p[0]*7,p[1]*7,p[2]*7,2))*.9)[:,None]),shine=.18,edge=.55),li=Mat(cloudy(0x122858,0x0A1636,4.),shine=.05),go=Mat(cloudy(0xF0FAFF,0x93B8DC,6.),shine=.85,edge=.9),dk=Mat(cloudy(0x24468E,0x142A60,5.),shine=.2),ice=a,pale=b);L=[]
    for k in range(9): q=(k/8-.5)*2.5;R=.104*(1+.22*np.clip(np.cos(q),0,1)**1.6);L.append(((.226+.018*np.cos(q),-.022-np.cos(q)*R,np.sin(q)*R),.052+.030*((k*5)%4)/3+.045*np.cos(q*.8)**2,k))
    def s(i): o=f(i);return o+[(low(*[i.crystal((p[0]-.004,p[1]+.016,p[2]),(p[0]+l*.95,p[1]-l*.30,p[2]*1.05),.0135,5,.75,k*1.2,.05) for p,l,k in L if k%2==j]),n) for j,n in((0,'ice'),(1,'pale'))]
    return s
@thing('rimecorset',(-.23,-.30,-.20),(.23,.16,.23),6800,cell=.0142)
def rimecorset(m):
    """ледяная кираса: чешуя клиньями в четыре ряда, рёбра серебром, посередине светится жила"""
    m.update(st=Mat(cloudy(0x7FB6EE,0x3A6CBA,5.),shine=.75,edge=.9),dk=Mat(cloudy(0x2C4E98,0x182E66,5.),shine=.4,edge=.6),si=Mat(cloudy(0xF0FAFF,0x93B8DC,6.),shine=.85,edge=.9),so=COLD(.94))
    def s(i):
        x,y,z=i.x,i.y,i.z;D=blend(i.egg((0,.020,-.004),(.196,.250,.142)),i.egg((0,-.20,.0),(.150,.17,.118)),.14);D=blend(D,i.egg((.070,.050,.082),(.076,.066,.070),True),.10);d=D*K;a=np.arctan2(x,z/.72);tp=.105-.060*np.cos(a*1.)**2*(z>0)-.13*np.exp(-((abs(a)-1.57)/.42)**2);bt=-.185-.075*np.maximum(np.cos(a),0)**6-.035*np.maximum(-np.cos(a),0)**3
        h=np.zeros_like(x);ed=np.full_like(x,.05)
        for k in range(4):
            y0=.10-.068*k;n=13;t=a*n/(2*np.pi)+.5*(k%2);u=(t-np.floor(t)-.5)*2;low_=y0-.075-.034*(1-abs(u))**.9+.0;on=(y<y0)&(y>low_);q=np.clip((y-low_)/.075,0,1);w=(1-q)*.0125+.0035*(1-abs(u))+.002;h=np.where(on,np.maximum(h,w),h)
        base=np.maximum(abs(d+.002)-.0075,np.maximum(y-tp,bt-y));sc=np.maximum(np.maximum(abs(d-h*.5)-h*.5-.0015,.0035-h),np.maximum(y-tp+.010,bt+.012-y));rm=low(np.hypot(d-.002,y-tp)-.0085,np.hypot(d-.002,y-bt)-.0085);ce=np.where(z>0,np.maximum(np.hypot(np.maximum(abs(x)-.0070,0),d-.011)-.0060,np.maximum(y-tp+.03,bt+.02-y)),9.);go=np.where(z>0,np.maximum(np.hypot(abs(x)-.0165,d-.010)-.0055,np.maximum(y-tp+.004,bt+.004-y)),9.)
        return [(base/K*.8,'dk'),(sc/K*.6,'st'),(low(rm,go)/K*.8,'si'),(ce/K*.8,'so')]
    return s
def rimed():
    f,lo,hi,t,kw=THINGS['upsleeve'];THINGS['frostup']=(swap(f,dict(cl=Mat(cloudy(0x3E82D6,0x17357C,3.5),shine=.18,edge=.55),go=Mat(cloudy(0xF0FAFF,0x93B8DC,6.),shine=.85,edge=.9),dk=Mat(0x142A60,shine=.2))),lo,hi,t,kw)
rimed()
def spirit(r,h,P):
    """h — середина головы, P — места костей"""
    k=1.18;e=eyes_at(r,tuple(h+np.array([.0430,.0110,.0930])*k),.0235*k,0x58E6FF,out=14,up=1,glow=1.,lid=0x5A90CC,frown=24,open_=26,pupil=(4,15),white=0xE4FCFF)
    put(lay,r,'Head','rimeface',h,k);put(lay,r,'Maw','rimejaw',h,k);put(lay,r,'Head','stormhood',h+np.array([0,.010,-.010]),np.array([1.03,1.10,1.10]));put(lay,r,'Head','rimecrown',h+np.array([0,.126,-.034]),1.00,rx(-6));put(lay,r,'Chest','stormruff',P('Neck')+np.array([0,-.030,-.006]),1.)
    put(lay,r,'Torso','rimecorset',P('Torso')+np.array([0,.085,.004]),1.06)
    for s,sd in((1,'.L'),(-1,'.R')): a,b=P('UpperArm'+sd),P('LowerArm'+sd);put(lay,r,'UpperArm'+sd,'frostup',a+np.array([s*.004,0,0]),1.12,side(s));put(lay,r,'LowerArm'+sd,'frostsleeve',b,1.04,side(s))
    return e
# ================================================================ джинн: горбоносое лицо, завитая борода в кольцах, чалма с самоцветом и перьями, золотой ворот, обручи, лампа
GILT=lambda:brass(0xFFCB52,0xB87420)
GILD=lambda:brass(0xD8942E,0x8A4E16)
DJIN=lambda:hidemat(0x9C68DC,0x5C36A0,0xD0A8F8,0xB85AAA,(((.050,.018,.135),.050,.75,0x2E1660),((0,-.020,.185),.040,.50,0xB04C9A),((.076,-.040,.090),.045,.45,0x5A3098),((.200,.050,-.030),.060,.45,0xB860B0)),0.,2.)
def sneer(i): return -.076+1.8*i.x**2
@thing('djinnface',(-.285,-.130,-.175),(.285,.220,.235),7000,cell=.0110)
def djinnface(m):
    """тяжёлые веки, нос с горбинкой, острые уши с кольцами, брови чёрным пламенем, усы завитками"""
    m.update(sk=DJIN(),go=GILT(),ha=Mat(cloudy(0x2E4684,0x121A48,14.),shine=.45,edge=.8,rise=lambda p:.012*np.sin(p[0]*60+p[1]*50)),tooth=TOOTH,inn=Mat(cloudy(0xA84E9A,0x5E2A78,6.),shine=.35,edge=.4),so=bright(lambda p:mix(rgb(0x1CC8C0),rgb(0xD8FFF4),sm(.35,.65,fbm(p[0]*6,p[1]*6,p[2]*6,2))[:,None]),.9))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.040,-.014),(.126,.134,.138)),i.egg((0,-.056,.044),(.092,.066,.090)),.06);d=blend(d,i.egg((.078,-.018,.080),(.036,.022,.036),True),.030)
        d=blend(d,i.horn([(0,.040,.132),(.042,.046,.142),(.090,.070,.110),(.122,.098,.050)],[.016,.0240,.0195,.006],12,True),.014);no=i.horn([(0,.054,.128),(0,.032,.168),(0,.002,.188),(0,-.024,.192),(0,-.036,.178)],[.0125,.0180,.0190,.0165,.0090],14);no=blend(no,i.egg((.0200,-.022,.166),(.0150,.0125,.0180),True),.010);d=blend(d,no,.012);d=cut(d,i.egg((.0140,-.036,.176),(.0060,.0060,.0080),True))
        d=cut(d,i.egg((.0500,.014,.146),(.0320,.0180,.0320),True),.008);d=blend(d,i.horn([(.024,-.008,.146),(.052,-.017,.142),(.084,-.004,.114)],[.004,.0085,.004],8,True),.006)
        L=[(.118,.006,-.012),(.166,.034,-.030),(.216,.076,-.056),(.262,.136,-.092)];ea=i.horn(L,[.028,.040,.026,.002],14,True);cup=i.horn([(.140,.016,.018),(.180,.044,.002),(.222,.086,-.028)],[.014,.026,.006],10,True);ea=cut(ea,cup,.006);lin=np.maximum(np.maximum(blend(ea,i.egg((.13,.0,-.01),(.03,.03,.02),True),.004),cup-.0040/K),-(ea+.03));d=blend(d,ea,.014)
        d=np.maximum(d,np.where(z>0,(sneer(i)-y)/K,-1.));d=np.maximum(d,(-.094-y)/K)
        br=low(*[i.horn([(.014+.030*k,.058+.014*k,.156-.012*k),(.036+.034*k,.078+.022*k,.154-.020*k),(.062+.036*k,.110+.026*k,.126-.030*k)],[.0110,.0125-.001*k,.0010],8,True) for k in range(3)])
        mu=low(i.horn([(.006,-.052,.182),(.036,-.066,.180),(.078,-.076,.152),(.116,-.064,.114),(.136,-.034,.100),(.126,-.010,.102),(.110,-.018,.110)],[.0110,.0185,.0170,.0125,.0090,.0060,.0010],18,True),i.horn([(.020,-.060,.180),(.056,-.082,.166),(.092,-.092,.132),(.116,-.086,.108)],[.0080,.0110,.0085,.0010],10,True))
        rg=low(np.hypot(np.hypot(x-.140,y+.052)-.0270,z+.006)-.0060,np.hypot(np.hypot(x-.196,y-.046)-.0160,z+.040)-.0045)/K*.8;dr=i.egg((.140,-.092,-.006),(.0120,.0165,.0120),True)
        te=low(*[i.horn([(a_,-.066,q),(a_,-.066-l,q+.003)],[w,.0012],4) for a_,q,l,w in((-.052,.126,.034,.0095),(-.026,.144,.018,.0085),(0,.150,.017,.0085),(.026,.144,.018,.0085),(.052,.126,.034,.0095))])
        return [(d,'sk'),(lin-.0012/K,'inn'),(low(br,mu),'ha'),(rg,'go'),(dr,'so'),(te,'tooth')]
    return s
@thing('djinnjaw',(-.115,-.44,-.04),(.115,-.030,.250),5400,cell=.0108)
def djinnjaw(m):
    """подбородок и борода: клином, в трёх золотых кольцах, кончик завитком"""
    m.update(sk=DJIN(),ha=Mat(cloudy(0x3A3050,0x100A1E,10.),shine=.45,edge=.8,rise=lambda p:.022*np.sin(p[0]*40+1.8*np.sin(p[1]*7))),go=GILT(),tooth=TOOTH,lip=Mat(0x9A3C88,shine=.6));P=[(0,-.116,.104),(0,-.190,.146),(0,-.268,.160),(0,-.336,.156),(0,-.392,.170),(0,-.404,.206),(0,-.372,.218)];R_=[.046,.050,.036,.027,.0165,.0110,.0020];S=[]
    for k in range(7): x=(k-3)/3;b=np.array([x*.086,-.090+.052*abs(x)**1.8,.106-.080*abs(x)**1.8]);S.append(([tuple(b),tuple(b+[-x*.012,-.050,.026]),tuple(b+[-x*.046,-.105+.03*abs(x),.044])],[.0190,.0185,.0015]))
    def s(i):
        d=blend(i.egg((0,-.104,.050),(.084,.036,.080)),i.egg((0,-.118,.098),(.036,.028,.032)),.03);d=np.maximum(d,(i.y-sneer(i)+.005)/K);d=cut(d,i.egg((0,-.086,.056),(.062,.016,.062)));lp=i.horn([(0,-.088,.137),(.030,-.084,.130),(.060,-.070,.106)],[.0085,.0085,.0030],10,True)
        te=low(*[i.horn([(a_,-.088,q),(a_,-.088+l,q+.004)],[w,.0012],4) for a_,q,l,w in((-.048,.110,.034,.0092),(-.018,.126,.014,.0080),(.018,.126,.014,.0080),(.048,.110,.034,.0092))]);be=i.horn(P,R_,26);r=[]
        for y,z,R in((-.232,.156,.0470),(-.296,.160,.0355),(-.350,.158,.0265)): r.append((np.maximum(abs(np.hypot(i.x,i.z-z)-R)-.0050,abs(i.y-y)-.0125)-.0025)/K*.85)
        return [(d,'sk'),(lp,'lip'),(te,'tooth')]          # сама борода — широкие пряди, outlaws.wishbeard
    return s
@thing('sultan',(-.225,.03,-.235),(.225,.56,.235),7600,cell=.0125)
def sultan(m,a=(0xFFF3D6,0xC8AC7C),b=(0xD8362E,0x7E141C)):
    """чалма луковкой: витки сходятся надо лбом, алая повязка, самоцвет в золотых лепестках, три пера, нитка жемчуга, наверху золотой шпиль"""
    fe=lambda c0,c1:Mat(lambda p:mix(rgb(c0),rgb(c1),sm(.22,.50,p[1]*K)[:,None])*(.86+.24*np.sin(p[1]*60+abs(p[0])*40)*.5)[:,None],shine=.4,edge=.6)
    m.update(a=cloth(*a,4.),b=cloth(*b,5.),go=GILT(),g2=GILD(),gem=gem(0x18C8BC),f1=fe(0x0E7E88,0x4CF0D0),f2=fe(0x2A4AA8,0x58C8F4),pe=Mat(0xFFF6E4,shine=.9,edge=.8),ru=gem(0xE83048))
    def s(i):
        x,y,z=i.x,i.y,i.z+.012;a_=np.arctan2(x,z);D=blend(i.egg((0,.158,-.012),(.182,.096,.188)),i.egg((0,.235,-.012),(.105,.075,.108)),.12);u=y+.075*np.cos(a_)*(1-.0)-.25*np.maximum(y-.17,0)*np.cos(a_);w=abs(np.sin(u*np.pi/.0365));d=D*K-.0125*w**.7-.0025*np.sin(a_*9+u*60);d=np.maximum(d,.078-y)
        ba=(np.maximum(abs(np.hypot(x,z/1.04)-.150)-.0125,abs(y-.090-.012*np.cos(a_))-.0215)-.004)*.85;ed=np.hypot(np.hypot(x,z/1.04)-.163,abs(y-.090-.012*np.cos(a_))-.0215)-.0060;bs=.2244;t=np.round(a_/bs)*bs;nl=np.where(abs(a_)>.36,np.sqrt(((a_-t)*.165)**2+(y-.090-.012*np.cos(a_))**2+(np.hypot(x,z/1.04)-.168)**2)-.0100,9.)
        c=(0,.150,.186);q=np.hypot(x,(y-c[1])*.86);se=np.maximum(q-.0420,abs(i.z-c[2])-.0090)-.003;pt=low(*[i.egg((c[0]+.0480*np.cos(t_),c[1]+.0560*np.sin(t_),c[2]+.002),(.0165,.0165,.0100)) for t_ in np.arange(10)*np.pi/5]);ge=i.egg((0,c[1],c[2]+.010),(.0300,.0350,.0190))
        F_=[((0,.185,.170),(0,1.,-.10),.330,.046,'f1'),((.026,.178,.166),(.42,.92,-.12),.255,.036,'f2'),((-.026,.178,.166),(-.42,.92,-.12),.255,.036,'f2')];fs=[(i.feather(p,d_,(0,.2,1),L,w_,.34,.0085),n) for p,d_,L,w_,n in F_];ey=low(*[i.egg((p[0]+d_[0]*L*.80,p[1]+d_[1]*L*.80,p[2]+d_[2]*L*.8-.17*L*.64+.004),(w_*.42,w_*.50,.0085)) for p,d_,L,w_,n in F_])
        ps=low(*[i.egg((sg*np.sin(t_)*.186,.150-.052*np.sin((t_-.30)/.95*np.pi)*1.0,np.cos(t_)*.186-.004),(.0100,.0100,.0100)) for sg in(-1,1) for t_ in np.linspace(.30,1.25,10)]);sp=spire(i)
        return [(d/K*.72,'a'),(ba/K,'b'),(low(ed,se)/K*.8,'g2'),(low(nl/K*.8,pt,sp),'go'),(ge,'gem'),(ps,'pe'),(ey,'ru')]+fs
    return s
def spire(i):
    j=At((i.p[0],i.p[1],i.p[2]+.012/K));return low(turned(j,[.292,.302,.318,.330],[.050,.052,.032,.016]),turned(j,[.328,.345,.362,.375],[.014,.028,.025,.010]),turned(j,[.372,.400,.440],[.010,.012,.001]))
GP=((.082,.085),(.108,.062),(.150,.020),(.190,-.040))
@thing('gorget',(-.215,-.115,-.20),(.215,.105,.225),6800,cell=.0118)
def gorget(m,rows=((0x20B8AC,0x0E6C70),(0xE04234,0x8E1C20),(0x20B8AC,0x0E6C70)),n=(16,20,24),drop=0x18C8BC,zk=.86,wide=1.):
    """широкий ворот: золотое поле, три ряда камешков, по краю подвески, спереди самоцвет"""
    m.update(go=GILT(),g2=GILD(),gem=gem(drop),r0=Mat(cloudy(*rows[0],7.),shine=.8,edge=.8),r1=Mat(cloudy(*rows[1],7.),shine=.8,edge=.8),r2=Mat(cloudy(*rows[2],7.),shine=.8,edge=.8));P=[(u*wide,v) for u,v in GP]
    def s(i):
        x,y,z=i.x,i.y,i.z;rho=np.hypot(x,z/zk);a=np.arctan2(x,z/zk);d,l,L=prof(rho,y,P);b=np.maximum(d-.0060,np.maximum(-l,l-L))-.0015;o=[];G=[np.hypot(d,l-.002)-.0085,np.hypot(d,l-L+.002)-.0085]
        for k in range(3):
            w=(L-.022)/3;c=.011+w*(k+.5);st=2*np.pi/n[k];t=(a+st*.5*(k%2))/st;da=(t-np.round(t))*st*rho;o.append((np.maximum(np.maximum(abs(l-c)-w*.5+.0062,abs(da)-st*rho*.5+.0045),d-.0120)-.0020,'r%d'%k))
            if k: G.append(np.maximum(np.hypot(d-.006,l-.011-w*k)-.0042,-9))
        st=2*np.pi/n[2];t=a/st;da=(t-np.round(t))*st*rho;ro,yo=P[-1];dp=np.sqrt((da/.0100)**2+((y-yo+.019)/.0175)**2+((rho-ro-.004)/.0085)**2);dp=(dp-1)*.0085;hi=np.maximum(np.maximum(abs(da)-.0032,abs(rho-ro)-.004),abs(y-yo+.004)-.008)-.001
        c=(0,yo-.030,ro*zk+.018);q=np.sqrt((x/1.)**2+((y-c[1])*.84)**2);se=np.maximum(q-.0350,abs(z-c[2]+.004)-.0085)-.003;pt=low(*[i.egg((.0400*np.cos(t_),c[1]+.0475*np.sin(t_),c[2]-.002),(.0125,.0125,.0095)) for t_ in np.arange(8)*np.pi/4+.39]);ge=i.egg((0,c[1],c[2]+.006),(.0245,.0290,.0165))
        o=[(v/K*.8,n_) for v,n_ in o];return [(b/K*.85,'g2'),(low(low(*G,hi,se)/K*.8,pt),'go'),(low(ge,dp/K*.8),'gem')]+o
    return s
@thing('richcuff',(-.090,-.120,-.120),(.100,.120,.120),3000,cell=.0118)
def richcuff(m,a=(0xD8362E,0x7E141C),g=0x18C8BC,r0=.064,r1=.080):
    """браслет вдоль оси x: раструбом, по полю косые валики, по краям кольца, на тыльной стороне самоцвет"""
    m.update(go=GILT(),g2=GILD(),en=Mat(cloudy(*a,7.),shine=.75,edge=.8),gem=gem(g))
    def s(i):
        t=np.clip((i.x+.072)/.150,0,1);R=r1+(r0-r1)*t-.006*np.sin(np.pi*t);r=np.hypot(i.y,i.z);q=np.arctan2(i.z,i.y);e=np.maximum(abs(i.x-.003)-.073,-9);b=np.maximum(np.maximum(r-R-.004,R-.008-r),e);fl=np.maximum(np.maximum(r-R-.0065,R-r),abs(abs(i.x-.003)-.0)-.042);ph=q*6+i.x*62;rl=np.maximum(np.hypot(r-R-.0060,np.sin(ph/2)*.024)-.0062,abs(i.x-.003)-.044)
        G=low(*[np.hypot(r-R-.003,i.x-c)-w for c,w in((-.068,.0115),(-.045,.0070),(.050,.0070),(.074,.0100))]);se=np.maximum(np.hypot(i.x-.003,i.z)-.0300,abs(i.y-r1-.004)-.0095)-.003;pt=low(*[i.egg((.003+.0345*np.cos(t_),r1+.006,.0345*np.sin(t_)),(.0095,.0085,.0095)) for t_ in np.arange(8)*np.pi/4]);ge=i.egg((.003,r1+.014,0),(.0215,.0145,.0215))
        return [(b/K*.85,'g2'),(fl/K*.85,'en'),(low(low(G,rl,se)/K*.8,pt),'go'),(ge,'gem')]
    return s
@thing('armring',(-.050,-.125,-.120),(.050,.130,.120),1900,cell=.0118)
def armring(m,g=0xE83048,R=.082):
    m.update(go=GILT(),g2=GILD(),gem=gem(g))
    def s(i):
        r=np.hypot(i.y,i.z);b=np.maximum(abs(r-R)-.0060,abs(i.x)-.0190)-.002;G=low(*[np.hypot(r-R-.003,abs(i.x)-.0190)-.0080]);se=np.maximum(np.hypot(i.x,i.z)-.0270,abs(i.y-R-.004)-.0095)-.003;ge=i.egg((0,R+.013,0),(.0190,.0140,.0190));q=np.arctan2(i.z,i.y);t=q/.30;nl=np.where(abs(q)>.40,np.sqrt(((t-np.round(t))*.30*R)**2+i.x**2+(r-R-.0070)**2)-.0082,9.);return [(b/K*.85,'g2'),(low(G,se,nl)/K*.8,'go'),(ge,'gem')]
    return s
@thing('wishlamp',(-.150,-.105,-.080),(.190,.185,.080),4600,cell=.0112)
def wishlamp(m):
    """масляная лампа на цепочке: носик загнут, из него бирюзовый дымок"""
    m.update(go=GILT(),g2=GILD(),gem=gem(0xE83048),fl=bright(lambda p:mix(rgb(0xE8FFF6),rgb(0x18B8C8),sm(.02,.16,p[1]*K)[:,None]),.93))
    def s(i):
        b=turned(i,[-.092,-.086,-.072,-.058,-.030,.004,.026,.038],[.046,.050,.030,.036,.074,.070,.044,.030]);sp=i.horn([(.040,-.030,0),(.088,-.030,0),(.120,.000,0),(.150,.022,0)],[.034,.026,.016,.0130],12);sp=cut(sp,i.egg((.156,.030,0),(.0110,.0100,.0090)));ha=(np.hypot(np.hypot(i.x+.086,i.y+.018)-.036,i.z)-.0078)/K*.85;li=low(turned(i,[.034,.040,.056,.066],[.034,.040,.026,.010]),i.egg((0,.076,0),(.0130,.0150,.0130)))
        rm=low(i.torus(.037,.0380,.0066),i.torus(-.058,.0360,.0060),i.torus(-.013,.0760,.0060));ch=low(*[(np.hypot(np.hypot(i.y-.098-.020*k,(i.x if k%2 else i.z))-.0095,(i.z if k%2 else i.x))-.0036)/K*.8 for k in range(5)]);fl=i.horn([(.152,.026,0),(.160,.056,.004),(.146,.086,-.004),(.160,.122,.0)],[.0095,.0145,.0095,.0010],12)
        ge=low(*[i.egg((np.cos(t_)*.075,-.014,np.sin(t_)*.075),(.0095,.0120,.0095)) for t_ in np.arange(8)*np.pi/4+.39]);return [(low(b,sp),'go'),(low(ha,li,rm,ch),'g2'),(ge,'gem'),(fl,'fl')]
    return s
def djinn(r,h,P):
    k=1.13;e=eyes_at(r,tuple(h+np.array([.0500,.0140,.1190])*k),.0270*k,0xFFC22E,out=14,up=1,glow=.95,lid=0x5E3494,frown=20,open_=24,pupil=(8,18),white=0xFFF0B8);put(lay,r,'Head','djinnface',h,k);put(lay,r,'Maw','djinnjaw',h,k);put(lay,r,'Head','sultan',h+np.array([0,-.004,.0]),1.10,rx(-5))
    n=P('Neck');put(lay,r,'Chest','gorget',n+np.array([0,-.062,.006]),np.array([1.30,1.12,1.32]))
    for s,sd in((1,'.L'),(-1,'.R')):
        a,b,w=P('UpperArm'+sd),P('LowerArm'+sd),P('Wrist'+sd);put(lay,r,'LowerArm'+sd,'richcuff',b+(w-b)*.68,1.16,side(s));put(lay,r,'UpperArm'+sd,'armring',a+(b-a)*.52,1.14,side(s))
    q=P('Hips');put(lay,r,'Hips','djinnsash',q+np.array([0,.112,-.006]),1.14,side(-1));put(lay,r,'Hips','wishlamp',q+np.array([-.196,-.080,.110]),.92,np.array([[.45,0,-.89],[0,1,0],[.89,0,.45]]));return e
def _sash():
    f,lo,hi,t,kw=GS.THINGS['sash'];THINGS['djinnsash']=(lambda m:f(m,(0xD8362E,0x7E141C),(0xFFCB52,0xB87420),(0x1FA39A,0x0E5E62)),lo,hi,t,kw)
_sash()
# ================================================================ страж гробницы: бинты, полосатый платок, ворот, хопеш, набедренник
LINEN=lambda a=0xDCC89A,b=0x9A8058:Mat(lambda p:mix(rgb(b),rgb(a),(.40*(.5+.5*np.sin(p[1]*150+3*np.sin(p[0]*4))*np.sin(np.arctan2(p[0],p[2])*60))+.60*sm(.28,.66,fbm(p[0]*6,p[1]*9,p[2]*6,3)))[:,None]),shine=.10,edge=.6)
WITHER=lambda:hidemat(0x5E4838,0x2A1E1A,0x8A6E52,0x3A2A22,(((.050,.012,.120),.050,.9,0x14100E),),0.,7.)
def swathe(x,y,z,L,h0=.0050):
    """бинты внахлёст: каждый следующий лежит поверх, край чуть загнут. L = [(наклон вбок, наклон вперёд, высота, полуширина)]; отдаёт толщину"""
    h=np.zeros_like(x)
    for k,(a,b,o,w) in enumerate(L): s_=(y-o-a*x-b*z+.0035*np.sin(x*31+k*2.1)+.0025*np.sin(z*37+k))/w;on=abs(s_)<1;h=np.where(on,h0*(.75+.42*(k%4))+.0045*np.clip(1-abs(s_)**6,0,1)+.0014*abs(s_)**3,h)
    return h
FACEW=((.10,.10,.150,.024),(-.16,.05,.128,.022),(.22,-.10,.100,.023),(-.10,.12,.076,.021),(.13,.02,.054,.0125),(-.16,.04,-.018,.0175),(.20,-.06,-.040,.0190),(-.30,.10,.088,.0170))
def grim_(i): return -.074+1.4*i.x**2
@thing('mummyface',(-.150,-.100,-.175),(.150,.205,.200),5600,cell=.0104)
def mummyface(m):
    """голова в бинтах: в прорехе иссохшая кожа, провалы глаз, нос до кости, верхние зубы"""
    m.update(li=LINEN(),sk=WITHER(),tooth=Mat(cloudy(0xE8D8A8,0xAE9460,20.),shine=.5),vo=Mat(0x0E0A0A,shine=.05))
    def s(i):
        X=i.x;x=abs(X);y,z=i.y,i.z;d=blend(i.egg((0,.036,-.014),(.120,.140,.134)),i.egg((0,-.054,.046),(.086,.062,.086)),.055);d=blend(d,i.egg((.074,-.022,.078),(.030,.020,.034),True),.026);d=blend(d,i.horn([(0,.042,.120),(.044,.046,.128),(.092,.052,.094)],[.014,.0195,.010],10,True),.014)
        no=i.horn([(0,.040,.122),(0,.008,.146),(0,-.014,.154)],[.0110,.0125,.0100],8);d=blend(d,no,.012);sk=cut(d,i.egg((.0490,.010,.136),(.0330,.0220,.0360),True),.010);sk=cut(sk,i.egg((.0085,-.024,.152),(.0055,.0085,.0090),True),.003);vo=i.egg((.049,.010,.098),(.030,.020,.020),True)
        sl=np.where(z>.03,abs(y-.013-.05*X)-.0265-.006*np.sin(X*52),.05);h=swathe(X,y,z,FACEW);h=np.where(sl<0,0,h);w=np.where(h>0,(d*K-h)/K,.05);w=np.maximum(w,-sl/K*.8);tear=np.sqrt(((X+.066)/.024)**2+((y+.034)/.016)**2)-1;w=np.maximum(w,np.where(z>0,-tear*.016/K,-1.));tr2=np.sqrt(((X-.052)/.026)**2+((y-.112)/.012)**2)-1;w=np.maximum(w,np.where(z>0,-tr2*.012/K,-1.))
        cu=np.maximum(np.where(z>0,(grim_(i)-y)/K,-1.),(-.092-y)/K);sk=np.maximum(sk,cu);w=np.maximum(w,cu-.004/K)
        te=low(*[blend(i.egg((a_,-.070-.10*0,q),(.0095,.0165,.0085)),i.egg((a_,-.058,q-.003),(.0075,.010,.0075)),.01) for a_,q in((-.056,.100),(-.037,.116),(-.018,.125),(.002,.128),(.022,.124),(.041,.114),(.059,.098))]);tl=i.horn([(-.118,.052,-.020),(-.140,.010,-.034),(-.132,-.045,-.028),(-.146,-.092,-.040)],[.010,.0130,.0115,.0030],10)
        return [(sk,'sk'),(low(w,tl),'li'),(te,'tooth'),(vo,'vo')]
    return s
@thing('mummyjaw',(-.120,-.260,-.050),(.120,-.030,.190),3200,cell=.0104)
def mummyjaw(m):
    m.update(li=LINEN(),sk=WITHER(),tooth=Mat(cloudy(0xE8D8A8,0xAE9460,20.),shine=.5))
    def s(i):
        d=blend(i.egg((0,-.100,.048),(.080,.036,.080)),i.egg((0,-.116,.096),(.036,.026,.030)),.03);d=np.maximum(d,(i.y-grim_(i)+.006)/K);d=cut(d,i.egg((0,-.084,.054),(.058,.018,.060)));h=swathe(i.x,i.y,i.z,((.16,.05,-.128,.020),(-.20,.10,-.104,.016)));w=np.where(h>0,(d*K-h)/K,.05);w=np.maximum(w,(i.y+.086+.02*i.x)/K)
        te=low(*[i.egg((a_,-.086,q),(.0085,.0145,.0080)) for a_,q in((-.044,.098),(-.026,.112),(-.008,.118),(.030,.110),(.047,.096))]);tl=i.horn([(.030,-.124,.092),(.052,-.158,.112),(.044,-.200,.108),(.060,-.244,.120)],[.0095,.0125,.0110,.0030],10);return [(d,'sk'),(low(w,tl),'li'),(te,'tooth')]
    return s
@thing('tombcloth',(-.265,-.36,-.260),(.265,.265,.230),9400,cell=.0142)
def tombcloth(m):
    """полосатый платок: крылья у щёк, концы на груди, хвост на спине; надо лбом золотой обруч, бирюза в оправе и два завитка"""
    A,B,C,D_=rgb(0x2C7ED0),rgb(0x123E84),rgb(0xFFC94E),rgb(0xB47020)
    def ph(p): return (p[1]*K+.42*abs(p[0]*K)-.10*np.clip(-p[2]*K,0,.2))/.046
    st=lambda p:sm(-.25,.25,np.sin(ph(p)*2*np.pi));m.update(cl=Mat(lambda p:(lambda n,q:mix(mix(D_,C,n),mix(B,A,n),q))(sm(.25,.65,fbm(p[0]*5,p[1]*5,p[2]*5,3))[:,None],st(p)[:,None]),shine=.45,edge=.7),go=GILT(),g2=GILD(),gem=gem(0x18C8BC),re=gem(0xE83048))
    W=([-.36,-.20,-.10,-.02,.05,.11,.16,.20,.225],[.150,.190,.224,.232,.206,.168,.130,.080,.004]);D=([-.36,-.10,-.02,.05,.11,.16,.20,.225],[.085,.100,.128,.150,.150,.128,.082,.004])
    def s(i):
        x,y,z=abs(i.x),i.y,i.z;w=np.interp(y,*W);d_=np.interp(y,*D);zc=-.040-.02*sm(.02,-.10,y);q=np.sqrt((x/w)**2+((z-zc)/d_)**2)+1e-6;d=(q-1)*np.minimum(w,d_)*np.interp(q,[.6,1.,1.6],[1.,1.,1.15]);d=np.maximum(np.maximum(d,-.115-y-.05*(z<-.05)),y-.226)*.85;P_=(i.p[0],i.p[1],i.p[2]);rel=.0055*(st(P_)-.5)
        op=np.where(y>.0,np.hypot(x/.122,y/.094)-1,x/.122-1)*.10;op=np.where(z>-.030,op,.3);d=np.maximum(d-rel,-op)
        t=np.clip((-y-.06)/.27,0,1);lx=.150-.020*t;lz=.052+.105*np.sin(t*np.pi*.55);la=np.maximum(np.maximum(abs(x-lx)-.046+.006*t,abs(z-lz)-.0120-rel*.8),np.maximum(-.325-y,y+.045))*.75-.003;ed=np.maximum(abs(y+.322)-.0105,np.maximum(abs(x-lx)-.044,abs(z-lz)-.0150))-.003
        t2=np.clip((-y-.05)/.28,0,1);bk=np.maximum(np.sqrt((x/(.150*(1-t2)**.8+.040))**2+((z+.150+.030*t2)/.042)**2)-1,-9)*.040;bk=np.maximum(bk-rel,np.maximum(-.335-y,y+.02))*.8;rg=np.maximum(np.sqrt((x/.050)**2+((z+.180)/.050)**2)-1,-9)*.048;rg=np.maximum(rg,abs(y+.322)-.0135)*.85
        rim=np.maximum(np.hypot(op-.0045,np.clip(d_-9,0,1)+np.maximum(d-.002,0))-.0100,-(z+.005));rim=np.where(y>-.115,rim,9.)
        a=np.arctan2(i.x,z+.030);fr=np.maximum(abs(np.hypot(x/1.0,(z+.030)/1.12)-.150)-.0110,abs(y-.090-.010*np.cos(a))-.0175)-.003;fr=np.maximum(fr,-z-.012);tk=np.round(a/.16)*.16;bd=np.where(abs(a)>.22,np.sqrt(((a-tk)*.150)**2+(y-.090-.010*np.cos(a))**2+(np.hypot(x,(z+.030)/1.12)-.164)**2)-.0085,9.);bd=np.where(z>.0,bd,9.)
        c=(0,.118,.150);se=(np.maximum(np.hypot(i.x*1.15,(y-c[1])*.85)-.0360,abs(z-c[2])-.0100)-.003)/K*.85;ge=i.egg((0,c[1]+.001,c[2]+.011),(.0215,.0300,.0150));vo=low(*[i.horn([(.014,.150,.150),(.036,.176,.150),(.066,.170,.140),(.070,.142,.140),(.050,.138,.146)],[.0105,.0100,.0090,.0075,.0060],14,True),i.horn([(0,.150,.148),(0,.184,.146),(0,.214,.138)],[.0150,.0110,.0012],8)])
        return [(low(d,la,bk)/K,'cl'),(low(ed,rg)/K*.9,'g2'),(low(rim,fr)/K*.8,'g2'),(low(low(se,vo),bd/K*.8),'go'),(ge,'gem')]
    return s
def _curve():
    P=[(.0,.10),(.0,.26),(.030,.36),(.105,.46),(.140,.58),(.110,.72),(.030,.82)];q=sweep([(a/.45,(b-.48)/.45) for a,b in P],[.024/.45,.026/.45,.036/.45,.050/.45,.056/.45,.044/.45,.0],70);c=np.array(P);return Shape(q,R=1.3),c
@thing('khopesh',(-.085,-.20,-.060),(.245,.88,.060),4800,cell=.0118)
def khopesh(m):
    """серповидный меч: золочёное лезвие с заточкой по внешней дуге, бирюзовые насечки, обмотанная рукоять"""
    m.update(bl=brass(0xF2C868,0xB07A34),ed=Mat(0xFFF4D0,metal=True,rise=hammered(.8),rough=.2),go=GILT(),g2=GILD(),gem=gem(0x18C8BC),wr=wrap(0x2C6CB0,0x122E5A,11.,1.));S,c=_curve();A=sweep([(a/.45,(b-.48)/.45) for a,b in c],[1e-3]*7,60);n=len(A)//2;ax=A[:n]*.45;ax[:,1]+=.48
    g=[ax[int(n*t)] for t in(.40,.52,.64,.76)]
    def s(i):
        x,y,z=i.x,i.y,abs(i.z);e=S(x/.45,(y-.48)/.45)*.45;th=np.minimum(.0165,.0025+np.clip(-e,0,1)*.62);b=np.maximum(e,z-th)*.85;u=np.min([np.hypot(x-p[0],y-p[1]) for p in ax[::4]],0);out=sm(-.05,.10,(x-.02)*1.+(y-.60)*.1);in_=np.maximum(np.maximum(e,-e-.0165),z-th-.0014)*.85;in_=np.where((y>.33)&(x>np.interp(y,ax[:,1],ax[:,0])),in_,9.);gr=np.maximum(abs(u-.0)-.0060,abs(z-.0165)-.0040)-.0012;gr=np.where((y>.16)&(y<.70),gr,9.)
        ge=low(*[i.egg((p[0],p[1],0),(.0135,.0135,.0225)) for p in g]);sh=i.rod((0,-.125,0),(0,.085,0),.0205,.0215);gu=low(turned(i,[.082,.090,.116,.128],[.026,.050,.050,.028]),turned(i,[.128,.136,.158,.168],[.030,.036,.034,.024]));pm=low(turned(i,[-.176,-.166,-.142,-.128],[.012,.034,.036,.022]),i.torus(-.128,.0230,.0075));pg=i.egg((0,-.182,0),(.0190,.0150,.0190));bo=i.egg((0,.103,0),(.022,.0140,.0560))
        return [(b/K,'bl'),(in_/K,'ed'),(low(low(gu,pm),gr/K*.8),'go'),(low(ge,pg,bo),'gem'),(sh,'wr')]
    return s
@thing('tombbelt',(-.235,-.56,-.200),(.235,.075,.245),6600,cell=.0142)
def tombbelt(m,R=.176,zk=.86):
    """пояс в три ряда и жёсткий передник: золотая рама, бирюзовые и красные плашки, внизу зубцы"""
    m.update(go=GILT(),g2=GILD(),bl=Mat(cloudy(0x2C7ED0,0x123E84,6.),shine=.6,edge=.8),tl=Mat(cloudy(0x2ABCAE,0x0E6C70,7.),shine=.8,edge=.8),re=Mat(cloudy(0xD8443A,0x861C22,7.),shine=.8,edge=.8),gem=gem(0x18C8BC))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z/zk);r=np.hypot(x,z/zk)-R;b=np.maximum(abs(r)-.0075,abs(y)-.0420)-.002;G=[np.hypot(r-.003,abs(y)-.0420)-.0085];st=.262;t=a/st;da=(t-np.round(t))*st*R;pl=np.maximum(np.maximum(abs(da)-.0165,abs(y)-.0240),abs(r-.006)-.0060)-.0025
        zf=R*zk+.014+.055*np.clip(-y/.5,0,1)**1.5;W=.066+.040*np.clip(-y/.5,0,1);zg=-.470-.028*abs(((x/.0424)%1)-.5)*2;e=np.maximum(abs(x)-W,np.maximum(zg-y,y+.030));ap=np.maximum(e,abs(z-zf)-.0085)-.0015;fr=np.maximum(np.maximum(e,-e-.0145),abs(z-zf)-.0135)-.0015;yy=(-y-.075)/.076;k=np.floor(yy);v=(yy-k-.5)*.076;n=np.round(x/(W*.56));u=x-np.clip(n,-1,1)*W*.56;c=np.maximum(np.maximum(abs(u)-W*.56*.5+.0055,abs(v)-.0300),abs(z-zf-.0085)-.0050)-.002;c=np.where((k>=0)&(k<5),c,9.);odd=((k+np.clip(n,-1,1))%2)==0
        q=np.hypot(x,(y-.004)*.92);zc=R*zk;se=np.maximum(q-.0500,abs(z-zc-.008)-.0120)-.003;pt=low(*[i.egg((.0555*np.cos(t_),.004+.0600*np.sin(t_),zc+.010),(.0125,.0125,.0110)) for t_ in np.arange(12)*np.pi/6]);ge=i.egg((0,.004,zc+.021),(.0360,.0385,.0200))
        return [(b/K*.85,'g2'),(np.where(abs(a)>.32,pl,9.)/K*.85,'tl'),(ap/K*.75,'bl'),(low(low(low(*G),fr,se)/K*.75,pt),'go'),(np.where(odd,c,9.)/K*.75,'tl'),(np.where(odd,9.,c)/K*.75,'re'),(ge,'gem')]
    return s
def tomb(r,h,R_,P):
    """R_ — (хват, древко, вбок, кость) правой руки"""
    k=1.12;e=eyes_at(r,tuple(h+np.array([.0490,.0110,.1060])*k),.0225*k,0x2CF0D8,out=12,up=0,glow=1.,lid=0x3A2C24,frown=16,open_=30,under=30,pupil=(4,4),white=0x9CFFF0);put(lay,r,'Head','mummyface',h,k);put(lay,r,'Maw','mummyjaw',h,k);put(lay,r,'Head','tombcloth',h+np.array([0,.004,.0]),1.10)
    n=P('Neck');put(lay,r,'Chest','gorget',n+np.array([0,-.062,.004]),np.array([1.34,1.14,1.36]),None,((0x2C7ED0,0x123E84),(0xD8443A,0x861C22),(0x2C7ED0,0x123E84)),(18,22,26))
    for s,sd in((1,'.L'),(-1,'.R')):
        a,b,w=P('UpperArm'+sd),P('LowerArm'+sd),P('Wrist'+sd);put(lay,r,'LowerArm'+sd,'richcuff',b+(w-b)*.66,1.16,side(s),(0x2C7ED0,0x123E84),0x18C8BC);put(lay,r,'UpperArm'+sd,'armring',a+(b-a)*.50,1.14,side(s),0x18C8BC)
    put(lay,r,'Hips','tombbelt',P('Hips')+np.array([0,.092,-.006]),np.array([1.16,1.10,1.20]));g,z,x,bn=R_;put(lay,r,bn,'khopesh',g,1.12,np.stack([x,z,np.array([0,1.,0])],1));return e
# ================================================================ кактусник: живой кактус отлит целиком, вес точек делится между костями по месту
def cactusman(r):
    """отдаёт (отливки, мягкие части): тело с руками и ногами, лицо, цветы, лепёшки с плодами, иглы"""
    import veins as VN
    from veins import Pipe,cactmat,blossom,WOOL,MAGE,SUNE
    from critters import big
    from cacti import spine
    T=Pipe([(0,.235,0),(0,.32,0),(0,.48,0),(0,.70,0),(0,.92,0),(0,1.10,0),(0,1.25,0),(0,1.35,0),(0,1.395,0)],[.120,.225,.288,.300,.292,.280,.226,.135,.012],11);AL={};LG={}
    for s,sd in((1,'.L'),(-1,'.R')):
        AL[sd]=Pipe([(s*.20,.850,0),(s*.36,.815,0),(s*.50,.800,.012),(s*.592,.868,.026),(s*.615,1.03,.035),(s*.610,1.17,.040),(s*.604,1.245,.040),(s*.602,1.270,.040)],[.084,.104,.118,.124,.122,.104,.064,.010],7);LG[sd]=Pipe([(s*.110,.40,0),(s*.135,.27,0),(s*.152,.15,.008),(s*.156,.055,.014)],[.100,.112,.104,.092],7)
    MO=lambda x:.915+1.7*x**2+.018*np.sin(x*9)        # линия рта: ухмылка, один угол выше
    G0,G1,G2=rgb(0x1E6840),rgb(0x5CC860),rgb(0xD8F88A);FA=lambda p:sm(1.12,.72,np.sqrt((p[0]/.235)**2+((p[1]-1.02)/.245)**2))*sm(.02,.10,p[2])
    def col(p):
        # цвет ближней трубы, на лице рёбра сглажены
        D=[P.uv(p) for P in(T,AL['.L'],AL['.R'],LG['.L'],LG['.R'])];e=np.stack([d-R for d,R,l,a in D]);w=e.argmin(0);c=np.stack([np.abs(np.cos(a*P.n/2)) for (d,R,l,a),P in zip(D,(T,AL['.L'],AL['.R'],LG['.L'],LG['.R']))])[w,np.arange(len(w))];f=np.where(w==0,FA(p),0);c=c*(1-f)+.90*f;n=fbm(p[0]*8,p[1]*8,p[2]*8,3);o=mix(mix(G0,G1,sm(.05,.55,c)[:,None]),G2,(sm(.62,1.,c)*.80)[:,None])*(.80+.40*n)[:,None]
        ck=f*sm(.075,.02,np.hypot(np.abs(p[0])-.135,p[1]-1.005));o=mix(o,rgb(0xE88A6A),(ck*.45)[:,None]);so=f*sm(.075,.03,np.hypot((np.abs(p[0])-.104)*.9,p[1]-1.098));return mix(o,rgb(0x1E5A34),(so*.6)[:,None])
    def body(p):
        q=T(p);f=FA(p);d=q[0];dd,R,l,a=T.uv(p);sm_=(dd-R*.955)*.9;d=d*(1-f)+sm_*f;wo=np.where(f>.25,.05,q[1]);X=(np.abs(p[0]),p[1],p[2])
        # лицо: надбровья, нос-шишка, щёки, губа; глазницы и рот вырезаны
        d=blend(d,horn(X,[(0,1.122,.300),(.050,1.140,.310),(.125,1.188,.286),(.205,1.262,.205)],[.022,.040,.036,.008],12),.022);d=blend(d,egg(p,(0,1.010,.312),(.044,.050,.050)),.030);d=blend(d,egg(X,(.138,.985,.232),(.060,.044,.050)),.04)
        d=cut(d,egg(X,(.106,1.090,.300),(.062,.036,.055)));d=blend(d,horn(X,[(.050,1.046,.300),(.108,1.036,.288),(.166,1.064,.236)],[.006,.0150,.006],8),.012);mo=p[1]-MO(p[0]);gap=np.where(p[2]>.06,np.maximum(np.abs(mo+.030)-.034*np.clip(1-(p[0]/.176)**2,0,1)**.5,np.abs(p[0])-.176),.3);lp=np.where(p[2]>.06,np.sqrt(np.maximum(np.abs(gap-.012)-.004,0)**2+np.maximum(d-.004,0)**2)-.0145,.3);d=blend(d,lp,.012)
        cav=np.maximum(gap,.165-p[2]);d=cut(d,cav)
        A=[AL[s_](p) for s_ in('.L','.R')];L=[LG[s_](p) for s_ in('.L','.R')]
        for g in A+L: d=blend(d,g[0],.040);wo=np.minimum(wo,g[1])
        ro=[]
        for s in(1,-1):
            for k,(an,l_) in enumerate(((8,.20),(50,.17),(-34,.17),(98,.15),(-84,.14),(150,.15),(-140,.15))): t=np.radians(an*s);u=(np.sin(t),np.cos(t));w=.018*(1 if k%2 else -1);ro.append(horn(p,[(s*.156+u[0]*.03,.085,.014+u[1]*.03),(s*.156+u[0]*(.05+l_*.35)+u[1]*w,.055,.014+u[1]*(.05+l_*.35)-u[0]*w),(s*.156+u[0]*(.05+l_*.72)-u[1]*w,.022,.014+u[1]*(.05+l_*.72)+u[0]*w),(s*.156+u[0]*(.05+l_),.004,.014+u[1]*(.05+l_))],[.050,.036,.022,.004],8))
        rt=np.maximum(low(*ro),-p[1]-.004);inn=np.where(p[2]>.0,np.maximum(np.maximum(dd-R*.62,gap-.03),.10-p[2]),.3)
        te=[]
        for x,l_,w in((-.128,.030,.0150),(-.092,.036,.0165),(-.054,.030,.0155),(-.018,.034,.0160),(.020,.030,.0155),(.057,.038,.0165),(.095,.030,.0155),(.130,.030,.0145)): z=.283-1.7*x*x;y=MO(x)+.004;te.append(horn(p,[(x,y,z),(x,y-l_*.6,z+.004),(x*1.01,y-l_,z)],[w,w*.80,.0025],5))
        for x,l_,w in((-.110,.028,.0140),(-.074,.034,.0155),(-.036,.028,.0145),(.002,.032,.0150),(.039,.028,.0145),(.077,.036,.0155),(.113,.026,.0140)): z=.281-1.7*x*x;y=MO(x)-.066*np.clip(1-(x/.176)**2,0,1)**.5+.006;te.append(horn(p,[(x,y,z),(x,y+l_*.6,z+.004),(x*1.01,y+l_,z)],[w,w*.80,.0025],5))
        to=egg(p,(0,MO(0)-.056,.215),(.095,.026,.070));return [(d,'gr'),(wo,'wo'),(rt,'rt'),(inn,'in'),(low(*te),'te'),(to,'to')]
    m=big(r,'Body',body,dict(gr=Mat(col,shine=.4,edge=.5),wo=WOOL,rt=Mat(cloudy(0x9A6A44,0x5A3A24,8.),shine=.2,edge=.6,rise=lambda p:.010*np.sin(p[1]*90+p[0]*40)),te=VN.glowing(Mat(cloudy(0xFFF6D4,0xEBD29A,30.),shine=.5,edge=.4),.45),to=Mat(0xD85870,shine=.7),**{'in':Mat(0x4A1024,shine=.2)}),(-.79,-.03,-.36),(.79,1.44,.40),13500,.0135,even=.93)
    o=[];g=np.random.default_rng(4);hd=lambda q:'Body' if q[1]<.76 else 'Head'
    # иглы: на лице их нет
    TH=[]
    for j in range(T.n):
        for k in range(1,99):
            l=T.st*(.5*(j%2))+k*T.st
            if l>T.L[-1]-.05: break
            i=min(np.searchsorted(T.L,l),len(T.X)-1);a=j*6.2832/T.n;d=T.U[i]*np.cos(a)+T.W[i]*np.sin(a);ee=np.cross(T.T[i],d);q=T.X[i]+d*T.R[i]*.98
            if q[2]>.05 and abs(q[0])<.235 and .80<q[1]<1.265: continue
            for u,v_ in((-.6,-.05),(.6,-.05),(0,.62)): TH.append(spine(q,q+un(d+ee*u+T.T[i]*v_)*.085*g.uniform(.75,1.2),.0092,r,hd(q)))
    for sd in('.L','.R'): P=AL[sd];TH+=P.thorns(g,r,lambda q,sd=sd:('Arm' if abs(q[0])<.54 and q[1]<.90 else 'Fore')+sd,.078,.10);TH+=LG[sd].thorns(g,r,'Leg'+sd,.055,.05)
    for s in(1,-1):                      # колючие брови
        for k in range(5): u=k/4;q=np.array([s*(.030+.150*u),1.158+.088*u*u+.010*u,.312-.082*u*u]);TH.append(spine(q,q+un([s*(.10+.45*u),1.,.35])*.078,.0105,r,'Head'))
    # лепёшки опунции с плодами и цветы
    C=[]
    def pad(c,rot,rx_,ry,bn,fr,seed):
        R_=RF.rz(rot[1])@RF.rx(rot[0]);c=np.array(c,float);c0=c+R_@np.array([0,ry*.88,0]);f=lambda p:tuple(np.einsum('ij,i...->j...',R_,np.stack([p[0]-c0[0],p[1]-c0[1],p[2]-c0[2]])).astype(F));fu=[(np.radians((k-(fr-1)/2)*40)) for k in range(fr)]
        def sc(p):
            q=f(p);b=egg(q,(0,0,0),(rx_,ry,.038));gx=np.round(q[0]/.050+.5*(np.round(q[1]/.046)%2));gy=np.round(q[1]/.046);wo=np.sqrt((q[0]-(gx-.5*(gy%2))*.050)**2+(q[1]-gy*.046)**2+(b)**2)-.0095;wo=np.where(np.hypot(q[0]/rx_,q[1]/ry)<.86,wo,.05);fr_=low(*[egg(q,(np.sin(t)*rx_*1.10,np.cos(t)*ry*1.14,0),(.028,.036,.027)) for t in fu]);tp=low(*[np.sqrt((q[0]-np.sin(t)*rx_*1.28)**2+(q[1]-np.cos(t)*ry*1.33)**2+q[2]**2)-.0135 for t in fu]);return [(b,'gr'),(wo,'wo'),(fr_,'fr'),(tp,'tp')]
        lo=c0-1.45*max(rx_,ry)-.01;hi=c0+1.45*max(rx_,ry)+.01;C.append(big(r,bn,sc,dict(gr=Mat(lambda p:mix(rgb(0x3E9A4E),rgb(0xB8E672),sm(-.6,.9,f(p)[1]/ry)[:,None])*(.85+.3*fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None],shine=.4,edge=.7),wo=WOOL,fr=Mat(cloudy(0xF04A5E,0xA81E48,9.),shine=.65,edge=.6),tp=Mat(0xFFC24A,shine=.4)),lo,hi,560,.0120))
    pad((.235,1.170,-.075),(-8,-40),.105,.135,'Head',3,1);pad((.318,1.345,-.100),(-6,-12),.076,.100,'Head',2,2);pad((-.240,1.130,-.085),(-12,46),.092,.120,'Head',3,3);pad((-.095,1.335,-.115),(-26,18),.080,.110,'Head',3,4)
    for i,(c,ax,k,bn,co) in enumerate((((.045,1.378,.030),(.12,1,.30),.190,'Head',MAGE),((-.120,1.330,.090),(-.55,1,.55),.140,'Head',SUNE),((.165,1.300,.075),(.75,.9,.50),.120,'Head',MAGE),((.603,1.262,.04),(.1,1,.15),.125,'Fore.L',MAGE),((-.603,1.262,.04),(-.1,1,.15),.110,'Fore.R',SUNE))): C.append(blossom(r,bn,c,ax,k,co,i+3,420 if k>.13 else 320))
    ey=eyes_at(r,(.106,1.086,.262),.0530,0xFFD23A,out=18,up=3,glow=.6,lid=0x2A7040,frown=24,open_=26,pupil=(12,24),white=0xFFF4D0);import colossi;R=colossi.pour([m]+C);m=R[0]
    v=m.v;p=tuple(v.T.astype(F));ix=r.i;e=np.stack([P.uv(p)[0]-P.uv(p)[1] for P in(T,AL['.L'],AL['.R'],LG['.L'],LG['.R'])]);W=np.zeros((len(v),len(r.names)));q=np.clip((v[:,1]-.68)/.17,0,1);W[:,ix('Body')]=1-q;W[:,ix('Head')]=q
    for k,(P,A_) in enumerate(((AL['.L'],('Arm.L','Fore.L')),(AL['.R'],('Arm.R','Fore.R')))): t=np.where(np.abs(v[:,0])>.20,sm(-.030,.045,e[0]-np.maximum(e[k+1],0)),0)*(np.sign(v[:,0])==(1 if k==0 else -1));l=P.uv(p)[2]/P.L[-1];g=sm(.36,.52,l);W*=(1-t)[:,None];W[:,ix(A_[0])]+=t*(1-g);W[:,ix(A_[1])]+=t*g
    for k,sd in((3,'.L'),(4,'.R')): t=sm(.36,.24,v[:,1])*(np.sign(v[:,0]+1e-9)==(1 if k==3 else -1));W*=(1-t)[:,None];W[:,ix('Leg'+sd)]+=t
    mo=v[:,1]-MO(v[:,0]);jw=sm(-.022,-.040,mo)*sm(.735,.815,v[:,1])*sm(.02,.14,v[:,2])*sm(.225,.165,np.abs(v[:,0]));W*=(1-jw)[:,None];W[:,ix('Maw')]+=jw;m.w=W/W.sum(1,keepdims=True)
    return R,TH+ey
