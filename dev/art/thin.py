"""Лёгкая копия с рисунком: берётся из полной сетки вместе с её развёрткой, поэтому толпа и слабые телефоны видят те же рисованные текстуры, что и герои вблизи.

OUT=models python thin.py [ИМЕНА]     заново делает лёгкую копию у раскрашенных моделей и пишет её развёртку в models/skin/ИМЯ.thin.uv. kit.py и skins.py зовут её сами

Швы развёртки упрощаются вместе с сеткой, поэтому рисунок не рвётся. Где треугольник всё же перекинут через шов, его углы проецируются на ближайший кусок рисунка."""
import sys,os,struct,hashlib,numpy as np,lean
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
RAW=os.environ.get('OUT','out')
def place(n):
    f=f'{RAW}/{n}.bytes';return f if os.path.exists(f) else f'{RAW}/env/{n}.bytes'
def isles(P,U,T):
    """номер куска развёртки у каждого треугольника"""
    _,w=np.unique(np.c_[P,U],axis=0,return_inverse=True);w=w.ravel();q=w[T];g=np.empty(len(T),int)
    for i,p in enumerate(lean.pieces(q,w.max()+1)): g[p]=i
    return g,w
def mend(P,U,T,p,u,t):
    """углы треугольников, попавшие в разные куски, получают место на листе от ближайшего куска"""
    g,_=isles(P,U,T)
    at=np.full(len(P),-1);at[T.ravel()]=np.repeat(g,3);own={}
    for v in np.unique(T): own.setdefault((*P[v],*U[v]),at[v])
    c=np.array([own.get((*a,*b),-1) for a,b in zip(p.tolist(),u.tolist())]);bad=np.nonzero((c[t]!=c[t][:,:1]).any(1)|(c[t]<0).any(1))[0]
    if not len(bad): return None,0
    A,B,C=(P[T[:,i]].astype(float) for i in range(3));N=np.cross(B-A,C-A);l=np.linalg.norm(N,axis=1);ok=l>1e-6;N/=np.maximum(l,1e-9)[:,None];tree=cKDTree((A+B+C)/3);new=[]
    for k in bad:
        q=p[t[k]].astype(float);n=np.cross(q[1]-q[0],q[2]-q[0]);n/=max(np.linalg.norm(n),1e-9);d,i=tree.query(q.mean(0),24);s=d*(1.6-np.clip(N[i]@n,-1,1))+(~ok[i])*1e9;j=i[s.argmin()];a,e,f=A[j],B[j]-A[j],C[j]-A[j];M=np.linalg.pinv(np.c_[e,f]);r=(q-a)@M.T;w=U[T[j]].astype(float);z=w[0]+r@np.array([w[1]-w[0],w[2]-w[0]])
        lo,hi=U[T[g==g[j]]].reshape(-1,2).min(0),U[T[g==g[j]]].reshape(-1,2).max(0);new.append((k,np.clip(z,lo,hi).round().astype(int)))
    return new,len(bad)
def thin(n,more=1.,to=None):
    f=place(n);b=open(f,'rb').read();h,k,P,sc,N,C,S,T,end=lean.parse(b);uf=f'{RAW}/skin/{n}.uv'
    if not os.path.exists(uf) or end>=len(b): return n+': нет развёртки или копий'
    U=np.fromfile(uf,'<u2').reshape(-1,2).astype(int);assert len(U)==len(P),n+': развёртка не от этой модели'
    *old,o1=lean.surface(b,end,k);shade=b[o1:];tall=np.ptp(P[:,1])*sc
    if not len(old[5]): return n+': лёгкой копии нет'
    locks=lean.hair(P,S,T);fluff=sum(len(x)==9 for x in locks);few=len(T)-4*fluff-(1500 if fluff else 0);env='/env/' in f
    rich=dict(share=.46 if n in lean.FULL else .42,keen=1.1,cloth=b'UpperLeg.L' in h,horns=n in('goat','ram','ashgoat'))
    if n.startswith('hen') and n[3:4].isdigit(): rich.update(least=5,share=.34,slack=.05)
    rich['share']*=more;thick=dict(every=1,k=1.) if (few<6200 and not env) or n=='rider' else dict(every=2,k=1.2);W=np.c_[S,U];B=np.delete(T,np.concatenate(locks),0) if locks else T
    l=light(P,sc,N,C,S,U,B,tall,**rich)
    if locks: x=lean.merge(*lean.tufts(P,sc,N,C,W,T,locks,**thick));l=tuple(np.vstack([l[i],x[i]+(len(l[0]) if i==5 else 0)]) if i!=1 else sc for i in range(6))
    p,_,nn,c,w,t=l;s,u=w[:,:-2],w[:,-2:];new,bad=mend(P,U,T,p,u,t)
    if new:
        t=t.copy();add=[[] for _ in range(5)];m=len(p)
        for i,z in new:
            for j in range(3): v=t[i,j];add[0].append(p[v]);add[1].append(nn[v]);add[2].append(c[v]);add[3].append(s[v]);add[4].append(z[j]);t[i,j]=m;m+=1
        p,nn,c,s,u=(np.vstack([a,np.array(q).reshape(len(q),-1)]) for a,q in zip((p,nn,c,s,u),add))
        # одинаковые новые углы снова становятся одной точкой
        a,i,t2=np.unique(np.c_[p,np.round(nn*127).astype(int),c,s,u],axis=0,return_index=True,return_inverse=True);p,nn,c,s,u=p[i],nn[i],c[i],s[i],u[i];t=t2.ravel()[t]
    z=np.unique(t);r=np.full(len(p),-1);r[z]=np.arange(len(z));p,nn,c,s,u,t=p[z],nn[z],c[z],s[z],u[z],r[t]
    assert len(p)<65536;new=b[:end]+lean.pack(p,sc,nn,c,s.astype(int),t)+shade;mark=f"{RAW}/skin/plain/{('env_' if env else '')+n}.md5"
    if os.path.exists(mark) and open(mark).read()==hashlib.md5(b).hexdigest(): open(mark,'w').write(hashlib.md5(new).hexdigest())       # иначе следующая покраска примет готовую модель за новую
    open(to or f,'wb').write(new);u.astype('<u2').tofile(f'{RAW}/skin/{n}.thin.uv')
    return f'{n}: полная {len(T)}, прежняя {len(old[5])}/{len(old[0])}, новая {len(t)}/{len(p)}, через шов {bad}'
def light(P,sc,N,C,S,U,T,height,share=.42,keen=1.1,slack=.008,cloth=False,horns=False,least=24):
    """то же, что lean.light, но точка на шве развёртки остаётся двойной"""
    K0=np.c_[S,U];w=lean.weld(P,K0,C);f=lean.first(w);A=np.zeros(len(f));K=np.zeros((len(f),4));np.add.at(K,w,C);np.add.at(A,w,1);K/=A[:,None];V=P[f]*sc;look=np.c_[K[:,:3]/255,lean.folds(S[f])] if cloth else K[:,:3]/255;T0=T;T=lean.flatless(w[T]);t=[];same=lean.weld(P,S)[f];fewer=lean.fewer
    for i in lean.pieces(same[T],same.max()+1):
        p=T[i];size=np.ptp(V[np.unique(p)],axis=0).max()
        if size<.012*height and len(T)>600:     # бусина или заклёпка: без неё на вещи осталось бы тёмное пятно её тени
            if size>.005*height: t.append(fewer(V,p,6,.05*size+.004,look,keen=0.) if len(p)>8 else p)
            continue
        flat=lean.thin(V,p)<.013*height;q=lean.paired(p,same)
        if q is not None:
            t.append(p);continue       # ткань с двух сторон мала: остаётся как есть
        if horns and 100<len(p)<300 and size>.15*height: t.append(fewer(V,p,int(len(p)*.75),.004,look,keen=keen));continue
        t.append(fewer(V,p,max(least,int(len(p)*(.5 if flat and least>9 else share))),.006 if flat and least>9 else slack,look,keen=keen) if len(p)>least else p)
    u,t=np.unique(np.vstack(t),return_inverse=True);t=t.reshape(-1,3);V=V[u]
    # нормали считаются по местам, иначе на швах развёртки пролегли бы рёбра
    _,r=np.unique(P[f][u],axis=0,return_inverse=True);r=r.ravel();VV=np.zeros((r.max()+1,3));VV[r]=V;n=lean.corner_normals(VV,r[t],np.full(len(t),46.));i=t.reshape(-1);q=P[f][u][i];N2=lean.near(P,N,T0,q,n.reshape(-1,3))
    return lean.merge(q,sc,N2,np.round(K[u][i]).astype(int),K0[f][u][i],np.arange(len(i)).reshape(-1,3))
def safe(n):
    try: return thin(n)
    except Exception: import traceback;return n+' ОШИБКА '+traceback.format_exc()[-500:]
if __name__=='__main__':
    L=sys.argv[1:] or sorted(x[:-3] for x in os.listdir(RAW+'/skin') if x.endswith('.uv') and not x.endswith('.thin.uv'))
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(safe,L): print(r)
