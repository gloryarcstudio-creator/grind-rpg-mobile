"""Снаряды: стрелы, болт, пуля и заклинания в полёте. Летят носом к +z, верх +y, камера смотрит сверху и сзади, поэтому широкая сторона у всего лежит плашмя.
Живой огонь на них рисует EmberLit по меткам flame.py (список BURNS). Крутит, разгоняет и подсвечивает землю Game/Fx.cs. missiles.py [имена]"""
import sys
from strikes import *
from strikes import S,V,RG,B
import relics
Z=V(0,0,1);UP=V(0,1,0)
METAL,GLOSS=5.5/255,4.5/255
def add(ms,v,f,tt,stops,rng,crease=30,e=0.,j=.05): m=ramp(skin(np.array(v,float),np.array(f),crease),stops,tt,rng,j);m.em[:]=e;ms.append(m);return m
def tube(ms,P,W,stops,rng,n=6,crease=58,e=0.,flat=1.,up=None,j=.05): v,f,tt=hose(P,W,n,flat,up);return add(ms,v,f,tt,stops,rng,crease,e,j)
def ring(ms,z,r,c,rng,h=.05,e=0.): tube(ms,[Z*(z-h/2),Z*(z-h/5),Z*(z+h/5),Z*(z+h/2)],[r*.72,r,r,r*.72],((0,c),(1,c)),rng,7,30,e)
def plate(P,thick,stops,key,e=0.,mid=None,crease=4):
    """плоская пластина по контуру P (x,z), посередине хребет: верх и низ сходятся к кромке"""
    P=np.array(P,float);n=len(P);c=np.array(P.mean(0) if mid is None else mid,float);v=np.array([[x,0,z] for x,z in P]+[[c[0],thick,c[1]],[c[0],-thick,c[1]]]);f=[]
    for i in range(n): j=(i+1)%n;f+=[[i,j,n],[j,i,n+1]]
    f=[q if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])[1]*(1 if k%2==0 else -1)>0 else q[::-1] for k,q in enumerate(f)];m=solid(RG,v,f,0xFFFFFF,B,0,crease);t=key(v)[m.f];X=[q[0] for q in stops];C=np.array([hexc(q[1]) for q in stops]);m.cc=np.clip(np.stack([np.interp(t,X,C[:,i]) for i in range(3)],-1),0,1);m.em[:]=e;return m
def turned(m,a,axis=Z):
    r=R.from_rotvec(np.asarray(axis,float)*a);m.v=r.apply(m.v);return m
def vane(ms,rng,z0,L,wide,cols,n=5,turns=(0,2.094,4.189),tip=None,skew=.10):
    """оперение: три пера из косых зубцов, у древка тёмный стержень"""
    for a in turns:
        for i in range(n):
            q=i/(n-1);w=wide*(.62+.55*np.sin(np.pi*(.18+.62*q)))*rng.uniform(.94,1.05);z=z0+L*q;h=L/n*1.12;c=cols[i%len(cols)] if tip is None or i<n-1 else tip
            P=np.array([[.012,z],[.012,z+h],[w,z+h*.62-skew],[w*1.02,z-skew]]);m=plate(P,.010,((0,mixed(c,.62)),(.35,c),(1,mixed(c,1.18))),lambda v,w=w:np.abs(v[:,0])/w,mid=(w*.5,z+h*.45-skew*.5));ms.append(turned(m,a))
def mixed(c,k): q=np.clip(hexc(c)*k,0,1)*255;return (int(q[0])<<16)|(int(q[1])<<8)|int(q[2])
def broad(ms,z,L,w,cols,e=0.,barb=.34,thick=.030,both=True):
    """листовидный наконечник с усами и хребтом"""
    P=[(0,z+L),(w*.42,z+L*.62),(w,z+L*.12),(w*.92,z-L*barb),(w*.30,z+L*.02),(0,z-L*.10),(-w*.30,z+L*.02),(-w*.92,z-L*barb),(-w,z+L*.12),(-w*.42,z+L*.62)];key=lambda v:np.clip(np.abs(v[:,1])/thick,0,1)
    m=plate(P,thick,cols,key,e,(0,z+L*.22));ms.append(m)
    if both: ms.append(turned(plate([(x*.62,y) for x,y in P],thick*.8,cols,key,e,(0,z+L*.22)),np.pi/2))
STEEL=((0,0xF7FBFF),(.55,0xB9CBDC),(1,0x6F859E));IRON=((0,0xD8E4F0),(.5,0x7C8CA2),(1,0x3C485C))
def done(name,ms): s=S();s.mesh(ms,.12);return s.save(name,1.)
# ---------- стрелы ----------
def lisa():
    """стрела Лисы: ясеневое древко, стальной лист, рыжее перо с белым кончиком, как лисий хвост"""
    rng=np.random.default_rng(3431);ms=[]
    tube(ms,[Z*z for z in(-.60,-.30,.05,.42)],[.024,.029,.029,.024],((0,0x7A4E2A),(.5,0xC08A50),(1,0x9A6636)),rng,6)
    broad(ms,.44,.30,.098,STEEL,METAL);ring(ms,.415,.045,0xE8B440,rng,.05,METAL);ring(ms,.35,.036,0x3E7A3A,rng,.07)
    vane(ms,rng,-.56,.30,.112,(0xE8662A,0xF28A3C),5,tip=0xE8662A);vane(ms,rng,-.62,.05,.095,(0xFFF3E0,),2,skew=.06);ring(ms,-.62,.034,0x5A3820,rng,.05);ring(ms,-.20,.034,0x3E7A3A,rng,.05)
    return done('shot_lisa',ms)
def klyk():
    """болт Клыка: короткий, тяжёлый, четырёхгранное железное жало, жёсткое красное перо"""
    rng=np.random.default_rng(3432);ms=[]
    tube(ms,[Z*z for z in(-.44,-.20,.05,.26)],[.034,.042,.042,.036],((0,0x2C2A30),(.5,0x5A4A40),(1,0x39343A)),rng,6)
    tube(ms,[Z*.24,Z*.30,Z*.36,Z*.62],[.040,.088,.080,.003],((0,0x4A586C),(.3,0x8FA2B8),(.6,0xD4E0EC),(1,0xFFFFFF)),rng,4,6,METAL)
    for a in range(4): d=V(np.cos(a*np.pi/2),np.sin(a*np.pi/2),0);tube(ms,[Z*.34+d*.045,Z*.27+d*.11,Z*.17+d*.150],[.026,.022,.002],((0,0x7C8CA2),(1,0xF0F6FC)),rng,4,6,METAL)
    ring(ms,.215,.056,0xD89A34,rng,.05,METAL);ring(ms,.02,.050,0x8E9CB0,rng,.05,METAL);ring(ms,-.14,.048,0x8E9CB0,rng,.04,METAL)
    vane(ms,rng,-.42,.24,.115,(0xC8382C,0x9A2620),4,turns=(0,np.pi/2,np.pi,3*np.pi/2),tip=0xE8543C,skew=.05);ring(ms,-.45,.044,0x2A262C,rng,.05)
    return done('shot_klyk',ms)
FIRE=((0,0xFFE070),(.30,0xFFB02A),(.65,0xFF7418),(1,0xE8380C))
def blaze(ms,rng,c,ax,h,w,twist=0.,cols=FIRE,K=7,n=6,e=1.,bow=.55):
    """язык огня назад: вздутая у корня трубка, к концу острая, слегка закручена вокруг оси полёта"""
    ax=unit(ax);sd=unit(np.cross(ax,V(rng.uniform(-1,1),1,rng.uniform(-.3,.3))));t=np.linspace(0,1,K);P=[]
    for q in t: p=c+ax*h*q+sd*w*bow*np.sin(q*4.4+w*30)*q;P.append(R.from_rotvec(Z*twist*q).apply(p))
    return tube(ms,P,w*np.interp(t,(0,.16,.36,.6,.82,1),(.66,1.,.98,.70,.34,.03)),cols,rng,n,89,e,j=0.)
def imp_archer():
    """горящая стрела беса: обугленное древко, калёное жало, огонь обнимает его и тянется назад"""
    rng=np.random.default_rng(3433);ms=[]
    tube(ms,[Z*z for z in(-.58,-.2,.1,.40)],[.024,.030,.030,.028],((0,0x2A2024),(.6,0x3A2A2A),(1,0x5A2A1C)),rng,5)
    broad(ms,.42,.32,.105,((0,0xFFE9A0),(.5,0xFF9A34),(1,0xB23A1C)),.9,.30);ring(ms,.38,.050,0x3A2C30,rng,.07)
    for k in range(5): a=k*1.2566+.3;d=V(np.cos(a),np.sin(a),0);blaze(ms,rng,Z*.40+d*.03,-Z+d*.24,rng.uniform(.42,.60),.075,.5)
    vane(ms,rng,-.56,.26,.135,(0x6A2A22,0x8E3424),5,tip=0xE86A28)
    return done('shot_imp_archer',ms)
def bonearcher():
    """стрела костяного лучника: кость с шишками, жало из зелёного самоцвета, рваное сизое перо"""
    rng=np.random.default_rng(3434);ms=[]
    tube(ms,[Z*z for z in(-.58,-.50,-.42,-.05,.02,.09,.30,.38,.42)],[.026,.044,.024,.022,.036,.022,.022,.044,.030],BONE_,rng,6,58)
    ms.append(lit_(gem_(Z*.34,Z,.44,.080,rng,((0,0x1C8A5A),(.35,0x46E08C),(.7,0xA8FFC4),(1,0xF4FFF0)),5),.55))
    for a in(0,np.pi): d=V(np.cos(a),np.sin(a),0);tube(ms,[Z*.40+d*.02,Z*.33+d*.10,Z*.20+d*.14],[.024,.022,.002],BONE_,rng,4,10)
    vane(ms,rng,-.54,.28,.135,(0x4C7A6C,0x35584E),5,tip=0x7FB8A0);ring(ms,.40,.040,0x4A3A2A,rng,.04)
    return done('shot_bonearcher',ms)
def voron():
    """пуля Ворона: медный нос, раскалённый след"""
    rng=np.random.default_rng(3435);ms=[]
    tube(ms,[Z*z for z in(.0,.05,.12,.20,.27)],[.052,.062,.060,.044,.004],((0,0x8A4A20),(.4,0xE8923C),(1,0xFFF0C0)),rng,8,58,GLOSS)
    tube(ms,[Z*z for z in(-.95,-.62,-.25,.01)],[.002,.022,.048,.054],((0,0xFF5A12),(.4,0xFF9A2A),(.8,0xFFE28A),(1,0xFFFFFF)),rng,7,89,.96)
    for k in range(3): a=k*2.094;d=V(np.cos(a),np.sin(a),0);tube(ms,[Z*.02+d*.05,Z*-.12+d*.085,Z*-.42+d*.10],[.010,.018,.001],((0,0xFFF0B0),(1,0xFF7A1E)),rng,4,30,.96)
    return done('shot_voron',ms)
# ---------- заклинания ----------
SPIKE=((0,0x1E5CB4),(.30,0x3E9CEC),(.62,0x8CD8FF),(1,0xFFFFFF))
def sever():
    """ледяное копьё Севера: большой кристалл, к нему приросли пять малых, позади осколки"""
    rng=np.random.default_rng(3436);ms=[gem_(-Z*.34,Z,1.08,.135,rng,SPIKE,6)]
    for k in range(5): a=k*1.2566+.3;d=V(np.cos(a),np.sin(a),0);ms.append(gem_(-Z*.10+d*.07+Z*.03*(k%2),-Z*.95+d*.80,.50-.07*(k%2),.070,rng,SPIKE,5))
    for k in range(4): a=k*np.pi/2+.8;d=V(np.cos(a),np.sin(a),0);ms.append(gem_(Z*(.18+.05*(k%2))+d*.09,Z*.8+d*.62,.24,.045,rng,ICE_,4))
    for k in range(5): a=k*2.4;d=V(np.cos(a),np.sin(a),0);ms.append(gem_(-Z*(.62+.10*k)+d*(.10+.02*k),-Z+d*.3,.14-.012*k,.034,rng,ICE_,4))
    for m in ms: m.em[:]=.30
    return done('shot_sever',ms)
def frond(ms,rng,p,d,up,L,W,cols,e,n=5):
    """широкий лист: жилка, изгиб назад, края в зубцах"""
    d=unit(d);up=unit(up-d*(up@d));x=np.cross(d,up);t=np.linspace(0,1,n);C=[p+d*L*q-up*L*.22*q*q for q in t];w=W*np.interp(t,(0,.25,.5,.8,1),(.25,.90,1.,.55,.02));v=[];f=[]
    for i in range(n): z_=1+.16*(i%2);v+=[C[i]-x*w[i]*z_+up*w[i]*.34,C[i],C[i]+x*w[i]*z_+up*w[i]*.34]
    v=np.array(v);k=len(v)
    for i in range(n-1):
        for j in(0,1): a=i*3+j;f+=[[a,a+1,a+4],[a,a+4,a+3]]
    f=np.array([q if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@up>0 else q[::-1] for q in f]);vv=np.vstack([v,v-up*.008]);ff=np.vstack([f,f[:,::-1]+k]);tt=np.tile(np.repeat(t,3),2);m=ramp(skin(vv,ff,25),cols,tt,rng,.05);side=np.tile([1.08,.74,.94],2*n);m.cc=np.clip(m.cc*side[m.f][:,:,None],0,1);m.em[:]=e;ms.append(m)
LEAF=((0,0x2F8A3A),(.45,0x5CC848),(1,0xC8F47A))
def veresk():
    """семя Вереска: светлый бутон в венке из шести широких листьев, позади лиловые лепестки"""
    rng=np.random.default_rng(3437);ms=[]
    tube(ms,[Z*z for z in(-.12,.02,.18,.34,.48)],[.07,.150,.158,.095,.004],((0,0x74E05A),(.4,0xC8FF8E),(1,0xFFFFE8)),rng,7,14,.95)
    for k in range(6): a=k*np.pi/3;d=V(np.cos(a),np.sin(a),0);t=V(-d[1],d[0],0);frond(ms,rng,d*.09+Z*.02,d*.86-Z*(.62+.25*(k%2))+t*.42,Z+d*.3,.52-.08*(k%2),.105,LEAF,.42)
    for k in range(5): a=k*1.2566+.5;d=V(np.cos(a),np.sin(a),0);frond(ms,rng,d*.05-Z*.16,-Z+d*.42,d,.34,.070,((0,0x7A2FC8),(.5,0xC070FF),(1,0xFFD0FF)),.75,4)
    for k in range(3): a=k*2.094;d=V(np.cos(a),np.sin(a),0);ms.append(lit_(gem_(d*.12-Z*(.52+.10*k),-Z,.10,.034,rng,((0,0xD8FF9A),(1,0xFFFFFF)),4),.9))
    return done('shot_veresk',ms)
def crust(ms,rng,r,cols,glow,seed,squash=1.12,cut=.80):
    """ядро: раскалённый шар в корке из тёмных плит"""
    q=trimesh.creation.icosphere(subdivisions=1);g=np.random.default_rng(seed);v=q.vertices*(1+(g.random((len(q.vertices),1))-.5)*.26)*V(r,r,r*squash);m=solid(RG,v*.90,q.faces,0xFFFFFF,B,0,89);m.cc=np.broadcast_to(hexc(glow),(len(m.f),3,3)).copy();m.em[:]=1;ms.append(m)
    for f in q.faces:
        T=v[f];c=T.mean(0)
        if c[2]<-.25*r: continue                         # сзади корки нет, там огонь
        O=(c+(T-c)*(cut+g.uniform(-.08,.06)))*(1+g.uniform(0,.12));I=O*.80;vv=np.vstack([O,I]);ff=[[0,1,2]]
        for j in range(3): n=(j+1)%3;ff+=[[j,j+3,n+3],[j,n+3,n]]
        m=solid(RG,vv,ff,cols[int(g.integers(len(cols)))],B,0,8);m.cc=None;ms.append(m)
def comet(name,seed,k,rock,glow,cols,n,L,twist,e=1.,horns=0):
    """огненный шар: корка, тугой венок языков, за ним длинные пряди, которые скручены полётом"""
    rng=np.random.default_rng(seed);ms=[]
    if rock: crust(ms,rng,.150*k,rock,glow,seed+1)
    else: tube(ms,[Z*z*k for z in(-.12,.02,.14,.22)],[.09*k,.150*k,.125*k,.02*k],((0,cols[1][1]),(.6,cols[0][1]),(1,0xFFFFF0)),rng,8,89,e)
    for q in range(n): a=q*2*np.pi/n+rng.uniform(-.15,.15);d=V(np.cos(a),np.sin(a),0);blaze(ms,rng,d*.10*k+Z*.06*k,-Z+d*.46,rng.uniform(.46,.62)*L*k,.092*k,twist,cols,e=e)
    for q in range(4): a=q*np.pi/2+.4;d=V(np.cos(a),np.sin(a),0);blaze(ms,rng,d*.04*k-Z*.06*k,-Z+d*.10,rng.uniform(.80,1.08)*L*k,.105*k,twist*1.6,cols,9,e=e)
    return ms
COAL=(0x46332E,0x5A4038,0x35272A,0x6B4A3C)
def zola(): return done('shot_zola',comet('zola',3440,1.15,COAL,0xFFC24A,FIRE,7,1.,1.3))
def cinder(): return done('shot_cinder',comet('cinder',3442,1.0,(0x3A2C30,0x4A3634,0x2A2226),0xFF9A34,FIRE,5,.9,.9))
def salamander(): return done('shot_salamander',comet('salamander',3444,.80,None,0,FIRE,5,.95,1.7))
def dragon(): return done('shot_dragon',comet('dragon',3446,1.95,(0x3A2228,0x54303A,0x2A1A22),0xFFD25A,FIRE,9,1.05,1.0))
BLUE=((0,0xF4FCFF),(.25,0xA8E4FF),(.6,0x58B0FF),(1,0x2A62D8))
def spirit():
    """искра духа: светлая капля, кристаллик внутри, голубые пряди вьются следом"""
    rng=np.random.default_rng(3448);ms=comet('spirit',3448,.95,None,0,BLUE,6,.95,1.9)
    for k in range(3): a=k*2.094;d=V(np.cos(a),np.sin(a),0);ms.append(lit_(gem_(d*.15+Z*.04,Z*.5+d,.17,.045,rng,ICE_,4),.8))
    return done('shot_spirit',ms)
DEAD=((0,0xF0FFFC),(.3,0xB0FFE8),(.6,0x54E8C4),(1,0x1E9E8E))
def ghost():
    """плач призрака: лицо из света с тёмными глазами и ртом, позади рваный саван"""
    rng=np.random.default_rng(3449);ms=comet('ghost',3449,1.05,None,0,((0,0xF2FFFC),(.35,0xA8FFF4),(.7,0x64C8DC),(1,0x3A7CA8)),6,.95,.7)
    for x,y,z,a,b in((-.060,.135,.085,.030,.042),(.060,.135,.085,.030,.042),(0,.085,.180,.034,.036)):   # глядит вверх, в камеру
        c=V(x,y,z)*1.05;nn=unit(c-V(0,0,.0));m=rock(RG,c,V(a,b*.9,b)*1.,0x173844,B,5,j=.02,sub=1);m.cc=None;m.em[:]=0;ms.append(m)
    return done('shot_ghost',ms)
def skullshot(name,k,seed):
    """летящий череп: лицом вверх и вперёд, в зелёном пламени"""
    rng=np.random.default_rng(seed);sk=relics.skull0((0,0,0),k,180,True,200,nod=38);ms=list(sk)
    for q in range(7): a=q*.8976;d=V(np.cos(a),np.sin(a),0);blaze(ms,rng,d*.085*k-Z*.04*k,-Z+d*.42,rng.uniform(.46,.62)*k,.085*k,.9,DEAD)
    for q in range(3): a=q*2.094+.4;d=V(np.cos(a),np.sin(a),0);blaze(ms,rng,d*.03*k-Z*.08*k,-Z+d*.08,rng.uniform(.85,1.05)*k,.095*k,1.4,DEAD,9)
    return done(name,ms)
def bonemage(): return skullshot('shot_bonemage',1.25,3450)
def necro(): return skullshot('shot_necro',2.05,3451)
def mara():
    """серп души Мары: два призрачных лезвия сходятся у самоцвета, обух тёмный, кромка светлая. Крутится плашмя, как бумеранг"""
    rng=np.random.default_rng(3452);ms=[];X=(0,.42,1.);C=np.array([hexc(c) for c in(0x4A2C9C,0x5CE8D0,0xF4FFFC)]);n=17
    for sg in(0,np.pi):
        t=np.linspace(0,1,n);r=.05+.43*t**.72;a=sg+2.15*t**1.25;P=np.c_[np.sin(a)*r,0*t,np.cos(a)*r];T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,2],0*t,T[:,0]];N*=np.sign((N*P).sum(1)+1e-9)[:,None];w=np.interp(t,(0,.12,.35,.7,1),(.035,.060,.105,.085,.003));v=[]
        for i in range(n): v+=[P[i]+N[i]*w[i],P[i]+N[i]*w[i]*.10+UP*w[i]*.34,P[i]-N[i]*w[i]*.80,P[i]+N[i]*w[i]*.10-UP*w[i]*.34]
        v=np.array(v);f=[]
        for i in range(n-1):
            for j in range(4): p,q=i*4+j,i*4+(j+1)%4;f+=[[p,q,q+4],[p,q+4,p+4]]
        f=np.array(f);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=v[f].mean(1)-np.repeat(v.reshape(-1,4,3).mean(1)[:-1],8,0)
        if (g*o).sum()<0: f=f[:,::-1]
        m=skin(v,f,6);tt=np.tile([1.,.42,0.,.42],n)[m.f];m.cc=np.stack([np.interp(tt,X,C[:,i]) for i in range(3)],-1);m.em[:]=.80;ms.append(m)
        for k in range(3): i=(5,8,11)[k];tube(ms,[P[i]-N[i]*w[i]*.6,P[i]-N[i]*(w[i]+.05)-T[i]*.05,P[i]-N[i]*(w[i]+.07)-T[i]*.13],[.022,.018,.001],((0,0x4A2C9C),(1,0xB090FF)),rng,4,20,.7)      # шипы на обухе
    q=np.arange(9)*2*np.pi/8;tube(ms,[V(np.cos(a)*.085,0,np.sin(a)*.085) for a in q],[.020]*9,((0,0x7A5AD8),(1,0x7A5AD8)),rng,5,50,.5);m=rock(RG,V(0,.01,0),V(.062,.050,.062),0xA8FFE8,B,3,j=.04,sub=1);m.cc=None;m.em[:]=1;ms.append(m)
    return done('shot_mara',ms)
def cactusman():
    """колючка: зелёная шишка с рёбрами и светлыми иглами, на хвосте розовый цветок"""
    rng=np.random.default_rng(3453);ms=[];n=8;K=(-.24,-.16,-.02,.12,.24,.32);W=(.05,.115,.150,.135,.080,.01);v=[];f=[]
    for z,w in zip(K,W): v+=[V(np.cos(q)*w*(1.12 if i%2==0 else .86),np.sin(q)*w*(1.12 if i%2==0 else .86),z) for i,q in enumerate(np.arange(2*n)*np.pi/n)]
    v=np.array(v);m2=2*n
    for i in range(len(K)-1):
        for j in range(m2): a,b=i*m2+j,i*m2+(j+1)%m2;f+=[[a,b,b+m2],[a,b+m2,a+m2]]
    m=skin(v,np.array(f),30);tone=np.tile([1.,.0],len(K)*n)[m.f];A,B2=hexc(0x8FD25A),hexc(0x2F7A34);m.cc=B2+(A-B2)*tone[...,None];ms.append(m)
    for i in range(1,5):
        for j in range(0,m2,2):
            if (i+j//2)%2: continue
            p=v[i*m2+j];d=unit(V(p[0],p[1],0)+Z*(-.35+.30*i)*.25);tube(ms,[p-d*.01,p+d*.05,p+d*.15],[.015,.011,.001],((0,0xE8C98A),(1,0xFFFFFF)),rng,3,10)
    for k in range(5): a=k*1.2566;d=V(np.cos(a),np.sin(a),0);frond(ms,rng,-Z*.22+d*.02,-Z*.5+d,Z*-1+d*.2,.17,.052,((0,0xFFE08A),(.3,0xFF6AA8),(1,0xFFC0DC)),.25,4)
    return done('shot_cactusman',ms)
def djinn():
    """песчаный вихрь джинна: золотой самоцвет, вокруг него закручены три струи песка"""
    rng=np.random.default_rng(3454);ms=[gem_(-Z*.20,Z,.52,.120,rng,((0,0xC86A14),(.4,0xFFB43A),(.75,0xFFE9A0),(1,0xFFFFFF)),6)];ms[0].em[:]=.8;SAND=((0,0xFFF0BE),(.4,0xF0BE62),(1,0xB07426))
    for k in range(3):                                    # три струи вьются одной воронкой, узкой впереди и широкой сзади
        a=k*2.094;t=np.linspace(0,1,15);P=[V(np.cos(a+q*4.6)*(.13+.15*q),np.sin(a+q*4.6)*(.13+.15*q),.24-1.02*q) for q in t];tube(ms,P,.072*np.interp(t,(0,.15,.45,.8,1),(.06,.70,1.,.62,.03)),SAND,rng,6,50,.45,.6)
        P=[V(np.cos(a+1.+q*4.0)*(.20+.16*q),np.sin(a+1.+q*4.0)*(.20+.16*q),-.05-.80*q) for q in t];tube(ms,P,.034*np.interp(t,(0,.2,.5,.8,1),(.06,.8,1.,.6,.03)),((0,0xFFE0A0),(1,0xE8A040)),rng,4,50,.6)
    for k in range(6): a=k*2.4;z=-.05-.12*k;d=V(np.cos(a),np.sin(a),0);m=rock(RG,d*(.30-.02*k)+Z*z,V(.034,.03,.038),(0xE8B054,0xFFE0A0)[k%2],B,k+3,j=.15,sub=0);m.cc=None;m.em[:]=.3;ms.append(m)
    return done('shot_djinn',ms)
def vikhr():
    """чакрам Вихря: стальное кольцо с шестью крючьями, золотой обод и голубые камни"""
    rng=np.random.default_rng(3455);ms=[];n=24;q=np.arange(n)*2*np.pi/n
    def band(r0,r1,h,cols,e):
        v=[];f=[]
        for a in q: o=V(np.cos(a),0,np.sin(a));v+=[o*r1,o*(r0+r1)/2+UP*h,o*r0,o*(r0+r1)/2-UP*h]
        v=np.array(v)
        for i in range(n):
            for j in range(4): a,b,c,d=i*4+j,i*4+(j+1)%4,((i+1)%n)*4+(j+1)%4,((i+1)%n)*4+j;f+=[[a,c,b],[a,d,c]]
        m=skin(v,np.array(f),12);X=(0,.5,1.);C=np.array([hexc(c) for c in cols]);tt=np.tile([1.,.5,0.,.5],n)[m.f];m.cc=np.stack([np.interp(tt,X,C[:,i]) for i in range(3)],-1);m.em[:]=e
        g=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);c=m.v[m.f].mean(1);o=c*[1,0,1];o=o/np.linalg.norm(o,axis=1)[:,None]*(r0+r1)/2
        if ((c-o)*g).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
        ms.append(m)
    band(.255,.365,.022,(0x7FA8D8,0xC8DCF0,0xFFFFFF),METAL);band(.215,.268,.032,(0xA86A1C,0xE8B23A,0xFFE08A),METAL)
    for k in range(6):
        a=k*np.pi/3;rot=lambda x,z:(np.cos(a)*x-np.sin(a)*z,np.sin(a)*x+np.cos(a)*z);P=[rot(*p) for p in((.335,-.07),(.40,-.06),(.475,.02),(.520,.13),(.440,.085),(.345,.085))]
        ms.append(plate(P,.022,((0,0xFFFFFF),(.5,0xBCD2EA),(1,0x7C9CC6)),lambda v:np.clip(np.abs(v[:,1])/.022,0,1),METAL,rot(.405,.03)))
        if k%2==0: c=V(*np.insert(np.array(rot(.31,.0)),1,.02));m=rock(RG,c,V(.030,.024,.030),0x59C0FF,B,k,j=.05,sub=1);m.cc=None;m.em[:]=.8;ms.append(m)
    return done('shot_vikhr',ms)
ALL=dict(lisa=lisa,klyk=klyk,imp_archer=imp_archer,bonearcher=bonearcher,voron=voron,sever=sever,veresk=veresk,zola=zola,cinder=cinder,salamander=salamander,dragon=dragon,spirit=spirit,ghost=ghost,bonemage=bonemage,necro=necro,mara=mara,cactusman=cactusman,djinn=djinn,vikhr=vikhr)
def one(n):
    try: return ALL[n]()
    except Exception: import traceback;return n+' '+traceback.format_exc()[-700:]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:] or list(ALL)): print(r)
