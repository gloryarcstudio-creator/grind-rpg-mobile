# Портреты героев: python faces.py [ПАПКА] собирает hero_X.png (квадрат в раме по редкости, 256) и face_X.png (кружок для карты, 128).
# Живопись лежит в painted/p_X_1.png. Для кого её ещё нет, берётся снимок модели painted/hero_X.png: он темнее, с цветным контуром и мазком.
import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/../UnityProject/Assets/Resources/Icons'
# Кто: редкость, вырез живописи (середина x, y, сторона), вырез снимка, цвет фона, цвет контура
WHO=dict(iskra=(0,(.49,.44,.80)),lisa=(0,(.47,.45,.86)),veresk=(1,(.5,.5,1),(.5,.45,.80),0x2A1C4A,0x7CFFD0),grom=(1,(.5,.5,1),(.51,.41,.80),0x16233A,0x7EC4FF),klyk=(2,(.5,.5,1),(.5,.40,.76),0x351019,0xFF5A5A),
 sever=(2,(.5,.5,1),(.5,.41,.78),0x0E2546,0x7CE8FF),yara=(2,(.5,.5,1),(.52,.40,.72),0x123A3A,0xFFC868),vikhr=(3,(.5,.5,1),(.50,.36,.72),0x1D2450,0x8CD4FF),zola=(3,(.52,.45,.86)),bulat=(3,(.44,.42,.82)),mara=(3,(.45,.40,.78)),voron=(3,(.5,.5,1),(.50,.36,.76),0x121C3C,0x6CB4FF))
rgb=lambda h:np.array([h>>16&255,h>>8&255,h&255])/255.
def crop(im,c,N):
    W=im.width;s=c[2]*W;x=min(max(c[0]*W-s/2,0),W-s);y=min(max(c[1]*W-s/2,0),W-s);return im.crop((int(x),int(y),int(x+s),int(y+s))).resize((N,N),Image.LANCZOS)
def kuwahara(a,r):
    # Мазок: каждая точка берёт среднее того угла окрестности, где цвет ровнее всего
    L=a.mean(-1);k=r+1;best=None;out=None
    for oy in(-(r//2),r//2):
        for ox in(-(r//2),r//2):
            o=(oy,ox);m=nd.uniform_filter(L,k,origin=o);v=nd.uniform_filter(L*L,k,origin=o)-m*m;c=np.stack([nd.uniform_filter(a[...,i],k,origin=o) for i in range(3)],-1)
            if best is None: best,out=v,c
            else: w=v<best;best=np.where(w,v,best);out=np.where(w[...,None],c,out)
    return out
def shot(h,c,bg,rim,N=512):
    im=crop(Image.open(f'{HERE}/painted/hero_{h}.png').convert('RGBA'),c,N);p=np.asarray(im,float)/255;a=p[...,3];col=p[...,:3];y,x=np.mgrid[0:N,0:N]/N
    A=nd.gaussian_filter(a,1.2);L=col.mean(-1,keepdims=True)
    # Свет слева сверху, справа и снизу темно
    key=np.clip(1.18-.95*(x*.62+y*.5),.22,1.15)[...,None];d=(col**1.55)*key;d=d*(np.array([1.12,1.02,.9])*key+np.array([.72,.86,1.12])*(1-key).clip(0,1))
    s=nd.gaussian_filter(A,9);g=np.gradient(s);edge=np.clip(-(g[1]*.95-g[0]*.25)*42,0,1)*a;edge=edge*np.clip(x*1.6-.25,0,1)
    d=d+rgb(rim)*(edge[...,None]**1.3)*(.35+.9*L);ao=nd.gaussian_filter(L[...,0],7);d*=np.clip(.72+.9*(L[...,0]-ao)+.28,.5,1.35)[...,None]
    r=np.hypot(x-.64,y-.42);B=rgb(bg)*(1.55-1.35*np.clip(r*1.25,0,1))[...,None];rng=np.random.default_rng(len(h)*7+ord(h[0]));n=sum(nd.gaussian_filter(rng.random((N,N)),q)*q*3.2 for q in(14,30,60));n=(n-n.mean())/n.std();B=B*np.clip(1+.16*n,.4,1.8)[...,None]+rgb(rim)*np.clip(n-.6,0,2)[...,None]*.05*np.clip(x+.2,0,1)[...,None]
    for _ in range(26):
        cx,cy,q=rng.random()*N,rng.random()*N,rng.uniform(1.2,3.4);B+=rgb(rim)*(np.exp(-((x*N-cx)**2+(y*N-cy)**2)/(2*q*q))*rng.uniform(.25,.9))[...,None]
    o=B*(1-A[...,None])+d*A[...,None];o=kuwahara(np.clip(o,0,1),5);o=np.clip(o*1.06,0,1);return Image.fromarray((o*255+.5).astype('uint8'))
def main():
    os.makedirs(OUT,exist_ok=True)
    for h,v in WHO.items():
        f=f'{HERE}/painted/p_{h}_1.png';im=crop(Image.open(f).convert('RGB'),v[1],512) if os.path.exists(f) else shot(h,*v[2:])
        a=np.asarray(im,float)/255;l=a.mean();a=np.clip(a*np.clip(.36/max(l,.05),1,1.35),0,1);im=Image.fromarray((a*255+.5).astype('uint8')) # тёмный портрет в кружке терялся бы
        N=256;q=np.asarray(im.resize((N,N),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,70,2)),float)/255
        fr=np.asarray(Image.open(f'{FR}/tile_{v[0]}.png'),float)/255;M=np.asarray(Image.open(f'{FR}/tile_mask.png').convert('L'),float)[...,None]/255
        A=fr[...,3:];c=fr[...,:3]*A+q*(1-A);al=np.maximum(M,A);Image.fromarray((np.concatenate([c,al],-1)*255+.5).astype('uint8')).save(f'{OUT}/hero_{h}.png',optimize=True)
        n=128;s=4;Y,X=(np.mgrid[0:n*s,0:n*s]+.5)/s-n/2;R=np.hypot(X,Y);big=np.asarray(im.crop((36,16,476,456)).resize((n*s,n*s),Image.LANCZOS),float)/255;big*=np.clip(1.05-.5*np.clip((R-46)/16,0,1),0,1)[...,None]
        t=dict(enumerate((0x8FB4D8,0x5FCF7C,0xF0A83A,0xB07BFF,0xFF7A80)))[v[0]];ring=np.clip((R-55)*2,0,1);sh=np.clip(.75-.55*(Y/60),.35,1.4)[...,None];big=big*(1-ring[...,None])+rgb(t)*sh*ring[...,None]
        line=np.clip(1.6-np.abs(R-55),0,1)+np.clip((R-61)*1.5,0,1);big*=(1-np.clip(line,0,1)*.88)[...,None];al=np.clip(63.3-R,0,1)
        o=np.concatenate([np.clip(big,0,1),al[...,None]],-1);o[...,:3]*=o[...,3:];o=o.reshape(n,s,n,s,4).mean((1,3));o[...,:3]/=np.maximum(o[...,3:],1e-4);Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8')).save(f'{OUT}/face_{h}.png',optimize=True)
FR=HERE+'/painted/frames'
if __name__=='__main__': main()
