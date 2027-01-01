"""Лица, волосы, бороды и меха рядовых врагов: разбойник, охотник, арбалетчик, атаман, налётчик, скелет в старой шкуре.

Раньше пряди и мех были плоскими осколками. Теперь они собраны так же, как у героев и жителей: широкие листы из tress.py и пышные воротники из tailor.py, только треугольников втрое меньше, врагов в кадре много.
Пряди помечены (HAIRY): в файле модели у них альфа 248, по ней kit.py узнаёт волосы и не путает их с тканью. Собирают их bandits.py и revenants.py."""
from kin import *
from coifs import FACES
import tailor as TL
HAIRY=7.5/255
def mark(ms):
    """пометка «это волосы» для росписи"""
    for m in flatl([ms]): m.em=np.full(len(m.f),HAIRY)
    return ms
def done(r,parts,tris):
    """пряди в одну фигуру с пометкой; лицо, кольца и бусины как есть (их дают отдельно)"""
    return mark(hair(r,flatl(parts),tris))
SOFT=(.80,1.,1.04,.95,.74,.42,.05)          # клок круглый: острые концы издали читаются осколками
def shades(c):
    """три набора (корень, середина, конец) из тройки (середина, тень, свет)"""
    m,d,l=[hexc(x) for x in c];k=lambda a,b,t:a+(b-a)*t;h=lambda a:sum(int(np.clip(x,0,1)*255)<<s for x,s in zip(a,(16,8,0)));return tuple((h(k(d,m,a)*e),h(m*e),h(k(m,l,b)*e)) for a,b,e in((.55,.85,1.),(.40,.60,.94),(.75,1.,1.)))
def collar(H,c,rx,rz,w,cols,L=.09,seed=1,bone='Chest',rows=(11,15,17,14),tris=2300,W=.0245,front=9.,sag=.012,open_=.2,down=.35,lay=.46,soft=.62):
    """пышный меховой воротник вместо settlers.ruffle: те же размеры, крупные мягкие клочья внахлёст.
    front меньше единицы — спереди, под бородой, клочьев нет; soft — насколько свет ложится по всему воротнику, а не по каждому клоку: без этого мех блестит, как жестяные шипы"""
    o=TL.ruff(H,c,(rx,rz),w,shades(cols),bone,L=L,rows=rows,W=W,seed=seed,sag=sag,back=.020,down=down,tris=tris,open_=open_,lay=lay,tip=.9,shape=SOFT,bare=front)
    if front<1.:      # и валика тоже нет: борода прошла бы сквозь него
        m=o[0];q=m.v[m.f].mean(1);ok=~((q[:,2]>c[2]+rz*.80)&(np.abs(q[:,0])<rx*.52))
        for n in('f','fc','em','cr','nn','cc'): z=getattr(m,n);setattr(m,n,None if z is None else z[ok])
    m=o[1];p=m.v[m.f];a=np.arctan2((p[...,2]-c[2])/rz,(p[...,0]-c[0])/rx);k=np.stack([c[0]+np.cos(a)*rx,np.full(a.shape,c[1]-.02),c[2]+np.sin(a)*rz],-1);n=p-k;n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9);n=m.nn*(1-soft)+n*soft;m.nn=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
    t=hexc(cols[0])*.55+hexc(cols[2])*.45;m.cc=m.cc+(t-m.cc)*.40;m.fc=m.cc.mean(1)          # тени между клочьями мягче: рисунок волосков положит kit.py
    return M.join(mark(o))
def ring(H,name,c,rx,rz,w,cols,L=.09,seed=1):
    """воротник врага: гладкий валик под рисованный мех и клоки по краям (pelage.coat), как у героев и жителей. name — имя модели: по нему skins.coats находит валик"""
    import pelage;m=M.join(pelage.coat(H,name,c,(rx,rz),w*1.18,shades(cols),'Chest',L=L*.94,W=.0092,seed=seed,drop=.045,back=.026,slope=-.016));m.calm=.5;return m
def settle(n,d):
    """тело врага шире обычного, и воротник уехал вместе с грудью: та же поправка для записи, где лежит валик"""
    import json,pelage,os;f=os.environ.get('OUT','models')+f'/skin/pelt_{n}.json'
    if not os.path.exists(f): return
    a=json.load(open(f))
    for g in a.values():
        if isinstance(g,dict) and 'c' in g: g['c']=[float(x+y) for x,y in zip(g['c'],d)]
    json.dump(a,open(f,'w'))
def scruff(H,c,rx,rz,w,cols,L=.088,seed=6,bone='Chest'):
    """облезлый воротник без рисованной плашки, для тех, кого красит kit.py: мягкие клоки в три пряди"""
    m=M.join(TL.pelt(H,c,(rx,rz),w,list(shades(cols)),bone,L=L*1.05,rows=7,num=18,W=.0112,seed=seed,drop=.044,back=.022,slope=-.012));m.calm=.5;return m
def shank(H,y,sd,cols,w=.034,L=.062,seed=3):
    """опушка сапога: мягкие клоки в три пряди"""
    p=H.pos[H.i('LowerLeg'+sd)];m=M.join(TL.pelt(H,(p[0],y,p[2]),(.066,.072),w,list(shades(cols)),'LowerLeg'+sd,L=L,rows=4,num=11,W=.0100,seed=seed,drop=.0,back=.0,slope=0.));m.calm=.5;return m
# ---------- лица: те же черты, что были ----------
FACE=dict(
    bandit=(0xD9A47A,dict(low_=True,hair=0x2E2018,iris=0x6A5A3A,tilt=11,brow=1.3,smile=-.3,nose=1.15,stub=.7)),
    hunter=(0xC99870,dict(low_=True,hair=0x3A2A20,iris=0x5AA8D8,tilt=11,brow=1.2,lid=17)),
    bowman=(0xD2A07A,dict(hair=0x3A2A20,iris=0x6A5A3A,tilt=11,brow=1.4,nose=1.25,jaw=1.08,fat=.6,smile=-.1,sock=.30,lid=18.)),
    chief=(0xC98F66,dict(hair=0x241A18,iris=0xC86A2A,tilt=13,brow=1.6,nose=1.35,jaw=1.1,fat=.5,old=.5,ridge=1.15,sock=.30,lid=17.)),
    ghost=(0xD6F4EC,dict(FACES['mourner'][1])),
    raider=(0xE0B08C,dict(low_=True,hair=0xA8560F,iris=0x4A9AD0,tilt=11,brow=1.5,nose=1.2,jaw=1.06)))
def face(r,n): sk,f=FACE[n];return visage(r,sk,**f)
nape=lambda lo,hi:(lambda q:lo if 100<q<260 else hi)      # сзади длиннее, у щёк короче
def bandit(H):
    """вихры из-под косынки и короткие бакенбарды, низ лица под платком"""
    a,b,d=0x1E1411,0x35251C,0x5A4130;c=[a,b,b,d];o=[cap_(H,b,58,1.60)]+mop(H,(74,98,124,152,180,208,236,262,286),nape(1.575,1.625),.034,c)
    for s in(-1,1): o.append(lock(H,[on(s*58,30,.004),on(s*66,10,.016),V(s*.100,1.685,.050),V(s*.098,1.640,.066)],.0200,c,n=7,t=.36,shape=(.5,1.,1.05,.85,.45,.03),leaf=.07,seed=20+s))
    return [face(H,'bandit')]+done(H,o,1300)
def hunter(H):
    """длинные каштановые пряди вдоль лица ложатся на грудь"""
    a,b,d=0x1C1310,0x3B2A20,0x6B4C36;c=[a,b,b,d];g=[b,b,d,d];o=[cap_(H,b,60,1.58)]+mop(H,(104,130,156,180,204,230,256),1.520,.037,c)
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((52,.098,.082,1.560,.0230),(70,.116,.062,1.505,.0270),(90,.126,.026,1.520,.0290))): o.append(lock(H,[on(s*az*.6,58,.006),on(s*az,28,.022),V(s*x,1.690,z),V(s*(x+.010),1.620,z+.010),V(s*(x-.002),(1.62+y)/2,z+.030),V(s*(x+.016),y,z+.052)],w,g if i%2 else c,n=10,t=.36,shape=(.5,.95,1.05,1.05,1.,.85,.55,.03),leaf=.08,out=(0,1.62,-.01),seed=30+i+4*(s>0)))
    return [face(H,'hunter')]+done(H,o,1700)
def bowman(H):
    """волосы до ворота, усы с поднятыми концами, острая бородка"""
    a,b,d=0x22160F,0x3E2A1D,0x6E4E34;c=[a,b,b,d];g=[b,b,d,d];o=[cap_(H,b,58,1.60)]+mop(H,(80,104,130,156,180,204,230,256,280),nape(1.555,1.600),.034,c)
    for i,(x,e,w) in enumerate(((-.017,1.546,.0170),(.017,1.546,.0170),(0,1.528,.0190))): o.append(hang(H,lock(H,[V(x,1.6080,.100-.3*abs(x)),V(x*1.3,1.5880,.114-.3*abs(x)),V(x*.95,(1.586+e)/2,.122),V(x*.30,e,.126)],w,g if i%2 else c,n=8,t=.45,shape=(.5,1.,1.05,.95,.68,.36,.03),leaf=.04,out=(0,1.59,.02),seed=40+i)))
    o+=[hang(H,x) for x in swoop(H,((.056,1.6440,.110,.0125,-.004),(.040,1.6300,.118,.0100,-.004)),g,50)]
    return [face(H,'bowman')]+done(H,o,2300)
def chief(H):
    """чёрная борода лопатой, по бокам две косицы с золотыми кольцами, усы, длинные волосы из-под шляпы"""
    z,a,b,d=0x120D0B,0x261B17,0x3E2D25,0x6A4E3E;c=[z,a,b,d,b];g=[a,b,d,b,a];B=[('Head',0),('Head',.30),('Chest',.95),('Chest',1.)]
    at=pelt(H,1.385,(.080,.104,.116,.112,.098,.076,.044),(.030,.044,.070,.096,.118,.132,.138),(.074,.084,.088,.080,.068,.050,.030))
    o=[base_(H,a,1.1)]+tiers(H,at,[z,z,a,a],c,g,[b,d,d],w=.044,end=1.03,am=.05)+chinlocks(H,(-.016,.016),1.500,.170,.0210,g)+swoop(H,((.092,1.592,.114,.0240,.008),(.066,1.560,.138,.0200,.002)),[a,b,b,d],70);R=[]
    for s in(-1,1):
        p=[at(s*.52,.30,.030),at(s*.50,.62,.040),V(s*.092,1.430,.200),V(s*.096,1.350,.208)];o+=plait(H,p,.0190,[b,d,a],n=5,tip=[b,d],out=(0,1.45,.02));R+=[bead(H,V(s*.0935,1.408,.204),V(0,1,-.1),.0175,0xE8B040,'Head',.6),bead(H,V(s*.0955,1.352,.209),V(0,1,-.1),.0150,0xE8B040,'Head',.6)]
    h=mop(H,(72,92,114,138,164,190,214,238,262,286),nape(1.475,1.520),.038,[z,a,b,d]);return [face(H,'chief')]+R+done(H,[hang(H,x) for x in o]+h,4200)
def raider(H):
    """огненная борода широкими волнами сходит в толстую косу с железным кольцом, усы вниз, волосы по плечам"""
    z,a,b,d=0x4E1C08,0x80320C,0xAC4E14,0xCC7226;c=[z,a,b,d,b];g=[a,b,d,d,b]
    at=pelt(H,1.420,(.078,.102,.110,.102,.082,.054,.030),(.030,.044,.068,.092,.114,.130,.140),(.074,.084,.086,.077,.060,.042,.026))
    o=[base_(H,a,1.1)]+tiers(H,at,[z,z,a,a],c,g,[b,d,d],w=.041,end=1.02,am=.065)+chinlocks(H,(-.017,0,.017),1.500,.170,.0210,g)+swoop(H,((.086,1.552,.126,.0225,.002),(.060,1.530,.152,.0195,.0)),[a,b,d,d],70)
    o+=plait(H,[V(0,1.440,.176),V(0,1.375,.200),V(0,1.300,.206),V(0,1.235,.200)],.0330,[b,0x9A4214,b],n=5,tip=[b,d,d],out=(0,1.42,0));R=[bead(H,V(0,1.418,.186),V(0,1,-.20),.0330,0xAEB9C6,'Head',.45),bead(H,V(0,1.240,.202),V(0,1,-.05),.0200,0xAEB9C6,'Head',.55)]
    h=mop(H,(74,94,118,142,168,192,218,242,266,286),nape(1.490,1.530),.037,[z,a,b,d]);return [face(H,'raider')]+R+done(H,[hang(H,x) for x in o]+h,4200)
def widow(r):
    """призрак плакальщицы: прямой пробор, длинные волосы широкими волнами плывут вдоль лица, по плечам и до пояса, концы светятся"""
    z,a,b,d,tip=0x1F5E6C,0x3E93A0,0x86C8CC,0xD2F2EE,0x9CFFF6;c=[z,a,b,d,tip];g=[a,b,d,d,tip];m=0x4C9CA8;o=[cap_(r,m,64,1.60)];B=[('Head',0),('Head',.34),('Chest',.72),('Chest',1.)]
    for s in(-1,1):
        for i,(e0,az,el,w) in enumerate(((78,30,46,.0300),(70,48,30,.0320),(60,64,14,.0320))): o.append(lock(r,[on(s*2,e0,.008),on(s*az*.5,el+26,.026),on(s*az,el+4,.032),on(s*(az+12),el-18,.030),V(s*(.108+.004*i),1.655,.066-.022*i),V(s*(.104+.006*i),1.605,.080-.020*i)],w,[z,a,b,d],n=11,t=.30,shape=(.40,.90,1.05,1.05,1.,.85,.55,.04),leaf=.095,seed=i+3*(s>0)))
        for i,(az,x,zz,y,w,ph) in enumerate(((58,.100,.084,1.235,.0300,.3),(74,.118,.056,1.130,.0360,1.8),(94,.130,.014,1.180,.0390,3.2),(114,.128,-.032,1.090,.0400,4.6))):
            q=[on(s*az*.45,76,.010),on(s*az,40,.030),V(s*x,1.700,zz)]+[V(s*(x+.022*np.sin(u*7.+ph)+.018*u),1.690-(1.690-y)*u,zz+.022*np.cos(u*6.+ph)+.058*u) for u in(.20,.40,.60,.80,1.)];o.append(lock(r,q,w,g if i%2 else c,n=15,t=.32,shape=(.4,.9,1.,1.05,1.06,1.02,1.04,1.,.86,.60,.30,.03),leaf=.085,bone=B,em=.90,seed=20+i+4*(s>0)))
        for i,(az,x,zz,y,ph) in enumerate(((64,.112,.090,1.290,1.),(84,.134,.044,1.210,2.6))):
            q=[on(s*az*.6,62,.034),on(s*az,32,.044),V(s*(x+.008),1.690,zz)]+[V(s*(x+.012+.028*np.sin(u*7.+ph)+.024*u),1.680-(1.680-y)*u,zz+.014+.020*np.cos(u*6.+ph)+.060*u) for u in(.25,.50,.75,1.)];o.append(lock(r,q,.0150,[a,b,d,tip],n=13,t=.45,shape=(.25,.85,1.05,1.,.9,.7,.4,.03),leaf=.05,bone=B,em=.88,seed=50+i+4*(s>0)))
    T=[('Head',0),('Head',.30),('Tail1',.52),('Tail2',.80),('Tail3',1.02)]
    for i,(x,y,w) in enumerate(((-.108,.92,.044),(-.066,.82,.050),(-.022,.76,.052),(.022,.80,.052),(.066,.74,.050),(.108,.90,.044))):
        az=180-x*560;o.append(lock(r,[on(az,78,.012),on(az,32,.024),V(x*1.06,1.665,-.114+abs(x)*.25)]+[V(x*(1.08+.22*u)+.030*np.sin(u*6.+i*1.3),1.60-(1.60-y)*u,-.158+abs(x)*.25*(1-u)-.135*u**.8+.022*np.cos(u*6.5+i)) for u in(.10,.30,.55,.78,1.)],w,g if i%2 else c,n=15,t=.32,shape=(.4,.9,1.,1.,1.04,1.02,1.04,.96,.80,.54,.26,.03),leaf=.11,out=(0,1.45,.05),bone=T,em=.90,seed=40+i))
    o=flatl(hair(r,o,6200))
    for m_ in o: m_.em=np.maximum(np.zeros(len(m_.f))+m_.em,HAZE)
    f=face(r,'ghost');k=np.abs(f.fc-hexc(0x46E6D6)).max(1)<.22;f.em=np.where(k if f.em.ndim==1 else k[:,None],.95,f.em)          # глаза и слёзы горят
    return [f]+o
def firebeard(r,h):
    """борода из огня: гладкие языки в три ряда, у корня жёлтые, к кончику красные. Живое пламя рисует шейдер (flame.py узнаёт его по цвету и свечению)"""
    g=np.random.default_rng(7);c=[0xFFE680,0xFFC040,0xFF8A20,0xF0520E,0xD02E08];o=[]
    for q,(n,yy,zz,l,out,w,wd) in enumerate(((12,-.082,.052,.34,.050,.041,.158),(10,-.106,.100,.44,.100,.041,.138),(8,-.128,.146,.39,.140,.037,.104))):
        for k in range(n):
            x=((k+.5)/n-.5)*2;a=x*wd;L=l*(1-.36*abs(x)**1.5)*g.uniform(.76,1.12);s=(1 if (k+q)%2 else -1)*g.uniform(.6,1.2)*.026*(1-.6*abs(x));b=V(a,yy+.070*abs(x)**1.6,zz-.085*abs(x)**1.7);Z=lambda u:out*np.sin(min(1,u*1.3)*np.pi/2)
            o.append(lock(r,[h+b+V(a*(.10+.40*u)*u+s*np.sin(u*6.6+q),-L*u,Z(u)) for u in(0,.18,.38,.58,.78,1.)],w,c,n=11,t=.46,shape=(.62,.95,1.08,1.05,.92,.80,.62,.40,.20,.02),bone='Maw',out=h+V(0,-.10,-.02),leaf=.10,seed=k+20*q))
    m=comb(r,o,3600,ring=0.);m.em=np.full(len(m.f),.90);return m
HAZE=66.5/255          # у призрака светится всё, волосы чуть иначе, чем саван (альфа 189): по этому их узнаёт kit.py
def head(H,n): return M.join(globals()[n](H))
def keep(n,d,k):
    """где у врага голова: сдвиг от обычной и во сколько раз выросла. По этому kit.py кладёт на лицо краски с портрета героя"""
    import os;f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts');os.makedirs(f,exist_ok=True);np.savez(f'{f}/face_{n}.npz',d=np.array(d,float),k=k)
