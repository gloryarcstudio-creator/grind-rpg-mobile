"""Лёгкие двойники деревьев, камней и прочего для теней: в карте теней не видно, сколько на дереве листьев.
Читает готовые модели из env и пишет рядом NAME_s: листьев впятеро меньше, но они крупнее, остальное упрощено.
Кроны считать до trim.py: он прореживает клубки, и они перестают узнаваться.
Двойник чуть меньше самой модели, иначе он затенял бы её освещённую сторону."""
import struct,sys,os,glob
import numpy as np,fast_simplification
from collections import defaultdict
OUT=os.environ.get('OUT','out')+'/env'
NAMES=[f'{n}{i}' for n,k in(('tree',5),('pine',2),('snowpine',2),('bush',3),('stump',1),('palm',2),('cactus',2),('thorn',3),('sandrock',2),('pillar',1),('willow',1),('yew',2)) for i in range(k)]
def read(p):
    b=open(p,'rb').read();h,vc,sc=struct.unpack_from('<fIf',b,4);o=16;v=np.frombuffer(b,'<i2',vc*3,o).reshape(-1,3)*sc;o+=vc*6;n=np.frombuffer(b,'i1',vc*3,o).reshape(-1,3)/127.;o+=vc*3;c=np.frombuffer(b,'u1',vc*4,o).reshape(-1,4);o+=vc*4;ic,=struct.unpack_from('<I',b,o);t=np.frombuffer(b,'<u2',ic,o+4).reshape(-1,3).astype(int);return b[:4],h,v,n,c,t
def write(p,mg,h,v,n,c,t):
    sc=np.abs(v).max()/32000;open(p,'wb').write(mg+struct.pack('<fIf',h,len(v),sc)+np.round(v/sc).astype('<i2').tobytes()+np.round(np.clip(n,-1,1)*127).astype('i1').tobytes()+c.astype('u1').tobytes()+struct.pack('<I',t.size)+t.astype('<u2').tobytes())
def fir(v,c,rings=9,sides=13):
    """ель: зубчатый конус по очертаниям, вершины через одну утоплены"""
    top=v[:,1].max();low=np.quantile(v[:,1],.12);r=np.hypot(v[:,0],v[:,2]);V=[];T=[]
    for i in range(rings):
        a,b=low+(top-low)*i/rings,low+(top-low)*(i+1)/rings;q=(v[:,1]>=a)&(v[:,1]<b);R=np.quantile(r[q],.97) if q.any() else .1
        for j in range(sides): t=2*np.pi*(j+.5*(i%2))/sides;k=R*(1.04 if j%2 else .74);V.append((np.cos(t)*k,a,np.sin(t)*k))
        V.append((0,min(top,b+(b-a)*.9),0));o=i*(sides+1);T+=[(o+(j+1)%sides,o+j,o+sides) for j in range(sides)]
    o=len(V)
    for y in(0,low+.2): V+=[(np.cos(t)*.13,y,np.sin(t)*.13) for t in np.arange(4)*np.pi/2]
    for j in range(4): a,b=o+j,o+(j+1)%4;T+=[(a,a+4,b),(b,a+4,b+4)]
    V=np.array(V);s=V[:,1]/top;return V,np.array(T),np.c_[np.full((len(V),3),90),255-(255-np.quantile(c[:,3],.2))*s]
def shade(name,keep=.2):
    mg,h,v,n,c,t=read(f'{OUT}/{name}.bytes')
    if 'pine' in name: V,T,C=fir(v,c);write(f'{OUT}/{name}_s.bytes',mg,h,V,np.tile([0,1.,0],(len(V),1)),np.round(C),T);return name,len(t),len(T)
    # вершины с одним местом считаем одной: так находятся отдельные куски
    _,w=np.unique(np.round(v,4),axis=0,return_inverse=True);w=w.ravel();par=np.arange(w.max()+1)
    def root(x):
        while par[x]!=x: par[x]=par[par[x]];x=par[x]
        return x
    for a,b_,d in w[t]:
        r=root(a)
        for q in(b_,d): par[root(q)]=r
    parts=defaultdict(list)
    for i,f in enumerate(t): parts[root(w[f[0]])].append(i)
    V=[];C=[];T=[];o=0;rng=np.random.default_rng(5);leaves=[p for p in parts.values() if len(p)<=4]
    puffs=sum(len(p)==20 for p in parts.values())>12;keep=.07 if puffs else keep;few=len(leaves)<40;pick=set(range(len(leaves))) if few else set(rng.permutation(len(leaves))[:int(len(leaves)*keep)].tolist());k=1 if few else 1.9 if puffs else (1/keep)**.5*.82
    def put(vv,ff,al):
        nonlocal o
        V.append(vv);C.append(np.c_[np.full((len(vv),3),90),np.full(len(vv),al)]);T.append(ff+o);o+=len(vv)
    for i,p in enumerate(leaves):
        if i not in pick: continue
        f=t[p];j=np.unique(f)
        if len(f)==4 and len(j)==6: j=j[[0,2,3,4]];q=v[j];m=q.mean(0);put(m+(q-m)*k,np.array([[0,1,2],[0,2,3]]),c[j,3].mean());continue      # лист из foil: в тени хватит ромба
        u,inv=np.unique(w[f],return_inverse=True);first=np.array([np.argmax(w==x) for x in u]);q=v[first];m=q.mean(0);put(m+(q-m)*k,inv.reshape(-1,3),c[first,3].mean())
    for p in parts.values():
        if len(p)<=4: continue
        f=t[p];u,inv=np.unique(w[f],return_inverse=True);first=np.array([np.argmax(w==x) for x in u]);q=v[first];ff=inv.reshape(-1,3);size=np.ptp(q,axis=0).max()
        if size<(.3 if len(ff)<=14 else .12): continue      # иглы и прочая мелочь в тени не видны
        if puffs and len(ff)==20:                           # клубок листвы: восьмигранник того же размаха
            m=q.mean(0);h_=np.ptp(q,axis=0)*.60;put(m+np.array([[1,0,0],[0,0,1],[-1,0,0],[0,0,-1],[0,1,0],[0,-1,0]])*h_,np.array([[1,0,4],[2,1,4],[3,2,4],[0,3,4],[0,1,5],[1,2,5],[2,3,5],[3,0,5]]),c[first,3].mean());continue
        if puffs and len(ff)==80: continue                  # ядра облаков спрятаны за клубками
        goal=max(12,int(len(ff)*.3))
        if len(ff)>goal: q,ff=fast_simplification.simplify(q.astype(np.float32),ff.astype(np.int32),target_count=goal,agg=5)
        put(np.asarray(q,float),np.asarray(ff,int),c[first,3].mean())
    v2=np.vstack(V)*(.94,.97,.94);t2=np.vstack(T);c2=np.round(np.vstack(C));write(f'{OUT}/{name}_s.bytes',mg,h,v2,np.tile([0,1.,0],(len(v2),1)),c2,t2);return name,len(t),len(t2)
if __name__=='__main__':
    r=[shade(n) for n in(sys.argv[1:] or NAMES)];print('тени:',', '.join(f'{n} {a}>{b}' for n,a,b in r))
