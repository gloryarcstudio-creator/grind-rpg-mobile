"""Морок вблизи: бараний череп с витыми рогами, капюшон с венцом, ворот из рёбер, наплечники-черепа, грудная клетка с пойманной душой,
пояс с книгой и склянками, рукава, посох с душой в костяных рогах. Всё описано формулами и отлито; мантия и плащ сшиты в dead.py."""
from colossi import *
from tyrants import mirror,ringon,g_
from kiln import _spline
from scipy.spatial.transform import Rotation as Rot
V3=lambda *a:np.array(a,float)
X_=lambda p:(np.abs(p[0]),p[1],p[2])
def ramp(L):
    t0=[a for a,_ in L];C=np.array([rgb(c) for _,c in L]);return lambda t:np.stack([np.interp(t,t0,C[:,i]) for i in range(3)],-1).astype(F)
SOUL=ramp([(0,0x24C46E),(.35,0x54F894),(.70,0xB4FFC0),(1,0xF8FFF4)]);HORN=ramp([(0,0x231712),(.35,0x4C3426),(.70,0x84664C),(1,0xD6C6A4)])
def soul(at,k,lit=.95):
    """живой огонь души: в сердцевине почти белый, к краям густо-зелёный"""
    m=Mat(lambda p:SOUL(np.clip(1.05-ball(p,at,0)/k+.55*(fbm(p[0]*14,p[1]*14,p[2]*14,2)-.5),0,1)),shine=.1,edge=0.);m.lit=lit;return m
def bone(stain=(),k=1.,s=1.,pal=(0xA88A62,0xE6D4AC,0xFBF2DA),pits=()):
    """старая кость: светлая на буграх, бурая в низинах, зеленоватый отсвет у глаз. stain — [(точка, радиус)] отсветов"""
    def c(p):
        n=fbm(p[0]*9*s,p[1]*9*s,p[2]*9*s,3);f=fbm(p[0]*38*s,p[1]*26*s,p[2]*38*s,2);t=np.clip(.62+1.1*(n-.5)+.55*(f-.5),0,1);a=mix(mix(rgb(pal[0]),rgb(pal[1]),sm(.10,.55,t)[:,None]),rgb(pal[2]),sm(.50,.95,t)[:,None])*k
        for q,r in stain: a=mix(a,rgb(0x6CF09A if pal!=ASH else 0x2A9C58),(.55*sm(r,r*.3,ball((np.abs(p[0]),p[1],p[2]),q,0)))[:,None])
        for q,r in pits: a=mix(a,rgb(0x06140C),(.92*sm(r,r*.68,ball((np.abs(p[0]),p[1],p[2]),q,0)))[:,None])          # внутри глазниц темно
        return a
    return Mat(c,shine=.42,edge=.7,rise=lambda p:.004*fbm(p[0]*30*s,p[1]*30*s,p[2]*30*s,2))
ASH=(0x857460,0xBDAE94,0xDDD2BA)          # кость Морока по портрету: серее и суше, чем у остальных
def relic(stain=(),k=1.,s=1.,pits=()): return bone(stain,k,s,ASH,pits)
FIRE=ramp([(0,0x013A1A),(.30,0x047A36),(.60,0x10C458),(.85,0x50F090),(1,0xC8FFD4)])
def blaze(at,k,lit=.80):
    """огонь в глазницах: белый в самой глубине, изумрудный в языках, тёмный на концах"""
    m=Mat(lambda p:FIRE(np.clip(1.10-ball(X_(p),at,0)/k+.40*(fbm(p[0]*18,p[1]*12,p[2]*18,2)-.5),0,1)),shine=.1,edge=0.);m.lit=lit;return m
CLOTH=Mat(cloudy(0x3E1C5E,0x24103C,5),shine=.12,edge=.5);DEEP=Mat(cloudy(0x2A1446,0x170B28,6),shine=.12,edge=.5);LILAC=Mat(cloudy(0x54287E,0x341656,5),shine=.12,edge=.55);VOID_=Mat(0x0E0A18,shine=.05,edge=0.);LEA=Mat(cloudy(0x5A3828,0x33201A,14),shine=.4,edge=.7,rise=lambda p:.006*fbm(p[0]*40,p[1]*40,p[2]*40,2))
OLDGOLD=Mat(lambda p:mix(rgb(0x94602A),rgb(0x573412),sm(.42,.70,fbm(p[0]*16,p[1]*16,p[2]*16,3))[:,None]),metal=True,rise=hammered(.8),rough=.25)
def line(d,x,y,P,r):
    """нить по поверхности кости: ломаная в плане, лежит там, где кость"""
    e=np.full_like(d,9.)
    for a,b in zip(P[:-1],P[1:]): ax,ay=a;bx,by=b;ex,ey=bx-ax,by-ay;t=np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey),0,1);e=np.minimum(e,np.hypot(x-ax-ex*t,y-ay-ey*t))
    return np.hypot(d-.001,e)-r
def groove(d,x,y,P,w=.0045,h=.010):
    """трещина: ломаная в плане, вдавленная в кость"""
    e=np.full_like(d,9.)
    for a,b in zip(P[:-1],P[1:]):
        ax,ay=a;bx,by=b;ex,ey=bx-ax,by-ay;t=np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey),0,1);e=np.minimum(e,np.hypot(x-ax-ex*t,y-ay-ey*t))
    return d+h*g_(e,w)
def hornt(q,P,R,n=26):
    """рог и доля пути по нему: (расстояние, t)"""
    P=np.array(P,float);u=np.linspace(0,1,len(P));t=np.linspace(0,1,n);X=[_spline(u,P[:,i],t) for i in range(3)];r=_spline(u,np.array(R,float),t);D=np.full(q[0].shape,9.,F);T=np.zeros(q[0].shape,F)
    for i in range(n-1):
        a=[X[k][i] for k in range(3)];e=[X[k][i+1]-X[k][i] for k in range(3)];L=sum(v*v for v in e);s=np.clip(sum((q[k]-F(a[k]))*F(e[k]) for k in range(3))/F(L),0,1);d=np.sqrt(sum((q[k]-F(a[k])-F(e[k])*s)**2 for k in range(3)))-(r[i]+(r[i+1]-r[i])*s);w=d<D;D=np.where(w,d,D);T=np.where(w,(i+s)/(n-1),T)
    return D.astype(F),T.astype(F)
def put(H,bn,f,m,place,lo,hi,tris,cell,colour=.04,**k): JOBS.append(((H,bn,f,m,place,np.array(lo,float),np.array(hi,float),tris,cell,colour),dict(dict(bury=.02,even=.88,tone=.22,ao=.85),**k)));return len(JOBS)-1
# ---------------------------------------------------------------- человеческий череп для наплечников, пряжки и посоха
EYE=(.047,.008,.106)
def skull(p,cracks=(),jaw=True,flames=True):
    q=X_(p);x,y,z=q;d=blend(egg(q,(0,.046,-.020),(.128,.122,.142)),egg(q,(0,.058,.050),(.101,.082,.086)),.04);d=blend(d,egg(q,(0,-.044,.078),(.068,.058,.060)),.035);d=blend(d,horn(q,[(.008,.030,.146),(.050,.050,.138),(.098,.044,.092)],[.016,.021,.011],8),.014);d=blend(d,horn(q,[(.056,-.032,.114),(.096,-.028,.082),(.124,-.008,.008)],[.020,.018,.012],8),.012)
    d=smax(d,-egg(q,(.148,.022,.055),(.026,.042,.048)),.02);d=smax(d,-egg((x*.97-y*.22,y*.97+x*.22,z),(.044,.017,.142),(.036,.030,.060)),.008);d=smax(d,-egg((x-.012+.10*(y+.02),y,z),(0,-.036,.150),(.0115,.024,.040)),.004)
    for P in cracks: d=groove(d,p[0]+9*(z<.0),y,P)
    T=np.linspace(-1.05,1.05,8);te=low(*[egg(p,(np.sin(a)*.061,-.090+.004*abs(a),.074+np.cos(a)*.056),(.0098,.0190,.0095)) for a in T]);o=[(d,'bo')]
    vo=egg(q,(0,-.060,.052),(.056,.050,.058));eb=ball(q,(EYE[0],EYE[1],EYE[2]-.006),.0185)
    if jaw:
        j=horn(q,[(.092,-.034,-.004),(.090,-.086,.018),(.070,-.124,.066),(.036,-.138,.112),(0,-.142,.124)],[.013,.018,.019,.021,.023],14);te=low(te,*[egg(p,(np.sin(a)*.057,-.117+.003*abs(a),.070+np.cos(a)*.052),(.0090,.0170,.0090)) for a in np.linspace(-.9,.9,7)]);d=np.minimum(d,j);o=[(d,'bo')]
    fl=[egg((x,y-.16*(x-.047),z),(.047,.011,.110),(.0185,.0145,.016)) if flames else eb];return o+[(te,'to'),(vo,'vo'),(low(*fl),'so')]
def skullmats(k=1.): return dict(bo=relic([(EYE,.072)],k,pits=[((.046,.012,.104),.046)]),to=Mat(cloudy(0xF6E9C6,0xCDB182,40),shine=.5,edge=.5),vo=VOID_,so=blaze((.047,.012,.126),.052),go=OLDGOLD,sp=Mat(lambda p:HORN(np.clip((p[1]-.10)/.20+.25*(fbm(p[0]*30,p[1]*12,p[2]*30,2)-.5),0,1)),shine=.5,edge=.5),pl=Mat(cloudy(0x5A3A8C,0x34205A,10),shine=.6,edge=.8),cl=CLOTH)
# ---------------------------------------------------------------- бараний череп
KM=1.42          # во столько раз череп крупнее чертежа
def ram(H,h):
    c0=np.array(h)+[0,0,.035];o=[];PL=(np.eye(3)*KM,c0);N=N_([.62,.12,.78]);C=V3(.070,.046,.172)
    ph=np.radians(np.linspace(152,-178,12));rr=np.linspace(.150,.088,12);HP=[(.215+rr[i]*np.cos(a),.108+rr[i]*np.sin(a),np.interp(i/11,[0,.35,.7,1],[.030,-.070,.020,.165])) for i,a in enumerate(ph)];HP=[(.055,.120,.050)]+HP;HR=[.052,.060,.063,.062,.060,.057,.054,.049,.043,.036,.027,.016,.003]
    cr=[[(.046,.150),(.036,.128),(.020,.108),(.024,.086)],[(.036,.128),(.058,.116)],[(-.050,.030),(-.032,-.012),(-.044,-.050),(-.030,-.082)],[(.030,-.024),(.018,-.062),(.026,-.090)],[(-.070,.140),(-.052,.120),(-.058,.098)]]
    def f(p):
        q=X_(p);x,y,z=q;d=blend(egg(q,(0,.086,.085),(.110,.094,.102)),rod((x,y,z),(0,.055,.130),(0,-.152,.234),.080,.043),.045);d=blend(d,rod(q,(0,.104,.176),(0,-.085,.262),.032,.017),.026);d=blend(d,egg(q,(0,-.170,.240),(.052,.036,.046)),.022)
        v=[x-F(C[0]),y-F(C[1]),z-F(C[2])];l=sum(v[i]*F(N[i]) for i in range(3));R=np.sqrt(np.maximum(sum(a*a for a in v)-l*l,0));d=blend(d,np.hypot(R-.044,l+.004)-.0155,.012);d=smax(d,-np.maximum(R-.039,-l-.066),.006);d=blend(d,horn(q,[(.108,.030,.100),(.106,-.004,.132),(.088,-.038,.160),(.058,-.064,.192)],[.016,.021,.018,.010],10),.010)
        d=smax(d,-egg((x-.10*(y+.12),y,z),(.0175,-.118,.288),(.0125,.046,.034)),.005);d=smax(d,-egg(q,(.074,-.070,.196),(.022,.054,.030)),.014);d=d-.006*np.sin(y*150+x*40)*g_(x,.030)*sm(-.02,-.09,y)*(z>.2)*.6
        for P in cr: d=groove(d,p[0]+9*(z<.03),y,P,.0042,.011)
        te=low(*[egg(q,(.034+.026*t,-.196+.084*t,.262-.082*t),(.0105,.0185,.0115)) for t in np.linspace(0,1,6)],*[egg(q,(a,-.206,.274),(.0098,.0200,.0095)) for a in(.011,)]);eb=ball(q,tuple(C-N*.030),.023);wv=.012*(fbm(x*24,y*15,z*24,2)-.5);fl=f2=eb=egg((x,y-.10*(x-C[0]),z),tuple(C-N*.018),(.023,.018,.020))          # сами языки рисуют частицы игры (Fx.Gaze)
        gs=egg(q,(0,.128,.192),(.0165,.0225,.0150));gr=np.hypot(np.hypot(x/.0225,(y-.128)/.0290)*.026-.026,(z-.186))-.0072;gl=np.where(z>.05,low(line(d,x,y,[(0,.072),(.022,.098)],.0072),line(d,x,y,[(0,.034),(.019,.057)],.0068),line(d,x,y,[(0,.000),(.015,.020)],.0062),line(d,x,y,[(.010,.156),(.036,.170),(.064,.160),(.080,.140)],.0076),line(d,x,y,[(.022,.128),(.040,.112),(.040,.090)],.0066)),9.)
        return [(d,'bo'),(te,'to'),(low(eb,fl,f2),'so'),(gs,'ge'),(low(gr,gl),'go'),(egg(q,(0,-.110,.150),(.034,.070,.060)),'vo')]
    m=skullmats();m.update(bo=relic([(tuple(C),.100)],pits=[(tuple(C-N*.034),.052)]),so=blaze(tuple(C-N*.000),.066),ge=glowgem(0x0E7A46,0x4CF08C,0xF0FFF2,.6))
    o.append(put(H,'Head',f,m,PL,(-.23,-.25,-.04),(.23,.21,.34),4100,.0092,.04))
    def g(p):
        q=X_(p);d,t=hornt(q,HP,HR,30);d=d-(.0085*np.abs(np.sin(t**.9*46))**1.2-.003)*(1-sm(.72,.92,t));return [(d,'ho'),(low(*[ringon(q,HP,HR,a,.006,.0120,2.6) for a in(.165,.785)]),'go')]
    def hc(p): d,t=hornt(X_(p),HP,HR,30);w=np.abs(np.sin(t**.9*46))**1.2;return HORN(np.clip(.16+.30*t+.52*sm(.775,.80,t)+.20*(w-.5)*(1-sm(.75,.95,t))+.30*(fbm(p[0]*40,p[1]*40,p[2]*40,2)-.5),0,1))
    o.append(put(H,'Head',g,dict(ho=Mat(hc,shine=.5,edge=.5),go=OLDGOLD),PL,(-.45,-.12,-.18),(.45,.36,.25),3500,.0115,.05))
    def j(p):
        q=X_(p);d=horn(q,[(.090,.020,.050),(.072,-.070,.092),(.044,-.150,.158),(.022,-.214,.216)],[.018,.024,.022,.022],12);d=blend(d,egg(q,(0,-.224,.226),(.040,.022,.034)),.02);te=low(*[egg(q,(.030+.022*t,-.196+.070*t,.226-.072*t),(.0090,.0165,.0100)) for t in np.linspace(0,1,5)],egg(q,(.010,-.200,.248),(.0085,.0190,.0085)));return [(d,'bo'),(te,'to')]
    o.append(put(H,'Maw',j,dict(bo=relic((),.82),to=m['to']),PL,(-.14,-.27,.0),(.14,.06,.29),1100,.0092,.04));return o
def hood(H,h):
    h=np.array(h,float);PL=(np.eye(3),h);rimz=lambda y:.128-.20*y+.10*np.maximum(-y-.05,0)
    def shell(q,g=0.):
        x,y,z=q;a=np.arctan2(x,y+.02);fo=.0085*np.sin(a*10+2.6*np.sin(a*3+1.)+z*9)*sm(-.26,.02,z);d=egg(q,(0,.040,-.050),(.232,.262,.262));d=blend(d,horn(q,[(0,.200,-.09),(0,.300,-.17),(0,.330,-.27),(0,.285,-.37)],[.120,.085,.045,.012],10),.09);d=blend(d,egg(q,(0,-.190,-.055),(.200,.110,.170)),.07);return d-fo+g
    PL=(np.eye(3)*1.14,h+np.array([0,.012,-.010]))          # капюшон вместе с черепом
    def f(q):
        d=shell(q);x,y,z=q;e=(z-rimz(y))*.97;sh=np.maximum(np.maximum(d,-d-.024),e);sh=np.maximum(sh,-.245-y+.10*np.abs(x));rm=np.maximum(np.hypot(d+.010,e-.004)-.0175,-.235-y);r2=np.maximum(np.hypot(d-.003,e+.052)-.0095,-.235-y);vo=np.maximum(d+.030,e+.085);S=[];B=[]
        for a,l,r in((0,.200,.030),(.40,.150,.026),(.78,.105,.022)):
            b=V3(np.sin(a)*.196,.040+np.cos(a)*.236,0);b[2]=rimz(b[1])-.020;u=V3(np.sin(a),np.cos(a),0);S.append(horn(X_(q),[tuple(b-u*.02),tuple(b+u*l*.45+[0,0,.012]),tuple(b+u*l*.80+[0,0,-.012]),tuple(b+u*l+[0,0,-.055])],[r,r*.86,r*.50,.002],8));B+=[(b+u*.010,r)]
        go=low(*[np.maximum(ball(X_(q),tuple(b),r+.007),-9) for b,r in B]);return [(sh,'cl'),(vo,'vo'),(low(rm,r2,go),'go'),(low(*S),'bo')]
    cl=Mat(lambda p:mix(rgb(0x46226E),rgb(0x1E0D32),sm(.006,-.008,.0085*np.sin(np.arctan2(p[0],p[1]+.02)*10+2.6*np.sin(np.arctan2(p[0],p[1]+.02)*3+1.)+p[2]*9))[:,None])*(.85+.3*fbm(p[0]*6,p[1]*6,p[2]*6,2))[:,None],shine=.12,edge=.5)
    return [put(H,'Head',f,dict(cl=cl,vo=VOID_,go=OLDGOLD,bo=Mat(lambda p:HORN(np.clip(.55+(np.hypot(p[0],p[1]-.04)-.26)/.18,0,1)),shine=.5,edge=.5)),PL,(-.34,-.31,-.46),(.34,.52,.24),3600,.0130,.05)]
def collar(H,c):
    c=np.array(c,float);k=c+[0,.175,-.004]
    def f(p):
        x,y,z=[p[i]-F(k[i]) for i in range(3)];a=np.arctan2(x,z);r=np.hypot(x/1.12,z);fo=.010*np.sin(a*9+y*30)+.008*np.sin(a*5-y*44);y1=y+.055*g_(a,.7)-.02;d=np.hypot((r-.172)*.85,y1*1.0)-.064-fo;d=blend(d,np.hypot((r-.215)*.8,y1+.070)-.046-fo*.8,.03);S=[];B=[]
        for i,b in enumerate(np.linspace(0,2.15,6)):
            l=.36-.030*i;u=V3(np.sin(b)*.62,1.,-np.cos(b)*.50);u/=np.linalg.norm(u);b0=V3(np.sin(b)*.215,.010,-np.cos(b)*.190);S.append(horn((np.abs(x),y,z),[tuple(b0-u*.03),tuple(b0+u*l*.45+[np.sin(b)*.030,0,-np.cos(b)*.030]),tuple(b0+u*l*.8+[np.sin(b)*.020,0,-np.cos(b)*.012]),tuple(b0+u*l+[-np.sin(b)*.01,.02,np.cos(b)*.025])],[.030,.026,.017,.002],9));B.append(np.maximum(ball((np.abs(x),y,z),tuple(b0+u*.012),.041),-9))
        ba=np.maximum(np.hypot((r-.236)*.9,(y+.004))-.017,np.abs(a)*0-(np.abs(a)-1.0)*.2);return [(d,'cl'),(low(*S),'bo'),(low(ba,*B),'go')]
    bm=Mat(lambda p:HORN(np.clip(.98-(p[1]-k[1])/.42+.3*(fbm(p[0]*30,p[1]*12,p[2]*30,2)-.5),0,1)),shine=.5,edge=.5);return [shoot(H,'Chest',f,dict(cl=LILAC,bo=bm,go=OLDGOLD),k+[-.44,-.18,-.44],k+[.44,.44,.34],3300,.0135,colour=.045,bury=.02)]
def ribs(H,c):
    c=np.array(c,float);so=V3(0,-.045,.150)
    def f(p):
        q=(np.abs(p[0]-F(c[0])),p[1]-F(c[1]),p[2]-F(c[2]));x,y,z=q;L=[]
        for i in range(4): yy=.080-.074*i;w=.178-.017*i;L.append(horn(q,[(w*.94,yy+.045,.000),(w*1.05,yy+.020,.090),(w*.80,yy-.010,.180),(w*.36,yy-.030-.010*i,.222),(.022,yy-.026-.012*i,.226)],[.012,.0195,.0215,.0185,.013],12))
        st=horn(q,[(0,.105,.206),(0,.040,.232),(0,-.060,.240),(0,-.160,.232),(0,-.235,.212),(0,-.300,.196)],[.020,.032,.025,.025,.017,.003],14);st=st-.004*np.sin(y*85);k=low(*L)-.004*fbm(x*26,y*26,z*26,2);fl=low(egg(q,(0,-.050,.140),(.110,.135,.052)),horn(q,[(.045,.02,.150),(.075,.10,.160),(.060,.165,.150)],[.045,.028,.002],6),horn(q,[(.0,.03,.155),(.012,.12,.170),(.0,.20,.165)],[.045,.028,.002],6),horn(q,[(.050,-.14,.150),(.070,-.22,.160),(.045,-.30,.165)],[.040,.024,.002],6))-.018*(fbm(x*16,y*16,z*16,2)-.5)
        ge=egg(q,(0,.040,.246),(.036,.044,.028));bz=np.hypot(np.hypot(x/.042,(y-.040)/.051)*.046-.046,z-.236)-.0120;cn=low(*[ring((x-F(.066+.034*i),y-F(.062+.020*i),z-F(.206-.019*i)),(0,0,0),.0170,.0050,2 if i%2 else 1) for i in range(5)]);return [(low(k,st),'bo'),(fl,'so'),(ge,'ge'),(low(bz,cn),'go')]
    m=dict(bo=relic([((0,c[1]-.05,c[2]+.15),.16)]),so=soul(tuple(c+so),.17),ge=glowgem(0x4A1A8C,0xA45CF0,0xF6E6FF,.35),go=OLDGOLD);return [shoot(H,'Chest',f,m,c+[-.23,-.35,-.05],c+[.23,.23,.29],3400,.0110,colour=.04,bury=.02)]
def pauldron(H,a):
    c=np.array(a,float)+[.080,.130,.045];A=Rot.from_euler('xyz',(6,36,-14),degrees=True).as_matrix()*1.32
    cr=[[(.052,.150),(.040,.118),(.056,.092),(.044,.070)],[(.040,.118),(.018,.104)],[(-.090,.110),(-.066,.092),(-.070,.066)]]
    def f(p):
        o=skull(p,cr,jaw=True);x,y,z=p;q=(x,y+.150,z+.075);s=egg(q,(0,0,0),(.190,.105,.165));pl=np.maximum(np.maximum(s,-s-.018),-(q[1]+.026)+.018*np.sin(np.arctan2(x,z)*9));pl=np.maximum(pl,np.where(True,q[1]-.040,-9));rm=np.hypot(s+.004,q[1]+.026-.018*np.sin(np.arctan2(x,z)*9))-.0115;rm2=np.hypot(s+.004,q[1]-.040)-.0095
        S=[];B=[]
        for b0,u,l,r in(((-.070,.128,.010),(-.45,1,-.12),.150,.026),((.0,.158,-.010),(.0,1,-.22),.215,.030),((.074,.128,.0),(.50,1,-.15),.175,.027),((.0,.120,-.110),(.05,.75,-.8),.150,.026)):
            b0=V3(*b0);u=N_(u);S.append(horn(p,[tuple(b0-u*.03),tuple(b0+u*l*.5+[0,0,.012]),tuple(b0+u*l+[0,0,-.030])],[r,r*.72,.002],8));B.append(np.maximum(ball(p,tuple(b0+u*.008),r+.010),-9))
        bd=np.hypot(o[0][0]-.003,(y-.094-.05*np.maximum(z,0))*.62)-.0125;return o+[(pl,'pl'),(low(rm,rm2,bd,*B),'go'),(low(*S),'sp')]
    return [('Shoulder',put(H,'Shoulder.L',f,skullmats(),(A,c),(-.24,-.27,-.24),(.24,.40,.21),4300,.0100,.045,ao=.9))]
def sleeve(H,e,w):
    e,w=np.array(e,float),np.array(w,float);A_,B_=e+[-.055,0,0],e+(w-e)*.86
    def f(p):
        R,t,L,_=tube_at(A_,B_,0,0,p);u=t/L;v=p[1]-A_[1];zz=p[2]-A_[2]-(B_[2]-A_[2])*u;a=np.arctan2(zz,v);r=np.interp(u,[0,.35,.7,1.],[.070,.088,.128,.178])+.012*np.sin(a*7+1.)*sm(.2,1,u);le=L*(1+.045*np.sin(a*5+.6));d=R-r;sh=np.maximum(np.maximum(d,-d-.018),np.maximum(-t,t-le));rm=np.hypot(d+.008,t-le+.004)-.0165;r2=np.hypot(d-.003,t-le+.050)-.0098;cu=np.maximum(np.maximum(np.abs(R-.066)-.018,t-L*.16),-t-.02);br=np.maximum(R-.060-.010*np.abs(np.sin(t*70)),np.maximum(L*1.00-t,t-L*1.16));gr=low(*[np.hypot(R-.062,t-L*q)-.0125 for q in(1.0,1.16)])
        return [(sh,'cl'),(np.maximum(d+.020,t-L*.72),'vo'),(low(rm,r2,gr),'go'),(cu,'li'),(br,'bo')]
    return [('LowerArm',shoot(H,'LowerArm.L',f,dict(cl=CLOTH,vo=VOID_,go=OLDGOLD,li=LILAC,bo=relic()),np.minimum(A_,w)-[.04,.24,.24],np.maximum(A_,w)+[.05,.24,.24],2200,.0125,colour=.04,bury=.02))]
def belt(H,c,y0):
    c=np.array(c,float);o=[];k=V3(0,y0,-.008)
    def f(p):
        x,y,z=[p[i]-F(k[i]) for i in range(3)];r=np.hypot(x/1.13,z);d=(r-.176);y1=y+.030*g_(np.arctan2(x,z),.8);b=plate(np.abs(y1)-.044,d-.006,.018,.010);e=np.hypot(d-.014,np.abs(y1)-.044)-.0105;a=np.arctan2(x,z);i=np.round(a/.349);st=egg((x-np.sin(i*.349)*.225,y1,z-np.cos(i*.349)*.200),(0,0,0),(.016,.016,.016));sw=[]
        for s in():          # цепочки прятались под тканью
            P=[(s*.075,-.035,.200),(s*.120,-.100,.205),(s*.175,-.105,.180),(s*.212,-.040,.110)];
            for (a1,b1) in zip(P[:-1],P[1:]):
                a1,b1=V3(*a1),V3(*b1);n=3
                for q in range(n): c1=a1+(b1-a1)*(q+.5)/n;sw.append(ring((x-F(c1[0]),y-F(c1[1]),z-F(c1[2])),(0,0,0),.0165,.0052,(2,1)[q%2]))
        return [(b,'le'),(low(e,st,*sw),'go')]
    o.append(shoot(H,'Hips',f,dict(le=LEA,go=OLDGOLD),k+[-.27,-.16,-.25],k+[.27,.10,.27],2200,.0105,colour=.035))
    def g(p): o_=skull(p,(),True,False);bz=np.hypot(np.hypot(p[0]/.150,(p[1]+.020)/.170)*.158-.158,p[2]-.010)-.024;return o_+[(bz,'go')]
    o.append(put(H,'Hips',g,skullmats(),(np.eye(3)*.60,k+[0,-.030,.196]),(-.20,-.22,-.08),(.20,.18,.18),1700,.0120,.045))
    # книга в окованном переплёте и склянки
    bc=c+[.292,-.110,.085];Rb=Rot.from_euler('xyz',(0,68,6),degrees=True).as_matrix()
    def bk(p):
        x,y,z=p;cv=low(box(p,(0,0,.030),(.082,.112,.0085),.006),box(p,(0,0,-.030),(.082,.112,.0085),.006),np.maximum(rod(p,(-.080,-.106,0),(-.080,.106,0),.036),x+.060));pg=box(p,(.004,0,0),(.070,.100,.026),.004)-.0018*np.sin(z*620);cn=low(*[box((np.abs(x),np.abs(y),np.abs(z)),(.070,.098,.031),(.020,.022,.012),.006)],box((x,np.abs(y),z),(.080,.050,0),(.010,.012,.044),.004),*[np.hypot(np.hypot(x+.080,z)-.037,np.abs(y)-q)-.006 for q in(.030,.075)]);sg=np.maximum(np.hypot(np.hypot(x-.006,y)-.034,np.abs(z)-.040)-.006,-9);ge=egg((x,y,np.abs(z)),(.006,0,.038),(.018,.024,.012));return [(cv,'co'),(pg,'pg'),(low(cn,sg),'go'),(ge,'ge')]
    o.append(put(H,'Hips',bk,dict(co=Mat(cloudy(0x7A2A36,0x4A1822,16),shine=.4,edge=.8),pg=Mat(cloudy(0xF2E4C0,0xCDB484,60),shine=.1),go=OLDGOLD,ge=glowgem(0x0E7A46,0x4CF08C,0xF0FFF2,.5)),(Rb,bc),(-.13,-.13,-.06),(.11,.13,.06),1500,.0085,.05))
    def vi(p):
        q=[p[0]+F(-c[0]+.276),p[1]-F(c[1]),p[2]-F(c[2])];o_=[]
        gl=[];ck=[];rg=[]
        for zz,yy,s in((.020,-.090,1.),(.100,-.075,.82)):
            u=((q[0])/s,(q[1]-yy)/s,(q[2]-zz)/s);gl.append(blend(egg(u,(0,-.040,0),(.040,.046,.040)),rod(u,(0,-.02,0),(0,.030,0),.018),.02)*s);ck.append(np.maximum(np.hypot(u[0],u[2])-.017,np.abs(u[1]-.040)-.016)*s);rg.append((np.hypot(np.hypot(u[0],u[2])-.018,u[1]-.024)-.0065)*s);rg.append((np.hypot(np.hypot(u[0],u[2])-.040,u[1]+.040)-.0045)*s)
        return [(low(*gl),'gl'),(low(*ck),'ck'),(low(*rg),'go')]
    gm=glowgem(0x0E7A46,0x4CF08C,0xF0FFF2,.65);o.append(shoot(H,'Hips',vi,dict(gl=gm,ck=Mat(0x9A6A42,shine=.1),go=OLDGOLD),c+[-.335,-.20,-.05],c+[-.215,.0,.16],700,.0080,colour=.04));return o
def staff(H,grip):
    g0,z,x,bn=grip;A=np.stack([x,z,np.cross(x,z)],1);o=[];T0=.86
    HL=[(.012,T0-.02,0),(.100,T0+.040,0),(.196,T0+.150,0),(.222,T0+.290,0),(.170,T0+.430,0),(.070,T0+.540,0)];HR=[.040,.050,.046,.038,.026,.003]
    def f(p):
        x_,y,z_=p;bx=.012*np.sin(y*3.6);bz_=.010*np.sin(y*4.7+1.);X,Z=x_-bx*(1-sm(.6,.84,y)),z_-bz_*(1-sm(.6,.84,y));r=np.hypot(X,Z);a=np.arctan2(Z,X);R0=np.interp(y,[-1.0,-.5,.0,.6,.86],[.022,.026,.028,.030,.040]);wd=np.maximum(r-R0-.0065*np.cos(2*(a-8.5*y))-.0045*fbm(X*40,y*7,Z*40,2),np.maximum(-1.0-y,y-T0-.02));wr=np.maximum(r-.0375-.0035*np.abs(np.sin(y*85+a*.5)),np.abs(y)-.135)
        go=low(*[np.maximum(r-rr,np.abs(y-c)-hh)-.003 for c,rr,hh in((-.150,.044,.010),(.150,.044,.010),(.42,.044,.008),(.46,.040,.004),(T0-.12,.050,.010),(T0-.02,.056,.012),(-.92,.038,.010))]);sp=horn((X,y,Z),[(0,-.96,0),(0,-1.06,0),(0,-1.19,0)],[.034,.024,.002],7)
        q=X_(p);d,t=hornt(q,HL,HR,22);d=d-(.0060*np.abs(np.sin(t*30))**1.2-.002)*(1-sm(.70,.90,t));pr=low(horn(q,[(.176,T0+.115,0),(.262,T0+.130,0),(.318,T0+.200,0)],[.030,.021,.002],7),horn(q,[(.215,T0+.250,0),(.285,T0+.290,0),(.320,T0+.375,0)],[.026,.017,.002],7));gh=low(ringon(q,HL,HR,.30,.004,.0105,1.5),ringon(q,HL,HR,.62,.004,.0095,1.5))
        th=horn(X_(p),[(.03,.60,0),(.085,.56,.01),(.120,.48,.0),(.110,.40,-.01)],[.014,.013,.009,.001],8);return [(low(wd),'wo'),(wr,'le'),(low(go,gh),'go'),(low(d,pr),'ho'),(sp,'sp'),(th,'wo2')]
    def hc(p): d,t=hornt(X_(p),HL,HR,22);w=np.abs(np.sin(t*30))**1.2;return ramp([(0,0x7A6248),(.5,0xD8C49A),(1,0xFFF6DE)])(np.clip(.12+.9*t+.22*(w-.5)+.35*(fbm(p[0]*40,p[1]*40,p[2]*40,2)-.5),0,1))
    WO=Mat(lambda p:mix(rgb(0x2E211E),rgb(0x7A5A44),sm(.35,.70,fbm(p[0]*40,p[1]*7,p[2]*40,3))[:,None]),shine=.25,edge=.9);m=dict(wo=WO,wo2=WO,le=Mat(cloudy(0x5A2A86,0x331650,16),shine=.3,edge=.8),go=OLDGOLD,ho=Mat(hc,shine=.5,edge=.6),sp=Mat(lambda p:HORN(np.clip((-.96-p[1])/.2,0,1)),shine=.5))
    o.append(put(H,bn,f,m,(A,np.array(g0,float)),(-.36,-1.22,-.09),(.36,T0+.58,.09),3600,.0120,.05,up=(0,1,0)))
    ks=.50;ys=T0+.055
    def sk(p): q=(p[0]/ks,(p[1]-ys)/ks,np.abs(p[2])/ks);return [(d*ks,n) for d,n in skull(q,(),False,True)]
    M_=skullmats();wrap_=lambda mt:Mat(lambda p,c=mt.color:c((p[0]/ks,(p[1]-ys)/ks,np.abs(p[2])/ks)),shine=mt.shine,edge=mt.edge);sm_=dict(bo=wrap_(M_['bo']),to=wrap_(M_['to']),vo=VOID_,so=wrap_(M_['so']));sm_['so'].lit=.95
    o.append(put(H,bn,sk,sm_,(A,np.array(g0,float)),(-.085,ys-.07,-.085),(.085,ys+.10,.085),1300,.0062,.045))
    c=(0,T0+.270,0)
    def so(p):
        q=(p[0],p[1],p[2]);n=.022*(fbm(p[0]*13,p[1]*9,p[2]*13,2)-.5);d=ball(q,c,.078);L=[]
        for i in range(6): a=i*np.pi/3+.3;ca,sa=np.cos(a),np.sin(a);l=(.30,.20,.26,.18,.28,.22)[i];w=.6*(-1)**i;L.append(horn(q,[(ca*.035,c[1]-.02,sa*.035),(ca*.080,c[1]+l*.34,sa*.055),(ca*.050-sa*.03*w,c[1]+l*.72,sa*.040+ca*.03*w),(ca*.030+.03*w,c[1]+l*1.10,sa*.02)],[.052,.044,.024,.002],9))
        L.append(horn(q,[(0,c[1]+.02,0),(.022,c[1]+.18,.01),(-.020,c[1]+.32,0),(.012,c[1]+.46,0)],[.066,.054,.030,.002],10));d=blend(d,low(*L),.03)-n;return [(d,'so')]
    sm2=soul(c,.33);sm2.color=lambda p:SOUL(np.clip(1.12-np.maximum(p[1]-c[1],0)/.42-ball(p,c,0)/.45+.5*(fbm(p[0]*16,p[1]*10,p[2]*16,2)-.5),0,1));o.append(put(H,bn,so,dict(so=sm2),(A,np.array(g0,float)),(-.17,c[1]-.12,-.15),(.17,c[1]+.50,.15),1700,.0115,.09));return o
def necro(H,p,h,grip,y0=1.42):
    pair=pauldron(H,p('UpperArm.L'))+sleeve(H,p('LowerArm.L'),p('Wrist.L'));solo=ram(H,h)+hood(H,h)+collar(H,p('Chest'))+ribs(H,p('Chest'))+belt(H,p('Hips'),y0)+staff(H,grip);R=pour([i for _,i in pair]+solo);n=len(pair);return R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]
