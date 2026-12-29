"""Хозяева земель вблизи: Шатун, Огнекрыл. Скелеты и движения в quads.py (bear) и dragon.py (dragon), здесь тела.
Шатун: старый лесной хозяин с седой холкой, на спине мох, мухоморы и папоротник, на лапе обрывок цепи, в боку сломанное копьё.
lords.py [bear dragon]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import quads,dragon as D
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
def scale(p,n,d,L,W,lift,c,t,k=(.55,.92,1.25),sink=.03,round_=.3):
    """чешуйка с ребром посередине: у корня тёмная, по кромке светлая, хвостик приподнят над следующей"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e)+d*.2);A=p-n*L*sink-d*L*.15;v=[A,A+e*L*.46+x*W,A+e*L,A+e*L*.46-x*W,A+e*L*.44+u*L*.15]
    C=[hue(c,z,t) for z in(k[0],k[1],k[2],k[1]*.9,k[2]*.92)];N=[n,unit(u+x*round_*2),unit(u+d*.3),unit(u-x*round_*2),u];f=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]]
    if np.cross(v[1]-v[0],v[4]-v[0])@n<0: f=[a[::-1] for a in f]
    return v,f,[c]*4,[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
def plates(r,line,col,edge,glow,N=6):
    """щитки брюха и горла. line: середина тела, радиус, наружу, полуширина, кость. Между щитками светится жар"""
    o=[]
    for i,(c,rr,n,w,bn) in enumerate(line):
        n=unit(V(*n));c=V(*c);x=V(1,0,0);y=np.cross(n,x);k=min(i+1,len(line)-1);step_=V(*line[k][0])+unit(V(*line[k][2]))*line[k][1]-(c+n*rr) if k>i else y*.12
        v=[];ang=w/rr*1.15
        for t,lift in((-.02,-.030),(.10,.026),(.78,.050),(.98,.040),(1.04,-.025)):
            for j in range(N+1): a=(j/N*2-1);d=n*np.cos(a*ang)+x*np.sin(a*ang);v.append(c+step_*t*(1-.10*a*a)+d*(rr+lift*(1-.35*a*a)+.012*(1-min(1,abs(a)*3))))
        f=[];fc=[]
        for q in range(4):
            for j in range(N): a=q*(N+1)+j;f+=[[a,a+1,a+N+2],[a,a+N+2,a+N+1]];fc+=[(hexc(mix(col,.82)),hexc(col),hexc(edge),hexc(glow))[q]*(1-.16*(q<3)*(abs(j-(N-1)/2)>N/2-1))]*2
        f=np.array(f);v=np.array(v);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (g@n).sum()<0: f=f[:,::-1]
        o.append(M(v,f,np.array(fc),wrow(r,len(v),bn),np.repeat([0,0,0,1.],2*N),30))
    return o
def fin(r,q,d,L,w,bone,cols=(DARK,0x7A1E1A,0xFFA23A),t=.30,back=.35,hot=0.):
    """лезвие гребня: широкое вдоль хребта, тонкое поперёк, загнуто назад"""
    q,d=V(*q),unit(V(*d));x=V(1,0,0) if abs(d[0])<.6 else V(0,0,1);x=unit(x-d*(x@d));y=np.cross(d,x);y=y if y[2]<0 else -y;v=[]
    for u,k in((-.08,1.),(.42,.74)): c=q+d*L*u+y*L*back*u*u;v+=[c-y*w*k,c+x*w*t*k,c+y*w*k,c-x*w*t*k]
    v.append(q+d*L+y*L*back);f=[];c=[];e=[]
    for j in range(4): a,b=j,(j+1)%4;f+=[[a,b,b+4],[a,b+4,a+4],[a+4,b+4,8]];C=[hexc(z) for z in cols];c+=[[C[0],C[0],C[1]],[C[0],C[1],C[1]],[C[1],C[1],C[2]]];e+=[0,0,hot]
    v=np.array(v);f=np.array(f);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (n*(v[f].mean(1)-v[:8].mean(0))).sum()<0: f=f[:,::-1];c=[z[::-1] for z in c]
    c=np.array(c);return M(v,f,c.mean(1),wrow(r,9,bone),np.array(e,float),12,None,c)
def horn(r,pts,rs,cols,bone,n=7,crease=24):
    """рог по плавной линии: кольца не перекручиваются, как бы он ни загибался"""
    p=np.array(pts,float);d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);x=unit(np.cross(d[0],V(.13,1,.21)));R_=[]
    for q,t,k in zip(p,d,rs): x=unit(x-t*(x@t));y=np.cross(t,x);a=np.arange(n)*2*np.pi/n;R_.append(q+k*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
    return loft(r,R_,cols,bone,crease=crease)
def fingers(s):
    """концы трёх пальцев крыла"""
    return [V(s*2.66,2.02,.02),V(s*2.34,1.44,-.86),V(s*1.50,1.10,-1.40)]
def sail(r,s,sd,K=6,J=8):
    """перепонка: полотнища между пальцами, рукой и боком. У руки тёмная, к краю раскаляется, край рваный, по полотну идут жилы"""
    p=lambda n:r.pos[r.i(n)];W=p('WingC'+sd);E_=p('WingB'+sd);A=p('WingA'+sd);F=fingers(s);side=V(s*.24,1.10,-.62);hip=A+V(-s*.02,-.10,-.10);o=[];rng=np.random.default_rng(5 if s>0 else 6);CC=[hexc(q) for q in(0x4A101C,0x8E1F18,0xD8481E,0xFFAA3E)]
    def sheet(top,bot,wt,wb,cut):
        """top(v), bot(v): верхний и нижний край, wt/wb: веса костей на краях"""
        v=[];w=[];cl=[];tear=rng.uniform(0,.05,J+1);tear[[0,-1]]=0;tear[rng.integers(2,J-1)]=.17
        for j in range(J+1):
            t=j/J
            for i in range(K+1):
                u=i/K;lim=1-cut*np.sin(np.pi*t)-tear[j];q=top(t)*(1-u*lim)+bot(t)*u*lim;bulge=.10*np.sin(np.pi*t)*np.sin(np.pi*min(1,u*1.05));v.append(q+V(0,-bulge*.5,-bulge*.3));row=np.zeros(len(r.names))
                for k_,x in wt(t).items(): row[r.i(k_)]+=x*(1-u)
                for k_,x in wb(t).items(): row[r.i(k_)]+=x*u
                w.append(row/row.sum());g=u*3;h=min(2,int(g));c=CC[h]*(1-(g-h))+CC[h+1]*(g-h);cl.append(c*((.74 if j%2 else 1.10) if 0<j<J else .62)*(1-.10*np.sin(np.pi*t)))
        f=[]
        for j in range(J):
            for i in range(K): a=j*(K+1)+i;b=a+K+1;f+=[[a,a+1,b+1],[a,b+1,b]]
        f=np.array(f);cl=np.clip(np.array(cl),0,1);cc=np.vstack([cl[f],cl[f[:,::-1]]*.80]);o.append(M(np.array(v),np.vstack([f,f[:,::-1]]),cc.mean(1),np.array(w),None,46,None,cc))
        for j in(2,4,6):       # жилы
            for i in range(1,K-1):
                a,b=v[j*(K+1)+i],v[j*(K+1)+i+1];x=unit(np.cross(b-a,V(0,0,1)+V(0,1,0)))*.012*(1-i/K);n=unit(np.cross(b-a,x))*.012;m=M(np.array([a+x+n,a-x+n,b-x*.7+n,b+x*.7+n,a+x-n,a-x-n,b-x*.7-n,b+x*.7-n]),[[0,1,2],[0,2,3],[6,5,4],[7,6,4]],np.tile(hexc(0x5A1218),(4,1)),np.array([w[j*(K+1)+i]]*2+[w[j*(K+1)+i+1]]*2+[w[j*(K+1)+i]]*2+[w[j*(K+1)+i+1]]*2),None,20)
                if np.cross(m.v[1]-m.v[0],m.v[2]-m.v[0])@n<0: m.f=m.f[:,::-1]
                o.append(m)
    one=lambda n,m,t:{n:1-t,m:t}
    for a,b in((0,1),(1,2)): sheet(lambda t:W,lambda t,a=a,b=b:F[a]*(1-t)+F[b]*t,lambda t,a=a,b=b:{'WingC'+sd:.4,f'Fin{a}{sd}':.6*(1-t),f'Fin{b}{sd}':.6*t},lambda t,a=a,b=b:one(f'Fin{a}{sd}',f'Fin{b}{sd}',t),.22)
    top=lambda t:(W*(1-t*2)+E_*t*2) if t<.5 else (E_*(2-t*2)+hip*(t*2-1))
    wt=lambda t:one('WingC'+sd,'WingB'+sd,t*2) if t<.5 else one('WingB'+sd,'WingA'+sd,t*2-1)
    sheet(top,lambda t:F[2]*(1-t)+side*t,wt,lambda t:{f'Fin2{sd}':(1-t)**1.5,'WingB'+sd:.9*t*(1-t),'WingA'+sd:t*.4,B:t*t*.9},.24);return o
def wing(r,s,sd,arm,claw):
    p=lambda n:r.pos[r.i(n)];A,E_,W=p('WingA'+sd),p('WingB'+sd),p('WingC'+sd);lt=mix(arm,1.35)
    o=[sculpt(r,[cone(A-V(s*.06,.04,0),E_,.140,.078,arm,'WingA'+sd,k=.06),ell((A*.6+E_*.4)+V(0,-.04,.02),(.16,.09,.10),arm,'WingA'+sd,k=.06),ell(E_,(.098,.098,.098),arm,'WingB'+sd,k=.04),cone(E_,W,.082,.058,arm,'WingB'+sd,k=.04),ell((E_*.62+W*.38)+V(0,-.02,.02),(.12,.08,.085),arm,'WingB'+sd,k=.05),ell(W,(.082,.082,.082),arm,'WingC'+sd,k=.03)],.030,420,crease=34)]
    for i,e in enumerate(fingers(s)): d=e-W;m=(W+e)/2+V(s*.03,.10-.02*i,.02);o.append(rod(r,[W,W+d*.25+V(0,.07,0),m,W+d*.78+V(0,.05,0),e+d*.05],[.054,.045,.035,.025,.003],[arm,arm,lt,claw],f'Fin{i}{sd}',5,crease=40))
    for dx,dy,dz in((.10,.34,.14),(.24,.22,.22)): o.append(rod(r,[W,W+V(s*dx*.5,dy*.7,dz*.5),W+V(s*dx*1.2,dy,dz*1.3)],[.054,.036,.002],[arm,claw],'WingC'+sd,5,crease=25))
    e=E_+V(0,.05,-.05);o.append(rod(r,[e,e+V(s*.02,.18,-.10),e+V(s*.02,.22,-.28)],[.054,.034,.002],[arm,claw],'WingB'+sd,5,crease=25));b=o[0];o.append(pelt(r,b,.17,.42,.16,.55,WARM,calm=0.,n=5000,flow=lambda b_,q,u:(E_-A if 'WingA' in b_ else W-E_),paint=lambda q,b_,u,c_:lerp(0x7A1C18,0x34121A,step(u[1],.1,.8)),ok=lambda q,b_,u:u[1]>-.45 and 'WingC' not in b_,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=scale,stray=.05,order=lambda q,b_:-s*q[0]));return o+sail(r,s,sd)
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
    h=V(0,2.42,1.32);hd=[ell(h,(.185,.165,.21),RED,'Head',k=.05),cone(h+V(0,.0,.12),h+V(0,-.055,.56),.150,.092,RED,'Head',k=.06,flat=(1.05,.82,1)),ell(h+V(0,.03,.44),(.07,.05,.16),BACK,'Head',k=.05,bias=.008),ell(h+V(0,.11,.02),(.12,.07,.20),BACK,'Head',k=.05,bias=.01)]
    for s in(-1,1): hd+=[cone(h+V(s*.10,.120,.20),h+V(s*.18,.150,.0),.048,.056,DARK,'Head',k=.03),ell(h+V(s*.045,-.01,.565),(.042,.038,.050),DARK,'Head',k=.02),ell(h+V(s*.13,-.06,.02),(.075,.09,.12),RED,'Head',k=.05),cone(h+V(s*.055,.045,.34),h+V(s*.075,.025,.50),.030,.026,BACK,'Head',k=.03),ell(h+V(s*.056,.010,.610),(.022,.018,.026),0x1A0A0C,'Head',k=.012,sub=True),ell(h+V(s*.128,.060,.185),(.052,.052,.075),DARK,'Head',k=.02,sub=True)]
    hs=sculpt(r,hd,.022,1250,crease=34,jit=.07);j=h+V(0,-.125,.02);o.append(sculpt(r,[cone(j+V(0,-.02,.04),j+V(0,-.055,.50),.105,.066,0x6A1A1A,'Jaw',k=.05,flat=(1.1,.62,1)),ell(j+V(0,-.095,.50),(.026,.050,.036),DARK,'Jaw',k=.02),ell(j+V(0,-.06,.24),(.07,.035,.22),0xD98A3C,'Jaw',k=.03,bias=.008)],.022,360,crease=36))
    m=sculpt(r,[ell(j+V(0,.028,.24),(.070,.030,.22),0xFF6A1E,'Jaw',k=.001)],.022,100);m.em[:]=.9;o.append(m)       # жар в пасти
    # чешуя: на спине крупная и чёрная, на боках красная с медной кромкой, к лапам и морде мельче
    back={'Head':V(0,-.1,-1),'Neck3':V(0,-.80,-.60),'Neck2':V(0,-.90,-.40),'Neck1':V(0,-.75,-.70),'Jaw':V(0,0,-1)}
    def flow(b_,q,u):
        if b_ in back: return back[b_]
        if b_[:3] in('Arm','For','Hip','Kne','Hoc'): return V(0,-1,-.25)
        if b_[:4]=='Tail': i=int(b_[4]);return T[i+1]-T[i]
        return V(0,-.10-.35*np.clip(1-abs(u[1]),0,1),-1)
    size={'Head':.36,'Neck3':.62,'Neck2':.70,'Neck1':.82,'Tail0':.95,'Tail1':.85,'Tail2':.72,'Tail3':.58,'Tail4':.46,'Arm':.78,'Fore':.55,'Hip':.92,'Knee':.66,'Hock':.5,'Wing':.6}
    def paint(q,b_,u,c_):
        y=u[1];k=lerp(0x8C1E1A,0xB23A1E,np.clip(-y+.3,0,1));k=lerp(k,0x34121A,step(y,.40,.90))
        if b_ in('Fore.L','Fore.R','Hock.L','Hock.R','Tail3','Tail4'): k=lerp(k,0x34121A,.65)
        return k
    def row(q,b_): return q[2] if b_[:4] in('Body','Ches','Tail') else q[1]      # от хвоста к голове и от лап вверх, чтобы ряд ложился на ряд
    ok=lambda q,b_,u:b_ not in('Paw.L','Paw.R','Foot.L','Foot.R','Jaw') and not(b_=='Head' and (q[2]>1.56 or q[1]<2.36 and q[2]>1.40 or np.hypot(q[1]-2.478,q[2]-1.49)<.085)) and not(u[1]<-.35 and abs(q[0])<.22 and b_ in(B,'Chest')) and not(b_[:4] in('Neck','Ches') and u[2]>.45 and abs(q[0])<.21)
    b=M.join([b,hs]);f=pelt(r,b,.215,.42,.16,.52,WARM,short=size,n=16000,ok=ok,flow=flow,paint=paint,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=scale,stray=.05,order=row)
    f2=pelt(r,b,.080,.46,.14,.56,WARM,calm=0.,n=9000,ok=lambda q,b_,u:b_=='Head' and q[2]>1.54 and q[1]>2.375 and np.hypot(q[1]-2.478,q[2]-1.49)>.09 and q[2]<1.93,flow=lambda b_,q,u:V(0,.02,-1),paint=lambda q,b_,u,c_:lerp(0x9A241A,0x34121A,step(u[1],.35,.8)),under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=scale,stray=.05,order=lambda q,b_:q[2]);o+=[b,f,f2]
    for s in(-1,1):
        o+=orb(r,(.108,h[1]+.058,h[2]+.172),s,.062,0xFFC22E,out=44,up=2,glow=.9,lid=0x2A1218,frown=20,open_=30)
        for q_,d_,L,w in(((.150,.112,.215),(.30,.55,-1),.20,.050),((.158,.120,.105),(.42,.70,-1),.22,.052),((.128,.092,.300),(.18,.45,-1),.15,.040)): o.append(fin(r,h+V(s*q_[0],q_[1],q_[2]),(s*d_[0],d_[1],d_[2]),L,w,'Head',(DARK,0x4A1A1C,0xC2401E),t=.6))        # надбровья
        P_=[V(*z) for z in((.10,.13,-.06),(.18,.235,-.19),(.255,.300,-.36),(.295,.375,-.55),(.285,.480,-.74),(.225,.650,-.92))];K=11;H=[]
        for i in range(K): t=i/(K-1)*(len(P_)-1);k_=min(len(P_)-2,int(t));u=t-k_;a,b_,c,d_=(P_[max(0,min(len(P_)-1,k_+z))] for z in(-1,0,1,2));q_=.5*(2*b_+(c-a)*u+(2*a-5*b_+4*c-d_)*u*u+(3*b_-a-3*c+d_)*u**3);H.append(h+V(s*q_[0],q_[1],q_[2]))
        rs=[.092*(1-(i/(K-1))**1.6)*(1.07 if i%2 else .97)+.002 for i in range(K)];o.append(horn(r,H,rs,[mix((0x3A2020,0x3A2020,0x4E302A,0x6A4632,0x86603E,0xA67E52,0xC29C6C,0xDCC08E,0xF0DEB4,0xFFF3D6)[i],1.) for i in range(K-1)],'Head'))
        for i in(2,3): dd=unit(H[i+1]-H[i-1]);o.append(horn(r,[H[i]-dd*.018,H[i],H[i]+dd*.018],[rs[i]*1.05,rs[i]*1.16,rs[i]*1.02],0xF0B83A,'Head',crease=20))
        o.append(rod(r,[h+V(s*.15,.02,-.06),h+V(s*.29,.05,-.20),h+V(s*.37,.13,-.40)],[.058,.042,.002],[DARK,0xD8B680],'Head',5,crease=20))
        # веер за щекой: шипы и перепонка между ними
        root=h+V(s*.150,-.065,-.02);tips=[h+V(s*.27,-.02,-.38),h+V(s*.33,-.13,-.30),h+V(s*.32,-.25,-.18),h+V(s*.25,-.33,-.04)]
        for q_ in tips: o.append(rod(r,[root,(root+q_)/2+V(s*.02,0,0),q_],[.030,.020,.002],[DARK,0xD8B680],'Head',4,crease=20))
        for a,b_ in zip(tips[:-1],tips[1:]): v=np.array([root,root+(a-root)*.86,root+((a+b_)/2-root)*.66,root+(b_-root)*.86]);f_=[[0,1,2],[0,2,3],[0,2,1],[0,3,2]];c=[hexc(z) for z in(0x5A1218,0xF08A2E,0xC23E1C,0xF08A2E)];o.append(M(v,f_,np.array([np.mean([c[i] for i in t],0) for t in f_]),wrow(r,4,'Head'),None,20,None,np.array([[c[i] for i in t] for t in f_])))
        for k_ in range(6): z=.18+.075*k_;x=.118-.052*(z-.18)/.4;L=.100 if k_ in(1,4) else .058;o.append(rod(r,[h+V(s*x,-.066-.10*(z-.12)*.5,z),h+V(s*x*1.02,-.070-.10*(z-.12)*.5-L,z+.012)],[.019,.001],0xFFF3D6,'Head',4))
        for k_ in range(5): z=.18+.075*k_;x=.092-.040*(z-.18)/.4;o.append(rod(r,[j+V(s*x,-.0-.05*(z-.1)*.6,z),j+V(s*x*1.05,.062-.05*(z-.1)*.6,z+.006)],[.016,.001],0xFFF3D6,'Jaw',4))
        for k_ in range(4): q_=j+V(s*(.055+.013*k_),-.060+.008*k_,.24-.11*k_);o.append(rod(r,[q_,q_+V(s*.02,-.09-.012*k_,-.04),q_+V(s*.03,-.13-.02*k_,-.11)],[.028,.018,.002],[DARK,0xD8B680],'Jaw',4,crease=20))
        m=ico(r,h+V(s*.056,.010,.598),(.011,.009,.010),0xFF8A20,'Head');m.em[:]=1;o.append(m)
        for i,(x,y,z,b_) in enumerate(((.235,1.70,.34,'Chest'),(.26,1.705,.10,'Chest'),(.255,1.65,-.14,'Chest'),(.235,1.57,-.36,B),(.205,1.47,-.55,B))): o.append(fin(r,(s*x,y,z),(s*.55,.85,-.55),.23-.02*i,.062,b_,back=.5))
    belly=[((0,1.20,-.52),.335,(0,-1,-.12),.17,B),((0,1.20,-.30),.350,(0,-1,-.02),.20,B),((0,1.25,-.06),.415,(0,-1,.04),.22,'Chest'),((0,1.28,.14),.435,(0,-1,.16),.235,'Chest'),((0,1.32,.30),.445,(0,-1,.62),.24,'Chest'),((0,1.35,.42),.385,(0,-.72,1),.23,'Chest'),((0,1.44,.55),.295,(0,-.66,1),.21,'Chest'),((0,1.57,.70),.262,(0,-.66,1),.18,'Neck1'),((0,1.70,.835),.232,(0,-.62,1),.165,'Neck1'),((0,1.83,.930),.206,(0,-.45,1),.150,'Neck1'),((0,1.96,.995),.190,(0,-.36,1),.140,'Neck2'),((0,2.09,1.050),.174,(0,-.38,1),.128,'Neck2'),((0,2.21,1.110),.165,(0,-.50,1),.118,'Neck3')]
    o+=plates(r,belly,0xB8702E,0xFFD488,EMB)
    # гребень от лба до хвоста: лезвия, у загривка самые высокие, кончики тлеют
    S=[((0,2.56,1.30),(0,1,-.55),.20,.050,'Head'),((0,2.50,1.12),(0,1,-.7),.27,.062,'Neck3'),((0,2.30,.985),(0,.85,-1),.31,.070,'Neck3'),((0,2.09,.90),(0,.7,-1),.34,.078,'Neck2'),((0,1.90,.80),(0,.7,-1),.37,.086,'Neck1'),((0,1.76,.62),(0,.9,-1),.43,.100,'Neck1'),((0,1.72,.38),(0,1,-.8),.50,.115,'Chest'),((0,1.72,.12),(0,1,-.7),.54,.122,'Chest'),((0,1.69,-.14),(0,1,-.7),.50,.118,'Chest'),((0,1.60,-.40),(0,1,-.75),.44,.106,B),((0,1.48,-.62),(0,1,-.8),.38,.095,B)]
    for i in range(5):
        for t in(.25,.75): q=T[i]*(1-t)+T[i+1]*t;rr=R_[i]*(1-t)+R_[i+1]*t;S.append((q+V(0,rr*.86,0),(0,1,-.8),.32-.040*(i+t),.080-.011*(i+t),f'Tail{i}'))
    for q,d,L,w,bn in S: o.append(fin(r,q,d,L,w,bn,hot=.55))
    # хвост кончается раскалённым веслом
    tp=D.TIP
    for d,L,w in((V(0,.05,-1),.74,.10),(V(.62,.10,-1),.50,.085),(V(-.62,.10,-1),.50,.085),(V(0,.72,-1),.42,.080),(V(1,.05,-.25),.30,.06),(V(-1,.05,-.25),.30,.06)): d=unit(d);o.append(rod(r,[tp+V(0,0,.12),tp+d*L*.42+V(0,.02,0),tp+d*L],[.050,w,.003],[DARK,0xE0641E],'Tail4',4,crease=14,sy=.38))
    for sd,s in D.SD:
        for n,ln in(('Paw',.10),('Foot',.14)):
            w=p(n+sd)
            for q in(-.080,0,.080): o.append(rod(r,[w+V(q,-.040,ln+.03),w+V(q*1.25,-.015,ln+.16),w+V(q*1.40,-.110,ln+.30)],[.044,.038,.002],[0x2A1614,0xE8D6B0],n+sd,5,crease=20))
            o.append(rod(r,[w+V(0,-.02,-.06),w+V(0,.0,-.16),w+V(0,-.09,-.24)],[.040,.030,.002],[0x2A1614,0xE8D6B0],n+sd,4,crease=20))
        e=p('Fore'+sd);o+=[fin(r,e+V(s*.02,.04,-.06),(s*.25,.1,-1),.24,.055,'Fore'+sd),fin(r,p('Hock'+sd)+V(0,.03,-.05),(s*.1,.35,-1),.24,.055,'Hock'+sd),fin(r,p('Knee'+sd)+V(s*.07,.06,.09),(s*.35,.7,.7),.16,.05,'Knee'+sd,back=-.3)]
        o+=wing(r,s,sd,0x661A16,0xE8D6B0)
    if '-v' in sys.argv: print('чешуек',len(f.f)//4,'частей',sorted([(len(x.f),i) for i,x in enumerate(flatl(o))])[-9:])
    return o
def dragon(): return D.dragon(wyrmbody)
JOBS=dict(bear=bear,dragon=dragon)
def one(n): return JOBS[n]()
if __name__=='__main__':
    L=[x for x in sys.argv[1:] if x!='-v'] or list(JOBS)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one,L): print(x)
