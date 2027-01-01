"""Портной: то, что у героев видно вблизи. Шарф из витков со складками и концом на груди, меховой воротник из пушистых клоков, кисть руки, вылепленная целиком,
наплечники и чешуя. Свет везде идёт от самой фигуры (нормали по точкам), граней не видно. Меха и шарфы лежат на кости Chest, наплечники на Shoulder и UpperArm."""
from sculpt import *
from coifs import curve as curve_
from smithy import spaulder,thorn,tint,ramp as shades
unit=lambda a:a/max(np.linalg.norm(a),1e-9)
rgb=lambda c:hexc(c) if np.isscalar(c) else np.asarray(c,float)
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def web(r,G,C,b,ref=None,rows=False,cols=True,em=0.):
    """сетка точек с плавным светом. rows и cols: замкнута ли она по рядам и по столбцам. ref — точка внутри для каждого ряда, от неё смотрят нормали"""
    G=np.asarray(G,float);K,n=G.shape[:2];C=np.broadcast_to(np.asarray(C,float),G.shape).reshape(-1,3);v=G.reshape(-1,3);f=[]
    for i in range(K if rows else K-1):
        for j in range(n if cols else n-1):
            a,b_,c,d=i*n+j,i*n+(j+1)%n,((i+1)%K)*n+(j+1)%n,((i+1)%K)*n+j;f+=[[a,b_,c],[a,c,d]] if np.linalg.norm(v[a]-v[c])<=np.linalg.norm(v[b_]-v[d]) else [[a,b_,d],[b_,c,d]]
    f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ok=np.linalg.norm(z,axis=1)>1e-10;f=f[ok];z=z[ok]
    if ref is not None and (z*(v[f].mean(1)-np.repeat(np.asarray(ref,float),n,0)[f[:,0]])).sum()<0: f=f[:,::-1];z=-z
    nn=np.zeros_like(v)
    for k in range(3): np.add.at(nn,f[:,k],z)
    nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;c=np.clip(C[f],0,1);w=wrow(r,len(v),b) if isinstance(b,str) else b(v);return M(v,f,c.mean(1),w,np.full(len(f),float(em)),80,nn[f],c)
# ---------- ткань ----------
def scarf(r,c,ra,w,cols,b='Chest',loops=2,rows=26,n=11,seed=1,sag=.016,folds=3,amp=.15,flat=.86,gap=.030,tilts=(.10,-.13,.07)):
    """шарф: loops витков вокруг шеи, нижний шире и ниже. ra — полуоси витка, w — толщина, cols — светлый, тёмный (в складках) и, если есть, цвет каймы"""
    rng=np.random.default_rng(seed);A=np.arange(rows)*2*np.pi/rows;q=np.arange(n)*2*np.pi/n;L,D=rgb(cols[0]),rgb(cols[1]);o=[]
    for l in range(loops):
        t=l/max(1,loops-1) if loops>1 else 0.;k=1-.13*t;y=(t-.5)*gap*(loops>1);ph=rng.uniform(0,6,4);tilt=tilts[l%len(tilts)];G=[];C=[];O=[]
        for a in A:
            e=V(np.cos(a),0,np.sin(a));p=V(*c)+V(np.cos(a)*ra[0]*k,y+tilt*np.cos(a)*ra[0]*.55-sag*max(0,np.sin(a))**2+.004*np.sin(3*a+ph[0]),np.sin(a)*ra[1]*k);W=w*(1-.10*t)*(1+.10*np.sin(2*a+ph[1])+.07*np.sin(5*a+ph[2]));g=[];h=[]
            for s in q:
                x=np.sin(folds*s+1.6*np.sin(a+ph[3])+2.2*a/(2*np.pi)*2*np.pi*(1 if l%2==0 else -1)/2*2);f=1+amp*x*(1-.55*max(0,-np.cos(s)));g.append(p+e*np.cos(s)*W*f+V(0,1,0)*np.sin(s)*W*flat*f)
                z=np.clip(.5+.5*x,0,1)**.8;h.append((D*(1-z)+L*z)*(.93+.13*np.sin(s)-.12*max(0,-np.cos(s))))
            G.append(g);C.append(h);O.append(p)
        o.append(web(r,G,C,b,O,rows=True))
    return o
def drape(r,c,ra,w,cols,b='Chest',loops=2,rows=38,n=26,seed=1,sag=.03,pleats=6,amp=.20,flat=.90,gap=.034,tilts=(.14,-.12,.10),slip=1.6):
    """шарф из мягкой ткани, как на портретах: вдоль витка бегут складки с узкими тёмными заломами, косо уходят под соседний виток и пропадают. Снаружи точек больше: внутри шеи складок не видно"""
    rng=np.random.default_rng(seed);A=np.arange(rows)*2*np.pi/rows;k_=int(n*.78);q=np.r_[np.linspace(-1.9,1.9,k_),np.linspace(1.9,2*np.pi-1.9,n-k_+2)[1:-1]];L,D=rgb(cols[0]),rgb(cols[1]);o=[]
    for l in range(loops):
        t=l/max(1,loops-1) if loops>1 else 0.;k=1-.13*t;y=(t-.5)*gap*(loops>1);ph=rng.uniform(0,6.28,8);tilt=tilts[l%len(tilts)];G=[];C=[];O=[];way=1 if l%2==0 else -1
        for a in A:
            e=V(np.cos(a),0,np.sin(a));p=V(*c)+V(np.cos(a)*ra[0]*k,y+tilt*np.cos(a)*ra[0]*.55-sag*max(0,np.sin(a))**2+.005*np.sin(3*a+ph[0]),np.sin(a)*ra[1]*k);W=w*(1-.08*t)*(1+.12*np.sin(2*a+ph[1])+.05*np.sin(5*a+ph[2]))
            f0=pleats*q*.5+way*slip*np.sin(a+ph[3])+.9*np.sin(2*a+ph[4]+q*.7)+.35*np.sin(5*a+ph[6]);rg=np.abs(np.sin(f0))**.62;on_=np.clip(.62+.55*np.sin(2*a+ph[5]+1.7*q)+.25*np.sin(3*a-2*q+ph[7]),.12,1)*np.clip(1.25+np.cos(q),0,1);f=1+amp*(rg-.62)*on_
            G.append([p+e*np.cos(s)*W*v+V(0,1,0)*np.sin(s)*W*flat*v for s,v in zip(q,f)]);z=np.clip(1-(1-rg**1.4)*on_*1.15,0,1);C.append([(D*(1-z_)+L*z_)*(.94+.12*np.sin(s)-.14*max(0,-np.cos(s))) for s,z_ in zip(q,z)]);O.append(p)
        o.append(web(r,G,C,b,O,rows=True))
    return o
def tail(T,path,w,cols,off=.012,h=.012,fringe=5,b=None,hem=None,rows=8):
    """конец шарфа лежит на груди: path — точки (u,t) на поверхности T, к концу шире, снизу бахрома"""
    P=np.array(path,float);x=np.linspace(0,1,len(P));u=np.linspace(0,1,rows);U=np.interp(u,x,P[:,0]);TT=np.interp(u,x,P[:,1]);C=T.at(U,TT,off);N=T.normal(U,TT);d=np.gradient(C,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];X=np.cross(N,d);X/=np.linalg.norm(X,axis=1)[:,None];L,D=rgb(cols[0]),rgb(cols[1]);H_=rgb(hem) if hem is not None else None
    pr=((-1.,-.9),(-.94,.55),(-.62,1.),(-.28,.45),(.06,1.05),(.40,.40),(.72,1.),(.95,.5),(1.,-.9));G=[];K=[];W=w*np.interp(u,(0,.12,.5,1),(.55,.72,.92,1.))
    for i in range(rows): G.append([C[i]+X[i]*W[i]*a+N[i]*h*z*(1-.25*u[i]) for a,z in pr]);z_=np.array([np.clip(z,0,1) for _,z in pr])[:,None];K.append((D*(1-z_)+L*z_)*(1.02-.10*u[i]) if H_ is None or u[i]<.80 else np.repeat(H_[None],len(pr),0)*(.8+.25*z_))
    m=web(T.H,G,K,T.w,cols=False,ref=C-N*.2);o=[m]
    for j in range(fringe):
        a=(j+.5)/fringe*2-1;p=C[-1]+X[-1]*w*a*.92+N[-1]*h*.35;e=d[-1];f=rod(T.H,[p-e*.006,p+e*w*.30,p+e*w*.62],[w*.62/fringe,w*.78/fringe,w*.16/fringe],cols[0] if hem is None else hem,'Chest',5,crease=80);f.w=T.w(f.v);o.append(f)
    return o
def knot(r,p,s,cols,b='Chest',d=(0,-1,.35)):
    """узел: перехват поперёк витка"""
    return sculpt(r,[ell(p,(s*1.0,s*.86,s*.80),cols[0],b,k=s*.25),ell(V(*p)+V(s*.55,s*.35,-s*.1),(s*.55,s*.5,s*.55),cols[0],b,k=s*.2),ell(V(*p)+V(-s*.6,-s*.25,-s*.1),(s*.5,s*.5,s*.5),cols[0],b,k=s*.2)],s*.22,110,crease=80,smooth=s*.10,jit=0.)
# ---------- мех ----------
def wisp(p,N,D,L,W,c,k,curl=.5,side=0.,thick=.62):
    """один клок: полная прядь, загнутая к телу. p корень, N наружу, D куда растёт. Одиннадцать точек, десять граней, только лицевая сторона"""
    D=D-N*(D@N)*.4;D/=np.linalg.norm(D);X=np.cross(N,D);X/=np.linalg.norm(X);U=np.cross(D,X);U=U*(1 if U@N>0 else -1);v=[];n=[];C=[]
    for u,w,h,g in((0.,1.05,-.10,k[0]),(.36,1.,.26,(k[0]+k[1])/2),(.72,.58,.28,(k[1]+k[2])/2)):
        o=p+D*L*u+U*L*(h*.42-curl*u*u*.30)+X*L*side*u*u
        for x,y in((-1,0.),(0.,1.),(1,0.)): v.append(o+X*W*w*x+U*W*w*y*thick);q=U*(.55+.45*y)+X*x*.80+D*(.05+.40*u);n.append(q/np.linalg.norm(q));C.append(c*g*(1.06 if y else .84))
    v.append(p+D*L+U*L*(.02-curl*.30)+X*L*side);q=U*.8+D*.6;n.append(q/np.linalg.norm(q));C.append(c*k[2]*1.05);f=[]
    for r_ in(0,1):
        for j in(0,1): a=r_*3+j;f+=[[a,a+1,a+4],[a,a+4,a+3]]
    f+=[[6,7,9],[7,8,9]];z=np.cross(v[1]-v[0],v[4]-v[0])@U
    if z<0: f=[t[::-1] for t in f]
    return v,f,n,C
def furs(r,c,ra,w,cols,b='Chest',L=.088,rows=(20,25,26,22),W=.25,seed=3,sag=.010,gap=0.,k=(.40,.86,1.18),down=.60,back=.020,dark=.42,curl=.85):
    """меховой воротник: валик и ряды клоков поверх него, от ворота вниз и наружу. ra — полуоси, w — толщина валика, cols — цвета вперемешку,
    gap — полуугол просвета спереди (градусы), down — насколько мех ложится вниз"""
    rng=np.random.default_rng(seed);g=np.radians(gap);C=[rgb(x) for x in cols];ctr=lambda a:V(*c)+V(np.cos(a)*ra[0],-sag*max(0,np.sin(a))**2*2+back*max(0,-np.sin(a)),np.sin(a)*ra[1]*(front if np.sin(a)>0 else 1.));K=20;n=8;q=np.arange(n)*2*np.pi/n;A=np.linspace(np.pi/2+g,np.pi/2+2*np.pi-g,K+(gap>0),endpoint=gap>0);G=[];O=[]
    for i,a in enumerate(A): e=V(np.cos(a),0,np.sin(a));p=ctr(a);z=w*(1 if gap==0 else np.interp(min(i,len(A)-1-i),(0,2),(.35,1.)));G.append([p+e*np.cos(s)*z+V(0,1,0)*np.sin(s)*z*.80 for s in q]);O.append(p)
    o=[web(r,G,np.mean(C,0)*dark,b,O,rows=gap==0)];vs=[];fs=[];ns=[];cc=[];z=0
    for k_,num in enumerate(rows):
        t=k_/max(1,len(rows)-1);s0=np.radians(-38+118*t)      # нижний ряд первым, верхний накрывает его корни
        for i in range(num):
            a=np.pi/2+g+(2*np.pi-2*g)*(i+.5+.5*(k_%2)*(gap==0)+rng.uniform(-.18,.18))/num;s=s0+rng.uniform(-.12,.12);e=V(np.cos(a),0,np.sin(a));Y=V(0,1,0);N=e*np.cos(s)+Y*np.sin(s);p=ctr(a)+e*np.cos(s)*w*.84+Y*np.sin(s)*w*.66;D=e*np.sin(s)-Y*np.cos(s);D=D-Y*down+np.cross(e,Y)*rng.normal()*.26
            l=L*(1.10-.22*t)*rng.uniform(.74,1.22);v,f,n_,h=wisp(p,N,D,l,l*W*rng.uniform(.9,1.15),C[int(rng.integers(len(C)))]*rng.uniform(.95,1.05),k,curl,rng.uniform(-.14,.14));vs+=v;fs+=[[x+z for x in q_] for q_ in f];ns+=[[n_[x] for x in q_] for q_ in f];cc+=[[h[x] for x in q_] for q_ in f];z+=len(v)
    cc=np.clip(np.array(cc),0,1);return o+[M(vs,fs,cc.mean(1),wrow(r,len(vs),b) if isinstance(b,str) else b(np.array(vs)),None,24,np.array(ns),cc)]
def ruff(r,c,ra,w,cols,b='Chest',L=.080,rows=(15,20,24,23,17,12),W=.0225,seed=3,sag=.012,back=.022,down=.25,tris=5000,open_=0.,lay=1.,tip=2.2,shape=(.80,1.,.94,.70,.40,.04),front=1.,bare=9.,least=.012):
    """пышный меховой воротник: светлый валик и вылепленные клочья внахлёст, каждый распадается на две или три пряди разной длины и торчит по-своему. Рисунок волосков и блеск кладёт skins.py, как на волосы.
    cols — наборы (корень, середина, конец), берутся вперемешку; down — насколько мех ложится вниз, open_ — насколько он расходится спереди; lay меньше единицы прижимает клочья к валику, tip — насколько врозь концы прядей; front меньше единицы прижимает перед к груди, а там, где синус угла больше bare, клочьев нет: под бородой их не видно"""
    from tress import Tress,comb,fine
    rng=np.random.default_rng(seed);Y=V(0,1,0);ctr=lambda a:V(*c)+V(np.cos(a)*ra[0],-sag*max(0,np.sin(a))**2*2+back*max(0,-np.sin(a)),np.sin(a)*ra[1]);K=22;q=np.arange(8)*np.pi/4;A=np.linspace(np.pi/2,np.pi/2+2*np.pi,K,endpoint=False)
    G=[[ctr(a)+V(np.cos(a),0,np.sin(a))*np.cos(s)*w*.92+Y*np.sin(s)*w*.86 for s in q] for a in A];core=web(r,G,np.mean([rgb(x[0]) for x in cols],0)*.80,b,[ctr(a) for a in A],rows=True);o=[]
    for k,num in enumerate(rows):
        t=k/max(1,len(rows)-1);s0=np.radians(-58+190*t)          # нижний ряд первым, верхние накрывают его корни и заворачивают к шее
        for i in range(num):
            a=np.pi/2+2*np.pi*(i+.5*(k%2)+rng.uniform(-.28,.28))/num;s=s0+rng.uniform(-.20,.20);e=V(np.cos(a),0,np.sin(a));
            if np.sin(a)>bare: rng.random(9);continue
            N=e*np.cos(s)+Y*np.sin(s);X=np.cross(e,Y);p=ctr(a)+e*np.cos(s)*w*.80+Y*np.sin(s)*w*.74
            D=unit(e*np.sin(s)-Y*np.cos(s)-Y*down*t+X*(rng.normal()*.42+open_*np.cos(a)*max(0,np.sin(a))));l=L*(1.10-.34*t)*rng.uniform(.70,1.25);h=l*rng.uniform(.30,.52)*lay;bend=X*rng.uniform(-.24,.24)*l
            z=cols[int(rng.integers(len(cols)))];o.append(Tress([p-N*.012-D*.010,p+D*l*.32+N*h*.62,p+D*l*.68+N*h*.95+bend*.5,p+D*l+N*h*rng.uniform(.75,1.35)+bend],W*rng.uniform(.86,1.18),z,t=.50,n=5,shape=shape,bone=b,out=p-N,seed=k*50+i))
    return [core,comb(r,fine(o,least,tip),tris,ring=0.)]
def pelt(r,c,ra,w,cols,b='Chest',L=.112,rows=10,num=28,W=.0112,seed=3,drop=.050,back=.035,slope=-.03,soft=.84,down=.25,lift=.36,swirl=.55,tip=1.,flat=.45):
    """пушистый воротник, как на портретах: толстый валик вокруг шеи, сзади и с боков выше, на груди мысом вниз. Мех бежит от шеи наружу и ложится вниз, каждый клок распадается на три пряди.
    Свет у клоков почти такой же, как у валика под ними, поэтому мех мягкий, а не чешуя из листьев. cols — наборы (корень, середина, конец)"""
    rng=np.random.default_rng(seed);Y=V(0,1,0);ctr=lambda a:V(*c)+V(np.cos(a)*ra[0],-drop*max(0,np.sin(a))**1.6+back*max(0,-np.sin(a))-slope*np.abs(np.cos(a))**3,np.sin(a)*ra[1]);K=30;q=np.arange(10)*np.pi/5;A=np.linspace(np.pi/2,np.pi/2+2*np.pi,K,endpoint=False)
    thick=lambda a:w*(1+.16*max(0,np.sin(a)));G=[[ctr(a)+(V(np.cos(a),0,np.sin(a))*np.cos(s)*.92+Y*np.sin(s)*.88)*thick(a) for s in q] for a in A];core=web(r,G,np.mean([rgb(x[0])*.6+rgb(x[1])*.4 for x in cols],0)*.86,b,[ctr(a) for a in A],rows=True)
    U=np.array([0,.34,.72,1.]);SH=np.array([.80,1.,.60,.03]);PR=((-1.,0.),(0.,flat),(1.,0.));wob=rng.uniform(0,6.28,3);vs=[];fs=[];ns=[];cc=[];z=0;F=[]
    for i in range(3):
        for j in range(3): a_,b_=i*3+j,i*3+(j+1)%3;F+=[[a_,b_,b_+3],[a_,b_+3,a_+3]]
    for k in range(rows):
        t=k/(rows-1);s0=np.radians(-66+214*t);n_=int(num*(1.14-.30*t))
        for i in range(n_):
            a=np.pi/2+2*np.pi*(i+.5*(k%2)+rng.uniform(-.3,.3))/n_;s=s0+rng.uniform(-.16,.16);e=V(np.cos(a),0,np.sin(a));N=e*np.cos(s)+Y*np.sin(s);X=np.cross(e,Y);h=thick(a);p=ctr(a)+e*np.cos(s)*h*.84+Y*np.sin(s)*h*.80
            sw=swirl*(np.sin(3*a+wob[0]+2.*t)+.7*np.sin(7*a+wob[1]-3*t))/1.3+rng.normal()*.20;D=unit(e*np.sin(s)-Y*np.cos(s)+N*lift*rng.uniform(.7,1.3)+X*sw-Y*down*(1-t));l0=L*(1.04-.16*t)*rng.uniform(.66,1.25);P3=cols[int(rng.integers(len(cols)))];tone=rng.uniform(.96,1.04)*(1+.09*np.sin(5*a+wob[2]+4*t)*np.sin(2*a+6*t+wob[0]))
            run=(D@(e*np.sin(s)-Y*np.cos(s)))/h          # клок ложится по валику: перегибается через верх и свисает
            over=lambda L_,x_:(lambda s_:ctr(a)+(e*np.cos(s_)*.92+Y*np.sin(s_)*.88)*h)(max(s-L_*run,min(s,-.95)))-p0_+X*x_
            p0_=ctr(a)+(e*np.cos(s)*.92+Y*np.sin(s)*.88)*h
            for j in(-1,0,1):
                d=unit(D+X*(j*.24*tip+rng.normal()*.05));l=l0*(1-.20*abs(j))*rng.uniform(.88,1.08);S_=unit(np.cross(d,N));bend=S_*rng.uniform(-.14,.14)*l+Y*-.05*l;o=p+S_*j*W*.75
                sd=d@X;up_=rng.uniform(.16,.46);M_=[o+over(l*q_,l*q_*sd) for q_ in(.34,.72,1.)];out_=[unit(m_-ctr(a)) for m_ in M_];C=np.array([o-N*.010-d*.012,M_[0]+out_[0]*l*.10,M_[1]+out_[1]*l*(.10+up_*.5)+bend*.5,M_[2]+out_[2]*l*up_+bend*1.2-Y*l*.06]);w_=W*rng.uniform(.88,1.14)
                for u,x,c_ in zip(U,SH,C):
                    col=rgb(P3[0])+(rgb(P3[1])-rgb(P3[0]))*min(1,u*2) if u<.5 else rgb(P3[1])+(rgb(P3[2])-rgb(P3[1]))*(u*2-1)
                    for px,py in PR: vs.append(c_+S_*px*x*w_+N*py*x*w_);ns.append(unit(unit(S_*px*.75+N*(.5+py)+d*.25*(u-.3))*(1-soft)+N*soft));cc.append(col*tone*(1.03 if py else .95))
                fs+=[[y+z for y in g] for g in F];z+=12
    vs=np.array(vs);fs=np.array(fs);ns=np.array(ns);cc=np.clip(np.array(cc),0,1);x=vs[fs];nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);ce=x.mean(1)-vs.reshape(-1,3,3).mean(1)[fs.min(1)//3];flip=(nn*ce).sum(1)<0;fs[flip]=fs[flip][:,::-1]
    return [core,M(vs,fs,cc[fs].mean(1),wrow(r,len(vs),b),None,80,ns[fs],cc[fs])]
def fluff(r,P,rs,cols,b,rows=9,num=9,L=.085,W=.46,seed=4,curl=.7,k=(.55,.95,1.14)):
    """пушистый хвост: ось P, толщина rs, cols от корня к концу. b(точки) даёт веса костей"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);rng=np.random.default_rng(seed);x=np.linspace(0,1,len(P));S=CubicSpline(x,P);C=np.array([rgb(c) for c in cols]);col=lambda u:np.array([np.interp(u,np.linspace(0,1,len(C)),C[:,i]) for i in range(3)]);R_=lambda u:np.interp(u,np.linspace(0,1,len(rs)),rs)
    u=np.linspace(0,1,9);q=np.arange(8)*np.pi/4;ax=lambda t:(lambda d:(lambda X:(d,X,np.cross(d,X)))(unit(np.cross(d,V(1,0,.01)))))(unit(S(t,1)));G=[];O=[];K=[]
    for t in u: d,X,Y=ax(t);p=S(t);O.append(p);G.append([p+(X*np.cos(a)+Y*np.sin(a))*R_(t)*(1 if 0<t<1 else .3) for a in q]);K.append([col(t)*.62]*8)
    o=[web(r,G,K,b,O)];vs=[];fs=[];ns=[];cc=[];z=0
    for j in range(rows):
        t=1.-(j+.4)/rows*.98
        for i in range(num):
            tt=np.clip(t+rng.uniform(-.03,.03),0,1);d,X,Y=ax(tt);a=(i+.5*(j%2)+rng.uniform(-.2,.2))/num*2*np.pi;N=X*np.cos(a)+Y*np.sin(a);p=S(tt)+N*R_(tt)*.86;l=L*rng.uniform(.85,1.15);v,f,n_,h=wisp(p,N,d+N*.42,l,l*W*rng.uniform(.9,1.1),col(min(1,tt+.05))*rng.uniform(.95,1.05),k,curl,rng.uniform(-.15,.15));vs+=v;fs+=[[y+z for y in g] for g in f];ns+=[[n_[y] for y in g] for g in f];cc+=[[h[y] for y in g] for g in f];z+=len(v)
    cc=np.clip(np.array(cc),0,1);vs=np.array(vs);return o+[M(vs,fs,cc.mean(1),b(vs),None,24,np.array(ns),cc)]
def leaflet(r,p,d,up,L,w,cols,b,bend=.18):
    """лист: выпуклые половинки, тёмная жилка посередине, загнутый кончик. Виден с обеих сторон"""
    d=unit(V(*d));N=V(*up);N=unit(N-d*(N@d));X=np.cross(N,d);A=[];K=[];a,c=rgb(cols[0]),rgb(cols[1])
    for u,q in((0,.10),(.22,.72),(.48,1.),(.76,.62),(1.,.03)): o=V(*p)+d*L*u-N*L*bend*u*u;A.append([o-X*w*q+N*w*.10*q,o-X*w*q*.45+N*w*.34*q,o,o+X*w*q*.45+N*w*.34*q,o+X*w*q+N*w*.10*q]);m=a+(c-a)*u;K.append([m*.94,m*1.08,m*.70,m*1.08,m*.94])
    m=web(r,A,K,b,cols=False)
    if m.nn.reshape(-1,3).mean(0)@N<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return M.join([m,M(m.v,m.f[:,::-1],m.fc*.8,m.w,m.em,m.cr,-m.nn[:,::-1],m.cc[:,::-1]*.8)])
def swirl(r,c,ra,h,cols,b='Head',seed=1,w=.034,n=5):
    """чалма: витки ткани накрест, каждый со складками, макушка прикрыта. ra — полуоси, h — высота"""
    o=[]
    for i in range(n):
        t=i/(n-1);k=1.-.52*t**2.0;o+=scarf(r,V(*c)+V(0,h*(.02+.80*t),0),(ra[0]*k,ra[1]*k),w*(1.10-.12*t),cols[i%len(cols)],b,1,rows=20,n=9,seed=seed+i,sag=0.,folds=2,amp=.13,flat=.95,tilts=((.16,-.20,.13,-.09,.05)[i%5],))
    top=cols[(n)%len(cols)];o.append(sculpt(r,[ell(V(*c)+V(0,h*.70,0),(ra[0]*.66,h*.42,ra[1]*.66),top[0],b,k=.02)],.014,140,crease=80,smooth=.006,jit=0.));return o
def ear(r,c,q,h,w,cols,b='Head',s=1,inner=.62):
    """ухо: выпуклая спинка, вогнутая серединка. q — поворот, cols — спинка, серединка, кончик"""
    U=np.array([0,.22,.46,.70,.88,1.]);P=np.array([.94,1.,.84,.54,.26,.02]);o=[];K=[rgb(x) for x in cols];X=np.linspace(-1,1,7)
    lean=lambda u:V(.16*w*u*u*s,h*u,-.25*w*np.sin(u*np.pi*.8));dark=smooth(.60,.74,U)
    B=[[q.apply(lean(u)+V(x*w*p,0,-w*.62*p*np.sqrt(max(0,1-x*x))-w*.05)) for x in X] for u,p in zip(U,P)]
    F=[[q.apply(lean(u)+V(x*w*p,0,w*.12*p-w*.34*p*(1-x*x))) for x in X] for u,p in zip(U,P)]
    cb=[[(K[0]*(1-d)+K[2]*d)*(1.06-.14*x*x) for x in X] for d in dark];cf=[[(K[0]*(1-d)+K[2]*d) if abs(x)>inner or u>.80 else K[1]*(.86+.22*abs(x)) for x in X] for u,d in zip(U,dark)]
    for G,C,sg in((B,cb,-1),(F,cf,1)):
        m=web(r,np.array(G)+V(*c),C,b,cols=False)
        if (m.nn.reshape(-1,3).mean(0)@q.apply(V(0,0,1)))*sg<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
        o.append(m)
    return o
def cowl(r,rim,pole,c,ra,col,lining,b='Head',n=26,rows=9,seed=1,amp=.0055,thick=.012,deep=.30):
    """капюшон: кромка по точкам rim (кольцо), сзади ткань сходится к pole, между ними облегает эллипсоид с центром c и полуосями ra. Складки, валик по краю, тёмная подкладка"""
    from scipy.interpolate import CubicSpline
    q=np.array(list(rim)+[rim[0]],float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];L/=L[-1];E=CubicSpline(L,q,bc_type='periodic')(np.arange(n)/n);c=V(*c);ra=V(*ra);pole=V(*pole);rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,3);th=np.arange(n)/n*2*np.pi
    def at(u,off=0.):
        o=[]
        for j in range(n):
            p=E[j]*(1-u)+pole*u;d=(p-c)/ra;l=np.linalg.norm(d);d/=max(l,1e-6);e=c+d*ra;k=np.clip(np.sin(np.pi*u),0,1)**.50;z=p*(1-k)+e*k;w=amp*np.sin(np.pi*u)**.6*(np.cos(5*th[j]+ph[0]+2.2*u)+.6*np.cos(9*th[j]+ph[1]-1.7*u));g=unit((z-c)/ra);o.append(z+g*(w+off))
        return np.array(o)
    A=rgb(col);U=np.linspace(0,1,rows)**1.10;G=[];C=[]
    for u in U:
        P=at(u);w=np.cos(5*th+ph[0]+2.2*u)+.6*np.cos(9*th+ph[1]-1.7*u);G.append(P);C.append([A*(1.02+.16*np.tanh(w[j]*1.4)*np.sin(np.pi*u)-.10*u+.10*np.clip((P[j,1]-c[1])/ra[1],-1,1)) for j in range(n)])
    o=[web(r,G,C,b,ref=[c]*rows)]
    out=[unit((E[j]-c)/ra) for j in range(n)];fw=unit(E.mean(0)-pole);ring=[];D=rgb(lining)
    for a in np.radians([-20,50,120,190,250]): ring.append(E-np.array(out)*thick*.5+np.array(out)*np.sin(a)*0+np.array([out[j]*np.cos(a)*thick*.62+fw*np.sin(a)*thick*.62 for j in range(n)]))
    o.append(web(r,ring,[[A*k]*n for k in(1.04,1.18,1.10,.90,.80)],b,ref=[E.mean(0)*0+c-fw*.4]*5));m=o[-1]
    w=m.v[m.f].mean(1);ce=E[np.linalg.norm(w[:,None]-E[None],axis=2).argmin(1)]-np.array(out)[np.linalg.norm(w[:,None]-E[None],axis=2).argmin(1)]*thick*.5
    if ((m.nn.mean(1))*(w-ce)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    I=[at(u,-thick*1.1) for u in(.0,deep*.5,deep,1.)];m=web(r,I,[[D*k]*n for k in(.95,.70,.45,.30)],b,ref=[c]*4);m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1];o.append(m)
    return o
# ---------- железо ----------
def lames(A,u0,u1,cols,trim,off=.014,flare=.016,half=104,n=12,band=.011):
    """пластины внахлёст поверх плеча, как черепица: у каждой отогнут нижний край, по нему кант. A — поверхность руки, cols сверху вниз"""
    k=len(cols);d=(u1-u0)/k;o=[];sm_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    for i,c in enumerate(cols):
        a=u0+d*i-d*.20;b=u0+d*(i+1);f=lambda U,T,a=a,b=b:off+flare*sm_(a,b,U)**1.4+.004*np.cos(np.radians(T));o.append(A.shell([a,a+(b-a)*.35,a+(b-a)*.70,b],n,c,f,lambda U,T,a=a,b=b:.74+.36*sm_(a,b,U),t0=-half,t1=half,rim=.007,crease=66))
        if trim is not None: o.append(A.band(b-band*.3,band,off+flare+.005,trim,n,-half,half))
    return o
def pauldron(H,s,sd,c,h,col,trim,tilt=24,low=(),rivets=5,ridge=.10,n=16,rim=True,fem=False,ak=1.,u=(.170,.300),off=.014,ltrim=None):
    """наплечник: купол с валиком и заклёпками на Shoulder, под ним пластины low на UpperArm. c, h — место и полуразмеры купола, u — откуда докуда по руке идут пластины"""
    from hero_defs import E;import body
    return (lames(body.arm(H,sd,fem,ak),u[0],u[1],list(low),ltrim if ltrim is not None else trim,off) if len(low) else [])+spaulder(H,(s*c[0],c[1],c[2]),h,col,trim,'Shoulder'+sd,E(0,0,-s*tilt),rivets,ridge,n,rim)
def scales(T,rows,h,w,cols,off=.026,lift=.012,seed=1,edge=1.28,sharp=False):
    """чешуя: rows — [(высота, [углы])], верхний ряд накрывает нижний. h и w — полувысота и полуширина чешуйки. Снизу она круглая и приподнята"""
    out=[(-.86,.62),(-1.,.05),(-.90,-.42),(-.55,-.82),(0,-1.),(.55,-.82),(.90,-.42),(1.,.05),(.86,.62)];rng=np.random.default_rng(seed);o=[];m=len(out)
    if sharp: out=[(-.80,.70),(-1.,.28),(-.97,-.14),(-.66,-.62),(0,-1.16),(.66,-.62),(.97,-.14),(1.,.28),(.80,.70)]      # щиток с остриём, как на портрете Булата
    for j,(u,ts) in enumerate(rows):
        for i,t in enumerate(ts):
            c,x,y,z=T.frame(u,t,off);g=1+rng.uniform(-.05,.05);col=rgb(cols[(i+2*j)%len(cols)])*g;v=[];N=[];C=[]
            if sharp:       # щитки Булата: плоские, с узкой светлой кромкой, под ней тень от соседа
                for q,ups,dz,s in((1.,0.,.35,.50),(.955,.02,.92,1.26),(.84,.05,1.02,1.06)):
                    for a,b_ in out: low_=np.clip(.25-b_,0,1);v.append(c+x*a*w*q+y*(b_*h*q+ups*h)+z*(lift*dz*(1-.55*max(0,b_))));N.append(z*(.8 if q==1. else 1.5)+x*a*.34+y*b_*.30);C.append(np.clip(col*(s if q<.9 or q==1. else 1+(s-1)*low_)*(1.04-.20*max(0,b_)),0,1))
            else:
              for q,ups,dz,s in((1.,0.,0.,.62),(.80,.06,1.,1.04)):
                for a,b_ in out: v.append(c+x*a*w*q+y*(b_*h*q+ups*h)+z*(lift*(dz*(1-.45*max(0,b_)) if dz else -.35*(b_>0))));N.append(z*(.55 if q==1. else 1.2)+x*a*.62+y*b_*.55);C.append(col*(s*(edge if q<1 and b_<-.3 else 1.)))
            v.append(c+y*h*.12+z*lift*(1.12 if sharp else 1.35));N.append(z+y*.10);C.append(col*(.94 if sharp else 1.02));f=[]
            R_=3 if sharp else 2;e_=(R_-1)*m
            for a in range(m-1): f+=[x_ for r_ in range(R_-1) for x_ in([r_*m+a,r_*m+a+1,r_*m+m+a+1],[r_*m+a,r_*m+m+a+1,r_*m+m+a])]+[[e_+a,e_+a+1,e_+m]]
            f.append([e_+m-1,e_,e_+m]);f=np.array(f);v=np.array(v);N=np.array(N);N/=np.linalg.norm(N,axis=1)[:,None];C=np.clip(np.array(C),0,1)
            if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@z).sum()<0: f=f[:,::-1]
            o.append(T.put(M(v,f,C[f].mean(1),np.zeros((len(v),1)),None,60,N[f],C[f])))
    return o
# ---------- кисть ----------
def grip(H,sd,skin,k=1.,glove=False,nails=None):
    """кисть, сжатая вокруг рукояти, вылепленная целиком: пястье, четыре пальца с суставами, большой палец поверх. Те же места, что у прежнего fist"""
    s=1 if sd=='.L' else -1;b='Wrist'+sd;C=V(.655,1.415,.045);q=lambda p:((V(*p)-C)*k+C)*[s,1,1];r0=(.0160 if glove else .0148)*k;ps=[]
    B=lambda p,h,kk,rot=None:ps.append(ell(q(p),V(*h)*k,skin,b,rot,k=kk*k))
    ps.append(cone(q((.556,1.432,.037)),q((.600,1.433,.041)),.0265*k,.0290*k,skin,b,k=.012*k));B((.632,1.430,.045),(.050,.0250,.042),.014);B((.668,1.427,.046),(.030,.0220,.046),.012)
    P=((.596,1.422,.058),(.630,1.406,.086));ps.append(cone(q(P[0]),q(P[1]),1.55*r0,1.30*r0,skin,b,k=.012*k));o=[sculpt(H,ps,.0070*k,230,crease=80,smooth=.004,jit=0.)]
    B2=lambda P,rr,n=7,t=8:(lambda c,R_:rod(H,[c[0]]+list(c[1:-1])+[c[-1],c[-1]+unit(c[-1]-c[-2])*R_[-1]*.62],np.r_[R_,R_[-1]*.45],skin,b,n,crease=88))(curve_([q(p) for p in P],t),np.interp(np.linspace(0,1,t),np.linspace(0,1,len(rr)),rr)*r0)
    for i in range(4):
        z=.0835-.0252*i;d=(.0,.004,.002,-.006)[i];g=.92 if i==3 else 1.
        m=B2([(.668+d,1.4345,z),(.702+d,1.4385,z),(.7285+d,1.4330,z),(.7375+d,1.4110,z),(.7345+d,1.3880,z),(.712+d,1.3745,z),(.684+d,1.3795,z)],np.array([.86,1.22,1.08,1.02,1.07,.98,.90])*g,t=9);o.append(m)
    o.append(B2([(.618,1.412,.078),(.644,1.396,.097),(.664,1.385,.101),(.688,1.374,.091),(.702,1.370,.076)],np.array([1.42,1.26,1.12,1.18,.95])))
    lump=rod(H,[q(p) for p in((.700,1.406,.098),(.702,1.406,.080),(.702,1.406,.022),(.699,1.404,.002))],np.array([.012,.026,.026,.012])*k,tint(skin,.70),b,7,crease=80);o.append(lump);m=M.join(o)
    # между пальцами темнее, у костяшек теплее: иначе светлая кисть сливается в одно пятно
    x=m.v*[s,1,1];zz=(x[:,2]-C[2])/k+C[2];gap=np.abs(((zz-.0835)/.0252+.5)%1-.5)*2;fg=np.clip((x[:,0]-.690)/.02,0,1);sh=1-.20*fg*np.clip((gap-.55)/.45,0,1);c=rgb(skin);m.cc=np.where((np.abs(m.fc-c).max(1)<.02)[:,None,None],np.clip(c*sh[m.f][:,:,None],0,1),m.fc[:,None,:]);return m
