"""Места глазниц Морока для живого огня (Models.Sockets в Models.cs): светящиеся комочки в модели, посчитанные в осях своей кости.
OUT=models python sockets.py → строки для таблицы. Запускать после каждой пересборки models/necro.bytes."""
import struct,sys,os
import numpy as np
from scipy.cluster.vq import kmeans2
from scipy.spatial.transform import Rotation as R
def read(path):
    b=open(path,'rb').read();i=4
    def s8():
        nonlocal i;n=b[i];i+=1;s=b[i:i+n].decode();i+=n;return s
    s8();i+=8;n=b[i];i+=1;B=[]
    for _ in range(n):
        a=s8();par,fl=struct.unpack_from('<bB',b,i);i+=2;p=np.array(struct.unpack_from('<3f',b,i));i+=12;q=R.from_quat(struct.unpack_from('<4f',b,i));i+=16+28*bool(fl&2)
        if par>=0: P,Q=B[par][1:];p=P+Q.apply(p);q=Q*q
        B.append((a,p,q))
    c,sc=struct.unpack_from('<If',b,i);i+=8;V=np.frombuffer(b,'<i2',c*3,i).reshape(-1,3)*sc;i+=c*9;C=np.frombuffer(b,'u1',c*4,i).reshape(-1,4);i+=c*4;return B,V,C,np.frombuffer(b,'u1',c*4,i).reshape(-1,4)
if __name__=='__main__':
    B,V,C,S=read(os.path.join(os.environ.get('OUT','models'),'necro.bytes'));g=C[:,3]<120;np.random.seed(1)
    for k,(a,p,q) in enumerate(B):
        if a!='Head' and a[:8]!='Shoulder': continue
        X=V[g&(S[:,0]==k)]
        if a=='Head': X=X[np.abs(X[:,0]-p[0])>.06]          # камень во лбу не глаз
        for j in range(2):
            c,l=kmeans2(X,2,minit='++',seed=3);m=X[l==j];at=m.mean(0);o=X.mean(0);way=(at-o)/np.linalg.norm(at-o)*(.75 if a=='Head' else .35)+np.array([0,.55,.55]);way/=np.linalg.norm(way);f=q.inv().apply(at+way*.035-p);w=q.inv().apply(way)
            print(f'            new Flare("{a}", new Vector3({f[0]:.3f}f, {f[1]:.3f}f, {f[2]:.3f}f), new Vector3({w[0]:.2f}f, {w[1]:.2f}f, {w[2]:.2f}f), {1. if a=="Head" else .62:.2f}f),',len(m),at.round(3))
