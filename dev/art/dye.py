"""Перекрашивает готовую модель, не пересобирая её: меняет только цвета вершин в файлах models/, до press.py.

python dye.py statue0 …     правила в RULES: функция получает вершины в метрах и цвета от 0 до 1, возвращает новые цвета"""
import sys,os,numpy as np
from lean import surface,parse
OUT=os.environ.get('OUT','models')
def lum(c): return c@np.array([.3,.59,.11])
def marble(top):
    """изваяние светлее и холоднее постамента (его верх на высоте top): видно, что это камень, а не дерево. Мох и медь не меняются"""
    def rule(v,c):
        l=lum(c);moss=c[:,1]>c[:,0]*.965;figure=(v[:,1]>top+.014)|(np.abs(v[:,[0,2]]).max(1)>.83);new=(np.clip(l,0,1)**.62*.99)[:,None]*np.array([1.0,.972,.905]);return np.where((figure&~moss)[:,None],new,c)
    return rule
RULES={**{f'statue{i}':marble(t) for i,t in enumerate((.885,1.005,.845,.825))}}
def dye(n):
    p=f'{OUT}/{n}.bytes' if os.path.exists(f'{OUT}/{n}.bytes') else f'{OUT}/env/{n}.bytes';b=bytearray(open(p,'rb').read());h,k,*_=parse(bytes(b));o=len(h);parts=0
    while o<len(b):
        try: P,sc,N,C,S,T,end=surface(bytes(b),o,k)
        except ValueError: break
        if end>len(b) or C.shape[0]!=len(P) or T.size and T.max()>=len(P): break      # дальше силуэт: у него нет цветов
        c=np.clip(RULES[n](P*sc,C[:,:3]/255.),0,1);q=o+8+len(P)*9;D=C.copy();D[:,:3]=np.round(c*255);b[q:q+len(P)*4]=D.astype('u1').tobytes();o=end;parts+=1
        if parts==(2 if k else 1): break
    open(p,'wb').write(b);return n,parts
if __name__=='__main__':
    for n in sys.argv[1:]: print(*dye(n))
