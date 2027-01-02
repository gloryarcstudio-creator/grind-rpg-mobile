"""Гоблины песков: лица и всё, что на них надето, отлито формулами. Вещи набираются в очередь put(...) и льются разом pour(), как в ruffians.py.
Чертёж головы в долях головы: начало в её середине, y вверх, z вперёд; остальное в метрах от своей точки. Зовут его bandits.py и coursers.py."""
import numpy as np,forge
from kiln import *
from settlers import *
from settlers import THINGS,turned
import settlers as ST
from crowns import hornmat,bright
from sculpt import M,wrow
from hero_defs import V,hand
from fiend import eyes_at
from ruffians import rz,rx,black
def ry(a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
def cut(a,b,k=.0): return np.maximum(a,-b) if not k else -blend(-a,b,k)
SK=dict(main=0x8CC83A,dark=0x4E8628,light=0xC4E668,rosy=0xE8946A)
def skin(cols=None,face=True):
    c=dict(SK,**(cols or {}));A,B,L_,N=[rgb(c[k]) for k in('main','dark','light','rosy')]
    def col(p):
        x,y,z=abs(p[0])*K,p[1]*K,p[2]*K;n=fbm(p[0]*7,p[1]*7,p[2]*7,3);o=mix(mix(B,A,.42),A,sm(.28,.58,n)[:,None]);o=mix(o,L_,(.55*sm(.62,.82,fbm(p[0]*3+5,p[1]*3,p[2]*3,2)))[:,None])
        if face:
            o=mix(o,L_,(.55*np.exp(-((x-.066)/.032)**2-((y+.018)/.026)**2)*sm(.02,.08,z))[:,None]);o=mix(o,N,(.62*sm(.186,.226,z)*sm(.040,.015,x))[:,None]);o=mix(o,B*.62,(.80*np.exp(-((x-.052)/.036)**2-((y-.022)/.027)**2)*sm(.06,.10,z))[:,None])
            for a,b,r in((.095,.100,.012),(.060,.128,.009),(.112,.070,.008),(.030,.140,.010),(.108,-.010,.009)): o=mix(o,B*.8,(.75*sm(r,r*.55,np.hypot(x-a,y-b)))[:,None])
        return o
    return Mat(col,shine=.38,edge=.55,rise=lambda p:.0035*fbm(p[0]*20,p[1]*20,p[2]*20,2)+.0022*np.sin(p[0]*60+np.sin(p[1]*40))*np.sin(p[1]*60+np.sin(p[2]*50)))      # рельеф мелкий: крупный превращал кожу в мох
TOOTH=Mat(lambda p:mix(rgb(0xE8D09A),rgb(0xFFF8E4),sm(.2,.8,fbm(p[0]*20,p[1]*20,p[2]*20,2))[:,None]),shine=.6)
def grin(i): return -.082+3.0*i.x**2      # линия рта: уголки подняты
@thing('gobface',(-.175,-.10,-.175),(.175,.18,.27),4600,cell=.0095)
def gobface(m,cols=None):
    """череп, надбровья, крючковатый нос с бородавкой, скулы, мешки под глазами, верхняя губа и зубы вразнобой"""
    m.update(skin=skin(cols),lip=Mat(0x35461C,shine=.55),tooth=TOOTH,roof=Mat(0x6E2030,shine=.6),wart=Mat(0xA8663E,shine=.4))
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=i.egg((0,.036,-.012),(.132,.116,.138));d=blend(d,i.egg((.070,-.022,.072),(.046,.032,.044),True),.03);d=blend(d,i.egg((0,-.046,.060),(.084,.046,.086)),.03);d=blend(d,i.egg((.052,.112,.050),(.050,.036,.050),True),.03)
        d=blend(d,i.horn([(0,.046,.130),(.040,.058,.130),(.088,.088,.094),(.124,.106,.038)],[.016,.0225,.0195,.006],12,True),.012);d=d+.0060/K*np.exp(-(x/.005)**2)*sm(.030,.050,y)*sm(.10,.12,z)
        d=d-.0024/K*np.maximum(np.sin((y-.30*x)*260),-.3)*sm(.080,.092,y)*sm(.128,.110,y)*sm(.05,.09,z)
        no=i.horn([(0,.046,.112),(0,.026,.160),(0,-.004,.204),(0,-.044,.230),(0,-.070,.221)],[.017,.0215,.0245,.0225,.0105],14);no=blend(no,i.egg((.019,-.030,.188),(.0165,.0135,.0205),True),.010);no=no-.0020/K*np.maximum(np.sin(z*210),-.2)*sm(.150,.160,z)*sm(.190,.178,z);d=blend(d,no,.018);d=cut(d,i.egg((.0165,-.045,.196),(.0072,.0065,.0085),True))
        d=cut(d,i.horn([(.030,-.022,.164),(.053,-.040,.143),(.070,-.066,.110)],[.0022,.0046,.0025],8,True),.007)
        bag=i.horn([(.026,.000,.138),(.054,-.009,.136),(.085,.004,.104)],[.004,.0085,.004],8,True);d=blend(d,bag,.006);d=cut(d,i.egg((.0525,.022,.120),(.0350,.0270,.0400),True),.006)
        d=np.maximum(d,np.where(z>.0,(grin(i)-y)/K,-1.));d=np.maximum(d,(-.092-y)/K)
        lp=i.horn([(0,-.078,.147),(.030,-.075,.141),(.058,-.067,.115),(.080,-.056,.076),(.086,-.050,.055)],[.0058,.0072,.0072,.0062,.0030],14,True);rf=np.maximum(i.egg((0,-.076,.055),(.070,.012,.082)),(grin(i)+.001-y)/K)
        te=low(*[i.horn([(a,-.074,zz),(a+q*.4,-.074-l*.6,zz+.007),(a+q,-.074-l,zz+.004)],[r,r*.85,.0012],6) for a,zz,l,r,q in((-.052,.121,.024,.0085,-.004),(-.030,.139,.017,.0080,.003),(-.006,.146,.022,.0090,-.003),(.022,.142,.030,.0092,.004),(.045,.128,.016,.0080,.0))])
        wa=low(i.egg((.018,.016,.182),(.0078,.0078,.0078)),i.egg((-.074,-.030,.112),(.0066,.0066,.0066)),i.egg((-.062,.118,.092),(.0072,.0072,.0060)));return [(d,'skin'),(lp,'lip'),(te,'tooth'),(rf,'roof'),(wa,'wart')]
    return s
@thing('gobjaw',(-.10,-.155,-.04),(.10,-.025,.17),1900,cell=.0088)
def gobjaw(m,cols=None,goatee=False):
    """нижняя челюсть: острый подбородок, губа, два клыка торчат вверх, язык"""
    m.update(skin=skin(cols,False),lip=Mat(0x35461C,shine=.55),tooth=TOOTH,tongue=Mat(cloudy(0xD8606E,0x9A3444,9.),shine=.7),hair=Mat(cloudy(0x2E2A26,0x14110F,8.),shine=.4))
    def s(i):
        y,z=i.y,i.z;d=blend(i.egg((0,-.100,.048),(.080,.040,.090)),i.egg((0,-.120,.118),(.034,.026,.034)),.03);d=blend(d,i.egg((.056,-.084,.030),(.032,.030,.046),True),.02);d=np.maximum(d,(y-grin(i)+.004)/K);d=cut(d,i.egg((0,-.078,.060),(.052,.014,.062)))
        lp=i.horn([(0,-.090,.141),(.030,-.086,.135),(.057,-.077,.110),(.078,-.066,.072)],[.0060,.0068,.0062,.0030],12,True);te=low(*[i.horn([(a,-.092,zz),(a+q*.5,-.092+l*.55,zz+.012),(a+q,-.092+l,zz+.010)],[r,r*.86,.0012],7) for a,zz,l,r,q in((-.047,.122,.056,.0115,-.006),(.046,.123,.044,.0110,.005),(-.018,.138,.020,.0075,.0),(.014,.139,.015,.0070,.002))])
        to=blend(i.egg((0,-.090,.060),(.034,.0100,.064)),i.egg((0,-.088,.105),(.024,.008,.020)),.01);o=[(d,'skin'),(lp,'lip'),(te,'tooth'),(to,'tongue')]
        if goatee: o.append((low(*[i.horn([(a,-.128,.126),(a*1.3,-.150,.142),(a*1.1,-.152-l,.140)],[.0085,.0080,.0010],6) for a,l in((-.014,.014),(.0,.030),(.014,.010))]),'hair'))
        return o
    return s
B0,U0=np.array([.104,.036,-.006]),np.array([.240,.088,-.070]);EL=np.linalg.norm(U0);U0=U0/EL;N0=np.array([.42,-.10,1.]);N0-=U0*(N0@U0);N0/=np.linalg.norm(N0);V0=np.cross(N0,U0)
@thing('gobear',(.085,-.045,-.135),(.375,.185,.055),1500,cell=.0088)
def gobear(m,cols=None,ring=1,nick=True):
    """ухо: длинный лист раковиной, завёрнутый край, розовое нутро с хрящами, рваный край и кольцо"""
    m.update(skin=skin(cols,False),pink=Mat(lambda p:mix(rgb(0xD08A6A),rgb(0x8E4E40),sm(.3,.7,fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None]),shine=.3),gold=brass(0xFFD060,0xB8781E))
    def s(i):
        q=[i.x-B0[0],i.y-B0[1],i.z-B0[2]];u,b,c=[sum(q[k]*a[k] for k in range(3)) for a in(U0,V0,N0)];t=u/EL;tc=np.clip(t,0,1);w=.052*np.minimum(1,.62+tc*2.2)*np.maximum(1-tc**1.55,0)**.80+.0005;bc=.018*np.sin(tc*np.pi)-.020*tc**3;v=(b-bc)/w;cc=.020*np.minimum(v*v,1.6)*(1-tc)**.5-.010*np.sin(tc*np.pi*1.2)
        out=np.maximum(-u-.012,u-EL);sh=np.maximum(np.maximum(abs(c-cc)-.0072,abs(b-bc)-w),out)/K*.75;rim=np.maximum((np.sqrt(np.maximum(abs(b-bc)-w,-w)**2+(c-cc-.002)**2)-.0088*(1-.40*tc)),out)/K*.75;d=low(sh,rim)
        d=blend(d,i.egg(tuple(B0+U0*.010),(.026,.040,.020)),.02)
        if nick: d=np.maximum(d,-(np.hypot(u-.150,(b-bc)+w*1.02)-.013)/K);d=np.maximum(d,-(np.hypot(u-.205,(b-bc)+w*1.00)-.008)/K)
        pk=np.maximum(np.maximum(abs(c-cc-.0072)-.0030,abs(b-bc)-w*.76),np.maximum(-u+.030,u-EL*.86))/K*.75;rib=low(*[np.maximum((np.sqrt((b-bc-w*g)**2+(c-cc-.0085)**2)-.0058*(1-.6*tc)),np.maximum(.036-u,u-EL*.74))/K*.75 for g in(-.34,.10,.46)]);o=[(low(d,rib),'skin'),(pk,'pink')]
        if ring:
            G=[]
            for uu in(.118,.150)[:ring]:
                C=B0+U0*uu+V0*(-.034);G.append(np.hypot(np.hypot(sum((np.array([i.x-C[0],i.y-C[1]+.016,i.z-C[2]])[k])*U0[k] for k in range(3)),i.y-C[1]+.016)-.0165,sum((np.array([i.x-C[0],0*i.y,i.z-C[2]])[k])*N0[k] for k in range(3)))/K-.0042/K)
            o.append((low(*G),'gold'))
        return o
    return s
def face(r,h,k,cols=None,goatee=False,rings=(2,0)):
    """голова гоблина целиком: h — середина, k — размер. Глаза с веками ставятся сразу, остальное в очередь"""
    put(lay,r,'Head','gobface',h,k,None,cols);put(lay,r,'Maw','gobjaw',h,k,None,cols,goatee)
    for s,n in((1,rings[0]),(-1,rings[1])): put(lay,r,'Head','gobear',h,k,np.diag([s*1.,1,1]),cols,n,s<0)
    return eyes_at(r,tuple(h+V(.0525,.0225,.1135)*k),.0330*k,0xFFCB22,out=15,up=3,glow=.35,lid=0x5E8A2C,frown=17,open_=20,pupil=(10,24),white=0xE8D9A8)
# ================================================================ гоблин: котелок вместо шлема, ножи, мешок добычи, кушак
COP=lambda a=0xE0863A,b=0x8A4218:Mat(cloudy(a,b,5.),metal=True,shine=.8,rough=.34,rise=hammered(1.5),edge=.9)
@thing('pothelm',(-.20,.045,-.36),(.22,.40,.21),4800,cell=.0118,relief=())
def pothelm(m):
    """медный ковшик на голове: клёпаный обод, вмятина, железная заплата, ручка назад, пучок перьев и бирюзовая повязка"""
    m.update(cop=COP(),rim=brass(0xF2B24C,0x9A5E1C),iron=black(0x7E8898,0x4A5262),nail=brass(0xFFDC84,0xB07E2C),cl=cloth(0x35B6AC,0x146E6C,5.),f1=feather_mat(0xFF9A3C,0xD8441E),f2=feather_mat(0xFFC85A,0xE8742A))
    def s(i):
        D=turned(i,[.080,.090,.118,.156,.190,.212,.224],[.148,.1545,.1520,.1310,.0940,.0540,.0160]);D=cut(D,i.egg((-.128,.190,.060),(.050,.034,.050)),.02);a=np.arctan2(i.x,i.z);rm=low(i.torus(.086,.1560,.0095),i.collar(.112,.0100,.1575));nl=low(i.fold(13).egg((.1590,.112,0),(.0075,.0075,.0075)))
        P=np.maximum(D-.0045/K,np.maximum(abs(a-.72)*.13-.036,abs(i.y-.156)-.027)/K*.8);pn=low(*[np.maximum(D-.0100/K,(np.hypot((a-u)*.125,i.y-v)-.0068)/K*.8) for u in(.52,.92) for v in(.137,.175)])
        c,k=np.cos(np.radians(28)),np.sin(np.radians(28));zz=-(i.z*c+i.x*k);xx=i.x*c-i.z*k;hy=.100+.28*(zz-.15);hd=np.maximum(np.maximum(abs(xx)-.0165+.030*(zz-.15)**1*0,abs(i.y-hy)-.0055),np.maximum(.146-zz,zz-.325))/K*.85;hd=blend(hd,np.maximum(np.hypot(xx,zz-.318)-.0245,abs(i.y-hy)-.0055)/K*.8,.01);hd=np.maximum(hd,-(np.hypot(xx,zz-.320)-.0105)/K);hb=np.maximum(np.maximum(abs(xx)-.026,abs(i.y-.112)-.017),np.maximum(.146-zz,zz-.172))/K*.8
        kn=turned(i,[.216,.226,.238,.252,.262],[.0300,.0240,.0125,.0190,.0100]);f1=low(i.feather((0,.255,0),(-.42,.62,-.66),(0,.7,.7),.150,.026,.5,.0078),i.feather((0,.255,0),(.40,.66,-.62),(0,.7,.7),.135,.025,.5,.0078));f2=i.feather((0,.255,-.002),(-.02,.86,-.52),(0,.6,.8),.175,.029,.55,.0078)
        w=.0035*np.sin(a*9+i.y*160)+.0025*np.sin(a*4);bd=np.maximum(abs(np.hypot(i.x,i.z/1.03)-.1435-w)-.0105,abs(i.y-.066-.004*np.sin(a*2+1))-.0185)/K*.8;q=(-.060,.066,-.140);kt=low(i.egg(q,(.026,.022,.020)),*[i.feather((q[0],q[1]-.004,q[2]-.006),(x,-.74,-.66),(0,.6,-.8),L,.026,.4,.0050) for x,L in((-.50,.115),(-.02,.135))]) if False else i.egg(q,(.027,.023,.021))
        return [(D,'cop'),(low(rm,hb),'rim'),(low(nl,pn),'nail'),(low(P,hd),'iron'),(low(bd,kt),'cl'),(kn,'rim'),(f1,'f1'),(f2,'f2')]
    return s
@thing('ribbon',(-.13,-.30,-.24),(.13,.04,.05),1100,cell=.0110)
def ribbon(m,a=0x35B6AC,b=0x146E6C,L=(.21,.26)):
    """два конца повязки за затылком"""
    m.update(cl=cloth(a,b,5.),cr=cloth(0xF2E4C0,0xB8A070,5.))
    def s(i):
        o=[];c=[]
        for sg,l in((-1,L[0]),(1,L[1])):
            y=i.y;t=np.clip(-y/l,0,1);x0=sg*(.018+.030*t+.012*np.sin(t*7+sg));z0=-.010-.115*t+.045*t*t+.012*np.sin(t*8+sg*2);w=.016+.016*t;d=np.maximum(np.maximum(abs(i.x-x0)-w,abs(i.z-z0)-.0048),np.maximum(y,-y-l+.030*abs(i.x-x0)/w))/K*.62;o.append(np.maximum(d,-(abs(t-.86)-.030)*l/K));c.append(np.maximum(d-.0010/K,(abs(t-.86)-.030)*l/K))
        return [(low(*o),'cl'),(low(*c),'cr')]
    return s
@thing('gobknife',(-.05,-.10,-.05),(.16,.46,.05),1900,cell=.0092)
def gobknife(m,L=.40):
    """кривой нож: зазубренный обух, светлая заточка, обмотка, костяное навершие с кольцом"""
    m.update(st=Mat(cloudy(0xA8B4C6,0x6E7C92,5.),shine=.85,edge=.8,rise=hammered(1.3)),ed=Mat(0xF2F7FC,shine=.9),wrap=wrap(0x7A3E2A,0x38180E,11.,1.),gold=brass(0xE8A63C,0x94591A),bone=hornmat(0xB89A6A,0xE8D8B0,0xFFF6E0,lambda p:p[1]*1.,-.2,.0))
    def s(i):
        t=np.clip((i.y-.060)/(L-.060),0,1);xc=.105*t**1.9;w=.0265*(1+.35*np.sin(t*3.0))*np.maximum(1-t**3.2,0)**.7+.0008;v=i.x-xc;q=np.maximum(np.maximum(abs(v)-w,abs(i.z)-(.0062*(1-t*.5))*(1-.72*np.clip((v)/w,0,1))),np.maximum(.052-i.y,i.y-L))/K*.7
        for y0 in(.150,.205,.255): q=np.maximum(q,-(np.hypot(i.y-y0,v+w*1.02)-.0095)/K)
        ed=np.maximum(q-.0008/K,(w*.42-v)/K);st=np.maximum(q,-(w*.42-v)/K*-1.);gu=low(i.horn([(-.040,.040,0),(-.016,.052,0),(.018,.052,0),(.048,.066,0)],[.0055,.0105,.0105,.0050],10),i.egg((0,.052,0),(.017,.013,.017)));gr=i.rod((0,-.052,0),(0,.046,0),.0150,.0140);pm=low(i.egg((0,-.064,0),(.0185,.0165,.0185)),i.horn([(0,-.064,0),(-.010,-.082,0),(-.026,-.088,0)],[.012,.009,.001],6))
        return [(q,'st'),(ed,'ed'),(gu,'gold'),(gr,'wrap'),(pm,'bone')]
    return s
@thing('plunder',(-.36,-.33,-.36),(.36,.30,.20),6000,cell=.0150,relief=('sack',))
def plunder(m):
    """награбленное: мешок с заплатами на верёвке, скатанный ковёр с бахромой, подсвечник, кубок, половник, монеты; лямки через плечи"""
    m.update(sack=Mat(cloudy(0xD2AE76,0x8E6A3E,4.),shine=.1,edge=.5,rise=lambda p:.010*np.sin(p[0]*48)*np.sin(p[1]*48)+.016*fbm(p[0]*6,p[1]*6,p[2]*6,3)),pa=cloth(0xC2683A,0x7E3A1C,6.),pb=cloth(0x7E9450,0x4E6030,6.),th=Mat(0x4A2E1C,shine=.2),rope=wrap(0xB0502E,0x5E2212,12.,1.2),
        c0=cloth(0xF0E0B4,0xBCA470,6.),c1=cloth(0xCE4032,0x801C18,6.),c2=cloth(0xF0B040,0xA8701C,6.),c3=cloth(0x2FA8A0,0x14625E,6.),le=hide(0x7A4C2C,0x3E2414),gold=brass(0xFFCE58,0xB2741E),sil=Mat(cloudy(0xD6DEE8,0x8A96A8,5.),metal=True,rough=.3),wax=Mat(0xFFF3DC,shine=.5),gem=gem(0xE84A5A))
    def s(i):
        a=np.arctan2(i.x-.01,i.z+.175);S=blend(i.egg((0,-.130,-.180),(.142,.128,.112)),i.egg((.055,-.205,-.185),(.082,.072,.086)),.05);S=blend(S,i.egg((-.060,-.190,-.180),(.070,.070,.080)),.04);nk=turned(type(i)((i.p[0]-.01/K,i.p[1],i.p[2]+.178/K)),[-.050,-.020,.004,.026,.052],[.090,.060,.044,.058,.074]);S=blend(S,nk,.03);S=S-(.0060*np.sin(a*11)*np.exp(-((i.y-.0)/.055)**2))/K
        S=cut(S,i.egg((.01,.060,-.178),(.058,.026,.050)),.01);rp=low(*[ring((i.p[0]-.01/K,i.p[1]-y/K-.12*(i.p[2]+.178/K),i.p[2]+.178/K),(0,0,0),.050/K,.0088/K,1) for y in(-.002,.013)],i.horn([(.040,.004,-.215),(.066,-.030,-.246),(.060,-.085,-.268)],[.0085,.0080,.0075],8),i.egg((.040,.004,-.214),(.015,.013,.013)))
        P=[];Q=[];T=[]
        for n,(x,y,w,h,t) in enumerate(((-.052,-.105,.044,.040,14),(.070,-.196,.036,.034,-18))):
            c,k=np.cos(np.radians(t)),np.sin(np.radians(t));u=(i.x-x)*c+(i.y-y)*k;v=-(i.x-x)*k+(i.y-y)*c;bk=(i.z+.18)/K;(P if n==0 else Q).append(np.maximum(np.maximum(S-.0065/K,np.maximum(abs(u)-w,abs(v)-h)/K*.9),bk));e=np.minimum(abs(abs(u)-w*.86),9);f=abs(abs(v)-h*.86)
            for d_,s_,l_ in((abs(abs(u)-w),v,h),(abs(abs(v)-h),u,w)): T.append(np.maximum(np.maximum(np.maximum(S-.0098/K,(np.hypot(np.maximum(d_-.0080,0),s_-np.round(s_/.019)*.019)-.0030)/K*.8),(abs(s_)-l_*.92)/K),bk))
        y0=.094+.010*np.sin(i.x*9);R0=np.hypot(i.y-y0,i.z+.160);R=R0-.0600;sp=np.arctan2(i.y-y0,i.z+.160);seg=np.linspace(-.262,.262,10);G={'c0':[],'c1':[],'c2':[],'c3':[]}
        for n,k in enumerate(('c0','c1','c2','c3','c0','c3','c2','c1','c0')): G[k].append(np.maximum(R+(.0 if n%2 else .0018),np.maximum(seg[n]-i.x,i.x-seg[n+1]))/K*.9)
        sw=(R0/.0105-sp/(2*np.pi))%1;end=np.maximum(np.maximum(R+.004,abs(abs(i.x)-.266)-.0055-.0030*np.cos(sw*2*np.pi)),-R0+.004)/K*.6;fr=[]
        for q in np.linspace(0,2*np.pi,15)[:-1]: fr.append(i.horn([(.262,y0.mean()*0+.094+np.sin(q)*.050,-.160+np.cos(q)*.050),(.292,.094+np.sin(q)*.058,-.160+np.cos(q)*.058),(.312,.094+np.sin(q)*.056-.012,-.160+np.cos(q)*.060)],[.0070,.0064,.0045],5,True))
        G['c0'].append(low(*fr));tie=low(*[(np.hypot(np.hypot(i.y-.094-.010*np.sin(x*9),i.z+.160)-.0640,i.x-x)-.0085)/K for x in(-.135,.135)])
        J=lambda x,z,dx,dz:type(i)(((i.x-x-dx*(i.y))/K,i.p[1],(i.z-z-dz*(i.y))/K));c=J(.050,-.205,.13,-.12);cs=turned(c,[.020,.140,.150,.158,.170,.176,.186,.196],[.0110,.0100,.0200,.0340,.0360,.0160,.0170,.0140]);wx=turned(c,[.186,.250,.256],[.0135,.0125,.0070]);g=J(-.052,-.215,-.12,-.16);cu=turned(g,[.020,.090,.098,.106,.130,.165,.196,.200],[.0110,.0100,.0170,.0120,.0330,.0440,.0470,.0420]);cu=cut(cu,turned(g,[.150,.170,.210],[.030,.0390,.0420]));gm=low(*[g.egg((np.cos(q)*.0420,.158,np.sin(q)*.0420),(.0095,.0110,.0095)) for q in np.arange(5)*2*np.pi/5+.3])
        l=J(.0,-.200,.02,-.05);la=low(l.rod((0,.0,0),(0,.150,0),.0070,.0062),l.egg((0,.182,-.010),(.0340,.0340,.0200)));la=cut(la,l.egg((0,.190,-.026),(.0280,.0280,.0200)))
        co=low(*[np.maximum((np.hypot(i.x-x,i.y-y+.0*i.z)-.0190),abs(i.z-zz-.35*(i.x-x))-.0042)/K*.8 for x,y,zz in((.022,.062,-.232),(-.012,.056,-.240),(.062,.050,-.210))])
        st=low(*[i.horn([(.100,.078,-.100),(.114,.118,-.020),(.114,.074,.088),(.107,-.030,.146),(.128,-.130,.114),(.152,-.165,.0),(.110,-.175,-.110)],[.0135,.0165,.0165,.0165,.0150,.0140,.0130],20,True)]);bu=low(*[np.maximum(np.maximum(abs(abs(i.x)-.111)-.0205,abs(i.y-.020)-.0180),-np.maximum(abs(abs(i.x)-.111)-.0120,abs(i.y-.020)-.0095))/K,])if False else i.egg((.111,.020,.146),(.0150,.0150,.0110),True)
        return [(S,'sack'),(rp,'rope'),(low(*P),'pa'),(low(*Q),'pb'),(low(*T),'th')]+[(low(*v),k) for k,v in G.items()]+[(end,'c0'),(tie,'le'),(low(cs,cu,co,bu),'gold'),(gm,'gem'),(wx,'wax'),(la,'sil'),(st,'le')]
    return s
@thing('sash',(-.21,-.30,-.20),(.21,.06,.22),2500,cell=.0118)
def sash(m,a=(0x35B6AC,0x146E6C),b=(0xF2E2BA,0xB49A66),c=(0xF08A34,0xA84818)):
    """полосатый кушак двумя витками, узел на боку, два конца с каймой и бахромой"""
    m.update(a=cloth(*a,5.),b=cloth(*b,5.),c=cloth(*c,5.))
    def s(i):
        q=np.arctan2(i.x,i.z-.012);R=np.hypot(i.x/.153,(i.z-.012)/.131);d=(R-1)*.142;f=lambda y0,h,t,p:np.maximum(abs(d-t-.0030*np.sin(q*7+i.y*140+p))-.0100,abs(i.y-y0-.010*np.sin(q*2+p))-h)/K*.75
        A=low(f(.016,.0195,.006,.0),f(-.014,.0170,.010,2.));B=low(f(.0335,.0055,.0085,.0),f(-.0325,.0050,.0125,2.),f(.0020,.0050,.0150,1.));kx,kz=-.150,.075;kn=low(i.egg((kx,.0,kz),(.022,.032,.030)),i.rod((kx-.004,.020,kz-.012),(kx-.004,-.020,kz+.012),.022));T=[];E=[];F_=[]
        for z0,L,sg in((kz+.016,.250,1),(kz-.020,.205,-1)):
            y=i.y+.012;t=np.clip(-y/L,0,1);x0=kx-.012-.018*t+.008*np.sin(t*6+sg);zc=z0+sg*.030*t+.008*np.sin(t*5);w=.017+.017*t;g=np.maximum(np.maximum(abs(i.z-zc)-w,abs(i.x-x0-.0040*np.sin((i.z-zc)*210)*t)-.0050),np.maximum(y,-y-L))/K*.65;bz=(abs(((t-.60)*L)%.050-.025)-.0105)/K;bz=np.where(t<.55,1.,bz);T.append(np.maximum(g,-bz));E.append(np.maximum(g-.0012/K,bz))
            for h in(-.7,-.24,.24,.7): F_.append(i.horn([(x0.mean()*0+kx-.030,-.010-L,z0+sg*.030+h*.034),(kx-.032,-.036-L,z0+sg*.032+h*.040)],[.0060,.0020],3))
        return [(low(A,*T),'a'),(low(B,*E,*F_),'b'),(kn,'c')]
    return s
def goblin(H,r,h,k=1.12):
    """всё для пешего гоблина; возвращает глаза"""
    e=face(r,h,k);Q=ry(0)@rz(9)@rx(-8);q0=h+V(0,.010,-.010);put(lay,r,'Head','pothelm',q0,1.,Q);put(lay,r,'Head','ribbon',q0+Q@np.array([-.060,.062,-.150]),1.,Q@ry(18))
    put(lay,r,'Chest','plunder',r.pos[r.i('Chest')],1.);put(lay,r,'Hips','sash',r.pos[r.i('Hips')]+V(0,.075,0),1.)
    for sd in('.R','.L'): g,z,x,b=hand(sd);g=r.pos[r.i('Wrist'+sd)]+(g-H.pos[H.i('Wrist'+sd)])*.94;put(lay,r,b,'gobknife',g,1.,np.stack([x,z,np.cross(x,z)],1))
    return e
# ================================================================ наездник на варане: тюрбан, копьё, два флажка за спиной
@thing('turban',(-.22,.015,-.23),(.22,.40,.22),4200,cell=.0112)
def turban(m,a=(0xF0E2BC,0xB49C6C),b=(0x35B6AC,0x146E6C)):
    """тюрбан: витки ткани крест-накрест, бирюзовая полоса, брошь с камнем и два пера"""
    m.update(a=cloth(*a,5.),b=cloth(*b,5.),gold=brass(0xFFD060,0xB2741E),gem=gem(0xE8463A),f1=feather_mat(0xFF8E36,0xC83A1C),f2=feather_mat(0x5CD0C4,0x1E7C7C),dot=Mat(0xFFF3D8,shine=.6))
    def s(i):
        A=[];B=[]
        for y,R,r,tx,tz,k,mt in((.076,.142,.034,.10,-.06,1,0),(.098,.146,.036,-.16,.10,2,0),(.122,.142,.037,.18,.12,3,0),(.148,.126,.038,-.14,-.10,4,0),(.172,.098,.038,.10,.08,5,0),(.108,.158,.024,.02,.20,6,1)):
            yy=i.y-y-tx*i.x-tz*(i.z+.012);q=np.hypot(i.x,(i.z+.012)/1.05)-R;a=np.arctan2(i.x,i.z);rr=r-.0030*abs(np.sin(np.arctan2(yy,q)*3+a*2.+k))-.003*np.sin(a*3+k);(B if mt else A).append((np.hypot(q,yy*1.15)-rr)/K*.85)
        A.append(i.egg((0,.180,-.012),(.080,.052,.082)));A.append(i.egg((.010,.222,-.016),(.030,.020,.030)));C=(0,.128,.176);br=low(np.maximum(np.hypot(i.x-C[0],i.y-C[1])-.0290,abs(i.z-C[2])-.0100)/K*.8,*[i.egg((C[0]+np.cos(q)*.0290,C[1]+np.sin(q)*.0290,C[2]+.006),(.0070,.0070,.0070)) for q in np.arange(8)*np.pi/4]);gm=i.egg((C[0],C[1],C[2]+.010),(.0180,.0200,.0120))
        f1=i.feather((.004,.140,.166),(.10,.96,-.14),(0,.2,1),.215,.030,.30,.0080);f2=i.feather((-.008,.140,.162),(-.42,.86,-.16),(0,.2,1),.160,.026,.30,.0078);ps=low(*[i.egg((x,.128-.020*abs(x)/.06-.004,.170-1.3*x*x),(.0085,.0085,.0085)) for x in(-.075,-.053,.053,.075)]);return [(low(*A),'a'),(low(*B),'b'),(br,'gold'),(gm,'gem'),(f1,'f1'),(f2,'f2'),(ps,'dot')]
    return s
def shank(i,y0,y1,r,seed=0.):
    """древко с лёгкими неровностями"""
    return (np.hypot(i.x-.004*np.sin(i.y*7+seed),i.z-.003*np.sin(i.y*9+seed*2))-r-.0012*np.sin(i.y*60)*np.sin(i.y*13))/K*.9
@thing('gobspear',(-.13,-.68,-.09),(.13,1.16,.09),3400,cell=.0135)
def gobspear(m):
    """копьё наездника: лист с крючьями и ребром, золотая втулка, бирюзовая обмотка, пучок красных перьев и зуб на верёвке"""
    m.update(wood=pole(0x9A6A3C,0x54341C),st=Mat(cloudy(0xB4C0D0,0x76849A,5.),shine=.85,edge=.8,rise=hammered(1.3)),ed=Mat(0xF6FAFF,shine=.9),gold=brass(0xFFC850,0xA86E1C),wr=wrap(0x2FA8A0,0x125450,14.,.6),f1=feather_mat(0xE84A34,0x8A1C16),f2=feather_mat(0xFFB040,0xC2601C),bone=hornmat(0xB89A6A,0xF0E2BC,0xFFF8EA,lambda p:-p[1],-6.6,-5.6))
    def s(i):
        w=np.maximum(shank(i,-.62,.80,.0165),np.maximum(-.62-i.y,i.y-.80)/K);t=np.clip((i.y-.800)/.310,0,1);W=.050*np.maximum(np.sin(np.pi*np.clip(t*.80+.18,0,1)),0)**.8*(1-t**4)+.0008;b=np.maximum(np.maximum(abs(i.x)-W,abs(i.z)-.0115*(1-.86*np.clip(abs(i.x)/W,0,1))*(1-.5*t)),np.maximum(.790-i.y,i.y-1.110))/K*.72
        hk=i.horn([(.020,.835,0),(.058,.850,0),(.078,.822,0),(.072,.782,0)],[.013,.0120,.0085,.0012],9,True);b=low(b,hk);ed=np.maximum(b-.0009/K,np.maximum(W*.56-abs(i.x),.86-i.y)/K);co=low(turned(i,[.690,.700,.716,.740,.790,.806],[.0190,.0290,.0290,.0215,.0260,.0180]),turned(i,[-.660,-.645,-.625,-.600],[.0060,.0220,.0240,.0185]))
        wr=low(np.maximum(shank(i,0,0,.0205),abs(i.y)-.095)/1.,np.maximum(shank(i,0,0,.0200),abs(i.y-.655)-.030/1.));wr=low(np.maximum(shank(i,0,0,.0205),(abs(i.y)-.095)/K),np.maximum(shank(i,0,0,.0200),(abs(i.y-.655)-.030)/K));F1=low(*[i.feather((sg*.016,.690,z),(sg*.52,-.80,z*8),(sg*.6,.4,.6),.150,.024,.35,.0075) for sg,z in((-1,.012),(1,-.012))]);F2=low(*[i.feather((sg*.012,.690,-z),(sg*.30,-.92,-z*9),(sg*.4,.3,-.8),.180,.022,.35,.0075) for sg,z in((-1,.014),(1,-.014))])
        return [(w,'wood'),(b,'st'),(ed,'ed'),(co,'gold'),(wr,'wr'),(F1,'f1'),(F2,'f2')]
    return s
def flagcloth(i,T,L,w0,w1,ph,tail=.16):
    """полотнище от точки T назад: волна, вырез ласточкиным хвостом; возвращает расстояние, долю длины и высоту"""
    u=-(i.z-T[2]);v=i.y-T[1]-.05*u;t=np.clip(u/L,0,1);w=w0+(w1-w0)*t;x0=T[0]+.030*np.sin(t*7.5+ph)*t**.6;e=u-L+tail*L*(1-abs(v)/w)*1.;d=np.maximum(np.maximum(abs(i.x-x0)-.0062,abs(v)-w),np.maximum(-u,e))/K*.60;return d,u,v,w,x0
@thing('banner',(-.10,-.24,-.92),(.12,.96,.06),4400,cell=.0145)
def banner(m):
    """два флажка наездника на одном древке: полосы сшиты из разной ткани, на большом завиток, по краю бахрома"""
    m.update(wood=pole(0x8E6036,0x4E2F18),a=cloth(0xF2E4BC,0xBCA470,5.),b=cloth(0xF08434,0xA8461A,5.),c=cloth(0x35B6AC,0x146E6C,5.),d=Mat(0x6A2418,shine=.15),gold=brass(0xFFD060,0xB2741E),bone=hornmat(0xB89A6A,0xF0E2BC,0xFFF8EA,lambda p:p[1],5.,6.),le=hide(0x7A4C2C,0x3E2414))
    def s(i):
        zc=-.115-.13*(i.y+.20);p=np.maximum(np.hypot(i.x-.03-.004*np.sin(i.y*8),i.z-zc)-.0150-.001*np.sin(i.y*50),np.maximum(-.22-i.y,i.y-.80))/K*.9;tz=-.115-.13*1.0;tp=type(i)((i.p[0]-.03/K,i.p[1],i.p[2]-(tz-.002)/K));kn=turned(tp,[.780,.792,.806,.826,.846],[.0170,.0300,.0300,.0200,.0110]);sp=low(tp.horn([(0,.840,0),(0,.880,0),(0,.935,0)],[.0160,.0230,.0010],8),tp.horn([(.012,.850,0),(.040,.866,0),(.050,.900,0)],[.0085,.0075,.0008],7,True))
        O={'a':[],'b':[],'c':[]};D=[]
        for (T,L,w0,w1,ph,tail),bs in((((.03,.625,-.225),.640,.150,.085,.4,.30),((.0,.10,'b'),(.10,.30,'a'),(.30,.42,'c'),(.42,.54,'a'),(.54,.70,'b'))),(((.03,.335,-.190),.400,.080,.042,1.7,.32),((.0,.09,'c'),(.09,.20,'a'),(.20,.29,'b'),(.29,.45,'c')))):
            d,u,v,w,x0=flagcloth(i,T,L,w0,w1,ph,tail)
            for n,(q0,q1,k) in enumerate(bs): O[k].append(np.maximum(d+(.0012/K if n%2 else 0),np.maximum(q0-u,u-q1)/K*.8))
            if L>.5:
                yy,zz=v+.004,u-.200;R=np.hypot(yy,zz);an=np.arctan2(yy,zz);sw=(R-.0165-.0105*(an+np.pi)/np.pi)%.0420;sw=np.minimum(sw,.0420-sw);D.append(np.maximum(np.maximum((abs(i.x-x0)-.0095)/K*.6,(sw-.0080)/K*.7),(R-.088)/K*.8))
            hem=np.maximum(abs(i.x-x0)-.0085,np.maximum(abs(abs(v)-w+.006)-.0060,np.maximum(-u,u-L*(1-tail*.1))));O['c' if L>.5 else 'b'].append(hem/K*.6)
        ti=low(*[ring((i.p[0]-.03/K,i.p[1]-y/K,i.p[2]-(-.115-.13*(y+.20))/K),(0,0,0),.0165/K,.0062/K,1) for y in(.745,.505,.400,.265,.10,.06)]);bn=low(i.egg((.03,.150,-.200),(.0240,.0260,.0290)),i.egg((.03,.128,-.216),(.0165,.0130,.0170)))
        stp=i.horn([(-.135,-.100,.0),(-.095,.020,.120),(.020,.105,.105),(.105,.135,.0),(.060,.070,-.118)],[.0135,.0165,.0165,.0150,.0130],16);return [(p,'wood'),(kn,'gold'),(sp,'gold')]+[(low(*v),k) for k,v in O.items()]+[(low(*D),'d'),(ti,'le'),(stp,'le'),(bn,'bone')]
    return s
def seatside(i,rx,ry,cy,zc=0.):
    """где точка вокруг туловища: высота над шкурой, угол от верха и путь по дуге"""
    R=np.hypot(i.x/rx,(i.y-cy)/ry);a=np.arctan2(i.x/rx,(i.y-cy)/ry);return (R-1)*np.minimum(rx,ry)*1.05,a,a*(rx+ry)*.5
@thing('lizardseat',(-.40,.22,-.36),(.40,.78,.34),5800,cell=.0148)
def lizardseat(m,rx=.262,ry=.178,cy=.42):
    """чепрак варана: сшит из полос, ромбы, кисти; седло с луками, шкура под ним, две сумы и скатка"""
    m.update(a=cloth(0xCE4032,0x7E1C18,6.),b=cloth(0x2E9AA0,0x145860,6.),c=cloth(0xF2E2BA,0xB49A66,6.),gold=brass(0xFFC850,0xA86E1C),le=hide(0x8E5A34,0x4A2C18),ld=hide(0x5E3820,0x2E1A10),fr=Mat(cloudy(0xF0B040,0xA8661C,8.),shine=.2),sk=Mat(cloudy(0xCDAA72,0x8E6C3E,4.),shine=.1,rise=lambda p:.010*np.sin(p[0]*48)*np.sin(p[1]*48)),pale=fur(0xF2E8D4,0xB8A684,12,.02))
    def s(i):
        h,a,l=seatside(i,rx,ry,cy);z=i.z;aa=abs(a);end=1.46;wv=.0022*np.sin(z*46+a*3)+.0020*np.sin(a*15);base=np.maximum(abs(h-.022-wv)-.0085,np.maximum(aa-end,(abs(z)-.225)*4)*.22)/K*.75
        st=lambda q0,q1:np.maximum(q0-aa,aa-q1)*.22/K;A=np.maximum(base,low(st(-.1,.52),st(.90,1.22)));B=np.maximum(base+.0010/K,low(st(.52,.90),st(1.22,1.6)));zz=(z+.0575)%.115-.0575;dm=np.maximum(np.maximum(base-.0040/K,(abs(zz)*.80+abs(aa-.71)*.16-.026)/K*.8),0*z-1);d2=np.maximum(base-.0040/K,(np.hypot(zz,(aa-1.06)*.22)-.0125)/K*.8)
        tr=low(np.maximum(np.hypot(h-.024-wv,(abs(z)-.225))-.0120,(aa-end)*.22)/K*.8,np.maximum(np.hypot(h-.024-wv,(aa-end)*.22)-.0120,abs(z)-.225)/K*.8)
        T=[]
        for k in range(7):
            z0=-.210+.070*k;an=end+.02;px,py=np.sin(an)*(rx+.024),cy+np.cos(an)*(ry+.024);T+=[i.egg((px+.002,py-.018,z0),(.0115,.0115,.0115),True),i.horn([(px+.004,py-.024,z0),(px+.012,py-.052,z0+.003),(px+.013,py-.086,z0)],[.0095,.0145,.0110],5,True)]
        y1=cy+ry;seat=blend(i.egg((0,y1+.030,.010),(.128,.036,.165)),i.egg((0,y1+.074,-.170),(.120,.052,.030)),.05);seat=blend(seat,i.egg((0,y1+.070,.172),(.062,.060,.028)),.045);seat=cut(seat,i.egg((0,y1+.092,.005),(.090,.048,.120)),.03);rl=low(i.horn([(.118,y1+.070,-.168),(.070,y1+.118,-.172),(0,y1+.130,-.174)],[.0100,.0125,.0125],9,True),turned(type(i)((i.p[0],i.p[1]-(y1+.10)/K,i.p[2]-.176/K)),[.0,.020,.034,.052,.064],[.0200,.0170,.0280,.0270,.0120]))
        bg=blend(i.egg((.292,.405,-.165),(.050,.080,.078),True),i.egg((.296,.360,-.165),(.050,.050,.080),True),.02);fl=np.maximum(i.egg((.294,.410,-.165),(.058,.085,.085),True),(.420+.35*(i.z+.165)*0-i.y)/K);bk=low(i.egg((.352,.418,-.165),(.010,.013,.013),True),i.rod((.336,.470,-.165),(.352,.400,-.165),.0085,.0085,True));gi=np.maximum(np.maximum(abs(h-.036)-.0060,abs(z-.105)-.017),(.9-aa)*.2)/K*.75
        return [(A,'a'),(B,'b'),(low(dm,d2),'c'),(tr,'gold'),(low(*T),'fr'),(seat,'le'),(rl,'gold'),(bg,'sk'),(fl,'ld'),(bk,'gold'),(gi,'ld')]
    return s
@thing('lizardbit',(-.20,.40,.58),(.20,.66,1.16),2200,cell=.0125)
def lizardbit(m):
    """уздечка варана: ремни через морду и за рогами, кольца, поводья к руке"""
    m.update(le=hide(0x9A3A2A,0x521812),gold=brass(0xFFC850,0xA86E1C))
    def s(i):
        c=[(np.cos(q)*.114,.460+.076*np.sin(q),1.06) for q in np.linspace(0,np.pi,9)];b=low(i.horn(c,[.0125]*9,18),i.rod((-.120,.458,1.06),(.120,.458,1.06),.0085),i.horn([(.112,.466,1.06),(.160,.520,.88),(.150,.565,.76),(.110,.605,.64)],[.0105,.0100,.0100,.0095],14,True));g=low(*[(np.hypot(np.hypot(i.y-.462,i.z-1.06)-.0205,abs(i.x)-.122)-.0065)/K,i.egg((0,.540,1.06),(.0150,.0110,.0150)),i.egg((.066,.524,1.06),(.0100,.0100,.0120),True)]);return [(b,'le'),(g,'gold')]
    return s
def spearman(H,r,h,k=1.12):
    """седок варана: голова, тюрбан, флажки, кушак и копьё"""
    e=face(r,h,k,goatee=True,rings=(1,1));put(lay,r,'Head','turban',h+V(0,.012,-.004),1.,rz(-5));put(lay,r,'Chest','banner',r.pos[r.i('Chest')],1.);put(lay,r,'Hips','sash',r.pos[r.i('Hips')]+V(0,.075,0),1.)
    g,z,x,b=hand('.R');g=r.pos[r.i('Wrist.R')]+(g-H.pos[H.i('Wrist.R')])*.94;put(lay,r,b,'gobspear',g,1.,np.stack([x,z,np.cross(x,z)],1));return e
# ================================================================ наездник на гиене: кожаный шлем с очками, шарф по ветру, сабля, дротики, сбруя
@thing('flycap',(-.24,-.20,-.26),(.24,.27,.27),4600,cell=.0118)
def flycap(m):
    """шлем лётчика: клинья со швами, меховая опушка, наушники на ремнях, очки в медной оправе подняты на лоб"""
    m.update(le=hide(0xA4502E,0x54220F),ld=hide(0x6A301C,0x34140A),fu=fur(0xF4E8CC,0xB8A07A,16,.020),gold=brass(0xFFC850,0xA86E1C),band=Mat(cloudy(0x3A302C,0x1C1614,6.),shine=.25),lens=bright(lambda p:mix(rgb(0x18A8B4),rgb(0xC8FFF6),sm(.106,.160,p[1]*K)[:,None]),.55),th=Mat(0xF0D8A0,shine=.2))
    def s(i):
        a=np.arctan2(i.x,i.z+.022);D=blend(i.egg((0,.070,-.022),(.166,.130,.170)),i.egg((0,.010,-.110),(.128,.110,.080)),.05);low_=.052+.020*np.sin(a)**2-.115*sm(-.02,-.14,i.z);E=np.maximum(D,(low_-i.y)/K);D=np.maximum(E,-(D+.024/K))
        sm_=low(*[np.maximum(np.maximum(D-.0060/K,(abs(np.sin(a-q))*np.hypot(i.x,i.z+.022)-.0085)/K*.8),-(i.y-.0)/K) for q in(0,np.pi/3,-np.pi/3)]);st=np.maximum(D-.0085/K,low(*[(np.hypot(abs(np.sin(a-q))*np.hypot(i.x,i.z+.022)-.0150,(np.sqrt(np.maximum(i.y-.02,0)*np.maximum(i.y-.02,0)+np.hypot(i.x,i.z)**2)%.022)-.011)-.0034)/K*.8 for q in(0,np.pi/3,-np.pi/3)]))
        ef=np.maximum(abs(blend(i.egg((0,.070,-.022),(.166,.130,.170)),i.egg((0,.010,-.110),(.128,.110,.080)),.05)*K)-.0165-.003*np.sin(a*34),abs(i.y-low_-.004)-.0190)/K*.7
        fl=np.maximum(i.egg((.150,.000,-.030),(.022,.066,.046),True),(i.y-.075)/K);fb=low(i.egg((.168,-.010,-.022),(.012,.013,.013),True),turned(i,[.188,.196,.206,.216],[.026,.030,.016,.010]))
        be=np.maximum(abs(np.hypot(i.x,(i.z+.020)/1.02)-.1700+.10*np.maximum(i.y-.105,-.02))-.0068,abs(i.y-.112+.05*(i.z-.10))-.0145)/K*.8;G=[];L_=[];X=[]
        for sg in(-1,1):
            c=np.array([sg*.066,.122,.128]);d=np.array([sg*.34,.34,1.]);d/=np.linalg.norm(d);q=[i.x-c[0],i.y-c[1],i.z-c[2]];h=sum(q[k]*d[k] for k in range(3));r=np.sqrt(np.maximum(sum(v*v for v in q)-h*h,0));G.append(low(np.maximum(np.maximum(r-.0540,.036-r),np.maximum(-.022-h,h-.034)),np.hypot(r-.0480,h-.034)-.0085)/K*.8);X.append(np.maximum(r-.0600,abs(h+.012)-.012)/K*.8);L_.append(np.maximum(np.sqrt(r*r+(h+.050)**2)-.086,np.maximum(r-.043,.010-h))/K*.8)
            for t in np.arange(6)*np.pi/3: e=np.cross(d,[0,1,0]);e/=np.linalg.norm(e);f=np.cross(d,e);cc=c+d*.012+(e*np.cos(t)+f*np.sin(t))*.0545;G.append(i.egg(tuple(cc),(.0062,.0062,.0062)))
        G.append(i.rod((-.016,.128,.150),(.016,.128,.150),.0085));return [(D,'le'),(low(sm_,fl),'ld'),(st,'th'),(ef,'fu'),(low(fb,*G),'gold'),(low(be,*X),'band'),(low(*L_),'lens')]
    return s
@thing('longscarf',(-.42,-.16,-1.06),(.42,.62,.20),4400,cell=.0150)
def longscarf(m):
    """длинный шарф: петля в два витка, узел сбоку, два хвоста летят назад волной, полосы и бахрома на концах"""
    m.update(a=cloth(0xD8402C,0x861A14,5.),b=cloth(0xF6A83A,0xB4641C,5.),fr=cloth(0xF8E4B4,0xC09A5C,5.))
    def s(i):
        L=[]
        for y,R,r,tx,tz,k in((.040,.106,.036,.10,-.05,0),(.008,.118,.034,-.14,-.22,2)):
            yy=i.y-y-tx*i.x-tz*i.z;q=np.hypot(i.x,(i.z-.004)/.97)-R;a=np.arctan2(i.x,i.z);L.append((np.hypot(q,yy)-r+.0040*abs(np.sin(np.arctan2(yy,q)*3+a*2.+k)))/K*.82)
        kn=i.egg((-.080,.030,-.085),(.036,.034,.034));A=[kn];B=[];F_=[]
        for T,L_,ux,uy,w0,w1,ph in(((-.080,.035,-.10),.860,-.20,.46,.036,.066,.2),((-.060,.020,-.10),.640,.42,.24,.034,.060,1.9)):
            u=-(i.z-T[2]);t=np.clip(u/L_,0,1);xc=T[0]+ux*u+.030*np.sin(t*8+ph)*t**.5;yc=T[1]+uy*u-.18*u*u+.040*np.sin(t*7.5+ph)*t**.5;w=w0+(w1-w0)*t;n_=.55+.35*np.sin(t*4+ph);c,k=np.cos(n_),np.sin(n_);v=(i.x-xc)*c+(i.y-yc)*k;h=-(i.x-xc)*k+(i.y-yc)*c-.010*np.cos(v/w*4.2);d=np.maximum(np.maximum(abs(v)-w,abs(h)-.0072),np.maximum(-u,u-L_))/K*.58
            bz=np.minimum.reduce([abs(t-q)*L_-hw for q,hw in((.60,.020),(.80,.026),(.92,.014))])/K;A.append(np.maximum(d,-bz));B.append(np.maximum(d-.0014/K,bz))
            for q in np.linspace(-.85,.85,6): e=np.array([T[0]+ux*L_+.030*np.sin(8+ph),T[1]+uy*L_-.18*L_*L_+.040*np.sin(7.5+ph),T[2]-L_]);nn=.55+.35*np.sin(4+ph);p0=e+np.array([np.cos(nn),np.sin(nn),0])*q*w1;F_.append(i.horn([tuple(p0+[0,0,.012]),tuple(p0+[ux*.03,uy*.02,-.026]),tuple(p0+[ux*.05,uy*.02-.010,-.056])],[.0085,.0090,.0040],5))
        return [(low(*L,*A),'a'),(low(*B),'b'),(low(*F_),'fr')]
    return s
@thing('dartcase',(-.20,-.44,-.36),(.16,.44,.02),2700,cell=.0128)
def dartcase(m):
    """колчан с дротиками за спиной"""
    m.update(le=hide(0x8A5A34,0x432616),ld=hide(0x5A3420,0x2A170D),gold=brass(0xFFC850,0xA86E1C),wood=pole(0xE4CC98,0x9A7A48),f0=feather_mat(0x3CC0B4,0x146E6C),f1=feather_mat(0xFFF0CC,0xC8A668),f2=feather_mat(0xE84A34,0x8A1C16),st=Mat(0xE4ECF4,shine=.9))
    A0,A1=np.array([.095,-.385,-.155]),np.array([-.085,.020,-.205]);D_=A1-A0;Ln=np.linalg.norm(D_);D_=D_/Ln;X0=np.cross(D_,[0,0,1.]);X0/=np.linalg.norm(X0);Z0=np.cross(X0,D_);R_=np.stack([X0,D_,Z0],0)
    def s(i):
        q=[i.x-A0[0],i.y-A0[1],i.z-A0[2]];j=At(tuple(sum(q[k]*R_[n][k] for k in range(3))/K for n in range(3)));b=turned(j,[-.018,-.005,.030,Ln*.6,Ln],[.026,.048,.053,.058,.064]);b=cut(b,turned(j,[Ln-.06,Ln+.02],[.050,.055]));tr=low(j.torus(Ln,.0640,.0078),j.torus(Ln*.42,.0585,.0060),j.torus(.030,.0545,.0065),j.egg((0,-.022,0),(.016,.016,.016)));bd=low(j.collar(Ln*.80,.018,.0665),j.collar(Ln*.18,.012,.0590));W=[];F_=[[],[],[]];S=[]
        for n,(x,z,l,tx) in enumerate(((-.026,.010,.27,-.05),(.004,-.018,.36,.02),(.026,.014,.30,.10))):
            a=(x,Ln-.10,z);e=(x+tx*l,Ln+l,z-.05*l);W.append(j.rod(a,e,.0072,.0066));d=np.array(e)-a;d/=np.linalg.norm(d)
            for t in range(3): c_=np.array([np.cos(t*2.1+n),0,np.sin(t*2.1+n)]);F_[n].append(j.feather(tuple(np.array(e)-d*.105+c_*.004),tuple(d*.9+c_*.42),tuple(np.cross(d,c_)),.098,.021,.05,.0062))
            S.append(j.egg(e,(.0095,.0110,.0095)))
        stp=low(i.horn([(-.110,-.02,-.150),(-.130,.075,-.070),(-.085,.110,.02)],[.0140,.0150,.0140],8));return [(b,'le'),(tr,'gold'),(low(bd),'ld'),(low(*W),'wood'),(low(*S),'gold')]+[(low(*F_[n]),'f%d'%n) for n in range(3)]
    return s
@thing('sabre',(-.12,-.20,-.09),(.34,.90,.09),2800,cell=.0122)
def sabre(m,L=.80):
    """широкая кривая сабля: дол, зазубрины на обухе, золотая гарда с завитком, кисть на навершии"""
    m.update(st=Mat(cloudy(0xB2BED0,0x76849C,5.),shine=.9,edge=.8,rise=hammered(1.3)),ed=Mat(0xF8FBFF,shine=.95),gold=brass(0xFFCE58,0xA86E1C),wr=wrap(0x8E2A22,0x3E0E0C,13.,1.),gem=gem(0x2AC8B8),ts=cloth(0xF08434,0xA8461A,5.),dl=Mat(0x5E6C84,shine=.7))
    def s(i):
        t=np.clip((i.y-.070)/(L-.070),0,1);xc=.240*t**2.1-.030*np.sin(t*np.pi);w=(.034+.030*np.sin(np.pi*np.clip(t*1.05-.18,0,1)))*np.maximum(1-t**5,0)**.6+.0008;v=i.x-xc;b=np.maximum(np.maximum(abs(v)-w,abs(i.z)-.0100*(1-.80*np.clip(v/w,0,1))*(1-.4*t)),np.maximum(.066-i.y,i.y-L))/K*.68;b=low(b,i.horn([(xc.mean()*0+.075,.560,0),(.045,.600,0),(.034,.640,0)],[.017,.0110,.0010],7))
        for y0 in(.210,.270,.330): b=np.maximum(b,-(np.hypot(i.y-y0,(v+w*1.04)*1.)-.0110)/K)
        ed=np.maximum(b-.0009/K,(w*.46-v)/K);dl=np.maximum(np.maximum(b-.0011/K,(abs(v+w*.34)-.0065)/K),np.maximum(.10-i.y,i.y-.50)/K);gu=low(i.horn([(-.085,.036,0),(-.070,.066,0),(-.030,.062,0),(.030,.058,0),(.070,.046,0),(.080,.020,0),(.062,.008,0)],[.0075,.0100,.0125,.0125,.0105,.0090,.0070],16),i.egg((0,.060,0),(.028,.018,.024)));gm=i.egg((0,.062,0),(.0125,.0125,.0275));gr=i.rod((0,-.080,0),(.004,.050,0),.0165,.0155);pm=low(i.egg((0,-.095,0),(.0225,.0205,.0225)),i.torus(-.078,.0185,.0050))
        ts=low(*[i.horn([(0,-.108,0),(x*.6,-.140,z*.6),(x,-.185,z)],[.0085,.0105,.0050],6) for x,z in((-.018,.0),(.016,.012),(.004,-.018))]);return [(b,'st'),(ed,'ed'),(dl,'dl'),(low(gu,pm),'gold'),(gm,'gem'),(gr,'wr'),(ts,'ts')]
    return s
def racer(H,r,h,k=1.12):
    e=face(r,h,k,dict(main=0x9CCC42,dark=0x5C8C2A,light=0xD2EA70,rosy=0xE89A68),rings=(1,0));put(lay,r,'Head','flycap',h,1.);put(lay,r,'Chest','longscarf',r.pos[r.i('Neck')],1.);put(lay,r,'Chest','dartcase',r.pos[r.i('Chest')],1.);put(lay,r,'Hips','sash',r.pos[r.i('Hips')]+V(0,.075,0),1.,None,(0xF08434,0xA8461A),(0xF2E2BA,0xB49A66),(0x35B6AC,0x146E6C))
    g,z,x,b=hand('.R');g=r.pos[r.i('Wrist.R')]+(g-H.pos[H.i('Wrist.R')])*.94;put(lay,r,b,'sabre',g,1.,np.stack([x,z,np.cross(x,z)],1));return e
def seatfor(name,fit,zc,cols,tris=5800,half=.225,mat=True):
    """седло с чепраком под другого зверя: fit(z) -> полуширина, полувысота и середина туловища"""
    def make(m):
        m.update(a=cloth(*cols[0],6.),b=cloth(*cols[1],6.),c=cloth(*cols[2],6.),gold=brass(0xFFC850,0xA86E1C),le=hide(0x8E5A34,0x4A2C18),ld=hide(0x5E3820,0x2E1A10),fr=Mat(cloudy(0xF6E2B0,0xB48C4C,8.),shine=.2),sk=Mat(cloudy(0xCDAA72,0x8E6C3E,4.),shine=.1,rise=lambda p:.010*np.sin(p[0]*48)*np.sin(p[1]*48)))
        def s(i):
            z=i.z-zc;rx,ry,cy=fit(i.z);h,a,l=seatside(i,rx,ry,cy);aa=abs(a);end=1.62;wv=.0022*np.sin(z*46+a*3)+.0020*np.sin(a*15);base=np.maximum(abs(h-.022-wv)-.0085,np.maximum(aa-end,(abs(z)-half)*5)*.2)/K*.75;st=lambda q0,q1:np.maximum(q0-aa,aa-q1)*.2/K
            A=np.maximum(base,low(st(-.1,.62),st(1.24,1.8)));B=np.maximum(base+.0010/K,st(.62,1.24));zz=(z+.0575)%.115-.0575;zy=(z)%.115-.0575;d1=np.maximum(base-.0040/K,(abs(zz)*.85+abs(aa-.93)*.17-.036)/K*.8);d2=np.maximum(base-.0055/K,(abs(zz)*.85+abs(aa-.93)*.17-.016)/K*.8);d3=np.maximum(base-.0040/K,(np.hypot(zy,(aa-1.42)*.2)-.0125)/K*.8);tr=low(np.maximum(np.hypot(h-.024-wv,(abs(z)-half))-.0120,(aa-end)*.2)/K*.8,np.maximum(np.hypot(h-.024-wv,(aa-end)*.2)-.0120,abs(z)-half)/K*.8);T=[]
            for k in range(7):
                z0=-half*.94+half*.94/3*k;x_,y_,c_=[float(v) for v in fit(np.array(z0+zc))];px,py=np.sin(end+.02)*(x_+.024),c_+np.cos(end+.02)*(y_+.024);T+=[i.egg((px+.002,py-.018,z0+zc),(.0115,.0115,.0115),True),i.horn([(px+.004,py-.024,z0+zc),(px+.010,py-.054,z0+zc+.003),(px+.008,py-.092,z0+zc)],[.0095,.0145,.0110],5,True)]
            x0,y0,c0=[float(v) for v in fit(np.array(zc))];y1=c0+y0;seat=blend(i.egg((0,y1+.026,zc-.010),(.112,.036,.165)),i.egg((0,y1+.076,zc-.185),(.108,.050,.030)),.05);seat=blend(seat,i.egg((0,y1+.074,zc+.160),(.050,.060,.028)),.045);seat=cut(seat,i.egg((0,y1+.092,zc-.010),(.082,.048,.115)),.03);rl=low(i.horn([(.106,y1+.070,zc-.184),(.064,y1+.116,zc-.187),(0,y1+.128,zc-.189)],[.0100,.0125,.0125],9,True),turned(type(i)((i.p[0],i.p[1]-(y1+.10)/K,i.p[2]-(zc+.165)/K)),[.0,.020,.034,.052,.064],[.0190,.0160,.0270,.0260,.0110]))
            o=[(A,'a'),(B,'b'),(low(d1,d3),'c'),(low(d2),'a'),(tr,'gold'),(low(*T),'fr'),(seat,'le'),(rl,'gold')];gi=np.maximum(np.maximum(abs(h-.036)-.0060,abs(z-.105)-.015),(.9-aa)*.2)/K*.75;o.append((gi,'ld'))
            if mat:
                zb=zc-half-.055;x_,y_,c_=[float(v) for v in fit(np.array(zb))];ym=c_+y_+.062;R0=np.hypot(i.y-ym,i.z-zb);seg=np.linspace(-.215,.215,8)
                for n,kk in enumerate('cabcbac'): o.append((np.maximum(R0-.0560+(.0018 if n%2 else 0),np.maximum(seg[n]-i.x,i.x-seg[n+1]))/K*.9,kk))
                sw=(R0/.0105-np.arctan2(i.y-ym,i.z-zb)/(2*np.pi))%1;o.append((np.maximum(np.maximum(R0-.0530,abs(abs(i.x)-.219)-.0055-.0030*np.cos(sw*2*np.pi)),0*R0-1)/K*.6,'c'));o.append((low(*[(np.hypot(R0-.0590,i.x-x)-.0085)/K for x in(-.105,.105)]),'ld'))
                bx=x_*.80;by=c_-.035;bg=blend(i.egg((bx+.062,by,zb-.01),(.052,.084,.076),True),i.egg((bx+.066,by-.045,zb-.01),(.052,.050,.076),True),.02);fl=np.maximum(i.egg((bx+.064,by+.006,zb-.01),(.060,.090,.083),True),(by+.016-i.y)/K);bk=low(i.egg((bx+.124,by+.012,zb-.01),(.010,.013,.013),True),i.rod((bx+.100,by+.075,zb-.01),(bx+.124,by-.004,zb-.01),.0085,.0085,True));o+=[(bg,'sk'),(fl,'ld'),(bk,'gold')]
            return o
        return s
    rs=[[float(v) for v in fit(np.array(zc+q))] for q in(-half-.10,0,half)];X=max(q[0] for q in rs)+.16;Y0_=min(q[2] for q in rs)-.19;Y1=max(q[1]+q[2] for q in rs)+.21;THINGS[name]=(make,(-X,Y0_,zc-half-.15),(X,Y1,zc+half+.03),tris,dict(cell=.0150))
def loop(name,sets,cols,tris,cell=.0125,fangs=(),studs=()):
    """ремни по готовым точкам: sets — [(точки, толщина, замкнут)], fangs — [(корень, куда, длина, толщина)]"""
    def make(m):
        m.update(le=hide(*cols),gold=brass(0xFFC850,0xA86E1C),bone=Mat(lambda p:mix(rgb(0xE0C894),rgb(0xFFF8E6),sm(.3,.7,fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None]),shine=.6))
        def s(i):
            o=[(low(*[i.horn([tuple(q) for q in(list(P)+[P[0]] if c else P)],[r]*(len(P)+(1 if c else 0)),len(P)*2+2) for P,r,c in sets]),'le')]
            if len(fangs): o.append((low(*[i.horn([tuple(np.array(a)),tuple(np.array(a)+np.array(d)*l*.5),tuple(np.array(a)+np.array(d)*l+[0,-l*.10,l*.06])],[r,r*.8,.0010],6) for a,d,l,r in fangs]),'bone'));o.append((low(*[i.egg(tuple(a),(r*1.35,r*1.0,r*1.35)) for a,d,l,r in fangs]),'gold'))
            if len(studs): o.append((low(*[i.egg(tuple(a),(r,r,r)) for a,r in studs]),'gold'))
            return o
        return s
    A=np.concatenate([np.array(P) for P,_,_ in sets]+[np.array([f[0],np.array(f[0])+np.array(f[1])*f[2]]) for f in fangs]);THINGS[name]=(make,tuple(A.min(0)-.05),tuple(A.max(0)+.05),tris,dict(cell=cell))
