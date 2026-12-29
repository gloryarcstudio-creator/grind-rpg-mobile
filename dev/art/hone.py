"""Шлифует готовые предметы: у гранёных кусков (горшки, поленья, яйца, доски с фаской) свет становится гладким, а настоящие рёбра
остаются. Форма, число треугольников и тень не меняются, точек становится меньше.

OUT=models python hone.py ИМЯ…       имена без env/, запускается последним перед press.py, повторный запуск ничего не портит

Кусок трогается, только если он сейчас гранёный: скалы, самоцветы и ткань, у которых уже есть свой гладкий свет, остаются как были,
листья и мох (метка KEEP) тоже. CREASE — до какого угла между гранями ребро считается мягким, для имён из SHARP меньше."""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from lean import surface,pack,merge
OUT=os.environ.get('OUT','out')+'/env';CREASE=float(os.environ.get('CREASE','52'));SOFT=float(os.environ.get('ALREADY','7'));TINT=float(os.environ.get('TINT','34'))
SHARP={}
def unit(a): return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-12)
def comps(ids,T):
    """номер связного куска для каждого треугольника"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    t=ids[T];n=ids.max()+1;r=np.r_[t[:,0],t[:,1]];c=np.r_[t[:,1],t[:,2]];return connected_components(coo_matrix((np.ones(len(r)),(r,c)),shape=(n,n)),directed=False)[1][t[:,0]]
def hone(name):
    path=f'{OUT}/{name}.bytes';b=open(path,'rb').read();P,sc,N,C,S,T,end=surface(b,8,0);V=P*sc;N=unit(N.astype(float));C=C.astype(float);t=V[T];F=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(F,axis=1);F=unit(F);g=1 if (F*N[T].mean(1)).sum()>0 else -1;F=F*g
    _,ids=np.unique(P,axis=0,return_inverse=True);ids=ids.ravel();k=comps(ids,T);m=k.max()+1;cos=np.clip((N[T]*F[:,None]).sum(2),-1,1);dev=np.bincount(k,np.degrees(np.arccos(cos)).mean(1)*A,m)/(np.bincount(k,A,m)+1e-12);live=C[T][:,:,3]
    leaf=np.bincount(k,((live==252)|((live>2)&(live<250))).any(1),m)>0;go=(dev<SOFT)&~leaf;on=go[k]&(A>1e-10);nn=N[T].copy();cc=C[T].copy()
    if not on.any(): return name,len(P),len(P),0,m
    d=np.round((F*t[:,0]).sum(1),3);_,pl=np.unique(np.c_[k,np.round(F,2),np.round(d,2)],axis=0,return_inverse=True);pl=pl.ravel();Q=np.bincount(pl,A)**2;cs=np.cos(np.radians(SHARP.get(name,CREASE)))
    R=np.nonzero(on)[0];c=ids[T[R]].ravel();i=np.repeat(R,3);j=np.tile(np.arange(3),len(R));o=np.argsort(c,kind='stable');c,i,j=c[o],i[o],j[o];cut=np.r_[0,np.nonzero(np.diff(c))[0]+1,len(c)]
    for a,e in zip(cut[:-1],cut[1:]):
        x=i[a:e];y=j[a:e]
        if e-a<2: nn[x,y]=F[x];continue
        f=F[x];_,q=np.unique(pl[x],return_index=True);w=np.zeros(e-a);w[q]=Q[pl[x[q]]];G=(f@f.T>cs)          # каждая плоскость считается один раз
        s=(G*w)@f;nn[x,y]=unit(s);h=cc[x,y];near=G&(np.abs(h[:,None]-h[None]).max(2)<TINT);aw=near*A[x];cc[x,y]=(aw@h)/aw.sum(1,keepdims=True)
    q=T.reshape(-1);a=merge(P[q],sc,nn.reshape(-1,3),np.round(cc).astype(int).reshape(-1,4),S[q],np.arange(len(q)).reshape(-1,3));open(path,'wb').write(b[:8]+pack(*a)+b[end:]);return name,len(P),len(a[0]),int(go.sum()),m
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(hone,sys.argv[1:]))
    for q in r: print('%s: точек %d > %d, кусков отшлифовано %d из %d'%q)
