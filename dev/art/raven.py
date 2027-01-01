"""Ворон: стрелок в вороньей маске и его птицы. raven.py собирает героя и снаряд shot_voron."""
import sys,garb,crowns,weapons,capes,plates
from dead import *
from dress import *
from make_heroes import tilt
from props import S as St,RG,B
from plush import quill as feather,vane
import tailor as TL
CO=0x33415E;CD=0x232D44;MU=0xD9A02C;GD=0xD29A3E;BO=0xE6DAC0;BO2=0xBFAF90;BK=0x222838;BK2=0x161A26;SH=0x4C6AA8;LE=0x432C22;EY=0xFFC23A
def onbone(m,i): m.w[:]=0;m.w[:,i]=1;return m
def corvid(r,c,bone,k=1.,yaw=0,eye=EY,wing=0.):
    """сидящий ворон: тело, голова с массивным клювом, сложенные крылья, хвост. Смотрит на +z, c — где лапы"""
    q=E(0,yaw,0);p=lambda x,y,z:V(*c)+q.apply(V(x,y,z)*k);v=lambda x,y,z:q.apply(V(x,y,z));ro=lambda a,b,g:q*E(a,b,g);o=[]
    o.append(sculpt(r,[ell(p(0,.105,-.012),(.054*k,.060*k,.094*k),BK,bone,ro(-34,0,0),k=.02*k),ell(p(0,.176,.050),(.037*k,.036*k,.045*k),BK,bone,k=.022*k),ell(p(0,.136,.050),(.036*k,.044*k,.032*k),0x232A3A,bone,k=.02*k),ell(p(0,.172,.088),(.017*k,.015*k,.022*k),BK2,bone,k=.012*k)],.0085*k,900,crease=80,smooth=.005*k,jit=0.))
    o+=[rod(r,[p(0,.173,.080),p(0,.175,.104),p(0,.171,.128),p(0,.160,.150),p(0,.143,.166)],[.0165*k,.0160*k,.0130*k,.0080*k,.001],[0x1C1E26,0x262A36,0x323746,0x444A5C],bone,10,crease=50,sy=1.15),rod(r,[p(0,.160,.084),p(0,.156,.140)],[.0115*k,.002*k],0x23262F,bone,8,crease=50)]+[feather(r,p(.020*np.sin(a),.128-.010*j,.072-.004*j),v(np.sin(a)*.5,-1,.32),v(np.sin(a),.2,1),.050*k,.013*k,[BK,0x2C3550],bone,seg=2,tip=.2,prof=[.7,1,.5]) for j in range(2) for a in(-1.0,-.35,.35,1.0)]
    for s in(-1,1):
        o.append(glow(rock(r,p(s*.0315,.184,.066),(.0085*k,.0085*k,.0085*k),eye,bone,3,j=0,sub=1)))
        for i,(y,L,w) in enumerate(((.142,.150,.034),(.124,.175,.030),(.106,.190,.024))): o.append(feather(r,p(s*(.046-.004*i),y,.034-.012*i),v(s*(-.10),-.46,-1),v(s*1.,.5,0),L*k,w*k,[0x323E60 if i==0 else BK,BK2],bone,seg=4,tip=.25,prof=[.7,1,.9,.3]))
        # лапы: пушистое бедро, короткая цевка, три пальца вперёд и один назад
        o.append(rod(r,[p(s*.021,.074,-.004),p(s*.023,.046,.010),p(s*.024,.026,.014)],[.020*k,.017*k,.007*k],[BK,BK,BK2],bone,7,crease=60));o.append(rod(r,[p(s*.024,.030,.014),p(s*.024,.008,.018)],[.0058*k,.0062*k],0x4A4450,bone,5,crease=60))
        for a in(-32,0,32,180): u=np.radians(a+s*8);o.append(rod(r,[p(s*.024,.010,.018),p(s*.024+np.sin(u)*.016,.011,.018+np.cos(u)*.018),p(s*.024+np.sin(u)*.027,.000,.018+np.cos(u)*.030)],[.0060*k,.0054*k,.0012*k],[0x4A4450,0x4A4450,0x1C1A22],bone,5,crease=60))
    for a in(-14,0,14): o.append(feather(r,p(0,.082,-.076),v(np.sin(np.radians(a)),-.42,-1),v(0,1,0),.135*k,.026*k,[BK,BK2],bone,seg=2,tip=.7,prof=[.8,1,.9]))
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
    return [TL.scarf(r,(0,1.512,.006),(.098,.090),.042,(0xE0A92E,0x8E661C),seed=12,loops=3,rows=32,n=13,sag=.030,amp=.17,gap=.034,tilts=(.15,-.12,.10))]+onhead(crowns.make(r,'beak'))
def tricorn(r):
    """треуголка с золотым кантом, перья назад"""
    c=V(.112,1.822,.060)
    return [tilt(x,5,-5,V(0,1.79,0)) for x in [crowns.make(r,'tricorn')]+[feather(r,c+V(-.004*i,.004*i,-.014*i),V(.50+.10*i,.82-.24*i,-1.0),V(-.6,1,.2),.40-.05*i,.046-.004*i,cs,'Head',seg=5,tip=.10,bend=-.22,prof=[.4,.9,1.05,.9,.12]) for i,cs in enumerate(([0x4A5F92,0x6C8AC4,0xA6C2EC],[BK2,BK,SH],[BK,0x4A5F92,0x8FAEDF]))]]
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
