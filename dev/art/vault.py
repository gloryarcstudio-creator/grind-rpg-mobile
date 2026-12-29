"""VIP-зоны: калитка из белого камня, лилового лака и золота (gate5, leaf5), ковровая дорожка с золотой каймой (carpet0),
золотые берёзы Золотой рощи (gildtree0, 1), горы золота Сокровищницы (riches0, 1) и хоругвь с короной (giltpost0).
Правила калитки те же, что в gates.py: створка идёт от петли к -x, лицо к -z. Корона выдумана.
vault.py [имена] собирает только нужное."""
from gates import *
from stones import coin_
from props import birch,crown
MRB=(0xF2EBDD,0xE6DDCC,0xFAF4E8,0xDCD2C2);LAC=(0x6A3A9C,0x5A2E86,0x7644AC);LACD=0x3E1F60
SHINE=((0x6E3A0C,0),(0xC67C1A,.34),(0xF2B432,.62),(0xFFDF78,.86),(0xFFF4C4,1.))
def gilt(ms,em=.10,k=1.):
    """золото: грань к небу светлая, сбоку жёлтая, книзу бурая; по соседству граней видно, что это металл"""
    L=V(-.25,.80,-.55);L=L/np.linalg.norm(L);X=[x for _,x in SHINE];C=np.array([hexc(c) for c,_ in SHINE])
    for m in ms:
        n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;t=np.clip((.52+.50*(n@L)+.10*np.sin(n[:,0]*7+n[:,1]*5))*k,0,1);m.fc=np.stack([np.interp(t,X,C[:,j]) for j in range(3)],1);m.cc=None;m.em[:]=em
    return ms
def ball(p,r,n=9): return rod(RG,[V(*p)+V(0,y*r,0) for y in(-.98,-.72,-.1,.55,.92,1.)],[r*.30,r*.74,r,r*.80,r*.34,.004],0xF0B838,B,n,crease=26)
def gem(p,r,c,z=1): m=rock(RG,V(*p),(r,r*1.15,r*.7),c,B,5,j=.02,sub=0);m.em[:]=.45;return m
CROWN=[(-.50,-.20),(.50,-.20),(.64,.34),(.31,.10),(.0,.52),(-.31,.10),(-.64,.34)]
def tiara(c,k,z0=.10,gems=True):
    """объёмная корона лицом к -z: обод, пять зубцов, шарики и камни"""
    P=np.array(CROWN)*k+np.array([c[0],c[1]]);o=gilt([prism(P,c[2]+z0*k,c[2]-z0*k,0xF0B838)]+[loftbox3(RG,V(c[0],c[1]-.20*k,c[2]),V(.56*k,.075*k,(z0+.05)*k),0xF0B838,B),loftbox3(RG,V(c[0],c[1]-.02*k,c[2]),V(.52*k,.022*k,(z0+.03)*k),0xF0B838,B)]+[ball((c[0]+x*k,c[1]+y*k,c[2]),r*k) for x,y,r in((-.66,.42,.085),(.66,.42,.085),(0,.62,.105))],.16)
    if gems: o+=[gem((c[0]+x*k,c[1]-.20*k,c[2]-(z0+.05)*k),.060*k,q) for x,q in((-.34,0x3AA8FF),(0,0xFF3A5A),(.34,0x3AA8FF))]+[gem((c[0],c[1]+.18*k,c[2]-z0*k),.075*k,0xFF3A5A)]
    return o
def banner(x,y,z,w,h,seed=0,back=.7):
    """лиловое полотнище с золотой каймой и короной, лицом к -z"""
    P=lambda u,v:V(x-w/2+w*u,y-h*v-.10*w*np.sin(np.pi*u)*0-(.16*h*(1-abs(2*u-1)) if v>.99 else 0),z-.035*np.sin(u*6.3+v*3+seed)*v-.02)
    o=[cloth(P,8,7,lambda u,v:0xF0B838 if u<.13 or u>.87 or v>.86 else LAC[(int(u*8)//2)%2],back,shade=lambda u,v:1.10-.18*np.sin(u*9+seed)**2-.10*v)]
    c=np.array(CROWN)*w*.46+np.array([x,y-h*.46]);return o+gilt([prism(c,z-.045,z-.085,0xF0B838)]+[loftbox3(RG,V(x,y-h*.46-.17*w,z-.065),V(w*.25,w*.035,.024),0xF0B838,B)],.2)
def frame5():
    rng=np.random.default_rng(4100);s=S();ms=[];gd=[]
    for g in(-1,1):
        x=g*2.86;ms.append(block(rng,(x,.20,0),(.60,.22,.56),0x7A7090,.05,.3));gd.append(loftbox3(RG,V(x,.45,0),V(.52,.045,.50),0xF0B838,B));y=.50
        for k in range(5): h=.50;ms.append(block(rng,(x,y+h/2,0),(.42,h/2-.006,.40),MRB[(k+(g>0))%4],.035,.25));y+=h
        gd+=[loftbox3(RG,V(x,y+.05,0),V(.50,.055,.48),0xF0B838,B),loftbox3(RG,V(x,2.02,0),V(.445,.030,.425),0xF0B838,B)];ms.append(block(rng,(x,y+.22,0),(.56,.12,.53),MRB[2],.05,.3));gd.append(loftbox3(RG,V(x,y+.37,0),V(.40,.035,.38),0xF0B838,B))
        gd+=[rod(RG,[V(x,y+.38,0),V(x,y+.50,0),V(x,y+.56,0)],[.30,.13,.10],0xF0B838,B,10,crease=24),ball((x,y+.84,0),.30,12),rod(RG,[V(x,y+1.10,0),V(x,y+1.20,0),V(x,y+1.36,0)],[.06,.085,.004],0xF0B838,B,8,crease=20)]
        for q in range(8): a=q*np.pi/4;ms.append(gem((x+np.cos(a)*.297,y+.84,np.sin(a)*.297),.045,0xB46AFF if q%2 else 0xFF4A6A))
        ms+=banner(x,2.86,-.46,.66,1.62,g);gd.append(rod(RG,[V(x-.42,2.88,-.50),V(x+.42,2.88,-.50)],[.036,.036],0xF0B838,B,7));gd+=[ball((x+q*.44,2.88,-.50),.065,7) for q in(-1,1)]
    A=lambda t:V(t*2.50,3.02+.30*np.cos(t*np.pi/2),0)       # пологая арка: лиловый клинчатый камень между золотыми тягами
    T=np.linspace(-1,1,10)
    for i in range(9): a,b=A(T[i]),A(T[i+1]);m=block(rng,((a+b)/2),(np.linalg.norm(b-a)/2-.006,.17,.30),(LAC[i%3] if i%2 else MRB[i%4]),.03,.2,turn(0,0,np.degrees(np.arctan2((b-a)[1],(b-a)[0]))));ms.append(m)
    for dy,r in((.20,.060),(-.20,.050)):
        for z in(-.27,.27): gd.append(rod(RG,[A(t)+V(0,dy,z) for t in np.linspace(-1,1,13)],[r]*13,0xF0B838,B,6,crease=30))
    gd.append(loftbox3(RG,V(0,3.60,0),V(.78,.07,.34),0xF0B838,B));ms+=[sculpt(RG,[ell((0,3.70,0),(.66,.15,.32),LAC[0],B,k=.03)],.07,150,noise=.01,nf=5,crease=40)]+gilt([ball((q*.66,3.70,z),.07,7) for q in(-1,1) for z in(-.26,.26)])
    ms+=tiara((0,4.12,0),1.02,.16)
    for g in(-1,1): gd+=[rod(RG,[V(g*.86,3.52,-.05),V(g*1.10,3.78,-.06),V(g*1.42,3.76,-.05),V(g*1.52,3.58,-.04),V(g*1.40,3.50,-.04),V(g*1.32,3.60,-.05)],[.075,.070,.058,.046,.036,.020],0xF0B838,B,6,crease=30)]
    s.mesh(ms+gilt(gd),.5,dist=.55);return s.save('gate5')
def leaf5():
    rng=np.random.default_rng(4110);s=S();ms=[loftbox3(RG,V(-W/2,1.36,0),V(W/2-.01,1.24,.070),LACD,B)];gd=[]
    def side(z):
        o=[]
        for x in(-.62,-1.78):
            for y,h in((.62,.40),(1.86,.62)):
                o.append(block(rng,(x,y,z*.062),(.46,h,.045),LAC[int(rng.integers(3))],.05,0));d=[(0,h*.62),(.26,0),(0,-h*.62),(-.26,0)]
                gd.append(rod(RG,[V(x+a,y+b,z*.118) for a,b in d+d[:1]],[.020]*5,0xF0B838,B,4,crease=20));o.append(gem((x,y,z*.115),.070,0xC58AFF))
        for y in(.15,1.13,2.57): gd.append(loftbox3(RG,V(-W/2,y,z*.100),V(W/2-.01,.060,.034),0xF0B838,B))
        for x in(-.07,-1.20,-2.32): gd.append(loftbox3(RG,V(x,1.36,z*.095),V(.060,1.22,.030),0xF0B838,B))
        for x in(-.07,-1.20,-2.32):
            for y in(.15,1.13,2.57): gd.append(ball((x,y,z*.140),.075,8))
        return o
    ms+=side(-1)+side(1)
    for k in range(6): x=-.24-.38*k;gd.append(rod(RG,[V(x,2.60,0),V(x,2.70,0),V(x,2.96,0)],[.050,.085,.003],0xF0B838,B,6,crease=14))
    s.mesh(ms+gilt(gd),.5,dist=.35);return s.save('leaf5')
def carpet():
    """дорожка от -3.6 до +2.4: лиловое сукно, золотая кайма, ромбы и бахрома. Ниже 3,5 см: круги ударов лежат выше"""
    s=S();o=[];Z=np.linspace(-3.6,2.4,32);w=1.12;y=lambda x,z:.020+.010*np.sin(z*2.3+x*.8)*np.cos(x*1.7+.4)
    bands=((-w,-.98,0xC98A22),(-.98,-.86,0xF6C64A),(-.86,-.78,LACD),(-.78,0,LAC[1]),(0,.78,LAC[0]),(.78,.86,LACD),(.86,.98,0xF6C64A),(.98,w,0xC98A22))
    for a,b,c in bands:
        for i in range(len(Z)-1):
            q=[(a,Z[i]),(b,Z[i]),(b,Z[i+1]),(a,Z[i+1])];k=1+.07*np.sin(Z[i]*2.3+a);s.add([V(x,y(x,z),z) for x,z in q],[V(.10*np.sin(z*2.3),1,.10*np.cos(z*2.3)) for x,z in q],[np.clip(hexc(c)*k,0,1)]*4,[1]*4,[[0,2,1],[0,3,2]])
    for k in range(6):
        z=-3.05+1.0*k
        for r,c,h in((.40,0xF6C64A,.006),(.30,LACD,.009),(.16,0xFFDE7A,.012)): q=[(0,z-r*1.15),(r,z),(0,z+r*1.15),(-r,z)];s.add([V(x,y(x,t)+h,t) for x,t in q],[V(0,1,0)]*4,[hexc(c)]*4,[1]*4,[[0,2,1],[0,3,2]])
    for e,g in((-3.6,-1),(2.4,1)):
        for k in range(23): x=-w+.05+k*(2*w-.1)/22;q=[(x-.030,e),(x+.030,e),(x+.018+.012*np.sin(k),e+g*.24)];s.add([V(a,.014,b) for a,b in q],[V(0,1,0)]*3,[hexc(0xF6C64A),hexc(0xE0A432),hexc(0xFFDE7A)],[1]*3,[[0,2,1]] if g>0 else [[0,1,2]])
    return s.save('carpet0')
def floor():
    """пол сокровищницы: синие и лиловые плиты, между ними золотые вставки, посередине золотой круг с короной. Ниже 3,5 см"""
    s=S();rng=np.random.default_rng(4150);D=(0x3E4C8C,0x4A58A0,0x34407A,0x54489A);G=(0xE8A62C,0xF6C64A);h=.62
    for i in range(-8,9):
        for j in range(-3,4):
            x,z=i*.65,j*.65
            if (i+j)%2: continue
            if np.hypot(x,z)<1.62 or rng.random()<.05+.5*max(0,(abs(i)-6)/3)**2: continue
            r=h*.96;P=np.array([(x-r+.05,z-.05),(x-.05,z-r+.05),(x+.05,z-r+.05),(x+r-.05,z-.05),(x+r-.05,z+.05),(x+.05,z+r-.05),(x-.05,z+r-.05),(x-r+.05,z+.05)]);flat(s,P,.030,tuple_mix(D[(i*5+j*3)%4],rng.uniform(.92,1.10)),.90,rng)
    for i in range(-8,8):
        for j in range(-3,3):
            x,z=(i+.5)*.65,(j+.5)*.65
            if np.hypot(x,z)<1.70 or rng.random()<.62: continue
            flat(s,np.array([(x-.09,z),(x,z-.09),(x+.09,z),(x,z+.09)]),.026,G[(i+j)%2],.8,rng)
    a=lambda r,n,o=0:[(np.cos(t+o)*r,np.sin(t+o)*r) for t in np.arange(n)*2*np.pi/n]
    for k in range(16): q0,q1=k*np.pi/8+.02,(k+1)*np.pi/8-.02;flat(s,np.array([(np.cos(q0)*1.56,np.sin(q0)*1.56),(np.cos(q1)*1.56,np.sin(q1)*1.56),(np.cos(q1)*1.18,np.sin(q1)*1.18),(np.cos(q0)*1.18,np.sin(q0)*1.18)]),.032,G[k%2],.90,rng)
    flat(s,np.array(a(1.13,20)),.028,0x4A2470,.96,rng);y=.034          # корона не выпуклая: каждый зубец отдельным треугольником
    m=[fan(np.array([(-.50,-.34),(.50,-.34),(.52,-.06),(-.52,-.06)]),y,0xF6C64A)]+[fan(np.array(t),y,0xFFDE7A) for t in([(-.54,-.02),(-.20,-.02),(-.62,.40)],[(.20,-.02),(.54,-.02),(.62,.40)],[(-.24,-.02),(.24,-.02),(0,.52)])]+[fan(np.array([(x+np.cos(t)*r,z+np.sin(t)*r) for t in np.arange(8)*np.pi/4]),y,c) for x,z,r,c in((-.64,.50,.075,0xFFDE7A),(.64,.50,.075,0xFFDE7A),(0,.62,.085,0xFFDE7A),(-.28,-.20,.07,0x3AA8FF),(0,-.20,.08,0xFF3A5A),(.28,-.20,.07,0x3AA8FF))]
    s.mesh(m,.2);return s.save('vaultfloor0')
def gildtree(i):
    """берёза в золотых листьях: светлая кора, жёлтая крона с тёплой глубиной"""
    rng=np.random.default_rng(4120+i);s=S();h=(2.05,1.70)[i];cols=((0xFFD23C,0xFFE878,0xFFBE2A),(0xFFC630,0xFFE060,0xF8AE24))[i]
    bl=[[(V(.04,h+.72,0),(.50,.52,.50)),(V(.12,h+.20,.08),(.66,.52,.62)),(V(-.40,h-.10,.18),(.52,.42,.48)),(V(.48,h-.14,-.18),(.50,.42,.48))],[(V(.0,h+.56,0),(.58,.50,.56)),(V(.40,h+.08,.16),(.54,.44,.50)),(V(-.40,h+.10,-.10),(.56,.46,.52)),(V(.02,h-.10,.42),(.46,.36,.42))]][i]
    s.mesh(birch(rng,h+.2,[c for c,r in bl[1:4]]),.5);crown(s,bl,cols,rng,puff=.38,L=.20,sw=.7,k0=.50,tone='gold')
    for k in range(34):      # опавшие листья под кроной
        a=rng.random()*6.28;q=.25+1.05*np.sqrt(rng.random());y=rng.uniform(0,6.28);c=V(np.cos(a)*q,.022+.006*(k%3),np.sin(a)*q);d=V(np.cos(y),0,np.sin(y))*rng.uniform(.07,.11);e=V(-d[2],0,d[0])*.5;s.add([c-d,c+e,c+d,c-e],[V(0,1,0)]*4,[hx(cols[k%3],z) for z in(.80,.92,1.,.92)],[1]*4,[[0,1,2],[0,2,3]])
    return s.save(f'gildtree{i}')
def heap(rng,ms,parts,n,gap=.128,tris=520,r=(.070,.092)):
    h=sculpt(RG,[ell(c,q,0xB87E1E,B,k=.12) for c,q in parts],.085,tris,noise=.05,nf=9,seed=9,crease=18,jit=.16);ms.append(h);t=trimesh.Trimesh(h.v,h.f,process=False);N=t.face_normals;g=np.nonzero((N[:,1]>.12)&(t.triangles_center[:,1]>.03))[0];A=t.area_faces[g];P=[]
    for k in range(n*8):
        i=g[rng.choice(len(g),p=A/A.sum())];u,w=rng.random(2);u,w=(1-u,1-w) if u+w>1 else (u,w);T=t.triangles[i];p=T[0]+(T[1]-T[0])*u+(T[2]-T[0])*w
        if all(((p-q)**2).sum()>gap**2 for q in P): P.append(p);d=N[i]+rng.normal(size=3)*.30;d/=np.linalg.norm(d);ms.append(coin_(rng,p+d*.012,R.align_vectors([d],[[0,1,0]])[0]*turn(rng.uniform(0,360)),rng.uniform(*r),(0xFFCF48,0xFFD860,0xF0B838)[int(rng.integers(3))]))
        if len(P)>=n: break
def goblet(c,rot,k=1.):
    q=np.arange(10)*2*np.pi/10;F=lambda h,r:rot.apply(np.c_[np.cos(q)*r*k,np.full(10,h*k),np.sin(q)*r*k])+V(*c);return gilt([loft(RG,[F(0,.095),F(.022,.090),F(.04,.030),F(.085,.045),F(.12,.026),F(.17,.085),F(.24,.115),F(.32,.122),F(.33,.105),F(.22,.07)],[0xF0B838]*10,B,crease=26)],.12)
def bar(rng,c,y,k=1.):
    v=np.array([[sx*hw,hh,sz*hl] for hh,hw,hl in((0,.105,.24),(.12,.070,.205)) for sz in(-1,1) for sx in(-1,1)])*k;m=solid(RG,turn(y).apply(v)+V(*c),[[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],0xF0B838,B,0,8);return gilt([m],.14)[0]
def riches(i):
    """0 — россыпь с раскрытым сундуком, кубками и камнями; 1 — слитки горкой, ваза и корона на подушке"""
    s=S();rng=np.random.default_rng(4130+i);ms=[]
    if i==0:
        heap(rng,ms,(((0,-.05,0),(1.02,.66,.72)),((-.70,-.02,.26),(.60,.34,.48)),((.72,-.02,.18),(.56,.38,.50))),95)
        r=turn(14,-9,5);c=V(.10,.60,-.06);b=lambda p,h,col,q=None:slat(tuple(r.apply(V(*p))+c),h,col,q or r)
        for k in range(3): ms.append(b((0,-.15+.14*k,0),(.40-.004*k,.068,.26+.006*(k%2)),LAC[k]))
        gd=[b((x,0,0),(.034,.222,.276),0xF0B838) for x in(-.34,0,.34)]+[b((0,.20,z),(.42,.028,.018),0xF0B838) for z in(-.265,.265)]+[b((0,.07,.285),(.060,.070,.020),0xF0B838)];n=7;a=np.linspace(0,np.pi,n);r2=r*turn(0,-70);lid=lambda x,k:r2.apply(np.c_[np.full(n,x),np.sin(a)*.21*k,np.cos(a)*.27*k])+r.apply(V(0,.43,-.38))+c
        ms.append(loft(RG,[lid(-.40,1.),lid(.40,1.)],[LAC[1]],B,crease=24));gd+=[loft(RG,[lid(x0,1.06),lid(x1,1.06)],[0xF0B838],B,crease=24) for x0,x1 in((-.385,-.315),(-.035,.035),(.315,.385))];ms+=gilt(gd)
        for k in range(20): ms.append(coin_(rng,r.apply(V(rng.uniform(-.30,.30),.20+.06*rng.random(),rng.uniform(-.19,.19)))+c,r*turn(rng.uniform(0,360),rng.uniform(-30,30),rng.uniform(-30,30)),.072))
        ms+=goblet((.86,.30,.36),turn(20,20,14))+goblet((-.92,.22,.40),turn(40,72,10))
        for k,(x,y,z,c_) in enumerate(((-.42,.46,.40,0xFF3A5A),(.52,.42,.46,0x3AA8FF),(-.80,.32,.02,0x3AE08A),(.20,.34,.62,0xC06AFF))): m=crystal(RG,V(x,y-.06,z),V(.3*(-1)**k,1,.3),.20,.085,c_,B,6,em=.55);ms.append(m)
    else:
        for y,m in enumerate((5,4,3,2)):
            for j in range(m): ms.append(bar(rng,(-.42+(j-(m-1)/2)*.225,.01+.122*y,-.10),rng.uniform(-3,3)))
        for j in range(3): ms.append(bar(rng,(-.62+.23*j,.01,.42),rng.uniform(-8,8)))
        heap(rng,ms,(((.62,-.05,.10),(.66,.36,.58)),),46,tris=260)
        q=np.arange(12)*2*np.pi/12;F=lambda h,r_:np.c_[.74+np.cos(q)*r_,np.full(12,h),-.22+np.sin(q)*r_];v=loft(RG,[F(.10,.14),F(.30,.27),F(.62,.31),F(.88,.20),F(1.02,.12),F(1.12,.17),F(1.14,.12)],[LAC[1],LAC[0],LAC[2],LAC[0],LAC[1],LAC[0],LACD],B,crease=30);ms.append(v);ms+=gilt([rod(RG,[V(.74+np.cos(a)*r_,h,-.22+np.sin(a)*r_) for a in np.linspace(0,2*np.pi,15)],[.026]*15,0xF0B838,B,5,crease=40) for h,r_ in((.40,.305),(.80,.255),(1.13,.165))]+[rod(RG,[V(.74+g*.18,.90,-.22),V(.74+g*.38,.96,-.22),V(.74+g*.40,.72,-.22),V(.74+g*.28,.58,-.22)],[.028]*4,0xF0B838,B,5) for g in(-1,1)])
        ms+=[sculpt(RG,[ell((-.42,.60,-.10),(.34,.12,.28),0xC8304A,B,k=.03)],.06,120,noise=.01,nf=5,crease=40)]+put(tiara((0,0,0),.40,.40),(-.42,.86,-.10),188)
        for k in range(12): a=rng.random()*6.28;ms.append(coin_(rng,V(.1+np.cos(a)*rng.uniform(.9,1.2),.02,.15+np.sin(a)*rng.uniform(.55,.75)),turn(rng.uniform(0,360),rng.uniform(-6,6)),.080))
    s.mesh(ms,.6,dist=.35);return s.save(f'riches{i}')
def giltpost():
    """хоругвь: золотой шест на мраморной тумбе, лиловое полотнище с короной с обеих сторон"""
    rng=np.random.default_rng(4140);s=S();ms=[block(rng,(0,.16,0),(.34,.18,.34),MRB[0],.05,.3),block(rng,(0,.40,0),(.24,.08,.24),0x7A7090,.03,.3)]
    ms+=gilt([loftbox3(RG,V(0,.325,0),V(.28,.022,.28),0xF0B838,B),rod(RG,[V(0,.45,0),V(0,3.02,0)],[.055,.045],0xF0B838,B,8),rod(RG,[V(-.52,2.74,0),V(.52,2.74,0)],[.036,.036],0xF0B838,B,7),ball((0,3.12,0),.13,9),rod(RG,[V(0,3.22,0),V(0,3.30,0),V(0,3.50,0)],[.04,.065,.003],0xF0B838,B,6,crease=18)]+[ball((g*.55,2.74,0),.065,7) for g in(-1,1)])
    f=banner(0,2.72,-.05,.88,1.70,2,.9);b=banner(0,2.72,-.05,.88,1.70,4,.9)
    for m in b: m.v=turn(180).apply(m.v)
    s.mesh(ms+f+b,.5,dist=.4);return s.save('giltpost0')
BUILD={'gate5':(frame5,),'leaf5':(leaf5,),'carpet0':(carpet,),'vaultfloor0':(floor,),'gildtree0':(gildtree,0),'gildtree1':(gildtree,1),'riches0':(riches,0),'riches1':(riches,1),'giltpost0':(giltpost,)}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
