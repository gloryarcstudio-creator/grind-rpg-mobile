"""Добыча, отлитая по формулам: медная жила, ледяная друза, обсидиан, гриб-светляк, цветущий кактус, их пеньки (left_*) и то, что из них вылетает (loot_*).
lodes.py и growths.py зовут отсюда формы, а скелеты и движения держат у себя. Каждая функция отдаёт список (кость, номер отливки) для pour_()."""
from critters import *
from critters import big
from colossi import Rock,rockmat,mossmat,lavamat,moss,tube_at
import colossi
from sculpt import M,wrow
B='Body'
def local(p,c,R,f):
    """считать f только рядом с шаром (c,R): далеко хватает расстояния до шара"""
    P=np.broadcast_arrays(*p);s=P[0].shape;X=[np.asarray(a,F).reshape(-1) for a in P];d=np.sqrt(sum((X[i]-F(c[i]))**2 for i in range(3)))-F(R);m=d<.05;o=np.maximum(d,0)+F(.035)
    if m.any(): o[m]=f(tuple(x[m] for x in X))
    return o.reshape(s).astype(F)
def far_(L): return low(*L) if L else 9.
class Heap:
    """камни кучей; у каждого свой ящик, чтобы не считать лишнего"""
    def __init__(s,L): s.L=[(Rock(c,h,seed,**k),c,float(np.linalg.norm(h))*1.06) for c,h,seed,k in L]
    def __call__(s,p): return far_([local(p,c,r,R) for R,c,r in s.L])
    def hit(s,c,d,R=1.2):
        """где луч из c по d выходит наружу"""
        c=np.array(c,float);d=N_(d);t=np.linspace(0,R,160);q=c+d*t[:,None];v=s(tuple(q[:,i].astype(F) for i in range(3)));i=np.nonzero(v<0)[0];return c+d*(t[i[-1]] if len(i) else 0)
def snowmat(): return Mat(lambda p:mix(rgb(0xDCEBFA),rgb(0xFFFFFF),sm(.35,.6,fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None]),shine=.2,edge=.2)
# ================================================================ кристаллы
class Gems:
    """друза: L = [(корень, куда, длина, радиус)]; грани разной ширины, на рёбрах фаска, остриё косое. stub — обломки с плоским сколом"""
    def __init__(s,L,cols,n=6,tip=.34,seed=1,lit=.34,stub=False,chamf=.085,edge=0xFFFFFF,deep=.62):
        g=np.random.default_rng(seed);s.n=n;s.tip=tip;s.stub=stub;s.ch=chamf;s.L=[];s.cols=[ramp(c) for c in cols];s.edge=rgb(edge);s.lit=lit;s.deep=deep
        for i,(a,d,l,r) in enumerate(L):
            a=np.array(a,float);d=N_(d);x=N_(np.cross(d,[.31,.2,.93]));y=np.cross(d,x);w0=g.uniform(0,6);A=[w0+(k+g.uniform(-.16,.16))*2*np.pi/n for k in range(n)];s.L.append((a,x,y,d,l,r,A,g.uniform(-.14,.10,n),g.uniform(-.55,.35,n),g.uniform(.80,1.16,n),int(g.integers(len(cols))),N_(g.normal(size=3)*[1,.0,1]+[0,1.5,0])))
    def q_(s,p,i):
        a,x,y,d,l,r,A,wd,sl,_,_,cn=s.L[i];q=[p[k]-F(a[k]) for k in range(3)];D=lambda v:sum(q[k]*F(v[k]) for k in range(3));u,v,t=D(x),D(y),D(d)/F(l);T=1-s.tip;h=[]
        for k in range(s.n):
            b=u*F(np.cos(A[k]))+v*F(np.sin(A[k]));R=r*(1+wd[k])*(.80+.20*np.minimum(t/T,1))
            if not s.stub: tk=np.clip((t-T*(1+.18*sl[k]))/(1-T*(1+.18*sl[k])),-9,9);R=np.where(tk>0,R*(1-tk),R)
            h.append(b-R)
        h=np.sort(np.stack(h),0) if False else np.stack(h);j=h.argmax(0);d1=h.max(0);h2=h.copy();np.put_along_axis(h2,j[None],-9.,0);d2=h2.max(0);ch=(d1+d2)*.5/np.cos(np.pi/s.n)+r*s.ch*np.clip((1-t)/s.tip*1.4,.25,1);o=np.maximum(d1,ch)*(.86 if s.stub else .80);o=np.maximum(o,-t*l-.04)
        if s.stub: c=a+d*l*.80;o=np.maximum(o,sum((p[k]-F(c[k]))*F(N_(d+cn*.55)[k]) for k in range(3))+.010*np.sin(u/r*7)*r*2)
        return o,j,ch>d1,t
    def __call__(s,p): return far_([local(p,a+d*l*.5,l*.5+r*1.15,lambda q,i=i:s.q_(q,i)[0]) for i,(a,x,y,d,l,r,*_) in enumerate(s.L)])
    def mat(s):
        LT=N_([-.35,.80,.50])
        def col(p):
            n=len(p[0]);b=np.full(n,9.);c=np.zeros((n,3),F)
            for i,(a,x,y,d,l,r,A,wd,sl,br,ci,_) in enumerate(s.L):
                o,j,e,t=s.q_(p,i);w=o<b
                if not w.any(): continue
                b[w]=o[w];N=np.array([x*np.cos(q)+y*np.sin(q) for q in A]);k=(br*(.86+.26*(N@LT)))[j[w]];q=[v[w] for v in p];cl=fbm(q[0]*5+i,q[1]*5,q[2]*5,2)-.5;C=s.cols[ci](np.clip(t[w]*.96+.02+.22*cl,0,1))*k[:,None];C=mix(C,s.edge*F(1.),(e[w]*(.42+.40*np.clip(t[w],0,1)))[:,None])
                if s.stub: up=np.clip((t[w]-.66)/.1,0,1);C=mix(C,s.edge,(.35*up)[:,None])
                c[w]=C
            return np.clip(c,0,1)
        m=Mat(col,shine=1.,edge=.25);m.lit=s.lit;return m
def kids(g,L,n=(1,3)):
    """у подножия большого кристалла растут детёныши"""
    o=list(L)
    for a,d,l,r in L:
        for i in range(int(g.integers(*n))): w=g.uniform(0,6.28);e=np.array([np.cos(w),0,np.sin(w)]);o.append((np.array(a)+e*r*1.0,N_(d)*[1,.8,1]+e*g.uniform(.3,.6),l*g.uniform(.26,.44),r*g.uniform(.36,.52)))
    return o
def bounds(L,pad=.05): a=np.array([np.array(q[0])-N_(q[1])*.04 for q in L]);b=np.array([np.array(q[0])+N_(q[1])*q[2] for q in L]);r=max(q[3] for q in L);return np.minimum(a,b).min(0)-r-pad,np.maximum(a,b).max(0)+r*.6+pad
ICE_=[(0x1C56B8,0x2F86E0,0x6CC0FF,0xB4E6FF,0xF2FCFF),(0x2464C8,0x3E9AEE,0x86D2FF,0xC4EEFF,0xFFFFFF),(0x4A30B4,0x7E5CE4,0xAE92FF,0xD2C2FF,0xF8F2FF)]
OBS_=[(0xFFA23A,0xE8507A,0x7A48D0,0x4A3498,0x7E66DC),(0xFF8A2A,0xC83E92,0x6440C4,0x3C2C88,0x6A54C8),(0xFFB04A,0xE8608A,0x8C58DC,0x5640AC,0x9A84F0)]
RIME=dict(A=[((0,-.02,-.05),(.05,1,-.08),1.72,.165),((-.12,-.02,-.24),(-.26,1,-.36),1.18,.118),((.17,-.02,-.22),(.26,1,-.34),1.30,.122)],Bb=[((-.24,-.02,.05),(-.50,1,.10),1.22,.135),((-.40,-.02,.20),(-.95,1,.40),.72,.095)],Cc=[((.26,-.02,.02),(.50,1,.04),1.32,.140),((.44,-.02,-.10),(1.0,1,-.12),.78,.095)],Dd=[((-.06,-.02,.30),(-.16,1,.62),.92,.112),((.20,-.02,.34),(.50,1,.85),.70,.095)])
GLASS=dict(A=[((0,-.03,-.06),(-.06,1,-.10),1.72,.265),((.14,-.03,-.28),(.35,1,-.5),1.05,.165)],Bb=[((-.28,-.03,.0),(-.50,1,.02),1.24,.190),((-.46,-.03,.20),(-1.0,1,.5),.70,.125)],Cc=[((.30,-.03,.0),(.42,1,.06),1.40,.195),((.50,-.03,-.10),(1.1,1,-.2),.74,.125)],Dd=[((.0,-.03,.30),(-.08,1,.5),.92,.165),((.28,-.03,.38),(.7,1,.9),.56,.105)])
def druse(r,LS,cols,seed,**k):
    g=np.random.default_rng(seed);o=[]
    for i,(b,L) in enumerate(LS.items()): K_=kids(g,L);G=Gems(K_,cols,seed=seed+i,**k);lo,hi=bounds(K_);o.append(big(r,b,lambda p,G=G:[(G(p),'g')],dict(g=G.mat()),np.maximum(lo,[-9,-.03,-9]),hi,170*len(K_),.0115,ao=.5,even=.97))
    return o
def rimebed(r,b=B):
    """гранит со снежными шапками, из которого растёт лёд"""
    z=(.27,.20,.25,.18,.24,.21,.26,.19);L=[((np.cos(i*.785+.2)*.60,.05,np.sin(i*.785+.2)*.54+.03),(q,q*.74,q*.87),70+i,dict(n=14)) for i,q in enumerate(z)];H=Heap(L);up=lambda p:(lambda dy:H((p[0],p[1]-dy,p[2])))
    sn=lambda p:np.maximum(np.maximum(H((p[0],p[1]-.060,p[2]))+.022-.030*(fbm(p[0]*7,p[2]*7,3.,2)-.5),.115-p[1]-.05*(fbm(p[0]*9,p[2]*9,1.,2)-.5)),-9)
    return big(r,b,lambda p:[(np.maximum(H(p),-p[1]-.03),'r'),(sn(p),'s')],dict(r=rockmat(0x3E4E68,0x5E7290,0x8CA4C2,None,3,.25,0.),s=snowmat()),(-.92,-.03,-.86),(.92,.36,.90),2600,.0155)
def glassbed(r,b=B):
    """остывшая корка: плиты вокруг, между ними жар"""
    z=(.24,.17,.22,.16,.23,.18,.21,.15,.19);L=[((np.cos(i*.698+.25)*.66,.05,np.sin(i*.698+.25)*.60+.03),(q,q*.60,q*.84),130+i,dict(n=14)) for i,q in enumerate(z)];H=Heap(L)
    f=lambda p:[(np.maximum(H(p),-p[1]-.03),'r'),(np.maximum(egg(p,(0,.0,.03),(.66,.085,.60))+.012*fbm(p[0]*8,p[1]*8,p[2]*8,2),-p[1]-.03),'l')]
    return big(r,b,f,dict(r=rockmat(0x3A3044,0x5C4E64,0x86748C,None,5,.25,0.),l=lavamat()),(-.94,-.03,-.86),(.94,.26,.90),2300,.0155)
def rime_(r): return [('=',i) for i in druse(r,RIME,ICE_,17,n=6,tip=.30,lit=.36)+[rimebed(r)]]
def glass_(r): return [('=',i) for i in druse(r,GLASS,OBS_,29,n=5,tip=.46,lit=.30,chamf=.065,edge=0xD8C8FF)+[glassbed(r)]]
def stubs(r,LS,cols,seed,**k):
    """пенёк друзы: корни кристаллов сколоты, рядом лежат обломки"""
    g=np.random.default_rng(seed);L=[(a,d,min(.40,l*.24)*g.uniform(.8,1.2),q*.98) for q_ in LS.values() for a,d,l,q in q_];G=Gems(L,cols,seed=seed,stub=True,**k);lo,hi=bounds(L);W=[((.40,.06,.36),(1,.14,.6),.40,.062),((-.38,.06,.42),(-.7,.10,1),.36,.056)];G2=Gems(W,cols,seed=seed+3,**k);l2,h2=bounds(W);return [big(r,B,lambda p:[(G(p),'g')],dict(g=G.mat()),np.maximum(lo,[-9,-.03,-9]),hi,1300,.0115,ao=.5,even=.97),big(r,B,lambda p:[(G2(p),'g')],dict(g=G2.mat()),np.maximum(l2,[-9,-.03,-9]),h2,260,.0100,ao=.5,even=.97)]
def shards(r,cols,seed,**k):
    L=[]
    for (d,l,q) in (((.12,1,.05),.62,.115),((-.55,1,.25),.42,.080),((.62,1,-.2),.38,.076)): L.append(((d[0]*.10,-.22,d[2]*.12),d,l,q));L.append(((d[0]*.10,-.20,d[2]*.12),(-d[0]*.4,-1,-d[2]*.4),l*.40,q*.94))
    G=Gems(L,cols,seed=seed,**k);lo,hi=bounds(L);return [big(r,B,lambda p:[(G(p),'g')],dict(g=G.mat()),lo,hi,620,.0085,ao=.5,even=.97)]
# ================================================================ медь
def coppermat():
    A,B_,C,D=(rgb(x) for x in(0x9A3E14,0xE4742A,0xFFAA5C,0xFFE0B0))
    def col(p): n=fbm(p[0]*9,p[1]*9,p[2]*9,3);f=fbm(p[0]*34,p[1]*34,p[2]*34,2);return mix(mix(mix(A,B_,sm(.22,.44,n)[:,None]),C,sm(.46,.66,n)[:,None]),D,(.6*sm(.66,.80,n+.25*(f-.5)))[:,None])
    return Mat(col,shine=.8,edge=1.1)
SLATE=lambda s:rockmat(0x5A6C88,0x8CA0BC,0xBCCBDD,None,s,.25,.35)
MOSSM=Mat(lambda p:mix(mix(rgb(0x2E5526),rgb(0x5E8E34),sm(.32,.56,fbm(p[0]*12,p[1]*12,p[2]*12,3))[:,None]),rgb(0xA4C452),(.7*sm(.56,.72,fbm(p[0]*30,p[1]*20,p[2]*30,2)))[:,None]),shine=.1,edge=.6)
def nuggets(g,L,rough=.35): return Heap([(tuple(c),(k,k*g.uniform(.72,.92),k*g.uniform(.76,.98)),int(g.integers(1e5)),dict(n=15,soft=.24,cut_=(.66,.90),rough=rough,k=.012,rot=E(g.uniform(0,360),g.uniform(-40,40),g.uniform(0,360)))) for c,k in L])
def E(x,y,z):
    from scipy.spatial.transform import Rotation as R;return R.from_euler('xyz',(x,y,z),degrees=True)
def lode(r,b,R_,belt,tris,seed,mal=(),mossy=.60,extra=(),cu=1.):
    """валуны с поясом самородной меди; belt = (центр, высота, наклон, сколько, мельче, крупнее); mal — почки малахита (точка, куда, размер)"""
    g=np.random.default_rng(seed);H=Heap(R_);L=[]
    c,y0,sl,n,k0,k1=belt
    for i in range(n):
        a=6.283*(i+.6*g.random())/n;y=y0+sl*np.sin(a)+g.uniform(-.05,.05);k=g.uniform(k0,k1)*(1.2 if i%3==0 else .85);q=H.hit((c[0],y,c[1]),(np.cos(a),.12,np.sin(a)));L.append((q-N_([np.cos(a),.1,np.sin(a)])*k*.30,k))
        for j in range(2): e=a+g.uniform(-.20,.20);q=H.hit((c[0],y+g.uniform(-.16,.20),c[1]),(np.cos(e),.12,np.sin(e)));L.append((q,k*g.uniform(.32,.52)))
    N=nuggets(g,L+list(extra));Mq=[(np.array(q,float)+(N_(np.cross(N_(n_),[np.sin(i*2.4),.3,np.cos(i*2.4)]))*k*.95 if i else 0),k*(1 if i==0 else g.uniform(.50,.78)),N_(n_)) for q,n_,k in mal for i in range(5)]
    seam=lambda p:np.abs(p[1]-y0-sl*np.sin(np.arctan2(p[2]-c[1],p[0]-c[0]))+.10*(fbm(p[0]*6,p[1]*6,p[2]*6,2)-.5))
    def f(p):
        d=H(p);mo=np.maximum(H((p[0],p[1]-.050,p[2]))+.020-.030*(fbm(p[0]*14,p[2]*14,p[1]*8,2)-.5),(mossy-fbm(p[0]*2.6+seed,p[2]*2.6,p[1]*1.4,2))*.30);d=d+.022*g_(seam(p),.050);o=[(np.maximum(d,-p[1]-.03),'r'),(np.maximum(np.minimum(N(p),np.maximum(H(p)-.006-.022*fbm(p[0]*11,p[1]*11,p[2]*11,2)+.012,(seam(p)-.034*fbm(p[0]*8+3,p[1]*8,p[2]*8,2)*2)*.8)),-p[1]-.03),'c')]
        if mossy<.95: o.append((np.maximum(mo,.10-p[1]),'m'))
        if Mq: o.append((low(*[local(p,q,k*1.1,lambda s,q=q,k=k,n_=n_:ball(s,tuple(q),k)-.0012*np.cos(np.arccos(np.clip(sum((s[j]-F(q[j]))*F(n_[j]) for j in range(3))/np.maximum(ball(s,tuple(q),0),1e-4),-1,1))*12)) for q,k,n_ in Mq]),'g'))
        return o
    def gc(p):
        b=np.full(len(p[0]),9.);t=np.zeros(len(b))
        for q,k,n_ in Mq: e=ball(p,tuple(q),0);w=np.abs(e-k)<b;b[w]=np.abs(e-k)[w];t[w]=np.arccos(np.clip(sum((p[j]-F(q[j]))*F(n_[j]) for j in range(3))/np.maximum(e,1e-4),-1,1))[w]
        return mix(rgb(0x14664E),rgb(0x7CE8BC),(.5-.5*np.cos(t*12))[:,None])
    a=np.array([np.array(q[0])-np.array(q[1])*1.08 for q in R_]+[np.array(q)-k*1.3 for q,k in L+list(extra)]);z=np.array([np.array(q[0])+np.array(q[1])*1.08 for q in R_]+[np.array(q)+k*1.3 for q,k in L+list(extra)]);lo=np.maximum(a.min(0),[-9,-.03,-9])-[.02,0,.02];hi=z.max(0)+.05
    m=dict(r=SLATE(seed),c=coppermat(),m=MOSSM,g=Mat(gc,shine=.7,edge=.5));cell=.0145 if max(hi-lo)>.9 else .0115;o=[big(r,b,f,m,lo,hi,tris[0],cell,only=('r','m')),big(r,b,f,m,lo,hi,tris[1],cell*.86,only=('c',))]
    if Mq: q=np.array([x[0] for x in Mq]);k=max(x[1] for x in Mq);o.append(big(r,b,f,m,q.min(0)-k*1.3,q.max(0)+k*1.3,820,.0080,only=("g",)))
    return o
def crown_(g,p,k):
    p=np.array(p,float);return [(p+np.array(d)*k,k*s*.66) for d,s in(((0,0,0),1.),((.72,.30,.14),.74),((-.64,.20,.30),.68),((.10,.76,-.06),.74),((.02,.10,.80),.62),((-.34,.56,-.52),.55),((.54,.76,.34),.45),((-.42,.62,.36),.40),((.30,.20,-.72),.55))]
def copper_(r):
    g=np.random.default_rng(43);o=[];z=lambda a:dict(rot=E(0,0,a),rough=.40,n=22,cut_=(.68,.92),soft=.12,k=.005)
    o+=lode(r,'A',[((0,.40,-.06),(.50,.54,.46),51,z(6)),((-.16,.66,-.14),(.32,.34,.30),52,z(-14))],((0,-.06),.50,.14,11,.115,.165),(3000,1700),43,mossy=.575)
    K_=nuggets(g,crown_(g,(.10,.84,.02),.300)+[(np.array((.10,.70,.0)),.19),(np.array((.24,.72,.10)),.12)],.25);o.append(big(r,'Dd',lambda p:[(K_(p),'c')],dict(c=coppermat()),(-.30,.50,-.42),(.52,1.36,.44),900,.0115))
    o+=lode(r,'Bb',[((-.56,.20,.12),(.33,.33,.31),53,z(16))],((-.56,.12),.26,.06,7,.088,.128),(1200,760),44,mal=[((-.66,.44,.24),(-.4,1,.5),.092)],mossy=.58)
    o+=lode(r,'Cc',[((.58,.23,.04),(.34,.37,.32),54,z(-12))],((.58,.04),.28,-.07,7,.090,.132),(1200,760),45,mossy=.60)
    o+=lode(r,'Ee',[((.08,.12,.50),(.25,.21,.21),55,z(8))],((.08,.50),.15,.04,5,.058,.082),(800,420),46,mal=[((.30,.12,.50),(.8,.8,.5),.078)],mossy=.99)
    o.append(chips(r,g));return [('=',i) for i in o]
def chips(r,g):
    H=Heap([((np.cos(q)*.84,.04,np.sin(q)*.66+.06),(z,z*.6,z*.8),900+k,dict(n=10)) for k,(q,z) in enumerate(((.7,.13),(2.2,.14),(3.7,.13),(5.2,.14),(4.4,.09)))]);N=nuggets(g,[((np.cos(q)*.82,.045,np.sin(q)*.68+.08),k) for q,k in((1.05,.078),(1.95,.065),(2.75,.075),(.15,.062))]);return big(r,B,lambda p:[(np.maximum(H(p),-p[1]-.03),'r'),(np.maximum(N(p),-p[1]-.03),'c')],dict(r=SLATE(9),c=coppermat()),(-1.0,-.03,-.78),(1.0,.20,.92),1000,.0135)
def copperleft(r):
    g=np.random.default_rng(56);o=lode(r,B,[((0,.06,-.06),(.47,.17,.43),56,{}),((-.52,.05,.12),(.29,.13,.27),57,{}),((.54,.05,.04),(.30,.14,.28),58,{})],((0,-.06),.13,.02,9,.065,.10),(1700,900),56,mossy=.99,extra=[((-.10,.13,.42),.07),((.17,.12,.44),.06),((-.36,.16,-.10),.05)]);return o+[chips(r,g)]
def coppernug(r):
    g=np.random.default_rng(5);K_=nuggets(g,crown_(g,(0,-.08,0),.25),.25);H=Heap([((-.05,-.17,.02),(.21,.10,.18),61,dict(n=12))]);return [big(r,B,lambda p:[(K_(p),'c'),(H(p),'r')],dict(c=coppermat(),r=SLATE(2)),(-.36,-.30,-.34),(.36,.36,.36),1200,.0105)]
# ================================================================ гриб-светляк
INK_=(0x9CFFE4,0x4FE0C4,0x22B4AC,0x168C96,0x0F5F78,0x103E5E)
PR_R=[0,.09,.24,.44,.63,.80,.93,1.01,1.04];PR_Y=[.527,.520,.485,.425,.352,.262,.155,.055,-.035]
class Cap:
    """шляпка: купол с волнистым краем, бороздки к краю, снизу пластинки, по кромке светящийся валик, сверху бородавки"""
    def __init__(s,c,k,tilt=(0,1,0),spots=12,seed=1):
        from scipy.spatial.transform import Rotation as R
        g=np.random.default_rng(seed);s.c=np.array(c,float);s.k=k;s.A=R.align_vectors([N_(tilt)],[[0,1,0]])[0].as_matrix();s.h=g.uniform(0,6.28,3);s.S=[]
        for i in range(spots):
            q=np.sqrt((i+.35)/spots)*.88;e=i*2.39996+.4+g.uniform(-.2,.2);y=np.interp(q,PR_R,PR_Y);n=N_([np.cos(e)*q*.75,.62,np.sin(e)*q*.75]);s.S.append((np.array([np.cos(e)*q,y+.004,np.sin(e)*q]),n,(.150-.075*q)*g.uniform(.80,1.25),g.uniform(0,6)))
    def loc(s,p): q=[(p[i]-F(s.c[i]))/F(s.k) for i in range(3)];return tuple(sum(q[i]*F(s.A[i,j]) for i in range(3)) for j in range(3))
    def geo(s,p): x,y,z=s.loc(p);a=np.arctan2(z,x);r=np.hypot(x,z);w=1+(.030*np.sin(a*2+s.h[0])+.016*np.sin(a*5+s.h[1]))*np.clip(r,0,1.2)**2;y=y-(.030*np.sin(a*3+s.h[2])+.014*np.sin(a*7+s.h[1]))*np.clip(r,0,1.2)**2;return x,y,z,a,r/w
    def __call__(s,p):
        x,y,z,a,r=s.geo(p);top=np.interp(r,PR_R,PR_Y).astype(F);bot=np.interp(r,[0,.15,.60,.93,1.05],[.02,.0,-.045,-.085,-.06]).astype(F);sl=.80
        d=np.maximum(np.maximum((y-top)*sl,bot-y),r-1.035)+.011*(.5+.5*np.cos(a*22))*sm(.50,.95,r)*sm(-.02,.06,y);gi=np.maximum(np.maximum(bot-.075*(.5+.5*np.cos(a*30))*sm(.14,.30,r)*(1-.5*sm(.75,.95,r))-y,y-bot-.02),np.maximum(r-.955,.05-r));ro=np.hypot(r-.985,y+.075)-.040
        sp=low(*[local((x,y,z),c,q*1.2,lambda t,c=c,n=n,q=q,h=h:s.wart(t,c,n,q,h)) for c,n,q,h in s.S]);return [(d*s.k,'cap'),(gi*s.k*.7,'gi'),(ro*s.k,'ri'),(sp*s.k,'sp')]
    def wart(s,t,c,n,q,h): e=[t[i]-F(c[i]) for i in range(3)];u=sum(e[i]*F(n[i]) for i in range(3));v=np.sqrt(np.maximum(sum(w*w for w in e)-u*u,0));a=np.arctan2(e[0]*np.sin(h)+e[2]*np.cos(h),e[0]*np.cos(h)-e[2]*np.sin(h));R=q*(1+.13*np.sin(a*3+h)+.07*np.sin(a*5));return (np.sqrt((v/R)**2+(u/(q*.42))**2)-1)*q*.42
    def mats(s):
        C=ramp(INK_)
        def cc(p): x,y,z,a,r=s.geo(p);n=fbm(p[0]*7,p[1]*7,p[2]*7,3);return C(np.clip(1-r*.96-.16*(n-.5)+.03,0,1))*(.86+.24*(.5-.5*np.cos(a*22))*sm(.45,.95,r)+.10*sm(.4,.8,1-r))[:,None]
        def gc(p): x,y,z,a,r=s.geo(p);return mix(rgb(0x2C9C92),rgb(0xB8FFEC),(.5+.5*np.cos(a*30))[:,None])*(1.05-.35*sm(.3,1.,r))[:,None]
        m=dict(cap=Mat(cc,shine=.7,edge=.35),gi=Mat(gc,shine=.2,edge=.2),ri=Mat(0xA8FFE6,shine=.3,edge=.2),sp=Mat(lambda p:mix(rgb(0xB4F4E0),rgb(0xFCFFF8),sm(.35,.6,fbm(p[0]*20,p[1]*20,p[2]*20,2))[:,None]),shine=.3,edge=.3));m['gi'].lit=.62;m['ri'].lit=.85;m['sp'].lit=.62;return m
def stem_(p,P,R,n=9,w=.05):
    """ножка: вертикальные волокна"""
    t=np.arctan2(p[2]-np.interp(p[1],[q[1] for q in P],[q[2] for q in P]),p[0]-np.interp(p[1],[q[1] for q in P],[q[0] for q in P]));return horn(p,P,R,14)-R[1]*w*np.cos(t*n+p[1]*3)
STEMM=lambda:Mat(lambda p:mix(mix(rgb(0x8FA6A8),rgb(0xE0ECDE),sm(.0,.30,p[1])[:,None]),rgb(0xF8FFF4),sm(.30,.62,fbm(p[0]*26,p[1]*5,p[2]*26,3))[:,None]*.75),shine=.2,edge=.6)
def cap_(r,b,C,tris,cell):
    k=C.k*1.24;lo=C.c-[k,C.k*.36,k];hi=C.c+[k,C.k*.74,k];f=lambda p:C(p);m=C.mats();return [big(r,b,f,m,lo,hi,int(tris*.42),cell,only=('cap',),even=.93),big(r,b,f,m,lo,hi,int(tris*.38),cell,only=('gi','ri'),ao=.4),big(r,b,f,m,lo,hi,len(C.S)*(64 if C.k>.5 else 34),min(cell,C.k*.0150),only=('sp',),ao=.5)]
def roots_(p): 
    L=[horn(p,[(np.cos(a)*.06,.17,np.sin(a)*.06),(np.cos(a)*.22,.08,np.sin(a)*.22),(np.cos(a+.2)*.35,.02,np.sin(a+.2)*.35),(np.cos(a+.1)*.50,-.05,np.sin(a+.1)*.50)],[.115,.078,.048,.012],9) for a in(.2,1.5,2.7,3.9,5.2)];return low(*L)
TINY=((.20,.42,.17,.085),(.33,.44,.11,.065),(-.16,.46,.13,.075),(-.30,-.34,.16,.08),(.34,-.30,.12,.07))
def tinies(p): return low(*[horn(p,[(x,-.03,z),(x*1.01,h*.5,z),(x,h+.02,z)],[.026,.019,.018],4) for x,z,h,k in TINY]),low(*[np.maximum(egg(p,(x,h,z),(k,k*.80,k)),h-.012-p[1]) for x,z,h,k in TINY])
def tinymat(): m=Mat(lambda p:mix(rgb(0x7CF4DC),rgb(0x1A98A0),sm(.08,.20,p[1])[:,None]),shine=.6,edge=.4);m.lit=.45;return m
def shroom_(r):
    C=Cap((.02,1.10,0),.72,(.08,1,.12),13,2);o=[('Cap',C,3400,.0135)]+[(b,Cap((x*1.02,h-.01,z),k,t,7,int(k*90)),900,.0095) for b,x,z,h,k,t in(('S1',.46,.16,.48,.29,(.25,1,.15)),('S2',-.44,.20,.36,.23,(-.3,1,.2)))];L=[]
    for b,c,n,cell in o: L+=[('=',i) for i in cap_(r,b,c,n,cell)]
    P=[(0,.10,0),(-.05,.45,.01),(-.02,.80,0),(.02,1.18,0)];R=[.225,.160,.130,.185]
    def f(p):
        x,y,z=p;a=np.arctan2(z,x);u=np.clip((.90-y)/.24,0,1);rs=.125+.21*u**1.3;w=np.cos(a*8+.6);q=np.hypot(x+.01,z);sk=np.maximum(np.maximum(np.abs(q-rs*(1+.075*w*u))-.011,y-.905),.660+.030*w+.018*np.sin(a*3)-y)*.75;return [(stem_(p,P,R),'st'),(sk,'sk')]
    SK=Mat(lambda p:mix(rgb(0xB8FFEA),rgb(0xF4F8EA),sm(.68,.80,p[1])[:,None])*(.90+.14*np.cos(np.arctan2(p[2],p[0])*8+.6))[:,None],shine=.2,edge=.5);L.append(('=',big(r,'Trunk',f,dict(st=STEMM(),sk=SK),(-.40,.08,-.40),(.40,1.22,.40),1500,.0120)))
    L.append(('=',base_(r)))
    for b,x,z,h in(('S1',.46,.16,.48),('S2',-.44,.20,.36)): Q=[(x,-.04,z),(x*1.05,h*.5,z),(x*1.02,h+.02,z)];L.append(('=',big(r,b,lambda p,Q=Q:[(stem_(p,Q,[.086,.058,.066],7),'st')],dict(st=STEMM()),(x-.13,-.03,z-.13),(x+.15,h+.03,z+.13),260,.0100)))
    return L
def base_(r,b=B,top=None):
    def f(p):
        bu=blend(rod(p,(0,-.05,0),(0,.14,0),.285,.215),roots_(p),.05)-.010*np.cos(np.arctan2(p[2],p[0])*11+p[1]*8);t,c=tinies(p);o=[(np.maximum(bu,-p[1]-.03),'st'),(np.maximum(t,-p[1]-.03),'ts'),(c,'tc')];return o+(top(p) if top else [])
    m=dict(st=STEMM(),ts=Mat(0xDCE8DC,shine=.2),tc=tinymat())
    if top: m['cu']=CUTM()
    return big(r,b,f,m,(-.56,-.03,-.56),(.56,.36,.56),1700 if not top else 1500,.0125)
def CUTM(): m=Mat(lambda p:mix(rgb(0xF4FFF4),rgb(0x7CF0D4),(.5+.5*np.cos(np.hypot(p[0],p[2])*95))[:,None]*.8),shine=.3,edge=.4);m.lit=.5;return m
def shroomleft(r):
    top=lambda p:[(np.maximum(stem_(p,[(0,.02,0),(0,.12,0),(0,.24,0),(0,.34,0)],[.26,.215,.200,.20]),p[1]-.225-.02*np.sin(np.arctan2(p[2],p[0])*3)),'st'),(np.maximum(np.hypot(p[0],p[2])-.165,np.abs(p[1]-.232-.006*np.cos(np.hypot(p[0],p[2])*95))-.012),'cu')]
    o=[base_(r,B,top)]
    for x,z in((.46,.16),(-.44,.20)): o.append(big(r,B,lambda p,x=x,z=z:[(np.maximum(rod(p,(x,-.04,z),(x,.10,z),.082,.060),p[1]-.070),'st'),(np.maximum(ball(p,(x,.072,z),.046),np.abs(p[1]-.073)-.009),'cu')],dict(st=STEMM(),cu=CUTM()),(x-.11,-.03,z-.11),(x+.11,.10,z+.11),130,.0100))
    return o
def shroomcap(r):
    C=Cap((0,0,0),.36,(.08,1,.10),9,9);Q=[(0,-.30,0),(.01,-.12,0),(0,.04,0)];return cap_(r,B,C,1300,.0100)+[big(r,B,lambda p:[(stem_(p,Q,[.100,.075,.085],7),'st')],dict(st=Mat(0xE4EEE2,shine=.2,edge=.6)),(-.13,-.40,-.13),(.13,.05,.13),260,.0100)]
# ================================================================ кактус
class Pipe:
    """ребристая труба по ломаной: место по длине t, угол a вокруг оси и толщина R(t)"""
    def __init__(s,P,R,n,seed=1):
        from kiln import _spline
        P=np.array(P,float);u=np.linspace(0,1,len(P));t=np.linspace(0,1,34);s.X=np.stack([_spline(u,P[:,i],t) for i in range(3)],1);s.R=np.maximum(np.interp(t,u,R),.002);s.n=n;d=np.gradient(s.X,axis=0);s.T=d/np.linalg.norm(d,axis=1)[:,None];U=[];v=N_(np.cross(s.T[0],[0,0,1.]) if abs(s.T[0][2])<.9 else [1.,0,0])
        for T in s.T: v=N_(v-T*(v@T));U.append(v)
        s.U=np.array(U);s.W=np.cross(s.T,s.U);s.L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.X,axis=0),axis=1))];s.st=.122
    def uv(s,p):
        b=np.full(np.shape(p[0]),9.,F);O=[np.zeros(np.shape(p[0]),F) for _ in range(4)]
        for i in range(len(s.X)-1):
            a,c=s.X[i],s.X[i+1];e=c-a;L=e@e;q=[p[k]-F(a[k]) for k in range(3)];t=np.clip(sum(q[k]*F(e[k]) for k in range(3))/F(L),0,1);r=[q[k]-t*F(e[k]) for k in range(3)];d=np.sqrt(sum(v*v for v in r));R=s.R[i]*(1-t)+s.R[i+1]*t;w=d-R<b;b=np.where(w,d-R,b);O[0]=np.where(w,d,O[0]);O[1]=np.where(w,R,O[1]);O[2]=np.where(w,s.L[i]+t*(s.L[i+1]-s.L[i]),O[2]);O[3]=np.where(w,np.arctan2(sum(r[k]*F(s.W[i][k]) for k in range(3)),sum(r[k]*F(s.U[i][k]) for k in range(3))),O[3])
        return O
    def __call__(s,p):
        d,R,l,a=s.uv(p);c=np.abs(np.cos(a*s.n/2));f=.80+.20*c**.75;j=np.round(a*s.n/6.2832);da=(a-j*6.2832/s.n)*R;ph=s.st*(.5*(j%2));k=np.round((l-ph)/s.st);dl=l-ph-k*s.st;ok=(k>0)&(l<s.L[-1]-.05);wo=np.sqrt(da**2+dl**2+(d-R*1.0)**2)-.0165;return (d-R*f)*.82,np.where(ok,wo,.05).astype(F)
    def thorns(s,g,r,b,L=.075,skip=0.):
        """иглы пучками из каждой подушечки"""
        from cacti import spine
        o=[]
        for j in range(s.n):
            for k in range(1,99):
                l=s.st*(.5*(j%2))+k*s.st
                if l>s.L[-1]-.05: break
                if l<skip: continue
                i=min(np.searchsorted(s.L,l),len(s.X)-1);a=j*6.2832/s.n;d=s.U[i]*np.cos(a)+s.W[i]*np.sin(a);e=np.cross(s.T[i],d);q=s.X[i]+d*s.R[i]*.98
                for u,v in((-.6,-.05),(.6,-.05),(0,.62)): o.append(spine(q,q+N_(d+e*u+s.T[i]*v)*L*g.uniform(.75,1.2),.0085,r,b if isinstance(b,str) else b(q)))
        return o
def cactmat(P):
    A,B_,C=rgb(0x1A5636),rgb(0x3EA352),rgb(0xBCEE74)
    def col(p): d,R,l,a=P.uv(p);c=np.abs(np.cos(a*P.n/2));n=fbm(p[0]*8,p[1]*8,p[2]*8,3);return mix(mix(A,B_,sm(.05,.55,c)[:,None]),C,(sm(.62,1.,c)*.85)[:,None])*(.80+.40*n)[:,None]
    return Mat(col,shine=.4,edge=.5)
WOOL=Mat(0xF6EED4,shine=.1,edge=.2)
def glowing(m,k): m.lit=k;return m
def blossom(r,b,c,ax,k,cols,seed=1,tris=420):
    """цветок: два ряда заострённых лепестков чашей, жёлтые тычинки, зелёная чашечка"""
    from whelps import leaf
    c=np.array(c,float);n=N_(ax);x=N_(np.cross(n,[.2,.1,1.]));y=np.cross(n,x);g=np.random.default_rng(seed);L=[]
    for m,l,w,op in((8,1.04,.40,.62),(6,.74,.31,1.45)):
        for i in range(m): a=(i+(.5 if op>1 else 0))*2*np.pi/m+g.uniform(-.08,.08);u=x*np.cos(a)+y*np.sin(a);L.append((c+u*k*.12,N_(u+n*op),n*1.-u*.3,l*k,w*k))
    def f(p):
        pe=low(*[leaf(p,tuple(a),d,up,l,w,.22 if i<8 else -.10) for i,(a,d,up,l,w) in enumerate(L)]);st=low(egg(p,tuple(c+n*k*.22),(k*.15,)*3),*[ball(p,tuple(c+(x*np.cos(q)+y*np.sin(q))*k*.17+n*k*.40),k*.050) for q in np.arange(7)*.898]);ca=blend(ball(p,tuple(c-n*k*.02),k*.24),ball(p,tuple(c-n*k*.16),k*.17),k*.1);return [(pe,'pe'),(st,'st'),(ca,'ca')]
    P_=ramp(cols)
    def pc(p): q=np.stack(p,1)-c;h=q@n;d=np.linalg.norm(q-h[:,None]*n,axis=1);return P_(np.clip(np.hypot(d,h*.9)/k*.98-.06,0,.999))
    R_=k*1.22;return big(r,b,f,dict(pe=glowing(Mat(pc,shine=.4,edge=.4),.36),st=glowing(Mat(0xFFDC4C,shine=.4),.35),ca=Mat(0x5EB04E,shine=.3)),c-R_,c+R_,tris,k*.062,ao=.7)
MAGE=(0xA80E54,0xDC1C76,0xFF2E90,0xFF54A6,0xFF94CC);SUNE=(0xC83C08,0xFF6410,0xFF861C,0xFFA632,0xFFD478)
FLOW=(((0,1.835,.0),(0,1,.15),.235,'Mid',MAGE),((.552,1.385,.04),(.1,1,.2),.185,'ArmL',MAGE),((-.499,1.655,0),(-.1,1,.2),.175,'ArmR',MAGE),((.175,1.58,.13),(.7,.5,.8),.150,'Mid',SUNE),((-.155,1.44,.185),(-.6,.3,1),.140,'Mid',SUNE),((-.05,1.64,-.185),(-.1,.5,-1),.145,'Mid',MAGE),((.105,.82,.262),(.3,.3,1),.135,'Trunk',SUNE))
def ringcut(y,R_,h0=0xDDF4AC,h1=0x98C860): return lambda p:np.maximum(np.hypot(p[0],p[2])-R_,np.abs(p[1]-y-.005*np.cos(np.hypot(p[0],p[2])*70))-.012),Mat(lambda p:mix(rgb(h0),rgb(h1),(.5-.5*np.cos(np.hypot(p[0],p[2])*70))[:,None]),shine=.3,edge=.4)
def footing(r,b=B):
    """низ кактуса: пенёк, который останется, и камни вокруг"""
    P=Pipe([(0,-.08,0),(0,.06,0),(0,.24,0)],[.262,.272,.262],9);c,cm=ringcut(.226,.205);H=Heap([((np.cos(a)*.37,.02,np.sin(a)*.35),(z,z*.7,z*.85),40+i,dict(n=10)) for i,(a,z) in enumerate(((.5,.10),(1.5,.07),(2.6,.11),(4.0,.08),(5.2,.10)))])
    f=lambda p:[(np.maximum(np.maximum(P(p)[0],p[1]-.225),-p[1]-.03),'gr'),(c(p),'cu'),(np.maximum(H(p),-p[1]-.03),'ro')];return big(r,b,f,dict(gr=cactmat(P),cu=cm,ro=rockmat(0x9A6A48,0xC8966A,0xE8C49A,None,3,.2,0.)),(-.52,-.03,-.50),(.52,.27,.50),900,.0125),P
def bloom_(r,g):
    """отдаёт (очередь, иглы, труба ствола): вес ствола делится между двумя костями по высоте"""
    T=Pipe([(0,.20,0),(0,.60,0),(0,1.0,0),(0,1.35,0),(0,1.62,0),(0,1.80,0),(0,1.86,0)],[.256,.276,.268,.250,.200,.115,.012],9);A=Pipe([(.18,.72,0),(.36,.71,.015),(.50,.76,.03),(.565,.92,.04),(.568,1.16,.04),(.556,1.34,.04),(.552,1.41,.04)],[.115,.134,.146,.150,.136,.088,.010],7);B_=Pipe([(-.16,1.12,0),(-.32,1.11,0),(-.45,1.17,0),(-.51,1.32,0),(-.512,1.50,0),(-.502,1.62,0),(-.498,1.68,0)],[.100,.116,.126,.130,.114,.072,.010],7);o=[];S_=[]
    c,cm=ringcut(.205,.205)
    for P,b,lo,hi,n in((T,'T',(-.31,.19,-.31),(.31,1.90,.31),2500),(A,'ArmL',(.12,.54,-.16),(.75,1.46,.22),1050),(B_,'ArmR',(-.68,.95,-.17),(-.10,1.72,.17),900)):
        f=(lambda p,P=P:(lambda q:[(q[0] if P is not T else np.maximum(q[0],.212-p[1]),'gr'),(q[1],'wo')]+([(c(p),'cu')] if P is T else []))(P(p)));o.append((b,big(r,'Trunk' if b=='T' else b,f,dict(gr=cactmat(P),wo=WOOL,cu=cm),lo,hi,n,.0125)))
        S_+=P.thorns(g,r,(lambda q:'Trunk' if q[1]<1. else 'Mid') if b=='T' else b,.080,.06 if b!='T' else .0)
    ft,FP=footing(r);o.append(('=',ft));S_+=FP.thorns(g,r,B,.070,.10)
    for i,(c_,a,k,b,co) in enumerate(FLOW): o.append(('=',blossom(r,b,c_,a,k,co,i+3,460 if k>.13 else 330)))
    return o,S_
def bloomleft(r,g): ft,P=footing(r);return [ft,blossom(r,B,(.40,.045,.24),(.2,1,.3),.115,MAGE,4,330)],P.thorns(g,r,B,.070,.10)
def bloomfruit(r,g):
    """плод: малиновый бочонок с подушечками игл и цветком"""
    P=Pipe([(0,-.29,0),(0,-.20,0),(0,-.04,0),(0,.12,0),(0,.21,0),(0,.235,0)],[.02,.130,.200,.180,.115,.04],8);P.st=.095;A,B_,C=rgb(0x8E1040),rgb(0xE8407E),rgb(0xFFA0C0)
    def col(p): d,R,l,a=P.uv(p);c=np.abs(np.cos(a*P.n/2));return mix(mix(A,B_,sm(.0,.5,c)[:,None]),C,(sm(.6,1.,c)*.7)[:,None])*(.85+.3*fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None]
    return [big(r,B,lambda p:(lambda q:[(q[0],'gr'),(q[1],'wo')])(P(p)),dict(gr=Mat(col,shine=.6,edge=.6),wo=WOOL),(-.24,-.32,-.24),(.24,.26,.24),900,.0100),blossom(r,B,(0,.225,0),(.05,1,.1),.170,SUNE,5,380)],P.thorns(g,r,B,.055)
