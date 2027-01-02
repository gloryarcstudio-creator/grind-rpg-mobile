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
    bandit=(0xF6BC90,dict(low_=True,hair=0x4A2C1A,iris=0x6A5A3A,tilt=11,brow=1.3,smile=-.3,nose=1.15,stub=.7)),
    hunter=(0xF2B88C,dict(low_=True,hair=0x3A2A20,iris=0x5AA8D8,tilt=11,brow=1.2,lid=17)),
    bowman=(0xF6C098,dict(hair=0x4E301C,iris=0x6A5A3A,tilt=11,brow=1.4,nose=1.25,jaw=1.08,fat=.6,smile=-.1,sock=.30,lid=18.)),
    chief=(0xECA878,dict(blind=1,hair=0x241A18,iris=0xC86A2A,tilt=13,brow=1.6,nose=1.35,jaw=1.1,fat=.5,old=.5,ridge=1.15,sock=.30,lid=17.)),
    robber=(0xF2B88C,dict(low_=True,hair=0x5A3820,iris=0x7A9A3A,tilt=11,brow=1.2,lid=17)),
    ghost=(0xD6F4EC,dict(FACES['mourner'][1])),
    raider=(0xFAC8A0,dict(low_=True,hair=0xA8560F,iris=0x4A9AD0,tilt=11,brow=1.5,nose=1.2,jaw=1.06)))
def face(r,n): sk,f=FACE[n];return visage(r,sk,**f)
nape=lambda lo,hi:(lambda q:lo if 100<q<260 else hi)      # сзади длиннее, у щёк короче
def bandit(H):
    """вихры из-под косынки и короткие бакенбарды, низ лица под платком"""
    a,b,d=0x3A2014,0x6A3E22,0xA06A3A;c=[a,b,b,d];o=[cap_(H,b,58,1.60)]+mop(H,(74,98,124,152,180,208,236,262,286),nape(1.575,1.625),.034,c)
    for s in(-1,1): o.append(lock(H,[on(s*58,30,.004),on(s*66,10,.016),V(s*.100,1.685,.050),V(s*.098,1.640,.066)],.0200,c,n=7,t=.36,shape=(.5,1.,1.05,.85,.45,.03),leaf=.07,seed=20+s))
    return [face(H,'bandit')]+done(H,o,2600)
def hunter(H):
    """длинные каштановые пряди вдоль лица ложатся на грудь"""
    a,b,d=0x34221A,0x664630,0xA07A54;c=[a,b,b,d];g=[b,b,d,d];o=[cap_(H,b,60,1.58)]+mop(H,(104,130,156,180,204,230,256),1.520,.037,c)
    for s in(-1,1):
        for i,(az,x,z,y,w) in enumerate(((52,.098,.082,1.560,.0230),(70,.116,.062,1.505,.0270),(90,.126,.026,1.520,.0290))): o.append(lock(H,[on(s*az*.6,58,.006),on(s*az,28,.022),V(s*x,1.690,z),V(s*(x+.010),1.620,z+.010),V(s*(x-.002),(1.62+y)/2,z+.030),V(s*(x+.016),y,z+.052)],w,g if i%2 else c,n=10,t=.36,shape=(.5,.95,1.05,1.05,1.,.85,.55,.03),leaf=.08,out=(0,1.62,-.01),seed=30+i+4*(s>0)))
    return [face(H,'hunter')]+done(H,o,3200)
def robber(H):
    """лучник (версия 409): прядки на лбу и у щёк под капюшоном, низ лица под платком"""
    a,b,d=0x3A2214,0x66401F,0x8E5E34;c=[a,b,b,d];g=[b,b,d,d];o=[cap_(H,b,54,1.62)]
    for i,(az,x,z,y,w) in enumerate(((-44,-.066,.090,1.716,.0190),(-20,-.040,.104,1.732,.0200),(6,-.008,.108,1.742,.0190),(32,.048,.100,1.726,.0200),(-62,-.094,.058,1.610,.0190),(62,.094,.058,1.610,.0190))): o.append(lock(H,[on(az*.5,64,.006),on(az,38,.016),V(x,y+.030,z),V(x*1.06,y,z+.004)],w,g if i%2 else c,n=8,t=.36,shape=(.5,1.,1.05,.9,.5,.03),leaf=.06,seed=60+i))
    return [face(H,'robber')]+done(H,o,1500)
def bowman(H):
    """волосы до ворота, усы с поднятыми концами, острая бородка"""
    a,b,d=0x3A2216,0x6E4628,0xA87646;c=[a,b,b,d];g=[b,b,d,d];o=[cap_(H,b,58,1.60)]+mop(H,(80,104,130,156,180,204,230,256,280),nape(1.555,1.600),.034,c)
    for i,(x,e,w) in enumerate(((-.017,1.546,.0170),(.017,1.546,.0170),(0,1.528,.0190))): o.append(hang(H,lock(H,[V(x,1.6080,.100-.3*abs(x)),V(x*1.3,1.5880,.114-.3*abs(x)),V(x*.95,(1.586+e)/2,.122),V(x*.30,e,.126)],w,g if i%2 else c,n=8,t=.45,shape=(.5,1.,1.05,.95,.68,.36,.03),leaf=.04,out=(0,1.59,.02),seed=40+i)))
    o+=[hang(H,x) for x in swoop(H,((.056,1.6440,.110,.0125,-.004),(.040,1.6300,.118,.0100,-.004)),g,50)]
    return [face(H,'bowman')]+done(H,o,4200)
def chief(H):
    """чёрная борода лопатой, по бокам две косицы с золотыми кольцами, усы, длинные волосы из-под шляпы"""
    z,a,b,d=0x120D0B,0x261B17,0x3E2D25,0x6A4E3E;c=[z,a,b,d,b];g=[a,b,d,b,a];B=[('Head',0),('Head',.30),('Chest',.95),('Chest',1.)]
    at=pelt(H,1.385,(.080,.104,.116,.112,.098,.076,.044),(.030,.044,.070,.096,.118,.132,.138),(.074,.084,.088,.080,.068,.050,.030))
    o=[base_(H,a,1.1)]+tiers(H,at,[z,z,a,a],c,g,[b,d,d],w=.044,end=1.03,am=.05)+chinlocks(H,(-.016,.016),1.500,.170,.0210,g)+swoop(H,((.092,1.592,.114,.0240,.008),(.066,1.560,.138,.0200,.002)),[a,b,b,d],70);R=[]
    for s in(-1,1):
        p=[at(s*.52,.30,.030),at(s*.50,.62,.040),V(s*.092,1.430,.200),V(s*.096,1.350,.208)];o+=plait(H,p,.0190,[b,d,a],n=5,tip=[b,d],out=(0,1.45,.02));R+=[bead(H,V(s*.0935,1.408,.204),V(0,1,-.1),.0175,0xE8B040,'Head',.6),bead(H,V(s*.0955,1.352,.209),V(0,1,-.1),.0150,0xE8B040,'Head',.6)]
    h=mop(H,(72,92,114,138,164,190,214,238,262,286),nape(1.475,1.520),.038,[z,a,b,d]);return [face(H,'chief')]+R+done(H,[hang(H,x) for x in o]+h,6400)
def raider(H):
    """огненная борода широкими волнами сходит в толстую косу с железным кольцом, усы вниз, волосы по плечам"""
    z,a,b,d=0x4E1C08,0x80320C,0xAC4E14,0xCC7226;c=[z,a,b,d,b];g=[a,b,d,d,b]
    at=pelt(H,1.420,(.078,.102,.110,.102,.082,.054,.030),(.030,.044,.068,.092,.114,.130,.140),(.074,.084,.086,.077,.060,.042,.026))
    o=[base_(H,a,1.1)]+tiers(H,at,[z,z,a,a],c,g,[b,d,d],w=.041,end=1.02,am=.065)+chinlocks(H,(-.017,0,.017),1.500,.170,.0210,g)+swoop(H,((.086,1.552,.126,.0225,.002),(.060,1.530,.152,.0195,.0)),[a,b,d,d],70)
    o+=plait(H,[V(0,1.440,.176),V(0,1.375,.200),V(0,1.300,.206),V(0,1.235,.200)],.0330,[b,0x9A4214,b],n=5,tip=[b,d,d],out=(0,1.42,0));R=[bead(H,V(0,1.418,.186),V(0,1,-.20),.0330,0xAEB9C6,'Head',.45),bead(H,V(0,1.240,.202),V(0,1,-.05),.0200,0xAEB9C6,'Head',.55)]
    h=mop(H,(74,94,118,142,168,192,218,242,266,286),nape(1.490,1.530),.037,[z,a,b,d]);return [face(H,'raider')]+R+done(H,[hang(H,x) for x in o]+h,6400)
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
def shovel(h,k,W,Z,D,y0,L,up=.065):
    """поверхность бороды на челюсти: a — поперёк (-1…1), v — сверху вниз, q — высота над ней. W — полуширина, Z — вынос вперёд, D — насколько бока уходят назад"""
    t=np.linspace(0,1,len(W))
    def at(a,v,q=0.):
        w,z,d=(np.interp(np.clip(v,0,1),t,x) for x in(W,Z,D));b=a*1.25;return V(*h)+k*V((w+q*.7)*np.sin(b),y0-L*v+up*abs(a)**1.6*(1-min(1.,max(0.,v))),z-(1-np.cos(b))*d+q*max(.25,np.cos(b)))
    return at
def cascade(r,at,out,rows,w,am,seed=20,ends=None):
    """ряды широких плоских прядей внахлёст на кости челюсти. rows — (откуда, докуда, высота, ширина, места поперёк, краски)"""
    o=[];full=(.50,.92,1.06,1.10,1.06,.98,.84,.56,.06)
    for q,(v0,v1,h,k_,AA,c) in enumerate(rows):
        for i,a0 in enumerate(AA):
            k=(i*7+q*3)%5;ph=a0*1.7+.35*q;a1=a0*(.84-.05*q)+.02*(k-2);y0=v0+.03*(k%3);y1=v1+.040*(k-2)          # волна у соседей в одной фазе (версия 381)
            o.append(lock(r,[at(a0+(a1-a0)*u**.9+(am*.75+.004*k)*np.sin(u*6.28+ph)*np.sin(u*np.pi)**.5,y0+(y1-y0)*u,-.004+(h+.003*(k%2)+.004)*min(1,u*4)*(1-.35*u)) for u in np.linspace(0,1,10)],w*k_*(.92+.05*k),c,n=12,t=.18,shape=full,bone='Maw',out=out,leaf=.11,seed=seed+i+10*q))
    return o
def anvilbeard(r,h):
    """борода кузнеца (версия 371): три ряда широких прядей, нижние концы тлеют, усы вразлёт, седая (версия 406: бурая пропадала на буром теле), три косы в золотых кольцах"""
    z,a,b,d=0x4A4856,0x77788A,0xA6A8B8,0xDCDDE6;hot,sun=0xD85A1E,0xFFA03A;c=[z,a,b,d,b];g=[a,b,d,d,b];H_=V(*h);out=H_+V(0,-.22,-.03)
    at=shovel(h,1.,(.122,.140,.142,.130,.108,.078,.046),(.146,.176,.196,.206,.206,.198,.188),(.100,.104,.100,.088,.072,.052,.030),-.062,.360)
    o=[lock(r,[at(x,v,-.012) for v in(-.04,.2,.45,.7,.95)],.052,[z,z,a,hot],n=8,t=.40,shape=(.8,1.,1.05,.9,.4),bone='Maw',out=out,leaf=.12,seed=i) for i,x in enumerate(np.linspace(-.90,.90,7))]
    o+=cascade(r,at,out,((.10,1.06,.010,1.,(-.92,-.69,-.46,-.23,0.,.23,.46,.69,.92),[z,a,b,b,hot,sun]),(-.02,.96,.020,.84,(-.98,-.74,-.50,-.25,.0,.25,.50,.74,.98),c),(-.12,.90,.028,.60,(-1.04,-.86,-.66,-.47,.47,.66,.86,1.04),g)),.041,.055)
    for s in(-1,1):
        for i,(q,w) in enumerate((([(.004,-.050,.200),(.040,-.062,.212),(.084,-.078,.190),(.122,-.080,.144),(.150,-.050,.106),(.158,-.014,.094)],.0250),([(.004,-.044,.204),(.046,-.048,.212),(.092,-.056,.182),(.126,-.046,.138),(.142,-.016,.112)],.0190),([(.004,-.056,.198),(.034,-.082,.210),(.070,-.116,.204),(.096,-.156,.186),(.104,-.196,.174)],.0210))): o.append(lock(r,[H_+V(s*x,y,zz) for x,y,zz in q],w,[a,b,d,d] if i<2 else [a,b,b,d],n=12,t=.28,shape=(.55,.96,1.08,1.08,1.,.82,.50,.03),bone='Maw',out=H_+V(0,-.06,.02),leaf=.07,seed=70+i*2+(s>0)))
    R=[]
    for x,y,x1,l in((-.072,-.170,-.098,.215),(0,-.190,0,.290),(.072,-.170,.098,.215)):
        A=V(x,y,.222 if x else .236);E=V(x1,y-l,.226 if x else .240);p=[H_+A+(E-A)*u+V(0,0,.016*np.sin(u*np.pi)) for u in(0,.33,.66,1.)];o+=plait(r,p,.0250 if x else .0300,[b,a,d],n=6,end=None,tip=[hot,sun],out=H_+V(0,-.25,0),bone='Maw')
        for u,w in((.20,.0265),(.93,.0190)): R.append(bead(r,H_+A+(E-A)*u+V(0,0,.016*np.sin(u*np.pi)),V(0,1,-.06),w*(1 if x else 1.18),0xE8B040,'Maw',.86,big=True))
    m=comb(r,o,5200);m.em=np.full(len(m.f),HAIRY);return [m]+R
def wishbeard(r,h,k=1.13):
    """борода джинна (версия 371): синий клин из гладких прядей в золотых кольцах, кончик завитком вперёд. Усы остались на лице, в wraiths.djinnface"""
    z,a,b,d=0x10143C,0x1E2A6A,0x35509E,0x7AA0E4;c=[z,a,b,d,b];H_=V(*h);out=H_+V(0,-.20,-.02)*k
    at=shovel(h,k,(.088,.084,.070,.054,.040,.028,.018),(.128,.150,.166,.174,.176,.178,.182),(.080,.072,.056,.042,.030,.020,.012),-.094,.300,.055);o=[]
    for q,(AA,v0,hh,w) in enumerate((((-.9,-.45,0,.45,.9),0.,-.004,.034),((-.72,-.24,.24,.72),.04,.009,.032),((-1.,1.),-.06,.010,.022))):
        for i,x in enumerate(AA): s=1 if (i+q)%2 else -1;o.append(lock(r,[at(x*(1-.35*u)+.10*s*np.sin(u*6.28)*np.sin(u*np.pi)**.5,v0+(1.-v0)*u*(.96 if abs(x)<.8 else .62),hh) for u in np.linspace(0,1,8)],w*k,c,n=12,t=.24,shape=(.6,.95,1.06,1.06,1.,.88,.72,.50,.22),bone='Maw',out=out,leaf=.10,seed=i+9*q))
    o.append(lock(r,[at(0,.80,0),at(0,1.,.002),H_+k*V(0,-.425,.196),H_+k*V(0,-.436,.226),H_+k*V(0,-.418,.246),H_+k*V(0,-.392,.238)],.020*k,[a,b,d,d],n=14,t=.60,shape=(.9,1.,.95,.8,.55,.06),bone='Maw',out=H_+k*V(0,-.404,.222),leaf=.05,seed=40))
    R=[bead(r,at(0,v,0)-V(0,0,w*.55),V(0,1,-.10),w,0xF0B83C,'Maw',.42) for v,w in((.46,.062*k),(.68,.047*k),(.86,.034*k))]
    m=comb(r,o,3400);m.em=np.full(len(m.f),HAIRY);return [m]+R
HAZE=66.5/255          # у призрака светится всё, волосы чуть иначе, чем саван (альфа 189): по этому их узнаёт kit.py
def head(H,n): return M.join(globals()[n](H))
def keep(n,d,k):
    """где у врага голова: сдвиг от обычной и во сколько раз выросла. По этому kit.py кладёт на лицо краски с портрета героя"""
    import os;f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts');os.makedirs(f,exist_ok=True);np.savez(f'{f}/face_{n}.npz',d=np.array(d,float),k=k)
