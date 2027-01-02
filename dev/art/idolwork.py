"""Роспись спящего Титана (версия 403): холодный тёсаный камень Голема карьера (cragwork), мох сверху, потёки снизу, остатки позолоты на обручах, жар в глубоких трещинах.
Рыжие трещины светятся сами (метка 249), но тем ярче, чем светлее тон фигуры: его поднимает Podium с каждым найденным самоцветом."""
import numpy as np,cragwork as CW
from cragwork import sm,mix,hexc
def paint(p,nn,c0,bulge,far,near,K,green,gold,core,eye):
    g=np.full_like(c0,.5)*[.94,1.,1.10];c=np.clip(CW.stone(p,nn,g,bulge,K,p[green][::5] if green.any() else None)*1.62,0,1)
    # мох сам лёг на всё, что смотрит вверх, и в тень щелей
    up=sm(.42,.90,nn[:,1]+.42*(K.noise(p,9.)-.5)+.30*(K.noise(p+3,34.)-.5))*sm(.5,1.6,p[:,1]+.5*K.noise(p,2.));m=np.clip(up,0,1);m=np.where(gold,m*.5,m);c=mix(c,np.clip(CW.moss(p,nn,g,bulge,K)*1.38,0,1),m*(~green))
    c[green]=np.clip(CW.moss(p[green],nn[green],g[green],bulge[green],K)*1.42,0,1)
    # дождь: тёмные потёки вниз по камню
    run=sm(.60,.80,K.noise(p*np.array([1,.10,1]),13.))*sm(.9,.2,np.abs(nn[:,1]))*(~green);c=c*(1-.24*run)[:,None]*(1-run[:,None]*[.06,.0,-.02])
    # позолота стёрлась, осталась в ямках
    f=gold&~green;k=sm(.50,.66,K.fbm(p,26.,3)*.5+.5+.35*(1-bulge)-.18);c[f]=mix(c[f]*[1.02,.98,.90],np.tile(hexc(0xB88A3C),(f.sum(),1))*(.75+.5*K.noise(p[f],60.))[:,None],k[f]*.8)
    c=c*(1-.55*core)[:,None];c=mix(c,np.tile(hexc(0x0E0D12),(len(p),1)),.85*eye)
    # жар: редкие глубокие трещины, вокруг них камень обожжён
    w=p+.045*np.c_[K.fbm(p+3,7.,2),K.fbm(p+7,7.,2),K.fbm(p+11,7.,2)];v=np.abs(K.fbm(w+2,4.2,3));v2=np.abs(K.fbm(w+9,8.,2));m1=sm(.46,.60,K.noise(p+1,3.2));m2=sm(.60,.74,K.noise(p+8,4.4));q=np.maximum(sm(.046,.010,v)*m1,sm(.030,.006,v2)*m2)*(~green)*(1-m);b=np.maximum(np.exp(-v/.075)*m1,np.exp(-v2/.05)*m2)*(~green);q=np.maximum(q,core*.9*sm(.06,.015,np.abs(K.fbm(w+5,9.,3))))
    c=c*(1-.45*b)[:,None];return mix(np.clip(c,0,1),np.stack([np.full(len(p),.98),.20+.24*q,np.full(len(p),.04)],1),sm(.35,.75,q))
