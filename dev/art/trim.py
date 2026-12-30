"""предметы сцены по допуску: сетка упрощается, пока отходит от прежней не дальше сантиметра. Ставится после matter.py или kit.py и перед press.py.
OUT=models py/bin/python trim.py ИМЯ[:допуск в мм] …"""
import sys,os,glob,struct
from concurrent.futures import ProcessPoolExecutor
import numpy as np,lean,dusk
RAW=os.environ.get('OUT','models')
def drift(V,T,t,L):
    """на сколько в среднем по площади уплыл цвет: каждая прежняя точка ищет себя на новой сетке"""
    q=np.unique(T);A,B,D=(V[t[:,i]] for i in range(3));e,f=B-A,D-A;d=((e*e).sum(1),(e*f).sum(1),(f*f).sum(1));m=np.maximum(d[0]*d[2]-d[1]**2,1e-14);far=np.zeros(len(q));ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)+1e-9;W=np.zeros(len(V))
    for i in range(3): np.add.at(W,T[:,i],ar)
    for k in range(0,len(q),200):
        p=q[k:k+200];g=V[p][:,None]-A[None];x=(g*e).sum(2);y=(g*f).sum(2);u=np.clip((d[2]*x-d[1]*y)/m,0,1);v=np.clip((d[0]*y-d[1]*x)/m,0,1);z=u+v;o=z>1;u=np.where(o,u/np.maximum(z,1e-9),u);v=np.where(o,v/np.maximum(z,1e-9),v)
        c=A[None]+u[...,None]*e+v[...,None]*f;j=((c-V[p][:,None])**2).sum(2).argmin(1);r=np.arange(len(p));a,b=u[r,j][:,None],v[r,j][:,None];now=L[t[j,0]]*(1-a-b)+L[t[j,1]]*a+L[t[j,2]]*b;far[k:k+200]=np.abs(now-L[p]).max(1)
    return float((far*W[q]).sum()/W[q].sum())
def gentle(V,g,err,L,hue):
    """упрощение, при котором и переходы цвета остаются на местах: если уплыли, допуск вдвое меньше"""
    for _ in range(5):
        r=lean.fewer(V,g,4,err,L,keen=.3,bend=.3)
        if len(r) and drift(V,g,r,L)<hue: return r
        err*=.45
    return g
def cut(P,sc,N,C,K,T,err,hue=.05):
    w=lean.weld(P,K,C);f=lean.first(w);A=np.zeros(len(f));H=np.zeros((len(f),4));np.add.at(H,w,C);np.add.at(A,w,1);H/=A[:,None];a=C[f,3];H[:,3]=np.where((a>=249)|(H[:,3]>248.4),a,H[:,3]);V=P[f]*sc;T0=T;T=lean.flatless(w[T]);same=lean.weld(P,np.zeros((len(P),0),int))[f];t=[];all_=np.ptp(V,axis=0).max();look=np.c_[H[:,:3]/255,H[:,3]/255]
    for i in lean.pieces(same[T],same.max()+1):
        p=T[i];size=np.ptp(V[np.unique(p)],axis=0).max();glow=(H[np.unique(p),3]<240).any()
        if size<err*1.6 and not glow: continue
        if len(p)<=4: t.append(p);continue
        q=lean.paired(p,same,True)
        for g in((p[q],np.delete(p,q,0)) if len(p)>12 and len(q)<len(p)*.6 else (p,)): t.append(gentle(V,g,min(err,.12*size)/all_,look,hue))
    u,t=np.unique(np.vstack(t),return_inverse=True);t=t.reshape(-1,3);V=V[u];_,r=np.unique(P[f][u],axis=0,return_inverse=True);r=r.ravel();VV=np.zeros((r.max()+1,3));VV[r]=V
    n=lean.corner_normals(VV,r[t],np.full(len(t),50.));i=t.reshape(-1);q=P[f][u][i];N2=lean.near(P,N,T0,q,n.reshape(-1,3));return lean.merge(q,sc,N2,np.round(H[u][i]).astype(int),K[f][u][i],np.arange(len(i)).reshape(-1,3))
def dim(P,sc,S,T,err):
    """тень: видна только на земле, поэтому допуск втрое шире"""
    w=lean.weld(P,S);f=lean.first(w);V=P[f]*sc;T=lean.flatless(w[T]);all_=np.ptp(V,axis=0).max();t=[]
    for i in lean.pieces(T,len(f)):
        p=T[i];size=np.ptp(V[np.unique(p)],axis=0).max()
        if size<.07: continue
        q=lean.paired(p,None,True);two=len(p)>12 and len(q)<len(p)*.6;g=p[q] if two else p;r=lean.fewer(V,g,4,min(err,.2*size)/all_) if len(g)>4 else g;t+=[r,r[:,::-1]] if two else [r]
    if not t: return P,S,T
    u,t=np.unique(np.vstack(t),return_inverse=True);return P[f][u],S[f][u],t.reshape(-1,3)
def one(a):
    n,_,e=a.partition(':');err=float(e or 10)/1000
    try:
        f=f'{RAW}/env/{n}.bytes';b=open(f,'rb').read();h,k,P,sc,N,C,S,T,end=lean.parse(b);mark=f'{RAW}/skin/{n}.trim'
        if os.path.exists(mark) and open(mark).read()==str(len(P)): return n+' уже'
        side=next((x for x in(f'{RAW}/skin/{n}.uv',f'{RAW}/skin/{n}.mat') if os.path.exists(x)),None);U=np.fromfile(side,'<u2').reshape(-1,2).astype(int) if side else np.zeros((len(P),0),int)
        if len(U)!=len(P): return n+' ОШИБКА развёртка от другой модели'
        # на аренах цвет лежит прямо на земле, под ногами; у раскрашенных вещей он на картинке
        q=cut(P,sc,N,C,np.c_[S,U],T,err,.02 if n.startswith('court') else .08 if side and side.endswith('.uv') else .05);kk=S.shape[1];o=h+lean.pack(q[0],sc,q[2],q[3],q[4][:,:kk],q[5]);note=''
        if end<len(b):
            *L,z=lean.surface(b,end,k);o+=b[end:z];D,ds,W,t,e2=dusk.tail(b,z,k);assert e2==len(b);d=dim(D,ds,W,t,max(err*3.2,.04));o+=lean.pack(d[0],ds,None,None,d[1],d[2]);note=f' тень {len(t)}>{len(d[2])}'
        open(f,'wb').write(o)
        if side: q[4][:,kk:].astype('<u2').tofile(side)
        open(mark,'w').write(str(len(q[0])));return f'{n} {len(T)}>{len(q[5])}{note}'
    except Exception: import traceback;return n+' ОШИБКА '+traceback.format_exc()[-300:]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: print(', '.join(ex.map(one,sys.argv[1:])))
