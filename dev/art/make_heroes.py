from hero_defs import *
import sys,garb,coifs,kin,crowns,weapons,body,tailor as TL,plush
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
    sc_=(0xFFC436,0xC4701A);scarf=TL.scarf(H,(0,1.480,.010),(.082,.076),.036,sc_)+TL.tail(body.torso(H,True),[(1.455,30),(1.40,27),(1.33,24),(1.265,25)],.034,sc_,hem=0xE0562A,off=.018)+[TL.knot(H,(.042,1.462,.100),.024,(0xFFB627,))]
    cp=cape(H,garb.NIGHT,gold,0x16245A,bot=.62,w0=.13,w1=.24,jag=.12,wrap=.05,seed=3,sign='flame',sc=(0xFF8A2A,0xFFE9A8),sy=.60,sk=.115)
    return M.join([b,hd,scarf,cp]),springs(True,True)      # клинки — отдельные вещи из gear.py
def grom(H,S):
    m=S['m'];a=S['a'];steel=0xAEB7C6;blue=0x3E6C8F
    b=garb.grom(H)
    hd=kin.head(H,'grom')
    hl=[crowns.make(H,'horned')]
    sh=[]
    for sd,s in(('.L',1),('.R',-1)):
        sh+=TL.pauldron(H,s,sd,(.203,1.474,.012),(.112,.074,.116),steel,0xC9973A,low=[0x98A2B2,steel,0x98A2B2],ridge=.16,ak=1.10,u=(.165,.302))
        sh.append(TL.thorn(H,V(s*.215,1.530,.012),V(s*.34,1,0),.125,.030,[0x9C6E24,0xD8A63E,0xFFE09A],'Shoulder'+sd,(s*-.25,0,0)))
    cp=cape(H,0x2F5673,0xC9973A,0x1E3549,bot=.5,w0=.21,w1=.33,seed=5,z0=-.16,sign='hammer',sc=(0xE8C468,0xC9973A),sy=.46,sk=.145)
    return M.join([b,hd,hat(hl),sh,cp,onhead(weapons.make(H,'stormmaul'))]),springs(True)
def lisa(H,S):
    h=S['h'];g=0x4F8A4C;fox=0xE77E2E
    b=garb.lisa(H)
    hp={SK:0xF8C094,'White':0x6B3A20,'Brown':0x3A2316,'DarkBrown':fox,'Black':0x3A2316};hd=coifs.head(H,'lisa');hood=[crowns.make(H,'foxhood')]
    def wt(v): w=np.zeros((len(v),len(H.names)));y=v[:,1];a=np.clip((y-.62)/.26,0,1);b_=np.clip((y-.36)/.26,0,1);w[:,H.i('Cape1')]=a;w[:,H.i('Cape2')]=(1-a)*b_;w[:,H.i('Cape3')]=(1-a)*(1-b_);return w
    tail=TL.fluff(H,[(0,1.02,-.13),(0,.88,-.255),(0,.66,-.335),(0,.44,-.340),(0,.27,-.285)],[.028,.054,.082,.070,.012],[0xD0621C,fox,0xF08A34,fox,0xFBE9D2,0xFFF6E8],wt)
    H2=H
    mant=cape(H,0x3E7241,0xE0B04A,0x27492C,top=1.46,bot=1.02,w0=.17,w1=.26,jag=.04,wrap=.11,z1=-.19,rows=4,seed=8);mant=mant;mant.w[:]=0;mant.w[:,H.i('Chest')]=1
    return M.join([b,hd,hat(hood),tail,mant,quiver(H,at=(.03,1.26,-.24)),weapons.shooter(H,'longbow')]),springs(True)
def veresk(H,S):
    h=S['h'];p=0x8450A0;gr=0x7BD88F;dk=0x4A2F5C
    b=garb.veresk(H)
    hd=coifs.head(H,'veresk')
    cone_=[crowns.make(H,'witch')]
    sk=robe(H,p,gr,(0xE6B044,0xF0C860),top=1.04,bot=.2,r0=.15,r1=.31,seed=4,inner=dk,dz=.86)
    cp=cape(H,0x5B3A78,gr,0x3A2350,bot=.34,w0=.17,w1=.3,z1=-.355,seed=6,sign='herb',sc=(gr,0xF5D061),sy=.42,sk=.150)
    return M.join([b,hd,hat(cone_),sk,cp,onhead(weapons.make(H,'branch'))]),springs(True,True,.16)
def klyk(H,S):
    a=S['a'];w=0x8C2F39;lt=0x3B2C2E
    b=garb.klyk(H)
    hd=kin.head(H,'klyk')
    st=[eyepatch(H,-1),loft(H,[np.c_[np.cos(q)*.118,1.725+np.cos(q)*.02+dy,np.sin(q)*.122+.0] for q in[np.arange(12)*2*np.pi/12] for dy in(-.009,.009)],0x15131A,'Head',cap=False)]
    col=TL.furs(H,(0,1.470,-.018),(.122,.098),.038,(0xE2DCCE,0xC4BBA8,0xF2EDE0,0xD4CCBA))
    pads=[[TL.pauldron(H,s,sd,(.200,1.452,.012),(.098,.064,.102),lt,0x7A5A44,low=[0x2C2022,lt],rivets=6,ridge=.08,u=(.170,.262),off=.022),[TL.thorn(H,V(s*(.165+.052*k),1.500-.016*k,.012),V(s*(.30+.35*k),1,0),.088-.010*k,.019,[0x8A7A62,0xE8E0CC,0xFFFAEC],'Shoulder'+sd,(s*-.2,0,0)) for k in range(3)]] for sd,s in(('.L',1),('.R',-1))]
    cp=cape(H,0x4A2026,0x2A1418,0x2A1418,bot=.55,w0=.17,w1=.29,jag=.14,seed=11,sign='claw',sc=(0xC8B48A,0x8E2F39),sy=.68,sk=.125)
    return M.join([b,hd,st,col,pads,cp,quiver(H,at=(-.02,1.2,-.27),tilt=24,col=0x3A2620,feather=0x9A2B33),weapons.shooter(H,'crossbow')]),springs(True)
def sever(H,S):
    m=S['m'];a=S['a'];ice=0x2F9BC1;dk=0x1E3A5F;lt=0xBDF1FF
    b=garb.sever(H)
    hd=kin.head(H,'sever')
    cr=[crowns.make(H,'frost')]
    sk=robe(H,ice,lt,(0xE8FBFF,0xBDEBFA),top=1.06,bot=.14,r0=.165,r1=.33,seed=9,inner=dk,dz=.86,k=10);cp=cape(H,0x24638E,0xE8FBFF,0x16344F,bot=.2,w0=.2,w1=.36,z1=-.365,seed=12,sign='snow',sc=(0xE8FBFF,0x7FD4EE),sy=.40,sk=.175)
    col=TL.furs(H,(0,1.470,-.022),(.130,.106),.040,(0xF1F8FF,0xD2E6F4,0xE2F0FA,0xBFD8EA))
    sp=[]
    for sd,s in(('.L',1),('.R',-1)):
        for k in range(3): sp.append(crystal(H,V(s*(.17+.04*k),1.49-.015*k,.02-.03*k),V(s*(.5+.35*k),1,-.2),.15-.025*k,.032,0x9FE3F7,'Shoulder'+sd,5,em=0))
    return M.join([b,hd,hat(cr),sk,cp,col,sp,onhead(weapons.make(H,'frostaff'))]),springs(True)
def one(n):
    H,S=load(STRUNG.get(n));m,s=globals()[n](H,S);return n,save_hero(n,H,m,1.92 if n in('iskra','lisa','klyk') else 2.05,s)
if __name__=='__main__':
    L=sys.argv[1:] or ['iskra','grom','lisa','veresk','klyk','sever']
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,L): print(r)
