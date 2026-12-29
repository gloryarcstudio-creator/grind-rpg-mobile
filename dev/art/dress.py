"""Одежда и волосы людей: плащ со складками, каймой и знаком, юбка в складку, пряди волос, меховые воротники, тень в складках ткани."""
from fur import *
sm=lambda a,b,x:np.clip((np.asarray(x,float)-a)/(b-a),0,1)**2*(3-2*np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def tone_(c): c=hexc(c) if np.ndim(c)==0 else np.asarray(c,float);return COOL if c[2]>max(c[0],c[1])*1.05 else WARM if c[0]>c[2]*1.15 else EVEN
def chain(rig,m,ys,bones):
    """веса по высоте между костями цепочки"""
    y=m.v[:,1];w=np.zeros((len(y),len(rig.names)))
    for i,b in enumerate(bones): w[:,rig.i(b)]=np.interp(-y,[-v for v in ys],np.eye(len(ys))[i])
    m.w=w/w.sum(1,keepdims=True);return m
# ---------- знаки на плащах: выпуклые кусочки (цвет, точки против часовой), клетка от -1 до 1 ----------
def star_(n,r0,r1,t0=0.): return [(np.sin(t0+i*np.pi/n)*(r1 if i%2 else r0),np.cos(t0+i*np.pi/n)*(r1 if i%2 else r0)) for i in range(2*n)]
def leaf_(x,y,a,L,w): a=np.radians(a);d=np.array([np.sin(a),np.cos(a)]);n=np.array([d[1],-d[0]]);c=np.array([x,y]);return [tuple(c),tuple(c+d*L*.45+n*w),tuple(c+d*L),tuple(c+d*L*.45-n*w)]
def ribbon_(col,p,w):
    """линия ровной толщины по точкам"""
    p=np.array(p,float);t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];n=np.c_[-t[:,1],t[:,0]]*w;return [(col,[tuple(p[i]+n[i]),tuple(p[i]-n[i]),tuple(p[i+1]-n[i+1]),tuple(p[i+1]+n[i+1])]) for i in range(len(p)-1)]
def signs(k,a,b):
    """a — основной цвет знака, b — второй"""
    r=lambda n,R,x=0,y=0:[(x+R*np.sin(i*2*np.pi/n),y+R*np.cos(i*2*np.pi/n)) for i in range(n)]
    if k=='flame': return [(a,leaf_(0,-.9,0,1.9,.42)),(a,leaf_(-.12,-.9,-24,1.35,.30)),(a,leaf_(.12,-.9,24,1.35,.30)),(b,leaf_(0,-.72,0,1.05,.22))]
    if k=='fox': return [(a,[(-.75,.25),(0,-.8),(.75,.25),(0,.42)]),(a,[(-.78,.95),(-.75,.25),(-.12,.40)]),(a,[(.78,.95),(.12,.40),(.75,.25)]),(b,[(-.70,.12),(0,-.8),(-.10,.02)]),(b,[(.70,.12),(.10,.02),(0,-.8)])]
    if k=='herb': return [(a,leaf_(0,-.95,0,1.95,.34))]+[(a if i%2 else b,leaf_(0,-.75+.42*i,s*58,.86-.14*i,.17)) for i in range(3) for s in(-1,1)]+[(b,leaf_(0,-.95,0,1.75,.05))]
    if k=='hammer': return [(a,[(-.85,.92),(-.85,.05),(.85,.05),(.85,.92)]),(b,[(-.36,.92),(-.36,.05),(-.16,.05),(-.16,.92)]),(b,[(.16,.92),(.16,.05),(.36,.05),(.36,.92)]),(a,[(-.13,.12),(-.13,-.95),(.13,-.95),(.13,.12)])]
    if k=='claw': return [(a,leaf_(-.62+.42*i,.95-.10*abs(i-1.5),188-4*i,1.75-.18*abs(i-1.5),.13)) for i in range(4)]
    if k=='snow': return [(a,leaf_(0,0,60*i,1.,.10)) for i in range(6)]+[(a,leaf_(np.sin(np.radians(60*i))*.48,np.cos(np.radians(60*i))*.48,60*i+s*52,.36,.07)) for i in range(6) for s in(-1,1)]+[(b,r(6,.20))]
    if k=='sun': return [(a if i%2 else b,leaf_(np.sin(t)*.44,np.cos(t)*.44,np.degrees(t),.42 if i%2 else .56,.14)) for i in range(12) for t in[i*np.pi/6]]+[(a,r(10,.42)),(b,r(8,.24))]
    if k=='wind':
        c=lambda x,y,R,t0,t1,n:[(x+R*np.cos(np.radians(t)),y+R*np.sin(np.radians(t))) for t in np.linspace(t0,t1,n)]
        m=lambda p:[(-x,y) for x,y in p]     # со спины знак виден зеркально
        return ribbon_(a,m([(-1.05,.10)]+c(.45,.38,.28,-90,170,7)),.10)+ribbon_(b,m([(-.75,-.20)]+c(.72,-.02,.18,-90,120,5)),.09)+ribbon_(a,m([(-1.05,-.50)]+c(.10,-.72,.22,90,-150,6)),.10)
    if k=='ember': return [(a,q) for q in(leaf_(0,-.2,0,1.15,.24),leaf_(0,.2,180,1.15,.24),leaf_(-.2,0,90,1.05,.20),leaf_(.2,0,-90,1.05,.20))]+[(b,leaf_(0,-.0,45+90*i,.62,.11)) for i in range(4)]+[(b,r(6,.20))]
    if k=='shield': return [(a,[(-.72,.80),(-.72,-.05),(0,-.95),(.72,-.05),(.72,.80),(0,.95)]),(b,[(-.50,.50),(-.50,.16),(0,-.30),(.50,.16),(.50,.50),(0,.05)]),(b,[(-.40,.0),(0,-.42),(.40,.0),(0,-.68)])]
    if k=='moon': return [(a,[(np.cos(t)*.9-.1,np.sin(t)*.9),(np.cos(t)*.9*.62+.16,np.sin(t)*.9*.86),(np.cos(u)*.9*.62+.16,np.sin(u)*.9*.86),(np.cos(u)*.9-.1,np.sin(u)*.9)]) for i in range(9) for t,u in[(np.radians(62+26*i),np.radians(62+26*(i+1)))]]+[(b,star_(4,.34,.11)[j-1:j+1]+[(0,0)]) for j in range(1,8)]+[(b,[star_(4,.34,.11)[7],star_(4,.34,.11)[0],(0,0)])]
    if k=='wing':     # ворон с раскрытыми крыльями
        w=lambda s:[(b if i in(1,3) else a,[(s*x,y) for x,y in leaf_(.06+.05*i,.30-.10*i,t,L,.105)]) for i,(t,L) in enumerate(((52,1.02),(68,1.10),(84,1.02),(100,.84),(118,.62)))]
        return w(1)+w(-1)+[(a,leaf_(0,-.95,0,1.30,.17)),(a,leaf_(-.10,-.90,-9,.70,.08)),(a,leaf_(.10,-.90,9,.70,.08)),(a,r(7,.15,0,.46)),(b,[(-.13,.52),(-.34,.40),(-.10,.36)])]
    if k=='skull': return [(a,r(9,.62,0,.22)),(a,[(-.34,-.25),(-.28,-.80),(.28,-.80),(.34,-.25)]),(b,r(6,.19,-.25,.16)),(b,r(6,.19,.25,.16)),(b,[(-.08,-.22),(.08,-.22),(0,-.04)])]
    if k=='gaze':      # око со спиралью вместо зрачка и пятью лучами
        q=[(.34*t/11*np.cos(t*.95),.34*t/11*np.sin(t*.95)) for t in range(12)];lid=lambda s:[(x,s*.46*(1-abs(x)**1.7)) for x in np.linspace(-1,1,9)]
        return ribbon_(a,lid(1),.075)+ribbon_(a,lid(-1),.075)+ribbon_(b,q,.045)+[(a,leaf_(.36*i,.60-.05*i*i,14*i,.46-.07*abs(i),.085)) for i in(-2,-1,0,1,2)]+[(a,leaf_(.30*i,-.58+.05*i*i,180-16*i,.40-.10*abs(i),.070)) for i in(-1,0,1)]
    raise KeyError(k)
def patch_(o,P3,n,c,out):
    """выпуклый лоскут: веер от первой точки"""
    z=len(o[0]);o[0].extend(P3);t=[[0,i,i+1] for i in range(1,len(P3)-1)];a=np.array(P3)
    for q in t:
        if np.cross(a[q[1]]-a[q[0]],a[q[2]]-a[q[0]])@out<0: q[1],q[2]=q[2],q[1]
        o[1].append([z+i for i in q]);o[2].append(c);o[3].append([n]*3)
def cape(rig,col,trim,inner,top=1.455,bot=.42,w0=.2,w1=.36,jag=.05,z0=-.135,z1=-.27,seed=1,wrap=.13,rows=9,cols=10,fur=None,sign=None,sc=None,sy=.46,sk=.105,stitch=True):
    """плащ: к низу собирается в складки, в глубине складок темнее, у плеч тень, по краю кайма со строчкой, на спине знак"""
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28);S=np.r_[-1,np.linspace(-.90,.90,max(9,cols+1)),1];U=np.r_[np.linspace(0,.925,rows),1.];fold=lambda s,u:np.sin(s*9.4+ph)*u**1.15*(1-.25*abs(s))
    def P(s,u): return V(s*(w0+(w1-w0)*u**.8),top+(bot-top)*u+.02*(1-abs(s))*(1-u),z0+(z1-z0)*u**.7+wrap*(abs(s)**2.2)*(1-.35*u)+.026*fold(s,u))
    lit=lambda s,u:(.70+.38*sm(0,.34,u))*(1-.17*np.clip(fold(s,u),-1,1))*(1-.10*sm(.72,1,u));C0=hexc(col);T0=hexc(trim);t0=tone_(col);t1=tone_(trim);R=len(U);K=len(S);v=[];J=rng.random(K)
    for r,u in enumerate(U):
        for c,s in enumerate(S): p=P(s,u);p[1]+=jag*(J[c]-.3) if r==R-1 else jag*.35*(J[c]-.3) if r==R-2 else 0;v.append(p)
    f=[];fc=[];cc=[]
    for r in range(R-1):
        for c in range(K-1):
            a=r*K+c;q=[[a,a+1,a+K+1],[a,a+K+1,a+K]] if (r+c)%2 else [[a,a+1,a+K],[a+1,a+K+1,a+K]];e=r==R-2 or c in(0,K-2)
            for t in q: f.append(t);fc.append(T0 if e else C0);cc.append([hue(T0,.10+.90*lit(S[i%K],U[i//K]),t1) if e else hue(C0,lit(S[i%K],U[i//K]),t0) for i in t])
    f=np.array(f);v=np.array(v);n=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
    if n[2]>0: f=f[:,::-1];cc=[q[::-1] for q in cc]
    I=hexc(inner);ic=[[hue(I,.72+.40*U[i//K],tone_(inner)) for i in t[::-1]] for t in f];A=len(v)
    o=[M(np.vstack([v,v+[0,0,.016]]),np.vstack([f,f[:,::-1]+A]),np.vstack([np.array(fc),np.tile(I,(len(f),1))]),np.zeros((2*A,len(rig.names))),None,60,None,np.array(cc+ic))]
    q=([],[],[],[]);nb=V(0,.10,-1);nb/=np.linalg.norm(nb);H=top-bot
    if stitch and bot<1.:      # строчка ромбами по кайме
        g=hue(C0 if C0.sum()>T0.sum()*.55 else T0*.55,1.,t0)
        for s in np.linspace(-.82,.82,9): c=P(s,.962)+V(0,jag*.6*(np.interp(s,S,J)-.3),-.007);patch_(q,[c+V(x*.013,y*.020,0) for x,y in((0,1),(1,0),(0,-1),(-1,0))],nb,g,nb)
    if sign:
        sc=sc or (trim,inner)
        for i,(k,pts) in enumerate(signs(sign,*sc)):
            def at(x,y): u=np.clip(sy-y*sk/H,.02,.90);w=w0+(w1-w0)*u**.8;return P(x*sk/w,u)+V(0,0,-.012-.0025*min(i,3))
            T=[[pts[0],pts[j],pts[j+1]] for j in range(1,len(pts)-1)];big=.045/sk       # крупный кусок дробится, чтобы лечь по складкам
            while T:
                t=T.pop();e=[np.hypot(t[j][0]-t[(j+1)%3][0],t[j][1]-t[(j+1)%3][1]) for j in range(3)];j=int(np.argmax(e))
                if e[j]>big: p,q_,r=t[j],t[(j+1)%3],t[(j+2)%3];m_=((p[0]+q_[0])/2,(p[1]+q_[1])/2);T+=[[p,m_,r],[m_,q_,r]]
                else: patch_(q,[at(*p) for p in t],nb,hue(hexc(k),.98,tone_(k)),nb)
    if q[0]: o.append(M(np.array(q[0]),q[1],np.array(q[2]),np.zeros((len(q[0]),len(rig.names))),None,24,np.array(q[3])))
    return chain(rig,M.join(o),[top-.02,top-.3,top-.62,bot-.1],['Chest','Cape1','Cape2','Cape3'])
def skirt(rig,col,trim,top=1.03,bot=.3,r0=.155,r1=.3,n=16,rows=6,front=0,seed=2,zc=0.0,dz=.8,inner=None):
    """юбка мантии в складку: сверху держится за таз, ниже идёт за бёдрами; складка светлая на гребне и тёмная в глубине"""
    k=8 if n>=16 else 7;n=k*3;a=np.arange(n)*2*np.pi/n;R_=[];U=np.r_[np.linspace(0,.90,rows),1.];pl=np.cos(a*k);kk=[]
    for u in U:
        rad=r0+(r1-r0)*u**.9;rad=rad*(1+(.015+.075*u)*pl);y=np.full(n,top+(bot-top)*u)+u**6*(.03*pl+front*np.maximum(0,np.cos(a-np.pi/2))**4)
        R_.append(np.c_[np.cos(a)*rad,y,np.sin(a)*rad*dz+zc]);kk.append((.74+.34*sm(0,.45,u)-.10*sm(.75,1,u))*(1+(.05+.17*u)*pl))
    v=np.vstack(R_);kk=np.concatenate(kk);f=[];fc=[];cc=[];C0=hexc(col);T0=hexc(trim);t0=tone_(col);t1=tone_(trim)
    for r in range(rows):
        for i in range(n):
            p=r*n+i;q=r*n+(i+1)%n;e=r==rows-1
            for t in([p,q+n,q],[p,p+n,q+n]): f.append(t);fc.append(T0 if e else C0);cc.append([hue(T0,.15+.85*kk[j],t1) if e else hue(C0,kk[j],t0) for j in t])
    f=np.array(f);A=len(v);I=hexc(inner or col)*.6;c=v[f[0]];nn=np.cross(c[1]-c[0],c[2]-c[0])
    if nn@(c.mean(0)*[1,0,1])<0: f=f[:,::-1];cc=[q[::-1] for q in cc]
    v=np.vstack([v,v*[.94,1,.94]]);F=np.vstack([f,f[:,::-1]+A]);C=np.vstack([np.array(fc),np.tile(I,(len(f),1))]);cc=np.concatenate([np.array(cc),np.tile(I,(len(f),3,1))])
    u=np.clip((top-v[:,1])/(top-bot),0,1);side=1/(1+np.exp(-v[:,0]*16));w=np.zeros((len(v),len(rig.names)));k1=np.clip(u*1.6,0,.88);w[:,0]=1-k1;low=np.clip((u-.55)*1.1,0,.5)
    for s,x in(('.L',side),('.R',1-side)): w[:,rig.i('UpperLeg'+s)]+=k1*x*(1-low);w[:,rig.i('LowerLeg'+s)]+=k1*x*low
    return M(v,F,C,w,None,55,None,cc)
def robe(rig,col,trim,lace,top=1.03,bot=.3,r0=.155,r1=.3,front=0,seed=2,zc=0.0,dz=.8,inner=None,k=9,teeth=24,wave=1.):
    """нарядный подол: складки разной ширины с острым гребнем и глубокой тенью, понизу кайма, над ней вышивка зубцами между двумя шнурами.
    lace — цвета вышивки: шнур и зубцы. Золотая нить потом блестит как металл, см. polish.py"""
    rng=np.random.default_rng(seed);n=teeth*2;a=np.arange(n)*2*np.pi/n;ph=np.sort(rng.uniform(-.16,.16,k)+np.arange(k))/k*2*np.pi;am=rng.uniform(.65,1.25,k)
    x=np.interp(a,np.r_[ph[-1]-2*np.pi,ph,ph[0]+2*np.pi],np.arange(-1,k+1));t=x-np.floor(x);pl=(1-2*np.abs(np.sin(np.pi*t))**.8)*np.interp(x%k,np.arange(k+1),np.r_[am,am[0]]);fine=np.cos(a*k*2.3+rng.uniform(0,6))
    U=np.array([0,.10,.24,.40,.56,.70,.79,.810,.870,.890,.945,1.]);kind=['c']*6+['l','t','l','c','e'];R_=[];kk=[]
    for u in U:
        rad=r0+(r1-r0)*u**.9;rad=rad*(1+wave*((.012+.085*u)*pl+.012*u*fine)+(.010 if .80<u<.88 else .016 if u>.94 else 0));y=np.full(n,top+(bot-top)*u)+u**6*(.03*pl+front*np.maximum(0,np.cos(a-np.pi/2))**4)
        R_.append(np.c_[np.cos(a)*rad,y,np.sin(a)*rad*dz+zc]);kk.append((.70+.40*sm(0,.42,u)-.12*sm(.80,1,u))*(1+(.07+.25*u)*pl+.05*u*fine))
    v=np.vstack(R_);kk=np.clip(np.concatenate(kk),.28,1.34);f=[];fc=[];cc=[];C0,T0,L0,L1=[hexc(q) for q in(col,trim,*lace)];tn=lambda q:tone_(q)
    for r in range(len(U)-1):
        for i in range(n):
            p=r*n+i;q=r*n+(i+1)%n;w=kind[r];T=([p,q+n,q],[p,p+n,q+n]) if i%2 else ([p,p+n,q],[q,p+n,q+n])
            for j_,t in enumerate(T):
                # зубец смотрит остриём вверх и занимает два столбца
                up=(j_==1);c=C0 if w=='c' else L0 if w=='l' else T0 if w=='e' else (L1 if up else C0);f.append(t);fc.append(c);cc.append([hue(c,.12+.88*kk[j],tn(c)) for j in t])
    f=np.array(f);A=len(v);I=hexc(inner or col)*.6;c=v[f[0]];nn=np.cross(c[1]-c[0],c[2]-c[0])
    if nn@(c.mean(0)*[1,0,1])<0: f=f[:,::-1];cc=[q[::-1] for q in cc]
    v=np.vstack([v,v*[.94,1,.94]]);F=np.vstack([f,f[:,::-1]+A]);C=np.vstack([np.array(fc),np.tile(I,(len(f),1))]);cc=np.concatenate([np.array(cc),np.tile(I,(len(f),3,1))])
    return M(v,F,C,sway_(rig,v,top,bot),None,60,None,cc)
def tatters(rig,col,trim,inner,top=1.02,bot=.60,r0=.128,r1=.215,seed=31,jag=.12,dz=.84,k=8,zc=0.,rows=6,edge=.022,strips=11,fade=None):
    """истлевший подол: складки, край висит языками разной длины, по самому краю выцветшая бахрома или кайма trim. fade — цвет, в который ткань выгорает книзу"""
    rng=np.random.default_rng(seed);n=strips*4;a=np.arange(n)*2*np.pi/n;pk=rng.uniform(.25,1.,strips);x=np.arange(n)/4;i0=x.astype(int);t=x-i0;tri=1-np.abs(2*t-1);dp=pk[i0]*tri**.85+.10*rng.random(n)-.30        # язык: корень на стыках, острие посередине
    ph=rng.uniform(0,6.3,3);pl=.60*np.cos(k*a+ph[0])+.40*np.cos((k*1.7//1)*a+ph[1]);us=np.r_[np.linspace(0,.72,rows-2),.88,1.];G=[];K=[];C0,T0=hexc(col),hexc(trim);F0=hexc(fade) if fade is not None else C0*.80+.06
    for u in us:
        q=(r0+(r1-r0)*u**.85)*(1+(.015+.075*u)*pl);y=top+(bot-top)*u-jag*np.clip((u-.45)/.55,0,1)**1.3*dp;G.append(np.c_[np.cos(a)*q,y,np.sin(a)*q*dz+zc]);w=np.clip((u-.35)/.65,0,1);s=(.66+.42*min(1,u*2.4))*(1+(.08+.24*u)*pl);K.append(np.clip((C0*(1-.55*w)+F0*.55*w)[None]*s[:,None],0,1))
    e=G[-1]-np.array([0,edge,0])*(.6+.8*rng.random(n))[:,None];G.append(e);K.append(np.clip(T0[None]*(.86+.22*pl)[:,None],0,1));G=np.array(G);K=np.array(K);R=len(G)
    v=G.reshape(-1,3);c=K.reshape(-1,3);f=[]
    for i in range(R-1):
        for j in range(n): p=i*n+j;q=i*n+(j+1)%n;f+=[[p,p+n,q+n],[p,q+n,q]] if (j//2)%2 else [[p,p+n,q],[q,p+n,q+n]]
    f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (z*(v[f].mean(1)*[1,0,1])).sum()<0: f=f[:,::-1];z=-z
    nn=np.zeros_like(v)
    for j in range(3): np.add.at(nn,f[:,j],z)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;cc=c[f];last=np.repeat(np.arange(R-1),2*n)==R-2;cc[last]=cc[last]*.45+T0*.55*np.ones(3)      # граница каймы резкая
    A=len(v);I=hexc(inner);vi=v-nn*.006;V2=np.vstack([v,vi]);F=np.vstack([f,f[:,::-1]+A]);ci=np.clip(I*(.8+.5*np.clip((top-vi[f[:,::-1]][...,1:2])/(top-bot),0,1)),0,1);N=np.concatenate([nn[f],-nn[f[:,::-1]]]);C=np.concatenate([cc,ci])
    return M(V2,F,C.mean(1),sway_(rig,V2,top,bot),None,80,N,C)
def sway_(rig,v,top,bot):
    u=np.clip((top-v[:,1])/(top-bot),0,1);side=1/(1+np.exp(-v[:,0]*16));w=np.zeros((len(v),len(rig.names)));k1=np.clip(u*1.6,0,.88);w[:,0]=1-k1;low=np.clip((u-.55)*1.1,0,.5)
    for s,x in(('.L',side),('.R',1-side)): w[:,rig.i('UpperLeg'+s)]+=k1*x*(1-low);w[:,rig.i('LowerLeg'+s)]+=k1*x*low
    return w
# ---------- волосы ----------
def LOW(p,b,q):
    """пряди только ниже шапки, чтобы не протыкали её"""
    return p[1]<1.755
def pick(m,cols):
    """какие треугольники этого цвета"""
    q=np.zeros(len(m.f),bool)
    for c in cols: q|=np.abs(m.fc-hexc(c)).max(1)<.006
    return q
def tress(r,m,cols,L=.13,W=.017,gap=.036,flow=None,tone=None,seed=1,k=(.58,1.,1.20),steps=3,lift=.007,ok=None,mix=.12,under=.72,n=7000,face=True):
    """пряди волос: лента идёт по голове за направлением роста, у корня тёмная, на конце светлая. cols — цвета, которые считать волосами.
    face: пряди у лба расходятся к вискам и не ложатся на лицо"""
    on=lambda p:face and abs(p[0])<.088 and 1.50<p[1]<1.765 and p[2]>.050
    i=pick(m,cols);rng=np.random.default_rng(seed)
    if not i.any(): print('волос не нашлось');return m
    e=m.own('nn')[i] if m.nn is not None else None;h=M(m.v,m.f[i],m.fc[i],m.w,m.em[i],24,e,None);nm=r.names;D=spots(h,n,lambda p,b,q:1e-6,lambda p,b,q:True,seed);X=np.array([d[0] for d in D]);N=np.array([d[1] for d in D]);Wt=np.array([d[2] for d in D]);Cl=np.array([d[3] for d in D]);T=cKDTree(X)
    crown=V(0,X[:,1].max()-.01,-.03)
    def fl(b,p,q):
        if b.startswith('Tail'): return V(0,-1,-.25)
        s=np.clip((crown[1]-p[1])/.10,0,1);d=p-crown;o=V(np.sign(p[0]+.012)*1.5,.25,-.5)*np.clip((p[2]-.02)/.05,0,1) if face and p[1]>1.72 else 0;return unit(V(d[0],0,d[2]))*(1-.85*s)+V(0,-.25-.9*s,0)+o
    G=flow or fl;vs=[];fs=[];cs=[];ws=[];ns=[];cc=[];z=0;off=np.zeros(len(X),bool);S=[];tn=tone or tone_(cols[0])
    for j in rng.permutation(len(X)):
        if off[j] or(ok is not None and not ok(X[j],nm[Wt[j].argmax()],N[j])): continue
        off[T.query_ball_point(X[j],gap)]=True;l=L*rng.uniform(.75,1.25);w=W*rng.uniform(.75,1.3);p=X[j];q=N[j];wt=Wt[j];g=1+rng.uniform(-mix,mix);c=Cl[j];side=rng.normal()*.16;line=[(p-q*.004,q,wt)];d=None
        for s in range(steps):
            b=nm[wt.argmax()];d=unit(G(b,p,q));d=unit(d-q*(d@q)+np.cross(q,d)*side);t=p+d*l/steps;dd,i2=T.query(t)
            if dd<l/steps*.75 and s<steps-1 or dd<l/steps*.4: p=X[i2]+(t-X[i2])-N[i2]*((t-X[i2])@N[i2]);q=N[i2];wt=Wt[i2];line.append((p+q*lift*(1+.6*s),q,wt))
            else: p=t;line.append((p+q*lift*(1+.6*s),q,wt))
        if any(on(a) for a,_,_ in line): continue
        if any(np.linalg.norm(line[i+1][0]-line[i][0])>l/steps*2.2 for i in range(len(line)-1)): continue      # прядь перескочила на другую сторону головы
        S.append(D[j]);a0,n0,w0=line[0];v=[a0];nn=[n0];wq=[w0];kc=[k[0]]
        for s,(a,q_,w_) in enumerate(line[1:-1]): x=unit(np.cross(q_,d));ww=w*(1.,.82)[min(s,1)];v+=[a+x*ww,a-x*ww];nn+=[unit(q_+x*.35),unit(q_-x*.35)];wq+=[w_,w_];kk=k[0]+(k[2]-k[0])*(s+1)/steps*1.05;kc+=[kk,kk*.93]
        v.append(line[-1][0]);nn.append(line[-1][1]);wq.append(line[-1][2]);kc.append(k[2]);e=len(v)-1;t=[[0,1,2]]
        for s in range(steps-2): o=1+2*s;t+=[[o,o+2,o+3],[o,o+3,o+1]]
        t.append([e-2,e,e-1])
        if np.cross(v[1]-v[0],v[2]-v[0])@n0<0: t=[q_[::-1] for q_ in t]
        C=[hue(c,x*g,tn) for x in kc];vs+=v;ws+=wq;fs+=[[y+z for y in q_] for q_ in t];cs+=[c]*len(t);ns+=[[nn[y] for y in q_] for q_ in t];cc+=[[C[y] for y in q_] for q_ in t];z+=len(v)
    b=M(m.v,m.f[i],m.fc[i],m.w,m.em[i],m.cr[i]);b.cr=m.cr[i];under_(b,S,np.full(len(nm),gap),under,tn);m.nn=m.own('nn') if b.nn is not None else m.nn;m.cc=m.own('cc').copy()
    if b.cc is not None: m.cc[i]=b.cc;m.fc=m.fc.copy();m.fc[i]=b.fc;m.cr=np.asarray(m.cr,float).copy();m.cr[i]=b.cr
    return M.join([m,M(vs,fs,cs,np.array(ws),None,24,np.array(ns),np.array(cc))])
def beardy(r,m,cols,L=.10,W=.014,gap=.028,seed=5,**k):
    """борода: пряди сходятся вниз к кончику"""
    m=tress(r,m,cols,L,W,gap,lambda b,p,q:V(-p[0]*2.2,-1,.05),seed=seed,face=False,**k)
    if 'Mouth' in r.names: from mien import hang;hang(r,m)
    return m
def ruff(r,m,L=.075,W=.34,gap=.42,tone=EVEN,seed=3,lift=.30,k=(.60,.95,1.14),**kw):
    """меховой воротник: пряди торчат наружу и вниз"""
    return M.join([m,pelt(r,m,L,W,lift,gap,tone,seed=seed,k=k,calm=0.,flow=lambda b,p,q:V(p[0]*3,-.55,(p[2]+.02)*3)+q*.2,n=4000,**kw)])
def brush(r,m,L=.12,W=.24,gap=.36,tone=WARM,seed=4,lift=.16,**kw):
    """пушистый хвост: пряди вдоль хвоста"""
    return M.join([m,pelt(r,m,L,W,lift,gap,tone,seed=seed,calm=0.,flow=lambda b,p,q:V(0,-1,-.25),n=5000,**kw)])
def relief(m,k=.42,skip=()):
    """ткань и железо: углы светлее, впадины темнее. Работает по изгибу поверхности в каждой точке, новых треугольников не добавляет"""
    v,f=m.v,m.f;_,q=np.unique(np.round(v*20000).astype(int),axis=0,return_inverse=True);q=q.ravel();g=q[f];n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);a=np.linalg.norm(n,axis=1);n/=np.maximum(a,1e-12)[:,None];c=v[f].mean(1)
    E=np.sort(np.vstack([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);F=np.tile(np.arange(len(f)),3);o=np.lexsort((E[:,1],E[:,0]));E=E[o];F=F[o];s=np.where((E[1:]==E[:-1]).all(1))[0];A=F[s];B=F[s+1];d=np.einsum('ij,ij->i',n[A],c[A]-c[B])+np.einsum('ij,ij->i',n[B],c[B]-c[A])
    l=np.linalg.norm(c[A]-c[B],axis=1);h=np.clip(d/np.maximum(l,1e-6),-1.2,1.2);K=np.zeros(q.max()+1);Z=np.zeros(q.max()+1)
    for j in(0,1): np.add.at(K,E[s,j],h);np.add.at(Z,E[s,j],1)
    K/=np.maximum(Z,1);x=np.clip(1+k*(K-np.clip(np.median(K),0,.2)),.72,1.16);skipf=pick(m,skip) if len(skip) else np.zeros(len(f),bool);skipf|=m.em>.02;cc=m.own('cc').copy();free=np.isnan(cc[:,:,0]);N=len(f)
    for i in range(N):
        if skipf[i]: continue
        t=tone_(m.fc[i])
        for j in range(3):
            if free[i,j]: cc[i,j]=hue(m.fc[i],x[g[i,j]],t)
    m.cc=cc;return m
