"""Клипы людей: выбор, усиление бега, моменты удара, собственный клип лука."""
from retarget import *
from emdl import *
from scipy.spatial.transform import Slerp
def basis(d,n): d=np.array(d,float)/np.linalg.norm(d);n=np.array(n,float);n=n-d*(n@d);n/=np.linalg.norm(n);return np.array([d,n,np.cross(d,n)]).T
def aim(d0,n0,d,n): return R.from_matrix(basis(d,n)@basis(d0,n0).T)      # поворот, ведущий пару осей в новую пару
class Pose:
    """поза в мировых поворотах; дети идут за родителями"""
    def __init__(s,rig,q,p): s.r=rig;s.q=[R.from_quat(x) for x in q];s.p=np.array(p,float)
    def world(s):
        P,Q=fk(s.r,[x.as_quat() for x in s.q],s.p);return P,Q
    def setw(s,b,W): i=s.r.i(b);_,Q=s.world();a=s.r.par[i];s.q[i]=(Q[a].inv() if a>=0 else R.identity())*W
    def turn(s,b,D): _,Q=s.world();s.setw(b,D*Q[s.r.i(b)])                       # довернуть кость в мировых осях
    def delta(s,b,D): s.setw(b,D*s.r.rot[s.r.i(b)])                              # поворот относительно Т-позы
    def arm(s,sd,target,pole,hand=None,thumb=None):
        r=s.r;sg=-1 if sd=='.R' else 1;P,Q=s.world();a=P[r.i('UpperArm'+sd)];l1=np.linalg.norm(r.pos[r.i('LowerArm'+sd)]-r.pos[r.i('UpperArm'+sd)]);l2=np.linalg.norm(r.pos[r.i('Wrist'+sd)]-r.pos[r.i('LowerArm'+sd)])
        t=np.array(target,float);d=t-a;L=np.clip(np.linalg.norm(d),abs(l1-l2)+.01,l1+l2-.004);d/=np.linalg.norm(d);c=(l1*l1+L*L-l2*l2)/(2*L);h=np.sqrt(max(0,l1*l1-c*c));po=np.array(pole,float);po=po-d*(po@d);po/=np.linalg.norm(po);e=a+d*c+po*h;w=a+d*L
        d0=np.array([sg,0,0.]);n0=np.cross(d0,[0,0,1.]);n=np.cross(e-a,w-e);n=n if np.linalg.norm(n)>1e-4 else np.cross(-po,d)
        s.delta('UpperArm'+sd,aim(d0,n0,e-a,n));s.delta('LowerArm'+sd,aim(d0,n0,w-e,n))
        s.delta('Wrist'+sd,aim(d0,[0,0,1.],hand if hand is not None else w-e,thumb if thumb is not None else [0,1,0]))
    def out(s): return np.array([x.as_quat() for x in s.q]),s.p.copy()
def keys(ks,fps=24):
    """[(время,(q,p))] -> плавный клип"""
    T=ks[-1][0];n=int(round(T*fps))+1;Q=[];P=[];ts=np.array([k[0] for k in ks])
    for i in range(n):
        t=i/(n-1)*T;k=min(len(ks)-2,np.searchsorted(ts,t,side='right')-1);u=(t-ts[k])/(ts[k+1]-ts[k]);e=ks[k][2] if len(ks[k])>2 else 's';u=u*u*(3-2*u) if e=='s' else 1-(1-u)**3 if e=='o' else u*u if e=='i' else u;a,b=ks[k][1],ks[k+1][1]
        q=np.array([Slerp([0,1],R.from_quat([x,y]))(u).as_quat() for x,y in zip(a[0],b[0])]);Q.append(q);P.append(a[1]*(1-u)+b[1]*u)
    return dict(T=T,q=np.array(Q),p=np.array(P))
def exaggerate(rig,c,bones,k):
    for b in bones:
        i=rig.i(b);q=c['q'][:,i];q=q*np.where((q@q[0])[:,None]<0,-1,1);m=R.from_quat(q[:-1]).mean();c['q'][:,i]=(m*R.from_rotvec((m.inv()*R.from_quat(q)).as_rotvec()*k)).as_quat()
    return c
def joinloop(c):
    """убирает щелчок на стыке петли"""
    n=len(c['q']);e=c['p'][-1]-c['p'][0];c['p']=c['p']-np.linspace(0,1,n)[:,None]*e;return c
def saver(rig,C):
    """кладёт готовый клип в C: обрезает, ставит на землю, сшивает петлю, меряет шаг"""
    def fin(name,c,loop=False,hit=0,cut=None,gr=True,sp=1):
        if cut: n=len(c['q']);a=int(cut[0]*(n-1));b=int(round(cut[1]*(n-1)))+1;c['T']*=(b-1-a)/(n-1);c['q']=c['q'][a:b];c['p']=c['p'][a:b]
        if gr: c['p'][:,1]-=ground(rig,c)
        if loop: joinloop(c)
        c['loop']=loop;c['hit']=hit;c['stride']=stride(rig,c) if loop else 0;C[name]=c
    return fin
def alone(which):
    """клипы на своём скелете от остальных не зависят, поэтому считаются отдельно и сразу в несколько рук"""
    from build_rigs import human
    rig=human()[1];C={};fin=saver(rig,C)
    if which=='Titan': from titans import titans;titans(rig,Pose,aim,keys,fin)
    elif which in('Golem','Yeti','Frost','Necro'): from brutes import brutes;brutes(rig,keys,fin,[which])
    elif which in('Blades','Maul','Lance','Claymore','Scythe'): from blades import blades;blades(rig,keys,fin,[which])
    elif which in RABBLE: from rabble import rabble;rabble(rig,keys,fin,[which])
    elif which in HAUNTS: from haunts import haunts;haunts(rig,keys,fin,[which])
    elif which=='Lounge': from lounge import lounge;lounge(rig,keys,fin)
    elif which in FOLKS: from manners import manners;manners(rig,keys,fin,[which])
    elif which in('Archer','Arbalest','Musket','Leaf','Boreal','Pyre','Rings'): from volley import volley;volley(rig,keys,fin,[which])
    elif which in STRIDES: from strides import strides;strides(rig,lambda n,c,*a,**k:fin(n,c,*a,gr=False,**k),STRIDES[which])
    else: from hulks import hulks;hulks(rig,keys,fin,[which])
    return C
RABBLE=('Rogue','Buckler','Corpse','Shiv','Sickle','Pot','Wraps','Club','Poach','Hex')      # рядовые враги
HAUNTS=('Flurry','Flare','Simoom','Keen','Pebble')     # духи и Камушек
FOLKS=('Miron','Rada','Marta','Toivo','Zarina','Kuzma','Savva','Hewer','Wife','Kid')     # мирные люди
STRIDES=dict(Bold=('Blades','Maul','Lance','Claymore'),Keen_=('Archer','Arbalest','Musket','Rings'),Wise=('Leaf','Boreal','Pyre'),Mob=('Rogue','Buckler','Shiv','Sickle','Club','Pebble'),Dead=('Corpse','Wraps','Hex','Pot','Poach'))      # чей бег в какую руку
ALONE=RABBLE+HAUNTS+FOLKS+tuple(STRIDES)+('Titan','Golem','Yeti','Frost','Necro','Chief','Brute','Smith','Stoker','Butcher','Warden','Blades','Maul','Lance','Claymore','Scythe','Archer','Arbalest','Musket','Leaf','Boreal','Pyre','Rings','Lounge')
def human_clips(rig,g):
    from concurrent.futures import ProcessPoolExecutor
    pool=ProcessPoolExecutor(3);own=[pool.submit(alone,n) for n in ALONE]
    k=Kay();C={};fin=saver(rig,C)
    def base(src): c=bake(g,src,rig,'Body');c['p']=c['p']-[0,rig.pos[0][1],.027];return c
    fin('Idle',base('Idle_Neutral'),True,gr=False);fin('IdleSword',base('Idle_Sword'),True,gr=False);fin('Walk',base('Walk'),True,gr=False)
    r=base('Run');exaggerate(rig,r,['UpperLeg.L','UpperLeg.R'],1.38);exaggerate(rig,r,['UpperArm.L','UpperArm.R'],1.25);fin('Run',r,True);lift=r['p'][:,1];r['p'][:,1]=lift+.05*np.abs(np.sin(np.linspace(0,2*np.pi,len(lift))))*0
    fin('Hit',base('HitRecieve'),gr=False);fin('Death',base('Death'),gr=False);fin('Slash',base('Sword_Slash'),hit=.40,gr=False);fin('Punch',base('Punch_Right'),hit=.6,gr=False)
    for n,(s,h) in dict(Dual=('Dualwield_Melee_Attack_Chop',.40),Dual2=('Dualwield_Melee_Attack_Slice',.49),Chop2=('2H_Melee_Attack_Chop',.50),Slice2=('2H_Melee_Attack_Slice',.36),Spin2=('2H_Melee_Attack_Spin',.29),Slice1=('1H_Melee_Attack_Slice_Diagonal',.40),Chop1=('1H_Melee_Attack_Chop',.55),Bolt=('2H_Ranged_Shoot',.40),Cast=('Spellcast_Shoot',.32),Raise=('Spellcast_Raise',.42),Stab2=('2H_Melee_Attack_Stab',.26),Throw=('Throw',.50),Cheer=('Cheer',0)).items(): fin(n,k.clip(s,rig),hit=h)
    fin('Idle2',k.clip('2H_Melee_Idle',rig),True);fin('Sit',k.clip('Sit_Floor_Idle',rig),True)
    # сидящий опускается до земли тазом, а не стопами
    c=C['Sit'];P=np.array([fk(rig,q,p)[0] for q,p in zip(c['q'],c['p'])]);c['p'][:,1]-=P[:,rig.i('Body'),1].min()-.13
    # лук: стойка боком, натяжение к щеке, отпускание
    st=C['Bolt'];i0=int(.5*(len(st['q'])-1));yaw=lambda a:R.from_euler('y',a,degrees=True)
    def arch(lh,rh,tw,lean=0,head=0,rthumb=(0,1,0),rhand=None,cant=.22,rp=(-1,.15,-.35),hip=-22):
        p=Pose(rig,st['q'][i0],st['p'][i0]);p.turn('Body',yaw(hip));
        for b,k_ in(('Abdomen',.3),('Torso',.5),('Chest',1.)): p.delta(b,yaw(hip+(tw-hip)*k_)*R.from_euler('x',lean*k_,degrees=True))
        p.delta('Neck',yaw(tw*.45));p.delta('Head',yaw(-4)*R.from_euler('x',head,degrees=True));p.arm('.L',lh,(.5,-.7,-.2),hand=(0,.0,1),thumb=(-cant,1,0));p.arm('.R',rh,rp,hand=rhand,thumb=rthumb);return p.out()
    idle=(C['Idle']['q'][0],C['Idle']['p'][0]);A=arch((.12,1.42,.52),(-.02,1.40,.36),-52,rhand=(.55,0,.85));B=arch((.10,1.46,.56),(-.115,1.50,.03),-66,rhand=(.35,.02,1));B2=arch((.10,1.46,.56),(-.125,1.505,.015),-68,rhand=(.35,.02,1));D=arch((.13,1.42,.55),(-.30,1.47,-.16),-74,lean=-2,rhand=(-.5,.3,.6));E_=arch((.13,1.36,.5),(-.26,1.30,-.02),-60,rhand=(-.2,-.4,.8))
    fin('Bow',keys([(0,idle),(.18,A),(.44,B),(.56,B2,'o'),(.66,D),(.84,E_),(1.1,idle)]),hit=.56/1.1,gr=True)
    # человек с посохом стоймя: из этой позы выросли другие, жители у очагов теперь стоят по-своему (manners.py)
    def folk(T,left,nod=None,loop=False,lean=0):
        c=C['Idle'];n=int(round(T*24))+1;Q=[];P_=[]
        for i in range(n):
            t=i/(n-1);j=(i/24/c['T']%1)*(len(c['q'])-1);a=int(j);p=Pose(rig,Slerp2(c['q'][a],c['q'][min(a+1,len(c['q'])-1)],j-a),c['p'][a]*(1-j+a)+c['p'][min(a+1,len(c['p'])-1)]*(j-a))
            p.arm('.R',(-.40,1.03+.008*np.sin(t*2*np.pi),.27),(-.8,-.5,-.5),hand=(.10,-.04,1),thumb=(-.03,1,.05));k=left(t)
            if k is not None: tg,ho,hand,th=k;_,Qa=p.world();q0=[p.q[rig.i(b+'.L')] for b in('UpperArm','LowerArm','Wrist')];p.arm('.L',tg,ho,hand=hand,thumb=th);
            if k is not None and left.w(t)<1:
                for b,q_ in zip(('UpperArm','LowerArm','Wrist'),q0): p.q[rig.i(b+'.L')]=Slerp([0,1],R.concatenate([q_,p.q[rig.i(b+'.L')]]))(left.w(t))
            if nod: x_,y_,z_=nod(t);p.q[rig.i('Head')]=p.q[rig.i('Head')]*R.from_euler('yxz',[y_,x_,z_],degrees=True)
            q,o=p.out();Q.append(q);P_.append(o)
        return dict(T=T,q=np.array(Q),p=np.array(P_))
    def Slerp2(a,b,u): return np.array([Slerp([0,1],R.from_quat([x,y]))(u).as_quat() for x,y in zip(a,b)])
    class Gest:
        def __init__(s,f,w): s.f=f;s.w=w
        def __call__(s,t): return s.f(t)
    st_=lambda u,a,b:(lambda x:x*x*(3-2*x))(np.clip((u-a)/(b-a),0,1));edge=lambda t,k=.16:st_(t,0,k)*(1-st_(t,1-k,1))
    none=Gest(lambda t:None,lambda t:0);c=C['Idle'];fin('Post',folk(c['T'],none),True,gr=False)
    # рык босса: сжался, распахнул руки, трясёт головой
    X=lambda d:R.from_euler('x',d,degrees=True);Y=lambda d:R.from_euler('y',d,degrees=True)
    def fury(lean,head,hx,hy,hz,yaw_=0,pole=(1,-.3,-.5)):
        p=Pose(rig,*idle)
        for b,k_ in(('Abdomen',.4),('Torso',.35),('Chest',.25)): p.turn(b,X(lean*k_))
        p.turn('Head',Y(yaw_)*X(head));p.arm('.L',(hx,hy,hz),pole);p.arm('.R',(-hx,hy,hz),(-pole[0],pole[1],pole[2]));return p.out()
    fin('Roar',keys([(0,idle),(.34,fury(30,16,.16,1.08,.46)),(.60,fury(-20,-26,.74,1.10,.02),'o')]+[(.60+.13*(i+1),fury(-20+2*(-1)**i,-26+3*(-1)**i,.74+.03*(-1)**i,1.10+.03*(-1)**i,.02,9*(-1)**i)) for i in range(5)]+[(1.75,idle)]),hit=.60/1.75,gr=True)
    fin('Pound',keys([(0,idle),(.42,fury(-18,-10,.24,2.12,-.06,0,(1,.2,.2))),(.70,fury(-24,-14,.24,2.16,-.14,0,(1,.2,.2))),(.84,fury(66,-24,.24,.62,.86,0,(1,.1,-.4)),'i'),(1.10,fury(62,-20,.24,.66,.84,0,(1,.1,-.4))),(1.7,idle)]),hit=.84/1.7,gr=True)
    # ---------- коронные приёмы героев ----------
    def limbs(p,thigh,shin,spread=0):
        """ноги: наклон бедра и голени в градусах, левая и правая"""
        for sd,a,b,sg in(('.L',thigh[0],shin[0],1),('.R',thigh[1],shin[1],-1)):
            p.turn('UpperLeg'+sd,R.from_euler('z',sg*spread,degrees=True)*X(-a));p.turn('LowerLeg'+sd,X(b));_,Q=p.world();p.setw('Foot'+sd,Q[rig.i('Foot'+sd)]*(Q[rig.i('LowerLeg'+sd)].inv()*X(a-b)*Q[rig.i('LowerLeg'+sd)]))
    def pose(lean=0,twist=0,head=0,left=None,right=None,thigh=(0,0),shin=(0,0),spread=0,src=None):
        """стойка с заданными руками: (точка, куда смотрит локоть, куда ладонь, куда большой палец)"""
        p=Pose(rig,*(src or idle))
        for b,k_ in(('Abdomen',.35),('Torso',.35),('Chest',.3)): p.turn(b,Y(twist*k_)*X(lean*k_))
        p.turn('Head',X(head))
        if left: p.arm('.L',left[0],left[1],hand=left[2] if len(left)>2 else None,thumb=left[3] if len(left)>3 else None)
        if right: p.arm('.R',right[0],right[1],hand=right[2] if len(right)>2 else None,thumb=right[3] if len(right)>3 else None)
        limbs(p,thigh,shin,spread);return p.out()
    # Огненный вихрь: сжался, распахнул клинки в стороны и держит, пока его крутит сцена
    wind=pose(24,-34,-6,((-.18,1.18,.36),(1,-.4,.2),(-1,0,.4),(0,1,0)),((-.42,1.12,-.28),(-1,-.3,-.4),(-.5,-.2,-1),(0,1,0)),(34,22),(48,40),6)
    wide=lambda k:pose(10+3*k,6*k,-8,((.70,1.24+.05*k,.02),(.2,-.6,-1),(1,.05,.12),(-.12,.2,1)),((-.70,1.24-.05*k,.02),(-.2,-.6,-1),(-1,.05,.12),(.12,.2,1)),(26,18),(34,30),12)
    fin('Whirl',keys([(0,idle),(.20,wind),(.32,wide(1),'o')]+[(.32+.28*(i+1),wide((-1)**(i+1))) for i in range(5)]+[(2.05,idle)]),hit=.30/2.05)
    # Раскат грома: верх тела от удара молотом, ноги поджаты в прыжке, приземление глубоко в присед
    c=C['Chop2'];n=len(c['q']);Q=[];P_=[]
    for i in range(n):
        t=i/(n-1);p=Pose(rig,c['q'][i],c['p'][i]);air=st_(t,.12,.28)*(1-st_(t,.42,.50));land=st_(t,.45,.52)*(1-st_(t,.66,.95));pre=st_(t,0,.09)*(1-st_(t,.10,.18))
        for b in('Abdomen','Torso'): p.turn(b,X(-9*air+13*land))
        limbs(p,(62*air+46*land+30*pre,24*air+38*land+30*pre),(96*air+74*land+52*pre,84*air+70*land+52*pre),8*land);q,o=p.out();Q.append(q);P_.append(o)
    fin('Leap',dict(T=c['T'],q=np.array(Q),p=np.array(P_)),hit=.50)
    # Ливень стрел: лук смотрит в небо, две стрелы подряд
    th=np.deg2rad(58);up=lambda v,o=(0,1.45,0):(v[0],o[1]+(v[1]-o[1])*np.cos(th)+v[2]*np.sin(th),v[2]*np.cos(th)-(v[1]-o[1])*np.sin(th));dr=lambda v:(v[0],v[1]*np.cos(th)+v[2]*np.sin(th),v[2]*np.cos(th)-v[1]*np.sin(th))
    def sky(lh,rh,tw,lean,rhand):
        p=Pose(rig,st['q'][i0],st['p'][i0]);p.turn('Body',yaw(-22))
        for b,k_ in(('Abdomen',.3),('Torso',.5),('Chest',1.)): p.delta(b,yaw(-22+(tw+22)*k_)*R.from_euler('x',lean*k_,degrees=True))
        p.delta('Neck',yaw(tw*.45)*X(-14));p.delta('Head',yaw(-4)*X(-34));p.arm('.L',up(lh),(.5,-.7,-.2),hand=dr((0,0,1)),thumb=dr((-.22,1,0)));p.arm('.R',up(rh),(-1,-.1,-.5),hand=dr(rhand),thumb=dr((0,1,0)));return p.out()
    sA=sky((.12,1.42,.52),(-.02,1.40,.36),-52,-8,(.55,0,.85));sB=sky((.10,1.46,.56),(-.115,1.50,.03),-66,-15,(.35,.02,1));sD=sky((.13,1.42,.55),(-.30,1.47,-.16),-74,-17,(-.5,.3,.6))
    fin('SkyBow',keys([(0,idle),(.20,sA),(.46,sB),(.56,sB),(.64,sD,'o'),(.84,sA),(1.04,sB),(1.10,sB),(1.18,sD,'o'),(1.40,sD),(1.75,idle)]),hit=.56/1.75)
    # Снежная буря: посох и рука подняты, тело качается вместе с ветром, в конце рывок вниз
    storm=lambda k:pose(-9-3*k,9*k,-16,((.50+.05*k,1.80+.05*k,.14),(1,-.2,-.3),(.35,1,.1),(-1,.35,0)),((-.42+.04*k,1.74-.04*k,.24),(-1,-.3,-.2),(.05,.06,1),(-.03,1,-.05)),(10,4),(12,12),7)
    fall_=pose(34,0,-14,((.34,.98,.60),(1,-.3,-.4),(.1,-.3,1),(-1,.2,.1)),((-.30,1.12,.62),(-1,-.3,-.4),(.05,-.5,1),(0,1,.5)),(40,26),(52,46),8)
    fin('Storm',keys([(0,idle),(.34,storm(1))]+[(.34+.36*(i+1),storm((-1)**(i+1))) for i in range(5)]+[(2.30,fall_,'i'),(2.55,fall_),(2.95,idle)]),hit=.34/2.95)
    # Падающая звезда: тянет её с неба двумя руками и бросает вниз
    pull=lambda k:pose(-16-3*k,-10,-30,((.30,1.92+.03*k,.02),(1,0,-.2),(.1,1,.1),(-1,.1,0)),((-.34,1.86+.03*k,.10),(-1,0,-.2),(.10,.75,.75),(-.03,1,-.6)),(8,14),(10,22),6)
    fin('Call',keys([(0,idle),(.30,pull(0)),(.62,pull(1)),(.80,pull(1)),(.95,fall_,'i'),(1.25,fall_),(1.75,idle)]),hit=.95/1.75)
    # Хватка леса: припал на колено и вогнал посох в землю
    raise_=pose(-10,0,-10,((-.16,1.62,.34),(1,-.2,-.2),(-.9,.1,.5),(0,1,0)),((-.28,1.60,.34),(-1,-.2,-.2),(.10,-.04,1),(-.03,1,.05)),(6,6),(8,8),4)
    kneel=lambda k:pose(26+3*k,0,6*k,((-.10,1.10-.02*k,.46),(1,-.2,-.2),(-.9,.1,.5),(0,1,0)),((-.22,1.02-.02*k,.46),(-1,-.2,-.2),(.10,-.04,1),(-.03,1,.05)),(84,2),(88,88),7)
    fin('Plant',keys([(0,idle),(.22,raise_),(.36,kneel(1),'i'),(.80,kneel(0)),(1.25,kneel(1)),(1.70,kneel(0)),(2.15,idle)]),hit=.36/2.15)
    # Большая жатва: парит с раскинутыми руками, потом сгребает души к себе
    hang=lambda k:pose(-16-2*k,0,-22,((.66,1.16+.04*k,.10),(.3,-.5,-1),(.9,.2,.3),(-.2,1,0)),((-.62,1.22+.04*k,.06),(-.3,-.5,-1),(-.5,.05,1),(-.1,1,.05)),(-4,20),(24,62),3)
    grasp=pose(22,26,-4,((-.02,1.26,.40),(1,-.3,-.2),(-.9,.3,.3),(.2,1,0)),((.12,1.18,.46),(-1,-.2,.1),(1,.0,.5),(0,1,0)),(30,18),(40,36),6)
    fin('Soar',keys([(0,idle),(.24,hang(0)),(.36,hang(1)),(.48,grasp,'i'),(.80,grasp),(1.30,idle)]),hit=.47/1.30)
    # ---------- вторые удары: чтобы никто не повторял одно и то же движение ----------
    lunge=((40,-12),(34,20))
    # Вереск: посох снизу вверх, будто выдёргивает корни из земли
    low=pose(26,30,-14,((.44,1.02,-.06),(1,-.2,-.6),(.2,-.8,.6),(-1,0,.2)),((-.04,.84,.44),(-1,.1,-.3),(.45,-.75,.5),(.6,-.35,.75)),(34,22),(40,34),7)
    high=pose(-12,-20,-16,((.46,1.40,.42),(1,-.4,-.3),(.2,.35,1),(-.5,1,0)),((-.46,1.76,.30),(-1,-.3,-.2),(-.05,.45,1),(-.18,1,-.35)),(12,-10),(10,16),5)
    fin('Cast2',keys([(0,idle),(.24,low),(.46,high,'i'),(.66,high),(1.05,idle)]),hit=.44/1.05)
    # Север: поднимает посох и бьёт им оземь
    lift_=pose(-10,0,-10,((-.14,1.66,.34),(1,-.2,-.2),(-.9,.1,.5),(0,1,0)),((-.28,1.60,.34),(-1,-.2,-.2),(.10,-.04,1),(-.03,1,.05)),(4,4),(6,6),5)
    stamp=lambda k:pose(20+2*k,0,-6,((-.12,1.16-.02*k,.46),(1,-.2,-.2),(-.9,.1,.5),(0,1,0)),((-.26,1.08-.02*k,.46),(-1,-.2,-.2),(.10,-.04,1),(-.03,1,.05)),(40,22),(46,40),9)
    fin('Thump',keys([(0,idle),(.26,lift_),(.42,stamp(1),'i'),(.50,stamp(-1)),(.70,stamp(0)),(1.05,idle)]),hit=.42/1.05)
    # Зола: замах свободной рукой из-за плеча, посох стоит рядом
    held=lambda z:((-.44,1.06,z),(-1,-.3,-.5),(.05,-.04,1),(-.05,1,.02))
    back=pose(-8,42,-4,((.46,1.62,-.30),(.6,.1,-1),(.1,1,-.3),(-1,.1,0)),held(.30),(26,-14),(24,18),5)
    toss=pose(20,-40,-10,((-.02,1.42,.66),(1,.1,-.2),(-.1,-.1,1),(-1,.2,0)),held(.16),(40,-18),(38,22),5)
    done=pose(26,-48,-10,((-.22,1.08,.50),(1,.1,-.2),(-.6,-.6,.5),(-.6,.6,0)),held(.14),(38,-16),(38,22),5)
    fin('Hurl',keys([(0,idle),(.26,back),(.32,back),(.46,toss,'i'),(.58,done,'o'),(.72,done),(1.05,idle)]),hit=.45/1.05)
    # Стрелки: низкий выпад, лук лежит почти плашмя
    def stride_(o,thigh,shin,spread=6): p=Pose(rig,*o);limbs(p,thigh,shin,spread);return p.out()
    lA=stride_(arch((.16,1.36,.52),(-.02,1.32,.36),-46,10,rhand=(.55,0,.85),cant=1.2,hip=-14),(30,-8),(34,20));lB=stride_(arch((.16,1.38,.56),(-.16,1.40,.02),-60,16,rhand=(.35,.02,1),cant=1.6,hip=-14),(50,-16),(54,30));lD=stride_(arch((.18,1.36,.55),(-.34,1.36,-.16),-66,14,rhand=(-.5,.3,.6),cant=1.6,hip=-14),(48,-16),(52,30))
    fin('Bow2',keys([(0,idle),(.18,lA),(.44,lB),(.56,lB),(.64,lD,'o'),(.84,lD),(1.1,idle)]),hit=.56/1.1)
    # Арбалет от бедра: отдача толкает назад
    hipa=lambda z,ln,dy=0:pose(ln,-24,-4,((.08,1.12+dy,z+.24),(1,-.5,-.2),(-.7,.1,.7),(0,1,.1)),((-.24,1.06+dy,z),(-1,-.2,-.8),(.02,.02,1),(0,1,0)),(34,-10),(34,18),8)
    fin('Bolt2',keys([(0,idle),(.22,hipa(.30,10)),(.42,hipa(.34,14)),(.50,hipa(.10,-10,.10),'o'),(.72,hipa(.26,8)),(1.0,idle)]),hit=.42/1.0)
    # Копьё сверху: рука над плечом, укол вперёд и вниз с шагом
    up_=pose(-10,-34,0,((.42,1.34,.40),(1,-.4,-.4),(.1,.1,1),(-1,.3,0)),((-.42,1.74,-.26),(-1,.2,-.4),(-.1,1,.15),(.10,-.12,1)),(18,-16),(16,22),4)
    jab=pose(26,34,-20,((.44,1.02,-.10),(1,-.2,-.7),(.3,-.8,.3),(-1,0,.3)),((-.10,1.46,.70),(-1,.3,0),(-.25,.95,.24),(.04,-.24,1)),(52,-22),(48,16),5)
    fin('Lunge',keys([(0,(C['Idle2']['q'][0],C['Idle2']['p'][0])),(.28,up_),(.34,up_),(.46,jab,'i'),(.66,jab),(1.05,(C['Idle2']['q'][0],C['Idle2']['p'][0]))]),hit=.46/1.05)
    # Чакрам левой рукой наотмашь
    curl=pose(10,-56,4,((-.34,1.24,.28),(.6,.2,1),(-1,.1,-.1),(0,1,.1)),((-.44,1.06,-.24),(-1,-.2,-.6),(-.3,-.8,.2),(0,.2,1)),(22,8),(30,26),6)
    fling=pose(6,38,-6,((.62,1.40,.40),(.4,-1,-.2),(.75,.1,.7),(-.2,1,.2)),((-.50,1.12,.10),(-1,-.3,-.4),(-.5,-.5,.6),(.2,.5,1)),(40,-20),(34,18),7)
    fin('Throw2',keys([(0,idle),(.30,curl),(.36,curl),(.48,fling,'i'),(.68,fling),(1.05,idle)]),hit=.47/1.05)
    # ---------- от скуки: осмотреться из-под руки, оглянуться, размять плечи ----------
    # Начало и конец каждого клипа совпадают со стойкой героя: с посохом, с тяжёлым оружием в двух руках, с луком
    first=lambda n:(C[n]['q'][0],C[n]['p'][0]);post=first('Post');two=first('Idle2')
    def turned(p,y_): p=Pose(rig,*p);p.turn('Head',Y(y_));return p.out()
    shade_=lambda sg:((sg*.13,1.74,.20),(sg,.1,-.1),(-sg,.12,.25),(0,-.2,-1))
    def scout(src,sg):
        f=lambda y_:turned(pose(6,y_*.5,2,shade_(1) if sg>0 else None,shade_(-1) if sg<0 else None,(4*(sg>0),4*(sg<0)),(5,5),3,src),y_);g_=34*sg
        return keys([(0,src),(.45,f(0)),(.95,f(g_)),(1.35,f(g_)),(1.95,f(-g_)),(2.35,f(-g_)),(2.9,src)])
    fin('ScoutStaff',scout(post,1))
    look_=lambda y_,x_:turned(pose(3,y_*.35,x_),y_)
    fin('Glance',keys([(0,idle),(.40,look_(44,-4)),(1.0,look_(44,2)),(1.5,look_(-44,-2)),(2.1,look_(-44,4)),(2.6,idle)]))
    roll_=lambda a,b:pose(a,b,-a*1.2,((.44,1.42,-.24),(1,.3,-.3),(-.4,.9,.1),(-1,-.3,0)),None,(2,2),(4,4),3,two)
    fin('Stretch',keys([(0,two),(.40,roll_(-12,0)),(.85,roll_(-14,24)),(1.30,roll_(-14,-24)),(1.70,roll_(-8,0)),(2.2,two)]))
    # ---------- Ворон: мушкет держат две руки. Правая у замка, левая под ложем в reach метрах впереди ----------
    unit=lambda v:np.array(v,float)/np.linalg.norm(v);off=lambda v,d:unit(np.array(v,float)-np.array(d)*(np.array(v,float)@np.array(d)))
    def gun(G,d,up=(0,1,0),reach=.24,tw=0,hip=0,lean=0,head=(0,0,0),thigh=(0,0),shin=(0,0),spread=0,hl=(-1,.35,0),src=None,left=None,rp=(-1,-.5,-.6),lp=(.7,-.8,-.1)):
        p=Pose(rig,*(src or idle));p.turn('Body',Y(hip))
        for b,k_ in(('Abdomen',.3),('Torso',.35),('Chest',.35)): p.turn(b,Y((tw-hip)*k_)*X(lean*k_))
        p.delta('Neck',Y(tw*.4));p.delta('Head',Y(head[1])*X(head[0])*R.from_euler('z',head[2],degrees=True));limbs(p,thigh,shin,spread)
        d=unit(d);u=off(up,d);G=np.array(G,float);p.arm('.R',tuple(G-d*.125-u*.032),rp,hand=tuple(d),thumb=tuple(u))
        if left: p.arm('.L',left[0],left[1],hand=left[2] if len(left)>2 else None,thumb=left[3] if len(left)>3 else None)
        else: h=off(hl,d);p.arm('.L',tuple(G+d*reach+u*.012-h*.125-d*.032),lp,hand=tuple(h),thumb=tuple(d))
        return p.out()
    HG,HD_=(-.215,1.055,.235),(.74,.50,.36)      # на груди наискось, дулом к левому плечу
    hold=lambda src=None,dy=0,**k:gun((HG[0],HG[1]+dy,HG[2]),HD_,(-.45,.85,.1),.22,-6,0,3,**dict(dict(head=(2,6,0),hl=(-.55,.6,-.55)),**k),src=src)
    c=C['Idle'];n=len(c['q']);H_=[hold((c['q'][i],c['p'][i]),.007*np.sin(i/(n-1)*2*np.pi)) for i in range(n)];fin('Hold',dict(T=c['T'],q=np.array([a for a,_ in H_]),p=np.array([b for _,b in H_])),True,gr=False)
    rest=(C['Hold']['q'][0],C['Hold']['p'][0])
    # выстрел от плеча: вскинул, прицелился, отдача бросает дуло вверх
    ready_=gun((-.13,1.30,.24),(.18,.05,1),tw=-34,hip=-16,lean=4,head=(4,-4,-4),thigh=(20,-8),shin=(22,16),spread=5)
    aim_=lambda k:gun((-.105,1.425+.004*k,.255),(.03,-.01,1),tw=-46,hip=-22,lean=7,head=(9,-2,-9),thigh=(26,-14),shin=(26,20),spread=6)
    kick=gun((-.130,1.455,.165),(.02,.34,1),tw=-54,hip=-24,lean=-9,head=(-3,-2,-5),thigh=(14,-18),shin=(18,30),spread=6)
    fin('Aim',keys([(0,rest),(.16,ready_),(.32,aim_(0)),(.44,aim_(1)),(.50,kick,'o'),(.72,aim_(0)),(.88,ready_),(1.20,rest)]),hit=.44/1.20)
    # с колена
    knee=lambda k:gun((-.105,1.425+.004*k,.255),(.03,.03,1),tw=-40,hip=-14,lean=10,head=(7,-2,-9),thigh=(78,6),shin=(84,82),spread=7)
    kneekick=gun((-.130,1.455,.170),(.02,.36,1),tw=-48,hip=-16,lean=-6,head=(-4,-2,-5),thigh=(74,2),shin=(82,84),spread=7)
    fin('Aim2',keys([(0,rest),(.20,knee(0)),(.44,knee(1)),(.50,kneekick,'o'),(.72,knee(0)),(.86,ready_),(1.20,rest)]),hit=.44/1.20)
    # картечь от бедра: выпад и сильная отдача с шагом назад
    hipl=lambda k:gun((-.20,1.02,.20+.02*k),(.10,.0,1),tw=-26,hip=-10,lean=14+2*k,head=(-6,0,0),thigh=(48,-22),shin=(50,22),spread=9)
    blast=gun((-.24,1.10,.06),(.04,.62,1),tw=-40,hip=-16,lean=-20,head=(8,0,4),thigh=(8,30),shin=(14,44),spread=10)
    fin('Scatter',keys([(0,rest),(.20,hipl(0)),(.42,hipl(1)),(.50,blast,'o'),(.70,blast),(.96,ready_),(1.30,rest)]),hit=.42/1.30)
    # Воронья стая: выстрел в небо, левая рука зовёт птиц и показывает им на врага
    call=((.30,1.62,.16),(1,-.3,-.4),(.35,1,.15),(-1,.35,.2));send=((.16,1.40,.48),(1,-.4,-.2),(-.12,.02,1),(-.2,1,0))
    sky_=lambda k,l,lean=-6:gun((-.36,1.72+.03*k,.10),(-.10,1,.16),(-.1,-.1,1),tw=8,lean=lean,head=(-16,0,0),thigh=(16,-6),shin=(18,12),spread=8,left=l,rp=(-1,-.1,-.3))
    point=lambda k:gun((-.30,1.10,.16),(-.15,.62,.75),(-.1,1,-.8),tw=-22,hip=-8,lean=7,head=(2,0,0),thigh=(36,-14),shin=(38,18),spread=7,left=((send[0][0],send[0][1]+.02*k,send[0][2]),*send[1:]))
    fin('Flock',keys([(0,rest),(.20,sky_(0,call)),(.36,sky_(1,call)),(.42,sky_(-2,call,-16),'o'),(.62,sky_(0,call)),(.84,point(0)),(1.15,point(1)),(1.45,point(0)),(1.80,rest)]),hit=.38/1.80)
    # от скуки: смотрит из-под руки, говорит с вороном на плече
    low_=lambda y_,l:gun((-.27,1.00,.18),(.30,-.42,.85),(0,1,.4),tw=y_*.4,lean=5,head=(2,y_,0),thigh=(4,0),shin=(5,5),spread=3,left=l);eye=((.15,1.74,.20),(1,.1,-.1),(-1,.12,.25),(0,-.2,-1))
    fin('ScoutGun',keys([(0,rest),(.45,low_(0,eye)),(.95,low_(36,eye)),(1.35,low_(36,eye)),(1.95,low_(-36,eye)),(2.35,low_(-36,eye)),(2.9,rest)]))
    pat=lambda k,y_=46:gun((-.24,1.00,.20),(.45,-.25,.85),(0,1,.3),tw=6,lean=2,head=(-2+7*k,y_,-6+8*k),thigh=(3,3),shin=(4,4),spread=3,left=((.38+.02*k,1.52+.03*k,.20),(1,-.5,-.1),(-.30,.75,-.75),(-1,-.2,.2)))
    fin('Whisper',keys([(0,rest),(.50,pat(0)),(.80,pat(1)),(1.05,pat(0)),(1.30,pat(1)),(1.60,pat(0)),(1.95,pat(.6)),(2.5,rest)]))
    from gaits import gaits;gaits(rig,C,Pose,exaggerate,limbs,fin)
    from stances import stances;from idlers import idlers;from captives import captives;H=stances(rig,C,Pose,pose,limbs,keys,fin);idlers(H,C,keys,fin);captives(H,C,Pose,rig,keys,fin)
    for q in own:
        d=q.result();same=set(d)&set(C);assert not same,f'клипы с такими именами уже есть: {same}';C.update(d)
    for n in SPARE: del C[n]
    return C
# Заготовки, из которых собраны другие клипы: сами в игре не нужны и места в ней не занимают
SPARE='Slash Punch Dual Dual2 Chop2 Slice2 Slice1 Chop1 Stab2 Idle2 Post Cast2 Thump Hurl Throw2 ScoutStaff Aim Aim2 Scatter GuardOne GuardDual GuardClaw'.split()
TIP={'Spin2':('.R',),'Cast':('.R',),'Raise':('.R',),'Throw':('.R',),'Whirl':('.L','.R'),'Leap':('.R',)}
def tipspeed(rig,c,sd,L=.8):
    i=rig.i('Wrist'+sd);sg=-1 if sd=='.R' else 1;X=[]
    for q,p in zip(c['q'],c['p']): P,Q=fk(rig,q,p);D=Q[i]*rig.rot[i].inv();X.append(P[i]+D.apply([sg*.13,0,L]))
    X=np.array(X);v=np.linalg.norm(np.diff(X,axis=0),axis=1);return X,v
if __name__=='__main__':
    g,rig=human();C=human_clips(rig,g)
    for n,s in TIP.items():
        c=C[n]
        for sd in s: X,v=tipspeed(rig,c,sd);print(n,sd,round(float(c['T']),2),'скорость',(v*24).round(0).astype(int).tolist(),'z',X[::3,2].round(1).tolist())
    print(write_anims(__import__('os').environ.get('OUT','out')+'/human.anim.bytes',rig,C));print({n:(round(float(c['T']),2),round(c['stride'],2)) for n,c in C.items() if c['loop']})
