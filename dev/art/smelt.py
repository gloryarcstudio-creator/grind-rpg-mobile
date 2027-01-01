"""Металл, как его пишут на портретах: ровный переход света, крупные плоские мазки, редкие выбоины. Тонкие царапины добавляет шейдер по листу scar.py. Раньше здесь был мягкий шум в два-три сантиметра,
и отражение из шейдера (EmberMetal) ложилось на него мутными тучами. Общий для героев (skins.py) и вещей (kit.py)."""
import numpy as np
from scipy.spatial import cKDTree
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def dabs(p,size,seed,long=(1.,.55,1.)):
    """мазки: пространство разбито на вытянутые ячейки, у каждой свой тон, граница между ними резкая. Отдаёт тон от -1 до 1 и близость к границе"""
    q=p/(size*np.asarray(long));lo=np.floor(q.min(0)).astype(int)-1;hi=np.ceil(q.max(0)).astype(int)+2;n=hi-lo;rng=np.random.default_rng(seed)
    c=np.unique(np.floor(q).astype(int),axis=0);o=np.array([[i,j,k] for i in(-1,0,1) for j in(-1,0,1) for k in(-1,0,1)]);c=np.unique((c[:,None]+o).reshape(-1,3),axis=0)-lo
    jit=rng.random((4096,3));tone=rng.uniform(-1,1,4096);h=(c[:,0]*73856093^c[:,1]*19349663^c[:,2]*83492791)%4096;t=cKDTree(c+lo+jit[h]);d,i=t.query(q,k=2,workers=2);return tone[h[i[:,0]]],d[:,1]-d[:,0]
def pits(p,seed,per=.0030):
    """выбоины: редкие тёмные точки со светлым нижним краем"""
    rng=np.random.default_rng(seed);m=len(p);a,_=cKDTree(p).query(p[rng.integers(0,m,400)],k=2);step=np.median(a[:,1])+1e-6;N=int(np.clip(m*step*step/per,1,160));i=rng.integers(0,m,N);r=rng.uniform(.0008,.0022,N)+step*.3;d,j=cKDTree(p[i]).query(p,workers=2);return sm(1.,.55,d/r[j])
def metal(p,n,c,u=1.,seed=0,ny=None):
    """цвет металла: c чистый цвет, p точки в метрах, n нормали, u размер вещи"""
    if len(p)<8: return c
    ny=n[:,1] if ny is None else ny;t,e=dabs(p,.026*u,seed+1);t2,_=dabs(p,.011*u,seed+2,(1.,.4,1.));b=pits(p,seed+4,per=.0032*u*u)
    sky=.86+.24*sm(-.55,.85,ny)-.10*sm(-.2,-.9,ny);m=sky*(1+.08*t+.035*t2)*(1-.30*b);warm=mixc(np.ones(3),np.array([1.06,1.,.90]),np.clip(.5+.5*t,0,1)*.5);return c*m[:,None]*warm
def mixc(a,b,k): return a+(b-a)*np.asarray(k)[:,None]
