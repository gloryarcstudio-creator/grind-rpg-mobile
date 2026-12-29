"""Логотип: python logo.py ПАПКА → logo_ru.png, logo_en.png, logo_uk.png (1024×640, прозрачный фон) и launch.png, одно пламя без слов для экрана запуска.
Буквы кованые: высота считается от края буквы, свет слева сверху, как у рам в frames.py. За ними пламя с искрами"""
import sys,os
OUT=sys.argv[1];sys.argv=sys.argv[:1]
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
import frames as F
HERE=os.path.dirname(os.path.abspath(__file__));K=2;W,H=1024*K,640*K
FONT=HERE+'/../UnityProject/Assets/Resources/Fonts/EmberCaps.ttf'
NAMES=dict(logo_ru=('ОТРЯД','ИСКРЫ'),logo_en=('EMBER','SQUAD'),logo_uk=('ЗАГІН','ІСКРИ'),launch=None)
F.RAMP['fire']=(0x3A0E06,0xA8480C,0xF29A22,0xFFDC62,0xFFFBDC);F.RAMP['ice']=(0x1A2034,0x5B6C8E,0xA9BAD4,0xE6EEF8,0xFFFFFF)
sm=F.sm;rgb=F.rgb;over=F.over
def word(text,size,wide,base,bow):
    """буквы стоят по дуге: крайние крупнее средних и чуть наклонены"""
    m=Image.new('L',(W,H),0);n=len(text);S=[size*(1+.17*abs((i-(n-1)/2)/((n-1)/2))**1.6)*K for i in range(n)];f=[ImageFont.truetype(FONT,int(s)) for s in S]
    box=[g.getbbox(c,anchor='ls') for g,c in zip(f,text)];gap=7*K;w=[b[2]-b[0] for b in box];k=(wide*K-gap*(n-1))/sum(w);x=W/2-wide*K/2
    for i in range(n):
        t=(i-(n-1)/2)/((n-1)/2);L=Image.new('L',(int(S[i]*2.4),)*2,0);c=L.width//2;b=box[i];ImageDraw.Draw(L).text((c-(b[0]+b[2])/2,c+S[i]*.36),text[i],font=f[i],fill=255,anchor='ls')
        L=L.resize((int(L.width*k),L.height),Image.LANCZOS).rotate(-t*3.2,Image.BICUBIC);cx=x+w[i]*k/2;y=(base+bow*(1-t*t))*K;m.paste(255,(int(cx-L.width/2),int(y-L.height/2)),L);x+=w[i]*k+gap
    return np.asarray(m,float)/255
def noise(rng,s,sy=1): return nd.zoom(rng.random((int(H/(s*sy))+4,int(W/s)+4)),(s*sy,s),order=3)[:H,:W]
def flame():
    y,x=np.mgrid[0:H,0:W]/K;rng=np.random.default_rng(11);u=(x-512)/430;c=np.zeros((H,W,3));a=np.zeros((H,W))
    warp=sum((noise(rng,q*K,1.5)-.5)*q*g for q,g in((150,.95),(70,.75),(34,.55),(16,.35)))
    top=np.full((H,W),9e9)
    for cx,h,w,lean in((512,452,150,.10),(396,352,120,-.16),(628,366,122,.16),(296,262,104,-.20),(738,272,106,.20),(214,160,84,-.2),(818,166,86,.2),(566,330,96,-.05),(450,320,92,.05)):
        up=np.clip((478-y)/h,0,1.2);t=np.abs(x-cx-lean*h*up**1.6+warp*np.clip(up,.0,1.2)*.62)/w;top=np.minimum(top,478-h*np.clip(1-t,0,1)**1.25+np.where(t<1,0,9e9))
    top=np.minimum(top,505-120*np.clip(1-np.abs(u)*.98,0,1)**.5)
    d=(y-top)/330+(noise(rng,46*K,2.2)-.5)*.10;body=sm(1.04,.90,np.hypot(np.clip(np.abs(u)-.34,0,9)/.70,np.clip(y-404,0,999)/152))
    g=nd.gaussian_filter1d(nd.sobel(nd.gaussian_filter1d(d,3,axis=1),1)*K*8,2,axis=1).clip(-.6,.45);k=np.clip(d*(1+.62*g)+.05*g-.0*y-.30*np.clip((y-430)/130,0,1),0,1.05)      # языки лепные: один бок светлее, другой уходит в красное
    C=np.array([rgb(q) for q in(0x5A0F0A,0xC22A10,0xFF6A14,0xFFAE2C,0xFFD65A,0xFFE98C)]);U=np.array([0,.07,.24,.52,.86,1.05]);col=np.stack([np.interp(k,U,C[:,i]) for i in range(3)],-1)
    al=sm(0,.03,d)*body;halo=np.exp(-np.maximum(0,-d*330)/22.)*body*.24;c,a=over(c,a,np.broadcast_to(rgb(0xFF5A12),c.shape),halo);c,a=over(c,a,col,al)
    r=np.random.default_rng(4)
    for _ in range(34):
        px=512+r.normal()*230;py=r.uniform(20,330);s=r.uniform(1.6,4.6);q=np.exp(-((x-px)**2+((y-py)*.8)**2)/(2*s*s*6));p=np.exp(-((x-px)**2+((y-py)*.75)**2)/(2*s*s*.5));c,a=over(c,a,np.broadcast_to(rgb(0xFF7A1C),c.shape),np.clip(q*.55,0,1));c,a=over(c,a,np.broadcast_to(rgb(0xFFF0B0),c.shape),np.clip(p*1.2,0,1))
    return c,a
def forge(c,a,m,ramp,deep,thick,bev):
    """кант, торец снизу и сама буква"""
    I=m>.5;out=nd.distance_transform_edt(~I)/K;ext=np.zeros_like(m)
    for i in range(int(thick*K)): ext=np.maximum(ext,np.roll(m,i+1,0))
    oe=nd.distance_transform_edt(~(ext>.5))/K;edge=np.minimum(out,oe)
    c,a=over(c,a,np.zeros_like(c),.5*np.exp(-np.maximum(0,np.roll(edge,8*K,0)-10)**2/130.))
    c,a=over(c,a,np.broadcast_to(rgb(0x140C12),c.shape),np.clip((12.5-edge)*K+.5,0,1))
    rim=np.clip((9.6-edge)*K+.5,0,1)*np.clip((edge-6.2)*K+.5,0,1);y=np.mgrid[0:H,0:W][0]/K;h=np.sqrt(np.maximum(0,1-((edge-7.9)/1.9)**2))*1.7;c,a=over(c,a,F.metal(np.where(rim>0,h,0),'bronze',1.2)*1.,rim)
    D=rgb(deep);c,a=over(c,a,np.broadcast_to(D,c.shape)*np.clip(1.25-.9*np.clip(oe*0+nd.gaussian_filter(ext-m,3*K),0,1),.3,1.3)[...,None],ext*(1-m))
    d=nd.distance_transform_edt(I)/K;d=nd.gaussian_filter(d,.8*K);hh=bev*np.sin(np.clip(d/bev,0,1)*np.pi/2)*.95;yy=np.where(I,y,np.nan);t0,t1=np.nanmin(yy),np.nanmax(yy);v=np.clip((y-t0)/(t1-t0),0,1)
    met=F.metal(hh,ramp,1.05,.5);flat=sm(bev*.8,bev*1.15,d);C=np.array([rgb(q) for q in F.RAMP[ramp]]);fc=np.stack([np.interp(v,[0,.42,.5,1],[C[3][i]*.97+.03,C[2][i]*1.1+.02,C[2][i]*.92,(C[1][i]*.55+C[2][i]*.55)]) for i in range(3)],-1)
    rng=np.random.default_rng(3);scr=nd.gaussian_filter(rng.random((H,W)),(K*.6,K*14));scr=(scr-scr.mean())/scr.std();fc=np.clip(fc*(1+.035*scr)[...,None],0,1);met=met*(1-flat[...,None])+fc*flat[...,None]
    line=np.exp(-((d-bev*1.02)/.9)**2)*.35;met=met*(1-line[...,None]*.55);c,a=over(c,a,np.clip(met,0,1),m);return over(c,a,np.broadcast_to(rgb(0x140C12),c.shape),m*np.clip(1.6-d,0,1)*.0)
def main():
    os.makedirs(OUT,exist_ok=True);fc,fa=flame()
    for name,L in NAMES.items():
        c,a=fc.copy(),fa.copy();low=22 if name=='logo_en' else 0        # хвост у Q
        if L: c,a=forge(c,a,word(L[1],250,900,466-low,14),'fire',0x7A2408,15,12.);c,a=forge(c,a,word(L[0],168,612,268-low,10),'ice',0x39466A,11,8.)
        p=np.dstack([c*a[...,None],a]).reshape(H//K,K,W//K,K,4).mean((1,3));p[...,:3]/=np.maximum(p[...,3:],1e-4);Image.fromarray((np.clip(p,0,1)*255+.5).astype('uint8'),'RGBA').save(f'{OUT}/{name}.png',optimize=True)
main()
