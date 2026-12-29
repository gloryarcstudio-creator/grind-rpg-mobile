"""Гоблины, бесы, джинн, мумия и духи: жилистые тела с мышцами, босые лапы с когтями, рваные наряды, хвосты из песка, пламени и тумана.
Как и силачи, лепятся на обычном скелете H, потом brawn.grow переносит их на свой."""
from brawn import *
from hero_defs import crystal
from sculpt import solid
from pets import feather
def ribs(a=.007): return lambda U,T:a*smooth(1.17,1.21,U)*smooth(1.37,1.33,U)*np.cos((U-.0011*np.abs(dt(T,0)))*2*np.pi/.047)*np.exp(-((np.abs(dt(T,0))-62)/34)**4)
def sinew(f,sk,a=.7,abs_=.5,rib=.007,n=18,y0=1.0,col=None):
    """худое туловище: мышцы и рёбра"""
    F=chest(a,abs_);G=ribs(rib);us=np.r_[np.linspace(y0,1.17,5),1.20,1.225,1.248,1.272,1.295,1.32,1.36,1.40,1.445,1.476,1.515];K=lambda U,T:F(U,T)+G(U,T);h=hollow(K);l=lit(.98,1.33,.84,1.06);return f.add(f.T.shell(us,n,col or sk,.002,lambda U,T:l(U,T)*h(U,T),fold=K))
def thin(f,sk,a=.8,x1=.566,n=9,col=None):
    F=biceps(a);us=np.r_[.09,.13,.165,.20,.245,.29,.335,.385,.43,.48,.52,x1];h=hollow(F);l=lit(.05,.2,.94,1.04);return f.both(lambda sd,q:f.A[sd].shell(us,n,col or sk,.003,lambda U,T:l(U,T)*h(U,T),fold=F))
def shins(f,sk,top=.52,n=8,a=1.):
    """голые ноги: икры и колено"""
    F=lambda U,T:a*(.012*g2(np.abs(dt(T,180)),60)*g2(U-.34,.07)+.010*g2(np.abs(dt(T,0)),40)*g2(U-.53,.03)-.006*g2(U-.47,.02));us=np.linspace(.05,top,8);return f.both(lambda sd,q:f.L[sd].shell(us,n,sk,.002,lambda U,T:.86+.16*smooth(.05,.5,U),fold=F))
def paw(H,sd,skin,claw,k=1.,toes=4,turn=8,kw=1.):
    """босая ступня: пятка, свод, растопыренные пальцы с когтями"""
    s=1 if sd=='.L' else -1;b='Foot'+sd;rot=R.from_euler('y',s*turn,degrees=True);n=8;a=np.linspace(-.10*np.pi,1.10*np.pi,n);o=[]
    Z=np.array([-.052,-.034,.010,.055,.100,.128])*k;W=np.array([.022,.034,.038,.046,.058,.050])*k*kw;T=np.array([.050,.084,.108,.082,.052,.036]);rg=[np.c_[np.cos(a)*W[i],np.maximum(np.sin(a),0)*T[i]+.002,np.full(n,Z[i])] for i in range(6)];o.append(loft(H,rg,[skin]*5,b,crease=66))
    for i in range(toes):
        x=(i-(toes-1)/2)*.100/toes*k*kw;f=x*2.6;L=(.060 if i in(1,2) else .048)*k*(1.15 if (i==0)==(s>0) and 0 else 1.);d=np.array([f,0,1.]);d/=np.linalg.norm(d);A=np.array([x*.95,.020,.108*k]);r=.0165*k*(4/toes)**.5
        o.append(rod(H,[A,A+d*L*.45+[0,.012,0],A+d*L*.95+[0,-.002,0]],[r,r*1.05,r*.78],skin,b,6,crease=70));o.append(rod(H,[A+d*L*.80+[0,.004,0],A+d*L*1.25+[0,.004,0],A+d*(L*1.25+.030*k)+[0,-.016,0]],[r*.62,r*.48,.001],claw,b,5,crease=30))
    m=M.join(o);m.v=rot.apply(m.v*[s,1,1])+V(s*.118,0,0)
    if s<0: m.f=m.f[:,::-1]
    return m
def wraps(sf,u0,u1,n,cols,w=1.25,off=.010,k=9,seed=1,tilt=.012,em=0):
    """обмотки: полосы бинта внахлёст, каждая чуть перекошена"""
    rng=np.random.default_rng(seed);h=(u1-u0)/n;o=[]
    for i in range(n): p,a=rng.uniform(0,360),rng.uniform(.4,1.)*tilt;o.append(sf.band(u0+h*(i+.5),h*w,off+rng.uniform(0,.004)+.002*(i%2),cols[i%len(cols)],k,tilt=lambda t,p=p,a=a:a*np.cos(rad(t-p)),edge=rgb(cols[i%len(cols)],.80)))
    return o
def tuft(sf,ps,cols,L=.06,w=.020,off=.0,down=1.,bone=None):
    """клочья меха: клинья, что торчат вниз и наружу"""
    o=[]
    for i,(u,t) in enumerate(ps):
        c,x,y,z=sf.frame(u,t,off);d=z*.55-y*down;d/=np.linalg.norm(d);o.append(sf.put(rod(sf.H,[c-d*.012,c+d*L*.40+z*.006,c+d*L*(1+.25*((i*7)%3-1))],[w,w*.85,.001],cols[i%len(cols)],'Chest',4,crease=24)))
    return o
def grade(m,k,cols,em=None):
    """плавный переход цвета: k у каждой вершины от 0 до 1"""
    C=np.array([hexc(c) for c in cols]);x=np.clip(k,0,1)*(len(C)-1);i=np.minimum(x.astype(int),len(C)-2);q=C[i]*(1-(x-i))[:,None]+C[i+1]*(x-i)[:,None];m.cc=q[m.f];m.fc=m.cc.mean(1)
    if em is not None: m.em=np.clip((np.asarray(em(np.clip(k,0,1)))*np.ones(len(m.v)))[m.f].mean(1),0,1)
    return m
def tongue(r,c,d,L,w,b,cols,bend=.18,side=None,n=6,em=.95,flat=.62):
    """язык пламени: гнётся волной и сходит в остриё, цвет меняется плавно"""
    d=V(*d);d=d/np.linalg.norm(d);c=V(*c);s=V(*side) if side is not None else np.cross(d,V(0,0,1));s=s/max(1e-6,np.linalg.norm(s));ts=np.array([0,.14,.34,.56,.78,1.]);P=[c+d*L*t+s*L*bend*np.sin(t*4.6)*(.35+t*.65) for t in ts];m=rod(r,P,np.array([.55,1.,.98,.70,.36,.02])*w,cols[0],b,n,em=em,crease=80,sy=flat);return grade(m,(m.v-c)@d/L,cols,lambda k:np.full(len(k),em))
def tail(H,prof,tab,tw=0.,dz=.9,lean=0.,wave=0.):
    """вместо ног: поверхность, что сходит на нет. prof {высота:радиус}, tab {высота:{кость:доля}}, tw — закрутка в градусах на метр"""
    ra=curve(prof);top=max(prof)
    def at(u,t):
        u=np.asarray(u,float);q=rad(t+tw*(top-u));r=np.maximum(ra(u),.002);h=top-u;return np.stack([np.sin(q)*r+wave*np.sin(h*7.)*h,np.broadcast_to(u,q.shape),np.cos(q)*r*dz-lean*np.maximum(0,h-.35)**1.4],-1)
    return Surf(H,at,lambda P:table(H,np.asarray(P).reshape(-1,3)[:,1],tab),(top+min(prof))/2)
TAIL={.02:{'Cape3':1.},.24:{'Cape3':.6,'Cape2':.4},.36:{'Cape2':1.},.52:{'Cape2':.4,'Cape1':.6},.62:{'Cape1':1.},.78:{'Cape1':.3,'Body':.7},.90:{'Body':1.},1.04:{'Hips':.6,'Body':.4},1.12:{'Hips':.5,'Abdomen':.5}}
def tailbones(r):
    for bn,q in dict(Cape1=(0,.80,-.01),Cape2=(0,.55,-.02),Cape3=(0,.26,-.06)).items(): i=r.i(bn);r.pos[i]=V(*q);r.par[i]=0 if bn=='Cape1' else r.i('Cape1' if bn=='Cape2' else 'Cape2')
def necklace(T,n,col,c2,cord,u0=1.452,u1=1.33,L=.036,r=.010,off=.012):
    """бусы из клыков на шнуре"""
    t=np.linspace(-86,86,15);U=lambda x:u1+(u0-u1)*(np.abs(x)/86.)**1.7;o=[T.strap(np.c_[U(t),t],.010,.008,cord,off)]
    for i in range(n): x=-58+116*i/(n-1);c,X,Y,Z=T.frame(float(U(np.array(x))),x,off+.006);l=L*(1.35 if i==n//2 else 1.);o.append(T.put(rod(T.H,[c+Y*.006,c-Y*l*.45+Z*.004,c-Y*l],[r,r*.8,.001],col if i%2 else c2,'Chest',5,crease=30)))
    return o
# ---------- наряды ----------
GR1=0x7FA63A;GR2=0x5E8230;GRL=0xA6C45A
def goblin(H,rider=False):
    """гоблин: пузо, рёбра, рваная безрукавка с мехом, короткие штаны с заплатой, обмотки, босые лапы"""
    v_=0x8A4A2A;v2=0x5E3020;pt=0x6B4A34;red=0xB4402E;w1=0xC9B48A;w2=0xA8946A;l2=0x3A2620;br=0xC98A32;bn=0xE8DAB8;fu=0xA88A62
    f=Lean(H,False,.92,.90,belly=.046,ak=.86,lk=.86,tuck=.42);T=f.T;sinew(f,GR1,.55,.2,.006,16,col=lambda u,t:GRL if np.abs(dt(t,0))<34 and u<1.40 else GR1);f.add(T.stud(1.075,0,.012,.003,GR2,6,.004))
    thin(f,GR1,.9);f.hands(GR2);shins(f,GR1,.50);f.both(lambda sd,q:paw(H,sd,GR2,0x3A3426,1.10,4))
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.07,0),H.pos[H.i('Neck')]+V(0,.0,.004),H.pos[H.i('Neck')]+V(0,.09,.012)],[.075,.062,.058],GR1,'Neck',8,crease=70))
    # штаны до колен и заплата
    f.trunk(pt,y0=.845,y1=1.02,off=.006,n=12);f.legs(lambda u,t:0x8A6A48 if .62<u<.74 and 10<dt(t,0)<92 else pt,y0=.47,k=6,off=.010,fold=creases(.007,1.,.3,.52,.07,1.));f.both(lambda sd,q:f.L[sd].shell([.435,.49],8,rgb(pt,.8),lambda U,t:.016+.0*U,fold=lambda U,t:.012*np.cos(rad(t)*4)))
    # обмотки на руках и голенях
    f.both(lambda sd,q:[wraps(f.A[sd],.415,.555,4,(w1,w2),1.2,.007,8,3+q,.010),wraps(f.L[sd],.13,.33,5,(w2,w1),1.2,.008,8,7+q,.012)])
    # безрукавка нараспашку: кожа, меховая опушка, шнуровка, косой край
    f.add(T.shell([1.04,1.12,1.21,1.30,1.38,1.44,1.478],12,v_,lambda U,t:.018+.012*smooth(1.12,1.03,U)+.012*smooth(1.40,1.47,U),lit(1.0,1.4,.80,1.08),36,324,rim=.012,crease=46),hem(T,.90,1.05,12,v_,v2,36,324,.030,.056,7,.4,.010,3,torn(9,.09,.2)),*[T.strap([(1.03,s_*37),(1.20,s_*37),(1.36,s_*37),(1.465,s_*40)],.020,.036,v2) for s_ in(-1,1)],*[T.strap([(u,-37),(u-.012,0),(u,37)],.008,.034,w1) for u in((1.135,) if rider else (1.135,1.215))])
    rng=np.random.default_rng(4);f.add(tuft(T,[(1.478-.004*(i%2),x) for i,x in enumerate(np.linspace(46,314,13))],(fu,rgb(fu,.78),rgb(fu,1.18)),.075,.026,.022,.9))
    f.add(T.box(1.20,120,.034,.030,.004,rgb(v_,1.35),.020,12),T.box(1.27,-70,.030,.026,.004,rgb(v_,.70),.020,-9))
    f.add(necklace(T,5,bn,0xCDBB92,l2,1.45,1.345,.040,.011,.010))
    if not rider: f.add(hem(T,.64,1.03,5,red,v2,-34,34,.030,.075,3,0,.006,4,torn(8,.08,.1),legs=f.L),hem(T,.62,1.03,6,red,v2,146,214,.030,.090,3,.5,.006,4,torn(8,.08,.4),legs=f.L))
    f.belt(1.03,.046,l2,br,off=.034,n=12,buckle=(.034,.030));f.add(T.pouch(.985,58,.038,.042,.026,0x7A5230,0x5A3A24,br,.040))
    # наплечник из крышки котла
    A=f.A['.L'];f.add(A.shell([.085,.13,.175,.205],8,br,lambda U,t:.020+.018*g2(U-.13,.05),t0=-104,t1=104,rim=.010,crease=40),A.band(.200,.014,.030,0x7A4A22,8,-104,104),*[A.stud(.150,t,.011,.010,0xF0C060,5,.034) for t in(-50,0,50)]);return f.done()
def imp(H):
    """бес: пепельная кожа с раскалёнными трещинами, сбруя крест-накрест, цепи на запястьях, лапы с когтями"""
    ash=0x5E565C;a2=0x4A434A;al=0x746A70;em=0xFF7A2A;le=0x5A2E26;l2=0x2E1A18;ir=0x6A6570;i2=0x3E3A44;cl=0x2A2428;pt=0x2E2A30
    f=Lean(H,False,1.10,1.00,belly=.0,ak=1.08,lk=1.02,tuck=.42);T=f.T;sinew(f,ash,.95,.85,.004,20);thin(f,ash,1.15,n=10);f.hands(a2);shins(f,a2,.55,9,1.3);f.both(lambda sd,q:paw(H,sd,a2,cl,1.24,3,10,1.05))
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.08,-.004),H.pos[H.i('Neck')]+V(0,.0,.0),H.pos[H.i('Neck')]+V(0,.09,.012)],[.092,.074,.070],ash,'Neck',8,crease=70))
    # трещины светятся изнутри
    lava=lambda s,p,w,o=.010:s.strap(p,w,.004,em,o,em=1,taper=True)
    f.add(lava(T,[(1.43,-34),(1.385,-22),(1.35,-28),(1.30,-14),(1.25,-18)],.016,.020),lava(T,[(1.35,-28),(1.325,-44),(1.29,-50)],.012,.020),lava(T,[(1.30,-14),(1.285,2),(1.25,10)],.011,.016),lava(T,[(1.20,30),(1.16,22),(1.11,28)],.012,.016),lava(T,[(1.42,150),(1.36,160),(1.30,152),(1.24,162)],.014,.020))
    f.both(lambda sd,q:[lava(f.A[sd],[(.15,60),(.19,46),(.22,62),(.27,50)],.012,.018),lava(f.L[sd],[(.42,-30),(.37,-14),(.32,-24),(.27,-10)],.012,.014)])
    # сбруя, кольцо, рваная юбка, пояс с черепком
    o=[]
    for s_ in(-1,1): o+=[T.strap([(1.455,s_*46),(1.38,s_*32),(1.30,s_*16),(1.235,s_*4)],.034,.030,le,edge=rgb(le,1.6)),T.strap([(1.235,s_*4),(1.15,s_*18),(1.05,s_*36)],.030,.026,le,edge=rgb(le,1.6)),T.strap([(1.455,s_*140),(1.34,s_*166),(1.24,180)],.034,.032,le),T.strap([(1.24,180),(1.12,s_*160),(1.03,s_*146)],.030,.028,le)]
    f.add(o,T.stud(1.235,0,.034,.014,ir,8,.026),T.stud(1.235,0,.018,.022,em,6,.026,1),T.stud(1.24,180,.032,.012,ir,8,.030))
    f.trunk(pt,y0=.845,y1=1.02,off=.006,n=12);f.legs(pt,y0=.52,k=6,off=.010,fold=creases(.008,1.,.3,.56,.07,1.));f.add(hem(T,.58,1.03,14,le,l2,16,344,.028,.105,7,.4,.012,4,torn(9,.15,.3),legs=f.L),hem(T,.48,1.03,5,l2,em,-17,17,.036,.115,2,0,.004,4,torn(9,.06),legs=f.L,trimw=.012));f.belt(1.03,.054,l2,ir,off=.036,n=14,buckle=(.040,.032));f.add(*[T.stud(1.03,t,.015,.010,ir,6,.040) for t in(40,75,-40,-75,130,-130)])
    # браслеты с обрывками цепи, поножи
    f.both(lambda sd,q:[f.A[sd].shell([.42,.47,.52,.548],8,i2,lambda U,t:.014+.006*g2(U-.548,.03),rim=.010,crease=30),f.A[sd].band(.430,.016,.024,ir,8),f.A[sd].band(.540,.016,.026,ir,8),f.L[sd].shell([.16,.22,.30,.38],6,i2,lambda U,t:.018+.012*np.maximum(0,np.cos(rad(t))),t0=-70,t1=70,rim=.010,crease=30),f.L[sd].band(.20,.018,.020,le,8),f.L[sd].band(.33,.018,.022,le,8)])
    for sd,s in SD:
        c,X,Y,Z=f.A[sd].frame(.485,182,.020)
        for i in range(3): p=c+V(0,-.030-.034*i,.0);an=np.linspace(0,2*np.pi,8);ax=V(1,0,0) if i%2 else V(0,0,1);f.add(rod(H,[p+ax*np.cos(a)*.013+V(0,1,0)*np.sin(a)*.024 for a in an],[.0065]*8,ir,'LowerArm'+sd,4,crease=30))
    return f.done()
def imptail(r,col,tip):
    """хвост с шипом на кончике: три кости качаются сзади"""
    y=r.pos[0][1];Z=[V(0,y+.02,-.12),V(0,y-.16,-.26),V(0,y-.34,-.36)];o=[]
    for bn,q in zip(('Tail1','Tail2','Tail3'),Z): i=r.i(bn);r.pos[i]=q;r.par[i]=0 if bn=='Tail1' else r.i('Tail1' if bn=='Tail2' else 'Tail2')
    P=[V(0,y+.07,-.07),Z[0],Z[1],Z[2],V(0,y-.44,-.46),V(0,y-.46,-.58)];m=rod(r,P,[.042,.040,.030,.024,.019,.014],col,'Tail1',6,crease=70);t=np.clip(-(m.v[:,2]+.07)/.40,0,1)*3;m.w[:]=0
    for k,bn in enumerate(('Body','Tail1','Tail2','Tail3')): m.w[:,r.i(bn)]=np.maximum(0,1-np.abs(t-k))
    e=P[-1];o.append(m);o.append(solid(r,np.array([e+V(0,0,.02),e+V(.050,.0,-.02),e+V(0,.012,-.05),e+V(-.050,0,-.02),e+V(0,.02,-.13),e+V(0,-.014,-.05)]),[[0,1,2],[0,2,3],[2,1,4],[3,2,4],[0,5,1],[0,3,5],[1,5,4],[5,3,4]],tip,'Tail3',0,10));return o
def imp_archer(H):
    """бес-стрелок: кожаный жилет со шнуровкой, наручи, повязка на бёдрах, мягкие сапоги"""
    ash=0x6A5F66;a2=0x544A52;em=0xFF7A2A;le=0x3E343A;l2=0x241E24;v_=0x5A2E26;tr=0xA0522A;pt=0x2E2A32;ir=0x7A7480
    f=Lean(H,False,.98,.96,ak=.94,lk=.96,baggy=.018,tuck=.40);T=f.T;sinew(f,ash,.8,.4,.004,14,1.28);thin(f,ash,.95,n=8);f.hands(a2)
    f.trunk(v_,y0=.90,y1=1.40,off=.012,fold=creases(.003,1.2,.4),n=14);f.add(*[T.strap([(1.40,s_*52),(1.445,s_*56),(1.475,s_*90),(1.445,s_*124),(1.40,s_*128)],.050,.020,v_,edge=tr) for s_ in(-1,1)],T.band(1.402,.018,.024,tr,14),T.lace([1.10,1.16,1.22,1.28,1.34],10,tr,0.,.008,.006,.016),T.shell([1.03,1.18,1.33,1.40],10,le,lambda U,t:.020+.0*U,lit(1.0,1.35,.82,1.08),62,298,rim=.010,crease=40))
    f.add(*[T.strap(p,.012,.006,em,.018,em=1,taper=True) for p in([(1.445,-20),(1.41,-10),(1.385,-18)],)]);f.both(lambda sd,q:f.A[sd].strap([(.17,60),(.21,44),(.245,60),(.29,48)],.011,.005,em,.014,em=1,taper=True))
    sling(f,DOWN,.034,.032,l2,ir);f.add(hem(T,.62,1.03,14,v_,tr,20,340,.020,.085,7,.2,.010,4,torn(9,.12,.1),legs=f.L));f.belt(1.03,.048,l2,ir,off=.030,n=12);f.add(T.pouch(.98,-64,.036,.040,.024,le,l2,ir,.034))
    f.bracer(.385,.552,le,tr,.012,flare=.010,n=8,lace=tr);A=f.A['.L'];f.add(A.shell([.09,.14,.19,.225],8,le,lambda U,t:.018+.014*g2(U-.14,.05),t0=-100,t1=100,rim=.010,crease=40),spikes(A,[(.15,t) for t in(-40,0,40)],0xC9BBA8,.055,.015,.030))
    f.trunk(pt,y0=.845,y1=.95,off=.004,n=12);f.legs(pt,k=8,fold=creases(.006,1.,.3,.50,.06,1.));f.boots(0x4A2A24,0x1A1416,.38,None,straps=2,strapc=l2,buckle=ir,point=.9,toe=le);return f.done()
def djinn(H):
    """джинн: мускулистый торс, золотые обручи, ожерелье, пояс-платок, вместо ног песчаный вихрь"""
    sk=0x6E44A6;sl=0x8A5CC0;GO=0xE0A93E;G2=0xA8742A;tl=0x3CF0D0;red=0xB43A34;w=0xF4EAD2;sd4=(0xC58F45,0xE8BC6C,0xF7DE9E,0xFFF0C0)
    f=Lean(H,False,1.20,1.04,ak=1.20);T=f.T;bare(f,sk,1.05,.95,n=26);limbs_(f,sk,1.15,n=12);f.both(lambda sd,q:[palm(H,sd,sl,1.14,curl=.95),[rod(H,p,[.0095,.007,.001],0xF2D98A,'Wrist'+sd,4,crease=30) for p in claws(H,sd,1.14,.95)]])
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.09,-.006),H.pos[H.i('Neck')]+V(0,.0,.0),H.pos[H.i('Neck')]+V(0,.10,.008)],[.105,.082,.074],sk,'Neck',9,crease=70))
    f.add(*[T.stud(1.318,s_*41,.012,.004,0x523080,8,.024) for s_ in(-1,1)])
    # обручи, оплечье из пластин с камнем
    f.both(lambda sd,q:[f.A[sd].band(.232,.034,.030,GO,12,edge=G2),f.A[sd].stud(.232,70,.017,.014,tl,6,.030,1),f.A[sd].shell([.44,.475,.52,.553],10,GO,lambda U,t:.012+.012*g2(U-.44,.03)+.010*g2(U-.553,.02),rim=.010,crease=30),f.A[sd].band(.497,.014,.022,red,10)])
    f.add(T.shell([1.395,1.42,1.455,1.482],20,lambda u,t:(GO if int(((t+180)%360)//18)%2 else 0x1F8A9A) if u<1.45 else G2,lambda U,t:.030+.014*smooth(1.46,1.395,U),rim=.010,crease=26),T.band(1.395,.014,.046,GO,20),T.stud(1.352,0,.036,.012,GO,8,.032),T.stud(1.352,0,.022,.022,tl,6,.032,1),*[T.stud(1.378,s_*t,.012,.014,red,5,.040) for s_ in(-1,1) for t in(26,52)])
    # платок вокруг бёдер, узел и концы
    f.add(T.shell([.985,1.02,1.055,1.085],16,red,lambda U,t:.028+.010*g2(U-1.03,.03),fold=creases(.006,1.6,.5,None,.05,2.),rim=.010,crease=50),T.band(1.090,.012,.030,GO,16),T.stud(1.03,24,.030,.026,GO,8,.032),hem(T,.62,1.02,4,red,GO,12,40,.040,.185,3,0,.010,4,lambda t:.10*np.cos(rad(t)*4)),hem(T,.74,1.02,3,rgb(red,.8),GO,30,52,.046,.180,3,.6,.010,4))
    # вместо ног песчаный смерч: souls.py
    return f.done()
def claws(H,sd,k,curl):
    """концы пальцев раскрытой ладони, чтобы приставить когти"""
    s=1 if sd=='.L' else -1;C=V(.655,1.415,.045);q=lambda p:((V(*p)-C)*k+C)*[s,1,1];o=[]
    for i in range(4):
        z=.0835-.0252*i;f=(.10,.02,-.06,-.16)[i];n=(.92,1.0,.95,.78)[i];d=(0,.10,.22,.42)[i]*curl;w=-.10-.25*d;c=V(.696,1.431,z)
        for L in(.0,.038,.030,.024): c=c+V(np.cos(w)*np.cos(f),np.sin(w),np.sin(f))*L*n;w0=w;w-=.24*curl+.5*d
        D=V(np.cos(w0)*np.cos(f),np.sin(w0),np.sin(f));o.append([q(c-D*.008),q(c+D*.014),q(c+D*.040+V(0,-.010,0))])
    return o
def mummy(H):
    """мумия: бинты внахлёст на каждой части тела, в прорехах тёмная кожа, оплечье и набедренник фараона"""
    w=0xB7A47C;w2=0x96825C;w3=0x7A6646;dk=0x4A3C2C;GO=0xE0A93E;G2=0xA8742A;bl=0x1F6FB0;tl=0x3CF0D0;red=0x8A3A2C
    f=Lean(H,False,1.12,1.00,ak=1.04,lk=1.04);T=f.T;f.add(T.shell(np.r_[.845,.95,1.05,1.15,1.25,1.34,1.40,1.45,1.49],14,dk,.0));f.sleeve(dk,off=.0,k=6);f.legs(dk,off=.0,k=6);f.hands(w2)
    C=(w,w2,w,w3,w2);rng=np.random.default_rng(11)
    f.add(wraps(T,.90,1.42,10,C,1.35,.012,14,21,.030),wraps(T,1.02,1.30,3,(w,),.7,.022,14,5,.075));f.both(lambda sd,q:[wraps(f.A[sd],.10,.56,8,C,1.25,.010,8,31+q,.014),wraps(f.L[sd],.10,.90,11,C,1.22,.011,8,41+q,.022)])
    f.both(lambda sd,q:[f.A[sd].shell([.40,.44,.49,.525],10,GO,lambda U,t:.022+.010*g2(U-.40,.03),rim=.010,crease=30),f.A[sd].band(.462,.018,.032,bl,10),shoe(H,sd,w2,w3,k=1.0),f.L[sd].band(.115,.045,.018,w,8)])
    # оплечье: три ряда бусин-пластин
    f.add(*[T.shell([a,a+.022,a+.040],20,lambda u,t,i=i:((GO,bl,0x2AA39A)[(int(((t+360)%360)//18)+i)%3] if i<2 else GO),lambda U,t,o_=o_:o_,rim=.010,crease=26) for i,(a,o_) in enumerate(((1.355,.040),(1.398,.034),(1.440,.028)))],T.stud(1.30,0,.046,.010,GO,8,.032),T.stud(1.30,0,.030,.022,tl,6,.032,1),*[T.strap([(1.30,s_*10),(1.325,s_*26),(1.362,s_*40)],.020,.040,GO) for s_ in(-1,1)])
    # набедренник: складчатый лён, полосатый передник, пояс
    f.add(hem(T,.60,1.03,28,w,GO,22,338,.040,.100,14,0,.009,4,None,legs=f.L),hem(T,.44,1.03,4,bl,GO,-17,17,.052,.125,2,0,.003,4,lambda t:-.03*np.cos(rad(t)*5),legs=f.L));f.add(*[T.strap([(1.0,s_*7),(.92,s_*7.5),(.87,s_*8)],.018,.072,GO) for s_ in(-1,1)]);f.belt(1.035,.056,red,GO,off=.034,buckle=(.044,.036));f.add(T.stud(1.035,0,.026,.018,tl,6,.040,1));return f.done()
def spirit(H):
    """дух стужи: облегающий лиф с узорами инея, широкие рукава с ледяной бахромой, подол тает в туман"""
    b1=0x9CD0F0;b2=0x3466A8;b3=0x23407A;ic=0xC9F0FF;wh=0xF0FCFF;dk=0x1F3E64
    f=Lean(H,True,1.10,1.10,bust=.35,ak=1.0,puff=.006,cuff=.052);T=f.T;f.trunk(b2,y0=.96,off=.006,n=16,fold=pleat(.005,10,.2,1.2,1.0));f.sleeve(b2,x1=.545,n=10,k=8,fold=creases(.005,1.,.5,.31,.05,1.))
    f.both(lambda sd,q:[f.A[sd].shell([.545,.550],10,ic,.006,rim=.020),f.A[sd].band(.520,.022,.012,ic,10),palm(H,sd,b1,1.0,curl=.9),[rod(H,p,[.0085,.006,.001],wh,'Wrist'+sd,4,em=.5,crease=30) for p in claws(H,sd,1.,.9)],[crystal(H,f.A[sd].at(.535,t,.004),V(.10*q,-1,0),.050+.030*(i%2),.013,ic,'LowerArm'+sd,4,em=.25) for i,t in enumerate(range(105,260,24))]])
    # лиф, пояс, звезда инея
    f.add(T.shell([1.06,1.14,1.22,1.30,1.36],12,b1,lambda U,t:.014,lit(1.0,1.36,.86,1.10),-58,58,rim=.010,crease=50),*[T.strap([(1.06,s_*57),(1.20,s_*55),(1.36,s_*56),(1.45,s_*46)],.016,.024,ic) for s_ in(-1,1)],T.lace([1.10,1.16,1.22,1.28],9,ic,0.,.006,.004,.018),T.stud(1.345,0,.034,.012,ic,6,.022),T.stud(1.345,0,.022,.020,wh,6,.022,1),*[T.strap([(1.345,0),(1.345+.052*np.cos(a),44*np.sin(a))],.012,.008,wh,.024,em=.4,taper=True) for a in np.arange(6)*np.pi/3+.5])
    # меховой ворот из инея и сосульки на плечах
    f.add(tuft(T,[(1.470-.012*(i%2),x) for i,x in enumerate(np.arange(16)*22.5)],(ic,b1,wh),.070,.028,.020,.7));f.both(lambda sd,q:[crystal(H,f.A[sd].at(u,t,.012),V(.45*q,1,-.12+.004*t),L,.026,ic,'Shoulder'+sd,5,em=.18) for u,t,L in((.12,0,.15),(.16,40,.10),(.16,-40,.11),(.19,0,.09))])
    f.belt(1.045,.040,b3,ic,off=.018,n=12,edge=ic,buckle=(.026,.022))
    # подол заменяет вьюга: souls.py
    return f.done()
def shard(W,y,t,L,w,cols,off=.014,em=lambda x:.30*x,n=5,lift=.030):
    """лоскут, что лежит на хвосте и сходит в острый конец"""
    us=y-L*np.linspace(0,1,n);k=np.array([1.,1.02,.86,.52,.03])[:n];r=np.maximum(np.linalg.norm(W.at(us,np.full(n,t))*[1,0,1],axis=1),.03);P=[]
    for j in(-1,0,1): P.append(W.at(us,t+j*np.degrees(w*k/2/r),off+lift*np.linspace(0,1,n)+(.012 if j==0 else 0)))
    P=np.stack(P,1);m=W.mesh(P,cols[0],None,0,60);g=grade(m,np.repeat(np.linspace(0,1,n),3),cols,em);nn=np.repeat(W.normal(us,np.full(n,t)),3,axis=0);q=np.cross(g.v[g.f[:,1]]-g.v[g.f[:,0]],g.v[g.f[:,2]]-g.v[g.f[:,0]])
    if (q*nn[g.f].mean(1)).sum()<0: g.f=g.f[:,::-1];g.cc=g.cc[:,::-1]
    b=M(g.v.copy(),g.f[:,::-1],g.fc*.6,g.w,g.em,60,None,g.cc[:,::-1]*.6);return [g,b]
def cinder(H):
    """огневик: обугленная порода с раскалёнными трещинами. Пламя вместо ног, на спине и руках рисует souls.py"""
    CH=0x2A2026;C2=0x43343A;C3=0x5E4A4C;LA=0xD8400F;HO=0xFF7A1A;OR=0xFFA030;SU=0xFFD040
    f=Lean(H,False,1.20,1.06,ak=1.16);T=f.T;F=both(chest(1.25,1.2),pleat(.010,7,.3,1.5,.95));us=np.r_[np.linspace(.96,1.24,8),1.30,1.36,1.42,1.47,1.515];m=T.shell(us,18,CH,.004,None,fold=F,crease=30);d=np.concatenate([F(np.full(18,u),np.arange(18)*20.) for u in us])
    # снизу торс ещё раскалён, выше остывает до угля
    heat=smooth(1.13,.97,m.v[:,1]);grade(m,.52+d*14-heat*0,(CH,CH,C2,C3));h=heat[m.f].mean(1);k=grade(M(m.v,m.f,m.fc,m.w,None,60),heat*1.1-.1,(LA,HO,OR,SU)).cc;m.cc=m.cc*(1-heat[m.f][...,None])+k*heat[m.f][...,None];m.em=np.clip(h*1.15-.1,0,.96);f.add(m)
    G=both(biceps(1.25),lambda U,t:.008*np.cos(rad(t)*4+U*14));ua=np.r_[.09,.14,.18,.22,.27,.32,.38,.44,.50,.57]
    lava=lambda s,p,w,o=.010,c=HO:s.strap(p,w,.004,c,o,em=1,taper=True)
    for sd,q in SD:
        A=f.A[sd];m=A.shell(ua,10,CH,.004,None,fold=G,crease=30);d=np.concatenate([G(np.full(10,u),np.arange(10)*36.) for u in ua]);grade(m,.50+d*13,(CH,CH,C2,C3));f.add(m,fist(H,sd,0x3A343C,1.18))
        f.add(lava(A,[(.13,64),(.17,44),(.205,60),(.25,46),(.29,58)],.017),lava(A,[(.17,44),(.20,20),(.235,14)],.013,.010,OR),lava(A,[(.12,-70),(.18,-96),(.23,-78),(.29,-100)],.015),lava(A,[(.34,70),(.39,50),(.43,68),(.49,52),(.54,64)],.017),lava(A,[(.35,-60),(.41,-84),(.47,-66),(.53,-86)],.015,.010,OR),lava(A,[(.33,170),(.40,186),(.46,168),(.53,184)],.015))
    # трещины: грудина, рёбра, бока и вся спина, потому что игрок чаще видит его сверху и сзади
    f.add(lava(T,[(1.45,6),(1.40,-4),(1.35,5),(1.29,-5),(1.22,6),(1.14,-3),(1.05,4)],.026,.012,OR),lava(T,[(1.40,-4),(1.415,-22),(1.39,-40),(1.41,-58)],.018),lava(T,[(1.40,-2),(1.42,24),(1.385,42),(1.41,60)],.018),lava(T,[(1.29,-5),(1.265,-26),(1.28,-44),(1.24,-62)],.018),lava(T,[(1.29,-5),(1.26,22),(1.28,42),(1.235,60)],.018),lava(T,[(1.16,0),(1.13,-24),(1.15,-46)],.016),lava(T,[(1.16,0),(1.12,26),(1.15,48)],.016),
        lava(T,[(1.47,178),(1.41,186),(1.35,175),(1.28,184),(1.20,176),(1.10,183),(1.02,178)],.030,.012,OR),*[lava(T,[(u,180),(u+.026,180+s*20),(u-.006,180+s*38),(u+.022,180+s*58)],.019) for u in(1.40,1.29,1.18) for s in(-1,1)],*[lava(T,[(1.44,180+s*60),(1.38,180+s*74),(1.32,180+s*62),(1.25,180+s*78)],.015) for s in(-1,1)])
    return f.done()
def ghost(H):
    """плакальщица: лиф, широкие рваные рукава, саван в три слоя, низ растворяется"""
    W1=0xDDF5EE;W2=0xA8D8D2;W3=0x6FB4BC;DK=0x24424E;GL=0x9CFFF6
    f=Lean(H,True,1.04,1.02,bust=.45,ak=.98,puff=.004,cuff=.058);T=f.T;f.trunk(W2,y0=.90,off=.004,n=16,fold=pleat(.005,9,.4,1.25,.95));f.sleeve(W2,x1=.530,n=10,k=8,fold=creases(.005,1.,.5,.31,.05,1.))
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.05,-.002),H.pos[H.i('Neck')]+V(0,.0,.0),H.pos[H.i('Neck')]+V(0,.09,.006)],[.066,.054,.050],W1,'Neck',8,crease=70))
    def sl(sd,q):
        A=f.A[sd];o=[palm(H,sd,W1,1.0,curl=1.)]
        for i,t in enumerate(range(0,360,45)): L=.09+.10*((i*5)%3)/2+(.10 if 120<t<250 else 0);c,X,Y,Z=A.frame(.520,t,.004);m=feather(H,c,V(.35*q,-1,-.10),Z,L,.036,[W2,W3,GL],'LowerArm'+sd,seg=3,tip=.05);m.em[:]=.2;o.append(m)
        return o
    f.both(sl)
    # перекрещенный платок на груди и рваная накидка на плечах
    f.add(T.shell([1.30,1.36,1.41,1.45,1.482],16,W1,lambda U,t:.018+.020*smooth(1.42,1.30,U),lit(1.28,1.46,.86,1.06),rim=.010,crease=50,fold=pleat(.006,8,.2,1.46,1.30)),*[shardT(T,1.34,x,.17+.09*(i%3)/2,.078,(W1,W1,W2,W3)) for i,x in enumerate(np.arange(11)*360/11)],T.band(1.045,.030,.012,W3,12),T.strap([(1.05,14),(.94,17),(.84,15)],.030,.030,W3,taper=False),T.strap([(1.05,4),(.96,4),(.88,7)],.026,.032,W1),T.stud(1.045,9,.020,.016,GL,6,.018,.8))
    # саван ниже пояса прозрачный: souls.py
    return f.done()
def shardT(T,y,t,L,w,cols): return shard(T,y,t,L,w,cols,.040,lambda x:.12+.1*x,lift=.012)
