"""Что герой надевает с каждой звездой: наплечники, украшенное оружие, знак на плаще, венец и крылья легенды.
Файлы env/star_ГЕРОЙ_ЗВЕЗДА лежат в осях всей модели, а не кости. На какую кость их вешать, сказано в таблице WHERE, такая же есть в игре (Models.StarBones).
stars.py [имена] собирает файлы, stars.py look ПАПКА [имена] собирает героев со звёздами целиком, чтобы посмотреть через view.js."""
import hero_defs as HERO
import os,sys
from concurrent.futures import ProcessPoolExecutor
import polish as PL
from dead import *
import make_heroes as MH,desert as DE,fire as FI,dead as DD,raven
from graves import skull0
import plates,weapons,wings,regalia
HEROES='iskra lisa veresk grom klyk sever yara vikhr zola bulat mara voron'.split()
# звёздочка: левая или правая кость по стороне точки, пусто: вес берётся у ближайшей точки самого героя
WHERE={1:'Shoulder.*',2:'Wrist.R',3:'',4:'Head',5:'Chest'}
OWN={('iskra',2):'LowerArm.*',('iskra',4):'Chest',('lisa',2):'Wrist.L',('lisa',5):'Body',('vikhr',2):'Wrist.*'}
def where(h,n): return OWN.get((h,n),WHERE[n])
def both(f): return [x for s in(1,-1) for x in flatl([f(s,'.L' if s>0 else '.R')])]
def gl(ms,k=1.):
    for m in flatl([ms]): m.em[:]=k
    return ms
# ---------- плоские узоры на плаще: x вправо, y вверх, высота узора идёт в -z, потом узор ложится на ткань ----------
def rib(P,W,col,h=.016,em=0,edge=None):
    """полоса с гребнем посередине вдоль ломаной"""
    P=np.array(P,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.c_[-d[:,1],d[:,0]];W=np.broadcast_to(W,len(P));v=[];f=[]
    for p,q,w in zip(P,n,W): v+=[(*(p-q*w),0),(*p,-h*min(1,w/.012)),(*(p+q*w),0)]
    for i in range(len(P)-1):
        for k in(0,1): a=i*3+k;f+=[[a,a+1,a+4],[a,a+4,a+3]]
    return face(v,f,[edge or col if (i//2)%2 else col for i in range(len(f))],em)
def disk(c,r,col,h=.018,n=14,em=0,hole=0.):
    a=np.arange(n)*2*np.pi/n;C=np.array([*c,0.]);R_=lambda k,z:[tuple(C+V(np.cos(t)*k,np.sin(t)*k,-z)) for t in a]
    v=R_(r,0)+R_(r*.86,h)+(R_(hole,h) if hole else [tuple(C+V(0,0,-h*1.15))]);f=[]
    for i in range(n):
        j=(i+1)%n;f+=[[i,j,n+j],[i,n+j,n+i]];f+=[[n+i,n+j,2*n+j],[n+i,2*n+j,2*n+i]] if hole else [[n+i,n+j,2*n]]
    return face(v,f,[col]*len(f),em)
def face(v,f,c,em):
    v=np.array(v,float);f=np.array(f);t=v[f];k=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>0;f[k]=f[k][:,::-1]    # наружу, к -z
    return M(v,f,np.array([hexc(x) for x in c]),wrow(RG,len(v),B),np.full(len(f),float(em)),14)
def moved(m,at,turn=0,k=1.): m.v=E(0,0,turn).apply(m.v*k)+V(*at,0);return m
def leafy(L,w,col,at=(0,0),turn=0,em=0,h=.02,edge=None): return moved(rib([(0,0),(0,L*.2),(0,L*.5),(0,L*.8),(0,L)],[w*.25,w*.85,w,w*.5,.001],col,h,em,edge),at,turn)
def onto(ms,body,H,y,gap=.010):
    """кладёт узор с серединой на высоте y на плащ: глубину берёт у ткани"""
    m=M.join(flatl([ms]));i=[H.i(b) for b in('Cape1','Cape2','Cape3')];cl=body.w[:,i].sum(1)[body.f].min(1)>(.12 if y>1.2 else .3)
    T=trimesh.Trimesh(body.v,body.f[cl],process=False);p=m.v+V(0,y,0);o=np.c_[p[:,0],p[:,1],np.full(len(p),-3.)];hit,ray,_=T.ray.intersects_location(o,np.tile([0,0,1.],(len(o),1)));z=np.full(len(p),np.nan)
    for q,r_ in zip(hit,ray): z[r_]=np.nanmin([z[r_],q[2]])
    if np.isnan(z).any(): ok=~np.isnan(z);assert ok.sum()>len(z)*.6,'узор мимо плаща';z[~ok]=[z[ok][np.argmin(((p[ok][:,:2]-q[:2])**2).sum(1))] for q in p[~ok]]
    m.v=np.c_[p[:,:2],z+m.v[:,2]-gap];return m
# ---------- общие детали ----------
def plate(H,s,sd,col,trim,r=.125,at=(.215,1.505),tilt=22,flat=.62):
    """выпуклая пластина на плече с каймой"""
    x,y=at;q=E(0,0,-s*tilt);n=16;a=np.arange(n)*2*np.pi/n;R_=lambda k,h:q.apply(np.c_[np.cos(a)*r*k*.92,np.full(n,h),np.sin(a)*r*k*1.08])+V(s*x,y,.006)
    return [loft(H,[R_(1.0,-.030),R_(1.02,0),R_(.86,r*flat*.55),R_(.52,r*flat*.9),R_(.08,r*flat)],col,'Shoulder'+sd,crease=34),loft(H,[R_(.99,-.044),R_(1.10,-.038),R_(1.10,-.012),R_(1.0,.004)],trim,'Shoulder'+sd,cap=False,crease=20)]
def horn(H,pts,r,cols,b,n=9,em=0): k=np.linspace(1,0,len(pts))**.8;return rod(H,pts,[max(.0015,r*q) for q in k],list(cols),b,n,em=em,crease=60)
def fan(n,a0,a1,f): return [f(i,i/(n-1),V(np.cos(t),np.sin(t),0)) for i,t in enumerate(np.radians(np.linspace(a0,a1,n)))]
def web(H,s,b,root,tips,col,rim,claw,low=.55):
    """перепончатое крыло: пальцы из точки root, между ними перепонка с провисшим краем"""
    root=V(*root);T=[V(*t) for t in tips];o=[];v=[];f=[];c=[]
    for t in T: m=(root+t)/2+V(0,.035,-.02);o+=[rod(H,[root,m,t],[.024,.017,.006],rim,b,5,crease=24),rod(H,[t,t+(t-root)/np.linalg.norm(t-root)*.07],[.013,.001],claw,b,4)]
    for a,e in zip(T,T[1:]):
        K=4;P=[root+(a-root)*.98,root+(e-root)*.98];mid=root+((a+e)/2-root)*(low+.16);edge=[P[0]*(1-u)**2+2*u*(1-u)*(2*mid-(P[0]+P[1])/2)+P[1]*u*u for u in np.linspace(0,1,K+1)];k=len(v);v+=[root]+edge
        for i in range(K): f+=[[k,k+1+i,k+2+i],[k,k+2+i,k+1+i]];c+=[hexc(col)*(1.06 if i%2 else .92)]*2
    v=np.array(v);o.append(M(v,f,np.clip(np.array(c),0,1),wrow(H,len(v),b),None,8));return o
# ---------- герои: функция возвращает кусок для каждой из пяти звёзд ----------
FL=(0xFF5A14,0xFF9A2A,0xFFE9A8);GD,GD2,PALEG=0xF0B63C,0xC98A2A,0xFFE6A0
def iskra(H,body,n):
    """Искра: пламя и золото"""
    if n==1: return plates.make(H,'iskra')
    if n==2: return plates.make(H,'iskra2')
    if n==3: return onto([rib([(np.sin(t)*.125,np.cos(t)*.125) for t in np.linspace(.5,2*np.pi-.5,20)],.013,GD,.014),leafy(.23,.052,0xFF8A22,(0,-.085),0,1,.024,0xFFC24A),leafy(.15,.034,0xFF6A1A,(-.045,-.08),20,1,.020),leafy(.15,.034,0xFF6A1A,(.045,-.08),-20,1,.020)],body,H,.92)
    if n==4: return regalia.make(H,'iskra')
    return wings.make(H,'iskra')
def lisa(H,body,n):
    """Лиса: листва, золото и хвосты"""
    G1,G2,G3=0x3E7A3C,0x67B04E,0xBFE36A;fox,tip=0xE77E2E,0xFBE9D2
    if n==1: return plates.make(H,'lisa')
    if n==2: return weapons.make(H,'longbow2','.L')
    if n==5: return wings.make(H,'lisa')
    if n==3:
        gold=False;o=[];L=((-62,.80),(-38,.98),(-14,1.10),(14,1.10),(38,.98),(62,.80)) if gold else ((-30,.62),(30,.62));c1,c2=(GD,0xFFF2C4) if gold else (fox,tip)
        for k,(a,l) in enumerate(L):
            d=E(0,0,-a).apply(V(0,1,0)) if gold else E(0,0,a).apply(V(0,-1,0));w=np.cross(d,V(0,0,1))*(1 if a>0 else -1);z0=-.30 if gold else -.20;P=[V(d[0]*.05,1.0,z0),V(0,1.0,z0)+d*l*.35+w*.05+V(0,0,-.05),V(0,1.0,z0)+d*l*.70+w*.03+V(0,0,-.07),V(0,1.0,z0)+d*l*.88-w*.01+V(0,0,-.06),V(0,1.0,z0)+d*l*1.0-w*.06+V(0,0,-.05)]
            o+=[sculpt(H,[cone(P[0],P[1],.028,.074,c1,'Body',k=.05),cone(P[1],P[2],.074,.082,c1,'Body',k=.05),cone(P[2],P[3],.080,.050,c2,'Body',k=.03),cone(P[3],P[4],.048,.004,c2,'Body',k=.03)],.024,190,noise=.005,nf=22)]
            if gold: k_=o[-1];k_.em[np.abs(k_.fc-hexc(c2)).sum(1)<.25]=.8
        return o
    if n==4: return regalia.make(H,'lisa')
def veresk(H,body,n):
    """Вереск: луна, мотыльки и мятный свет"""
    MN,PU,PU2,LI=0x7BF2A8,0x6B3E92,0x9A64C8,0xE6FFEA
    def moon(c,r,X,Y,b,col=GD,w=.040,a=2.25,m=13): Q=np.linspace(-a,a,m);return rod(H,[V(*c)+X*np.sin(q)*r-Y*np.cos(q)*r for q in Q],[max(.002,w*np.cos(q/a*np.pi/2)) for q in Q],col,b,5,crease=26)
    if n==1: return plates.make(H,'veresk')
    if n==2: return weapons.make(H,'branch2')
    if n==3: return onto([rib([(np.sin(q)*.115-.02,np.cos(q)*.115) for q in np.linspace(.75,2*np.pi-.75,18)],[max(.002,.036*np.sin(t*np.pi)) for t in np.linspace(0,1,18)],GD,.022,0,PALEG)]+[leafy(L,.020,MN,(.045,.0),a,1,.018) for a,L in((0,.070),(90,.050),(180,.070),(270,.050))]+[disk((-.10,-.165),.013,MN,.012,8,1),disk((.10,.165),.013,MN,.012,8,1)],body,H,.98)
    if n==4: return regalia.make(H,'veresk')
    return wings.make(H,'veresk')
def grom(H,body,n):
    """Гром: молнии и барабаны бури"""
    ST,ST2,BL,LT=0xAEB7C6,0x6E7A8E,0x3E7CB8,0x9FE8FF
    bolt=lambda c,X,Y,k,b,w=.030:[blade(H,V(*c)+X*.030*k+Y*.13*k,-Y-X*.42,X,.17*k,w*k,.012,LT,0xF2FEFF,b,em=1,tip=.35),blade(H,V(*c)-X*.030*k-Y*.13*k,Y+X*.42,X,.17*k,w*k,.012,LT,0xF2FEFF,b,em=1,tip=.35)]
    if n==1: return plates.make(H,'grom')
    if n==2: return weapons.make(H,'stormmaul2')
    if n==3: return onto([disk((0,0),.150,GD,.012,18,0,.118),rib([(.055,.165),(-.035,.015),(.030,.005),(-.050,-.170)],[.004,.036,.036,.002],LT,.026,1)]+[leafy(.055,.020,GD,(np.sin(t)*.145,np.cos(t)*.145),-np.degrees(t),0,.016) for t in np.arange(8)*np.pi/4+.39],body,H,1.0)
    if n==4: return regalia.make(H,'grom')
    return wings.make(H,'grom')
def disc3(H,c,ax,r,col,b,em=0,h=.012): return rod(H,[c,c+ax*h],[r,r*.86],col,b,10,em=em,crease=30)
def klyk(H,body,n):
    """Клык: кость, красная кожа и перепончатые крылья"""
    RD,RD2,DK,BO,BO2,EY=0x9A2A34,0x5E1A24,0x2A1E22,0xF1E6CF,0xCDBD9C,0xFF4A3A
    if n==1: return plates.make(H,'klyk')
    if n==2: return weapons.make(H,'crossbow2')
    if n==3: return onto([rib([(x-.030,.15-.02*abs(k)),(x+.004,.05),(x+.010,-.05),(x-.012,-.16+.03*abs(k))],[.002,.024,.022,.002],EY,.022,.85) for k,x in((-1,-.075),(0,0),(1,.075))]+[rib([(-.125,.115),(-.135,0),(-.095,-.125)],[.003,.013,.003],BO,.012),rib([(.125,.115),(.135,0),(.095,-.125)],[.003,.013,.003],BO,.012)],body,H,.82)
    if n==4: return regalia.make(H,'klyk')
    return wings.make(H,'klyk')
def sever(H,body,n):
    """Север: лёд и снежные узоры"""
    IC,IC2,LT,WH=0x2F9BC1,0x7FD4EE,0xBDF6FF,0xF4FDFF
    if n==1: return plates.make(H,'sever')
    if n==2: return weapons.make(H,'frostaff2')
    if n==3:
        o=[disk((0,0),.030,WH,.020,6,1)]
        for k in range(6): a=k*60;o+=[leafy(.175,.017,LT,(0,0),a,1,.020)]+[moved(rib([(0,0),(q*.040,.045)],[.011,.003],WH,.016,1),tuple(E(0,0,a).apply(V(0,h,0))[:2]),a) for q in(-1,1) for h in(.070,.115)]
        return onto(o,body,H,.92)
    if n==4: return regalia.make(H,'sever')
    return wings.make(H,'sever')
def yara(H,body,n):
    """Яра: солнце, перья и бирюза"""
    TQ,TQ2,CR,OR=0x159086,0x3CF0D0,0xF6EAD0,0xE8622E
    if n==1: return plates.make(H,'yara')
    if n==2: return weapons.make(H,'leafspear2')
    if n==3: return onto([disk((0,0),.070,GD,.022,16),disk((0,0),.038,TQ2,.030,10,1)]+[leafy(.105 if k%2 else .070,.020,(GD,PALEG)[k%2],(-np.sin(t)*.078,np.cos(t)*.078),np.degrees(t),0,.016) for k in range(12) for t in[k*np.pi/6]],body,H,.92)
    if n==4: return regalia.make(H,'yara')
    return wings.make(H,'yara')
def vikhr(H,body,n):
    """Вихрь: ветер, сапфиры и кольца"""
    IN,IN2,SA,CR=0x3A4FA8,0x5F7CE0,0x59B8FF,0xF1E3C2
    curl=lambda c,X,Y,r,t0,b,col,w=.022,em=.8,m=12,tn=4.4:rod(H,[V(*c)+(X*np.cos(t0+t)+Y*np.sin(t0+t))*r*(1-.16*t) for t in np.linspace(0,tn,m)],[max(.002,w*np.sin(min(1,u*1.25+.04)*np.pi*.8+.3)*(1-.5*u)) for u in np.linspace(0,1,m)],col,b,4,em=em,crease=20)
    if n==1: return plates.make(H,'vikhr')
    if n==2: return [weapons.make(H,'chakram2',sd,'Hold'+sd,up=.17) for sd in('.R','.L')]
    if n==3: return onto([moved(rib([(np.cos(t)*r_,np.sin(t)*r_) for t in np.linspace(0,3.6,14) for r_ in[.150*(1-.22*t)]],[max(.002,.026*np.sin(min(1,u+.06)*np.pi*.9)) for u in np.linspace(0,1,14)],(SA,0xD9F0FF,SA)[k],.020,.9),(0,0),k*120) for k in range(3)]+[disk((0,0),.022,GD,.024,10)],body,H,.86)
    if n==4: return regalia.make(H,'vikhr')
    return wings.make(H,'vikhr')
def zola(H,body,n):
    """Зола: лава и кольцо огня"""
    IR,OB=0x3A343C,0x241C24
    if n==1: return plates.make(H,'zola')
    if n==2: return weapons.make(H,'brazier2')
    if n==3: return onto([leafy(.170,.034,HOT if k%2 else LAVA,(0,0),k*72,1,.022,SUN) for k in range(5)]+[leafy(.085,.018,0xFFF0B0,(0,0),k*72+36,1,.026) for k in range(5)]+[disk((0,0),.026,0xFFF0B0,.030,8,1)],body,H,.66)
    if n==4: return regalia.make(H,'zola')
    return wings.make(H,'zola')
def bulat(H,body,n):
    """Булат: дракон"""
    RD,RD2,DK,BO=0x9A2C20,0x7E241C,0x3A2A32,0xEBDCB8
    if n==1: return plates.make(H,'bulat')
    if n==2: return weapons.make(H,'embersword2')
    if n==3: return onto([rib([(np.cos(t)*.19,np.sin(t)*.095) for t in np.linspace(0,2*np.pi,21)],.015,GD,.016),disk((0,0),.088,HOT,.018,16,1),leafy(.150,.024,DK,(0,-.075),0,0,.034)]+[leafy(.12,.026,GD,(s*.10*k,.070),-s*(14+16*k),0,.018) for s in(-1,1) for k in(.5,1.2)],body,H,.88)
    if n==4: return regalia.make(H,'bulat')
    return wings.make(H,'bulat')
def mara(H,body,n):
    """Мара: кость, серебро и свет душ"""
    SV,DR,SO,HO,LI=0xD8D2E6,0x5A3A86,0x8CFFE0,0x3CE0C0,0xB48CF0;SP=(0x6A4AC0,LI,0xE8D8FF)
    if n==1: return plates.make(H,'mara')
    if n==2: return weapons.make(H,'reaper2')
    if n==3:
        m=[x for x in skull0((0,0,0),1.05,0,False,260)];o=[]
        for x in m: x.v=x.v*V(1,1,.42);x.v[:,2]=np.minimum(x.v[:,2],0)-.004;o.append(x)
        o+=[disk((s*.050,.005),.024,SO,.075,8,1) for s in(-1,1)]+[rib([(s*.10,-.10),(s*.165,.0),(s*.150,.13),(s*.085,.20)],[.004,.022,.020,.002],SV,.016) for s in(-1,1)]+[leafy(.10,.022,SO,(x,.125),a,1,.018) for x,a in((-.05,14),(0,0),(.05,-14))]
        return onto(o,body,H,.86)
    if n==4: return regalia.make(H,'mara')
    return wings.make(H,'mara')
def voron(H,body,n):
    """Ворон: воронье перо, латунь и янтарный огонь"""
    NV,NV2,SH,GO,AM,AM2=0x26304E,0x161C30,0x5A7AC0,0xE8A83A,0xFFB43A,0xFFE9A8
    if n==1: return plates.make(H,'voron')
    if n==2: return weapons.make(H,'musket2')
    if n==3: return onto([disk((0,.02),.092,GO,.016,18,0,.066),disk((0,.02),.052,AM,.022,14,1)]+[leafy(L,w,c,(s*.062,.02+dy),-s*a,0,.020) for s in(-1,1) for a,L,w,dy,c in((62,.165,.024,.045,GO),(88,.180,.024,.012,0xF6E7C2),(114,.150,.022,-.020,GO))]+[leafy(L,.022,GO if a else 0xF6E7C2,(0,-.060),180+a,0,.020) for a,L in((-24,.13),(0,.17),(24,.13))],body,H,.86)
    if n==4: return regalia.make(H,'voron')
    return wings.make(H,'voron')
def bone_to(m,H,b): m.w[:]=0;m.w[:,H.i(b)]=1;return m
# ---------- сборка ----------
def base(h):
    import hero_defs as HD_;H,Sr=load();H=HD_.held(H,('.R','.L')) if h=='vikhr' else H;F=raven if h=='voron' else MH if h in('iskra','lisa','veresk','grom','klyk','sever') else DE if h in('yara','vikhr') else FI if h in('zola','bulat') else DD;m,s=getattr(F,h)(H,Sr);m=M.join([m]+HERO.HAT);S=[headscale(H,x) for x in HERO.SOLID];[L.clear() for L in(HERO.HAT,HERO.UNDER,HERO.SOLID)];return H,headscale(H,m),s,S
def piece(H,body,h,n):
    L=flatl([globals()[h](H,body,n)]);b=where(h,n)
    if any(getattr(x,'cast',0) for x in L):                          # отлитое по формулам приходит со своим светом и металлом
        A=[x for x in L if not getattr(x,'cast',0)];o=[x for x in L if getattr(x,'cast',0)];w=o[0].w
        if b=='Head':
            c=np.array((0,1.55,.01))
            for x in L: x.v=c+(x.v-c)*1.16
        if A: q=M.join(A);q.w=weights(H,body,q.v,b);o.append(PL.look(q,H,h,'star'))
        cv=np.concatenate([np.full(len(x.v),.25 if getattr(x,'cast',0) else 1.) for x in o]);m=M.join(o);m.cv=cv;m.ready=True;return m
    m=M.join(L)
    if b=='Head': c=np.array((0,1.55,.01));m.v=c+(m.v-c)*1.16        # головы у героев крупнее, см. headscale
    m.w=weights(H,body,m.v,b);return m
def done(H,body,h,n): m=piece(H,body,h,n);return m if getattr(m,'ready',0) else PL.look(m,H,h,'star')
def weights(H,body,v,b):
    w=np.zeros((len(v),len(H.names)))
    if b=='':
        from scipy.spatial import cKDTree
        return body.w[cKDTree(body.v).query(v)[1]]
    if b.endswith('*'): w[v[:,0]>0,H.i(b[:-1]+'L')]=1;w[v[:,0]<=0,H.i(b[:-1]+'R')]=1
    else: w[:,H.i(b)]=1
    return w
def job(h):
    H,body,_,_=base(h);o=[]
    for n in map(int,os.environ.get('ONLY','1 2 3 4 5').split()): m=done(H,body,h,n);s=St();s.mesh(m,.35);o.append(s.save(f'star_{h}_{n}')[1:])
    return h,o
def look(a):
    h,T=a;H,body,s,S=base(h);parts=[body]+S;o=[]
    for n in range(1,1+int(os.environ.get('UPTO',5))): parts.append(done(H,body,h,n));o.append(write_model(f'{T}/{h}{n}.bytes',H,M.join(parts),'human',2.0,s)) if n in(1,2,3,4,5) else None
    return h
if __name__=='__main__':
    import shutil
    A=sys.argv[1:]
    if A[:1]==['look']:
        T=A[1];os.makedirs(T,exist_ok=True);shutil.copy(f'{OUT}/human.anim.bytes',T)
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(look,[(h,T) for h in A[2:] or HEROES])))
    else:
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(job,A or HEROES): print(r)
