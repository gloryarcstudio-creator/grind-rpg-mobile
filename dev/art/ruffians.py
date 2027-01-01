"""Снаряжение лихих людей, отлитое по формулам: платки, капюшон из листьев, лисья шапка, шляпа атамана, шлемы, наплечники, топоры, луки, щит, дубина.
Оси те же, что в settlers.py: шапки в осях головы, вещи в метрах от своей точки, оружие в кулаке (y вдоль древка, x туда, куда бьют, z вбок).
Новая вещь: функция под @hat или @thing, потом put(...) в наряде (функции в конце файла), сам наряд собирает bandits.py."""
import numpy as np,forge,crowns,weapons,capes
from kiln import *
from settlers import *
from settlers import _run
import settlers as ST
from outlaws import collar,shank,ring,scruff
from crowns import hornmat
from weapons import stock,along
from sculpt import M,wrow
from armory import VOID
un=lambda v:np.asarray(v,float)/max(np.linalg.norm(v),1e-9)
def swap(f,new,drop=()):
    """тот же чертёж в других красках и без лишних частей"""
    def g(m,*a): s=f(m,*a);m.update(new);return lambda i:[q for q in s(i) if q[1] not in drop]
    return g
def black(a=0x4A5160,b=0x2C313C,s=.55,k=1.3): return Mat(cloudy(a,b,6),shine=s,edge=.9,rise=hammered(k))
def rz(a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rx(a): c,s=np.cos(np.radians(a)),np.sin(np.radians(a));return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
# ================================================================ платки
@hat('bandana',(-.18,1.56,-.33),(.18,1.95,.19),6400,cell=.0112)
def bandana(m):
    """платок разбойника: ткань собрана складками к узлу, на затылке мешочек, по лбу жгут из двух нахлёстов"""
    m.update(red=cloth(0xD83E2C,0x86180F,4.),dot=Mat(0xFFEBCB,shine=.1),hem=cloth(0xA8281E,0x5E120E,5.),plain=cloth(0xC2352A,0x76160F,5.));k0=np.array([0,1.752,-.166])
    C=np.array([0,1.772,-.006]);R_=np.array([.1465,.142,.1560]);DOT=[]
    for el,n,ph in((19,13,.0),(38,11,.28),(57,7,.1),(76,3,.4)):
        for q in range(n): a=2*np.pi*(q/n)+ph;e=np.radians(el);v=np.array([np.cos(e)*np.sin(a),np.sin(e),np.cos(e)*np.cos(a)]);DOT.append(C+v*R_)
    def s(i):
        x,y,z=i.x,i.y,i.z;D=blend(i.egg(tuple(C),tuple(R_)),i.egg((0,1.806,-.098),(.104,.090,.088)),.05)
        d=np.hypot(np.hypot(x,(y-k0[1])),z-k0[2]);u=np.arctan2(y-k0[1],x);far=np.arctan2(np.hypot(x,(y-k0[1])),-(z-k0[2])+.30)
        w=(.0095*(1-np.abs(np.sin(u*4.5+.5*np.sin(d*22)))**.8)-.0035)*sm(.31,.05,d)+.0030*np.sin(u*13+d*18)*sm(.24,.08,d);aa=np.arctan2(x,z);w=w+(.0075*(1-np.abs(np.sin(aa*3.5+1.1+(y-1.75)*9))**.7)-.0025)*sm(1.90,1.78,y)*sm(-.12,.02,z);D=D-w/K
        pl=y-1.753-.10*z;dome=np.maximum(D,-pl/K);q=np.min([np.sqrt((x-c[0])**2+(y-c[1])**2+(z-c[2])**2)-.0092 for c in DOT],0);dt=np.maximum(D-.0020/K,np.maximum(q/K*.9,-(pl-.024)/K))
        a=np.arctan2(x,z);b1=pl-.004-.007*np.sin(a*1.+.6);b2=pl-.008+.008*np.sin(a*1.+.2);rib=lambda b,f:.0022*np.cos(b/.0052*np.pi+f)
        h1=np.maximum(D-(.0085+rib(b1,0))/K,(abs(b1)-.0165)/K);h2=np.maximum(D-(.0125+rib(b2,1.))/K,(abs(b2)-.0105)/K)
        kn=low(blend(i.egg((.019,1.755,-.176),(.026,.024,.020),True),i.egg((0,1.752,-.181),(.013,.026,.019)),.02));T=[]
        for sg,L in((1,.185),(-1,.145)):
            P=[(sg*.006,1.752,-.180),(sg*.030,1.716,-.212),(sg*.050,1.688-L*.42,-.236),(sg*(.040+.02*sg),1.690-L*.86,-.250)];t=i.horn(P,[.012,.021,.031,.018],12);T.append(np.maximum(t,(abs((x-sg*.036)*.22+(z+.222)*.94+ (y-1.70)*-.13)-.0085-.003*np.sin(y*90))/K))
        return [(dome,'red'),(dt,'dot'),(low(h1,h2),'hem'),(low(kn,low(*T)),'plain')]
    return s
def mask(name,a,b,c,d):
    f,lo,hi,tris,kw=crowns.ITEMS['veil'];HATS[name]=(swap(f,dict(ind=cloth(a,b,4.),hem=cloth(c,d,4.))),lo,hi,tris,kw)
mask('mask_red',0xC23A2C,0x7E1E1A,0x8E2420,0x5A1412);mask('mask_tan',0xCDB588,0x8E7850,0x8A7448,0x5E4C2C);mask('mask_wine',0xA83A34,0x661C1C,0xE8D8B8,0xB8A070)
# ================================================================ лучник: капюшон, на нём листья и гнездо
def cowl(name,a,b,l,h): f,lo,hi,tris,kw=crowns.ITEMS['foxhood'];HATS[name]=(swap(f,dict(fox=cloth(a,b,3.,.12),lin=cloth(*l,4.),hem=cloth(*h,5.,.2)),('ear','pale','tip','st','back','lace')),lo,(.24,1.95,.21),4200,kw)
cowl('cowl',0x8E3A24,0x5A2016,(0x4A2018,0x2A100C),(0xC98A3A,0x8A5418))
AUTUMN=((0x6E1812,0xC83A22,0xF06A34),(0x7E2A10,0xE06A22,0xFFA244),(0x8A4A0C,0xF0A028,0xFFD468),(0x5A1414,0xA82A24,0xE05038),(0x3E5A1E,0x86A03C,0xC8D468),(0x7A3A10,0xD88028,0xFFC058))
def leafage(H,L,seed=1,bone='Head'):
    """листья одной сеткой: (основание, нормаль, куда растёт, длина, краски). Пять лопастей, жилка-сгиб, кончик загнут вверх"""
    g=np.random.default_rng(seed);n=9;U=np.linspace(0,1,n);W=np.array([.05,.20,.42,.30,.50,.34,.36,.17,.0]);V_=[];N_=[];C_=[];F_=[];k=0
    for p,nn,d,l,c in L:
        nn=un(nn);d=un(np.asarray(d,float)-nn*(np.asarray(d,float)@nn));e=np.cross(nn,d);c=[rgb(q).astype(float) for q in c];b=g.uniform(.10,.34);tw=g.uniform(-.35,.35);cu=g.uniform(-.10,.10)
        P=np.zeros((n,3,3));Q=np.zeros((n,3,3));K_=np.zeros((n,3,3))
        for i,u in enumerate(U):
            for j,s in enumerate((-1,0,1)):
                w=W[i]*l*.86;x=s*w+cu*l*u*u;h=l*(.03+b*u*u*.55+abs(s)*W[i]*.20+tw*s*W[i]*.35*u);P[i,j]=p+d*u*l+e*x+nn*h;Q[i,j]=un(nn-d*(b*1.1*u)-e*s*.52);t=np.clip(u*.95+abs(s)*.28,0,1);K_[i,j]=(c[0]*(1-min(1,t*2))+c[1]*min(1,t*2)) if t<.5 else c[1]*(2-2*t)+c[2]*(2*t-1)
                if s==0: K_[i,j]=K_[i,j]*.72+c[2]*.28
        o=np.arange(n*3).reshape(n,3)+k;k+=n*3;V_.append(P.reshape(-1,3))
        for i in range(n-1):
            for j in(0,1):
                sd=(-1 if j==0 else 1)
                for t in((o[i,j],o[i+1,j],o[i+1,j+1]),(o[i,j],o[i+1,j+1],o[i,j+1])):
                    if i==n-2 and len({tuple(np.round(np.vstack(V_)[q],6)) for q in t})<3: continue
                    F_.append(t);qq=[((q-o[0,0])//3,(q-o[0,0])%3) for q in t];N_.append([un(nn-d*(b*1.1*U[a])-e*sd*(.30 if z==1 else .55)) for a,z in qq]);C_.append([K_[a,z] for a,z in qq])
    v=np.vstack(V_);f=np.array(F_);nn=np.array(N_);c=np.array(C_);a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(a*nn.mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];nn[bad]=nn[bad][:,::-1];c[bad]=c[bad][:,::-1]
    m=M(v,f,c.mean(1),wrow(H,len(v),bone),np.zeros((len(f),3)),60,nn,np.clip(c,0,1));m.cast=True;m.calm=.3;return m
def leafy(H,seed=4):
    """черепица из осенних листьев по капюшону; лицо открыто"""
    g=np.random.default_rng(seed);L=[];c=np.array([0,1.738,-.014]);R=np.array([.205,.201,.208])
    for el,m in((-22,11),(-2,13),(16,13),(34,12),(52,10),(70,7)):
        for k in range(m):
            y=np.radians((k+.5*(int(el/18)%2)+g.uniform(-.2,.2))*360/m);e=np.radians(el+g.uniform(-5,5));q=np.array([np.sin(y)*np.cos(e),np.sin(e),np.cos(y)*np.cos(e)]);p=c+q*R;ya=abs((np.degrees(y)+180)%360-180)
            if ya<(52 if el<30 else 34 if el<50 else 0) : continue
            if el<-10: p=p+np.array([q[0]*.022,-.01,q[2]*.006-.004])
            n=un(q/R);d=np.array([q[0]*.5,-1.,q[2]*.5])+g.normal(size=3)*.34
            if el>45: d=np.array([q[0],-.35,q[2]])+g.normal(size=3)*.25
            L.append((p-n*.006,n,d,g.uniform(.074,.104),AUTUMN[int(g.integers(len(AUTUMN)))]))
    for s,x in((1,.55),(-1,.35)): L.append((np.array([s*.112,1.908,.080]),(s*.4,.7,.6),(s*x,.25,1.),.085,AUTUMN[2 if s>0 else 1]))
    return leafage(H,L,seed)
@hat('nest',(-.15,1.865,-.17),(.15,2.03,.13),3000,cell=.0092)
def nest(m):
    m.update(dk=Mat(cloudy(0x6A4A30,0x3A2618,6),shine=.15,edge=.5),lt=Mat(cloudy(0xB08A58,0x7A5832,6),shine=.2,edge=.6),st=Mat(cloudy(0xE0C080,0xB08C50,6),shine=.2),egg=Mat(lambda p:mix(rgb(0x9FE0EC),rgb(0x4E7E94),sm(.60,.66,fbm(p[0]*34,p[1]*34,p[2]*34,2))[:,None]*.8),shine=.9,edge=.5))
    g=np.random.default_rng(11);T=[[],[],[]]
    for k in range(27):
        a=g.uniform(0,6.28);w=g.uniform(.7,1.5)*(1 if k%2 else -1);r0,r1=g.uniform(.060,.082,2);y0,y1=1.905+g.uniform(-.014,.034,2);o_=1.25 if k%5==0 else 1.;P=[(np.cos(a+w*t)*(r0+(r1-r0)*t)*(o_ if t>.9 else 1),y0+(y1-y0)*t+(.012 if k%5==0 and t>.9 else 0),np.sin(a+w*t)*(r0+(r1-r0)*t)*(o_ if t>.9 else 1)-.022) for t in(0,.33,.66,1)];T[k%3].append((P,g.uniform(.0045,.0066)))
    def s(i):
        b=(np.hypot((np.hypot(i.x,i.z+.022)-.062),(i.y-1.908)/1.1)-.019)/K*.8;bt=i.egg((0,1.897,-.022),(.060,.016,.060))
        return [(low(b,bt,*[i.horn(P,[r,r,r,r*.6],7) for P,r in T[0]]),'dk'),(low(*[i.horn(P,[r,r,r,r*.6],7) for P,r in T[1]]),'lt'),(low(*[i.horn(P,[r,r,r,r*.6],7) for P,r in T[2]]),'st'),(low(i.egg((.024,1.935,-.006),(.022,.029,.022)),i.egg((-.022,1.934,-.016),(.021,.028,.021)),i.egg((.003,1.937,-.048),(.021,.028,.021))),'egg')]
    return s
# ================================================================ охотник: лисья шапка мордой вперёд
@hat('foxface',(-.21,1.70,-.17),(.21,2.13,.31),4400,cell=.0118,relief=('fox','pale'))
def foxface(m):
    m.update(fox=fur(0xF08A34,0xB4501A,20,.05),pale=fur(0xFFF6E4,0xDCC4A0,20,.05),ear=fur(0xEC7E2C,0xA84818,16,.05),dk=Mat(0x2E2024,shine=.7,edge=.6),inn=Mat(cloudy(0xF4DCC0,0xC8A080,6),shine=.1),tip=Mat(0x33221E,shine=.2))
    def s(i):
        x,y,z=i.x,i.y,i.z;sk=blend(i.egg((0,1.905,.060),(.096,.064,.098)),i.egg((.052,1.880,.070),(.052,.044,.062),True),.10);mz=blend(i.rod((0,1.898,.115),(0,1.872,.232),.050,.024),i.egg((0,1.905,.140),(.036,.030,.060)),.10);hd=blend(sk,mz,.12);br=i.rod((.022,1.936,.128),(.070,1.948,.086),.014,.018,True);hd=blend(hd,br,.05);hd=cut(hd,i.egg((.046,1.921,.140),(.026,.0115,.030),True))
        ck=blend(i.egg((.074,1.872,.070),(.040,.036,.058),True),i.egg((.086,1.850,.030),(.030,.040,.050),True),.08);mw=blend(i.rod((0,1.872,.120),(0,1.853,.226),.040,.020),i.egg((.016,1.858,.214),(.019,.015,.022),True),.05);pl=low(ck,mw)
        no=blend(i.egg((0,1.880,.250),(.0185,.0150,.0150)),i.egg((.008,1.878,.256),(.009,.009,.009),True),.03);ey=i.horn([(.026,1.916,.158),(.044,1.9195,.146),(.066,1.926,.122),(.078,1.938,.104)],[.0032,.0062,.0062,.0020],8,True)
        e0=np.array([.074,1.935,.030]);ax=un([.34,1.,-.06]);fr=np.array([.22,0,1.]);fr=un(fr-ax*(fr@ax));sd=np.cross(ax,fr);d=[abs(x)-e0[0],y-e0[1],z-e0[2]];U_,V_,W_=[sum(d[j]*q[j] for j in range(3)) for q in(sd,ax,fr)];l=.165;v=np.clip(V_/l,0,1);w=.056*(1-v)**.72*(1+.35*v)+.002
        out=np.maximum(np.maximum(np.sqrt(U_**2+(W_/.62)**2)-w,V_-l),-V_-.05);inn=np.sqrt(U_**2+((W_-.020*(1-v)-.004)/.62)**2)-w*.80;sh=np.maximum(out,-inn)/K*.6;pf=np.maximum(np.maximum(out+.004,inn-.006),V_-l*.92)/K*.6;tp=np.maximum(np.maximum(out-.0016,-(V_-l*.66)+.005*np.sin(U_*240)),-inn)/K*.6
        return [(hd,'fox'),(pl,'pale'),(low(no,ey),'dk'),(sh,'ear'),(pf,'inn'),(tp,'tip')]
    return s
@hat('foxdome',(-.20,1.68,-.22),(.20,1.97,.20),3000,cell=.0125,relief=('fox',))
def foxdome(m):
    """тулья лисьей шапки: гладкий купол с мягкими прядями, край закрывает опушка"""
    m.update(fox=fur(0xEE8430,0xB04E1A,20,.05))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);D=i.egg((0,1.782,-.014),(.162,.146,.176))-(.0030*np.sin(a*11+y*30)+.0022*np.sin(a*17-y*52))/K;low_=1.768-.046*np.cos(a)*-1;return [(np.maximum(D,(low_-y)/K*.8),'fox')]
    return s
def foxbrim(H):
    """опушка шапки: спереди надо лбом, сзади на шее"""
    import tailor as TL;from outlaws import shades
    m=M.join(TL.pelt(H,(0,1.794,-.012),(.150,.166),.027,list(shades((0xE8782A,0xB4501A,0xFFA850))),'Head',L=.076,rows=6,num=21,W=.0106,seed=6,drop=-.016,back=-.062,slope=0.));m.calm=.5;return m
def foxtail(H):
    """хвост шапки свисает по спине на своих пружинах"""
    m={};g=capes.brush(m,[(.140,1.835),(.215,1.835),(.285,1.755),(.305,1.620),(.285,1.480),(.300,1.390),(.350,1.310)],[.028,.044,.062,.074,.070,.046,.004]);o=forge.cast(H,'Head',lambda p:g(At(p)),m,(np.array([[0,0,1.],[0,1,0],[-1,0,0]])*K,np.array([.0,0,0])),At.P((.10,1.27,-.11)),At.P((.41,1.92,.11)),2600,.019,.03,up=(0,1,0))
    y=o.v[:,1];q=np.clip((1.80-y)/.16,0,1);w=np.clip((1.62-y)/.16,0,1);o.w[:]=0;o.w[:,H.i('Head')]=1-q;o.w[:,H.i('Tail2')]=q*(1-w);o.w[:,H.i('Tail3')]=q*w;return o
# ================================================================ атаман: шляпа с заломленным полем, перья, повязка на глаз
@hat('slouch',(-.36,1.69,-.36),(.36,2.12,.36),5200,cell=.0148)
def slouch(m):
    m.update(felt=felt(0x6E4234,0x3E241E,.18),under=felt(0x8E2620,0x5A1614),hem=brass(0xE8B04A,0x9A6A20),band=cloth(0xC83428,0x7A1A16,5.,.25),gold=brass(0xFFD070,0xB07A22),ruby=gem(0xFF4030),red=feather_mat(0xF25A34,0x9A1E1C),dk=feather_mat(0x7A1A24,0x3E0E18),yel=feather_mat(0xFFD468,0xD88A28),quill=Mat(0xFFF6E0,shine=.3))
    def s(i):
        a=np.arctan2(i.x,i.z);r=np.hypot(i.x,(i.z+.004)/1.04);t=np.clip((r-.138)/.15,0,1.2);F_=np.clip(np.cos(a-.42),0,1)**2.2;H_=1.778+t**1.35*(.150*F_-.022*np.clip(-np.cos(a),0,1)**2+.040*np.clip(-np.sin(a),0,1)**3)+.006*np.sin(a*3+.5)*t;R_=.292-.085*F_+.008*np.sin(a*2+.8)
        sl=.62;br=np.maximum((abs(i.y-H_)-.0068)*sl,(r-R_)*.9)/K;un_=np.maximum((abs(i.y-H_+.0070)-.0046)*sl,(r-R_+.008)*.9)/K;ed=(np.hypot(r-R_,i.y-H_)-.0092)/K*sl
        D=pinch(i,1.970,.124,.034);cr=np.maximum(blend(D-(.0020*np.sin(i.y*46+a*2))/K,br,.05),-(i.y-H_+.004)/K);bd=np.maximum(np.maximum(i.egg((0,1.790,-.004),(.1520,.170,.1600)),abs(i.y-1.823)/K-.0185/K),-9);bd=low(bd);tr=low(i.band(1.8425,.0035,.1420,.0070,1.05,-.004),i.band(1.8035,.0035,.1470,.0070,1.05,-.004))
        c=(-.108,1.826,.104);g,k=brooch(i,c,(-.70,.10,.72),.030)
        q0=(-.128,1.822,.076);fa=i.feather(q0,(-.42,.70,-.80),(-.62,.55,.30),.330,.052,-.62);fb=i.feather((-.132,1.816,.060),(-.78,.42,-.74),(-.30,.86,.20),.300,.046,-.55);fc=i.feather((-.122,1.824,.088),(-.20,.92,-.52),(-.80,.40,.40),.235,.034,-.45)
        return [(cr,'felt'),(un_,'under'),(ed,'hem'),(bd,'band'),(tr,'hem'),(g,'gold'),(k,'ruby'),(fa,'red'),(fb,'dk'),(fc,'yel')]
    return s
@hat('patch',(-.16,1.58,-.17),(.16,1.80,.18),1900,cell=.0095)
def patch(m):
    m.update(lea=hide(0x3A2C2C,0x1C1416),cord=hide(0x2A2020,0x161012),thr=Mat(0x9A7A50,shine=.2),gold=brass(0xFFD766,0xB8801E))
    def s(i):
        x,y,z=i.x-.0425,i.y-1.7000,i.z;zz=.119-.62*x*x-.012*np.maximum(x,0)*8*.3;q=np.hypot(x/.036,(y)/np.where(y>0,.029,.033));p=np.maximum((q-1)*.030,abs(z-zz)-.0085)-.003;st=dashes(np.hypot((q-.84)*.030,z-zz-.0112),np.arctan2(x,y)*.030,.0115,.0034,.0018);cd=i.band(1.742,.0055,.1290,.0062,1.09,-.004,.20)*.9;cd=np.maximum(cd,-np.maximum(abs(x)-.026,-z)/K)
        er=(np.hypot(np.hypot(i.x+.124,i.y-1.650)-.0165,i.z-.010)-.0042)/K*.85;return [(p/K*.7,'lea'),(st/K*.6,'thr'),(cd,'cord'),(er,'gold')]
    return s
@capes.sign('bones',(-.13,-.15,-.012),(.13,.14,.018),1300,cell=.016)
def _(m):
    m.update(a=capes.silk(0xF4E8CC,0xD2BC92))
    def s(i):
        x,y=abs(i.x),i.y;cr=np.sqrt((x/1.02)**2+(y-.030)**2)-.074;jw=np.maximum(x-.040,abs(y+.052)-.036)-.004;d=blend(cr,jw,.020);ey=np.hypot(x-.031,(y-.014)*1.08)-.0225;no=np.maximum(x*1.5+(y+.022),-(y+.042))-.004;te=np.minimum(x-.0032,abs(x-.0215)-.0032);te=np.maximum(te,y+.050);d=np.maximum(np.maximum(d,-ey),np.maximum(-no,-te));return [(capes.pad(i,d,.0085),'a')]
    return s
# ================================================================ наплечники внахлёст
KINDS=dict(leather=lambda:dict(a=hide(0xA06A3E,0x5E3820),b=hide(0x7A4A2C,0x42281A),rim=hide(0x4A3020,0x2A1A12),nail=brass(0xF0C060,0xA8742A)),
           iron=lambda:dict(a=black(0x7C8698,0x4A5264),b=black(0x5E687A,0x363D4A),rim=brass(0xD8A244,0x8E5E1E),nail=brass(0xFFDC88,0xB07E2C)),
           dark=lambda:dict(a=black(0x5C6272,0x31353F),b=black(0x474C5A,0x262A33),rim=brass(0xE0AE50,0x946420),nail=brass(0xFFDC88,0xB07E2C)))
@thing('pad',(-.17,-.165,-.16),(.17,.24,.16),2600,cell=.0118)
def pad(m,kind='leather',n=3,spk=0,L=.13):
    m.update(KINDS[kind](),horn=hornmat(0x5A4636,0xD8C49A,0xFFF4DC,lambda p:p[1]*1.,.18,.56))
    E_=[((-.012+.004*k,-.010-.032*k,0),(.122-.0105*k,.084,.124-.0095*k),-.016-.040*k) for k in range(n)]
    def s(i):
        x,y,z=i.x,i.y,i.z;A=[];B=[];R_=[];N_=[]
        for k,(c,r,yk) in enumerate(E_):
            e=i.egg(c,r);t=np.arctan2(z/r[2],(x-c[0])/r[0]);yy=y-yk-.010*np.sin(t*1.)**2*(1+.3*k)+.004*np.cos(t*3);sh=np.maximum(np.maximum(e,-(e+.0105/K)),-yy/K*.9)
            if k: sh=np.maximum(sh,(yy-.062)/K)
            (B if k%2 else A).append(sh);R_.append((np.hypot(e*K+.003,yy)-.0062)/K*.8)
            for q in np.radians((-64,-22,22,64)): dy=(yk+.017+.010*np.sin(q)**2-c[1])/r[1];w=np.sqrt(max(0,1-dy*dy));N_.append(i.egg((c[0]+r[0]*w*np.cos(q)*1.03,c[1]+dy*r[1]*1.03,r[2]*w*np.sin(q)*1.03),(.0085,.0085,.0085)))
        o=[(low(*A),'a'),(low(*R_),'rim'),(low(*N_),'nail')]
        if B: o.append((low(*B),'b'))
        if spk:
            S=[];Q=[]
            for k in range(spk): f=(k-(spk-1)/2);a=np.array([-.004+.012*abs(f),.066-.012*abs(f)*2,f*.062]);S.append(i.horn([tuple(a-[0,.02,0]),tuple(a+np.array([.020,L*.45,f*.020])),tuple(a+np.array([.030,L*.80,f*.036])),tuple(a+np.array([.022,L*1.1,f*.040]))],[.0225,.0185,.0110,.0012],8));Q.append(i.rod(tuple(a-[0,.012,0]),tuple(a+[.003,.012,0]),.0285,.0250))
            o+=[(low(*S),'horn'),(low(*Q),'rim')]
        return o
    return s
def shoulder(H,s,kind='leather',n=3,spk=0,L=.13,k=1.,at=(.206,1.470,.004),tilt=-15,**o):
    """наплечник: верхняя пластина живёт с плечом, нижние с рукой"""
    sd='.L' if s>0 else '.R';m=lay(H,'Shoulder'+sd,'pad',(s*at[0],at[1],at[2]),k,rz(-s*tilt)@np.diag([s*1.,1,1]),kind,n,spk,L,**o);t=np.clip((abs(m.v[:,0])-.235)/.06,0,1)*np.clip((at[1]+.03-m.v[:,1])/.05,0,1);m.w[:]=0;m.w[:,H.i('Shoulder'+sd)]=1-t;m.w[:,H.i('UpperArm'+sd)]=t;return m
# ================================================================ топоры
def bit(i,y0,W,up,dn,th=.017,two=False,wave=0.,x0=.016,bv=.034):
    """лезвие: (щека, заточка, расстояние до кромки, x, y). up и dn — насколько кромка выше и ниже обуха"""
    x=abs(i.x) if two else i.x;y=i.y-y0;z=abs(i.z);t=np.clip((x-x0)/(W-x0),0,1.15);yt=.030+up*t**1.9;yb=-.030-dn*t**1.55;m=(up-dn)/2;hf=(up+dn+.060)/2;q=(y-m)/hf;e=W-.200*W*q*q-x+wave*np.cos(q*9.4)
    pr=np.maximum(np.maximum(y-yt,yb-y)*.85,-(x-x0+.02));h=th*(1-.42*t);ch=np.maximum(np.maximum(pr,z-h),bv-e)*.85;bi=np.maximum(np.maximum(pr-.0008,z-np.minimum(h*.92,np.maximum(e,0)*.30+.0008)),np.maximum(-e,e-bv-.004))*.80;return ch/K,bi/K,e,x,y,t
def rail(i,ch,e,at,w=.0035,h=.0035): return np.maximum(ch-h/K,(abs(e-at)-w)/K)
@thing('hatchet',(-.15,-.31,-.05),(.22,.60,.05),3200,cell=.0112)
def hatchet(m):
    m.update(iron=black(0x7A8496,0x465062,.6,2.),bit=Mat(0xC6D2E0,metal=True,rise=hammered(.7),rough=.2),pole=pole(0xA06C42,0x5A3820),wrap=wrap(0xB03A2C,0x5E1814,9.),dk=black(0x4A4E5C,0x282B34),nail=brass())
    def s(i):
        ch,bi,e,x,y,t=bit(i,.455,.190,.034,.125);sh=i.horn([(0,-.27,0),(.006,-.10,0),(-.004,.10,0),(0,.40,0),(0,.53,0)],[.0205,.0195,.0190,.0200,.0175],10);so=np.maximum(i.egg((.004,.455,0),(.040,.062,.031)),abs(i.y-.455)/K-.040/K);sp=i.horn([(-.018,.455,0),(-.070,.462,0),(-.118,.440,0),(-.140,.405,0)],[.026,.021,.013,.0012],9)
        co=low(i.torus(.408,.0265,.0062),i.torus(.503,.0255,.0062));wr=np.maximum(i.helix(.0190,8.,.0072,-.175,.085),-9.);pm=low(turned(i,[-.300,-.292,-.262,-.244],[.010,.028,.030,.021]));nl=i.egg((.006,.455,.0285),(.0100,.0100,.0070));nl=low(nl,i.egg((.006,.455,-.0285),(.0100,.0100,.0070)));rl=rail(i,ch,e,.052)
        return [(low(ch,so),'iron'),(bi,'bit'),(sp,'iron'),(low(co,pm,rl),'dk'),(sh,'pole'),(wr,'wrap'),(nl,'nail')]
    return s
@thing('waraxe',(-.17,-.36,-.055),(.29,.76,.055),3400,cell=.0125)
def waraxe(m):
    m.update(iron=black(0x7E90A8,0x485870,.65,1.8),bit=Mat(0xD2DEEC,metal=True,rise=hammered(.6),rough=.18),pole=pole(0x9A6A44,0x523420),wrap=wrap(0x3E6C96,0x1C3650,9.),br=brass(0xE8B452,0x96661E),blue=Mat(cloudy(0x3C8AD0,0x1E4E8E,6),shine=.8,edge=.5),dk=black(0x464E5E,0x262C38))
    def s(i):
        ch,bi,e,x,y,t=bit(i,.560,.245,.052,.170,.019);sh=i.horn([(0,-.33,0),(.007,-.12,0),(-.005,.14,0),(0,.48,0),(0,.66,0)],[.0225,.0215,.0210,.0220,.0190],10);so=np.maximum(i.egg((.004,.560,0),(.045,.075,.035)),abs(i.y-.560)/K-.047/K);sp=i.horn([(-.020,.560,0),(-.080,.572,0),(-.135,.552,0),(-.160,.505,0)],[.029,.024,.015,.0012],9);tp=i.crystal((0,.640,0),(0,.745,0),.024,4,.85,.785,.1)
        co=low(i.torus(.505,.0295,.0070),i.torus(.617,.0280,.0070),i.torus(-.205,.0245,.0060),i.torus(.110,.0240,.0060));wr=np.maximum(i.helix(.0208,8.,.0080,-.195,.100),-9.);pm=turned(i,[-.365,-.355,-.318,-.296],[.011,.031,.034,.023]);r1=low(rail(i,ch,e,.060,.0042),rail(i,ch,e,.106,.0036));bl=np.maximum(np.maximum(ch-.0016/K,(abs(e-.083)-.0205)/K),-9)
        lo=(np.hypot(np.hypot(x-.105,y+.052)-.0205,abs(i.z)-.0145)-.0036)/K*.8;return [(low(ch,so),'iron'),(bi,'bit'),(low(sp,tp),'dk'),(low(co,pm,r1),'br'),(bl,'blue'),(sh,'pole'),(wr,'wrap')]
    return s
@thing('greataxe',(-.32,-.50,-.06),(.32,1.10,.06),4400,cell=.0150)
def greataxe(m):
    m.update(iron=black(0x6E788C,0x3A4252,.6,2.),bit=Mat(0xCFDAE8,metal=True,rise=hammered(.7),rough=.2),pole=pole(0x6E4632,0x35201A),wrap=wrap(0x8E2A22,0x45100E,9.),br=brass(0xF0BA54,0x9A681E),dk=black(0x4A4E5C,0x262932),ruby=gem(0xFF3A2A))
    def s(i):
        ch,bi,e,x,y,t=bit(i,.760,.292,.145,.165,.021,True,.004);sh=i.horn([(0,-.46,0),(.004,-.10,0),(0,.60,0),(0,.90,0)],[.0250,.0245,.0245,.0220],10);so=np.maximum(np.maximum(np.hypot(i.x/1.2,i.z)-.043,abs(i.y-.760)-.068),-9)/K*.9;tp=i.crystal((0,.850,0),(0,1.080,0),.034,4,.80,.785,.25)
        co=low(*[i.torus(y_,.0300,.0078) for y_ in(-.215,.175,.480)],i.torus(.690,.0440,.0085),i.torus(.830,.0440,.0085));wr=np.maximum(i.helix(.0240,11.,.0085,-.205,.165),-9.);pm=low(turned(i,[-.500,-.485,-.440,-.412],[.004,.036,.041,.027]));r1=low(rail(i,ch,e,.064,.0045),rail(i,ch,e,.118,.0036));p1,g1=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(0,.760,.043),(0,0,1),.026)
        return [(low(ch,so),'iron'),(bi,'bit'),(tp,'bit'),(low(co,r1,p1),'br'),(pm,'dk'),(sh,'pole'),(wr,'wrap'),(g1,'ruby')]
    return s
# ================================================================ круглый щит: доски, железо, следы ударов. x и y в плоскости, z наружу
@thing('roundshield',(-.34,-.34,-.05),(.34,.34,.17),4200,cell=.0150)
def roundshield(m,a=(0x3C74A8,0x1E4468),b=(0xF0E4CC,0xC4B08C)):
    pl=lambda p,q:Mat(grain(p,q,1,7.),shine=.3,rise=woody(1,7.),edge=.6)
    m.update(a=pl(*a),b=pl(*b),back=pl(0x9A6A42,0x5A3A22),iron=black(0x7A8698,0x434C5C,.6,2.),boss=Mat(0xB8C4D4,metal=True,rise=hammered(1.4),rough=.25),nail=brass(0xF0C468,0xA0702A))
    R0=.300;w=2*R0/7
    def s(i):
        x,y,z=i.x,i.y,i.z;r=np.hypot(x,y);zc=.052-.46*r*r;u=(x+R0)/w;k=np.clip(np.floor(u),0,6);g=np.minimum(u-k,k+1-u)*w;gr=.0060*np.exp(-(g/.0040)**2);bd=np.maximum(r-R0,abs(z-zc)-.0115+gr)*.85
        for (cx,cy,an,L) in((.13,.10,.6,.075),(-.17,-.05,-.5,.06),(.02,-.20,.2,.065)): c,s_=np.cos(an),np.sin(an);X,Y=(x-cx)*c+(y-cy)*s_,-(x-cx)*s_+(y-cy)*c;bd=np.maximum(bd,-(np.sqrt((X/L)**2+(Y/.0065)**2+((z-zc-.0125)/.0085)**2)-1)*.0065)
        ev=np.where((k%2)==0,-g,g);A=np.maximum(bd,ev*.9-.0004);B_=np.maximum(bd,-ev*.9-.0004);bk=np.maximum(np.maximum(r-R0+.004,abs(z-zc+.0150)-.0050),-9)*.85
        rm=(np.maximum(abs(r-R0+.004)-.013,abs(z-zc)-.0205)-.004)*.8;bs=np.maximum(np.sqrt(r*r+((z-zc-.005)/.92)**2)-.074,-(z-zc))*.85;fl=np.maximum(r-.098,abs(z-zc-.0145)-.0050)-.002;bt=(np.sqrt((r)**2+((z-zc-.073)/.9)**2)-.020)*.85
        t=np.arctan2(y,x);q=np.round(t/(np.pi/5))*(np.pi/5);nl=np.sqrt((r-R0+.004)**2+((t-q)*r)**2+((z-zc-.0225)/.8)**2)-.0110;q=np.round((t-.3)/(np.pi/3))*(np.pi/3)+.3;nl=np.minimum(nl,np.sqrt((r-.086)**2+((t-q)*r)**2+((z-zc-.0195)/.8)**2)-.0075);br=np.maximum(np.maximum(abs(y-.0)-.021,abs(z-zc+.027)-.0085),r-.25)
        return [(A/K,'a'),(B_/K,'b'),(low(bk,br)/K,'back'),(low(rm,fl)/K,'iron'),(low(bs,bt)/K,'boss'),(nl*.8/K,'nail')]
    return s
def shieldon(H,sd='.L',k=1.02,*a):
    s=1 if sd=='.L' else -1;N=np.array([0,.94,-.34]);X=np.array([1.,0,0]);return lay(H,'LowerArm'+sd,'roundshield',(s*.500,1.500,-.012),k,np.stack([X,np.cross(N,X),N],1),*a)
# ================================================================ северянин: рогатый шлем с полумаской
@hat('spectacle',(-.20,1.62,-.21),(.20,2.02,.21),4000,cell=.0125)
def spectacle(m):
    m.update(steel=Mat(0xAEBBCC,metal=True,rise=hammered(1.8),rough=.28),plate=black(0x8494AA,0x4C5A6E,.6,1.6),br=brass(0xE8B452,0x96661E),nail=brass(0xFFE09A,0xB88830))
    def s(i):
        x,y,z=i.x,i.y,i.z;D=i.egg((0,1.782,.0),(.1420,.170,.1560));dome=np.maximum(D,-(y-1.752)/K);cr=np.minimum(abs(x)-.0150,abs(z)-.0140);st=np.maximum(np.maximum(i.egg((0,1.782,.0),(.1500,.1785,.1640)),cr/K*.95),-(y-1.758)/K);rg=np.maximum(np.maximum(i.egg((0,1.782,.0),(.1540,.1900,.1690)),(abs(x)-.0075)/K),-(y-1.80)/K)
        bd=i.band(1.764,.0230,.1475,.0085,1.105,0.);lp=low(i.band(1.789,.0048,.1475,.0118,1.105,0.),i.band(1.740,.0052,.1475,.0118,1.105,0.))
        zf=.158-.75*np.maximum(abs(x)-.02,0)**1.5*2;q=np.sqrt(((abs(x)-.048)/.0400)**2+((y-1.706)/.0300)**2);go=np.maximum(np.maximum((abs(q-1.12)-.20)*.030,abs(z-zf)-.0085),y-1.760)-.002;nz=np.maximum(np.maximum(abs(x)-(.0125+.010*sm(1.690,1.640,y)),abs(z-.163)-.0085-.004*np.maximum(0,1-abs(x)/.012)),np.maximum(1.630-y,y-1.770))
        ge=(np.hypot((q-1.32)*.030,z-zf-.006)-.0042)*.8;ge=np.maximum(ge,y-1.752);rv=low(*[i.egg((np.sin(t)*.1570,1.764,np.cos(t)*.1735),(.0088,.0088,.0088),True) for t in np.radians((24,52,128,156))],*[i.egg((0,1.782+.1905*np.sin(t),np.cos(t)*.1705),(.0070,.0070,.0070)) for t in np.radians((40,68,112,140))])
        return [(dome,'steel'),(low(st,rg,lp),'br'),(low(bd,low(go,nz)/K*.8),'plate'),(ge/K,'br'),(rv,'nail')]
    return s
@hat('bullhorns',(-.42,1.73,-.10),(.42,2.19,.20),3000,cell=.0140)
def bullhorns(m):
    m.update(horn=hornmat(0x5A4434,0xC8A878,0xFFF6E0,lambda p:abs(p[0])*.5+p[1]*.55,.38,1.30),br=brass(0xE8B452,0x96661E))
    P=[(.118,1.800,-.004),(.200,1.808,-.008),(.288,1.852,.004),(.342,1.950,.040),(.340,2.055,.090),(.292,2.150,.132)]
    def s(i):
        h=i.horn(P,[.049,.047,.040,.029,.016,.0014],18,True);co=low(i.rod((.112,1.800,-.004),(.128,1.801,-.004),.0600,.0590,True),i.rod((.158,1.8035,-.006),(.176,1.805,-.007),.0530,.0525,True),i.rod((.270,1.840,.001),(.283,1.849,.003),.0445,.0435,True));return [(h,'horn'),(co,'br')]
    return s
# ================================================================ арбалетчик: шапель с гребнем, лентой и перьями
@hat('kettle',(-.28,1.68,-.30),(.28,2.13,.27),4600,cell=.0142)
def kettle(m):
    m.update(steel=Mat(0xAAB4C4,metal=True,rise=hammered(1.8),rough=.28),brim=black(0x8A94A6,0x525A6A,.6,1.6),br=brass(0xE8B452,0x96661E),nail=brass(0xFFE09A,0xB88830),red=cloth(0xD03C2C,0x7E1C16,5.,.2),w=feather_mat(0xFFF8E8,0xCFC0A4),y=feather_mat(0xFFC848,0xD07A1E))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=np.arctan2(x,z);r=np.hypot(x,(z+.002)/1.06);t=np.clip((r-.140)/.105,0,1.2);H_=1.800-.050*t**1.4+.006*np.cos(a*2)*t;R_=.244
        D=i.egg((0,1.790,-.002),(.1440,.168,.1560));bk=np.maximum((abs(y-H_)-.0062)*.88,r-R_)/K;dome=np.maximum(blend(D,bk,.05),-(y-H_+.002)/K);dome=np.maximum(D,-(y-1.800)/K);ed=(np.hypot(r-R_,y-H_)-.0090)/K*.85
        rg=np.maximum(np.maximum(i.egg((0,1.790,-.002),(.1500,.1920,.1720)),(abs(x)-.0075)/K),-(y-1.830)/K);rb=np.maximum(np.maximum(i.egg((0,1.790,-.002),(.1500,.1745,.1625)),(abs(x)-.0190)/K),-(y-1.830)/K)
        P=plait(i,.1515,1.822,9,.0105,.0050,.0098,1.06,-.002);kn=low(blend(i.egg((.018,1.822,-.166),(.022,.018,.016),True),i.egg((0,1.820,-.170),(.012,.018,.015)),.03),i.horn([(.012,1.812,-.172),(.045,1.780,-.215),(.058,1.725,-.250)],[.010,.019,.008],8),i.horn([(-.012,1.812,-.172),(-.030,1.768,-.220),(-.022,1.700,-.262)],[.010,.018,.008],8))
        q=np.round(a/(np.pi/6))*(np.pi/6);nl=np.sqrt((r-.206)**2+((a-q)*r)**2+((y-1.800+.050*np.clip((.206-.140)/.105,0,1)**1.4-.0072)/.8)**2)/K-.0100/K
        g,_=brooch(i,(.128,1.824,.090),(.80,.10,.60),.0230);fa=i.feather((.134,1.812,.072),(.42,1.,-.30),(.55,.10,.80),.265,.034,.22);fb=i.feather((.140,1.808,.052),(.80,.86,-.42),(.40,.40,.80),.205,.029,.22)
        return [(dome,'steel'),(bk,'brim'),(low(ed,rg,rb),'br'),(low(*P,kn),'red'),(low(nl*.8,g),'nail'),(fa,'w'),(fb,'y')]
    return s
@thing('boltcase',(-.08,-.12,-.07),(.08,.16,.07),2400,cell=.0100)
def boltcase(m):
    m.update(box=hide(0x8A5A36,0x4E301C),lid=hide(0x5A3A24,0x301E14),br=brass(),wood=Mat(grain(0xD8B07A,0x9A6C3E,1,6.),shine=.3),f1=feather_mat(0xE84A3A,0x8E1E22),f2=feather_mat(0xF4E8D0,0xB8A888))
    def s(i):
        x,y,z=i.x,i.y,i.z;b=box((x,y,z),(0,-.03,0),(.036,.070,.056),.014)/K;h=box((x,y,z),(0,.05,0),(.026,.040,.046),.010)/K;b=np.maximum(b,-h);tr=np.maximum(box((x,y,z),(0,-.03,0),(.041,.075,.061),.016)/K,np.minimum(abs(y-.030),abs(y+.055))/K-.008/K);st=box((x,y,z),(.038,-.03,0),(.006,.066,.010),.003)/K;bu=np.maximum(box((x,y,z),(.044,-.012,0),(.005,.014,.018),.003),-box((x,y,z),(.044,-.012,0),(.02,.008,.012),.002))/K
        A=[];B=[];W=[]
        for k in range(6): X,Z=(-.013 if k%2 else .013),(-.036+.0145*k);W.append(i.rod((X,-.02,Z),(X*1.4,.125,Z*1.12),.0048));(A if k%3 else B).append(low(*[i.leaf((X*1.25,.070,Z*1.06),(np.cos(q)*.16,1,np.sin(q)*.16),(-np.sin(q),0,np.cos(q)),.070,.016,0.) for q in(k*.7,k*.7+2.1,k*.7+4.2)]))
        return [(b,'box'),(low(tr,st),'lid'),(bu,'br'),(low(*W),'wood'),(low(*A),'f1'),(low(*B),'f2')]
    return s
# ================================================================ луки и арбалет: чертежи героев без самоцветов, в простом железе и коже
def armed(name,src,new,drop,tris=None): f,lo,hi,t,kw=weapons.ARMS[src];weapons.ARMS[name]=(swap(f,new,drop),lo,hi,tris or t,kw)
armed('thiefbow','longbow',dict(wood=pole(0x8A5A34,0x44281A),gold=brass(0xC8542E,0x7A2416),wrap=wrap(0x6A4430,0x2E1C14,10.,1.)),('leaf','gem'),3300)
armed('snowbow','longbow',dict(wood=pole(0xE0D2B8,0x9A8468),gold=Mat(cloudy(0x9FE4FF,0x4E9AC8,6),shine=.8,edge=.8),wrap=wrap(0x3E68A8,0x1C3258,10.,1.)),('leaf','gem'),3300)
armed('arbalest','crossbow',dict(red=wrap(0x9A3A2E,0x4E1412,11.,.6,.03,0),gold=black(0x5A6274,0x343A48),iron=Mat(0x9AA4B6,metal=True,rise=hammered(1.6),rough=.3)),('bone','gem'),3900)
def strung(H,name,sd):
    """лук или арбалет с тетивой: плечи гнутся за костями LimbU и LimbD, середину тетивы держит Nock (как weapons.shooter)"""
    import hero_defs as HD;m=weapons.make(H,name,sd);g,z,x,b=HD.grasp(H,sd) if sd=='.L' else HD.hand(sd)
    if 'Nock' in H.names:
        a=(m.v-g)@z if sd=='.L' else m.v[:,1]-g[1];far=np.clip(((m.v-g)@x-.33)/.05,0,1) if sd=='.R' else 1.;k=np.clip((abs(a)-(.07 if sd=='.L' else .055))/.09,0,1)*far;k=k*k*(3-2*k);m.w[:]=0;m.w[:,H.i(b)]=1-k;I=a>0;m.w[I,H.i('LimbU')]=k[I];m.w[~I,H.i('LimbD')]=k[~I]
    return m
def cord(H,sd):
    import hero_defs as HD;g,z,x,b=HD.grasp(H,sd) if sd=='.L' else HD.hand(sd);n='Nock' in H.names
    if sd=='.L': P=lambda a,s:g+z*a+x*s;c=HD.rod(H,[P(a,-.1) for a in((-.6,0,.6) if n else (-.6,.6))],[.0045]*(2+n),0xF3EAD8,b,4);at=lambda v:(v-g)@z
    else: P=lambda a,h,w:g+x*a+z*h+np.array([0,w,0.]);c=HD.rod(H,[P(.408,.095,-.392),P(.1,.125,0),P(.408,.095,.392)],[.005]*3,0xF3EAD8,b,4);at=lambda v:v[...,1]-g[1]
    if n: HD.bent(H,c,lambda v:'LimbU' if at(v)>.11 else 'LimbD' if at(v)<-.11 else 'Nock')
    return c
QUIV=dict(red=dict(),blue=dict(hide=Mat(cloudy(0x8A6A50,0x4A3426,4),shine=.4,rise=lambda p:.012*fbm(p[0]*8,p[1]*8,p[2]*8,3)),gold=Mat(cloudy(0x9FE4FF,0x4E9AC8,6),shine=.8,edge=.8),f1=feather_mat(0x9FE8FF,0x3E88B8),f2=feather_mat(0xF8FCFF,0xB8CCDC),gem=gem(0x46C8FF)))
# ================================================================ громила: всё в осях его головы и рук
@thing('cage',(-.19,-.18,-.20),(.19,.24,.22),4400,cell=.0118)
def cage(m):
    m.update(iron=black(0x7C869A,0x424A5A,.6,2.2),dk=black(0x4C5262,0x282C36,.5,1.6),steel=Mat(0xAAB6C6,metal=True,rise=hammered(1.6),rough=.3),nail=brass(0xF0C468,0xA0702A))
    def s(i):
        x,y,z=i.x,i.y,i.z;D=i.egg((0,.020,-.004),(.1500,.165,.1580));dome=np.maximum(D,-(y-.045)/K);bd=np.maximum(np.maximum(i.egg((0,.020,-.004),(.1590,.176,.1670)),-(y-.036)/K),(y-.078)/K);rg=np.maximum(np.maximum(i.egg((0,.020,-.004),(.1580,.1820,.1700)),(abs(x)-.0145)/K),-(y-.060)/K);ribs=np.maximum(np.maximum(i.egg((0,.020,-.004),(.1555,.1710,.1640)),(abs(abs(x)-.078)-.0085)/K),-(y-.070)/K)
        a=abs(x);zf=.158-1.55*np.maximum(a-.012,0)**2*3.2;ns=np.maximum(np.maximum(a-(.0135+.012*sm(-.02,-.075,y)),abs(z-.170+.08*np.maximum(-y,0))-.0105),np.maximum(-.080-y,y-.062))*.9
        ck=i.p;u=np.sqrt(((a-.110)/.052)**2+((y+.052)/.070)**2+((z-.058)/.085)**2);cp=np.maximum(np.maximum((u-1)*.052,-(u-.80)*.052),-(z-.004))*.8;gr=low(*[i.horn([(q,-.040,.155-1.6*q*q),(q*1.02,-.090,.158-1.6*q*q),(q*.95,-.138,.130-1.4*q*q)],[.0088,.0088,.0070],7,q>0) for q in(0,.026,.052)]);gb=low(i.horn([(-.080,-.066,.128),(-.040,-.070,.156),(0,-.071,.164),(.040,-.070,.156),(.080,-.066,.128)],[.0078]*5,14),i.horn([(-.072,-.112,.112),(-.036,-.118,.142),(0,-.120,.150),(.036,-.118,.142),(.072,-.112,.112)],[.0078]*5,14))
        t=np.arctan2(x,z+.004);q=np.round(t/(np.pi/6))*(np.pi/6);r=np.hypot(x/.159,(z+.004)/.167)/1.;nl=np.sqrt(((r-.945)*.16)**2+((t-q)*.16)**2+(y-.057)**2)-.0098;return [(dome,'iron'),(low(bd,ns/K,cp/K),'dk'),(low(rg,ribs),'steel'),(low(gr,gb),'steel'),(nl*.8/K,'nail')]
    return s
@thing('maul',(-.20,-.34,-.20),(.20,1.06,.20),5000,cell=.0160,relief=('wood',))
def maul(m):
    m.update(wood=bark(0x9A6842,0x4A2E1C),cut=Mat(cloudy(0xD8AC72,0xA87848,8),shine=.15),iron=black(0x747E92,0x3E4656,.6,2.),spk=Mat(0xC4D0DE,metal=True,rise=hammered(.8),rough=.22),wrap=wrap(0x9A3426,0x4A1410,8.),nail=brass(0xF0C468,0xA0702A))
    Y=[-.31,-.26,-.10,.14,.40,.66,.86,.965,1.005];R=[.026,.034,.032,.035,.062,.098,.118,.108,.052]
    g=np.random.default_rng(3);S=[(.50+.043*k,k*2.4,g.uniform(.085,.115)) for k in range(11)]
    def s(i):
        t=np.arctan2(i.z,i.x);b=np.hypot(i.x,i.z);y=np.clip(i.y,Y[0],Y[-1]);rr=np.interp(y,Y,R);w=np.maximum(b-rr-.006*np.sin(t*3+i.y*5)*sm(.2,.6,i.y)-.004*np.sin(t*7-i.y*9)*sm(.2,.6,i.y),np.maximum(Y[0]-i.y,i.y-Y[-1]))*.72;kn=low(i.egg((.080,.60,.045),(.034,.045,.034)),i.egg((-.055,.78,-.092),(.036,.048,.034)));w=blend(w/K,kn,.05)
        bd=[]
        for c in(.455,.800): q=np.interp(c,Y,R)+.004;bd.append(np.maximum(abs(b-q-.003)-.0105,abs(i.y-c)-.024)-.003)
        nl=[]
        for c in(.455,.800): q=np.interp(c,Y,R)+.017;k=np.round(t/(np.pi/4))*(np.pi/4);nl.append(np.sqrt((b-q)**2+((t-k)*q)**2+(i.y-c)**2)-.0098)
        sp=[];cu=[]
        for y_,a,L in S: q=np.interp(y_,Y,R);d=np.array([np.cos(a),.12,np.sin(a)]);c=np.array([np.cos(a)*q*.80,y_,np.sin(a)*q*.80]);sp.append(i.rod(tuple(c),tuple(c+d*(L+q*.2)),.0205,.0010));cu.append(i.rod(tuple(c),tuple(c+d*(q*.20+.018)),.0275,.0245))
        wr=np.maximum(i.helix(.0320,7.,.0092,-.200,.130),-9.);pm=turned(i,[-.340,-.330,-.292,-.268],[.012,.040,.043,.034]);return [(w,'wood'),(low(*bd)/K*.85,'iron'),(low(*cu,pm),'iron'),(low(*sp),'spk'),(low(*nl)/K*.8,'nail'),(wr,'wrap')]
    return s
# ================================================================ нож в ножнах на бедре
@thing('dirk',(-.045,-.24,-.03),(.045,.12,.03),1500,cell=.0090)
def dirk(m):
    m.update(sh=hide(0x6A4028,0x38201A),br=brass(),gr=wrap(0x4A3024,0x20140E,12.))
    def s(i):
        x,y,z=i.x,i.y,i.z;w=np.interp(y,[-.225,-.19,-.02,.0],[.006,.019,.026,.026]);sh=np.maximum((np.sqrt((x/w)**2+(z/(w*.52))**2)-1)*w*.52,np.maximum(y-.0,-.225-y))/K*.8;co=lambda c,h,e:np.maximum((np.sqrt((x/(np.interp(c,[-.225,-.19,-.02,.0],[.006,.019,.026,.026])+e))**2+(z/(np.interp(c,[-.225,-.19,-.02,.0],[.006,.019,.026,.026])*.52+e))**2)-1)*.014,abs(y-c)-h)/K*.8
        gd=i.rod((-.036,.010,0),(.036,.010,0),.0085);gr=i.rod((0,.014,0),(0,.088,0),.0125,.0110);pm=i.egg((0,.098,0),(.0165,.0140,.0165));return [(sh,'sh'),(low(co(-.012,.011,.004),co(-.095,.006,.003),co(-.200,.018,.003),gd,pm),'br'),(gr,'gr')]
    return s
# ================================================================ кто что носит (зовёт bandits.py; H — обычный скелет, b — слепленное тело)
FURS=dict(brown=(0x5A4232,0x3A2A20,0x7E624A),dark=(0x4A382C,0x2A1E18,0x6E5644),white=(0xF6F2EA,0xCFC6B8,0xFFFFFF),grey=(0xD8CAB6,0x9A8870,0xF2E8D8))
def bandit(H,b):
    put(wear,H,'bandana');put(wear,H,'mask_red');put(shoulder,H,-1,'leather',3);put(hold,H,'hatchet');put(ring,H,'bandit',(0,1.472,-.006),.116,.104,.042,FURS['brown'],L=.080,seed=6);girt(H,b,1.005);put(lay,H,'Hips','satchel',(-.178,.955,.050),1.,yaw(-72));put(lay,H,'Hips','dirk',(.182,.985,.070),1.,yaw(64)@rz(-14)@rx(-10))
def robber(H,b):
    put(wear,H,'cowl');put(leafy,H);put(wear,H,'nest');put(wear,H,'mask_tan');put(strung,H,'thiefbow','.L');put(capes.quiver,H,(.03,1.26,-.24),-28,'klyk')
    put(capes.mantle,H,0x9A3A24,0xD09040,0x451812,top=1.46,bot=.90,w0=.17,w1=.29,jag=.10,wrap=.10,z1=-.23,seed=9,cord=0xD8A040,tris=1900)
def hunter(H,b):
    put(wear,H,'foxdome');put(foxbrim,H);put(wear,H,'foxface');put(foxtail,H);put(wear,H,'mask_wine');put(strung,H,'snowbow','.L');put(capes.quiver,H,(.03,1.26,-.24),-28,'klyk',QUIV['blue'])
    put(capes.mantle,H,0x3E62A6,0xE8EEF4,0x22325A,top=1.46,bot=.90,w0=.17,w1=.29,jag=.06,wrap=.10,z1=-.23,seed=9,cord=0x9FE4FF,tris=1900);put(ring,H,'hunter',(0,1.480,-.010),.134,.112,.050,FURS['white'],L=.094,seed=17)
    for sd in('.L','.R'): put(shank,H,.36,sd,FURS['white'])
def chief(H,b):
    put(wear,H,'slouch');put(wear,H,'patch');put(cloak,H,'bones',0x9A2A22,0xD8A848,0x45120F,bot=.34,w0=.20,w1=.36,jag=.09,seed=13,z0=-.15,at=.955,R=.15,cord=0xFFD070,dots=0xFFD070,tris=2800);put(ring,H,'chief',(0,1.486,-.020),.170,.134,.056,FURS['dark'],L=.112,seed=6)
    for s in(-1,1): put(shoulder,H,s,'dark',3,3,.14,1.10,(.216,1.478,.004),-13)
    put(hold,H,'greataxe');girt(H,b,1.025)
def cloak(H,name,*a,**k):
    """плащ со знаком одной вещью"""
    m=capes.mantle(H,*a,**k);q=capes.crest(H,name);o=M.join([m,q]);o.calm=1.;return o
def bowman(H,b):
    put(wear,H,'kettle');put(lay,H,'Chest','scarf',(0,0,0),1.,None,0xC23A2C,0x7E1E1A);put(shoulder,H,1,'iron',3);put(shoulder,H,-1,'iron',2);put(strung,H,'arbalest','.R');put(lay,H,'Hips','boltcase',(.205,.955,.030),1.)
def raider(H,b):
    put(wear,H,'spectacle');put(wear,H,'bullhorns');put(hold,H,'waraxe');put(shieldon,H);put(ring,H,'raider',(0,1.488,-.018),.166,.130,.058,FURS['grey'],L=.116,seed=12)
    put(capes.mantle,H,0x9A8468,0xD8CAB2,0x5A4C3E,bot=.54,w0=.20,w1=.33,jag=.10,seed=15,z0=-.155,cord=0x6E5238,tris=2200)
    for sd in('.L','.R'): put(shank,H,.40,sd,FURS['grey'],.037,.070)
@thing('paws',(-.30,-.21,-.16),(.30,.20,.10),3400,cell=.0130,relief=('fur',))
def paws(m,a,b):
    """лапы шкуры, связанные узлом на груди: a, b — где они сходят с плеч (от узла)"""
    m.update(fur=fur(0x6A4E3A,0x3C2A20,16,.012),pad=Mat(cloudy(0x3A2822,0x241814,8.),shine=.2),nail=hornmat(0x6A5442,0xE4D4B0,0xFFF6E0,lambda p:-p[1]*1.,.10,.16))
    def s(i):
        P=[];C=[]
        for q,sg in((a,-1),(b,1)):
            q=np.asarray(q,float);mid=q*.5+np.array([0,-.012,.030]);P+=[i.rod(tuple(q*1.04),tuple(mid),.052,.046),i.rod(tuple(mid),(sg*.012,0,0),.046,.030)]
            e=np.array([sg*.070,-.118,.004]);P+=[i.rod((sg*.010,0,.004),tuple(e*.72),.026,.034),i.egg(tuple(e),(.042,.044,.034))]
            for t in(-1,0,1): f=e+np.array([t*.024+sg*.004,-.034+.006*abs(t),.014]);P.append(i.egg(tuple(f),(.0165,.022,.019)));C.append(i.horn([tuple(f+np.array([0,-.008,.010])),tuple(f+np.array([t*.003,-.026,.017])),tuple(f+np.array([t*.004,-.046,.012]))],[.0088,.0060,.0010],5))
        d=P[0]
        for k in P[1:]: d=blend(d,k,.018/K*.8)
        d=low(d,blend(i.rod((-.034,.004,.018),(.034,-.004,.018),.036),i.egg((0,0,.026),(.040,.034,.030)),.02))
        return [(d,'fur'),(low(*C),'nail')]
    return s
def hideback(r,ms,bone='Chest'):
    """медвежья шкура на спине громилы: мягкая основа по спине и плечам, по ней пряди рядами, низ рваный"""
    import backs
    c=r.pos[r.i('Chest')];nx=17;rows=[]
    for t in np.linspace(0,1,10): rows.append((t,None))
    for z in(-.10,-.03,.05): rows.append((1,z))
    v=[];f=[]
    for t,z in rows:
        W=(.27+.12*np.sin(t*np.pi*.72)) if z is None else (.40,.41,.38)[(-.10,-.03,.05).index(z)]
        for i in range(nx):
            u=i/(nx-1)*2-1;x=u*W
            if z is None:
                y=-.22+.46*t-(.060*np.cos(u*7.)+.03*np.sin(u*13))*(1-t)**2-.06*u*u;e=backs.back(ms,r,x,y)
                if e[2]>c[2]-.05: e=np.array([x,c[1]+y,c[2]-.05])
                e=e+np.array([0,0,-.020])
            else:
                e=backs.hit(ms,np.array([x,c[1],c[2]+z]),(0,1,0));e=np.array([x,min(max(e[1],c[1]+.10),c[1]+.24)+.018,c[2]+z])
            v.append(e)
    ny=len(rows)
    for j in range(ny-1):
        for i in range(nx-1): a=j*nx+i;f+=[[a,a+nx,a+1],[a+1,a+nx,a+nx+1]]
    v=np.array(v);f=np.array(f);n=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
    if n[2]>0: f=f[:,::-1]
    return M(v,f,np.tile(rgb(0x34251C),(len(f),1)),wrow(r,len(v),bone),None,60)
def brute(r,h,g,z,x,bn,a,ms):
    """r — его скелет, h — середина головы, g, z, x — хват, a — плечо под наплечник"""
    put(lay,r,'Head','cage',h,1.);put(lay,r,bn,'maul',g,1.,np.stack([x,z,np.array([0,1.,0])],1));put(shoulder,r,-1,'dark',3,3,.17,1.55,(abs(a[0])+.040,a[1]+.070,a[2]),-14)
    import backs
    c=r.pos[r.i('Chest')];put(ST.pelted,r,hideback(r,ms),.125,(0x6E5240,0x4A362A,0x8E6E54),lambda b_,p,q:np.array([p[0]*.5,-1.,-.25 if p[2]<c[2]-.12 else -1.2])+q*.10,seed=8,gap=.42)
    f=lambda x,y:backs.hit(ms,np.array([x,c[1]+y,c[2]]),(0,0,1));k=f(0,.10)+[0,0,.030];put(lay,r,'Chest','paws',k,1.,None,tuple(f(-.21,.18)+[0,.03,.01]-k),tuple(f(.21,.18)+[0,.03,.01]-k))
