"""Карточки находок из сундука и доска заказов.
card_N — рама редкости N с лентой под имя (середина прозрачная), cardback_N — цвет под портретом, card_rear — рубашка, splash_ID — большой портрет героя с растворённым низом,
sheet_0..2 — листки доски (третий для розыска), planks — сама доска. Запуск: cards.py [ПАПКА] [cards|splash|board]"""
import sys,os,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
import frames as F
from frames import rgb,sm,box,metal,over,rope,gemstone,RAMP
HERE=os.path.dirname(os.path.abspath(__file__));A_=[a for a in sys.argv[1:] if a not in('cards','splash','board')];OUT=A_[0] if A_ else HERE+'/../UnityProject/Assets/Resources/Icons'
F.S=3                                     # точек расчёта на единицу интерфейса, картинка выходит вдвое меньше
aa=lambda d:np.clip(d*3+.5,0,1)
def grid(w,h): y,x=(np.mgrid[0:h*3,0:w*3]+.5)/3;return x,y
def save(name,c,a,by=2):
    if a.shape[0]%by or a.shape[1]%by: a=a[:a.shape[0]//by*by,:a.shape[1]//by*by];c=c[:a.shape[0],:a.shape[1]]
    h,w=a.shape;q=lambda z:z.reshape(h//by,by,w//by,by,*z.shape[2:]).mean((1,3));A=q(a);C=q(c*a[...,None])/np.maximum(A,1e-4)[...,None]
    Image.fromarray((np.clip(np.dstack([C,A]),0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/{name}.png',optimize=True)
flat=lambda c,h:np.broadcast_to(rgb(h),c.shape)
DARK=0x0D0B12;W,H,M=300,404,20            # карточка и поле вокруг неё под тень, ленту и навершие
# рама, камень, цвет внутри сверху и снизу, лента: светлая и тёмная
KIND=[('steel',0x6FA8E0,(0x4A6E9C,0x18202F),(0x4C7FB8,0x274A75)),('jade',0x54E08A,(0x3F9A62,0x10281C),(0x3FA35C,0x1C5E36)),('gold',0xFF7A22,(0xC27826,0x33180A),(0xD9822A,0x8A4212)),
 ('violet',0xD08CFF,(0x8450DC,0x1E0E3A),(0x8E54E0,0x4A2496)),('rose',0xFF6A6A,(0xD0444C,0x380A14),(0xD2434E,0x7C1828)),('teal',0x8CFFF0,(0x1FA3A6,0x05242A),(0x1C9AA0,0x0C5056))]
def fill(c,a,x,y,d,k):
    """цвет карточки: сияние за героем, ромбы по низу"""
    up,lo=map(rgb,k[2]);r=np.hypot((x-W/2)/190.,(y-130)/215.);t=np.clip(1-r,0,1)**.8;g=lo*(1-t[...,None])+up*t[...,None];an=np.arctan2(y-150,x-W/2);ray=.5+.5*np.cos(an*18);g=g*(1+.16*(ray>.55)*t*(y<300))[...,None]
    q=abs(((x-W/2)/22.)%1-.5)+abs((y/22.)%1-.5);g=g*(1+.20*np.exp(-((q-.5)/.045)**2)*sm(250,330,y))[...,None];return over(c,a,np.clip(g,0,1),aa(d-3))
def back(i):
    x,y=grid(W,H);d=box(x,y,W,H,24,10);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);c,a=fill(c,a,x,y,d,KIND[i]);save(f'cardback_{i}',c,a,3)
def rim(c,a,x,y,d,ramp,w=13.):
    prof=rope(d,1.6,w,4.2)+rope(d,8.4,w-.8,1.6);c,a=over(c,a,np.zeros_like(c),.62*np.exp(-np.maximum(0,d-w)/7.)*aa(d-w));c,a=over(c,a,metal(prof,ramp,1.12,.7),aa(d)*aa(w-d));c,a=over(c,a,flat(c,DARK),aa(d)*aa(2.1-d));return over(c,a,flat(c,DARK),aa(d-w+.4)*aa(w+1.6-d))
def solid(c,a,e,ramp,h=3.2,soft=3.6,line=2.):
    """накладка из металла по форме e (сколько до края внутрь)"""
    c,a=over(c,a,np.zeros_like(c),.45*np.exp(-np.maximum(0,-e-line)**2/9.)*(e<0));c,a=over(c,a,flat(c,DARK),aa(e+line));return over(c,a,metal(h*sm(0,soft,e)+.9*np.exp(-((e-soft-1.8)/1.1)**2),ramp,1.2,.8),aa(e))
def card(i):
    ramp,gem,_,rib=KIND[i];x,y=grid(W+2*M,H+2*M);X=x-M;Y=y-M;d=box(X,Y,W,H,24,10);c=np.zeros(x.shape+(3,));a=.60*np.exp(-np.maximum(0,-box(X,Y-5,W,H,24,10))**2/46.)*(1-aa(d-2))
    # нижняя плашка под надписи: темнее, с кромкой
    pl=np.minimum(d-10,Y-262);c,a=over(c,a,flat(c,0x15131F),.74*aa(pl));c,a=over(c,a,rgb(gem)*.5+.0*c,.55*aa(pl-4)*aa(5.4-pl))
    c,a=rim(c,a,X,Y,d,ramp)
    u=np.minimum(X,W-X);v=np.minimum(Y,H-Y);sx=np.where(X<W/2,1.,-1.);sy=np.where(Y<H/2,1.,-1.);gold='gold' if i>=2 else ramp
    # углы: косынка с вырезом, у редких ещё и завитки вдоль рамы
    n=(38,42,50,58,58,64)[i];e=np.minimum(d-.4,(n-(u+v))/1.4142);e=np.minimum(e,np.hypot(u-n*.98,v-n*.98)-n*.66);c,a=solid(c,a,np.where((u<110)&(v<110),e,-20.),gold)
    if i>=2:
        for L in(1,-1):       # лист вдоль рамы от каждого угла
            p,q=(u,v) if L>0 else (v,u);t=(p-n*.72)/(44.+6*(i>2));wid=7.6*np.sin(np.pi*np.clip(t,0,1)**.62)*(1-.35*t);e=np.where((t>0)&(t<1),wid-abs(q-7.2-2.2*np.sin(t*5)),-20.)/1.25;c,a=solid(c,a,e,gold,2.4,2.6,1.7)
    r=(4.4,4.8,6.2,7.2,7.2,7.6)[i];c,a=gem_round(c,a,u,v,15.5,15.5,r,gem,sx,sy,gold)
    # навершие: камень между крыльями
    k=(0,.74,.90,1.05,1.12,1.18)[i]
    if k:
        P=(X-W/2)/k;Q=(Y-4)/k;p=abs(P);wing=np.where(p<62,9.5*np.clip(1-p/62.,0,1)**.8+3.2*np.cos(p*.20)*(1-p/62.)-abs(Q-1.5+p*.10-5*np.exp(-((p-30)/13.)**2)),-20.)*k/1.3;c,a=solid(c,a,wing,gold,3.,3.)
        c,a=solid(c,a,(20-np.hypot(P,Q*1.02))*k,gold,4.2,4.4);c,a=gem_big(c,a,P,Q,13.4,gem,k)
    # лента под имя: полотно, а за ним подвёрнутые концы
    cy=272.;h=25.;bend=lambda z:cy+5.5*np.cos((z-W/2)/W*np.pi*.92)-3;yy=Y-bend(X);R1,R2=map(rgb,rib)
    tail=np.minimum(np.minimum(X+15,W+15-X),h-2-abs(yy-9));ins=np.minimum(X+15,W+15-X)-9+np.abs(yy-9)*.55;tail=np.where((X<18)|(X>W-18),np.minimum(tail,ins),-20.);c,a=over(c,a,flat(c,DARK),aa(tail+2));c,a=over(c,a,np.clip(R2*(.62+.012*(9-yy))[...,None],0,1),aa(tail))
    e=np.minimum(np.minimum(X+4,W+4-X),h-abs(yy));c,a=over(c,a,np.zeros_like(c),.50*np.exp(-np.maximum(0,-np.minimum(np.minimum(X+4,W+4-X),h-abs(yy-5)))**2/14.)*(e<0));c,a=over(c,a,flat(c,DARK),aa(e+2.2))
    t=np.clip(yy/h*.5+.5,0,1);fold=1+.10*np.cos((X-W/2)/W*np.pi*2)-.16*sm(.40,.50,abs(X-W/2)/W);col=(R1*1.10*(1-t[...,None])+R2*t[...,None])*fold[...,None];weave=1+.035*np.sin(X*2.1)*np.sin(Y*2.1);col=col*weave[...,None];col=np.clip(col+.16*np.exp(-((yy+h-7)/2.6)**2)[...,None],0,1);c,a=over(c,a,col,aa(e))
    ln=np.exp(-((h-abs(yy)-4.6)/1.05)**2)*aa(e-2);g=metal(rope(h-abs(yy),3.2,6.2,1.6),'gold',1.1);c,a=over(c,a,g,np.clip(ln*1.25,0,1));save(f'card_{i}',c,a)
def gem_round(c,a,u,v,cx,cy,r,col,sx,sy,ramp):
    d=np.hypot(u-cx,v-cy);c,a=over(c,a,flat(c,DARK),aa(r+3.4-d));c,a=over(c,a,metal(np.sqrt(np.maximum(0,(r+2.4)**2-d**2))*.55,ramp,1.,.7),aa(r+2.2-d));p=(u-cx)*sx/r;q=(v-cy)*sy/r;g=rgb(col)*(1.0-.50*(p+q)/1.6)[...,None];g=g*(.62+.5*np.clip(1-(p-.3)**2-(q-.35)**2,0,1))[...,None]+np.exp(-((p+.35)**2+(q+.42)**2)/.05)[...,None]*.95;return over(c,a,np.clip(g,0,1),aa(r-d))
def gem_big(c,a,P,Q,r,col,k):
    """камень навершия: грани кругом, светлая площадка посередине"""
    d=np.hypot(P,Q);an=np.arctan2(Q,P);s=np.floor(an/(np.pi/6)+.5);f=np.random.default_rng(int(col)%997).random(13)[(s.astype(int)+6)%13];L=.80+.42*(-np.sin(an)*.75-np.cos(an)*.45)+.30*(f-.5);tab=d<r*.55;L=np.where(tab,1.18-.34*(P+Q)/r,L);g=rgb(col)*L[...,None]+.12*(L>1.1)[...,None];edge=np.exp(-((d-r*.55)/.8)**2)*.32;g=g+edge[...,None]+np.exp(-((P+r*.32)**2+(Q+r*.38)**2)/(r*.9))[...,None]*.9
    c,a=over(c,a,flat(c,DARK),aa((r+1.6-d)*k));return over(c,a,np.clip(g,0,1),aa((r-d)*k))
def rear():
    """рубашка: синяя с бронзой, решётка и пламя в кольце"""
    x,y=grid(W+2*M,H+2*M);X=x-M;Y=y-M;d=box(X,Y,W,H,24,10);c=np.zeros(x.shape+(3,));a=.60*np.exp(-np.maximum(0,-box(X,Y-5,W,H,24,10))**2/46.)*(1-aa(d-2));P=X-W/2;Q=Y-H/2;r=np.hypot(P,Q);t=np.clip(1-r/250,0,1)[...,None];g=rgb(0x15182F)*(1-t)+rgb(0x3C4C8E)*t
    q=abs((P/30.+Q/30.)%1-.5),abs((P/30.-Q/30.)%1-.5);l=np.exp(-((np.minimum(.5-q[0],.5-q[1]))/.035)**2);g=g*(1+.42*l*sm(96,120,r))[...,None];c,a=over(c,a,np.clip(g,0,1),aa(d-2));c,a=rim(c,a,X,Y,d,'bronze');b=box(X,Y,W,H,24,10)-20;c,a=over(c,a,metal(rope(b,0,3.4,1.5),'bronze',1.),aa(b)*aa(3.4-b))
    c,a=solid(c,a,np.minimum(96-r,r-86),'bronze',2.6,3.);
    def tongue(px,py,w_,up,lean):          # язык пламени: капля, кончик уходит вбок
        t=np.clip((Q-py+up)/up,-1,2);cx=px+lean*(1-t)**2;return np.where(t<0,-20.,np.where(t<=1,w_*np.sin(np.pi*np.clip(t,0,1)*.62)**1.25/np.sin(np.pi*.62)**1.25-abs(P-cx),w_-np.hypot(P-px,Q-py)))*.86
    f=np.maximum.reduce([tongue(0,26,34,104,10),tongue(-26,34,20,62,-10),tongue(27,36,19,54,12)]);c,a=solid(c,a,f,'gold',3.4,5.);g=np.maximum(tongue(0,34,19,60,6),-20);c,a=over(c,a,rgb(0xFF7A22)*(1-np.clip((Q+20)/70,0,1))[...,None]*.9+rgb(0xFFE08A)*np.clip((Q+20)/70,0,1)[...,None],aa(g))
    u=np.minimum(X,W-X);v=np.minimum(Y,H-Y);e=np.minimum(d-.4,(46-(u+v))/1.4142);e=np.minimum(e,np.hypot(u-45,v-45)-30);c,a=solid(c,a,np.where((u<90)&(v<90),e,-20.),'bronze');save('card_rear',c,a)
def splash(h):
    """портрет во всю ширину карточки: вырезан шире, чем для клетки, внизу и по бокам растворяется в цвет редкости"""
    import faces as FC
    v=FC.WHO[h];f=f'{HERE}/painted/p_{h}_1.png';w,t=276,262
    if os.path.exists(f): im=Image.open(f).convert('RGB');cx,cy,s=v[1]
    else: k=v[2];N=900;z=min(1.,k[2]*1.30);im=FC.shot(h,(k[0],k[1]+(z-k[2])*.16,z),*v[3:],N=N);cx,cy,s=.5,.5,1.
    P=im.width;s=min(1.,s*1.06);sw=s*P;sh=sw*t/w;x0=min(max(cx*P-sw/2,0),P-sw);y0=min(max(cy*P-sh*.50,0),P-sh);im=im.crop((int(x0),int(y0),int(x0+sw),int(y0+sh))).resize((int(w*1.5),int(t*1.5)),Image.LANCZOS)
    q=np.asarray(im.filter(ImageFilter.UnsharpMask(1.4,60,2)),float)/255;q=np.clip(q*np.clip(.40/max(q.mean(),.05),1,1.35),0,1);y,x=np.mgrid[0:q.shape[0],0:q.shape[1]]/1.5;d=box(x,y+0,w,t+60,14,6);al=np.clip(d,0,1)*(1-.90*sm(t-46,t-2,y))
    Image.fromarray((np.dstack([q,al])*255+.5).astype('uint8')).save(f'{OUT}/splash_{h}.png',optimize=True)
# ---------- доска заказов ----------
def fbm(shape,s,seed,n=4,asp=(1,1)):
    rng=np.random.default_rng(seed);o=0;w=1.;t=0
    for i in range(n): q=nd.gaussian_filter(rng.random(shape),(s*asp[0]/2**i,s*asp[1]/2**i),mode='wrap');q=(q-q.mean())/(q.std()+1e-9);o=o+q*w;t+=w;w*=.55
    return o/t
def sheet(i,wanted=False):
    w,h,m=198,502,12;x,y=grid(w+2*m,h+2*m);X=x-m;Y=y-m;s=x.shape;edge=fbm(s,20,40+i)*1.7+fbm(s,5,50+i)*.75;d=np.minimum(np.minimum(X,w-X),np.minimum(Y,h-Y))-1.6+edge*np.clip(.6+Y/h*.7,.6,1.3)
    for cx,cy,r in(((w,150+90*i,9),(0,350-70*i,7),(w*.32+30*i,h,12))): d=np.minimum(d,np.hypot(X-cx,(Y-cy)*.7)-r+edge*1.5)      # надрывы
    c=np.zeros(s+(3,));a=.55*np.exp(-np.maximum(0,-(nd.shift(d,(9,5),mode='nearest')))**2/20.);old=fbm(s,46,60+i);fib=fbm(s,4,70+i,3);base=rgb(0xFBECC4) if not wanted else rgb(0xF8DDA8);t=np.clip(.5+.30*old,0,1)[...,None];col=base*(1-.17*t*np.array([.6,.9,1.3]))*(1+.022*fib)[...,None]
    burn=np.exp(-np.maximum(0,d)/7.)*.55+np.exp(-np.maximum(0,d)/24.)*.24;col=col*(1-burn[...,None]*np.array([.62,.80,1.]))
    for yy,k in((h*.335,1),(h*.665,-1)): q=Y-yy+1.6*np.sin(X*.05+i);col=col*(1+.10*k*np.exp(-np.maximum(0,q)/9.)*(q>0)-.13*np.exp(-np.maximum(0,-q)/7.)*(q<=0))[...,None]             # сгибы
    for cx,cy,r in((40+60*i,400-40*i,24),(150-40*i,60+30*i,17)): q=np.hypot(X-cx,Y-cy)+2*edge;col=col*(1-.10*np.exp(-((q-r)/1.6)**2)-.045*(q<r))[...,None]                    # след от кружки
    c,a=over(c,a,np.clip(col,0,1),aa(d));inkc=rgb(0x8E241C if wanted else 0x4A3322);wob=.5*fbm(s,9,80+i);q=np.minimum(np.minimum(X-9,w-9-X),np.minimum(Y-9,h-9-Y))+wob;dry=np.clip(.72+.5*fbm(s,2.2,90+i,2),0,1)
    def ink(c,a,k): return over(c,a,np.broadcast_to(inkc,c.shape),np.clip(k,0,1)*dry*aa(d-1))
    c,a=ink(c,a,.62*np.clip(1.5-abs(q-1)*1.9,0,1)+.42*np.clip(1.1-abs(q-4.6)*2,0,1))
    # окошко под картинку: тушь по краю, внутри темнее и штрихи
    b=box(X-15,Y-65,168,146,5)+wob*.6;z=np.clip(1-np.hypot((X-99)/95.,(Y-130)/90.),0,1);pic=(rgb(0xB88A50) if not wanted else rgb(0xC46A44))*(.62+.62*z)[...,None]*(1+.05*fib)[...,None];hat=np.clip(np.sin((X+Y)*1.55)*.5+.1,0,1)*(1-z)*.40;pic=pic*(1-hat)[...,None];c,a=over(c,a,np.clip(pic,0,1),.92*aa(b));c,a=ink(c,a,np.clip(2.6-abs(b-1.2)*1.7,0,1))
    for yy in(359,401): c,a=ink(c,a,.75*np.clip(1.3-abs(Y-yy-wob)*1.5,0,1)*(np.sin(X*.95)>-.25)*aa(np.minimum(X-18,w-18-X)))         # точки под наградой
    if wanted:         # сургуч с лентой
        R=15+1.5*np.sin(np.arctan2(Y-206,X-172)*7+1)+.9*edge;q=R-np.hypot(X-172,Y-206);c,a=over(c,a,np.zeros_like(c),.4*np.exp(-np.maximum(0,-(q-1))**2/9.)*(q<1));c,a=over(c,a,rgb(0xB4231E)*(.70+.55*np.clip(sm(0,6,q)-.5*sm(6.5,8.5,q)+.5*sm(9,11,q)-.022*((X-172)+(Y-206)),0,1.2))[...,None]+.0,aa(q))
    # кованый гвоздь
    q=9.6-np.hypot(X-99,Y-13);c,a=over(c,a,np.zeros_like(c),.5*np.exp(-np.maximum(0,-(9.6-np.hypot(X-101.5,Y-18)))**2/12.)*(q<0));c,a=over(c,a,flat(c,DARK),aa(q+1.4));c,a=over(c,a,metal(np.sqrt(np.maximum(0,9.6**2-np.hypot(X-99,Y-13)**2))*.8+.35*fbm(s,3,7),'gold' if wanted else 'steel',.9,.8),aa(q));save(f'sheet_{i}',c,a)
def planks():
    w,h=640,540;x,y=grid(w,h);s=x.shape;c=np.zeros(s+(3,));n=5;ph=h/n;k=np.clip((y//ph).astype(int),0,n-1);v=y-k*ph;rng=np.random.default_rng(3);g=fbm(s,34,11,4,(.16,3.2));g2=fbm(s,9,12,3,(.10,5));tone=rng.uniform(-.09,.09,n)[k];knot=np.zeros(s);warp=np.zeros(s)
    for _ in range(9): cx,cy,r=rng.uniform(30,610),rng.uniform(20,520),rng.uniform(7,13);q=np.hypot((x-cx)/2.1,y-cy)/r;knot+=np.exp(-q**2*1.3);warp+=np.exp(-q**2/6)*4*np.sin(q*7)*.12
    t=np.clip(.52+.17*g+.10*g2+warp*.5,0,1);A,B,C=rgb(0x4A2C1C),rgb(0x7A4C2C),rgb(0xA8713F);c=np.where(t[...,None]<.5,A+(B-A)*(t*2)[...,None],B+(C-B)*(t*2-1)[...,None])*(1+tone)[...,None]*(1-.55*np.clip(knot,0,1))[...,None]
    e=np.minimum(v,ph-v)+.5*fbm(s,7,13);c=c*(1-.78*np.exp(-np.maximum(0,e-.6)/1.7))[...,None];c=np.clip(c*(1+.24*np.exp(-((v-4.6)/1.6)**2))[...,None],0,1)
    a=np.ones(s)
    for i in range(n):
        for cx in(17,w-17):
            q=5.6-np.hypot(x-cx,y-(i+.5)*ph);c,a=over(c,a,np.zeros_like(c),.5*np.exp(-np.maximum(0,-(q-.8))**2/6.)*(q<0));c,a=over(c,a,metal(np.sqrt(np.maximum(0,5.6**2-np.hypot(x-cx,y-(i+.5)*ph)**2)),'steel',.9,.6)*.82,aa(q))
    d=box(x,y,w,h,16);c=c*(1-.62*np.exp(-np.maximum(0,d)/12.))[...,None];c,a=over(np.zeros_like(c),np.zeros(s),c,aa(d));save('planks',c,a,3 if '--small' in sys.argv else 2)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);from concurrent.futures import ProcessPoolExecutor
    want=[a for a in sys.argv[1:] if a in('cards','splash','board')] or ['cards','splash','board'];J=[]
    if 'cards' in want: J+=[(back,i) for i in range(6)]+[(card,i) for i in range(6)]+[(rear,)]
    if 'splash' in want: import faces;J+=[(splash,h) for h in faces.WHO]
    if 'board' in want: J+=[(sheet,0),(sheet,1),(sheet,2,True),(planks,)]
    with ProcessPoolExecutor(4) as ex: [q.result() for q in [ex.submit(*j) for j in J]]
    print(len(J),'картинок')
