"""Ворон: стрелок в вороньей маске и его птицы. raven.py собирает героя и снаряд shot_voron."""
import sys,garb,crowns,weapons,capes,plates
from dead import *
from dress import *
from make_heroes import tilt
from props import S as St,RG,B
from plush import quill as feather,vane
import tailor as TL
import muffler
CO=0x33415E;CD=0x232D44;MU=0xD9A02C;GD=0xD29A3E;BO=0xE6DAC0;BO2=0xBFAF90;BK=0x222838;BK2=0x161A26;SH=0x4C6AA8;LE=0x432C22;EY=0xFFC23A
def onbone(m,i): m.w[:]=0;m.w[:,i]=1;return m
INK=((0x0B0D15,0x161B2C,0x10131F),(0x0D1019,0x1C2338,0x131828),(0x090B12,0x12151F,0x0D0F18));HEM=((0x1C2438,0x2E3E66,0x3E5486),(0x202A44,0x38508A,0x5070AC),(0x161C2C,0x24304C,0x30426A))
def corvid(r,c,bone,k=1.,yaw=0,eye=EY,wing=0.):
    """сидящий ворон, как на портрете: плотное тело, взъерошенное горло и темя, сложенные крылья из острых перьев, тёмный загнутый клюв, жёлтый глаз. Смотрит на +z, c — где лапы"""
    q=E(0,yaw,0);p=lambda x,y,z:V(*c)+q.apply(V(x,y,z)*k);v=lambda x,y,z:q.apply(V(x,y,z));ro=lambda a,b,g:q*E(a,b,g);o=[];rng=np.random.default_rng(4);BL=0x11141E
    o.append(sculpt(r,[ell(p(0,.108,-.016),(.056*k,.062*k,.098*k),BL,bone,ro(-34,0,0),k=.02*k),ell(p(0,.112,.030),(.046*k,.056*k,.044*k),BL,bone,k=.03*k),ell(p(0,.150,.044),(.040*k,.046*k,.038*k),BL,bone,k=.025*k),ell(p(0,.187,.056),(.0385*k,.0365*k,.0450*k),BL,bone,k=.020*k),ell(p(0,.181,.094),(.0165*k,.0150*k,.022*k),0x0C0E15,bone,k=.016*k)],.0066*k,1700,crease=80,smooth=.004*k,jit=0.))
    def f(a,d,up,L,w,bend=-.1,cut=True,g=None):
        g=rng.choice(3,p=(.45,.3,.25)) if g is None else g;o.append(vane(r,p(*a),v(*d),v(*up),L*k,w*k,INK[g],bone,edge=HEM[g],bend=bend,cuts=[(rng.choice((-1,1)),rng.uniform(.45,.62))] if cut else ()))
    # клюв: верхняя половина круче и длиннее, загнута; нижняя короче, между ними тёмная щель
    o+=[rod(r,[p(0,.188,.082),p(0,.190,.108),p(0,.186,.134),p(0,.175,.158),p(0,.152,.180)],[.0160*k,.0148*k,.0120*k,.0075*k,.001],[0x0E1016,0x171A22,0x20242E,0x2A2F3C,0x3A4152],bone,12,crease=60,sy=1.18),rod(r,[p(0,.174,.086),p(0,.171,.120),p(0,.166,.150)],[.0125*k,.0098*k,.002*k],[0x0C0D12,0x12141A,0x1A1D26],bone,10,crease=60)]
    for s in(-1,1):
        e_=lambda t:p(s*(.0300+.90*t),.1962+.10*t,.0770+.44*t)          # глаз: тёмное кольцо, жёлтая радужка, чёрный зрачок, блик
        o+=[rod(r,[e_(0),e_(.0088),e_(.0100)],[.0128*k,.0112*k,.0090*k],0x07080C,bone,14,crease=70),glow(rod(r,[e_(.0070),e_(.0112),e_(.0124)],[.0092*k,.0080*k,.0040*k],eye,bone,14,crease=70),.9),rod(r,[e_(.0100),e_(.0128),e_(.0134)],[.0044*k,.0042*k,.0020*k],0x060608,bone,10,crease=70),glow(rock(r,e_(.0134)+v(0,.0030,.0016)*k,(.0014*k,)*3,0xFFFFFF,bone,3,j=0,sub=1),.9)]
        f((s*.018,.213,.070),(s*.72,-.10,-.45),(0,1,.3),.036,.010,cut=False,g=0)                 # бровь
        for j,(y,z,L,w) in enumerate(((.150,.030,.165,.036),(.136,.022,.190,.034),(.120,.012,.212,.031),(.106,.002,.226,.028),(.094,-.006,.232,.024))): f((s*(.050-.003*j),y,z),(s*(-.06-.03*j),-.44-.03*j,-1),(s,.50-.10*j,0),L,w,-.05)
        for j in range(5): f((s*(.034+.004*(j%2)),.160-.007*j,.046-.012*j),(s*.28,-.62,-.80),(s,.55,0),.072,.020)
        o.append(rod(r,[p(s*.021,.074,-.004),p(s*.023,.046,.010),p(s*.024,.026,.014)],[.022*k,.018*k,.007*k],[BL,BL,0x0B0C12],bone,8,crease=60));o.append(rod(r,[p(s*.024,.030,.014),p(s*.024,.008,.018)],[.0058*k,.0062*k],0x2E2B34,bone,6,crease=60))
        for a in(-.5,.4): f((s*(.026+.004*a),.070,.004+.012*a),(s*.2,-1,.25*a),(s,.1,a),.052,.016,cut=False)
        for a in(-32,0,32,180): u=np.radians(a+s*8);o.append(rod(r,[p(s*.024,.010,.018),p(s*.024+np.sin(u)*.016,.011,.018+np.cos(u)*.018),p(s*.024+np.sin(u)*.027,.000,.018+np.cos(u)*.030)],[.0060*k,.0054*k,.0012*k],[0x2E2B34,0x2E2B34,0x0E0D12],bone,6,crease=60))
    # горло и грудь: три ряда взъерошенных перьев, на темени и затылке короткий хохолок
    for j,(y,z,R_,n,L) in enumerate(((.100,.040,.040,7,.064),(.126,.046,.040,7,.066),(.152,.050,.036,6,.060))):
        for i in range(n): a=(i/(n-1)-.5)*3.3+.12*(j%2);f((R_*np.sin(a),y+rng.normal(0,.003),z+.038*np.cos(a)-.005),(np.sin(a)*.55+rng.normal(0,.10),-1,.20*np.cos(a)+.10),(np.sin(a),.25,np.cos(a)),L*rng.uniform(.85,1.15),.0155,-.10)
    for j,(y,z,n,L) in enumerate(((.222,.062,3,.040),(.221,.040,4,.046),(.208,.020,5,.054),(.184,.008,5,.060))):
        for i in range(n): a=(i-(n-1)/2)*.42;f((.026*np.sin(a)*1.2,y-.010*abs(a),z),(np.sin(a)*.55,.22-.34*j,-1),(np.sin(a),1,-.3*j),L*rng.uniform(.85,1.15),.0120,.10,cut=False)
    for s in(-1,1):         # щёки: короткие перья от глаза назад и вниз
        for j,(x,y,z,dx,dy,L) in enumerate(((.034,.206,.046,.5,.05,.044),(.038,.190,.044,.6,-.30,.046),(.037,.176,.052,.55,-.75,.046),(.030,.168,.068,.40,-1.,.042),(.026,.214,.056,.45,.25,.040))): f((s*x,y,z),(s*dx*.5,dy,-.9 if j!=3 else -.35),(s,.4,0),L,.0115,-.12,cut=False)
    for a in(-20,-10,0,10,20): f((.010*np.sin(np.radians(a)*4),.086,-.074),(np.sin(np.radians(a)),-.46,-1),(0,1,0),.150,.026,-.04,g=abs(a)//10%3)
    return o
def musket(r):
    """мушкет: ложе с прикладом, стальной ствол с медными кольцами и раструбом, курок в виде вороньей головы"""
    g,z,x,b=hand('.R');f=x;u=z;s=V(0,1,0);p=lambda a,h=0,w=0:g+f*a+u*h+s*w;o=[];W1=0x7A4A2C;W2=0x5A3420;ST=0x8A93A6;ST2=0x5E6678
    def bar(ps,hw,hh,col,**k):        # брусок с овальным сечением вдоль f
        a=np.arange(8)*np.pi/4+np.pi/8;return loft(r,[np.array([p(q[0],q[1]+np.sin(t)*h*1.08,np.cos(t)*w*1.08) for t in a]) for q,w,h in zip(ps,hw,hh)],col,b,crease=34,**k)
    o.append(bar([(-.295,-.044),(-.282,-.044),(-.225,-.030),(-.160,-.004),(-.095,.026),(-.03,.040),(.10,.050)],[.018,.024,.024,.021,.018,.020,.021],[.062,.070,.062,.048,.030,.026,.028],[W2,W1,W1,W1,W1,W1]))
    o.append(bar([(-.310,-.046),(-.293,-.046)],[.021,.026],[.066,.074],GD))
    o.append(bar([(.09,.050),(.28,.052),(.48,.056),(.56,.060)],[.021,.020,.017,.012],[.028,.024,.019,.012],[W1,W2,W1]))
    o.append(rod(r,[p(a,.082) for a in(-.05,-.03,.06,.38,.72,.79,.855,.865)],[.010,.021,.0205,.0175,.0160,.0190,.0330,.0335],[ST2,ST,ST,ST,ST,GD,GD],b,9,crease=26));o.append(rod(r,[p(.866,.082),p(.830,.082)],[.0265,.012],0x14141C,b,9))
    for a in(.16,.34,.515): o.append(rod(r,[p(a-.014,.074),p(a-.010,.074),p(a+.010,.074),p(a+.014,.074)],[.022,.031,.030,.022],GD,b,9,crease=24))
    o.append(rod(r,[p(.10,.034),p(.60,.046)],[.0055,.0055],0xC9B48A,b,4));o.append(brick_(r,p(.835,.114),.010,.016,.004,GD,b,(f,u,s)))
    # замок: медная доска, курок-ворон с горящим глазом, полка с углём, скоба
    for w in(-1,1): o.append(brick_(r,p(.015,.052,w*.021),.070,.022,.006,GD,b,(f,u,s*w)))
    o.append(rod(r,[p(-.040,.058,-.030),p(-.050,.100,-.032),p(-.022,.128,-.032),p(.014,.120,-.032),p(.040,.098,-.032)],[.009,.013,.018,.012,.002],[BK,BK,BK,0x5A5F70],b,6,crease=26));o.append(glow(rock(r,p(-.016,.133,-.047),(.006,.006,.006),EY,b,3,j=0,sub=0)))
    o.append(glow(rock(r,p(.050,.074,-.034),(.018,.012,.012),0xFF9A3A,b,4,j=.06,sub=0),.9))
    o.append(rod(r,[p(.055,.022),p(.050,-.012),p(.012,-.022),p(-.030,-.010),p(-.040,.016)],[.005]*5,GD,b,4))
    return o
def brick_(r,c,hx,hy,hz,col,b,ax): m=garb.brick(r,c,hx,hy,hz,col,ax);m.w[:]=0;m.w[:,r.i(b)]=1;return m
def mask(r):
    """костяная маска с клювом в суконном капюшоне и жёлтый шарф"""
    return [*muffler.scarf(r,(0,1.508,.006),(.092,.085),(0xDA981E,0x8E5514),seed=5,out=.050,side=1,pleats=(1.6,1.8),drift=.8,depth=.013)]+onhead(crowns.make(r,'beak'))
def tricorn(r):
    """треуголка с золотым кантом, перья назад"""
    c=V(.112,1.822,.050)
    return [tilt(x,5,-5,V(0,1.79,0)) for x in [crowns.make(r,'tricorn')]+[feather(r,c+V(-.004*i,.004*i,-.014*i),V(.34+.20*i,1.0-.22*i,-.42-.22*i),V(-.7,.5,.9),.36-.05*i,.046-.004*i,cs,'Head',seg=5,tip=.10,bend=-.22,prof=[.4,.9,1.05,.9,.12]) for i,cs in enumerate(([0x4A5F92,0x6C8AC4,0xA6C2EC],[BK2,BK,SH],[BK,0x4A5F92,0x8FAEDF]))]]
def plumage(r):
    """воронья накидка, как на портрете: четыре ряда острых чёрных перьев от шеи до середины плеча, кончики торчат наружу"""
    o=plates.mantle(r,'mantle',(.196,1.462,-.004),27,.92);rng=np.random.default_rng(6)
    for k,(rr,y,L,w,nn,out,bend) in enumerate(((.196,1.470,.215,.0360,19,.80,-.16),(.158,1.500,.185,.0340,17,1.1,-.20),(.112,1.524,.150,.0300,14,1.5,-.22))):
        for i in range(nn):
            t=(i+.5)/nn*2*np.pi+k*.2;x,zz=np.sin(t),np.cos(t)
            if abs(np.sin(t/2))<(.36,.38,.42)[k] or(k==0 and abs(x)>.62): continue       # спереди камзол открыт, на плечах свои ряды
            wide=1.06+.22*abs(x);p=V(x*rr*wide,y-.034*abs(x)**3,zz*rr*.72-.018)+V(*rng.normal(0,.004,3));d=V(x*out+rng.normal(0,.06),-1,zz*.55-.10+rng.normal(0,.06));m=rng.choice(3,p=(.45,.35,.2))
            o.append(vane(r,p,d,V(x,.45,zz),L*rng.uniform(.88,1.14),w*rng.uniform(.9,1.1),[(0x0E111C,0x1E2640,0x182038),(0x10131F,0x2A3658,0x202A4A),(0x0C0F18,0x171C2E,0x11151F)][m],'Shoulder.L' if x>.55 else 'Shoulder.R' if x<-.55 else 'Chest',edge=[(0x2A3350,0x40548C,0x5670AE),(0x2C3860,0x5069A4,0x6E8CC8),(0x20283E,0x323F64,0x40507E)][m],bend=bend*rng.uniform(.8,1.2),sweep=rng.normal(0,.05),cuts=[(rng.choice((-1,1)),rng.uniform(.40,.56)),(rng.choice((-1,1)),rng.uniform(.66,.80))]))
    return o
def cloak(H):
    """плащ и два ряда перьев поверх него"""
    capes.wear(H,'voron',CD,BK2,0x6A4E1E,bot=.46,w0=.16,w1=.31,jag=.20,seed=61,cols=11,at=.98,R=.17,cord=0xE0A83A,hem=False);onhead(capes.crest(H,'plumage',at=.66));return []
def voron(H,Sr):
    b=garb.voron(H)
    return M.join(flatl([b,mask(H),hat(tricorn(H)),plumage(H),cloak(H),corvid(H,(.190,1.478,-.022),'Shoulder.L',1.30,yaw=52),onhead(weapons.make(H,'musket'))])),springs(True)
def shot():
    """свинцовая пуля с огненным хвостом"""
    A=V(0,0,1);s=St();ms=[glow(rod(RG,[-A*.62,-A*.30,-A*.04,A*.10,A*.17],[.002,.022,.046,.048,.004],[0xFF7A1E,0xFFB43A,0xFFE9A8,0xFFFFFF],B,7),.95),glow(rock(RG,A*.09,(.055,.055,.062),0xFFF6D8,B,3,j=.05),1.)]
    s.mesh(M.join(ms),.1);return s.save('shot_voron')
if __name__=='__main__':
    H,Sr=load();m,s=voron(H,Sr);print('voron',save_hero('voron',H,m,1.98,s))
    if not os.environ.get('WHOLE'): print(shot())
