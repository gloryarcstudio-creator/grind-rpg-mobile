"""Дали за хозяевами земель: семь широких картин, которые стоят у горизонта, когда камера опускается к земле (Vista.cs).
Горы, дюны и вулкан это настоящий рельеф с оврагами, замок, пирамиды и уступы карьера собраны из блоков, деревья взяты из игры.
Всё снимается far.js с мягким светом, потом здесь ложится дымка и вырезается небо.
  py/bin/python far.py build ПАПКА [0 1 …]   собрать рельеф
  node far.js ПАПКА 0 1 …                    снять (половинный размер для проб: SMALL=1 при сборке)
  py/bin/python far.py sky                    облака, дым и луна, sky.png
  py/bin/python far.py paint ПАПКА [0 1 …]   положить дымку и записать Resources/Far/farN.png
Картина 28 на 7 метров стены: x от -14 до 14, y от -1.2 до 5.8, ноль это горизонт. Земля N это та, что лежит ВПЕРЕДИ хозяина N."""
import sys,os,struct,json,numpy as np
from PIL import Image
OUT=os.environ.get('FAR','../UnityProject/Assets/Resources/Far')
D=60.;LOW,TOP=-1.2,5.8
def hexc(h): return np.array([(h>>16)&255,(h>>8)&255,h&255])/255.
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t)[...,None];return a*(1-t)+b*t
# ---------- шум ----------
def h2(i,j,s): n=(i.astype(np.int64)*374761393+j.astype(np.int64)*668265263+s*1274126177)&0xffffffff;n=((n^(n>>13))*1274126177)&0xffffffff;return ((n^(n>>16))&0xffff)/65535.
def noise(x,y,s=0):
    i,j=np.floor(x),np.floor(y);u,v=x-i,y-j;i,j=i.astype(int),j.astype(int);o=0
    U,V=u*u*u*(u*(u*6-15)+10),v*v*v*(v*(v*6-15)+10)
    for a in(0,1):
        for b in(0,1):
            t=h2(i+a,j+b,s)*2*np.pi;o=o+(np.cos(t)*(u-a)+np.sin(t)*(v-b))*(U if a else 1-U)*(V if b else 1-V)
    return o*1.5
def fbm(x,y,s=0,n=5,g=.5,l=2.03): return sum(noise(x*l**k+k*17.3,y*l**k-k*9.1,s+k)*g**k for k in range(n))
def ridged(x,y,s=0,n=6,g=.52,l=2.05):
    o=0;w=1.;t=0
    for k in range(n): r=(1-np.abs(noise(x*l**k+k*11.7,y*l**k+k*5.3,s+k)))**2*w;w=np.clip(r*1.6,0,1);o=o+r*g**k;t+=g**k
    return o/t
# ---------- сцена ----------
def stony(c):
    """где на модели голый камень: листья и малиновые цветы трещин не получают"""
    r,g,b=c.T;return np.where((g>r*1.02)|(g<r*.36)&(b>r*.5),0.,1.)
class Scene:
    def __init__(s,eye,seed): s.eye=eye;s.T=[];s.C=[];s.N=[];s.K=[];s.dirt=1.;s.rng=np.random.default_rng(seed);s.H=None
    def at(s,sx,z): return sx*(D-z)/D
    def high(s,sy,z): return s.eye+sy*(D-z)/D
    def tris(s,P,C,em=0.,N=None,rock=0.):
        """P n×3×3, C n×3 или n×3×3. N это свет по вершинам, без него грани плоские; rock: сколько на поверхности слоёв и трещин камня, их кладёт far.html"""
        P=np.asarray(P,float);C=np.asarray(C,float)
        if C.ndim==1: C=np.broadcast_to(C,(len(P),3))
        if C.ndim==2: C=np.repeat(C[:,None],3,1)
        e=np.broadcast_to(np.asarray(em,float).reshape(-1,1,1) if np.ndim(em)<2 else np.asarray(em)[...,None],(len(P),3,1));s.T.append(P);s.C.append(np.concatenate([np.clip(C,0,1),1-e],2))
        if N is None: N=np.repeat(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,None],3,1)
        s.N.append(N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9));s.K.append(np.broadcast_to(np.asarray(rock,float).reshape(-1,1) if np.ndim(rock)==1 else rock,(len(P),3)))
    def sheet(s,P,C,em=None,rock=0.,round=False):
        """Гладкая поверхность: сетка точек M×n×3 с цветом в каждой. round: второй край сомкнут с первым."""
        if round: P=np.concatenate([P,P[:,:1]],1);C=np.concatenate([C,C[:,:1]],1);em=None if em is None else np.concatenate([em,em[:,:1]],1)
        d=lambda A:np.concatenate([A[1:2]-A[:1],A[2:]-A[:-2],A[-1:]-A[-2:-1]]);u=d(P);v=(np.concatenate([P[:,1:2]-P[:,-2:-1],P[:,2:]-P[:,:-2],P[:,1:2]-P[:,-2:-1]],1) if round else d(P.swapaxes(0,1)).swapaxes(0,1));N=np.cross(v,u)
        E=np.zeros(P.shape[:2]) if em is None else em;q=lambda A:(A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1]);S=lambda A,*k:np.stack([q(A)[i].reshape(-1,3) for i in k],1);W=lambda A,*k:np.stack([q(A)[i].reshape(-1) for i in k],1)
        for k in((0,1,2),(0,2,3)): s.tris(S(P,*k),S(C,*k),W(E,*k),S(N,*k),rock)
    def land(s,height,paint,nx=400,nz=760,near=20,far=-120,wide=15.5):
        t=np.linspace(0,1,nz);z=1/(1/(D-near)*(1-t)+1/(D-far)*t);z=D-(z*.55+((D-near)*(1-t)+(D-far)*t)*.45);u=np.linspace(-wide,wide,nx);r=s.rng
        U,Z=np.meshgrid(u,z);U=U+(r.random(U.shape)-.5)*(u[1]-u[0])*.7;Z=Z+(r.random(U.shape)-.5)*np.abs(np.gradient(z))[:,None]*.7;X=U*(D-Z)/D
        Y=height(X,Z);s.H=height;gy,gx=np.gradient(Y);dz=np.gradient(Z,axis=0);dx=np.gradient(X,axis=1);nx_,nz_=-gx/dx,-gy/dz;ny=1/np.sqrt(1+nx_**2+nz_**2)
        r_=paint(X,Y,Z,ny);C,E=r_ if isinstance(r_,tuple) else (r_,np.zeros(X.shape));P=np.stack([X,Y,Z],-1);a,b,c,d=P[:-1,:-1],P[:-1,1:],P[1:,1:],P[1:,:-1];q=lambda A:(A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1])
        N=np.stack([nx_,np.ones(X.shape),nz_],-1);S=lambda A,*k:np.stack([q(A)[i].reshape(-1,3) for i in k],1);W=lambda A,*k:np.stack([q(A)[i].reshape(-1) for i in k],1)
        for k in((0,1,2),(0,2,3)): s.tris(S(P,*k),S(C,*k),W(E,*k),S(N,*k),s.dirt)
    def model(s,name,x,z,k,yaw=0.,y=None,tint=1.,own=None):
        P,N,C,I=env(name);c,n=np.cos(yaw),np.sin(yaw);M=np.array([[c,0,n],[0,1,0],[-n,0,c]]);y=float(s.H(np.array([x]),np.array([z]))[0]) if y is None else y
        q=P@M.T*k+[x,y,z];col=C[I][...,:3]*tint;Nn=(N@M.T)[I];rk=0.
        if name.startswith(('pillar','root0','sandrock')):
            rk=stony(C[I][...,:3].mean(1));g=rk<.5;Nn[g]=Nn[g]*np.where(Nn[g].mean(1)[:,2]<0,-1.,1.)[:,None,None]+[0,.5,.3]      # листья двусторонние: свет берём с той стороны, что к нам
        s.tris(q[I],np.clip(col,0,1),(1-C[I][...,3])*(not name.startswith(LEAFY)) if own is None else own,Nn,rk)
    # простые тела: P это нижнее и верхнее кольцо
    def ring(s,rings,col,cap=True,em=0.,jit=.06):
        R=[np.asarray(r,float) for r in rings];n=len(R[0])
        for i in range(len(R)-1):
            a,b=R[i],R[i+1];a2,b2=np.roll(a,-1,0),np.roll(b,-1,0);k=1+(s.rng.random((n,1))-.5)*2*jit;c=np.asarray(col[i] if isinstance(col,list) else col)*k;s.tris(np.stack([a,b2,a2],1),c,em);s.tris(np.stack([a,b,b2],1),c,em)
        if cap: a=R[-1];m=a.mean(0);s.tris(np.stack([a,np.broadcast_to(m,a.shape),np.roll(a,-1,0)],1),np.asarray(col[-1] if isinstance(col,list) else col)*1.06,em)
    def disc(s,c,r,n=12,ph=0.,sq=1.): a=np.arange(n)*2*np.pi/n+ph;return np.c_[np.cos(a)*r+c[0],np.full(n,c[1]),np.sin(a)*r*sq+c[2]]
    def box(s,c,h,col,yaw=0.,jit=.05,top=None):
        c=np.asarray(c,float);x,y,z=h;q=np.array([[-x,-z],[-x,z],[x,z],[x,-z]])[::-1];k,n=np.cos(yaw),np.sin(yaw);q=q@np.array([[k,-n],[n,k]]);f=lambda v:np.c_[q[:,0]+c[0],np.full(4,c[1]+v),q[:,1]+c[2]];s.ring([f(-y),f(y)],[col,top if top is not None else col],jit=jit)
    def save(s,where,n,**o):
        P=np.concatenate(s.T).astype('<f4');N=np.concatenate(s.N).astype('<f4');K=(np.clip(np.concatenate(s.K),0,1)*255).astype(np.uint8);C=(np.concatenate(s.C)*255+.5).astype(np.uint8)
        with open(f'{where}/{n}.bin','wb') as f: f.write(struct.pack('<I',len(P)));f.write(P.tobytes());f.write(N.tobytes());f.write(C.tobytes());f.write(K.tobytes())
        k=.5 if os.environ.get('SMALL') else 2;json.dump(dict(dict(w=int(2048*k),h=int(512*k),low=LOW,top=TOP,eye=s.eye,half=62,mid=-40,dir=[-.72,.62,.42]),**o),open(f'{where}/{n}.json','w'));return len(P)
MODELS={};LEAFY=('palm','tree','pine','snowpine','yew') # у листвы в прозрачности записано качание, а не свет
def env(n):
    if n not in MODELS:
        b=open(f'models/env/{n}.bytes','rb').read();_,vc,sc=struct.unpack('<fIf',b[4:16]);o=16;P=np.frombuffer(b,'<i2',vc*3,o).reshape(-1,3)*sc;o+=vc*6;N=np.frombuffer(b,'i1',vc*3,o).reshape(-1,3)/127.;o+=vc*3;C=np.frombuffer(b,'u1',vc*4,o).reshape(-1,4)/255.;o+=vc*4
        w=struct.unpack('<I',b[o:o+4])[0];o+=4;big=vc>65535;I=np.frombuffer(b,'<u4' if big else '<u2',w,o).reshape(-1,3).astype(int);F=np.array([1,1,-1]);C=C.copy();MODELS[n]=(P*F,N*F,C,I)
    return MODELS[n]
def peaks(x,z,L,s,rough=.34,f=2.6,sharp=1.15):
    """L: x, z, высота, полуширина, вытянутость вдоль x"""
    h=np.zeros(x.shape);wx,wz=fbm(x*.09,z*.09,s+40,3)*2.4,fbm(x*.09+7,z*.09,s+50,3)*2.4
    for i,(cx,cz,H,w,e) in enumerate(L):
        r=np.hypot((x+wx-cx)/(w*e),(z+wz-cz)/w);b=np.clip(1-r,0,1)**sharp;q=ridged((x+wx*.6)/w*f*.5+i*3.1,(z+wz*.6)/w*f*.5,s+i*7);h=np.maximum(h,H*(b*(1-rough*.35)+rough*(q-.42)*np.minimum(1,b*3.2)))
    return h
# ---------- земли ----------
def scatter(s,n,names,z0,z1,k0,k1,ok=lambda x,y,z,ny:True,wide=15,tint=None):
    r=s.rng;put=0
    for _ in range(n*12):
        z=r.uniform(min(z0,z1),max(z0,z1));x=s.at(r.uniform(-wide,wide),z);y=float(s.H(np.array([x]),np.array([z]))[0]);e=.4;gx=float(s.H(np.array([x+e]),np.array([z]))[0])-y;gz=float(s.H(np.array([x]),np.array([z+e]))[0])-y;ny=1/np.sqrt(1+(gx/e)**2+(gz/e)**2)
        if not ok(x,y,z,ny): continue
        s.model(names[r.integers(len(names))],x,z,r.uniform(k0,k1),r.uniform(0,6.28),y-.05,(tint(r) if tint else r.uniform(.88,1.1)));put+=1
        if put>=n: break
def spot(s,sx,z,sy,sw,e=1.): return (s.at(sx,z),z,s.high(sy,z),s.at(sw,z),e)
def snowpass():
    s=Scene(3.,11)
    L=[spot(s,6.0,-52,4.7,7.2),spot(s,-6.6,-44,3.6,6.4),spot(s,.6,-80,3.1,6.0,1.1),spot(s,-13,-70,4.2,6.4),spot(s,13.4,-66,3.7,6.),spot(s,-2.6,-104,4.4,4.2,1.2),spot(s,10,-26,.9,4.2,1.2),spot(s,-11,-20,.4,4.4,1.3)]
    def H(x,z): return peaks(x,z,L,3,.44,2.4)+.9*fbm(x*.07,z*.07,9,4)
    rock,dark,snow,blue=hexc(0x6E80A8),hexc(0x435587),hexc(0xF8FBFF),hexc(0xBAD2F2)
    def C(x,y,z,ny):
        n=fbm(x*.5,z*.5,21,4);c=mix(rock,dark,smooth(-.3,.4,n));k=smooth(.52,.70,ny+n*.20+smooth(2,14,y)*.04);return mix(c,mix(snow,blue,smooth(.0,.5,fbm(x*.16,z*.16,31,3))*.7),k)
    s.land(H,C);scatter(s,230,['snowpine0','snowpine1'],10,-40,.42,.72,lambda x,y,z,ny:ny>.70 and y<6 and noise(np.array([x*.13]),np.array([z*.13]),5)[0]>-.15);return s,dict(rock=(.42,.5,.55,.35),kin=(0,0,1.25),cut=(.80,.55))
def quarry():
    s=Scene(3.,5);L=[spot(s,6.6,-34,3.6,7.4,1.15),spot(s,-8.4,-30,2.5,6.6,1.1),spot(s,13.6,-60,3.6,5.5),spot(s,-14,-62,3.9,6),spot(s,-1.6,-92,3.0,6.2,1.3),spot(s,5,-100,3.6,6,1.2)]
    def H(x,z):
        h=peaks(x,z,L,17,.22,1.6,.62);q=2.3;far=smooth(-48,-60,z);n=fbm(x*.22,z*.22,8,4);k=(h+n*1.3)/q;f=np.floor(k);t=k-f;st=(f+smooth(.62,.97,t)+.10*t)*q;return st*(1-far)+h*far*1.0+n*.35+fbm(x*.07,z*.07,2,3)*.6
    P=[hexc(c) for c in(0xE2C390,0xC89A66,0xD9B488,0xA97E62,0xE8D2A4,0xB98C6C)];grass,gold,grey,dim=hexc(0xA0A24C),hexc(0xC9A24A),hexc(0x9C9AA6),hexc(0x787C92)
    def C(x,y,z,ny):
        n=fbm(x*.35,z*.35,33,4);b=(y+n*1.1)/.62;i=np.floor(b).astype(int)%6;c=np.array(P)[i]*(1-.22*smooth(.75,1.,b-np.floor(b)))[...,None]*(1+.2*fbm(x*2.2,y*.7,3,3))[...,None]
        t=smooth(.72,.90,ny+n*.10);c=mix(c,mix(grass,gold,smooth(-.2,.35,fbm(x*.2,z*.2,51,3))),t*.92);return mix(c,mix(grey,dim,smooth(-.2,.3,n)),smooth(-52,-60,z))
    s.land(H,C)
    scatter(s,120,['tree0','tree1','tree2','tree3','pine0'],12,-44,.34,.60,lambda x,y,z,ny:ny>.84)
    for sx,z,k in((2.9,-22,.95),(9.4,-32,1.15),(5.6,-38,1.0),(-6.4,-26,.95),(-11.6,-26,.9)): s.model('crane0',s.at(sx,z),z,k,-.6 if sx>0 else .9)
    for sx,z,k in((4.3,-20,.50),(-3.6,-22,.46),(-9.6,-34,.5)): s.model('tower0',s.at(sx,z),z,k,.4)
    return s,dict(rock=(.62,1.15,.42,.42),kin=(1,.05,.25),cut=(.86,.55))
def pyramid(s,sx,z,sy,sw,yaw,cols,steps=20,door=True):
    r=s.rng;cx=s.at(sx,z);H=s.high(sy,z)+1.2;W=s.at(sw,z);y0=-1.2;c,n=np.cos(yaw),np.sin(yaw);h=H/steps
    for i in range(steps):
        w=W*(1-i/steps);m=max(2,int(round(w*2/(W/13))));y=y0+h*(i+.5)
        s.box((cx,y,z),(w*.93,h*.5,w*.93),cols[0]*.72,yaw,0)
        for side in range(4):
            a=yaw+side*np.pi/2;d=np.array([np.sin(a),0,np.cos(a)]);t=np.array([np.cos(a),0,-np.sin(a)])
            if d[2]<-.3: continue
            for j in range(m):
                if r.random()<.035*(1+i/steps*2): continue
                u=(j+.5)/m*2-1;g=w/m;p=np.array([cx,y,z])+d*(w-g*.35+r.uniform(-.05,.05)*g)+t*u*(w-g*.0);s.box(p,(g*.96,h*.485,g*.36),mix(cols[0],cols[1],r.random())*r.uniform(.9,1.08),a,.03)
    if door:
        a=yaw if np.cos(yaw)>.5 else yaw-np.pi/2;d=np.array([np.sin(a),0,np.cos(a)]);t=np.array([np.cos(a),0,-np.sin(a)]);g=W*.13
        for q in(-1,1): s.box(np.array([cx,y0+g*1.6,z])+d*W*.93+t*q*g,(g*.32,g*1.6,g*.5),cols[1]*.95,a)
        s.box(np.array([cx,y0+g*3.4,z])+d*W*.93,(g*1.6,g*.32,g*.6),cols[1],a);s.box(np.array([cx,y0+g*1.6,z])+d*W*.92,(g*.7,g*1.6,g*.42),hexc(0x4A3038),a)
def sands():
    s=Scene(3.,7);s.dirt=0.
    def dune(x,z,q,a,seed):
        u=(x*np.cos(a)+z*np.sin(a))/q+fbm(x/q*.35,z/q*.35,seed,3)*1.5;t=u-np.floor(u);p=np.where(t<.72,smooth(0,.72,t)**1.15,1-smooth(.72,1.,t)*1.0);return p*(.45+.75*np.clip(.5+noise(x/q*.45,z/q*.45,seed+9),0,1))
    def H(x,z): return 3.6*dune(x,z,20,.5,3)+1.0*dune(x,z,7,.85,6)+fbm(x*.03,z*.03,4,2)*2+smooth(-20,-110,z)*3.4-1.1+.03*np.sin((x*.8+z*.5+fbm(x*.3,z*.3,8,2)*2)*9)*0
    lit,deep,rose=hexc(0xF4DDB6),hexc(0xDDB48C),hexc(0xC98A70)
    def C(x,y,z,ny): n=fbm(x*.12,z*.12,13,4);w=np.sin((x*.9+z*.6+fbm(x*.25,z*.25,8,3)*2.5)*7);return mix(mix(lit,deep,smooth(-.2,.5,n)),rose,.35*smooth(.94,.80,ny))*(1+.035*w)[...,None]
    s.land(H,C);A,B=hexc(0xE8C89A),hexc(0xCC9A74)
    pyramid(s,4.9,-46,4.3,5.6,.62,(A,B),32);pyramid(s,-3.0,-74,2.7,3.9,.62,(A,B),24);pyramid(s,-9.2,-88,2.2,3.4,.62,(A,B),20,False);pyramid(s,12.6,-80,2.6,3.6,.62,(A,B),20,False)
    for sx,z,k,yaw in((-6.2,-20,1.5,.3),(1.3,-30,1.6,-.2)): s.model('obelisk0',s.at(sx,z),z,k,yaw)
    for sx,z,k,n in((9.4,-14,.86,'pillar0'),(-8.4,-10,.74,'pillar0'),(6.6,-20,1.1,'root0'),(-5.0,-24,1.2,'root2'),(11.8,-36,1.05,'pillar0'),(-12.4,-36,1.35,'pillar0'),(-1.4,-20,.6,'column0'),(-.7,-20,.6,'column1'),(.0,-21,.55,'column0')): s.model(n,s.at(sx,z),z,k,.5)
    r=s.rng
    for cx,z0 in((-11.6,-16),(2.9,-18),(8.4,-26),(-4.6,-30)):
        for _ in range(7): z=z0+r.uniform(-5,5);s.model(['palm0','palm1'][r.integers(2)],s.at(cx+r.uniform(-1.1,1.1),z),z,r.uniform(.5,.85),r.uniform(0,6.28))
    return s,dict(rock=(.8,1.5,.24,.26),kin=(1,.06,.25),cut=(.97,.72))
def volcano():
    s=Scene(3.,9);z0=-58;cx=s.at(2.6,z0);TOPV=s.high(4.6,z0);R0=s.at(11.5,z0);rim=s.at(1.05,z0)
    L=[spot(s,-11,-84,3.4,5.4),spot(s,-5.4,-104,2.7,4.2),spot(s,13.4,-90,3.5,5.2),spot(s,-13.4,-34,1.7,5),spot(s,12,-26,1.2,4)]
    def cone(x,z):
        dx,dz=x-cx,z-z0;r=np.hypot(dx,dz);a=np.arctan2(dx,dz);return r,a
    def H(x,z):
        r,a=cone(x,z);k=np.clip(1-(r-rim)/(R0-rim),0,1);q=ridged(a*3.1+fbm(x*.05,z*.05,5,3)*1.6,np.log1p(r)*.9,12,5);n=fbm(x*.16,z*.16,6,5);h=TOPV*(k**1.9*.94+.06*k)+(q-.45)*5.2*np.minimum(1,(1-k)*3.2)*smooth(0,.22,k)+n*1.1*smooth(.0,.3,k)
        h=np.where(r<rim*1.02,TOPV-(1-(r/rim)**2)*3.+n*.5,h)-smooth(rim*1.6,rim*.7,r)*.7*(1+np.sin(a*2+.6))+0;return np.maximum(h,peaks(x,z,L,31,.42,2.6))+.9*fbm(x*.1,z*.1,9,4)
    rock,dark,ash=hexc(0x6A4248),hexc(0x33202C),hexc(0x94605A);S=[(-.62,.16,0,.62),(.10,.13,2,.8),(.66,.13,4,.62),(-1.2,.10,6,.42),(1.2,.10,8,.5)]
    def C(x,y,z,ny):
        r,a=cone(x,z);n=fbm(x*.3,z*.3,14,4);c=mix(mix(rock,dark,smooth(-.35,.35,n)),ash,smooth(.62,.86,ny)*.5);E=np.zeros(x.shape);hot,red=hexc(0xFFC04E),hexc(0xF04A18)
        for a0,w,sd,L_ in S:
            d=r/R0;u=a0+(noise(d*7,d*0+sd*3.7,60+sd)*.20+noise(d*17,d*0+sd*1.7,70+sd)*.07)*(.35+d)*1.1;m=np.abs(a-u)*r;wide=(.30+1.0*d)*w*np.where(d<.5,5.4,5.4-5*(d-.5));v=smooth(wide,wide*.45,m)*smooth(L_,L_*.55,d)*smooth(rim*.55,rim*.9,r);c=mix(c,mix(hot,red,smooth(.05,.6,d+smooth(.2,1,m/np.maximum(wide,.01))*.35)),v);E=np.maximum(E,v)
        g=smooth(rim*1.02,rim*.9,r);c=mix(c,hot,g);E=np.maximum(E,g);return c,E
    s.land(H,C,nx=560,nz=860);r=s.rng
    for _ in range(26):
        z=r.uniform(-34,8);sx=r.uniform(-15,15);x=s.at(sx,z);y=float(s.H(np.array([x]),np.array([z]))[0]);h=r.uniform(1.2,3.4);w=h*r.uniform(.16,.26);le=r.uniform(-.25,.25)*h
        q=[s.disc((x+le*t*t,y-.4+h*t,z),w*(1-t)**.8+.02,6,r.uniform(0,1)) for t in(0,.3,.6,.85,1)];s.ring(q,[hexc(0x4A3040)*k for k in(.8,.9,1.,1.15)],jit=.16)
    scatter(s,26,['charred0','charred1'],10,-30,.7,1.15,lambda x,y,z,ny:ny>.75);return s,dict(rock=(.55,.6,.55,.5),kin=(.0,0,1.2),cut=(.97,.70))
def tower(s,x,y,z,r,h,col,roof,win,n=36,crown=True,k=1.7,lamp=0xA8FF72):
    rng=s.rng;f=lambda v,q:s.disc((x,y+v,z),q,n,.2);m=max(9,int(h/(r*.26)));R=lambda t:r*(1.10-.10*t+.10*(1-t)**8)
    s.ring([f(-2,R(0)*1.02)]+[f(h*i/m,R(i/m)) for i in range(m+1)],[col*(.80+.24*i/m) for i in range(m+1)],jit=.085)
    s.ring([f(h-.30*r,r*1.01),f(h-.02*r,r*1.16),f(h+r*.10,r*1.28),f(h+r*.62,r*1.28)],[col*.70,col*.85,col*1.08],jit=.06)
    for v in(.30,.64): s.ring([f(h*v,R(v)),f(h*v+r*.03,R(v)*1.06),f(h*v+r*.12,R(v)*1.06),f(h*v+r*.15,R(v))],[col*.9,col*1.15,col*1.2],cap=False,jit=.04)
    if crown:
        for i in range(14): a=2*np.pi*i/14;s.box((x+np.cos(a)*r*1.19,y+h+r*.78,z+np.sin(a)*r*1.19),(r*.09,r*.19,r*.15),col*1.12,-a)
    if roof is not None:
        T=14;L=[];c=[]
        for i in range(T):
            a,b=i/T,(i+1)/T;q=lambda t:1.30*(1-t)**1.45*r+.02*r*(1-t)+.012;L+=[f(h+r*(.52+k*1.45*a),q(a)*1.05+.02*r*(1-a)),f(h+r*(.52+k*1.45*b),q(b)*.97)];c+=[roof*(.92+.22*a),roof*.55]
        s.ring(L,c,jit=.13);s.ring([f(h+r*(.52+k*1.40),.02*r),f(h+r*(.60+k*1.45),.07*r),f(h+r*(.68+k*1.45),.07*r),f(h+r*(.95+k*1.45),.005)],hexc(0xD8B45A),jit=.05)
    for v,a in win:
        d=np.array([np.sin(a),0,np.cos(a)]);t=np.array([np.cos(a),0,-np.sin(a)]);p=np.array([x,y+h*v,z])+d*R(v)*1.02;w,q=r*.15,r*.32;E=lambda w_,q_:[-t*w_-[0,q_,0]]+[t*np.cos(b)*w_+np.array([0,q_*.45+np.sin(b)*q_*.75,0]) for b in np.linspace(0,np.pi,9)[::-1]][::-1][::1]
        for q_,w_,c,e,o in((q*1.32,w*1.6,col*.55,0.,.03),(q,w,hexc(lamp),1.,.07)):
            u=np.array([p+d*o*r+t*w_-[0,q_,0]]+[p+d*o*r+t*np.cos(b)*w_+[0,q_*.40+np.sin(b)*q_*.8,0] for b in np.linspace(0,np.pi,9)]+[p+d*o*r-t*w_-[0,q_,0]]);m_=u.mean(0);s.tris(np.stack([np.broadcast_to(m_,u.shape),u,np.roll(u,-1,0)],1),c,e,np.broadcast_to(d,(len(u),3,3)))
        for g in(-1,1): s.box(p+d*r*.09+t*w*.36*g-[0,q*.1,0],(r*.012,q*.95,r*.012),col*.35,a,0)
def wallto(s,a,b,h,col,th=.35):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.hypot(d[0],d[2]);yaw=np.arctan2(-d[2],d[0]);m=(a+b)/2;s.box((m[0],m[1]+h/2-1,m[2]),(L/2,h/2+1,th),col,yaw,.05)
    n=int(L/.55)
    for i in range(n): p=a+d*(i+.5)/n;s.box((p[0],m[1]+h+.13,p[2]),(.15,.15,th*1.1),col*1.1,yaw)
def yard():
    s=Scene(3.,23);z=-40;K=(60-z)/60.;cx=s.at(4.5,z);base=s.high(.9,z)
    L=[spot(s,-12,-70,1.9,9,1.4),spot(s,-3,-92,1.7,8,1.5),spot(s,12.5,-78,2.1,8,1.4),spot(s,-8,-20,.0,7,1.6),spot(s,13,-14,.2,6,1.5)]
    def H(x,z_):
        r=np.hypot((x-cx)/1.25,z_-z);n=fbm(x*.18,z_*.18,7,5);q=ridged(np.arctan2(x-cx,z_-z)*2.2,r*.06,5,4);crag=base*(smooth(12.5,5.2,r+n*2.2+(q-.5)*3.));return np.maximum(peaks(x,z_,L,41,.12,1.2,.9),crag)+n*.8+.6*fbm(x*.05,z_*.05,3,3)
    moss,pale,rock,deep=hexc(0x625C80),hexc(0x8C80A2),hexc(0x7C7C94),hexc(0x484660)
    def C(x,y,z_,ny): n=fbm(x*.3,z_*.3,19,4);return mix(mix(moss,pale,smooth(-.3,.4,n)),mix(rock,deep,smooth(-.2,.3,fbm(x*.5,y*.5,29,4))),smooth(.80,.62,ny+n*.08))
    s.land(H,C);st,ro=hexc(0x7D8C9A),hexc(0x5B4684);u=K
    T=[(0,-1.2,.62,2.45,1,((.86,.15),(.62,-.35),(.62,.55),(.38,.1))),(-1.25,.3,.40,1.35,1,((.72,.0),(.4,.3))),(1.25,.1,.42,1.60,1,((.78,-.2),(.5,.35))),(-.72,-1.6,.30,2.05,1,((.85,.1),)),(.78,-1.5,.27,2.2,1,((.88,-.1),)),(2.15,1.0,.32,.85,1,((.62,-.3),)),(-2.1,1.2,.34,.72,0,((.6,.3),)),(.0,1.9,.30,.62,0,())]
    for dx,dz,r,h,rf,w in T: tower(s,cx+dx*u,base-.3,z+dz*2.2,r*u,h*u,st*s.rng.uniform(.94,1.05),ro if rf else None,w,crown=True,k=2.1)
    PT=lambda i:(cx+T[i][0]*u,base-.3,z+T[i][1]*2.2)
    for i,j,h in((6,1,.62),(1,7,.55),(7,2,.55),(2,5,.62),(1,0,1.1),(0,2,1.2)): wallto(s,PT(i),PT(j),h*u,st*.9)
    # каменный мост к замку на арках
    for i in range(7):
        x=cx-2.6*u-i*.62*u;zz=z+3+i*.9;y=base-.5-i*.10*u;s.box((x,y,zz),(.34*u,.13*u,.5),st*.95,-.15);s.box((x,y-1.8*u,zz),(.09*u,1.75*u,.42),st*.75,-.15);s.box((x-.3*u,y+.19*u,zz+.45),(.05*u,.08*u,.08),st*1.05)
    scatter(s,60,['deadtree0','deadtree1','deadtree2','yew0','yew1'],8,-44,.6,1.05,lambda x,y,z_,ny:ny>.8 and abs(x-cx)>4)
    s.model('chapel0',s.at(-7.4,-26),-26,.95,.7);s.model('ruin0',s.at(-1.2,-24),-24,.8,.4)
    for sx,z_ in((-2.6,-2),(-5,-6),(.6,-6),(8.8,-4),(11,-8),(-11.4,-6)): s.model(['ruin0','gravewall0','grave0','grave1'][s.rng.integers(1,4)],s.at(sx,z_),z_,.9,s.rng.uniform(-.6,.6))
    return s,dict(rock=(.5,.9,.4,.35),kin=(.6,.1,.7),cut=(.86,.6))
def spine(s,x,z,h,w,le,cols,seed):
    """Коготь из земли: гладкий, с кольцами роста, витыми бороздами и светящимися жилами"""
    M,n=150,64;t=np.linspace(0,1,M)[:,None];a=(np.arange(n)*2*np.pi/n)[None];ca,sa=np.cos(a),np.sin(a);g=(h*t*1.0)/w
    q=lambda f,k:fbm(ca*f+g*f*.55+seed*3.1,sa*f+g*f*.35-seed*1.7,seed+k,4);ring=(t*13+q(.6,1)*.8+.35*np.sin(a*2+seed))%1;rib=smooth(0,.75,ring)*(1-smooth(.86,1.,ring))
    r=w*((1-t)**.72*.95+.012)*(1+.13*rib*(1-t*.6)+.055*np.cos(a*7+t*8+seed)+.20*q(.9,2)*(1-t)+.05*(1-t)**6*6);cx=x+le*w*1.5*t**2.2+w*.10*np.sin(t*5+seed);cz=z+w*.12*np.sin(t*4+seed*2)
    P=np.stack([cx+ca*r,-1.5+h*t+0*a,cz+sa*r],-1);dark,mid,lite=cols;v=np.abs(q(1.15,7));glow=smooth(.060,.012,v)*smooth(.02,.12,t)*smooth(.80,.50,t)*smooth(-.25,.10,q(.5,9))
    C=mix(mix(mid,dark,smooth(.15,.95,t+0*a)),lite,.55*rib*smooth(1.,.2,t)*smooth(-.35,.3,q(.8,4)));C=mix(C,hexc(0x57F2B4),glow);s.sheet(P[::-1],C[::-1],glow[::-1]*.95,round=True);return lambda f:(np.array([x+le*w*1.5*f**2.2,-1.5+h*f,z]),w*(1-f)**.72)
def shard(s,p,d,q):
    """Друза: гранёный кристалл вдоль d, светится изнутри"""
    ax=d/np.linalg.norm(d);u=np.cross(ax,[0,0,1.]);u/=np.linalg.norm(u)+1e-6;v=np.cross(u,ax);r=lambda y,k,f=0.:np.array([p+ax*(y+f*np.cos(b*2+1))+(u*np.cos(b)+v*np.sin(b))*k for b in -np.arange(6)*np.pi/3])
    s.ring([r(-q*.3,q*.30),r(q*1.7,q*.44,q*.12),r(q*2.7,q*.03)],[hexc(0x2FCF94),hexc(0xA8FFD6)],em=.8,jit=.16)
def isle(s,x,y,z,k,cols,seed,top=None):
    """Остров в небе: сверху дёрн, снизу висит скала с сосульками"""
    n=72;a=(np.arange(n)*2*np.pi/n)[None];ca,sa=np.cos(a),np.sin(a);dark,mid,lite=cols;edge=1+.20*fbm(ca*1.2+seed,sa*1.2,seed,3)+.05*np.cos(a*5+seed);u=np.linspace(0.02,1,14)[:,None]
    R=u*edge*k;Y=y+.13*k*(1-u**3)+.06*k*fbm(ca*u*2+seed,sa*u*2,seed+3,3);A=np.stack([x+ca*R,Y,z+sa*R],-1);CA=np.broadcast_to(mix(lite,mid,smooth(.6,1.,u)*.5)[:,:],A.shape)*(1+.18*fbm(ca*u*4,sa*u*4+seed,seed+5,3))[...,None]
    v=np.linspace(0,1,44)[:,None];q=lambda f,b:fbm(ca*f+seed*2.3+v*.5,sa*f-seed+v*.9,seed+b,4);hang=1.35+.85*np.maximum(0,fbm(ca*1.7+seed,sa*1.7,seed+8,3)+.15);r=edge*k*((1-v)**.62*(1+.30*q(1.3,1))+.04*np.sin(v*np.pi))*(1+.07*np.sin(v*26+q(.7,2)*6)*(1-v));D=y-.02*k-hang*k*v**1.15
    B=np.stack([x+ca*r+.18*k*v**2,D+0*a,z+sa*r],-1);CB=mix(mix(mid,dark,smooth(0,.7,v+0*a)),lite,.22*smooth(.0,.4,q(1.,3)));B[0]=A[-1];s.sheet(np.concatenate([A,B[1:]]),np.concatenate([CA,CB[1:]]),round=True)
    r_=s.rng
    for _ in range(3): b=r_.uniform(-.9,.9);f=r_.uniform(.15,.5);shard(s,np.array([x+np.sin(b)*k*.62*(1-f)**.6,y-k*f*1.1,z+np.cos(b)*k*.62*(1-f)**.6]),np.array([np.sin(b),-.5,np.cos(b)]),.11*k)
    for m,dx,dz,q_ in top or (): s.model(m,x+dx*k,z+dz*k,q_*k,r_.uniform(-.5,.5),y+.08*k)
def beyond():
    s=Scene(3.,31);L=[spot(s,-10,-90,2.2,7,1.3),spot(s,4,-100,1.8,7,1.4),spot(s,13,-80,2.0,6,1.3)]
    def H(x,z): return peaks(x,z,L,61,.4,2.4)+1.1*fbm(x*.12,z*.12,9,5)
    a_,b_,g_=hexc(0x6A5C9C),hexc(0x342C5C),hexc(0xA99AD0);K=(hexc(0x2A2350),hexc(0x74629E),hexc(0xD0BCEB))
    def C(x,y,z,ny): n=fbm(x*.3,z*.3,14,4);return mix(mix(a_,b_,smooth(-.3,.35,n)),g_,smooth(.8,.95,ny)*.4)
    s.land(H,C);r=s.rng;F=[(6.6,-40,4.9,1.5,-1),(3.0,-30,2.6,.8,-1),(9.4,-34,3.0,1.,1),(-7.0,-44,4.3,1.4,1),(-3.9,-36,2.2,.7,1),(-10.6,-36,3.2,1.1,1),(12.8,-50,4.2,1.3,-1),(-13.4,-56,4.4,1.3,1),(.2,-70,2.6,.9,1),(-1.6,-16,.7,.45,1),(1.8,-10,.5,.4,-1),(5.0,-14,.9,.5,-1),(-6.2,-16,1.,.55,1)]
    for i,(sx,z,sy,w,le) in enumerate(F):
        w=s.at(w,z);at=spine(s,s.at(sx,z),z,s.high(sy,z)+1.5,w,le,K,i+1)
        for _ in range(3):
            c,k=at(r.uniform(.14,.45));an=r.uniform(-1.1,1.1);d=np.array([np.sin(an),.45,np.cos(an)])
            for q in(1.,.62,.7): e=d+r.uniform(-.45,.45,3)*(q<1);shard(s,c+d*k*.80+r.uniform(-.06,.06,3)*w,e,w*.135*q)
    for i,(sx,sy,z,k,top) in enumerate(((-1.9,3.5,-40,1.15,[('deadtree0',.1,.1,.30),('grave0',-.45,.4,.34)]),(2.2,4.3,-52,1.,[('ruin0',0,.1,.17)]),(.6,2.7,-60,.8,[('deadtree1',0,.1,.28)]),(-9.4,4.5,-60,1.15,[('chapel0',-.05,-.1,.15),('deadtree2',.55,.3,.2)]),(9.9,4.4,-60,.95,[('deadtree1',-.2,.1,.32)]),(-4.6,4.7,-66,.8,[]))): isle(s,s.at(sx,z),s.high(sy,z),z,s.at(k,z)*.62,K,i+40,top)
    return s,dict(rock=(.5,.8,.5,.4),kin=(.3,.2,1.),cut=(.93,.6))
def vale():
    """Долина отряда на закате: еловые холмы, река с блеском неба, деревня с огнями, сторожевая башня и снежные вершины вдали"""
    s=Scene(3.,17);L=[spot(s,5.4,-96,5.5,6.6,1.1),spot(s,1.6,-112,3.6,5.0,1.2),spot(s,-6.4,-104,5.2,7.0,1.15),spot(s,12.8,-88,4.6,6.2),spot(s,-13.6,-92,4.6,6.2),spot(s,-1.4,-118,2.8,4.6,1.3)]
    M=[(s.at(-9.5,-44),-44,s.high(1.55,-44),17.,1.5),(s.at(9.6,-40),-40,s.high(1.75,-40),16.,1.4),(s.at(-13,-20),-20,s.high(1.5,-20),13.,1.2),(s.at(13.6,-16),-16,s.high(1.3,-16),12.,1.2),(s.at(4.4,-62),-62,s.high(1.0,-62),13.,1.5),(s.at(-3.6,-66),-66,s.high(.95,-66),12.,1.5)]
    way=lambda z:s.at(1.1,z)*0+3.4*np.sin(z*.085+.7)+1.9*np.sin(z*.041-.4)+np.clip(-z-40,0,60)*.10-1.0
    def H(x,z):
        h=peaks(x,z,L,43,.46,2.5);m=np.zeros(x.shape)
        for cx,cz,q,w,e in M: r=np.hypot((x-cx)/(w*e),(z-cz)/w);m=np.maximum(m,(q+1.2)*np.exp(-r*r*1.9))
        d=np.abs(x-way(z));bank=smooth(1.0,7.5,d);return np.maximum(h,m*bank-1.2+(1.1*fbm(x*.10,z*.10,8,4)+.35)*bank)-.55*(1-smooth(.8,2.4,d))
    grass,gold,deep=hexc(0x6E8A3C),hexc(0xC2A046),hexc(0x35582F);rock,dark,snow,blue=hexc(0x7F7AA0),hexc(0x4B4676),hexc(0xFFF1E4),hexc(0xC2B8E2);sky,shine=hexc(0xF6C79A),hexc(0xFFF0CC)
    def C(x,y,z,ny):
        n=fbm(x*.35,z*.35,21,4);far=smooth(-70,-80,z)*smooth(1.0,4.0,y);g=mix(mix(grass,gold,smooth(-.1,.4,fbm(x*.15,z*.15,51,3))),deep,smooth(.1,.5,n));t=smooth(.50,.70,ny+n*.2+smooth(6,18,y)*.10-.10);r=mix(mix(rock,dark,smooth(-.3,.35,n)),mix(snow,blue,smooth(.0,.5,fbm(x*.16,z*.16,31,3))*.7),t)
        c=mix(g,r,far);d=np.abs(x-way(z))+fbm(x*.5,z*.5,61,3)*.5;w=smooth(1.75,1.35,d)*(1-far)*smooth(-86,-70,z);glint=smooth(.10,.42,fbm(x*.7,z*2.6,71,3));c=mix(c,hexc(0xB9A070),smooth(2.5,1.8,d)*(1-w)*.75*(1-far));c=mix(c,mix(sky,shine,glint),w);return c,w*.62
    s.land(H,C,nx=440,nz=800);off=lambda x,z,k:abs(x-float(way(np.array(z))))>k;town=[(-6.5,-33),(-5.0,-37),(-7.6,-36),(-3.9,-42),(-5.9,-41),(-2.9,-52)]
    clear=lambda x,z:all(np.hypot(x-s.at(a,b),z-b)>2.4 for a,b in town)
    def leaf(r): k=r.uniform(.8,1.1);return np.array([[1.,1.,1.],[1.05,.98,.80],[.86,.98,1.02]][r.integers(3)])*k
    def wood(n,names,z0,z1,k0,k1,lim=-.18): scatter(s,n,names,z0,z1,k0,k1,lambda x,y,z,ny:ny>.62 and y<9.5 and off(x,z,2.9) and clear(x,z) and noise(np.array([x*.12]),np.array([z*.12]),5)[0]>lim,15,leaf)
    wood(980,['pine0','pine1'],6,-72,.44,.78);wood(90,['tree0','tree1','tree2','tree3'],8,-34,.42,.66,-.4)
    for i,(sx,z) in enumerate(town): s.model('house0',s.at(sx,z),z,.56,(.5,-.4,.9,.2,-.7,.4)[i])
    x,z=s.at(8.3,-36),-36.;y=float(H(np.array([x]),np.array([z]))[0]);tower(s,x,y-.6,z,.80,4.3,hexc(0xA89AA6),hexc(0xA5452E),((.80,.1),(.50,-.35)),k=1.9,lamp=0xFFC45A)
    return s,dict(rock=(.42,.55,.5,.35),kin=(0,0,1.25),cut=(.84,.56),dir=[-.80,.46,.38])
LANDS={0:quarry,1:snowpass,2:sands,3:volcano,4:yard,5:beyond,6:vale}
# воздух у горизонта, сколько дымки вдали и у ног, как в Vista.cs
AIR={0:0xE8DDBE,1:0xDDEBF4,2:0xF5E4B8,3:0x9A5A48,4:0xAA9CB8,5:0x6C5C92,6:0xE6AE94}
MIST={0:120,1:130,2:170,3:115,4:80,5:85,6:112}
def tone(c,sat=1.12,punch=.35): g=c@[.3,.59,.11];c=np.clip(g[...,None]+(c-g[...,None])*sat,0,1.4);c=np.where(c<.7,c,.7+.3*(1-np.exp(-np.maximum(c-.7,0)/.3)));return c+punch*(c*c*(3-2*c)-c)
def compose(dir,n):
    im=np.asarray(Image.open(f'{dir}/{n}.png').convert('RGB')).astype(np.float32);h=im.shape[0]//3;w=im.shape[1];o=json.load(open(f'{dir}/{n}.json'));c,d,g=im[:h]/255.,im[h:2*h],im[2*h:]/255.
    dist=d[...,0]*256/200*1.+d[...,1]/200.;z=60-dist;cover=(d.sum(2)>0).astype(np.float32);air=hexc(AIR[n]);y=TOP-(np.arange(h)+.5)/h*(TOP-LOW)
    far=MIST[n];k=1-np.exp(-np.maximum(dist-42,0)/far);k=np.clip(k+(1-k)*.62*np.exp(-np.maximum(y,0)/.55)[:,None]*smooth(45,95,dist),0,1)*cover
    c=tone(c);c=c*(1-k[...,None])+air*k[...,None];
    # свет лавы, окон и кристаллов расходится вокруг
    q=np.dstack([np.asarray(Image.fromarray(g[...,i]).resize((w//(h//32),32),Image.BOX).resize((w,h),Image.BICUBIC)) for i in range(3)]);c=np.maximum(c,g*(1-k[...,None]*.45))+np.maximum(q,0)*.55;a=cover*smooth(LOW,-.15,y)[:,None]
    return c,a,y
def shrink(c,a,W=2048,H=512):
    q=np.dstack([c*a[...,None],a]);im=[Image.fromarray(q[...,i].astype(np.float32)).resize((W,H),Image.BOX if c.shape[1]>W else Image.BICUBIC) for i in range(4)];q=np.dstack([np.asarray(i) for i in im]);al=q[...,3:];rgb=q[...,:3]/np.maximum(al,1e-4)
    # под прозрачным краем тот же цвет, что рядом, чтобы не было каймы
    low=np.dstack([np.asarray(Image.fromarray(q[...,i]).resize((W//32,H//32),Image.BOX).resize((W,H),Image.BILINEAR)) for i in range(4)]);fill=low[...,:3]/np.maximum(low[...,3:],1e-3);rgb=np.where(al>.02,rgb,np.where(low[...,3:]>.004,fill,rgb[:].mean()))
    return (np.clip(np.dstack([rgb,al]),0,1)*255+.5).astype(np.uint8)
# ---------- облака, дым и луна: лист sky.png, 1024 на 512. Белые, цвет им даёт игра ----------
SKY={'cloud0':(0,0,512,192),'cloud1':(512,0,512,192),'cloud2':(0,192,512,160),'cloud3':(0,352,512,160),'smoke':(512,192,240,320),'moon':(768,208,240,240)}
def puff(w,h,B,seed,soft=.10,flat=None):
    """B: x, y, радиус клубов в долях высоты. Свет сверху слева, брюхо в тени."""
    k=2;W,H=w*k,h*k;y,x=np.mgrid[0:H,0:W];x=x/H;y=1-y/H;wx,wy=fbm(x*3,y*3,seed,3)*.07,fbm(x*3+9,y*3,seed+5,3)*.07;X,Y=x+wx,y+wy;z=np.full(x.shape,-9.);e=np.zeros(x.shape)
    for bx,by,r in B: d=1-((X-bx)**2+(Y-by)**2)/(r*r);z=np.maximum(z,np.where(d>0,r*np.sqrt(np.maximum(d,0)),-1));e=np.maximum(e,np.clip(d,0,1))
    z=np.where(z>0,z,0)+fbm(x*6,y*6,seed+9,3)*.020;q=Image.fromarray(z.astype(np.float32)).resize((W//5,H//5),Image.BOX).resize((W,H),Image.BICUBIC);z=np.asarray(q)*.8+z*.2;gy,gx=np.gradient(z,1/H);n=np.dstack([-gx,gy,np.ones(z.shape)*1.25]);n/=np.linalg.norm(n,axis=2,keepdims=True);L=np.array([-.55,.72,.42]);q=n@(L/np.linalg.norm(L));lit=np.clip(.83+.26*q,0,1.0)
    if flat is not None: lit=lit*(.80+.20*smooth(flat,flat+.42,Y))
    a=smooth(0,soft*5,e+fbm(x*9,y*9,seed+14,3)*.10*(e>0));a=a*(smooth(flat-.05,flat+.10,Y+fbm(x*4,y*0,seed+3,3)*.06) if flat is not None else 1);c=np.dstack([lit*255,a*255]).clip(0,255).astype(np.uint8);im=Image.merge('RGBA',[Image.fromarray(c[...,0])]*3+[Image.fromarray(c[...,1])]);return im.resize((w,h),Image.LANCZOS)
def heap(rng,w,h,n,flat):
    A=w/h;B=[]
    for i in range(n): t=(i+.5)/n;m=np.sin(np.pi*t)**.7;r=rng.uniform(.13,.20)+.13*m*rng.uniform(.7,1.1);B.append((.24+(A-.48)*t+rng.uniform(-.05,.05),flat+.02+r*.35+m*rng.uniform(.0,.34),r))
    return B
def moon(w):
    k=2;W=w*k;y,x=np.mgrid[0:W,0:W];x=(x+.5)/W*2-1;y=1-(y+.5)/W*2;x,y=x*1.06,y*1.06;r=np.hypot(x,y);rng=np.random.default_rng(4);z=np.sqrt(np.maximum(0,1-r*r));h=fbm(x*3,y*3,3,5)*.03;sea=smooth(.02,.32,fbm(x*1.3+2,y*1.3,12,4))
    for _ in range(46):
        a,q,R=rng.uniform(0,6.28),np.sqrt(rng.random())*.92,.03+.13*rng.random()**2.6;cx,cy=np.cos(a)*q,np.sin(a)*q;f=np.sqrt(max(.1,1-q*q));dx,dy=x-cx,y-cy;u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a);d=np.hypot(u/f,v)/R;h=h+R*(.07*np.exp(-((d-1)/.22)**2)-.12*smooth(1.,.45,d))
    gy,gx=np.gradient(h,2.12/W);lit=.93+np.clip(gx*.5+gy*.6,-.5,.5)*.42;lit=lit*(1-.17*sea)*(.80+.20*z);a=smooth(1.0,.975,r);return Image.merge('RGBA',[Image.fromarray((np.clip(lit,0,1)*255).astype(np.uint8))]*3+[Image.fromarray((a*255).astype(np.uint8))]).resize((w,w),Image.LANCZOS)
def sky():
    im=Image.new('RGBA',(1024,512),(255,255,255,0));r=np.random.default_rng(12)
    for i,(n,f) in enumerate(((9,.16),(11,.16),(8,.18),(12,.2))): x,y,w,h=SKY[f'cloud{i}'];im.paste(puff(w,h,heap(r,w,h,n,f),20+i*7,flat=f),(x,y))
    x,y,w,h=SKY['smoke'];B=[]
    for i in range(26): t=i/25;B.append((.10+.42*t**1.25+r.uniform(-.05,.05)*(.3+t),.05+.80*t,.045+.115*t**.8*r.uniform(.8,1.15)))
    q=puff(w,h,B,77);q.putalpha(Image.fromarray((np.asarray(q.getchannel('A'))*smooth(0,.55,(np.arange(h)+.5)/h)[:,None]).astype(np.uint8)));im.paste(q,(x,y));x,y,w,h=SKY['moon'];im.paste(moon(w),(x,y));im.save(f'{OUT}/sky.png')
if __name__=='__main__':
    if sys.argv[1]=='sky': os.makedirs(OUT,exist_ok=True);sky();sys.exit()
    cmd,dir,*L=sys.argv[1:];L=[int(x) for x in L] or sorted(LANDS);os.makedirs(dir,exist_ok=True)
    if cmd=='paint':
        os.makedirs(OUT,exist_ok=True)
        for n in L: c,a,y=compose(dir,n);Image.fromarray(shrink(c,a)).save(f'{OUT}/far{n}.png')
    if cmd=='build':
        for n in L: s,o=LANDS[n]();print(n,s.save(dir,n,**o),'треугольников')
