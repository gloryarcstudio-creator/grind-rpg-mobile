"""Питомцы отряда: медвежонок, каменный малыш, волчонок, лунный оленёнок, совёнок и жар-птица.
Детские пропорции: крупная голова, короткие ноги, большие глаза с веками и рот, который открывается. У каждого оранжевый платок отряда, чтобы не спутать с дикими зверями."""
from own import *
import monsters as MS,quads
from ruff import sleek,fleece,LEGS
from fur import pelt,crest,WARM,COOL,EVEN
from maw import hinge,gaze,gape,orb,scar
from plush import kerchief,quill
SCARF=0xE8622E;SCARF2=0xB8431F
def scarf(r,c,ra,b,tilt=0,k=1.,tail=True,back=-1,cols=(SCARF,0xA83A1C)):
    """платок отряда: валик вокруг шеи, узел и два хвостика сзади"""
    return kerchief(r,c,ra,b,EU(tilt),k,tail,back,cols)
feather=quill
KID=dict(frown=-9,open_=44,under=20,pupil=(32,36),shine=[(16,(-17,20)),(7,(17,-21))])
def kideyes(r,m,c,rad,iris,lid,out=22,up=4,**k):
    """крупные блестящие глаза с двумя бликами, садятся на шкуру m"""
    return gaze(r,m,V(*c),rad,iris,lid=lid,out=out,up=up,white=sum(int((iris>>q&255)*.14+4)<<q for q in(0,8,16)),**{**KID,**k})
MILK=dict(teeth=((.72,.013,.008),),low=((.62,.010,.006),),lip=0x4A2A2A,skin=0xC4606C,tongue=0xF09AA2,line=.004,lick=.72,glow=.22)     # молочные зубы и розовый язык
def nose(r,c,s,col=0x241C22): return sculpt(r,[ell(c,(s*1.25,s*.85,s*.7),col,'Head',k=.001),ell(V(*c)+V(0,s*.4,s*.35),(s*.4,s*.2,s*.2),0x7A6E78,'Head',k=.001)],s*.35,70,crease=70)
def cub():
    g,s,p=srcw();r=quad(s,.21,[(.33,-.20),(.35,-.07),(.37,.06),(.37,.15)],[(.41,.19),(.46,.22),(.51,.25),(.56,.28)],(.125,.27,.12),(.125,.28,-.16),foot=.045,ears=V(.14,.74,.27),tail=[(.36,-.33),(.36,-.36),(.36,-.39)]);r=hinge(r,True,Maw=('Head',V(0,.552,.425)));c=0x8C5A38;d=0x64402A;l=0xE0B988
    ps=[ell((0,.35,-.14),(.20,.195,.215),c,'Back',k=.08),ell((0,.38,.06),(.175,.18,.175),c,'Torso2',k=.09),ell((0,.28,-.04),(.145,.12,.20),l,'Torso',k=.05,bias=-.004),ell((0,.47,.17),(.13,.12,.11),c,'Neck2',k=.06),ell((0,.63,.29),(.205,.18,.175),c,'Head',k=.05),ell((0,.60,.33),(.21,.12,.13),c,'Head',k=.05),ell((0,.565,.44),(.10,.075,.085),l,'Head',k=.03),ell((0,.40,-.34),(.05,.05,.045),d,'Tail1',k=.03),ell((0,.75,.24),(.10,.06,.10),d,'Head',k=.06)]
    for sg,sd in((1,'.L'),(-1,'.R')): ps+=[ell((sg*.155,.775,.265),(.072,.075,.042),c,'Ear1'+sd,k=.025),ell((sg*.157,.775,.297),(.042,.045,.022),l,'Ear1'+sd,k=.006,bias=.008),ell((sg*.10,.69,.42),(.035,.016,.02),d,'Head',k=.012,bias=.004)]
    for i in range(3): a=(i-1)*.5;ps.append(cone((.03*(i-1),.79,.30),(.06*(i-1),.87,.27),.03,.006,d,'Head',k=.02))
    ps+=legs(r,(.078,.07,.062,.082),(.105,.085,.07,.062,.082),c,d,d,.05)
    pads=[ell((sg*.125,.05,z+.075),(.05,.03,.03),d,'FF.L' if sg>0 else 'FF.R',k=.01) for sg in(-1,1) for z in(.12,)]
    b=sculpt(r,ps,.019,1500,noise=.0025,nf=26,crease=40);f=pelt(r,b,.092,.24,.18,.38,WARM,skip=('FF','Ear'),short={'Head':.72,'FrontLower':.6,'BackLower':.6},ok=lambda q,b_,u:not(b_=='Head' and (q[2]>.36 or u[2]>.6)) and not(b_[:4]=='Neck' and q[1]>.42),under=.80)
    b,f=quads.wear(r,b,f,[(lambda q:np.minimum(.31+.045*q.zig(5)-q.a,np.minimum(q.s-.10,.7-q.on('Head'))),0x57331F),quads.socks(0x57331F)])
    m=M.join([gape(r,b,(.570,.425),-.42,fur=f,**{**MILK,'low':()}),kideyes(r,b,(.092,.655,.42),.042,0x8A5426,0x9A6640),nose(r,(0,.60,.523),.03),scarf(r,(0,.475,.20),(.155,.135),'Neck1',22,1.05)]);return save('pet_cub',r,m,clips(g,s,r,WOLF,.18),.95)
def pup():
    g,s,p=srcw();r=quad(s,.235,[(.36,-.21),(.38,-.08),(.39,.06),(.40,.16)],[(.44,.20),(.49,.24),(.54,.27),(.59,.30)],(.09,.30,.14),(.095,.31,-.17),foot=.035,ears=V(.10,.74,.29),tail=[(.42,-.31),(.50,-.41),(.60,-.45)]);r=hinge(r,True,Maw=('Head',V(0,.575,.375)));c=0x9DB7D8;w=0xF1F6FC;d=0x5F7FA8
    ps=[ell((0,.38,-.15),(.135,.145,.18),c,'Back',k=.07),ell((0,.40,.05),(.13,.15,.18),c,'Torso2',k=.08),ell((0,.32,-.02),(.10,.09,.20),w,'Torso',k=.04,bias=-.003),ell((0,.42,.18),(.115,.125,.09),w,'Neck1',k=.05,bias=.004),ell((0,.52,.23),(.10,.10,.09),c,'Neck2',k=.05),ell((0,.64,.31),(.155,.135,.135),c,'Head',k=.04),ell((0,.595,.35),(.15,.085,.10),w,'Head',k=.03,bias=.004),cone((0,.605,.41),(0,.585,.515),.066,.042,w,'Head',k=.03,bias=.004),ell((0,.735,.30),(.06,.045,.09),d,'Head',k=.04)]
    for sg,sd in((1,'.L'),(-1,'.R')):
        ps+=[cone((sg*.095,.72,.295),(sg*.145,.90,.265),.066,.010,d,'Ear1'+sd,k=.025,flat=(1.1,1,.5)),cone((sg*.097,.735,.318),(sg*.139,.865,.285),.040,.006,0xF4C9BE,'Ear1'+sd,k=.005,flat=(1.1,1,.5),bias=.008),ell((sg*.068,.70,.415),(.022,.014,.014),w,'Head',k=.008,bias=.006)]
        for i in range(3): ps.append(cone((sg*.125,.61-.035*i,.30),(sg*(.205-.02*i),.565-.05*i,.26),.042,.006,w if i else c,'Head',k=.02))
    for i in range(5): a=(i-2)*.42;ps.append(cone((.08*np.sin(a),.46,.22+.04*np.cos(a)),(.115*np.sin(a),.31,.245+.05*np.cos(a)),.05,.008,w,'Neck1',k=.025))
    for i in range(6): u=i/5;ps.append(cone((0,.52-.04*u,.12-.38*u),(0,.585-.05*u,.05-.38*u),.04,.006,d,'Torso2' if u<.4 else 'Torso' if u<.7 else 'Back',k=.03))
    ps+=[cone((0,.42,-.29),(0,.52,-.41),.045,.075,c,'Tail1',k=.03),ell((0,.61,-.45),(.075,.10,.075),d,'Tail4',k=.04),cone((0,.66,-.44),(0,.79,-.38),.062,.008,w,'Tail6',k=.03)]
    ps+=legs(r,(.058,.045,.04,.056),(.085,.062,.046,.04,.056),c,w,w,.035)
    b=sculpt(r,ps,.017,1500,noise=.002,nf=30,crease=38);dry=lambda q,b_,u:not(b_=='Head' and (q[2]>.35 or u[2]>.6)) and not(b_[:4]=='Neck' and q[1]>.46);f=M.join([pelt(r,b,.095,.22,.18,.36,COOL,skip=('FF','Ear'),short={'Head':.68,'FrontLower':.6,'BackLower':.6},ok=lambda q,b_,u:dry(q,b_,u) and b_[:4] in('Head','Neck'),under=.82),
        fleece(r,b,.125,.030,COOL,(.70,1.,1.20),lambda q,b_,u:dry(q,b_,u) and b_!='Head',neck=(1.02,.80,2),arc=.90,step=.16,back=((.62,.30,.9),(.44,.30,.9),(.27,.30,.9)),tail=(5,7,1.05),leg=.70)])
    b,f=quads.wear(r,b,f,[(lambda q:np.minimum(.27+.05*q.zig(5)-q.a,np.minimum(q.s-.06,.7-q.on('Head'))),0x4F6E9C)])
    m=M.join([gape(r,b,(.588,.375),-.26,fur=f,**{**MILK,'lick':.55,'low':()}),kideyes(r,b,(.076,.655,.41),.038,0x4A94E0,0xA8C2E2,out=26),nose(r,(0,.612,.55),.022),scarf(r,(0,.50,.215),(.125,.115),'Neck1',24,.95)]);return save('pet_pup',r,m,clips(g,s,r,WOLF,.2),.98)
def fawn():
    g,s,p=beast('stag');r=quad(s,.36,[(.60,-.25),(.60,-.10),(.61,.05),(.62,.18)],[(.67,.23),(.75,.28),(.83,.32),(.91,.36)],(.085,.44,.17),(.09,.46,-.21),foot=.045);r=hinge(r,True,Maw=('Head',V(0,.893,.43)));c=0x7079BC;l=0xDDE3FA;d=0x474E8C;gl=0xD5F1FF
    ps=[ell((0,.585,-.17),(.135,.145,.18),c,'Back',k=.07),ell((0,.59,.04),(.125,.14,.19),c,'Torso2',k=.07),ell((0,.50,-.05),(.095,.075,.20),l,'Torso',k=.04,bias=-.002),cone((0,.63,.19),(0,.86,.335),.10,.078,c,'Neck2',k=.06),cone((0,.60,.235),(0,.80,.375),.06,.045,l,'Neck2',k=.025,bias=.003),ell((0,.96,.375),(.122,.115,.13),c,'Head',k=.04),cone((0,.93,.44),(0,.905,.545),.068,.045,l,'Head',k=.03),ell((0,1.03,.34),(.07,.05,.08),d,'Head',k=.04)]
    for sg in(-1,1): ps+=[cone((sg*.10,1.0,.34),(sg*.275,1.065,.28),.045,.012,c,'Head',k=.02,flat=(1,1.1,.55)),cone((sg*.12,1.0,.362),(sg*.255,1.055,.306),.026,.006,0xF1CFE2,'Head',k=.004,flat=(1,1.1,.55),bias=.008)]
    ps+=[cone((0,.65,-.33),(0,.72,-.42),.045,.014,l,'Back',k=.03)]
    ps+=legs(r,(.058,.038,.028,.04),(.085,.052,.032,.028,.04),c,0x2A2C54,d,.03);H=[]
    for sg in(-1,1):
        a=V(sg*.05,1.06,.35);H+=[rod(r,[a,a+V(sg*.03,.075,-.01),a+V(sg*.055,.15,-.045),a+V(sg*.045,.215,-.03)],[.022,.019,.014,.002],[0xA9C8F2,gl],'Head',6,em=.85,crease=30),rod(r,[a+V(sg*.034,.085,-.012),a+V(sg*.085,.13,.02)],[.013,.002],gl,'Head',5,em=.9)]
    sp=[];rng=np.random.default_rng(3)
    for sg in(-1,1):
        for x,y,z,q in((.102,.67,-.20,.022),(.118,.62,-.11,.018),(.095,.69,-.05,.020),(.120,.60,-.24,.016),(.108,.66,.04,.017),(.121,.60,.0,.013),(.075,.715,-.13,.018),(.07,.71,.03,.013)): m=sculpt(r,[ell((sg*x,y,z),(q*.6,q,q),gl,'Back' if z<-.12 else 'Torso' if z<.0 else 'Torso2',k=.001)],q*.45,36);m.em[:]=.9;sp.append(m)
    t=np.linspace(-1.9,1.9,9);moon=rod(r,[V(.036*np.cos(x+np.pi),1.005+.036*np.sin(x+np.pi),.487-.012*abs(np.sin(x))) for x in t],[.001,.006,.010,.013,.014,.013,.010,.006,.001],0xF4FBFF,'Head',5,em=1)
    b=sculpt(r,ps,.019,1500,noise=.0015,nf=24,crease=44);SP=np.array([(y,z) for y,z in((.67,-.20),(.62,-.11),(.69,-.05),(.60,-.24),(.66,.04),(.60,.0),(.715,-.13),(.71,.03))]);f=pelt(r,b,.078,.24,.12,.42,COOL,skip=('FF','Ear','FrontLower','BackLower'),short={'Head':.6},ok=lambda q,b_,u:not(b_=='Head' and (q[2]>.42 or u[2]>.6)) and not(b_[:4]=='Neck' and .60<q[1]<.73) and ((SP-[q[1]+.012,q[2]+.022])**2).sum(1).min()>.030**2,under=.84)
    m=M.join([gape(r,b,(.893,.43),-.22,fur=f,low=((.9,.010,.007),),lip=0x3A2A48,skin=0xB4608A,tongue=0xEC96B2,line=.004,glow=.2),H,sp,moon,kideyes(r,b,(.085,.965,.455),.037,0x7460D0,0x7A84C6,out=36),nose(r,(0,.915,.578),.02),scarf(r,(0,.665,.225),(.122,.115),'Neck1',34,.95)]);return save('pet_fawn',r,m,clips(g,s,r,STAG,.19),1.3)
def owl():
    r0=mkrig(dict(Body=(None,(0,.26,0)),Head=('Body',(0,.40,.02)),WingL=('Body',(.15,.34,-.01)),WingR=('Body',(-.15,.34,-.01)),TipL=('WingL',(.36,.36,-.02)),TipR=('WingR',(-.36,.36,-.02)),TailF=('Body',(0,.17,-.14)),LegL=('Body',(.07,.12,.02)),LegR=('Body',(-.07,.12,.02))));r=hinge(r0,True,Maw=('Head',(0,.448,.165)))
    c=0x55508C;d=0x37335F;l=0xF0E4CC;l2=0xCDB996;am=0xFFC246
    b=sculpt(r,[ell((0,.27,.0),(.175,.19,.165),c,'Body',k=.05),ell((0,.25,.05),(.14,.155,.13),l,'Body',k=.03,bias=.004),ell((0,.47,.03),(.19,.155,.155),c,'Head',k=.05),ell((.075,.475,.125),(.092,.09,.06),l,'Head',k=.02,bias=.004),ell((-.075,.475,.125),(.092,.09,.06),l,'Head',k=.02,bias=.004),ell((0,.555,.10),(.03,.06,.07),d,'Head',k=.03,bias=.006)]+[cone((s*.11,.56,.05),(s*.20,.70,.02),.055,.006,d,'Head',k=.03,flat=(1,1,.6)) for s in(-1,1)],.0165,1100,noise=.0015,nf=30,crease=40)
    o=[b,pelt(r,b,.080,.34,.10,.50,COOL,calm=0.,piece=clump_,short={'Head':.8},ok=lambda q,b_,u:u[1]>-.75 and not(b_=='Head' and (q[2]>.10 or q[1]>.585 and abs(q[0])>.10)) and not(b_=='Body' and (q[1]>.335 or q[2]>.09)),k=(.58,.98,1.22),under=.80,flow=lambda b_,q,u:V(q[0]*4,-.5,-1.) if b_=='Head' else V(q[0]*.5,-.9,-.55))]
    for i,(x,y) in enumerate(((-.06,.30),(.0,.31),(.06,.30),(-.09,.245),(-.03,.245),(.03,.245),(.09,.245),(-.06,.19),(0,.185),(.06,.19))): z=.05+.13*np.sqrt(max(0,1-(x/.145)**2-((y-.25)/.16)**2));o.append(feather(r,(x,y+.022,z+.004),(0,-1,.05),(0,.05,1),.04,.017,[l2,l2],'Body',seg=2,prof=[.5,1,.1]))
    for s in(-1,1):
        w,t=('WingL','TipL') if s>0 else ('WingR','TipR');o.append(sculpt(r,[ell((s*.25,.35,-.0),(.13,.024,.06),c,w,k=.02),ell((s*.42,.36,-.005),(.10,.018,.045),c,t,k=.03)],.014,260,crease=40))
        for i in range(5): u=i/4;o.append(feather(r,(s*(.16+.17*u),.345,.0),(s*(.10+.25*u),0,-1),(0,1,0),.19+.03*u,.036,[c,d,l],w,seg=3,prof=[.8,1,1,.55]))
        for i in range(5): u=i/4;o.append(feather(r,(s*(.36+.13*u),.36,-.01),(s*(.4+1.3*u),0,-1+.55*u),(0,1,0),.21+.02*u,.034,[c,d,l],t,seg=3,prof=[.8,1,1,.5]))
        for j,(z,L_,W_,N_,p_) in enumerate(((.010,.085,.032,6,(d,l2)),(.036,.055,.028,7,(c,l)))):      # перья внахлёст поверх плеча
            for i in range(N_): u=(i+.5*j)/(N_-.5);x=.16+.33*u;far=x>.36;o.append(feather(r,(s*x,(.36 if far else .35)+(.018 if far else .024)*np.sqrt(max(.05,1-(z/.06)**2))+.003+.003*j,z*(1-.4*u*u)),(s*(.15+.5*u*u),-.08*j,-1),(0,1,0),L_*(1-.25*u),W_,[p_[0],p_[0],p_[1]],t if far else w,seg=2,prof=[.7,1,.25],one=True))
        for k in(-.03,0,.03): o.append(rod(r,[V(s*.07+k*.5,.11,.04),V(s*.07+k,.055,.075),V(s*.07+k,.035,.06)],[.018,.014,.002],0xE9A53A,'LegL' if s>0 else 'LegR',5))
    o.append(kideyes(r,o[0],(.078,.485,.17),.057,am,0x6660A0,bag=0xE6D8BC,open_=47,under=17,out=16,up=2,sink=.30,glow=.62,pupil=(27,30)))
    o+=[rod(r,[V(0,.475,.165),V(0,.455,.215),V(0,.415,.215)],[.028,.022,.002],0xF2A93B,'Head',6,crease=30),rod(r,[V(0,.446,.165),V(0,.436,.197),V(0,.420,.207)],[.021,.015,.002],0xB8741E,'Maw',6,crease=30),rod(r,[V(0,.452,.165),V(0,.446,.195)],[.014,.004],0xD85A66,'Maw',5,sy=.4)]
    for i in range(5): a=(i-2)*.34;o.append(feather(r,(0,.19,-.12),(np.sin(a),-.25,-np.cos(a)),(0,1,-.2),.20,.04,[c,d,l],'TailF',seg=3,prof=[.6,1,1,.6]))
    o.append(scarf(r,(0,.365,.02),(.145,.135),'Body',6,.95));m=M.join(o);I0=R.identity()
    def fly(u,k=1.,lean=0):
        a=c_(u);f=38*a*k;t=30*c_(u-.16)*k;return (0,-.045*c_(u-.02)*k,0),dict(Body=EU(lean+2*s_(u)),Head=EU(-lean*.8-2*s_(u)),WingL=EU(0,0,f+8),WingR=EU(0,0,-f-8),TipL=EU(0,0,t),TipR=EU(0,0,-t),TailF=EU(8*s_(u)-lean*.3),LegL=EU(24+lean),LegR=EU(24+lean))
    def idle(u):
        p,q=fly((u*5)%1,.8);q['Head']=EU(4*s_(u),26*(sm(u,.1,.2)-sm(u,.4,.5))-26*(sm(u,.55,.65)-sm(u,.85,.95)),14*(sm(u,.1,.25)-sm(u,.4,.5)));return p,q
    def att(u):
        w=sm(u,0,.30)*(1-sm(u,.36,.48));h=sm(u,.34,.46)*(1-sm(u,.62,1));return (0,.10*w-.40*h,-.14*w+.46*h),dict(Body=EU(-30*w-20*h),Head=EU(20*w+10*h),WingL=EU(0,-24*h,58*w+34*h),WingR=EU(0,24*h,-58*w-34*h),TipL=EU(0,0,20*w-10*h),TipR=EU(0,0,-20*w+10*h),LegL=EU(-60*h),LegR=EU(-60*h),TailF=EU(-24*h))
    def hit(u): k=np.exp(-u*3)*np.sin(min(1,u*6)*np.pi/2);return (0,-.06*k,-.12*k),dict(Body=EU(-22*k,0,14*k),Head=EU(-10*k),WingL=EU(0,0,50*k*c_(3*u)),WingR=EU(0,0,-50*k*c_(3*u)))
    def death(u): k=sm(u,0,.5);return (0,-.10*k,-.1*k),dict(Body=EU(-70*k),Head=EU(20*k),WingL=EU(0,0,-30*k),WingR=EU(0,0,30*k),LegL=EU(-30*k),LegR=EU(-30*k))
    C=dict(Idle=author(r0,2.4,idle,True),Walk=author(r0,.42,lambda u:fly(u,1.,16),True,0,.9),Run=author(r0,.34,lambda u:fly(u,1.15,30),True,0,1.8),Attack=author(r0,.8,att,hit=.46),Hit=author(r0,.4,hit),Death=author(r0,.8,death));return save('pet_owl',r,m,C,.75)
def fire():
    d=dict(Body=(None,(0,.34,0)),Neck1=('Body',(0,.42,.13)),Head=('Neck1',(0,.58,.21)),TailA=('Body',(0,.33,-.18)),TailB=('TailA',(0,.31,-.44)),TailC=('TailB',(0,.28,-.72)),LegL=('Body',(.05,.24,-.02)),LegR=('Body',(-.05,.24,-.02)))
    for s,b in((1,'L'),(-1,'R')): d['Wing'+b]=('Body',(s*.10,.41,.03));d['Mid'+b]=('Wing'+b,(s*.34,.43,.03));d['Tip'+b]=('Mid'+b,(s*.60,.43,-.01))
    r0=mkrig(d);r=hinge(r0,True,Maw=('Head',(0,.592,.285)));re=0xD8331A;o1=0xFF7A1E;y=0xFFC63A;w=0xFFF2B8;dk=0x9E1F14
    o=[sculpt(r,[ell((0,.35,.0),(.12,.12,.20),re,'Body',k=.05),ell((0,.33,.10),(.10,.10,.10),o1,'Body',k=.04),cone((0,.40,.14),(0,.56,.205),.085,.058,re,'Neck1',k=.05),ell((0,.61,.23),(.075,.072,.085),re,'Head',k=.03),ell((0,.59,.27),(.055,.045,.05),o1,'Head',k=.02,bias=.003),cone((0,.32,-.15),(0,.32,-.28),.085,.03,o1,'TailA',k=.04)],.0155,1300,noise=.001,nf=30,crease=40),rod(r,[V(0,.607,.285),V(0,.600,.345),V(0,.562,.368)],[.028,.020,.002],0xFFD76A,'Head',6,crease=30),rod(r,[V(0,.584,.285),V(0,.577,.322),V(0,.566,.343)],[.020,.014,.002],0xE09A2E,'Maw',6,crease=30),rod(r,[V(0,.592,.285),V(0,.588,.325)],[.013,.004],0xC83A2A,'Maw',5,sy=.4)]
    o.append(kideyes(r,o[0],(.050,.632,.272),.026,0xFFA02A,0xE0402A,out=36,glow=.3,pupil=(27,30)))
    for i,(x,L) in enumerate(((-.03,.17),(0,.23),(.03,.17))): o.append(feather(r,(x*.6,.665,.20),(x*3,1,-.55),(0,.4,1),L,.022,[o1,y,w],'Head',em=[.3,.6,1],prof=[.35,.45,.5,1.25,.2],bend=-.25))
    # грудка: чешуйки из перьев
    for i in range(14): a=(i%5-2)*.42;q=i//5;o.append(feather(r,(.085*np.sin(a),.43-.055*q,.10+.095*np.cos(a)-.01*q),(.2*np.sin(a),-1,.12),(np.sin(a),.1,np.cos(a)),.085,.03,[re,o1,y],'Neck1' if q==0 else 'Body',em=[0,.1,.35],seg=3,prof=[.6,1,.9,.3]))
    for s,b in((1,'L'),(-1,'R')):
        W,Mi,T='Wing'+b,'Mid'+b,'Tip'+b;o.append(sculpt(r,[cone((s*.08,.41,.03),(s*.34,.43,.045),.055,.04,re,W,k=.03,flat=(1,.6,1)),cone((s*.34,.43,.045),(s*.60,.43,.0),.04,.022,re,Mi,k=.02,flat=(1,.6,1)),cone((s*.60,.43,.0),(s*.74,.43,-.05),.022,.008,o1,T,k=.02,flat=(1,.6,1))],.016,260,crease=40))
        for row,(L0,w0,c3,dy,em_) in enumerate(((.33,.050,[re,o1,y,w],0,[0,.15,.5,.9]),(.19,.046,[dk,re,o1],.012,[0,0,.2]))):
            for i in range(4): u=i/3;o.append(feather(r,(s*(.10+.22*u),.415+dy,.02),(s*(.08+.12*u),-.02,-1),(0,1,0),L0,w0,c3,W,em=em_,prof=[.7,1,1,.85,.1]))
            for i in range(4): u=i/3;o.append(feather(r,(s*(.37+.22*u),.43+dy,.015-.02*u),(s*(.22+.30*u),0,-1),(0,1,0),L0*(1.06+.05*u),w0,c3,Mi,em=em_,prof=[.7,1,1,.85,.1]))
            for i in range(4 if row==0 else 2): u=i/3;o.append(feather(r,(s*(.62+.10*u),.43+dy,-.02-.03*u),(s*(.55+1.5*u),0,-1+.55*u),(0,1,0),L0*(1.1-.08*u),w0*.85,c3,T,em=em_,prof=[.7,1,1,.8,.05]))
    # хвост: три длинных пера с «глазками», как у жар-птицы в сказках
    for k,(x,L) in enumerate(((-.07,1.),(.07,1.),(0,1.18),(-.13,.8),(.13,.8))):
        pts=[V(x*.4,.33,-.20),V(x,.31,-.44),V(x*1.7,.28,-.72)];
        for a,b_,bn,ww in((pts[0],pts[1],'TailA',.022),(pts[1],pts[2],'TailB',.024)): dd=b_-a;o.append(feather(r,a,dd,(0,1,0),np.linalg.norm(dd)*1.05,ww,[re,o1],bn,em=.15,seg=2,prof=[.9,1,.9]))
        e=pts[2];dv=V(x*1.4,-.06,-1);dv/=np.linalg.norm(dv);o.append(feather(r,e,dv,(0,1,0),.30*L,.075,[o1,y,o1,re],'TailC',em=[.3,.8,.5,.2],seg=5,prof=[.35,.9,1.1,.8,.05]));o.append(feather(r,e+dv*.08*L+V(0,.012,0),dv,(0,1,0),.13*L,.034,[w,0x3BC8E8,w],'TailC',em=[1,.8,1],seg=4,prof=[.2,1,1,.1]))
    for s in(-1,1): o.append(rod(r,[V(s*.05,.26,-.02),V(s*.055,.19,-.06),V(s*.055,.18,-.10)],[.028,.014,.004],0xFFC24A,'LegL' if s>0 else 'LegR',5))
    o.append(scarf(r,(0,.455,.155),(.082,.08),'Neck1',38,.7,tail=False));m=M.join(o)
    def fly(u,k=1.,lean=0):
        f=lambda q,a:a*c_(u-q)*k;rot=dict(Body=EU(lean+3*s_(u)),Neck1=EU(-lean*.5-3*s_(u)),Head=EU(-lean*.4),TailA=EU(-lean*.6+7*s_(u-.1)),TailB=EU(8*s_(u-.25)),TailC=EU(9*s_(u-.4)),LegL=EU(30),LegR=EU(30))
        for s,b in((1,'L'),(-1,'R')): rot['Wing'+b]=EU(0,0,s*(f(0,34)+12));rot['Mid'+b]=EU(0,0,s*(f(.12,24)-6));rot['Tip'+b]=EU(0,0,s*(f(.24,22)))
        return (0,-.06*c_(u-.03)*k,0),rot
    def idle(u): p,q=fly((u*2)%1,.85);q['Head']=EU(4*s_(u),16*s_(u));return p,q
    def att(u):
        a=sm(u,0,.32)*(1-sm(u,.38,.5));h=sm(u,.36,.47)*(1-sm(u,.62,1));rot=dict(Body=EU(-28*a+16*h),Neck1=EU(-8*a+30*h),Head=EU(10*a-10*h),TailA=EU(24*a-20*h),TailB=EU(14*a-14*h),TailC=EU(10*a-12*h),LegL=EU(-30*h),LegR=EU(-30*h))
        for s,b in((1,'L'),(-1,'R')): rot['Wing'+b]=EU(0,s*-26*h,s*(62*a-26*h));rot['Mid'+b]=EU(0,0,s*(18*a-14*h));rot['Tip'+b]=EU(0,0,s*(14*a-16*h))
        return (0,.12*a-.22*h,-.12*a+.34*h),rot
    def hit(u): k=np.exp(-u*3)*np.sin(min(1,u*6)*np.pi/2);return (0,-.05*k,-.12*k),dict(Body=EU(-20*k,0,12*k),WingL=EU(0,0,44*k*c_(2*u)),WingR=EU(0,0,-44*k*c_(2*u)))
    def death(u): k=sm(u,0,.5);return (0,-.14*k,0),dict(Body=EU(20*k),Neck1=EU(40*k),WingL=EU(0,0,-34*k),WingR=EU(0,0,34*k),TailA=EU(-20*k))
    C=dict(Idle=author(r0,2.2,idle,True),Walk=author(r0,.72,lambda u:fly(u,1.,10),True,0,1.5),Run=author(r0,.56,lambda u:fly(u,1.1,22),True,0,2.8),Attack=author(r0,.85,att,hit=.47),Hit=author(r0,.4,hit),Death=author(r0,.8,death));return save('pet_fire',r,m,C,.9)
def stone():
    """каменный малыш: валуны со стёртыми сколами, голова одним куском, как у голема (giants.py), светящееся сердечко, травка на макушке"""
    import giants as G;from hewn import pebble,hew,join,skin,horn
    tone=lambda c:tuple(int(sum(int(np.clip(x*k+d,0,1)*255)<<q for x,q in zip(hexc(c),(16,8,0)))) for k,d in((.80,0),(1.26,.02),(1.60,.06)))
    H,S=MS.load();r=MS.hum(H,.60,.50,.62,.95,2.1,1.9,1,.06);h=r.pos[r.i('Head')]+V(0,.13,.02);r=hinge(r,True,Maw=('Head',h+V(0,-.085,.02)));p=lambda n:r.pos[r.i(n)];g1=0x9A9087;g2=0x7C736B;g3=0xB4A99D;L=0xFFB03A;ms=0x7FA64C;o=[]
    def rc(c,z,col,b,sd,rot=None,n=200,cuts=9):
        c=V(*c);z=V(*z);cell=float(np.clip(z.min()*.20,.007,.016));Q=z*1.12;f=pebble(c,z*1.05,sd,rot,3.0,cuts,(.76,.93),.10*z.min());o.append(skin(r,f,c-Q-cell*2,c+Q+cell*2,cell,n,tone(col),b,sd,mott=.35,edge=.8));return o[-1]
    b=p('Torso');rc(b+V(0,-.02,.0),(.19,.15,.16),g2,'Torso',3,n=420,cuts=12)
    hv=[ell(b+V(s*.026,.022,.150),(.036,.034,.022),0xFFC85A,'Torso',k=.012) for s in(-1,1)]+[ell(b+V(0,-.012,.150),(.034,.040,.020),L,'Torso',k=.016)];m=sculpt(r,hv,.0085,220,crease=70);m.em[:]=1;o.append(m)
    F=[pebble(h+V(0,.03,0),V(.262,.200,.220),9,None,3.2,12,(.80,.94),.02),pebble(h+V(0,.108,.150),V(.205,.040,.090),10,E(8,0,0),2.8,7,(.85,.95),.014),pebble(h+V(0,-.040,.155),V(.105,.036,.068),15,None,2.6,5,(.86,.95),.01)]+[pebble(h+V(s*.165,-.030,.130),V(.062,.050,.070),20+s,None,2.4,4,(.88,.96),.012) for s in(-1,1)]
    skull=skin(r,join(F,.024),h+V(-.32,-.20,-.26),h+V(.32,.27,.30),.0165,1200,tone(g1),'Head',9,mott=.35,edge=.8);o.append(skull)
    o.append(sculpt(r,[ell(h+V(0,-.090,.055),(.150,.045,.125),0x5A2A16,'Head',k=.01)],.02,90,crease=70));m=sculpt(r,[ell(h+V(0,-.108,.12),(.088,.016,.078),0xE0703A,'Maw',k=.01)],.013,110,crease=70);m.em[:]=.5;o.append(m)
    f=pebble(h+V(0,-.150,.080),V(.212,.066,.172),11,None,3.0,8,(.84,.95),.02);o.append(skin(r,f,h+V(-.25,-.24,-.12),h+V(.25,-.06,.28),.0145,420,tone(g3),'Maw',11,mott=.3,edge=.8))
    for s in(-1,1): t=h+V(s*.066,-.100,.208);o.append(horn(r,[t-V(0,.012,0),t+V(0,.014,.003),t+V(0,.036,.002)],[.022,.020,.006],[0xC8BCA6,0xF0E8DA,0xFFFCF2],'Maw',9,3,.0))
    o.append(kideyes(r,skull,(.098,.025,.20)+h,.058,0xFFB03A,0xA79C90,out=16,up=2,glow=.55,sink=.38,pupil=(27,31)))
    Q=[]
    for i in range(16): a=i*2.4;ra=.030+.175*np.sqrt(i/16);Q.append(ell(h+V(np.cos(a)*ra*1.12,.206-1.7*ra*ra,np.sin(a)*ra-.02),(.058,.040,.054),ms if i%3 else 0xA3C860,'Head',k=.022))
    o.append(sculpt(r,Q,.0115,1000,noise=.006,nf=22.,seed=5,crease=80))
    t=h+V(.0,.225,-.02);o.append(rod(r,[t,t+V(.01,.08,0),t+V(-.005,.15,.01)],[.014,.011,.007],0x5C8A3A,'Head',7))
    for s,Lf in((1,.18),(-1,.15)): o.append(feather(r,t+V(-.005,.145,.01),(s*1,.45,.1),(0,1,.25),Lf,.055,[0x5E9A38,0x86C850,0xB8EA78],'Head',seg=8,prof=[.12,.55,.9,1,.95,.72,.40,.02],bend=-.3))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);rc(a+V(s*.02,.0,0),(.085,.08,.085),g3,'Shoulder'+sd,14+s);rc((a+e)/2+V(s*.02,0,0),(.07,.05,.055),g2,'UpperArm'+sd,17+s,n=130);rc((e+w)/2+V(s*.03,0,0),(.10,.075,.08),g1,'LowerArm'+sd,20+s);rc(w+V(s*.06,-.005,0),(.075,.07,.08),g3,'Wrist'+sd,23+s)
        u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd);rc((u+l)/2+V(0,.01,0),(.075,.085,.08),g2,'UpperLeg'+sd,30+s,n=150);rc((l+f)/2+V(0,.0,0),(.08,.08,.085),g1,'LowerLeg'+sd,33+s,n=170);rc(f+V(0,.02,.03),(.088,.044,.112),g3,'Foot'+sd,36+s,n=190)
    o.append(scarf(r,(0,b[1]+.145,b[2]+.0),(.165,.145),'Chest',4,1.0));m=M.join(o);return MS.hsave('pet_stone',r,m,1.05,.5)
if __name__=='__main__':
    L=sys.argv[1:] or ['cub','stone','pup','fawn','owl','fire']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(globals()[n]) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
