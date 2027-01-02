"""Настоящее золото для построек VIP-зон: точёные детали без граней, метка металла 250 (блеск и отражение неба рисует EmberMetal),
камни в оправах и круглая корона. Корона выдумана: восемь лепестков, жемчуг и бархат, без креста."""
from gates import *
LAC=(0x6A3A9C,0x5A2E86,0x7644AC)
METAL,GLOSS=5.2/255,4.2/255
PALE,GOLD,DEEP,PEARL=0xFFD870,0xF2B032,0xB06A18,0xFFF2DC
def metal(ms,k=1.):
    """золото, которое блестит само: тон почти ровный, снизу и в складках теплее"""
    for m in ms:
        y=m.v[m.f][:,:,1];lo,hi=m.v[:,1].min(),m.v[:,1].max();t=np.clip((y-lo)/max(hi-lo,1e-6),0,1)[...,None] if hi-lo>.05 else np.full(y.shape+(1,),.75)
        m.cc=np.clip((hexc(0xF2A42A)*(1-t)+hexc(0xFFDE86)*t)*k,0,1);m.em[:]=METAL;m.calm=.55
    return ms
def turned(c,rows,n=22,crease=34):
    """точёная деталь: rows — (высота, радиус) снизу вверх"""
    return rod(RG,[V(*c)+V(0,y,0) for y,_ in rows],[r for _,r in rows],GOLD,B,n,crease=crease)
def orb(p,r,n=14):
    a=np.linspace(-np.pi/2+.12,np.pi/2-.12,max(6,n//2));return rod(RG,[V(*p)+V(0,np.sin(t)*r,0) for t in a],[np.cos(t)*r for t in a],GOLD,B,n,crease=70)
def pearl(p,r,n=12):
    m=orb(p,r,n);m.fc[:]=hexc(PEARL);m.cc=None;m.em[:]=GLOSS;m.calm=.25;return m
def hoop(c,r,w,axis=(0,1,0),n=14,k=6,sy=1.):
    a=unit(V(*axis));x=unit(np.cross(a,V(.13,.05,1) if abs(a[2])<.9 else V(1,.05,.1)));y=np.cross(a,x);return rod(RG,[V(*c)+x*np.cos(t)*r+y*np.sin(t)*r*sy for t in np.linspace(0,2*np.pi,n+1)],[w]*(n+1),GOLD,B,k,crease=70)
def jewel(c,d,r,col,n=8,gold=None,sink=.10):
    """огранённый камень в золотой оправе, смотрит вдоль d: площадка, грани короны и поясок"""
    c=V(*c);d=unit(V(*d));x=unit(np.cross(d,V(0,1,0)) if abs(d[1])<.9 else V(1,0,0));y=np.cross(d,x);a=(np.arange(n)+.5)*2*np.pi/n;ring=lambda k,h:c+d*h*r+(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y)*r*k
    m=loft(RG,[ring(1.,-sink),ring(1.,.16),ring(.58,.52)],col,B,crease=8);N=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    t=np.clip(.80+.42*(N@unit(V(-.35,.75,-.55)))+.10*np.sin(np.arange(len(N))*2.4),.45,1.45)[:,None];C=hexc(col);m.fc=np.clip(C*t+np.clip(t-1.05,0,1)*.55,0,1);m.cc=None;m.em[:]=.47
    if gold is not None: gold.append(hoop(c+d*r*.10,r*1.08,r*.20,d,12,5))
    return m
def petal(c,a,R0,h,w,out,th=.030,n=9):
    """лепесток короны: узкая шейка, широкая грудь, острый кончик; отгибается наружу"""
    u=V(np.cos(a),0,np.sin(a));s=V(-np.sin(a),0,np.cos(a));T=np.linspace(0,1,n);W=w*np.interp(T,(0,.14,.30,.56,.80,.94,1),(1.,.78,.66,.98,.72,.28,.05));P=[V(*c)+u*(R0+out*t**2.2)+V(0,h*t,0) for t in T];R_=[]
    for p,q in zip(P,W): R_.append(np.array([p+s*q*x+u*(z*th+.10*q*(1-abs(x))) for x,z in((-1,0),(-.5,.8),(0,1.25),(.5,.8),(1,0),(.5,-.8),(0,-1.),(-.5,-.8))]))
    return loft(RG,R_,GOLD,B,crease=42)
def coronet(c,k=1.,tilt=None,velvet=LAC[2]):
    """круглая корона: обод с камнями, восемь лепестков через один выше, жемчуг на концах и бархатная подкладка"""
    gd=[];ms=[];o=(0,0,0)
    gd.append(turned(o,[(-.02,.555),(0,.600),(.045,.612),(.085,.575),(.10,.560),(.24,.560),(.255,.575),(.295,.606),(.335,.590),(.35,.548)],32,30))
    for i in range(8):
        a=(i+.5)*np.pi/4-np.pi/2+np.pi/8;big=i%2;h=.60 if big else .40;ou=.17 if big else .12;gd.append(petal((0,.31,0),a,.545,h,.165 if big else .125,ou));u=V(np.cos(a),0,np.sin(a))
        e=u*(.545+ou+.015)+V(0,.31+h+.050,0);(gd if big else ms).append((orb if big else pearl)(e,.078 if big else .062));
        if big: gd.append(hoop(e-V(0,.066,0),.040,.016,(0,1,0),10,5))
        ms.append(jewel(u*.568+V(0,.170,0),u,.088 if big else .066,0xFF2E52 if big else 0x2EA2FF,8,gd))
        if big: ms.append(jewel(u*(.545+.060)+V(0,.31+.34*.86,0),u+V(0,-.10,0),.060,0x38D8A0,8,gd))
        b=a+np.pi/8;w=V(np.cos(b),0,np.sin(b));ms.append(pearl(w*.590+V(0,.355,0),.040,10))
    v=sculpt(RG,[ell((0,.24,0),(.50,.44,.50),velvet,B,k=.03)],.07,420,noise=.012,nf=5,crease=60);th=np.arctan2(v.v[:,2],v.v[:,0]);g=1-.045*np.abs(np.cos(th*4))**6*np.clip((v.v[:,1]-.2)/.2,0,1);v.v[:,[0,2]]*=g[:,None];ms.append(v);gd+=[orb((0,.70,0),.075),hoop((0,.672,0),.085,.022,(0,1,0),14,5)]
    o=ms+metal(gd)
    for m in o: m.v=(tilt.apply(m.v) if tilt is not None else m.v)*k+V(*c)
    return o
def finial(c,k=1.):
    """шар на столбе: поясок камней, рёбра-дольки, точёный шпиль"""
    gd=[turned((0,0,0),[(0,.34),(.035,.345),(.06,.30),(.085,.20),(.13,.135),(.17,.125),(.20,.16),(.225,.165),(.245,.13)],24,32)];ms=[]
    a=np.linspace(-np.pi/2+.35,np.pi/2-.22,13);b=rod(RG,[V(0,.50+np.sin(t)*.285,0) for t in a],[np.cos(t)*.30 for t in a],GOLD,B,48,crease=70);th=np.arctan2(b.v[:,2],b.v[:,0]);b.v[:,[0,2]]*=(1-.070*(1-np.abs(np.sin(th*6)))**2)[:,None];gd.append(b)
    gd.append(turned((0,.50,0),[(-.048,.290),(-.034,.312),(.034,.312),(.048,.290)],32,30));gd.append(turned((0,.765,0),[(0,.10),(.02,.125),(.05,.120),(.07,.070),(.10,.048),(.14,.060),(.165,.062),(.19,.040),(.30,.020),(.40,.004)],16,34))
    for q in range(8): t=q*np.pi/4+np.pi/8;u=V(np.cos(t),0,np.sin(t));ms.append(jewel(u*.308+V(0,.50,0),u,.052,0xB45CFF if q%2 else 0xFF2E52,8,gd))
    o=ms+metal(gd)
    for m in o: m.v=m.v*k+V(*c)
    return o
def curve(P,n):
    """плавная линия через точки"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);return CubicSpline(np.arange(len(P)),P)(np.linspace(0,len(P)-1,n))
def scroll(x,y,z,g,k=1.):
    """завиток: усик утончается и закручивается, на конце бусина, у корня лист"""
    t=np.linspace(0,1,26);a=np.pi*.5+t*2*np.pi*1.28;r=.215*(1-t)**.8+.040;cx,cy=.56,.13;coil=np.c_[cx-np.cos(a)*r,cy+np.sin(a)*r]
    P=np.r_[curve([(0,.02),(.16,.13),(.34,.30),coil[0]],12)[:-1],coil]
    P=np.c_[x+g*P[:,0]*k,y+P[:,1]*k,np.full(len(P),z)];w=np.interp(np.linspace(0,1,len(P)),(0,.15,.5,1),(.078,.070,.050,.022))*k
    return [rod(RG,P,w,GOLD,B,9,crease=70),orb(P[-1],.050*k,10)]
