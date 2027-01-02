# Полосы с нарисованными боссами для карточек: python lairs.py [ПАПКА] → lair_X.png, 560 на 312.
# Голова стоит в левой трети, вправо картина тает: там имя и слова. Рамки у полосы нет, её даёт сама карточка (Ui.Lair).
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/../UnityProject/Assets/Resources/Icons'
W,H=560,312;sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# где середина головы на картине и какую долю её высоты занимает полоса
HEAD=dict(bear=(.545,.465,.70),golem=(.480,.450,.66),frost=(.495,.440,.68),king=(.455,.520,.76),dragon=(.600,.430,.70),necro=(.560,.440,.74))
AT=.285
def lair(n):
    cx,cy,tall=HEAD[n];v=np.asarray(Image.open(f'{HERE}/painted/b_{n}.webp').convert('RGB'));N=v.shape[0];h=int(tall*N);w=int(h*W/H);x0=int(cx*N-AT*w);y0=int(np.clip(cy*N-h/2,0,N-h))
    x=np.arange(x0,x0+w);far=sm(0,46,np.interp(np.arange(W),np.arange(w)*W/w,(x-N+1.)*W/w)[None]*np.ones((H,1)))[...,None];x=np.abs(x);x=np.where(x>=N,2*N-2-x,x);c=np.asarray(Image.fromarray(v[y0:y0+h][:,x]).resize((W,H),Image.LANCZOS),np.float32)/255
    c=c*(1-far)+np.stack([nd.gaussian_filter(c[...,k],16,mode='nearest') for k in range(3)],-1)*far            # за краем картины только цвет
    c=np.clip((c-.5)*1.04+.53,0,1);X,Y=np.meshgrid(np.linspace(0,1,W),np.linspace(0,1,H));a=1-sm(.44,.90,X)
    c=c*(1-.38*sm(.62,1,Y))[...,None]                                                                   # низ темнее: там бывают подписи
    # скруглённые углы слева, как у карточки
    px,py=X*W,np.minimum(Y,1-Y)*H;r=11;d=np.hypot(np.clip(r-px,0,None),np.clip(r-py,0,None));a=a*np.clip(r-d+.5,0,1)
    Image.fromarray((np.dstack([c,a])*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/lair_{n}.png',optimize=True)
for n in HEAD: lair(n)
