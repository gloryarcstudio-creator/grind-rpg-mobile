"""Царь-скорпион, отлитый по формулам: панцирь внахлёст с гребнями и зерном, золото с бирюзовой мозаикой, корона, маска, алтарь, прозрачная луковица с ядом.
Оси и кости прежнего скорпиона (desert.scorp), движения те же. Кость -> сцена, каждый кусок отливает forge.cast (очередь shoot, pour в colossi.py)."""
import numpy as np
from kiln import *
from colossi import shoot,pour,low,smax,N_,glowgem,tube_at,E,JOBS
from sculpt import V,M,wrow
F=np.float32;S='Body';BAND=True;SAW=1.      # пояса с мозаикой и зубцы на гребнях: у простого скорпиона (stinger.py) их нет
C1,C2,C3=0x241A4C,0x4B369A,0x7E62D6;TEAL=0x2FC0B4
GOLD=Mat(cloudy(0xFFDC74,0xFFBE44,7),metal=True,rise=hammered(.35),rough=.2);DGOLD=Mat(cloudy(0xB4741E,0x8A5216,9),metal=True,rise=hammered(1.),rough=.3)
def g_(x,s): return np.exp(-(x/s)**2)
def gran(p,f=46.,k=.006): return 0.
RAMP=[rgb(x) for x in(0x120A20,0x291853,0x492F90,0x7752CE,0xC4AEFA)]
def chitin(tone=None,seed=0.,dark=1.):
    """хитин: tone(p) от 0 (в тени под соседней пластиной) до 1 (гребень); местами отлив в бирюзу"""
    t_=rgb(TEAL)
    def col(p):
        x,y,z=p;n=fbm(x*7+seed,y*7,z*7+seed,2);g=fbm(x*34,y*34,z*34,2);t=(tone(p) if tone else .42)+.22*(n-.5)+.10*(g-.5);k=np.clip(t,0,.999)*4;i=k.astype(int);C=np.array(RAMP);q=C[i]*(1-(k-i))[:,None]+C[i+1]*(k-i)[:,None];return (mix(q,t_*(.5+.8*t)[:,None],(sm(.50,.72,fbm(x*3.4+5+seed,y*3.4,z*3.4,2))*.16)[:,None])*dark).astype(F)
    return Mat(col,shine=.6,edge=.8)
JOINT=lambda:Mat(cloudy(0x0E0A1C,0x2A2044,9),shine=.5,edge=.5)
class Spines:
    """шипы: L = [(точка, куда, длина, толщина, снос)]; цвет от корня к острию"""
    def __init__(s,L,cols=(0x6A3E12,0xE8A62C,0xFFE9B4,0xFFFBEA),ribs=0.):
        s.L=[];s.c=[rgb(x) for x in cols];s.k=ribs
        for q,d,l,w,b in L: q=np.array(q,float);d=N_(d);b=np.array(b,float);P=np.array([q-d*w*.9,q+d*l*.38+b*.22,q+d*l*.72+b*.58,q+d*l+b]);s.L.append((P,[w,w*.80,w*.46,.0022],l,w))
    def __call__(s,p): return low(*[horn(p,P,R,7) for P,R,_,_ in s.L])
    def mat(s):
        def col(p):
            X=np.stack(p,1);b=np.full(len(X),1e9);t=np.zeros(len(X))
            for P,_,l,w in s.L: a=P[3]-P[0];k=np.clip((X-P[0])@a/(a@a),0,1);d=np.linalg.norm(X-P[0]-k[:,None]*a,axis=1);i=d<b;b[i]=d[i];t[i]=k[i]
            t=np.clip((t-.08)/.92,0,1)*(len(s.c)-1);i=np.minimum(t.astype(int),len(s.c)-2);C=np.array(s.c);return (C[i]*(1-(t-i))[:,None]+C[i+1]*(t-i)[:,None]).astype(F)
        return Mat(col,shine=.5,edge=.5)
TIPS=(0xE59F2A,0xFFF6DC);FING=None          # острия ног, краска пальцев клешни: у Царя свои (sovereign.py)
TILE=(0x2FC4BA,0x2B62B8,0x2FC4BA,0xE0603C)
def tiles(ix):
    """мозаика: ix(p) — номер плитки"""
    T=np.array([rgb(x) for x in TILE])
    def col(p): i=ix(p).astype(int);return T[i%4]*(.86+.28*((i*7919)%13)/13.)[:,None]*(.86+.3*fbm(p[0]*30,p[1]*30,p[2]*30,2))[:,None]
    return Mat(col,shine=.8,edge=.7)
def turq(): m=glowgem(0x0A6E74,0x34D2C4,0xDCFFF4,.30);return m
def venom(lit=.92):
    def col(p): n=fbm(p[0]*13,p[1]*13+2,p[2]*13,3);return mix(mix(rgb(0x3E9A12),rgb(0x8CF23A),sm(.30,.50,n)[:,None]),rgb(0xEEFFB0),sm(.52,.72,n)[:,None])
    m=Mat(col,shine=.3,edge=0.);m.lit=lit;return m
BONE_=Mat(cloudy(0xFFF6DC,0xE6CD96,14),shine=.55,edge=.4)
def frame3(a,b,up):
    a,b=np.array(a,float),np.array(b,float);t=N_(b-a);v=np.array(up,float);v=N_(v-t*(v@t));return a,np.cross(v,t),v,t,np.linalg.norm(b-a)
def loc(p,f):
    a,X,Y,Z,_=f;q=[p[i]-F(a[i]) for i in range(3)];return tuple(sum(q[i]*F(A[i]) for i in range(3)) for A in(X,Y,Z))
def ringon(p,P,R,t,out=.006,r=.0115,sq=1.):
    """кольцо на роге: t — доля пути по той же кривой, что у horn"""
    from kiln import _spline
    P=np.array(P,float);u=np.linspace(0,1,len(P));c=np.array([float(_spline(u,P[:,i],t)) for i in range(3)]);d=N_([float(_spline(u,P[:,i],min(1,t+.02))-_spline(u,P[:,i],max(0,t-.02))) for i in range(3)]);k=float(_spline(u,np.array(R,float),t));q=[p[i]-F(c[i]) for i in range(3)];h=sum(q[i]*F(d[i]) for i in range(3));return np.hypot(np.sqrt(np.maximum(sum(v*v for v in q)-h*h,0))-k-out+r*.5,h/sq)-r
def split(o,H,bone,f,m,lo,hi,a,b,**k):
    """два бюджета на одну сцену: a=(материалы, треугольников), b — остальное"""
    A,na=a;o.append(shoot(H,bone,f,m,lo,hi,na,only=A,**k));o.append(shoot(H,bone,f,m,lo,hi,b,only=tuple(x for x in m if x not in A),**k))
def mirror(H,m,bone):
    """то же для другой стороны: x наоборот, кость с другим хвостиком"""
    n=M(m.v*[-1,1,1],m.f[:,::-1].copy(),m.fc.copy(),wrow(H,len(m.v),bone),m.em[:,::-1].copy(),60,(m.nn*[-1,1,1])[:,::-1].copy(),m.cc[:,::-1].copy());n.calm=0.;n.cast=True;return n
# ================================================================ туловище
Z=(.34,.225,.10,-.03,-.16,-.285,-.395,-.49);W=(.285,.330,.352,.350,.322,.275,.215);H_=(.185,.215,.232,.228,.208,.178,.150);Y0=.33
STEP=np.radians(9.)
def _arch(p,i):
    x,y,z=p;w,h=W[i],H_[i];th=np.arctan2(x/w,(y-Y0)/h);rho=np.sqrt((x/w)**2+((y-Y0)/h)**2);a=Z[i]+.014;b=Z[i+1]-.036-.018*g_(th,.16)+.05*np.clip(np.abs(th)/1.75,0,1)**2*0;u=(a-z)/(a-b);R=np.interp(u,[-.3,0,.12,.45,.80,1.,1.2],[.70,.83,.95,1.03,1.085,1.12,1.13]);return th,rho,u,R,a,b,min(w,h)
def back(H):
    sp=[];side=[]
    for i in range(7):
        w,h=W[i],H_[i];zb=Z[i+1]-.036
        for t in(0,-42,42): a=np.radians(t);n=(np.sin(a),np.cos(a),0);sp.append(((w*1.07*n[0],Y0+h*1.09*n[1],zb+.040),n,(.100,.082)[t!=0]*(1.12 if t==0 and i<2 else 1.),.021,(0,.005,-.060)))
        for s in(-1,1):
            if i<6: side.append(((s*w*1.02,.375,zb+.05),(s,.16,-.35),.100,.025,(0,.026,-.040)))
    A=Spines(sp);B_=Spines(side,(0x6A3E12,0xD08A22,0xFFD978,0xFFF6DA))
    def f(p):
        x,y,z=p;sh=[];rim=[];band=[];tl=[]
        for i in range(7):
            th,rho,u,R,a,b,k=_arch(p,i);d=(rho-R)*k;ke=g_(th,.085)+.8*g_(np.abs(th)-.73,.07)+.55*g_(np.abs(th)-1.28,.07);cr=.55+.45*SAW*np.sin(z*165+i)
            d=d-.017*ke*cr*sm(.05,.3,u)+.008*g_(u-.20,.030)
            c=np.maximum(np.maximum(d,(z-a)),(b-z));sh.append(np.maximum(c,.300-y));rr=np.hypot((rho-R)*k-.002,(z-b)-.007)-.0135;rim.append(np.maximum(rr,.300-y))
            zm=b+.047;q=(rho-R)*k;band.append(np.maximum(np.maximum(np.abs(z-zm)-.0225,q-.0060),.305-y));j=th/STEP;fr=np.abs(j-np.floor(j)-.5);tl.append(np.maximum(np.maximum(np.abs(z-zm)-.0145,q-.0190),np.maximum((fr-.385)*STEP*W[i],.315-y)))
        bel=blend(egg(p,(0,.315,-.05),(.285,.115,.46)),egg(p,(0,.33,-.46),(.15,.10,.12)),.05)+.008*np.cos(z*52)*sm(.33,.25,y)
        return [(low(*sh),'ch'),(bel,'be'),(low(*rim,*(band if BAND else [])),'go'),(low(*tl),'ti'),(A(p),'sp'),(B_(p),'sd')]
    def ix(p):
        x,y,z=p;i=np.zeros(len(x),int);b=np.full(len(x),1e9)
        for k in range(7): th,_,_,_,_,zb,_=_arch(p,k);d=np.abs(z-zb-.047);q=d<b;b[q]=d[q];i[q]=(np.floor(th/STEP)+40+k*3)[q]
        return i*3
    def tone(p):
        z=p[2];t=np.zeros(len(z));b=np.full(len(z),1e9)
        for k in range(7): th,_,u,_,a,zb,_=_arch(p,k);d=np.where((z<a+.004)&(z>zb-.02),0,1.)+k*1e-3*0+np.where(u<0,9,0);q=d<b;b[q]=d[q];t[q]=(.10+.42*sm(.02,.60,u)+.34*(g_(th,.10)+g_(np.abs(th)-.73,.08)+.7*g_(np.abs(th)-1.28,.08))-.16*g_(np.abs(th)-.38,.14))[q]
        return t
    o=[];split(o,H,S,f,dict(ch=chitin(tone),be=JOINT(),go=GOLD,ti=tiles(ix),sp=A.mat(),sd=B_.mat()),(-.50,.17,-.64),(.50,.76,.37),(('ch','be'),4300),5200,cell=.0098,colour=.05,ao=.7);return o
def altar(H):
    c=(0,-.115);ST=((.205,.480,.578),(.153,.565,.650),(.104,.640,.722));br=[(s*.180,z) for s in(-1,1) for z in(-.27,.04)]
    def f(p):
        x,y,z=p;X,Zz=np.abs(x),np.abs(z-c[1]);m=np.maximum(X,Zz);n=np.minimum(X,Zz);st=[];go=[];ti=[];gm=[]
        for i,(w,a,b) in enumerate(ST):
            h=b-a;yy=y-a;row=np.floor(yy/(h*.42));ed=np.abs(yy/(h*.42)-row-.5)*h*.42;off=.5*(row%2);u=(n+off*.052)/.052;ed2=np.abs(u-np.floor(u)-.5)*.052;j=np.maximum(ed-h*.21+.0065,ed2-.026+.0055)
            d=box((x,y,z),(0,(a+b)/2,c[1]),(w,h/2,w),.008);st.append(d+.0065*sm(-.004,.003,j)-.006*(fbm(x*30+i*3,y*30,z*30,2)-.5))
            go.append(box((x,y,z),(0,b-.006,c[1]),(w*1.05,.0095,w*1.05),.005));go[-1]=np.maximum(go[-1],w*.90-m);st[-1]=low(st[-1],np.maximum(box((x,y,z),(0,b-.004,c[1]),(w*.93,.006,w*.93),.003),w*.40-m)+.004*(noise(x*26,z*26,y*3)-.5));go.append(low(*[egg((X,y,Zz),(w*1.0,b+.006,w*1.0),(.017,.020,.017))]))
            q=(n,y-(a+h*.42),m-w);e=np.sqrt((q[0]/(w*.30))**2+(q[1]/(h*.30))**2);go.append(np.maximum(np.maximum((np.abs(e-1.10)-.16)*h*.28,np.abs(q[2])-.010),-9));gm.append(np.sqrt((q[0]/(w*.27))**2+(q[1]/(h*.27))**2+((q[2]+.004)/.016)**2)*.016-.016)
        lad=[]      # лестница спереди
        for k in range(8): lad.append(box((x,y,z),(0,.488+k*.029,c[1]+.300-k*.0285),(.036,.024+k*.0*1,.022),.004))
        lad=np.maximum(low(*lad),-(z-c[1]-.09));rail=low(*[rod((X,y,z),(.046,.505,c[1]+.300),(.046,.735,c[1]+.075),.0095)])
        bowl=[];fl=[]
        for bx,bz in br:
            q=(x-bx,y,z-bz);R=np.hypot(q[0],q[2]);bowl+=[np.maximum(np.abs(R-np.interp(y,[.55,.585,.612,.630],[.010,.020,.040,.049]))-.006,np.maximum(.55-y,y-.630)),np.hypot(R-.049,y-.630)-.0068,np.maximum(R-.024+.006*np.cos(np.arctan2(q[2],q[0])*6),np.abs(y-.555)-.018)]
            fl.append(wisp((q[0]+.010*np.sin(y*40+bx*20),y,q[2]+.008*np.cos(y*34)),[.605,.632,.665,.715,.765],[0,.004,-.006,.008,0],[.030,.040,.030,.014,.001]))
        fl=np.minimum(fl[0],low(*fl[1:]));top=.722;cr=[((0,top,c[1]),(.02,1,.02),.215,.046)]+[((np.cos(t)*.030,top,c[1]+np.sin(t)*.030),(np.cos(t)*k,1,np.sin(t)*k),l,r) for t,k,l,r in((.3,.55,.120,.024),(1.5,.40,.145,.027),(2.7,.62,.105,.022),(3.9,.45,.135,.026),(5.2,.66,.110,.023))]
        soc=low(np.hypot(np.hypot(x,z-c[1])-.066,y-top-.010)-.0125,np.maximum(np.hypot(x,z-c[1])-.066,np.abs(y-top)-.010))
        return [(low(low(*st),lad),'st'),(low(*go,*bowl,rail,soc),'go'),(low(*gm),'tq'),(fl,'fl'),(low(*[crystal(p,a,tuple(np.array(a)+N_(d)*l),r,6,.42,i*1.1,.22) for i,(a,d,l,r) in enumerate(cr)]),'cr')]
    def fire(p): t=np.clip((p[1]-.61)/.15,0,1)[:,None];return mix(mix(rgb(0xFBFFD8),rgb(0xA6F53C),sm(.0,.45,t)),rgb(0x2E9A2A),sm(.5,1.,t))
    fm=Mat(fire,shine=.1,edge=0.);fm.lit=.98
    st=cloudy(0xF0CF92,0xB88A50,9);sm_=Mat(lambda p:st(p)*(.80+.36*fbm(p[0]*34,p[1]*34,p[2]*34,3))[:,None],shine=.1,edge=.9)
    return [shoot(H,S,f,dict(st=sm_,go=GOLD,tq=turq(),fl=fm,cr=glowgem(0x3C9A14,0x98F23C,0xF4FFC8,.80)),(-.25,.455,-.36),(.25,.955,.225),5400,.0082,colour=.05,ao=.5)]
# ================================================================ голова
def shield(p):
    x,y,z=p;zz=[.28,.300,.345,.400,.470,.530,.565,.585];w=np.interp(z,zz,[.250,.262,.268,.262,.243,.205,.165,.10]);h=np.interp(z,zz,[.19,.200,.212,.206,.178,.130,.090,.04]);th=np.arctan2(x/w,(y-Y0)/h);rho=np.sqrt((x/w)**2+((y-Y0)/h)**2);return (rho-1)*np.minimum(w,h)*.9,th
def crown(H):
    zc=.375;K=4.2;big=Shape(np.array(smooth([(0,-.06),(.050,-.02),(.066,.09),(.052,.20),(.024,.31),(0,.42),(-.024,.31),(-.052,.20),(-.066,.09),(-.050,-.02)],8))*K,420,2.05);L=[]
    for i in range(7): t=(i-3)*.37;L.append((np.array([np.sin(t)*.200,.505,zc+np.cos(t)*.078]),N_([np.sin(t)*.200,0,np.cos(t)*.110]),(.62,.52,.66,1.0,.66,.52,.62)[i]))
    def f(p):
        x,y,z=p;R=np.hypot(x/.206,(z-zc)/.082);d=(R-1)*.085;arc=np.maximum(d*1.,-9);front=(zc-.055-z)
        hoop=np.maximum(np.maximum(np.abs(d)-.010,np.abs(y-.515)-.030),front);bead_=low(np.hypot(d-.006,y-.545)-.0095,np.hypot(d-.006,y-.487)-.0095);th=np.arctan2(x/.206,(z-zc)/.082);bead_=np.maximum(bead_-.0022*np.cos(th*46),front);go=[hoop,bead_];cab=[];inn=[];pt=[]
        for i,(q,n,k) in enumerate(L):
            t=np.array([n[2],0,-n[0]]);u=(x-q[0])*t[0]+(z-q[2])*t[2];v=(y-q[1])/k;w=(x-q[0])*n[0]+(z-q[2])*n[2]-.030*np.sin(np.clip(v/.42,0,1)*2.6);kk=min(k*1.12,1.);D=big(u*K/kk,v*K)/K*kk;D=np.where(np.abs(v)>.47,.2,D);lens=np.maximum(np.abs(w)-np.minimum(.0055+np.clip(-D,0,.03)*.42,.018),D*.8)
            rib=np.maximum(np.hypot(w-.014,u)-.0075*np.clip(1.15-v/.40,0,1),np.maximum(.17-v,v-.40));edge=np.maximum(np.hypot(D+.006,w-.007)-.0060,-.03-v);go+=[rib,edge];pt.append(lens)
            c=(u,(v-.105)*k,w-.014);cab.append(egg(c,(0,0,0),(.0225,.034,.017)));go.append(np.sqrt((np.sqrt((c[0]/.0265)**2+(c[1]/.039)**2)-1)**2*.0011+c[2]**2)-.0070)
        for i in range(6): t=(i-2.5)*.37;go.append(ball(p,(np.sin(t)*.212,.560,zc+np.cos(t)*.092),.0165))
        ge=low(*[egg(p,(np.sin(t)*.215,.516,zc+np.cos(t)*.090),(.019,.0165,.019)) for t in np.arange(-3,4)*.37])
        return [(low(*go),'go'),(low(low(*cab),ge),'tq'),(low(*pt),'pt')]
    def pc(p): t=np.clip((p[1]-.50)/.36,0,1)[:,None];return mix(mix(rgb(0xB86A18),rgb(0xF6B436),sm(.0,.30,t)),rgb(0xFFF0B4),sm(.35,1.,t))*(.90+.2*fbm(p[0]*20,p[1]*9,p[2]*20,2))[:,None]
    return [shoot(H,'Head',f,dict(go=GOLD,tq=turq(),pt=Mat(pc,shine=.7,edge=.8)),(-.27,.44,.29),(.27,.945,.52),3500,.0078,colour=.05,ao=.45)]
def face(H):
    ho=lambda q:horn(q,[(.176,.545,.505),(.250,.590,.530),(.318,.665,.520),(.345,.760,.470),(.318,.850,.405)],[.046,.042,.033,.021,.002],13)
    def f(p):
        x,y,z=p;q=(np.abs(x),y,z);X=q[0];d,th=shield(p);d=d-gran(p,44,.007)*sm(.60,.52,z)-.010*g_(np.abs(th)-1.15,.09)*(.6+.4*np.sin(z*150))+.007*g_(th,.05)
        d=np.maximum(np.maximum(np.maximum(d,.315-y),.290-z),z-.592);sock=egg(q,(.112,.447,.566),(.066,.058,.060));d=np.maximum(d,-sock);d=blend(d,egg(q,(.135,.418,.505),(.070,.060,.060)),.012);d=np.maximum(d,-sock)
        # маска: переносица, крылья носа, верхняя губа, скулы
        nose=blend(rod(q,(0,.475,.592),(0,.408,.652),.024,.030),egg(q,(.030,.392,.652),(.026,.021,.024)),.018);nose=np.maximum(nose,-egg(q,(.032,.388,.676),(.0095,.0085,.020)));lip=horn(q,[(0,.366,.652),(.055,.368,.642),(.110,.380,.608),(.160,.408,.556),(.200,.446,.500)],[.021,.022,.024,.022,.006],11)
        ch=horn(q,[(.050,.408,.632),(.098,.398,.612),(.150,.420,.562),(.196,.470,.500)],[.012,.020,.020,.006],9);mask=blend(blend(nose,lip,.016),ch,.012)+.0032*np.sin((X*.8+y*1.1+z*.3)*150)*sm(.02,.06,X)
        br=horn(q,[(.022,.436,.632),(.075,.474,.622),(.135,.512,.588),(.190,.548,.520),(.232,.570,.450)],[.014,.030,.036,.030,.006],12)-.0045*np.abs(np.sin((X+y*.6)*60));br=blend(br,egg(q,(0,.462,.612),(.040,.030,.030)),.02)
        t=np.clip((y-.56)/.29,0,1);hn=ho(q)-.0042*np.sin(y*170+X*40)*(1-sm(.35,.62,t));col_=low(ringon(q,[(.176,.545,.505),(.250,.590,.530),(.318,.665,.520),(.345,.760,.470),(.318,.850,.405)],[.046,.042,.033,.021,.002],.03,.008,.0135),ringon(q,[(.176,.545,.505),(.250,.590,.530),(.318,.665,.520),(.345,.760,.470),(.318,.850,.405)],[.046,.042,.033,.021,.002],.12,.006,.0095))
        ge=egg(p,(0,.484,.632),(.024,.034,.018));bz=np.sqrt((np.sqrt((x/.029)**2+((y-.484)/.040)**2)-1)**2*.0011+(z-.628)**2)-.0080
        gum=np.maximum(horn(q,[(0,.350,.640),(.070,.352,.624),(.130,.368,.574)],[.016,.018,.012],7),-9)-.003*np.sin(X*130)
        hol=egg(p,(0,.335,.560),(.128,.050,.075));tt=[(.024,.350,.650,.058,.0125,.10),(.060,.352,.642,.050,.0115,.15),(.098,.362,.622,.098,.0170,.28),(.134,.376,.586,.056,.0120,.40)]
        te=low(*[horn(q,[(a,b,c),(a+.004,b-l*.45,c+.012),(a-.002*k,b-l,c+.002)],[r,r*.78,.0018],6) for a,b,c,l,r,k in tt])
        md=horn(q,[(.165,.372,.545),(.222,.350,.615),(.232,.318,.705),(.180,.296,.785),(.066,.286,.832)],[.036,.046,.039,.027,.0025],14)-.0035*np.sin(z*120+X*30)*(z<.70);th_=low(*[horn(q,[(a,b,c),(a-.034,b+.002,c+.006),(a-.052,b,c+.018)],[.014,.010,.0018],4) for a,b,c in((.205,.322,.690),(.186,.308,.740),(.140,.298,.785))]);md=low(md,th_)
        cf=low(ringon(q,[(.165,.372,.545),(.222,.350,.615),(.232,.318,.705),(.180,.296,.785),(.066,.286,.832)],[.036,.046,.039,.027,.0025],.36,.007,.0125),ringon(q,[(.165,.372,.545),(.222,.350,.615),(.232,.318,.705),(.180,.296,.785),(.066,.286,.832)],[.036,.046,.039,.027,.0025],.43,.005,.0085))
        return [(d,'ch'),(low(mask,br),'go'),(low(col_,bz,cf),'dg'),(hn,'hn'),(md,'md'),(ge,'tq'),(gum,'gu'),(hol,'ho'),(te,'bo')]
    def hc(p): t=np.clip((p[1]-.56)/.28,0,1)[:,None];return mix(mix(rgb(0x8A521A),rgb(0xF0AE34),sm(.0,.35,t)),rgb(0xFFF8E0),sm(.45,.95,t))*(.86+.28*fbm(p[0]*30,p[1]*12,p[2]*30,2))[:,None]
    def mc(p): t=np.clip((p[2]-.55)/.27,0,1)[:,None];a=chitin(lambda p:.40+.3*sm(.33,.38,p[1])).color(p);return mix(mix(a,np.broadcast_to(rgb(0xF0AE34),a.shape),sm(.42,.62,t)),rgb(0xFFFAE4),sm(.70,1.,t))
    ho_=Mat(0x14240C,shine=.1,glow=lambda p:(sm(.60,.52,p[2])*sm(.375,.335,p[1]))[:,None]*np.array([.45,.90,.18],F)*.9,edge=0.);ho_.warm=True
    return [shoot(H,'Head',f,dict(ch=chitin(lambda p:.22+.45*sm(.36,.50,p[1])+.30*g_(p[0],.03)+.25*g_(np.abs(p[0])-.16,.04)*sm(.38,.45,p[1]),3),go=GOLD,dg=DGOLD,hn=Mat(hc,shine=.5,edge=.5),md=Mat(mc,shine=.5,edge=.6),tq=turq(),gu=Mat(0x6A1E3C,shine=.5),ho=ho_,bo=BONE_),(-.37,.265,.285),(.37,.865,.85),7200,.0085,colour=.05,ao=.75)]
def jaw(H):
    def f(p):
        x,y,z=p;q=(np.abs(x),y,z);X=q[0];b=blend(egg(p,(0,.281,.556),(.142,.036,.100)),egg(p,(0,.272,.632),(.076,.030,.044)),.03)-gran(p,44,.005)*(y<.285);b=np.maximum(b,-egg(p,(0,.318,.590),(.105,.026,.075)))
        ch=blend(horn(q,[(0,.268,.676),(.050,.272,.664),(.105,.282,.620),(.146,.300,.545)],[.021,.022,.019,.006],9),rod(p,(0,.268,.668),(0,.226,.700),.021,.003),.012)+.003*np.sin(X*140)
        te=low(*[horn(q,[(a,.290,c),(a+.004,.290+l*.5,c+.010),(a,.290+l,c+.004)],[r,r*.78,.0018],6) for a,c,l,r in((.0,.668,.034,.011),(.042,.662,.066,.0135),(.080,.640,.046,.0115),(.112,.604,.060,.0125))]);to=egg((x,y-.010*np.sin(z*30),z),(0,.300,.600),(.052,.017,.068))+.006*g_(x,.008)
        return [(b,'ch'),(ch,'go'),(te,'bo'),(to,'ve')]
    return [shoot(H,'Maw',f,dict(ch=chitin(lambda p:.35+0*p[0],6),go=GOLD,bo=BONE_,ve=venom(.8)),(-.17,.215,.44),(.17,.375,.72),1500,.0082,colour=.05,ao=.8)]
# ================================================================ хвост
def tail(H,TP):
    o=[];TP=[V(*q) for q in TP]
    for i in range(4):
        p0,p1=TP[i],TP[i+1];d=N_(p1-p0);n=np.cross(d,V(1,0,0));n*=-1 if n@V(0,1,-1)<0 else 1;fr=frame3(p0,p1,n);L=fr[4];w=.138-.011*i;sp=[]
        for u,l in((.34,.082),(.80,.110)):
            for s in(-1,1): e=p0+d*L*u+(n*.86+V(s*.50,0,0))*w*(1.04 if u<.5 else 1.0);sp.append((e,n+V(s*.30,0,0),l,.021,d*.045))
        SP_=Spines(sp)
        def f(p,fr=fr,L=L,w=w,SP_=SP_):
            x,v,t=loc(p,fr);u=t/L;th=np.arctan2(x,v);r=np.hypot(x,v);R=w*np.interp(u,[0,.05,.16,.38,.62,.80,.90,.97,1.02],[.60,.80,.97,1.05,1.05,1.08,1.16,1.14,.98]);a=np.abs(th);ke=low(*[-g_(a-c,.115) for c in(.46,1.18,1.95,2.72)])*-1;cr=.55+.45*SAW*np.sin(t*150)
            d=r-R-.017*ke*cr*sm(.06,.18,u)*(1-sm(.88,.93,u))+.010*g_(th,.16)*sm(.1,.2,u)-gran(p,46,.005)*(1-ke);d=np.maximum(np.maximum(d,-t+.004),t-L*1.0)*.9
            rim=np.hypot(r-R*.985,t-L*.955)-.0165;b0,b1=.475*L,.625*L;bm=(b0+b1)/2;bw=(b1-b0)/2;q=r-w*1.13;band=np.maximum(np.abs(t-bm)-bw,np.abs(q)-.009);ed=low(np.hypot(q-.010,t-b0)-.0110,np.hypot(q-.010,t-b1)-.0110);st=2*np.pi/12;j=th/st;fr_=np.abs(j-np.floor(j)-.5);tl=np.maximum(np.maximum(np.abs(t-bm)-bw+.011,q-.0215),(fr_-.38)*st*w)
            jo=egg((x,v,t-L*1.0),(0,0,0),(w*.80,w*.80,.050))+.006*np.cos(t*150)
            return [(d,'ch'),(jo,'jo'),(low(rim,band,ed) if BAND else rim,'go'),(tl,'ti'),(SP_(p),'sp')]
        def tone(p,fr=fr,L=L): x,v,t=loc(p,fr);u=t/L;th=np.arctan2(x,v);return .12+.40*sm(.02,.35,u)*(1-.5*sm(.35,.48,u))+.25*sm(.62,.9,u)+.36*sum(g_(np.abs(th)-c,.13) for c in(.46,1.18,1.95))-.10*g_(th,.2)-.9*sm(.955,.985,u)
        ix=lambda p,fr=fr,i=i:(np.floor(np.arctan2(*loc(p,fr)[:2])/(2*np.pi/12))+24+i)*3
        c=(p0+p1)/2;h=np.abs(p1-p0)/2+.10+w*1.05;split(o,H,f'Tail{i}',f,dict(ch=chitin(tone,i*2.),jo=JOINT(),go=GOLD,ti=tiles(ix),sp=SP_.mat()),c-h,c+h,(('ch','jo'),1000),1000,cell=.0092,colour=.05,ao=.7)
    # луковица с ядом: тёмные рёбра держат прозрачные пузыри, на конце крюк в золотой оправе
    e=TP[4];q0,q1=e+V(0,-.02,-.05),e+V(0,.045,.29);fr=frame3(q0,q1,(0,1,0));L=fr[4];win=[((s*.105,-.004,.150),(.080,.062,.088)) for s in(-1,1)]+[((0,-.095,.155),(.062,.070,.090)),((0,.105,.185),(.034,.05,.050))];sp=Spines([(e+V(s*.066,.105,.02),(s*.45,.9,-.25),.130,.026,(0,.0,-.05)) for s in(-1,1)]+[(e+V(s*.040,.128,.12),(s*.30,1,-.1),.085,.019,(0,0,-.03)) for s in(-1,1)])
    def f(p):
        x,v,t=loc(p,fr);u=t/L;r=np.hypot(x,v);th=np.arctan2(x,v);R=.134*np.interp(u,[-.02,0,.07,.20,.40,.60,.76,.88,.97,1.05],[.2,.42,.68,.95,1.08,1.04,.84,.62,.50,.45]);q=(x,v,t);wd=low(*[egg(q,c,h) for c,h in win]);sh=r-R-.006*np.cos(th*9)*sm(.05,.2,u)-gran(p,46,.005);sh=np.maximum(np.maximum(sh,-t),t-L*1.0)*.9;sh=np.maximum(sh,-wd)
        bz=np.maximum(np.hypot(np.maximum(wd,-wd),r-R-.002)-.0105,-9);inn=np.maximum((r-R*.965-.012*np.clip(-wd/.04,0,1)),np.maximum(-t+.02,t-L*.95))
        co=low(np.hypot(r-.066,t-L*.97)-.0170,np.hypot(r-.070,t-L*.90)-.0110,np.maximum(np.abs(r-.068)-.010,np.abs(t-L*.94)-.024));cl=low(*[horn(q,[(np.sin(a)*.070,np.cos(a)*.070,L*.95),(np.sin(a)*.074,np.cos(a)*.074,L*1.06),(np.sin(a)*.056,np.cos(a)*.056,L*1.18)],[.015,.012,.002],5) for a in np.arange(5)*2*np.pi/5])
        E_=lambda a,b,c:tuple(e+V(a,b,c));hk=horn(p,[E_(0,.045,.255),E_(0,.050,.35),E_(0,.000,.435),E_(0,-.110,.468),E_(0,-.215,.440),E_(0,-.305,.385)],[.058,.056,.046,.031,.017,.0025],18)+.007*g_(x,.012)*(p[2]>e[2]+.36);dr=low(egg(p,E_(0,-.300,.392),(.017,.036,.017)),egg(p,E_(.004,-.372,.386),(.011,.018,.011)))
        return [(sh,'ch'),(inn,'ve'),(low(bz,co,cl),'go'),(hk,'hk'),(dr,'dr'),(sp(p),'sp')]
    def hc(p): a=np.stack(p,1)-e;t=np.clip((.06-a[:,1])/.33,0,1)[:,None];return mix(mix(rgb(TIPS[0]),rgb(TIPS[1]),sm(.0,.40,t)),rgb(0xA6F046),sm(.62,.95,t))
    split(o,H,'Tail4',f,dict(ch=chitin(lambda p:.30+.30*sm(-.05,.12,p[1]-e[1])+.18*np.cos(np.arctan2(p[0],p[1]-e[1]-.02)*9),9.),ve=venom(.85),go=GOLD,hk=Mat(hc,shine=.6,edge=.4),dr=venom(1.),sp=sp.mat()),e+V(-.20,-.42,-.09),e+V(.20,.30,.54),(('ch','ve'),1300),1700,cell=.0088,colour=.05,ao=.7);return o
# ================================================================ клешни и ноги (левые; правые зеркалом)
def claw(H,k=1.18):
    P=lambda x,y,z:np.array([.53+(x-.53)*k,.37+(y-.37)*k,.60+(z-.60)*k]);o=[]
    fr=frame3(P(.525,.37,.585),P(.550,.378,1.0),(0,1,0));L=fr[4];w=.165*k;FX=[P(*q) for q in((.610,.382,.90),(.680,.390,1.04),(.676,.382,1.19),(.620,.372,1.285),(.540,.364,1.350))];PN=[P(*q) for q in((.462,.384,.90),(.386,.392,1.03),(.392,.384,1.16),(.438,.374,1.25),(.505,.366,1.315))]
    X,Yv,T=fr[1],fr[2],fr[3];at=lambda u,th,q:fr[0]+T*L*u+(X*np.sin(th)*q+Yv*np.cos(th)*q*.80);sx=1 if X[0]>0 else -1
    sp=[(at(u,0,w*1.02),Yv+X*.0,l,.026*k,-T*.050) for u,l in((.34,.095),(.52,.125),(.70,.095))]+[(at(u,sx*1.25,w*1.02),X*sx+Yv*.35,l,.022*k,-T*.040) for u,l in((.38,.080),(.60,.092),(.78,.066))];A=Spines(sp)
    def fing(q,Pt,sg,nn):
        d=horn(q,Pt,[.074*k,.074*k,.054*k,.032*k,.0028],15);x,y,z=q;d=d-.0045*np.sin(z*95)*(z<P(0,0,1.16)[2])-gran(q,46,.004);te=[]
        c=np.array(Pt);uu=np.linspace(0,1,len(c));S_=lambda t:np.array([np.interp(t,uu,c[:,i]) for i in range(3)])
        for t,l,r in nn: b=S_(t);R=np.interp(t,uu,[.074*k,.074*k,.054*k,.032*k,.003]);e=b+[sg*R*.80,0,0];te.append(horn(q,[tuple(e-[sg*.02,0,0]),tuple(e+[sg*l*.55,.0,l*.10]),tuple(e+[sg*l,0,l*.38])],[r,r*.75,.002],4))
        return d,low(*te)
    TT=((.20,.034,.018),(.32,.052,.023),(.44,.038,.018),(.55,.050,.021),(.66,.032,.016),(.77,.028,.013),(.87,.018,.010))
    def fc(p):      # пальцы: хитин, дальше золото, кончик светлый
        if FING: return FING(p,P)
        t=np.clip((p[2]-P(0,0,.98)[2])/(P(0,0,1.33)[2]-P(0,0,.98)[2]),0,1)[:,None];a=chitin(lambda p:.34+.35*sm(P(0,.36,0)[1],P(0,.44,0)[1],p[1]),4.).color(p);return mix(mix(a,rgb(0xEFA92E)*(.85+.3*fbm(p[0]*26,p[1]*26,p[2]*26,2))[:,None],sm(.34,.56,t)),rgb(0xFFF8E0),sm(.70,1.,t))
    fm=Mat(fc,shine=.6,edge=.7)
    def f(p):
        x,v,t=loc(p,fr);u=t/L;vv=v/.80;r=np.hypot(x,vv);th=np.arctan2(x,vv);R=w*np.interp(u,[-.02,0,.06,.18,.36,.56,.74,.88,.97,1.02],[.30,.46,.68,.92,1.06,1.07,.97,.82,.64,.45]);a=np.abs(th);ke=g_(th,.10)+g_(a-.62,.09)+.8*g_(a-1.25,.09)+.5*g_(a-2.1,.12);cr=.60+.40*np.sin(t*120)
        d=r-R-.016*ke*cr*sm(.28,.40,u)*(1-sm(.82,.95,u))-gran(p,42,.008)*(1-np.clip(ke,0,1))*sm(.25,.35,u);d=np.maximum(np.maximum(d,-t),t-L*1.02)*.84;kn=low(*[egg((x,vv,t),(np.sin(q)*w*1.04,np.cos(q)*w*1.04,L*uu),(.020,.020,.020)) for q,uu in((.32,.44),(-.32,.44),(.32,.64),(-.32,.64),(.95,.52),(-.95,.52),(.95,.72),(-.95,.72))]);d=blend(d,kn,.012)
        d1,te=fing(p,FX,-1,TT);d=low(d,np.maximum(d1,P(0,0,.90)[2]-p[2]-.02)+0*d)if False else d
        b0,b1=.045*L,.225*L;bm=(b0+b1)/2;bw=(b1-b0)/2;Rb=w*np.interp(u,[.0,.05,.13,.22,.30],[.72,.80,.93,1.04,1.10]);q=(r-Rb)*.86;band=np.maximum(np.abs(t-bm)-bw,np.abs(q)-.009);ed=low(np.hypot(q-.008,t-b0)-.0120,np.hypot(q-.008,t-b1)-.0135);st=2*np.pi/14;j=th/st;fr_=np.abs(j-np.floor(j)-.5);tl=np.maximum(np.maximum(np.abs(t-bm)-bw+.015,q-.0245),(fr_-.39)*st*w*.86)
        ck=np.hypot(r-w*.80,t-L*.925)*.85-.0135
        return [(d,'ch'),(d1,'fi'),(te,'bo'),(low(band,ed,ck) if BAND else low(ed,ck),'go'),(tl,'ti'),(A(p),'sp')]+([(egg(p,tuple(P(.480,.384,.905)),(.083*k,.073*k,.066*k))+.0035*np.cos(p[2]*210),'jo')] if FING else [])          # мягкая перепонка под подвижным пальцем
    def tone(p): x,v,t=loc(p,fr);u=t/L;th=np.arctan2(x,v/.8);a=np.abs(th);return .16+.34*sm(.24,.55,u)*(1-.4*sm(.8,.97,u))+.40*(g_(th,.12)+g_(a-.62,.11)+.8*g_(a-1.25,.11)+.4*g_(a-2.1,.14))
    ix=lambda p:(np.floor(np.arctan2(loc(p,fr)[0],loc(p,fr)[1]/.8)/(2*np.pi/14))+28)*3
    t=[];split(t,H,'Fore.L',f,dict(ch=chitin(tone,4.),fi=fm,bo=BONE_,go=GOLD,ti=tiles(ix),sp=A.mat(),jo=JOINT()),(.28,.13,.55),(.86,.68,1.52),(('ch','fi'),2000),1500,cell=.0108,colour=.05,ao=.7);o+=[('Fore',i) for i in t]
    def g(p):
        d,te=fing(p,PN,1,TT);b=egg(p,tuple(P(.470,.384,.93)),(.074*k,.066*k,.074*k))-gran(p,46,.004);return [(low(d,b),'fi'),(te,'bo'),(ringon(p,PN,[.074*k,.074*k,.054*k,.032*k,.0028],.16,.006,.0125),'go')]
    o.append(('Pinch',shoot(H,'Pinch.L',g,dict(fi=fm,bo=BONE_,go=GOLD),(.24,.24,.86),(.62,.53,1.48),1150,.0108,colour=.05,ao=.7)))
    B_=Spines([((.29,.462,.375),(0,1,-.25),.100,.022,(0,0,-.030)),((.40,.476,.452),(.1,1,-.2),.110,.022,(0,0,-.030))])
    def h(p):
        d=horn(p,[(.15,.320,.310),(.28,.388,.375),(.41,.402,.465),(.515,.362,.555)],[.050,.080,.086,.056],12);x,y,z=p;s=(x*.8+z*.6);d=d-gran(p,46,.006)-.012*g_(y-.395-.12*(x-.2)*0-.07,.016)*(.6+.4*np.sin(s*140));go=low(ringon(p,[(.15,.320,.310),(.28,.388,.375),(.41,.402,.465),(.515,.362,.555)],[.050,.080,.086,.056],.24,.005,.0115),ringon(p,[(.15,.320,.310),(.28,.388,.375),(.41,.402,.465),(.515,.362,.555)],[.050,.080,.086,.056],.86,.006,.0125),ringon(p,[(.15,.320,.310),(.28,.388,.375),(.41,.402,.465),(.515,.362,.555)],[.050,.080,.086,.056],.93,.004,.0090));jo=egg(p,(.525,.362,.568),(.072,.068,.072))+.005*np.cos(s*170)
        return [(d,'ch'),(jo,'jo'),(go,'go'),(B_(p),'sp')]
    o.append(('Arm',shoot(H,'Arm.L',h,dict(ch=chitin(lambda p:.26+.45*sm(.36,.47,p[1]),7.),jo=JOINT(),go=GOLD,sp=B_.mat()),(.10,.24,.24),(.62,.62,.66),950,.0108,colour=.05,ao=.7)));return o
def legs(H,r):
    o=[]
    for i,z in enumerate((.24,.06,-.12,-.30)):
        u=np.array(r.pos[r.i(f'Up{i}.L')],float);q_=np.array(r.pos[r.i(f'Lo{i}.L')],float);f0=V(.86,.0,z+(.34,.10,-.18,-.42)[i]);d=f0-q_;PU=[u*1.05-q_*.05,u*.62+q_*.38+V(0,.055,0),u*.24+q_*.76+V(0,.048,0),q_+V(0,.004,0)];PL=[q_,q_+d*.28+V(.058,.052,0),q_+d*.62+V(.050,.032,0),q_+d*.86+V(.014,.006,0),f0];A=Spines([(u*(1-t)+q_*t+V(0,.100-.02*abs(t-.5),0),(0,1,-.15),l,.0165,(.02,0,-.012)) for t,l in((.34,.055),(.62,.066))]);B_=Spines([(q_+d*g+V(.078,.052,0),(1,.55,0),l,.0150,(.0,.022,0)) for g,l in((.24,.056),(.44,.062),(.62,.046))])
        def f(p,PU=PU,A=A,u=u,q_=q_):
            x,y,z=p;dd=horn(p,PU,[.044,.067,.062,.043],11);t=((x-u[0])*(q_[0]-u[0])+(z-u[2])*(q_[2]-u[2]))/((q_[0]-u[0])**2+(q_[2]-u[2])**2);top=u[1]+(q_[1]-u[1])*t+.050*np.sin(np.clip(t,0,1)*np.pi);dd=dd-gran(p,46,.005)-.010*np.exp(-((z-u[2]-(q_[2]-u[2])*t)/.014)**2)*(y>top)*(.6+.4*np.sin(x*150));return [(dd,'ch'),(low(ringon(p,PU,[.044,.067,.062,.043],.86,.005,.0105),ringon(p,PU,[.044,.067,.062,.043],.94,.004,.0085)),'go'),(A(p),'sp')]
        def g(p,PL=PL,B_=B_,q_=q_,d=d):
            x,y,z=p;dd=horn(p,PL,[.038,.050,.036,.018,.003],15);t=np.clip(((x-q_[0])*d[0]+(y-q_[1])*d[1]+(z-q_[2])*d[2])/(d@d),0,1);dd=dd-gran(p,46,.004)*(t<.6)-.0035*np.sin(t*95)*(t>.55)*(t<.85);jo=egg(p,tuple(q_+V(0,.006,0)),(.050,.047,.050))+.004*np.cos(y*190);return [(dd,'lg'),(jo,'jo'),(ringon(p,PL,[.038,.050,.036,.018,.003],.55,.004,.0085),'go'),(B_(p),'sp')]
        def lc(p,q_=q_,d=d): t=np.clip(((p[0]-q_[0])*d[0]+(p[1]-q_[1])*d[1]+(p[2]-q_[2])*d[2])/(d@d),0,1)[:,None];a=chitin(lambda p:.42+.0*p[0],i*1.).color(p);return mix(mix(a,np.broadcast_to(rgb(TIPS[0]),a.shape),sm(.46,.64,t)),rgb(TIPS[1]),sm(.74,1.,t))
        jm=JOINT();lo=np.minimum(u,q_)-[.06,.09,.08];hi=np.maximum(u,q_)+[.06,.19,.08];o.append((f'Up{i}',shoot(H,f'Up{i}.L',f,dict(ch=chitin(lambda p,u=u,q_=q_:.20+.55*sm(-.02,.10,p[1]-u[1]-(q_[1]-u[1])*np.clip((np.abs(p[0])-u[0])/(q_[0]-u[0]),0,1)),i*3.),go=GOLD,sp=A.mat()),lo,hi,540,.0100,colour=.06,ao=.7)))
        lo=np.minimum(q_,f0)-[.06,.01,.08];hi=np.maximum(q_,f0)+[.14,.12,.08];o.append((f'Lo{i}',shoot(H,f'Lo{i}.L',g,dict(lg=Mat(lc,shine=.6,edge=.7),jo=jm,go=GOLD,sp=B_.mat()),lo,hi,640,.0100,colour=.06,ao=.7)))
    return o
def king(H,TP):
    """части Царя: туловище, алтарь, голова, челюсть, хвост и левые конечности; правые получаются зеркалом"""
    pair=claw(H)+legs(H,H);solo=back(H)+altar(H)+crown(H)+face(H)+jaw(H)+tail(H,TP);R=pour([i for _,i in pair]+solo);n=len(pair);return R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]
