from maw import hinge,orb,fangs,gape,gaze
from fiend import *
"""Знойные пески: верблюд, скорпионы, кактусник, джинн, страж гробницы, пальмы, кактусы, колючие лианы и песчаник."""
from own import *
from ruff import sleek,fleece,LEGS
from fur import pelt,crest,curls,bones,WARM,COOL,EVEN
import monsters as MS
from monsters import hum,rock,hsave,reshape,cracks,prune,inflate,belt,cape,skirt,blade,hand,loftbox,crystal,HD,SK,springs,headscale,hrig
from make_heroes import load,hat,under,onhead,scalp,save_hero
from hero_defs import held
from dress import tress,beardy,ruff,brush,relief,LOW,robe
import props as PR,garb,coifs,crowns,weapons,capes,body,tailor as TL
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
    """верблюд кочевников: литая голова в уздечке, ноги с мягкими ступнями, попона с ромбами и кистями, горб с хохлом, борода по шее"""
    import fauna
    from quads import wear
    g,s,p=beast('stag');r=hinge(quad(s,.5,[(1.22,-.56),(1.26,-.20),(1.24,.15),(1.20,.42)],[(1.14,.60),(1.22,.82),(1.52,.96),(1.80,1.02)],(.19,.98,.40),(.19,1.02,-.50),foot=.07),True,Maw=('Head',V(0,1.785,1.14)));c=0xD2A25F;d=0x9A6A38;l=0xEBCB93
    ps=[ell((0,1.16,-.42),(.27,.31,.36),c,'Back',k=.12),ell((0,1.18,-.02),(.29,.32,.42),c,'Torso',k=.13),ell((0,1.18,.34),(.26,.33,.28),c,'Torso2',k=.12),ell((0,.98,.0),(.21,.16,.44),l,'Torso',k=.07),ell((0,1.55,-.08),(.17,.27,.25),c,'Torso',k=.12),ell((0,1.74,-.10),(.10,.13,.14),d,'Torso',k=.08),
        cone((0,1.12,.52),(0,1.16,.86),.19,.13,c,'Neck1',k=.10),cone((0,1.16,.84),(0,1.76,1.0),.125,.092,c,'Neck3',k=.07),ell((0,1.84,1.02),(.080,.080,.080),c,'Head',k=.04),cone((0,1.25,-.74),(0,.90,-.84),.034,.020,c,'Back',k=.03)]
    for sd,sg in(('.L',1),('.R',-1)): A,M_=(r.pos[r.i(n+sd)] for n in('FrontUpperLeg','FrontLowerLeg'));B_,U,L_=(r.pos[r.i(n+sd)] for n in('BackLeg','BackUpperLeg','BackLowerLeg'));ps+=[ell(A+V(-sg*.04,.10,-.02),(.10,.23,.16),c,'FrontUpperLeg'+sd,k=.09),cone(A+V(-sg*.01,-.03,0),M_+V(0,.03,0),.118,.078,c,'FrontUpperLeg'+sd,k=.06),ell(B_+V(-sg*.04,.0,.0),(.125,.26,.22),c,'BackLeg'+sd,k=.10),cone(U+V(0,.05,-.03),U+(L_-U)*.70,.150,.080,c,'BackUpperLeg'+sd,k=.07)]
    b=sculpt(r,ps,.036,1300,noise=.006,nf=12);K_,head=fauna.camelid(r,lambda k:r.pos[r.i(k)],1.,c,d,0xEFD4A2)
    hump=lambda z:.27*np.exp(-((z+.08)/.27)**2)
    cl=[];na,nz=24,10;a=np.linspace(-1.42,1.42,na+1);Z=np.linspace(-.42,.28,nz+1);RED,TEAL,GO,IV=0xB43A34,0x2A7F86,0xE8B23A,0xF2E2BC     # попона: клетки с ромбами, золотая кайма, подбой
    def at(u,z): e=.022+.012*np.cos((z+.07)/.35*np.pi/2);k=np.clip(np.cos(u),0,1)**3;return V(np.sin(u)*(.336+e),1.14+np.cos(u)*(.336+e+hump(z)*k)-.012*max(0,abs(u)-1.1),z)
    v=[];f=[];fc=[]
    for i in range(nz):
        for j in range(na):
            q=[at(a[j],Z[i]),at(a[j+1],Z[i]),at(a[j+1],Z[i+1]),at(a[j],Z[i+1])];m_=at((a[j]+a[j+1])/2,(Z[i]+Z[i+1])/2)*V(1.012,1.006,1);n=len(v);v+=q+[m_];edge=i in(0,nz-1) or j in(0,na-1);k=(j//2)%4;base=GO if edge else (RED,TEAL,RED,0x7A2A3C)[k];alt=base if edge else (GO if (i+j)%2 else base) if k in(0,2) else (IV if (i+j)%2 else base)
            for t,(x,y) in enumerate(((0,1),(1,2),(2,3),(3,0))): f.append([n+x,n+y,n+4]);fc.append(hexc(alt if t%2 else base))
    v=np.array(v);f=np.array(f);fc=np.array(fc);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=v[f].mean(1)-V(0,1.1,0);bad=(n*o).sum(1)<0;f[bad]=f[bad][:,::-1];n[bad]*=-1
    vn=np.zeros_like(v);fl=np.linalg.norm(n,axis=1,keepdims=True)
    from scipy.spatial import cKDTree
    key=np.round(v/1e-4).astype(int);_,iv=np.unique(key,axis=0,return_inverse=True);iv=iv.ravel();ac=np.zeros((iv.max()+1,3));[np.add.at(ac,iv[f[:,x]],n) for x in range(3)];vn=ac[iv];vn/=np.linalg.norm(vn,axis=1,keepdims=True)
    w=np.zeros((len(v),len(r.names)));t=np.clip((v[:,2]+.4)/.66,0,1);w[:,r.i('Torso')]=1-t*.5;w[:,r.i('Torso2')]=t*.5;lum=(.86+.14*np.clip(np.cos((v[:,0]**2+v[:,1])*40),-1,1))[:,None]
    cl.append(M(v,f,fc,w,None,35,vn[f],fc[:,None,:]*lum[f]));inn=v*V(.96,.985,1);cl.append(M(inn,f[:,::-1],fc*0+hexc(0x5A2226),w,None,35))
    rim=lambda us,zs:rod(r,[at(u,z)*V(1.008,1.003,1) for u,z in zip(us,zs)],[.014]*len(us),GO,'Torso',5,crease=70)
    cl+=[rim(a[::2],[Z[0]]*(na//2+1)),rim(a[::2],[Z[-1]]*(na//2+1))]+[rim([s_]*len(Z[::2]),Z[::2]) for s_ in(a[0],a[-1])]
    for sg in(-1,1):
        for i in range(7): z=-.38+.62*i/6;e=at(sg*1.42,z);cl+=[rod(r,[e+V(sg*.004,.004,0),e+V(sg*.010,-.030,0),e+V(sg*.010,-.040,0),e+V(sg*.014,-.085,0),e+V(sg*.016,-.140,0)],[.012,.020,.012,.026,.022],[GO,GO,0xE06A2C,0xE06A2C,0xF7A640],'Torso',7,crease=50)]
    cov=lambda q:-.45<q[2]<.31 and abs(np.arctan2(q[0],q[1]-1.14))<1.44
    dry=lambda q,b_,u:not cov(q) and q[1]<1.80 and not(b_[:4]=='Neck' and q[1]>1.74)
    f_=pelt(r,b,.215,.235,.14,.50,WARM,piece=fauna.lock3,skip=('FF','Head'),short={'BackLeg':.90,'BackUpper':.72,'FrontUpper':.80},long={'Neck':1.05},ok=dry,under=.62,n=14000,k=(.50,.97,1.18),stray=.10,paint=lambda q,b_,u,c_:c_*(1-.10*np.clip((1.15-q[1])/.3,0,1)))
    if os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(f_.f))
    near=cKDTree(b.v);h=[]       # борода по шее, грива по загривку, хохол на горбе: пряди держатся за шкуру под ними
    def lock(P,n_,d_,L,W,lift,col,bn=None): v_,q_,a_,nn,c_=fauna.lock3(P,n_,d_,L,W,lift,hexc(col),WARM,(.50,1.,1.28));w_=np.repeat(b.w[near.query([P])[1]],len(v_),0) if bn is None else wrow(r,len(v_),bn);h.append(M(v_,q_,a_,w_,None,24,np.array(nn),np.array(c_)))
    tm=trimesh.Trimesh(b.v,b.f,process=False)
    def skin(q,d_): H_,_,_=tm.ray.intersects_location([q],[d_]);return H_[((H_-q)@d_).argmin()] if len(H_) else q
    for i in range(15):
        u=i/14;q=V(0,1.13,.62)*(1-u)**2+2*u*(1-u)*V(0,1.02,.98)+u*u*V(0,1.72,1.00);
        for x in((-.045,.045) if i%2 else (0,)): P=skin(q,unit(V(x*6,-.9+.6*u,.55+.3*u)));lock(P-V(0,0,.01),unit(V(x*5,-.6,.8)),V(x*2,-1,.10),.27-.05*u,.066,.18,0x8A5C32)
    for i in range(16):
        u=i/15;q=V(0,1.20,.86)*(1-u)+V(0,1.80,1.01)*u
        for x in((-.030,.030) if i%2 else (0,)): P=skin(q,unit(V(x*6,.35,-1)));lock(P,unit(V(x*6,.3,-1)),V(x*3,-.75,-.45),.22,.058,.24,0x8A5C32)
    for i in range(24):
        a_=i*2.4;R_=.135*np.sqrt((i+.5)/24);e=V(np.cos(a_),0,np.sin(a_));k=np.clip((R_-.02)/.10,0,1)*.55;P=V(e[0]*R_,1.835-2.6*R_*R_,-.10+R_*1.2*e[2]);lock(P,unit(e*(1-.75*k)+V(0,.12+k,0)),e*(.25+1.6*k)+V(0,1.-.75*k,-.25*k),.20,.062,.12,0x9A6A38,'Torso')
    for i in range(7): a_=i/7*2*np.pi;lock(V(.018*np.cos(a_),.93,-.835+.018*np.sin(a_)),unit(V(np.cos(a_),0,np.sin(a_))),V(np.cos(a_)*.25,-1,np.sin(a_)*.25),.22,.060,.16,0x7A5028,'Back')
    m=M.join([b,f_]+h+cl+K_+[gaze(r,head,(.106,1.896,1.100),.0380,0x5A3018,out=58,sink=-.05,lid=0xB88A50,frown=-10,open_=30,pupil=(28,18))]);return save('camel',r,m,clips(g,s,r,STAG,.33),2.1)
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
    """копьё отлито в weapons.py, перья у втулки отдельно"""
    g,z,x,b=hand('.R');y=V(0,1,0);p=lambda a:g+z*a
    return onhead(weapons.make(rig,'leafspear'))+[feather(rig,p(.86)+x*np.cos(a)*.026+y*np.sin(a)*.026,-z*.9+x*np.cos(a)*.35+y*np.sin(a)*.35,x*np.sin(a)-y*np.cos(a),.26,.030,[0xE8622E,0xD9482A,0x8A2A20],b,seg=4) for k in range(4) for a in[k*1.57+.4]]
def yara(H,Sr):
    h=Sr['h'];t=0x159086;sk=0xB87A4E;hair=0x2A1C22;cr=0xF6EAD0
    b=garb.yara(H)
    hd=coifs.head(H,'yara')
    band=[crowns.make(H,'diadem')]
    sh=[]     # белый платок на плечах и золотые наплечники
    sh+=TL.scarf(H,(0,1.472,.006),(.094,.084),.038,(cr,0xB79A6A),seed=4)
    for sd,s in(('.L',1),('.R',-1)):
        sh+=TL.pauldron(H,s,sd,(.193,1.470,.010),(.094,.060,.098),GOLD,cr,low=[0xD8A030,0x1C8A80],ridge=.14,rivets=0,fem=True,ak=1.04,u=(.165,.252),off=.020)
    ap=[feather(H,V(x,1.0,z),V(x*.9,-1,z*.5),V(0,0,1 if z>0 else -1),L,.075,[t,0x1FA99C,GOLD],'Body',seg=4,tip=.55,prof=[1,1.05,1.1,1,.6]) for x,z,L in((0,.135,.50),(0,-.135,.52))]+[feather(H,V(s*.12,1.0,z),V(s*.40,-1,z*.8),V(s,0,z*2),.36,.065,[cr,0xDDCBA2,GOLD],'Body',seg=3,tip=.5,prof=[1,1.05,1,.6]) for s in(-1,1) for z in(.06,-.06)]
    cp=capes.wear(H,'yara',t,GOLD,0x0C4F4B,bot=.66,w0=.12,w1=.25,jag=.06,wrap=.05,seed=5,at=.95,R=.18,cord=0xFFCF5A,dots=0x0E8078)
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
    tb=[crowns.make(H,'turban')];o=onhead(crowns.make(H,'veil'));under(scalp(H,0x241A1E))
    tail=[feather(H,V(-.05+.05*k,1.78,-.12),V(.1*k,-.75,-.65),V(0,1,-.5),.17,.040,[ind,ind],'Tail1',seg=2,tip=1,prof=[1,1]) for k in(0,1)]+[sculpt(H,[cone((0,1.70,-.19),(0,1.50,-.27),.05,.045,cr,'Tail2',k=.03,flat=(1,1,.5)),cone((0,1.50,-.27),(0,1.26,-.29),.045,.012,ind,'Tail3',k=.03,flat=(1.1,1,.5))],.016,200,crease=80,smooth=.008,jit=0.)]
    sc=TL.scarf(H,(0,1.480,.004),(.100,.090),.040,(cr,0xB49A66),seed=7,loops=1)+TL.scarf(H,(0,1.512,.006),(.086,.080),.032,(0x4A62C4,0x26347A),seed=9,loops=1)+TL.tail(body.torso(H),[(1.45,-34),(1.38,-31),(1.30,-28),(1.235,-28)],.036,(cr,0xB49A66),hem=ind,off=.034)
    sk_=robe(H,cr,ind,(0xDDA23A,0x3A62C8),top=1.03,bot=.50,r0=.155,r1=.27,seed=6,dz=.86,inner=0x9A8456,front=.16,k=8,wave=.8);cp=capes.wear(H,'vikhr',0xF1E3C2,ind,0x9A8456,bot=.46,w0=.16,w1=.30,jag=.10,seed=14,at=.90,R=.20,cord=0xFFCF5A,dots=0x66C4FF)
    ch=onhead(*[weapons.make(H,'chakram',sd,'Hold'+sd,up=.17) for sd in('.R','.L')])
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
