"""Камни леса, карьера, перевала и пекла теми же пластами, что скалы пустыни (strata.py), у каждой земли свои цвета.
Мох и снег лежат покрывалом (blanket): поле камня поднимается вверх там, где над ним открытое небо, край круглый и свисает через уступ.
crags.py [имена]; потом lean.py env/ИМЯ, matter.py ИМЕНА, trim.py ИМЯ:6, press.py env/ИМЯ."""
from strata import *
from hewn import smax
from flora import fern
from props import mush
def blanket(m,h,seed,tris,cols,patch=None,side=.03,blur=1.0,reach=.55,wave=.25,least=.25,soft_=.9,grain=1.5):
    """покрывало: h толщина, patch доля занятых мест (None сплошь), cols низ края, середина, верх"""
    D,lo,cell=m.cells;n=D.shape;K=max(2,int(np.ceil(h/cell))+2);S=D.copy()
    G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*cell for i in range(3)],indexing='ij'),-1).reshape(-1,3);hh=h*(1-wave+2*wave*noise(G*[1,0,1],(1.7,1.,1.7),seed))
    if patch is not None: hh=hh*np.clip((noise(G*[1,0,1],(grain,1.,grain),seed+1)-(1-patch))*5,0,1)
    hh=hh.reshape(n)
    # сколько открытого неба над точкой: под карнизом снег не лежит
    air=D>-.01;sky=np.ones(n);top=np.full((n[0],n[2]),-1)
    for y in range(n[1]-1,-1,-1): sky[:,y,:]=np.where((top>=0)&(top-y>2),0.,1.);top=np.where(~air[:,y,:]&(top<0),y,top)
    sky=gaussian_filter(sky,(reach/cell*.35,.6,reach/cell*.35))
    for k in range(1,K+1): q=np.roll(D,k,axis=1);q[:,:k,:]=9.;y=k*cell;S=np.minimum(S,np.where(y<=hh*1.6,np.maximum(q-side,(y-hh*np.clip(sky*1.6-.5,0,1))*.9),9.))
    S=gaussian_filter(S,blur);grow=gaussian_filter(D-S,1.1);F_=gaussian_filter(smax(S,(side*1.2+least*min(h,.12)-grow)*soft_,.03),.9)
    v,t,_,_=measure.marching_cubes(F_,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    c=[q for q in trimesh.Trimesh(v,t,process=False).split(only_watertight=False) if np.sort(np.ptp(q.vertices,axis=0))[1]>.17]
    if not c: return None
    v=np.vstack([q.vertices for q in c]);o=np.cumsum([0]+[len(q.vertices) for q in c]);t=np.vstack([q.faces+o[i] for i,q in enumerate(c)])
    at=lambda p,F:map_coordinates(F,((p-lo)/cell).T,order=1,mode='nearest');GS=np.gradient(gaussian_filter(F_,.8),cell)
    t=t[at(v[t].mean(1),D)>-.075]                                                                       # что ушло в камень, не видно
    for ag in(3,5,7,9):
        if len(t)>tris*1.05: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);q=solid(RG,v,t,cols[1],B,0,80);p=v[t].reshape(-1,3);g=np.stack([at(p,x) for x in GS],1);g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);g=g*(np.sign((g.reshape(-1,3,3).mean(1)*N).sum()) or 1);q.nn=g.reshape(-1,3,3)
    u=np.clip(g[:,1],-1,1);a,b,c_=(hexc(x) for x in cols);z=np.clip((u-.05)/.55,0,1)[:,None];w=np.clip((u-.70)/.28,0,1)[:,None];C=a*(1-z)+b*z;C=C*(1-w)+c_*w;C=C*(.94+.12*noise(p,(3.,3.,3.),seed+4))[:,None];q.cc=np.clip(C,0,1).reshape(-1,3,3);q.top=(at,F_);return q
def sprout(rng,m,n,L,W,cols,y=.1,bend=.5,ny=.55,per=5):
    """пучки травинок на покрывале"""
    V_=m.v[m.f];N=np.cross(V_[:,1]-V_[:,0],V_[:,2]-V_[:,0]);a=np.linalg.norm(N,axis=1);N/=a[:,None]+1e-9;c=V_.mean(1);ok=np.where((N[:,1]>ny)&(c[:,1]>y))[0]
    if not len(ok): return []
    v=[];f=[];C=[]
    for i in rng.choice(ok,n,p=a[ok]/a[ok].sum()):
        o=c[i]-N[i]*.01
        for j in range(per):
            t=rng.uniform(0,6.28);d=np.array([np.cos(t),0,np.sin(t)]);s=np.cross(d,[0,1,0]);l=L*rng.uniform(.7,1.25);k=len(v);b=o+d*rng.uniform(0,.03);v+=[b-s*W,b+s*W,b+np.array([0,l*.6,0])+d*l*bend*.35+s*W*.7,b+np.array([0,l,0])*.95+d*l*bend];f+=[(k,k+1,k+2),(k,k+2,k+3)];x=hexc(cols[0]);z=hexc(cols[int(rng.integers(1,len(cols)))]);C+=[(x,x,(x+z)/2),(x,(x+z)/2,z)]
    v=np.array(v);f=np.array(f);C=np.array(C);g=solid(RG,np.vstack([v,v]),np.vstack([f,f[:,::-1]+len(v)]),cols[1],B,0,70);g.cc=np.clip(np.concatenate([C,C[:,::-1]*.9]),0,1);g.nn=np.tile(np.array([0,1.,0]),(len(g.f),3,1));return [g]
def bloom(rng,m,n,cols,r=.035,y=.2):
    """мелкие цветы на мху"""
    V_=m.v[m.f];N=np.cross(V_[:,1]-V_[:,0],V_[:,2]-V_[:,0]);a=np.linalg.norm(N,axis=1);N/=a[:,None]+1e-9;c=V_.mean(1);ok=np.where((N[:,1]>.5)&(c[:,1]>y))[0];v=[];f=[];C=[]
    if not len(ok): return []
    for i in rng.choice(ok,n):
        o=c[i]+np.array([0,rng.uniform(.03,.06),0]);col=hexc(cols[int(rng.integers(len(cols)))]);t0=rng.uniform(0,6);k=len(v);v.append(o+[0,.006,0])
        for j in range(5): t=t0+j*1.2566;v+=[o+r*np.array([np.cos(t-.42),.25,np.sin(t-.42)]),o+r*1.25*np.array([np.cos(t),.35,np.sin(t)]),o+r*np.array([np.cos(t+.42),.25,np.sin(t+.42)])];b=k+1+j*3;f+=[(k,b+1,b),(k,b+2,b+1)];C+=[(hexc(0xF6C23A),col,col),(hexc(0xF6C23A),col,col)]
    g=solid(RG,np.array(v),np.array(f),cols[0],B,0,70);g.cc=np.array(C);g.nn=np.tile(np.array([0,1.,0]),(len(f),3,1));return [g]
def icicles(rng,m,snow,n,L=(.12,.30),r=.026):
    """сосульки по краю снега, где под ним пусто"""
    at,_=m.field;V_=snow.v[snow.f].mean(1);N=np.cross(snow.v[snow.f[:,1]]-snow.v[snow.f[:,0]],snow.v[snow.f[:,2]]-snow.v[snow.f[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;ok=np.where((np.abs(N[:,1])<.55)&(V_[:,1]>.45)&(at(V_-[0,.14,0])>.02))[0];o=[];P=[]
    for i in rng.permutation(ok):
        c=V_[i]-N[i]*.012
        if any(np.linalg.norm(c-q)<.085 for q in P): continue
        P.append(c);l=rng.uniform(*L);q=rng.uniform(.8,1.3)*r;n_=6;a=np.arange(n_)*2*np.pi/n_;rg=lambda y,k:np.c_[c[0]+np.cos(a)*q*k,np.full(n_,c[1]+y),c[2]+np.sin(a)*q*k];g=loft(RG,[rg(.03,1.1),rg(-l*.35,.72),rg(-l*.75,.34),rg(-l,.04)],[0xE8F6FF,0xAEE0FA,0x7CC4EE],B,crease=70);o.append(g)
        if len(P)==n: break
    return o
# ---------- лес: серый валун под мхом ----------
WOOD=dict(hard=(0x8795A4,0x9CA8B0,0x7A889A,0xAAB0AE),soft=(0x56647A,0xC2A67E,0x56647A,0xA98C6A),top=0xC8CFC6,deep=0x2E3A58,low=0x6C7A46,worn=(1.20,.12))
MOSS=(0x3F6A2A,0x6FA238,0xB2D456)
def wood(i):
    s=S();rng=np.random.default_rng(9500+i);g=[gauge(9510+10*i+k,13) for k in range(4)]
    if i==0:
        f=lambda p:smin(smin(tube(p,(-.10,-.3,0),(-.06,.56,.02),.76,.48,g[0]),tube(p,(.46,-.3,-.20),(.50,.28,-.18),.50,.34,g[1]),.03),smin(tube(p,(.58,-.3,.42),(.58,.08,.42),.32,.22,g[2]),tube(p,(-.56,-.3,.50),(-.56,.04,.52),.28,.20,g[3]),.02),.02);lo,hi,t=(-1.1,-.12,-1.0),(1.2,1.45,1.0),(.24,-.10)
    else:
        f=lambda p:smin(smin(tube(p,(.10,-.3,-.04),(.16,.84,0),.70,.38,g[0]),tube(p,(-.40,-.3,.18),(-.42,.36,.20),.54,.34,g[1]),.13),smin(tube(p,(.62,-.3,.40),(.62,.10,.42),.32,.20,g[2]),tube(p,(-.10,-.3,.66),(-.10,.02,.68),.28,.20,g[3]),.02),.02);lo,hi,t=(-1.1,-.12,-.9),(1.15,1.6,1.1),(-.26,.14)
    m=carve(f,lo,hi,.032,3000,171+i,.28,.060,t,.085,.020,first=i,dust=.35,step=.6,**WOOD);ms=[m];b=blanket(m,.110,310+i,1700,MOSS,patch=.82,side=.018,blur=.9,least=.14)
    if b: ms+=[b]+sprout(rng,b,46,.085,.010,(0x4A7A2C,0x8ABF42,0xC6E26A))+bloom(rng,b,9,(0xFFFFFF,0xFFE9F2,0xFFD84A))
    s.mesh(ms,.5,dist=.5)
    if i==0: fern(s,-.34,.86,.62,rng);s.mesh(mush(V(.18,0,.80),1.3)+mush(V(.34,0,.88),.9)+mush(V(.05,0,.90),.75),.4)
    else: fern(s,.84,-.10,.58,rng);s.mesh(mush(V(-.62,0,.66),1.2)+mush(V(-.46,0,.76),.85),.4)
    return s.save(f'rock{i}')
# ---------- карьер: сланец с рыжими прослойками, в трещинах янтарь ----------
SLATY=dict(hard=(0x6484A4,0x7C9AB6,0x54728F,0x8FAAC0),soft=(0xC8743C,0x3A4E6A,0xE29A54,0x3A4E6A),top=0xAFC4D0,deep=0x22304E,low=0x6E7C6A,worn=(1.22,.13))
def quarrystone(i):
    s=S();rng=np.random.default_rng(216+i);g,h,e=gauge(9600+i,13),gauge(9610+i,12),gauge(9620+i,12)
    if i==0: f=lambda p:smin(egg(p,(-.18,.34,-.04),(.82,.86,.72),g),egg(p,(.50,.12,.26),(.54,.48,.54),h),.05);t=(.40,-.18);hi=(1.35,1.6,1.15);a=(.56,-.60,.17);L=((-.80,.56,.16),(.94,.62,.11))
    else: f=lambda p:smin(smin(tube(p,(-.10,-.2,-.05),(.10,1.14,.0),.62,.36,g),tube(p,(-.52,-.2,.20),(-.40,.64,.16),.44,.28,h),.05),egg(p,(.42,.06,.26),(.48,.38,.52),e),.05);t=(-.50,.18);hi=(1.2,1.85,1.05);a=(-.58,-.50,.16);L=((.86,-.36,.15),(-.10,.86,.12))
    m=carve(f,(-1.25,-.12,-1.1),hi,.034,3200,161+i,.27,.075,t,.085,.022,first=i,dust=.30,step=.55,**SLATY);o=[m];amber(rng,o,*a[:2],a[2]*1.35);amber(rng,o,a[0]*-.9,a[1]*-1.05,a[2]*.9);b=blanket(m,.100,330+i,1300,(0x3A6434,0x68983C,0xACCE54),patch=.72,side=.016,blur=.9,least=.14)
    if b: o+=[b]+sprout(rng,b,30,.085,.010,(0x44702C,0x86B240,0xD8C858))+bloom(rng,b,5,(0xBFE4FF,0xFFFFFF))
    for x,z,q in L:
        for _ in range(9):
            try: r=PR.boulder((x,q*.36,z),(q,q*.62,q*.85),0x7390AE,int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=9)[0];o.append(r);break
            except Exception: pass
    s.mesh(o,.45,dist=.5);return s.save(f'grey{i}')
# ---------- перевал: лиловый камень под снегом, сосульки ----------
COLD=dict(hard=(0x5C74B4,0x7892D0,0x4C62A4,0x88A2DC),soft=(0x9A74D0,0x34447A,0xB890E4,0x34447A),top=0xB4CCF2,deep=0x1E2A5E,low=0xC8DCF0,worn=(1.20,.16))
SNOWY=(0x86B2E4,0xDCECFA,0xFCFEFF)
def snowy(i):
    from frost import shard
    s=S();rng=np.random.default_rng(9700+i)
    P=(((-.16,0),(-.10,1.16,.02),.76,.38),((.50,-.24),(.56,.72,-.20),.52,.33),((-.68,.34),(-.72,.42,.38),.42,.29),((.40,.50),(.42,.34,.54),.44,.31),((-.30,-.62),(-.32,.26,-.66),.36,.24)) if i==0 else (((.10,-.06),(.18,1.62,-.04),.68,.32),((-.46,.10),(-.52,.98,.12),.52,.30),((.66,.26),(.70,.52,.28),.42,.28),((.02,.62),(.0,.30,.66),.44,.31),((-.72,-.42),(-.74,.22,-.44),.30,.22),((.52,-.52),(.54,.24,-.54),.32,.23))
    g=[gauge(9710+10*i+k,13) for k in range(len(P))]
    def f(p):
        d=None
        for ((x,z),b,ra,rb),q in zip(P,g): e=np.maximum(tube(p,(x,-.3,z),(b[0],b[1]-rb*.5,b[2]),ra,rb,q),(p[:,1]+(p[:,0]-b[0])*.10-b[1])*.9);d=e if d is None else smin(d,e,.04)
        return d
    h=P[0][1][1];lo,hi=(-1.35,-.14,-1.25),(1.35,h+.55,1.35);m=carve(f,lo,hi,.036,3200,371+i,.34,.075,(.16,-.10) if i==0 else (-.20,.12),.095,.022,first=i,dust=.35,step=.5,**COLD)
    b=blanket(m,.15,350+i,2000,SNOWY,patch=.76,side=.034,blur=1.3,wave=.22,least=.20);s.mesh([m],.6,dist=.55);s.mesh([b],.22,dist=.3,sway=lambda v:1-PR.KEEP);ms=icicles(rng,m,b,26 if i else 22)
    for x,z,r,h_,l in(((.02,.88,.19,.74,(.05,.24)),(.27,1.0,.13,.46,(.3,.3)),(-.20,.96,.10,.34,(-.2,.4)),(.92,-.52,.12,.44,(.3,-.2))) if i==0 else ((-1.0,-.10,.20,.80,(-.22,-.06)),(-1.12,.18,.14,.50,(-.3,.1)),(-.96,-.38,.11,.36,(-.2,-.4)),(.52,.92,.12,.42,(.1,.3)))): shard(ms,V(x,-.02,z),V(l[0],1,l[1]),h_,r,len(ms)+i*3)
    s.mesh(ms,.2,dist=.3);return s.save(f'snowrock{i}')
# ---------- пекло: остывшие плиты базальта, между ними и в трещинах раскалено ----------
EMBERS=dict(hard=(0x473E4C,0x584C58,0x393242,0x64565E),soft=(0xFF8A1E,0xFF6412),top=0x5C4E5A,deep=0x2A1426,low=0x5A3A3C,worn=(1.25,.12))
def molten(i):
    s=S();rng=np.random.default_rng(9800+i);g=[gauge(9810+10*i+k,12) for k in range(4)]
    if i==0: f=lambda p:smin(smin(tube(p,(-.06,-.3,0),(-.02,.52,.02),.90,.58,g[0]),tube(p,(.58,-.3,.34),(.60,.22,.36),.44,.30,g[1]),.03),smin(tube(p,(-.56,-.3,.46),(-.56,.10,.48),.32,.24,g[2]),tube(p,(-.44,-.3,-.44),(-.46,.14,-.46),.36,.24,g[3]),.02),.02);hi=(1.3,1.55,1.2);t=(.16,-.12)
    else: f=lambda p:smin(smin(tube(p,(.06,-.3,-.04),(.12,.78,-.04),.80,.46,g[0]),tube(p,(-.54,-.3,.20),(-.58,.36,.22),.48,.32,g[1]),.03),tube(p,(.44,-.3,.56),(.46,.10,.58),.34,.24,g[2]),.02);hi=(1.2,1.65,1.25);t=(-.20,.14)
    m=carve(f,(-1.3,-.12,-1.2),hi,.034,3400,471+i,.30,.085,t,.13,.022,first=i,dust=.22,step=.6,**EMBERS);C,e,ao=m.bed;p=m.v[m.f].reshape(-1,3);r=m.rift(p).reshape(-1,3)
    y=np.clip(p[:,1]/hi[1],0,1).reshape(-1,3);q=np.where(e<0,np.clip(1.15-.75*y,.35,1),0);q=np.maximum(q,np.clip(r*4.2-2.9,0,1)*np.clip(1.15-.7*y,.3,1))*np.clip(1.5-ao*.8,.3,1)
    hot=hexc(0xFF9E2C)*np.clip(q*1.6-.8,0,1)[...,None]+hexc(0xF84C0E)*(1-np.clip(q*1.6-.8,0,1)[...,None]);k=np.clip(q*1.7,0,1)[...,None];m.cc=m.cc*(1-k)+hot*k;near=np.clip((.55-np.abs(y-.1))*1.2,0,1)*.16;m.cc=np.clip(m.cc+hexc(0xFF5A1C)*near[...,None]*(1-k)*.6,0,1);m.em=np.clip(q*1.35,0,.97)*(q>.12)
    o=[m]
    for x,z,l in(((-1.0,-.1,.15),(.98,-.34,.13)) if i==0 else ((.96,-.3,.15),(-.2,.92,.12))):
        for _ in range(9):
            try: o.append(PR.boulder((x,l*.36,z),(l,l*.62,l*.85),0x54485A,int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=9)[0]);break
            except Exception: pass
    s.mesh(o,.45,dist=.5);return s.save(f'lavarock{i}')
ALL={**{f'lavarock{i}':(molten,i) for i in(0,1)},**{f'rock{i}':(wood,i) for i in(0,1)},**{f'grey{i}':(quarrystone,i) for i in(0,1)},**{f'snowrock{i}':(snowy,i) for i in(0,1)}}
def run(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(run,n)) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception: import traceback;print(n,traceback.format_exc()[-1400:])
