# Герои по пояс без фона, для окон: python busts.py [ПАПКА] собирает bust_X.png (384 на 384).
# Вырезки берутся из painted/cut (их режет keyart.py cut). Для кого живописи ещё нет, берётся снимок модели с мазком, как в faces.py.
import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
import faces as FC, keyart as KA
HERE=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/../UnityProject/Assets/Resources/Icons'
N=384;F=np.float64
# Насколько шире клетки портрета берём и где в этом квадрате середина лица: у всех одинаково, чтобы головы стояли вровень
WIDE=1.30;HIGH=.47
# У кого высокие уши, рога или пламя: вырез шире и лицо ниже, иначе верх срезает край картинки
TALL=dict(lisa=(1.44,.535),grom=(1.40,.51),bulat=(1.46,.545),zola=(1.40,.52),veresk=(1.40,.54),sever=(1.36,.52),voron=(1.36,.50))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def source(h):
    v=FC.WHO[h];f=f'{KA.CUT}{h}.png'
    if os.path.exists(f):
        q=np.clip(KA.tips(Image.open(f).convert('RGBA'),h=='vikhr'),0,1);cx,cy,s=v[1];return q,cx*1024,cy*1024+KA.PAD,s*1024
    im=Image.open(f'{HERE}/painted/hero_{h}.png').convert('RGBA');W=im.width;c=v[2];big=FC.shot(h,(.5,.5,1.),v[3],v[4],N=1024);a=np.asarray(im.resize((1024,1024),Image.LANCZOS),F)[...,3:]/255
    return np.concatenate([np.asarray(big.convert('RGB'),F)/255,a],-1),c[0]*1024,c[1]*1024,c[2]*1024
def bust(h):
    q,cx,cy,s=source(h);wide,high=TALL.get(h,(WIDE,HIGH));S=int(s*wide);H,W=q.shape[:2];x0=int(cx-S/2);y0=int(cy-S*high);o=np.zeros((S,S,4),F)
    X0,X1,Y0,Y1=max(x0,0),min(x0+S,W),max(y0,0),min(y0+S,H);p=q.copy()
    # Там, где плечо обрезал край картины, вырезка тает, а не кончается ровной стеной
    x=np.arange(W);y=np.arange(H)[:,None];p[...,3]*=sm(0,W*.10,x)*sm(0,W*.10,W-1-x)*sm(0,H*.10,H-1-y)
    p[...,:3]*=p[...,3:];o[Y0-y0:Y1-y0,X0-x0:X1-x0]=p[Y0:Y1,X0:X1]
    im=o
    z=N/S;r=np.stack([np.asarray(Image.fromarray(im[...,i].astype(np.float32)).resize((N,N),Image.LANCZOS),F) for i in range(4)],-1);r=np.clip(r,0,1);a=r[...,3];c=r[...,:3]/np.maximum(a,1e-3)[...,None]
    L=(c.mean(-1)*a).sum()/a.sum();c=np.clip(c*np.clip(.42/L,1,1.35),0,1)
    b=np.stack([nd.gaussian_filter(c[...,i],1.1) for i in range(3)],-1);c=np.clip(c+(c-b)*.7,0,1)
    v,u=np.mgrid[0:N,0:N]/N;fade=sm(1.,.84,v+.10*np.abs(2*u-1)**2);a=a*fade
    # Мягкая тень вокруг: отделяет волосы и рога от светлого фона
    d=np.clip(nd.gaussian_filter(a,5)*1.15,0,1)*.55*fade;A=a+d*(1-a);C=(c*a[...,None]+np.array([.05,.04,.10])*(d*(1-a))[...,None])/np.maximum(A,1e-3)[...,None]
    Image.fromarray((np.dstack([np.clip(C,0,1),A])*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/bust_{h}.png',optimize=True)
def squad(trio=('grom','lisa','iskra'),N=256):
    """Знак отряда для кнопки: трое по пояс вплотную, у каждого тёмный контур, как у остальных значков"""
    S=N*4;o=Image.new('RGBA',(S,S));P=((.235,.40,.80),(.775,.40,.80),(.50,.60,.86))
    for h,(x,y,k) in zip(trio,P):
        a=np.asarray(Image.open(f'{OUT}/bust_{h}.png').convert('RGBA').resize((int(S*k),)*2,Image.LANCZOS),F)/255;al=np.clip((a[...,3]-.62)/.30,0,1);n=a.shape[0];v=np.mgrid[0:n,0:n][0]/n;al=al*sm(.93,.90,v)
        d=nd.distance_transform_edt(al<.5);rim=np.clip(15.5-d,0,1);c=np.clip((a[...,:3]-.02)*1.16,0,1);A=np.maximum(al,rim);C=c*al[...,None]+np.array([.055,.045,.08])*(1-al)[...,None]
        im=Image.fromarray((np.dstack([C,A])*255+.5).astype('uint8'));t=Image.new('RGBA',(S,S));t.paste(im,(int(S*x-n/2),int(S*y-n/2)));o=Image.alpha_composite(o,t)
    o.resize((N,N),Image.LANCZOS).save(f'{OUT}/squad.png',optimize=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for h in FC.WHO:                                  # без живописи вырезка выглядела бы чужой рядом с остальными
        if os.path.exists(f'{KA.CUT}{h}.png'): bust(h)
    squad()
