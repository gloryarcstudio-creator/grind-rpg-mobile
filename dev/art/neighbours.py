"""Портреты жителей в той же манере, что у героев: снимок модели, тёмный фон с цветной дымкой, цветной свет по краю, широкий мазок и рамка.
neighbours.py ПАПКА_СНИМКОВ ПАПКА_ИКОНОК: folk_X.png 1024 на 1024 с прозрачным фоном превращает в карточку 256 на 256. Снимки делает portraits.sh folk."""
import sys,os,glob,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
from faces import kuwahara,rgb,FR
N=768
# фон, дымка слева и справа, свет по краю; где середина лица и сколько кадра она берёт
LOOK=dict(miron=(0x141A12,0x5E7A34,0x9A7A34,0xF0E0A0),rada=(0x10182A,0x2E5A92,0x8A5A3A,0xBFDcFF),marta=(0x12182A,0x8A6420,0x2E5A86,0xFFD890),toivo=(0x0E1A2A,0x3A7AA6,0x7A4A30,0xCDEBFF),
    zarina=(0x24101E,0x8A2E5E,0x1E7A78,0xFFC890),kuzma=(0x1C1010,0xA6481C,0x5A2A1C,0xFFB070),savva=(0x101A1C,0x2E6A56,0x5A3E7A,0xC8F0D8))
# сколько света добавить лицу
LIT=dict(savva=1.15,miron=1.1,toivo=.9,marta=1.1,zarina=.7,kuzma=.6,rada=.45)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fog(n,seed):
    g=np.random.default_rng(seed);o=np.zeros((n,n))
    for k,a in((4,1.),(8,.55),(16,.3),(32,.16)): q=nd.zoom(g.random((k+3,k+3)),n/k,order=3)[:n,:n];o+=a*(q-.5)
    return np.clip(.5+o*.75,0,1)
def card(h,im,look=None,spot=(.52,.52,.15,.13),lit=None,mid=.40,mist=1.,mild=0.):
    """h — имя (от него зависит узор дымки), look — четыре цвета, spot — где лицо и какого размера, lit — сколько света ему добавить"""
    back,left,right,rim=(rgb(c) for c in look or LOOK[h]);P=np.asarray(im.convert('RGBA').resize((N,N),Image.LANCZOS),float)/255;a=P[...,3];c=P[...,:3];y,x=np.mgrid[0:N,0:N]/N;M=a>.5
    W=lambda q,s:nd.gaussian_filter(q*a,s)/np.maximum(nd.gaussian_filter(a,s),.05)
    # свет: лицо и верх светлее, низ и дальний край уходят в тень; общая яркость у всех одна
    # Снимок и так хорош: тени чуть поднять, блики собрать, чтобы белая борода не выгорала
    L=c.mean(-1);c=c**.86;box=(slice(int(N*.18),int(N*.7)),slice(None));m=(c.mean(-1)*a)[box].sum()/max(1,a[box].sum());c=c*np.clip(mid/m,.85,1.35);t=np.maximum(c.max(-1,keepdims=True),1e-3);c=c/t*np.where(t<.62,t,.62+.34*(1-np.exp(-(t-.62)/.34)))
    key=np.clip(1.10-.26*np.maximum(0,x-.5)-.55*np.maximum(0,y-.68),.5,1.1)[...,None];c=c*(key*np.array([1.03,1.,.97])+(1.1-key)*np.array([.14,.17,.30]))
    # лицо под шапкой в тени: мягкий тёплый свет только на него
    u=np.exp(-(((x-spot[0])/spot[2])**2+((y-spot[1])/spot[3])**2)*.9)[...,None];lo=np.clip(1.25-c.mean(-1,keepdims=True)*1.9,0,1);c=c*(1+u*lo*np.array([.85,.72,.62])*(LIT.get(h,.8) if lit is None else lit));L=c.mean(-1)
    # цветной свет по краю: справа и сверху яркий, слева слабый отсвет дымки
    d=nd.distance_transform_edt(M);s=nd.gaussian_filter(M*1.,7);gy,gx=np.gradient(s);e=np.exp(-d/9.)+.45*np.exp(-d/26.);lit=np.clip((-gx*.86+gy*.42)*22,0,1);far=np.clip((gx*.9)*22,0,1);c=c+rim*(lit*e*.62)[...,None]*(.35+.9*L[...,None])+left*(far*e*.55)[...,None]
    f=fog(N,sum(map(ord,h)));b=back*(1.-.35*np.hypot(x-.5,y-.45))[...,None]+left*(sm(.55,-.05,x)*sm(-.1,.75,y)*(.25+.9*f)*.80*mist)[...,None]+right*(sm(.45,1.05,x)*sm(.05,.95,y)*(.25+.9*np.roll(f,N//3,1))*.75*mist)[...,None]
    halo=nd.gaussian_filter(a,38);b=b*(1-.42*halo[...,None]*(1-.2*y[...,None]));g=np.random.default_rng(len(h)*7+ord(h[0]))
    for _ in range(9):      # искры в воздухе
        u,v=g.random(2)*N;r=g.uniform(1.6,3.8);k=np.exp(-((x*N-u)**2+(y*N-v)**2)/(2*r*r));b=b+rim*(k*g.uniform(.5,1.)+.16*np.exp(-((x*N-u)**2+(y*N-v)**2)/(2*(r*5)**2)))[...,None]
    q=np.clip(c,0,1)*a[...,None]+np.clip(b,0,1)*(1-a[...,None]);wide=kuwahara(q,7);wide=wide*(1-mild)+q*mild;thin=kuwahara(q,3);k=np.clip(nd.gaussian_filter(np.abs(q.mean(-1)-nd.gaussian_filter(q.mean(-1),3)),3)*16,0,1)[...,None]
    face=np.exp(-(((x-spot[0]+.03)/(spot[2]+.02))**2+((y-spot[1]+.02)/(spot[3]+.04))**2))[...,None];k=np.maximum(k*.9,face);q=wide*(1-k)+(thin*.55+q*.45)*k;q=q*(1.04-.34*np.clip(np.hypot(x-.5,y-.46)-.28,0,1))[...,None]
    return np.clip(q,0,1)
WOOD=(1.22,.86,.52)
def frame(q,n=256,tile=0,tint=WOOD):
    """рамка из набора героев: tile — какая, tint — перекрасить её в другой материал (None — как есть)"""
    im=Image.fromarray((q*255+.5).astype('uint8')).resize((256,256),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,45,2));q=np.asarray(im,float)/255
    fr=np.asarray(Image.open(f'{FR}/tile_{tile}.png'),float)/255;M=np.asarray(Image.open(f'{FR}/tile_mask.png').convert('L'),float)[...,None]/255
    t=fr[...,:3] if tint is None else np.clip(fr[...,:3].mean(-1,keepdims=True)*np.array(tint),0,1);A=fr[...,3:];o=np.concatenate([t*A+q*(1-A),np.maximum(M,A)],-1);o=Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'))
    return o if n==256 else o.resize((n,n),Image.LANCZOS)
if __name__=='__main__':
    src,out=sys.argv[1:3];os.makedirs(out,exist_ok=True)
    for h in LOOK:
        f=f'{src}/folk_{h}.png'
        if os.path.exists(f): frame(card(h,Image.open(f))).save(f'{out}/folk_{h}.png',optimize=True)
