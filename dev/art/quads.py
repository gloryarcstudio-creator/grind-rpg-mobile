from beasts import *
from ruff import Hide,tiers,brush,pants,sleek,fleece,LEGS
from fur import grow,pelt,crest,curls,clouds,hue,unit,bones,WARM,COOL,EVEN
from anims import Pose,keys
from maw import hinge,orb,gaze,fangs,scar,gape
from coats import wear,dabs,where,stripes
from plush import sculpt,tuft as clump_
from plush import horn as horn_
import sys
from concurrent.futures import ProcessPoolExecutor
def quad(src,k,spine,neck,front,back,foot=.05,ears=None,tail=None,body=None):
    """новые пропорции на готовом скелете: повороты костей те же, меняются только положения суставов"""
    S={n:src.pos[i]*k for i,n in enumerate(src.names)};P={}
    for n,(y,z) in zip(['Back','Torso','Torso2','Torso3'],spine): P[n]=V(0,y,z)
    for n,(y,z) in zip(['Neck1','Neck2','Neck3','Head'],neck): P[n]=V(0,y,z)
    P['Body']=body if body is not None else V(0,.25*P['Back'][1],(front[2]+back[2])/2)
    for sd,s in(('.L',1),('.R',-1)):
        x,y,z=front;a=V(s*x,y,z);P['FrontShoulder'+sd]=V(s*x*.65,y,z);P['FrontUpperLeg'+sd]=a;u=S['FrontUpperLeg'+sd];r=(y-foot)/(u[1]-S['FF'+sd][1])
        for n in('FrontLowerLeg','FF'): P[n+sd]=a+(S[n+sd]-u)*r*V(0,1,1)
        x,y,z=back;a=V(s*x,y,z);P['BackShoulder'+sd]=V(s*x*.65,y,z);P['BackLeg'+sd]=a;u=S['BackLeg'+sd];r=(y-foot)/(u[1]-S['FFB'+sd][1])
        for n in('BackUpperLeg','BackLowerLeg','FFB'): P[n+sd]=a+(S[n+sd]-u)*r*V(0,1,1)
        if 'Ear1'+sd in src.names: e=ears if ears is not None else V(.1,.1,0)+P['Head'];P['Ear1'+sd]=V(s*e[0],e[1],e[2])
    for n,p in zip(TAILS,tail or [P['Back']+V(0,-.05*i,-.1*i-.05) for i in range(3)]):
        if n in src.names: P[n]=V(*p) if len(p)==3 else V(0,*p)
    return Rig(src.names,{n:(src.names[src.par[i]] if src.par[i]>=0 else None) for i,n in enumerate(src.names)},P,{n:src.rot[i] for i,n in enumerate(src.names)})
def legs(r,f,b,col,hoof,colL=None,kf=.05,h=1.):
    o=[];p=lambda n:r.pos[r.i(n)]
    for sd in('.L','.R'):
        a,m,e=p('FrontUpperLeg'+sd),p('FrontLowerLeg'+sd),p('FF'+sd);o+=[cone(a+V(0,.04,0),m,f[0],f[1],col,'FrontUpperLeg'+sd,k=kf),cone(m,e,f[1],f[2],colL or col,'FrontLowerLeg'+sd,k=kf*.6),ell(e+V(0,-f[3]*.3,f[3]*.35),(f[3]*.85,f[3]*.62,f[3]*1.15),hoof,'FF'+sd,k=.015,bias=.008)]
        a,u,m,e=p('BackLeg'+sd),p('BackUpperLeg'+sd),p('BackLowerLeg'+sd),p('FFB'+sd);o+=[cone(a,u,b[0],b[1],col,'BackLeg'+sd,k=kf),cone(u,m,b[1]*.9,b[2],col,'BackUpperLeg'+sd,k=kf*.7),cone(m,e,b[2],b[3],colL or col,'BackLowerLeg'+sd,k=kf*.6),ell(e+V(0,-b[4]*.3,b[4]*.35),(b[4]*.85,b[4]*.62,b[4]*1.15),hoof,'FFB'+sd,k=.015,bias=.008)]
    return o
def eyes(r,x,y,z,s,col=0x17151A,glow=False,white=True):
    o=[]
    for sg in(-1,1):
        o.append(sculpt(r,[ell((sg*x,y,z),(s*.7,s,s*.7),col,'Head',k=.001)],s*.45,60,em=None))
        if glow: o[-1].em[:]=1
        elif white: o.append(sculpt(r,[ell((sg*(x+s*.25),y+s*.38,z+s*.45),s*.28,0xffffff,'Head',k=.001)],s*.2,24));o[-1].em[:]=1
    return o
def clips(g,src,rig,sel,k):
    """sel: имя в игре -> (клип, петля, доля удара, усиление ног)"""
    rig=getattr(rig,'base',rig);C={};bp=src.pos[0];feet=('FF.L','FF.R','FFB.L','FFB.R')
    for n,s in sel.items():
        a,loop,hit=s[:3];o=s[3] if len(s)>3 else {};c=bake(g,a,rig,'Body',src={b:g.name.index(b) for b in rig.names});c['p']=(c['p']-[0,src.pos[0][1]+src.fl*0,0]);c['p'][:,2]-=bp[2]-.21*0 if False else 0
        if o.get('ex'): 
            for b in('FrontUpperLeg','BackLeg'):
                for sd in('.L','.R'): 
                    i=rig.i(b+sd);q=c['q'][:,i];q=q*np.where((q@q[0])[:,None]<0,-1,1);m=R.from_quat(q).mean();c['q'][:,i]=(m*R.from_rotvec((m.inv()*R.from_quat(q)).as_rotvec()*o['ex'])).as_quat()
        c['p']=c['p']*k
        if o.get('cut'): N=len(c['q']);a0=int(o['cut'][0]*(N-1));b0=int(o['cut'][1]*(N-1))+1;c['T']*=(b0-1-a0)/(N-1);c['q']=c['q'][a0:b0];c['p']=c['p'][a0:b0]
        low=ground(rig,c,feet)
        if o.get('air'): c['p'][:,1]-=low.min();c['p'][:,1]*=o['air']
        elif o.get('gr',1): c['p'][:,1]-=low if n not in('Death',) else low[0]
        if loop: e=c['p'][-1]-c['p'][0];c['p']=c['p']-np.linspace(0,1,len(c['p']))[:,None]*e
        c['p'][:,2]-=C['Idle']['z0'] if 'Idle' in C else 0
        if n=='Idle': z=c['p'][:,2].mean();c['z0']=z;c['p'][:,2]-=z
        c['loop']=loop;c['hit']=hit;c['stride']=stride(rig,c,feet) if n in('Walk','Run') else 0;C[n]=c
    return C
WOLF=dict(Idle=('Idle',True,0),Look=('Idle_2',True,0),Walk=('Walk',True,0),Run=('Gallop',True,0,dict(air=1.)),Attack=('Attack',False,.45),Hit=('Idle_HitReact_Left',False,0),Death=('Death',False,0),Eat=('Eating',True,0))
STAG=dict(Idle=('Idle',True,0),Look=('Idle_2',True,0),Walk=('Walk',True,0),Run=('Gallop',True,0,dict(air=1.)),Attack=('Attack_Headbutt',False,.5),Hit=('Idle_HitReact_Left',False,0),Death=('Death',False,0),Eat=('Eating',True,0))
import os;OUT=os.environ.get('OUT','out')
from fur import strand
import fur as FUR_,mane as MN_
def silky(rare=1): FUR_.CLOAK[:]=(.95,1.22);MN_.LOG.clear();MN_.ID[0]=0;FUR_.LOCKS[0]=rare;FUR_.SOW[0]=.0001          # шкура версии 405: гладкая, с длинными прядями по краям
def save(n,rig,m,C,height,st=.55,springs={}):
    import fur;fur.record(n,m,os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/coat'))
    a=write_model(f'{OUT}/{n}.bytes',rig,m,n,height,springs,st);b=write_anims(f'{OUT}/{n}.anim.bytes',getattr(rig,'base',rig),C);return n,a,b,{k:(round(float(c['T']),2),round(c['stride'],2)) for k,c in C.items() if c['stride']}
def srcw(k=.4): g,r,p=beast('wolf');return g,r,p
def scaled(src,k): return Rig(src.names,{n:(src.names[src.par[i]] if src.par[i]>=0 else None) for i,n in enumerate(src.names)},{n:src.pos[i]*k for i,n in enumerate(src.names)},{n:src.rot[i] for i,n in enumerate(src.names)})
WOLFMAW=dict(teeth=((.80,.050,.011),(.93,.018,.007),(.62,.022,.008),(.45,.020,.008)),low=((.74,.036,.010),(.55,.018,.007)),line=.004)
def wolf(n='wolf',main=0x6A6E7A,light=0xA29A91,eye=0xFFC24A,k=.43):
    """туловище гибкое, шерсть прядями; голова, уши и ноги отлиты в fauna.canine"""
    silky();FUR_.SOW[0]=.34
    from lupine import body
    import fauna
    g,s,p=srcw();z=k/.43;cold=n=='snowwolf';dark=0x2A3A66 if cold else 0x363A47;r,m,ez,G=body(s,k,main,light,dark,tris=1100,cast=True)
    C,head=fauna.canine(r,lambda n_:r.pos[r.i(n_)],z,main,light,dark,**(dict(muzzle=0xDCE8F8,nose=0x1C2234,claws=0x3A4668,inner=0x9CB4DA) if cold else dict(muzzle=0xD9CFC0)))
    f=pelt(r,m,.215*z,.25,.17,.46,COOL,piece=fauna.lock3,skip=('FF','Ear','Head'),short={'BackLeg':.72,'BackUpper':.60,'FrontUpper':.76,'Back':.84,'Torso':.90},long={'Neck':1.10,'Torso2':1.08,'Torso3':1.12,'Tail':.96},ok=lambda q,b,u:q[2]<.87*z,under=.62,n=12000,k=(.42,.98,1.28),stray=.10)
    if os.environ.get('LOG'): print('тело',len(m.f),'шерсть',len(f.f))
    m,f=wear(r,m,f,HIDE[n])
    return save(n,r,M.join([m,f]+C+gaze(r,head,V(.082,.966,.985)*z,.0335*z,eye,out=36,up=6,sink=-.15,glow=.6,lid=0x22305A if cold else 0x2A2C36,frown=22,open_=30)),clips(g,s,r,WOLF,k),1.2)
def snowwolf(): return wolf('snowwolf',0x4A66A2,0xD3DFF2,0x6FD8FF,.46)
def deer():
    silky()
    import fauna
    g,s,p=beast('stag');k=.44;r=deerhead(s,k);MAIN,DK,LT=0xB4703E,0x5A3322,0xF4E4C6;m=fauna.stagbody(r,1.,MAIN,LT,DK);K_,head,tips=fauna.cervid(r,lambda n:r.pos[r.i(n)],1.,MAIN,DK,LT)
    f=coat_(r,m,1.,WARM,k=(.80,.98,1.08));m,f=wear(r,m,f,HIDE['deer']+[fauna.dapple(FAWN,0xFBE9CC)])
    if os.environ.get('LOG'): print('тело',len(m.f),'шерсть',len(f.f))
    return save('deer',r,M.join([m,f]+K_+[gaze(r,head,V(.116,1.704,.820),.0375,0x5A3018,out=62,up=4,sink=-.05,lid=0x6A3E24,frown=-4,open_=42,pupil=(28,18))]),clips(g,s,r,STAG,k),2.2)
def coat_(r,m,z,tone,**o):
    """короткая шерсть оленя, на шее и груди длинная"""
    import fauna
    return pelt(r,m,.185*z,.25,.13,.50,tone,piece=fauna.lock3,skip=('FF','Head'),**{**dict(short={'BackLeg':.92,'BackUpper':.70,'FrontUpper':.74},long={'Neck':1.42,'Torso3':1.24,'Tail':1.1},ok=lambda q,b,u:True,under=.60,n=14000,k=(.46,.96,1.18),stray=.08,paint=lambda q,b,u,c:c*(1+.10*np.clip((1.05*z-q[1])/(.25*z),0,1))),**o})
def deerhead(s,k): z=k/.44;return hinge(scaled(s,k),True,Maw=('Head',V(0,1.505,.87)*z))
def deerface(r,m,f,k,old,iris,lid,glow=0.):
    """рот и глаза оленя. Глаза ставятся по готовой морде, а нарисованные на ней (цвет old) снимаются"""
    z=k/.44;e=np.array([np.abs(c-hexc(old)).sum()<(.15 if glow else .09) for c in m.fc]);b=M(m.v,m.f[~e],m.fc[~e],m.w,m.em[~e],m.cr[~e],None if m.nn is None else m.nn[~e],None if m.cc is None else m.cc[~e])
    return [gaze(r,m,V(.124,1.695,.806)*z,.038*z,iris,out=64,up=4,glow=glow,lid=lid,frown=-4,open_=42,pupil=(28,18)),gape(r,b,(1.505*z,.87*z),-.14,fur=f,low=((.93,.012,.008),),line=.004)]
def stagfur(r,m,k,belt,dots,tone,ok=None,**o):
    """короткая гладкая шерсть: тёмный ремень по спине, светлые пятна на боках, длинный подгривок"""
    v=m.v[m.f].mean(1);top={};q0=np.random.default_rng(8);D=[(q0.uniform(.98,1.30)*k/.44,q0.uniform(-.66,.36)*k/.44) for _ in range(300)];G=[]
    for d in D:
        if all((d[0]-e[0])**2+(d[1]-e[1])**2  >(.150*k/.44)**2 for e in G): G.append(d)
    G=np.array(G)[:0];belt=hexc(belt);dots=hexc(dots);bk=[m.v[(np.abs(m.v[:,2]-z)<.09)&(np.abs(m.v[:,0])<.22)&(m.w[:,r.i('Head')]<.4)] for z in np.linspace(-.7,.5,13)];hi=np.array([q[:,1].max() if len(q) else 0 for q in bk])
    def paint(q,b,u,c):
        if b=='Head' or 'Lower' in b: return c
        h=np.interp(q[2],np.linspace(-.7,.5,13),hi)-q[1]
        if h<.055*k/.44 and b[:4]!='Neck': return c*.35+belt*.65
        if b[:4] in('Back','Tors') and h>.06 and len(G) and ((G-[q[1],q[2]])**2).sum(1).min()<(.048*k/.44)**2: return dots
        return c
    grows=lambda q,b,u:(b!='Head' or q[1]<1.72*k/.44 and q[2]<.80*k/.44) and (ok is None or ok(q,b,u));sleek(r,m,tone,grows,paint);z=k/.44
    return fleece(r,m,.200*z,.056*z,tone,(.62,1.,1.26),grows,neck=(1.48,.80,7),arc=.80,step=.17,back=(),belly=((.70,.82,.15),(.52,.84,.15)),throat=.45,tail=(3,5,.75),leg=.80,lift=.13,legs=[('BackUpper',.80,.5),('BackUpper',.80,-.4),('BackUpper',.45,.2),('BackLeg',.45,.7),('FrontUpper',.45,.2)],**o)
def boar():
    silky();FUR_.SOW[0]=.45
    g,s,p=srcw();r=quad(s,.4,[(.78,-.5),(.80,-.2),(.86,.12),(.84,.42)],[(.80,.58),(.76,.68),(.72,.76),(.70,.86)],(.17,.60,.42),(.17,.62,-.42),foot=.05,ears=V(.13,.90,.80),tail=[(.80,-.68),(.76,-.78),(.70,-.86)]);r=hinge(r,True,Maw=('Head',V(0,.585,.94)));c=0x74422C;d=0x4A2C24
    import fauna
    ps=[ell((0,.70,-.36),(.27,.29,.36),c,'Back',k=.1),ell((0,.74,.02),(.29,.32,.38),c,'Torso',k=.12),ell((0,.80,.36),(.29,.34,.30),c,'Torso2',k=.12),ell((0,.55,.0),(.23,.17,.48),0x96603E,'Torso',k=.08),ell((0,.76,.62),(.21,.23,.22),c,'Neck2',k=.1),ell((0,.76,.80),(.13,.13,.10),c,'Head',k=.06)]
    for sd,sg in(('.L',1),('.R',-1)): A,M_=(r.pos[r.i(n+sd)] for n in('FrontUpperLeg','FrontLowerLeg'));B_,U=(r.pos[r.i(n+sd)] for n in('BackLeg','BackUpperLeg'));L_=r.pos[r.i('BackLowerLeg'+sd)];ps+=[cone(A+V(0,.06,0),M_+V(0,-.02,.01),.135,.095,c,'FrontUpperLeg'+sd,k=.06),ell(B_+V(-sg*.02,-.05,-.03),(.125,.21,.19),c,'BackLeg'+sd,k=.08),cone(U+V(0,0,-.03),U+(L_-U)*.55,.125,.085,c,'BackUpperLeg'+sd,k=.06)]
    ps+=[cone((0,.80,-.68),(0,.68,-.80),.026,.018,c,'Tail1',k=.02),cone((0,.68,-.80),(0,.58,-.81),.030,.012,d,'Tail4',k=.01)]
    b=sculpt(r,ps,.034,1000,noise=.006,nf=14);K_,head=fauna.swine(r,lambda n:r.pos[r.i(n)],main=c,dark=0x3A2622)
    f=pelt(r,b,.255,.21,.15,.43,WARM,piece=fauna.lock3,skip=('FF','Ear','Head','Tail'),short={'BackLeg':.80,'BackUpper':.62,'FrontUpper':.72,'Back':.92},long={'Neck':1.02},ok=lambda q,b_,u:q[2]<.86 and not(q[1]>.93 and abs(q[0])<.05),under=.62,n=12000,k=(.42,.92,1.16),stray=.09,paint=lambda q,b_,u,c_:c_*(1-.26*np.clip((q[1]-.80)/.25,0,1)))
    # гребень: два ряда тёмной щетины торчком от темени до крестца
    top=lambda z:b.v[(np.abs(b.v[:,2]-z)<.07)&(np.abs(b.v[:,0])<.07)][:,1].max();h=[]
    for i in range(29):
        u=i/28;z=.86-1.28*u;bn='Neck3' if z>.74 else 'Neck1' if z>.52 else 'Torso3' if z>.30 else 'Torso2' if z>.06 else 'Torso' if z>-.24 else 'Back';e=1.-.45*u if u>.2 else .75+1.25*u
        for q in(-1,1): P=V(q*.022*(1+i%2),top(z)-.030,z+q*.008);v_,f_,a_,n_,c_=fauna.lock3(P,V(q*.80,.30,.55),V(q*.10,.85,-.62),.245*e*(1. if i%2 else .84),.050*e,.10,hexc(0x3E2C32),WARM,(.6,1.05,1.32));h.append(M(v_,f_,a_,wrow(r,len(v_),bn),None,24,np.array(n_),np.array(c_)))
    b,f=wear(r,b,f,HIDE['boar'])
    if os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(f.f))
    te=[clump_(r,V(0,.60,-.81),V(0,-1,-.1),.13,.030,d,'Tail4')] if False else []
    m=M.join([b,f]+h+K_+te+[gaze(r,head,(.128,.806,.962),.033,0xD8702E,out=42,up=4,sink=-.10,glow=.3,lid=0x2E1E1C,frown=24,open_=30)]);return save('boar',r,m,clips(g,s,r,WOLF,.32),1.15)
def rabbit():
    silky()
    g,s,p=srcw();r=quad(s,.2,[(.34,-.2),(.36,-.08),(.36,.04),(.36,.14)],[(.40,.19),(.44,.22),(.48,.25),(.52,.28)],(.07,.26,.14),(.095,.28,-.12),foot=.03,ears=V(.05,.64,.24),tail=[(.34,-.32),(.35,-.36),(.35,-.4)]);r=hinge(r,True,Maw=('Head',V(0,.488,.345)));c=0xBE9870;l=0xF3E4CC
    import fauna
    ps=[ell((0,.32,-.12),(.17,.185,.2),c,'Back',k=.06),ell((0,.33,.06),(.135,.15,.17),c,'Torso2',k=.07),ell((0,.25,.06),(.10,.10,.17),l,'Torso2',k=.04),ell((0,.42,.18),(.09,.11,.09),c,'Neck2',k=.05),ell((0,.52,.25),(.06,.06,.07),c,'Head',k=.03),ell((0,.36,-.33),(.080,.075,.070),0xFFFFFF,'Tail1',k=.015),ell((0,.38,.215),(.06,.08,.05),l,'Neck2',k=.03)]
    for sd,sg in(('.L',1),('.R',-1)): A,M_=(r.pos[r.i(n+sd)] for n in('FrontUpperLeg','FrontLowerLeg'));B_,U,L_=(r.pos[r.i(n+sd)] for n in('BackLeg','BackUpperLeg','BackLowerLeg'));ps+=[cone(A+V(0,.03,0),M_+V(0,-.01,.0),.054,.040,c,'FrontUpperLeg'+sd,k=.03),ell(B_+V(-sg*.005,-.01,-.01),(.075,.105,.105),c,'BackLeg'+sd,k=.03),cone(U,U+(L_-U)*.6,.062,.046,c,'BackUpperLeg'+sd,k=.03)]
    b=sculpt(r,ps,.018,800,crease=42);K_,head=fauna.leporid(r,lambda n:r.pos[r.i(n)],.5,c)
    f=pelt(r,b,.088,.27,.15,.47,WARM,piece=fauna.lock3,skip=('FF','Ear','Head'),short={'BackLeg':.90,'BackUpper':.70,'FrontUpper':.70},long={'Tail':.80,'Neck':1.12},ok=lambda q,b_,u:q[2]<.30,under=.62,n=9000,k=(.48,.98,1.22),stray=.12)
    b,f=wear(r,b,f,HIDE['rabbit'])
    if os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(f.f))
    m=M.join([b,f]+K_+[gaze(r,head,(.075,.561,.3275),.0310,0x8A4A22,out=56,sink=-.05,up=6,lid=0xB98A60,frown=-10,open_=54,pupil=(28,31))]);return save('rabbit',r,m,clips(g,s,r,dict(WOLF,Run=('Gallop',True,0,dict(air=1.6,ex=1.15)),Walk=('Gallop',True,0,dict(air=1.2,ex=.7))),.17),.85)
def bear(body):
    """скелет и движения Шатуна; тело лепит body(скелет), оно в lords.py"""
    g,s,p=srcw();r=quad(s,.8,[(1.52,-1.0),(1.56,-.45),(1.66,.15),(1.62,.72)],[(1.62,.98),(1.62,1.14),(1.62,1.28),(1.62,1.44)],(.40,1.12,.72),(.40,1.14,-.86),foot=.1,ears=V(.27,1.98,1.38),tail=[(1.4,-1.42),(1.35,-1.5),(1.3,-1.55)]);r0=r;import ursine
    p_=lambda n:r0.pos[r0.i(n)];K=ursine.cuffed(p_);c_=[K+V(*c) for c in ursine.CHAIN];cc=ursine.collar()
    r=hinge(r,Maw=('Head',(0,1.44,1.50)),Lids=('Head',(0,1.735,1.735)),ChainA=('FrontLowerLeg.L',c_[0]),ChainB=('ChainA',c_[4]),ChainC=('Neck1',cc))
    sp=dict(ChainA=(c_[4]-c_[0],(42,2.0,0,180)),ChainB=(c_[8]-c_[4],(34,1.7,0,180)),ChainC=(V(.02,-.40,.02),(40,2.4,0,180)))     # цепи висят отвесно и болтаются: пружинные кости, предел 180 значит «висит» (Actors.Springs)
    m=body(r);C=clips(g,s,r0,WOLF,.66)
    # удар по площади: встаёт на дыбы и обрушивается
    q0,p0=C['Idle']['q'][0],C['Idle']['p'][0]
    def up(a,fr,hd,dz=0,dy=0):
        z=Pose(r0,q0,p0+[0,dy,dz]);_,W=z.world();T=R.from_euler('x',-a,degrees=True)
        z.turn('Back',T)
        for sd in('.L','.R'):
            z.setw('BackShoulder'+sd,W[r0.i('BackShoulder'+sd)]);z.turn('FrontUpperLeg'+sd,R.from_euler('x',fr+(14 if sd=='.L' else 0),degrees=True))
        z.turn('Neck1',R.from_euler('x',hd,degrees=True));return z.out()
    I_=(q0,p0);C['Slam']=dict(keys([(0,I_),(.30,up(-10,-8,6,-.10,-.12)),(.85,up(52,-46,34,-.25,.05)),(1.12,up(58,-70,30,-.25,.08)),(1.30,up(-9,-14,-12,.35,-.16),'i'),(1.5,up(-6,-8,8,.25,-.12)),(2.0,I_)]),loop=False,hit=1.3/2.0,stride=0)
    # рык: приподнимается и мотает головой; оглушён: сидит и качается
    def side(a,fr,hd,yaw=0,roll=0,dz=0,dy=0):
        q,p=up(a,fr,hd,dz,dy);z=Pose(r0,q,p);z.turn('Neck1',R.from_euler('yz',(yaw*.6,roll),degrees=True));z.turn('Head',R.from_euler('yz',(yaw*.6,roll),degrees=True));return z.out()
    C['Roar']=dict(keys([(0,I_),(.34,side(-9,-6,24,0,0,-.06,-.10)),(.62,side(20,-16,-20,0,0,-.10,.03),'o')]+[(.62+.14*(i+1),side(20,-16,-20+4*(-1)**i,16*(-1)**i,5*(-1)**i,-.10,.03)) for i in range(5)]+[(1.75,I_)]),loop=False,hit=.62/1.75,stride=0)
    C['Dizzy']=dict(keys([(i*.4,side(3+4*np.sin(i*np.pi/2),-2,16+5*np.cos(i*np.pi/2),22*np.sin(i*np.pi/2),14*np.cos(i*np.pi/2),0,-.10)) for i in range(5)]),loop=True,hit=0,stride=0)
    return save('bear',r,m,C,2.5,.32,springs=sp)
def loftbox3(r,c,h,col,b): 
    v=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)])*h+c;return solid(r,v,[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],col,b)
def wool(r,cs,col,seed=1):
    return [ell(c,(s,s*.9,s),col if i%3 else 0xE5DBCB,b,k=.03) for i,(c,s,b) in enumerate(cs)]
def sheep():
    """овца: завитки шерсти видны и сверху; тёмная морда, уши в стороны, ошейник с бубенцом и синяя метка пастуха на крестце"""
    import fauna
    g,s,p=beast('stag');SH=(0,-.345,-.02);r=hinge(quad(s,.4,[(.80,-.42),(.80,-.16),(.80,.12),(.80,.36)],[(.84,.46),(.90,.54),(.97,.62),(1.03,.70)],(.15,.50,.32),(.15,.52,-.34),foot=.05),True,Maw=('Head',V(0,.912,.80)));w=0xE9DCC4;f=0x55423F
    ps=[ell((0,.77,-.30),(.335,.285,.25),w,'Back',k=.10),ell((0,.77,-.02),(.355,.295,.31),w,'Torso',k=.12),ell((0,.79,.27),(.31,.275,.22),w,'Torso3',k=.12),ell((0,.90,.50),(.155,.165,.15),w,'Neck2',k=.08),ell((0,1.02,.68),(.075,.075,.075),w,'Head',k=.03),ell((0,1.092,.650),(.110,.060,.095),w,'Head',k=.03),ell((0,.80,-.60),(.075,.10,.07),w,'Tail1' if 'Tail1' in r.names else 'Back',k=.03)]
    for sd,sg in(('.L',1),('.R',-1)): A,M_=(r.pos[r.i(n+sd)] for n in('FrontUpperLeg','FrontLowerLeg'));B_,U,L_=(r.pos[r.i(n+sd)] for n in('BackLeg','BackUpperLeg','BackLowerLeg'));ps+=[cone(A+V(0,.02,0),M_+V(0,.02,0),.090,.066,w,'FrontUpperLeg'+sd,k=.05),ell(B_+V(0,-.02,-.01),(.095,.120,.140),w,'BackLeg'+sd,k=.06),cone(U,U+(L_-U)*.6,.090,.056,w,'BackUpperLeg'+sd,k=.04)]
    b=sculpt(r,ps,.030,1000);K_,head=fauna.caprid(r,lambda k:r.pos[r.i(k)],1.,main=0x5A4642,dark=0x2C2226,light=0x7A6259,muz=0x8E7468,inner=0xC98C80,horny=0x231C1E,horns=None,beard=None,shift=SH,seed=4,stripe=.35,legs_=((.056,.038,.038),(.070,.056,.046,.036,.038),1.22),wool=True)
    dye=hexc(0x4A78AE);top=hexc(0xD6C7AC);low=hexc(0xB49C78)
    far=lambda q:np.hypot(q[0]*1.05,(q[2]+.30)*.9)
    def tint(q,b_,u,c_): c=low+(top-low)*np.clip((q[1]-.52)/.36,0,1);return c+(dye-c)*(np.clip((.25-far(q))/.10,0,1) if q[1]>.88 else 0)*.86
    soft=dict(Head=.52,Neck=.76,Tail=.80,FrontUpper=.60,BackUpper=.58,BackLeg=.84);small=lambda b_:next((z for k_,z in soft.items() if b_.startswith(k_)),1.)
    F,curls=fauna.fluff(r,ps,.118,small,lambda q,b_,u:(b_!='Head' or q[1]>1.055 and q[2]<.76) and (b_[:4]!='Neck' or q[2]<.66),tint)
    if os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(F.f))
    gold=0xE8B53C;N=V(0,.900,.575);ax=unit(V(0,.62,.78));x=V(1,0,0);y=np.cross(ax,x);col=[N+(x*np.cos(a)*.196+y*np.sin(a)*.206) for a in np.linspace(0,2*np.pi,19)]
    band=rod(r,col,[.031]*19,0xB5382E,'Neck2',8,crease=60);c=N-y*0+V(0,-.196,.128);bell=[rod(r,[c+V(0,.05,0),c+V(0,.040,0),c+V(0,.015,0),c+V(0,-.020,0),c+V(0,-.048,0),c+V(0,-.056,0)],[.010,.032,.044,.048,.060,.034],[gold,gold,0xF6D676,gold,gold,0x8A5F1E],'Neck2',14,crease=40),rod(r,[c+V(0,-.046,0),c+V(0,-.078,0)],[.018,.014],0x5A3A1C,'Neck2',8)]
    m=M.join([F]+K_+[gaze(r,head,V(.093,1.394,.790)+V(*SH),.0345,0xE0B452,out=54,sink=-.05,up=4,lid=0x33262A,frown=-6,open_=44,pupil=(30,10)),band,*bell]);D_=os.environ.get('CURLS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/curls'));os.makedirs(D_,exist_ok=True);np.save(f'{D_}/sheep.npy',curls);return save('sheep',r,m,clips(g,s,r,STAG,.21),1.25)
def goat(n='goat'):
    """козёл, горный баран и пепельный козёл: одна порода, разные рога, масть и длина шерсти"""
    silky();FUR_.SOW[0]=.36;FUR_.CLOAK[:]=(1.42,.82)
    import fauna
    g,s,p=beast('stag');r=hinge(quad(s,.42,[(.98,-.48),(.98,-.18),(.98,.12),(1.0,.38)],[(1.06,.48),(1.16,.56),(1.27,.64),(1.36,.72)],(.14,.70,.34),(.14,.74,-.40),foot=.055),True,Maw=('Head',V(0,1.268,.86)))
    c,d,l,t_=dict(goat=(0xB59A80,0x4A3530,0xDCCFB8,WARM),ram=(0x8A6048,0x5A3C30,0xE2D3BA,WARM),ashgoat=(0xB4AAA8,0x3A3036,0x8E8584,COOL))[n]
    K_,head=fauna.caprid(r,lambda k:r.pos[r.i(k)],1.,**dict(goat=dict(main=0x5A4036,dark=0x2E2020,light=0xE2CFAE,muz=0xE8DCC4),ram=dict(main=0x7A5038,dark=0x3E281E,light=0xE6D8BE,muz=0xEADCC2,horns='curl',hcols=(0x6A4E36,0xB48E62,0xF0DCB4),beard=None,seed=9),
        ashgoat=dict(main=0x463A42,dark=0x1E181E,light=0x9A8C8A,muz=0x8E8080,horns='curl',hcols=(0x2A2228,0x3E343C,0x6A5A5E),lit=0xFF8A22,beard=0x5A4C52,inner=0x9A4A2E,seed=11))[n])
    b=fauna.goatbody(r,c,l,d);shag=n!='goat'
    f=pelt(r,b,.205 if shag else .180,.235,.15,.47,t_,piece=fauna.lock3,skip=('FF','Head'),short={'BackLeg':.92,'BackUpper':.68,'FrontUpper':.72},long={'Neck':1.36 if n!='ram' else 1.20,'Torso2':1.16,'Tail':.90},under=.60,n=14000,k=(.44,.96,1.20),stray=.10,ok=lambda q,b_,u:not(b_[:4]=='Neck' and q[2]>.74),
        paint=lambda q,b_,u,c_:c_*(1+.12*np.clip((.86-q[1])/.25,0,1)))
    # подол: длинные пряди свисают с брюха и груди
    h=[];rows=[]
    for a_,off in rows:
        for sg in(-1,1):
            for i in range(9):
                z=-.46+.80*(i+off*5)/8.5;x=.205*np.sin(np.arccos(np.clip((a_-.5)*1.6,-1,1)))*sg;y=.80-.13*a_;bn='Back' if z<-.25 else 'Torso' if z<.10 else 'Torso2';v_,f_,a__,n_,c_=strand(V(x,y,z),V(sg,-.15,0)/np.linalg.norm([1,.15]),V(sg*.10,-1,-.28),.230 if shag else .165,.052,.16,hexc(l if n!='ashgoat' else c),t_,(.44,.96,1.22));h.append(M(v_,f_,a__,wrow(r,len(v_),bn),None,24,np.array(n_),np.array(c_)))
    b,f=wear(r,b,f,HIDE[n]);o=[]          # подол теперь тоже из длинных прядей fur.tresses
    if n=='ashgoat': f=fauna.cinders(f,.15,(0xB8341A,0xFF9A2C),lambda q:q[:,2]<.40);from fire import ashfire;o=ashfire(r)
    if os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(f.f))
    m=M.join([b,f]+K_+o+[gaze(r,head,(.093,1.394,.790),.0345,0xE6A83E if n=='goat' else 0xD8C27A if n=='ram' else 0xFFB03A,out=54,sink=-.05,up=2,glow=.8 if n=='ashgoat' else 0.,lid=0x4A362E if n!='ashgoat' else 0x2A2228,frown=2 if n=='goat' else 20,open_=38,pupil=(30,10))]);return save(n,r,m,clips(g,s,r,STAG,.26),1.6)
EMBERS=[(.50-.15*i+.03*(i%2),.17+.12*(i%2),sg) for i in range(4) for sg in(-1,1)]
def nannies(front,back,line=None,at=.62,glow=0.):
    """перёд одного цвета, зад другого, граница зубцами: даже издали видно, куда козёл идёт"""
    edge=lambda q:q.s-at-.055*np.sin(q.a*np.pi*5.)-.05*q.a;o=[(lambda q:-edge(q),back)]
    if line: o.append((lambda q:.035-np.abs(edge(q)+.02),line,glow))
    return o+[(lambda q:np.minimum(edge(q),.62-q.on('Head')),front)]
socks=lambda c,k=.5:(lambda q:q.on('FrontLower','BackLower','FF')-k,c)
HIDE=dict(goat=nannies(0x634639,0xDCC9AA)+[socks(0x3E2C28)],
    ashgoat=nannies(0x40353C,0xBFA28E)+[socks(0x3A3036)],
    ram=[(lambda q:.20-q.s+.10*(q.a-.3)-.03*np.sin(q.a*15),0xE6D8BE),(lambda q:np.minimum(.085+.02*q.zig(7)-q.a,np.minimum(q.s-.02,.7-q.on('Head'))),0x4A3026),(lambda q:np.minimum(q.a-.70-.03*q.zig(5),.5-q.on('Neck','Head')),0xE6D8BE),socks(0x4A3026)],
    wolf=[(lambda q:np.minimum(np.minimum(q.a-.62-.03*q.zig(5),1.3-q.s),.5-q.on('Tail')),0x948C84),(lambda q:np.minimum(.24-q.s-.05*np.sin(q.a*13.),.5-q.on('Tail')),0x8E8882),(lambda q:np.minimum(.40+.05*q.zig(6)-q.a,np.minimum(q.s-.12,.6-q.on('Head'))),0x343A4A),(lambda q:np.minimum(np.minimum(q.s-.965,1.36-q.s),np.minimum(.72-q.a,.6-q.on('Head'))),0x62605F),(lambda q:q.on('Tail6')-.36,0x2B2E39),socks(0x948C84,.6)],
    snowwolf=[(lambda q:np.minimum(.22+.05*q.zig(6)-q.a,np.minimum(q.s-.06,1.-q.s)),0x26407E),(lambda q:np.minimum(q.on('Neck')-.35,.6-q.on('Head')),0xCBDAF0),(lambda q:np.minimum(q.s-.98,.6-q.on('Head')),0xCBDAF0),(lambda q:q.on('Tail4','Tail6')-.5,0xCBDAF0),socks(0xC4D3EA,.6)],
    boar=[(lambda q:np.minimum(np.minimum(.075-np.abs(q.s-.83-.05*q.a)-.02*q.zig(9),.80-q.a),.6-q.on('Head')),0xB98A5C),(lambda q:np.minimum(q.a-.60-.04*q.zig(7),.6-q.on('Head')),0xA8744A),(lambda q:np.minimum(.12+.02*q.zig(9)-q.a,.6-q.on('Head')),0x33242A),socks(0x33242A)],          # светлое оплечье и рыжий подол; полосы версии 405 сверху читались досками
    rabbit=[(lambda q:np.minimum(.36+.05*q.zig(4)-q.a,np.minimum(q.s-.04,.7-q.on('Head'))),0x6E523E),(lambda q:np.minimum(q.on('Ear')-.5,q.y-.80),0x4E3428)],
    deer=[(lambda q:np.minimum(.17-q.s-.05*np.sin(q.a*13.),.62-q.a),0xF4E8D2),(lambda q:np.minimum(.085+.02*q.zig(8)-q.a,np.minimum(q.s-.12,.6-q.on('Head'))),0x54301F),socks(0x54301F,.6)],
    paledeer=[(lambda q:np.minimum(np.minimum(.30-np.abs(q.z-.07*1.045),.155-np.abs(q.y-1.055)),np.abs(q.x)-.08)-.02*q.zig(9),0x2A3C3C),(lambda q:np.minimum(.24+.05*q.zig(7)-q.a,np.minimum(q.s-.05,.6-q.on('Head'))),0x3E5A5C),socks(0x3E5A5C,.6)])
FAWN=[(.24+.145*i+.05*j,.17+.13*j,sg,1.-.18*j) for i in range(5) for j in(0,1) for sg in(-1,1)]
def tuple_mix(h,k): c=np.clip(hexc(h)*k,0,1)*255;return (int(c[0])<<16)|(int(c[1])<<8)|int(c[2])
def ram(): return goat('ram')
if __name__=='__main__':
    L=sys.argv[1:] or ['wolf','snowwolf','deer','boar','rabbit','sheep','goat','ram']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(globals()[n]) for n in L]: print(q.result())
