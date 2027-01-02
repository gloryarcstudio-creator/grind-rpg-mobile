"""Ёлки, пни и брёвна. Ствол, пень и бревно отлиты по формулам; лапа ели это дуга с веточками хвои по бокам, как у настоящей ели, сверху мягкая подушка снега.
conifers.py [pine0 pine1 snowpine0 snowpine1 stump0 fir left_fir loot_fir]; потом shades.py pine0 …, lean.py fir, press.py."""
import sys,os
from concurrent.futures import ProcessPoolExecutor
import numpy as np,colossi
from kiln import *
from critters import big
from props import S,RG,V,M,hx,shade_
F=np.float32
B='Body'
nz=lambda v:v/(np.linalg.norm(v)+1e-9)
SPRIG=((0,0,.55),(.26,-.86,.74),(.58,-.92,.94),(1.,0,1.22),(.58,.92,1.06),(.26,.86,.86))   # веточка хвои: ромб с широким концом, согнут по жилке
TONE='pine'
def sprig(s,p,d,up,L,W,col,k,n,w0,w1,fold=.35):
    x=nz(np.cross(d,up));u=np.cross(x,d)
    s.add([p+d*L*a+x*L*W*b-u*L*W*abs(b)*fold for a,b,_ in SPRIG],[n]*6,[shade_(col,k*c,TONE) for *_,c in SPRIG],[1-w0*(1-a)-w1*a for a,*_ in SPRIG],[[0,1,2],[0,2,3],[0,3,4],[0,4,5]])
def puffy(s,A,X,R,H_,lo,hi,sway,rows=4,sides=8):
    """подушка снега вдоль дуги A(t): скруглённый валик, мягкая тень по краю. R(t) полуширина, H_(t) толщина"""
    v=[];c=[];n=[];w=[];f=[];T=.5-.5*np.cos(np.linspace(0,np.pi,rows+2))
    for t in T:
        e=(np.clip(1-np.abs(2*t-1)**2.6,0,1))**.5;p,tan=A(t),nz(A(min(t+.02,1))-A(max(t-.02,0)));x=nz(np.cross(tan,V(0,1,0)));u=nz(np.cross(x,tan))
        for j in range(sides//2+1):
            a=np.pi*j/(sides//2);y=np.sin(a);v.append(p+x*np.cos(a)*R(t)*e+u*(y*H_(t)*e-.012));m=nz(x*np.cos(a)*.62+u*(y+.45)+tan*(2*t-1)*.5+V(0,.25,0));n.append(m);q=np.clip(y*1.25*e,0,1);c.append((lo*(1-q)+hi*q)*(.74+.26*min(1,t*1.8)));w.append(1-sway*(.3+.7*t))
    k=sides//2+1
    for i in range(rows+1):
        for j in range(k-1): a,b,d_,e_=i*k+j,i*k+j+1,(i+1)*k+j,(i+1)*k+j+1;f+=[[a,b,d_],[b,e_,d_]]
    s.add(v,n,c,w,f)
def paw(s,p,d,L,W,droop,cols,k,sway,rng,snow=0.,turn=0.,pairs=4,tip=.0,down=0.):
    """еловая лапа: дуга d длиной L, по ней пары веточек; pairs пар и одна на конце"""
    cold=nz(np.cross(d,V(0,1,0)));A=lambda t:p+d*L*t*(1-.12*t*t)+V(0,L*(.16*t-droop*t*t+.42*droop*t**4),0);base,young=cols
    for i in range(1 if snow else 0,pairs+1):
        t=.16+.84*(i/pairs)**.92*.80;q=A(t);T=nz(A(min(1,t+.05))-A(t-.05));lit=(.52+.66*t)*k;wd=W*np.interp(t,[0,.2,.5,.8,1],[.7,1.,1.02,.78,.55]);col=base*(1-tip*t*t)+young*tip*t*t
        n0=nz(d*.50+V(0,.80,0))
        for sg in(1,-1):
            a=np.radians(46-14*t)+rng.uniform(-.10,.10);x=cold*sg;D=nz(T*np.cos(a)+x*np.sin(a)-V(0,.20+.25*(1-t),0));up=nz(V(0,1,0)+x*.35+d*.15);sprig(s,q-D*.02,D,up,wd*rng.uniform(.92,1.14)*1.42,.205,col*rng.uniform(.94,1.06),lit*(.94+.12*rng.random()),nz(n0+x*.42),sway*t,sway*min(1,t+.2))
        if i==pairs: sprig(s,A(t),nz(T-V(0,.12,0)),V(0,1,0),wd*1.75,.19,base*(1-tip)+young*tip,lit*1.06,n0,sway*t,sway)
    if snow:
        lo,hi=hx(0x92B4E2),hx(0xF6FAFF);z=rng.uniform(.85,1.15);t0,t1=.12,rng.uniform(.84,.96);puffy(s,lambda t:A(t0+(t1-t0)*t)+V(0,.045+.025*t,0),None,lambda t:W*(.58+.42*np.sin(np.pi*min(1,.08+t*.92)))*z,lambda t:snow*(.70+.45*np.sin(np.pi*t))*z,lo,hi,sway)
def bark(a=0x7A5036,b=0x3A2418,f=7.):
    """кора: длинные чешуи вдоль ствола"""
    A,B_=rgb(a),rgb(b)
    def h(p): t=np.arctan2(p[0],p[2]);w=.5*np.sin(p[1]*9+t*3)+.3*np.sin(p[1]*23+t*5);return np.abs(np.sin(t*f*.5+w))**.6
    return Mat(lambda p:mix(B_,A,(.15+.85*h(p)*(.7+.5*fbm(p[0]*7,p[1]*3,p[2]*7,2)))[:,None]),shine=.08,edge=.6),h
def bole(H,r0,r1,roots=5,seed=0,flare=1.,lean=.02,bh=None,y1=None,reach=None):
    """ствол с корнями; r0 у земли, r1 у макушки"""
    g=np.random.default_rng(seed+50);Q=[(a0+g.uniform(-.2,.2),g.uniform(.85,1.2)) for a0 in np.arange(roots)*2*np.pi/roots];y1=y1 or H*.93
    if reach: Q=[(a+g.uniform(-.28,.28),g.uniform(*reach)) for a,_ in Q]      # короткие корни разной длины: сверху пень не похож на звезду
    def f(p):
        t=np.clip(p[1]/y1,0,1);cx=lean*np.sin(t*4);R=r0+(r1-r0)*t**.7+r0*.55*flare*np.exp(-np.maximum(p[1],0)/.10);r=np.hypot(p[0]-cx,p[2]);d=np.maximum(r-R-(np.minimum(.13*R,.034)*(bh(p)-.35) if bh else 0),np.maximum(p[1]-y1,-.06-p[1]))*.85
        for a,k in Q: u=(np.sin(a),np.cos(a));d=blend(d,horn(p,[(u[0]*r0*.6,.17*flare,u[1]*r0*.6),(u[0]*r0*1.7*k,.055,u[1]*r0*1.7*k),(u[0]*r0*2.7*k,-.02,u[1]*r0*2.7*k),(u[0]*r0*3.2*k,-.07,u[1]*r0*3.2*k)],[r0*.55,r0*.42,r0*.26,.01],7),r0*.35)
        return d
    return f
PINE=((0x2E5E46,0x3A7050,0x27523F),0x94BE66);SNOWY=((0x2A6460,0x33746C,0x245650),0x7FC2AC)
def spruce(name,H,seed,cols=PINE,snow=0.,tiers=7,wide=1.22,low_=.62):
    rng=np.random.default_rng(seed);s=S();bm,bh=bark();i=big(RG,B,lambda p,t=bole(H,.15,.05,5,seed,bh=bh,y1=1.05):[(t(p),'bk')],dict(bk=bm),(-.62,-.08,-.62),(.62,1.1,.62),260,.030,.06);m=colossi.pour([i])[0];m.calm=0.;s.mesh([m],.0)
    base=[hx(c) for c in cols[0]];young=hx(cols[1]);a0=rng.uniform(0,6.28);L_=[]
    for t in range(tiers):
        u=t/(tiers-1);y=low_+(H-.40-low_)*u**.86;R_=wide*(1-u)**.80+.24;n=int(round(7.4-2.6*u));a0+=np.pi/n+rng.uniform(-.15,.15);L_.append((u,y,R_,n,a0))
    # тёмная сердцевина ярусами: сквозь ветки не видно пустоты
    for u,y,R_,n,a in L_:
        k=2*n;v=[V(0,y+.30-.10*u,0)];q=R_*(.60+.12*u);z=lambda j:1+(.16 if j%2==0 else -.20);v+=[V(np.cos(j*np.pi/n+a)*q*z(j),y+.02-.46*q*z(j)*(1-.3*u),np.sin(j*np.pi/n+a)*q*z(j)) for j in range(k)];nn=[V(0,1,0)]+[nz(z*V(1,0,1)+V(0,.6,0)) for z in v[1:]];s.add(v,nn,[shade_(base[2],.34,'pine')]+[shade_(base[2],.62 if j%2==0 else .44,'pine') for j in range(k)],[1-.1*u]*(k+1),[[0,1+(j+1)%k,1+j] for j in range(k)])
    for u,y,R_,n,a in L_:
        for lay in range(2):
            m=n if lay==0 else max(3,n-1)
            for k in range(m):
                b=a+(k+.5*lay)/m*2*np.pi+rng.uniform(-.09,.09);d=V(np.cos(b),0,np.sin(b));L=R_*(1-.28*lay)*rng.uniform(.90,1.10);on=snow and (lay==1 or rng.random()<.85)
                paw(s,V(0,y+.17*lay,0)+d*.04,d,L,(.30-.10*u)*(1. if lay==0 else .92),.62-.10*lay-.18*u,(base[rng.integers(3)],young),(.70+.40*u)*(.94+.12*rng.random()+.10*lay),.5*(.3+.7*u),rng,snow*(1-.25*u) if on else 0.,pairs=(5 if u<.60 and lay==0 else 4 if u<.8 else 3)-(1 if snow and lay else 0),tip=.55 if not snow else .30)
    q=V(0,H-.30,0)
    for k in range(5): b=k*2*np.pi/5+.3;d=V(np.cos(b),0,np.sin(b));paw(s,q+V(0,.10,0),d,.30,.14,.95,(base[k%3],young),1.12,.5,rng,0.,pairs=2,tip=.6)
    for k in range(4): b=k*np.pi/2;d=V(np.cos(b),0,np.sin(b));sprig(s,q+V(0,.10,0),nz(V(0,1,0)+d*.13),d,.44,.13,base[k%3]*.6+young*.4,1.1,nz(d+V(0,.7,0)),.5,.55)
    if snow:
        for z in(0,1): puffy(s,lambda t:q+V(.13-.26*t,.12+.05*np.sin(np.pi*t),0)*V(1-z,1,0)+V(0,0,(.13-.26*t)*z),None,lambda t:.085,lambda t:.07,hx(0x92B4E2),hx(0xF6FAFF),.5,rows=3)
    return s.save(name)
# --- пни, брёвна, стволы ---
import props as PR
def rings(lo=0xC08A50,hi=0xF0CC92,n=5.,r=.30):
    """спил с годовыми кольцами: r — радиус спила, центр чуть сбит"""
    A,B_=rgb(lo),rgb(hi);w=lambda u,v:np.hypot(u-.06*r,v+.05*r)/r+.035*np.sin(np.arctan2(u,v)*3+1)+.02*np.sin(np.arctan2(u,v)*7)
    return (lambda u,v:.5+.5*np.cos(w(u,v)*n*2*np.pi)),(lambda h:mix(A,B_,(.15+.85*h)[:,None]))
def pour(i): m=colossi.pour([i])[0];m.calm=0.;return m
def stub(h,r,roots,seed,tris,cell,spl=.2,cols=(0x8A5C3E,0x44291C),b=B,H=None,flare=1.,cut=1.,reach=None):
    """пень: кора бороздами, корни, спил с кольцами и отщеп на краю; h высота, r радиус спила"""
    bm,bh=bark(*cols);tr=bole(h,r*1.04,r,roots,seed,flare,0.,bh,y1=h,reach=reach);R1=r*.86;g,cl=rings(r=R1,n=4.5);sp=np.array([-.28*r/.33,h,-.80*r])
    def f(p):
        rr=np.hypot(p[0],p[2]);o=[(tr(p),'bk'),(np.maximum(rr-R1,np.abs(p[1]-h)-.012-.012*g(p[0],p[2])*sm(1.,.7,rr/R1))*.8,'cu')]
        if spl: q=horn(p,[(sp[0],h-.10,sp[2]*.98),(sp[0]*1.05,h+spl*.55,sp[2]*1.02),(sp[0]*1.2,h+spl,sp[2]*1.10)],[r*.24,r*.15,.006],7);o.append((q,'sp'))
        return o
    m=dict(bk=bm,cu=Mat(lambda p:cl(g(p[0],p[2])),shine=.12,edge=.5),sp=Mat(cloudy(0xDCA868,0x9A6238,9),shine=.1,edge=.7));w=r*4.4
    return big(H or RG,b,f,m,(-w,-.08,-w),(w,h+(spl or 0)+.05,w),tris,cell,.05)
def stump0():
    """пень: корни короткие и уходят в мох, на спиле кольца, сбоку мухоморы, у земли папоротник и трава"""
    import fungi as F;from flora import base,fern,G as GR
    rng=np.random.default_rng(5);s=S();m=pour(stub(.50,.335,7,11,1900,.018,.24,(0x9A6A46,0x4C3022),flare=1.35,reach=(.34,.66)));s.mesh([m],0.);ms=[]
    F.toadstool(ms,rng,(.52,.03,.26),.17,.125,(.03,.02),14,8);F.toadstool(ms,rng,(.66,.0,.08),.11,.085,(.03,.0),12,6);F.toadstool(ms,rng,(.44,.02,.46),.085,.068,(.0,.03),10,5,open_=.8);s.mesh(ms,.4,sway=lambda v:1-PR.KEEP,dist=.3)
    PR.moss(s,rng,[x for x in PR.upper(m,rng,900,.05) if x[0][1]<.40 and x[0][0]<.2],8,.17,PR.MOSS_,'green',.10)
    for a,l,n in((2.5,.30,6),(4.1,.26,5),(5.6,.24,5)): base(s,V(np.cos(a)*.52,0,np.sin(a)*.52),n,l,.17,GR,rng,.75)
    return s.save('stump0')
def trunk_x(L,r,seed,tris,cell,cols=(0x8A5C3E,0x44291C),bend=.0,taper=.12,stubs=()):
    """бревно вдоль X с корой, спилами и обрубками сучьев: [(начало, конец, радиус)]"""
    bm,bh=bark(*cols,f=8.);R1=r*.88;g,cl=rings(r=R1,n=4.);cy=lambda x:bend*np.cos(x/L*1.5)
    def f(p):
        y,z=p[1]-cy(p[0])-r,p[2]-bend*np.sin(p[0]/L*2);R=r*(1-taper*(p[0]/L)*.5);rr=np.hypot(y,z);q=(y,p[0]+3.,z);o=[(np.maximum(rr-R-.13*r*(bh(q)-.35),np.abs(p[0])-L)*.85,'bk'),(np.maximum(rr-R1*R/r,np.abs(p[0])-L-.012-.010*g(y,z)*sm(1.,.7,rr/R1))*.8,'cu')]
        for a,b_,k in stubs:
            a,b_=np.array(a),np.array(b_);d=(b_-a)/np.linalg.norm(b_-a);e=(p[0]-b_[0])*d[0]+(p[1]-b_[1])*d[1]+(p[2]-b_[2])*d[2];w=rod(p,tuple(a),tuple(b_+d*.1),k*1.25,k);o.append((np.maximum(w,e),'bk'));o.append((np.maximum(w+k*.20,np.abs(e)-.010),'c2'))
        return o
    m=dict(bk=bm,cu=Mat(lambda p:cl(g(p[1]-cy(p[0])-r,p[2]-bend*np.sin(p[0]/L*2))),shine=.12,edge=.5),c2=Mat(cloudy(0xF0CC92,0xC89458,9),shine=.1,edge=.6))
    return big(RG,B,f,m,(-L-.06,-.06,-r*1.7),(L+.06,r*2+.42*(len(stubs)>0)+bend,r*1.7+.2),tris,cell,.05)
def log():
    rng=np.random.default_rng(15);s=S();m=pour(trunk_x(.82,.185,3,1500,.020,bend=.035,stubs=[((-.10,.33,.05),(.0,.56,.17),.036),((.45,.32,-.06),(.53,.46,-.15),.040)]));s.mesh([m],0.);import fungi as F;ms=[];F.boletes(ms,rng,((-.37,.365,.10,.085,.085),(-.22,.385,.02,.065,.068),(-.30,.375,-.06,.05,.052),(-.12,.38,.08,.035,.042)));s.mesh(ms,.4,sway=lambda v:1-PR.KEEP,dist=.25);PR.moss(s,rng,PR.upper(m,rng,560,.45),3,.23,PR.MOSS_,'green',.12);return s.save('log')
WOOD=[(0x7E5A44,0x3E281E),(0x7A5448,0x3A2420),(0xF2EDE4,0xB9AFA6),(0x745A42,0x382A1E),(0x86705A,0x42342A)]
def tree(i,s,rng,h,bl,r):
    """ствол и ветви лиственного дерева; зовётся из props.tree вместо нарисованных трубок"""
    top=V(.36*r,h*.62,0);bm,bh=bark(*WOOD[i],f=6.)
    if i==2:                                 # берёза: белый ствол, а у земли и на корнях тёмная грубая кора
        A_,D_=cloudy(0xF6F1E8,0xCFC6BC,3.),cloudy(0x6E5C50,0x3C3232,9.);bh=lambda p:0*p[0]
        def skin(p): a=np.arctan2(p[2],p[0]);t=sm(.46,.20,p[1]+.09*np.sin(a*5+1)+.05*np.sin(a*11))[:,None];return A_(p)*(1-t)+D_(p)*t
        bm=Mat(skin,shine=.15,edge=.5)
    tr=bole(h,r*1.02,r*.55,5,20+i,1.05,.05 if i!=2 else .03,bh,y1=h)
    def f(p):
        d=tr(p)
        for c,k in bl: d=blend(d,horn(p,[tuple(top*V(1,.72,1)),tuple((top+c)/2+V(0,.04,0)),tuple(np.array(c)*V(.92,1,.92))],[r*.62,r*.45,r*.16],8),.05)
        return [(d,'bk')]
    w=max(abs(np.array(c)[[0,2]]).max() for c,_ in bl)+.12;m=pour(big(RG,B,f,dict(bk=bm),(-w,-.08,-w),(w,h+.12,w),700,.026,.06));s.mesh([m],0.)
class Limb:
    """то же, что S, но складывает куски на кости оснастки: им пользуются веточки и лапы ели под рубку"""
    def __init__(s,r,b): s.r,s.b,s.o=r,b,[]
    def add(s,v,n,c,a,f):
        v,f,n,c=np.array(v,float),np.array(f,int),np.array(n,float),np.array(c,float);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(w*n[f].sum(1)).sum(1)<0;f[bad]=f[bad][:,[0,2,1]];n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;s.o.append(M(v,f,c[f].mean(1),PR.wrow(s.r,len(v),s.b),None,30,n[f],c[f]))
def belly(s,p,d,L,W,droop,col):
    """тёмный испод лапы: срубленную ель видно и снизу"""
    x=nz(np.cross(d,V(0,1,0)));A=lambda t:p+d*L*t*(1-.12*t*t)+V(0,L*(.16*t-droop*t*t+.42*droop*t**4)-.035,0);v=[A(0),A(.45)+x*W,A(1.),A(.45)-x*W];s.add(v,[V(0,-.8,0)+d*.6]*4,[np.clip(col*k,0,1) for k in(.62,.95,1.15,.95)],[1.]*4,[[0,1,2],[0,2,3]])
FIR=((0x3A8A42,0x4A9A46,0x317C40),0xA6D868)
def fir():
    """ель под рубку: те же кости и движения, что были, лапы как у елей леса, только светлее"""
    global TONE;TONE='green';from growths import mkrig,tree_clips,save
    r=mkrig(dict(Body=(None,(0,0,0)),Trunk=('Body',(0,.34,0)),Mid=('Trunk',(0,1.28,0)),Top=('Mid',(0,2.02,0)),L0=('Trunk',(.10,1.12,0)),L1=('Mid',(-.08,1.66,0)),L2=('Trunk',(-.10,1.12,0)),L3=('Mid',(.08,1.66,0))));rng=np.random.default_rng(11);H=2.95;bm,bh=bark(0x9A6844,0x4C2E1E);o=[]
    i0=stub(.33,.128,5,7,620,.013,0,(0x9A6844,0x4C2E1E),'Body',r,1.25);i1=big(r,'Trunk',lambda p,t=bole(3.,.128,.10,0,1,0.,.0,bh,y1=1.30):[(np.maximum(t(p),.335-p[1]),'bk'),(np.maximum(np.hypot(p[0],p[2])-.112,np.abs(p[1]-.335)-.008),'cu')],dict(bk=bm,cu=Mat(cloudy(0xF0CC92,0xC89458,9),shine=.1,edge=.5)),(-.25,.28,-.25),(.25,1.35,.25),260,.016,.05)
    c=colossi.pour([i0,i1])
    for m in c: m.calm=0.
    o+=c;L=lambda b,G={}:G.setdefault(b,Limb(r,b));base=[hx(q) for q in FIR[0]];young=hx(FIR[1]);T=6;a0=0
    o.append(PR.rod(r,[V(0,1.26,0),V(0,2.05,0)],[.10,.05],0x6A4833,'Mid',6,crease=30))
    for t in range(T):
        u=t/(T-1);y=.98+(H-1.34)*u**.90;R_=.98*(1-u)**.84+.20;n=int(round(7.2-2.8*u));bn='Trunk' if y<1.25 else 'Mid' if y<2. else 'Top';a0+=np.pi/n+rng.uniform(-.15,.15);l=Limb(r,bn);o.append(l);k=2*n;q=R_*(.60+.12*u);z=lambda j:1+(.16 if j%2==0 else -.20)
        v=[V(0,y+.28-.10*u,0)]+[V(np.cos(j*np.pi/n+a0)*q*z(j),y+.02-.46*q*z(j)*(1-.3*u),np.sin(j*np.pi/n+a0)*q*z(j)) for j in range(k)];nn=[V(0,1,0)]+[nz(e*V(1,0,1)+V(0,.6,0)) for e in v[1:]];cc=[shade_(base[2],.34,'pine')]+[shade_(base[2],.62 if j%2==0 else .44,'pine') for j in range(k)];F_=[[0,1+(j+1)%k,1+j] for j in range(k)]
        l.add(v,nn,cc,None,F_);l.add([e-V(0,.02,0) for e in v],[e*V(1,-1,1)-V(0,1,0) for e in nn],[np.clip(e*2.1,0,1) for e in cc],None,F_)
        for lay in range(2):
            m=n if lay==0 else max(3,n-1)
            for j in range(m):
                b=a0+(j+.5*lay)/m*2*np.pi+rng.uniform(-.09,.09);d=V(np.cos(b),0,np.sin(b));LL=R_*(1-.28*lay)*rng.uniform(.90,1.10);bb=bn if lay or t>3 else 'L%d'%((t//2)+(0 if (np.cos(b)>0)==(t<2) else 2));l=Limb(r,bb);o.append(l);p=V(0,y+.15*lay,0)+d*.04;W=(.27-.09*u)*(1. if lay==0 else .92);dr=.62-.10*lay-.18*u
                paw(l,p,d,LL,W,dr,(base[rng.integers(3)],young),(.70+.34*u)*(.94+.12*rng.random()+.10*lay),0.,rng,0.,pairs=4 if u<.55 and lay==0 else 3,tip=.60)
                if lay==0: belly(l,p,d,LL,W*.9,dr,base[2])
    q=V(0,H-.30,0);l=Limb(r,'Top');o.append(l)
    for k in range(5): b=k*2*np.pi/5+.3;d=V(np.cos(b),0,np.sin(b));paw(l,q+V(0,.10,0),d,.28,.13,.95,(base[k%3],young),1.14,0.,rng,0.,pairs=2,tip=.65)
    for k in range(4): b=k*np.pi/2;d=V(np.cos(b),0,np.sin(b));sprig(l,q+V(0,.08,0),nz(V(0,1,0)+d*.13),d,.40,.14,base[k%3]*.5+young*.5,1.12,nz(d+V(0,.7,0)),0.,0.)
    for k in range(9):
        u=rng.uniform(.10,.80);a=rng.uniform(0,6.28);y=.98+(H-1.24)*u;R_=(.92*(1-u)**.88+.1)*.84;p=V(np.cos(a)*R_,y-.36*R_-.02,np.sin(a)*R_);b='Trunk' if y<1.25 else 'Mid' if y<2. else 'Top';o.append(PR.rod(r,[p,p-V(0,.05,0),p-V(0,.12,0),p-V(0,.18,0)],[.020,.055,.046,.006],[0xB9793A,0xE09A45,0xC98338],b,7,crease=60))
    from sculpt import flatl
    m=M.join([x for l in o for x in(l.o if isinstance(l,Limb) else [l])]);save('fir',r,m,tree_clips(r,dict(Trunk=1.3,Mid=1.7,Top=2.6),16),H);return 'fir',len(m.f),[len(x.f) for x in c]
def left_fir():
    rng=np.random.default_rng(8);s=S();m=pour(stub(.335,.128,5,7,900,.012,.14,(0x9A6844,0x4C2E1E),flare=1.25));s.mesh([m],0.);return s.save('left_fir')
def loot_fir():
    global TONE;TONE='green'
    rng=np.random.default_rng(3);s=S();m=pour(trunk_x(.36,.140,3,1100,.0125,(0xA87048,0x52321F),.0,.06,[((-.10,.20,.03),(-.055,.375,.075),.036)]));m.v=m.v-V(0,.14,0);s.mesh([m],0.)
    for d,k in((V(.55,.0,.45),1.05),(V(-.10,0,.75),.95),(V(.75,0,-.30),1.12)): paw(s,V(.13,.12,-.02),nz(d),.34,.13,.25,(hx(FIR[0][0]),hx(FIR[1])),k,0.,rng,0.,pairs=3,tip=.6)
    return s.save('loot_fir')
JOBS=dict(pine0=lambda:spruce('pine0',3.3,200),pine1=lambda:spruce('pine1',3.65,201,tiers=8),snowpine0=lambda:spruce('snowpine0',3.3,250,SNOWY,.12),snowpine1=lambda:spruce('snowpine1',3.65,251,SNOWY,.12,tiers=8),stump0=stump0,log=log,fir=fir,left_fir=left_fir,loot_fir=loot_fir,**{f'tree{i}':(lambda i=i:PR.tree(i)) for i in range(5)})
def one(n):
    try: return JOBS[n]()
    except Exception as e: import traceback;return ''.join(traceback.format_exception(e))[-1300:]
if __name__=='__main__':
    for n in sys.argv[1:] or JOBS: print(one(n))
