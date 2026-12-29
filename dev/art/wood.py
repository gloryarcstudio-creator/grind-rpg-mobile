"""Старое дерево вблизи: ствол в глубокой коре, корни, сломы, лианы. Отсюда берут берлога, сухие, горелые и ободранные деревья, терновник."""
from props import *
def mix3(a,b,t): return hexc(a)*(1-t)+hexc(b)*t
def smooth(P,sub=2):
    """кривая Катмулла и Рома через точки: на каждый отрезок sub шагов"""
    P=np.asarray(P,float)
    if sub<2: return P
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(sub): t=j/sub;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def frames(X):
    """стороны колец вдоль кривой без перекрутов"""
    T=np.gradient(X,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=np.cross(T[0],V(.31,.2,.93));u/=np.linalg.norm(u);U=[u]
    for t in T[1:]: u=U[-1]-t*(U[-1]@t);U.append(u/(np.linalg.norm(u)+1e-9))
    U=np.array(U);return T,U,np.cross(T,U)
BARKS=dict(fir=(0x2E2019,0x6E4C36,0xA07850),dead=(0x2C2725,0x625850,0x94887A),char=(0x141114,0x3A3238,0x6A5E62),oak=(0x33251C,0x6A5240,0x957A5C),vine=(0x3A2C22,0x6E5842,0x9A8060))
PALEW=(0xE0B47C,0xB98850)
class Bole:
    """ствол: гребни коры через один, между ними тёмные борозды; top: cut спил, broken слом щепой, point сходит на нет"""
    def __init__(s,rng,pts,rs,wood='fir',n=12,ridge=.20,twist=.4,sub=2,top='point',base=None,knots=0,crease=24,grain=.10):
        pts=np.asarray(pts,float);X=smooth(pts,sub);K=len(X);u=np.linspace(0,1,K);r=np.interp(np.linspace(0,len(pts)-1,K),np.arange(len(pts)),rs);T,U,W=frames(X);C=[hexc(c) for c in BARKS[wood]]
        g=np.where(np.arange(n)%2,1-ridge*(.55+.8*rng.random(n)),1+.07*rng.random(n));tone=.88+.24*rng.random(n);G=g*(1+(rng.random((K,n))-.5)*.09)
        for _ in range(knots): i,k=rng.integers(1,K-1),2*rng.integers(0,n//2);G[i,k]*=1.28;G[i,(k+1)%n]*=1.12
        A=np.arange(n)*2*np.pi/n+twist*u[:,None];R_=X[:,None]+(r[:,None]*G)[:,:,None]*(np.cos(A)[:,:,None]*U[:,None]+np.sin(A)[:,:,None]*W[:,None])
        if top=='broken': R_[-1]+=T[-1]*(np.where(np.arange(n)%2,rng.uniform(-.2,.15,n),rng.uniform(.35,1.7,n))*r[-1])[:,None]
        s.R=R_;s.X=X;s.T=T;s.U=U;s.W=W;s.r=r;s.n=n;s.G=G;s.A=A
        d=np.clip((G-(1-ridge))/ridge,0,1);c=np.where(d[...,None]<.6,C[0]+(C[1]-C[0])*(d/.6)[...,None],C[1]+(C[2]-C[1])*((d-.6)/.4)[...,None])*tone[None,:,None]*(1+(rng.random((K,n))-.5)*2*grain)[...,None]
        v=R_.reshape(-1,3);vc=c.reshape(-1,3);f=[]
        for i in range(K-1):
            for k in range(n): a=i*n+k;b=i*n+(k+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]]
        f=np.array(f);v=list(v);vc=list(vc);f=list(f);cr=[crease]*len(f);last=(K-1)*n
        def capring(q,col): o=len(v);v.extend(q);vc.extend(col);return o
        p0,p1=(hexc(x) for x in PALEW);dark=wood in('char',);p0,p1=(p0*.32,p1*.24) if dark else (p0,p1)
        if top=='broken':
            q=X[-1]+(R_[-1]-X[-1])*.62-T[-1]*r[-1]*(.15+.5*rng.random(n))[:,None];o=capring(R_[-1],[p0*(.9+.2*rng.random()) for _ in range(n)]);o2=capring(q,[p1*(.85+.3*rng.random()) for _ in range(n)]);m=capring([X[-1]-T[-1]*r[-1]*.55],[p1*.6])
            for k in range(n): a,b=o+k,o+(k+1)%n;f+=[[a,b,b+n],[a,b+n,a+n],[o2+k,o2+(k+1)%n,m]];cr+=[14]*3
        elif top=='cut':
            c0=X[-1]+T[-1]*.01;L=[capring(X[-1]+(R_[-1]-X[-1])*.93+T[-1]*.012,[C[2]]*n)]+[capring(c0+(R_[-1]-X[-1])*z+T[-1]*.006*j,[col]*n) for j,(z,col) in enumerate(((.86,p0),(.62,p1),(.56,p0),(.32,p1),(.26,p0)))];m=capring([c0+T[-1]*.03],[p1])
            for a0,b0 in zip([last]+L[:-1],L):
                for k in range(n): a,b=a0+k,a0+(k+1)%n;c_,d_=b0+k,b0+(k+1)%n;f+=[[a,b,d_],[a,d_,c_]];cr+=[8]*2
            for k in range(n): f.append([L[-1]+k,L[-1]+(k+1)%n,m]);cr.append(8)
        else:
            m=capring([X[-1]+T[-1]*r[-1]*.8],[C[1]])
            for k in range(n): f.append([last+k,last+(k+1)%n,m]);cr.append(crease)
        if base=='cut':
            o=capring(R_[0],[p0]*n);m=capring([X[0]],[p1])
            for k in range(n): f.append([o+(k+1)%n,o+k,m]);cr.append(8)
        f=np.array(f);v=np.array(v);vc=np.clip(np.array(vc),0,1);s.m=M(v,f,vc[f].mean(1),wrow(RG,len(v),B),None,np.array(cr,float),None,vc[f])
    def at(s,u,a,out=1.):
        """точка на коре: u вдоль, a вокруг"""
        i=u*(len(s.X)-1);j=min(int(i),len(s.X)-2);t=i-j;c=s.X[j]*(1-t)+s.X[j+1]*t;U=s.U[j]*(1-t)+s.U[j+1]*t;W=s.W[j]*(1-t)+s.W[j+1]*t;d=np.cos(a)*U+np.sin(a)*W;return c+d*(s.r[j]*(1-t)+s.r[j+1]*t)*out,d
    def crack(s,k,i0,i1,col,w=.16,out=1.06,em=1.):
        """светящаяся щель на дне борозды k (нечётная) от кольца i0 до i1"""
        k|=1;L=[];n=s.n
        for i in range(i0,i1+1): z=min(1,(i-i0)/1.,(i1-i)/1.) if i1>i0+1 else 1;q=s.X[i]+(s.R[i,k%n]-s.X[i])*out;e=(s.R[i,(k+1)%n]-s.R[i,(k-1)%n])*w*z;L.append((q-e,q+e))
        v=np.array([p for q in L for p in q]);f=np.array([t for i in range(len(L)-1) for t in([2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2])]);return M(v,f,np.tile(hexc(col),(len(f),1)),wrow(RG,len(v),B),np.full(len(f),float(em)),30)
def roots(rng,n,r,L,wood,y=.34,k=8,c=(0,0),a0=0.,sink=-.07,ridge=.16,sub=2):
    """корни расходятся от ствола и уходят в землю, крупные раздваиваются"""
    o=[]
    for i in range(n):
        a=a0+i*2*np.pi/n+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));e=V(-d[2],0,d[0])*rng.uniform(-.35,.35);l=L*rng.uniform(.75,1.2);w=r*rng.uniform(.46,.66);O=V(c[0],0,c[1])
        P=[O+d*r*.55+V(0,y*1.15,0),O+d*r*1.15+V(0,y*.52,0),O+d*(r+l*.45)+e*l*.35+V(0,w*.42,0),O+d*(r+l)+e*l*1.+V(0,sink,0)];o.append(Bole(rng,P,[w*1.05,w*.95,w*.62,w*.14],wood,k,ridge,.3,sub).m)
        if i%2==0: q=P[2];h=d+V(-d[2],0,d[0])*(.9 if rng.random()<.5 else -.9);h/=np.linalg.norm(h);o.append(Bole(rng,[q-h*w*.2,q+h*l*.24+V(0,-.01,0),q+h*l*.5+V(0,sink-w*.4,0)],[w*.5,w*.36,w*.08],wood,6 if sub>1 else 4,ridge,.3,1).m)
    return o
def crooked(rng,q,d,L,w,wood,dep,o,tips,spread=.62,kids=(5,3,2),up=.12,sides=(12,8,5),curl=.30,top='point'):
    """корявый сук: колена, от каждого колена ветвь поменьше"""
    n=(5,4,3)[2-dep] if dep<3 else 5;P=[q];dd=d/np.linalg.norm(d)
    for j in range(n): dd=dd+rng.normal(size=3)*(curl*.55 if dep==2 else curl)+V(0,up+(.10 if dep<2 else 0),0);dd[1]=max(dd[1],.05 if dep<2 and dep else -.2);dd/=np.linalg.norm(dd);P.append(P[-1]+dd*L/n*(1.15 if j%2 else .85))
    rs=np.array([w*(1-(.55 if dep==2 else .78)*j/n) for j in range(n+1)]);rs[1:-1]*=1+.13*np.array([(-1)**j for j in range(n-1)])
    b=Bole(rng,P,rs,wood,sides[2-dep],.20 if dep else .14,.5,2 if dep==2 else 1,top if dep==2 else 'point',knots=(3 if dep==2 else 0));o.append(b.m);tips.append((P[-1],dep,dd));first=b
    if dep:
        K=kids[2-dep]
        for k in range(K):
            j=max(1,n-k*(n-1)//max(1,K) - (1 if dep<2 else 0));a=k*2.4+rng.uniform(-.5,.5);h=V(np.cos(a),0,np.sin(a));z=P[min(j,n)]-P[min(j,n)-1];z/=np.linalg.norm(z);crooked(rng,P[min(j,n)]-z*w*.1,z*.45+h*spread*1.3+V(0,rng.uniform(-.05,.35),0),L*rng.uniform(.42,.62),rs[min(j,n)]*(.72 if dep==2 else .62),wood,dep-1,o,tips,spread,kids,up,sides,curl)
    return first
def tufts_(s,rng,P,h=.30,cols=(0x66883A,0x7A9A42,0x587A36,0x8AA64C),k=5,w=.030):
    """пучки травы: P — места (точка, наклон), в каждом k травинок веером"""
    for p,nn in P:
        for j in range(k): a=rng.uniform(0,6.28);d=V(np.cos(a),0,np.sin(a))*rng.uniform(.15,.75)+nn;s.leaf(p+V(np.cos(a),0,np.sin(a))*.02,d,V(np.cos(a+1.6),.2,np.sin(a+1.6)),h*rng.uniform(.6,1.25),w*rng.uniform(.8,1.3),hx(cols[int(rng.integers(len(cols)))],rng.uniform(.8,1.1)),nn*.7+V(0,.5,0),.55,.2,1.25)
