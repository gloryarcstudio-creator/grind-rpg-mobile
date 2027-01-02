"""Шерсть и чешуя зверей. Готовое тело обрастает прядями: прядь лежит на шкуре по направлению роста,
сидит на той же кости, что и место под ней, у корня темнее, на кончике светлее. Тень между прядями тёплая или холодная по масти."""
from sculpt import *
from scipy.spatial import cKDTree
import os
# Спокойная шерсть: пряди лежат на теле, светятся вместе с ним и мало отличаются от него цветом, поэтому сверху видно зверя, а не ворох щепок. Грива и хвост остаются лохматыми. 0 — как было до версии 159
CALM=float(os.environ.get("CALM","1"));EDGE=float(os.environ.get("EDGE","1"));MANE=float(os.environ.get("MANE",".64"));MARKS=float(os.environ.get("MARKS","1"))
WARM=(.82,1.06,1.22);COOL=(1.22,1.04,.80);EVEN=(1.,1.,1.)
SUN={WARM:(1.,.84,.52),COOL:(.90,.97,1.),EVEN:(1.,.96,.88)}
def hue(c,k,t=WARM):
    """темнее единицы: цвет уходит в глубину, светлее: к свету"""
    c=np.asarray(c,float);d=c*np.power(np.clip(k,.05,1.),t);return np.clip(d if k<=1 else d+(k-1)*(np.array(SUN[t])-c*.35),0,1)
unit=lambda a:a/max(1e-9,np.linalg.norm(a))
def bones(r): return {n:r.pos[i] for i,n in enumerate(r.names)}
def grow(r):
    """куда растёт шерсть в каждой части тела"""
    p=bones(r);neck=unit(p['Neck1']-p['Head']);t=[p[n] for n in('Tail1','Tail4') if n in p];tail=unit(t[-1]-t[0]) if len(t)>1 else V(0,-.7,-.7)
    def f(b,x,n):
        side=np.clip(1-abs(n[1])*1.2,0,1)
        if b.startswith('Neck'): return neck+V(0,-.5*side,-.2)
        if b=='Head': return V(np.sign(x[0])*.25,-.25,-1.)
        if b.startswith('Tail'): return tail
        if 'Leg' in b or b.startswith('FF'): return V(0,-1,-.30)
        if 'Shoulder' in b: return V(0,-.8,-.7)
        return V(0,-.15-.75*side-(.5 if n[1]<-.3 else 0),-1.)
    return f
def spots(m,n,gap,ok,seed=1,near=None,order=None):
    """места прядей: равномерно по шкуре, не ближе gap друг к другу. gap(p,кость) -> расстояние.
    order(p,кость) -> число: места занимаются по порядку, и чешуя ложится рядами, а не вразброс"""
    rng=np.random.default_rng(seed);a=m.v[m.f];c=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);ar=np.linalg.norm(c,axis=1);N=c/np.maximum(ar,1e-12)[:,None]
    vn=np.zeros_like(m.v)
    for k in range(3): np.add.at(vn,m.f[:,k],c)
    vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);i=rng.choice(len(m.f),n,p=ar/ar.sum());u=rng.random((n,2));s=np.sqrt(u[:,0]);B=np.c_[1-s,s*(1-u[:,1]),s*u[:,1]]
    P=(a[i]*B[:,:,None]).sum(1);W=(m.w[m.f[i]]*B[:,:,None]).sum(1);Q=(vn[m.f[i]]*B[:,:,None]).sum(1);Q/=np.maximum(np.linalg.norm(Q,axis=1,keepdims=True),1e-9);b=W.argmax(1)
    g=np.array([gap(P[j],b[j],Q[j]) if ok(P[j],b[j],Q[j]) else 0. for j in range(n)]);T=cKDTree(P);off=g<=0;o=[]
    for j in range(n) if order is None else np.argsort([order(P[j],b[j]) for j in range(n)]):
        if off[j]: continue
        o.append(j);off[T.query_ball_point(P[j],g[j])]=True
    return [(P[j],Q[j],W[j],m.fc[i[j]],b[j]) for j in o]
def lock(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.03,round_=.35,even=0.):
    """прядь: корень утоплен в мех и тёмный, кончик светлый и приподнят; свет ложится как на саму шкуру"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e)+d*.25);A=p-n*L*sink-d*L*.1;m=A+e*L*.42;v=[A,m+x*W,A+e*L,m-x*W];N=[n]+[unit(q*(1-even)+n*even) for q in(unit(u+x*round_),u,unit(u-x*round_))]
    C=[hue(c,k[0],t),hue(c,k[1],t),hue(c,k[2],t),hue(c,k[1]*.94,t)];f=[[0,1,2],[0,2,3]]
    if np.cross(v[1]-v[0],v[2]-v[0])@n<0: f=[q[::-1] for q in f]
    return v,f,[c,c],[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
def wisp(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.55,even=0.):
    """клок: широкий корень утоплен в мех, по спинке ребро, конец острый и загнут к шкуре. Три грани вместо плоского ромба, поэтому один бок светлее другого"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e));A=p-d*L*.16-n*L*sink;v=[A+x*W,A-x*W,A+e*L*.40+u*W*.62,p+d*L*.84+n*L*lift*.55];a=unit(u+x*round_);b=unit(u-x*round_);N=[unit(q*(1-even)+n*even) for q in(a,b,u,unit(u+d*.3))]
    C=[hue(c,k[0],t),hue(c,k[0]*.94,t),hue(c,k[1],t),hue(c,k[2],t)];f=[[0,2,1],[0,3,2],[2,3,1]];sd=[N[2],N[0],N[1]]
    if np.cross(v[2]-v[0],v[1]-v[0])@n<0: f=[q[::-1] for q in f]
    return v,f,[c]*3,[[unit(N[a_]*.55+sd[i]*.45) for a_ in q] for i,q in enumerate(f)],[[C[a_] for a_ in q] for q in f]
def tuft(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.03,round_=.35):
    """клок длинной шерсти: из одного корня три кончика разной длины. Втрое больше прядей на глаз при тех же местах"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e)+d*.25);A=p-n*L*sink-d*L*.1;j=.5+.5*np.sin(p@np.array([91.,57.,73.]));g=.74+.20*j;h=.94-.20*j
    q=lambda a,s,z=0.: A+e*L*a+x*W*s+u*W*z
    v=[A,q(.34,1.),q(g,1.22,-.10),q(.60,.34,.16),q(1.,.06*(j-.5)),q(.58,-.34,.16),q(h,-1.22,-.10),q(.34,-1.)];N=[n]+[unit(u+x*round_*s) for s in(1,1.1,.3,0,-.3,-1.1,-1)];C=[hue(c,k[i]*z,t) for i,z in((0,1),(1,.92),(2,.97),(1,.86),(2,1.),(1,.82),(2,.94),(1,.88))]
    f=[[0,1,3],[1,2,3],[0,3,5],[3,4,5],[0,5,7],[5,6,7]]
    if np.cross(v[1]-v[0],v[3]-v[0])@n<0: f=[a[::-1] for a in f]
    return v,f,[c]*6,[[N[a] for a in q_] for q_ in f],[[C[a] for a in q_] for q_ in f]
def under_(m,S,gp,under,tone):
    """подшёрсток темнеет и сглаживается только там, где есть пряди: углы треугольников становятся общими, точек втрое меньше"""
    if not S: return
    D,_=cKDTree(np.array([s[0] for s in S])).query(m.v[m.f].mean(1));i=np.where((D<gp[m.w[m.f[:,0]].argmax(1)]*1.5)&(m.em<=0))[0]
    if not len(i): return
    A=np.zeros((len(m.v),3));K=np.zeros(len(m.v));c=np.array([hue(q,under,tone) for q in m.fc[i]])
    for k in range(3): np.add.at(A,m.f[i,k],c);np.add.at(K,m.f[i,k],1)
    A/=np.maximum(K,1)[:,None];m.fc[i]=c;m.cc=m.own('cc').copy();m.cc[i]=A[m.f[i]];m.cr=m.cr.copy();m.cr[i]=np.maximum(m.cr[i],75)
def edge(b,p,n,front=9.):
    """где шерсть лохматая: грива до лопаток, хвост, щёки, подол вдоль живота и задний край ног. Спина, бока и круп гладкие: видно, где у зверя перед и где зад"""
    if b[:4] in('Neck','Head','Tail'): return True
    if 'Leg' in b or 'Lower' in b or 'Upper' in b or 'FF' in b: return n[2]<-.30
    if p[2]>front+.05*np.sin(p[0]*31+p[1]*23) and n[1]>-.5: return True
    return -.85<n[1]<-.12 or MARKS<1 and np.sin(p[2]*16+abs(p[0])*9+1.)*np.sin(p[1]*21+np.sign(p[0])*2.+p[2]*5)>MARKS and n[1]<.75
sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def coat(m,nm,bare,tone,ok,paint):
    """гладкая шкура под прядями: цвет переливается без граней, вдоль хребта темнее, к брюху светлее. Пятна с чёткими краями остаются прядям"""
    a=m.v[m.f];c=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);vn=np.zeros_like(m.v)
    for k in range(3): np.add.at(vn,m.f[:,k],c)
    vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12);fn=c/np.maximum(np.linalg.norm(c,axis=1,keepdims=True),1e-12);fb=m.w[m.f[:,0]].argmax(1);vb=m.w.argmax(1);o=a.mean(1)
    i=np.array([j for j in np.where(m.em<=0)[0] if not bare[fb[j]] and (ok is None or ok(o[j],nm[fb[j]],fn[j]))],int)
    if not len(i): return
    F=m.f[i];C=m.fc[i].copy()
    for _ in range(3):
        A=np.zeros((len(m.v),3));K=np.zeros(len(m.v))
        for k in range(3): np.add.at(A,F[:,k],C);np.add.at(K,F[:,k],1)
        A/=np.maximum(K,1)[:,None];C=A[F].mean(1)
    for j in np.unique(F):
        p,n,q=m.v[j],vn[j],A[j];g=q if paint is None else np.asarray(paint(p,nm[vb[j]],n,q),float);g=q if np.abs(g-q).max()>.22 else g
        A[j]=hue(g,1-.26*sm(n[1],.45,.97)*(1-sm(abs(p[0]),.03,.19))+.16*sm(.35-n[1],0,.9),tone)
    m.fc[i]=A[F].mean(1);m.cc=m.own('cc').copy();m.cc[i]=A[F];m.cr=m.cr.copy();m.cr[i]=np.maximum(m.cr[i],85)
def pelt(r,m,L,W=.34,lift=.16,gap=.42,tone=WARM,skip=(),short={},long={},seed=1,n=9000,k=(.62,.95,1.12),under=.80,ok=None,flow=None,mix=.10,cap=9999,paint=None,crease=24,piece=None,stray=.16,order=None,calm=None,fleecy=True,hem=None):
    """обрастить тело. L — длина пряди; short/long: начало имени кости -> множитель длины; skip — голые кости;
    ok(p,кость,нормаль) — где растёт, paint(p,кость,нормаль,цвет) -> цвет пряди"""
    from plush import tuft as soft_
    if fleecy: piece,W,lift,k,gap=smooth_(piece,W,lift,k,gap)
    if piece is fleece: under=1-(1-under)*.45          # подшёрсток между клоками почти того же цвета: чёрных щелей больше нет
    G=flow or grow(r);nm=r.names;rng=np.random.default_rng(seed+50);calm=(CALM if piece in(None,lock,wisp) else 0.) if calm is None else calm;piece=piece or (soft_ if calm else lock)
    def size(b):
        for q,z in {**short,**long}.items():
            if nm[b].startswith(q): return z
        return 1.
    sz=[size(b) for b in range(len(nm))];root=any(x.startswith(('Back','Torso','Hips')) for x in nm)      # у птиц Body и есть тело, у остальных пустой корень
    bare=[(nm[b]=='Body' and root) or any(nm[b].startswith(q) for q in skip) or sz[b]<=0 for b in range(len(nm))]
    flat=calm and EDGE>0;mark=lambda p,b,q,c:paint is not None and np.abs(np.asarray(paint(p,b,q,c),float)-c).max()>.22
    tb=[x for x in nm if x[:4] in('Tors','Back')];z1=max([Q[1] for Q in ((x,r.pos[nm.index(x)][2]) for x in nm if x=='Neck1')] or [9.]);z0=min([r.pos[nm.index(x)][2] for x in tb] or [0.]);front=z0+(z1-z0)*MANE
    if flat: coat(m,nm,bare,tone,ok,paint)
    fb=m.w[m.f[:,0]].argmax(1);tint={b:m.fc[(fb==b)&(m.em<=0)].mean(0) for b in np.unique(fb[m.em<=0])};base=lambda b:tint.get(b,np.array([.5,.5,.5]))
    B=bones(r);low={x:B[y+x[-2:]][1] for x in nm for z_,y in(('FrontLower','FF'),('BackLower','FFB')) if x.startswith(z_)}       # пряди голени не свисают ниже щиколотки
    if VELVET and piece is fleece: return velvet(r,m,L,W,lift,gap,tone,sz,bare,G,seed,n,ok,paint,stray,crease,mix,hem)
    S=spots(m,n,lambda p,b,q:L*sz[b]*gap,lambda p,b,q:not bare[b] and p[1]-L*sz[b]*.75>low.get(nm[b],-9) and (not flat or edge(nm[b],p,q,front) or mark(p,nm[b],q,base(b))) and (ok is None or ok(p,nm[b],q)),seed,None,None if order is None else lambda p,b:order(p,nm[b]))[:cap];vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0
    for p,q,w,c,b in S:
        l=L*sz[b]*rng.uniform(.85,1.2);g=c if paint is None else np.asarray(paint(p,nm[b],q,c),float);c=c if flat and np.abs(g-c).max()<=.22 else g;h=calm*(.5 if sz[b]>1.1 else 1.);d=unit(G(nm[b],p,q))+rng.normal(size=3)*stray*(1-.5*h);g=1+rng.uniform(-mix,mix)*(1-.5*h)
        v,f,q1,q2,q3=piece(p,q,d,l,l*W*rng.uniform(.85,1.15)*(1+.35*h),lift*rng.uniform(.6,1.5)*(1-.6*h),c,tone,tuple((1+(x-1)*(1-.6*h))*g for x in k) if not (flat and q[1]>-.12 and nm[b][:4] in('Tors','Back','Hips')) else (1.,1.03,1.07),**({'even':.65*h} if h else {}));vs+=v;fs+=[[a+z for a in t] for t in f];cs+=q1;ns+=q2;cc+=q3;ws+=[w]*len(v);z+=len(v)
    if not flat: under_(m,S,np.array([max(.2,z_) for z_ in sz])*L*gap,under,tone)
    return M(vs,fs,cs,np.array(ws),None,crease,np.array(ns),np.array(cc))
# ---------------------------------------------------------------- гладкая шкура (версия 372)
VELVET=float(os.environ.get('VELVET','1'));VEST={}          # VEST: что последней шкуре надо записать для росписи (beasts.save → models/skin/coat/ИМЯ.npz)
def normals(v,f):
    c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=np.zeros_like(v)
    for k in range(3): np.add.at(q,f[:,k],c)
    return q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-12)
def weld(m):
    """общие вершины там, где части цвета разрезали сетку: без этого шкура в шве раскроется, когда её раздует"""
    _,i,j=np.unique(np.round(m.v,5),axis=0,return_index=True,return_inverse=True);j=j.ravel();return m.v[i],j[m.f],m.w[i]
def finer(v,f,w,bulge=.72):
    """каждый треугольник на четыре, новые точки лежат на плавной поверхности, а не на плоской грани"""
    n=normals(v,f);E=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,k=np.unique(E,axis=0,return_inverse=True);k=k.ravel();a,b=u[:,0],u[:,1];q=(v[a]+v[b])/2;pr=lambda i:q-((q-v[i])*n[i]).sum(1)[:,None]*n[i]
    m=q*(1-bulge)+(pr(a)+pr(b))/2*bulge;N=len(v);F=len(f);x,y,z=k[:F]+N,k[F:2*F]+N,k[2*F:]+N
    return np.vstack([v,m]),np.vstack([np.c_[f[:,0],x,z],np.c_[x,f[:,1],y],np.c_[z,y,f[:,2]],np.c_[x,y,z]]),np.vstack([w,(w[a]+w[b])/2])
def fringe(b,p,n,front,knee=-9.):
    """где у гладкого зверя настоящие клоки: хвост, низ шеи и груди, загривок, подол живота, задний край ног и бахрома над голым низом ноги. Остальную шерсть рисует kit.py"""
    if b[:4]=='Tail': return True
    if b[:4]=='Neck': return n[1]<-.12 or abs(n[0])>.80 and n[1]<.2 or n[1]>.80 and abs(p[0])<.045
    if b=='Head': return False
    if 'Leg' in b or 'Lower' in b or 'Upper' in b or 'FF' in b: return n[2]<-.55 or p[1]<knee
    if p[2]>front and (n[1]>.86 or n[2]>.45 and n[1]<-.05): return True
    return -.80<n[1]<-.22
def velvet(r,m,L,W,lift,gap,tone,sz,bare,G,seed,n,ok,paint,stray,crease,mix,hem=None):
    """гладкая плотная шкура вместо сплошных клоков: тело раздуто на толщину шерсти, пряди нарисованы на листе, настоящие клоки только по краям силуэта"""
    nm=r.names;rng=np.random.default_rng(seed+50);b0=m.w[m.f[:,0]].argmax(1);col=m.fc.copy();cen=m.v[m.f].mean(1);v,f,w=weld(m);em=m.em.copy();em=em if em.ndim<2 else em.max(1)
    sz=np.array(sz);naked=np.array(bare)
    for _ in range(1 if len(f)>700 else 2): v,f,w=finer(v,f,w);col=np.tile(col,(4,1));em=np.tile(em,4)
    N=normals(v,f);b=w.argmax(1);fat=np.array([0. if bare[k] or (ok is not None and not ok(p,nm[k],q)) else L*min(1.15,sz[k]) for k,p,q in zip(b,v,N)])
    E=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);k=np.zeros(len(v));np.add.at(k,E[:,0],1);np.add.at(k,E[:,1],1)
    def soft(x,t=2):
        for _ in range(t): y=np.zeros_like(x);np.add.at(y,E[:,0],x[E[:,1]]);np.add.at(y,E[:,1],x[E[:,0]]);x=x*.4+.6*(y.T/np.maximum(k,1)).T
        return x
    v=v+N*(soft(fat)*.115)[:,None];N=normals(v,f);N=unit_(soft(N,1));C=np.zeros((len(v),3));A=np.zeros(len(v))
    for j in range(3): np.add.at(C,f[:,j],col);np.add.at(A,f[:,j],1)
    C=C/np.maximum(A,1)[:,None]
    if paint is not None: C=np.array([C[i] if fat[i]<=0 else np.asarray(paint(v[i],nm[b[i]],N[i],C[i]),float) for i in range(len(v))])
    up=np.clip(N[:,1],-1,1);C=np.clip(C*(1+.06*up)[:,None],0,1);m.v,m.f,m.w,m.fc,m.em=v,f,w,C[f].mean(1),em;m.cr=np.full(len(f),80.);m.nn=N[f];m.cc=C[f]
    D=np.array([G(nm[b[i]],v[i],N[i]) for i in range(len(v))],float);D=D-N*(D*N).sum(1)[:,None];D=unit_(soft(unit_(D),3));D=unit_(D-N*(D*N).sum(1)[:,None]);VEST.clear();VEST.update(r=r,G=G,P=v,N=N,D=D,S=np.where(fat>0,L*sz[b],L*.5),L=L)
    tb=[x for x in nm if x[:4] in('Tors','Back')];z1=max([r.pos[nm.index(x)][2] for x in nm if x=='Neck1'] or [9.]);z0=min([r.pos[nm.index(x)][2] for x in tb] or [0.]);front=z0+(z1-z0)*.72;Q=bones(r);low={x:Q[y+x[-2:]][1] for x in nm for z_,y in(('FrontLower','FF'),('BackLower','FFB')) if x.startswith(z_)};knee={x:Q[x.replace('Upper','Lower')][1]+L*.55 for x in nm if x.replace('Upper','Lower') in Q and 'Upper' in x}
    S=spots(m,n,lambda p,b,q:L*sz[b]*gap*.70*max(1,LOCKS[0]),lambda p,b,q:not bare[b] and p[1]-L*sz[b]*.75>low.get(nm[b],-9) and (hem(nm[b],p,q,front) if hem else (edges if LOCKS[0] else fringe)(nm[b],p,q,front,knee.get(nm[b],-9.)) or SOW[0]>0 and dice(p)<SOW[0] and nm[b]!='Head') and (ok is None or ok(p,nm[b],q)),seed);vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0;T=cKDTree(v)
    if LOCKS[0]: return tresses(r,S,L,sz,nm,G,C,T,rng,stray,mix)
    old=tone;tone=tuple(1+(x-1)*.45 for x in tone);SUN[tone]=SUN[old]      # клок того же цвета, что нарисованная шкура рядом
    for p,q,w_,c,b_ in S:
        l=L*sz[b_]*rng.uniform(.78,1.08)*(1. if nm[b_][:4]=='Tail' else .80);c=C[T.query(p)[1]];g=1+rng.uniform(-mix,mix)*.5;s_=SOW[0]>0;l*=1.14 if s_ else 1.;d=unit(unit(G(nm[b_],p,q))+rng.normal(size=3)*stray*.8);o=fleece(p,q,d,l,l*W*(.72 if s_ else .95),lift*1.15,c,tone,((.96*g,1.*g,1.045*g) if SOW[0]>0 else (.90*g,1.*g,1.07*g)),sink=.02,even=.5)
        vs+=o[0];fs+=[[a+z for a in t] for t in o[1]];cs+=o[2];ns+=o[3];cc+=o[4];ws+=[w_]*len(o[0]);z+=len(o[0])
    return M(vs,fs,cs,np.array(ws),None,crease,np.array(ns),np.array(cc))
LOCKS=[0]          # больше 1 — пряди реже; 1: вместо клоков длинные пряди mane.lock (звери версии 405)
def edges(b,p,n,front,knee=-9.):
    """где у гладкой шкуры пряди: хвост, грива по бокам и низу шеи, грудь, подол, задний край ног. На холке и спине их нет: там они торчали чешуйками"""
    if b[:4]=='Tail': return True
    if b[:4]=='Neck': return n[1]<.10 or abs(n[0])>.80 and n[1]<.35
    if b=='Head': return False
    if 'Leg' in b or 'Lower' in b or 'Upper' in b or 'FF' in b: return n[2]<-.55 or p[1]<knee
    return p[2]>front and n[2]>.45 and n[1]<-.05 or -.80<n[1]<-.22
def tresses(r,S,L,sz,nm,G,C,T,rng,stray,mix):
    """длинные заострённые пряди по краю силуэта: корень темнее шкуры, конец светлее. Роспись bearwork.paint, оси лент пишет record"""
    import mane as MN
    v=[];f=[];N=[];K=[];ws=[]
    for p,q,w_,c,b_ in S:
        t_=nm[b_][:4]=='Tail';up_=q[1]>-.20 and not t_ and SOW[0]>.01;l=L*sz[b_]*rng.uniform(.95,1.45)*(1.05 if t_ else CLOAK[0] if up_ else 1.25 if nm[b_][:4] in('Tors','Back') else 1.);c=C[T.query(p)[1]]*(1+rng.uniform(-mix,mix)*.6);d=unit(unit(G(nm[b_],p,q))+np.array([0,-.10,0])+rng.normal(size=3)*stray*.9);P=p*[1,1,1]
        o=MN.lock(p,q,d,l,l*rng.uniform(.135,.185)*(CLOAK[1] if up_ else 1.),.20,.10 if t_ else .18,lambda t:np.clip(c*np.interp(t,(0,.35,.8,1.),(.80,1.,1.12,1.30))+max(0,t-.6)*np.array([.10,.09,.07]),0,1),rng,2,.50);z=len(v);v+=o[0];f+=[[a+z for a in x] for x in o[1]];N+=o[2];K+=o[3];ws+=[w_]*len(o[0])
    v=np.array(v);f=np.array(f);N=np.array(N);K=np.clip(np.array(K),0,1);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1]
    if os.environ.get('LOG'): print('прядей',len(S),'треугольников',len(f))
    return M(v,f,K[f].mean(1),np.array(ws),np.full(len(f),MN.HAIR_),80,N[f],K[f])
CLOAK=[.95,1.22]          # длина и полнота прядей, рассыпанных по спине и бокам, когда SOW больше .01 (кабан версии 419)
SOW=[float(os.environ.get('SOW','.07'))]          # какая доля гладких мест всё же получает клок: у детёнышей редкие мягкие клоки по всему телу (версия 383)
dice=lambda p:(np.sin(p[0]*911.+p[1]*577.+p[2]*733.)*43758.5)%1.
unit_=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
FACE={}          # лицо зверя с пушистой мордой (версия 375): nose середина носа и его полуоси, eye глаз и полуоси, lip линия губ, size длина пряди на щеке. Заполняет fauna.kid
def faced(m,nm,b,far,N,D,S,M):
    """шерсть на морде растёт от носа во все стороны: у носа короткая, на щеках длиннее. Вокруг глаз, носа и губ прядей нет"""
    if not FACE: return D,S,M,M*0
    on=far&np.array([nm[k].startswith(('Head','Maw')) if k<len(nm) else True for k in b]);q=m.v*1.;q[:,0]=np.abs(q[:,0]);c,r=FACE['nose'];e=q-np.array(c,float)-[0,0,FACE.get('back',.0)];l=np.linalg.norm(e,axis=1);e=m.v-np.array([0,c[1],c[2]+FACE.get('back',.0)]);e=e+np.array(FACE.get('fall',(0,-.18,-.10)))*np.minimum(l,.25)[:,None]
    e=e-N*(e*N).sum(1)[:,None];e=unit_(e);t=sm(l,.05,FACE.get('reach',.20));s=FACE['size']*(.34+.66*t);f=lambda p,a,k0,k1:sm(np.sqrt((((q-np.array(p,float))/np.array(a,float))**2).sum(1)),k0,k1)
    w=f(FACE['eye'][0],FACE['eye'][1],1.10,1.45)*f(c,r,1.1,1.6);L=np.array(FACE['lip'],float)
    if len(L): L=np.vstack([L[:-1]+(L[1:]-L[:-1])*t_ for t_ in np.linspace(0,1,8)]);w=w*sm(cKDTree(L).query(q)[0],.006,.018)
    return np.where(on[:,None],e,D),np.where(on,s,S),np.where(on,w*FACE.get('deep',.8),M),on*1.
def portrait(m,own,on,M_):
    """роспись морды точками гуще, чем вершины: пятна сходятся зубцами меха, а не расплываются по редким граням (версия 375)"""
    f=m.f[on[m.f].all(1)];e_=(np.array(FACE['nose'][0],float)+np.array(FACE['eye'][0],float))/2;r_=np.linalg.norm(np.array(FACE['nose'][0],float)-np.array(FACE['eye'][0],float))*.5;i=np.bincount(own[on&(np.linalg.norm(m.v*[1,1,1]-e_,axis=1)<r_)]).argmax();k=own[f[:,0]]==i;A=np.linalg.norm(np.cross(m.v[f[:,1]]-m.v[f[:,0]],m.v[f[:,2]]-m.v[f[:,0]]),axis=1);rng=np.random.default_rng(3);j=rng.choice(len(f),60000,p=A/A.sum());u=rng.random((60000,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);w=np.c_[1-u.sum(1),u]
    col=np.repeat(m.fc[:,None],3,1) if m.cc is None else np.where(np.isnan(m.cc),m.fc[:,None],m.cc);p=(m.v[f[j]]*w[...,None]).sum(1);c=(col[on[m.f].all(1)][j]*w[...,None]).sum(1);h=k[j];d=np.asarray(FACE['paint'](tuple(p[h].T)),float)
    if os.environ.get('LOG'): print('морда',h.sum(),'краска к вершинам',np.round(np.median(d/(c[h]+1e-3),0),2))
    c[h]=d;return dict(mug=on&(own==i),FQ=p.astype('f4'),FC=c.astype('f4'))
def fuzz(r,m,c,L,W,lift,gap,ok,tone=WARM,seed=1,bone='Head',k=(.90,1.,1.08),size=None,fall=(0,-.25,-.35),n=5000,stray=.14,tint=None,tip=1.):
    """настоящие клоки по краю морды: m готовая голова, c откуда расходится шерсть (нос), ok(p,нормаль) где они растут, size(p) множитель длины"""
    rng=np.random.default_rng(seed+7);col=np.repeat(m.fc[:,None],3,1) if m.cc is None else np.where(np.isnan(m.cc),m.fc[:,None],m.cc);V_=np.zeros((len(m.v),3));A=np.zeros(len(m.v))
    for j in range(3): np.add.at(V_,m.f[:,j],col[:,j]);np.add.at(A,m.f[:,j],1)
    V_/=np.maximum(A,1)[:,None];T=cKDTree(m.v);S=spots(m,n,lambda p,b,q:L*gap*(size(p) if size else 1),lambda p,b,q:ok(p,q),seed);vs=[];fs=[];cs=[];ns=[];cc=[];z=0;c=np.array(c,float)
    for p,q,w,_,b in S:
        l=L*(size(p) if size else 1)*rng.uniform(.82,1.15);d=unit(p-c)+np.array(fall,float)*[np.sign(p[0]) if abs(p[0])>.01 else 1,1,1]+rng.normal(size=3)*stray;g=V_[T.query(p)[1]] if tint is None else tint(p,V_[T.query(p)[1]]);h=1+rng.uniform(-.06,.06);o=fleece(p,q,d,l,l*W,lift*rng.uniform(.8,1.25),g,tone,tuple(x*h for x in k),sink=.04,even=.45,tip=tip)
        vs+=o[0];fs+=[[a+z for a in t] for t in o[1]];cs+=o[2];ns+=o[3];cc+=o[4];z+=len(o[0])
    return M(vs,fs,cs,wrow(r,len(vs),bone),None,80,np.array(ns),np.array(cc))
def twin(m,r,bone):
    """те же клоки с другой стороны"""
    return M(m.v*[-1,1,1],m.f[:,::-1].copy(),m.fc.copy(),wrow(r,len(m.v),bone),None,80,(m.nn*[-1,1,1])[:,::-1].copy(),m.cc[:,::-1].copy())
def clear_eyes(r,m,near=1.22):
    """пряди щёк отъезжают вдоль себя, пока не откроют глаз целиком"""
    import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc_
    em=np.asarray(m.em,float);em=em if em.ndim<2 else em.max(1);F=m.f[np.abs(em-7.2/255)<1e-4]
    if not len(F) or not getattr(r,'eyes',()): return
    e=np.vstack([F[:,[0,1]],F[:,[1,2]]]);k,own=cc_(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(m.v),)*2),directed=False);by={}
    for f in F: by.setdefault(own[f[0]],[]).append(f)
    C=np.array([q['c'] for q in r.eyes],float);R=np.array([q['rad'] for q in r.eyes],float);moved=0
    for f in by.values():
        f=np.array(f);i=np.unique(f);P=m.v[i];
        if np.linalg.norm(P[:,None]-C[None],axis=2).min()>R.max()*6: continue
        d=unit(m.v[i.max()]-m.v[i.min():i.min()+3].mean(0));B=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[.33,.33,.34]]);t=0
        while t<14:
            q=np.einsum('kj,njd->nkd',B,m.v[f]).reshape(-1,3)+d*t*.25*R.max()
            if all((np.linalg.norm(q-c,axis=1)>s*near).all() for c,s in zip(C,R)): break
            t+=1
        if t: m.v[i]=m.v[i]+d*t*.25*R.max();moved+=1
    if os.environ.get('LOG'): print('прядей отъехало от глаз',moved,'из',len(by),'радиус',R.round(3),C.round(2).tolist())
def record(n,m,folder):
    """для росписи: у каждой вершины готовой модели куда растёт шерсть и какой длины прядь"""
    if not VEST: return
    import mane as MN
    if LOCKS[0]: clear_eyes(VEST['r'],m,1.45 if n in('goat','ram','ashgoat') else 1.22)
    if LOCKS[0] and MN.LOG: d_=os.path.join(os.path.dirname(folder),'tufts');os.makedirs(d_,exist_ok=True);np.savez_compressed(f'{d_}/{n}.npz',Q=np.array(MN.LOG,'f4'));MN.LOG.clear()
    os.makedirs(folder,exist_ok=True);N=normals(m.v,m.f);d,i=cKDTree(VEST['P']).query(m.v);G=VEST['G'];nm=VEST['r'].names;b=m.w.argmax(1);import scipy.sparse as sp;from scipy.sparse.csgraph import connected_components as cc_
    e=np.vstack([m.f[:,[0,1]],m.f[:,[1,2]]]);_,own_=cc_(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(m.v),)*2),directed=False);size=np.bincount(own_);skin=np.bincount(own_,d<1e-4)/size
    far=((size>CLUMP+3)&(skin<.5))[own_]|(d>VEST['L']*.9)      # голова, уши и лапы отлиты отдельно: у них своя роспись, даже если шкура рядом
    D=VEST['D'][i];own=np.array([G(nm[b[j]] if b[j]<len(nm) else 'Head',m.v[j],N[j]) if far[j] else D[j] for j in range(len(m.v))],float);own=unit_(own-N*(own*N).sum(1)[:,None]);S_=np.where(far,VEST['L']*.45,VEST['S'][i]);M_=np.where(far,0.,1.);own,S_,M_,O_=faced(m,nm,b,far,N,own,S_,M_);FQ=portrait(m,own_,O_>0,M_) if FACE.get('paint') else {};np.savez_compressed(f'{folder}/{n}.npz',P=m.v.astype('f4'),N=N.astype('f4'),D=own.astype('f4'),S=S_.astype('f4'),far=far&(M_<=0),M=M_.astype('f4'),face=O_>0,**FQ,**({k:VEST[k].astype('f4') for k in('Q','CQ') if k in VEST}));VEST.clear();FACE.clear()
FLEECE=float(os.environ.get("FLEECE","1"));CLUMP=15 if FLEECE else 24          # точек в одном клоке
def fleece(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.05,round_=.75,even=0.,deep=.93,tip=0.):
    """мягкий клок (версия 354): широкая волна шерсти лежит на шкуре, три округлых конца чуть приподняты и загнуты обратно. Свет почти такой же, как у тела под ней,
    корень немного темнее, конец немного светлее: видно зверя, а не ворох игл"""
    d=unit(d-n*(d@n));x=np.cross(n,d);j=np.sin(p@np.array([91.,57.,73.]));j2=np.sin(p@np.array([37.,83.,41.]));v=[];N=[];C=[];sw=.22*j2
    def put(u,w,h,s,z):
        v.append(p+d*L*u+x*(W*w+L*sw*max(0.,u-.15)**1.5)+n*L*h);N.append(unit(n*(1.15+even)+x*s*.42+d*max(-.2,(u-.45))*.42));C.append(hue(c,z,t))
    a=lift;e=W/L;g=.80+.12*j;h=.80-.12*j;q=k[1]
    put(-.14,-.80,-sink,-.6,k[0]);put(-.14,.80,-sink,.6,k[0])
    put(.30,-1.06,a*.30,-1.,q*deep);put(.28,0.,a*.62+e*.16,0,q*1.02);put(.30,1.06,a*.30,1.,q*deep)
    put(.62,-.98,a*.46,-1.,q*deep);put(.60,-.40,a*.72+e*.05,-.15,q*.97);put(.62,0.,a*.92+e*.12,0,(q*2+k[2])/3);put(.60,.40,a*.72+e*.05,.15,q*.97);put(.62,.98,a*.46,1.,q*deep)
    put(g,-.72*(1-.2*tip),a*.50,-.5,(q+k[2]*2)/3);put(.90,-.24*(1-.3*tip),a*.78,-.3,(q+k[2])/2);put(1.03+.24*tip,.03*j,a*.55,0,k[2]);put(.90,.24*(1-.3*tip),a*.78,.3,(q+k[2])/2);put(h,.72*(1-.2*tip),a*.50,.5,(q+k[2]*2)/3)
    f=[[0,2,3],[0,3,1],[1,3,4],[2,5,6],[2,6,3],[3,6,7],[3,7,8],[3,8,4],[4,8,9],[5,10,6],[6,11,7],[7,11,12],[7,12,13],[7,13,8],[8,14,9]]
    o=f[0]
    if np.cross(v[o[1]]-v[o[0]],v[o[2]]-v[o[0]])@n<0: f=[z[::-1] for z in f]
    return v,f,[c]*len(f),[[N[i] for i in z] for z in f],[[C[i] for i in z] for z in f]
def smooth_(piece,W,lift,k,gap):
    """старые остроконечные клоки (lock3, shag) заменяет fleece; их числа пересчитываются"""
    if not FLEECE or getattr(piece,'__name__','') not in('lock3','shag'): return piece,W,lift,k,gap
    return fleece,W*WIDE,lift*LOW,(1+(k[0]-1)*.50,1+(k[1]-1)*.5,1+(k[2]-1)*.45),gap*GAP
def strand(p,n,d,L,W,lift,c,t,k):
    """одна прядь подола под брюхом: той же породы, что и шкура"""
    from fauna import lock3
    q,W,lift,k,_=smooth_(lock3,W,lift,k,0.);return q(p,n,d,L,W,lift,c,t,k)
WIDE=float(os.environ.get('WIDE_','1.35'));LOW=float(os.environ.get('LOW_','.62'));GAP=float(os.environ.get('GAP_','1.05'))
def crest(r,line,L,W,lift,col,rows=(0,),tone=WARM,seed=1,k=(.72,.95,1.18),fan=.5,up=(0,1,0)):
    """грива торчком: line — [(точка, кость, направление)], rows — смещения вбок"""
    rng=np.random.default_rng(seed);o=[]
    for i,(p,b,d) in enumerate(line):
        for q in rows:
            c=hexc(col[(i+int(q*7))%len(col)] if isinstance(col,(list,tuple)) else col);n=unit(V(q*fan*6,0,0)+V(*up));l=L*rng.uniform(.8,1.2)*(1-abs(q)*1.2)
            v,f,q1,q2,q3=lock(V(*p)+V(q,-abs(q)*.6,rng.uniform(-.2,.2)*L),n,V(*d)+rng.normal(size=3)*.10,l,l*W,lift*rng.uniform(.8,1.2),c,tone,k);o.append(M(v,f,q1,wrow(r,4,b),None,24,np.array(q2),np.array(q3)))
    return M.join(o)
def clouds(r,m,R,gap,ok=None,paint=None,size=None,seed=1,n=6000,rise=.62,N=8,k=(.62,.92,1.06),under=.62):
    """крупные мягкие клубки шерсти: купол из двух колец, шов между клубками тёмный, макушка светлая"""
    nm=r.names;rng=np.random.default_rng(seed+9);S=spots(m,n,lambda p,b,q:R*gap*(size(p,nm[b]) if size else 1),lambda p,b,q:ok is None or ok(p,nm[b],q),seed);vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0
    for p,q,w,c,b in S:
        s=R*rng.uniform(.9,1.14)*(size(p,nm[b]) if size else 1);c=c if paint is None else np.asarray(paint(p,nm[b],q,c),float);x=unit(np.cross(q,V(.3,.1,1.)));y=np.cross(q,x);t=rng.uniform(0,6.28)+np.arange(N)*2*np.pi/N;e=[x*np.cos(a)+y*np.sin(a) for a in t]
        P=[p-q*s*.22+d*s*rng.uniform(.94,1.06) for d in e]+[p+q*s*rise*.66+d*s*.66 for d in e]+[p+q*s*rise];Q=[unit(d+q*.35) for d in e]+[unit(d*.62+q) for d in e]+[q];C=[c*k[0]]*N+[c*k[1]]*N+[np.clip(c*k[2],0,1)]
        F=[]
        for i in range(N): j=(i+1)%N;F+=[[i,j,N+j],[i,N+j,N+i],[N+i,N+j,2*N]]
        if np.cross(P[1]-P[0],P[N]-P[0])@Q[0]<0: F=[f[::-1] for f in F]
        for f in F: fs.append([z+i for i in f]);ns.append([Q[i] for i in f]);cc.append([C[i] for i in f]);cs.append(c)
        vs+=P;ws+=[w]*len(P);z+=len(P)
    under_(m,S,np.full(len(nm),R*gap),under,EVEN)
    return M(vs,fs,cs,np.array(ws),None,24,np.array(ns),np.array(cc))
def curls(r,m,R,gap,tone=EVEN,seed=1,n=6000,ok=None,k=(.84,1.,1.07),paint=None,rise=.55,under=.80,N=7,size=None,mix=.06):
    """круглые шапочки с тёмным краем: тугие завитки овцы, а плоские и мелкие (rise поменьше) ложатся чешуёй ящеров"""
    nm=r.names;rng=np.random.default_rng(seed+9);S=spots(m,n,lambda p,b,q:R*gap*(size(p,nm[b]) if size else 1),lambda p,b,q:ok is None or ok(p,nm[b],q),seed);vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0
    for p,q,w,c,b in S:
        s=R*rng.uniform(.82,1.18)*(size(p,nm[b]) if size else 1);c=c if paint is None else np.asarray(paint(p,nm[b],q,c),float);x=unit(np.cross(q,V(.3,.1,1.)));y=np.cross(q,x);g=1+rng.uniform(-mix,mix);t0=rng.uniform(0,6.28)
        t=t0+np.arange(N)*2*np.pi/N;e=np.c_[np.cos(t),np.sin(t)];rim=[p-q*s*.10+(x*a+y*b_)*s for a,b_ in e];o=V(*(rng.normal(size=2)*.08),0);top=p+q*s*rise+(x*o[0]+y*o[1])*s;vs+=rim+[top]
        rn=[unit(q*.9+x*a+y*b_) for a,b_ in e];d=[hue(c,(k[0]+(k[1]-k[0])*(.5+.5*a_))*g,tone) for a_ in np.sin(t-t0)];l=hue(c,k[2]*g,tone)
        for i in range(N): j=(i+1)%N;fs.append([z+i,z+j,z+N]);ns.append([rn[i],rn[j],q]);cc.append([d[i],d[j],l]);cs.append(c)
        if np.cross(rim[1]-rim[0],top-rim[0])@(q+rn[0])<0:
            for a_ in range(-N,0): fs[a_]=fs[a_][::-1];ns[a_]=ns[a_][::-1];cc[a_]=cc[a_][::-1]
        ws+=[w]*(N+1);z+=N+1
    under_(m,S,np.full(len(nm),R*gap),under,tone)
    return M(vs,fs,cs,np.array(ws),None,24,np.array(ns),np.array(cc))
