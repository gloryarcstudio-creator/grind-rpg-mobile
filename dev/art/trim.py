"""Облегчает неподвижные предметы: стены, камни, склепы, свечи. Вид тот же, треугольников и точек меньше.

OUT=models python trim.py [ДОЛЯ] ИМЯ…     доля — до какой части упрощать, обычно 0.5, для крон 1; силуэт для теней не меняется

1. Убирает то, чего камера не увидит ни с одной стороны: грани внутри кладки, дно, спрятанное под землёй. Смотрит с 16 сторон и четырёх высот.
2. Упрощает каждый камень и доску сами по себе. Точки остаются на своих местах, границы цветов держатся, сдвиг поверхности не больше
   LOOSE метра и трети толщины куска.
SOFT=1 оставляет предмету его собственный гладкий свет (скалы из canyon.py, у них нормали взяты из поля, а не из граней).
BOTH=1 ничего не прячет, только упрощает: для ворот, которые сами отбрасывают тень (иначе в тени дыры).
Запускается один раз после lean.py, до press.py."""
import os,sys,struct,numpy as np
from concurrent.futures import ProcessPoolExecutor
from lean import surface,weld,first,flatless,fewer,pieces,merge,pack,corner_normals,thin
OUT=os.environ.get('OUT','out')+'/env';E=os.environ.get;TONE=int(E('TONE','30'));LOOSE=float(E('LOOSE','.022'));CREASE=float(E('CREASE','30'));SOFT=E('SOFT');BOTH=E('BOTH')
def hidden(V,T,n=420):
    """какие треугольники видно хотя бы с одной стороны"""
    seen=V[T][:,:,1].max(1)<-.03;seen=~seen;live=np.nonzero(seen)[0];ok=np.zeros(len(T),bool);R=float(np.linalg.norm(V-V.mean(0),axis=1).max())*1.02;V=V-V.mean(0);px=n/2/R
    W=np.array([[1/3,1/3,1/3],[.8,.1,.1],[.1,.8,.1],[.1,.1,.8],[.46,.46,.08],[.08,.46,.46],[.46,.08,.46]]);N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for up in np.radians([10,32,55,82]):
        for k in range(16):
            y=2*np.pi*(k+.5*(up>.7))/16;d=np.array([np.cos(y)*np.cos(up),np.sin(up),np.sin(y)*np.cos(up)]);a=np.cross([0,1.,0],d);a/=np.linalg.norm(a);b=np.cross(d,a);p=np.c_[(V@a+R)*px,(V@b+R)*px,V@d];F=live[(N[live]@d)>1e-12] if FLIP else live[(N[live]@d)<-1e-12]
            H=np.full((n+3,n+3),-9e9,np.float32);t=p[T[F]];lo=np.maximum(np.ceil(t[:,:,:2].min(1)-.5),0).astype(int);hi=np.floor(t[:,:,:2].max(1)-.5).astype(int)
            for (A,B,q),(i0,j0),(i1,j1) in zip(t,lo,hi):
                if i1<i0 or j1<j0: continue
                w=(B[0]-A[0])*(q[1]-A[1])-(B[1]-A[1])*(q[0]-A[0])
                if abs(w)<1e-9: continue
                X=np.arange(i0,i1+1)+.5-A[0];Y=(np.arange(j0,j1+1)+.5-A[1])[:,None];s1=(X*(q[1]-A[1])-Y*(q[0]-A[0]))/w;s2=((B[0]-A[0])*Y-(B[1]-A[1])*X)/w
                h=np.where((s1>=0)&(s2>=0)&(s1+s2<=1),A[2]+s1*(B[2]-A[2])+s2*(q[2]-A[2]),-9e9);S=H[j0:j1+1,i0:i1+1];np.maximum(S,h,out=S)
            low=H.copy()          # самое низкое место среди соседних точек: сомнения в пользу треугольника
            for s in((0,1),(0,-1),(1,0),(-1,0)): low=np.minimum(low,np.roll(H,s,(0,1)))
            G=F[~ok[F]];Q=np.einsum('sk,tkc->tsc',W,p[T[G]]);i=Q[:,:,0].astype(int).clip(0,n+2);j=Q[:,:,1].astype(int).clip(0,n+2);ok[G[(Q[:,:,2]>=low[j,i]-.004).any(1)]]=True
    return ok
def own(V,t,w,f,N):
    """свет прежний: у каждого угла берётся та из старых нормалей этой точки, что ближе к новой плоскости"""
    F=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);F/=np.linalg.norm(F,axis=1)[:,None]+1e-12;F=F if FLIP else -F;o=np.argsort(w,kind='stable');lo=np.searchsorted(w[o],w[f]);hi=np.searchsorted(w[o],w[f],side='right');M=N/(np.linalg.norm(N,axis=1)[:,None]+1e-9);r=np.zeros((len(t),3,3))
    for a,(q,k) in enumerate(zip(t,F)):
        for c,v in enumerate(q): m=M[o[lo[v]:hi[v]]];d=m@k;r[a,c]=m[d.argmax()] if d.max()>.15 else k
    return r
def trim(q):
    name,share=q;path=f'{OUT}/{name}.bytes';b=open(path,'rb').read();P,sc,N,C,S,T,end=surface(b,8,0);on=np.ones(len(T),bool) if BOTH else hidden(P*sc,T);T0=T;T=T[on];soft=(C[T][:,:,3]==252).all(1);G=T[soft];w=weld(P,S,C,TONE);f=first(w);A=np.zeros(len(f));K=np.zeros((len(f),4));np.add.at(K,w,C);np.add.at(A,w,1);K/=A[:,None]
    if share>=1:      # кроны: только убрать листья в глубине, остальное не трогать
        u,t=np.unique(T,return_inverse=True);open(path,'wb').write(b[:8]+pack(P[u],sc,N[u],C[u],S[u],t.reshape(-1,3))+b[end:]);return name,len(T0),len(T),len(T),len(P),len(u)
    T=T[~soft]
    V=P[f]*sc;t=flatless(w[T]);same=weld(P,S)[f];o=[]
    for i in pieces(same[t],same.max()+1):
        p=t[i];err=min(LOOSE,.33*thin(V,p));o.append(fewer(V,p,max(10,int(len(p)*share)),err,K[:,:3]/255,4) if len(p)>10 else p)
    t=np.vstack(o);u,t=np.unique(t,return_inverse=True);t=t.reshape(-1,3);V=V[u];n=(own(V,t,w,f[u],N) if SOFT else corner_normals(V,t,np.full(len(t),CREASE))).reshape(-1,3);i=t.reshape(-1)
    a=merge(P[f][u][i],sc,n,np.round(K[u][i]).astype(int),S[f][u][i],np.arange(len(i)).reshape(-1,3))
    if len(G):      # мох и плющ (метка KEEP из props.py) ложатся как были
        u,g=np.unique(G,return_inverse=True);a=[np.concatenate([x,y]) if j!=1 else x for j,(x,y) in enumerate(zip(a[:5],(P[u],0,N[u],C[u],S[u])))]+[np.vstack([a[5],g.reshape(-1,3)+len(a[0])])]
    if len(a[0])>.9*len(P): return name,len(T0),int(on.sum()),len(T0),len(P),len(P)     # точек не убавилось: у кроны свои нормали, её не трогаем
    open(path,'wb').write(b[:8]+pack(*a)+b[end:]);return name,len(T0),int(on.sum()),len(a[5]),len(P),len(a[0])
def way(name):
    """в какую сторону смотрят лицевые грани"""
    b=open(f'{OUT}/{name}.bytes','rb').read();P,sc,N,C,S,T,_=surface(b,8,0);F=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);return np.sign(np.einsum('ij,ij->i',F,N[T].mean(1))).mean()
FLIP=True
if __name__=='__main__':
    A=sys.argv[1:];share=float(A.pop(0)) if A and A[0][0] in '.01' else .5
    FLIP=way(A[0])>0
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(trim,[(n,share) for n in A]))
    for q in r: print('%s: %d треугольников, видно %d, осталось %d; точек %d > %d'%q)
    print('всего',sum(q[1] for q in r),'>',sum(q[3] for q in r),'точек',sum(q[4] for q in r),'>',sum(q[5] for q in r))
