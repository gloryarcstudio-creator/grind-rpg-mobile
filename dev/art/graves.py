"""Старый погост: олень, жук, черепаха и сова этой земли, щенок-скелет Мосол, могильщик Савва, тисы,
ограды, знамёна, снаряды нежити. Надгробия, склеп и часовня в tombs.py. graves.py [имена] собирает только нужное."""
from dead import *
from sights import smooth,plank,slat,turn
from props import S,crown,trunk as bole
import quads as QS
import props as PR
import own,shells,quads,pets,folk,smocks
from pets import scarf,KID
from maw import hinge,orb
from spire import *
from roofs import plane,tiles,COOL
STONE=(0x9E9AAC,0x86849A,0xB4AEB8,0xA49A9C);STD=0x5C5A6C;MOSSG=0x5E7A42;SOIL=0x4E3D30;SOIL2=0x5E4A3A;IRN=0x2E3238;IRN2=0x454B52;WOOD=0x5A4A3E;WOOD2=0x74604E
def P_(m): m.em[:]=1;return m
from facets import chip
from relics import skull0,bone0,rib,horn,put
# ---------- звери ----------
def paledeer():
    g,s,p=beast('stag');k=.46;r=QS.deerhead(s,k);cols={'Material.003':0x6E7672,'Material':0x98A49C,'Material.010':0xCDD4CA,'Material.001':0x2E3432,'Material.011':0x7CFF8E,'horn':0xE9DCC0}
    m=wm([(a,v*k,f,w) for a,v,f,w in p],cols);m.w=np.pad(m.w,((0,0),(0,len(r.names)-m.w.shape[1])));rng=np.random.default_rng(3);m.fc=np.clip(m.fc*(1+(rng.random((len(m.f),1))-.5)*.10),0,1);fur=QS.stagfur(r,m,k,0x59625E,0xDDE6DC,COOL,ok=lambda q,b,u:not(-.26<q[2]<.40 and .86*k/.44<q[1]<1.16*k/.44 and abs(u[0])>.4));m,fur=QS.wear(r,m,fur,QS.HIDE['paledeer']);o=[QS.dabs(r,m,QS.FAWN,.050,GL,.9)]+QS.deerface(r,m,fur,k,0x7CFF8E,0x7CFF8E,0x59625E,.8)
    hn=np.unique(m.f[np.abs(m.fc-hexc(0xE9DCC0)).sum(1)<.16]);hv=m.v[hn];hw=m.w[hn];top=hv[:,1].argsort()[::-1];got=[]
    for i in top:
        if all(np.linalg.norm(hv[i]-q)>.16 for q in got) and len(got)<8: got.append(hv[i]);b=r.names[int(hw[i].argmax())];o.append(flame(r,hv[i]-V(0,.03,0),(0,1,-.3),.15-.008*len(got),.028,b,(GL2,GL,PALE),(1,0,0),.1))
    bk=lambda y,z:r.names[int(m.w[np.argmin(((m.v-V(.12,y,z))**2).sum(1))].argmax())]
    T=trimesh.Trimesh(m.v,m.f,process=False);zs=np.linspace(-.18,.30,5)      # рёбра проступают на боках
    for sg in(-1,1):
        for z in zs:
            pts=[]
            for y in(1.18,1.08,.98,.90):
                y*=k/.44;h,_,_=T.ray.intersects_location([V(sg*1.2,y,z+.05*(1.18-y))],[V(-sg,0,0)])
                if len(h): pts.append(h[np.argmax(h[:,0]*sg)]+V(sg*.006,0,0))
            if len(pts)>2: o.append(rod(r,pts,[.010]+[.020]*(len(pts)-2)+[.008],BN,bk(pts[1][1],z),4,crease=30))
    return save('paledeer',r,M.join(o),clips(g,s,r,STAG,k),2.35)
# ---------- питомец ----------
def pet_mosol():
    """Мосол: щенок-скелет. Большой череп, хвост-хребет с зелёным огоньком, лиловый шарф"""
    g,s,p=srcw();r=quad(s,.235,[(.36,-.21),(.38,-.08),(.39,.06),(.40,.16)],[(.44,.20),(.49,.24),(.54,.27),(.59,.30)],(.09,.30,.14),(.095,.31,-.17),foot=.035,ears=V(.10,.74,.29),tail=[(.42,-.31),(.50,-.41),(.60,-.45)]);r=hinge(r,True,Maw=('Head',V(0,.590,.345)));o=[];w=BN;w2=BN2
    ps=[ell((0,.655,.29),(.158,.140,.150),w,'Head',k=.03),cone((0,.612,.38),(0,.590,.525),.088,.060,w,'Head',k=.035),ell((0,.552,.42),(.074,.022,.100),PIT,'Head',k=.004,sub=True)]+[ell((s_*.098,.615,.34),(.050,.034,.055),w2,'Head',k=.02) for s_ in(-1,1)]
    ps+=[ell((s_*.073,.672,.415),(.052,.050,.052),PIT,'Head',k=.006,sub=True) for s_ in(-1,1)]+[ell((0,.632,.545),(.024,.020,.024),PIT,'Head',k=.003,sub=True)]
    for sg,sd in((1,'.L'),(-1,'.R')): ps+=[cone((sg*.095,.735,.27),(sg*(.150 if sg>0 else .185),.905 if sg>0 else .845,.235),.058,.012,w,'Ear1'+sd,k=.02,flat=(1.1,1,.5)),cone((sg*.100,.755,.296),(sg*.138,.850,.262),.034,.006,PIT,'Ear1'+sd,k=.004,flat=(1.1,1,.5),sub=True)]
    o.append(sculpt(r,ps,.0165,1200,crease=36))
    # челюсть отдельной косточкой, глаза горят в глазницах, веки костяные
    o.append(sculpt(r,[cone((0,.560,.350),(0,.545,.500),.074,.044,w2,'Maw',k=.02,flat=(1,.42,1)),ell((0,.572,.43),(.050,.016,.080),PIT,'Maw',k=.004,sub=True)],.0145,200,crease=36))
    for s_ in(-1,1): o+=orb(r,(.072,.672,.392),s_,.044,0x7CF08E,out=16,up=4,glow=1.,lid=0xCFC3A6,white=0x1F6B3C,lite=True,**{**KID,'pupil':(17,20)})
    for s_ in(-1,1): j=r.i('LidsL' if s_>0 else 'LidsR');r.pos[j]=V(s_*.072,.672,.392);r.rot[j]=R.from_euler('yx',[s_*16,-4],degrees=True)
    for s_ in(-1,1): o+=[rod(r,[V(s_*x,.583,z),V(s_*x*.95,.555,z)],[.012,.004],0xFBF3DE,'Head',4) for x,z in((.030,.525),(.052,.485),(.062,.44))]+[rod(r,[V(s_*x,.560,z),V(s_*x,.585,z+.002)],[.010,.003],0xFBF3DE,'Maw',4) for x,z in((.024,.492),(.046,.462))]
    n=8       # хребет
    for i in range(n): u=i/(n-1);z=.17-.46*u;y=.455-.035*u+.018*np.sin(u*3);b='Torso2' if u<.35 else 'Torso' if u<.65 else 'Back';o+=[rock(r,V(0,y,z),(.034,.026,.028),w if i%2 else w2,b,60+i,j=.06,sub=0),rod(r,[V(0,y+.01,z),V(0,y+.060,z-.022)],[.014,.003],w,b,4,crease=20)]
    for i in range(4):
        z=.125-.080*i;q=(.108,.118,.112,.094)[i];b='Torso2' if i<2 else 'Torso'
        for s_ in(-1,1): a=np.linspace(0,1,5);o.append(rod(r,[V(s_*q*np.sin(np.pi*(.06+.80*u)),.455-.185*u-.02*np.sin(np.pi*u),z-.030*np.sin(np.pi*u)) for u in a],[.013,.017,.017,.015,.007],w if (i+(s_>0))%2 else w2,b,4,crease=40))
    o+=[sculpt(r,[ell((0,.400,-.225),(.072,.050,.060),w,'Back',k=.02),ell((0,.395,.165),(.064,.056,.044),w,'Torso2',k=.02)],.019,150)]
    tl=[V(0,.42,-.30),V(0,.47,-.37),V(0,.53,-.42),V(0,.60,-.45),V(0,.67,-.45)];o+=[rock(r,q,(.030-.003*i,.026-.002*i,.030-.003*i),w if i%2 else w2,('Tail1','Tail1','Tail4','Tail4','Tail6')[i],70+i,j=.06,sub=0) for i,q in enumerate(tl)]+[flame(r,tl[-1]+V(x,.02,0),(x*5,1,-.1),l,.036,'Tail6',(GL2,GL,PALE),(1,0,0),x*4) for x,l in((-.022,.13),(0,.20),(.022,.14))]
    lg=[];lg=legs(r,(.040,.022,.018,.044),(.050,.028,.020,.018,.044),w,w2,w2,.012);o.append(sculpt(r,lg,.0145,900,crease=38));o+=[rock(r,r.pos[r.i(n_)],(.028,.028,.028),w,n_,90,j=.05,sub=0) for n_ in r.names if n_[:-2] in('FK','BK','FLo','BLo')]
    o.append(scarf(r,(0,.505,.215),(.105,.095),'Neck1',24,1.0,cols=(0x8A56D8,0x55309A)));m=M.join(flatl(o))
    return save('pet_mosol',r,m,clips(g,s,r,WOLF,.2),1.0)
# ---------- житель ----------
def savva(H,S_):
    """Савва, могильщик: широкополая шляпа, седые усы, зелёный плащ, заступ и фонарь на поясе"""
    a=S_['a'];dk=0x31443C;sk=0xF2C09A;hr=0xC9C6BE;le=0x5A3E2C
    b=smocks.savva(H)
    hd=folk.kin.head(H,'savva')
    n=16;q=np.arange(n)*2*np.pi/n;br=lambda y,r,w:np.c_[np.cos(q)*r,y+w*np.cos(q*2)+.010*np.sin(q*3),np.sin(q)*r*1.04]
    hat=[loft(H,[br(1.770,.10,0),br(1.752,.262,-.022),br(1.766,.272,-.024),br(1.790,.150,-.004)],[0x1E2622,0x2C3A34,0x34443C],'Head',cap=False,crease=46),loft(H,[br(1.785,.146,0),br(1.850,.136,0),br(1.925,.122,.006),br(1.945,.090,.012),br(1.930,.012,.004)],[0x2C3A34,0x2C3A34,0x34443C,0x24302B],'Head',cap=False,crease=36),loft(H,[br(1.788,.151,0),br(1.818,.148,0)],0x8A5A8E,'Head',cap=False,crease=40)]
    cp=cape(H,dk,0xA8925C,0x1E2824,bot=.44,w0=.17,w1=.30,jag=.10,wrap=.11,z1=-.34,seed=62)
    scf=[rod(H,[V(np.cos(t)*.108,1.505+.012*np.sin(t*2),np.sin(t)*.100-.004) for t in np.linspace(0,2*np.pi,13)],[.036]*13,0x8A5A8E,'Chest',6),feather(H,V(-.05,1.50,.105),V(-.12,-1,.16),V(0,0,1),.30,.040,[0x8A5A8E,0x74487A],'Chest',seg=3,tip=1,prof=[1,1,1])]
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a_,s=0,t=0:g+z*a_+x*s+y*t       # заступ лезвием вниз
    sh=[rod(H,[p(.62),p(.2,.006),p(-.2,-.006),p(-.62)],[.019,.020,.020,.019],WOOD2,bn,7),rod(H,[p(.62,-.085),p(.62,.085)],[.022,.022],WOOD,bn,6),rod(H,[p(-.50),p(-.66)],[.028,.026],IRN2,bn,7)]
    R_=[np.array([p(-t,s*w_,.012*(1-abs(s))+h) for s,h in((-1,.006),(0,.010),(1,.006),(1,-.006),(0,-.002),(-1,-.006))]) for t,w_ in((.64,.105),(.80,.110),(.92,.085),(1.00,.010))];sh.append(loft(H,R_,[0x6E757C,0x868E96,0xC2CAD2],bn,crease=12))
    lt=folk.lantern(H,(.215,1.02,.085),'Hips',1.05,GL);kb=[sculpt(H,[ell((-.175,.93,.055),(.052,.070,.070),le,'Hips',k=.02),ell((-.186,.975,.055),(.052,.032,.074),0x4A3222,'Hips',k=.012)],.016,180)]
    ky=[rod(H,[V(.06+.03*np.cos(t),.955+.03*np.sin(t),.182) for t in np.linspace(0,2*np.pi,9)],[.005]*9,0xC9A24A,'Hips',4)]+[rod(H,[V(.045+.018*i,.93,.186),V(.040+.022*i,.86,.190)],[.006,.009],0xC9A24A,'Hips',4) for i in range(3)]
    return M.join(flatl([b,hd,hat,cp,scf,sh,lt,kb,ky])),springs(True)
def folk_savva(): H,S_=load();m,s=savva(H,S_);m=headscale(H,m);return 'savva',write_model(f'{OUT}/folk_savva.bytes',H,relief(m),'human',2.0,s)
# ---------- надгробия ----------
def slabof(pts,z0,z1,c,ms,bev=.03,rot=None,off=V(0,0,0)):
    """плоский камень по контуру, спереди фаска"""
    p=np.array(pts);cn=p.mean(0);F=lambda k,z:np.c_[(p-cn)*k+cn,np.full(len(p),z)];m=loft(RG,[F(1-bev*1.4,z1),F(1,z1-bev),F(1,z0+bev),F(1-bev*1.4,z0)],[tuple_mix(c,1.08),c,tuple_mix(c,.92)],B,crease=16)
    if rot is not None: m.v=rot.apply(m.v)
    m.v=m.v+off;ms.append(m);return m
def candle(p,h,c=0xF1E6C8):
    m=[rod(RG,[p,p+V(0,h*.9,0),p+V(0,h,0)],[.040,.034,.022],c,B,6,crease=30),rock(RG,p+V(0,.01,0),(.060,.018,.055),0xDCCFAE,B,3,j=.1,sub=0)];f_=rod(RG,[p+V(0,h,0),p+V(0,h+.035,0),p+V(.006,h+.10,0)],[.010,.022,.001],0xBFFFC4,B,5);return m+[P_(f_)]
# ---------- деревья ----------
def lamp_(c,k=1.):
    """кованый фонарь с зелёным огнём висит под точкой c"""
    q=lambda x,y,z:c+V(x,y,z)*k;o=[rod(RG,[c,q(0,-.10,0)],[.010*k]*2,IRN,B,4),loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.09,.012),(.13,.085),(.145,.090))],[IRN2,IRN],B,crease=15),loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.33,.085),(.355,.090),(.37,.050))],[IRN,IRN2],B,crease=15)];g=loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.145,.060),(.24,.068),(.33,.060))],0xB6FFBE,B,crease=15);o.append(P_(g))
    return o+[rod(RG,[q(np.cos(a)*.076,-.14,np.sin(a)*.076),q(np.cos(a)*.076,-.34,np.sin(a)*.076)],[.009*k]*2,IRN,B,4) for a in np.arange(6)*np.pi/3]
def yew(i):
    """тис: тёмный плотный конус"""
    s=S();rng=np.random.default_rng(3080+i);cols=(0x2C4A3C,0x37594A,0x24403A) if i==0 else (0x33504A,0x3E6254,0x284644);h=(2.35,1.45)[i]
    bl=[(V(0,h*.22,0),(.52,h*.24,.52)),(V(.04,h*.46,.02),(.44,h*.24,.44)),(V(-.03,h*.68,0),(.33,h*.20,.33)),(V(.02,h*.88,0),(.19,h*.17,.19))] if i==0 else [(V(0,h*.32,0),(.56,h*.34,.56)),(V(.24,h*.50,.14),(.38,h*.30,.38)),(V(-.20,h*.62,-.08),(.36,h*.30,.36))]
    s.mesh([rod(RG,[V(0,-.05,0),V(0,h*.5,0)],[.13,.07],0x4A3A30,B,6)],.4);crown(s,bl,cols,rng,puff=.27,L=.20,W=.21,sw=.45,k0=.46,tone='pine');
    for k in range(7 if i else 5): a=k*2.4;q=.40*(1-.10*k);y=h*(.25+.09*k);s.mesh([rock(RG,V(np.cos(a)*q,y,np.sin(a)*q),(.030,.030,.030),0xC8404A,B,k,j=.05,sub=0)],.1)
    return s.save(f'yew{i}')
# ---------- кладка ----------
def wallrun(ms,rng,a,b,h,th=.24,cols=STONE,bw=.62,bh=.30,hole=None,cap=False):
    """стена из камней от a до b. h(u) — высота в доле пути u, hole(x,y) — где камня нет"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);d=(b-a)/L;yaw=np.degrees(np.arctan2(-d[2],d[0]));q=turn(yaw);y=0;row=0;hm=max(h(u) for u in np.linspace(0,1,21))
    while y<hm:
        x=-(row%2)*bw*.5
        while x<L-.02:
            w=bw*rng.uniform(.82,1.18);x0=max(0,x);x1=min(L,x+w)
            if L-x1<.16: x1=L
            c=(x0+x1)/2;hh=bh*rng.uniform(.94,1.04)
            if x1-x0>.10 and y+bh*.45<h(c/L)+rng.uniform(-.10,.10) and not(hole and hole(c,y+bh/2)):
                m=loftbox3(RG,V(0,0,0),V((x1-x0)/2-.010,hh/2-.006,th*rng.uniform(.93,1.06)),tuple_mix(cols[int(rng.integers(len(cols)))],rng.uniform(.88,1.10)),B);m.v=(q*turn(rng.uniform(-1.2,1.2),0,rng.uniform(-1.3,1.3))).apply(m.v)+a+d*c+V(0,y+hh/2,0);ms.append(m)
            x=x1 if x1>x else x+w
        y+=bh;row+=1
def ivy(s,rng,a,b,h,n=60,side=-1):
    """плющ по стене: стебли ползут от земли вверх и расходятся, по обе стороны сидят сердцевидные листья, к концу мельче"""
    a=V(*a);b=V(*b);W=np.linalg.norm(b-a);d=(b-a)/W;nr=np.cross(d,V(0,1,0))*side;many=max(2,int(round(n/9)));C=(0x4E7A3E,0x3E6636,0x688E48)
    for i in range(many):
        u=W*(i+rng.uniform(.25,.75))/many;H=h*rng.uniform(.55,1.);k=max(3,int(round(n/many)));lean_=rng.uniform(-.30,.30);P=[a+d*(u+lean_*t*W*.8+.05*np.sin(t*7+i))+nr*(.262+.015*np.sin(t*9+i))+V(0,H*t,0) for t in np.linspace(0,1,6)];s.mesh([rod(RG,P,[.017,.015,.013,.011,.008,.003],0x5A4632,B,4)],.2)
        for j in range(k):
            t=(j+.6)/k;q=t*5;m=int(min(q,4));p=P[m]+(P[m+1]-P[m])*(q-m);g=(-1)**j;l=.215*(1-.42*t)*rng.uniform(.85,1.15);v=d*g*rng.uniform(.6,1.)+V(0,rng.uniform(-.65,.15),0);v/=np.linalg.norm(v);z=np.cross(v,nr);PR.foil(s,p+nr*.012,v+nr*.22,z/np.linalg.norm(z),nr,l,l*.48,hx(C[(i+j)%3]),nr*.8+V(0,.5,0),(1-PR.KEEP,)*2,'heart','green',.80+.34*t+.10*rng.random())
def gravewall(i):
    """стена кладбища: старая кладка под накрывными плитами, поверху кованые пики, местами мох и плющ. Звено идёт вдоль z"""
    s=S();rng=np.random.default_rng(3160+i);ms=[];y=-.04
    for k,(h,n) in enumerate(((.38,2),(.31,3),(.31,2),(.16,3))): ms+=PR.course(rng,y,h,.245-.006*k,n,STONE,bev=.028,chip=.55,shift=k+i);y+=h
    cap=PR.course(rng,y,.14,.315,2,(STONE[2],STONE[0]),bev=.05,chip=.7);ms+=cap;y+=.14
    if i==0:
        for k in range(4): z=-.45+.30*k;h=.62+.07*(k%2);ms+=[rod(RG,[V(0,y-.02,z),V(0,y+h,z)],[.024,.022],IRN,B,5),rod(RG,[V(0,y-.02+h,z),V(0,y+.05+h,z),V(0,y+.20+h,z)],[.022,.046,.001],IRN2,B,4,crease=14)]
        ms.append(rod(RG,[V(0,1.64,-.60),V(0,1.64,.60)],[.020,.020],IRN,B,4))
    else:
        for k,(h,w) in enumerate(((.62,.30),(.60,.285),(.58,.27))): ms.append(PR.block(rng,(0,-.04+sum((.62,.60,.58)[:k])+h/2,0),(w+.03,h/2-.006,w),STONE[(k+1)%4],.04,.6))
        top=PR.block(rng,(0,1.83,0),(.40,.075,.36),STONE[2],.05,.7);cap=cap+[top];ms+=[top,PR.block(rng,(0,1.95,0),(.27,.05,.24),STONE[1],.03,.4),loft(RG,[ring(V(0,y,0),r,14) for y,r in((1.99,.13),(2.02,.10),(2.05,.085),(2.08,.125),(2.14,.168),(2.21,.180),(2.28,.165),(2.34,.118),(2.375,.055),(2.40,.030),(2.425,.008))],[tuple_mix(STONE[2],q) for q in(.86,.80,.80,.88,.95,1.02,1.06,1.10,1.12,1.14)],B,crease=60)]+[rod(RG,[V(0,1.64,sg*.24),V(0,1.64,sg*.60)],[.020,.020],IRN,B,4) for sg in(-1,1)]+[rod(RG,[V(0,1.22,sg*.45),V(0,1.86,sg*.45),V(0,2.04,sg*.45)],[.022,.024,.001],IRN,B,4) for sg in(-1,1)]
    s.mesh(ms,.65,moss=(MOSSG,.86,1.6),dist=.5)
    for m in cap: PR.moss(s,rng,PR.upper(m,rng,16,.6),2,.17,(0x5E7A42,0x6E8A4A,0x4E6A3A),'green',.08)
    ivy(s,rng,(.0,0,-.55),(.0,0,.55),1.1,14,1);ivy(s,rng,(0,0,.55),(0,0,-.55),1.0,12,1);return s.save(f'gravewall{i}')
def bonefence(i):
    """звено ограды стана нежити, 1.3 м вдоль x: камень и кованые пики. 1 — череп на пике, 2 — рёбра"""
    s=St();rng=np.random.default_rng(3190+i);ms=[]
    for k in range(4): ms.append(rock(RG,V(-.50+.33*k,.14+rng.uniform(-.02,.03),rng.uniform(-.03,.03)),(.185,.18+rng.uniform(0,.05),.20),STONE[(k+i)%4],B,3190+10*i+k,EU(0,rng.uniform(-20,20),0),j=.10))
    for k in range(5):
        if i==2 and k in(1,2,3): continue
        x=-.52+.26*k;H0=1.42+rng.uniform(-.08,.12)+(.14 if k==2 else 0);ln=rng.uniform(-.05,.05);ms.append(rod(RG,[V(x,.12,0),V(x+ln,H0-.20,0)],[.032,.028],IRN,B,5,crease=20));e=V(x+ln,H0-.20,0);ms.append(rod(RG,[e,e+V(0,.05,0),e+V(0,.30,0)],[.028,.056,.001],0x6E7A70,B,4,crease=14))
    for y in(.52,1.08): ms.append(rod(RG,[V(-.70,y,-.035),V(.70,y,-.035)],[.028,.028],IRN2,B,4,crease=14))
    if i==1: put(s,skull0((0,1.62,-.01),1.15,0,True)+bone0((-.23,.58,-.095),(.23,1.02,-.095),.034)+bone0((.23,.58,-.135),(-.23,1.02,-.115),.034))
    if i==2: put(s,[rib([V(0,.20,0),V(0,.80,.02),V(0,1.36,.02)],[.066,.052,.046],1.2,6,2)]+[rib([V(sg*.02,1.24-.19*k,0),V(sg*.17,1.28-.19*k,-.10),V(sg*(.30-.02*k),1.14-.19*k,-.17),V(sg*(.27-.02*k),.96-.19*k,-.20)],[.030,.036,.030,.006],.9,5,2) for k in range(4) for sg in(-1,1)])
    s.mesh(ms,.6,moss=(MOSSG,.82,2.2),dist=.6);return s.save(f'bonefence{i}')
def gravebrazier():
    """чаша нежити: треножник из костей, черепа у подножия; зелёное пламя живое, его рисует игра (Bonfire)"""
    s=St();ms=[];bn=[];rng=np.random.default_rng(3210)
    for k in range(3): a=k*2.094+.5;d=V(np.cos(a),0,np.sin(a));bn+=[rib([d*.36+V(0,.90,0),d*.315+V(0,.74,0),d*.29+V(0,.44,0),d*.38+V(0,.20,0),d*.50+V(0,.05,0)],[.072,.050,.040,.046,.066],.8,7,3)]+[rib([d*.49+V(0,.055,0),d*.58+t*.05*q+V(0,.045,0),d*.66+t*.10*q+V(0,-.01,0)],[.040,.034,.004],.10,5,2) for t in(np.cross(d,V(0,1,0)),) for q in(-1,0,1)]
    ms.append(loft(RG,[ring(V(0,y,0),q,12) for y,q in((.72,.10),(.76,.26),(.90,.42),(1.02,.46),(1.04,.40),(.94,.34))],[IRN,IRN2,IRN2,0x9A8248,IRN],B,crease=26));m=rod(RG,[V(0,.93,0),V(0,.96,0)],[.35,.32],GL2,B,12);ms.append(P_(m))
    for a,q,k in((.0,.62,1.),(1.5,.66,.9),(2.7,.58,1.1),(4.2,.64,.95),(5.3,.60,1.)): bn+=skull0((np.cos(a)*q,.12*k,np.sin(a)*q),k,-np.degrees(a)-90,k>1.0,120)
    s.mesh(ms,.6,dist=.6);put(s,bn);return s.save('brazier2')
def gravebanner(i):
    """знамя некроманта: лиловое полотнище с белым черепом на шесте из костей. 0 стоит, 1 сломано"""
    s=St();ms=[];n=9;m=7;cl,hm=0x4A3468,0x2A1E40;rng=np.random.default_rng(3230)
    ms+=[rock(RG,V(.13*np.cos(k*1.57+.5),.06,.13*np.sin(k*1.57+.5)),(.12,.10,.12),STONE[k],B,k,j=.10) for k in range(4)]
    if i==0: ms+=[rod(RG,[V(0,-.05,0),V(0,2.95,0)],[.058,.044],WOOD,B,7),];put(s,bone0((-.70,2.62,.02),(.70,2.62,.02),.046));G=np.array([[(-.52+1.04*j/(m-1),2.60-1.45*r/(n-1)-(.26*abs(np.sin(j*np.pi/3+.5)) if r==n-1 else 0),.05+.055*np.sin(r*.9+j*.8)) for j in range(m)] for r in range(n)])
    else: ms+=[rod(RG,[V(0,-.05,0),V(.02,.95,.02),V(.05,1.02,.03)],[.058,.052,.02],[WOOD,WOOD2],B,7),rod(RG,[V(.10,.90,.05),V(1.15,.10,.75),V(1.60,.06,1.05)],[.052,.045,.042],WOOD,B,7)];G=np.array([[(.62+.95*j/(m-1)-.45*r/(n-1),.075+.035*np.sin(r*1.3+j*1.1)+.05*(j%2),.20+.55*j/(m-1)+.85*r/(n-1)) for j in range(m)] for r in range(n)])
    v=G.reshape(-1,3);f=[];c=[]
    for r in range(n-1):
        for j in range(m-1): a_=r*m+j;f+=[[a_,a_+m,a_+m+1],[a_,a_+m+1,a_+1]];c+=[hexc(hm if r in(0,n-2) or j in(0,m-2) else cl)*(1 if (j+r)%2 else .93)*(1 if i==0 else .78)]*2
    k_=len(v);f=np.array(f);nn=V(0,0,1) if i==0 else V(0,1,0);t=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if t@nn>0 else f[:,::-1];ms.append(M(np.vstack([v,v-nn*.02]),np.vstack([f,f[:,::-1]+k_]),np.vstack([c,np.array(c)*.8]),wrow(RG,2*k_,B),None,50))
    if i==0:
        z=.135;ms+=[sculpt(RG,[ell((0,2.02,z),(.185,.165,.045),BN,B,k=.02),ell((0,1.86,z),(.105,.070,.040),BN,B,k=.02)]+[ell((sg*.072,2.0,z+.035),(.052,.050,.035),BN,B,k=.004,sub=True) for sg in(-1,1)],.020,300)]+[P_(rock(RG,V(sg*.072,2.0,z+.012),(.026,.024,.012),GL,B,3,j=.03,sub=0)) for sg in(-1,1)]+[rod(RG,[V(sg*.34,1.44+.03*k,z),V(0,1.58+.0*k,z+.01),V(-sg*.02,1.60,z)],[.020,.024,.004],BN2,B,4) for sg in(-1,1) for k in range(1)]
        k=skull0((0,0,0),1.15,180,True)
        for q in k: q.v=q.v+V(0,3.05,0)
        put(s,k+[horn([V(sg*.10,3.10,-.02),V(sg*.25,3.16,-.04),V(sg*.33,3.30,-.03),V(sg*.29,3.47,-.01)],[.046,.040,.027,.003],(0x5E4A38,0x9A7E58,0xE6D2A6),1.,6,3) for sg in(-1,1)])
    s.mesh(ms,.55,sway=(lambda p:.35*np.clip((2.6-p[1])/1.5,0,1)*(abs(p[0])>.06) if i==0 and p[1]<2.6 else 0),dist=.7);return s.save(f'standard{4+i}')
def gravedecor():
    o=[];rng=np.random.default_rng(3270);s=St()      # сухая трава
    for k in range(16): a=k*2.4;q=.24*np.sqrt(k/16);p=V(np.cos(a)*q,0,np.sin(a)*q);d=V(np.cos(a)*.5+rng.uniform(-.2,.2),1,np.sin(a)*.5+rng.uniform(-.2,.2));s.leaf(p,d,V(np.cos(a+1.5),0,np.sin(a+1.5)),rng.uniform(.28,.50),.018,hx((0x8A8A62,0x76805A,0x9C966C)[k%3]),V(0,1,0),.6)
    o.append(s.save('drygrass'));s=St();rng=np.random.default_rng(3290);s.mesh([chip(rng,np.cos(k*2.4)*q,np.sin(k*2.4)*q,z,tuple_mix(STONE[k%4],rng.uniform(.8,1.05))) for k in range(6) for q,z in((.46*np.sqrt((k+.4)/6),rng.uniform(.06,.13)),)],.45,dist=.3);o.append(s.save('pebbles5'));return o
def graveshots():
    o=[];A=V(0,0,1)
    s=St();ms=[rod(RG,[-A*.40,A*.30],[.018,.018],BN2,B,5),rod(RG,[A*.28,A*.34,A*.56],[.020,.055,.001],0xDCE8DC,B,4,crease=14)]+[P_(rock(RG,A*.30,(.040,.040,.05),GL,B,3,j=.05,sub=0))]+[loftbox3(RG,V(np.cos(a)*.04,np.sin(a)*.04,-.34),V(.012 if k%2 else .045,.045 if k%2 else .012,.09),0x3E6A5A,B) for k,a in enumerate((0,1.57,3.14,4.71))];s.mesh(ms,.1);o.append(s.save('shot_bonearcher'))
    for n,k in(('shot_bonemage',1.15),('shot_necro',1.95)):      # летящий череп в зелёном огне
        s=St();ms=[];sk=skull0((0,0,0),k,180,True,200);ms+=sk;fl=[]
        for q in range(7): a=q*.898;d=V(np.cos(a),np.sin(a),0);fl.append(flame(RG,d*.085*k-A*.02,-A+d*.25,(.46-.05*(q%3))*k,.075*k,B,(PALE,GL,GL2),d,-.10))
        s.mesh(ms+[P_(m) for m in fl],.2);o.append(s.save(n))
    s=St();ms=skull0((0,0,0),1.75,0,True,260)      # знак проклятия: череп лицом к игроку в короне зелёного огня
    for q in range(6): a=q*1.047;d=V(np.cos(a),0,np.sin(a));ms.append(P_(flame(RG,d*.12+V(0,.10,0),V(0,1,0)+d*.45,.34-.05*(q%2),.062,B,(PALE,GL,GL2),d,-.10)))
    s.mesh(ms,.2);o.append(s.save('hexskull'))
    s=St();ms=[rock(RG,V(0,0,.05),(.10,.10,.13),0xF2FFFC,B,3,j=.08,sub=2,bev=1.)]+[flame(RG,V(np.cos(q*1.257),np.sin(q*1.257),0)*.045,-A+V(np.cos(q*1.257),np.sin(q*1.257),0)*.3,.50-.06*(q%2),.060,B,(0xF2FFFC,0x9CFFF6,0x5AB8D0),V(np.cos(q*1.257),np.sin(q*1.257),0),-.14) for q in range(5)]
    m=M.join(ms);m.em[:]=1;s.mesh(m,.1);o.append(s.save('shot_ghost'))
    s=St();ms=[]      # серп души Мары: полумесяц и шлейф
    for sg in(0,1):
        t=np.linspace(-1.25,1.25,11);pts=[V(np.sin(q)*.34,0,np.cos(q)*.34-.10) for q in t];ms.append(rod(RG,pts,[.003]+[.058*np.cos(q*1.15)**.8 if sg==0 else .030*np.cos(q*1.15)**.8 for q in t[1:-1]]+[.003],0x8CFFE0 if sg==0 else 0xF4FFFC,B,4,crease=16,sy=.45 if sg==0 else 1.25))
    ms+=[flame(RG,V(x,0,-.02+.10*(1-abs(x)*3)),-A+V(x,0,0),.42-abs(x)*.6,.050,B,(0xD8C8FF,0xA88CF0,0x6A4AC0),V(1,0,0),.08) for x in(-.20,-.07,.07,.20)]
    m=M.join(ms);m.em[:]=1;s.mesh(m,.1);o.append(s.save('shot_mara'));return o
JOBS=[(f,()) for f in(paledeer,pet_mosol,folk_savva,gravebrazier,gravedecor,graveshots)]+[(f,(i,)) for f,n in((yew,2),(gravewall,2),(bonefence,3),(gravebanner,2)) for i in range(n)]
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);J=[j for j in JOBS if not sys.argv[1:] or j[0].__name__ in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for j,q in [(j,ex.submit(j[0],*j[1])) for j in J]:
            try: print(q.result())
            except Exception as e: import traceback;print(j[0].__name__,j[1],''.join(traceback.format_exception(e))[-900:])
