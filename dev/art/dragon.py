"""Горыныч из огненной горы и его детёныш-питомец. Скелет, лепка и движения свои, без исходных файлов.
Здесь скелет и движения Огнекрыла, его тело в lords.py; dragon.py собирает детёныша."""
from own import *
from monsters import rock,crystal
from titan import flame
from pets import kideyes,scarf
from maw import hinge,gape
B='Body'
TAIL=[(0,1.16,-.62),(0,1.02,-1.14),(0,.84,-1.68),(0,.66,-2.22),(0,.54,-2.76)];TIP=V(0,.50,-3.36)
SD=(('.L',1),('.R',-1))
def skeleton():
    d=dict(Body=(None,(0,1.16,-.28)),Chest=('Body',(0,1.26,.20)),Neck1=('Chest',(0,1.44,.66)),Neck2=('Neck1',(0,1.78,.94)),Neck3=('Neck2',(0,2.12,1.06)),Head=('Neck3',(0,2.36,1.22)),Jaw=('Head',(0,2.27,1.32)))
    for i,q in enumerate(TAIL): d[f'Tail{i}']=(B if i==0 else f'Tail{i-1}',q)
    for sd,s in SD:
        d['WingA'+sd]=('Chest',(s*.24,1.62,.12));d['WingB'+sd]=('WingA'+sd,(s*.92,2.08,-.06));d['WingC'+sd]=('WingB'+sd,(s*1.62,2.42,.16))
        for i in range(3): d[f'Fin{i}{sd}']=('WingC'+sd,(s*1.62,2.42,.16))
        d['Arm'+sd]=('Chest',(s*.32,1.18,.36));d['Fore'+sd]=('Arm'+sd,(s*.44,.68,.22));d['Paw'+sd]=('Fore'+sd,(s*.44,.14,.42))
        d['Hip'+sd]=(B,(s*.32,1.12,-.42));d['Knee'+sd]=('Hip'+sd,(s*.48,.70,-.10));d['Hock'+sd]=('Knee'+sd,(s*.48,.36,-.56));d['Foot'+sd]=('Hock'+sd,(s*.48,.12,-.34))
    return mkrig(d)
def norm(v): v=np.array(v,float);return v/np.linalg.norm(v)
def dragon(body):
    """скелет и движения Огнекрыла; тело лепит body(скелет), оно в lords.py"""
    r0=skeleton();r=hinge(r0,Lids=('Head',(0,2.478,1.485)));o=body(r)
    m=M.join(o);k=1.55;r.pos=r.pos*k;r0.pos=r0.pos*k;m.v=m.v*k;C=moves(r0)
    for c in C.values(): c['p']=c['p']*k;c['stride']*=k
    return save('dragon',r,m,C,4.6,.5)
def moves(r):
    """движения дракона. u идёт от 0 до 1 за клип"""
    def tail(f): return {f'Tail{i}':f(i) for i in range(5)}
    def wings(fold,lift,flex=0,spread=0,bend=0):
        """fold: сложить назад, lift: поднять, spread: растопырить пальцы, bend: согнуть локоть"""
        rot={}
        for sd,s in SD:
            rot['WingA'+sd]=EU(0,s*fold,s*lift);rot['WingB'+sd]=EU(0,s*(fold*.35-bend*.3),s*(-lift*.25+flex-bend));rot['WingC'+sd]=EU(0,-s*fold*.2,s*(flex*.8+bend*.8))
            for i in range(3): rot[f'Fin{i}{sd}']=EU(0,s*(-spread*(1-i)*.6+fold*.20*(1-i)),s*spread*(1-i)*.25)
        return rot
    def neck(a,b,c,h,yaw=0,roll=0): return dict(Neck1=EU(a,yaw*.3),Neck2=EU(b,yaw*.3),Neck3=EU(c,yaw*.2),Head=EU(h,yaw*.3,roll))
    def idle(u):
        br=s_(u);rot=dict(Body=EU(.8*br),Chest=EU(-1.4*br),Jaw=EU(3+3*max(0,s_(u+.1))));rot.update(neck(2*br,-3*s_(u-.08),2*s_(u-.16),2*s_(u-.22),10*s_(u),2*s_(u)));rot.update(wings(20+2*br,-6+4*br,3*s_(u-.1),-8,6));rot.update(tail(lambda i:EU(1.5*s_(u-.1*i),7*s_(u-.13*i))))
        for sd,s in SD: rot['Hip'+sd]=EU(-.8*br);rot['Arm'+sd]=EU(.6*br)
        return (0,.014*br,0),rot
    def gait(u,q=1.,run=0):
        rot=dict(Body=EU(2*s_(2*u)*q+run*2*s_(u),0,3*s_(u)*q),Chest=EU(-2*s_(2*u)*q-run*4*s_(u+.1),0,-4*s_(u)*q),Jaw=EU(4+10*run));rot.update(neck(6*run+3*s_(2*u),4*run-3*s_(2*u-.1),-4*run+2*s_(2*u-.2),-6*run-2*s_(2*u-.2),-6*s_(u)));rot.update(wings(26-10*run,-4+5*s_(2*u)+16*run*s_(u),4*s_(2*u-.15),-8,8));rot.update(tail(lambda i:EU(2*s_(2*u-.1*i),9*s_(u-.14*i)*q)))
        for sd,s in SD:
            for (a,b,c),ph,w in((('Arm','Fore','Paw'),0 if s>0 else .5,1),(('Hip','Knee','Hock'),(.5 if s>0 else 0)+.12,-1)):
                x=s_(u+ph)*(26+10*run)*q;l=max(0,c_(u+ph))*q;rot[a+sd]=EU(-x-(6*l if w>0 else 14*l));rot[b+sd]=EU((34*l+8*run*l) if w>0 else (30*l));rot[c+sd]=EU((20*l+x*.4) if w>0 else (-24*l+x*.3))
        return (0,.05*abs(s_(2*u))*q-.02+run*.05*s_(2*u),0),rot
    def bite(u):
        w=sm(u,0,.30)*(1-sm(u,.37,.46));h=sm(u,.36,.45)*(1-sm(u,.58,.96));jw=sm(u,.10,.30)*(1-sm(u,.44,.48))
        rot=dict(Body=EU(-9*w+6*h),Chest=EU(-12*w+12*h),Jaw=EU(4+38*jw));rot.update(neck(-26*w+34*h,-20*w+20*h,16*w-6*h,26*w-34*h,8*w-6*h));rot.update(wings(18-12*w+10*h,-4+26*w-10*h,8*w-6*h,6*w-8,6-4*w));rot.update(tail(lambda i:EU(5*w-4*h,(8*w-10*h)*(1+.2*i))))
        for sd,s in SD: rot['Arm'+sd]=EU(14*w-20*h);rot['Fore'+sd]=EU(-6*w+12*h);rot['Hip'+sd]=EU(10*w-12*h);rot['Knee'+sd]=EU(-6*w+8*h)
        return (0,.05*w-.10*h,-.22*w+.46*h),rot
    def slam(u):       # встаёт на дыбы, раскрывает крылья и рушится передними лапами
        w=sm(u,.04,.36)*(1-sm(u,.58,.655));h=sm(u,.58,.65)*(1-sm(u,.76,.98));j_=sm(u,.10,.34)*(1-sm(u,.60,.80));fl=s_(u*5)*w
        rot=dict(Body=EU(-40*w+9*h),Chest=EU(-10*w+8*h),Jaw=EU(4+34*j_));rot.update(neck(-6*w+20*h,10*w+8*h,18*w-6*h,24*w-26*h,3*s_(u*8)*w));rot.update(wings(18-28*w-4*h,-4+42*w+14*fl-20*h,16*w-4*h+6*fl,14*w-8,6-10*w));rot.update(tail(lambda i:EU((18-4*i)*w-2*h,4*s_(u*3-.15*i)*w)))
        for sd,s in SD: rot['Arm'+sd]=EU(-34*w-12*h,0,s*8*w);rot['Fore'+sd]=EU(60*w+4*h);rot['Paw'+sd]=EU(34*w);rot['Hip'+sd]=EU(36*w-8*h);rot['Knee'+sd]=EU(-4*w+8*h);rot['Hock'+sd]=EU(8*w-6*h);rot['Foot'+sd]=EU(-2*w)
        return (0,.34*w-.10*h,-.26*w+.24*h),rot
    def breath(u):     # вдох, шея назад, потом струя огня и голова ведёт её из стороны в сторону
        w=sm(u,0,.30)*(1-sm(u,.34,.42));h=sm(u,.34,.42)*(1-sm(u,.84,.98));sw=s_((u-.42)/.42)*h;sh=.6*s_(u*26)*h
        rot=dict(Body=EU(-7*w+4*h),Chest=EU(-16*w+8*h),Jaw=EU(4+10*w+34*h+sh));rot.update(neck(-24*w+12*h+sh,-22*w+16*h,12*w+4*h,20*w-16*h-sh,22*sw));rot.update(wings(18-14*w-4*h,-4+30*w+12*h+sh,8*w+4*h,8*w-8+8*h,6-6*w));rot.update(tail(lambda i:EU(6*w-2*h,-9*sw)))
        for sd,s in SD: rot['Arm'+sd]=EU(12*w-14*h,0,s*3*h);rot['Fore'+sd]=EU(-6*w+8*h);rot['Hip'+sd]=EU(8*w-10*h);rot['Knee'+sd]=EU(-4*w+8*h)
        return (0,.05*w-.03*h,-.20*w+.12*h),rot
    def roar(u):       # крылья настежь, шея вперёд и вверх, пасть дрожит
        w=sm(u,0,.22)*(1-sm(u,.26,.38));h=sm(u,.26,.38)*(1-sm(u,.82,1));sh=s_(u*16)*h
        rot=dict(Body=EU(6*w-12*h),Chest=EU(8*w-8*h),Jaw=EU(4+38*h+3*sh));rot.update(neck(16*w-14*h+1.5*sh,14*w-4*h,10*w+10*h,-10*w+22*h-2*sh,7*s_(u*5)*h));rot.update(wings(18+12*w-30*h,-4-10*w+48*h+4*sh,-8*w+12*h,-8+18*h,6-10*h));rot.update(tail(lambda i:EU(4*w-6*h,10*s_(u*4-.15*i)*h)))
        for sd,s in SD: rot['Arm'+sd]=EU(-8*w+6*h,0,s*6*h);rot['Fore'+sd]=EU(12*w-4*h);rot['Hip'+sd]=EU(-6*w+6*h)
        return (0,-.10*w+.10*h,-.10*w+.10*h),rot
    def fly(u):        # висит в воздухе: крылья бьют, ноги поджаты
        a=c_(u);rot=dict(Body=EU(-16+3*s_(u)),Chest=EU(-4),Jaw=EU(20));rot.update(neck(10+3*s_(u),14,6,4,8*s_(u)));rot.update(wings(-8-10*s_(u),16+46*a,24*c_(u-.14),12,-4));rot.update(tail(lambda i:EU(8+5*s_(u-.12*i),4*s_(u-.1*i))))
        for sd,s in SD: rot['Arm'+sd]=EU(26);rot['Fore'+sd]=EU(44);rot['Paw'+sd]=EU(30);rot['Hip'+sd]=EU(28);rot['Knee'+sd]=EU(18);rot['Hock'+sd]=EU(20);rot['Foot'+sd]=EU(24)
        return (0,1.10-.16*c_(u-.04),0),rot
    def hit(u): k=np.exp(-u*3.4)*np.sin(min(1,u*7)*np.pi/2);rot=dict(Body=EU(-3*k,5*k),Chest=EU(-5*k,6*k),Jaw=EU(4+22*k));rot.update(neck(-12*k,-10*k,8*k,6*k,16*k,10*k));rot.update(wings(20-6*k,-4+16*k,6*k,-8,6));rot.update(tail(lambda i:EU(0,-7*k)));return (0,-.03*k,-.10*k),rot
    def death(u):      # рывок вверх, шея падает последней
        j_=np.sin(np.pi*min(1,u*2.2))*(u<.46);k=sm(u,.14,.52);n=sm(u,.34,.70);n+=.10*np.sin(np.pi*min(1,max(0,(u-.70)/.2)));rot=dict(Body=EU(-14*j_+2*k,0,7*k),Chest=EU(-10*j_+3*k,0,5*k),Jaw=EU(4+30*j_+16*n));rot.update(neck(-24*j_+44*n,-12*j_+30*n,10*j_-20*n,14*j_-38*n,20*n,8*n));rot.update(wings(18-26*j_+18*k,-4+44*j_-34*k,10*j_-10*k,-8+10*k,6+8*k));rot.update(tail(lambda i:EU(12*j_-(5 if i<2 else -5)*k,10*k)))
        for sd,s in SD: rot['Arm'+sd]=EU(-20*j_-58*k,0,s*12*k);rot['Fore'+sd]=EU(20*j_+88*k);rot['Paw'+sd]=EU(-28*k);rot['Hip'+sd]=EU(8*j_-46*k,0,s*16*k);rot['Knee'+sd]=EU(66*k);rot['Hock'+sd]=EU(-52*k);rot['Foot'+sd]=EU(30*k)
        return (0,.14*j_-.76*k,-.10*k),rot
    return dict(Idle=author(r,3.4,idle,True),Walk=author(r,1.25,lambda u:gait(u,.9),True,0,1.30),Run=author(r,.80,lambda u:gait(u,1.1,1),True,0,2.0),Attack=author(r,1.1,bite,hit=.45),Slam=author(r,2.0,slam,hit=.65),Breath=author(r,2.6,breath,hit=.40),Roar=author(r,1.8,roar,hit=.38),Fly=author(r,.95,fly,True),Hit=author(r,.45,hit),Death=author(r,1.5,death))
def pet_drake():
    """Горыныч-детёныш: большая голова, короткие крылья, летает за отрядом"""
    c=0xC8402A;d=0x7A2020;l=0xF4C070;ho=0xF3E2BC;D=dict(Body=(None,(0,.30,0)),Neck1=('Body',(0,.40,.10)),Head=('Neck1',(0,.52,.15)),TailA=('Body',(0,.27,-.15)),TailB=('TailA',(0,.23,-.34)),TailC=('TailB',(0,.22,-.53)))
    for s,b in((1,'L'),(-1,'R')): D['Wing'+b]=('Body',(s*.09,.43,-.03));D['Tip'+b]=('Wing'+b,(s*.34,.56,-.03));D['Arm'+b]=('Body',(s*.085,.27,.09));D['Leg'+b]=('Body',(s*.095,.22,-.09))
    r0=mkrig(D);r=hinge(r0,True,Maw=('Head',(0,.533,.245)));o=[sculpt(r,[ell((0,.30,-.01),(.135,.135,.175),c,'Body',k=.05),ell((0,.275,.045),(.105,.115,.125),l,'Body',k=.03,bias=.005),cone((0,.36,.08),(0,.50,.14),.095,.080,c,'Neck1',k=.05),
        ell((0,.60,.16),(.165,.145,.150),c,'Head',k=.05),ell((0,.545,.275),(.105,.080,.095),c,'Head',k=.05),ell((0,.515,.275),(.085,.045,.080),l,'Head',k=.02,bias=.004),ell((0,.700,.13),(.10,.055,.12),d,'Head',k=.04,bias=.006),
        cone((0,.28,-.12),(0,.23,-.34),.100,.066,c,'TailA',k=.05),cone((0,.23,-.34),(0,.22,-.53),.066,.040,c,'TailB',k=.03),cone((0,.22,-.53),(0,.26,-.68),.040,.012,d,'TailC',k=.02)],.019,1750,noise=.0015,nf=26,crease=42)]
    for s,b in((1,'L'),(-1,'R')):
        o.append(sculpt(r,[cone((s*.085,.29,.09),(s*.115,.19,.12),.045,.034,c,'Arm'+b,k=.03),ell((s*.118,.175,.135),(.036,.028,.042),d,'Arm'+b,k=.02),ell((s*.105,.23,-.09),(.060,.072,.070),c,'Leg'+b,k=.03),cone((s*.11,.19,-.08),(s*.12,.12,-.07),.044,.034,c,'Leg'+b,k=.02),ell((s*.122,.105,-.050),(.042,.030,.056),d,'Leg'+b,k=.02)],.017,300,crease=42))
        o.append(rod(r,[V(s*.070,.715,.10),V(s*.105,.800,.045),V(s*.115,.860,-.030)],[.034,.025,.003],[d,ho],'Head',6,crease=26));o.append(rod(r,[V(s*.135,.62,.09),V(s*.215,.655,.035),V(s*.260,.700,-.03)],[.032,.022,.002],[c,l],'Head',5,crease=20,sy=.6))
        o.append(sculpt(r,[ell((s*.040,.570,.365),(.011,.009,.007),0x3A1414,'Head',k=.001)],.004,30))
        A,E_=V(s*.09,.43,-.03),V(s*.34,.56,-.03);o.append(rod(r,[A,(A+E_)/2+V(0,.02,0),E_],[.036,.027,.022],c,'Wing'+b,6));o.append(rod(r,[E_,E_+V(s*.02,.06,.03)],[.018,.002],ho,'Tip'+b,4))
        F=[V(s*.60,.54,-.06),V(s*.52,.40,-.18),V(s*.33,.33,-.25)];
        for q in F: o.append(rod(r,[E_,(E_+q)/2+V(0,.02,0),q],[.016,.013,.003],c,'Tip'+b,4))
        P=[E_]+F+[V(s*.09,.29,-.13)]       # перепонка: веер от локтя
        v=[];w=[];fs=[];fc=[]
        for q in range(1,4):
            a,b_=P[q],P[q+1];mid=(a+b_)/2+(E_-(a+b_)/2)*.20;root=A if q==3 else E_;k0=len(v);v+=[E_,a,mid,b_]+([A] if q==3 else []);T=[[0,1,2],[0,2,3]]+([[0,3,4]] if q==3 else []);fs+=[[x+k0 for x in t] for t in T];fc+=[0xFF8A34,0xF0702A,0xE0602A][:len(T)]
            for j in range(4+(q==3)): ro=np.zeros(len(r.names));tipw=1. if j in(0,1) or (j==2 and q<3) or (j==3 and q<3) else .5 if j==2 else 0;ro[r.i('Tip'+b)]=tipw;ro[r.i('Wing'+b if j!=3 or q<3 else 'Body')]+=1-tipw;w.append(ro)
        f=np.array(fs);k=np.array([hexc(x) for x in fc]);o.append(M(np.array(v),np.vstack([f,f[:,::-1]]),np.vstack([k,k*.85]),np.array(w),None,40))
    for (q,L,bn) in (((0,.755,.17),.075,'Head'),((0,.745,.06),.085,'Head'),((0,.665,-.01),.080,'Head'),((0,.50,.02),.080,'Neck1'),((0,.435,-.08),.085,'Body'),((0,.365,-.17),.075,'TailA'),((0,.315,-.28),.065,'TailA'),((0,.285,-.40),.055,'TailB')): q=V(*q);o.append(rod(r,[q-V(0,.02,0),q+V(0,L*.6,-L*.35),q+V(0,L,-L*.9)],[.028,.020,.002],[d,l],bn,4,crease=14))
    o.append(rod(r,[V(0,.25,-.65),V(0,.29,-.74),V(0,.33,-.84)],[.030,.055,.002],[d,l],'TailC',4,crease=14,sy=.4))
    skin_=o[0];o[0]=gape(r,skin_,(.533,.245),-.10,teeth=((.70,.020,.009),(.45,.013,.007)),low=((.60,.014,.008),),skin=0xA8382A,tongue=0xF0905A,line=.005,lick=.7,glow=.15)
    o+=[kideyes(r,skin_,(.090,.620,.265),.050,0xF0A62E,0xB8382A,out=26,glow=.25,pupil=(15,34)),scarf(r,(0,.425,.095),(.108,.100),'Neck1',22,.85)];m=M.join(o)
    def fly(u,k=1.,lean=0):
        a=c_(u);rot=dict(Body=EU(lean+3*s_(u)),Neck1=EU(-lean*.5),Head=EU(-lean*.5-3*s_(u)),TailA=EU(-lean*.4+8*s_(u-.1)),TailB=EU(10*s_(u-.24)),TailC=EU(12*s_(u-.38)))
        for s,b in((1,'L'),(-1,'R')): rot['Wing'+b]=EU(0,0,s*(36*a*k+4));rot['Tip'+b]=EU(0,0,s*28*c_(u-.15)*k);rot['Arm'+b]=EU(24+lean*.6+4*s_(u));rot['Leg'+b]=EU(26+lean+5*s_(u-.2))
        return (0,-.05*c_(u-.03)*k,0),rot
    def idle(u): p,q=fly((u*4)%1,.85);q['Head']=EU(5*s_(u),20*s_(u),12*s_(2*u)*(u>.5));return p,q
    def att(u):       # надувается и плюёт огнём
        w=sm(u,0,.34)*(1-sm(u,.40,.50));h=sm(u,.38,.47)*(1-sm(u,.62,1));p,rot=fly((u*2)%1,.7);rot.update(Body=EU(-24*w+12*h),Neck1=EU(-14*w+22*h),Head=EU(-10*w+6*h),TailA=EU(22*w-18*h),TailB=EU(14*w-14*h));return (0,.10*w-.05*h,-.12*w+.20*h),rot
    def hit(u): k=np.exp(-u*3)*np.sin(min(1,u*6)*np.pi/2);return (0,-.05*k,-.12*k),dict(Body=EU(-22*k,0,14*k),Head=EU(-10*k),WingL=EU(0,0,46*k*c_(2*u)),WingR=EU(0,0,-46*k*c_(2*u)))
    def death(u): k=sm(u,0,.5);return (0,-.12*k,0),dict(Body=EU(24*k),Neck1=EU(30*k),WingL=EU(0,0,-40*k),WingR=EU(0,0,40*k),TailA=EU(-20*k))
    C=dict(Idle=author(r0,2.4,idle,True),Walk=author(r0,.60,lambda u:fly(u,1.,10),True,0,1.3),Run=author(r0,.46,lambda u:fly(u,1.1,22),True,0,2.4),Attack=author(r0,.85,att,hit=.47),Hit=author(r0,.4,hit),Death=author(r0,.8,death));return save('pet_drake',r,m,C,.95)
if __name__=='__main__':
    for n in sys.argv[1:] or ['pet_drake']: print(globals()[n]())
