"""Картины экрана загрузки из снимков tools/poster.js: земля, босс и бойцы тремя слоями.
python poster.py ИМЯ СБОРКА [ПАПКА]: СБОРКА.jpg это все шесть рядом с краями телефонного экрана; с ПАПКОЙ пишет back0..5.jpg (земля), mid0..5.png (босс) и front0..5.png (бойцы).
Босса и бойцов обводит свет из-за спины (снимок rim минус dim), земля за ними уходит в дымку и чуть размыта, как на обложке."""
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S='/tmp/shots/'
# свет из-за спины, дымка у горизонта, сколько дымки и насыщенность
LOOK={0:((1.,.78,.46),(1.,.88,.66),.42,1.10),1:((1.,.86,.58),(.93,.95,.96),.40,1.08),2:((.70,.90,1.),(.96,.95,.90),.40,1.08),3:((1.,.62,.30),(.90,.46,.30),.36,1.08),4:((1.,.56,.30),(.74,.56,.72),.38,1.10),5:((.46,1.,.72),(.44,.36,.66),.34,1.12)}
def load(n): return np.asarray(Image.open(S+n).convert('RGB'),np.float32)/255.
def screen(a,b): return 1-(1-a)*(1-np.clip(b,0,1))
def soft(im,r): return np.asarray(Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32)/255.
def rich(c,sat,punch=.16): g=c@np.array([.3,.59,.11],np.float32);c=np.clip(g[...,None]+(c-g[...,None])*sat,0,1);return c+punch*(c*c*(3-2*c)-c)
def ramp(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def layer(name,land,who,k=.85,shade=0.):
    """Слой с прозрачностью и светом из-за спины"""
    P=f'{name}_{land}_{who}_';b,w,d,r=(load(P+m+'.png') for m in('black','white','dim','rim'));a=np.clip(1-(w-b).mean(2),0,1);a[a<.024]=0;a[a>.976]=1
    q=1/np.maximum(a,1/255)[...,None];rim=np.clip((r-d)*q,0,1);c=np.clip(b*q,0,1);air=np.array(LOOK[land][0],np.float32)
    # ближе к краю фигуры света больше: внутри он бы смыл цвет
    H=a.shape[0];e=1-soft(np.repeat(a[...,None],3,2),H/90)[...,0];e=np.clip(e*2.6,0,1)*.8+.2;c=rich(c,LOOK[land][3]);c=screen(c,rim*air*(k*e)[...,None])
    if shade: y=np.linspace(0,1,H)[:,None,None];c=c*(1-shade*ramp(.55,.95,y))
    return np.clip(c,0,1),a
def ground(name,land):
    c=load(f'{name}_{land}_back.png');H,W=c.shape[:2];y=np.linspace(0,1,H)[:,None,None];x=np.linspace(-1,1,W)[None,:,None];rim,air,fog,sat=LOOK[land];rim,air=np.array(rim,np.float32),np.array(air,np.float32)
    far=ramp(.72,.60,y);near=ramp(.86,1.,y);c=c*(1-far)+soft(c,H/420)*far;c=c*(1-near)+soft(c,H/260)*near;c=rich(c,sat,.12)
    haze=fog*np.exp(-((y-.55)/.13)**2);c=c*(1-haze)+air*haze
    halo=np.exp(-((x/.62)**2+((y-.40)/.27)**2));c=screen(c,(.30*halo+.10*np.exp(-(x/1.1)**2-((y-.5)/.2)**2))*rim)
    # лучи из-за спины
    an=np.arctan2(x,.95-y);ray=np.clip(np.sin(an*23+land)*.5+np.sin(an*37+land*2)*.35+.1,0,1)*ramp(1.0,.35,np.hypot(x,(y-.45)*1.3))*ramp(.70,.50,y);c=screen(c,ray*.10*rim)
    v=1-.34*ramp(.75,1.35,np.hypot(x*1.0,(y-.5)*1.7));return np.clip(c*v,0,1)
def pack(c,a,size=None):
    im=Image.fromarray((np.dstack([c,a])*255+.5).astype(np.uint8),'RGBA');im=bleed(im);return im.convert('RGBa').resize(size,Image.LANCZOS).convert('RGBA') if size and size!=im.size else im
def bleed(im,r=6):
    """под прозрачным тот же цвет, что у края: иначе при сжатии и уменьшении вокруг бойцов тёмная кайма"""
    p=im.convert('RGBa').filter(ImageFilter.BoxBlur(r)).convert('RGBA');a=im.getchannel('A');o=Image.composite(im.convert('RGB'),p.convert('RGB'),a.point(lambda v:255 if v>0 else 0));o.putalpha(a);return o
if __name__=='__main__':
    name,out=sys.argv[1:3];to=sys.argv[3] if len(sys.argv)>3 else None;W=Image.new('RGB',(1980,1760));lands=[i for i in range(6) if os.path.exists(f'{S}{name}_{i}_back.png')]
    L=Image.open(os.path.dirname(os.path.abspath(__file__))+'/../UnityProject/Assets/Resources/Icons/logo_ru.png').convert('RGBA');q=880/1560;L=L.resize((int(640*q),int(400*q)),Image.LANCZOS)
    for i in lands:
        back=Image.fromarray((ground(name,i)*255+.5).astype(np.uint8));boss=pack(*layer(name,i,'boss',1.25,.25));front=pack(*layer(name,i,'front',1.0))
        if to:
            back.resize((1080,1440),Image.LANCZOS).save(f'{to}/back{i}.jpg',quality=84,optimize=True,progressive=True);boss.convert('RGBa').resize((1080,1440),Image.LANCZOS).convert('RGBA').save(f'{to}/mid{i}.png',optimize=True);front.save(f'{to}/front{i}.png',optimize=True)
        p=back.convert('RGBA');p.alpha_composite(boss);p.alpha_composite(front);p=p.convert('RGB').resize((660,880),Image.LANCZOS);d=ImageDraw.Draw(p)
        for f in(.4615,.5625):
            for x in(330-440*f,330+440*f): d.line((x,0,x,880),fill=(255,255,255))
        p.paste(L,(330-L.width//2,int(62*q)),L);d.rectangle((160,779,500,836),fill=(16,23,32));W.paste(p,(i%3*660,i//3*880))
    W.save(f'{S}{out}.jpg',quality=88)
