"""Венцы героев за четвёртую звезду, отлитые по формулам: рога, перья, языки пламени, нимбы.
Оси чертежа как в crowns.py: x вбок, y рост героя в метрах, z вперёд. Новая вещь: функция под @regal(герой, границы, треугольники)."""
import numpy as np,forge,crowns
from kiln import *
from crowns import bright,hornmat,K,low,SILVER,P_
from weapons import At,fire_mat,tongue,stud,feather_mat,bark
from wings import quill,far
class Hd(At):
    P=staticmethod(P_);Y0=crowns.Y0
    def turned_(s,c,e1,e2,e3): q=(s.x-c[0],s.y-c[1],s.z-c[2]);return At(tuple(sum(q[k]*e[k] for k in range(3))/K for e in(e1,e2,e3)))
    def lean(s,k,y0): return Hd((s.p[0],s.p[1],s.p[2]+k*np.maximum(s.y-y0,0)/K))
    def two(s): return Hd((abs(s.p[0]),s.p[1],s.p[2]))
REGALIA={}
def regal(name,lo,hi,tris,**kw):
    def put(f): REGALIA[name]=(f,lo,hi,tris,kw);return f
    return put
def make(H,name):
    f,lo,hi,tris,kw=REGALIA[name];m={};g=f(m)
    return [forge.cast(H,kw.get('bone','Head'),lambda p:g(Hd(p)),m,(np.eye(3)*K,np.array([0,crowns.Y0,0])),P_(lo),P_(hi),tris,kw.get('cell',.0165),kw.get('colour',.03),relief=kw.get('relief',()),up=(0,1,0),**{k:v for k,v in kw.items() if k not in('cell','colour','relief','bone')})]
def lick(y0,y1): return fire_mat(y0-crowns.Y0,y1-crowns.Y0)
def grad(f,a,b,c,r0,r1,r2,lit=0.):
    """цвет меняется с расстоянием f(p) в метрах"""
    k=lambda p:(lambda d:mix(mix(rgb(a),rgb(b),sm(r0,r1,d)[:,None]),rgb(c),sm(r1,r2,d)[:,None]))(f(p));m=bright(k,lit) if lit else Mat(k,shine=.6,edge=.5);return m
# ================================================================ Искра: огненный ворот
@regal('iskra',(-.52,1.40,-.44),(.52,1.96,.13),4200,bone='Chest',cell=.021)
def iskra(m):
    m.update(gold=GOLD,fire=lick(1.47,1.86),gem=gem(0xFF7A1E),blue=Mat(0x2F56C8,metal=True,rise=hammered(.6),rough=.2))
    T=[(.30,.385,.050),(.82,.350,.048),(1.28,.275,.042),(1.70,.190,.034)]
    def s(i):
        q=i.two();t=np.linspace(0,2.05,9);tc=q.horn([(np.sin(a)*.160,1.462-.012*a,-np.cos(a)*.115-.030) for a in t],[.024,.024,.024,.023,.022,.021,.020,.018,.016],20);e=(np.sin(2.05)*.160,1.462-.012*2.05,-np.cos(2.05)*.115-.030);kn=q.egg(e,(.027,.027,.027));rg=low(*[q.egg((np.sin(a)*.160,1.462-.012*a,-np.cos(a)*.115-.030),(.030,.030,.030)) for a,_,_ in T])
        f=low(*[tongue(q,(np.sin(a)*.160,1.478,-np.cos(a)*.115-.036),(np.sin(a)*.80,1,-np.cos(a)*.55),h,w,(-1)**k,.8) for k,(a,h,w) in enumerate(T)]);g=low(*[q.egg((np.sin(a)*.176,1.455,-np.cos(a)*.131-.030),(.0165,.0165,.0165)) for a in(1.05,1.50,1.86)])
        return [(low(tc,kn,rg),'gold'),(f,'fire'),(g,'gem')]
    return s
# ================================================================ Лиса: оленьи рога с листвой
@regal('lisa',(-.22,1.66,-.12),(.22,2.27,.24),4400)
def lisa(m):
    m.update(wood=bark(0xB07C48,0x6A4426),gold=GOLD,gem=gem(0x9CFF6A),leaf=Mat(cloudy(0xCDEB78,0x7CC048,5),shine=.35,edge=.7),l1=Mat(cloudy(0x84C95A,0x3E8A3C,5),shine=.35,edge=.6))
    def s(i):
        # рога тонкие и растут между ушами: капюшон с лисьими ушами должен остаться виден
        q=i.two();an=low(q.horn([(.038,1.895,.020),(.050,1.975,-.010),(.078,2.060,-.030),(.092,2.150,-.036),(.078,2.235,-.030)],[.0180,.0155,.0125,.0085,.0012],16),q.horn([(.047,1.962,-.005),(.026,2.015,.030),(.030,2.075,.046)],[.0110,.0078,.0012],8),q.horn([(.072,2.045,-.028),(.128,2.110,-.016),(.160,2.190,-.010)],[.0112,.0082,.0012],8),q.horn([(.091,2.135,-.036),(.124,2.180,-.052),(.134,2.230,-.060)],[.0082,.0062,.0012],6))
        cu=q.rod((.037,1.890,.022),(.041,1.918,.012),.0240)
        # венок из листьев лежит по краю капюшона, в середине золотая застёжка с камнем
        import vixen;G_,N_,_=vixen.cloth();R_=G_[:,2];M_=N_[:,2]
        ed=lambda t,o=0.:np.array([np.interp(1-.40*t,np.linspace(0,1,len(R_)),(R_+M_*(o+.004))[:,k]) for k in range(3)])
        z=stud(i,tuple(ed(0,.006)+[0,.012,0]),(0,.45,1),.0270);cr=i.crystal(tuple(ed(0,.004)+[0,.030,0]),tuple(ed(0,-.016)+[0,.092,0]),.0150,6,.6,.2,.1)
        L=[];tn=np.linspace(.16,1.42,8)
        for n,t in enumerate(tn): a=ed(t,.002);b=ed(t+.10,.002);d=(b-a)/np.linalg.norm(b-a);nr=a-[0,1.738,-.006];nr/=np.linalg.norm(nr);sd=np.cross(nr,d)*(1 if n%2 else -1);L.append((a,d+.55*sd+.16*nr,nr,.074-.016*abs(n-2.5)/5))
        tw=[((.160,2.186,-.010),(.7,.8,.4),(-.2,.5,1),.060),((.030,2.072,.046),(-.5,.9,.4),(-.2,.5,1),.052),((.080,2.222,-.030),(-.6,.8,.3),(-.2,.5,1),.056)]
        lv=[low(*[q.leaf(tuple(c),tuple(d),tuple(u),l,.0235 if m<8 else .020,.35) for m,(c,d,u,l) in enumerate(L+tw) if m%2==k]) for k in(0,1)]
        return [(an,'wood'),(low(cu,z[0]),'gold'),(low(z[1],cr),'gem'),(lv[0],'leaf'),(lv[1],'l1')]
    return s
# ================================================================ Вереск: месяц над шляпой и подвески
@regal('veresk',(-.36,1.57,-.34),(.36,2.24,.20),3400,cell=.021)
def veresk(m):
    m.update(gold=GOLD,mint=gem(0x5CF5B0),lil=gem(0xC47CF8))
    A=[(1.15,0),(1.85,1),(2.55,0)]
    def s(i):
        i=i.up(.030)          # вместе со шляпой
        q=i.two();t=np.linspace(-2.25,2.25,15);mo=i.horn([(np.sin(a)*.215,2.045-np.cos(a)*.202,-.030+np.cos(a)*.073) for a in t],[max(.0015,.0330*np.cos(a/2.25*np.pi/2)**.8) for a in t],34)
        o=[];M_=[];Li=[]
        for a,k in A:
            x,z=np.sin(a)*.295,np.cos(a)*.295;o+=[q.rod((x,1.772,z),(x,1.728,z),.0050),q.egg((x,1.722,z),(.0165,.0110,.0165)),q.egg((x,1.768,z),(.0105,.0105,.0105))];(Li if k else M_).append(q.crystal((x,1.722,z),(x,1.622,z),.0235,6,.62,a,.0))
        z=stud(i,(0,1.862,.162),(0,.25,1),.0350);cr=i.crystal((0,1.890,.160),(0,1.985,.150),.0210,6,.6,.2,.1);pe=low(*[q.crystal((np.sin(a)*.215,2.045-np.cos(a)*.202+.0,-.030+np.cos(a)*.073),(np.sin(a)*.250,2.045-np.cos(a)*.240,-.030+np.cos(a)*.080),.0130,5,.6,.1,.1) for a in(.85,1.35)])
        return [(low(mo,z[0],*o),'gold'),(low(z[1],cr,pe,*M_),'mint'),(low(*Li),'lil')]
    return s
# ================================================================ Гром: крылья на шлеме
@regal('grom',(-.44,1.72,-.40),(.44,2.24,.22),4000,cell=.021)
def grom(m):
    m.update(f1=grad(lambda p:np.hypot(np.hypot(abs(p[0])*K-.150,p[1]*K-.050),p[2]*K+.01),0xD88414,0xFFB92E,0xFFEBAE,.05,.20,.36),f2=grad(lambda p:np.hypot(np.hypot(abs(p[0])*K-.150,p[1]*K-.050),p[2]*K+.01),0xFFC040,0xFFDE86,0xFFFFFF,.03,.10,.20),gold=GOLD,ice=bright(lambda p:mix(rgb(0x4AB8FF),rgb(0xE8FAFF),sm(.3,.7,fbm(p[0]*4,p[1]*4,p[2]*4,2))[:,None]),.55),gem=gem(0x46B0FF))
    def s(i):
        q=i.two();e1=np.array([.50,0,-.866]);e3=np.array([.866,0,.50]);j=q.turned_((.150,1.790,-.012),e1,(0,1,0),e3)
        a=low(*[quill(j,(.010+.004*k,.010-.004*k),4+21*k,(.36,.36,.33,.28,.22)[k],.046,.0125,.25,.16,0,.05) for k in range(5)]);b=low(*[quill(j,(.006,.006),12+24*k,(.19,.19,.17,.14)[k],.038,.0200,.2,.16) for k in range(4)])
        d=q.turned_((.150,1.790,-.012),(0,0,1),(0,1,0),e3);ds=np.maximum(np.hypot(d.x,d.y)-.050,abs(d.z)-.026)/K*.9;rm=(np.hypot(np.hypot(d.x,d.y)-.050,abs(d.z)-.022)-.0085)/K*.9;gm=d.egg((0,0,.024),(.028,.028,.016));cr=i.crystal((0,1.905,.060),(0,2.080,.035),.0360,6,.5,.2,.2);cl=i.fold(1).__class__ and low(*[i.horn([(sx*.040,1.905,.060+sz),(sx*.055,1.950,.055+sz*1.4),(sx*.036,1.995,.048+sz)],[.0130,.0105,.0012],6) for sx,sz in((1,.030),(-1,.030),(1,-.034),(-1,-.034))]);ba=i.egg((0,1.905,.058),(.052,.018,.050))
        return [(a,'f1'),(b,'f2'),(low(ds,rm,cl,ba),'gold'),(gm,'gem'),(cr,'ice')]
    return s
# ================================================================ Клык: гребень и бивни
@regal('klyk',(-.27,1.72,-.42),(.27,2.14,.22),4000)
def klyk(m):
    m.update(crest=Mat(lambda p:mix(mix(rgb(0x2A1A1E),rgb(0xA8202C),sm(1.86,1.96,p[1]*K+crowns.Y0-.10*np.clip(-(p[2]*K),0,1))[:,None]),rgb(0xFF6A4A),sm(1.97,2.05,p[1]*K+crowns.Y0+.30*np.clip(-(p[2]*K),0,1))[:,None])*(.75+.5*fbm(p[0]*20,p[1]*5,p[2]*20,2))[:,None],shine=.35),red=Mat(cloudy(0xB02A30,0x6A1018,3),shine=.45,rise=lambda p:.02*fbm(p[0]*7,p[1]*7,p[2]*7,3)),bone=hornmat(0xB08C58,0xF0E0B8,0xFFFBEE,lambda p:p[1],.0,.9),gold=GOLD,eye=gem(0xFF4A3A))
    def s(i):
        q=i.two();C=[]
        for u in np.linspace(0,1,8):
            y,z=1.835-.10*u*u,.085-.23*u;C.append(Hd((i.p[0]*1.55,i.p[1],i.p[2])).horn([(0,y-.01,z),(.0,y+.115-.0*u,z-.020-.05*u),(0,y+.215-.07*u,z-.080-.10*u)],[.0400,.0340,.0015],8)*.72)
        cr=C[0]
        for c in C[1:]: cr=blend(cr,c,.03)
        bd=i.band(1.768,.0170,.1290,.0095,1.07,-.002);kn=low(*[i.egg((np.sin(a)*.139,1.768,np.cos(a)*.146-.002),(.0120,.0120,.0100)) for a in(.62,-.62,1.05,-1.05)]);tu=q.horn([(.118,1.775,.052),(.175,1.795,.105),(.205,1.860,.138),(.185,1.950,.140)],[.0290,.0290,.0195,.0014],13);t2=q.horn([(.128,1.775,.005),(.195,1.795,.030),(.230,1.850,.044),(.222,1.910,.040)],[.0220,.0215,.0145,.0012],10);c=low(q.rod((.112,1.773,.046),(.136,1.780,.068),.0350,.0340),q.rod((.120,1.773,.003),(.148,1.780,.012),.0275,.0270));z=stud(i,(0,1.776,.150),(0,.1,1),.0270)
        return [(cr,'crest'),(bd,'red'),(low(tu,t2),'bone'),(low(c,kn,z[0]),'gold'),(z[1],'eye')]
    return s
# ================================================================ Север: корона ледника
@regal('sever',(-.30,1.75,-.26),(.30,2.20,.28),3200)
def sever(m):
    m.update(ice=ice(0x2A86C8,0x9CE4FA,0xF8FFFF),deep=ice(0x1450A0,0x3AA0F0,0xC8F2FF),rime=Mat(cloudy(0xFFFFFF,0xD0ECFA,5),shine=.4));m['ice'].lit=.42
    G=[(k-4,(.330,.270,.235,.200,.170)[abs(k-4)],.0290-.0022*abs(k-4)) for k in range(9)]
    def s(i):
        A=[];B=[]
        for n,h,r in G:
            q=n*.50;c=np.array([np.sin(q)*.134,1.800,np.cos(q)*.143-.004]);d=np.array([np.sin(q)*.30,1,np.cos(q)*.22]);d/=np.linalg.norm(d);A.append(i.crystal(c,c+d*h,r,6,.45,q,.18));q+=.25
            if n<4: c=np.array([np.sin(q)*.140,1.798,np.cos(q)*.149-.004]);d=np.array([np.sin(q)*.48,1,np.cos(q)*.40]);d/=np.linalg.norm(d);B.append(i.crystal(c,c+d*h*.45,r*.62,5,.5,q,.2))
        nz=(.010*fbm(i.p[0]*8,i.p[1]*8,i.p[2]*8,2)-.005)/K*1.4;rm=i.band(1.802,.0130,.1370,.0120,1.07,-.002)-nz;g=i.crystal((0,1.775,.158),(0,1.870,.172),.0330,6,.5,0,-.3);return [(low(*A),'ice'),(low(g,*B),'deep'),(rm,'rime')]
    return s
# ================================================================ Яра: корона из перьев
@regal('yara',(-.56,1.74,-.24),(.56,2.40,.20),4800,cell=.021)
def yara(m):
    r=lambda p:np.hypot(p[0]*K,p[1]*K-.06);m.update(f1=grad(r,0x0E8078,0x2AD0BC,0xD8FFF0,.16,.34,.52),f2=grad(r,0xE0481A,0xFF8A2E,0xFFE08A,.16,.34,.52),f3=grad(r,0xF0DCA8,0xFFF6DC,0xFFFFFF,.16,.34,.50),gold=GOLD,tq=gem(0x22D8C4),s1=grad(r,0xFFB02E,0xFFD45A,0xFFF0B0,.10,.18,.26))
    def s(i):
        j=i.lean(.20,1.80);j=Hd((j.p[0],j.p[1],j.p[2]+.050/K));F={'f1':[],'f2':[],'f3':[]};E1=[];E2=[]
        for k in range(9):
            a=(k-4)*20.5;L=.455-.026*abs(k-4);w=np.radians(a);c=(np.sin(w)*.105,1.800+.045*np.cos(w));F[('f1','f2','f3')[abs(k-4)%3]].append(quill(j,c,a,L,.056,.0135,.10,.16,.004*(-1)**k));e=(c[0]+np.sin(w)*L*.74,c[1]+np.cos(w)*L*.74);E1.append(j.egg((e[0],e[1],0),(.0290,.0290,.0270)));E2.append(j.egg((e[0],e[1],0),(.0190,.0190,.0350)))
        S=low(*[quill(j,(np.sin(np.radians(a))*.10,1.800+.045*np.cos(np.radians(a))),a,.200,.036,.0215,.25,.16) for a in np.linspace(-78,78,10)])
        bd=i.band(1.800,.0150,.1320,.0100,1.06,-.003);lp=low(i.band(1.817,.0045,.1320,.0130,1.06,-.003),i.band(1.783,.0045,.1320,.0130,1.06,-.003));z=stud(i,(0,1.804,.150),(0,.1,1),.0420);bs=low(*[i.egg((np.sin(a)*.144,1.800,np.cos(a)*.1525-.003),(.0105,.0105,.0105)) for a in np.arange(-2.4,2.5,.4) if abs(a)>.3])
        return [(low(*F[k]),k) for k in F]+[(S,'s1'),(low(bd,lp,z[0],*E1),'gold'),(low(z[1],bs,*E2),'tq')]
    return s
# ================================================================ Вихрь: султан из перьев
@regal('vikhr',(-.36,1.72,-.36),(.36,2.44,.22),3800,cell=.021)
def vikhr(m):
    r=lambda p:np.hypot(p[0]*K,p[1]*K-.10);m.update(f1=grad(r,0x2A56C8,0x5AB8FF,0xF0FBFF,.06,.24,.44),f3=grad(r,0xD8E4F8,0xFFFFFF,0xBFE6FF,.06,.24,.46),gold=GOLD,gem=gem(0x46B0FF),cream=Mat(cloudy(0xF6EAD0,0xDCC9A0,4),shine=.4))
    def s(i):
        j=i.lean(.42,1.83);j=Hd((j.p[0],j.p[1],j.p[2]-.105/K));P=[(0,.505,.066,0.),(-26,.430,.058,-.10),(26,.430,.058,.10),(-52,.330,.048,-.18),(52,.330,.048,.18)];Q=[quill(j,(np.sin(np.radians(a))*.020,1.845),a,L,w,.0140,.12,.12,.010*(k%2),b) for k,(a,L,w,b) in enumerate(P)]
        z=stud(i,(0,1.842,.140),(0,.15,1),.0450);cr=i.crystal((0,1.880,.146),(0,1.975,.150),.0230,6,.6,.2,.1);t=np.linspace(-2.4,2.4,13);ch=i.horn([(np.sin(a)*.166,1.800-.020*np.cos(a*2)*0+.018*np.cos(a*3),np.cos(a)*.168-.004) for a in t],[.0105]*13,30);bs=low(*[i.egg((np.sin(a)*.166,1.800+.018*np.cos(a*3),np.cos(a)*.168-.004),(.0185,.0185,.0185)) for a in(-1.05,1.05,-2.1,2.1)])
        return [(low(Q[1],Q[2]),'f1'),(low(Q[0],Q[3],Q[4]),'f3'),(low(z[0],ch),'gold'),(low(z[1],cr,bs),'gem')]
    return s
# ================================================================ Зола: венец пожара
@regal('zola',(-.34,1.75,-.34),(.34,2.26,.34),4200,cell=.021)
def zola(m):
    m.update(fire=lick(1.80,2.18),gold=Mat(0xF09A3A,metal=True,rise=hammered(.5),rough=.2),gem=gem(0xFF6A1E),iron=Mat(cloudy(0x4E444E,0x2E262E,3),metal=True,rise=hammered(2.),rough=.35))
    def s(i):
        F=[];C=[]
        for k in range(9):
            q=(k-4)*.62;h=(.375,.315,.285,.250,.230)[abs(k-4)];F.append(tongue(i,(np.sin(q)*.136,1.800,np.cos(q)*.146-.004),(np.sin(q)*.34,1,np.cos(q)*.30),h,.046,(-1)**k,.8));e=q+.31
            if k<8: C.append(i.crystal((np.sin(e)*.142,1.795,np.cos(e)*.152-.004),(np.sin(e)*.180,1.880,np.cos(e)*.190-.004),.0175,4,.7,e,.1))
        bd=i.band(1.786,.0195,.1385,.0095,1.07,-.004);lp=low(i.band(1.807,.0055,.1385,.0135,1.07,-.004),i.band(1.765,.0055,.1385,.0135,1.07,-.004));z=stud(i,(0,1.792,.162),(0,.1,1),.0390);return [(low(*F),'fire'),(low(lp,z[0],*C),'gold'),(bd,'iron'),(z[1],'gem')]
    return s
# ================================================================ Булат: золотые рога и огненный гребень
@regal('bulat',(-.42,1.72,-.38),(.42,2.36,.24),4400,cell=.021)
def bulat(m):
    m.update(gold=GOLD,horn=hornmat(0x5A2A20,0xE09A3A,0xFFF0B8,lambda p:p[1],.45,2.2),fire=lick(1.86,2.18),gem=gem(0xFFA02E))
    def s(i):
        q=i.two();h=q.horn([(.085,1.860,.040),(.160,1.985,.050),(.185,2.120,.000),(.150,2.235,-.070),(.135,2.320,-.080)],[.0480,.0440,.0330,.0180,.0016],18);h2=q.horn([(.135,1.775,.0),(.240,1.795,-.010),(.310,1.870,.0),(.325,1.960,.022),(.310,2.030,.035)],[.0360,.0350,.0260,.0140,.0014],15);c=low(q.rod((.090,1.866,.041),(.110,1.904,.045),.0560,.0545),q.rod((.112,1.908,.045),(.117,1.918,.046),.0590,.0585),q.rod((.150,1.777,-.002),(.182,1.783,-.004),.0435,.0425),q.rod((.184,1.783,-.004),(.193,1.785,-.004),.0460,.0455))
        f=low(*[tongue(i,(0,1.890-.09*u*u,.050-.215*u),(0,1,-.50-.45*u),.300-.09*u,.045,(-1)**k,.8) for k,u in enumerate(np.linspace(0,1,5))]);z=stud(i,(0,1.874,.116),(0,.55,1),.0310);t=q.horn([(.026,1.888,.108),(.070,1.926,.098),(.094,1.982,.082)],[.0125,.0100,.0012],7);return [(low(h,h2),'horn'),(low(c,z[0],t),'gold'),(f,'fire'),(z[1],'gem')]
    return s
# ================================================================ Мара: расколотый нимб
@regal('mara',(-.42,1.72,-.17),(.42,2.40,-.0),4000,cell=.021)
def mara(m):
    m.update(sil=SILVER,soul=bright(0x7CFFE8,1.),am=ice(0x4A2E9A,0xA47CF4,0xE8FFFA),bone=Mat(cloudy(0xF6EEDC,0xD2C4A6,4),shine=.4))
    def s(i):
        cy=1.90;zc=-.078;x,y,z=i.x,i.y-cy,i.z-zc;a=np.arctan2(x,y);r=np.hypot(x,y);w=np.clip(np.cos(np.clip(a/2.05,-1,1)*np.pi/2),0,1)**.55;rg=np.maximum((np.sqrt(((r-.235)/1.35)**2+z*z)-(.0030+.0175*w))/K*.8,(abs(a)-2.05)*.235/K);rd=(np.sqrt((r-.262)**2+(abs(z)-0)**2)-.0060)/K;rd=np.maximum(rd,(abs(a)-1.75)*.26/K);so=np.maximum((np.hypot(r-.183,z)-(.0015+.0080*w))/K*.9,(abs(a)-1.95)*.18/K)
        B=[];C=[]
        for k in range(7): t=(k-3)*.46;d=np.array([np.sin(t),np.cos(t),-.10]);L=.215-.026*abs(k-3);c=np.array([0,cy,zc])+d*.250;(C if k%2 else B).append(i.crystal(c,c+d*L,.0300,4,.80,.785,.0,.62))
        kn=low(*[i.egg((np.sin(t)*.238,cy+np.cos(t)*.238,zc),(.0235,.0235,.0255)) for t in(np.arange(7)-3)*.46]);sp=low(*[i.horn([(np.sin(t)*.215,cy+np.cos(t)*.215,zc),(np.sin(t)*.175,cy+np.cos(t)*.175,zc+.004),(np.sin(t*1.05)*.140,cy+np.cos(t*1.05)*.140,zc)],[.0120,.0085,.0012],5) for t in(np.arange(6)-2.5)*.46])
        return [(low(rg,rd,sp,*B),'sil'),(so,'soul'),(low(*C),'am'),(kn,'bone')]
    return s
# ================================================================ Ворон: веер за треуголкой
@regal('voron',(-.52,1.78,-.34),(.52,2.34,.20),4400,cell=.021)
def voron(m):
    r=lambda p:np.hypot(p[0]*K,p[1]*K-.105);m.update(f1=grad(r,0x1C2850,0x3A5AA8,0x8CC4F8,.14,.30,.46),f2=grad(r,0xA86A1E,0xF0B840,0xFFF0B8,.14,.30,.46),gold=GOLD,am=gem(0xFFA826))
    def s(i):
        j=i.lean(.30,1.84);j=Hd((j.p[0],j.p[1],j.p[2]+.125/K));A=[];B=[];E1=[];E2=[]
        for k in range(9):
            a=(k-4)*19.;w=np.radians(a);L=.400-.022*abs(k-4);c=(np.sin(w)*.070,1.845+.045*np.cos(w));(A if k%2==0 else B).append(quill(j,c,a,L,.054,.0135,.10,.16,.004*(-1)**k));e=(c[0]+np.sin(w)*L*.76,c[1]+np.cos(w)*L*.76);E1.append(j.egg((e[0],e[1],0),(.0270,.0270,.0270)));E2.append(j.egg((e[0],e[1],0),(.0175,.0175,.0350)))
        S=low(*[quill(j,(np.sin(np.radians(a))*.06,1.845+.045*np.cos(np.radians(a))),a,.185,.034,.0215,.2,.16) for a in np.linspace(-72,72,9)]);z=stud(i,(0,1.862,.165),(0,.45,1),.0370)
        return [(low(*A),'f1'),(low(S,*B),'f2'),(low(z[0],*E1),'gold'),(low(z[1],*E2),'am')]
    return s
if __name__=='__main__':
    import sys,time
    from make_heroes import hrig,human
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    def job(n):
        t=time.time();H=hrig(human()[1])
        try: L=make(H,n);return n,sum(len(m.f) for m in L),round(time.time()-t,1),*forge.cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-700:]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[1:] or list(REGALIA)): print(*r)
