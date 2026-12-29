"""Шлемы отряда. Лепятся вокруг ещё не увеличенной головы (середина около y=1.72), потом растут вместе с ней, см. head() в gear.py.
Игрок чаще всего видит ведущего со спины, поэтому у каждого шлема своя работа и сзади: хвост, загривок, капель, платок, чешуя, хребет.
Волосы, что были бы снаружи, прячет игра: см. Tuck в Game/Models.cs."""
from make_heroes import *
import fur
from fur import unit,hue,WARM,COOL,EVEN
GOLD=0xF0B63C;HB='Head'
def flame(*a,**k):
    from titan import flame as f # titan.py сам берёт отсюда static, поэтому не наверху
    return f(*a,**k)
def ring(c,r,n=12,sy=1.,t=None,ph=0): return (np.c_[np.cos(np.arange(n)*2*np.pi/n+ph)*r,np.zeros(n),np.sin(np.arange(n)*2*np.pi/n+ph)*r*sy]@(t.as_matrix().T if t is not None else np.eye(3)))+V(*c)
def scute(p,n,d,L,W,lift,c,t,k=(.62,.95,1.12),sink=.03,round_=.35):
    """чешуйка: щиток с ребром посередине, у корня тёмная, по краю светлая"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e));A=p-n*L*.03-d*L*.12;q=lambda a,s,z=0.:A+e*L*a+x*W*s+u*W*z
    v=[q(0,-.62),q(0,.62),q(.55,1.),q(1.,0.,.10),q(.55,-1.),q(.42,0,.34)];N=[unit(u+x*s*round_) for s in(-1,1,1.6,0,-1.6,0)];C=[hue(c,k[i]*z,t) for i,z in((0,1),(0,1),(2,.94),(2,1.10),(2,.94),(1,1.05))]
    f=[[0,1,5],[1,2,5],[2,3,5],[3,4,5],[4,0,5]]
    if np.cross(v[1]-v[0],v[5]-v[0])@n<0: f=[a[::-1] for a in f]
    return v,f,[c]*5,[[N[a] for a in q_] for q_ in f],[[C[a] for a in q_] for q_ in f]
def over(H,ps,piece,L,W,lift,ok,flow,paint=None,tone=WARM,cell=.016,tris=500,gap=.42,k=(.62,.95,1.12),seed=3,n=5000,under=.70,order=None,mix=.08):
    """болванка и то, чем она обросла"""
    m=sculpt(H,ps,cell,tris,noise=0);p=fur.pelt(H,m,L,W,lift,gap,tone,seed=seed,n=n,ok=ok,flow=flow,paint=paint,piece=piece,under=under,k=k,mix=mix,order=order,stray=.10 if piece is scute else .18);return [m,p]
def tail(H,pts,rs,cols,L,W,seed=1,n=26):
    """хвост на гребне: пряди вокруг изогнутой оси"""
    rng=np.random.default_rng(seed);o=[];P_=[V(*p) for p in pts];S=np.linspace(0,1,len(P_));at=lambda u:V(*[np.interp(u,S,[p[i] for p in P_]) for i in range(3)]);r=lambda u:np.interp(u,S,rs)
    for i in range(n):
        u=(i+.5)/n*.86;a=i*2.4;d=unit(at(min(1,u+.08))-at(u));x=unit(np.cross(d,V(.2,1,.1)));y=np.cross(x,d);e=x*np.cos(a)+y*np.sin(a);l=L*rng.uniform(.8,1.2);c=hexc(cols[i%len(cols)])
        v,f,q1,q2,q3=fur.lock(at(u)+e*r(u),e,d,l,l*W,.10,c,WARM,(.60,1.,1.18));o.append(M(v,f,q1,wrow(H,4,HB),None,24,np.array(q2),np.array(q3)))
    o.append(rod(H,P_,rs,cols[0],HB,6));return o
def stud(H,p,d,r=.014,col=0xE9B84A): d=unit(V(*d));p=V(*p);return rod(H,[p-d*.004,p+d*r*.55,p+d*r*.95],[r,r*.85,r*.25],col,HB,6)
def panel(H,rows,cols,crease=24,back=None):
    """ткань или кожа из рядов точек; изнанка темнее"""
    a=np.array(rows,float);r,c=a.shape[:2];v=a.reshape(-1,3);f=[];fc=[]
    for i in range(r-1):
        for j in range(c-1):
            p=i*c+j;col=hexc(cols(i,j) if callable(cols) else cols[i%len(cols)]);f+=[[p,p+1,p+c+1],[p,p+c+1,p+c]];fc+=[col,col]
    n=len(f);f+=[q[::-1] for q in f[:n]];fc+=[(hexc(back) if back else q*.6) for q in fc[:n]];return M(v,f,fc,wrow(H,len(v),HB),None,crease)
def nape(lo,hi,y0,y1,r0,r1,n,z=.01,zk=1.12,fold=0.,m=5,wave=5.):
    """ряды точек вокруг затылка: от угла lo до hi (0 — затылок, ±90 — уши), от высоты y0 до y1"""
    A=np.radians(np.linspace(lo,hi,n));return [[V(np.sin(a)*q,y0+(y1-y0)*u,z-np.cos(a)*q*zk) for a in A for q in[(r0+(r1-r0)*u)*(1+fold*u*np.cos(a*wave))]] for u in np.linspace(0,1,m)]
# --- кожаный шлем: клёпаный купол, меховая опушка, кожаные чешуйки на затылке и красный хвост
def cap(H):
    d=E(-6,0,0);o=[];n=12;C1,C2,B1=0x9A5F36,0x8A5230,0x4E2C1C;pr=((1.735,.142,.02,1.12),(1.79,.147,.018,1.1),(1.85,.127,.012,1.1),(1.895,.080,.005,1.1),(1.915,.018,0,1.1))
    m=loft(H,[ring((0,y,z),r,n,s,d) for y,r,z,s in pr],C1,HB,cap=False,crease=30);k=np.arange(len(m.f))//2%n;m.fc[k%4<2]=hexc(C2);o.append(m)
    at=lambda q,k=1.,dy=0.:[d.apply(V(np.cos(q)*r*k,0,np.sin(q)*r*k*s))+V(0,y+dy,z) for y,r,z,s in pr]
    for i in range(3): q=np.pi/12+i*np.pi/3;a=at(q,1.02,.004);b=at(q+np.pi,1.02,.004);o.append(rod(H,a+b[::-1][1:],[.013]*4+[.018]+[.013]*4,0x6E7684,HB,5,crease=30,sy=1.)) # железные рёбра купола
    o.append(loft(H,[ring((0,1.722,.02),.150,14,1.12,d),ring((0,1.728,.02),.162,14,1.12,d),ring((0,1.768,.02),.161,14,1.12,d),ring((0,1.775,.02),.148,14,1.12,d)],[0x8E97A6,0x7A8392,0x9BA5B4],HB,cap=False,crease=26))
    for i in range(12): q=np.pi/2+i*np.pi/6;e=d.apply(V(np.cos(q),0,np.sin(q)*1.12));o.append(stud(H,V(0,1.748,.02)+e*.161,e,.013))
    o.append(loftbox(H,V(0,1.712,.198),.009,.040,.008,0x9BA5B4,HB))      # стрелка над переносицей
    rng=np.random.default_rng(4)
    for i in range(22): # опушка
        q=i*2*np.pi/22;e=unit(V(np.cos(q),0,np.sin(q)*1.12));p=V(0,1.728,.02)+d.apply(V(np.cos(q)*.150,0,np.sin(q)*.150*1.12));l=.052*rng.uniform(.85,1.15)*(.55 if np.sin(q)>.55 else 1.);v,f,a1,a2,a3=fur.tuft(p,e,V(0,-1,0)+e*.25,l,l*.42,.22,hexc(0xE9DCC2),WARM);o.append(M(v,f,a1,wrow(H,len(v),HB),None,24,np.array(a2),np.array(a3)))
    for j,(y,r,w) in enumerate(((1.705,.158,.036),(1.655,.163,.036),(1.605,.166,.034))): # чешуйки на затылке, верхний ряд поверх нижнего
        N=9-(j%2)
        for i in range(N): a=(i-(N-1)/2)*np.radians(20.5);e=V(np.sin(a),0,-np.cos(a)*1.12);p=V(0,y,.012)+e*(r-.004*j);v,f,a1,a2,a3=scute(p,unit(e),V(0,-1,0)+e*.10,.070,w*.9,.10,hexc((C1,C2,0xA96C3E)[(i+j)%3]),WARM);o.append(M(v,f,a1,wrow(H,6,HB),None,20,np.array(a2),np.array(a3)))
    o.append(panel(H,nape(-88,88,1.735,1.60,.146,.152,9,.012,m=3),[0x4A2A1C]))
    for s in(-1,1): o.append(loft(H,[np.array([V(s*(.150-dx),y,zz) for zz in(-.034*k_+.012,.034*k_+.012)]+[V(s*(.136-dx),y,zz) for zz in(.034*k_+.012,-.034*k_+.012)]) for y,k_,dx in((1.725,1.,0.),(1.66,1.1,.004),(1.60,.55,.020))],[C2,C1],HB,crease=24));o.append(stud(H,(s*.150,1.695,.012),(s,0,0),.018))
    o.append(rod(H,[V(0,1.905,-.0),V(0,1.955,-.015),V(0,1.975,-.03)],[.022,.018,.024],0xE9B84A,HB,7,crease=30));o+=tail(H,[(0,1.965,-.02),(0,2.005,-.075),(0,1.985,-.155),(0,1.905,-.215),(0,1.80,-.235)],[.018,.030,.032,.024,.008],(0xC8322C,0xE04A34,0xB02828),.095,.34,3,30);return o
# --- медвежий капюшон: мохнатая голова с пастью надо лбом, загривок до плеч и две лапы на груди
def bearhood(H):
    F,F2,F3,DK=0x7D5236,0x93653F,0xCBA47C,0x231A1C
    ps=[ell((0,1.790,-.020),(.158,.135,.165),F,HB,k=.03),ell((0,1.69,-.085),(.148,.17,.105),F,HB,k=.05),cone((0,1.62,-.115),(0,1.50,-.150),.115,.105,F,HB,k=.05,flat=(1.15,1,.55)),ell((0,1.872,.070),(.108,.066,.10),F2,HB,k=.05),ell((0,1.872,.165),(.062,.044,.070),F3,HB,k=.035)]
    for s in(-1,1): ps+=[cone((s*.128,1.72,.035),(s*.130,1.60,.060),.046,.030,F,HB,k=.05)]
    nose=[ell((0,1.892,.226),(.030,.021,.022),DK,HB,k=.006)]+[ell((s*.056,1.915,.135),(.016,.018,.013),DK,HB,k=.003) for s in(-1,1)]
    def flow(b,p,q): f=np.clip((p[2]+.02)/.12,0,1);return V(p[0]*3.,-.25-.9*(1-f),-1.1*f-.35*(1-f)) if p[1]>1.80 else V(p[0]*1.2,-1,-.28 if p[2]<0 else -.05)
    def paint(p,b,q,c): return hexc(F3) if p[1]<1.545+.012*np.sin(p[0]*70) else hexc(0x5E3B28) if abs(p[0])<.034 and q[2]<.2 and p[2]<.03 else c   # тёмный ремень по хребту, светлый подол
    o=over(H,ps,fur.tuft,.070,.36,.20,lambda p,b,q:not(p[2]>.115 and p[1]>1.80) and q[1]>-.55 and not(p[2]>.07 and q[2]>.75 and p[1]<1.80),flow,paint,cell=.015,tris=620,gap=.40,n=6000)
    o.append(sculpt(H,nose,.009,150))
    for s in(-1,1):
        o.append(sculpt(H,[ell((s*.118,1.925,.005),(.056,.056,.030),F,HB,E(0,0,-s*26),k=.02),ell((s*.121,1.926,.026),(.034,.034,.018),F3,HB,E(0,0,-s*26),k=.006)],.013,170))
        for i in range(5): a=np.radians(-60+i*30);e=V(s*np.sin(a)*.7+s*.35,np.cos(a),0);v,f,a1,a2,a3=fur.lock(V(s*.118,1.925,.0)+unit(e)*.046,V(0,0,-1),e,.038,.013,.1,hexc(F),WARM);o.append(M(v,f,a1,wrow(H,4,HB),None,24,np.array(a2),np.array(a3)))
        for x,z,L in((.034,.200,.040),(.060,.160,.028),(.078,.120,.022)): o.append(rod(H,[V(s*x,1.845,z),V(s*x*1.03,1.845-L*.6,z+.006),V(s*x,1.845-L*1.2,z+.002)],[.011,.008,.001],0xFBF3DF,HB,5))
        # лапа: свисает на грудь, когти светлые
        o.append(sculpt(H,[cone((s*.132,1.615,.060),(s*.126,1.525,.088),.030,.026,F,HB,k=.02),ell((s*.125,1.500,.096),(.036,.032,.026),F2,HB,k=.02)],.013,130))
        for i in(-1,0,1): o.append(rod(H,[V(s*.125+i*.020,1.482,.112),V(s*.125+i*.022,1.462,.124),V(s*.125+i*.021,1.444,.122)],[.008,.006,.001],0xF6EBD2,HB,4))
    return o
# --- ледяной венец: два ряда зубцов, иней по краю и капель сосулек на затылке
def icecrown(H):
    o=[loft(H,[ring((0,1.752,.015),.140,14,1.12),ring((0,1.757,.015),.155,14,1.12),ring((0,1.803,.015),.158,14,1.12),ring((0,1.812,.015),.142,14,1.12)],[0xF2FBFF,0xDDF1FA,0xC9E8F6],HB,cap=False,crease=26),loft(H,[ring((0,1.770,.015),.158,14,1.12),ring((0,1.790,.015),.160,14,1.12)],0x2F8FCB,HB,cap=False,crease=26)]
    for i in range(12): # зубцы: через один высокий и низкий, выше всех спереди
        q=np.pi/2+i*np.pi/6;f=.5+.5*np.sin(q);big=i%2==0;h=(.155+.125*f) if big else .11+.03*f;d=V(np.cos(q)*.26,1,np.sin(q)*.26);c=V(np.cos(q)*.148,1.795,.015+np.sin(q)*.165);o.append(crystal(H,c,d,h,.034 if big else .024,0xB4F0FF if big else 0x74CDF4,HB,5,em=.55,mid=.3))
        if big: o.append(crystal(H,c+V(np.cos(q),0,np.sin(q))*.012-V(0,.012,0),V(0,-1,0)+d*.1,.045,.013,0x49B8FF,HB,5,em=.9,mid=.4))
    o.append(crystal(H,V(0,1.742,.190),V(0,1,.1),.095,.032,0x49B8FF,HB,6,em=1,mid=.5));rng=np.random.default_rng(2)
    for i in range(9): # капель: нитка льдинок, крупнее к концу
        a=np.radians(-84+i*21);L=.225-.0009*abs(-84+i*21)+.03*(i%2);e=V(np.sin(a),0,-np.cos(a)*1.12);p=V(0,1.758,.015)+e*.156;o.append(rod(H,[p,p+V(0,-L,0)+e*.016],[.0035,.0035],0xC9E8F6,HB,3))
        for j in range(3): u=(j+1)/3;z=.018+.007*j+.004*(i%2);q=p+V(0,-L*u,0)+e*.016*u;o.append(crystal(H,q+V(0,z*1.2,0),V(0,-1,0),z*2.9,z*.62,(0xE4FAFF,0x9FE3FF,0x5CC3F2)[j],HB,5,em=.5,mid=.42))
    for i in range(14): q=i*2*np.pi/14+.2;p=V(np.cos(q)*.150,1.815,.015+np.sin(q)*.168);o.append(rod(H,[p-V(0,.012,0),p+V(0,.004,0),p+V(0,.012,0)],[.013,.013,.003],0xF6FDFF,HB,5)) # иней по верху обода
    return o
# --- венец песков: солнце надо лбом, рога и полосатый платок до плеч
def sandcrown(H):
    T1,T2,GD=0x1F9A94,0xF3D489,0xFFD35A
    o=[loft(H,[ring((0,1.745,.015),.140,14,1.12),ring((0,1.75,.015),.158,14,1.12),ring((0,1.80,.015),.161,14,1.12),ring((0,1.81,.015),.144,14,1.12)],[0xD9952A,GOLD,GD],HB,cap=False,crease=26)]
    for i in range(12): q=i*2*np.pi/12+.26;o.append(loftbox(H,V(np.cos(q)*.160,1.776,.015+np.sin(q)*.179),.016,.013,.008,0x2FA39A if i%2 else 0xC8323C,HB,ax=(V(-np.sin(q),0,np.cos(q)),V(0,1,0),V(np.cos(q),0,np.sin(q)))))
    # платок: купол под ободом и полосатый подол, сзади длиннее, книзу шире
    o.append(loft(H,[ring((0,1.76,.012),.146,14,1.12),ring((0,1.83,.008),.138,14,1.1),ring((0,1.885,.0),.098,14,1.1),ring((0,1.905,-.005),.02,14,1.1)],[T1,0x26ABA4,T1],HB,cap=False,crease=34))
    n=17;A=np.radians(np.linspace(-118,118,n));rows=[]
    for u in np.linspace(0,1,7): rows.append([V(np.sin(a)*(q+.016*(j%2)*u),1.762-(.255-.055*(abs(a)/2.06)**2)*u-.0*j,.012-np.cos(a)*(q+.016*(j%2)*u)*1.12) for j,a in enumerate(A) for q in[.150+.052*u**1.3*(1 if abs(a)<1.7 else .45)]])
    o.append(panel(H,rows,lambda i,j:GD if i==5 else (T2 if i%2 else T1),20,0x0F5C5A))
    for i in range(7): q=np.pi/2+(i-3)*.5;h=.20-.03*abs(i-3);d=V(np.cos(q)*.2,1,np.sin(q)*.2);c=V(np.cos(q)*.148,1.80,.015+np.sin(q)*.165);o.append(rod(H,[c,c+d*h*.45,c+d*h],[.03,.026,.001],[GOLD,GD],HB,4,crease=5))
    for i in range(5): q=-np.pi/2+(i-2)*.42;h=.15-.028*abs(i-2);d=V(np.cos(q)*.25,1,np.sin(q)*.25);c=V(np.cos(q)*.148,1.80,.015+np.sin(q)*.165);o.append(rod(H,[c,c+d*h*.45,c+d*h],[.026,.022,.001],[GOLD,GD],HB,4,crease=5)) # зубцы и сзади
    c=V(0,1.90,.175);disc=lambda r,z,n_:np.array([c+V(np.cos(a)*r,np.sin(a)*r,z) for a in np.arange(n_)*2*np.pi/n_]);o.append(loft(H,[disc(.066,-.012,14),disc(.072,0,14),disc(.066,.012,14)],GD,HB,crease=40))
    for zz,s in((.01,1),(-.01,-1)): o.append(loft(H,[disc(.048,zz,12),disc(.044,zz+s*.012,12)][::s],0xFF6A2A,HB,em=1,crease=40))
    p=V(0,1.775,-.168);o.append(crystal(H,p,V(0,.1,-1),.045,.036,0xFF6A2A,HB,7,em=.9,mid=.4)) # камень на затылке
    for s in(-1,1): o.append(rod(H,[V(s*.14,1.80,.03),V(s*.215,1.85,.05),V(s*.235,1.95,.07),V(s*.19,2.03,.10)],[.034,.032,.022,.002],[0xE6A22E,0xFFC24A,0xFFE08A],HB,7,crease=40))
    for s in(-1,1): # подвески у висков
        q=V(s*.160,1.752,.075);o.append(rod(H,[q,q-V(0,.055,0)],[.004,.004],GD,HB,3));o.append(crystal(H,q-V(0,.045,0),V(0,-1,0),.055,.018,0xC8323C,HB,5,em=.4,mid=.45))
    return o
# --- шлем Огнекрыла: чешуя рядами, рога, перепонка веером и гребень из огня до самых плеч
def wyrmhelm(H):
    R1,R2,R3,BK=0xA32C1B,0xC24322,0x6E1D1A,0x3A161C
    ps=[ell((0,1.790,-.015),(.158,.134,.165),R1,HB,k=.03),ell((0,1.70,-.085),(.146,.15,.105),R3,HB,k=.05),cone((0,1.62,-.115),(0,1.52,-.150),.112,.100,R3,HB,k=.05,flat=(1.15,1,.55)),ell((0,1.872,.095),(.104,.056,.105),R2,HB,k=.045),ell((0,1.868,.175),(.070,.040,.072),R2,HB,k=.04),ell((0,1.890,.222),(.050,.027,.033),R1,HB,k=.02)]
    for s in(-1,1): ps+=[ell((s*.080,1.915,.095),(.044,.022,.062),R3,HB,E(0,s*14,-s*18),k=.02),cone((s*.132,1.73,.03),(s*.124,1.59,.075),.044,.022,R1,HB,k=.045),ell((s*.029,1.903,.246),(.014,.011,.012),BK,HB,k=.004)]
    flow=lambda b,p,q:V(p[0]*1.5,-.35 if p[1]>1.80 else -1,-1 if p[1]>1.80 else -.2)
    def paint(p,b,q,c): return hexc(0xE2622A) if (int(np.floor((p[1]-1.5)/.052))%3==0 and p[2]<.02) else hexc(R1) if p[1]>1.66 else hexc(0x8A2419)
    o=over(H,ps,scute,.056,.46,.13,lambda p,b,q:not(p[2]>.10 and p[1]>1.80 and abs(p[0])<.055) and q[1]>-.5 and not(q[2]>.6 and p[1]<1.82) and not(abs(p[0])<.020 and q[2]<.5),flow,paint,cell=.015,tris=620,gap=.62,n=5000,order=lambda p,b:p[1]*1.-p[2]*.4)
    for s in(-1,1):
        o.append(rod(H,[V(s*.10,1.885,-.01),V(s*.17,1.960,-.06),V(s*.225,2.035,-.17),V(s*.235,2.13,-.27),V(s*.205,2.235,-.32)],[.044,.040,.031,.019,.002],[0x4A2622,0x7A4A36,0xC79A6A,0xF6E6C4],HB,7,crease=30))
        for t,(y,z) in((.22,(1.93,-.035)),(.45,(1.985,-.10))): o.append(loft(H,[ring((s*(.148+t*.14),y+dy,z-dy*.5),.043-t*.02,7,1,E(-35,0,-s*32)) for dy in(-.008,.008)],0xE8A23C,HB,crease=30))      # кольца на рогах
        # веер за щекой: три кости и перепонка между ними
        b0=V(s*.130,1.715,-.035);tips=[V(s*.255,1.86,-.125),V(s*.290,1.755,-.135),V(s*.262,1.645,-.120),V(s*.205,1.565,-.095)]
        for a,b in zip(tips[:-1],tips[1:]): mid=(a+b)/2*.86+b0*.14;v=np.array([b0,a,mid,b]);f=[[0,1,2],[0,2,3],[0,2,1],[0,3,2]];o.append(M(v,f,np.array([hexc(0xF08A2C),hexc(0xE06A22),hexc(0xB84A1C),hexc(0xA83E18)]),wrow(H,4,HB),np.array([.35,.35,.2,.2]),5))
        for a in tips: o.append(rod(H,[b0,b0+(a-b0)*.6,b0+(a-b0)*1.10],[.013,.009,.001],[R3,0xE9C48A],HB,4))
        o.append(crystal(H,V(s*.082,1.892,.142),V(s*.75,.25,1),.040,.030,0xFFD23C,HB,6,em=1,mid=.45))
        for x,zz,L in((.030,.226,.036),(.054,.196,.028),(.072,.155,.024),(.085,.115,.020)): o.append(rod(H,[V(s*x,1.850,zz),V(s*x*1.02,1.850-L*.6,zz+.006),V(s*x*.98,1.850-L*1.2,zz+.002)],[.011,.008,.001],0xFBF3DF,HB,5))
    for i,(y,zz,L,w) in enumerate(((1.915,.045,.10,.026),(1.930,-.020,.14,.032),(1.905,-.090,.15,.033),(1.845,-.150,.14,.031),(1.765,-.185,.12,.028),(1.685,-.195,.10,.025),(1.610,-.195,.08,.021))): o.append(flame(H,V(0,y,zz),V(0,1,-.55-.22*i),L,w,HB,side=(0,.1,-1),bend=.22))
    return o
# --- череп Морока: бараний череп, закрученные рога, капюшон в складках и костяной хребет по спине
def hornskull(H):
    BN,BN2,PIT=0xEDE2C8,0xC2AF8E,0x241C22;K1,K2,GR=0x34244E,0x48336A,0x3FE07A
    ps=[ell((0,1.812,.005),(.156,.108,.150),BN,HB,k=.03),ell((0,1.875,.095),(.108,.064,.095),BN,HB,k=.04),cone((0,1.885,.135),(0,1.848,.268),.070,.040,BN,HB,k=.045),ell((0,1.842,.268),(.048,.032,.034),BN2,HB,k=.02)]
    for s in(-1,1): ps+=[ell((s*.098,1.858,.110),(.044,.026,.060),BN2,HB,E(0,s*12,-s*16),k=.02),cone((s*.140,1.76,.035),(s*.128,1.62,.072),.034,.017,BN2,HB,k=.04),ell((s*.068,1.892,.162),(.034,.026,.042),PIT,HB,E(0,s*22,0),k=.006,sub=True),ell((s*.020,1.874,.286),(.011,.018,.024),PIT,HB,k=.004,sub=True)]
    o=[sculpt(H,ps,.015,820,noise=.003,nf=30)]
    # капюшон: складки расходятся от темени, край рваный, под ним второй слой с каймой
    n=17;A=np.radians(np.linspace(-112,112,n))
    def hood(r0,r1,y1,jag,cols,back,dz=0.,top=1.925):
        rows=[]
        for u in np.linspace(0,1,8):
            y=top+(y1-top)*u;r=np.interp(u,[0,.12,.3,.55,1],[.05,.115,r0,r0*1.03,r1]);rows.append([V(np.sin(a)*q,y-(jag*(j%2) if u==1 else 0)+.05*max(0,abs(a)-1.1)*u,-.005-dz-np.cos(a)*q*1.10) for j,a in enumerate(A) for q in[r*(1+(.075*u+.01)*np.cos(a*7.5))]])
        return panel(H,rows,cols,22,back)
    o.append(hood(.160,.182,1.545,.040,lambda i,j:(K1,K2)[j//2%2] if i<6 else GR if i==6 and 0 else K2,0x150E22,.012));lo=hood(.150,.196,1.490,.030,lambda i,j:0x5A3F86 if i<6 else 0x7C5CB4,0x150E22,.0);o.append(lo)
    for i in range(5): # знаки на подоле: тёплая зелень
        a=np.radians(-64+i*32);e=V(np.sin(a),0,-np.cos(a)*1.10);o.append(crystal(H,V(0,1.585,-.017)+e*.186,e,.012,.020,0x7CFF8E,HB,4+i%2,em=1,mid=.4))
    for i,(y,z,k) in enumerate(((1.930,-.055,1.),(1.885,-.120,1.05),(1.820,-.165,1.05),(1.750,-.188,1.),(1.682,-.198,.92),(1.618,-.205,.82))): # позвонки
        o.append(rod(H,[V(0,y,z+.02),V(0,y+.006,z-.018),V(0,y-.012,z-.030)],[.026*k,.022*k,.010*k],BN,HB,6,crease=24));o.append(rod(H,[V(0,y+.004,z-.018),V(0,y+.020*k,z-.055*k),V(0,y+.010*k,z-.082*k)],[.013*k,.009*k,.001],[BN2,BN],HB,4))
        for s in(-1,1): o.append(rod(H,[V(s*.012,y,z-.006),V(s*.052*k,y+.012,z+.004),V(s*.086*k,y-.016,z+.030)],[.012*k,.009*k,.002],[BN,BN2],HB,4))
    for s in(-1,1):
        a=np.linspace(0,1,13);pts=[V(s*(.110+.205*np.sin(np.pi*min(1,u*.86))+.065*u),1.890+.125*np.sin(np.pi*1.45*u+.35)-.10*u,.005-.140*np.sin(np.pi*1.15*u)+.20*u*u) for u in a];rr=[.054,.058,.057,.054,.051,.047,.043,.038,.033,.028,.022,.014,.002]
        P2=[];R2=[]
        for i in range(12): P2+=[pts[i],pts[i]+(pts[i+1]-pts[i])*.70];R2+=[rr[i]*1.06,rr[i+1]*.90]      # рог кольцами: у каждого есть край
        o.append(rod(H,P2+[pts[-1]],R2+[.002],[0x6E5C4A,0x9A856A]*12,HB,7,crease=20))
        o.append(crystal(H,V(s*.064,1.890,.154),V(s*.55,.15,1),.036,.024,0x7CFF8E,HB,6,em=1,mid=.45));o.append(rod(H,[V(s*.072,1.896,.176),V(s*.113,1.920,.151),V(s*.160,1.950,.100)],[.012,.009,.001],GR,HB,4,em=1))
        for i,(xx,zz) in enumerate(((.026,.284),(.045,.258),(.055,.225),(.063,.192))): o.append(rod(H,[V(s*xx,1.838,zz),V(s*xx*1.02,1.812,zz+.004),V(s*xx,1.794+.004*i,zz)],[.011,.009,.002],0xFBF3DE,HB,4))
    return o
# Что прячется под шлем: до какой высоты он закрывает голову спереди и сзади и до какой макушки. Те же числа в Models.Shells игры
SHELLS=dict(cap=(1.750,1.600,1.885),bearhood=(1.800,1.520,1.900),sandcrown=(1.765,1.515,1.885),wyrmhelm=(1.800,1.530,1.900),hornskull=(1.800,1.510,1.900))
def tuck(H,m,name,k=1.16,c=(0,1.55,.01)):
    """волосы, хвосты и банты уходят под шлем, а ниже его края плавно возвращаются на своё место. Копия Tuck из ModelFiles.cs"""
    if name not in SHELLS: return m
    front,back,top=SHELLS[name];c=np.array(c);sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    j=[i for i,n in enumerate(H.names) if n=='Head' or n.startswith('Tail')];i=np.where(m.w[:,j].sum(1)>.5)[0];u=c+(m.v[i]-c)/k;x,y,z=u.T
    rim=back+(front-back)*sm(z,-.03,.07);on=sm(y,rim-.13,rim);h=np.clip((y-1.735)/(top-1.735),0,1);r=.134*np.sqrt(np.maximum(1-h*h,.02));q=np.sqrt((x/r)**2+((z-.010)/(r*1.12))**2);g=1+(1/np.maximum(q,1)-1)*on
    m.v[i]=c+(np.c_[x*g,np.minimum(y,top),.010+(z-.010)*g]-c)*k;return m
HELMETS=dict(cap=cap,bearhood=bearhood,icecrown=icecrown,sandcrown=sandcrown,wyrmhelm=wyrmhelm,hornskull=hornskull)
if __name__=='__main__':
    # helms.py ПАПКА [имя…]: сами шлемы, прямо, чтобы посмотреть через view.js
    import gear,props;T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T;H=hrig(human()[1])
    for n in sys.argv[2:] or HELMETS: r=gear.static(gear.make(H,n)[0],'h_'+n);print(r)
