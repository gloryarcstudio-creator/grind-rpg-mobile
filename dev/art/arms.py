"""Клинки отряда и изнанка щитов. Клинок лежит в осях кисти: a — вдоль лезвия, s — к кромке, y — из плоскости, см. hand() в hero_defs.py.
У каждого кромка светлее плоскости, посередине дол, на плоскости знаки, на рукояти обмотка витками."""
from make_heroes import *
import fur,props
from helms import flame,scute,ring
GOLD=0xF0B63C;UP=V(0,1,0)
def frame(sd): g,z,x,b=hand(sd);return (lambda a,s=0,y=0:g+z*a+x*s+V(0,y,0)),z,x,b
def steel(H,secs,b,bev,flat,ful,em=(0,0,0),back=None,crease=9):
    """клинок по сечениям: (середина, направление кромки, край обуха, край кромки, полутолщина, ширина фасок обуха и кромки, полудол, середина дола, глубина дола).
    Последнее сечение сходится в острие. Цвета: фаска, плоскость, дол; back — фаска обуха, если она другая"""
    v=[];f=[];c=[];e=[];N=12;kind=(3 if back else 0,1,2,2,1,0,0,1,2,2,1,3 if back else 0);C=[bev,flat,ful,back or bev]
    for c0,k,l,r,t,bl,br,w,m,d in secs:
        top=[(l,0),(l+bl,t),(m-w,t),(m,t-d),(m+w,t),(r-br,t),(r,0)];v+=[c0+k*s+UP*y for s,y in top]+[c0+k*s-UP*y for s,y in top[-2:0:-1]]
    n=len(secs)
    for i in range(n-1):
        for j in range(N): p=i*N+j;q=i*N+(j+1)%N;f+=[[p,q,q+N],[p,q+N,p+N]];g=hexc(C[kind[j]])*(.90+.16*(i+.5)/(n-1));c+=[g,g];e+=[em[min(kind[j],2)]]*2
    for s in(0,n-1):
        for j in range(1,N-1): f.append([s*N,s*N+j,s*N+j+1] if s else [0,j+1,j]);c.append(hexc(C[1])*(1.06 if s else .8));e.append(em[1])
    m=solid(H,v,f,0xFFFFFF,b,0,crease);m.fc=np.clip(np.array(c),0,1);m.em=np.array(e,float);return m
def wrap(H,p,b,a0,a1,r,cols,n=7,pom=None):
    """обмотка: витки по очереди темнее и светлее, каждый с выпуклостью"""
    A=np.linspace(a0,a1,n+1);o=[]
    for i in range(n): u,v=A[i],A[i+1];o.append(rod(H,[p(u),p(u+(v-u)*.28),p(u+(v-u)*.72),p(v)],[r*.90,r*1.10,r*1.10,r*.90],cols[i%len(cols)],b,7,crease=30))
    return o
def sign(H,p,b,pts,y,col,r=.005,em=1): return [rod(H,[p(*u,s*y),p(*w,s*y)],[r,r],col,b,4,em=em) for s in(-1,1) for u,w in zip(pts[:-1],pts[1:])]
def gem(H,p,b,a,s,y,r,col,em=.8): return [crystal(H,p(a,s,k*y),V(0,k,0),r*.9,r,col,b,6,em=em,mid=.45) for k in(-1,1)]
line=lambda p,x,A,S: [(p(a),x,*s) for a,s in zip(A,S)]
def sword(H,sd):
    """походный клинок: прямой, с долом, в котором тлеет искра; гарда усами вперёд"""
    p,z,x,b=frame(sd);o=[steel(H,line(p,x,(.115,.165,.175,.36,.56,.66,.76,.90),((-.036,.036,.019,.008,.008,.008,0,.002),(-.036,.036,.019,.008,.008,.009,0,.003),(-.050,.050,.017,.018,.018,.012,0,.009),(-.049,.049,.016,.018,.018,.012,0,.009),(-.047,.047,.015,.018,.018,.011,0,.008),(-.045,.045,.014,.020,.020,.003,0,.002),(-.034,.034,.010,.016,.016,.002,0,.001),(-.001,.001,.001,.0003,.0003,.0002,0,0))),b,0xF6FAFE,0xA9B6C7,0x6D7A8E)]
    o+=[rod(H,[p(.19,0,s*.0095),p(.34,0,s*.0095),p(.54,0,s*.009)],[.0065,.0055,.002],[0xFF8A2A,0xFFC46A],b,4,em=1) for s in(-1,1)]
    for k in(-1,1): o.append(rod(H,[p(.100,0),p(.098,k*.055),p(.108,k*.098),p(.138,k*.128)],[.022,.018,.014,.011],[0xD9972E,GOLD,0xFFCF62],b,7,crease=30));o.append(rod(H,[p(.130,k*.120),p(.142,k*.131),p(.156,k*.141)],[.008,.019,.006],0xFFD97A,b,7,crease=30))
    o.append(loftbox(H,p(.100),.034,.026,.026,0xE2A033,b,ax=(x,UP,z)));o+=gem(H,p,b,.100,0,.024,.021,0xFF7A2A,1)
    o+=wrap(H,p,b,-.105,.075,.0175,(0x7A3A26,0x5C2A1E),8);o.append(rod(H,[p(-.105),p(-.118),p(-.130)],[.017,.024,.015],0xD9972E,b,8,crease=30));o.append(rod(H,[p(-.150,0,-.017),p(-.150,0,-.010),p(-.150,0,.010),p(-.150,0,.017)],[.022,.031,.031,.022],GOLD,b,10,crease=30));o+=gem(H,p,b,-.150,0,.015,.015,0xFF7A2A,1);return o
def cleaver(H,sd):
    """медвежий тесак: широкое лезвие с зубьями на обухе и следом лапы, меховая муфта, костяная рукоять с когтем"""
    p,z,x,b=frame(sd);A=(.11,.19,.30,.42,.55,.67,.77,.85,.905);L=(-.034,-.048,-.053,-.058,-.062,-.060,-.048,-.016,.040);R_=(.050,.078,.098,.124,.150,.168,.172,.140,.060);o=[]
    o.append(steel(H,line(p,x,A,[(l,r,.022 if i<7 else .014,.007,.052 if 0<i<8 else .012,.010 if 0<i<6 else .002,-.022,.006 if 0<i<6 else .001) for i,(l,r) in enumerate(zip(L,R_))]),b,0xF1F5FA,0x8592A5,0x4E5A6C,back=0x5F6B7E))
    for k in range(3): u=.40+.085*k;o+=sign(H,p,b,((u+.045,-.030),(u+.010,.022),(u-.050,.070)),0.0205,0xD0452C,0.0115-.002*abs(k-1),.3) # три борозды от когтей
    for a,L_ in((.20,.075),(.33,.085),(.46,.080),(.59,.062)): o.append(rod(H,[p(a-.012,-.040),p(a+.010,-.040-L_*.5),p(a+.048,-.045-L_)],[.024,.017,.001],[0xD9C39A,0xFBF1DA],b,6,crease=30));o.append(rod(H,[p(a-.032,-.047),p(a+.022,-.050)],[.018,.018],0x4A3A36,b,6))
    for s in(-1,1):
        o.append(loftbox(H,p(.155,.016,s*.022),.055,.007,.016,0x59483F,b,ax=(x,UP,z)))
        for q in(-.026,.016,.056): o.append(rod(H,[p(.155,q,s*.026),p(.155,q,s*.036)],[.010,.006],0xE9B84A,b,6))
    rng=np.random.default_rng(5)
    for j,(a,l,n) in enumerate(((.118,.075,9),(.096,.062,8))): # муфта из меха
        for i in range(n):
            q=(i+.5*j)*2*np.pi/n;e=x*np.cos(q)*1.25+UP*np.sin(q);u,f,a1,a2,a3=fur.tuft(p(a)+e*.026,fur.unit(e),-z+e*.35,l*rng.uniform(.85,1.2),l*.42,.3,hexc((0x8A5B3C,0x6E452C)[i%2]),fur.WARM);o.append(M(u,f,a1,wrow(H,len(u),b),None,24,np.array(a2),np.array(a3)))
    o.append(rod(H,[p(.07),p(.10),p(.125)],[.028,.040,.034],0x59483F,b,8));o+=wrap(H,p,b,-.115,.055,.021,(0xE9DCC0,0xCDB891),6);o.append(rod(H,[p(-.115),p(-.135),p(-.155)],[.022,.030,.018],0x4A3A36,b,8));o.append(rod(H,[p(-.140),p(-.185,.012),p(-.222,.042)],[.018,.013,.001],[0xD9C39A,0xFBF1DA],b,6));return o
def icicle(H,sd):
    """ледяной клинок: огранённая глыба, у гарды синяя, к острию белая, со снегом на обухе и лучами льдин вместо гарды"""
    p,z,x,b=frame(sd);o=[];A=(.10,.20,.34,.50,.64,.78,.985);Lf=(-.040,-.066,-.050,-.062,-.044,-.034,0);Rt=(.040,.058,.068,.050,.054,.030,.001);n=len(A);v=[];f=[];c=[];cs=[hexc(q) for q in(0x1F78C4,0x3BA0DC,0x5CC3EE,0x86DBF7,0xB4EDFD,0xEAFBFF)]
    for i,a in enumerate(A): t=.034*(1-.72*i/(n-1)) if i<n-1 else .001;v+=[p(a,Lf[i]),p(a+.02*(i%2),Lf[i]*.34,t),p(a-.015*(i%2),Rt[i]*.40,t*.86),p(a,Rt[i]),p(a+.02*(i%2),Rt[i]*.34,-t),p(a-.015*(i%2),Lf[i]*.40,-t*.86)]
    for i in range(n-1):
        for j in range(6): q=i*6+j;w=i*6+(j+1)%6;f+=[[q,w,w+6],[q,w+6,q+6]];k=(1.16,.92,1.10,1.02,.84,1.0)[j];c+=[cs[i]*k,cs[i]*(k-.07)]
    for j in range(1,5): f+=[[0,j+1,j],[(n-1)*6,(n-1)*6+j,(n-1)*6+j+1]];c+=[cs[0],cs[-1]]
    m=solid(H,v,f,0xFFFFFF,b,.55,4);m.fc=np.clip(np.array(c),0,1);o.append(m)
    for a,s,L,r in((.14,1,.25,.030),(.15,-1,.21,.028),(.30,1,.18,.025),(.34,-1,.16,.024),(.50,1,.13,.020),(.56,-1,.11,.018)): o.append(rod(H,[p(a-.02,s*.030),p(a-.02,s*.030)+(z*.88+x*s*.62)*L*.35,p(a-.02,s*.030)+(z*.90+x*s*.55)*L],[r*.6,r,.001],[0x4FB4E6,0xC4F1FF],b,5,em=.6,crease=5))
    rng=np.random.default_rng(3)
    for a in(.13,.19,.26,.33,.41,.49): o.append(props.rock(H,p(a,np.interp(a,A,Lf)*.98,.004*rng.uniform(-1,1)),(.020+.012*rng.random(),.017,.026),0xF4FCFF,b,int(rng.integers(99)))) # снег на обухе
    for i in range(7): q=np.radians(-96+i*32);d=x*np.sin(q)+z*np.cos(q)*.55;o.append(crystal(H,p(.085),d,.150 if i%2==0 else .105,.024,0x7FD4F6 if i%2 else 0xBDEFFF,b,5,em=.55,mid=.4)) if abs(i-3)>0 else None
    o.append(rod(H,[p(.062),p(.078),p(.100),p(.112)],[.026,.040,.040,.026],[0xDDF1FA,0xF6FDFF,0xC9E8F6],b,8,crease=26));o+=gem(H,p,b,.090,0,.030,.024,0x38A8F0,1)
    o+=wrap(H,p,b,-.110,.058,.0175,(0x2B4C78,0x1F3A60),8);o.append(rod(H,[p(-.110),p(-.122),p(-.134)],[.016,.023,.014],0xDDF1FA,b,8));o.append(crystal(H,p(-.128),-z,.085,.024,0x7FD4F6,b,6,em=.8,mid=.4));return o
def sun(H,sd):
    """солнечный ятаган: сильный изгиб, раскалённая кромка, бирюзовый дол с солнцами, обух зубцами у острия, гарда-солнце"""
    p,z,x,b=frame(sd);n=10;S=[];mid=lambda u:p(.11+.86*np.sin(u*1.25)/np.sin(1.25),.34*u*u-.035*np.sin(u*np.pi)-.02);kk=lambda u:x*np.cos(u*.85)-z*np.sin(u*.85)
    for i in range(n):
        u=i/(n-1);w=.036+.045*np.sin(min(1,u*1.15)*np.pi*.72)**2 if i<n-1 else .002;t=.016*(1-.6*u);l=-w*(.80+(.42 if i in(6,8) else 0));q=i<8 and i>0;S.append((mid(u),kk(u),l,w,t,w*.16,w*.62,w*.26 if q else w*.04,-w*.18,t*.45 if q else t*.05))
    o=[steel(H,S,b,0xFFF2C0,0xF2AE34,0x23A79F,(.9,.30,.35),back=0xC98524)]
    for u,r in((.17,.016),(.36,.019),(.55,.016)): # солнца в доле
        for s in(-1,1):
            c=mid(u)-kk(u)*.012+UP*s*.011;o.append(rod(H,[c,c+UP*s*.006],[r,r*.7],0xFFE08A,b,8,em=.7));t=[c+(x*np.cos(q)+z*np.sin(q))*r*1.75 for q in np.arange(8)*np.pi/4];o+=[rod(H,[c+(e-c)*.5+UP*s*.002,e+UP*s*.002],[.005,.001],0xFFE08A,b,4,em=.7) for e in t]
    for i in range(12): q=i*2*np.pi/12;d=x*np.cos(q)+UP*np.sin(q);o.append(crystal(H,p(.1)+d*.032,d+z*.18,.100 if i%3==0 else .060,.017,GOLD if i%2 else 0xFFD35A,b,4,em=0))
    o.append(rod(H,[p(.080),p(.088),p(.108),p(.120)],[.036,.050,.050,.034],[0xD9952A,0xFFD35A,0xE9A936],b,14,crease=30));o.append(rod(H,[p(.112),p(.126)],[.040,.030],0xFF6A2A,b,12,em=.9))
    o+=wrap(H,p,b,-.110,.076,.0170,(0x8E2A38,0x6A1C2A),8);o.append(rod(H,[p(-.108),p(-.120),p(-.132)],[.017,.026,.018],0xFFD35A,b,8));o.append(crystal(H,p(-.126),-z,.055,.024,0xE0402E,b,7,em=.6,mid=.4))
    for k in(-1,1): o.append(rod(H,[p(-.122,k*.020),p(-.150,k*.034),p(-.178,k*.018)],[.009,.008,.002],GOLD,b,5))
    return o
def fang(H,sd):
    """клинок из драконьего клыка: чёрный обух, раскалённая жила, вдоль обуха живой огонь, гарда из двух крыльев с перепонкой"""
    p,z,x,b=frame(sd);n=9;S=[];ss=lambda u:.10*np.sin(u*np.pi*.9)-.13*u*u
    for i in range(n):
        u=i/(n-1);w=max(.060+.022*np.sin(u*np.pi)-.075*max(0,u-.62)**1.15*2.1,.003);t=.027*(1-.78*u);k=1.30 if i%2 and i<n-1 else 1.;q=0<i<n-2;S.append((p(.11+.90*u,ss(u)),x,-w*k,w,t,w*.30,w*.46,w*.24 if q else w*.03,-w*.02,t*.5 if q else t*.05))
    o=[steel(H,S,b,0xFFF0D6,0x5A262B,0xFF7A22,(0,0,1),back=0x2A1218)]
    o.append(rod(H,[p(.15,ss(.05)),*[p(.11+.90*u,ss(u)) for u in(.2,.4,.6,.76)]],[.013,.021,.020,.016,.003],[0xFF8A2A,0xFFB43C,0xFFDC7A],b,6,em=1,crease=20,sy=1.))
    for u in(.18,.31,.44,.57,.69): # трещины от жилы к кромке
        for s in(-1,1): c=p(.11+.90*u,ss(u)+.012,s*.020*(1-.6*u));o.append(rod(H,[c,c+x*.022+z*.018,c+x*.030+z*.040],[.0055,.0045,.001],0xFFB43C,b,4,em=1))
    for u,L in((.12,.12),(.24,.16),(.37,.20),(.50,.18),(.63,.15),(.76,.11)): o.append(flame(H,p(.11+.90*u,ss(u)-.045),z*.75-x*.62,L*1.10,.031,b,side=tuple(-z*.4-x*.3),bend=.18))
    for s in(-1,1): # крылья
        r0=p(.095,s*.020);t=[p(.300,s*.125),p(.225,s*.185),p(.130,s*.205),p(.055,s*.170)];o.append(rod(H,[r0,p(.115,s*.070),p(.150,s*.095)],[.026,.022,.014],[0x8F2619,0xC24322],b,6))
        k0=p(.135,s*.085)
        for a,c in zip(t[:-1],t[1:]):
            q=(a+c)/2*.80+k0*.20;h=UP*.004;v=np.array([k0+h,a+h,q+h,c+h,k0-h,a-h,q-h,c-h]);o.append(M(v,[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],np.array([hexc(0xF08A2C),hexc(0xD9601F)]*2),wrow(H,8,b),np.full(4,.35),5))
        for a in t: o.append(rod(H,[k0,k0+(a-k0)*.6,k0+(a-k0)*1.10],[.012,.009,.001],[0x6A1C1A,0xF1DDB8],b,5))
    o.append(loftbox(H,p(.092),.032,.030,.024,0x6A1C1A,b,ax=(x,UP,z)));o+=gem(H,p,b,.092,0,.026,.026,0xFFC23C,1)
    for j in range(6): # рукоять в чешуе
        for i in range(5): q=(i+.5*(j%2))*2*np.pi/5;e=x*np.cos(q)+UP*np.sin(q);u,f,a1,a2,a3=scute(p(.062-j*.029)+e*.0165,e,-z,.046,.013,.12,hexc((0xA32C1B,0x7E2018)[j%2]),fur.WARM);o.append(M(u,f,a1,wrow(H,6,b),None,20,np.array(a2),np.array(a3)))
    o.append(rod(H,[p(.075),p(-.125)],[.017,.017],0x4A1518,b,7));o.append(crystal(H,p(-.128),-z,.05,.022,0xFFB43C,b,6,em=1,mid=.4))
    for i in range(4): q=i*np.pi/2+.78;e=x*np.cos(q)+UP*np.sin(q);o.append(rod(H,[p(-.115)+e*.012,p(-.140)+e*.032,p(-.182)+e*.016],[.011,.009,.001],[0x4A2622,0xF1DDB8],b,5))
    return o
def sickle(H,sd):
    """серп Морока: рукоять из позвонков, череп, чёрный обух с костяными шипами, по лезвию горят знаки, по кромке зелёный огонь"""
    p,z,x,b=frame(sd);o=[];n=14;S=[];I=[];BN,BN2,GR=0xF1E6CF,0xC2AF8E,0x7CFF8E;rad=.300
    o.append(rod(H,[p(.07),p(.16,-.012),p(.26,-.020),p(.35,-.012)],[.019,.017,.017,.030],0x3A2C38,b,6,crease=30))
    for i,a in enumerate((.105,.150,.195,.240,.285)): # позвонки
        s=np.interp(a,(.07,.16,.26,.35),(0,-.012,-.020,-.012));o.append(rod(H,[p(a-.017,s),p(a-.006,s),p(a+.010,s),p(a+.018,s)],[.018,.031,.029,.018],(BN,0xE0D2B4)[i%2],b,7,crease=24));o.append(rod(H,[p(a,s-.020),p(a+.014,s-.052)],[.012,.002],[BN2,BN],b,5))
        for k in(-1,1): o.append(rod(H,[p(a,s,k*.020),p(a+.006,s+.006,k*.046)],[.010,.002],BN2,b,4))
    pos=lambda t:(p(.50+rad*np.sin(t)*1.06,.265-rad*np.cos(t)),x*(-np.cos(t))+z*np.sin(t))
    for i in range(n):
        u=i/(n-1);t=np.radians(-34+206*u);c,k=pos(t);w=(.034+.058*np.sin(np.pi*min(1,u*.80+.10))**.9) if i<n-1 else .002;th=.022*(1-.72*u);q=0<i<n-2;S.append((c,-k,-w*.9,w*.75,th,w*.24,w*.56,w*.10 if q else w*.03,-w*.42,th*.35 if q else th*.05));I.append(c-k*w*.62)
        if i in(1,3,5,7,9,11): h=c+k*w*.8;tn=x*np.sin(t)+z*np.cos(t)*1.06;o.append(rod(H,[h-k*.02,h+k*.034+tn*.012,h+k*(.094-.009*abs(i-5))+tn*.055],[.025-.0012*i,.018-.001*i,.001],[BN2,BN],b,6,crease=20))
    m=steel(H,S,b,0xA9C6BA,0x3A3248,0x211B2C,back=0x181320);T=trimesh.Trimesh(m.v,m.f,process=False)
    if T.volume<0: m.f=m.f[:,::-1].copy()
    o.append(m);o.append(rod(H,I,[.004]+[.012]*(n-4)+[.010,.007,.002],[0x3FE07A,GR,0xD8FFE4,GR],b,6,em=1,crease=20))
    L_=([(-1,0),(0,.8),(1,0),(0,-.8),(-1,0)],[(-1,-.6),(0,.7),(1,-.6)],[(-1,.5),(-.3,-.6),(.3,.6),(1,-.5)],[(0,-.9),(-.8,0),(0,.9),(.8,0),(.2,-.3)])
    for j,g in enumerate((38,66,94,122,148)): # придуманные знаки на плоскости
        t=np.radians(g);c,k=pos(t);tn=x*np.sin(t)+z*np.cos(t);r=.017-.0012*j;u=(g+34)/206;th=.022*(1-.72*u)+.001
        for s in(-1,1): P_=[c+tn*q*r+k*(w_*r+.002)+UP*s*th for q,w_ in L_[j%4]];o+=[rod(H,[e,h],[.0042,.0042],GR,b,4,em=1) for e,h in zip(P_[:-1],P_[1:])]
    q=lambda a,s,y:p(.365+a,-.012+s,y);o.append(sculpt(H,[ell(q(.02,-.005,0),(.054,.054,.053),BN,b,k=.02),ell(q(-.045,.014,0),(.034,.038,.038),BN2,b,k=.02)]+[ell(q(-.002,.020,yy*.046),(.019,.021,.017),0x241C22,b,k=.004,sub=True) for yy in(-1,1)],.011,220))
    for yy in(-1,1): o.append(crystal(H,q(-.002,.020,yy*.030),V(0,yy,0),.020,.014,GR,b,5,em=1,mid=.5));o.append(rod(H,[q(.050,-.020,yy*.034),q(.085,-.060,yy*.056),q(.070,-.105,yy*.062)],[.017,.012,.001],[0x6E5C4A,0xB9A684],b,6))
    for i in range(4): o.append(rod(H,[q(-.060,.040,(i-1.5)*.015),q(-.066,.058,(i-1.5)*.015)],[.007,.004],0xFBF3DE,b,4))
    o+=wrap(H,p,b,-.115,.066,.0180,(0x4E3A5C,0x382844),8);o.append(rod(H,[p(-.112),p(-.126),p(-.140)],[.017,.026,.016],BN2,b,8));o.append(crystal(H,p(-.140),-z,.060,.022,GR,b,6,em=1,mid=.4))
    for i in range(3): e=x*np.cos(i*2.094)+UP*np.sin(i*2.094);o.append(rod(H,[p(-.130)+e*.014,p(-.160)+e*.034,p(-.198)+e*.012],[.010,.008,.001],[BN2,BN],b,5))
    return o
WEAPONS=dict(sword=sword,cleaver=cleaver,icicle=icicle,sun=sun,fang=fang,sickle=sickle)
def mix(c,k): q=np.clip(hexc(c)*k*255,0,255).astype(int);return int(q[0])<<16|int(q[1])<<8|int(q[2])
def lining(H,sp,out,b,cols,n0=-.020,k=.90,m=6,strapcol=0x5C3826,nail=0xD9A648,pad=0x8A4A30):
    """изнанка щита: доски по его форме, стёганая подушка под руку, два ремня с заклёпками. sp(x,y,n) — точка в осях щита, out — его край"""
    P_=np.array(out,float)*k;xs=P_[:,0];lo,hi=xs.min(),xs.max();o=[];E_=list(zip(P_,np.roll(P_,-1,0)))
    def span(q):
        y=[a[1]+(c[1]-a[1])*(q-a[0])/(c[0]-a[0]) for a,c in E_ if min(a[0],c[0])<=q<=max(a[0],c[0]) and abs(a[0]-c[0])>1e-6];return (min(y),max(y)) if y else (0,0)
    w=(hi-lo)/m
    for i in range(m): # доски
        a,c=lo+w*i+.003,lo+w*(i+1)-.003;(l0,h0),(l1,h1)=span(a),span(c);lm,hm=span((a+c)/2);q=lambda n,s=1.:np.array([sp(x_,y_,n) for x_,y_ in((a,l0),((a+c)/2,lm),(c,l1),(c,h1),((a+c)/2,hm),(a,h0))]);o.append(loft(H,[q(n0+.012),q(n0-.004),][::-1],cols[i%len(cols)],b,crease=12))
    e=lambda rx,ry,n:np.array([sp(np.cos(t)*rx,np.sin(t)*ry+.01,n) for t in -np.arange(12)*2*np.pi/12]);o.append(loft(H,[e(.135,.105,n0),e(.140,.110,n0-.012),e(.105,.080,n0-.024)][::-1],[mix(pad,1.22),pad],b,crease=40))
    for s in(-1,1): # ремни
        c=s*.075;t=[sp(-.055+j*.0275,c+0.*j,n0-.020-.052*np.sin(j/4*np.pi)) for j in range(5)];r=lambda q,j:np.array([q+(sp(0,1,0)-sp(0,0,0))*u_+(sp(0,0,1)-sp(0,0,0))*h for u_,h in((-.017,-.005),(.017,-.005),(.017,.005),(-.017,.005))]);o.append(loft(H,[r(q,j) for j,q in enumerate(t)],strapcol,b,crease=30))
        for j in(-1,1): o.append(rod(H,[sp(j*.058,c,n0-.010),sp(j*.058,c,n0-.034)],[.016,.010],nail,b,6))
    return o
