"""Камень Огненной горы: базальтовые столбы и стены из них, жерла, обсидиан, осколки, угольки и трещины с жаром.
Столбы и кристаллы собирает facets.py, у жерла край вылеплен одним куском, через щели в нём вытекает лава.
basalt.py [имена] собирает только нужное; потом trim.py .5 (базальт), press.py."""
from tombs import *
from own import EU
from wood import smooth
from facets import column,gem,chip,ember
from canyon import weather,smin,noise
from fire import BASALT
LAVA,HOTC,SUN,PALE_=0xFF5A14,0xFF8A22,0xFFC24A,0xFFE08A
def strip(s,P,W,cols,ys,em,up=.0):
    """лента по земле: ряды точек поперёк пути. W — ширины колец поперёк от середины, cols и em — по поперечнику, ys — высота по поперечнику"""
    P=np.asarray(P,float);K=len(P);T=np.gradient(P,axis=0);X=np.c_[T[:,1],-T[:,0]];X/=np.linalg.norm(X,axis=1)[:,None]+1e-9;n=len(cols[0]);v=[];c=[];a=[]
    for i in range(K):
        for j in range(n): w=W[i][j];y=ys[i][j];q=P[i]+X[i]*w;v.append(V(q[0],y,q[1]));c.append(hexc(cols[i][j]) if np.isscalar(cols[i][j]) else cols[i][j]);a.append(1-em[i][j])
    v=np.array(v);t=[]
    for i in range(K-1):
        for j in range(n-1): p=i*n+j;t+=[[p,p+1,p+n+1],[p,p+n+1,p+n]]
    N=np.zeros((len(v),3));t=np.array(t)
    x=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);x[x[:,1]<0]*=-1
    for k in range(3): np.add.at(N,t[:,k],x)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;s.add(list(v),list(N),c,a,[list(q) for q in t])
def scatter(rng,ms,L):
    for k,(x,z,q) in enumerate(L): ms.append(ember(rng,x,z,q) if k%3==1 else chip(rng,x,z,q))
def core(R0,h,x=0,z=0):
    """жар внутри куста столбов: светит сквозь щели у земли"""
    a=np.arange(14)*2*np.pi/14;w=1+.07*np.sin(a*3+1)+.05*np.sin(a*5);G=[np.c_[x+np.cos(a)*R0*k*w,np.full(14,y),z+np.sin(a)*R0*k*w] for k,y in((1.22,-.012),(1.06,.030),(.92,.05),(.80,h*.6),(.4,h))];C=np.array([np.tile(hexc(q),(14,1)) for q in(0x3A2A2E,0x7A2A18,0xF0541A,HOTC,LAVA)]);return sheet(RG,G,C,B,(0.,.35,.95,1.,.9),flip=True)
def basalt(i):
    """куст столбов: середина выше, края расходятся веером, один столб давно упал"""
    s=S();rng=np.random.default_rng(8100+i);ms=[];d=.434;r=.236;cells=[(0,0,1.)]+[(d*np.cos(a),d*np.sin(a),rng.uniform(.46,.88)) for a in np.arange(6)*np.pi/3+np.pi/6]
    if i==0: cells+=[(d*1.732*np.cos(a),d*1.732*np.sin(a),rng.uniform(.17,.42)) for a in(0,np.pi/3,np.pi,4.19)]
    H=1.75 if i==0 else 3.0
    for x,z,k in cells: h=H*k*rng.uniform(.94,1.04);ms.append(column(rng,x,z,r*rng.uniform(.96,1.03),h,(x*(.16 if i==0 else .12)*h,z*(.16 if i==0 else .12)*h),step=(.60,1.10) if i==0 else (.95,1.6),chips=1+(k>.5)))
    ms.append(core(.62 if i==0 else .50,.50,.06 if i==0 else 0))
    R0=max(np.hypot(x,z) for x,z,_ in cells);scatter(rng,ms,[(np.cos(a)*(R0+q),np.sin(a)*(R0+q),w) for a,q,w in((.4,.34,.11),(1.5,.32,.075),(2.3,.38,.14),(3.4,.30,.09),(4.2,.34,.08),(5.3,.42,.15),(5.9,.33,.065))])
    if i==0: m=column(rng,0,0,.19,.76,(0,0),.0,(.8,.9),chips=1,warm=0,ash=.15);T=turn(28)*R.from_euler('x',84,degrees=True);m.v=T.apply(m.v)+V(.30,.17,-1.12);m.nn=T.apply(m.nn.reshape(-1,3)).reshape(-1,3,3);ms.append(m)
    s.mesh(ms,.55,dist=.6);return s.save(f'basalt{i}')
def basaltwall(i):
    """звено стены длиной в метр: два ряда столбов разной высоты, у подножия тлеют щели"""
    s=S();rng=np.random.default_rng(8200+i);ms=[]
    for a,x in enumerate((-.21,.21)):
        for k in range(3): ms.append(column(rng,x,-.50+.40*k+(.20 if a else 0),.236,(1.75,1.35,1.95,1.50,1.85,1.30)[(k*2+a+i*3)%6]*rng.uniform(.94,1.05),(x*.10,0),step=(1.0,1.5),chips=1,plain=True))
    a=np.arange(4)*np.pi/2+np.pi/4;ms.append(sheet(RG,[np.c_[np.cos(a)*.44*k,np.full(4,y),np.sin(a)*.70*k] for k,y in((1.,-.05),(.95,.14),(.80,.30),(.5,.36))],ramp(np.repeat(np.array([0,.4,.8,1.])[:,None],4,1),(SUN,HOTC,LAVA,0x9A2410)),B,(1.,1.,.9,.6),flip=True))
    scatter(rng,ms,[((-1)**k*(.50+.05*(k%3)),-.36+.21*k,(.10,.07,.12,.08)[k]) for k in range(4)]);s.mesh(ms,.6,dist=.5);return s.save(f'basaltwall{i}')
def vent():
    """жерло: край застыл натёками одним куском, в трёх местах он прорван, и лава стекает языками по земле"""
    s=S();rng=np.random.default_rng(1300);GAP=np.array([.55,2.75,4.55]);n9=11
    def ridge(q,a):
        u=np.abs(((a[:,None]-GAP+np.pi)%(2*np.pi))-np.pi).min(1);open_=np.clip(1-u/.24,0,1);w=np.abs(np.sin(a*n9/2+.7*np.sin(a*2)));lob=.60+.40*w**.55;k=.75+.35*np.sin(a*3+1)*np.sin(a*2+.4);c=.74+.05*np.sin(a*4+2)
        side=np.where(q<c,np.clip((q-(c-.20))/.20,0,1)**.6,np.clip(1-(q-c)/(.30+.10*w),0,1)**.8);return .34*side*lob*k*(1-.94*open_**.8)
    def f(p): q=np.hypot(p[:,0],p[:,2]);a=np.arctan2(p[:,2],p[:,0]);return (p[:,1]-ridge(q,a)+.03+.02*(noise(p,(4.,3.,4.),77)-.5))*.75
    m=weather(f,(-1.35,-.10,-1.35),(1.35,.55,1.35),.045,1200,1310,.5,.0,(.0,.0),.05,.026,BASALT,0,.35,foot=.0001,crease=26,step=0.)
    keep=(m.v[m.f][...,1].max(1)>-.02);m.f=m.f[keep];m.fc=m.fc[keep];m.em=m.em[keep];m.cr=m.cr[keep];m.cc=m.cc[keep];m.nn=m.nn[keep]
    p=m.v[m.f];q=np.hypot(p[...,0],p[...,2]);t=(np.clip((.74-q)/.16,0,1)*np.clip(1.15-p[...,1]/.26,0,1))[...,None];m.cc=m.cc*(1-t*.85)+hexc(0xF2541A)*t*.85;s.mesh(m,.5,dist=.3)
    n=22;w=np.arange(n)*2*np.pi/n;rs=(.68,.52,.38,.24,.10,.0);h=(.050,.055,.065,.075,.085,.09);cs=[hx(c) for c in(0xB02408,0xE8420E,0xFF6A18,0xFF9428,0xFFBC48,0xFFD468)];D=[]      # расплав: к середине горячее
    for k,r_ in enumerate(rs): z=r_*(1+.06*np.sin(w*3+k)+.03*np.sin(w*5+2*k));D+=[V(np.cos(a)*x,h[k],np.sin(a)*x) for a,x in zip(w,z)]
    s.add(D,[V(0,1,0)]*len(D),[c for c in cs for _ in range(n)],[0]*len(D),[t_ for k in range(5) for u in range(n) for t_ in([k*n+u,k*n+(u+1)%n,(k+1)*n+(u+1)%n],[k*n+u,(k+1)*n+(u+1)%n,(k+1)*n+u])])
    for k,(a,r_,z) in enumerate(((.4,.40,.13),(1.9,.42,.10),(3.4,.40,.14),(4.9,.43,.11),(5.7,.22,.08))):       # корка плавает в жерле
        c=V(np.cos(a)*r_,0,np.sin(a)*r_);e=np.arange(9)*2*np.pi/9+a;g=1+.20*np.sin(e*2+k)+.08*np.sin(e*3+k);P=lambda y,s_:np.c_[c[0]+np.cos(e)*z*s_*g,np.full(9,y+.02),c[2]+np.sin(e)*z*s_*g];s.mesh(sheet(RG,[P(.04,1.16),P(.066,1.),P(.080,.74),P(.076,.05)],np.array([np.tile(hexc(q_),(9,1)) for q_ in(0xC8340C,0x6A2E28,0x5E505A,0x463C46)]),B,flip=True),.1)
    for k,a in enumerate(GAP):             # языки лавы: у края белые, на конце тёмно-красные, по бокам корка
        K=9;L=(1.42,1.20,1.32)[k];u=np.linspace(0,1,K);bend=(.30,-.26,.22)[k];ang=a+bend*u**1.6;rad=.56+(L-.56)*u;P=np.c_[np.cos(ang)*rad,np.sin(ang)*rad];wd=np.interp(u,(0,.25,.7,.9,1),(.13,.095,.085,.105,.03))*(1.05,.85,.95)[k];cr=np.interp(u,(0,.2,.5,1),(.0,.045,.055,.045));hh=np.interp(u,(0,.3,1),(.052,.034,.026))
        W=[(-(b+c_),-(b+c_*.55),-b,0,b,b+c_*.55,b+c_) for b,c_ in zip(wd,cr)];H=[(-.012,y+.012,y-.004,y,y-.004,y+.012,-.012) for y in hh];mid=[ramp(np.array([q_]),(0xFFC850,0xFF8A22,0xFF5A14,0xC02A0A))[0] for q_ in u];red=[ramp(np.array([q_]),(0xFF8A22,0xF0500F,0xB02408,0x6A1A10))[0] for q_ in u]
        strip(s,P,W,[(0x2E262C,0x54464E,red[i],mid[i],red[i],0x54464E,0x2E262C) for i in range(K)],H,[(0,0,1-.45*q_,1-.25*q_,1-.45*q_,0,0) for q_ in u])
    for a,q,z in((1.6,1.02,.13),(2.05,1.16,.08),(3.6,1.06,.12),(5.5,1.05,.14),(5.95,1.18,.07),(.0,1.12,.09)): s.mesh(chip(rng,np.cos(a)*q,np.sin(a)*q,z),.4,dist=.3)
    return s.save('vent0')
OBS=((0x5A2A6E,0x33245A,0x241C46,0x3A3068,0x6E62B0),(0x6A2A5C,0x3A2660,0x2A2050,0x463A78,0x8478C4))
def obsidian(i):
    """обсидиан: чёрно-лиловое стекло тонкими лезвиями, грани ловят свет, основание вросло в застывшую корку"""
    s=S();rng=np.random.default_rng(1160+i);ms=[]
    for k in range(8 if i==0 else 6):
        a=k*2.39996;q=.34*np.sqrt(k/7) if k else 0;d=V(np.cos(a)*q*1.55,1,np.sin(a)*q*1.55);L=(1.95 if i==0 else 1.30)*(1-.52*q/.34)*rng.uniform(.85,1.1);ms.append(gem(RG,rng,V(np.cos(a)*q,-.05,np.sin(a)*q),d,L,.235-.11*q,OBS[k%2],n=5 if k%3 else 6,edge=0xA99CF0,face=.34,flat=.70))
    for k in range(7): a=k*.898+rng.uniform(-.2,.2);e=V(np.cos(a),0,np.sin(a));ms.append(gem(RG,rng,e*.42+V(0,-.04,0),e*rng.uniform(.7,1.1)+V(0,1,0),rng.uniform(.24,.46),rng.uniform(.055,.085),OBS[k%2],n=4,edge=0xA99CF0,flat=.8))
    g=[(np.cos(a)*q_,np.sin(a)*q_,z) for a,q_,z in((.2,.44,.17),(1.2,.50,.14),(2.2,.45,.18),(3.3,.50,.13),(4.3,.46,.17),(5.3,.50,.15))];ms+=[chip(rng,*q_) for q_ in g]+[ember(rng,np.cos(a)*.60,np.sin(a)*.60,.06) for a in(.8,2.8,4.9)]
    s.mesh(ms,.5,dist=.5);return s.save(f'obsidian{i}')
def pebbles():
    s=S();rng=np.random.default_rng(1240);s.mesh([chip(rng,np.cos(a)*q,np.sin(a)*q,z,None,10) for a,q,z in((.3,.10,.135),(1.7,.31,.10),(3.3,.30,.11),(5.4,.40,.085))],.45,dist=.3);return s.save('pebbles4')
def cinders():
    s=S();rng=np.random.default_rng(1250);ms=[]
    for k in range(7): a=k*2.4;q=.44*np.sqrt(k/7);z=rng.uniform(.05,.10);ms.append(ember(rng,np.cos(a)*q,np.sin(a)*q,z) if k%3==0 else chip(rng,np.cos(a)*q,np.sin(a)*q,z,None,10))
    s.mesh(ms,.3,dist=.25);return s.save('cinders')
def lavacrack():
    """трещина в земле: ломаный путь, рваные тёмные края приподняты, внутри узкая полоса жара, к концам гаснет"""
    s=S();rng=np.random.default_rng(1283)
    def run(a,p,L,w,depth):
        P=[np.array(p,float)];K=8 if depth else 4;b=a
        for j in range(K): b=a+rng.uniform(-.75,.75);a+=rng.uniform(-.16,.16);P.append(P[-1]+np.array([np.cos(b),np.sin(b)])*L/K*rng.uniform(.7,1.3))
        n=K+1;u=np.linspace(0,1,n);wd=w*(1-u)**.8*rng.uniform(.65,1.35,n)+.002;g=[ramp(np.array([q]),k)[0] for q in u for k in((0xFFC850,0xFF8A22,0xF0500F,0x8A1E0A),(0xF0601A,0xD8380C,0x9A2008,0x3E1410))];mid,red=g[0::2],g[1::2]
        lip=lambda: rng.uniform(.016,.034)*(1-u*.6)+.004
        l1,l2=lip(),lip();strip(s,P,[(-(b_+x+.030),-(b_+x*.5),-b_,0,b_,b_+y*.5,b_+y+.030) for b_,x,y in zip(wd,l1,l2)],[(0x54464C,0x30252A,red[i],mid[i],red[i],0x30252A,0x54464C) for i in range(n)],[(-.008,.020*(1-q*.5),.012,.012,.012,.020*(1-q*.5),-.008) for q in u],[(0,0,.9-.6*q,1-.35*q,.9-.6*q,0,0) for q in u])
        if depth:
            for j,sg in((2,1),(5,-1)): run(a+sg*rng.uniform(.7,1.1),P[j],L*rng.uniform(.28,.42),wd[j]*.7,0)
    for k in range(3): run(k*2.1+.3,(0,0),rng.uniform(.80,1.0),.046,1)
    return s.save('lavacrack')
ALL=dict(basalt0=(basalt,0),basalt1=(basalt,1),basaltwall0=(basaltwall,0),basaltwall1=(basaltwall,1),vent0=(vent,),obsidian0=(obsidian,0),obsidian1=(obsidian,1),pebbles4=(pebbles,),cinders=(cinders,),lavacrack=(lavacrack,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
