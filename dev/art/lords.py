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
bib=lambda x,y,z:(1-step(y,1.04,1.20))*(1-step(np.abs(x),.34,.48))*step(z,-.75,-.55)*(1-step(z,1.08,1.2))*step(y,.36,.50)
def bearbody(r):
    c=0x5E3018;d=0x34190D;p=lambda n:r.pos[r.i(n)]
    ps=[ell((0,1.32,-.78),(.60,.62,.72),c,'Back',k=.2),ell((0,1.36,-.1),(.62,.62,.75),c,'Torso',k=.22),ell((0,1.55,.5),(.62,.66,.60),c,'Torso2',k=.22),ell((0,2.02,.36),(.36,.26,.44),d,'Torso2',k=.2),ell((0,.98,-.1),(.48,.34,.85),d,'Torso',k=.15),ell((0,1.55,1.05),(.46,.48,.42),c,'Neck2',k=.18),ell((0,1.64,1.36),(.31,.29,.24),c,'Head',k=.12)]
    for sg,sd in((1,'.L'),(-1,'.R')): ps+=[ell((sg*.33,1.40,.95),(.21,.35,.24),c,'Neck1',k=.12)]
    ps+=legs(r,(.31,.23,.18,.20),(.37,.26,.19,.16,.19),c,0x241815,d,.12)
    b=sculpt(r,ps,.07,900,noise=.018,nf=6,crease=34);th=sculpt(r,[ell((0,1.475,1.76),(.105,.045,.200),0x35100F,'Head',k=.01)],.034,110)
    eye=[x for s_ in(1,-1) for x in orb(r,(.160,1.737,1.736),s_,.077,0xF79A12,glow=.85,lid=0x4A2414,frown=22,open_=25,pupil=(9,16),fine=True)]
    # масть: тёмный ремень по спине, рыжие бока, светлый полумесяц на груди, седина на холке
    import ursine
    def paint(q,b_,u,c_):
        x,y,z=q
        if b_=='Head': return lerp(0x8A4826,0x4A2212,step(y,1.72,1.92))
        if 'Leg' in b_: return lerp(0x3C1D10,0x764126,step(y,.50,1.25))
        k=lerp(0x402012,0x824A2A,step(y,.70,1.40));k=lerp(k,0x5A2E1A,step(y,1.66,1.98)*(1 if z<.8 else .7));hump=np.exp(-((z-.42)/.50)**2)*step(y,1.66,2.05);k=lerp(k,0xB0804E,.70*hump)
        if y<1.20:      # когда встаёт на дыбы, видно брюхо: светлый полумесяц под ошейником, ниже рыжеватая шерсть
            s=1.0-z;a=abs(np.hypot(x*.95,s+.02)-.40);d=1-step(y,1.04,1.18);k=lerp(k,0xB06C38,.75*d*step(s,.45,.70)*(1-step(abs(x),.24,.44)));k=lerp(k,0xE0AC6C,.8*d*(1-step(a,.085,.15))*(1-step(abs(x),.40,.50)))
        return k
    f=pelt(r,b,.46,.285,.16,.56,WARM,piece=ursine.shag,skip=('FF','Ear','Maw'),short={'Head':.62,'FrontLower':.60,'BackLower':.60,'FrontUpper':.82,'BackUpper':.82},long={'Neck':1.12,'Torso2':1.10},ok=lambda q,b_,u:b_!='Maw' and not(q[1]<1.05 and abs(q[0])<.34 and .42<q[2]<1.10 and b_[:4] in('Neck','Tors')) and not(b_=='Head' and q[2]>1.47) and not(q[1]>1.86 and (q[0]/.40)**2+((q[2]-.36)/.56)**2<1) and not(b_[:4] in('Neck','Tors') and -.10<((q[1]-1.5)*.34+(q[2]-.90))/1.056<.27),paint=paint,under=.60,n=14000,k=(.42,.96,1.26),stray=.10)
    fr=Tufts();rng=np.random.default_rng(12)
    for c0,n in(((-.02,2.27,.70),7),((-.44,2.10,.52),6),((.42,2.12,.18),6)):
        for i in range(n):       # вайя: черешок дугой и по три пары листочков от него
            a=i*2*np.pi/n+rng.uniform(-.2,.2);d0=V(np.cos(a),1.0,np.sin(a))*.105;q0=V(*c0);L=rng.uniform(.85,1.15);kc=hexc((0x5E8E3A,0x79A844)[i%2]);E_=[q0+(d0*j-V(0,.026*j*j,0))*L for j in range(4)]
            for j in range(3):
                e=E_[j+1];dd=unit(E_[j+1]-E_[j]);x=unit(np.cross(dd,V(0,1,0)));fr.leaf(E_[j]-dd*.02,dd,V(0,1,0),.15*L,.016,kc*.7,V(0,1,0));w=(.13,.115,.08)[j]
                for s_ in(1,-1): fr.leaf(e-dd*.03,dd*.75+x*s_,V(0,1,0),w,w*.27,kc*(1 if s_>0 else .9),V(0,1,0))
    o=[b,f,th,eye,fr.mesh(r,'Torso2')]+leaves(r,b,13,(0xE8762A,0xD8452A,0xF2A63A),None,lambda q,b_,u:u[1]>-.1 and q[1]>1.15 and b_ in('Torso','Torso2','Back') and not(q[1]>1.9 and -.2<q[2]<.9))
    if '-v' in sys.argv or os.environ.get('LOG'): print('тело',len(b.f),'шерсть',len(f.f))
    m=M.join([x for y in o for x in (y if isinstance(y,list) else [y])]+ursine.bear(r,p));x,y,z=m.v.T;m.cv=1-.8*bib(x,y,z);return ursine.grown(r,m)      # на брюхе тень от земли не запекается
def bear(): return quads.bear(bearbody)
# ---------- Огнекрыл ----------
RED,DARK,BACK=0x8F2619,0x2A1218,0x45161E;HORN=[DARK,0x4E342E,0xA87A4C,0xF2DEB0];EMB=0xFF7A1E
def fingers(s):
    """концы трёх пальцев крыла"""
    return [V(s*2.66,2.02,.02),V(s*2.34,1.44,-.86),V(s*1.50,1.10,-1.40)]
def wing(r,s,sd,arm,claw):
    p=lambda n:r.pos[r.i(n)];A,E_,W=p('WingA'+sd),p('WingB'+sd),p('WingC'+sd);lt=mix(arm,1.35)
    o=[sculpt(r,[cone(A-V(s*.06,.04,0),E_,.140,.078,arm,'WingA'+sd,k=.06),ell((A*.6+E_*.4)+V(0,-.04,.02),(.16,.09,.10),arm,'WingA'+sd,k=.06),ell(E_,(.098,.098,.098),arm,'WingB'+sd,k=.04),cone(E_,W,.082,.058,arm,'WingB'+sd,k=.04),ell((E_*.62+W*.38)+V(0,-.02,.02),(.12,.08,.085),arm,'WingB'+sd,k=.05),ell(W,(.082,.082,.082),arm,'WingC'+sd,k=.03)],.030,420,crease=34)]
    b=o[0];o.append(pelt(r,b,.150,.46,.17,.52,WARM,calm=0.,n=5000,flow=lambda b_,q,u:(E_-A if 'WingA' in b_ else W-E_),paint=lambda q,b_,u,c_:lerp(0x8A161A,0x440E16,step(u[1],.1,.8)),ok=lambda q,b_,u:u[1]>-.45 and 'WingC' not in b_,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=wyrm.scute,stray=.05,order=lambda q,b_:-s*q[0]));return o      # пальцы, крюки и перепонка в wyrm.py
def wyrmbody(r):
    p=lambda n:r.pos[r.i(n)];o=[]
    ps=[ell((0,1.20,-.34),(.36,.36,.46),RED,B,k=.14),ell((0,1.30,.16),(.43,.46,.50),RED,'Chest',k=.16),ell((0,1.36,.46),(.34,.37,.30),RED,'Chest',k=.12),
        cone((0,1.38,.50),(0,1.78,.92),.292,.212,RED,'Chest','Neck1',k=.10),cone((0,1.76,.90),(0,2.12,1.06),.212,.178,RED,'Neck1','Neck2',k=.07),cone((0,2.10,1.05),(0,2.36,1.20),.178,.172,RED,'Neck2','Neck3',k=.06),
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
        y=u[1];k=lerp(0x84141A,0xA8241C,np.clip(-y+.3,0,1));k=lerp(k,0x3C0C14,step(y,.40,.90))
        if b_ in('Fore.L','Fore.R','Hock.L','Hock.R','Tail3','Tail4'): k=lerp(k,0x34121A,.65)
        return k
    def row(q,b_): return q[2] if b_[:4] in('Body','Ches','Tail') else q[1]      # от хвоста к голове и от лап вверх, чтобы ряд ложился на ряд
    ok=lambda q,b_,u:b_ not in('Paw.L','Paw.R','Foot.L','Foot.R','Jaw') and not(b_=='Head' and (q[2]>1.56 or q[1]<2.36 and q[2]>1.40 or np.hypot(q[1]-2.478,q[2]-1.49)<.085)) and not(u[1]<-.35 and abs(q[0])<.22 and b_ in(B,'Chest')) and not(b_[:4] in('Neck','Ches') and u[2]>.45 and abs(q[0])<.21)
    f=pelt(r,b,.178,.46,.17,.50,WARM,short=size,n=16000,ok=ok,flow=flow,paint=paint,under=.62,mix=.10,k=(.42,.95,1.20),crease=16,piece=wyrm.scute,stray=.05,order=row)
    o+=[b,f]
    for s in(-1,1):
        c_=wyrm.PV+(V(.104,h[1]+.064,h[2]+.176)-wyrm.PV)*wyrm.KH;o+=orb(r,tuple(c_),s,.068*wyrm.KH,0xE27C0A,out=40,up=2,glow=.3,lid=0x5A1216,frown=20,open_=30,under=24,fine=True,pupil=(9,36));r.eyes[-1]['fine']=False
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
    line=[(a_,b_+(.022 if d_[:4]=='Neck' else 0),c_,w_*1.28,d_) for a_,b_,c_,w_,d_ in belly];o+=wyrm.dragon(r,p,h,line,S,tail,fingers(1),V(.24,1.10,-.62),B);wyrm.tuck(b,line,r.names)
    if '-v' in sys.argv: print('чешуек',len(f.f)//4,'частей',sorted([(len(x.f),i) for i,x in enumerate(flatl(o))])[-9:])
    return o
def dragon(): return D.dragon(wyrmbody)
JOBS=dict(bear=bear,dragon=dragon)
def one(n): return JOBS[n]()
if __name__=='__main__':
    L=[x for x in sys.argv[1:] if x!='-v'] or list(JOBS)
    with ProcessPoolExecutor(4) as ex:
        for x in ex.map(one,L): print(x)
