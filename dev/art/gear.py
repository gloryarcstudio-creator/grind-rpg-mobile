"""Снаряжение Искры: оружие, шлемы, щиты. Каждая вещь лежит в осях своей кости, игра вешает её на эту кость.
Файлы: env/gear_ИМЯ (оружие в правой руке), env/gear_ИМЯ_l (в левой), сундук env/hoard, его крышка hoard_lid и содержимое hoard_loot.
gear.py [look ПАПКА]: look собирает Искру с каждым набором одной моделью, чтобы посмотреть через view.js, и вещи прямо для значков.
gear.py fits ПАПКА [герои]: каждый герой в каждом шлеме."""
from make_heroes import *
import props
import helms
from helms import HELMETS,flame
from arms import WEAPONS,lining
from props import S
STEEL,DARK,GOLD,WOOD,LEATHER=0xC6D0DC,0x5A6474,0xF0B63C,0x8A5A34,0x7A4A2A
rg=lambda c,r,n=12,sy=1.,t=None,ph=0: (np.c_[np.cos(np.arange(n)*2*np.pi/n+ph)*r,np.zeros(n),np.sin(np.arange(n)*2*np.pi/n+ph)*r*sy]@(t.as_matrix().T if t is not None else np.eye(3)))+V(*c)
# --- щиты: рука в покое вытянута вбок, наружу смотрит верх предплечья, верх щита к локтю
SC=V(.505,1.50,.035);SX,SY,SN=V(0,0,1),V(-1,0,0),V(0,1,0);SB='LowerArm.L'
sp=lambda x,y,n=0.: SC+SX*x+SY*y+SN*n
def disc(H,rs,col,n=16,em=0,crease=30,c=(0,0),cap=True,k=1.): return loft(H,[np.array([sp(c[0]+np.cos(a)*r*k,c[1]+np.sin(a)*r,h) for a in -np.arange(n)*2*np.pi/n]) for r,h in rs],col,SB,cap=cap,em=em,crease=crease)
round_=lambda r,n=16: [(np.cos(a)*r,np.sin(a)*r) for a in np.arange(n)*2*np.pi/n]
def boards(H):
    o=lining(H,sp,round_(.262),SB,(0x7C5230,0x6C4628,0x875A36),-.012,1.,5);r=.277
    for i in range(5):
        x=(i-2)*.105;w=.050;h=lambda q:np.sqrt(r*r-q*q)*.99;c=[0x9A6A3E,0x8A5A34,0xA87646,0x8F6038,0x9C6C40][i];o.append(loft(H,[np.array([sp(x-w,-h(x-w),n),sp(x,-h(x),n),sp(x+w,-h(x+w),n),sp(x+w,h(x+w),n),sp(x,h(x),n),sp(x-w,h(x-w),n)][::-1]) for n in(-.012,.018)],c,SB,crease=15))
    n=18;o.append(loft(H,[np.array([sp(np.cos(a)*q,np.sin(a)*q,h) for a in -np.arange(n)*2*np.pi/n]) for q,h in((.262,-.016),(.298,-.016),(.298,.03),(.262,.03),(.262,-.016))],0x6E7886,SB,cap=False,crease=30))
    o.append(disc(H,[(.10,.016),(.098,.03),(.075,.062),(.03,.082)],[0x7E8896,STEEL,0xDDE5EE],12))
    for i in range(8): a=i*np.pi/4+.2;o.append(disc(H,[(.017,.028),(.012,.042)],0xDDE5EE,6,c=(np.cos(a)*.28,np.sin(a)*.28)))
    return o
def slab(H):
    hexa=lambda k,n,ks=1.: np.array([sp(x*k,y*k*ks,n) for x,y in((-.17,.33),(-.27,.17),(-.255,-.12),(-.0,-.36),(.255,-.12),(.27,.17),(.17,.33))]);o=[*lining(H,sp,((-.17,.33),(-.27,.17),(-.255,-.12),(0,-.36),(.255,-.12),(.27,.17),(.17,.33)),SB,(0x6E4A30,0x7C5638,0x634229),-.024,.86,6,nail=0xAEB8C6),loft(H,[hexa(.94,-.022),hexa(1,-.005),hexa(1,.03),hexa(.88,.058)],[0x5E6672,0x7C8694,0x8E98A6],SB,crease=12)]
    o.append(loft(H,[hexa(.70,.052),hexa(.66,.066)],0x6A7380,SB,crease=12))
    for a,b_ in(((-.0,.17),(-.10,.03)),((-.10,.03),(0,-.02)),((0,-.02),(.10,.03)),((.10,.03),(0,.17)),((0,-.02),(0,-.19))):
        p0=sp(*a,.068);p1=sp(*b_,.068);d=p1-p0;L=np.linalg.norm(d);d/=L;o.append(loftbox(H,(p0+p1)/2+SN*.004,L/2+.012,.015,.008,0xFFB23E,SB,em=1,ax=(d,np.cross(SN,d),SN)))
    rng=np.random.default_rng(4)
    for x,y in((-.21,.2),(.21,.2),(-.2,-.1),(.2,-.1),(0,-.27)): o.append(props.rock(H,sp(x,y,.045),(.055,.03,.055),0x9AA5B3,SB,int(rng.integers(99))))
    o.append(props.rock(H,sp(.13,.30,.04),(.05,.03,.04),0x6FA05A,SB,3));o.append(props.rock(H,sp(-.24,.03,.04),(.035,.025,.05),0x6FA05A,SB,9));return o
def shell(H):
    o=[*lining(H,sp,round_(.270),SB,(0x3F6E8E,0x4C7F9F,0x376380),-.014,.95,6,0x24405C,0xDDF1FA,0x5E93B4),disc(H,[(.285,-.01),(.30,.01),(.27,.045),(.2,.095),(.10,.125),(.02,.132)],[0x3C7FA8,0x6FC4E4,0x57B0D8,0x7FD2EE,0xA6E6F8],10,crease=14,k=.94),disc(H,[(.268,-.02),(.325,-.014),(.322,.022),(.280,.030)],0xE8FBFF,20,cap=False,k=.94)]
    for i in range(6): a=i*np.pi/3+.52;c=sp(np.cos(a)*.185,np.sin(a)*.195,.085);d=SN+(SX*np.cos(a)+SY*np.sin(a))*.75;o.append(crystal(H,c,d,.15,.036,0xD6F7FF,SB,5,em=.45,mid=.25))
    o.append(crystal(H,sp(0,0,.11),SN,.2,.05,0xE9FCFF,SB,6,em=.55,mid=.22));return o
def mirror(H):
    o=[*lining(H,sp,round_(.245),SB,(0x8A5A2C,0x9C6A34,0x7C4E26),-.018,.96,6,0x7A2230,0xFFD35A,0x1F8F8A),disc(H,[(.255,-.016),(.29,-.01),(.29,.024),(.235,.034),(.232,.02)],[0xC98A28,GOLD,0xFFD35A,0xD9952A],20,cap=True),disc(H,[(.236,.018),(.225,.028),(.12,.046),(.02,.05)],[0x7FE0E8,0xB6F4F4,0xF2FFFF],16,em=.6,crease=60)]
    for i in range(12): a=i*np.pi/6;d=SX*np.cos(a)+SY*np.sin(a);o.append(crystal(H,sp(np.cos(a)*.275,np.sin(a)*.275,.006),d,.12 if i%3==0 else .075,.03,0xFFD35A if i%3 else 0xFFB02E,SB,4,em=0,mid=.2))
    for i in range(4): a=i*np.pi/2+np.pi/4;o.append(disc(H,[(.028,.028),(.02,.05)],0xE0402E,8,em=.35,c=(np.cos(a)*.262,np.sin(a)*.262)))
    return o
def scales(H):
    """щит из чешуи Огнекрыла: ряды пластин, когти по краям, в середине горит драконий глаз"""
    out=((-.16,.345),(-.275,.20),(-.265,-.06),(-.17,-.25),(0,-.40),(.17,-.25),(.265,-.06),(.275,.20),(.16,.345),(0,.29));sh=lambda k,n: np.array([sp(x*k,y*k,n) for x,y in out])
    o=[*lining(H,sp,out,SB,(0x4E1E20,0x5E2624,0x43191C),-.026,.84,6,0x2A1014,0xFFB23E,0x8F2F22),loft(H,[sh(.95,-.024),sh(1,-.008),sh(1,.024),sh(.92,.036)],[0x35141A,0x4E1A1E,0x5E2224],SB,crease=14)]
    inside=lambda x,y: abs(x)<=(.245 if y>-.06 else .245*(1-(-.06-y)/.36)) and y<=.30
    k=0
    for row in range(8):
        y=.262-row*.088
        for i in range(-3,4):
            x=(i+(.5 if row%2 else 0))*.094
            if not inside(x,y) or (x*x+(y-.02)**2)**.5<.085: continue
            w,h=.052,.066;hh=.040+.014*(1-abs(x)/.27);c=(0xB4381F,0xC9472A,0xA02E1C)[(row*2+i)%3]
            q=lambda t,n:np.array([sp(x+a*w*t,y+b_*h*t,n-(.012 if b_>0 else 0)) for a,b_ in((-.75,.7),(-.95,.0),(0,-1.15),(.95,.0),(.75,.7))][::-1]);o.append(loft(H,[q(1,hh-.012)[::-1],q(.9,hh+.008)[::-1],q(.35,hh+.020)[::-1]],[0x6A1C1A,c],SB,crease=16));k+=1
    n=14;ring_=lambda rx,ry,h: np.array([sp(np.cos(a)*rx,.02+np.sin(a)*ry,h) for a in -np.arange(n)*2*np.pi/n])
    o.append(loft(H,[ring_(.112,.088,.03),ring_(.108,.084,.066),ring_(.082,.060,.074),ring_(.078,.056,.060)],[0xE9A83A,0xFFC95A,0xC9832A],SB,cap=False,crease=30))
    o.append(loft(H,[ring_(.082,.060,.054),ring_(.060,.044,.082),ring_(.020,.014,.094)],[0xFF7A1E,0xFFC23C],SB,em=1,crease=60))
    o.append(loft(H,[np.array([sp(np.cos(a)*.015*t,.02+np.sin(a)*.044*t,h) for a in -np.arange(6)*np.pi/3]) for t,h in((1,.080),(1,.0965),(.5,.100))],0x2A0E10,SB,crease=20))
    for x,y,a,L in((-.255,.235,125,.15),(.255,.235,55,.15),(-.27,.03,175,.12),(.27,.03,5,.12),(-.205,-.20,215,.12),(.205,-.20,-35,.12),(0,-.385,-90,.13)):
        d=SX*np.cos(np.radians(a))+SY*np.sin(np.radians(a));c=sp(x*.97,y*.97,.012);o.append(rod(H,[c,c+d*L*.5+SN*.018,c+d*L+SN*.055],[.030,.021,.002],[0x7A4A36,0xF1DDB8],SB,6))
    return o
def tomb(H):
    """надгробный щит: каменная плита с округлым верхом, замшелая и треснутая, на ней череп, крылья и светящиеся руны"""
    a=np.linspace(np.pi,0,9);out=[(np.cos(t)*.245,.150+np.sin(t)*.215) for t in a]+[(.250,-.10),(.232,-.30),(.120,-.345),(-.02,-.315),(-.135,-.350),(-.238,-.29),(-.250,-.10)]
    sh=lambda k,n,dy=0.:np.array([sp(x*k,(y-.01)*k+.01+dy,n) for x,y in out]);o=[*lining(H,sp,out,SB,(0x4A3A34,0x57453C,0x3E302C),-.026,.84,6,0x2C2636,0xC2AF8E,0x48336A),loft(H,[sh(.95,-.024),sh(1,-.008),sh(1,.030),sh(.93,.050)],[0x5C625F,0x7C827F,0x8E9490],SB,crease=14),loft(H,[sh(.80,.046),sh(.77,.058)],0x747A78,SB,crease=14)]
    c=(0,.135);q=lambda x,y,h:sp(c[0]+x,c[1]+y,h)
    o.append(sculpt(H,[ell(q(0,.018,.066),(.078,.030,.072),0xE9DCC0,SB,k=.02),ell(q(0,-.058,.062),(.046,.026,.044),0xC2AF8E,SB,k=.02)]+[ell(q(s*.030,.004,.094),(.021,.020,.022),0x241C22,SB,k=.004,sub=True) for s in(-1,1)]+[ell(q(0,-.030,.092),(.009,.018,.013),0x241C22,SB,k=.003,sub=True)],.0135,300))
    for s in(-1,1):
        o.append(disc(H,[(.015,.080),(.012,.092)],0x7CFF8E,6,em=1,c=(c[0]+s*.030,c[1]+.004)))
        for i in range(4): a0=np.radians(28-25*i);d=SX*(s*np.cos(a0))+SY*np.sin(a0);b0=q(s*.070,.012-.024*i,.058);L=.120-.018*i;o.append(rod(H,[b0,b0+d*L*.55+SN*.010,b0+d*L],[.016,.017,.003],[0xA0A5A0,0xB6BBB4],SB,5,crease=20))
    for i in range(-1,2): o.append(rod(H,[q(i*.020,-.078,.082),q(i*.020,-.098,.076)],[.008,.004],0xFBF3DE,SB,4))
    LN=([(0,-1.),(-.9,-.35),(-.95,.15),(-.35,.5),(-.2,1.05),(.5,.6),(.45,.2),(.9,.4),(1.,-.25),(0,-1.)],[(-1.1,0),(-.45,.6),(.45,.6),(1.1,0),(.45,-.6),(-.45,-.6),(-1.1,0)],[(.15,0),(.1,.3),(-.35,.3),(-.55,-.05),(-.25,-.5),(.4,-.6),(.95,-.2),(.9,.45),(.3,.85)],[(-1.,.55),(-.5,.8),(0,.5),(.5,.2),(1.,.45),(1.,-.35),(.5,-.6),(0,-.3),(-.5,0),(-1.,-.25),(-1.,.55)])
    RN=[[(*p,*q) for p,q in zip(l[:-1],l[1:])] for l in LN]
    for i,rn in enumerate(RN):       # четыре придуманных знака светятся: огонёк, глаз, спираль, волна; ниже строка надписи, выбитая в камне
        cx,cy=(i-1.5)*.092,-.075
        for x0,y0,x1,y1 in rn: o.append(rod(H,[sp(cx+x0*.026,cy+y0*.044,.061),sp(cx+x1*.026,cy+y1*.044,.061)],[.0068,.0068],0x7CFF8E if i%2 else 0x3FE07A,SB,4,em=1))
    for y,xs in((-.165,((-.15,-.07),(-.05,.03),(.05,.15))),(-.205,((-.12,-.02),(.0,.05),(.07,.12)))):
        for a0,a1 in xs: o.append(loftbox(H,sp((a0+a1)/2,y,.058),(a1-a0)/2,.0075,.004,0x3A3E3C,SB,ax=(SX,SY,SN)))
    for (x0,y0),(x1,y1),(x2,y2) in(((.245,.02),(.17,-.005),(.115,.030)),((-.11,-.335),(-.075,-.26),(-.115,-.215))): o.append(rod(H,[sp(x0,y0,.052),sp(x1,y1,.060),sp(x2,y2,.059)],[.010,.008,.002],0x3A3E3C,SB,4))
    for x,y,kx,ky,n_ in((-.215,-.265,.050,.040,3),(-.235,.185,.040,.045,9),(.150,.300,.055,.034,5),(.215,-.225,.036,.046,7)): o.append(props.rock(H,sp(x,y,.038),(ky,.022,kx),0x5E7A42,SB,n_))
    return o
SHIELDS=dict(boards=boards,slab=slab,shell=shell,mirror=mirror,scales=scales,tomb=tomb)
def head(H,m,k=1.16,c=(0,1.55,.01)): m.v=np.array(c)+(m.v-np.array(c))*k;return m
def make(H,n,sd='.R'):
    """вещь в позе привязки и её кость"""
    if n in WEAPONS: return M.join(WEAPONS[n](H,sd)),'Wrist'+sd
    if n in HELMETS: return head(H,M.join(HELMETS[n](H))),'Head'
    return M.join(SHIELDS[n](H)),SB
def static(m,name,strength=.55):
    s=S();s.mesh(m,strength);return s.save(name)
def local(H,m,b): i=H.i(b);m.v=H.rot[i].inv().apply(m.v-H.pos[i]);return m
# --- сундук на карте
def hoard(rich=0):
    """ящик сундука. rich: сундук элиты, крашеный и с камнями"""
    from props import RG,B
    W,D,Hh=.52,.36,.36;w1,w2,ir=(0x6A4FC0,0x5740A6,0xC9D3E6) if rich else (0x9A5F34,0x84502C,0x6B7686);o=[]
    for i in range(3):
        y=.07+i*.115
        o.append(loftbox(RG,V(0,y+.03,0),W-.02,.056,D-.02,w1 if i%2==0 else w2,B))
    o.append(loftbox(RG,V(0,.045,0),W+.03,.045,D+.03,0x342466 if rich else 0x5E3A22,B))
    for s in(-1,1):
        o.append(loftbox(RG,V(s*(W-.09),.2,0),.055,.2,D+.022,GOLD,B));o.append(loftbox(RG,V(s*(W-.09),.2,0),.03,.18,D+.034,0xD9952A,B))
        o.append(rod(RG,[V(s*(W+.0),.27,-.1),V(s*(W+.06),.22,-.09),V(s*(W+.075),.18,0),V(s*(W+.06),.22,.09),V(s*(W+.0),.27,.1)],[.018]*5,ir,B,6))
    o.append(loftbox(RG,V(0,.385,0),W+.02,.028,D+.02,GOLD,B));o.append(loftbox(RG,V(0,.417,0),W-.05,.012,D-.05,0x2A1A14,B))
    if rich:
        for s in(-1,1):
            o.append(crystal(RG,V(s*(W-.09),.2,D+.03),V(0,0,1),.05,.055,0xFF5A6E,B,6,em=.5,mid=.4))
            for z in(-1,1): o.append(loftbox(RG,V(s*(W+.0),.03,z*(D+.0)),.07,.05,.07,GOLD,B)) # ножки
        o.append(loftbox(RG,V(0,.2,D+.0),.2,.1,.018,GOLD,B));o.append(loftbox(RG,V(0,.2,D+.012),.165,.068,.018,0x3B2A78,B))
        o.append(crystal(RG,V(0,.2,D+.02),V(0,0,1),.05,.06,0x66E0FF,B,6,em=.7,mid=.4))
    return M.join(o)
def loot():
    """то, что лежит в сундуке: исчезает, когда его забрали"""
    from props import RG,B
    W,D=.52,.36;o=[loftbox(RG,V(0,.426,0),W-.1,.012,D-.1,0xFFCF5A,B,em=1)];rng=np.random.default_rng(2)
    for i in range(16): c=V((rng.random()-.5)*2*(W-.17),.44+.03*rng.random(),(rng.random()-.5)*2*(D-.15));q=R.from_euler('xyz',rng.random(3)*2-1);o.append(loft(RG,[q.apply(np.c_[np.cos(np.arange(7)*2*np.pi/7)*.055,np.full(7,h),np.sin(np.arange(7)*2*np.pi/7)*.055])+c for h in(-.009,.009)],0xFFD35A,B,em=.35,crease=20))
    for x,z,c in((-.2,.05,0x59C2EA),(.17,-.06,0xE0402E),(.02,.1,0x7BD88F)): o.append(crystal(RG,V(x,.43,z),V(.15,1,.1),.13,.045,c,B,6,em=.6,mid=.45))
    return M.join(o)
def lid(rich=0):
    """крышка: ось петель в нуле, сама крышка впереди неё. rich: с короной из камней по гребню"""
    from props import RG,B
    W,D=.52,.36;o=[];n=7;a=np.linspace(0,np.pi,n)
    arc=lambda x,k=1.,h=.24: np.array([V(x,.0+np.sin(t)*h*k,D+np.cos(t)*D*k) for t in a]+[V(x,-.005,D-D*k),V(x,-.005,D+D*k)])
    for i in range(5): x0=-W+.02+i*(2*W-.04)/5;o.append(loft(RG,[arc(x0+.004,.98),arc(x0+(2*W-.04)/5-.004,.98)],(0x7458CC if i%2 else 0x5F47B2) if rich else 0x9A5F34 if i%2 else 0x87522D,B,crease=25))
    for s in(-1,1): o.append(loft(RG,[arc(s*(W-.09)-.055,1.07),arc(s*(W-.09)+.055,1.07)],GOLD,B,crease=25));o.append(loft(RG,[arc(s*(W-.09)-.03,1.10),arc(s*(W-.09)+.03,1.10)],0xD9952A,B,crease=25))
    o.append(loftbox(RG,V(0,.02,D),W+.02,.026,D+.02,GOLD,B))
    o.append(loftbox(RG,V(0,-.006,D),W-.06,.01,D-.06,0x2E2158 if rich else 0x4A2C1A,B)) # изнанка крышки
    o.append(loftbox(RG,V(0,.005,2*D+.03),.085,.095,.028,0xFFD35A,B));o.append(loftbox(RG,V(0,-.005,2*D+.06),.018,.032,.008,0x2A1A14,B));o.append(rod(RG,[V(0,.02,2*D+.05),V(0,.02,2*D+.066)],[.028,.026],0x2A1A14,B,8))
    if rich:
        for x,h,c in((-.27,.1,0xFFD35A),(0,.17,0x66E0FF),(.27,.1,0xFFD35A)): # гребень
            o.append(loftbox(RG,V(x,.245,D),.07,.03,.09,GOLD,B));o.append(crystal(RG,V(x,.26,D),V(0,1,.0),h,.05,c,B,6,em=.6,mid=.45))
        for s in(-1,1): t=.95;o.append(crystal(RG,V(s*(W-.09),np.sin(t)*.24*1.1,D+np.cos(t)*D*1.1),V(0,np.sin(t),np.cos(t)),.045,.05,0xFF5A6E,B,6,em=.5,mid=.4))
    return M.join(o)
def closed(rich,pile=0):
    """закрытый сундук или горка из трёх: для значков"""
    def one(yaw,at,k=1.):
        top=lid(rich);top.v=E(-6,0,0).apply(top.v)+V(0,.41,-.36);b=M.join([hoard(rich),top]);b.v=E(0,yaw,0).apply(b.v*k)+V(*at);return b
    m=M.join([one(14,(-.57,0,.25)),one(-16,(.57,0,.25)),one(-3,(0,.5,-.42),1.08)]) if pile else one(0,(0,0,0))
    m.v=E(14 if pile else 16,-5 if pile else -24,0).apply(m.v);lo,hi=m.v.min(0),m.v.max(0);m.v=(m.v-(lo+hi)/2)/(hi-lo)[:2].max();m.v[:,1]+=.5;return m
def upright(H,n):
    """вещь прямо, лицом к зрителю: для значка"""
    if n in WEAPONS:
        m,b=make(H,n);g,z,x,_=hand('.R');v=m.v-g;m.v=np.c_[v@x,v@z,v@V(0,1,0)];m.v=R.from_euler('z',-42,degrees=True).apply(m.v)
    elif n in HELMETS: # загривок и подол на значке только мельчат морду, поэтому сзади они подрезаны
        m,b=make(H,n);c=m.v[m.f].mean(1);cut=dict(cap=1.50,bearhood=1.64,icecrown=1.74,sandcrown=1.66,wyrmhelm=1.62,hornskull=1.62)[n];k=~((c[:,1]<1.55+(cut-1.55)*1.16)&(c[:,2]<(.075 if n!='bearhood' else 9)));u,f=np.unique(m.f[k],return_inverse=True)
        m=M(m.v[u],f.reshape(-1,3),m.fc[k],m.w[u],m.em[k],m.cr[k],None if m.nn is None else m.nn[k],None if m.cc is None else m.cc[k])
    else: m,b=make(H,n);v=m.v-SC;m.v=np.c_[-(v@SX),v@SY,v@SN];m.f=m.f
    lo,hi=m.v.min(0),m.v.max(0);m.v=(m.v-(lo+hi)/2)/np.abs(hi-lo)[:2].max();m.v[:,1]+=.5;return m
def job(a):
    H=hrig(human()[1]);n,side=a
    if n=='hoard': return static(hoard(),'hoard')
    if n=='hoard_lid': return static(lid(),'hoard_lid')
    if n=='hoard_loot': return static(loot(),'hoard_loot')
    if n=='elite': return static(hoard(1),'elite')
    if n=='elite_lid': return static(lid(1),'elite_lid')
    m,b=make(H,n,side);return static(local(H,m,b),'gear_'+n+('_l' if n in WEAPONS and side=='.L' else ''))
def sets(a):
    """Искра с набором вещей одной моделью"""
    H,Sx=load();i,out=a;m,s=iskra(H,Sx);m=headscale(H,m);w,h,sh=[list(d)[i] if i>=0 else None for d in(WEAPONS,HELMETS,SHIELDS)];o=[m]
    if w: o.append(make(H,w)[0])
    if w and i%2: o.append(make(H,w,'.L')[0])
    elif sh: o.append(make(H,sh)[0])
    if h: o.append(make(H,h)[0])
    return write_model(f'{out}/set{i}.bytes',H,M.join(o),'human',1.92,s)
def fits(a):
    """герой в чужом шлеме одной моделью: видно, не торчат ли волосы и лицо ли под убором"""
    import stars as ST,hero_defs as HD_
    h,out=a;H,Sx=load()
    if h=='vikhr': H=HD_.held(H,('.R','.L'))
    F=next(f for f in(ST.MH,ST.DE,ST.FI,ST.DD,ST.raven) if hasattr(f,h));m,s=getattr(F,h)(H,Sx);m=headscale(H,m);u=[headscale(H,M.join(HD_.UNDER))] if HD_.UNDER else [];HD_.HAT.clear();HD_.UNDER.clear()
    for n in HELMETS: write_model(f'{out}/{h}_{n}.bytes',H,M.join([helms.tuck(H,M.join([m]+u),n),make(H,n)[0]]),'human',2.,s)
    return h
if __name__=='__main__':
    import shutil
    if len(sys.argv)>2 and sys.argv[1]=='fits':
        T=sys.argv[2];os.makedirs(T,exist_ok=True);shutil.copy(f'{OUT}/human.anim.bytes',T)
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(fits,[(h,T) for h in sys.argv[3:] or 'iskra lisa veresk grom klyk sever yara vikhr zola bulat mara voron'.split()])))
        sys.exit()
    if len(sys.argv)>2 and sys.argv[1]=='look':
        T=sys.argv[2];os.makedirs(T+'/env',exist_ok=True);shutil.copy(f'{OUT}/human.anim.bytes',T)
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(sets,[(i,T) for i in range(len(WEAPONS))])))
        props.OUT=T;H=hrig(human()[1])
        for n in[*WEAPONS,*HELMETS,*SHIELDS]: static(upright(H,n),'icon_'+n)
        for n,a in(('hoard',(0,)),('veteran',(0,1)),('elite',(1,)),('champion',(1,1))): static(closed(*a),'icon_'+n)
    else:
        L=[(n,'.R') for n in[*WEAPONS,*HELMETS,*SHIELDS,'hoard','hoard_lid','hoard_loot','elite','elite_lid']]+[(n,'.L') for n in WEAPONS]
        with ProcessPoolExecutor(4) as ex: print('вещи:',', '.join(f'{r[0]} {r[2]}' for r in ex.map(job,L)))
