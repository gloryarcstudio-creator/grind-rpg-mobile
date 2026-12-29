"""Скалы, выточенные ветром. Прежние были собраны из ровных лепёшек с белой каймой по краю, сверху это читалось как стопка блинов.
Здесь скала это поле расстояний: твёрдые пласты торчат карнизами, мягкие выедены, но уступ то есть, то пропадает, по стенам сверху вниз идут промоины.
Цвет считается в каждой точке: низ темнее и холоднее, на свету персиковый, в щелях тень, рёбра светлее, на ровных местах лежит песок.
canyon.py [имена]; потом etch.py, shades.py (sandrock, pillar), trim.py, press.py."""
from dunes import *
from scipy.ndimage import map_coordinates,gaussian_filter
from hewn import noise
def layers(lo,hi,h,rng):
    """пласты снизу вверх: граница, выступ (твёрдый больше нуля), оттенок"""
    o=[];y=lo;k=0
    while y<hi: t=h*rng.uniform(.55,1.5)*(1.15 if k%2 else .85);o.append((y,y+t,rng.uniform(.55,1) if k%2 else -rng.uniform(.45,1),rng.uniform(-1,1)));y+=t;k+=1
    return o
def cleave(v,t,x,eps=.012):
    """режет сетку по линии, где x переходит через ноль, чтобы край пласта и моха был ровным, а не по углам треугольников"""
    x=np.where(np.abs(x)<eps,0,x);o=[];new={};V_=list(v)
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in new: q=x[a]/(x[a]-x[b]);new[k]=len(V_);V_.append(v[a]+(v[b]-v[a])*q)
        return new[k]
    for a in t:
        g=np.sign(x[a])
        if g.min()>=0 or g.max()<=0: o.append(a);continue
        z=[k for k in range(3) if g[k]==0]
        if z: k=z[0];a,b,c=a[k],a[(k+1)%3],a[(k+2)%3];m=mid(b,c);o+=[(a,b,m),(a,m,c)];continue
        k=[k for k in range(3) if g[k]!=g[(k+1)%3] and g[k]!=g[(k+2)%3]][0];a,b,c=a[k],a[(k+1)%3],a[(k+2)%3];p,q=mid(a,b),mid(a,c);o+=[(a,p,q),(p,b,c),(p,c,q)]
    return np.array(V_),np.array([list(q) for q in o])
CLAY=dict(deep=0x74382F,low=0x9C4A38,top=0xC4704A,pale=0xE6B27C,sand=0xE2B07A,edge=0xEEB483)
def weather(f,lo,hi,cell,tris,seed,h=.24,ledge=.085,tilt=(.05,.03),flute=.12,rough=.035,pal=CLAY,pale=2,dust=.55,foot=.22,crease=30,step=.85,moss=0,blur=.45,keen=.75):
    rng=np.random.default_rng(seed);lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    warp=lambda p:p[:,1]+p[:,0]*tilt[0]+p[:,2]*tilt[1]+(noise(p,(.9,.0,.9),seed+1)-.5)*h*.8
    L=layers(lo[1]-.5,hi[1]+.5,h,rng);ys=np.array([v for a,b,e,_ in L for v in((a+.05,b-.012) if e>0 else (a+.012,b-.05))]);es=np.array([e for *_,e,_ in L for _ in(0,1)])
    u=warp(G);a=np.array([q[0] for q in L]);j=np.clip(np.searchsorted(a,u)-1,0,len(L)-1);b=np.array([q[1] for q in L]);q=np.clip((u-a[j])/(b[j]-a[j]),0,1);q=q**3/(q**3+(1-q)**3);P=G.copy();P[:,1]+=step*(a[j]+(b[j]-a[j])*q-u)      # уступы: стена отвесна, край ровный
    d=f(P);gy=np.gradient(f(G).reshape(n),cell,axis=1).ravel();wall=np.clip(1.25-np.abs(gy)*1.35,0,1)
    k=np.clip(1.7*noise(G,(1.3,.8,1.3),seed+2)-.25,.0,1.15);r=1-np.abs(2*noise(G,(1.9,.22,1.9),seed+3)-1);d=d-np.interp(u,ys,es)*ledge*k*(.25+.75*wall)+np.clip(r-.80,0,1)/.20*flute*wall+(noise(G,(3.1,2.4,3.1),seed+4)-.5)*2*rough*(.35+.65*wall)
    D=gaussian_filter(d.reshape(n),blur) if blur else d.reshape(n);v,t,_,_=measure.marching_cubes(D,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    c=trimesh.Trimesh(v,t,process=False).split(only_watertight=False);c=[q for q in c if len(q.faces)>200] or c;v=np.vstack([q.vertices for q in c]);o=np.cumsum([0]+[len(q.vertices) for q in c]);t=np.vstack([q.faces+o[i] for i,q in enumerate(c)])
    for ag in(3,5,7,9):
        if len(t)>tris*1.05: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);at=lambda p,F=D:map_coordinates(F,((p-lo)/cell).T,order=1,mode='nearest')
    E_=gaussian_filter(D,keen);g=np.stack([at(v,q) for q in np.gradient(E_,cell)],1);k=at(v)[:,None]*g/((g*g).sum(1)[:,None]+1e-6);v=v-np.clip(k,-cell*.5,cell*.5)      # после упрощения точки возвращаются на поверхность
    T=np.array([q for *_,q in L])
    for k in range(1,len(L)):
        if lo[1]<L[k][0]<hi[1]+.2 and abs(np.clip(-T[k]-.15,0,1)-np.clip(-T[k-1]-.15,0,1))+(abs(L[k][2]-L[k-1][2])>.1)>.05: v,t=cleave(v,t,warp(v)-L[k][0])
    if moss: v,t=cleave(v,t,noise(v,(2.1,1.3,2.1),seed+6,3)-1.07+moss)
    g=np.stack([at(v,q) for q in np.gradient(E_,cell)],1);ar=trimesh.triangles.area(v[t]);t=t[ar>1e-6];m=solid(RG,v,t,pal['low'],B,0,crease)
    # свет берётся из самого поля: стена остаётся плоской, а ребро скругляется; где плоскость резко отвёрнута от точки, свет ближе к плоскости
    N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;g=g*(np.sign((g[t]*N[:,None]).sum()) or 1);H_=lambda q:hexc(pal[q])
    p=v[t].reshape(-1,3);F_=np.repeat(N,3,0);nn=g[t].reshape(-1,3);k=np.clip((.62-(nn*F_).sum(1))/.4,0,1)[:,None];nn=nn*(1-k)+F_*k;nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;m.nn=nn.reshape(-1,3,3)
    ao=np.mean([np.clip(at(p+nn*s)/s,0,1) for s in(.10,.22,.42)],0);ed=np.mean([np.clip(1+at(p-nn*s)/s,0,1) for s in(.045,.09)],0)
    y=np.clip(p[:,1]/hi[1],0,1);lit=np.clip(.10+.75*y+.30*np.maximum(nn[:,1],0),0,1)[:,None];C=H_('low')*(1-lit)+H_('top')*lit
    # край пласта прорезан в сетке, поэтому цвет меняется ровно на нём
    w=np.repeat(warp(v)[t].mean(1),3);b=np.array([a for a,*_ in L]);i=np.clip(np.searchsorted(b,w)-1,0,len(L)-1);Hd=np.array([1.05 if e>0 else .88 for _,_,e,_ in L]);mix=np.ones(len(w));i0=np.maximum(i-1,0);ti=T[i]*mix+T[i0]*(1-mix);hd=Hd[i]*mix+Hd[i0]*(1-mix)
    C=C*(1+.10*ti[:,None])*hd[:,None];g=(np.clip(-ti-.15,0,1)*.65)[:,None];C=C*(1-g)+H_('deep')*(.85+.45*y[:,None])*g
    C=C*np.interp(nn[:,1],(-.6,-.1,.45,.8),(.70,.93,.96,1.10))[:,None]
    if pale: j=[q for q in range(len(L)) if L[q][2]<0 and .30*hi[1]<L[q][0]<.85*hi[1]][:pale] if pale>0 else [];q=np.isin(np.arange(len(L)),j)*.80;g=(q[i]*mix+q[i0]*(1-mix))[:,None];C=C*(1-g)+H_('pale')*g
    C=C*(1-(1-ao)[:,None]*.55)+H_('deep')*((1-ao)[:,None]*.28);g=(np.clip((ed-.42)*2.0,0,.75)*np.clip((ao-.45)*5,0,1))[:,None];C=C*(1-g)+H_('edge')*g
    g=(np.clip((nn[:,1]-.60)*3.2,0,1)*np.clip(.35+1.1*noise(p,(1.6,1.,1.6),seed+5),0,1)*np.clip(ao*1.6-.5,0,1)*dust)[:,None];C=C*(1-g)+H_('sand')*g
    if moss: g=(np.clip((nn[:,1]-.45)*3.5,0,1)*np.repeat(noise(v,(2.1,1.3,2.1),seed+6,3)[t].mean(1)>1.07-moss,3))[:,None];C=C*(1-g)+H_('sand')*(.88+.24*noise(p,(4.,4.,4.),seed+7))[:,None]*g
    g=(np.clip(1-p[:,1]/foot,0,1)*.45)[:,None];C=C*(1-g)+H_('sand')*.86*g;m.cc=np.clip(C,0,1).reshape(-1,3,3);return m
def scree(rng,L,pal=CLAY,tone='top'):
    """обломки у подножия"""
    o=[]
    for x,z,q in L: m=PR.boulder((x,q*.36,z),(q,q*.62,q*.85),pal[tone],int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=9)[0];m.fc=np.clip(m.fc*rng.uniform(.92,1.10),0,1);o.append(m)
    return o
def put(s,ms,n,dist): s.mesh(ms,.40,dist=dist);return s.save(n)
def low():
    """широкая скала: плечо повыше, плечо пониже, между ними промоина"""
    s=S();rng=np.random.default_rng(1);g,h,e=gauge(9200,15),gauge(9211,13),gauge(9220,13)
    f=lambda p:smin(smin(egg(p,(-.26,.42,-.08),(.84,.92,.78),g),egg(p,(.52,.22,.16),(.66,.62,.70),h),.05),egg(p,(-.10,.05,.62),(.62,.36,.46),e),.05)
    return put(s,[weather(f,(-1.45,-.12,-1.2),(1.5,1.6,1.4),.04,2400,41,.27,.09,(.09,-.05))]+scree(rng,((-.98,.66,.19),(1.12,-.50,.17),(.92,.78,.12))),'sandrock0',.5)
def twin():
    """два столба разного роста, ветер подточил их снизу"""
    s=S();rng=np.random.default_rng(2);g,h,e=gauge(9231,14),gauge(9240,12),gauge(9251,13)
    f=lambda p:smin(smin(smin(tube(p,(-.26,-.2,-.06),(-.18,.95,-.02),.62,.42,g),egg(p,(-.20,1.34,.0),(.60,.46,.54),h),.10),smin(tube(p,(.50,-.2,.30),(.54,.46,.30),.44,.30,e),egg(p,(.55,.72,.30),(.44,.32,.42),g),.08),.05),egg(p,(.05,.0,.10),(.92,.30,.72),h),.08)
    return put(s,[weather(f,(-1.25,-.12,-1.1),(1.35,1.95,1.2),.04,2300,42,.26,.085,(-.06,.08))]+scree(rng,((-.80,.62,.18),(.98,-.44,.16),(.16,.92,.13))),'sandrock1',.5)
def tall():
    """останец в два роста: подточенная шея, тяжёлая голова, рядом младший брат"""
    s=S();rng=np.random.default_rng(3);g,h,e,q=gauge(9300,15),gauge(9311,14),gauge(9302,13),gauge(9313,12)
    def f(p):
        a=smin(tube(p,(0,-.3,0),(.08,1.7,.02),1.16,.60,g),tube(p,(.08,1.7,.02),(-.02,2.7,0),.60,.62,h),.12);a=smin(a,egg(p,(-.04,3.18,.0),(1.02,.78,.92),h),.14);b=smin(tube(p,(.94,-.2,.56),(1.0,.9,.54),.56,.34,e),egg(p,(1.02,1.24,.54),(.54,.42,.50),q),.10);return smin(a,b,.08)
    return put(s,[weather(f,(-1.6,-.12,-1.6),(1.85,4.15,1.6),.06,2400,43,.50,.14,(.08,-.05),.18,.05,foot=.4)]+scree(rng,((-1.02,.84,.27),(-.60,1.16,.17),(1.46,-.24,.19))),'pillar0',.7)
def gate():
    """арка: ветер выел скалу насквозь, под ней проходит отряд"""
    s=S();rng=np.random.default_rng(4);P=[(-2.95,-.3,.12),(-2.74,1.25,.02),(-1.85,2.50,-.10),(-.45,2.98,-.02),(1.05,2.92,.10),(2.25,2.30,.06),(2.80,1.10,-.06),(2.98,-.3,-.12)];Rr=(.78,.58,.55,.46,.42,.48,.54,.76);g=[gauge(9400+k,14) for k in range(9)];h=gauge(9421,13)
    def f(p):
        d=tube(p,P[0],P[1],Rr[0],Rr[1],g[0])
        for k,(a,b,x,y) in enumerate(zip(P[1:-1],P[2:],Rr[1:],Rr[2:])): d=smin(d,tube(p,a,b,x,y,g[k+1]),.08)
        return smin(smin(d,egg(p,(-1.10,3.05,-.04),(1.45,.52,.62),h),.14),egg(p,(-3.10,.0,.60),(.70,.62,.62),g[8]),.10)
    return put(s,[weather(f,(-4.1,-.12,-1.15),(4.05,3.85,1.55),.065,2800,44,.44,.11,(.05,.04),.14,.05,foot=.4)]+scree(rng,((-2.1,.72,.24),(2.25,.62,.20),(3.62,.55,.16),(1.95,-.50,.13))),'root0',.7)
def cap():
    """каменный гриб: тяжёлая шапка на тонкой ноге"""
    s=S();rng=np.random.default_rng(5);g,h=gauge(9500,14),gauge(9511,15)
    f=lambda p:smin(smin(tube(p,(0,-.3,.05),(.10,1.25,0),.76,.36,g),tube(p,(.10,1.25,0),(.16,2.0,0),.36,.56,g),.08),egg(p,(.22,2.36,0),(1.22,.56,1.06),h),.12)
    return put(s,[weather(f,(-1.4,-.12,-1.45),(1.95,3.15,1.55),.055,2100,45,.40,.11,(.10,-.06),.14,.045,foot=.4)]+scree(rng,((.86,.76,.25),(-.76,.72,.18),(1.08,.35,.13))),'root2',.7)
SLATE=dict(deep=0x3C4658,low=0x5A6A7E,top=0x8496A8,pale=0x9C7458,sand=0x5F7C3C,edge=0xAEBCC8)
def slate(i):
    """выход сланца в каменоломне: пласты стоят косо, между ними рыжая прослойка, сверху мох, сбоку друза янтаря"""
    s=S();rng=np.random.default_rng(16+i);g,h,e=gauge(9600+i,13),gauge(9610+i,12),gauge(9620+i,12)
    if i==0: f=lambda p:smin(egg(p,(-.18,.34,-.04),(.80,.80,.70),g),egg(p,(.50,.12,.26),(.52,.44,.52),h),.05);t=(.34,-.16);hi=(1.35,1.45,1.15);a=(.56,-.60,.17);L=((-.80,.56,.16),(.94,.62,.11))
    else: f=lambda p:smin(smin(tube(p,(-.10,-.2,-.05),(.10,1.10,.0),.60,.34,g),tube(p,(-.52,-.2,.20),(-.40,.62,.16),.42,.26,h),.05),egg(p,(.42,.06,.26),(.46,.36,.50),e),.05);t=(-.62,.18);hi=(1.2,1.75,1.05);a=(-.58,-.50,.16);L=((.86,-.36,.15),(-.10,.86,.12))
    m=weather(f,(-1.25,-.12,-1.1),hi,.038,1300,61+i,.24,.06,t,.10,.03,SLATE,1,0,foot=.0001,crease=26);o=[m];amber(rng,o,*a[:2],a[2]*1.25);s.mesh(o+scree(rng,L,SLATE,'low'),.40,dist=.5)
    up=[q for q in PR.upper(m,rng,900,.55) if q[0][1]>.15];PR.moss(s,rng,up,3,.30,(0x5E7E48,0x6C8C4C,0x567444),'green',.10);return s.save(f'grey{i}')
ALL=dict(grey0=lambda:slate(0),grey1=lambda:slate(1),sandrock0=low,sandrock1=twin,pillar0=tall,root0=gate,root2=cap)
def run(n): return ALL[n]()
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(run,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-1100:])
