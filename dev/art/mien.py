"""Лица людей: череп, глаза с веками, брови, нос, губы и рот. Веки и нижняя челюсть висят на своих костях Lids и Mouth, их двигает игра."""
from sculpt import *
import muffler
FINE=(lambda c:(c[:,2]>.050)&(np.abs(c[:,0])<.074)&(c[:,1]>1.575)&(c[:,1]<1.770),lambda c:(c[:,2]>.094)&(np.abs(c[:,0])<.026)&(c[:,1]>1.636)&(c[:,1]<1.700),lambda c:(c[:,2]>.100)&(np.abs(c[:,0])<.020)&(c[:,1]>1.638)&(c[:,1]<1.668))      # где сетка гуще: лицо, нос, кончик носа
FACE=['Lids','Mouth'];FACEPAR={'Lids':'Head','Mouth':'Head'}
EYE=V(.0415,1.697,.0800);BALL=.0276;MOUTH=1.6185      # центр глаза, его радиус, высота линии рта
FACEPOS={'Lids':(0,EYE[1],EYE[2]),'Mouth':(0,1.668,.012)}
mix=lambda a,b,k:a+(b-a)*k
bump=lambda p,c,r:np.exp(-(((p-np.array(c))/np.array(r))**2).sum(-1))
def soft(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def chin(p):
    """какая доля точки ходит вместе с нижней челюстью"""
    return soft(MOUTH+.0005,MOUTH-.016,p[:,1])*soft(.012,.060,p[:,2])*soft(1.45,1.56,p[:,1])      # кончик длинной бороды остаётся висеть
def hang(r,m):
    """борода и подбородок ходят за челюстью: часть веса головы уходит на кость рта"""
    h=r.i('Head');k=chin(m.v)*m.w[:,h];m.w[:,r.i('Mouth')]+=k;m.w[:,h]-=k;return m
def skull_(r,sk,f):
    jw=f['jaw'];cw=f['chin'];ch=f['cheek'];ns=f['nose'];old=f['old'];B='Head';e=EYE;z=f['fat'];lg=f['long'];wd=f['wide'];br=f['bridge']
    p=[ell((0,1.735,-.004),(.0955,.0915,.1075),sk,B),ell((0,1.668-.004*lg,.028),(.079*jw*wd+.006*z,.080,.0725),sk,B,k=.045),ell((0,1.612-.010*lg,.044),(.057*jw+.014*z,.040+.002*z,.053+.002*z),sk,B,k=.036),ell((0,1.5835-.014*lg,.0785),(.023*cw,.0185,.0245),sk,B,k=.024),ell((0,MOUTH+.002,.080),(.032,.021,.0215),sk,B,k=.022)]
    for s in(-1,1):
        p+=[ell((s*(.051+.004*z)*wd,1.662+f['bone'],.070),(.026,.021+.004*z,.026*ch),sk,B,k=.020),ell((s*.036,1.7245,.0890),(.029,.0110,.0180*f['ridge']),sk,B,E(0,s*14,s*(3+f['tilt']*.4)),k=.022)]
        p.append(ell((s*e[0],e[1]+.0020,e[2]+.0305),(.0290,.0200,.0225),sk,B,k=.010,sub=True))
    if f['full']:      # щека полная: провал между скулой и челюстью заполнен, лицо не выглядит измождённым
        for s in(-1,1): p.append(ell((s*(.0400+.0015*z)*wd,1.6430-.004*lg,.0650),(.0245,.0260,.0270)*np.array([f['full']]*3),sk,B,E(0,0,s*-24),k=.026))
    p+=[cone((0,1.712,.098),(0,1.664,.1130+.006*ns),.0088*br,.0105*ns*br,sk,B,k=.014),ell((0,1.6575+f['tip'],.1150+.0065*ns),(.0125*ns*br,.0102*ns,.0130),sk,B,k=.008)]
    for s in(-1,1): p+=[ell((s*.0112*ns*br,1.6530+f['tip']*.6,.1100+.003*ns),(.0070*br,.0060,.0092),sk,B,k=.0070)]
    if not f['low_']:      # ноздри: неглубокие ямки снизу
        for s in(-1,1): p.append(ell((s*.0072*ns*br,1.6530+f['tip']*.8-.0072*ns,.1125+.0050*ns),(.0036*ns*br,.0030,.0052),sk,B,E(0,0,s*24),k=.0028,sub=True))
    if f['neck']: p.append(cone((0,1.590,-.010),(0,1.440,-.012),.051*f['neck'],.056*f['neck'],sk,'Neck','Chest',k=.022))
    return p
def ears_(r,sk,f):
    o=[]
    for s in(-1,1):
        q=E(-s*26,0,-s*9);c=V(s*.0985,1.690,-.004);m=sculpt(r,[ell(c,(.0095,.0300,.0190),sk,'Head',q,k=.006),ell(c+V(s*-.002,-.020,.004),(.0085,.0110,.0100),sk,'Head',q,k=.008),ell(c+q.apply([s*.0095,.004,.002]),(.0068,.0195,.0112),sk,'Head',q,k=.004,sub=True)],.0055,110,crease=60,jit=0.)
        d=np.abs((m.v-c)@q.apply([1,0,0]));ins=bump(q.inv().apply(m.v-c-q.apply([s*.004,.004,.002])),(0,0,0),(.007,.015,.009));C=mix(np.clip(hexc(sk)*[1.0,.90,.86],0,1),hexc(sk)*[.80,.52,.46],ins[:,None]);m.cc=C[m.f];m.fc=m.cc.mean(1);o.append(m)
    return o
def paint_(sk,f,p):
    """цвет кожи: румянец, тени у глаз и под носом, щетина"""
    c=np.tile(hexc(sk),(len(p),1));a=np.abs(p)*[1,0,0]+p*[0,1,1];red=c*[1.02,.74,.68];dark=c*[.74,.62,.60];lit=np.clip(c*1.07,0,1)
    def put(to,k): nonlocal c;c=mix(c,to,np.clip(k,0,1)[:,None])
    put(lit,.55*bump(a,(.0,1.755,.10),(.05,.03,.05))+.6*bump(a,(.0,1.685,.115),(.010,.022,.02)))
    put(red,f['blush']*(1.0*bump(a,(.056,1.656,.09),(.020,.015,.05))+.65*bump(a,(0,1.655,.13),(.013,.010,.012))+.6*bump(a,(.108,1.69,0),(.012,.04,.03))))
    put(dark,(f['sock']+.3*f['old'])*bump(a,(.040,1.700,.095),(.030,.017,.022))+.30*bump(a,(0,1.640,.108),(.014,.007,.014))+.35*bump(a,(0,1.565,.03),(.06,.022,.05)))
    if f['stub']:
        k=soft(1.672,1.640,p[:,1]+.35*np.maximum(0,.05-np.abs(p[:,0])))*soft(1.545,1.580,p[:,1])*soft(-.02,.03,p[:,2])*(1-.7*bump(a,(0,MOUTH,.10),(.022,.011,.03)));put(c*.55+hexc(f['stubc'])*.45,k*f['stub'])
    return c
class Skin:
    """кожа, на которую ложатся губы и брови: точка поверхности прямо перед лицом"""
    def __init__(s,m): s.t=trimesh.Trimesh(m.v,m.f,process=False);s.I=trimesh.ray.ray_pyembree.RayMeshIntersector(s.t)
    def at(s,x,y,up=0.):
        o=V(x,y,.4);h=s.I.intersects_first([o],[[0,0,-1.]])[0]
        if h<0: return V(x,y,.09),V(0,0,1)
        n=s.t.face_normals[h];a=s.t.triangles[h][0];z=a[2]-(n[0]*(x-a[0])+n[1]*(y-a[1]))/max(n[2],.15);return V(x,y,z),n
def sheet(r,P,C,w,crease=60,em=0.,flip=False):
    """полотно по сетке точек [ряд][столбец]: свои цвета в каждой точке, w — веса строк или функция"""
    P=np.asarray(P,float);R_,K=P.shape[:2];v=P.reshape(-1,3);C=np.broadcast_to(np.asarray(C,float),P.shape).reshape(-1,3);f=[]
    for i in range(R_-1):
        for j in range(K-1): a=i*K+j;f+=[[a,a+1,a+K+1],[a,a+K+1,a+K]]
    f=np.array(f)
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);k=np.linalg.norm(n,axis=1)>1e-10;f=f[k];n=n[k]
    if n[:,2].sum()<0: f=f[:,::-1]
    return M(v,f,C[f].mean(1),np.asarray(w,float).reshape(len(v),-1),np.full(len(f),float(em)),crease,None,C[f])
def weigh(r,n,k,bone='Mouth'):
    """доли между головой и костью лица"""
    w=np.zeros((n,len(r.names)));k=np.broadcast_to(k,n);w[:,r.i(bone)]=k;w[:,r.i('Head')]=1-k;return w
def ball(s,a,f,R_): a=np.radians(a);f=np.radians(f);return EYE*[s,1,1]+R_*np.stack([np.sin(a),np.cos(a)*np.sin(f),np.cos(a)*np.cos(f)],-1)
def eye_(r,s,sk,f,col,lash,low=False):
    """один глаз: белок, радужка, зрачок, блик, верхнее веко на кости, нижнее на месте, ресницы. s — сторона"""
    on_=0. if f.get('blind')==s else 1.          # под повязкой веко не двигается: иначе оно протыкало ткань при моргании
    o=[];k=f['eyes'];R_=BALL;top=f['lid']*k;bot=f['low']*k;t=f['tilt'];N=5 if low else 11;A=np.linspace(-72,72,N);sl=f['slant'];z=np.zeros
    up=lambda a:top+a*s*sl*.10-t*.10*(-a*s)/7.2          # злой прищур опускает веко у переносицы
    dn=lambda a:-bot+a*s*sl*.10
    F=np.array([-62,-20,22,62.]) if low else np.array([-62,-34,-10,14,38,62.]);w=np.array([.97,.96,.94]);G,Q=np.meshgrid(A,F);sh=(1-.42*soft(top-26,top+4,Q)-.16*soft(38,70,np.abs(G)))[...,None]
    Rg=R_*(1-.085*np.clip((np.abs(G)-30)/42,0,1)**2-.05*np.clip((-Q-28)/34,0,1))          # белок у края и внизу утоплен: раньше протыкал нижнее веко
    o.append(sheet(r,ball(s,G,Q,Rg[...,None]),w*sh,weigh(r,G.size,0)))
    d=np.radians([-1.2*s,-1.0]);n=8 if low else 18;ir=f["rad"];c=hexc(col);th=np.arange(n+1)*2*np.pi/n
    def cap(rs,cols,R2,at=(0.,0.),em=0.,n_=None):
        q=np.arange((n_ or n)+1)*2*np.pi/(n_ or n);P=np.array([[ball(s,at[0]+x*np.cos(u),at[1]+x*np.sin(u),R2) for u in q] for x in rs]);y=np.array([[np.sin(u) for u in q] for x in rs]);C=np.array([[np.clip(hexc(cc) if np.ndim(cc)==0 else cc,0,1)*(1-(.30*max(0,v) if not em else 0)+(.22*max(0,-v) if not em else 0)) for v in yy] for cc,yy in zip(cols,y)]);o.append(sheet(r,P,np.clip(C,0,1),weigh(r,P.shape[0]*P.shape[1],0),em=em))
    look=(-1.5*s,-1.5);pu=f.get('pupil',.36);cap([.01,ir*.48,ir*.82,ir],[c*1.18+.07,c*1.18+.07,c*.94,c*.36],R_*1.010,look);cap([.01,ir*pu],[0x0B090C]*2,R_*1.020,look,n_=6 if low else 14)          # зрачок на портретах маленький: большой делает взгляд кукольным
    cap([.01,ir*.15],[0xFFFFFF]*2,R_*1.034,(look[0]+ir*.30,look[1]+ir*.36),1.,5 if low else 10)
    # веки
    L=skinned(sk,f,.80);S=[0,12,30,52,95] if not low else [0,24,52,95];P=np.array([[ball(s,a,up(a)+q,R_*(1.105-.0011*max(0,q-30)-.055*(abs(a)/72)**5)) for a in A] for q in S]);m=sheet(r,P,np.array([[L*(.86 if q==0 else 1.) for a in A] for q in S]),weigh(r,P.shape[0]*P.shape[1],on_,'Lids'));z_=np.radians(top+bot+.5*abs(t)+2.);c_,s_=np.cos(z_),np.sin(z_);dw=lambda k:np.c_[k[:,0],k[:,1]*c_-k[:,2]*s_,k[:,1]*s_+k[:,2]*c_];upw=lambda k:np.c_[k[:,0],k[:,1]*c_+k[:,2]*s_,-k[:,1]*s_+k[:,2]*c_]
    k=m.v-EYE*[s,1,1];k/=np.linalg.norm(k,axis=1)[:,None];k=dw(k)*[.50,.45,1]+[0,.12,.40];k=upw(k/np.linalg.norm(k,axis=1)[:,None]);m.nn=k[m.f];o.append(m)      # свет на закрытом веке как на лбу и щеке: пологое, не шарик (считается для опущенного века и поворачивается обратно)
    S=[0,.12,.5,1.];P=np.array([[ball(s,a,dn(a)+(-76-dn(a))*q,R_*(1.078-.075*q*q-.050*(abs(a)/72)**4)) for a in A] for q in S]);m=sheet(r,P,np.array([[np.clip(hexc(sk)*(1.05 if q==0 else 1.),0,1) for a in A] for q in S]),weigh(r,P.shape[0]*P.shape[1],0))
    k=m.v-EYE*[s,1,1];k/=np.linalg.norm(k,axis=1)[:,None];k=k*[.45,.10,1]+[0,.10,.35];m.nn=(k/np.linalg.norm(k,axis=1)[:,None])[m.f];o.append(muffler.fair(r,m))      # свет на нижнем веке как на щеке, без мешков под глазами
    lw=f['lash'];wing=f['wing'];tk=lambda a:lw*(.35+.65*np.cos(np.radians(a*1.15)))*(1+.5*(a*s>20)*(wing>0))
    P=np.array([[ball(s,a,up(a)+q*tk(a)-1.5,R_*h) for a in A] for q,h in((0,1.115),(.45,1.17),(1,1.125))])
    if wing>0:      # стрелка у внешнего угла: ресницы выходят за глаз вбок и вверх
        k=-1 if s>0 else 0;e=P[1,k]+V(s*.0040,.0060,.0010)*min(1.5,wing);P[:,k]=[e-[0,.0002,0],e,e+[0,.0002,0]]
    o.append(sheet(r,P,hexc(lash),weigh(r,P.shape[0]*P.shape[1],on_,'Lids'),30))
    # нижние ресницы рисует skins: сеткой их конец торчал из щеки чёрточкой (версия 390)
    return o
def skinned(sk,f,k=1.): return np.clip(hexc(sk)*mix(np.array([.80,.66,.62]),np.ones(3),k),0,1)
def brow_(r,S,s,f,col,low=False):
    """бровь: у переносицы гуще, к виску сходит на нет"""
    n=4 if low else 15;U=np.linspace(0,1,n);th=f['brow'];t=f['tilt'];ar=f['arch'];P=[];c=hexc(col);C=[]
    for q,h,l in((-.5,.0006,.72),(.05,.0052*min(1.3,th+.2),1.0),(.5,.0008,.86)):
        row=[];cr=[]
        for u in U: x=.0145+.0530*u;y=1.7245+f['browy']+ar*.0075*np.sin(np.pi*min(1,u*1.05))**1.2-.0045*u**3+np.tan(np.radians(t))*(u-.35)*.050+q*.0125*th*(1-.72*u**1.6)*(.72+.5*u if u<.25 else 1.);p,nn=S.at(s*x,y);row.append(p+nn*(h+.0014));cr.append(np.clip(c*l*(1.12-.2*u),0,1))
        P.append(row);C.append(cr)
    return sheet(r,P,C,weigh(r,3*n,0),26)
def mouth_(r,S,sk,f,lip,low=False):
    """губы, а за ними полость и верхние зубы: видны, когда челюсть опущена"""
    W=f['mouth']*.0265;N=5 if low else 15;U=np.linspace(-1,1,N);sm=f['smile'];y0=lambda u:MOUTH+sm*.0060*(u*u-.35)+f['smirk']*.0035*u;full=f['lips'];c=hexc(lip);o=[]
    end=lambda u:np.sqrt(np.clip(1-u*u,0,1));bow=lambda u:1-.28*np.exp(-(u/.20)**2)
    def row(fy,h,dark=1.):
        P=[];
        for u in U: p,nn=S.at(u*W,fy(u));P.append(p+nn*(h(u) if callable(h) else h))
        return P
    up=[row(lambda u:y0(u),lambda u:.0022+.0014*end(u)),row(lambda u:y0(u)+.0040*full*end(u)*bow(u),lambda u:.0010+.0038*full*end(u)),row(lambda u:y0(u)+.0088*full*end(u)*bow(u),.0006)]
    C=np.array([[c*.62]*N,[c*.92]*N,[c*.98]*N]);o.append(sheet(r,up,C,weigh(r,3*N,0),70))
    dn=[row(lambda u:y0(u),lambda u:.0022+.0014*end(u)),row(lambda u:y0(u)-.0050*full*end(u),lambda u:.0010+.0050*full*end(u)),row(lambda u:y0(u)-.0108*full*end(u),.0006)]
    C=np.array([[c*.66]*N,[np.clip(c*1.14,0,1)]*N,[c*.96]*N]);drop=np.tile(.12+.88*end(U)**.8,3);o.append(sheet(r,dn,C,weigh(r,3*N,drop),70))
    d0=row(lambda u:y0(u)+.0008,.0016);d1=row(lambda u:y0(u)-.0008,.0016);o.append(sheet(r,[d0,d1],np.array([[hexc(0x2A0E12)]*N,[hexc(0x7A2A30)]*N]),np.vstack([weigh(r,N,0),weigh(r,N,(.12+.88*end(U)**.8))]),60))
    if not low: K=slice(1,N-1);t0=row(lambda u:y0(u)+.0010,.0018)[K];t1=row(lambda u:y0(u)-.0062*end(u)**.7+.0006,.0012)[K];o.append(sheet(r,[t0,t1],hexc(0xF4EEE2),weigh(r,2*len(t0),0),60))
    return o
def crease_(r,S,p,w,col,lift=.0008):
    """морщина или шрам: тонкая полоска по коже"""
    p=np.array(p,float);d=np.gradient(p,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None];n=np.c_[-d[:,1],d[:,0]];t=np.sin(np.linspace(.12,np.pi-.12,len(p)))*w;rows=[]
    for q in(-1,1): rows.append([(lambda a:a[0]+a[1]*lift)(S.at(*(p[i]+n[i]*t[i]*q))) for i in range(len(p))])
    return sheet(r,rows,col,weigh(r,2*len(p),np.tile(chin(np.c_[p,np.full(len(p),.09)]),2)),80)
BASE=dict(jaw=1.,chin=1.,cheek=1.,nose=1.,tip=0.,ridge=1.,fat=0.,old=0.,tilt=4.,arch=.6,brow=1.,browy=0.,eyes=1.,lid=23.,low=22.,rad=31.,slant=1.,lash=4.2,wing=0.,mouth=1.,smile=.35,smirk=0.,lips=.62,blush=.45,stub=0.,stubc=0x2A2024,ears=1,neck=1.,frec=0,scars=(),lashc=0x1C1418,lip=None,tris=1150,low_=False,sock=.55,long=0.,wide=1.,bridge=1.,bone=0.,paint=(),smooth=.003,full=0.)
WARMTH=.27      # доля своего света у кожи: тени на лице тёплые, а не серые
FEM=dict(jaw=.97,chin=.92,cheek=1.02,fat=.55,nose=.80,tip=.0015,ridge=.72,tilt=1.,arch=1.05,brow=.62,browy=.0015,eyes=1.13,rad=32.,lid=25.,slant=2.2,lash=5.4,wing=1.,mouth=.90,smile=.75,lips=.92,blush=.75,neck=.90,sock=.26,tris=1700)
def soft_nose(m):
    """свет под носом как на щеке: снизу он не проваливается в тёмный треугольник"""
    q=m.v[m.f];k=(bump(q.reshape(-1,3),(0,1.6495,.116),(.020,.0075,.022))+.8*bump(q.reshape(-1,3),(0,1.636,.106),(.014,.008,.02))).reshape(len(q),3,1);n=m.nn+np.clip(k,0,1)*V(0,.30,1.05);m.nn=n/np.linalg.norm(n,axis=2,keepdims=True)
def visage(r,sk,hair=0x2A2024,iris=0x4A3426,**k):
    """лицо целиком. fem=1 — женские черты, остальное из BASE"""
    f=dict(BASE);fem=k.pop('fem',0)
    if fem: f.update(FEM)
    f.update(k);low=f['low_'];lip=f['lip'];h=hexc(sk);lip=lip if lip is not None else sum(int(255*x)<<s for x,s in zip(np.clip(h*([.92,.56,.54] if fem else [.90,.66,.61]),0,1),(16,8,0)))
    m=sculpt(r,skull_(r,sk,f),.0080 if low else .0064,480 if low else f['tris'],crease=58,jit=0.,tau=.02,smooth=0. if low else f['smooth'],fine=() if low else FINE);soft_nose(m) if not low else None;c=paint_(sk,f,m.v);m.cc=c[m.f];m.fc=m.cc.mean(1);m=hang(r,m);S=Skin(m);o=[m]+(ears_(r,sk,f) if f['ears'] else [])
    for s in(-1,1): o+=eye_(r,s,sk,f,iris,f["lashc"],low);o.append(brow_(r,S,s,f,hair,low))
    o+=mouth_(r,S,sk,f,lip,low);dk=h*[.70,.56,.52]
    if f['old']>.3 and not low:
        for s in(-1,1): o.append(crease_(r,S,[(s*x,y) for x,y in((.0165,1.655),(.026,1.643),(.0325,1.629),(.034,1.616))],.0011+.0008*f['old'],mix(h,dk,.75)))
        for i in range(2 if f['old']>.6 else 0): o.append(crease_(r,S,[(x,1.748+.011*i+.002*np.cos(x*60)) for x in np.linspace(-.036,.036,6)],.0011,mix(h,dk,.55)))
    if f['frec'] and not low:
        g=np.random.default_rng(7)
        for i in range(f['frec']): s=1 if i%2 else -1;x=s*g.uniform(.016,.062);y=1.664+g.normal()*.008;o.append(crease_(r,S,[(x-.0014,y),(x,y+.0002),(x+.0014,y)],.0015,mix(h,h*[.78,.55,.42],.8),.0007))
    for pts,w,cc in f['paint']:      # раскраска: полосы на обеих щеках
        q=np.array(pts,float);u=np.linspace(0,len(q)-1,9);x_,y_=np.interp(u,range(len(q)),q[:,0]),np.interp(u,range(len(q)),q[:,1])
        for s in(-1,1): o.append(crease_(r,S,list(zip(s*x_,y_)),w,hexc(cc),.0016))
    for pts,w,cc in f['scars']: o.append(crease_(r,S,pts,w,hexc(cc),.0012))
    m=M.join(o);m.em=np.maximum(m.em,WARMTH);return m
