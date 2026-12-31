"""последний слой сокровищницы: стена с лучами за троном, тени, позолота зверей, лёгкий мазок. python3 thronepaint.py СНИМКИ ИКОНКИ"""
import sys;import numpy as np
from PIL import Image,ImageFilter
from faces import kuwahara
S,O=sys.argv[1:3]
def load(n):
    """снимок вдвое крупнее нужного: сжимаем с умножением на непрозрачность, кромка выходит гладкой"""
    a=np.asarray(Image.open(f'{S}/{n}.png').convert('RGBA')).astype(float)/255;a[...,:3]*=a[...,3:];h,w=a.shape[:2];a=a.reshape(h//2,2,w//2,2,4).mean((1,3));a[...,:3]/=np.maximum(a[...,3:],1e-3);return a
def brush(a,r=2,k=.45): c=a.copy();c[...,:3]=a[...,:3]*(1-k)+kuwahara(a[...,:3],r)[...,:3]*k;return c
def save(a,n): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'{O}/{n}.png',optimize=True);print(n,a.shape)
def crop(a,pad=6): m=a[...,3]>.02;y=np.nonzero(m.any(1))[0];x=np.nonzero(m.any(0))[0];return a[max(0,y[0]-pad):y[-1]+pad,max(0,x[0]-pad):x[-1]+pad]
def fbm(h,w,seed):
    r=np.random.default_rng(seed);t=np.zeros((h,w))
    for s,k in((12,.5),(30,.3),(80,.2)): t+=k*np.asarray(Image.fromarray((r.random((s//2,s))*255).astype(np.uint8)).resize((w,h),3))/255
    return t
blur=lambda m,r:np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)))/255.
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rgb=lambda c:np.array([(c>>16)&255,(c>>8)&255,c&255])/255.
def over(b,t): a=t[...,3:];return np.dstack([t[...,:3]*a+b[...,:3]*(1-a),a+b[...,3:]*(1-a)])
top=brush(load('top'));back=brush(load('back'));seat=brush(load('seat'));H,W=top.shape[:2];Y,X=np.mgrid[:H,:W].astype(float)
# стена: каменная кладка, на ней лучи от трона и тёплый свет золота снизу
cx,cy=W/2,H*.60;an=np.arctan2(Y-cy,X-cx);d=np.hypot((X-cx)/W,(Y-cy)/H*.62);ray=.5+.5*np.tanh(9*np.sin(an*13));wall=rgb(0x2A1A52)*(1-ray[...,None])+rgb(0x46308A)*ray[...,None]
row=np.floor(Y/46);u=(X+34*(row%2))/68;e=np.minimum(np.abs(u%1-.5)*-1+.5,.5);br=np.random.default_rng(3).random((40,60))[row.astype(int)%40,np.floor(u).astype(int)%60];seam=np.minimum(sm(0,.05,np.minimum(u%1,1-u%1)),sm(0,.07,np.minimum((Y/46)%1,1-(Y/46)%1)))
wall=wall*(.86+.22*br)[...,None]*(.62+.38*seam)[...,None]*(.90+.24*fbm(H,W,11))[...,None]
glow=np.exp(-(d/.19)**2);wall=wall*(.55+1.15*np.exp(-(d/.34)**2))[...,None]+glow[...,None]*rgb(0xFFB860)*.30
for x0 in(.20,.80): q=np.exp(-(((X/W-x0)/.13)**2+((Y/H-.68)/.20)**2));wall+=q[...,None]*rgb(0xFFA030)*.26
# пол: шахматная плитка в перспективе и золотой плинтус, горы монет стоят на нём, а не висят
fy=H*.775;v=np.maximum(Y-H*.50,1);u_=(X-cx)*2.2/v;w_=np.log(v)*7.;ch=((np.floor(u_)+np.floor(w_))%2);sq=np.minimum(sm(0,.05,np.minimum(u_%1,1-u_%1)),sm(0,.08,np.minimum(w_%1,1-w_%1)))
fl=(rgb(0x3C2674)*(1-ch[...,None])+rgb(0x7A5CC0)*ch[...,None])*(.70+.30*sq)[...,None]*(.75+.55*np.exp(-((X/W-.5)/.24)**2))[...,None]*(.80+.30*fbm(H,W,21))[...,None];g=np.clip(1-np.abs(Y-fy+7)/8,0,1);pl=rgb(0x8A5414)*(1-g[...,None])+rgb(0xFFD870)*g[...,None]
wall=np.where((Y>fy)[...,None],fl,np.where((Y>fy-15)[...,None],pl*.85,wall))
wall*=(1-.72*sm(.62,1.,np.abs(X/W*2-1)))[...,None]
al=np.where((X>W*.035)&(X<W*.965)&(Y>H*.19),1.,0.);b=np.dstack([np.clip(wall,0,1),al])
sh=np.roll(blur(back[...,3],14),(10,8),(0,1));b[...,:3]*=1-.55*sh[...,None];b=over(b,back);sh=np.roll(blur(seat[...,3],18),(12,0),(0,1));b[...,:3]*=1-.55*(sh*(1-0*sh))[...,None];b=over(b,seat)
b[...,:3]*=1-.60*np.exp(-((Y/H-.38)/.085)**2)[...,None]*(1-.35*np.exp(-(((X-cx)/W)/.10)**2))[...,None]      # тень под ламбрекеном
b[...,3]*=al;save(b,'throne_back')
top[...,:3]*=(1-.20*np.abs(X/W*2-1)**3)[...,None];save(top,'throne_top')
for k in(0,1): p=load(f'pile{k}');p[...,:3]=np.clip(p[...,:3]*1.02,0,1)*(1-.32*sm(.62,1.,np.mgrid[:p.shape[0],:p.shape[1]][0]/p.shape[0]))[...,None];p=brush(p,2,.35);save(crop(p),f'throne_pile{k}')
def gild(a):
    """светлота остаётся, цвет берётся из золота, в тенях тёплый лиловый отсвет стены"""
    l=a[...,:3]@np.array([.30,.59,.11]);s_=a[...,3]>.2;lo,hi=np.percentile(l[s_],(2,97.5));k=np.clip((l-lo)/(hi-lo),0,1)**.95;t=[0,.22,.48,.74,1];g=np.array([rgb(c) for c in(0x5A2E10,0xB87018,0xF0AE2C,0xFFDC5C,0xFFF8D0)]);o=a.copy()
    for i in range(3): o[...,i]=np.interp(k,t,g[:,i])
    return o
for n in('beast1','beast2'): save(crop(brush(gild(load(n)),2,.4)),f'throne_{n}')
b=load('bird');l=b[...,:3].max(2);b[...,:3]=np.clip(b[...,:3]*np.array([1.45,1.28,1.05])+.10*np.array([1,.45,.05])*(l>.1)[...,None],0,1);save(crop(brush(b,2,.35)),'throne_bird')     # жар-птица светится
