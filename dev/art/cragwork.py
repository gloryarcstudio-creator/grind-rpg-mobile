"""Роспись Голема карьера по его портрету: колотый камень с трещинами и светлыми рёбрами, лохматый тёмный мох, горящие янтарные глаза, гранёный янтарь. Точки в метрах фигуры, x зеркальный, цвета 0..1.
Где глаза и кристаллы, пишет boulder.golem в models/skin/tufts/golem.npz."""
import numpy as np
from scipy.spatial import cKDTree
def hexc(h): return np.array([(h>>16)&255,(h>>8)&255,h&255])/255.
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*np.asarray(t,float)[:,None]
SUN=np.array([.35,.80,.50])/np.linalg.norm([.35,.80,.50])
def cells(p,n,seed,wob=0.,K=None,f=14.):
    """ячейки: номер ближайшей и расстояние до границы; wob — насколько рвётся граница"""
    g=np.random.default_rng(seed);lo,hi=p.min(0)-.05,p.max(0)+.05;S=g.uniform(lo,hi,(n,3));q=p
    if wob: q=p+wob*np.stack([K.noise(p+i*7.3,f)-.5 for i in range(3)],1)+wob*.35*np.stack([K.noise(p+i*5.1+2,f*3.3)-.5 for i in range(3)],1)
    d,i=cKDTree(S).query(q,k=2,workers=-1);return i[:,0],(d[:,1]-d[:,0])*.5
def stone(p,nn,c0,bulge,K,wet=None):
    """колотый камень: грань к свету тёплая и светлая, в тени холоднее, рёбра сбиты добела, редкие ломаные трещины с освещённой губой, мелкие сколы у рёбер, зерно; wet — точки мха: рядом с ним камень сырой и тёмный, без светлой каймы"""
    m,e3=cells(p,2600,17,.012,K,22.);J=np.random.default_rng(8).normal(size=(2601,3))*.16;q_=nn+J[m];L=q_@SUN/np.maximum(np.linalg.norm(q_,axis=1),.1);v=c0.max(1,keepdims=True);tone=c0/np.maximum(v,.02);tone=tone*[1.,.985,.97];v=.60*np.clip(v,0,1)**.50;gray=tone.mean(1,keepdims=True);tone=gray+(tone-gray)*.82;c=tone*v
    dab=K.fbm(p@np.array([[.82,.57,0],[-.57,.82,0],[0,0,1.]]).T,(6,15,10),3);big=K.fbm(p,5.,3);grain=K.noise(p,190.)-.5
    c=c*(1+.15*dab+.14*big+.10*grain)[:,None]*(.60+.56*sm(-.30,.95,L))[:,None];c=c*mix(np.tile([.94,.98,1.07],(len(p),1)),np.tile([1.05,1.0,.92],(len(p),1)),sm(-.2,.8,L))
    i,e=cells(p,620,11,.040,K);keep=sm(.50,.60,K.noise(p+1,3.1));cut=sm(.0042,.0016,e)*keep;lip=sm(.012,.006,e)*(1-cut)*keep*sm(-.2,.5,L)
    j,e2=cells(p,9000,12,.010,K,30.);r=np.random.default_rng(5).random(9001)[j];by=np.zeros(len(p)) if wet is None else sm(.055,.012,cKDTree(wet).query(p,workers=-1)[0]);rim=(1-by)*sm(.10,.30,bulge+.10*(K.noise(p,60.)-.5));chip=((r<.34)*sm(.08,.24,bulge)+(r>.965))*sm(.001,.003,e2)
    lit=np.clip(c*1.34+np.array([.12,.11,.09]),0,1);c=mix(c,lit,np.clip(.72*rim+.55*lip+.42*chip,0,.95));c=c*(1-.34*by)[:,None]*(1-by[:,None]*[.02,.0,.10]);return np.clip(c*(1-.66*cut)[:,None]*(1-.20*sm(.72,.90,K.noise(p,120.)))[:,None],0,1)
MOSS=[hexc(v) for v in(0x1A260E,0x40561E,0x6E8838,0xAEB864)]
def moss(p,nn,c0,bulge,K):
    """мох: короткие лохмы вниз по склону, у корня почти чёрные, кончики светлые; сверху подушечками"""
    up=sm(.35,.85,nn[:,1]);side=K.noise(p*np.array([1,.26,1]),88.)*.62+K.noise(p*np.array([1,.34,1])+3,170.)*.38;top=K.noise(p,92.)*.55+K.noise(p+2,180.)*.45;h=side*(1-up)+top*up;clump=K.noise(p*np.array([1,.55,1])+5,24.);big=K.fbm(p,5.,2)
    v=np.clip(-.18+.95*(h-.5)*1.5+.26*clump+.12+.20*big+.26*(nn@SUN)+.20*sm(.0,.4,bulge)+.16-.16*up,0,1)*3;v=v[:,None];a,b,c,d=MOSS;return np.where(v<1,a+(b-a)*v,np.where(v<2,b+(c-b)*(v-1),c+(d-c)*(v-2)))
def lava(p,K):
    """жар в щелях: тёмно-красный по краям, жёлтый там, где гуще"""
    t=np.clip(.5+1.5*(K.fbm(p,11.,3)*.6+.5*(K.noise(p+4,38.)-.5)),0,1);return mix(mix(np.tile([.82,.17,.02],(len(p),1)),np.tile([1.,.46,.06],(len(p),1)),sm(.15,.6,t)),np.tile([1.,.84,.36],(len(p),1)),sm(.62,.95,t))
AMBER=[hexc(v) for v in(0x6A1602,0xC84004,0xF4700C,0xFFC878)]
def amber(p,nn,bulge,rel,z):
    import frostwork;return frostwork.boss(p,nn,bulge,rel,dict(a=z['a'],b=z['b'],r=z['r']),AMBER,.30)
def eyes(p,z):
    """глаз: в середине почти белый жар, дальше янтарь, по краю тёмная медь; узкий зрачок-щёлка едва виден"""
    c=z['eye'];R=z['rad'];x=np.abs(p[:,0]+c[3])-c[0];y=p[:,1]-c[1];r=np.hypot(x/R[0],y/R[1]);g=np.hypot((x+.15*R[0])/R[0],(y-.10*R[1])/R[1]);a=np.arctan2(y/R[1],x/R[0]);ray=.5+.5*np.sin(a*23+3*np.sin(a*7));k=np.clip(r+.10*(ray-.5)*sm(.2,.5,r),0,1.2)
    o=np.tile(hexc(0xFFF4B4),(len(p),1));o=mix(o,np.tile(hexc(0xFFC030),(len(p),1)),sm(.16,.52,g));o=mix(o,np.tile(hexc(0xF07808),(len(p),1)),sm(.46,.76,k));o=mix(o,np.tile(hexc(0x8C2C04),(len(p),1)),sm(.74,.95,k));return mix(o,np.tile(hexc(0x2A0C04),(len(p),1)),sm(.88,1.0,k))
