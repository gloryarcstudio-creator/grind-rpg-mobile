from maw import hinge,orb,fangs,gape,gaze
from fiend import *
"""Знойные пески: верблюд, скорпионы, кактусник, джинн, страж гробницы, пальмы, кактусы, колючие лианы и песчаник."""
from own import *
from ruff import sleek,fleece,LEGS
from fur import pelt,crest,curls,bones,WARM,COOL,EVEN
import monsters as MS
from monsters import hum,rock,hsave,reshape,cracks,prune,inflate,belt,cape,skirt,blade,hand,loftbox,crystal,HD,SK,springs,headscale,hrig
from make_heroes import load,hat,under,scalp,save_hero
from hero_defs import held
from dress import tress,beardy,ruff,brush,relief,LOW,robe
import props as PR,garb,coifs,body,tailor as TL
from props import S as St,RG,hx,mush,trimesh
from pets import feather
from roofs import cloth,fringe,patch,wedge
B='Body';GOLD=0xE8B23A
def scale_all(r,m,C,k):
    r.pos=r.pos*k;m.v=m.v*k
    for c in C.values(): c['p']=c['p']*k;c['stride']*=k
    return r,m,C
# ---------- звери ----------
def camel():
    g,s,p=beast('stag');r=hinge(quad(s,.5,[(1.22,-.56),(1.26,-.20),(1.24,.15),(1.20,.42)],[(1.14,.60),(1.22,.82),(1.52,.96),(1.80,1.02)],(.19,.98,.40),(.19,1.02,-.50),foot=.07),True,Maw=('Head',V(0,1.785,1.14)));c=0xD2A25F;d=0x9A6A38;l=0xEBCB93
    ps=[ell((0,1.16,-.42),(.27,.31,.36),c,'Back',k=.12),ell((0,1.18,-.02),(.29,.32,.42),c,'Torso',k=.13),ell((0,1.18,.34),(.26,.33,.28),c,'Torso2',k=.12),ell((0,.98,.0),(.21,.16,.44),l,'Torso',k=.07),ell((0,1.55,-.08),(.17,.27,.25),c,'Torso',k=.12),ell((0,1.74,-.10),(.10,.13,.14),d,'Torso',k=.08),
        cone((0,1.12,.52),(0,1.16,.86),.19,.13,c,'Neck1',k=.10),cone((0,1.16,.84),(0,1.76,1.0),.125,.095,c,'Neck3',k=.07),cone((0,1.06,.62),(0,1.20,.95),.10,.06,d,'Neck2',k=.06),ell((0,1.86,1.04),(.115,.115,.15),c,'Head',k=.05),cone((0,1.83,1.12),(0,1.76,1.36),.092,.075,l,'Head',k=.04),ell((0,1.95,.98),(.10,.07,.11),d,'Head',k=.05),ell((0,1.76,1.40),(.06,.05,.04),0x8C5E3C,'Head',k=.02),cone((0,1.25,-.74),(0,.86,-.84),.03,.018,c,'Back',k=.03),ell((0,.80,-.85),(.045,.09,.045),d,'Back',k=.02)]
    for sg in(-1,1): ps+=[cone((sg*.09,1.93,.98),(sg*.19,2.01,.92),.038,.012,c,'Head',k=.02,flat=(1,1,.6))]
    ps+=legs(r,(.12,.075,.052,.085),(.165,.10,.06,.052,.085),c,0x6B4527,d,.045)
    cl=[]     # попона с кистями
    a=np.linspace(-1.35,1.35,13);rows=[]
    for z,e in((-.40,.0),(-.36,.02),(.0,.03),(.22,.02),(.26,.0)):
        hump=.27*np.exp(-((z+.08)/.27)**2);rows.append(np.c_[np.sin(a)*(.335+e*.5),1.14+np.cos(a)*(.335+e+hump*np.clip(np.cos(a),0,1)**3),np.full(13,z)])
    v=np.array(rows).reshape(-1,3);f=[];fc=[]
    for i in range(4):
        for j in range(12):
            q=i*13+j;f+=[[q,q+1,q+14],[q,q+14,q+13]];fc+=[hexc(GOLD if i in(0,3) or j in(0,11) else 0xB43A34 if (j//2)%2 else 0x2E8C8A)]*2
    f=np.array(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=v[f].mean(1)-V(0,1.1,0);bad=(n*o).sum(1)<0;f[bad]=f[bad][:,::-1];w=np.zeros((len(v),len(r.names)));t=np.clip((v[:,2]+.4)/.66,0,1);w[:,r.i('Torso')]=1-t*.5;w[:,r.i('Torso2')]=t*.5;k_=len(v);cl.append(M(np.vstack([v,v*V(.97,.985,1)]),np.vstack([f,f[:,::-1]+k_]),np.vstack([fc,np.array(fc)*.5]),np.vstack([w,w]),None,35))
    for sg in(-1,1):
        for z in(-.34,-.12,.10): e=V(sg*.345,1.225,z);cl.append(rod(r,[e,e+V(sg*.01,-.05,0),e+V(sg*.015,-.13,0)],[.012,.026,.018],[GOLD,0xE06A2C],'Torso',5))
    band=[rod(r,[V(np.cos(q)*.105,1.80+.03*np.sin(q),1.19+.0*q)+V(0,np.sin(q)*.095,0) for q in np.linspace(0,2*np.pi,9)],[.012]*9,0xB43A34,'Head',4)]
    b=sculpt(r,ps,.034,1700,noise=.006,nf=12)
    dry=lambda q,b_,u:not(b_=='Head' and q[2]>1.10) and not(-.46<q[2]<.30 and q[1]>1.10 and q[1]<1.62 and b_[:4] in('Back','Tors'));sleek(r,b,WARM,dry,lambda q,b_,u,c_:c_*(1-.25*np.clip((q[1]-1.62)/.2,0,1)) if b_[:4]=='Tors' else c_)
    f=fleece(r,b,.21,.056,WARM,(.62,1.,1.22),dry,neck=(1.62,.86,8),arc=.92,step=.19,back=(),belly=((.62,.78,.16),(.46,.80,.16),(.30,.80,.16)),throat=.5,tail=(3,5,.8),leg=.85,legs=LEGS[:4]+[('FrontUpper',.75,.3),('FrontUpper',.45,.3)])
    t_=trimesh.Trimesh(b.v,b.f,process=False);ln=[]       # грива растёт прямо из загривка: место на шкуре берётся лучом изнутри шеи
    for u in np.linspace(.06,1.,10):
        q,d_=V(0,1.20,.84)*(1-u)+V(0,1.80,1.01)*u,V(0,.35,-1)/np.linalg.norm([.35,1]);h_,_,_=t_.ray.intersects_location([q],[d_]);ln.append((h_[((h_-q)@d_).argmin()],('Neck3','Head')[int(u>.9)],(0,.55,-1)))
    h=crest(r,ln,.21,.20,.45,[d,0x7E5430],(-.04,0,.04),WARM);tp=crest(r,[((x,1.80,-.10+z),'Torso',(x*6,1,z*5-.3)) for x in(-.05,0,.05) for z in(-.07,0,.07)],.22,.20,.5,[d,0x7E5430],(0,),WARM);bd=crest(r,[((x,1.12-.02*abs(x),.66+.07*j),'Neck1',(x*3,-1,-.25)) for x in(-.05,0,.05) for j in range(4)],.20,.20,.3,[d,0x7E5430],(0,),WARM,up=(0,-.2,1))
    from scipy.spatial import cKDTree
    near=cKDTree(b.v)       # грива держится за ту шкуру, что под ней: иначе она отстаёт, когда верблюд опускает голову
    for q in(h,bd): q.w=np.repeat(b.w[near.query(q.v[::4])[1]],4,0)
    m=M.join([gape(r,b,(1.785,1.14),-.24,fur=f,teeth=((.93,.020,.012),),low=((.93,.020,.012),(.72,.014,.010)),line=.005),h,tp,bd,cl,band,gaze(r,b,(.105,1.895,1.10),.040,0x5A3018,out=54,sink=.5,lid=d,frown=-10,open_=30,pupil=(28,18))]);return save('camel',r,m,clips(g,s,r,STAG,.33),2.1)
# ---------- скорпионы ----------
TP=[(0,.42,-.44),(0,.60,-.74),(0,.92,-.94),(0,1.26,-.92),(0,1.50,-.68)] # суставы хвоста скорпиона
def scorp(n,body,k=1.,boss=False,height=1.):
    """скелет и движения скорпиона и Царя, тело(скелет) -> части строит sting.py"""
    L=[('.L',1),('.R',-1)];d={'Body':(None,(0,.34,0)),'Head':('Body',(0,.36,.34))};d.update(Maw=('Head',(0,.335,.455)))
    if boss: d.update(Lids=('Head',(0,.445,.545)))
    for i,q in enumerate(TP): d[f'Tail{i}']=('Body' if i==0 else f'Tail{i-1}',q)
    for sd,s in L:
        d['Arm'+sd]=('Body',(s*.20,.33,.34));d['Fore'+sd]=('Arm'+sd,(s*.52,.36,.56));d['Pinch'+sd]=('Fore'+sd,(s*.50,.38,.96))
        for i,z in enumerate((.24,.06,-.12,-.30)): d[f'Up{i}{sd}']=('Body',(s*.24,.32,z));d[f'Lo{i}{sd}']=(f'Up{i}{sd}',(s*.60,.52,z+(.16,.05,-.08,-.20)[i]))
    r=mkrig(d);o=body(r)
    m=M.join(o);Zr=lambda s,x:EU(0,0,s*x)
    tail=lambda f:{f'Tail{i}':EU(f(i)) for i in range(5)}
    def gait(u,q=1.):
        rot=dict(Body=EU(1.5*s_(2*u),0,1.5*s_(u)*q),Head=EU(2*s_(2*u)));rot.update({f'Tail{i}':EU(3*s_(2*u-.12*i),0,5*s_(u-.12*i)) for i in range(5)})
        for sd,s in L:
            rot['Arm'+sd]=EU(4*s_(2*u+.2*s),s*4*s_(u));rot['Pinch'+sd]=EU(0,s*8*max(0,s_(u*2)))
            for i in range(4): ph=u+(.5 if (i+(s>0))%2 else 0);lf=max(0,c_(ph));rot[f'Up{i}{sd}']=EU(0,-s*22*s_(ph)*q,s*22*lf*q);rot[f'Lo{i}{sd}']=Zr(s,-16*lf*q)
        return (0,.014*abs(s_(u*2)),0),rot
    def idle(u):
        rot=dict(Head=EU(2*s_(u),4*s_(u)));rot.update({f'Tail{i}':EU(2.5*s_(u-.1*i),0,4*s_(u-.15*i)) for i in range(5)})
        for sd,s in L: ck=max(0,s_(3*u+.25*(s>0)))**4*(u>.5);rot['Arm'+sd]=EU(3*s_(u),s*3*s_(u));rot['Pinch'+sd]=EU(0,s*(6+16*ck))
        for sd,s in L:
            for i in range(4): rot[f'Lo{i}{sd}']=Zr(s,-2*s_(u))
        return (0,.012*s_(u),0),rot
    def att(u):     # клешни раскрываются, хвост бьёт через голову
        w=sm(u,0,.30)*(1-sm(u,.36,.47));h=sm(u,.35,.45)*(1-sm(u,.58,.96));rot=dict(Body=EU(-10*w+9*h),Head=EU(6*w-8*h));tb=(-10,-14,-12,-8,-6);th=(54,18,5,-7,-20)
        for i in range(5): rot[f'Tail{i}']=EU(tb[i]*w+th[i]*h)
        for sd,s in L: rot['Arm'+sd]=EU(-14*w+4*h,s*(26*w-16*h));rot['Fore'+sd]=EU(-10*w,s*(14*w-22*h));rot['Pinch'+sd]=EU(0,s*(-4+34*w-8*h));rot['Up0'+sd]=EU(0,-s*(10*w-12*h),s*8*w)
        return (0,.03*w,-.12*w+.26*h),rot
    def slam(u):     # приседает, вскидывает хвост и вонзает его в землю
        w=sm(u,.05,.40)*(1-sm(u,.60,.66));h=sm(u,.59,.655)*(1-sm(u,.78,.98));sh=s_(u*14)*w*(u>.4);rot=dict(Body=EU(-22*w+13*h,0,1.2*sh),Head=EU(10*w-10*h));tb=(-14,-22,-22,-16,-20);th=(59,23,5,-2,-15)
        for i in range(5): rot[f'Tail{i}']=EU(tb[i]*w+th[i]*h+1.5*sh)
        for sd,s in L:
            rot['Arm'+sd]=EU(-34*w+8*h,s*(30*w+8*h));rot['Fore'+sd]=EU(-20*w,s*(10*w));rot['Pinch'+sd]=EU(0,s*(-2+36*w+20*h))
            for i in range(2): rot[f'Up{i}{sd}']=EU(0,0,s*(18*w-6*h)*(1-.5*i))
        return (0,.06*w-.05*h,-.16*w+.24*h),rot
    def hit(u):
        q=np.exp(-u*3.5)*np.sin(min(1,u*7)*np.pi/2);rot=dict(Body=EU(-7*q,7*q),Head=EU(10*q));rot.update(tail(lambda i:-8*q));rot.update({'Arm'+sd:EU(-16*q,s*18*q) for sd,s in L});return (0,-.05*q,-.09*q),rot
    def death(u):
        q=sm(u,0,.5);j_=np.sin(np.pi*min(1,u*2));rot=dict(Body=EU(-10*j_,14*q,0),Head=EU(10*q));td=(-34,-40,-26,-14,-20)
        for i in range(5): rot[f'Tail{i}']=EU(td[i]*sm(u,.10+.05*i,.7),0,8*q)
        for sd,s in L:
            rot['Arm'+sd]=EU(-20*j_+6*q,s*(30*j_-24*q));rot['Pinch'+sd]=EU(0,s*20*j_)
            for i in range(4): tw=8*s_(u*4+i*.3)*(1-u)*q;rot[f'Up{i}{sd}']=Zr(s,30*q+tw);rot[f'Lo{i}{sd}']=Zr(s,-52*q-tw)
        return (0,-.21*q+.16*j_,-.05*q),rot
    C=dict(Idle=author(r,2.4,idle,True),Walk=author(r,.62,lambda u:gait(u,.8),True,0,.80),Run=author(r,.42,lambda u:gait(u,1.1),True,0,1.9),Attack=author(r,.95,att,hit=.45),Hit=author(r,.4,hit),Death=author(r,1.1,death))
    if boss:
        C['Slam']=author(r,2.0,slam,hit=.65)
        def roar(u):     # клешни вверх, хвост дрожит
            w=sm(u,0,.30)*(1-sm(u,.80,1));sh=s_(u*9)*w*(u>.3);rot=dict(Body=EU(-20*w,0,2*sh),Head=EU(14*w));tb=(-8,-16,-18,-12,-10)
            for i in range(5): rot[f'Tail{i}']=EU(tb[i]*w,0,7*sh*(i+1)/3)
            for sd,s in L:
                ck=max(0,s_(u*6+.5*(s>0)))*w;rot['Arm'+sd]=EU(-46*w,s*26*w);rot['Fore'+sd]=EU(-24*w,s*8*w);rot['Pinch'+sd]=EU(0,s*(-2+34*ck))
                for i in range(2): rot[f'Up{i}{sd}']=EU(0,0,s*14*w*(1-.5*i))
            return (0,.08*w,-.10*w),rot
        def dive(u):     # роет клешнями и уходит головой вниз
            w=sm(u,0,.25);d=sm(u,.30,1);dg=s_(u*7)*w;rot=dict(Body=EU(16*w+20*d,0,3*dg),Head=EU(8*w))
            for i in range(5): rot[f'Tail{i}']=EU((10,6,-4,-10,-14)[i]*w+8*d,0,4*dg)
            for sd,s in L:
                rot['Arm'+sd]=EU(26*w+18*dg*s,s*10*w);rot['Fore'+sd]=EU(14*w-10*dg*s);rot['Pinch'+sd]=EU(0,s*14*w)
                for i in range(4): rot[f'Up{i}{sd}']=EU(0,-s*14*s_(u*7+i*.5)*w,s*10*w)
            return (0,.05*w-1.05*d,.12*w+.20*d),rot
        def emerge(u):   # вылетает из песка, клешни и хвост вверх
            o_=1-sm(u,0,.22);k=sm(u,.05,.22)*(1-sm(u,.42,.80));rot=dict(Body=EU(-34*k-20*o_),Head=EU(10*k));tb=(-10,-20,-20,-14,-12)
            for i in range(5): rot[f'Tail{i}']=EU(tb[i]*k)
            for sd,s in L: rot['Arm'+sd]=EU(-40*k,s*30*k);rot['Fore'+sd]=EU(-22*k);rot['Pinch'+sd]=EU(0,s*30*k)
            return (0,-1.0*o_+.40*k,.05*k),rot
        C['Roar']=author(r,1.7,roar,hit=.32);C['Dive']=author(r,.85,dive,hit=.98);C['Emerge']=author(r,1.0,emerge,hit=.12)
    scale_all(r,m,C,k);return save(n,r,m,C,height)
# ---------- кактусник ----------
def cactusman(body,height=1.5):
    """скелет и движения кактусника, тело(скелет) -> части строит sting.py"""
    L=[('.L',1),('.R',-1)];d=dict(Body=(None,(0,.36,0)),Head=('Body',(0,.86,0)))
    for sd,s in L: d['Arm'+sd]=('Head',(s*.26,.84,0));d['Fore'+sd]=('Arm'+sd,(s*.56,.80,.02));d['Leg'+sd]=('Body',(s*.13,.32,0))
    r0=mkrig(d);r=hinge(r0,True,Maw=('Head',(0,.905,.140)));m=M.join(body(r))
    def walk(u,k=1.):
        a=s_(u)*30*k;return (0,.03*abs(c_(u))*k,0),dict({'Leg.L':EU(a),'Leg.R':EU(-a)},Body=EU(3*k,6*s_(u)*k,9*s_(u)*k),Head=EU(3*k,0,-7*s_(u)*k),**{'Arm.L':EU(-14*s_(u)*k,0,6*c_(2*u)),'Arm.R':EU(14*s_(u)*k,0,-6*c_(2*u))})
    def idle(u): return (0,.008*s_(u),0),dict(Body=EU(0,0,2*s_(u)),Head=EU(2*s_(u),5*s_(u),2*s_(u+.2)),**{'Arm.L':EU(0,0,4*s_(u)),'Arm.R':EU(0,0,-4*s_(u)),'Fore.L':EU(0,0,-5*s_(u+.1)),'Fore.R':EU(0,0,5*s_(u+.1))})
    def att(u):     # сжимается и выбрасывает иглы
        w=sm(u,0,.34)*(1-sm(u,.38,.46));h=sm(u,.37,.45)*(1-sm(u,.60,.96));sh=s_(u*12)*w*.6;return (0,-.05*w+.07*h,-.06*w+.05*h),dict(Body=EU(-9*w+8*h,0,2*sh),Head=EU(-20*w+20*h,3*sh),**{'Arm.L':EU(0,-24*w+20*h,-34*w+26*h),'Arm.R':EU(0,24*w-20*h,34*w-26*h),'Fore.L':EU(0,0,30*w-30*h),'Fore.R':EU(0,0,-30*w+30*h),'Leg.L':EU(9*w-8*h),'Leg.R':EU(9*w-8*h)})
    def hit(u): k=np.exp(-u*3.5)*np.sin(min(1,u*7)*np.pi/2);return (0,0,-.08*k),dict(Body=EU(-14*k,0,7*k),Head=EU(-16*k,12*k),**{'Arm.L':EU(0,0,34*k),'Arm.R':EU(0,0,-34*k)})
    def death(u): k=sm(u,.05,.55);j=np.sin(np.pi*min(1,u*1.9));return (0,-.12*k+.10*j,-.35*k),dict(Body=EU(-88*k,10*k),Head=EU(-8*k+10*j),**{'Arm.L':EU(0,0,40*j-14*k),'Arm.R':EU(0,0,-40*j+14*k),'Leg.L':EU(-16*k),'Leg.R':EU(10*k)})
    C=dict(Idle=author(r0,2.6,idle,True),Walk=author(r0,.72,lambda u:walk(u,.8),True,0,.62),Run=author(r0,.46,lambda u:walk(u,1.2),True,0,1.35),Attack=author(r0,1.0,att,hit=.43),Hit=author(r0,.45,hit),Death=author(r0,.95,death));return save('cactusman',r,m,C,height)
# ---------- люди пустыни ----------
def djinn(H,Sr):
    r=hum(H,1.12,1.05,1.05,1.12,1.05,1.,1,.05);sk=0x6A3F9E;sl=0x8A5CC0;sand=[0xC58F45,0xD9A657,0xE8BC6C,0xF2CE84,0xE8BC6C,0xF7DE9E,0xFFF0C0];p=lambda n:r.pos[r.i(n)];c=p('Chest');o=[]
    import brawn,gaunt
    o.append(brawn.grow(H,r,gaunt.djinn(H),1.10,1.12));h=p('Head')+V(0,.10,.015)
    r=jaw(r,h,1.,-.064,.022);e=lambda x,y,z:h+V(x,y,z);dk=0x3E2264;ps=[ell(h,(.115,.135,.125),sk,'Head',k=.03),ell(e(0,-.068,.048),(.086,.066,.080),sk,'Head',k=.035),ell(e(0,-.112,.082),(.036,.026,.030),sk,'Head',k=.02),cone(e(0,.030,.116),e(0,-.024,.150),.016,.024,sl,'Head',k=.016)]
    for s in(-1,1): ps+=[cone(h+V(s*.105,.0,0),h+V(s*.20,.06,-.03),.034,.004,sl,'Head',k=.015,flat=(1,1,.5)),cone(e(s*.098,.076,.078),e(s*.014,.044,.128),.018,.017,sk,'Head',k=.016),ell(e(s*.076,-.018,.078),(.030,.020,.032),sl,'Head',k=.02),ell(e(s*.045,.016,.134),(.029,.021,.022),dk,'Head',k=.010,sub=True)]
    fc=sculpt(r,ps,.0145,760,crease=40);o+=[gape(r,fc,(h[1]-.064,h[2]+.022),.02,teeth=((.95,.012,.009),(.80,.014,.009),(.62,.024,.009),(.46,.013,.008)),low=((.90,.011,.008),(.70,.012,.008)),lip=0x2A1636,skin=0x8A2E6A,tongue=0xD070B0,line=.004,arch=.42),gaze(r,fc,e(.045,.018,.122),.027,0xFFC93A,out=15,up=2,sink=.30,glow=.75,lid=0x5C3690,frown=16,open_=28,pupil=(11,22))]
    for s in(-1,1): o+=[rod(r,[h+V(s*.12,-.04,.0),h+V(s*.125,-.075,.0)],[.02,.02],GOLD,'Head',6),rod(r,[e(s*.014,.046,.146),e(s*.056,.066,.136),e(s*.104,.094,.088)],[.010,.013,.002],0x1E1428,'Head',4,crease=30)]
    # чалма, перо, борода
    tb=[ell(h+V(.105*np.cos(q),.115+.02*np.sin(q*2),.105*np.sin(q)),(.062,.045,.062),0xF4EAD2 if i%2 else 0xE4D3AE,'Head',EU(0,-np.degrees(q)),k=.018) for i,q in enumerate(np.linspace(0,2*np.pi,11)[:-1])]+[ell(h+V(0,.165,0),(.105,.075,.105),0xF4EAD2,'Head',k=.03),ell(h+V(0,.235,-.01),(.05,.04,.05),0xE4D3AE,'Head',k=.02)];o.append(sculpt(r,tb,.018,620,crease=48));gm=rock(r,h+V(0,.14,.165),(.028,.038,.018),0x3CF0D0,'Head',5,j=.05);gm.em[:]=1;o+=[gm,rod(r,[h+V(0,.14,.145),h+V(0,.14,.158)],[.050,.046],GOLD,'Head',8),feather(r,h+V(0,.18,.14),V(0,1,-.15),V(0,0,1),.24,.045,[0x1FA39A,0x3CD0C0,GOLD],'Head',bend=-.25)]
    o.append(sculpt(r,[cone(h+V(0,-.112,.094),h+V(0,-.270,.150),.040,.006,0x1E1428,'Maw',k=.03)],.012,150));o+=[rod(r,[h+V(s*.004,-.046,.150),h+V(s*.040,-.050,.142),h+V(s*.080,-.066,.112),h+V(s*.112,-.040,.098)],[.010,.014,.009,.001],0x1E1428,'Head',5,crease=30) for s in(-1,1)]
    for bn,q in dict(Cape1=(0,.80,-.01),Cape2=(0,.55,-.02),Cape3=(0,.26,-.06)).items(): i=r.i(bn);r.pos[i]=V(*q);r.par[i]=0 if bn=='Cape1' else r.i('Cape1' if bn=='Cape2' else 'Cape2')
    sp={'Cape1':((0,-.24,-.02),(40,6,.5,35)),'Cape2':((0,-.29,-.04),(24,5,.6,45)),'Cape3':((0,-.24,-.03),(16,4,.6,55))};return r,M.join(o),2.15,sp
def tomb(H,Sr):
    r=hum(H,1.16,.98,1.02,1.12,1.06,1.04,1,.05);a=Sr['a'];w=0xB7A47C;w2=0x96825C;w3=0x7A6646;tl=0x3CF0D0;p=lambda n:r.pos[r.i(n)]
    import brawn,gaunt
    o=[brawn.grow(H,r,gaunt.mummy(H),1.10,1.12,1.06)];h=p('Head')+V(0,.10,.015)
    r=jaw(r,h,1.,-.066,.018);fc=sculpt(r,[ell(h,(.115,.14,.125),w,'Head',k=.03),ell(h+V(0,-.072,.050),(.088,.068,.078),w2,'Head',k=.03),ell(h+V(0,.018,.118),(.086,.032,.034),0x1A1512,'Head',k=.010,sub=True)],.015,560,crease=46)
    o+=[gape(r,fc,(h[1]-.066,h[2]+.018),.0,teeth=((.92,.018,.010),(.70,.016,.010),(.46,.014,.009)),low=((.84,.016,.010),(.56,.015,.009)),lip=0x4A3A28,skin=0x3A2620,tongue=None,tooth=0xD8C89A,line=.004,arch=.42),eyes_at(r,h+V(.042,.018,.100),.026,tl,out=12,lid=w3,frown=6,open_=28,under=28,glow=.95,pupil=(10,10)),sculpt(r,[ell(h+V(0,.018,.074),(.078,.030,.030),0x1A1512,'Head',k=.004)],.012,90)]
    for y,q in((-.030,8),(.068,5),(.098,-6)): o.append(rod(r,[h+EU(0,0,q).apply(V(np.cos(t)*.112,y,np.sin(t)*.125)) for t in np.linspace(0,2*np.pi,11)],[.020]*11,w2,'Head',5,crease=24,sy=.6))
    jb=rod(r,[h+EU(0,0,-6).apply(V(np.cos(t)*.092,-.108,.030+np.sin(t)*.098)) for t in np.linspace(0,2*np.pi,11)],[.018]*11,w,'Head',5,crease=24,sy=.6);o.append(shift(r,jb,soft(h[2]+.0,h[2]+.05,jb.v[:,2])));o.append(rod(r,[h+V(.066,-.112,.092),h+V(.090,-.170,.086),h+V(.082,-.235,.100)],[.016,.013,.003],w2,'Maw',4,crease=24,sy=.5))      # хвост бинта болтается на челюсти
    # немес: полосатый платок фараона
    st=[]
    for i in range(9):
        t=i/8;q=np.pi*(-.04+1.08*t);x=np.cos(q);col=GOLD if i%2 else 0x1F6FB0
        a0=h+V(x*.128,.05+.13*np.sin(q),.045);a1=h+V(x*.15,.05+.14*np.sin(q),-.06);a2=h+V(x*.225,-.02-.02*abs(x),-.075);a3=h+V(x*.20,-.26,.02-.09*(1-abs(x)))
        st.append((a0,a1,a2,a3,col))
    for i in range(8):
        A,Bq=st[i],st[i+1];v=[];
        for k in range(4): v+=[A[k],Bq[k]]
        v=np.array(v);f=[[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,7],[4,7,6]];f+=[x[::-1] for x in f];o.append(M(v,f,np.tile(hexc(st[i][4]),(12,1))*np.r_[np.ones(6),np.full(6,.55)][:,None],wrow(r,8,'Head'),None,12))
    o.append(rod(r,[h+V(np.cos(q)*.130,.055+.125*np.sin(q),.055) for q in np.linspace(-.1,np.pi+.1,11)],[.017]*11,GOLD,'Head',5));o.append(rod(r,[h+V(0,.16,.09),h+V(0,.21,.125),h+V(0,.265,.115),h+V(0,.285,.15)],[.02,.024,.026,.006],GOLD,'Head',6,crease=20))
    # хопеш
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.1;q=lambda t,s=0:g+z*t+x*s;o.append(rod(r,[q(-.16),q(-.12),q(.10)],[.026,.018,.018],0x4A2E1E,bn,6));o.append(rod(r,[q(.08),q(.115)],[.040,.036],GOLD,bn,7));pts=[(.11,0),(.28,.0),(.40,.05),(.55,.115),(.72,.11),(.86,.02)];v=[];f=[];cl=[];N=V(0,1,0)
    for i,(t,s) in enumerate(pts): wd=(.026,.026,.045,.060,.052,.004)[i];v+=[q(t,s-wd*.6),q(t,s)+N*.013,q(t,s+wd),q(t,s)-N*.013]
    for i in range(5):
        for k in range(4): a_=i*4+k;b_=i*4+(k+1)%4;f+=[[a_,b_,b_+4],[a_,b_+4,a_+4]];cl+=[0xF7E3A8 if k in(1,2) else 0xC9973A]*2
    f+=[[0,3,2],[0,2,1],[20,21,22],[20,22,23]];cl+=[0xC9973A]*4;o.append(solid(r,np.array(v),f,cl,bn,0,8))
    # свободный конец бинта
    o.append(feather(r,p('Wrist.L')+V(.02,-.04,0),V(.1,-1,-.1),V(0,0,1),.42,.034,[w,w2,w3],'Wrist.L',seg=4,tip=.3,bend=.2));return r,M.join(o),2.2,{}
# ---------- герои ----------
def spear(rig):
    g,z,x,b=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t;o=[rod(rig,[p(-.86),p(-.80),p(.95)],[.012,.019,.018],0x7A3F24,b,9,crease=70),rod(rig,[p(-.95),p(-.89),p(-.84)],[.002,.030,.022],GOLD,b,6)]
    for a in(-.45,-.05,.12,.60): o.append(rod(rig,[p(a-.025),p(a),p(a+.025)],[.021,.026,.021],GOLD if a>.5 or a<-.4 else 0x1C5E5A,b,7))
    o.append(rod(rig,[p(.90),p(.95),p(1.0)],[.024,.046,.026],GOLD,b,7));o.append(blade(rig,p(.98),z,x,.42,.062,.018,0x2FC4B8,0xEFFFFB,b,em=.35,tip=.55))
    for s in(-1,1): o.append(blade(rig,p(.98,s*.02),z*.55+x*s*.85,z,.17,.028,.012,GOLD,0xFFE9A8,b,tip=.6))
    for k in range(4): a=k*1.57+.4;o.append(feather(rig,p(.90)+x*np.cos(a)*.02+y*np.sin(a)*.02,-z*.9+x*np.cos(a)*.35+y*np.sin(a)*.35,x*np.sin(a)-y*np.cos(a),.24,.028,[0xE8622E,0xD9482A,0x8A2A20],b,seg=3))
    return o
def yara(H,Sr):
    h=Sr['h'];t=0x159086;sk=0xB87A4E;hair=0x2A1C22;cr=0xF6EAD0
    b=garb.yara(H)
    hd=coifs.head(H,'yara')
    band=[loft(H,[np.c_[np.cos(q)*rr,1.765+dy+.012*np.sin(q),np.sin(q)*rr*1.06-.004] for q in[np.arange(14)*2*np.pi/14] for dy,rr in((-.024,.124),(-.018,.131),(.018,.131),(.024,.122))],[GOLD,cr,GOLD],'Head',cap=False,crease=24)];gm=rock(H,V(0,1.772,.137),(.022,.028,.012),0x3CF0D0,'Head',3,j=.05);gm.em[:]=1;band+=[gm,rod(H,[V(0,1.772,.128),V(0,1.772,.137)],[.036,.033],GOLD,'Head',8)]
    sh=[]     # белый платок на плечах и золотые наплечники
    sh+=TL.scarf(H,(0,1.472,.006),(.094,.084),.038,(cr,0xB79A6A),seed=4)
    for sd,s in(('.L',1),('.R',-1)):
        sh+=TL.pauldron(H,s,sd,(.193,1.470,.010),(.094,.060,.098),GOLD,cr,low=[0xD8A030,0x1C8A80],ridge=.14,rivets=0,fem=True,ak=1.04,u=(.165,.252),off=.020)
    ap=[feather(H,V(x,1.0,z),V(x*.9,-1,z*.5),V(0,0,1 if z>0 else -1),L,.075,[t,0x1FA99C,GOLD],'Body',seg=4,tip=.55,prof=[1,1.05,1.1,1,.6]) for x,z,L in((0,.135,.50),(0,-.135,.52))]+[feather(H,V(s*.12,1.0,z),V(s*.40,-1,z*.8),V(s,0,z*2),.36,.065,[cr,0xDDCBA2,GOLD],'Body',seg=3,tip=.5,prof=[1,1.05,1,.6]) for s in(-1,1) for z in(.06,-.06)]
    cp=cape(H,t,GOLD,0x0C4F4B,bot=.70,w0=.12,w1=.24,jag=.06,wrap=.05,seed=5,sign='sun',sc=(GOLD,0xF6EAD0),sy=.62,sk=.105)
    return M.join([b,hd,hat(band),sh,ap,cp,spear(H)]),springs(True,True,.16)
def chakram(rig,c,ax,x,R0,b,k=1.,gl=0x59B8FF):
    """метательное кольцо: ax — ось, вокруг которой оно крутится"""
    c=V(*c);ax=np.array(ax,float);ax/=np.linalg.norm(ax);x=np.array(x,float);x=x-ax*(x@ax);x/=np.linalg.norm(x);y=np.cross(ax,x);n=18;q=np.arange(n)*2*np.pi/n;ring_=lambda rr,h:np.array([c+(x*np.cos(t)+y*np.sin(t))*rr+ax*h for t in q]);o=[loft(rig,[ring_(R0*.74,.010*k),ring_(R0*.74,-.010*k),ring_(R0*.84,-.017*k),ring_(R0*1.02,.001*k),ring_(R0*.84,.017*k),ring_(R0*.74,.010*k)],[0xB07C22,GOLD,0xF3F6FA,0xF3F6FA,GOLD],b,cap=False,crease=18)]
    for i in range(6): t=i*np.pi/3;d=x*np.cos(t)+y*np.sin(t);s=np.cross(ax,d);o.append(blade(rig,c+d*R0*.93,d*.62+s*.8,ax,R0*.42,.012*k,R0*.10,0xE9F1F7,0xFFFFFF,b,tip=.6))
    for i in range(3): t=i*2.094+.5;d=x*np.cos(t)+y*np.sin(t);g=rock(rig,c+d*R0*.79,(.018*k,.018*k,.018*k),gl,b,i,j=.05);g.em[:]=1;o.append(g)
    return o
def vikhr(H,Sr):
    a=Sr['a'];cr=0xF1E3C2;ind=0x3A4FA8;sk=0xA8683F
    b=garb.vikhr(H)
    hd=a.get({'Head'},{SK:sk,'Eyebrows':0x1E1418,'Hair':0x241A1E,'Face':dict(iris=0x4AA8E8,tilt=8,brow=1.2,stub=.5,ears=0,nose=.95)},HD,skip=('Hair',))
    tb=[ell((.108*np.cos(q),1.795+.018*np.sin(q*2+.6),.112*np.sin(q)-.004),(.060,.042,.058),ind if i%3==0 else cr if i%3==1 else 0xDCC898,'Head',EU(0,-np.degrees(q)),k=.016) for i,q in enumerate(np.linspace(0,2*np.pi,12)[:-1])]+[ell((0,1.845,-.005),(.108,.072,.112),cr,'Head',k=.03),ell((0,1.70,-.075),(.105,.13,.07),cr,'Head',k=.03)];C1,C2,C3=(cr,0xB9A06C),(0x4A62C4,0x26347A),(0xE4D3A8,0xA68C58);o=[M.join(TL.swirl(H,(0,1.782,-.004),(.112,.118),.125,(C1,C2,C3,C1,C2,C1),w=.036)+[sculpt(H,[ell((0,1.70,-.075),(.105,.13,.07),cr,'Head',k=.03)],.016,200,crease=80,smooth=.008,jit=0.)])]
    o.append(sculpt(H,[ell((0,1.625,.055),(.095,.055,.085),ind,'Head',k=.03),cone((0,1.61,.10),(0,1.53,.112),.068,.018,ind,'Head',k=.03)]+[cone((s*.086,1.650-.024*i,.070),(s*.004,1.632-.036*i,.150-.012*i),.012,.017,ind,'Head',k=.013) for i in range(3) for s in(-1,1)]+[ell((0,1.664,.10),(.076,.014,.050),0x5C72D0,'Head',k=.008)],.0105,560,crease=80,smooth=.005,jit=0.))     # платок на лице, складки сходятся к узлу
    tb=[o.pop(0),rock(H,V(0,1.80,.158),(.022,.030,.012),0x59B8FF,'Head',3,j=.05,em=1),rod(H,[V(0,1.80,.148),V(0,1.80,.156)],[.036,.033],GOLD,'Head',8)];under(scalp(H,0x241A1E))
    tail=[feather(H,V(-.05+.05*k,1.78,-.12),V(.1*k,-.75,-.65),V(0,1,-.5),.17,.040,[ind,ind],'Tail1',seg=2,tip=1,prof=[1,1]) for k in(0,1)]+[sculpt(H,[cone((0,1.70,-.19),(0,1.50,-.27),.05,.045,cr,'Tail2',k=.03,flat=(1,1,.5)),cone((0,1.50,-.27),(0,1.26,-.29),.045,.012,ind,'Tail3',k=.03,flat=(1.1,1,.5))],.016,200,crease=80,smooth=.008,jit=0.)]
    sc=TL.scarf(H,(0,1.480,.004),(.100,.090),.040,(cr,0xB49A66),seed=7,loops=1)+TL.scarf(H,(0,1.512,.006),(.086,.080),.032,(0x4A62C4,0x26347A),seed=9,loops=1)+TL.tail(body.torso(H),[(1.45,-34),(1.38,-31),(1.30,-28),(1.235,-28)],.036,(cr,0xB49A66),hem=ind,off=.034)
    sk_=robe(H,cr,ind,(0xDDA23A,0x3A62C8),top=1.03,bot=.50,r0=.155,r1=.27,seed=6,dz=.86,inner=0x9A8456,front=.16,k=8,wave=.8);cp=cape(H,0xF1E3C2,ind,0x9A8456,bot=.46,w0=.16,w1=.30,jag=.10,seed=14,sign='wind',sc=(ind,0x3E9BE8),sy=.52,sk=.145)
    g,z,x,bn=hand('.R');gl2,z2,x2,bl=hand('.L');ch=chakram(H,g+z*.17,V(0,1,0),z,.23,'Hold.R')+chakram(H,gl2+z2*.17,V(0,1,0),z2,.23,'Hold.L')
    return M.join([b,hd,hat(tb),o,tail,sc,sk_,cp,ch]),springs(True,True)
# ---------- окружение ----------
def tent1():
    """шатёр кочевников: круглый, полосатый"""
    s=St();ms=[];n=8;W=2*np.pi/n;out=lambda p:V(p[0],0,p[2]);h0=np.pi/8
    for k in range(n):       # восемь клиньев на восьми жердях, внизу стенка из полос, по краю фестоны
        a0=k*W+h0;c=(0xC4482F,0xF0DDB2,0x2C8583,0xF0DDB2)[k%4]
        if k!=5: ms.append(cloth(wedge(((1.16,1.10),(.60,1.13),(.02,1.20)),a0,a0+W,.03),4,3,lambda u,v,c=c:0xB8893F if v>.72 else (0xEFE0BC,0xE2CE9E)[int(u*4)%2],.5,shade=lambda u,v:.80+.26*min(1,v*2)-.14*(v>.9),out=out))
        P=wedge(((2.30,.05),(1.98,.26),(1.62,.70),(1.28,1.10),(1.02,1.40)),a0,a0+W,.05,.05);ms.append(cloth(P,4,6,lambda u,v,c=c:0xD6A03E if v>.84 else c,.45,shade=lambda u,v:1.12-.30*(1-v)**2-.14*(u in(0.,1.))+.04*np.sin(v*9)));ms.append(fringe(P,3,lambda i,c=c:c,.17,trim=0xD6A03E))
        a=a0;ms.append(rod(RG,[V(np.cos(a)*1.44,1.03,np.sin(a)*1.44),V(np.cos(a)*1.86,.02,np.sin(a)*1.86)],[.010,.010],0xE9DCC0,B,3));ms.append(rod(RG,[V(np.cos(a)*1.42,1.02,np.sin(a)*1.42),V(np.cos(a)*1.425,1.09,np.sin(a)*1.425)],[.03,.03],0xD6A03E,B,5))
    ms.append(rod(RG,[V(0,2.15,0),V(0,2.55,0)],[.035,.03],0x5B3B2E,B,6));ms.append(sculpt(RG,[ell((0,2.60,0),(.08,.09,.08),GOLD,B,k=.01)],.03,80));ms.append(feather(RG,V(0,2.50,0),V(1,.05,0),V(0,1,0),.55,.12,[0xE8B23A,0xE8622E],B,seg=3,tip=0,prof=[1,.8,.5,0]))
    d=np.array([V(-.36,.0,-1.17),V(.36,.0,-1.17),V(.05,.95,-1.19),V(-.05,.95,-1.19)]);ms.append(M(np.vstack([d,d]),[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],np.tile(hexc(0x2A1A1C),(4,1)),wrow(RG,8,B),None,5))
    for sg in(-1,1): ms.append(M(np.array([V(sg*.05,1.0,-1.20),V(sg*.62,0,-1.12),V(sg*.34,0,-1.32)]),[[0,1,2],[0,2,1]],np.tile(hexc(0xE4D3AE),(2,1)),wrow(RG,3,B),None,5))
    s.mesh(ms,.6,dist=.8);return s.save('tent1')
def sanddecor():
    o=[]
    s=St();c=0xC26A3C      # кувшины
    n=14;q=np.arange(n)*2*np.pi/n;pot=lambda c0,k,cl:loft(RG,[np.c_[np.cos(q)*r_*k,np.full(n,y*k),np.sin(q)*r_*k]+V(*c0) for y,r_ in((0,.10),(.05,.15),(.20,.215),(.33,.18),(.41,.09),(.47,.085),(.50,.12),(.49,.07),(.40,.06))],[cl,cl,0x2E8C8A,cl,cl,GOLD,cl,0x3A1E14],B,crease=30);s.mesh([pot((0,0,0),1.15,c),pot((.36,0,.16),.8,0xD98A4E),rock(RG,V(-.30,.05,.2),(.10,.05,.08),c,B,3)],.6);o.append(s.save('pots'))
    return o
def sandshots():
    o=[];A=V(0,0,1);s=St();ms=[rod(RG,[-A*.30,A*.02,A*.46],[.012,.052,.001],[0x6FA84A,0xFFF1CC],B,5,crease=15)]
    for a in(0,2.09,4.19): d=V(np.cos(a),np.sin(a),0);ms.append(rod(RG,[-A*.18+d*.03,-A*.02+d*.12,A*.02+d*.17],[.024,.016,.001],[0x6FA84A,0xFFF1CC],B,4))
    m=M.join(ms);m.em[:]=.35;s.mesh(m,.1);o.append(s.save('shot_cactusman'))
    s=St();ms=[rock(RG,V(0,0,.05),(.15,.15,.18),0xFFF0C0,B,3,j=.05,sub=2,bev=1.)]
    for a in(0,2.1,4.2): ms.append(rod(RG,[V((.10+.06*t)*np.cos(a+t*2.6),(.10+.06*t)*np.sin(a+t*2.6),.16-.75*t) for t in np.linspace(0,1,7)],[.02,.045,.05,.045,.035,.022,.002],0xE8B054,B,5))
    m=M.join(ms);m.em[:]=.7;s.mesh(m,.1);o.append(s.save('shot_djinn'));s=St();m=M.join(chakram(RG,V(0,0,0),V(0,1,0),A,.30,B,1.3));m.em[:]=np.maximum(m.em,.35);s.mesh(m,.1);o.append(s.save('shot_vikhr'));return o
def hero(n): H,Sr=load();H=held(H,('.R','.L')) if n=='vikhr' else H;m,s=globals()[n](H,Sr);return n,save_hero(n,H,m,1.95,s)
def man(n): H,Sr=load();r,m,h,sp=globals()[n](H,Sr);return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);J=[(f,()) for f in(camel,tent1,sanddecor,sandshots)]+[(man,('tomb',)),(hero,('yara',)),(hero,('vikhr',))] # кактусы в cacti.py, пальмы в palms.py, варан в skink.py
    if sys.argv[1:]: J=[j for j in J if (j[1][0] if j[0] in(man,hero) else j[0].__name__) in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(f,*a) for f,a in J]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-1100:])
