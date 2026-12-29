"""Поляны вокруг помоста, где стоит герой: glade0..5 (земля с тропой, камни, трещины) и glade0..5_g (трава, цветы, листья, их качает ветер).
Расстановку крупных вещей читает из Homeland.cs, чтобы тени под ними всегда лежали на своих местах. Запуск: glades.py [номера земель]"""
import os,re,sys,struct
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
import lean
from hewn import noise
OUT=os.environ.get('OUT','out');RAW='models/env/';CS='../UnityProject/Assets/Scripts/Game/Homeland.cs'
V=lambda *a:np.array(a,float);hx=lambda h:np.array([(h>>s&255)/255 for s in(16,8,0)])
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,k:a+(b-a)*np.asarray(k)[...,None]
def n2(x,z,fr,seed): x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float));return noise(np.c_[x.ravel()+40,np.full(x.size,3.3),z.ravel()+40],(fr,)*3,seed).reshape(x.shape)
class Mesh:
    def __init__(s): s.v=[];s.n=[];s.c=[];s.t=[];s.k=0
    def add(s,v,n,c,t): s.v.append(np.asarray(v,float));s.n.append(np.asarray(n,float));s.c.append(np.asarray(c,float));s.t.append(np.asarray(t,int)+s.k);s.k+=len(v)
    def save(s,name):
        v,n,c,t=np.vstack(s.v),np.vstack(s.n),np.vstack(s.c),np.vstack(s.t);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
        w=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);bad=(w*n[t].sum(1)).sum(1)<0;t[bad]=t[bad][:,[0,2,1]];assert len(v)<65500,(name,len(v))
        sc=np.abs(v).max()/32000;b=b'EMS1'+struct.pack('<fIf',float(v[:,1].max()),len(v),sc)+np.round(v/sc).astype('<i2').tobytes()+np.round(n*127).astype('i1').tobytes()+np.clip(np.round(c*255),0,255).astype('u1').tobytes()+struct.pack('<I',t.size)+t.reshape(-1).astype('<u2').tobytes()
        open(f'{OUT}/env/{name}.bytes','wb').write(b);return name,len(v),len(t),len(b)
_M={}
def model(n):
    if n not in _M:
        _,k,P,sc,N,C,S,T,_e=lean.parse(open(f'{RAW}{n}.bytes','rb').read());_M[n]=P*sc,N,C/255.,T
    return _M[n]
def things():
    s=open(CS,encoding='utf-8').read();i=s.index('string[] things');s=s[i:s.index('};',i)];o=[]
    for part in re.findall(r'((?:"[^"]*"\s*\+?\s*)+)',s):
        o.append([(p[0].lstrip('~'),*map(float,p[1:])) for p in (q.split() for q in ''.join(re.findall('"([^"]*)"',part)).split(','))])
    assert len(o)==6,len(o);return o
def turn(yaw):
    a=np.radians(yaw);return np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])   # как Quaternion.Euler(0,yaw,0)
# земля: трава или песок тёмный и светлый, тропа тёмная и светлая, даль; трава: корень и кончик, сколько её; тропа: середина и ширина
LAND=[dict(a=0x4E6130,b=0x7D8E45,p=0x8A6A44,q=0xB8935F,far=0x93934F,g=(0x3C5426,0x8FA848,0xB9B25A),tufts=1150,tall=.24,leaf=(0xD9772B,0xE8A23A,0xB9482A),hill=.34),
 dict(a=0x6E7046,b=0x969062,p=0x9C8D70,q=0xCDBE9C,far=0xA69C7E,g=(0x5C6236,0xB4AC5C,0xD6C27A),tufts=820,tall=.22,leaf=(0xD9772B,0xC98A3A,0xA8542E),hill=.30),
 dict(a=0x9DB4D6,b=0xD6E3F2,p=0x8EA6CB,q=0xBCCDE4,far=0xB4C6E2,g=(0x6D7F92,0xA9BACB,0xD8E4EE),tufts=170,tall=.20,leaf=(),hill=.44),
 dict(a=0xB98F58,b=0xDDB97E,p=0xA98459,q=0xCDA673,far=0xCBA874,g=(0x8A7440,0xCDB468,0xE6D28C),tufts=210,tall=.26,leaf=(),hill=.42),
 dict(a=0x3C2A30,b=0x634348,p=0x54393C,q=0x7E5A56,far=0x7A4038,g=(0x3A2A2C,0x7C4A38,0xB06A3C),tufts=150,tall=.18,leaf=(),hill=.36),
 dict(a=0x3E4A52,b=0x67707A,p=0x5F5A70,q=0x8A84A0,far=0x776E94,g=(0x2C4044,0x5E8478,0x8AB09A),tufts=900,tall=.23,leaf=(0x7A5A48,0x94745A,0x5C4A52),hill=.32)]
RICH=[(.60,1.30),(.58,1.25),(.74,1.35),(.60,1.30),(.74,1.15),(.70,1.25)]
PATH=[lambda z:.15+.95*np.sin((z-1)*.42)-.05*z,lambda z:-.1-.85*np.sin((z-1)*.40)+.04*z,lambda z:.1+.8*np.sin((z-1)*.45),lambda z:-.1-.9*np.sin((z-1)*.38)+.06*z,lambda z:.1+.9*np.sin((z-1)*.40)-.05*z,lambda z:.0-.75*np.sin((z-1)*.42)]
def glade(l):
    L=LAND[l];rng=np.random.default_rng(900+l);solid,soft=Mesh(),Mesh();put=things()[l]
    def path(x,z):
        """0 вне тропы, 1 посередине; у помоста тропа обходит его кругом"""
        x,z=np.asarray(x,float),np.asarray(z,float);w=.50+.13*np.sqrt(np.maximum(z,0))+.20*(n2(x,z,.9,60+l)-.5)
        d=np.abs(x-PATH[l](np.maximum(z,0)));a=(1-st(w*.72,w*1.18,d))*st(1.2,2.2,z);r=np.hypot(x,z)+.55*(n2(x,z,.8,70+l)-.5);return np.maximum(a,1-st(2.15,2.75,r))
    def high(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float);r=np.hypot(x,z);far=st(2.4,7,r)*(1-st(19,23,r));q=(n2(x,z,.34,80+l)-.45)*2*L['hill']+(n2(x,z,1.0,81+l)-.5)*.16
        side=st(1.6,5.5,np.abs(x))*st(3,9,z)*.42;return far*(q*(1-.75*path(x,z))+side-.03*path(x,z))-.035*path(x,z)*st(2.5,3,r)
    # что стоит: подошвы вещей дают тень на земле, а под вещью трава не растёт
    foot=[];near=[]
    for n,x,z,yaw,k in put:
        v,_,_,t=model(n);v=v@turn(yaw).T*k;q=v[(v[:,1]<.22*k)&(v[:,1]>-.3)];q=q if len(q) else v[v[:,1]<v[:,1].min()+.1]
        foot.append(q[:,[0,2]]+[x,z]);near.append((x,z,min(1.6,np.percentile(np.hypot(q[:,0],q[:,2]),92))))
    feet=cKDTree(np.vstack(foot))
    def shade(x,z,w=.26): d,_=feet.query(np.c_[np.ravel(x),np.ravel(z)]);return np.exp(-(d/w)**2).reshape(np.shape(x))
    A,B,P,Q,F=[hx(L[k]) for k in('a','b','p','q','far')]
    def paint(x,z):
        x,z=np.asarray(x,float),np.asarray(z,float);r=np.hypot(x,z);k=np.clip(.62*n2(x,z,.55,11+l)+.38*n2(x,z,1.7,12+l),0,1);c=mix(A,B,st(.30,.70,k));m=path(x,z);e=n2(x,z,3.4,13+l);f=n2(x,z,8.5,14+l)
        t=mix(P,Q,st(.25,.75,.5*n2(x,z,1.3,15+l)+.5*e));c=mix(c,t,st(.30,.62,m+.34*(e-.5)));c=mix(c,np.broadcast_to(F,c.shape),st(7,15,r)*.7)
        c=c*(1+.20*(f-.5)+.16*(e-.5))[...,None]*(1-.22*np.exp(-((m-.42)/.16)**2)*(l!=2))[...,None]
        if l in(2,3):      # ветер: гребни с тёплой спиной и холодной тенью
            u=x*.55+z*1.55+.9*np.sin(x*.8+.6)+1.6*n2(x,z,.6,16+l);w=(u*1.15)%1;lee=(1-st(0,.42,w))*st(0,.05,w);c=c*(1-lee[...,None]*(np.array([.22,.15,.05]) if l==2 else np.array([.17,.24,.24]))*(1-m)[...,None])*(1+.09*st(.6,.95,w)*(1-m))[...,None]
        if l==1: w=(x*.5+z*.9+.7*np.sin(x*.9)+.5*n2(x,z,1.1,17))%1;c=c*(1-.20*(1-st(.02,.14,w))*(1-m)*st(.45,.7,n2(x,z,.5,18)))[...,None]
        c=(c-c.mean(-1,keepdims=True))*RICH[l][1]+c.mean(-1,keepdims=True)      # свет на поляне яркий, поэтому сама земля темнее и гуще цветом
        return np.clip(c,0,1)*RICH[l][0]*(1-.55*shade(x,z))[...,None]*(1-.34*(1-st(1.9,2.7,r)))[...,None]
    # земля: спереди и за спиной героя сетка частая, по бокам и за камерой редкая
    a=np.radians(np.r_[np.linspace(-72,72,150),np.linspace(72,288,40)[1:]]);r=1.15*(24/1.15)**np.linspace(0,1,58);aa,rr=np.meshgrid(a,r);x,z=np.sin(aa)*rr,np.cos(aa)*rr
    y=high(x,z);e=.05;n=np.stack([high(x-e,z)-high(x+e,z),np.full(x.shape,2*e),high(x,z-e)-high(x,z+e)],-1);c=paint(x,z)
    heat=np.zeros(x.shape)
    R_,C_=x.shape;ii,jj=np.meshgrid(np.arange(R_-1),np.arange(C_-1),indexing='ij');q=(ii*C_+jj).ravel();tri=np.vstack([np.c_[q,q+1,q+C_+1],np.c_[q,q+C_+1,q+C_]])
    if l==4:
        # трещины: ломаные от узла к узлу, вокруг них земля накалена
        S=[]
        for i in range(34):
            z_=rng.uniform(2.6,9.5);p=V(float(PATH[l](z_))+rng.choice([-1,1])*rng.uniform(.35,1.1+z_*.32),z_);d=rng.uniform(0,6.28);P_=[p]
            for j in range(int(rng.integers(5,11))): d+=rng.normal()*.62;p=p+V(np.cos(d),np.sin(d)*.75)*rng.uniform(.22,.42);P_.append(p)
            P_=np.array(P_)
            if np.hypot(*P_.T).min()<2.5 or shade(P_[:,0],P_[:,1]).max()>.6: continue
            S.append(P_)
            if len(P_)>6: k=len(P_)//2;g=P_[k]+np.cumsum(np.vstack([[0,0],rng.normal(size=(4,2))*.16+unit2(P_[k+1]-P_[k-1])[::-1]*[.26,-.2]]),0);S.append(g)
        D=np.vstack([np.vstack([a_+(b_-a_)*t for t in np.linspace(0,1,8)]) for s in S for a_,b_ in zip(s[:-1],s[1:])]);dd,_=cKDTree(D).query(np.c_[x.ravel(),z.ravel()]);heat=np.exp(-(dd.reshape(x.shape)/.20)**2);c=mix(c,np.broadcast_to(hx(0xC2441E),c.shape),heat*.62)
        for s in S:
            u=np.arange(len(s));w=(.046+.006*s[:,1])*np.sin(np.pi*np.linspace(.10,.94,len(s)))+.006;t=np.gradient(s,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9;m=np.c_[-t[:,1],t[:,0]]*w[:,None]
            for k,lift,col in((1.0,.012,0xE8501A),(.5,.018,0xFFC24A)):
                e_=np.vstack([s-m*k,s+m*k]);h=high(e_[:,0],e_[:,1])+lift;q_=len(s);solid.add(np.c_[e_[:,0],h,e_[:,1]],np.tile(V(0,1,0),(2*q_,1)),np.tile(np.r_[hx(col),.06],(2*q_,1)),[f for i in range(q_-1) for f in([i,i+1,q_+i+1],[i,q_+i+1,q_+i])])
    solid.add(np.stack([x,y,z],-1).reshape(-1,3),n.reshape(-1,3),np.c_[np.clip(c,0,1).reshape(-1,3),1-.22*heat.reshape(-1)*(heat.reshape(-1)>.12)],tri)
    def set_(name,x,z,yaw,k,to=solid,sway=False,dim=1.,sink=0.):
        v,n,c,t=model(name);M=turn(yaw);v=v@M.T*k;c=c.copy();c[:,:3]*=dim
        if not sway and to is solid: c[:,3]=np.where(c[:,3]<.97,c[:,3],1) if name in('crystal','glowshroom') else 1.
        to.add(v+V(x,float(high(x,z))-sink,z),n@M.T,c,t)
    # тропа вымощена, к горизонту и к краям камни редеют
    zz=1.9;kinds=[n for n in(f'cob{l}_{i}' for i in range(5)) if os.path.exists(f'{RAW}{n}.bytes')];laid=[]
    while zz<11.5 and l not in(2,3):
        for s in(-1,0,1):
            x0=float(PATH[l](zz))+s*(.36+.02*zz)+rng.normal()*.05;z0=zz+rng.normal()*.09+.14*(s==0)
            if np.hypot(x0,z0)<2.30 or rng.random()<.10+.035*zz+.22*(s!=0) or shade(x0,z0)>.75 or any(np.hypot(x0-a_,z0-b_)<.31 for a_,b_ in laid): continue
            laid.append((x0,z0));n_=kinds[int(rng.integers(len(kinds)))];set_(n_,x0,z0,rng.uniform(0,360),rng.uniform(.62,.86),dim=float(rng.uniform(.62,.80)),sink=-.012)
        zz+=.42
    # мелкие камни по обочине
    peb=dict(enumerate(('pebbles','pebbles1','pebbles2','pebbles3','pebbles4','pebbles5')))[l]
    for i in range(16):
        z0=rng.uniform(2.6,9.5);s=rng.choice([-1,1]);x0=float(PATH[l](z0))+s*rng.uniform(.75,2.2)
        if np.hypot(x0,z0)>2.6 and shade(x0,z0)<.5 and os.path.exists(f'{RAW}{peb}.bytes'): set_(peb,x0,z0,rng.uniform(0,360),rng.uniform(.6,1.1))
    # цветы и кусты трав из полевых моделей
    grow={0:(('flowers',.62,7),('flowers1',.62,7),('flowers2',.50,5),('fern',.60,7)),1:(('drygrass',.8,12),('flowers2',.40,5)),2:(),3:(('drygrass',.9,13),),4:(('drybush',.7,4),),5:(('fern',.55,6),('flowers1',.55,6))}[l]
    for n_,k,m_ in grow:
        for i in range(m_):
            for _ in range(30):
                a_,r0=rng.uniform(-1.15,1.15),rng.uniform(2.6,8.2);x0,z0=np.sin(a_)*r0,np.cos(a_)*r0
                if path(x0,z0)<.25 and shade(x0,z0)<.45: set_(n_,x0,z0,rng.uniform(0,360),k*rng.uniform(.8,1.2),soft,True,.92);break
    # трава пучками: корень темнее земли, кончик светлее; дальше от камеры пучки крупнее и проще
    G=[hx(h) for h in L['g']];X=[];made=0;tries=0
    while made<L['tufts'] and tries<60000:
        tries+=1;a_=rng.uniform(-1.32,1.32) if rng.random()<.93 else rng.uniform(1.4,4.9);r0=2.35+8.6*rng.random()**1.55;X.append((np.sin(a_)*r0,np.cos(a_)*r0,r0))
        if len(X)<400: continue
        X=np.array(X);m=path(X[:,0],X[:,1]);thick=n2(X[:,0],X[:,1],.75,30+l)*.6+n2(X[:,0],X[:,1],2.2,31+l)*.4;ok=(m<.30)&(shade(X[:,0],X[:,1],.17)<.62)&(rng.random(len(X))<st(.30,.62,thick)+.10);H=high(X[:,0],X[:,1]);C=paint(X[:,0],X[:,1])
        for (x0,z0,r0),h0,c0 in zip(X[ok],H[ok],C[ok]):
            if made>=L['tufts']: break
            made+=1;hh=L['tall']*rng.uniform(.65,1.25)*(1+.05*r0);tone=rng.random();tip=(G[1]*(1-tone)+G[2]*tone)*(.72 if l!=2 else .80);root=c0*.6+G[0]*.4*.8
            for b_ in range(5):
                q=rng.uniform(0,6.28);p=V(x0,h0-.01,z0)+V(np.cos(q),0,np.sin(q))*rng.uniform(.01,.085);h=hh*rng.uniform(.6,1.15);w=.017*(1+.10*r0)*rng.uniform(.8,1.25);yaw=rng.uniform(-.8,.8);s_=V(np.cos(yaw),0,np.sin(yaw))*w;o=V(np.cos(q),0,np.sin(q))*h*rng.uniform(.15,.62);tc=np.clip(tip*rng.uniform(.88,1.14),0,1);N=V(*(o/h*.35+V(0,1,-.12)))
                if r0<5: m_=p+o*.30+V(0,h*.58,0);soft.add([p-s_,p+s_,m_+s_*.78,m_-s_*.78,p+o+V(0,h,0)],[N]*5,[np.r_[root*.80,1],np.r_[root*.80,1],np.r_[root*.4+tc*.6,.90],np.r_[root*.4+tc*.6,.90],np.r_[tc,.72]],[[0,1,2],[0,2,3],[3,2,4]])
                else: soft.add([p-s_*1.2,p+s_*1.2,p+o+V(0,h,0)],[N]*3,[np.r_[root*.85,1],np.r_[root*.85,1],np.r_[tc,.74]],[[0,1,2]])
        X=[]
    # опавшие листья
    if L['leaf']:
        for i in range(260 if l==0 else 130):
            a_,r0=rng.uniform(-1.3,1.3),2.3+6.5*rng.random()**1.4;x0,z0=np.sin(a_)*r0,np.cos(a_)*r0;y0=float(high(x0,z0))+.018;q=rng.uniform(0,6.28);d=V(np.cos(q),rng.uniform(-.1,.35),np.sin(q))*rng.uniform(.035,.062);s_=V(-np.sin(q),rng.uniform(-.2,.2),np.cos(q))*np.linalg.norm(d)*.62;c_=hx(L['leaf'][int(rng.integers(3))])*rng.uniform(.66,.95);p=V(x0,y0,z0)
            soft.add([p-d,p+s_,p+d*1.15,p-s_],[V(0,1,0)]*4,[np.r_[np.clip(c_*k,0,1),1] for k in(.8,1.,1.1,.92)],[[0,1,2],[0,2,3]])
    return solid.save(f'glade{l}'),soft.save(f'glade{l}_g')
def unit2(d): return d/(np.linalg.norm(d)+1e-9)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);w=[int(a) for a in sys.argv[1:]] or range(6)
    with ProcessPoolExecutor(4) as ex:
        for q in ex.map(glade,w): print(*q)
