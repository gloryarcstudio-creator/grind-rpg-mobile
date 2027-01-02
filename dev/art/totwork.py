"""Роспись шерсти питомцев (версия 404): тонкие волоски и мягкие прядки вдоль роста шерсти, как мазки на портрете. Шум проведён вдоль поля направлений (свёртка по линиям), поэтому волоски изгибаются вместе с мехом.
Куда растёт шерсть, записал fur.record"""
import numpy as np
from scipy.spatial import cKDTree
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def silk(z,p,nn,K,fine=210.,clump=62.,amp=1.):
    """множитель светлоты и сила светлых кончиков для точек p"""
    X=np.array([-1,1,1.]);P,D,S,M=z['P']*X,z['D']*X,z['S'],z['M'];T=cKDTree(P)
    def go(q):
        d,i=T.query(q,k=3,workers=1);w=1/(d+2e-3);e=(D[i]*w[...,None]).sum(1);e=e-nn*(e*nn).sum(1)[:,None];return e/np.maximum(np.linalg.norm(e,axis=1),1e-6)[:,None],i[:,0]
    d0,i0=go(p);h=np.clip(S[i0],.03,.09)[:,None]*.13;a=K.noise(p,fine)-.5;b=K.noise(p+3.,clump)-.5;c=K.noise(p+7.,clump*.4)-.5
    for s in(1,-1):
        q=p.copy();d=d0
        for t in range(6): q=q+s*h*d;w=1-t/7.;a=a+w*(K.noise(q,fine)-.5);b=b+w*(K.noise(q+3.,clump)-.5);d,_=go(q)
    a,b=(x/max(x.std(),1e-6) for x in(a,b));a=np.clip(a,-2.2,2.2);b=np.clip(b,-2.,2.);m=np.where(z['face'][i0],M[i0],np.maximum(M[i0],.75));return 1+(.070*a+.060*b*amp+.08*c*amp**3)*(.25+.75*m),np.clip(sm(.5,1.9,b+.45*a),0,1)*m*amp**2
def coat(z,p,nn,o,c1,K,amp=1.):
    """мазки поверх готовой краски"""
    g,t=silk(z,p,nn,K,amp=amp);return np.clip(o*np.where(g<1,g,1)[:,None]**np.array([.85,1.08,1.2])*np.where(g>1,g,1)[:,None]+(t*.16)[:,None]*(np.clip(o*1.7+np.array([.10,.08,.05]),0,1)-o),0,1)
def moonlit(p,nn,o,c0,al,bulge,K):
    """оленёнок: рожки как подсвеченное изнутри голубое стекло с белыми краями и искорками, месяц на лбу белый, чуть пушистый"""
    o=o.copy();f=(al>60)&(al<96)
    if f.any():
        q=p[f];y=sm(np.quantile(q[:,1],.02),np.quantile(q[:,1],.98),q[:,1]);b=sm(.35,.75,bulge[f]);v=np.abs(K.fbm(q+3.,26.,3));t=np.clip(.16+.42*y+.34*b+.20*K.fbm(q,11.,2)+.24*sm(.07,.0,v),0,1);x=np.array([0,.35,.7,1.]);Y=np.array([[.40,.64,.92],[.56,.80,.98],[.77,.93,1.],[.97,1.,1.]]);c=np.stack([np.interp(t,x,Y[:,i]) for i in range(3)],1);d=sm(.90,.97,K.noise(q+9.,95.));o[f]=c+(1-c)*d[:,None]*.8
    f=(al>105)&(al<125)
    if f.any(): o[f]=np.clip(np.array([.93,.95,1.])*(.90+.10*sm(.3,.7,bulge[f])+.05*K.fbm(p[f]*[1,1,.4],120.,2))[:,None],0,1)
    return o
