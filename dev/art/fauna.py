"""Звери вблизи: головы, уши, ноги и лапы описаны формулами и отлиты (colossi.shoot и pour), туловище остаётся гибким, шерсть ложится прядями shag.
Чертёж каждого зверя в метрах при росте z=1, крупнее он становится сдвигом place; внутри формы считаются вдвое крупнее (K), чтобы тени и потёртость были того же порядка, что у боссов."""
from colossi import *
from colossi import _one
import colossi
from tyrants import mirror,g_
from ursine import ramp,V3,BONE_
from fur import hue,unit
K=2.2
X_=lambda p:(np.abs(p[0]),p[1],p[2])
def rc(h): return rgb(h) if isinstance(h,int) else np.asarray(h,F)
def zoom(m):
    """материал, нарисованный в метрах, на увеличенном чертеже"""
    n=Mat(m.color,m.shine,m.metal,m.rise,m.deep,m.glow,m.ice,m.edge,m.rough,m.spark,m.haze);n.__dict__.update({k:v for k,v in m.__dict__.items() if k not in('color','rise','glow')});d=lambda p:tuple(q/K for q in p)
    if callable(m.color): n.color=lambda p,f=m.color:f(d(p))
    if m.rise is not None: n.rise=lambda p,f=m.rise:f(d(p))*K
    if callable(m.glow): n.glow=lambda p,f=m.glow:f(d(p))
    return n
def piece(H,bone,f,m,lo,hi,tris,cell,z=1.,colour=.05,**k):
    """кусок зверя в очередь: f и m в метрах при z=1"""
    A=np.eye(3)*z/K;g=lambda p:[(d*K,n) for d,n in f(tuple(q/K for q in p))]
    colossi.JOBS.append(((H,bone,g,{n:zoom(v) for n,v in m.items()},(A,np.zeros(3)),np.array(lo,float)*K,np.array(hi,float)*K,tris,cell*K,colour),dict(dict(bury=.03,even=.88,tone=.22,ao=.9),**k)));return len(colossi.JOBS)-1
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
    """у части клоков lock3 тлеют концы: середина пряди краснеет, кончик рыжий. ok(корни) — где"""
    n=len(f.v)//24;g=np.random.default_rng(seed);on=(g.random(n)<share)&ok(f.v.reshape(n,24,3)[:,0]);T=np.zeros(24);T[[9,16,23]]=1.;T[6:9]=.62;T[[13,14,15,20,21,22]]=.45;t=T[f.f%24]*on[f.f//24];a,b=rgb(cols[0]),rgb(cols[1]);h=(a+(b-a)*t[...,None]);f.cc=f.cc*(1-np.minimum(t*1.3,1)[...,None])+h*np.minimum(t*1.3,1)[...,None];return f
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
def canine(H,p,z,main,light,dark,muzzle=None,tip=None,nose=0x17141A,claws=0x2A2428,inner=0x8C6A66,mask=.75,seed=5,tris=1.,hot=None):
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
        x,y,zz=X_(p_);s=streak(p_,64,18)-.5;c=mix(D_,M_,np.clip(.55+1.1*s+.3*sm(1.02,.94,y),0,1)[:,None])
        w=sm(.945,.915,y+.030*s+.020*sm(1.0,1.12,zz))*sm(.90,.99,zz+.2*x)+sm(.070,.100,x)*sm(.965,.925,y);c=mix(c,W_*(.94+.16*s)[:,None],np.clip(w,0,1)[:,None])
        c=mix(c,D_*.80,(mask*np.clip(1-ball((x,y,zz),(.082,.963,.985),0)/.056,0,1)**.55)[:,None]);c=mix(c,D_*.9,(.6*g_(x,.017)*sm(.99,1.06,zz)*sm(.925,.945,y))[:,None])
        dots=sm(.35,.75,np.sin(zz*330)*np.sin(y*330+1.))*g_(zz-1.140,.026)*g_(y-.893,.010)*sm(.02,.034,x);return c*(1-.55*dots)[:,None]
    def brc(p_): s=streak(p_,70,26);x,y,zz=X_(p_);return mix(mix(D_,M_,np.clip(s*1.3,0,1)[:,None]),W_,(.72*sm(.055,.030,x)*sm(.4,.6,s+.1))[:,None])
    m=dict(sk=hairy(skc,.35,.0030,60,18),no=Mat(lambda p_:mix(rc(nose),rc(0x5C5662),sm(.930,.948,p_[1])[:,None]),shine=.8),lp=Mat(0x1E1518,shine=.5),gu=fiery(0x8E3A44,hot,.6),bo=BONE_,br=hairy(brc,.5,.0045,70,26))
    o.append(piece(H,'Head',f,m,(-.150,.80,.76),(.150,1.075,1.24),int(1800*tris),.0058,z,only=('sk','no','lp','br')));o.append(piece(H,'Head',f,m,(-.07,.81,.98),(.07,.90,1.22),int(260*tris),.0046,z,only=('gu','bo')))
    # баки
    A=[]
    for row,(R0,z0,l,w) in enumerate(((.092,.945,.098,.0185),(.108,.890,.128,.0215))):
        for i,a in enumerate(np.linspace(-2.55,.75,(8,8)[row])+.2*(row%2)):
            sx,cy=np.sin(-a) if a<0 else -np.sin(a),np.cos(a);sx=abs(sx);b=V3(sx*R0,.945+cy*R0*.88,z0);u=V3(sx,cy,0);k=g.uniform(.86,1.16)*(1.20 if -2.0<a<-.8 else .82 if a>.2 or a>-.4 else 1.);w_=g.uniform(-.2,.2);dr=N_(u*.62+V3(-u[1],u[0],0)*w_+V3(0,-.34,-.62))
            if b[0]<.012: continue
            A.append(([tuple(b-u*.02+V3(0,0,.010)),tuple(b+u*.012+dr*l*k*.25),tuple(b+u*.016+dr*l*k*.64),tuple(b+u*.004+dr*l*k*1.04+V3(0,-.012,.004))],[w*.72,w,w*.72,.0014]))
    f2=lambda p_:[(low(*[horn(X_(p_),P,R_,6) for P,R_ in A]),'fu')]
    def fuc(p_): x,y,zz=X_(p_);r=np.hypot(x,(y-.945)/.9);t=np.clip((r-.085)/.11+(.93-zz)*.9,0,1);s=streak(p_,66,22)-.5;c=mix(D_*.85,M_*1.05,np.clip(t+.7*s,0,1)[:,None]);b=sm(.985,.915,y+.04*s);return mix(c,mix(L_*.62,T_,np.clip(t*1.15+.5*s,0,1)[:,None]),b[:,None])
    o.append(piece(H,'Head',f2,dict(fu=hairy(fuc,.75,.0050,66,22)),(-.24,.74,.70),(.24,1.10,.99),int(1200*tris),.0068,z,relief=('fu',),colour=.06))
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
        d=np.maximum(d,-h);ins=np.maximum(horn((q[0],q[1],q[2]-.010),P,[.040,.043,.024,.002],10)*.6,np.maximum(-(p_[1]-.99),p_[1]-1.165));tf=low(*[horn(p_,[tuple(B+[a,-.012,.022]),tuple(B+[a+.006,.040,.034]),tuple(B+[a+.012,.085+l,.026])],[.010,.0105,.0012],6) for a,l in((-.026,-.010),(-.004,.026),(.018,.004))]);return [(d,'fu'),(ins,'in'),(tf,'tu')]
    ec=lambda p_:mix(M_*.8,D_*.72,np.clip(sm(1.05,1.19,p_[1])+.9*(streak(p_,60,60)-.5),0,1)[:,None])
    o_=[('Ear1',piece(H,'Ear1.L',e,{'fu':hairy(ec,.55,.003,60,60),'in':Mat(lambda p_:mix(rc(inner),rc(inner)*.45,sm(1.10,1.02,p_[1])[:,None]),shine=.1),'tu':hairy(lambda p_:W_*(.85+.3*(streak(p_,60,20)-.5))[:,None],.6,.003)},(-.005,.965,.79),(.185,1.235,.925),260,.0056,z))]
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
    n=len(o_);R=pour([i for _,i in o_]+o);return R+[mirror(H,m_,b+'.R') for (b,_),m_ in zip(o_,R[:n])],R[n]
# ---------------------------------------------------------------- общее для остальных
def tufts(H,bone,A,col,lo,hi,tris,cell,z,up=.005):
    """отлитые клочья по обе стороны: A = [(точки, толщины)]"""
    return piece(H,bone,lambda p_:[(low(*[horn(X_(p_),P,R_,6) for P,R_ in A]),'fu')],dict(fu=hairy(col,.75,up,66,22)),lo,hi,tris,cell,z,relief=('fu',),colour=.06)
def fan(g,C,R0,z0,l,w,angs,squash=.9,back=.62,drop=.34,out=.62,size=lambda a:1.):
    """баки веером: C — середина (y), корни на круге R0, ложатся назад и вниз"""
    A=[]
    for a in angs:
        sx,cy=abs(np.sin(a)),np.cos(a);b=V3(sx*R0,C+cy*R0*squash,z0)
        if b[0]<w*.6: continue
        u=V3(sx,cy,0);k=g.uniform(.86,1.16)*size(a);w_=g.uniform(-.2,.2);dr=N_(u*out+V3(-u[1],u[0],0)*w_+V3(0,-drop,-back));A.append(([tuple(b-u*w+V3(0,0,w*.5)),tuple(b+u*w*.65+dr*l*k*.25),tuple(b+u*w*.85+dr*l*k*.64),tuple(b+u*w*.2+dr*l*k*1.04+V3(0,-l*.12,.004))],[w*.72,w,w*.72,.0014]))
    return A
def conch(H,B,T,R_,flat,cols,z,tris=260,cell=.006,deep=.040,fringe=(),tuft=(),bend=(.004,0,0),bone='Ear1.L',ax=2,face=1.):
    """ухо раковиной: от B до T, R_ — четыре толщины, flat — во сколько раз тоньше по оси ax; cols — снаружи, внутри, пучки"""
    B,T=V3(*B),V3(*T);d=T-B;L=np.linalg.norm(d);n=V3(0,0,0);n[ax]=face;bend=V3(*bend);P=[B,B+d*.33+bend,B+d*.68+bend,T]
    def e(p_):
        s=np.clip(sum((p_[i]-F(B[i]))*F(d[i]) for i in range(3))/F(L*L),0,1);q=list(p_);c=F(B[ax])+F(d[ax])*s;q[ax]=c+(p_[ax]-c)/flat;q=tuple(q);o=horn(q,[tuple(a) for a in P],R_,10)*max(flat,.6);sh=lambda k:tuple(q[i]-F(n[i]*k) for i in range(3));lim=.90
        h=horn(sh(deep),[tuple(B+d*.02),tuple(B+d*.34+bend),tuple(B+d*.66+bend),tuple(B+d*.95)],[r*.74 for r in R_[:3]]+[.003],10)*max(flat,.6);o=np.maximum(o,-h);ins=np.maximum(horn(sh(deep*.25),[tuple(a) for a in P],[r*.80 for r in R_[:3]]+[.002],10)*max(flat,.6),(s-lim)*L);r=[(o,'fu'),(ins,'in')]
        if len(tuft): r.append((low(*[horn(p_,[tuple(B+V3(*a)),tuple(B+V3(*a)+V3(*b)*.5+n*.012),tuple(B+V3(*a)+V3(*b))],[w,w*1.05,.0012],6) for a,b,w in tuft]),'tu'))
        return r
    c0,c1,c2=cols;hi=np.maximum(B,T)+max(R_)*1.25;lo=np.minimum(B,T)-max(R_)*1.25;hi[ax]=max(B[ax],T[ax])+max(R_)*flat+.03;lo[ax]=min(B[ax],T[ax])-max(R_)*flat-.03;t_=lambda p_:np.clip(sum((p_[i]-F(B[i]))*F(d[i]) for i in range(3))/F(L*L),0,1)
    return piece(H,bone,e,{'fu':hairy(lambda p_:c0(t_(p_),streak(p_,60,60)-.5),.55,.003,60,60),'in':Mat(lambda p_:mix(rc(c1)*.42,rc(c1),sm(.05,.45,t_(p_))[:,None]),shine=.1),'tu':hairy(lambda p_:rc(c2)*(.85+.3*(streak(p_,60,20)-.5))[:,None],.6,.003)},lo,hi,tris,cell,z)
def hoof(q,k,w=1.,cl=.5,h=1.):
    """раздвоенное копыто под бабкой: q от сустава, два пальца, мякиши и поноготки сзади"""
    x,y,zz=[a/k for a in q];X=np.abs(x);t=np.clip((.004-y)/.046,0,1);c=(.0155+.004*t)*w;d=np.sqrt(((X-c)/((.0150+.0050*t)*w))**2+((zz-.006-.012*t)/(.024+.012*t))**2);d=(d-1)*.016;d=np.maximum(d,np.maximum(-(y+.046),y-.010+.35*(zz+.01)));dew=low(egg((X,y,zz),(.016*w,.016,-.032),(.0085,.0125,.0085)));return low(d,dew)*k
def shanks(H,q,z,front,back,hk,sock,horny,t=(300,200,240,300),fluff_=None,flat=.86,bf=.0,wid=1.):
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
            u=tuple(p_[i]-F(e[i]) for i in range(3));y_=u[1]+F(e[1])*0;o_=[(hoof((u[0],u[1]+.046*(k-1)*.0,u[2]),k,wid),'ho')]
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
        x,y,zz=X_(p_);s=streak(p_,58,16)-.5;t=np.clip(.62+1.7*s-.45*sm(.76,.86,y)+.35*sm(.70,.62,y),0,1);c=mix(D_,M_*1.12,t[:,None]);c=mix(c,L_*.92,(.60*sm(.62,.54,y+.05*s)*sm(.86,.98,zz))[:,None]);c=mix(c,rc(disc)*.80,(.75*sm(1.13,1.18,zz))[:,None]);sc=(zz-1.0)*.86-(y-.70)*.5
        c=c*(1-.35*sm(.1,-.9,np.sin(sc*86))*g_(sc-.155,.060)*sm(.60,.63,y))[:,None];return mix(c,D_*.55,(.80*np.clip(1-ball((x,y,zz),(.128,.806,.965),0)/.062,0,1)**.6)[:,None])
    def dic(p_): X,Y,Z_=fr(p_);n=fbm(p_[0]*30,p_[1]*30,p_[2]*30,2);c=mix(rc(disc)*.82,rc(disc)*1.10,n[:,None]);return mix(c,rc(0x3A1A1C),np.clip(1-egg((np.abs(X),Y,Z_),(.036,.006,.022),(.0105,.0165,.030))/.004,0,1)[:,None])
    IV=lambda y1,y2:Mat(lambda p_:mix(rc(0x9A7440),rc(tusk),sm(y1,y2,p_[1]+.02*noise(p_[0]*60,p_[1]*60,p_[2]*60))[:,None]),shine=.65)
    m=dict(sk=hairy(skc,.35,.0040,52,16),di=Mat(dic,shine=.55),lp=Mat(0x2C1A1C,shine=.5),br=hairy(lambda p_:mix(D_*.7,M_,np.clip(streak(p_,60,20)*1.2,0,1)[:,None]),.6,.007,60,22),wt=hairy(lambda p_:D_*1.1+0*p_[0][:,None],.4,.002),bo=IV(.45,.53),fu=None)
    solo=[piece(H,'Head',f,{k:v for k,v in m.items() if v is not None},(-.215,.44,.68),(.215,.94,1.26),1900,.0074,z)]
    up_=[([(.060,.520,1.110),(.098,.512,1.128),(.126,.545,1.140),(.128,.590,1.138)],[.016,.0165,.012,.0015])]
    solo.append(piece(H,'Head',lambda p_:[(low(*[horn(X_(p_),P,R_,8) for P,R_ in up_]),'bo')],dict(bo=IV(.50,.545)),(-.16,.48,1.08),(.16,.61,1.17),130,.0056,z))
    # баки светлее шкуры, челка между ушами
    A=fan(g,.742,.165,.905,.130,.0270,np.linspace(-2.5,-.75,6),.95)+fan(g,.742,.185,.830,.175,.0320,np.linspace(-2.6,-.55,6)+.1,.95)
    for x_,l in((.0,.115),(.045,.130),(.090,.110)): b=V3(x_,.905-.12*x_,.900-.2*x_);A.append(([tuple(b),tuple(b+[x_*.2,.040,.010]),tuple(b+[x_*.4,.062,-.050]),tuple(b+[x_*.5,.052,-l])],[.020,.027,.022,.0015]))
    def fuc(p_): x,y,zz=X_(p_);t=np.clip((np.hypot(x,y-.742)-.15)/.15+(.90-zz)*.6,0,1);s=streak(p_,60,20)-.5;c=mix(D_,M_*.95,np.clip(t+.8*s,0,1)[:,None]);return mix(c,mix(M_*.8,L_*1.12,np.clip(t*1.25+.5*s,0,1)[:,None]),sm(.76,.66,y+.05*s)[:,None])
    solo.append(tufts(H,'Head',A,fuc,(-.36,.42,.62),(.36,1.00,1.00),1000,.0088,z))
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
        x,y,zz=X_(p_);s=streak(p_,64,18)-.5;c=mix(M_*.80,M_*1.10,np.clip(.55+1.2*s,0,1)[:,None]);h=y-(1.728-.72*(zz-.82));c=mix(c,D_,(soot*1.3*sm(.050,.024,x+.02*s)*sm(.86,.93,zz)*sm(-.06,-.02,h)).clip(0,1)[:,None]);c=mix(c,D_*.9,(.65*sm(1.78,1.82,y+.03*s)*sm(.80,.72,zz))[:,None])
        w=sm(.955,.985,zz+.018*s-.25*(y-1.55))*sm(1.030,1.010,zz-.4*(y-1.55)*0);c=mix(c,L_*(.95+.15*s)[:,None],np.clip(w,0,1)[:,None]);c=mix(c,L_*.95,(.85*sm(1.600,1.560,y+.03*s+.2*(zz-.9))*sm(.80,.86,zz))[:,None])
        e=ball((x,y,zz),(.116,1.704,.820),0);c=mix(c,L_*.92,(.75*sm(.066,.050,e+.010*s))[:,None]);c=mix(c,D_*.45,sm(.046,.036,e)[:,None]);t=np.hypot(y-1.655+.55*(zz-.885),0*x);return mix(c,D_*.5,(.7*g_(t,.008)*sm(.935,.90,zz)*sm(.850,.870,zz)*sm(.06,.08,x))[:,None])
    m=dict(sk=hairy(skc,.35,.0030,60,18),no=Mat(lambda p_:mix(rc(nose),rc(nose)*2.3+.05,sm(1.580,1.600,p_[1])[:,None]),shine=.8),lp=Mat(0x2A1A1A,shine=.5),br=hairy(lambda p_:mix(M_*.7,D_*.8,np.clip(streak(p_,66,22)*1.3,0,1)[:,None]),.5,.004,66,22))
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
def fleck(f,at,places,col,size=.13):
    """пятна в шерсти: клок lock3, ближайший к месту (s, a, сторона[, размер]), светлеет целиком"""
    n=len(f.v)//24;q=f.v.reshape(n,24,3)[:,1];s,a=at(q);x=q[:,0];c=rgb(col);on=np.zeros(n,bool)
    for S,A,sd,*_ in places: d=(s-S)**2*1.4+(a-A)**2*2.+(x*sd<0)*9;on[d.argmin()]=True
    i=on[f.f//24].all(1);k=f.cc[i];l=k.max(2,keepdims=True);f.cc[i]=c*np.clip(l/np.maximum(l.max(),.01)*1.05,.55,1.05);f.fc[i]=c;return f
# ================================================================ заяц
def leporid(H,p,z=.5,main=0xB98A60,dark=0x5A3A28,light=0xF3E4CC,inner=0xE2A08E,nose=0xD07A74,seed=8):
    """кролик, начерчен вдвое крупнее (z=.5): круглая голова, щёки-подушечки, резцы, уши лодочкой с тёмными концами, пушистые лапы"""
    M_,D_,L_=rc(main),rc(dark),rc(light);g=np.random.default_rng(seed);y0=lambda z_:.978-.03*(z_-.69)
    def f(p_):
        q=X_(p_);x,y,zz=q;d=egg(q,(0,1.095,.555),(.165,.160,.200));d=blend(d,egg(q,(.092,1.045,.655),(.088,.092,.110)),.05);d=blend(d,egg(q,(0,1.050,.760),(.085,.082,.092)),.06);d=blend(d,egg(q,(.036,1.008,.815),(.050,.046,.052)),.018)
        d=np.maximum(d,np.where(zz>.70,y0(zz)-y,-1.));d=np.maximum(d,-egg(q,(.150,1.118,.655),(.045,.052,.062)));no=blend(egg(q,(0,1.058,.846),(.026,.018,.018)),rod(q,(0,1.052,.856),(0,1.012,.858),.0075,.005),.012);no=np.maximum(no,-egg(q,(.020,1.050,.862),(.009,.006,.012)))
        lp=horn(q,[(0,.985,.862),(.034,.977,.852),(.060,.975,.815),(.080,.982,.755),(.094,.996,.710)],[.0065,.0075,.0078,.0076,.002],9);te=low(*[box((np.abs(p_[0]),y,zz),(.0125,.962,.842),(.0105,.024,.007),.004)]);br=horn(q,[(.090,1.185,.700),(.135,1.196,.665),(.168,1.178,.610)],[.005,.013,.002],7)
        return [(d,'sk'),(no,'no'),(lp,'lp'),(te,'te'),(br,'br')]
    def skc(p_):
        x,y,zz=X_(p_);s=streak(p_,40,12)-.5;c=mix(M_*.80,M_*1.14,np.clip(.55+1.2*s,0,1)[:,None]);c=mix(c,D_*1.25,(.55*sm(1.17,1.25,y+.04*s)*sm(.70,.58,zz))[:,None]);w=sm(1.050,1.010,y-.22*(zz-.76)+.04*s)*sm(.56,.66,zz);w=np.maximum(w,sm(.795,.825,zz+.03*s)*sm(1.075,1.045,y));c=mix(c,L_*(.95+.18*s)[:,None],np.clip(w,0,1)[:,None])
        e=ball((x,y,zz),(.150,1.118,.655),0);c=mix(c,L_*.95,(.85*sm(.100,.078,e+.018*s))[:,None]);c=mix(c,D_*.45,sm(.070,.056,e)[:,None]);dots=sm(.35,.75,np.sin(zz*150)*np.sin(y*150+1.))*g_(zz-.815,.035)*g_(y-1.010,.024)*sm(.03,.05,x);return c*(1-.4*dots)[:,None]
    m=dict(sk=hairy(skc,.35,.0060,40,12),no=Mat(nose,shine=.6),lp=Mat(0x5A3028,shine=.4),te=Mat(0xFFF6E0,shine=.6),br=hairy(lambda p_:mix(M_*.7,L_,np.clip(streak(p_,40,16)*1.2,0,1)[:,None]),.5,.006,40,16));solo=[piece(H,'Head',f,m,(-.225,.93,.33),(.225,1.275,.90),1250,.0115,z)]
    def j(p_): q=X_(p_);x,y,zz=q;d=blend(egg(q,(0,.968,.745),(.062,.034,.085)),egg(q,(0,.962,.800),(.044,.028,.036)),.02);d=np.maximum(d,y-y0(zz)+.010);lp=horn(q,[(0,.966,.836),(.026,.964,.826),(.046,.966,.790),(.064,.974,.730)],[.0058,.0066,.0068,.002],7);return [(d,'jw'),(lp,'lp')]
    solo.append(piece(H,'Maw',j,dict(jw=hairy(lambda p_:L_*(.90+.2*(streak(p_,40,12)-.5))[:,None],.3,.005,40,12),lp=m['lp']),(-.10,.91,.63),(.10,.995,.87),190,.0100,z))
    A=fan(g,1.085,.150,.620,.130,.0330,np.linspace(-2.7,-1.42,6),1.0,back=.80,drop=.40)+[([(x_,1.215,.590),(x_*1.2+.004,1.252,.620),(x_*1.5+.006,1.252,.685),(x_*1.6+.008,1.220,.735)],[.024,.029,.021,.0015]) for x_ in(.0,.040)]
    def fuc(p_): x,y,zz=X_(p_);s=streak(p_,38,14)-.5;t=np.clip((.64-zz)/.12+.8*s+.3,0,1);c=mix(M_*.66,M_*1.14,t[:,None]);c=mix(c,L_*(.76+.32*t)[:,None],sm(1.065,1.02,y+.05*s)[:,None]);return mix(c,mix(D_,M_,.45),(.7*sm(1.22,1.25,y))[:,None])
    solo.append(tufts(H,'Head',A,fuc,(-.32,.80,.36),(.32,1.33,.80),620,.0125,z,.009))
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
