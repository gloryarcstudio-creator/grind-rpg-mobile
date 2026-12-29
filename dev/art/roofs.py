"""Кровли и полотно: солома, черепица, сланец, снег, ткань. Скат задаётся функцией P(u,v): u вдоль конька 0..1, v от конька 0 до свеса 1.
Цвет и свет лежат по углам треугольников, поэтому край каждой плашки светлый, а под соседней темно, и текстуры не нужны."""
from sculpt import *
from fur import hue,unit,WARM,COOL,EVEN
RG=B=None
def bind(rig,bone):
    global RG,B;RG=rig;B=bone
def plane(a,b,c,d,bend=0.,sag=0.):
    """скат по четырём углам: a, b конёк, c под b, d под a. bend прогибает к коньку, sag проседает посередине"""
    a,b,c,d=(V(*q) for q in(a,b,c,d));n=unit(np.cross(d-a,b-a));n=n if n[1]>0 else -n
    return lambda u,v:(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v-n*(bend*np.sin(np.pi*v)+sag*np.sin(np.pi*u)*np.sin(np.pi*min(1,v*.9+.05)))
def frame_(P,u,v,e=.02):
    """нормаль вверх и направление стока"""
    u0,u1,v0,v1=max(0,u-e),min(1,u+e),max(0,v-e),min(1,v+e);x=P(u1,v)-P(u0,v);d=P(u,v1)-P(u,v0);n=unit(np.cross(d,x));n=n if n[1]>0 else -n;return n,unit(d),unit(x)
class Q:
    """накопитель лоскутов с цветом и нормалью в каждом углу"""
    def __init__(s): s.v=[];s.f=[];s.n=[];s.c=[]
    def poly(s,v,n,c,t,up=None):
        o=len(s.v);s.v+=list(v);n=[n]*len(v) if np.ndim(n)==1 else n
        for q in t:
            if up is not None and np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@up<0: q=q[::-1]
            s.f.append([o+a for a in q]);s.n.append([n[a] for a in q]);s.c.append([c[a] for a in q])
    def mesh(s): c=np.array(s.c);return M(np.array(s.v),s.f,c.mean(1),wrow(RG,len(s.v),B),None,24,np.array(s.n),c)
def deck(P,col,nu=2,nv=3,th=.05,drop=.02):
    """тёмная подложка ската с торцами, чтобы в щели не светило небо"""
    v=[];g=[[P(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)];n=frame_(P,.5,.5)[0]
    for sh in(drop,drop+th): v+=[p-n*sh for r in g for p in r]
    k=(nu+1)*(nv+1);w=nv+1;f=[];c=[]
    for i in range(nu):
        for j in range(nv): a=i*w+j;f+=[[a,a+1,a+w+1],[a,a+w+1,a+w]]
    f=np.array(f);v=np.array(v);u=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@n;f=np.where(u[:,None]<0,f[:,::-1],f);F=[f,f[:,::-1]+k];rim=[i*w for i in range(nu+1)]+[nu*w+j for j in range(1,w)]+[i*w+nv for i in range(nu-1,-1,-1)]+[j for j in range(nv-1,0,-1)]
    E=[];m=v[:k].mean(0)
    for a,b in zip(rim,rim[1:]+rim[:1]):
        for t in([a,b,b+k],[a,b+k,a+k]): x=np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]]);E.append(t if x@(v[a]+v[b]-2*m)>0 else t[::-1])
    F=np.vstack(F+[np.array(E)]);h=hexc(col);return M(v,F,np.vstack([np.tile(h,(len(f),1)),np.tile(h*.55,(len(f),1)),np.tile(h*.8,(len(E),1))]),wrow(RG,2*k,B),None,20)
def thatch(rng,P,rows,per,pal,L=.62,W=.040,tone=WARM,lift=.03,eave=1.12,k=(.40,.92,1.08),moss=None,mess=.045,var=.07):
    """солома: ряды прядей внахлёст, у конька короче, свес лохматый. per — прядей в ряду"""
    o=Q()
    for r in range(rows,-1,-1):
        v0=min(1,(r+.15)/rows)
        for i in range(per):
            u=np.clip((i+.5*(r%2)+rng.uniform(.1,.9))/per,.004,.996);v=np.clip(v0-rng.uniform(0,.6)/rows,0,1);n,d,x=frame_(P,u,v);p=P(u,v);l=L*rng.uniform(.8,1.2)*(eave if r>=rows-1 else 1);w=W*rng.uniform(.75,1.35);y=rng.normal()*mess
            d=unit(d+x*y);e=unit(d+n*lift*rng.uniform(.4,1.8)-(V(0,.35,0) if r==rows else 0));c=np.array(hexc(pal[int(rng.integers(len(pal)))]))*rng.uniform(1-var,1+var)
            if moss is not None and rng.random()<moss[1]: c=hexc(moss[0])*rng.uniform(.8,1.15)
            a=p+n*(.010+.012*rng.random())-d*l*.12;m=a+e*l;z=rng.uniform(-.35,.35)*w*2;N=[n,n,unit(n+x*.16+d*.12),unit(n-x*.16+d*.12)]
            o.poly([a-x*w*.7,a+x*w*.7,m+x*w+e*z,m-x*w-e*z],N,[hue(c,k[0],tone)]*2+[hue(c,k[2],tone),hue(c,k[2]*.90,tone)],[[0,1,2],[0,2,3]],n)
    return o.mesh()
def tiles(rng,P,rows,cols,pal,shape='round',lap=1.45,th=.035,lift=.05,tone=WARM,jx=.0,k=(.55,1.,1.14),odd=None,gap=.94,skew=1.5):
    """плашки рядами внахлёст: round — черепица языком, point — остриём, slab — сланец с обитыми углами. odd — (цвет, доля) редких плашек"""
    o=Q();E={'round':((-1,.62),(-.72,.90),(0,1.02),(.72,.90),(1,.62)),'point':((-1,.66),(0,1.06),(1,.66)),'slab':((-1,.97),(1,.97)),'shake':((-1,.98),(1,.98))}[shape]
    for r in range(rows-1,-1,-1):
        for i in range(cols+(r%2)):
            l,h=max(0,(i-.5*(r%2))/cols),min(1,(i+1-.5*(r%2))/cols)
            if h-l<.25/cols: continue
            u=(l+h)/2;v0=r/rows;n,d,x=frame_(P,u,min(.98,v0+.5/rows));a=P(u,v0);len_=np.linalg.norm(P(u,min(1,v0+1/rows))-a)*lap;w=np.linalg.norm(P(h,v0)-P(l,v0))/2*gap;y=np.radians(rng.uniform(-skew,skew));d=unit(d+x*np.tan(y));x=unit(np.cross(n,d))*(1 if np.cross(n,d)@x>0 else -1)
            e=unit(d+n*lift*rng.uniform(.7,1.5));q=unit(np.cross(e,x));q=q if q@n>0 else -q;a=a+n*(.012+.006*(i%2))+d*rng.uniform(-.02,.02)*len_;c=hexc(pal[int(rng.integers(len(pal)))])*rng.uniform(.86,1.12)
            if odd is not None and rng.random()<odd[1]: c=hexc(odd[0])*rng.uniform(.85,1.12)
            z=[s+(0 if shape in('round','point') else rng.uniform(-.07,.05)) for _,s in E];low=[a+x*w*b+e*len_*s for (b,_),s in zip(E,z)];v=[a-x*w,a+x*w]+low[::-1];N=[q]*2+[unit(q+x*b*.22+e*.12) for b,_ in E][::-1]
            C=[hue(c,k[0],tone)]*2+[hue(c,k[2] if s>.8 else k[1],tone) for _,s in E][::-1];o.poly(v,N,C,[[0,j,j+1] for j in range(1,len(v)-1)],n)
            dn=hue(c,.62,tone)       # торец плашки
            for b,t in zip(low,low[1:]): f=unit(np.cross(t-b,n));f=f if f@d>0 else -f;o.poly([b,t,t-q*th,b-q*th],f,[dn]*2+[dn*.8]*2,[[0,1,2],[0,2,3]],f)
    return o.mesh()
def snow(rng,P,nu,nv,th=.13,col=0xCFDDEE,deep=0x9CBADF,lip=.10,bare=0.,seed=0):
    """снежная шапка: мягкие наплывы, в ложбинах голубая тень, край свисает и загибается"""
    ph=rng.random(6)*6.28;H=lambda u,v:th*(.80+.15*np.sin(u*9+ph[0]+v*2)+.11*np.sin(v*7+ph[1]+u*3)+.06*np.sin(u*17+ph[2])*np.sin(v*11+ph[3]));g=[]
    for i in range(nu+1):
        u=i/nu;edge=1+lip*(.5+.5*np.sin(u*9+ph[4])+.30*np.sin(u*19+ph[5]))-bare
        r=[]
        for j in range(nv+1): v=j/nv*edge;n,d,_=frame_(P,u,min(.98,v));p=P(u,min(1,v))+(d*(v-1)*np.linalg.norm(P(u,1)-P(u,0)) if v>1 else 0);s=np.sin(np.pi*min(1,u*7,(1-u)*7)/2)**.6;r.append(p+n*(.045+max(.02,H(u,v))*(.30+.70*s)))
        n,d,_=frame_(P,u,.98);p=r[-1];r+=[p+d*.03-n*th*.45-V(0,.02,0),p-d*.03-n*th*1.1-V(0,.03,0)];g.append(r)
    w=nv+3;v=np.array(g).reshape(-1,3);f=[]
    for i in range(nu):
        for j in range(w-1): a=i*w+j;f+=[[a,a+1,a+w+1],[a,a+w+1,a+w]]
    f=np.array(f);nm=frame_(P,.5,.5)[0];x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@nm;f=f[:,::-1] if np.median(x)<0 else f
    h=np.array([[H(i/nu,min(1,j/nv)) if j<=nv else th*(.35,.12)[j-nv-1] for j in range(w)] for i in range(nu+1)]).reshape(-1);t=np.clip((h/th-.42)/.62,0,1)[:,None];C=hexc(deep)*(1-t)+hexc(col)*t;m=M(v,f,C[f].mean(1),wrow(RG,len(v),B),None,75,None,C[f]);return m
def cloth(P,nu,nv,col,back=.5,tone=WARM,th=.018,fold=None,crease=60,shade=None,out=None):
    """полотно с двух сторон: col(u,v) — цвет клетки, fold(u,v) — складка вдоль нормали, shade(u,v) — подкраска углов"""
    g=[]
    for i in range(nu+1):
        for j in range(nv+1): u,v=i/nu,j/nv;p=P(u,v);p=p+(unit(out(p)) if out else frame_(P,u,v)[0])*fold(u,v) if fold else p;g.append(p)
    v=np.array(g);w=nv+1;f=[];c=[];up0=None if out else frame_(P,.5,.5)[0]
    for i in range(nu):
        for j in range(nv):
            a=i*w+j;up=unit(out((v[a]+v[a+w+1])/2)) if out else up0;h=hexc(col((i+.5)/nu,(j+.5)/nv));q=[a,a+1,a+w+1,a+w];s=[(1. if shade is None else shade(x//w/nu,x%w/nv)) for x in q];cc=[hue(h,z,tone) for z in s];t=[[0,1,2],[0,2,3]]
            n=np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]]);t=[z[::-1] for z in t] if n@up<0 else t;f+=[[q[z] for z in y] for y in t];c+=[[cc[z] for z in y] for y in t]
    f=np.array(f);c=np.array(c);k=len(v);N=corner_normals(v,f,np.full(len(f),float(crease)));n=np.zeros_like(v)
    for j in range(3): np.add.at(n,f[:,j],N[:,j])
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);return M(np.vstack([v,v-n*th]),np.vstack([f,f[:,::-1]+k]),np.vstack([c.mean(1),c.mean(1)*back]),wrow(RG,2*k,B),None,crease,None,np.concatenate([c,c[:,::-1]*back]))
def fringe(P,n,col,drop=.20,at=1.,trim=None,sway=.0,tone=WARM,steps=3):
    """фестоны по краю полотна: n язычков полукругом, trim — кайма"""
    o=Q()
    for i in range(n):
        a,b=P(i/n,at),P((i+1)/n,at);h=hexc(col(i));m=(a+b)/2;x=b-a;t=np.linspace(0,np.pi,steps+3)[1:-1];out=unit(V(m[0],0,m[2])) if abs(m[0])+abs(m[2])>1e-6 else V(0,0,1);f=np.cross(x,V(0,1,0));f=unit(f) if np.linalg.norm(f)>1e-6 else out;f=f if f@out>0 else -f
        e=[m-x*.5*np.cos(q)-V(0,drop*np.sin(q)**.7,0)+f*.02*np.sin(q) for q in t];v=[a]+e+[b];tc=hexc(trim) if trim is not None else h*.86;C=[hue(h,.80,tone)]+[tc]*len(e)+[hue(h,.80,tone)];T=[[0,j,j+1] for j in range(1,len(v)-1)];o.poly(v,f,C,T,f);o.poly([p-f*.012 for p in v],-f,[c*.6 for c in C],T,-f)
    return o.mesh()
def bundle(rng,a,b,ra,rb,n,pal,L=.40,W=.035,tone=WARM,rows=3,flare=.12,k=(.55,1.,1.18)):
    """сноп или стожок: пряди вокруг оси от a к b, растут вниз"""
    o=Q();a,b=V(*a),V(*b);y=unit(a-b);x=unit(np.cross(y,V(.31,.2,.93)));z=np.cross(y,x)
    for r in range(rows,-1,-1):
        t=r/rows;R=ra*(1-t)+rb*t if np.ndim(ra)==0 else np.interp(t,np.linspace(0,1,len(ra)),ra);m=max(6,int(n*max(.25,R/max(np.max(ra),np.max(rb)))))
        for i in range(m):
            q=(i+rng.uniform(.1,.9)+.5*(r%2))/m*6.283;d=x*np.cos(q)+z*np.sin(q);t2=np.clip(t-rng.uniform(0,.5)/rows,0,1);R2=np.interp(t2,np.linspace(0,1,len(ra)),ra) if np.ndim(ra) else ra*(1-t2)+rb*t2;p=a*(1-t2)+b*t2+d*R2
            t3=min(1,t2+.08);R3=np.interp(t3,np.linspace(0,1,len(ra)),ra) if np.ndim(ra) else ra*(1-t3)+rb*t3;dn=unit((b-a)*(t3-t2)+d*(R3-R2)) if t3>t2 else unit(b-a);s=unit(np.cross(d,dn));N=unit(np.cross(s,dn));N=N if N@(d+y*.3)>0 else -N;l=L*rng.uniform(.8,1.2);w=W*rng.uniform(.7,1.4);e=unit(dn+N*flare*rng.uniform(.4,1.7)+s*rng.normal()*.12);c=hexc(pal[int(rng.integers(len(pal)))])*rng.uniform(.88,1.12);A=p+N*.01-dn*l*.12;M_=A+e*l*.6
            o.poly([A,M_+s*w,A+e*l,M_-s*w],[N,unit(N+s*.4),unit(N+dn*.3),unit(N-s*.4)],[hue(c,k[0],tone),hue(c,k[1],tone),hue(c,k[2],tone),hue(c,k[1]*.92,tone)],[[0,1,2],[0,2,3]],N)
    return o.mesh()
def patch(P,u,v,w,h,col,tilt=0.,lift=.016,out=None,tone=WARM,thread=0xF0E2C2):
    """заплатка на полотне: четырёхугольник по поверхности и стежки по краю. w, h в долях u и v"""
    o=Q();c,s_=np.cos(np.radians(tilt)),np.sin(np.radians(tilt));at=lambda a,b,k=1.:(lambda uu,vv:P(uu,vv)+(unit(out(P(uu,vv))) if out else frame_(P,uu,vv)[0])*lift*k)(np.clip(u+(a*c-b*s_)*w,0,1),np.clip(v+(a*s_+b*c)*h,0,1))
    n=unit(out(P(u,v))) if out else frame_(P,u,v)[0];k=hexc(col);q=[at(-1,-1),at(1,-1),at(1,1),at(-1,1)];o.poly(q,n,[hue(k,1.08,tone),hue(k,1.,tone),hue(k,.86,tone),hue(k,.92,tone)],[[0,1,2],[0,2,3]],n);t=hexc(thread)
    for a,b,da,db in[(x,sg*.94,0,.16*sg) for x in(-.6,0,.6) for sg in(-1,1)]+[(sg*.94,x,.16*sg,0) for x in(-.5,.5) for sg in(-1,1)]:
        A,Z=at(a-da,b-db,1.5),at(a+da,b+db,1.5);x=unit(np.cross(Z-A,n))*.009;o.poly([A-x,A+x,Z+x,Z-x],n,[t]*4,[[0,1,2],[0,2,3]],n)
    return o.mesh()
def wedge(rings,a0,a1,sag=.0,belly=.0,ell_=1.):
    """клин шатра между углами a0 и a1: rings — (высота, радиус) сверху вниз; между жердями ткань провисает внутрь"""
    y,r=(np.array(q,float) for q in zip(*rings));t=np.linspace(0,1,len(y))
    def P(u,v): a=a0+(a1-a0)*u;R=np.interp(v,t,r);k=4*u*(1-u);return V(np.cos(a)*(R-sag*k*min(1,R*2)),np.interp(v,t,y)-belly*k*v,np.sin(a)*(R-sag*k*min(1,R*2))*ell_)
    return P
