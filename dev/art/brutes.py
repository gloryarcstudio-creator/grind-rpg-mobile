"""Движения больших врагов на их собственных скелетах. Голем и йети ходят как огромные обезьяны: опираются на кулаки, йети бежит скачками.
Хозяин Стужи держит секиру двумя руками, опускает её до земли и косит ею понизу, на бегу волочит за собой.
Морок не ходит вовсе: он висит над землёй, тянет к себе мёртвых левой рукой и вонзает посох в печать под собой.
Точки поз меряются ростом модели, поэтому одни и те же приёмы ложатся и на голема, и на йети."""
from retarget import *
from heavy import Heavy,R,X,Y,Z,aim
SHAPE=dict(Golem=(1.62,.72,1.08,1.28,1.85,1.75,1,.16),Yeti=(1.34,.78,1.05,1.30,1.45,1.35,1,.17),Frost=(1.6,1.,1.02,1.08,1.28,1.12,1,.04),Necro=(1.42,1.02,1.04,1.06,1.30,1.12,1,.05))      # те же числа, что в monsters.py и dead.py
V=lambda *a:np.array(a,float);unit=lambda v:V(*v)/np.linalg.norm(v);sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def brutes(rig,keys,fin,only=None):
    def body(n): return Heavy(rig,SHAPE[n],SHAPE[n][0])
    if not only or 'Golem' in only: golem(body('Golem'),keys,fin)
    if not only or 'Yeti' in only: yeti(body('Yeti'),keys,fin)
    if not only or 'Frost' in only: frost(body('Frost'),keys,fin,rig)
    if not only or 'Necro' in only: necro(body('Necro'),keys,fin,rig)
def step(u,A,B,duty,lift):
    """лапа на круге: впереди в миг опоры, едет назад ровно, потом по дуге вперёд. Отдаёт z, высоту и долю переноса"""
    u%=1
    if u<duty: return A-(A+B)*u/duty,0.,0.
    v=(u-duty)/(1-duty);return -B+(A+B)*sm(v),lift*np.sin(np.pi*v)**.8,np.sin(np.pi*v)
def pole(f,rig,thick):
    """хват древка; thick — во сколько раз его увеличили, когда лепили модель"""
    from hero_defs import GR
    off={s:(V(*GR[s])-rig.pos[rig.i('Wrist'+s)])*thick/f.u for s in('.R','.L')}
    def hold(G,a,edge,grip=.24,poleR=(-1,-.2,-.4),poleL=(1,-.3,-.2),edgeL=None):
        """G — где на древке правая рука, a — куда смотрит его верх, edge — куда повёрнуто лезвие, grip — на сколько ниже левая рука (None — одной рукой)"""
        G=V(*G);a=unit(a);o=[]
        for sd,s,at,ed,po in(('.R',-1,G,edge,poleR),('.L',1,None if grip is None else G-a*grip,edgeL or edge,poleL)):
            if at is None: o.append(None);continue
            h=V(*ed);h=unit(h-a*(h@a));W=aim(V(s,0,0),V(0,0,1),h,a);o.append((at-W.apply(off[sd]),po,h,a))
        return dict(right=o[0],left=o[1])
    return hold
# ---------- обезьянья повадка ----------
def ape(f,name,keys,fin,k):
    """k — чем они разнятся: ширина опоры, высота запястья над землёй, насколько сгорблен"""
    make=f.make;wx,wy,lean,hz=k['wide'],k['knuckle'],k['lean'],k['hz']
    def knuck(s,z,up=0.,x=None,curl=0.): return ((s*(x or wx),wy+up,z),(s*1,.3,-.7),(s*-.05,-1,.10-1.1*curl),(s*-.35,.15,1))       # кулак в землю; в переносе кисть подгибается назад
    def guard(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
        return make((.018*c,-k['low']-.012*b,-.10),pitch=16,lean=lean+2.5*b,side=2.5*c,head=(8+k.get('gaze',0)-3*b,6*c,3*c),L=(k['foot'],0,-.06),R_=(-k['foot'],0,-.22),toe=(30,36),out=(.9,.9),
            right=knuck(-1,hz-.04),left=knuck(1,hz+.05),shrug=(5+4*b,5+4*b))
    def settle(pose,down):
        """присаживает его ровно настолько, чтобы кулаки в миг опоры доходили до земли: down(доля круга) — какие лапы сейчас стоят"""
        for _ in range(4):
            short=0
            for u in np.linspace(0,1,12,endpoint=False):
                q,o=pose(u);P,_q=fk(f.r,q,o*f.K);short=max([short]+[P[f.r.i('Wrist'+sd)][1]/f.u-wy for sd in down(u)])
            if short<.01: break
            k['low']+=short*.8
    settle(guard,lambda u:('.R','.L'));fin('Guard'+name,f.loop(k['breath'],24,guard),True,gr=False);low0=k['low']
    def put(name_,T,n,shape): c=f.loop(T,n,shape);fin(name_,c,True,gr=False);return c
    def amble(T,n,A,B,duty,lift,sway,dip):
        """шаг на четырёх: рука идёт вместе с ногой другой стороны"""
        C=hz+.02;q=.47
        def pose(u):
            zr,yr,cr=step(u,A,B,duty,lift);zl,yl,cl=step(u+.5,A,B,duty,lift);fl=step(u+q,A,B,duty,lift*.75);fr=step(u+.5+q,A,B,duty,lift*.75);a=np.cos(2*np.pi*u);d=np.cos(4*np.pi*(u-.10))
            return make((.030*np.sin(2*np.pi*u),-k['low']+.02-dip*d,-.08),yaw=-sway*a,pitch=16+2*d,roll=-3*np.sin(2*np.pi*u),lean=lean-3+2*d,twist=sway*1.8*a,side=4*np.sin(2*np.pi*u),head=(6+k.get('gaze',0)-3*d,0,-4*np.sin(2*np.pi*u)),
                L=(k['foot']*.92,fl[1],fl[0]+k['heel']),R_=(-k['foot']*.92,fr[1],fr[0]+k['heel']),toe=(18,18),tip=(26*fl[2],26*fr[2]),out=(.8,.8),right=knuck(-1,C+zr,yr,curl=.5*cr),left=knuck(1,C+zl,yl,curl=.5*cl),shrug=(4+5*(yr>0)-4*(yl>0),4+5*(yl>0)-4*(yr>0)))
        k['low']=low0;settle(pose,lambda u:[sd for sd,z in(('.R',u),('.L',u+.5)) if z%1<duty]);c=put('Walk'+name if T>1.05 or not k['gallop'] and T>k['run'] else 'Run'+name,T,n,pose);c['stride']=(A+B)*f.u/(duty*T)/f.K
    def gallop(T,n,Ah,Bh,dh,Af,Bf,df):
        """скачка: обе руки в землю, прыжок, задние лапы догоняют"""
        def pose(u):
            zr,yr,cr=step(u,Ah,Bh,dh,.26);zl,yl,cl=step(u-.07,Ah,Bh,dh,.26);fl=step(u-.50,Af,Bf,df,.24);fr=step(u-.43,Af,Bf,df,.24);a=np.cos(2*np.pi*(u-.10));fly=max(0,np.sin(2*np.pi*(u-.80)))*.075+max(0,np.sin(2*np.pi*(u-.30)))*.02
            return make((0,-k['low']+.03+fly-.04*np.cos(4*np.pi*(u-.20)),-.02),pitch=20+16*a,lean=lean-4-10*a,twist=5*np.sin(2*np.pi*u),head=(2+6*a,0,0),
                L=(k['foot']*1.05,fl[1],fl[0]-.05),R_=(-k['foot']*1.05,fr[1],fr[0]-.05),toe=(16,16),tip=(34*fl[2]+(24 if fl[1]==0 and fl[0]<-.15 else 0),34*fr[2]+(24 if fr[1]==0 and fr[0]<-.15 else 0)),out=(.9,.9),
                right=knuck(-1,hz+zr,yr,x=wx*.86,curl=.8*cr),left=knuck(1,hz+zl,yl,x=wx*.86,curl=.8*cl),shrug=(6,6))
        k['low']=low0;settle(pose,lambda u:[sd for sd,z in(('.R',u),('.L',u-.07)) if z%1<dh]);c=put('Run'+name,T,n,pose);c['stride']=(Ah+Bh)*f.u/(dh*T)/f.K
    return guard(0),knuck,amble,gallop
# ---------- голем ----------
def golem(f,keys,fin):
    make=f.make;g,knuck,amble,_=ape(f,'Golem',keys,fin,dict(wide=.46,knuckle=.300,lean=46,hz=.56,low=.15,foot=.30,breath=2.3,run=.92,gallop=False,heel=.06,gaze=-24))
    # Стоит во весь рост, плечи развёрнуты, кулаки наготове у пояса: камера смотрит сверху, и так видно лицо и янтарь в груди. На четырёх он только ходит
    def watch(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
        return make((.022*c,-.085-.012*b,-.06),yaw=-5,pitch=-8,lean=3+2.4*b,twist=-3,side=2.2*c,head=(-15-2.5*b,5*c,2*c),L=(.33,0,.10),R_=(-.33,0,-.16),toe=(26,34),out=(.7,.7),
            right=((-.64,.72+.022*b,.22),(-1,.15,-.5),(.10,-.80,.55),(.55,.35,.75)),left=((.63,.76-.022*c,.32),(1,.15,-.5),(-.10,-.76,.60),(-.55,.35,.75)),shrug=(6+4*b,6+4*b))
    g=watch(0);fin('GuardGolem',f.loop(2.3,24,watch),True,gr=False)
    fin('HitGolem',f.flinch(g,keys,.7),gr=False);amble(.92,24,.20,.42,.60,.15,8,.018);amble(1.30,28,.13,.31,.64,.11,6,.012)
    F=lambda s,x,y,z,p=None:((x,y,z),p or(s*1,.55,-.35),(0,-1,.14),(s*-.75,.1,.65))
    # Правый кулак сверху: поднялся на ноги, левый остался в земле, рухнул всем весом
    w1=make((-.05,-.06,-.12),yaw=-22,pitch=4,lean=12,twist=-26,side=-8,head=(4,6,0),L=(.32,0,.10),R_=(-.32,0,-.26),toe=(20,40),out=(.7,.7),right=((-.46,1.70,-.10),(-1,.1,-.4),(.10,.85,-.5),(.7,.45,.5)),left=((.50,.62,.62),(1,.2,-.4),(-.1,-.9,.4),(-.6,.2,.8)),shrug=(0,22))
    w2=make((-.05,-.04,-.14),yaw=-26,pitch=2,lean=6,twist=-30,side=-10,head=(6,6,0),L=(.32,.06,.16),R_=(-.32,0,-.26),toe=(20,40),tip=(-8,0),out=(.7,.7),right=((-.42,1.76,-.16),(-1,.1,-.3),(.12,.72,-.7),(.7,.45,.5)),left=((.52,.70,.62),(1,.2,-.4),(-.1,-.8,.6),(-.6,.2,.8)),shrug=(0,26))
    h1=make((.02,-.24,.14),yaw=16,pitch=22,lean=52,twist=20,side=6,head=(-12,-4,0),L=(.34,0,.30),R_=(-.32,.04,-.44),toe=(16,34),tip=(0,26),out=(.9,.6),right=F(-1,-.10,.285,1.02),left=knuck(1,.50,x=.56),shrug=(4,-8))
    h2=make((.02,-.26,.15),yaw=17,pitch=23,lean=55,twist=21,side=6,head=(-6,-4,0),L=(.34,0,.30),R_=(-.32,.04,-.44),toe=(16,34),tip=(0,26),out=(.95,.6),right=F(-1,-.10,.260,1.02),left=knuck(1,.50,x=.57),shrug=(4,-8))
    fin('Crush',keys([(0,g),(.30,w1,'o'),(.44,w2),(.56,h1,'i'),(.80,h2,'o'),(1.24,g)]),hit=.56/1.24,gr=False)
    # Левый наотмашь: кулак от правого бока низко по дуге наружу
    s1=make((-.05,-.20,-.06),yaw=-24,pitch=14,lean=40,twist=-40,side=-6,head=(4,-6,0),L=(.32,0,-.02),R_=(-.32,0,-.18),toe=(20,40),out=(.8,.8),right=knuck(-1,.42,x=.50),left=((-.34,.56,.62),(.8,.7,.1),(-.75,-.45,.35),(.35,.1,1)),shrug=(-6,6))
    s2=make((.04,-.20,.10),yaw=8,pitch=18,lean=42,twist=10,side=2,head=(-4,0,0),L=(.34,.04,.16),R_=(-.32,0,-.24),toe=(20,34),out=(.9,.7),right=knuck(-1,.46,x=.52),left=((.10,.40,1.04),(1,.5,0),(-.15,-.50,.85),(.55,.55,.6)),shrug=(4,4))
    s3=make((.06,-.16,.08),yaw=26,pitch=10,lean=32,twist=40,side=6,head=(-2,0,0),L=(.36,0,.18),R_=(-.32,0,-.26),toe=(26,28),out=(.9,.7),right=knuck(-1,.52,x=.44),left=((.86,.74,.40),(.6,.5,-.8),(.90,-.05,.40),(-.4,.5,.8)),shrug=(12,2))
    fin('Backhand',keys([(0,g),(.30,s1,'o'),(.40,s1),(.50,s2,'i'),(.62,s3,'o'),(.78,s3),(1.18,g)]),hit=.50/1.18,gr=False)
    # Встал во весь рост, поднял обе руки и рухнул на кулаки
    both=lambda y,z,d,t:dict(right=((-.24,y,z),(-1,.1,-.2),d,(.9,*t)),left=((.24,y,z),(1,.1,-.2),d,(-.9,*t)))
    c1=make((0,-.24,-.12),pitch=22,lean=56,head=(6,0,0),L=(.32,0,.02),R_=(-.32,0,-.06),toe=(26,26),out=(.95,.95),right=knuck(-1,.40,x=.52),left=knuck(1,.40,x=.52),shrug=(8,8))
    r1=make((0,.0,-.02),pitch=-6,lean=-14,head=(14,0,0),L=(.32,0,.06),R_=(-.32,0,-.06),toe=(26,26),out=(.6,.6),shrug=(24,24),**both(1.74,.02,(0,.8,-.6),(.55,.8)))
    r2=make((0,.02,-.05),pitch=-8,lean=-20,head=(18,0,0),L=(.32,.0,.08),R_=(-.32,0,-.06),toe=(26,26),tip=(6,6),out=(.6,.6),shrug=(28,28),**both(1.76,-.06,(0,.6,-.8),(.7,.7)))
    d1=make((0,-.24,.20),pitch=30,lean=60,head=(-16,0,0),L=(.36,0,-.02),R_=(-.36,0,-.08),toe=(30,30),tip=(18,18),out=(1.,1.),shrug=(-6,-6),right=F(-1,-.30,.285,.98),left=F(1,.30,.285,.98))
    d2=make((0,-.27,.20),pitch=31,lean=64,head=(-8,0,0),L=(.36,0,-.02),R_=(-.36,0,-.08),toe=(30,30),tip=(18,18),out=(1.,1.),shrug=(-8,-8),right=F(-1,-.32,.255,.98),left=F(1,.32,.255,.98))
    fin('Topple',keys([(0,g),(.26,c1),(.62,r1,'o'),(.88,r2),(1.04,d1,'i'),(1.36,d2,'o'),(1.80,g)]),hit=1.04/1.80,gr=False)
# ---------- йети ----------
def yeti(f,keys,fin):
    make=f.make;g,knuck,amble,gallop=ape(f,'Yeti',keys,fin,dict(wide=.36,knuckle=.175,lean=58,hz=.52,low=.24,foot=.26,breath=1.7,run=.80,gallop=True,heel=0))
    gallop(.76,24,.22,.36,.36,.30,.28,.36);amble(1.10,26,.20,.26,.62,.10,7,.014)
    claw=lambda s,x,y,z,d,p=None:((x,y,z),p or(s*1,.35,-.4),d,(s*-.35,.65,.6))          # раскрытая лапа, когти вперёд
    # Стоит на задних, сгорбившись, лапы наготове: на четырёх он только бегает
    def watch(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
        return make((.03*c,-.105-.012*b,-.03),yaw=-8,pitch=8,lean=30+3*b,twist=-4,side=3*c,head=(4-3*b,6*c,3*c),L=(.27,0,.14),R_=(-.27,0,-.16),toe=(20,34),out=(.7,.7),
            right=claw(-1,-.54,.76+.03*b,.38,(-.05,-.62,.75)),left=claw(1,.54,.80-.03*c,.48,(.05,-.55,.80)),shrug=(5+4*b,5+4*b))
    g=watch(0);fin('GuardYeti',f.loop(1.7,24,watch),True,gr=False);fin('HitYeti',f.flinch(g,keys),gr=False)
    # Правая лапа сверху наискось, следом разворот
    w1=make((-.04,-.08,-.10),yaw=-24,pitch=4,lean=10,twist=-30,side=-6,head=(2,6,0),L=(.28,0,.12),R_=(-.28,0,-.26),toe=(16,40),out=(.6,.6),right=claw(-1,-.52,1.62,-.06,(-.1,.9,-.2)),left=claw(1,.40,1.02,.62,(.0,.3,1)),shrug=(0,20))
    h1=make((.02,-.20,.18),yaw=16,pitch=16,lean=42,twist=28,side=4,head=(-8,-4,0),L=(.28,0,.36),R_=(-.28,.03,-.40),toe=(12,34),tip=(0,26),out=(.7,.5),right=claw(-1,-.02,.52,.98,(.35,-.75,.55)),left=claw(1,.56,.80,.06,(.3,-.6,.4)),shrug=(4,-6))
    h2=make((.03,-.21,.18),yaw=24,pitch=16,lean=42,twist=38,side=4,head=(-6,-6,0),L=(.28,0,.36),R_=(-.28,.03,-.40),toe=(12,34),tip=(0,26),out=(.7,.5),right=claw(-1,.30,.36,.74,(.75,-.6,.1)),left=claw(1,.58,.84,-.04,(.3,-.6,.3)),shrug=(4,-6))
    fin('Rake',keys([(0,g),(.24,w1,'o'),(.34,w1),(.44,h1,'i'),(.54,h2,'o'),(.68,h2),(1.02,g)]),hit=.44/1.02,gr=False)
    # Обе лапы вразлёт и хлопок: сгребает того, кто перед ним
    a1=make((0,-.10,-.08),pitch=2,lean=8,head=(-6,0,0),L=(.30,0,.10),R_=(-.30,0,-.14),toe=(24,24),out=(.7,.7),right=claw(-1,-.80,1.22,.10,(-.8,.3,.5)),left=claw(1,.80,1.22,.10,(.8,.3,.5)),shrug=(12,12))
    a2=make((0,-.10,-.10),pitch=0,lean=2,head=(-8,0,0),L=(.30,.05,.16),R_=(-.30,0,-.14),toe=(24,24),tip=(-8,0),out=(.7,.7),right=claw(-1,-.82,1.26,.02,(-.8,.4,.4)),left=claw(1,.82,1.26,.02,(.8,.4,.4)),shrug=(14,14))
    b1=make((0,-.20,.18),pitch=18,lean=42,head=(-10,0,0),L=(.30,0,.32),R_=(-.30,.02,-.34),toe=(16,30),tip=(0,20),out=(.7,.6),right=claw(-1,-.10,.58,1.00,(.45,-.25,.85),(-1,.2,.1)),left=claw(1,.10,.58,1.00,(-.45,-.25,.85),(1,.2,.1)),shrug=(-4,-4))
    b2=make((0,-.18,.10),pitch=16,lean=40,head=(-2,0,0),L=(.30,0,.32),R_=(-.30,.02,-.34),toe=(16,30),tip=(0,20),out=(.7,.6),right=claw(-1,-.10,.62,.74,(.7,.0,.6),(-1,.1,-.2)),left=claw(1,.10,.62,.74,(-.7,.0,.6),(1,.1,-.2)),shrug=(4,4))
    fin('Clasp',keys([(0,g),(.26,a1,'o'),(.38,a2),(.50,b1,'i'),(.66,b2,'o'),(1.06,g)]),hit=.50/1.06,gr=False)
# ---------- Хозяин Стужи ----------
def frost(f,keys,fin,rig):
    make=f.make;axe=pole(f,rig,1.5)
    def guard(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
        return make((.015*c,-.075-.010*b,0),yaw=-24,lean=15+2*b,twist=-4,side=1.2*c,head=(2-1.5*b,8,0),L=(.20,0,.26),R_=(-.24,0,-.22),toe=(6,44),out=(.4,.5),shrug=(2+3*b,2+3*b),
            **axe((-.16,.86+.012*b,.36),(-.42,-.30+.02*b,.86),(.80,-.35,.35),poleL=(1,.1,-.3),edgeL=(-.55,-.7,.0)))
    g=guard(0);fin('GuardFrost',f.loop(2.2,24,guard),True,gr=False);fin('HitFrost',f.flinch(g,keys,.8),gr=False)
    def gait(name,T,n,A,B,duty,lift,low,lean,sway,hop,reach):
        def foot(u):
            u%=1
            if u<duty: v=u/duty;return A-(A+B)*v,0,-(12*(1-v/.18) if v<.18 else 0)+(32*((v-.62)/.38)**1.5 if v>.62 else 0)
            v=(u-duty)/(1-duty);return -B+(A+B)*sm(v),lift*np.sin(np.pi*v)**.9,32*(1-v)**1.2+14*np.sin(np.pi*v)-12*v**3
        def pose(u):
            zl,yl,tl=foot(u);zr,yr,tr=foot(u+.5);a=np.cos(2*np.pi*(u-.05));d=np.cos(4*np.pi*(u-duty*.36));heel=lambda t:.05*np.sin(np.deg2rad(max(0,t)))*2;q=axe((-.48+.02*a,.80+.02*d,-.16+.10*a),(-.20,-.50+.04*a,-.84),(-.1,-.8,.5),None,poleR=(-1,.1,-.8))
            return make((.02*np.sin(2*np.pi*u),low-hop*d,.02),yaw=-sway*a,pitch=5,lean=lean+2*d,twist=sway*1.7*a-6,side=-2*np.sin(2*np.pi*u),head=(-2-2*d,4,0),L=(.12,yl+heel(tl),zl),R_=(-.12,yr+heel(tr),zr),toe=(8,8),tip=(tl,tr),out=(.15,.15),
                right=q['right'],left=((.36,.92+.05*max(0,-a),.10-reach*a),(1,.1,-.6),(-.25,-.6,.75),(-.6,.5,.6)),shrug=(3+2*d,-4))
        c=f.loop(T,n,pose);fin(name,c,True,gr=False);c['stride']=(A+B)*f.u/(duty*T)/f.K
    gait('RunFrost',.86,24,.40,.50,.42,.22,-.09,20,8,.022,.26);gait('WalkFrost',1.22,28,.28,.32,.60,.11,-.05,12,6,.014,.16)
    # Сверху двумя руками: лезвие входит в землю перед ним
    w1=make((-.02,-.04,-.08),yaw=-18,pitch=-4,lean=-6,twist=-16,side=-2,head=(6,4,0),L=(.18,0,.24),R_=(-.20,0,-.24),toe=(6,40),out=(.3,.4),shrug=(18,18),**axe((-.12,1.80,.06),(-.12,.45,-.88),(0,.88,.45),poleR=(-1,.2,-.1),poleL=(1,.2,.3)))
    w2=make((-.02,-.02,-.12),yaw=-20,pitch=-6,lean=-12,twist=-18,side=-3,head=(10,4,0),L=(.18,.05,.28),R_=(-.20,0,-.24),toe=(6,40),tip=(-10,0),out=(.3,.4),shrug=(22,22),**axe((-.12,1.82,-.04),(-.10,.18,-.98),(0,.98,.18),poleR=(-1,.2,-.1),poleL=(1,.2,.3)))
    h1=make((.02,-.27,.22),yaw=8,pitch=16,lean=44,twist=10,side=0,head=(-12,0,0),L=(.20,0,.50),R_=(-.20,.05,-.44),toe=(6,30),tip=(0,34),out=(.4,.3),shrug=(-6,-6),**axe((-.03,.60,.62),(0,-.42,.91),(0,-.91,-.42),poleR=(-1,.1,.1),poleL=(1,.1,.1)))
    h2=make((.02,-.29,.22),yaw=8,pitch=16,lean=47,twist=10,side=0,head=(-6,0,0),L=(.20,0,.50),R_=(-.20,.05,-.44),toe=(6,30),tip=(0,34),out=(.4,.3),shrug=(-8,-8),**axe((-.03,.57,.61),(0,-.45,.89),(0,-.89,-.45),poleR=(-1,.1,.1),poleL=(1,.1,.1)))
    fin('Cleave',keys([(0,g),(.30,w1,'o'),(.44,w2),(.55,h1,'i'),(.78,h2,'o'),(1.22,g)]),hit=.55/1.22,gr=False)
    # Косит понизу справа налево
    s1=make((-.04,-.14,-.06),yaw=-30,pitch=6,lean=20,twist=-42,side=-4,head=(0,2,0),L=(.20,0,.22),R_=(-.24,0,-.26),toe=(-4,50),out=(.4,.6),**axe((-.46,.86,-.02),(-.66,-.16,-.70),(.70,-.1,-.68),poleR=(-1,.3,-.5),poleL=(.4,-.6,.6)))
    s2=make((.02,-.24,.12),yaw=4,pitch=14,lean=34,twist=2,side=0,head=(-6,0,0),L=(.22,0,.34),R_=(-.24,.02,-.34),toe=(10,36),tip=(0,18),out=(.6,.5),**axe((-.10,.62,.56),(-.10,-.26,.96),(.98,0,.10),poleR=(-1,.2,0),poleL=(1,.1,0)))
    s3=make((.06,-.18,.08),yaw=34,pitch=8,lean=26,twist=42,side=4,head=(-2,-4,0),L=(.24,0,.32),R_=(-.24,.04,-.34),toe=(24,20),tip=(0,26),out=(.6,.4),**axe((.34,.82,.38),(.86,.10,.34),(.35,.0,-.93),poleR=(-.4,-.7,.6),poleL=(1,.3,-.6),edgeL=(.1,-.6,.8)))
    fin('Reap',keys([(0,g),(.28,s1,'o'),(.40,s1),(.52,s2,'i'),(.62,s3,'o'),(.80,s3),(1.22,g)]),hit=.52/1.22,gr=False)
    # Удар по площади: поднял секиру над головой, подпрыгнул, вогнал её в землю и держится за древко
    c1=make((0,-.20,-.04),pitch=8,lean=26,head=(4,0,0),L=(.20,0,.18),R_=(-.20,0,-.14),toe=(14,24),out=(.5,.5),**axe((-.22,.92,.30),(-.5,.0,.86),(.8,-.3,.45)))
    r1=make((0,.02,-.04),pitch=-4,lean=-12,head=(12,0,0),L=(.18,0,.12),R_=(-.18,0,-.10),toe=(14,24),out=(.4,.4),shrug=(22,22),**axe((-.03,1.84,.10),(0,.90,-.42),(0,.42,.90),poleR=(-1,.1,.2),poleL=(1,.1,.2)))
    r2=make((0,.22,.04),pitch=-6,lean=-16,head=(16,0,0),L=(.18,.26,.06),R_=(-.18,.34,-.16),toe=(14,24),tip=(24,34),out=(.5,.5),shrug=(24,24),**axe((-.03,2.06,.06),(0,.70,-.70),(0,.70,.70),poleR=(-1,.1,.2),poleL=(1,.1,.2)))
    d1=make((0,-.44,.16),pitch=12,lean=40,head=(-10,0,0),L=(.24,0,.34),R_=(-.20,.02,-.34),toe=(12,16),tip=(0,46),out=(.7,.3),shrug=(-4,-4),**axe((-.02,.62,.56),(0,-.70,.71),(0,-.71,-.70),poleR=(-1,.2,0),poleL=(1,.2,0)))
    d2=make((0,-.46,.16),pitch=12,lean=44,head=(-2,0,0),L=(.24,0,.34),R_=(-.20,.02,-.34),toe=(12,16),tip=(0,46),out=(.7,.3),shrug=(-6,-6),**axe((-.02,.60,.56),(0,-.71,.70),(0,-.70,-.71),poleR=(-1,.2,0),poleL=(1,.2,0)))
    fin('Bury',keys([(0,g),(.26,c1),(.54,r1,'o'),(.80,r1),(.92,r2,'o'),(1.08,d1,'i'),(1.42,d2,'o'),(1.84,g)]),hit=1.08/1.84,gr=False)
    # Ледяное кольцо: секира стоймя, древком в землю
    v0=make((0,-.02,-.02),lean=-4,head=(-2,0,0),L=(.20,0,.08),R_=(-.20,0,-.08),toe=(20,24),out=(.4,.4),shrug=(12,12),**axe((-.06,1.36,.34),(0,1,.02),(.75,0,.65),grip=.20,poleR=(-1,-.2,0),poleL=(1,-.4,0),edgeL=(-.75,0,.65)))
    v1=make((0,.02,-.02),lean=-10,head=(8,0,0),L=(.20,0,.08),R_=(-.20,0,-.08),toe=(20,24),tip=(14,14),out=(.4,.4),shrug=(20,20),**axe((-.06,1.52,.32),(0,1,.02),(.75,0,.65),grip=.20,poleR=(-1,-.2,0),poleL=(1,-.4,0),edgeL=(-.75,0,.65)))
    v2=make((0,-.34,.02),pitch=10,lean=30,head=(-14,0,0),L=(.28,0,.18),R_=(-.28,0,-.12),toe=(28,32),out=(.9,.9),shrug=(-4,-4),**axe((-.06,.50,.46),(0,1,.02),(.75,0,.65),grip=-.24,poleR=(-1,.1,0),poleL=(1,.1,0),edgeL=(-.75,0,.65)))
    fin('Stave',keys([(0,g),(.42,v0,'o'),(.84,v1),(1.02,v2,'i'),(1.36,v2),(1.80,g)]),hit=1.02/1.80,gr=False)
# ---------- Морок ----------
FLOAT=.24      # на сколько он висит над землёй: столько же стоит в Models.cs, строка necro. В позах ноль — его высота, а земля на FLOAT ниже
def necro(f,keys,fin,rig):
    make=f.make;hold=pole(f,rig,1.42)
    def staff(G,a,edge=(-.5,0,.86),pole_=(-1,-.3,-.4)): return hold(G,a,edge,None,poleR=pole_)['right']
    def claw(x,y,z,d,p=(1,-.2,-.4),t=(-.9,.2,.3)): return ((x,y,z),p,d,t)
    def pose(hip=(0,0,0),sweep=0.,**k):
        """ноги висят носками вниз; sweep — насколько их сносит назад"""
        x,y,z=hip;return make(hip,L=(x+.10,y+.10+.10*sweep,z+.02-.42*sweep),R_=(x-.11,y+.17+.10*sweep,z-.12-.44*sweep),toe=(6,8),tip=(38+18*sweep,50+16*sweep),out=(.15,.2),**k)
    def guard(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
        return pose((.03*c,.035*b,0),yaw=-16+2*c,pitch=2,lean=15+2.5*b,twist=-5,side=2*c,head=(4-3*b,8,2*c),shrug=(5+4*b,5+4*b),
            right=staff((-.50,1.02+.02*b,.24),(-.12+.03*c,.96,.24)),left=claw(.46+.03*c,1.14+.06*c,.44,(.05,.50+.2*b,.83)))
    g=guard(0);fin('GuardNecro',f.loop(2.8,28,guard),True,gr=False);fin('HitNecro',f.flinch(g,keys,.9),gr=False)
    def stand(u):
        b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u);q=hold((-.05,1.20+.02*b,.36),(.02*c,1,.03),(-.75,0,.65),.17,poleR=(-1,-.4,-.1),poleL=(1,-.4,-.1),edgeL=(.75,0,.65))
        return pose((.02*c,.04*b,0),lean=10+2*b,side=1.5*c,head=(10-2*b,0,0),shrug=(4+3*b,4+3*b),**q)
    s0=stand(0);fin('StandNecro',f.loop(3.4,28,stand),True,gr=False)
    # Заскучал: проводит ладонью вокруг, будто считает своих мёртвых
    k=[(0,s0)]+[(t,pose((0,.03,0),yaw=y,lean=8,twist=y*1.2,head=(4,y*1.1,h),shrug=(10,2),right=staff((-.40,1.10,.34),(-.08,.99,.05)),left=claw(x,yy,z,d))) for t,y,h,x,yy,z,d in((.6,-14,4,.10,1.30,.62,(-.3,.3,.9)),(1.2,2,0,.36,1.36,.66,(.1,.2,1)),(1.8,24,-5,.74,1.34,.40,(.7,.2,.6)),(2.2,22,-6,.70,1.42,.36,(.5,.8,.3)))]+[(2.9,s0)]
    fin('LookNecro',keys(k),gr=False)
    def gait(name,T,sweep,pitch,lean,speed):
        def go(u):
            b=np.sin(2*np.pi*u);c=np.cos(2*np.pi*u)
            return pose((.03*c,.03*b,.04),sweep+.06*b,yaw=-10+3*c,pitch=pitch+2*b,lean=lean+2*c,twist=-6,side=3*c,head=(-6-2*b,6,2*c),shrug=(4,8),
                right=staff((-.56,1.00+.02*b,-.06),(-.34,.72+.04*c,-.60+.05*b),(-.8,-.1,.4),(-1,-.1,-.6)),left=claw(.24+.03*c,1.14+.05*b,.72,(-.05,.10+.2*c,1)))
        c=f.loop(T,28,go);fin(name,c,True,gr=False);c['stride']=speed
    gait('RunNecro',1.6,1.,20,16,2.);gait('WalkNecro',2.2,.5,9,14,1.)          # шагов нет, скорость нужна только чтобы плащ качался в лад
    # Посох сверху вперёд: душа срывается с навершия
    w1=pose((-.03,.05,-.10),yaw=-26,pitch=-3,lean=-4,twist=-26,side=-4,head=(6,6,0),shrug=(6,20),right=staff((-.50,1.52,-.06),(-.18,.78,-.60),(-.7,.2,-.3),(-1,.1,-.3)),left=claw(.20,1.26,.64,(-.1,.1,1)))
    w2=pose((-.03,.07,-.13),yaw=-30,pitch=-5,lean=-9,twist=-30,side=-6,head=(9,8,0),shrug=(6,24),right=staff((-.48,1.58,-.14),(-.16,.62,-.77),(-.7,.2,-.3),(-1,.1,-.3)),left=claw(.18,1.30,.62,(-.1,.2,1)))
    h1=pose((.03,-.08,.16),yaw=12,pitch=12,lean=30,twist=20,side=4,head=(-10,-4,0),shrug=(2,-6),right=staff((-.16,.90,.66),(.02,-.46,.88),(-.2,.86,.46),(-1,-.2,0)),left=claw(.58,1.04,-.12,(.5,-.5,-.6)))
    h2=pose((.03,-.10,.16),yaw=15,pitch=13,lean=33,twist=23,side=4,head=(-6,-5,0),shrug=(2,-8),right=staff((-.13,.84,.66),(.05,-.56,.82),(-.2,.80,.56),(-1,-.2,0)),left=claw(.60,1.02,-.14,(.5,-.6,-.5)))
    fin('Bestow',keys([(0,g),(.28,w1,'o'),(.39,w2),(.50,h1,'i'),(.72,h2,'o'),(1.18,g)]),hit=.50/1.18,gr=False)
    # Левой рукой: пальцы к себе, потом швырок понизу
    w1=pose((.02,.02,-.10),yaw=20,pitch=0,lean=6,twist=28,side=4,head=(2,-8,0),shrug=(14,2),right=staff((-.52,1.10,.34),(-.22,.96,.14)),left=claw(.54,1.02,-.26,(.1,.4,-.9),(1,.1,-.6)))
    w2=pose((.02,.03,-.12),yaw=24,pitch=-2,lean=3,twist=32,side=5,head=(4,-10,0),shrug=(16,2),right=staff((-.50,1.12,.38),(-.20,.97,.14)),left=claw(.56,1.08,-.32,(.1,.6,-.8),(1,.1,-.6)))
    h1=pose((-.02,-.08,.16),yaw=-16,pitch=13,lean=30,twist=-24,side=-4,head=(-10,6,0),shrug=(-4,4),right=staff((-.62,1.00,-.10),(-.42,.86,-.28)),left=claw(.04,.78,.94,(-.05,-.25,1),(1,-.1,0),(-.8,.6,0)))
    h2=pose((-.02,-.06,.14),yaw=-18,pitch=11,lean=26,twist=-27,side=-4,head=(-6,7,0),shrug=(0,4),right=staff((-.62,1.00,-.12),(-.44,.86,-.28)),left=claw(.02,.98,.82,(-.05,.85,.5),(1,-.1,0),(-.9,.1,.3)))
    fin('Beckon',keys([(0,g),(.28,w1,'o'),(.39,w2),(.50,h1,'i'),(.74,h2,'o'),(1.18,g)]),hit=.50/1.18,gr=False)
    # Удар по площади: взмыл, обеими руками вогнал горящее навершие в печать, встал на колено
    both=dict(poleR=(-1,.1,.2),poleL=(1,.1,.2))
    c1=pose((0,-.12,-.04),pitch=8,lean=30,head=(4,0,0),shrug=(4,4),**hold((-.26,.92,.36),(-.55,-.10,.82),(.8,-.3,.45)))
    r1=pose((0,.30,-.02),pitch=-4,lean=-10,head=(12,0,0),shrug=(22,22),**hold((-.04,2.08,.12),(0,.90,-.42),(0,.42,.90),**both))
    r2=pose((0,.42,.0),.2,pitch=-7,lean=-18,head=(18,0,0),shrug=(24,24),**hold((-.04,2.20,.04),(0,.58,-.81),(0,.81,.58),**both))
    kneel=dict(L=(.24,-FLOAT,.32),R_=(-.20,-FLOAT+.03,-.36),toe=(12,14),tip=(0,46),out=(.7,.3));both=dict(poleR=(-1,.2,0),poleL=(1,.2,0))
    d1=make((0,-FLOAT-.42,.16),pitch=12,lean=42,head=(-12,0,0),shrug=(-4,-4),**kneel,**hold((-.02,.40,.58),(0,-.66,.75),(0,-.75,-.66),**both))
    d2=make((0,-FLOAT-.45,.16),pitch=12,lean=46,head=(-4,0,0),shrug=(-6,-6),**kneel,**hold((-.02,.37,.58),(0,-.68,.73),(0,-.73,-.68),**both))
    fin('Toll',keys([(0,g),(.24,c1),(.60,r1,'o'),(.78,r1),(.92,r2,'o'),(1.08,d1,'i'),(1.46,d2,'o'),(1.94,g)]),hit=1.08/1.94,gr=False)
    # Руки мертвецов: запускает кисть в землю и тянет их наверх
    e1=pose((.02,-.14,.10),yaw=-10,pitch=16,lean=44,twist=-18,side=-2,head=(-8,4,0),shrug=(-6,6),right=staff((-.62,.96,-.16),(-.52,.60,-.60),(-.7,-.1,.6),(-1,0,-.6)),left=claw(.20,.22,.66,(0,-1,.15),(1,.1,.2),(-1,0,.1)))
    e2=pose((.02,-.24,.12),yaw=-12,pitch=18,lean=50,twist=-21,side=-3,head=(-4,4,0),shrug=(-10,6),right=staff((-.64,.94,-.18),(-.56,.56,-.60),(-.7,-.1,.6),(-1,0,-.6)),left=claw(.18,-.02,.64,(0,-1,.10),(1,.1,.2),(-1,0,.1)))
    x1=pose((0,.06,.02),yaw=2,pitch=2,lean=4,twist=8,head=(-4,-2,0),shrug=(12,4),right=staff((-.62,1.10,-.04),(-.40,.88,-.24)),left=claw(.32,1.30,.62,(.05,.95,.3)))
    x2=pose((0,.18,-.06),yaw=8,pitch=-5,lean=-14,twist=14,head=(8,-4,0),shrug=(22,4),right=staff((-.64,1.18,.02),(-.40,.90,-.14)),left=claw(.40,1.90,.24,(.10,.99,-.1)))
    fin('Exhume',keys([(0,g),(.34,e1,'o'),(.70,e2),(1.0,x1,'i'),(1.16,x2,'o'),(1.50,x2),(1.94,g)]),hit=1.0/1.94,gr=False)
    # Поднимает мёртвых: обе руки снизу вверх и в стороны, сам приподнимается вместе с ними
    m1=pose((0,-.14,.04),pitch=10,lean=32,head=(4,0,0),shrug=(-6,-6),right=staff((-.52,.62,.40),(-.50,.10,.86),(-.4,-.6,.0),(-1,0,-.3)),left=claw(.52,.52,.40,(.25,-.85,.35),(1,0,-.3)))
    m2=pose((0,.02,0),pitch=2,lean=6,head=(-4,0,0),shrug=(6,6),right=staff((-.74,1.10,.30),(-.55,.75,.36),(-.6,-.2,.6),(-1,-.1,-.3)),left=claw(.76,1.04,.34,(.7,.3,.6),(1,-.1,-.3)))
    m3=pose((0,.20,-.05),pitch=-6,lean=-18,head=(16,0,0),shrug=(20,20),right=staff((-.70,1.76,.08),(-.32,.94,.04),(-.8,-.2,.4),(-1,-.1,-.2)),left=claw(.74,1.74,.10,(.45,.89,.05),(1,-.1,-.2)))
    m4=pose((0,.24,-.06),pitch=-7,lean=-21,head=(19,0,0),shrug=(24,24),right=staff((-.68,1.82,.06),(-.28,.96,.02),(-.8,-.2,.4),(-1,-.1,-.2)),left=claw(.72,1.80,.08,(.40,.92,.0),(1,-.1,-.2)))
    fin('Muster',keys([(0,g),(.38,m1,'o'),(.74,m2,'i'),(1.05,m3,'o'),(1.55,m4),(2.10,g)]),hit=1.05/2.10,gr=False)
    # Ярость: сжался и распахнулся, голос рвётся из голой груди
    a1=pose((0,-.10,.04),pitch=10,lean=40,head=(14,0,0),shrug=(8,8),right=staff((-.26,1.06,.36),(-.55,.80,.20),(.5,.3,.8),(-1,-.4,-.1)),left=claw(.14,1.14,.40,(-.7,.5,.1),(1,-.4,-.1),(0,.5,.8)))
    b1=pose((0,.10,.02),pitch=-6,lean=-24,head=(24,0,0),shrug=(10,10),right=staff((-.84,1.16,-.20),(-.66,.72,-.12),(-.7,-.6,.2),(-1,0,-.4)),left=claw(.90,1.20,-.20,(.75,-.35,-.4),(1,0,-.4),(-.3,.3,.9)))
    b2=pose((0,.13,.02),pitch=-7,lean=-28,head=(28,0,4),shrug=(14,14),right=staff((-.86,1.22,-.24),(-.70,.70,-.10),(-.7,-.6,.2),(-1,0,-.4)),left=claw(.92,1.26,-.24,(.75,-.30,-.45),(1,0,-.4),(-.3,.3,.9)))
    b3=pose((0,.12,.02),pitch=-7,lean=-26,head=(27,0,-4),shrug=(12,12),right=staff((-.84,1.18,-.22),(-.68,.71,-.12),(-.7,-.6,.2),(-1,0,-.4)),left=claw(.90,1.22,-.22,(.75,-.35,-.42),(1,0,-.4),(-.3,.3,.9)))
    fin('Wail',keys([(0,g),(.34,a1,'o'),(.60,b1,'i'),(.82,b2),(1.00,b3),(1.18,b2),(1.36,b3),(1.80,g)]),hit=.60/1.80,gr=False)
if __name__=='__main__':
    """только эти клипы, поверх ничего: brutes.py ФАЙЛ [Golem Yeti Frost Necro] — быстро, пока подбираешь позы"""
    import sys,anims
    from build_rigs import human
    g,rig=human();C={}
    def fin(name,c,loop=False,hit=0,gr=True):
        if loop: anims.joinloop(c)
        c['loop']=loop;c['hit']=hit;c['stride']=0;C[name]=c
    brutes(rig,anims.keys,fin,sys.argv[2:]);print({n:(round(float(c['T']),2),round(float(c['stride']),2)) for n,c in C.items()});anims.write_anims(sys.argv[1],rig,C)
