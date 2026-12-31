"""Что вырастает из земли от ударов: плиты вздыбленной земли, каменные клыки, друзы льда, корни, терновник, лунные осколки, упавшая звезда.
Раньше это были плоские треугольники, а стоят они в самой середине экрана. Здесь кусок земли высечен из формулы: у плиты трещины сверху,
пласты и камешки на изломе, у ямы раскалённый край; клыки высечены тем же weather, что скалы каменоломни; у кристаллов стёртые рёбра;
у корней кора жгутами. Имена, размеры и альфа (когда кусок появится, см. EmberBloom.shader) прежние, код игры не менялся.
OUT=models ruptures.py [имена], потом press.py env/ИМЯ. Проба: OUT=/tmp/k289."""
import sys,os
ART=os.path.dirname(os.path.abspath(__file__))
from strikes import *
import strikes as OLD
from canyon import weather
from hewn import noise
from facets import gem
from scipy.ndimage import gaussian_filter,map_coordinates
from skimage import measure
import fast_simplification
H=hexc
def lay_(s,m,al,k=1.):
    """кладёт кусок со своими нормалями и цветом"""
    al=np.broadcast_to(np.asarray(al,float),(len(m.v),));nn=corner_normals(m.v,m.f,m.cr) if m.nn is None else np.where(np.isnan(m.nn),corner_normals(m.v,m.f,m.cr),m.nn) if np.isnan(m.nn).any() else m.nn;cc=np.repeat(m.fc[:,None],3,1) if m.cc is None else np.where(np.isnan(m.cc),m.fc[:,None],m.cc);key={}
    for i,f in enumerate(m.f):
        q=[]
        for j,c in enumerate(f):
            col=np.clip(cc[i,j]*k,0,1);kk=(c,*np.round(nn[i,j]*9).astype(int),*np.round(col*36).astype(int))
            if kk not in key: key[kk]=len(s.v);s.v.append(m.v[c]);s.n.append(nn[i,j]);s.c.append(col);s.a.append(al[c])
            q.append(key[kk])
        s.t.append(q)
def moved(m,A,at,mirror=False):
    """копия куска: A — матрица 3×3, at — куда. mirror меняет сторону треугольников"""
    A=np.asarray(A,float);N=np.linalg.inv(A).T;q=M(m.v@A.T+np.asarray(at,float),m.f,m.fc,m.w,m.em,38,m.nn@N.T,m.cc);q.nn/=np.linalg.norm(q.nn,axis=2,keepdims=True)+1e-9
    if np.linalg.det(A)<0: q.f=q.f[:,::-1];q.nn=q.nn[:,::-1];q.cc=q.cc[:,::-1]
    return q
def frame(x,y,z): return np.stack([x,y,z],1)
def bake(f,lo,hi,cell,tris,paint,blur=.5,sharp=.55):
    """сетка по формуле f: света и нормали берутся из самой формулы, цвет даёт paint(точка, нормаль, открытость, острота ребра)"""
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);D=f(G).reshape(n);D=gaussian_filter(D,blur) if blur else D
    v,t,_,_=measure.marching_cubes(D,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    c=max(trimesh.Trimesh(v,t,process=False).split(only_watertight=False),key=lambda q:len(q.faces));v,t=np.array(c.vertices),np.array(c.faces)
    for ag in(3,5,7,9):
        if len(t)>tris*1.05: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);at=lambda p,F=D:map_coordinates(F,((p-lo)/cell).T,order=1,mode='nearest');E_=gaussian_filter(D,.8);gr=[q for q in np.gradient(E_,cell)];g=np.stack([at(v,q) for q in gr],1);k=at(v)[:,None]*g/((g*g).sum(1)[:,None]+1e-6);v=v-np.clip(k,-cell*.5,cell*.5)
    ar=trimesh.triangles.area(v[t]);t=t[ar>1e-7];N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    p=v[t].reshape(-1,3);F_=np.repeat(N,3,0);mid=np.repeat(v[t].mean(1),3,0);q=p*.86+mid*.14;nn=np.stack([at(q,x) for x in gr],1);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;k=np.clip((sharp-(nn*F_).sum(1))/.35,0,1)[:,None];nn=nn*(1-k)+F_*k;nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    s_=cell*3;ao=np.mean([np.clip(at(p+nn*r)/r,0,1) for r in(s_,s_*2.2,s_*4)],0);ed=np.mean([np.clip(1+at(p-nn*r)/r,0,1) for r in(s_*.6,s_*1.2)],0);C=np.clip(paint(p,nn,ao,ed),0,1)
    return M(v,t,C.reshape(-1,3,3).mean(1),wrow(RG,len(v),B),np.zeros(len(t)),30,nn.reshape(-1,3,3),C.reshape(-1,3,3))
def mixc(C,c,w): w=np.clip(np.asarray(w,float),0,1)[:,None];return C*(1-w)+(H(c) if np.ndim(c)==0 else c)*w
def poly2(p,P):
    """расстояние на плоскости до выпуклого многоугольника P"""
    d=np.full(len(p),-1e9);c=P.mean(0)
    for a,b in zip(P,np.roll(P,-1,0)): e=b-a;n=np.array([e[1],-e[0]])/np.linalg.norm(e);n=n if n@(a-c)>0 else -n;d=np.maximum(d,(p-a)@n)
    return d
# ---------- плиты вздыбленной земли ----------
def slab(i,hot=False,tris=430):
    """кусок земли: длина 1 вдоль x от ямы наружу, полуширина около .5, верх у нуля, снизу рваный ком"""
    rng=np.random.default_rng(3100+i);w0,w1=rng.uniform(.26,.36),rng.uniform(.42,.54);P=np.array([(0,-w0),(rng.uniform(.30,.5),-w0-rng.uniform(.10,.2)),(rng.uniform(.80,.92),-w1),(1.03,-w1*rng.uniform(.1,.5)),(rng.uniform(.93,1.06),w1*rng.uniform(.3,.7)),(rng.uniform(.70,.85),w1),(rng.uniform(.25,.4),w0+rng.uniform(.08,.16)),(0,w0)])
    c0=P.mean(0);sd=3100+i*17;pl=poly2
    # трещины по верху: ломаные от середины к краям
    L=[];m0=c0+rng.uniform(-.10,.10,2)
    for k in range(3):
        a=k*2.1+rng.uniform(-.4,.4);q=m0;R_=[q]
        for _ in range(4): a+=rng.uniform(-.5,.5);q=q+np.array([np.cos(a),np.sin(a)])*rng.uniform(.13,.19);R_.append(q)
        L.append(R_)
    def crack(p):
        d=np.full(len(p),9.)
        for R_ in L:
            for j,(a,b) in enumerate(zip(R_[:-1],R_[1:])): e=b-a;t=np.clip(((p-a)@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(p-a-t[:,None]*e,axis=1)+.004*j)
        return d
    G=[(np.array([rng.uniform(.05,1.),0,0]),0) for _ in range(0)];peb=[]
    for k in range(11):      # камешки торчат из излома
        e=int(rng.integers(len(P)));t=rng.uniform(.1,.9);q=P[e]*(1-t)+P[(e+1)%len(P)]*t;y=-rng.uniform(.07,.26);q=c0+(q-c0)*(1+y*.55);peb.append((np.array([q[0],y,q[1]]),rng.uniform(.030,.062)*np.array([1.,.8,1.1])))
    stones=lambda p:np.min([(np.linalg.norm((p-c)/r,axis=1)-1)*r.min() for c,r in peb],0)
    layer=lambda p:p[:,1]+(noise(p,(2.2,0,2.2),sd+3)-.5)*.10+p[:,2]*.06
    def f(p):
        q=np.c_[p[:,0],p[:,2]];d=pl(q,P)+(noise(p,(5,2.,5),sd)-.5)*.04-p[:,1]*.42;y=layer(p);d=d+.020*np.sin(y*46)*(y<-.03)+.018*(noise(p,(14,9,14),sd+1)-.5)*2*(p[:,1]<-.02)
        top=.030*(noise(p,(4,1,4),sd+2)-.5)*2-.060*np.exp(-(crack(q)/.022)**2)+.02*np.clip(1-np.abs(pl(q,P))/.12,0,1)*(-1);u=p[:,1]-top;r=np.linalg.norm(q-c0,axis=1);low=-(p[:,1]+.36-.20*np.clip(r/.6,0,1)**1.5+(noise(p,(6,0,6),sd+5)-.5)*.16)
        k=.022;d=np.logaddexp(np.logaddexp(d/k,u/k),low/k)*k;return np.minimum(d,stones(p))
    def paint(p,nn,ao,ed):
        q=np.c_[p[:,0],p[:,2]];top=np.clip((nn[:,1]-.45)*3.2,0,1)*(p[:,1]>-.07);y=layer(p);C=np.array([np.interp(y,(-.34,-.24,-.235,-.15,-.145,-.055,-.05,.02),[H(c)[j] for c in(0x4A382C,0x5E4836,0x7C6248,0x866A4E,0x64493A,0x6E5240,0x4A382E,0x5A4638)]) for j in range(3)]).T
        C=C*(.86+.28*noise(p,(9,14,9),sd+6))[:,None];T=H(0xA48C6E)*(.80+.40*noise(p,(5,5,5),sd+7))[:,None]*(.93+.14*noise(p,(17,17,17),sd+8))[:,None];C=C*(1-top[:,None])+T*top[:,None]
        C=mixc(C,0x3A2A22,np.exp(-(crack(q)/.030)**2)*.85*top);C=mixc(C,0xA39A8E,(stones(p)<.006)*.9);C=mixc(C,0xD8C4A0,np.clip((ed-.45)*2.1,0,.65)*np.clip(ao*1.4-.3,0,1)*np.where(p[:,1]>-.08,1,.45));C=C*(.50+.50*ao)[:,None]
        if hot:
            t=np.clip(1-p[:,0]/.34,0,1)*np.clip((-.02-p[:,1])/.10,0,1)*(nn[:,1]<.5);ram=np.stack([np.interp(p[:,1],(-.36,-.18,-.04),[H(c)[j] for c in(0xFFC23A,0xFF7A1C,0xC83A10)]) for j in range(3)],1);C=mixc(C,ram,t*(.55+.9*(noise(p,(13,9,13),sd+9)>.45)));w=np.exp(-(crack(q)/.026)**2)*top*np.clip(1.5-p[:,0]/.36,0,1);C=mixc(C,0xE8561A,w*1.1);C=mixc(C,0xFFC24A,np.clip(w-.62,0,1)*2.4)
        return C
    return bake(f,(-.16,-.50,-.72),(1.22,.10,.72),.026,tris,paint,.3,.90)
def facet(U,O,bev):
    """выпуклая глыба из плоскостей точно по граням: U — нормали, O — вынос, bev — какие из плоскостей фаски. Возвращает треугольники, нормали и чья грань"""
    from scipy.spatial import HalfspaceIntersection,ConvexHull
    from scipy.optimize import linprog
    r=linprog([0,0,0,-1],A_ub=np.c_[U,np.ones(len(U))],b_ub=O,bounds=[(None,None)]*3+[(0,None)]);h=HalfspaceIntersection(np.c_[U,-O],r.x[:3]);P=h.intersections;P=np.array(sorted({tuple(np.round(p,5)) for p in P}));T=[];W=[]
    for i,(u,o) in enumerate(zip(U,O)):
        on=P[np.abs(P@u-o)<2e-4]
        if len(on)<3: continue
        c=on.mean(0);a=np.cross(u,[1,0,0] if abs(u[0])<.8 else [0,1,0]);a/=np.linalg.norm(a);b=np.cross(u,a);k=np.argsort(np.arctan2((on-c)@b,(on-c)@a));on=on[k]
        for q in range(1,len(on)-1): T.append((on[0],on[q],on[q+1]));W.append(i)
    T=np.array(T);W=np.array(W);ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);T,W=T[ar>1e-7],W[ar>1e-7];return T,U[W],W
def bevels(U,O,wide,near=lambda x,y:True,rng=None):
    """фаски между соседними плоскостями"""
    B_=[];P_=[]
    for x in range(len(U)):
        for y in range(x):
            d=U[x]@U[y]
            if near(x,y) and d>-.35: m=U[x]+U[y];L=np.linalg.norm(m);B_.append(m/L);P_.append((O[x]+O[y])/L-wide*(rng.uniform(.6,1.3) if rng is not None else 1)*np.sqrt(max(.01,(1-d)/2)))
    return np.array(B_),np.array(P_)
def hard(T,N,C):
    """треугольники со своими нормалями и цветом -> кусок"""
    n=len(T);return M(T.reshape(-1,3),np.arange(n*3).reshape(-1,3),C.mean(1),wrow(RG,n*3,B),np.zeros(n),30,np.repeat(N[:,None],3,1),np.clip(C,0,1))
def tooth(i):
    """каменный клык высотой 1 и шириной около .5, чуть наклонён к +x: три тёсаных осколка с ровными гранями, светлыми фасками и сколотой вершиной, как глыбы самого голема"""
    rng=np.random.default_rng(3200+i);sg=rng.choice((-1,1));L=[];o_=[]
    for c,r,top,lean,n in((V(-.03,0,0),.235,rng.uniform(1.0,1.14),(rng.uniform(.06,.16),rng.uniform(-.06,.06)),5),(V(.09,0,sg*.22),.165,rng.uniform(.50,.72),(rng.uniform(.12,.26),sg*rng.uniform(.10,.22)),5),(V(-.14,0,-sg*.20),.130,rng.uniform(.32,.46),(-.08,-sg*.16),4)):
        a=(np.arange(n)+rng.uniform(-.22,.22,n))*2*np.pi/n+rng.uniform(0,6);inn=rng.uniform(.34,.78,n)*r/top;N=np.c_[np.cos(a),inn,np.sin(a)];q=1/np.linalg.norm(N,axis=1);U=N*q[:,None];O=rng.uniform(.88,1.08,n)*r*q;w=rng.uniform(0,6)
        for ang,k,h in((w,.62,.80),(w+2.4,.80,.90)): u=np.array([np.cos(ang)*np.sqrt(1-k*k),k,np.sin(ang)*np.sqrt(1-k*k)]);U=np.r_[U,u[None]];O=np.r_[O,u[1]*top*h]
        B_,P_=bevels(U,O,.036,lambda x,y:x>=n or (x-y) in(1,n-1),rng);m=len(U);U=np.r_[U,B_,[[0,-1,0]]];O=np.r_[O,P_,[.12]];T,N,W=facet(U,O,None);T[:,:,0]+=lean[0]*T[:,:,1]+c[0];T[:,:,2]+=lean[1]*T[:,:,1]+c[2];S_=np.array([[1,0,0],[lean[0],1,lean[1]],[0,0,1.]]);N=N@np.linalg.inv(S_).T;N/=np.linalg.norm(N,axis=1)[:,None]
        y=np.clip(T[:,:,1],0,1);C=np.stack([np.interp(y,(0,.14,.55,1.),[H(z)[j] for z in(0x453226,0x6E533C,0x9A7A56,0xBE9F74)]) for j in range(3)],-1)*(rng.uniform(.88,1.12,len(U))[W]*np.interp(N[:,1],(-.4,0,.5,1),(.70,.94,1.10,1.22)))[:,None,None];b=((W>=m)&(W<len(U)-1))[:,None]*np.interp(y,(0,.18,.7),(.06,.40,.66));C=C*(1-b[...,None])+H(0xF6E2B8)*b[...,None];L.append((T,N,C));o_.append((U,O,lean,c))
    out=[]
    for k,(T,N,C) in enumerate(L):      # тень там, где осколок уходит в соседний
        sh=np.ones(T.shape[:2])
        for j,(U,O,lean,c) in enumerate(o_):
            if j!=k: z=T+N[:,None]*.02-c;z=np.stack([z[...,0]-lean[0]*T[...,1],T[...,1],z[...,2]-lean[1]*T[...,1]],-1);sh*=.55+.45*np.clip((z@U.T-O).max(-1)/.12,0,1)
        out.append(hard(T,N,C*sh[...,None]*(.55+.45*np.clip(T[...,1:2]/.25,0,1))))
    return M.join(out)
def gauge_(seed,n):
    from dunes import gauge
    return gauge(seed,n)
def lump(i):
    """обломок размером 1: тёсаный камешек со светлыми фасками"""
    rng=np.random.default_rng(3300+i);U=rng.normal(size=(8,3));U/=np.linalg.norm(U,axis=1)[:,None]
    for _ in range(30):      # разводим грани равномерно
        d=U[:,None]-U[None];U=U+.08*(d/(np.linalg.norm(d,axis=2)[...,None]**3+.05)).sum(1);U/=np.linalg.norm(U,axis=1)[:,None]
    O=rng.uniform(.80,1.,8);B_,P_=bevels(U,O,.12,lambda x,y:U[x]@U[y]>-.1);T,N,W=facet(np.r_[U,B_],np.r_[O,P_],None);k=np.array([1.,.72,.86])*rng.uniform(.9,1.1,3);T=T*k;N=N/k;N/=np.linalg.norm(N,axis=1)[:,None]
    y=np.clip(T[:,:,1:2]/1.5+.5,0,1);C=H(0x6A4F3A)*(1-y)+H(0xB4966C)*y;b=(W>=8)[:,None,None]*.62;C=C*(1-b)+H(0xF0DAB0)*b;return hard(T,N,C*(.45+.55*np.clip(T[:,:,1:2]*1.1+1,0,1)))
_M={}
def got(k,fn,*a):
    if (k,a) not in _M: _M[(k,a)]=fn(*a)
    return _M[(k,a)]
def basis(up,out):
    y=unit(up);x=unit(out-y*(out@y));return x,y,np.cross(x,y)
def spike(s,rng,c,d,t,h,w,late,lean=(.25,.5),k=1.):
    """клык на месте c, смотрит в сторону d"""
    i=int(rng.integers(6));o=unit(V(0,1,0)+d*rng.uniform(*lean)+t*rng.uniform(-.2,.2));x,y,z=basis(o,d);sg=rng.choice((-1,1));m=moved(got('tooth',tooth,i),frame(x*w*2.,y*h,z*w*2.*sg),c-V(0,.03,0));lay_(s,m,RISE(late),k*rng.uniform(.92,1.08))
def crumb(s,rng,c,r,late,k=1.,tone=None):
    i=int(rng.integers(6));a=turn(rng.uniform(0,360)).as_matrix();b=R.from_euler('xz',rng.uniform(-25,25,2),degrees=True).as_matrix();m=moved(got('lump',lump,i),a@b*(r*rng.uniform(.85,1.15,3))[None],c)
    if tone is not None: m.cc=np.clip(m.cc/H(0x957D61)*H(tone),0,1)
    lay_(s,m,RISE(late),k*rng.uniform(.82,1.12))
def cleft(s,rng,a,r0,l=6,wide=.05,reach=.21,col=0x2A1F1B):
    """трещина: ломаная от врага наружу с обрывом света по краю"""
    q=a;P=[V(np.cos(q),0,np.sin(q))*r0+V(0,.016,0)]
    for j in range(l): q+=rng.uniform(-.55,.55)*.6;q+=(a-q)*.5;P.append(P[-1]+V(np.cos(q),0,np.sin(q))*reach*rng.uniform(.85,1.15))
    v=[];c=[]
    for j,p in enumerate(P):
        g=unit(P[min(j+1,l)]-P[max(j-1,0)]);o=V(-g[2],0,g[0])*(wide*(1-(j/l)**1.4)*min(1,.12+j*.75)+.002);v+=[p-o*1.55,p-o*.8,p+o*.8,p+o*1.55];c+=[H(0x8E775C),H(col),H(col)*.7,H(0x5C4836)]
    f=[]
    for j in range(l):
        for k in range(3): i=4*j+k;f+=[[i,i+1,i+5],[i,i+5,i+4]]
    v=np.array(v);f=np.array(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1];f[n<0]=f[n<0][:,::-1];m=M(v,f,np.array(c)[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,np.tile(V(0,1,0),(len(f),3,1)),np.array(c)[f]);lay_(s,m,CREEP(np.repeat(np.linspace(0,1,l+1),4)))
def rocks():
    """вздыбленная земля: клыки встают один за другим, между ними обломки, от врага бегут трещины"""
    s=S();rng=np.random.default_rng(2204);n=8
    for k in range(n):
        a=k*2*np.pi/n+rng.uniform(-.12,.12);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);big=k%2==1;h=rng.uniform(.80,1.0) if big else rng.uniform(.46,.60);late=k/n*.8;spike(s,rng,d*rng.uniform(.74,.84),d,t,h,rng.uniform(.29,.36) if big else rng.uniform(.26,.33),late,(.36,.60))
        for j in range(3): q=a+rng.uniform(-.34,.34);r=rng.uniform(.62,1.22);crumb(s,rng,V(np.cos(q)*r,.02,np.sin(q)*r),rng.uniform(.045,.10),rng.uniform(0,.7))
        cleft(s,rng,a+.39,.42)
    return s.save('hit_rock',1.)
def big_stones():
    """каменный венец вокруг удара молота: клыки смотрят наружу"""
    s=S();rng=np.random.default_rng(2213)
    for i,a,far in spread(20,2.2,3.7):
        d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);late=(far-2.2)/1.5*.7+rng.uniform(0,.1);spike(s,rng,d*far,d,t,rng.uniform(.70,1.18),rng.uniform(.26,.36),late,(.3,.7))
        for j in range(2): q=a+rng.uniform(-.16,.16);r=far+rng.uniform(-.4,.45);crumb(s,rng,V(np.cos(q)*r,.03,np.sin(q)*r),rng.uniform(.07,.15),late+.15)
    return s.save('big_stones',1.)
def big_crag():
    """кусок каменной гряды: из таких складывается трещина голема. Вдоль z от -.8 до .8: по обе стороны разлома земля встаёт плитами, между ними толстые клыки"""
    s=S();rng=np.random.default_rng(2214);X=V(1,0,0);Z=V(0,0,1);U=V(0,1,0)
    for i in range(6):
        sd=-1 if i%2 else 1;z=-.66+i*.265+rng.uniform(-.05,.05);late=i/6*.7
        if i%3==1: spike(s,rng,X*sd*rng.uniform(.10,.22)+Z*z,unit(X*sd+Z*.4),Z,rng.uniform(.95,1.22),rng.uniform(.34,.42),late,(.12,.40));continue
        d=unit(X*sd+Z*rng.uniform(-.45,.45));q=rng.uniform(.75,1.12);L=rng.uniform(.52,.70);x_=d*np.cos(q)+U*np.sin(q);y_=U*np.cos(q)-d*np.sin(q);z_=np.cross(x_,y_);m=moved(got('slab',slab,int(rng.integers(5)),False),frame(x_*L,y_*L*1.15,z_*L*rng.uniform(1.0,1.25)*rng.choice((-1,1))),d*rng.uniform(.30,.44)+Z*z+U*(L*.5*np.sin(q)-.10));lay_(s,m,RISE(late),rng.uniform(.94,1.08))
    for i in range(9): z=rng.uniform(-.8,.8);crumb(s,rng,X*rng.choice((-1,1))*rng.uniform(.45,.85)+Z*z+V(0,.02,0),rng.uniform(.06,.14),(z+.8)/1.6*.8)
    return s.save('big_crag',1.)
def bed(s,rng,r,n=130,hot=True):
    """взрытая земля под плитами: рваное тёмное пятно, от него во все стороны трещины, у середины в щелях жар"""
    a=np.arange(n)*2*np.pi/n+rng.uniform(-.4,.4,n)*np.pi/n;spike=(np.arange(n)%9==0)|(np.arange(n)%17==4);R0=np.where(spike,rng.uniform(1.08,1.46,n),.90+.08*np.sin(a*5+1)+.05*np.sin(a*9)+rng.uniform(-.05,.05,n))*r;v=[V(0,.050,0)];c=[H(0x2E221B)];t=[0.]
    for q,k in((.30,0x32251D),(.62,0x3E2E24),(.88,0x513D2F),(1.,0x6B5440)):
        rr=R0*q if q<.9 else R0;base=np.minimum(R0,r*.92)*q if q<.95 else R0;v+=[V(np.cos(b)*x,.050,np.sin(b)*x) for b,x in zip(a,base)];c+=[H(k)*rng.uniform(.85,1.15) for _ in range(n)];t+=list(np.clip(base/(r*1.46),0,1)*.9)
    f=[[0,1+(i+1)%n,1+i] for i in range(n)]
    for j in range(3):
        for i in range(n): p,q=1+j*n+i,1+j*n+(i+1)%n;f+=[[p,q,q+n],[p,q+n,p+n]]
    v=np.array(v);f=np.array(f);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1];f[g<0]=f[g<0][:,::-1];c=np.array(c);lay_(s,M(v,f,c[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,np.tile(V(0,1,0),(len(f),3,1)),c[f]),CREEP(np.array(t)))
    if hot:
        for k in range(9):
            a0=k*2*np.pi/9+rng.uniform(-.3,.3);far=rng.uniform(.55,1.);P=fissure(s,rng,a0,r*.02,r*.085*far,.030*r**.5)
            for j in (3,5): fissure(s,rng,a0+rng.choice((-1,1))*rng.uniform(.7,1.1),0,r*.045*far,.018*r**.5,4,P[j])
def fissure(s,rng,a,r0,reach,wide,l=9,at=None):
    """раскалённая щель в дне ямы"""
    q=a;P=[V(np.cos(q),0,np.sin(q))*r0+V(0,.060,0) if at is None else at]
    for j in range(l): q+=rng.uniform(-1.,1.);q+=(a-q)*.4;P.append(P[-1]+V(np.cos(q),0,np.sin(q))*reach*rng.uniform(.8,1.2))
    v=[];c=[]
    for j,p in enumerate(P): g=unit(P[min(j+1,l)]-P[max(j-1,0)]);o=V(-g[2],0,g[0])*(wide*(1-(j/l)**1.5)*min(1,.55+j*.3)*rng.uniform(.6,1.25)+.002);v+=[p-o,p,p+o];c+=[H(0xC23A10),H(0xFFB43A)*(1-j/l*.3),H(0xC23A10)]
    f=[]
    for j in range(l):
        for k in range(2): i=3*j+k;f+=[[i,i+1,i+4],[i,i+4,i+3]]
    v=np.array(v);f=np.array(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1];f[n<0]=f[n<0][:,::-1];c=np.array(c);lay_(s,M(v,f,c[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,np.tile(V(0,1,0),(len(f),3,1)),c[f]),RISE(.0));return P
def crater(name,rings,seed,crumbs):
    """яма от кулака: кольца плит встают от середины наружу, внутренний край уходит вниз, наружный задран. rings: (сколько, от, до, высота, раскалены ли)"""
    s=S();rng=np.random.default_rng(seed);far=max(r[2] for r in rings)
    bed(s,rng,far*.98)
    for k,(n,r0,r1,h,hot) in enumerate(rings):
        o=rng.uniform(0,6.28)
        for i in range(n):
            a=o+(i+rng.uniform(-.12,.12))*2*np.pi/n;w=rng.choice((.76,.96,1.12,1.24))*rng.uniform(.94,1.06);d=V(np.cos(a),0,np.sin(a));lift=h*rng.uniform(.55,1.30);L=(r1-r0)*w;q=np.arctan2(lift,L);x=d*np.cos(q)+V(0,np.sin(q),0);y=V(0,np.cos(q),0)-d*np.sin(q);z=np.cross(x,y);tw=R.from_rotvec(x*rng.uniform(-.34,.34)).as_matrix();wide=(r0+r1)/2*np.pi/n*rng.uniform(.80,1.0)*2*w**.4;sg=rng.choice((-1,1))
            m=moved(got('slab',slab,int(rng.integers(5)),bool(hot)),tw@frame(x*L*1.04,y*L*.92,z*wide*sg),d*r0*w**.5+V(0,.02*far,0));lay_(s,m,RISE(k/len(rings)*.62+rng.uniform(0,.16)),rng.uniform(.93,1.07))
    for i in range(crumbs): q=i*2.39996;r=far*rng.uniform(.35,1.18);crumb(s,rng,V(np.cos(q)*r,.03,np.sin(q)*r),rng.uniform(.045,.115)*(.75+.25*far),rng.uniform(.1,.8))
    return s.save(name,1.)
def big_dent(): return crater('big_dent',[(7,.40,1.12,.62,True)],2260,14)
def big_quake(): return crater('big_quake',[(8,.78,1.74,.86,True),(12,1.86,2.88,.82,False)],2261,34)
# ---------- лёд и луна ----------
ICES=(0x1E63B4,0x3F9FE6,0x9ADCFF,0xE8F9FF)
MOONS=(0x34509E,0x6F92EC,0xB9CEFF,0xF4F8FF)
def spire(s,rng,c,ax,h,w,late,cols,n=6,edge=0xF6FDFF,tip='point'):
    """кристалл со стёртыми рёбрами: острый, корень глубокого цвета"""
    ax=unit(ax);m=gem(RG,rng,c-ax*.14,ax,h+.14,w,cols,n=n,edge=edge,face=.20,flat=.92,tip=tip,glint=.6,at=(0,.12,.62,.80,1.) if tip=='point' else None,rs=(.80,1.,.90,.72,.03) if tip=='point' else None);lay_(s,m,RISE(late))
def rime(s,rng,c,r,late,n=7,col=0xEAF8FF,root=0x8CC6F0):
    """звезда инея по земле: перистые лучи"""
    v=[];f=[];cc=[];o=rng.uniform(0,6.28)
    for i in range(n):
        a=o+i*2*np.pi/n+rng.uniform(-.2,.2);e=V(np.cos(a),0,np.sin(a));p=V(-e[2],0,e[0]);l=r*rng.uniform(.6,1.);b=len(v);v+=[c-p*r*.07,c+p*r*.07,c+e*l*.45+p*r*.045,c+e*l*.45-p*r*.045,c+e*l];cc+=[H(root)]*2+[H(col)]*3;f+=[[b,b+1,b+2],[b,b+2,b+3],[b+3,b+2,b+4]]
        for g in(-1,1):
            for t in(.35,.62): b=len(v);q=c+e*l*t;w=unit(e*.75+p*g);v+=[q-e*r*.035,q+e*r*.045,q+w*l*(.40-.28*t)];cc+=[H(root)*.5+H(col)*.5]*2+[H(col)];f.append([b,b+1,b+2])
    v=np.array(v)+V(0,.022,0);f=np.array(f);n_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1];f[n_<0]=f[n_<0][:,::-1];cc=np.array(cc);lay_(s,M(v,f,cc[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,np.tile(V(0,1,0),(len(f),3,1)),cc[f]),RISE(late))
def drift(s,rng,c,r,late,col=0xF2F9FF,low=0x9CC4E8):
    """горка снега у корня друзы"""
    n=9;a=np.arange(n)*2*np.pi/n;k=1+rng.uniform(-.16,.16,n);v=[c+V(0,r*.42,0)];cc=[H(col)]
    for q,y in((.55,.33),(1.,-.05)): v+=[c+V(np.cos(b)*r*q*z,r*y,np.sin(b)*r*q*z) for b,z in zip(a,k)];cc+=[H(col)*.7+H(low)*.3 if y>0 else H(low)]*n
    f=[[0,1+(i+1)%n,1+i] for i in range(n)]
    for i in range(n): j=(i+1)%n;f+=[[1+i,1+j,1+n+j],[1+i,1+n+j,1+n+i]]
    v=np.array(v);f=np.array(f);mid=c-V(0,r,0);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=(g*(v[f].mean(1)-mid)).sum(1)<0;f[b]=f[b][:,::-1];cc=np.array(cc);lay_(s,M(v,f,cc[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),80,None,cc[f]),RISE(late))
def druse(s,rng,c,d,t,h,w,late,lean=(.12,.40),n=3):
    """друза: большой кристалл, у корня малые и снег"""
    spire(s,rng,c,V(0,1,0)+d*rng.uniform(*lean)+t*rng.uniform(-.2,.2),h,w,late,ICES);g=rng.choice((-1,1));spire(s,rng,c+t*g*w*1.15+d*.05,V(0,1,0)+d*rng.uniform(.3,.6)+t*g*rng.uniform(.4,.7),h*rng.uniform(.42,.60),w*.58,late+.1,ICES,5)
    if n>2: spire(s,rng,c-t*g*w*1.0+d*.09,V(0,1,0)+d*rng.uniform(.5,.8)-t*g*.6,h*.36,w*.46,late+.16,ICES,5,tip='blade')
    drift(s,rng,c+V(0,.0,0)+d*w*.4,w*1.55,late)
def ice():
    """ледяные иглы: семь друз выбивает из земли одну за другой по кругу, под ними звёзды инея"""
    s=S();rng=np.random.default_rng(2201);n=7
    for k in range(n):
        a=k*2*np.pi/n+rng.uniform(-.10,.10);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);c=d*rng.uniform(.76,.88);h=(1.16,.76,.98)[k%3]*rng.uniform(.92,1.08);late=k/n;w=rng.uniform(.115,.145)
        spire(s,rng,c,V(0,1,0)+d*rng.uniform(.30,.48)+t*rng.uniform(-.12,.12),h,w,late,ICES)
        for g in(1,-1): spire(s,rng,c+t*g*rng.uniform(.13,.18)+d*.05,V(0,1,0)+d*rng.uniform(.4,.7)+t*g*rng.uniform(.45,.75),h*rng.uniform(.42,.60),rng.uniform(.060,.080),late+.12,ICES,5)
        spire(s,rng,c+d*.17,V(0,.75,0)+d,h*.36,.055,late+.2,ICES,5,tip='blade');drift(s,rng,c+d*.04,.21,late);rime(s,rng,c+d*.06,.42,late,6)
    return s.save('hit_ice',1.)
def field(name,n,lo,hi,h,seed):
    """ледяное поле: друзы бегут от середины наружу"""
    s=S();rng=np.random.default_rng(seed)
    for i,a,far in spread(n,lo,hi): d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);c=d*far;late=(far-lo)/(hi-lo)*.75+rng.uniform(0,.12);druse(s,rng,c,d,t,h*rng.uniform(.70,1.18),rng.uniform(.135,.19),late,n=2+i%2);rime(s,rng,c,rng.uniform(.45,.62),late,6)
    return s.save(name,1.)
def big_ring(): return field('big_ring',34,3.6,7.4,1.18,2210)
def big_frost(): return field('big_frost',20,.5,3.,1.0,2211)
def big_moon():
    """упавшие лунные осколки торчат из земли кустом, вокруг лучами легла лунная пыль"""
    s=S();rng=np.random.default_rng(2232);spire(s,rng,V(0,0,0),V(.10,1,.06),1.30,.25,0,MOONS)
    for k in range(6):
        a=k*np.pi/3+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));big=k%2==0;spire(s,rng,d*(.26 if big else .40),V(0,1,0)+d*rng.uniform(.45,.85),(.88 if big else .50)*rng.uniform(.9,1.1),.150 if big else .092,.12+.1*k,MOONS,6 if big else 5,tip='point' if big else 'blade')
        for j in range(3): q=rng.uniform(0,6.28);r=rng.uniform(.35,.66);crumb(s,rng,V(np.cos(q)*r,.02,np.sin(q)*r),rng.uniform(.035,.08),rng.uniform(0,.4),1.,(0x8AA6E8,0x5E7CD0,0xC6D8FF)[j])
    rime(s,rng,V(0,0,0),1.05,.1,12,0xDCE8FF,0x7C9CF0);return s.save('big_moon',1.)
# ---------- корни и терновник ----------
def cable(P,W,n=8,ridge=.12,tw=5.,lobes=4,flat=1.):
    """жгут вдоль P: бороздки коры закручены. Возвращает точки, треугольники, место вдоль пути и глубину борозды"""
    P=np.array(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=unit(np.cross(T[0],V(.3,1,.2)));K=len(P);a=np.arange(n)*2*np.pi/n;v=[];g=[]
    for i in range(K): u=unit(u-T[i]*(u@T[i]));w=np.cross(T[i],u);b=np.cos(a*lobes/2*1.+i/(K-1)*tw) if lobes%2==0 else np.cos(a*lobes+i/(K-1)*tw);r=max(W[i],1e-3)*(1+ridge*b);v.append(P[i]+(np.cos(a)*r)[:,None]*u+(np.sin(a)*r*flat)[:,None]*w);g.append(b)
    v=np.vstack(v+[P[:1],P[-1:]]);g=np.r_[np.concatenate(g),0,1];f=[];A,B_=K*n,K*n+1
    for i in range(K-1):
        for j in range(n): p,q=i*n+j,i*n+(j+1)%n;f+=[[p,q,q+n],[p,q+n,p+n]]
    for j in range(n): q=(j+1)%n;f+=[[A,q,j],[B_,(K-1)*n+j,(K-1)*n+q]]
    return v,np.array(f),np.r_[np.repeat(np.arange(K)/(K-1),n),0,1],g
def ropec(v,f,t,g,stops,rng,deep=.42,moss=None):
    """цвет жгута: вдоль пути по stops, борозды темнее, сверху мох"""
    X=[q[0] for q in stops];C=np.stack([np.interp(t,X,[H(q[1])[j] for q in stops]) for j in range(3)],1);C=C*(1-deep*np.clip(.5-g*.7,0,1))[:,None]*rng.uniform(.92,1.08,len(v))[:,None];m=solid(RG,v,f,0xFFFFFF,B,0,70)
    n=np.array(trimesh.Trimesh(v,m.f,process=False).vertex_normals);C=C*(.72+.34*np.clip(n[:,1]*.5+.5,0,1))[:,None]*np.clip(.55+v[:,1]*1.6,.55,1)[:,None]
    if moss is not None: w=np.clip((n[:,1]-.35)*2.2,0,1)*np.clip(noise(v,(3.1,3.1,3.1),77)*2.6-1.0,0,1)*moss;C=mixc(C,0x7A9E34,w)
    m.cc=np.clip(C,0,1)[m.f];return m
def leaf3(s,p,d,up,L,W,col,al,vein=0xE4F2A0,droop=.25):
    """лист: пять пар точек по краю, сложен по жилке, кончик опущен, виден с обеих сторон"""
    d=unit(d);x=unit(np.cross(d,up));u=np.cross(x,d);T=(0,.18,.42,.70,1.);E=(.0,.62,1.,.66,.0);v=[];c=[];M_=[];hc=H(col)
    for t,e in zip(T,E):
        q=p+d*L*t+u*(L*(.16*np.sin(t*2.6)-droop*t*t));o=x*W*e;v+=[q-o+u*W*.35*e,q,q+o+u*W*.35*e];k=.72+.42*t;c+=[hc*k*.88,hc*k*.55+H(vein)*.40*k,hc*k*1.10]
    f=[]
    for i in range(4):
        for j in range(2): a=3*i+j;f+=[[a,a+1,a+4],[a,a+4,a+3]]
    v=np.array(v);f=np.array([q for q in f if len({tuple(np.round(v[k],6)) for k in q})==3]);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f[(n@u)<0]=f[(n@u)<0][:,::-1];c=np.clip(np.array(c),0,1);m=solid(RG,v,f,0xFFFFFF,B,0,50);m.f=f;m.cc=c[f];lay_(s,m,al);m=solid(RG,v-u*W*.05,f[:,::-1],0xFFFFFF,B,0,50);m.f=f[:,::-1];m.cc=np.clip(c*.62,0,1)[f[:,::-1]];lay_(s,m,al)
def thornlet(s,p,n,d,L,r,al,cols):
    v,f,tt=hose([p-d*r*.8-n*r*.3,p+n*L*.45+d*L*.06,p+n*L+d*L*.42],[r,r*.52,.0015],5);m=ramp(skin(v,f,60),cols,tt);lay_(s,m,al)
def smooth(P,K):
    from scipy.interpolate import CubicSpline
    P=np.array(P);t=np.linspace(0,1,len(P));return CubicSpline(t,P)(np.linspace(0,1,K))
def big_roots():
    """клубок корней: толстые плети вылезают из земли, гнутся к середине и закручиваются, на них шипы, мох и молодые листья"""
    s=S();rng=np.random.default_rng(2212)
    for i in range(13):
        h=rng.random();a=i*2.39996;inner=i<4;far=.8+h*.5 if inner else 1.9+h*1.1;Hh=(1.55 if inner else 1.2)*(.8+.5*h);K=13;e=V(np.cos(a),0,np.sin(a));side=V(-e[2],0,e[0])*rng.choice((-1,1));P=[]
        for k in range(K): u=k/(K-1);P.append(e*(far*(1-.42*u**1.6))+side*(.55*np.sin(u*2.6)*(.6+h*.6))+V(0,-.16+(Hh+.16)*np.sin(min(1,u*1.18)*np.pi/2)**.9-.30*max(0,u-.72)/.28*(u>.72),0)+V(*rng.uniform(-.03,.03,3)))
        g=unit(P[-1]-P[-2]);o=unit(side+V(0,-.4,0));P+=[P[-1]+g*.10*np.sin(q)+o*.10*(1-np.cos(q)) for q in(1.1,2.2,3.3)]      # кончик завит
        K=22;P=smooth(P,K);t=np.linspace(0,1,K);W=(.185 if inner else .15)*(1-.90*t**1.15)*(1+.10*np.sin(t*19+i))*(1+.55*np.exp(-(t/.07)**2));v,f,tt,gr=cable(P,W,9,.16,7.,3);lay_(s,ropec(v,f,tt,gr,((0,0x4A3222),(.3,0x7A5434),(.7,0xA2784A),(1,0xCFA866)),rng,.46,.9),CREEP(tt));T=np.gradient(P,axis=0)
        if inner or i%2:                                                   # тонкий корешок обвивает плеть
            q=np.linspace(.06,.74,20);ax=np.array([[np.interp(x,t,P[:,j]) for j in range(3)] for x in q]);Tn=np.gradient(ax,axis=0);Tn/=np.linalg.norm(Tn,axis=1)[:,None];b=np.cross(Tn,V(.2,.1,1.));b/=np.linalg.norm(b,axis=1)[:,None];c=np.cross(Tn,b);w=np.interp(q,t,W)*1.12;ph=q*17+i;L=ax+(b*np.cos(ph)[:,None]+c*np.sin(ph)[:,None])*w[:,None];v,f,tt,gr=cable(L,.034*(1-.7*np.linspace(0,1,20)),5,.0,0);lay_(s,ropec(v,f,tt,gr,((0,0x3E2A1C),(1,0x7E9A3C)),rng,.1),CREEP(q[0]+(q[-1]-q[0])*tt+.03))
        for j in range(3,K-5,2): d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*2.4),np.cos(j*2.4),.3)));thornlet(s,P[j]+n*W[j]*.8,n,d,.20,.045,CREEP(t[j]+.03),((0,0x7A5530),(.5,0xC09A62),(1,0xF2E4B6)))
        for j in(5,9,13,17):
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j+i),.4,np.cos(j+i))))
            for g in(1,-1): leaf3(s,P[j]+n*g*W[j]*.7,unit(n*g+d*.5+V(0,.3,0)),V(0,1,0),rng.uniform(.24,.34),.085,(0x5E9E36,0x7CBE46)[(j//4)%2],CREEP(t[j]+.06))
        for j in range(4): q=a+rng.uniform(-.16,.16);r=far+rng.uniform(-.25,.30);crumb(s,rng,V(np.cos(q)*r,.02,np.sin(q)*r),rng.uniform(.07,.15),rng.uniform(0,.3),1.,SOIL[j])
    return s.save('big_roots',1.)
def blossom(s,rng,c,al,k=1.):
    """цветок вереска: пять лепестков и жёлтая серёдка"""
    o=rng.uniform(0,6.28);up=unit(V(rng.uniform(-.3,.3),1,rng.uniform(-.3,.3)));x,y,z=basis(up,V(1,0,.2))
    for q in range(5):
        a=o+q*1.2566;e=x*np.cos(a)+z*np.sin(a);p=x*-np.sin(a)+z*np.cos(a);v=np.array([c+e*.012*k,c+(e*.058+p*.034+y*.034)*k,c+(e*.118+y*.050)*k,c+(e*.058-p*.034+y*.034)*k,c+(e*.060+y*.020)*k]);f=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]]);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f[(n@y)<0]=f[(n@y)<0][:,::-1];cc=np.array([H(0xFFF0FF),H(0xC77BFF),H(0x9448E0),H(0xD694FF),H(0xF2CCFF)])
        for ff,g in((f,1.),(f[:,::-1],.7)): m=solid(RG,v,ff,0xFFFFFF,B,0,60);m.f=ff;m.cc=np.clip(cc*g,0,1)[ff];lay_(s,m,al)
    v,f,tt=hose([c-y*.01,c+y*.03*k,c+y*.062*k],[.020*k,.024*k,.004],5);lay_(s,ramp(skin(v,f,60),((0,0xD88A1E),(1,0xFFE884)),tt),al)
def thorn():
    """терновник: шесть побегов с шипами и листьями выползают из земли по кругу и обвивают врага, на концах цветы вереска"""
    s=S();rng=np.random.default_rng(2200)
    for k in range(6):
        big=k%2==0;a0=k*np.pi/3+rng.uniform(-.12,.12);way=1 if k%3 else -1;Hh=rng.uniform(1.0,1.14) if big else rng.uniform(.62,.74);K=14;P=[]
        for i in range(K): u=i/(K-1);w=min(u,.76);a=a0+way*(1.25 if big else 1.0)*w;r=1.0+.12*np.sin(w*np.pi*1.3)-.42*w**2;P.append(V(np.cos(a)*r,-.10+(Hh+.10)*w**.82/.76**.82,np.sin(a)*r)+V(rng.uniform(-.012,.012),0,rng.uniform(-.012,.012)))
        i0=int(.76*(K-1));e=P[i0];g=unit(P[i0]-P[i0-1]);o=unit(-V(e[0],0,e[2]));cr=.15 if big else .11
        for i in range(i0+1,K): q=(i/(K-1)-.76)/.24*4.4;P[i]=e+g*np.sin(q)*cr*(1-.10*q)+(unit(o+V(0,.5,0)))*(1-np.cos(q))*cr*(1-.10*q)
        K=22;P=smooth(P,K);t=np.linspace(0,1,K);W=(.082 if big else .060)*(1-.84*t**1.2)*(1+.08*np.sin(t*31+k))*(1+.5*np.exp(-(t/.07)**2));v,f,tt,gr=cable(P,W,7,.10,6.,3);lay_(s,ropec(v,f,tt,gr,((0,0x4A3A22),(.12,0x35612A),(.50,0x4A9438),(.82,0x7CC043),(1,0xCFEB82)),rng,.36),CREEP(tt));T=np.gradient(P,axis=0)
        for j in range(3,K-6,2): d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*2.4),np.cos(j*2.4),.3)));thornlet(s,P[j]+n*W[j]*.8,n,d,.15 if big else .11,.030,CREEP(t[j]+.03),((0,0x5E8A34),(.5,0xB0C468),(1,0xF8F2CC)))
        for j in((5,9,13) if big else (5,10)):
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*1.7+k),.4,np.cos(j*1.7+k))))
            for g_ in(1,-1): leaf3(s,P[j]+n*g_*W[j]*.7,unit(n*g_+d*.55+V(0,.25,0)),V(0,1,0),rng.uniform(.18,.25),.060,(0x4E9A38,0x68B442)[j%2],CREEP(t[j]+.06))
        for j in range(2): blossom(s,rng,P[K-5-j*3]+V(0,.03,0),CREEP(t[K-5-j*3]+.05),1.05)
        for j in range(3): b_=a0+rng.uniform(-.24,.24);r=rng.uniform(.88,1.16);crumb(s,rng,V(np.cos(b_)*r,.015,np.sin(b_)*r),rng.uniform(.045,.085),rng.uniform(0,.25),1.,SOIL[j])
    return s.save('hit_thorn',1.)
# ---------- упавшая звезда ----------
def big_star():
    """упавшая звезда: глыба с оплавленной коркой, по трещинам светится жар"""
    rng=np.random.default_rng(2215);N=np.array(PR_fib(15))+rng.normal(size=(15,3))*.16;N/=np.linalg.norm(N,axis=1)[:,None];K=np.array([.98,.92,1.08]);pit=np.array(PR_fib(9))+rng.normal(size=(9,3))*.2;pit/=np.linalg.norm(pit,axis=1)[:,None];pr=rng.uniform(.13,.25,9)
    def seam(p): q=p/(np.linalg.norm(p,axis=1)[:,None]+1e-9);d=np.sort(-(q+(np.c_[noise(p,(3,3,3),41),noise(p,(3,3,3),42),noise(p,(3,3,3),43)]-.5)*.34)@N.T,1);return d[:,1]-d[:,0]
    def f(p):
        q=p/K;r=np.linalg.norm(q,axis=1);w=seam(p);u=q/(r[:,None]+1e-9);d=r-1-.10*(noise(p,(1.8,1.8,1.8),44)-.5)*2-.035*(noise(p,(6,6,6),45)-.5)*2+.13*np.exp(-(w/.075)**2)
        for a,z in zip(pit,pr): d=d+.10*np.exp(-(np.linalg.norm(u-a,axis=1)/z)**4)*(1)
        return d*.9
    def paint(p,nn,ao,ed):
        w=seam(p);C=H(0x5C4540)*(.72+.6*noise(p,(4,4,4),46))[:,None];C=mixc(C,0x8E6E5E,np.clip((ed-.45)*2.2,0,.7));C=C*(.5+.5*ao)[:,None];h=np.exp(-(w/.075)**2);C=mixc(C,0xE0521A,h*1.2);return mixc(C,0xFFD66A,np.clip((h-.55)*2.6,0,1))
    m=bake(f,(-1.3,-1.3,-1.4),(1.3,1.3,1.4),.052,1500,paint,.5);w=seam(m.v[m.f].mean(1));s=S();c=m.cc
    for g,(lo,hi) in enumerate(((0,.055),(.055,9))): pass
    al=np.where(seam(m.v)<.085,0.,1.);lay_(s,m,al);return s.save('big_star',1.)
def PR_fib(n):
    from props import fib
    return fib(n)
def buried(low=.52,k=.80,over=None):
    """то, что торчит из песка: хвост и верх спины самого Царя-скорпиона, взятые из его модели"""
    import lean
    b=open(os.path.join(ART,'models','king.bytes'),'rb').read();o=4;o+=1+b[o]+8;n=b[o];o+=1;L=[]
    for _ in range(n): l=b[o];L.append(b[o+1:o+1+l].decode());o+=1+l;o+=30+(28 if b[o+1]&2 else 0)
    _,_,P,sc,N,C,S_,T,_=lean.parse(b);own=np.array(L)[S_[np.arange(len(S_)),0]];P=P*sc*np.array([-1,1,1])*k-np.array([0,low*k,0]);N=N*np.array([-1,1,1]);t=np.char.startswith(own,'Tail')|(own=='Body');keep=t[T].all(1)&((P[T][:,:,1]-over(P[T].reshape(-1,3)).reshape(-1,3)).max(1)>-.05);T=T[keep][:,::-1];u,i=np.unique(T,return_inverse=True);return P[u],N[u],C[u],i.reshape(-1,3)
def mound():
    """вал песка, под которым ползёт Царь-скорпион, нос к +z: песок вспучен и осыпается рябью, корка перед ним встаёт плитами, позади борозда, наружу торчат верх спины и хвост"""
    s=S();rng=np.random.default_rng(2240);A,Q=64,49;Z0,Z1=-3.5,1.45
    wide=lambda z:np.where(z>0,1.42*np.sqrt(np.clip(1-(np.maximum(z,0)/Z1)**2,0,1)),(1.42-.80*(np.clip(-z,0,3.5)/3.5)**.8)*(1+.10*np.sin(z*2.3)))+.02
    def Hs(x,z):
        ax=np.minimum(1,np.abs(x)/wide(z));bulge=1.04*np.exp(-((z/np.where(z<0,.98,1.08))**2))*np.maximum(0,1-ax**1.9)**.95;fade=np.clip((-z-.3)/.8,0,1)*np.clip((z-Z0)/1.8,0,1);ridge=(.34*np.exp(-((ax-.64)/.21)**2)+.02)*fade;p=np.stack([x,0*x,z],-1).reshape(-1,3);n1=(noise(p,(1.7,1,1.7),61)-.5).reshape(x.shape);n2=(noise(p,(4.6,1,4.6),62)-.5).reshape(x.shape)
        rip=.030*np.sin(z*21+5*ax*np.sign(x)+n1*7)*np.clip(1.15-ax,0,1)*np.clip((1.25-np.abs(z+.4))*1.2,0,1);slip=-.05*np.clip(np.sin(x*8+n1*9)*.5+.2,0,1)*np.clip((ax-.35)*2.2,0,1)*np.clip(1.2-ax,0,1)*np.clip(1-np.abs(z)/1.4,0,1)
        return bulge+ridge+rip+slip+(n1*.22+n2*.07)*(1-ax**2)
    i,j=np.meshgrid(np.arange(A),np.arange(Q),indexing='ij');z=Z1+(Z0-Z1)*(i/(A-1.))**1.05;u=j/(Q-1.)*2-1;x=np.sign(u)*np.abs(u)**.92*wide(z);edge=(np.abs(u)>.985)|(i==0)|(i==A-1);y=np.where(edge,-.07,np.maximum(Hs(x,z),-.05));v=np.stack([x,y,z],-1).reshape(-1,3);f=[]
    for a in range(A-1):
        for c in range(Q-1): p=a*Q+c;f+=[[p,p+1,p+Q+1],[p,p+Q+1,p+Q]] if (a+c)%2 else [[p,p+1,p+Q],[p+1,p+Q+1,p+Q]]
    f=np.array(f);e=.02;nn=np.stack([-(Hs(x+e,z)-Hs(x-e,z))/(2*e),np.ones_like(x),-(Hs(x,z+e)-Hs(x,z-e))/(2*e)],-1).reshape(-1,3);nn/=np.linalg.norm(nn,axis=1)[:,None];g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1];f[g<0]=f[g<0][:,::-1]
    t=np.clip(v[:,1]/1.05,0,1);C=np.stack([np.interp(t,(0,.12,.45,1),[H(c)[q] for c in(0x9A6E3C,0xBC8C52,0xDCAE6E,0xF2D49C)]) for q in range(3)],1);cur=np.clip((Hs(x+.10,z)+Hs(x-.10,z)+Hs(x,z+.10)+Hs(x,z-.10)-4*Hs(x,z)).reshape(-1)*4.2,-1,1);C=C*(1-.50*np.clip(cur,0,1)+.16*np.clip(-cur,0,1))[:,None]*(.76+.28*nn[:,1])[:,None]*(.93+.14*noise(v,(6,6,6),63))[:,None]
    s.v+=list(v);s.n+=list(nn);s.c+=list(np.clip(C,0,1));s.a+=[1.]*len(v);s.t+=[list(q) for q in f]
    P,N,Cc,T=buried(over=lambda p:Hs(p[:,0],p[:,2])*((p[:,2]>Z0)&(p[:,2]<Z1)));o=len(s.v);sand=np.clip(1-(P[:,1]-Hs(P[:,0],P[:,2]))/.16,0,1)[:,None]*.75*(N[:,1:2]>-.2);cc=Cc[:,:3]/255.*(1-sand)+H(0xD9AC6E)*sand;s.v+=list(P);s.n+=list(N);s.c+=list(np.clip(cc,0,1));s.a+=list(np.where(sand[:,0]>.3,1.,Cc[:,3]/255.));s.t+=[list(q+o) for q in T]
    def tint(m,c): m.cc=np.clip(m.cc/H(0x957D61)*H(c),0,1);return m
    for k in range(13):                                  # корка встаёт дыбом перед носом и по бортам
        a=(k/12*2-1)*2.0+rng.uniform(-.08,.08);d=V(np.sin(a),0,np.cos(a));big=1-abs(a)/2.6;L=rng.uniform(.42,.60)*(.6+big*.7);q=rng.uniform(.55,.95);x_=d*np.cos(q)+V(0,np.sin(q),0);y_=V(0,np.cos(q),0)-d*np.sin(q);z_=np.cross(x_,y_);m=moved(got('slab',slab,int(rng.integers(5)),False),frame(x_*L,y_*L,z_*L*rng.uniform(.95,1.3)*rng.choice((-1,1))),V(d[0]*1.12,-.04,d[2]*1.10));lay_(s,tint(m,0xCFA066 if k%4 else 0x3AA79C),1.)
    for k in range(20): a=rng.uniform(-2.5,2.5);r=rng.uniform(1.35,1.80);lay_(s,tint(moved(got('lump',lump,k%6),turn(rng.uniform(0,360)).as_matrix()*rng.uniform(.05,.12),V(np.sin(a)*r,.03,np.cos(a)*r)),(0xD2A468,0xB98A50,0xE3BE84,0x9E7340)[k%4] if k%6 else 0xD9743A),1.)
    return s.save('mound0',1.)
NEW=dict(hit_rock=rocks,big_stones=big_stones,big_crag=big_crag,big_dent=big_dent,big_quake=big_quake,hit_ice=ice,big_ring=big_ring,big_frost=big_frost,big_moon=big_moon,big_roots=big_roots,hit_thorn=thorn,big_star=big_star,mound0=mound)
def one(n):
    try: return NEW[n]()
    except Exception as e:
        import traceback;return n+' ОШИБКА '+traceback.format_exc()[-600:]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:] or list(NEW)): print(r)
