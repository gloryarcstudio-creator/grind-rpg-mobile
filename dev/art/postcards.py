"""Открытки земель для окна «Сегодня»: python postcards.py ИМЯ LOADING ICONS. Берёт /tmp/shots/ИМЯ_N.png (tools/postcards.js), кладёт card0..5.jpg к картинам загрузки,
маленькие копии mini_N в значки (виды view_N режет chart.views), туда же fade.png: плавная тень под надписями"""
import sys,os,numpy as np
from PIL import Image
N,LOAD,ICONS=sys.argv[1:4];W,H=960,1000
MINI={0:(.30,.13,.62),1:(.36,.08,.62),2:(.44,.10,.56),3:(.28,.08,.62),4:(.30,.08,.60),5:(.26,.10,.62)}       # левый верхний угол и ширина в долях
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def grade(p,n):
    """чуть глубже тени и сочнее краски: картинка маленькая и лежит на тёмном окне"""
    g=p.mean(2,keepdims=True);p=np.clip(g+(p-g)*1.10,0,1);p=p+.35*(p*p*(3-2*p)-p)
    y,x=np.mgrid[0:H,0:W];v=1-.16*sm(.62,1.05,np.hypot((x/W-.5)*1.25,(y/H-.45)))[...,None];return np.clip(p*v,0,1)
def pal(im,to): im.convert('RGB').quantize(255,Image.Quantize.MEDIANCUT,dither=Image.Dither.FLOYDSTEINBERG).save(to)
for n in range(6):
    f=f'/tmp/shots/{N}_{n}.png'
    if not os.path.exists(f): continue
    p=np.asarray(Image.open(f).convert('RGB').resize((W,H),Image.LANCZOS),float)/255;im=Image.fromarray((grade(p,n)*255+.5).astype('uint8'));im.save(f'{LOAD}/card{n}.jpg',quality=88,optimize=True,progressive=True)
    x,y,w=MINI[n];x0,y0,w0=int(x*W),int(y*H),int(w*W);x0=min(x0,W-w0)
    pal(im.crop((x0,y0,x0+w0,y0+w0*140//224)).resize((224,140),Image.LANCZOS),f'{ICONS}/mini_{n}.png')
    print(n,os.path.getsize(f'{LOAD}/card{n}.jpg')>>10,'КБ')
a=np.zeros((128,8,4),'uint8');a[...,:3]=255;a[...,3]=(sm(0,.62,np.arange(128)/127.)*255+.5).astype('uint8')[:,None];Image.fromarray(a).save(f'{ICONS}/fade.png')
