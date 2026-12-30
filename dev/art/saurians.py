"""Варан и саламандра, отлитые целиком по формулам (skink.py зовёт их отсюда): чешуя рядами вокруг тела, лап и хвоста настоящим рельефом,
гребень и воротник перепонкой на шипах, морда с губами, зубами и языком. Тело одно на много костей: вес вершин берётся от тех же фигур, что и форма (skinned)."""
from critters import *
from critters import X_,big
from sculpt import ell,cone,evalp
from sculpt import blend as mingle
from carapace import plated,hide
from scipy.spatial import cKDTree
from maw import gaze
import quads
def limbs_(r,f,b,k=.05):
    """ноги без стоп: из них же берутся веса"""
    o=[];p=lambda n:np.array(r.pos[r.i(n)],float)
    for sd in('.L','.R'):
        a,m,e=p('FrontUpperLeg'+sd),p('FrontLowerLeg'+sd),p('FF'+sd);o+=[cone(a+[0,.04,0],m,f[0],f[1],0,'FrontUpperLeg'+sd,k=k),cone(m,e,f[1],f[2],0,'FrontLowerLeg'+sd,k=k*.6)]
        a,u,m,e=p('BackLeg'+sd),p('BackUpperLeg'+sd),p('BackLowerLeg'+sd),p('FFB'+sd);o+=[cone(a,u,b[0],b[1],0,'BackLeg'+sd,k=k),cone(u,m,b[1]*.9,b[2],0,'BackUpperLeg'+sd,k=k*.7),cone(m,e,b[2],b[3],0,'BackLowerLeg'+sd,k=k*.6)]
    return o
class Trunk:
    """тело из фигур sculpt: расстояние, кости вершин, линия хребта, середина тела"""
    def __init__(s,ps,r,line):
        s.ps=ps;s.r=r;s.line=np.array(line,float)          # line: (z, y середины)
        z=np.linspace(s.line[:,0].min(),s.line[:,0].max(),160);y=[]
        for q in z: Y=np.linspace(s.mid(q),s.mid(q)+.4,120);d=s.at(np.stack([0*Y,Y,0*Y+q],1));i=np.argmax(d>0);y.append(Y[i])
        s.z=z;s.y=np.array(y)
    def mid(s,z): return np.interp(z,s.line[:,0],s.line[:,1])
    def top(s,z): return np.interp(z,s.z,s.y).astype(F)
    def at(s,P): return mingle(evalp(s.ps,P),s.ps)
    def __call__(s,p): return s.at(np.stack(np.broadcast_arrays(*p),-1).reshape(-1,3)).reshape(np.shape(p[0])).astype(F)
    def weights(s,P,tau=.045):
        D=evalp(s.ps,P);W=np.exp(-(D-D.min(0))/tau);w=np.zeros((len(P),len(s.r.names)))
        for i,q in enumerate(s.ps):
            if q.b2 is None: w[:,s.r.i(q.b)]+=W[i]
            else: t=q.t(P);w[:,s.r.i(q.b)]+=W[i]*(1-t);w[:,s.r.i(q.b2)]+=W[i]*t
        return w/w.sum(1,keepdims=True)
    def out(s,C,U,R=.5):
        """от точек C по направлениям U до поверхности"""
        t=np.linspace(0,R,70);P=C[:,None]+U[:,None]*t[None,:,None];d=s.at(P.reshape(-1,3)).reshape(len(C),-1);i=np.argmax(d>0,1);i=np.where((d>0).any(1),i,69);return C+U*t[i][:,None]
class Scales:
    """чешуя: зёрна кольцами вокруг осей, каждая чешуйка приподнята к хвосту и ложится на следующую"""
    def __init__(s,T):
        s.T=T;s.P=[];s.D=[];s.S=[];s.K=[]
    def rings(s,A,B,size,kind,up=(0,1,0),n0=0,skip=lambda P:np.zeros(len(P),bool),belly=2.25,R=.5,grow=1.):
        """кольца от A к B; у низа тела вместо чешуи поперечные щитки"""
        A,B=np.array(A,float),np.array(B,float);d=B-A;L=np.linalg.norm(d);d/=L;u=np.array(up,float);u=u-d*(u@d);u/=np.linalg.norm(u);v=np.cross(d,u);m=max(1,int(round(L/(size*.80))))
        for i in range(m):
            c=A+d*L*(i+.5)/m;q=s.T.out(np.array([c,c]),np.array([v,u]),R);rr=(np.linalg.norm(q[0]-c)+np.linalg.norm(q[1]-c))/2;sz=size*(1+(grow-1)*i/m);n=max(6,2*int(round(rr*2*np.pi/sz/2)));a=(np.arange(n)+.5*((i+n0)%2))*2*np.pi/n;a=(a+np.pi)%(2*np.pi)-np.pi
            be=np.abs(a)>belly;P=s.T.out(np.repeat(c[None],n,0),np.cos(a)[:,None]*u+np.sin(a)[:,None]*v,R);ok=~be&~skip(P);s.P+=list(P[ok]);s.D+=[d]*ok.sum();s.S+=[sz]*ok.sum();s.K+=[kind]*ok.sum()
            if belly<3:
                P=s.T.out(np.repeat(c[None],3,0),np.array([-u,-u*.80+v*.60,-u*.80-v*.60]),R);s.P+=list(P);s.D+=[d]*3;s.S+=[sz*1.35]*3;s.K+=['be']*3
    def done(s):
        s.P,s.D,s.S=np.array(s.P),np.array(s.D),np.array(s.S);s.K=np.array(s.K)
        t=cKDTree(s.P);dead=set()          # на стыке двух рядов лишние зёрна дают осколки: слабое убираем
        for i,j in sorted(t.query_pairs(s.S.max()*.62)):
            if i in dead or j in dead or np.linalg.norm(s.P[i]-s.P[j])>.62*min(s.S[i],s.S[j]) or s.K[i]=='be' and s.K[j]=='be': continue
            dead.add(j)
        g=np.array([i not in dead for i in range(len(s.P))]);s.P,s.D,s.S,s.K=s.P[g],s.D[g],s.S[g],s.K[g];s.a=np.array([dict(be=.45,le=.72).get(k,1.) for k in s.K]);s.t=cKDTree(s.P);s.r=np.random.default_rng(5).random(len(s.P));return s
    def __call__(s,p,near=None):
        X=np.stack(np.broadcast_arrays(*p),-1).reshape(-1,3).astype(float);h=np.zeros(len(X),F);I=np.zeros(len(X),int);w=np.ones(len(X),bool) if near is None else near.reshape(-1);q=X[w]
        if len(q):
            _,j=s.t.query(q,k=6,workers=1);a=s.P[j[:,0]];e=np.full(len(q),9.)
            for k in range(1,6): b=s.P[j[:,k]];g=b-a;l=np.linalg.norm(g,axis=1);e=np.minimum(e,(((a+b)/2-q)*g).sum(1)/np.maximum(l,1e-6))
            z=s.S[j[:,0]];t=((q-a)*s.D[j[:,0]]).sum(1)/z;h[w]=sm(0,.30,(e/z).astype(F))*(.62+.50*np.clip(t+.5,0,1)).astype(F);I[w]=j[:,0]
        return h.reshape(np.shape(p[0])),I.reshape(np.shape(p[0]))
def hump(T,S,k): 
    def f(p): d=T(p);h,_=S(p,np.abs(d)<.05);z=S.S[_]*S.a[_];return d-(k*z*(h-.55)).astype(F)
    return f
def skinned(T,m,over=None):
    """кости куску, который тянется через несколько костей; over(вершины) — точки, у которых спрашивать вес"""
    P=np.asarray(m.v,float);m.w=T.weights(over(P) if over else P);return m
class Sail:
    """гребень: перепонка на шипах. Высота h(z), шаг шипов st, завал назад la"""
    def __init__(s,T,z0,z1,h,st=.12,la=.5,fold=.30): s.T,s.z0,s.z1,s.h,s.st,s.la,s.f=T,z0,z1,h,st,la,fold
    def uv(s,p):
        y0=s.T.top(p[2]);e=p[1]-y0;z=p[2]+s.la*np.maximum(e,0);g=(s.z0-z)/s.st;fr=np.abs(g-np.round(g));H=s.h(np.clip((s.z0-z)/(s.z0-s.z1),0,1));return e,g,fr,H,z
    def __call__(s,p):
        e,g,fr,H,z=s.uv(p);u=np.clip(e/np.maximum(H,.01),0,1);R=H*(1-s.f*np.sin(np.pi*np.minimum(fr,.5))**1.3);sp=np.exp(-(fr*s.st/(.018*(1-.55*u)))**2);th=.0050+.0150*(1-.65*u)*sp+.012*g_(e,.020)+.0055*sm(.44,.36,u+.05*np.cos(g*2*np.pi));d=np.maximum(np.maximum(np.abs(p[0])-th,(e-R)*.8),np.maximum(-.035-e,np.maximum(z-s.z0,s.z1-z)));return d*.75
    def mat(s,cols,lit=0.):
        C=ramp(cols)
        def col(p): e,g,fr,H,z=s.uv(p);u=np.clip(e/np.maximum(H,.02),0,1);lo_=sm(.45,.37,u+.05*np.cos(g*2*np.pi));return C(np.clip(lo_*(.02+.55*u)+(1-lo_)*(.40+.60*u)+.14*np.exp(-(fr*s.st/.020)**2),0,1))
        m=Mat(col,shine=.4,edge=.7)
        if lit: m.glow=lambda p:(lambda q:(sm(.35,1.,np.clip(q[0]/np.maximum(q[3],.02),0,1))*lit)[:,None]*np.array([.60,.24,.04],F))(s.uv(p));m.warm=True
        return m
class Fan:
    """веер из шипов с перепонкой: A — корень, T — концы шипов"""
    def __init__(s,A,T,r=.020,dip=.24): s.A=np.array(A,float);s.T=[np.array(t,float) for t in T];s.r=r;s.dip=dip
    def tri(s,p,i):
        a,b=s.T[i]-s.A,s.T[i+1]-s.A;n=N_(np.cross(a,b));G=np.linalg.inv(np.stack([a,b,n],1));q=[p[k]-F(s.A[k]) for k in range(3)];return [sum(q[k]*F(G[j,k]) for k in range(3)) for j in range(3)]+[F(min(np.linalg.norm(a),np.linalg.norm(b)))]
    def __call__(s,p):
        o=[horn(p,[tuple(s.A),tuple(s.A*.62+t*.38+[0,.008,0]),tuple(s.A*.30+t*.70+[0,.008,0]),tuple(t)],[s.r,s.r*.82,s.r*.52,.0016],8) for t in s.T]
        for i in range(len(s.T)-1): a,b,c,L=s.tri(p,i);w=a+b;q=np.clip(b/np.maximum(np.abs(w),1e-4),0,1);o.append(np.maximum(np.maximum(np.abs(c)-.0055,(w-.90+s.dip*4*q*(1-q))*L),np.maximum(-a,-b)*L)*.75)
        return low(*o)
    def mat(s,cols):
        C=ramp(cols);R=[np.linalg.norm(t-s.A) for t in s.T];rm=sum(R)/len(R)
        def col(p): X=np.stack(p,1)-s.A;d=np.linalg.norm(X,axis=1);e=np.max([X@N_(t-s.A)/np.maximum(d,1e-5) for t in s.T],0);return C(np.clip(d/rm*.86+.16*sm(.990,.999,e)-.05,0,1).astype(F))
        return Mat(col,shine=.4,edge=.7)
def foot(r,n,k,sk,nail,tris=430,toes=(-36,-13,11,35),L=.115):
    """стопа с пальцами и когтями (левая)"""
    e=np.array(r.pos[r.i(n+'.L')],float);e=np.array([e[0],0,e[2]]);A=[]
    for i,a in enumerate(toes): u=np.array([np.sin(np.radians(a)),0,np.cos(np.radians(a))]);l=L*k*(1 if 0<i<3 else .86);b=e+u*.045*k;A.append((b+[0,.040*k,0],b+u*l*.50+[0,.052*k,0],b+u*l+[0,.024*k,0],u))
    def f(p):
        d=blend(egg(p,tuple(e+[0,.045*k,.010]),(.062*k,.046*k,.072*k)),egg(p,tuple(e+[0,.085*k,-.012]),(.052*k,.060*k,.056*k)),.03)
        t=low(*[horn(p,[tuple(a),tuple(b),tuple(c)],[.027*k,.0245*k,.0205*k],7)-.0035*k*np.abs(np.sin(((p[0]-e[0])*u[0]+(p[2]-e[2])*u[2])*110/k)) for a,b,c,u in A]);d=blend(d,t,.018*k)
        return [(np.maximum(d,-p[1]),'sk'),(low(*[horn(p,[tuple(c-u*.004),tuple(c+u*.036*k+[0,.010*k,0]),tuple(c+u*.070*k-[0,.018*k,0])],[.0165*k,.0125*k,.0012],7) for _,_,c,u in A]),'cl')]
    return big(r,n+'.L',f,dict(sk=Mat(sk,shine=.4,edge=.6),cl=Mat(cloudy(nail,nail,20),shine=.6,edge=.7)),e+[-.13*k,-.005,-.10*k],e+[.13*k,.17*k,.24*k],tris,.0085*k)
def scaly(S,cols,dark=.60,rim=.34):
    """цвет чешуи: у каждой чешуйки свой, шов тёмный, край к хвосту светлый; cols(точка, вид, случай) -> цвет"""
    TB=np.array([cols(P,k,q) for P,k,q in zip(S.P,S.K,S.r)],F)
    def c(p): h,i=S(p);return TB[i]*(dark+(1-dark)*sm(.05,.55,h)+rim*sm(.86,1.12,h)-.10*sm(.60,.40,h))[:,None]
    return Mat(c,shine=.4,edge=.6)
# ================================================================ варан
YL=lambda z:.446+.050*np.clip((.93-z)/.13,0,1)**1.5-.012*np.clip((z-.95)/.3,0,1)
def varan(r,pal):
    c,d,l,o_=pal;G,D_,L_,O_=(rgb(x).astype(float) for x in pal);DK=D_*.62
    ps=[ell((0,.40,-.34),(.205,.150,.32),0,'Back',k=.08),ell((0,.42,.02),(.235,.165,.36),0,'Torso',k=.10),ell((0,.42,.34),(.215,.165,.26),0,'Torso2',k=.09),cone((0,.43,.50),(0,.48,.76),.165,.125,0,'Neck2',k=.07),ell((0,.415,.62),(.130,.095,.15),0,'Neck3',k=.05),
        cone((0,.40,-.58),(0,.33,-.96),.155,.105,0,'Tail1',k=.06),cone((0,.33,-.96),(0,.22,-1.34),.105,.060,0,'Tail4',k=.04),cone((0,.22,-1.34),(0,.135,-1.74),.060,.010,0,'Tail6',k=.03)]
    ps+=limbs_(r,(.108,.075,.052),(.130,.092,.062,.050));LN=[(-1.74,.135),(-1.34,.22),(-.96,.33),(-.58,.39),(-.3,.40),(0,.41),(.35,.42),(.55,.44),(.80,.48)];T=Trunk(ps,r,LN);S=Scales(T)
    ax=[(0,y,z) for z,y in LN];zs=[.74,.50,.0,-.52,-.96,-1.34,-1.70];sz=[.052,.066,.074,.066,.054,.042];n0=0
    for a,b,q in zip(zs[:-1],zs[1:],sz): S.rings((0,T.mid(a),a),(0,T.mid(b),b),q,'bo' if b>-.55 else 'ta',n0=n0,belly=2.20 if a>-.9 else 9,R=.36);n0+=int(round((a-b)/(q*.8)))
    ps0=[q for q in ps];p=lambda n:np.array(r.pos[r.i(n)],float)
    for sd in('.L','.R'):       # чешуя вокруг ног: свой Trunk из одной ноги, иначе луч уйдёт в тело
        for J in(('FrontUpperLeg','FrontLowerLeg','FF'),('BackLeg','BackUpperLeg','BackLowerLeg','FFB')):
            q=[x for x in ps if str(x.b).endswith(sd) and str(x.b)[:4]==J[0][:4]];TL=Trunk.__new__(Trunk);TL.ps=q;TL.r=r;U=Scales(TL);Q=[p(n+sd) for n in J];Q[0]=Q[0]+[0,.07,0]
            for a,b in zip(Q[:-1],Q[1:]): U.rings(a,b,.050,'le',up=(0,.2,1),belly=9,R=.22)
            k=T.at(np.array(U.P))>-.040;S.P+=[x for x,y in zip(U.P,k) if y];S.D+=[x for x,y in zip(U.D,k) if y];S.S+=[x for x,y in zip(U.S,k) if y];S.K+=[x for x,y in zip(U.K,k) if y]
        i=np.arange(90);y=1-2*(i+.5)/90;w=np.sqrt(1-y*y);u=np.stack([w*np.cos(i*2.39996),y,w*np.sin(i*2.39996)],1)          # плечо и бедро: зёрна по шару, тут ряды ноги и тела расходятся
        for n,q in(('FrontUpperLeg',.054),('BackLeg',.058)): P_=T.out(np.repeat((p(n+sd)+[0,.02,0])[None],90,0),u,.30);k=np.abs(P_[:,0])>.225;S.P+=list(P_[k]);S.D+=[np.array([0,-.5,-.87])]*k.sum();S.S+=[q]*k.sum();S.K+=['le']*k.sum()
    S.done()
    def cols(P,k,q):
        x,y,z=P;j=.90+.20*q;t=np.clip((y-T.mid(z))/.17,-1,1) if k in('bo','ta') else 0
        if k=='be': return L_*j
        a=G*(1.06-.10*max(-t,0))
        if k=='le': u=np.clip(y/.36,0,1);b=np.sin(y*46+z*4)>.45;return (D_*(.80+.35*u) if b else G*(.62+.45*u))*j
        w=np.sin(z*(17. if k=='bo' else 21.)+abs(x)*(7. if k=='bo' else 0));q_=D_*1.05 if w>.45 else a*1.10 if w<-.45 else a;q_=q_ if t>-.62 else q_*.5+L_*.45
        return q_*j
    hf=hump(T,S,.30);m=dict(sk=scaly(S,cols));L=[]
    sail=Sail(T,.72,-1.16,lambda u:(.040+.175*np.sin(np.pi*np.clip(u*.93+.06,0,1))**.8*(1-.35*u)).astype(F),.118,.55)
    HOTC=(mixh(o_,.34),mixh(o_,.62),o_,mixh(o_,1.18),0xFFE0A0);sm_=sail.mat(HOTC)
    L.append(('=T',big(r,'Torso',lambda q:[(np.maximum(hf(q),q[2]-.80),'sk')],m,(-.48,.03,-1.78),(.48,.68,.86),9000,.0135,bury=.02)))
    L.append(('=S',big(r,'Torso',lambda q:[(sail(q),'sa')],dict(sa=sm_),(-.06,.18,-1.36),(.06,.86,.76),1050,.0115,ao=.3)))
    # морда
    U=[]
    for i in range(46): y=1-1.45*(i+.5)/46;a=i*2.39996;q=np.sqrt(max(0,1-y*y));U.append((abs(q*np.cos(a))*.150,.505+y*.105,.900+q*np.sin(a)*(.30 if np.sin(a)>0 else .20)))
    C=Cells([(s*x,y,z) for x,y,z in U for s in(-1,1)])
    def f(p_):
        q=X_(p_);x,y,z=q;d=blend(egg(q,(0,.505,.830),(.158,.108,.190)),horn(q,[(0,.500,.90),(0,.486,1.03),(0,.474,1.15),(0,.462,1.225)],[.128,.104,.086,.058],12),.05);d=blend(d,egg(q,(.112,.460,.795),(.062,.066,.088)),.03);d=blend(d,egg(q,(.036,.505,1.215),(.034,.028,.036)),.02)
        e,_=C(p_);d=d-.0100*sm(0,.013,e)+.005;d=np.maximum(d,np.where(z>.78,YL(z)-y,-1.));d=np.maximum(d,-egg(q,(.142,.556,.935),(.050,.046,.052)));d=np.maximum(d,-egg(q,(.050,.512,1.236),(.013,.010,.018)))
        br=horn(q,[(.046,.584,1.035),(.092,.612,.985),(.138,.612,.905),(.150,.578,.815)],[.011,.027,.029,.009],12)-.004*np.abs(np.sin(z*70));k=horn(q,[(.090,.590,.80),(.105,.640,.735),(.110,.665,.660)],[.034,.024,.0015],8);k=low(k,horn(q,[(.036,.610,.86),(.042,.655,.795),(.044,.675,.735)],[.026,.018,.0015],7))
        lp=np.stack([z*0+.0,z*0,z*0]);li=horn(q,[(.148,.480,.810),(.140,.462,.880),(.122,.446,.990),(.100,.440,1.100),(.068,.436,1.200),(0,.434,1.268)],[.008,.0165,.0175,.0175,.0170,.0165],18)-.0045*np.abs(np.sin(np.hypot(x-.05,z-.75)*62))
        te=low(*[horn(q,[(a,b,c_),(a+.004,b-h*.5,c_+.004),(a,b-h,c_-.004)],[w,w*.75,.0015],5) for a,b,c_,h,w in((.040,.436,1.236,.030,.0095),(.074,.438,1.180,.040,.0115),(.092,.440,1.115,.026,.0090),(.106,.444,1.050,.034,.0100),(.118,.448,.985,.024,.0085),(.128,.454,.925,.028,.0085))])
        return [(d,'sk'),(low(br,k),'br'),(li,'li'),(te,'te')]
    def hc(p): e,i=C(p);t=sm(0,.015,e);q=np.array([(D_*.95 if (k//2)*7919%5<2 else G)*(.90+.2*((k//2)*31%7)/7) for k in range(len(C.P))],F)[i];q=mix(q,(D_*.9).astype(F),(.75*sm(.03,.0,np.abs(np.hypot(np.abs(p[0])-.142,p[1]-.545)-.075))*sm(.80,.86,p[2])*sm(1.06,1.0,p[2]))[:,None]);return mix(q,rgb(l),(.75*sm(.475,.445,p[1]))[:,None])*(.48+.52*t+.18*sm(.018,.03,e))[:,None]
    HM=dict(sk=Mat(hc,shine=.4,edge=.7),br=Mat(lambda p:mix((D_*.9).astype(F),rgb(o_),sm(.625,.675,p[1])[:,None]),shine=.4,edge=.9),li=Mat(lambda p:mix(rgb(l)*.86,(G*.9).astype(F),(.5+.5*np.sin(np.hypot(np.abs(p[0])-.05,p[2]-.75)*124))[:,None]*.35),shine=.4,edge=.6),te=Mat(0xFFF6DC,shine=.6,edge=.4))
    L.insert(0,('=Head',big(r,'Head',f,HM,(-.23,.38,.62),(.23,.72,1.30),3300,.0082)))
    def f(p_):
        q=X_(p_);x,y,z=q;d=horn((x,y*1.25-.105,z),[(0,.425,.80),(0,.422,.93),(0,.421,1.08),(0,.424,1.205)],[.118,.106,.080,.046],10)*.82;d=np.maximum(d,y-YL(z)+.012);d=np.maximum(d,-egg(q,(0,.452,1.02),(.074,.026,.19)));to=low(horn(q,[(0,.424,.94),(0,.437,1.08),(0,.440,1.22),(0,.428,1.315)],[.026,.021,.013,.010],10),horn(q,[(0,.428,1.310),(.016,.418,1.360),(.034,.398,1.395)],[.0095,.0070,.0010],6))
        te=low(*[horn(q,[(a,b,c_),(a+.003,b+h,c_)],[w,.0015],3) for a,b,c_,h,w in((.056,.424,1.205,.030,.0095),(.082,.426,1.110,.024,.0085),(.098,.430,1.010,.024,.0085))]);return [(d,'be'),(to,'to'),(te,'te')]
    L.append(('=',big(r,'Maw',f,dict(be=Mat(lambda p:rgb(l)*(.80+.24*np.abs(np.sin(p[2]*44))**.5)[:,None],shine=.4,edge=.5),to=Mat(0xE24A62,shine=.7,edge=.3),te=HM['te']),(-.15,.30,.72),(.15,.475,1.41),1000,.0085)))
    fan=Fan((.118,.478,.735),[(.225,.690,.655),(.322,.610,.590),(.352,.490,.560),(.300,.365,.590)],.022);FM=dict(fa=fan.mat(HOTC));L.append(('F',big(r,'Neck3',lambda q:[(fan(q),'fa')],FM,(.08,.33,.52),(.38,.72,.78),520,.0088,ao=.3)))
    fk=lambda p:np.broadcast_to((D_*.95).astype(F),(len(p[0]),3))*(.75+.5*sm(.02,.10,p[1]))[:,None];L+=[('FF.',foot(r,'FF',1.,fk,0x33261E)),('FFB.',foot(r,'FFB',1.08,fk,0x33261E))]
    return finish(r,T,L,sail)
def mixh(c,k): q=np.clip(rgb(c)*k,0,1);return int(q[0]*255)<<16|int(q[1]*255)<<8|int(q[2]*255)
def finish(r,T,L,sail=None):
    R_=pour([i for _,i in L]);o=[]
    for (n,_),m in zip(L,R_):
        if n=='=T': skinned(T,m)
        elif n=='=S': skinned(T,m,lambda P:np.stack([0*P[:,0],T.top(P[:,2]+sail.la*np.maximum(P[:,1]-T.top(P[:,2]),0))-.05,P[:,2]+sail.la*np.maximum(P[:,1]-T.top(P[:,2]),0)],1))
        o.append(m)
        if n[0]!='=': o.append(mirror(r,m,('Neck3' if n=='F' else n+'R')))
    return o,R_[0]
# ================================================================ саламандра
YS=lambda z:.668+.055*np.clip((.90-z)/.14,0,1)**1.5-.010*np.clip((z-.95)/.25,0,1)
def lumps(P,R): return lambda p:low(*[egg(p,tuple(q),tuple(a)) for q,a in zip(P,R)])
def salamander(r):
    ps=[ell((0,.45,-.36),(.230,.175,.32),0,'Back',k=.08),ell((0,.48,.0),(.265,.195,.36),0,'Torso',k=.10),ell((0,.50,.34),(.245,.195,.26),0,'Torso2',k=.09),cone((0,.50,.48),(0,.66,.76),.190,.155,0,'Neck2',k=.08),ell((0,.56,.64),(.150,.120,.14),0,'Neck2',k=.05),
        cone((0,.44,-.58),(0,.36,-.98),.175,.120,0,'Tail1',k=.06),cone((0,.36,-.98),(0,.26,-1.36),.120,.072,0,'Tail4',k=.04),cone((0,.26,-1.36),(0,.24,-1.72),.072,.016,0,'Tail6',k=.03)]+limbs_(r,(.120,.082,.060),(.142,.100,.070,.058))
    LN=[(-1.70,.24),(-1.36,.26),(-.98,.36),(-.58,.43),(-.3,.455),(0,.475),(.35,.50),(.55,.56),(.80,.68)];T=Trunk(ps,r,LN);g=np.random.default_rng(8);L=[]
    # пятна: налитые жаром подушки в чёрном ободке; двумя рядами вдоль спины, мельче по бокам и на лапах
    A=[(26,.50,.058),(27,.27,.074),(29,.02,.080),(28,-.24,.076),(30,-.48,.066),(32,-.70,.056),(34,-.90,.046),(36,-1.08,.038),(38,-1.24,.031),(60,.39,.044),(64,.14,.052),(62,-.12,.050),(64,-.36,.046),(66,-.60,.038),(88,.02,.036),(90,-.22,.032),(70,.60,.040)];P=[];R=[]
    for i,(a,z,q) in enumerate(A):
        for s in(-1,1): t=np.radians(s*(a+g.uniform(-3,3)));P.append(T.out(np.array([[0,T.mid(z),z+s*.022]]),np.array([[np.sin(t),np.cos(t),0]]))[0]);R.append(q*g.uniform(.92,1.10))
    pos=lambda n:np.array(r.pos[r.i(n)],float)
    for s,sd in((1,'.L'),(-1,'.R')):
        for a,b,t,q in(('FrontUpperLeg','FrontLowerLeg',.25,.046),('FrontUpperLeg','FrontLowerLeg',.85,.034),('FrontLowerLeg','FF',.45,.026),('BackLeg','BackUpperLeg',.35,.056),('BackUpperLeg','BackLowerLeg',.35,.040),('BackLowerLeg','FFB',.35,.028)): c=pos(a+sd)*(1-t)+pos(b+sd)*t;P.append(T.out(c[None],np.array([[s*.96,.12,.25]]))[0]);R.append(q)
    P,R=np.array(P),np.array(R);PH=g.random(len(P))*6
    def spots(p):
        d=np.full(np.shape(p[0]),9.,F);I=np.zeros(np.shape(p[0]),int)
        for i,(c,q) in enumerate(zip(P,R)):
            x,y,z=(p[k]-F(c[k]) for k in range(3));e=np.sqrt(x*x*1.15+y*y*1.15+z*z*.80);a=np.arctan2(z,np.hypot(x,y)*np.sign(x+y*.6+1e-6));e=e-q*(1+.13*np.sin(a*3+PH[i])+.07*np.sin(a*5+PH[i]*2));w=e<d;d=np.where(w,e,d);I=np.where(w,i,I)
        return d,I
    def f(p):
        x,y,z=p;d=T(p);e,_=spots(p);ym=np.interp(z,T.line[:,0],T.line[:,1]).astype(F);t=(y-ym)/.18
        d=d+.0075*(1-np.abs(np.sin(z*24+.9*t))**.45)*sm(.55,.10,np.abs(t+.05))*sm(-.62,-.40,z)*sm(.50,.36,z)*sm(.10,.17,np.abs(x))         # рёбра на боках
        d=d-.010*np.exp(-((e-.010)/.0085)**2)+.006*np.exp(-(x/.018)**2)*sm(.2,.8,t)          # ободок пятна, ложбинка вдоль спины
        d=d-.0050*np.maximum(np.sin(z*34),0)**2*sm(-.55,-.85,t)            # складки брюха
        return [(np.maximum(d,z-.86),'sk'),(np.maximum(d-.0105*np.sqrt(np.clip(-e/.030,0,1)),e+.0015),'sp')]
    def sk(p):
        x,y,z=p;ym=np.interp(z,T.line[:,0],T.line[:,1]).astype(F);t=np.clip((y-ym)/.18,-1.1,1.1);leg=sm(.24,.34,np.abs(x))*sm(.46,.36,y);e,_=spots(p);n=fbm(x*9,y*9,z*9,3)[:,None]
        c=mix(mix(rgb(0xF08A3C),rgb(0xC23A22),sm(-.95,-.30,t)[:,None]),rgb(0x3A1420),sm(-.15,.75,t+.5*(n[:,0]-.5))[:,None]);c=mix(c,mix(rgb(0x401620),rgb(0xB83822),sm(.10,.36,y)[:,None]),leg[:,None]);c=mix(c,rgb(0x481822),(.8*sm(-1.0,-1.5,z))[:,None]);c=c*(.80+.42*n);return mix(c,rgb(0x1C0A12),(.82*np.exp(-((e-.008)/.011)**2))[:,None])
    def sp(p): e,i=spots(p);t=np.clip(-e/np.maximum(R[i],.01),0,1).astype(F);return mix(mix(rgb(0xE0481A),rgb(0xFF9A28),sm(.0,.30,t)[:,None]),rgb(0xFFE27A),sm(.25,.75,t)[:,None])
    SP=Mat(sp,shine=.5,edge=.2);SP.lit=.55;m=dict(sk=Mat(sk,shine=.6,edge=.6),sp=SP);lo,hi=(-.52,.03,-1.76),(.52,.88,.90)
    L.append(('=T',big(r,'Torso',f,m,lo,hi,5600,.0135,bury=.02,only=('sk',))));L.append(('=T',big(r,'Torso',f,m,lo,hi,1900,.0115,bury=.02,only=('sp',),ao=.2)))
    # морда: широкая, губастая, глаза на буграх, за скулами горящие железы
    HS=[((.052,.838,1.015),.024),((.072,.852,.86),.030),((.030,.862,.93),.020),((.120,.800,1.070),.020),((.030,.812,1.110),.017)]
    def hs(q): return low(*[ball(q,c,k) for c,k in HS])
    def f(p_):
        q=X_(p_);x,y,z=q;d=blend(egg(q,(0,.750,.870),(.205,.112,.190)),egg(q,(0,.722,1.040),(.176,.082,.160)),.06);d=blend(d,egg(q,(.140,.835,.915),(.074,.066,.082)),.030);d=blend(d,egg(q,(.165,.745,.790),(.066,.062,.095)),.030);d=blend(d,egg(q,(.050,.760,1.180),(.036,.026,.034)),.020)
        d=np.maximum(d,np.where(z>.76,YS(z)-y,-1.));d=np.maximum(d,-egg(q,(.186,.850,.950),(.052,.049,.054)));d=np.maximum(d,-egg(q,(.056,.768,1.210),(.013,.010,.018)));d=d-.004*np.sin(z*46+x*12)*sm(.80,.74,y)*sm(1.0,.9,z);e=hs(q);d=d-.006*np.exp(-((e-.008)/.007)**2)
        li=horn(q,[(.190,.725,.785),(.194,.692,.850),(.178,.672,.960),(.148,.664,1.070),(.090,.660,1.165),(0,.658,1.205)],[.007,.0170,.0190,.0190,.0185,.0180],18)-.0030*np.abs(np.sin(np.hypot(x-.02,z-.70)*44));ld=horn(q,[(.110,.880,1.010),(.158,.908,.970),(.206,.902,.915),(.214,.868,.855)],[.010,.022,.022,.008],10)
        gl=low(*[egg(q,c,a) for c,a in(((.196,.785,.735),(.034,.030,.046)),((.150,.835,.735),(.027,.024,.036)),((.206,.735,.790),(.022,.020,.028)))]);te=low(*[horn(q,[(a,b,c_),(a,b-h,c_-.004)],[w,.0015],3) for a,b,c_,h,w in((.050,.662,1.180,.026,.0090),(.094,.664,1.150,.036,.0110),(.128,.668,1.095,.024,.0090),(.152,.672,1.030,.030,.0100),(.170,.678,.960,.022,.0085))])
        return [(d,'sk'),(li,'li'),(ld,'ld'),(np.maximum(d-.008,e),'sp'),(gl,'sp'),(te,'te')]
    def hc(p): x,y,z=p;n=fbm(x*9,y*9,z*9,3)[:,None];q=X_(p);e=hs(q);c=mix(rgb(0xC8402A),rgb(0x3E1622),sm(.725,.835,y+.06*(n[:,0]-.5))[:,None])*(.80+.42*n);return mix(c,rgb(0x1C0A12),(.8*np.exp(-((e-.006)/.009)**2))[:,None])
    def h2(p): q=X_(p);t=sm(.012,-.014,hs(q));u=sm(.0,.022,np.minimum(low(*[-egg(q,c,a) for c,a in(((.196,.785,.735),(.034,.030,.046)),((.150,.835,.735),(.027,.024,.036)))]),.03));return mix(rgb(0xF07A20),rgb(0xFFDC70),np.maximum(t,.75*u)[:,None])
    S2=Mat(h2,shine=.5,edge=.2);S2.lit=.55;HM=dict(sk=Mat(hc,shine=.6,edge=.6),li=Mat(lambda p:mix(rgb(0xF2A04A),rgb(0xC85426),(.5+.5*np.sin(np.hypot(np.abs(p[0])-.02,p[2]-.70)*88))[:,None]*.5),shine=.5,edge=.5),ld=Mat(0x5A1E26,shine=.5,edge=.9),sp=S2,te=Mat(0xFFF2D0,shine=.6,edge=.4))
    L.insert(0,('=Head',big(r,'Head',f,HM,(-.27,.60,.62),(.27,.95,1.25),3600,.0085)))
    def f(p_):
        q=X_(p_);x,y,z=q;d=blend(egg(q,(0,.640,.860),(.176,.062,.170)),egg(q,(0,.638,1.030),(.145,.044,.150)),.05);d=np.maximum(d,y-YS(z)+.013);d=np.maximum(d,-egg(q,(0,.672,1.00),(.125,.026,.165)));d=d-.0045*np.maximum(np.sin(z*40),0)*sm(.63,.60,y);to=egg(q,(0,.652+0*0,1.03),(.085,.020,.130))-.004*g_(x,.02)*-1
        te=low(*[horn(q,[(a,b,c_),(a,b+h,c_)],[w,.0015],3) for a,b,c_,h,w in((.072,.648,1.150,.026,.0090),(.116,.650,1.100,.022,.0085),(.144,.654,1.020,.022,.0085))]);return [(d,'be'),(to,'to'),(te,'te')]
    TO=Mat(lambda p:mix(rgb(0xFF7A1E),rgb(0xFFD860),sm(.92,1.12,p[2])[:,None]),shine=.6,edge=.2);TO.lit=.5
    L.append(('=',big(r,'Maw',f,dict(be=Mat(lambda p:mix(rgb(0xF6B060),rgb(0xD86A30),sm(.60,.655,p[1])[:,None])*(.86+.18*np.sin(p[2]*40))[:,None],shine=.5,edge=.4),to=TO,te=HM['te']),(-.19,.56,.68),(.19,.70,1.20),900,.0088)))
    fk=lambda p:mix(rgb(0x2C0E16),rgb(0x5A1C24),sm(.02,.12,p[1])[:,None]);L+=[('FF.',foot(r,'FF',1.12,fk,0xFFB648)),('FFB.',foot(r,'FFB',1.18,fk,0xFFB648))]
    o,h=finish(r,T,L);return o,h,T
