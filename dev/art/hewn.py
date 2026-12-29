"""Тёсаный камень из поля расстояний. hew глыба со стёртыми рёбрами, pebble окатыш, join слить несколько, smax вычесть.
skin кожа поля на кости: свет из самого поля, рёбра светлее, снизу отсвет жара; plate одна плита, seam светящаяся щель, horn рог с валиками.
Без привязки к миру: отсюда берут и стоячие камни (monolith.py), и каменные великаны (awake.py, giants.py)."""
import numpy as np,trimesh,fast_simplification
from skimage import measure
from scipy.ndimage import map_coordinates
from scipy.interpolate import CubicSpline
from sculpt import V,E,hexc,M,R,solid,rod,wrow
smin=lambda a,b,k:np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)
def noise(p,fr,seed,order=1):
    """гладкий шум 0..1"""
    q=np.random.default_rng(seed).random((16,16,16));return map_coordinates(q,(p*np.array(fr)).T%16,order=order,mode='grid-wrap')
def smax(a,b,k): return -smin(-a,-b,k)
def hew(c,h,seed,rot=None,cuts=9,rd=.07,wear=(.80,.93),taper=0,k=.014,planes=()):
    """отёсанная глыба: скруглённый брус, с него сняты косые плоскости; taper сужает кверху, planes ещё срезы (нормаль, сдвиг)"""
    c,h=V(*c),V(*h);Q=(rot if rot is not None else E(0,0,0)).as_matrix();rng=np.random.default_rng(seed);N=[]
    for _ in range(cuts): a=rng.uniform(0,2*np.pi);n=V(np.cos(a),rng.uniform(-.55,.9),np.sin(a));n/=np.linalg.norm(n);N.append((n,rng.uniform(*wear)*(np.abs(n)*h).sum()))
    for n,o in planes: n=V(*n);N.append((n/np.linalg.norm(n),o))
    def f(p):
        q=(p-c)@Q;s=1-taper*(q[:,1]/h[1]*.5+.5);q=np.c_[q[:,0]/s,q[:,1],q[:,2]/s];w=np.abs(q)-(h-rd);d=np.linalg.norm(np.maximum(w,0),axis=1)+np.minimum(w.max(1),0)-rd
        for n,o in N: d=smax(d,q@n-o,k)
        return d*(1-taper*.5)
    return f
def join(F,k=.02):
    def f(p):
        d=F[0](p)
        for g in F[1:]: d=smin(d,g(p),k)
        return d
    return f
def pebble(c,r,seed,rot=None,pw=2.6,cuts=7,wear=(.80,.94),k=.03,taper=0,planes=()):
    """окатанный камень: сплюснутый шар с парой стёртых граней; pw больше — угловатее, taper сужает кверху, planes ещё срезы (нормаль, сдвиг)"""
    c,r=V(*c),V(*r);Q=(rot if rot is not None else E(0,0,0)).as_matrix();rng=np.random.default_rng(seed);N=[]
    for _ in range(cuts): a=rng.uniform(0,2*np.pi);n=V(np.cos(a),rng.uniform(-.5,.5) if cuts==7 else rng.uniform(-.8,.95),np.sin(a));n/=np.linalg.norm(n);N.append((n,rng.uniform(*wear)*np.linalg.norm(n*r)))
    for n,o in planes: n=V(*n);N.append((n/np.linalg.norm(n),o))
    def f(p):
        q=(p-c)@Q;s_=1-taper*np.clip(q[:,1]/r[1]*.5+.5,-.5,1.5);q=np.c_[q[:,0]/s_,q[:,1],q[:,2]/s_] if taper else q;w=(np.abs(q/r)**pw).sum(1)**(1/pw);d=(w-1)*r.min()
        for n,o in N: d=smax(d,q@n-o,k)
        return d
    return f
def slope(f,P,e=.02): g=np.stack([f(P+d)-f(P-d) for d in np.eye(3)*e],1);return g/(np.linalg.norm(g,axis=1)[:,None]+1e-9)
def skin(r,f,lo,hi,cell,tris,cols,bone,seed=0,heat=None,mott=.30,edge=.55,crease=.62):
    """тело из поля на кость bone. cols тёмный, светлый и цвет ребра; heat отсвет жара снизу"""
    lo,hi=V(*lo),V(*hi);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    D=np.concatenate([f(G[i:i+150000]) for i in range(0,len(G),150000)]).reshape(n);v,t,_,_=measure.marching_cubes(D,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    for ag in(3,5,7,9):
        if len(t)>tris*1.06: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);v=v-np.clip(f(v),-cell*.4,cell*.4)[:,None]*slope(f,v,cell*.5);a=trimesh.triangles.area(v[t]);t=t[a>1e-7];m=solid(r,v,t,cols[0],bone,0,60)
    N=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;p=v[t].reshape(-1,3);g=slope(f,v,cell*.6)[t].reshape(-1,3);F=np.repeat(N,3,0);k=np.clip((crease-(g*F).sum(1))/.4,0,1)[:,None];g=g*(1-k)+F*k;g/=np.linalg.norm(g,axis=1)[:,None]+1e-9;m.nn=g.reshape(-1,3,3)
    A,B,C=(hexc(c) for c in cols);s_=np.linalg.norm(hi-lo)*.05;ed=np.clip(1+f(p-g*s_)/s_,0,1);ao=np.clip(f(p+g*s_)/s_,0,1)
    w=np.clip(.42+.46*g[:,1]+mott*(noise(p,(5.,5.,5.),seed+1)-.5)*2,0,1)[:,None];c=A*(1-w)+B*w;w=(np.clip((ed-.30)*1.8,0,1)*np.clip(.35+.65*g[:,1]+.3,0,1)*edge)[:,None];c=c*(1-w)+C*w;c*=(.62+.38*ao)[:,None]
    if heat is not None: w=(np.clip(-g[:,1]*1.1-.15,0,1)*.55)[:,None];c=c*(1-w)+hexc(heat)*w
    m.cc=np.clip(c,0,1).reshape(-1,3,3);m.fc=m.cc.mean(1);return m
def shades(col): c=hexc(col);h=lambda k,a=0:int(sum(int(np.clip(x*k+a,0,1)*255)<<s for x,s in zip(c,(16,8,0))));return h(.62),h(1.18),h(1.55,.08)
def body(r,fs,c,R_,col,bone,seed,tris,k=.012,cell=.02,**o):
    """несколько глыб одним телом: кулак, ступня, голова"""
    c=V(*c);R_=V(*(np.ones(3)*R_));return skin(r,join(fs,k) if len(fs)>1 else fs[0],c-R_,c+R_,cell,tris,shades(col) if isinstance(col,int) else col,bone,seed,**o)
def plate(r,c,h,col,bone,seed,rot=None,tris=None,cuts=8,rd=.30,wear=(.80,.94),taper=0,planes=(),heat=0xFF6A1E,k=.10,pw=None,**o):
    """плита: скруглённый брус со сколами; rd и k в долях тонкой стороны. pw — вместо бруса округлая глыба (pebble), чем меньше, тем круглее"""
    c,h=V(*c),V(*h);t=h.min();f=pebble(c,h,seed,rot,pw,cuts,wear,k*t,taper,planes) if pw else hew(c,h,seed,rot,cuts,rd*t,wear,taper,k*t,planes);Q=np.abs((rot if rot is not None else E(0,0,0)).as_matrix())@h;Q=Q*(1+max(0,-taper)) if pw else Q;cell=np.clip(t*(.17 if pw else .24),.011,.030);tris=tris or int(np.clip(40+430*(h[0]*h[1]+h[1]*h[2]+h[0]*h[2])**.5,60,150))
    m=skin(r,f,c-Q-cell*2,c+Q+cell*2,cell,tris,shades(col),bone,seed,heat=heat,**o);m.f0=f;return m
def seam(r,f,P,w,col,bone,em=.95,dark=0x1E1618,lift=.004):
    """щель или знак по камню: точки P кладутся на поверхность f, тёмный край, внутри жар; концы сходят на нет"""
    P=np.array(P,float)
    for _ in range(12): P=P-(f(P)*.9)[:,None]*slope(f,P,.006)
    N=slope(f,P,.01);u=np.linspace(0,1,len(P));cl=np.allclose(P[0],P[-1],atol=.012);t=np.ones(len(P)) if cl else np.clip(np.minimum(u,1-u)*6+.12,0,1);o=[]
    D=np.gradient(P,axis=0)
    if cl: D[0]=D[-1]=P[1]-P[-2]
    S=np.cross(D,N);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9;k=len(P)
    for ww,oo,c,e in((w,lift,dark,0),(w*.55,lift*1.8,col,em)):
        q=P+N*oo;v=np.vstack([q-S*(ww*t)[:,None]*.5,q+S*(ww*t)[:,None]*.5]);F=[]
        for j in range(k-1): F+=[a if np.cross(v[a[1]]-v[a[0]],v[a[2]]-v[a[0]])@N[j]>0 else a[::-1] for a in([j,j+1,k+j+1],[j,k+j+1,k+j])]
        m=M(v,np.array(F),np.tile(hexc(c),(len(F),1)),wrow(r,2*k,bone),np.full(len(F),float(e)),60);o.append(m)
    return o
def spread(at,face,L,k,up=(0,1,0),step=.03):
    """линия знака на плоскости у точки at: точки в пространстве, seam сам положит их на камень"""
    n=V(*face);n/=np.linalg.norm(n);x=np.cross(up,n);x/=np.linalg.norm(x);y=np.cross(n,x);P=[]
    for a,b in zip(L[:-1],L[1:]): a,b=np.array(a,float),np.array(b,float);m=max(1,int(np.ceil(np.linalg.norm(b-a)*k/step)));P+=[a+(b-a)*j/m for j in range(m)]
    P=np.array(P+[np.array(L[-1],float)]);return V(*at)+x*P[:,:1]*k+y*P[:,1:]*k
def horn(r,P,rs,cols,bone,n=10,rings=6,wave=.055,em=None):
    """рог: валики по длине, цвет переходит плавно; em жар к кончику"""
    P=np.array(P,float);t=np.linspace(0,1,len(P));u=np.linspace(0,1,rings*2+1);C=CubicSpline(t,P)(u);q=np.interp(u,t,rs)*np.where(np.arange(len(u))%2==0,1-wave,1+wave);q[-1]=rs[-1];m=rod(r,C,q,cols[0],bone,n,crease=70)
    w=np.array([np.argmin(((C-p)**2).sum(1)) for p in m.v])/(len(C)-1);K=np.array([hexc(c) for c in cols]);x=w*(len(K)-1);i=np.minimum(x.astype(int),len(K)-2);c=K[i]*(1-(x-i))[:,None]+K[i+1]*(x-i)[:,None];m.cc=c[m.f];m.fc=m.cc.mean(1)
    if em is not None: m.em=np.clip((np.interp(w,(0,.55,1),(0,0,em)))[m.f].mean(1),0,1)
    return m
