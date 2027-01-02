"""Клетки пленников, у каждой земли своя: колья и верёвки, железо на плите, лёд между брёвен, бамбук с навесом, кованый купол, рёбра великана.
Крыша решётчатая, чтобы пленника было видно сверху. Каждая грань на своих костях: прутья отлетают кусками (порядок в Thicket.cs), а после
последнего удара остаётся env/left_cage*. cages.py [номера] собирает только нужные."""
from camps import *
from lodes import on,left
from own import mkrig,author,EU,s_,save
from road import cloth
H=.76;TOP=2.14;MID=1.02;US=(-.51,-.17,.17,.51)
BONES=dict(Body=(None,(0,0,0)),Top=('Body',(0,TOP,0)),F1=('Body',(-.36,1.,H)),F2=('Body',(.36,1.,H)),A1=('Body',(H,1.,.36)),A2=('Body',(H,1.,-.36)),C1=('Body',(-H,1.,.36)),C2=('Body',(-H,1.,-.36)),Back=('Body',(0,1.,-H)))
SIDES=dict(f=('F1','F2',lambda u,y,o:V(u,y,H+o)),a=('A1','A2',lambda u,y,o:V(H+o,y,-u)),c=('C1','C2',lambda u,y,o:V(-H-o,y,-u)),b=('Back','Back',lambda u,y,o:V(u,y,-H-o)))
CORN=[(sx*H,sz*H) for sx in(-1,1) for sz in(-1,1)]
IRO=(0x4E5666,0x3E4452,0x626C7E);BLK=(0x34343E,0x272830,0x474854);WDC=(0x8A5B36,0x7A4E2D,0x9A6A40);BNC=(0xE4D8BE,0xD2C4A4,0xF0E6D0)
def boxy(c,h,col,rot=None): return slat(tuple(c),tuple(h),col,rot if rot is not None else turn(0))
def between(a,b,w,t,col,up=(0,1,0)):
    """полоса между двумя точками: w вдоль up, t поперёк"""
    a,b=V(*a),V(*b);d=unit(b-a);u=unit(V(*up)-d*(V(*up)@d));n=np.cross(d,u);v=np.array([p+u*w*i+n*t*j for p in(a,b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]);return solid(RG,v,[[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7],[0,2,1],[0,3,2],[4,5,6],[4,6,7]],col,B,0,8)
def wob(rng,a,b,r,cols,k=.02,n=6,m=3):
    """кривая жердь"""
    a,b=V(*a),V(*b);c=cols[int(rng.integers(len(cols)))];P=[a+(b-a)*t+(V(*rng.uniform(-k,k,3)) if 0<t<1 else 0) for t in np.linspace(0,1,m)];return rod(RG,P,[r*rng.uniform(.9,1.1) for _ in P],[tuple_mix(c,rng.uniform(.88,1.1)) for _ in P[1:]],B,n,crease=24)
def snapped(rng,p,d,r,col,pale_=HEW[2]):
    """обломанный конец: светлые зубцы"""
    p=V(*p);d=unit(V(*d));x=unit(np.cross(d,V(.3,.1,1)));y=np.cross(d,x);o=[]
    for i in range(4): a=i*1.57+rng.uniform(-.4,.4);q=p+(x*np.cos(a)+y*np.sin(a))*r*.45;o.append(rod(RG,[q-d*.02,q+d*rng.uniform(.07,.17)*(r/.05)**.5+x*rng.uniform(-.02,.02)],[r*.62,.004],[pale_],B,4,crease=6))
    return o
def lock(c,k=1.,col=0xD8A63E,steel=0x59616F):
    c=V(*c);return [boxy(c,(.115*k,.13*k,.05*k),col),boxy(c+V(0,.02,.052)*k,(.022*k,.045*k,.006),0x2A2118),rod(RG,[c+V(x,y,0)*k for x,y in((-.07,.10),(-.07,.22),(0,.28),(.07,.22),(.07,.10))],[.020*k]*5,steel,B,5)]
def bowl(x,z,col=0x7A5638,food=0xC98A4A): q=lambda r,y:np.array([(x+r*np.cos(a),y,z+r*np.sin(a)) for a in np.linspace(0,2*np.pi,9)[:-1]]);return [loft(RG,[q(.06,.0),q(.11,.07),q(.09,.07),q(.07,.04)],[col,tuple_mix(col,1.2),food],B,crease=20)]
def straw(rng,n,y,cols=(0xD8B254,0xC39A3E,0xE6C876),r=.60):
    o=[]
    for _ in range(n): x,z=rng.uniform(-r,r,2);a=rng.uniform(0,3.14);l=rng.uniform(.12,.24);d=V(np.cos(a),rng.uniform(-.06,.10),np.sin(a));o.append(between(V(x,y+rng.uniform(.0,.05),z)-d*l,V(x,y+.02,z)+d*l,.004,.022,cols[int(rng.integers(3))]))
    return o
class Cage:
    """общая сборка: пол, четыре столба, по четыре прута на грань, пояс посередине, решётка сверху"""
    cut_=(.52,.95,.36,.70)
    def __init__(s,i): s.i=i;s.g=np.random.default_rng(70+i)
    def floor(s,rng): return []
    def stub(s,p): return []
    def build(s):
        o={b:[] for b in BONES};g=s.g;fl=lambda:s.floor(np.random.default_rng(5+s.i));o['Body']+=fl()
        for x,z in CORN: o['Body']+=s.post(x,z,TOP+.02,0)
        for k,(b0,b1,P) in SIDES.items():
            for j,u in enumerate(US): o[(b0,b1)[j>1]]+=s.bar(P(u,.10,0),P(u,TOP,0),u,k)
            for b,u0,u1 in((b0,-.74,-.02),(b1,.02,.74)): o[b]+=s.rail(P(u0,MID,.045),P(u1,MID,.045),k)
        o['F2']+=s.lock();o['Top']+=s.top();rng=np.random.default_rng(31+s.i);rest=fl()
        for (x,z),h in zip(CORN,s.cut_): rest+=s.post(x,z,h,1)
        for k,(b0,b1,P) in SIDES.items():
            for u in US:
                if rng.random()<.62: rest+=s.stub(P(u,.08,0),rng.uniform(.10,.34))
        return o,rest+s.litter(rng)
    def lock(s): return lock((.17,MID,H+.10))
    def litter(s,rng): return []
class Forest(Cage):
    def floor(s,rng): return [boxy((-.60+.24*k,.09+rng.uniform(-.01,.01),0),(.112,.035,.80),WDC[k%3],turn(rng.uniform(-2,2))) for k in range(6)]+[wob(rng,(-.86,.04,z),(.86,.04,z),.055,BARK,.01) for z in(-.66,.66)]+straw(rng,26,.14)+bowl(-.42,.40)
    def post(s,x,z,h,br):
        g=np.random.default_rng(int(abs(x*7+z*13+20)*3+br));c=BARK[int(g.integers(4))];T=V(x*(1-.0*h),h,z);m=[bark(rod(RG,[V(x,-.08,z),V(x,h*.5,z)+V(*g.uniform(-.02,.02,3)),T],[.095,.085,.082],[tuple_mix(c,.92),c],B,8,crease=20),g,V(0,1,0),.20,9)]
        return m+(snapped(g,T,(g.uniform(-.3,.3),1,g.uniform(-.3,.3)),.085,c) if br else [tip(g,T+V(0,.10,0),V(0,1,0),.080,.24),bark(rod(RG,[T-V(0,.01,0),T+V(0,.11,0)],[.082,.080],c,B,8,crease=20),g,V(0,1,0),.2,9)])
    def bar(s,a,b,u,k): return [wob(s.g,a,b+V(0,.03,0),.036,(0xB98850,0xA87642,0xC99A5E),.022)]
    def stub(s,p,h): return [wob(s.g,p,p+V(0,h,0),.032,(0xB98850,0xA87642),.0,m=2)]+snapped(s.g,p+V(0,h,0),(s.g.uniform(-.3,.3),1,s.g.uniform(-.3,.3)),.032,0)
    def rail(s,a,b,k):
        o=[wob(s.g,a,b,.040,(0x8A6544,0x7A5638),.012)];d=(b-a)
        for t in(.30,.76): p=a+d*t;n=unit(np.cross(V(0,1,0),d));o.append(rod(RG,[p+(V(0,1,0)*np.cos(q)+unit(d)*.5*np.sin(q))*.062+n*.052*np.sin(q*1.) for q in np.linspace(0,2*np.pi,8)],[.016]*8,ROP,B,4,crease=40))
        return o
    def top(s):
        g=s.g;o=[wob(g,(-.92,TOP,z),(.92,TOP+.02,z),.062,BARK,.012,7) for z in(-H,H)]+[wob(g,(x,TOP+.09,-.92),(x,TOP+.09,.92),.055,BARK,.012,7) for x in(-H,H)]+[wob(g,(x,TOP+.10,-.88),(x,TOP+.10,.88),.036,(0xB98850,0xC99A5E),.02) for x in(-.26,.26)]
        for x,z in CORN: o.append(rod(RG,[V(x+.10*np.cos(q),TOP+.05+.05*np.sin(q*2),z+.10*np.sin(q)) for q in np.linspace(0,2*np.pi,9)],[.022]*9,ROP,B,4,crease=40))
        return o
    def litter(s,rng): return [wob(rng,(.30,.16,.95),(1.02,.05,.62),.036,(0xB98850,),.02),wob(rng,(-.95,.05,.10),(-1.05,.06,.75),.036,(0xA87642,),.02)]
class Quarry(Cage):
    def floor(s,rng):                   # глыба сланца, на ней пёстрый дощатый настил под железными полосами и рваная рогожа
        W=(0xB98A4E,0x5E8E90,0xC9A468,0x8C6A48,0xA8B0AC,0xC07A3C);e=np.arange(11)*2*np.pi/11;M_=lambda k,y:np.c_[.10+.46*k*np.cos(e+.2)*(1+.14*np.sin(e*3)),np.full(11,y)+.008*np.sin(e*4),-.12+.38*k*np.sin(e+.2)*(1+.12*np.sin(e*5+1))]
        o=[rock(RG,V(0,.03,0),(.98,.11,.98),0x6E88A6,B,71,turn(4),j=.05,sub=1,bev=.93)]+[boxy((-.66+.264*k,.135+rng.uniform(-.008,.008),rng.uniform(-.03,.03)),(.124,.030,.80),W[k],turn(rng.uniform(-1.5,1.5))) for k in range(6)]
        o+=[boxy((0,.172,z),(.80,.010,.050),0xB4602E) for z in(-.56,.56)]+[rod(RG,[V(x,.17,z),V(x,.20,z)],[.026,.016],0x5A6272,B,6) for z in(-.56,.56) for x in(-.66,-.13,.40)]
        return o+[loft(RG,[M_(1.,.168),M_(.97,.188),M_(.62,.194),M_(.58,.190)],[0x8E5A34,0xD8BE8C,0xB4543A,0xE2CC9C],B,crease=34)]+[rod(RG,[V(x,.14,z),V(x,.175,z)],[.05,.03],IRO[2],B,6) for x in(-.70,.70) for z in(-.70,.70)]+bowl(.40,.42,0x7A8294)
    def post(s,x,z,h,br):
        g=np.random.default_rng(int(abs(x*7+z*13+20)*3+br));o=[between((x,-.02,z),(x,h,z),.055,.055,IRO[1],(1,0,0))]+[between((x*1.075,y,z*1.075),(x*1.075,y+.07,z*1.075),.03,.03,RUST[0],(1,0,0)) for y in(.12,)]
        if br: return o+[rock(RG,V(x+.03,h+.02,z),(.06,.05,.055),RUST[1],B,5,turn(20),j=.2,sub=0)]
        return o+[rod(RG,[V(x,h-.02,z),V(x,h+.05,z),V(x,h+.10,z),V(x,h+.24,z)],[.09,.10,.06,.004],[IRO[2],0xC98A32,IRO[0]],B,4,crease=8)]
    def bar(s,a,b,u,k): return [rod(RG,[a,b],[.027,.027],IRO[int(s.g.integers(3))],B,6,crease=40)]
    def stub(s,p,h): q=p+V(0,h,0);e=q+V(s.g.uniform(-.12,.12),.06,s.g.uniform(-.12,.12));return [rod(RG,[p,q,e],[.026,.026,.018],IRO[1],B,6,crease=40)]
    def rail(s,a,b,k): d=unit(b-a);n=unit(np.cross(d,V(0,1,0)));n=n if n@(a*V(1,0,1))>0 else -n;return [between(a,b,.055,.014,IRO[0])]+[rod(RG,[a+(b-a)*t+n*.01,a+(b-a)*t+n*.040],[.028,.016],0xC98A32,B,6) for t in(.10,.50,.90)]
    def top(s):
        o=[between((-.84,TOP,z),(.84,TOP,z),.05,.05,IRO[1]) for z in(-H,H)]+[between((x,TOP,-.84),(x,TOP,.84),.05,.05,IRO[1]) for x in(-H,H)]+[between((x,TOP+.03,-H),(x,TOP+.03,H),.012,.045,IRO[0]) for x in(-.26,.26)]+[between((-H,TOP+.05,0),(H,TOP+.05,0),.012,.045,IRO[2])]
        # шахтёрский фонарь на углу
        c=V(-H-.20,TOP-.34,H+.02);return o+[between((-H,TOP+.01,H),(c[0],TOP+.01,c[2]),.02,.02,IRO[1]),rod(RG,[V(c[0],TOP,c[2]),c+V(0,.13,0)],[.010,.010],IRO[2],B,4),lit_(rod(RG,[c-V(0,.09,0),c+V(0,.07,0)],[.065,.065],0xFFC24A,B,6,crease=10),.85),rod(RG,[c+V(0,.06,0),c+V(0,.13,0)],[.095,.02],IRO[1],B,6,crease=10),rod(RG,[c-V(0,.13,0),c-V(0,.09,0)],[.075,.085],IRO[1],B,6,crease=10)]
    def litter(s,rng): return [rod(RG,[V(.95,.05,.2),V(1.02,.06,.7),V(.90,.05,1.0)],[.026]*3,IRO[0],B,6),between((-.98,.05,-.2),(-1.05,.06,.5),.014,.05,IRO[1],(1,0,0))]
class North(Cage):
    D=(0x5A4436,0x4C3A30,0x66503E)
    def floor(s,rng):
        ph=rng.random(8)*6;q=lambda k,y:np.array([(k*(.52+.07*np.sin(3*a+ph[0])+.05*np.sin(7*a+ph[1]))*np.cos(a),y,k*(.50+.07*np.cos(4*a+ph[2]))*np.sin(a)) for a in np.linspace(0,2*np.pi,19)[:-1]])
        return [bark(rod(RG,[V(-.84,.05,z),V(.84,.05,z)],[.085,.085],s.D[k%3],B,7,crease=20),rng,V(1,0,0),.16,7) for k,z in enumerate(np.linspace(-.72,.72,7))]+[loft(RG,[q(1.05,.13),q(1.,.17),q(.6,.185)],[0xB9A98E,0xE6DCC8],B,crease=30)]+bowl(.44,.44)
    def post(s,x,z,h,br):
        g=np.random.default_rng(int(abs(x*7+z*13+20)*3+br));t=V(x,h,z);r=.092;o=[bark(rod(RG,[V(x,-.08,z),t],[r*1.08,r],s.D[1],B,8,crease=20),g,V(0,1,0),.18,9)]
        if br: return o+snapped(g,t,(g.uniform(-.3,.3),1,g.uniform(-.3,.3)),.09,0)+[rock(RG,V(x*1.12,.04,z*1.12),(.18,.09,.17),SNOW1,B,3,j=.06,sub=1,bev=.85)]
        return o+[rod(RG,[t,t+V(0,.05,0),t+V(0,.09,0),t+V(0,.22,0)],[r,r*.62,r*1.05,.03],[0xB23A2C,s.D[2],0xC9955E],B,7,crease=14),rod(RG,[t+V(0,.115,0),t+V(0,.14,0),t+V(.01,.22,0),t+V(.015,.27,0)],[r*.95,r*1.02,r*.55,.004],[SNOW2,SNOW1],B,7,crease=60),rock(RG,V(x*1.12,.04,z*1.12),(.18,.09,.17),SNOW1,B,3,j=.06,sub=1,bev=.85)]
    def ice(s,g,a,b,r):
        a,b=V(*a),V(*b);t=g.uniform(0,1.5);X=(0x8CC8EC,0xC8ECFF,0x74B4E0,0xE4F8FF,0x9AD2F2);P=[a,a+(b-a)*.35,a+(b-a)*.7,b];R_=[r*1.5,r*.95,r*.85,r*1.35];d=unit(b-a);m=loft(RG,[ring(p,q,5,d,t+.2*k) for k,(p,q) in enumerate(zip(P,R_))],[0]*3,B,crease=5);m.fc=np.array([hexc(X[k%5]) for k in range(len(m.f))]);m.em[:]=.16;return m
    def bar(s,a,b,u,k): return [s.ice(s.g,a,b+V(0,.02,0),.044)]
    def stub(s,p,h): q=p+V(0,h,0);return [s.ice(s.g,p,q,.040),rod(RG,[q-V(0,.01,0),q+V(s.g.uniform(-.03,.03),.12,0)],[.050,.004],[0xE4F8FF],B,5,crease=5)]
    def rail(s,a,b,k): return [bark(rod(RG,[a,b],[.046,.046],s.D[2],B,6,crease=20),s.g,unit(b-a),.16,7),between(a+V(0,.048,0),b+V(0,.048,0),.016,.044,SNOW1)]
    def top(s):
        g=s.g;o=[]
        for a,b in(((-.90,TOP,H),(.90,TOP,H)),((-.90,TOP,-H),(.90,TOP,-H))): o+=[bark(rod(RG,[V(*a),V(*b)],[.078,.078],s.D[0],B,7,crease=20),g,V(1,0,0),.16,7),snowcap(g,a,b,.078,.075,9)]
        for x in(-H,H): o+=[bark(rod(RG,[V(x,TOP+.10,-.86),V(x,TOP+.10,.86)],[.062,.062],s.D[2],B,7,crease=20),g,V(0,0,1),.16,7),rock(RG,V(x,TOP+.17,0),(.075,.055,.70),SNOW1,B,9,j=.05,sub=1,bev=.85)]
        o+=[s.ice(g,(x,TOP+.06,-H),(x,TOP+.06,H),.040) for x in(-.26,.26)]
        return o+[icicle((x,TOP-.05,sz*(H+.01)),g.uniform(.12,.30),.028) for x,sz in((-.60,1),(-.34,1),(.02,1),(.36,1),(.60,1),(-.4,-1),(.3,-1))]
    def litter(s,rng): return [s.ice(rng,(.85,.06,.30),(1.10,.06,.72),.05),s.ice(rng,(-1.0,.06,.62),(-.62,.06,1.02),.045)]
class Desert(Cage):
    def floor(s,rng):
        o=[cane(rng,(-.88,.05,z),(.88,.05,z),.050,knots=False)[0] for z in np.linspace(-.74,.74,8)];P=lambda u,v:V(-.60+1.2*u,.115+.008*np.sin(u*9)+.01*np.sin(v*7),-.58+1.16*v)
        return o+[cloth(P,8,4,lambda u,v:(CRIM,SAND,TEAL,SAFF,TEAL,SAND,CRIM,SAFF)[int(u*7.99)],.62,shade=lambda u,v:1.,out=lambda p:V(0,1,0))]+bowl(-.42,.42,0xB4613C,0xE8A02E)
    def post(s,x,z,h,br):
        g=np.random.default_rng(int(abs(x*7+z*13+20)*3+br));sx,sz=np.sign(x),np.sign(z);o=cane(g,(x,-.05,z),(x,h,z),.062)+cane(g,(x+sx*.07,-.05,z-sz*.05),(x+sx*.05,h*(.8 if br else .97),z-sz*.04),.045,knots=False)
        for y in(.30,1.65):
            if y<h: o.append(rod(RG,[V(x+sx*.03+.105*np.cos(q),y+.02*np.sin(q*2),z-sz*.02+.095*np.sin(q)) for q in np.linspace(0,2*np.pi,7)],[.026]*7,ROP,B,3,crease=60))
        return o+(snapped(g,(x,h,z),(g.uniform(-.2,.2),1,g.uniform(-.2,.2)),.055,0,0xF0DCA0) if br else [tusk((x,h-.06,z),(sx*.6,.8,sz*.3),(-sx,.4,0),.42,.050,6)])
    def bar(s,a,b,u,k): return cane(s.g,a,b+V(0,.03,0),.034,knots=False)[:1]
    def stub(s,p,h): return cane(s.g,p,p+V(0,h,0),.032,knots=False)[:1]+snapped(s.g,p+V(0,h,0),(0,1,.1),.032,0,0xF0DCA0)
    def rail(s,a,b,k): return cane(s.g,a,b,.036,knots=False)[:1]+[rod(RG,[a+(b-a)*t+V(0,.062*np.cos(q),0)+unit(b-a)*.03*np.sin(q)+unit(np.cross(V(0,1,0),b-a))*.055*np.sin(q) for q in np.linspace(0,2*np.pi,6)],[.020]*6,CRIM,B,3,crease=60) for t in(.30,.76)]
    def top(s):
        g=s.g;o=[]
        for a,b in(((-.92,TOP,H),(.92,TOP,H)),((-.92,TOP,-H),(.92,TOP,-H)),((-H,TOP+.08,-.90),(-H,TOP+.08,.90)),((H,TOP+.08,-.90),(H,TOP+.08,.90))): o+=cane(g,a,b,.048)
        for x in(-.26,.26): o+=cane(g,(x,TOP+.10,-.86),(x,TOP+.10,.86),.032,knots=False)[:1]
        # полосатый навес закрывает только дальнюю половину
        P=lambda u,v:V(-.90+1.80*u,TOP+.16+.05*np.sin(u*3.14*4)*(1-v)-.10*np.sin(np.pi*u)*np.sin(np.pi*v)-.20*max(0,.14-v)/.14,-1.0+.92*v);o.append(cloth(P,12,3,lambda u,v:(SAFF,SAND)[int(u*11.99)%2],.62,shade=lambda u,v:1.05-.12*np.sin(np.pi*v),out=lambda p:V(0,1,0)))
        return o+mask(g,(0,TOP+.12,H+.06),.78,pitch=0)
    def litter(s,rng): return cane(rng,(.40,.05,1.02),(1.05,.06,.52),.034)+cane(rng,(-1.0,.05,.0),(-.94,.05,.72),.034)
class Forge(Cage):
    def floor(s,rng):                   # базальтовая плита с жаром в жёлобе и ковёр огнепоклонников с золотой каймой
        P=lambda u,v:V(-.56+1.12*u,.150+.010*np.sin(u*9)+.010*np.sin(v*7),-.62+1.24*v);RED,GLD,DRK=0xB8242C,0xE8AC3C,0x5A1A2C
        def dye(u,v):
            a,b=abs(u-.5)*2,abs(v-.5)*2
            return GLD if a>.80 or b>.86 else DRK if a>.62 or b>.74 else RED
        o=[PR.block(rng,(0,.03,0),(.92,.075,.92),0x5C4C5C,.045,.5,turn(2)),boxy((0,.10,0),(.82,.012,.82),0x3A2C36)]
        o+=[lit_(boxy((sg*.69,.112,0),(.055,.012,.78),0xFF7A22),.8) for sg in(-1,1)]+[lit_(boxy((0,.112,sg*.72),(.74,.012,.050),0xFF7A22),.8) for sg in(-1,1)]
        o+=[PR.block(rng,(sg*.69,.118,z),(.070,.024,.050),(0x6E5C6A,0x4A3C48)[k%2],.02,.4,turn(rng.uniform(-14,14))) for sg in(-1,1) for k,z in enumerate((-.46,-.16,.14,.44))]
        F=np.array([(0,.38),(-.17,.34),(-.27,.20),(-.26,.04),(-.17,-.10),(-.19,-.26),(-.06,-.16),(.02,-.46),(.10,-.20),(.20,-.28),(.20,-.08),(.27,.06),(.26,.22),(.16,.34)])   # язык пламени, нашитый на ковёр
        for k_,y,cs in((1.,.176,(0xC8741E,0xF2B63E)),(.58,.186,(0xE07A1E,0xFFDF9A))): o.append(loft(RG,[np.c_[F[:,0]*k_*q,np.full(14,y+dy),(F[:,1]-.08)*k_*q+.05] for q,dy in((1.,-.014),(.97,0),(.5,.004))],[cs[0],cs[1],cs[1]],B,crease=34))
        return o+[cloth(P,11,13,dye,.62,shade=lambda u,v:1.,out=lambda p:V(0,1,0))]+bowl(.42,.42,0x8A5A3A)
    def post(s,x,z,h,br):
        g=np.random.default_rng(int(abs(x*7+z*13+20)*3+br));o=[rod(RG,[V(x,-.02,z),V(x,.14,z),V(x,.20,z)],[.13,.12,.075],[BLK[2],BLK[1]],B,4,crease=8),rod(RG,[V(x,.18,z),V(x,h,z)],[.066,.060],BLK[0],B,6,crease=8)]
        if br: return o+[lit_(rock(RG,V(x,h,z),(.055,.045,.055),0xFF8A3A,B,4,j=.25,sub=0),.7)]
        return o+[rod(RG,[V(x,h-.03,z),V(x,h+.04,z),V(x,h+.09,z)],[.09,.10,.05],[0xC98A32,0xA8702A],B,6,crease=12),rod(RG,[V(x,h+.07,z),V(x*1.03,h+.20,z*1.03),V(x*.99,h+.34,z*.99),V(x*1.02,h+.46,z*1.02)],[.045,.060,.032,.003],[BLK[1],BLK[2],0xFF7A2E],B,5,crease=14)]
    def bar(s,a,b,u,k):
        n=9;P=[a+(b-a)*t for t in np.linspace(0,1,n)];m=loft(RG,[ring(p,.034 if 1<i<n-2 else .030,4,(0,1,0),(i*.8 if 1<i<n-2 else (1.6 if i<=1 else 5.6))) for i,p in enumerate(P)],BLK[0],B,crease=8);m.fc=np.clip(m.fc*(1+(np.arange(len(m.f))%2)[:,None]*.35),0,1);return [m]
    def stub(s,p,h): q=p+V(0,h,0);return [rod(RG,[p,q],[.030,.028],BLK[0],B,5,crease=20),lit_(rod(RG,[q,q+V(.01,.05,0)],[.030,.008],0xFF7A2E,B,5,crease=10),.8)]
    def rail(s,a,b,k): return [between(a,b,.050,.018,BLK[2]),between(a+V(0,.0,0),b,.014,.026,0xC98A32)]
    def top(s):
        o=[between((-.84,TOP,z),(.84,TOP,z),.05,.05,BLK[1]) for z in(-H,H)]+[between((x,TOP,-.84),(x,TOP,.84),.05,.05,BLK[1]) for x in(-H,H)];c=V(0,TOP+.62,0)
        for k in range(8):
            a=k*np.pi/4;x,z=np.cos(a),np.sin(a);m=H/max(abs(x),abs(z));p=V(x*m,TOP+.02,z*m);o.append(rod(RG,[p,p*V(.86,1,.86)+V(0,.30,0),c+V(x*.24,-.08,z*.24),c+V(x*.10,0,z*.10)],[.030,.028,.026,.026],BLK[k%2*2],B,5,crease=30))
        return o+[rod(RG,[c+V(.13*np.cos(q),0,.13*np.sin(q)) for q in np.linspace(0,2*np.pi,9)],[.034]*9,0xC98A32,B,5,crease=30),rod(RG,[c+V(0,.02+.09*np.sin(q),.09*np.cos(q)) for q in np.linspace(-.4,np.pi+.4,8)],[.022]*8,BLK[2],B,5,crease=30)]
    def lock(s): return lock((.17,MID,H+.11),1.05,0xC98A32,BLK[2])
    def litter(s,rng): return [rod(RG,[V(.92,.05,.1),V(1.05,.07,.5),V(.92,.05,.9)],[.028]*3,BLK[2],B,5),lit_(rock(RG,V(-.96,.05,.50),(.05,.03,.05),0xFF6A26,B,6,j=.3,sub=0),.6)]
class Grave(Cage):
    """грудная клетка великана: рёбра сходятся к хребту, спереди и сзади кости, на хребте рогатый череп"""
    ZS=(.60,.30,0,-.30,-.60)
    def floor(s,rng):                   # старая плита из шести камней, фиолетовое рваное покрывало и зелёные огарки
        e=np.arange(13)*2*np.pi/13;M_=lambda k,y:np.c_[-.04+.50*k*np.cos(e)*(1+.12*np.sin(e*4)),np.full(13,y)+.008*np.sin(e*3),-.14+.40*k*np.sin(e)*(1+.14*np.sin(e*5+1))];L=(0xA79CC4,0x8A80AC,0xB8B0CC,0x9890B8)
        q=[(1.7*np.pi*t,.05+.20*t) for t in np.linspace(0,1,13)];sp=rod(RG,[V(-.04+np.cos(a)*r*1.15,.212,-.14+np.sin(a)*r) for a,r in q],[.016]*13,0xE8C870,B,4,crease=14)
        o=[rock(RG,V(0,.00,0),(1.0,.10,.98),0x7E76A0,B,73,turn(-5),j=.06,sub=1,bev=.93)]+[PR.block(rng,(-.49+.49*a,.11,-.36+.72*b),(.235,.045,.35),L[(a+b*2+(a==2))%4],.03,.5,turn(rng.uniform(-3,3))) for a in range(3) for b in range(2)]
        o+=[loft(RG,[M_(1.,.158),M_(.97,.190),M_(.80,.198),M_(.76,.200)],[0x3A2054,0xE0B050,0x6E3A9E,0x7E48B0],B,crease=34),sp]
        for x,z,h_ in((.56,.52,.20),(.66,.42,.12),(.48,.62,.09)): o+=[rod(RG,[V(x,.13,z),V(x,.15+h_,z)],[.045,.036],0xF0E8D0,B,7),lit_(rod(RG,[V(x,.15+h_,z),V(x,.20+h_,z),V(x,.28+h_,z)],[.012,.030,.002],0x7CFFB8,B,5),.95)]
        return o+[rock(RG,V(x,.12,z),(r_,.03,r_*.8),0x6E8E4A,B,8+k,j=.25,sub=0) for k,(x,z,r_) in enumerate(((-.80,.66,.14),(.84,-.2,.12),(.60,.82,.10),(-.5,-.84,.14)))]+bowl(-.40,.42,0x5C5A6C,0x8AA64C)
    def rib(s,sg,z,b=1.,col=0):
        P=[V(sg*.66,.02,z*1.02),V(sg*.86,.50,z*1.05),V(sg*.92,1.10,z*1.06),V(sg*.76,1.74,z*1.03),V(sg*.42,2.16,z),V(sg*.05,2.32,z)];n=max(2,int(len(P)*b+.5));return rod(RG,P[:n],[.070,.058,.054,.056,.060,.066][:n],[tuple_mix(BNC[col%3],.72 if k==0 else 1.) for k in range(n-1)],B,6,crease=28,sy=1)
    def build(s):
        o={b:[] for b in BONES};g=s.g;fl=lambda:s.floor(np.random.default_rng(5+s.i));o['Body']+=fl();rest=fl()
        for sg,a,b in((1,'A1','A2'),(-1,'C1','C2')):
            for k,z in enumerate(s.ZS): o['Body' if k in(0,4) else a if k<3 else b].append(s.rib(sg,z,1.,k));rest+=[s.rib(sg,z,(.5,.34,.67,.34,.5)[(k+(sg>0))%5],k)]
            for bn,z0,z1 in((a,.66,.02),(b,-.02,-.66)): o[bn].append(between((sg*.95,MID,z0),(sg*.95,MID,z1),.04,.015,0x3E4452))
        for bn,bs,sz in((('F1','F2'),(-.51,-.17,.17,.51),1),(('Back','Back'),(-.45,0,.45),-1)):
            for j,u in enumerate(bs): o[bn[j>1]]+=bonerod((u,.14,sz*.70),(u*.92,1.86-abs(u)*.5,sz*.70),.034,BNC[j%3])
            for q,(u0,u1) in enumerate(((-.80,-.02),(.02,.80))): o[bn[q]].append(between((u0,MID,sz*.75),(u1,MID,sz*.75),.045,.016,0x3E4452))
        for u in(-.51,.17): rest+=bonerod((u,.14,.70),(u,.34,.72),.032,BNC[0])[:3]
        t=o['Top'];t.append(rod(RG,[V(0,2.30,.80),V(0,2.38,.40),V(0,2.40,0),V(0,2.38,-.40),V(0,2.28,-.84)],[.050,.062,.066,.062,.030],BNC[1],B,7,crease=30))
        for k,z in enumerate(np.linspace(.62,-.62,7)): t.append(rod(RG,[V(0,2.38,z),V(0,2.52,z-.03),V(0,2.60,z-.08)],[.062,.040,.004],[BNC[2],BNC[0]],B,5,crease=16))
        t+=skull((0,2.20,.86),1.25,0,BNC[0],1.4,0x7CFF8E);o['F2']+=s.lock()
        return o,rest+bonerod((.55,.06,1.04),(1.06,.07,.66),.034)+bonerod((-1.04,.06,.2),(-1.0,.07,.78),.032)
    def lock(s): return lock((.17,MID,.84),1.,0x7C8A7A,0x3E4452)
KINDS=(Forest,Quarry,North,Desert,Forge,Grave)
def cage(i):
    r=mkrig(BONES);o,rest=KINDS[i](i).build();m=M.join([q for b,ms in o.items() for q in on(r,ms,b)])
    def hit(u): k=np.exp(-u*4.5);return (0,0,0),dict(Body=EU(3.2*k*s_(u*2.5),0,2.6*k*s_(u*3.5)),Top=EU(0,1.6*k*s_(u*4),2.*k*s_(u*5)))
    def fall(u): return (0,-.3*u,0),{}
    C=dict(Idle=author(r,1.,lambda u:((0,0,0),{}),True),Hit=author(r,.5,hit),Death=author(r,.4,fall));return save(f'cage{i}',r,m,C,2.5),left(f'cage{i}',rest),len(m.f)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(cage,int(n)) for n in (sys.argv[1:] or range(6))]: print(q.result())
