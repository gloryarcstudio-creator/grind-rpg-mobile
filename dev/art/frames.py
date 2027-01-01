"""Рамы интерфейса: окно, кнопка, табличка, рамки портретов, линейка под заголовком. Рельеф считается как высота, свет падает слева сверху.
frames.py [ПАПКА] — по умолчанию Icons проекта. Таблички (panel, button, circle) красит EmberPlate.shader: R светлее, G темнее, B светлая грань, A форма. Остальное сразу в цвете.
Рамки портретов tile_* и их форма tile_mask ложатся в painted/frames: их накладывает faces.py"""
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
OUT=sys.argv[1] if len(sys.argv)>1 else '../UnityProject/Assets/Resources/Icons'
TILES=os.path.join(os.path.dirname(os.path.abspath(__file__)),'painted/frames');os.makedirs(TILES,exist_ok=True)
S=4
rgb=lambda c:np.array([(c>>16)&255,(c>>8)&255,c&255])/255.
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grid(w,h): y,x=(np.mgrid[0:h*S,0:w*S]+.5)/S;return x,y
def down(a): h,w=a.shape[:2];return a.reshape(h//S,S,w//S,S,*a.shape[2:]).mean((1,3))
def save(name,c,a,to=None):
    """c с множителем не умножен на альфу; усредняем с весом альфы, чтобы края не темнели"""
    A=down(a);C=down(c*a[...,None])/np.maximum(A,1e-4)[...,None]
    Image.fromarray((np.clip(np.dstack([C,A]),0,1)*255+.5).astype(np.uint8),'RGBA').save(f'{to or OUT}/{name}.png')
def box(x,y,w,h,r,cut=0.):
    """сколько до края внутрь: прямоугольник с круглым углом, cut — насколько угол срезан наискось"""
    q=np.maximum(np.stack([abs(x-w/2)-(w/2-r),abs(y-h/2)-(h/2-r)]),-1e9);d=r-(np.hypot(*np.maximum(q,0))+np.minimum(q.max(0),0))
    if cut: d=np.minimum(d,((w/2-abs(x-w/2))+(h/2-abs(y-h/2))-cut)/1.4142)
    return d
RAMP=dict(bronze=(0x1E1418,0x5A4034,0xA97C48,0xE9C27A,0xFFF2CC),steel=(0x14151E,0x3C4356,0x7C8AA3,0xB9C8DC,0xF6FBFF),jade=(0x0C1A16,0x1F5140,0x3F9A62,0x93DC8E,0xEFFFDC),gold=(0x2A1408,0x8A4E12,0xE09A2C,0xFFD86A,0xFFFBE0),violet=(0x180C2C,0x4C2690,0x8F58E0,0xC9A2FF,0xFBF2FF),rose=(0x2A0A12,0x8E1F38,0xE0485A,0xFF9C92,0xFFF0E6))
def metal(H,ramp,k=1.,spec=.55):
    """железо по высоте H (в точках): наклон к лампе выбирает ступень цвета"""
    gy,gx=np.gradient(H,1/S);n=np.stack([-gx,-gy,np.ones_like(H)/k]);n/=np.linalg.norm(n,axis=0);L=np.array([-.50,-.72,.52]);L=L/np.linalg.norm(L);d=np.tensordot(L,n,1);t=np.clip(.40+.62*(d-L[2]*.62)/.95,0,1)
    C=np.array([rgb(c) for c in RAMP[ramp]]);u=np.linspace(0,1,5);c=np.stack([np.interp(t,u,C[:,i]) for i in range(3)],-1);r=2*d*n[2]-L[2];return np.clip(c+spec*np.clip(r,0,1)[...,None]**14*np.array([1,.96,.86]),0,1)
def over(c,a,c2,a2): a2=a2[...,None] if a2.ndim==2 else a2;A=a[...,None];o=a2+A*(1-a2);return (c2*a2+c*A*(1-a2))/np.maximum(o,1e-5),o[...,0]
aa=lambda d:np.clip(d*S+.5,0,1)          # гладкий край
def rope(d,a,b,h): return h*np.sqrt(np.maximum(0,1-((d-(a+b)/2)/((b-a)/2))**2))      # валик между a и b
def gemstone(x,y,cx,cy,r,col,c,a,sq=1.):
    """огранённый камень ромбом в оправе"""
    d=r-(abs(x-cx)/sq+abs(y-cy));u=(x-cx)/r;v=(y-cy)/r;C=rgb(col);k=np.where(v<0,np.where(u<0,1.55,1.10),np.where(u<0,.92,.52));k=np.where(abs(u)+abs(v)<.42,1.25,k);g=np.clip(C*k[...,None]+.10*(k>1.2)[...,None],0,1);g=np.clip(g+np.exp(-(((u+.25)**2+(v+.32)**2)/.018))[...,None]*.9,0,1);return over(c,a,g,aa(d))
def ink(c,a,d,w=2.,col=0x0B0A12): return over(c,a,np.broadcast_to(rgb(col),c.shape),aa(d)*aa(w-d+0*d))
# ---------- таблички под краску ----------
def plate(name,R,Z,rim,line,gloss=0.,cut=0.,foot=.30,N=128):
    x,y=grid(N,N);d=box(x,y,N,N,R,cut);a=aa(d);t=y/N
    up=np.interp(y,[0,Z,N/2,N],[.80,.16,0,0]);low=np.interp(y,[0,N/2,N-Z,N],[0,0,.08,foot])
    if gloss: up=np.maximum(up,gloss*sm(rim+line+1,rim+line+5,d)*(1-sm(N*.47,N*.51,y))*(.55+.45*(1-y/(N*.5))))
    ring=aa(d-rim)*aa(rim+line-d);lit=np.interp(y,[0,Z,N-Z,N],[1.,.42,.22,.16]);edge=1-aa(d-rim);groove=aa(d-rim-line)*(1-sm(rim+line,rim+line+5,d))*np.interp(y,[0,N/2,N],[.40,.22,.05])
    G=np.maximum(np.maximum(low,edge*.92),groove);Rr=up*(1-edge)*(1-ring);B=ring*lit
    save(name,np.dstack([Rr,G*(1-ring),B]),a)
# ---------- окно ----------
def window(name='window',N=256,P=10,ramp='bronze',inner=(0x34324A,0x232231)):
    """P — поле под мягкую тень вокруг. Растягивается всё, кроме углов по 96 точек"""
    x,y=grid(N,N);X=x-P;Y=y-P;W=N-2*P;d=box(X,Y,W,W,20,12);c=np.zeros(x.shape+(3,));a=.62*np.exp(-np.maximum(0,-box(X,Y-3,W,W,20,12))**2/22.)*sm(P+3,0,-box(X,Y-3,W,W,20,12)+0*x)
    face=rgb(inner[0])+(rgb(inner[1])-rgb(inner[0]))*np.clip(Y/W,0,1)[...,None];c,a=over(c,a,face,aa(d))
    sh=np.exp(-np.maximum(0,d-13)/9.);c=c*(1-.42*sh*np.clip(1.15-Y/W,0,1)*aa(d-12))[...,None]                       # тень рамы внутрь
    H=rope(d,2.2,12.4,3.4)+rope(d,8.6,11.8,1.3);m=metal(H,ramp,1.15);c,a=over(c,a,m,aa(d)*aa(12.6-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d)*aa(2.4-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d-12.4)*aa(14.6-d));c,a=over(c,a,np.broadcast_to(rgb(0x6A6482),c.shape),.55*aa(d-14.6)*aa(16-d)*np.clip(1.2-Y/W,.25,1))
    # накладки по углам: косынка с завитым краем, заклёпка и камень
    u=np.minimum(X,W-X);v=np.minimum(Y,W-Y);e=np.minimum(d-.6,(46-(u+v))/1.4142);e=np.minimum(e,np.hypot(u-46,v-46)-31.);sg=np.where(X<W/2,1,-1);sv=np.where(Y<W/2,1,-1)
    q=np.where((u<90)&(v<90),e,-9.);h=2.6*sm(0,3.2,q)+1.1*np.exp(-((q-5.2)/1.3)**2);m=metal(h,ramp,1.3,.7);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(q+1.8)*aa(d));c,a=over(c,a,m,aa(q)*aa(d))
    r=5.2-np.hypot(u-14.,v-14.);cc=metal(np.sqrt(np.maximum(0,5.2**2-np.maximum(0,5.2-r)**2))*.9,'gold' if ramp=='bronze' else ramp,1.);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(r+1.5));c,a=over(c,a,cc,aa(r))
    save(name,c,a)
# ---------- рамки портретов ----------
def tile(name,ramp,gem,N=256,crest=0):
    x,y=grid(N,N);d=box(x-3,y-3,N-6,N-6,30,16);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape)
    w=17.;inn=np.exp(-np.maximum(0,d-w)/11.);c,a=over(c,a,np.zeros_like(c),.60*inn*aa(d-w+1)*np.clip(1.25-y/N*.6,0,1))      # тень рамки на портрет
    low=sm(N*.62,N*.99,y)*.72*aa(d-w+1);c,a=over(c,a,np.broadcast_to(rgb(0x0C0B14),c.shape),low)          # внизу темнее: там звёзды
    H=rope(d,2.4,w,4.6)+rope(d,10.5,w-1.2,1.9);m=metal(H,ramp,1.1,.65);c,a=over(c,a,m,aa(d)*aa(w-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d)*aa(3.-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d-w+.6)*aa(w+2.-d))
    X=x-3;Y=y-3;W=N-6;u=np.minimum(X,W-X);v=np.minimum(Y,W-Y)
    if crest>0:
        e=np.minimum(d-.4,(40+crest*4-(u+v))/1.4142);q=np.where((u<80)&(v<80),e,-9.);h=3.4*sm(0,4.,q)+1.4*np.exp(-((q-6.6)/1.6)**2);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(q+2.4)*aa(d));c,a=over(c,a,metal(h,'gold' if crest>1 else ramp,1.2,.8),aa(q)*aa(d))
        r=4.6+crest*.7;s=r-np.hypot(u-15,v-15);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(s+1.8));c,a=over(c,a,np.clip(rgb(gem)*(1.05-.55*((v-15)*np.where(Y<W/2,1,-1)/r+(u-15)*np.where(X<W/2,1,-1)/r)/1.6)[...,None]+np.exp(-(((u-15)*np.where(X<W/2,1,-1)+1.6)**2+((v-15)*np.where(Y<W/2,1,-1)+1.8)**2)/2.2)[...,None]*.9,0,1),aa(s))
    save(name,c,a,TILES)
    if name=='tile_0': Image.fromarray((down(aa(d-3.))*255+.5).astype(np.uint8)).save(f'{TILES}/tile_mask.png')
def rule(name='rule',W=512,H=40):
    x,y=grid(W,H);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);u=abs(x-W/2)/(W/2);t=2.1*(1-u)**.55+.25;d=t-abs(y-H/2);fade=sm(1.,.72,u);g=np.array([rgb(q) for q in(0xFFF0C0,0xE9B45A,0x8A5A2C)]);k=np.clip((y-H/2)/3+.5,0,1);col=np.stack([np.interp(k,[0,.45,1],g[:,i]) for i in range(3)],-1)
    c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),.55*np.exp(-np.maximum(0,-(d-.5))**2/5.)*fade);c,a=over(c,a,col,aa(d)*fade)
    for dx,r in((0,12.5),(-26,5.2),(26,5.2)):
        e=r+2.-(abs(x-W/2-dx)+abs(y-H/2));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(e+1.6));c,a=over(c,a,metal(2.2*sm(0,2.6,e),'gold',1.2),aa(e))
        if dx==0: c,a=gemstone(x,y,W/2,H/2,r-3.4,0xFF7A22,c,a)
    save(name,c,a)
def cell(name,ramp,gem,inner,N=128,crest=0):
    """Клетка вещи или питомца: та же рамка редкости, но внутри свой тёмный цвет с подсветкой. Тянется девятью кусками, край 30"""
    x,y=grid(N,N);d=box(x-1.5,y-1.5,N-3,N-3,15,8);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);w=8.5
    r=np.hypot((x-N/2)/(N*.62),(y-N*.44)/(N*.62));k=np.clip(1-r,0,1)**1.3;bg=rgb(inner[1])*(1-k[...,None])+rgb(inner[0])*k[...,None];c,a=over(c,a,bg,aa(d-w+1));c,a=over(c,a,np.zeros_like(c),.55*np.exp(-np.maximum(0,d-w)/5.)*aa(d-w+1))
    H=rope(d,1.2,w,2.6)+rope(d,5.4,w-.6,1.);c,a=over(c,a,metal(H,ramp,1.1,.65),aa(d)*aa(w-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d)*aa(1.7-d));c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(d-w+.4)*aa(w+1.1-d))
    X=x-1.5;Y=y-1.5;W=N-3;u=np.minimum(X,W-X);v=np.minimum(Y,W-Y)
    if crest>0:
        e=np.minimum(d-.2,(20+crest*2-(u+v))/1.4142);q=np.where((u<40)&(v<40),e,-9.);h=1.9*sm(0,2.2,q)+.8*np.exp(-((q-3.4)/.9)**2);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(q+1.4)*aa(d));c,a=over(c,a,metal(h,'gold' if crest>1 else ramp,1.2,.8),aa(q)*aa(d))
        r=2.6+crest*.3;s=r-np.hypot(u-7.6,v-7.6);c,a=over(c,a,np.broadcast_to(rgb(0x0D0B12),c.shape),aa(s+1.));c,a=over(c,a,np.broadcast_to(rgb(gem),c.shape),aa(s))
    save(name,c,a)
def sheen(name='sheen',N=128):
    """Блик, который бежит по кнопке: косая светлая полоса и тонкая вслед за ней. Низ слева, верх справа"""
    x,y=grid(N,N);u=x/N-(1-y/N)*.5;g=lambda c,w:np.exp(-((u-c)/w)**2);a=np.clip(.96*g(.19,.090)+.60*g(.41,.034),0,1)*sm(0,.05,x/N)*sm(1,.95,x/N);save(name,np.ones(x.shape+(3,)),a)
def medal(name,ramp,face,N=96,tick=False):
    """Кружок-медаль: знак оружия на портрете (medal) и «в отряде» (seal)"""
    x,y=grid(N,N);R=N/2-3;d=R-np.hypot(x-N/2,y-N/2+1);c=np.zeros(x.shape+(3,));a=.55*np.exp(-np.maximum(0,-(R-np.hypot(x-N/2,y-N/2-1)))**2/5.)*aa(R+3-np.hypot(x-N/2,y-N/2-.6))
    k=np.clip((y-3)/(2*R),0,1)[...,None];f=rgb(face[0])*(1-k)+rgb(face[1])*k;c,a=over(c,a,f,aa(d-6));c,a=over(c,a,np.zeros_like(c),.5*np.exp(-np.maximum(0,d-8.6)/3.2)*aa(d-8)*np.clip(1.4-1.2*k[...,0],0,1))
    H=rope(d,1.6,9.2,2.6);c,a=over(c,a,metal(H,ramp,1.15,.7),aa(d)*aa(9.2-d));ed=np.broadcast_to(rgb(0x0D0B12),c.shape);c,a=over(c,a,ed,aa(d)*aa(1.9-d));c,a=over(c,a,ed,.9*aa(d-8.4)*aa(9.9-d))
    if tick:
        def seg(ax,ay,bx,by,w): px,py=x-ax,y-ay;ux,uy=bx-ax,by-ay;t=np.clip((px*ux+py*uy)/(ux*ux+uy*uy),0,1);return w-np.hypot(px-ux*t,py-uy*t)
        q=np.maximum(seg(31,49,43,61,5.6),seg(43,61,66,34,5.6));c,a=over(c,a,np.broadcast_to(rgb(0x0E3A1A),c.shape),aa(q+2.6));c,a=over(c,a,np.clip(rgb(0xFFFFFF)-.16*np.clip((y-34)/30,0,1)[...,None]*np.array([1.2,.6,1.4]),0,1),aa(q))
    save(name,c,a)
# ---------- главный экран ----------
def forged(name,ramp,inner,w=8.5,crest=0,alpha=1.,N=128,R=17,cut=10,glow=.8,wide=False,hole=False):
    """Кованая табличка экрана боя, цвет уже внутри. hud_dusk, hud_hot, hud_sky — кнопки (свет изнутри), hud_plate — широкие таблички (ровный цвет). Тянется девятью кусками, край 42"""
    x,y=grid(N,N);d=box(x-1.5,y-1.5,N-3,N-3,R,cut);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);v=y/N
    if wide: bg=rgb(inner[0])*(1-v[...,None])+rgb(inner[1])*v[...,None]
    else: r=np.hypot((x-N/2)/(N*.60),(y-N*.42)/(N*.60));k=(np.clip(1-r,0,1)**1.15*glow+(1-v)*(1-glow))[...,None];bg=rgb(inner[1])*(1-k)+rgb(inner[0])*k
    if hole: bg=np.zeros_like(c);alpha=.62*np.exp(-np.maximum(0,d-w)/5.)*np.clip(1.25-.6*v,.3,1)      # рамка карты: внутри только тень от рамы
    c,a=over(c,a,bg,aa(d-w+1)*alpha);sh=np.exp(-np.maximum(0,d-w)/4.5)*aa(d-w+1);c,a=over(c,a,np.zeros_like(c),.55*sh*np.clip(1.3-v,.2,1));c,a=over(c,a,np.ones_like(c),.16*aa(d-w-.2)*aa(w+2.-d)*sm(.62,1.,v))   # тень рамы сверху, отблеск снизу
    H=rope(d,1.2,w,.30*w)+rope(d,w*.60,w-.5,.12*w);c,a=over(c,a,metal(H,ramp,1.15,.7),aa(d)*aa(w-d));e=np.broadcast_to(rgb(0x0D0B12),c.shape);c,a=over(c,a,e,aa(d)*aa(1.9-d));c,a=over(c,a,e,.95*aa(d-w+.6)*aa(w+.9-d))
    X=x-1.5;Y=y-1.5;W=N-3;u=np.minimum(X,W-X);z=np.minimum(Y,W-Y)
    if crest:
        q=np.where((u<40)&(z<40),np.minimum(d-.2,(crest-(u+z))/1.4142),-9.);h=1.9*sm(0,2.4,q)+.8*np.exp(-((q-3.6)/1.)**2);c,a=over(c,a,e,aa(q+1.5)*aa(d));c,a=over(c,a,metal(h,'gold' if ramp=='bronze' else ramp,1.25,.7),aa(q)*aa(d))
        r=3.1-np.hypot(u-8.6,z-8.6);c,a=over(c,a,e,aa(r+1.2));c,a=over(c,a,metal(np.sqrt(np.maximum(0,3.1**2-np.maximum(0,3.1-r)**2))*.9,'gold',1.),aa(r))
    save(name,c,a)
def pill(name='hud_pill',N=96):
    """Кошелёк и счётчики: капсула с тонким бронзовым краем. Край 47, рисуется с множителем 96 / высота"""
    x,y=grid(N,N);d=box(x-1,y-1,N-2,N-2,N/2-1.2);w=7.2;v=(y/N)[...,None];c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);c,a=over(c,a,rgb(0x100E1A)*(1-v)+rgb(0x2C2A40)*v,.93*aa(d-w+1));c,a=over(c,a,np.zeros_like(c),.5*np.exp(-np.maximum(0,d-w)/6.)*aa(d-w+1)*np.clip(1.4-y/N*1.4,0,1))
    H=rope(d,1.6,w,2.6);c,a=over(c,a,metal(H,'bronze',1.15,.7),aa(d)*aa(w-d));e=np.broadcast_to(rgb(0x0D0B12),c.shape);c,a=over(c,a,e,aa(d)*aa(2.4-d));c,a=over(c,a,e,.9*aa(d-w+.8)*aa(w+1.-d));save(name,c,a)
def bead(name='hud_dot',N=64):
    """Красная бусина: здесь есть что забрать"""
    x,y=grid(N,N);d=N/2-2-np.hypot(x-N/2,y-N/2);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);e=np.broadcast_to(rgb(0x0D0B12),c.shape);c,a=over(c,a,e,aa(d));c,a=over(c,a,metal(rope(d,3.,10.5,2.6),'gold',1.15,.7),aa(d-3.)*aa(10.5-d));c,a=over(c,a,e,.9*aa(d-10)*aa(12-d))
    k=np.clip(1-np.hypot((x-N*.42)/(N*.42),(y-N*.36)/(N*.42)),0,1)[...,None];c,a=over(c,a,rgb(0xB0121E)*(1-k)+rgb(0xFF6A58)*k,aa(d-11.4));g=np.clip(1-np.hypot((x-N*.43)/(N*.13),(y-N*.33)/(N*.085)),0,1);c,a=over(c,a,np.ones_like(c),.85*sm(0,.8,g));save(name,c,a)
def orb(name='hud_orb',N=256):
    """Круглая кнопка титана: кованый обод с гвоздями, внутри жёлоб, по которому бежит заряд (hud_orbit), и тёмная чаша со светом снизу"""
    x,y=grid(N,N);X=x-N/2;Y=y-N/2;d=N/2-3-np.hypot(X,Y);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);e=np.broadcast_to(rgb(0x0D0B12),c.shape);v=y/N;K=np.zeros_like(c);W=np.ones_like(c)
    k=np.clip(1-np.hypot(X/(N*.46),(Y-N*.20)/(N*.46)),0,1)[...,None]**1.2;c,a=over(c,a,rgb(0x1B1830)*(1-k)+rgb(0x6A4A78)*k,aa(d-40))                                    # чаша
    c,a=over(c,a,K,.62*np.exp(-np.maximum(0,d-46)/11.)*aa(d-44)*np.clip(1.35-v,.3,1))
    c,a=over(c,a,rgb(0x0B0A14)*(1-v[...,None])+rgb(0x24223A)*v[...,None],aa(d-15)*aa(39-d));c,a=over(c,a,K,.7*np.exp(-np.maximum(0,d-16)/4.)*aa(d-15)*aa(38-d))              # жёлоб заряда
    H=rope(d,2.,17.,5.4)+rope(d,11.,16.6,1.6);c,a=over(c,a,metal(H,'bronze',1.2,.8),aa(d)*aa(17-d));c,a=over(c,a,e,aa(d)*aa(3.4-d));c,a=over(c,a,e,.95*aa(d-16)*aa(18.6-d))
    H=rope(d,37.,46.,3.2);c,a=over(c,a,metal(H,'bronze',1.2,.8),aa(d-37)*aa(46-d));c,a=over(c,a,e,.95*aa(d-36.2)*aa(38.4-d));c,a=over(c,a,e,.95*aa(d-45)*aa(47.4-d))
    for t in np.radians((45,135,225,315)):                                                              # четыре золотых накладки держат обод
        u=X*np.cos(t)+Y*np.sin(t);w=-X*np.sin(t)+Y*np.cos(t);q=np.minimum(13-abs(w)-.30*np.maximum(0,(N/2-22)-u),np.minimum(d-1.,u-(N/2-50)));h=3.*sm(0,4.,q)+1.2*np.exp(-((q-5.5)/1.4)**2)
        c,a=over(c,a,e,aa(q+2.)*aa(d));c,a=over(c,a,metal(h,'gold',1.2,.8),aa(q));r=5.2-np.hypot(u-(N/2-25),w);c,a=over(c,a,e,aa(r+1.6));c,a=over(c,a,metal(np.sqrt(np.maximum(0,5.2**2-np.maximum(0,5.2-r)**2))*.9,'bronze',1.1,.9),aa(r))
    save(name,c,a)
def orbit(name='hud_orbit',N=256):
    """Заряд в жёлобе: светлый выпуклый обруч, красится в коде"""
    x,y=grid(N,N);X=x-N/2;Y=y-N/2;d=N/2-3-np.hypot(X,Y);t=np.clip((d-18)/18,0,1);g=.62+.38*np.sin(np.pi*t)**.8;g=g+.30*np.exp(-((t-.30)/.12)**2);t2=np.arctan2(Y,X);g=g*(1+.05*np.sin(t2*46+d*.3))
    c=np.clip(np.stack([g,g,g],-1),0,1);A=aa(d-18)*aa(36-d)
    for t in np.radians((45,135,225,315)): u=X*np.cos(t)+Y*np.sin(t);w=-X*np.sin(t)+Y*np.cos(t);A=A*(1-aa(np.minimum(13-abs(w)-.30*np.maximum(0,(N/2-22)-u),u-(N/2-50))+2.))      # накладки лежат поверх заряда
    save(name,c,A)
def bust(name='hud_titan',N=256):
    """Титан в чаше: плечи обрезаны по кругу, рога и пламя выходят за обод"""
    im=np.asarray(Image.open(f'{OUT}/titan.png' if os.path.exists(f'{OUT}/titan.png') else '../UnityProject/Assets/Resources/Icons/titan.png').convert('RGBA').resize((N,N),3)).astype(float)/255;y,x=np.mgrid[0:N,0:N]+.5;d=N*.475-np.hypot(x-N/2,y-N*.47);k=np.clip(d+.5,0,1);k=np.where(y<N*.50,1.,k)
    im=im.copy();im[...,3]*=k;im[...,:3]*=(1-.45*sm(.62*N,.97*N,y))[...,None];Image.fromarray((im*255+.5).astype(np.uint8),'RGBA').save(f'{OUT}/{name}.png')
def spout(name='hud_tail',N=64):
    """Хвостик реплики: клин вниз с бронзовым кантом, верх без канта и ложится на край таблички"""
    x,y=grid(N,N);X=abs(x-N/2);k=(N-5-y)/(N-5.);d=np.minimum((24*k-X)*.93,99.);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);w=6.6;e=np.broadcast_to(rgb(0x0D0B12),c.shape)
    c,a=over(c,a,rgb(0x1F1D30)*np.ones_like(c),aa(d-w+1)*.95);c,a=over(c,a,metal(rope(d,1.2,w,2.),'bronze',1.15,.7),aa(d)*aa(w-d));c,a=over(c,a,e,aa(d)*aa(1.9-d));c,a=over(c,a,e,.95*aa(d-w+.6)*aa(w+.9-d));save(name,c,a)
def bare(name='hud_bare',N=128):
    """Тень под значком без подложки: мягкое тёмное пятно, на снегу и песке значок не сливается с землёй"""
    x,y=grid(N,N);r=np.hypot((x-N/2)/(N*.5),(y-N*.54)/(N*.46));a=.40*np.clip(1-r,0,1)**1.15*(1.6-.6*np.clip(1-r,0,1));save(name,np.broadcast_to(rgb(0x14101F),x.shape+(3,)).copy(),a)
def hud():
    bare()
    forged('hud_dusk','bronze',(0x6A6398,0x1D1B32),crest=17);forged('hud_hot','gold',(0xFFBE55,0xC2500C),crest=19);forged('hud_sky','bronze',(0x62B2FA,0x1A468F),crest=17);forged('hud_alarm','gold',(0xB23A34,0x3E1016),crest=17,alpha=.97);forged('hud_plate','bronze',(0x413E60,0x1F1D30),w=6.6,crest=15,alpha=.95,wide=True);pill();bead();orb();orbit();spout();bust()
    forged('hud_map','bronze',(0,0),w=12.5,crest=25,R=20,cut=12,hole=True)
RAMP['iron']=(0x14131F,0x3A3854,0x6A6790,0x9F9BC6,0xEAE6FF)
def kit():
    """Внутри окон: kit_card — карточка в железной рамке с гвоздиками, kit_rich — дорогая карточка, kit_key — серая кнопка-строка, kit_well — утопленная полоса под числа. Край 42"""
    forged('kit_card','iron',(0x545174,0x35334C),w=8.6,crest=15,R=16,cut=8,wide=True)
    forged('kit_rich','gold',(0x6A55B4,0x2C2250),w=7.4,crest=17,R=16,cut=9,wide=True)
    well('kit_well')
    # плитки дел в окне «Сегодня»: босс, лагеря, меченые звери, заказы, святыни, рубка; дальше подарок, который ждёт
    for i,c in enumerate(((0xA03A48,0x3E1420),(0xA85A30,0x43200F),(0x8C7436,0x382B10),(0x3F74C2,0x162E5C),(0x2A9298,0x0C3A44),(0x4F9140,0x193A18))): forged(f'kit_deed{i}','bronze',c,w=6.6,crest=14,R=16,cut=9,wide=True)
    forged('kit_gift','gold',(0xFFC25E,0xB8480C),w=7.4,crest=17,R=16,cut=9)
def tint(name='kit_tint',N=128,w=6.6,R=16,cut=9):
    """Нутро цветной карточки: серая заливка, которую красит код (Ui.Lux), сверху светлее, у рамы тень. Поверх ложатся узор lace и рама kit_hem. Край 42"""
    x,y=grid(N,N);d=box(x-1.5,y-1.5,N-3,N-3,R,cut);v=np.clip((y-w)/(N-2*w),0,1);g=.96-.56*sm(0,1,v);g=g*(1-.34*np.exp(-np.maximum(0,d-w)/5.)*np.clip(1.3-v,.3,1));save(name,np.stack([g,g,g],-1),aa(d-2.))
def lace(name='lace',W=512,H=192):
    """Узор цветной карточки: свет из левого верхнего угла, косые лучи и мелкая сетка ромбов, которая гаснет к низу. Растягивается целиком"""
    x,y=grid(W,H);u=x/W;v=y/H;g=.34*np.exp(-((u-.10)/.34)**2-((v+.10)/.75)**2);r=(x-y*.62)/W
    for c,w,k in((.24,.045,.085),(.335,.016,.07),(.60,.075,.075),(.74,.022,.06),(.93,.050,.07)): g=g+k*sm(w,w*.72,abs(r-c))*(1-.55*v)
    q=18.;p=abs((x/q)%1-.5)+abs((y/q)%1-.5);net=sm(.045,.0,abs(p-.5))+.9*sm(.16,.10,p);g=g+.062*net*sm(1.15,.1,v)*(.45+.55*sm(.25,1.,u));e=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y));save(name,np.ones(x.shape+(3,)),np.clip(g,0,.6)*sm(0,5,e))
def lux(): tint();lace();forged('kit_hem','bronze',(0,0),w=6.6,crest=15,R=16,cut=9,hole=True)
def key(name,ramp,tone,w=6.4,crest=0,N=128,R=20,cut=9,gloss=.20):
    """Кнопка: выпуклая, свет сверху, снизу темнее, вокруг тонкий кант. Цвет уже внутри"""
    x,y=grid(N,N);d=box(x-1.5,y-1.5,N-3,N-3,R,cut);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);v=np.clip((y-w)/(N-2*w),0,1);W=np.ones_like(c);K=np.zeros_like(c)
    k=sm(0,1,v)[...,None];c,a=over(c,a,rgb(tone[0])*(1-k)+rgb(tone[1])*k,aa(d-w+1))
    c,a=over(c,a,W,gloss*(1-sm(N*.40,N*.50,y))*(1.15-.55*y/(N*.45)).clip(.4,1.15)*sm(w+1.5,w+7,d))                          # блик на верхней половине
    c,a=over(c,a,W,.42*aa(d-w-.3)*aa(w+3.-d)*sm(.26,.02,v));c,a=over(c,a,K,.34*np.exp(-np.maximum(0,d-w)/5.)*aa(d-w+1)*sm(.55,1.,v))   # грань сверху светлая, снизу тень
    H=rope(d,1.2,w,.34*w)+rope(d,w*.60,w-.4,.12*w);e=np.broadcast_to(rgb(0x0D0B12),c.shape);c,a=over(c,a,metal(H,ramp,1.15,.7),aa(d)*aa(w-d));c,a=over(c,a,e,aa(d)*aa(1.9-d));c,a=over(c,a,e,.85*aa(d-w+.6)*aa(w+.8-d))
    if crest:
        X=x-1.5;Y=y-1.5;Q=N-3;u=np.minimum(X,Q-X);z=np.minimum(Y,Q-Y);q=np.where((u<40)&(z<40),np.minimum(d-.2,(crest-(u+z))/1.4142),-9.);h=1.9*sm(0,2.4,q)+.8*np.exp(-((q-3.6)/1.)**2)
        c,a=over(c,a,e,aa(q+1.5)*aa(d));c,a=over(c,a,metal(h,ramp,1.25,.7),aa(q)*aa(d));r=3.3-np.hypot(u-8.8,z-8.8);c,a=over(c,a,e,aa(r+1.2));c,a=over(c,a,metal(np.sqrt(np.maximum(0,3.3**2-np.maximum(0,3.3-r)**2))*.9,'gold',1.),aa(r))
    save(name,c,a)
KEYS=dict(blue=(0x66B0F6,0x2459AC),green=(0x7BDB6C,0x23803A),ember=(0xFFBE50,0xCF5A0C),grey=(0x8986A6,0x4E4B68),red=(0xF56C5E,0xA3222B),gold=(0xFFE288,0xC47F16),violet=(0xB68AF4,0x6434A8),key=(0x636088,0x3C3954))
def keys():
    """kit_цвет — кнопки, kit_ember2 и kit_green2 — главные: золотая рама и гвоздики"""
    for n,t in KEYS.items(): key('kit_'+n,'gold' if n in('green','ember','gold') else 'iron',t,gloss=.10 if n=='key' else .16)
    for n in('green','ember'): key(f'kit_{n}2','gold',KEYS[n],w=8.6,crest=19,gloss=.16)
def well(name,N=128,R=16):
    """Углубление: сверху тень, снизу светлая губа"""
    x,y=grid(N,N);d=box(x-1.5,y-1.5,N-3,N-3,R,6);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);v=y/N
    c,a=over(c,a,rgb(0x6D6990)*np.interp(y,[0,20,N-14,N],[.25,.30,.62,1.])[...,None],aa(d)*.95)          # губа: снизу ловит свет
    e=d-3.2;bg=rgb(0x100E18)*(1-v[...,None])+rgb(0x201E30)*v[...,None];c,a=over(c,a,bg,aa(e))
    y2=y-1.5;s=np.exp(-np.maximum(0,box(x-1.5,y-1.5-7,N-3,N-3,R,6)-3.2)/6.)*aa(e);c,a=over(c,a,np.zeros_like(c),.62*s)
    save(name,c,a)
RAMP['teal']=(0x061A1C,0x0F5258,0x1FA3A6,0x86EDE0,0xF0FFFC);RAMP['off']=(0x0C0B14,0x26253A,0x474560,0x6E6B8C,0xB8B4D0)
def main():
    for n,r,g,i,k in(('off','off',0,(0x2E2C44,0x1A1926),0),('0','steel',0,(0x4F6E94,0x1C2538),0),('1','jade',0,(0x3E8A5C,0x12301F),0),('2','gold',0xFF8A2B,(0xB06A22,0x3A1C0C),1),('3','violet',0xC58AFF,(0x7A4CC8,0x231142),2),('4','rose',0xFFB0A0,(0xB83A40,0x3C0C16),2),('5','teal',0x9CFFF0,(0x1C8C92,0x06282C),3)): cell('cell_'+n,r,g,i,crest=k)
    plate('panel',30,42,3.2,3.0)
    plate('circle',64,63,3.6,4.4)
    window()
    for i,(r,g) in enumerate((('steel',0x8FB4D8),('jade',0x62E08A),('gold',0xFF8A2B),('violet',0xC58AFF),('rose',0xFFB0A0))): tile(f'tile_{i}',r,g,crest=(0,0,1,2,3)[i])
    hud();kit();lux();keys();rule();sheen();medal('medal','bronze',(0x3A3850,0x1A1924));medal('seal','gold',(0x5BD06A,0x1F8A3C),tick=True)
if __name__=='__main__': main()
