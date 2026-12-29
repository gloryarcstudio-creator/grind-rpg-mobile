"""Вторые удары зверей. Берёт готовые модель и клипы и дописывает в файл клипов новые движения,
поэтому запускается после сборки всех моделей. Повторный запуск заменяет дописанное, а не копит.
Запуск: OUT=ПАПКА python moves.py [имена]"""
import os,sys,struct,numpy as np
from emdl import s8,qf,vf
from rig import Rig
from anims import Pose,keys
from own import author,EU,s_,c_,sm
from retarget import fk
from scipy.spatial.transform import Rotation as R
from concurrent.futures import ProcessPoolExecutor
OUT=os.environ.get('OUT','out');ADDED=('Attack2','Spit')
# ---------- чтение готовых файлов ----------
def name(b,o): n=b[o];return b[o+1:o+1+n].decode(),o+1+n
def skeleton(f):
    """скелет из файла модели, в правой системе координат"""
    b=open(f,'rb').read();o=4;_,o=name(b,o);height,_=struct.unpack_from('<ff',b,o);o+=8;n=b[o];o+=1;L=[]
    for _ in range(n):
        k,o=name(b,o);par,fl=struct.unpack_from('<bB',b,o);o+=2;p=vf(struct.unpack_from('<3f',b,o));q=qf(struct.unpack_from('<4f',b,o+12));o+=28+(28 if fl&2 else 0);L.append((k,par,p,R.from_quat(q)))
    P=[];Q=[]
    for k,a,p,q in L: P.append(p if a<0 else P[a]+Q[a].apply(p));Q.append(q if a<0 else Q[a]*q)
    N=[k for k,*_ in L];return Rig(N,{k:(N[a] if a>=0 else None) for k,a,*_ in L},dict(zip(N,P)),dict(zip(N,Q))),height
def clips(f):
    """имена костей и клипы: сырые байты и первый кадр"""
    b=open(f,'rb').read();n=b[4];o=5;N=[]
    for _ in range(n): k,o=name(b,o);N.append(k)
    m,=struct.unpack_from('<H',b,o);o+=2;C={}
    for _ in range(m):
        s=o;k,o=name(b,o);T,fr,loop,st,hit=struct.unpack_from('<fHBff',b,o);o+=15;p=np.frombuffer(b,'<i2',fr*3,o).reshape(fr,3)/4096;q=np.frombuffer(b,'<i2',fr*n*4,o+fr*6).reshape(fr,n,4)/32000;o+=fr*6+fr*n*8;C[k]=(b[s:o],vf(p[0]),qf(q[0]))
    return N,C
def store(f,N,C,new,drop=ADDED):
    b=b'EMA2'+struct.pack('<B',len(N))+b''.join(s8(k) for k in N);keep=[v[0] for k,v in C.items() if k not in drop]
    for k,c in new.items():
        q=qf(c['q']).copy();q*=np.where(q[...,3:]<0,-1,1);keep.append(s8(k)+struct.pack('<fHBff',c['T'],len(q),int(bool(c.get('loop'))),0,c['hit'])+np.round(np.clip(vf(c['p']),-7.9,7.9)*4096).astype('<i2').tobytes()+np.round(q*32000).astype('<i2').tobytes())
    open(f,'wb').write(b+struct.pack('<H',len(keep))+b''.join(keep))
# ---------- четвероногие ----------
class Quad:
    """позы от первого кадра стойки; размеры берутся от роста в холке"""
    def __init__(s,r,I): s.r=r;s.q,s.p=I;s.k=r.pos[r.i('Back')][1]
    def pose(s,pitch=0,neck=0,head=0,fore=0,hind=0,fold=0,dz=0,dy=0,yaw=0,roll=0,turn=0,bow=0,paw=None,tail=(0,0),spin=0):
        """pitch — поднять перёд; fore, hind — ноги вперёд; fold — подогнуть передние; paw — правая лапа (вверх, вбок)"""
        r=s.r;X=lambda a:R.from_euler('x',a,degrees=True);z=Pose(r,s.q,s.p+np.array([0,dy,dz])*s.k);_,W=z.world()
        z.turn('Back',R.from_euler('yxz',[yaw,-pitch,roll],degrees=True))
        if bow: z.turn('Torso2',X(bow))
        for sd,k in(('.L',1),('.R',.86)):
            z.setw('BackShoulder'+sd,W[r.i('BackShoulder'+sd)])
            if hind: z.turn('BackLeg'+sd,X(-hind*k))
            z.setw('FrontShoulder'+sd,R.from_euler('x',-pitch*.35,degrees=True)*W[r.i('FrontShoulder'+sd)])
            if fore: z.turn('FrontUpperLeg'+sd,X(-fore*k))
            if fold: z.turn('FrontLowerLeg'+sd,X(fold*k))
        if paw: z.turn('FrontUpperLeg.R',R.from_euler('y',paw[1],degrees=True)*R.from_euler('z',-paw[2] if len(paw)>2 else 0,degrees=True)*X(-paw[0]))
        z.turn('Neck1',R.from_euler('yxz',[turn*.5,neck,0],degrees=True));z.turn('Head',R.from_euler('yx',[turn*.5,head],degrees=True))
        for b,k in(('Tail1',.5),('Tail4',.3),('Tail6',.2)):
            if b in r.names and (tail[0] or tail[1]): z.turn(b,R.from_euler('yx',[tail[0]*k,tail[1]*k],degrees=True))
        if spin: z.q[0]=R.from_euler('y',spin,degrees=True)*z.q[0]
        return z.out()
    def rest(s): return s.q,s.p
def clip(ks,hit): c=keys(ks);c['hit']=hit/ks[-1][0];return c
def pounce(Q,up=.34,far=.55):
    """припал к земле, прыгнул и вцепился сверху"""
    p=Q.pose;I=Q.rest();return clip([(0,I),(.24,p(-9,-16,-6,18,16,0,-.22,-.17,tail=(0,18))),(.42,p(24,-14,-14,62,-34,22,far*.6,up,tail=(0,-34)),'o'),(.56,p(-12,34,22,40,-14,0,far,-.06,tail=(0,-16)),'i'),(.72,p(-9,26,18,26,-6,0,far*.8,-.09)),(1.1,I)],.54)
def swipe(Q):
    """привстал и наотмашь ударил правой лапой"""
    p=Q.pose;I=Q.rest();return clip([(0,I),(.30,p(24,-10,-6,8,0,0,-.12,.02,yaw=-14,turn=-10,paw=(72,-52,34))),(.40,p(27,-12,-8,8,0,0,-.10,.03,yaw=-16,turn=-12,paw=(84,-62,38))),(.54,p(9,14,6,0,0,0,.22,-.05,yaw=20,turn=14,paw=(66,54,0)),'i'),(.72,p(4,16,8,0,0,0,.18,-.06,yaw=22,turn=16,paw=(30,50,0))),(1.15,I)],.53)
def gore(Q):
    """нагнул голову, рванул вперёд и поддел клыками"""
    p=Q.pose;I=Q.rest();return clip([(0,I),(.26,p(-8,24,20,-14,12,0,-.30,-.10,tail=(0,-20))),(.44,p(-11,30,18,26,-26,0,.42,-.10),'i'),(.56,p(13,-34,-30,34,-20,18,.62,.06,roll=7,turn=12),'o'),(.70,p(9,-26,-22,16,-10,0,.52,.0,roll=5,turn=10)),(1.1,I)],.50)
def rear(Q,butt=False):
    """встал на дыбы и обрушился копытами, а рогатые ещё и лбом"""
    p=Q.pose;I=Q.rest();n=(34,30) if butt else (10,4);return clip([(0,I),(.14,p(-6,8,6,0,6,0,-.06,-.07)),(.42,p(40,-10,16,54,0,62,-.16,.03)),(.54,p(43,-12,18,66,0,70,-.14,.04)),(.70,p(-9,*n,10,-8,0,.30,-.07),'i'),(.84,p(-7,n[0]*.8,n[1]*.8,6,-6,0,.26,-.06)),(1.2,I)],.69)
def whip(Q,rider=False):
    """крутанулся на месте и хлестнул хвостом"""
    a=lambda u:360*(.30*sm(u,.06,.34)+.40*sm(u,.26,.52)+.30*sm(u,.50,.88));T=1.15;n=int(round(T*24))+1;q=[];o=[]
    for i in range(n):
        u=i/(n-1);w=sm(u,.04,.2)*(1-sm(u,.7,.95));v=np.sin(np.pi*sm(u,.2,.72));g=w*np.sin(u*2*np.pi*4)
        x,y=Q.pose(-4*w,-6*w,0,22*g,-22*g,0,.10*v,-.10*w,turn=-26*v,tail=(-150*v+60*w*sm(u,.55,.75),-14*v),spin=-a(u));q.append(x);o.append(y)
    return dict(T=T,q=np.array(q),p=np.array(o),hit=.47)
def slash(Q):
    """гиена привстала на дыбы, а седок рубанул саблей наотмашь"""
    p=Q.pose;I=Q.rest();c=clip([(0,I),(.26,p(17,-12,-6,20,0,26,-.16,.02,tail=(0,20))),(.36,p(20,-14,-6,26,0,32,-.16,.03,tail=(0,24))),(.50,p(-7,24,8,14,-6,0,.34,-.06,tail=(0,-14)),'i'),(.68,p(-6,20,6,10,-4,0,.28,-.05)),(1.05,I)],.47);r=Q.r;n=len(c['q'])
    a,b,h=(r.i(k) for k in('Rider','RiderArm','RiderHead'));W=r.rot[r.par[a]]
    for i in range(n):
        u=i/(n-1);w=sm(u,.0,.32)*(1-sm(u,.38,.48));d=sm(u,.38,.50)*(1-sm(u,.66,1))
        for k,q in((a,W.inv()*EU(-12*w+24*d,-30*w+38*d,0)*W),(b,EU(-64*w+66*d,40*w-50*d,-20*w+34*d)),(h,EU(4*w-10*d,24*w-28*d))): c['q'][i,k]=(R.from_quat(c['q'][i,k])*q).as_quat()
    return c
def spit(Q):
    """откинул голову, раздулся и плюнул огнём"""
    p=Q.pose;I=Q.rest();return clip([(0,I),(.34,p(15,-26,-18,6,0,0,-.18,.0,tail=(0,-24))),(.42,p(17,-30,-20,6,0,0,-.20,.0,tail=(0,-26))),(.52,p(-5,16,-8,16,-8,0,.18,-.07,tail=(0,22)),'i'),(.72,p(-4,12,-6,12,-6,0,.14,-.06,tail=(0,16))),(1.1,I)],.50)
# ---------- жуки, скорпионы, черепахи, совы и прочие со своим скелетом ----------
def toss(r,k):
    """жук подсовывает рога под врага и рывком вскидывает"""
    def f(u):
        w=sm(u,0,.30)*(1-sm(u,.34,.46));h=sm(u,.36,.48)*(1-sm(u,.62,.95));j=np.sin(np.pi*sm(u,.36,.60));rot=dict(Body=EU(13*w-24*h),Head=EU(24*w-40*h),ShellL=EU(0,-10*h,34*h),ShellR=EU(0,10*h,-34*h))
        for sd,s in(('.L',1),('.R',-1)):
            for i in range(3): rot[f'Up{i}{sd}']=EU(0,-s*((-14*w+30*h) if i==0 else 12*w-14*h),s*(10*w+(26*h if i==0 else -6*h)));rot[f'Lo{i}{sd}']=EU(0,0,-s*(12*w+(18*h if i==0 else -8*h)))
        return (0,k*(-.07*w+.10*j),k*(-.14*w+.38*h)),rot
    return author(r,1.,f,hit=.46)
def pincers(r,k,big=1.):
    """клешни по очереди: левая, правая, корпус доворачивается следом"""
    def f(u):
        w=sm(u,0,.22)*(1-sm(u,.26,.36));a=sm(u,.25,.37)*(1-sm(u,.42,.58));b=sm(u,.46,.58)*(1-sm(u,.68,.95));p=sm(u,.36,.42)*(1-sm(u,.5,.6))+sm(u,.57,.62)*(1-sm(u,.72,.85))
        rot=dict(Body=EU(-4*w+5*(a+b),-16*w-20*b+22*a),Head=EU(6*(a+b),10*a-10*b));t=s_(u*2)*.5
        for i in range(5): rot[f'Tail{i}']=EU(-5*w+3*(a+b),7*t)
        rot['Arm.L']=EU(0,34*w-46*a+16*b,20*w-6*a);rot['Fore.L']=EU(0,20*w-40*a,0);rot['Pinch.L']=EU(0,26*(w+a)-30*p,0)
        rot['Arm.R']=EU(0,-12*w-34*a+46*b,-20*a+6*b);rot['Fore.R']=EU(0,-20*a+40*b,0);rot['Pinch.R']=EU(0,-26*(a+b)+30*p,0)
        for sd,s in(('.L',1),('.R',-1)):
            for i in range(4): rot[f'Up{i}{sd}']=EU(0,s*(9*w-12*(a+b))*(1 if i<2 else .5)+(10*a-10*b),s*6*max(0,s_(u*3+i*.5))*(1-u))
        return (0,-.04*k*(a+b),k*(-.10*w+.24*a+.32*b)),rot
    return author(r,1.1,f,hit=.36)
def spinshell(r,k):
    """прячет голову и лапы и волчком бьёт панцирем"""
    def f(u):
        w=sm(u,.0,.20)*(1-sm(u,.72,.95));y=720*sm(u,.12,.80);h=np.sin(np.pi*sm(u,.25,.85));tk=w
        return (0,k*(-.13*w+.06*h),k*.34*h),dict(Body=EU(0,y,5*s_(u*4)*w),Neck1=EU(44*w),Head=EU(34*w),TailA=EU(-30*w),LegFL=EU(-30*tk,0,46*tk),LegFR=EU(-30*tk,0,-46*tk),LegBL=EU(30*tk,0,46*tk),LegBR=EU(30*tk,0,-46*tk))
    return author(r,1.15,f,hit=.46)
def buffet(r,k):
    """сова откидывается и бьёт обоими крыльями вперёд"""
    def f(u):
        w=sm(u,0,.32)*(1-sm(u,.37,.47));h=sm(u,.36,.47)*(1-sm(u,.60,.95));z=1-w-h
        return (0,k*(.10*w-.12*h),k*(-.12*w+.36*h)),dict(Body=EU(18*z-34*w+4*h),Head=EU(-18*z+30*w-8*h),WingL=EU(0,34*w-62*h,30*w-14*h+7*z),WingR=EU(0,-34*w+62*h,-30*w+14*h-7*z),TipL=EU(0,20*w-44*h,18*w),TipR=EU(0,-20*w+44*h,-18*w),TailF=EU(-24*w+16*h),LegL=EU(30*z+10*w-26*h),LegR=EU(30*z+10*w-26*h))
    return author(r,.95,f,hit=.46)
def twirl(r,k):
    """кактус раскидывает руки и крутится, рассыпая иглы"""
    def f(u):
        w=sm(u,0,.16)*(1-sm(u,.16,.30));h=sm(u,.18,.34)*(1-sm(u,.68,.92));y=-26*w+746*sm(u,.18,.86)-26*sm(u,.18,.86);j=np.sin(np.pi*sm(u,.2,.74))
        return (0,k*(-.06*w+.10*j),k*.08*j),{'Body':EU(-4*w,y,5*s_(u*3)*h),'Head':EU(-6*w+6*h,14*w-16*h),'Arm.L':EU(0,0,-14*w-10*h),'Arm.R':EU(0,0,14*w+10*h),'Fore.L':EU(0,0,-64*h),'Fore.R':EU(0,0,64*h),'Leg.L':EU(16*s_(u*4)*h),'Leg.R':EU(-16*s_(u*4)*h)}
    return author(r,1.1,f,hit=.44)
def bristle(r,k):
    """ёж разворачивается и прыгает на врага иглами"""
    def f(u):
        w=sm(u,0,.22)*(1-sm(u,.30,.42));t=180*sm(u,.05,.34)+180*sm(u,.62,.95);h=sm(u,.32,.46)*(1-sm(u,.55,.70));j=np.sin(np.pi*sm(u,.28,.60))
        return (0,k*(-.06*w+.24*j),k*(-.06*w+.34*h)),dict(Body=EU(12*w-20*h+6*j,t),Head=EU(26*(w+h)),LegFL=EU(-26*j),LegFR=EU(-26*j),LegBL=EU(30*j),LegBR=EU(30*j))
    return author(r,1.,f,hit=.45)
def drake(r,k,I):
    """дракон с размаху бьёт лапой и крылом, шея уходит в сторону и возвращается"""
    T=1.25;n=int(round(T*24))+1;q=[];o=[]
    for i in range(n):
        u=i/(n-1);w=sm(u,0,.30)*(1-sm(u,.34,.46));h=sm(u,.34,.46)*(1-sm(u,.62,.96));z=Pose(r,I[0],I[1]+np.array([0,k*(.03*w-.03*h),k*(-.08*w+.12*h)]));t=lambda b,x=0,y=0,c=0:z.turn(b,EU(x,y,c))
        t('Body',-6*w+5*h,-14*w+16*h);t('Chest',-14*w+8*h,-12*w+14*h,6*w-5*h);t('Neck1',-10*w+14*h,-18*w+20*h);t('Neck3',-8*w+12*h,-14*w+18*h);t('Head',10*w-6*h,-8*w+8*h)
        t('Arm.R',-74*w-58*h,-34*w+46*h,-22*w);t('Fore.R',-20*w+24*h);t('Paw.R',-26*w+20*h);t('Arm.L',6*w);t('WingA.R',0,-20*w+34*h,-26*w+20*h);t('WingB.R',0,-10*w+22*h);t('WingA.L',0,0,14*w-6*h)
        for i_ in range(5): t(f'Tail{i_}',0,8*w-9*h)
        a,b=z.out();q.append(a);o.append(b)
    return dict(T=T,q=np.array(q),p=np.array(o),hit=.45)
CAT=('bear','pet_cub');HORN=('goat','ram','ashgoat');TAIL=('varan','rider')
SKIP=('rabbit','grouse','cage','human','fir','copper','rime','bloom','glass','shroom')
def fit(new,r,N,Iq):
    """кости, которых нет в модели, стоят как в стойке"""
    for c in new.values():
        full=np.tile(Iq,(len(c['q']),1,1))
        for i,b in enumerate(r.names):
            if b in N: full[:,N.index(b)]=c['q'][:,i]
        c['q']=full
def stance(n):
    """скелет модели, рост, имена костей файла клипов, клипы и стойка"""
    N,C=clips(f'{OUT}/{n}.anim.bytes');r,H=skeleton(f'{OUT}/{n}.bytes');q=np.tile([0,0,0,1.],(len(r.names),1));Ip,Iq=C['Idle'][1],C['Idle'][2]
    for i,b in enumerate(r.names):
        if b in N: q[i]=Iq[N.index(b)]
    return r,H,N,C,(q,Ip),Iq
def make(n):
    f=f'{OUT}/{n}.anim.bytes';r,H,N,C,I,Iq=stance(n)
    S=set(r.names);new={}
    if 'FrontUpperLeg.L' in S:
        Q=Quad(r,I)
        if n=='salamander': new['Spit']=spit(Q)
        elif n=='courser': new['Attack2']=slash(Q)
        elif n in TAIL: new['Attack2']=whip(Q,n=='rider')
        elif n in CAT: new['Attack2']=swipe(Q)
        elif n=='boar': new['Attack2']=gore(Q)
        elif 'Tail4' not in N: new['Attack2']=rear(Q,n in HORN)
        else: new['Attack2']=pounce(Q)
    elif 'Jaw' in S and 'Paw.R' in S: new['Attack2']=drake(r,H,I)
    elif 'Pinch.L' in S: new['Attack2']=pincers(r,H/1.15)
    elif 'ShellL' in S: new['Attack2']=toss(r,H/1.15)
    elif 'LegFL' in S and 'TailA' in S: new['Attack2']=spinshell(r,H/1.25)
    elif 'LegFL' in S: new['Attack2']=bristle(r,H)
    elif 'Head' in S: new['Attack2']=twirl(r,H/1.5)
    elif 'TailF' in S: new['Attack2']=buffet(r,H/1.2)
    if not new: return n,None
    fit(new,r,N,Iq);store(f,N,C,new);return n,{k:(round(float(c['T']),2),round(float(c['hit']),2)) for k,c in new.items()}
if __name__=='__main__':
    W=sys.argv[1:] or sorted(x[:-11] for x in os.listdir(OUT) if x.endswith('.anim.bytes') and x[:-11] not in SKIP)
    with ProcessPoolExecutor(4) as ex:
        for a in ex.map(make,W): print(*a)
