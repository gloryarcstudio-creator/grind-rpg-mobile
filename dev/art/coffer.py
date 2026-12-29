"""Сундуки: дощатый ларь (hoard) и лаковый сундук элиты (elite), у каждого крышка отдельно (ось петель в нуле), и золото внутри (hoard_loot).
Доски с волокном и тёмными швами, оковка с выпуклыми краями и заклёпками, замок щитком, изнанка крышки стёганая. Металл блестит цветом по
нормали: чем точнее грань смотрит на лампу, тем светлее. coffer.py [ПАПКА] собирает все пять в env."""
from smithy import *
from props import RG,B,S
from scipy.ndimage import map_coordinates
import props,sys,os
W,D,TOP=.52,.36,.41          # полуширина, полуглубина, высота ящика: на ней петли крышки
RISE=.25                       # насколько выгнута крышка
OAK=(0x2C150A,0x6E3C1E,0x9A5C31,0xC08450,0xD9A56C);LAC=(0x120A30,0x35227E,0x5538B8,0x7D5CE0,0xB49CFF)
GOLD=(0x2C1204,0x784009,0xC27E1E,0xF2BC48,0xFFF2BC);IRON=(0x15161E,0x343A4A,0x5E6980,0x98A6BE,0xE6EEFA);RED=(0x2A0610,0x6E1022,0xA51E34,0xD8505A);TEAL=(0x06222C,0x0C4A5A,0x178094,0x5CCAD0)
def static(m,name,k=.5): s=S();s.mesh(m,k);return s.save(name)
def noise2(x,y,seed):
    q=np.random.default_rng(seed).random((48,48));x,y=np.broadcast_arrays(np.asarray(x,float)%48,np.asarray(y,float)%48);o=map_coordinates(q,[x.ravel(),y.ravel()],order=1,mode="grid-wrap").reshape(x.shape);return o if o.ndim else float(o)
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
KEY=unit((-.42,.62,.66))
swirl=lambda p:.085*np.sin(11*(p[...,0]*.55+p[...,1]*1.3+p[...,2]*.5)+.6)+.05*np.sin(27*(p[...,0]*.7+p[...,1]*.8-p[...,2]*.4))
def shine(m,cols,lo=.03,k=.60,sp=.36):
    """металл: цвет по нормали, с резким бликом и тонкой тёмной полосой под ним, как отражение земли"""
    n=m.nn if m.nn is not None else corner_normals(m.v,m.f,m.cr);h=unit(KEY+V(0,0,1));d=n@KEY;q=np.clip(lo+k*np.clip(d*.6+.42,0,1)+sp*np.clip(n@h,0,1)**26-.16*np.exp(-((n[...,1]+.12)/.13)**2)+swirl(m.v[m.f]),0,1);m.nn=n;m.cc=ramp(cols,q);m.fc=m.cc.mean(1);return m
def face(G,C,out,em=0.,wrap=False):
    """сетка точек лицом туда, куда смотрит out"""
    m=sheet(RG,G,C,B,em,wrap);z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]).sum(0)
    if z@np.asarray(out,float)<0: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1]
    return m
PR=np.array([(-1,0),(-.985,.55),(-.93,.86),(-.80,1.),(-.55,.97),(-.28,1.02),(0,.98),(.28,1.03),(.55,.98),(.80,1.),(.93,.86),(.985,.55),(1,0)])   # поперёк доски: место и высота
def wood(U,s,seed,cols):
    """цвет доски: волокна тянутся вдоль и огибают сучок, у швов и торцов темно"""
    rng=np.random.default_rng(seed);kx,ky=rng.uniform(-.8,.8)*np.abs(U).max(),rng.uniform(-.5,.5);d=np.hypot((U-kx)/.10,(s-ky)/.55);y=s*3.2+np.sign(s-ky)*1.5*np.exp(-d*d)+.5*np.sin(U*5+rng.uniform(0,6))
    g=.62*noise2(U*5+seed,y*2.3+9,seed)+.38*noise2(U*14,y*6,seed+1);t=.44+.62*(g-.5)+rng.uniform(-.07,.07)-.34*np.exp(-(d/.42)**2)+.10*(s>.2)
    c=ramp(cols,np.clip(t,0,1));k=(.40+.60*(1-st(.74,1.,np.abs(s))))*(.55+.45*(1-st(np.abs(U).max()-.05,np.abs(U).max(),np.abs(U))));return c*k[...,None]
def board(at,L,u,seed,cols,t=.022,nu=13):
    """доска: at(s) даёт точку оси доски и нормаль в месте s поперёк (-1..1), u вдоль"""
    U=np.r_[-L,-L+.012,np.linspace(-L+.05,L-.05,nu-4),L-.012,L];P=[at(s) for s in PR[:,0]];G=np.zeros((nu,len(PR),3));wv=noise2(U*4,U*0+seed,seed)-.5
    for i,x in enumerate(U):
        e=0 if i in(0,nu-1) else 1.
        for j,(p,n) in enumerate(P): G[i,j]=p+V(*u)*x+n*t*(PR[j,1]*e+(.16*wv[i] if 1<j<11 else 0))
    return face(G,wood(np.repeat(U[:,None],len(PR),1),np.repeat(PR[None,:,0],nu,0),seed,cols),np.mean([n for _,n in P],0))
def flat(c,v,n,h): c,v,n=V(*c),V(*v),V(*n);return lambda s:(c+v*h*s,n)
def moulding(prof,w,d,cols,r=.035,z=0.,out=(0,1,0)):
    """профиль (наружу, вверх) обходит прямоугольник с круглыми углами"""
    P=[]
    for sx,sz,a in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for q in np.radians([0,30,60,90]): t=q+np.radians(a);P.append((V(sx*(w-r),0,sz*(d-r)),V(np.cos(t),0,np.sin(t))))
    G=np.array([[c+n*(r+o)+V(0,y,z) for c,n in P] for o,y in prof]);m=sheet(RG,G,np.ones((len(prof),len(P),3)),B,0,True);z_=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);c=m.v[m.f].mean(1)-V(0,np.mean([p[1] for p in prof]),z);c[:,1]=0
    if (z_*c).sum()<0: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1]
    m.nn=corner_normals(m.v,m.f,np.full(len(m.f),52.));return shine(m,cols)
SP=np.array([(-1,-.6),(-1,.72),(-.93,1.),(-.80,1.),(-.70,.62),(0,.50),(.70,.62),(.80,1.),(.93,1.),(1,.72),(1,-.6)])
def strap(P,N,x,hw,t,cols):
    """полоса железа с валиками по краям вдоль точек P, N нормали, x поперёк"""
    G=np.array([[p+V(*x)*hw*a+n*t*h for a,h in SP] for p,n in zip(P,N)]);m=face(G,np.ones(G.shape),np.mean(N,0));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),50.));return shine(m,cols)
def dome(c,n,r,cols,k=7,h=.75,em=None):
    """заклёпка или гвоздик"""
    c,n=V(*c),unit(n);m=loft(RG,[ring(c+n*r*h*y,r*q,k,n) for y,q in((-.3,1.08),(.25,1.),(.72,.68),(1.,.18))],0xFFFFFF,B,crease=80);m.nn=corner_normals(m.v,m.f,m.cr);return shine(m,cols)
def gem(c,ax,r,col,k=8,h=.55,em=.42):
    """гранёный камень: площадка, верх, поясок; грани светлые и тёмные через одну, поэтому он играет и без отражений"""
    c,ax=V(*c),unit(ax);t0=ring(c+ax*r*h,r*.58,k,ax,np.pi/k);t1=ring(c+ax*r*h*.42,r*.94,k,ax);t2=ring(c-ax*r*.05,r,k,ax);t3=ring(c-ax*r*.5,r*.6,k,ax);m=loft(RG,[t3,t2,t1,t0],col,B,em=em,crease=4);n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    q=np.clip(n@KEY,0,1);j=np.arange(len(m.f))%2;C=hexc(col);f=(.42+.78*q+.22*j)[:,None];m.fc=np.clip(C*f+np.clip(q-.70,0,1)[:,None]*.85+.02,0,1);m.cc=None;return m
def spike(c,ax,L,r,col,k=6,em=.5):
    """кристалл стоймя: призма с остриём"""
    c,ax=V(*c),unit(ax);m=loft(RG,[ring(c+ax*L*y,r*q,k,ax,.3) for y,q in((-.1,.72),(.12,1.),(.60,.90),(1.,.02))],col,B,em=em,crease=4);n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;q=np.clip(n@KEY,0,1);y=(m.v[m.f].mean(1)-c)@ax/L
    m.fc=np.clip(hexc(col)*(.40+.72*q+.40*y)[:,None]+np.clip(q-.68,0,1)[:,None]*.75,0,1);return m
def shield(c,k,cols,z=V(0,0,1),t=.030):
    """щиток замка: плоский верх, острый низ, валик по краю"""
    a=[(-1,.80),(-.5,.86),(0,.98),(.5,.86),(1,.80),(1.04,.35),(1.,-.10),(.80,-.52),(.42,-.86),(0,-1.08),(-.42,-.86),(-.80,-.52),(-1.,-.10),(-1.04,.35)];c=V(*c);y=V(0,1,0);x=np.cross(y,z)
    G=np.array([[c+x*p*k*.78*q+y*w*k*q+z*t*h for p,w in a] for q,h in((1.02,-.8),(1.02,.55),(.96,1.),(.86,1.),(.80,.62),(.4,.80),(.02,.86))]);m=face(G,np.ones(G.shape),z,wrap=True);m.nn=corner_normals(m.v,m.f,np.full(len(m.f),46.));o=[shine(m,cols)]
    return o,lambda p,w,h=0:c+x*p*k+y*w*k+z*(t*.8+h)
def keyhole(at,k,cols):
    o=[];z=V(0,0,1);r=.24*k
    m=loft(RG,[ring(at(0,.14)+z*h,r*q,12,z) for q,h in((1.5,-.004),(1.5,.007),(1.22,.011),(1.0,.004))],0xFFFFFF,B,crease=40);m.nn=corner_normals(m.v,m.f,m.cr);o.append(shine(m,cols))
    o.append(loft(RG,[ring(at(0,.14)+z*h,r,12,z) for h in(-.01,.0065)],0x0E0808,B));q=[at(-.10,.10,.006),at(.10,.10,.006),at(.20,-.40,.006),at(-.20,-.40,.006)];o.append(loft(RG,[np.array(q)-z*.012,np.array(q)+z*.001],0x0E0808,B));return o
def coil(P,r,cols,k=6): m=rod(RG,smoothc(P,4),np.r_[r*.35,np.full(4*(len(P)-1)-1,r),r*.35],0xFFFFFF,B,k,crease=80);m.nn=corner_normals(m.v,m.f,m.cr);return shine(m,cols)
def smoothc(P,n):
    P=np.asarray(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(n): t=j/n;o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
SX=.315  # где идут полосы
def chest(rich=0):
    o=[];wd,met,trim=(LAC,GOLD,GOLD) if rich else (OAK,GOLD,GOLD);h=.105
    for i in range(3):
        y=.092+i*h
        for z in(1,-1): o.append(board(flat((0,y,z*(D-.022)),(0,1,0),(0,0,z),h/2),W-.02,(1,0,0),11+i*7+(z<0)*50,wd,nu=14 if z>0 else 7))
        for x in(1,-1): o.append(board(flat((x*(W-.022),y,0),(0,1,0),(x,0,0),h/2),D-.02,(0,0,1),31+i*7+(x<0)*50,wd,nu=9))
    # цоколь и верхний пояс
    o.append(moulding([(-.03,.0),(.030,.0),(.040,.010),(.040,.030),(.030,.042),(.020,.048),(.018,.062),(-.004,.070)],W,D,met));o.append(moulding([(-.006,.350),(.014,.356),(.020,.366),(.034,.374),(.040,.386),(.034,.398),(.016,.404),(-.040,.404),(-.050,.396),(-.052,.34)],W,D,met))
    # полосы спереди и сзади, угольники
    ys=np.linspace(.058,.362,5)
    for s in(-1,1):
        for z in(1,-1):
            o.append(strap([V(s*SX,y,z*(D+.004)) for y in ys],[V(0,0,z)]*5,(1,0,0),.050,.020,trim))
            if not rich or z<0: o+=[dome((s*SX,y,z*(D+.015)),(0,0,z),.0165,met) for y in((.115,.21,.305) if z>0 else (.21,))]
            q=[(W-.105,D+.003),(W-.05,D+.008),(W+.002,D+.006),(W+.006,D+.002),(W+.008,D-.05),(W+.003,D-.105)];n=[(0,1),(0,1),(.45,.9),(.9,.45),(1,0),(1,0)]
            G=np.array([[V(s*(a[0]+m[0]*e),y,z*(a[1]+m[1]*e)) for a,m,e in[(q[0],n[0],-.012),(q[0],n[0],.010),(q[0],n[0],.013)]+[((a[0]-.018*(i==0),a[1]-.018*(i==5)),m,.008) for i,(a,m) in enumerate(zip(q,n))][1:5]+[(q[5],n[5],.013),(q[5],n[5],.010),(q[5],n[5],-.012)]] for y in(.060,.36)]);m=face(G,np.ones(G.shape),(s,0,z));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),50.));o.append(shine(m,trim))
            for y in(.11,.31): o.append(dome((s*(W-.058),y,z*(D+.014)),(0,0,z),.0135,met));o.append(dome((s*(W+.014),y,z*(D-.058)),(s,0,0),.0135,met))
    # ручки по бокам, ножки
    for s in(-1,1):
        x=W+.012;o.append(coil([(s*(x+.004),.25,-.105),(s*(x+.034),.215,-.10),(s*(x+.046),.165,-.06),(s*(x+.048),.150,0),(s*(x+.046),.165,.06),(s*(x+.034),.215,.10),(s*(x+.004),.25,.105)],.0155,met if rich else IRON))
        for z in(-1,1): o.append(dome((s*(W+.006),.25,z*.105),(s,0,0),.032,met,9,.6))
        for z in(-1,1):
            m=lathe_((s*(W-.035),0,z*(D-.035)),[(-.052,.034),(-.046,.050),(-.028,.060),(-.006,.052),(.006,.040)],10);o.append(shine(m,met))
    o.append(loft(RG,[np.array([V(x,y,z) for x,z in((-W+.05,-D+.05),(W-.05,-D+.05),(W-.05,D-.05),(-W+.05,D-.05))]) for y in(.33,.372)],0x8A5014,B))
    if rich:
        for s in(-1,1):
            for y in(.115,.305): o.append(gem((s*SX,y,D+.018),(0,0,1),.030,0xFF4660));o.append(dome((s*SX,y,D+.010),(0,0,1),.040,met,10,.35))
            o.append(gem((s*SX,.21,D+.018),(0,0,1),.036,0x58E4FF));o.append(dome((s*SX,.21,D+.010),(0,0,1),.047,met,10,.35))
            z=D+.012;P=[(s*.225,.10,z),(s*.180,.085,z+.004),(s*.150,.125,z+.004),(s*.185,.165,z+.004),(s*.215,.215,z+.004),(s*.180,.265,z+.004),(s*.140,.240,z+.004),(s*.155,.205,z+.004)];o.append(coil(P,.0095,met,5));o.append(coil([(s*.215,.215,z+.002),(s*.235,.27,z+.004),(s*.222,.325,z)],.0085,met,5));o.append(dome((s*.150,.150,z),(0,0,1),.014,met,7))
    return M.join(o)
def lathe_(c,prof,n):
    c=V(*c);m=loft(RG,[ring(c+V(0,y,0),q,n) for y,q in prof],0xFFFFFF,B,crease=70);m.nn=corner_normals(m.v,m.f,m.cr);return m
def arc(t,k=0.): p=V(0,np.sin(t)*RISE,D+np.cos(t)*D);n=unit((0,np.sin(t)/RISE,np.cos(t)/D));return p+n*k,n
def lid(rich=0):
    o=[];wd,met=(LAC,GOLD) if rich else (OAK,GOLD);T0=.16;n=7;E_=np.linspace(T0,np.pi-T0,n+1)
    for i in range(n):
        a,b=E_[i],E_[i+1];o.append(board(lambda s,a=a,b=b:arc((a+b)/2+(a-b)/2*s,-.018),W-.03,(1,0,0),61+i*5,wd,t=.020,nu=14 if i<5 else 7))
    ts=np.linspace(.05,np.pi-.05,17)
    for s in(-1,1):
        for x,hw,t in((W-.055,.058,.024),(SX,.050,.020)):
            if x==SX: o.append(strap([arc(q,.004)[0]+V(s*x,0,0) for q in ts],[arc(q)[1] for q in ts],(1,0,0),hw,t,met))
            else:
                G=np.array([[arc(q,k)[0]+V(s*(x+e),0,0) for e,k in((-.060,-.01),(-.060,.014),(-.055,.022),(-.044,.022),(-.036,.012),(.030,.012),(.040,.024),(.052,.024),(.060,.014),(.062,-.03),(.050,-.045))] for q in ts]);m=face(G,np.ones(G.shape),(0,1,0));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),50.));o.append(shine(m,met))
            for q in((.42,1.0,1.57) if not rich or x!=SX else ()): p,m=arc(q,.012);o.append(dome(p+V(s*(x-.004),0,0),m,.0165,met))
        # торец: дощатая луна
        G=np.array([[V(s*(W-.028),.0,D)+(arc(q,-.02)[0]-V(0,0,D))*k for q in np.linspace(0,np.pi,13)] for k in(.02,.35,.65,.97)]);y=G[...,1];o.append(face(G,wood(G[...,2]-D,np.sin(y/RISE*9.5),88,wd)*1.0,(s,0,0)))
    o.append(moulding([(-.010,.060),(.014,.052),(.018,.040),(.034,.032),(.040,.018),(.034,.004),(.018,.0),(-.044,.0),(-.052,.010)],W,D,met,z=D))
    # изнанка: стёганый бархат с золотыми гвоздиками
    v=TEAL if rich else RED;X=np.linspace(-W+.045,W-.045,33);Q=np.linspace(0,np.pi,23);G=np.zeros((33,23,3));C=np.zeros((33,23,3));ku,kv=np.pi*4/(W*2-.1),4.
    for i,x in enumerate(X):
        for j,q in enumerate(Q): f=np.abs(np.sin(x*ku+q*kv))*np.abs(np.sin(x*ku-q*kv));e=f**.55*min(1,np.sin(q)*4,(W-.045-abs(x))/.05);p,m=arc(q,-.030-.020*min(1,np.sin(q)*4)-.030*e);G[i,j]=p+V(x,.0,0);C[i,j]=ramp(v,np.array(.10+.72*e))*(.66+.34*np.sin(q))
    o.append(face(G,C,(0,-1,0)))
    for s in(-1,1): G=np.array([[V(s*(W-.05),0,D)+(arc(q,-.045)[0]-V(0,0,D))*k for q in np.linspace(0,np.pi,11)] for k in(.02,.5,1.)]);o.append(face(G,np.tile(ramp(v,np.array(.34)),(3,11,1)),(-s,0,0)))
    for i in range(-3,4):
        for j in(1,2,3):
            x=(i*np.pi/ku)+(np.pi/ku/2 if j%2 else 0);q=j*np.pi/4
            if abs(x)<W-.08: p,m=arc(q,-.052);o.append(dome(p+V(x,0,0),-m,.013,GOLD,6))
    # замок щитком и петля под ним
    p=V(0,-.005,2*D+.028);sh,at=shield(p,.105 if not rich else .115,met);o+=sh+keyhole(at,.105,met);o.append(strap([V(0,.05,2*D+.012),V(0,.115,2*D-.002),V(0,.175,2*D-.055)],[V(0,.1,1),V(0,.35,1),V(0,.8,.7)],(1,0,0),.040,.018,met))
    if rich:
        o.append(gem(p+V(0,.076,.030),(0,0,1),.026,0x58E4FF));top=RISE
        # гребень: оправы и пять кристаллов, средний выше
        o.append(strap([V(x,top+.004,D) for x in np.linspace(-.40,.40,9)],[V(0,1,0)]*9,(0,0,1),.050,.020,met))
        for x,L,r,c in((0,.150,.044,0x58E4FF),(-.155,.100,.034,0xFF4660),(.155,.100,.034,0xFF4660),(-.300,.070,.027,0xFFB02E),(.300,.070,.027,0xFFB02E)):
            m=lathe_((x,top+.004,D),[(0,r*1.45),(.016,r*1.5),(.026,r*1.15),(.034,r*1.22),(.044,r*1.02)],10);o.append(shine(m,met));o.append(spike((x,top+.030,D),(0,1,0),L,r,c))
            for a in range(4): q=a*np.pi/2+.4;e=V(np.cos(q),0,np.sin(q));b=V(x,top+.034,D);o.append(coil([b+e*r*1.15,b+e*r*1.28+V(0,L*.22,0),b+e*r*1.0+V(0,L*.42,0)],.0075,met,5))
        for s in(-1,1):
            for q in(.55,1.05): p,m=arc(q,.014);o.append(gem(p+V(s*SX,0,0),m,.028,0xFF4660));o.append(dome(p+V(s*SX,0,0)-m*.006,m,.038,met,10,.35))
    return M.join(o)
def coin(c,n,r,rng):
    n=unit(n);m=loft(RG,[ring(V(*c)+n*r*y,r*q,9,n,rng.uniform(0,1)) for y,q in((0,1.),(.17,1.),(.20,.94),(.20,.80),(.13,.74))],0xFFFFFF,B,crease=30);m.nn=corner_normals(m.v,m.f,m.cr);return shine(m,(0x5E2E05,0xA8640F,0xD8921F,0xF6C450,0xFFF0B4),.08,.58,.40)
def loot():
    """горка монет, кубок, нитка жемчуга и камни"""
    rng=np.random.default_rng(5);w,d=W-.055,D-.055;hill=lambda x,z:.394+.115*np.clip(1-(x/w)**2-(z/d)**2,0,1)**.6;o=[];K,n=9,26;A=np.linspace(0,2*np.pi,n,endpoint=False);G=np.zeros((K,n,3))
    for i,q in enumerate(np.linspace(.02,1,K)):
        for j,a in enumerate(A): e=(np.abs(np.cos(a))**4+np.abs(np.sin(a))**4)**-.25;x,z=w*q*np.cos(a)*e,d*q*np.sin(a)*e;x,z=np.clip(x,-w,w),np.clip(z,-d,d);G[i,j]=(x,hill(x*.8,z*.8)+.018*(noise2(x*60,z*60,7)-.5)-.01,z)
    g=noise2(G[...,0]*70,G[...,2]*70,9);o.append(face(G,ramp((0x3E1C05,0x8A4E10,0xC08022,0xECB848),.05+.72*g),(0,1,0),wrap=True))
    pts=[]
    for _ in range(4000):
        x,z=rng.uniform(-w+.03,w-.03),rng.uniform(-d+.03,d-.02)
        if all((x-a)**2+(z-b)**2>.062**2 for a,b in pts): pts.append((x,z))
        if len(pts)>=58: break
    for x,z in pts:
        y=hill(x*.8,z*.8);e=.01;nn=V(-(hill((x+e)*.8,z*.8)-y)/e,1,-(hill(x*.8,(z+e)*.8)-y)/e)+rng.normal(size=3)*.42;o.append(coin((x,y+.004+.012*rng.random(),z),nn,rng.uniform(.046,.056),rng))
    for x,z,r,c in((-.20,.16,.060,0x3FB4FF),(.24,.12,.054,0xFF3C56),(.05,.24,.044,0x4BE08A),(-.36,.04,.040,0xC77BFF),(.38,-.04,.040,0xFFA42E),(-.05,.05,.048,0xFF3C56)): o.append(gem((x,hill(x*.8,z*.8)+.034,z),V(rng.uniform(-.4,.4),1,rng.uniform(.1,.7)),r,c,h=.62))
    q=R.from_euler('zx',(38,-14),degrees=True);m=lathe_((0,0,0),[(0,.060),(.010,.062),(.020,.030),(.036,.016),(.070,.014),(.080,.022),(.090,.014),(.105,.030),(.130,.060),(.170,.070),(.215,.066),(.215,.058),(.150,.052)],12);m.v=q.apply(m.v)+V(.13,hill(.1,-.05)-.012,-.06);m.nn=corner_normals(m.v,m.f,m.cr);o.append(shine(m,GOLD))
    P=smoothc([(-.42,.0,.18),(-.30,.0,.27),(-.10,.0,.22),(.02,.0,.15),(.14,.0,.20),(.30,.0,.25)],7)
    for x,_,z in P[::1]: m=loft(RG,[ring((x,hill(x*.8,z*.8)+.022+y*.016,z),.016*q,7) for y,q in((-.9,.4),(-.3,.95),(.35,.92),(.95,.2))],0xFFFFFF,B,crease=80,em=.15);m.nn=corner_normals(m.v,m.f,m.cr);o.append(shine(m,(0x8A8098,0xD8CCD8,0xFFF6F0,0xFFFFFF),.3,.6,.4))
    return M.join(o)
ALL=dict(hoard=(chest,0),hoard_lid=(lid,0),elite=(chest,1),elite_lid=(lid,1),hoard_loot=(loot,))
def one(n): f,*a=ALL[n];return static(f(*a),n,.42)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    if len(sys.argv)>1: props.OUT=sys.argv[1];os.makedirs(props.OUT+'/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in ALL]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1200:])
