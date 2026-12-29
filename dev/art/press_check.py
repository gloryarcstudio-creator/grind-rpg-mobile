"""Сверяет ужатые модели с полными: разворачивает каждую и меряет, на сколько сошли с места точки, нормали, цвета и кости."""
import sys,glob,numpy as np,press as p
from concurrent.futures import ProcessPoolExecutor
def one(n):
    a=open(p.RAW+n+'.bytes','rb').read();b=p.unpress(open(p.GAME+n+'.bytes','rb').read());w=np.zeros(6)
    if a[:4]==b'EMA2':
        if len(a)!=len(b): return n,'длина'
        o=4;k=a[4];o+=1
        for _ in range(k): o+=1+a[o]
        c=int.from_bytes(a[o:o+2],'little');o+=2
        for _ in range(c): o+=1+a[o]+15;f=int.from_bytes(a[o-11:o-9],'little');x=np.frombuffer(a,'<i2',f*(3+4*k),o).astype(int);y=np.frombuffer(b,'<i2',f*(3+4*k),o).astype(int);w[5]=max(w[5],np.abs(x-y).max());o+=f*(3+4*k)*2
        return n,w
    k=a[:4]==b'EMM2';o=p.head(a) if k else 8
    if a[:o]!=b[:o]: return n,'голова'
    q=o;i=0
    while o<len(a):
        P,s,N,C,S,I,o=p.surface(a,o,k,i<2);P2,s2,N2,C2,S2,I2,q=p.surface(b,q,k,i<2);i+=1
        if not len(I): continue
        od,T=p.order(I,len(P))
        if not np.array_equal(T.ravel(),I2): return n,'треугольники'
        w[0]=max(w[0],np.abs(P[od]*s-P2*s2).max()/(32767*s))
        if N is not None:
            c=(N[od]*N2).sum(1)/np.maximum(np.linalg.norm(N[od],axis=1)*np.linalg.norm(N2,axis=1),1e-9);w[1]=max(w[1],np.degrees(np.arccos(np.clip(c[np.linalg.norm(N[od],axis=1)>60],-1,1))).max(initial=0));w[2]=max(w[2],np.abs(C[od,:3]-C2[:,:3]).max())
            if (C[od,3]!=C2[:,3]).any(): return n,'свечение'
        if k and not np.array_equal(S[od],S2): return n,'кости'
    return (n,w) if q==len(b) else (n,'хвост')
if __name__=='__main__':
    if len(sys.argv)>1: p.GAME=sys.argv[1].rstrip('/')+'/'
    L=sorted(f[len(p.RAW):-6] for f in glob.glob(p.RAW+'**/*.bytes',recursive=True))
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(one,L,chunksize=4))
    bad=[x for x in r if isinstance(x[1],str)];w=np.max([x[1] for x in r if not isinstance(x[1],str)],axis=0);print('файлов',len(r),'плохо',len(bad),bad[:5]);print('хуже всего: точка %.5f размера модели, нормаль %.1f°, цвет %d из 255, поворот %d из 32767'%(w[0],w[1],w[2],w[5]))
