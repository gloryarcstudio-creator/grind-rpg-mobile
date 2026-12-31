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
# Земля: сумрак, свет за спиной, цвет теней; босс: сколько света и где глаза (точки кадра 1440 на 1920); бойцы сзади наперёд: кто, середина x, верх y, сторона, зеркало, темнота
SCENE={0:dict(dusk=.62,glow=0xFFA03A,shade=0x2A2E5A,lit=1.0,eyes=[(574,676,70,0xFFB020,.8),(858,668,70,0xFFB020,.8)],who=[('iskra',720,935,1060,0,0)]),
 1:dict(dusk=.62,glow=0xFFC25A,shade=0x1E3A62,lit=.80,eyes=[(619,671,85,0xFFA028,.9),(859,671,85,0xFFA028,.9)],who=[('veresk',375,800,860,1,.14),('lisa',1065,800,860,0,.14),('iskra',722,1050,920,0,0)]),
 2:dict(dusk=.64,glow=0x7CDCFF,shade=0x18306A,lit=1.0,eyes=[(617,749,56,0x60F0FF,.9),(769,749,56,0x60F0FF,.9)],who=[('grom',385,790,860,1,.14),('klyk',1065,790,860,0,.14),('iskra',722,1050,920,0,0)]),
 3:dict(dusk=.70,glow=0xFF9A3C,shade=0x3E2038,lit=.92,eyes=[(561,739,74,0x9CFF40,.8),(866,739,74,0x9CFF40,.8)],who=[('sever',385,800,860,0,.14),('yara',1065,800,860,0,.14),('iskra',722,1050,920,0,0)]),
 4:dict(dusk=.72,glow=0xFF6A2A,shade=0x2A1838,lit=1.05,eyes=[(550,739,72,0xFFC030,.9),(902,739,72,0xFFC030,.9)],who=[('vikhr',390,800,860,1,.14),('zola',1065,800,860,0,.14),('iskra',722,1050,920,0,0)]),
 5:dict(dusk=.80,glow=0x50F0A8,shade=0x1C1840,lit=.86,eyes=[(625,740,80,0x40FFA8,.8),(882,733,80,0x40FFA8,.8)],who=[('bulat',375,800,860,1,.14),('voron',1060,810,840,0,.14),('iskra',722,1050,920,0,0)])}
PAD=170
BOSS=os.environ.get('BOSS','/tmp/keyart')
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
def ground(i):
    s=SCENE[i];c=P.ground('pz',i);g=rgb(s['glow']);sh=rgb(s['shade']);L=c.mean(-1,keepdims=True)
    c=np.asarray(Image.fromarray((c*255).astype(np.uint8)).resize((W,H),Image.LANCZOS),F)/255 if c.shape[1]!=W else c;c=kuwahara(c,7).astype(F);L=c.mean(-1,keepdims=True)
    r=np.hypot((X-.5)/.50,(Y-.40)/.30);h=np.exp(-r*r*1.1)[...,None];q=(1-s['dusk'])+s['dusk']*h;c=c*(.34+.66*q)*(1-.35*(1-h))+sh*(1-L)*.30*(1-h);c=1-(1-np.clip(c,0,1))*(1-h*g*.62)
    c=P.rich(c,1.30,.20);b=P.ramp(.64,.86,Y)[...,None];c=c*(1-.70*b)+sh*.22*b;return np.clip(c,0,1)
def light(c,a,glow,k,w=16,side=1.):
    """кромка света из-за спины по краю фигуры"""
    e=nd.gaussian_filter(a,w);gx=nd.sobel(e,1)*w*.18;gy=nd.sobel(e,0)*w*.18;r=np.clip(-(gx*side*.9)-gy*-.0+np.abs(gx)*.35+np.clip(gy,0,None)*.75,0,1)*a;return 1-(1-c)*(1-np.clip(r[...,None]*glow*k,0,1))
def boss(i):
    """босс крупно: снимок keyart.sh (модель под мягким светом), мазок как у героев, кромка света из-за спины и горящие глаза"""
    s=SCENE[i];g=rgb(s['glow']);sh=rgb(s['shade']);im=Image.open(f'{BOSS}/b{i}.png').convert('RGBA').convert('RGBa');im=im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
    v=np.asarray(im.convert('RGBA'),F)/255;c,a=v[...,:3],v[...,3];c=c*.50+.50*kuwahara(c,3).astype(F);c=np.clip(c*s.get('lit',1.05),0,1);c=P.rich(c,1.06,.16);c=c*.90+(g*.55+sh*.45)*.10  # немного дымки: босс дальше героев
    f=P.ramp(.42,.70,Y)[...,None];c=c*(1-.62*f)+sh*.34*f                                        # к низу уходит в сумрак: там лица героев
    d=np.clip(np.hypot((X-.5)/.42,(Y-.42)/.24)-.75,0,1)[...,None];c=c*(1-.30*d)+sh*.16*d      # плечи тише морды
    for w,k in((26,.55),(9,.95)): c=light(c,a,g,k,w)
    for x,y,r,h,k in s.get('eyes',()): q=np.hypot(X*W-x,Y*H-y);e=np.exp(-(q/r)**2)*.55+np.exp(-(q/(r*.34))**2)*.5;c=1-(1-c)*(1-np.clip(e[...,None]*rgb(h)*k,0,1))
    return np.clip(c,0,1),a*P.ramp(.90,.74,Y)*P.ramp(0,.09,np.minimum(X,1-X))   # на планшете видны края картины: плечи тают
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
        else: b=Image.fromarray((ground(i)*255+.5).astype(np.uint8));f=P.pack(*front(i))
        if to and not os.environ.get('MID'): b.resize((1080,1440),Image.LANCZOS).save(f'{to}/back{i}.jpg',quality=84,optimize=True,progressive=True);m.convert('RGBa').resize((1080,1440),Image.LANCZOS).convert('RGBA').save(f'{to}/mid{i}.png',optimize=True);f.save(f'{to}/front{i}.png',optimize=True)
        p=b.convert('RGBA');p.alpha_composite(m);p.alpha_composite(f);p=p.convert('RGB').resize((660,880),Image.LANCZOS);p.paste(L,(330-L.width//2,int(62*q)),L);d=ImageDraw.Draw(p)
        for z in(-1,1): d.line((330+z*203,0,330+z*203,880),fill=(255,255,255))
        d.rectangle((160,779,500,836),fill=(16,23,32));S.paste(p,(i%3*660,i//3*880))
    S.save(f'/tmp/shots/{out}.jpg',quality=88)
if __name__=='__main__': cut() if sys.argv[1]=='cut' else main(*sys.argv[1:3])
