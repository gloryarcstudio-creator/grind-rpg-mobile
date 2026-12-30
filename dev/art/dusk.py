"""тень, силуэт за препятствием и контур бойца рисует одна и та же третья сетка, до четырёх раз за кадр. Здесь она ужимается под точный счёт треугольников.
OUT=models py/bin/python dusk.py [ИМЯ…], потом press.py с теми же именами"""
import sys,os,glob,struct
from concurrent.futures import ProcessPoolExecutor
import numpy as np,lean
RAW=os.environ.get('OUT','models')
GOAL=dict(crowd=2600,hero=3400,boss=5200,small=1500)
BIG=('bear','golem','frost','king','dragon','necro','titan')
def goal(n):
    m=os.path.basename(n);return GOAL['boss'] if m in BIG else GOAL['hero'] if m.startswith('hero_') else GOAL['small'] if m in('rabbit','hedgehog','grouse') or m.startswith(('pet_','dw_kid','cage')) else GOAL['crowd']
def tail(b,o,k):
    n,sc=struct.unpack_from('<If',b,o);o+=8;P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3).astype(int);o+=n*6
    S=np.frombuffer(b,'u1',n*8,o).reshape(2,n,4).transpose(1,0,2).reshape(n,8).astype(int) if k else np.zeros((n,0),int);o+=n*8 if k else 0
    t,=struct.unpack_from('<I',b,o);o+=4;return P,sc,S,np.frombuffer(b,'<u2',t,o).reshape(-1,3).astype(int),o+t*2
def slim(P,sc,S,T,goal):
    w=lean.weld(P,S);f=lean.first(w);V=P[f]*sc;T=lean.flatless(w[T]);tall=max(np.ptp(V[:,1]),.6);rows=[];tufts=[]
    for i in lean.pieces(T,len(f)):
        p=T[i];q=V[np.unique(p)];size=np.linalg.norm(np.ptp(q,axis=0))
        if size<.03*tall: continue
        two=lean.paired(p,None,True);two=two if len(p)>12 and len(two)<len(p)*.6 else None
        if len(p)<=18 and size<.3*tall: tufts.append((size,p));continue
        # у ткани две стороны: упрощаем одну и кладём её оборот, иначе в тени и контуре появятся дыры
        rows.append((p[two] if two is not None else p,size,two is not None,lean.thin(V,p)<.013*tall))
    tufts.sort(key=lambda x:-x[0]);wool=[];body=sum(len(r[0])*(2 if r[2] else 1) for r in rows);left=max(goal*.45,goal-body)
    for _,p in tufts:
        if left<len(p): break
        wool.append(p);left-=len(p)
    room=goal-sum(map(len,wool))
    def cut(s):
        t=[]
        for g,size,two,flat in rows:
            want=max(6 if size<.12*tall else 14,int(len(g)*s*(1.4 if flat else 1.)));r=lean.fewer(V,g,want,.03 if not flat else .02) if len(g)>want else g
            t+=[r,r[:,::-1]] if two else [r]
        return np.vstack(t) if t else np.zeros((0,3),int)
    s=min(1.,room/max(1,sum(len(r[0])*(2 if r[2] else 1) for r in rows)));t=cut(s)
    for _ in range(5):
        if .93<len(t)/room<1.05 or len(t)<room and s>=1: break
        s=min(1.,s*(room/len(t))**1.2);t=cut(s)
    t=np.vstack([t]+wool);u,t=np.unique(t,return_inverse=True);return np.round(V[u]/sc).astype(int),S[f][u],t.reshape(-1,3)
def one(n):
    try:
        f=f'{RAW}/{n}.bytes';b=open(f,'rb').read()
        if b[:4]!=b'EMM2': return n+' не боец'
        h,k,*_,e=lean.parse(b)
        if e>=len(b): return n+' без копий'
        *_,o=lean.surface(b,e,k);P,sc,S,T,z=tail(b,o,k);assert z==len(b),(z,len(b));g=goal(n)
        if len(T)<=g*1.06: return f'{n} {len(T)} и так'
        Q,W,t=slim(P,sc,S,T,g);open(f,'wb').write(b[:o]+lean.pack(Q,sc,None,None,W,t));return f'{n} {len(T)}>{len(t)}'
    except Exception: import traceback;return n+' ОШИБКА '+traceback.format_exc()[-400:]
if __name__=='__main__':
    L=sys.argv[1:] or sorted(os.path.basename(f)[:-6] for f in glob.glob(RAW+'/*.bytes'))
    with ProcessPoolExecutor(4) as ex: print(', '.join(ex.map(one,L)))
