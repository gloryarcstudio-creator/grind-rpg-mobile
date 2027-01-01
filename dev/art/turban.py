"""Тюрбан Вихря, как на портрете: широкая луковица из гладких полос ткани. Полосы сходятся под камнем на лбу, расходятся к затылку и перекрывают друг друга, складки бегут вдоль полосы.
Форма задана разрезом луковицы (SHAPE), полоса лежит на ней: место по высоте разреза, ширина, наклон. Цвет и тени складок в вершинах, рисунок ткани добавит skins.py."""
import numpy as np
from hero_defs import *
from scipy.interpolate import PchipInterpolator as Pch
from tailor import web,rgb
import crowns,muffler
SHAPE=((.100,1.764),(.126,1.760),(.146,1.776),(.1565,1.806),(.1555,1.840),(.143,1.876),(.117,1.908),(.078,1.930),(.034,1.940),(.0,1.942))      # разрез: радиус и высота от лба до макушки
P_=np.array(SHAPE)*[.900,1.]+[0,.007];          # уже и чуть выше: лоб и брови открыты, как на портрете (версия 393)
L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))];LEN=L_[-1];U_=L_/LEN;fr,fy=Pch(U_,P_[:,0]),Pch(U_,P_[:,1]);ZK,ZC=1.05,-.012
def at(a,u):
    """точка на луковице и нормаль: a — угол (90° — лоб), u — 0 у лба, 1 на макушке"""
    u=np.clip(u,0,1);r,y=fr(u),fy(u);e=1e-3;dr,dy=(fr(np.clip(u+e,0,1))-fr(np.clip(u-e,0,1))),(fy(np.clip(u+e,0,1))-fy(np.clip(u-e,0,1)));n=np.array([np.cos(a)*dy,-dr*np.ones_like(np.cos(a)),np.sin(a)*dy/ZK]);l=np.linalg.norm(n,axis=0)+1e-9
    return np.stack([np.cos(a)*r,y*np.ones_like(r),np.sin(a)*r*ZK+ZC],-1),(n/l).T if n.ndim>1 else n/l
FRONT=.40                # где на разрезе лежит камень
def strip(H,u0,hw,tilt,off,cols,seed=1,rows=60,th=.0105,pleats=3.,pull=.55,slim=.30,back=0.,drift=.9,way=1,depth=.0078,wide=0.,dive=None):
    """полоса ткани. u0: середина, hw: полуширина (в долях разреза), tilt: насколько левый край выше правого, off: подъём над луковицей, pull: насколько полоса тянется к камню.
    wide: насколько полоса шире слева, чем справа, dive(a): где полоса уходит под соседние.
    Складки те же, что у шарфа (muffler.FOLD): острый гребень, плоский скат, залом. Они ползут поперёк полосы, поэтому идут наискось, а у камня сбегаются"""
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,8);A=np.arange(rows)*2*np.pi/rows;L,D=rgb(cols[0]),rgb(cols[1]);Hi=np.clip(L*1.06+.02,0,1);G=[];C=[]
    n=int(round(pleats+2*drift));P=np.arange(n)[:,None];W=np.clip(1.25-np.abs(P-(n-1)/2-way*drift*np.cos(A+ph[1]*.2)[None])/(pleats/2),0,1)**.8*np.array([rng.uniform(.5,1.5)*np.clip(1+.5*muffler.noise(rng,A,3),.25,2) for _ in range(n)]);W/=W.sum(0);E=np.vstack([np.zeros(rows),np.cumsum(W,0)]);deep=rng.uniform(.75,1.3,n);K=np.array([muffler.kinks(rng,A,8) for _ in range(n)])
    for i,a in enumerate(A):
        g=np.exp(-((np.angle(np.exp(1j*(a-np.pi/2))))/.62)**2);uc=u0+tilt*np.cos(a)+back*max(0,-np.sin(a));uc=uc+(FRONT-uc)*pull*g;w=hw*(1-slim*g)*(1+.07*np.sin(2*a+ph[0]))*(1-wide*np.cos(a));of=off-(dive(a) if dive else 0.);q=[1.];z=[-.9];c=[D*.6]          # сверху вниз: складка заходит на нижнюю
        for p in range(n):
            d=deep[p]*min(1.5,4.2*W[p,i]*(1-.7*W[p,i]))*(1-.35*g)*(1+.35*K[p,i])
            for j,(x,y,l) in enumerate(muffler.FOLD): q.append(1-2*(E[p,i]+(E[p+1,i]-E[p,i])*(x+.05*K[p,i]*(0<j<5))));z.append(d*y);l=np.clip(l+.14*K[p,i]*(j>1),0,1);c.append((D+(L-D)*l) if j!=2 else (D+(L-D)*l)*.4+Hi*.6)
        q+=[-1.];z+=[-.9];c+=[D*.6];q=np.array(q);z=np.array(z);body=np.sqrt(np.maximum(1-np.abs(q)**4,0));h=of+th*body+depth*np.where(z<0,z,z*np.clip(body*1.6,.25,1));p_,N=at(np.full(len(q),a),uc+w*q);G.append(p_+N*h[:,None]);C.append(c)
    G=np.array(G);C=np.array(C);m=G.shape[1];f=[]
    for i in range(rows):
        for j in range(m-1): x,y,u,v=i*m+j,i*m+j+1,((i+1)%rows)*m+j+1,((i+1)%rows)*m+j;f+=[[x,y,u],[x,u,v]]
    v=G.reshape(-1,3);f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (z*(v[f].mean(1)-[0,1.80,ZC])).sum()<0: f=f[:,::-1]
    return muffler.note(H,muffler.crisp(H,v,f,C.reshape(-1,3),'Head'))
def dome(H,u0,cols,seed=5,rows=40,n=12,amp=.0042,off=.004):
    """макушка из синей ткани: складки закручены и сходятся к середине"""
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,4);A=np.arange(rows)*2*np.pi/rows;U=np.linspace(u0,.995,n);L,D=rgb(cols[0]),rgb(cols[1]);G=[];C=[];O=[]
    for a in A:
        k=(U-u0)/(1-u0);rg=np.abs(np.sin(3.5*a+2.6*k+.5*np.sin(2*a+ph[0])))**.6;fade=np.sin(np.clip(k*1.05,0,1)*np.pi)**.5;p,N=at(np.full(n,a),U);p=p+N*(off+amp*(rg-.5)*fade)[:,None];z=np.clip(1-(1-rg)*fade*.9,0,1);G.append(p);C.append([D*(1-z_)+L*z_ for z_ in z]);O.append(V(0,1.84,ZC))
    return web(H,G,C,'Head',O,rows=True,cols=False)
def sash(H,ang,w,off,cols,seed=9,n=26,m=13,half=.118,th=.0075,pleats=2.,side=0.):
    """лента через макушку. Кольца вокруг макушки сверху, с высоты боя, читались мишенью, поэтому цвет идёт полосой"""
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,4);d=np.array([np.sin(ang),np.cos(ang)]);e=np.array([d[1],-d[0]]);q=np.linspace(-1,1,m);us=np.linspace(0,1,400);ru,yu=fr(us),fy(us);k0=np.argmax(ru);L,D=rgb(cols[0]),rgb(cols[1]);G=[];C=[];O=[]
    for t in np.linspace(-half,half,n):
        W=w*(1+.10*np.sin(t*30+ph[0]));xz=d*t+e*(side+W*q[:,None]);r=np.hypot(xz[:,0],xz[:,1]);y=np.interp(-r,-ru[k0:],yu[k0:]);f=pleats*q*np.pi*.5+7*t+ph[1];rg=np.abs(np.sin(f))**.6;b=np.sqrt(np.maximum(1-np.abs(q)**3,0));up=np.clip(1-(r/.15)**2,.15,1)
        h=off+th*b*(1+.35*(rg-.6))-.007*(1-b);rr=np.maximum(r,1e-6);N=np.stack([xz[:,0]/rr*np.sqrt(1-up*up),up,xz[:,1]/rr*np.sqrt(1-up*up)],-1);p=np.stack([xz[:,0],y,xz[:,1]*ZK+ZC],-1)+N*h[:,None];z=np.clip(1-(1-rg**1.3)*.9,0,1)*(.5+.5*b**.7);G.append(p);C.append([D*(1-z_)+L*z_ for z_ in z]);O.append(V(0,1.80,ZC))
    return web(H,G,C,'Head',O,rows=False,cols=False)
def turban(H):
    cr=(0xEEE4D0,0x9A8468);pl=(0xE2D6BE,0x907A5E);bl=(0x3E5AD0,0x1A2674)
    # раскладка полос с портрета: два светлых полотна перекрещены под камнем, синее широкое слева и узкое справа, ещё одна короткая синяя полоса справа ниже, макушка синяя (версия 393)
    right=lambda a:.020*(1-np.clip(1.6*np.cos(a-.20)-.25,0,1))
    o=[strip(H,.150,.150,-.030,.0000,cr,3,pull=.10,slim=.10,pleats=1.9,drift=.8),
       strip(H,.315,.135,.085,.0035,pl,7,pull=.50,way=-1,pleats=2.2),
       strip(H,.335,.032,-.050,.0062,bl,31,pull=.0,slim=0.,pleats=1.2,drift=.2,dive=right),
       strip(H,.490,.088,-.020,.0085,bl,11,pull=.40,pleats=2.0,drift=.5,wide=.52),
       strip(H,.640,.120,-.110,.0075,cr,17,pull=.34,way=-1,pleats=2.2),
       strip(H,.725,.072,.050,.0085,pl,23,pull=.12,slim=.1,pleats=1.7),
       dome(H,.68,bl,amp=.0085,off=.0165)]
    g=crowns.make(H,'turban');g.v=g.v+[0,.006,-.014];return o+[g]
