# Вывески сундуков для лавки, вкладка «Герои»: python halls.py [ПАПКА] собирает hall_0.png (новобранец) и hall_1.png (элита), 944 на 412.
# Место берётся с загрузочных картин (Resources/Loading/backN.jpg, их делает keyart.py): вечер в посёлке и ворота погоста.
# Справа за героями светлый круг с лучами, слева под сундуком темнее, низ уходит в тень: там тают вырезки busts.py.
import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));RES=HERE+'/../UnityProject/Assets/Resources/';OUT=sys.argv[1] if len(sys.argv)>1 else RES+'Icons'
W,H=944,412;sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rgb=lambda h:np.array([h>>16&255,h>>8&255,h&255])/255.
# какая картина, откуда вырез (середина x, верх, ширина), тени, свет, цвет лучей, рамка
HALLS=[(0,(.44,.385,.74),0x2B1824,0xF0B46A,0xFFB84E,0xF2B250),(4,(.50,.37,.74),0x1B1040,0xA97BEA,0xB07BFF,0xB98BFF)]
def hall(i):
    n,(cx,top,w),dark,light,ray,rim=HALLS[i];im=Image.open(f'{RES}Loading/back{n}.jpg').convert('RGB');k=im.width;cw=int(k*w);ch=int(cw*H/W);x0=int(cx*k-cw/2);x0=min(max(x0,0),k-cw);y0=int(top*im.height)
    a=np.asarray(im.crop((x0,y0,x0+cw,y0+ch)).resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(4)),float)/255
    y,x=np.mgrid[0:H,0:W].astype(float);u=x/W;v=y/H;L=a.mean(-1,keepdims=True)
    # тон: тени к своему цвету, свет к своему, чтобы вывески не спорили с рисованными лицами
    t=sm(.05,.85,L);tone=rgb(dark)*(1-t)+rgb(light)*t;a=np.clip((a-.10)*1.06,0,1)*.50+tone*.50;m=nd.gaussian_filter(a,(26,26,0));a=np.clip(m*.92+(a-m)*2.1,0,1.2)*.86
    px,py=.668*W,.60*H;d=np.hypot(x-px,(y-py)*1.12);ang=np.arctan2(y-py,x-px);rng=np.random.default_rng(290+i)
    fan=np.zeros((H,W))
    for q in np.linspace(-np.pi,np.pi,15,endpoint=False)+rng.uniform(-.07,.07,15): z=np.abs((ang-q+np.pi)%(2*np.pi)-np.pi);fan+=sm(.105*rng.uniform(.7,1.3),.0,z)
    glow=np.exp(-(d/250.)**2);a=a+rgb(ray)*(fan*np.exp(-(d/430.)**1.7)*sm(20,150,d)*.40)[...,None]+rgb(light)*(glow*.34)[...,None]
    a*=(1-.62*sm(.40,.0,u)*(.45+.55*sm(.1,.8,v))-.0)[...,None]                      # слева тень под сундук и имя
    low=sm(.66,1.02,v);a=a*(1-low*.86)[...,None]+rgb(dark)*(low*.30)[...,None];a*=(1-.55*sm(.20,-.10,v))[...,None]
    for _ in range(46):                                                               # искры
        cx_,cy_,q=rng.uniform(.30,1)*W,rng.uniform(.04,.92)*H,rng.uniform(1.1,2.8);a+=rgb(light)*(np.exp(-((x-cx_)**2+(y-cy_)**2)/(2*q*q))*rng.uniform(.25,.8)+np.exp(-((x-cx_)**2+(y-cy_)**2)/(2*(q*4)**2))*.10)[...,None]
    n_=nd.gaussian_filter(rng.random((H,W)),1.1);a*=(1+(n_-n_.mean())/n_.std()*.012)[...,None]
    # скруглённый край с тонкой светлой кромкой и тёмной тенью внутрь
    R=30.;qx=np.abs(x+.5-W/2)-(W/2-R);qy=np.abs(y+.5-H/2)-(H/2-R);e=np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-R
    a*=(1-.50*np.exp(-np.maximum(-e-5,0)/9.))[...,None];line=np.clip(2.4-np.abs(e+3.2),0,1)[...,None];lit=(1.15-.75*v)[...,None];a=a*(1-line)+rgb(rim)*lit*line;al=np.clip(.5-e,0,1)
    Image.fromarray((np.clip(np.concatenate([a,al[...,None]],-1),0,1)*255+.5).astype('uint8')).save(f'{OUT}/hall_{i}.png',optimize=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for i in range(len(HALLS)): hall(i)
