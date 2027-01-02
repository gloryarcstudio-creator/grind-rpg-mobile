"""Слоистые скалы пустыни: терракота, абрикос, кирпич, между ними тонкие сливовые и сливочные прослойки.
Скала это поле расстояний. Твёрдый пласт выпуклый и расколот на глыбы, у каждого пласта свои трещины, мягкий утоплен. Граница пласта прорезана в сетке, поэтому полоса ровная.
На уступах песок, у подножия намёт, в щелях розетки сочных листьев, на арке висят плети с малиновыми цветами.
strata.py [имена]; потом etch.py, shades.py (sandrock, pillar), matter.py, trim.py, press.py, как у canyon.py."""
from canyon import *
TC,AP,BR,PL,CR,RS=0xD27A46,0xE39C58,0xB4512F,0x86405A,0xF2C886,0xC96A52
SANDY=0xF0D09A
def beds(lo,hi,h,rng,first=0,hard=(BR,TC,AP,RS,TC,AP),soft=(CR,PL,CR,PL)):
    """пласты снизу вверх: низ, верх, вынос, цвет. Твёрдые толстые, между ними мягкие тонкие, внутри толстых ещё тонкая цветная жилка без выноса"""
    o=[];y=lo;k=first
    while y<hi:
        t=h*rng.uniform(.75,1.35);c=hard[k%len(hard)];e=rng.uniform(.65,1.)
        if t>h*.95: a=t*rng.uniform(.52,.70);v=h*.13;o+=[(y,y+a,e,c,k),(y+a,y+a+v,e,soft[k%2],k),(y+a+v,y+t,e,c,k)]
        else: o.append((y,y+t,e,c,k))
        y+=t;t=h*rng.uniform(.28,.46);o.append((y,y+t,-rng.uniform(.55,1),soft[k%len(soft)],k+.5));y+=t;k+=1
    return o
def carve(f,lo,hi,cell,tris,seed,h=.30,ledge=.10,tilt=(.05,.03),joint=.10,rough=.03,foot=.25,crease=34,step=.80,blur=.45,keen=.75,dust=.62,first=0,hard=(BR,TC,AP,RS,TC,AP),soft=(CR,PL,CR,PL),top=SANDY,deep=0x6A2A3C,low=None,worn=(1.28,.10)):
    rng=np.random.default_rng(seed);lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    warp=lambda p:p[:,1]+p[:,0]*tilt[0]+p[:,2]*tilt[1]+(noise(p,(.8,.0,.8),seed+1)-.5)*h*.9
    L=beds(lo[1]-.4,hi[1]+.4,h,rng,first,hard,soft);u=warp(G);a=np.array([q[0] for q in L]);b=np.array([q[1] for q in L])
    K=sorted({q[4] for q in L});A=np.array([min(q[0] for q in L if q[4]==k) for k in K]);Z=np.array([max(q[1] for q in L if q[4]==k) for k in K]);E_0=np.array([next(q[2] for q in L if q[4]==k) for k in K])      # жилка не делит пласт
    i=np.clip(np.searchsorted(A,u)-1,0,len(K)-1);q=np.clip((u-A[i])/(Z[i]-A[i]),0,1);z=q**3/(q**3+(1-q)**3);P=G.copy();P[:,1]+=step*(A[i]+(Z[i]-A[i])*z-u)
    d=f(P);gy=np.gradient(f(G).reshape(n),cell,axis=1).ravel();wall=np.clip(1.25-np.abs(gy)*1.35,0,1);e=E_0[i]
    out=np.where(e>0,e*(1-np.abs(2*q-1)**4*.75),e*np.clip(4*np.minimum(q,1-q),0,1)**.5)                       # твёрдый пласт выпуклый, мягкий желобом
    R=G.copy();R[:,1]=i*3.37;big=noise(R,(1.25,1.,1.25),seed+2);r=1-np.abs(2*noise(R,(1.55,1.,1.55),seed+3)-1)       # у каждого пласта свои глыбы и трещины
    k=np.clip(.35+1.1*big,.2,1.25);d=d-out*ledge*k*(.25+.75*wall)+np.clip((r-.86)/.14,0,1)**1.5*joint*wall*(e>0)+(noise(G,(3.1,2.4,3.1),seed+4)-.5)*2*rough*(.35+.65*wall)-(big-.5)*ledge*1.3*wall*(e>0)
    D=gaussian_filter(d.reshape(n),blur);v,t,_,_=measure.marching_cubes(D,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    c=trimesh.Trimesh(v,t,process=False).split(only_watertight=False);c=[q for q in c if len(q.faces)>200] or c;v=np.vstack([q.vertices for q in c]);o=np.cumsum([0]+[len(q.vertices) for q in c]);t=np.vstack([q.faces+o[i] for i,q in enumerate(c)])
    for ag in(3,5,7,9):
        if len(t)>tris*1.05: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);at=lambda p,F=D:map_coordinates(F,((p-lo)/cell).T,order=1,mode='nearest')
    E_=gaussian_filter(D,keen);GR=np.gradient(E_,cell);g=np.stack([at(v,q) for q in GR],1);k=at(v)[:,None]*g/((g*g).sum(1)[:,None]+1e-6);v=v-np.clip(k,-cell*.5,cell*.5)
    a=a.copy()                                                                # цвет меняется не на самой полке, а чуть дальше неё, иначе край зубчатый
    for k in range(len(L)):
        if L[k][2]<0:
            a[k]+=h*.07
            if k+1<len(L): a[k+1]-=h*.07
    for k in range(1,len(L)):
        if lo[1]<a[k]<hi[1]+.3: v,t=cleave(v,t,warp(v)-a[k],.003)
    g=np.stack([at(v,q) for q in GR],1);ar=trimesh.triangles.area(v[t]);t=t[ar>1e-6];m=solid(RG,v,t,TC,B,0,crease)
    N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;g=g*(np.sign((g[t]*N[:,None]).sum()) or 1)
    p=v[t].reshape(-1,3);F_=np.repeat(N,3,0);nn=g[t].reshape(-1,3);k=np.clip((.45-(nn*F_).sum(1))/.4,0,1)[:,None];nn=nn*(1-k)+F_*k;nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;m.nn=nn.reshape(-1,3,3)
    ao=np.mean([np.clip(at(p+nn*s)/s,0,1) for s in(.06,.14,.30,.5)],0);ed=np.mean([np.clip(1+at(p-nn*s)/s,0,1) for s in(.05,.10)],0);y=np.clip(p[:,1]/hi[1],0,1)
    w=np.repeat(warp(v)[t].mean(1),3);i=np.clip(np.searchsorted(a,w)-1,0,len(L)-1);HC=np.array([hexc(q[3]) for q in L]);C=HC[i]*(.90+.20*noise(p,(1.1,.9,1.1),seed+8))[:,None]*(.80+.26*np.clip(y*1.5,0,1))[:,None]
    C=C*np.interp(nn[:,1],(-.6,-.1,.45,.85),(.74,.95,1.0,1.10))[:,None]
    C=C*(1-(1-ao)[:,None]*.50)+hexc(deep)*((1-ao)[:,None]*.30)                                                        # в щелях тень уходит в сливовый
    g=(np.clip((ed-.44)*2.2,0,.8)*np.clip((ao-.45)*5,0,1))[:,None];C=C*(1-g)+np.minimum(C*worn[0]+worn[1],1)*g                 # стёртое ребро светлее своего пласта
    g=(np.clip((nn[:,1]-.62)*3.4,0,1)*np.clip(2.6*noise(p,(1.1,1.,1.1),seed+5)-.95,0,1)*np.clip(ao*1.6-.4,0,1)*dust)[:,None];C=C*(1-g)+hexc(top)*g
    g=(np.clip(1-p[:,1]/foot,0,1)*.55)[:,None];C=C*(1-g)+(hexc(SANDY)*.90 if low is None else hexc(low))*g;m.cc=np.clip(C,0,1).reshape(-1,3,3);m.field=(at,GR);m.cells=(D,lo,cell)
    def rift(p):      # насколько точка сидит в трещине между глыбами, 0..1
        j=np.clip(np.searchsorted(A,warp(p))-1,0,len(K)-1);R=p.copy();R[:,1]=j*3.37;r=1-np.abs(2*noise(R,(1.55,1.,1.55),seed+3)-1);return np.clip((r-.84)/.16,0,1)*(E_0[j]>0)
    m.rift=rift;m.crest=p;m.bed=(HC[i].reshape(-1,3,3),np.array([q[2] for q in L])[i].reshape(-1,3),ao.reshape(-1,3));return m
def scree(rng,L,tone='top'):
    """обломки тех же пластов"""
    o=[]
    for j,(x,z,q) in enumerate(L):
        for _ in range(9):
            try: m=PR.boulder((x,q*.36,z),(q,q*.62,q*.85),(TC,AP,BR)[j%3],int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=9)[0];break
            except Exception: pass
        m.fc=np.clip(m.fc*rng.uniform(.95,1.12),0,1);o.append(m)
    return o
def dune(c,r,h,seed,turn=0.,n=26,m=5):
    """намёт песка у подножия: пологий с одной стороны, по нему рябь"""
    rng=np.random.default_rng(seed);a=np.arange(n)*2*np.pi/n;w=1+.16*np.sin(a*2+seed)+.09*np.sin(a*5+seed*2.3);v=[];C=[]
    for k in range(m+1):
        q=k/m;y=h*(np.cos(q*np.pi)*.5+.5)-.02;R=w*q*(1+.22*np.cos(a-turn)*(1-q*.4));v.append(np.c_[c[0]+np.cos(a)*r[0]*R,y+.018*np.sin(q*17+np.cos(a*2))*(1-q)*(q>0),c[1]+np.sin(a)*r[1]*R]);C.append(np.tile(hexc(SANDY)*(1.0-.10*q),(n,1)))
    v=np.vstack(v);t=[];
    for k in range(m):
        for j in range(n): p,q,x,z=k*n+j,k*n+(j+1)%n,(k+1)*n+(j+1)%n,(k+1)*n+j;t+=[(p,q,x),(p,x,z)] if k else [(p,x,z)]
    return solid(RG,v,np.array(t),SANDY,B,0,60)
def leafy(c,N,L,W,cols,rng,n=7,lift=.5,tip=.30):
    """розетка сочных листьев: толстый лист домиком, кончик светлее"""
    N=np.array(N,float)/np.linalg.norm(N);a=np.cross(N,(0,0,1.) if abs(N[2])<.8 else (1.,0,0));a/=np.linalg.norm(a);b=np.cross(N,a);c=np.array(c,float);v=[];f=[];C=[];f0=rng.uniform(0,6)
    for q,(nn,l,up) in enumerate(((n,1.,lift),(n-2,.72,lift+.55),(max(3,n-4),.45,lift+1.3))):
        for j in range(nn):
            t=f0+q*.5+j*2*np.pi/nn+rng.uniform(-.12,.12);d=np.cos(t)*a+np.sin(t)*b;s=np.cross(N,d);D=d+N*up;D/=np.linalg.norm(D);U=np.cross(D,s);U=U if U@N>0 else -U;ll=L*l*rng.uniform(.9,1.1);ww=W*l;o=len(v)
            v+=[c+D*ll*.04,c+D*ll*.55+s*ww+U*ll*.06,c+D*ll*.50-U*ww*.25,c+D*ll*.55-s*ww+U*ll*.06,c+D*ll+U*ll*.16,c+D*ll*.5+U*ww*.45-U*ww*.55];f+=[(o,o+1,o+2),(o,o+2,o+3),(o+2,o+1,o+4),(o+3,o+2,o+4)]
            k=hexc(cols[1])*(.86+.14*q);z=hexc(cols[2]);x=hexc(cols[0]);C+=[(x,k,k*.9),(x,k*.9,k),(k*.9,k,z),(k,k*.9,z)]
    v=np.array(v);f=np.array(f);N_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);w=(N_@N)<0;f[w]=f[w][:,[0,2,1]];C=np.array(C);C[w]=C[w][:,[0,2,1]];m=solid(RG,v,f,cols[1],B,0,70);m.cc=np.clip(C,0,1);return m
def crevices(m,rng,n,y=(.12,9),ny=(.35,.9),apart=.5):
    """места для растений: пологий уступ у стены"""
    V_=m.v[m.f];c=V_.mean(1);N=np.cross(V_[:,1]-V_[:,0],V_[:,2]-V_[:,0]);a=np.linalg.norm(N,axis=1);N/=a[:,None]+1e-9;ok=np.where((N[:,1]>ny[0])&(N[:,1]<=ny[1]+.1)&(c[:,1]>y[0])&(c[:,1]<y[1])&(a>.0008))[0];o=[]
    for i in rng.permutation(ok):
        if all(np.linalg.norm(c[i]-q[0])>apart for q in o): o.append((c[i],N[i]))
        if len(o)==n: break
    return o
AGAVE=(0x2E6E58,0x4FA47A,0xB6E4A0);DUSK=(0x5A4A78,0x6FA08C,0xF08CA0)
def greens(m,rng,n,L=.17,**k): return [leafy(c+N*.01,N*.5+np.array([0,.5,0])+np.array([N[0],0,N[2]])*.4,L*rng.uniform(.8,1.2),L*.20,(AGAVE,DUSK)[j%3==1],rng) for j,(c,N) in enumerate(crevices(m,rng,n,**k))]
def low():
    """широкая скала: плечо повыше, плечо пониже, между ними промоина"""
    s=S();rng=np.random.default_rng(1);g,h,e=gauge(9200,15),gauge(9211,13),gauge(9220,13)
    f=lambda p:smin(smin(egg(p,(-.26,.46,-.08),(.82,.96,.76),g),egg(p,(.52,.22,.16),(.66,.64,.70),h),.05),egg(p,(-.10,.05,.62),(.60,.34,.44),e),.05)
    m=carve(f,(-1.45,-.12,-1.2),(1.5,1.75,1.4),.036,4600,41,.30,.085,(.09,-.05),first=1);return put(s,[m,dune((.35,.62),(.95,.55),.17,3,1.2),dune((-.75,.35),(.55,.5),.13,7,2.6)]+greens(m,rng,4)+scree(rng,((-.98,.66,.17),(1.14,-.50,.16),(1.05,.80,.10)),tone='top'),'sandrock0',.5)
def twin():
    """два столба разного роста, ветер подточил их снизу"""
    s=S();rng=np.random.default_rng(2);g,h,e=gauge(9231,14),gauge(9240,12),gauge(9251,13)
    f=lambda p:smin(smin(smin(tube(p,(-.26,-.2,-.06),(-.18,1.0,-.02),.62,.42,g),egg(p,(-.20,1.42,.0),(.62,.50,.56),h),.10),smin(tube(p,(.50,-.2,.30),(.54,.46,.30),.44,.30,e),egg(p,(.55,.76,.30),(.45,.34,.43),g),.08),.05),egg(p,(.05,.0,.10),(.92,.30,.72),h),.08)
    m=carve(f,(-1.25,-.12,-1.1),(1.35,2.1,1.2),.036,4600,42,.29,.085,(-.06,.08),first=2);return put(s,[m,dune((.15,.62),(.85,.5),.16,5,1.6)]+greens(m,rng,4)+scree(rng,((-.80,.62,.17),(.98,-.44,.15))),'sandrock1',.5)
def tall():
    """останец в два роста: подточенная шея, тяжёлая голова, рядом младший брат"""
    s=S();rng=np.random.default_rng(3);g,h,e,q=gauge(9300,15),gauge(9311,14),gauge(9302,13),gauge(9313,12)
    def f(p):
        a=smin(tube(p,(0,-.3,0),(.08,1.7,.02),1.16,.60,g),tube(p,(.08,1.7,.02),(-.02,2.7,0),.60,.62,h),.12);a=smin(a,egg(p,(-.04,3.18,.0),(1.02,.78,.92),h),.14);b=smin(tube(p,(.94,-.2,.56),(1.0,.9,.54),.56,.34,e),egg(p,(1.02,1.24,.54),(.54,.42,.50),q),.10);return smin(a,b,.08)
    m=carve(f,(-1.6,-.12,-1.6),(1.85,4.25,1.6),.055,5600,43,.52,.14,(.08,-.05),.17,.04,foot=.4,first=0);return put(s,[m,dune((-.3,1.0),(1.1,.6),.24,9,1.6)]+greens(m,rng,6,.24,apart=.8)+scree(rng,((-1.10,.84,.25),(1.50,-.24,.19))),'pillar0',.7)
ROSY=(0xB01E6E,0xE0408E,0xFFA8CC)
def vines(m,rng,roots,long,drop=.9):
    """плети: стебель переваливает через край и висит, по нему листья, к концу малиновые цветы из трёх лепестков"""
    at,GR=m.field;o=[];V_=[];F_=[];C=[]
    def leaf(c,d,u,L,W,a,b):
        k=len(V_);s=np.cross(d,u);s/=np.linalg.norm(s)+1e-9;V_.extend([c,c+d*L*.5+s*W,c+d*L,c+d*L*.5-s*W]);F_.extend([(k,k+1,k+2),(k,k+2,k+3)]);a,b=hexc(a),hexc(b);C.extend([(a,(a+b)/2,b),(a,b,(a+b)/2*.9)])
    for j,(x,z,side) in enumerate(roots):
        ys=np.linspace(m.v[:,1].max()+.1,1.2,120);p=np.c_[np.full(120,x),ys,np.full(120,z)];d=at(p);i=int(np.argmax(d<0));c=p[i]+[0,.02,0];P=[c];dirn=np.array([rng.uniform(-.25,.25),0,side]);L=long*rng.uniform(.75,1.2)
        for k in range(int(L/.07)):
            q=c+dirn*.07/np.linalg.norm(dirn);free=at(q[None])[0]
            for _ in range(4):
                v=at(q[None])[0]
                if v<.03: g=np.array([at(q[None],w)[0] for w in GR]);g/=np.linalg.norm(g)+1e-9;q=q+g*(.03-v)
            fall=at((q-[0,.06,0])[None])[0]
            if fall>.05: dirn=dirn*.55+np.array([rng.uniform(-.12,.12),-1,side*.10])*.45
            c=q;P.append(c)
            if c[1]<1.35: break
        P=np.array(P)
        if len(P)<6: continue
        o.append(rod(RG,[V(*q) for q in P[::2]],list(np.linspace(.022,.007,len(P[::2]))),0x6A4A34,B,5))
        for k in range(1,len(P)):
            q=k/len(P);t=P[k]-P[k-1];t/=np.linalg.norm(t)+1e-9;n_=5 if q>.2 else 7
            for _ in range(n_):
                r=rng.normal(size=3);r[2]+=side*.7;r[1]+=.35;r/=np.linalg.norm(r);c0=P[k]+r*rng.uniform(.02,.13)*(1.25-.5*q)+np.array([0,.03,0])
                if at((c0+r*.05)[None])[0]<.01: r=np.array([r[0]*.4,.7,side*.6]);r/=np.linalg.norm(r)
                if rng.random()<.30+.62*q:
                    u=np.cross(r,t);u/=np.linalg.norm(u)+1e-9;w=np.cross(r,u);z=rng.uniform(.085,.125);a0=rng.uniform(0,6);a,b=((0x8E1C62,0xF0509A),(0xA82878,0xFF86BE),(0x9A1848,0xF03C78))[int(rng.integers(3))]
                    for h in range(3): e=np.cos(a0+h*2.094)*u+np.sin(a0+h*2.094)*w+r*.55;leaf(c0,e/np.linalg.norm(e),r,z,z*.42,a,b)
                else: leaf(c0,r,t,rng.uniform(.10,.16),.040,0x2F6A34,0x7CC25A)
    v=np.array(V_);f=np.array(F_);C=np.array(C);g=solid(RG,np.vstack([v,v]),np.vstack([f,f[:,::-1]+len(v)]),0x4E8A3E,B,0,70);g.cc=np.clip(np.concatenate([C,C[:,::-1]*.86]),0,1);return o+[g]
def gate():
    """арка: ветер выел скалу насквозь, под ней проходит отряд; через верх перевешиваются цветущие плети"""
    s=S();rng=np.random.default_rng(4);P=[(-2.95,-.3,.12),(-2.74,1.25,.02),(-1.85,2.50,-.10),(-.45,2.98,-.02),(1.05,2.92,.10),(2.25,2.30,.06),(2.80,1.10,-.06),(2.98,-.3,-.12)];Rr=(.80,.60,.58,.50,.46,.50,.56,.78);g=[gauge(9400+k,14) for k in range(9)];h=gauge(9421,13)
    def f(p):
        d=tube(p,P[0],P[1],Rr[0],Rr[1],g[0])
        for k,(a,b,x,y) in enumerate(zip(P[1:-1],P[2:],Rr[1:],Rr[2:])): d=smin(d,tube(p,a,b,x,y,g[k+1]),.08)
        return smin(smin(d,egg(p,(-1.10,3.12,-.04),(1.45,.56,.64),h),.14),egg(p,(-3.10,.0,.60),(.70,.62,.62),g[8]),.10)
    m=carve(f,(-4.1,-.12,-1.25),(4.05,4.05,1.6),.06,7600,44,.46,.12,(.05,.04),.15,.04,foot=.4,first=1)
    return put(s,[m,dune((-2.7,.85),(1.0,.5),.22,4,1.6),dune((2.9,.5),(.85,.55),.20,8,1.2)]+greens(m,rng,5,.24,y=(.12,2.0),apart=.9)+vines(m,rng,((-1.9,.12,1),(-1.45,.18,1),(-1.05,.10,1),(-.6,.16,1),(1.5,.15,1),(1.9,.12,1),(-1.3,-.15,-1),(.9,-.12,-1)),1.5)+scree(rng,((-2.1,.72,.22),(3.62,.55,.16),(1.95,-.50,.13))),'root0',.7)
def cap():
    """каменный гриб: тяжёлая шапка на тонкой ноге"""
    s=S();rng=np.random.default_rng(5);g,h=gauge(9500,14),gauge(9511,15)
    f=lambda p:smin(smin(tube(p,(0,-.3,.05),(.10,1.25,0),.76,.38,g),tube(p,(.10,1.25,0),(.16,2.0,0),.38,.56,g),.08),egg(p,(.22,2.40,0),(1.22,.60,1.06),h),.12)
    m=carve(f,(-1.4,-.12,-1.45),(1.95,3.3,1.55),.05,5000,45,.40,.11,(.10,-.06),.14,.04,foot=.4,first=3);return put(s,[m,dune((-.1,.75),(.9,.5),.18,6,1.5)]+greens(m,rng,5,.20,apart=.7)+scree(rng,((.90,.70,.22),(1.08,.15,.12))),'root2',.7)
ALL=dict(sandrock0=low,sandrock1=twin,pillar0=tall,root0=gate,root2=cap)
def run(n): return ALL[n]()
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(run,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-1100:])
