"""Йети, отлитый по формулам: синяя морда с тяжёлыми бровями, челюсть с клыками и ледяной бородой, витые рога, лапы с когтями, лёд на загривке.
Чертёж морды начинается в середине головы (y вверх, z вперёд), лапы в своей кости; шерсть прядями по гибкому телу. Зовёт его monsters.py."""
from cultists import *
from cultists import _run,un
import settlers as ST,colossi as CO
from fauna import lock3
from fur import pelt,COOL,EVEN
SKINS=lambda s=0.:hidemat(0x5E68C0,0x2C3074,0x96A4EA,0x7A5CC0,(((.068,.028,.200),.052,.80,0x1C1E4C),((0,-.090,.220),.075,.40,0x8C9AE8),((.104,-.030,.150),.050,.35,0x8A6AD0)),0.,s)
FANG=Mat(lambda p:mix(rgb(0xD8CFA8),rgb(0xFFFDF0),sm(.2,.8,fbm(p[0]*20,p[1]*20,p[2]*20,2))[:,None]),shine=.65)
ICE=lambda:(CO.frostmats({})['ice'],CO.frostmats({})['pale'])
def frosthair(a=0xA89EE6,b=0xE6E2FC,c=0xFFFFFF,C=(0,0,.06),r0=.12,r1=.30):
    """иней: у корня лиловое, к концам белое, переход плавный по расстоянию от C"""
    def col(p): q=np.clip((np.sqrt((p[0]*K-C[0])**2+(p[1]*K-C[1])**2+(p[2]*K-C[2])**2)-r0)/(r1-r0),0,1);return mix(mix(rgb(a),rgb(b),sm(.05,.45,q)[:,None]),rgb(c),sm(.45,.95,q)[:,None])
    return Mat(col,shine=.38,edge=.55,rise=lambda p:.016*(strands(p,17.)-.5))
def lips(i): return -.094+1.5*i.x**2
@thing('yetiface',(-.265,-.125,-.10),(.265,.265,.335),8200,cell=.0128,relief=())
def yetiface(m):
    """обезьянья морда: надбровья козырьком, плоский нос, складки на переносье, щёки, верхние клыки, белые брови и бакенбарды"""
    m.update(sk=SKINS(),no=Mat(cloudy(0x2A2C5C,0x12142E,8.),shine=.75,edge=.5),tooth=FANG,ro=Mat(0x6A2440,shine=.6),br=frosthair(0xC8C2F4,0xF2F0FF,0xFFFFFF,(0,.05,.20),.05,.16),mn=frosthair(0x7A6CD4,0xB6ACF4,0xF6F4FF,(0,.02,.05),.16,.31));g=np.random.default_rng(4);MN=[]
    for sg in(1,):
        for k,t in enumerate(np.linspace(-2.05,1.10,11)): u=np.array([np.cos(t),np.sin(t),0]);b=np.array([.040,.030,.060])+u*[.132,.150,0]+[0,0,-.018*(k%2)];l=(.120+.030*(k%2))*g.uniform(.9,1.1);d=un(u*[1.,.75,0]+[.10,-.30,.10]);MN.append(([tuple(b-u*.02),tuple(b+d*l*.40+[0,0,.022]),tuple(b+d*l*.80+[0,-.012,.014]),tuple(b+d*l*1.05+[.0,-.030,-.004])],[.030,.034,.020,.002]))
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=blend(i.egg((0,.040,.050),(.158,.158,.150)),i.egg((0,-.076,.152),(.122,.060,.092)),.05);d=blend(d,i.egg((.104,-.030,.128),(.052,.046,.052),True),.04)
        d=blend(d,i.horn([(0,.064,.200),(.058,.072,.216),(.122,.098,.174),(.170,.112,.090)],[.024,.038,.032,.012],12,True),.02);d=blend(d,i.horn([(0,.060,.196),(0,.020,.212),(0,-.004,.218)],[.018,.022,.026],8),.02)
        for yy in(.034,.020,.006): d=d+.0055/K*np.exp(-((y-yy+.45*x)/.0050)**2)*sm(.050,.030,x)*sm(.14,.17,z)
        d=cut(d,i.egg((.0680,.030,.206),(.0400,.0250,.0380),True),.012);d=blend(d,i.horn([(.034,.000,.206),(.070,-.008,.200),(.108,.006,.160)],[.004,.0100,.004],8,True),.008)
        d=np.maximum(d,np.where(z>.05,(lips(i)-y)/K,-1.));d=np.maximum(d,(-.105-y)/K)
        no=blend(i.egg((0,-.014,.236),(.024,.020,.018)),i.egg((.0230,-.018,.226),(.0230,.0185,.0200),True),.014);no=cut(no,i.egg((.0190,-.024,.244),(.0085,.0065,.0100),True),.004)
        te=low(i.horn([(.062,-.080,.206),(.066,-.118,.214),(.062,-.158,.206)],[.0165,.0135,.0012],8,True),*[i.horn([(a,-.084,q),(a,-.084-l,q+.002)],[w,.0030],4,True) for a,q,l,w in((.014,.232,.026,.0120),(.038,.224,.030,.0120),(.088,.180,.034,.0130))]);ro=np.maximum(i.egg((0,-.094,.120),(.104,.012,.105)),(lips(i)+.002-y)/K)
        B=[]
        for a_,yy,zz,l in((.014,.074,.228,.070),(.040,.080,.236,.098),(.068,.088,.230,.112),(.098,.098,.208,.104),(.126,.106,.176,.090)): B.append(([(a_,yy-.012,zz-.004),(a_+l*.26,yy+l*.32,zz+.004),(a_+l*.62,yy+l*.72,zz-.018),(a_+l*.92,yy+l*.98,zz-.052)],[.0150,.0190,.0130,.0012]))
        return [(d,'sk'),(no,'no'),(te,'tooth'),(ro,'ro'),]
    return s
@thing('yetijaw',(-.17,-.43,-.03),(.17,.04,.335),5600,cell=.0122,relief=())
def yetijaw(m):
    ic,pa=ICE();m.update(sk=SKINS(2.),tooth=FANG,lip=Mat(0x24265A,shine=.6),to=Mat(cloudy(0xC85A78,0x8A3050,9.),shine=.7),mn=frosthair(0x9A8EE4,0xDCD8FB,0xFFFFFF,(0,-.10,.13),.04,.24),ice=ic,pale=pa);g=np.random.default_rng(6);A=[];C=[]
    for lay_,(n,yy,zz,l,wd) in enumerate(((7,-.128,.110,.170,.112),(6,-.146,.160,.200,.090),(4,-.152,.200,.170,.052))):
        for k in range(n): x=((k+.5)/n-.5)*2;b=np.array([x*wd,yy+.040*x*x,zz-.050*x*x]);L_=l*(1-.30*abs(x))*g.uniform(.88,1.1);wv=.014*(1 if k%2 else -1);A.append(([tuple(b),tuple(b+[x*.022+wv,-L_*.45,.034]),tuple(b+[x*.018-wv,-L_*.80,.030]),tuple(b+[x*.004,-L_,.020])],[.024,.030,.018,.002]))
    for x,l,w,zz in((0,.215,.0215,.246),(.046,.165,.0180,.234),(-.048,.180,.0185,.234),(.090,.120,.0150,.196),(-.088,.130,.0150,.196)): C.append(((x,-.128,zz),(x*1.12,-.128-l,zz+.026),w))
    def s(i):
        x=abs(i.x);y,z=i.y,i.z;d=blend(i.egg((0,-.128,.110),(.118,.050,.112)),i.egg((0,-.140,.186),(.070,.036,.048)),.04);d=np.maximum(d,(y-lips(i)+.006)/K);d=cut(d,i.egg((0,-.098,.120),(.084,.020,.088)));lp=i.horn([(0,-.106,.230),(.044,-.104,.220),(.086,-.092,.180),(.112,-.076,.120)],[.0080,.0095,.0085,.0040],12,True)
        te=low(i.horn([(.078,-.100,.196),(.090,-.062,.214),(.088,-.018,.210)],[.0180,.0145,.0012],8,True),*[i.horn([(a,-.106,q),(a,-.106+l,q+.004)],[w,.0030],4,True) for a,q,l,w in((.016,.222,.024,.0115),(.044,.214,.028,.0115))]);to=blend(i.egg((0,-.112,.120),(.046,.012,.080)),i.egg((0,-.108,.178),(.032,.010,.026)),.01)
        return [(d,'sk'),(lp,'lip'),(te,'tooth'),(to,'to'),(low(*[i.crystal(a,b,r,5,.55,k*1.3,.15) for k,(a,b,r) in enumerate(C[::2])]),'ice'),(low(*[i.crystal(a,b,r,5,.55,k*1.7,.15) for k,(a,b,r) in enumerate(C[1::2])]),'pale')]
    return s
@thing('yetihorns',(-.50,.02,-.16),(.50,.62,.16),5600,cell=.0150)
def yetihorns(m):
    """рога: рёбра кольцами, от тёмного корня к ледяному концу, у корня снег, на одном скол"""
    P=[(.120,.110,-.010),(.215,.130,-.020),(.300,.180,.000),(.350,.280,.030),(.345,.390,.040),(.300,.500,.020)];ic,pa=ICE();q=lambda p:np.clip((np.hypot(abs(p[0])*K-.12,p[1]*K-.11)-.04)/.38,0,1)
    m.update(ho=Mat(lambda p:mix(mix(rgb(0x2A2C54),rgb(0x6A78B8),sm(.10,.50,q(p))[:,None]),rgb(0xD6F2FF),sm(.50,.86,q(p))[:,None]),shine=.6,edge=.8),sn=Mat(cloudy(0xFFFFFF,0xC8DCF8,9.),shine=.3,edge=.5,rise=lambda p:.022*fbm(p[0]*12,p[1]*12,p[2]*12,3)),ice=ic,pale=pa)
    Q=smooth3(P,40);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    def s(i):
        d=i.horn(P,[.062,.066,.056,.044,.030,.002],26,True);x=abs(i.x);D=np.stack([(x-c[0])**2+(i.y-c[1])**2+(i.z-c[2])**2 for c in Q]);u=S[D.argmin(0)]/S[-1];rb=np.sin(u*S[-1]*2*np.pi/.040);d=d-.0055/K*np.maximum(rb,-.4)*sm(.02,.10,u)*sm(.86,.62,u);d=np.where(i.x<0,np.maximum(d,-(i.egg((-.262,.500,.020),(.045,.045,.05)))),d)
        sn=blend(i.egg((.128,.118,-.010),(.062,.052,.066),True),i.egg((.190,.166,-.022),(.052,.022,.040),True),.03);sn=blend(sn,i.egg((.262,.206,-.012),(.044,.016,.030),True),.02);IC=low(i.crystal((.215,.108,-.02),(.226,.022,-.018),.0165,5,.55,.3,.15,two=True),i.crystal((.258,.124,-.01),(.272,.058,-.006),.0130,5,.55,1.1,.15,two=True))
        return [(d,'ho'),(sn,'sn'),(IC,'ice')]
    return s
def smooth3(P,n):
    P=np.array(P,float);t=np.linspace(0,len(P)-1,n);k=np.minimum(t.astype(int),len(P)-2);f=(t-k)[:,None];g=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);a,b,c,d=g[k],g[k+1],g[k+2],g[k+3];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
@thing('yetihand',(-.03,-.20,-.17),(.50,.12,.20),3600,cell=.0142)
def yetihand(m):
    """лапа: ладонь, четыре пальца с фалангами, большой палец, ледяные когти, шерсть с запястья"""
    ic,pa=ICE();m.update(sk=SKINS(5.),cl=ic,mn=frosthair(0x6A5CC4,0x9A8EE8,0xE4E0FF,(-.02,0,0),.06,.18));FI=[((.170,.004,-.088),(.265,-.004,-.108),(.340,-.040,-.112)),((.185,.012,-.030),(.290,.004,-.036),(.368,-.038,-.038)),((.182,.010,.030),(.284,.002,.036),(.360,-.040,.040)),((.165,.000,.084),(.255,-.010,.104),(.325,-.050,.110)),((.085,-.030,.105),(.150,-.050,.160),(.205,-.085,.172))]
    def s(i):
        d=blend(i.egg((.105,-.006,.0),(.112,.058,.108)),i.egg((.040,.0,.0),(.075,.070,.082)),.04);C=[];N_=[]
        for a,b,c in FI:
            f=blend(i.rod(a,b,.040,.036),i.rod(b,c,.035,.030),.018);f=blend(f,i.egg(b,(.0395,.0380,.0395)),.01);d=blend(d,f,.022);e=un(np.array(c)-np.array(b));c=np.array(c);C.append(i.horn([tuple(c-e*.008+[0,.008,0]),tuple(c+e*.050+[0,.002,0]),tuple(c+e*.088+[0,-.028,0])],[.0265,.0190,.0016],7))
        for a,b,c in FI[:4]: d=blend(d,i.egg((a[0]+.02,a[1]+.030,a[2]),(.030,.020,.028)),.016)
        R=[]
        for k in range(9): t=k*2*np.pi/9;u=np.array([0,np.cos(t),np.sin(t)]);b=np.array([.0,0,0])+u*[0,.070,.080];R.append(([tuple(b),tuple(b+[.055,0,0]+u*.022),tuple(b+[.115+.02*(k%2),0,0]+u*.008)],[.034,.030,.002]))
        return [(d,'sk'),(low(*C),'cl'),(lockset(i,R),'mn')]
    return s
@thing('yetifoot',(-.19,-.13,-.18),(.19,.20,.44),3000,cell=.0148)
def yetifoot(m):
    ic,pa=ICE();m.update(sk=SKINS(7.),cl=ic,mn=frosthair(0x4E40A4,0x5A4CB4,0x6455BC,(0,.16,0),.08,.24))
    def s(i):
        d=blend(i.egg((0,-.030,.060),(.128,.075,.170)),i.egg((0,.030,-.02),(.105,.110,.105)),.05);C=[]
        for x,z,r in((-.096,.185,.042),(-.034,.220,.046),(.034,.220,.046),(.096,.185,.042)): d=blend(d,i.rod((x*.7,-.030,z-.09),(x,-.055,z),r*1.02,r),.02);C.append(i.horn([(x,-.045,z+.022),(x*1.03,-.052,z+.082),(x*1.05,-.092,z+.118)],[.0290,.0200,.0016],7))
        R=[]
        for k in range(11): t=k*2*np.pi/11;u=np.array([np.sin(t),0,np.cos(t)]);b=np.array([0,.150,-.015])+u*[.110,0,.110];R.append(([tuple(b),tuple(b+[0,-.060,0]+u*.022),tuple(b+[0,-.120-.02*(k%2),0]+u*.018)],[.038,.034,.002]))
        d=np.maximum(d,(-.108-i.y)/K);return [(d,'sk'),(low(*C),'cl'),(lockset(i,R),'mn')]
    return s
@thing('frostspine',(-.34,-.34,-.48),(.34,.58,.22),5200,cell=.0170)
def frostspine(m):
    """лёд на загривке: друза веером, у корня наст"""
    ic,pa=ICE();m.update(ice=ic,pale=pa,sn=Mat(cloudy(0xFFFFFF,0xC2DCF8,9.),shine=.35,edge=.5,rise=lambda p:.024*fbm(p[0]*11,p[1]*11,p[2]*11,3)));L=((0,.10,-.03,.40,.062,0,.9,-.55),(.105,.08,-.04,.29,.050,.55,.8,-.5),(-.115,.08,-.03,.32,.052,-.6,.8,-.45),(.035,-.05,-.10,.29,.048,.25,.55,-.95),(-.095,-.09,-.10,.23,.042,-.45,.5,-.9),(.125,-.10,-.09,.21,.040,.6,.4,-.9),(-.01,-.20,-.11,.20,.038,-.05,.25,-1.),(.195,.04,.0,.19,.036,.95,.7,-.3),(-.205,.03,.0,.21,.038,-1.,.7,-.3))
    def s(i):
        A=[[],[]];S=[]
        for k,(x,y,z,l,r,a,b,c) in enumerate(L): o=np.array([x,y,z]);d=un([a,b,c]);A[k%2].append(i.crystal(tuple(o-d*.05),tuple(o+d*l),r,6,.42,k*1.3,.20));S.append(i.egg(tuple(o+d*.015),(r*1.55,r*1.1,r*1.45)))
        sn=S[0]
        for q in S[1:]: sn=blend(sn,q,.05)
        return [(low(*A[0]),'ice'),(low(*A[1]),'pale'),(sn,'sn')]
    return s
@thing('frostpad',(-.20,-.14,-.22),(.36,.46,.22),2600,cell=.0160)
def frostpad(m):
    ic,pa=ICE();m.update(ice=ic,pale=pa,sn=Mat(cloudy(0xFFFFFF,0xC2DCF8,9.),shine=.35,edge=.5,rise=lambda p:.024*fbm(p[0]*11,p[1]*11,p[2]*11,3)));L=((.0,.02,-.01,.30,.052,.35,1.,-.05),(.075,.0,.065,.21,.042,.7,.8,.35),(.080,-.01,-.085,.22,.042,.75,.75,-.45),(-.060,.02,.075,.17,.036,-.1,1.,.4),(-.055,.02,-.080,.18,.036,-.05,1.,-.45),(.140,-.05,-.01,.19,.038,1.2,.45,-.05))
    def s(i):
        A=[[],[]];sn=None
        for k,(x,y,z,l,r,a,b,c) in enumerate(L): o=np.array([x,y,z]);d=un([a,b,c]);A[k%2].append(i.crystal(tuple(o-d*.05),tuple(o+d*l),r,6,.42,k*1.7,.20));e=i.egg(tuple(o+d*.01),(r*1.5,r*1.0,r*1.5));sn=e if sn is None else blend(sn,e,.05)
        return [(low(*A[0]),'ice'),(low(*A[1]),'pale'),(sn,'sn')]
    return s
@thing('yetiruff',(-.50,-.36,-.10),(.50,.20,.46),6800,cell=.0170)
def yetiruff(m):
    """воротник: пряди от шеи по груди и плечам, у корня лиловые, концы в инее"""
    m.update(mn=frosthair(0x6E60CC,0xB2A8F2,0xFFFFFF,(0,.06,.05),.22,.52));g=np.random.default_rng(9);L=[]
    for lay_,(n,rr,yy,l,w,am) in enumerate(((10,.205,.080,.230,.044,1.45),(9,.180,.115,.215,.044,1.30),(6,.150,.140,.185,.040,.95))):
        for k in range(n): a=((k+.5)/n-.5)*2*am;u=np.array([np.sin(a)*1.12,0,np.cos(a)]);b=u*rr+[0,yy-.01*np.cos(a),0];d=un(u*.75+[0,-1.05+.35*abs(np.sin(a)),0]);l_=l*g.uniform(.88,1.12);sd=np.array([np.cos(a),0,-np.sin(a)])*g.uniform(-.02,.02);L.append(([tuple(b),tuple(b+d*l_*.38+u*.040+sd),tuple(b+d*l_*.75+u*.034-sd),tuple(b+d*l_*1.05+u*.004)],[w*.8,w,w*.66,.003]))
    return lambda i:[(lockset(i,L),'mn')]
def coat(r,b,h,fl):
    """шерсть: спина тёмно-лиловая, плечи и загривок в инее, брюхо белое, лапы темнеют книзу"""
    A,B,C,W=[rgb(c).astype(float) for c in(0x8E78E0,0x4A369A,0xC0B2F6,0xF4F7FF)];g=lambda q,s:.5+.5*np.sin(q@np.array([31.,17.,23.])*s)
    def paint(q,b_,u,_):
        if b_=='Torso' and q[2]>.10 and abs(q[0])<.20: return W*(.90+.10*g(q,1.7))
        v=g(q,1.);c=A*(1-v)+(A*.55+C*.45)*v;back=np.clip(.60-u[2]*.60,0,1)*(1-.8*np.clip((q[1]-1.30)/.25,0,1));limb=.85*np.clip((1.10-q[1])/.75,0,1) if 'Leg' in b_ else(.45 if 'Lower' in b_ else 0.);t=min(.90,max(back,limb));c=c*(1-t)+B*t
        f=np.clip((u[1]-.25)/.6,0,1)*(1. if b_ in('Head','Chest') or 'Shoulder' in b_ else .35);return c*(1-.72*f)+W*.72*f
    from sculpt import M
    import quads;quads.silky(1.12)          # версия 406: гладкая шуба с длинными прядями, как у зверей версии 405
    # у таза кость Body, а на ней pelt не растит: на время роста отдаём её вес пояснице, потом каждая прядь берёт вес кожи под собой
    N=r.names;bi,ti=N.index('Body'),N.index('Torso');q=M(b.v,b.f,b.fc,b.w.copy(),b.em,60);q.w[:,ti]+=q.w[:,bi];q.w[:,bi]=0;nb=len(N);q.w=np.hstack([q.w,b.w*1e-4])          # настоящий вес едет в хвосте строки: раздутая шкура вернёт его телу
    y=lambda a:r.pos[N.index(a)][1]
    def hem(b_,p,u,front):      # настоящие клоки: плечи, локти, запястья, подол груди и живота, щиколотки; остальное нарисовано
        if b_=='Head': return u[2]<.35
        if 'Shoulder' in b_ or 'UpperArm' in b_: return abs(u[0])>.45 or u[1]<-.1
        if 'LowerArm' in b_: return abs(u[0])>.72 or p[1]<y('Wrist'+b_[-2:])+.24
        if 'LowerLeg' in b_: return p[1]<y('Foot'+b_[-2:])+.34 or abs(u[0])>.86
        if 'UpperLeg' in b_: return abs(u[0])>.80 or p[1]<y('LowerLeg'+b_[-2:])+.20
        if b_=='Chest': return p[1]<y('Chest')+.10 or p[1]>y('Chest')+.22
        return u[1]<.05 and p[1]<y('Body')+.16
    f=pelt(r,q,.285,.30,.17,.50,COOL,calm=0.,piece=lock3,skip=('Foot','Wrist'),short={'Head':.62,'LowerArm':1.0,'LowerLeg':.80},long={'Shoulder':1.18,'Chest':1.12},ok=lambda q,b_,u:not(b_=='Head' and q[2]>h[2]+.04 and q[1]<h[1]+.12),flow=fl,under=.60,k=(.44,.98,1.30),stray=.12,n=15000,paint=paint,hem=hem)
    print('прядей',len(f.v)//32,'тело',len(q.f));
    if q.w.shape[1]>nb: b.v,b.f,b.fc,b.em,b.cr,b.nn,b.cc=q.v,q.f,q.fc,q.em,q.cr,q.nn,q.cc;b.w=q.w[:,nb:]*1e4;b.w/=np.maximum(b.w.sum(1,keepdims=True),1e-9)
    n=32;A=f.v.reshape(-1,n,3)[:,[0,1]].mean(1);from scipy.spatial import cKDTree;f.w=np.repeat(b.w[cKDTree(b.v).query(A)[1]],n,0);return f
def mane(r,h,P):
    """грива, борода, воротник и брови мягкими острыми клоками (версия 378): у корня лиловые, концы в инее. Раньше это были литые дольки"""
    from fur import fleece,COOL,unit;import plumage as PL;g=np.random.default_rng(5);T=lambda c:rgb(c).astype(float);V_,L_,W_=T(0x7C6CD8),T(0xB4A8F4),T(0xF4F4FF);Q=dict(Head=[],Maw=[],Chest=[])
    import mane as MN
    def add(bone,p,n,d,l,w,c,lift=.16,tip=.55,k=(.74,.98,1.20)):          # версия 406: прядь mane.lock вместо мягкого клока: корень лиловый, конец в инее
        c=c*g.uniform(.95,1.05);root=c*np.array([.62,.60,.80]);end=np.clip(c*.35+W_*.68,0,1);l=l*g.uniform(.95,1.18)
        for j in range(2): e=g.normal(size=3)*(0. if j==0 else .16);q=np.array(p,float)+(0 if j==0 else 1)*g.normal(size=3)*l*.06;Q[bone].append(MN.lock(q,unit(np.array(n,float)),unit(np.array(d,float)+g.normal(size=3)*.07+e),l*(1. if j==0 else g.uniform(.72,.9)),l*w*(.58 if j==0 else .46),lift*1.1,.10,lambda t:np.clip(root*(1-min(1,t/.35))+c*min(1,t/.35) if t<.35 else c+(end-c)*((t-.35)/.65),0,1),g,2 if j==0 else 1,.40))
    for s in(-1,1):
        for j,(rx,ry,z,l,n,c,bk) in enumerate(((.178,.196,-.055,.270,10,V_,-.62),(.166,.184,-.010,.235,11,V_*.45+L_*.55,-.46),(.154,.170,.040,.190,11,L_,-.30),(.146,.160,.086,.140,10,L_*.35+W_*.65,-.16))):          # грива вокруг лица, сзади длиннее и темнее
            for i in range(n):
                t=-1.95+3.05*(i+.5*(j%2))/n+g.normal()*.03;u=np.array([np.cos(t),np.sin(t),0]);low_=np.clip(-u[1],0,1)
                add('Head',h+np.array([s*(.022+u[0]*rx),.034+u[1]*ry,z+.02*low_])*1.10,[s*u[0]*.55,u[1]*.5,.75],[s*(u[0]+.10),u[1]*.72-.32,bk],l*(1+.25*low_),.40,c,.20)
        for i in range(8):          # брови вразлёт
            u=i/7;add('Head',h+np.array([s*(.010+.122*u),.076+.028*u+.006*np.sin(np.pi*u),.236-.055*u*u])*1.10,[s*.25*u,.55,.8],[s*(.32+.5*u),.66-.18*u,-.42],.082+.055*np.sin(np.pi*min(1,u*1.2)),.36,W_*.96,.24,.5,(.80,1.,1.12))
    for yy,zz,l,n,w in((-.126,.100,.215,9,.118),(-.146,.150,.235,8,.098),(-.154,.190,.200,6,.066)):          # борода за ледяными сосульками
        for i in range(n): x=((i+.5)/n-.5)*2;add('Maw',h+np.array([x*w,yy+.030*x*x,zz-.050*x*x])*1.10,[x*.6,.12,1.],[x*.30,-1.,.06],l*(1-.28*abs(x)),.30,L_*.5+W_*.5,.14)
    c=P('Chest')+np.array([0,.215,.030])
    for j,(rr,yy,l,n,am,cl) in enumerate(((.235,.030,.300,13,1.75,V_*.6+L_*.4),(.215,.075,.290,12,1.65,L_),(.190,.115,.260,11,1.55,L_*.5+W_*.5),(.165,.150,.215,9,1.40,W_*.8+L_*.2))):          # воротник по груди и плечам
        for i in range(n): a=((i+.5)/n-.5)*2*am;u=np.array([np.sin(a)*1.14,0,np.cos(a)]);add('Chest',c+(u*rr+[0,yy-.01*np.cos(a),.0])*1.06,u+[0,.30,0],u*.55+[0,-1.05+.30*abs(np.sin(a)),0],l,.36,cl,.20)
    o=[]
    for b_,S in Q.items():
        v=[];f=[];N=[];K_=[]
        for a in S: z=len(v);v+=a[0];f+=[[i+z for i in t] for t in a[1]];N+=a[2];K_+=a[3]
        v=np.array(v);f=np.array(f);N=np.array(N);K_=np.array(K_);e=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(e*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];o.append(M(v,f,K_[f].mean(1),wrow(r,len(v),b_),np.full(len(f),MN.HAIR_),80,N[f],K_[f]))
    return o
def yeti(r,h,P):
    put(lay,r,'Head','yetiface',h,1.10);put(lay,r,'Maw','yetijaw',h,1.10);put(lay,r,'Head','yetihorns',h+np.array([0,.012,-.02]),1.02);c=P('Chest');put(lay,r,'Chest','frostspine',c+np.array([0,.235,-.195]),1.05)
    for s,sd in((1,'.L'),(-1,'.R')):
        S=np.diag([s*1.,1,1]);w,f,a=P('Wrist'+sd),P('Foot'+sd),P('UpperArm'+sd);put(lay,r,'Wrist'+sd,'yetihand',w+np.array([s*.02,-.005,0]),1.0,S);put(lay,r,'Foot'+sd,'yetifoot',f+np.array([0,.045,.01]),1.0,S);put(lay,r,'Shoulder'+sd,'frostpad',a+np.array([s*.03,.175,-.02]),1.0,S)
