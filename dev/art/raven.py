"""Ворон: стрелок в вороньей маске и его птицы. raven.py собирает героя и снаряд shot_voron."""
import sys,garb,crowns,weapons
from dead import *
from dress import *
from props import S as St,RG,B
from plush import quill as feather
import tailor as TL
CO=0x33415E;CD=0x232D44;MU=0xD9A02C;GD=0xD29A3E;BO=0xE6DAC0;BO2=0xBFAF90;BK=0x222838;BK2=0x161A26;SH=0x4C6AA8;LE=0x432C22;EY=0xFFC23A
def onbone(m,i): m.w[:]=0;m.w[:,i]=1;return m
def corvid(r,c,bone,k=1.,yaw=0,eye=EY,wing=0.):
    """сидящий ворон: тело, голова с массивным клювом, сложенные крылья, хвост. Смотрит на +z, c — где лапы"""
    q=E(0,yaw,0);p=lambda x,y,z:V(*c)+q.apply(V(x,y,z)*k);v=lambda x,y,z:q.apply(V(x,y,z));ro=lambda a,b,g:q*E(a,b,g);o=[]
    o.append(sculpt(r,[ell(p(0,.105,-.012),(.056*k,.060*k,.092*k),BK,bone,ro(-32,0,0),k=.02*k),ell(p(0,.170,.052),(.040*k,.040*k,.044*k),BK,bone,k=.022*k),ell(p(0,.140,.044),(.040*k,.040*k,.036*k),0x2C3448,bone,k=.02*k)],.011*k,420,crease=80,smooth=.005*k,jit=0.))
    o+=[rod(r,[p(0,.172,.082),p(0,.172,.112),p(0,.160,.140),p(0,.142,.158)],[.019*k,.017*k,.010*k,.001],0x5A5F70,bone,6,crease=26,sy=.8),rod(r,[p(0,.160,.084),p(0,.156,.128)],[.012*k,.003*k],0x3C404E,bone,5,crease=26)]
    for s in(-1,1):
        o.append(glow(rock(r,p(s*.031,.182,.070),(.0085*k,.0085*k,.0085*k),eye,bone,3,j=0,sub=0)))
        for i,(y,L,w) in enumerate(((.142,.150,.034),(.124,.175,.030),(.106,.190,.024))): o.append(feather(r,p(s*(.046-.004*i),y,.034-.012*i),v(s*(-.10),-.46,-1),v(s*1.,.5,0),L*k,w*k,[SH if i==0 else BK,BK2],bone,seg=3,tip=.25,prof=[.7,1,.9,.3]))
        o.append(rod(r,[p(s*.022,.056,.010),p(s*.024,.004,.020)],[.008*k,.006*k],0x5A5F70,bone,4))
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
    return [TL.scarf(r,(0,1.500,-.002),(.092,.084),.038,(0xE4AC36,0x94601A),seed=12)]+onhead(crowns.make(r,'beak'))
def tricorn(r):
    """треуголка с золотым кантом, перья назад"""
    c=V(.112,1.822,.060)
    return [crowns.make(r,'tricorn')]+[feather(r,c+V(-.004*i,.004*i,-.014*i),V(.50+.10*i,.82-.24*i,-1.0),V(-.6,1,.2),.40-.05*i,.046-.004*i,cs,'Head',seg=5,tip=.10,bend=-.22,prof=[.4,.9,1.05,.9,.12]) for i,cs in enumerate(([BK,SH,0x7FA0DC],[BK2,BK,SH],[MU,0xF0C45A,0xFFF0C8]))]
def plumage(r):
    """воронья накидка: перья рядами по плечам"""
    o=[];rng=np.random.default_rng(6)
    for k,(rr,y,L,w,nn) in enumerate(((.205,1.430,.165,.036,17),(.170,1.468,.150,.034,15),(.125,1.500,.135,.031,13))):
        for i in range(nn):
            t=(i+.5)/nn*2*np.pi+k*.2;x,zz=np.sin(t),np.cos(t)
            if abs(np.sin(t/2))<(.30,.36,.42)[k]: continue       # спереди камзол открыт
            wide=1.06+.20*abs(x);p=V(x*rr*wide,y-.030*abs(x)**3,zz*rr*.70-.018);d=V(x*.62,-1,zz*.55-.10);col=[SH if (i+k)%3==0 else BK,BK if i%2 else 0x2C3448,BK2];o.append(feather(r,p,d,V(x,.35,zz),L*rng.uniform(.88,1.12),w,col,'Shoulder.L' if x>.55 else 'Shoulder.R' if x<-.55 else 'Chest',seg=3,tip=.12,prof=[.75,1.05,.95,.2]))
    return o
def cloak(H):
    """плащ и два ряда перьев поверх него"""
    cp=cape(H,CD,BK2,0x6A4E1E,bot=.46,w0=.16,w1=.31,jag=.20,seed=61,cols=11,sign='wing',sc=(MU,BO),sy=.40,sk=.135,stitch=False);from scipy.spatial import cKDTree
    n=len(cp.v);T=cKDTree(cp.v);o=[];rng=np.random.default_rng(9)
    for y,L,w,cs in((.74,.27,.050,[BK,0x2C3448,BK2]),(.62,.22,.044,[SH,BK,BK2])):
        zs=cp.v[np.abs(cp.v[:,1]-y)<.07];x1=np.abs(zs[:,0]).max()*.94
        for i,x in enumerate(np.linspace(-x1,x1,8)):
            c=zs[np.argmin(np.abs(zs[:,0]-x)+(zs[:,2]-zs[:,2].min())*.05)];p=V(x,y+rng.uniform(-.015,.015),c[2]-.016);m=feather(H,p,V(x*.25,-1,-.06),V(0,.1,-1),L*rng.uniform(.9,1.1),w,cs,'Cape2',seg=3,tip=.15,prof=[.6,1.05,1,.25]);m.w=cp.w[T.query(m.v)[1]];o.append(m)
    return [cp]+o
def voron(H,Sr):
    b=garb.voron(H)
    return M.join(flatl([b,mask(H),hat(tricorn(H)),plumage(H),cloak(H),corvid(H,(.216,1.424,-.012),'Shoulder.L',1.36,yaw=20),onhead(weapons.make(H,'musket'))])),springs(True)
def shot():
    """свинцовая пуля с огненным хвостом"""
    A=V(0,0,1);s=St();ms=[glow(rod(RG,[-A*.62,-A*.30,-A*.04,A*.10,A*.17],[.002,.022,.046,.048,.004],[0xFF7A1E,0xFFB43A,0xFFE9A8,0xFFFFFF],B,7),.95),glow(rock(RG,A*.09,(.055,.055,.062),0xFFF6D8,B,3,j=.05),1.)]
    s.mesh(M.join(ms),.1);return s.save('shot_voron')
if __name__=='__main__':
    H,Sr=load();m,s=voron(H,Sr);print('voron',save_hero('voron',H,m,1.98,s))
    if not os.environ.get('WHOLE'): print(shot())
