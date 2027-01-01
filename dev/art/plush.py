"""Мягкая шкура: свет и цвет ложатся по самой фигуре, а не по граням, шерсть растёт пушистыми клоками.
soft считает плавные нормали по готовой сетке (острые места вроде ушей остаются острыми), melt стирает границы граней внутри одного цвета
и оставляет границы масти, tuft это клок с выпуклой спинкой и загнутым концом. Всё это берут coats.wear и ruff.lay, отдельные звери ничего об этом не знают."""
from sculpt import *
def places(v):
    """номер места каждой вершины: у чужих моделей в одной точке их бывает несколько"""
    _,i=np.unique(np.round(v*4000).astype(int),axis=0,return_inverse=True);return i.reshape(-1)
def soft(m,crease=74.,rounds=3,keep=.55):
    """нормали по углам: сперва обычное сглаживание с большим углом, потом соседние точки договариваются между собой. keep — сколько остаётся от своей нормали"""
    N=corner_normals(m.v,m.f,np.full(len(m.f),crease));p=places(m.v)[m.f];K=p.max()+1
    # у одного места бывает несколько нормалей (по разные стороны острого края): каждая живёт своей жизнью
    key=np.unique(np.c_[p.reshape(-1),np.round(N.reshape(-1,3)*50).astype(int)],axis=0,return_inverse=True)[1].reshape(-1,3);n=key.max()+1
    A=np.zeros((n,3));np.add.at(A,key.reshape(-1),N.reshape(-1,3));A/=np.maximum(np.linalg.norm(A,axis=1,keepdims=True),1e-9)
    e=np.vstack([key[:,[0,1]],key[:,[1,2]],key[:,[2,0]]]);e=np.vstack([e,e[:,::-1]])
    for _ in range(rounds):
        w=np.clip((A[e[:,0]]*A[e[:,1]]).sum(1)-.25,0,1);S=np.zeros((n,3));W=np.zeros(n);np.add.at(S,e[:,0],A[e[:,1]]*w[:,None]);np.add.at(W,e[:,0],w)
        A=A*keep+S/np.maximum(W,1e-6)[:,None]*(1-keep);A/=np.maximum(np.linalg.norm(A,axis=1,keepdims=True),1e-9)
    return A[key]
def melt(m,cc=None,gap=.20,rounds=3,live=None):
    """цвета по углам: грани одной масти сливаются, а там, где соседи отличаются сильнее gap, граница остаётся"""
    c=(np.repeat(m.fc[:,None],3,1) if cc is None else cc).astype(float).copy();p=places(m.v)[m.f].reshape(-1);o=np.argsort(p,kind='stable');cut=np.r_[0,np.nonzero(np.diff(p[o]))[0]+1,len(o)];live=np.ones(len(m.f),bool) if live is None else live;on=np.repeat(live,3)
    for _ in range(rounds):
        q=c.reshape(-1,3);r=q.copy()
        for a,b in zip(cut[:-1],cut[1:]):
            i=o[a:b];i=i[on[i]]
            if len(i)<2: continue
            z=q[i];d=np.abs(z[:,None]-z[None]).max(2)<=gap;r[i]=(d[:,:,None]*z[None]).sum(1)/d.sum(1)[:,None]
        c=r.reshape(-1,3,3)
        if _<rounds-1: c=c*.5+c.mean(1,keepdims=True)*.5
    return c
def tuft(p,n,d,L,W,lift,c,t,k,even=.72,bend=0.):
    """клок с тремя концами: узкий корень, выпуклая спинка, средний конец длиннее боковых, между ними выемки. Десять точек, девять граней"""
    from fur import hue,unit
    d=unit(d-n*(d@n));x=np.cross(n,d);v=[];N=[];C=[];r=np.array(k,float);r=1+(r-r[1])*.85;a=lift
    def put(u,w,h,s,z): v.append(p+d*L*u+x*(W*w+L*bend*max(0.,u-.3)*1.2)+n*L*h);q=unit(n*(even+.25)+x*s*.42+d*(u-.25)*.42);N.append(q);C.append(hue(c,z,t))
    put(-.16,-.62,-.05,-.5,r[0]);put(-.16,.62,-.05,.5,r[0])
    put(.32,-1.,a*.40,-1.,r[1]*.96);put(.30,0.,a*.42+W/L*.34,0,r[1]*1.03);put(.32,1.,a*.40,1.,r[1]*.96)
    put(.60,-.36,a*.60+W/L*.10,-.2,r[1]*.93);put(.60,.36,a*.60+W/L*.10,.2,r[1]*.93)
    put(.80,-1.02,a*.52,-.8,(r[1]+r[2])/2);put(1.04,0.,a*.66,0,r[2]);put(.80,1.02,a*.52,.8,(r[1]+r[2])/2)
    f=[[0,2,3],[0,3,1],[1,3,4],[2,5,3],[2,7,5],[3,6,4],[4,6,9],[3,5,6],[5,8,6]]
    if np.cross(v[2]-v[0],v[3]-v[0])@n<0: f=[z[::-1] for z in f]
    return v,f,[c]*9,[[N[i] for i in z] for z in f],[[C[i] for i in z] for z in f]
from sculpt import sculpt as raw_
def sculpt(r,parts,cell=.035,tris=1500,crease=None,jit=0.,smooth=None,crisp=True,**k):
    """лепит фигуру так, что свет идёт от неё самой, а граница двух цветов проходит точно по стыку частей, а не по случайным граням"""
    from maw import cut
    from coats import refine,corners
    ps=[p for p in flatl(parts) if not p.sub];m=raw_(r,parts,cell,tris,jit=0.,smooth=max(.0025,min(.012,cell*.30)) if smooth is None else smooth,crease=80,**k)
    if not crisp or k.get('em') is not None: return m
    key=[tuple(np.round(p.col,3)) for p in ps];names=list(dict.fromkeys(key))
    if len(names)<2: return m
    far=lambda v:evalp(ps,v)-np.array([p.bias for p in ps])[:,None];zero=lambda v:(np.zeros(len(v)),np.zeros(len(v)));near=lambda v:np.array([far(v)[[q==c for q in key]].min(0) for c in names])
    a=np.linalg.norm(np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]),axis=1);own=near(m.v[m.f].mean(1)).argmin(0);big=[i for i in np.argsort([-a[own==i].sum() for i in range(len(names))]) if (own==i).any()];m.cc=corners(m);m.fc=np.repeat(np.array(names[big[0]])[None],len(m.f),0);done=[]
    for i in big[1:]:      # вырезаем цвета по одному, от крупных к мелким
        def f(q,i=i): D=near(q.m.v);return np.delete(D,i,0).min(0)-D[i]
        m=refine(m,r,f,zero,1);d=f(type('q',(),dict(m=m)));d=np.where(np.abs(d)<cell*.02,-cell*.02,d);up,lo,_=cut(m,np.ones(len(m.f),bool),d);up=[q for q in up if q is not None and len(q.f)];lo=[q for q in lo if q is not None and len(q.f)]
        for q in up: q.fc=np.repeat(np.array(names[i])[None],len(q.f),0)
        done+=up
        if not lo: m=None;break
        m=M.join(lo)
    m=M.join(done+([m] if m is not None else []));m.cc=corners(M(m.v,m.f,m.fc,m.w));i=np.unique(m.f);o=np.zeros(len(m.v),int);o[i]=np.arange(len(i));m.v=m.v[i];m.w=m.w[i];m.f=o[m.f];return m
def napkin(r,skin,ring,front,k,cols):
    """треугольный угол платка на груди: лежит на шкуре skin, мягкие складки от узла"""
    t=trimesh.Trimesh(skin.v,skin.f,process=False);a=hexc(cols[0]);nu,nv=19,16;P=np.zeros((nv,nu,3));C=np.zeros((nv,nu,3));top=ring(np.pi/2*front);from scipy.spatial import cKDTree;T=cKDTree(skin.v);span=1.36;L=.225*k
    for i,u in enumerate(np.linspace(-1,1,nu)):
        e=ring(np.pi/2*front+u*span);last=None
        for j,v in enumerate(np.linspace(0,1,nv)):
            x=e[0]*(1-.99*v**1.35);y=e[1]+(top[1]-L-.012-e[1])*v-.004*k
            h,_,_=t.ray.intersects_location([[x,y,9.*front]],[[0,0,-1.*front]]);zs=(h[:,2]*front).max() if len(h) else -9.;z=e[2]*front
            z=max(z*(1-min(1,v*3))+zs*min(1,v*3) if zs>-9 else -9.,z if v<.2 else -9.,(last-.012*k) if last is not None else -9.);last=z;fold=.0045*k*np.sin(u*8+1.1*np.sin(v*3))*(1-v*.6)*np.sin(np.pi*min(1,v*1.3+.12))+.0070*k*np.sin(v*15-2.6*u*u+.5)*(1-v)**.7*min(1,v*5)*(1-abs(u)**3)          # дуги провисшей ткани от плеча к плечу
           
            P[j,i]=V(x,y,front*(z+.018*k+.022*k*min(1,v*3)+fold));C[j,i]=a*(1.03+12.*fold/k-.14*(1-v)*(v<.25))
    w=skin.w[T.query(P.reshape(-1,3))[1]];o=[]
    for f in(0,1):
        m=sheet(r,P-V(0,0,front*.010*k*f),np.clip(C*(1. if not f else .62),0,1),'Neck1' if 'Neck1' in r.names else r.names[0],wrap=False,flip=bool(f));m.w=w[cKDTree(P.reshape(-1,3)).query(m.v)[1]];z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])[:,2].sum()*front
        if (z<0)!=bool(f): m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=m.nn[:,::-1] if m.nn is not None else None
        if m.nn is not None: gn=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);m.nn=m.nn*np.where((m.nn.mean(1)*gn).sum(1)<0,-1.,1.)[:,None,None]          # нормаль смотрит туда же, куда грань: иначе уголок светится бледным краем
        o.append(m)
    A,B_=o;n_=len(A.v);ix=np.arange(nu*nv).reshape(nv,nu);e=np.r_[ix[0],ix[1:,-1],ix[-1,-2::-1],ix[-2:0:-1,0]];f=[];cc=[];nn=[];v=np.vstack([A.v,B_.v]);mid=v.mean(0)          # края сшиты: угол стал плотной тканью, раньше изнанка местами проступала пятнами (версия 377)
    for i,j in zip(e,np.roll(e,-1)):
        for t_ in((i,j,j+n_),(i,j+n_,i+n_)):
            g=np.cross(v[t_[1]]-v[t_[0]],v[t_[2]]-v[t_[0]]);l=np.linalg.norm(g)
            if l<1e-10: continue
            q=v[list(t_)].mean(0)-mid;q[2]=0;t_=t_ if g@q>0 else t_[::-1];g=g if g@q>0 else -g;f.append(t_);nn.append([g/l]*3);cc.append([a*.80]*3)
    f=np.array(f);return [M(v,np.vstack([A.f,B_.f+n_,f]),np.concatenate([A.fc,B_.fc,np.repeat(np.asarray(A.fc.mean(0)*.8)[None],len(f),0)]),np.vstack([A.w,B_.w]),None,80,np.concatenate([A.nn,B_.nn,np.array(nn)]),np.concatenate([A.cc,B_.cc,np.clip(np.array(cc),0,1)]))]
def kerchief(r,c,ra,b,rot,k=1.,tail=True,back=-1,cols=(0xE8622E,0xA83A1C),rows=20,n=8,bib=None):
    """платок на шее: валик со складками, узел и два хвостика, которые загибаются на концах"""
    a,d=hexc(cols[0]),hexc(cols[1]);t=np.linspace(0,2*np.pi,rows+1);q=np.arange(n)*2*np.pi/n;G=[];K=[]
    for A in t:
        o=V(np.cos(A)*ra[0],.012*np.sin(3*A),np.sin(A)*ra[1]);e=V(np.cos(A),0,np.sin(A));w=.040*k*(1+.14*np.sin(4*A+1.));row=[];cc=[]
        for s in q:
            f=1+.17*np.sin(3*s+2*A+.7*np.sin(3*A));row.append(V(*c)+rot.apply(o+e*np.cos(s)*w*f+V(0,1,0)*np.sin(s)*w*.86*f));cc.append(a*(1.04+.10*np.sin(s))*(.72+.28*np.clip((f-.83)/.26,0,1))+d*.10*(1-f))
        G.append(row);K.append(cc)
    G,K=np.array(G),np.array(K);m=sheet(r,G,K,b,crease=80);z=np.einsum('ij,ij->i',np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]),m.v[m.f].mean(1)-np.array([V(*c)+rot.apply(V(np.cos(A)*ra[0],0,np.sin(A)*ra[1])) for A in np.repeat(t[:-1]+np.pi/rows,2*n)])).sum()
    if z<0: m=sheet(r,G,K,b,crease=80,flip=True)
    end=np.linspace(0,1,rows+1);first=np.arange(n);o=[m]
    # первый и последний ряд лежат в одном месте: свет на шве общий
    m.nn=soft(m,84,1,.8)
    if bib is not None: o+=napkin(r,bib,lambda A:V(*c)+rot.apply(V(np.cos(A)*ra[0],0,np.sin(A)*ra[1])),-back,k,cols)
    if tail:
        p=V(*c)+rot.apply(V(.03*k,.012,back*ra[1]*1.10));o.append(sculpt(r,[ell(p,(.036*k,.032*k,.030*k),cols[0],b,k=.01)],.013*k,70))
        for s,L in((1,.21),(-1,.17)):
            D=rot.apply(V(s*.42,-.62,back*.80));D/=np.linalg.norm(D);X=np.cross(D,V(0,0,1.) if abs(D[2])<.8 else V(0,1.,0));X/=np.linalg.norm(X);X=X*s if (X@V(1,0,0))*s<0 else X;N=np.cross(X,D);N=N*np.sign(N@V(0,.3,back) or 1);g=[];h=[]
            for i,u in enumerate(np.linspace(0,1,7)):
                w=.050*k*np.interp(u,(0,.15,.55,.85,1),(.30,.62,1.,.92,.10));o_=p+D*L*k*u+N*k*(.012*np.sin(u*5.)+.030*u*u);g.append([o_+X*w*x+N*k*(.010*(1-x*x)+.006*np.sin(u*6+x*2)) for x in(-1,-.4,.3,1)]);h.append([a*(1.04-.16*u+.10*(1-x*x)-.10*(x>0))*(1-.30*(u>.90)) for x in(-1,-.4,.3,1)])
            for f in(0,1): o.append(sheet(r,np.array(g)-(N*.0015 if f else 0),np.array(h)*(1. if not f else .72),b,wrap=False,flip=bool(f)))
            y=o[-2];
            if (y.nn.reshape(-1,3).mean(0)@N)<0:      # лицо и изнанка поменялись местами: меняем обход
                for q_ in o[-2:]: q_.f=q_.f[:,::-1];q_.cc=q_.cc[:,::-1];q_.nn=-q_.nn[:,::-1]
    return o
def quill(r,a,d,up,L,w,cols,b,em=0,seg=4,tip=.0,bend=0,prof=None,one=False):
    """перо: выпуклое опахало с закруглённым концом и стержнем посередине, цвет идёт по длине. Записывается так же, как прежняя лента"""
    a=V(*a);d=V(*d);d=d/np.linalg.norm(d);u=V(*up);s=np.cross(d,u);s/=np.linalg.norm(s);n=np.cross(s,d);prof=list(prof or [.45,1,1,.75,tip]);C=np.array([hexc(x) for x in cols]);E=np.atleast_1d(np.asarray(em,float))
    ts=list(np.linspace(0,1,seg+1));pr=list(np.interp(ts,np.linspace(0,1,len(prof)),prof))
    if pr[-1]>.3: ts[-1]=1-.10*min(1.,w/L*3);z=min(1.,w/L*3);ts+=[1+.05*z,1+.17*z];pr+=[pr[-1]*.80,pr[-1]*.34]       # срезанный конец закругляем
    v=[];N=[];K=[]
    for t,p in zip(ts,pr):
        q=a+d*L*t+n*bend*L*t*t;c=np.array([np.interp(min(t,1)*(len(C)-1),np.arange(len(C)),C[:,i]) for i in range(3)])
        for x,h in((-1,0),(0,.20),(1,0)): v.append(q+s*w*p*x+n*w*h*p);y=n+s*x*.55;N.append(y/np.linalg.norm(y));K.append(np.clip(c*((1.10,1.) if x==0 else (1.,1.) if x>0 else (.90,1.))[0],0,1))
    f=[];side=[];e=[];S=len(ts)-1
    for i in range(S):
        for k in(0,1):
            p=i*3+k;q4=[[p,p+1,p+4],[p,p+4,p+3]];f+=q4;side+=[1,1];g=float(np.interp((i+.5)/S,np.linspace(0,1,len(E)),E)) if len(E)>1 else float(E[0]);e+=[g,g]
            if not one: f+=[[x[0],x[2],x[1]] for x in q4];side+=[-1,-1];e+=[g,g]
    v=np.array(v);f=np.array(f);N=np.array(N);K=np.array(K);side=np.array(side);z=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]])@n
    return M(v,f,K[f].mean(1),wrow(r,len(v),b),np.array(e),80,N[f]*(side*(1 if z>0 else -1))[:,None,None],K[f])
def vane(r,a,d,up,L,w,cols,b,edge=None,bend=0,cuts=(),em=0,one=True,sweep=0,wide=(.34,.78,1.,1.,.86,.52,0.)):
    """острое перо: опахало сходится в кончик, по краю разрывы бородок (cuts: сторона и место), кромка светлее стержня. sweep уводит кончик вбок, bend отгибает его от тела"""
    a=V(*a);d=V(*d);d=d/np.linalg.norm(d);s=np.cross(d,V(*up));s/=np.linalg.norm(s);n=np.cross(s,d);C=np.array([hexc(x) for x in cols]);ed=C*1.5 if edge is None else np.array([hexc(x) for x in np.atleast_1d(edge)])
    at=np.linspace(0,1,len(wide));R=[(t,1.,1.) for t in(0,.14,.32,.52,.72,.88,1.)]
    for sd,t in cuts: R=[q for q in R if abs(q[0]-t)>.045 or q[0] in(0,1)]+[(t-.004,1.,1.),(t+.004,.58 if sd<0 else 1.,.58 if sd>0 else 1.)]
    R.sort();v=[];N=[];K=[]
    for t,l,g in R:
        p=float(np.interp(t,at,wide));q=a+d*L*t+n*bend*L*t*t+s*sweep*L*t*t;c,e=[np.array([np.interp(t*(len(Z)-1),np.arange(len(Z)),Z[:,i]) for i in range(3)]) for Z in(C,ed)]
        for x,h,k in((-l,-.04,e),(0,.24,c),(g,-.04,c*.55+e*.25)): v.append(q+s*w*p*x+n*w*h*min(1,p*1.3));y=n+s*np.sign(x)*.50;N.append(y/np.linalg.norm(y));K.append(np.clip(k,0,1))
    f=[];side=[]
    for i in range(len(R)-1):
        for k in(0,1):
            p=i*3+k;q4=[[p,p+1,p+4],[p,p+4,p+3]] if i<len(R)-2 else [[p,p+1,i*3+4]];f+=q4;side+=[1]*len(q4)
            if not one: f+=[[x[0],x[2],x[1]] for x in q4];side+=[-1]*len(q4)
    v=np.array(v);f=np.array(f);N=np.array(N);K=np.array(K);side=np.array(side);return M(v,f,K[f].mean(1),wrow(r,len(v),b),np.full(len(f),float(em)),80,N[f]*side[:,None,None],K[f])
def horn(r,P,rs,cols,bone,n=8,rings=7,wave=.05):
    """рог по кривой: сечение не перекручивается, даже когда рог закручен назад, валики мягкие, к кончику светлеет"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.linspace(0,1,len(P));K=rings*2+1;u=np.linspace(0,1,K)**.92;S=CubicSpline(t,P);C=S(u);D=S(u,1);q=np.interp(u,t,rs)*np.where(np.arange(K)%2==0,1-wave,1+wave);q[-1]=min(rs[-1],.004);a=np.arange(n)*2*np.pi/n;x=np.cross(D[0],V(0,0,1.));G=[];H=[];Z=np.array([hexc(c) for c in cols])
    for i in range(K):
        d=D[i]/np.linalg.norm(D[i]);x=x-d*(x@d);x/=np.linalg.norm(x);y=np.cross(d,x);G.append([C[i]+(x*np.cos(e)+y*np.sin(e))*q[i] for e in a]);c=np.array([np.interp(u[i]*(len(Z)-1),np.arange(len(Z)),Z[:,k]) for k in range(3)])*(1.05 if i%2 else .86);H.append([c]*n)
    m=sheet(r,np.array(G),np.array(H),bone,crease=80);w=m.v[m.f].mean(1);c=C[np.linalg.norm(w[:,None]-C[None],axis=2).argmin(1)]
    if (m.nn.mean(1)*(w-c)).sum()<0: m=sheet(r,np.array(G),np.array(H),bone,crease=80,flip=True)
    return m
