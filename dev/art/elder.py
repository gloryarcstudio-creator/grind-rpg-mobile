"""Голова и меха Хозяина Стужи: лицо, волосы, борода и опушка лепятся теми же руками, что у героев (mien.py, tress.py, tailor.py), и переносятся на большое тело.
Метки волос для kit.py лежат в models/skin/tufts/frost.npz: точки прядей, по ним кусок узнаёт, что он волосы."""
import os,numpy as np
from kin import *
import mien,tailor as TL
from maw import gape
from fiend import eyes_at
C_=V(0,1.691,0);S_=1.72          # где на голове героя середина большой головы и во сколько раз она больше
AT=lambda h,q:V(*h)+(V(*q)-C_)*S_
FACE_=dict(BASE_ if False else mien.BASE);FACE_.update(old=1.,nose=1.34,bridge=1.24,tip=-.004,jaw=1.02,chin=1.0,cheek=1.22,bone=.010,wide=1.02,ridge=1.55,tilt=16,rad=26.,lid=15.,low=16.,long=.7,fat=0.,blush=.10,sock=.95,ears=0)
SKIN=0x86B0DC
def graft(H,r,m,h,k=S_):
    """кусок, слепленный на голове героя, переезжает на большую голову h; рот героя становится пастью"""
    n=len(r.names);w=np.zeros((len(m.v),n))
    for i,b in enumerate(H.names[:m.w.shape[1]]): w[:,r.i({'Mouth':'Maw','Lids':'Head','Neck':'Head'}.get(b,b))]+=m.w[:,i]
    m.v=V(*h)+(m.v-C_)*k;m.w=w;return m
def face_(H,r,h):
    """лицо старого великана: впалые щёки, тяжёлые надбровья, морщины, под усами рот с зубами-сосульками"""
    f=dict(FACE_);m=sculpt(H,mien.skull_(H,SKIN,f),.0064,1150,crease=58,jit=0.,tau=.02,smooth=.003,fine=mien.FINE[:2]);mien.soft_nose(m);c=mien.paint_(SKIN,f,m.v);m.cc=c[m.f];m.fc=m.cc.mean(1);S=mien.Skin(m);dk=hexc(0x3E64A0);o=[]
    for s in(-1,1):
        o.append(mien.crease_(H,S,[(s*x,y) for x,y in((.0170,1.656),(.028,1.645),(.0365,1.630),(.040,1.616))],.0024,dk));o.append(mien.crease_(H,S,[(s*x,y) for x,y in((.026,1.671),(.041,1.667),(.056,1.672))],.0016,dk))
        o.append(mien.crease_(H,S,[(s*x,y) for x,y in((.004,1.712),(.006,1.724),(.005,1.738))],.0018,dk))
    for i in range(3): o.append(mien.crease_(H,S,[(x,1.746+.0105*i+.0022*np.cos(x*60+i)) for x in np.linspace(-.038+.004*i,.038-.004*i,7)],.0016,dk))
    m=M.join([m]+o);m.em=np.maximum(m.em,mien.WARMTH);m=graft(H,r,m,h)
    y=AT(h,(0,1.6165,.052));fc=gape(r,m,(y[1],y[2]),.0,teeth=((.94,.026,.011),(.76,.040,.013),(.56,.030,.012),(.38,.020,.010)),low=((.86,.026,.011),(.64,.036,.012),(.44,.022,.010)),lip=0x16243C,skin=0x2C5A8C,tongue=0x86B8E0,tooth=0xE8FAFF,line=.004,glow=.30,arch=.40)
    e=mien.EYE;return [fc]+eyes_at(r,AT(h,(e[0],e[1],e[2]+.0015)),mien.BALL*S_*.93,0x8FF0FF,out=12,up=3,glow=1.,lid=0x5E8CC4,frown=26,open_=25,pupil=(9,22),white=0xC8E6F8)
Z,A,B_,D_,E_=0x466CA4,0x769ECC,0x9DBBDC,0xC2D6EC,0xDCEAF6;C1=[Z,A,B_,D_,B_];C2=[A,B_,D_,D_,E_]
TIPS=((-.050,1.268,.182),(.054,1.246,.186),(.004,1.196,.196),(-.096,1.336,.160),(.100,1.322,.162))          # куда приходят концы бороды: там висят сосульки
def beard(H):
    """борода до пояса: сплошной нижний слой, крупные волны внахлёст, пять острых концов; усы ниже подбородка и брови вразлёт"""
    r=H;yr=1.300;at=pelt(r,yr,(.080,.108,.120,.116,.100,.078,.050),(.028,.040,.060,.082,.102,.120,.132),(.074,.088,.094,.088,.074,.056,.034));o=[base_(r,A,1.12)]
    o+=waves(r,at,[Z,A,A,B_],C1,C2,[B_,D_,D_,E_],w=.0430,end=.94,am=.11,thin=.0130)
    for i,(x,y,z) in enumerate(TIPS):
        a=x*4.2;e=min(.64,(1.596-y-.130)/.296);p=[at(a*1.2,.10,.018),at(a*1.25,.10+(e-.10)*.5,.028),at(a*1.1,e,.034),V(x*1.10,y+.085,z+.010),V(x,y,z)];p[2]=p[2]+V(.010*(-1)**i,0,0);o.append(lock(r,p,(.0360,.0370,.0400,.0310,.0310)[i],[B_,D_,B_,D_,E_] if i%2 else [A,B_,D_,B_,D_],n=14,t=.34,shape=(.40,.95,1.08,1.08,1.02,.90,.70,.42,.03),leaf=.075,out=(0,1.50,.02),seed=80+i))
        q=[at(a*1.2-.06,.14,.030),at(a*1.25+.05,.10+(e-.10)*.55,.042),at(a*1.1-.04,e,.046),V(x*1.10+.006,y+.075,z+.020),V(x+.004,y+.022,z+.010)];o.append(lock(r,q,.0120,[B_,D_,E_],n=13,t=.55,shape=(.20,.85,1.05,1.05,1.,.80,.48,.03),leaf=.05,out=(0,1.50,.02),seed=90+i))
    o+=[lock(r,[V(x,1.6085,.106-.2*abs(x)),V(x*1.3,1.590,.132-.2*abs(x)),V(x*1.5+.004,1.550,.160),V(x*1.1-.003,1.490,.184),V(x*.5,1.430,.190)],.0225,C2,n=9,t=.34,shape=(.40,.95,1.05,1.,.85,.60,.30,.03),leaf=.045,out=(0,1.55,.02),seed=60+i) for i,x in enumerate((-.018,0,.018))]
    k=[]
    for i,(q,w,t) in enumerate((          # усы: тяжёлые, падают ниже подбородка
        (((.003,1.6470,.1235),(.026,1.6450,.1300),(.060,1.6280,.1290),(.088,1.5860,.1340),(.098,1.5220,.1640),(.108,1.4560,.1900)),.0275,.42),(((.003,1.6430,.1230),(.024,1.6380,.1320),(.050,1.6140,.1360),(.066,1.5640,.1560),(.064,1.5040,.1860),(.058,1.4400,.2130)),.0245,.42),
        (((.004,1.6500,.1220),(.030,1.6520,.1290),(.070,1.6400,.1180),(.104,1.6000,.1080),(.124,1.5480,.1180),(.144,1.5000,.1340)),.0190,.46),(((.004,1.6480,.1290),(.030,1.6440,.1390),(.062,1.6200,.1400),(.082,1.5700,.1550),(.084,1.5080,.1830),(.090,1.4600,.2060)),.0090,.60))):
        for s in(-1,1): k.append(lock(r,[V(s*x,y,zz) for x,y,zz in q],w,[A,B_,D_,D_] if i<3 else [D_,D_,E_],n=12,t=t,shape=(.40,.92,1.08,1.10,1.02,.84,.52,.03),leaf=.040,out=(0,1.61,.01),seed=70+i*2+(s>0)))
    for s in(-1,1):          # брови: от переносицы вверх и в стороны, концы торчат за край лица
        zz=lambda q:.1215-1.9*max(0,q-.022)**1.35
        for i,(x,y,ex,ey,w) in enumerate(((.008,1.7150,.070,1.7330,.0112),(.016,1.7215,.108,1.7450,.0135),(.030,1.7300,.134,1.7540,.0118),(.046,1.7250,.124,1.7350,.0085))): q=lock(r,[V(s*(x+(ex-x)*u),y+(ey-y)*u+.004*np.sin(u*np.pi)*(1+.4*i),zz(x+(ex-x)*u)-.001+.012*min(1,u*3)) for u in(0,.2,.45,.7,1)],w,[B_,D_,D_],n=10,t=.62,shape=(.50,1.,1.10,1.02,.82,.48,.03),out=(0,1.70,.02),seed=50+i+6*(s>0));q.keep=True;k.append(q)
    return o,k
def slack(y):
    """какая доля бороды на высоте y (на голове героя) ходит за пастью: у подбородка вся, концы наполовину, иначе они улетали бы вперёд"""
    t=np.clip((1.52-y)/.26,0,1);return 1-.45*t*t*(3-2*t)
def ease(H,m):
    k=slack(m.v[:,1]);m.w=np.zeros((len(m.v),len(H.names)));m.w[:,H.i('Mouth')]=k;m.w[:,H.i('Head')]=1-k;return m
def locks(H):
    """волосы из-под короны: зачёсаны за уши, широкими волнами ложатся на плечи и спину"""
    r=H;h=[cap_(r,0x93B0D4,58,1.630)];pt=4;Y=[('Head',0),('Head',.55),('Chest',.95),('Chest',1.)]
    for s in(-1,1):
        for i,(p,w,G) in enumerate((([on(pt,60,.008),on(s*30+pt*.6,64,.034),on(s*62,44,.040),on(s*80,16,.040),V(s*.140,1.640,.014),V(s*.150,1.560,.032),V(s*.146,1.480,.062),V(s*.172,1.410,.072)],.0480,C1),([on(s*22+pt*.6,54,.006),on(s*50,48,.026),on(s*82,26,.030),on(s*100,2,.028),V(s*.126,1.620,.016),V(s*.134,1.550,.040),V(s*.158,1.480,.054)],.0400,C2),
            ([on(s*38,50,.010),on(s*60,34,.026),on(s*76,12,.028),V(s*.120,1.660,.044),V(s*.128,1.590,.060),V(s*.122,1.520,.082),V(s*.146,1.450,.098)],.0250,C2),([on(s*28,56,.036),on(s*64,46,.044),on(s*90,20,.044),V(s*.142,1.640,.020),V(s*.150,1.560,.046),V(s*.176,1.490,.050)],.0120,[B_,D_,E_]))): h.append(lock(r,p,w,G,n=14,t=.28 if w>.02 else .55,shape=(.42,.88,1.06,1.05,1.04,.98,.84,.62,.32,.03),leaf=.095,seed=i+4*(s>0)))
        for i,(az,x,zq,y,w,ph,f) in enumerate(((108,.134,-.034,1.360,.0480,.4,.030),(124,.128,-.060,1.330,.0500,2.0,.012),(140,.108,-.084,1.320,.0480,3.6,.000))): h.append(lock(r,fall(s,pt,az,x,zq,y,.020,ph+(s>0)*.9,f,.032,7,76),w,C1,n=15,t=.32,shape=(.35,.8,1.,1.05,1.04,1.06,1.04,1.04,.98,.90,.70,.40,.03),leaf=.090,bone=Y,seed=10+i+5*(s>0)))
    for i,(az,to) in enumerate(((-36,-142),(-14,-162),(14,162),(36,142),(0,180))): h.append(lock(r,[on(az,58,.004),on(az*1.4,80,.022),on(to,70,.026),on(to,42,.028),on(to,8,.034),V(np.sin(np.radians(to))*.10,1.62,-.150)],.0460,C1,n=10,t=.28,shape=(.4,.95,1.05,1.05,1.05,1.,.9,.7,.4,.05),leaf=.11,seed=30+i))
    for i,az in enumerate((150,166,180,194,210)): t=np.radians(az);h.append(lock(r,[on(az,50,.010),on(az,14,.030),V(np.sin(t)*.150,1.600,np.cos(t)*.150-.010),V(np.sin(t)*.190,1.480,np.cos(t)*.190-.012),V(np.sin(t)*.200,1.350+.03*(i%2),np.cos(t)*.225-.012)],.0470,C1,n=13,t=.32,shape=(.5,.95,1.05,1.05,1.04,1.,.90,.70,.40,.03),leaf=.11,bone=Y,seed=44+i))
    return h
FUR=((0xA4BCDA,0xCADAEC,0xF0F6FC),(0x92AED0,0xBCD0E6,0xE6F0F9),(0xB2C8E2,0xD6E4F2,0xF8FBFE))
SOFT=(.80,1.,1.02,.92,.70,.36,.05)          # клок круглее, чем у героев: на большом теле острые концы читались бы осколками
def pelts(r,p):
    """меха: пышный ворот на плечах и опушка на обоих концах наручей"""
    c=V(*p('Chest'));o=TL.ruff(r,(0,c[1]+.105,c[2]-.030),(.270,.225),.108,FUR,'Chest',L=.130,rows=(16,21,25,24,18),W=.0440,seed=3,sag=.030,back=.050,down=.55,tris=3900,open_=.35,front=.40,bare=.62,lay=.42,tip=.9,shape=SOFT)
    m=o[0];q=m.v[m.f].mean(1);ok=~((q[:,2]>c[2]+.055)&(np.abs(q[:,0])<.24))          # под бородой валика нет: в рёве борода прошла бы сквозь него
    for n in('f','fc','em','cr','nn','cc'): z=getattr(m,n);setattr(m,n,None if z is None else z[ok])
    for sd,s in(('.L',1),('.R',-1)):
        e,w=V(*p('LowerArm'+sd)),V(*p('Wrist'+sd));a_,b_=e+V(s*.055,0,0),w-V(s*.030,0,0);d=(b_-a_)/np.linalg.norm(b_-a_)
        for P,u,L in((a_,-d,.092),(b_,d,.100)):
            x=np.cross([0,0,1.],u);x/=np.linalg.norm(x);z=np.cross(x,u);T=np.stack([x,u,z],1)
            for m in TL.ruff(r,(0,0,0),(.112,.112),.040,FUR,'LowerArm'+sd,L=L*.92,rows=(9,12,11),W=.0300,seed=5,sag=0.,back=0.,down=.45,tris=680,lay=.40,tip=.9,shape=SOFT):
                m.v=P+m.v@T.T;m.nn=(m.nn.reshape(-1,3)@T.T).reshape(-1,3,3) if m.nn is not None else None
                if np.linalg.det(T)<0: m.f=m.f[:,::-1];m.nn=None if m.nn is None else m.nn[:,::-1];m.cc=None if m.cc is None else m.cc[:,::-1]
                o.append(m)
    return o
def grow(H,r,h,p):
    """всё вместе: (лицо, пряди и меха). Пряди помечены для росписи"""
    f=face_(H,r,h);o,k=beard(H);b=[ease(H,m) for m in hair(H,flatl(o),6400)]+hair(H,flatl(k),2000)+hair(H,flatl(locks(H)),4300);b=[graft(H,r,m,h) for m in b]+pelts(r,p);d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts');os.makedirs(d,exist_ok=True);np.savez(d+'/frost.npz',v=np.vstack([m.v for m in b]).astype('f4'),h=np.array(h,float));return f,b
