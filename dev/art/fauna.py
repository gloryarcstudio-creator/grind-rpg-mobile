"""Звери вблизи: головы, уши, ноги и лапы описаны формулами и отлиты (colossi.shoot и pour), туловище остаётся гибким, шерсть ложится прядями shag.
Чертёж каждого зверя в метрах при росте z=1, крупнее он становится сдвигом place; внутри формы считаются вдвое крупнее (K), чтобы тени и потёртость были того же порядка, что у боссов."""
from colossi import *
from colossi import _one
import colossi,os
from tyrants import mirror,g_
from ursine import ramp,V3,BONE_
from fur import hue,unit
K=2.2
X_=lambda p:(np.abs(p[0]),p[1],p[2])
from scipy.spatial.transform import Rotation as Rot_
SOFT=int(os.environ.get('SOFT','1'))
def rc(h): return rgb(h) if isinstance(h,int) else np.asarray(h,F)
def zoom(m):
    """материал, нарисованный в метрах, на увеличенном чертеже"""
    n=Mat(m.color,m.shine,m.metal,m.rise,m.deep,m.glow,m.ice,m.edge,m.rough,m.spark,m.haze);n.__dict__.update({k:v for k,v in m.__dict__.items() if k not in('color','rise','glow')});d=lambda p:tuple(q/K for q in p)
    if callable(m.color): n.color=lambda p,f=m.color:f(d(p))
    if m.rise is not None: n.rise=lambda p,f=m.rise:f(d(p))*K
    if callable(m.glow): n.glow=lambda p,f=m.glow:f(d(p))
    return n
def piece(H,bone,f,m,lo,hi,tris,cell,z=1.,colour=.05,shift=(0,0,0),**k):
    """кусок зверя в очередь: f и m в метрах при z=1; shift переносит чертёж целиком (овечья голова сделана по козьей)"""
    A=np.eye(3)*z/K;g=lambda p:[(d*K,n) for d,n in f(tuple(q/K for q in p))]
    colossi.JOBS.append(((H,bone,g,{n:zoom(v) for n,v in m.items()},(A,V3(*shift)*z),np.array(lo,float)*K,np.array(hi,float)*K,tris,cell*K,colour),dict(dict(bury=.03,even=.88,tone=.22,ao=.9),**k)));return len(colossi.JOBS)-1
def lock3(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.75,even=0.):
    """клок шерсти для обычного зверя: три выпуклые пряди из одного корня, вдвое легче, чем ursine.shag"""
    d=unit(d-n*(d@n));x=np.cross(n,d);j=np.sin(p@np.array([91.,57.,73.]));j2=np.sin(p@np.array([37.,83.,41.]));v=[];f=[];C=[];N=[]
    for s,l,w,U,Wd in((0,1.,.60,(0,.42,.78),(.82,1.,.66)),(1,.76+.12*j,.52,(0,.56),(.86,.92)),(-1,.76-.12*j,.52,(0,.56),(.86,.92))):
        a=p-n*L*sink-d*L*.12+x*W*.46*s;h=unit(d+x*(.28*s+.10*j2));b0=len(v);rows=len(U)
        def at(u): return a+h*L*l*u+n*L*(lift*(2.1*u-1.75*u*u)*(1-.22*abs(s)))+x*W*.30*j*np.sin(u*3.6+.4)
        for u,ww in zip(U,Wd):
            q=at(u);e=unit(at(u+.05)-at(u-.05));y=unit(np.cross(n,e));m=unit(np.cross(e,y));wd=W*w*ww;z=(k[0]*(1-u/.40)+k[1]*u/.40) if u<=.40 else k[1]+(k[2]-k[1])*(u-.40)/.60
            v+=[q+y*wd-m*wd*.42,q+m*wd*.26,q-y*wd-m*wd*.42];N+=[unit(m*.7+y*round_+n*.6),unit(m+n*.8),unit(m*.7-y*round_+n*.6)];C+=[hue(c,z*.70,t),hue(c,z*1.08,t),hue(c,z*.70,t)]
        v.append(at(1.));e=unit(at(1.)-at(.9));N.append(unit(n+e*.35));C.append(hue(c,k[2]*1.05,t))
        for i in range(rows-1): r=b0+3*i;f+=[[r,r+3,r+4],[r,r+4,r+1],[r+1,r+4,r+5],[r+1,r+5,r+2]]
        r=b0+3*(rows-1);T=len(v)-1;f+=[[r,T,r+1],[r+1,T,r+2]]
    q=f[0]
    if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@N[q[2]]<0: f=[a[::-1] for a in f]
    return v,f,[c]*len(f),[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
def cinders(f,share,cols,ok,seed=3):
    """у части клоков тлеют концы: середина пряди краснеет, кончик рыжий. ok(корни) — где"""
    from fur import CLUMP as q_,LOCKS
    q_=16 if LOCKS[0] else q_;n=len(f.v)//q_;g=np.random.default_rng(seed);on=(g.random(n)<share)&ok(f.v.reshape(n,q_,3)[:,0]);T=np.zeros(q_)
    if q_==16: T[15]=1.;T[12:15]=.90;T[9:12]=.55;T[6:9]=.22          # длинная прядь mane.lock
    elif q_==15: T[[10,12,14]]=1.;T[[11,13]]=.72;T[5:10]=.42
    else: T[[9,16,23]]=1.;T[6:9]=.62;T[[13,14,15,20,21,22]]=.45
    t=T[f.f%q_]*on[f.f//q_];a,b=rgb(cols[0]),rgb(cols[1]);h=(a+(b-a)*t[...,None]);f.cc=f.cc*(1-np.minimum(t*1.3,1)[...,None])+h*np.minimum(t*1.3,1)[...,None];return f
streak=lambda p,a=40,b=11:fbm(p[0]*a,p[1]*a,p[2]*b,2)
def hairy(col,edge=.45,up=.006,a=42,b=14): return Mat(col,shine=.1,edge=edge,rise=lambda p:up*fbm(p[0]*a,p[1]*a,p[2]*b,2))
def fiery(c,hot,lit):
    """мясо пасти; у огненных зверей оно светится"""
    if hot is None: return Mat(c,shine=.55)
    m=Mat(hot,shine=.2);m.lit=lit;return m
def claw(q,b,w,l,r,drop=.35):
    """коготь: от b вперёд по w, длиной l, конец вниз"""
    b=V3(*b);w=N_(w);return horn(q,[tuple(b-w*l*.2),tuple(b+w*l*.35+[0,l*.10,0]),tuple(b+w*l*.75),tuple(b+w*l+[0,-l*drop,0])],[r,r,r*.7,.0012],7)
def limb(H,bone,P,R_,col,tris=260,z=1.,more=None,cell=.0062,flat=1.,**k):
    """звено ноги по костяшке: P — точки, R_ — толщина; more(q, d) добавляет сухожилия и щётки. flat меньше единицы делает ногу уже спереди"""
    P=[V3(*a) for a in P];c=np.mean(P,0);lo=np.min(P,0)-max(R_)*1.3-.012;hi=np.max(P,0)+max(R_)*1.3+.012
    def f(q):
        q=(c[0]+(q[0]-c[0])/flat,q[1],q[2]);d=horn(q,[tuple(a) for a in P],R_,12)*flat;d=more(q,d) if more else d;return d if isinstance(d,list) else [(d,'fu')]
    return piece(H,bone,f,col if isinstance(col,dict) else dict(fu=col),lo,hi,tris,cell,z,ao=.9,**k)
# ================================================================ волчья порода
def canine(H,p,z,main,light,dark,muzzle=None,tip=None,nose=0x17141A,claws=0x2A2428,inner=0x8C6A66,mask=.75,seed=5,tris=1.,hot=None,face=True):
    """волк: лоб с вертикальной складкой, скулы, губы, клыки, баки в два ряда, уши раковиной, сухие ноги с жилами, лапы с пальцами и когтями"""
    o=[];M_,L_,D_=rc(main),rc(light),rc(dark);W_=rc(muzzle) if muzzle is not None else mix(L_,np.ones(3,F),.45);T_=rc(tip) if tip is not None else W_;g=np.random.default_rng(seed)
    y0=lambda z_:.880-.055*(z_-.945)
    lipL=[(0,.876,1.205),(.024,.872,1.196),(.040,.868,1.165),(.047,.870,1.110),(.056,.876,1.050),(.068,.888,.990),(.080,.902,.960)]
    TT=[(1.166,.0355,.0098,.044),(1.190,.013,.0058,.016),(1.186,.024,.0060,.018),(1.115,.040,.0072,.018),(1.082,.044,.0080,.020),(1.045,.049,.0085,.020)]
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,.966,.885),(.106,.092,.120));d=blend(d,egg(q,(.066,.926,.918),(.050,.056,.082)),.035)
        mz=rod((x/.92,y,zz),(0,.913,.970),(0,.901,1.172),.066,.043)*.92;d=blend(d,mz,.030);d=blend(d,rod(q,(0,.968,.975),(0,.936,1.180),.034,.021),.018);d=blend(d,egg(q,(.024,.892,1.162),(.027,.027,.044)),.012)
        d=d+.0050*g_(x,.0055)*sm(1.02,.97,zz)*sm(.965,.985,y)                          # складка лба
        d=d-.0026*np.maximum(np.sin((zz+x*.8-y*.5)*150),-.3)*g_(zz-1.075,.045)*sm(.010,.024,x)*(1-sm(.040,.056,x))*sm(.905,.925,y)
        d=np.maximum(d,np.where(zz>.965,y0(zz)-y-.0*x,-1.));d=np.maximum(d,-egg(q,(.082,.966,.990),(.036,.029,.040)))
        no=blend(egg(q,(0,.927,1.196),(.034,.024,.024)),egg(q,(.020,.918,1.194),(.017,.017,.020)),.010);no=blend(no,rod(q,(0,.916,1.204),(0,.890,1.200),.009,.005),.008);no=np.maximum(no,-horn(q,[(.010,.920,1.222),(.019,.917,1.214),(.031,.923,1.200),(.036,.930,1.190)],[.0058,.0074,.0052,.0026],7));no=np.maximum(no,-egg(q,(0,.918,1.220),(.0022,.022,.006)))
        lp=horn(q,lipL,[.0055,.0060,.0066,.0066,.0066,.0066,.003],14);gum=horn(q,[(0,.880,1.180),(.024,.880,1.172),(.037,.880,1.13),(.044,.882,1.06),(.052,.888,1.0)],[.009,.010,.011,.010,.007],10);te=low(*[horn(q,[(a,.882,z1),(a+.002,.882-l*.55,z1+.006),(a-.002,.882-l,z1)],[r,r*.8,.0012],6) for z1,a,r,l in TT])
        br=low(horn(q,[(.014,.988,1.022),(.040,1.000,1.010),(.076,1.008,.982),(.108,1.000,.932),(.124,.990,.890)],[.006,.0145,.0165,.0130,.002],12),horn(q,[(.040,1.004,.998),(.074,1.024,.962),(.100,1.042,.910)],[.005,.0125,.0015],8))
        return [(d,'sk'),(no,'no'),(lp,'lp'),(gum,'gu'),(te,'bo'),(br,'br')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,64,18)-.5)*.35;c=mix(D_,M_,np.clip(.55+1.1*s+.3*sm(1.02,.94,y),0,1)[:,None])
        w=sm(.945,.915,y+.030*s+.020*sm(1.0,1.12,zz))*sm(.90,.99,zz+.2*x)+sm(.070,.100,x)*sm(.965,.925,y);c=mix(c,W_*(.94+.16*s)[:,None],np.clip(w,0,1)[:,None])
        c=mix(c,D_*.80,(mask*np.clip(1-ball((x,y,zz),(.082,.963,.985),0)/.056,0,1)**.55)[:,None]);c=mix(c,D_*.9,(.6*g_(x,.017)*sm(.99,1.06,zz)*sm(.925,.945,y))[:,None])
        dots=sm(.35,.75,np.sin(zz*330)*np.sin(y*330+1.))*g_(zz-1.140,.026)*g_(y-.893,.010)*sm(.02,.034,x);return c*(1-.55*dots)[:,None]
    def brc(p_): s=streak(p_,70,26);x,y,zz=X_(p_);return mix(mix(D_,M_,np.clip(s*1.3,0,1)[:,None]),W_,(.72*sm(.055,.030,x)*sm(.4,.6,s+.1))[:,None])
    m=dict(sk=hairy(skc,.35,.0030,60,18),no=Mat(lambda p_:mix(rc(nose),rc(0x5C5662),sm(.930,.948,p_[1])[:,None]),shine=.8),lp=Mat(0x1E1518,shine=.5),gu=fiery(0x8E3A44,hot,.6),bo=BONE_,br=hairy(brc,.5,.0045,70,26))
    o.append(piece(H,'Head',f,m,(-.150,.80,.76),(.150,1.075,1.24),int(1800*tris),.0058,z,only=('sk','no','lp','br')));o.append(piece(H,'Head',f,m,(-.07,.81,.98),(.07,.90,1.22),int(260*tris),.0046,z,only=('gu','bo')))
    # баки
    A=[]
    for row,(R0,z0,l,w) in enumerate(((.088,.945,.100,.0265),(.104,.890,.128,.0300))):
        for i,a in enumerate(np.linspace(-2.55,.75,(8,8)[row])+.2*(row%2)):
            sx,cy=np.sin(-a) if a<0 else -np.sin(a),np.cos(a);sx=abs(sx);b=V3(sx*R0,.945+cy*R0*.88,z0);u=V3(sx,cy,0);k=g.uniform(.86,1.16)*(1.20 if -2.0<a<-.8 else .82 if a>.2 or a>-.4 else 1.);w_=g.uniform(-.2,.2);dr=N_(u*.62+V3(-u[1],u[0],0)*w_+V3(0,-.34,-.62))
            if b[0]<.012: continue
            A.append(([tuple(b-u*.02+V3(0,0,.010)),tuple(b+u*.012+dr*l*k*.25),tuple(b+u*.016+dr*l*k*.64),tuple(b+u*.004+dr*l*k*1.04+V3(0,-.012,.004))],[w*.72,w,w*.72,.0014]))
    f2=lambda p_:[(fused([horn(X_(p_),P,R_,6) for P,R_ in A],.016),'fu')]
    def fuc(p_): x,y,zz=X_(p_);r=np.hypot(x,(y-.945)/.9);t=np.clip((r-.085)/.11+(.93-zz)*.9,0,1);s=streak(p_,66,22)-.5;c=mix(D_*.85,M_*1.05,np.clip(t+.7*s,0,1)[:,None]);b=sm(.985,.915,y+.04*s);return mix(c,mix(L_*.62,T_,np.clip(t*1.15+.5*s,0,1)[:,None]),b[:,None])
    if face and SOFT: mug(((0,.927,1.196),(.034,.024,.024)),((.082,.966,.990),(.036,.029,.040)),lipL,.075,skc,z)
    o.append(soft(H,'Head',A,fuc,z) if SOFT else piece(H,'Head',f2,dict(fu=hairy(fuc,.75,.0050,66,22)),(-.24,.74,.70),(.24,1.10,.99),int(1200*tris),.0068,z,relief=('fu',),colour=.06))
    # челюсть
    lj=[(0,.866,1.180),(.022,.866,1.170),(.035,.868,1.130),(.042,.872,1.060),(.054,.880,.985)];TJ=[(1.150,.0300,.0078,.032),(1.172,.010,.0048,.012),(1.166,.020,.0050,.013),(1.095,.0345,.0062,.015),(1.060,.0385,.0066,.016),(1.025,.043,.0066,.016)]
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,.846+(y-.846)/.74,zz),(0,.848,.955),(0,.846,1.150),.058,.034)*.74;d=blend(d,egg(q,(0,.842,1.152),(.026,.020,.026)),.012);d=np.maximum(d,y-y0(zz)+.008);d=np.maximum(d,-egg(q,(0,.878,1.08),(.026,.017,.085)))
        lp=horn(q,lj,[.0048,.0052,.0056,.0056,.003],10);te=low(*[horn(q,[(a,.864,z1),(a+.002,.864+l*.5,z1+.004),(a-.001,.864+l,z1-.001)],[r,r*.8,.001],6) for z1,a,r,l in TJ]);to=horn(q,[(.005,.862,.99),(.005,.871,1.06),(.006,.872,1.12),(.005,.867,1.158)],[.020,.022,.019,.006],8)+.0022*g_(x,.004)
        go=low(*[horn(q,[tuple(V3(a,.838,c)+[0,.012,.004]),tuple(V3(a,.838,c)+[.003,-l*.45,.002]),tuple(V3(a,.838,c)+[.001,-l,-.014])],[.013,.014,.0015],6) for a,c,l in((.0,1.110,.036),(.020,1.075,.046),(.0,1.045,.056),(.034,1.020,.058),(.014,.990,.064))]);return [(d,'jw'),(lp,'lp'),(te,'bo'),(to,'to'),(go,'be')]
    def jc(p_): s=streak(p_,64,18)-.5;return W_*(.90+.25*s-.35*sm(1.03,.97,p_[2]))[:,None]
    o.append(piece(H,'Maw',j,dict(jw=hairy(jc,.3,.003,60,18),lp=m['lp'],bo=BONE_,to=fiery(cloudy(0xC2505A,0x8E2E3A,30),hot,.85),be=hairy(lambda p_:mix(L_*.62,T_,sm(.835,.785,p_[1])[:,None]),.7,.004,60,30)),(-.085,.755,.94),(.085,.905,1.205),int(700*tris),.0052,z,relief=('be',)))
    # ухо
    B,T=V3(.072,1.010,.862),V3(.120,1.222,.832)
    def e(p_):
        s=np.clip((p_[1]-B[1])/(T[1]-B[1]),0,1);cz=B[2]+(T[2]-B[2])*s;q=(p_[0],p_[1],cz+(p_[2]-cz)/.52);P=[tuple(B),tuple(B+(T-B)*.33+[.004,0,0]),tuple(B+(T-B)*.68+[.004,0,0]),tuple(T)];d=horn(q,P,[.050,.053,.034,.0035],10)*.6;h=horn((q[0],q[1],q[2]-.040),[tuple(B+(T-B)*.02),tuple(B+(T-B)*.34+[.003,0,0]),tuple(B+(T-B)*.66+[.003,0,0]),tuple(B+(T-B)*.90)],[.036,.040,.024,.003],10)*.6
        d=np.maximum(d,-h);ins=np.maximum(horn((q[0],q[1],q[2]-.010),P,[.040,.043,.024,.002],10)*.6,np.maximum(-(p_[1]-.99),p_[1]-1.165));tf=fused([horn(p_,[tuple(B+[a,-.012,.020]),tuple(B+[a+.006,.040,.030]),tuple(B+[a+.012,.085+l,.024])],[.0135,.0140,.0012],6) for a,l in((-.026,-.022),(-.006,.008),(.016,-.010))],.010);return [(d,'fu'),(ins,'in'),(tf,'tu')]
    ec=lambda p_:mix(M_*.8,D_*.72,np.clip(sm(1.05,1.19,p_[1])+.9*(streak(p_,60,60)-.5),0,1)[:,None])
    o_=[('Ear1',piece(H,'Ear1.L',e,{'fu':hairy(ec,.55,.003,60,60),'in':Mat(lambda p_:mix(rc(inner),rc(inner)*.45,sm(1.10,1.02,p_[1])[:,None]),shine=.1),'tu':hairy(lambda p_:mix(rc(inner),W_,.55)*(.85+.3*(streak(p_,60,20)-.5))[:,None],.3,.003)},(-.005,.965,.79),(.185,1.235,.925),260,.0056,z))]
    # ноги: локоть, запястье, скакательный сустав, жилы и лапы
    q=lambda n:V3(*p(n+'.L'))/z;a,c=q('FrontLowerLeg'),q('FF');n1,n2,n3=q('BackUpperLeg'),q('BackLowerLeg'),q('FFB')
    def sock(y1,y2):
        def f_(p_): s=streak((p_[0],p_[2],p_[1]),62,16)-.5;t=np.clip((p_[1]-y1)/(y2-y1)+.5*s,0,1);r=mix(W_*.92,mix(L_,M_,.5),t[:,None]);return r*(1-.30*sm(.02,.0,np.abs(p_[0]-a[0])+.02*s)*sm(y1,y2,p_[1]))[:,None]
        return hairy(lambda p_:f_(p_),.45,.004,60,60)
    d1=c-a
    def ten(p_,d): return blend(d,low(rod(p_,tuple(a+d1*.45+[.014,.0,-.030]),tuple(a+d1*.88+[.006,0,-.026]),.012,.010)),.012)
    o_.append(('FrontLowerLeg',limb(H,'FrontLowerLeg.L',[a+[0,.03,-.02],a+d1*.22+[.003,0,-.004],a+d1*.52+[.002,0,.002],a+d1*.70+[.002,0,.010],a+d1*.82+[0,0,.004],c+[0,.004,-.004]],[.060,.062,.043,.041,.034,.036],sock(.10,.42),240,z,ten,flat=.88)))
    d2=n2-n1
    def ach(p_,d): return blend(d,rod(p_,tuple(n1+[0,-.02,-.150]),tuple(n2+[0,.012,-.018]),.026,.017),.020)
    o_.append(('BackUpperLeg',limb(H,'BackUpperLeg.L',[n1+[0,.0,-.03],n1+d2*.35+[0,.004,.006],n1+d2*.70+[0,.0,.008],n2+[0,.0,.006]],[.056,.060,.046,.038],sock(.22,.50),220,z,ach,flat=.84)))
    d3=n3-n2;o_.append(('BackLowerLeg',limb(H,'BackLowerLeg.L',[n2+[0,.018,-.018],n2+d3*.14+[0,0,.0],n2+d3*.45+[0,0,.002],n2+d3*.80+[0,0,.0],n3+[0,.004,-.004]],[.034,.037,.030,.030,.034],sock(.12,.40),190,z,lambda p_,d:blend(d,rod(p_,tuple(n2+d3*.1+[0,0,-.030]),tuple(n2+d3*.75+[0,0,-.022]),.012,.010),.010),flat=.84)))
    for bn,e_,k in(('FF',c,1.12),('FFB',n3,1.02)):
        def pw(p_,e=e_,k=k):
            q=tuple((p_[i]-F(e[i]))/k for i in range(3));x,y,zz=q;d=blend(egg(q,(0,.006,.006),(.048,.040,.056)),egg(q,(0,-.008,.036),(.050,.026,.046)),.02);cl=[]
            for a_,z0,yw in((-.040,.052,-.25),(-.0145,.072,-.07),(.0145,.072,.07),(.040,.052,.25)): d=blend(d,egg(q,(a_,-.008,z0),(.0175,.021,.032)),.007);cl.append(claw(q,(a_+yw*.03,-.012,z0+.026),(yw*.5,-.10,1),.030,.0062))
            return [(np.maximum(d,-(y+.0345/k)),'fu'),(low(*cl),'cl')]
        o_.append((bn,piece(H,bn+'.L',pw,dict(fu=hairy(lambda p_,e=e_:mix(W_*.98,W_*.62,np.clip(sm(.030,.0,np.abs(np.mod(p_[0]-e[0]+.0145,.029)-.0145)*2.4)*.5*sm(.03,.07,p_[2]-e[2])+.5*(streak(p_,60,30)-.5),0,1)[:,None]),.4,.003),cl=Mat(claws,shine=.6)),e_-[.075,.040,.070],e_+[.075,.060,.125],280,.0056,z)))
    if not face: o_=o_[1:]; o=[]      # гиене нужны только ноги: голову льёт hyaenid
    n=len(o_);R=pour([i for _,i in o_]+o);return R+[mirror(H,m_,b+'.R') for (b,_),m_ in zip(o_,R[:n])],R[n] if face else None
def hyaenid(H,z,main=0xD9A24A,light=0xF2D9A0,dark=0x5A3620,soot=0x3A2822,seed=5):
    """голова гиены: широкая тупая морда в саже, толстые жвалы, большой нос, круглые уши с пучками, кривая ухмылка с клыками. Чертёж волчий"""
    M_,L_,D_,S_=rc(main),rc(light),rc(dark),rc(soot);o=[]
    y0=lambda z_,x=0.:.884-.030*(z_-.945)+.030*sm(.050,.085,x)
    lipL=[(0,.880,1.176),(.028,.877,1.168),(.050,.876,1.138),(.060,.880,1.080),(.069,.888,1.020),(.082,.906,.965),(.090,.922,.940)]
    TT=[(1.140,.0440,.0118,.046),(1.166,.014,.0062,.016),(1.160,.028,.0068,.019),(1.090,.052,.0092,.022),(1.052,.057,.0100,.023),(1.012,.064,.0095,.020)]
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,.972,.885),(.112,.098,.124));d=blend(d,egg(q,(.076,.922,.912),(.052,.066,.084)),.035)
        mz=rod((x/1.06,y,zz),(0,.921,.965),(0,.912,1.128),.080,.060)*.95;d=blend(d,mz,.034);d=blend(d,rod(q,(0,.978,.980),(0,.950,1.140),.040,.029),.020);d=blend(d,egg(q,(.036,.898,1.125),(.034,.032,.048)),.014)
        d=d+.0045*g_(x,.0055)*sm(1.02,.97,zz)*sm(.970,.990,y)-.0032*np.maximum(np.sin((zz+x*.9-y*.6)*140),-.3)*g_(zz-1.055,.055)*sm(.014,.030,x)*sm(.900,.925,y)
        d=blend(d,horn(q,[(.020,1.000,1.020),(.052,1.012,1.004),(.090,1.012,.965),(.116,.996,.905)],[.007,.0155,.0170,.004],12),.012);d=np.maximum(d,np.where(zz>.94,y0(zz,x)-y,-1.));d=np.maximum(d,-egg(q,(.088,.970,.996),(.036,.030,.040)))
        no=blend(egg(q,(0,.944,1.160),(.043,.031,.030)),egg(q,(.026,.932,1.158),(.022,.021,.024)),.010);no=np.maximum(no,-horn(q,[(.013,.936,1.196),(.025,.932,1.184),(.040,.939,1.166),(.046,.948,1.152)],[.0070,.0088,.0062,.003],7));no=np.maximum(no,-egg(q,(0,.930,1.192),(.0026,.024,.007)))
        lp=horn(q,lipL,[.0062,.0070,.0078,.0076,.0076,.0070,.003],14);gum=horn(q,[(0,.886,1.150),(.030,.886,1.140),(.046,.886,1.10),(.052,.888,1.04),(.060,.898,.985)],[.010,.011,.012,.011,.007],10);te=low(*[horn(q,[(a,.888,z1),(a+.002,.888-l*.55,z1+.006),(a-.002,.888-l,z1)],[r,r*.82,.0012],6) for z1,a,r,l in TT]);return [(d,'sk'),(no,'no'),(lp,'lp'),(gum,'gu'),(te,'bo')]
    def skc(p_):
        x,y,zz=X_(p_);s=streak(p_,62,18)-.5;c=mix(D_,M_,np.clip(.72+.9*s,0,1)[:,None]);c=mix(c,L_*(.95+.2*s)[:,None],np.clip(sm(.955,.915,y+.03*s)*sm(1.06,.98,zz)+.8*g_(np.hypot(x-.060,y-1.018),.020),0,1)[:,None]);c=mix(c,S_*(1.05+.35*s)[:,None],np.clip(sm(.985,1.060,zz+.03*s-.25*np.maximum(y-.955,0))+.72*np.clip(1-ball((x,y,zz),(.088,.968,.992),0)/.058,0,1)**.5,0,1)[:,None])
        dots=sm(.35,.75,np.sin(zz*300)*np.sin(y*300+1.))*g_(zz-1.115,.030)*g_(y-.902,.012)*sm(.03,.045,x);return c*(1-.5*dots)[:,None]
    m=dict(sk=hairy(skc,.35,.0032,60,18),no=Mat(lambda p_:mix(rc(0x17141A),rc(0x5C5662),sm(.945,.966,p_[1])[:,None]),shine=.85),lp=Mat(0x1A1214,shine=.55),gu=Mat(0x9A4650,shine=.6),bo=BONE_)
    o.append(piece(H,'Head',f,m,(-.160,.80,.755),(.160,1.085,1.215),1900,.0062,z,only=('sk','no','lp')));o.append(piece(H,'Head',f,m,(-.085,.81,.96),(.085,.91,1.19),280,.0050,z,only=('gu','bo')))
    lj=[(0,.870,1.150),(.026,.869,1.140),(.045,.870,1.105),(.054,.876,1.040),(.070,.892,.975)];TJ=[(1.120,.0365,.0094,.042),(1.146,.011,.0055,.013),(1.138,.024,.0058,.015),(1.065,.045,.0085,.019),(1.025,.050,.0088,.019)]
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,.846+(y-.846)/.80,zz),(0,.850,.945),(0,.846,1.112),.076,.048)*.80;d=blend(d,egg(q,(0,.842,1.120),(.036,.026,.032)),.012);d=np.maximum(d,y-y0(zz,x)+.008);d=np.maximum(d,-egg(q,(0,.884,1.05),(.036,.020,.090)))
        lp=horn(q,lj,[.0055,.0060,.0066,.0066,.003],10);te=low(*[horn(q,[(a,.868,z1),(a+.002,.868+l*.5,z1+.004),(a-.001,.868+l,z1-.001)],[r,r*.8,.001],6) for z1,a,r,l in TJ]);to=horn(q,[(.006,.866,.98),(.006,.876,1.04),(.007,.878,1.10),(.006,.873,1.135)],[.024,.027,.023,.007],8)+.0024*g_(x,.004)
        go=low(*[horn(q,[tuple(V3(a,.838,c)+[0,.012,.004]),tuple(V3(a,.838,c)+[.003,-l*.45,.002]),tuple(V3(a,.838,c)+[.001,-l,-.014])],[.016,.017,.0015],6) for a,c,l in((.0,1.080,.030),(.026,1.045,.042),(.0,1.005,.058),(.042,.985,.062),(.016,.950,.070))]);return [(d,'jw'),(lp,'lp'),(te,'bo'),(to,'to'),(go,'be')]
    o.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:mix(L_,S_,sm(.97,1.05,p_[2])[:,None])*(.92+.3*(streak(p_,64,18)-.5))[:,None],.3,.003,60,18),lp=m['lp'],bo=BONE_,to=Mat(cloudy(0xE0707A,0x9A3848,30),shine=.7),be=hairy(lambda p_:mix(S_,L_*.75,sm(1.04,.96,p_[2])[:,None]),.7,.004,60,30)),(-.105,.750,.90),(.105,.915,1.180),800,.0056,z,relief=('be',)))
    # баки: толстая светлая шея под скулами
    g=np.random.default_rng(seed);A=[]
    for R0,z0,l,w in((.100,.930,.098,.0205),(.116,.872,.120,.0230)): A+=fan(g,.940,R0,z0,l,w,np.linspace(-2.75,-.55,8),size=lambda a:1.05 if a<-1.2 else .8)
    o.append(tufts(H,'Head',A,lambda p_:mix(D_,mix(M_,L_,sm(.965,.90,p_[1])[:,None]),np.clip(.25+1.2*(streak(p_,66,22))+0*p_[0],0,1)[:,None]),(-.24,.74,.68),(.24,1.10,1.0),1500,.0066,z))
    C=V3(.090,1.092,.862);n=N_(V3(.46,.10,.88));u=N_(V3(.42,1.,-.18));u=N_(u-n*(u@n));w=np.cross(u,n)
    def e(p_):
        q=[p_[i]-F(C[i]) for i in range(3)];a,b,c=[sum(q[i]*F(t[i]) for i in range(3)) for t in(w,u,n)];r=np.sqrt((a/.074)**2+(b/.084)**2);cup=c-.034*np.clip(r,0,1.3)**2+.016;d=np.maximum(np.abs(cup)-.0068,(r-1)*.074)*.8;rim=(np.sqrt(((r-1)*.076)**2+(cup)**2)-.0100)*.85;d=blend(low(d,rim),egg(p_,tuple(C-u*.070-n*.004),(.042,.040,.034)),.02);ins=np.maximum(np.abs(cup-.0068)-.0030,(r-.80)*.074)*.8
        tf=fused([horn(p_,[tuple(C-u*.070+w*x_+n*.012),tuple(C-u*.034+w*x_*1.05+n*(.018)),tuple(C+u*(l_-.014)+w*x_*1.1+n*.014)],[.0140,.0150,.0012],6) for x_,l_ in((-.034,.000),(-.012,.022),(.012,.018),(.032,-.004))],.012);return [(d,'fu'),(ins,'in'),(tf,'tu')]
    ea=piece(H,'Ear1.L',e,{'fu':hairy(lambda p_:mix(M_*.9,D_*.8,np.clip(sm(1.11,1.165,p_[1])+.6*(streak(p_,60,60)-.5),0,1)[:,None]),.55,.003,60,60),'in':Mat(lambda p_:mix(rc(0xC98672),rc(0x6E3A34),sm(1.11,1.05,p_[1])[:,None]),shine=.1),'tu':hairy(lambda p_:L_*rc(0xF0D2BC)*(.88+.3*(streak(p_,60,20)-.5))[:,None],.3,.003)},(.0,.985,.79),(.200,1.200,.945),420,.0060,z)
    return o,ea
# ---------------------------------------------------------------- общее для остальных
def saucer(H,C,R_,turn,out,ins,bone='Ear1.L',hollow=(.70,.70,.95),step=.60,tris=340,cell=.0056,z=1.,rim=.0):
    """круглое ухо-блюдце: толстый край и мягкая ямка спереди без щелей. C середина, R_ полуоси, turn (вверх-вниз, вбок, наклон) в градусах, out(точка, 0..1 снизу вверх) цвет снаружи, ins цвет ямки"""
    T=Rot_.from_euler('yxz',[turn[1],turn[0],turn[2]],degrees=True).as_matrix();C=np.array(C,float);a,b,c=R_;h=hollow
    def loc(p_): d=[p_[i]-F(C[i]) for i in range(3)];return tuple(sum(d[i]*F(T[i,j]) for i in range(3)) for j in range(3))
    def f(p_): q=loc(p_);o=egg(q,(0,0,0),(a,b,c));return [(np.maximum(o,-egg(q,(0,-b*.05,c*(step+.35)),(a*h[0],b*h[1],c*h[2]))),'fu')]
    def col(p_):
        q=loc(p_);s=streak(p_,60,60)-.5;k=sm(1.10,.80,np.sqrt((q[0]/(a*h[0]))**2+((q[1]+b*.05)/(b*h[1]))**2)+.35*s)*sm(-.15*c,.15*c,q[2]);e=sm(.25,.95,np.sqrt((q[0]/(a*h[0]))**2+((q[1]+b*.05)/(b*h[1]))**2));return mix(out(p_,np.clip(q[1]/b*.5+.5,0,1)),mix(rc(ins)*.62,rc(ins)*1.05,e[:,None]),k[:,None])
    r=max(R_)*1.15;return piece(H,bone,f,dict(fu=hairy(col,.45,.002,60,60)),tuple(C-r),tuple(C+r),tris,cell,z)
def fused(ds,k):
    """клочья срастаются у корней в общую шубу и расходятся только к концам: отдельные шипы читались когтями"""
    d=ds[0]
    for e in ds[1:]: d=blend(d,e,k)
    return d
def soft(H,bone,A,col,z=1.,shift=(0,0,0),seed=3,k=(.84,1.,1.12)):
    """баки, чёлки и бороды мягкими остроконечными клоками fur.fleece вместо литых прядей (версия 376): A тот же чертёж, что у tufts. Между соседями встаёт ещё по клоку, у корней второй ряд покороче"""
    from fur import fleece,WARM,COOL,LOCKS;import mane as MN;from sculpt import M as M_,wrow;rng=np.random.default_rng(seed);I=[(np.array(P,float),max(R_)) for P,R_ in A];I+=[((a+b)/2,(u+w)/2) for (a,u),(b,w) in zip(I,I[1:]) if a.shape==b.shape and np.linalg.norm(a[0]-b[0])<5.5*max(u,w)];C=np.mean([P[0][1] for P,_ in I]);vs=[];fs=[];cs=[];ns=[];cc=[];q=0
    for P,w in I:
        for sd in((1,-1) if P[:,0].max()>w*.35 else (1,)):
            P_=P*[sd,1,1];d=P_[-1]-P_[0];l=np.linalg.norm(d);d/=l;n=sum(e-d*(e@d) for e in(P_[1]-P_[0],P_[2]-P_[0]));n=unit(n) if np.linalg.norm(n)>.10*l else unit(np.array([P_[0][0]*2,P_[0][1]-C,.02])+1e-6);n=unit(n-d*(n@d)+1e-9)
            for back,sc in((-.30,.80),(.0,.94)):
                h=1+rng.uniform(-.06,.06);d_=unit(d+rng.normal(size=3)*.10);p=P_[0]+d*l*back+n*w*(.10 if back<0 else .30);m=P_[0]+d*l*(back+.55*sc);c=np.asarray(col(tuple(np.array([t]) for t in m)),float)[0];L_=l*sc*rng.uniform(.92,1.14)
                if LOCKS[0]:          # у диких зверей версии 405 те же длинные пряди, что на шее
                    o=MN.lock((p+np.array(shift))*z,n,d_,L_*z*1.10,w*.98*z,.22*rng.uniform(.8,1.2),.06,lambda t,c=c,h=h:np.clip(c*h*np.interp(t,(0,.3,.75,1.),(.74,1.,1.14,1.34))+max(0,t-.55)*np.array([.12,.11,.09]),0,1),rng,3 if LOCKS[0]<=1 else 2,.45);vs+=o[0];fs+=[[a+q for a in t] for t in o[1]];cs+=[c]*len(o[1]);ns+=o[2];cc+=o[3];q+=len(o[0]);continue
                o=fleece((p+np.array(shift))*z,n,d_,L_*z,w*1.16*z,.20*rng.uniform(.8,1.25),c,COOL if c[2]>c[0]*1.02 else WARM,tuple(x*h for x in k),sink=.05,even=.45,tip=.35)
                vs+=o[0];fs+=[[a+q for a in t] for t in o[1]];cs+=o[2];ns+=o[3];cc+=o[4];q+=len(o[0])
    if LOCKS[0]:
        V=np.array(vs);f=np.array(fs);N=np.array(ns);c=np.clip(np.array(cc),0,1);g=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]);b=(g*N[f].mean(1)).sum(1)<0;f[b]=f[b][:,::-1];return M_(V,f,c[f].mean(1),wrow(H,len(V),bone),np.full(len(f),MN.HAIR_),80,N[f],c[f])
    return M_(vs,fs,cs,wrow(H,len(vs),bone),None,80,np.array(ns),np.array(cc))
def mug(nose,eye,lip,size,skc,z=1.,shift=(0,0,0),**k):
    """нарисованный мех на морде: см. fur.faced и fur.portrait. Числа в метрах чертежа"""
    import fur;t=lambda a:tuple((np.array(a,float)+np.array(shift))*z);fur.FACE.clear();fur.FACE.update(nose=(t(nose[0]),tuple(np.array(nose[1])*z)),eye=(t(eye[0]),tuple(np.array(eye[1])*z)),lip=[t(a) for a in lip],size=size*z,paint=lambda p:skc(tuple(p[i]/z-shift[i] for i in range(3))),**k)
def tufts(H,bone,A,col,lo,hi,tris,cell,z,up=.005,top=(),hard=False,**k):
    """отлитые клочья по обе стороны: A = [(точки, толщины)]"""
    if SOFT and not hard: return soft(H,bone,A+list(top),col,z,k.get('shift',(0,0,0)))
    k_=.62*float(np.mean([max(R_) for P,R_ in A]));return piece(H,bone,lambda p_:[(low(*[fused([horn(X_(p_),P,R_,8) for P,R_ in G],q) for G,q in((A,k_),(top,k_*.30)) if len(G)]),'fu')],dict(fu=hairy(col,.75,up,66,22)),lo,hi,tris,cell,z,relief=('fu',),colour=.06,**k)
def fan(g,C,R0,z0,l,w,angs,squash=.9,back=.62,drop=.34,out=.62,size=lambda a:1.):
    """баки веером: C — середина (y), корни на круге R0, ложатся назад и вниз"""
    A=[]
    for a in angs:
        sx,cy=abs(np.sin(a)),np.cos(a);b=V3(sx*R0,C+cy*R0*squash,z0)
        if b[0]<w*.6: continue
        u=V3(sx,cy,0);k=g.uniform(.86,1.16)*size(a);w_=g.uniform(-.2,.2);dr=N_(u*out+V3(-u[1],u[0],0)*w_+V3(0,-drop,-back));A.append(([tuple(b-u*w+V3(0,0,w*.5)),tuple(b+u*w*.65+dr*l*k*.25),tuple(b+u*w*.85+dr*l*k*.64),tuple(b+u*w*.2+dr*l*k*1.04+V3(0,-l*.12,.004))],[w*.72,w,w*.72,.0014]))
    return A
def conch(H,B,T,R_,flat,cols,z,tris=260,cell=.006,deep=.040,fringe=(),tuft=(),bend=(.004,0,0),bone='Ear1.L',ax=2,face=1.,shift=(0,0,0)):
    """ухо раковиной: от B до T, R_ — четыре толщины, flat — во сколько раз тоньше по оси ax; cols — снаружи, внутри, пучки"""
    B,T=V3(*B),V3(*T);d=T-B;L=np.linalg.norm(d);n=V3(0,0,0);n[ax]=face;bend=V3(*bend);P=[B,B+d*.33+bend,B+d*.68+bend,T]
    def e(p_):
        s=np.clip(sum((p_[i]-F(B[i]))*F(d[i]) for i in range(3))/F(L*L),0,1);q=list(p_);c=F(B[ax])+F(d[ax])*s;q[ax]=c+(p_[ax]-c)/flat;q=tuple(q);o=horn(q,[tuple(a) for a in P],R_,10)*max(flat,.6);sh=lambda k:tuple(q[i]-F(n[i]*k) for i in range(3));lim=.90
        h=horn(sh(deep),[tuple(B+d*.02),tuple(B+d*.34+bend),tuple(B+d*.66+bend),tuple(B+d*.95)],[r*.74 for r in R_[:3]]+[.003],10)*max(flat,.6);o=np.maximum(o,-h);ins=np.maximum(horn(sh(deep*.25),[tuple(a) for a in P],[r*.80 for r in R_[:3]]+[.002],10)*max(flat,.6),(s-lim)*L);r=[(o,'fu'),(ins,'in')]
        if len(tuft): r.append((fused([horn(p_,[tuple(B+V3(*a)),tuple(B+V3(*a)+V3(*b)*.46+n*.006),tuple(B+V3(*a)+V3(*b)*.86)],[w*1.25,w*1.30,.0012],6) for a,b,w in tuft],tuft[0][2]*.9),'tu'))
        return r
    c0,c1,c2=cols;hi=np.maximum(B,T)+max(R_)*1.25;lo=np.minimum(B,T)-max(R_)*1.25;hi[ax]=max(B[ax],T[ax])+max(R_)*flat+.03;lo[ax]=min(B[ax],T[ax])-max(R_)*flat-.03;t_=lambda p_:np.clip(sum((p_[i]-F(B[i]))*F(d[i]) for i in range(3))/F(L*L),0,1)
    return piece(H,bone,e,{'fu':hairy(lambda p_:c0(t_(p_),streak(p_,60,60)-.5),.55,.003,60,60),'in':Mat(lambda p_:mix(rc(c1)*.42,rc(c1),sm(.05,.45,t_(p_))[:,None]),shine=.1),'tu':hairy(lambda p_:mix(rc(c1),rc(c2),.55)*(.85+.3*(streak(p_,60,20)-.5))[:,None],.3,.003)},lo,hi,tris,cell,z,shift=shift)
def hoof(q,k,w=1.,cl=.5,h=1.):
    """раздвоенное копыто под бабкой: q от сустава, два пальца, мякиши и поноготки сзади"""
    x,y,zz=[a/k for a in q];X=np.abs(x);t=np.clip((.004-y)/.046,0,1);c=(.0155+.004*t)*w;d=np.sqrt(((X-c)/((.0150+.0050*t)*w))**2+((zz-.006-.012*t)/(.024+.012*t))**2);d=(d-1)*.016;d=np.maximum(d,np.maximum(-(y+.046),y-.010+.35*(zz+.01)));dew=low(egg((X,y,zz),(.016*w,.016,-.032),(.0085,.0125,.0085)));return low(d,dew)*k
def shanks(H,q,z,front,back,hk,sock,horny,t=(300,200,240,300),fluff_=None,flat=.86,bf=.0,wid=1.,foot=None):
    """ноги копытных: пясть с жилой, путо, копыта. front и back — толщины у колена, в середине, у пута; sock(p, доля) — цвет шерсти"""
    o=[];a,c=q('FrontLowerLeg'),q('FF');n1,n2,n3=q('BackUpperLeg'),q('BackLowerLeg'),q('FFB')
    def fur_(P0,P1): return hairy(lambda p_:sock(p_,np.clip((F(P0[1])-p_[1])/F(max(1e-3,P0[1]-P1[1])),0,1)),.45,.004,60,60)
    d=c-a;r=front
    def ten(p_,D): return blend(D,rod(p_,tuple(a+d*.16+[0,0,-r[0]*.62]),tuple(a+d*.80+[0,0,-r[2]*.95]),r[1]*.36,r[1]*.32),r[1]*.35)
    o.append(('FrontLowerLeg',limb(H,'FrontLowerLeg.L',[a+[0,.03+bf,0],a+d*.03+[0,0,r[0]*.12],a+d*.18,a+d*.55,a+d*.80,a+d*.90+[0,0,.004],c+[0,.012,.002]],[r[0]*.92,r[0],r[1]*1.1,r[1],r[1]*1.02,r[2]*1.12,r[2]],fur_(a,c),t[0],z,ten,flat=flat)))
    d2=n2-n1;r=back;o.append(('BackUpperLeg',limb(H,'BackUpperLeg.L',[n1+[0,0,-.02],n1+d2*.38,n1+d2*.74,n2+[0,.0,.004]],[r[0]*.9,r[0],r[1],r[2]*1.05],fur_(n1+[0,.3,0],n2-[0,.3,0]),t[1],z,lambda p_,D:blend(D,rod(p_,tuple(n1+d2*.45+[0,.01,-r[0]*1.1]),tuple(n2+[0,.016,-r[2]*.55]),r[1]*.45,r[2]*.52),r[2]*.6),flat=flat)))
    d3=n3-n2;o.append(('BackLowerLeg',limb(H,'BackLowerLeg.L',[n2+[0,.02,-r[2]*.35],n2+d3*.08,n2+d3*.24,n2+d3*.58,n2+d3*.82,n2+d3*.91+[0,0,.004],n3+[0,.012,.002]],[r[2]*.86,r[2]*1.04,r[3]*1.08,r[3],r[3]*1.02,r[4]*1.12,r[4]],fur_(n2,n3),t[2],z,lambda p_,D:blend(D,rod(p_,tuple(n2+d3*.10+[0,0,-r[2]*.72]),tuple(n2+d3*.80+[0,0,-r[4]*.95]),r[3]*.36,r[3]*.32),r[3]*.35),flat=flat)))
    for bn,e_,k,rr in(('FF',c,hk,front[2]),('FFB',n3,hk*.95,back[4])):
        A=[] if not fluff_ else [([(np.cos(b)*rr*.7,.030,np.sin(b)*rr*.7),(np.cos(b)*rr*1.25,.012,np.sin(b)*rr*1.25),(np.cos(b)*rr*1.5,-.028*fluff_,np.sin(b)*rr*1.5)],[rr*.42,rr*.42,.0015]) for b in np.arange(9)*2*np.pi/9+.2]
        def f(p_,e=e_,k=k,A=A):
            u=tuple(p_[i]-F(e[i]) for i in range(3));y_=u[1]+F(e[1])*0;o_=[((foot or hoof)((u[0],u[1]+.046*(k-1)*.0,u[2]),k,wid),'ho')]
            return o_+([(low(*[horn(u,P,R_,5) for P,R_ in A]),'fu')] if A else [])
        g=.046*k;R1=.075*k
        o.append((bn,piece(H,bn+'.L',f,dict(ho=Mat(lambda p_,e=e_:mix(rc(horny),rc(horny)*1.9+.05,(sm(.45,.75,noise(p_[0]*30,p_[1]*160,p_[2]*30))*.5)[:,None]),shine=.55),fu=hairy(lambda p_:sock(p_,np.ones(len(p_[0]),F)),.6,.004,60,30)),e_-[R1,g+.006,R1],e_+[R1,.055,R1],t[3],.0056*max(1,k*.8),z)))
    return o
def finish(H,pair,solo,head):
    """отлить всё, левое отразить; head — номер головы среди solo. Возвращает куски и голову, на которую сядут глаза"""
    n=len(pair);R=pour([i for _,i in pair]+solo);return R+[mirror(H,m_,b if b=='Head' else b+'.R') for (b,_),m_ in zip(pair,R[:n])],R[n+head]
# ================================================================ кабан
def swine(H,p,z=1.,main=0x6E4A38,dark=0x3A2622,light=0xC08E60,disc=0xC98A7C,tusk=0xF4E6C6,horny=0x2A2024,seed=4):
    """кабан: клин головы со складками над рылом, пятак с ноздрями, клыки из-под губы, щетинистые брови и баки, рваные уши"""
    M_,D_,L_=rc(main),rc(dark),rc(light);g=np.random.default_rng(seed);o=[];y0=lambda z_:.590-.42*(z_-.94)
    ax=N_([0,-.22,.975]);up=np.cross(ax,[1.,0,0]);up=N_(up if up[1]>0 else -up);c0=V3(0,.548,1.198)
    def fr(q): v=[q[i]-F(c0[i]) for i in range(3)];return v[0],v[1]*F(up[1])+v[2]*F(up[2]),v[1]*F(ax[1])+v[2]*F(ax[2])
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,.780,.850),(.165,.140,.165));d=blend(d,egg(q,(.098,.700,.895),(.082,.105,.110)),.05);d=blend(d,rod(q,(0,.705,.930),(0,.566,1.170),.124,.074),.06);d=blend(d,rod(q,(0,.800,.930),(0,.622,1.185),.052,.036),.035)
        s=(zz-1.0)*.86-(y-.70)*.5;d=d-.0055*np.maximum(np.sin(s*86),-.35)*g_(s-.155,.060)*sm(.60,.63,y)*(1-sm(.075,.10,x));d=np.maximum(d,np.where(zz>.95,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,(.128,.806,.972),(.038,.031,.042)))
        X,Y,Z_=fr(p_);r=np.sqrt((X/.092)**2+((Y-.004)/.076)**2);w=np.maximum(np.abs(Z_)-.019,0);D=np.sqrt(np.maximum((r-.80)*.080,0)**2+w**2)-.0165;D=D-.004*g_(r-.86,.10);D=np.maximum(D,-egg((np.abs(X),Y,Z_),(.036,.006,.030),(.0125,.0195,.022)));D=np.maximum(D,-egg((X,Y,Z_),(0,-.052,.030),(.007,.030,.014)))
        lp=horn(q,[(0,.489,1.180),(.036,.492,1.168),(.062,.502,1.130),(.076,.527,1.070),(.092,.562,.995),(.106,.592,.950)],[.007,.0085,.0095,.0095,.0090,.003],12)
        br=low(horn(q,[(.050,.858,1.000),(.095,.862,.992),(.140,.848,.955),(.172,.828,.890)],[.008,.021,.019,.002],9),horn(q,[(.070,.872,.985),(.118,.886,.945),(.160,.880,.880)],[.007,.018,.002],7))
        wt=low(egg(q,(.112,.700,1.012),(.018,.016,.018)),egg(q,(.102,.640,1.075),(.013,.012,.013)));return [(d,'sk'),(D,'di'),(lp,'lp'),(br,'br'),(wt,'wt')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,58,16)-.5)*.35;t=np.clip(.62+1.7*s-.45*sm(.76,.86,y)+.35*sm(.70,.62,y),0,1);c=mix(D_,M_*1.12,t[:,None]);c=mix(c,L_*.92,(.60*sm(.62,.54,y+.05*s)*sm(.86,.98,zz))[:,None]);c=mix(c,rc(disc)*.80,(.75*sm(1.13,1.18,zz))[:,None]);sc=(zz-1.0)*.86-(y-.70)*.5
        c=c*(1-.35*sm(.1,-.9,np.sin(sc*86))*g_(sc-.155,.060)*sm(.60,.63,y))[:,None];return mix(c,D_*.55,(.80*np.clip(1-ball((x,y,zz),(.128,.806,.965),0)/.062,0,1)**.6)[:,None])
    def dic(p_): X,Y,Z_=fr(p_);n=fbm(p_[0]*30,p_[1]*30,p_[2]*30,2);c=mix(rc(disc)*.82,rc(disc)*1.10,n[:,None]);return mix(c,rc(0x3A1A1C),np.clip(1-egg((np.abs(X),Y,Z_),(.036,.006,.022),(.0105,.0165,.030))/.004,0,1)[:,None])
    IV=lambda y1,y2:Mat(lambda p_:mix(rc(0x9A7440),rc(tusk),sm(y1,y2,p_[1]+.02*noise(p_[0]*60,p_[1]*60,p_[2]*60))[:,None]),shine=.65)
    m=dict(sk=hairy(skc,.35,.0040,52,16),di=Mat(dic,shine=.55),lp=Mat(0x2C1A1C,shine=.5),br=hairy(lambda p_:mix(D_*.7,M_,np.clip(streak(p_,60,20)*1.2,0,1)[:,None]),.6,.007,60,22),wt=hairy(lambda p_:D_*1.1+0*p_[0][:,None],.4,.002),bo=IV(.45,.53),fu=None)
    if SOFT: mug(((0,.548,1.198),(.095,.080,.050)),((.128,.806,.972),(.038,.031,.042)),[(0,.489,1.180),(.036,.492,1.168),(.062,.502,1.130),(.076,.527,1.070),(.092,.562,.995),(.106,.592,.950)],.095,skc,z)
    solo=[piece(H,'Head',f,{k:v for k,v in m.items() if v is not None},(-.215,.44,.68),(.215,.94,1.26),1900,.0074,z)]
    up_=[([(.060,.520,1.110),(.098,.512,1.128),(.126,.545,1.140),(.128,.590,1.138)],[.016,.0165,.012,.0015])]
    solo.append(piece(H,'Head',lambda p_:[(low(*[horn(X_(p_),P,R_,8) for P,R_ in up_]),'bo')],dict(bo=IV(.50,.545)),(-.16,.48,1.08),(.16,.61,1.17),130,.0056,z))
    # баки светлее шкуры, челка между ушами
    A=fan(g,.742,.165,.905,.130,.0270,np.linspace(-2.5,-.75,6),.95)+fan(g,.742,.185,.830,.175,.0320,np.linspace(-2.6,-.55,6)+.1,.95)
    for x_,l in((.0,.115),(.045,.130),(.090,.110)): b=V3(x_,.905-.12*x_,.900-.2*x_);A.append(([tuple(b),tuple(b+[x_*.2,.040,.010]),tuple(b+[x_*.4,.062,-.050]),tuple(b+[x_*.5,.052,-l])],[.020,.027,.022,.0015]))
    def fuc(p_): x,y,zz=X_(p_);t=np.clip((np.hypot(x,y-.742)-.15)/.15+(.90-zz)*.6,0,1);s=streak(p_,60,20)-.5;c=mix(D_,M_*.95,np.clip(t+.8*s,0,1)[:,None]);return mix(c,mix(M_*.8,L_*1.12,np.clip(t*1.25+.5*s,0,1)[:,None]),sm(.76,.66,y+.05*s)[:,None])
    solo.append(tufts(H,'Head',A,fuc,(-.36,.42,.62),(.36,1.00,1.00),1700,.0088,z))
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,.505+(y-.505)/.72,zz),(0,.560,.955),(0,.468,1.150),.088,.050)*.72;d=np.maximum(d,y-y0(zz)+.012);lp=horn(q,[(0,.472,1.172),(.034,.474,1.160),(.050,.485,1.120),(.064,.510,1.055),(.078,.545,.985)],[.0065,.0075,.008,.008,.003],9)
        t=horn(q,[(.052,.478,1.082),(.112,.474,1.108),(.158,.535,1.142),(.164,.615,1.140),(.140,.690,1.112)],[.0245,.0275,.0245,.0165,.0015],12);go=low(*[horn(q,[tuple(V3(a,.475+.42*(1.12-c)*.8,c)+[0,.012,0]),tuple(V3(a,.475+.42*(1.12-c)*.8,c)+[.003,-l*.5,-.010]),tuple(V3(a,.475+.42*(1.12-c)*.8,c)+[0,-l,-.034])],[.019,.020,.0015],6) for a,c,l in((.0,1.105,.060),(.026,1.060,.075),(.0,1.020,.090),(.046,1.000,.090),(.022,.965,.100))]);return [(d,'jw'),(lp,'lp'),(t,'bo'),(go,'be')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:mix(M_*.8,L_*.8,np.clip(streak(p_,58,16)*1.1,0,1)[:,None]),.35,.004,58,16),lp=m['lp'],bo=m['bo'],be=hairy(lambda p_:mix(M_*.7,L_*1.1,sm(.52,.42,p_[1])[:,None]),.7,.005,60,30)),(-.20,.36,.92),(.20,.72,1.19),1000,.0068,z,relief=('be',)))
    q=lambda n:V3(*p(n+'.L'))/z;ec=lambda t,s:mix(M_*.85,D_*.7,np.clip(t*1.1+.9*s,0,1)[:,None])
    pair=[('Ear1',conch(H,(.112,.872,.815),(.250,1.035,.735),[.056,.062,.040,.003],.42,(ec,0x9A5E50,L_*.9),z,300,.0072,.050,tuft=[((-.030,-.004,.024),(.020,.062,.012),.014),((-.004,-.010,.028),(.040,.070,.006),.015),((.022,-.014,.024),(.052,.052,.0),.013)]))]
    sock=lambda p_,t:mix(M_*.80,D_*.95,np.clip(t*1.8+.8*(streak((p_[0],p_[2],p_[1]),56,14)-.5),0,1)[:,None])
    pair+=shanks(H,q,z,(.086,.056,.050),(.105,.080,.060,.050,.048),1.42,sock,horny,(300,200,230,320),fluff_=.35,wid=1.12);return finish(H,pair,solo,0)
# ================================================================ олень
def antler(z=1.,cols=(0x7E5A40,0xDDBE90,0xFFF6DE),lit=0.,snap=False):
    """рог: ствол дугой, отростки, розетка у корня, желобки вдоль. Возвращает формулу, материал, границы и концы отростков"""
    T=[([(.052,1.775,.690),(.078,1.850,.660),(.128,1.945,.585),(.225,2.050,.490),(.345,2.150,.440),(.430,2.265,.470),(.455,2.385,.560)],[.036,.031,.029,.027,.024,.019,.002]),
       ([(.080,1.852,.665),(.104,1.880,.775),(.128,1.960,.862),(.135,2.065,.895)],[.021,.020,.015,.0015]),
       ([(.150,1.972,.560),(.205,2.010,.665),(.250,2.095,.735),(.262,2.200,.750)],[.021,.019,.014,.0015]),
       ([(.300,2.118,.455),(.318,2.205,.540),(.310,2.305,.605)],[.019,.016,.0015]),
       ([(.395,2.212,.452),(.485,2.275,.400),(.545,2.385,.360)],[.019,.016,.0015]),
       ([(.265,2.088,.468),(.330,2.110,.335),(.365,2.190,.245)],[.018,.015,.0015])]
    def f(p_):
        q=X_(p_);d=low(*[horn(q,P,R_,12 if i==0 else 8) for i,(P,R_) in enumerate(T)]);a=np.arctan2(q[2]-.690+.9*(q[1]-1.80)*.4,q[0]-.056);b=egg(q,(.054,1.792,.686),(.050,.020,.050))-.005*np.sin(a*9);return [(low(d,b),'an')]
    a,b,c=(rc(h) for h in cols);tips=[V3(*P[-1]) for P,_ in T]
    def col(p_): q=X_(p_);e=np.min([ball(q,tuple(t),0) for t in tips],0);t=np.clip(1-e/.26,0,1);s=fbm(p_[0]*60,p_[1]*22,p_[2]*60,2);k=mix(mix(a,b,np.clip(sm(1.79,2.05,q[1])*.8+.7*(s-.45),0,1)[:,None]),c,(sm(.25,.95,t))[:,None]);return k
    m=Mat(col,shine=.35,rise=lambda p_:.0045*fbm(p_[0]*70,p_[1]*16,p_[2]*40,2),edge=.7)
    if lit: m.lit=lit
    return f,dict(an=m),(-.60,1.755,.18),(.60,2.42,.94),tips
def cervid(H,p,z=1.,main=0xB06A3A,dark=0x5A3322,light=0xF4E4C6,nose=0x2A1E1E,horny=0x2B2120,inner=0xD9A08A,horns=None,soot=.55,seed=6,sock=None):
    """олень: тонкая морда с тёмной спинкой и белым кольцом у ноздрей, слёзница перед глазом, скулы, уши листом, рога, сухие ноги с копытами"""
    M_,D_,L_=rc(main),rc(dark),rc(light);g=np.random.default_rng(seed);y0=lambda z_:1.506-.13*(z_-.87)
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,1.722,.728),(.104,.092,.130));d=blend(d,egg(q,(.066,1.655,.800),(.056,.078,.098)),.045);d=blend(d,rod((x,y,zz),(0,1.650,.840),(0,1.545,1.000),.080,.051),.05);d=blend(d,rod(q,(0,1.600,.810),(0,1.525,.985),.078,.040),.03);d=blend(d,rod(q,(0,1.728,.820),(0,1.585,1.018),.038,.026),.025);d=blend(d,egg(q,(.027,1.520,1.004),(.031,.032,.040)),.018);d=blend(d,egg(q,(.052,1.775,.690),(.040,.045,.045)),.03)
        d=np.maximum(d,np.where(zz>.88,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,(.116,1.704,.822),(.030,.034,.044)));d=d+.0050*g_(np.hypot((y-1.655-.55*(zz-.885)*-1),x-.090)*1.,.010)*sm(.93,.89,zz)*sm(.845,.865,zz)
        no=blend(egg(q,(0,1.572,1.034),(.038,.028,.024)),egg(q,(.026,1.560,1.030),(.022,.024,.022)),.012);no=blend(no,rod(q,(0,1.555,1.046),(0,1.505,1.036),.010,.007),.010);no=np.maximum(no,-horn(q,[(.012,1.566,1.064),(.024,1.560,1.056),(.040,1.566,1.040),(.046,1.578,1.026)],[.0065,.0090,.0065,.003],7))
        lp=horn(q,[(0,1.486,1.036),(.028,1.484,1.024),(.046,1.488,.985),(.058,1.497,.930),(.068,1.508,.885)],[.0052,.0060,.0064,.0062,.002],10)
        br=horn(q,[(.070,1.768,.850),(.100,1.776,.838),(.126,1.762,.800),(.136,1.735,.760)],[.004,.0105,.0100,.002],8);return [(d,'sk'),(no,'no'),(lp,'lp'),(br,'br')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,64,18)-.5)*.35;c=mix(M_*.80,M_*1.10,np.clip(.55+1.2*s,0,1)[:,None]);h=y-(1.728-.72*(zz-.82));c=mix(c,D_,(soot*1.3*sm(.050,.024,x+.02*s)*sm(.86,.93,zz)*sm(-.06,-.02,h)).clip(0,1)[:,None]);c=mix(c,D_*.9,(.65*sm(1.78,1.82,y+.03*s)*sm(.80,.72,zz))[:,None])
        w=sm(.955,.985,zz+.018*s-.25*(y-1.55))*sm(1.030,1.010,zz-.4*(y-1.55)*0);c=mix(c,L_*(.95+.15*s)[:,None],np.clip(w,0,1)[:,None]);c=mix(c,L_*.95,(.85*sm(1.600,1.560,y+.03*s+.2*(zz-.9))*sm(.80,.86,zz))[:,None])
        e=ball((x,y,zz),(.116,1.704,.820),0);c=mix(c,L_*.92,(.75*sm(.066,.050,e+.010*s))[:,None]);c=mix(c,D_*.45,sm(.046,.036,e)[:,None]);t=np.hypot(y-1.655+.55*(zz-.885),0*x);return mix(c,D_*.5,(.7*g_(t,.008)*sm(.935,.90,zz)*sm(.850,.870,zz)*sm(.06,.08,x))[:,None])
    m=dict(sk=hairy(skc,.35,.0030,60,18),no=Mat(lambda p_:mix(rc(nose),rc(nose)*2.3+.05,sm(1.580,1.600,p_[1])[:,None]),shine=.8),lp=Mat(0x2A1A1A,shine=.5),br=hairy(lambda p_:mix(M_*.7,D_*.8,np.clip(streak(p_,66,22)*1.3,0,1)[:,None]),.5,.004,66,22))
    if SOFT: mug(((0,1.568,1.034),(.040,.030,.028)),((.116,1.704,.822),(.030,.034,.044)),[(0,1.486,1.036),(.028,1.484,1.024),(.046,1.488,.985),(.058,1.497,.930),(.068,1.508,.885)],.068,skc,z)
    solo=[piece(H,'Head',f,m,(-.165,1.455,.58),(.165,1.840,1.075),1700,.0066,z)]
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,1.480+(y-1.480)/.80,zz),(0,1.530,.800),(0,1.464,.990),.066,.034)*.80;d=np.maximum(d,y-y0(zz)+.010);lp=horn(q,[(0,1.474,1.020),(.022,1.474,1.010),(.034,1.478,.975),(.046,1.488,.920)],[.0048,.0052,.0056,.002],8);to=horn(q,[(.006,1.478,.90),(.006,1.484,.96),(.005,1.480,1.000)],[.018,.018,.006],6);te=low(*[box(q,(a,1.485,1.012-a*.35),(.0052,.0085,.004),.002) for a in(.0055,.0165)]);return [(d,'jw'),(lp,'lp'),(to,'to'),(te,'te')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:L_*(.88+.25*(streak(p_,64,18)-.5))[:,None],.3,.003,60,18),lp=m['lp'],to=Mat(0xB0505A,shine=.5),te=Mat(0xF4E8CC,shine=.5)),(-.085,1.405,.74),(.085,1.530,1.040),460,.0056,z))
    # клочья: щёки, лоб между рогами, горло
    A=fan(g,1.672,.098,.760,.095,.0190,np.linspace(-2.7,-.95,6),1.0,back=.80,drop=.42)+[([(x_,1.790,.775),(x_*1.2,1.820,.785),(x_*1.6,1.822,.820),(x_*1.7,1.795,.850)],[.016,.0195,.015,.0015]) for x_ in(.0,.026)]
    def fuc(p_): x,y,zz=X_(p_);s=streak(p_,60,20)-.5;t=np.clip((.78-zz)/.09+.8*s+.3,0,1);c=mix(M_*.62,M_*1.12,t[:,None]);c=mix(c,L_*(.72+.4*t)[:,None],sm(1.665,1.625,y+.05*s)[:,None]);return mix(c,D_*(.8+.7*t)[:,None],sm(1.765,1.785,y)[:,None])
    solo.append(tufts(H,'Head',A,fuc,(-.19,1.47,.60),(.19,1.86,.88),620,.0074,z))
    F_,mm,lo,hi,tips=horns or antler();solo.append(piece(H,'Head',F_,mm,lo,hi,1700,.0098,z,relief=('an',)))
    q=lambda n:V3(*p(n+'.L'))/z;ec=lambda t,s:mix(M_*.88,D_*.8,np.clip(sm(.55,.95,t)+.8*s,0,1)[:,None])
    pair=[('Head',conch(H,(.092,1.752,.665),(.335,1.830,.592),[.026,.064,.056,.004],.34,(ec,inner,L_),z,330,.0072,.050,tuft=[((.030,-.018,.030),(.090,.030,.010),.0115),((.034,.004,.030),(.110,.038,.006),.0125),((.030,.024,.026),(.085,.050,.0),.0110)],bend=(0,-.012,.012),bone='Head'))]
    sk_=sock or (lambda p_,t:mix(mix(M_*.86,D_*1.05,np.clip(sm(.05,.45,t)+.8*(streak((p_[0],p_[2],p_[1]),60,14)-.5),0,1)[:,None]),L_*.86,(.0*t)[:,None]))
    pair+=shanks(H,q,z,(.052,.0325,.034),(.080,.060,.046,.034,.034),1.18,sk_,horny,(280,220,300,200),fluff_=None);R,head=finish(H,pair,solo,0);return R,head,[t*z*[s_,1,1] for t in tips for s_ in(1,-1)]
def stagbody(r,z,main,light,dark,tris=1300):
    """гибкое туловище оленя: холка, круп, шея столбом, лопатки и бёдра"""
    from sculpt import ell,cone,V as v_
    from plush import sculpt
    q=lambda *a:v_(*a)*z;pos=lambda n:r.pos[r.i(n)];ps=[ell(q(0,1.135,-.660),q(.205,.255,.270),main,'Back',k=.09*z),ell(q(0,1.105,-.330),q(.205,.250,.330),main,'Torso',k=.12*z),ell(q(0,1.105,-.020),q(.200,.262,.300),main,'Torso2',k=.12*z),ell(q(0,1.110,.215),q(.190,.285,.205),main,'Torso3',k=.10*z),cone(q(0,1.200,.285),q(0,1.420,.500),.170*z,.120*z,main,'Neck1','Neck2',k=.10*z),cone(q(0,1.420,.500),q(0,1.660,.665),.120*z,.090*z,main,'Neck3',k=.06*z),ell(q(0,1.700,.700),q(.075,.075,.075),main,'Head',k=.04*z),
        cone(q(0,1.255,-.880),q(0,1.200,-.985),.045*z,.040*z,light,'Tail1',k=.04*z),cone(q(0,1.200,-.985),q(0,1.090,-1.015),.044*z,.010*z,light,'Tail1',k=.03*z)]
    for sd,s in(('.L',1),('.R',-1)):
        a,m=pos('FrontUpperLeg'+sd),pos('FrontLowerLeg'+sd);b,u,l=pos('BackLeg'+sd),pos('BackUpperLeg'+sd),pos('BackLowerLeg'+sd)
        ps+=[ell(a+q(-s*.035,.03,-.01),q(.085,.190,.130),main,'FrontUpperLeg'+sd,k=.08*z),cone(a+q(-s*.015,-.10,.0),m+q(0,.02,0),.088*z,.052*z,main,'FrontUpperLeg'+sd,k=.05*z),ell(b+q(-s*.030,-.150,.010),q(.105,.235,.200),main,'BackLeg'+sd,k=.09*z),cone(u+q(-s*.01,.06,-.03),u+(l-u)*.72,.110*z,.056*z,main,'BackUpperLeg'+sd,k=.06*z)]
    return sculpt(r,ps,.030*z,tris)
def fleck(f,at,places,col,size=.13,glow=0.):
    """пятна в шерсти: клок, ближайший к месту (s, a, сторона[, размер]), светлеет целиком"""
    from fur import CLUMP as q_
    n=len(f.v)//q_;q=f.v.reshape(n,q_,3)[:,3 if q_==15 else 1];s,a=at(q);x=q[:,0];c=rgb(col);on=np.zeros(n,bool)
    for S,A,sd,*_ in places: d=(s-S)**2*1.4+(a-A)**2*2.+(x*sd<0)*9;on[d.argmin()]=True
    i=on[f.f//q_].all(1);k=f.cc[i];l=k.max(2,keepdims=True);z=c*np.clip(l/np.maximum(l.max(),.01)*1.05,.55,1.05)
    if q_==15: T=np.zeros(15);T[2:5]=.25;T[5:]=1.;w=T[f.f[i]%q_][...,None];z=k*(1-w)+z*w;i=i&(f.f%q_>=5).all(1);f.cc[on[f.f//q_].all(1)]=z;f.fc[i]=c          # светлеет не весь клок, а его конец: пятно выходит меньше
    else: f.cc[i]=z;f.fc[i]=c
    if glow: f.em=np.array(f.em,float);f.em[i]=glow
    return f
def dapple(places,col,size=.040,glow=0.):
    """те же пятна на гладкой шкуре (версия 372): рисунок для coats.wear, край потом распадается на пряди при росписи"""
    def f(q):
        d=np.full(len(q.s),-9.)
        for S,A,sd,*k in places: d=np.maximum(d,np.where(q.side==sd,size*(k[0] if k else 1.)-np.sqrt((q.s-S)**2*.75+(q.a-A)**2*1.1),-9.))
        return d+.005*np.sin(q.s*70+q.a*41)
    return (f,col,glow) if glow else (f,col)
# ================================================================ заяц
def leporid(H,p,z=.5,main=0xB98A60,dark=0x5A3A28,light=0xF3E4CC,inner=0xE2A08E,nose=0xD07A74,seed=8):
    """кролик, начерчен вдвое крупнее (z=.5): круглая голова, щёки-подушечки, резцы, уши лодочкой с тёмными концами, пушистые лапы"""
    M_,D_,L_=rc(main),rc(dark),rc(light);g=np.random.default_rng(seed);y0=lambda z_:.978-.03*(z_-.69)
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,1.095,.555),(.165,.160,.200));d=blend(d,egg(q,(.092,1.045,.655),(.088,.092,.110)),.05);d=blend(d,egg(q,(0,1.050,.760),(.085,.082,.092)),.06);d=blend(d,egg(q,(.036,1.008,.815),(.050,.046,.052)),.018)
        d=np.maximum(d,np.where(zz>.70,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,(.150,1.122,.655),(.050,.060,.066)));no=blend(egg(q,(0,1.058,.846),(.026,.018,.018)),rod(q,(0,1.052,.856),(0,1.012,.858),.0075,.005),.012);no=np.maximum(no,-egg(q,(.020,1.050,.862),(.009,.006,.012)))
        lp=horn(q,[(0,.985,.862),(.034,.977,.852),(.060,.975,.815),(.080,.982,.755),(.094,.996,.710)],[.0065,.0075,.0078,.0076,.002],9);te=low(*[box((np.abs(p_[0]),y,zz),(.0125,.962,.842),(.0105,.024,.007),.004)]);br=horn(q,[(.090,1.185,.700),(.135,1.196,.665),(.168,1.178,.610)],[.005,.013,.002],7)
        return [(d,'sk'),(no,'no'),(lp,'lp'),(te,'te')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,40,12)-.5)*.35;c=mix(M_*.80,M_*1.14,np.clip(.55+1.2*s,0,1)[:,None]);c=mix(c,D_*1.25,(.55*sm(1.17,1.25,y+.04*s)*sm(.70,.58,zz))[:,None]);w=sm(1.050,1.010,y-.22*(zz-.76)+.04*s)*sm(.56,.66,zz);w=np.maximum(w,sm(.795,.825,zz+.03*s)*sm(1.075,1.045,y));c=mix(c,L_*(.95+.18*s)[:,None],np.clip(w,0,1)[:,None])
        e=ball((x,y,zz),(.150,1.118,.655),0);c=mix(c,L_*.95,(.85*sm(.112,.088,e+.018*s))[:,None]);c=mix(c,D_*.45,sm(.072,.060,e)[:,None]);dots=sm(.35,.75,np.sin(zz*150)*np.sin(y*150+1.))*g_(zz-.815,.035)*g_(y-1.010,.024)*sm(.03,.05,x);return c*(1-.4*dots)[:,None]
    if SOFT: mug(((0,1.050,.850),(.028,.030,.022)),((.150,1.122,.655),(.050,.060,.066)),[(0,.985,.862),(.034,.977,.852),(.060,.975,.815),(.080,.982,.755),(.094,.996,.710)],.110,skc,z)
    m=dict(sk=hairy(skc,.35,.0060,40,12),no=Mat(nose,shine=.6),lp=Mat(0x5A3028,shine=.4),te=Mat(0xFFF6E0,shine=.6),br=hairy(lambda p_:mix(M_*.7,L_,np.clip(streak(p_,40,16)*1.2,0,1)[:,None]),.5,.006,40,16));solo=[piece(H,'Head',f,m,(-.225,.93,.33),(.225,1.275,.90),1500,.0105,z)]
    def j(p_): q=X_(p_);x,y,zz=q;d=blend(egg(q,(0,.968,.745),(.062,.034,.085)),egg(q,(0,.962,.800),(.044,.028,.036)),.02);d=np.maximum(d,y-y0(zz)+.010);lp=horn(q,[(0,.966,.836),(.026,.964,.826),(.046,.966,.790),(.064,.974,.730)],[.0058,.0066,.0068,.002],7);return [(d,'jw'),(lp,'lp')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:L_*(.90+.2*(streak(p_,40,12)-.5))[:,None],.3,.005,40,12),lp=m['lp']),(-.10,.91,.63),(.10,.995,.87),190,.0100,z))
    A=fan(g,1.085,.150,.620,.170,.0260,np.linspace(-2.75,-1.40,8),1.0,back=.80,drop=.40)+[([(x_,1.222,.590),(x_*1.1+.004,1.240,.635),(x_*1.25+.006,1.216,.700),(x_*1.35+.008,1.160,.748)],[.020,.024,.017,.0015]) for x_ in(.0,.036,.070)]
    def fuc(p_): x,y,zz=X_(p_);s=streak(p_,38,14)-.5;t=np.clip((.64-zz)/.12+.8*s+.3,0,1);c=mix(M_*.66,M_*1.14,t[:,None]);c=mix(c,L_*(.76+.32*t)[:,None],sm(1.065,1.02,y+.05*s)[:,None]);return mix(c,mix(D_,M_,.45),(.7*sm(1.22,1.25,y))[:,None])
    solo.append(tufts(H,'Head',A,fuc,(-.32,.80,.36),(.32,1.33,.80),1000,.0095,z,.009))
    ec=lambda t,s:mix(M_*.98,D_*.85,np.clip(sm(.62,.80,t+.12*s)+.4*s,0,1)[:,None])
    pair=[('Ear1',conch(H,(.080,1.215,.505),(.190,1.900,.300),[.052,.092,.074,.006],.40,(ec,inner,L_),z,400,.0115,.055,tuft=[((-.022,-.012,.030),(.004,.120,.004),.017),((.010,-.018,.034),(.022,.150,.0),.018),((.040,-.010,.028),(.040,.110,-.006),.016)],bend=(-.012,0,.020)))]
    q=lambda n:V3(*p(n+'.L'))/z;a,c=q('FrontLowerLeg'),q('FF');n1,n2,n3=q('BackUpperLeg'),q('BackLowerLeg'),q('FFB');fu=hairy(lambda p_:mix(M_*.92,L_*.95,np.clip(sm(.20,.07,p_[1])+.8*(streak((p_[0],p_[2],p_[1]),40,12)-.5),0,1)[:,None]),.45,.006,40,40)
    d=c-a;pair.append(('FrontLowerLeg',limb(H,'FrontLowerLeg.L',[a+[0,.06,-.01],a+d*.3,a+d*.75,c+[0,.01,0]],[.066,.058,.046,.048],fu,170,z,cell=.0115)));d=n2-n1;pair.append(('BackUpperLeg',limb(H,'BackUpperLeg.L',[n1,n1+d*.5,n2],[.09,.082,.052],fu,130,z,cell=.0125)));d=n3-n2;pair.append(('BackLowerLeg',limb(H,'BackLowerLeg.L',[n2,n2+d*.4,n3+[0,.01,0]],[.052,.046,.046],fu,130,z,cell=.0115)))
    for bn,e_,ln in(('FF',c,.060),('FFB',n3,.125)):
        def pw(p_,e=e_,ln=ln):
            x,y,zz=[p_[i]-F(e[i]) for i in range(3)];d=egg((x,y,zz),(0,-.008,ln*.45),(.058,.046,ln+.020));d=blend(d,egg((x,y,zz),(0,.010,0),(.050,.044,.050)),.03)
            for t in(-.034,0.,.034): d=blend(d,egg((x,y,zz),(t,-.014,ln*1.25-abs(t)*.6),(.024,.030,.036)),.010)
            return [(np.maximum(d,-(y+.056)),'fu')]
        pair.append((bn,piece(H,bn+'.L',pw,dict(fu=hairy(lambda p_:L_*(.90+.30*(streak(p_,40,14)-.5))[:,None],.4,.006,40,14)),e_-[.085,.062,.09],e_+[.085,.075,ln*1.7+.06],170,.0110,z)))
    return finish(H,pair,solo,0)

# ================================================================ козы и овца
from gravelord import hornt
CURL=[(.050,1.440,.745),(.072,1.560,.715),(.120,1.622,.600),(.176,1.560,.468),(.216,1.420,.440),(.246,1.305,.530),(.268,1.280,.665),(.300,1.335,.775),(.330,1.400,.810)]
IBEX=[(.046,1.440,.740),(.064,1.590,.728),(.100,1.745,.630),(.142,1.838,.462),(.180,1.832,.275),(.200,1.745,.135)]
def caprine(kind,cols=(0x4A382E,0x8A7058,0xD8C6A4),lit=None):
    """рога: ibex саблей с узлами спереди, curl бараньим завитком с кольцами. lit — цвет жара в бороздах"""
    P,R_,n,rib=(IBEX,[.050,.049,.043,.035,.023,.003],20,24.) if kind=='ibex' else (CURL,[.066,.074,.072,.065,.056,.046,.034,.019,.003],34,30.)
    def wave(t): return np.abs(np.sin(t*rib))**.7
    def f(p_):
        q=X_(p_);d,t=hornt(q,P,R_,n);w=wave(t);top=1-sm(.78,.97,t);r=d-(.0085 if kind=='ibex' else .0120)*(w-.5)*top;o=[(r,'an')]
        if lit: o.append((d+.0012+.02*(1-sm(.04,.12,t))+.03*sm(.80,.90,t),'lv'))
        return o
    a,b,c=(rc(h) for h in cols)
    def col(p_): d,t=hornt(X_(p_),P,R_,n);s=fbm(p_[0]*50,p_[1]*50,p_[2]*50,2)-.5;k=mix(mix(a,b,np.clip(t*2.4+.8*s,0,1)[:,None]),c,np.clip(sm(.45,1.,t)+.5*s*sm(.3,.6,t),0,1)[:,None]);return k*(.62+.46*wave(t)*(1-sm(.78,.97,t))+.42*sm(.78,.97,t))[:,None]
    m=dict(an=Mat(col,shine=.4,rise=lambda p_:.004*fbm(p_[0]*60,p_[1]*60,p_[2]*60,2),edge=.7))
    if lit: m['lv']=Mat(lit,shine=.2);m['lv'].lit=.95
    lo=np.min(P,0)-max(R_)-.012;hi=np.max(P,0)+max(R_)+.012;return f,m,(-hi[0],lo[1],lo[2]),tuple(hi)
def caprid(H,p,z=1.,main=0x4A3530,dark=0x2A1E1E,light=0xD9C5A4,muz=0xE8DCC4,inner=0xC08A7C,horny=0x231C1E,horns='ibex',hcols=(0x4A382E,0x8A7058,0xD8C6A4),lit=None,beard=0xDCCFB8,shift=(0,0,0),seed=6,sock=None,stripe=.85,legs_=((.056,.036,.038),(.082,.062,.047,.036,.038),1.28),wool=None):
    """коза и овца: горбатый нос, раздутые ноздри, толстые губы, светлая полоса от глаза к носу, уши лодочкой в стороны, рога, борода на челюсти"""
    M_,D_,L_,W_=rc(main),rc(dark),rc(light),rc(muz);g=np.random.default_rng(seed);y0=lambda z_:1.246-.30*(z_-.88);S=dict(shift=shift)
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,1.372,.738),(.100,.092,.118));d=blend(d,egg(q,(.062,1.318,.800),(.050,.068,.085)),.04);d=blend(d,rod((x,y,zz),(0,1.330,.815),(0,1.272,.985),.074,.047),.045);d=blend(d,rod(q,(0,1.396,.805),(0,1.318,.988),.036,.027),.028)
        d=blend(d,egg(q,(.025,1.270,1.004),(.026,.031,.034)),.016);d=blend(d,rod(q,(.030,1.236,.990),(.048,1.246,.920),.022,.020),.014);d=blend(d,egg(q,(.052,1.434,.722),(.042,.036,.044)),.03)
        d=np.maximum(d,np.where(zz>.880,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,(.093,1.394,.790),(.026,.031,.042)));d=np.maximum(d,-horn(q,[(.010,1.262,1.052),(.022,1.268,1.044),(.040,1.284,1.026),(.050,1.300,1.004)],[.0045,.0085,.0070,.002],8));d=d+.0035*g_(x,.004)*sm(1.0,1.02,zz)*sm(1.262,1.25,y)
        d=d+.0040*g_(y-1.300+.35*(zz-.90),.010)*sm(.95,.91,zz)*sm(.85,.87,zz)*sm(.05,.07,x)
        lp=horn(q,[(0,1.203,1.026),(.024,1.204,1.018),(.042,1.212,.985),(.052,1.228,.935),(.060,1.244,.885)],[.0062,.0074,.0076,.0072,.002],10)
        br=horn(q,[(.052,1.442,.832),(.084,1.450,.818),(.110,1.438,.782),(.122,1.412,.738)],[.004,.0120,.0115,.002],9);return [(d,'sk'),(lp,'lp'),(br,'br')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,62,18)-.5)*.35;c=mix(D_,M_*1.12,np.clip(.62+1.3*s,0,1)[:,None]);w=sm(.965,.995,zz+.02*s-.12*(y-1.27));c=mix(c,W_*(.95+.15*s)[:,None],w[:,None]);c=mix(c,W_*.9,(.8*sm(1.262,1.225,y+.03*s+.25*(zz-.9))*sm(.80,.86,zz))[:,None])
        t=np.clip((zz-.80)/.19,0,1);ln=np.hypot(x-(.090-.050*t),y-(1.400-.112*t));c=mix(c,L_*(.96+.2*s)[:,None],(stripe*sm(.026,.013,ln+.006*s)*sm(.815,.835,zz))[:,None])
        e=ball((x,y,zz),(.093,1.394,.790),0);c=mix(c,L_*.9,(stripe*.8*sm(.060,.048,e+.010*s))[:,None]);c=mix(c,D_*.45,sm(.044,.035,e)[:,None]);n=horn((x,y,zz),[(.010,1.262,1.046),(.022,1.268,1.040),(.040,1.284,1.022),(.050,1.300,1.0)],[.010,.014,.012,.004],7);c=mix(c,rc(0x8A5A54),(.75*sm(.010,.0,n))[:,None]);return mix(c,rc(0x201418),sm(.0,-.006,n)[:,None])
    m=dict(sk=hairy(skc,.35,.0032,60,18),lp=Mat(0x3A2428,shine=.5),br=hairy(lambda p_:mix(D_*.9,M_*1.1,np.clip(streak(p_,66,22)*1.3,0,1)[:,None]),.5,.004,66,22))
    if SOFT: mug(((0,1.275,1.035),(.046,.030,.030)),((.093,1.394,.790),(.026,.031,.042)),[(0,1.203,1.026),(.024,1.204,1.018),(.042,1.212,.985),(.052,1.228,.935),(.060,1.244,.885)],.066,skc,z,shift)
    solo=[piece(H,'Head',f,m,(-.160,1.180,.585),(.160,1.490,1.062),1500,.0068,z,**S)]
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,1.212+(y-1.212)/.80,zz),(0,1.236,.850),(0,1.192,.985),.060,.036)*.80;d=np.maximum(d,y-y0(zz)+.010);lp=horn(q,[(0,1.188,1.018),(.022,1.189,1.010),(.036,1.197,.978),(.046,1.214,.925)],[.0056,.0062,.0064,.002],8);te=low(*[box(q,(a_,1.200,1.004-a_*.35),(.0058,.0100,.0045),.002) for a_ in(.006,.0185)]);to=horn(q,[(.006,1.212,.89),(.006,1.206,.95),(.005,1.200,.990)],[.019,.018,.006],6);return [(d,'jw'),(lp,'lp'),(te,'te'),(to,'to')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:W_*(.86+.25*(streak(p_,62,18)-.5))[:,None],.3,.003,60,18),lp=m['lp'],te=Mat(0xF4E8CC,shine=.5),to=Mat(0xB0505A,shine=.5)),(-.082,1.125,.785),(.082,1.262,1.040),420,.0058,z,**S))
    if beard is not None:
        B_=rc(beard);A=[]
        for i,(x_,z_,l) in enumerate(((0,.985,.150),(.020,.970,.170),(0,.945,.205),(.030,.940,.165),(.016,.915,.200),(0,.890,.150),(.036,.900,.120))): b=V3(x_,1.172-.06*(z_-.94)*-1,z_);A.append(([tuple(b+[0,.018,0]),tuple(b+[x_*.25,-l*.38,.016]),tuple(b+[x_*.10,-l*.74,.004]),tuple(b+[-x_*.2,-l*1.05,-.030])],[.0165,.0205,.0150,.0015]))
        solo.append(tufts(H,'Maw',A,lambda p_:mix(B_*.55,B_*1.08,np.clip(sm(1.19,1.00,p_[1])+.9*(streak((p_[0],p_[2],p_[1]),62,16)-.5),0,1)[:,None]),(-.075,.935,.815),(.075,1.205,1.030),460,.0066,z,**S))
    # баки и чёлка
    if wool is None:
        A=fan(g,1.340,.092,.735,.085,.0180,np.linspace(-2.6,-1.05,5),1.0,back=.80,drop=.48)+[([(x_,1.462,.770),(x_*1.2+.002,1.478,.800),(x_*1.4+.004,1.462,.850),(x_*1.4+.004,1.425,.888+dz)],[.018,.0205,.0155,.0015]) for x_,dz in((.0,.010),(.028,-.008))]
        solo.append(tufts(H,'Head',A,lambda p_:mix(D_*.9,M_*1.25,np.clip((.78-p_[2])/.12+.9*(streak(p_,60,20)-.5)+.45,0,1)[:,None]),(-.185,1.175,.580),(.185,1.515,.905),520,.0074,z,**S))
    if horns: F_,mm,lo,hi=caprine(horns,hcols,lit);solo.append(piece(H,'Head',F_,mm,lo,hi,1500 if horns=='ibex' else 2500,.0085,z,relief=('an',),**S))
    q=lambda n:V3(*p(n+'.L'))/z;ec=lambda t,s:mix(M_*1.1,D_*.8,np.clip(sm(.45,.95,t)+.9*s,0,1)[:,None])
    pair=[('Head',conch(H,(.090,1.412,.690),(.300,1.352,.640),[.028,.056,.050,.004],.40,(ec,inner,L_*.95),z,300,.0070,.044,tuft=[((.028,-.014,.026),(.080,.004,.008),.0110),((.030,.008,.026),(.095,.010,.004),.0115)],bend=(0,.020,.008),bone='Head',**S))]
    sk_=sock or (lambda p_,t:mix(M_*1.1,D_*1.1,np.clip(sm(.05,.6,t)+.8*(streak((p_[0],p_[2],p_[1]),60,14)-.5),0,1)[:,None]))
    F1,B1,hk=legs_;pair+=shanks(H,q,z,F1,B1,hk,sk_,horny,(240,200,240,220),fluff_=None);R,head=finish(H,pair,solo,0);return R,head
def goatbody(r,main,belly,dark,z=1.,tail=True):
    """козье туловище: бочка, холка, лопатки и бёдра; без головы и голеней"""
    from sculpt import ell,cone,V as v_
    from plush import sculpt
    q=lambda *a:v_(*a)*z;pos=lambda n:r.pos[r.i(n)];ps=[ell(q(0,.905,-.375),q(.205,.235,.265),main,'Back',k=.09*z),ell(q(0,.900,-.060),q(.225,.250,.330),main,'Torso',k=.11*z),ell(q(0,.935,.265),q(.210,.275,.225),main,'Torso2',k=.10*z),cone(q(0,1.020,.400),q(0,1.230,.565),.170*z,.120*z,main,'Neck1','Neck2',k=.09*z),cone(q(0,1.230,.565),q(0,1.350,.690),.118*z,.090*z,main,'Neck3',k=.05*z),ell(q(0,1.370,.705),q(.070,.070,.070),main,'Head',k=.04*z)]
    if tail: ps.append(cone(q(0,1.020,-.600),q(0,1.115,-.700),.042*z,.014*z,dark,'Tail1',k=.03*z))
    for sd,s in(('.L',1),('.R',-1)):
        a,m=pos('FrontUpperLeg'+sd),pos('FrontLowerLeg'+sd);b,u,l=pos('BackLeg'+sd),pos('BackUpperLeg'+sd),pos('BackLowerLeg'+sd)
        ps+=[ell(a+q(-s*.030,.10,-.02),q(.080,.180,.115),main,'FrontUpperLeg'+sd,k=.07*z),cone(a+q(-s*.010,-.03,.0),m+q(0,.02,0),.090*z,.056*z,main,'FrontUpperLeg'+sd,k=.05*z),ell(b+q(-s*.030,.010,.0),q(.095,.200,.165),main,'BackLeg'+sd,k=.08*z),cone(u+q(-s*.01,.04,-.03),u+(l-u)*.70,.108*z,.058*z,main,'BackUpperLeg'+sd,k=.06*z)]
    return sculpt(r,ps,.028*z,1100)
def pad(q,k,w=1.):
    """верблюжья ступня: широкая мягкая подушка с двумя пальцами и ногтями спереди"""
    x,y,zz=[a/k for a in q];X=np.abs(x);d=blend(egg((x,y,zz),(0,-.012,.004),(.043*w,.034,.046)),egg((X,y,zz),(.021*w,-.024,.034),(.026*w,.024,.040)),.012);d=np.maximum(d,-(y+.046));return low(d,egg((X,y,zz),(.022*w,-.024,.070),(.013,.012,.010)))*k
def camelid(H,p,z=1.,main=0xD2A25F,dark=0x9A6A38,light=0xEFD4A2,inner=0xC98C70,horny=0x7A5636,seed=5):
    """верблюд: длинная горбоносая морда, раздвоенная губа, щели ноздрей, тяжёлые веки с ресницами, хохол, уздечка с кольцами и кистью, мягкие ступни"""
    M_,D_,L_=rc(main),rc(dark),rc(light);g=np.random.default_rng(seed);y0=lambda z_:1.785-.245*(z_-1.14);EY=(.106,1.896,1.100)
    def skull(q):
        x,y,zz=q;d=egg(q,(0,1.862,1.030),(.112,.106,.150));d=blend(d,egg(q,(.062,1.805,1.105),(.050,.066,.085)),.04);d=blend(d,rod(q,(0,1.842,1.120),(0,1.790,1.325),.080,.060),.05);d=blend(d,rod(q,(0,1.905,1.100),(0,1.835,1.330),.038,.032),.03)
        d=blend(d,egg(q,(.027,1.770,1.375),(.041,.054,.050)),.022);d=blend(d,egg(q,(.072,1.925,1.065),(.040,.036,.060)),.03);d=blend(d,egg(q,(.030,1.812,1.375),(.026,.022,.034)),.014);return d
    def f(p_):
        q=X_(p_);x,y,zz=q;d=skull(q);sk0=d;d=np.maximum(d,np.where(zz>1.165,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,EY,(.028,.030,.044)));no=horn(q,[(.014,1.800,1.428),(.028,1.814,1.416),(.046,1.822,1.388),(.056,1.818,1.360)],[.004,.0080,.0060,.002],8);d=np.maximum(d,-no);d=d+.0050*g_(x,.0045)*sm(1.385,1.405,zz)*sm(1.80,1.785,y)
        lp=horn(q,[(0,1.714,1.412),(.026,1.713,1.408),(.047,1.723,1.375),(.057,1.745,1.300),(.066,1.772,1.200)],[.0070,.0088,.0090,.0080,.002],10)
        br=horn(q,[(.066,1.946,1.140),(.098,1.944,1.128),(.124,1.926,1.092),(.134,1.900,1.046)],[.004,.0140,.0135,.002],9);la=low(*[horn(q,[tuple(V3(.104+.012*i,1.922-.006*i,1.146-.022*i)),tuple(V3(.118+.018*i,1.918-.004*i,1.172-.024*i)),tuple(V3(.134+.022*i,1.930-.004*i,1.186-.026*i))],[.0055,.0050,.001],5) for i in range(4)])
        w1=np.abs((zz-1.232)+.30*(y-1.80))-.0135;st=np.maximum(sk0-.0085,w1);w2=np.abs((zz-1.020)+.10*(y-1.86))-.0125;st=low(st,np.maximum(sk0-.0085,w2));cs=np.maximum(np.maximum(sk0-.0080,np.abs(y-1.822-.18*(zz-1.12))-.0110),np.maximum(1.020-zz,zz-1.232));st=np.maximum(low(st,cs),-(sk0+.006))
        rr=low(*[ring((q[0]-F(a_),q[1]-F(b_),q[2]-F(c_)),(0,0,0),.021,.0052,0) for a_,b_,c_ in((.086,1.840,1.224),)]);return [(d,'sk'),(lp,'lp'),(br,'br'),(la,'la'),(st,'st'),(rr,'go')]
    def skc(p_):
        x,y,zz=X_(p_);s=(streak(p_,50,15)-.5)*.35;c=mix(M_*.82,M_*1.12,np.clip(.55+1.2*s,0,1)[:,None]);c=mix(c,D_,(.60*sm(1.900,1.955,y+.03*s)*sm(1.12,1.02,zz))[:,None]);w=sm(1.270,1.335,zz+.02*s-.2*(y-1.78));c=mix(c,L_*(.95+.15*s)[:,None],w[:,None]);c=mix(c,L_*.92,(.7*sm(1.80,1.755,y+.03*s+.25*(zz-1.14)))[:,None])
        e=ball((x,y,zz),EY,0);c=mix(c,L_,(.65*sm(.070,.054,e+.012*s))[:,None]);c=mix(c,D_*.40,sm(.050,.040,e)[:,None]);n=horn((x,y,zz),[(.014,1.800,1.424),(.028,1.814,1.412),(.046,1.822,1.384),(.056,1.818,1.356)],[.010,.014,.012,.006],7);return mix(c,rc(0x5A3426),(.9*sm(.008,-.004,n))[:,None])
    LE=Mat(cloudy(0xB23A32,0x7A2226,26),shine=.35,edge=.9);m=dict(sk=hairy(skc,.35,.0035,50,15),lp=Mat(0x6A4232,shine=.35),br=hairy(lambda p_:mix(D_*.9,M_*1.05,np.clip(streak(p_,56,20)*1.3,0,1)[:,None]),.5,.004,56,20),la=Mat(0x2E1C18,shine=.3),st=LE,go=GOLD)
    if SOFT: mug(((0,1.800,1.400),(.050,.040,.040)),(EY,(.028,.030,.044)),[(0,1.714,1.412),(.026,1.713,1.408),(.047,1.723,1.375),(.057,1.745,1.300),(.066,1.772,1.200)],.080,skc,z)
    solo=[piece(H,'Head',f,m,(-.200,1.680,.850),(.200,1.985,1.455),2300,.0080,z)]
    def j(p_):
        q=X_(p_);x,y,zz=q;d=rod((x,1.735+(y-1.735)/.82,zz),(0,1.768,1.120),(0,1.698,1.340),.064,.040)*.82;d=blend(d,egg(q,(0,1.694,1.375),(.036,.027,.032)),.016);d=np.maximum(d,y-y0(zz)+.012);lp=horn(q,[(0,1.700,1.404),(.026,1.701,1.394),(.040,1.708,1.360),(.050,1.728,1.290)],[.0066,.0074,.0074,.002],8);te=low(*[box(q,(a_,1.716,1.384-a_*.3),(.0068,.0120,.0050),.002) for a_ in(.007,.0215)]);to=horn(q,[(.006,1.735,1.20),(.006,1.726,1.28),(.005,1.712,1.345)],[.022,.022,.007],6);return [(d,'jw'),(lp,'lp'),(te,'te'),(to,'to')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:L_*(.86+.25*(streak(p_,50,15)-.5))[:,None],.3,.003,50,15),lp=m['lp'],te=Mat(0xF0DEB4,shine=.5),to=Mat(0xB8606A,shine=.5)),(-.085,1.630,1.045),(.085,1.790,1.430),440,.0070,z))
    A=fan(g,1.830,.108,1.010,.120,.0240,np.linspace(-2.7,-1.25,6),1.0,back=.80,drop=.50)
    for i in range(9): a_=i/9*2*np.pi;x_=abs(.040*np.cos(a_));zz=.985+.055*np.sin(a_);A.append(([(x_,1.950,zz),(x_*1.4+.004,1.995,zz+.010*np.sin(a_)),(x_*2.0+.008,2.035,zz-.020),(x_*2.4+.010,2.050+.014*np.cos(a_*3),zz-.052)],[.021,.025,.019,.0015]))
    for x_,zz,l in((0,1.010,.075),(.018,.985,.090),(0,.965,.100)): A.append(([(x_,1.950,zz),(x_*1.2,2.000,zz+.006),(x_*1.6,2.040,zz-.012),(x_*2.2,1.965+l,zz-.045)],[.022,.026,.020,.0015]))
    solo.append(tufts(H,'Head',A,lambda p_:mix(mix(D_*.72,M_*1.05,np.clip((1.05-p_[2])/.14+.9*(streak(p_,50,18)-.5)+.3,0,1)[:,None]),mix(D_*.70,D_*1.45,np.clip(sm(1.96,2.05,p_[1])+.8*(streak(p_,50,18)-.5),0,1)[:,None]),sm(1.93,1.95,p_[1])[:,None]),(-.225,1.640,.800),(.225,2.090,1.090),760,.0094,z))
    # кисть на уздечке
    def ta(p_): q=X_(p_);k_=egg(q,(.112,1.806,1.030),(.016,.016,.016));a_=np.arctan2(q[2]-1.030,q[0]-.116);r_=np.hypot(q[0]-F(.116),q[2]-F(1.030));sk_=np.maximum(r_-np.interp(q[1],[1.700,1.795],[.026,.011])-.0020*np.sin(a_*9),np.maximum(q[1]-1.796,1.700-q[1]));return [(sk_,'ta'),(k_,'go')]
    solo.append(piece(H,'Head',ta,dict(ta=Mat(lambda p_:mix(rc(0xD8541E),rc(0xF7A640),sm(1.79,1.71,p_[1])[:,None]),shine=.2,edge=.6),go=GOLD),(-.150,1.690,.990),(.150,1.830,1.070),260,.0062,z))
    q=lambda n:V3(*p(n+'.L'))/z;ec=lambda t,s:mix(M_*.95,D_*.8,np.clip(sm(.45,.95,t)+.9*s,0,1)[:,None])
    pair=[('Head',conch(H,(.088,1.935,.965),(.178,2.045,.910),[.030,.044,.034,.006],.50,(ec,inner,L_),z,200,.0080,.034,tuft=[((-.012,.0,.022),(.014,.066,.008),.0125),((.010,-.004,.022),(.034,.066,.004),.0125)],bend=(.004,0,.004),bone='Head'))]
    sk_=lambda p_,t:mix(mix(M_*1.0,D_*1.05,(sm(.16,.02,t)*.8)[:,None]),D_*.85,np.clip(sm(.55,1.,t)*.7+.8*(streak((p_[0],p_[2],p_[1]),50,12)-.5),0,1)[:,None])
    pair+=shanks(H,q,z,(.078,.047,.052),(.112,.084,.060,.046,.050),1.72,sk_,horny,(260,220,280,220),fluff_=None,foot=pad);return finish(H,pair,solo,0)
def puff(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.75,even=0.):
    """облачко руна (версия 354): круглый купол, на макушке ямка с хвостиком, как у завитка. Края одного облачка уходят под соседние"""
    d=unit(d-n*(d@n));x=np.cross(n,d);a0=np.sin(p@np.array([91.,57.,73.]))*3.;R=L*.60;m=9;v=[];N=[];C=[];f=[];lo=1-(1-k[0])*.55
    for r,h,z,s in((1.,-.10,lo,.9),(.95,.13,.5*lo+.5*k[1],.70),(.64,.29,k[1],.40),(.25,.345,k[2],.12)):
        for i in range(m):
            th=a0+i*2*np.pi/m+(r<.7)*np.pi/m;e=d*np.cos(th)+x*np.sin(th);w=1+.07*np.sin(th*3+a0*2);v.append(p+e*R*r*w+n*L*h);N.append(unit(e*s+n*(1.05-.45*s)))
            C.append(hue(c,z*(.90 if r<.7 and i<(3 if r>.3 else 6) else 1.),t))          # дуга потемнее закручивается к макушке
    v.append(p+n*L*.325+(d*np.cos(a0)+x*np.sin(a0))*R*.06);N.append(n);C.append(hue(c,k[1]*.86,t));T=len(v)-1
    for q in range(3):
        for i in range(m): a,b=q*m+i,q*m+(i+1)%m;f+=[[a,b,b+m],[a,b+m,a+m]]
    f+=[[3*m+i,3*m+(i+1)%m,T] for i in range(m)];a=f[0]
    if np.cross(v[a[1]]-v[a[0]],v[a[2]]-v[a[0]])@N[a[0]]<0: f=[h[::-1] for h in f]
    return v,f,[c]*len(f),[[N[h] for h in a] for a in f],[[C[h] for h in a] for a in f]
def fluff(r,ps,R,size,ok,paint,seed=1,cell=.019,tris=12500,rise=.95,gap=1.16,n=16000):
    """руно одной гладкой сеткой (версия 371): поверхность вздувается мягкими барашками, между ними пологие ложбины, а не рёбра, как у отдельных куполов.
    size(кость) — во сколько раз барашек меньше, ok(p,кость,нормаль) — где растёт. Возвращает сетку и середины барашков для рисунка в kit.py"""
    from fur import spots;from beasts import sculpt,M
    from scipy.spatial import cKDTree
    m=sculpt(r,ps,cell,tris,crease=80,jit=0.);nm=r.names;rng=np.random.default_rng(seed)
    def normals(v):
        c=np.cross(v[m.f[:,1]]-v[m.f[:,0]],v[m.f[:,2]]-v[m.f[:,0]]);q=np.zeros_like(v)
        for k in range(3): np.add.at(q,m.f[:,k],c)
        return q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
    S=spots(m,n,lambda p,b,q:R*size(nm[b])*gap,lambda p,b,q:ok(p,nm[b],q),seed);c=np.array([x[0] for x in S]);N=np.array([x[1] for x in S]);z=np.array([R*size(nm[x[4]]) for x in S])*rng.uniform(.86,1.14,len(S))
    V_=normals(m.v);d,i=cKDTree(c).query(m.v,k=7);e=m.v[:,None]-c[i];e=e-N[i]*(e*N[i]).sum(2)[...,None];q=np.linalg.norm(e,axis=2)/(z[i]*1.12);h=z[i]*rise*np.sqrt(np.clip(1-q*q,0,1));k=R*.050;H=np.maximum(k*np.log(np.exp((h-h.max(1,keepdims=True))/k).sum(1))+h.max(1)-k*1.1,0)
    b=m.w.argmax(1);g=np.clip(H/np.maximum(z[i[:,0]]*rise,1e-6),0,1);v=m.v+V_*H[:,None];Q=normals(v);Q=Q*.78+V_*.22;Q/=np.linalg.norm(Q,axis=1,keepdims=True)
    col=np.array([np.asarray(paint(m.v[j],nm[b[j]],V_[j],None),float)*(.62+.42*g[j]) for j in range(len(v))]).clip(0,1);o=rng.normal(size=c.shape);o-=N*(o*N).sum(1)[:,None];o/=np.linalg.norm(o,axis=1,keepdims=True)
    return M(v,m.f,col[m.f].mean(1),m.w,None,80,Q[m.f],col[m.f]),np.c_[c+N*(z*rise*.55)[:,None],N,o,z]
def curl3(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.75,even=0.):
    """завиток овечьей шерсти: мягкий жгут улиткой, середина выше краёв. L — поперечник"""
    d=unit(d-n*(d@n));x=np.cross(n,d);j=np.sin(p@np.array([91.,57.,73.]));x=x*(1 if j>0 else -1);a0=j*3.;R0=L*.5;v=[];N=[];C=[];f=[];m=10;g=lambda z_:hue(c,z_,t)
    for i in range(m):
        u=i/(m-1);th=a0+u*2*np.pi*1.38;e=d*np.cos(th)+x*np.sin(th);r=R0*(.66-.61*u);w=R0*(.47-.10*u)*(.45 if i==0 else .85 if i==1 else 1);q=p+e*r+n*(L*(lift*(.30+1.25*u))-L*sink);zt=k[1]+(k[2]-k[1])*u
        v+=[q+e*w-n*w*.95,q+e*w*.62+n*w*.42,q-e*w*.22+n*w*.66,q-e*w*.80-n*w*.10];N+=[unit(e+n*.30),unit(n*.75+e*.7),unit(n-e*.15),unit(n*.8-e*.65)];C+=[g(k[0]),g((k[0]+zt*2)/3),g(zt),g(k[0]+(zt-k[0])*(.5+.45*u))]
    v.append(p+n*(L*lift*1.62));N.append(n);C.append(g(k[1]));T=len(v)-1
    for i in range(m-1):
        b=4*i
        for h in range(3): f+=[[b+h,b+h+4,b+h+5],[b+h,b+h+5,b+h+1]]
    b=4*(m-1);f+=[[b+h,T,b+h+1] for h in range(3)];a=f[0]
    if np.cross(v[a[1]]-v[a[0]],v[a[2]]-v[a[0]])@N[a[0]]<0: f=[h[::-1] for h in f]
    return v,f,[c]*len(f),[[N[h] for h in a] for a in f],[[C[h] for h in a] for a in f]
# ================================================================ детёныши-питомцы
def mitt(H,bone,e_,col,w=.036,ln=.052,claws=None,z=1.,tris=230,cell=.0050):
    """круглая лапка детёныша: три пальца и мелкие коготки"""
    e_=V3(*e_)
    def f(p_):
        x,y,zz=[p_[i]-F(e_[i]) for i in range(3)];d=blend(egg((x,y,zz),(0,.004,.0),(w*1.05,w*.95,w*1.10)),egg((x,y,zz),(0,-w*.18,ln*.45),(w*1.12,w*.72,w*.95)),.014);cl=[]
        for t in(-.62,0.,.62): d=blend(d,egg((x,y,zz),(t*w,-w*.26,ln*.95-abs(t)*w*.35),(w*.46,w*.58,w*.60)),.006);cl.append(claw((x,y,zz),(t*w*1.08,-w*.34,ln*.95+w*.40-abs(t)*w*.35),(t*.3,-.1,1),w*.42,w*.15))
        return [(np.maximum(d,-(y+w*.80)),'fu')]+([(low(*cl),'cl')] if claws is not None else [])
    m=dict(fu=hairy(col,.4,.0025,70,40))
    if claws is not None: m['cl']=Mat(claws,shine=.6)
    return bone[:-2],piece(H,bone,f,m,e_-[w*1.75,w*.95,w*1.5],e_+[w*1.75,w*1.55,ln+w*1.7],tris,cell,z)
def kid(H,p,S,z=1.):
    """детёныш: большая круглая голова, щёки, короткая мордочка, улыбка, язык, уши, мягкие лапы. S — чертёж: skull, cheek, muz, bridge, puff, eye, nose, lip, jaw, tongue, ear, цвета"""
    M_,D_,L_=rc(S['main']),rc(S['dark']),rc(S['light']);g=np.random.default_rng(S.get('seed',3));my,mz_,ms=S['mouth'];y0=lambda q:my-ms*(q-mz_);EC,ER=S['eye'];NC,NR=S['nose'];face=S['face']
    import fur;fur.FACE.clear();fur.FACE.update(nose=(NC,NR),eye=(EC,ER),lip=S['lip'],size=S.get('hair',.055)) if S.get('hair') else None          # пушистая морда: см. fur.faced
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,*S['skull']);d=blend(d,egg(q,*S['cheek']),.045);a,b,ra,rb=S['muz'];d=blend(d,rod(q,a,b,ra,rb),.040);a,b,ra,rb=S['bridge'];d=blend(d,rod(q,a,b,ra,rb),.026);d=blend(d,egg(q,*S['puff']),.012)
        for c,r in S.get('extra',()): d=blend(d,egg(q,c,r),.025)
        d=np.maximum(d,np.where(zz>mz_+.012,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,EC,ER));no=blend(egg(q,NC,NR),rod(q,NC,(0,y0(NC[2])+.010,NC[2]+NR[2]*.55),NR[0]*.20,NR[0]*.14),.006);no=np.maximum(no,-egg(q,(NR[0]*.52,NC[1]-NR[1]*.25,NC[2]+NR[2]*.95),(NR[0]*.26,NR[1]*.24,NR[2]*.4)))
        lp=horn(q,S['lip'],[S.get('lipr',1.)*x for x in(.0042,.0050,.0052,.0050,.0044,.0015)],12);r=[(d,'sk'),(no,'no'),(lp,'lp')]
        if S.get('fang'): fx,fz,fl=S['fang'];r.append((horn(q,[(fx,y0(fz)+.008,fz),(fx+.001,y0(fz)-fl*.5,fz+.002),(fx-.001,y0(fz)-fl,fz)],[.0068,.0055,.001],6),'te'))
        return r
    def skc(p_):
        q=X_(p_);s=(streak(p_,60,20)-.5)*(.25 if S.get('hair') else .7);c=face(q,s,M_,D_,L_);e=ball(q,EC,0);return mix(c,D_*S.get('kohl',.55),(sm(ER[0]*S.get('rim',1.22),ER[0]*min(1.02,S.get('rim',1.22)-.04),e))[:,None])
    if fur.FACE: fur.FACE['paint']=skc
    m=dict(sk=hairy(skc,.35,.0028,60,20),no=Mat(lambda p_:mix(rc(S.get('nosec',0x241C22)),rc(0x6E6474),sm(NC[1]+NR[1]*.35,NC[1]+NR[1]*.95,p_[1])[:,None]),shine=.8),lp=Mat(S.get('lipc',0x4A2A2A),shine=.4),te=Mat(0xFFF4DE,shine=.6))
    lo,hi=S['box'];solo=[piece(H,'Head',f,m,lo,hi,S.get('tris',1200),S.get('cell',.0062),z)]
    def j(p_):
        q=X_(p_);x,y,zz=q;a,b,ra,rb=S['jaw'];d=rod((x,a[1]+(y-a[1])/.72,zz),a,(b[0],a[1]+(b[1]-a[1])/.72,b[2]),ra,rb)*.72;d=np.maximum(d,y-y0(zz)-.0015);r=[(d,'jw')]
        if S.get('tongue'): r.append((horn(q,*S['tongue'],9)+.0018*g_(x,.0035),'to'))
        return r
    lo,hi=S['jbox'];solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:L_*(.90+.2*(streak(p_,60,20)-.5))[:,None],.3,.002,60,20),lp=m['lp'],to=Mat(0xF08A98,shine=.6)),lo,hi,330,.0050,z))
    if S.get('crown'): solo.append(tufts(H,'Head',S['crown'],lambda p_:S['tuft'](X_(p_),streak(p_,62,20)-.5,M_,D_,L_),*S['cbox'],S.get('ctris',300),.0058,z,.004,hard=True))
    if S.get('bare'): return S,solo,[(S.get('earbone','Ear1'),S['cast'](H) if S.get('cast') else conch(H,*S['ear'],**S['earkw']))]          # щёки и чуб приклеит fur.fuzz
    A=fan(g,*S['fan'][:5],np.linspace(-2.75,-.60,S['fan'][5]),.92,back=.74,drop=.40);lo,hi=S['fbox'];solo.append(tufts(H,'Head',A,lambda p_:S['tuft'](X_(p_),streak(p_,62,20)-.5,M_,D_,L_),lo,hi,S.get('ftris',620),.0062,z,.004,top=S.get('locks',[])))
    pair=[(S.get('earbone','Ear1'),conch(H,*S['ear'],**S['earkw']))] if S.get('ear') else []
    return S,solo,pair
