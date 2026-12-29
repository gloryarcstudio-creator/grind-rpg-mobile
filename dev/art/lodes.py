"""Залежи, которые отряд разбивает по дороге: медная жила в валунах, ледяная друза, глыба обсидиана, гриб-светляк.
Кости и движения берутся из growths.py, там же остались ель и кактус. Каждая оставляет после себя env/left_*. lodes.py [имена] собирает только нужное."""
from quarry import *
import growths as G,wood,sculpt as SCP
from own import mkrig,author,EU,s_,sm,save
from sculpt import loft,ring,wrow,sheet,ramp
from facets import gem
B='Body'
def on(r,ms,b):
    """детали, сделанные для вещей, переезжают на кость зверя"""
    for m in ms: m.w=wrow(r,len(m.v),b)
    return ms
def tone(m,rng,k=.2): m.fc=np.clip(m.fc*(1+(rng.random((len(m.f),1))-.5)*k),0,1);return m

# ---------- медная жила: расколотые валуны, поперёк идёт пояс самородной меди, у подножия малахит ----------
CU=(0xF08A3C,0xFFA95A,0xE27430,0xFFC98A);MAL=(0x1E7F68,0x4FC79A,0x2A9A7C,0x8CE8C0)
def lump(rng,p,k,em=.10,b=B): return rock(RG,V(*p),(k,k*rng.uniform(.75,.95),k*rng.uniform(.8,1)),CU[int(rng.integers(4))],b,int(rng.integers(1e6)),R.random(random_state=int(rng.integers(1e6))),j=.20,sub=1 if k>.075 else 0,bev=.86,em=em)
def malachite(rng,p,n,k):
    """почки малахита: светлые и тёмные кольца, как на спиле"""
    p=V(*p);n=unit(V(*n));o=[]
    for i in range(4):
        a=i*2.3+rng.uniform(-.3,.3);x=unit(np.cross(n,V(.31,.2,.9)));y=np.cross(n,x);q=p+(x*np.cos(a)+y*np.sin(a))*k*(0 if i==0 else .92);s=k*(1 if i==0 else rng.uniform(.52,.74));t=np.radians((0,24,40,56,72,86))
        m=loft(RG,[ring(q+n*(np.sin(e)*s*.72-.02),max(np.cos(e)*s,1e-3),9,n) for e in t],[MAL[j%2+(0 if i%2 else 2)] for j in range(5)],B,crease=30);m.em[:]=.06;o.append(m)
    return o
def boulder(rng,c,h,k,seed,tilt=0):
    """валун: крупные сколы, верх светлее от пыли"""
    m=rock(RG,V(*c),h,SL[k],B,seed,R.from_euler('zx',(tilt,rng.uniform(-9,9)),degrees=True),j=.17,sub=1,bev=.70);y=(m.v[m.f].mean(1)[:,1]-c[1])/h[1];m.fc=np.clip(m.fc*(.80+.34*np.clip(y*.5+.5,0,1))[:,None]*(1-np.clip(y*1.4-.6,0,.5)[:,None])+hexc(SLT)*np.clip(y*1.4-.6,0,.5)[:,None],0,1);return m
def belt(rng,ms,c,y0,slope,n,k0,k1,a0=0.,span=6.28,wide=.07):
    """пояс меди вокруг валуна: большие куски сидят в породе, между ними мелочь"""
    o=[]
    for i in range(n):
        a=a0+span*(i+.5*rng.random())/n;y=y0+slope*np.sin(a)+rng.uniform(-wide,wide);k=rng.uniform(k0,k1)*(1.12 if i%3==0 else .82);p=G.skin(ms,(c[0],y,c[2]),(c[0]+np.cos(a),y+.12,c[2]+np.sin(a)),-k*.30);o.append(lump(rng,p,k,.22 if i%3==0 else .10))
        if i%2==0: q=G.skin(ms,(c[0],y,c[2]),(c[0]+np.cos(a+.16),y+rng.uniform(-.30,.34),c[2]+np.sin(a+.16)),-k*.12);o.append(lump(rng,q,k*rng.uniform(.34,.5),.12))
    return o
def crown(rng,p,k):
    """самородок на вершине: куб к кубу, как растёт настоящая медь"""
    p=V(*p);o=[]
    for d,s in((V(0,0,0),1.),(V(.72,.30,.14),.72),(V(-.64,.20,.30),.66),(V(.10,.74,-.06),.70),(V(.02,.10,.78),.60),(V(-.30,.52,-.52),.52),(V(.50,.72,.34),.42)):
        o.append(rock(RG,p+d*k,(k*s*.62,)*3,CU[int(rng.integers(4))],B,int(rng.integers(1e6)),R.from_euler('yx',(rng.uniform(0,90),rng.uniform(-24,24)),degrees=True),j=.08,sub=1,bev=.42,em=.16))
    return o
def copper():
    r=mkrig(dict(Body=(None,(0,0,0)),A=('Body',(0,.10,.0)),Bb=('Body',(-.36,.05,.10)),Cc=('Body',(.40,.05,.06)),Dd=('A',(.04,.86,-.02)),Ee=('Body',(.06,.05,.46))));rng=np.random.default_rng(43);o=[]
    a=[boulder(rng,(0,.40,-.06),(.50,.58,.46),1,51,6),boulder(rng,(-.16,.66,-.14),(.30,.34,.28),3,52,-14)];a+=belt(rng,a[:1],(0,0,-.06),.48,.13,13,.095,.135);o+=on(r,a,'A')
    o+=on(r,crown(rng,(.12,.98,.02),.21),'Dd')
    b=[boulder(rng,(-.56,.20,.12),(.32,.34,.30),0,53,16)];b+=belt(rng,b[:1],(-.56,0,.12),.26,.06,8,.07,.10)+malachite(rng,(-.62,.46,.20),(-.4,1,.5),.10);o+=on(r,b,'Bb')
    c=[boulder(rng,(.58,.23,.04),(.33,.38,.31),2,54,-12)];c+=belt(rng,c[:1],(.58,0,.04),.28,-.07,8,.075,.105);o+=on(r,c,'Cc')
    d=[boulder(rng,(.08,.12,.50),(.24,.21,.20),3,55,8)];d+=belt(rng,d[:1],(.08,0,.50),.15,.04,6,.06,.085)+malachite(rng,(.30,.10,.46),(.8,.8,.5),.085);o+=on(r,d,'Ee')
    e=[rock(RG,V(np.cos(q)*.84,.04,np.sin(q)*.66+.06),(z,z*.5,z*.8),SL[k%4],B,900+k,j=.2,sub=0,bev=.7) for k,(q,z) in enumerate(((.7,.12),(2.2,.13),(3.7,.12),(5.2,.13)))]+[lump(rng,(np.cos(q)*.80,.05,np.sin(q)*.66+.08),k,.2) for q,k in((1.05,.075),(1.95,.06),(2.75,.07),(.15,.055))];o+=on(r,e,B)
    m=M.join(o);save('copper',r,m,G.heap_clips(r,dict(Dd=(20,118),A=(0,50),Bb=(-100,64),Cc=(95,66),Ee=(5,40)),breathe=0.),1.3)
    q=[boulder(rng,(0,.08,-.06),(.46,.17,.42),1,56),boulder(rng,(-.52,.05,.12),(.28,.13,.26),0,57),boulder(rng,(.54,.05,.04),(.29,.14,.27),2,58)]
    return left('copper',q+belt(rng,q[:1],(0,0,-.06),.14,.02,9,.06,.10)+e+[lump(rng,(x,.10,z),k,.1) for x,z,k in((-.10,.42,.07),(.17,.44,.06),(-.40,.40,.05))])
def left(n,ms,dist=.4): s=S();s.mesh(ms,.6,dist=dist);return s.save('left_'+n)

# ---------- кристаллы ----------
def shard(rng,c,d,L,r0,cols,ems,n=5,tip='blade',flat=.8,face=.30,edge=0xFFFFFF,at=None,rs=None,glint=.55):
    """кристалл с фасками (facets.py): blade — косой скол, point — остриё, cut — обломок"""
    return gem(RG,rng,c,d,L,r0,cols,B,n,edge,face,flat,tip,ems,glint=glint,at=at,rs=rs)
def fan(rng,L,deep,**k):
    """куст кристаллов: у каждого большого два-три детёныша у подножия"""
    o={}
    for b,c,d,l,r0,kin in L:
        z=k|dict(deep[int(rng.integers(len(deep)))]);q=o.setdefault(b,[]);q.append(shard(rng,c,d,l,r0,**z))
        for i in range(kin): a=rng.uniform(0,6.28);e=V(np.cos(a),0,np.sin(a));z=k|dict(deep[int(rng.integers(len(deep)))]);q.append(shard(rng,V(*c)+e*r0*.85,V(*d)*V(1,.8,1)+e*rng.uniform(.25,.55),l*rng.uniform(.28,.48),r0*rng.uniform(.38,.55),**z))
    return o
ICE=[dict(cols=[0x1F63C4,0x3F97EA,0x74C4FF,0xA2DEFF,0xDDF6FF],edge=0xD8F5FF),dict(cols=[0x1F63C4,0x3A8BE4,0x64BAFF,0x94D6FF,0xD4F2FF],edge=0xD6F4FF),dict(cols=[0x5A3EC0,0x8A6BE8,0xAC90FF,0xC8B4FF,0xEEE6FF],edge=0xE2D6FF)]
def rime():
    r=mkrig(dict(Body=(None,(0,0,0)),A=('Body',(0,.05,-.02)),Bb=('Body',(-.18,.05,.05)),Cc=('Body',(.20,.05,.03)),Dd=('Body',(.02,.04,.22))));rng=np.random.default_rng(17);o=[]
    k=dict(ems=(.55,.40,.26,.20,.30),n=6,tip='point',flat=1.,face=.22,glint=.34)
    L=[('A',(0,-.04,-.05),(.05,1,-.08),1.72,.175,1),('A',(-.12,-.04,-.24),(-.26,1,-.36),1.18,.125,0),('A',(.17,-.04,-.22),(.26,1,-.34),1.30,.13,0),('Bb',(-.24,-.04,.05),(-.50,1,.10),1.22,.145,2),('Bb',(-.40,-.04,.20),(-.95,1,.40),.72,.10,0),
       ('Cc',(.26,-.04,.02),(.50,1,.04),1.32,.15,2),('Cc',(.44,-.04,-.10),(1.0,1,-.12),.78,.10,0),('Dd',(-.06,-.04,.30),(-.16,1,.62),.92,.12,1),('Dd',(.20,-.04,.34),(.50,1,.85),.70,.10,0)]
    for b,ms in fan(rng,L,ICE,**k).items(): o+=on(r,ms,b)
    # гранитная жеода, из которой растут кристаллы, со снегом по краю
    e=[];z=(.27,.20,.25,.18,.24,.21,.26,.19)
    for i in range(8): a=i*.785+.2;q=V(np.cos(a)*.60,.05,np.sin(a)*.54+.03);e.append(PR.boulder(tuple(q),(z[i],z[i]*.74,z[i]*.87),0x4C5A70 if i%2 else 0x5C6C84,70+i,None,13,1.18)[0]);e.append(rock(RG,q+V(0,z[i]*.42,0),(z[i]*.86,z[i]*.40,z[i]*.74),0xF1F7FD,B,90+i,j=.12,sub=1,bev=1.))
    o+=on(r,e,B);m=M.join(o);save('rime',r,m,G.heap_clips(r,dict(A=(180,74),Bb=(-85,58),Cc=(80,60),Dd=(10,52)),breathe=.0),1.7)
    s=dict(k,tip='cut',ems=(.4,.3,.2));f=[shard(rng,(x,-.03,zz),d,l,q,**(s|ICE[j]|dict(cols=ICE[j]['cols'][1:4]))) for x,zz,d,l,q,j in((0,-.05,(.05,1,-.08),.30,.17,0),(-.24,.05,(-.5,1,.1),.24,.14,1),(.26,.02,(.5,1,0),.27,.145,2),(-.04,.28,(-.16,1,.6),.20,.12,0),(.16,-.24,(.3,1,-.3),.22,.12,1),(.44,.36,(1,.14,.6),.40,.07,0),(-.42,.40,(-.7,.12,1),.34,.06,2))]
    return left('rime',e+f)
OBS=[dict(cols=[0xFF8A2E,0xC2418E,0x6A41C0,0x46308C,0x2C2158],edge=0xB9A0FF),dict(cols=[0xFF7A24,0xA83A98,0x5A3BB4,0x3C2B80,0x271E50],edge=0x9F86F6),dict(cols=[0xFF9A3A,0xD04C80,0x7848C8,0x4E3698,0x30255E],edge=0xD0BEFF)]
def glass():
    r=mkrig(dict(Body=(None,(0,0,0)),A=('Body',(0,.05,-.03)),Bb=('Body',(-.22,.05,.02)),Cc=('Body',(.24,.05,.0)),Dd=('Body',(.0,.05,.24))));rng=np.random.default_rng(29);o=[]
    k=dict(ems=(1.,.62,.26,.10,.08),n=5)
    L=[('A',(0,-.05,-.06),(-.06,1,-.10),1.72,.31,1),('A',(.14,-.05,-.28),(.35,1,-.5),1.05,.19,0),('Bb',(-.28,-.05,.0),(-.50,1,.02),1.24,.22,1),('Bb',(-.46,-.05,.20),(-1.0,1,.5),.70,.14,0),('Cc',(.30,-.05,.0),(.42,1,.06),1.40,.225,1),('Cc',(.50,-.05,-.10),(1.1,1,-.2),.74,.14,0),('Dd',(.0,-.05,.30),(-.08,1,.5),.92,.19,1),('Dd',(.28,-.05,.38),(.7,1,.9),.56,.12,0)]
    for b,ms in fan(rng,L,OBS,**k).items(): o+=on(r,ms,b)
    # остывшая корка вокруг, под ней ещё жар
    g=rod(RG,[V(0,-.02,.03),V(0,.045,.03),V(0,.05,.03)],[.74,.60,.02],[0xFF7A24,0xFFB040],B,11,em=1,crease=20);e=[g];z=(.24,.17,.22,.16,.23,.18,.21,.15,.19)
    for i in range(9): a=i*.698+.25;e.append(PR.boulder((np.cos(a)*.66,.05,np.sin(a)*.60+.03),(z[i],z[i]*.58,z[i]*.82),(0x5C5262,0x4A4250,0x6A5E6C)[i%3],130+i,turn(rng.uniform(0,180)),13,1.13)[0])
    o+=on(r,e,B);m=M.join(o);save('glass',r,m,G.heap_clips(r,dict(A=(180,70),Bb=(-90,60),Cc=(85,62),Dd=(5,50)),breathe=.0),1.65)
    s=dict(k,tip='cut',ems=(.9,.4,.1));f=[shard(rng,(x,-.03,zz),d,l,q,**(s|OBS[j]|dict(cols=OBS[j]['cols'][:4:1]))) for x,zz,d,l,q,j in((0,-.06,(-.06,1,-.1),.36,.29,0),(-.28,.0,(-.5,1,0),.28,.20,1),(.30,.0,(.4,1,0),.32,.20,2),(.0,.30,(-.1,1,.5),.24,.17,0),(.42,.40,(1,.12,.6),.42,.08,1),(-.42,.38,(-.7,.1,1),.34,.07,2))]
    return left('glass',e+f)

# ---------- гриб-светляк ----------
TE=(0x0F5F6E,0x1A8C8C,0x33BBA6,0x6FE8CC);STEM=(0xE6EFE4,0xC4D6D0,0x9FB8BA);LIT=0xA6FFE8
INK=0x15405E;RIM=0xA8FFE6
def blended(o):
    """склейка для живой модели: свечение переходит от ряда к ряду плавно, а пятна не пачкают шляпку тенью"""
    m=M.join(o);m.em=np.concatenate([getattr(q,'soft',None) if getattr(q,'soft',None) is not None else np.repeat(q.em[:,None],3,1) for q in o])
    k=np.concatenate([np.full(len(q.v),not getattr(q,'spot',False)) for q in o]);a=SCP.ao(m,.55);b=np.ones(len(a));b[k]=SCP.ao(M.join([q for q in o if not getattr(q,'spot',False)]),.55);g=np.where(k,b/np.maximum(a,.05),1.);m.cc=m.own('cc')*g[m.f][...,None];return m
def cap(r,rng,c,k,b,tiltd=(0,1,0),spots=10,n=18,drops=6):
    """шляпка: гладкий купол с волнистым краем, от чернильной макушки к светящейся кромке, снизу складками пластинки, сверху выпуклые пятна"""
    c=V(*c);t=unit(V(*tiltd));ro=R.align_vectors([t],[[0,1,0]])[0];h1,h2=rng.uniform(0,6.28,2)
    PR=[(.90,-.115),(.985,-.10),(1.04,-.035),(1.01,.055),(.93,.155),(.80,.262),(.63,.352),(.44,.425),(.24,.485),(.09,.520),(.004,.527)];PR=PR if n>12 else [PR[i] for i in(0,1,2,3,5,6,8,10)];Q=np.array([q for q,_ in PR]);Y=np.array([y for _,y in PR])
    def at(a,s_):      # точка купола: угол и место по образующей
        q=np.interp(s_,np.arange(len(Q)),Q);y=np.interp(s_,np.arange(len(Q)),Y);w=q**2;wv=1+(.030*np.sin(a*2+h1)+.016*np.sin(a*5+h2)+.010*np.sin(a*7+h1))*w;dy=(.026*np.sin(a*3+h1+1.2)+.016*np.sin(a*7+h2))*w;return c+ro.apply(np.stack([np.cos(a)*q*wv,y+dy,np.sin(a)*q*wv],-1).reshape(-1,3)).reshape(np.shape(a)+(3,))*k
    a=np.arange(n)*2*np.pi/n;G=np.array([at(a,np.full(n,float(i))) for i in range(len(Q))]);u=1-np.clip(Q/1.0,0,1);C=ramp(np.repeat(u[:,None],n,1),(0x7FF0D2,0x4FD0B4,TE[2],TE[1],0x187C84,TE[0],0x124F66,INK))
    C*=(1+.055*np.sin(a*n/2+.4)[None]*np.clip(Q*1.3-.2,0,1)[:,None])[...,None];E_=np.interp(Q,(0,.6,.9,1.02),(.04,.06,.14,.42));o=[sheet(r,G,C,b,E_,flip=True)]
    m=n*2;a2=np.arange(m)*2*np.pi/m;g=[]      # пластинки: складка вверх, складка вниз, у ножки светлее
    for i,(q,y) in enumerate(((.93,-.100),(.60,-.055),(.17,-.010))): z=np.where(np.arange(m)%2==0,-.045,.050)*(.35 if i==0 else 1);s1=(1+(.030*np.sin(a2*2+h1)+.016*np.sin(a2*5+h2)+.010*np.sin(a2*7+h1))*q*q);g.append(c+ro.apply(np.c_[np.cos(a2)*q*s1,y+z+(.026*np.sin(a2*3+h1+1.2)+.016*np.sin(a2*7+h2))*q*q,np.sin(a2)*q*s1])*k)
    cg=np.array([np.where((np.arange(m)%2==0)[:,None],hexc(LIT),hexc(0x2F9C90))*f_ for f_ in(.86,1.,1.06)]);o.append(sheet(r,g,cg,b,(.55,.75,.95),flip=False))
    for i in range(spots):       # пятна: у макушки крупные, к краю мелкие; лежат на куполе и чуть выпуклые
        q=np.sqrt((i+.35)/spots)*.90;e=i*2.39996+.4+rng.uniform(-.2,.2);j=np.interp(-q,-Q[2:],np.arange(2,len(Q)));z=(.165-.085*q)*rng.uniform(.80,1.20);p=at(np.array(e),j);d=at(np.array(e+.02),j)-p;v_=at(np.array(e),j+.1)-p;x=d/np.linalg.norm(d);y=v_-x*(v_@x);y/=np.linalg.norm(y);nn=np.cross(y,x);nn=nn if nn@ro.apply(V(np.cos(e)*q,.8,np.sin(e)*q))>0 else -nn
        N=9 if n>12 else 6;w=np.arange(N)*2*np.pi/N+e;rr=1+.12*np.sin(w*2+i)+.07*np.sin(w*3+i*2);rad=lambda f_,h_:np.array([p+(x*np.cos(t_)*1.0+y*np.sin(t_)*(1-.25*q))*z*k*f_*R_+nn*h_*k for t_,R_ in zip(w,rr)])
        cc=[np.tile(hexc(h_),(N,1)) for h_ in(0x5CCFB6,0xD9FFF0,0xF6FFF8)];o.append(sheet(r,[rad(1.,-.012-.05*z),rad(.80,.026),rad(.02,.040)],cc,b,(.35,.6,.75),flip=False));q_=o[-1];f0=q_.f[2*N//2];nz=np.cross(q_.v[f0[1]]-q_.v[f0[0]],q_.v[f0[2]]-q_.v[f0[0]])
        q_.spot=True
        if nz@nn<0: q_.f=q_.f[:,::-1];q_.cc=q_.cc[:,::-1];q_.nn=-q_.nn[:,::-1];q_.soft=q_.soft[:,::-1]
    for i in range(drops): e=i*2*np.pi/drops+.3;p=at(np.array(e),1.)*1.;l=k*rng.uniform(.10,.24);w=np.arange(6)*2*np.pi/6;T=[(0,.006),(.80,.005),(.90,.020),(1.,.030),(1.08,.022),(1.13,.002)];o.append(sheet(r,[p+np.c_[np.cos(w)*z*k,np.full(6,-l*y-(k*.03 if y>.85 else 0)*(y-.85)*6),np.sin(w)*z*k] for y,z in T],[np.tile(hexc(LIT if y<.85 else 0xE8FFF6),(6,1)) for y,_ in T],b,.95,flip=False))
    return o
def vine(r,P,rs,cols,b,n=9,sub=2,rib=.0,em=0.,ph=0.):
    """ножка или корень: гладкая трубка по точкам, rib — продольные складки"""
    X=wood.smooth(P,sub);K=len(X);u=np.linspace(0,1,K);q=np.interp(np.linspace(0,len(P)-1,K),np.arange(len(P)),rs);T,U,W=wood.frames(X);a=np.arange(n)*2*np.pi/n;f=1+rib*np.cos(a*n/2+ph);G=np.array([X[i]+(np.cos(a)[:,None]*U[i]+np.sin(a)[:,None]*W[i])*(q[i]*f)[:,None] for i in range(K)]);C=np.repeat(ramp(u,cols)[:,None],n,1)*(1+rib*1.6*np.cos(a*n/2+ph))[None,:,None];m=sheet(r,G,C,b,np.interp(u,np.linspace(0,1,np.size(em)),np.atleast_1d(em)))
    if (m.nn[0,0]@(m.v[m.f[0,0]]-X[0]))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1];m.soft=m.soft[:,::-1]
    return m
LEG=(0x7A8C94,0xC2D2CA,0xF0F4E6,0xEAF6EA,0xC4FFEA)
def stalk(r,pts,rs,b,n=10): return vine(r,pts,rs,LEG,b,n,2,.045,(0,0,.05,.30))
def tiny(r,x,z,h,k,b):
    """гриб с ноготь у корней"""
    a=np.arange(8)*2*np.pi/8;pr=((.55,-.02),(1.,-.04),(.98,.22),(.62,.58),(.05,.74));G=[np.c_[x+np.cos(a)*q*k,np.full(8,h+y*k),z+np.sin(a)*q*k] for q,y in pr];return [vine(r,[V(x,-.03,z),V(x*1.01,h*.5,z),V(x,h,z)],[.026,.018,.018],(LEG[1],LEG[2]),b,5,1),sheet(r,G,np.array([np.tile(hexc(q),(8,1)) for q in(LIT,RIM,TE[3],TE[2],TE[1])]),b,(.8,.6,.4,.2,.12),flip=True)]
def shroom():
    r=mkrig(dict(Body=(None,(0,0,0)),Trunk=('Body',(0,.12,0)),Cap=('Trunk',(.02,1.12,0)),S1=('Body',(.46,.02,.16)),S2=('Body',(-.44,.02,.20))));rng=np.random.default_rng(2);o=[]
    root=[vine(r,[V(0,-.05,0),V(0,.08,0),V(0,.20,0)],[.29,.25,.195],(LEG[0],LEG[1]),B,12,2,.05)]+[vine(r,[V(np.cos(a)*.08,.15,np.sin(a)*.08),V(np.cos(a)*.24,.07,np.sin(a)*.24),V(np.cos(a+.2)*.36,.01,np.sin(a+.2)*.36),V(np.cos(a+.1)*.48,-.05,np.sin(a+.1)*.48)],[.11,.075,.045,.012],(LEG[1],0x8CA0A2,LEG[0]),B,6,2) for a in(.2,1.5,2.7,3.9,5.2)]
    o+=root;o.append(stalk(r,[V(0,.12,0),V(-.05,.45,.01),V(-.02,.80,.0),V(.02,1.20,0)],[.215,.160,.135,.175],'Trunk',12))
    # юбочка: мягкие складки и рваный край
    a=np.arange(16)*2*np.pi/16;e=np.where(np.arange(16)%2==0,-1,1);sk=[np.c_[np.cos(a)*q*(1+w*e),y+z*e+.03*np.sin(a*3)*(q>.2),np.sin(a)*q*(1+w*e)] for q,y,z,w in((.135,.90,0,0),(.205,.875,.004,.02),(.275,.80,.012,.05),(.315,.700,.030,.07))];cs=[np.tile(hexc(q),(16,1))*(1+.07*e)[:,None] for q in(0xE4ECE0,0xF2F6EA,0xDCEBE0,0xA8E8D4)];G=sheet(r,sk,cs,'Trunk',(0,0,.08,.35));up=G.nn[0,0][1]>0;o+=[G if up else sheet(r,sk,cs,'Trunk',(0,0,.08,.35),flip=True),sheet(r,np.array(sk)-V(0,.006,0),np.array(cs)*.62,'Trunk',(0,0,.08,.3),flip=up)]
    o+=cap(r,rng,(.02,1.12,0),.72,'Cap',(.08,1,.12),13,24,5)
    for b,x,z,h,k,t in(('S1',.46,.16,.48,.29,(.25,1,.15)),('S2',-.44,.20,.36,.23,(-.3,1,.2))): o.append(stalk(r,[V(x,-.04,z),V(x*1.05,h*.5,z),V(x*1.02,h+.01,z)],[.080,.056,.058],b,8));o+=cap(r,rng,(x*1.02,h-.01,z),k,b,t,6,12,2)
    # мелочь у корней
    kids=[]
    for x,z,h,k in((.20,.42,.17,.085),(.33,.44,.11,.065),(-.16,.46,.13,.075),(-.30,-.34,.16,.08),(.34,-.30,.12,.07)): kids+=tiny(r,x,z,h,k,B)
    o+=kids;m=blended(o)
    def I(u): return (0,0,0),dict(Trunk=EU(.9*s_(u),0,1.2*s_(u+.25)),Cap=EU(2.6*s_(u+.2),0,2.2*s_(2*u)),S1=EU(3*s_(u+.4),0,2*s_(u)),S2=EU(-3*s_(u+.1),0,2.4*s_(u+.6)))
    def Hh(u): k=np.exp(-u*4.2)*np.sin(u*2*np.pi*3);return (0,0,0),dict(Trunk=EU(5*k),Cap=EU(-13*k,0,7*k),S1=EU(-8*k,0,8*k),S2=EU(8*k,0,-8*k))
    def D(u):
        t=min(1,u/.66);v=max(0,(u-.66)/.34);a=86*t**2.3-8*np.sin(np.pi*min(1,v*1.6));return (0,0,0),dict(Trunk=EU(a),Cap=EU(-22*np.sin(np.pi*t)+34*sm(u,.5,.85)),S1=EU(20*sm(u,.2,.6),0,-72*sm(u,.35,.85)),S2=EU(20*sm(u,.2,.6),0,74*sm(u,.42,.9)))
    save('shroom',r,m,dict(Idle=author(r,3.6,I,True),Hit=author(r,.55,Hh),Death=author(r,1.25,D)),1.5)
    f=on(RG,root+kids,B);a=np.arange(12)*2*np.pi/12;rg=lambda q,y:np.c_[np.cos(a)*q,y+.012*np.sin(a*3+1),np.sin(a)*q]
    top=sheet(RG,[rg(.205,.185),rg(.200,.215),rg(.150,.228),rg(.105,.222),rg(.004,.216)],np.array([np.tile(hexc(q),(12,1)) for q in(LEG[1],0xEAF4E8,0xCFEFE0,LIT,0xE8FFF6)]),B,(0,.05,.2,.6,.8),flip=True)
    return left('shroom',f+[top]+[vine(RG,[V(x,-.03,z),V(x,.03,z),V(x,.07,z)],[.080,.066,.058],(LEG[0],LEG[2]),B,8,1) for x,z in((.46,.16),(-.44,.20))]+[sheet(RG,[np.c_[x+np.cos(a)*q,np.full(12,y),z+np.sin(a)*q] for q,y in((.058,.068),(.040,.078),(.003,.074))],np.array([np.tile(hexc(q),(12,1)) for q in(0xEAF4E8,LIT,LIT)]),B,(.1,.5,.7),flip=True) for x,z in((.46,.16),(-.44,.20))])
ALL=['copper','rime','glass','shroom']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(globals()[n]) for n in (sys.argv[1:] or ALL)]: print(str(q.result())[:80])
