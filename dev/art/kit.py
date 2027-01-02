"""Рисованные текстуры надетых вещей: оружие, шлемы, щиты (env/gear_X) и наряды за звёзды (env/star_ГЕРОЙ_1…5).
python kit.py [ИМЕНА…]  красит названные вещи (без имён — все; можно назвать группу: gear, star_iskra) и раскладывает их по листам.
Снаряжение лежит на общем листе models/skin/gear.jpg, наряды каждого героя на своём star_X.jpg. Кусочки листов — в models/skin/kit.
В игру идут Resources/Skins/kit.jpg (снаряжение) и hero_X.jpg: слева сам герой из skins.py, справа его наряды.
Рисунок, как и у героев, хранит поправку к цвету вершины: 0.5 значит «как есть»."""
import sys,os,glob,json,hashlib,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import lean,thin,glance,smelt,skins as K
from skins import sm,mix,unit,hexc,fbm,noise,tint,hsv,shade,RAW,GAME,F
TILES=RAW+'/skin/kit'
BOSS=('bear','golem','frost','king','dragon','necro','titan','titan_idol')
MOB={n:(kin,size) for kin,size,row in(('fur',512,'rabbit hedgehog'),('fur',1024,'sheep boar deer wolf goat ram snowwolf camel ashgoat hound paledeer yeti'),('bird',512,'grouse'),('bird',1024,'snowowl sandowl ashowl graveowl'),('bug',1024,'beetle scorpion lavabeetle gravebeetle'),('rep',1024,'turtle sandturtle lavaturtle boneturtle varan salamander cactusman'),
    ('man',1024,'bandit bowman brute butcher chief goblin hunter raider robber rider courser zealot pyro smith stoker imp imp_archer tomb djinn'),('bone',1024,'skeleton bonearcher bonemage graveguard'),('soul',1024,'spirit cinder ghost'),
    ('fur',1024,'pet_cub pet_pup pet_fawn'),('bird',1024,'pet_owl pet_fire'),('rep',1024,'pet_stone pet_drake'),('bone',1024,'pet_mosol'),('folk',1024,'folk_kuzma folk_marta folk_miron folk_rada folk_savva folk_toivo folk_zarina dw_hewer dw_wife dw_kid')) for n in row.split()}          # рядовые враги, питомцы и жители: род и размер листа
SHEET={'gear':('gear_',),'wear':('wear_','hen')}          # общие листы: снаряжение; шапки, платки, поклажа, флаги и куры
CAMP=tuple(f'hearth{i}' for i in range(7))+('spire','spiredoor')          # костры с подстилками (hearths.py) и Башня с дверью (keep.py)
ALONE=BOSS+tuple(MOB)+CAMP          # у каждого свой лист
where=lambda n:('env/' if n.startswith(('gear_','star_','wear_','hen','hearth','spire')) else '')+n
names=lambda:list(ALONE)+sorted(os.path.basename(f)[:-6] for f in glob.glob(RAW+'/env/gear_*.bytes')+glob.glob(RAW+'/env/star_*.bytes')+glob.glob(RAW+'/env/wear_*.bytes')+glob.glob(RAW+'/env/hen?_*.bytes'))
# ---------- из чего вещь ----------
FUR=('gear_bearhood','gear_cleaver','star_lisa_3','star_lisa_5');FEATHER=('star_iskra_5','star_voron_1','star_voron_3','star_voron_4','star_voron_5','star_mara_5','star_yara_1','star_yara_4','star_vikhr_4','star_grom_4');SKINNY=('star_klyk_5','star_bulat_5','gear_fang');STONE=('gear_slab','gear_tomb')
CLOTH,GEM,METAL,HORN,WOOD,HAIR,ROCK,ICE,FIRE,MOSS,HIDE,GLASS,TUFT,SCALE,SHELL,SKIN,FEATH,WOOL,PLANT,WEAVE,CUTS,CINDER,GRILL=range(23);WORDS='ткань камень металл кость дерево мех скала лёд огонь мох шкура стекло клочья чешуя панцирь кожа перо руно растение тканое спил зола еда'.split()
furry=lambda n:n in('yeti','bear','courser') or n in MOB and MOB[n][0] in('fur','bird')          # у них мягкие клоки fur.fleece: рисунок волосков втрое спокойнее (версия 354)
def belly_(p):      # брюхо Шатуна: стоя на дыбах, он показывает его отряду, тень от земли там не нужна
    from lords import bib
    return bib(p[:,0],p[:,1],p[:,2])
def stuff(n,c,al,size,high=None):
    """материал точки по цвету вершины, её метке и величине куска"""
    if n=='ghost': al=np.where(np.abs(al-194)<=1,255,al)          # саван светится весь, но это ткань
    H,S,V=hsv(c);n=n[:-2] if n.startswith('gear_') and n.endswith('_l') else n;skin=(al>175)&(al<200)&(n in MOB)&((n!='ghost')|(np.abs(al-186.5)<1));glow=(al<236)&~skin;plain=~glow&(al!=250);k=np.full(len(c),CLOTH);warm=(H<46)|(H>350)
    k[plain&(H>12)&(H<62)&(S<.46)&(V>.36)]=HORN;k[plain&(H>8)&(H<40)&(S>.38)&(V<.42)]=WOOD;
    if n=='gear_boards': k[plain&(H<46)&(S>.36)]=WOOD
    k[plain&(H>66)&(H<150)&(S>.40)]=MOSS;k[plain&(S<.22)&(V>.10)&(H>150)&(H<300)&(n in STONE)]=ROCK
    if n in STONE: k[plain&(H>200)&(H<290)&(V<.62)]=ROCK
    if n in FUR: k[(plain|glow)&warm&~((S<.30)&(V<.2))&(size>.05)&(al!=250)]=HAIR;k[plain&(H>12)&(H<62)&(S<.42)&(V>.44)&(n.startswith('gear'))]=HORN
    if n in FEATHER: k[(al!=250)&(size>.035)]=HAIR
    if n in('star_lisa_3','star_lisa_5'): k[al==255]=HAIR
    if n in SKINNY: k[(al!=250)&((H<20)|(H>330))&(size>.06)]=HIDE
    if n in('gear_wyrmhelm','gear_scales'): k[plain&((H<18)|(H>335))&(S>.55)]=HIDE
    k[glow&(H>150)&(H<250)&(k==CLOTH)]=ICE;k[glow&((H<62)|(H>340))&(k==CLOTH)]=FIRE;k[(glow|(al==251))&(size<.034)&np.isin(k,(CLOTH,ICE,FIRE,WOOD))]=GEM;k[glow&(k==CLOTH)]=GEM
    if n=='gear_mirror': k[glow&(H>150)&(H<250)&(size>.034)]=GLASS
    if n in('gear_shell','gear_icicle','gear_icecrown') or n.startswith('star_sever'): k[(al!=250)&(H>165)&(H<250)&(S>.28)&(k!=GEM)]=ICE
    if n in BOSS: boss(n,k,H,S,V,al,size,plain,glow)
    if n in MOB: mob(n,k,H,S,V,al,size,plain,glow,skin,high)
    if n.startswith(('wear_','hen')): wear(n,k,H,S,V,al,size,plain,glow)
    if n=='gear_bearhood':      # клочья лентами: у каждого свои пряди, голова под ними гладкая
        k[plain&warm]=HAIR;k[plain&warm&(size<.21)]=TUFT;k[plain&(S<.45)&(V>.60)]=HORN;k[plain&(V<.24)]=CLOTH
    if n=='gear_hornskull': k[plain&~((H>225)&(H<300)&(S>.3))]=HORN
    if n in MOB or n.startswith('folk_'): k[al==248]=HAIR          # пряди врагов помечены при сборке, см. outlaws.py
    k[al==250]=METAL;return k
def boss(n,k,H,S,V,al,size,plain,glow):
    """у боссов материал виден по краске ещё точнее"""
    warm=(H<46)|(H>345)
    if n=='bear':
        fur=plain&(H>11)&(H<46)&(S>.12)&(S<.80)&((V<.80)|(S<.62))&(al==255)&(k!=GEM);k[fur]=TUFT;k[fur&(size>=.30)]=HAIR;k[plain&(H>12)&(H<62)&(S<.40)&(V>.50)&(al==251)]=HORN;k[plain&warm&(S>.62)&(V>.45)&(size<.30)&~fur]=HIDE;k[plain&warm&(al==255)&(size>=.55)]=HAIR;k[al==248]=HAIR
    if n=='golem': k[plain&((H<66)|(H>340)|(S<.25))]=ROCK;k[plain&(H>16)&(H<36)&(S>.56)&(size>.40)&(size<.98)]=WOOD;k[plain&warm&(S>.62)&(size<.14)]=HIDE;k[glow]=CINDER;k[glow&(H>12)&(H<62)&(S<.95)&(size>.12)&(size<.98)]=ICE          # тёсаный камень, рукоять кирки и ствол, листья, янтарь
    if n=='frost': k[plain&(S<.30)&(V>.34)]=CINDER;k[plain&(S>=.30)&(H>170)&(H<260)]=CLOTH;k[(al==251)&(S>=.30)&(H>170)&(H<260)&(V>.34)&(size>.10)]=METAL
    if n=='king': k[(al!=250)&(H>225)&(H<300)&(S>.3)]=SHELL;k[plain&warm&(S>.45)&(size>.10)]=SHELL;k[plain&(H>12)&(H<62)&(S<.46)&(V>.36)]=HORN
    if n=='dragon': k[(al!=250)&((H<26)|(H>335))&(S>.45)]=SCALE;k[(al!=250)&((H<30)|(H>330))&(S>.4)&(size>.9)]=HIDE;k[plain&(H>12)&(H<62)&(S<.55)&(V>.25)]=HORN
    if n=='necro': k[plain&(H>12)&(H<70)&(S<.52)&(V>.18)]=HORN;k[(al!=250)&(H>100)&(H<180)&(size>.10)]=CLOTH
    if n=='titan': k[plain&((S<.30)|(H>200))]=ROCK;k[plain&warm&(S>.55)]=ROCK;k[plain&((H<16)|(H>335))&(S>.55)&(size>.3)]=CLOTH
def wear(n,k,H,S,V,al,size,plain,glow):
    """шапки, платки, поклажа, инструменты, флаги и куры посёлков"""
    mat=al>=251;warm=(H<46)|(H>345)
    if n.startswith('hen'): k[mat&(k!=GEM)&(size<.14)&~((S>.6)&((H<14)|(H>345)))]=FEATH;k[mat&(k!=GEM)&(size>=.14)]=TUFT;return
    k[k==MOSS]=CLOTH;k[(k==HORN)]=CLOTH
    if n in('wear_cap0','wear_broom','wear_lid0','wear_pack1','wear_pack0','wear_axe','wear_hammer','wear_sword','wear_torch') or n.startswith(('wear_flag','wear_banner')): k[plain&(H>8)&(H<50)&(S>.34)&((size>.05)|(V<.6))&~((n.startswith(('wear_flag','wear_banner')))&((V>.62)|(H>30)|(H<14)))]=WOOD
    if n in('wear_cap2','wear_veil2','wear_lid2','wear_pack2'): k[mat&(S<.32)&(V>.22)&(size<.09)]=TUFT
    if n in('wear_lid1','wear_pack4'): k[plain&(size>.10)]=METAL
    if n=='wear_lid4': k[plain&(S>.5)]=HIDE
def mob(n,k,H,S,V,al,size,plain,glow,skin,high):
    """рядовые враги: сначала правила рода, потом свои"""
    kin=MOB[n][0];mat=(al==255);warm=(H<46)|(H>345);blue=(H>190)&(H<300)
    if kin=='fur':
        f=mat&(k!=GEM)
        if n.startswith('pet_'): f&=~((S>.72)&(V>.30)&warm&((n!='pet_cub')|(H<17)&(S>.80)))          # платок на шее остаётся тканью
        if n in('camel','sheep','hedgehog','rabbit','boar','deer','goat','ram'): f&=((H>10)&(H<50)&(S<.84))|(S<.42)
        k[f&(size<.17)]=TUFT;k[f&(size>=.17)]=HAIR
        if n=='sheep': k[f&(S<.34)&(V>.30)]=WOOL
    if kin=='bird': f=mat&(k!=GEM);k[f&(size<.20)]=FEATH;k[f&(size>=.20)]=TUFT
    if n=='pet_owl': k[mat&warm&(S>.72)&(size>.08)]=CLOTH
    if n=='pet_fire': k[glow&((k!=GEM)|(al<150)&((H<62)|(H>340)))]=FEATH
    if kin=='bug':
        k[(al!=250)&~glow&(k!=HORN)&(k!=GEM)]=ROCK if n in('beetle','lavabeetle') else SHELL
        if n=='beetle': k[glow&(H>20)&(H<62)&(k!=GEM)]=ICE
    if kin=='rep':
        k[plain&~blue&(k!=HORN)&(k!=GEM)&(size>.05)]=HIDE;k[plain&(blue|((S<.25)&(V<.6)))&(k!=GEM)]=ROCK
        if n=='varan': k[plain&(H>50)&(H<170)&(S>.3)]=SCALE;k[plain&warm&(S>.5)]=SKIN
        if n=='turtle': k[plain&(H>66)&(H<150)&(V>.48)]=MOSS
        if n=='sandturtle': k[plain&warm&(size>.3)]=SHELL;k[plain&(H>165)]=GEM
        if n=='cactusman': k[plain&(H>66)&(H<170)]=PLANT;k[plain&((H>300)|(S>.75)&(H<56))]=CLOTH
        if n=='pet_stone': k[plain&(S<.42)]=ROCK;k[plain&(H>60)&(H<150)]=MOSS;k[plain&(S>.72)&(H<40)]=CLOTH
        if n=='pet_drake': k[plain&np.isin(k,(HIDE,CLOTH,WOOD))&warm&(S>.5)&(size<.09)]=SCALE;k[plain&(k==HIDE)]=SKIN;k[mat&(H>9)&(H<30)&(S>.72)&(size>.09)]=CLOTH
        if n=='salamander': k[glow&warm&(size<.12)]=GEM;k[plain&(k==HIDE)]=SKIN
    if kin in('man','bone'):
        k[k==MOSS]=CLOTH
        if n in('goblin','rider','courser'): k[plain&(al==251)&(H>62)&(H<150)&(S>.4)]=SKIN
        k[plain&(al==251)&warm&(S>.30)&(V<.8)&(size>.05)&(k!=METAL)&(k!=HORN)]=HIDE
        if n in('hunter','raider','brute','courser','chief','smith','stoker','butcher'): k[mat&(size<.13)&((S<.34)&(V>.30)|(H>8)&(H<48)&(S>.55)&(V>.42))&(n!='butcher')]=TUFT
        if n=='courser': k[mat&(k==WOOD)&(size>.09)]=HAIR
        if n=='chief': k[mat&(k==WOOD)&(high>.86)]=CLOTH          # тулья шляпы
        if n=='rider': k[mat&(H>25)&(H<56)&(S>.35)&(size<.16)]=SCALE
        if n=='tomb': k[plain&(H>18)&(H<56)&(S<.55)&(size>.05)]=CLOTH
    if n=='pet_mosol': k[plain&(H<70)&(S<.5)]=HORN;k[plain&(H>200)]=CLOTH
    if kin=='folk':
        own=al==255;k[k==MOSS]=CLOTH;k[(k==WOOD)&(size>.22)]=CLOTH;k[(k==HORN)&(size>.05)]=CLOTH;k[plain&((al==251)|(H>8)&(H<34)&(S>.44)&(V<.62)&(high<.66)&(n!='folk_toivo')&own)&warm&(S>.30)&(V<.8)&(size>.05)&(k!=HORN)]=HIDE
        h={'folk_kuzma':(S<.42)&(V<.75)&(high>.74),'folk_marta':warm&(S>.5)&(V>.16)&(high>.66)&(H<30),'folk_miron':(S<.34)&(high>.70),'folk_rada':((H<34)|(H>345))&(S>.4)&(high>.80),'folk_savva':(S<.36)&(H<70)&(high>.70),'folk_toivo':warm&(S>.5)&(high>.74)&(size<.16)&(H>13),'folk_zarina':(V<.34)&(S<.62)&(high>.78)}.get(n,warm&(S>.38)&(high>.80));k[own&h&(k!=GEM)]=HAIR
        if n in('folk_miron','folk_rada','folk_toivo'): k[own&(S<.40)&(V>.28)&(size<.10)&(k!=HAIR)&(k!=GEM)]=TUFT
    if n=='spirit': k[plain&(S<.30)&(V>.34)]=TUFT;k[plain&(S>=.30)&blue]=CLOTH
    if n=='cinder': k[~glow&(al!=250)&(k!=HORN)&(k!=GEM)]=ROCK
    k[skin]=SKIN
def pit_(p):
    """подмышки жителей: в разговоре руки подняты, и ткань, которая в стойке спрятана в плече, выходит на свет. Чёрной ей быть нельзя"""
    x=np.abs(p[:,0]);return sm(.085,.125,x)*sm(.36,.28,x)*sm(1.16,1.24,p[:,1])*sm(1.56,1.50,p[:,1])
def coat(n,p,nn,c0,al,k,ax,rel,D,P,N,src,w,bulge,near,far,de,u=1.,tube=None):
    """цвет точек: рисунок по материалам, потом свет, тень в углах и протёртые кромки"""
    p0=p;p=p/u;col=c0.copy();big=fbm(p,6.,3);mid=fbm(p,27.,3);fine=fbm(p,120.,2);one=np.ones((len(p),3));up=nn[:,1]*.5+.5;H,S,V=hsv(c0)
    f=k==CLOTH;fold=fbm(p,(19,3.,19),3);weave=fbm(p,(420,90,420),1);col[f]=(col*(1+.30*fold+.14*big+.10*weave+.08*mid)[:,None])[f]
    f=k==METAL          # сталь и золото: небо сверху, земля снизу, пятна, царапины, патина в углах
    col[f]=smelt.metal(p[f],nn[f],c0[f],seed=sum(map(ord,n))%997)
    f=k==HORN           # кость и рог: годовые полосы поперёк, волоски вдоль, трещинки, грязь у корня
    ring=fbm(np.c_[rel[:,0]*.9,rel[:,0]*0+3,rel[:,0]*0],(26,1,1),2);cr=np.abs(fbm(p,21.,3));h_=(1+.16*ring+.12*mid+.10*big+.07*fine)*(1-.34*sm(.035,.0,cr)*sm(.42,.62,noise(p+9,15.)));col[f]=(col*h_[:,None]*mix(one,np.tile([.98,.86,.70],(len(p),1)),sm(.1,-.5,big+.5*mid)*.8))[f]
    neat=np.zeros(len(p),bool)
    if n.startswith(('star_vikhr','star_yara')): neat=np.isin(k,(HORN,CLOTH,HIDE,SHELL))&(S<.44)&(V>.60)&(al>250);col[neat]=(c0*(1+.06*big+.04*mid+.06*weave)[:,None])[neat]          # светлая ткань и эмаль чистые, как на портретах: рисунок кости давал на них грязные пятна
    if (k==WOOD).any():
        f=k==WOOD;g=grain(p,ax);col[f]=(col*(1+.58*g+.22*big+.10*fine)[:,None]*(1-.50*sm(.45,.9,-g))[:,None])[f]
    big_=n in('golem','titan');f=k==ROCK;cr=np.abs(fbm(p,13.,4));pit=sm(.70,.92,noise(p,150.))*(.4 if big_ else 1);strata=.26*fbm(p+.05*mid[:,None],(3,34,3),3) if big_ else 0;col[f]=(col*(1+strata+.22*big+.15*mid+.13*fine)[:,None]*(1-.40*sm(.022,.0,cr))[:,None]*(1-.22*pit)[:,None]*mix(one,np.tile([.94,1.04,.86],(len(p),1)),sm(.1,.7,big+.4*mid)))[f]
    if n in('golem','pet_stone'):      # тёсаные глыбы: ровная краска мазками, редкие трещины, сколы светлым, зерно; без пятен и разводов
        f=k==ROCK
        dab=fbm(p@np.array([[.82,.57,0],[-.57,.82,0],[0,0,1.]]).T,(5,16,9),3);ck=np.abs(fbm(p+3,4.6,4));on=sm(.50,.66,noise(p+1,2.6))*(n=='golem');cut=sm(.013,.004,ck)*on;lip=sm(.030,.014,ck)*sm(.010,.016,ck)*on;chip=sm(.76,.84,noise(p,26.))*sm(.45,.7,noise(p+6,5.));grain_=noise(p,210.)-.5
        q=(1+.20*dab+.13*big+.07*mid+.13*grain_)[:,None]*(1-.52*cut)[:,None];col[f]=mix(c0*q,np.clip(c0*1.38+.07,0,1),np.clip(.55*lip+.40*chip,0,1))[f]
    f=k==MOSS;tuft=noise(p,190.)-.5;col[f]=(col*(1+.34*mid+.62*tuft+.20*big)[:,None])[f]
    f=k==ICE            # лёд: у корня густой и синий, к кончику белее, внутри облака и светлые трещины
    if n=='frost' and f.any():          # лёд Хозяина Стужи как на портрете: у каждой грани свой тон от глубокой синевы до голубого, к острию и рёбрам белее, внутри светлые жилы вдоль роста
        import frostwork as FW;col[f]=FW.boss(p[f],nn[f],bulge[f],rel[f],np.load(f'{RAW}/skin/tufts/frost_ice.npz'));f=f&False
    if n.startswith('star_sever') and f.any():          # лёд Севера как на портрете: в глубине голубой, к острым краям и кверху почти белый
        az=np.arctan2(nn[:,0],nn[:,2]);fac=.5+.5*np.sin(az*3.1+3.9*nn[:,1]+1.);hh=np.clip(rel[:,1],0,1);a_=mix(mix(np.tile([.22,.62,.92],(len(p),1)),np.tile([.50,.79,.96],(len(p),1)),hh),np.tile([.80,.93,1.],(len(p),1)),np.clip(.62*sm(.24,.50,bulge)+.42*fac*(.35+.65*hh)+.10*sm(.04,.0,np.abs(fbm(p,17.,3))),0,1));col[f]=a_[f];f=f&False
    t=np.clip(rel[:,1],0,1);cr=np.abs(fbm(p,17.,3));v=.76+.34*t+.30*big+.16*mid;col[f]=np.clip(mix(col*v[:,None]*mix(np.tile([.80,.93,1.06],(len(p),1)),one,sm(.0,.7,t)),np.clip(col*1.4+.16,0,1),(.75*sm(.05,.0,cr)*sm(.35,.6,noise(p+4,11.)))),0,1)[f]
    f=k==GLASS;b=fbm(p@np.array([[.8,.6,0],[-.6,.8,0],[0,0,1.]]).T,(9.,1.2,3.),2);col[f]=np.clip(mix(col*(.86+.18*big)[:,None],np.clip(col*1.25+.22,0,1),sm(.12,.40,b)*.8),0,1)[f]
    f=k==FIRE;t=np.clip(rel[:,1]+.16*fbm(p,(30,8,30),3),0,1);col[f]=np.clip(col*(1.14-.34*t)[:,None]*mix(np.tile([1.06,1.06,.74],(len(p),1)),np.tile([1.02,.74,.44],(len(p),1)),sm(.15,1.,t)),0,1)[f]
    f=k==GEM            # камень: сверху тёмный, снизу светится, блик слева сверху
    e=rel[:,2:5];g_=.62+.62*sm(.55,-.75,e[:,1]+.18*big);spec=np.exp(-((e[:,0]-.34)**2+(e[:,1]-.42)**2)*22);col[f]=np.clip(col*g_[:,None]+.55*spec[:,None],0,1)[f]
    if n=='golem': g=al<236;t=np.clip(rel[:,1],0,1);f=(k==ICE)&g;col[f]=(c0*(.90+.20*t+.16*big+.08*mid)[:,None])[f];f=(k==CINDER)&g;col[f]=np.clip(c0*(1.04+.10*mid)[:,None],0,1)[f]          # жар и янтарь: свой цвет, без остывших пятен
    f=k==HIDE;ve=np.abs(fbm(p,24.,3));plate=(.74+.46*np.clip(rel[:,1],0,1) if n in('gear_wyrmhelm','gear_scales') else 1.)*np.ones(len(p));q=.55 if n in MOB and MOB[n][0] in('man','bone','folk') else 1.;col[f]=(col*plate[:,None]*(1+.26*q*big+.24*q*mid+.12*fine)[:,None]*(1-.34*q*sm(.045,.0,ve))[:,None]*mix(one,np.tile([1.10,.86,.66],(len(p),1)),sm(.15,.75,big+.5*mid)*.8*q))[f]          # q: выделанная кожа одежды ровнее шкуры
    if n=='star_iskra_1':          # стёганая кожа ромбами, как на портрете
        t_=np.radians(22);xl=np.abs(p0[:,0])-.215;yl=p0[:,1]-1.505;a_=xl*np.cos(t_)-yl*np.sin(t_);b_=xl*np.sin(t_)+yl*np.cos(t_);f=(k==HIDE)|(k==CLOTH)|(k==WOOD)|(k==HAIR);f&=(hsv(c0)[2]<.45);k[f]=HIDE
        col[f]=(c0*(K.quilting(p0[:,2]-.006,np.arctan2(a_,b_+.040)*.118,.034)*(1+.14*big+.10*mid))[:,None])[f]
    if (k==HAIR).any():
        W=np.where(k==HAIR)[0];wd=D[src[W]];wd=wd*np.sign((wd*wd[:,:1]).sum(-1,keepdims=True));dd=unit((wd*w[W][...,None]).sum(1));g1,g2=K.strands(p0[W],dd,P,D,None,f=(150,70) if n.startswith('gear') else (270,140) if n.startswith('pet_') else (190,90));s_=(.60*g1+.58*g2)*(.10 if n in SILK else .34 if n.startswith('pet_') else .42 if furry(n) and n!='courser' else .62 if n in MOB and MOB[n][0]!='folk' else 1);tb=np.zeros(len(W),bool)
        if tube is not None: (t1,t2,t3),tb=K.along(tube[0],p0[W],src[W],w[W],tube[1][W]);s_=np.where(tb,np.tanh(.50*t1+.85*t2+.65*t3-.10),s_)          # волосы жителей такими же прядями, как у героев
        pale=sm(.45,.80,col[W].max(1))*sm(.45,.20,S[W]);b_=col[W]*(1+(np.where(tb,.50,.40)-np.where(tb,.20,.18)*pale)*s_)[:,None];l_=np.clip(1+(.4-.2*pale)*s_,0,1);b_=np.where((S[W]<(.6 if n in TUFTED else .32))[:,None],tint(b_,l_,(.36,.44,.62)),tint(b_,l_,(.62,.26,.30))) if n in MOB or n in TUFTED else tint(b_,l_,(.62,.26,.30));col[W]=mix(b_,np.clip(col[W]*1.35+np.array([.14,.10,.05]),0,1),sm(.30,.95,s_)*.42)*(1+.12*big[W])[:,None]
    t=np.clip(rel[:,1],0,1);own=rel[:,5]*2-1;side=np.clip(np.abs(rel[:,6]),0,1)
    f=k==TUFT           # клок шерсти: у корня тёмный, к кончику светлее, волоски вдоль, каждый чуть своего цвета
    if f.any(): g=np.zeros(len(p));g[f]=lock(p[f],ax[f]);m_=.36 if furry(n) or n in PLUSH else .5 if n.startswith('star_lisa') else .55 if n.startswith('folk_') else 1.;b_=col*(1+.42*m_*g+(.045 if n in PLUSH else .13*(.4+.6*m_))*own+.10*big)[:,None]*(1.03+(.50*t-.33)*m_)[:,None];lit=np.clip(1+(.5*t+.3*g-.28)*m_,0,1);b_=np.where((S<.32)[:,None],tint(b_,lit,(.36,.44,.62)),tint(b_,lit,(.60,.28,.32)));col[f]=mix(b_,np.clip(col*1.45+np.array([.12,.08,.04]),0,1),sm(.45,1.,g*.6+t*.6)*.38*m_)[f]
    f=k==SCALE          # чешуйка: в глубине тёмная, кромка светлая, посередине ребро, цвет у каждой свой
    v=.62+.46*t+.16*sm(.45,.0,side)+.13*own+.12*mid+.08*fine;col[f]=(col*v[:,None]*mix(one,np.tile([1.12,1.22,.92],(len(p),1)),sm(.3,1.,own)*.6*t))[f]
    f=k==SHELL          # панцирь: кольца роста, крапинки, светлые потёки
    ring=np.sin(rel[:,0]/u*95+6*fbm(p,5.,2));dot=sm(.72,.86,noise(p,44.));col[f]=(col*(1+.12*ring+.24*big+.14*mid)[:,None]*mix(one,np.tile([1.5,1.35,1.18],(len(p),1)),dot*.55))[f]
    f=k==SKIN           # кожа: мягкие пятна, румянец, поры
    col[f]=(col*(1+.13*big+.12*mid+.05*fine)[:,None]*mix(one,np.tile([1.06,.90,.86],(len(p),1)),sm(.0,.6,fbm(p+7,9.,3)))*(1-.16*sm(.03,.0,np.abs(fbm(p,30.,3)))*sm(.45,.65,noise(p+3,12.)))[:,None])[f]
    f=k==FEATH          # перо: стержень посередине, бородки наискось, тёмный корень, светлый край. С версии 355 втрое спокойнее: частые бородки на листе рябили, как вязка
    barb=np.sin((rel[:,0]*1.0+side*.012)*620+3*fbm(p,40.,1));v=.82+.24*t+.10*sm(.13,.0,side)-.06*sm(.13,.30,side)*sm(.6,.3,side)+.09*own+.022*barb*sm(.1,.3,side)+.05*mid;col[f]=mix(col*v[:,None],np.clip(col*1.4+.06,0,1),sm(.70,1.,t)*sm(.3,.9,side)*.35)[f]
    f=k==WOOL           # руно: завитки
    curl=np.sin(fbm(p,9.,2)*15);col[f]=(tint(col,np.clip(.93+.05*curl+.05*mid+.16*sm(-.2,.7,bulge-.3),0,1),(.50,.36,.34))*(1.05+.06*big)[:,None])[f]
    if f.any() and os.path.exists(f'{RAW}/skin/curls/{n}.npy'): q_,on=ringlets(n,p[f],np.clip(near[f],0,1));g_=col[f]*np.where(c0[f].mean(1)[:,None]>.5,1,.97);col[f]=np.where(on[:,None],q_*c0[f],g_)
    f=k==PLANT          # мякоть кактуса: пятна, светлые точки, загар на рёбрах
    col[f]=(col*(1+.20*big+.18*mid+.08*fine)[:,None]*mix(one,np.tile([1.30,1.16,.80],(len(p),1)),sm(.2,.8,big+.6*mid)*.55)*(1+.35*sm(.80,.90,noise(p,70.)))[:,None])[f]
    f=k==CUTS           # спил: годовые кольца, трещины от середины, тёмная кромка коры
    if f.any(): e=np.linalg.norm(rel[:,2:5]*rel[:,7:10],axis=1);rm=np.maximum(rel[:,7:10].max(1),1e-4);g=e/rm;q=np.sin(e*(420 if n=='hearth1' else 900)+3.2*fbm(p,9.,2)+1.5*mid);an=np.arctan2(rel[:,2]*rel[:,7],rel[:,4]*rel[:,9]);cr=np.abs(np.sin(an*2.5+1.3*fbm(p,7.,2)));col[f]=(col*(1.02+.17*q+.10*mid+.06*fine)[:,None]*(1-.45*sm(.05,.0,cr)*sm(.05,.5,g)*sm(1.,.7,g))[:,None]*mix(one,np.tile([.80,.66,.52],(len(p),1)),sm(.86,.97,g)))[f]
    f=k==CINDER         # зола: хлопья и чёрные угольки; тем же рисуется рыхлый снег
    keep=col.copy();fl=sm(.60,.80,noise(p,62.));bl=sm(.68,.82,noise(p+4,48.));pale=c0.mean(1)>.6;col[f]=np.where(pale[:,None],col*(1+.06*big+.05*mid+.04*fine)[:,None],mix(mix(col*(1+.16*big+.16*mid+.14*fine)[:,None],np.clip(col*1.25+.10,0,1),fl*.7),col*.42,bl*.8))[f]
    if n=='king': import royalwork as RW;col=RW.paint(p0,nn,c0,col,k,al,bulge,K)          # Царь-скорпион по портрету
    if n=='bear': import bearwork as BW;col=BW.paint(p0,nn,c0,col,k,al,bulge,K,np.load(f'{RAW}/skin/tufts/bear.npz')['Q'])          # Шатун по портрету
    if (n in SILK or n=='brute') and (al==248).any() and os.path.exists(f'{RAW}/skin/tufts/{n}.npz'): import bearwork as BW;col=BW.paint(p0,nn,c0,col,k,al,bulge,K,np.load(f'{RAW}/skin/tufts/{n}.npz')['Q'])          # пряди питомцев
    if n=='titan': import cragwork as CW;f=(k==ROCK)&(al==249);col[f]=np.clip(CW.stone(p0[f],nn[f],c0[f],bulge[f],K)*1.05*[1.06,.97,.93],0,1)          # базальт тем же колотым камнем, что у голема и спящей статуи
    if n=='titan_idol':          # спящий Титан: idolwork.py
        import idolwork as IW;cc=np.round(c0*255);gn=(cc[:,1]-cc[:,2])>50;e_=np.zeros(len(p));col=IW.paint(p0,nn,c0,bulge,far,near,K,gn,(cc[:,0]-cc[:,2])>6,(np.abs(cc[:,0]-124)<2)&~gn,e_);k[:]=ROCK;k[gn]=MOSS
    if n=='necro': import gravework as GW;col=GW.paint(p0,nn,c0,col,k,al,bulge,K,hsv)          # Морок по портрету
    if n=='dragon': import scalework as SW
    if n=='dragon': col=SW.paint(p0,nn,c0,col,k,al,bulge,rel,K,np.load(f'{RAW}/skin/tufts/dragon.npz'),SCALE,HORN)          # Огнекрыл по портрету
    if n=='golem' and os.path.exists(f'{RAW}/skin/tufts/golem.npz'):          # Голем карьера по портрету: cragwork.py
        import cragwork as CW;z=np.load(f'{RAW}/skin/tufts/golem.npz');g=al<236;f=g;col[f]=CW.lava(p0[f],K);f=k==ROCK;col[f]=CW.stone(p0[f],nn[f],c0[f],bulge[f],K,p0[k==MOSS][::5]);f=k==MOSS;col[f]=CW.moss(p0[f],nn[f],c0[f],bulge[f],K);d_=np.min([np.linalg.norm(np.cross(p0*[-1,1,1]-a,(b-a)/np.linalg.norm(b-a)),axis=1)/r+9*((((p0*[-1,1,1]-a)@(b-a))/((b-a)@(b-a))-.5)**2>.36) for a,b,r in zip(z['a'],z['b'],z['r'])],0);f=g&(d_<1.35);col[f]=CW.amber(p0[f],nn[f],bulge[f],rel[f],z)
        f=g&(np.abs(np.abs(p0[:,0]+z['eye'][3])-z['eye'][0])<z['rad'][0]*1.15)&(np.abs(p0[:,1]-z['eye'][1])<z['rad'][1]*1.3)&(np.abs(p0[:,2]-z['eye'][2])<z['rad'][2]*1.6);col[f]=CW.eyes(p0[f],z)
    elif n=='golem': col[f&(al<236)]=keep[f&(al<236)]
    if n=='frost' and f.any(): z=(np.array([.74,.86,.98])+(np.array([1.,1.,1.])-np.array([.74,.86,.98]))*np.clip(.60+.34*nn[:,1]+.40*big+.25*mid,0,1)[:,None]);col[f]=mix(z,one,sm(.80,.92,noise(p+7,120.))*.9)[f]          # снег: белый, в ямках голубой, с искрами
    f=k==GRILL          # еда и глазурь: мягкие пятна, зажаристые места
    col[f]=(col*(1+.10*big+.10*mid+.06*fine)[:,None]*mix(one,np.tile([.72,.56,.42],(len(p),1)),sm(.15,.65,fbm(p+2,34.,3))*np.where((al==251)|(H>70)&(H<300),.0,.7)))[f]
    tail_=np.zeros(len(p),bool)
    if n in('star_lisa_3','star_lisa_5'):          # хвосты: волоски вдоль, см. foxtail.py
        import foxtail;f=al==255;tail_=f;col[f]=foxtail.painted(p0[f],c0[f],np.load(f'{RAW}/skin/feathers/{n.replace("star_","tails_")}.npy')*np.r_[np.tile([-1,1,1],3),1,1]);k[f]=HAIR
    pen=np.zeros(len(p),bool)          # перья звёздных нарядов: стержень, косые бородки, щели между пучками (feathers.py)
    if os.path.exists(f'{RAW}/skin/feathers/{n}.npy'):
        import feathers;Q_=np.load(f'{RAW}/skin/feathers/{n}.npy');q_,pen=feathers.painted(p0,c0,Q_*np.r_[np.tile([-1,1,1],4),np.ones(6)]);pen&=(al!=250)&(al!=251)&(al!=97);col[pen]=q_[pen];k[pen]=HAIR;print('   на перьях точек',int(pen.sum()),'из',len(p))
    wear=sm(.30,.62,bulge);amt=np.array([.40,.35,.78,.50,.55,.0,.45,.70,.0,.15,.50,.2,.0,.55,.60,.18,.0,.25,.45,.0,.25,.0,.10])[k];amt=np.where((k==HIDE)&(n in MOB),.28,amt);col=mix(col,np.clip(col*1.5+.10,0,1),wear*amt*(.55+.45*sm(-.3,.4,mid)))
    seam=np.exp(-(de/.0030)**2)*np.where(np.isin(k,(HAIR,FIRE,GLASS,TUFT,FEATH,WOOL,WEAVE,CUTS,CINDER))|((n=='frost')&(k==ICE))|((n=='necro')&(al<236)),.0,np.where(k==SKIN,.2,.40));col=col*(1-seam[:,None]);glow=(al<236)&(k!=SKIN)
    ao=np.clip(far*1.12,0,1)**.85*.55+.45;ac=np.clip(near*1.18,0,1)**1.1*.52+.48;d_=ao*ac;d_=np.where((k==TUFT)|(k==FEATH),d_*.40+.60,d_*.62+.38) if n.startswith('pet_') else np.where((k==TUFT)|(k==WOOL)|(k==FEATH),d_*.40+.60,np.where(k==HAIR,d_*.62+.38,d_)) if furry(n) else d_;d_=np.where((k==HAIR)&((n in TUFTED)|(al==248)),.5*d_+.5+.18*(1-d_)*(al==248),d_);d_=np.where((k==CINDER)|(k==HAIR)|(k==TUFT),.42*d_+.58,d_) if n=='frost' else d_;d_=np.where(pen,.45*d_+.55,d_);d_=np.where(k==SKIN,.50*d_+.50,d_) if n in HULKS else d_;d_=np.maximum(d_,.66*pit_(p)) if n.startswith('folk_') else d_;up=np.where(belly_(p)>.5,np.maximum(up,.5),up) if n=='bear' else up;d_=np.maximum(d_,SW.HOT[0]) if n=='dragon' else d_;d_=np.maximum(d_,.92*belly_(p)) if n=='bear' else d_;d_=np.where(glow,.45*d_+.55,np.where(k==WEAVE,.35+.65*d_,d_));col=tint(col,d_*np.clip(.84+.28*up,0,1.12))
    if neat.any(): dn=np.maximum(d_,.58);col[neat]=tint(c0*(1+.06*big+.04*mid+.06*weave)[:,None],dn*np.clip(.86+.24*up,0,1.08))[neat]
    if tail_.any(): q_=foxtail.painted(p0[tail_],c0[tail_],np.load(f'{RAW}/skin/feathers/{n.replace("star_","tails_")}.npy')*np.r_[np.tile([-1,1,1],3),1,1]);e=.62+.38*d_[tail_];col[tail_]=np.clip(q_*(e/e.mean())[:,None]**np.array([.8,1.1,1.25]),0,1)          # у хвостов тень тёплая, без синевы
    for g in(~glow&~tail_,glow&~tail_):          # средняя светлота вещи остаётся прежней
        e=g&(far>.5) if n in MOB else g          # у врагов считаем только открытые места, иначе тёмные углы осветлят всё остальное
        if e.sum()>50 and n not in('golem','dragon','king','necro','bear','titan_idol'): col[g]=np.clip(col[g]*(1.02*c0[e].mean()/max(col[e].mean(),1e-3)),0,1)
    return col
TOTS=('pet_cub','pet_fawn')          # питомцы по портретам (версия 404): пряди mane.py и волоски totwork.py
HULKS=('brute','butcher','smith','stoker')          # громилы: кожа не темнеет до бурой (версия 406)
SILK=TOTS+('wolf','snowwolf','deer','paledeer','boar','rabbit','goat','ram','ashgoat','hound','camel','courser','yeti')          # звери, у которых шкура нарисована волосками totwork.silk, а клоков мало (версия 405)
SIZE_=dict(rabbit=1.1)          # во сколько раз волоски зверя крупнее, чем у питомцев
PLUSH=('pet_cub','pet_pup','pet_fawn','wolf','snowwolf','deer','paledeer','boar','rabbit','goat','ram','ashgoat','hound','camel','courser','bear')          # детёныши с мягкой шерстью (версия 383): длинные тихие пряди и тонкие волоски вместо чешуек
def fells(z,p,nn,col,body=None,soft=False,suit=None):
    """нарисованная шерсть гладкого зверя (версия 372): мягкие пряди внахлёст вдоль роста, корень в тени соседней, кончик светлее. Прядь красится по своему корню, поэтому пятна сходятся зубцами меха. Куда растёт и какой длины, записал fur.record"""
    X_=np.array([-1,1,1.]);P,N_,D_,S=z['P']*X_,z['N']*X_,z['D']*X_,z['S'];T=cKDTree(P);rng=np.random.default_rng(5);pk=rng.permutation(len(p))[:60000];q=p[pk];_,j=T.query(q,workers=1);R=S[j]*(.21 if soft else .27);keep=[];off=np.zeros(len(q),bool);t=cKDTree(q)
    for i in range(len(q)):
        if off[i]: continue
        keep.append(i);off[t.query_ball_point(q[i],R[i])]=True
    c=q[keep];own_=col[pk[keep]];j=j[keep];n_,d_,l=nn[pk[keep]],D_[j],S[j];d_=unit(d_-n_*(d_*n_).sum(1)[:,None]);a=rng.normal(size=len(c))*(.10 if soft else .20);x_=np.cross(n_,d_);d_=unit(d_+x_*a[:,None]);x_=np.cross(n_,d_);l=l*rng.uniform(.85,1.2,len(c))*(1.35 if soft else 1.);own=rng.normal(size=len(c)).clip(-1.5,1.5)
    _,i=cKDTree(c).query(p,k=9,workers=1);e=p[:,None]-c[i];u=(e*d_[i]).sum(2)/(l[i]*.70)+.35;v=(e*x_[i]).sum(2)/(l[i]*(.165 if soft else .235));ok=(nn[:,None]*n_[i]).sum(2)>.2;w=np.where(u<.45,1.,np.sqrt(np.clip((1.02-u)/.57,0,1)))*np.clip((u+.35)*4,0,1);ins=(np.abs(v)<w)&(u>-.3)&(u<1.02)&ok;g=np.where(ins,u,-9);b=g.argmax(1);r=np.arange(len(p));hit=g[r,b]>-5;u,v,w=u[r,b],v[r,b],np.maximum(w[r,b],.05);i=i[r,b]
    shade=.70+.42*sm(-.05,.95,u)-.14*sm(.60,1.,np.abs(v)/w)+.05*own[i];
    if soft: shade=.85+.24*sm(-.05,.95,u)-.07*sm(.55,1.,np.abs(v)/w)+.030*own[i]+.04*np.clip(fbm(p,9.,2)*1.5,-1,1)
    if 'Q' in z: TQ=cKDTree(z['Q']*X_);CQ=z['CQ'];e_,g_=TQ.query(p,workers=1);root=CQ[TQ.query(c,workers=1)[1]][i];on=(np.clip(1.6-e_/.012,0,1) if body is None else np.where(body,1.,np.clip(1.6-e_/.012,0,1)))[:,None];k_=1+(np.clip((np.where(hit[:,None],root,CQ[g_])+.01)/(col+.01),.12,2.2)-1)*on;hit_=np.ones(len(p),bool)      # масть берётся из облака точек, вершины сами по себе гладкие
    else: k_=np.clip((own_[i]+.02)/(col+.02),.42,2.2);hit_=hit
    if suit is not None: k_=1+(suit(z,p,nn,col,K)-1)*(on if 'Q' in z else 1.)          # границы пятен отдельными волосками (версия 405)
    near_=T.query(p,workers=1)[1];
    if 'FQ' in z: FT=cKDTree(z['FQ']*X_);FC=z['FC'];a_,b_=FT.query(c,workers=1);root=np.where((a_<.012)[:,None],FC[b_],own_)[i];d_,g_=FT.query(p,workers=1);flat_=FC[g_];k_=np.where(z['face'][near_][:,None]&(d_<.012)[:,None],np.clip((np.where(hit[:,None],root*(.45 if soft else .8)+flat_*(.55 if soft else .2),flat_)+.01)/(col+.01),.12,2.4),k_)
    elif 'face' in z: k_=np.where(z['face'][near_][:,None],np.clip((own_[i]+.02)/(col+.02),.42,2.2),k_)
    far=z['far'][near_];hit&=~far;shade=np.where(hit,shade,.84);M_=z['M'][near_] if 'M' in z else np.where(far,0.,1.);shade=1+(shade-1)*M_;k_=1+(k_-1)*M_[:,None];return np.where(far,1.,shade),np.where((hit_&~far)[:,None],k_,1.)      # морда, уши и голые ноги отлиты со своей росписью: прядей на них нет
def ringlets(n,p,near):
    """завитки руна: у каждого облачка своя улитка, мягкая тёплая бороздка и пряди вдоль неё. Середины облачков записал quads.py"""
    z=np.load(f'{RAW}/skin/curls/{n}.npy');c=z[:,:3]*[-1,1,1];N_=z[:,3:6]*[-1,1,1];D_=z[:,6:9]*[-1,1,1];R=z[:,9];d,i=cKDTree(c).query(p,k=5,workers=1);j=(d/R[i]).argmin(1);on=d[np.arange(len(p)),j]<R[i[np.arange(len(p)),j]]*1.9;i=i[np.arange(len(p)),j]
    X=np.cross(N_[i],D_[i]);e=p-c[i];e=e-N_[i]*(e*N_[i]).sum(1)[:,None];x,y=(e*X).sum(1),(e*D_[i]).sum(1);hand=np.where(np.sin(i*12.9)>0,1.,-1.);r=np.hypot(x,y)/R[i]*(1+.10*fbm(p,14.,2));a=np.arctan2(y,x)*hand+np.sin(i*7.3)*3
    turn=2.05+.35*np.sin(i*4.7);s=r*turn-a/(2*np.pi);q=s%1.;g=np.minimum(q,1-q);deep=sm(.20,.02,g)*sm(.06,.22,r);hair=np.sin(s*2*np.pi*5+2.2*fbm(p,30.,2));top=sm(.16,.46,g)
    tube=np.sin(np.pi*q)**.75*sm(1.16,.86,r)+(r<.16)*.3;v=.60+.46*np.clip(tube,0,1)-.10*deep+.020*hair*top+.04*np.sin(i*3.1);return mix(np.array([.60,.46,.38])[None]*np.ones((len(p),1)),np.ones((len(p),3))*1.06,np.clip((v-.45)/.58,0,1)),on
def lock(p,ax):
    """волоски вдоль клока"""
    a=(p*ax).sum(1);r=p-a[:,None]*ax;return np.clip(fbm(r*120+ax*(a*9)[:,None],1.,3)*1.7,-1,1)
def grain(p,ax):
    """древесина: длинные волокна вдоль куска"""
    a=(p*ax).sum(1);r=p-a[:,None]*ax;r=r+.012*(noise(p,9.)-.5)[:,None];g=fbm(r*62+ax*(a*4)[:,None],1.,3)*1.5;ring=np.sin((r.sum(1)*260+5*noise(p,(7,7,7))*2)+a*3)*.30;return np.clip(g+ring,-1,1)
K.TONES['gear']=((338,376,.55,1.01,2,.96,.84,None),(255,300,.40,1.01,0,.95,.90,None),(160,185,.60,1.01,4,.90,.84,None),(70,120,.60,1.01,-8,.86,.80,None))          # чистые краски чуть глуше, как у самих героев
MAGMA=249          # альфа камня с раскалёнными трещинами: рыжие точки рисунка светятся сами, см. EmberLit.shader
# кто ещё с жаром внутри: какие точки камень или чешуя (H,S,V), во что их перекрасить (None — как есть), насколько густо идут трещины
EMBER=dict(lavabeetle=(lambda H,S,V:(H>195)&(H<285)&(S>.12),(.98,.78,.86),.75),lavaturtle=(lambda H,S,V:(H>195)&(H<300)&(S<.6),(.56,.50,.60),.6),cinder=(lambda H,S,V:(V<.5),(.80,.76,.82),1.),salamander=(lambda H,S,V:((H<16)|(H>325))&(V<.62),None,.7))
def smoulder(m,n):
    ok,tint,_=EMBER[n];P=(m['P']*m['sc']).astype(float);C=m['C']=m['C'].copy();a=C[:,3].astype(int);H,S,V=hsv(C[:,:3]/255.);hot=(a<200)&((H<56)|(H>345))&(S>.5)&(V>.5);f=((a==255)|(a==251))&ok(H,S,V);m['seam']=P[hot] if hot.any() else np.full((1,3),99.)
    if tint: C[f,:3]=np.round(255*np.clip(V[f][:,None]*np.array(tint),0,1))
    C[f,3]=MAGMA;print(n,'камня с жаром',round(f.mean(),2),'точек жара',hot.sum());return m
def molten(m):
    """Титан до росписи: нутро ровно светлое (тёмную корку и жилы даст рисунок), базальт темнее и помечен, что его трещины светятся"""
    P=(m['P']*m['sc']).astype(float);T=m['T'];cp=K.comps(K.weld(P),T);C=m['C']=m['C'].copy();a=C[:,3].astype(int);H,S,V=hsv(C[:,:3]/255.);body=np.zeros(len(P),bool);b=np.array([np.ptp(P[np.unique(T[cp==i]),1]) for i in range(cp.max()+1)]);body[T[b[cp]>1.5]]=True;body&=a<100
    C[body,:3]=np.round(255*mix(np.tile([1.,.50,.15],(body.sum(),1)),np.array([1.,.74,.32]),np.clip(noise(P[body],4.)*1.3-.1,0,1)));f=(a==255)&((S<.30)|(H>200))&~((S>.45)&(H>330));C[f,:3]=np.round(C[f,:3]*np.array([.52,.52,.60]));C[f,3]=MAGMA
    hot=(a<100)&~body&(H>4)&(H<56)&(S>.4);v=C[hot,:3]/255.;top=v.max(1,keepdims=True);own=np.zeros(len(P),int);own[T.ravel()]=np.repeat(cp,3);mid=np.bincount(own,S)/np.maximum(np.bincount(own),1);seam=(mid[own][hot]>.80)[:,None];C[hot,:3]=np.round(255*np.where(seam,mix(v/top,np.tile([1.,.52,.12],(len(v),1)),.6),v/top*(.80+.20*top)));m['seam']=P[hot][seam[:,0]];C[(a==13)&hot&(mid[own]<=.80),3]=12;return m          # знаки, грива и борода горят в полную силу, без тени в складках
def magma(p,nn,col,c0,k,al,size,far,near,bulge,marks,rel,L_=1.,many=1.,big=True):
    """в щелях остывающая лава с коркой, по глыбам бегут раскалённые трещины, края у щелей подсвечены снизу"""
    p=p/L_;marks=marks/L_;core=(al<100)&(size>.6)&big;warp=p+.045*np.c_[fbm(p+3,7.,2),fbm(p+7,7.,2),fbm(p+11,7.,2)];t=np.clip(col/np.maximum(2*c0,.02),0,1);near_=cKDTree(p[core][::3]).query(p,workers=2)[0] if core.any() else np.full(len(p),9.)
    v1=np.abs(fbm(warp,6.5,3));v2=np.abs(fbm(warp+5,16.,2));vein=np.maximum(sm(.20,.0,v1),.75*sm(.15,.0,v2));h=np.clip(vein*.95+.30*fbm(p,4.,2)+.08,0,1);x=np.array([0,.28,.55,.82,1.]);Y=np.array([[.13,.03,.03],[.46,.10,.03],[.92,.32,.06],[1.,.70,.22],[1.,.95,.62]]);L=np.stack([np.interp(h,x,Y[:,i]) for i in range(3)],1);t=np.where(core[:,None],np.clip(L/np.maximum(2*c0,.02),0,1),t)
    # грива и борода: у корня тёмно-рыжие, к кончику жёлтые, со струями вдоль языка
    H,S,V=hsv(c0);tongue=(al==12)&big;jet=np.abs(fbm(p*np.array([1.,.35,1.])+rel[:,5:6]*9,26.,2));x=np.array([0,.30,.60,.85,1.]);Y=np.array([[.72,.10,.02],[1.,.27,.03],[1.,.49,.06],[1.,.74,.18],[1.,.92,.55]]);h=np.clip((np.where(H>300,H-360,H)-8)/27.+.20*(sm(.22,.0,jet)-.45),0,1);F_=np.stack([np.interp(h,x,Y[:,i]) for i in range(3)],1);t=np.where(tongue[:,None],np.clip(F_/np.maximum(2*c0,.02),0,1),t)
    r=al==MAGMA;b=t*(.86+.30*sm(.42,.72,bulge))[:,None];c1=np.abs(fbm(warp+2,4.2,3));c2=np.abs(fbm(warp+9,8.,2));m1=sm(.34,.54,noise(p+1,3.2)-.22*(1-many));m2=sm(.50,.68,noise(p+8,4.4)-.22*(1-many));q=np.maximum(sm(.050,.010,c1)*m1,sm(.036,.006,c2)*m2);g=np.maximum(np.exp(-c1/.070)*m1,np.exp(-c2/.050)*m2);e=np.maximum(np.exp(-near_/.040)*.95*sm(1.,.60,near),np.exp(-near_/.12)*.40*sm(1.,.6,far));e=np.maximum(e,.62*np.exp(-cKDTree(marks).query(p,workers=2)[0]/.022));sc=(k==SCALE)&r;gap=np.maximum(sm(.86,.58,near),.55*sm(.98,.84,far)*sm(.95,.70,near))*sm(.36,.58,noise(p+4,2.4));q=np.where(sc,gap,q);g=np.where(sc,gap*.6,g);e=np.where(sc,0,e);hot=np.clip(np.maximum(q,np.maximum(e,.50*g)),0,1)[:,None]          # у чешуи жар виден в щелях между пластинами
    b=mix(b*(1-.35*g[:,None]),np.stack([np.full(len(p),1.),.10+.75*np.maximum(q,e*.7)**2,np.zeros(len(p))],1),hot);return np.where((core|r|tongue)[:,None],np.where(r[:,None],b,t)*2*c0,col)
SLIM={'king':.89,'courser':.86,'stoker':.84}
TUFTED={n:np.load(f'{RAW}/skin/tufts/{n}.npz') for n in('frost',) if os.path.exists(f'{RAW}/skin/tufts/{n}.npz')}          # боссы с волосами и мехом героев: точки прядей и середина головы записал elder.py
def outlaw(h):
    """враг-человек с лицом от mien.py: сдвиг и рост головы записал bandits.py"""
    f=f'{RAW}/skin/tufts/face_{h}.npz'
    if not os.path.exists(f): return None
    import outlaws;K.MORE[h]={k:v for k,v in outlaws.FACE[h][1].items() if k!='low_'};z=np.load(f);return z['d'],float(z['k'])
def visage(h,p,nn,col,c0,al,near):
    """лицо жителя: тени, морщины и румянец с портрета героя (кого, сказано в lands.json, of), переведённые в свой цвет кожи"""
    if h in TUFTED: import elder;K.MORE[h]=elder.FACE_;c=np.array([0,1.55,.01]);p=(p-TUFTED[h]['h'])/elder.S_+elder.C_;p=(p-c)*1.16+c          # большая голова снова становится головой героя
    if h in TUFTED: import mien;q=K.head(p);e=(np.linalg.norm(np.c_[np.abs(q[:,0]),q[:,1:]]-mien.EYE,axis=1)<.0305)&(np.abs(al-187)>=6)&(al<236);col=np.where(e[:,None],np.clip(c0*1.12,0,1),col)          # горящие глаза остаются яркими
    if n_:=outlaw(h): d,k_=n_;c=np.array([0,1.55,.01]);p=(p*[-1,1,1]-d-c)*1.16/k_*[-1,1,1]+c          # голова врага становится на место головы героя
    q=K.head(p);f=np.where((np.abs(al-187)<6)&(q[:,1]>1.54))[0]
    if h not in K.LANDS or not len(f): return col
    pc,w,tone=K.face(h,p[f],nn[f],c0[f]);base=np.median(c0[f][near[f]>.6],0);L=K.LANDS[h];r=pc/np.maximum(tone,.02);g=r.mean(1,keepdims=True);r=(g+(r-g)*L.get('hue',.7))*np.minimum(1,L.get('top',9)/np.maximum(g,.02));soft=np.clip(near[f]*.5+.55,0,1)[:,None]
    t=col.copy();t[f]=mix(col[f],np.clip(base*r*L.get('lift',1.06),0,1)*soft,w*L.get('hold',.92));return t
def camp(n,p,c):
    """костры: из чего кусок, записал camp.py; ковры и шкуры уже нарисованы картинкой, она заменяет цвет вершин"""
    import camp as Q;p=p*[-1,1,1];z=np.load(f'{RAW}/skin/camp/{n}.npz');_,i=cKDTree(z['P']).query(p,workers=1);K_=z['K'][i].astype(int);H,S,V=hsv(c);to={Q.STONE:ROCK,Q.LOG:WOOD,Q.END:CUTS,Q.IRON:METAL,Q.FOOD:GRILL,Q.ASH:CINDER,Q.PLAIN:SKIN,Q.CLAYW:HIDE,Q.LEAF:SKIN,Q.BONE:HORN};k=np.array([WEAVE if q%100==Q.RUG else to[q] for q in K_.tolist()]);k[(k==ROCK)&(H>62)&(H<150)&(S>.26)]=MOSS;c=c.copy()
    for j in range(int(z['n'])):
        f=(K_==Q.RUG+100*j)
        if not f.any(): continue
        a=z[f'm{j}'];t=Q.Pic(nd.uniform_filter(z[f'i{j}']/255.,(3,3,1)),a[0],a[1],(a[2],a[4]),0);t.c=np.array(a[2:5]);t.t=Q.trimesh.transformations and __import__('scipy.spatial.transform',fromlist=['Rotation']).Rotation.from_quat(a[5:9]);c[f]=t.take(p[f])
    return k,c
def thing(n):
    """вещь до развёртки, но уже в тонах героя, который её носит: наряды в его красках, снаряжение чуть глуше"""
    m,f,mk=K.plain(where(n))
    if n.startswith('folk_'): m['C']=K.retone('folk',m['C'],more=K.FOLK.get(n[5:],()))
    if n not in ALONE: m['C']=K.retone(n.split('_')[1] if n.startswith('star') else 'gear',m['C'],more=K.PLATES.get(n.split('_')[1],()) if n.startswith('star') else ()) if not n.startswith(('wear_','hen')) else m['C']
    if n.startswith('star_sever'): C=m['C']=m['C'].copy();H,S,V=hsv(C[:,:3]/255.);C[(np.round(C[:,3])!=250)&(H>165)&(H<250)&(S>.28),:3]=(170,222,250)          # лёд одного цвета, рисунок целиком на листе
    if n in SLIM:          # точек после развёртки больше, чем вмещает модель: убираем лишние грани там, где поверхность почти плоская
        P=m['P']*m['sc'];t=lean.fewer(P,m['T'],int(len(m['T'])*SLIM[n]),.0025,np.c_[m['C'][:,:3]/255.,m['N']].astype('f4'));u,t=np.unique(t,return_inverse=True);m['T']=t.reshape(-1,3);m.update({q:m[q][u] for q in 'PNCS'})
    if n=='titan': m=molten(m)
    if n in EMBER: m=smoulder(m,n)
    if n=='dragon': import scalework as SW;m=SW.label(m,np.load(f'{RAW}/skin/tufts/dragon.npz'),MAGMA)
    return m,f,mk
def chart(Q,T,N,DENS,co,area,gk,cp):
    """развёртка с заданной плотностью, размер листа какой выйдет"""
    import xatlas
    a=xatlas.Atlas();a.add_mesh((Q*30.).astype(F),T.astype(np.uint32),N.astype(F));co[1].texels_per_unit=DENS/30.;R=int(np.sqrt((area*gk[cp]**2).sum()/.62)*DENS)+8;co[1].resolution=R;a.generate(*co)
    for _ in range(8):
        if a.atlas_count==1: break
        R=int(R*1.08)+2;co[1].resolution=R;a.generate(*co)
    vm,ix,uv=a[0];W=int(max(a.width,a.height));old=K.SIZE;K.SIZE=W;uv=uv*np.array([a.width,a.height])/W;ix=ix.astype(int).reshape(-1,3);vm=vm.astype(int);uv,lost=K.rescue(Q[vm],ix,uv,DENS);K.SIZE=old;return vm,ix,uv,lost,W
def crumbs(P,N,T,grow,size):
    """развёртка; если точек выходит больше, чем может быть у модели, самые мелкие детали остаются без рисунка: все их точки встанут на одно серое место листа (uv меньше нуля). Последним отдаёт треугольники, которым рисунок достался"""
    for least,inner in((0,0),(0,1),(.012,1),(.018,1),(.025,1),(.035,1),(.05,1),(.08,1)):          # сначала без рисунка остаётся то, чего не видно снаружи (grow<.3)
        on=np.where((size>=least)&((grow>.3)|(not inner)))[0];use,b=np.unique(T[on],return_inverse=True)
        if least<.08 and K.unwrap(P[use],N[use],b.reshape(-1,3),grow[on],True)+len(np.unique(np.delete(T,on,0)))>=65400: continue          # сначала только счёт: раскладка по листу в десять раз дольше
        vm,ix,uv,lost=K.unwrap(P[use],N[use],b.reshape(-1,3),grow[on]);vm=use[vm];u,back=np.unique(np.delete(T,on,0),return_inverse=True)
        if len(vm)+len(u)<65400: break
    full=np.zeros_like(T);full[on]=ix;off=np.ones(len(T),bool);off[on]=False;full[off]=back.reshape(-1,3)+len(vm);print(f'без рисунка то, чего не видно, и детали мельче {2*least} м') if inner else None;return np.r_[vm,u],full,np.r_[uv,np.full((len(u),2),-1.)],lost,on
def back_(n,c,g):
    """изнанке перьев звёздного наряда хватает половины точек листа: лицо важнее"""
    f=f'{RAW}/skin/feathers/{n}.npy'
    if not os.path.exists(f): return np.ones(len(c))
    import feathers;I=feathers.nearest(c,np.load(f)*np.r_[np.tile([-1,1,1],4),np.ones(6)]);Q=np.load(f)*np.r_[np.tile([-1,1,1],4),np.ones(6)];return np.where((I>=0)&((g*Q[I,9:12]).sum(1)<0),.5,1.)
def face_first(n,C,T,c,P):
    """у врагов с прядями (outlaws.py) на лицо и волосы идёт в полтора раза больше точек листа, чем на одежду"""
    a=np.round(C[T,3]);h=(a==248).all(1)
    return np.where(h|((np.abs(a-187)<6).all(1)&(c[:,1]>P[:,1].max()*.70)),1.5,1.) if n in MOB and h.any() else 1.
def lidded(m):
    """точки верхних век: у зверей они на костях LidsL и LidsR"""
    L=[K.bone(m['head'],x) for x in('LidsL','LidsR')];S=m['S'];return np.isin(S[:,0],[x for x in L if x>=0])&(S[:,4]>127) if m['k'] and max(L)>=0 else None
def tile(n,DENS):
    """красит одну вещь: свой лист нужного размера. DENS меньше нуля — лист заданного размера только для неё"""
    import xatlas
    m,f,mk=thing(n);P=(m['P']*m['sc']).astype(float);N=unit(m['N'].astype(float));C=m['C'];T=m['T'];x=P[T];c=x.mean(1);g=unit(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]));g=g*np.where((g*N[T].mean(1)).sum(1)<0,-1,1)[:,None];lit=K.Light(P,N,T,K.stand(m,P,N,m['S']));ray=lit.a[0][0];vis=lit.seen(24,10)
    if n=='titan': vis=np.where((C[T,3]<100).all(1),np.maximum(vis,.03),vis)          # лава видна в каждую щель
    cp=K.comps(K.weld(P),T);cnt=cp.max()+1;area=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)/2;first=[None]*cnt;mid=np.zeros((cnt,3));axis=np.zeros((cnt,3));lo=np.zeros(cnt);ln=np.ones(cnt);half=np.ones((cnt,3));size=np.zeros(cnt);flat=np.zeros((cnt,3));wide=np.ones(cnt);u=1.7 if n in BOSS else .9 if n.startswith('pet_') else 1.2 if n in MOB and MOB[n][0]!='folk' else 1.;o_=np.argsort(cp,kind='stable');b_=np.searchsorted(cp[o_],np.arange(cnt+1))
    for i in range(cnt):
        v=P[np.unique(T[o_[b_[i]:b_[i+1]]])];mid[i]=(v.min(0)+v.max(0))/2;half[i]=np.maximum((v.max(0)-v.min(0))/2,1e-4);e=v-v.mean(0);_,_,A=np.linalg.svd(e,full_matrices=False);a=A[0]
        t=e@a;r=np.linalg.norm(e-t[:,None]*a,axis=1);h=np.median(t);a=a if r[t>h].mean()<r[t<=h].mean() else -a;t=(v@a);axis[i]=a;lo[i]=t.min();ln[i]=max(np.ptp(t),1e-4);size[i]=ln[i]/2;flat[i]=A[1] if len(A)>1 else 0;wide[i]=max(np.ptp(v@flat[i])/2,1e-4)          # ось смотрит туда, где кусок тоньше: это кончик
    eyes=glance.load(n) if n in glance.LIVE else [];ek=glance.parts(eyes,P,T,cp,cnt,C,lidded(m)) if eyes else None;vis=np.where(ek[0][cp]>=3,np.maximum(vis,.5),vis) if eyes else vis          # веки спрятаны, пока глаз открыт, но красить их надо целиком
    co=(xatlas.ChartOptions(),xatlas.PackOptions());co[0].max_cost=6.;co[0].normal_seam_weight=.6;co[1].padding=2;co[1].bilinear=True;grow=np.where(vis<.025,.22,1.)*(1.25 if n.startswith('gear') else .80 if n.endswith('_5') else 1.);grow=grow*face_first(n,C,T,c,P)*(np.where(np.bincount(cp)[cp]==18,.45,1.) if n.startswith('folk_') else 1.);grow=grow*np.where((ek[0]>0)&(ek[0]!=2),2.4,1.)[cp] if eyes else grow;grow=grow*back_(n,c,g);gk=np.array([np.average(grow[cp==i],weights=area[cp==i]+1e-9) for i in range(cnt)]);sh=np.zeros(len(P),int);sh[T.ravel()]=np.repeat(cp,3);Q=P*gk[sh][:,None]
    old=K.SIZE;DENS_=DENS<0
    if n in TUFTED: d_,_=cKDTree(TUFTED[n]['v']*[-1,1,1]).query(P,workers=1);wool=np.bincount(sh,d_<.0025,minlength=cnt)>.8*np.maximum(np.bincount(sh,minlength=cnt),1);print('кусков из прядей',int(wool.sum()),'из',cnt);size_=np.where(wool,9.,size)          # пряди без рисунка не остаются, сначала мелкие заклёпки
    else: size_=size
    if DENS_: K.SIZE=W=int(-DENS);K.COST[:]=(14.,.2) if n in('king','frost') or n in MOB and len(P)>45000 else (6.,.6);vm,ix,uv,lost,on=crumbs(P,N,T,grow,size_[cp]);DENS=lost[3];lost=lost[-1];assert len(vm)<65500,f'{n}: точек {len(vm)}, а можно 65535, нужны куски крупнее (COST)'
    else: vm,ix,uv,lost,W=chart(Q,T,N,DENS,co,area,gk,cp)
    K.SIZE=W;i,t,w=K.raster(uv,ix[on] if DENS_ else ix);K.SIZE=old;gray=None
    if DENS_:
        t=on[t]
        if len(on)<len(T): q=np.zeros((W,W),bool);q.ravel()[i]=True;d=nd.distance_transform_edt(~np.pad(q,1,constant_values=True))[1:-1,1:-1];gray=np.unravel_index(d.argmax(),d.shape);assert d.max()>=3,n+': нет места под серое пятно';uv[uv[:,0]<0]=((gray[1]+.5)/W,(gray[0]+.5)/W)
    tri=ix[t];src=vm[tri];p=(P[src]*w[...,None]).sum(1);nn=unit((N[src]*w[...,None]).sum(1));c0=(C[src][...,:3]*w[...,None]).sum(1)/255;al=np.round(C[src[:,0],3]).astype(int);see=vis[t]>.02;see=see|wool[cp[t]] if n in TUFTED else see;o=c0.copy();s=np.where(see)[0]
    p=p[s];nn=nn[s];c1=c0[s];al=al[s];src=src[s];w=w[s];ct=cp[t[s]];ax=axis[ct];rel=np.c_[(p*ax).sum(1)-lo[ct],((p*ax).sum(1)-lo[ct])/ln[ct],(p-mid[ct])/half[ct],np.random.default_rng(3).random(cnt)[ct],((p-mid[ct])*flat[ct]).sum(1)/wide[ct],half[ct]]
    far=lit.at(src,w,20,.30*u*u,1);near=lit.at(src,w,14,.035*u,2);bulge=1-shade(ray,p-nn*.0015*u,-nn,12,.012*u,off=.0,seed=3);de,_=cKDTree(K.edges(P,T,C,N)).query(p,workers=1);k=stuff(n,c1,al,size[ct],(mid[ct][:,1]-P[:,1].min())/np.ptp(P[:,1]))
    if n in TUFTED: k[wool[ct]&(al!=250)]=HAIR;d_,_=cKDTree(TUFTED[n]['fur']*[-1,1,1]).query(P,workers=1);k[(np.bincount(sh,d_<.0025,minlength=cnt)>.8*np.maximum(np.bincount(sh,minlength=cnt),1))[ct]&wool[ct]&(al!=250)]=TUFT          # меха: матовые клочья без шёлкового блеска волос, иначе опушка читалась стальными осколками
    if n=='ghost': k[(np.bincount(ct,np.abs(al-189)<1,minlength=cnt)>0)[ct]]=HAIR
    D=K.flow(P,N,T) if (k==HAIR).any() else None
    vest=np.load(f'{RAW}/skin/coat/{n}.npz') if os.path.exists(f'{RAW}/skin/coat/{n}.npz') else None
    if vest is not None and D is not None: d_,j_=cKDTree(vest['P']*[-1,1,1]).query(P,workers=1);e_=(vest['D']*[-1,1,1])[j_];e_=unit(e_-N*(e_*N).sum(1)[:,None]);D=np.where((d_<.05)[:,None],e_,D)
    if n in CAMP: k,c1=camp(n,p,c1)
    lock=np.zeros(cnt,bool);tube=None
    if (n.startswith('folk_') or n in TUFTED or n in MOB and (al==248).any()) and (k==HAIR).any():          # куски, которые почти целиком волосы: им достаётся метка LOCK и шёлковый блеск
        al_=np.round(C[:,3]);cv=sh;pl=(al_==255)&(n.startswith('folk_') or n in TUFTED)|(al_==248);lock=(np.bincount(ct,k==HAIR,minlength=cnt)>.6*np.maximum(np.bincount(ct,minlength=cnt),1))&(np.bincount(cv,~pl,minlength=cnt)<1);tube=(K.tresses(P,T,lock[cp]),t[s])
    if vest is not None and 'FQ' in vest: e_,j_=cKDTree(vest['P']*[-1,1,1]).query(p,workers=1);k=np.where((k==TUFT)&(al==255)&vest['mug'][j_]&(vest['M'][j_]>0)&(cKDTree(vest['FQ']*[-1,1,1]).query(p,workers=1)[0]<.010),HAIR,k)          # морда с прядями такая же шерсть, как на боках
    o[s]=coat(n,p,nn,c1,al,k,ax,rel,D,P,N,src,w,bulge,near,far,de,u,tube)
    if vest is not None: f=(k==HAIR)&(al>=236)&~((n in('bear','brute') or n in SILK)&(al==248));g_,c_=fells(vest,p[f],nn[f],c1[f],(np.bincount(sh,minlength=cnt)>120)[ct][f],n in PLUSH,(lambda *a:__import__('totwork').suit(*a,SIZE_.get(n,2.1))) if n in SILK and n not in TOTS else None);o[s[f]]=np.clip(o[s[f]]*(1+(g_-1)*(.25 if n=='pet_fawn' else .55 if n in TOTS else .30 if n in SILK else 1.))[:,None]*c_,0,1)
    if vest is not None and n in SILK: import totwork;o[s[f]]=totwork.coat(vest,p[f],nn[f],o[s[f]],c1[f],K,.5 if n=='pet_fawn' else 1.,1. if n in TOTS else SIZE_.get(n,2.1))          # волоски вдоль шерсти, как на портрете
    if vest is not None and os.environ.get('LOG'): h_=(np.bincount(sh,minlength=cnt)>120)[ct][f];far_=vest['far'][cKDTree(vest['P']*[-1,1,1]).query(p[f],workers=1)[1]] if 'far' in vest else np.zeros(f.sum(),bool);q_=(o[s[f]].mean(1)/np.maximum(c1[f].mean(1),.01));print('свет: шкура %.3f клоки %.3f голова %.3f'%(np.median(q_[h_&~far_]),np.median(q_[~h_&~far_]),np.median(q_[far_]) if far_.any() else 0),np.median(c1[f][h_&~far_],0).round(2),np.median(c1[f][~h_&~far_],0).round(2));z_=~(np.bincount(sh,minlength=cnt)>120)[ct];print('мелкие куски: породы',np.bincount(k[z_]),'метки',np.unique(al[z_].round(),return_counts=True))
    if n.startswith('folk_') or n in TUFTED or n in K.LANDS: o[s]=visage(n.replace('folk_',''),p,nn,o[s],c1,al,near)
    if n=='titan': o[s]=magma(p,nn,o[s],c1,k,al,size[ct],far,near,bulge,m['seam'],rel)
    if n in EMBER: o[s]=magma(p,nn,o[s],c1,k,al,size[ct],far,near,bulge,m['seam'],rel,np.ptp(P,axis=0).max()/3.45*(.62 if n=='dragon' else 1.),EMBER[n][2],False)
    if n=='pet_fawn': import totwork;o[s]=totwork.moonlit(p,nn,o[s],c1,al,bulge,K)          # рожки и месяц
    if eyes: o[s]=glance.paint(eyes,p,o[s],c1,ct,*ek,al,n)          # глаза и веки (glance.py)
    ratio=np.clip(o/np.maximum(2*c0,.02),0,1);img=np.full((W*W,3),.5);img[i]=ratio;ok=np.zeros(W*W,bool);ok[i]=True;img=K.spread(img.reshape(W,W,3),ok.reshape(W,W))
    if gray: y,x=gray;img[max(y-2,0):y+3,max(x-2,0):x+3]=.5
    wd=min(W,int(np.ceil(uv[:,0].max()*W))+2);hg=min(W,int(np.ceil(uv[:,1].max()*W))+2)
    os.makedirs(TILES,exist_ok=True);Image.fromarray((img[:hg,:wd]*255+.5).astype(np.uint8)).save(f'{TILES}/{n}.png');np.savez_compressed(f'{TILES}/{n}.npz',uv=(uv*W).astype(F),ix=ix,vm=vm,lock=lock[sh],mark=hashlib.md5(open(f"{RAW}/skin/plain/{where(n).replace('/','_')}.bytes",'rb').read()).hexdigest());return f"{n} {wd}x{hg} "+' '.join(f'{WORDS[j]}:{int(100*(k==j).mean())}' for j in np.unique(k) if (k==j).mean()>.01)+f' точек на метр {round(DENS)}'+(f' спасено {lost}' if lost else '')+(f' волос {int(lock[sh].sum())}' if lock.any() else '')
def lay(sizes,S):
    """раскладка кусочков на листе S на S: каждый встаёт как можно выше (линия горизонта)"""
    at={};sky=np.zeros(S,int)
    if max(w for w,_ in sizes.values())>S: return None
    for n,(w,h) in sorted(sizes.items(),key=lambda a:(-a[1][1],-a[1][0])):
        top=np.array([sky[x:x+w].max() for x in range(0,S-w+1,2)]);x=int(np.argmin(top))*2;y=int(top[x//2])
        if y+h>S: return None
        at[n]=(x,y);sky[x:x+w]=y+h
    return at
def sheet(g,N,S):
    """кусочки одной группы на свой лист, развёртки в models/skin, модели с раздвоенными точками на швах. True, если влезло"""
    size={n:Image.open(f'{TILES}/{n}.png').size for n in N};at=lay(size,S)
    if at is None: return False
    im=Image.new('RGB',(S,S),(128,128,128))
    for n in N:
        im.paste(Image.open(f'{TILES}/{n}.png'),at[n]);z=np.load(f'{TILES}/{n}.npz');m,f,mk=thing(n);assert str(z['mark'])==hashlib.md5(open(f"{RAW}/skin/plain/{where(n).replace('/','_')}.bytes",'rb').read()).hexdigest(),n+': модель новее рисунка, перекрась';m['C']=np.where((np.arange(4)==3)&z['lock'][:,None],K.LOCK,m['C']).astype(m['C'].dtype) if 'lock' in z.files and z['lock'].any() else m['C'];s,od=K.split(m,z['vm'],z['ix'],0,0)
        open(f,'wb').write(m['head']+lean.pack(s['P'],m['sc'],s['N'],s['C'],s['S'] if m['k'] else np.zeros((len(s['P']),0),int),s['T'])+m['rest']);open(mk,'w').write(hashlib.md5(open(f,'rb').read()).hexdigest());uv=(z['uv'][od]+at[n])/S;np.clip(np.round(uv*65535),1,65535).astype('<u2').tofile(f'{RAW}/skin/{n}.uv')
    for n in N: print(thin.safe(n))
    im.save(f'{RAW}/skin/{g}.jpg',quality=95,subsampling=0);im.save(f'{GAME}/{dict(gear="kit",wear="wear")[g]}.jpg',quality=78,subsampling=0) if g in SHEET else im.save(f'{GAME}/{g}.jpg',quality=80,subsampling=0) if g in ALONE else K.game(g[5:]);print(g,'лист',S,'занято',round(sum(a*b for a,b in size.values())/S**2,2));return True
def safe(a):
    try: return tile(*a)
    except Exception as e: import traceback;return a[0]+' ОШИБКА '+traceback.format_exc()[-600:]
S0=int(os.environ.get('SIZE') or 2048)
def group(ex,g,only=None):
    """весь лист: вещи героя g или общее снаряжение (gear). Плотность подбирается так, чтобы лист был полон"""
    if g in ALONE: z=S0 if g in BOSS+('spire',) else 512 if g=='spiredoor' else 1024 if g in CAMP else MOB[g][1];print(safe((g,-z)));sheet(g,[g],z);return
    N=[n for n in names() if n.startswith(SHEET.get(g,g+'_'))];S=2048 if g in SHEET else 1024;keep=f'{TILES}/{g}.dens';d=float(open(keep).read()) if os.path.exists(keep) else 190. if g in SHEET else 250.;todo=N if only is None or not os.path.exists(keep) else only
    for step in range(5):
        for r in ex.map(safe,[(n,d) for n in todo]): print(r) if step==0 or 'ОШИБКА' in r else None
        size={n:Image.open(f'{TILES}/{n}.png').size for n in N};best=0          # во сколько раз ещё можно укрупнить, чтобы всё влезло
        for k in np.arange(1.6,.5,-.01):
            if lay({n:(int(w*k)+2,int(h*k)+2) for n,(w,h) in size.items()},S): best=k;break
        if (step or only is not None or .985<best) and (best<1.04 or d>=340. or step>1 and best>=1 or only is not None) and sheet(g,N,S): open(keep,'w').write(str(d));print('  точек на метр',round(d));return
        d=min(d*(best or .5)*(1-.01*step),340.);todo=N;only=None
    raise SystemExit(g+': не удалось разложить')
if __name__=='__main__':
    a=sys.argv[1:];G=sorted({'gear' if n.startswith('gear') else 'wear' if n.startswith(('wear_','hen')) else n.rsplit('_',1)[0] if n.startswith('star') else n for n in names()});os.makedirs(TILES,exist_ok=True);os.makedirs(GAME,exist_ok=True)
    with ProcessPoolExecutor(int(os.environ.get('JOBS') or 4)) as ex:
        for g in G:
            mine=[n for n in a if n==g or n.startswith(SHEET.get(g,g+'_'))]
            if a and not mine: continue
            group(ex,g,None if not a or g in mine else mine)
