"""Головные уборы героев: шлем-дракон, чалма и повязка, маска с клювом, треуголка, венцы, капюшон, шляпа. Каждая вещь задана формулой и отлита как снаряжение (forge.cast).
Размеры в метрах, в осях героя: лицо смотрит в +z, макушка черепа на 1.83, середина лица на 1.72. Новая вещь: функция под @crown(имя, границы, треугольники)."""
import numpy as np,forge
from kiln import *
from armory import scale_mat,LEATHER,VOID
K=.25;Y0=1.74;F=np.float32      # чертёж вчетверо крупнее головы: рельеф и тени в материалах рассчитаны на вещь размером около единицы
P_=lambda c:(c[0]/K,(c[1]-Y0)/K,c[2]/K)
low=lambda *a:np.minimum.reduce(a)
class In:
    """точки чертежа и формы в метрах; q — то же, отражённое: одна формула на обе стороны"""
    P=staticmethod(P_);Y0=Y0
    def __init__(s,p): s.p=p;s.q=(abs(p[0]),p[1],p[2]);s.x,s.y,s.z=p[0]*K,p[1]*K+s.Y0,p[2]*K
    def egg(s,c,r,two=False): return egg(s.q if two else s.p,s.P(c),tuple(v/K for v in r))
    def rod(s,a,b,ra,rb=None,two=False): return rod(s.q if two else s.p,s.P(a),s.P(b),ra/K,None if rb is None else rb/K)
    def horn(s,P,R,n=9,two=False): return horn(s.q if two else s.p,[s.P(c) for c in P],[r/K for r in R],n)
    def thorn(s,a,b,r,two=False): return rod(s.q if two else s.p,s.P(a),s.P(b),r/K,.006)
    def crystal(s,a,b,r,n=6,tip=.35,turn=0.,taper=.15,sx=1.,two=False): return crystal(s.q if two else s.p,s.P(a),s.P(b),r/K,n,tip,turn,taper,sx)
    def band(s,y,h,r,th,zk=1.09,zc=-.004,tilt=0.,rnd=.004):
        """обруч вокруг головы: середина на высоте y, полувысота h, радиус r, толщина th; tilt поднимает лоб"""
        R=np.hypot(s.x,(s.z-zc)/zk)-r;Y=s.y-y-tilt*(s.z-zc);a=abs(R)-th+rnd;b=abs(Y)-h+rnd;return (np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2)+np.minimum(np.maximum(a,b),0)-rnd)/K*.95
    def a(s,zc=-.004): return np.arctan2(s.x,s.z-zc)
ITEMS={}
def crown(name,lo,hi,tris,**kw):
    def put(f): ITEMS[name]=(f,lo,hi,tris,kw);return f
    return put
def make(H,name,bone='Head'):
    f,lo,hi,tris,kw=ITEMS[name];m={};g=f(m);g_=lambda p:g(In(p))
    return forge.cast(H,bone,g_,m,(np.eye(3)*K,np.array([0,Y0,0])),P_(lo),P_(hi),tris,kw.get('cell',.014),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief')})
def bright(col,lit): m=Mat(col,shine=.9);m.lit=lit;return m
def hornmat(root,mid,tip,axis,a,b): return Mat(lambda p:mix(mix(rgb(root),rgb(mid),sm(0,.45,np.clip((axis(p)-a)/(b-a),0,1))[:,None]),rgb(tip),sm(.45,1,np.clip((axis(p)-a)/(b-a),0,1))[:,None]),shine=.5,rise=lambda p:.010*np.sin(axis(p)*34))
def cloth(a,b,f=3.,shine=.12): return Mat(cloudy(a,b,f),shine=shine,edge=.35)
IRON=Mat(0x6A6470,metal=True,rise=hammered(),rough=.3);SILVER=Mat(0xCFCBE0,metal=True,rise=hammered(.5),rough=.2)
# ================================================================ Булат: голова дракона
@crown('dragon',(-.27,1.55,-.26),(.27,2.21,.30),10500,cell=.0145)
def dragon(m):
    m.update(red=scale_mat(0xD03020,0x7E1418,8.5,shine=.5),plate=Mat(cloudy(0xC22A20,0x8A121A,4),shine=.6),jaw=Mat(cloudy(0x3E3230,0x1E1716,4),shine=.6),void=VOID,hot=bright(lambda p:mix(rgb(0x1A0A0C),rgb(0xB8431A),sm(.42,.10,p[2])[:,None]),.35),eye=bright(lambda p:mix(rgb(0xFF9A1C),rgb(0xFFF2A0),sm(.085,.020,np.hypot(abs(p[0])-.285,(p[1]-.200)*1.5))[:,None]),1.),bone=BONE,gold=GOLD,
        horn=hornmat(0x34241E,0x86643E,0xDCC290,lambda p:p[1]-abs(p[0])*.2,.40,1.85),spike=hornmat(0x3A2A30,0x9A744E,0xF2E2BE,lambda p:abs(p[0])*1.0-p[2]*.8,.55,1.25))
    old=m['red'].rise;m['red'].rise=lambda p:old(p)*(.30-.18*sm(.45,.80,p[2]))
    T=[(.012,.250,.026,.0105),(.030,.236,.038,.0135),(.045,.204,.024,.0110),(.056,.170,.029,.0115),(.066,.136,.019,.0095)]
    P=[(.092,1.855,-.010),(.158,1.925,-.045),(.205,2.012,-.108),(.208,2.105,-.160),(.170,2.190,-.172)];Rh=[.046,.042,.033,.021,.002]
    t=np.linspace(0,1,41);Hc=np.stack([np.interp(t,np.linspace(0,1,41),__import__('scipy.interpolate',fromlist=['x']).PchipInterpolator(np.linspace(0,1,5),np.array(P)[:,k])(t)) for k in range(3)],1);Hr=np.interp(t,np.linspace(0,1,5),Rh)
    def s(i):
        E_,R_,x=i.egg,i.rod,i.x
        hd=blend(E_((0,1.780,-.045),(.122,.116,.150)),E_((.076,1.728,.014),(.056,.062,.098),True),.12);sn=blend(rod((i.p[0],i.p[1]*1.12-.02,i.p[2]),P_((0,1.768,.09)),P_((0,1.750,.205)),.078/K,.050/K),E_((0,1.752,.232),(.050,.034,.036)),.08);sn=blend(sn,E_((.028,1.768,.240),(.020,.017,.022),True),.05)
        hd=blend(hd,sn,.12);hd=blend(hd,R_((.0,1.822,.150),(.0,1.880,.030),.022,.030),.06);hd=blend(hd,low(R_((.022,1.800,.180),(.068,1.824,.150),.018,.024,True),R_((.068,1.824,.150),(.132,1.868,.030),.024,.021,True)),.05)
        hd=cut(hd,low(E_((.027,1.764,.266),(.009,.008,.016),True),E_((.070,1.792,.152),(.040,.023,.048),True)));hd=cut(hd,low(E_((0,1.690,.190),(.096,.030,.120)),E_((0,1.640,.10),(.13,.050,.16))))
        br=low(E_((.028,1.768,.240),(.001,.001,.001),True)+9,E_((0,1.90,-.10),(.001,.001,.001))+9)
        bh=low(*[i.thorn((a,b,c),(a+d,b+e,c+f),r,True) for a,b,c,d,e,f,r in((.052,1.830,.158,.008,.026,-.014,.013),(.080,1.846,.132,.018,.034,-.026,.016),(.106,1.862,.092,.030,.040,-.040,.018),(.126,1.870,.044,.044,.040,-.056,.018),(.108,1.790,.090,.040,.010,-.040,.016),(.112,1.750,.072,.050,-.004,-.046,.017),(.112,1.712,.050,.046,-.018,-.044,.015))])
        jw=blend(rod((i.p[0]*.90,i.p[1]*1.25+.09,i.p[2]),P_((0,1.660,.04)),P_((0,1.652,.196)),.072/K,.046/K),E_((.084,1.690,.005),(.040,.055,.060),True),.08);jw=cut(jw,E_((0,1.706,.165),(.056,.038,.095)));nk=E_((0,1.675,-.055),(.118,.100,.100))
        tt=low(*[i.thorn((a,1.718-.010*(b<.2)+.004*(b>.24),b),(a*1.03,1.718-l,b+.004),r,True) for a,b,l,r in T],*[i.thorn((a,1.668,b),(a*1.02,1.668+l,b+.004),r,True) for a,b,l,r in((.020,.222,.032,.0115),(.041,.198,.024,.0100),(.053,.162,.021,.0090))])
        h=i.horn(P,Rh,12,True);rg=[]
        for k in(5,9,14): c=Hc[k];d=Hc[k+1]-Hc[k-1];d/=np.linalg.norm(d);v=[abs(i.x)-c[0],i.y-c[1],i.z-c[2]];l=v[0]*d[0]+v[1]*d[1]+v[2]*d[2];q=np.sqrt(np.maximum(v[0]**2+v[1]**2+v[2]**2-l*l,0))-Hr[k];rg.append((np.sqrt(np.maximum(abs(q)-.003,0)**2+np.maximum(abs(l)-(.006 if k!=9 else .003),0)**2)-.0035)/K*.9)
        sp=low(*[i.horn([(.112,y,z),(.112+L*.6,y+.006-.012*k,z-L*.40),(.112+L*.92,y+.045-.034*k,z-L*1.10)],[r,r*.72,.0016],6,True) for k,(y,z,L,r) in enumerate(((1.795,-.050,.112,.028),(1.735,-.045,.100,.025),(1.678,-.040,.080,.021)))])
        cr=low(*[i.thorn((0,1.905-.085*u*u*1.25,.060-.235*u),(0,1.985-.020*u-.085*u*u*1.25,-.010-.270*u),.026-.006*u) for u in np.linspace(0,1,6)])
        nh=i.horn([(0,1.775,.212),(0,1.815,.238),(0,1.866,.230)],[.024,.016,.0012],6);ch=low(i.horn([(0,1.648,.186),(0,1.606,.208),(0,1.560,.198)],[.021,.014,.0012],6),*[i.horn([(a,1.655,b),(a+.022,1.632,b-.004),(a+.040,1.622,b-.026)],[.0135,.0095,.0010],6,True) for a,b in((.052,.120),(.066,.070),(.074,.020))])
        return [(hd,'red'),(low(br,bh),'plate'),(jw,'jaw'),(nk,'jaw'),(E_((0,1.690,.075),(.062,.022,.085)),'hot'),(blend(E_((.066,1.789,.121),(.029,.0170,.026),True),R_((.048,1.783,.142),(.088,1.799,.102),.0100,.0085,True),.02),'eye'),(tt,'bone'),(low(nh,ch),'bone'),(h,'horn'),(low(sp,cr),'spike'),(low(*rg),'gold')]
    return s
# ================================================================ Вихрь: чалма и повязка
def roll(i,c,R,r,tx=0.,tz=0.,zk=1.05,fold=5,dep=.0022,flat=.86):
    """виток ткани: наклонённое кольцо с продольными складками"""
    x,y,z=i.x-c[0],i.y-c[1]-tx*(i.z-c[2])-tz*(i.x-c[0]),(i.z-c[2])/zk;q=np.hypot(x,z)-R;a=np.arctan2(y,q);w=np.arctan2(x,z);d=np.hypot(q,y/flat)-r-dep*np.sin(a*fold+w*2.5+tx*30)-.0016*np.sin(w*5+tz*40)
    return d/K*.80
@crown('turban',(-.21,1.60,-.22),(.21,2.00,.22),6400,cell=.0125)
def turban(m):
    """высокий тюрбан, как на портрете: широкие полосы ложатся наискось и перекрещиваются под камнем, к верху шире"""
    m.update(cream=cloth(0xFFF6DE,0xDCC8A0,5.),pale=cloth(0xF2E4C2,0xCFB98E,5.),ind=cloth(0x3C56C4,0x24348C,5.),gold=GOLD,gem=bright(0x86D2FA,.50))
    W=lambda i,y,R,r,tx,tz,fl=1.45,fold=4,dep=.0016: roll(i,(0,y,-.008),R,r,tx,tz,1.06,fold,dep,fl)
    def s(i):
        top=i.egg((0,1.858,-.012),(.126,.080,.132));dm=i.egg((0,1.908,-.014),(.092,.050,.096));cap=low(i.egg((0,1.735,-.082),(.098,.115,.060)),i.egg((0,1.812,-.010),(.116,.050,.122)))
        A=low(W(i,1.786,.115,.0255,-.02,.06),W(i,1.822,.131,.0280,-.06,.26),W(i,1.880,.106,.0280,.02,-.17));C=low(W(i,1.816,.128,.0275,.02,-.28),W(i,1.856,.128,.0280,.04,.15))
        B=low(W(i,1.838,.1345,.0220,.02,-.24,1.20),W(i,1.872,.1275,.0195,-.05,.22,1.20),np.maximum(dm-.0012/K,(abs(.42*i.x+.91*(i.z+.012))-.030)/K))          # поверх макушки синяя лента, а не круг: сверху круг читался мишенью
        c=(0,1.838,.166);x,y,z=i.x*1.14,(i.y-c[1])*1.14,i.z-c[2];el=np.hypot(x/.82,y);oc=np.maximum.reduce([x/.82*np.cos(t+.3927)+y*np.sin(t+.3927) for t in np.arange(8)*np.pi/4])
        bez=np.maximum(np.maximum(oc-.0520,-(oc-.0345)),abs(z)-.0105+.25*np.maximum(oc-.045,0))/K*.8;back=np.maximum(oc-.040,abs(z+.006)-.008)/K*.8
        g=np.maximum(np.maximum.reduce([x/.82*np.cos(t)+y*np.sin(t) for t in np.arange(8)*np.pi/4])-.0365+np.maximum(z-.002,0)*1.0,np.maximum(z-.021,-z-.004))/K*.62
        kn=low(*[i.horn([(.0,1.800,-.140),(s_*.030,1.770,-.172),(s_*.040,1.700,-.182)],[.026,.024,.010],6) for s_ in(-1,1)])
        return [(low(top,A,dm),'cream'),(B,'ind'),(low(C,cap,kn),'pale'),(low(bez,back),'gold'),(g,'gem')]
    return s
@crown('veil',(-.13,1.46,-.10),(.13,1.75,.21),2400,cell=.0095)
def veil(m):
    m.update(ind=cloth(0x3A54C4,0x26388E,4.),hem=cloth(0x4A66D2,0x3850B0,4.))
    def base(i):
        x,y,z=i.x,i.y,i.z;ax=np.sqrt(x*x+.00006);d=blend(i.egg((0,1.655,.040),(.103,.066,.106)),i.rod((0,1.680,.120),(0,1.640,.128),.013,.022),.12)
        # косынка: два полотна сходятся ребром от переносицы к острому концу на груди
        w=.104*sm(1.478,1.655,y)**.80+.004;zs=.151-.06*np.maximum(1.66-y,0)-.10*np.maximum(y-1.665,0)-.62*ax-2.2*ax*ax;lo=np.maximum(np.maximum(z-zs,zs-.016-z)*.80,np.maximum(ax-w,np.maximum(1.486-y,y-1.668)))/K
        d=blend(d,lo,.09);ang=np.arctan2(y-1.700,abs(x)+.010);f=.0026*np.sin(ang*9+abs(x)*20)*sm(.02,.07,np.hypot(x,y-1.69));return d-f/K
    def s(i):
        top=1.6735-.02*np.maximum(abs(i.x)-.020,0)+.010*sm(.026,.0,abs(i.x));d=base(i);bk=-(i.z+.055)/K;d=np.maximum(d,bk);cutt=(i.y-top)/K*.95;body=np.maximum(d,cutt);hem=np.maximum(np.maximum(base(i)-.0022/K,abs(i.y-top+.003)/K-.0048/K),bk)
        return [(body,'ind'),(hem,'hem')]
    return s
# ================================================================ Ворон: маска и треуголка
@crown('beak',(-.15,1.50,-.17),(.15,1.90,.35),6500,cell=.0125)
def beak(m):
    st=lambda p:.010*fbm(p[0]*6,p[1]*6,p[2]*6)
    m.update(bone=Mat(lambda p:mix(cloudy(0xF6EACC,0xDDC79C,3)(p),rgb(0x9A7E58)*np.ones((len(p[0]),1),F),(.55*sm(.42,.70,fbm(p[0]*7,p[1]*7,p[2]*7,3)))[:,None]),shine=.5,edge=.6),gold=GOLD,cloth=cloth(0x2A2E4E,0x171A30,3.),lens=bright(0xE0A050,.45),dark=Mat(0x3A2C24,shine=.3),strap=LEATHER)
    B=[(0,1.704,.095),(0,1.700,.155),(0,1.684,.215),(0,1.650,.272),(0,1.598,.314),(0,1.566,.326)];R=[.054,.046,.036,.024,.011,.002]
    def s(i):
        x,y,z=i.x,i.y,i.z;pq=(i.p[0]*1.12,i.p[1],i.p[2]);bk=horn(pq,[P_(c) for c in B],[r/K for r in R],16)*.92
        f=blend(i.egg((0,1.690,.045),(.100,.122,.074)),i.egg((0,1.756,.092),(.080,.024,.036)),.10);f=blend(f,bk,.12);cx=x-.004*np.sin(y*140);crack=low(i.rod((-.060,1.800,.095),(-.044,1.775,.112),.0036),i.rod((-.044,1.775,.112),(-.056,1.760,.106),.0030),i.rod((.082,1.660,.080),(.062,1.640,.098),.0036),i.rod((.062,1.640,.098),(.066,1.618,.092),.0030))
        u=np.clip((z-.13)/.18,0,1);seam=abs(y-(1.7000-.020*u-.115*u*u))-.0030;side=np.maximum(np.maximum(seam,.13-z),z-.305)/K;f=cut(f,crack);tip=np.maximum(bk-.0035/K,(y-1.612)/K);f=np.maximum(f,-(y-1.606)/K)
        n=np.array([.40,.08,1.]);n/=np.linalg.norm(n);c=np.array([.0500,1.716,.112]);d=[abs(x)-c[0],y-c[1],z-c[2]];h=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];r=np.sqrt(np.maximum(d[0]**2+d[1]**2+d[2]**2-h*h,0))
        rim=low(np.hypot(r-.0385,(h-.012)*.8)-.0085,np.maximum(np.maximum(r-.041,h-.012),-h-.02),np.hypot(r-.0300,h-.018)-.0035)/K*.9;ln=(np.sqrt(r*r+((h-.004)/.55)**2)-.0310)/K*.5;t=np.arctan2(d[1],d[0]*n[2]-d[2]*n[0])
        k=np.round(t/(np.pi/4))*np.pi/4;riv=(np.sqrt((r*np.cos(t-k)-.0385)**2+(r*np.sin(t-k))**2+(h-.020)**2)-.0040)/K
        stc=low(*[i.rod((-.012,1.7525-.0060*j-.0042*j*j,.150+.030*j),(.012,1.7525-.0060*j-.0042*j*j,.152+.030*j),.0036) for j in range(4)])
        hood=low(blend(i.egg((0,1.738,-.024),(.126,.128,.130)),i.egg((0,1.600,-.034),(.092,.084,.090)),.18),9*np.ones_like(x));an=i.a(-.02);hood=hood-(.0026*np.sin(an*7+y*26)+.0018*np.sin(y*90+an*2))/K*sm(1.80,1.66,y);op=i.egg((0,1.690,.120),(.098,.118,.120));hood=np.maximum(hood,-op)
        edge=np.maximum(abs(op)-.010/K,abs(blend(i.egg((0,1.738,-.024),(.129,.131,.133)),i.egg((0,1.600,-.034),(.095,.087,.093)),.18))-.007/K);sb=np.maximum(i.band(1.716,.0095,.1265,.005,1.06,-.022),(z-.070)/K)
        return [(f,'bone'),(tip,'gold'),(low(rim,riv),'gold'),(ln,'lens'),(stc,'dark'),(low(hood,edge),'cloth'),(sb,'strap')]
    return s
def brim(i,H_,R_,th,k=.62):
    """поля шляпы: поверхность высоты H_ до края R_"""
    r=np.hypot(i.x,(i.z+.012)/1.04);return np.maximum((abs(i.y-H_)-th)*k,(r-R_)*.95)/K
@crown('tricorn',(-.36,1.74,-.36),(.36,1.96,.30),4200,cell=.016)
def tricorn(m):
    m.update(felt=cloth(0x28304E,0x161A30,4.,.2),band=cloth(0xD89A2C,0xA06A16,4.,.2),gold=GOLD,gem=gem(0xFFB02A))
    def s(i):
        a=i.a(-.012);fr=np.maximum(0,np.cos(a));bk=np.maximum(0,-np.cos(a));sd=np.abs(np.sin(a));r=np.hypot(i.x,(i.z+.012)/1.04);t=np.clip((r-.125)/.12,0,1.3);H_=1.785+.090*(.22*fr**2+1.00*sd**3+.05*bk)*t**1.5+.004*np.sin(a*3+1)*t;R_=.236+.086*sd**2+.050*bk-.006*fr
        br=brim(i,H_,R_,.0055);ed=np.hypot(r-R_,(i.y-H_))-.0085;ed=ed/K*.62;dome=blend(i.egg((0,1.840,-.012),(.122,.086,.126)),i.egg((0,1.795,-.012),(.132,.050,.137)),.08);dent=i.rod((0,1.945,.06),(0,1.940,-.09),.020,.026);dome=cut(dome,dent-.004/K);dome=np.maximum(dome,-(i.y-1.782)/K)
        bd=np.maximum(blend(i.egg((0,1.840,-.012),(.1265,.0905,.1305)),i.egg((0,1.795,-.012),(.1365,.0545,.1415)),.08),abs(i.y-1.818)/K-.0165/K)-.0012*np.sin(i.y*420)/K
        c=np.array([.112,1.822,.070]);n=np.array([.82,.05,.57]);d=[i.x-c[0],i.y-c[1],i.z-c[2]];h=sum(d[j]*n[j] for j in range(3));q=np.sqrt(np.maximum(sum(v*v for v in d)-h*h,0));pin=low(np.hypot(q-.0175,h-.006)-.0055,np.maximum(q-.018,abs(h)-.006))/K*.9;gm=(np.sqrt(q*q+((h-.004)/.8)**2)-.0145)/K*.7
        return [(low(br,dome),'felt'),(bd,'band'),(ed,'gold'),(pin,'gold'),(gm,'gem')]
    return s
# ================================================================ Гром: рогатый шлем
@crown('horned',(-.30,1.60,-.20),(.30,2.06,.21),6200)
def horned(m):
    m.update(steel=Mat(0xB9C4D6,metal=True,rise=hammered(1.6),rough=.25),gold=GOLD,horn=hornmat(0x7E5E38,0xC2A474,0xE8D6B0,lambda p:abs(p[0])*.7+p[1]*.5,.55,1.25))
    def s(i):
        x,y,z=i.x,i.y,i.z;D=i.egg((0,1.772,.0),(.138,.172,.153));dome=np.maximum(D,-(y-1.745)/K);a=i.a(0.);cross=np.minimum(abs(x)-.0170,np.maximum(abs(z)-.0155,-(abs(x)-.0)));strip=np.maximum(np.maximum(i.egg((0,1.772,.0),(.1455,.1795,.1605)),cross/K*.95),-(y-1.750)/K)
        lp=np.abs(cross+.0045)-.0;bd=i.band(1.752,.0300,.1435,.0100,1.115,0.);lip=low(i.band(1.781,.0050,.1435,.0135,1.115,0.),i.band(1.724,.0055,.1435,.0135,1.115,0.))
        nz=np.maximum(np.maximum(abs(x)-(.0135+.010*sm(1.700,1.645,y)),abs(z-.166-.05*(1.72-y)*0)-.0075-.004*np.maximum(0,1-abs(x)/.012)),np.maximum(1.640-y,y-1.775))/K*.9
        br=blend(blend(i.rod((.010,1.706,.169),(.036,1.722,.168),.0085,.0110,True),i.rod((.036,1.722,.168),(.070,1.718,.154),.0110,.0105,True),.03),i.rod((.070,1.718,.154),(.098,1.696,.126),.0105,.0060,True),.03)      # надбровья дугами вокруг глаз
        rv=low(*[i.egg((np.sin(t)*.1525,1.752,np.cos(t)*.170),(.0095,.0095,.0095),True) for t in np.radians((22,50,128,158))],*[i.egg((0,1.772+.1805*np.sin(t),np.cos(t)*.161),(.0080,.0080,.0080)) for t in np.radians((38,66,114,142))])
        P=[(.122,1.790,0),(.192,1.804,.0),(.244,1.862,.010),(.250,1.944,.026),(.222,1.996,.040)];h=i.horn(P,[.038,.041,.034,.018,.0020],14,True);col=low(i.rod((.118,1.789,0),(.150,1.797,0),.0435,.0425,True),i.rod((.146,1.796,0),(.158,1.800,0),.0470,.0465,True),i.rod((.112,1.788,0),(.122,1.790,0),.0480,.0480,True))
        return [(dome,'steel'),(low(strip,bd,lip,nz,rv,col),'gold'),(h,'horn')]
    return s
# ================================================================ Север: ледяной венец
@crown('frost',(-.225,1.705,-.225),(.225,2.09,.235),4200)
def frost(m):
    """широкий обруч из старого льда с мысом на лбу и семь больших кристаллов, расставленных порознь: книзу и кверху острые, самый длинный посередине"""
    m.update(ice=ice(0x2E92D8,0x78CCFA,0xF0FBFF),band=Mat(cloudy(0xA4DAFA,0x5AA6DE,4),shine=.95,rise=lambda p:.026*fbm(p[0]*5,p[1]*8,p[2]*5,3)),edge=Mat(cloudy(0xD0EEFE,0x8AC6EE,6),shine=.8),gem=gem(0x3AA0FF));m['ice'].lit=.42;m['band'].lit=.30;m['edge'].lit=.34      # лёд чуть светится сам
    G=[(k*.80+(0 if k==0 else .06*np.sign(k)),(.190,.128,.150,.118)[abs(k)],(.0270,.0190,.0225,.0185)[abs(k)],(.10,.22,.20,.24)[abs(k)]) for k in(-3,-2,-1,0,1,2,3)]+[(s_*q,h,r,l) for s_ in(-1,1) for q,h,r,l in((.24,.066,.0150,.16),(.62,.074,.0160,.24),(1.10,.060,.0150,.26),(1.42,.082,.0165,.22),(1.98,.066,.0155,.24),(2.24,.060,.0150,.24))]
    def s(i):
        a=i.a();dip=.0190*np.exp(-(np.abs(a)/.30)**1.3);y0=1.7960-dip;Y=i.y-y0;R=np.hypot(i.x,(i.z+.004)/1.09)-.1335-.05*np.maximum(Y,0)
        w=.0030*fbm(i.p[0]*7,i.p[1]*7,i.p[2]*7,2)-.0015;box=lambda y,h,t,rn:(lambda A,B:(np.sqrt(np.maximum(A,0)**2+np.maximum(B,0)**2)+np.minimum(np.maximum(A,B),0)-rn)/K*.92)(np.abs(R)-t+rn,np.abs(y)-h+rn)
        ck=np.abs(np.sin(a*5.5+3*np.sin(Y*60+a*3)))*.0025;bd=box(Y+w,.0245,.0085-0.,.003)-w/K+np.maximum(0,.0009-ck)/K;ed=low(box(Y-.0245+w,.0045,.0118,.003),box(Y+.0245+w,.0045,.0112,.003))
        L=[]
        for q,h,r,l in G:
            d=np.array([np.sin(q)*l,1.,np.cos(q)*l]);d/=np.linalg.norm(d);yb=1.7960-.0190*np.exp(-(abs(q)/.30)**1.3);c=np.array([np.sin(q)*.1405,yb+.026,np.cos(q)*.1525-.004]);dn=c-d*(.050 if q==0 else .040)*(1.1 if h>.14 else 1.)+np.array([np.sin(q)*.0035,0,np.cos(q)*.0035]);L+=[i.crystal(c-d*.0005,c+d*h,r,6,.86,q+.52,.02),i.crystal(c+d*.0005,dn,r,6,.93,q+.52 if False else -q-.52,.02)]
        return [(low(*L),'ice'),(bd,'band'),(ed,'edge')]
    return s
# ================================================================ Зола: огненный венец
@crown('flames',(-.20,1.73,-.20),(.20,2.06,.23),4200)
def flames(m):
    m.update(iron=IRON,gold=GOLD,out=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.24,.46,p[1])[:,None]),rgb(0xF2500E),sm(.48,.98,p[1])[:,None]),.92),gem=gem(0xFF6A1E))
    G=[(.02,.215,.034),(-.50,.150,.028),(.52,.165,.028),(-1.00,.160,.027),(1.02,.140,.026),(-1.52,.112,.021),(1.54,.118,.021)]
    def tongue(i,q,h,w,s0):
        c=(np.sin(q)*.130,1.812,np.cos(q)*.139-.004);ca,sa=np.cos(q),np.sin(q);X=(i.x-c[0])*ca-(i.z-c[2])*sa;Z=(i.x-c[0])*sa+(i.z-c[2])*ca-.10*(i.y-c[1]);Y=i.y-c[1];d=[]
        for a,b,l,e in((0,0,1.,1),(.72,.02,.56,-1),(-.66,.06,.44,1)): v=h*l;d.append(wisp(((X-a*w*.9)/K,(Y-b*h)/K,Z/K),[-.014/K,v*.20/K,v*.55/K,v/K],[0,e*s0*.005/K,-e*s0*.011/K,e*s0*.013/K],[w*l*.45/K,w*(.55+.40*l)/K,w*.50*l/K,.0],.68))
        return blend(blend(d[0],d[1],.04),d[2],.04)
    def s(i):
        bd=i.band(1.788,.0135,.1355,.0065,1.06,-.004,.06);at=lambda t,y,o:(np.sin(t)*(.139+o),y+.008*np.cos(t),np.cos(t)*(.147+o)-.004);pt=low(i.crystal(at(0,1.786,.002),at(0,1.850,.010),.0240,4,.97,.0,0.),i.crystal(at(0,1.788,.002),at(0,1.744,.004),.0240,4,.97,.0,0.),*[i.crystal(at(t,1.788,.0),at(t,1.836 if j%2==0 else 1.822,.006),.0165 if j%2==0 else .0125,4,.97,.0,0.) for j,t in enumerate((-.52,-.95,-1.38,-1.85,.52,.95,1.38,1.85))],*[i.egg(at(t,1.788,.004),(.0050,.0050,.0050)) for t in(-.30,.30,-.74,.74,-1.17,1.17)]);ed=low(i.band(1.7755,.0026,.1355,.0088,1.06,-.004,.06),i.band(1.8005,.0024,.1355,.0085,1.06,-.004,.06))
        O=low(*[tongue(i,q,h,w,(-1)**j) for j,(q,h,w) in enumerate(G)])
        gm=i.crystal((0,1.800,.142),(0,1.801,.162),.0125,4,.8,.0,.0);return [(low(bd,pt,ed),'iron'),(O,'out')]
    return s
# ================================================================ Мара: серебряный венец
@crown('circlet',(-.17,1.74,-.19),(.17,1.95,.20),2600,cell=.0105)
def circlet(m):
    m.update(silver=SILVER,gem=gem(0x3CE8C8))
    def s(i):
        bd=i.band(1.806,.0085,.1335,.0045,1.07,-.004,.07);b2=low(i.band(1.8150,.0024,.1335,.0062,1.07,-.004,.07),i.band(1.7970,.0024,.1335,.0062,1.07,-.004,.07))
        v=low(i.horn([(0,1.796,.151),(.024,1.812,.149),(.044,1.838,.140),(.054,1.880,.132)],[.0105,.0100,.0072,.0010],8,True),i.horn([(0,1.796,.151),(0,1.782,.153),(0,1.764,.152)],[.0095,.0060,.0010],5))
        sp=low(*[i.crystal((np.sin(t)*.134,1.808+.008*np.cos(t),np.cos(t)*.142-.004),(np.sin(t)*.145,1.808+.010*np.cos(t)+h,np.cos(t)*.153-.004),.0085,4,.85,0,0.,1.,True) for t,h in((1.02,.034),(1.60,.024))])
        gm=low(i.crystal((0,1.838,.150),(0,1.880,.150),.0150,6,.75,.3,.0),i.crystal((0,1.840,.150),(0,1.812,.151),.0150,6,.75,.3,.0));cl=low(i.rod((.017,1.818,.150),(.0165,1.846,.152),.0042,.0030,True));ts=low(*[i.crystal((np.sin(t)*.137,1.8065+.0095*np.cos(t),np.cos(t)*.146-.004),(np.sin(t)*.144,1.8065+.0095*np.cos(t),np.cos(t)*.154-.004),.0065,5,.8,0,0.,1.,True) for t in(.70,1.18,1.63)])
        return [(low(bd,b2,v,sp,cl),'silver'),(gm,'gem')]
    return s
# ================================================================ Яра: обруч с самоцветом
@crown('diadem',(-.17,1.71,-.18),(.17,1.84,.18),2400,cell=.0110)
def diadem(m):
    m.update(cloth=cloth(0xFBF0D6,0xE0CDA0,4.,.2),gold=GOLD,gem=gem(0x24DCC0))
    def s(i):
        bd=i.band(1.767,.0215,.1295,.0050,1.065,-.004,.06);ed=low(i.band(1.7895,.0050,.1295,.0082,1.065,-.004,.06),i.band(1.7445,.0050,.1295,.0082,1.065,-.004,.06));x,y,z=i.x,i.y-1.777,i.z-.139
        oc=np.maximum.reduce([x/.80*np.cos(t+.39)+y*np.sin(t+.39) for t in np.arange(8)*np.pi/4]);bz=np.maximum(np.maximum(oc-.0385,-(oc-.0265)),abs(z)-.0085+.30*abs(oc-.0325))/K*.8;pl=np.maximum(oc-.034,abs(z+.004)-.006)/K*.8;gm=np.maximum(oc-.0275+np.maximum(z-.004,0)*1.1,abs(z-.008)-.012)/K*.62
        lk=low(*[i.crystal((np.sin(t)*.131,1.767+.0088*np.cos(t),np.cos(t)*.1395-.004),(np.sin(t)*.1385,1.767+.0090*np.cos(t),np.cos(t)*.1475-.004),.0085,4,.8,0,0.,1.,True) for t in(.46,.80,1.14,1.48,1.82,2.4)])
        return [(bd,'cloth'),(low(ed,bz,pl),'gold'),(gm,'gem')]
    return s
# ================================================================ Лиса: капюшон с ушами
@crown('foxhood',(-.28,1.43,-.28),(.28,2.11,.23),7000,cell=.0155)
def foxhood(m):
    m.update(fox=cloth(0xE67428,0xB84E18,3.,.15),lin=cloth(0x8A4420,0x5A2812,4.),hem=cloth(0xB65018,0x8C3A12,5.,.2),st=Mat(0xD8AE70,shine=.1),pale=fur(0x8E6040,0x5C3A24,16,.05),ear=fur(0xEE8630,0xB85018,16,.05),tip=Mat(0x3A2316,shine=.2))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=i.a(-.03);O=blend(blend(i.egg((0,1.738,-.006),(.184,.186,.196)),i.egg((0,1.590,-.012),(.214,.150,.182)),.34),i.rod((0,1.800,-.09),(0,1.745,-.205),.095,.030),.20);fo=(.0042*np.sin(a*7+y*14)*sm(1.78,1.58,y)+.0028*np.sin(y*60+a*3)*sm(.02,-.12,z))/K;O=O-fo
        up=np.where(y>1.690,(y-1.690)/.172,(y-1.690)/.90);W0=.137;top_=np.maximum(up,0);q=np.where(y>1.690,(np.abs(x/W0)**1.55+top_**1.55)**(1/1.55),np.hypot(x/W0,up));face=(q-1)*W0/K*.8;face=np.maximum(face,-(z-.02)/K);I_=O+.010/K;sh=np.maximum(np.maximum(O,-I_),-face);sh=np.maximum(sh,-(y-1.488-.012*np.sin(a*4))/K);front=np.maximum(q-1.0,0)
        lin=np.maximum(np.maximum(O+.009/K,-(O+.016/K)),-face-.002/K);lin=np.maximum(lin,-(y-1.495)/K);rim=np.maximum(np.hypot((q-1.03)*W0,np.clip(O*K+.004,-9,9))-.0082,-(z-.0))/K*.80;rim=np.maximum(rim,-(y-1.490)/K)
        t=np.where(y>1.690,np.arctan2(x/W0,(y-1.690)/.172),np.sign(x)*(np.pi/2+(1.690-y)/W0));k=np.round(t/.15)*.15;st=np.sqrt(((q-1.17)*W0*1.25)**2+((t-k)*.14*.42)**2+(O*K-.0003)**2)-.0026;st=np.maximum(st,-(z-.02))/K*.8
        # уши: раковина из двух конусов
        e0=np.array([.112,1.838,-.012]);ax=np.array([.42,1.,-.10]);ax/=np.linalg.norm(ax);fr=np.array([.22,0,1.]);fr-=ax*(fr@ax);fr/=np.linalg.norm(fr);sd=np.cross(ax,fr);d=[abs(x)-e0[0],y-e0[1],z-e0[2]];U_=sum(d[j]*sd[j] for j in range(3));V_=sum(d[j]*ax[j] for j in range(3));W_=sum(d[j]*fr[j] for j in range(3));l=.222
        v=np.clip(V_/l,0,1);w=.078*(1-v)**.72*(1+.35*v)+.002;out=np.sqrt((U_/1.)**2+((W_)/.62)**2)-w;out=np.maximum(np.maximum(out,V_-l),-V_-.05);inn=np.sqrt((U_/1.)**2+((W_-.022*(1-v)-.004)/.62)**2)-w*.80;shell=np.maximum(out,-inn)/K*.6;pl=np.maximum(np.maximum(out+.004,inn-.006),V_-l*.92)/K*.6;tp=np.maximum(out-.0016,-(V_-l*.70)+.012*np.sin(U_*240)*.4)/K*.6;tp=np.maximum(tp,-inn/K*.6)
        return [(sh,'fox'),(lin,'lin'),(rim,'hem'),(shell,'ear'),(pl,'pale'),(tp,'tip')]
    return s
# ================================================================ Вереск: остроконечная шляпа
@crown('witch',(-.36,1.70,-.36),(.36,2.22,.36),6200,cell=.0165)
def witch(m):
    m.update(felt=cloth(0x9A5CC0,0x6A3A90,3.,.2),under=cloth(0xE0B0FF,0xB888E8,4.),rim=cloth(0x9A5CC0,0x7A469E,5.,.2),mint=cloth(0x8AF0A4,0x52BE7A,5.,.25),gold=GOLD,stem=Mat(cloudy(0x5DAF57,0x3A7A3A,6),shine=.2),bloom=Mat(lambda p:mix(rgb(0xC46AC4),rgb(0xFFC4FF),sm(.30,.72,noise(p[0]*19,p[1]*19,p[2]*19))[:,None]),shine=.2),gem=gem(0x3CE88A))
    P=[(0,1.790,0),(0,1.880,-.008),(.004,1.970,-.024),(.012,2.055,-.060),(.020,2.115,-.115),(.024,2.130,-.180),(.022,2.108,-.232)];R=[.134,.112,.086,.062,.040,.021,.004]
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,i.z);t=np.clip((r-.12)/.19,0,1.2);H_=1.785+.022*np.cos(a*3+.5)*t**1.4+.020*np.cos(a)*t-.014*t*t+.016*np.sin(a*2+1.2)*t**2;R_=.304+.010*np.sin(a*4+.6)-.055*np.maximum(0,np.cos(a))**2
        hd=(np.maximum((abs(i.y-H_)-.0060)*.80,(r-R_)*.95))/K;un=(np.maximum((abs(i.y-H_+.0062)-.0040)*.80,(r-R_+.012)*.95))/K;ed=(np.hypot(r-R_,i.y-H_)-.0082)/K*.8
        c=i.horn(P,R,22);w=(.0030*np.sin(i.y*52+i.x*24+np.sin(a*2)*1.4)*sm(1.90,2.02,i.y)+.0022*np.sin(a*3+i.y*14)*sm(2.02,1.84,i.y))/K;c=blend(c-w,hd,.06);c=np.maximum(c,-(i.y-H_+.0045)/K)
        bd=i.band(1.826,.0245,.1255,.0080,1.0,0.);bd=np.maximum(bd,-9)-.0010*np.sin(i.y*500)/K;e2=low(i.band(1.8475,.0035,.1235,.0100,1.,0.),i.band(1.8045,.0035,.1285,.0100,1.,0.))
        x,y,z=i.x,i.y-1.826,i.z-.136;bx=np.maximum(np.maximum(abs(x)-.031,abs(y)-.030),abs(z)-.0065);ho=np.maximum(abs(x)-.0185,abs(y)-.0175);bk=np.maximum(bx,-ho)/K*.95;gm=np.maximum(np.maximum.reduce([x*np.cos(q)+y*np.sin(q) for q in np.arange(6)*np.pi/3])-.0150+np.maximum(z,0)*.9,-z-.006)/K*.65
        S=[];B=[]
        for k,(dx,dy,dz) in enumerate(((.052,.172,.002),(.092,.124,-.020),(.022,.132,.026))):
            c0=np.array([.112,1.815,.068]);c1=c0+np.array([dx,dy,dz]);mid=(c0+c1)/2+np.array([-.008,.010,0]);S.append(i.horn([c0,mid,c1],[.0040,.0034,.0026],7))
            ax=(c1-mid)/np.linalg.norm(c1-mid);ea=np.cross(ax,[0,0,1.]);ea/=np.linalg.norm(ea);eb=np.cross(ax,ea)          # лаванда: мутовки острых бутонов, а не круглые ягоды
            for j in range(6):
                u=.40+.62*j/5;q=c0*(1-u)**2+2*mid*u*(1-u)+c1*u*u;rr=.0115*(1-.085*j)
                for l_ in range(4 if j<5 else 1): o_=np.cos(l_*np.pi/2+j*.8)*ea+np.sin(l_*np.pi/2+j*.8)*eb;B.append(i.horn([q+o_*rr*.25,q+o_*rr*.95+ax*rr*.55,q+o_*rr*1.10+ax*rr*1.75] if j<5 else [q,q+ax*rr,q+ax*rr*2.4],[rr*.52,rr*.66,rr*.14],6))
        return [(c,'felt'),(un,'under'),(ed,'rim'),(bd,'mint'),(low(bk,),'gold'),(gm,'gem'),(low(*S),'stem'),(low(*B),'bloom')]
    return s
if __name__=='__main__':
    # crowns.py ПАПКА [имена]: вещи отдельно, для view.js (env/crown_ИМЯ)
    import sys,os,time,props,gear
    from make_heroes import hrig,human
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T
    def job(n):
        t=time.time();H=hrig(human()[1])
        try: m=make(H,n);r=gear.static(m,'crown_'+n);return n,len(m.f),round(time.time()-t,1),*forge.cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-900:]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[2:] or list(ITEMS)): print(*r)
