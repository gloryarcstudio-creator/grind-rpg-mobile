"""Хозяева земель вблизи: Шатун, Огнекрыл. Скелеты и движения в quads.py (bear) и dragon.py (dragon), здесь тела.
Шатун: старый лесной хозяин с седой холкой, на спине мох, мухоморы и папоротник, на лапе обрывок цепи, в боку сломанное копьё.
lords.py [bear dragon]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import quads,dragon as D,wyrm
from sculpt import flatl,loft
from quads import *
from fur import hue,tuft,lock,spots,unit,bones
from giants import Tufts,mossy
mix=tuple_mix;B='Body'
def lerp(a,b,t): t=float(np.clip(t,0,1));a,b=[x if isinstance(x,np.ndarray) else hexc(x) for x in(a,b)];return a*(1-t)+b*t
def step(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def links(r,pts,R_,w,cols,bone):
    """цепь: звенья по точкам, каждое следующее повёрнуто поперёк"""
    o=[]
    for i,(a,b) in enumerate(zip(pts[:-1],pts[1:])):
        a,b=V(*a),V(*b);d=unit(b-a);L=np.linalg.norm(b-a)*.72;x=unit(np.cross(d,V(0,0,1) if abs(d[2])<.8 else V(1,0,0)));x=x if i%2 else np.cross(d,x);m=(a+b)/2
        o.append(rod(r,[m+d*np.cos(q)*L+x*np.sin(q)*R_ for q in np.linspace(0,2*np.pi,9)],[w]*9,cols[i%len(cols)],bone,4,crease=40))
    return o
def toad(r,p,up,k,bone,cap=0xD8402A,seed=0):
    """мухомор: ножка с юбочкой, шляпка с белыми крапинами"""
    p,up=V(*p),unit(V(*up));x=unit(np.cross(up,V(.3,.1,1)));z=np.cross(x,up);q=lambda h,a=0.,l=0.:p+(up*h+(x*np.cos(a)+z*np.sin(a))*l)*k;c=mix(cap,.72);o=[rod(r,[q(-.05),q(.06,1,.012),q(.17)],[.040*k,.030*k,.026*k],[0xE6D9BC,0xF4EAD2],bone,7),rod(r,[q(.105),q(.125)],[.052*k,.030*k],0xF4EAD2,bone,7)]
    o.append(rod(r,[q(.135),q(.140),q(.165),q(.205),q(.240),q(.256)],[.030*k,.100*k,.118*k,.098*k,.052*k,.003],[0xE8DCC2,c,cap,cap,mix(cap,1.12)],bone,8,crease=40));rng=np.random.default_rng(seed)
    for i in range(5): a=i*1.047+rng.uniform(-.2,.2);h,l=((.182,.106),(.226,.068))[i%2];o.append(ico(r,q(h,a,l),(.017*k,)*3,0xFFF6E2,bone))
    return o
def ico(r,c,h,col,bone):
    m=trimesh.creation.icosahedron();return M(m.vertices*np.array(h)+c,np.array(m.faces),np.tile(hexc(col),(len(m.faces),1)),wrow(r,len(m.vertices),bone),None,50)
def leaves(r,m,n,cols,bone_of,ok,seed=3,L=.10):
    """кленовые листья, застрявшие в шерсти: три зубца на каждый"""
    T=trimesh.Trimesh(m.v,m.f,process=False);o=[]
    for i,(p,q,w,c,b) in enumerate(spots(m,2600,lambda p,b,q:.34,lambda p,b,q:ok(p,r.names[b],q),seed)[:n]):
        rng=np.random.default_rng(seed*50+i);s=Tufts();d=rng.normal(size=3);d=unit(d-q*(d@q));x=np.cross(q,d);col=hexc(cols[i%len(cols)]);e=p+q*.10
        for a,l in((-.95,.72),(0,1.),(.95,.72)): s.leaf(e,d*np.cos(a)+x*np.sin(a)+q*.18,q,L*l,L*.24,col,q)
        o.append(s.mesh(r,r.names[b]))
    return o
# ---------- Шатун ----------
def bearbody(r):
    c=0x3E2720;d=0x221613;l=0xB08A60;gr=0xA79C90;p=lambda n:r.pos[r.i(n)]
    ps=[ell((0,1.32,-.78),(.60,.62,.72),c,'Back',k=.2),ell((0,1.36,-.1),(.62,.62,.75),c,'Torso',k=.22),ell((0,1.55,.5),(.62,.66,.60),c,'Torso2',k=.22),ell((0,2.02,.36),(.36,.26,.44),d,'Torso2',k=.2),ell((0,.98,-.1),(.48,.34,.85),d,'Torso',k=.15),ell((0,1.55,1.05),(.46,.48,.42),c,'Neck2',k=.18),ell((0,1.62,1.36),(.34,.32,.26),c,'Head',k=.12)]
    for sg,sd in((1,'.L'),(-1,'.R')): ps+=[ell((sg*.27,1.95,1.36),(.13,.14,.07),d,'Ear1'+sd,k=.04),ell((sg*.27,1.95,1.41),(.075,.085,.045),l,'Ear1'+sd,k=.01,bias=.01),ell((sg*.33,1.40,.95),(.21,.35,.24),c,'Neck1',k=.12)]
    ps+=legs(r,(.31,.23,.18,.25),(.37,.26,.19,.16,.23),c,0x241815,d,.12);claws=[]
    for n in('FF','FFB'):
        for sd in('.L','.R'):
            e=p(n+sd)
            for q in(-.135,-.045,.045,.135): claws.append(rod(r,[e+V(q*.96,.0,.22),e+V(q,.025,.34),e+V(q*1.05,-.035,.45),e+V(q*1.08,-.115,.50)],[.040,.036,.024,.002],[0x4A3A32,0xCDB890,0xF2E6CC],n+sd,4,crease=26))
    teeth=fangs(r,[(.098,1.485,1.995,-.165,.030),(.040,1.475,2.045,-.055,.016),(.118,1.480,1.90,-.060,.019),(.122,1.480,1.82,-.055,.019)],'Head')+fangs(r,[(.074,1.415,1.985,.150,.027),(.027,1.415,2.010,.045,.014),(.095,1.420,1.88,.055,.017),(.098,1.42,1.80,.050,.017)],'Maw')
    b=sculpt(r,ps,.07,900,noise=.018,nf=6,crease=34)
    # морда лепится отдельно и мельче: лоб, скулы, нависшие брови, нос и губа, под ними пасть и челюсть на своей кости
    hd=[ell((0,1.67,1.47),(.335,.300,.300),c,'Head',k=.10),cone((0,1.585,1.62),(0,1.545,2.00),.172,.130,l,'Head',k=.055,flat=(1.12,.88,1)),cone((0,1.715,1.72),(0,1.645,2.02),.062,.055,l,'Head',k=.05),ell((0,1.90,1.44),(.20,.09,.18),d,'Head',k=.08),ell((0,1.625,2.115),(.092,.064,.052),0x141216,'Head',k=.012,bias=.012),ell((0,1.565,2.115),(.014,.045,.030),0x141216,'Head',k=.006,bias=.012)]
    for sg in(-1,1): hd+=[ell((sg*.20,1.56,1.60),(.150,.150,.160),0x603C2C,'Head',k=.07),ell((sg*.095,1.525,1.98),(.087,.072,.105),mix(l,1.08),'Head',k=.035),ell((sg*.150,1.843,1.720),(.130,.046,.098),d,'Head',R.from_euler('yz',[sg*20,sg*24],degrees=True),k=.030),ell((sg*.158,1.735,1.790),(.090,.068,.060),0x1E1210,'Head',k=.03,sub=True),ell((sg*.040,1.635,2.160),(.020,.017,.020),0x050406,'Head',k=.004,bias=.02)]
    for i,y in enumerate((1.700,1.735,1.768)): hd.append(ell((0,y,1.905-.075*i),(.070,.012,.020),mix(l,.72),'Head',k=.012))        # складки оскала на переносице
    hd=sculpt(r,hd,.034,950,noise=.006,nf=9,crease=34)
    jw=sculpt(r,[cone((0,1.405,1.56),(0,1.385,1.965),.122,.084,mix(l,.80),'Maw',k=.03,flat=(1.12,.70,1)),ell((0,1.375,1.99),(.070,.046,.055),mix(l,.74),'Maw',k=.03),ell((0,1.36,1.62),(.17,.09,.16),d,'Maw',k=.06)],.034,260,noise=.005,crease=36)
    th=sculpt(r,[ell((0,1.475,1.78),(.118,.055,.215),0x35100F,'Head',k=.01)],.034,110);tg=sculpt(r,[ell((0,1.448,1.84),(.062,.026,.150),0xC65A50,'Maw',k=.01)],.022,80)
    sc=[scar(r,hd,[(.230,1.905),(.212,1.880),(.198,1.855),(.186,1.835)],.014,0xE2A896),scar(r,hd,[(.160,1.665),(.142,1.635),(.124,1.600),(.108,1.570)],.013,0xE2A896),scar(r,hd,[(.215,1.655),(.196,1.625),(.180,1.590)],.011,0xE2A896)]
    eye=[x for s_ in(1,-1) for x in orb(r,(.158,1.735,1.735),s_,.068,0xFFB02A,glow=.85,lid=0x241815,frown=16,open_=27)]
    b=M.join([b,hd,jw])
    # масть: тёмный ремень по спине, рыжие бока, светлый полумесяц на груди, седина на холке
    def paint(q,b_,u,c_):
        x,y,z=q;t=hexc(c_) if np.ndim(c_)==0 else np.asarray(c_,float)
        if b_=='Head': return lerp(0x603C2C,d,step(y,1.72,1.92)) if z<1.62 else t
        if 'Leg' in b_: return lerp(d,c,step(y,.55,1.25))
        k=lerp(0x241612,0x4A2D22,step(y,.75,1.45));k=lerp(k,0x241815,step(y,1.72,1.98)*(1 if z<.8 else .7));hump=np.exp(-((z-.42)/.50)**2)*step(y,1.70,2.05);k=lerp(k,gr,.86*hump)
        if z>.80 and y<1.50: a=abs(np.hypot(x*.92,y-1.62)-.46);k=lerp(k,0xF0DDB4,(1-step(a,.09,.17))*step(z,.80,.95))
        return k
    f=pelt(r,b,.40,.185,.20,.43,WARM,piece=clump_,skip=('FF','Ear','Maw'),short={'Head':.55,'FrontLower':.66,'BackLower':.66,'FrontUpper':.85,'BackUpper':.85},long={'Neck':1.28,'Torso2':1.18},ok=lambda q,b_,u:b_!='Maw' and not(b_=='Head' and (q[2]>1.66 or q[2]>1.52 and q[1]<1.66)),paint=paint,under=.60,n=12000,k=(.50,.92,1.22))
    ln=[((0,2.03+.25*np.exp(-((z-.38)/.42)**2)-.28*max(0,u-.4),z),'Neck1' if u<.2 else 'Torso2' if u<.5 else 'Torso' if u<.75 else 'Back',(0,.75-.45*u,-1)) for u,z in((i/13,1.22-2.4*i/13) for i in range(14))]
    h=[]
    for i,(q,bn,dr) in enumerate(ln):
        g=np.exp(-((q[2]-.42)/.46)**2)
        for x in(-.13,-.045,.045,.13): rg=np.random.default_rng(i*9+int(x*100)+50);v,f_,q1,q2,q3=tuft(V(*q)+V(x,-abs(x)*.6,rg.uniform(-.08,.08)),unit(V(x*2,1,0)),V(*dr)+rg.normal(size=3)*.12,.46*rg.uniform(.8,1.15),.080,.45,lerp(0x2E1F19,0xC2B8AC,g*.95),WARM,(.45,.95,1.20));h.append(M(v,f_,q1,wrow(r,8,bn),None,24,np.array(q2),np.array(q3)))
    o=[b,f,h,th,tg,eye,sc,claws,teeth]
    # на холке прижился лес: дёрн, мох, мухоморы, папоротник
    sod=[sculpt(r,[ell(q,h_,0x4E6A34,'Torso2',k=.05)],.045,90,noise=.02,nf=8) for q,h_ in(((-.10,2.22,.34),(.24,.10,.28)),((.18,2.12,.06),(.20,.10,.20)),((-.26,2.04,.62),(.15,.10,.15)))];o+=sod;o.append(mossy(r,sod,'Torso2',9,230,.17,7,.105,.15))
    for q,u,k_,c_ in(((-.13,2.30,.42),(-.25,1,.15),1.25,0xD8402A),((.03,2.28,.30),(.12,1,-.05),.85,0xE0552E),((-.27,2.22,.24),(-.55,1,-.2),.72,0xD8402A),((.24,2.19,.06),(.45,1,-.1),1.0,0xE0852E),((.12,2.18,-.04),(.1,1,-.4),.66,0xE0852E)): o+=toad(r,q,u,k_,'Torso2',c_,int(abs(q[0])*99))
    fr=Tufts();rng=np.random.default_rng(12)
    for c0,n in(((.02,2.24,.56),7),((-.30,2.12,.48),6),((.30,2.10,.20),6)):
        for i in range(n):       # вайя: черешок дугой и по три пары листочков от него
            a=i*2*np.pi/n+rng.uniform(-.2,.2);d0=V(np.cos(a),1.0,np.sin(a))*.105;q0=V(*c0);L=rng.uniform(.85,1.15);kc=hexc((0x5E8E3A,0x79A844)[i%2]);E_=[q0+(d0*j-V(0,.026*j*j,0))*L for j in range(4)]
            for j in range(3):
                e=E_[j+1];dd=unit(E_[j+1]-E_[j]);x=unit(np.cross(dd,V(0,1,0)));fr.leaf(E_[j]-dd*.02,dd,V(0,1,0),.15*L,.016,kc*.7,V(0,1,0));w=(.13,.115,.08)[j]
                for s_ in(1,-1): fr.leaf(e-dd*.03,dd*.75+x*s_,V(0,1,0),w,w*.27,kc*(1 if s_>0 else .9),V(0,1,0))
    o.append(fr.mesh(r,'Torso2'))
    o+=leaves(r,f,15,(0xE8762A,0xD8452A,0xF2A63A),None,lambda q,b_,u:u[1]>-.1 and q[1]>1.15 and b_ in('Torso','Torso2','Back','Neck1','Neck2') and not(q[1]>1.9 and -.1<q[2]<.8))
    # кандалы с обрывком цепи на левой лапе, сломанное копьё и стрелы в шкуре
    I1,I2=0x6E6A72,0x3E3A44;a=p('FrontLowerLeg.L');e=p('FF.L');k0=a+(e-a)*.62;n=13
    for dy,w in((0,.030),(.075,.022),(-.075,.022)): o.append(rod(r,[k0+V(np.cos(q)*.262,dy,np.sin(q)*.262) for q in np.linspace(0,2*np.pi,n)],[w]*n,I1 if dy else 0x8A5A3A,'FrontLowerLeg.L',5,crease=34))
    o.append(rod(r,[k0+V(.27,-.10,.05),k0+V(.27,.10,.05)],[.040,.040],I2,'FrontLowerLeg.L',6));ch=[k0+V(.30,-.02,.05),k0+V(.375,-.115,.07),k0+V(.415,-.235,.08),k0+V(.470,-.335,.05),k0+V(.560,-.375,-.05),k0+V(.665,-.380,-.13)];o+=links(r,ch,.036,.0155,(I1,0x8E8A94),'FrontLowerLeg.L')
    a=V(-.46,1.72,-.42);d_=unit(V(-.62,.90,-.42));x=unit(np.cross(d_,V(0,1,0)));o+=[rod(r,[a-d_*.16,a+d_*.30,a+d_*.62],[.034,.032,.030],[0x7A5232,0x8E6240],'Torso',6),rod(r,[a+d_*.60,a+d_*.70+x*.02,a+d_*.78+x*.03],[.030,.020,.002],0xE2C08A,'Torso',5,crease=16),rod(r,[a+d_*.61-x*.015,a+d_*.69-x*.03],[.018,.001],0xD0AA74,'Torso',4)]
    o+=[rod(r,[a+d_*t,a+d_*(t+.05)],[.042,.042],0xB03A2C,'Torso',6) for t in(.36,.43)]
    for s_,l_ in((1,.30),(-1,.22)): q=a+d_*.40;o.append(M(np.array([q+x*.03*s_,q+d_*.05+x*.03*s_,q+V(0,-l_,0)+x*(.10*s_)+d_*.02,q+V(0,-l_*.92,0)+x*(.02*s_)]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.tile(hexc(0xC4452E),(4,1)),wrow(r,4,'Torso'),None,10))
    for x_,y,z,bn in((.40,1.93,.40,'Torso2'),(.50,1.70,-.34,'Torso'),(-.52,1.62,.42,'Torso2')):
        a=V(x_,y,z);d_=unit(V(x_*2.0,1,-.5));o.append(rod(r,[a-d_*.12,a+d_*.46],[.020,.018],0xA8764A,bn,5));w=unit(np.cross(d_,V(1,0,.3)))
        for q in(w,np.cross(d_,w)): e=a+d_*.46;o.append(M(np.array([e-d_*.17,e-d_*.10+q*.060,e+d_*.02+q*.060,e+d_*.03,e+d_*.02-q*.060,e-d_*.10-q*.060]),[[0,1,2],[0,2,3],[0,3,4],[0,4,5],[0,2,1],[0,3,2],[0,4,3],[0,5,4]],np.tile(hexc(0xE8502E),(8,1)),wrow(r,6,bn),None,5))
    print('частей',[(i,sum(len(y.f) for y in (x if isinstance(x,list) else [x]))) for i,x in enumerate(o) if sum(len(y.f) for y in (x if isinstance(x,list) else [x]))>150]) if '-v' in sys.argv else None
    return M.join(o)
def bear(): return quads.bear(bearbody)
# ---------- Огнекрыл ----------
RED,DARK,BACK=0x8F2619,0x2A1218,0x45161E;HORN=[DARK,0x4E342E,0xA87A4C,0xF2DEB0];EMB=0xFF7A1E
def fingers(s):
    """концы трёх пальцев крыла"""
    return [V(s*2.66,2.02,.02),V(s*2.34,1.44,-.86),V(s*1.50,1.10,-1.40)]
def wing(r,s,sd,arm,claw):
    p=lambda n:r.pos[r.i(n)];A,E_,W=p('WingA'+sd),p('WingB'+sd),p('WingC'+sd);lt=mix(arm,1.35)
    o=[sculpt(r,[cone(A-V(s*.06,.04,0),E_,.140,.078,arm,'WingA'+sd,k=.06),ell((A*.6+E_*.4)+V(0,-.04,.02),(.16,.09,.10),arm,'WingA'+sd,k=.06),ell(E_,(.098,.098,.098),arm,'WingB'+sd,k=.04),cone(E_,W,.082,.058,arm,'WingB'+sd,k=.04),ell((E_*.62+W*.38)+V(0,-.02,.02),(.12,.08,.085),arm,'WingB'+sd,k=.05),ell(W,(.082,.082,.082),arm,'WingC'+sd,k=.03)],.030,420,crease=34)]
    b=o[0];o.append(pelt(r,b,.150,.46,.17,.52,WARM,calm=0.,n=5000,flow=lambda b_,q,u:(E_-A if 'WingA' in b_ else W-E_),paint=lambda q,b_,u,c_:lerp(0x86180F,0x4C1016,step(u[1],.1,.8)),ok=lambda q,b_,u:u[1]>-.45 and 'WingC' not in b_,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=wyrm.scute,stray=.05,order=lambda q,b_:-s*q[0]));return o      # пальцы, крюки и перепонка в wyrm.py
def wyrmbody(r):
    p=lambda n:r.pos[r.i(n)];o=[]
    ps=[ell((0,1.20,-.34),(.36,.36,.46),RED,B,k=.14),ell((0,1.30,.16),(.43,.46,.50),RED,'Chest',k=.16),ell((0,1.36,.46),(.34,.37,.30),RED,'Chest',k=.12),
        cone((0,1.38,.50),(0,1.78,.92),.290,.210,RED,'Chest','Neck1',k=.10),cone((0,1.76,.90),(0,2.12,1.06),.210,.170,RED,'Neck1','Neck2',k=.07),cone((0,2.10,1.05),(0,2.36,1.20),.170,.155,RED,'Neck2','Neck3',k=.06),
        ell((0,1.50,-.10),(.20,.18,.62),BACK,'Chest',k=.10,bias=.012),ell((0,1.42,-.50),(.18,.14,.30),BACK,B,k=.10,bias=.012)]
    T=[V(*q) for q in D.TAIL]+[D.TIP];R_=[.27,.215,.165,.12,.080,.030]
    for i in range(5): ps.append(cone(T[i],T[i+1],R_[i],R_[i+1],RED if i<3 else BACK,f'Tail{i}',f'Tail{min(4,i+1)}',k=.07))
    for sd,s in D.SD:
        a,e,w=p('Arm'+sd),p('Fore'+sd),p('Paw'+sd);ps+=[ell(a+V(s*.05,.03,0),(.200,.28,.24),RED,'Arm'+sd,k=.10),cone(a,e,.170,.110,RED,'Arm'+sd,k=.06),ell(e+V(0,.0,.02),(.115,.115,.115),RED,'Fore'+sd,k=.05),cone(e,w,.105,.082,BACK,'Fore'+sd,k=.05),ell(w+V(0,-.04,.08),(.135,.085,.170),DARK,'Paw'+sd,k=.04)]
        a,n_,h,f=p('Hip'+sd),p('Knee'+sd),p('Hock'+sd),p('Foot'+sd);ps+=[ell(a+V(s*.08,-.06,.06),(.22,.34,.31),RED,'Hip'+sd,k=.10),cone(a,n_,.20,.150,RED,'Hip'+sd,k=.08),cone(n_,h,.140,.085,RED,'Knee'+sd,k=.05),cone(h,f,.085,.080,BACK,'Hock'+sd,k=.04),ell(f+V(0,-.03,.10),(.145,.085,.20),DARK,'Foot'+sd,k=.04)]
    b=sculpt(r,ps,.047,1700,noise=.007,nf=13,crease=34,jit=.06)
    # жар проступает между чешуёй на груди, горле и боках
    q=b.v[b.f].mean(1);ns=.5+.5*np.sin(q@V(13.1,9.7,6.3)+2*np.sin(q@V(5.,-8.,11.)));hot=np.clip(1.25-np.linalg.norm((q-V(0,1.18,.30))/V(.75,.62,.80),axis=1),0,1)+np.where((q[:,2]>.55)&(q[:,1]>1.4),np.clip(1.15-np.abs(q[:,1]-1.75)/.75,0,1)*.7,0);hot=np.clip(hot*(.45+1.1*ns),0,1);k=(hot>.42)&(q[:,1]>.82)
    b.fc[k]=hexc(0xE8481A)*(1-hot[k,None])+hexc(0xFFA63A)*hot[k,None];b.em[k]=np.clip(hot[k]*1.1,.3,.95)
    # голова: длинная морда, тяжёлые брови, челюсть на своей кости
    h=V(0,2.42,1.32)      # голова отлита по формулам, см. wyrm.py
    # чешуя: на спине крупная и чёрная, на боках красная с медной кромкой, к лапам и морде мельче
    back={'Head':V(0,-.1,-1),'Neck3':V(0,-.80,-.60),'Neck2':V(0,-.90,-.40),'Neck1':V(0,-.75,-.70),'Jaw':V(0,0,-1)}
    def flow(b_,q,u):
        if b_ in back: return back[b_]
        if b_[:3] in('Arm','For','Hip','Kne','Hoc'): return V(0,-1,-.25)
        if b_[:4]=='Tail': i=int(b_[4]);return T[i+1]-T[i]
        return V(0,-.10-.35*np.clip(1-abs(u[1]),0,1),-1)
    size={'Head':.36,'Neck3':.62,'Neck2':.70,'Neck1':.82,'Tail0':.95,'Tail1':.85,'Tail2':.72,'Tail3':.58,'Tail4':.46,'Arm':.78,'Fore':.55,'Hip':.92,'Knee':.66,'Hock':.5,'Wing':.6}
    def paint(q,b_,u,c_):
        y=u[1];k=lerp(0x981A14,0xBC3818,np.clip(-y+.3,0,1));k=lerp(k,0x4C1016,step(y,.40,.90))
        if b_ in('Fore.L','Fore.R','Hock.L','Hock.R','Tail3','Tail4'): k=lerp(k,0x34121A,.65)
        return k
    def row(q,b_): return q[2] if b_[:4] in('Body','Ches','Tail') else q[1]      # от хвоста к голове и от лап вверх, чтобы ряд ложился на ряд
    ok=lambda q,b_,u:b_ not in('Paw.L','Paw.R','Foot.L','Foot.R','Jaw') and not(b_=='Head' and (q[2]>1.56 or q[1]<2.36 and q[2]>1.40 or np.hypot(q[1]-2.478,q[2]-1.49)<.085)) and not(u[1]<-.35 and abs(q[0])<.22 and b_ in(B,'Chest')) and not(b_[:4] in('Neck','Ches') and u[2]>.45 and abs(q[0])<.21)
    f=pelt(r,b,.178,.46,.17,.50,WARM,short=size,n=16000,ok=ok,flow=flow,paint=paint,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=wyrm.scute,stray=.05,order=row)
    o+=[b,f]
    for s in(-1,1):
        o+=orb(r,(.108,h[1]+.058,h[2]+.172),s,.062,0xFFC22E,out=44,up=2,glow=.9,lid=0x2A1218,frown=20,open_=30)
    side_=[]
    for s in(-1,1):
        for x,y,z,b_ in((.235,1.70,.34,'Chest'),(.26,1.705,.10,'Chest'),(.255,1.65,-.14,'Chest'),(.235,1.57,-.36,B),(.205,1.47,-.55,B)): side_.append(((s*x,y,z),(s*.55,.85,-.55),.25,.060,b_,.5))
    belly=[((0,1.20,-.52),.335,(0,-1,-.12),.17,B),((0,1.20,-.30),.350,(0,-1,-.02),.20,B),((0,1.25,-.06),.415,(0,-1,.04),.22,'Chest'),((0,1.28,.14),.435,(0,-1,.16),.235,'Chest'),((0,1.32,.30),.445,(0,-1,.62),.24,'Chest'),((0,1.35,.42),.385,(0,-.72,1),.23,'Chest'),((0,1.44,.55),.295,(0,-.66,1),.21,'Chest'),((0,1.57,.70),.262,(0,-.66,1),.18,'Neck1'),((0,1.70,.835),.232,(0,-.62,1),.165,'Neck1'),((0,1.83,.930),.206,(0,-.45,1),.150,'Neck1'),((0,1.96,.995),.190,(0,-.36,1),.140,'Neck2'),((0,2.09,1.050),.174,(0,-.38,1),.128,'Neck2'),((0,2.21,1.110),.165,(0,-.50,1),.118,'Neck3')]
    # гребень от лба до хвоста: лезвия, у загривка самые высокие, кончики тлеют
    S=[((0,2.56,1.30),(0,1,-.55),.20,.050,'Head'),((0,2.50,1.12),(0,1,-.7),.27,.062,'Neck3'),((0,2.30,.985),(0,.85,-1),.31,.070,'Neck3'),((0,2.09,.90),(0,.7,-1),.34,.078,'Neck2'),((0,1.90,.80),(0,.7,-1),.37,.086,'Neck1'),((0,1.76,.62),(0,.9,-1),.43,.100,'Neck1'),((0,1.72,.38),(0,1,-.8),.50,.115,'Chest'),((0,1.72,.12),(0,1,-.7),.54,.122,'Chest'),((0,1.69,-.14),(0,1,-.7),.50,.118,'Chest'),((0,1.60,-.40),(0,1,-.75),.44,.106,B),((0,1.48,-.62),(0,1,-.8),.38,.095,B)]
    for i in range(5):
        for t in(.25,.75): q=T[i]*(1-t)+T[i+1]*t;rr=R_[i]*(1-t)+R_[i+1]*t;S.append((q+V(0,rr*.86,0),(0,1,-.8),.32-.040*(i+t),.080-.011*(i+t),f'Tail{i}'))
    S=[(q,d,L*1.04,w*1.02,bn,.35) for q,d,L,w,bn in S]+side_
    # хвост кончается раскалённым веслом
    tp=D.TIP
    tail=[(tp+V(0,0,.10),d,L,w,'Tail4',k) for d,L,w,k in((V(0,.05,-1),.84,.115,.0),(V(.62,.10,-1),.58,.090,.25),(V(-.62,.10,-1),.58,.090,.25),(V(0,.72,-1),.48,.085,.2),(V(1,.05,-.25),.34,.065,.3),(V(-1,.05,-.25),.34,.065,.3))]
    for sd,s in D.SD: o+=wing(r,s,sd,0x661A16,0xE8D6B0)
    o+=wyrm.dragon(r,p,h,belly,S,tail,fingers(1),V(.24,1.10,-.62),B)
    if '-v' in sys.argv: print('чешуек',len(f.f)//4,'частей',sorted([(len(x.f),i) for i,x in enumerate(flatl(o))])[-9:])
    return o
def dragon(): return D.dragon(wyrmbody)
JOBS=dict(bear=bear,dragon=dragon)
def one(n): return JOBS[n]()
if __name__=='__main__':
    L=[x for x in sys.argv[1:] if x!='-v'] or list(JOBS)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one,L): print(x)
