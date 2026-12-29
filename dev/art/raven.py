"""Ворон: стрелок в вороньей маске и его птицы. raven.py собирает героя и снаряд shot_voron."""
import sys,garb
from dead import *
from dress import *
from props import S as St,RG,B
CO=0x33415E;CD=0x232D44;MU=0xD9A02C;GD=0xD29A3E;BO=0xE6DAC0;BO2=0xBFAF90;BK=0x222838;BK2=0x161A26;SH=0x4C6AA8;LE=0x432C22;EY=0xFFC23A
def onbone(m,i): m.w[:]=0;m.w[:,i]=1;return m
def corvid(r,c,bone,k=1.,yaw=0,eye=EY,wing=0.):
    """сидящий ворон: тело, голова с массивным клювом, сложенные крылья, хвост. Смотрит на +z, c — где лапы"""
    q=E(0,yaw,0);p=lambda x,y,z:V(*c)+q.apply(V(x,y,z)*k);v=lambda x,y,z:q.apply(V(x,y,z));ro=lambda a,b,g:q*E(a,b,g);o=[]
    o.append(sculpt(r,[ell(p(0,.105,-.012),(.056*k,.060*k,.092*k),BK,bone,ro(-32,0,0),k=.02*k),ell(p(0,.170,.052),(.040*k,.040*k,.044*k),BK,bone,k=.022*k),ell(p(0,.140,.044),(.040*k,.040*k,.036*k),0x2C3448,bone,k=.02*k)],.013*k,300,crease=40,noise=.002,nf=30))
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
    """кожаный капюшон, костяная маска с клювом, медные окуляры"""
    hood=sculpt(r,[ell((0,1.735,-.022),(.124,.126,.130),CD,'Head',k=.03),ell((0,1.60,-.036),(.090,.080,.088),CD,'Head',k=.04)],.016,360)
    neck=sculpt(r,[ell((.098*np.cos(q),1.495+.010*np.sin(3*q),-.008+.086*np.sin(q)),(.050,.040,.048),MU if i%3 else 0xB8842A,'Chest',k=.03) for i,q in enumerate(np.linspace(0,2*np.pi,11)[:-1])],.016,340)
    face=sculpt(r,[ell((0,1.682,.058),(.102,.118,.066),BO,'Head',k=.03),ell((0,1.752,.104),(.078,.018,.028),BO,'Head',k=.02),ell((0,1.700,.120),(.040,.052,.034),BO,'Head',k=.03)],.012,520)
    beak=[loft(r,[np.array([V(np.cos(t)*w,y+np.sin(t)*h,zz) for t in np.arange(8)*np.pi/4+np.pi/8]) for y,zz,w,h in((1.690,.118,.046,.050),(1.684,.170,.038,.041),(1.670,.222,.028,.031),(1.648,.268,.019,.022),(1.618,.304,.011,.014),(1.588,.322,.004,.005))],[BO,BO,BO,BO2,GD],'Head',crease=30)]
    seam=[rod(r,[V(s*(.0465-.0085*i),1.690-.004*i-.0045*i*i*.5,.122+.050*i) for i in range(4)],[.0030]*4,0x6A5A44,'Head',4) for s in(-1,1)]+[rod(r,[V(s*.034,1.712,.158),V(s*.031,1.706,.178)],[.0065,.0045],0x3A2E28,'Head',5) for s in(-1,1)]
    st=[rod(r,[V(0,1.690+.043-.006*i-.004*i*i,.140+.034*i)+V(a*.013,.002,0) for a in(-1,1)],[.0030]*2,0x6A5A44,'Head',4) for i in range(4)]
    eyes=[]
    for s in(-1,1):
        c=V(s*.0500,1.710,.114);d=V(s*.46,.10,1);d/=np.linalg.norm(d);eyes+=[rod(r,[c-d*.010,c+d*.010,c+d*.024,c+d*.026],[.043,.043,.039,.031],GD,'Head',12,crease=26),rod(r,[c+d*.012,c+d*.019],[.0305,.0290],0x8A4A12,'Head',12,crease=20),glow(rod(r,[c+d*.019,c+d*.0245,c+d*.027],[.0275,.0205,.002],[EY,0xFFE9A0],'Head',12,crease=20))]
    band=[loft(r,[np.c_[np.sin(a)*(.128+e),np.full(16,1.712+y),np.cos(a)*(.132+e)-.018] for a in[np.linspace(.62,2*np.pi-.62,16)] for y,e in((-.014,-.004),(-.011,.006),(.011,.006),(.014,-.004))],LE,'Head',cap=False)]
    return [hood,neck,face,beak,seam,st,eyes]
def tricorn(r):
    """широкополая шляпа: поля сзади широкие, спереди подогнуты, перья назад"""
    n=20;a=np.arange(n)*2*np.pi/n;fr=np.maximum(0,np.cos(a));bk=np.maximum(0,-np.cos(a));sd=np.abs(np.sin(a))
    rg=lambda k,y,l=0.,w=0.:np.c_[np.sin(a)*(k+w*(.10*sd)),y-.022+l*(1.15*fr**2+.62*sd**4-.16*bk),np.cos(a)*(k*1.04+w*(.070*bk-.050*fr))-.012]
    top=[rg(.118,1.792),rg(.150,1.790,.012,.3),rg(.196,1.790,.050,.8),rg(.232,1.796,.085,1.),rg(.238,1.806,.090,1.),rg(.198,1.806,.055,.8),rg(.146,1.808,.016,.3),rg(.124,1.814),rg(.118,1.862),rg(.104,1.902),rg(.070,1.922),rg(.010,1.924)]
    o=[loft(r,top,[BK2,BK2,BK2,MU,CO,CO,CO,CO,CO,CO,CO],'Head',crease=36)]
    o.append(loft(r,[rg(.124,1.814),rg(.131,1.818),rg(.128,1.846),rg(.119,1.850)],MU,'Head',cap=False,crease=26))
    c=V(.112,1.816,.060);o+=[feather(r,c+V(-.004*i,.004*i,-.014*i),V(.50+.10*i,.82-.24*i,-1.0),V(-.6,1,.2),.40-.05*i,.046-.004*i,cs,'Head',seg=5,tip=.10,bend=-.22,prof=[.4,.9,1.05,.9,.12]) for i,cs in enumerate(([BK,SH,0x7FA0DC],[BK2,BK,SH],[MU,0xF0C45A,0xFFF0C8]))]
    o+=[rod(r,[c+V(.010,-.002,.010),c+V(.020,-.002,.018)],[.024,.019],GD,'Head',8),glow(rock(r,c+V(.022,-.002,.020),(.010,.012,.010),EY,'Head',2,j=.04,sub=0))]
    return o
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
    return M.join(flatl([b,mask(H),hat(tricorn(H)),plumage(H),cloak(H),corvid(H,(.216,1.424,-.012),'Shoulder.L',1.36,yaw=20),musket(H)])),springs(True)
def shot():
    """свинцовая пуля с огненным хвостом"""
    A=V(0,0,1);s=St();ms=[glow(rod(RG,[-A*.62,-A*.30,-A*.04,A*.10,A*.17],[.002,.022,.046,.048,.004],[0xFF7A1E,0xFFB43A,0xFFE9A8,0xFFFFFF],B,7),.95),glow(rock(RG,A*.09,(.055,.055,.062),0xFFF6D8,B,3,j=.05),1.)]
    s.mesh(M.join(ms),.1);return s.save('shot_voron')
if __name__=='__main__':
    H,Sr=load();m,s=voron(H,Sr);print('voron',save_hero('voron',H,m,1.98,s))
    if not os.environ.get('WHOLE'): print(shot())
