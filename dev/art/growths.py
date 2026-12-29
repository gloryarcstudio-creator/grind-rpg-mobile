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
def paw(r,p,d,L,W,droop,col,tip,k,b,teeth=3,turn=0.,lift=.10):
    """лапа ели с зубцами, как у елей леса (bough в props.py), но с тёмным низом: молодую ель рубят и видно со всех сторон"""
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross(d,V(0,1,0));x/=np.linalg.norm(x);x=x*np.cos(turn)+V(0,1,0)*np.sin(turn);nn=d*.45+V(0,.85,0);col,tip=hexc(col),hexc(tip)
    ax=lambda t:p+d*L*t*(1-.10*t)+V(0,lift*L*t-droop*L*t**1.7,0);wd=lambda t:W*np.interp(t,[0,.16,.42,.72,1],[.35,.80,1.,.70,.05]);hue_=lambda t,g:(col*(1-g*t*t)+tip*(g*t*t))*k;T=np.linspace(0,1,teeth+2);v=[ax(t)+V(0,.030,0) for t in T];c=[hue_(t,.45)*(.52+.64*t) for t in T];n=[nn]*len(T);f=[]
    for sg in(1,-1):
        o=len(v)
        for j in range(teeth+1):
            t=T[j]+.03;v.append(ax(t)+x*sg*wd(t)*.56-V(0,.02,0));c.append(hue_(t,.30)*(.48+.52*t));n.append(nn+x*sg*.35)
            if j<teeth: t=T[j]+.40;v.append(ax(t)+x*sg*wd(T[j]+.17)-V(0,.045,0));c.append(hue_(min(t,1),.75)*(.88+.46*t));n.append(nn+x*sg*.45)
        for j in range(teeth+1): m=o+2*j;g=[[j,m,j+1]]+([[j+1,m,m+2],[m,m+1,m+2]] if j<teeth else []);f+=[q if sg>0 else q[::-1] for q in g]
    o=len(v);U=(0,.45,1.);v+=[ax(t)-V(0,.03,0) for t in U]+[ax(.42)+x*sg*wd(.42)*.8-V(0,.05,0) for sg in(1,-1)];c+=[col*k*.42]*5;n+=[V(0,-1,0)]*5;f+=[[o,o+1,o+3],[o+1,o+2,o+3],[o+1,o,o+4],[o+2,o+1,o+4]]
    v,f,c,n=np.array(v),np.array(f),np.clip(np.array(c),0,1),np.array(n);n/=np.linalg.norm(n,axis=1)[:,None];return M(v,f,c[f].mean(1),wrow(r,len(v),b),None,30,n[f],c[f])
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
    r=mkrig(dict(Body=(None,(0,0,0)),Trunk=('Body',(0,.34,0)),Mid=('Trunk',(0,1.28,0)),Top=('Mid',(0,2.02,0)),L0=('Trunk',(.10,1.12,0)),L1=('Mid',(-.08,1.66,0)),L2=('Trunk',(-.10,1.12,0)),L3=('Mid',(.08,1.66,0))));rng=np.random.default_rng(11);H=2.95;bk=0x6A4833;o=[]
    base=lambda r,b:[rod(r,[V(0,-.05,0),V(0,.10,0),V(0,.33,0)],[.27,.17,.135],[bk,tuple_mix(bk,1.1)],b,8,crease=30)]+[rod(r,[V(np.cos(a),0,np.sin(a))*.12+V(0,.16,0),V(np.cos(a),0,np.sin(a))*.27+V(0,.05,0),V(np.cos(a),0,np.sin(a))*.42+V(0,-.05,0)],[.075,.05,.012],bk,b,5,crease=30) for a in(.4,1.7,2.9,4.1,5.3)]
    o+=base(r,'Body');o.append(rod(r,[V(0,.31,0),V(0,.70,0),V(0,1.30,0)],[.135,.125,.10],[tuple_mix(bk,1.1),bk],'Trunk',8,crease=30));o.append(rod(r,[V(0,1.26,0),V(0,2.05,0)],[.10,.06],bk,'Mid',6,crease=30));o.append(rod(r,[V(0,2.01,0),V(0,H,.0)],[.06,.012],bk,'Top',5,crease=30))
    o.append(rod(r,[V(0,.328,0),V(0,.336,0)],[.129,.131],0xF0C98C,'Trunk',8,crease=5)) # светлый срез, виден, когда ель лежит
    green=(0x4C9A48,0x5AA84C,0x3F8A44);T=6
    for t in range(T):
        u=t/(T-1);y=.98+(H-1.22)*u;R_=.98*(1-u)**.86+.17;n=int(round(7.6-3.4*u));b='Trunk' if y<1.25 else 'Mid' if y<2. else 'Top';a0=rng.uniform(0,6.28)
        for lay in range(2):
            m=n if lay==0 else max(3,n-1)
            for k in range(m): a=a0+(k+.5*lay)/m*2*np.pi+rng.uniform(-.09,.09);d=V(np.cos(a),0,np.sin(a));L=R_*(1-.26*lay)*(.90+.18*rng.random());o.append(paw(r,V(0,y+.14*lay,0)+d*.04,d,L,.30-.12*u,.62-.12*lay-.14*u,green[rng.integers(3)],0xB2E27A,(.74+.36*u)*(.93+.12*rng.random()+.08*lay),b if lay or t>3 else 'L%d'%((t//2)+(0 if (np.cos(a)>0)==(t<2) else 2)),3 if t<4 else 2,rng.uniform(-.10,.10)))
    q=V(0,H-.12,0)
    for k in range(5): a=k*2*np.pi/5;d=V(np.cos(a),0,np.sin(a));o.append(paw(r,q+V(0,.10,0),d,.19,.09,1.2,green[k%3],0xB2E27A,1.15,'Top',2,0,0))
    o.append(rod(r,[q,q+V(0,.16,0),q+V(0,.30,0)],[.05,.04,.004],0x8FCF62,'Top',5,crease=40))
    # шишки
    for k in range(11):
        u=rng.uniform(.10,.80);a=rng.uniform(0,6.28);y=.98+(H-1.24)*u;R_=(.92*(1-u)**.88+.1)*.82;p=V(np.cos(a)*R_,y-.34*R_-.02,np.sin(a)*R_);b='Trunk' if y<1.25 else 'Mid' if y<2. else 'Top';o.append(rod(r,[p,p-V(0,.05,0),p-V(0,.12,0),p-V(0,.17,0)],[.018,.05,.042,.006],[0xB9793A,0xE09A45,0xC98338],b,6,crease=20))
    m=M.join(o);save('fir',r,m,tree_clips(r,dict(Trunk=1.3,Mid=1.7,Top=2.6),16),H)
    return left('fir',base(RG,B)+[rod(RG,[V(0,.33,0),V(0,.345,0)],[.128,.12],0xF0C98C,B,9),rod(RG,[V(0,.343,0),V(0,.352,0)],[.066,.06],0xD29A58,B,8),solid(RG,[(-.06,.33,-.10),(.07,.33,-.11),(.0,.33,-.05),(.01,.47,-.10)],[[0,1,3],[1,2,3],[2,0,3],[0,2,1]],0xE6B878,B,crease=5)],moss=(0x6A8A3E,.9,2.))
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
    r=mkrig(dict(Body=(None,(0,0,0)),Trunk=('Body',(0,.22,0)),Mid=('Trunk',(0,1.0,0)),ArmL=('Trunk',(.22,.72,0)),ArmR=('Mid',(-.20,1.12,0))));o=[];rng=np.random.default_rng(12);one=lambda b,n:[{b:1.}]*n
    C.barrel(o,[(0,-.05,0),(0,.10,0),(0,.24,0)],[.262,.272,.262],9,.12,2,0,.075,rng,r,one('Body',3),CG);o.append(rod(r,[V(0,.215,0),V(0,.232,0)],[.235,.22],0xD9F0A6,'Body',10,crease=5)) # срез пенька, виден, когда кактус лежит
    Y=[(.20,.258),(.46,.276),(.74,.274),(1.0,.266),(1.28,.254),(1.52,.222),(1.70,.160),(1.80,.090),(1.85,.030),(1.86,.003)];C.barrel(o,[(0,y,0) for y,_ in Y],[q for _,q in Y],9,.12,2,0,.085,rng,r,[{'Trunk':1.}]*3+[{'Trunk':.5,'Mid':.5}]+[{'Mid':1.}]*6,CG);o.append(rod(r,[V(0,.212,0),V(0,.203,0)],[.235,.22],0xD9F0A6,'Trunk',10,crease=5))
    C.barrel(o,[(.18,.72,0),(.36,.71,.015),(.48,.75,.03),(.555,.86,.04),(.57,1.06,.04),(.56,1.25,.04),(.555,1.36,.04),(.552,1.40,.04),(.551,1.402,.04)],[.115,.132,.142,.145,.140,.112,.065,.020,.003],7,.13,2,1,.070,rng,r,one('ArmL',9),CG)
    C.barrel(o,[(-.16,1.12,0),(-.32,1.11,0),(-.43,1.15,0),(-.50,1.26,0),(-.515,1.42,0),(-.505,1.56,0),(-.50,1.64,0),(-.498,1.67,0),(-.497,1.672,0)],[.100,.114,.122,.124,.118,.092,.054,.018,.003],7,.13,2,1,.065,rng,r,one('ArmR',9),CG)
    for p,d,k,b,c in(((0,1.83,.0),(0,1,.15),.180,'Mid',MAG),((.55,1.375,.04),(.1,1,.2),.135,'ArmL',MAG),((-.497,1.645,0),(-.1,1,.2),.128,'ArmR',MAG),((.165,1.56,.12),(.7,.5,.8),.115,'Mid',SUN),((-.15,1.42,.17),(-.6,.3,1),.105,'Mid',SUN),((-.05,1.62,-.18),(-.1,.5,-1),.110,'Mid',MAG),((.10,.80,.255),(.3,.3,1),.100,'Trunk',SUN)): o+=C.bloom(p,d,k,c,8 if k>.13 else 7,k*40,r,b)
    m=M.join(o);save('bloom',r,m,tree_clips(r,dict(Trunk=.8,Mid=1.1,ArmL=1.0,ArmR=1.0),7,idle=4.),1.9)
    ms=[];C.barrel(ms,[(0,-.05,0),(0,.10,0),(0,.23,0)],[.262,.272,.255],9,.12,2,0,.075,np.random.default_rng(12),RG,None,CG);return left('bloom',ms+[rod(RG,[V(0,.225,0),V(0,.24,0)],[.225,.21],0xD9F0A6,B,12),rod(RG,[V(0,.238,0),V(0,.247,0)],[.10,.09],0xB9DC7F,B,8)]+C.bloom((.36,.03,.26),(.2,1,.3),.10,MAG,7))

ALL=['fir','bloom']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(globals()[n]) for n in (sys.argv[1:] or ALL)]: print(q.result())
