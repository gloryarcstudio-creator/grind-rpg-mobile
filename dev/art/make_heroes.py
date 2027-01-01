from hero_defs import *
import sys,vixen,garb,coifs,kin,crowns,weapons,capes,body,tailor as TL,plush,pelage,muffler
from concurrent.futures import ProcessPoolExecutor
SK='Skin'
STRUNG=dict(lisa='.L',klyk='.R')      # у кого гнётся тетива
def load(side=None):
    g,rig=human();H=hrig(rig);H=strung(H,side) if side else H;S={}
    for k,f in dict(a='adventurer',h='hooded_adventurer',m='monarch').items():
        s=Src(f,rig);s.parts=[(p,m,v,f_,np.hstack([W,np.zeros((len(v),len(H.names)-W.shape[1]))])) for p,m,v,f_,W in s.parts];s.H=H;S[k]=s
    return H,S
HD={('Body',SK):.3,'Hair':.32,'Hair_White':.35,'White':.6}
def iskra(H,S):
    h=S['h'];red=0xD9482A;gold=0xFFB627;hair=0xF0642B
    b=garb.iskra(H)
    hd=coifs.head(H,'iskra')
    sc_=(0xE29C1C,0xA8601A);scarf=muffler.scarf(H,(0,1.500,.010),(.084,.078),sc_,seed=4,pleats=(1.5,1.7),drift=.75,depth=.013,high=.066)+muffler.tail(body.torso(H,True),[(1.470,32),(1.40,31),(1.33,28),(1.25,27)],.044,sc_,off=.022,fringe=7)
    cp=capes.wear(H,'iskra',garb.NIGHT,gold,0x16245A,bot=.62,w0=.13,w1=.25,jag=.10,wrap=.05,seed=3,at=.95,R=.15,cord=0xFFC84A,dots=0x2F56C8)
    return M.join([b,hd,scarf,cp]),springs(True,True)      # клинки — отдельные вещи из gear.py
def grom(H,S):
    m=S['m'];a=S['a'];steel=0xAEB7C6;blue=0x3E6C8F
    b=garb.grom(H)
    hd=kin.head(H,'grom')
    hl=[crowns.make(H,'horned')];t_=np.radians((24,54,128,156));hl+=coifs.rivets(H,hl[0],[((s*np.sin(t)*.4,1.752,np.cos(t)*.4),(0,1.752,0)) for t in t_ for s in(-1,1)]+[((0,1.772+.4*np.sin(t),np.cos(t)*.4),(0,1.772,0)) for t in np.radians((36,64,116,144))])
    sh=[]
    for sd,s in(('.L',1),('.R',-1)):
        sh+=TL.pauldron(H,s,sd,(.203,1.474,.012),(.112,.074,.116),steel,0xC9973A,low=[0x98A2B2,steel,0x98A2B2],ridge=.16,ak=1.10,u=(.165,.302))
        sh.append(TL.thorn(H,V(s*.215,1.530,.012),V(s*.34,1,0),.125,.030,[0x9C6E24,0xD8A63E,0xFFE09A],'Shoulder'+sd,(s*-.25,0,0)))
    cp=capes.wear(H,'grom',0x2F6290,0xD8A33C,0x1E3549,bot=.5,w0=.21,w1=.33,seed=5,z0=-.16,at=1.0,R=.20,cord=0xFFCF5A,dots=0x46B0FF)
    return M.join([b,hd,hat(hl),sh,cp,onhead(weapons.make(H,'stormmaul'))]),springs(True)
def tilt(m,z,x,p):
    """наклонить вещь: z — набок, x — вперёд, градусы вокруг точки p"""
    R=E(x,0,z).as_matrix() if hasattr(E(x,0,z),'as_matrix') else np.array(E(x,0,z));m.v=(m.v-p)@R.T+p
    if m.nn is not None: m.nn=m.nn@R.T
    return m
def lisa(H,S):
    h=S['h'];g=0x4F8A4C;fox=0xE77E2E
    b=garb.lisa(H)
    hp={SK:0xF8C094,'White':0x6B3A20,'Brown':0x3A2316,'DarkBrown':fox,'Black':0x3A2316};hd=coifs.head(H,'lisa');hood=vixen.build(H)
    tail=onhead(capes.tail(H))
    cowl_=muffler.scarf(H,(0,1.446,.012),(.084,.080),(0x4C8440,0x234A26),seed=14,out=.022,high=.020,low=.050,side=-1)      # рубаха складками под стоячим воротом, как на портрете
    H2=H
    mant=capes.wear(H,'lisa',0x3E7A41,0xE0B04A,0x27492C,top=1.46,bot=1.02,w0=.17,w1=.26,jag=.09,wrap=.11,z1=-.19,rows=12,seed=8,edge=.07,tris=1900,cord=0xFFCF5A,dots=0x7CC048,bones=('Chest',))
    return M.join([b,hd,hat(hood),tail,mant,*cowl_,onhead(capes.quiver(H,(.03,1.26,-.262),-28,'fox')),weapons.shooter(H,'longbow')]),springs(True)
def veresk(H,S):
    h=S['h'];p=0x8450A0;gr=0x7BD88F;dk=0x4A2F5C
    b=garb.veresk(H)
    hd=coifs.head(H,'veresk')
    cone_=[tilt(crowns.make(H,'witch'),6,-12,V(0,1.79,0))]      # шляпа чуть набок и назад, как на портрете: из-под полей видно лицо
    sk=robe(H,p,gr,(0xE6B044,0xF0C860),top=1.04,bot=.2,r0=.15,r1=.31,seed=4,inner=dk,dz=.86)
    cp=capes.wear(H,'veresk',0x653F8C,gr,0x3A2350,bot=.34,w0=.17,w1=.3,z1=-.355,seed=6,at=.93,R=.20,cord=0xF5C84E,dots=0x5B3A9A)
    return M.join([b,hd,hat(cone_),sk,cp,onhead(weapons.make(H,'branch'))]),springs(True,True,.16)
def klyk(H,S):
    a=S['a'];w=0x8C2F39;lt=0x3B2C2E
    b=garb.klyk(H)
    hd=kin.head(H,'klyk')
    st=[eyepatch(H,-1),loft(H,[np.c_[np.cos(q)*.118,1.733+np.cos(q)*.036+dy,np.sin(q)*.122+.0] for q in[np.arange(20)*2*np.pi/20] for dy in(-.010,.010)],0x0C0E13,'Head',cap=False)]
    col=pelage.coat(H,'klyk',(0,1.506,-.022),(.160,.130),.068,((0x8E8780,0xA9A29B,0xC6C0B8),(0x847D76,0x9E978F,0xBAB3AB),(0x968F88,0xB4ADA6,0xD0CAC2)),drop=.066,W=.0074,L=.080,more=1.5)
    pads=[[TL.pauldron(H,s,sd,(.214,1.462,.010),(.106,.074,.110),0x3A2A28,0x9A6A48,low=[0x2C2022,0x3A2A28,0x2C2022],rivets=6,ridge=.08,u=(.170,.300),off=.022),[TL.thorn(H,V(s*(.190+.044*k),1.522-.018*k-.010*(k==0),.034-.006*k),V(s*(.10+.50*k),1,.22-.10*k),.082+.010*k,.0205,[0x8A7A62,0xE8E0CC,0xFFFAEC],'Shoulder'+sd,(s*-.2,0,0)) for k in range(3)]] for sd,s in(('.L',1),('.R',-1))]
    cp=capes.wear(H,'klyk',0x66242C,0x3A1C1E,0x2A1418,bot=.55,w0=.17,w1=.29,jag=.17,seed=11,at=.86,R=.20,cord=0xC8954A,dots=0xD8C49A)
    return M.join([b,hd,st,col,pads,cp,onhead(capes.quiver(H,(-.02,1.21,-.290),24,'claw')),weapons.shooter(H,'crossbow')]),springs(True)
def sever(H,S):
    m=S['m'];a=S['a'];ice=0x2F9BC1;dk=0x1E3A5F;lt=0xBDF1FF
    b=garb.sever(H)
    hd=kin.head(H,'sever')
    cr=[crowns.make(H,'frost')]
    sk=robe(H,ice,lt,(0xE8FBFF,0xBDEBFA),top=1.06,bot=.14,r0=.165,r1=.33,seed=9,inner=dk,dz=.86,k=10);cp=capes.wear(H,'sever',0x2670A4,0xE8FBFF,0x16344F,bot=.2,w0=.2,w1=.36,z1=-.365,seed=12,at=.90,R=.21,cord=0xC8DCF0,dots=0x58C8FF)
    col=pelage.coat(H,'sever',(0,1.522,-.026),(.186,.144),.078,((0xB0BCC8,0xCAD3DA,0xE6EAEA),(0xA6B3C0,0xC0CAD3,0xDDE3E4),(0xBAC5CF,0xD4DCE0,0xF0F2EE)),L=.096,drop=.066,back=.045,seed=4)
    sp=[]
    for sd,s in(('.L',1),('.R',-1)):
        for x,y,z_,dx,dz,L_,w_ in((.165,1.515,-.020,.22,-.10,.175,.036),(.205,1.505,.016,.55,.10,.150,.033),(.240,1.490,-.040,.90,-.12,.130,.030),(.262,1.470,.014,1.30,.10,.105,.027),(.190,1.500,.060,.40,.60,.085,.022)): sp.append(crystal(H,V(s*x,y,z_),V(s*dx,1,dz),L_,w_,0x86D0F6,'Shoulder'+sd,6,em=.36))
    return M.join([b,hd,hat(cr),sk,cp,col,sp,onhead(weapons.make(H,'frostaff'))]),springs(True)
def one(n):
    H,S=load(STRUNG.get(n));m,s=globals()[n](H,S);return n,save_hero(n,H,m,1.92 if n in('iskra','lisa','klyk') else 2.05,s)
if __name__=='__main__':
    L=sys.argv[1:] or ['iskra','grom','lisa','veresk','klyk','sever']
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,L): print(r)
