"""Помост в окне героя: мраморный круг с золотой мозаикой и эмалевым поясом на ступени из тёсаного камня, и жаровня рядом с ним.
Файлы: env/stand (верх помоста на высоте 0), env/brazier (чаша с углями, пламя рисует игра).
stand.py [имена] собирает только нужное, TO=ПАПКА кладёт в другое место."""
from coffer import *
from hewn import hew,pebble,skin,E as Eu
MARB=(0x575274,0x8780A6,0xB4ABC6,0xD6CEDE);STEP=(0x3E3C52,0x68667E,0x8E8AA0,0xB6B0BE);ENAM=(0x0A1840,0x173A86,0x2A6AC8,0x7CC0F4);BRON=(0x2A1206,0x74400F,0xB87A20,0xF0BE4C,0xFFF2BC)
def spin(prof,n,cols,crease=48.,ph=0.,wob=None):
    """золотое кольцо по профилю (радиус, высота)"""
    A=np.arange(n)*2*np.pi/n+ph;G=np.array([[V(np.cos(a)*r*(1 if wob is None else wob(a,y)),y,np.sin(a)*r*(1 if wob is None else wob(a,y))) for a in A] for r,y in prof]);m=sheet(RG,G,np.ones(G.shape),B,0,True)
    z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);c=m.v[m.f].mean(1);q=np.mean([p[0] for p in prof]);k=np.hypot(c[:,0],c[:,2])[:,None]+1e-9;o=np.c_[c[:,0]/k[:,0],np.zeros(len(c)),c[:,2]/k[:,0]]*(k-q*.985)+np.c_[np.zeros(len(c)),c[:,1]-np.mean([p[1] for p in prof]),np.zeros(len(c))]
    if (z*o).sum()<0: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1]
    m.nn=corner_normals(m.v,m.f,np.full(len(m.f),crease));return m if cols is None else shine(m,cols)
def tint_(m,f):
    """цвет по точкам: f(точки, нормали)"""
    m.cc=np.clip(f(m.v[m.f],m.nn),0,1);m.fc=m.cc.mean(1);return m
def veins(p,seed,cols,base=.62):
    """мрамор: облака и тонкие прожилки"""
    x,z=p[...,0]+p[...,1]*.7,p[...,2];w=noise2(x*3+4,z*3,seed)*1.6+noise2(x*7,z*7+3,seed+1)*.6;v=np.abs(np.sin((x*2.3+z*3.1)*1.6+w*3.2));return ramp(cols,np.clip(base+.34*(noise2(x*5,z*5+9,seed+2)-.5)-.40*np.exp(-(v/.085)**2),0,1))
def tile(r0,r1,a0,a1,h,seed,cols=MARB,base=.62,bev=.013,n=5,gap=.0035):
    """плита кольца: полированная, с фаской и тёмным швом вокруг"""
    R_=[r0+gap,r0+gap+bev*.4,r0+gap+bev,(r0+r1)/2,r1-gap-bev,r1-gap-bev*.4,r1-gap];Y=[-.05,h-bev*.5,h,h,h,h-bev*.5,-.05];G=[]
    e=lambda r:gap/max(r,.05);
    T=np.r_[0,.0,np.linspace(0,1,n),1,1];K=np.r_[-.05,-bev*.5,np.zeros(n),-bev*.5,-.05]
    for r,y in zip(R_,Y):
        g=[]
        for j,(t,k) in enumerate(zip(T,K)):
            q=e(r)+(bev/r if 2<=j<n+2 else bev*.4/r if j in(1,n+2) else 0);a=(a0+q)+(a1-a0-2*q)*t;g.append((np.cos(a)*r,min(y,h+k) if k>-.04 else -.05,np.sin(a)*r))
        G.append(g)
    m=face(np.array(G),np.ones((7,len(T),3)),(0,1,0));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),40.));am=(a0+a1)/2
    def f(p,nn):
        r=np.hypot(p[...,0],p[...,2]);d=np.minimum(r-r0,r1-r);an=(np.arctan2(p[...,2],p[...,0])-am+np.pi)%(2*np.pi)-np.pi;d=np.minimum(d,((a1-a0)/2-np.abs(an))*r);return veins(p,seed,cols,base)*(.60+.40*st(0,.055,d))[...,None]+(.10*st(.5,.95,nn@KEY)*(nn[...,1]<.97))[...,None]
    return tint_(m,f)
def petal(r0,r1,a,w,h,cols=BRON,bend=.0):
    """язык пламени, вложенный в мрамор: выпуклый, с острым концом"""
    ts=np.linspace(0,1,9);G=[]
    for t in ts:
        r=r0+(r1-r0)*t;c=a+bend*np.sin(t*np.pi)*(1-t*.2);q=w*np.sin(np.pi*min(1,t*.86+.14))**.8*(1-t)**.55+.0015;G.append([(np.cos(c+s*q/r)*r,h*(1-s*s)*(1-t*.5)-.004,np.sin(c+s*q/r)*r) for s in(-1,-.55,0,.55,1)])
    m=face(np.array(G),np.ones((9,5,3)),(0,1,0));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),60.));return shine(m,cols)
def pedestal():
    o=[];rng=np.random.default_rng(31)
    # середина: светлый круг, на нём цветок из семи языков пламени и золотой глазок
    o.append(tint_(spin([(.004,-.004),(.12,-.004),(.26,-.004),(.395,-.004),(.405,-.010),(.41,-.05)],36,None),lambda p,n:veins(p,5,MARB,.74)*(.70+.30*st(.41,.34,np.hypot(p[...,0],p[...,2])))[...,None]))
    for i in range(7): a=i*2*np.pi/7+.25;o.append(petal(.085,.335,a,.050,.011,BRON,.16));o.append(petal(.13,.255,a+np.pi/7,.026,.008,(0x3A0C08,0x8E2A12,0xD85A1E,0xFFA848,0xFFE8B0),.14))
    o.append(dome((0,-.006,0),(0,1,0),.055,BRON,14,.30))
    o.append(spin([(.402,-.03),(.408,.004),(.420,.011),(.436,.011),(.448,.004),(.454,-.03)],44,BRON))
    # восемь мраморных плит на тёмной подложке
    o.append(tint_(spin([(.40,-.034),(1.10,-.034)],40,None),lambda p,n:np.tile(hexc(0x2A2440),p.shape[:-1]+(1,))))
    for i in range(8): a=i*2*np.pi/8;o.append(tile(.452,.905,a,a+2*np.pi/8,-.002,20+i,MARB,(.62,.50)[i%2],n=6))
    o.append(spin([(.898,-.03),(.904,.006),(.916,.013),(.932,.013),(.944,.006),(.950,-.03)],56,BRON))
    # эмалевый пояс, на нём золотые бусины и листья
    o.append(tint_(spin([(.944,-.012),(.99,-.006),(1.04,-.006),(1.09,-.012)],56,None),lambda p,n:ramp(ENAM,.36+.34*(noise2(p[...,0]*6,p[...,2]*6,3)-.5)+.30*np.exp(-((np.hypot(p[...,0],p[...,2])-1.0)/.022)**2))))
    for i in range(28):
        a=i*2*np.pi/28;c=V(np.cos(a)*1.018,-.008,np.sin(a)*1.018)
        if i%2: o.append(dome(c,(0,1,0),.022,BRON,8,.55))
        else:
            d=V(np.cos(a),0,np.sin(a));t=V(-np.sin(a),0,np.cos(a))
            for s in(-1,1):
                G=np.array([[c+d*(s*(.006+.050*u))+t*(.020*np.sin(np.pi*min(1,u*.9+.1))**.8*(1-u)**.4*k)+V(0,.012*(1-k*k)*(1-u*.6),0) for k in(-1,0,1)] for u in np.linspace(0,1,5)]);m=face(G,np.ones(G.shape),(0,1,0));m.nn=corner_normals(m.v,m.f,np.full(len(m.f),70.));o.append(shine(m,BRON))
    # большой золотой обод с жемчужным поясом
    o.append(spin([(1.078,-.03),(1.084,.002),(1.098,.013),(1.118,.013),(1.130,.004),(1.138,.004),(1.162,.012),(1.190,.006),(1.208,-.014),(1.212,-.040),(1.200,-.062),(1.182,-.070),(1.172,-.076),(1.172,-.090),(1.150,-.096),(1.135,-.110)],60,BRON,38.))
    for i in range(48): a=i*2*np.pi/48;d=V(np.cos(a),-.25,np.sin(a));o.append(dome(V(np.cos(a),0,np.sin(a))*1.160+V(0,-.090,0),d,.026,BRON,6,.8))
    # барабан: ниши с гранёными камнями и столбики между ними
    N=21;w=2*np.pi/N;A=[];
    for i in range(N): A+=[(i+t)*w for t in(0,.15,.23,.5,.77,.85)]
    A=np.array(A);u=(A/w)%1;niche=st(.15,.23,u)*(1-st(.77,.85,u));Y=[(-.10,1.13,0),(-.112,1.145,0),(-.128,1.145,0),(-.146,1.125,.0),(-.168,1.125,1.),(-.23,1.125,1.),(-.292,1.125,1.),(-.308,1.125,0),(-.322,1.13,0),(-.334,1.155,0),(-.352,1.165,0),(-.37,1.155,0)]
    G=np.array([[V(np.cos(a)*(r-.040*k*v),y,np.sin(a)*(r-.040*k*v)) for a,v in zip(A,niche)] for y,r,k in Y]);m=sheet(RG,G,np.ones(G.shape),B,0,True);z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);c=m.v[m.f].mean(1)*(1,0,1)
    if (z*c).sum()<0: m.f=m.f[:,::-1]
    m.nn=corner_normals(m.v,m.f,np.full(len(m.f),44.));o.append(tint_(m,lambda p,n:ramp(STEP,np.clip(.52+.5*(noise2(np.arctan2(p[...,2],p[...,0])*14+20,p[...,1]*22+9,7)-.5)+.30*(np.hypot(p[...,0],p[...,2])-1.12)/.04+.16*n[...,1],0,1))))
    for i in range(N):
        a=(i+.5)*w;d=V(np.cos(a),0,np.sin(a));c=d*1.090+V(0,-.230,0);col=(0xFFA02A,0x44C8FF)[i%2] if N%2==0 else (0xFFA02A,0x44C8FF,0xFF5A46)[i%3];o.append(dome(c,d,.052,BRON,10,.30));o.append(gem(c+d*.012,d,.036,col,7,.5,.5))
    # ступень: тёсаные камни вплотную, сверху тонкая плита
    o.append(tint_(spin([(1.12,-.366),(1.40,-.366),(1.445,-.372),(1.462,-.388),(1.462,-.402),(1.445,-.414)],60,None),lambda p,n:ramp(STEP,np.clip(.66+.42*(noise2(p[...,0]*7+30,p[...,2]*7,9)-.5)-.25*st(1.30,1.14,np.hypot(p[...,0],p[...,2])),0,1))))
    n=16
    for i in range(n):
        a=(i+.5)*2*np.pi/n+rng.uniform(-.01,.01);c=V(np.cos(a)*1.42,-.51,np.sin(a)*1.42);h=(np.pi*1.52/n*rng.uniform(.93,.99),.105,.20);col=((0x4E4A62,0x8A869C,0xC2BCC8),(0x5A5468,0x9A92A2,0xCEC6CC),(0x464860,0x7C8098,0xB4B8C6))[i%3]
        f=hew(c,h,300+i,Eu(0,90-np.degrees(a),0),cuts=7,rd=.045,wear=(.84,.95));o.append(skin(RG,f,c-.36,c+.36,.028,190,col,B,seed=i))
    # мох и трава у подножия
    import trimesh
    for i in range(15):
        a=rng.random()*2*np.pi;q=1.60+rng.random()*.13;c=V(np.cos(a)*q,-.60,np.sin(a)*q);m=loft(RG,[ring(c+V(0,y*.05,0),k*(.09+.05*rng.random()),9) for y,k in((-.4,1.1),(.3,1.),(.85,.65),(1.05,.05))],0xFFFFFF,B,crease=80);m.nn=corner_normals(m.v,m.f,m.cr);g=(0x2E4A22,0x587A34,0x8AA84A,0xB8CC6A);o.append(tint_(m,lambda p,nn:ramp(g,np.clip(.2+.5*nn[...,1]+.4*(noise2(p[...,0]*30,p[...,2]*30,i)-.5),0,1))))
        for k in range(2): d=V((rng.random()-.5)*.5,1,(rng.random()-.5)*.5);o.append(rod(RG,[c,c+d*.10,c+d*.19+V((rng.random()-.5)*.1,0,0)],[.015,.011,.001],[0x4E6A30,0x9ABA58],B,3))
    return M.join(o)
def brazier():
    """жаровня: кованая чаша с золотым венцом на трёх ножках-лозах"""
    o=[];DK=(0x14121C,0x322E42,0x5A566E,0x9490A8,0xE4E0F0)
    bowl=lambda a,y:1+.022*np.cos(a*9)*st(.95,1.08,y)*(1-st(1.12,1.18,y));o.append(spin([(.02,.90),(.045,.905),(.06,.93),(.10,.945),(.20,.975),(.29,1.04),(.335,1.12),(.345,1.165)],36,DK,60.,wob=bowl))
    o.append(spin([(.335,1.150),(.362,1.158),(.374,1.172),(.374,1.190),(.360,1.202),(.342,1.206),(.322,1.200),(.312,1.180),(.290,1.140),(.20,1.12),(.02,1.115)],36,BRON,50.))
    for i in range(9):
        a=i*2*np.pi/9;d=V(np.cos(a),0,np.sin(a));G=np.array([[d*(.352+.022*np.sin(u*2.6))+V(0,1.19+.125*u,0)+V(-d[2],0,d[0])*(.050*(1-u)**.8*k+.018*np.sin(u*3)) +d*.012*(1-k*k) for k in(-1,0,1)] for u in np.linspace(0,1,6)]);m=face(G,np.ones(G.shape),d);m.nn=corner_normals(m.v,m.f,np.full(len(m.f),70.));o.append(shine(m,BRON));q=face(G-d*.012,np.ones(G.shape),-d);q.nn=corner_normals(q.v,q.f,np.full(len(q.f),70.));o.append(shine(q,BRON))
        if i%3==0: pass
    for k in range(3):
        a=k*2*np.pi/3+.5;d=V(np.cos(a),0,np.sin(a));y=lambda r,h:d*r+V(0,h,0)
        o.append(coil([y(.46,.045),y(.40,.030),y(.335,.075),y(.23,.24),y(.115,.50),y(.13,.74),y(.23,.93),y(.335,1.03),y(.41,1.10),y(.415,1.17),y(.37,1.18),y(.36,1.13)],.030,DK,8));o.append(dome(y(.47,.045),d,.040,BRON,9,.9));o.append(dome(y(.36,1.125),d,.026,BRON,8,.9));o.append(lathe_(y(.405,0),[(0,.055),(.018,.060),(.030,.045),(.034,.01)],9));shine(o[-1],BRON);o.append(gem(y(.325,1.055),d,.040,0xFF5A32,7,.5,.55))
    o.append(spin([(.085,.455),(.125,.470),(.142,.500),(.125,.530),(.085,.545)],20,BRON,70.));o.append(spin([(.02,.40),(.040,.43),(.075,.46),(.075,.54),(.040,.62),(.030,.75),(.05,.88),(.06,.93)],14,DK,60.))
    rng=np.random.default_rng(9)
    for i in range(17):
        a=rng.random()*2*np.pi;q=.23*np.sqrt(rng.random());c=V(np.cos(a)*q,1.145+.045*rng.random()+.05*(1-q/.23),np.sin(a)*q);m=skin(RG,pebble(c,(.070,.045,.058),500+i,Eu(rng.uniform(-40,40),rng.uniform(0,360),0)),c-.09,c+.09,.014,70,(0x3A1410,0x7A2A18,0xFF9A40),B,seed=i);hot=i%3<2;m.nn=corner_normals(m.v,m.f,np.full(len(m.f),50.))
        if hot: m.cc=None;m.fc=ramp((0xE23A0E,0xFF7A1E,0xFFC24A,0xFFF0A8),np.clip(rng.random()*.30+.42*(m.v[m.f].mean(1)[:,1]-c[1]+.045)/.09,0,1));m.em=np.full(len(m.f),.92)
        o.append(m)
    return M.join(o)
def make(n): m=dict(stand=pedestal,brazier=brazier)[n]();m.v=m.v+V(0,float(os.environ.get('LIFT',0))*(n=='stand'),0);return static(m,n,.5) # LIFT поднимает помост над полом просмотра
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    L=sys.argv[1:] or ['stand','brazier']
    if os.environ.get('TO'): props.OUT=os.environ['TO'];os.makedirs(props.OUT+'/env',exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        for q in [ex.submit(make,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
