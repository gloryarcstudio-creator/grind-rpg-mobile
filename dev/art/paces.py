"""Свои шаг, бег и повадки четвероногих. У всех зверей были два чужих бега: волчий и олений. Здесь каждый вид движется сам:
медведь переваливается, кабан семенит, ящер извивается, заяц прыгает, верблюд идёт иноходью, баран несётся рогами вперёд.
Лапы ставятся по точкам на земле (ik), тело качается по фазам шага. Дописывает клипы в готовые файлы, поэтому
запускается последним: после moves.py и naps.py. Повторный запуск заменяет дописанное.
Запуск: OUT=ПАПКА python paces.py [имена]"""
import sys
from moves import *
pi=np.pi;X=lambda a:R.from_euler('x',a,degrees=True)
def E(x=0,y=0,z=0): return R.from_euler('yxz',[y,x,z],degrees=True)
LEGS=dict(FL=('.L',0),FR=('.R',0),BL=('.L',1),BR=('.R',1))
def aimto(z,b,child,d):
    P,_=z.world();v=P[z.r.i(child)]-P[z.r.i(b)];v=v/np.linalg.norm(v);d=np.array(d,float);d/=np.linalg.norm(d);a=np.cross(v,d);s=np.linalg.norm(a);z.turn(b,R.from_rotvec(a/max(s,1e-9)*np.arctan2(s,v@d)))
def two(h,t,a,b,pole):
    """колено между бедром h и точкой t: длины a и b, сгиб в сторону pole"""
    d=t-h;L=np.clip(np.linalg.norm(d),abs(a-b)+1e-3,a+b-1e-3);d=d/np.linalg.norm(d);c=(a*a+L*L-b*b)/(2*L);p=np.array(pole,float);p=p-d*(p@d);p/=max(1e-9,np.linalg.norm(p));k=h+d*c+p*np.sqrt(max(0,a*a-c*c));return k,h+d*L
class Beast:
    """размеры берутся из скелета: h — высота плеча, l — от задних лап до передних"""
    def __init__(s,n):
        s.n=n;s.r,s.H,s.N,s.C,s.I,s.Iq=stance(n);r=s.r;P,s.W=Pose(r,*s.I).world();s.P=P;at=lambda b:P[r.i(b)]
        s.h=at('FrontUpperLeg.L')[1];s.l=at('FF.L')[2]-at('FFB.L')[2];s.foot={k:at(('FFB' if b else 'FF')+sd).copy() for k,(sd,b) in LEGS.items()}
        L=lambda a,b:np.linalg.norm(r.pos[r.i(a)]-r.pos[r.i(b)]);s.fl=(L('FrontUpperLeg.L','FrontLowerLeg.L'),L('FrontLowerLeg.L','FF.L'));s.bl=(L('BackLeg.L','BackUpperLeg.L'),L('BackUpperLeg.L','BackLowerLeg.L'),L('BackLowerLeg.L','FFB.L'))
        s.hock={sd:at('BackLowerLeg'+sd)-at('FFB'+sd) for sd in('.L','.R')}
    def ik(s,z,leg,t,toe=0,heel=0,wide=0):
        """лапа в точку t; toe — носок вниз, heel — пятка вверх и вперёд, wide — локоть наружу (ящеры)"""
        r=s.r;sd,back=LEGS[leg];sg=1 if sd=='.L' else -1;P,_=z.world();t=np.array(t,float)
        if back:
            h=P[r.i('BackLeg'+sd)];k,g=two(h,t+X(heel).apply(s.hock[sd]),s.bl[0],s.bl[1],(sg*wide,0,1))
            aimto(z,'BackLeg'+sd,'BackUpperLeg'+sd,k-h);aimto(z,'BackUpperLeg'+sd,'BackLowerLeg'+sd,g-k);aimto(z,'BackLowerLeg'+sd,'FFB'+sd,t-g);z.setw('FFB'+sd,X(toe)*s.W[r.i('FFB'+sd)])
        else:
            h=P[r.i('FrontUpperLeg'+sd)];k,g=two(h,t,*s.fl,(sg*wide,.12*wide,-1));aimto(z,'FrontUpperLeg'+sd,'FrontLowerLeg'+sd,k-h);aimto(z,'FrontLowerLeg'+sd,'FF'+sd,g-k);z.setw('FF'+sd,X(toe)*s.W[r.i('FF'+sd)])
    def body(s,dy=0,dz=0,pitch=0,roll=0,yaw=0,flex=0,side=(0,0,0),neck=0,head=0,look=0,tilt=0,tail=(0,0,0),lift=0,dx=0):
        """dy, dz в долях высоты; pitch — перёд вверх; flex — выгнуть спину; side — изгибы туловища вбок; neck, head — вниз; tail — вбок у корня, в середине, на конце; lift — хвост вверх"""
        r=s.r;z=Pose(r,s.I[0],s.I[1]+np.array([dx,dy,dz])*s.h);keep=s.W
        z.turn('Back',E(-pitch-flex*.5,yaw,roll));z.turn('Torso',E(flex*.35,side[0]));z.turn('Torso2',E(flex*.4,side[1]));z.turn('Torso3',E(flex*.25,side[2]))
        a=E(neck,look*.5)
        z.setw('Neck1',a*R.from_euler('yxz',[(yaw+sum(side))*.5,-pitch*.35,roll*.4],degrees=True)*keep[r.i('Neck1')]);z.setw('Head',E(neck*.35+head,look,tilt)*keep[r.i('Head')])
        for b,k in zip(TAILS,tail):
            if b in r.names: z.turn(b,E(-lift*(.6 if b=='Tail1' else .3),k))
        return z
TAILS=('Tail1','Tail4','Tail6')
def tread(u,at,duty,A,lift,toe=42,heel=26,snap=1.):
    """путь лапы за цикл: стоит и едет назад, потом летит вперёд. at — когда ставится. -> (вперёд, вверх, носок, пятка)"""
    v=(u-at)%1
    if v<duty: k=v/duty;e=np.clip((k-.62)/.38,0,1)**2;return A*(1-2*k),.10*lift*e*0,toe*.55*e*0,heel*e
    k=(v-duty)/(1-duty);m=k*k*(3-2*k);f=np.sin(pi*k**(.82*snap));return A*(2*m-1),lift*f,toe*np.sin(pi*np.clip(k*1.15,0,1)),heel*(1-k)**1.5+heel*1.3*np.sin(pi*k)
def cycle(B,T,at,duty,A,lift,body,out=0,wide=0,fore=0,hind=0,toe=42,heel=26,extra=None):
    """at — фазы (ПЛ, ПП, ЗЛ, ЗП); A — половина шага и lift — высота лапы в долях роста; body(u) -> позы тела; out — лапы шире; fore, hind — сдвиг следа"""
    n=int(round(T*24))+1;q=[];p=[];Af,Ab=A if isinstance(A,tuple) else (A,A);lf,lb=lift if isinstance(lift,tuple) else (lift,lift);df,db=duty if isinstance(duty,tuple) else (duty,duty)
    for i in range(n):
        u=i/(n-1)%1;b=body(u);z=B.body(**b);G=b.get('dy',0)
        for (k,(sd,back)),a in zip(LEGS.items(),at):
            s,y,t,h=tread(u,a,db if back else df,Ab if back else Af,lb if back else lf,toe,heel);f=B.foot[k];o=(out if sd=='.L' else -out)*B.h
            B.ik(z,k,f+np.array([o,y*B.h,(s+(hind if back else fore))*B.h]),t,h if back else 0,wide)
        if extra: extra(z,u)
        a,c=z.out();q.append(a);p.append(c)
    return dict(T=T,q=np.array(q),p=np.array(p),loop=True,hit=0,stride=2*(Af/df+Ab/db)/2*B.h/T)
# ---------- виды ----------
def bear(B,T=.64,Tw=1.2):
    """тяжёлый галоп вразвалку: зад догоняет перёд, холка ходит ходуном; шагом идёт иноходью, качая головой"""
    run=lambda u:dict(dy=-.10+.09*s_(u+.05),pitch=13*s_(u+.02),roll=4*s_(u+.3),flex=-18*c_(u+.02),neck=12-12*s_(u-.05),head=-6+7*s_(u-.12),look=5*s_(u+.3))
    walk=lambda u:dict(dy=-.05+.018*c_(2*u),dx=.05*s_(u+.02),roll=5.5*s_(u+.02),yaw=3*s_(u+.25),side=(-3*s_(u+.25),-3*s_(u+.25),0),neck=20+3*c_(2*u),head=-6,look=11*s_(u+.1),tilt=5*s_(u))
    return cycle(B,T,(.06,.17,.58,.68),(.38,.36),(.42,.42),(.34,.30),run,hind=.12),cycle(B,Tw,(.22,.72,.0,.50),.66,.30,.18,walk,heel=18)
def boar(B):
    """мелкий частый топот на прямых ногах, рыло задрано на врага"""
    run=lambda u:dict(dy=-.06+.035*abs(s_(u+.12)),pitch=2+4*s_(2*u),roll=2.5*s_(u),neck=8+3*s_(2*u),head=-26+3*s_(2*u+.2),look=2*s_(u),lift=70)
    walk=lambda u:dict(dy=-.03+.02*c_(2*u),roll=3*s_(u),pitch=0,neck=12+4*c_(2*u),head=-14,look=7*s_(u+.1),lift=30+20*s_(2*u))
    return cycle(B,.36,(.0,.5,.52,.02),.46,.34,.20,run,toe=50),cycle(B,.72,(.25,.75,.0,.5),.62,.20,.14,walk)
def lizard(B,T=.46,W=1.,low=0.,Tw=1.05):
    """ящер: лапы врозь, тело и хвост волной, перёд приподнят: сверху видно морду"""
    def body(k):
        return lambda u:dict(dy=-.24-low+.02*c_(2*u),yaw=13*k*s_(u+.02),side=(-9*k*s_(u+.02),-9*k*s_(u-.02),-7*k*s_(u-.05)),roll=4*k*s_(u+.25),pitch=9,neck=-12,head=-24,look=-5*k*s_(u-.1),tail=(-22*k*s_(u-.10),-26*k*s_(u-.24),-30*k*s_(u-.40)))
    return cycle(B,T,(.0,.5,.5,.0),.43,.62*W,.22,body(1.),out=.34,wide=1.5,toe=22,heel=8),cycle(B,Tw,(.0,.5,.55,.05),.60,.40*W,.14,body(.75),out=.32,wide=1.4,toe=18,heel=6)
def rabbit(B):
    """прыжки: оттолкнулся обеими задними, летит вытянувшись, задние обгоняют передние"""
    def run(u):
        a=np.clip((u-.16)/.56,0,1);air=np.sin(pi*a);return dict(dy=-.16+.95*air,pitch=16*np.cos(pi*a)*(0<a<1),flex=-16*air+30*np.exp(-((u-.98+.5)%1-.5)**2/.012),neck=-4,head=4-10*np.cos(pi*a)*(0<a<1))
    def walk(u):
        v=np.clip(u/.52,0,1);a=np.clip((v-.22)/.60,0,1);air=np.sin(pi*a);return dict(dy=-.12+.34*air,pitch=9*np.sin(2*pi*v),flex=22*np.exp(-((v-.95)/.16)**2)-8*air,neck=-2+4*s_(u*4)*(u>.6),head=4*abs(s_(u*4))*(u>.55))
    r=hop(B,.46,run,.95,.85,.62);w=hop(B,.96,walk,.46,.38,.30,gap=.48);return r,w
def hop(B,T,body,A,hip,arc,gap=0.):
    """оба зада разом, перёд чуть врозь; gap — доля цикла, когда зверёк сидит"""
    n=int(round(T*24))+1;q=[];p=[];S=1-gap
    for i in range(n):
        u=i/(n-1)%1;v=min(1,u/S);z=B.body(**body(u));y0=body(u)['dy']
        for k,(sd,back) in LEGS.items():
            f=B.foot[k];lag=(.02 if sd=='.R' else -.02) if not back else 0
            # след в системе тела: пока лапа на земле, земля уходит назад с постоянной скоростью
            if back: on=(v<.20);z0=A*.55-(v/.20)*A if on else None;k_=(v-.20)/.80
            else: a=(v-.72-lag)/.26;on=0<=a<=1;z0=A*.55-a*A*1. if on else None;k_=((v-.98-lag)%1)/.74
            if on: t=(z0,0,0,(40 if back else 0)*(v/.20)**2 if back else 0)
            else: m=k_*k_*(3-2*k_);g=np.sin(pi*k_);t=(-A*.45+A*m,(arc*1.15 if back else arc)*g+max(0,0),(60 if back else 40)*np.sin(pi*k_)*(1-.6*k_),(56 if back else 0)*(1-k_)+10*g)
            B.ik(z,k,f+np.array([0,t[1]*B.h,t[0]*B.h]),t[2],t[3])
        a_,c=z.out();q.append(a_);p.append(c)
    return dict(T=T,q=np.array(q),p=np.array(p),loop=True,hit=0,stride=A/(.23*S)*B.h/T*.62)
def camel(B):
    """иноходь: левые ноги вместе, правые вместе; шея кланяется каждому шагу"""
    run=lambda u:dict(dy=-.06+.05*c_(2*u+.1),dx=.05*s_(u-.02),roll=6*s_(u-.02),yaw=2.5*s_(u+.25),pitch=2.5*s_(2*u),neck=8+9*s_(2*u+.1),head=-6-8*s_(2*u+.02),look=2*s_(u))
    walk=lambda u:dict(dy=-.03+.02*c_(2*u+.1),dx=.045*s_(u-.02),roll=4.5*s_(u-.02),yaw=2*s_(u+.25),neck=4+7*s_(2*u+.1),head=-3-6*s_(2*u+.02),look=3*s_(u))
    return cycle(B,.72,(.06,.56,.0,.5),.46,.40,.24,run,toe=55),cycle(B,1.4,(.12,.62,.0,.5),.62,.32,.12,walk)
def sheep(B):
    """пружинит на прямых ножках, шерсть подпрыгивает; шагом мелко семенит и кивает"""
    run=lambda u:dict(dy=-.10+.24*abs(s_(u+.02))**.8,pitch=6*s_(2*u+.05),roll=3*s_(u),neck=-6+8*s_(2*u-.05),head=4*s_(2*u-.15),lift=30*abs(s_(u)))
    walk=lambda u:dict(dy=-.05+.03*c_(2*u),roll=4*s_(u),yaw=2*s_(u+.2),neck=10+8*c_(2*u+.1),head=-4,tail=(18*s_(3*u),0,0))
    return cycle(B,.38,(.0,.5,.5,.0),.38,.30,.24,run,toe=30),cycle(B,.62,(.25,.75,.0,.5),.62,.24,.14,walk)
def ram(B):
    """таран: лоб вниз, рога вперёд, перед долбит землю обеими ногами"""
    run=lambda u:dict(dy=-.10+.07*s_(u+.05),pitch=-4+9*s_(u+.05),flex=-9*c_(u+.05),neck=54-5*s_(u),head=30-5*s_(u-.1),lift=40)
    walk=lambda u:dict(dy=-.03+.02*c_(2*u),roll=2.5*s_(u),neck=16+7*c_(2*u+.1),head=2,look=4*s_(u))
    return cycle(B,.44,(.10,.17,.58,.65),(.40,.40),(.38,.38),(.34,.26),run,hind=.06,toe=60),cycle(B,.92,(.25,.75,.0,.5),.63,.27,.17,walk)
def goat(B):
    """козьи скачки: взмывает вверх на всех четырёх, ноги поджаты, голова задрана"""
    def run(u): a=np.clip((u-.12)/.62,0,1);air=np.sin(pi*a);return dict(dy=-.12+.50*air,pitch=15*np.cos(pi*a)*(0<a<1),flex=-10*air+8*c_(u),neck=-10+12*s_(u-.1),head=2-9*np.cos(pi*a)*(0<a<1),lift=50*air,tilt=5*s_(u))
    walk=lambda u:dict(dy=-.02+.02*c_(2*u),roll=2.5*s_(u),neck=-4+9*c_(2*u+.1),head=-4*c_(2*u+.05),look=5*s_(u),lift=20)
    return cycle(B,.58,(.80,.87,.0,.05),(.33,.30),(.37,.37),(.62,.52),run,hind=.04,toe=70,heel=40),cycle(B,.86,(.25,.75,.0,.5),.62,.27,.19,walk)
def pale(B):
    """мёртвый олень: плывёт почти без веса, ноги волочатся, голова свесилась набок"""
    run=lambda u:dict(dy=.02+.10*s_(u+.1),pitch=6*s_(u+.05),flex=-6*c_(u),neck=20+7*s_(u-.15),head=10+5*s_(u-.25),tilt=16+4*s_(u),look=6*s_(u+.3))
    walk=lambda u:dict(dy=-.03+.02*c_(2*u),roll=5*s_(u),neck=34+6*s_(u),head=14,tilt=18+5*s_(u+.2),look=9*s_(u+.1))
    return cycle(B,.86,(.05,.22,.55,.72),(.34,.34),(.46,.46),(.34,.26),run,toe=74,heel=36),cycle(B,1.7,(.22,.76,.0,.5),.68,.24,.10,walk,toe=60)
def hound(B):
    """адский пёс: стелется над землёй огромными махами, задние вместе заносятся за передние"""
    run=lambda u:dict(dy=-.20+.10*s_(u+.02),pitch=8*s_(u+.02),flex=-24*c_(u+.02),neck=14-10*s_(u-.05),head=-12+8*s_(u-.1),tail=(6*s_(u),10*s_(u-.1),14*s_(u-.2)),lift=26*c_(u))
    walk=lambda u:dict(dy=-.14+.02*c_(2*u),roll=3*s_(u),yaw=2*s_(u+.25),neck=30+3*c_(2*u),head=-14,look=9*s_(u+.1),tail=(8*s_(u),12*s_(u-.1),14*s_(u-.2)))
    return cycle(B,.46,(.10,.20,.60,.66),(.34,.32),(.52,.52),(.24,.26),run,hind=.14,toe=50,heel=34),cycle(B,1.0,(.22,.72,.0,.5),.64,.28,.13,walk)
def seat(z,rider,head,arm):
    """седок поверх зверя: корпус, голова и рука с саблей"""
    z.turn('Rider',rider);z.turn('RiderHead',head);z.turn('RiderArm',arm)
def courser(B):
    """гиена под седлом: низкий размашистый галоп, круп проседает, седок привстаёт в стременах и крутит саблей над головой"""
    run=lambda u:dict(dy=-.13+.13*s_(u+.03),pitch=10*s_(u+.02),roll=2.5*s_(u+.3),flex=-22*c_(u+.02),neck=15-13*s_(u-.05),head=-12+9*s_(u-.1),tail=(5*s_(u),9*s_(u-.1),12*s_(u-.2)),lift=30+14*c_(u))
    walk=lambda u:dict(dy=-.06+.02*c_(2*u),roll=4*s_(u),yaw=2.5*s_(u+.25),pitch=2,neck=26+4*c_(2*u),head=-10,look=8*s_(u+.1),tail=(9*s_(u),12*s_(u-.1),14*s_(u-.2)))
    gallop=lambda z,u:seat(z,E(16-9*s_(u+.05)),E(-14+8*s_(u-.02)),E(-26+20*c_(u),0,20*s_(u)))
    stroll=lambda z,u:seat(z,E(2*c_(2*u),0,-4*s_(u)),E(-2*c_(2*u+.1),8*s_(u+.1),3*s_(u)),E(26+4*s_(2*u),0,-8))
    return cycle(B,.44,(.10,.21,.60,.67),(.34,.32),(.50,.50),(.26,.28),run,hind=.13,toe=50,heel=34,extra=gallop),cycle(B,.96,(.22,.72,.0,.5),.64,.28,.14,walk,extra=stroll)
# ---------- повадки ----------
env=lambda u,a,b,c,d:sm(u,a,b)*(1-sm(u,c,d))
CHEST='chest' # передняя лапа поджата к груди
def habit(B,T,fn,maw=None,extra=None):
    """fn(u) -> (поза тела, {лапа: (вбок, вверх, вперёд, носок, пятка) или (CHEST, вверх, вперёд, доля)}); остальные лапы стоят где стояли"""
    n=int(round(T*20))+1;q=[];p=[]
    for i in range(n):
        u=i/(n-1);b,F=fn(u);z=B.body(**b);P,_=z.world()
        for k,(sd,back) in LEGS.items():
            f=B.foot[k];a=F.get(k,(0,0,0,0,0))
            if a[0]==CHEST:
                m=P[B.r.i('FrontUpperLeg'+sd)]+np.array([(-.04 if sd=='.L' else .04)*B.h,a[1]*B.h,a[2]*B.h]);B.ik(z,k,f+(m-f)*a[3],58*a[3])
            else: B.ik(z,k,f+np.array(a[:3])*B.h,a[3],a[4])
        if maw and 'Maw' in B.r.names: z.turn('Maw',X(maw(u)))
        if extra: extra(z,u)
        a,c=z.out();q.append(a);p.append(c)
    return dict(T=T,q=np.array(q),p=np.array(p),loop=False,hit=.5)
def howl(B):
    """сел и завыл на небо"""
    def f(u): e=env(u,.0,.16,.84,1);h=env(u,.20,.36,.72,.86);H=(0,0,.16*e,0,-58*e);return dict(dy=-.44*e,dz=-.04*e,pitch=27*e,neck=-52*h+2*s_(u*9)*h,head=-34*h,tail=(12*s_(u*3)*e,14*s_(u*3-.1)*e,16*s_(u*3-.2)*e),lift=22*e),dict(BL=H,BR=H)
    return habit(B,4.2,f,lambda u:22*env(u,.26,.36,.70,.80))
def sentry(B):
    """столбиком: огляделся и умылся обеими лапками"""
    def f(u):
        e=env(u,.0,.10,.88,1);w=env(u,.52,.58,.76,.82);j=abs(s_(u*9))*w;return dict(dy=-.20*e,dz=-.10*e,pitch=58*e,flex=10*e,neck=-14*e+34*w,head=26*e+10*w+8*j,look=34*s_((u-.12)*2.6)*env(u,.12,.20,.44,.52)),{k:(CHEST,-.22+(.30+.16*j)*w,.26+.10*w,e) for k in('FL','FR')}|{k:(0,0,.10*e,0,-26*e) for k in('BL','BR')}
    return habit(B,4.6,f)
def root(B):
    """пашет землю рылом"""
    def f(u): e=env(u,.0,.12,.86,1);j=np.maximum(0,s_(u*4));return dict(dy=-.12*e,dz=.05*e*s_(u*4),pitch=-9*e,neck=(34-12*j)*e,head=(6-26*j)*e,look=15*s_(u*2)*e,roll=2*s_(u*4)*e,lift=60*e,tail=(20*s_(u*6)*e,20*s_(u*6)*e,0)),{}
    return habit(B,3.4,f)
def pushup(B):
    """отжимается на передних, как ящерица на камне, и бьёт хвостом"""
    def f(u): e=env(u,.0,.10,.88,1);j=(1-c_(np.clip((u-.12)/.60,0,1)*4))*.5*(.12<u<.72);return dict(dy=(-.16+.12*j)*e,pitch=(3+11*j)*e,neck=(-6-18*j)*e,head=-4*e,look=26*env(u,.72,.78,.84,.90)-14*env(u,.02,.06,.10,.14),tail=(14*s_(u*3)*e,26*s_(u*3-.12)*e,34*s_(u*3-.26)*e),lift=8*e),{k:(((.10 if k[1]=='L' else -.10)*e),0,.04*e,0,0) for k in LEGS}
    return habit(B,3.6,f)
def sway(B):
    """поднял голову и качается из стороны в сторону, как над углями"""
    def f(u): e=env(u,.0,.14,.86,1);w=s_(u*2.5);return dict(dy=-.10*e,pitch=12*e,roll=5*w*e,side=(6*w*e,8*w*e,8*w*e),neck=-26*e,head=8*e,look=22*w*e,tail=(-14*w*e,-24*s_(u*2.5-.12)*e,-30*s_(u*2.5-.24)*e)),{}
    return habit(B,3.8,f)
def shake(B,sit=0):
    """отряхнулся от носа до хвоста"""
    def f(u):
        e=env(u,.0,.12,.86,1);a=env(u,.16,.30,.62,.80);w=lambda d:s_(u*11-d);return dict(dy=-.10*e,roll=15*w(.12)*a,side=(5*w(.1)*a,5*w(.05)*a,5*w(0)*a),neck=(16-6*a)*e,head=2*e,look=20*w(0)*a,tilt=26*w(-.04)*a,tail=(24*w(.25)*a,28*w(.35)*a,30*w(.45)*a),lift=16*a),{k:((.08 if k[1]=='L' else -.08)*e,0,0,0,0) for k in LEGS}
    return habit(B,2.2,f)
def rearing(B):
    """встал на дыбы и боднул воздух"""
    def f(u):
        e=env(u,.10,.34,.58,.74);b=env(u,.58,.72,.84,1);c=env(u,.0,.10,.16,.26);return dict(dy=-.10*c+.04*e-.10*b,dz=-.10*c-.06*e+.10*b,pitch=50*e-5*b-6*c,neck=(-10+30*sm(u,.40,.56))*e+42*b+12*c,head=20*e+22*b,look=8*s_(u*3)*e,lift=40*e),{k:(CHEST,-.30-.06*s_(u*5+d)*e,.34,e) for k,d in(('FL',0),('FR',.4))} if e>.001 else {}
    return habit(B,2.4,f)
def paw(B):
    """нагнул рога и роет землю копытом"""
    def f(u):
        e=env(u,.0,.14,.88,1);v=np.clip((u-.16)/.62,0,1)*3%1 if .16<u<.78 else 0;m=(1-c_(v))*.5;return dict(dy=-.07*e,dz=-.05*e,pitch=-3*e,roll=-3*e,neck=42*e+4*m,head=24*e,look=5*s_(u*2)*e,lift=40*e,tail=(16*s_(u*7)*e,0,0)),dict(FR=(0,.30*np.sin(pi*min(1,v/.5)) if v<.5 else 0,(.30*sm(v,0,.5)-.62*sm(v,.5,.9)+.32*sm(v,.9,1)),40*np.sin(pi*min(1,v/.5)) if v<.5 else 30*sm(v,.5,.9)*(1-sm(v,.9,1)),0))
    return habit(B,3.4,f)
def listen(B):
    """замер с поднятой ногой и слушает"""
    def f(u): e=env(u,.0,.10,.90,1);g=env(u,.10,.18,.80,.90);return dict(dy=.01*e,dz=-.03*e,neck=-14*e,head=-4*e,look=36*env(u,.16,.22,.42,.50)-32*env(u,.52,.58,.76,.84),tilt=8*env(u,.16,.22,.42,.50),lift=50*e,tail=(10*s_(u*10)*g,0,0)),dict(FR=(0,.34*g,.16*g,52*g,0))
    return habit(B,4.0,f)
def broken(B):
    """голова рывками валится набок и встаёт обратно"""
    def f(u):
        st=lambda a:sm(u,a,a+.035);t=16*st(.10)+20*st(.26)+18*st(.40)-54*st(.72);return dict(dy=-.04*env(u,.05,.2,.8,1),neck=22*env(u,.05,.2,.8,1)+8*st(.40)-8*st(.72),head=8*env(u,.05,.2,.8,1),tilt=t+3*s_(u*16)*env(u,.42,.44,.66,.72),look=.4*t,roll=.08*t),{}
    return habit(B,3.6,f)
def chew(B):
    """жуёт, вытянув шею, и мотает губами"""
    def f(u): e=env(u,.0,.16,.86,1);a=env(u,.52,.58,.70,.78);return dict(neck=-12*e+8*s_(u*2)*e,head=-10*e,look=16*s_(u*1.5)*e+13*s_(u*13)*a,tilt=5*s_(u*6)*e+16*s_(u*13-.1)*a,dy=.01*s_(u*3)*e,roll=2*s_(u*1.5)*e),{}
    return habit(B,4.2,f,lambda u:(6+6*s_(u*8))*env(u,.05,.2,.8,.95))
def standup(B):
    """встал на задние лапы, принюхался по сторонам"""
    def f(u): e=env(u,.04,.24,.74,.94);c=env(u,.0,.08,.12,.22);return dict(dy=.06*e-.12*c,dz=-.02*e-.08*c,pitch=62*e-4*c,flex=8*e,neck=22*e+10*c,head=12*e-8*abs(s_(u*6))*e,look=30*s_((u-.26)*2.2)*env(u,.26,.34,.64,.72),roll=3*s_(u*3)*e),{k:(CHEST,-.42-.04*s_(u*4+d),.30,e) for k,d in(('FL',0),('FR',.3))} if e>.001 else {}
    return habit(B,4.4,f)
def laugh(B):
    """гиена задрала морду и хохочет, седок трясёт саблей и вертится в седле"""
    def f(u): e=env(u,.0,.14,.84,1);h=env(u,.14,.24,.72,.82);j=s_(u*13);return dict(dy=-.06*e+.012*j*h,pitch=7*e,neck=-26*e+4*j*h,head=-22*e+5*j*h,look=14*s_(u*2.5)*h,roll=2*j*h,tail=(10*s_(u*5)*e,14*s_(u*5-.1)*e,18*s_(u*5-.2)*e),lift=30*e),{}
    def up(z,u): h=env(u,.14,.26,.74,.86);j=s_(u*8);seat(z,E(-10*h+3*s_(u*13)*h,16*s_(u*2)*h),E(-10*h,-18*s_(u*2)*h),E(-34*h+16*j*h,0,14*s_(u*8+.25)*h))
    return habit(B,3.0,f,lambda u:(12+13*s_(u*13))*env(u,.14,.22,.72,.80),up)
HABIT=dict(courser=laugh,wolf=howl,snowwolf=howl,hound=shake,rabbit=sentry,boar=root,varan=pushup,rider=None,salamander=sway,sheep=shake,goat=rearing,ashgoat=rearing,ram=paw,deer=listen,paledeer=broken,camel=chew,bear=standup,pet_cub=standup,pet_pup=howl,pet_fawn=listen,pet_mosol=shake)
def romp(B):
    """щенок: скачет вприпрыжку, уши и хвост торчком"""
    run=lambda u:dict(dy=-.10+.20*max(0,s_(u+.02))+.05*s_(u),pitch=12*s_(u+.02),roll=4*s_(u+.2),flex=-16*c_(u+.02),neck=-8-8*s_(u-.05),head=4+8*s_(u-.1),tilt=7*s_(u+.1),tail=(14*s_(2*u),18*s_(2*u-.1),20*s_(2*u-.2)),lift=34)
    walk=lambda u:dict(dy=-.05+.03*c_(2*u),roll=4*s_(u),yaw=3*s_(u+.25),neck=-6+5*c_(2*u),look=8*s_(u+.1),tail=(20*s_(3*u),24*s_(3*u-.1),24*s_(3*u-.2)),lift=36)
    return cycle(B,.42,(.10,.22,.58,.64),(.34,.34),(.46,.46),(.34,.34),run,hind=.10,toe=50,heel=34),cycle(B,.62,(.22,.72,.0,.5),.60,.28,.20,walk)
def bound(B,tail=1.,T=.46,A=.56,low=0.,ears=0.):
    """галоп малыша: короткие лапы, зато длинный полёт. Толкнулся задними и вытянулся в воздухе, приземлился на передние, подобрался комком.
    За один мах пролетает вдвое больше, чем рысцой, поэтому поспевает за отрядом, не мельтеша лапами"""
    fly=lambda u,a,b:np.sin(pi*((u-a)%1)/(b-a)) if (u-a)%1<b-a else 0.
    run=lambda u:dict(dy=-.12-low+.24*fly(u,.80,1.12)+.12*fly(u,.36,.62),pitch=15*s_(u+.42),roll=3*s_(u+.2),flex=-20*fly(u,.74,1.14)+30*fly(u,.30,.70),neck=-4-9*s_(u+.36),head=2+8*s_(u+.30),tilt=4*s_(u+.1),tail=(10*s_(2*u)*tail,14*s_(2*u-.1)*tail,18*s_(2*u-.2)*tail),lift=34+26*s_(u+.45))
    return cycle(B,T,(.10,.18,.58,.65),(.22,.22),(A,A*1.04),(.38,.40),run,hind=.10,fore=.02,toe=62,heel=38)
def quick(B,walk,**k): return bound(B,**k),walk[1]
KIND=dict(courser=courser,bear=bear,boar=boar,varan=lizard,salamander=lambda B:lizard(B,.56,.9,.02,1.25),rider=lambda B:lizard(B,.40,1.05,-.04,.95),rabbit=rabbit,camel=camel,sheep=sheep,ram=ram,goat=goat,ashgoat=goat,paledeer=pale,hound=hound,pet_cub=lambda B:quick(B,bear(B,.42,.80),tail=.4),pet_pup=lambda B:quick(B,romp(B)),pet_fawn=lambda B:quick(B,goat(B),tail=.3,T=.50),pet_mosol=lambda B:quick(B,hound(B),T=.48))
def put(n,N,C,new,f=None):
    """как moves.store, но с длиной шага"""
    st={k:c.get('stride',0) for k,c in new.items()};b=b'EMA2'+struct.pack('<B',len(N))+b''.join(s8(k) for k in N);out={k:v[0] for k,v in C.items() if k not in new}
    for k,c in new.items():
        q=qf(c['q']).copy();q*=np.where(q[...,3:]<0,-1,1);out[k]=s8(k)+struct.pack('<fHBff',c['T'],len(q),int(bool(c.get('loop'))),st[k],c['hit'])+np.round(np.clip(vf(c['p']),-7.9,7.9)*4096).astype('<i2').tobytes()+np.round(q*32000).astype('<i2').tobytes()
    keys_=[k for k in C if k in out]+[k for k in out if k not in C];open(f or f'{OUT}/{n}.anim.bytes','wb').write(b+struct.pack('<H',len(keys_))+b''.join(out[k] for k in keys_))
def make(n):
    B=Beast(n);new={}
    if n in KIND: new['Run'],new['Walk']=KIND[n](B)
    if HABIT.get(n): new['Own']=HABIT[n](B)
    fit(new,B.r,B.N,B.Iq);put(n,B.N,B.C,new,os.environ.get('TO') and f"{os.environ['TO']}/{n}.anim.bytes");return n,{k:(round(float(c['T']),2),round(float(c.get('stride',0)),2)) for k,c in new.items()}
if __name__=='__main__':
    W=sys.argv[1:] or sorted({*KIND,*HABIT})
    with ProcessPoolExecutor(4) as ex:
        for a in ex.map(make,W): print(*a)
