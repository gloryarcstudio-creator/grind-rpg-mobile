"""Бег и шаг: у каждого героя и у каждой породы врагов свои ноги, а не один бег на всех, у которого меняются только руки.
Искра стелется с клинками за спиной, Лиса летит прыжками, Клык бежит пригнувшись, Север опирается на посох, скелет волочит ногу, бес скачет боком.
Стопа едет назад ровно с той скоростью, с какой идёт земля, таз проседает на опоре и взлетает в толчке. Руки ставятся от груди и едут вместе с ней.
Помощники те же, что у ударов: blades.py, volley.py, hulks.py и heavy.py. Точки в метрах, рост около двух."""
from retarget import *
from heavy import Heavy,X,Y,R
from anims import Pose
from hulks import Arms
from volley import bow,cross,gun,unit,V
C_=lambda u:np.cos(2*np.pi*u)
S_=lambda u:np.sin(2*np.pi*u)
sm=lambda v:v*v*(3-2*v)
mix=lambda a,b,k:tuple(np.array(a,float)*(1-k)+np.array(b,float)*k)
HEROES='Blades Maul Archer Leaf Arbalest Boreal Lance Rings Pyre Claymore Musket'.split()
FOES='Rogue Buckler Corpse Shiv Sickle Pot Wraps Club Poach Hex Pebble'.split()
def strides(rig,fin,only=None):
    f=Heavy(rig,(1,1,1,1,1,1,1,0));w=Arms(f,rig,1.)
    for n in HEROES+FOES:
        if only and n not in only: continue
        s=KIND[n](w)
        go(f,fin,'Run'+n,**s['run'],arms=s['arms'],k=1.)
        go(f,fin,'Walk'+n,**{**s['run'],**WALK,**s.get('walk',{})},arms=s['arms'],k=.4)
# Шаг: одна нога всегда на земле, таз выше всего над опорной ногой
WALK=dict(T=.92,A=.36,B=.40,duty=.59,kick=.13,knee=.02,low=-.070,hop=-.013,once=0.,lean=5,nod=1,yaw=5,roll=1.5,push=26,heel=10,shift=.03,apart=.5,reach=.35)
def go(f,fin,name,arms,k,T,A,B,duty,kick=.40,knee=.12,low=-.15,hop=.045,lean=14,nod=2,pitch=4,yaw=10,roll=2,turn=0,twist=0,side=0,sway=2,wide=.10,toe=6,out=.2,heel=10,push=48,shift=.02,
       head=(0,0,0),look=0,bob=0,reach=.9,apart=.5,once=0.,lame=1.,lift=1.,shrug=(0,0),fps=24):
    """A, B — вынос стопы вперёд и назад, duty — доля круга на опоре, kick — как высоко пятка летит назад, knee — как высоко колено идёт вперёд,
    low — таз ниже покоя, hop — его качка на каждый шаг, once — раз за круг (скок или хромота), yaw — ход бёдер, plечи идут навстречу; turn, twist — всё время боком,
    reach — как далеко нога вылетает за свой шаг назад и вперёд, apart — на сколько правая нога отстаёт от левой, lame и lift — во сколько раз её шаг короче и ниже, heel меньше нуля — бежит на носках"""
    n=max(12,int(round(T*fps)))
    high=(.965+low-.42)*1.12
    def foot(u,a=1.,h=1.):
        u%=1;d=duty*a
        if u<d:
            v=u/d;tip=(-heel*(1-v/.2) if v<.2 else 0) if heel>=0 else -heel*(1-.35*np.sin(np.pi*v))
            if v>.5: tip=max(tip,0)+(push*h-max(tip,0))*((v-.5)/.5)**1.6
            return (A-(A+B)*v)*a,0.,tip
        v=(u-d)/(1-d);y=kick*h*np.sin(np.pi*v**.66)**1.45+knee*h*np.sin(np.pi*np.clip((v-.28)/.72,0,1));y=high*np.tanh(y/high)      # складывается, но не ломается
        end=-heel;tip=push*h+22*h*np.sin(np.pi*min(1,v*1.7)) if v<.30 else 0
        if v>=.30: q=sm((v-.30)/.70);p0=push*h+22*h*np.sin(np.pi*.51);tip=p0*(1-q)+end*q
        return (-B+(A+B)*(sm(v)-reach*(1-d)/d*(2*v**3-3*v*v+v)))*a,y,tip      # толкнувшись, нога ещё летит назад, а перед землёй вытягивается вперёд
    ball=lambda t:.155*np.sin(np.deg2rad(max(0,t)))
    mid=duty/2;rest=f.r.rot[f.r.i('Chest')].inv();at0=f.po('Chest')
    def pose(u):
        zl,yl,tl=foot(u);zr,yr,tr=foot(u+1-apart,lame,lift)
        a=C_(u-.03);s=C_(u-mid)
        d=C_(2*(u-mid)) if apart==.5 else 0.;e=C_(u-mid-(0 if apart==.5 else apart/2))
        g=dict(hip=(shift*s,low-hop*d-once*e,.02+.015*S_(2*(u-mid))*(hop>0)),yaw=turn-yaw*a,pitch=pitch,roll=roll*s,lean=lean+nod*(d if apart==.5 else e),twist=twist+yaw*1.75*a,side=side-sway*s,
            head=(head[0]+bob*(d if apart==.5 else e),head[1]+look*S_(u+.1),head[2]-sway*.5*s),shrug=shrug,L=(wide,yl+ball(tl),zl),R_=(-wide,yr+ball(tr),zr),toe=(toe,toe),tip=(tl,tr),out=(out,out))
        p=f.make(**g);W,Q=Pose(f.r,p[0],p[1]).world();i=f.r.i('Chest');D=Q[i]*rest;c=W[i]
        o=dict(arms(a,d,s,u,k));free=o.pop('free',())
        for h,t in o.items():
            if h not in free: o[h]=(tuple(c+D.apply(np.array(t[0],float)-at0)),)+tuple(tuple(D.apply(np.array(v,float))) if v is not None else None for v in t[1:])
        return f.make(**g,**o)
    c=f.loop(T,n,pose);fin(name,c,True);c['stride']=(A+B)/(duty*T)
# ---------- руки ----------
def pump(s,a,k,wide=.0,up=.0):
    """рука согнута в локте и работает навстречу ноге: a — насколько она впереди"""
    f=(a*s*-1*k+1)/2      # левая впереди, когда впереди правая нога
    return mix((s*(.36+wide),1.02+up,-.20),(s*(.20+wide*.6),1.24+up,.36),f),mix((s*.5,.1,-1),(s*.6,-.9,-.5),f),mix((s*-.1,-.75,.55),(s*-.35,.55,.85),f),mix((s*-.2,.5,.8),(s*-.3,.9,-.5),f)
def step_with(w,u,duty,x,h,A,B,top,edge=(1,0,0),up=.20):
    """посох, на который опираются: пятка стоит на земле, пока под ним идёт земля, потом его выносят вперёд. h — где рука, top — как высоко"""
    if u<duty: v=u/duty;z,y=A-(A+B)*v,.02
    else: v=(u-duty)/(1-duty);z,y=-B+(A+B)*sm(v),.02+up*np.sin(np.pi*v)
    lag=.52;G=V(x+.02,top+y*.7,(z-.12)*lag+.16);return w.right(tuple(G),unit(G-V(x,y,z)),edge,(-1,-.3,-.6))
# ---------- герои ----------
def blades(w):
    """стелется, клинки крыльями за спиной"""
    def arms(a,d,s,u,k):
        q=lambda h:(h*(.40+.03*k),1.10-.02*d+.05*h*a*k,-.12-.18*k+.09*h*-a*k);b=lambda h:(h*(.52-.10*k),.10-.42*k+.10*d*k,-.80)
        return dict(**w.right(q(-1),b(-1),(-.45,-.85,.1),(-1,.4,-.2)),**w.left(q(1),b(1),(.45,-.85,.1),(1,.4,-.2)))
    return dict(run=dict(T=.62,A=.44,B=.70,duty=.36,kick=.42,knee=.12,low=-.170,hop=.040,lean=36,nod=2,yaw=13,roll=3,wide=.08,sway=3,head=(-6,0,0),push=54),walk=dict(low=-.07,lean=12),arms=arms)
def maul(w):
    """топочет вразвалку, молот на плече подпрыгивает"""
    def arms(a,d,s,u,k):
        return dict(**w.right((-.25,1.30+.035*d*k,.26),(-.24-.05*a*k,.60+.16*d*k,-.76),(-.5,.7,.6),(-.7,-1,.1)),left=pump(1,a,k*1.1,.06,.02))
    return dict(run=dict(T=.68,A=.44,B=.58,duty=.38,kick=.30,knee=.10,low=-.17,hop=.060,lean=17,nod=5,yaw=14,roll=-5,wide=.15,sway=-4,toe=14,out=.4,heel=14,shift=.05,head=(-2,0,0),bob=2),walk=dict(roll=-3,sway=-3,wide=.15,T=1.08,hop=-.02),arms=arms)
def archer(w):
    """летит прыжками на носках, лук сбоку"""
    def arms(a,d,s,u,k):
        z=.10+.17*a*k*-1;l=((.40,1.00+.03*d,z),(.6,-.1,-1),(.12,-1,.32),(-.05,.35,1));return dict(left=l,right=pump(-1,a,k,.05,.06))
    return dict(run=dict(T=.68,A=.42,B=.74,duty=.33,kick=.42,knee=.22,low=-.120,hop=.100,lean=13,nod=3,yaw=12,roll=4,wide=.06,sway=3,heel=-14,push=62,head=(-2,0,0)),walk=dict(heel=-6,wide=.06),arms=arms)
def leaf(w):
    """семенит вприпрыжку, посох держит перед собой, как фонарь, другой рукой подбирает подол"""
    def arms(a,d,s,u,k):
        return dict(**w.right((-.30,1.16+.03*d*k,.32+.05*a*k),(-.12+.06*s*k,.86,.44+.10*d*k),(.2,0,1),(-1,-.5,-.4)),left=((.40+.03*k,.98+.03*a*k,.02-.10*k),(1,.3,-.6),(.35,-.85,.25),(-.3,.3,1)))
    return dict(run=dict(T=.56,A=.36,B=.50,duty=.36,kick=.26,knee=.14,low=-.115,hop=.055,lean=8,nod=2,yaw=11,roll=4,wide=.07,sway=5,heel=-8,push=50,head=(0,0,2)),walk=dict(heel=-4,wide=.07,sway=3),arms=arms)
def arbalest(w):
    """бежит пригнувшись, ровно, арбалет наготове, смотрит по сторонам"""
    def arms(a,d,s,u,k): return cross((-.15+.015*a*k,1.12+.02*d*k,.27),(.30+.05*a*k,(.22 if k==1 else -.05)-.05*d*k,.90),left=.25)
    return dict(run=dict(T=.54,A=.44,B=.56,duty=.40,kick=.24,knee=.04,low=-.245,hop=.018,lean=38,pitch=8,nod=1,yaw=9,roll=1,turn=-8,wide=.11,sway=1,toe=10,out=.35,head=(-20,4,0),look=9,push=44,shrug=(6,8)),walk=dict(low=-.13,lean=18,turn=-8,head=(-8,4,0),look=14),arms=arms)
def boreal(w):
    """старик, но широко шагает: на каждый левый шаг ставит посох"""
    def arms(a,d,s,u,k):
        r=step_with(w,(u-.0)%1,(.38 if k==1 else .60),-.40,1.2,.62 if k==1 else .42,.38 if k==1 else .24,1.18,up=.24 if k==1 else .12)
        return dict(**r,left=((.17+.03*s,1.22+.02*d,.30),(1,-.7,-.2),(-.75,.15,.5),(-.1,1,.2)),free=('right',))
    return dict(run=dict(T=.72,A=.50,B=.62,duty=.38,kick=.24,knee=.10,low=-.185,hop=.045,lean=15,nod=3,yaw=12,roll=-3,wide=.12,sway=-3,toe=14,out=.35,heel=16,head=(-2,0,0),shift=.04),walk=dict(T=1.1,wide=.12,toe=14,roll=-2,sway=-2,lean=9),arms=arms)
def lance(w):
    """длинный пружинистый бег охотницы, копьё у плеча, готово к броску"""
    def arms(a,d,s,u,k): return dict(**w.right((-.34,1.60+.02*d*k,-.02+.05*a*k),(.10,-.05-.04*d*k,1),(0,1,.05),(-1,-.15,-.5)),left=mix_arm(pump(1,a,k,.08,.02),((.40,1.36,.34),(.7,-.8,-.2),(.1,.1,1),(-.3,.9,0)),.35))
    return dict(run=dict(T=.66,A=.44,B=.76,duty=.35,kick=.40,knee=.18,low=-.140,hop=.075,lean=11,nod=2,yaw=11,roll=3,turn=-10,twist=-4,wide=.08,sway=2,heel=6,push=58,head=(0,10,0)),walk=dict(turn=-8,head=(0,8,0)),arms=arms)
def mix_arm(a,b,k): return tuple(mix(x,y,k) for x,y in zip(a,b))
def rings(w):
    """раскинул руки и кренится, как птица"""
    def arms(a,d,s,u,k):
        h=lambda q:((q*(.50+.06*k),1.30+.13*q*s*k,-.02-.12*k-.04*q*a*k),(q*.3,-.3,-1),(q*1,-.15+.3*q*s*k,-.30),(0,.25,1));return dict(right=h(-1),left=h(1))
    return dict(run=dict(T=.62,A=.42,B=.70,duty=.33,kick=.44,knee=.16,low=-.135,hop=.065,lean=20,nod=2,yaw=10,roll=9,wide=.035,sway=-9,heel=-8,push=58,head=(-6,0,0),shift=.05),walk=dict(wide=.05,roll=4,sway=-4,shift=.04,heel=-4),arms=arms)
def pyre(w):
    """комета: посох горит позади, ладонь с искрой впереди"""
    def arms(a,d,s,u,k):
        return dict(**w.right((-.40,1.14+.03*d*k,-.22),(-.30-.08*s*k,.34+.10*d*k,-.90),(1,0,0),(-1,.3,-.3)),left=((.24-.05*k,1.26+.03*d,.38+.10*k+.03*a),(1,-.7,-.2),(-.15,.55,.80),(1,.35,0)))
    return dict(run=dict(T=.62,A=.44,B=.68,duty=.36,kick=.36,knee=.12,low=-.155,hop=.042,lean=23,nod=2,yaw=11,roll=2,turn=-14,twist=-6,wide=.09,sway=2,push=52,head=(-6,14,0)),walk=dict(turn=-10,twist=-4,lean=9,head=(0,10,0)),arms=arms)
def claymore(w):
    """меч волочит за собой двумя руками, готов рубануть с разбега"""
    def arms(a,d,s,u,k): return w.both((-.36,1.02+.03*d*k,-.04+.04*a*k),(-.44+.05*a*k,-.04+.06*d*k,-.88),(-.3,-.9,.1),.24,(-1,.2,-.4),(.5,-.8,.6))
    return dict(run=dict(T=.66,A=.46,B=.62,duty=.38,kick=.30,knee=.08,low=-.195,hop=.045,lean=24,nod=4,yaw=10,roll=-3,turn=-16,twist=-12,wide=.14,sway=-3,toe=12,out=.35,heel=12,shift=.04,head=(-6,24,0),push=50),walk=dict(turn=-14,twist=-10,wide=.14,lean=11,head=(-2,20,0),T=1.06),arms=arms)
def musket(w):
    """вороньи прыжки: колени высоко, голова кивает, мушкет наискось у груди"""
    def arms(a,d,s,u,k): return gun((-.23+.015*a*k,1.10+.025*d*k,.26),(.72,.46+.10*a*k,.42),(-.45,.85,.1))
    return dict(run=dict(T=.58,A=.38,B=.56,duty=.34,kick=.32,knee=.34,low=-.135,hop=.070,lean=20,nod=3,yaw=8,roll=2,wide=.09,sway=2,heel=-14,push=56,head=(-6,0,0),bob=9),walk=dict(kick=.14,knee=.12,heel=-8,bob=8,lean=10,T=.96),arms=arms)
# ---------- враги ----------
def rogue(w):
    """крадётся бегом: низко, топорик прячет за спиной"""
    def arms(a,d,s,u,k): return dict(**w.right((-.44,1.02,-.16+.06*a*k),(-.34,-.42,-.84),(-.3,.9,-.45),(-1,.3,-.5)),left=mix_arm(pump(1,a,k,.04),((.30,1.18,.46),(1,-.6,-.3),(-.3,.2,1),(-.4,.9,.2)),.55))
    return dict(run=dict(T=.50,A=.38,B=.44,duty=.42,kick=.24,knee=.06,low=-.24,hop=.022,lean=46,pitch=10,nod=2,yaw=12,roll=2,wide=.13,sway=2,toe=12,out=.45,head=(-24,0,0),look=8,push=44),walk=dict(low=-.16,lean=34,pitch=8,head=(-18,0,0),look=16,wide=.13,out=.4,T=.94,A=.26,B=.30),arms=arms)
def buckler(w):
    """прёт за щитом, топор занесён"""
    def arms(a,d,s,u,k): return dict(**w.right((-.46,1.38+.04*d*k,-.04),(-.30,.88+.06*d*k,-.30),(.1,.4,.9),(-1,-.35,-.3)),left=((.10+.03*a*k,1.14+.03*d*k,.44),(1,-.4,.2),(-1,0,.05),(-.1,1,-.25)))
    return dict(run=dict(T=.54,A=.36,B=.42,duty=.42,kick=.22,knee=.12,low=-.18,hop=.045,lean=22,nod=4,yaw=12,roll=-5,turn=-12,wide=.15,sway=-4,toe=12,out=.4,heel=14,shift=.04,head=(-6,10,0),push=42),walk=dict(low=-.08,lean=12,roll=-3,sway=-3,turn=-14,wide=.15,head=(-2,12,0),A=.25,B=.29),arms=arms)
def corpse(w):
    """волочит правую ногу, голова и клинок болтаются"""
    def arms(a,d,s,u,k): return dict(**w.right((-.42,1.00-.03*s,-.06+.10*S_(u-.12)*k),(-.36,-.30,-.50+.70*S_(u-.22)*k-.2),(-.2,-.9,.3),(-1,.1,-.4)),left=((.34+.05*s,1.16+.06*S_(2*u-.1)*k,.36+.05*s),(1,-.5,-.2),(-.6,-.5+.3*S_(2*u-.2),.4),(-.2,1,0)))
    return dict(run=dict(T=.62,A=.38,B=.44,duty=.43,kick=.24,knee=.10,low=-.165,hop=.020,once=.050,lean=24,nod=5,yaw=16,roll=-7,wide=.10,sway=-9,toe=2,out=.0,lame=.62,lift=.30,heel=8,shift=.05,head=(2,10,10),look=12,bob=8,push=44),
        walk=dict(T=1.1,A=.28,B=.32,lame=.60,lift=.35,once=.030,roll=-5,sway=-7,lean=18,bob=6,look=14,head=(2,8,10),nod=3),arms=arms)
def shiv(w):
    """семенит на полусогнутых, ножи врозь"""
    def arms(a,d,s,u,k):
        h=lambda q:((q*(.46+.03*k),1.10+.06*q*s*k,.16-.16*q*a*k),(q*.42,.36,.80),(q*-.4,-.4,.7),(q*1,-.1,-.5));r,l=h(-1),h(1);return dict(**w.right(*r),**w.left(*l))
    return dict(run=dict(T=.40,A=.32,B=.36,duty=.42,kick=.18,knee=.14,low=-.30,hop=.035,lean=36,nod=3,pitch=8,yaw=18,roll=-5,wide=.19,sway=-6,toe=24,out=.8,heel=-8,shift=.04,head=(-28,0,0),bob=4,push=40,shrug=(12,12)),walk=dict(T=.78,A=.22,B=.26,low=-.22,lean=30,pitch=6,wide=.19,out=.8,toe=24,head=(-24,0,0),look=14,sway=-4,shrug=(10,10)),arms=arms)
def sickle(w):
    """богомол: серпы подняты над плечами, шаг длинный и мягкий"""
    def arms(a,d,s,u,k):
        h=lambda q:((q*(.36+.02*s*q),1.50+.03*d*k,.12-.05*q*a*k),(q*.16,.55,.82),(q*-.3,-.8,.5),(q*1,-.3,-.2));r,l=h(-1),h(1);return dict(**w.right(*r),**w.left(*l))
    return dict(run=dict(T=.58,A=.42,B=.50,duty=.39,kick=.24,knee=.10,low=-.165,hop=.028,lean=22,nod=2,yaw=9,roll=2,wide=.05,sway=4,head=(-10,0,0),look=6,push=50),walk=dict(wide=.05,lean=9,sway=3,look=10),arms=arms)
def pot(w):
    """вразвалку под корзиной, горшок держит подальше от себя"""
    def arms(a,d,s,u,k): return dict(right=((-.46,1.46+.05*d*k,.20),(-1,-.6,-.2),(-.35,.75,.6),(.9,.2,.3)),left=((.17,1.24+.02*d*k,.20),(1,-.8,-.2),(-.2,.8,-.3),(-.9,.1,.3)))
    return dict(run=dict(T=.48,A=.28,B=.34,duty=.43,kick=.18,knee=.12,low=-.15,hop=.038,lean=20,nod=3,yaw=11,roll=-6,wide=.14,sway=-6,toe=16,out=.45,heel=8,shift=.05,head=(-8,-10,0),push=40),walk=dict(A=.22,B=.27,T=.92,roll=-4,sway=-5,wide=.14,toe=16,lean=14,shift=.04),arms=arms)
def wraps(w):
    """ковыляет на негнущихся ногах, руки тянутся вперёд"""
    def arms(a,d,s,u,k): return dict(left=((.20,1.34+.08*S_(u+.1)*k,.52+.06*a*k),(1,-.4,-.2),(-.1,.15+.3*S_(u)*k,1),(-1,.1,.1)),**w.right((-.42,1.06,.10-.10*a*k),(-.24,-.10,.96),(.3,-.9,-.1),(-1,-.2,-.6)))
    return dict(run=dict(T=.70,A=.38,B=.40,duty=.45,kick=.10,knee=.03,low=-.10,hop=.020,once=.018,lean=17,nod=3,yaw=16,roll=-9,wide=.13,sway=-9,toe=8,out=.05,lame=.8,lift=.6,heel=6,shift=.07,head=(0,0,8),bob=3,push=30),walk=dict(T=1.24,A=.25,B=.27,roll=-7,sway=-8,shift=.06,wide=.13,lame=.75,lift=.5,lean=12,push=18),arms=arms)
def club(w):
    """скачет боком, как мартышка: одна нога сразу за другой, дубина мотается за плечом"""
    def arms(a,d,s,u,k):
        e=C_(u-.24);return dict(**w.right((-.46,1.36+.06*e*k,-.02),(-.34,.80+.12*e*k,-.42),(.2,.4,.9),(-1,-.35,-.3)),left=((.46,1.16-.12*e*k,.30+.10*e*k),(1,-.2,-.5),(.1,.3,.9),(-.9,.2,0)))
    return dict(run=dict(T=.56,A=.42,B=.54,duty=.36,kick=.30,knee=.22,low=-.22,hop=0.,once=.115,apart=.20,lean=32,nod=10,pitch=8,yaw=5,roll=2,turn=-26,twist=8,wide=.17,sway=2,toe=18,out=.6,heel=-10,head=(-22,16,6),bob=6,push=46,shrug=(8,8)),
        walk=dict(T=.84,A=.24,B=.28,low=-.18,lean=26,pitch=8,turn=-18,wide=.17,out=.6,toe=18,head=(-20,12,4),look=16,hop=.020,duty=.56,kick=.14,knee=.10),arms=arms)
def poach(w):
    """пригнулся, лук перед собой, стрела у тетивы"""
    def arms(a,d,s,u,k): return bow((.20,1.10+.02*d*k,.46+.02*a*k),(-.30,-.35-.04*d*k,.88),(-1,.55,.1),.10)
    return dict(run=dict(T=.50,A=.34,B=.38,duty=.42,kick=.24,knee=.08,low=-.21,hop=.026,lean=34,pitch=6,nod=2,yaw=9,roll=2,turn=-14,twist=-6,wide=.12,sway=2,toe=10,out=.35,head=(-14,16,0),look=6,push=44),walk=dict(low=-.13,lean=19,turn=-14,twist=-6,head=(-10,16,0),look=12,A=.25,B=.29,T=.94,out=.35),arms=arms)
def hexer(w):
    """ковыляет, тычет посохом в землю на каждый второй шаг"""
    def arms(a,d,s,u,k):
        r=step_with(w,u,.44 if k==1 else .60,-.36,1.1,.50 if k==1 else .40,.24 if k==1 else .20,1.16,up=.20 if k==1 else .10)
        return dict(**r,left=((.34,1.14+.05*S_(2*u)*k,.34),(1,-.3,-.4),(-.1,.2,1),(-.9,.3,0)),free=('right',))
    return dict(run=dict(T=.56,A=.30,B=.36,duty=.44,kick=.18,knee=.10,low=-.175,hop=.018,once=.034,lean=30,nod=5,yaw=13,roll=-5,wide=.11,sway=-6,toe=10,out=.3,lame=.8,lift=.7,shift=.05,head=(-14,0,4),bob=6,look=6,push=40),walk=dict(T=1.0,A=.24,B=.28,low=-.10,lean=24,lame=.8,lift=.7,once=.02,roll=-4,sway=-5,head=(-12,0,4),bob=5,look=14),arms=arms)
def pebble(w):
    """каменный малыш: топочет часто-часто, тяжёлые кулаки болтаются"""
    def arms(a,d,s,u,k):
        h=lambda q:((q*(.44+.04*k),.98+.10*max(0,-q*a)*k,.10-.30*q*a*k),(q*1,.1,-.5),(q*-.1,-.7,.7),(q*-.6,.5,.5));return dict(right=h(-1),left=h(1))
    return dict(run=dict(T=.46,A=.28,B=.34,duty=.40,kick=.18,knee=.18,low=-.16,hop=.055,lean=16,nod=5,yaw=16,roll=-8,wide=.15,sway=-8,toe=14,out=.4,heel=6,shift=.05,head=(-4,0,0),bob=4,push=40),walk=dict(T=.80,A=.24,B=.28,wide=.15,toe=14,out=.4,roll=-6,sway=-6,shift=.045,bob=3),arms=arms)
KIND=dict(Blades=blades,Maul=maul,Archer=archer,Leaf=leaf,Arbalest=arbalest,Boreal=boreal,Lance=lance,Rings=rings,Pyre=pyre,Claymore=claymore,Musket=musket,Rogue=rogue,Buckler=buckler,Corpse=corpse,Shiv=shiv,Sickle=sickle,Pot=pot,Wraps=wraps,Club=club,Poach=poach,Hex=hexer,Pebble=pebble)
def one(n):
    from build_rigs import human
    from anims import saver
    rig=human()[1];C={};fin=saver(rig,C);strides(rig,lambda m,c,*a,**k:fin(m,c,*a,gr=False,**k),[n]);out=[]
    for m,c in C.items():
        F=np.array([[fk(rig,q,p)[0][rig.i('Foot'+s)] for s in('.L','.R')] for q,p in zip(c['q'],c['p'])]);Q=c['q'][1:];P=c['q'][:-1];j=np.degrees(2*np.arccos(np.clip(np.abs((Q*P).sum(-1)),0,1)))
        dz=np.diff(F[:,:,2],axis=0)/(c['T']/(len(c['q'])-1));st=[-dz[(F[:-1,k,1]<.09)&(F[1:,k,1]<.09),k] for k in(0,1)];bad=[(rig.names[b],int(j[:,b].argmax()),int(j[:,b].max())) for b in range(j.shape[1]) if j[:,b].max()>46]
        out.append(f"{m} шаг {c['stride']:.2f} T {c['T']} стопа на земле {[(round(float(x.min()),1),round(float(x.max()),1)) if len(x) else None for x in st]} рывки {bad}")
    return C,out
if __name__=='__main__':
    # проверка: едет ли стопа вместе с землёй и нет ли рывков; первым словом — куда сложить клипы для просмотра
    import sys
    from concurrent.futures import ProcessPoolExecutor
    from emdl import write_anims
    from build_rigs import human
    C={}
    for c,o in ProcessPoolExecutor(4).map(one,sys.argv[2:] or HEROES+FOES): C.update(c);print('\n'.join(o))
    write_anims(sys.argv[1],human()[1],C)
