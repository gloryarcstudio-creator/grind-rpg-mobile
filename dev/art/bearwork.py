"""Роспись Шатуна по портрету (версия 402): пряди гривы волосками вдоль каждой ленты, корни глубже, концы выгоревшие. Оси лент пишет mane.LOG через ursine.grown."""
import numpy as np
from scipy.spatial import cKDTree
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def paint(p,nn,c0,col,k,al,bulge,K,Q):
    f=al==248
    if f.any():
        X=np.array([-1,1,1.]);P=Q[:,:3]*X;q=p[f];_,j=cKDTree(P).query(q,k=5,workers=1);e=q[:,None]-P[j];Y=Q[j,6:9]*X;D=Q[j,3:6]*X;v=(e*Y).sum(2);h=np.linalg.norm(e-D*(e*D).sum(2)[...,None],axis=2)/np.maximum(Q[j,9],.004);b=h.argmin(1);a=np.arange(len(q));j=j[a,b];v=v[a,b];l=Q[j,10]+(e[a,b]*Q[j,3:6]*X).sum(1);i=Q[j,11];w=np.maximum(Q[j,9],.004)
        u=np.c_[v*1.+i*3.17,l,i*1.7];u[:,0]+=.006*K.fbm(u*[1,.5,1],14.,1)
        g1=K.fbm(u*[1,.045,1],95.,2);g2=K.fbm(u*[1,.03,1]+5.,230.,1);g3=K.fbm(u*[1,.4,1]+9.,12.,1);edge=sm(.45,1.02,np.abs(v)/w)
        z=1+.26*sm(-.45,.45,g1)-.13+.18*sm(-.5,.5,g2)-.09+.08*g3-.24*edge;z=np.clip(z,.45,1.5);col[f]=np.clip(c0[f]*np.where(z<1,z,1)[:,None]**np.array([.80,1.08,1.25])*np.where(z>1,z,1)[:,None]+np.maximum(z-1.12,0)[:,None]*np.array([.20,.14,.07]),0,1)
    return col
