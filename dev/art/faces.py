# Портреты героев: python faces.py [ПАПКА] собирает hero_X.png (квадрат в раме по редкости, 256) и face_X.png (кружок для карты, 128).
# Живопись лежит в painted/p_X_1.png.
import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__));OUT=sys.argv[1] if len(sys.argv)>1 else HERE+'/../UnityProject/Assets/Resources/Icons'
# Кто: редкость, вырез живописи (середина x, y, сторона)
WHO=dict(iskra=(0,(.49,.44,.80)),lisa=(0,(.47,.45,.86)),veresk=(1,(.45,.40,.86)),grom=(1,(.49,.43,.84)),klyk=(2,(.49,.38,.74)),
 sever=(2,(.50,.36,.80)),yara=(2,(.58,.40,.76)),vikhr=(3,(.43,.37,.74)),zola=(3,(.52,.45,.86)),bulat=(3,(.44,.42,.82)),mara=(3,(.45,.40,.78)),voron=(3,(.48,.41,.86)))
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
def main():
    os.makedirs(OUT,exist_ok=True)
    for h,v in WHO.items():
        im=crop(Image.open(f'{HERE}/painted/p_{h}_1.png').convert('RGB'),v[1],512)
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
