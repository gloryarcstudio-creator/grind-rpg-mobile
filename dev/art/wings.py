"""Облик легенды: то, что вырастает за спиной героя с пятой звездой, отлитое по формулам. Крылья, хвосты, кольца огня и грома.
Оси чертежа: x вбок, y вверх, z вперёд, начало на спине между лопатками, размеры в метрах. Правая половина отражается в левую, кольца льются целиком.
Новая вещь: функция под @wing(герой, границы, треугольники на отливку)."""
import numpy as np,forge
from kiln import *
from armory import LEATHER,VOID,scale_mat
from crowns import bright,hornmat,cloth,K,low,IRON,SILVER
from weapons import At,fire_mat,tongue,stud,feather_mat
from plates import enamel
ORIGIN=np.array([0,1.37,-.255])
WINGS={}
def wing(name,lo,hi,tris,**kw):
    def put(f): WINGS[name]=(f,lo,hi,tris,kw);return f
    return put
def make(H,name):
    f,lo,hi,tris,kw=WINGS[name];o=[]
    for s in((1,) if kw.get('whole') else (1,-1)):
        m={};g=f(m);A=np.diag([s,1.,1.])*K
        o.append(forge.cast(H,'Chest',lambda p:g(At(p)),m,(A,ORIGIN),At.P(lo),At.P(hi),tris,kw.get('cell',.030),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief','whole')}))
    return o
def swept(i,k,z0=0.):
    """отводит крыло назад: чем дальше вбок, тем глубже"""
    return At((i.p[0],i.p[1],i.p[2]+k*np.maximum(i.p[0],0)-z0/K))
def quill(i,c,a,L,w,th=.0075,point=0.,tilt=.16,z=0.,bend=0.):
    """маховое перо в плоскости крыла: a — угол от вертикали, tilt кладёт край внахлёст на соседнее"""
    a=np.radians(a);dx,dy=np.sin(a),np.cos(a);x,y=i.x-c[0],i.y-c[1];u=x*dx+y*dy;v=x*dy-y*dx;t=np.clip(u/L,0,1);v=v-bend*L*t*t
    r=np.sqrt(np.maximum(1-(np.clip((t-.60)/.40,0,1))**2,0));q=1-np.clip((t-.35)/.65,0,1)**1.5;W=w*np.minimum(1,.42+t*1.9)*(r*(1-point)+q*point);b=np.clip(abs(v)/w,0,1);h=i.z-z-tilt*v
    T=th*(1-.30*b*b)*(1-.22*t)+.0050*np.clip(1-abs(v)/.0085,0,1)*(1-.8*t);return np.maximum(np.maximum(abs(v)-W,abs(h)-T),np.maximum(-u,u-L))/K*.62
def curve(P,n=60): P=np.array(P,float);u=np.linspace(0,1,len(P));t=np.linspace(0,1,n);return np.stack([CubicSpline(u,P[:,k])(t) for k in range(P.shape[1])],1)
def far(p,C): return np.sqrt(np.min(np.stack([(p[0]*K-a)**2+(p[1]*K-b)**2 for a,b in C[::3]]),0))
ARM=[(.035,-.030),(.150,.110),(.300,.250),(.440,.330),(.530,.340)]
def plumes(i,C,n,a0,a1,L0,L1,w,th,u0=1.,u1=.10,z=0.,point=0.,k=1.,bend=.0,mid=0.):
    """веер перьев вдоль кости крыла: от кончика u0 к плечу u1"""
    o=[]
    for j in range(n): t=j/(n-1);c=C[int((u0+(u1-u0)*t)*(len(C)-1))];L=(L0+(L1-L0)*t)*(1+mid*np.sin(np.pi*t));o.append(quill(i,c,a0+(a1-a0)*t**k,L,w*(1-.12*t),th,point,.16,z,bend*(1-t)))
    return o
def layers(i,C,W=1.): return low(*plumes(i,C,10,18,172,.60,.40,.062*W,.0125,1.,.06,k=.92,bend=.05)),low(*plumes(i,C,9,28,176,.36,.27,.054*W,.0205,.97,.05,k=.92)),low(*plumes(i,C,8,40,182,.205,.165,.046*W,.0290,.94,.06,k=.92))
def armbone(i,P,R,n=14): return i.horn([(a,b,0) for a,b in P],R,n)
# ================================================================ Искра: крылья феникса
@wing('iskra',(-.03,-.52,-.44),(.98,1.02,.09),3600)
def iskra(m):
    C=curve(ARM);g=lambda a,b,c,r0,r1,r2:(lambda p:(lambda d:mix(mix(rgb(a),rgb(b),sm(r0,r1,d)[:,None]),rgb(c),sm(r1,r2,d)[:,None]))(far(p,C)))
    m.update(f1=bright(g(0xFFB02E,0xFF6A18,0xD82A10,.16,.36,.60),.55),f2=bright(g(0xFFD45A,0xFFA02A,0xFF6A18,.06,.20,.36),.68),f3=bright(g(0xFFF6CC,0xFFE07A,0xFFB03A,.02,.10,.20),.85),gold=GOLD,gem=gem(0xFF7A1E))
    def s(i):
        i=swept(i,.34);a,b,c=[low(*plumes(i,C,n,a0,a1,L0,L1,w,th,u0,u1,k=.92,bend=bd,point=pt)) for n,a0,a1,L0,L1,w,th,u0,u1,bd,pt in((10,14,170,.66,.40,.066,.0125,1.,.06,.09,.75),(9,26,176,.40,.27,.058,.0205,.97,.05,.06,.6),(8,40,182,.215,.165,.048,.0290,.94,.06,.03,.4))]
        ar=armbone(i,ARM,[.034,.036,.031,.026,.012]);o,g_=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(.105,.055,.030),(0,0,1),.034);cl=i.horn([(.520,.340,0),(.566,.372,0),(.578,.430,0)],[.020,.015,.0015],8);bn=low(*[i.egg((C[int(u*59)][0],C[int(u*59)][1],0),(.041,.041,.043)) for u in(.42,.72)])
        return [(a,'f1'),(b,'f2'),(c,'f3'),(low(ar,cl,o,bn),'gold'),(g_,'gem')]
    return s
# ================================================================ Лиса: шесть золотых хвостов
@wing('lisa',(-.10,-.62,-.34),(.98,.94,.13),3600)
def lisa(m):
    P=[[(.02,-.34),(.10,-.12),(.170,.16),(.200,.44),(.260,.62),(.250,.80)],[(.03,-.36),(.20,-.20),(.380,.02),(.500,.26),(.610,.40),(.650,.56)],[(.04,-.40),(.24,-.34),(.480,-.24),(.680,-.08),(.810,-.01),(.880,.12)]];R=[.022,.058,.086,.092,.060,.004]
    Q=[curve(q,26) for q in P]
    def near(x,y):
        """до каждого хвоста: расстояние до оси, доля длины и с какой стороны"""
        b=[]
        for c in Q:
            D=np.full(x.shape,9.,F);U=np.zeros(x.shape,F);S=np.zeros(x.shape,F)
            for k in range(25):
                e=c[k+1]-c[k];t=np.clip(((x-c[k,0])*e[0]+(y-c[k,1])*e[1])/(e@e),0,1);dx=x-c[k,0]-e[0]*t;dy=y-c[k,1]-e[1]*t;d=np.hypot(dx,dy);w=d<D;D=np.where(w,d,D);U=np.where(w,(k+t)/25,U);S=np.where(w,np.sign(e[0]*dy-e[1]*dx),S)
            b.append((D,U,S))
        return b
    def tone(p):
        n=near(p[0]*K,p[1]*K);d=np.stack([a[0] for a in n]);k=np.argmin(d,0);u=np.take_along_axis(np.stack([a[1] for a in n]),k[None],0)[0];j=.07*(fbm(p[0]*9,p[1]*9,p[2]*9,2)-.5)*2;c=mix(mix(rgb(0xE06A1C),rgb(0xFFB22E),sm(.10,.55,u)[:,None]),rgb(0xFFF8E2),sm(.66,.72,u+j)[:,None]);return c*(.86+.28*fbm(p[0]*20,p[1]*20,p[2]*20,2))[:,None]
    m.update(tail=Mat(tone,shine=.35,edge=.7));m['tail'].lit=.16
    def s(i):
        i=At((i.p[0],i.p[1],i.p[2]+.18*np.maximum(i.p[0],0)));o=[]
        for k,(d,u,sg) in enumerate(near(i.x,i.y)):
            z=i.z+.034*(k-1);r=np.hypot(d,z);th=np.arctan2(z,d*sg);R_=np.interp(u,np.linspace(0,1,6),R);n=5;w=np.abs(((th*n/(2*np.pi)+.5*k)%1)*2-1);row=u*7.5+.55*w;f=row%1;env=np.clip(u*7,0,1)*np.clip((1-u)*6,0,1);o.append((r-R_*(1+env*(.20*f-.10-.10*sm(.80,1.,f))))/K*.60)     # ряды прядей: каждая расходится к кончику
        return [(blend(blend(o[0],o[1],.03),blend(o[2],i.egg((.01,-.37,.0),(.075,.060,.055)),.05),.03),'tail')]
    return s
# ================================================================ Вереск: крылья бабочки
@wing('veresk',(-.02,-.62,-.32),(.98,.92,.08),3600)
def veresk(m):
    U=smooth([(.030,.010),(.110,.260),(.300,.560),(.560,.790),(.800,.840),(.925,.720),(.915,.520),(.800,.330),(.690,.170),(.470,.060),(.220,.000)],10);D=smooth([(.030,-.030),(.260,-.040),(.520,-.030),(.670,-.120),(.690,-.270),(.600,-.400),(.480,-.440),(.430,-.560),(.355,-.590),(.330,-.470),(.200,-.330),(.080,-.160)],10)
    A=Shape([((a-.5)/1.,(b-.15)/1.) for a,b in U],N=520,R=.80);B=Shape([((a-.5),(b-.15)) for a,b in D],N=520,R=.80);ed=lambda x,y:(A(x-.5,y-.15),B(x-.5,y-.15))
    VU=[(20,.86),(33,1.05),(45,1.10),(57,1.00),(70,.82)];VD=[(100,.70),(116,.72),(132,.66),(148,.60)]
    def vein(x,y):
        a=np.degrees(np.arctan2(x-.03,y+.01));r=np.hypot(x-.03,y+.01);return np.min(np.stack([np.where(r<L,r*np.abs(np.sin(np.radians(a-q-7*np.sin(r*3)))),9) for q,L in VU+VD]),0)
    SP=[(.700,.640,.062),(.800,.500,.040),(.540,.610,.036),(.560,-.200,.052),(.480,-.330,.032)]
    def tone(p):
        x,y=p[0]*K,p[1]*K;a,b=ed(x,y);e=np.minimum(a,b);r=np.hypot(x,y);c=mix(rgb(0xE79CFF),rgb(0x7A3CC8),sm(.10,.72,r)[:,None]);c=mix(c,rgb(0x3A1C78),sm(-.115,-.050,e)[:,None]);c=mix(c,rgb(0xA8FFD8),sm(-.038,-.030,e)[:,None])
        return c
    m.update(w=bright(tone,.42),mint=bright(0x9CFFD8,.45),dark=bright(0x4A2090,.30),gold=GOLD,gem=gem(0x5CF5B0))
    def s(i):
        x,y=i.x,i.y;a,b=ed(x,y);w=.022*np.sin(np.degrees(np.arctan2(x,y+.02))/7.);z=i.z+.30*x*x-w*np.clip(np.hypot(x,y)*1.6,0,1);v=vein(x,y);e=np.minimum(a,b);T=.0065+.0045*sm(-.040,-.028,e);w_=np.maximum(low(a,b),abs(z)-T)/K*.62
        vn=np.maximum(np.hypot(np.maximum(v-.0015,0),z)-(.0115-.0075*np.clip(np.hypot(x,y),0,1)),low(a,b)+.030)/K*.6;bd=low(i.horn([(.0,.16,.0),(.020,.03,.004),(.018,-.12,.002),(.0,-.26,0)],[.022,.036,.030,.004],9));q=At((i.p[0],i.p[1],(z)/K));sp=lambda k,t:low(*[q.egg((sx,sy,0),(sr*k,sr*k,t)) for sx,sy,sr in SP])
        return [(w_,'w'),(low(vn,bd),'gold'),(sp(1.12,.017),'mint'),(sp(.78,.021),'dark'),(sp(.42,.026),'gem')]
    return s
# ================================================================ Клык и Булат: перепончатые крылья
def bat(i,W,F,E,fold=.030):
    """перепонка на пальцах: W запястье, F кончики, E край перепонки; возвращает кожу, кости и когти"""
    x,y=i.x,i.y;z=i.z+.32*np.maximum(x,0);e=E(x-.45,y-.25);a=np.arctan2(x-W[0],y-W[1]);r=np.hypot(x-W[0],y-W[1]);A=np.array([np.arctan2(f[0]-W[0],f[1]-W[1]) for f in F]);A=np.unwrap(A);a=np.where(a<A[0]-.6,a+2*np.pi,a);k=np.interp(a,A,np.arange(len(F)));wv=np.sin(np.pi*(k%1))*fold*np.clip(r*2.6,0,1)
    T=.0060+.0035*np.exp(-(e/.012)**2);sk=np.maximum(e,abs(z+wv)-T)/K*.6;q=At((i.p[0],i.p[1],z/K));B=[];C=[]
    for f in F:
        d=np.array(f)-np.array(W);n=np.array([-d[1],d[0]])/np.hypot(*d);L=np.hypot(*d);g=1 if d[0]>0 else 0;M_=np.array(W)+d*.5+n*L*.07*g;B.append(q.horn([(W[0],W[1],0),(M_[0],M_[1],0),(f[0],f[1],0)],[.0215,.0165,.0085],9));B.append(q.egg((M_[0],M_[1],0),(.0225,.0225,.0215)));h=np.array(f)+d/L*.070;C.append(q.horn([(f[0]-d[0]/L*.018,f[1]-d[1]/L*.018,0),(f[0]+d[0]/L*.030,f[1]+d[1]/L*.030,0),(h[0]-n[0]*.016,h[1]-n[1]*.016,0)],[.0165,.0130,.0012],6))
    ar=q.horn([(.020,-.020,0),(.110,.180,0),(W[0]*.80,W[1]*.86,0),(W[0],W[1],0)],[.040,.040,.034,.030],12);kn=q.egg((W[0],W[1],0),(.042,.042,.040));C.append(q.horn([(W[0]-.004,W[1]+.020,0),(W[0]-.020,W[1]+.095,0),(W[0]+.030,W[1]+.150,0)],[.026,.019,.0013],8));C.append(q.horn([(W[0]+.018,W[1]+.020,0),(W[0]+.062,W[1]+.066,0),(W[0]+.104,W[1]+.068,0)],[.019,.013,.0012],7));return sk,blend(low(ar,kn),low(*B),.02),low(*C),k,e
def batshape(R0,F,dip=.17):
    P=[R0]+[None];o=[np.array(R0)]
    for a,b in zip(F[:-1],F[1:]):
        a,b=np.array(a),np.array(b);c=(a+b)/2;m=np.array([.30,.18]);q=c+(m-c)*dip*1.6;o+=[a*(1-t)**2+2*t*(1-t)*(2*q-c)+b*t*t for t in np.linspace(0,1,9)[:-1]]
    o.append(np.array(F[-1]));return o
def batwing(m,W,F,R0,skin,bone,claw,lit=0.):
    O=batshape(R0,F);O=O+[np.array([.030,-.120])];E=Shape([(a-.45,b-.25) for a,b in O],N=560,R=.98);w=np.array(W)
    def tone(p):
        x,y=p[0]*K,p[1]*K;e=E(x-.45,y-.25);a=np.arctan2(x-W[0],y-W[1]);A=np.unwrap([np.arctan2(f[0]-W[0],f[1]-W[1]) for f in F]);a=np.where(a<A[0]-.6,a+2*np.pi,a);k=np.interp(a,A,np.arange(len(F)))%1;s=np.sin(np.pi*k);c=mix(rgb(skin[0]),rgb(skin[1]),(sm(.0,.85,s)*sm(.0,.35,np.hypot(x-W[0],y-W[1])))[:,None]);c=mix(c,rgb(skin[2]),(sm(-.10,.0,e)*.75)[:,None])
        n=abs(fbm(p[0]*2.2+3,p[1]*2.2,p[2]*0+1,3)-.5);return c*(1-.30*sm(.035,.008,n))[:,None]
    m.update(skin=Mat(tone,shine=.35,edge=.4),bone=bone,claw=claw);m['skin'].lit=lit
    return lambda i:(lambda r:[(r[0],'skin'),(r[1],'bone'),(r[2],'claw')])(bat(i,W,F,E))
@wing('klyk',(-.02,-.52,-.42),(.94,.92,.10),4000)
def klyk(m): return batwing(m,(.340,.420),[(.420,.800),(.760,.640),(.860,.270),(.690,-.080),(.360,-.300)],(.300,.440),(0x4A0E16,0xC0303A,0x240A10),Mat(cloudy(0x5A2A2A,0x2E1418,4),shine=.4,rise=lambda p:.012*fbm(p[0]*9,p[1]*9,p[2]*9,3)),hornmat(0xB08C58,0xF0E0B8,0xFFFBEE,lambda p:p[0]*0+.8,0,1),.10)
@wing('bulat',(-.02,-.56,-.44),(1.04,1.12,.10),4400,relief=())
def bulat(m): return batwing(m,(.390,.500),[(.460,.980),(.860,.780),(.965,.340),(.790,-.080),(.420,-.360)],(.340,.520),(0x7A1210,0xFF7A2A,0x3A0C0C),scale_mat(0xD83426,0x7A1010,7.,shine=.6,metal=True),GOLD,.24)
# ================================================================ Север: ледяные крылья
@wing('sever',(-.06,-.42,-.30),(.94,1.00,.12),3600)
def sever(m):
    m.update(ice=ice(0x2A86C8,0x7CD8F8,0xF0FDFF),deep=ice(0x1A5CA8,0x4AB0EE,0xC8F2FF),rime=Mat(cloudy(0xFFFFFF,0xD0ECFA,5),shine=.4));m['ice'].lit=.42
    def s(i):
        i=swept(i,.22);A=[];B=[];C=[]
        for k,(a,l,r) in enumerate(((10,.86,.056),(30,.94,.060),(50,.88,.056),(70,.74,.050),(90,.58,.043),(110,.42,.036))): a=np.radians(a);d=np.array([np.sin(a),np.cos(a),0]);c=np.array([.055+.020*k,.060-.020*k,0]);A.append(i.crystal(c,c+d*l,r,6,.34,k*.5,.42,1.))
        for k,(a,l,r) in enumerate(((20,.60,.044),(40,.62,.044),(60,.54,.040),(80,.43,.035),(100,.32,.030))): a=np.radians(a);d=np.array([np.sin(a),np.cos(a),-.05]);c=np.array([.060+.020*k,.050-.022*k,-.036]);B.append(i.crystal(c,c+d*l,r,6,.40,k*.7,.35))
        for k,(a,l,r) in enumerate(((8,.30,.034),(34,.33,.034),(62,.29,.031),(92,.23,.027),(124,.19,.024))): a=np.radians(a);d=np.array([np.sin(a),np.cos(a),-.22]);c=np.array([.045+.016*k,.040-.022*k,-.058]);C.append(i.crystal(c,c+d*l,r,6,.45,k*.9,.25))
        nz=(.012*fbm(i.p[0]*7,i.p[1]*7,i.p[2]*7,3)-.006)/K*1.6;rm=blend(i.egg((.045,.030,-.020),(.075,.105,.062)),i.egg((.120,-.050,-.020),(.055,.060,.050)),.08)-nz;return [(low(*A),'ice'),(low(*B),'deep'),(low(*C),'ice'),(rm,'rime')]
    return s
# ================================================================ Мара: крылья из света душ
@wing('mara',(-.03,-.60,-.44),(.98,1.02,.09),3900)
def mara(m):
    C=curve(ARM);g=lambda a,b,c,r0,r1,r2:(lambda p:(lambda d:mix(mix(rgb(a),rgb(b),sm(r0,r1,d)[:,None]),rgb(c),sm(r1,r2,d)[:,None]))(far(p,C)))
    m.update(f1=bright(g(0x4A2E9A,0x9A6CF0,0x7CF8E4,.12,.36,.60),.50),f2=bright(g(0x7A54D0,0xC0A0FF,0xB8FFF2,.05,.18,.36),.55),bone=Mat(cloudy(0xF6EEDC,0xD2C4A6,4),shine=.4,rise=lambda p:.010*fbm(p[0]*8,p[1]*8,p[2]*8),edge=.6),sil=SILVER,soul=bright(0x7CFFE8,1.))
    def s(i):
        i=swept(i,.34);a=low(*plumes(i,C,9,16,170,.66,.46,.060,.0125,1.,.06,k=.92,bend=.10,point=.85));b=low(*plumes(i,C,8,28,176,.36,.27,.050,.0205,.97,.05,k=.92,bend=.06,point=.7))
        ar=armbone(i,ARM,[.026,.024,.022,.020,.012]);kn=low(*[i.egg((C[int(u*59)][0],C[int(u*59)][1],0),(.034,.034,.036)) for u in(.04,.50,.96)]);fg=low(*[i.horn([(x0,y0,0),(x0+dx*.5-dy*.05,y0+dy*.5+dx*.05,0),(x0+dx,y0+dy,0)],[.0165,.0130,.0070],7) for x0,y0,dx,dy in((.53,.34,.12,.24),(.52,.33,.24,.08),(.50,.31,.22,-.10))]);cl=i.horn([(.525,.350,0),(.520,.430,0),(.570,.490,0)],[.0190,.0140,.0012],8);sp=low(*[i.horn([(C[j][0],C[j][1]+.012,0),(C[j][0]-.014,C[j][1]+.062,0),(C[j][0]+.010,C[j][1]+.100,0)],[.0150,.0105,.0012],6) for j in(18,30,42)])
        return [(a,'f1'),(b,'f2'),(low(blend(ar,kn,.03),fg),'bone'),(low(cl,sp),'sil')]
    return s
# ================================================================ Ворон: вороньи крылья в латуни
@wing('voron',(-.03,-.56,-.44),(.98,1.00,.09),4000)
def voron(m):
    C=curve(ARM);g=lambda a,b,c,r0,r1,r2:(lambda p:(lambda d:mix(mix(rgb(a),rgb(b),sm(r0,r1,d)[:,None]),rgb(c),sm(r1,r2,d)[:,None]))(far(p,C)))
    m.update(f1=Mat(g(0x1C2850,0x34529A,0x7AB4F0,.14,.40,.62),shine=.7,edge=.6),f2=Mat(g(0x26386E,0x4A74C0,0x9ACBFF,.06,.20,.36),shine=.7,edge=.6),f3=Mat(g(0xC8862A,0xF0B840,0xFFE9A0,.02,.10,.20),shine=.6,edge=.6),gold=GOLD,am=gem(0xFFA826))
    def s(i):
        i=swept(i,.34);a,b,c=layers(i,C);ar=armbone(i,ARM,[.034,.036,.031,.026,.012]);o,g_=stud(At((i.p[0],i.p[1],abs(i.p[2]))),(.105,.055,.030),(0,0,1),.034);bn=low(*[i.egg((C[int(u*59)][0],C[int(u*59)][1],0),(.041,.041,.043)) for u in(.42,.72)]);cl=i.horn([(.520,.340,0),(.566,.372,0),(.578,.430,0)],[.020,.015,.0015],8)
        return [(a,'f1'),(b,'f2'),(c,'f3'),(low(ar,o,bn,cl),'gold'),(g_,'am')]
    return s
# ================================================================ Гром: кольцо грозы с барабанами
@wing('grom',(-.98,-.66,-.13),(.98,1.10,.11),6200,whole=True)
def grom(m):
    m.update(gold=GOLD,blue=enamel(0x3A86C8,0x1C4E8A),skin=Mat(lambda p:rgb(0xF6EAD0)*(np.ones(len(p[0]))[:,None]),shine=.35),bolt=bright(lambda p:mix(rgb(0x7CD8FF),rgb(0xF4FDFF),sm(.3,.7,noise(p[0]*3,p[1]*3,p[2]*3))[:,None]),.95),wood=pole_(),mark=bright(0x5CC8FF,.8))
    R0=.64;cy=.22
    def s(i):
        x,y=i.x,i.y-cy;a=np.arctan2(x,y);r=np.hypot(x,y);rg=(np.hypot(r-R0,i.z)-.0195-.0035*np.sin(a*46+np.arctan2(i.z,r-R0)))/K*.75;n=7;t=2*np.pi/n;b=(a+t/2)%t-t/2;cut_=np.pi-.42;far_=np.maximum(abs(a)-cut_,0)*R0/K
        q=At((r*np.sin(b)/K,(r*np.cos(b)-R0)/K,i.p[2]));D=tube(q.p,(0,0,0),.098/K,.052/K,2,.012/K);sk=tube(q.p,(0,0,0),.084/K,.060/K,2,.006/K);rm=low(ring(q.p,(0,0,.050/K),.098/K,.0135/K,2),ring(q.p,(0,0,-.050/K),.098/K,.0135/K,2));e=np.arctan2(q.x,q.y);st=(np.sqrt((q.x**2+q.y**2)+.104**2-2*np.hypot(q.x,q.y)*.104*np.cos((e+np.pi/6)%(np.pi/3)-np.pi/6)+i.z**2)-.0125)/K*.9
        mk=np.maximum(abs(np.hypot(q.x,q.y)-.044)-.0065,abs(abs(i.z)-.060)-.0035)/K*.9;mk=low(mk,np.maximum(np.hypot(q.x,q.y)-.017,abs(abs(i.z)-.060)-.0040)/K*.9)
        h=(a%t)-t/2;p=At((r*np.sin(h)/K,(r*np.cos(h)-R0)/K,i.p[2]));Z=[(0,.030),(.036,.100),(-.026,.118),(.012,.240)];w=[.0,.0];B=[]
        for (x0,y0),(x1,y1),w0,w1 in((( .000,.030),(.030,.108),.0150,.0215),((.030,.108),(-.030,.128),.0215,.0190),((-.030,.128),(.006,.262),.0205,.0012)): B.append(rod(p.p,(x0/K,y0/K,0),(x1/K,y1/K,0),w0/K,w1/K))
        lim=(abs(a)-cut_)*R0/K;bo=low(*B);end=low(*[i.horn([(sx*R0*np.sin(cut_),cy+R0*np.cos(cut_),0),(sx*R0*np.sin(cut_+.12),cy+R0*np.cos(cut_+.12)-.02,0),(sx*R0*np.sin(cut_+.16)*.9,cy+R0*np.cos(cut_+.12)-.09,0)],[.026,.020,.0015],7) for sx in(1,-1)]);kp=abs(a)<cut_-.30;big=9.
        return [(low(np.maximum(rg,lim),np.where(kp,low(rm,st),big),end),'gold'),(np.where(kp,D,big),'blue'),(np.where(kp,sk,big),'skin'),(np.where(kp,mk,big),'mark'),(np.where(abs(a)<cut_-.05,bo,big),'bolt')]
    return s
def pole_():
    from weapons import pole
    return pole(0x8A5C38,0x4A2E1C)
# ================================================================ Яра: солнечный диск
@wing('yara',(-.92,-.68,-.09),(.92,1.16,.09),6000,whole=True)
def yara(m):
    cy=.24;rr=lambda p:np.hypot(p[0]*K,p[1]*K-cy)
    m.update(gold=GOLD,tq=gem(0x22D8C4),ray=Mat(lambda p:mix(rgb(0xFFC23A),rgb(0xFFF0B0),sm(.46,.80,rr(p))[:,None]),metal=True,rise=hammered(.5),rough=.2),orange=bright(lambda p:mix(rgb(0xFFB02E),rgb(0xFF5A1E),sm(.40,.66,rr(p))[:,None]),.55),blue=enamel(0x1E9A90,0x0C5A58))
    def s(i):
        x,y=i.x,i.y-cy;a=np.arctan2(x,y);r=np.hypot(x,y);bd=np.maximum(abs(r-.355)-.034,abs(i.z)-.0175)/K*.9;rm=low((np.hypot(r-.318,i.z)-.0165)/K*.9,(np.hypot(r-.394,i.z)-.0185)/K*.9)
        def wedge(n,ph): t=2*np.pi/n;b=(a-ph+t/2)%t-t/2;return At((r*np.sin(b)/K,r*np.cos(b)/K,i.p[2]))
        def ray(q,r0,r1,w,th): u=np.clip((q.y-r0)/(r1-r0),0,1);W=w*(.72+1.1*u*(1-u))*(1-u**2.2);return np.maximum(np.maximum(abs(q.x)-W,abs(i.z)-np.maximum(th*(1-abs(q.x)/np.maximum(W,.003)),.0012)),np.maximum(r0-q.y,q.y-r1))/K*.62
        L=ray(wedge(8,0),.385,.860,.066,.026);S=ray(wedge(8,np.pi/8),.385,.700,.056,.022);t=np.pi/8;b=(a-np.pi/16+t/2)%t-t/2;q=At((r*np.sin(b+.10*np.sin((r-.4)*16))/K,r*np.cos(b)/K,i.p[2]));F=ray(q,.385,.600,.030,.017)
        z=At((i.p[0],i.p[1],abs(i.p[2])));g8=wedge(8,0);g8=At((g8.p[0],g8.p[1],abs(i.p[2])));p1,g1=stud(g8,(0,.356,.016),(0,0,1),.0245);h=wedge(8,np.pi/8);dm=h.egg((0,.356,0),(.0145,.0245,.0260))
        return [(low(L,S),'ray'),(F,'orange'),(bd,'blue'),(low(rm,p1),'gold'),(low(g1,dm),'tq')]
    return s
# ================================================================ Зола: обруч вулкана
@wing('zola',(-.86,-.62,-.10),(.86,1.16,.10),6000,whole=True)
def zola(m):
    cy=.24;R0=.44;rr=lambda p:np.hypot(p[0]*K,p[1]*K-cy)
    m.update(iron=Mat(cloudy(0x4E444E,0x2E262E,3),metal=True,rise=hammered(2.),rough=.35),hot=bright(lambda p:mix(rgb(0xFF7A1E),rgb(0xFFD860),noise(p[0]*4,p[1]*4,p[2]*4)[:,None]),.9),fire=bright(lambda p:mix(mix(rgb(0xFFF4C0),rgb(0xFFB62C),sm(.50,.60,rr(p))[:,None]),rgb(0xF2500E),sm(.60,.80,rr(p))[:,None]),.92),gold=Mat(0xE8812E,metal=True,rise=hammered(.5),rough=.2),obs=Mat(cloudy(0x3A3040,0x16121A,3),shine=1.,edge=1.2))
    def s(i):
        x,y=i.x,i.y-cy;a=np.arctan2(x,y);r=np.hypot(x,y);p=i.p;rg=(np.sqrt(((r-R0)/1.25)**2+i.z**2)-.0330)/K*.8;w=.35*fbm(p[0]*3,p[1]*3,p[2]*3,2);ck=np.maximum(rg-.008,abs(fbm(p[0]*2.2+w,p[1]*2.2,p[2]*2.2+w,2)-.5)*.42-.011);rm=low((np.hypot(r-R0+.040,i.z)-.0130)/K,(np.hypot(r-R0-.040,i.z)-.0130)/K)
        n=12;t=2*np.pi/n;k=np.floor((a+t/2)/t);b=(a+t/2)%t-t/2;L=np.where(k%2==0,1.,.72);q=At((r*np.sin(b)/K,(r*np.cos(b)-R0)/K/L,i.p[2]));f=tongue(q,(0,.020,0),(0,1,0),.335,.050,1,.62)*.72;h=(a%t)-t/2;c=At((r*np.sin(h)/K,(r*np.cos(h)-R0)/K,i.p[2]));o=c.crystal((0,.010,0),(0,.150,0),.0290,5,.6,.4,.2)
        g6=np.pi/3;e=(a+g6/2)%g6-g6/2;cl=At((r*np.sin(e)/K,(r*np.cos(e)-R0)/K,i.p[2]));bk=np.maximum(np.maximum(abs(cl.x)-.0270,abs(np.sqrt((cl.y/1.25)**2+i.z**2)-.0370)-.0060),0*x-9)/K*.8;return [(rg,'iron'),(ck,'hot'),(low(rm,bk),'gold'),(f,'fire'),(o,'obs')]
    return s
# ================================================================ Вихрь: кольца ветра
@wing('vikhr',(-.98,-.46,-.12),(.98,1.16,.12),6200,whole=True)
def vikhr(m):
    m.update(gold=GOLD,steel=Mat(0xD6E6F8,metal=True,rise=hammered(.5),rough=.18),wind=bright(lambda p:mix(rgb(0x3FA8F0),rgb(0xEAF9FF),fbm(p[0]*1.5,p[1]*1.5,p[2]*1.5,2)[:,None]),.50),gem=gem(0x46B0FF),cream=Mat(cloudy(0xF6EAD0,0xDCC9A0,4),shine=.4))
    def coil(c,R,t0,turns,r,sq=.80,n=12): t=np.linspace(0,1,n);a=t0+t*turns*2*np.pi;q=R*(1-sq*t);return [(c[0]+q[k]*np.sin(a[k]),c[1]+q[k]*np.cos(a[k]),.012*np.cos(3*t[k])) for k in range(n)],[r*np.sin(np.pi*min(.98,.10+u*.88))**.7*(1-.35*u)+.0012 for u in t]
    W=[(coil((.330,.060),.400,3.35,-1.55,.0440,.80,16),'wind'),(coil((.420,.420),.250,2.9,-1.45,.0320,.78,16),'cream'),(coil((.170,.500),.200,2.7,-1.40,.0300,.78,16),'wind')]
    def s(i):
        q=At((abs(i.p[0]),i.p[1],i.p[2]));o={'wind':[],'cream':[]}
        for (P,R),n in W: o[n].append(q.horn(P,R,38))
        G=[];S=[];M_=[]
        for c,k in(((0,.800),1.),((.700,.330),.88)):
            j=At((((q.x-c[0])/k)/K,((q.y-c[1])/k)/K,i.p[2]/k));r=np.hypot(j.x,j.y);a=np.arctan2(j.x,j.y);G.append(low((np.sqrt(((r-.158)/1.35)**2+j.z**2)-.0165)/K*.85,(np.hypot(r-.186,j.z)-.0085)/K)*k);t=np.pi/3;b=(a+t/2)%t-t/2;p=At((r*np.sin(b)/K,r*np.cos(b)/K,j.p[2]*1.7));S.append(p.horn([(-.018,.182,0),(-.004,.235,0),(.036,.275,0),(.090,.292,0)],[.0260,.0240,.0165,.0012],8)*.62*k);t=2*np.pi/3;b=(a+t/2)%t-t/2;p=At((r*np.sin(b)/K,r*np.cos(b)/K,abs(j.p[2])));M_.append(p.egg((0,.160,.012),(.0175,.0175,.0140))*k)
        return [(low(*o['wind']),'wind'),(low(*o['cream']),'cream'),(low(*G),'gold'),(low(*S),'steel'),(low(*M_),'gem')]
    return s
if __name__=='__main__':
    # wings.py ПАПКА [герои]: крылья отдельно, для view.js (env/arm_wing_ГЕРОЙ)
    import sys,os,time,props,gear
    from make_heroes import hrig,human
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T
    def job(n):
        t=time.time();H=hrig(human()[1])
        try:
            from hero_defs import M
            L=make(H,n);k=sum(len(m.f) for m in L)
            m=M.join(L);m.v=m.v-np.array([0,.55,0]);gear.static(m,f'arm_{n}')
            return n,k,round(time.time()-t,1),*forge.cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-900:]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[2:] or list(WINGS)): print(*r)
