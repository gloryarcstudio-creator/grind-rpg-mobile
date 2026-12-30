"""Наряды жителей посёлков: у каждой земли свои шапки, платки, детские шапки и поклажа; тут же инструмент и мелочи на теле.
Шапки в осях головы (settlers.On: лицо в +z, макушка 1.83), инструмент в осях кулака, поклажа в метрах от лопаток.
Ткань с красками dye(KA) и dye(KB) перекрашивает игра (dwellers.keyed), остальное своё у каждой земли."""
import numpy as np
from settlers import *
from settlers import THREAD,THINGS,HATS
from ruffians import rx,rz,swap
from weapons import disk_
from crowns import roll
from kiln import cut
KA=0xDC00DC;KB=0x00DCDC
def dk_(c,k): return sum(int(((c>>s)&255)*k)<<s for s in(16,8,0))
def dye(c,k=.80,f=4.): c=c//0xDC*255;return Mat(cloudy(c,dk_(c,k),f),shine=.1,edge=.3)
def straw(a=0xF2CE6E,b=0xB07E30):
    """солома: от тульи к краю светлее, мелкий шаг почти не лепим, иначе поля идут гранями"""
    return Mat(lambda p:mix(rgb(b),rgb(a),sm(.10,.80,.5+.5*np.sin(np.hypot(p[0],p[2])*K*150+p[1]*K*90)*.55+.35*(fbm(p[0]*3,p[1]*3,p[2]*3,2)-.5))[:,None]),shine=.2,edge=.6)
def frame(i,c,n,up=(0,1.,0)):
    """оси бляхи или цветка в точке c лицом n"""
    n=np.array(n,float);n/=np.linalg.norm(n);u=np.cross(up,n);u/=np.linalg.norm(u);v=np.cross(n,u);q=[i.x-c[0],i.y-c[1],i.z-c[2]];return [sum(q[j]*e[j] for j in range(3)) for e in(u,v,n)]
def bloom(i,c,n,R=.026,k=5,cup=.35):
    """цветок: k лепестков и сердцевина"""
    u,v,w=frame(i,c,n);p=np.hypot(u,v);a=np.arctan2(u,v);t=2*np.pi/k;b=(a+t/2)%t-t/2;x,y=p*np.cos(b),p*np.sin(b);pt=(np.sqrt(((x-R*.62)/1.0)**2+(y/.80)**2+((w-cup*p)/.42)**2)-R*.44)/K*.55;return pt,(np.sqrt(p*p+((w-.004)/.7)**2)-R*.26)/K*.7
def beads(i,P,r): return low(*[i.egg(p,(r,r,r)) for p in P])
def on(a,e,R=(.150,.158,.160),c=(0,1.770,-.004),h=0.):
    """точка и нормаль на шапке: a вбок от лба, e вверх, в градусах"""
    a,e=np.radians(a),np.radians(e);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);return np.array(c)+d*np.array(R)+d*h,d
def dome(i,y0=1.775,R=(.150,.158,.160),c=(0,1.770,-.004),wave=.0): D=i.egg(c,R);return np.maximum(D-wave*np.sin(np.arctan2(i.x,i.z)*8+i.y*30)/K,-(i.y-y0)/K)
# ================================================================ мастера: шесть шапок
@hat('reaper',(-.34,1.70,-.34),(.34,2.06,.34),3400,cell=.0140)
def reaper(m):
    """соломенная шляпа с лентой, колосьями и маком"""
    m.update(st=straw(),rg=Mat(cloudy(0xFFE08C,0xC8963E,6),shine=.25,edge=.5),un=Mat(0x8A6228,shine=.1),band=cloth(0xD8452E,0x8E241C,5.),ear=Mat(cloudy(0xFFDC7A,0xC88E30,12),shine=.3,edge=.6),red=cloth(0xF24A2E,0xB0261A,8.,.3),dark=Mat(0x35262C,shine=.4),green=cloth(0x7FB24A,0x44762E,6.))
    g=np.random.default_rng(4);F0=np.array([.132,1.812,.070])
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,(i.z+.004)/1.04);t=np.clip((r-.135)/.12,0,1.3);H_=1.770-.018*t**1.4+.013*np.sin(a*2+.6)*t+.005*np.sin(a*5)*t;R_=.268+.008*np.sin(a*3)+.004*np.sin(a*9+1);br=np.maximum((abs(i.y-H_)-.0062)*.75,(r-R_)*.9)/K;un=np.maximum((abs(i.y-H_+.0070)-.0040)*.75,(r-R_+.012))/K
        top=1.925-.014*np.clip(1-(r/.07)**2,0,1);q=r-.134+.030*np.clip((i.y-1.80)/.13,0,1)**2;cr=np.maximum(np.maximum(q,i.y-top),-(i.y-H_+.004))/K*.85-.002;cr=blend(cr,br,.03);bd=np.maximum(q-.0075,abs(i.y-1.808-.004*np.sin(a*3))-.0175)/K*.85;rg=low(*[(np.hypot(r-R_*k0,i.y-H_-.0050)-.0072)/K*.75 for k0 in(1.,.86,.72)],(np.hypot(q,i.y-top+.004)-.0090)/K*.75,(np.hypot(q-.001,i.y-1.868)-.0065)/K*.75)
        E_=[];S_=[]
        for d,L in(((.42,1.,-.30),.185),((.75,1.,-.10),.155),((.15,1.,-.52),.160)):
            d=np.array(d);d/=np.linalg.norm(d);S_.append(i.horn([tuple(F0),tuple(F0+d*L*.6),tuple(F0+d*L)],[.0050,.0045,.0040],6))
            u,v,w=frame(i,F0+d*L,d,(0,.2,1.));y=w;k=np.round((y+.030)/.0135);k=np.clip(k,0,5);yy=y+.030-k*.0135;E_.append((np.sqrt((np.hypot(abs(u)-.0085,v))**2+(yy*.75)**2)-.0088)/K*.75)
        p0,_=bloom(i,F0+[.010,.004,.014],(.80,.10,.60),.036,4,.45);co=i.egg(tuple(F0+[.024,.006,.024]),(.0105,.0105,.0105));lf=i.leaf(tuple(F0),(.2,-.1,1.),(.8,.5,.0),.080,.018,.3)
        return [(cr,'st'),(rg,'rg'),(un,'un'),(bd,'band'),(low(*E_),'ear'),(low(*S_,lf),'green'),(p0,'red'),(co,'dark')]
    return s
@hat('candlecap',(-.21,1.66,-.22),(.21,2.13,.26),3000,cell=.0125)
def candlecap(m):
    """кожаная шапка рудокопа со свечой в жестяном подсвечнике"""
    m.update(le=hide(0x5E7898,0x34485E),br=hide(0x7A4E30,0x462A18),tin=brass(0xE8B04E,0x97621E),wax=Mat(cloudy(0xFFF6DC,0xE6CC98,8),shine=.5,edge=.6),fl=fire_mat(.70,.98,0xFFF0A0,0xFFB02A,0xF25A14),thr=THREAD)
    def s(i):
        x,y,z=i.x,i.y,i.z;D=dome(i,1.772,(.150,.150,.160));se=np.maximum(np.exp(-(x/.005)**2),np.exp(-((z+.004)/.005)**2));D=D-.0065*se*sm(1.80,1.83,y)/K;st=low(dashes(np.hypot(abs(x)-.0125,D*K),z,.021,.006,.0026),dashes(np.hypot(abs(z+.004)-.0125,D*K),x,.021,.006,.0026));st=np.maximum(st,1.835-y)/K*.6
        a=np.arctan2(x,z);r=np.hypot(x,z/1.06);fr=np.maximum(0,np.cos(a))**3;H_=1.776-.030*np.clip((r-.14)/.08,0,1)*fr-.10*(x*x)*fr;pk=np.maximum(abs(y-H_)-.0068,r-.158-.062*fr)/K*.8;rb=(np.hypot((r-.152)*1.1,(y-1.788)/1.7)-.0125)/K*.85
        c=(0,1.850,.158);n=(0,.18,1.);p,l=disk_(i,c,n,.05,.02);pl=low(np.maximum(p-.040,abs(l)-.0060)-.001,np.hypot(p-.039,l-.003)-.0060)/K*.85;ar=low(i.horn([(0,1.850,.160),(0,1.848,.196),(0,1.872,.205)],[.0085,.0085,.0085],6),turned(type(i)((i.p[0],i.p[1],i.p[2]-.205/K)),[1.868,1.874,1.884,1.888],[.020,.032,.034,.031]) if False else np.maximum(np.hypot(x,z-.205)-.030,abs(y-1.876)-.0055)/K*.85,(np.hypot(np.hypot(x,z-.205)-.030,y-1.881)-.0050)/K*.85)
        q=np.hypot(x,z-.205);b=np.arctan2(x,z-.205);wx=np.maximum(q-.0185-.0035*np.sin(b*3+1)*sm(1.96,1.88,y),np.maximum(1.876-y,y-1.972))/K*.8-.001;dr=low(*[i.horn([(np.sin(t)*.018,1.968,.205+np.cos(t)*.018),(np.sin(t)*.021,1.968-L,.205+np.cos(t)*.021)],[.0060,.0078],5) for t,L in((.6,.050),(2.6,.030),(4.4,.062))]);fl=tongue(i,(0,1.972,.205),(-.10,1,-.04),.118,.030)
        return [(low(D,pk),'le'),(rb,'br'),(st,'thr'),(low(pl,ar),'tin'),(blend(wx,dr,.02),'wax'),(fl,'fl')]
    return s
@hat('papakha',(-.23,1.55,-.30),(.23,2.10,.22),3700,cell=.0140,relief=('fu',))
def papakha(m):
    """высокая меховая шапка с красным суконным верхом и хвостом"""
    fu=Mat(cloudy(0xF6EFE2,0xB4A48E,8),shine=.1,edge=.6,rise=lambda p:.050*fbm(p[0]*13+p[1]*3,p[1]*7,p[2]*13,3));m.update(fu=fu,red=cloth(0xC8372C,0x7E1D1A,5.),gold=brass(0xFFD060,0xB2741E),tail=Mat(lambda p:mix(rgb(0xF4E8D4),rgb(0x8A6A4C),sm(-.36,-.10,p[1])[:,None]),shine=.1,edge=.5,rise=lambda p:.03*fbm(p[0]*14,p[1]*6,p[2]*14,3)))
    def s(i):
        r=np.hypot(i.x,(i.z+.006)/1.06);R_=.158+.020*np.clip((i.y-1.78)/.2,0,1);top=1.985+.012*np.cos(np.arctan2(i.x,i.z)*2);q=np.maximum(r-R_,np.maximum(1.772-i.y,i.y-top)+.0);D=np.sqrt(np.maximum(r-R_+.03,0)**2+np.maximum(np.maximum(i.y-top,1.772-i.y)+.03,0)**2)-.03;D=np.where(q<-.03,q,D)/K*.75;D=np.maximum(D,-np.maximum(r-R_+.040,top-.020-i.y)/K)
        rd=i.egg((0,1.965,-.006),(.138,.042,.145));cr=low((np.hypot(abs(i.x),(i.y-2.000+.9*(i.z+.006)**2))-.0075)/K*.8,(np.hypot(abs(i.z+.006),(i.y-2.000+.9*i.x**2))-.0075)/K*.8,i.egg((0,2.006,-.006),(.018,.013,.018)));cr=np.maximum(cr,(r-.128)/K)
        tl=i.horn([(.060,1.800,-.150),(.092,1.780,-.205),(.112,1.700,-.232),(.104,1.590,-.226)],[.020,.036,.040,.008],12);return [(D,'fu'),(rd,'red'),(cr,'gold'),(tl,'tail')]
    return s
@hat('sandwrap',(-.22,1.46,-.29),(.22,2.02,.22),3800,cell=.0135)
def sandwrap(m):
    """полосатый тюрбан водоноса: витки крест-накрест, конец ткани до плеч"""
    m.update(cr=cloth(0xF6EAD0,0xBCA47C,5.),st=cloth(0xE4602E,0x9A3216,5.),te=cloth(0x2FB0A4,0x146A68,5.),gold=brass(0xFFD060,0xB2741E),gem=gem(0x36C8E8))
    def s(i):
        A=low(roll(i,(0,1.790,-.004),.128,.036,.12,.10),roll(i,(0,1.862,-.010),.106,.040,-.14,-.12),i.egg((0,1.880,-.012),(.112,.074,.118)));B=low(roll(i,(0,1.822,-.006),.128,.033,-.18,-.18),roll(i,(0,1.915,-.016),.060,.030,.10,.14));C=roll(i,(0,1.850,-.008),.126,.026,.22,.02)
        y=i.y;t=np.clip((1.80-y)/.30,0,1);x0=.050+.030*t+.010*np.sin(t*6);zc=-.135-.075*np.sin(t*2.0);w=.030+.026*t;tl=np.maximum(np.maximum(abs(i.x-x0)-w,abs(i.z-zc-.008*np.sin((i.x-x0)*150))-.0080),np.maximum(y-1.80,1.500+.012*np.sin(i.x*120)-y))/K*.62;bz=(abs(((y-1.50)%.052)-.026)-.010)/K;tb=np.where(y<1.66,np.maximum(tl-.0012/K,bz),9.)
        g,j=brooch(i,(0,1.858,.162),(0,.16,1),.030);return [(low(A,tl),'cr'),(low(B,tb),'st'),(C,'te'),(g,'gold'),(j,'gem')]
    return s
@hat('forgecap',(-.21,1.58,-.32),(.21,1.98,.25),4000,cell=.0118)
def forgecap(m):
    """косынка кузнеца с огненной каймой и толстыми очками на лбу"""
    m.update(cl=cloth(0x5A4C68,0x32283E,4.),fi=cloth(0xF07A2A,0xB03E14,6.),ye=cloth(0xFFC24A,0xD8821E,6.),br=brass(0xD89A48,0x86531E),dk=hide(0x4A342A,0x2A1C18),ln=bright(lambda p:mix(rgb(0xFF7A1E),rgb(0xFFE07A),sm(.10,.32,p[1]+p[0]*.0)[:,None]),.55),hi=Mat(0xFFF6DC,shine=.9))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z+.004);D=i.egg((0,1.768,-.004),(.148,.158,.158));pl=y-1.762-.080*z;w=(.004*np.sin(a*9+y*20)*sm(.05,-.12,z))/K;d=np.maximum(D-w,-pl/K);tr=lambda n,h0,h:h0+h*abs(((a*n/6.2832)%1)*2-1);fi=np.maximum(D-w-.0016/K,(pl-tr(18,.020,.034))/K*.7);ye=np.maximum(D-w-.0030/K,(pl-tr(18,.008,.018))/K*.7);fi=np.maximum(fi,-pl/K);ye=np.maximum(ye,-pl/K)
        T=[]
        for sg,L in((1,.170),(-1,.135)): T.append(i.horn([(sg*.010,1.752,-.166),(sg*.038,1.715,-.205),(sg*.056,1.690-L*.45,-.226),(sg*.050,1.690-L*.8,-.238)],[.012,.019,.025,.010],10))
        kn=low(i.egg((.016,1.762,-.166),(.022,.021,.018),True),*T);q=At((i.q[0],i.p[1]-(1.838-Y0)/K,i.p[2]));n=np.array([.20,.10,1.]);p,l=disk_(q,(.052,0.,.152),n,.05,.03);cu=low(np.maximum(p-.0385,abs(l+.004)-.022)-.002,np.hypot(p-.0390,l-.018)-.0078,np.hypot(p-.0385,l+.018)-.0060);cu=np.maximum(cu,-np.maximum(p-.0300,-(l-.004)))/K*.85;ln=(np.sqrt(p*p+((l-.006)/.45)**2)-.0320)/K*.5;gl=np.maximum(ln-.0010/K,(np.hypot(q.x-.044,q.y-.010)-.0085)/K);bg=q.rod((.0,.0,.172),(.020,.0,.170),.0085)
        sr=np.maximum(np.maximum(D-.0065/K,-(D+.004/K)),np.maximum(abs(y-1.838-.05*(z-.1))-.0140,z-.120)/K);return [(d,'cl'),(fi,'fi'),(ye,'ye'),(kn,'cl'),(low(cu,bg),'br'),(ln,'ln'),(gl,'hi'),(sr,'dk')]
    return s
@hat('stovepipe',(-.27,1.68,-.27),(.33,2.24,.27),3800,cell=.0150)
def stovepipe(m):
    """помятый цилиндр могильщика: лента с пряжкой, перо и светящиеся грибы у полей"""
    m.update(fe=felt(0x5E5470,0x332C42),un=felt(0x3A3248,0x241E30),bd=cloth(0x8ED8B8,0x3E8A72,5.),gold=brass(0xD8C8A0,0x8A7850),pa=felt(0x7E8A5A,0x56603A),thr=THREAD,ca=bright(lambda p:mix(rgb(0x36C8A0),rgb(0xD0FFE8),sm(.14,.30,p[1])[:,None]),.6),sk=Mat(0xE8F4E0,shine=.3),fe1=feather_mat(0x4E5E8A,0x1E2238))
    def s(i):
        y=i.y;t=np.clip((y-1.79)/.32,0,1);x=i.x-.035*t*t+.006*np.sin(t*7);z=i.z+.004+.012*np.sin(t*5)*t;a=np.arctan2(x,z);r=np.hypot(x,z/1.04);tb=np.clip((r-.135)/.10,0,1.3);H_=1.774+.036*np.sin(a)**2*tb**1.5-.012*tb+.004*np.sin(a*5)*tb;R_=.232+.006*np.sin(a*4);br=np.maximum((abs(y-H_)-.0066)*.8,(r-R_)*.95)/K;un=np.maximum((abs(y-H_+.0070)-.0042)*.8,r-R_+.010)/K
        w=.139-.010*np.sin(t*3.1)+.012*t+.0045*np.sin(y*62+a*2)*np.sin(t*3.1);top=2.115+.020*x/.1-.012*np.clip(1-(r/.1)**2,0,1);cr=np.maximum(np.maximum(r-w,y-top),-(y-H_+.004))/K*.8-.002;cr=blend(cr,br,.035);rim=(np.hypot(r-w,y-top+.004)-.0070)/K*.8;b_=np.maximum(r-w-.0065,abs(y-1.822)-.0230)/K*.85
        X,Y,Z_=i.x,i.y-1.822,i.z-.146;bx=np.maximum(np.maximum(abs(X)-.030,abs(Y)-.029),abs(Z_)-.008);bk=low(np.maximum(bx,-np.maximum(abs(X)-.018,abs(Y)-.017)),np.maximum(np.maximum(abs(X+.004)-.024,abs(Y)-.0045),abs(Z_-.003)-.007))/K*.9
        U=(a+.70)*.14;V_=y-1.985;pq=np.maximum(abs(U)-.032,abs(V_)-.030);pt=np.maximum(pq,r-w-.0045)/K*.75;st=np.maximum(low(dashes(np.hypot(abs(U)-.0275,r-w-.005),V_,.014,.004,.0024),dashes(np.hypot(abs(V_)-.0255,r-w-.005),U,.014,.004,.0024)),pq-.002)/K*.7
        C=[];S_=[]
        for (px,pz,h,q) in((.150,.070,.085,.040),(.182,.012,.055,.029),(.146,-.040,.104,.034)): e=np.array([px,1.782+h,pz]);u=np.hypot(i.x-px-.010,i.z-pz);v=i.y-e[1];cp=np.maximum(np.sqrt(u*u+(v/.85)**2)-q,-(v+.002)-.0*u);C.append(cp/K*.85);S_.append(i.horn([(px,1.780,pz),(px+.004,1.782+h*.5,pz),(px+.010,e[1]+.004,pz)],[.0085,.0068,.0068],5))
        fa=i.feather((-.142,1.812,.040),(-.30,1.,-.42),(-.6,.2,.7),.270,.030,.30);return [(low(cr,rim),'fe'),(un,'un'),(b_,'bd'),(bk,'gold'),(pt,'pa'),(st,'thr'),(low(*C),'ca'),(low(*S_),'sk'),(fa,'fe1')]
    return s
CAPS=('reaper','candlecap','papakha','sandwrap','forgecap','stovepipe')
# ================================================================ хозяйки: шесть уборов
def scarf_(i,y0=1.765,f=.10,wave=.006):
    """платок по голове: лоб открыт, сзади складки к узлу"""
    a=np.arctan2(i.x,i.z);D=blend(i.egg((0,1.770,-.010),(.150,.160,.162)),i.egg((0,1.700,-.088),(.116,.110,.086)),.10);d=np.hypot(np.hypot(i.x,i.y-1.655),i.z+.165);u=np.arctan2(i.y-1.655,abs(i.x)+.004);D=D-(wave*np.sin(u*9)*sm(.26,.06,d))/K;pl=i.y-y0-.62*np.maximum(-(i.z-.02),0)*0-(i.z)*f;edge=np.maximum(-(i.y-y0-f*i.z)*sm(-.02,.02,i.z)-(1-sm(-.02,.02,i.z))*(i.y-1.600),-9);return D,edge/K
@hat('wreath',(-.22,1.40,-.30),(.22,1.98,.25),4400,cell=.0122)
def wreath(m):
    """светлый платок с каймой и венок из ромашек, маков и колосьев"""
    m.update(cl=cloth(0xFFF3DA,0xD0B688,4.),hem=cloth(0xD8452E,0x9A281C,5.),wh=Mat(0xFFFDF4,shine=.2),ye=Mat(0xFFC22E,shine=.4),red=cloth(0xF2502E,0xB82A1C,8.,.3),bl=cloth(0x5A8CF0,0x3458B0,8.,.3),lf=cloth(0x86BC4C,0x47802E,6.))
    A=np.arange(9)*40.
    def s(i):
        D,e=scarf_(i);sh=np.maximum(D,e);hm=np.maximum(np.maximum(D-.0035/K,e),-(e+.018/K));kn=low(i.egg((.018,1.655,-.172),(.024,.022,.020),True),*[i.horn([(sg*.012,1.645,-.176),(sg*.045,1.590,-.205),(sg*.060,1.520,-.200),(sg*.050,1.450,-.180)],[.014,.024,.027,.008],10) for sg in(-1,1)])
        W=[];C=[];R_=[];B=[];L=[]
        for k,a in enumerate(A):
            c,n=on(a,14 if k%2 else 18,(.158,.158,.166));p,q=bloom(i,c+n*.004,n,.034 if k%3 else .038,7 if k%3==0 else 5,.25);(W if k%3==0 else R_ if k%3==1 else B).append(p);C.append(q)
            for d in(-1,1): c2,n2=on(a+20+d*7,14+d*9,(.156,.158,.164));L.append(i.leaf(tuple(c2),(np.cos(np.radians(a+20))*d,.5*d+.2,-np.sin(np.radians(a+20))*d),tuple(n2),.052,.015,.2))
        return [(low(sh,kn),'cl'),(hm,'hem'),(low(*W),'wh'),(low(*R_),'red'),(low(*B),'bl'),(low(*C),'ye'),(low(*L),'lf')]
    return s
@hat('knotted',(-.20,1.55,-.25),(.20,2.06,.23),3600,cell=.0125)
def knotted(m):
    """рабочая косынка в горошек, узел надо лбом двумя ушками"""
    n=np.arange(80)+.5;h=1-2*n/80;w=np.pi*(1+5**.5)*n;Q=np.stack([np.cos(w)*np.sqrt(1-h*h),h,np.sin(w)*np.sqrt(1-h*h)],1)
    m.update(cl=cloth(0x8A62BC,0x523478,4.,.2),dk=cloth(0x6E4A9C,0x422A62,4.,.2),dot=Mat(0xFFE3A0,shine=.2))
    def s(i):
        D,e=scarf_(i,1.768,.12,.005);sh=np.maximum(D,e);v=[i.x,i.y-1.755,i.z+.010];r=np.sqrt(sum(c*c for c in v))+1e-6;v=[c/r for c in v];b=np.full(len(v[0]),-1.,F)
        for c in Q: b=np.maximum(b,v[0]*c[0]+v[1]*c[1]+v[2]*c[2])
        dt=np.maximum(np.maximum(D-.0016/K,-(D+.006/K)),np.maximum((np.sqrt(np.maximum(2-2*b,0))*r-.0115)/K,e+.020/K));rl=(np.hypot(np.hypot(i.x,(i.z+.004)/1.06)-.150,(i.y-1.790-.10*i.z)/1.35)-.0185-.002*np.sin(np.arctan2(i.x,i.z)*12+i.y*90))/K*.8
        kn=i.egg((0,1.812,.170),(.026,.024,.020));E=[i.horn([(sg*.010,1.818,.170),(sg*.048,1.868,.172),(sg*.082,1.925,.150),(sg*.104,1.960,.132)],[.015,.030,.026,.003],10) for sg in(-1,1)];return [(sh,'cl'),(dt,'dot'),(low(rl,kn),'dk'),(low(*E),'cl')]
    return s
@hat('furcap',(-.21,1.42,-.21),(.21,1.99,.22),4000,cell=.0128,relief=('fu',))
def furcap(m):
    """синяя шапка с вышивкой, белый мех по краю, помпоны на шнурках"""
    m.update(cl=cloth(0x4078C0,0x234878,4.),fu=Mat(cloudy(0xFFFBF4,0xD2C6B6,8),shine=.1,edge=.5,rise=lambda p:.045*fbm(p[0]*14,p[1]*9,p[2]*14,3)),em=Mat(0xFFF2D6,shine=.2),red=cloth(0xE0483A,0x962620,6.),cord=cloth(0xE0483A,0x962620,6.))
    def s(i):
        a=np.arctan2(i.x,i.z);D=dome(i,1.79,(.152,.176,.160));u=((a*7/3.14159)%1-.5)*.066;v=i.y-1.872;di=lambda q:(abs(u)/.8+abs(v)-q)*.65;e=low(np.maximum(di(.026),-di(.017)),abs(abs(v)-.036)-.0032);e=np.maximum(D-.0022/K,e/K);r=np.maximum(D-.0024/K,di(.0095)/K);rl=(np.hypot(np.hypot(i.x,(i.z+.004)/1.05)-.150,(i.y-1.802)/1.25)-.0340)/K*.85;bu=i.egg((0,1.952,-.004),(.034,.032,.034))
        cd=low(*[i.horn([(.140,1.790,.030),(.148,1.70,.052),(.132,1.60,.090),(.120,1.545,.118)],[.0060]*4,8,True)]);pm=low(i.egg((.118,1.520,.122),(.026,.026,.026),True),i.egg((.142,1.560,.096),(.020,.020,.020),True));return [(D,'cl'),(e,'em'),(low(r),'red'),(low(rl,bu,pm),'fu'),(cd,'cord')]
    return s
@hat('sunveil',(-.23,1.30,-.34),(.23,2.00,.23),4600,cell=.0138)
def sunveil(m):
    """невысокая расшитая шапочка, монеты на лбу и длинная бирюзовая накидка"""
    m.update(cl=cloth(0x2FB8AC,0x15706E,4.,.2),li=cloth(0x176A6A,0x0C4448,4.),hem=Mat(cloudy(0xFFC94E,0xC8821E,6),shine=.6,edge=.7),cap=cloth(0xE04A7E,0x94264C,4.,.2),gold=brass(0xFFDC72,0xC8861E),tq=bright(0xFFF0B8,.15))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);r=np.hypot(x,(z+.006)/1.05);cp=np.maximum(r-.150+.010*np.clip((y-1.8)/.1,0,1),np.maximum(1.776-y,y-1.880-.012*np.cos(a)-.034*np.clip(1-(r/.13)**2,0,1)))/K*.85-.002;bd=low(np.hypot(r-.151,y-1.786)-.0085,np.hypot(r-.142,y-1.880-.012*np.cos(a))-.0075)/K*.85;u=((a*8/3.14159)%1-.5)*.058;ro=np.maximum(cp-.0026/K,((abs(u)+abs(y-1.834)*.7)-.0165)/K*.7)
        t=np.clip((1.88-y)/.52,0,1);O=blend(i.egg((0,1.782,-.032),(.160,.112,.160)),i.egg((0,1.62,-.080),(.150,.22,.105)),.12);O=blend(O,i.egg((0,1.44,-.120),(.150,.17,.080)),.10)-(.010*np.sin(a*11+y*7)*sm(1.80,1.55,y))/K;fr=(-(z+.030+.10*np.clip((1.72-y)/.3,-.3,1)*0-.10*np.clip((y-1.78)/.1,0,1)))/K;fr=(z-(.010-.55*np.clip(y-1.80,0,.1)))/K;sh=np.maximum(np.maximum(O,-(O+.0115/K)),np.maximum(fr,-(y-1.340-.010*np.sin(x*60))/K));li=np.maximum(np.maximum(O+.010/K,-(O+.017/K)),np.maximum(fr+.003/K,-(y-1.350)/K));hm=low(np.hypot((O*K+.004),fr*K)-.0105,np.hypot(O*K+.005,y-1.340-.010*np.sin(x*60))-.0110)/K*.7;hm=np.maximum(hm,np.maximum(fr-.02/K,1.325/K-y/K))
        k=np.clip(np.round(a/.33),-3,3);cx=.158*np.sin(k*.33);cz=.166*np.cos(k*.33)-.006;U=(x-cx)*np.cos(k*.33)-(z-cz)*np.sin(k*.33);W=(x-cx)*np.sin(k*.33)+(z-cz)*np.cos(k*.33);p=np.hypot(U,y-1.755);cn=low(np.maximum(p-.0235,abs(W)-.0045)-.001,np.hypot(p-.0225,W-.001)-.0048,np.sqrt(p*p+(W-.002)**2)-.0080)/K*.75;g,j=brooch(i,(0,1.832,.156),(0,.05,1),.027)
        return [(cp,'cap'),(low(bd,cn,g),'gold'),(ro,'hem'),(sh,'cl'),(li,'li'),(hm,'hem'),(j,'tq')]
    return s
@hat('topknot',(-.20,1.60,-.27),(.24,2.10,.20),3800,cell=.0120)
def topknot(m):
    """узел волос на макушке, медные шпильки и повязка от жара"""
    hr=Mat(lambda p:mix(rgb(0x6A3218),rgb(0xC87238),np.clip(.5+.5*np.sin(np.arctan2(p[0],p[2]+.05)*9+p[1]*22+2*fbm(p[0]*5,p[1]*5,p[2]*5)),0,1)[:,None]),shine=.45,edge=.5,rise=lambda p:.030*np.sin(np.arctan2(p[0],p[2]+.05)*9+p[1]*22));m.update(hr=hr,cl=cloth(0xC8402E,0x7E201C,4.),ye=cloth(0xFFB63A,0xC87A1C,5.),cu=brass(0xF0A860,0xA05A26),am=bright(0xFF9A2E,.45))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z+.02);h=i.egg((0,1.770,-.012),(.142,.150,.152));h=np.maximum(h,-(y-1.80-.25*np.maximum(-z,0)*0)/K)-.0045*np.sin(a*14)/K*sm(1.80,1.84,y);yy=y-1.965;zz=z+.050;q=np.hypot(x,zz);b=np.arctan2(x,zz);bn=(np.hypot((q-.036),yy/1.05)-.040-.0055*np.sin(b*2+np.arctan2(yy,q-.036)*3))/K*.75;bn=low(bn,i.egg((0,1.985,-.050),(.034,.034,.034)))
        rl=(np.hypot(np.hypot(x,(z+.004)/1.06)-.146,(y-1.796-.14*z)/1.5)-.0175-.0022*np.sin(np.arctan2(x,z)*3+y*110))/K*.8;ye=(np.hypot(np.hypot(x,(z+.004)/1.06)-.1535,(y-1.797-.14*z)/1.1)-.0125)/K*.8;kn=low(*[i.horn([(sg*.008,1.772,-.160),(sg*.050,1.735,-.190),(sg*.074,1.672,-.190)],[.013,.024,.006],8) for sg in(-1,1)],i.egg((0,1.774,-.164),(.022,.020,.016)))
        pn=low(i.rod((-.105,1.930,.005),(.110,2.020,-.100),.0058),i.rod((.095,1.915,.020),(-.085,2.035,-.105),.0058));tp=low(i.egg((.114,2.022,-.102),(.0150,.0150,.0150)),i.egg((-.089,2.038,-.108),(.0150,.0150,.0150)));cu=low(pn,(np.hypot(np.hypot(x,z+.050)-.052,y-1.925)-.0085)/K*.8)
        return [(low(h,bn),'hr'),(low(rl,kn),'cl'),(ye,'ye'),(cu,'cu'),(tp,'am')]
    return s
@hat('duskhood',(-.22,1.34,-.33),(.22,2.08,.23),4400,cell=.0140)
def duskhood(m):
    """тёмный капюшон с острым верхом, мятная кайма с вышивкой и застёжка-лист"""
    m.update(cl=cloth(0x5C4684,0x332650,4.),li=cloth(0x2E2444,0x1C162C,4.),hem=cloth(0x9CE0C2,0x4E9A80,5.,.2),em=Mat(0xFFF0C8,shine=.3),lf=brass(0xFFD868,0xB8802A))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);O=blend(blend(i.egg((0,1.760,-.018),(.160,.168,.166)),i.egg((0,1.600,-.030),(.150,.130,.132)),.20),i.rod((0,1.850,-.09),(.0,1.930,-.265),.095,.016),.30);O=blend(O,i.egg((0,1.44,-.03),(.190,.085,.165)),.14);O=O-(.007*np.sin(np.hypot(z+.17,y-1.75)*62+abs(x)*14)*sm(.05,-.08,z)+.006*np.sin(a*8)*sm(1.60,1.46,y))/K
        up=np.where(y>1.700,(y-1.700)/.120,(y-1.700)/.34);q=np.hypot(x/.108,up);f=np.maximum((q-1)*.108/K*.8,-(z-.0)/K);sh=np.maximum(np.maximum(np.maximum(O,-(O+.0115/K)),-f),-(y-1.385-.012*np.sin(a*6))/K);li=np.maximum(np.maximum(np.maximum(O+.0095/K,-(O+.0175/K)),-f-.002/K),-(y-1.39)/K);hm=np.maximum(np.hypot((q-1.06)*.108,O*K+.002)-.0150,-(z+.0))/K*.7;hb=np.maximum(abs(O*K-.0005)-.0045,abs(y-1.398-.012*np.sin(a*6))-.0125)/K*.7
        t=np.arctan2(x,np.maximum(up,-9)*.108);k=np.round(t/.30);e=np.maximum((np.hypot((q-1.06)*.108,(t-k*.30)*.108*np.maximum(q,.3))-.0062),abs(O*K-.013)-.006)/K*.6;e=np.maximum(e,-(z-.02)/K);l=low(i.leaf((0,1.415,.150),(.45,1.,.1),(0,.2,1.),.095,.032,.1),i.leaf((0,1.415,.150),(-.7,.8,.1),(0,.2,1.),.072,.025,.1),i.egg((0,1.415,.152),(.0125,.0125,.0100)))
        return [(sh,'cl'),(li,'li'),(low(hm,hb),'hem'),(l,'lf')]
    return s
VEILS=('wreath','knotted','furcap','sunveil','topknot','duskhood')
# ================================================================ дети: шесть шапок
@hat('acorn',(-.22,1.70,-.22),(.22,2.12,.22),2600,cell=.0138)
def acorn(m):
    """шляпка огромного жёлудя с хвостиком и листом"""
    m.update(nut=Mat(cloudy(0x9A602E,0x6A3E1C,5),shine=.2,edge=.4),sc=Mat(cloudy(0xDCA058,0xB0743A,7),shine=.3,edge=.6),rim=Mat(cloudy(0xE8B468,0xA87034,8),shine=.3,edge=.6),st=bark(0x9A6A3C,0x5A3820),lf=cloth(0xF08A34,0xC04A1E,6.,.2),gr=cloth(0x9CCB52,0x548A30,6.,.2))
    def s(i):
        D=np.maximum(i.egg((0,1.782,-.004),(.178,.176,.182)),-(i.y-1.782)/K);r=np.hypot(i.x,i.z+.004);rm=(np.hypot(r-.170,(i.y-1.786)/1.2)-.0165)/K*.85;st=i.horn([(0,1.940,-.004),(.006,1.985,-.006),(.030,2.030,-.004),(.052,2.045,.004)],[.022,.015,.013,.017],8);a=np.arctan2(i.x,i.z+.004);e=np.arctan2(i.y-1.790,r);sc=[]
        for k,(e0,n_) in enumerate(((.20,15),(.42,14),(.65,12),(.89,9),(1.13,6))): u=(((a*n_/6.2832+k*.5)%1)-.5)*6.2832/n_*np.maximum(r,.02);v=(e-e0)*.178;sc.append(abs(u)/1.05+abs(v)*.82-.0290*(1 if k<4 else .9))
        sc=np.maximum(D-.0060/K,low(*sc)/K*.6);return [(D,'nut'),(sc,'sc'),(rm,'rim'),(st,'st'),(i.leaf((.010,1.955,.0),(.9,.40,.35),(-.3,1.,.1),.145,.042,.25),'lf'),(i.leaf((.0,1.955,-.01),(-.8,.45,-.25),(.3,1.,.1),.110,.034,.25),'gr')]
    return s
@hat('potlid',(-.27,1.66,-.22),(.27,2.03,.24),2800,cell=.0135)
def potlid(m):
    """медный котелок вместо каски: ручки, вмятина, заклёпки"""
    m.update(cu=Mat(lambda p:cloudy(0xF4A05A,0xB05C2C,3)(p),shine=.75,edge=.9,rise=hammered(1.6)),dk=Mat(cloudy(0x9A4E26,0x5E2C16,5),shine=.6,edge=.8),ir=iron(0x6A6E7C,0x40434E),riv=brass(0xFFD890,0xC08A3A))
    def s(i):
        r=np.hypot(i.x,i.z/1.04);R_=.166-.030*np.clip((i.y-1.86)/.10,0,1)**2;D=np.maximum(np.maximum(r-R_,i.y-1.960),1.772-i.y);D=np.sqrt(np.maximum(r-R_+.022,0)**2+np.maximum(i.y-1.960+.022,0)**2)+np.minimum(np.maximum(r-R_,i.y-1.960)+.022,0)-.022;D=np.maximum(D/K*.85,-(i.y-1.772)/K);D=cut(D,i.egg((.105,1.945,.125),(.046,.040,.046)));rm=low(np.hypot(r-.170,i.y-1.780)-.0125,np.hypot(r-.168,i.y-1.835)-.0050)/K*.85
        x=abs(i.x);h=low(i.horn([(.166,1.850,.040),(.225,1.868,.030),(.225,1.868,-.036),(.166,1.850,-.046)],[.0105,.0100,.0100,.0105],12,True));pl=low(*[np.maximum(np.hypot(i.y-1.850,i.z-z_)-.022,abs(x-.166)-.0065)/K*.8 for z_ in(.040,-.046)]);rv=low(*[i.egg((.172,1.850+d,z_),(.0060,.0060,.0060),True) for z_ in(.040,-.046) for d in(-.0125,.0125)]);kn=low(i.egg((0,1.985,0),(.024,.018,.024)),np.maximum(np.hypot(i.x,i.z)-.013,abs(i.y-1.965)-.014)/K*.8);return [(D,'cu'),(rm,'dk'),(low(h,pl,kn),'ir'),(rv,'riv')]
    return s
@hat('bobble',(-.22,1.40,-.22),(.22,2.13,.22),3600,cell=.0135,relief=('pm',))
def bobble(m):
    """вязаная шапка с полосами, ушами на шнурках и помпоном"""
    m.update(kn=cloth(0xE0483A,0xA82A22,4.),wb=cloth(0xFFF4E0,0xD8C09A,6.),zz=cloth(0x2E94A8,0x1C6474,6.),rb=cloth(0xFFF2DC,0xCDB48C,8.),pm=Mat(cloudy(0xFFFBF0,0xD8C8AC,9),shine=.05,edge=.5,rise=lambda p:.060*fbm(p[0]*17,p[1]*17,p[2]*17,3)),cd=cloth(0x2E8A9C,0x1A5866,5.))
    def s(i):
        D=dome(i,1.775,(.160,.186,.166));r=np.hypot(i.x,(i.z+.004)/1.05);rb=(np.hypot(r-.156,(i.y-1.796)/1.7)-.0185)/K*.8;ea=blend(i.egg((.150,1.715,.006),(.020,.085,.060),True),i.egg((.142,1.650,.014),(.015,.034,.034),True),.08);cd=i.horn([(.136,1.625,.018),(.134,1.560,.040),(.122,1.490,.070)],[.0085,.0080,.0080],7,True);tz=low(*[i.horn([(.121,1.490,.072),(.121+dx,1.440,.076+dz)],[.0120,.0135],3,True) for dx,dz in((0,0),(.008,.006),(-.008,.004))]);pm=i.egg((.0,2.000,-.004),(.066,.062,.066));a=np.arctan2(i.x,i.z);v=i.y-1.878;wb=np.maximum(D-.0030/K,(abs(v)-.0270)/K);z=(abs(((a*9/3.1416)%1)*2-1)*2-1)*.0125;zz=np.maximum(D-.0058/K,(abs(v-z)*.8-.0070)/K);w2=np.maximum(D-.0030/K,(abs(i.y-1.924)-.0065)/K);rb=rb-.0035*abs(np.sin(a*22))/K;return [(low(D,ea),'kn'),(low(wb,w2),'wb'),(zz,'zz'),(rb,'rb'),(pm,'pm'),(cd,'cd'),(tz,'pm')]
    return s
@hat('tassel',(-.20,1.70,-.21),(.27,1.99,.21),3000,cell=.0120)
def tassel(m):
    """расшитая тюбетейка с кистью на боку"""
    m.update(cl=cloth(0x1E7C86,0x124E58,4.,.2),lt=Mat(cloudy(0xFFEFC4,0xE0BC78,8),shine=.2),rd=cloth(0xE8542E,0xA83018,6.,.2),gold=Mat(cloudy(0xFFCB52,0xC8861E,7),shine=.6,edge=.7),ts=Mat(cloudy(0xF0603A,0xA82A1C,10),shine=.2,edge=.5,rise=lambda p:.03*np.sin(np.arctan2(p[0]-.19/K,p[2]-.09/K)*12)))
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,(i.z+.004)/1.05);sq=.156-.004*np.cos(a*4);top=1.905-.28*np.maximum(r-.05,0)**1.2;D=np.maximum(np.maximum(r-sq+.012*np.clip((i.y-1.79)/.1,0,1),i.y-top),1.774-i.y)/K*.8-.004;rm=low(np.hypot(r-.158,i.y-1.784)-.0100,np.hypot(r-.150,i.y-1.876)-.0062)/K*.85;bt=i.egg((0,1.912,-.004),(.018,.013,.018));cd=i.horn([(0,1.918,0),(.075,1.918,.030),(.150,1.888,.070),(.186,1.840,.088)],[.0062]*4,12);kn=i.egg((.188,1.832,.089),(.0145,.0165,.0145));ts=i.horn([(.189,1.826,.090),(.192,1.780,.092),(.193,1.728,.094)],[.013,.020,.022],7);u=(((a*6/3.1416)%1)-.5)*3.1416/6*.156;v=i.y-1.832;dm=abs(u)*.80+abs(v);t=(abs(((a*5/3.1416)%1)-.5)*3.1416/5*r);tp=np.maximum(np.maximum(D-.0030/K,(1.888-i.y)/K),low(np.maximum(t-.30*np.maximum(r-.03,0)*.5,abs(r-.082)-.044))/K*.6);lt=np.maximum(np.maximum(D-.0030/K,(dm-.0315)/K*.7),(abs(v)-.034)/K);rd=np.maximum(np.maximum(D-.0058/K,(dm-.0185)/K*.7),(abs(v)-.034)/K);return [(D,'cl'),(low(lt),'lt'),(low(rd,tp),'rd'),(low(rm,bt,cd,kn),'gold'),(ts,'ts')]
    return s
@hat('drakehood',(-.24,1.50,-.27),(.24,2.10,.27),4400,cell=.0130)
def drakehood(m):
    """самодельный капюшон-ящер: глаза-пуговицы, рожки, зубцы по гребню"""
    m.update(sk=cloth(0xD8482C,0x8E2418,4.,.15),be=cloth(0xFFC060,0xD08428,5.),sp=cloth(0xFFB03A,0xD86A1C,5.,.2),wh=Mat(0xFFF6E4,shine=.6),bl=Mat(0x2A1C22,shine=.8),hn=Mat(cloudy(0xF2E2BE,0xB49468,6),shine=.4,edge=.6),thr=THREAD)
    def s(i):
        x,y,z=i.x,i.y,i.z;X=abs(x);O=blend(i.egg((0,1.768,-.012),(.160,.170,.170)),i.egg((0,1.625,-.040),(.142,.110,.122)),.16);O=blend(O,i.egg((0,1.842,.120),(.104,.052,.110)),.10);up=np.where(y>1.690,(y-1.690)/.118,(y-1.690)/.30);q=np.hypot(x/.112,up);f=np.maximum((q-1)*.112/K*.8,-(z-.01)/K);sh=np.maximum(np.maximum(np.maximum(O,-(O+.013/K)),-f),-(y-1.545-.008*np.sin(np.arctan2(x,z)*7))/K);hm=np.maximum(np.hypot((q-1.05)*.112,O*K+.002)-.0125,-(z-.0))/K*.7
        T=low(*[i.horn([(x_,1.806-.9*x_*x_,.182-1.6*x_*x_),(x_,1.776-.9*x_*x_,.186-1.6*x_*x_)],[.0115,.0015],4) for x_ in(-.075,-.045,-.015,.015,.045,.075)]);ew=i.egg((.070,1.905,.120),(.034,.034,.026),True);eb=i.egg((.076,1.908,.140),(.0165,.0185,.0125),True);nl=i.egg((.030,1.880,.205),(.0085,.0070,.0070),True);hn=i.horn([(.095,1.900,.020),(.128,1.955,.0),(.140,2.010,-.020),(.130,2.050,-.030)],[.026,.021,.013,.002],10,True)
        S_=[];P=[(1.945,.035),(1.955,-.045),(1.915,-.125),(1.835,-.180),(1.745,-.195),(1.655,-.180)]
        for k,(py,pz) in enumerate(P): d=np.array([0,py-1.765,pz+.012]);d/=np.linalg.norm(d);t=np.array([0,d[2],-d[1]]);u=(y-py)*d[1]+(z-pz)*d[2];v=(y-py)*t[1]+(z-pz)*t[2];h=(.062,.070,.070,.062,.052,.040)[k];S_.append(np.maximum(np.maximum(abs(v)-(.036)*np.clip(1-u/h,0,1.4),X-.0085*np.clip(1.2-u/h,.3,1)),-u-.02)/K*.6)
        return [(sh,'sk'),(low(hm),'be'),(low(*S_),'sp'),(low(ew,T),'wh'),(low(eb,nl),'bl'),(hn,'hn')]
    return s
@hat('pumpkin',(-.24,1.68,-.24),(.24,2.13,.24),2800,cell=.0140)
def pumpkin(m):
    """крышка тыквы вместо шапки: рёбра, хвостик завитком, лист"""
    m.update(pk=Mat(lambda p:mix(rgb(0xF8A03A),rgb(0xC04E12),np.clip(.5-.5*np.cos(np.arctan2(p[0],p[2])*9),0,1)[:,None]**2),shine=.5,edge=.5),fl=Mat(cloudy(0xFFDC8A,0xE0A048,8),shine=.2),st=bark(0x8AA05A,0x4A5C30),lf=cloth(0x7AA848,0x3E6A30,6.,.2),vn=cloth(0x9CC060,0x5C8438,6.))
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,i.z+.002);rb=1-.075*np.cos(a*9)**8*0-.060*(1-abs(np.cos(a*4.5)))**1.5;D=(np.sqrt((r/rb)**2+((i.y-1.780)/.90)**2)-.190+.030*np.exp(-(r/.05)**2)*np.clip((i.y-1.8)/.1,0,1))/K*.8;z=1.782+.011*(abs(((a*9/6.2832)%1)*2-1)*2-1);D=np.maximum(D,-(i.y-z)/K*.8);fl=np.maximum(np.maximum((np.sqrt((r/rb)**2+((i.y-1.780)/.90)**2)-.183)/K*.8,-(i.y-z+.006)/K*.8),(i.y-1.80)/K)
        st=i.horn([(0,1.905,0),(.004,1.965,0),(-.020,2.020,.006),(-.056,2.040,.014)],[.034,.021,.018,.021],10);lf=i.leaf((.012,1.935,.0),(1.,.22,.25),(-.2,1.,.0),.165,.058,.35);t=np.linspace(0,1,7);vn=i.horn([(.02+.10*u+.022*np.cos(u*13),1.945+.04*u+.020*np.sin(u*13),-.04-.10*u) for u in t],[.0065]*7,26);return [(D,'pk'),(fl,'fl'),(st,'st'),(lf,'lf'),(vn,'vn')]
    return s
LIDS=('acorn','potlid','bobble','tassel','drakehood','pumpkin')

# ================================================================ поклажа мастеров: шесть, в метрах от лопаток, назад это -z
@thing('firewood',(-.34,-.36,-.34),(.34,.36,.06),4600,cell=.0165)
def firewood(m):
    """вязанка: берёзовые и дубовые поленья на рогатой раме"""
    bk=Mat(lambda p:mix(rgb(0xF2EEE6),rgb(0x3A3230),(sm(.60,.68,fbm(p[0]*2.2+3,p[1]*11,p[2]*11,2)))[:,None]),shine=.2,edge=.4);m.update(bi=bk,ok=bark(0x9A6A44,0x5A3A26),cut=Mat(lambda p:cloudy(0xF6D49A,0xD8A25E,9)(p),shine=.15,edge=.5),fr=pole(0x9A6A3E,0x5C3C22),rope=wrap(0xD8B478,0x8A6838,12.,1.2))
    L=[(-.105,-.105,.050,0,.29),(.0,-.115,.052,1,.27),(.103,-.100,.047,0,.28),(-.055,-.190,.048,1,.28),(.050,-.188,.050,0,.26),(-.150,-.185,.040,0,.25),(.148,-.180,.042,1,.27),(.0,-.262,.044,0,.25),(-.098,-.258,.038,1,.24)]
    def s(i):
        B=[];O=[];C=[]
        for y,z,r,k,h in L:
            y=y+.02;d=np.hypot(i.y-y-.012*np.sin(i.x*6+z*40),i.z-z)-r-.003*np.sin(np.arctan2(i.y-y,i.z-z)*5+z*30);q=np.maximum(d,abs(i.x+.02*np.sin(z*60))-h);(O if k else B).append(q/K*.85);C.append(np.maximum(d+.008,abs(abs(i.x+.02*np.sin(z*60))-h)-.0055)/K*.8)
        x=abs(i.x);f=low(i.rod((.115,-.34,-.040),(.135,.27,-.040),.0165,.0150,True),i.horn([(.135,.26,-.040),(.150,.31,-.050),(.185,.345,-.055)],[.015,.013,.010],5,True),i.rod((-.12,-.20,-.040),(.12,-.20,-.040),.0125),i.rod((-.12,.17,-.040),(.12,.17,-.040),.0125),i.rod((.118,-.22,-.040),(.120,-.235,-.235),.0125,.011,True))
        ry_=[]
        for c in(-.150,.160): yy=i.y-.020;zz=i.z+.170;e=np.maximum(abs(yy)-.150,0);g=np.maximum(abs(zz)-.115,0);sh=np.hypot(yy/.196,zz/.158);ry_.append((np.hypot((sh-1)*.165,i.x-c-.02*np.sin(yy*8))-.0125)/K*.55)
        return [(low(*B),'bi'),(low(*O),'ok'),(low(*C),'cut'),(f,'fr'),(low(*ry_),'rope')]
    return s
@thing('orebasket',(-.26,-.34,-.38),(.26,.32,.02),4200,cell=.0160)
def orebasket(m):
    """плетёный короб с рудой и кристаллом"""
    m.update(wk=Mat(cloudy(0xC8904E,0x8E5C30,6),shine=.2,edge=.6),wd=Mat(cloudy(0xE6B46C,0xA87038,7),shine=.25,edge=.6),st=Mat(cloudy(0x9A93A4,0x625C6E,5),shine=.25,edge=.7,rise=stony(.8)),cu=Mat(cloudy(0xFFA05A,0xC05A26,6),shine=.8,edge=.8),cr=gem(0x5AD8F0),le=hide(0x6A4028,0x3E2416))
    g=np.random.default_rng(7);P=[(np.cos(a)*r_,.150+.03*g.random(),-.185+np.sin(a)*r_*.8,.050+.020*g.random(),k%3) for k,(a,r_) in enumerate(((0,.0),(.3,.100),(1.5,.095),(2.6,.105),(3.8,.098),(5.0,.100)))]
    def s(i):
        x,y,z=i.x,i.y,(i.z+.185)/.80;r=np.hypot(x,z);t=np.arctan2(x,z);R_=np.interp(y,[-.30,-.05,.14],[.130,.168,.186]);v=(y+.30)/.046;d=np.maximum(np.maximum(r-R_-.0045*np.sin(y*137),-(r-R_+.022)*1.),np.maximum(-.30-y,y-.14));bt=np.maximum(r-R_+.01,abs(y+.292)-.010);w_=2*np.pi/16;b_=(t+w_/2)%w_-w_/2;ri=np.maximum(np.hypot(b_*R_,r-R_-.003)-.0105,np.maximum(-.29-y,y-.14));hp=low(ri,*[np.hypot((r-np.interp(y0,[-.30,-.05,.14],[.130,.168,.186])-.008),y-y0)-w_ for y0,w_ in((.142,.0180),(-.290,.0150),(-.080,.0110))])
        A=[];B=[];C=[]
        for px,py,pz,q,k in P: e=i.egg((px,py,pz),(q,q*.80,q*.9));(A if k!=1 else B).append(e)
        C=low(i.crystal((.030,.150,-.170),(.070,.300,-.150),.036,6,.35),i.crystal((-.030,.150,-.200),(-.075,.265,-.215),.028,6,.35,.4),i.crystal((.075,.150,-.215),(.150,.235,-.235),.022,6,.35,.2));sp=np.maximum(np.maximum(abs(abs(x)-.090)-.0155,r-R_-.014),np.maximum(-(r-R_-.004),np.maximum(abs(y+.07)-.19,-z)));return [(low(d,bt)/K*.75,'wk'),(hp/K*.75,'wd'),(low(*A),'st'),(low(*B),'cu'),(C,'cr'),(sp/K*.7,'le')]
    return s
@thing('snowpack',(-.36,-.40,-.34),(.36,.42,.03),5200,cell=.0170,relief=('fu',))
def snowpack(m):
    """снегоступы крест-накрест, скатка меха и термос-бочонок"""
    m.update(wd=pole(0xD89A5A,0x94602E),net=hide(0xF0DCB0,0xB89A68,.2),fu=Mat(cloudy(0xE8DCC8,0x9A866E,7),shine=.1,edge=.5,rise=lambda p:.055*fbm(p[0]*9,p[1]*14,p[2]*14,3)),sk=hide(0x8E5C3C,0x583422,.2),st=cloth(0xD8402E,0x8E201C,5.),gold=brass(),le=hide(0x5E3A26,0x38211A))
    def s(i):
        W=[];N=[]
        for sg in(-1,1):
            c,k=np.cos(sg*.50),np.sin(sg*.50);u=i.x*c+(i.y-.05)*k;v=-i.x*k+(i.y-.05)*c;w=i.z+.070+.026*(sg>0);hw=.092*np.clip(1-np.clip(-(v+.05)/.30,0,1)**2,.08,1);yy=np.clip(v,-.05,.20);q=np.where(v>.0,np.hypot(u/.092,np.maximum(v-.16,0)/.11),abs(u)/hw);d=np.where(v>.16,(q-1)*.092,abs(u)-hw);d=np.maximum(d,-.33-v);W.append(np.hypot(d,w)-.0125);tl=np.maximum(np.hypot(u,w)-.0105,abs(v+.34)-.07);W.append(tl);cr=low(np.hypot(abs(v-.12),w)-.0085,np.hypot(abs(v+.06),w)-.0085);W.append(np.maximum(cr,d))
            a=(u+v)*.707;b=(u-v)*.707;gx=abs((a/.040)%1-.5)*.040;gy=abs((b/.040)%1-.5)*.040;N.append(np.maximum(np.minimum(np.hypot(gx,w),np.hypot(gy,w))-.0050,d))
        r=np.hypot(i.y+.235,i.z+.150);t=np.arctan2(i.y+.235,i.z+.150);rl=np.maximum(r-.088,abs(i.x)-.235)/K*.85;en=np.maximum(r-.074+0*t,abs(abs(i.x)-.236)-.0055-.0040*np.sin(r*300+t))/K*.7;sb=np.maximum(np.maximum(r-.1000,-(r-.080)),abs(abs(i.x)-.130)-.0140)/K*.8;bk=(np.hypot(np.maximum(abs(abs(i.x)-.130),abs(i.y+.235))-.0170,i.z+.250)-.0050)/K*.8
        return [(low(*W)/K*.7,'wd'),(low(*N)/K*.7,'net'),(rl,'fu'),(en,'sk'),(sb,'st'),(bk,'gold')]
    return s
@thing('waterjars',(-.30,-.36,-.36),(.30,.40,.03),4600,cell=.0155)
def waterjars(m):
    """два расписных кувшина в верёвочной сетке и скатанная циновка"""
    m.update(cl=Mat(cloudy(0xE88A50,0xB0522A,4),shine=.4,edge=.6),bl=Mat(cloudy(0x2FA8B0,0x186068,6),shine=.5),wh=Mat(cloudy(0xFFF0CC,0xD8BC88,6),shine=.4),dk=VOID,ro=wrap(0xD8B478,0x8A6838,12.,1.2),mt=cloth(0xF0C860,0xB07E2C,6.),me=cloth(0xD8482E,0x8E241A,6.))
    def s(i):
        x=abs(i.x)-.120;q=type(i)(((x)/K,i.p[1],(i.z+.140)/K));Y=[-.330,-.322,-.22,-.08,.03,.085,.125,.150,.162];R_=[.030,.052,.100,.122,.092,.046,.042,.060,.058];j=turned(q,Y,R_)-.004/K;j=np.maximum(j,-turned(q,[.10,.15,.17],[.030,.044,.046]));r=np.hypot(q.x,q.z);a=np.arctan2(q.x,q.z);sk=np.maximum(j-.0030/K,-(j+.006/K));bl=np.maximum(sk,low(abs(i.y+.005)-.0135,abs(i.y+.150)-.0110)/K*.9);z=(abs(((a*7/3.1416)%1)*2-1)*2-1)*.022;wh=np.maximum(sk,(abs(i.y+.078-z)*.72-.0085)/K)
        h=low(q.horn([(.044,.115,0),(.092,.110,0),(.104,.050,0),(.092,-.005,0)],[.0110,.0115,.0110,.0100],10));dk=np.maximum(r-.042,abs(i.y-.128)-.006)/K*.8
        rn=low(*[(np.hypot(r-np.interp(y0,Y,R_)-.006,i.y-y0)-.0085)/K*.75 for y0 in(-.215,.060)]);t=np.arctan2(i.y-.262,i.z+.090);rr=np.hypot(i.y-.262,i.z+.090);R0=rr-.066;mt=np.maximum(R0,abs(i.x)-.270)/K*.85-.0012*np.sin(i.x*330)/K;me=np.maximum(np.maximum(R0-.0030,-(R0+.008)),low(abs(abs(i.x)-.225)-.0150,abs(i.x)-.0200))/K*.85;kn=low(*[(np.hypot(R0-.004,abs(i.x)-.130)-.0090)/K*.75]);cd=i.rod((.130,.20,-.050),(.120,.10,-.060),.0085,.0085,True)
        return [(low(j,h),'cl'),(bl,'bl'),(wh,'wh'),(dk,'dk'),(low(rn,kn,cd),'ro'),(mt,'mt'),(me,'me')]
    return s
@thing('coalbin',(-.27,-.36,-.38),(.27,.36,.03),4600,cell=.0155)
def coalbin(m):
    """железный короб с тлеющим углём и клещи"""
    m.update(ir=Mat(cloudy(0x6A6678,0x3A3644,5),shine=.6,edge=.9,rise=hammered(1.5)),br=brass(0xE8A050,0x96561E),ho=bright(lambda p:mix(rgb(0xFFB030),rgb(0xE8380E),sm(.35,.62,fbm(p[0]*11,p[1]*11,p[2]*11,2))[:,None]),.75),co=Mat(cloudy(0x4A4450,0x221E28,8),shine=.4,edge=.9,rise=stony(.6)),le=hide(0x6A4028,0x3E2416),dk=VOID)
    g=np.random.default_rng(5);P=[(x,.120+.022*g.random(),-.185+z,.036+.014*g.random(),(k*7)%5) for k,(x,z) in enumerate(((-.12,-.07),(-.05,-.08),(.03,-.07),(.11,-.08),(-.11,.0),(-.03,.01),(.05,.0),(.12,.01),(-.07,.07),(.01,.07),(.09,.07),(.0,-.02)))]
    def s(i):
        x,y,z=i.x,i.y,i.z+.185;k=np.interp(y,[-.30,.12],[.80,1.]);ax=abs(x)-.172*k;az=abs(z)-.118*k;d=np.hypot(np.maximum(ax+.03,0),np.maximum(az+.03,0))+np.minimum(np.maximum(ax,az)+.03,0)-.03;sh=np.maximum(np.maximum(d,-(d+.013)),np.maximum(-.30-y,y-.120));bt=np.maximum(d,abs(y+.292)-.010);rb=low(*[np.maximum(np.hypot(d-.002,(y-y0))-.0125,-9) for y0 in(.122,-.045,-.285)]);u=low(*[np.sqrt((x-px)**2+(y-y0)**2+(d-.010)**2)-.0095 for px in(-.13,-.045,.045,.13) for y0 in(-.045,)]);hl=low(*[np.maximum(np.maximum(abs(abs(x)-.085)-.010,abs(y-.045)-.034),abs(d)-.03) for _ in(0,)]);hh=np.maximum(np.maximum(abs(abs(x)-.0)-.0,0),0)
        sh=np.maximum(sh,-np.maximum(np.maximum(low(abs(abs(x)-.095),abs(x))-.0095,abs(y-.030)-.038),-9));gl=np.maximum(np.maximum(d+.012,-(d+.030)),np.maximum(abs(y-.03)-.055,-9))
        H_=[];C=[]
        for px,py,pz,r,q in P: (H_ if q<2 else C).append(i.egg((px,py,pz),(r,r*.85,r)))
        T=low(*[i.horn([(sg*.052,.330,-.120),(sg*.040,.21,-.130),(sg*.012,.12,-.150),(-sg*.020,.03,-.170)],[.0110,.0115,.0120,.0110],12) for sg in(-1,1)]);wr=low(*[i.horn([(sg*.052,.330,-.120),(sg*.044,.255,-.126)],[.0165,.0155],4) for sg in(-1,1)])
        return [(low(sh,bt)/K*.8,'ir'),(low(rb,u)/K*.75,'br'),(low(gl/K*.8,*H_),'ho'),(low(*C),'co'),(T,'ir'),(wr,'le')]
    return s
@thing('ropecoil',(-.27,-.36,-.32),(.30,.42,.03),4800,cell=.0150)
def ropecoil(m):
    """моток верёвки, скатанный холст, лопатка и зелёный фонарь"""
    m.update(ro=wrap(0xD8BC88,0x8A6C40,16.,1.4),cl=cloth(0x8E80A8,0x54486C,5.),en=cloth(0xC8BCD8,0x8A7CA0,6.),le=hide(0x6A4A38,0x3E2A20),wo=pole(0xA8784C,0x6A4428),st=Mat(cloudy(0x9AA4B4,0x5C6678,5),shine=.65,edge=.9,rise=hammered(1.)),me=brass(0xB8C8A8,0x64785A),gl=bright(lambda p:mix(rgb(0xD8FFD0),rgb(0x2EC87A),sm(.0,.22,np.hypot(p[0]-.185/K,p[2]+.135/K))[:,None]),.85),dk=iron(0x4A4E54,0x2C3036))
    def s(i):
        x,y,z=i.x+.02,i.y+.03,i.z+.095;r=np.hypot(x/1.0,y/1.12);a=np.arctan2(x,y);C=low(*[np.hypot(r-.135-.004*np.sin(a*3+k),z-k0)-.0205 for k,(k0) in enumerate((-.045,-.005,.035))],*[np.hypot(r-.166-.004*np.sin(a*2+k),z-k0)-.0195 for k,k0 in enumerate((-.025,.015))]);tie=low(*[np.maximum(np.hypot((r-.150)*1.0,(z+.005)*.80)-.058,abs((a-q+np.pi)%(2*np.pi)-np.pi)*.150-.020) for q in(.9,-2.2)]);tie=np.maximum(tie,-np.hypot((r-.150),(z+.005)*.8)+.030)
        rr=np.hypot(i.y+.265,i.z+.115);t=np.arctan2(i.y+.265,i.z+.115);rl=np.maximum(rr-.062-.002*np.sin(t*4+i.x*9),abs(i.x)-.215)/K*.85;en=np.maximum(rr-.052,abs(abs(i.x)-.216)-.005-.0035*np.sin(rr*330+t))/K*.7;st=np.maximum(np.maximum(rr-.0700,-(rr-.055)),abs(abs(i.x)-.120)-.0115)/K*.8
        c,k=np.cos(.42),np.sin(.42);u=(i.x+.02)*c+(i.y)*k;v=-(i.x+.02)*k+(i.y)*c;w=i.z+.170;sh=np.maximum(np.hypot(u,w)-.0135,abs(v-.02)-.24)/K*.85;W=np.interp(v,[.21,.23,.33,.395,.41],[.046,.062,.060,.030,.004]);bl=np.maximum(np.maximum(abs(u)-W,abs(w-.03*(u/.06)**2)-.0065),np.maximum(.215-v,v-.41))/K*.7;so=np.maximum(np.hypot(u,w)-.0190,abs(v-.225)-.035)/K*.8
        q=type(i)((i.p[0]-.185/K,i.p[1]+.10/K,i.p[2]+.135/K));g=turned(q,[-.060,-.055,.0,.055,.060],[.030,.036,.040,.036,.030]);f=q.fold(4);fr=low(turned(q,[-.085,-.078,-.062,-.056],[.036,.048,.048,.040]),turned(q,[.056,.062,.080,.105,.112],[.040,.050,.036,.016,.006]),f.rod((.0415,-.060,0),(.0415,.060,0),.0050),(np.hypot(np.hypot(q.x,q.y-.125)-.0185,q.z)-.0045)/K*.8);hk=i.horn([(.100,.10,-.060),(.150,.11,-.100),(.185,.045,-.135)],[.0070]*3,7)
        return [(C/K*.8,'ro'),(tie/K*.7,'le'),(rl,'cl'),(en,'en'),(st,'le'),(low(sh),'wo'),(low(bl,so),'st'),(g,'gl'),(fr,'me'),(hk,'dk')]
    return s
PACKS=('firewood','orebasket','snowpack','waterjars','coalbin','ropecoil')
# ================================================================ инструмент в кулаке: y вдоль древка, z вверх
@thing('broom',(-.14,-1.10,-.14),(.14,.42,.14),3400,cell=.0140)
def broom(m):
    """берёзовая метла: пучок прутьев в три обхвата, кривое древко"""
    m.update(wd=pole(0xC89A60,0x8A5E34),tw=Mat(cloudy(0xE0B050,0x94662A,9),shine=.2,edge=.6),t2=Mat(cloudy(0xB88238,0x74481E,9),shine=.2,edge=.6),rd=wrap(0xD8402E,0x861E1A,14.,1.2),le=cloth(0x8AC04E,0x4A8230,6.,.2))
    g=np.random.default_rng(2);A=[(k*2.4+g.uniform(-.2,.2),g.uniform(.85,1.12),g.uniform(-.045,.03)) for k in range(16)]
    def s(i):
        w=i.horn([(0,-.70,0),(.006,-.30,0),(-.006,.10,.003),(.004,.40,0)],[.0165,.0170,.0165,.0145],14);T=[[],[]]
        for k,(a,r_,d) in enumerate(A): c,q=np.cos(a),np.sin(a);R0=.026 if k%3 else .012;R1=(.105 if k%3 else .045)*r_;T[k%2].append(i.horn([(c*R0,-.600,q*R0),(c*(R0+.010),-.720,q*(R0+.010)),(c*(R0*.4+R1*.6),-.880,q*(R0*.4+R1*.6)),(c*R1,-1.055+d,q*R1)],[.0125,.0155,.0135,.0030],10))
        co=turned(i,[-1.00,-.90,-.72,-.60,-.585],[.050,.056,.036,.030,.020]);bd=low(*[turned(i,[y0-.016,y0-.010,y0+.010,y0+.016],[r0-.004,r0,r0,r0-.004]) for y0,r0 in((-.640,.0440),(-.700,.0490))]);lv=low(i.leaf((.044,-.66,.01),(.7,.7,.3),(.2,-.2,1.),.060,.020,.2),i.leaf((.030,-.69,.040),(.5,-.6,.7),(1.,.2,.2),.055,.018,.2));return [(w,'wd'),(low(co,*T[0]),'tw'),(low(*T[1]),'t2'),(bd,'rd'),(lv,'le')]
    return s
@thing('toysword',(-.13,-.18,-.05),(.13,.74,.05),2400,cell=.0110)
def toysword(m):
    """меч из доски: выструганный клинок с зарубками, гарда на верёвке, лента"""
    m.update(wd=Mat(grain(0xF0CC8C,0xC08E50,1,8.),shine=.25,edge=.7,rise=woody(1,8.)),gd=Mat(grain(0xA86E3E,0x6E4424,0,8.),shine=.25,edge=.6,rise=woody(0,8.)),ro=wrap(0xF0E0B8,0xA88C58,16.,1.2),rb=cloth(0xE4482E,0x98241C,5.),kn=Mat(0x8A5C34,shine=.2))
    def s(i):
        y=i.y;W=np.interp(y,[.03,.10,.55,.66,.715],[.024,.034,.034,.026,.002]);b=np.maximum(np.maximum(abs(i.x)-W,abs(i.z)-.0125*np.clip(1.25-abs(i.x)/np.maximum(W,.004)*.7,.3,1)),np.maximum(.03-y,y-.712))/K*.75
        for x0,y0,r in((.040,.34,.012),(-.042,.47,.011),(.041,.19,.009)): b=np.maximum(b,-(np.hypot(i.x-x0,y-y0)-r)/K)
        g=np.maximum(np.maximum(abs(i.x)-.110,abs(y-.062-.10*i.x*i.x)-.0195),abs(i.z)-.0190)/K*.85-.002;gr=i.rod((0,-.125,0),(0,.05,0),.0165,.0175);pm=i.egg((0,-.140,0),(.026,.024,.022));x_=low(*[np.maximum(np.maximum(abs((i.x*sg+(y-.062)))*.707-.0085,abs(i.z)-.0245),np.hypot(i.x,y-.062)-.040)/K*.8 for sg in(-1,1)]);wr=np.maximum(i.helix(.0165,6.,.0065,-.095,.030),-9.);kn=low(*[np.maximum(np.hypot(i.x-.008,(y-.29)/1.5)-.0085,abs(i.z)-.0140)/K*.8]);rb=low(i.horn([(.010,-.120,.012),(.040,-.150,.020),(.052,-.170,.014)],[.0075,.013,.004],6),i.horn([(-.004,-.122,.014),(-.030,-.150,.026),(-.036,-.172,.018)],[.0075,.012,.004],6));return [(b,'wd'),(low(g,gr,pm),'gd'),(low(x_,wr),'ro'),(kn,'kn'),(rb,'rb')]
    return s
@thing('sledge',(-.15,-.34,-.09),(.15,.62,.09),3000,cell=.0125)
def sledge(m):
    """кувалда: гранёная голова с битой кромкой, медные обручи, клин"""
    m.update(st=Mat(cloudy(0x8A94A6,0x525C70,5),shine=.65,edge=1.1,rise=hammered(1.6)),br=brass(0xE8A050,0x96561E),wd=pole(0xB8804A,0x74482A),wr=wrap(0x3E6C96,0x1E3A56,10.),ir=iron())
    def s(i):
        y=i.y-.480;ax=abs(i.x);h=.062+.010*np.clip((ax-.09)/.03,0,1)-.016*np.clip((ax-.118)/.02,0,1);q=np.maximum(abs(y),abs(i.z));o=np.maximum(q,(abs(y)+abs(i.z))*.74);hd=np.maximum(o-h,ax-.136)/K*.8;cl=low(*[np.maximum(o-.0680,abs(ax-.052)-.0105)/K*.8]);w=i.horn([(0,-.30,0),(.005,-.10,0),(-.004,.15,0),(0,.40,0),(0,.565,0)],[.0205,.0195,.0190,.0205,.0190],10);pm=turned(i,[-.330,-.322,-.290,-.272],[.012,.028,.029,.021]);wg=np.maximum(np.maximum(abs(i.x)-.012,abs(i.z)-.020),abs(i.y-.565)-.012)/K*.8;return [(hd,'st'),(cl,'br'),(w,'wd'),(low(pm,wg),'ir'),(np.maximum(i.helix(.0190,8.,.0072,-.175,.085),-9.),'wr'),(low(i.torus(.400,.0260,.0060)),'br')]
    return s
THINGS['choppy']=(swap(THINGS['hatchet'][0],dict(wrap=wrap(0x4E8C4A,0x28502A,9.),nail=brass())),*THINGS['hatchet'][1:4],THINGS['hatchet'][4])
# ================================================================ мелочи на теле
@thing('neckcloth',(-.17,-.20,-.17),(.17,.09,.22),2400,cell=.0120)
def neckcloth(m,a=KB,b=KA):
    """шейный платок: два витка, узел сбоку, треугольник на груди"""
    m.update(a=dye(a),b=dye(b,.8))
    def s(i):
        L=[]
        for y,R,r,tx,tz,k in((.022,.094,.031,.14,-.05,0),(-.006,.106,.029,-.10,-.14,2)):
            yy=i.y-y+tx*i.z-tz*i.x;q=np.hypot(i.x,(i.z-.004)/.95)-R;t=np.arctan2(i.x,i.z);L.append((np.hypot(q,yy)-r+.0040*abs(np.sin(np.arctan2(yy,q)*3+t*2.+k)))/K*.82)
        zc=.112+.20*np.maximum(-i.y,0)**1.2;f=.0050*np.sin(i.x*70);y1=-.150+1.05*abs(i.x);tr=np.maximum(np.maximum(abs(i.z-zc-f+1.4*i.x*i.x)-.0075,y1-i.y),i.y-.02)/K*.62;ed=np.maximum(np.maximum(abs(i.z-zc-f+1.4*i.x*i.x)-.0095,abs(i.y-y1-.012)*.7-.0075),i.y-.0)/K*.62;kn=low(i.egg((.060,-.004,.118),(.026,.026,.022)),*[i.horn([(.060,-.006,.122),(.060+dx,-.045,.142),(.062+dx*1.5,-.092,.146)],[.012,.019,.007],6) for dx in(-.012,.026)]);return [(low(*L,tr,kn),'a'),(ed,'b')]
    return s
@thing('toolpocket',(-.09,-.075,-.02),(.09,.13,.045),2200,cell=.0085)
def toolpocket(m):
    """нагрудный карман фартука: стамеска, складной метр, карандаш"""
    m.update(le=hide(0x8E5C3A,0x5C3822),thr=THREAD,wd=pole(0xE0A45C,0xA06A34),st=Mat(cloudy(0xC0CAD8,0x7E8AA0,6),shine=.8,edge=.8),ye=Mat(cloudy(0xFFD050,0xD89A20,8),shine=.4),rd=Mat(0xD8402E,shine=.4),gold=brass())
    def s(i):
        x,y,z=i.x,i.y,i.z;zz=z-.010+1.2*x*x;d=np.maximum(np.maximum(abs(x)-.066+.10*np.maximum(-y,0)*.5,abs(y+.010)-.050),abs(zz)-.0125)/K*.8-.003;hm=np.maximum(np.maximum(abs(x)-.069,abs(y-.036)-.0085),abs(zz)-.0165)/K*.8;st=np.maximum(dashes(np.hypot(abs(x)-.057,zz-.0165),y,.0145,.0042,.0025),y-.026)/K*.7;st=low(st,dashes(np.hypot(y+.052,zz-.0165),x,.0145,.0042,.0025)/K*.7)
        ch=low(i.rod((-.036,.030,.010),(-.038,.088,.012),.0105,.0125),i.egg((-.038,.098,.012),(.0140,.0125,.0135)));fe=i.collar(.046,.007,.0) if False else i.rod((-.036,.044,.010),(-.0362,.056,.0105),.0128);ru=np.maximum(np.maximum(abs(x-.004+.10*(y-.05))-.0110,abs(y-.050)-.052),abs(zz-.001)-.0055)/K*.8;pe=i.rod((.036,.0,.008),(.042,.092,.010),.0070);pt=i.rod((.042,.090,.010),(.0432,.110,.0105),.0070,.0008);sd=i.egg((0,.016,.030),(.0090,.0090,.0060));return [(d,'le'),(hm,'le'),(st,'thr'),(ch,'wd'),(low(fe,sd),'gold'),(ru,'ye'),(pe,'rd'),(pt,'wd')]
    return s
@thing('shawl',(-.25,-.24,-.22),(.25,.10,.24),4200,cell=.0145)
def shawl(m):
    """шаль на плечах: складки, полоса, бахрома по краю, брошь"""
    m.update(a=dye(KB),b=dye(KA,.8),fr=dye(KB,.9),gold=brass(0xFFD868,0xB8802A),gem=gem(0xE8503A))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);O=blend(i.egg((0,-.125,-.002),(.226,.158,.152)),i.egg((0,.000,-.004),(.118,.070,.112)),.10);O=O-.0085*np.sin(a*9+y*16)*sm(.05,-.10,y)/K;lo=-.140-.055*np.maximum(-np.cos(a),0)**2-.050*np.exp(-((abs(a)-.0)/.55)**2)+.030*np.exp(-((abs(a)-1.57)/.5)**2);op=np.maximum(np.maximum(abs(x)-.35*np.maximum(-.02-y,0),-z),-9)
        sh=np.maximum(np.maximum(O,-(O+.013/K)),np.maximum(lo-y,y-.055)/K*.8);sh=np.maximum(sh,-(op/K));st=np.maximum(np.maximum(O-.0026/K,-(O+.006/K)),np.maximum((abs(y-lo-.036)-.0095)/K*.8,-(op-.004)/K));rl=(np.hypot(np.hypot(x,(z-.002)/.98)-.100,y-.030+.10*z)-.0270+.0040*abs(np.sin(np.arctan2(y-.03,np.hypot(x,z)-.1)*3+a*2)))/K*.8
        n=34;t=2*np.pi/n;b=(a+t/2)%t-t/2;k=a-b;r=np.hypot(x,z);D=O*K;fr=np.maximum(np.hypot(r*np.sin(b),D+.004)-.0072,np.maximum(y-lo-.006,lo-.036-y))/K*.6;fr=np.maximum(fr,-(op-.003)/K);bg,j=brooch(i,(0,-.022,.122),(0,.05,1),.026);return [(low(sh,rl),'a'),(st,'b'),(fr,'fr'),(bg,'gold'),(j,'gem')]
    return s
@thing('kidscarf',(-.18,-.34,-.17),(.18,.10,.24),3200,cell=.0130)
def kidscarf(m):
    """толстый вязаный шарф на вырост: два витка и хвост в полоску с кистями"""
    m.update(a=dye(KB,.8),b=dye(KA,.85),fr=Mat(0xFFF0D0,shine=.1))
    def s(i):
        L=[]
        for y,R,r,tx,tz,k in((.036,.096,.036,.10,-.06,0),(-.006,.112,.036,-.14,.12,2)):
            yy=i.y-y+tx*i.z-tz*i.x;q=np.hypot(i.x,(i.z-.004)/.95)-R;t=np.arctan2(i.x,i.z);L.append((np.hypot(q,yy)-r+.0045*abs(np.sin(t*16+k)))/K*.80)
        T=[];B=[];F_=[]
        for x0,x1,L_,w,z0 in((.055,.105,.255,.036,.142),(.030,.010,.165,.032,.152)):
            t=np.clip(-(i.y+.0)/L_,0,1);xc=x0+(x1-x0)*t;zc=z0-.020+.050*np.sin(t*1.7);d=np.maximum(np.maximum(abs(i.x-xc)-w*(.8+.2*t),abs(i.z-zc-.004*np.sin((i.x-xc)*170))-.0130),np.maximum(i.y-.01,-L_-i.y))/K*.7-.002;bz=np.minimum(abs(t-.50),abs(t-.82))*L_/K-.0155/K;T.append(np.maximum(d,-bz));B.append(np.maximum(d-.0020/K,bz))
            for h in(-.75,-.25,.25,.75): F_.append(i.horn([(x1+h*w,-L_+.004,z0+.029),(x1+h*w*1.1,-L_-.042,z0+.032)],[.0095,.0075],3))
        return [(low(*L,*T),'a'),(low(*B),'b'),(low(*F_),'fr')]
    return s
@thing('slingshot',(-.07,-.10,-.03),(.07,.11,.03),1500,cell=.0085)
def slingshot(m):
    """рогатка за поясом"""
    m.update(wd=bark(0xB07A48,0x6E4628),ru=Mat(0x3A2E34,shine=.3),le=hide(0xC8402E,0x7E201A))
    def s(i): return [(low(i.horn([(0,-.095,0),(0,-.02,0),(.0,.01,0)],[.0140,.0130,.0135],6),i.horn([(0,.0,0),(.034,.040,0),(.040,.090,0)],[.0130,.0115,.0105],8,True)),'wd'),(low(i.horn([(.040,.080,.012),(.022,.045,.026),(.0,.035,.030)],[.0042,.0042,.0042],7,True),(np.hypot(np.hypot(abs(i.x)-.040,i.z)-.0110,i.y-.078)-.0042)/K*.8),'ru'),(np.maximum(np.maximum(abs(i.x)-.017,abs(i.y-.034)-.0100),abs(i.z-.030)-.0050)/K*.8,'le')]
    return s
def fixed(H,n):
    """вещь для чужой кости: шапка, поклажа или инструмент по имени файла"""
    k=int(n[-1]) if n[-1].isdigit() else 0
    if n[:3]=='cap': return CAPS[k],'hat'
    if n[:4]=='veil': return VEILS[k],'hat'
    if n[:3]=='lid': return LIDS[k],'hat'
    if n[:4]=='pack': return PACKS[k],'pack'
    return dict(axe='choppy',hammer='sledge',broom='broom',sword='toysword')[n],'tool'
