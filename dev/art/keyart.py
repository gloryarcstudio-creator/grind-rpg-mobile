"""Обложки загрузки: нарисованные герои по пояс, за ними босс и его земля в вечернем свете.
python keyart.py cut            вырезает героев: painted/p_X_1.png и маска painted/mask_X.png → painted/cut/X.png (в архив и репозиторий не кладём, пересобираются за полминуты)
python keyart.py СБОРКА [ПАПКА]  складывает шесть обложек из снимков tools/poster.js (имя снимков pz): СБОРКА.jpg для просмотра, с ПАПКОЙ ещё back, mid и front для Resources/Loading.
Маски сделаны сетью isnet-anime (github.com/danielgatis/rembg, лицензия MIT) и поправлены в FIX."""
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
import poster as P
from faces import kuwahara
HERE=os.path.dirname(os.path.abspath(__file__));PT=HERE+'/painted/';CUT=PT+'cut/';F=np.float32
W,H=1440,1920
rgb=lambda h:np.array([h>>16&255,h>>8&255,h&255],F)/255
# чего сеть не увидела в темноте: многоугольники в точках портрета
FIX=dict(iskra=[[(690,660),(752,668),(790,720),(822,800),(856,900),(900,1024),(600,1024),(640,800)]])
def cut():
    os.makedirs(CUT,exist_ok=True)
    for f in sorted(os.listdir(PT)):
        if not f.startswith('mask_'): continue
        n=f[5:-4];c=np.asarray(Image.open(f'{PT}p_{n}_1.png').convert('RGB'),F)/255;m=Image.open(PT+f).convert('L');d=ImageDraw.Draw(m)
        for q in FIX.get(n,[]): d.polygon(q,fill=255)
        a=np.asarray(m,F)/255;a=np.clip((a-.10)/.80,0,1);a=np.minimum(a,nd.gaussian_filter(nd.minimum_filter(a,3),.7)+a*.25);L,k=nd.label(a>.3);
        if k>1: z=nd.sum(a>.3,L,range(1,k+1));keep=np.isin(L,[i+1 for i in range(k) if z[i]>900]);a=a*nd.binary_dilation(keep,iterations=4)
        s=(a>.97).astype(F);w=nd.gaussian_filter(s,5)+1e-4;inner=np.stack([nd.gaussian_filter(c[...,i]*s,5)/w for i in range(3)],-1);t=np.clip((.97-a)/.5,0,1)[...,None]*np.clip(w*4,0,1)[...,None];c=c*(1-t)+inner*t
        Image.fromarray((np.dstack([c,a])*255+.5).astype(np.uint8),'RGBA').save(f'{CUT}{n}.png',optimize=True)
# Картина босса (painted/b_X.webp): сторона в точках кадра 1440 на 1920, какая точка картины встаёт на середину кадра, где глаза на картине и на какой высоте им быть (под названием);
# свет за спиной и цвет теней для героев; бойцы сзади наперёд: кто, середина x, верх, сторона, отражён ли, насколько притушен
B,T,Z=755,905,1125
SCENE={0:dict(boss='bear',side=1400,at=.545,eyes=.435,y=735,glow=0xFFA03A,shade=0x22203A,who=[('iskra',720,1010,1000,0,0)]),
 1:dict(boss='golem',side=1560,at=.485,eyes=.405,y=715,glow=0xFFB04A,shade=0x1C2A3E,who=[('veresk',385,T+45,780,1,.10),('lisa',1056,T+45,780,0,.10),('iskra',722,Z,850,0,0)]),
 2:dict(boss='frost',side=1620,at=.475,eyes=.457,y=725,glow=0x7CDCFF,shade=0x14284E,who=[('grom',389,T-10,780,1,.10),('klyk',1053,T-10,780,0,.10),('iskra',722,Z,850,0,0)]),
 3:dict(boss='king',side=1330,at=.475,eyes=.525,y=705,glow=0xFFB450,shade=0x2E1C38,who=[('sever',389,T,780,0,.10),('yara',1052,T,780,0,.10),('iskra',722,Z,850,0,0)]),
 4:dict(boss='dragon',side=1370,at=.590,eyes=.365,y=665,glow=0xFF6A2A,shade=0x2A121E,who=[('vikhr',389,T+10,780,1,.10),('zola',1053,T+10,780,0,.10),('iskra',722,Z,850,0,0)]),
 5:dict(boss='necro',side=1440,at=.545,eyes=.425,y=690,glow=0x50F0A8,shade=0x1C1840,who=[('bulat',389,T+10,780,1,.10),('voron',1057,T+10,770,0,.10),('iskra',722,Z,850,0,0)])}
PAD=170
def tips(im,dome=False):
    """что обрезано верхним краем портрета (рог, ухо), продолжаем вверх до острия; возвращает картину, выросшую на PAD точек сверху"""
    v=np.asarray(im,F)/255;n=v.shape[1];o=np.zeros((v.shape[0]+PAD,n,4),F);o[PAD:]=v;o[...,:3]*=o[...,3:];p=o.copy();a=v[2,:,3]>.5;L,k=nd.label(a)
    for j in range(1,k+1):
        q=np.where(L==j)[0]
        if len(q)<12: continue
        def mid(y,c): z=np.where(v[y,:,3]>.5)[0];z=z[np.abs(z-c)<len(q)*1.1];return z.mean() if len(z) else c
        c0=q.mean();sl=np.clip((c0-mid(46,c0))/44,-1.4,1.4);w0=len(q);T=int(w0*.36) if dome else min(PAD-6,int(w0*1.15+18))
        for t in range(1,T):
            u=t/T;k_=max((1-u*u)**.5 if dome else (1-u)**.72,.02);c=c0+sl*t*(1-.35*u);src=min(3+int(t*.55),v.shape[0]-1);x=np.arange(int(c-w0*.62*k_-3),int(c+w0*.62*k_+4));x=x[(x>=0)&(x<n)];xs=(x-c)/k_+mid(src,c0+(-sl)*src);row=p[PAD+src];o[PAD-t,x]=np.stack([np.interp(xs,np.arange(n),row[:,m]*(L_mask(row[:,3],mid(src,c0),w0))) for m in range(4)],-1)
        o[PAD-2:PAD+3]=(o[PAD-4:PAD+1]+o[PAD-2:PAD+3]+o[PAD:PAD+5])/3
    b=nd.gaussian_filter(o[:PAD+6],(1.1,.8,0));o[:PAD-4]=b[:PAD-4];o[...,:3]/=np.maximum(o[...,3:],1e-4);return np.clip(o,0,1)
def L_mask(a,c,w): x=np.arange(len(a));return (np.abs(x-c)<w*1.0).astype(F)
def grid(): y,x=np.mgrid[0:H,0:W].astype(F);return x/W,y/H
X,Y=grid()
def canvas(i):
    """картина босса на кадре обложки; что за её краем, продолжено отражением и размыто: чем дальше, тем сильнее"""
    s=SCENE[i];n=s['side'];im=Image.open(f"{PT}b_{s['boss']}.webp").convert('RGB').resize((n,n),Image.LANCZOS);v=np.asarray(im,F)/255;x0=int(W/2-s['at']*n);y0=int(s['y']-s['eyes']*n)
    yy=np.arange(H)-y0;xx=np.arange(W)-x0;f=lambda q:np.where(q<0,-q,np.where(q>=n,2*n-2-q,q)).clip(0,n-1);c=v[f(yy)][:,f(xx)];out=np.maximum(np.maximum(-yy,yy-n+1)[:,None],np.maximum(-xx,xx-n+1)[None]).clip(0).astype(F)
    return c,out,(x0,y0,n)
def far(i):
    """даль: та же картина, размытая до пятен света, темнее книзу"""
    s=SCENE[i];c,_,_=canvas(i);g=rgb(s['glow']);sh=rgb(s['shade']);b=np.stack([nd.gaussian_filter(c[...,k],70,mode='nearest') for k in range(3)],-1);b=P.rich(b*.86,1.18,.06)
    r=np.hypot((X-.5)/.52,(Y-.38)/.30);b=1-(1-b)*(1-np.exp(-r*r*1.2)[...,None]*g*.16);q=P.ramp(.62,.90,Y)[...,None];return np.clip(b*(1-.66*q)+sh*.24*q,0,1)
def light(c,a,glow,k,w=16,side=1.):
    """кромка света из-за спины по краю фигуры"""
    e=nd.gaussian_filter(a,w);gx=nd.sobel(e,1)*w*.18;gy=nd.sobel(e,0)*w*.18;r=np.clip(-(gx*side*.9)-gy*-.0+np.abs(gx)*.35+np.clip(gy,0,None)*.75,0,1)*a;return 1-(1-c)*(1-np.clip(r[...,None]*glow*k,0,1))
def boss(i):
    """босс с картины: края тают в дали, низ уходит в сумрак, там лица героев"""
    s=SCENE[i];sh=rgb(s['shade']);c,out,_=canvas(i);o=nd.gaussian_filter(out,14)
    for w,d0,d1 in((7,2,26),(18,20,80),(45,70,190)): q=P.ramp(d0,d1,o)[...,None];c=c*(1-q)+np.stack([nd.gaussian_filter(c[...,k],w,mode='nearest') for k in range(3)],-1)*q   # за краем картины резкость уходит постепенно
    a=P.ramp(0,210,Y*H)*P.ramp(0,110,np.minimum(X,1-X)*W)
    f=P.ramp(.50,.80,Y)[...,None];c=c*(1-.55*f)+sh*.30*f;return np.clip(c,0,1),a*P.ramp(.92,.74,Y)
def hero(n,x,y,side,flip):
    q=tips(Image.open(f'{CUT}{n}.png').convert('RGBA'),n=='vikhr');up=int(PAD*side/1024);y=y-up;im=Image.fromarray((q*255+.5).astype(np.uint8),'RGBA').convert('RGBa').resize((side,side+up),Image.LANCZOS);im=im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im;o=Image.new('RGBa',(W,H));o.paste(im,(x-side//2,y));v=np.asarray(o.convert('RGBA'),F)/255;return v[...,:3],v[...,3].copy()
def front(i):
    s=SCENE[i];g=rgb(s['glow']);sh=rgb(s['shade']);C=np.zeros((H,W,3),F);A=np.zeros((H,W),F)
    for n,x,y,side,flip,dim in s['who']:
        c,a=hero(n,x,y,side,flip);end=(y+side)/H;fade=P.ramp(end-.002,end-.10,Y) if end<.995 else 1;a=a*fade
        shd=np.clip(nd.gaussian_filter(a,26)*1.25,0,1)*.62;C=C*(1-shd[...,None])          # тень на тех, кто сзади
        c=np.clip(c*(1.12-dim)+sh*dim*.5,0,1);c=light(c,a,g,.9,10,-1. if x<W/2-40 else 1.);C=C*(1-a[...,None])+c*a[...,None];A=A+a*(1-A)
    C=C/np.maximum(A,1e-4)[...,None]
    m=P.ramp(.77,.95,Y)*.93;d=sh*.42;C=(C*A[...,None]*(1-m[...,None])+d*m[...,None]);A2=A*(1-m)+m;return np.clip(C/np.maximum(A2,1e-4)[...,None],0,1),A2   # внизу дымка: под ней строка совета
def main(out,to=None):
    S=Image.new('RGB',(1980,1760));L=Image.open(HERE+'/../UnityProject/Assets/Resources/Icons/logo_ru.png').convert('RGBA');q=880/1560;L=L.resize((int(640*q),int(400*q)),Image.LANCZOS);only=[int(v) for v in os.environ.get('LANDS','012345')]
    for i in only:
        m=P.pack(*boss(i));L_=HERE+'/../UnityProject/Assets/Resources/Loading/'
        if os.environ.get('MID'):                                               # меняются только боссы: земля и герои берутся готовые
            b=Image.open(f'{L_}back{i}.jpg').convert('RGB').resize((W,H),Image.LANCZOS);f=Image.open(f'{L_}front{i}.png').convert('RGBA');f=f if f.size==(W,H) else f.convert('RGBa').resize((W,H),Image.LANCZOS).convert('RGBA')
            if to: m.convert('RGBa').resize((1080,1440),Image.LANCZOS).convert('RGBA').save(f'{to}/mid{i}.png',optimize=True)
        else: b=Image.fromarray((far(i)*255+.5).astype(np.uint8));f=P.pack(*front(i))
        if to and not os.environ.get('MID'): b.resize((1080,1440),Image.LANCZOS).save(f'{to}/back{i}.jpg',quality=84,optimize=True,progressive=True);m.convert('RGBa').resize((1080,1440),Image.LANCZOS).convert('RGBA').save(f'{to}/mid{i}.png',optimize=True);f.save(f'{to}/front{i}.png',optimize=True)
        p=b.convert('RGBA');p.alpha_composite(m);p.alpha_composite(f);p=p.convert('RGB').resize((660,880),Image.LANCZOS);p.paste(L,(330-L.width//2,int(62*q)),L);d=ImageDraw.Draw(p)
        for z in(-1,1): d.line((330+z*203,0,330+z*203,880),fill=(255,255,255))
        d.rectangle((160,779,500,836),fill=(16,23,32));S.paste(p,(i%3*660,i//3*880))
    S.save(f'/tmp/shots/{out}.jpg',quality=88)
if __name__=='__main__': cut() if sys.argv[1]=='cut' else main(*sys.argv[1:3])
