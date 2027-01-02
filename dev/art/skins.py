"""Рисованные текстуры героев: python skins.py ИМЯ… (OUT=папка моделей, по умолчанию models).
Берёт готовую модель hero_X и её шапку env/hat_X, раскладывает на плоскость, и каждой точке развёртки пишет, во сколько раз она светлее
или темнее цвета вершины: 0.5 значит «как есть». Так цвет вершин, краска и слабая графика остаются прежними, а рисунок ложится сверху.
Лицо переносится с живописного портрета painted/p_X_1.png по отмеченным точкам (LANDS), волосы, ткань, кожа и сталь рисуются здесь.
Пишет models/skin/X.uv (развёртка для press.py) и Resources/Skins/hero_X.jpg."""
import sys,os,json,hashlib,shutil,struct,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import RBFInterpolator
import lean,muffler,smelt,drakehelm
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
HERE=os.path.dirname(os.path.abspath(__file__));RAW=os.environ.get('OUT') or HERE+'/models';GAME=os.environ.get('SKINS') or HERE+'/../UnityProject/Assets/Resources/Skins'
SIZE=int(os.environ.get('SIZE') or 1024);F=np.float32
R0=np.array([0,1.55,.01]);G=1.16
PLACE=None          # у врагов-людей голова стоит выше и другого роста: (сдвиг, рост), иначе None
def head(p):
    """точка в осях головы, какой её лепит mien.py"""
    if PLACE is not None: d,k=PLACE;c=np.array([0,1.55,.01]);p=((p*[-1,1,1]-d-c)*1.16/k+c)*[-1,1,1]
    return R0+(p-R0)/G
def place(h):
    global PLACE;f=f'{RAW}/skin/tufts/face_{h}.npz';PLACE=None
    if h in OUTLAWS and os.path.exists(f): import outlaws;MORE[h]={k:v for k,v in outlaws.FACE[h][1].items() if k!='low_'};z=np.load(f);PLACE=(z['d'],float(z['k']))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hexc=lambda h:np.array([h>>16&255,h>>8&255,h&255])/255.
mix=lambda a,b,k:a+(b-a)*(k[...,None] if np.ndim(k) and np.ndim(k)<np.ndim(a) or np.ndim(k)==1 and np.ndim(a)==2 else k)
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
# ---------- шум ----------
_L=np.random.default_rng(5).random((48,48,48)).astype(F)
def noise(p,f): q=(np.asarray(p,F)*np.asarray(f,F)).T;return nd.map_coordinates(_L,q%48,order=1,mode='grid-wrap')
def fbm(p,f,n=4,g=.5):
    o=0;w=1.;t=0;f=np.asarray(f,float)*np.ones(3)
    for i in range(n): o=o+w*(noise(p+7.3*i,f)-.5);t+=w;w*=g;f=f*2.03
    return o/t*2          # примерно от −1 до 1
# ---------- лучи ----------
class Rays:
    def __init__(s,P,T): s.s=EmbreeScene();TriangleMesh(s.s,P[T].astype(F))
    def hit(s,o,d,far): return s.s.run(o.astype(F),d.astype(F),dists=np.full(len(o),far,F),query='OCCLUDED')>=0
    def first(s,o,d): r=s.s.run(o.astype(F),d.astype(F),output=True);return r['primID'],r['tfar'],r['u'],r['v']
def fan(n,k,seed=0,wide=1.,spin=None):
    """k лучей вокруг каждой нормали, гуще к середине"""
    rng=np.random.default_rng(seed);a=np.where(np.abs(n[:,:1])<.9,np.array([[1.,0,0]]),np.array([[0,1.,0]]));x=unit(np.cross(n,a));y=np.cross(n,x);turn=(rng.random(len(n)) if spin is None else spin)*6.283
    for i in range(k): r=np.sqrt((i+.5)/k)*wide;t=turn+i*2.39996;yield x*(r*np.cos(t))[:,None]+y*(r*np.sin(t))[:,None]+n*np.sqrt(max(1-r*r,.02))
def shade(ray,p,n,k,far,off=.0012,seed=0,wide=.98):
    if LANES>1 and len(p)>40000:          # то же самое в несколько процессов: случайные повороты раздаются кусками, поэтому ответ не меняется
        import multiprocessing as mp;spin=np.random.default_rng(seed).random(len(n));E=np.linspace(0,len(p),LANES+1).astype(int);cx=mp.get_context('fork');J=[]
        for a,b in zip(E[:-1],E[1:]):
            r,w=cx.Pipe(False);q=cx.Process(target=lambda a=a,b=b,w=w:w.send_bytes(lane(ray,p[a:b],n[a:b],k,far,off,seed,wide,spin[a:b]).tobytes()));q.start();w.close();J.append((r,q))
        z=np.concatenate([np.frombuffer(r.recv_bytes(),F) for r,_ in J]);[q.join() for _,q in J];return z/k
    return lane(ray,p,n,k,far,off,seed,wide)/k
LANES=int(os.environ.get('LANES',1))          # сколько ядер занять под лучи
def lane(ray,p,n,k,far,off,seed,wide,spin=None):
    o=p+n*off;s=np.zeros(len(p),F)
    for d in fan(n,k,seed,wide,spin): s+=~ray.hit(o,d,far)
    return s
class Light:
    """свет и тень меряются в двух позах: в привязке (руки в стороны) и в стойке, берётся что светлее.
    В привязке рука закрывает наплечник сбоку, и раньше он выходил тёмным и мутным, а в игре руки опущены и бок на виду"""
    def __init__(s,P,N,T,posed=None): s.T=T;s.a=[(Rays(P_,T),P_,unit(N_)) for P_,N_ in [(P,N)]+([posed] if posed else [])]
    def seen(s,k,m,far=3.):
        """доля света на каждый треугольник"""
        o=0.
        for ray,P,N in s.a:
            x=P[s.T];n=unit(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]));n=n*np.where((n*N[s.T].mean(1)).sum(1)<0,-1,1)[:,None];o=np.maximum(o,shade(ray,x.mean(1),n,k,far))
            for q in range(3): o=np.maximum(o,shade(ray,x[:,q]*.76+x[:,(q+1)%3]*.12+x[:,(q+2)%3]*.12,n,m,far,seed=4+q))          # длинный треугольник может выглядывать одним углом
        return o
    def at(s,src,w,k,far,seed):
        """доля света в точках листа: src — три вершины, w — их доли"""
        return np.max([shade(ray,(P[src]*w[...,None]).sum(1),unit((N[src]*w[...,None]).sum(1)),k,far,seed=seed) for ray,P,N in s.a],0)
def stand(m,P,N,S,bone_=None,clip='Idle'):
    """точки и нормали в стойке, если у модели человеческий скелет, иначе None. bone_ — кость для точек без весов (шапка на голове)"""
    if m['head'][:4]==b'EMS1': return None
    import hem;n,par,L,Q,_=hem.bones(m['head']);K_,CL=hem.clips(f'{RAW}/human.anim.bytes')
    if 'UpperArm.L' not in n or clip not in CL: return None
    q=CL[clip];G=np.repeat(Q[None],1,0).copy()
    for i,b in enumerate(n):
        if b in K_: G[0,i]=q[len(q)//3,K_.index(b)]
    r,x=hem.world(par,L,G);r0,x0=hem.world(par,L,Q[None]);A=np.einsum('bij,bkj->bik',r[0],r0[0]);B=x[0]-np.einsum('bij,bj->bi',A,x0[0]);W=np.zeros((len(P),len(n)));a=np.arange(len(P))
    for j in range(4): np.add.at(W,(a,S[:,j]),S[:,4+j]/255.)
    no=W.sum(1)<.01
    if no.any(): W[no]=0;W[no,n.index(bone_ or 'Head')]=1
    W/=W.sum(1,keepdims=True);M=np.tensordot(W,A,1);return np.einsum('nij,nj->ni',M,P)+W@B,np.einsum('nij,nj->ni',M,N)
# ---------- модель ----------
def read(path): b=open(path,'rb').read();h,k,P,sc,N,C,S,T,e=lean.parse(b);return dict(head=h,k=k,P=P,sc=sc,N=N,C=C,S=S,T=T,rest=b[e:])
def plain(name):
    """чистая модель до развёртки: наша запись помнит свой отпечаток, поэтому после пересборки берётся новая"""
    f=f'{RAW}/{name}.bytes';d=f'{RAW}/skin/plain';os.makedirs(d,exist_ok=True);keep=f"{d}/{name.replace('/','_')}.bytes";mark=keep[:-6]+'.md5'
    if not(os.path.exists(mark) and open(mark).read()==hashlib.md5(open(f,'rb').read()).hexdigest()): shutil.copy(f,keep)
    return read(keep),f,mark
def weld(P): _,w=np.unique(np.round(P,5),axis=0,return_inverse=True);return w.ravel()
def comps(w,T):
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    n=w.max()+1;e=w[T];_,l=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)),False);return l[e[:,0]]
PAD=2                # зазор между кусками; у героев 1: рисунок выходит на пятую часть подробнее
COST=[6.,.6]          # чем больше первое и меньше второе, тем крупнее куски развёртки и меньше раздвоенных точек
def unwrap(P,N,T,grow,count=False):
    """развёртка: grow — во сколько раз крупнее рисовать каждый треугольник (по кускам); count — только число точек, оно от плотности не зависит"""
    import xatlas
    c=comps(weld(P),T);k=np.array([np.average(grow[c==i]) for i in range(c.max()+1)]);v=np.zeros(len(P),int);v[T.ravel()]=np.repeat(c,3);Z=30.;Q=P*k[v][:,None]*Z          # крупно и у самого начала координат: раньше куски стояли через 7 метров, точности не хватало, и мелочь сжималась в точку
    a=xatlas.Atlas();a.add_mesh(Q.astype(F),T.astype(np.uint32),N.astype(F));co=xatlas.ChartOptions();co.max_cost=COST[0];co.normal_seam_weight=COST[1];po=xatlas.PackOptions();po.resolution=SIZE;po.padding=PAD;po.bilinear=True
    lo,hi=20./Z,4000./Z           # ищем самую крупную раскладку, которая ещё входит в лист
    a.generate(co,po);import math
    if count: return len(a[0][0])
    t=float(a.texels_per_unit);best=None
    for _ in range(9):
        po.texels_per_unit=t;a.generate(co,po)
        if a.width<=SIZE and a.height<=SIZE and a.atlas_count==1: best=t;lo=t
        else: hi=t
        t=(lo+hi)/2 if best else t*.93
    po.texels_per_unit=lo if best else t;a.generate(co,po);vm,ix,uv=a[0];uv=uv*np.array([a.width,a.height])/SIZE;ix=ix.astype(int).reshape(-1,3);vm=vm.astype(int);uv,lost=rescue(Q[vm],ix,uv,po.texels_per_unit);return vm,ix,uv,(a.width,a.height,round(a.utilization,2),round(po.texels_per_unit*Z),'спасено',lost)
def rescue(P,T,uv,tpu):
    """куски, которые xatlas сжал в точку: кладём их плашмя на свободное место листа"""
    from PIL import ImageDraw
    x=P[T];A=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)/2;u=uv[T]*SIZE;B=np.abs((u[:,1,0]-u[:,0,0])*(u[:,2,1]-u[:,0,1])-(u[:,2,0]-u[:,0,0])*(u[:,1,1]-u[:,0,1]))/2;ch=comps(np.arange(len(P)),T);SA=np.bincount(ch,A*tpu*tpu);bad=((np.bincount(ch,B)<.05*SA)&(SA>1.5))[ch]          # кусок целиком сжат в точку
    if not bad.any(): return uv,0
    im=Image.new('L',(SIZE,SIZE),0);d=ImageDraw.Draw(im);[d.polygon([tuple(q) for q in t],fill=1,outline=1) for t in u[~bad]];full=nd.binary_dilation(np.asarray(im)>0,iterations=2);B_=4 if SIZE>1024 else 1;full=full.reshape(SIZE//B_,B_,SIZE//B_,B_).any((1,3)) if B_>1 else full;T_=T[bad];_,w=np.unique(T_,return_inverse=True);ids=np.unique(T_);c=comps(np.arange(len(ids)),w.reshape(-1,3));uv=uv.copy();n=0
    for k in np.argsort(-np.bincount(c)):
        t=w.reshape(-1,3)[c==k]
        if not len(t): continue
        v=np.unique(t);p=P[ids[v]];q=p-p.mean(0);_,_,V=np.linalg.svd(q,full_matrices=False);s=(q@V[:2].T)*tpu;s-=s.min(0)
        for g in(1.,.7,.45,.28):
            W,H=(np.ceil((s.max(0)*g+4)/B_).astype(int));I=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));R=I[H:,W:]-I[:-H,W:]-I[H:,:-W]+I[:-H,:-W];f=np.argwhere(R==0)
            if len(f): y,x0=f[0];uv[ids[v]]=(s*g+[x0*B_+2,y*B_+2])/SIZE;full[y:y+H,x0:x0+W]=True;n+=len(t);break
    return uv,n
def spread(img,ok):
    """за край куска рисунок продолжается: иначе на швах проступит фон"""
    i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True);return img[i[0],i[1]]
CRACKS=(((.108,1.722),(.092,1.713),(.084,1.717),(.076,1.711)),((.099,1.672),(.086,1.664),(.081,1.650),(.072,1.644)),((.031,1.816),(.026,1.796),(.032,1.782)),((-.108,1.700),(-.092,1.692),(-.086,1.676)),((-.036,1.812),(-.042,1.794)),((-.050,1.588),(-.046,1.606),(-.053,1.620)),((.050,1.590),(.055,1.612)))          # трещины фарфоровой маски Ворона: (x, y) на лице
def seg2(x,y,a,b):
    a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/(d@d),0,1);return np.hypot(x-a[0]-t*d[0],y-a[1]-t*d[1])
def crumbs(P,N,C,T,uv,t,inf,least=26,near=.012):
    """крошки развёртки в несколько точек листа: своего рисунка на них нет, видна тёмная или пустая клетка. Берут место соседа по телу; каждая точка крошки запоминает своего соседа,
    потом его свет и тень уйдут в цвет точки (см. melt), и граница не видна"""
    ch=comps(np.arange(len(P)),T);px=np.bincount(ch[t],minlength=ch.max()+1);of=np.zeros(len(P),int);of[T.ravel()]=np.repeat(ch,3);small=px[of]<least;a=C[:,3].astype(int);uv=uv.copy();n=0;V=[];J=[]
    for m in np.unique(a[small]):
        big=np.where(~small&(a==m))[0]
        if not len(big): continue
        tr=cKDTree(np.c_[P[big],N[big]*.004]);v=np.where(small&(a==m))[0];d,j=tr.query(np.c_[P[v],N[v]*.004])
        for c in np.unique(of[v]):
            q=np.where(of[v]==c)[0];k=q[np.argmin(d[q])]
            if d[k]<near:
                n+=1;far=d[q]>.0065;jj=np.where(far,j[k],j[q]);uv[v[q]]=uv[big[j[k]]];V+=list(v[q]);J+=list(big[jj])
    return uv,(*inf,'крошек',n),(np.array(V,int),np.array(J,int))
def melt(img,ok,uv,C,vj,side=9):
    """крошки: свет соседней точки листа умножается в цвет точки, сама крошка смотрит на ровное серое пятно листа"""
    v,j=vj
    if not len(v): return uv,{}
    full=nd.binary_dilation(ok,iterations=2);I=np.pad(np.cumsum(np.cumsum(full,0),1),((1,0),(1,0)));R_=I[side:,side:]-I[:-side,side:]-I[side:,:-side]+I[:-side,:-side];f=np.argwhere(R_==0)
    if not len(f): return uv,{}
    y,x=f[0];xy=np.clip((uv[j]*SIZE).astype(int),0,SIZE-1);K_=nd.uniform_filter(img,(3,3,0));r=K_[xy[:,1],xy[:,0]];img[y:y+side,x:x+side]=.5;uv=uv.copy();uv[v]=(np.array([x,y])+side/2)/SIZE;return uv,dict(zip(v.tolist(),np.clip(C[v][:,:3]*2*r,0,255)))
def raster(uv,T):
    n=SIZE;q=np.c_[uv*n,np.zeros(len(uv))];ray=Rays(q,T);y,x=np.mgrid[0:n,0:n]+.5;t,_,u,v=ray.first(np.c_[x.ravel(),y.ravel(),np.ones(n*n)],np.tile([0,0,-1.],(n*n,1)));ok=t>=0
    if ok.mean()<.2: t,_,u,v=ray.first(np.c_[x.ravel(),y.ravel(),-np.ones(n*n)],np.tile([0,0,1.],(n*n,1)));ok=t>=0
    i=np.where(ok)[0];return i,t[i],np.c_[1-u[i]-v[i],u[i],v[i]]
# ---------- направление прядей ----------
def flow(P,N,T,near=.022):
    """куда бежит прядь: вдоль неё нормаль почти не меняется, поперёк — быстро"""
    w=weld(P);m=w.max()+1;c=comps(w,T);p=np.zeros((m,3));p[w]=P;l=np.zeros(m,int);l[w[T].ravel()]=np.repeat(c,3);n=np.zeros((m,3));np.add.at(n,w,N);n=unit(n);t=cKDTree(p+l[:,None]*np.array([3.,0,0]));_,j=t.query(p+l[:,None]*np.array([3.,0,0]),k=14,distance_upper_bound=near*2);bad=j>=m;j=np.where(bad,0,j)
    dn=n[j]-n[:,None];dn[bad]=0;dn-=(dn*n[:,None]).sum(-1,keepdims=True)*n[:,None];C=np.einsum('nki,nkj->nij',dn,dn)+1e-6*np.einsum('ni,nj->nij',n,n)*0+n[:,:,None]*n[:,None,:]*50
    dp=p[j]-p[:,None];dp[bad]=0;dp-=(dp*n[:,None]).sum(-1,keepdims=True)*n[:,None];E=np.einsum('nki,nkj->nij',dp,dp);C=C-E*60.          # кусок вытянут вдоль пряди
    _,V=np.linalg.eigh(C);d=V[:,:,0]
    for _ in range(3): q=d[j]*np.sign((d[j]*d[:,None]).sum(-1,keepdims=True));q[bad]=0;d=unit(q.sum(1)+d*.5);d=unit(d-(d*n).sum(-1,keepdims=True)*n)
    return d[w]
# ---------- краски ----------
def kinds(c,a,y,h):
    """что это за точка: кожа, волосы, металл, глянец, ткань. c — цвет вершины 0…1"""
    r,g,b=c.T;hi=c.max(1);lo=c.min(1);sat=(hi-lo)/np.maximum(hi,1e-3);k=np.zeros(len(c),int)
    k[a==250]=2;k[a==251]=3;k[(a>176)&(a<196)]=1;brown=(k==0)&(r>g*1.30)&(r<g*2.35)&(g>=b*1.12)&(sat>.28)&(hi<.46);k[brown]=4;return k     # 0 ткань, 1 кожа, 2 металл, 3 глянец, 4 кожаная вещь
def tint(c,k,cool=(.36,.30,.62)):
    """тень с оттенком, а не просто чернее: k 0…1, сколько света осталось"""
    c=np.asarray(c);g=c.mean(1,keepdims=True);s=np.array(cool);return c*(k[:,None]+(1-k[:,None])*k[:,None]*(s/s.mean()-1)*.55)
def edges(P,T,C,N):
    """где кончается один цвет и начинается другой или кромка: сюда ложатся шов и тень"""
    w=weld(P);e=np.sort(np.r_[w[T][:,[0,1]],w[T][:,[1,2]],w[T][:,[2,0]]],1);f=np.tile(np.arange(len(T)),3);o=np.lexsort((e[:,1],e[:,0]));e=e[o];f=f[o];same=(e[1:]==e[:-1]).all(1);c=C[T].mean(1);p=np.zeros((w.max()+1,3));p[w]=P;i=np.where(same)[0];d=np.abs(c[f[i],:3]-c[f[i+1],:3]).max(1);far=i[(d>34)];q=p[e[far]];L=np.linalg.norm(q[:,0]-q[:,1],axis=1);out=[]
    for a,b,l in zip(q[:,0],q[:,1],L): out.append(a+(b-a)*np.linspace(0,1,max(2,int(l/.003)))[:,None])
    return np.vstack(out) if out else np.zeros((1,3))+99
def strands(p,d0,P,D,seen,f=(135,64),steps=9,h=.0062):
    """пряди: шум размазан вдоль волоса (свёртка вдоль линий тока). Возвращает крупные и тонкие пряди, около −1…1"""
    t=cKDTree(P);out=[]
    for q,(fr,st) in enumerate(zip(f,(h,h*2.2))):
        a=np.zeros(len(p))
        for s in(-1,1):
            x=p.copy();d=d0*s
            for i in range(steps):
                a+=noise(x+3.1*q,fr);x=x+d*st;_,j=t.query(x,workers=2);e=D[j];d=e*np.sign((e*d).sum(1))[:,None]
        a/=2*steps;a=(a-a.mean())/(a.std()+1e-6);out.append(np.clip(a/2,-1,1))
    return out[1],out[0]
# ---------- лицо с портрета ----------
# Точки: где на модели (миллиметры вправо от носа и высота в осях головы, как видит зритель) и где это на портрете.
# side: какая половина портрета освещена лучше, вторая половина лица берётся с неё зеркально; 0 — обе свои
LANDS=json.load(open(HERE+'/painted/lands.json')) if os.path.exists(HERE+'/painted/lands.json') else {}
OUTLAWS=('bandit','robber','hunter','bowman','chief','raider')          # враги-люди: модель лежит под своим именем, голова сдвинута и крупнее (outlaws.keep)
VILLAGE=('miron','rada','marta','toivo','zarina','kuzma','savva')          # жители: модель folk_X целиком, без съёмной шапки, пряди помечены 248 (kin.py)
LANDS.update({'folk_'+x:dict(LANDS[x],of=LANDS[x].get('of',x)) for x in VILLAGE if x in LANDS})
file=lambda h:h if h.startswith('folk_') or h in OUTLAWS else 'hero_'+h
def nap(a,b,cool=False):
    """рисунок короткого меха: к корню теплее и темнее, к концу светлее, волоски едва заметны"""
    n=lambda f,g,q:noise(np.c_[a*f+q,b*g+q*.7,np.full(len(a),q)],(1,1,1))
    s=.6*n(.10,1.1,5.)+.4*n(.30,2.0,17.);s=np.tanh((s-s.mean())/(s.std()+1e-6)*.8);return (1+.075*s)[:,None]*(lambda q:q+(np.array([.99,1.02,1.07] if cool else [1.03,1.03,1.03])-q)*sm(0,.8,b)[:,None])(np.array([.82,.90,1.02] if cool else [.93,.91,.90]))
def jewel(p,n,hues=(0x2B8FD0,0x7FD4F6,0x1A62AC,0x4FB4E6),pale=.85):
    """гранёный камень, как на портрете: светлая площадка, клинья граней разной светлоты, белые рёбра и блик"""
    c=(p.max(0)+p.min(0))/2;z=unit(n.mean(0));x=unit(np.cross([0,1.,0],z));y=np.cross(z,x);u=(p-c)@x;v=(p-c)@y;u=u/np.abs(u).max();v=v/np.abs(v).max();r=np.hypot(u,v);a=(np.degrees(np.arctan2(v,u))+360)%360;N_=8;i=(a//(360/N_)).astype(int)%N_;w=np.abs((a%(360/N_))-180/N_)/(180/N_)          # w: 1 на ребре, 0 посередине грани
    H_=np.array([hexc(q) for q in hues]);o=H_[(i*3+1)%4];T_=.56;j=(((a+180/N_)//(360/N_)).astype(int)*5+2)%4;Z_=lambda q:np.tile(np.asarray(q,float),(len(u),1));top=mix(mix(Z_(H_[1]),Z_([.93,.99,1.]),sm(-.55,.50,v-u*.8)*pale),H_[j],.28);o=mix(o,top,sm(T_+.015,T_-.015,r))
    e=np.maximum(sm(.10,.02,(1-w)*r*.75)*(r>T_),sm(.045,.012,np.abs(r-T_)));e=np.maximum(e,.55*sm(.06,.01,np.abs(np.abs((a%90)-45)/45*r-.02))*(r<T_));o=mix(o,Z_([.90,.98,1.]),e*.62);o=mix(o,Z_([1,1,1]),sm(.17,.06,np.hypot(u+.26,v-.34)));return np.clip(o*(1-.30*sm(.90,1.,r))[:,None],0,1)
# камень на голове, который роспись гранит сама: цвет точек модели и четыре краски граней
STONE=dict(vikhr=((150,214,244),(0x58B4DE,0xA9E6FA,0x3486BE,0x84D2F2),.58),yara=((84,214,190),(0x0C8A78,0x35D8BC,0x06584F,0x1CB498),.42))
def eyelid(skin,col,r,el,on,face,A):
    """верх века: он выезжает на глаз, когда герой моргает. Не плоский кружок, а выпуклое веко: светлая середина, складка под бровью, края переходят в краску глазницы. r: точка от центра глаза в покое, el: её угол вверх, face: (место, цвет) кожи вокруг глаза, A: на сколько градусов веко опускается"""
    from scipy.spatial import cKDTree as KD_
    az=np.abs(np.degrees(np.arcsin(np.clip(r[:,0]/np.maximum(np.linalg.norm(r,axis=1),1e-6),-1,1))));th=el-A;v=np.clip((th+26)/82,0,1)          # v: 0 у ресниц, 1 под бровью, когда глаз закрыт
    s=on&(el>19)&(el<29)&(az<40);b=np.asarray(skin,float).reshape(-1);b=.22*np.median(col[s],0)+.78*b if s.sum()>12 else b
    k=np.interp(v,(0,.08,.30,.52,.68,.82,1.),(.88,.96,1.04,1.0,.90,.86,.84))*(1-.10*sm(36,68,az));lid=np.clip(b*k[:,None]**np.array([.85,1.08,1.10]),0,1)
    R_=np.hypot(r[:,1],r[:,2]);q=np.c_[r[:,0],R_*np.sin(np.radians(th)),R_*np.cos(np.radians(th))]          # где эта точка окажется на закрытом глазу
    if len(face[0])>60:
        d,n=KD_(face[0]).query(q,24);c=face[1][n];c=np.median(c,1);c=c*np.maximum(1,.66*b.mean()/np.maximum(c.mean(1),.02))[:,None];lid=mix(lid,np.clip(c,0,1),sm(.0125,.0030,d[:,:6].mean(1))*.92)
    return lid
def tresses(P,T,hot):
    """пряди-трубки: у каждой середина и сечение вдоль длины, чтобы волоски бежали от корня к кончику и сходились в нём. hot: треугольники волос"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import dijkstra
    w=weld(P);m=w.max()+1;p=np.zeros((m,3));p[w]=P;c=comps(w,T);A={}
    for g in np.unique(c[hot]):
        t=w[T[c==g]];v,ix=np.unique(t,return_inverse=True);ix=ix.reshape(-1,3);q=p[v];n=len(v)
        if n<9: continue
        e=np.r_[ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]];L=np.linalg.norm(q[e[:,0]]-q[e[:,1]],axis=1);G=coo_matrix((L+1e-7,(e[:,0],e[:,1])),(n,n)).tocsr();far=lambda i:np.where(np.isfinite(d:=dijkstra(G,False,i)),d,0)
        a=int(far(0).argmax());s=far(a);b=int(s.argmax());s=(s+(s[b]-far(b)))/2;long=s.max()
        u=np.clip(s/long,0,1);ar=np.linalg.norm(np.cross(q[ix[:,1]]-q[ix[:,0]],q[ix[:,2]]-q[ix[:,0]]),axis=1);rg=np.random.default_rng(g);M=2500 if n>13 else 260;ti=rg.choice(len(ix),M,p=ar/ar.sum());b1,b2=np.sqrt(rg.random(M)),rg.random(M);bw=np.c_[1-b1,b1*(1-b2),b1*b2]          # точки по площади: после упрощения сетки колец у трубки уже нет
        us=(u[ix[ti]]*bw).sum(1);qs=(q[ix[ti]]*bw[...,None]).sum(1);k=max(3,int(long/.014));at=np.linspace(0,1,k);W=np.maximum(0,1-np.abs(us[:,None]-at)*(k-1)*.7)+1e-9;mid=(W[:,:,None]*qs[:,None]).sum(0)/W.sum(0)[:,None]
        for _ in range(2): mid[1:-1]=(mid[:-2]+2*mid[1:-1]+mid[2:])/4
        tg=unit(np.gradient(mid,axis=0));o=qs[:,None]-mid;r=np.sqrt((W*(o**2).sum(-1)).sum(0)/W.sum(0));wide=np.percentile(r,80)
        if long<wide*3.2: continue
        i=k//3;C=np.einsum('n,ni,nj->ij',W[:,i],o[:,i],o[:,i]);e1=np.linalg.eigh(C)[1][:,2];E1=np.zeros((k,3));E1[i]=unit(e1-tg[i]*(e1@tg[i]))
        for j in list(range(i+1,k)): z=E1[j-1];E1[j]=unit(z-tg[j]*(z@tg[j]))
        for j in range(i-1,-1,-1): z=E1[j+1];E1[j]=unit(z-tg[j]*(z@tg[j]))
        for _ in range(2): r[1:-1]=(r[:-2]+2*r[1:-1]+r[2:])/4
        A[int(g)]=dict(v=v,s=u,long=long,mid=mid,e1=E1,e2=np.cross(tg,E1),wide=wide,k=k,r=np.maximum(r,wide*.12),tg=unit(np.gradient(mid,axis=0)))
    return w,c,A
# ---------- общая роспись прядей ----------
SLAB=(2.,.15)          # пряди-трубки берут рисунок с одной плашки: во сколько раз она шире своей высоты и какую долю листа занимает
DENSE=3200.            # точек листа на метр поперёк пряди
FUR=.16                # правый край плашки: мягкий рисунок для коротких клоков меха, без резких волосков
import pelage
EDGE=.12          # насколько рисунок воротника заходит за края плашки
def coats(h,P,T,cl):
    """куски с нарисованной шерстью (pelage.py): какие треугольники, какое место плашки у каждого угла, ширина к высоте, доля листа и чем рисовать"""
    f=f'{RAW}/skin/pelt_{h}.json';out=[]
    if not os.path.exists(f): return out
    n=np.bincount(cl)
    for kind,g in json.load(open(f)).items():
        tri=np.zeros(len(T),bool)
        if kind=='ring':
            u,s,r=pelage.place(g,P)
            for c in np.where(n>300)[0]:
                q=np.percentile(r[T[cl==c]],(4,96))
                if q[0]>.70 and q[1]<1.35: tri|=cl==c
            U=u[T[tri]];U=U[:,:1]+((U-U[:,:1]+.5)%1.-.5);k=np.floor(U.mean(1)*pelage.TILES);U=(U*pelage.TILES-k[:,None]+EDGE)/(1+2*EDGE);z=s[T[tri]];z=z[:,:1]+((z-z[:,:1]+180)%360-180);Q=np.stack([U,(pelage.TOP-z)/pelage.SPAN],-1);d=dict(asp=.83,part=.19,edge=EDGE,draw=pelage.tile)
        else:
            a,v,r=pelage.place_beard(g,head(P));k=None
            for c in np.where(n>300)[0]:
                t=T[cl==c];x=head(P[t].reshape(-1,3))
                if np.median(r[t])<.024 and x[:,1].min()<g['yr']+.03 and np.ptp(x[:,0])>.14 and np.abs(x[:,0]).max()<.16 and x[:,1].max()<1.74: tri|=cl==c;print('   борода',n[c],x.min(0).round(3),x.max(0).round(3),np.percentile(r[t],(50,96)).round(3))
            Q=np.stack([(a[T[tri]]-pelage.A0)/(pelage.A1-pelage.A0),(v[T[tri]]-pelage.V0)/(pelage.V1-pelage.V0)],-1);k=np.zeros(len(Q));d=dict(asp=.84,part=.15,edge=0.,draw=pelage.strokes)
        print('   '+kind,'треугольников' if tri.any() else 'НЕ НАЙДЕН',int(tri.sum()))
        if tri.any(): out.append(dict(d,tri=tri,uv=np.clip(Q,.006,.994),k=k))
    return out
def locks(H,wl,T,cm,n):
    """место каждой точки на пряди: доля длины, доля ширины (-1…1, перед и изнанка одинаковы, поэтому шва нет), ширина в метрах и номер пряди"""
    w,c,A=H;m=w.max()+1;s=np.zeros(m);x=np.zeros(m);wide=np.zeros(m);g_=np.full(m,-1);fur=np.zeros(m,bool)
    for g,a in A.items():
        v=a['v'];k=a['k'];t=np.clip(a['s']*(k-1),0,k-1.0001);i=t.astype(int);f=(t-i)[:,None];L=lambda q:q[i]*(1-f)+q[i+1]*f;r=a['r'][i]*(1-f[:,0])+a['r'][i+1]*f[:,0]
        o=cm[v]-L(a['mid']);u=(o*L(a['e1'])).sum(1)/r;e=np.percentile(np.abs(u),96)+1e-6;s[v]=a['s'];x[v]=np.clip(u/e,-1,1);wide[v]=2*e*a['wide'];g_[v]=g;fur[v]=len(v)<14
    return s[wl],x[wl],wide[wl],g_[wl],fur[wl]
def blend(Sa,Sb):
    """веса посередине между двумя точками: четыре самые тяжёлые кости"""
    n=len(Sa);W=np.zeros((n,256));r=np.arange(n)
    for S_ in(Sa,Sb):
        for j in range(4): np.add.at(W,(r,S_[:,j]),S_[:,4+j].astype(float))
    o=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,o,1);v=np.round(v*255/np.maximum(v.sum(1,keepdims=True),1e-9)).astype(int);v[:,0]+=255-v.sum(1);return np.c_[o,v].astype(Sa.dtype)
def supple(m,hot,sag=.0005,most=12000,rounds=2):
    """пряди гнутся плавно: длинные рёбра вдоль пряди на изгибах делятся пополам, середина ложится на кривую, а не на прямую"""
    for q in (1.,1.35,1.8,2.5,3.5,5.):          # прогиб, который ещё замечает глаз: грубее, пока модель не уложится в меру
        o=bent(dict(m),hot,sag*q,rounds)
        if len(o['T'])-len(m['T'])<=most: break
    print('   гибкие пряди: треугольников было',len(m['T']),'стало',len(o['T']),'прогиб',round(sag*q*1000,2),'мм');m.update(o);return m
def bent(m,hot,sag,rounds):
    n0=len(m['T']);P=(m['P']*m['sc']).astype(float);N,C,S,T=m['N'],m['C'],m['S'],m['T'];hot=hot.copy()
    for _ in range(rounds):
        w,c,A=tresses(P,T,hot[T].all(1));G=w.max()+1;tg=np.zeros((G,3));g_=np.full(G,-1)
        for g,a in A.items():
            if len(a['v'])<14: continue          # короткий мех и так мягкий, запас треугольников нужен волосам
            k=a['k'];t=np.clip(a['s']*(k-1),0,k-1.0001);i=t.astype(int);f=(t-i)[:,None];tg[a['v']]=unit(a['tg'][i]*(1-f)+a['tg'][i+1]*f);g_[a['v']]=g
        p=np.zeros((G,3));p[w]=P;E=np.sort(np.r_[w[T][:,[0,1]],w[T][:,[1,2]],w[T][:,[2,0]]],1);U,inv=np.unique(E,axis=0,return_inverse=True);inv=inv.ravel();d=p[U[:,1]]-p[U[:,0]];L=np.linalg.norm(d,axis=1)+1e-9;ta,tb=tg[U[:,0]],tg[U[:,1]];al=(d*unit(ta+tb+1e-9)).sum(1)/L;bend=np.degrees(np.arccos(np.clip((ta*tb).sum(1),-1,1)))
        go=(g_[U[:,0]]>=0)&(g_[U[:,0]]==g_[U[:,1]])&(L>.008)&(np.abs(al)>.60)&(L*np.radians(bend)/8>sag*np.where(p[U[:,0],1]>1.38,1.,2.));mid=(p[U[:,0]]+p[U[:,1]])/2+(ta-tb)*(np.sign(al)*L/8)[:,None];e=inv.reshape(3,-1).T;mk=go[e]          # рёбра треугольника: 01, 12, 20
        if not go.any(): break
        # середина ребра у каждой пары точек своя: на стыках света их две
        H=np.where(mk.any(1))[0];F=[];key={};VA=[];VB=[];VE=[]
        def half(a,b,q):
            k=(min(a,b),max(a,b))
            if k not in key: key[k]=len(P)+len(VA);VA.append(a);VB.append(b);VE.append(q)
            return key[k]
        for t in H:
            a=T[t];z=[half(a[j],a[(j+1)%3],e[t,j]) if mk[t,j] else -1 for j in range(3)];q=sum(x>=0 for x in z)
            if q==3: F+=[(a[0],z[0],z[2]),(z[0],a[1],z[1]),(z[2],z[1],a[2]),(z[0],z[1],z[2])]
            elif q==1: j=next(j for j in range(3) if z[j]>=0);F+=[(a[j],z[j],a[(j+2)%3]),(z[j],a[(j+1)%3],a[(j+2)%3])]
            else: j=next(j for j in range(3) if z[j]<0);o=a[(j+2)%3];F+=[(z[(j+2)%3],z[(j+1)%3],o),(a[j],a[(j+1)%3],z[(j+1)%3]),(a[j],z[(j+1)%3],z[(j+2)%3])]
        keep=np.ones(len(T),bool);keep[H]=False;VA,VB=np.array(VA),np.array(VB);P=np.vstack([P,mid[VE]]);N=np.vstack([N,unit(N[VA].astype(float)+N[VB])]).astype(N.dtype);C=np.vstack([C,np.where(np.arange(4)==3,C[VA],(C[VA].astype(float)+C[VB])/2)]).astype(C.dtype);S=np.vstack([S,blend(S[VA],S[VB])]) if m['k'] else S;hot=np.r_[hot,hot[VA]&hot[VB]];T=np.vstack([T[keep],np.array(F)]).astype(T.dtype)
    m.update(P=(P/m['sc']).astype(m['P'].dtype) if np.issubdtype(m['P'].dtype,np.floating) else np.round(P/m['sc']).astype(m['P'].dtype),N=N,C=C,S=S,T=T);return m
def comb(a,b,k,base,A_,cool=False,soft=1.,deep=(.62,.24,.32)):
    """роспись плашки: a — точки листа поперёк, b — доля длины, base — цвет волос. Толстые пряди, волоски и редкие светлые нити, к корню темнее.
    soft меньше единицы: волоски мягче, а форму держат широкие блики поперёк пряди, как на портретах; deep — куда уходит цвет в тени"""
    n=lambda f,g,q:(lambda t:np.tanh((t-t.mean())/(t.std()+1e-6)*.9))(noise(np.c_[(a+1.1*np.sin(b*5.+a*.02))*f+q,b*g+q*.7,np.full(len(a),q)],(1,1,1)))
    t1,t2,t3,t4=n(.045,1.3,3.),n(.13,2.0,11.),n(.34,3.2,19.),n(.20,2.4,29.);s=np.tanh(.30*A_*t1+.46*t2+.50*t3);l=base.max();sat=1-base.min()/max(base.max(),.02);pale=float(sm(.45,.80,l)*sm(.45,.20,sat));c=np.tile(base,(len(a),1))
    am=(.46-.15*pale)*soft;d=c*(1+am*s)[:,None]*(.84+.20*sm(0,.34,b))[:,None];d=tint(d,np.clip(1+am*s,0,1),(.24,.32,.66) if cool else deep);top=sm(.25,.95,.6*t4+.55*s)*(.50*soft**.5);hl=np.clip(c*(1.40+.20*sat)+np.array([.13,.10,.07])*(1-.75*float(sm(.35,.75,sat)))*(.35+.65*float(sm(.12,.40,l))),0,1);d=mix(d,hl,top)
    if soft>=1: return d
    w=b+.045*t1+.030*t2+.018*t3;band=np.exp(-((w-.24)/.085)**2)+.75*np.exp(-((w-.60)/.075)**2)+.45*np.exp(-((w-.86)/.06)**2);gap=np.exp(-((w-.42)/.07)**2)+.8*np.exp(-((w-.74)/.05)**2)          # шёлковый блик рвётся на волосках
    d=d*(1-.20*(1-soft)*gap)[:,None];return mix(d,np.clip(hl*1.04,0,1),np.clip(band*(.55+.25*t2+.20*t3),0,1)*.62*(1-soft))
def along(H,p,src,w,tri,seed=0):
    """рисунок волосков в точках p (треугольник tri, углы src, веса w): крупные, средние, тонкие; третьим — где прядь не трубка"""
    wd,c,A=H;out=np.zeros((3,len(p)));ok=np.zeros(len(p),bool);cc=c[tri];loc=np.full(wd.max()+1,-1)
    for g,a in A.items():
        j=np.where(cc==g)[0]
        if not len(j): continue
        loc[a['v']]=np.arange(len(a['v']));s=(a['s'][loc[wd[src[j]]]]*w[j]).sum(1);k=a['k'];x=np.clip(s*(k-1),0,k-1.0001);i=x.astype(int);f=(x-i)[:,None];L=lambda q:q[i]*(1-f)+q[i+1]*f
        o=p[j]-L(a['mid']);u=(o*L(a['e1'])).sum(1);v=(o*L(a['e2'])).sum(1);r=a['r'][i]*(1-f[:,0])+a['r'][i+1]*f[:,0];q=np.c_[u/r,v/r];z=s*a['long'];sd=(g*7.31)%40
        for n,(fr,sl) in enumerate(((62,2.2),(150,2.6),(270,3))): R=a['wide']*fr;b=noise(np.c_[q*R+sd+n*3,z*sl+sd],(1,1,1));out[n,j]=np.tanh((b-b.mean())/(b.std()+1e-6)*.9)
        ok[j]=True
    return out,ok
def wink(h):
    """на сколько градусов опускается верхнее веко, чтобы лечь на нижнее: у каждого своё (те же числа в Look.Winks)"""
    import mien,coifs,kin
    h=h.replace('folk_','').replace('hero_','');f=dict(mien.BASE);g=dict(coifs.FACES[h][1] if h in coifs.FACES else kin.FACES_[h][1] if h in kin.FACES_ else MORE.get(h,{}))
    if g.pop('fem',0): f.update(mien.FEM)
    f.update(g);return float(np.clip((f['lid']+f['low'])*f['eyes']+.5*abs(f['tilt'])+2.,26,47))
def marks(h,L,side,X,Y,n):
    """где отмеченные места лица на самой модели: считается из чисел, по которым mien.py её лепит"""
    import mien,coifs,kin
    h=h.replace('folk_','');f=dict(mien.BASE);g=dict(coifs.FACES[h][1] if h in coifs.FACES else kin.FACES_[h][1] if h in kin.FACES_ else MORE[h]);
    if g.pop('fem',0): f.update(mien.FEM)
    f.update(g);k=f['eyes'];top=f['lid']*k;bot=f['low']*k;t=f['tilt'];sl=f['slant'];B=lambda a,q,r=1.:mien.ball(1,a,q,mien.BALL*r)[:2]
    up=lambda a:top+a*sl*.10+t*.10*a/7.2;dn=lambda a:-bot+a*sl*.10
    br=lambda u:(.0145+.0530*u,1.7245+f['browy']+f['arch']*.0075*np.sin(np.pi*min(1,u*1.05))**1.2-.0045*u**3+np.tan(np.radians(t))*(u-.35)*.050)
    W=f['mouth']*.0265;y0=lambda u:mien.MOUTH+f['smile']*.0060*(u*u-.35)+f['smirk']*.0035*u*(side or 1);ns=f['nose'];far=lambda y:(np.percentile(np.abs(X)[(np.abs(Y-y)<4)&(n[:,2]>.30)],97)/1000 if ((np.abs(Y-y)<4)&(n[:,2]>.30)).sum()>9 else .08,y/1000)
    A=dict(eye_i=B(-68,(up(-68)+dn(-68))/2),eye_o=B(68,(up(68)+dn(68))/2),iris=B(-1.5,-1.5),lid_u=B(0,up(0),1.105),lid_l=B(0,dn(0),1.078),brow_i=br(0.),brow_m=br(.5),brow_o=br(1.),tip=(0,1.6575+f['tip']),base=(0,1.6485+f['tip']*.5),ala=(.0118*ns*f['bridge']+.0062*f['bridge'],1.6535),
        mouth_c=(W,y0(1)),mouth_m=(0,y0(0)),lip_t=(0,y0(0)+.0088*f['lips']*.72),lip_b=(0,y0(0)-.0108*f['lips']),chin=(0,1.5665-.014*f['long']),c1=far(1600),c2=far(1620),c3=far(1655),c4=far(1700),fore=(0,1.786),mid=(0,1.745),glab=(0,1.7245),bridge=(0,1.697))
    return np.array([(side*A[q][0]*1000,A[q][1]*1000,*v) for q,v in L['at'].items()])
MORE=dict(vikhr=dict(tilt=8,brow=1.25,nose=.95,rad=26.,lid=17.,low=14.,eyes=1.10))
def portrait(h):
    """картина и карта: где на ней кожа лица, а не волосы и фон"""
    im=np.asarray(Image.open(f'{HERE}/painted/p_{LANDS[h].get("of",h)}_1.png').convert('RGB'),float)/255;return im
def face(h,p,n,c):
    """цвет с портрета для точек лица и доля, с которой он ложится"""
    L=LANDS[h];q=head(p)*1000;X=-q[:,0];Y=q[:,1];side=L.get('side',-1);S=X if side==0 else side*np.abs(X)
    a=np.array(L['pts'],float) if 'pts' in L else marks(h,L,side,X,Y,n);f=RBFInterpolator(a[:,:2],a[:,2:],kernel='thin_plate_spline',smoothing=L.get('soft',2.));z=f(np.c_[S,Y]);im=portrait(h);H,W=im.shape[:2]
    # чего лица не касается (пряди на щеке, фон), то закрашиваем соседней кожей
    y,x=np.mgrid[0:H,0:W];hi=im.max(-1);sat=(hi-im.min(-1))/np.maximum(hi,.02);ok=np.ones((H,W))
    poly=L.get('face')
    from PIL import ImageDraw
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([tuple(v) for v in poly],fill=255);ok=np.asarray(m,float)/255
    cuts=list(L.get('cut',[]))
    if 'at' in L: A={k:np.array(v) for k,v in L['at'].items()};w_=(A['ala']-A['base'])*.42;cuts.append([A['base']-w_+(A['lip_t']-A['base'])*.10,A['base']+w_+(A['lip_t']-A['base'])*.10,A['base']+w_+(A['lip_t']-A['base'])*.86,A['base']-w_+(A['lip_t']-A['base'])*.86])
    for v in cuts: m=Image.new('L',(W,H),255);ImageDraw.Draw(m).polygon([tuple(t) for t in v],fill=0);ok*=np.asarray(m,float)/255
    ok=nd.gaussian_filter(nd.minimum_filter(ok,5),1.5);acc=im*ok[...,None];w=ok.copy();fill=im.copy();solid=ok>.98
    g=np.zeros_like(im);gw=np.zeros((H,W))
    for s_ in(6,18,50): b=nd.gaussian_filter(ok,s_);v=np.stack([nd.gaussian_filter(acc[...,i],s_) for i in range(3)],-1);k=np.clip(b*8,0,1)*(1-gw);g+=v/np.maximum(b,1e-4)[...,None]*k[...,None];gw+=k
    tone=np.median(im[ok>.98],0);g=g+tone*(1-gw)[...,None];im=im*ok[...,None]+g*(1-ok)[...,None]
    for v in L.get('bare',()):          # место под прядью закрашивается ровным тоном кожи, а не соседями
        m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([tuple(t) for t in v],fill=255);b=nd.gaussian_filter(np.asarray(m,float)/255,4)[...,None];im=im*(1-b)+tone*.97*b
    out=np.stack([nd.map_coordinates(im[...,i],[z[:,1],z[:,0]],order=1,mode='nearest') for i in range(3)],-1)
    zz=q[:,2];w=sm(.10,.42,n[:,2])*sm(L.get('low',1565),L.get('low',1565)+11,Y)*sm(108,86,np.abs(X))*sm(1812,1786,Y)*sm(15,40,zz-np.where(Y<1592,34*sm(1592,1580,Y),0));k=L.get('punch',1.12);return np.clip((out-tone)*k+tone,0,1),w,tone
def bone(head,name):
    """номер кости по имени из заголовка модели"""
    if head[:4]==b'EMS1': return -1
    o=4;o+=1+head[o]+8;n=head[o];o+=1
    for i in range(n):
        k=head[o];nm=head[o+1:o+1+k].decode();o+=1+k;o+=30+(28 if head[o+1]&2 else 0)
        if nm==name: return i
    return -1
def b2w(S,v,b): return ((S[v][...,:4]==b)*S[v][...,4:]).sum(-1).mean(-1)/255.          # доля кости в точке
LOCK=248          # метка волос в альфе точки: EmberLit кладёт на них шёлковый блеск
def paint(h):
    global PAD;PAD=1
    place(h)
    a,fa,ma=plain(file(h));b=None;folk=h.startswith('folk_')
    if os.path.exists(f'{RAW}/env/hat_{h}.bytes'): b,fb,mb=plain('env/hat_'+h)
    a['C']=retone('folk' if folk else h,a['C'],more=FOLK.get(h[5:],()) if folk else LOCKS.get(h,()));
    if h=='zola': a['C'][(a['C'][:,3]>180)&(a['C'][:,3]<200)&(hsv(a['C'][:,:3]/255.)[1]>.45)&(a['P'][:,1]*a['sc']<1.60)&(np.abs(a['P'][:,0]*a['sc'])>.04),3]=200          # накал прядей не должен попасть в метку кожи
    if h in HAIR: P=a['P']*a['sc'];supple(a,HAIR[h](*hsv(a['C'][:,:3]/255.),P,np.round(a['C'][:,3]).astype(int),np.zeros(len(P),bool)))
    P=a['P']*a['sc'];N=a['N'];C=a['C'];T=a['T'];na=len(P);ta=len(T);S=a['S']
    if b: b['C']=retone(h,b['C'],True)
    if b: P=np.vstack([P,b['P']*b['sc']]);N=np.vstack([N,b['N']]);C=np.vstack([C,b['C']]);T=np.vstack([T,b['T']+na]);S=np.vstack([S,np.tile([0]*S.shape[1],(len(b['P']),1))]) if len(S[0]) else S
    if h=='zola': C=C.copy();C[(C[:,3]>4)&(C[:,3]<60)&(np.round(C[:,3])!=51)&(head(P)[:,1]>1.80),:3]=(255,150,60)          # 51 — языки из licks.py: цвет у них свой
    if h in DUSK: C=C.copy();z_=C[:,3]==248;C[z_,:3]=C[z_,:3]*DUSK[h]
    if h=='folk_rada': C=C.copy();C[(C[:,3]>4)&(C[:,3]<60),:3]=(255,150,60)
    if h=='sever': C=C.copy();C[(C[:,3]>=140)&(C[:,3]<185),:3]=(190,228,250)          # лёд одного цвета: весь рисунок на листе, иначе пятна цвета точек проступают поверх него
    if h in STONE: C=C.copy();gem_=(np.round(C[:,3])==97)&(np.arange(len(P))>=na);C[gem_,:3]=STONE[h][0]          # камень на тюрбане: огранку рисует jewel, точкам нужен светлый цвет
    P=P.astype(float);x=P[T];m=x.mean(1);N=unit(N);lit=Light(P,N,T,stand(a,P,N,S));ray=lit.a[0][0];vis=lit.seen(32,12)
    lock=np.zeros(len(P),bool) if h not in HAIR else HAIR[h](*hsv(C[:,:3]/255.),P,np.round(C[:,3]).astype(int),np.arange(len(P))>=na)          # точки волос: у них в шейдере свой блеск
    wl=weld(P);cl=comps(wl,T);cv=np.zeros(len(P),int);cv[T.ravel()]=np.repeat(cl,3);pl=np.round(C[:,3])==(248 if folk or h in OUTLAWS else 255);z=np.bincount(cv,pl)+1e-9;lock=((np.bincount(cv,lock&pl)/z>.29)&(np.bincount(cv,(C[:,3]>248.5)&~pl,minlength=len(z))<1)&(np.bincount(cv,np.abs(C[:,3]-187.)<6,minlength=len(z))<.2*np.bincount(cv))&(np.bincount(cv,np.abs(P[:,0]),minlength=len(z))/(np.bincount(cv)+1e-9)<.45))[cv]&pl          # метка на весь локон: на стыке меток альфа прошла бы через металл
    wool=coats(h,P,T,cl);ring=np.zeros(len(T),bool)
    for q_ in wool: ring|=q_['tri']
    lock[T[ring].ravel()]=False
    ca=C[T].mean(1);q=head(m);skin=(np.abs(ca[:,3]-187)<6);fc=skin&(q[:,1]>1.56)&(q[:,2]>.0);grow=np.where((vis<.025)&~fc,.22,np.where(fc,3.7,np.where(lock[T].all(1),3.4,np.where(q[:,1]>1.60,1.7,1.))))
    if h=='sever': grow[((ca[:,3]>=140)&(ca[:,3]<185)&(q[:,1]>1.70))]=3.2          # грани венца и рёбра между ними
    if h in STONE: grow[gem_[T].all(1)]=4.5          # камню нужно место под огранку
    HL=tresses(P,T,lock[T].all(1)) if lock.any() else None;tube=np.zeros(len(T),bool)
    if HL and HL[2]:
        wp=np.zeros((wl.max()+1,3));wp[wl]=P;ls,lx,lw,lg,lf=locks(HL,wl,T,wp,len(P));tube=(lg[T]>=0).all(1)
        rest=np.where(~tube&~ring)[0];g_=grow[rest];ar=(np.linalg.norm(np.cross(x[rest,1]-x[rest,0],x[rest,2]-x[rest,0]),axis=1)/2*g_*g_).sum();hh=float(np.sqrt(SLAB[1]*ar/SLAB[0]));ww=hh*SLAB[0];base_=P.max(0)+[.5,0,0]
        P2=np.vstack([P,base_+np.array([[0,0,0],[ww,0,0],[ww,hh,0],[0,hh,0]])]);N2=np.vstack([N,np.tile([0,0,1.],(4,1))]);m_=len(P);T2=np.vstack([T[rest],[[m_,m_+1,m_+2],[m_,m_+2,m_+3]]]);np_=1+len(wool)
        for q_,z_ in enumerate(wool): w2=float(np.sqrt(z_['part']*ar*z_['asp']));h2=w2/z_['asp'];m4=len(P2);P2=np.vstack([P2,base_+[0,(hh+.5)*(q_+1),0]+np.array([[0,0,0],[w2,0,0],[w2,h2,0],[0,h2,0]])]);N2=np.vstack([N2,np.tile([0,0,1.],(4,1))]);T2=np.vstack([T2,[[m4,m4+1,m4+2],[m4,m4+2,m4+3]]])
        vm,ix2,uv,inf=unwrap(P2,N2,T2,np.r_[g_,np.ones(2*np_)]);sl=np.array([uv[np.where(vm==m_+q)[0][0]] for q in range(4*np_)]);ix2=ix2[:-2*np_];ours=vm<m_;assert ours[ix2].all();re_=np.cumsum(ours)-1;ix2=re_[ix2];vm=vm[ours];uv=uv[ours]
    else: rest=np.arange(len(T));vm,ix2,uv,inf=unwrap(P,N,T,grow)
    i,t,w=raster(uv,ix2);uv,inf,bits=crumbs(P[vm],N[vm],C[vm],ix2,uv,t,inf);src=vm[ix2[t]];t=rest[t]
    ix=np.zeros((len(T),3),int);ix[rest]=ix2
    if tube.any():          # точки прядей: окно плашки у каждой пряди своё
        lv=np.unique(T[tube]);X0,Xa,Xb=sl[0]*SIZE,(sl[1]-sl[0])*SIZE,(sl[3]-sl[0])*SIZE;wa,wb=np.linalg.norm(Xa),np.linalg.norm(Xb);fu=lf[lv];win=np.where(fu,np.clip(lw[lv]*DENSE*.7,14,wa*FUR*.6),np.clip(lw[lv]*DENSE,36,wa*.5));off=np.where(fu,wa*(1-FUR)+4,3)+((lg[lv]*.618034)%1.)*(np.where(fu,wa*FUR,wa*(1-FUR))-win-7);pa=(off+(lx[lv]*.5+.5)*win)/wa;pb=(3+ls[lv]*(wb-6))/wb
        luv=(X0+pa[:,None]*Xa+pb[:,None]*Xb)/SIZE;to=np.zeros(len(P),int);to[lv]=len(vm)+np.arange(len(lv));ix[tube]=to[T[tube]];vm=np.r_[vm,lv];uv=np.vstack([uv,luv]);print('   прядей',len(HL[2]),'треугольников',int(tube.sum()),'плашка',int(wa),int(wb))
    for q_,z_ in enumerate(wool):          # плашки с шерстью: у воротника повторяется вокруг шеи, у бороды одна
        o_=4*(q_+1);Y0,Ya,Yb=sl[o_]*SIZE,(sl[o_+1]-sl[o_])*SIZE,(sl[o_+3]-sl[o_])*SIZE;ya,yb=np.linalg.norm(Ya),np.linalg.norm(Yb);R_=T[z_['tri']];ky=np.c_[R_.ravel(),z_['k'].repeat(3)+100];_,fi,iv=np.unique(ky,axis=0,return_index=True,return_inverse=True)
        ix[z_['tri']]=(len(vm)+iv.ravel()).reshape(-1,3);rv=R_.ravel()[fi];U_=z_['uv'].reshape(-1,2)[fi];vm=np.r_[vm,rv];uv=np.vstack([uv,(Y0+U_[:,:1]*Ya+U_[:,1:]*Yb)/SIZE]);lf[rv]=True;z_.update(at=(Y0,Ya,Yb,ya,yb),pts=rv);print('   плашка шерсти',int(ya),int(yb))
    p=(P[src]*w[...,None]).sum(1);nn=unit((N[src]*w[...,None]).sum(1));c=(C[src][...,:3]*w[...,None]).sum(1)/255;al=np.round(C[src[:,0],3]).astype(int)
    # треугольники развёртки идут в том же порядке, что и были
    sv=vis>.02;mv=np.zeros(wl.max()+1,bool);mv[wl[T[sv]].ravel()]=True;sv|=mv[wl[T]].any(1)          # соседей видимого тоже красим: в глубине складки ткани оставались светлые прямоугольники
    lb=bone(a['head'],'Lids')
    if lb>=0: sv|=b2w(S,T,lb)>.5          # верх века в покое спрятан, но выезжает при моргании: без краски там оставалось светлое пятно
    v=sv[t];see=v|((np.abs(al-187)<6)&(head(p)[:,1]>1.56)&(nn[:,2]>.05));print(h,inf,'точек',len(vm),'из',len(P),'закрашено',len(i),'видно',int(see.sum()))
    o=np.ones((len(p),3))*c
    idx=np.where(see)[0];p=p[idx];nn=nn[idx];c0=c[idx];al=al[idx];tt=t[idx]
    far=lit.at(src[idx],w[idx],20,.34,1);near=lit.at(src[idx],w[idx],14,.035,2);bulge=1-shade(ray,p-nn*.0015,-nn,12,.012,off=.0,seed=3)          # bulge: доля лучей внутрь тела, что вылетели наружу: у кромок велика
    k=kinds(c0,al,p[:,1],h);y=p[:,1];q=head(p);ice=(h=='sever')&(al>=140)&(al<185);k[ice]=6          # светящийся лёд раньше красили как кожу: метки рядом
    D=flow(P,N,T);E=edges(P,T,C,N);de,_=cKDTree(E).query(p,workers=2)
    hair=np.zeros(len(p),bool) if h not in HAIR else HAIR[h](*hsv(c0),p,al,src[idx][:,0]>=na)
    hair|=lock[src[idx]].all(1);k[hair]=5;silk=muffler.worn(file(h),P)[src[idx]].all(1)&~hair;k[silk]=0;print('   ткань',int(silk.sum()));col=c0.copy();big=fbm(p,5.,3);mid=fbm(p,23.,3);fine=fbm(p,110.,2)
    up=nn[:,1]*.5+.5;light=.80+.34*up          # нарисованный свет: сверху светлее
    # --- ткань: складки сверху вниз, волокно, потёртые края
    f=k==0;fold=fbm(p,(17,2.6,17),3);weave=fbm(p,(420,90,420),1);col[f]=mix(col,col*(1+.34*fold[:,None]+.12*big[:,None]+.10*weave[:,None]),1.)[f]
    if silk.any():          # шарф: широкие мазки поперёк складки, тонкая нить, гребни выгоревшие
        j=silk;an=np.arctan2(p[:,2],p[:,0])*.13;v_=np.c_[an*.9,y,np.full(len(p),.3)];br=fbm(v_,(30,95,1),3);th=fbm(v_,(520,150,1),1)+fbm(v_,(150,620,1),1);l_=c0.mean(1)/max(np.percentile(c0[j].mean(1),92),.05)
        col[j]=(c0*(1+.20*br+.10*big+.07*th)[:,None])[j];col[j]=mix(col,np.clip(col*1.12+.035,0,1),sm(.05,.55,br)*sm(.70,1.,l_)*.7)[j]
    # --- кожаные вещи: крупное зерно, трещинки, светлые потёртости
    f=k==4;crack=np.abs(fbm(p,60.,3));col[f]=(col*(1+.22*big+.30*mid+.16*fine)[:,None]*(1-.26*sm(.07,.0,crack))[:,None])[f]
    # --- пламя: у корня светлое, к концам рыжее и алое
    f=(al>4)&(al<60)&(q[:,1]>1.74)
    if h=='zola' and f.any(): ra=unit(q[:,[0,2]]+[0,.004]);side=np.abs(nn[:,0]*ra[:,1]-nn[:,2]*ra[:,0]);t=np.clip((q[:,1]-1.815)/.150,0,1.3)*.80+.42*side**2+.16*fbm(p,(30,8,30),3)-.06;fire=mix(mix(np.tile([1.,.70,.20],(len(p),1)),np.tile([1.,.36,.03],(len(p),1)),sm(.12,.52,t)),np.tile([.72,.09,.01],(len(p),1)),sm(.52,1.05,t));col[f]=fire[f]
    if h=='folk_rada' and ((al>4)&(al<60)).any():          # пламя факела: высота считается вдоль его собственной оси
        f=(al>4)&(al<60);o_=p[f].mean(0);ax=np.linalg.svd(p[f][::7]-o_,full_matrices=False)[2][0];ax=ax*np.sign((ax*(o_-p[al>=60][np.argmin(np.linalg.norm(p[al>=60]-o_,axis=1))])).sum() or 1);ht=(p-o_)@ax;lo,hi=np.percentile(ht[f],(1,99.5));ra=unit(p-o_-ht[:,None]*ax);side=np.linalg.norm(np.cross(nn,ra),axis=1);t=np.clip((ht-lo)/(hi-lo),0,1.1)*.90+.34*side**2+.14*fbm(p,(26,26,26),3)-.10
        fire=mix(mix(np.tile([1.,.78,.30],(len(p),1)),np.tile([1.,.42,.05],(len(p),1)),sm(.10,.50,t)),np.tile([.80,.12,.02],(len(p),1)),sm(.50,1.05,t));col[f]=fire[f]
    glass=[]
    if h=='grom':          # рога: кольца роста неровными штрихами и тонкие жилы вдоль, как на портрете
        f=(q[:,1]>1.735)&(np.abs(q[:,0])>.150)&(al!=250);j=np.where(f)[0]
        if len(j):
            H_=np.array([(.122,1.790,0),(.160,1.795,0),(.192,1.804,0),(.222,1.830,.004),(.244,1.862,.010),(.252,1.902,.018),(.250,1.944,.026),(.240,1.972,.033),(.222,1.996,.040)]);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H_,axis=0),axis=1))];z_=np.linspace(0,L_[-1],200);H2=np.stack([np.interp(z_,L_,H_[:,i]) for i in range(3)],1);u_=q[j]*1.;u_[:,0]=np.abs(u_[:,0]);d_,i_=cKDTree(H2).query(u_);s_=z_[i_];r_=u_-H2[i_];an=np.arctan2(r_[:,2],r_[:,0]*.5+r_[:,1]*.5);t=s_/.0150+.22*np.sin(an*2+s_*60)+.25*fbm(u_,30.,2);e_=np.abs(t-np.round(t));w_=sm(-.10,.25,fbm(np.c_[u_[:,:2]*.4,u_[:,2:]*2.2]+np.round(t)[:,None]*.37,34.,2))
            col[j]=col[j]*(1-.40*np.exp(-(e_/.085)**2)*w_*sm(.06,.11,s_))[:,None]*(1+.10*np.sin(an*9+2*fbm(u_,20.,2)))[:,None];print('   рога',len(j))
    if h=='voron':          # стёкла очков: сверху темнее, снизу отсвет, блик; маска в трещинах
        H_,S_,V_=hsv(c0);f=(q[:,1]>1.60)&(H_>18)&(H_<44)&(S_>.60)&(q[:,2]>.05)&(al!=250)&(np.abs(p[:,0])<.12)&(np.abs(p[:,0])>.02)
        for sd in(-1,1):
            j=np.where(f&(al<200)&(p[:,0]*sd>0))[0]          # только само стекло, без золотой оправы: по ней середина уезжала
            print('   стекло',len(j))
            if len(j)<30: continue
            c_=np.median(p[j],0);u_=(p[j]-c_)*[-1,1,1];r_=np.percentile(np.hypot(u_[:,0],u_[:,1]),92);u_=u_/r_;t=np.clip(.5-.5*u_[:,1]+.10*mid[j],0,1);g=mix(np.tile(hexc(0x4A2404),(len(j),1)),np.tile(hexc(0xE8921C),(len(j),1)),sm(.08,.62,t));g=mix(g,np.tile(hexc(0xFFE07A),(len(j),1)),sm(.60,.98,t)*sm(1.,.55,np.hypot(u_[:,0],u_[:,1])));g=g*(1-.45*sm(.72,1.05,np.hypot(u_[:,0],u_[:,1])))[:,None];g=mix(g,np.tile([1.,.96,.80],(len(j),1)),sm(.26,.15,np.hypot(u_[:,0]+.28,u_[:,1]-.34))+.6*sm(.13,.05,np.hypot(u_[:,0]-.22,u_[:,1]+.30))+.35*sm(.12,.0,np.abs(np.hypot(u_[:,0],u_[:,1])-.68))*sm(.2,-.6,u_[:,1]));col[j]=g;glass.append((j,g))
        f=(q[:,1]>1.58)&(S_<.34)&(V_>.45)&(q[:,2]>.02);d_=np.full(len(p),9.);w_=.0016*fbm(p,90.,2);[np.minimum(d_,seg2(q[:,0]+w_,q[:,1]+w_,A_,B_),out=d_) for L_ in CRACKS for A_,B_ in zip(L_[:-1],L_[1:])];cr=sm(.0017,.0005,d_);li=sm(.0016,.0006,np.abs(d_-.0026));col[f]=(col*(1-.62*cr+.10*li)[:,None]*(1+.04*mid+.03*fine)[:,None])[f]
    if ice.any(): import frostwork;col[ice]=frostwork.paint(q[ice],y[ice],nn[ice],al[ice],bulge[ice]);a_=col.copy()          # лёд: чистые грани, светлые жилы и рёбра (версия 391)
    f=(k==3);col[f]=(col*(1+.16*big+.22*mid+.10*fine)[:,None])[f]
    drake=(k==3)&(q[:,1]>1.60)&(c0[:,0]>1.9*c0[:,1]) if h=='bulat' else np.zeros(len(p),bool)          # голова дракона Булата
    if drake.any(): import scutes;col[drake]=scutes.lizard(q[drake],nn[drake],c0[drake],bulge[drake]);print('   шкура дракона',int(drake.sum()))
    # --- металл: пятна, царапины, тёмная патина в углах
    f=k==2;col[f]=smelt.metal(p[f],nn[f],c0[f],seed=len(h)*7)
    # --- волосы
    if hair.any():
        W=np.where(hair)[0];wd=D[src[idx][W]];wd=wd*np.sign((wd*wd[:,:1]).sum(-1,keepdims=True));dd=unit((wd*w[idx][W][...,None]).sum(1));g1,g2=strands(p[W],dd,P,D,None);s_=.62*g1+.55*g2;(t1,t2,t3),tb=along(tresses(P,T,lock[T].all(1)),p[W],src[idx][W],w[idx][W],tt[W]);print('   трубок',round(float(tb.mean()),2));A_=STRAND.get(h,1.);s_=np.where(tb,np.tanh(.50*A_*t1+.85*t2+.65*t3-.10),s_);pale=sm(.45,.80,col[W].max(1))*sm(.45,.20,1-col[W].min(1)/np.maximum(col[W].max(1),.02));b_=col[W]*(1+(np.where(tb,.50,.34)-np.where(tb,.20,.16)*pale)*A_*s_)[:,None];b_=tint(b_,np.clip(1+(.4-.2*pale)*A_*s_,0,1),(.24,.32,.66) if h=='sever' else (.62,.24,.32));top=sm(.30,.95,s_)*.42*(.4+.6*A_);sat_=1-col[W].min(1)/np.maximum(col[W].max(1),.02);hl=np.clip(col[W]*(1.42+.18*sat_)[:,None]+np.array([.13,.10,.07])*((1-.75*sm(.35,.75,sat_))*(.35+.65*sm(.12,.40,col[W].max(1))))[:,None],0,1);col[W]=mix(b_,hl,top)      # у ярких волос блик своего цвета, белёсый только у седых
    # --- кожа
    f=k==1;col[f]=(col*(1+.06*mid+.05*fine)[:,None])[f]
    # края: у светлого кромка протёрта, в углах грязь; между двумя цветами тёмная линия
    wear=sm(.30,.62,bulge);kk=np.isin(k,(2,3,4));col=np.where(kk[:,None],mix(col,np.clip(col*1.5+.10,0,1),wear*np.where(k==2,.75,.42)*(.55+.45*sm(-.3,.4,mid))),col);col=np.where((k==0)[:,None],mix(col,np.clip(col*1.22+.03,0,1),wear*.40),col)
    seam=np.exp(-(de/.0032)**2)*np.where((k==1)|(k==5),.0,np.where(silk,.12,.42));col=col*(1-seam[:,None])
    ao=np.clip(far*1.12,0,1)**.85*.62+.38;ac=np.clip(near*1.18,0,1)**1.1*.52+.48;air=np.where(hair,AIRY.get(h,0.),np.where(silk,.34,0.));air=np.maximum(air,.8*((k==0)&(np.abs(p[:,0])>.13)&(np.abs(p[:,0])<.46)&(y>1.25))) if h=='sever' else air;air=np.maximum(air,.85*((k<2)&(y>1.690)&(np.abs(p[:,0])<.10))) if h=='veresk' else air;air=np.maximum(air,.55*drake+.45*((k==2)&(y<1.45)&(y>1.05)&(np.abs(p[:,0])<.2))) if h=='bulat' else air;air=np.maximum(air,.92*((k!=1)&(y>1.475)&(y<1.685)&(q[:,2]>.07)&(np.abs(p[:,0])<.125))) if h=='vikhr' else air          # рука с чакрамом и нос давали на платке тёмное пятно с одной стороны
    if h=='voron': S3=1-c0.min(1)/np.maximum(c0.max(1),.02);air=np.maximum(air,.78*((c0.min(1)>.45)&(S3<.34)&(y>1.50)&(y<1.90)&(q[:,2]>-.02)))          # кость маски без грязных разводов: тень от клюва даёт сама сцена
    ao=ao+(1-ao)*air;ac=ac+(1-ac)*air*.6;sh_=ao*ac*np.clip(light,0,1.12);bone_=(h=='voron')&(c0.min(1)>.30)&(1-c0.min(1)/np.maximum(c0.max(1),.02)<.34)&(y>1.50)&(y<1.92)&(q[:,2]>-.02);sh_=np.where(bone_,.90+.10*np.clip(sh_,0,1),sh_);b_=np.median(col[bone_],0) if bone_.any() else 0;col[bone_]=((col*.35+.65*b_)*(1-.38*cr)[:,None])[bone_] if bone_.any() else col[bone_];was=col;col=tint(col,sh_)
    if silk.any(): w_=np.clip(was,.02,1)**1.55;w_=w_/w_.mean(1,keepdims=True)*was.mean(1,keepdims=True);col[silk]=(mix(w_,was,sm(.45,.95,sh_))*sh_[:,None])[silk]          # тень ткани гуще цветом, а не серая
    if h=='sever' and hair.any(): L_=col[hair].mean(1);col[hair]=mix(col[hair]*[.62,.84,1.22]+[.03,.06,.12],col[hair],sm(.18,.74,L_));L_=col[hair].mean(1);col[hair]=mix(col[hair],np.array([.36,.44,.60])+col[hair]*.35,sm(.46,.14,L_)*.85)      # седина в тени голубая, а не чёрная
    # --- лицо
    if h in LANDS:
        fc=(k==1)&(q[:,1]>1.54);j=np.where(fc)[0];pc,pw,tone=face(h,p[j],nn[j],c0[j]);base=np.median(c0[(k==1)&(near>.7)],0);gain=LANDS[h].get('gain',1.12);gain=np.array(gain) if isinstance(gain,list) else gain          # списком: свет сцены окрашивает кожу, поправка по каналам
        if h in HIDE:          # лицо жителя: тени, морщины и румянец с портрета героя, но в своём цвете кожи
            L_=LANDS[h];r=pc/np.maximum(tone,.02);g=r.mean(1,keepdims=True);r=(g+(r-g)*L_.get('hue',.7))*np.minimum(1,L_.get('top',1.35)/np.maximum(g,.02));tone=hexc(HIDE[h]);ok_=pw>.6;import mien;e_=sm(*((.0315,.0275) if L_.get('of')=='sever' else (.0270,.0225)),np.linalg.norm(np.c_[np.abs(q[j][:,0]),q[j][:,1:]]-mien.EYE,axis=1));o_=pc*gain;rr=np.hypot(np.abs(q[j][:,0])-mien.EYE[0],q[j][:,1]-mien.EYE[1]);o_=mix(o_,o_.mean(1,keepdims=True)*tone/tone.mean(),sm(.0145,.0175,rr)*sm(-.01,.05,o_[:,2]-o_[:,0])*.85);pc=mix(tone*r/max(.2,np.percentile(r.mean(1)[ok_],62)),o_,e_);gain=1.          # сам глаз остаётся с портрета: радужка не сереет
        if h=='veresk':          # лоб под полями: на портрете он в полутени, а в игре поля дают свою тень, вдвоём выходило черно
            from scipy.spatial import cKDTree as KD_;up_=q[j][:,1]>1.685;u_=np.where(up_)[0];B_=KD_(q[j][u_]);m_=pc[u_].mean(1);o_=np.array([np.percentile(m_[i_],60) for i_ in B_.query(q[j][u_],160)[1]]);r=np.clip(tone.mean()*.94/np.maximum(o_,.02),1,3.);print('   лоб',r.min().round(2),np.median(r).round(2),r.max().round(2),'вес',np.median(pw[u_]).round(2));d_=m_/np.maximum(o_,.02);g_=sm(1.722,1.737,q[j][u_,1])*(.30+.62*sm(.62,.92,d_));x_=pc[u_]*(1+(r-1)*g_)[:,None];w_=(g_*sm(1.05,1.9,r)*sm(.70,.95,d_)*.55)[:,None];pc[u_]=mix(x_,x_.mean(1,keepdims=True)*tone/tone.mean(),w_[:,0])
        f=np.where(k==1)[0];r=np.clip(tone*gain/base,.5,1.6);col[f]=np.clip(col[f]*r,0,1);soft=np.clip(ao[j]*.35+.65,0,1);soft=soft+(1-soft)*AIRY.get(h,0.);col[j]=mix(col[j],np.clip(pc*gain,0,1)*soft[:,None],pw)
        # верх века спрятан под бровью и виден, только когда герой моргает: там чистая кожа, а не бровь с портрета
        import mien;lb=bone(a['head'],'Lids');wl=(b2w(S,src[idx][j],lb)>.5) if lb>=0 else np.zeros(len(j),bool);e_=mien.EYE*np.c_[np.sign(p[j][:,0]),np.ones((len(j),2))];r_=q[j]-e_;el=np.degrees(np.arctan2(r_[:,1],r_[:,2]));kl=sm(24,36,el)*wl;rn_=np.linalg.norm(r_,axis=1)/mien.BALL;ring_=(rn_>1.32)&(rn_<1.95)&~wl&(pw>.5);g_=col[j][ring_];g_=g_[g_.mean(1)>np.percentile(g_.mean(1),62)];sd_=np.sign(p[j][:,0]);ro_=r_*np.c_[sd_,np.ones((len(j),2))];out_=~wl&(rn_>1.16)&(rn_<2.3)&(pw>.3);lid=col[j].copy();lid[wl]=eyelid(np.median(g_,0),col[j][wl],ro_[wl],el[wl],wl[wl],(ro_[out_],col[j][out_]),wink(h));kl=sm(25,38,el)*wl;col[j]=mix(col[j],lid,kl);print('   веки',int((kl>.5).sum()))
        import coifs          # у героинь под носом мягкая тень, а не тёмное пятно
        if h in coifs.FACES: Q=q[j]*1000;e_=sm(20,12,np.abs(Q[:,0]))*sm(1634,1640,Q[:,1])*sm(1666,1656,Q[:,1]);T_=np.clip(tone*gain,0,1)*[.74,.66,.64];col[j]=mix(col[j],np.maximum(col[j],T_),e_)
        if h=='sever':          # радужка светлее: под бровями и венцом она тонула в тени, а на портрете глаза ледяные
            e_=mien.EYE*np.c_[np.sign(q[j][:,0]),np.ones((len(j),2))];rr=np.hypot(q[j][:,0]-e_[:,0],q[j][:,1]-e_[:,1]);w_=sm(.0165,.0120,rr)*(np.linalg.norm(q[j]-e_,axis=1)<.0315);c_=col[j];col[j]=mix(c_,np.clip(c_*[1.48,1.44,1.62]+np.array([.02,.04,.08])*sm(.10,.25,c_.mean(1))[:,None],0,1),w_);print('   радужка',int((w_>.5).sum()))
    # то, что светится, остаётся чистым: грязь и тени на нём гасят свет
    if ice.any(): col[ice]=mix(col,np.clip(a_,0,1),.6)[ice]
    f=(al<60)&(h not in('voron','folk_rada'))&((h!='zola')|(q[:,1]<1.74)|(al==51));col[f]=(c0*(1+.10*mid)[:,None])[f]
    for j,g in glass: col[j]=np.clip(g*1.08,0,1)          # янтарные стёкла светятся, тень полей на них не ложится
    if h in STONE: f=(al==97)&(p[:,1]>1.70);col[f]=jewel(p[f],nn[f],*STONE[h][1:]);print('   камень',int(f.sum()))
    if h=='bulat':          # глаз дракона горит целиком, без зрачка: белый жар в середине, рыжий край
        c_=np.c_[np.sign(q[:,0])*drakehelm.EYE[0],np.tile([drakehelm.EYE[1]-.001,drakehelm.EYE[2]],(len(q),1))];d_=q-c_;ax=np.c_[np.sign(q[:,0])*.66,np.tile([.26,-.70],(len(q),1))];ax/=np.linalg.norm(ax,axis=1)[:,None];u_=(d_*ax).sum(1);v_=d_[:,1]-u_*ax[:,1];r_=np.hypot(u_/.0325,v_/.0145)
        eye_=mix(mix(np.tile(hexc(0xFFF8C8),(len(q),1)),np.tile(hexc(0xFFB424),(len(q),1)),sm(.12,.52,r_)),np.tile(hexc(0xE8540A),(len(q),1)),sm(.50,.98,r_));f=(al<60)&(np.linalg.norm(d_,axis=1)<.055);col[f]=eye_[f];print('   глаз',int(f.sum()))
    # с высоты боя рисунок не должен быть темнее самой краски: средняя светлота вещей возвращается на место, контраст остаётся
    tail_=np.zeros(len(p),bool)
    if h=='lisa':          # свой хвост: волоски вдоль и тёплая тень, см. foxtail.py
        import foxtail;Q_=np.load(f'{RAW}/skin/feathers/tail_lisa.npy')*np.r_[np.tile([-1,1,1],3),1,1];H_,S_,V_=hsv(c0);tail_=(al>=254)&(p[:,2]<-.09)&(foxtail.find(p,Q_)[3]<1.5)&((H_<48)|(S_<.2));e_=.58+.42*(ao*ac)[tail_];col[tail_]=np.clip(foxtail.painted(p[tail_],c0[tail_],Q_)*(e_/e_.mean())[:,None]**np.array([.8,1.1,1.25]),0,1);print('   на хвосте точек',int(tail_.sum()))
    if h=='lisa':          # мех ушей на капюшоне: так же, по осям из vixen.py
        Q_=np.load(f'{RAW}/skin/feathers/ears_lisa.npy')*np.r_[np.tile([-1,1,1],3),1,1];qe=head(p);r_=foxtail.find(qe,Q_)[3];ear_=(al>=254)&(qe[:,1]>1.765)&(r_<1.9)&(src[idx][:,0]>=na)&~hair;ear_&=(np.bincount(cl)[cl]<30)[tt];e_=.55+.45*(ao*ac)[ear_];col[ear_]=np.clip(foxtail.painted(qe[ear_],c0[ear_],Q_)*(e_/e_.mean())[:,None]**np.array([.85,1.05,1.15]),0,1);print('   на ушах точек',int(ear_.sum()));tail_=tail_|ear_
    f=(k!=1)&(al>240)&~tail_;m0=c0[f].mean(1).mean();m1=col[f].mean(1).mean();print('   светлота',round(m1/m0,3));col[f]=np.clip(col[f]*(1.02*m0/m1),0,1)
    o[idx]=col;ratio=np.clip(o/np.maximum(2*c,.02),0,1);img=np.full((SIZE*SIZE,3),.5);img[i]=ratio;ok=np.zeros(SIZE*SIZE,bool);ok[i]=True
    if tube.any():
        yy,xx=np.mgrid[0:SIZE,0:SIZE]+.5;d_=np.c_[xx.ravel(),yy.ravel()]-X0;pa=(d_@Xa)/(wa*wa);pb=(d_@Xb)/(wb*wb);j=np.where((pa>-2/wa)&(pa<1+2/wa)&(pb>-2/wb)&(pb<1+2/wb))[0];hl_=lv[~lf[lv]];hc=np.median(C[hl_ if len(hl_) else lv][:,:3],0)/255.;r_=comb(pa[j]*wa,np.clip(pb[j],0,1),None,hc,STRAND.get(h,1.),h=='sever',SOFT.get(h,1.),DEEP.get(h,(.62,.24,.32)))/np.maximum(2*hc,.02);fr_=pa[j]>1-FUR;r_[~fr_]*=.52/r_[~fr_].mean();rf=nap(pa[j][fr_]*wa,np.clip(pb[j][fr_],0,1),h=='sever');r_[fr_]=rf*.52/rf.mean();img[j]=np.clip(r_,0,1);ok[j]=True
        for z_ in wool:
            Y0,Ya,Yb,ya,yb=z_['at'];E_=z_['edge'];d_=np.c_[xx.ravel(),yy.ravel()]-Y0;pa=(d_@Ya)/(ya*ya);pb=(d_@Yb)/(yb*yb);j=np.where((pa>-2/ya)&(pa<1+2/ya)&(pb>-2/yb)&(pb<1+2/yb))[0];tw,th=int(round(ya/(1+2*E_))),int(round(yb));tl=z_['draw'](tw,th,h=='sever');u_=(np.clip(pa[j],0,1)*(1+2*E_)-E_)*tw-.5;v_=np.clip(pb[j],0,1)*th-.5
            img[j]=np.clip(np.stack([nd.map_coordinates(tl[...,q],[v_,u_],order=1,mode='grid-wrap') for q in range(3)],-1)*.47,0,1);ok[j]=True;lv=np.unique(np.r_[lv,z_['pts']])
        tube=tube|ring
        if h=='sever':          # свет сцены тёплый, а седина на портрете холодная
            M_=np.zeros(SIZE*SIZE,bool)
            for q0,qa,qb in [(X0,Xa,Xb)]+[z_['at'][:3] for z_ in wool]: d_=np.c_[xx.ravel(),yy.ravel()]-q0;M_|=((t1:=(d_@qa)/(qa@qa))>-.01)&(t1<1.01)&((t2:=(d_@qb)/(qb@qb))>-.01)&(t2<1.01)
            img[M_]=np.clip(img[M_]*[.90,1.,1.11],0,1)
        # свет и тень прядей лежат в цвете точек: на общей плашке им места нет
        wv=weld(P)[lv];tv=np.zeros(len(P),int);tv[T[tube].ravel()]=np.repeat(np.where(tube)[0],3);co=(T[tv[lv]]==lv[:,None]).astype(float);co/=co.sum(1,keepdims=True);fa_=lit.at(T[tv[lv]],co,20,.34,1);ne_=lit.at(T[tv[lv]],co,14,.035,2);ao_=np.clip(fa_*1.12,0,1)**.85*.62+.38;ac_=np.clip(ne_*1.18,0,1)**1.1*.52+.48;ai=np.maximum(AIRY.get(h,0.),np.where(lf[lv],.72,0.));ao_=ao_+(1-ao_)*ai;ac_=ac_+(1-ac_)*ai*.6;s_=np.bincount(wv,ao_*ac_*np.clip(.80+.34*(N[lv,1]*.5+.5),0,1.12),minlength=wv.max()+1)/np.maximum(np.bincount(wv,minlength=wv.max()+1),1)
        cc=tint(C[lv][:,:3]/255.,s_[wv],*(((.24,.32,.66),) if h=='sever' else ()));cc*=(C[lv][:,:3].mean()/255.)/cc.mean();C=C.copy();C[lv,:3]=np.clip(cc*255,0,255);a['C']=C[:na].copy()
        if b: b['C']=C[na:].copy()
    img=spread(img.reshape(SIZE,SIZE,3),ok.reshape(SIZE,SIZE));uv,over=melt(img,ok.reshape(SIZE,SIZE),uv,C[vm],bits);print('   крошек в цвете точек',len(over))
    if HL and HL[2]: lock=lock&~lf[:len(lock)]          # короткий мех не блестит, как шёлк
    a['C']=np.where((np.arange(4)==3)&lock[:na,None],LOCK,a['C']).astype(a['C'].dtype)
    if b: b['C']=np.where((np.arange(4)==3)&lock[na:,None],LOCK,b['C']).astype(b['C'].dtype)
    print('   волос',int(lock.sum()))
    return dict(a=a,b=b,fa=fa,ma=ma,fb=b and fb,mb=b and mb,vm=vm,ix=ix,uv=uv,na=na,ta=ta,img=img,over=over)
def quilting(u,v,cell=.030):
    """стёганая кожа: ромбы со стороной cell, возвращает множитель светлоты. u и v — метры по поверхности, v вверх"""
    a,b=(u+v)/cell,(u-v)/cell;da,db=a-np.round(a),b-np.round(b);lo=np.minimum(np.abs(da),np.abs(db));up=(da*np.sign(1)-db)          # up: где в ромбе верх
    return (.66+.46*sm(.02,.34,lo)+.16*np.clip(up,-1,1)*sm(.05,.2,lo))*(1-.50*sm(.075,.03,lo))
def hsv(c):
    """тон в градусах, насыщенность, светлота"""
    r,g,b=np.asarray(c,float).T;v=np.maximum(np.maximum(r,g),b);d=v-np.minimum(np.minimum(r,g),b);e=np.maximum(d,1e-6);H=np.where(v==r,((g-b)/e)%6,np.where(v==g,(b-r)/e+2,(r-g)/e+4))*60;return H,d/np.maximum(v,1e-3),v
def rgb(H,S,V): q=lambda n:(lambda k:V-V*S*np.clip(np.minimum(k,4-k),0,1))((n+H/60)%6);return np.stack([q(5),q(3),q(1)],-1)
def retone(h,C,hat=False,more=()):
    """краски модели ближе к портрету: TONES[герой] — строки (тон от, до, насыщенность от, до, сдвиг тона, множитель насыщенности, множитель светлоты, где). Кожу не трогает"""
    if not len(C): return C
    H,S,V=hsv(C[:,:3]/255.);al=np.round(C[:,3]).astype(int);free=(np.abs(al-187)>5)&(al>=240);dh=np.zeros(len(C));ks=np.ones(len(C));kv=np.ones(len(C))
    for a,b,s0,s1,h_,s_,v_,w in TONES.get(h,())+EVERY+tuple(more):
        d=(H-(a+b)/2+180)%360-180;half=((b-a)%360)/2;k=sm(half+5,half-1,np.abs(d) if half<179 else np.zeros(len(C)))*sm(s0-.05,s0+.03,S)*sm(s1+.05,s1-.03,S)*free*(1 if w is None else float(hat) if w=='hat' else (al==250) if w=='metal' else (al!=250) if w=='soft' else (al==251) if w=='gloss' else (al==255))
        dh+=h_*k;ks*=1+(s_-1)*k;kv*=1+(v_-1)*k
    o=C.copy();o[:,:3]=np.clip(np.round(255*rgb((H+dh)%360,np.clip(S*ks,0,1),np.clip(V*kv,0,1))),0,255);return o
EVERY=((28,60,.45,1.01,-7,.90,.70,'metal'),)          # золото на портретах старое, а не лимонное
STRAND=dict(bandit=.55,robber=.55,hunter=.55,bowman=.55,chief=.40,raider=.50,folk_miron=.34,folk_savva=.34,folk_toivo=.55,folk_kuzma=.40,folk_rada=.50,folk_marta=.55,folk_zarina=.55,sever=.34,iskra=.55,klyk=.85,lisa=.60,veresk=.50,yara=.70,zola=.45,mara=.40,grom=.60)          # насколько резко прорисованы волоски на прядях-листах: форму там держит сама лепка
SOFT=dict(bandit=.50,robber=.50,hunter=.50,bowman=.50,chief=.50,raider=.50,folk_miron=.55,folk_savva=.55,folk_toivo=.50,folk_kuzma=.50,folk_rada=.50,folk_marta=.50,folk_zarina=.50,sever=.34,veresk=.30,iskra=.34,grom=.40,lisa=.34,zola=.34,mara=.32,klyk=.60,yara=.55)          # мягкость волосков: у этих героев на портретах волосы гладкие, с широким бликом
DEEP=dict(folk_miron=(.62,.58,.52),folk_savva=(.56,.55,.56),sever=(.50,.64,.86),veresk=(.54,.42,.22),mara=(.36,.30,.62))          # золотые волосы в тени остаются золотыми, а не коричневыми
AIRY=dict(bandit=.5,robber=.5,hunter=.5,bowman=.5,chief=.3,raider=.5,folk_miron=.80,folk_savva=.80,folk_toivo=.5,folk_kuzma=.1,folk_rada=.5,folk_marta=.5,folk_zarina=.5,grom=.40,iskra=.45,veresk=.75,sever=.85,klyk=.35,zola=.75,lisa=.60)          # насколько светлеют тени в волосах: под шляпой и венцом локоны не должны становиться чёрными
LOCKS=dict(klyk=((0,50,.05,1.01,-2,.86,.66,'gloss'),),iskra=((0,32,.35,1.01,-2,1.02,.56,'gloss'),),yara=((0,32,.35,1.01,-3,1.02,.60,'gloss'),(0,26,.20,.50,-2,.95,.62,'cloth')),veresk=((24,52,.45,1.01,0,1.04,1.30,'soft'),),mara=((236,288,.18,.42,-4,.92,.80,'soft'),))          # только сам герой, без звёздных нарядов: волосы под шляпой светлее
DUSK=dict(folk_kuzma=.48,chief=.55,raider=.82,hunter=.8)          # чёрная борода остаётся чёрной
HIDE=dict(bandit=0xF0B488,robber=0xF0B488,hunter=0xECB086,bowman=0xF2BC92,chief=0xE8A674,raider=0xF4C09A,folk_miron=0xE89E78,folk_savva=0xDCA284,folk_toivo=0xE09C78,folk_kuzma=0xD08C64,folk_zarina=0xC07A54)          # цвет кожи жителей, чьё лицо взято у героя с другим цветом кожи
FOLK=dict(      # жители: каждому свои поправки поверх общих TONES['folk']
    miron=((12,34,.45,.75,0,1.05,.90,'cloth'),(58,112,.20,1.01,-2,.84,.74,None),(20,44,.45,1.01,-3,.74,.90,'soft')),
    marta=((38,62,.70,1.01,0,1.,.92,None),(8,28,.72,1.01,-2,.96,.88,'soft')),
    toivo=((20,50,.50,1.01,-9,.98,.78,'soft'),),
    zarina=((316,344,.45,1.01,10,1.02,.68,'cloth'),(38,66,.30,1.01,-8,1.05,.80,None),(165,195,.40,1.01,4,.92,.80,None)),
    kuzma=((26,46,.60,1.01,-4,.92,.84,'soft'),),
    savva=((262,300,.30,1.01,-4,.92,.80,None),(110,165,.08,.60,-6,1.25,.92,None)))
PLATES=dict(grom=((180,250,-1,.40,0,1.,.70,'metal'),))          # только звёздный наряд: наплечники под прямым светом, им нужна сталь темнее
TONES=dict(
    folk=((40,62,.60,1.01,-10,.90,.76,'soft'),(345,367,.60,1.01,-3,.96,.74,None),(186,218,.40,1.01,10,.94,.68,None)),          # жители: охра вместо лимона, багровый вместо алого, синий глубже
    iskra=((205,240,.35,1.01,-3,.92,.60,None),(290,335,.08,.45,60,1.55,.86,'cloth'),(28,55,.50,1.01,-5,.92,.80,'soft'),(0,24,.60,1.01,0,1.06,1.02,'cloth')),
    lisa=((8,36,.55,1.01,-1,1.08,1.36,'hat'),(23,38,.60,1.01,-3,.92,.84,'soft'),(95,165,.20,1.01,-34,1.05,.74,None),(4,22,.60,1.01,-3,.98,.80,'cloth')),
    grom=((180,250,-1,.40,0,1.,.70,'hat'),(180,250,-1,.40,0,1.,.74,'metal'),(28,58,.50,1.01,-5,.95,.82,'metal'),(190,240,.40,1.01,3,.95,.82,'soft'),(8,27,.60,1.01,-6,1.0,.74,'cloth')),
    klyk=((335,370,.40,1.01,6,1.04,.68,None),(285,341,.02,.34,0,.40,.80,'cloth'),(343,372,.16,.38,14,1.45,.84,'cloth')),
    yara=((150,190,.40,1.01,2,.95,.80,'soft'),(20,55,-1,.40,0,.95,.92,'cloth')),
    vikhr=((20,60,.05,.50,-2,1.0,.90,'cloth'),(20,60,.05,.50,0,.62,1.20,'hat'),(210,250,.40,1.01,1,1.02,.68,None)),
    zola=((180,360,-1,.40,0,1.,1.10,'hat'),(180,360,-1,.40,0,1.,.50,'metal'),(352,382,.60,1.01,-9,1.04,.52,'cloth'),(352,374,.50,1.01,-4,1.02,.66,None),(300,350,.20,1.01,24,1.22,.80,'cloth')),
    bulat=((345,372,.50,1.01,0,.98,.76,None),(372,384,.50,1.01,-9,1.,.78,'cloth')),
    mara=((220,290,-1,.32,0,1.,.70,'metal'),(235,285,.36,1.01,8,1.05,.80,'cloth')),
    voron=((195,245,.30,1.01,0,.88,.56,None),(26,50,.60,1.01,-4,.98,.84,'soft')),
    veresk=((250,292,.30,1.01,-7,.97,.68,'cloth'),(250,292,.30,1.01,-6,.98,.80,'hat'),(125,165,.20,1.01,0,.60,.86,None),(28,50,.50,1.01,-8,.94,1.04,'soft'),(299,330,.10,1.01,-26,1.15,1.60,'hat')),
    sever=((186,199,.45,1.01,14,.96,.74,'cloth'),(199,212,.45,1.01,6,.96,.82,'cloth'),(185,215,.26,1.01,16,.85,1.3,'metal')))
# где волосы и мех: по ним рисунок идёт прядями. H, S, V — цвет, p — место, al — метка, hat — это шапка
HAIR=dict(
    iskra=lambda H,S,V,p,al,hat:(al==255)&(H<26)&(S>.42)&(p[:,1]>1.05),
    lisa=lambda H,S,V,p,al,hat:(al==255)&~hat&((H<27)&(S>.48)&(p[:,1]>1.17)|(H<50)&(S<.5)&(p[:,1]>1.15)&(p[:,1]<1.4)&(p[:,2]>.06)),
    grom=lambda H,S,V,p,al,hat:(al==255)&~hat&(H<42)&(S>.55)&(p[:,1]>1.15),
    klyk=lambda H,S,V,p,al,hat:(al==255)&(((S<.32)&~((S>.12)&(V>.045))&(p[:,1]>1.545))|((S<.30)&(V>.22)&(p[:,1]>1.32)&(p[:,1]<1.62))),
    vikhr=lambda H,S,V,p,al,hat:(al==255)&~hat&(V<.20)&((H>290)|(H<20))&(p[:,1]>1.60)&(p[:,2]<.085),
    yara=lambda H,S,V,p,al,hat:(al==255)&(V<.45)&((H>300)|(H<20))&(p[:,1]>1.02),
    zola=lambda H,S,V,p,al,hat:(al==255)&(S<.24)&(V>.12)&(p[:,1]>1.0),
    mara=lambda H,S,V,p,al,hat:(al==255)&~hat&(S<.42)&(V>.30)&(p[:,1]>1.02)&((p[:,2]<-.06)|(p[:,1]>1.24)&(np.abs(p[:,0])>.05)|(p[:,1]>1.70)),
    veresk=lambda H,S,V,p,al,hat:(al==255)&~hat&(H>24)&(H<54)&(S>.40)&(p[:,1]>1.08),
    sever=lambda H,S,V,p,al,hat:(al==255)&~hat&(S<.34)&(V>.17)&(p[:,1]>1.0))
HAIR.update({'folk_'+x:lambda H,S,V,p,al,hat:al==248 for x in VILLAGE})
HAIR.update({x:lambda H,S,V,p,al,hat:al==248 for x in OUTLAWS})
def split(m,vm,ix,first,over=None):
    """та же модель, только точки на швах развёртки раздвоены"""
    order=np.unique(ix);new=np.full(ix.max()+1 if len(ix) else 1,-1);new[order]=np.arange(len(order));v=vm[order]-first;C=m['C'][v].copy()
    for i,q in enumerate(order.tolist() if over else ()):
        if q in over: C[i,:3]=over[q]
    return dict(P=m['P'][v],N=m['N'][v],C=C,S=m['S'][v] if m['k'] else m['S'][:0].reshape(len(v) if 0 else 0,0),T=new[ix]),order
def store(r):
    os.makedirs(RAW+'/skin',exist_ok=True);os.makedirs(GAME,exist_ok=True)
    for m,f,mk,name,rng,first in((r['a'],r['fa'],r['ma'],None,slice(0,r['ta']),0),(r['b'],r['fb'],r['mb'],None,slice(r['ta'],None),r['na'])):
        if m is None: continue
        s,order=split(m,r['vm'],r['ix'][rng],first,r['over']);S=s['S'] if m['k'] else np.zeros((len(s['P']),0),int);open(f,'wb').write(m['head']+lean.pack(s['P'],m['sc'],s['N'],s['C'],S,s['T'])+m['rest']);open(mk,'w').write(hashlib.md5(open(f,'rb').read()).hexdigest())
        (np.clip(np.round(r['uv'][order]*65535),1,65535)).astype('<u2').tofile(f"{RAW}/skin/{os.path.basename(f)[:-6]}.uv")
def game(h):
    """лист для игры: слева герой с шапкой, справа его наряды за звёзды из kit.py"""
    a=f'{RAW}/skin/hero_{h}.jpg';b=f'{RAW}/skin/star_{h}.jpg';im=Image.new('RGB',(2*SIZE,SIZE),(128,128,128))
    for i,f in enumerate((a,b)):
        if os.path.exists(f): im.paste(Image.open(f),(i*SIZE,0))
    os.makedirs(GAME,exist_ok=True);im.save(f'{GAME}/hero_{h}.jpg',quality=78,subsampling=0)
def main(h):
    import hem;n=file(h);f=f'{RAW}/{n}.bytes';mark=f'{RAW}/skin/plain/{n}.md5';ours=os.path.exists(mark) and open(mark).read()==hashlib.md5(open(f,'rb').read()).hexdigest()          # уже расписанная: смотрим на её чистую копию
    if not hem.sewn(n,mark[:-4]+'.bytes' if ours else f): raise SystemExit(f'{n}: сначала hem.py и lean.py again, иначе нога в бою проходит сквозь подол')
    r=paint(h);store(r);import thin;print(thin.safe(file(h)),thin.safe('hat_'+h) if r['b'] is not None else '');im=Image.fromarray((r['img']*255+.5).astype(np.uint8));im.save(f'{RAW}/skin/{file(h)}.jpg',quality=95,subsampling=0);im.save(f'{GAME}/{h}.jpg',quality=80,subsampling=0) if h.startswith('folk_') or h in OUTLAWS else game(h)
if __name__=='__main__':
    for h in sys.argv[1:]: main(h)
