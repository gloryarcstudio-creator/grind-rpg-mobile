"""Причёски героинь. Прядь — изогнутая лента с выпуклой спинкой, широкая у середины и острая на конце: у корня тёмная, к концу светлая.
Под прядями гладкая шапка волос, чтобы не просвечивала кожа. Всё в осях головы до headscale: x влево, y вверх, z вперёд."""
from sculpt import *
from fur import hue,WARM,COOL,EVEN
from tress import C0,RAD,curve,weights,lock,comb,Tress,fine
def on(az,el,h=.010):
    """точка на голове: az — градусы от лица к левому уху, el — вверх, h — высота над кожей"""
    a,e=np.radians(az),np.radians(el);d=V(np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e));return C0+d*(RAD+h)
def ribbon(r,pts,w,cols,t=.42,n=7,shape=(.55,.95,1.,.92,.74,.44,.04),bone='Head',out=None,twist=0.,tone=WARM,seed=0,k=1.,em=None):
    """прядь дальним планом, лентой: pts — путь, w — полуширина, cols — цвета от корня к концу, t — толщина в долях ширины, shape — ширина вдоль пряди.
    bone — кость или [(кость, доля пути)…], out — от чего прядь отвёрнута наружу"""
    c=curve(pts,n);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];o=C0 if out is None else V(*out);u=np.linspace(0,1,n);W=w*np.interp(u,np.linspace(0,1,len(shape)),shape);v=[];rng=np.random.default_rng(seed*7+int(abs(c[0]@[911,177,53])*1e3)%9973)
    prof,shade=(((-1,0.),(-.50,.86),(.50,.86),(1,0.),(0,-.30)),(.86,1.04,1.04,.86,.60)) if n>3 else (((-1,0.),(0,.92),(1,0.)),(.80,1.08,.80));m=len(prof);K=np.array([hexc(x) for x in cols]);g=1+rng.uniform(-.07,.07);cc=[];tw=np.radians(twist)
    for i in range(n):
        N=c[i]-o;N[1]*=.35 if c[i][1]<1.70 else 1.;N=N-T[i]*(N@T[i]);N/=max(np.linalg.norm(N),1e-9);X=np.cross(T[i],N);a=tw*u[i];X,N=X*np.cos(a)+N*np.sin(a),N*np.cos(a)-X*np.sin(a);v+=[c[i]+X*W[i]*x+N*W[i]*t*y for x,y in prof]
        q=u[i]*(len(K)-1);j=min(int(q),len(K)-2);b=K[j]+(K[j+1]-K[j])*(q-j);cc+=[np.clip(b*g*l,0,1) for l in shade]
    f=[]
    for i in range(n-1):
        for j in range(m): a=i*m+j;b=i*m+(j+1)%m;f+=[[a,b,b+m],[a,b+m,a+m]]
    v=np.array(v);f=np.array(f);cc=np.array(cc);x=v[f];nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);ok=np.linalg.norm(nn,axis=1)>1e-11
    # прядь круглая: свет плавно переходит через спинку, у изнанки он свой. По бокам прядь повёрнута в сторону, поэтому соседние пряди видны порознь
    G=v.reshape(n,m,3);tg=np.gradient(G.mean(1),axis=0);tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9);FR=np.zeros((n,m,3));BK=np.zeros((n,m,3));last=m-1 if m>3 else m-1
    for i in range(n):
        X=G[i,last if m==3 else 3]-G[i,0];X=X-tg[i]*(X@tg[i]);X/=max(np.linalg.norm(X),1e-9);U=np.cross(X,tg[i]);U=U*(1 if (G[i,1]-G[i,0])@U>=0 else -1)
        dw=np.gradient(W)[i]/max(np.linalg.norm(np.gradient(c,axis=0)[i]),1e-9)      # где прядь сужается, свет чуть повёрнут к концу
        for j,(px,py) in enumerate(prof): q=U*(.42+.58*max(py,0.))+X*px*(.86 if m>3 else .7)-tg[i]*np.clip(dw,-.6,.6);FR[i,j]=q/np.linalg.norm(q);q=-U+X*px*.35;BK[i,j]=q/np.linalg.norm(q)
    FR=FR.reshape(-1,3);BK=BK.reshape(-1,3);back=np.tile(np.repeat(np.arange(m)>=(m-2 if m>3 else m-1),2),n-1);NN=np.where(back[:,None,None],BK[f],FR[f])
    if (nn*(x.mean(1)-c[np.repeat(np.arange(n-1),2*m)])).sum()<0: f=f[:,::-1];NN=NN[:,::-1]
    f=f[ok];NN=NN[ok];wt=np.zeros((len(v),len(r.names)));uu=np.repeat(u,m);e=np.zeros(len(f)) if em is None else np.where(u[np.minimum(f.min(1)//m,n-1)]>=em,.8,0.)
    if isinstance(bone,np.ndarray): return M(v,f,cc[f].mean(1),np.tile(bone,(len(v),1)),e,52,NN,cc[f])
    B=[(bone,0)] if isinstance(bone,str) else bone
    wt=weights(r,B,uu)
    return M(v,f,cc[f].mean(1),wt/wt.sum(1,keepdims=True),e,52,NN,cc[f])
def cap_(r,col,line=62.,low=1.62,ears=True,fat=0.,tris=420,back=.0):
    """гладкая основа: темя и затылок. line — на какой высоте лба начинаются волосы, low — докуда они спускаются сзади"""
    p=[ell((0,1.742,-.012),(.1015+fat,.0960+fat,.1115+fat),col,'Head'),ell((0,(1.70+low)/2,-.052-back),(.088+fat,(1.76-low)/2,.062+fat),col,'Head',k=.03)]
    y=C0[1]+RAD[1]*np.sin(np.radians(line));p.append(ell((0,y-.118,.128),(.092,.118,.115),col,'Head',k=.012,sub=True))
    if ears: p+=[ell((s*.112,1.688,.004),(.026,.036,.030),col,'Head',k=.012,sub=True) for s in(-1,1)]
    return sculpt(r,p,.0085,tris,crease=60,jit=0.,smooth=.006)
def braid(r,pts,w,cols,n=9,bone='Head',end=None,tip=None,out=None,k=.62,fine=4):
    """коса: пары встречных зёрен вдоль пути, к концу тоньше. end — цвет завязки, tip — цвет кисточки"""
    c=curve(pts,n+1);o=[];O=C0 if out is None else V(*out);L=len(cols)
    for i in range(n):
        u=i/max(1,n-1);a=w*(1-.42*u);d=c[i+1]-c[i];N=c[i]-O;N[1]=0;d_=d/np.linalg.norm(d);N=N-d_*(N@d_);N/=np.linalg.norm(N);X=np.cross(d_,N);bw=bone if isinstance(bone,str) else weights(r,bone,[u])[0]
        for s in(-1,1): o.append(lock(r,[c[i]-d*.45+X*s*a*.95,c[i]+d*.35+X*s*a*.62+N*a*.30,c[i+1]+d*.42-X*s*a*.10+N*a*.12],a*k,[cols[(i+(s>0))%L]]*2,t=.95,n=fine,shape=(.30,1.,.95,.25) if fine>3 else (.40,1.,.30),bone=bw,out=O if out is None else c[i]-N,seed=i*2+s))
    e=c[-1];d=unit_(c[-1]-c[-2]);bw=bone if isinstance(bone,str) else weights(r,bone,[1.])[0]
    if end is not None: o.append(bead(r,e+d*.004,d,w*.66,end,bw))
    if tip is not None:
        x=unit_(np.cross(d,V(0,0,1)))
        for q in(-1,0,1): o.append(lock(r,[e+d*.004,e+d*w*1.5+x*q*w*.55,e+d*w*(3.6-.6*abs(q))+x*q*w*.25],w*.50,tip,t=.8,n=5,shape=(.45,1,.9,.5,.04),bone=bw,out=e-V(0,0,1),seed=q+5))
    return o
def plait(r,pts,w,cols,n=8,bone='Head',end=None,tip=None,out=None,t=.62):
    """пухлая коса, как на портретах: гладкие широкие дольки ложатся ёлочкой одна на другую, каждая огибает косу"""
    c=curve(pts,n*4+1);o=[];O=C0 if out is None else V(*out);L=len(cols);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    at=lambda u:np.array([np.interp(np.clip(u,0,1)*(len(c)-1),np.arange(len(c)),c[:,z]) for z in range(3)])
    for i in range(n):
        for s in(-1,1):
            u=(i+.5*(s>0))/n;a=w*(1-.36*u)*(1 if i else .86);d=unit_(at(u+.04)-at(u-.04));N=at(u)-O;N[1]=0;N=unit_(N-d*(N@d));X=np.cross(d,N);h=1/n;bw=bone if isinstance(bone,str) else weights(r,bone,[u])[0]
            q=[at(u-h*.62)+X*s*a*.34-N*a*.10,at(u-h*.18)+X*s*a*.62+N*a*.10,at(u+h*.34)+X*s*a*.46+N*a*.26,at(u+h*.86)+X*s*a*.02+N*a*.22,at(u+h*1.22)-X*s*a*.30+N*a*.02]
            o.append(lock(r,q,a*.60,[cols[(i*2+(s>0))%L],cols[(i*2+(s>0)+1)%L]],t=t,n=7,shape=(.34,.82,1.,1.02,.86,.50,.20),bone=bw,out=at(u)-N*a*1.4,leaf=max(a*.9,.012),seed=i*2+s))
    e=c[-1];d=unit_(c[-1]-c[-3]);bw=bone if isinstance(bone,str) else weights(r,bone,[1.])[0]
    if end is not None: o.append(bead(r,e+d*.006,d,w*.60,end,bw))
    if tip is not None:
        x=unit_(np.cross(d,V(0,0,1)))
        for q in(-1,0,1): o.append(lock(r,[e+d*.004,e+d*w*1.1+x*q*w*.50,e+d*w*(2.5-.5*abs(q))+x*q*w*.16],w*.46,tip,t=.7,n=6,shape=(.45,1,.9,.5,.04),bone=bw,out=e-V(0,0,1),leaf=.04,seed=q+5))
    return o
def unit_(a): return a/max(np.linalg.norm(a),1e-9)
def bead(r,c,d,w,col,bone,h=.9,em=0):
    """бусина или кольцо на пряди"""
    d=unit_(d);x=unit_(np.cross(d,V(0,.1,1)));y=np.cross(d,x);q=np.arange(8)*np.pi/4;rg=lambda a,k:np.array([c+d*a+(x*np.cos(t)+y*np.sin(t))*k for t in q])
    b=loft(r,[rg(-w*h,w*.80),rg(-w*h*.55,w*1.12),rg(w*h*.55,w*1.12),rg(w*h,w*.80)],[col]*4,bone if isinstance(bone,str) else 'Head',em=em,crease=34)
    if not isinstance(bone,str): b.w=np.tile(bone,(len(b.v),1))
    return b
# Лица: кожа и черты, см. BASE и FEM в mien.py. hair — цвет бровей
FACES=dict(
    iskra=(0xF8C094,dict(fem=1,hair=0x7A3016,iris=0xC07E1E,frec=0,smirk=.4,smile=.4,tilt=12,browy=-.003,brow=1.05,arch=1.0,jaw=.92,chin=.84,long=-.45,fat=.60,nose=.78,tip=.003,mouth=1.0,eyes=1.16,rad=27.,lid=14.5,low=15.5,blush=.6,neck=.84)),
    lisa=(0xF6BC8E,dict(fem=1,hair=0x6A2E16,iris=0x5AB03A,rad=26.,smirk=0.,smile=1.5,tilt=8,slant=4.6,jaw=.88,chin=.76,wide=1.03,bone=.005,fat=.55,nose=.80,bridge=.92,tip=.001,full=1.,eyes=1.16,lid=15.5,low=14.,mouth=1.06,lips=.84,long=.0,lash=6.,neck=.84)),
    veresk=(0xFAC8A0,dict(fem=1,hair=0xB07A2E,iris=0x8A5AD8,smile=1.0,smirk=.30,arch=1.1,tilt=1,brow=.70,browy=.002,eyes=1.26,rad=27.5,lid=19.,low=16.,slant=.6,fat=.58,jaw=.90,chin=.80,neck=.84,wide=1.02,long=-.10,nose=.80,bridge=.95,tip=.001,mouth=1.08,lips=1.0,blush=1.0,full=1.,lip=0xE0686A)),
    yara=(0x9C6546,dict(fem=1,hair=0x1A1014,iris=0xE0A030,smile=.4,tilt=5,arch=.8,brow=.85,eyes=1.14,rad=27.,lid=14.5,low=16.,slant=3.2,wing=1.5,jaw=.95,chin=.92,wide=1.05,bone=.004,fat=.50,nose=.84,bridge=1.10,mouth=.98,lips=1.2,long=-.25,neck=.86,blush=.5)),
    zola=(0xE6AE8C,dict(fem=1,hair=0x4A3A44,iris=0xF07A22,wing=1.6,smirk=0.,smile=.5,tilt=13,arch=1.0,brow=.50,eyes=1.12,rad=26.,lid=13.5,low=14.5,slant=3.8,jaw=.90,chin=.82,wide=1.04,bone=.007,cheek=1.08,fat=.35,nose=.80,bridge=.84,tip=.001,mouth=.92,lips=1.05,lip=0xA82E30,long=.05,neck=.84,blush=.45,lash=6.4,sock=.34)),
    mourner=(0xD6F4EC,dict(fem=1,hair=0x5FA6B0,iris=0x46E6D6,lid=15.,low=21.,smile=-.9,tilt=-12,arch=1.3,brow=.55,browy=.003,eyes=1.24,slant=-2.4,jaw=.88,chin=.80,cheek=1.05,fat=.20,long=.10,neck=.82,nose=.72,tip=.001,mouth=.78,lips=.95,lip=0x4E8E9C,blush=0.,sock=1.1,lashc=0x1E4A58,wing=.6,paint=[([(.0405,1.6700),(.0450,1.6560),(.0455,1.6410),(.0425,1.6250),(.0370,1.6120)],.0034,0x7CFFF0)])),
    mara=(0xEFD0C8,dict(fem=1,hair=0x6A5A8E,iris=0x3AD0B8,rad=27.,lid=12.,low=15.,smile=-.2,tilt=-5,arch=.7,brow=.50,browy=.002,eyes=1.18,slant=-1.,jaw=.88,chin=.78,fat=.55,long=.0,neck=.82,nose=.80,bridge=.92,tip=.0,mouth=.92,lips=1.12,full=1.,lip=0x8E5A86,blush=.25,sock=.42,wing=.8)))
def mane(r,y0,cols,w,em=None,even=0.,off=0.):
    """прямые волосы по спине: верх держит голова, низ качается на костях хвоста. even — насколько ровно подстрижены концы"""
    B=[('Head',0),('Head',.34),('Tail1',.56),('Tail2',.86),('Tail3',1.05)];o=[]
    for i,x in enumerate((-.100,-.064,-.022,.022,.064,.100)):
        az=180-x*560;y=y0+(.035*(i%2)+abs(x)*.55)*(1-even*.75);o.append(lock(r,[on(az,78,.012),on(az,32,.020),V(x*1.04,1.665,-.108+abs(x)*.25),V(x*1.06,1.56,-.150+abs(x)*.25-off),V(x*1.02,(1.56+y)/2+off,-.215-off),V(x*.96,y,-.262-off*.6)],w,cols,n=12,t=.42,shape=(.4,.9,1.,1.,1.02,1.02,1.,.95,.84,.60,.03) if not even else (.4,.9,1.,1.,1.,1.,1.,1.,.98,.80,.10),bone=B,out=(0,1.45,.05),em=em,seed=40+i))
    return o
# ---------- шесть причёсок. Каждая возвращает (что видно всегда, что видно только без шлема) ----------
def crown_(knot,az,el,h=.016,n=6,sway=0.,end=.95):
    """путь по голове кратчайшей дугой к узлу, приподнявшись над кожей; sway — насколько линия выгнута вбок"""
    p=unit_((on(az,el,0.)-C0)/RAD);k=unit_((knot-C0)/RAD);t=np.arccos(np.clip(p@k,-1,1));side=unit_(np.cross(p,k));o=[]
    for u in np.linspace(0,end,n): d=(p*np.sin((1-u)*t)+k*np.sin(u*t))/np.sin(t)+side*sway*np.sin(u*np.pi);o.append(C0+unit_(d)*(RAD+(.002+h*np.sin(min(1.,u*1.45+.10)*np.pi*.60))))
    return o+[knot]
LEAF=(.50,.88,1.,1.03,1.,.90,.72,.48,.22,.02)
def iskra(r,c=(0x8E2A14,0xCE441A,0xEE7430),tie=0x33211E):
    """высокий пышный хвост, как на портрете: волосы зачёсаны широкими плоскими прядями к узлу, чёлка расходится от пробора двумя крыльями, хвост волной ложится на правое плечо"""
    a,b,d=c;knot=V(-.022,1.846,-.092);o=[cap_(r,0x9C3416,42,1.650,back=-.006)];m=0xB43A16
    for i,(az,el,w,s) in enumerate(((-10,44,.030,.05),(12,44,.030,-.05),(-38,42,.034,.08),(40,42,.034,-.08),(-66,30,.036,.10),(68,30,.036,-.10),(-94,12,.036,.08),(94,12,.036,-.08))):
        o.append(lock(r,crown_(knot,az,el,.026+.004*(i%4<2),6,s),w,[m,b,b,m],n=10,t=.34,shape=(.70,1.,1.10,1.06,.92,.70,.42),leaf=.12,seed=i))
    for i,(az,el) in enumerate(((-172,-40),(-146,-34),(-120,-14),(120,-14),(146,-34),(172,-40))): o.append(lock(r,crown_(knot,az,el,.016+.004*(i%2),5),.034,[a,m,b,m],n=9,t=.34,shape=(.55,1.,1.05,1.,.85,.62,.42),leaf=.12,seed=20+i))
    f=[]      # чёлка: от пробора над левой бровью широкими листами вниз по обе стороны лица, концы отогнуты наружу
    for i,(p,w,t) in enumerate((
        ([on(4,60,.020),on(20,54,.040),on(42,40,.042),on(62,20,.036),V(.108,1.700,.066),V(.112,1.655,.072),V(.126,1.616,.084)],.0300,.30),
        ([on(0,62,.022),on(30,62,.044),on(66,44,.044),on(84,18,.034),V(.122,1.672,.036),V(.124,1.606,.046),V(.140,1.545,.062)],.0300,.32),
        ([on(4,47,.010),on(16,37,.022),on(32,25,.028),on(47,10,.024),V(.096,1.700,.080)],.0210,.34),
        ([on(-2,60,.020),on(-20,54,.040),on(-44,38,.040),on(-64,16,.034),V(-.108,1.694,.062),V(-.110,1.645,.070),V(-.124,1.604,.082)],.0300,.30),
        ([on(0,64,.022),on(-34,60,.042),on(-70,40,.042),on(-86,12,.032),V(-.120,1.664,.030),V(-.120,1.600,.042),V(-.134,1.552,.058)],.0270,.32),
        ([on(-3,47,.010),on(-15,37,.022),on(-31,24,.028),on(-45,8,.024),V(-.094,1.694,.080)],.0200,.34))):
        f.append(lock(r,p,w,[m,b,b,b,d],n=12,t=t,shape=LEAF,leaf=.10,seed=30+i))
    for i,(p,w) in enumerate((([on(8,58,.030),on(30,50,.056),on(50,34,.060),on(64,18,.056),V(.120,1.712,.082)],.0068),([on(-4,58,.028),on(-24,46,.050),on(-40,28,.052),on(-50,12,.050)],.0060),([on(20,66,.038),on(46,60,.066),on(70,48,.074),on(88,38,.082)],.0062))): f.append(lock(r,p,w,[b,b,d],n=9,t=.62,shape=(.40,.86,1.06,.95,.70,.36,.03),seed=50+i))
    for s in(-1,1): o.append(lock(r,[on(s*70,24,.004),on(s*76,4,.016),V(s*.106,1.670,.056),V(s*.104,1.610,.066),V(s*.092,1.560,.086)],.0130,[m,b,d],n=8,t=.6,seed=40+s))
    B=[('Head',0),('Head',.22),('Tail1',.45),('Tail2',.74),('Tail3',1.02)];up=V(-.16,1,-.42);o.append(bead(r,knot+up*.012,up,.036,tie,'Head',.62))
    # хвост: широкие листы вверх от узла и волной вниз; у каждого свой загиб конца
    for i,(x,z,h,L,w,q) in enumerate(((0,0,.098,.50,.058,.020),(-.044,.022,.084,.43,.050,.050),(.040,-.004,.088,.45,.048,-.034),(-.020,-.046,.074,.52,.052,.004),(.026,-.050,.066,.40,.044,-.040),(-.060,-.012,.062,.34,.036,.070),(.058,.014,.072,.30,.032,-.050),(-.030,.040,.070,.31,.030,.062),(.016,.030,.096,.24,.026,-.060),(-.026,-.014,.052,.46,.060,.012),(.012,-.030,.050,.42,.056,-.014))):
        k=knot+up*.026+V(x*.30,0,z*.30);wv=lambda u,g=q:g*(.55*np.sin(u*6.6+i*.7)*.35+u**2.2);o.append(lock(r,[k,k+V(x*.7-.020,h*.72,z*.6-.026),k+V(x*1.1-.066,h,z-.060),k+V(x*1.25-.120,h*.42,z*1.25-.090)]+[k+V(x*(1.25-.35*u)-.146-wv(u)-.012*np.sin(u*5.),-u*L-.02,z*(1.25-.45*u)-.098+.026*np.sin(u*6.+i*.5)) for u in(.22,.46,.70,.88,1.)],w,[m,b,b,b,b,d],n=15,t=.46 if i<9 else .8,shape=(.34,.80,1.,1.06,1.10,1.10,1.04,.90,.66,.34,.02),bone=B,out=knot+V(-.07,-.05,-.03),leaf=.075,seed=60+i))
    return o,f
def fall(s,part,az,x,z,y,amp=.008,ph=0.,fwd=.0,lift=.032,n=5,top=70):
    """путь волнистой пряди: от пробора через висок и вниз до высоты y. s — сторона, amp — размах волны, fwd — насколько конец уходит вперёд"""
    q=np.linspace(0,1,n);return [on(part,top,.010),on(part+(s*az-part)*.42,58,lift),on(s*az,28,lift+.002)]+[V(s*(x+amp*np.sin(ph+i*1.9)*min(1,.4+i*.3)),1.660+(y-1.660)*u,z+fwd*u**1.5+amp*.8*np.cos(ph+i*1.9)*min(1,.3+i*.3)) for i,u in enumerate(q)]
def lisa(r,c=(0x6E2A14,0xA84A22,0xF3D9B0)):
    """две пухлые рыжие косы выходят из-под капюшона на грудь, чёлка от бокового пробора крылом ложится на лоб и щёки"""
    a,b,d=c;m=0x8C3A1A;g=0xCC6E38;o=[cap_(r,m,40,1.64,fat=-.003)];B=[('Head',0),('Head',.12),('Chest',.85),('Chest',1.)];pt=-12
    for i,(p,w) in enumerate((([on(pt,64,.010),on(12,52,.022),on(36,34,.026),on(58,12,.020),V(.094,1.674,.076),V(.092,1.620,.080)],.0340),([on(pt,54,.006),on(6,42,.016),on(24,26,.018),on(42,8,.014),V(.078,1.672,.096)],.0240),
        ([on(pt-2,64,.010),on(-36,50,.022),on(-58,28,.024),V(-.096,1.690,.070),V(-.094,1.630,.078)],.0320),([on(pt-3,54,.006),on(-26,40,.016),on(-40,18,.014),on(-50,2,.010)],.0200),
        ([on(pt,70,.012),on(40,56,.024),on(74,30,.024),V(.106,1.670,.040),V(.100,1.610,.056)],.0320),([on(pt,70,.012),on(-52,54,.024),on(-80,28,.024),V(-.106,1.670,.036),V(-.100,1.610,.054)],.0320))):
        o.append(lock(r,p,w,[m,b,b,g],n=11,t=.30,shape=(.45,.9,1.05,1.05,1.,.86,.62,.34,.03) if i<4 else (.45,.9,1.05,1.05,1.,.9,.7,.4),leaf=.10,seed=i))
    for i,(p,w) in enumerate((([on(pt+2,60,.016),on(20,46,.034),on(44,24,.036),on(60,4,.030)],.0066),([on(pt-4,58,.014),on(-30,42,.030),on(-48,18,.030),V(-.088,1.672,.086)],.0060))): o.append(lock(r,p,w,[b,b,g],n=9,t=.6,shape=(.4,.86,1.05,.95,.7,.36,.03),seed=40+i))
    for s in(-1,1): o+=plait(r,[V(s*.098,1.640,.036),V(s*.122,1.560,.086),V(s*.122,1.465,.134),V(s*.112,1.368,.158),V(s*.102,1.275,.158)],.0460,[b,0x94401C,g],n=7,bone=B,end=0x4F8A4C,tip=[m,b,g],out=(0,1.40,-.05))
    for i,az in enumerate(np.linspace(100,260,6)): o.append(lock(r,[on(az,70,-.002),on(az,34,.004),on(az,-8,.008),V(np.sin(np.radians(az))*.080,1.625,np.cos(np.radians(az))*.088-.010)],.038,[a,m,b],n=7,t=.32,shape=(.5,1.,1.05,1.,.8,.4),leaf=.11,seed=20+i))
    return o,[]
def seam(r,hood,col=0xE8BE80,step=.0215,long=.0128,w=.0019,q=1.15):
    """строчка вдоль края лисьего капюшона: стежки лежат на ткани. Раньше их лепили вместе с капюшоном, и они торчали шипами"""
    import trimesh
    m=trimesh.Trimesh(hood.v,hood.f,process=False);W0=.137;a=np.linspace(0,np.pi/2,60);c,s_=np.cos(a),np.sin(a);k=q/(c**1.55+s_**1.55)**(1/1.55);top=np.c_[W0*k*c,1.690+.172*k*s_];y=np.linspace(1.520,1.688,40);side=np.c_[W0*np.sqrt(np.maximum(q*q-((y-1.690)/.90)**2,.01)),y];L=np.vstack([side,top]);o=[]
    for s in(1,-1):
        l=L*[s,1];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(l,axis=0),axis=1))];t=np.arange(step*.5,d[-1],step);A=np.c_[np.interp(t-long/2,d,l[:,0]),np.interp(t-long/2,d,l[:,1])];B=np.c_[np.interp(t+long/2,d,l[:,0]),np.interp(t+long/2,d,l[:,1])];Q=np.vstack([A,(A+B)/2,B]);h,i,f=m.ray.intersects_location(np.c_[Q,np.full(len(Q),.5)],np.tile([0,0,-1.],(len(Q),1)),multiple_hits=False);P=np.full((len(Q),3),np.nan);P[i]=h;N=np.zeros((len(Q),3));N[i]=m.face_normals[f];n=len(A)
        for j in range(n):
            p0,p1,p2=P[j],P[j+n],P[j+2*n]
            if np.isnan([p0,p1,p2]).any() or np.linalg.norm(p2-p0)>long*2.2: continue
            z=unit_(N[j+n]);x=unit_(np.cross(z,p2-p0));v=[];c_=np.array([col>>16&255,col>>8&255,col&255])/255.
            for p,e in((p0,.45),(p1,1.),(p2,.45)): v+=[p-x*w*e+z*.0006,p+z*(.0006+.0016*e),p+x*w*e+z*.0006]
            v=np.array(v);f_=np.array([[0,1,4],[0,4,3],[1,2,5],[1,5,4],[3,4,7],[3,7,6],[4,5,8],[4,8,7]]);f_=f_ if np.cross(v[1]-v[0],v[4]-v[0])@z>0 else f_[:,::-1];nn=np.array([unit_(z-x*.5),z,unit_(z+x*.5)]*3);o.append(M(v,f_,np.tile(c_,(8,1)),wrow(r,9,'Head'),None,80,nn[f_],np.tile(c_,(8,3,1))))
    return o
def tufts(r,l=.222):
    """мех в ушах капюшона: светлые пряди растут от основания веером и выходят за край раковины, сбоку две рыжие"""
    e0=V(.112,1.838,-.012);ax=unit_(V(.42,1.,-.10));fr=V(.22,0,1.);fr=unit_(fr-ax*(fr@ax));sd=np.cross(ax,fr);wd=lambda v:.078*(1-v)**.72*(1+.35*v);o=[];c=[0xB0825A,0xDDBE96,0xF2E0C4,0xFCF4E4]
    for s in(-1,1):
        P=lambda u,v,h:(e0+sd*(u*wd(min(v,.98)))+ax*(l*v)+fr*h)*[s,1,1]
        rows=[(u*.80,-.07+.02*(n%2),u*(1.02-.10*(n%2)),.86-.50*abs(u)**1.4-.10*(n%3)*.5+.05*np.sin(n*2.3),.034+.008*(n%2),.0084) for n,u in enumerate(np.linspace(-.96,.96,19))]+[(u*.62,-.10,u*.92,.62-.26*abs(u)-.10*(n%2),.044,.0084) for n,u in enumerate(np.linspace(-.9,.9,14))]+[(u*.42,-.12,u*.80,.38-.14*abs(u)-.06*(n%2),.054,.0080) for n,u in enumerate(np.linspace(-.9,.9,9))]          # три слоя: длинный у стенки, короче, самый короткий у основания
        for i,(u0,v0,u1,v1,h,w) in enumerate(rows):
            m=(u0+u1)/2;q=(v0+v1)/2;o.append(lock(r,[P(u0,v0,h*.55),P(m*.97,q,h),P(u1+.05*np.sin(i*1.7),v1,h*.66)],w,c,n=7,t=.34,shape=(.66,1.,1.05,.98,.84,.56,.05),leaf=.045,out=tuple(P(0,.3,-.10)),seed=200+i+50*(s>0)))
    return hair(r,o,4200)
def veresk(r,c=(0xC27E36,0xE8B450,0xFFE4A4)):
    """густые золотые волны до груди: пробор сбоку, одна прядь падает к щеке, тяжёлые волны лежат на плечах спереди"""
    a,b,d=c;m=0xD69A40;o=[cap_(r,m,40,1.60)];pt=-24
    F_=((on(pt,66,.012),on(2,58,.030),on(34,42,.038),on(60,18,.036)),(on(pt-2,66,.012),on(-48,54,.032),on(-70,28,.036)))      # от пробора к вискам, дальше мягкая волна вдоль щеки на грудь
    for i,(k,x0,x1,z0,z1,y,w,ph) in enumerate(((0,.118,.124,.060,.128,1.350,.0350,.2),(0,.102,.108,.080,.138,1.450,.0230,1.0),(0,.132,.146,.040,.104,1.300,.0370,1.9),(1,-.116,-.122,.054,.124,1.365,.0345,.9),(1,-.102,-.110,.074,.134,1.465,.0220,1.7),(1,-.130,-.144,.036,.100,1.310,.0360,2.6))):
        q=np.linspace(0,1,6);g=1 if x0>0 else -1;p=[c_+unit_(c_-C0)*(.004 if i%3==1 else 0) for c_ in F_[k]]+[V(x0+(x1-x0)*u+g*.026*np.sin(ph+u*6.4)*(.12+.88*u),1.684+(y-1.684)*u,z0+(z1-z0)*u+.015*np.cos(ph+u*6.4)*u) for u in q]
        o.append(lock(r,p,w,[a,m,b,d,b,m],n=17,t=.46,shape=(.42,.88,1.04,1.08,1.05,1.06,1.04,1.06,1.,.86,.58,.05),seed=i))      # широкие гладкие волны, к концам завиток круче
    for i,(p,w) in enumerate((((on(pt+2,60,.012),on(-6,42,.026),on(12,27,.027),on(30,12,.024),on(46,-6,.022),on(56,-26,.024)),.0150),((on(pt+4,58,.010),on(4,46,.028),on(26,31,.031),on(44,14,.029),on(57,-8,.027),on(64,-30,.028)),.0140),((on(pt-2,60,.012),on(-34,42,.026),on(-44,24,.026),on(-54,6,.024),on(-62,-16,.024)),.0140),((on(pt,54,.008),on(-28,34,.019),on(-36,18,.019),on(-47,2,.018),on(-57,-14,.020)),.0110))):      # лоб прикрыт двумя крыльями от пробора к вискам, как на портрете
        o.append(lock(r,p,w,[a,m,b,b,d],n=11,t=.55,shape=(.42,.9,1.05,1.08,1.02,.88,.62,.34,.03),seed=60+i))
    o.append(lock(r,[on(pt,56,.010),on(-2,45,.026),on(22,30,.032),on(42,12,.030),V(.092,1.676,.090),V(.110,1.632,.098),V(.104,1.588,.112)],.0150,[a,m,b,d,b],n=12,t=.55,shape=(.42,.9,1.04,1.04,1.,.92,.76,.50,.05),seed=7))
    for s in(-1,1):
        for i,(az,x,z,y,w,ph,f) in enumerate(((72,.114,.046,1.270,.0420,.4,.082),(92,.130,.008,1.215,.0470,2.0,.074),(112,.124,-.038,1.285,.0450,3.6,.012))):
            o.append(lock(r,fall(s,pt*.8,az,x,z,y,.024,ph+(s>0)*.9,f,.028,7,74),w,[a,m,b,b,m],n=15,t=.46,shape=(.35,.8,1.,1.05,1.04,1.06,1.04,1.04,.98,.92,.74,.42,.03),seed=10+i+5*(s>0)))
    for i,(p,w) in enumerate((([on(40,40,.050),on(64,18,.052),V(.124,1.680,.066),V(.138,1.615,.080),V(.130,1.545,.104),V(.146,1.480,.122)],.0100),([on(-54,46,.046),on(-76,20,.050),V(-.128,1.670,.056),V(-.138,1.600,.074),V(-.126,1.530,.104)],.0090),([on(-10,50,.030),on(12,36,.038),on(30,20,.038),on(44,4,.032)],.0068))): o.append(lock(r,p,w,[b,b,d],n=11,t=.55,shape=(.30,.86,1.05,1.,.86,.60,.32,.03),leaf=.05,bone='Head',seed=30+i))
    B=[('Head',0),('Head',.32),('Tail1',.55),('Tail2',.85),('Tail3',1.05)];wv=lambda i,k:.020*np.sin(i*1.9+k*1.8)
    for i,x in enumerate((-.094,-.048,0,.048,.094)):
        az=180-x*560;y=1.14+.03*(i%2)+abs(x)*.5;p=[on(az,76,.010),on(az,30,.026),V(x*1.06,1.665,-.114)]+[V(x*1.14+wv(k,i),yy,-.158-.042*k+wv(k+2,i)*.6) for k,yy in enumerate(np.linspace(1.56,y,5))];o.append(lock(r,p,.052,[a,m,b,b,m],n=14,t=.32,shape=(.4,.85,1.,1.,1.,1.04,1.,1.04,.98,.92,.72,.42,.03),bone=B,out=(0,1.45,.05),leaf=.11,seed=40+i))
    return o,[]
def yara(r,c=(0x130C0B,0x2E1E1A,0x5C4036),gold=0xE0A63A,teal=0x2FC4B8):
    """ряды тугих косичек ото лба к затылку, у висков две с бусинами"""
    a,b,d=c;o=[cap_(r,0x1C1210,63,1.66,back=-.008)];knot=V(0,1.785,-.128);L=0x3E2A24
    for i,az in enumerate((-84,-60,-37,-15,15,37,60,84)):
        s=np.sign(az);e0=58 if abs(az)<50 else 58-(abs(az)-50)*1.0;hs=on(s*(180-(180-abs(az))*.42),58-abs(az)*.10,.012)
        o+=braid(r,[on(az,e0,.004),on(az*1.10,min(82,e0+22),.009) if abs(az)<50 else on(az+s*24,e0+8,.009),hs,knot+V(s*.018*(1-i%2*.5),-.004*abs(i-3.5),.004)],.0150,[b,L],n=8,fine=3)
    for s in(-1,1):
        for x,z,y,n in((.104,.070,1.560,8),(.112,.034,1.500,9)):
            o+=plait(r,[on(s*(74 if z>.05 else 90),24,.004),V(s*x*.99,1.690,z),V(s*x*1.06,1.62,z+.008),V(s*x*1.03,y,z+.016)],.0180,[b,L],n=n,end=gold,tip=[b,L]);p=V(s*x*1.03,(1.62+y)/2+.012,z+.011);o.append(bead(r,p,V(0,1,0),.0165,teal if z>.05 else gold,'Head',.8))
    B=[('Head',0),('Tail1',.18),('Tail2',.58),('Tail3',.96)];o.append(bead(r,knot+V(0,.004,-.012),V(0,.25,-1),.036,gold,'Head',.6))      # толстая коса по спине
    k=[knot+V(0,0,-.022),V(0,1.765,-.198),V(0,1.665,-.236),V(0,1.50,-.262),V(0,1.34,-.280),V(0,1.19,-.290)];o+=plait(r,k,.056,[b,L],n=9,bone=B,end=gold,tip=[b,L,d],out=(0,1.45,.10))
    o+=[bead(r,V(0,1.515,-.262),V(0,1,-.10),.037,gold,weights(r,B,[.50])[0],.42)]
    for i,az in enumerate((-158,-130,130,158)): o+=braid(r,[on(az,-30,.004),on(az,8,.009),knot+V(np.sign(az)*.014,-.010,0)],.0155,[b,L],n=5,fine=3)
    return o,[]
def zola(r,c=(0x5E5862,0xA29EA6,0xC4BFC3),fire=(0xFFA640,0xFA6E16,0xDC4010)):
    """длинные гладкие серебряные волосы, прямой пробор, концы горят"""
    a,b,d=c;m=0x87818B;o=[cap_(r,m,44,1.60)];E_=[a,m,b,d,d,d,d,d,fire[0],fire[1],fire[2]]
    for s in(-1,1):
        for i,(p,w) in enumerate((([on(s*2,70,.012),on(s*22,56,.020),on(s*46,34,.021),on(s*62,14,.018),V(s*.100,1.670,.066),V(s*.104,1.600,.082),V(s*.094,1.520,.112),V(s*.100,1.440,.138),V(s*.088,1.365,.150)],.0330),
            ([on(s*1,56,.010),on(s*16,42,.019),on(s*32,24,.019),on(s*46,8,.015),V(s*.084,1.672,.090),V(s*.090,1.620,.098),V(s*.082,1.560,.112),V(s*.090,1.500,.126)],.0200))):
            o.append(lock(r,p,w,E_ if i==0 else [m,b,d,d,d],n=14,t=.30,shape=(.40,.88,1.04,1.06,1.05,1.02,.96,.86,.68,.40,.03),leaf=.10,em=.72 if i==0 else None,seed=20+s+i*3))
        for i,(az,x,z,y,w,ph,f) in enumerate(((78,.113,.034,1.330,.0390,1.2,.070),(98,.118,-.006,1.290,.0430,2.4,.030),(116,.114,-.044,1.330,.0400,3.4,.004))):
            o.append(lock(r,fall(s,s*3,az,x,z,y,.009,ph,f,.026,6,76),w,E_,n=14,t=.30,shape=(.35,.8,1.,1.05,1.05,1.05,1.03,1.,.92,.76,.46,.03),leaf=.085,em=.78,seed=i+5*(s>0)))
        o.append(lock(r,[on(s*56,20,.028),V(s*.112,1.690,.060),V(s*.120,1.600,.080),V(s*.108,1.520,.114),V(s*.116,1.430,.140),V(s*.104,1.350,.152)],.0095,[b,d,d,d,fire[0],fire[1]],n=11,t=.55,shape=(.30,.86,1.05,1.,.90,.66,.34,.03),leaf=.05,em=.78,seed=40+s))
    B=[('Head',0),('Head',.34),('Tail1',.56),('Tail2',.86),('Tail3',1.05)]
    for i,x in enumerate((-.094,-.048,0,.048,.094)):
        az=180-x*560;y=1.12+.04*(i%2)+abs(x)*.5;o.append(lock(r,[on(az,78,.012),on(az,32,.024),V(x*1.06,1.665,-.112),V(x*1.12,1.55,-.158),V(x*1.10+.010*(i%2),1.40,-.205),V(x*1.06,1.26,-.238),V(x*1.0,y,-.262)],.052,E_,n=14,t=.30,shape=(.4,.9,1.,1.02,1.04,1.04,1.02,.98,.88,.70,.42,.03),bone=B,leaf=.11,em=.80,seed=60+i))
    return o,[]
def mara(r,c=(0x6E6294,0xA79AC8,0xC8BCE0),tip=0x9CFFE6):
    """прямые гладкие лиловые волосы: ровная чёлка до бровей, короткие прямые пряди у скул, длинные ложатся спереди на грудь, сзади плащом до пояса"""
    a,b,d=c;m=0x8E82B2;o=[cap_(r,m,44,1.60)]
    for i,(to,el,w) in enumerate(((50,-9,.0150),(39,-3,.0165),(28,2,.0160),(17,-4,.0170),(6,1,.0165),(-5,-6,.0170),(-16,0,.0165),(-27,-5,.0170),(-38,1,.0160),(-49,-8,.0150))):      # чёлка: круглые пряди от макушки до бровей, концы разной длины, между ними просветы
        q=.004*(i%2);o.append(lock(r,[on(8-to*.32,80,.012),on(to*.62,60,.022+q),on(to*.95,38,.024+q),on(to,20,.021+q),on(to*1.02,el,.012+q*.7)],w,[a,m,b,d,d],n=11,t=.52,shape=(.45,.95,1.08,1.10,1.10,1.06,.98,.84,.60,.26),seed=i))
    for i,(to,el) in enumerate(((44,-14),(22,-9),(0,-8),(-21,-10),(-44,-13))): o.append(lock(r,[on(to*.6,62,.032),on(to*.97,36,.034),on(to*1.0,16,.029),on(to*1.03,el,.017)],.0068,[b,d,d],n=9,t=.62,shape=(.3,.9,1.05,1.,.86,.60,.32,.03),seed=50+i))
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((58,.099,.080,1.612,.0135),(67,.105,.070,1.588,.0150),(77,.110,.054,1.603,.0145),(88,.114,.034,1.566,.0160),(98,.115,.012,1.582,.0155))): o.append(lock(r,[on(s*az*.5,74,.014),on(s*az,40,.026+.004*(i%2)),V(s*(x+.002),1.700,z),V(s*(x+.007),1.650,z+.005),V(s*(x-.003),y,z+.012)],w,[a,m,b,d,d],n=11,t=.50,shape=(.4,.95,1.05,1.10,1.12,1.08,.96,.72,.30),seed=10+i+5*(s>0)))
        for i,(az,x,z,y,w,q) in enumerate(((92,.116,.016,1.255,.0400,.112),(108,.120,-.026,1.215,.0430,.090),(122,.114,-.058,1.290,.0400,.010))): o.append(lock(r,[on(s*az*.7,76,.012),on(s*az,28,.028),V(s*x,1.665,z),V(s*(x+.008),1.55,z+q*.30),V(s*x*.98,1.42,z+q*.86),V(s*x*.92,1.33,z+q*1.10),V(s*x*.88,y,z+q*1.12)],w,[a,m,b,b,d,d,tip],n=13,t=.28,shape=(.4,.9,1.,1.05,1.06,1.06,1.04,.98,.86,.66,.36,.03),leaf=.085,seed=20+i+3*(s>0)))
        o.append(lock(r,[on(s*78,18,.026),V(s*.118,1.670,.052),V(s*.128,1.580,.064),V(s*.114,1.490,.104),V(s*.120,1.390,.134),V(s*.108,1.300,.142)],.0085,[b,d,d],n=11,t=.55,shape=(.30,.86,1.05,1.,.86,.60,.32,.03),leaf=.05,seed=40+s))
    B=[('Head',0),('Head',.34),('Tail1',.56),('Tail2',.86),('Tail3',1.05)]
    for i,x in enumerate((-.096,-.049,0,.049,.096)):
        az=180-x*560;y=1.10+.03*(i%2)+abs(x)*.35;o.append(lock(r,[on(az,78,.012),on(az,32,.022),V(x*1.06,1.665,-.112),V(x*1.10,1.55,-.200),V(x*1.06,1.40,-.258),V(x*1.02,1.26,-.292),V(x*.98,y,-.300)],.052,[a,m,b,b,d,d,tip],n=14,t=.28,shape=(.4,.9,1.,1.02,1.04,1.04,1.02,1.,.94,.82,.58,.16),bone=B,leaf=.11,seed=60+i))
    return o,[]
def mourner(r,c=(0x2C7484,0x86CCD2,0xE4FFFA),tip=0x9CFFF6):
    """плакальщица: прямой пробор, длинные волосы текут вдоль лица и по плечам, как в воде, концы светятся"""
    a,b,d=c;m=0x5AA4AE;o=[cap_(r,m,64,1.60)]
    for s in(-1,1):
        for i,(e0,az,el,w) in enumerate(((80,30,46,.0215),(74,46,34,.0230),(66,62,22,.0240))): o.append(lock(r,[on(s*3,e0,.008),on(s*az*.55,el+28,.022),on(s*az,el+6,.026),on(s*(az+12),el-16,.022),V(s*(.098+.004*i),1.668-.012*i,.066-.022*i),V(s*(.104+.006*i),1.615-.010*i,.070-.020*i)],w,[a,m,b,d],n=9,t=.55,shape=(.35,.9,1.05,1.05,1.,.85,.60,.05),seed=i+3*(s>0)))
        for i,(az,x,z,y,w) in enumerate(((56,.098,.086,1.250,.0230),(72,.112,.060,1.150,.0265),(92,.124,.018,1.200,.0290),(112,.124,-.030,1.120,.0300))):
            q=[on(s*az*.45,76,.010),on(s*az,40,.026),V(s*x,1.700,z)]+[V(s*(x+.012*np.sin(u*6.+i*1.7)+.016*u),1.690-(1.690-y)*u,z+.020*np.cos(u*5.+i)+.050*u) for u in(.22,.45,.70,.88,1.)];o.append(lock(r,q,w,[a,m,b,b,d,tip],n=14,t=.52,shape=(.4,.9,1.,1.05,1.05,1.,1.,.92,.80,.55,.28,.03),bone=[('Head',0),('Head',.34),('Chest',.72),('Chest',1.)],em=.86,seed=20+i+4*(s>0)))
    for i,(x,y,w) in enumerate(((-.105,.94,.036),(-.066,.86,.042),(-.022,.80,.044),(.022,.84,.044),(.066,.78,.042),(.105,.92,.036))):
        az=180-x*560;o.append(lock(r,[on(az,78,.012),on(az,32,.022),V(x*1.06,1.665,-.112+abs(x)*.25)]+[V(x*(1.08+.18*u)+.022*np.sin(u*5.5+i*1.3),1.60-(1.60-y)*u,-.155+abs(x)*.25*(1-u)-.135*u**.8+.016*np.cos(u*6+i)) for u in(.10,.30,.55,.78,1.)],w,[a,m,b,b,d,tip],n=13,t=.42,shape=(.4,.9,1.,1.,1.02,1.02,1.,.92,.78,.52,.26,.03),bone=[('Head',0),('Head',.30),('Tail1',.52),('Tail2',.80),('Tail3',1.02)],em=.88,seed=40+i))
    return o,[]
TRIS=dict(iskra=6400,lisa=5600,veresk=6600,yara=6000,zola=6400,mara=6400,mourner=5200)      # сколько треугольников держат волосы
def hair(r,parts,tris):
    """пряди слепить в одну фигуру, остальное (шапка волос, бусины) оставить как есть"""
    L=[x for x in parts if isinstance(x,Tress)];return [x for x in parts if not isinstance(x,Tress)]+([comb(r,fine(L),tris)] if L else [])
def head(r,n):
    """голова героини целиком: лицо и причёска"""
    from mien import visage
    sk,f=FACES[n];return M.join([visage(r,sk,**f)]+hair(r,[x for q in globals()[n](r) for x in flatl(q)],TRIS[n]))
if __name__=='__main__':
    # coifs.py ПАПКА [имя…]: одни головы с причёсками, чтобы посмотреть через view.js
    import sys,os;os.environ['OUT']=sys.argv[1];os.makedirs(sys.argv[1],exist_ok=True)
    import hero_defs as D
    from mien import visage
    H=D.hrig(D.human()[1])
    for n in sys.argv[2:] or list(FACES): sk,f=FACES[n];h=hair(H,[x for q in globals()[n](H) for x in flatl(q)],TRIS[n]);print(comb.log);m=D.headscale(H,M.join([visage(H,sk,**f)]+h));print(n,sum(len(x.f) for x in h),D.write_model(f'{sys.argv[1]}/hero_{n}.bytes',H,m,'human',2.,{}))
