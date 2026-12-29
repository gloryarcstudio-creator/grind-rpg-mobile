"""Приметные места: лесное озеро (willow0, pier0, boat0), замёрзшее озеро (mammoth0),
и знак святынь (RUNE), сами святыни лепит monolith.py.
sights.py [имена] собирает только нужное. Статуи — это герои игры: поставлены в позу, упрощены и перекрашены в камень."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from spire import *
import fast_simplification,make_heroes as MH
MOSS=0x73843A;BONE=0xE4D8BE;BONE2=0xBFAE92;ICE=0xBFE0F2;DUST=0x9A8C90
def slat(c,h,col,rot): m=loftbox3(RG,V(0,0,0),V(*h),col,B);m.v=rot.apply(m.v)+V(*c);return m
turn=lambda y=0,x=0,z=0:R.from_euler('yxz',[y,x,z],degrees=True)
# ---------- лесное озеро ----------
def willow():
    """ива: наклонённый ствол и ветви до самой воды"""
    s=S();rng=np.random.default_rng(2400);cols=(0xB4B84A,0xD2CC62,0x93A23C);h=2.35
    bl=[(V(.12,h+.42,0),(.95,.50,.92)),(V(.62,h+.20,.42),(.62,.42,.60)),(V(-.55,h+.18,-.30),(.66,.42,.62)),(V(.10,h+.12,-.70),(.58,.40,.52)),(V(-.30,h+.16,.62),(.56,.40,.52))]
    s.mesh(trunk(rng,h+.1,.19,0x6A5240,[(c,r) for c,r in bl[1:]],.30),.5);crown(s,bl,cols,rng,puff=.38,L=.20,W=.24,k0=.46,tone='green')
    for i in range(34):      # плети: цепочка узких листьев свисает с края кроны и чуть расходится книзу
        a=i*2.39996;q=.80+.55*rng.random();o=V(np.cos(a),0,np.sin(a));p=V(.08,h+.42,0)+o*q+V(0,-.10-.25*rng.random(),0);L=1.25+.75*rng.random();n=int(L/.155);tint=rng.integers(3)
        for k in range(n):
            u=k/n;c=p+o*(.16*np.sin(u*2.2))+V(0,-L*u,0);sg=1 if k%2 else -1;side=np.cross(o,V(0,1,0))*sg;d=V(0,-1,0)*.86+side*.42+o*.12;d/=np.linalg.norm(d);x=np.cross(d,o);x/=np.linalg.norm(x);PR.foil(s,c,d,x,np.cross(x,d),.31,.058,hx(cols[(tint+k%2)%3]),o*.8+V(0,.6,0),(.35+.55*u,.45+.55*u),'oval','green',.66+.46*(1-u))
    return s.save('willow0')
def plank(rng,c,h,col=0x8A6238,y=0): return slat(c,h,tuple_mix(col,rng.uniform(.82,1.14)),turn(y+rng.uniform(-2.5,2.5),0,rng.uniform(-1.2,1.2)))
def pier():
    """мостки: настил к широкой площадке на сваях, фонарь и бухта верёвки"""
    s=S();rng=np.random.default_rng(2410);ms=[];z=-.55
    while z<3.45: ms.append(plank(rng,(rng.uniform(-.04,.04),.045,z),(1.15,.030,.130),(0x8A6238,0x7A5530,0x986E42)[int(rng.integers(3))]));z+=.285
    while z<6.15: ms.append(plank(rng,(rng.uniform(-.04,.04),.050,z),(1.75,.032,.130),(0x8A6238,0x7A5530,0x986E42)[int(rng.integers(3))]));z+=.285
    for sg in(-1,1):
        ms.append(loftbox3(RG,V(sg*.92,-.03,1.5),V(.06,.05,2.05),0x4E3520,B));ms.append(loftbox3(RG,V(sg*1.50,-.03,4.85),V(.06,.05,1.38),0x4E3520,B))
        for x,z_,h in((1.20,.4,.42),(1.20,1.9,.36),(1.78,3.6,.46),(1.78,6.05,.44)): ms.append(rod(RG,[V(sg*x,-.5,z_),V(sg*x,h,z_),V(sg*x,h+.05,z_)],[.085,.080,.045],[0x6B4A2C,0xA07850],B,7,crease=30))
        r=[V(sg*1.20,.34,.4)]+[V(sg*1.20,.34-.13*np.sin(np.pi*u),.4+1.5*u) for u in(.25,.5,.75)]+[V(sg*1.20,.30,1.9)];ms.append(rod(RG,r,[.018]*5,0xCBB083,B,4))
    ms.append(loftbox3(RG,V(0,-.03,3.52),V(1.72,.05,.06),0x4E3520,B));ms.append(loftbox3(RG,V(0,-.03,6.10),V(1.76,.05,.06),0x4E3520,B))
    p=V(1.78,0,6.05);ms.append(rod(RG,[p,p+V(0,1.55,0),p+V(0,1.62,0)],[.065,.05,.02],0x6B4A2C,B,6,crease=30));ms.append(rod(RG,[p+V(0,1.46,0),p+V(-.36,1.52,0)],[.03,.022],0x6B4A2C,B,5))
    q=p+V(-.34,1.24,0);ms.append(loftbox3(RG,q+V(0,.13,0),V(.105,.018,.105),IRON,B));ms.append(loftbox3(RG,q-V(0,.13,0),V(.10,.018,.10),IRON,B));e=loftbox3(RG,q,V(.07,.115,.07),WARM,B);e.em[:]=.95;ms.append(e)
    for sx in(-1,1):
        for sz in(-1,1): ms.append(rod(RG,[q+V(sx*.085,-.12,sz*.085),q+V(sx*.085,.12,sz*.085)],[.012,.012],IRON,B,4))
    for k in range(4): t=np.linspace(0,2*np.pi,13);ms.append(rod(RG,[V(-1.40+np.cos(a)*(.21-.02*k),.10+.035*k,5.72+np.sin(a)*(.21-.02*k)) for a in t],[.022]*13,(0xCBB083,0xB59A6C)[k%2],B,4))
    s.mesh(ms,.55,dist=.35);return s.save('pier0')
def boat():
    """лодка: борта, две банки и весло"""
    s=S();rng=np.random.default_rng(2420);ms=[];N=11;K=7;L=1.28
    def shell(k,up):
        v=[]
        for i in range(N):
            u=2*i/(N-1)-1;w=.46*np.sqrt(max(0,1-abs(u)**2.6))*k+.015;y1=.36+.16*u*u+up;y0=-.10+.16*u**4+(1-k)*.55
            for j in range(K): a=np.pi*(j/(K-1)-.5);v.append(V(np.sin(a)*w*(1 if abs(np.sin(a))<.9 else 1.06),y0+(y1-y0)*(1-np.cos(a))**.85,u*L*(k*.5+.5)))
        return np.array(v)
    A=shell(1,0);C=shell(.88,.0);f=[];fc=[]
    for i in range(N-1):
        for j in range(K-1): p=i*K+j;f+=[[p,p+1,p+K+1],[p,p+K+1,p+K]];fc+=[hexc((0x9A5A34,0x86492A,0xC98A4E)[2 if j in(0,K-2) else j%2])]*2
    f=np.array(f)
    for v,out in((A,1),(C,-1)):
        n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=v[f].mean(1)-V(0,.45,0)-v[f].mean(1)*V(0,0,.6);g=np.where(((n*o).sum(1)*out<0)[:,None],f[:,::-1],f);ms.append(M(v,g,np.array(fc)*(1 if out>0 else .72),wrow(RG,len(v),B),np.zeros(len(g)),28))
    for sg in(0,K-1): ms.append(rod(RG,[(A[i*K+sg]+C[i*K+sg])/2+V(0,.01,0) for i in range(N)],[.032]*N,0x5E3A22,B,5))
    for z in(-.45,.38): ms.append(plank(rng,(0,.20,z),(.38,.022,.11),0xB98A54))
    ms.append(rod(RG,[V(-.20,.26,-.85),V(.14,.30,.62)],[.024,.022],0xB08850,B,5));ms.append(slat((.19,.31,.80),(.075,.012,.20),0xB08850,turn(13)))
    s.mesh(ms,.55,dist=.4);return s.save('boat0')
# ---------- статуи ----------
def bend(r,m,rots):
    """ставит модель в позу: поворот каждой кости вокруг её места, дети едут за родителем"""
    T=[];X=np.zeros_like(m.v)
    for i,n in enumerate(r.names):
        q=rots.get(n,R.identity()).as_matrix();c=r.pos[i];A=np.eye(4);A[:3,:3]=q;A[:3,3]=c-q@c;T.append(A if r.par[i]<0 else T[r.par[i]]@A)
        w=m.w[:,i:i+1];X+=w*(m.v@T[i][:3,:3].T+T[i][:3,3])
    m.v=X/np.maximum(m.w.sum(1,keepdims=True),1e-6);return T
def swing(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);d=a@b;return R.from_rotvec(c/max(np.linalg.norm(c),1e-9)*np.arccos(np.clip(d,-1,1)))
def reach(r,sd,to,pole):
    """плечо и локоть так, чтобы кисть пришла в точку to, локоть смотрит на pole"""
    a,e,w=(r.pos[r.i(n+sd)] for n in('UpperArm','LowerArm','Wrist'));L1=np.linalg.norm(e-a);L2=np.linalg.norm(w-e);d=np.array(to,float)-a;D=min(np.linalg.norm(d),(L1+L2)*.995);d/=np.linalg.norm(d)
    x=(L1*L1-L2*L2+D*D)/(2*D);h=np.sqrt(max(0,L1*L1-x*x));p=np.array(pole,float);p-=d*(p@d);p/=np.linalg.norm(p);E_=a+d*x+p*h;W_=a+d*D;q1=swing(e-a,E_-a);q2=swing(q1.apply(w-e),W_-E_);return {'UpperArm'+sd:q1,'LowerArm'+sd:q1.inv()*q2*q1},W_
ROCK=(0xA29CA6,0x938D98,0xB0AAB2)
def stoned(m,tris,seed):
    """каменная кожа: меньше граней, один цвет с разводами вместо одежды"""
    v,f=fast_simplification.simplify(m.v.astype(np.float32),m.f.astype(np.int32),target_count=tris,agg=4);v=v.astype(float);c=v[f].mean(1);rng=np.random.default_rng(seed)
    k=.94+.08*np.sin(c[:,1]*7+c[:,0]*5)+.05*(rng.random(len(f))-.5);return M(v,f,np.clip(hexc(ROCK[0])[None]*k[:,None],0,1),wrow(RG,len(v),B),np.zeros(len(f)),34)
def base(rng,ms,h=.52,w=.62,seed=0):
    """постамент: две ступени, тело и карниз"""
    for y,hh,ww in((.08,.10,w+.16),(.22,.07,w+.06),(.22+h*.5,h*.5,w-.05),(.24+h,.055,w+.05)): ms.append(rock(RG,V(0,y,0),(ww,hh,ww),tuple_mix(ROCK[int(rng.integers(3))],rng.uniform(.86,.98)),B,2500+seed*10+int(y*100),turn(rng.uniform(-2,2)),j=.035,bev=.42))
    return .29+h
def moss(ms,rng,at,k=1.):
    for x,y,z,q in at: ms.append(rock(RG,V(x,y,z),(q*k,q*.30*k,q*.8*k),tuple_mix(MOSS,rng.uniform(.8,1.15)),B,int(rng.integers(1e6)),j=.22,sub=1,bev=.9))
def unarm(r,m):
    """убирает оружие героя: всё, что висит на кистях дальше ладони"""
    bad=np.zeros(len(m.v),bool)
    for sd in('.L','.R'): bad|=(m.w[:,r.i('Wrist'+sd)]>.9)&(np.linalg.norm(m.v-r.pos[r.i('Wrist'+sd)],axis=1)>.20)
    k=~bad[m.f].any(1);return M(m.v,m.f[k],m.fc[k],m.w,m.em[k],m.cr[k])
def figure(n,rots,k=1.22,tris=1500,seed=0,extra=None):
    H,Sr=load();m,_=getattr(MH,n)(H,Sr);m=headscale(H,m);m=unarm(H,m);bend(H,m,rots(H) if callable(rots) else rots);m=stoned(m,tris,seed);m.v=m.v*k;m.v[:,1]-=m.v[:,1].min();return m,H
# ---------- кости ----------
def limb(pts,rs,c=BONE,n=6,cr=30): return rod(RG,pts,rs,[c]*(len(pts)-1),B,n,crease=cr)
def smooth(p,n):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(t,p)(np.linspace(0,t[-1],n))
def mammoth():
    """мамонт, вмёрзший в озеро: череп с бивнями и гребень рёбер, сверху снег"""
    s=S();rng=np.random.default_rng(2600);c=0xEADFC8;c2=0xC9B899
    ms=[sculpt(RG,[ell((0,1.02,.10),(.50,.56,.46),c,B,k=.10),ell((0,1.36,-.06),(.40,.34,.38),c,B,k=.12),cone((0,.86,.42),(0,.40,.72),.30,.22,c,B,k=.14),ell((0,.62,-.10),(.44,.30,.40),c2,B,k=.10),ell((.36,.92,.42),(.16,.17,.18),0x2A2630,B,k=.02,sub=True),ell((-.36,.92,.42),(.16,.17,.18),0x2A2630,B,k=.02,sub=True),
        ell((0,.98,.62),(.13,.17,.16),0x2A2630,B,k=.03,sub=True)],.05,900,noise=.006,nf=8)]
    for sg in(-1,1):
        t=smooth([(sg*.22,.52,.70),(sg*.42,.24,1.15),(sg*.86,.16,1.75),(sg*1.22,.52,2.28),(sg*1.10,1.16,2.58),(sg*.72,1.62,2.52)],13);ms.append(limb(t,[.150-.132*(i/12)**1.5 for i in range(13)],0xF4EBD6,8));ms.append(limb([t[0],t[1]],[.175,.165],c2,8))
    for k in range(6):       # рёбра за черепом, наполовину во льду
        z=-1.0-.52*k;h=1.55-.12*abs(k-1.5);w=.98-.07*abs(k-1.5);ms.append(rock(RG,V(0,h+.02,z),(.13,.17,.19),c2,B,2610+k,j=.12));ms.append(limb([V(0,h+.10,z),V(0,h+.36+.06*(k<3),z-.12)],[.07,.02],c,5))
        for sg in(-1,1):
            if (k,sg) in((4,1),(2,-1)): continue
            ms.append(limb([V(sg*(.08+w*np.sin(x*np.pi*.60)),h*np.cos(x*np.pi*.5)**.8-(.14 if x>.95 else 0),z-.18*x) for x in np.linspace(0,1,7)],[.075,.080,.075,.068,.06,.05,.035],c,6))
    ms.append(limb([V(-1.75,.05,-1.9),V(-1.5,.10,-1.4),V(-1.35,.06,-.8)],[.10,.06,.09],c,6));ms.append(limb([V(1.5,.06,-2.6),V(1.72,.09,-2.1)],[.07,.05],c,6))
    for x,z,q in((0,-.55,.5),(.62,.25,.30),(-.70,-.10,.34),(-1.0,-1.9,.32),(.98,-2.6,.30),(.05,-3.7,.40)): ms.append(rock(RG,V(x,.02,z),(q,.13,q*.8),0xDCEAF6,B,int(rng.integers(1e6)),j=.16,sub=2,bev=.9))
    s.mesh(ms,.6,moss=(0xEEF5FC,.80,4.),dist=.6);return s.save('mammoth0')
# ---------- святыня ----------
RUNE=[((0,.34),(.17,.08)),((.17,.08),(0,-.18)),((0,-.18),(-.17,.08)),((-.17,.08),(0,.34)),((-.055,.08),(.055,.08)),((-.16,-.32),(.16,-.32))]
JOBS=dict(willow0=(willow,),pier0=(pier,),boat0=(boat,),mammoth0=(mammoth,))
def job(n): f,*a=JOBS[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:] or list(JOBS)
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(job,n)) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-1300:])
