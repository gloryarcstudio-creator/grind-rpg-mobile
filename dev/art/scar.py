"""Лист царапин для металла, Resources/Models/env/scar.png: серое ничего не меняет, светлое это след клинка, тёмное край борозды и выбоины, между ними плоские мазки с чёткой кромкой.
Лист повторяется без шва, на нём около двадцати сантиметров доспеха. Рисунок героя слишком крупный для таких линий, поэтому их добавляет шейдер (EmberMetal), и вблизи они остаются тонкими."""
import os,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
S=512;K=2;N=S*K;OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../UnityProject/Assets/Resources/Models/env/scar.png')
def wrap(d): return (d+N/2)%N-N/2
def planes(n,seed,long,tone):
    """мазки ножом: вытянутые ячейки под разными углами"""
    rng=np.random.default_rng(seed);c=rng.random((n,2))*N;a=rng.normal(.55,.45,n);v=rng.uniform(-1,1,n);y,x=np.mgrid[0:N,0:N];p=np.c_[x.ravel(),y.ravel()].astype(float);t=cKDTree(np.vstack([c+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]));_,q=t.query(p,k=7,workers=4);q=q%n
    d=wrap(p[:,None]-c[q]);u=d[...,0]*np.cos(a[q])+d[...,1]*np.sin(a[q]);w=-d[...,0]*np.sin(a[q])+d[...,1]*np.cos(a[q]);best=np.argmin((u/long)**2+w**2,1);return tone*v[q[np.arange(len(p)),best]].reshape(N,N)
def lines(n,seed,size,wide,light,dark):
    o=np.zeros((N,N));rng=np.random.default_rng(seed);y,x=np.mgrid[0:N,0:N]
    for _ in range(n):
        c=rng.random(2)*N;a=rng.normal(.55,.5) if rng.random()<.7 else rng.uniform(0,np.pi);L=rng.uniform(*size)*K;b=rng.uniform(-.0011,.0011)/K;W=rng.uniform(*wide)*K;k=rng.uniform(.45,1.);dx=wrap(x-c[0]);dy=wrap(y-c[1]);u=dx*np.cos(a)+dy*np.sin(a);w=-dx*np.sin(a)+dy*np.cos(a)-b*u*u;t=np.clip(1-np.abs(u)/L,0,1)**.5
        o=np.maximum(o,light*k*t*np.clip(1.3-np.abs(w)/(W*t+.3),0,1))-dark*k*t*np.clip(1.2-np.abs(w-W*1.9)/(W*t+.3),0,1)*(o<.05)
    return o
def dents(n,seed):
    rng=np.random.default_rng(seed);o=np.zeros((N,N));y,x=np.mgrid[0:N,0:N]
    for _ in range(n): c=rng.random(2)*N;r=rng.uniform(1.6,4.6)*K;d=np.hypot(wrap(x-c[0]),wrap(y-c[1])*rng.uniform(.8,1.5));o-=.30*np.clip(1.25-d/r,0,1);e=np.hypot(wrap(x-c[0]),wrap(y-c[1]-r*.8));o+=.16*np.clip(1-np.abs(e-r)/(.28*r),0,1)*(wrap(y-c[1])>0)
    return o
g=planes(150,3,2.6,.085)+planes(520,5,3.4,.050);g=nd.gaussian_filter(g,.8,mode='wrap')+lines(70,7,(14,62),(.7,1.3),.34,.16)+lines(190,9,(5,22),(.5,.8),.20,.08)+dents(16,11)
g=g.reshape(S,K,S,K).mean((1,3));g=g-g.mean();a=np.clip(np.round(128+255*g),0,255).astype(np.uint8);Image.fromarray(a).save(OUT,optimize=True);print(os.path.getsize(OUT)//1024,'КБ',a.min(),a.max())
