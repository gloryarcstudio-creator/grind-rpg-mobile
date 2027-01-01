"""Жители посёлков, отлитые по формулам: шляпы, каска, ушанка, платок, повязки, фонари, инструмент, поклажа.
Шапки в осях головы (crowns.In: лицо в +z, макушка 1.83), инструмент в осях кулака (weapons.At: y вдоль древка, x наружу, z вверх), остальное в метрах героя.
Новая вещь: функция под @crown или @arm, потом put(...) в наряде жителя (folk.py)."""
import os,numpy as np,forge,crowns,weapons
from kiln import *
from armory import LEATHER,VOID
from crowns import In,bright,cloth,K,low,SILVER,brim,Y0
from weapons import At,arm,ARMS,bark,pole,tongue,turned,stud,disk_,fire_mat,feather_mat
F=np.float32
class On(In): leaf=At.leaf;feather=At.feather
# ---------------------------------------------------------------- очередь: каждая вещь отливается в своём процессе
JOBS=[]
def put(f,*a,**k): JOBS.append((f,a,k))
def _run(i):
    f,a,k=JOBS[i]
    try: m=f(*a,**k)
    except Exception as e: import traceback;raise RuntimeError(f"{f.__name__} {[x for x in a if isinstance(x,str)]}: {''.join(traceback.format_exception(e))[-500:]}") from None
    return m,getattr(m,'calm',.25)
def pour():
    import multiprocessing as mp
    if not JOBS: return []
    with mp.get_context('fork').Pool(4) as P: r=P.map(_run,range(len(JOBS)),1)
    JOBS.clear();o=[]
    if os.environ.get('LOUD'): print(' '.join(str(len(m.f)) for m,_ in r))
    for m,c in r: m.cast=True;m.calm=c;o.append(m)
    return o
HATS={}
def hat(name,lo,hi,tris,**kw):
    def g(f): HATS[name]=(f,lo,hi,tris,kw);return f
    return g
def wear(H,name,bone='Head',cls=On,shift=(0,0,0)):
    f,lo,hi,tris,kw=HATS[name];m={};g=f(m)
    return forge.cast(H,bone,lambda p:g(cls(p)),m,(np.eye(3)*K,np.array([0,Y0,0])+shift),In.P(lo),In.P(hi),tris,kw.get('cell',.014),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief')})
def held(H,name,sd='.R',**k): return weapons.make(H,name,sd,**k)
# ---------------------------------------------------------------- материалы
def felt(a,b,s=.10): return Mat(cloudy(a,b,4.),shine=s,edge=.45,rise=lambda p:.010*fbm(p[0]*14,p[1]*14,p[2]*14,3))
def hide(a,b,s=.40): return Mat(cloudy(a,b,5.),shine=s,edge=.6,rise=lambda p:.012*fbm(p[0]*11,p[1]*11,p[2]*11,3))
def steel(a=0xB4BECC,r=1.2): return Mat(a,metal=True,rise=hammered(r),rough=.25)
def iron(a=0x565260,b=0x383440): return Mat(cloudy(a,b,6),shine=.45,edge=.8,rise=hammered(1.))
def brass(a=0xE2A83E,b=0xA8701E): return Mat(cloudy(a,b,5),shine=.7,edge=.8,rise=hammered(.7))
THREAD=Mat(0xF0D8A4,shine=.15)
# ---------------------------------------------------------------- общие формы
def plait(i,R,y,n,A,B,r,zk=1.05,zc=-.004,tilt=0.):
    """косичка из трёх прядей обручем"""
    x,z=i.x,(i.z-zc)/zk;a=np.arctan2(x,z);q=np.hypot(x,z)-R;Y=i.y-y-tilt*(i.z-zc);return [(np.hypot(q-B*np.sin(2*t),Y-A*np.sin(t))-r)/K*.62 for t in(n*a+k*2.0944 for k in range(3))]
def around(i,n,R,zk=1.05,zc=-.004,ph=0.):
    """n одинаковых вещей по кругу: точка в осях ближайшей (x вбок, y, z наружу)"""
    x,z=i.x,(i.z-zc)/zk;a=np.arctan2(x,z)-ph;t=2*np.pi/n;a=(a+t/2)%t-t/2;r=np.hypot(x,z);return r*np.sin(a),i.y,r*np.cos(a)-R
def dashes(d,s,step,l,r):
    """стежки: d — расстояние до линии шва, s — путь вдоль неё"""
    t=s-np.round(s/step)*step;return np.sqrt(d*d+np.maximum(abs(t)-l,0)**2)-r
def brooch(i,c,n,r):
    """круглая бляха: обод, бусины по краю, камень"""
    n=np.array(n,float);n/=np.linalg.norm(n);u=np.cross([0,1.,0],n);u/=np.linalg.norm(u);v=np.cross(n,u);q=[i.x-c[0],i.y-c[1],i.z-c[2]];U_,V_,W_=[sum(q[j]*e[j] for j in range(3)) for e in(u,v,n)];p=np.hypot(U_,V_);a=np.arctan2(U_,V_);t=2*np.pi/12;b=(a+t/2)%t-t/2
    rim=low(np.maximum(p-r,abs(W_)-r*.16)-r*.03,np.hypot(p-r*.96,W_-r*.12)-r*.13,np.hypot(p-r*.56,W_-r*.18)-r*.11,np.sqrt((p*np.cos(b)-r*.77)**2+(p*np.sin(b))**2+(W_-r*.17)**2)-r*.085)/K*.8;return rim,(np.sqrt(p*p+((W_-r*.12)/.7)**2)-r*.50)/K*.65
# ================================================================ Мирон: войлочная шляпа
def pinch(i,top,w,d,front=.0):
    """тулья: купол с продольным заломом и двумя вмятинами спереди"""
    D=blend(i.egg((0,top-.095,-.006),(w,.100,w*1.05)),i.egg((0,1.790,-.004),(w+.016,.050,(w+.016)*1.04)),.10);D=cut(D,i.rod((0,top+.010,.080),(0,top+.004,-.080),d,d*.9));return cut(D,i.egg((w*.70,top-.034,w*.88),(.034,.050,.050),True))
@hat('bush',(-.32,1.70,-.32),(.33,2.12,.32),6000,cell=.0145)
def bush(m):
    m.update(felt=felt(0xC08A54,0x8E5C34),under=felt(0x80543A,0x5E3A26),hem=hide(0x6A4226,0x42281A),braid=hide(0x7A4A2A,0x4A2C1A),gold=brass(),thr=THREAD,red=feather_mat(0xF05A36,0xA82A20),pale=feather_mat(0xFFF0CC,0xD8A650),quill=Mat(0xFFF6E0,shine=.3))
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,(i.z+.004)/1.04);t=np.clip((r-.135)/.12,0,1.25);H_=1.768+t**1.5*(.050*np.sin(a)**2-.014)+.007*np.sin(a*3+1.)*t;R_=.264+.010*np.sin(a*2+.8)+.006*np.sin(a*5)
        br=np.maximum((abs(i.y-H_)-.0065)*.75,(r-R_)*.95)/K;un=np.maximum((abs(i.y-H_+.0062)-.0042)*.75,(r-R_+.010)*.95)/K;ed=(np.hypot(r-R_,i.y-H_)-.0098)/K*.72;st=dashes(np.hypot(r-R_+.020,i.y-H_-.0070),a*.25,.0205,.0058,.0026)/K*.7
        D=pinch(i,1.955,.128,.030);cr=np.maximum(blend(D-(.0020*np.sin(i.y*46+a*2))/K,br,.05),-(i.y-H_+.004)/K)
        P=low(*plait(i,.1505,1.812,11,.0115,.0055,.0082,1.04,-.004))
        c=(.118,1.822,.104);g,_=brooch(i,c,(.74,.10,.68),.024)
        fa=i.feather((.134,1.798,.078),(.34,1.,-.40),(.42,.30,.86),.285,.034,.30);fb=i.feather((.140,1.796,.060),(.72,1.,-.46),(.42,.45,.80),.215,.029,.30)
        return [(low(cr),'felt'),(un,'under'),(ed,'hem'),(st,'thr'),(P,'braid'),(g,'gold'),(fa,'red'),(fb,'pale')]
    return s
# ================================================================ Савва: широкополая шляпа могильщика
@hat('digger',(-.33,1.69,-.34),(.33,2.02,.33),5400,cell=.0145)
def digger(m):
    m.update(felt=felt(0x46584E,0x2A3830),under=felt(0x25302A,0x18201C),hem=felt(0x5C7064,0x3C4C42),band=cloth(0xA26CB0,0x6E4480,4.,.2),gold=brass(0xD6D2C4,0x8E8C88),patch=felt(0x7E6A8C,0x5C4A6A),thr=THREAD)
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,(i.z+.004)/1.04);t=np.clip((r-.135)/.13,0,1.25);H_=1.774-t**1.6*(.034*np.sin(a)**2-.006)+.008*np.sin(a*3+.4)*t+.004*np.sin(a*7)*t;R_=.250+.008*np.sin(a*3+2)+.004*np.sin(a*7)
        br=np.maximum((abs(i.y-H_)-.0065)*.75,(r-R_)*.95)/K;un=np.maximum((abs(i.y-H_+.0062)-.0042)*.75,(r-R_+.010)*.95)/K;ed=(np.hypot(r-R_,i.y-H_)-.0088)/K*.72
        sl=.020*np.cos(a-.5);w=.136-.012*np.clip((i.y-1.80)/.15,0,1);q=np.hypot(i.x,(i.z+.004)/1.04)-w+.003*np.sin(a*2+i.y*30);topy=1.948+sl-.018*np.clip(1-(r/.09)**2,0,1);D=np.sqrt(np.maximum(q+.022,0)**2+np.maximum(i.y-topy+.022,0)**2)+np.minimum(np.maximum(q,i.y-topy)+.022,0)-.022
        cr=np.maximum(blend(D/K*.85,br,.06),-(i.y-H_+.004)/K);bd=np.maximum(np.hypot(i.x,(i.z+.004)/1.04)-.1435+.012*np.clip((i.y-1.80)/.15,0,1),abs(i.y-1.814)-.0205)/K*.9-.010*np.sin(i.y*190+a*2)/K*.1
        x,y,z=i.x,i.y-1.814,i.z-.147;bx=np.maximum(np.maximum(abs(x)-.031,abs(y)-.030),abs(z)-.008);ho=np.maximum(abs(x)-.018,abs(y)-.0175);bk=low(np.maximum(bx,-ho),np.maximum(np.maximum(abs(x+.004)-.024,abs(y)-.0045),abs(z-.003)-.007))/K*.9
        U=(a-.95)*.14;V_=i.y-1.885;pq=np.maximum(abs(U+V_*.2)-.030,abs(V_-U*.15)-.027);pt=np.maximum(pq,abs(D)-.0042)/K*.75;s1=low(dashes(np.hypot(abs(U+V_*.2)-.0265,D-.0045),V_,.013,.0038,.0022),dashes(np.hypot(abs(V_-U*.15)-.0235,D-.0045),U,.013,.0038,.0022));s1=np.maximum(s1,pq-.002)/K*.7
        return [(cr,'felt'),(un,'under'),(ed,'hem'),(bd,'band'),(bk,'gold'),(pt,'patch'),(s1,'thr')]
    return s
# ================================================================ Марта: каска рудокопа с фонарём
@hat('miner',(-.21,1.71,-.22),(.21,1.98,.25),6400,cell=.0125)
def miner(m):
    def worn(p):
        n=fbm(p[0]*8,p[1]*8,p[2]*8,3);c=mix(rgb(0xF2A81E),rgb(0xFFD84E),sm(-.1,.8,p[1]+.3*n)[:,None]);return mix(c,rgb(0xC8860E),(.55*sm(.60,.80,n))[:,None])
    m.update(paint=Mat(worn,shine=.75,edge=.7),rib=Mat(cloudy(0xE88E14,0xC06C0C,5),shine=.75,edge=.8),strap=hide(0x6A4028,0x402418),brass=brass(),rivet=brass(0xF4D27A,0xC08A30),lens=bright(lambda p:mix(rgb(0xFFDC80),rgb(0xFFA024),sm(.01,.11,np.hypot(p[0],p[1]-.375))[:,None]),.95),dark=iron())
    c=np.array([0,1.834,.172]);n=np.array([0,.10,1.]);n/=np.linalg.norm(n)
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);r=np.hypot(x,z/1.07);D=i.egg((0,1.770,0),(.1500,.170,.1600));t=np.clip((r-.145)/.05,0,1.2);fr=np.maximum(0,np.cos(a))**2;bk=np.maximum(0,-np.cos(a))**2;H_=1.767-.012*t-.008*fr*t;R_=.174+.026*fr+.012*bk
        br=np.maximum((abs(y-H_)-.0060)*.85,r-R_)/K;cr=np.maximum(blend(D,br,.05),-(y-H_+.003)/K);ed=(np.hypot(r-R_,y-H_)-.0085)/K*.8
        rb=np.maximum(np.maximum(i.egg((0,1.770,0),(.158,.1795,.1685)),np.minimum(abs(x)-.0165,abs(abs(x)-.062)-.0075)/K),-(y-1.800)/K);rb=rb-.002/K
        st=np.maximum(np.maximum(i.egg((0,1.770,0),(.1545,.1745,.1645)),abs(y-1.808-.030*np.cos(a))/K-.0125/K),-9)
        p,l=disk_(i,c,n,.05,.03);hs=low(np.maximum(p-.0375,abs(l+.010)-.024)-.003,np.hypot(p-.0395,l-.016)-.0080,np.hypot(p-.0385,l+.022)-.0062)/K*.85;hs=np.maximum(hs,-np.maximum(p-.031,-(l-.004))/K);ln=(np.sqrt(p*p+((l-.004)/.50)**2)-.0325)/K*.5
        X=x;Y=y-c[1];cg=np.maximum(np.hypot(abs(X)-.0125,l-.0205+p*p*3)-.0030,p-.040)/K*.8;kn=low(i.rod((.034,1.834,.165),(.056,1.834,.162),.0090,.0090,True),i.egg((.058,1.834,.162),(.007,.0115,.0115),True))
        u,v,w=around(i,12,.158,1.07,0.,.26);rv=(np.sqrt(u*u+(v-1.784)**2+w*w)-.0078)/K
        return [(cr,'paint'),(low(rb,ed),'rib'),(st,'strap'),(low(hs,kn),'brass'),(ln,'lens'),(cg,'dark'),(rv,'rivet')]
    return s
# ================================================================ Рада: плетёная повязка с бляхой и перьями
@hat('scout',(-.20,1.52,-.20),(.20,1.88,.20),4200,cell=.0125)
def scout(m):
    m.update(red=cloth(0xE4503A,0xA82A22,5.,.2),cord=hide(0x7A4A2A,0x4C2E1C),cop=brass(0xF0B45A,0xB06A24),gem=gem(0x36C8E8),pale=feather_mat(0xFFF6E2,0xCDBFA6),dark=feather_mat(0x6A86A8,0x2E4664),bead=bright(0x5AE0E8,.25))
    def s(i):
        P=plait(i,.1185,1.772,9,.0130,.0060,.0100,1.20,.000,.05);e=low(*[i.band(1.772+d,.0032,.1165,.0068,1.20,.000,.05) for d in(-.0225,.0225)])
        g,k=brooch(i,(0,1.780,.158),(0,.12,1),.0330);sg,sk=brooch(i,(.1235,1.772,.040),(.97,.05,.22),.0195);x,y,z=i.x,i.y,i.z
        fa=low(i.feather((.130,1.758,.036),(.12,-1.,-.06),(1,.05,.2),.165,.0185,-.10),i.feather((.128,1.758,.012),(.10,-1.,-.32),(1,.05,-.1),.130,.0165,-.10));fd=i.feather((.131,1.758,.024),(.16,-1.,-.18),(1,.05,.05),.205,.0170,-.12)
        tie=low(i.horn([(.010,1.765,-.146),(.030,1.700,-.176),(.034,1.610,-.170)],[.0085,.0075,.0055],7),i.horn([(-.010,1.765,-.146),(-.026,1.690,-.180),(-.018,1.580,-.176)],[.0085,.0075,.0055],7),i.egg((0,1.767,-.150),(.020,.017,.013)));bd=low(i.egg((.034,1.606,-.170),(.0105,.0105,.0105)),i.egg((-.018,1.576,-.176),(.0105,.0105,.0105)))
        return [(low(P[0],P[1]),'red'),(P[2],'cord'),(low(e,tie),'cord'),(low(g,sg),'cop'),(low(k,sk),'gem'),(fa,'pale'),(fd,'dark'),(bd,'bead')]
    return s
# ================================================================ Тойво: ушанка из шитой кожи, мех растёт отдельно (furs)
def furm(a,b): return Mat(cloudy(a,b,7),shine=.1,edge=.5,rise=lambda p:.030*fbm(p[0]*20,p[1]*9,p[2]*20,3))
@hat('trapper',(-.22,1.46,-.21),(.22,1.99,.22),4800,cell=.0135,relief=('fu',))
def trapper(m):
    m.update(skin=hide(0x86583C,0x573424),fu=furm(0xF2EADC,0xC4B49C),cord=hide(0x4A3022,0x2E1C14),thr=THREAD,bone=BONE)
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z+.006);D=i.egg((0,1.800,-.006),(.146,.150,.152));sm_=np.minimum(abs(x),abs(z+.006));dome=np.maximum(D+.010*np.exp(-(sm_/.006)**2)/K,-(y-1.80)/K)
        st=low(dashes(np.hypot(abs(x)-.0115,D*K-.0),z,.021,.0062,.0028),dashes(np.hypot(abs(z+.006)-.0115,D*K),x,.021,.0062,.0028));st=np.maximum(st,1.862-y)/K*.6;bt=i.egg((0,1.951,-.006),(.019,.012,.019))
        q=np.hypot(x,(z+.006)/1.05);rl=(np.hypot(q-.142,(y-1.812-.006*np.cos(a*2))/1.25)-.030)/K*.85
        fl=blend(i.egg((.145,1.715,-.004),(.020,.105,.066),True),i.egg((.137,1.640,.010),(.016,.040,.040),True),.10);inn=blend(i.egg((.130,1.712,-.002),(.020,.112,.074),True),i.egg((.124,1.632,.012),(.018,.046,.048),True),.10)
        u,v,w=abs(x),y,z;sf=dashes(np.hypot(np.hypot((v-1.70)/1.55,w+.0)-.050,fl*K),np.arctan2(w,(v-1.70)/1.55)*.05,.0165,.005,.0026);sf=np.maximum(sf,abs(fl*K)-.004)/K*.6
        cd=low(i.horn([(.130,1.600,.018),(.120,1.545,.052),(.106,1.500,.088)],[.0070,.0062,.0062],8,True));tg=i.rod((.090,1.496,.092),(.120,1.488,.086),.0085,.0085,True)
        return [(low(dome,fl,bt),'skin'),(low(rl,inn),'fu'),(low(st,sf),'thr'),(cd,'cord'),(tg,'bone')]
    return s
# ================================================================ Зарина: платок с монетами
@hat('caravan',(-.21,1.48,-.28),(.21,1.95,.20),6400,cell=.0120)
def caravan(m):
    n=np.arange(104)+.5;h=1-2*n/104;w=np.pi*(1+5**.5)*n;Q=np.stack([np.cos(w)*np.sqrt(1-h*h),h,np.sin(w)*np.sqrt(1-h*h)],1)
    m.update(pk=cloth(0xDE4686,0x9C2456,3.,.25),dot=Mat(0xFFD27A,shine=.2),lin=cloth(0x7A1C46,0x541030,4.),hem=Mat(cloudy(0xFFC94E,0xD08A20,6),shine=.6,edge=.7),gold=brass(0xFFD766,0xC88A22),tq=bright(0x2ED0C4,.18),thr=THREAD)
    def s(i):
        x,y,z=i.x,i.y,i.z;a=i.a(-.03);O=blend(blend(i.egg((0,1.755,-.018),(.156,.158,.162)),i.egg((0,1.620,-.030),(.150,.110,.128)),.20),i.rod((0,1.780,-.10),(0,1.690,-.190),.075,.045),.22)
        ang=np.arctan2(abs(x),np.maximum(y-1.62,.001)*.9+.02);fo=(.0085*np.sin((np.hypot(z+.17,y-1.70))*74+abs(x)*16)*sm(.06,-.08,z)+.0062*np.sin(a*9+y*26)*sm(1.78,1.60,y))/K;O=O-fo
        up=np.where(y>1.700,(y-1.700)/.128,(y-1.700)/.80);q=np.hypot(x/.1130,up);face=(q-1)*.112/K*.8;face=np.maximum(face,-(z-.01)/K);sh=np.maximum(np.maximum(O,-(O+.011/K)),-face);sh=np.maximum(sh,-(y-1.505-.010*np.sin(a*5))/K);lin=np.maximum(np.maximum(np.maximum(O+.009/K,-(O+.017/K)),-face-.002/K),-(y-1.51)/K)
        hem=np.maximum(np.maximum(np.hypot((q-1.045)*.112,np.clip(O*K+.002,-9,9)*1.0)-.0120,-(z+.01)),1.512-y)/K*.70
        v=[x,y-1.72,z+.018];r=np.sqrt(sum(c*c for c in v))+1e-6;v=[c/r for c in v];e=np.full(len(x),-1.,F)
        for c in Q: e=np.maximum(e,v[0]*c[0]+v[1]*c[1]+v[2]*c[2])
        dt=np.maximum(np.maximum(np.maximum(O-.0014/K,-(O+.006/K)),(np.sqrt(np.maximum(2-2*e,0))*r-.0100)/K),np.maximum(-face+.018/K,-(y-1.525)/K))
        jw=(np.sqrt(x*x+(y-1.866)**2+((z-.140)/.8)**2)-.0150)/K*.8;jr=(np.hypot(np.hypot(x,y-1.866)-.0170,z-.139)-.0052)/K*.8
        return [(sh,'pk'),(dt,'dot'),(lin,'lin'),(hem,'hem'),(jr,'gold'),(jw,'tq')]
    return s
@hat('coins',(-.15,1.66,.02),(.15,1.86,.19),2600,cell=.0064)
def coins(m):
    m.update(gold=brass(0xFFDC72,0xC8861E),dark=brass(0xC8861E,0x8A5410))
    def s(i):
        x,y,z=i.x,i.y,i.z;t=np.arctan2(x/.1130,(y-1.690)/.128);k=np.clip(np.round(t/.36),-3,3);cx=.1130*np.sin(k*.36);cy=1.694+.128*np.cos(k*.36);zc=.147-.62*np.maximum(abs(cx)-.03,0)**1.25
        dx,dy,l=x-cx,y-(cy-.0205),z-zc;p=np.hypot(dx,dy);a=np.arctan2(dx,dy);cn=low(np.maximum(p-.0160,abs(l)-.0030)-.001,np.hypot(p-.0155,l-.001)-.0034,np.hypot(p-.0078,l-.0030)-.0022,np.sqrt(p*p+(l-.002)**2)-.0044)/K*.75;lk=(np.hypot(np.hypot(dx,y-cy+.0005)-.0046,l)-.0021)/K*.8
        return [(cn,'gold'),(lk,'dark')]
    return s
# ================================================================ Кузьма: бандана узлом назад
@hat('kerchief',(-.17,1.60,-.30),(.17,1.95,.18),6400,cell=.0115)
def kerchief(m):
    m.update(red=cloth(0xC8402C,0x86201A,4.),dot=Mat(0xFFDFA0,shine=.1),hem=cloth(0x8E2420,0x5E1614,5.),plain=cloth(0xB83426,0x7C1C18,5.))
    k0=np.array([0,1.762,-.158])
    def s(i):
        x,y,z=i.x,i.y,i.z;D=i.egg((0,1.770,-.004),(.1440,.156,.1530));u=np.arctan2(y-k0[1],abs(x)+.004);d=np.hypot(np.hypot(x,y-k0[1]),z-k0[2]);w=.0050*np.sin(u*9)*sm(.24,.06,d)+.0030*np.sin(u*5+1.)*sm(.34,.12,d);D=D-w/K;pl=y-1.757-.085*(z-0.)*1.;dome=np.maximum(D,-pl/K);hem=np.maximum(D-.0050/K,(abs(pl-.004)-.0105)/K)
        r=np.hypot(x,z+.004);t=np.arctan2(x,z+.004);u=(t/(2*np.pi/22))%1-.5;q=(abs(u)*2*np.pi/22*r/.0085+abs(pl-.034)/.0085-1)*.0060;dt=np.maximum(D-.0018/K,low(q,abs(pl-.0205)-.0024,abs(pl-.0475)-.0024)/K*.9)      # узор только каймой: сплошной горошек делал из кузнеца мухомор
        kn=low(blend(i.egg((.017,1.765,-.166),(.022,.020,.017),True),i.egg((0,1.762,-.170),(.012,.022,.016)),.03));T=[]
        for sg,L in((1,.150),(-1,.120)):
            P=[(sg*.012,1.752,-.172),(sg*.040,1.715,-.205),(sg*.052,1.690-L*.45,-.222),(sg*(.040+.02*sg),1.690-L*.80,-.232)];q=type(i)((i.p[0],i.p[1],i.p[2]));T.append(i.horn(P,[.011,.017,.022,.012],10)*.9)
        tl=low(*T);tl=np.maximum(tl,-(low(*T)+.013/K)) if False else tl
        return [(dome,'red'),(dt,'dot'),(hem,'hem'),(low(kn,tl),'plain')]
    return s
# ---------------------------------------------------------------- вещи на теле и в руках: чертёж в метрах от точки t, A поворачивает его в оси героя
THINGS={}
def thing(name,lo,hi,tris,**kw):
    def g(f): THINGS[name]=(f,lo,hi,tris,kw);return f
    return g
def lay(H,bone,name,t=(0,0,0),k=1.,A=None,*a,**o):
    f,lo,hi,tris,kw=THINGS[name];m={};g=f(m,*a);A=np.eye(3) if A is None else np.array(A,float);kw={**kw,**o}
    return forge.cast(H,bone,lambda p:g(At(p)),m,(A*K*k,np.array(t,float)),At.P(lo),At.P(hi),tris,kw.pop('cell',.014),kw.pop('colour',.03),relief=kw.pop('relief',()),**{'up':(0,1,0),**kw})
def hold(H,name,sd='.R',at=(0,0,0),k=1.,*a,**o):
    """вещь в кулаке: at = (вдоль древка, наружу, вверх)"""
    from hero_defs import grasp
    g0,z,x,b=grasp(H,sd);y=np.array([0,1.,0]);return lay(H,b,name,g0+z*at[0]+x*at[1]+y*at[2],k,np.stack([x,z,y],1),*a,**o)
def pelted(H,m,L,cols,flow,W=.36,gap=.36,lift=.26,seed=1,**k):
    """мех прядями по мягкой основе m: каждая прядь из трёх клочьев, тон у соседних разный"""
    from fur import pelt,EVEN
    from fauna import lock3
    c=[rgb(x).astype(float) for x in cols];pick=lambda p,b,q,_:c[int(abs(np.sin(p@np.array([127.1,311.7,74.7]))*999))%len(c)]
    o=pelt(H,m,L,W,lift,gap,EVEN,seed=seed,k=(.80,1.,1.10),calm=0.,fleecy=False,n=9000,under=.78,piece=lock3,stray=.20,mix=.08,paint=pick,flow=flow,**k);q=M.join([m,o]);q.calm=.5;return q
from sculpt import M
def ruffle(H,c,rx,rz,r,cols,L=.078,seed=1,bone='Chest',name='',**k):
    """меховой воротник: гладкий валик под рисованный мех и настоящие клоки по краям (pelage.coat), как у Клыка, Севера и Золы; плашку находит skins.coats по имени"""
    import pelage;h_=lambda x,q:sum(int(max(0,min(255,((x>>s)&255)*q)))<<s for s in(16,8,0))
    m=M.join(pelage.coat(H,name,c,(rx,rz),r*1.25,[(h_(x,.66),h_(x,.86),h_(x,1.06)) for x in cols],bone,L=L*1.0,W=.0088,seed=seed,drop=.040,back=.024,slope=-.014));m.calm=.5;return m
# ================================================================ фонарь: висит вниз от начала чертежа
@thing('lamp',(-.075,-.235,-.075),(.075,.02,.075),2400,cell=.0105)
def lamp(m,glow=(0xFFC850,0xFF961E,0xC4480C),metal=(0xE2A83E,0x9A641C),dark=(0x4A424C,0x2A242E)):
    m.update(cap=brass(*metal),fr=iron(*dark),glass=bright(lambda p:mix(mix(rgb(glow[0]),rgb(glow[1]),sm(.02,.20,np.sqrt((p[1]*K+.142)**2+(p[0]*K*.0)**2)/K*.8)[:,None]),rgb(glow[2]),sm(.16,.30,abs(p[1]*K+.142)/K)[:,None]),.95))
    def s(i):
        y=i.y;ho=(np.hypot(np.hypot(i.x,y+.010)-.0145,i.z)-.0040)/K*.8;cp=turned(i,[-.100,-.092,-.088,-.070,-.052,-.044,-.034,-.026],[.0590,.0600,.0520,.0360,.0220,.0230,.0150,.0040]);bs=turned(i,[-.222,-.214,-.204,-.196,-.190],[.0380,.0540,.0590,.0560,.0480]);f=i.fold(6)
        ps=f.rod((.0490,-.194,0),(.0490,-.096,0),.0042);hp=low(i.torus(-.145,.0490,.0038),i.torus(-.100,.0560,.0040));kn=f.egg((.0575,-.0965,0),(.0068,.0068,.0068));gl=turned(i,[-.196,-.180,-.145,-.112,-.098],[.0360,.0425,.0450,.0420,.0350])
        return [(low(cp,bs,ho),'cap'),(low(ps,hp),'fr'),(kn,'cap'),(gl,'glass')]
    return s
# ================================================================ Мирон: суковатый посох
@thing('crook',(-.07,-.99,-.07),(.07,.80,.27),5200,relief=('bark',),cell=.0135)
def crook(m):
    m.update(bark=bark(0xA87650,0x573624),cut=Mat(cloudy(0xE8C48E,0xC09058,8),shine=.15),cop=brass(0xE8A050,0x9A5A24),wrap=hide(0x6A4028,0x3E2416),leaf=Mat(cloudy(0x9AD85E,0x4A8E3A,5),shine=.25))
    P=[(0,-.95,0),(.012,-.62,.004),(-.013,-.22,-.004),(.012,.18,.004),(-.007,.42,0),(0,.60,.012),(0,.705,.070),(0,.722,.150),(0,.665,.205),(0,.640,.196)];R=[.014,.0195,.0195,.0205,.0215,.0230,.0220,.0185,.0130,.0085]
    def s(i):
        sh=i.horn(P,R,30);kn=low(*[i.egg(c,(.018,.024,.017)) for c in((.014,-.40,.010),(-.018,.05,.010),(.014,.34,-.012),(-.012,.55,.016))]);sh=blend(sh,kn,.05);tw=i.horn([(.006,.50,.0),(.040,.545,-.006),(.052,.600,.004)],[.0125,.0100,.0085],6);sh=blend(sh,tw,.03);cu=i.egg((.0525,.6035,.0045),(.0072,.0042,.0072))
        cp=low(*[low(i.collar(y,.017,.0275),i.torus(y-.017,.0268,.0050),i.torus(y+.017,.0268,.0050)) for y in(-.145,.150)]);wr=np.maximum(i.helix(.0215,7.,.0068,-.095,.100),-9.);fe=turned(i,[-.985,-.975,-.90,-.895],[.004,.013,.0215,.0205])
        lv=low(i.leaf((.050,.600,.004),(.9,.55,.2),(-.4,.8,.5),.060,.019,.3),i.leaf((.046,.585,.0),(.8,-.2,.6),(.1,.8,.5),.050,.016,.3))
        return [(sh,'bark'),(cu,'cut'),(low(cp,fe),'cop'),(wr,'wrap'),(lv,'leaf')]
    return s
# ================================================================ поясная сумка с клапаном
@thing('satchel',(-.075,-.10,-.05),(.075,.075,.065),2000,cell=.011)
def satchel(m,a=0x9A6238,b=0x5E3A20,met=(0xE8B04A,0xA8701E)):
    m.update(bag=hide(a,b),flap=hide(b,0x3A2214),thr=THREAD,gold=brass(*met))
    def s(i):
        x,y,z=i.x,i.y,i.z;B=blend(i.egg((0,-.022,.0),(.058,.066,.038)),i.egg((0,-.045,.004),(.060,.042,.042)),.10);lipy=-.012-.030*np.sqrt(np.maximum(1-(x/.060)**2,0));fl=np.maximum(B-.0062/K,-(y-lipy)/K*.8);fl=np.maximum(fl,-(z+.036)/K)
        st=dashes(np.hypot((y-lipy-.0085)*.8,B*K-.0072),x,.0125,.0036,.0021)/K*.6;st=np.maximum(st,-(z-.0)/K);pi=dashes(np.hypot(z-.000,B*K-.002),np.arctan2(x,y+.02)*.06,.0125,.0036,.0021)/K*.6
        n=stud(i,(0,-.034,.0465),(0,-.05,1),.0115)
        return [(B,'bag'),(fl,'flap'),(low(st,pi),'thr'),(low(*n),'gold')]
    return s
# ================================================================ пряжка: обод, язычок, концы ремня
@thing('buckle',(-.085,-.045,-.03),(.085,.045,.03),1100,cell=.0085)
def buckle(m,met=(0xFFD26A,0xB47A20),le=(0x6A4026,0x3A2014),r=(.034,.027),round_=False):
    m.update(gold=brass(*met),le=hide(*le),dark=iron())
    def s(i):
        x,y,z=i.x,i.y,i.z+.9*i.x*i.x*4;w,h=r
        if round_: D=np.hypot(x/w,y/h)-1;D=D*h;rim=np.hypot(D,z-.004)-.0068
        else: qx,qy=abs(x)-w+.010,abs(y)-h+.010;D=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-.010;rim=np.hypot(D,z-.004)-.0066
        be=np.maximum(np.maximum(abs(y)-h*.72,abs(z+.006)-.0045),abs(x)-.070)-.001;tg=np.maximum(np.maximum(np.hypot(y*.8,z-.0095)-.0050,-(x+w*1.02)),x-w*1.04);kp=np.maximum(np.maximum(abs(x-w-.020)-.0065,abs(y)-h*.86),abs(z+.002)-.0085)-.0015;st=np.sqrt((abs(x)-w-.036)**2+y*y+(z-.001)**2)-.0050
        return [(low(rim,tg)/K*.8,'gold'),(kp/K*.8,'le'),(be/K*.8,'le'),(st/K*.8,'gold')]
    return s
# ================================================================ Рада: факел и рог
@thing('torch',(-.11,-.30,-.11),(.11,.72,.11),6000,cell=.0105)
def torch(m):
    from kiln import wisp
    m.update(wood=pole(0x9A6844,0x5E3A24),wrap=hide(0x7A4A2C,0x4A2A18),ir=iron(0x5E5A68,0x3A3642),cop=brass(0xE8A050,0x9A5A24),coal=bright(lambda p:mix(rgb(0xFF9A2E),rgb(0x5A1A10),sm(.45,.62,fbm(p[0]*16,p[1]*16,p[2]*16,2))[:,None]),.55),fl=fire_mat(.33,.66,0xFFCE50,0xFF8E1C,0xDA300A))
    def s(i):
        x,y,z=i.x,i.y,i.z
        w=turned(i,[-.275,-.262,-.10,.10,.27,.29],[.010,.0175,.0185,.0200,.0215,.020]);wr=i.helix(.0195,8.,.0062,-.085,.090);po=low(turned(i,[-.292,-.284,-.268,-.255,-.246],[.004,.017,.0245,.0215,.0170]),i.torus(-.098,.0205,.0055),i.torus(.104,.0215,.0055))
        cu=turned(i,[.235,.245,.275,.300,.306],[.022,.030,.0365,.0480,.0465]);cu=np.maximum(cu,-turned(i,[.262,.285,.31],[.020,.0395,.0425]));f=i.fold(6);pr=f.horn([(.040,.290,0),(.0585,.325,0),(.0610,.375,0),(.0520,.415,0)],[.0062,.0070,.0062,.0012],9);hp=low(i.torus(.345,.0590,.0048),i.torus(.303,.0480,.0052));rv=f.egg((.0385,.262,0),(.0062,.0062,.0062))
        co=low(*[i.egg((np.cos(k*2.4)*r_,.318+.012*(k%3),np.sin(k*2.4)*r_),(.019,.016,.018)) for k,r_ in enumerate((.004,.026,.030,.028,.030,.024,.031))]);
        def lick(q,rr,y0,h,w,s0):          # отдельный язык: пузатый у корня, изогнут буквой S, острый конец уходит наружу
            X=x-np.sin(q)*rr;Z=z-np.cos(q)*rr;ca,sa=np.cos(q+.9),np.sin(q+.9);return wisp(((X*ca-Z*sa)/K,(y-y0)/K,(X*sa+Z*ca)/K),[-.012/K,h*.20/K,h*.55/K,h/K],[0,s0*.07*h/K,-s0*.13*h/K,s0*.17*h/K],[w*.50/K,w/K,w*.50/K,.0],.86)
        fl=low(lick(.4,.006,.330,.350,.0560,1),*[lick(.5+j*1.257,.034,.332+.006*(j%2),h_,w_,(-1)**j) for j,(h_,w_) in enumerate(((.235,.0330),(.170,.0300),(.255,.0320),(.150,.0300),(.205,.0330)))])
        return [(w,'wood'),(wr,'wrap'),(low(cu,pr,hp),'ir'),(low(po,rv),'cop'),(co,'coal'),(fl,'fl')]
    return s
@thing('horn',(-.30,-.10,-.02),(-.07,.13,.24),2600,cell=.011)
def warhorn(m):
    m.update(iv=Mat(lambda p:mix(mix(rgb(0x6A4A30),rgb(0xF4E6C4),sm(-.42,-.62,p[0])[:,None]),rgb(0xE0C492),sm(.05,.40,p[1])[:,None]),shine=.55,edge=.5,rise=lambda p:.006*np.sin(p[0]*60+p[1]*40)),gold=brass(),dark=VOID,cord=hide(0xC23B2E,0x7E2218))
    P=[(-.092,.020,.176),(-.125,-.028,.190),(-.178,-.052,.170),(-.222,-.030,.118),(-.243,.030,.066)];R=[.0110,.0165,.0265,.0400,.0540]
    def s(i):
        h=i.horn(P,R,24);e=np.array(P[-1]);d=e-np.array(P[-2]);d/=np.linalg.norm(d);p,l=disk_(i,e+d*.004,d,.05,.02);cup=np.maximum(h,-(np.sqrt(p*p+((l-.012)/1.3)**2)-.043)/K*.7);cup=np.maximum(cup,(l-.002)/K);rm=low(np.hypot(p-.0520,l)-.0072,np.maximum(p-.0565,abs(l+.013)-.0090)-.001)/K*.8;rm=np.maximum(rm,-(p-.044)/K);bk=np.maximum(p-.043,abs(l+.018)-.004)/K*.8
        c1=np.array(P[2]);d1=np.array(P[3])-np.array(P[1]);d1/=np.linalg.norm(d1);p1,l1=disk_(i,c1,d1,.03,.01);b1=low(np.maximum(p1-.0315,abs(l1)-.0070)-.001,np.hypot(p1-.0315,abs(l1)-.0075)-.0030)/K*.8;m0=np.array(P[0]);dm=m0-np.array(P[1]);dm/=np.linalg.norm(dm);p0,l0=disk_(i,m0,dm,.02,.01);mp=low(np.maximum(p0-.0135,abs(l0)-.010)-.001,np.hypot(p0-.0125,l0-.012)-.0048)/K*.8
        cd=low(i.horn([tuple(c1+(0,.030,.004)),(-.170,.030,.176),(-.150,.090,.150),(-.120,.120,.140)],[.0055]*4,10),i.horn([tuple(e+(.0,.048,-.004)),(-.228,.100,.075),(-.190,.120,.090)],[.0055]*3,8))
        return [(cup,'iv'),(low(rm,b1,mp),'gold'),(bk,'dark'),(cd,'cord')]
    return s
# ================================================================ Марта: кирка и очки
@thing('pick',(-.41,-.56,-.06),(.41,.52,.06),5200,cell=.0135)
def pick(m):
    m.update(wood=pole(0xC08A54,0x7E5230),wrap=hide(0x6A4028,0x3E2416),st=Mat(lambda p:mix(cloudy(0x7C8698,0x4E5668,6)(p),rgb(0xF0F6FC),sm(.95,1.45,abs(p[0]))[:,None]),shine=.7,edge=1.,rise=hammered(1.2)),band=iron(),cop=brass(0xE8A050,0x9A5A24))
    P=[(0,.428,0),(.090,.436,0),(.200,.412,0),(.300,.356,0),(.385,.282,0)];R=[.0330,.0310,.0260,.0180,.0018]
    def s(i):
        q=At((i.p[0],i.p[1],i.p[2]));z=i.p[2];c=.80;h=horn((i.q[0],i.p[1],z*1.25),[At.P(v) for v in P],[v/K for v in R],18)*.8;h=np.maximum(h,(abs(i.y-.43+.35*np.maximum(abs(i.x)-.05,0))*.9+abs(i.z)*.9-.044)/K*.8) if False else h
        bx=box(i.p,At.P((0,.428,0)),(.046/K,.040/K,.035/K),.010/K);hd=blend(h,bx,.04);rg=low(*[box(i.q,At.P((.056,.430,0)),(.008/K,.038/K,.036/K),.006/K)]);w=turned(i,[-.545,-.530,-.35,.0,.36,.478,.486],[.013,.0225,.0205,.0185,.0215,.0235,.0215]);w=w+.0;wd=box(i.p,At.P((0,.482,0)),(.012/K,.010/K,.018/K),.003/K);wr=i.helix(.0195,9.,.0062,-.44,-.24)
        cp=low(i.collar(.365,.016,.0265),i.torus(.349,.0255,.0048),i.torus(-.228,.0205,.0052),i.torus(-.452,.0215,.0052))
        return [(hd,'st'),(w,'wood'),(low(rg,wd),'band'),(wr,'wrap'),(cp,'cop')]
    return s
@thing('goggles',(-.15,1.38,-.14),(.15,1.51,.17),2600,cell=.0105)
def goggles(m):
    m.update(cop=brass(0xF0A850,0x9A5620),ln=bright(lambda p:mix(rgb(0x2AA8D8),rgb(0xD8FBFF),sm(-.02,.10,(p[1]*K-1.45)*2+p[0]*K*.0+.02)[:,None]),.30),le=hide(0x4A3630,0x2A1E1C),st=iron())
    n=np.array([.22,-.10,1.]);n/=np.linalg.norm(n)
    def s(i):
        x=abs(i.x);q=At((i.q[0],i.p[1],i.p[2]));p,l=disk_(q,(.0420,1.445,.128),n,.04,.03);cu=low(np.maximum(p-.0330,abs(l+.010)-.018)-.002,np.hypot(p-.0345,l-.010)-.0072,np.hypot(p-.0335,l+.024)-.0055);cu=np.maximum(cu,-np.maximum(p-.0275,-(l-.001)))/K*.85;ln=(np.sqrt(p*p+((l-.001)/.45)**2)-.0290)/K*.5
        a=np.arctan2(p*0+(i.y-1.445),x-.042);t=np.pi/4;b=(a+t/2)%t-t/2;rv=(np.sqrt((p*np.cos(b)-.0345)**2+(p*np.sin(b))**2+(l-.0155)**2)-.0036)/K*.8
        br=q.rod((.0,1.446,.142),(.014,1.447,.140),.0062);r=np.hypot(i.x/.118,(i.z+.002)/.108)-1;sr=np.maximum(np.maximum(abs(r*.110)-.0045,abs(i.y-1.452-.10*(-i.z+.05)*.4)-.0125),-9)-.001;sr=np.maximum(sr,i.z-.095)/K*.8
        return [(cu,'cop'),(rv,'cop'),(ln,'ln'),(low(br),'st'),(sr,'le')]
    return s
# ================================================================ Тойво: лыжи, палка, ранец с одеялом
@thing('ski',(-.05,-.80,-.135),(.05,.89,.035),1700,cell=.0135)
def ski(m):
    red=rgb(0xD0402E);cr=rgb(0xFFF0D0);te=rgb(0x2E9AA0)
    def col(p):
        y=p[1]*K;c=grain(0xE09C50,0xA86428,1,7.)(p);c=mix(c,red,sm(.558,.562,y)[:,None]);c=mix(c,cr,(sm(.538,.541,y)*sm(.556,.553,y)+sm(.606,.609,y)*sm(.622,.619,y))[:,None]);c=mix(c,te,(sm(-.600,-.603,y)*sm(-.640,-.637,y))[:,None]);return c
    m.update(w=Mat(col,shine=.5,edge=.6,rise=woody(1,7.)),le=hide(0x5E3A26,0x38211A),gold=brass())
    def s(i):
        y=i.y;w=np.interp(y,[-.78,-.76,-.70,0,.60,.70,.78,.84,.865],[.018,.030,.0375,.0330,.0390,.0370,.0270,.0120,.002]);cz=-.105*np.clip((y-.60)/.26,0,1)**2;pr=np.maximum(abs(i.x)-w,abs(i.z-cz-.006*np.exp(-(i.x/.008)**2))-.0085);d=np.maximum(np.maximum(pr,-.785-y),y-.868)/K*.72
        bi=low(*[np.maximum(np.maximum(np.hypot(np.maximum(abs(i.x)-.030,0),i.z)-.0165,-(np.hypot(np.maximum(abs(i.x)-.030,0),i.z)-.0095)),abs(y-c)-.0140) for c in(-.03,.06)])/K*.8;bk=low(*[(np.hypot(np.maximum(abs(abs(i.x)-.012),abs(y-c))-.010,i.z-.0175)-.0032)/K*.8 for c in(-.03,.06)])
        return [(d,'w'),(bi,'le'),(bk,'gold')]
    return s
@thing('skipole',(-.10,-1.02,-.10),(.10,.50,.10),3200,cell=.0125)
def skipole(m):
    m.update(wood=pole(0xE6BE84,0xB08450),wrap=hide(0xC8402E,0x86261C),le=hide(0x6A4028,0x3E2416),st=iron(0x8A92A0,0x565E6E),bone=BONE,rim=pole(0xA06A3E,0x6A4224))
    def s(i):
        w=turned(i,[-.955,-.94,-.20,.30,.455],[.012,.0140,.0155,.0165,.0165]);tp=turned(i,[-1.005,-.990,-.945,-.935],[.0015,.0075,.0165,.0150]);wr=i.helix(.0165,11.,.0058,-.085,.115);kn=turned(i,[.440,.450,.465,.480,.492],[.0180,.0240,.0260,.0205,.0050]);cl=low(i.torus(-.098,.0175,.0050),i.torus(.128,.0180,.0050),i.torus(.430,.0185,.0050))
        rm=low(i.torus(-.850,.0790,.0080));f=i.fold(3);sp=low(f.rod((.012,-.835,0),(.078,-.850,0),.0052),f.egg((.079,-.850,0),(.0130,.0110,.0105)));lp=(np.sqrt((np.hypot(i.x-.034,(i.y-.375)/2.6)-.021)**2+(i.z*.8)**2)-.0045)/K*.35
        return [(w,'wood'),(low(rm),'rim'),(wr,'wrap'),(low(sp,lp,cl),'le'),(tp,'st'),(kn,'bone')]
    return s
@thing('pack',(-.21,-.22,-.14),(.21,.27,.08),3400,cell=.0155)
def pack(m):
    m.update(bag=hide(0x8E6444,0x5A3A26,.2),flap=hide(0x74482E,0x452A1C),rug=cloth(0xD8432E,0xA02A22,4.),r1=Mat(0xFFF0D0,shine=.1),r2=cloth(0x36A8AE,0x1E7078,4.),rend=cloth(0xE8CFA8,0xB08A60,5.),le=hide(0x4E3022,0x2E1A14),gold=brass(),thr=THREAD)
    def s(i):
        x,y,z=i.x,i.y,i.z;B=blend(i.egg((0,-.02,-.02),(.128,.150,.078)),i.egg((0,-.08,-.026),(.134,.095,.084)),.12);ly=.030-.045*np.sqrt(np.maximum(1-(x/.135)**2,0));fl=np.maximum(np.maximum(B-.0072/K,-(y-ly)/K*.8),(z-.03)/K);st=np.maximum(dashes(np.hypot((y-ly-.010)*.8,B*K-.008),x,.0165,.0050,.0025),z)/K*.6
        pk=np.maximum(i.egg((0,-.105,-.088),(.070,.052,.036)),-9.);sp=low(*[np.maximum(np.maximum(np.hypot(abs(x)-.062,0)-.0125,abs(B*K-.0085)-.0035),z)/K*.7])
        r=np.hypot(y-.196,z+.030);R_=r-.062+.0022*np.sin(np.arctan2(y-.196,z+.030)*3);rl=np.maximum(R_,abs(x)-.170)/K*.85;r1=np.maximum(np.maximum(R_-.0014,-(R_+.006)),low(abs(abs(x)-.058)-.0075,abs(abs(x)-.130)-.0075))/K*.85;r2=np.maximum(np.maximum(R_-.0014,-(R_+.006)),low(abs(abs(x)-.074)-.0065,abs(abs(x)-.114)-.0065,abs(x)-.026))/K*.85;re_=np.maximum(r-.054,abs(abs(x)-.1705)-.0040-.0035*np.sin(r*420+np.arctan2(y-.196,z+.030)))/K*.55;ss=np.maximum(np.maximum(abs(r-.066)-.0042,abs(abs(x)-.092)-.0125),-9.)/K*.8;bk=(np.hypot(np.maximum(abs(abs(x)-.062)-.0,abs(y+.040))-.0155,B*K-.0145)-.0042)/K*.6;bk=np.maximum(bk,z/K);b2=(np.hypot(np.maximum(abs(abs(x)-.092),abs(y-.186))-.0150,r-.071)-.0040)/K*.7;b2=np.maximum(b2,(z+.05)/K)
        return [(low(B,pk),'bag'),(fl,'flap'),(low(sp,ss),'le'),(st,'thr'),(rl,'rug'),(r1,'r1'),(r2,'r2'),(re_,'rend'),(low(bk,b2),'gold')]
    return s
# ================================================================ Зарина: ковры, бусы, кушак с кистями
@thing('rugs',(-.36,-.21,-.21),(.36,.16,.09),7600,cell=.0165)
def rugs(m):
    C=[(.072,.0,.072),(-.068,.0,.072),(.004,-.110,.066)];pal=[(0xC23A36,0xFFD070,0x8E2024),(0x2E6CA0,0xFFF0D0,0x1C4468),(0x3E9A5E,0xF07A34,0x246440)]
    def mk(k):
        cy,cz,R=C[k];a,b,c=[rgb(v) for v in pal[k]];two=lambda v,f:Mat(lambda p:v*(f+(1-f)*sm(.3,.7,fbm(p[0]*5,p[1]*5,p[2]*5)))[:,None],shine=.1,edge=.35)
        def e(p): r=np.hypot(p[1]*K-cy,p[2]*K-cz);t=np.arctan2(p[1]*K-cy,p[2]*K-cz);return mix(a,b,(sm(-.1,.35,np.sin(r*430+t)))[:,None])
        return two(a,.72),Mat(e,shine=.1,edge=.3),two(b,.82),two(c,.8)
    for k in range(3): m[f'r{k}'],m[f'e{k}'],m[f'p{k}'],m[f'q{k}']=mk(k)
    m.update(fr=Mat(0xF6E6C4,shine=.1),le=hide(0x7A4A2C,0x482A1A),gold=brass())
    def s(i):
        x,y,z=i.x,i.y,i.z;o=[];F_=[];B=[]
        for k,(cy,cz,R) in enumerate(C):
            r=np.hypot(y-cy,z-cz);t=np.arctan2(y-cy,z-cz);D=r-R+.0030*np.exp(-((t-.6)/.10)**2)-.0020*np.sin(x*40+k);L=.300-.012*k;o.append((np.maximum(D,abs(x)-L)/K*.85,f'r{k}'));sk=np.maximum(D-.0014,-(D+.007));sq=np.maximum(D-.0028,-(D+.007));bx=abs(x);g_=.0625;hh=2*np.pi*R/6;u=abs((bx/g_)%1-.5)*g_;v=abs((t*R/hh+k*.5)%1-.5)*hh;dd=(u/.026+v/.030-1)*.019;o.append((np.maximum(sk,low(np.maximum(dd,bx-.219),abs(bx-.236)-.0085,abs(bx-L+.012)-.0060))/K*.85,f'p{k}'));o.append((np.maximum(sq,low(np.maximum(dd+.0095,bx-.219),abs(bx-.256)-.0060))/K*.85,f'q{k}'));sp=.0045*np.sin(r*430+t);o.append((np.maximum(r-R*.93,abs(abs(x)-L-.001)-.0065-sp*.4)/K*.6,f'e{k}'))
            n=16;w=2*np.pi/n;b=(t+w/2)%w-w/2;F_.append(np.maximum(np.hypot(r*np.sin(b),r*np.cos(b)-R*.95)-.0052,np.maximum(L-.004-abs(x),abs(x)-L-.030))/K*.8);B.append(np.maximum(abs(r-R-.0035)-.0036,abs(abs(x)-.125)-.0145))
        U=B[0];
        for q in B[1:]: U=np.minimum(U,q)
        return o+[(low(*F_),'fr'),(U/K*.8,'le'),((np.hypot(np.maximum(abs(abs(x)-.125),abs(y-C[2][0]))-.0165,z-C[2][1]+C[2][2]+.007)-.0042)/K*.8,'gold')]
    return s
@thing('beads',(-.15,1.30,-.13),(.15,1.55,.19),3400,cell=.0115)
def beads(m):
    m.update(pk=cloth(0xDA4482,0x96224F,3.,.25),lt=cloth(0xF07AA8,0xB8406E,3.,.25),gold=brass(0xFFDC72,0xC8861E),tq=bright(0x2ED0C4,.18),cor=Mat(0xF0603E,shine=.75))
    a=np.linspace(-1.30,1.30,13);C=np.c_[.092*np.sin(a),1.428-.062*np.cos(a),.124+.018*np.cos(a)]
    def s(i):
        A=low(roll(i,(0,1.478,-.002),.098,.026,.12,.10,.95),roll(i,(0,1.452,.004),.108,.023,-.16,.14,.94));B=roll(i,(0,1.496,-.004),.088,.022,-.10,-.16,.96);b=[(np.sqrt((i.x-c[0])**2+(i.y-c[1])**2+(i.z-c[2])**2)-(.0125 if k%2 else .0100))/K for k,c in enumerate(C)]
        g,j=brooch(i,(0,1.344,.142),(0,.10,1),.0255);dr=low(*[i.egg((s_*.014,1.312-.004*(s_==0),.143),(.0052,.0085,.0050)) for s_ in(-1,0,1)])
        return [(A,'pk'),(B,'lt'),(low(*b[1::4],*b[3::4]),'gold'),(low(*b[0::4]),'tq'),(low(*b[2::4]),'cor'),(low(g,dr),'gold'),(j,'tq')]
    return s
from crowns import roll
@thing('sash',(-.21,.62,-.17),(.21,1.12,.28),4000,cell=.0140)
def sash(m):
    m.update(pk=cloth(0xE0508C,0x9C2456,3.,.25),dk=cloth(0xB43068,0x74183E,3.,.25),gold=brass(0xFFDC72,0xC8861E),tas=Mat(cloudy(0xFFD27A,0xD88A2A,12),shine=.2,edge=.5,rise=lambda p:.02*np.sin(np.arctan2(p[0]*K-.09,p[2]*K-.16)*30)))
    def s(i):
        zk=.82;A=low(roll(i,(0,1.022,0),.158,.021,.02,.05,zk),roll(i,(0,1.058,0),.152,.020,-.02,-.05,zk));B=low(roll(i,(0,1.040,0),.160,.020,-.04,.09,zk));kn=low(blend(i.egg((.085,1.040,.150),(.030,.028,.022)),i.egg((.100,1.030,.146),(.024,.030,.022)),.04),(np.hypot(np.hypot((i.x-.088)*.6,i.y-1.040)-.020,i.z-.160)-.0085)/K*.7);T=[];G=[];S=[]
        for x1,y1,z1,w in((.066,.770,.226,.022),(.128,.815,.212,.020)):
            P=[(.088,1.030,.156),((.088+x1)/2,.940,.186),(x1,.860,.206),(x1,y1+.025,z1)];q=At((i.p[0],i.p[1],i.p[2]));h=i.horn(P,[.012,.019,.023,w],12);T.append(h+.0016/K*np.sin((i.x-x1)*300)*3);G.append(i.egg((x1,y1,z1+.004),(.0150,.0135,.0150)));S.append(i.horn([(x1,y1-.004,z1+.004),(x1,y1-.045,z1+.010),(x1,y1-.085,z1+.012)],[.011,.0165,.0185],6))
        return [(A,'pk'),(B,'dk'),(kn,'dk'),(low(*T),'pk'),(low(*G),'gold'),(low(*S),'tas')]
    return s
# ================================================================ Кузьма: клещи с заготовкой, молот на поясе
@thing('tongs',(-.10,-.30,-.06),(.10,.62,.06),3600,cell=.0120)
def tongs(m):
    m.update(ir=Mat(lambda p:mix(cloudy(0x6A6676,0x3C3846,6)(p),rgb(0xD86A2A),sm(.30,.42,p[1]*K)[:,None]*.7),shine=.6,edge=.9,rise=hammered(1.)),cop=brass(),hot=bright(lambda p:mix(mix(rgb(0xC83A12),rgb(0xFF7A1A),sm(.36,.42,p[1]*K)[:,None]),rgb(0xFFB43A),sm(.44,.62,p[1]*K+.03*fbm(p[0]*9,p[1]*9,p[2]*9))[:,None]),.95),wrap=hide(0x6A4028,0x3E2416))
    def s(i):
        o=[]
        for g_ in(-1,1): o.append(i.horn([(g_*.050,-.275,0),(g_*.036,-.16,0),(g_*.020,-.02,0),(g_*.002,.155,0),(-g_*.030,.235,0),(-g_*.036,.305,0),(-g_*.020,.385,0)],[.0120,.0140,.0140,.0165,.0145,.0125,.0100],20))
        pv=low(*[np.maximum(np.hypot(i.x,i.y-.155)-.0250,abs(i.z)-.0185)/K*.8,i.egg((0,.155,.020),(.0125,.0125,.0075)),i.egg((0,.155,-.020),(.0125,.0125,.0075))]);w=low(*[i.horn([(g_*.050,-.272,0),(g_*.041,-.20,0),(g_*.034,-.135,0)],[.0165,.0185,.0170],6)-.0014/K*np.sin(i.y*420) for g_ in(-1,1)])
        b=box(i.p,At.P((0,.475,0)),(.026/K,.108/K,.021/K),.008/K)+.003/K*np.sin(i.y*70)*0;b=blend(b,box(i.p,At.P((0,.560,0)),(.034/K,.026/K,.025/K),.010/K),.03)
        return [(low(*o),'ir'),(pv,'cop'),(w,'wrap'),(b,'hot')]
    return s
@thing('hammer',(-.075,-.32,-.11),(.075,.05,.11),2400,cell=.0115)
def hammer(m):
    m.update(wood=pole(0xB07A48,0x74482A),st=Mat(cloudy(0x8A92A2,0x545C6C,6),shine=.7,edge=1.,rise=hammered(1.2)),le=hide(0x5E3A26,0x38211A),cop=brass())
    def s(i):
        w=turned(i,[-.045+.0,-.03,.02,.03],[.0150,.0160,.0170,.0150]);w=turned(i,[-.30,-.285,-.12,.03,.04],[.0135,.0190,.0165,.0165,.0145]);w=w
        y=-.262;hd=box(i.p,At.P((0,y,-.004)),(.034/K,.036/K,.050/K),.010/K);fc=low(box(i.p,At.P((0,y,.064)),(.038/K,.040/K,.018/K),.008/K),box(i.p,At.P((0,y,-.066)),(.030/K,.030/K,.022/K),.012/K));hd=blend(hd,fc,.03);bd=low(i.collar(-.222,.010,.0250),i.torus(-.212,.0225,.0050))
        lp=np.maximum(np.hypot(np.maximum(abs(i.x)-.012,0),i.z)-.0275,abs(i.y+.030)-.0170)/K*.8
        return [(w,'wood'),(hd,'st'),(low(bd),'cop'),(lp,'le')]
    return s
# ================================================================ Савва: заступ, ключи, шарф
@thing('spade',(-.13,-1.04,-.06),(.13,.67,.06),4600,cell=.0135)
def spade(m):
    m.update(wood=pole(0xA8784C,0x6A4428),st=Mat(lambda p:mix(cloudy(0x8A939E,0x59626E,6)(p),mix(rgb(0x6A5038),rgb(0xEEF4FA),sm(-.99,-1.02,p[1]*K)[:,None]),(np.maximum(sm(-.90,-.96,p[1]*K)*sm(.42,.60,fbm(p[0]*8,p[1]*8,p[2]*8,3)),sm(-.985,-1.0,p[1]*K)))[:,None]),shine=.65,edge=.9,rise=hammered(1.)),ir=iron(),wrap=hide(0x7A4E84,0x4C2E54),cop=brass(0xC8C4BA,0x86827C))
    def s(i):
        y=i.y;w=turned(i,[-.62,-.60,-.2,.2,.53],[.0150,.0185,.0180,.0190,.0175]);h=low(i.rod((-.070,.560,0),(.070,.560,0),.0160),i.horn([(0,.490,0),(.027,.518,0),(.060,.550,0)],[.0135,.0125,.0125],8,True));wr=i.helix(.0190,8.,.0060,-.085,.085)
        W=np.interp(y,[-1.02,-1.0,-.96,-.90,-.80,-.665,-.655],[.006,.042,.074,.092,.100,.101,.097]);cz=.030*(i.x/.10)**2;bl=np.maximum(np.maximum(abs(i.x)-W,abs(i.z-cz)-.0068-.004*np.exp(-(i.x/.012)**2)*sm(-.98,-.75,y)),np.maximum(-1.022-y,y+.652))/K*.72;tr=i.rod((-.092,-.655,.026),(-.02,-.655,.004),.0105);tr=low(tr,i.rod((.092,-.655,.026),(.02,-.655,.004),.0105));so=i.horn([(0,-.80,.006),(0,-.70,.004),(0,-.60,0),(0,-.50,0)],[.006,.021,.0245,.0225],10);rv=low(*[i.egg((0,c,.0235),(.0062,.0062,.0062)) for c in(-.53,-.585)])
        return [(low(w,h),'wood'),(blend(bl,low(tr,so),.02),'st'),(low(i.torus(-.500,.0230,.0052),i.torus(.485,.0185,.0050),rv,i.torus(-.092,.0200,.0050),i.torus(.092,.0200,.0050)),'cop'),(wr,'wrap')]
    return s
@thing('keys',(-.06,-.145,-.03),(.06,.045,.03),1500,cell=.0078)
def keys(m):
    m.update(gold=brass(0xE8C05A,0x9A6E22),ir=iron(0x8A8894,0x565462))
    def s(i):
        rg=(np.hypot(np.hypot(i.x,i.y)-.032,i.z)-.0042)/K*.8;o=[]
        for a,L,z in((-.34,.092,.007),(.04,.104,0.),(.40,.084,-.007)):
            c,k=np.cos(a),np.sin(a);x=i.x*c+i.y*k;y=-i.x*k+i.y*c;Z=i.z-z;b=(np.hypot(np.hypot(x,y+.041)-.0120,Z)-.0040);st=np.maximum(np.hypot(x,Z)-.0042,abs(y+.052+L*.32)-L*.32);t=low(*[np.maximum(np.maximum(abs(x-.0105)-.0095,abs(y+.052+L*.64-j*.015)-.0040),abs(Z)-.0030) for j in(0,1)]);o.append(low(b,st,t,np.hypot(np.hypot(x,Z)-.0040,y+.056)-.0036)/K*.8)
        return [(low(rg,o[1]),'gold'),(low(o[0],o[2]),'ir')]
    return s
@thing('scarf',(-.17,1.14,-.13),(.17,1.57,.20),4200,cell=.0140)
def scarf(m,a=0xA46CB4,b=0x68407A):
    f=cloth(a,b,4.,.15);f.rise=lambda p:.006*np.sin((p[0]+p[1]*1.0)*46)*np.sin((p[1]-p[2])*46);m.update(a=f,b=cloth(b,0x44284E,4.,.15),fr=Mat(0xE8D8F0,shine=.1))
    def s(i):
        A=roll(i,(0,1.500,-.002),.098,.034,.06,.10,.95);B=roll(i,(0,1.470,.004),.108,.031,-.10,-.12,.93);kn=i.egg((-.050,1.452,.116),(.034,.032,.026));T=[]
        for x1,y1,w in((-.072,1.215,.030),(-.018,1.265,.027)): T.append(np.maximum(i.horn([(-.050,1.450,.118),((-.05+x1)/2,1.380,.142),(x1,1.300,.156),(x1*1.05,y1,.160)],[.020,.026,.030,w],12)+.004/K*np.sin((i.x-x1)*230),-9.))
        fr=low(*[i.rod((x1*1.05+d,y1+.004,.162),(x1*1.05+d*1.2,y1-.036,.166),.0052,.0038) for x1,y1 in((-.072,1.215),(-.018,1.265)) for d in(-.021,-.007,.007,.021)])
        return [(A,'a'),(B,'b'),(low(kn,*T),'a'),(fr,'fr')]
    return s
# ================================================================ кто что носит
@thing('trail',(-.11,-.36,-.16),(.11,.10,.07),2200,cell=.0135)
def trail(m):
    """конец платка за спиной: лежит на коврах"""
    m.update(pk=cloth(0xDE4686,0x9C2456,3.,.25),hem=Mat(cloudy(0xFFC94E,0xD08A20,6),shine=.6,edge=.7),dot=Mat(0xFFD27A,shine=.2))
    def s(i):
        t=np.clip((.06-i.y)/.34,0,1);cz=-.02-.085*np.sin(t*1.9);w=.052+.042*t;x=i.x;f=.010*np.sin(x*95+t*2)*(.3+.7*t);b=np.maximum(np.maximum(abs(x)-w,abs(i.z-cz-f)-.0095),np.maximum(i.y-.06,-.285-.030*np.cos(x*34)-i.y))-.003;h=np.maximum(np.maximum(abs(x)-w-.002,abs(i.z-cz-f)-.0125),abs(i.y+.285+.030*np.cos(x*34)-.010)-.012)-.002
        u=((x/.040+.5*(np.round(i.y/.036)%2))%1-.5)*.040;v=i.y-np.round(i.y/.036)*.036;d=np.maximum(np.maximum(np.hypot(u,v)-.0080,abs(i.z-cz-f)-.0140),np.maximum(abs(x)-w+.012,np.maximum(i.y-.04,-.255-i.y)))
        return [(b/K*.7,'pk'),(d/K*.7,'dot'),(h/K*.7,'hem')]
    return s
def yaw(a):
    """лицом под углом a градусов: 0 вперёд, 90 на левый бок (+x)"""
    c,k=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[c,0,k],[0,1,0],[-k,0,c]])
def front(m,y,x=0.):
    """насколько тело выступает вперёд на высоте y"""
    k=(abs(m.v[:,1]-y)<.03)&(abs(m.v[:,0]-x)<.05);return m.v[k,2].max()
def girt(H,b,y,**k): put(lay,H,'Hips','buckle',(0,y,front(b,y)+.004),.92,None,**k)
def miron(H,b):
    put(wear,H,'bush');put(hold,H,'crook');put(hold,H,'lamp',at=(.655,0,.196),k=1.12);girt(H,b,1.005);put(ruffle,H,(0,1.470,-.004),.118,.104,.042,(0xB59C7C,0x8E7860,0xD8C6A8),seed=4,name='folk_miron')
    put(lay,H,'Hips','satchel',(.196,.945,.045),1.05,yaw(82))
def rada(H,b):
    put(wear,H,'scout');put(hold,H,'torch');put(lay,H,'Hips','horn',(0,1.005,0));girt(H,b,1.020);put(ruffle,H,(0,1.472,-.006),.120,.106,.044,(0xCAC4BE,0x9C979C,0xDED9D2),L=.070,seed=8,name='folk_rada')
def marta(H,b):
    put(wear,H,'miner');put(hold,H,'pick');put(lay,H,'Chest','goggles');girt(H,b,1.025)
def toivo(H,b):
    put(wear,H,'trapper');put(hold,H,'skipole');put(ruffle,H,(0,1.482,-.012),.140,.122,.050,(0xCFC5B2,0xA6977F,0xE2DACA),L=.074,seed=5,name='folk_toivo')
    put(lay,H,'Chest','pack',(0,1.135,-.180));put(lay,H,'Hips','buckle',(0,1.04,.172),1.12,None,(0xFFD26A,0xB47A20),(0xC8392E,0x86261C),(.036,.030))
    for s in(-1,1):
        d=np.array([s*.36,1,0]);d/=np.linalg.norm(d);n=np.array([0,0,1.]);put(lay,H,'Chest','ski',(0,1.20,-.300-.026*(s>0)),1.,np.stack([np.cross(d,n),d,n],1))
def zarina(H,b):
    put(wear,H,'caravan');put(wear,H,'coins');put(lay,H,'Tail2','trail',(0,1.665,-.172));put(lay,H,'Chest','beads');put(lay,H,'Hips','sash');put(lay,H,'Chest','rugs',(0,1.232,-.222));put(hold,H,'lamp',at=(-.045,0,0),k=1.45)
def kuzma(H,b):
    put(wear,H,'kerchief');put(hold,H,'tongs');girt(H,b,1.025);put(lay,H,'Hips','hammer',(-.232,1.045,.045),1.,yaw(12))
def savva(H,b):
    put(wear,H,'digger');put(hold,H,'spade');put(lay,H,'Chest','scarf');put(lay,H,'Hips','lamp',(.222,1.015,.085),1.02,None,(0x8CF29A,0x24C272,0x0C6446));put(lay,H,'Hips','keys',(.072,.975,front(b,.985,.07)+.012),1.1);girt(H,b,1.005);put(lay,H,'Hips','satchel',(-.200,.945,.045),1.0,yaw(-82))
def dress(n,H,b): globals()[n](H,b)
