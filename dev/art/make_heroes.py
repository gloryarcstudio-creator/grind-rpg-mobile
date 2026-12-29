from hero_defs import *
import sys,garb,coifs,kin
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
    scarf=sculpt(H,[ell((.075*np.cos(a),1.475+.012*np.sin(3*a),.01+.075*np.sin(a)),(.05,.034,.05),gold if i%3 else 0xE89A1E,'Chest',k=.03) for i,a in enumerate(np.linspace(0,2*np.pi,9)[:-1])],.016,320)
    cp=cape(H,garb.NIGHT,gold,0x16245A,bot=.62,w0=.13,w1=.24,jag=.12,wrap=.05,seed=3,sign='flame',sc=(0xFF8A2A,0xFFE9A8),sy=.60,sk=.115)
    return M.join([b,hd,scarf,cp]),springs(True,True)      # клинки — отдельные вещи из gear.py
def grom(H,S):
    m=S['m'];a=S['a'];steel=0xAEB7C6;blue=0x3E6C8F
    b=garb.grom(H)
    hd=kin.head(H,'grom')
    n=12;an=np.arange(n)*2*np.pi/n;rg=lambda y,r,z=0,dz=1.12:np.c_[np.cos(an)*r,np.full(n,y),np.sin(an)*r*dz+z]
    hl=[loft(H,[rg(1.745,.132),rg(1.80,.135),rg(1.87,.115),rg(1.92,.07),rg(1.945,.012)],steel,'Head',crease=40),loft(H,[rg(1.722,.140),rg(1.732,.150),rg(1.772,.150),rg(1.784,.138)],0xC9973A,'Head',cap=False)]
    q=np.radians(np.linspace(-4,184,11));yz=lambda h:[V(0,1.768+(.178+h)*np.sin(t),np.cos(t)*(.150+h)) for t in q]      # гребень от лба до затылка
    lo,hi=yz(-.006),yz(.013);hl.append(loft(H,[np.array([l+V(-.022,0,0),h+V(-.011,0,0),h+V(.011,0,0),l+V(.022,0,0)]) for l,h in zip(lo,hi)],0xD9A840,'Head',crease=30))
    hl.append(loft(H,[np.array([V(-w,y,z),V(0,y,z+.012),V(w,y,z),V(0,y,z-.010)]) for y,w,z in((1.755,.020,.158),(1.725,.017,.160),(1.690,.014,.162),(1.655,.019,.160),(1.640,.004,.156))],0xC9973A,'Head',crease=30))
    for s in(-1,1):
        hl.append(loft(H,[np.array([V(s*x,y-.011,z),V(s*x,y,z+.012),V(s*x,y+.011,z),V(s*x,y,z-.008)]) for x,y,z in((.008,1.722,.158),(.040,1.733,.150),(.076,1.738,.132),(.108,1.752,.104))],0xE0B24C,'Head',crease=30))
        for t in(24,52,128,156): hl.append(sculpt(H,[ell((s*np.sin(np.radians(t))*.150,1.752,np.cos(np.radians(t))*.168),(.0115,.0115,.0115),0xF0D080,'Head')],.008,24,jit=0.))
    for s in(-1,1): hl.append(rod(H,[V(s*.13,1.79,0),V(s*.2,1.82,0),V(s*.245,1.90,.01),V(s*.235,1.99,.03)],[.036,.032,.021,.002],[0xD9C195,0xE8D6B2,0xF6ECD6],'Head',7));hl.append(rod(H,[V(s*.122,1.786,0),V(s*.150,1.796,0)],[.043,.041],0xC9973A,'Head',9,crease=30))
    sh=[]
    for sd,s in(('.L',1),('.R',-1)):
        for k,(x,y,r) in enumerate(((.205,1.475,.105),(.25,1.43,.095))): sh.append(sculpt(H,[ell((s*x,y,.012),(r,r*.62,r*1.05),steel if k==0 else 0x7E8796,'UpperArm'+sd if k else 'Shoulder'+sd,E(0,0,-s*24),k=.01),ell((s*x,y-.075,.012),(r*1.4,.055,r*1.5),steel,'Shoulder'+sd,E(0,0,-s*24),k=.015,sub=True)],.016,220))
        sh.append(rod(H,[V(s*.21,1.53,.012),V(s*.235,1.58,.012),V(s*.25,1.625,.012)],[.026,.018,.001],0xC9973A,'Shoulder'+sd,6))
    cp=cape(H,0x2F5673,0xC9973A,0x1E3549,bot=.5,w0=.21,w1=.33,seed=5,z0=-.16,sign='hammer',sc=(0xE8C468,0xC9973A),sy=.46,sk=.145)
    return M.join([b,hd,hat(hl),sh,cp,hammer(H)]),springs(True)
def lisa(H,S):
    h=S['h'];g=0x4F8A4C;fox=0xE77E2E
    b=garb.lisa(H)
    hp={SK:0xF8C094,'White':0x6B3A20,'Brown':0x3A2316,'DarkBrown':fox,'Black':0x3A2316};hd=coifs.head(H,'lisa');hood=h.get({'Head'},hp,HD,skip=(SK,'White','Brown','Black'))
    ears=[]
    for s in(-1,1):
        q=R.from_euler('z',-s*16,degrees=True);c=V(s*.105,1.85,-.01);k=lambda x,y,z:c+q.apply([s*x,y,z])
        v=np.array([k(-.055,-.02,.035),k(.06,-.035,.03),k(.05,-.03,-.05),k(-.05,-.015,-.045),k(.012,.17,-.005)]);ears.append(solid(H,v,[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[0,2,1],[0,3,2]],[fox,fox,0xC2601C,0xC2601C,fox,fox],'Head'))
        v=np.array([k(-.03,-.005,.042),k(.038,-.012,.04),k(.01,.115,.012)]);ears.append(M(v,[[0,1,2],[0,2,1]],np.tile(hexc(0xFBE3C6),(2,1)),wrow(H,3,'Head'),None,5));v=np.array([k(-.017,.095,.017),k(.034,.09,.014),k(.034,.09,-.03),k(-.012,.095,-.03),k(.013,.185,-.006)]);ears.append(solid(H,v,[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[0,2,1],[0,3,2]],0x3A2316,'Head'))
    tail=brush(H,sculpt(H,[cone((0,1.02,-.13),(0,.86,-.26),.03,.06,fox,'Cape1',k=.03),cone((0,.86,-.26),(0,.62,-.33),.06,.09,fox,'Cape2',k=.05),cone((0,.62,-.33),(0,.40,-.32),.09,.05,fox,'Cape3',k=.05),cone((0,.42,-.32),(0,.27,-.29),.062,.006,0xFBE9D2,'Cape3',k=.02)],.02,420,noise=.006,nf=22))
    H2=H
    mant=cape(H,0x3E7241,0xE0B04A,0x27492C,top=1.46,bot=1.02,w0=.17,w1=.26,jag=.04,wrap=.11,z1=-.19,rows=4,seed=8);mant=mant;mant.w[:]=0;mant.w[:,H.i('Chest')]=1
    return M.join([b,hd,hat(hood,ears),tail,mant,quiver(H,at=(.03,1.26,-.24)),bow(H)]),springs(True)
def veresk(H,S):
    h=S['h'];p=0x8450A0;gr=0x7BD88F;dk=0x4A2F5C
    b=garb.veresk(H)
    hd=coifs.head(H,'veresk')
    n=14;a=np.arange(n)*2*np.pi/n;wv=.02*np.cos(a*3+.5);rg=lambda c,r,t=0,w=0:np.c_[np.cos(a)*r,wv*w,np.sin(a)*r]@R.from_euler('x',t,degrees=True).as_matrix().T+V(*c)
    cone_=[loft(H,[rg((0,1.775,0),.10),rg((0,1.755,0),.30,-3,1),rg((0,1.775,0),.315,-3,1),rg((0,1.80,-.0),.135,-3)],[0x6B3E86,p,0x9A64B8],'Head',cap=False,crease=50),loft(H,[rg((0,1.79,0),.142),rg((0,1.80,0),.148),rg((0,1.845,-.003),.138),rg((0,1.85,-.003),.13)],gr,'Head',cap=False,crease=50)]
    pt=[(0,1.79,0),(0,1.90,-.01),(0,2.01,-.035),(.01,2.10,-.085),(.02,2.15,-.155),(.02,2.14,-.22)];cone_.append(rod(H,pt,[.138,.112,.082,.056,.032,.002],[p,p,0x7A4896,p,0x7A4896],'Head',12));cone_.append(loftbox(H,V(0,1.822,.148),.026,.028,.01,0xF5D061,'Head'))
    for k in range(3): c=V(.115+.018*k,1.85+.02*k,.05-.03*k);cone_.append(rod(H,[c-V(.02,.03,0),c+V(.025,.09,-.01)],[.006,.004],0x5DAF57,'Head',4));cone_.append(sculpt(H,[ell(c+V(.012,.045,0),.016,0xD58BE8,'Head',k=.008),ell(c+V(.02,.075,0),.014,0xE8A8F2,'Head',k=.008)],.008,60))
    sk=skirt(H,p,gr,top=1.04,bot=.2,r0=.15,r1=.31,seed=4,inner=dk,dz=.86)
    cp=cape(H,0x5B3A78,gr,0x3A2350,bot=.34,w0=.17,w1=.3,z1=-.355,seed=6,sign='herb',sc=(gr,0xF5D061),sy=.42,sk=.150)
    sl=[]
    for sd,s in(('.L',1),('.R',-1)): sl.append(rod(H,[V(s*.36,1.433,.01),V(s*.45,1.425,.02),V(s*.57,1.405,.035)],[.045,.06,.092],[p,p],'LowerArm'+sd,9));sl.append(rod(H,[V(s*.56,1.405,.035),V(s*.575,1.403,.036),V(s*.585,1.402,.037)],[.09,.098,.088],gr,'LowerArm'+sd,9))
    return M.join([b,hd,hat(cone_),sk,cp,sl,staff(H)]),springs(True,True,.16)
def klyk(H,S):
    a=S['a'];w=0x8C2F39;lt=0x3B2C2E
    b=garb.klyk(H)
    hd=kin.head(H,'klyk')
    st=[eyepatch(H,-1),loft(H,[np.c_[np.cos(q)*.118,1.725+np.cos(q)*.02+dy,np.sin(q)*.122+.0] for q in[np.arange(12)*2*np.pi/12] for dy in(-.009,.009)],0x15131A,'Head',cap=False)]
    col=sculpt(H,[ell((.125*np.cos(q),1.47+.03*np.sin(q*5),-.015+.10*np.sin(q)),(.062,.05,.058),0xD8D2C4 if i%2 else 0xBFB7A6,'Chest',k=.02) for i,q in enumerate(np.linspace(0,2*np.pi,14)[:-1])],.018,520,noise=.008,nf=26)
    pads=[sculpt(H,[ell((s*.2,1.46,.012),(.09,.06,.095),lt,'Shoulder'+sd,E(0,0,-s*24),k=.02)]+[cone((s*(.17+.05*k),1.50-.018*k,.012),(s*(.19+.07*k),1.57-.03*k,.012),.018,.002,0xE8E0CC,'Shoulder'+sd,k=.008) for k in range(3)],.015,260) for sd,s in(('.L',1),('.R',-1))]
    cp=cape(H,0x4A2026,0x2A1418,0x2A1418,bot=.55,w0=.17,w1=.29,jag=.14,seed=11,sign='claw',sc=(0xC8B48A,0x8E2F39),sy=.68,sk=.125)
    col=ruff(H,col)
    return M.join([b,hd,st,col,pads,cp,quiver(H,at=(-.02,1.2,-.27),tilt=24,col=0x3A2620,feather=0x9A2B33),crossbow(H)]),springs(True)
def sever(H,S):
    m=S['m'];a=S['a'];ice=0x2F9BC1;dk=0x1E3A5F;lt=0xBDF1FF
    b=garb.sever(H)
    hd=kin.head(H,'sever')
    cr=[loft(H,[np.c_[np.cos(q)*r,np.full(12,y),np.sin(q)*r*1.08] for q in[np.arange(12)*2*np.pi/12] for y,r in((1.765,.122),(1.775,.13),(1.805,.13),(1.81,.122))],0x7FD4EE,'Head',cap=False)]
    for i in range(7): q=np.pi/2+(i-3)*.62;h=.19-.028*abs(i-3);d=V(np.cos(q)*.22,1,np.sin(q)*.22);cr.append(crystal(H,V(np.cos(q)*.122,1.79,np.sin(q)*.13),d,h,.027,lt,'Head',5,em=1,mid=.3))
    sk=skirt(H,ice,lt,top=1.06,bot=.14,r0=.165,r1=.33,seed=9,inner=dk,dz=.86);cp=cape(H,0x24638E,0xE8FBFF,0x16344F,bot=.2,w0=.2,w1=.36,z1=-.365,seed=12,sign='snow',sc=(0xE8FBFF,0x7FD4EE),sy=.40,sk=.175)
    col=sculpt(H,[ell((.13*np.cos(q),1.47+.02*np.sin(q*4),-.02+.11*np.sin(q)),(.062,.05,.058),0xF1F8FF,'Chest',k=.025) for q in np.linspace(0,2*np.pi,12)[:-1]],.02,420,noise=.007,nf=26);col=ruff(H,col,tone=COOL)
    sp=[]
    for sd,s in(('.L',1),('.R',-1)):
        for k in range(3): sp.append(crystal(H,V(s*(.17+.04*k),1.49-.015*k,.02-.03*k),V(s*(.5+.35*k),1,-.2),.15-.025*k,.032,0x9FE3F7,'Shoulder'+sd,5,em=0))
        sp.append(rod(H,[V(s*.36,1.433,.01),V(s*.45,1.425,.02),V(s*.56,1.405,.035)],[.046,.06,.088],ice,'LowerArm'+sd,9));sp.append(rod(H,[V(s*.55,1.405,.035),V(s*.565,1.403,.036),V(s*.577,1.402,.037)],[.086,.096,.084],0xF1F8FF,'LowerArm'+sd,9))
    return M.join([b,hd,hat(cr),sk,cp,col,sp,staff(H,gem=0xA8F0FF,kind='ice')]),springs(True)
def one(n):
    H,S=load(STRUNG.get(n));m,s=globals()[n](H,S);return n,save_hero(n,H,m,1.92 if n in('iskra','lisa','klyk') else 2.05,s)
if __name__=='__main__':
    L=sys.argv[1:] or ['iskra','grom','lisa','veresk','klyk','sever']
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,L): print(r)
