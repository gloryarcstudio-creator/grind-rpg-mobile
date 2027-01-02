"""Силачи: громила, мясник, кузнец, горновой. Тело с мышцами из body.py: грудь, пресс, лопатки, дельты, бицепс, предплечье — рельеф сдвигом поверхности.
Всё лепится на обычном скелете H, потом grow переносит на великана и утолщает у каждой кости."""
from rogues import *
class Big(Lean):
    """мерка громилы: сетка гуще, чем у обычного врага, потому что он вдвое крупнее на экране (версия 406)"""
    def trunk(s,col,**k): return super().trunk(col,**{'n':22,**k})
    def legs(s,col,**k): return super().legs(col,**{'n':14,'k':10,**k})
    def belt(s,y,h,col,metal,**k): return super().belt(y,h,col,metal,**{'n':24,**k})
def dt(T,c): return ((T-c)+180)%360-180
def g2(x,w): return np.exp(-(x/w)**2)
def chest(a=1.,abs_=1.):
    """рельеф туловища: a — грудь и спина, abs_ — пресс"""
    def f(U,T):
        q=np.abs(dt(T,0));o=.024*a*np.exp(-((q-31)/24)**4)*np.exp(-((U-1.338)/.052)**4)-.010*a*g2(q-32,26)*g2(U-1.272,.014)-.011*a*g2(q,7)*smooth(1.25,1.30,U)*smooth(1.43,1.38,U)
        o=o+abs_*smooth(1.03,1.07,U)*smooth(1.275,1.25,U)*(.011*np.exp(-((q-13)/11)**4)*(.35+.65*np.cos((U-1.232)*2*np.pi/.066))-.007*g2(q,4.5)-.008*g2(q-31,6)+.007*g2(q-48,11)*(.5+.5*np.cos((U-1.20+q*.0012)*2*np.pi/.05)))
        return o+a*(.030*g2(q-100,48)*g2(U-1.458,.030)+.018*g2(q-98,26)*g2(U-1.30,.07)-.013*g2(q-180,9)*smooth(1.0,1.06,U)*smooth(1.47,1.42,U)+.014*g2(q-146,20)*g2(U-1.355,.055)+.008*g2(q-162,12)*g2(U-1.13,.07))
    return f
def biceps(a=1.):
    """рельеф руки: t 0 наружу, 90 вперёд"""
    def f(U,T):
        q=lambda c:np.abs(dt(T,c));return a*(.017*g2(q(10),80)*g2(U-.150,.040)-.011*g2(U-.200+.012*np.cos(rad(T)),.013)+.017*g2(q(92),42)*g2(U-.262,.040)+.014*g2(q(272),45)*g2(U-.250,.045)-.007*g2(q(35),12)*g2(U-.26,.05)-.006*g2(U-.335,.016)+.013*g2(q(55),50)*g2(U-.400,.040)+.008*g2(q(250),45)*g2(U-.410,.05)-.005*g2(q(8),9)*g2(U-.42,.06))
    return f
def hollow(f,k=16.,lo=.68,hi=1.05): return lambda U,T:np.clip(1+k*f(U,T),lo,hi)       # во впадинах темнее
def bare(f,sk,a=1.,abs_=1.,n=42,col=None,y0=1.0):
    F=chest(a,abs_);us=np.r_[np.linspace(y0,1.24,9),1.262,1.285,1.31,1.338,1.366,1.392,1.42,1.45,1.476,1.515];h=hollow(F);l=lit(.98,1.33,.84,1.06);return f.add(f.T.shell(us,n,col or sk,.004,lambda U,T:l(U,T)*h(U,T),fold=lambda U,T:F(U,T)))
def limbs_(f,sk,a=1.,x1=.566,n=22,sides=('.L','.R'),col=None):
    F=biceps(a);us=np.r_[.09,.12,.15,.178,.202,.226,.25,.275,.30,.335,.37,.40,.43,.47,.52,x1];us=us[us<=x1+1e-6];h=hollow(F);l=lit(.05,.2,.94,1.04)
    for sd in sides: f.add(f.A[sd].shell(us,n,col or sk,.004,lambda U,T:l(U,T)*h(U,T),fold=F))
    return f
def scar(s,pts,col,w=.009,off=.006,stitch=None):
    """рубец, при желании со стежками"""
    o=[s.strap(pts,w,off,col,taper=True)]
    if stitch:
        for a,b in zip(pts[:-1],pts[1:]):
            m=((a[0]+b[0])/2,(a[1]+b[1])/2);du,dt_=b[0]-a[0],(b[1]-a[1])*.0026;L=np.hypot(du,dt_)+1e-9;x,y=-dt_/L*.022,du/L*.022/.0026;o.append(s.strap([(m[0]-x,m[1]-y),(m[0]+x,m[1]+y)],.006,off+.004,stitch))
    return o
def chain(s,pts,n,col,c2,off=.030,r=.026,w=.0085):
    """цепь по поверхности: звенья через одно плашмя и на ребре"""
    P=np.array(pts,float);u=np.linspace(0,1,n);x=np.linspace(0,1,len(P));A=np.array([np.interp(u,x,P[:,0]),np.interp(u,x,P[:,1])]).T;q=s.at(A[:,0],A[:,1],off);N=s.normal(A[:,0],A[:,1]);o=[]
    for i in range(n):
        d=q[min(i+1,n-1)]-q[max(i-1,0)];d/=np.linalg.norm(d);b=np.cross(d,N[i]);b=N[i] if i%2 else b;L=np.linalg.norm(q[1]-q[0])*.68;an=np.linspace(0,2*np.pi,9);o.append(s.put(rod(s.H,[q[i]+d*np.cos(a)*L+b*np.sin(a)*r*.62 for a in an],[w]*9,col if i%2 else c2,'Chest',4,crease=30)))
    return o
def spikes(s,ps,col,L=.050,r=.014,off=.012):
    o=[]
    for u,t in ps: a=s.at(u,t,off-.004);n=s.normal(u,t);o.append(s.put(rod(s.H,[a,a+n*L*.3,a+n*L],[r,r*.72,.001],[rgb(col,.75),col],'Chest',5,crease=22)))
    return o
def grow(H,r,m,k,arm=None,leg=None):
    """на скелет r с утолщением: точка у каждой кости отходит в k раз дальше"""
    if isinstance(m,(list,tuple)): return [grow(H,r,q,k,arm,leg) for q in flatl(m)]
    n=len(H.names);K=np.full(m.w.shape[1],float(k))
    for i,b in enumerate(H.names):
        if arm and b[:-2] in('UpperArm','LowerArm','Wrist'): K[i]=arm
        if leg and (b[:-2] in('UpperLeg','LowerLeg') or b[:4]=='Foot'): K[i]=leg
    P=np.zeros((m.w.shape[1],3));Q=P.copy();P[:n]=r.pos[:n];Q[:n]=H.pos;W=m.w/np.maximum(m.w.sum(1,keepdims=True),1e-9);m.v=m.v*(W@K)[:,None]+W@(P-Q*K[:,None]);return m
def plate_arm(f,sd,c1,c2,metal,glow=None):
    """железная рука: чешуя на плече, наручи, заклёпки, раскалённый локоть"""
    A=f.A[sd];o=[A.shell([.09,.20,.33],18,c2,.004)];o+=[A.shell([.105+.055*i,.135+.055*i,.170+.055*i],18,c1 if i%2 else c2,lambda U,T,i=i:.016+.014*smooth(.12+.055*i,.17+.055*i,U),rim=.010,crease=26) for i in range(4)]
    o+=[A.shell([.325,.345,.365],18,glow or c1,.008,em=1 if glow else 0)]+[A.shell([x0,x0+.03,x0+.062],18,c,lambda U,T:.018+.010*g2(U-x0-.03,.03),rim=.010,crease=26) for x0,c in((.365,c2),(.430,c1),(.495,c2))]+[A.stud(x,t,.010,.010,metal,6,.028) for x in(.396,.461,.526) for t in(0,70,-70)];return f.add(o)
# ---------- наряды ----------
def brute(H):
    sk=0xE0A57E;s2=0xC88262;pt=0x36405C;le=0x8C4A2A;l2=0x46281C;ir=0x8C98AA;i2=0x5C667A;br=0xDDB04A;red=0xC8342C;bn=0xF2E6C6;pa=0xD23A2E
    f=Big(H,False,1.24,1.18,belly=.036,ak=1.44,lk=1.24,baggy=.022,tuck=.42);T=f.T;bare(f,sk,1.,.8,col=lambda u,t:pa if 1.40<u<1.43 and 22<abs((t+180)%360-180)<64 else sk)
    f.add(*[T.stud(1.318,s_*41,.013,.004,s2,8,.024) for s_ in(-1,1)],scar(T,[(1.30,12),(1.24,24),(1.17,30)],0xE8B898,.012,.012),scar(T,[(1.39,-60),(1.34,-52),(1.30,-56)],0xE8B898,.010,.018))
    limbs_(f,sk,1.15,col=lambda u,t:pa if .285<u<.300 or .310<u<.322 else sk);f.hands(s2)
    # цепь через плечо, широкий пояс с пластинами, рваная набедренная повязка, шкура
    f.add(chain(T,[(1.46,-52),(1.40,-34),(1.30,-10),(1.20,16),(1.10,44),(1.04,66)],15,ir,i2,.034))
    f.trunk(pt,y0=.845,y1=1.03,off=.008);f.add(hem(T,.60,1.03,16,red,l2,18,342,.026,.105,8,.6,.012,4,torn(9,.11,.3),legs=f.L),hem(T,.50,1.03,4,red,br,-15,15,.040,.110,2,0,.004,4,torn(9,.03),legs=f.L));f.belt(1.025,.078,l2,br,off=.044,buckle=(.048,.040));f.add(*[T.stud(1.025,t,.022,.012,ir,6,.050) for t in(34,62,90,118,-34,-62,-90,-118,150,-150)])
    f.add(*[T.strap([(1.0,s_*50),(.93,s_*52),(.88,s_*50)],.040,.075,0x8A7A62,edge=0xB8A888) for s_ in(-1,1)])
    f.bracer(.385,.555,le,i2,.014,flare=.010,n=18,lace=0xD8C49A);f.both(lambda sd,q:[f.A[sd].band(.470,.022,.024,i2,18),spikes(f.A[sd],[(.470,t) for t in(-60,-20,20,60)],bn,.052,.015,.030)])
    f.legs(lambda u,t:0x6A5048 if .62<u<.74 and 20<(t+180)%360-180<95 else pt,fold=creases(.006,1.0,.3,.50,.06,1.));f.both(lambda sd,q:[f.L[sd].shell([.18,.26,.34,.42],7,ir,lambda U,T:.024+.012*np.maximum(0,np.cos(rad(T))),t0=-72,t1=72,rim=.010,crease=26),f.L[sd].shell([.45,.49,.53,.57],7,i2,lambda U,T:.016+.026*g2(U-.51,.026)*np.maximum(0,np.cos(rad(T))),t0=-90,t1=90,rim=.010,crease=26)]);f.boots(0x5A3C2A,0x241812,.40,0x8A7A62,.07,straps=2,strapc=l2,toe=i2);return f.done()
def butcher(H):
    sk=0x9CBA7C;s2=0x7EA064;s3=0xE0B49A;ap=0xDCCFB2;a2=0xA08C6C;pt=0x503A5C;le=0x6E3A2C;l2=0x3C241E;st=0x8C94A2;ro=0xB4743A;th=0x3A2A26
    f=Big(H,False,1.16,1.18,belly=.155,ak=1.46,lk=1.30,baggy=.024,tuck=.38);T=f.T;bare(f,sk,.75,0.,n=36)
    limbs_(f,sk,.75,col=lambda u,t:s3 if .235<u<.36 else sk);f.hands(s2)
    # чужая кожа на руках пришита крупными стежками
    f.both(lambda sd,q:[scar(f.A[sd],[(x,t) for t in range(-40,200,30)],s2,.010,.018,th) for x in(.240,.352)]);f.add(scar(T,[(1.45,38),(1.38,46),(1.31,52)],s2,.012,.022,th),scar(T,[(1.36,150),(1.28,165),(1.20,178),(1.12,190)],s2,.014,.016,th))
    f.trunk(pt,y0=.845,y1=1.02,off=.006);bib(f,[(1.00,66),(1.08,60),(1.18,50),(1.28,40),(1.34,33),(1.365,31)],ap,a2,.036,n=10);braces(f,28,1.355,.034,l2,.030,rgb(l2,1.5))
    f.add(hem(T,.44,1.02,13,ap,a2,-68,68,.032,.105,5,0,.010,5,torn(6,.05,.2),legs=f.L),T.strap([(1.145,8),(1.14,17),(1.13,26)],.072,.007,rgb(ap,.84),.038,edge=rgb(ap,.62)),T.box(.90,-30,.040,.046,.006,rgb(ap,1.2),.070,8),*[T.strap([(y,t-a),(y+b,t+a)],w,.003,rgb(ap,.62),.038,taper=True) for y,t,a,b,w in((1.25,-14,6,.02,.024),(1.09,-24,8,-.02,.030),(1.18,-30,4,.03,.022),(1.30,12,5,.01,.018))])
    f.belt(1.015,.062,l2,st,off=.046,buckle=(.038,.034));f.add(*[T.strap([(1.0,t),(.94,t),(.90,t)],.012,.062,st) for t in(74,92,-74)],*[T.stud(.895,t,.018,.014,ro,6,.062) for t in(74,92,-74)])
    f.bracer(.400,.558,le,l2,.014,flare=.012,n=18,lace=0xC8B48A);f.legs(pt,fold=creases(.007,1.0,.3,.48,.07,1.));f.boots(0x4A3A32,0x1E1816,.36,None,straps=3,strapc=l2,buckle=st,toe=0x342A26);return f.done()
def smith(H):
    sk=0xCE8A64;s2=0xB06A48;ap=0x9A2E2A;a2=0x4A2620;pt=0x3A3850;ir=0x8688A0;i2=0x5A5A72;br=0xE2A23C;l2=0x36221E;hot=0xFF8A2A
    f=Big(H,False,1.24,1.16,belly=.030,ak=1.42,lk=1.24,baggy=.024,tuck=.40);T=f.T;bare(f,sk,1.05,.8);f.add(*[T.stud(1.318,s_*41,.013,.004,s2,8,.026) for s_ in(-1,1)],scar(T,[(1.42,-16),(1.37,-22),(1.33,-20)],0xD89A74,.010,.020))
    limbs_(f,sk,1.15,sides=('.R',));plate_arm(f,'.L',ir,i2,br,hot);f.both(lambda sd,q:[(fist)(H,sd,i2 if q>0 else s2,1.06,**(dict(glove=True,plate=(ir,ir)) if q>0 else {}))])
    f.trunk(pt,y0=.845,y1=1.03,off=.006);f.add(hem(T,.48,1.03,14,ap,br,-74,74,.034,.105,6,0,.009,5,torn(7,.05,.1),legs=f.L),hem(T,.70,1.03,8,a2,br,-40,40,.046,.095,3,0,.006,3,lambda t:.05*np.cos(rad(t)*3),legs=f.L),*[T.stud(y,t,.012,.010,br,6,.088) for y,t in((.80,-22),(.80,0),(.80,22))])
    f.belt(1.03,.080,l2,br,off=.044,buckle=(.050,.042),studs=0);f.add(*[T.strap([(1.06,s_*30),(1.20,s_*34),(1.33,s_*31),(1.42,s_*36),(1.455,s_*58)],.040,.040,a2,edge=rgb(a2,1.6)) for s_ in(-1,1)],*[T.buckle(1.24,s_*33,.024,.026,br,.044) for s_ in(-1,1)],T.strap([(1.06,150),(1.20,163),(1.34,163),(1.44,150)],.040,.034,a2),T.strap([(1.06,210),(1.20,197),(1.34,197),(1.44,210)],.040,.034,a2),T.pouch(.985,80,.042,.044,.022,ap,a2,br,.046))
    f.add(*[f.A['.R'].shell([.395,.44,.50,.560],18,ap,lambda U,T_:.014+.014*smooth(.56,.40,U),rim=.011,crease=30),f.A['.R'].band(.402,.018,.032,br,18),f.A['.R'].band(.553,.014,.020,br,18)])
    f.legs(pt,fold=creases(.006,1.0,.3,.50,.06,1.));f.boots(0x4E3428,0x1C1412,.39,None,straps=3,strapc=a2,buckle=br,toe=ir);return f.done()
def stoker(H):
    sk=0x9C86B4;s2=0x746090;so=0x4E4068;pt=0x3A3446;ir=0x6C6C84;i2=0x464456;br=0xE2A23C;l2=0x3A2420;ap=0x8A3A24;a2=0x46261E
    f=Big(H,False,1.22,1.16,belly=.105,ak=1.46,lk=1.26,baggy=.026,tuck=.36);T=f.T;bare(f,sk,.95,0.,n=38,col=lambda u,t:s2 if abs((t+180)%360-180)>128 else sk);f.add(*[T.stud(1.318,s_*42,.014,.004,s2,8,.026) for s_ in(-1,1)])
    limbs_(f,sk,1.1,col=lambda u,t:sk if u<.36 else s2);f.hands(so)
    f.trunk(pt,y0=.845,y1=1.01,off=.006);f.add(hem(T,.46,1.02,12,ap,br,-60,60,.032,.100,5,0,.010,5,torn(7,.06,.2),legs=f.L),hem(T,.66,1.02,8,a2,None,64,296,.030,.090,5,0,.010,3,torn(8,.08),legs=f.L))
    f.belt(1.005,.074,l2,br,off=.046,buckle=(.044,.038));f.add(*[T.strap([(1.34,s_*36),(1.43,s_*38),(1.47,s_*90)],.044,.028,l2,edge=rgb(l2,1.7)) for s_ in(-1,1)],*[T.strap([(1.06,s_*56),(1.18,s_*46),(1.28,s_*38),(1.36,s_*36)],.044,.028,l2,edge=rgb(l2,1.7)) for s_ in(-1,1)],*[T.stud(y,s_*t,.012,.010,br,6,.034) for s_ in(-1,1) for y,t in((1.12,51),(1.23,41),(1.38,37))])
    f.bracer(.395,.560,ir,br,.018,flare=.014,n=18,studs=br);f.legs(pt,fold=creases(.006,1.0,.3,.46,.06,1.));f.both(lambda sd,q:[f.L[sd].shell([.38,.43,.48,.52],7,ir,lambda U,T_:.018+.028*g2(U-.455,.030)*np.maximum(0,np.cos(rad(T_))),t0=-95,t1=95,rim=.011,crease=26)]);f.boots(i2,0x1A1618,.35,None,straps=3,strapc=ir,buckle=br,toe=ir,k=1.08);return f.done()
