"""Причёски героинь. Прядь — изогнутая лента с выпуклой спинкой, широкая у середины и острая на конце: у корня тёмная, к концу светлая.
Под прядями гладкая шапка волос, чтобы не просвечивала кожа. Всё в осях головы до headscale: x влево, y вверх, z вперёд."""
from sculpt import *
from fur import hue,WARM,COOL,EVEN
C0=V(0,1.735,-.004);RAD=V(.0985,.0945,.1105)      # череп под волосами
def on(az,el,h=.010):
    """точка на голове: az — градусы от лица к левому уху, el — вверх, h — высота над кожей"""
    a,e=np.radians(az),np.radians(el);d=V(np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e));return C0+d*(RAD+h)
def curve(p,n):
    """гладкая линия через точки"""
    p=np.array(p,float)
    if len(p)==2: return p[0]+(p[1]-p[0])*np.linspace(0,1,n)[:,None]
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];o=[]
    for t in np.linspace(0,l[-1],n):
        i=min(len(p)-2,np.searchsorted(l,t,'right')-1);u=(t-l[i])/max(l[i+1]-l[i],1e-9);a,b,c,d=q[i:i+4];o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return np.array(o)
def weights(r,B,u):
    """веса вдоль пути: B — [(кость, доля пути)…], между соседними костями вес перетекает плавно"""
    u=np.asarray(u,float);w=np.zeros((len(u),len(r.names)))
    for i,(b,a) in enumerate(B):
        y=np.ones(len(u))
        if i: y=np.minimum(y,np.clip((u-B[i-1][1])/(a-B[i-1][1]),0,1))
        if i+1<len(B): y=np.minimum(y,np.clip((B[i+1][1]-u)/(B[i+1][1]-a),0,1))
        w[:,r.i(b)]+=y
    return w/w.sum(1,keepdims=True)
def lock(r,pts,w,cols,t=.42,n=7,shape=(.55,.95,1.,.92,.74,.44,.04),bone='Head',out=None,twist=0.,tone=WARM,seed=0,k=1.,em=None):
    """прядь: pts — путь, w — полуширина, cols — цвета от корня к концу, t — толщина в долях ширины, shape — ширина вдоль пряди.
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
def unit_(a): return a/max(np.linalg.norm(a),1e-9)
def bead(r,c,d,w,col,bone,h=.9,em=0):
    """бусина или кольцо на пряди"""
    d=unit_(d);x=unit_(np.cross(d,V(0,.1,1)));y=np.cross(d,x);q=np.arange(8)*np.pi/4;rg=lambda a,k:np.array([c+d*a+(x*np.cos(t)+y*np.sin(t))*k for t in q])
    b=loft(r,[rg(-w*h,w*.80),rg(-w*h*.55,w*1.12),rg(w*h*.55,w*1.12),rg(w*h,w*.80)],[col]*4,bone if isinstance(bone,str) else 'Head',em=em,crease=34)
    if not isinstance(bone,str): b.w=np.tile(bone,(len(b.v),1))
    return b
# Лица: кожа и черты, см. BASE и FEM в mien.py. hair — цвет бровей
FACES=dict(
    iskra=(0xF8C094,dict(fem=1,hair=0xB0481C,iris=0xD08A22,frec=14,smirk=.6,smile=.9,tilt=5,brow=.95,arch=.9,jaw=1.0,chin=1.0,nose=.82,tip=.0045,mouth=1.02,eyes=1.12,blush=.9)),
    lisa=(0xF6BC8E,dict(fem=1,hair=0x6A2E16,iris=0x5AB03A,frec=8,smirk=1.1,smile=.7,tilt=9,slant=6.5,jaw=.86,chin=.72,wide=1.04,bone=.006,fat=.25,nose=.74,bridge=.86,tip=.003,eyes=1.04,lid=22.,mouth=.88,long=.35,lash=6.)),
    veresk=(0xFAC8A0,dict(fem=1,hair=0xB07A2E,iris=0x8A5AD8,smile=1.0,arch=1.5,tilt=-4,brow=.52,browy=.003,eyes=1.24,rad=34.,lid=27.,slant=.6,fat=1.05,jaw=.99,chin=.98,wide=1.03,long=-.45,nose=.70,tip=.003,mouth=.80,lips=1.0,blush=1.25,lip=0xE0686A)),
    yara=(0xA9673E,dict(fem=1,hair=0x1A1014,iris=0xE0A030,smile=.4,tilt=5,arch=.8,brow=.85,eyes=1.0,lid=20.,slant=3.2,wing=1.5,jaw=1.02,chin=1.1,wide=1.06,bone=.004,fat=.2,nose=.94,bridge=1.18,mouth=1.02,lips=1.25,long=.25,blush=.5,paint=[([(.034,1.668),(.052,1.664),(.070,1.670)],.0032,0xF6EAD0),([(.036,1.655),(.052,1.651),(.067,1.656)],.0032,0x2FC4B8)])),
    zola=(0xE6AE8C,dict(fem=1,hair=0x4A3A44,iris=0xF07A22,wing=1.6,smirk=.9,smile=.3,tilt=10,arch=1.5,brow=.70,eyes=.96,lid=17.,slant=4.5,jaw=.92,chin=.92,wide=1.05,bone=.009,cheek=1.12,fat=0.,nose=.90,bridge=.84,tip=-.001,mouth=.98,lips=1.05,lip=0xA82E30,long=.75,blush=.45,lash=6.4,sock=.34)),
    mara=(0xEFD0C8,dict(fem=1,hair=0x6A5A8E,iris=0x3AD0B8,lid=13.,low=20.,smile=-.2,tilt=-5,arch=.7,brow=.50,browy=.002,eyes=1.10,slant=-1.,jaw=.88,chin=.78,fat=.55,long=-.1,nose=.68,tip=.001,mouth=.72,lips=.95,lip=0x8E5A86,blush=.25,sock=.42,wing=.8,paint=[([(.0445,1.6640),(.0460,1.6600),(.0445,1.6560)],.0036,0x3AD0B8),([(.0445,1.6500),(.0452,1.6475),(.0445,1.6450)],.0024,0x3AD0B8)])))
def mane(r,y0,cols,w,em=None,even=0.,off=0.):
    """прямые волосы по спине: верх держит голова, низ качается на костях хвоста. even — насколько ровно подстрижены концы"""
    B=[('Head',0),('Head',.34),('Tail1',.56),('Tail2',.86),('Tail3',1.05)];o=[]
    for i,x in enumerate((-.100,-.064,-.022,.022,.064,.100)):
        az=180-x*860;y=y0+(.035*(i%2)+abs(x)*.55)*(1-even*.75);o.append(lock(r,[on(az,78,.012),on(az,32,.020),V(x*1.04,1.665,-.108+abs(x)*.25),V(x*1.06,1.56,-.150+abs(x)*.25-off),V(x*1.02,(1.56+y)/2+off,-.215-off),V(x*.96,y,-.262-off*.6)],w,cols,n=12,t=.42,shape=(.4,.9,1.,1.,1.02,1.02,1.,.95,.84,.60,.03) if not even else (.4,.9,1.,1.,1.,1.,1.,1.,.98,.80,.10),bone=B,out=(0,1.45,.05),em=em,seed=40+i))
    return o
# ---------- шесть причёсок. Каждая возвращает (что видно всегда, что видно только без шлема) ----------
def iskra(r,c=(0x9E3216,0xF0642B,0xFFB03C),tie=0xFFB627):
    """высокий хвост языком пламени: волосы гладко убраны назад, над лбом вихор"""
    a,b,d=c;knot=V(0,1.800,-.128);o=[cap_(r,0xC84A1E,55,1.655,back=-.006)];m=0xD9522A
    def sweep(az,el,h=.016,n=5):      # по голове кратчайшим путём к узлу, приподнявшись над кожей
        p=unit_((on(az,el,0.)-C0)/RAD);k=unit_((knot-C0)/RAD);t=np.arccos(np.clip(p@k,-1,1));return [C0+(p*np.sin((1-u)*t)+k*np.sin(u*t))/np.sin(t)*(RAD+(.002+h*np.sin(min(1.,u*1.5)*np.pi*.62))) for u in np.linspace(0,.94,n)]+[knot]
    for i,az in enumerate(np.linspace(-106,106,15)): s=np.sign(az);e0=49 if abs(az)<36 else 49-(abs(az)-36)*.74;o.append(lock(r,sweep(az,e0,.015+.003*(i%2)),.0215,[a,m,b],n=9,t=.50,shape=(.55,.95,1.05,1.05,1.,.85,.62,.42),seed=i))
    for i,(az,el) in enumerate(((-176,-40),(-150,-36),(-126,-22),(126,-22),(150,-36),(176,-40))): o.append(lock(r,sweep(az,el,.013+.003*(i%2),4),.0265,[a,m,b],n=8,t=.42,shape=(.5,1.,1.05,1.,.85,.6,.4),seed=20+i))
    f=[]      # вихор: пряди встают ото лба и ложатся набок
    for i,(x,z,h,sx,L,w) in enumerate(((-.040,.100,.050,.050,.066,.024),(-.018,.108,.064,.078,.080,.027),(.008,.108,.054,.086,.100,.027),(.034,.102,.036,.066,.106,.023),(-.054,.090,.030,-.034,.080,.019))):
        p=V(x,1.795,z);f.append(lock(r,[p-V(0,.012,.030),p+V(sx*.10,h*.70,.012),p+V(sx*.62,h*.86,.030),p+V(sx*1.15,h*.86-L,.026)],w,[m,b,b,d],n=8,t=.50,shape=(.6,.95,1.05,1.,.85,.62,.34,.03),seed=30+i))
    for s in(-1,1): o.append(lock(r,[on(s*66,34,.004),on(s*72,8,.016),V(s*.103,1.685,.066),V(s*.096,1.615,.082)],.0125,[m,b,d],n=7,seed=40+s))
    B=[('Head',0),('Tail1',.16),('Tail2',.55),('Tail3',.95)];o.append(bead(r,knot+V(0,.004,-.016),V(0,.45,-1),.034,tie,'Head',.55))
    for i,(x,up,L,w,q) in enumerate(((0,.055,.52,.046,0),(-.034,.040,.47,.036,-.8),(.034,.040,.46,.036,.8),(-.020,.010,.40,.034,-.4),(.020,.012,.42,.034,.4),(0,-.010,.34,.036,0),(-.046,.018,.33,.024,-1.6),(.046,.020,.35,.024,1.6))):
        k=knot+V(x*.35,0,-.026);o.append(lock(r,[k,k+V(x*1.1,up*.9,-.062),k+V(x*1.5,up*.2-.10,-.128+.02*(i>4)),k+V(x*1.3+.012*q,-.27*L/.45,-.138+.03*(i>4)),k+V(x*.4+.022*q,-L,-.110+.03*(i>4))],w,[m,b,b,d],n=10,t=.55,shape=(.30,.72,1.,1.08,1.02,.92,.78,.60,.36,.02),bone=B,out=(0,1.55,-.12),seed=50+i))
    return o,f
def lisa(r,c=(0x6A2E16,0xA8522A,0xF3D9B0)):
    """две лисьи косы с белыми кончиками: выходят из-под капюшона на грудь, пробор посередине"""
    a,b,d=c;m=0x8A4222;o=[cap_(r,m,60,1.64,fat=-.003)];B=[('Head',0),('Head',.12),('Chest',.85),('Chest',1.)]
    for s in(-1,1):
        for i,(x0,el,w) in enumerate(((4,64,.0215),(16,60,.0205),(34,52,.0200))):
            o.append(lock(r,[on(s*x0,el+10,.000),on(s*(x0+20),el-4,.008-.002*i),on(s*(66+8*i),18-6*i,.012-.004*i),V(s*(.100+.002*i),1.665-.012*i,.060-.020*i),V(s*(.086+.004*i),1.610-.004*i,.062-.018*i)],w,[a,m,b,b],n=8,shape=(.35,.85,1.,1.,.95,.85,.62,.30),seed=i+3*(s>0)))
        o.append(lock(r,[on(s*3,66,.004),on(s*18,48,.014),V(s*.066,1.735,.108),V(s*.083,1.690,.094)],.0120,[m,b,0xC8723A],n=7,seed=11+s))
        o+=braid(r,[V(s*.090,1.632,.056),V(s*.098,1.560,.080),V(s*.100,1.470,.122),V(s*.092,1.370,.142),V(s*.086,1.290,.142)],.0275,[b,m],n=9,bone=B,end=0x4F8A4C,tip=[b,d,0xFFF6E6],out=(0,1.40,-.05))
    for i,az in enumerate(np.linspace(100,260,7)): o.append(lock(r,[on(az,70,-.002),on(az,34,.002),on(az,-8,.006),V(np.sin(np.radians(az))*.080,1.625,np.cos(np.radians(az))*.088-.010)],.030,[a,m,b],n=6,shape=(.5,1.,1.05,1.,.8,.4),seed=20+i))
    return o,[]
def veresk(r,c=(0xB0702A,0xEBB44C,0xFFE39A)):
    """золотые волны до груди, пробор сбоку"""
    a,b,d=c;m=0xD09238;o=[cap_(r,m,60,1.60)];wv=lambda i,k:.013*np.sin(i*1.9+k*2.2)
    part=-24
    for i,(az,to,w) in enumerate(((-20,40,.024),(-14,58,.025),(-6,74,.026),(-34,-62,.022),(-42,-76,.024))):      # чёлка ложится от пробора в обе стороны
        s=1 if to>0 else -1;o.append(lock(r,[on(part,66,.008),on(az+(to-az)*.35,58-3*i%4,.020),on(to*.85,30,.021),on(to*1.12,4,.018)],w,[a,m,b,d],n=8,shape=(.35,.80,1.,1.05,1.,.85,.55,.10),seed=i))
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((78,.108,.052,1.330,.029),(92,.124,.018,1.300,.032),(108,.120,-.030,1.340,.031))):
            p=[on(s*az*.35+part*.6,78,.010),on(s*az,26,.018)]+[V(s*(x+wv(k,i)),yy,z+.022*k*(i<2)*(k<4)*.8+wv(k+1,i)*.8) for k,yy in enumerate(np.linspace(1.655,y,5))];o.append(lock(r,p,w,[a,m,b,b,d],n=13,t=.50,shape=(.35,.8,1.,1.,.92,1.02,.92,1.02,.9,.92,.72,.45,.03),seed=10+i+5*(s>0)))
        o.append(lock(r,[on(s*70,30,.012),V(s*.104,1.690,.078),V(s*.112,1.630,.088),V(s*.100,1.565,.098),V(s*.110,1.500,.110)],.0135,[m,b,d],n=9,seed=30+s))
    B=[('Head',0),('Head',.32),('Tail1',.55),('Tail2',.85),('Tail3',1.05)]
    for i,x in enumerate((-.095,-.058,-.020,.020,.058,.095)):
        az=180-x*900;y=1.17+.03*(i%2)+abs(x)*.5;p=[on(az,76,.010),on(az,30,.020),V(x*1.02,1.665,-.108)]+[V(x*1.05+wv(k,i),yy,-.150-.042*k+wv(k+2,i)*.5) for k,yy in enumerate(np.linspace(1.56,y,4))];o.append(lock(r,p,.034,[a,m,b,b,d],n=13,t=.45,shape=(.4,.85,1.,1.,1.,1.02,.95,1.02,.95,.92,.72,.45,.03),bone=B,out=(0,1.45,.05),seed=40+i))
    return o,[]
def yara(r,c=(0x170E14,0x3A242C,0x6E4650),gold=0xE0A63A,teal=0x2FC4B8):
    """ряды тугих косичек ото лба к затылку, у висков две с бусинами"""
    a,b,d=c;o=[cap_(r,0x24161C,63,1.66,back=-.008)];knot=V(0,1.785,-.128);L=0x4A2E38
    for i,az in enumerate((-84,-60,-37,-15,15,37,60,84)):
        s=np.sign(az);e0=58 if abs(az)<50 else 58-(abs(az)-50)*1.0;hs=on(s*(180-(180-abs(az))*.42),58-abs(az)*.10,.012)
        o+=braid(r,[on(az,e0,.004),on(az*1.10,min(82,e0+22),.009) if abs(az)<50 else on(az+s*24,e0+8,.009),hs,knot+V(s*.018*(1-i%2*.5),-.004*abs(i-3.5),.004)],.0150,[b,L],n=8,fine=3)
    for s in(-1,1):
        for x,z,y,n in((.104,.070,1.560,8),(.112,.034,1.500,9)):
            o+=braid(r,[on(s*(74 if z>.05 else 90),24,.004),V(s*x*.99,1.690,z),V(s*x*1.04,1.62,z+.008),V(s*x*1.02,y,z+.016)],.0120,[b,L],n=n,fine=3,end=gold,tip=[b,L]);p=V(s*x*1.03,(1.62+y)/2+.012,z+.011);o.append(bead(r,p,V(0,1,0),.0125,teal if z>.05 else gold,'Head',.8))
    B=[('Head',0),('Tail1',.18),('Tail2',.58),('Tail3',.96)];o.append(bead(r,knot+V(0,.004,-.012),V(0,.25,-1),.036,gold,'Head',.6))      # толстая коса по спине
    k=[knot+V(0,0,-.022),V(0,1.765,-.198),V(0,1.665,-.236),V(0,1.50,-.262),V(0,1.34,-.280),V(0,1.19,-.290)];o+=braid(r,k,.050,[b,L],n=11,bone=B,end=gold,tip=[b,L,d],out=(0,1.45,.10),k=.66)
    o+=[bead(r,V(0,1.515,-.262),V(0,1,-.10),.037,gold,weights(r,B,[.50])[0],.42)]
    for i,az in enumerate((-158,-130,130,158)): o+=braid(r,[on(az,-30,.004),on(az,8,.009),knot+V(np.sign(az)*.014,-.010,0)],.0155,[b,L],n=5,fine=3)
    return o,[]
def zola(r,c=(0x6E6474,0xBDB6C0,0xDAD4DA),fire=(0xE0602A,0xFFC04A)):
    """длинные прямые волосы пеплом, прямой пробор, концы тлеют"""
    a,b,d=c;m=0x978E9E;o=[cap_(r,m,62,1.60)]
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((52,.094,.092,1.470,.0205),(70,.108,.066,1.380,.0245),(88,.116,.034,1.330,.0260),(106,.116,-.004,1.370,.0260))):
            o.append(lock(r,[on(s*(3+4*i),76-3*i,.008),on(s*az*.62,58-4*i,.020),on(s*az,22,.018),V(s*x,1.660,z),V(s*(x+.004),1.56,z+.010),V(s*(x-.006),y,z+.016)],w,[a,b,b,d,b,fire[0],fire[1]],n=12,t=.40,shape=(.3,.75,1.,1.,1.,1.,1.,.98,.92,.74,.42,.03),em=.80,seed=i+5*(s>0)))
        o.append(lock(r,[on(s*2,74,.014),on(s*22,46,.022),V(s*.074,1.722,.108),V(s*.092,1.655,.096),V(s*.086,1.600,.098)],.0140,[m,b,d,fire[0]],n=9,shape=(.3,.8,1.,1.,1.,.9,.7,.4,.03),em=.80,seed=20+s))
    o+=mane(r,1.10,[a,m,b,b,d,fire[0],fire[1]],.036,em=.80)
    return o,[]
def mara(r,c=(0x5E5088,0xBCAEDC,0xDCD2F4),tip=0x8CFFE0):
    """прямая чёлка и ровные пряди до скул, сзади длинные прямые волосы"""
    a,b,d=c;m=0x9486BA;o=[cap_(r,m,66,1.60)];cut=(.45,.85,1.,1.,1.,.98,.90)
    for i,az in enumerate(np.linspace(-44,44,8)):      # чёлка ровной линией над бровями
        t=np.radians(az);o.append(lock(r,[on(az*.55,80,.010),on(az*.90,56,.021),V(np.sin(t)*.112,1.782,np.cos(t)*.122-.004),V(np.sin(t)*.110,1.738-.004*(i%2)-.006*(abs(az)>30),np.cos(t)*.120+.002)],.0165,[a,m,b,d],n=7,t=.36,shape=cut,seed=i))
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((60,.100,.080,1.628,.0190),(76,.109,.050,1.618,.0205))): o.append(lock(r,[on(s*az*.6,72,.010),on(s*az,38,.020),V(s*x,1.705,z),V(s*(x-.001),y,z+.004)],w,[a,m,b,d],n=7,t=.42,shape=cut,seed=10+i+3*(s>0)))
        for i,(az,x,z,y,w) in enumerate(((94,.114,.014,1.360,.0245),(110,.116,-.026,1.320,.0270))): o.append(lock(r,[on(s*az*.7,74,.010),on(s*az,28,.018),V(s*x,1.660,z),V(s*(x+.004),1.52,z),V(s*x*.98,y,z+.004)],w,[a,m,b,b,d,tip],n=10,t=.40,shape=(.4,.9,1.,1.,1.,1.,.96,.86,.60,.04),seed=20+i+3*(s>0)))
    o+=mane(r,1.16,[a,m,b,b,d,tip],.036,even=1.,off=.048)
    return o,[]
def head(r,n):
    """голова героини целиком: лицо и причёска"""
    from mien import visage
    sk,f=FACES[n];return M.join([visage(r,sk,**f)]+[x for q in globals()[n](r) for x in flatl(q)])
if __name__=='__main__':
    # coifs.py ПАПКА [имя…]: одни головы с причёсками, чтобы посмотреть через view.js
    import sys,os;os.environ['OUT']=sys.argv[1];os.makedirs(sys.argv[1],exist_ok=True)
    import hero_defs as D
    from mien import visage
    H=D.hrig(D.human()[1])
    for n in sys.argv[2:] or list(FACES): sk,f=FACES[n];h=[x for q in globals()[n](H) for x in flatl(q)];m=D.headscale(H,M.join([visage(H,sk,**f)]+h));print(n,sum(len(x.f) for x in h),D.write_model(f'{sys.argv[1]}/hero_{n}.bytes',H,m,'human',2.,{}))
