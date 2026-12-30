"""Из чего собран лагерь у костра: круглые камни, поленья с корой и спилом, шкуры, тканые коврики, котелки.
Рисунок ковра или шкуры здесь же пишется картинкой, а какой кусок из чего сделан, помечает Kit.of. Всё это ложится в models/skin/camp/ИМЯ.npz,
и kit.py (лист camp) переносит на текстуру с точностью до ниточки. На слабых телефонах остаются цвета вершин, поэтому они берутся с той же картинки."""
import os,numpy as np,trimesh
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
from sculpt import solid,loft,rod,ring,flatl,M,V,hexc
from village import RG,B
from sights import slat,turn
PX=640                       # точек картинки на метр
STONE,LOG,END,RUG,IRON,FOOD,ASH,PLAIN,CLAYW,LEAF,BONE=range(11)      # породы; переводит в свои kit.py
rgb=lambda c:hexc(c) if isinstance(c,(int,np.integer)) else np.array(c,float)
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def vnorm(v,f): n=np.zeros_like(v);c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);[np.add.at(n,f[:,k],c) for k in range(3)];return n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
def wob(p,f,seed=0):
    """плавная рябь от -1 до 1"""
    r=np.random.default_rng(seed);o=np.zeros(len(p))
    for k in range(4): w=r.normal(size=3);w*=f*(1+.5*k)/np.linalg.norm(w);o+=np.sin(p@w+r.uniform(0,6.28))/(1+.6*k)
    return o/2.2
def of(m,kind):
    for q in flatl([m]): q.stuff=kind
    return m
def paint(m,c):
    """цвет по вершинам, а не по граням"""
    m.cc=np.clip(np.asarray(c),0,1)[m.f];m.fc=m.cc.mean(1);return m
def shiny(m,a=250): m.em[:]=(255-a)/255.;return m
ico={k:(lambda t:(np.array(t.vertices),np.array(t.faces)))(trimesh.creation.icosphere(subdivisions=k)) for k in(0,1,2,3)}
SOOT=0x2A2422
def soot_(m,c,k=.80,r0=.64):
    """камень закопчён со стороны огня"""
    n=vnorm(m.v,m.f);r=np.hypot(m.v[:,0],m.v[:,2])+1e-6;t=-(n[:,0]*m.v[:,0]+n[:,2]*m.v[:,2])/r;w=(sm(-.10,.75,t+(r0-r)*1.5+.16*wob(m.v,16,2))*k)[:,None];return c*(1-w)+rgb(SOOT)*w
def stone(rng,p,q,col,t=None,cuts=6,sub=2,sooty=.80,bev=.84,kind=STONE):
    """полевой камень: округлый, с несколькими стёртыми сколами"""
    v,f=ico[sub];v=np.sign(v)*np.abs(v)**bev;v=v/np.abs(v).max()
    for _ in range(cuts): n=rng.normal(size=3);n/=np.linalg.norm(n);s=v@n;d=rng.uniform(.70,.92);v=v-np.outer(np.maximum(s-d,0)*.88,n)
    v=v*(1+.05*wob(v,3.1,int(rng.integers(1e6))))[:,None]*np.array(q);u=v.copy()
    if t is not None: v=t.apply(v)
    m=solid(RG,v+np.array(p,float),f,0xFFFFFF,B,0,58);c=np.tile(rgb(col)*rng.uniform(.92,1.08),(len(v),1))*(1+.10*wob(u,9,int(rng.integers(1e6)))+.10*u[:,1]/q[1])[:,None]
    return of(paint(m,soot_(m,c,sooty) if sooty else c),kind)
def rim(rng,n,r,h,cols,skip=(),lay=0.,sooty=.80,cuts=6):
    """кольцо камней: h — полуразмеры вдоль радиуса, вверх, по кругу. Между большими лежат мелкие"""
    o=[]
    for i in range(n):
        if i in skip: continue
        a=(i+rng.uniform(-.10,.10))*2*np.pi/n+lay;q=np.array(h)*rng.uniform(.88,1.18,3);o.append(stone(rng,V(np.cos(a)*r,q[1]*.74,np.sin(a)*r),q,cols[i%len(cols)],turn(-np.degrees(a),0,rng.uniform(-8,8)),cuts,2,sooty))
        b=a+np.pi/n;z=rng.uniform(.045,.075);R=r+rng.uniform(.09,.15);o.append(stone(rng,V(np.cos(b)*R,z*.5,np.sin(b)*R),(z,z*.75,z*1.15),cols[(i+1)%len(cols)],turn(rng.uniform(0,360)),4,1,0))
    return o
def stick(rng,pts,rs,cols,n=10,knot=.05,ends=(1,0),cut=(0xE2B87C,0xC08A50)):
    """жердь или полено: ствол с наростами, на торцах спил с кольцами. cols — цвета вдоль"""
    pts=np.array(pts,float);K=len(pts);d=np.gradient(pts,axis=0);R=[ring(p,max(r,1e-3),n,t) for p,r,t in zip(pts,rs,d)];seed=int(rng.integers(1e6))
    v=np.vstack(R);c=np.repeat(pts,n,0);v=c+(v-c)*(1+knot*wob(v,42,seed)+knot*.8*wob(v,17,seed+1))[:,None];R=[v[i*n:(i+1)*n] for i in range(K)]
    m=loft(RG,R,0xFFFFFF,B,cap=False,crease=75);T=np.linspace(0,1,K).repeat(n);L=np.array([rgb(x) for x in cols]);q=np.linspace(0,1,len(L));C=np.stack([np.interp(T,q,L[:,j]) for j in range(3)],-1)*(1+.13*wob(v,30,seed+2))[:,None];o=[of(paint(m,C),LOG)]
    for e,i,s in((ends[0],0,-1),(ends[1],K-1,1)):
        a=R[i];z=a.mean(0);dd=d[i]/np.linalg.norm(d[i])*s;w=np.vstack([a,z+dd*.004,z+(a-z)*.90+dd*.004]);f=[]
        for k in range(n): j=(k+1)%n;f+=[[k,j,n+1+j],[k,n+1+j,n+1+k],[n+1+k,n+1+j,n]]
        g=solid(RG,w,f,0xFFFFFF,B,0,60);x=np.cross(w[f[0][1]]-w[f[0][0]],w[f[0][2]]-w[f[0][0]])
        if x@dd<0: g.f=g.f[:,::-1]
        lo=rgb(cut[1])*.62 if e else C[i*n]*.8;hi=rgb(cut[0]) if e else C[i*n]*.8;o.append(of(paint(g,np.vstack([np.tile(lo,(n,1)),hi[None],np.tile(hi*.96,(n,1))])),END if e else LOG))
    return o
LOGS=[(k*2*np.pi/6+.35+.2*(k%2),(.60,.54,.57)[k%3],(.40,.47,.36)[k%3]) for k in range(6)]
def logline(a,r,h): d=V(np.cos(a),0,np.sin(a));return d*r+V(0,.055,0),-d*.05+V(0,h,0)
def wood(rng):
    """дрова шалашом: снизу кора, к верхушке уголь; под ними холмик золы"""
    n=30;q=np.arange(n)*2*np.pi/n;w=1+.08*np.sin(q*3+1)+.05*np.sin(q*7)+.03*np.sin(q*11+2);H=((.70,.0),(.62,.035),(.50,.07),(.34,.10),(.16,.12),(.04,.125));v=np.vstack([np.c_[np.cos(q)*r*(1+(w-1)*(r/.7)),np.full(n,y),np.sin(q)*r*(1+(w-1)*(r/.7))] for r,y in H]);v[n:,1]+=.012*wob(v[n:],26,4)
    m=loft(RG,[v[i*n:(i+1)*n] for i in range(len(H))],0xFFFFFF,B,cap=False,crease=80);z=np.repeat([r for r,_ in H],n);c=np.where((z>.3)[:,None],rgb(0x716B66),rgb(0x3A3432))*(1+.16*wob(v,20,5))[:,None]
    v2=np.vstack([m.v,[0,.13,0]]);k=len(H)*n-n;f2=np.vstack([m.f,[[len(v2)-1,k+(i+1)%n,k+i] for i in range(n)]]);m=solid(RG,v2,f2,0xFFFFFF,B,0,80);bad=vnorm(m.v,m.f)[-1][1]<0
    if bad: m.f[-n:]=m.f[-n:][:,::-1]
    o=[of(paint(m,np.vstack([c,rgb(0x2E2826)])),ASH)]
    for a,r,h in LOGS:
        A,T=logline(a,r,h);t=np.array([0,.10,.24,.40,.56,.72,.88,1.]);p=A+(T-A)*t[:,None];s=np.cross(T-A,V(0,1,0));s/=np.linalg.norm(s);p+=s*(.012*np.sin(t*5+a*3))[:,None];o+=stick(rng,p,np.array([.078,.076,.073,.070,.066,.060,.052,.036]),(0x7A5640,0x6A4836,0x43302A,0x2A2222,0x1E1A1C,0x231E20),12,.06)
    return o
# ---------- Картинки ----------
class Pic:
    """картинка подстилки: x поперёк, z вдоль, в метрах от середины; лежит в точке c, повёрнута на yaw"""
    def __init__(s,img,w,h,c,yaw): s.img=np.clip(img,0,1).astype('f4');s.w,s.h=w,h;s.c=V(c[0],0,c[1]);s.t=turn(yaw)
    def at(s,p): q=s.t.inv().apply(np.asarray(p,float)-s.c);H,W=s.img.shape[:2];return np.c_[(q[:,0]/s.w+.5)*W-.5,(q[:,2]/s.h+.5)*H-.5]
    def take(s,p,blur=0):
        x=s.at(p);im=s.img if not blur else np.stack([np.maximum(nd.uniform_filter(s.img[...,j],blur),.52*nd.maximum_filter(s.img[...,j],blur)) for j in range(3)],-1);return np.stack([nd.map_coordinates(im[...,j],[x[:,1],x[:,0]],order=1,mode='nearest') for j in range(3)],-1)
def grid(w,h): W,H=int(w*PX),int(h*PX);x,z=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H);return x,z
def cloth(f,w,h,seed=0,rough=.10,pitch=.0125,worn=.35):
    """ткань: рисунок f(u,v) по ниткам, видно переплетение, местами выцвела"""
    u,v=grid(w,h);r=np.random.default_rng(seed);nu,nv=int(w/pitch),int(h/pitch);iu=np.minimum((u*nu).astype(int),nu-1);iv=np.minimum((v*nv).astype(int),nv-1);c=f((iu+.5)/nu,(iv+.5)/nv)          # край рисунка идёт по ниткам, ступеньками
    fu,fv=u*nu-iu,v*nv-iv;over=(iu+iv)%2==0;hump=np.where(over,np.sin(np.pi*fv)*(.72+.28*np.sin(np.pi*fu)),np.sin(np.pi*fu)*(.72+.28*np.sin(np.pi*fv)));thr=np.where(over,r.normal(0,1,nv)[iv],r.normal(0,1,nu)[iu])
    big=nd.gaussian_filter(r.normal(size=u.shape),PX*.07);big/=big.std();c=c*(.74+.36*hump+rough*.45*thr+.05*big)[...,None];g=c.mean(-1,keepdims=True);k=np.clip(big*.5+.1,0,1)[...,None]*worn*.5;return c*(1-k)+(g*.6+c*.4)*1.10*k
def bands(*rows):
    """полосы поперёк: (ширина, цвет[, узор, второй цвет]). узоры: zig зигзаг, dia ромбы, dot горох, tri зубцы"""
    W=np.cumsum([r[0] for r in rows]);W=W/W[-1]
    def f(u,v):
        o=np.zeros(u.shape+(3,));a=0.
        for b,r in zip(W,rows):
            k=(u>=a)&(u<=b+1e-9);t=(u-a)/(b-a);o[k]=rgb(r[1])
            if len(r)>2:
                n=r[4] if len(r)>4 else 7;s=np.abs((v*n)%1-.5)*2
                q={'zig':np.abs(t-.5-(s-.5)*.55)<.15,'dia':np.abs(t-.5)*2+s<.86,'dot':(t-.5)**2*4+(s)**2<.30,'tri':t<.12+.76*s,'eye':((np.abs(t-.5)*2+s<.95)&(np.abs(t-.5)*2+s>.42))}[r[2]];o[k&q]=rgb(r[3])
            a=b
        return o
    return f
def carpet(base,edge,a,b,c,n=3,asp=1.5):
    """ковёр: кайма с зубцами, внутри цепочка ступенчатых ромбов и мелкие ромбики между ними"""
    def f(u,v):
        o=np.zeros(u.shape+(3,));o[:]=rgb(base);du=np.minimum(u,1-u)*asp;dv=np.minimum(v,1-v);d=np.minimum(du,dv);along=np.where(du<dv,v,u*asp)
        x=(u*asp-asp/2);k=np.round(x/(asp*.78/n));k=np.clip(k,-(n//2),n//2) if n%2 else k;xx=x-k*asp*.78/n;st=lambda q,s:np.floor(q/s)*s;D=st(np.abs(xx),.026)*1.25+st(np.abs(v-.5),.026);D1=np.abs(xx)*1.25+np.abs(v-.5)
        for lim,col in((.335,edge),(.300,a),(.235,b),(.205,base),(.150,c),(.105,edge),(.070,b)): o[(D if lim>.12 else D1)<lim]=rgb(col)
        s=np.abs(((x)/(asp*.78/n)+.5)%1-.5)*(asp*.78/n);xx2=s if True else s;E=st(np.abs(np.abs(((x/(asp*.78/n))+.5)%1)-.0),1);m=np.minimum(((x/(asp*.78/n)+.5)%1),1-((x/(asp*.78/n)+.5)%1))*(asp*.78/n)
        for q,col in((.085,a),(.055,b),(.026,edge)): o[(st(m,.013)+st(np.abs(np.abs(v-.5)-.235),.013)<q)&(D>.335)]=rgb(col)
        t=np.abs((along*13)%1-.5)*2;w=d<.150;o[w]=rgb(edge);o[w&(d>.045)&(d<.120)]=rgb(a);o[w&(d>.045)&(d<.120)&((d-.045)/.075<t)]=rgb(b);o[w&(d>.045)&(d<.120)&((d-.045)/.075<t*.45)]=rgb(c);o[d<.020]=rgb(c);return o
    return f
def plaid(a,b,c,d):
    """клетчатый плед: полосы вдоль и поперёк просвечивают друг через друга"""
    L=[(0,a),(.34,a),(.36,c),(.42,c),(.44,b),(.80,b),(.82,d),(.86,d),(.88,a),(1.,a)]
    def g(t): t=t%1;o=np.zeros(t.shape+(3,));o[:]=rgb(a);[o.__setitem__((t>=p[0]),rgb(p[1])) for p in L];return o
    return lambda u,v:(g(u*3.2+.1)*.5+g(v*2.2+.3)*.5)
def sack(a,b,patch,seam=0x4A3626):
    """мешковина: грубое полотно, две заплаты с крупным стежком"""
    def f(u,v):
        o=np.zeros(u.shape+(3,));o[:]=rgb(a);o[(np.abs(u-.12)<.018)|(np.abs(u-.18)<.010)]=rgb(b)
        for x,y,w,h,c in patch:
            k=(np.abs(u-x)<w)&(np.abs(v-y)<h);o[k]=rgb(c);e=np.minimum(w-np.abs(u-x),(h-np.abs(v-y))*.66);s=((u+v*.66)*38)%1<.55;o[k&(e<.016)&(e>.004)&s]=rgb(seam);o[(np.abs(u-x)<w+.012)&(np.abs(v-y)<h+.018)&~k&s]=rgb(seam)
        return o
    return f
def scaly(a,b,c):
    """выделанная чешуйчатая кожа: ряды внахлёст"""
    def f(u,v):
        n=15;row=np.floor(v*n);x=(u*n*1.5+.5*(row%2));fx=x%1-.5;fy=(v*n)%1;d=np.sqrt((fx*1.9)**2+(1-fy)**2*.9);h=np.sin(np.floor(x)*12.9+row*78.2)*.5+.5;o=rgb(a)*(1-h[...,None]*.5)+rgb(b)*h[...,None]*.5;o=o*(.55+.65*np.clip(1.15-d,0,1))[...,None];o[(np.abs(d-.93)<.07)]=rgb(c);return o
    return f
HIDE=[(0,.56),(.09,.55),(.15,.50),(.19,.41),(.30,.44),(.41,.47),(.47,.42),(.46,.34),(.36,.26),(.29,.14),(.27,.0),(.30,-.16),(.40,-.24),(.45,-.33),(.40,-.42),(.29,-.40),(.18,-.38),(.10,-.44),(.055,-.55),(0,-.63)]
def outline(k,n=88):
    p=np.array(HIDE+[(-x,z) for x,z in HIDE[-2:0:-1]])*k*np.array([1,.94]);p=np.vstack([p,p[:1]]);
    for _ in range(2): a=p[:-1]*.75+p[1:]*.25;b=p[:-1]*.25+p[1:]*.75;p=np.stack([a,b],1).reshape(-1,2);p=np.vstack([p,p[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];t=np.linspace(0,s[-1],n,endpoint=False);return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def furs(k,cols,seed,spots=None):
    """шкура: ворс уложен от загривка к хвосту и к краям, прядь на пряди. cols: бока, хребет, светлые кончики"""
    w=h=1.3*k;S_=2;W=int(w*PX);P=outline(k,200);im=Image.new('L',(W,W));ImageDraw.Draw(im).polygon([tuple(q) for q in (P/w+.5)*W],fill=255);ins=np.array(im)>0;dist=nd.distance_transform_edt(ins)/PX;gz,gx=np.gradient(nd.gaussian_filter(dist,PX*.03))
    r=np.random.default_rng(seed);a,b,c=(rgb(q) for q in cols);img=Image.new('RGB',(W*S_,W*S_),tuple(int(q*150) for q in b));D=ImageDraw.Draw(img);n=int(15000*k*k);ys,xs=np.where(nd.binary_dilation(ins,iterations=6));i=r.choice(len(ys),n);z=ys[i]/W-.5;o=np.argsort(z+r.normal(0,.02,n))          # от хвоста к голове: верхняя прядь ложится на нижнюю
    lay=nd.gaussian_filter(r.normal(size=(W,W)),PX*.035);lay/=lay.std()
    for j in i[o]:
        y,x=ys[j],xs[j];q=dist[y,x];e=1-sm(.0,.10*k,q);d=np.array([-gx[y,x],-gz[y,x]]);d=d/(np.linalg.norm(d)+1e-6);u=np.array([0,-1.])*(1-.75*e)+d*(.35+.9*e);u=u/np.linalg.norm(u);ang=r.normal(0,.20)+.25*lay[y,x];u=np.array([u[0]*np.cos(ang)-u[1]*np.sin(ang),u[0]*np.sin(ang)+u[1]*np.cos(ang)])
        X,Z=(x/W-.5)*w,(y/W-.5)*h;sp=np.exp(-(X/(.075*k))**2)*sm(-.60*k,-.40*k,Z);g=a*(1-sp)+b*sp;g=g*(1-.30*sm(.22*k,.42*k,abs(X)))+rgb(b)*.30*sm(.22*k,.42*k,abs(X))
        if spots is not None and np.sin(X*61/k+2*np.sin(Z*17/k))*np.sin(Z*53/k+2*np.sin(X*23/k))>.42 and abs(X)>.06*k: g=rgb(spots)
        t=r.random();g=g*(.72+.42*r.random()+.10*lay[y,x]);g=g*(1-.42*(t>.70))+c*.42*(t>.70);L=r.uniform(.035,.070)*PX*S_*(.8+.4*e);s=np.array([x,y])*S_;m=s+u*L*.5+np.array([-u[1],u[0]])*r.normal(0,.08)*L;q2=s+u*L
        for wd,f in((r.uniform(4.2,6.),.62),(r.uniform(2.2,3.4),1.)): D.line([tuple(s),tuple(m),tuple(q2)] if f<1 else [tuple(s+u*L*.16),tuple(m),tuple(q2)],fill=tuple(int(v) for v in np.clip(g*f*255,0,255)),width=int(wd))
    return np.asarray(img.resize((W,W),Image.LANCZOS))/255.
# ---------- Подстилки ----------
class Kit:
    """собирает куски одного лагеря, картинки подстилок и метки пород"""
    def __init__(s): s.pics=[];s.done=[]
    def rug(s,rng,c,yaw,w,h,f,fringe=None,y=.076,curl=0.,nu=16,nv=11,seed=1,n=15,ends=(0,1),**kw):
        """тканая подстилка с толщиной и мягкими волнами, по коротким сторонам кисти"""
        p=Pic(cloth(f,w,h,seed,**kw),w,h,c,yaw);ph=rng.random(4)*6;T=lambda q:p.t.apply(q)+p.c
        hgt=lambda x,z:y+.010*np.sin(x*7+ph[0])*np.cos(z*8+ph[1])+.005*np.sin(x*17+z*9+ph[2])+curl*np.maximum(0,x/w+z/h-.60)**1.5*2.4
        U=np.r_[0,.018,np.linspace(.05,.95,nu-3),.982,1.];Z=np.r_[0,.028,np.linspace(.08,.92,nv-3),.972,1.];g=np.array([[a,b] for a in U for b in Z]);x,z=(g[:,0]-.5)*w,(g[:,1]-.5)*h;x=x*(1+.012*np.sin(z*11+ph[0]));z=z*(1+.018*np.sin(x*9+ph[1]));rim_=np.minimum(np.minimum(g[:,0],1-g[:,0])*w,np.minimum(g[:,1],1-g[:,1])*h);yy=hgt(x,z)-.016*(1-sm(0,.018,rim_))
        v=np.c_[x,yy,z];a,b=len(U),len(Z);F=[];ix=lambda i,j:i*b+j
        for i in range(a-1):
            for j in range(b-1): F+=[[ix(i,j),ix(i,j+1),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i+1,j)]]
        E=[ix(i,0) for i in range(a-1)]+[ix(a-1,j) for j in range(b-1)]+[ix(i,b-1) for i in range(a-1,0,-1)]+[ix(0,j) for j in range(b-1,0,-1)];k0=len(v);v=np.vstack([v,v[E]*[1,0,1]-[0,.01,0]])
        for k in range(len(E)): q=(k+1)%len(E);F+=[[E[k],E[q],k0+q],[E[k],k0+q,k0+k]]
        v=T(v);F=np.array(F);nn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);o=v[F].mean(1)-v[:k0].mean(0);o[:(a-1)*(b-1)*2]=(0,1,0);bad=(nn*o).sum(1)<0;F[bad]=F[bad][:,::-1];m=solid(RG,v,F,0xFFFFFF,B,0,62);cl=p.take(v,int(PX*w/nu*.9)|1);cl[k0:]*=.7;o=[of(paint(m,cl),RUG+100*len(s.pics))]
        if fringe is not None:
            for e in ends:
                for k in range(n):
                    zz=((k+.5)/n-.5)*h*.97;sg=1 if e else -1;L=rng.uniform(.060,.085);dz=rng.uniform(-.014,.014);xx=sg*w*.497;hw=h/n*.34;y0=float(hgt(xx,zz))-.010;q=np.array([[xx,y0,zz-hw],[xx,y0,zz+hw],[xx+sg*L*.45,y0-.006,zz+dz*.5+hw*.55],[xx+sg*L*.45,y0-.006,zz+dz*.5-hw*.55],[xx+sg*L,.052,zz+dz+hw*.95],[xx+sg*L,.052,zz+dz-hw*.95]]);t=solid(RG,T(q),[[0,1,2],[0,2,3],[3,2,4],[3,4,5]],0xFFFFFF,B,0,60)
                    if np.cross(t.v[1]-t.v[0],t.v[2]-t.v[0])[1]<0: t.f=t.f[:,::-1]
                    g=rgb(fringe)*rng.uniform(.88,1.08);o.append(of(paint(t,g*np.array([.8,.8,.96,.96,1.1,1.1])[:,None]),PLAIN))
        s.pics.append(p);return o
    def pelt(s,rng,c,yaw,k,cols,seed=1,spots=None,thick=1.):
        """шкура: край в клоках, середина пышнее"""
        w=1.3*k;p=Pic(furs(k,cols,seed,spots),w,w,c,yaw);p.img=p.img[::-1] if False else p.img;E=outline(k,88);n=len(E);N=np.roll(E,-1,0)-np.roll(E,1,0);N=np.c_[N[:,1],-N[:,0]];N/=np.linalg.norm(N,axis=1)[:,None]
        if (N*E).sum()<0: N=-N
        jag=(np.arange(n)%2)*rng.uniform(.018,.044,n)-(np.arange(n)%2==0)*rng.uniform(.0,.012,n);A=E+N*jag[:,None]*k+np.array([0,-.008]);R=[(A*.99,.0),(A,.056)];
        for f,y in((.93,.076),(.82,.090),(.60,.100),(.32,.106),(.10,.108)): R.append((E*f,.05+(y-.05)*thick))
        v=np.vstack([np.c_[q[:,0],np.full(n,y),q[:,1]] for q,y in R]);v[2*n:,1]+=.007*wob(v[2*n:],24,seed);v=np.vstack([v,[0,.05+.059*thick,0]]);F=[]
        for i in range(len(R)-1):
            for j in range(n): a,b=i*n+j,i*n+(j+1)%n;F+=[[a,b,b+n],[a,b+n,a+n]]
        q=(len(R)-1)*n;F+=[[q+j,q+(j+1)%n,len(v)-1] for j in range(n)];F=np.array(F);v=p.t.apply(v)+p.c;nn=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);bad=nn[:,1]<0;F[bad]=F[bad][:,::-1];m=solid(RG,v,F,0xFFFFFF,B,0,80);s.pics.append(p);return [of(paint(m,p.take(v,int(PX*.05)|1)),RUG+100*(len(s.pics)-1))]
    def add(s,ms):
        ms=[m for m in flatl(ms) if len(m.f)];s.done+=ms;return ms
    def save(s,n,extra=()):
        """метки: у каждой вершины своя порода и номер картинки"""
        P=np.vstack([m.v for m in s.done]+[e[0] for e in extra]);K=np.concatenate([np.full(len(m.v),getattr(m,'stuff',PLAIN)) for m in s.done]+[np.full(len(e[0]),e[1]) for e in extra]);d=os.environ.get('OUT','out')+'/skin/camp';os.makedirs(d,exist_ok=True)
        np.savez_compressed(f'{d}/{n}.npz',P=P.astype('f4'),K=K,n=len(s.pics),**{f'i{i}':(p.img*255+.5).astype('u1') for i,p in enumerate(s.pics)},**{f'm{i}':np.r_[p.w,p.h,p.c,p.t.as_quat()] for i,p in enumerate(s.pics)})
# ---------- Утварь ----------
def lathe(p,rh,col,n=22,crease=48,cap=True,kind=IRON,metal=True):
    """точёная вещь: пары радиус и высота, цвет один или на каждый пояс"""
    q=np.arange(n)*2*np.pi/n;m=loft(RG,[np.c_[p[0]+np.cos(q)*r,np.full(n,p[1]+h),p[2]+np.sin(q)*r] for r,h in rh],0xFFFFFF,B,cap=cap,crease=crease);L=[rgb(c) for c in (col if isinstance(col,(list,tuple)) else [col]*len(rh))];c=np.vstack([np.repeat(np.array(L),n,0)]+([[L[0]],[L[-1]]] if cap else []));paint(m,c);of(m,kind);return shiny(m) if metal else m
def pipe(pts,rs,col,n=8,kind=IRON,metal=True,crease=60,em=0): m=rod(RG,pts,rs,0xFFFFFF,B,n,crease=crease);paint(m,np.tile(rgb(col),(len(m.v),1)));of(m,kind);return shiny(m) if metal else m
def arc(pts,n=12):
    """плавная кривая через точки"""
    p=np.array(pts,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,max(2,n//(len(p)-3)),endpoint=False): a,b,c,d=p[i-1:i+3];o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-2]])
def pot(c,k=1.,col=0x3A3B43,soup=0xD07A34,hang=True,bits=(0xF2B23A,0x8FB04A,0xE86A2A,0xF0DDB0)):
    """котелок: пузатый, с отвёрнутым краем и ушками, внутри похлёбка"""
    c=np.array(c,float);d=lambda q:tuple(rgb(col)*q);R=[(.08,-.03),(.17,-.005),(.235,.055),(.268,.13),(.268,.19),(.245,.25),(.222,.285),(.224,.300),(.252,.325),(.258,.340),(.250,.352),(.226,.348),(.212,.325),(.206,.280)]
    o=[lathe(c,[(r*k,h*k) for r,h in R],[d(.62),d(.66),d(.76),d(.95),d(1.05),d(1.0),d(.9),d(1.05),d(1.35),d(1.6),d(1.6),d(1.2),d(.6),d(.45)],24)]
    for s in(-1,1): o.append(pipe(arc([c+V(s*.235,.24,-.045)*k,c+V(s*.295,.285,-.03)*k,c+V(s*.305,.30,.0)*k,c+V(s*.295,.285,.03)*k,c+V(s*.235,.24,.045)*k],8),[.012*k]*9,d(1.2),6))
    if hang: o.append(pipe(arc([c+V(-.298,.29,0)*k,c+V(-.285,.42,0)*k,c+V(-.17,.60,0)*k,c+V(0,.67,0)*k,c+V(.17,.60,0)*k,c+V(.285,.42,0)*k,c+V(.298,.29,0)*k],18),[.011*k]*19,d(1.3),6))
    if soup is not None:
        n=20;q=np.arange(n)*2*np.pi/n;r=np.random.default_rng(3);v=np.vstack([np.c_[np.cos(q)*.214,np.full(n,.305),np.sin(q)*.214],np.c_[np.cos(q)*.12,np.full(n,.311),np.sin(q)*.12],[[0,.312,0]]])*k+c;f=[]
        for j in range(n): i=(j+1)%n;f+=[[j,n+i,i],[j,n+j,n+i],[n+j,2*n,n+i]]
        m=solid(RG,v,f,0xFFFFFF,B,0,80)
        if vnorm(m.v,m.f)[-1][1]<0: m.f=m.f[:,::-1]
        s=rgb(soup);o.append(shiny(of(paint(m,np.vstack([np.tile(s*.72,(n,1)),np.tile(s,(n,1)),s[None]*1.12])),FOOD),251))
        for j in range(9): a=j*2.4;R_=.165*np.sqrt((j+.6)/9);z=r.uniform(.024,.040);o.append(stone(r,c+V(np.cos(a)*R_,.315,np.sin(a)*R_)*k,np.array([z,z*.6,z*.85])*k,bits[j%len(bits)],turn(j*50),3,1,0,.9,FOOD))
    return o
def links(a,b,n,r=.015,col=0x5A5C66):
    """цепь из круглых звеньев"""
    a,b=V(*a),V(*b);o=[];L=(b-a)/n
    for k in range(n):
        z=a+L*(k+.5);s=V(1,0,0) if k%2 else V(0,0,1);u=L*.62;q=np.linspace(0,2*np.pi,9);m=pipe([z+u*np.cos(t)+s*np.sin(t)*r*1.35 for t in q],[r*.42]*9,col,5);o.append(m)
    return o
def kettle(c,k,yaw,cols=(0xB86A3A,0xD88A50,0x8E4C2A)):
    """чайник: пузатый, с носиком, дужкой и крышкой"""
    z=V(0,0,0);o=[lathe(z,[(.11,0),(.155,.025),(.182,.08),(.178,.14),(.140,.20),(.092,.235),(.090,.248),(.086,.255),(.045,.272),(.012,.280)],[cols[2],cols[2],cols[0],cols[1],cols[0],cols[0],cols[1],cols[1],cols[0],cols[1]],24),stone(np.random.default_rng(1),V(0,.300,0),(.024,.024,.024),cols[1],None,0,1,0,1.,IRON)]
    P=arc([V(.14,.07,0),V(.225,.10,0),V(.265,.18,0),V(.32,.245,0),V(.35,.25,0)],12);o.append(pipe(P,np.linspace(.044,.018,len(P)),cols[0],10));P=arc([V(-.10,.215,0),V(-.135,.33,0),V(-.07,.42,0),V(.07,.42,0),V(.135,.33,0),V(.10,.215,0)],16);o.append(pipe(P,[.011]*len(P),0x5A4232,7,LOG,False));t=turn(yaw)
    for m in o: m.v=t.apply(m.v*k)+np.array(c)
    return o
def put(ms,k,yaw,c):
    t=turn(yaw)
    for m in flatl(ms): m.v=t.apply(m.v*k)+np.array(c,float)
    return ms
def bowl(x,z,c,soup=0xD07A34,k=1.): return [lathe(V(x,0,z),[(.050*k,.0),(.085*k,.022*k),(.108*k,.060*k),(.110*k,.068*k),(.098*k,.066*k),(.088*k,.050*k)],[tuple(rgb(c)*q) for q in(.7,.85,1.,1.25,1.15,.6)],18,60,True,LOG,False),of(lathe(V(x,.046*k,z),[(.090*k,0),(.02*k,.004)],soup,16,80,True,FOOD,False),FOOD)]
def fish(p,d,k,cols):
    """рыбка на пруте: спинка тёмная, брюшко светлое, хвост и плавник"""
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,V(0,1,0));x/=np.linalg.norm(x);y=np.cross(x,d);T=np.array([0,.05,.12,.20,.27,.315,.335]);r=np.array([.010,.030,.052,.056,.046,.026,.006]);n=10;q=np.arange(n)*2*np.pi/n;R=[p+d*t*k+(x*(np.cos(q)*a*.55)[:,None]+y*(np.sin(q)*a)[:,None])*k for t,a in zip(T,r)];m=loft(RG,R,0xFFFFFF,B,crease=70);w=(np.tile(np.sin(q),len(T))*.5+.5)[:,None];c=rgb(cols[1])*(1-w)+rgb(cols[0])*w;c=np.vstack([c,c[:1],c[-1:]]);o=[of(paint(m,c),FOOD)]
    for a,b,h in((-.075,-.02,.055),(.13,.22,.085)):
        v=np.array([p+d*.01*k,p+d*a*k+y*h*k,p+d*(a+.02)*k,p+d*a*k-y*h*k]) if a<0 else np.array([p+d*a*k+y*.045*k,p+d*(a-.01)*k+y*h*k,p+d*b*k+y*.05*k,p+d*b*k+y*.04*k]);v=np.vstack([v+x*.004,v-x*.004]);t=solid(RG,v,[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],0xFFFFFF,B,0,30);o.append(of(paint(t,np.tile(rgb(cols[2]),(8,1))),FOOD))
    return o
def shroom(p,k=1.,cap=0xB4562E,stem=0xF0DEBC,d=(0,1,0),dots=False):
    """гриб: ножка с утолщением, выпуклая шляпка"""
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);o=[of(rod(RG,[p,p+d*.05*k,p+d*.10*k],[.026*k,.018*k,.020*k],stem,B,9,crease=70),FOOD)];R=[(.030,.088),(.062,.090),(.070,.105),(.058,.130),(.034,.148),(.008,.155)];m=loft(RG,[ring(p+d*h*k,r*k,14,d) for r,h in R],0xFFFFFF,B,crease=62);c=rgb(cap);o.append(of(paint(m,np.vstack([np.repeat(np.array([rgb(stem)*.8,c*.72,c*.9,c*1.05,c*1.15,c*1.2]),14,0),[rgb(stem)*.8],[c*1.2]])),FOOD));return o
