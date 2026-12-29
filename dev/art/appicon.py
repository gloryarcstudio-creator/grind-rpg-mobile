"""Иконка приложения: python appicon.py [КУДА.png]. Лицо Искры крупно из painted/p_iskra_1.png, за спиной ночь, снизу зарево и искры. Углы скругляют сами магазины"""
import sys,os
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/../UnityProject/Assets/Art/AppIcon.png';N=1024
im=Image.open(HERE+'/painted/p_iskra_1.png').convert('RGB');W=im.width;x,y,s=.10,.02,.74
im=im.crop((int(x*W),int(y*W),int((x+s)*W),int((y+s)*W))).resize((N,N),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2,60,2));a=np.asarray(im,float)/255
Y,X=np.mgrid[0:N,0:N]/N;L=a.max(-1);sat=nd.gaussian_filter(L,2)
# Фон на живописи тёмный: заливаем его от краёв, фигура остаётся как есть
dark=nd.gaussian_filter(L,3)<.30;lab,n=nd.label(dark);keep=set(np.unique(np.r_[lab[0],lab[:int(N*.62),0],lab[:int(N*.60),-1]]))-{0};bg=np.isin(lab,list(keep))
bg=nd.binary_opening(bg,iterations=9);m=nd.gaussian_filter(nd.binary_erosion(bg,iterations=2).astype(float),5)[...,None]*np.clip((.93-Y)/.20,0,1)[...,None]
# Рыжее на синем видно лучше всего
r=np.hypot((X-.52)/.62,(Y-.40)/.62);C=np.array([[.20,.66,.80],[.08,.38,.60],[.07,.17,.42],[.06,.07,.22]]);g=np.stack([np.interp(r,[0,.55,1.05,1.5],C[:,i]) for i in range(3)],-1)
g=g+np.array([1.,.42,.10])*(np.clip((Y-.52)/.34,0,1)**1.6*.75)[...,None]
rng=np.random.default_rng(5);f=sum(nd.zoom(rng.random((int(N/q)+4,int(N/(q*.5))+4)),(q,q*.5),order=3)[:N,:N]*w for q,w in((240,.5),(110,.3),(50,.2)));f=(f-f.mean())/f.std();g=np.clip(g*(1+.13*f)[...,None],0,1)
o=a*(1-m)+np.clip(g+a*.35,0,1)*m
for _ in range(38):
    cx,cy,q=rng.random()*N,rng.random()*N*.8,rng.uniform(3,9);d2=(X*N-cx)**2+((Y*N-cy)*.8)**2;k=m[...,0];e=(np.exp(-d2/(2*q*q*5))*.6*k)[...,None];o=o*(1-e)+np.array([1,.45,.10])*e;e=(np.exp(-d2/(2*q*q*.5))*k)[...,None];o=o*(1-e)+np.array([1,.86,.45])*e
o*=np.clip(1.12-.42*np.clip(np.hypot(X-.5,Y-.45)-.35,0,1),.6,1.12)[...,None];o=np.clip(o*1.05,0,1)
Image.fromarray((o*255+.5).astype('uint8')).save(OUT,optimize=True)
