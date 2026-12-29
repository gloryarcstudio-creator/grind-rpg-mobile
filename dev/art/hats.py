"""Уборы врагов-людей. Игрок смотрит сверху, поэтому голова врага это почти один затылок и темя: у каждого рода свой силуэт.
Лепятся вокруг ещё не увеличенной головы (темя около y=1.92), как шлемы в helms.py."""
from sculpt import *
from pets import feather
from titan import flame
from helms import ring as disc,panel,tail,stud,GOLD
import fur
HB='Head'
un=lambda v:v/np.linalg.norm(v)
def shell(H,rows,paint,crease=30,back=None,flip=False):
    """оболочка из колец (снизу вверх, у полей изнутри наружу: flip); paint(угол, доля высоты, номер ряда) -> цвет; back — цвет изнанки"""
    R=np.array(rows,float);r,n=R.shape[:2];v=R.reshape(-1,3);f=[];c=[]
    for i in range(r-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;k=hexc(paint((j+.5)*2*np.pi/n,(i+.5)/(r-1),i));q=[[a,a+n,b+n],[a,b+n,b]];f+=[x[::-1] for x in q] if flip else q;c+=[k,k]
    if back is not None: q=len(f);f+=[x[::-1] for x in f[:q]];c+=[hexc(back)]*q
    return M(v,np.array(f),np.array(c),wrow(H,len(v),HB),np.zeros(len(f)),crease)
def ell_ring(y,rx,rz,z=0.,n=24,wave=None):
    a=np.arange(n)*2*np.pi/n;w=wave(a) if wave else 0
    return np.c_[np.cos(a)*rx,np.full(n,y)+w,np.sin(a)*rz+z]
def comb(H,pts,ws,hs,col,x=0.):
    """гребень по середине головы: брусок со скошенным верхом вдоль точек (y,z); ws — полуширина, hs — высота"""
    P_=np.array(pts,float);d=np.gradient(P_,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];rows=[]
    for (y,z),(dy,dz),w,h in zip(P_,d,ws,hs):
        n=np.array([-dz,dy]) if -dz>0 or (abs(dz)<1e-6) else np.array([dz,-dy]);n=n if n@(np.array([y,z])-np.array([1.80,-.004]))>0 else -n;q=lambda a,b:V(x+a,y+n[0]*b,z+n[1]*b);rows.append(np.array([q(-w,-.008),q(-w,h*.45),q(-w*.35,h),q(w*.35,h),q(w,h*.45),q(w,-.008)]))
    return loft(H,rows,col,HB,crease=24)
# --- атаман: широкополая шляпа с заломом, золотой кант, пряжка и длинное перо; из-под полей концы платка
def slouch(H,felt=0x4A2E28,felt2=0x5C3A30,trim=0xE0A83A,band=0xB02C24,lin=0x7A1E1C,plume=(0x7A1420,0xC82A28,0xE8502E,0xF6B24A)):
    n=28;F=lambda a:np.clip(np.cos(a-1.25),0,1)**3;up=lambda k:(lambda a:k*(.205*F(a)-.034*np.clip(-np.cos(a-.35),0,1)**2+.040*np.clip(-np.sin(a),0,1)**3+.008*np.sin(a*3)))   # переднее поле заломлено вверх и открывает лицо, боковые висят
    br_=lambda q,k:q*(1-k*F(np.arange(n)*2*np.pi/n))
    br=[ell_ring(1.800,.128,.142,.0,n),ell_ring(1.792,.165,.180,.0,n,up(.10)),ell_ring(1.782,br_(.232,.20),br_(.242,.20),.0,n,up(.48)),ell_ring(1.780,br_(.286,.34),br_(.292,.34),.0,n,up(.93)),ell_ring(1.786,br_(.306,.37),br_(.312,.37),.0,n,up(1.08))]
    o=[shell(H,br,lambda a,u,i:trim if i==3 else (felt2 if i==2 else felt),24,lin,True)]
    cr=[ell_ring(1.788,.142,.158,.0,n),ell_ring(1.835,.136,.150,-.002,n),ell_ring(1.900,.120,.134,-.006,n),ell_ring(1.950,.104,.120,-.010,n,lambda a:.014*np.sin(a)),ell_ring(1.966,.074,.092,-.012,n,lambda a:.016*np.sin(a)-.004),ell_ring(1.938,.030,.062,-.014,n,lambda a:.010*np.sin(a)),ell_ring(1.934,.002,.010,-.014,n)]
    o.append(shell(H,cr,lambda a,u,i:felt2 if i in(2,3) else (0x38221E if i>=4 else felt),26))
    bd=[ell_ring(1.794,.146,.162,.0,n),ell_ring(1.798,.153,.169,.0,n),ell_ring(1.836,.147,.162,-.002,n),ell_ring(1.842,.138,.152,-.002,n)];o.append(shell(H,bd,lambda a,u,i:band if i==1 else trim,24))
    p=V(.128,1.822,.082);o+=[rod(H,[p,p+V(.022,.002,.014)],[.030,.024],GOLD,HB,8,crease=24),rod(H,[p+V(.018,.002,.011),p+V(.030,.003,.018)],[.015,.004],0xE8502E,HB,6)]     # запонка, что держит перо
    a=p+V(.006,.012,-.010)
    for k,(d,u,L,w,b) in enumerate((((.34,.62,-.80),(.6,.6,.3),.46,.060,-.62),((.60,.45,-.75),(.4,.8,.2),.34,.046,-.55),((.12,.75,-.70),(.8,.5,.3),.30,.040,-.45))): o.append(feather(H,a,V(*d),V(*u),L,w,plume if k!=1 else (0x8A5A1E,0xE0A83A,0xF6D27A),HB,seg=8,tip=.10,bend=b,prof=[.25,.75,1.05,1.1,.95,.6,.12]))
    o+=[feather(H,V(s_*.020,1.768,-.150),V(s_*.40,-1,-.55),V(0,.35,-1),q_,.050,[lin,band,band,lin],HB,seg=5,tip=.35,bend=.35,prof=[.45,.9,1.1,1.05,.8]) for s_,q_ in((-1,.24),(1,.30))]
    return o
# --- поджигатель: кожаный шлем-бомба, по ободу нарисованы языки огня, на макушке втулка и горящий фитиль
def fuse(H,lea=0x4A2C22,lea2=0x5C382A,och=0xE08A2A,yel=0xF6C04A,br=0xC98A3A,fire=(0xE8501E,0xFFA02E,0xFFE07A)):
    n=28;pr=((1.735,.140,.154),(1.758,.146,.160),(1.785,.146,.160),(1.815,.142,.156),(1.845,.133,.147),(1.872,.118,.131),(1.896,.096,.107),(1.914,.066,.074),(1.922,.034,.038))
    o=[shell(H,[ell_ring(y,rx,rz,-.002,n) for y,rx,rz in pr],lambda a,u,i:lea if int(a/(2*np.pi)*14)%2 else lea2,34)]
    Y,X,Z=np.array(pr).T;at=lambda a,y,k:V(np.cos(a)*np.interp(y,Y,X)*k,y,np.sin(a)*np.interp(y,Y,Z)*k-.002)
    for i in range(9): # язык: широкое основание, изогнутый острый конец
        a=i*2*np.pi/9+.17;big=i%2==0;sg=1 if i%3 else -1
        for c,w,h,k in((och,.33,.150 if big else .108,1.022),(yel,.19,.092 if big else .066,1.040)):
            T=np.linspace(0,1,6);W=w*np.array([1.,1.02,.80,.52,.26,.0]);rows=[[at(a+sg*(.30*t*t-.12*np.sin(t*np.pi))+x*q,1.750+h*t,k) for x in(1,0,-1)] for t,q in zip(T,W)];v=np.array(rows).reshape(-1,3);f=[];
            for j in range(5):
                for e_ in range(2): p=j*3+e_;f+=[[p,p+1,p+4],[p,p+4,p+3]]
            nn=np.cross(v[f[2][1]]-v[f[2][0]],v[f[2][2]]-v[f[2][0]]);f=f if nn@(v[4]*V(1,0,1))>0 else [q[::-1] for q in f];o.append(M(v,np.array(f),np.tile(hexc(c),(len(f),1)),wrow(H,len(v),HB),np.zeros(len(f)),40))
    o.append(shell(H,[ell_ring(y,rx,rz,-.002,20) for y,rx,rz in((1.722,.140,.154),(1.726,.154,.168),(1.746,.156,.170),(1.752,.146,.160))],lambda a,u,i:0x38221C if i!=1 else 0x6E4430,26))
    for s in(-1,1): # наушники с медной кнопкой
        o.append(panel(H,[[V(s*(.146+.004*j),y,.004+x) for x in np.linspace(-w,w,4)] for j,(y,w) in enumerate(((1.740,.052),(1.695,.056),(1.650,.044),(1.622,.018)))][::s],[lea2,lea,lea],24,0x38221C));o.append(stud(H,V(s*.152,1.700,.004),(s,0,0),.018,br))
    c=V(0,1.918,-.006);o.append(rod(H,[c-V(0,.010,0),c+V(0,.006,0),c+V(0,.030,0),c+V(0,.034,0)],[.050,.052,.040,.024],[br,0xE8B45A,br],HB,10,crease=24))
    w=[c+V(0,.030,0),c+V(-.004,.075,-.010),c+V(-.022,.112,-.030),c+V(-.050,.128,-.040)];o.append(rod(H,w,[.013,.012,.011,.009],[0xE6D6B0,0xC9B48A,0x5A4636],HB,6))
    e=w[-1]+V(-.006,.004,-.002);o+=[flame(H,e+V(x,0,0),V(x*4-.2,1,0),l,q,HB,fire,V(0,0,1),b) for x,l,q,b in((.0,.150,.046,.10),(-.020,.095,.032,-.12),(.018,.085,.028,.16))]
    return o
# --- арбалетчик: шапель из клёпаных пластин, гребень спереди назад, красная намётка с концами и перо
def kettle(H,ir=0x747E8E,lt=0x97A1AF,dk=0x4A505E,br=0xC9A24A,cl=0xA83428,cl2=0x7A241C):
    n=24;bw=lambda a:-.016*np.abs(np.cos(a))+.010*np.sin(a)
    seg=lambda a:int((a+np.pi/8)/(np.pi/4))%2
    o=[shell(H,[ell_ring(y,q,q*1.08,-.004,n,bw if w else None) for y,q,w in((1.795,.128,0),(1.790,.160,1),(1.774,.214,1),(1.782,.228,1),(1.792,.222,1),(1.804,.150,0))],lambda a,u,i:dk if i<2 else br if i in(2,3) else (ir if seg(a) else lt),26)]
    o.append(shell(H,[ell_ring(y,q,q*1.08,-.004,n) for y,q in((1.800,.142),(1.850,.134),(1.895,.106),(1.925,.062),(1.936,.006))],lambda a,u,i:lt if (int(a/(np.pi/2))%2) else ir,26))
    o.append(comb(H,[(y,z-.004) for y,z in((1.812,.154),(1.850,.146),(1.895,.114),(1.925,.066),(1.936,.0),(1.925,-.066),(1.895,-.114),(1.850,-.146),(1.812,-.154))],[.012,.016,.018,.020,.020,.020,.018,.016,.012],[.008,.022,.030,.034,.036,.034,.030,.022,.008],[0xAEB7C4,0xC2CAD4,0xCDD5DE,0xCDD5DE,0xCDD5DE,0xCDD5DE,0xC2CAD4,0xAEB7C4]))
    for q in np.arange(8)*np.pi/4+np.pi/8: o.append(stud(H,V(np.cos(q)*.186,1.796-.010*abs(np.cos(q))+.005*np.sin(q),np.sin(q)*.200-.004),(np.cos(q)*.2,1,np.sin(q)*.2),.014,0xE9C46A))
    tw=lambda a:.004*np.sin(a*9);o.append(shell(H,[ell_ring(y,q,q*1.08,-.004,n,tw) for y,q in((1.800,.146),(1.808,.160),(1.832,.158),(1.846,.138))],lambda a,u,i:cl2 if i==0 or int(a*24/(2*np.pi))%4==0 else cl,40))
    k=V(-.040,1.824,-.160);o+=[rod(H,[k-V(.014,0,0),k,k+V(.014,0,0)],[.016,.024,.016],cl2,HB,6)]+[feather(H,k,V(*d),V(0,.6,-1),L,.040,[cl2,cl,cl,cl2],HB,seg=5,tip=.6,bend=.42,prof=[.5,.9,1.,1.05,.9]) for d,L in(((-.45,-.35,-1),.24),((.10,-.45,-1),.29))]
    a=V(-.132,1.835,.040);o+=[feather(H,a,V(*d),V(-.5,.6,.55),L,w,c,HB,seg=6,tip=.08,bend=.30,prof=[.3,.8,1.05,1.,.7,.1]) for d,L,w,c in(((-.22,1,-.75),.27,.036,(0x2E3440,0x5C6472,0xE8E4DC)),((-.42,.8,-.60),.20,.030,(0xE8E4DC,0xC9A24A,0x8A6428)))]
    return o
# --- налётчик: клёпаный шлем с бронзовым гребнем, большие рога в кольцах, меховая опушка и коса на затылке
def horned(H,ir=0x8D9AAC,lt=0xB2C0CF,br=0xB08A40,hn=(0x5A4636,0x8E7452,0xD9C195,0xF6EBD2),fu=(0xE8DCC8,0xC9BBA8,0xF6F0E4),hair=(0xB85A18,0x96470E,0xD0762A)):
    n=20;o=[shell(H,[ell_ring(y,q,q*1.12,0,n) for y,q in((1.745,.134),(1.80,.140),(1.862,.124),(1.910,.084),(1.938,.034),(1.944,.004))],lambda a,u,i:(ir if int(a/(np.pi/4))%2 else lt),30)]
    o.append(comb(H,[(1.740,.150),(1.80,.157),(1.862,.139),(1.910,.094),(1.938,.038),(1.940,-.038),(1.910,-.094),(1.862,-.139),(1.80,-.157),(1.745,-.150)],[.020,.026,.028,.030,.032,.032,.030,.028,.026,.020],[.012,.018,.024,.030,.034,.034,.030,.024,.018,.012],[br,0xD8B25A,0xD8B25A,0xE6C46E,0xE6C46E,0xE6C46E,0xD8B25A,0xD8B25A,br]))
    o.append(loft(H,[ell_ring(y,q,q*1.10,0,n) for y,q in((1.728,.142),(1.738,.153),(1.774,.153),(1.784,.142))],[br,0xD8B25A,br],HB,cap=False,crease=26))
    for s in(-1,1):
        o.append(rod(H,[V(np.cos(q)*.040+s*.050,1.722+np.sin(q)*.030,.150-.02*abs(np.cos(q))) for q in np.linspace(0,2*np.pi,9)],[.010]*9,ir,HB,5))
        P=[V(s*.118,1.800,-.004),V(s*.200,1.812,-.006),V(s*.282,1.862,.010),V(s*.330,1.950,.045),V(s*.325,2.050,.095),V(s*.285,2.125,.130)];o.append(rod(H,P,[.050,.047,.039,.029,.016,.002],[hn[0],hn[1],hn[2],hn[2],hn[3]],HB,8,crease=36))
        for t,r in((.30,.054),(.95,.050)): p=P[0]+(P[1]-P[0])*t if t<=1 else P[1];o.append(rod(H,[p-V(s*.010,.001,0),p+V(s*.010,.001,0)],[r,r],br,HB,9,crease=20))
        for i in range(3): q=.55+i*.62;e=V(s*np.sin(q+.0),0,np.cos(q));o.append(stud(H,V(e[0]*.153,1.756,e[2]*.168),e,.013,0xF0D07A))
    o.append(loftbox_(H,V(0,1.700,.160),.014,.052,.012,ir));rng=np.random.default_rng(6)
    for i in range(20): # опушка: на затылке длиннее
        q=i*2*np.pi/20;e=un(V(np.cos(q),0,np.sin(q)*1.12));bk=max(0.,-np.sin(q));
        if np.sin(q)>.62: continue
        l=(.060+.030*bk)*rng.uniform(.85,1.15);v,f,a1,a2,a3=fur.tuft(V(np.cos(q)*.146,1.738,np.sin(q)*.160),e,V(0,-.8,0)+e*.55,l,l*.50,.22,hexc(fu[i%3]),fur.WARM);o.append(M(v,f,a1,wrow(H,len(v),HB),None,24,np.array(a2),np.array(a3)))
    b=[V(0,1.900,-.128),V(.004,1.878,-.190),V(-.006,1.800,-.222),V(.008,1.705,-.226),V(0,1.610,-.215)];o.append(rod(H,[V(0,1.905,-.110),V(0,1.898,-.150)],[.034,.030],br,HB,8,crease=24))
    for k in range(9): u=k/8;S=np.linspace(0,1,5);p=V(*[np.interp(u,S,[q[i] for q in b]) for i in range(3)]);w=.044*(1-.28*u);o+=[rod(H,[p+V(s*w*.75,.026,-.004),p+V(s*w*.45,.0,-.014),p+V(-s*w*.12,-.026,-.008)],[w*.45,w*.75,w*.35],hair[(k+(s>0))%3],HB,5) for s in(-1,1)]
    e=b[-1];o+=[rod(H,[e+V(0,.0,0),e-V(0,.024,0)],[.030,.028],br,HB,8,crease=24),rod(H,[e-V(0,.02,0),e-V(0,.055,0),e-V(0,.10,-.01)],[.022,.028,.003],[hair[1],hair[0]],HB,6)]
    return o
def loftbox_(H,c,x,y,z,col):
    from monsters import loftbox
    return loftbox(H,c,x,y,z,col,HB)
# --- скелет: от шлема осталась ржавая половина с рваным краем, в ней торчит стрела; на голом темени трещина
def ruin(H,h,k=1.,r1=0x6C7078,r2=0x585B64,r3=0x9A5B38,dk=0x2E2A2C,br=0xB08A4A):
    e=lambda x,y,z:h+V(x,y,z)*k;n=26;rng=np.random.default_rng(12);A=np.arange(n)*2*np.pi/n
    # край шлема идёт наискось: справа и сзади шлем цел, слева спереди обломан
    cut=.045+.105*np.clip(np.cos(A-.9),-.25,1)+.020*np.where(np.arange(n)%2,1,-1)*(np.cos(A-.9)>-.2)+rng.uniform(-.008,.008,n);rows=[]
    lo=np.where(np.cos(A-.9)>-.2,cut,-.010-.0*A);top=.172
    for u in np.linspace(0,1,8):
        y=lo+(top-lo)*np.sin(u*np.pi/2)**1.0;c=np.sqrt(np.clip(1-((y-.028)/(top-.028))**2,0,1));rows.append(h+np.c_[np.cos(A)*.136*c,y,np.sin(A)*.150*c-.012]*k)
    rust=lambda a,i:np.sin(a*3+i*1.7)+np.sin(a*5-i*.9)>.75      # ржавчина пятнами и по краю
    o=[shell(H,rows,lambda a,u,i:r3 if i==0 or rust(a,i) else (r1 if int(a/(np.pi/3))%2 else r2),22,dk)]
    g=[(-.010,-.166),(.060,-.158),(.115,-.128),(.152,-.080),(.170,-.020),(.168,.020)];o.append(comb(H,[(h[1]+y*k,h[2]+z*k) for y,z in g],[.016,.022,.024,.024,.022,.016],[.010,.024,.032,.034,.028,.006],[r3,br,0xC49A56,br,r3],h[0]))      # обломок гребня
    for q in(-2.6,-2.1,-1.55,-1.0,-.45): c=np.cos(q);s=np.sin(q);o.append(stud(H,e(c*.137,.012,s*.151-.012),(c,0,s),.013*k,br))
    a0=e(-.055,.120,-.070);d=un(V(-.42,.62,-.62));o+=[rod(H,[a0,a0+d*.235*k],[.0085*k,.0085*k],0x8A6238,HB,5)]+[feather(H,a0+d*.150*k,d+n_*.16,un(np.cross(d,n_)),.115*k,.030*k,(0xB03A2E,0xE8E4DC),HB,seg=3,tip=.7,prof=[.4,1.,1.,.8]) for n_ in(un(np.cross(d,V(0,1,0))),-un(np.cross(d,V(0,1,0))),un(np.cross(d,np.cross(d,V(0,1,0)))))]
    cr=[e(.040,.112,.092),e(.052,.138,.060),e(.040,.152,.030),e(.058,.151,.004)];o.append(rod(H,cr,[.003,.007*k,.006*k,.003],0x3A2C24,HB,4));o.append(rod(H,[cr[1],e(.082,.121,.050),e(.098,.098,.048)],[.005*k,.005*k,.002],0x3A2C24,HB,4))
    return o
# --- чародей: зелёный капюшон с золотым краем и веер из рёбер за темечком, посередине зелёный огонёк
def ribs(H,h,k=1.,cl=0x1F6A58,cl2=0x133F3A,tr=0xD2AE5A,bn=(0x8E8468,0xD8CDA8,0xF6EED2),gl=(0x3FE08A,0x9FFFC0)):
    from monsters import crystal
    e=lambda x,y,z:h+V(x,y,z)*k;n=22;A=np.arange(n)*2*np.pi/n;o=[]
    # капюшон: лицо открыто, макушка тянется назад острым концом
    hd=[]
    for y,rx,rz,z in((-.150,.150,.120,-.040),(-.090,.152,.134,-.036),(-.010,.150,.146,-.026),(.060,.146,.150,-.022),(.115,.122,.136,-.034),(.155,.080,.104,-.062),(.172,.040,.062,-.110),(.168,.014,.024,-.165),(.150,.003,.005,-.215)):
        P=np.c_[np.cos(A)*rx,np.full(n,y),np.sin(A)*rz+z];P[:,1]+=.004*np.sin(A*5+y*30);hd.append(h+P*k)
    m=shell(H,hd,lambda a,u,i:cl2 if int(a/(2*np.pi)*n)%5==0 else cl,40,0x0C1C1C);c=(m.v[m.f].mean(1)-h)/k;hole=(c[:,2]>.052)&(c[:,1]<.078+.030*(1-(c[:,0]/.13)**2));m.f=m.f[~hole];m.fc=m.fc[~hole];m.em=m.em[~hole];m.cr=m.cr[~hole];o.append(m)
    o.append(rod(H,[e(np.sin(q)*.140,.0+np.cos(q)*.118-.010,.092-.034*abs(np.sin(q))) for q in np.linspace(-2.4,2.4,17)],[.013*k]*17,tr,HB,5))
    # веер
    for i,a in enumerate(np.linspace(-1.42,1.42,9)):
        L=(.250 if i%2==0 else .185)*(1-.10*abs(a));b=e(np.sin(a)*.118,.030+np.cos(a)*.100,-.075);d=un(V(np.sin(a),np.cos(a),-.55));t=V(0,-.10,.5);o.append(rod(H,[b,b+d*L*.35*k,b+d*L*.72*k+t*.03,b+d*L*k+t*.11],[.026*k,.021*k,.015*k,.002],[bn[0],bn[1],bn[2]] if i%2==0 else [tr,bn[1],bn[1]],HB,5,crease=30))
    o.append(rod(H,[e(np.sin(a)*.128,.034+np.cos(a)*.108,-.070) for a in np.linspace(-1.55,1.55,13)],[.020*k]*13,tr,HB,6,crease=30))
    o.append(crystal(H,e(0,.118,.098),V(0,1,.25),.085*k,.028*k,gl[0],HB,6,em=1,mid=.45));o+=[flame(H,e(0,.176,-.030)+V(x,0,0),V(x*4,1,-.2),l,q,HB,(0x1FA060,0x5FE8A0,0xD8FFE4),V(1,0,0),b) for x,l,q,b in((0,.12,.040,.10),(.014,.08,.026,-.12))]
    return o
