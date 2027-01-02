"""Стены, которыми кончается земля: лес (колья), карьер (сухая кладка), перевал (ледник), пекло (базальт). Звено метр с небольшим вдоль z,
в игре звенья повёрнуты на пол-оборота как попало, поэтому концы у них ровные, а снег и мох в соседнее заходят.
ramparts.py [имена]; потом lean.py env/ИМЯ, matter.py ИМЕНА, trim.py ИМЯ:3, press.py env/ИМЯ."""
from crags import *
from facets import gem,column
from types import SimpleNamespace
def hexa(p,x,z,r,h,tx=0.,tz=0.,turn_=0.):
    """гранёный столб для поля расстояний"""
    X=p[:,0]-x-tx*p[:,1];Z=p[:,2]-z-tz*p[:,1];d=np.max([X*np.cos(a)+Z*np.sin(a) for a in turn_+np.arange(6)*np.pi/3],0)-r*.90;return np.maximum(d,p[:,1]-h)
def drape(f,lo,hi,cell):
    """поле для crags.blanket и icicles там, где сам камень сложен из гранёных кусков"""
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/cell).astype(int)+1;G=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*cell for i in range(3)],indexing='ij'),-1).reshape(-1,3);D=f(G).reshape(n)
    return SimpleNamespace(cells=(D,lo,cell),field=(lambda p,F=D:map_coordinates(F,((p-lo)/cell).T,order=1,mode='nearest'),None))
def bank(seed,cols,w=(.44,.86),h=.24,L=1.30,n=7,sides=(1,-1)):
    """намёт у подножия с обеих сторон: от стены полого к земле, край волной"""
    rng=np.random.default_rng(seed);o=[]
    for s in sides:
        z=np.linspace(-L/2,L/2,n);q=1+.20*np.sin(z*5.1+seed)+.12*np.sin(z*9.7+seed*2.1);k=np.sqrt(np.clip(1-(2*z/L)**2*.97,0,1));G=[];C=[]
        for a,b,c in((.30,1.12,2),(.50,.94,2),(.72,.52,1),(.90,.16,1),(1.0,-.06,0)): G.append(np.c_[s*w[1]*(.30+(a-.30)*(1+(q-1)*a)*np.sqrt(np.clip(1-(2*z/L)**2*.94,0,1))),h*b*q*k-.01*(a==1),z]);C.append(np.tile(hexc(cols[c]),(n,1)))
        o.append(sheet(RG,np.array(G),np.array(C),B,0.,wrap=False,flip=s<0))
    return o
# ---------- перевал: ледник, по верху сплошной снег ----------
GLACIER=dict(hard=(0x4C9CDC,0x76BEEA,0x3C84CC,0x94D2F2),soft=(0xD2F0FC,0x2A5CA8,0xB49CE6,0x2A5CA8),top=0xC4ECFC,deep=0x16408E,low=0x8CC4EA,worn=(1.20,.18))
def ice(i):
    from frost import shard
    s=S();rng=np.random.default_rng(9350+i)
    T=((.0,-.56,.30,1.50,.30),(-.03,-.10,.33,1.86,.34),(.03,.40,.30,1.62,.34),(.30,.02,.26,.82,.30),(-.32,.36,.24,.98,.26),(-.30,-.44,.22,.62,.24)) if i==0 else ((-.02,-.48,.31,1.70,.36),(.03,.02,.32,1.48,.30),(-.02,.50,.31,1.92,.32),(-.32,-.10,.25,.92,.30),(.31,-.38,.23,.70,.26),(.32,.36,.25,1.06,.28))
    def f(p):
        d=None
        for k,(x,z,w,h,l) in enumerate(T):
            X=p[:,0]-x;Z=p[:,2]-z;u=p[:,1]/h;a=(k*1.7+i)%.7-.35;c,s_=np.cos(a),np.sin(a);e=np.maximum(np.maximum(np.abs(X*c-Z*s_)-w*(1.12-.26*u),np.abs(X*s_+Z*c)-l*(1.10-.16*u)),(np.abs(X)+np.abs(Z)-(w+l)*(.86-.14*u))*.75);e=np.maximum(e,p[:,1]+X*.10*(-1)**k+Z*.14*(-1)**(k//2)-h);d=e if d is None else smin(d,e,.03)
        return d
    m=carve(f,(-.80,-.12,-.98),(.80,2.45,.98),.042,620,971+i*3,.52,.060,(.10,-.16) if i==0 else (-.12,.14),.11,.016,first=i,dust=.45,step=.35,crease=30,**GLACIER)
    b=blanket(m,.13,9360+i,420,SNOWY,side=.038,blur=1.4,wave=.30,least=.12);s.mesh([m],.55,dist=.45);s.mesh([b]+bank(9370+i,SNOWY),.20,dist=.3,sway=lambda v:1-PR.KEEP)
    q=icicles(rng,m,b,7,L=(.14,.34),r=.030)
    for x,z,r,h,l in(((.58,-.36,.12,.66,(.34,-.14)),(.60,-.12,.08,.40,(.45,.2)),(-.58,-.04,.11,.56,(-.36,.1))) if i==0 else ((-.60,.26,.12,.64,(-.34,.12)),(-.60,.50,.08,.38,(-.45,.3)),(.60,.0,.10,.52,(.36,-.1)))): shard(q,V(x,-.02,z),V(l[0],1,l[1]),h,r,len(q)+i*3)
    s.mesh(q,.2,dist=.3);return s.save(f'ice{i}')
# ---------- карьер: кладка из крупного сланца с рыжей прослойкой, сверху плиты под мхом ----------
def wall(i):
    s=S();rng=np.random.default_rng(8650+i);ms=[];J=[];y=-.04;L=1.24
    def row(n,h,w,cols,jut=.018,bev=.045):
        nonlocal y
        q=np.r_[0,np.sort((np.arange(1,n)+rng.uniform(-.18,.18,n-1))/n),1]*L-L/2
        for k,(a,b) in enumerate(zip(q[:-1],q[1:])):
            x,hx=rng.uniform(-jut,jut),w+rng.uniform(-.03,.03);ms.append(PR.block(rng,(x,y+h/2,(a+b)/2),(hx,h/2-.006,(b-a)/2-.007),cols[int(rng.integers(len(cols)))],bev,.22,turn(rng.uniform(-2,2)),True));J.append((x,y+h/2,(a+b)/2,hx,h/2,(b-a)/2))
        y+=h
    H=SLATY['hard'];R_=SLATY['soft']
    row(2,.40,.45,H);row(2,.085,.415,(R_[0],R_[2]),.015,.02);row(3,.32,.42,H);row(2,.06,.385,(R_[1],),.01,.015);row(2,.34,.40,H[1:]);row(2,.085,.375,(R_[2],R_[0]),.015,.02)
    top=y;row(2,.15,.47,(0x9AB4C8,0x8AA6BE),.02,.05)
    if i: z=.24;ms.append(PR.block(rng,(.02,y+.13,z),(.30,.14,.27),H[3],.05,.3,turn(8),True));J.append((.02,y+.13,z,.30,.14,.27))
    else: z=-.30;ms.append(PR.block(rng,(-.04,y+.075,z),(.34,.08,.24),H[1],.04,.3,turn(-6),True));J.append((-.04,y+.075,z,.34,.08,.24))
    def f(p): return np.min([np.max([np.abs(p[:,a]-c[a])-c[a+3] for a in range(3)],0) for c in J],0)
    m=drape(f,(-.66,.9,-.82),(.66,2.15,.82),.036);b=blanket(m,.085,8663+i*2,620,(0x3A6434,0x68983C,0xACCE54),patch=.62,side=.018,blur=1.0,least=.12,grain=3.4);o=[]
    if b: o=[b]+sprout(rng,b,16,.10,.012,(0x44702C,0x86B240,0xD8C858),per=4)+bloom(rng,b,4,(0xBFE4FF,0xFFFFFF,0xFFD84A),r=.045)
    for x,z_,q in((.50,-.30,.10),(-.52,.22,.12)): o.append(rock(RG,V(x,q*.3,z_),(q,q*.7,q*.9),H[2],B,int(rng.integers(1e6)),j=.2,sub=0,bev=.6))
    s.mesh(ms+o,.60,dist=.45);return s.save(f'wall{i}')
# ---------- пекло: базальтовые столбы, на стыках и между ними раскалено ----------
def basaltwall(i):
    """два ряда столбов; каждый второй стык раскалён, с верхних кое-где стекает лава"""
    from basalt import scatter
    s=S();rng=np.random.default_rng(8200+i);ms=[];HH=(1.75,1.35,1.95,1.50,1.85,1.30);hot=(hexc(0xFF4A10),hexc(0xFF8A20),hexc(0xFFC850));L=[]
    for a,x in enumerate((-.21,.21)):
        for k in range(3):
            z=-.50+.40*k+(.20 if a else 0);h=HH[(k*2+a+i*3)%6]*rng.uniform(.94,1.05);lean=x*.10;st=rng.uniform(.52,.78);c=column(rng,x,z,.236,h,(lean,0),step=(st,st),chips=1,plain=True,warm=.60,ash=.9);ms.append(c);y=-.08+st;q=0
            while y<h-.30:
                if (k+a+q+i)%2==0: an=np.arange(6)*np.pi/3;r=.236*.985;ms.append(sheet(RG,[np.c_[x+lean*y/h+np.cos(an)*r,np.full(6,y+d),z+np.sin(an)*r] for d in(-.020,.016,.050)],np.array([np.tile(hot[w],(6,1)) for w in(0,2,0)]),B,(.9,1.,.8),flip=True))
                y+=st;q+=1
            L.append((x+lean,z,h))
    for x,z,h in [max((q for q in L if q[0]*sd>0),key=lambda q:q[2]) for sd in(1,-1)][:2*i]:      # потёк: язык от края вниз по грани
        sd=np.sign(x);w=np.array([.10,.085,.060,.066,.045,.03]);y=h-np.array([-.020,-.004,.10,.26,.42,.54])*rng.uniform(.9,1.2);X=x+sd*np.array([.02,.17,.248,.250,.250,.240]);zz=z+rng.uniform(-.05,.05)+np.array([0,0,.01,.02,.015,.02])
        ms.append(sheet(RG,np.array([[(X[k]-sd*.03*(1-abs(t))*-1,y[k],zz[k]+w[k]*t) for t in(-1,0,1)] for k in range(6)]),np.array([[hot[0]*.8,hot[2] if k<4 else hot[1],hot[0]*.8] for k in range(6)]),B,(.9,1.,1.,1.,.95,.9),wrap=False,flip=sd<0))
    a=np.arange(6)*np.pi/3;ms.append(sheet(RG,[np.c_[np.cos(a)*.42*k,np.full(6,y),np.sin(a)*.72*k] for k,y in((1.20,-.04),(1.08,.10),(.90,.40),(.80,.95),(.4,1.15))],np.array([np.tile(hexc(q),(6,1)) for q in(0xFFC24A,0xFF8A22,0xFF5A14,0xC03418,0x5A2420)]),B,(1.,1.,.95,.75,.2),flip=True))
    scatter(rng,ms,[((-1)**k*(.52+.05*(k%3)),-.36+.21*k,(.11,.07,.13,.08)[k]) for k in range(4)]);s.mesh(ms,.55,dist=.5);return s.save(f'basaltwall{i}')
# ---------- лес: колья ограды ----------
def post(i):
    """бревно в коре с затёсанным остриём; верёвка в три витка, мох и опята у корня, один кол крашен полосами"""
    from props import timber,upper,moss,MOSS_,ROPE_
    rng=np.random.default_rng(500+i);h=(1.52,1.74,1.98)[i];c=((0x80593E,0x6A4630),(0x8C6244,0x744E34),(0x9A7250,0x805A3C))[i];s=S();body=timber(rng,[V(0,-.06,0),V(.01,h*.34,.01),V(-.01,h*.68,0),V(0,h,0)],[.285,.25,.245,.238],c,10,k=.34);ms=[body]
    n=7;t=i*.7;R_=[ring(V(0,h-.05,0),.252,n,turn=t),ring(V(0,h+.01,0),.236,n,turn=t),ring(V(.01,h+.20,0),.150,n,turn=t+.25),ring(V(.02,h+.50,0),.022,n,turn=t+.3)];m=loft(RG,R_,0xF0C88C,B,crease=10);m.fc=np.clip(m.fc*rng.uniform(.80,1.10,len(m.f))[:,None],0,1);y_=m.v[m.f].mean(1)[:,1];m.fc[y_<h]*=np.array([.62,.50,.42]);ms.append(m)
    for d in(0,.056,.112): ms.append(rod(RG,[V(-.31,h*.60+d,.215),V(-.12,h*.60+d-.02,.268),V(.12,h*.60+d-.02,.268),V(.31,h*.60+d,.215)],[.031]*4,tuple_mix(ROPE_,(1.,.84,1.08)[int(d/.05)]),B,4))
    if i==2: ms.append(rod(RG,[V(.16,h*.80,.12),V(.32,h*.92,.20),V(.38,h*1.02,.22)],[.06,.045,.010],[c[0],0xC08A50],B,5,crease=20))
    if i==1:
        for y,w,k in((h*.80,.055,0xF2E6CC),(h*.80+.105,.05,0xC8382C)): ms.append(loft(RG,[ring(V(0,y-w,0),.262,10,turn=.1),ring(V(0,y+w,0),.258,10,turn=.1)],k,B,cap=False,crease=40))
    s.mesh(ms,.50)
    if i!=1: s.mesh(mush(V(.20,0,.24),.75)+mush(V(.06,0,.32),.55),.3)
    moss(s,rng,[x for x in upper(body,rng,60,-.2) if x[0][1]<.42][:14],2,.20,MOSS_,'green',.10);return s.save(f'post{i}')
if __name__=='__main__':
    ALL={**{f'ice{i}':(ice,i) for i in(0,1)},**{f'wall{i}':(wall,i) for i in(0,1)},**{f'basaltwall{i}':(basaltwall,i) for i in(0,1)},**{f'post{i}':(post,i) for i in(0,1,2)}}
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        L=sys.argv[1:] or list(ALL)
        for n,q in [(n,ex.submit(*ALL[n])) for n in L]:
            try: print(q.result())
            except Exception: import traceback;print(n,traceback.format_exc()[-1400:])
