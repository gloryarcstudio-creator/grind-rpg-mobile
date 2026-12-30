"""Добыча: молодая ель и цветущий кактус. Медь, лёд, обсидиан и гриб лежат в lodes.py.
Каждая стоит на своём скелете (качается, вздрагивает, падает) и оставляет после себя пенёк env/left_*.
Нижние лапы ели разложены по костям L0..L3: их отрубают по одной (порядок в Game/Thicket.cs)."""
from own import *
from sculpt import wrow
from props import S,RG
from monsters import rock,crystal
import cacti as C
B='Body'
def tint(m,rng,k=.16): m.fc=np.clip(m.fc*(1+(rng.random((len(m.f),1))-.5)*k),0,1);return m
def bough(r,p,d,L,W,col,b,tip=1.25,th=.035):
    """лапа ели: плоский гранёный лист с хребтом, замкнутый, чтобы его было видно с обеих сторон"""
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,V(0,1,0));x/=np.linalg.norm(x);u=np.cross(x,d)
    v=[p,p+d*L*.42+x*W-u*th,p+d*L*.78+x*W*.6-u*th,p+d*L,p+d*L*.78-x*W*.6-u*th,p+d*L*.42-x*W-u*th,p+d*L*.45+u*th*1.2,p+d*L*.45-u*th*2]
    f=[[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6],[1,0,7],[2,1,7],[3,2,7],[4,3,7],[5,4,7],[0,5,7]]
    m=solid(r,v,f,0xffffff,b,crease=30);c=hexc(col);m.fc=np.array([c*k for k in(.86,1.04,tip,tip,1.04,.86,.70,.76,.84,.84,.76,.70)]).clip(0,1);return m
def tree_clips(r,sway,lag,idle=3.6,fall=1.3):
    """деревья: качание, дрожь от удара, падение вперёд с отскоком. sway — на сколько качаются кости, lag — на сколько верхушка отстаёт в падении"""
    def I(u): return (0,0,0),{b:EU(a*s_(u+i*.13),0,a*.7*s_(2*u+i*.2)) for i,(b,a) in enumerate(sway.items())}
    def H(u): k=np.exp(-u*4.2)*np.sin(u*2*np.pi*3.2);return (0,0,0),{b:EU(a*2.6*k,0,a*1.2*k*np.cos(i)) for i,(b,a) in enumerate(sway.items())}
    def D(u):
        t=min(1,u/.72);a=88*t**2.4;v=(u-.72)/.28;a-=9*np.sin(np.pi*min(1,v*1.7)) if v>0 else 0;q={}
        for i,b in enumerate(sway): q[b]=EU(a if i==0 else -lag*i*np.sin(np.pi*t)**1.5+(lag*.8*np.sin(np.pi*min(1,v*1.4)) if v>0 else 0))
        return (0,0,0),q
    return dict(Idle=author(r,idle,I,True),Hit=author(r,.55,H),Death=author(r,fall,D))
def heap_clips(r,parts,idle=3.,fall=1.1,air=.34,breathe=.6):
    """груды: чуть дышат, вздрагивают, разваливаются. parts: кость -> (куда валится, на сколько градусов)"""
    def turn(d,a): a_=np.radians(d);return R.from_rotvec(np.radians(a)*np.array([np.cos(a_),0,-np.sin(a_)]))
    def I(u): return (0,0,0),{b:turn(d,breathe*s_(u+i*.27)) for i,(b,(d,a)) in enumerate(parts.items())}
    def H(u): k=np.exp(-u*4.5)*np.sin(u*2*np.pi*3.5);return (0,.02*abs(k),0),{b:turn(d+90*i,5*k) for i,(b,(d,a)) in enumerate(parts.items())}
    def D(u): return (0,.0,0),{b:turn(d,a*min(1,(max(0,u-.05*i)/(.70-.03*i)))**2.1-7*np.sin(np.pi*np.clip((u-.70)/.24,0,1))) for i,(b,(d,a)) in enumerate(parts.items())}
    return dict(Idle=author(r,idle,I,True),Hit=author(r,.5,H),Death=author(r,fall,D))
def skin(ms,c,p,out=0.):
    """точка на поверхности: луч из c через p до самой дальней грани"""
    c=np.array(c,float);d=np.array(p,float)-c;d/=np.linalg.norm(d);best=0
    for m in ms:
        a=m.v[m.f[:,0]];e=m.v[m.f[:,1]]-a;g=m.v[m.f[:,2]]-a;h=np.cross(d,g);q=(e*h).sum(1);ok=np.abs(q)>1e-9;q=np.where(ok,q,1);t=c-a;u=(t*h).sum(1)/q;w=np.cross(t,e);v=(w@d)/q;k=(g*w).sum(1)/q;ok&=(u>=0)&(v>=0)&(u+v<=1)&(k>0)
        if ok.any(): best=max(best,k[ok].max())
    return c+d*(best+out)
def left(n,ms,moss=None,dist=.4):
    s=S();s.mesh(ms,.6,moss=moss,dist=dist);return s.save('left_'+n)

def fir():
    import conifers as Q;Q.fir();return Q.left_fir()
def mixh(h,k): c=np.clip(hexc(h)*k,0,1);return int(round(c[0]*255))<<16|int(round(c[1]*255))<<8|int(round(c[2]*255))

def flower(r,p,d,k,b,col=0xFF5C9A):
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,V(.3,.1,1));x/=np.linalg.norm(x);y=np.cross(d,x);o=[]
    for lay,(n,L,W,op) in enumerate(((7,.15,.045,.55),(5,.10,.035,1.3))):
        for i in range(n): a=(i+.5*lay)/n*2*np.pi;o.append(bough(r,p,x*np.cos(a)+y*np.sin(a)+d*op,L*k,W*k,col if not lay else mixh(col,1.25),b,1.2,.007*k))
    o.append(rod(r,[p,p+d*.055*k,p+d*.08*k],[.032*k,.030*k,.004],0xFFD24A,b,6,em=.3));return o
def ribbed(r,pts,rs,b,g=0x4E9E4B,n=8):
    """ствол кактуса: рёбра светлее ложбин, колючки на рёбрах"""
    from sculpt import loft,ring
    pts=np.array(pts,float);d=np.gradient(pts,axis=0);R0=[ring(p,max(q,1e-3),n*2,t) for p,q,t in zip(pts,rs,d)]
    for c,p in zip(R0,pts): c[1::2]=p+(c[1::2]-p)*.80
    m=loft(r,R0,g,b,crease=25);cen=np.array([m.v[f].mean(0) for f in m.f]);rng=np.random.default_rng(8);m.fc=np.clip(m.fc*(1+(rng.random((len(m.f),1))-.5)*.14),0,1);o=[m];hi=hexc(0x8FD06A)
    for i,f in enumerate(m.f):
        if i%2==0: m.fc[i]=m.fc[i]*.62+hi*.38
    for c,p,q in list(zip(R0,pts,rs))[1:-1]:
        for v in c[::2]: e=(v-p)/np.linalg.norm(v-p);o.append(solid(r,[v+V(0,.016,0),v+np.cross(e,V(0,1,0))*.014-V(0,.01,0),v-np.cross(e,V(0,1,0))*.014-V(0,.01,0),v+e*.075+V(0,.02,0)],[[0,1,3],[1,2,3],[2,0,3],[0,2,1]],0xF6EBC4,b,crease=5))
    return o
MAG=(0x9C1650,0xE8357F,0xFF86BA);SUN=(0xB8440F,0xF0782A,0xFFBE6A);CG=(0x2F7A48,0x9AD46A)
def bloom():
    """формы отлиты в veins.py: ствол один на две кости, вес делится по высоте"""
    import veins as Z
    from colossi import pour
    r=mkrig(dict(Body=(None,(0,0,0)),Trunk=('Body',(0,.22,0)),Mid=('Trunk',(0,1.0,0)),ArmL=('Trunk',(.22,.72,0)),ArmR=('Mid',(-.20,1.12,0))));rng=np.random.default_rng(12);L,S_=Z.bloom_(r,rng);o=pour([i for _,i in L])
    for (b,_),m in zip(L,o):
        if b=='T': t=np.clip((m.v[:,1]-.86)/.28,0,1);m.w=wrow(r,len(m.v),'Trunk')*(1-t)[:,None]+wrow(r,len(m.v),'Mid')*t[:,None]
    save('bloom',r,M.join(o+S_),tree_clips(r,dict(Trunk=.8,Mid=1.1,ArmL=1.0,ArmR=1.0),7,idle=4.),1.9)
    L,S_=Z.bloomleft(RG,rng);o=pour(L)
    for m in o: m.em[m.em<.05]=0
    return left('bloom',o+S_)

ALL=['fir','bloom']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or ALL: print(globals()[n]())
