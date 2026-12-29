"""Иконка приложения: Искра с поднятым мечом на ночном небе, за спиной огонь. python appicon.py ИМЯ КУДА.png
Снимок бойца делает tools/poster.js: WIDE=1 W=1024 H=1024 node poster.js ИМЯ icon"""
import sys,math,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
from poster import layers,bleed
N=1024
def tongue(d,x,y,w,h,lean,fill):
    """язык огня: капля с загнутым кончиком"""
    L=[];Rr=[]
    for i in range(25): t=i/24;b=w*.5*(.62+.50*math.sin(math.pi*min(1,t*1.5+.12)) if t<.5 else .62+.50*math.sin(math.pi*.87))*(1-t*t)**.9*(1-.35*t);c=x+lean*(1-math.cos(t*4.2))*.7;L.append((c-b,y-h*t));Rr.append((c+b,y-h*t))
    d.polygon(L+Rr[::-1],fill=fill)
def back():
    y,x=np.mgrid[0:256,0:256]/255.;r=np.hypot(x-.56,y-.44);top,low=np.array([22,34,74.]),np.array([74,30,84.]);c=top+(low-top)*y[...,None]
    glow=np.clip(1-r/.62,0,1)[...,None]**1.5;c=c+(np.array([255,176,64.])-c)*glow*.95;im=Image.fromarray(c.clip(0,255).astype(np.uint8)).resize((N,N),Image.BICUBIC)
    ray=Image.new('L',(N,N),0);d=ImageDraw.Draw(ray);cx,cy=.56*N,.44*N
    for k in range(14): a=k*2*math.pi/14+.1;d.polygon([(cx,cy),(cx+1500*math.cos(a-.10),cy+1500*math.sin(a-.10)),(cx+1500*math.cos(a+.10),cy+1500*math.sin(a+.10))],fill=46)
    im.paste((255,214,120),(0,0),ray.resize((512,512)).filter(ImageFilter.GaussianBlur(2)).resize((N,N)))
    big=Image.new('RGB',(N*2,N*2));big.paste(im.resize((N*2,N*2)));d=ImageDraw.Draw(big);F=[(.00,.30,.42,.05),(.15,.24,.30,-.04),(.31,.24,.34,.05),(.52,.26,.34,-.04),(.72,.24,.40,.05),(.87,.24,.50,-.05),(1.0,.28,.62,.04)]
    for s,col in((1.,(214,52,28)),(.74,(246,120,30)),(.46,(255,204,70))):
        for q,w,h,l in F: tongue(d,q*2*N,2.05*N,w*2*N*s,h*2*N*s*(1 if s==1 else .92),l*2*N,col)
    return big.resize((N,N),Image.LANCZOS)
if __name__=='__main__':
    _,f=layers(sys.argv[1],'icon');f=bleed(f).resize((N,N),Image.LANCZOS);a=f.getchannel('A');im=back().convert('RGBA')
    f=ImageEnhance.Color(ImageEnhance.Brightness(f).enhance(1.05)).enhance(1.12);f.putalpha(a)
    ring=a.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:min(255,int(v*1.4)));halo=a.resize((256,256)).filter(ImageFilter.GaussianBlur(9)).resize((N,N))
    im.paste((255,190,80),(0,0),halo.point(lambda v:int(v*.55)));im.paste((24,18,34),(0,0),ring);im.alpha_composite(f)
    d=ImageDraw.Draw(im);rng=random.Random(11)      # искры
    for _ in range(13):
        x,y,s=rng.uniform(.03,.97)*N,rng.uniform(.05,.75)*N,rng.uniform(5,13)
        if a.getpixel((int(x),int(y)))<8 and ring.getpixel((int(x),int(y)))<8: d.polygon([(x,y-s*1.4),(x+s,y),(x,y+s*1.4),(x-s,y)],fill=(255,226,120))
    im.convert('RGB').save(sys.argv[2],optimize=True)
