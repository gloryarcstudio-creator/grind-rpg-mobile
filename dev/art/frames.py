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
def trim(name='trim',N=128):
    """Золотая кайма главной кнопки. Лежит на кнопке ровно по её форме: сама кнопка краской, кайма картинкой. Край 42, как у кнопки"""
    x,y=grid(N,N);d=box(x,y,N,N,30);c=np.zeros(x.shape+(3,));a=np.zeros(x.shape);A,B=2.6,11.2
    sh=np.exp(-np.maximum(0,d-B)/3.4);c,a=over(c,a,np.zeros_like(c),.46*sh*aa(d-B+1)*np.clip(1.3-y/N,.25,1))                 # тень каймы на кнопку
    H=rope(d,A,B,3.0)+rope(d,7.2,B-.6,1.1);c,a=over(c,a,metal(H,'gold',1.15,.75),aa(d-A)*aa(B-d));ed=np.broadcast_to(rgb(0x2A1206),c.shape);c,a=over(c,a,ed,aa(d)*aa(A+.4-d));c,a=over(c,a,ed,.85*aa(d-B+.7)*aa(B+.9-d))
    X=np.minimum(x,N-x);Y=np.minimum(y,N-y);r=5.4-np.hypot(X-14.6,Y-14.6)                                                         # заклёпка в каждом углу
    c,a=over(c,a,ed,aa(r+1.6));c,a=over(c,a,metal(np.sqrt(np.maximum(0,5.4**2-np.maximum(0,5.4-r)**2))*.9,'gold',1.,.8),aa(r));save(name,c,a)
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
def hud():
    forged('hud_dusk','bronze',(0x6A6398,0x1D1B32),crest=17);forged('hud_hot','gold',(0xFFBE55,0xC2500C),crest=19);forged('hud_sky','bronze',(0x62B2FA,0x1A468F),crest=17);forged('hud_alarm','gold',(0xB23A34,0x3E1016),crest=17,alpha=.97);forged('hud_plate','bronze',(0x413E60,0x1F1D30),w=6.6,crest=15,alpha=.95,wide=True);pill();bead()
    forged('hud_map','bronze',(0,0),w=12.5,crest=25,R=20,cut=12,hole=True)
RAMP['teal']=(0x061A1C,0x0F5258,0x1FA3A6,0x86EDE0,0xF0FFFC);RAMP['off']=(0x0C0B14,0x26253A,0x474560,0x6E6B8C,0xB8B4D0)
def main():
    for n,r,g,i,k in(('off','off',0,(0x2E2C44,0x1A1926),0),('0','steel',0,(0x4F6E94,0x1C2538),0),('1','jade',0,(0x3E8A5C,0x12301F),0),('2','gold',0xFF8A2B,(0xB06A22,0x3A1C0C),1),('3','violet',0xC58AFF,(0x7A4CC8,0x231142),2),('4','rose',0xFFB0A0,(0xB83A40,0x3C0C16),2),('5','teal',0x9CFFF0,(0x1C8C92,0x06282C),3)): cell('cell_'+n,r,g,i,crest=k)
    plate('panel',30,42,3.2,3.0)
    plate('button',30,42,3.4,3.2,gloss=.55,foot=.42)
    plate('circle',64,63,3.6,4.4)
    window()
    for i,(r,g) in enumerate((('steel',0x8FB4D8),('jade',0x62E08A),('gold',0xFF8A2B),('violet',0xC58AFF),('rose',0xFFB0A0))): tile(f'tile_{i}',r,g,crest=(0,0,1,2,3)[i])
    hud();rule();trim();sheen();medal('medal','bronze',(0x3A3850,0x1A1924));medal('seal','gold',(0x5BD06A,0x1F8A3C),tick=True)
if __name__=='__main__': main()
