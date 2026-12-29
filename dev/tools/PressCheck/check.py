"""python check.py КУДА: сверяет, что игра разворачивает модели так же, как art/press.py"""
import sys,os,glob,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../art');import press as p
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,d=a;b=p.unpress(open(p.GAME+n+'.bytes','rb').read());c=open(d+'/'+n.replace('/','~')+'.bytes','rb').read();q=0
    if b[:4]==b'EMA2':
        o=4;k=b[4];o+=1
        for _ in range(k): o+=1+b[o]
        m=int.from_bytes(b[o:o+2],'little');o+=2;x=b''
        for _ in range(m): o+=1+b[o]+15;f=int.from_bytes(b[o-11:o-9],'little');l=f*(3+4*k)*2;x+=b[o:o+l];o+=l
        return None if x==c else n
    k=b[:4]==b'EMM2';o=p.head(b) if k else 8;i=0
    while o<len(b):
        v=int.from_bytes(b[o:o+4],'little');s=np.frombuffer(b,'<f4',1,o+4)[0];P=np.frombuffer(b,'<i2',v*3,o+8)*s;t=int.from_bytes(c[q+4:q+8],'little');Q=np.frombuffer(c,'<f4',v*3,q+8)
        if int.from_bytes(c[q:q+4],'little')!=v or (v and np.abs(P-Q).max()>1e-6*max(1,np.abs(P).max())): return n+' точки'
        o+=8+v*6;q+=8+v*12;l=(v*7 if i<2 else 0)+(v*8 if k else 0)
        if b[o:o+l]!=c[q:q+l]: return n+' нормали, цвет или кости '+str(i)
        o+=l+4;q+=l
        if b[o:o+t*2]!=c[q:q+t*2]: return n+' треугольники'
        o+=t*2;q+=t*2;i+=1
    return None if q==len(c) else n+' хвост'
if __name__=='__main__':
    L=sorted(f[len(p.GAME):-6] for f in glob.glob(p.GAME+'**/*.bytes',recursive=True))
    with ProcessPoolExecutor(4) as ex: bad=[x for x in ex.map(one,[(n,sys.argv[1]) for n in L],chunksize=4) if x]
    print('сверено',len(L),'не сошлось',len(bad),bad[:5])
