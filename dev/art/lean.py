"""Облегчает готовые модели бойцов и зверей и дописывает в их файлы две копии: лёгкую для слабых телефонов и силуэт для теней.
Скалам и постройкам дописывает только силуэт. Вершины, которые отличаются нормалью или цветом на неразличимую глазом малость, сливаются: их становится почти вдвое меньше."""
import struct,sys,os,glob,ctypes
import numpy as np,meshoptimizer as mo
from meshoptimizer._loader import lib
from sculpt import corner_normals
from concurrent.futures import ProcessPoolExecutor
SMOOTH=np.cos(np.radians(16));TONE=7
def parse(b):
    """заголовок со скелетом, число костей на вершину (0 у вещей), поверхность"""
    if b[:4]==b'EMS1': o=8;k=0
    else:
        o=4;o+=1+b[o]+8;n=b[o];o+=1;k=4
        for _ in range(n): o+=1+b[o];o+=30+(28 if b[o+1]&2 else 0)
    return b[:o],k,*surface(b,o,k)
def surface(b,o,k):
    n,sc=struct.unpack_from('<If',b,o);o+=8;P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3).astype(int);o+=n*6;N=np.frombuffer(b,'i1',n*3,o).reshape(-1,3)/127.;o+=n*3;C=np.frombuffer(b,'u1',n*4,o).reshape(-1,4).astype(int);o+=n*4
    S=np.frombuffer(b,'u1',n*8,o).reshape(2,n,4).transpose(1,0,2).reshape(n,8).astype(int) if k else np.zeros((n,0),int);o+=n*8 if k else 0
    t,=struct.unpack_from('<I',b,o);o+=4;return P,sc,N,C,S,np.frombuffer(b,'<u2',t,o).reshape(-1,3).astype(int),o+t*2
def merge(P,sc,N,C,S,T):
    """сливает почти одинаковые вершины одного места"""
    L=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);F=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]).astype(float);A=np.zeros(len(P))
    for i in range(3): np.add.at(A,T[:,i],np.linalg.norm(F,axis=1)+1e-6)
    _,place=np.unique(np.c_[P,S],axis=0,return_inverse=True);place=place.ravel();by=np.lexsort((-A,place));new=np.empty(len(P),int);out=[];i=0;m=len(P)
    while i<m:
        j=i
        while j<m and place[by[j]]==place[by[i]]: j+=1
        group=[]
        for v in by[i:j]:
            for g in group:
                if C[g[0],3]==C[v,3] and L[g[0]]@L[v]>=SMOOTH and np.abs(C[g[0],:3]-C[v,:3]).max()<=TONE: g.append(v);break
            else: group.append([v])
        for g in group: new[g]=len(out);out.append(g)
        i=j
    f=[g[0] for g in out];n=np.array([(L[g]*A[g,None]).sum(0) for g in out]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    c=np.array([np.round((C[g]*A[g,None]).sum(0)/A[g].sum()) for g in out]).astype(int);return P[f],sc,n,c,S[f],new[T]
def weld(P,S,C=None,tone=26):
    """номера вершин после слияния по месту; если дан цвет, резкая граница цветов остаётся швом"""
    _,place=np.unique(np.c_[P,S],axis=0,return_inverse=True);place=place.ravel()
    if C is None: return place
    by=np.argsort(place,kind='stable');new=np.empty(len(P),int);n=0;i=0
    while i<len(P):
        j=i
        while j<len(P) and place[by[j]]==place[by[i]]: j+=1
        group=[]
        for v in by[i:j]:
            for g,c in group:
                if abs(c[3]-C[v,3])<40 and np.abs(c[:3]-C[v,:3]).max()<=tone: new[v]=g;break
            else: group.append((n,C[v]));new[v]=n;n+=1
        i=j
    return new
def first(w): _,i=np.unique(w,return_index=True);return i
def flatless(T): return T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
U=ctypes.POINTER(ctypes.c_uint);Fl=ctypes.POINTER(ctypes.c_float);Z=ctypes.c_size_t
SIMPLIFY=lib.meshopt_simplifyWithAttributes;SIMPLIFY.restype=Z;SIMPLIFY.argtypes=[U,U,Z,Fl,Z,Z,Fl,Z,Fl,Z,ctypes.c_void_p,Z,ctypes.c_float,ctypes.c_uint,Fl]
def fewer(V,T,goal,err,color=None,opts=0,keen=.35,bend=.3):
    """упрощает сетку, вершины остаются на своих местах, поэтому кости и цвета у них прежние. keen — насколько беречь переходы цвета, bend — сгибы (их метки идут столбцами после цвета)"""
    T=T.astype(np.uint32).ravel();V=V.astype(np.float32);out=np.zeros(T.size,np.uint32);K=np.zeros((len(V),3),np.float32) if color is None else np.ascontiguousarray(color,np.float32);m=K.shape[1];w=np.array([0 if color is None else keen]*3+[bend]*(m-3),np.float32)
    n=SIMPLIFY(out.ctypes.data_as(U),T.ctypes.data_as(U),T.size,V.ctypes.data_as(Fl),len(V),12,K.ctypes.data_as(Fl),4*m,w.ctypes.data_as(Fl),m,None,goal*3,err,opts,None)
    return out[:n].reshape(-1,3).astype(int)
def pieces(T,n):
    """номера треугольников каждого отдельного куска: головы, лука, пряжки и так далее"""
    par=np.arange(n)
    def root(x):
        while par[x]!=x: par[x]=par[par[x]];x=par[x]
        return x
    for a,b,c in T: a=root(a);par[root(b)]=a;par[root(c)]=a
    g=np.array([root(a) for a in T[:,0]]);return [np.nonzero(g==r)[0] for r in np.unique(g)]
def paired(p,same=None,which=False):
    """одна сторона двусторонней ткани, у которой каждый треугольник повторён с оборота; у всего остального None"""
    _,i=np.unique(np.sort(p if same is None else same[p],1),axis=0,return_index=True);return np.sort(i) if which else p[np.sort(i)] if len(p)>12 and len(i)<len(p)*.6 else None
def whole(q):
    """одна сторона полотна: соседние треугольники обходятся в одну сторону"""
    from collections import defaultdict,deque
    q=q.copy();E=defaultdict(list)
    for i,t in enumerate(q):
        for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): E[min(a,b),max(a,b)].append(i)
    seen=np.zeros(len(q),bool)
    for s in range(len(q)):
        if seen[s]: continue
        seen[s]=True;D=deque([s])
        while D:
            i=D.popleft();t=q[i]
            for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):
                for j in E[min(a,b),max(a,b)]:
                    if seen[j]: continue
                    u=q[j];same_=any((u[k],u[(k+1)%3])==(a,b) for k in range(3));seen[j]=True;D.append(j)
                    if same_: q[j]=u[::-1]
    return q
def thin(V,p):
    """средняя толщина куска: у ткани, перьев и крыльев она мала"""
    a,b,c=(V[p[:,i]] for i in range(3));k=np.cross(b-a,c-a);return abs(np.einsum('ij,ij->i',a-V[p[0,0]],k).sum())/max(np.linalg.norm(k,axis=1).sum(),1e-9)
def near(P,N,T,q,n,least=.35):
    """нормали лёгкой копии: из прежних нормалей в той же точке берётся ближайшая к новой грани. Гладкое остаётся гладким, а ребро ребром"""
    _,w=np.unique(np.vstack([P,q]),axis=0,return_inverse=True);w=w.ravel();a=np.unique(T);o=a[np.argsort(w[a],kind='stable')];k=w[o];L=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);r=n.copy();x=np.searchsorted(k,w[len(P):]);y=np.searchsorted(k,w[len(P):],'right')
    for i,(b,e) in enumerate(zip(x,y)):
        if e>b:
            g=L[o[b:e]];d=g@n[i];j=d.argmax()
            if d[j]>least: r[i]=g[j]
    return r
def folds(S):
    """три числа, по которым видно, какие кости держат точку: где они разные, там ткань сгибается, и точки там нужны"""
    code=np.random.RandomState(5).normal(size=(256,3));code/=np.linalg.norm(code,axis=1,keepdims=True);return (code[S[:,:4]]*(S[:,4:,None]/255)).sum(1)
def light(P,sc,N,C,S,T,height,share=.42,keen=1.1,slack=.008,cloth=False,horns=False,least=24):
    """копия для толпы и слабых телефонов: треугольников втрое меньше, границы цветов на месте. cloth — у модели есть полы и юбки, которым надо сгибаться на бёдрах"""
    T0=T;w=weld(P,S,C);f=first(w);A=np.zeros(len(f));K=np.zeros((len(f),4));np.add.at(K,w,C);np.add.at(A,w,1);K/=A[:,None];V=P[f]*sc;look=np.c_[K[:,:3]/255,folds(S[f])] if cloth else K[:,:3]/255;T=flatless(w[T]);t=[];same=weld(P,S)[f]
    # куски ищем по местам, а упрощаем с цветными швами
    for i in pieces(same[T],same.max()+1):
        p=T[i];size=np.ptp(V[np.unique(p)],axis=0).max()
        if size<.012*height and len(T)>600: continue
        flat=thin(V,p)<.013*height;q=paired(p,same)
        if q is not None:       # ткань с двух сторон: упрощаем одну сторону, вторая её повторяет, иначе полотно рвётся
            back=np.delete(p,paired(p,same,True),0)
            if len(back) and np.abs(K[np.unique(q)].mean(0)-K[np.unique(back)].mean(0)).max()>14: t.append(p);continue       # подкладка другого цвета
            q=whole(q);q=fewer(V,q,max(12,int(len(q)*.8)),.006,look,keen=keen) if len(q)>16 else q;t.append(np.vstack([q,q[:,::-1]]));continue
        if horns and 100<len(p)<300 and size>.15*height: t.append(fewer(V,p,int(len(p)*.75),.004,look,keen=keen));continue       # рог из редкой сетки выглядит надломленным
        t.append(fewer(V,p,max(least,int(len(p)*(.5 if flat and least>9 else share))),.006 if flat and least>9 else slack,look,keen=keen) if len(p)>least else p)
    u,t=np.unique(np.vstack(t),return_inverse=True);t=t.reshape(-1,3);V=V[u]
    n=corner_normals(V,t,np.full(len(t),46.));i=t.reshape(-1);q=P[f][u][i];N2=near(P,N,T0,q,n.reshape(-1,3))
    return merge(q,sc,N2,np.round(K[u][i]).astype(int),S[f][u][i],np.arange(len(i)).reshape(-1,3))
def silhouette(P,sc,S,T,height,share=.075):
    """силуэт для карты теней: только места и кости. Чуть утоплен, чтобы не затенять освещённую сторону самого бойца"""
    w=weld(P,S);f=first(w);V=P[f]*sc;T=flatless(w[T]);t=[];n=np.zeros_like(V);deep=np.zeros(len(V))
    if height>3: share*=1.6          # боссы велики, и на экране они по одному
    for i in pieces(T,len(f)):
        p=T[i];size=np.ptp(V[np.unique(p)],axis=0);flat=thin(V,p)
        if size.max()<.045*height and len(p)<len(T)*.1: continue       # заклёпок и пряжек в тени не видно
        q=paired(p)
        if q is not None:       # плащ и флаг: одна сторона и её оборот, иначе в тени дыры
            if len(q)>10: q=fewer(V,whole(q),max(10,int(len(q)*share*3)),.02)
            q=np.vstack([q,q[:,::-1]]);t.append(q);continue
        wide=flat<.013*height and size.max()>.3*height;least=40 if wide else 12     # плащ и крыло не должны стянуться в нитку
        o=fewer(V,p,max(least,int(len(p)*(share*3 if flat<.013*height else share))),.02 if wide else .12) if len(p)>least else p;t.append(o);deep[np.unique(o)]=min(.006*height,flat*.5)
    t=np.vstack(t);F=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])
    for i in range(3): np.add.at(n,t[:,i],F)
    V=V-n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)*deep[:,None];u,t=np.unique(t,return_inverse=True)
    return np.round(V[u]/sc).astype(int),S[f][u],t.reshape(-1,3)
def pack(P,sc,N,C,S,T):
    b=struct.pack('<If',len(P),sc)+P.astype('<i2').tobytes()
    if N is not None: b+=np.round(np.clip(N,-1,1)*127).astype('i1').tobytes()+C.astype('u1').tobytes()
    if S.shape[1]: b+=S[:,:4].astype('u1').tobytes()+S[:,4:].astype('u1').tobytes()
    return b+struct.pack('<I',T.size)+T.astype('<u2').tobytes()
def hair(P,S,T):
    """пряди, чешуйки и завитки из fur.py: отдельные кусочки в два треугольника, лента волос в четыре шапочка из пяти-семи, клок из шести или из девяти"""
    w=weld(P,S);q=w[T];o=[p for p in pieces(q,w.max()+1) if len(p) in(2,4,5,6,7,9) and len(np.unique(q[p])) in((len(p)+2,) if len(p)<5 else (len(p)+1,len(p)+2) if len(p)==6 else (len(p)+1,))];return o if len(o)>=60 else []
def trident(P,p):
    """клок из plush.tuft для лёгкой копии: те же три конца, но пять граней вместо девяти"""
    _,g=np.unique(P[p].reshape(-1,3),axis=0,return_inverse=True);g=g.reshape(-1,3);at={int(a):int(b) for a,b in zip(g.ravel(),p.ravel())};t=[set(x.tolist()) for x in g];one=lambda x:at[min(x)]
    try: v3=t[0]&t[1]&t[7];v0=(t[0]&t[1])-v3;v2=t[0]&t[4];v4=t[2]&t[6];v7=t[4]-t[3];v9=t[6]-t[5];v8=t[8]-t[7];a,b,c,d,e,f,h=map(one,(v0,v2,v3,v4,v7,v9,v8))
    except (ValueError,IndexError): return p
    o=np.array([[a,b,c],[a,c,d],[b,e,c],[c,f,d],[b,h,d]]);r=[at[int(x)] for x in g[0]];i=r.index(a);return o if r[(i+1)%3]==b else o[:,::-1]
def tufts(P,sc,N,C,S,T,locks,every=3,k=1.35):
    """для лёгкой копии: каждая третья прядь, зато крупнее. Растёт от корня, а корень самый тёмный"""
    o=[]
    for p in locks[::every]:
        u,t=np.unique(trident(P,T[p]) if len(p)==9 else T[p],return_inverse=True);r=P[u[C[u,:3].sum(1).argmin()]] if len(p)<5 else P[u].mean(0);o.append((np.clip(np.round(r+(P[u]-r)*k),-32700,32700).astype(int),N[u],C[u],S[u],t.reshape(-1,3)))
    n=np.cumsum([0]+[len(x[0]) for x in o]);return np.vstack([x[0] for x in o]),sc,np.vstack([x[1] for x in o]),np.vstack([x[2] for x in o]),np.vstack([x[3] for x in o]),np.vstack([x[4]+n[i] for i,x in enumerate(o)])
FULL='beetle lavabeetle gravebeetle turtle sandturtle lavaturtle boneturtle salamander varan rider'.split()     # рисунок на них держится на плавном цвете, и упрощать их надо бережнее
def lean(path,again=False,to=None,**opts):
    """again — копии уже дописаны, но их надо сделать заново из полной сетки"""
    b=open(path,'rb').read();h,k,P,sc,N,C,S,T,end=parse(b)
    if (end<len(b))!=again: return None
    fluff=sum(len(x)==9 for x in hair(P,S,T));few=len(T)-4*fluff-(1500 if fluff else 0)       # пушистый клок в лёгкой копии считается за пять граней
    name=os.path.basename(path)[:-6];rich=dict(share=.46 if name in FULL else .42,keen=1.1,cloth=b'UpperLeg.L' in h,horns=name in('goat','ram','ashgoat'));rich.update(dict(least=5,share=.34,slack=.05) if name.startswith('hen') and name[3:4].isdigit() else {});rich.update(opts);thick=dict(every=1,k=1.) if (few<6200 and '/env/' not in path) or name=='rider' else dict(every=2,k=1.2)     # у мелкого зверя вся чешуя и шерсть, у больших каждая вторая прядь, зато крупнее
    tall=np.ptp(P[:,1])*sc;a=(P,sc,N,C,S,T) if again else merge(P,sc,N,C,S,T);locks=hair(P,S,T);B=np.delete(T,np.concatenate(locks),0) if locks else T;l=light(P,sc,N,C,S,B,tall,**rich);Q,W,t=silhouette(P,sc,S,B,tall)
    if '/env/' not in path:       # третья сетка бойца рисуется до четырёх раз за кадр, поэтому у неё точный счёт
        import dusk;g=dusk.goal(name)
        if len(t)>g*1.06: Q,W,t=dusk.slim(Q,sc,W,t,g)
    if locks: x=merge(*tufts(P,sc,N,C,S,T,locks,**thick));l=tuple(np.vstack([l[i],x[i]+(len(l[0]) if i==5 else 0)]) if i!=1 else sc for i in range(6))
    open(to or path,'wb').write(h+pack(*a)+pack(*l)+pack(Q,sc,None,None,W,t));return os.path.basename(path)[:-6],len(P),len(a[0]),len(T),len(l[0]),len(l[5]),len(Q),len(t)
# предметы, которые Scenery склеивает в большие куски: им нужна только копия для теней, у деревьев её делает shades.py
STILL='summit pier wyrm block rock grey snowrock tent column basalt lavarock charred obsidian ribs dskull tower booty yurt scrapwall icewood ragwall kiln cart palisade grate wall root statue mammoth shrine grave deadtree gravewall crypt chapel ruin bonefence portal wagon hay signpost well lamp minecart blocks crane sledge cairn snowman awning obelisk anvil chains hearse coffins house shed board barrels jars garden den claw hive menhir dolmen icethrone frozen icefan colossus stela clutch trove nest pike bonethrone pyre court sandwall post pot'.split()
def bald(P,sc,T,least=.25):
    """треугольники без мелких листочков мха: в тени камня их не видно"""
    _,w=np.unique(P,axis=0,return_inverse=True);w=w.ravel();n=np.bincount(w[T].ravel(),minlength=w.max()+1);solo=(n[w[T]]<=2).all(1);size=np.linalg.norm(np.ptp(P[T]*sc,axis=1),axis=1);return T[~(solo&(size<least))]
def still(path):
    b=open(path,'rb').read();h,k,P,sc,N,C,S,T,end=parse(b)
    if end<len(b): return None
    F=T[P[T][:,:,1].max(1)*sc>.08] if 'summit' in path else T      # ровный пол тени не отбрасывает
    a=merge(P,sc,N,C,S,T);Q,W,t=silhouette(P,sc,S,bald(P,sc,F),np.ptp(P,axis=0).max()*sc,.2 if len(F)>500 else .4);none=np.zeros((0,3),int)
    open(path,'wb').write(h+pack(*a)+pack(none,sc,none,np.zeros((0,4),int),np.zeros((0,0),int),none)+pack(Q,sc,None,None,W,t));return os.path.basename(path)[:-6],len(P),len(a[0]),len(T),0,0,len(Q),len(t)
def every(out):
    """бойцы и звери со скелетом, вещи, которые надевают на героев, и неподвижные предметы"""
    L=[p for p in glob.glob(out+'/*.bytes') if open(p,'rb').read(4)==b'EMM2' and not os.path.basename(p).startswith('soul_')];E=[p for p in glob.glob(out+'/env/*.bytes') if os.path.basename(p)[:-7] in STILL]
    return sorted(L)+sorted(glob.glob(out+'/env/gear_*.bytes')+glob.glob(out+'/env/star_*.bytes')+glob.glob(out+'/env/wear_*.bytes')+glob.glob(out+'/env/hen?_*.bytes')+glob.glob(out+'/env/hat_*.bytes')+glob.glob(out+'/env/under_*.bytes'))+sorted(E)
def one(p): return (still if os.path.basename(p)[:-7] in STILL and '/env/' in p else lean)(p)
if __name__=='__main__':
    # lean.py [ИМЕНА] дописывает копии туда, где их нет; lean.py again [ИМЕНА] делает их заново у бойцов, зверей и надетых вещей
    out=os.environ.get('OUT','out');A=sys.argv[1:];again=A[:1]==['again'];A=A[again:]
    L=[f'{out}/{n}.bytes' for n in A] or [p for p in every(out) if not again or os.path.basename(p)[:-7] not in STILL or '/env/' not in p]
    with ProcessPoolExecutor(4) as ex: r=[x for x in(ex.map(lean,L,[True]*len(L)) if again else ex.map(one,L)) if x]
    print('облегчено:',', '.join(f'{n} {a}>{b} вершин, {c} треуг., лёгкая {d}/{e}, тень {f}/{g}' for n,a,b,c,d,e,f,g in r))
