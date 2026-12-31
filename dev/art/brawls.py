"""Звери в бою: у каждого вида своя боевая стойка, своё вздрагивание и свои удары, а у мирных своя настороженность.
Берёт готовые модель и клипы и дописывает движения в файл клипов, поэтому запускается последним, после moves.py, paces.py и own.py.
Повторный запуск заменяет дописанное. Запуск: OUT=ПАПКА python brawls.py [имена]

Движение задано числами по времени, а лапы ставит на землю обратная кинематика: сколько бы тело ни качалось, стопы не едут.
Всё меряется в высотах плеча. Ключ: (секунда, что меняется против стойки, как разгоняться до следующего: i — рывком, o — с ходу)."""
from paces import *
from scipy.spatial.transform import Slerp
from scipy.interpolate import PchipInterpolator
BODY=('dy','dz','dx','pitch','roll','yaw','flex','s1','s2','s3','neck','head','look','tilt','t1','t2','t3','lift','ear','spin','ax','ay','az','wide','rx','ry','rz','hx','hy','wx','wy','wz')
FEET=tuple(k+c for k in LEGS for c in 'xyzth')          # вбок наружу, вверх, вперёд, носок вниз, пятка вверх
ALL=BODY+FEET
LAG=dict(t2=.05,t3=.10,ear=.04,look=.02,tilt=.03,head=.015,hx=.05,hy=.04)
FLIP=('dx','roll','yaw','s1','s2','s3','look','tilt','t1','t2','t3','spin','ax')
def mir(d):
    """то же в другую сторону"""
    o={}
    for k,v in d.items():
        if k in FLIP: v=-v
        elif k in FEET: k=k[0]+('R' if k[1]=='L' else 'L')+k[2:]
        o[k]=v
    return o
def other(ks): return [(k[0],mir(k[1]),*k[2:]) for k in ks]
def frame(B,p):
    r=B.r;z=B.body(p['dy'],p['dz'],p['pitch'],p['roll'],p['yaw'],p['flex'],(p['s1'],p['s2'],p['s3']),p['neck'],p['head'],p['look'],p['tilt'],(p['t1'],p['t2'],p['t3']),p['lift'],p['dx'])
    for sd in('.L','.R'):
        if p['ear'] and 'Ear1'+sd in r.names: z.turn('Ear1'+sd,E(-p['ear']))
    for k,(sd,back) in LEGS.items():
        a=[p[k+c] for c in 'xyzth'];B.ik(z,k,B.foot[k]+np.array([a[0] if sd=='.L' else -a[0],max(0,a[1]),a[2]])*B.h,a[3],a[4],p['wide'])
    if 'Rider' in r.names: seat(z,E(p['rx'],p['ry'],p['rz']),E(p['hx'],p['hy']),E(p['wx'],p['wy'],p['wz']))
    if p['spin']: Q=E(0,p['spin']);z.p=Q.apply(r.pos[0]+z.p)-r.pos[0];z.q[0]=Q*z.q[0]
    z.p=z.p+np.array([p['ax'],p['ay'],p['az']])*B.h;return z.out()
def bake(B,T,at,loop=False,hit=0.,fps=24):
    n=int(round(T*fps))+1;q=[];p=[]
    for i in range(n): a,c=frame(B,at(i/(n-1)*T));q.append(a);p.append(c)
    return dict(T=T,q=np.array(q),p=np.array(p),loop=loop,hit=hit/T if T else 0)
def stand(B,G,T,fn):
    """стойка: fn(u) — что качается вокруг неё; хвост и голова запаздывают"""
    def at(t):
        d=dict.fromkeys(ALL,0.);d.update(G);v={}
        for k in ALL:
            w=fn(((t-LAG.get(k,0))/T)%1).get(k)
            if w is not None: d[k]+=w
        return d
    return bake(B,T,at,True)
def blow(B,G,ks,hit):
    """удар из стойки в стойку: где число не названо, оно как в стойке"""
    t=np.array([k[0] for k in ks]);T=t[-1];e=[k[2] if len(k)>2 else 's' for k in ks];used=set().union(*(k[1] for k in ks));F={}
    for k in used: F[k]=PchipInterpolator(t,[d[1].get(k,G.get(k,0.)) for d in ks])
    def warp(x):
        x=float(np.clip(x,0,T));i=min(len(t)-2,int(np.searchsorted(t,x,side='right'))-1);u=(x-t[i])/(t[i+1]-t[i]);u=u**1.8 if e[i]=='i' else 1-(1-u)**1.8 if e[i]=='o' else u;return t[i]+u*(t[i+1]-t[i])
    def at(x):
        d=dict.fromkeys(ALL,0.);d.update(G)
        for k,f in F.items(): d[k]=float(f(warp(x-LAG.get(k,0))))
        return d
    return bake(B,T,at,False,hit)
def flinch(B,G,side=1,k=1.,T=.42,**more):
    """вздрогнул: отдёрнул голову, присел и попятился"""
    a=dict(dz=G.get('dz',0)-.24*k,dy=G.get('dy',0)-.10*k,pitch=G.get('pitch',0)+6*k,roll=G.get('roll',0)+7*k,yaw=G.get('yaw',0)-7*k,neck=G.get('neck',0)-12*k,head=G.get('head',0)+16*k,look=34*k,tilt=20*k,ear=62,s2=-8*k,s3=-8*k,t1=16*k,t2=22*k,t3=22*k,FLy=.14*k,FLz=G.get('FLz',0)-.12*k,FLt=30*k);a.update(more)
    b={q:G.get(q,0)+(v-G.get(q,0))*.45 for q,v in a.items()};b.update(FLy=0,FLt=0);a,b=(mir(a),mir(b)) if side<0 else (a,b)
    return blow(B,G,[(0,{}),(.085,a,'o'),(.21,b),(T,{})],0)
W=lambda *a:dict(*a)
G_=lambda **k:k
# ---------- хищники ----------
def snap(far=.62,shake=1.):
    """припал, выстрелил вперёд и рвёт, мотая головой"""
    return [(0,{}),(.17,G_(dy=-.36,dz=-.30,pitch=-9,neck=22,head=-24,flex=16,ear=64,t1=0,lift=8,FLz=.02,FRz=-.02)),
        (.26,G_(dy=-.34,dz=-.30,pitch=-7,neck=20,head=-24,flex=18,ear=64,lift=6),'i'),
        (.39,G_(dy=.02,dz=.10,az=far,ay=.10,pitch=9,neck=6,head=2,flex=-20,ear=70,lift=26,FLz=.42,FLy=.16,FLt=26,FRz=.34,FRy=.06,FRt=20,BLz=-.42,BLh=50,BLy=.02,BRz=-.52,BRh=58,BRy=.05)),
        (.50,G_(dy=-.20,dz=.04,az=far,ay=0,pitch=-8,neck=34,head=6,look=22*shake,tilt=30*shake,flex=4,ear=66,t1=-14,t2=-18,t3=-20,FLz=.22,FRz=.14,BLz=-.12,BRz=-.22)),
        (.60,G_(dy=-.24,dz=-.06,az=far,pitch=-9,neck=30,head=-4,look=-26*shake,tilt=-30*shake,yaw=-6,t1=18,t2=22,t3=24,FLz=.22,FRz=.14,BLz=-.12,BRz=-.22)),
        (.70,G_(dy=-.20,dz=-.10,az=far,pitch=-7,neck=26,head=-8,look=16*shake,tilt=18*shake,yaw=4,FLz=.22,FRz=.14,BLz=-.12,BRz=-.22)),
        (.84,G_(dy=-.06,az=far*.45,ay=.10,pitch=4,neck=24,head=-14,look=0,tilt=0,FLy=.10,FRy=.08,FLt=30,FRt=30)),(1.02,{})],.40
def flank(k=1.):
    """заходит сбоку, выгибается дугой и хватает снизу, вывернув голову"""
    return [(0,{}),(.17,G_(dy=-.30,dz=-.16,dx=.12*k,yaw=16*k,s1=8*k,s2=10*k,s3=10*k,look=26*k,tilt=-14*k,neck=22,head=-14,ear=60,t1=-22*k,t2=-28*k,t3=-28*k,BRz=.02,FRz=.10,FRx=.05)),
        (.27,G_(dy=-.34,dz=-.18,dx=.14*k,yaw=18*k,s1=9*k,s2=12*k,s3=12*k,look=28*k,tilt=-16*k,neck=22,head=-14,ear=64,t1=-24*k,t2=-30*k,t3=-30*k),'i'),
        (.40,G_(dy=-.26,dz=.14,az=.40,ax=.16*k,yaw=-12*k,s1=-11*k,s2=-14*k,s3=-14*k,look=-30*k,tilt=50*k,neck=36,head=2,roll=9*k,ear=70,t1=26*k,t2=32*k,t3=34*k,lift=10,FLz=.34,FLx=.16,FRz=.10,BLz=-.24,BRz=-.30,BLh=26,BRh=34)),
        (.52,G_(dy=-.20,dz=.06,az=.40,ax=.16*k,yaw=-14*k,s1=-12*k,s2=-14*k,s3=-14*k,look=-34*k,tilt=58*k,neck=14,head=-16,roll=11*k,ear=68,FLz=.34,FLx=.16,FRz=.10,BLz=-.24,BRz=-.30,BLh=20,BRh=28)),
        (.68,G_(dy=-.28,dz=-.18,az=.34,ax=.12*k,yaw=2*k,look=8*k,tilt=22*k,neck=36,head=-10,t1=-14*k,t2=-18*k,t3=-20*k,FLz=.26,FLx=.12,FRz=.06,BLz=-.20,BRz=-.26)),
        (.84,G_(az=.14,ax=.05*k,ay=.05,FLy=.10,BRy=.08,FLt=26,BRt=20)),(1.02,{})],.41
def pounced(up=.40,far=.52):
    """прыгнул на грудь передними лапами и сползает, раздирая когтями"""
    return [(0,{}),(.16,G_(dy=-.42,dz=-.26,pitch=-12,neck=18,head=-22,flex=20,ear=60,lift=4)),(.24,G_(dy=-.44,dz=-.28,pitch=-10,neck=16,head=-22,flex=22,ear=64,lift=2),'i'),
        (.40,G_(dy=.10,dz=.06,az=far,ay=up,pitch=36,flex=-14,neck=16,head=16,ear=70,lift=-10,FLy=.95,FLz=.52,FLx=.10,FLt=-34,FRy=.78,FRz=.56,FRx=.10,FRt=-30,BLz=-.30,BLh=48,BLt=30,BRz=-.38,BRh=54,BRt=34)),
        (.50,G_(dy=.04,dz=.10,az=far,ay=up*.42,pitch=26,flex=2,neck=40,head=20,tilt=16,ear=70,FLy=.56,FLz=.58,FLt=-10,FRy=.34,FRz=.62,FRt=0,BLz=-.16,BRz=-.24,BLh=20,BRh=24)),
        (.62,G_(dy=-.30,dz=0,az=far,ay=0,pitch=-10,flex=10,neck=36,head=0,tilt=-14,look=-10,FLz=.26,FRz=.18,BLz=-.02,BRz=-.10,lift=24)),
        (.78,G_(dy=-.22,az=far*.8,pitch=-8,neck=30,head=-12,FLz=.2,FRz=.12)),(.92,G_(dy=-.08,az=far*.32,ay=.08,FLy=.10,FRy=.08,FLt=26,FRt=26)),(1.06,{})],.41
def wolfish(B,far=.62,low=0.):
    G=G_(dy=-.10-low,dz=-.10,pitch=13,neck=10,head=-40,ear=6,lift=14,FLx=.16,FLz=.20,FRx=.16,FRz=.0,BLx=.10,BLz=.10,BRx=.10,BRz=-.10)
    sway=lambda u:dict(dx=.07*s_(u),yaw=4*s_(u),roll=-3*s_(u),look=-7*s_(u),neck=3*c_(2*u),dy=.025*c_(2*u),t1=10*s_(u),t2=14*s_(u),t3=16*s_(u),head=-2*c_(2*u+.1))
    return G,stand(B,G,1.5,sway)
def wolf(B): G,g=wolfish(B);return dict(Guard=g,HitGuard=flinch(B,G),Lunge=blow(B,G,*snap()),Flank=blow(B,G,*flank()),Leap=blow(B,G,*pounced()))
def snowwolf(B): G,g=wolfish(B,low=.04);return dict(Guard=g,HitGuard=flinch(B,G,-1),Flank=blow(B,G,*flank(-1.)),Leap=blow(B,G,*pounced(.46,.58)),Lunge=blow(B,G,*snap(.70)))
def hound(B):
    """адский пёс: голова маятником у самой земли; полосует лапами крест-накрест, а схватив, треплет"""
    G=G_(dy=-.16,dz=-.06,pitch=8,neck=22,head=-46,ear=18,lift=24,FLx=.22,FLz=.20,FRx=.22,FRz=.06,BLx=.10,BLz=.04,BRx=.10,BRz=-.12)
    g=stand(B,G,1.9,lambda u:dict(look=20*s_(u),dx=.06*s_(u+.04),tilt=-8*s_(u),roll=3*s_(u),dy=.03*c_(2*u),neck=5*c_(2*u),t1=-8*s_(u),t2=-14*s_(u),t3=-18*s_(u),lift=6*s_(2*u)))
    claws=[(0,{}),(.18,G_(dy=-.06,dz=-.22,pitch=26,yaw=-14,neck=8,head=0,look=12,roll=-6,ear=66,FRy=1.0,FRz=.30,FRx=.36,FRt=10,FLy=.42,FLz=.26,FLt=34,wide=.6)),(.27,G_(dy=-.05,dz=-.24,pitch=29,yaw=-16,neck=6,head=0,look=14,roll=-7,ear=68,FRy=1.10,FRz=.30,FRx=.38,FRt=6,FLy=.50,FLz=.28,FLt=34,wide=.6),'i'),
        (.40,G_(dy=-.02,dz=.18,az=.26,pitch=14,yaw=14,neck=18,head=4,look=-8,roll=6,FRy=.56,FRz=.86,FRx=-.18,FRt=20,FLy=.34,FLz=.20,FLx=.24,wide=.4)),
        (.49,G_(dy=.0,dz=.16,az=.30,pitch=18,yaw=12,neck=14,look=-14,roll=7,FRy=.10,FRz=.52,FRx=-.10,FLy=1.0,FLz=.44,FLx=.36,FLt=8,wide=.6),'i'),
        (.60,G_(dy=-.10,dz=.24,az=.34,pitch=4,yaw=-14,neck=28,head=2,look=10,roll=-6,FRz=.34,FRx=-.02,FLy=.42,FLz=.86,FLx=-.18,FLt=20)),
        (.72,G_(dy=-.28,dz=.10,az=.32,pitch=-10,yaw=-10,neck=36,head=-10,FRz=.2,FLz=.40,FLx=-.05)),(.88,G_(az=.14,ay=.06,FLy=.10,FRy=.10,FLt=26,FRt=26)),(1.04,{})],.41
    return dict(Guard=g,HitGuard=flinch(B,G,1,1.1),Claws=blow(B,G,*claws),Maul=blow(B,G,*snap(.58,1.6)),Flank=blow(B,G,*flank()))
def boar(B):
    """кабан: рыло у земли, роет копытом; поддевает клыками вправо и влево и таранит всем телом"""
    G=G_(dy=-.06,dz=-.04,pitch=10,neck=4,head=-36,lift=62,FLx=.18,FLz=.12,FRx=.18,FRz=.0,BLx=.09,BLz=.05,BRx=.09,BRz=-.10)
    def idle(u):
        v=(u*2)%1;on=u<.5;m=np.sin(pi*v)**2 if on else 0;return dict(dz=.05*s_(u*2),neck=5*s_(u*2+.1),head=-4*s_(u*2+.1),look=8*s_(u),dx=.03*s_(u),FRy=.26*np.sin(pi*min(1,v/.45)) if on and v<.45 else 0,FRz=(.24*sm(v,0,.45)-.46*sm(v,.45,.9)+.22*sm(v,.9,1)) if on else 0,FRt=44*np.sin(pi*min(1,v/.45)) if on and v<.45 else 0,roll=-2.5*m,t1=26*s_(u*4))
    hook=[(0,{}),(.17,G_(dy=-.24,dz=-.30,pitch=-10,yaw=-10,neck=44,head=20,look=-16,tilt=16,roll=-4,s3=-8,lift=80)),(.26,G_(dy=-.26,dz=-.32,pitch=-10,yaw=-11,neck=46,head=22,look=-18,tilt=18,roll=-4,s3=-9,lift=84),'i'),
        (.41,G_(dy=.02,dz=.20,az=.46,pitch=16,yaw=12,neck=-18,head=-30,look=20,tilt=-34,roll=-10,s3=10,flex=-8,lift=40,FLy=.10,FLz=.24,FLt=30,FRy=.20,FRz=.30,FRt=36,BLz=-.24,BLh=34,BRz=-.30,BRh=40)),
        (.52,G_(dy=.0,dz=.16,az=.48,pitch=12,yaw=16,neck=-26,head=-34,look=30,tilt=-46,roll=-12,s3=12,lift=40,FLz=.20,FRy=.06,FRz=.26,BLz=-.20,BRz=-.26,BLh=20,BRh=26)),
        (.70,G_(dy=-.14,dz=0,az=.42,pitch=-6,yaw=4,neck=20,head=0,look=6,tilt=-8,FLz=.12,FRz=.10,BLz=-.06,BRz=-.14)),(.86,G_(az=.16,ay=.05,FLy=.08,FRy=.08,BLy=.05)),(1.02,{})],.42
    ram_=[(0,{}),(.18,G_(dy=-.16,dz=-.42,pitch=-4,neck=38,head=22,flex=14,lift=84,FRy=.16,FRz=-.16,FRt=40)),(.26,G_(dy=-.20,dz=-.46,pitch=-6,neck=40,head=24,flex=16,lift=88),'i'),
        (.40,G_(dy=-.02,dz=.06,az=.78,ay=.10,pitch=-4,neck=24,head=16,flex=-14,lift=60,FLz=-.30,FLy=.20,FLt=60,FRz=-.22,FRy=.26,FRt=60,BLz=-.40,BLy=.10,BLh=50,BRz=-.46,BRy=.14,BRh=54)),
        (.47,G_(dy=-.10,dz=-.16,az=.72,ay=.12,pitch=-16,neck=30,head=30,flex=16,lift=80,FLz=.24,FRz=.16,BLz=.10,BLy=.16,BRz=.02,BRy=.22)),
        (.60,G_(dy=-.20,dz=-.10,az=.58,ay=0,pitch=-9,neck=26,head=10,FLz=.20,FRz=.12,look=-12,tilt=-10)),(.74,G_(dy=-.10,az=.46,look=14,tilt=12,pitch=-4,neck=16,FLz=.10)),(.90,G_(az=.18,ay=.06,FLy=.09,FRy=.07,BRy=.05)),(1.08,{})],.41
    return dict(Guard=stand(B,G,1.6,idle),HitGuard=flinch(B,G,1,.8,lift=90),Tusk=blow(B,G,*hook),TuskL=blow(B,G,other(hook[0]),hook[1]),Ram=blow(B,G,*ram_))
def bear(B):
    """медведь в бою встаёт на дыбы: морда смотрит на отряд сверху вниз, лапы наготове; оплеухи справа и слева, потом валится на всех обеими лапами"""
    P=dict(az=.30,wide=.8);G=G_(dy=-.02,dz=-.10,pitch=46,neck=5,head=-19,ear=24,FLx=.62,FLy=2.20,FLz=-.12,FLt=-66,FRx=.58,FRy=2.00,FRz=-.02,FRt=-54,BLx=.10,BLz=.05,BRx=.10,BRz=-.05,**P)
    g=stand(B,G,2.4,lambda u:dict(dx=.10*s_(u),roll=6*s_(u),yaw=5*s_(u+.2),look=12*s_(u+.1),tilt=-7*s_(u),neck=4*c_(2*u),dy=.03*c_(2*u),pitch=2*s_(2*u),FLy=.16*s_(u),FRy=-.16*s_(u),FLz=.12*s_(u+.1),FRz=-.12*s_(u+.1),FLt=-10*s_(u),FRt=10*s_(u)))
    cuff=[(0,{}),(.24,G_(dy=.04,dz=-.16,dx=.12,pitch=54,yaw=-20,roll=-9,neck=8,head=-16,look=16,s2=-7,s3=-9,ear=50,FRy=2.52,FRz=-.42,FRx=.86,FRt=-70)),(.36,G_(dy=.05,dz=-.18,dx=.14,pitch=56,yaw=-23,roll=-10,neck=8,head=-16,look=18,s2=-8,s3=-11,ear=56,FRy=2.62,FRz=-.50,FRx=.92,FRt=-76),'i'),
        (.52,G_(dy=-.08,dz=.10,dx=.04,az=.30,pitch=34,yaw=15,roll=6,neck=12,head=-16,look=-10,s2=8,s3=10,FRy=1.10,FRz=.66,FRx=-.06,FRt=20)),
        (.64,G_(dy=-.12,dz=.12,dx=.0,az=.26,pitch=31,yaw=23,roll=9,neck=14,head=-18,look=-16,s2=10,s3=12,FRy=.72,FRz=.42,FRx=-.50,FRt=36)),(.84,G_(dy=-.10,dz=.02,az=.28,pitch=36,yaw=10,neck=10,FRy=.95,FRz=.30,FRx=-.10)),(1.04,G_(pitch=42,FRy=1.60,FRz=.20,FRx=.30,FRt=-20)),(1.22,{})],.53
    hug=[(0,{}),(.24,G_(dy=.06,dz=-.18,pitch=60,neck=4,head=-22,ear=56,FLy=2.60,FLz=-.40,FLx=.66,FLt=-70,FRy=2.60,FRz=-.40,FRx=.66,FRt=-70)),(.36,G_(dy=.08,dz=-.20,pitch=64,neck=2,head=-24,ear=60,FLy=2.72,FLz=-.50,FLx=.66,FLt=-78,FRy=2.72,FRz=-.50,FRx=.66,FRt=-78),'i'),
        (.52,G_(dy=-.10,dz=.10,az=.16,pitch=26,neck=12,head=-20,FLy=.40,FLz=.74,FLx=.02,FLt=24,FRy=.40,FRz=.74,FRx=.02,FRt=24)),
        (.62,G_(dy=-.18,dz=.06,az=.04,pitch=15,neck=4,head=-26,tilt=10,look=8,FLy=.02,FLz=.56,FLx=.02,FLt=0,FRy=.02,FRz=.56,FRx=.02,FRt=0)),
        (.80,G_(dy=-.16,dz=.04,az=.04,pitch=16,neck=2,head=-26,tilt=-6,look=-6,FLy=.02,FLz=.50,FLt=0,FRy=.02,FRz=.50,FRt=0,FLx=.06,FRx=.06)),(1.02,G_(dy=-.04,pitch=34,FLy=1.3,FLz=.30,FLx=.4,FLt=-30,FRy=1.1,FRz=.34,FRx=.4,FRt=-24)),(1.26,{})],.53
    return dict(Guard=g,HitGuard=flinch(B,G,1,.7,T=.5,FLy=1.9,FRy=1.75),Cuff=blow(B,G,*cuff),CuffL=blow(B,G,other(cuff[0]),cuff[1]),Hug=blow(B,G,*hug))
def lizardly(B,G,rider=False):
    """ящер стоит дугой, хвост взведён сбоку, брюхо у земли"""
    return stand(B,G,1.8,lambda u:dict(s1=5*s_(u),s2=6*s_(u-.05),s3=6*s_(u-.1),look=-10*s_(u-.1),dx=.08*s_(u),roll=4*s_(u),dy=.03*c_(2*u),neck=4*c_(2*u),t1=-16*s_(u-.1),t2=-20*s_(u-.15),t3=-24*s_(u-.2),**(dict(rz=-6*s_(u),rx=2*c_(2*u),hy=10*s_(u-.1),wx=4*s_(2*u),wz=-4*s_(u)) if rider else {})))
LIZARD=G_(dy=-.16,dz=-.04,pitch=20,neck=-14,head=-30,lift=16,FLx=.34,FLz=.12,FRx=.34,FRz=-.12,BLx=.32,BLz=-.06,BRx=.32,BRz=.10,wide=1.5)
def lash(k=1.,**rider):
    """разворот на месте и хвостом с размаху; на обороте лапы частят"""
    n=8;o=[(0,{}),(.14,G_(dy=-.30,spin=26*k,s1=-8*k,s2=-9*k,s3=-9*k,look=-26*k,t1=-26*k,t2=-34*k,t3=-40*k,lift=4,**{q:v*.6 for q,v in rider.items()}),'i')]
    for i in range(n):
        u=i/(n-1);o.append((.22+.34*u,G_(dy=-.20+.05*(i%2),spin=(10-330*sm(u,-.05,1.0))*k,s1=9*k,s2=10*k,s3=10*k,look=30*k,t1=38*k,t2=44*k,t3=50*k,lift=6,roll=-8*k,FLy=.20*(i%2),FRy=.20*(1-i%2),BLy=.18*(1-i%2),BRy=.18*(i%2),**rider),'l'))
    return o+[(.72,G_(dy=-.26,spin=-352*k,t1=-14*k,t2=-26*k,t3=-34*k,look=-8*k)),(1.05,G_(spin=-360*k))],.40
def chomp(k=1.,far=.62,**rider):
    """стелется и хватает сбоку, прокручивая голову"""
    return [(0,{}),(.16,G_(dy=-.26,dz=-.34,yaw=12*k,s1=12*k,s2=14*k,s3=14*k,look=16*k,neck=2,head=4,t1=-26*k,t2=-30*k,t3=-34*k,**{q:-v*.4 for q,v in rider.items()})),(.25,G_(dy=-.28,dz=-.38,yaw=13*k,s1=13*k,s2=15*k,s3=15*k,look=18*k,neck=2,head=4,t1=-28*k,t2=-34*k,t3=-38*k,**{q:-v*.5 for q,v in rider.items()}),'i'),
        (.40,G_(dy=-.12,dz=.26,az=far,pitch=10,yaw=-8*k,s1=-10*k,s2=-12*k,s3=-12*k,look=-14*k,neck=-10,head=14,t1=24*k,t2=30*k,t3=36*k,FLz=.55,FLy=.14,FRz=.30,BLz=-.42,BRz=-.30,**rider)),
        (.50,G_(dy=-.20,dz=.20,az=far,pitch=-2,look=-22*k,tilt=52*k,neck=10,head=6,s2=-12*k,s3=-14*k,t1=-20*k,t2=-26*k,t3=-32*k,FLz=.45,FRz=.25,BLz=-.36,BRz=-.20,**{q:v*.8 for q,v in rider.items()})),
        (.62,G_(dy=-.16,dz=.10,az=far,look=16*k,tilt=-46*k,neck=0,s2=10*k,s3=12*k,t1=22*k,t2=28*k,t3=34*k,FLz=.35,FRz=.2,BLz=-.3,BRz=-.16,**{q:v*.4 for q,v in rider.items()})),
        (.80,G_(az=far*.5,FRy=.12,BLy=.12,tilt=10*k)),(1.0,{})],.41
def basking(B,rider=False):
    """ящера никто не тревожит: лежит на брюхе, перёд приподнят, лениво водит мордой и хвостом"""
    G=G_(dy=-.30,dz=.0,pitch=13,neck=-10,head=-20,lift=10,FLx=.34,FLz=.06,FRx=.34,FRz=-.06,BLx=.32,BLz=.0,BRx=.32,BRz=.06,wide=1.5)
    return stand(B,G,4.8,lambda u:dict(look=24*env(u,.08,.20,.34,.46)-22*env(u,.54,.66,.80,.92),tilt=7*env(u,.08,.20,.34,.46)-7*env(u,.54,.66,.80,.92),dy=.022*s_(3*u),pitch=1.6*s_(3*u),neck=3*s_(3*u+.1),t1=9*s_(u-.1),t2=14*s_(u-.2),t3=18*s_(u-.3),**(dict(rx=2*s_(3*u),hy=22*env(u,.30,.40,.52,.60)-18*env(u,.72,.80,.90,.97)) if rider else {})))
def varan(B): return dict(Calm=basking(B),Guard=lizardly(B,LIZARD),HitGuard=flinch(B,LIZARD,1,1.),Chomp=blow(B,LIZARD,*chomp()),Lash=blow(B,LIZARD,*lash()),ChompL=blow(B,LIZARD,*chomp(-1.,.7)))
def salamander(B):
    """огненная саламандра приподнялась на передних, раздувает горло и плюёт то прямо, то с разворота"""
    G=dict(LIZARD,dy=-.26,pitch=22,neck=-16,head=-26,FLx=.24,FRx=.24,FLz=.04,FRz=-.14)
    g=stand(B,G,1.6,lambda u:dict(look=16*s_(u),tilt=-8*s_(u),neck=5*s_(2*u),pitch=2*s_(2*u+.1),s2=5*s_(u),s3=6*s_(u),t1=-16*s_(u-.1),t2=-22*s_(u-.2),t3=-28*s_(u-.3),dx=.05*s_(u)))
    out=[(0,{}),(.20,G_(dz=-.22,dy=-.24,pitch=24,neck=-26,head=-18,lift=30,flex=-10)),(.34,G_(dz=-.28,dy=-.22,pitch=28,neck=-34,head=-22,lift=36,flex=-14),'i'),(.46,G_(dz=.24,dy=-.30,pitch=-2,neck=14,head=-8,lift=-6,flex=14,FLz=.24,FRz=.02)),(.58,G_(dz=.18,dy=-.30,pitch=2,neck=6,head=-10,lift=6)),(.76,G_(dz=.04,neck=-14,head=2)),(1.05,{})],.44
    side=[(0,{}),(.20,G_(dz=-.12,yaw=20,s1=10,s2=12,s3=12,look=34,tilt=-14,neck=-20,head=-12,t1=-30,t2=-36,t3=-40)),(.32,G_(dz=-.16,yaw=24,s1=12,s2=14,s3=14,look=42,tilt=-18,neck=-26,head=-14,t1=-34,t2=-40,t3=-46),'i'),(.46,G_(dz=.18,dy=-.32,yaw=-4,s1=-4,s2=-6,s3=-6,look=-4,tilt=10,neck=10,head=-6,t1=26,t2=34,t3=40,FLz=.2)),(.60,G_(dz=.12,dy=-.32,yaw=-16,s2=-10,s3=-10,look=-26,tilt=16,neck=4,head=-8,t1=24,t2=30,t3=36)),(.80,G_(look=-6)),(1.05,{})],.45
    return dict(Calm=basking(B),Guard=g,HitGuard=flinch(B,G,1,1.),Spit=blow(B,G,*out),SpitSide=blow(B,G,*side))
def courser(B):
    """гиена под седлом приседает и скалится, седок держит саблю над головой: рубит наотмашь, рубит с другой руки в наскоке и травит гиену"""
    G=G_(dy=-.14,dz=.0,pitch=-6,neck=34,head=-22,ear=40,lift=10,FLx=.12,FLz=.10,FRx=.12,FRz=-.06,BLx=.07,BRx=.07,BRz=-.12,rx=12,wx=-34,wz=-8)
    g=stand(B,G,1.3,lambda u:dict(dy=.05*c_(2*u),dx=.07*s_(u),yaw=4*s_(u),roll=-3*s_(u),look=-9*s_(u),neck=4*c_(2*u+.1),t1=8*s_(u),t2=12*s_(u),t3=14*s_(u),rx=4*c_(2*u+.15),rz=6*s_(u),hy=-8*s_(u),wx=10*s_(2*u),wz=16*s_(u+.1)))
    hewn=[(0,{}),(.18,G_(dy=-.02,dz=-.16,pitch=15,neck=6,head=0,ear=60,roll=6,FLy=.20,FLz=.24,FRy=.12,FRz=.10,FLt=26,rx=-14,ry=-34,rz=10,hy=24,wx=-84,wy=30,wz=-30)),(.28,G_(dy=.0,dz=-.18,pitch=18,neck=2,head=0,ear=62,roll=7,FLy=.26,FLz=.26,FRy=.18,FRz=.12,FLt=26,rx=-18,ry=-42,rz=12,hy=30,wx=-96,wy=34,wz=-34),'i'),
        (.41,G_(dy=-.20,dz=.18,az=.34,pitch=-8,neck=30,head=4,roll=-8,look=-10,FLz=.30,FRz=.16,rx=30,ry=30,rz=-16,hy=-16,wx=34,wy=-20,wz=26,lift=30)),(.52,G_(dy=-.24,dz=.14,az=.34,pitch=-9,neck=34,head=0,roll=-10,look=-14,FLz=.28,FRz=.14,rx=34,ry=44,rz=-18,hy=-26,wx=62,wy=-34,wz=34,lift=30)),
        (.70,G_(dy=-.18,az=.26,rx=22,ry=18,wx=10,wy=-8,wz=6)),(.86,G_(az=.10,ay=.05,FLy=.10,FRy=.08,rx=14,wx=-24)),(1.02,{})],.42
    k,h=snap(.56);bite=[(t,dict(d,rx=v[0],hx=v[1],wx=v[2],wz=v[3]),*e) for (t,d,*e),v in zip(k,((12,0,-34,-8),(26,-10,-10,0),(28,-10,-6,0),(-14,6,-76,-14),(-6,4,-84,20),(-4,0,-80,-24),(2,0,-70,10),(10,0,-44,0),(12,0,-34,-8)))]
    k,h2=flank(-1.);back=[(t,dict(d,rx=v[0],ry=v[1],rz=v[2],hy=v[3],wx=v[4],wy=v[5],wz=v[6]),*e) for (t,d,*e),v in zip(k,((12,0,0,0,-34,0,-8),(4,34,8,-24,-40,-60,30),(2,42,10,-30,-44,-74,36),(24,-20,-14,10,26,40,-14),(28,-40,-18,24,34,70,-26),(18,-16,-6,8,0,30,-10),(12,-4,0,0,-26,6,-8),(12,0,0,0,-34,0,-8)))]
    return dict(Guard=g,HitGuard=flinch(B,G,1,.9,rx=-12,rz=12,hx=-14,wx=-10,wz=-30),Sabre=blow(B,G,*hewn),Sic=blow(B,G,bite,h),Backcut=blow(B,G,back,h2))
def rider(B):
    """гоблин на ящере: копьё опущено на врага; колет с наскока, хлещет хвостом ящера и бьёт древком сверху"""
    G=dict(LIZARD,rx=14,ry=-10,wx=48,wy=0,wz=0)
    stab=[(0,{}),(.17,G_(dy=-.20,dz=-.34,yaw=6,s2=6,s3=6,neck=6,rx=-12,ry=-34,hy=26,wx=96,wy=20,wz=0)),(.27,G_(dy=-.22,dz=-.38,yaw=7,s2=7,s3=7,neck=8,rx=-16,ry=-40,hy=30,wx=104,wy=26,wz=0),'i'),(.40,G_(dy=-.06,dz=.26,az=.54,pitch=8,neck=-6,head=10,FLz=.50,FLy=.12,FRz=.26,BLz=-.40,BRz=-.28,rx=34,ry=24,hy=-18,wx=78,wy=-22,t1=18,t2=24,t3=28)),(.52,G_(dy=-.12,dz=.20,az=.54,pitch=4,neck=-2,FLz=.42,FRz=.22,BLz=-.34,BRz=-.20,rx=36,ry=28,hy=-22,wx=80,wy=-26)),(.68,G_(dy=-.14,dz=.0,az=.44,rx=12,ry=-6,wx=60,FLz=.3,BLz=-.2)),(.84,G_(az=.18,FRy=.12,BLy=.12)),(1.02,{})],.41
    over=[(0,{}),(.18,G_(dz=-.20,pitch=20,neck=-12,rx=-22,ry=-16,hx=10,wx=-60,wz=-16,FLy=.28,FRy=.24,FLz=.2,FRz=.2)),(.28,G_(dz=-.22,pitch=24,neck=-14,rx=-28,ry=-18,hx=14,wx=-74,wz=-18,FLy=.36,FRy=.30,FLz=.22,FRz=.22),'i'),(.41,G_(dy=-.24,dz=.20,az=.30,pitch=-4,neck=10,rx=40,ry=8,wx=66,wz=6,FLz=.36,FRz=.20,lift=30)),(.53,G_(dy=-.22,dz=.16,az=.30,pitch=-3,neck=6,rx=36,ry=10,wx=60,wz=6,FLz=.34,FRz=.18)),(.74,G_(az=.20,rx=20,wx=36)),(1.02,{})],.42
    return dict(Guard=lizardly(B,G,True),HitGuard=flinch(B,G,1,1.,rx=-10,rz=12,hx=-14,wz=-20),Spear=blow(B,G,*stab),Lash=blow(B,G,*lash(1.,rx=18,rz=18,wx=10,wz=-30)),Smack=blow(B,G,*over))
# ---------- мирные: не дерутся, но и не стоят столбом ----------
def shy(B,G,T,fn,k=1.,side=1,TH=.42,**more): return dict(Guard=stand(B,G,T,fn),HitGuard=flinch(B,G,side,k,TH,**more))
quake=lambda u,n,a:a*s_(u*n)
def rabbit(B):
    """сжался в комок, уши прижаты, бока ходят ходуном"""
    G=G_(dy=-.30,dz=-.16,pitch=6,neck=-8,head=6,flex=16,ear=66,FLz=.0,FRz=-.06,BLz=.16,BRz=.12);return shy(B,G,1.6,lambda u:dict(dy=.05*s_(u*8),dx=quake(u,16,.012),neck=4*env(u,.45,.55,.8,.9),ear=-60*env(u,.45,.52,.80,.92),look=26*env(u,.5,.58,.66,.72)-22*env(u,.68,.74,.80,.88),head=-6*env(u,.45,.55,.8,.9)),1.2,TH=.38)
def sheep(B):
    """пятится, набычилась и топает передней ножкой"""
    G=G_(dy=-.08,dz=-.14,pitch=-3,neck=20,head=2,FLx=.08,FRx=.08,FLz=.08,BLx=.08,BRx=.08,BRz=-.08);return shy(B,G,1.7,lambda u:dict(FRy=.30*env(u,.10,.18,.22,.26)+.30*env(u,.36,.44,.48,.52),FRt=40*env(u,.10,.18,.22,.26)+40*env(u,.36,.44,.48,.52),dy=-.03*env(u,.24,.26,.27,.34)-.03*env(u,.50,.52,.53,.60)+.012*s_(u*8),look=10*s_(u),tilt=6*s_(u+.1),neck=5*s_(2*u),dx=quake(u,14,.008)),1.,t1=20)
def deer(B):
    """вытянулся в струну, одна нога поднята, уши и хвост торчком: вот-вот сорвётся"""
    G=G_(dy=-.07,dz=-.06,pitch=1,neck=-14,head=2,lift=60,FLz=.02,BLz=-.06,BRz=-.18,FRy=.22,FRz=.12,FRt=46);return shy(B,G,2.0,lambda u:dict(look=16*s_(u),tilt=-5*s_(u),FRy=.08*s_(u*2),neck=5*s_(u*2+.2),dy=.012*s_(u*6),t1=14*s_(u*6)*env(u,.3,.4,.8,.9),dz=.03*s_(u)),.9,TH=.45,lift=80)
def goat(B):
    """боком, на прямых ногах, рогами к обидчику, пританцовывает"""
    G=G_(dy=-.05,dz=-.06,yaw=10,s2=-6,s3=-8,look=-14,neck=16,head=18,lift=60,FLx=.06,FRx=.06,FLz=.10,BRz=-.10);return shy(B,G,1.2,lambda u:dict(FLy=.16*max(0,s_(u)),FRy=.16*max(0,-s_(u)),FLt=30*max(0,s_(u)),FRt=30*max(0,-s_(u)),dy=.03*abs(s_(u)),dx=.04*c_(u),neck=5*s_(2*u),tilt=10*s_(u),head=-4*s_(2*u)),1.)
def ram(B):
    """лоб вниз, рога вперёд, скребёт землю копытом"""
    G=G_(dy=-.08,dz=-.12,pitch=5,neck=16,head=-14,lift=40,FLx=.12,FRx=.12,FLz=.10,BLx=.06,BRx=.06)
    def f(u):
        v=(u*2)%1;on=u<.5;return dict(neck=4*s_(2*u),look=6*s_(u),dz=.05*s_(u*2),FRy=.24*np.sin(pi*min(1,v/.45)) if on and v<.45 else 0,FRz=(.26*sm(v,0,.45)-.52*sm(v,.45,.9)+.26*sm(v,.9,1)) if on else 0,FRt=44*np.sin(pi*min(1,v/.45)) if on and v<.45 else 0)
    return shy(B,G,1.8,f,.8)
def ashgoat(B):
    """приседает на передние и бодает воздух снизу вверх"""
    G=G_(dy=-.08,dz=-.10,pitch=4,neck=16,head=-12,lift=60,FLx=.12,FRx=.12,FLz=.14,FRz=.04);return shy(B,G,1.5,lambda u:dict(neck=-26*env(u,.30,.40,.44,.60),head=-30*env(u,.30,.40,.44,.60),pitch=5*env(u,.30,.40,.44,.60),tilt=18*s_(u)*env(u,.3,.4,.44,.6)+5*s_(u),look=8*s_(u),dy=.02*s_(2*u)),1.,-1)
def camel(B):
    """отвела шею назад дугой, косится и переступает"""
    G=G_(dy=-.08,dz=-.10,pitch=2,neck=-24,head=22,FLz=.04,BRz=-.10);return shy(B,G,2.2,lambda u:dict(dx=.06*s_(u),roll=3*s_(u),look=24*s_(u),tilt=-8*s_(u),neck=6*s_(2*u),head=-5*s_(2*u+.1),FLy=.12*max(0,s_(u-.1)),FLt=26*max(0,s_(u-.1)),FRy=.12*max(0,-s_(u-.1)),FRt=26*max(0,-s_(u-.1))),.8,TH=.5)
def paledeer(B):
    """мёртвый олень: шея переломлена, голова висит и рывками ловит врага"""
    G=G_(dy=-.05,dz=-.06,pitch=-2,neck=30,head=12,tilt=26,look=8,FLx=.06,FRx=.04,FLz=.10,BRz=-.10)
    st=lambda u,a:sm(u,a,a+.03);return shy(B,G,2.4,lambda u:dict(look=-26*st(u,.15)+34*st(u,.42)-8*st(u,.80),tilt=-14*st(u,.15)+30*st(u,.42)-16*st(u,.80),neck=-10*st(u,.42)+10*st(u,.80),dx=.05*s_(u),roll=4*s_(u),dy=.02*s_(2*u)),1.,-1,TH=.5)
# ---------- питомцы: те же повадки, но по-щенячьи ----------
def cub(B):
    """медвежонок пританцовывает и виляет задом; шлёпает то одной, то другой лапой и плюхается на врага животом"""
    G=G_(dy=-.12,dz=-.02,pitch=-5,neck=26,head=-16,ear=20,FLx=.10,FLz=.10,FRx=.10,FRz=.02,BLx=.08,BRx=.08,BRz=-.06)
    g=stand(B,G,1.3,lambda u:dict(yaw=8*s_(u),dx=.07*s_(u),roll=6*s_(u),look=-12*s_(u),tilt=10*s_(u+.1),neck=5*c_(2*u),dy=.05*abs(s_(u)),FLy=.14*max(0,-s_(u)),FRy=.14*max(0,s_(u)),FLt=20*max(0,-s_(u)),FRt=20*max(0,s_(u)),ear=-14*c_(2*u)))
    pat=[(0,{}),(.17,G_(dy=-.04,dz=-.12,pitch=16,yaw=-16,roll=-8,neck=8,head=-2,look=14,ear=44,FRy=.86,FRz=.22,FRx=.56,FRt=-10,wide=.8)),(.26,G_(dy=-.03,dz=-.14,pitch=18,yaw=-18,roll=-9,neck=6,head=-2,look=16,ear=50,FRy=.96,FRz=.20,FRx=.62,FRt=-14,wide=.8),'i'),
        (.39,G_(dy=-.08,dz=.20,az=.22,pitch=6,yaw=16,roll=7,neck=22,head=0,look=-12,s2=7,s3=9,FRy=.46,FRz=.74,FRx=-.18,FRt=16,wide=.4)),(.50,G_(dy=-.14,dz=.18,az=.24,pitch=-2,yaw=20,roll=8,neck=28,look=-16,FRy=.06,FRz=.46,FRx=-.34)),(.68,G_(dy=-.16,dz=.06,az=.18,pitch=-6,yaw=6,neck=28,FRz=.2,FRx=-.08)),(.82,G_(az=.06,ay=.06,FRy=.08,FLy=.08)),(1.0,{})],.40
    flop=[(0,{}),(.16,G_(dy=-.34,dz=-.18,pitch=-8,neck=16,head=-18,flex=16,ear=50)),(.32,G_(dy=.10,dz=.0,az=.24,ay=.34,pitch=34,neck=2,head=0,flex=-12,ear=60,FLy=.95,FLz=.34,FLx=.40,FLt=-20,FRy=.95,FRz=.34,FRx=.40,FRt=-20,BLz=-.16,BRz=-.16,BLh=34,BRh=34,wide=.9),'i'),
        (.42,G_(dy=-.56,dz=.10,az=.50,ay=0,pitch=-4,neck=30,head=-14,flex=0,ear=70,FLy=.0,FLz=.58,FLx=.34,FRz=.58,FRx=.34,BLz=-.44,BLx=.24,BRz=-.44,BRx=.24,BLh=50,BRh=50,wide=1.2)),(.52,G_(dy=-.44,dz=.10,az=.50,pitch=-2,neck=24,head=-10,FLz=.52,FLx=.32,FRz=.52,FRx=.32,BLz=-.40,BLx=.22,BRz=-.40,BRx=.22,BLh=44,BRh=44)),(.64,G_(dy=-.52,az=.50,tilt=14,neck=28,head=-14,FLz=.50,FLx=.30,FRz=.50,FRx=.30,BLz=-.36,BRz=-.36,BLx=.2,BRx=.2,BLh=40,BRh=40)),(.84,G_(dy=-.14,az=.24,ay=.08,FLy=.1,FRy=.08)),(1.06,{})],.42
    return dict(Guard=g,HitGuard=flinch(B,G,1,1.),Cuff=blow(B,G,*pat),CuffL=blow(B,G,other(pat[0]),pat[1]),Flop=blow(B,G,*flop))
def pup(B):
    """волчонок припал на передние и виляет хвостом; кусает, заходит сбоку и прыгает с полным оборотом"""
    G=G_(dy=-.22,dz=-.04,pitch=-15,neck=42,head=-32,ear=10,lift=-30,FLx=.12,FLz=.20,FRx=.12,FRz=.16,BLx=.08,BRx=.08,BRz=-.06)
    g=stand(B,G,1.1,lambda u:dict(yaw=5*s_(2*u),dx=.05*s_(u),look=14*s_(u),tilt=12*s_(u+.1),dy=.06*abs(s_(2*u)),neck=4*c_(2*u),t1=22*s_(3*u),t2=26*s_(3*u-.1),t3=28*s_(3*u-.2),ear=10*c_(2*u)))
    whirl=[(0,{}),(.15,G_(dy=-.42,dz=-.14,pitch=-6,neck=20,head=-20,flex=18,ear=56,spin=-24)),(.22,G_(dy=-.44,dz=-.14,spin=-28,flex=20,ear=60),'i'),(.33,G_(dy=.06,az=.30,ay=.44,spin=170,pitch=4,flex=-6,s1=10,s2=12,s3=12,look=22,ear=66,FLy=.34,FLz=.12,FLt=50,FRy=.34,FRz=.02,FRt=50,BLy=.30,BLt=40,BRy=.30,BRt=40,t1=30,t2=36,t3=40),'l'),
        (.42,G_(dy=.0,az=.52,ay=.22,spin=340,pitch=6,neck=20,head=6,ear=66,FLy=.10,FLz=.40,FRy=.06,FRz=.34,BLz=-.30,BRz=-.36,BLh=40,BRh=44,t1=34,t2=40,t3=46)),(.52,G_(dy=-.26,az=.52,ay=0,spin=360,pitch=-10,neck=34,head=-6,tilt=20,FLz=.26,FRz=.18,BLz=-.1,BRz=-.16)),(.68,G_(dy=-.24,az=.46,spin=360,tilt=-14,neck=30,FLz=.22,FRz=.16)),(.84,G_(dy=-.08,az=.18,ay=.10,spin=360,FLy=.10,FRy=.08)),(1.02,G_(spin=360))],.42
    return dict(Guard=g,HitGuard=flinch(B,G,-1,1.,ear=70),Lunge=blow(B,G,*snap(.52)),Flank=blow(B,G,*flank()),Whirl=blow(B,G,*whirl))
def bones(B):
    """костяной щенок: череп болтается на шее, хвост-огонёк трубой; кусает с тряской и бьёт черепом сверху"""
    G=G_(dy=-.16,dz=.0,pitch=-8,neck=20,head=-10,tilt=16,ear=0,lift=-24,FLx=.12,FLz=.12,FRx=.12,FRz=-.04,BLx=.10,BRx=.10,BRz=-.10)
    def idle(u):
        k=env(u,.55,.60,.80,.86);return dict(look=18*s_(u),tilt=-32*sm(u,.28,.34)+32*sm(u,.86,.92)+8*s_(u*12)*k,dx=.05*s_(u),dy=.03*c_(2*u)+.015*s_(u*12)*k,neck=5*c_(2*u),t1=14*s_(2*u),t2=20*s_(2*u-.1),t3=24*s_(2*u-.2))
    bonk=[(0,{}),(.17,G_(dy=.0,dz=-.20,pitch=22,neck=-34,head=-26,tilt=0,ear=30,FLy=.34,FLz=.18,FLt=40,FRy=.30,FRz=.14,FRt=40)),(.27,G_(dy=.02,dz=-.22,pitch=26,neck=-42,head=-32,tilt=0,ear=30,FLy=.44,FLz=.20,FLt=40,FRy=.38,FRz=.16,FRt=40),'i'),
        (.40,G_(dy=-.24,dz=.20,az=.34,pitch=-14,neck=58,head=34,tilt=0,ear=30,FLz=.36,FRz=.24,BLz=-.20,BRz=-.28,BLh=20,BRh=26,lift=-50)),(.49,G_(dy=-.14,dz=.16,az=.34,pitch=-8,neck=36,head=14,FLz=.34,FRz=.22,BLz=-.18,BRz=-.24)),(.57,G_(dy=-.22,dz=.14,az=.34,pitch=-12,neck=46,head=22,tilt=-20,FLz=.32,FRz=.2,BLz=-.14,BRz=-.2)),(.72,G_(dy=-.12,az=.26,look=20,tilt=24,FLz=.2)),(.86,G_(az=.10,ay=.06,FLy=.08,FRy=.08)),(1.02,{})],.40
    return dict(Guard=stand(B,G,2.0,idle),HitGuard=flinch(B,G,1,1.1,tilt=60),Shake=blow(B,G,*snap(.54,1.8)),Bonk=blow(B,G,*bonk),Flank=blow(B,G,*flank(-1.)))
def fawn(B):
    """лунный оленёнок гарцует; встаёт на дыбы и роняет лунный свет с рогов, а то подбрасывает его головой снизу"""
    G=G_(dy=-.05,dz=-.04,pitch=3,neck=-8,head=10,lift=50,FLx=.04,FRx=.04,FLz=.04,BLz=.0,BRz=-.10)
    g=stand(B,G,1.4,lambda u:dict(FLy=.30*max(0,s_(u)),FLt=50*max(0,s_(u)),FLz=.08*max(0,s_(u)),FRy=.30*max(0,-s_(u)),FRt=50*max(0,-s_(u)),FRz=.08*max(0,-s_(u)),dy=.05*abs(s_(u)),dx=-.04*s_(u),roll=-3*s_(u),look=12*s_(u-.1),neck=5*c_(2*u),head=-4*c_(2*u-.1),t1=16*s_(4*u)))
    rear=[(0,{}),(.14,G_(dy=-.22,dz=-.14,pitch=-4,neck=8,head=6,flex=12)),(.31,G_(dy=.06,dz=-.12,ay=.04,pitch=40,neck=-16,head=16,flex=-6,lift=90,FLy=1.05,FLz=.34,FLt=60,FRy=.84,FRz=.40,FRt=80,BLz=.04,BRz=-.04)),(.36,G_(dy=.06,dz=-.10,ay=.04,pitch=41,neck=-22,head=10,flex=-6,lift=90,FLy=1.08,FLz=.36,FLt=50,FRy=.90,FRz=.40,FRt=70),'i'),
        (.46,G_(dy=-.16,dz=.14,pitch=-8,neck=40,head=26,flex=6,lift=70,FLz=.26,FRz=.18,BLz=-.10,BRz=-.18,BLh=14,BRh=20)),(.60,G_(dy=-.12,dz=.10,pitch=-6,neck=26,head=16,FLz=.24,FRz=.16,BLz=-.08,BRz=-.14)),(.80,G_(neck=-14,head=4,FLy=.08,FLt=20)),(1.04,{})],.45
    toss=[(0,{}),(.19,G_(dy=-.20,dz=-.10,pitch=-8,yaw=-12,s2=-8,s3=-10,neck=54,head=24,look=-20,tilt=26,FLz=.22,FRz=.12)),(.29,G_(dy=-.22,dz=-.10,pitch=-9,yaw=-14,s2=-8,s3=-12,neck=60,head=26,look=-24,tilt=30,FLz=.24,FRz=.12),'i'),
        (.42,G_(dy=.0,dz=.10,pitch=12,yaw=8,s2=6,s3=8,neck=-22,head=-16,look=14,tilt=-20,lift=90,FLy=.26,FLz=.24,FLt=50,FRy=.10,FRz=.18,FRt=30,BRz=-.14)),(.54,G_(dy=.0,dz=.08,pitch=10,yaw=12,s2=8,s3=10,neck=-30,head=-20,look=20,tilt=-28,lift=90,FLy=.10,FLz=.2,FLt=30,BRz=-.12)),(.74,G_(dy=-.04,neck=-4,head=8,look=4)),(1.0,{})],.42
    return dict(Guard=g,HitGuard=flinch(B,G,1,1.,lift=90),Moonrise=blow(B,G,*rear),Toss=blow(B,G,*toss))
# ---------- у кого свой скелет: лапки ставятся на землю так же ----------
from lean import parse
class Toy:
    """углы костей от позы сборки, стопы — точками; k — во сколько раз зверь больше образца"""
    def __init__(s,n,height):
        s.n=n;s.r,s.H,s.N,s.C,s.I,s.Iq=stance(n);r=s.r;s.k=r.pos[r.i('Body')][1]/height;b=open(f'{OUT}/{n}.bytes','rb').read();_,_,P,sc,_,_,S,_,_=parse(b);P=P*sc*np.array([-1,1,1]);s.legs={}
        for q in r.names:
            end=q.replace('Up','Lo') if q[:2]=='Up' else q if q[:3]=='Leg' else None
            if not end: continue
            w=(np.where(S[:,:4]==r.i(end),S[:,4:],0).sum(1)>150);v=P[w];s.legs[q]=(end,v[v[:,1]<v[:,1].min()+.03*s.k].mean(0))
    def swap(s,q):
        for a,b in(('L','R'),('R','L')):
            if q[-1]==a and q[:-1]+b in s.r.names: return q[:-1]+b
        return q
    def mir(s,d):
        o={}
        for k,v in d.items():
            f=k[:1]=='@';q=s.swap(k[1:] if f else k);o[('@' if f else '')+q]=v if np.isscalar(v) and k!='spin' else -v if k=='spin' else (-v[0],v[1],v[2]) if f or k=='at' else (v[0],-v[1],-v[2])
        return o
    def other(s,ks): return [(k[0],s.mir(k[1]),*k[2:]) for k in ks]
    def pose(s,d):
        """d: кость -> углы (вниз, вбок, набок); at — сдвиг; @кость — куда переставить стопу; free — 1, если лапы на весу; spin — вокруг себя"""
        r=s.r;at=np.array(d.get('at',(0,0,0)),float)*s.k;q=np.array([R.identity().as_quat()]*len(r.names));free=float(np.clip(d.get('free',0),0,1))
        for b,v in d.items():
            if b in r.names: q[r.i(b)]=EU(*v).as_quat()
        S=R.from_euler('y',d.get('spin',0),degrees=True);i0=r.i('Body');q[i0]=(S*R.from_quat(q[i0])).as_quat();p=S.apply(at)
        if free<1:
            P,Q=fk(r,q,p)
            for u,(end,tip) in s.legs.items():
                t=tip+np.array(d.get('@'+u,(0,0,0)),float)*s.k;t[1]=max(t[1],tip[1]);h=P[r.i(u)];par=Q[r.par[r.i(u)]]
                if end!=u:
                    a0=r.pos[r.i(end)]-r.pos[r.i(u)];b0=tip-r.pos[r.i(end)];kn,g=two(h,t,np.linalg.norm(a0),np.linalg.norm(b0),(0,1,0));A=arc(a0,kn-h);Bq=arc(b0,g-kn);new=((u,par.inv()*A),(end,A.inv()*Bq))
                else: new=((u,par.inv()*arc(tip-r.pos[r.i(u)],t-h)),)
                for b,w in new: j=r.i(b);q[j]=Slerp([0,1],R.concatenate([w,R.from_quat(q[j])]))(free).as_quat() if free>0 else w.as_quat()
        return q,p
    def bake(s,T,at,loop=False,hit=0.,fps=24):
        n=int(round(T*fps))+1;q=[];p=[]
        for i in range(n): a,c=s.pose(at(i/(n-1)*T));q.append(a);p.append(c)
        return dict(T=T,q=np.array(q),p=np.array(p),loop=loop,hit=hit/T)
    def stand(s,G,T,fn):
        def at(t):
            d=dict(G)
            for k,v in fn((t/T)%1).items(): d[k]=d.get(k,0)+v if np.isscalar(v) else tuple(np.add(d.get(k,(0,0,0)),v))
            return d
        return s.bake(T,at,True)
    def blow(s,G,ks,hit,slow=1.):
        """slow — во сколько раз дольше: у боссов замах тяжелее"""
        t=np.array([k[0] for k in ks])*slow;T=t[-1];e=[k[2] if len(k)>2 else 's' for k in ks];F={}
        for k in set().union(*(x[1] for x in ks)):
            z=0. if any(np.isscalar(x[1].get(k)) for x in ks if k in x[1]) else (0.,0.,0.);F[k]=PchipInterpolator(t,np.array([x[1].get(k,G.get(k,z)) for x in ks],float))
        def warp(x):
            x=float(np.clip(x,0,T));i=min(len(t)-2,int(np.searchsorted(t,x,side='right'))-1);u=(x-t[i])/(t[i+1]-t[i]);u=u**1.8 if e[i]=='i' else 1-(1-u)**1.8 if e[i]=='o' else u;return t[i]+u*(t[i+1]-t[i])
        def at(x):
            d=dict(G);y=warp(x)
            for k,f in F.items(): v=f(y);d[k]=float(v) if v.ndim==0 else tuple(v)
            return d
        return s.bake(T,at,False,hit*slow)
def arc(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);n=np.linalg.norm(c);return R.from_rotvec(c/max(n,1e-9)*np.arctan2(n,a@b))
D=lambda *a,**k:{q.replace('_','.'):v for q,v in k.items()}
def pair(b,v): return {b+'.L':v,b+'.R':(v[0],-v[1],-v[2])}
def ears_(b,v): return {b+'L':v,b+'R':(v[0],-v[1],-v[2])}
def tails(*x,z=0,y=0): return {f'Tail{i}':(v,y,z) for i,v in enumerate(x)}
def scorpion(n,slow=1.):
    """клешни раскрыты, хвост занесён и ходит, как змея; жалит сверху, щёлкает клешнями по очереди и хлещет хвостом сбоку"""
    B=Toy(n,.34);G={'at':(0,-.03,-.04),'Body':(-9,0,0),'Head':(6,0,0),**tails(-4,-12,-10,6,10),**pair('Arm',(-12,20,0)),**pair('Fore',(-10,-12,0)),**pair('Pinch',(0,22,0)),'@Up0.L':(.08,0,.10),'@Up0.R':(-.08,0,.04),'@Up3.L':(.06,0,-.06),'@Up3.R':(-.06,0,-.10)}
    def idle(u):
        o={f'Tail{i}':(3*s_(2*u-.1*i),0,7*s_(u-.10*i)) for i in range(5)};ck=lambda v:max(0,s_(v))**6;o.update({'at':(.05*s_(u),.02*c_(2*u),.03*s_(2*u)),'Body':(1.5*c_(2*u),4*s_(u),3*s_(u)),'Head':(0,-6*s_(u),0),'Arm.L':(6*s_(u*2),5*s_(u),0),'Arm.R':(-6*s_(u*2),5*s_(u),0),'Pinch.L':(0,-24*ck(u*2),0),'Pinch.R':(0,24*ck(u*2+.5),0)});return o
    sting=[(0,{}),(.17,{'at':(0,.02,-.18),'Body':(-20,0,0),'Head':(12,0,0),**tails(-14,-24,-20,-10,-14),**pair('Arm',(-24,40,0)),**pair('Fore',(-16,6,0)),**pair('Pinch',(0,34,0)),'@Up0.L':(.10,.16,.14),'@Up0.R':(-.10,.16,.14)}),(.27,{'at':(0,.03,-.20),'Body':(-22,0,0),'Head':(13,0,0),**tails(-17,-28,-24,-14,-22),**pair('Arm',(-26,44,0)),**pair('Fore',(-18,8,0)),**pair('Pinch',(0,38,0)),'@Up0.L':(.12,.20,.16),'@Up0.R':(-.12,.20,.16)},'i'),
        (.40,{'at':(0,-.06,.26),'Body':(12,0,0),'Head':(-6,0,0),**tails(56,20,8,0,-14),**pair('Arm',(4,6,0)),**pair('Fore',(-4,-30,0)),**pair('Pinch',(0,4,0)),'@Up0.L':(.06,0,.24),'@Up0.R':(-.06,0,.20)}),(.50,{'at':(0,-.07,.24),'Body':(13,0,3),'Head':(-6,0,0),**tails(60,22,6,-4,-20),**pair('Arm',(2,8,0)),**pair('Fore',(-4,-30,0)),**pair('Pinch',(0,2,0)),'@Up0.L':(.06,0,.24),'@Up0.R':(-.06,0,.20)}),(.72,{'at':(0,-.02,.06),'Body':(-4,0,0),**tails(8,-4,-6,2,4)}),(1.0,{})]
    claws=[(0,{}),(.17,{'at':(-.05,-.02,-.12),'Body':(-6,-26,4),'Arm.L':(-10,54,14),'Fore.L':(-6,24,0),'Pinch.L':(0,36,0),'Arm.R':(-6,-4,0),**tails(-6,-12,-8,4,8,z=-10)}),(.26,{'at':(-.06,-.02,-.14),'Body':(-6,-30,5),'Arm.L':(-10,62,16),'Fore.L':(-6,28,0),'Pinch.L':(0,40,0),'Arm.R':(-6,-4,0),**tails(-6,-12,-8,4,8,z=-12)},'i'),
        (.40,{'at':(.03,-.05,.24),'Body':(4,24,-4),'Arm.L':(4,-22,0),'Fore.L':(0,-34,0),'Pinch.L':(0,-6,0),'Arm.R':(-10,-52,-14),'Fore.R':(-6,-22,0),'Pinch.R':(0,-36,0),**tails(0,-8,-6,4,8,z=12),'@Up0.L':(.04,0,.22),'@Up0.R':(-.08,.0,.10)}),(.49,{'at':(.02,-.04,.22),'Body':(3,22,-4),'Arm.L':(2,-14,0),'Fore.L':(0,-26,0),'Pinch.L':(0,0,0),'Arm.R':(-10,-60,-16),'Fore.R':(-6,-26,0),'Pinch.R':(0,-40,0),**tails(0,-8,-6,4,8,z=12),'@Up0.L':(.04,0,.22),'@Up0.R':(-.08,.08,.18)},'i'),
        (.60,{'at':(-.02,-.05,.32),'Body':(5,-22,4),'Arm.R':(4,22,0),'Fore.R':(0,34,0),'Pinch.R':(0,6,0),'Arm.L':(-6,30,0),**tails(4,-6,-6,4,8,z=-10),'@Up0.L':(.04,0,.20),'@Up0.R':(-.06,0,.30)}),(.80,{'at':(0,-.03,.10),'Body':(-4,-6,0),'@Up0.R':(-.08,.06,.14)}),(1.05,{})]
    lash_=[(0,{}),(.18,{'at':(.04,-.03,-.10),'Body':(-8,30,-6),**tails(-8,-16,-10,0,4,z=-14),**pair('Arm',(-16,30,0)),'Head':(4,-20,0)}),(.27,{'at':(.05,-.04,-.12),'Body':(-8,36,-7),**tails(-10,-20,-12,-2,2,z=-18),**pair('Arm',(-18,34,0)),'Head':(4,-24,0)},'i'),
        (.40,{'at':(-.04,-.05,.18),'Body':(4,-34,8),**tails(52,20,8,0,-12,z=9),**pair('Arm',(-6,34,0)),'Head':(0,24,0),'@Up0.L':(.06,0,.24),'@Up0.R':(-.08,0,.06)}),(.52,{'at':(-.05,-.05,.16),'Body':(5,-44,10),**tails(50,18,8,2,-8,z=14),**pair('Arm',(-6,36,0)),'Head':(0,30,0),'@Up0.L':(.06,0,.24),'@Up0.R':(-.08,0,.06)}),(.76,{'at':(0,-.03,.04),'Body':(-6,-10,0),**tails(4,-6,-6,4,6)}),(1.05,{})]
    hurt=[(0,{}),(.09,{'at':(0,-.09,-.16),'Body':(-14,12,6),'Head':(16,0,0),**tails(-14,-18,-12,6,16),**pair('Arm',(-30,42,0)),**pair('Pinch',(0,40,0))},'o'),(.22,{'at':(0,-.06,-.10),'Body':(-11,6,3)}),(.42,{})]
    return B,dict(Guard=B.stand(G,1.7*slow,idle),HitGuard=B.blow(G,hurt,0),Sting=B.blow(G,sting,.40,slow),Snap=B.blow(G,claws,.40,slow),Whip=B.blow(G,lash_,.40,slow))
def beetle(n):
    """задрал голову с рогами, приподнял надкрылья и гудит; поддевает снизу, таранит на лету и косит рогами вбок"""
    B=Toy(n,.42);G={'at':(0,.0,-.03),'Body':(-13,0,0),'Head':(-6,0,0),**ears_('Shell',(0,-3,14)),'@Up0.L':(.10,.0,.10),'@Up0.R':(-.10,0,.10),'@Up2.L':(.06,0,-.06),'@Up2.R':(-.06,0,-.06)}
    def idle(u): b=6*s_(u*16)*env(u,.45,.52,.86,.95);return {'at':(.05*s_(u),.03*c_(2*u),.04*s_(2*u)),'Body':(3*s_(2*u),5*s_(u),3*s_(u)),'Head':(7*s_(2*u+.1),-7*s_(u),0),**ears_('Shell',(0,-4*env(u,.42,.5,.88,.97),16*env(u,.42,.5,.88,.97)+b)),'@Up0.L':(0,.10*max(0,s_(u*2)),0),'@Up0.R':(0,.10*max(0,-s_(u*2)),0)}
    heave=[(0,{}),(.17,{'at':(0,-.12,-.16),'Body':(18,0,0),'Head':(22,0,0),**ears_('Shell',(0,0,4))}),(.27,{'at':(0,-.14,-.18),'Body':(20,0,0),'Head':(26,0,0),**ears_('Shell',(0,0,2))},'i'),
        (.41,{'at':(0,.10,.28),'Body':(-24,0,0),'Head':(-34,0,0),**ears_('Shell',(0,-14,44)),'@Up0.L':(.10,.26,.26),'@Up0.R':(-.10,.26,.26),'@Up1.L':(.04,0,.12),'@Up1.R':(-.04,0,.12)}),(.52,{'at':(0,.10,.26),'Body':(-27,0,4),'Head':(-40,8,0),**ears_('Shell',(0,-16,50)),'@Up0.L':(.12,.32,.22),'@Up0.R':(-.12,.28,.22)}),(.74,{'at':(0,-.06,.08),'Body':(8,0,0),'Head':(4,0,0),**ears_('Shell',(0,-6,20))}),(1.0,{})]
    fly=[(0,{}),(.18,{'at':(0,-.13,-.26),'Body':(4,0,0),'Head':(10,0,0),**ears_('Shell',(0,-20,56))}),(.26,{'at':(0,-.13,-.28),'Body':(3,0,0),'Head':(10,0,0),**ears_('Shell',(0,-24,66))},'i'),
        (.40,{'at':(0,.20,.44),'Body':(16,0,0),'Head':(0,0,0),**ears_('Shell',(0,-26,72)),'free':1.,**pair('Up0',(0,30,14)),**pair('Up1',(0,34,12)),**pair('Up2',(0,30,10)),**pair('Lo0',(0,0,-26)),**pair('Lo1',(0,0,-26)),**pair('Lo2',(0,0,-26))}),(.49,{'at':(0,.12,.34),'Body':(-14,6,6),'Head':(-14,0,0),**ears_('Shell',(0,-22,58)),'free':1.,**pair('Up0',(0,-10,24)),**pair('Up1',(0,0,24)),**pair('Up2',(0,10,24)),**pair('Lo0',(0,0,-10)),**pair('Lo1',(0,0,-10)),**pair('Lo2',(0,0,-10))}),
        (.62,{'at':(0,-.14,.24),'Body':(8,0,0),'free':0.,**ears_('Shell',(0,-8,26)),**{f'@Up{i}{s}':(0,0,.24) for i in range(3) for s in('.L','.R')}}),(.82,{'at':(0,.0,.08),'@Up0.L':(.08,.10,.12),'@Up0.R':(-.08,0,.16),'@Up1.R':(0,.10,.06),'@Up1.L':(0,0,.08),'@Up2.L':(.06,.10,.0),'@Up2.R':(-.06,0,.04)}),(1.02,{})]
    mow=[(0,{}),(.17,{'at':(.05,-.08,-.10),'Body':(8,30,-8),'Head':(14,24,10),'@Up0.L':(.12,.12,.06)}),(.27,{'at':(.06,-.09,-.12),'Body':(8,36,-9),'Head':(16,30,12),'@Up0.L':(.14,.16,.06)},'i'),(.41,{'at':(-.05,-.05,.24),'Body':(2,-28,10),'Head':(2,-30,-16),**ears_('Shell',(0,-8,30)),'@Up0.L':(.04,0,.24),'@Up0.R':(-.14,0,.10)}),(.53,{'at':(-.06,-.05,.22),'Body':(2,-38,12),'Head':(-4,-38,-20),**ears_('Shell',(0,-8,30)),'@Up0.L':(.04,0,.24),'@Up0.R':(-.14,0,.10)}),(.76,{'at':(0,-.05,.05),'Body':(8,-8,0)}),(1.0,{})]
    hurt=[(0,{}),(.09,{'at':(0,-.12,-.14),'Body':(-4,10,8),'Head':(30,0,0),**ears_('Shell',(0,0,2))},'o'),(.22,{'at':(0,-.08,-.08),'Body':(3,5,4),'Head':(16,0,0)}),(.42,{})]
    return B,dict(Guard=B.stand(G,1.9,idle),HitGuard=B.blow(G,hurt,0),Heave=B.blow(G,heave,.41),Buzz=B.blow(G,fly,.40),Mow=B.blow(G,mow,.41))
def turtle(n):
    """приподнялась на передних, вытянула шею и целится; выстреливает клювом, крутится волчком и обрушивается всем весом"""
    B=Toy(n,.38);F='LegFL LegFR LegBL LegBR'.split();G={'at':(0,.0,-.02),'Body':(-9,0,0),'Neck1':(-10,0,0),'Head':(-22,0,0)}
    def idle(u): return {'at':(.05*s_(u),.02*c_(2*u),.03*s_(2*u)),'Body':(1.5*c_(2*u),3*s_(u),4*s_(u)),'Neck1':(-8*env(u,.5,.6,.8,.9),9*s_(u),0),'Head':(4*s_(2*u),9*s_(u+.05),8*s_(u)),'@LegFL':(0,.08*max(0,-s_(u)),0),'@LegFR':(0,.08*max(0,s_(u)),0),'TailA':(0,20*s_(3*u),0)}
    snap_=[(0,{}),(.18,{'at':(0,-.06,-.12),'Body':(8,0,0),'Neck1':(46,0,0),'Head':(-46,0,0)}),(.28,{'at':(0,-.07,-.14),'Body':(9,0,0),'Neck1':(52,0,0),'Head':(-52,0,0)},'i'),(.41,{'at':(0,.03,.32),'Body':(-8,0,0),'Neck1':(-16,0,0),'Head':(30,0,0),'@LegFL':(0,0,.26),'@LegFR':(0,0,.20),'@LegBL':(0,0,.05)}),(.51,{'at':(0,.0,.30),'Body':(-4,0,0),'Neck1':(-6,12,0),'Head':(16,18,30),'@LegFL':(0,0,.26),'@LegFR':(0,0,.20)}),(.62,{'at':(0,-.02,.22),'Body':(2,0,0),'Neck1':(6,-12,0),'Head':(4,-18,-28),'@LegFL':(0,0,.24),'@LegFR':(0,0,.18)}),(.82,{'at':(0,-.02,.06),'@LegFL':(0,.08,.10)}),(1.05,{})]
    tuck={'Neck1':(46,0,0),'Head':(36,0,0),'TailA':(-30,0,0),'LegFL':(-30,0,46),'LegFR':(-30,0,-46),'LegBL':(30,0,46),'LegBR':(30,0,-46),'free':1.}
    spin_=[(0,{'spin':0.,'free':0.}),(.14,{**tuck,'at':(0,-.12,-.10),'Body':(0,0,-4),'spin':-34.}),(.22,{**tuck,'at':(0,-.13,-.12),'Body':(0,0,-5),'spin':-40.},'i')]+[(.22+.36*(i+1)/6,{**tuck,'at':(.0,-.08+.03*(i%2),.40*min(1,(i+1)/3)*(1 if i<4 else .8)),'Body':(6,0,8*(-1)**i),'spin':-40+800*(i+1)/6.},'l') for i in range(6)]+[(.76,{**tuck,'at':(0,-.13,.16),'spin':744.,'free':.7}),(1.06,{'spin':720.,'free':0.})]
    slam=[(0,{}),(.20,{'at':(0,.08,-.16),'Body':(-30,0,0),'Neck1':(4,0,0),'Head':(-6,0,0),'@LegFL':(.06,.34,.10),'@LegFR':(-.06,.34,.10)}),(.30,{'at':(0,.10,-.17),'Body':(-34,0,0),'Neck1':(0,0,0),'Head':(-4,0,0),'@LegFL':(.08,.42,.12),'@LegFR':(-.08,.42,.12)},'i'),(.42,{'at':(0,-.12,.24),'Body':(13,0,0),'Neck1':(22,0,0),'Head':(-10,0,0),'@LegFL':(.10,0,.26),'@LegFR':(-.10,0,.26)}),(.50,{'at':(0,-.05,.22),'Body':(4,0,3),'@LegFL':(.10,0,.26),'@LegFR':(-.10,0,.26)}),(.60,{'at':(0,-.09,.20),'Body':(8,0,0),'@LegFL':(.10,0,.24),'@LegFR':(-.10,0,.24)}),(.84,{'at':(0,-.03,.06),'@LegFR':(0,.08,.08),'@LegFL':(0,0,.10)}),(1.08,{})]
    hurt=[(0,{}),(.10,{'at':(0,-.09,-.10),'Body':(-3,8,8),'Neck1':(56,0,0),'Head':(-40,0,0)},'o'),(.26,{'at':(0,-.07,-.06),'Body':(2,4,4),'Neck1':(46,0,0),'Head':(-38,0,0)}),(.50,{})]
    return B,dict(Guard=B.stand(G,2.0,idle),HitGuard=B.blow(G,hurt,0),Peck=B.blow(G,snap_,.41),Top=B.blow(G,spin_,.40),Flop=B.blow(G,slam,.42))
def owl(n):
    """висит на частых взмахах, когти вперёд; рвёт когтями, бьёт крыльями и клюёт в пике"""
    B=Toy(n,.45);legs={'free':1.}
    G={'at':(0,-.02,-.02),'Body':(2,0,0),'Head':(-4,0,0),**ears_('Wing',(0,10,14)),**ears_('Tip',(0,8,6)),**ears_('Leg',(-22,0,8)),'TailF':(-14,0,0),**legs}
    def idle(u):
        f=u*4;w=s_(f);d=s_(f-.14);return {'at':(.07*s_(u),-.045*c_(f)+.02*s_(2*u),.03*s_(u*2)),'Body':(3*c_(f),5*s_(u),5*s_(u)),'Head':(-3*c_(f),-9*s_(u),6*s_(u)),**ears_('Wing',(0,12*c_(f),40*w)),**ears_('Tip',(0,0,34*d)),'LegL':(8*s_(2*u),0,0),'LegR':(8*s_(2*u+.5),0,0),'TailF':(8*d,0,0)}
    rake=[(0,{}),(.18,{'at':(0,.16,-.24),'Body':(-26,0,0),'Head':(18,0,0),**ears_('Wing',(0,26,58)),**ears_('Tip',(0,10,40)),**ears_('Leg',(18,0,4)),'TailF':(-30,0,0)}),(.27,{'at':(0,.20,-.28),'Body':(-28,0,0),'Head':(20,0,0),**ears_('Wing',(0,30,66)),**ears_('Tip',(0,12,46)),**ears_('Leg',(26,0,4)),'TailF':(-34,0,0)},'i'),
        (.40,{'at':(0,-.06,.40),'Body':(-42,0,0),'Head':(34,0,0),**ears_('Wing',(0,10,-26)),**ears_('Tip',(0,0,-34)),'LegL':(-64,0,14),'LegR':(-52,0,-14),'TailF':(22,0,0)}),(.50,{'at':(0,-.02,.36),'Body':(-30,0,8),'Head':(26,0,0),**ears_('Wing',(0,16,30)),**ears_('Tip',(0,0,6)),'LegL':(-20,0,10),'LegR':(-70,0,-14),'TailF':(6,0,0)}),(.62,{'at':(0,.0,.26),'Body':(-16,0,0),**ears_('Wing',(0,8,-20)),**ears_('Tip',(0,0,-24))}),(.76,{'at':(0,.03,.12),**ears_('Wing',(0,10,44)),**ears_('Tip',(0,8,24))}),(1.0,{})]
    buff=[(0,{}),(.18,{'at':(0,.10,-.16),'Body':(-24,0,0),'Head':(20,0,0),**ears_('Wing',(0,44,34)),**ears_('Tip',(0,26,18))}),(.28,{'at':(0,.12,-.18),'Body':(-26,0,0),'Head':(22,0,0),**ears_('Wing',(0,50,38)),**ears_('Tip',(0,30,20))},'i'),(.40,{'at':(0,-.04,.30),'Body':(10,0,0),'Head':(-10,0,0),**ears_('Wing',(0,-58,0)),**ears_('Tip',(0,-44,-10)),**ears_('Leg',(10,0,0)),'TailF':(14,0,0)}),(.50,{'at':(0,.04,.24),'Body':(-14,0,0),**ears_('Wing',(0,36,24)),**ears_('Tip',(0,20,14))},'i'),(.60,{'at':(0,-.04,.32),'Body':(8,0,0),'Head':(-8,0,0),**ears_('Wing',(0,-54,-4)),**ears_('Tip',(0,-40,-10))}),(.78,{'at':(0,.02,.10),**ears_('Wing',(0,10,46)),**ears_('Tip',(0,8,26))}),(1.0,{})]
    stoop=[(0,{}),(.18,{'at':(0,.34,-.22),'Body':(-14,0,0),'Head':(10,0,0),**ears_('Wing',(0,10,70)),**ears_('Tip',(0,4,50))}),(.27,{'at':(0,.40,-.20),'Body':(16,0,0),'Head':(0,0,0),**ears_('Wing',(0,24,60)),**ears_('Tip',(0,14,30)),**ears_('Leg',(40,0,0))},'i'),(.40,{'at':(0,-.10,.42),'Body':(58,0,0),'Head':(-14,0,0),**ears_('Wing',(0,62,10)),**ears_('Tip',(0,30,0)),**ears_('Leg',(56,0,0)),'TailF':(10,0,0)}),(.49,{'at':(0,-.12,.40),'Body':(40,0,20),'Head':(16,0,20),**ears_('Wing',(0,40,34)),**ears_('Tip',(0,20,20)),**ears_('Leg',(30,0,0))}),(.62,{'at':(0,.06,.20),'Body':(-22,0,-6),'Head':(12,0,0),**ears_('Wing',(0,6,-34)),**ears_('Tip',(0,0,-30))}),(.78,{'at':(0,.08,.06),**ears_('Wing',(0,10,50)),**ears_('Tip',(0,8,30))}),(1.02,{})]
    hurt=[(0,{}),(.09,{'at':(0,.10,-.20),'Body':(-26,14,14),'Head':(10,20,14),**ears_('Wing',(0,-10,64)),**ears_('Tip',(0,0,40)),**ears_('Leg',(-40,0,20))},'o'),(.22,{'at':(0,.04,-.14),'Body':(-12,6,6),**ears_('Wing',(0,10,-24)),**ears_('Tip',(0,0,-20))}),(.44,{})]
    return B,dict(Guard=B.stand(G,1.6,idle),HitGuard=B.blow(G,hurt,0),Talons=B.blow(G,rake,.40),Buffet=B.blow(G,buff,.40),Stoop=B.blow(G,stoop,.40))
def hedgehog(n):
    """насупился, иглы дыбом, притопывает; колет спиной, катится клубком и тяпает за ногу"""
    B=Toy(n,.26);G={'at':(0,-.03,-.01),'Body':(12,0,0),'Head':(4,0,0),'@LegFL':(.03,0,.03),'@LegFR':(-.03,0,.03)}
    def idle(u): return {'at':(.02*s_(u)+.003*s_(u*18),.012*s_(u*2),.02*s_(u*2)),'Body':(3*s_(u*2),6*s_(u),4*s_(u)),'Head':(-6*s_(u*2),-10*s_(u),0),'@LegFL':(0,.06*max(0,s_(u*4)),0),'@LegFR':(0,.06*max(0,-s_(u*4)),0)}
    curl={'LegFL':(-70,0,0),'LegFR':(-70,0,0),'LegBL':(70,0,0),'LegBR':(70,0,0),'free':1.}
    roll=[(0,{'Body':(12,0,0),'free':0.}),(.16,{'at':(0,-.05,-.14),'Body':(26,0,0),'Head':(40,0,0)}),(.23,{'at':(0,.02,-.12),'Body':(60,0,0),'Head':(52,0,0),**curl},'l'),(.32,{'at':(0,.16,.10),'Body':(210,0,0),'Head':(56,0,0),**curl},'l'),(.41,{'at':(0,.14,.32),'Body':(360,0,0),'Head':(56,0,0),**curl},'l'),(.52,{'at':(0,.20,.24),'Body':(398,0,0),'Head':(50,0,0),**curl}),(.64,{'at':(0,.0,.16),'Body':(378,0,0),'Head':(30,0,0),**curl}),(.76,{'at':(0,-.05,.10),'Body':(366,0,0),'free':0.,**{'@'+q:(0,0,.10) for q in('LegFL','LegFR','LegBL','LegBR')}}),(.88,{'at':(0,-.02,.05),'Body':(370,0,0),'@LegFL':(.03,.05,.05),'@LegBR':(0,.05,.03)}),(1.0,{'Body':(372,0,0)})]
    back=[(0,{'spin':0.}),(.18,{'at':(0,-.05,-.04),'Body':(16,0,0),'spin':150.,'Head':(26,0,0)}),(.27,{'at':(0,-.07,-.08),'Body':(20,0,0),'spin':180.,'Head':(34,0,0)},'i'),(.40,{'at':(0,.10,-.30),'Body':(26,0,0),'spin':180.,'Head':(36,0,0),'free':1.,'LegFL':(-30,0,0),'LegFR':(-30,0,0),'LegBL':(36,0,0),'LegBR':(36,0,0)}),(.50,{'at':(0,.0,-.24),'Body':(14,0,0),'spin':180.,'Head':(30,0,0),'free':.6}),(.66,{'at':(0,-.04,-.08),'Body':(12,0,0),'spin':230.,'free':0.}),(.86,{'at':(0,-.03,0),'spin':350.}),(1.0,{'spin':360.})]
    nip=[(0,{}),(.17,{'at':(0,-.06,-.10),'Body':(6,0,0),'Head':(-6,0,0)}),(.26,{'at':(0,-.07,-.12),'Body':(5,0,0),'Head':(-8,0,0)},'i'),(.39,{'at':(0,.04,.22),'Body':(-10,0,0),'Head':(20,0,0),'@LegFL':(.02,.06,.20),'@LegFR':(-.02,.04,.18),'@LegBL':(0,0,.04)}),(.49,{'at':(0,-.02,.20),'Body':(6,14,6),'Head':(12,20,24),'@LegFL':(.02,0,.18),'@LegFR':(-.02,0,.16)}),(.60,{'at':(0,-.03,.16),'Body':(8,-14,-6),'Head':(8,-20,-24),'@LegFL':(.02,0,.16),'@LegFR':(-.02,0,.14)}),(.80,{'at':(0,-.02,.05),'@LegFL':(.03,.05,.05)}),(.96,{})]
    hurt=[(0,{}),(.09,{'at':(0,.04,-.08),'Body':(24,0,8),'Head':(44,0,0)},'o'),(.22,{'at':(0,-.04,-.05),'Body':(18,0,4),'Head':(30,0,0)}),(.40,{})]
    return B,dict(Guard=B.stand(G,1.5,idle),HitGuard=B.blow(G,hurt,0),Tumble=B.blow(G,roll,.41),Bristle=B.blow(G,back,.40),Nip=B.blow(G,nip,.39))
def cactusman(n):
    """кулаки у груди, пружинит с ноги на ногу; мечет иглы толчком, с раскрутки и двумя руками из-за головы"""
    B=Toy(n,.36);G={'at':(0,-.02,0),'Body':(5,0,0),'Head':(-3,0,0),'Arm.L':(0,-34,-10),'Arm.R':(0,34,10),'Fore.L':(0,-44,30),'Fore.R':(0,44,-30),'@Leg.L':(.06,0,.10),'@Leg.R':(-.06,0,-.08)}
    def idle(u): h=abs(s_(u*2));return {'at':(.05*s_(u*2),.05*h,.02*s_(u)),'Body':(2*c_(4*u),6*s_(u*2),-5*s_(u*2)),'Head':(0,-6*s_(u*2),4*s_(u*2)),'Arm.L':(0,8*s_(u*2),6*s_(u*4)),'Arm.R':(0,8*s_(u*2),6*s_(u*4)),'@Leg.L':(0,.10*max(0,s_(u*2)),0),'@Leg.R':(0,.10*max(0,-s_(u*2)),0)}
    push=[(0,{}),(.20,{'at':(0,-.08,-.10),'Body':(-14,0,0),'Head':(-16,0,0),'Arm.L':(0,20,-22),'Arm.R':(0,-20,22),'Fore.L':(0,-90,40),'Fore.R':(0,90,-40)}),(.31,{'at':(0,-.10,-.11),'Body':(-16,0,0),'Head':(-18,0,0),'Arm.L':(0,24,-26),'Arm.R':(0,-24,26),'Fore.L':(0,-100,44),'Fore.R':(0,100,-44)},'i'),(.43,{'at':(0,.03,.14),'Body':(14,0,0),'Head':(14,0,0),'Arm.L':(0,-70,10),'Arm.R':(0,70,-10),'Fore.L':(0,-10,0),'Fore.R':(0,10,0),'@Leg.L':(.06,0,.22)}),(.56,{'at':(0,.0,.12),'Body':(10,0,0),'Head':(6,0,0),'Arm.L':(0,-60,16),'Arm.R':(0,60,-16),'Fore.L':(0,-14,6),'Fore.R':(0,14,-6),'@Leg.L':(.06,0,.22)}),(.80,{'at':(0,-.02,.03)}),(1.02,{})]
    twirl_=[(0,{'spin':0.}),(.18,{'at':(0,-.08,0),'spin':-40.,'Body':(0,0,0),'Arm.L':(0,-70,0),'Arm.R':(0,10,0),'Fore.L':(0,-60,0),'Fore.R':(0,60,0)}),(.26,{'at':(0,-.09,0),'spin':-50.,'Arm.L':(0,-76,0),'Arm.R':(0,14,0)},'i'),(.44,{'at':(0,.10,.05),'spin':190.,'Body':(0,0,7),'Arm.L':(0,0,-6),'Arm.R':(0,0,6),'Fore.L':(0,0,-10),'Fore.R':(0,0,10),'free':1.,'Leg.L':(30,0,14),'Leg.R':(-30,0,-14)},'l'),(.62,{'at':(0,.08,.05),'spin':520.,'Body':(0,0,-7),'Arm.L':(0,0,-6),'Arm.R':(0,0,6),'Fore.L':(0,0,-10),'Fore.R':(0,0,10),'free':1.,'Leg.L':(-30,0,14),'Leg.R':(30,0,-14)}),(.84,{'at':(0,-.07,.0),'spin':734.,'free':0.}),(1.08,{'spin':720.})]
    over=[(0,{}),(.20,{'at':(0,.04,-.08),'Body':(-20,0,0),'Head':(-10,0,0),'Arm.L':(0,0,64),'Arm.R':(0,0,-64),'Fore.L':(0,-10,30),'Fore.R':(0,10,-30)}),(.31,{'at':(0,.05,-.09),'Body':(-24,0,0),'Head':(-12,0,0),'Arm.L':(0,0,72),'Arm.R':(0,0,-72),'Fore.L':(0,-10,34),'Fore.R':(0,10,-34)},'i'),(.43,{'at':(0,-.06,.14),'Body':(26,0,0),'Head':(4,0,0),'Arm.L':(0,-64,20),'Arm.R':(0,64,-20),'Fore.L':(0,-20,0),'Fore.R':(0,20,0),'@Leg.R':(-.06,0,.16)}),(.56,{'at':(0,-.07,.12),'Body':(28,0,0),'Head':(0,0,0),'Arm.L':(0,-60,-14),'Arm.R':(0,60,14),'Fore.L':(0,-20,-6),'Fore.R':(0,20,6),'@Leg.R':(-.06,0,.16)}),(.82,{'at':(0,-.02,.02),'Body':(8,0,0)}),(1.04,{})]
    hurt=[(0,{}),(.10,{'at':(0,-.02,-.12),'Body':(-18,10,8),'Head':(-14,14,0),'Arm.L':(0,0,40),'Arm.R':(0,0,-40),'@Leg.R':(-.06,0,-.20)},'o'),(.24,{'at':(0,-.03,-.08),'Body':(-6,5,4),'@Leg.R':(-.06,0,-.18)}),(.44,{})]
    return B,dict(Guard=B.stand(G,1.6,idle),HitGuard=B.blow(G,hurt,0),Burst=B.blow(G,push,.43),Twirl=B.blow(G,twirl_,.44),Fling=B.blow(G,over,.43))
def grouse(n):
    """распушил хвост, крылья вниз и ходит боком"""
    B=Toy(n,.40);G={'at':(0,-.02,-.02),'Body':(-14,0,0),'Neck1':(-10,0,0),'Head':(20,0,0),'TailF':(52,0,0),**ears_('Wing',(0,-6,-16))}
    def idle(u): return {'at':(.03*s_(u),.012*abs(s_(u*2)),0),'Body':(0,10*s_(u),5*s_(u)),'Neck1':(8*s_(u*3),0,0),'Head':(-8*s_(u*3),-20*s_(u),0),'TailF':(5*s_(u*6),0,0),**ears_('Wing',(0,0,7*s_(u*12))),'@LegL':(0,.07*max(0,s_(u*2)),0),'@LegR':(0,.07*max(0,-s_(u*2)),0)}
    hurt=[(0,{}),(.09,{'at':(0,.12,-.08),'Body':(-26,0,12),'Neck1':(-20,0,0),**ears_('Wing',(0,0,78)),'TailF':(20,0,0)},'o'),(.20,{'at':(0,.06,-.06),'Body':(-18,0,4),**ears_('Wing',(0,0,-10))}),(.29,{'at':(0,.03,-.04),**ears_('Wing',(0,0,50))}),(.44,{})]
    return B,dict(Guard=B.stand(G,1.7,idle),HitGuard=B.blow(G,hurt,0))
def winged(n,wings,arms=0.):
    """крылатый питомец висит в воздухе: wings — имена суставов крыла от плеча к кончику"""
    B=Toy(n,.45);air={'free':1.}
    def W_(*a): return {k:v for b,x in zip(wings,a) for k,v in ears_(b,x).items()}
    def beat(u,A=34,up=10,lag=.12): return W_(*((0,0,(A*(1-.22*i))*s_(u-lag*i)+(up if i==0 else 0)) for i in range(len(wings))))
    return B,air,W_,beat
def firebird(n):
    """жар-птица: шея лебедем, хвост веером; хлопает крыльями вперёд, выкрикивает пламя и раскрывается из винта"""
    B,air,W_,beat=winged(n,('Wing','Mid','Tip'));tail=lambda a,b=None,c=None,y=0.:{'TailA':(a,y,0),'TailB':(a*.7 if b is None else b,y*1.2,0),'TailC':(a*.5 if c is None else c,y*1.4,0)};legs=lambda a:ears_('Leg',(a,0,0))
    G={'at':(0,.02,-.02),'Body':(-14,0,0),'Neck1':(-6,0,0),'Head':(16,0,0),**W_((0,8,12),(0,4,-4),(0,0,0)),**tail(18),**legs(24),**air}
    def idle(u):
        f=u*3;d=beat(f,32,0);d.update({'at':(.05*s_(u),-.05*c_(f)+.03*s_(u),.02*s_(2*u)),'Body':(3*s_(f),4*s_(u),5*s_(u)),'Neck1':(4*s_(2*u),0,0),'Head':(-4*s_(2*u-.1),-14*s_(u-.1),0),**tail(8*s_(f-.2),9*s_(f-.35),10*s_(f-.5),10*s_(u-.1)),**legs(6*s_(f))});return d
    clap=[(0,{}),(.20,{'at':(0,.14,-.18),'Body':(-34,0,0),'Neck1':(-10,0,0),'Head':(26,0,0),**W_((0,34,62),(0,14,22),(0,8,20)),**tail(34),**legs(-6)}),(.30,{'at':(0,.18,-.20),'Body':(-38,0,0),'Neck1':(-12,0,0),'Head':(28,0,0),**W_((0,40,70),(0,18,26),(0,10,24)),**tail(38),**legs(-10)},'i'),
        (.42,{'at':(0,-.06,.26),'Body':(12,0,0),'Neck1':(18,0,0),'Head':(-8,0,0),**W_((0,-52,-4),(0,-34,-14),(0,-24,-16)),**tail(-16),**legs(-30)}),(.54,{'at':(0,-.08,.24),'Body':(14,0,0),'Neck1':(16,0,0),'Head':(-8,0,0),**W_((0,-44,-26),(0,-26,-20),(0,-16,-18)),**tail(-20),**legs(-24)}),(.72,{'at':(0,.02,.10),'Body':(-8,0,0),**W_((0,6,40),(0,4,16),(0,2,12)),**tail(10)}),(1.04,{})]
    cry=[(0,{}),(.20,{'at':(0,.06,-.16),'Body':(-20,0,0),'Neck1':(-46,0,0),'Head':(40,0,0),**W_((0,16,-30),(0,8,-18),(0,4,-12)),**tail(26),**legs(30)}),(.31,{'at':(0,.08,-.20),'Body':(-22,0,0),'Neck1':(-56,0,0),'Head':(46,0,0),**W_((0,18,-36),(0,10,-22),(0,6,-16)),**tail(30),**legs(34)},'i'),
        (.42,{'at':(0,.0,.22),'Body':(4,0,0),'Neck1':(44,0,0),'Head':(-34,0,0),**W_((0,30,50),(0,16,20),(0,10,16)),**tail(-10),**legs(0)}),(.52,{'at':(0,.02,.20),'Body':(2,0,6),'Neck1':(38,0,0),'Head':(-30,0,10),**W_((0,34,56),(0,18,22),(0,10,20)),**tail(-14),**legs(0)}),(.62,{'at':(0,.0,.18),'Body':(2,0,-6),'Neck1':(40,0,0),'Head':(-32,0,-10),**W_((0,26,34),(0,14,12),(0,8,8)),**tail(-8),**legs(4)}),(.78,{'at':(0,.0,.06),**W_((0,8,-22),(0,4,-14),(0,0,-10))}),(1.06,{})]
    screw=[(0,{}),(.16,{'at':(0,-.06,-.04),'Body':(10,0,0),'Neck1':(10,0,0),'Head':(-4,0,0),**W_((0,30,-52),(0,20,-40),(0,14,-30)),**tail(-6),'spin':-30}),(.30,{'at':(0,.24,.02),'Body':(-30,0,0),'Neck1':(-14,0,0),'Head':(20,0,0),**W_((0,26,-58),(0,20,-44),(0,14,-34)),**tail(10,y=26),**legs(40),'spin':180},'l'),
        (.42,{'at':(0,.20,.14),'Body':(-26,0,0),'Neck1':(10,0,0),'Head':(6,0,0),**W_((0,-10,46),(0,-6,16),(0,-4,14)),**tail(26),**legs(-10),'spin':352}),(.56,{'at':(0,.14,.14),'Body':(-20,0,0),'Neck1':(12,0,0),'Head':(2,0,0),**W_((0,-20,24),(0,-12,8),(0,-8,6)),**tail(20),**legs(-6),'spin':360}),(.76,{'at':(0,.02,.04),**W_((0,6,-26),(0,4,-14),(0,0,-10)),'spin':360}),(1.06,{'spin':360})]
    hurt=[(0,{}),(.09,{'at':(0,.08,-.18),'Body':(-34,12,14),'Neck1':(-22,0,0),'Head':(30,18,12),**W_((0,-10,50),(0,0,20),(0,0,18)),**tail(30,y=20),**legs(-20)},'o'),(.22,{'at':(0,.03,-.12),'Body':(-22,4,6),**W_((0,8,-22),(0,4,-14),(0,0,-10)),**tail(14)}),(.46,{})]
    return B,dict(Guard=B.stand(G,1.9,idle),HitGuard=B.blow(G,hurt,0),Clap=B.blow(G,clap,.41),Cry=B.blow(G,cry,.41),Screw=B.blow(G,screw,.41))
def dragonet(n):
    """дракончик надувается и плюёт, так что его самого относит назад; чихает огнём; крутит сальто"""
    B,air,W_,beat=winged(n,('Wing','Tip'));tail=lambda a,y=0.:{'TailA':(a,y,0),'TailB':(a*.8,y*1.2,0),'TailC':(a*.7,y*1.4,0)};arms=lambda a,z=0.:ears_('Arm',(a,0,z));legs=lambda a:ears_('Leg',(a,0,0))
    G={'at':(0,.02,0),'Body':(-16,0,0),'Neck1':(4,0,0),'Head':(12,0,0),**W_((0,6,14),(0,4,6)),**tail(14),**arms(-18),**legs(14),**air}
    def idle(u):
        f=u*4;d=beat(f,40,0,.15);d.update({'at':(.06*s_(u),-.05*c_(f)+.02*s_(2*u),0),'Body':(4*s_(f),6*s_(u),6*s_(u)),'Head':(4*s_(2*u),-16*s_(u-.1),10*s_(u)),**tail(6*s_(f-.2),16*s_(u-.15)),'ArmL':(16*s_(2*u),0,0),'ArmR':(-16*s_(2*u),0,0),'LegL':(10*s_(2*u+.2),0,0),'LegR':(-10*s_(2*u+.2),0,0)});return d
    puff=[(0,{}),(.20,{'at':(0,.10,-.10),'Body':(-34,0,0),'Neck1':(-20,0,0),'Head':(-10,0,0),**W_((0,28,40),(0,14,20)),**tail(28),**arms(20,20),**legs(-8)}),(.32,{'at':(0,.14,-.12),'Body':(-40,0,0),'Neck1':(-26,0,0),'Head':(-14,0,0),**W_((0,34,48),(0,18,26)),**tail(34),**arms(28,26),**legs(-14)},'i'),
        (.42,{'at':(0,.0,.24),'Body':(14,0,0),'Neck1':(22,0,0),'Head':(-14,0,0),**W_((0,-20,-24),(0,-14,-20)),**tail(-20),**arms(-50),**legs(-30)}),(.56,{'at':(0,.04,-.20),'Body':(-10,0,0),'Neck1':(12,0,0),'Head':(-6,0,0),**W_((0,-30,30),(0,-20,16)),**tail(-28),**arms(-60),**legs(-50)}),(.76,{'at':(0,-.02,-.08),'Body':(-14,0,0),**W_((0,4,-26),(0,0,-18)),**tail(4)}),(1.02,{})]
    sneeze=[(0,{}),(.12,{'at':(0,.04,-.05),'Body':(-24,0,0),'Neck1':(-12,0,0),'Head':(-14,6,12),**W_((0,10,30),(0,4,14)),**arms(0)}),(.20,{'at':(0,.0,.0),'Body':(-18,0,0),'Neck1':(-2,0,0),'Head':(2,-4,-10),**W_((0,8,-10),(0,4,-8)),**arms(-10)}),(.31,{'at':(0,.10,-.14),'Body':(-32,0,0),'Neck1':(-30,0,0),'Head':(-24,0,8),**W_((0,24,44),(0,12,24)),**tail(20),**arms(30,10),**legs(-6)},'i'),
        (.41,{'at':(0,-.10,.18),'Body':(34,0,0),'Neck1':(30,0,0),'Head':(6,0,0),**W_((0,-34,-10),(0,-22,-16)),**tail(-40),**arms(-40),**legs(30)}),(.52,{'at':(0,-.04,.10),'Body':(16,0,0),'Neck1':(16,0,0),'Head':(-2,22,14),**W_((0,-10,24),(0,-6,14)),**tail(-20),**arms(-30)}),(.62,{'at':(0,.0,.08),'Body':(4,0,0),'Neck1':(8,0,0),'Head':(0,-22,-14),**W_((0,-4,-20),(0,0,-14)),**tail(-6)}),(.76,{'Head':(6,14,8)}),(1.0,{})]
    flip=[(0,{}),(.14,{'at':(0,-.10,-.04),'Body':(12,0,0),'Neck1':(14,0,0),**W_((0,10,48),(0,6,28)),**tail(-14),**legs(40)}),(.24,{'at':(0,.26,-.10),'Body':(-130,0,0),'Neck1':(-20,0,0),'Head':(-8,0,0),**W_((0,20,-40),(0,10,-26)),**tail(-40),**arms(-60),**legs(50)},'l'),(.34,{'at':(0,.34,.0),'Body':(-280,0,0),'Neck1':(10,0,0),'Head':(0,0,0),**W_((0,20,-30),(0,10,-20)),**tail(-50),**arms(-60),**legs(50)},'l'),
        (.42,{'at':(0,.12,.22),'Body':(-352,0,0),'Neck1':(20,0,0),'Head':(-10,0,0),**W_((0,-10,44),(0,-6,24)),**tail(10),**arms(-40),**legs(-20)}),(.58,{'at':(0,.04,.12),'Body':(-370,0,0),'Neck1':(12,0,0),**W_((0,-6,-26),(0,0,-20)),**tail(20),**legs(0)}),(.76,{'at':(0,.02,.04),'Body':(-378,0,0),**W_((0,6,34),(0,4,20))}),(1.04,{'Body':(-376,0,0)})]
    hurt=[(0,{}),(.09,{'at':(0,.08,-.16),'Body':(-40,14,16),'Neck1':(-14,0,0),'Head':(-6,20,18),**W_((0,-10,50),(0,0,30)),**tail(30,20),**arms(40,20),**legs(-20)},'o'),(.22,{'at':(0,.03,-.10),'Body':(-24,4,6),**W_((0,8,-26),(0,4,-18)),**tail(18)}),(.46,{})]
    return B,dict(Guard=B.stand(G,1.6,idle),HitGuard=B.blow(G,hurt,0),Puff=B.blow(G,puff,.41),Sneeze=B.blow(G,sneeze,.41),Flip=B.blow(G,flip,.42))
def wyrm(n):
    """дракон взвёл шею, приподнял крылья и водит головой, а хвост ходит кольцами; от удара отдёргивает голову. Бросок шеей — третий удар к двум прежним"""
    r,H,N,C,I,Iq=stance(n)
    class B: pass
    B.r,B.N,B.C,B.Iq=r,N,C,Iq
    def put_(d):
        z=Pose(r,I[0],I[1]+np.array([0,0,0]))
        for b,v in d.items(): z.turn(b,EU(*v))
        return z.out()
    G={'Chest':(-3,0,0),'Neck1':(-13,0,0),'Neck2':(-6,0,0),'Neck3':(17,0,0),'Head':(6,0,0),'WingA.L':(0,-10,20),'WingA.R':(0,10,-20),'WingB.L':(0,-6,10),'WingB.R':(0,6,-10)}
    def mix_(a,b,w): return {k:tuple(np.array(a.get(k,(0,0,0)),float)*(1-w)+np.array(b.get(k,(0,0,0)),float)*w) for k in {*a,*b}}
    def guard(u):
        d={k:np.array(v,float) for k,v in G.items()};a=lambda k,*v:d.__setitem__(k,d.get(k,np.zeros(3))+np.array(v,float))
        a('Chest',1.5*s_(2*u),2*s_(u),2*s_(u));a('Neck1',3*s_(2*u),8*s_(u),0);a('Neck2',0,7*s_(u-.06),0);a('Neck3',-3*s_(2*u-.1),4*s_(u-.12),0);a('Head',2*s_(2*u-.2),-15*s_(u-.14),-6*s_(u-.1))
        for q,g in(('.L',1),('.R',-1)): a('WingA'+q,0,0,g*7*s_(2*u));a('WingB'+q,0,0,g*6*s_(2*u-.1))
        for i in range(5): a(f'Tail{i}',0,8*s_(u-.10*i),0)
        return d
    def clip_(T,f,loop,hit=0.):
        n=int(round(T*24))+1;q=[];p=[]
        for i in range(n): a,c=put_(f(i/(n-1)));q.append(a);p.append(c)
        return dict(T=T,q=np.array(q),p=np.array(p),loop=loop,hit=hit/T)
    def keyed(T,ks,hit):
        bs={b for k in ks for b in k[1]}|{*G};t=[k[0]/T for k in ks];F={b:PchipInterpolator(t,np.array([k[1].get(b,G.get(b,(0,0,0))) for k in ks],float)) for b in bs};return clip_(T,lambda u:{b:f(u) for b,f in F.items()},False,hit)
    jab=[(0,{}),(.26,{'Chest':(-12,-6,0),'Neck1':(-30,-10,0),'Neck2':(-16,-6,0),'Neck3':(26,0,0),'Head':(20,10,0),'WingA.L':(0,-16,34),'WingA.R':(0,16,-34),'Tail0':(0,10,0),'Tail1':(0,12,0),'Tail2':(0,12,0)}),(.38,{'Chest':(-14,-7,0),'Neck1':(-34,-11,0),'Neck2':(-18,-7,0),'Neck3':(28,0,0),'Head':(22,10,0),'WingA.L':(0,-18,40),'WingA.R':(0,18,-40),'Tail0':(0,12,0),'Tail1':(0,14,0),'Tail2':(0,14,0)}),
        (.53,{'Chest':(12,2,0),'Neck1':(50,4,0),'Neck2':(25,2,0),'Neck3':(-6,0,0),'Head':(-28,0,0),'WingA.L':(0,26,-10),'WingA.R':(0,-26,10),'Tail0':(0,-6,0),'Tail1':(0,-10,0),'Tail2':(0,-12,0)}),(.66,{'Chest':(10,4,0),'Neck1':(45,10,0),'Neck2':(22,8,0),'Neck3':(-6,8,0),'Head':(-18,16,24),'WingA.L':(0,20,-4),'WingA.R':(0,-20,4)}),(.80,{'Chest':(8,-4,0),'Neck1':(28,-10,0),'Neck2':(12,-8,0),'Neck3':(-6,-8,0),'Head':(-12,-16,-22),'WingA.L':(0,8,8),'WingA.R':(0,-8,-8)}),(1.3,{})]
    hurt=[(0,{}),(.10,{'Chest':(-9,8,4),'Neck1':(-26,14,0),'Neck2':(-10,10,0),'Neck3':(20,8,0),'Head':(12,18,12),'WingA.L':(0,-4,40),'WingA.R':(0,4,-40)}),(.26,{'Chest':(-6,4,2),'Neck1':(-19,7,0),'Neck3':(18,4,0),'Head':(9,8,6),'WingA.L':(0,-8,26),'WingA.R':(0,8,-26)}),(.50,{})]
    return B,dict(Guard=clip_(2.8,guard,True),HitGuard=keyed(.5,hurt,0),Jab=keyed(1.3,jab,.52))
QUADS=dict(wolf=wolf,snowwolf=snowwolf,hound=hound,boar=boar,bear=bear,varan=varan,salamander=salamander,courser=courser,rider=rider,rabbit=rabbit,sheep=sheep,deer=deer,goat=goat,ram=ram,ashgoat=ashgoat,camel=camel,paledeer=paledeer,pet_cub=cub,pet_pup=pup,pet_mosol=bones,pet_fawn=fawn)
TOYS=dict(scorpion=scorpion,king=lambda n:scorpion(n,1.3),beetle=beetle,lavabeetle=beetle,gravebeetle=beetle,turtle=turtle,sandturtle=turtle,lavaturtle=turtle,boneturtle=turtle,snowowl=owl,sandowl=owl,ashowl=owl,graveowl=owl,hedgehog=hedgehog,cactusman=cactusman,grouse=grouse,dragon=wyrm,pet_owl=owl,pet_fire=firebird,pet_drake=dragonet)
OWNED={'Calm','Guard','HitGuard','Lunge','Flank','Leap','Claws','Maul','Tusk','TuskL','Ram','Cuff','CuffL','Hug','Chomp','ChompL','Lash','Spit','SpitSide','Sabre','Sic','Backcut','Spear','Smack','Sting','Snap','Whip','Heave','Buzz','Mow','Peck','Top','Flop','Talons','Buffet','Stoop','Tumble','Bristle','Nip','Burst','Twirl','Fling','Jab','Whirl','Shake','Bonk','Moonrise','Toss','Clap','Cry','Screw','Puff','Sneeze','Flip'}
def make(n):
    """старые общие удары убираются: ими больше никто не бьёт, кроме дракона"""
    if n in QUADS: B=Beast(n);new=QUADS[n](B)
    else: B,new=TOYS[n](n)
    fit(new,B.r,B.N,B.Iq);C={k:v for k,v in B.C.items() if k not in (OWNED if n=='dragon' else OWNED|{'Attack','Attack2'})}
    put(n,B.N,C,new,os.environ.get('TO') and f"{os.environ['TO']}/{n}.anim.bytes");return n,{k:(round(float(c['T']),2),round(float(c['hit']*c['T']),2)) for k,c in new.items()}
if __name__=='__main__':
    W_=sys.argv[1:] or [*QUADS,*TOYS]
    with ProcessPoolExecutor(4) as ex:
        for a in ex.map(make,W_): print(*a)
