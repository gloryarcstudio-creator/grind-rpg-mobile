"""последний слой прилавка: лёгкий мазок, тень по скату полога, тёплый свет фонарей на заднем пологе. python3 stallpaint.py СНИМКИ ИКОНКИ"""
import sys;import numpy as np
from PIL import Image,ImageFilter
from faces import kuwahara
S,O=sys.argv[1:3];
def load(n):
    """снимок вдвое крупнее нужного: сжимаем с умножением на непрозрачность, кромка выходит гладкой"""
    a=np.asarray(Image.open(f'{S}/{n}.png').convert('RGBA')).astype(float)/255;a[...,:3]*=a[...,3:];h,w=a.shape[:2];a=a.reshape(h//2,2,w//2,2,4).mean((1,3));a[...,:3]/=np.maximum(a[...,3:],1e-3);return a
def brush(a,r=2,k=.55): c=a.copy();c[...,:3]=a[...,:3]*(1-k)+kuwahara(a[...,:3],r)[...,:3]*k;return c
def save(a,n): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{O}/{n}.png',optimize=True);print(n,a.shape)
def fbm(h,w,seed):
    r=np.random.default_rng(seed);t=np.zeros((h,w))
    for s,k in((12,.5),(30,.3),(80,.2)): t+=k*np.asarray(Image.fromarray((r.random((s//2,s))*255).astype(np.uint8)).resize((w,h),3))/255
    return t
t=brush(load('top'));H,W=t.shape[:2];y=np.arange(H)[:,None]/H;x=np.arange(W)[None]/W
hill=np.clip((.262-y)/.20,0,1)                                   # скат: сверху темнее, у кромки светлее
red=(t[...,0]-t[...,2]>.25)&(t[...,1]<.45);cream=(t[...,:3].min(2)>.45)&(y<.42)
m=np.where((red|cream)&(y<.42),1.,0.);m=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))/255
tone=(1-.26*hill**1.2)*(.90+.20*fbm(H,W,7))*(1-.16*np.abs(x*2-1)**3);t[...,:3]*=(1-m+m*tone)[...,None]
b=brush(load('back'));g=np.zeros((H,W))
for cx in(313/1440,1127/1440): g+=np.exp(-(((x-cx)*W/150)**2+((y-345/720)*H/150)**2))
b[...,:3]=b[...,:3]*(.92+.9*g[...,None]*np.array([1.5,.95,.5]))+g[...,None]*np.array([.42,.24,.07])*.7
b[...,:3]*=1-.55*np.exp(-((y-.36)/.09)**2)[...,None]              # тень под пологом
save(t,'stall_top');save(b,'stall_back')

def bend(a,moves):
    """мягкий сдвиг лица: moves = (x, y, dx, dy, радиус). Так у продавщицы приподняты уголки губ и брови"""
    H,W=a.shape[:2];Y,X=np.mgrid[:H,:W].astype(float);U=X.copy();V=Y.copy()
    for x,y,dx,dy,r in moves: k=np.exp(-((X-x)**2+(Y-y)**2)/r**2);U-=dx*k;V-=dy*k
    U=np.clip(U,0,W-1.001);V=np.clip(V,0,H-1.001);i=V.astype(int);j=U.astype(int);f=(V-i)[...,None];g=(U-j)[...,None]
    return (a[i,j]*(1-g)+a[i,j+1]*g)*(1-f)+(a[i+1,j]*(1-g)+a[i+1,j+1]*g)*f
def lit(a,x,y,rx,ry,k): Y,X=np.mgrid[:a.shape[0],:a.shape[1]];m=np.exp(-(((X-x)/rx)**2+((Y-y)/ry)**2)**2)[...,None];c=a.copy();c[...,:3]=np.clip(a[...,:3],0,1)**(1-.20*k*m)*(1+.12*k*m*np.array([1.1,1,.9]));return c
def grin(a,x,y,w,h):
    """открытая улыбка: тёмный серп, сверху зубы, снизу губа"""
    Z=6;H,W=a.shape[:2];x0,y0=int(x-w-4),int(y-h-4);n,m=int(2*h+14),int(2*w+8);Y,X=np.mgrid[:n*Z,:m*Z]/Z;u=(X+x0-x)/w;v=Y+y0-y;top=-h*.40*u**2+.2;low=h*(1-u**2)-h*.40*u**2;ins=np.abs(u)<1
    layer=np.zeros((n*Z,m*Z,4))
    def lay(mask,c): layer[mask]=[*c,1]
    lay(ins&(v>top-.5)&(v<low+1.5),(.60,.25,.21));lay(ins&(v>top+.35)&(v<low),(.27,.07,.08));lay(ins&(v>top+.35)&(v<np.minimum(low-.3,top+.35+(low-top)*.48))&(np.abs(u)<.86),(.97,.93,.87))
    L=layer.reshape(n,Z,m,Z,4);al=L[...,3].mean((1,3));rgb=(L[...,:3]*L[...,3:]).mean((1,3))/np.maximum(al,1e-3)[...,None];c=a.copy();s=c[y0:y0+n,x0:x0+m];s[...,:3]=s[...,:3]*(1-al[...,None])+rgb*al[...,None];return c
k=bend(brush(load('k0'),2,.4),[(320.5,289.5,-2.6,-4.6,7),(346.5,288.5,2.6,-4.6,7),(333.5,291,0,1.6,6),(328,234,-.5,-3.6,7),(344,234,.5,-3.6,7)]);save(lit(k,335,255,44,66,1.22),'keeper_0')
k=bend(brush(load('k1'),2,.4),[(303,290,-2.2,-3.2,7),(327,290,2.2,-3.2,7),(308,239,-.5,-3.2,7),(322,239,.5,-3.2,7)]);save(lit(grin(k,315,289.5,11.5,6.2),316,261,44,66,1.18),'keeper_1')
