"""Кузница: оружие врагов и железо на них. Топор, молот, дубина, нож, лук, наплечник и язык пламени.
Всё лежит в осях кисти, как в arms.py: P(a,s,y), где a вдоль древка, s к кромке, y из плоскости. Цвет меняется плавно, кромка и фаска светлее,
рёбра видны только там, где они есть у настоящего железа."""
from sculpt import *
V=lambda *a:np.array(a,float);UP=V(0,1,0)
unit=lambda v:np.array(v,float)/max(1e-9,np.linalg.norm(v))
def mixc(a,b,t): return hexc(a)*(1-t)+hexc(b)*t
def ramp(cols,k):
    C=np.array([hexc(c) for c in cols]);x=np.clip(k,0,1)*(len(C)-1);i=np.minimum(x.astype(int),len(C)-2);t=(x-i)[...,None];return C[i]*(1-t)+C[i+1]*t
def grade(m,k,cols,em=None):
    """плавный цвет: k у каждой вершины от 0 до 1; em так же, числом или списком"""
    m.cc=ramp(cols,np.asarray(k))[m.f];m.fc=m.cc.mean(1)
    if em is not None: e=np.atleast_1d(np.array(em,float));m.em=np.interp(np.clip(k,0,1),np.linspace(0,1,max(2,len(e))),e if len(e)>1 else np.repeat(e,2))[m.f].mean(1)
    return m
def along(m,a,b,cols,em=None): a=V(*a);d=V(*b)-a;return grade(m,(m.v-a)@d/(d@d),cols,em)
def frame(H,sd,hand,g=None):
    """точка на древке по осям кисти"""
    g0,z,x,b=hand(sd);g0=g0 if g is None else g;return (lambda a,s=0,y=0:g0+z*a+x*s+UP*y),z,x,b
# ---------- огонь ----------
def flame(r,c,d,L,w,b,col,side=(1,0,0),bend=.25):
    """язык пламени: пузатый у корня, гнётся волной, сходит в остриё; цвет от жара к светлому кончику"""
    c=V(*c);d=unit(d);s=V(*side);s=s-d*(s@d);s=unit(s) if np.linalg.norm(s)>1e-6 else unit(np.cross(d,V(.3,1,.2)));q=np.cross(d,s);k=1. if bend>=0 else -1.;B=max(.10,abs(bend))*k
    ts=np.array([0,.12,.30,.50,.70,.87,1.]);P=[c+d*L*t+s*L*(B*t*t*1.05-.10*k*np.sin(t*np.pi)*(1-t*.4)+.05*k*np.sin(t*7.5)*t) for t in ts]
    m=rod(r,P,np.array([.62,.98,1.,.80,.50,.22,.012])*w*1.06,col[0],b,6,em=1,crease=85);t=np.clip((m.v-c)@d/L,0,1);m=grade(m,t**.85,list(col)+[0xFFF3C4 if hexc(col[-1])[0]>.9 and hexc(col[-1])[2]<.6 else col[-1]],1.);return m
# ---------- древко ----------
def haft(r,P,b,a0,a1,q,cols,n=8,bands=(),metal=0x59616F,wrap=None,pommel=1.45,seed=1):
    """древко: чуть кривое, книзу темнее; bands кольца (где, ширина), wrap (от, до, цвет, цвет) обмотка витками, pommel оковка низа"""
    rng=np.random.default_rng(seed);t=np.linspace(0,1,8);A=a0+(a1-a0)*t;w=rng.uniform(-.05,.05,8)*q;w[[0,-1]]=0;o=[along(rod(r,[P(a,0,y) for a,y in zip(A,w)],q*np.array([.96,1.02,.97,1.0,.94,.98,1.0,1.03]),cols[0],b,n,crease=80),P(a0),P(a1),cols)]
    if wrap:
        x0,x1,c1,c2=wrap;k=max(3,int((x1-x0)/(q*1.5)));E_=np.linspace(x0,x1,k+1)
        for i in range(k): u,v=E_[i],E_[i+1];o.append(rod(r,[P(u),P(u+(v-u)*.3),P(u+(v-u)*.7),P(v)],[q*1.10,q*1.36,q*1.36,q*1.10],(c1,c2)[i%2],b,n,crease=50))
    for a,h in bands: o.append(band(r,P,b,a,h,q*1.32,metal,n+1))
    if pommel: o.append(along(rod(r,[P(a0-q*1.5),P(a0-q*1.2),P(a0-q*.2),P(a0+q*.7),P(a0+q*.9)],q*np.array([.55,1.,pommel,1.25,1.05]),metal,b,n+1,crease=48),P(a0-q*1.5),P(a0+q),[tint(metal,.72),tint(metal,1.25),metal]))
    return o
def tint(c,k): q=np.clip(hexc(c)*k*255+.5,0,255).astype(int);return int(q[0]<<16|q[1]<<8|q[2])
def band(r,P,b,a,h,q,metal,n=9):
    m=rod(r,[P(a-h),P(a-h*.72),P(a+h*.72),P(a+h)],[q*.90,q,q,q*.90],metal,b,n,crease=40);return grade(m,.5+.5*unit_y(m),[tint(metal,.78),metal,tint(metal,1.22)])
def unit_y(m): y=m.v[:,1];c=(y.max()+y.min())/2;return np.clip((y-c)/max(1e-6,(y.max()-y.min())/2),-1,1)
# ---------- топор ----------
def bit(r,P,b,s,r0,L,h,steel=0x7C889A,edge=0xB6C3D1,inlay=None,nick=(.30,),beard=.22,at=0.,em=(0,0),jag=0.,thick=.026):
    """лезвие топора: шейка, расходящиеся щёки, полумесяц кромки с фаской, нижний рог длиннее. s — сторона, at — где на древке середина"""
    U=np.array([0,.16,.36,.58,.70,.765,.80,1.]);T=np.linspace(-1,1,11);nu,nt=len(U),len(T);G=np.zeros((2,nu,nt,3))
    hu=np.interp(U,[0,.16,.36,.58,.80,1.],[.46,.38,.44,.64,.93,1.10])*h;th=np.interp(U,[0,.16,.58,.80,1.],[1.,.80,.56,.42,.03])*thick
    for i,u in enumerate(U):
        for j,t in enumerate(T):
            a=at+t*hu[i]*(1+beard*(t<0)*u*u*-t);q=r0+L*(u*.88+.20*u*u*(1-abs(t)**2.2))
            if i==nu-1:
                for n_ in nick:
                    if abs(t-n_)<.11: q-=L*.085
                if jag: q+=L*jag*(1.1,-1.3,.4,-.5,1.5,-.9,.2,-1.4,1.0,-.6,.9)[j]
            for k in(0,1): G[k,i,j]=P(a,s*q,(1-2*k)*th[i])
    v=G.reshape(-1,3);I=lambda k,i,j:(k*nu+i)*nt+j;f=[];c=[];e=[];C=ramp([tint(steel,.62),tint(steel,.86),steel,tint(steel,1.10)],U/.80);ed=hexc(edge);il=hexc(inlay) if inlay is not None else None
    for k in(0,1):
        for i in range(nu-1):
            for j in range(nt-1):
                p=[I(k,i,j),I(k,i+1,j),I(k,i+1,j+1),I(k,i,j+1)];p=p if k==0 else p[::-1]
                def cl(q): i_=(q//nt)%nu;return ed*(.86 if i_==nu-2 else 1.04) if i==nu-2 else il if (il is not None and i in(4,)) else C[i_]*(.92 if i==5 else 1.)
                for t in((0,1,2),(0,2,3)): f.append([p[x] for x in t]);c.append([cl(p[x]) for x in t]);e.append(em[1] if i==nu-2 else em[0])
    rim=[(0,j) for j in range(nt)]+[(i,nt-1) for i in range(1,nu)]+[(nu-1,j) for j in range(nt-2,-1,-1)]+[(i,0) for i in range(nu-2,0,-1)]
    for a,q in zip(rim,rim[1:]+rim[:1]):
        A,B_,D,E_=I(0,*a),I(0,*q),I(1,*q),I(1,*a);cc=ed*.95 if a[0]==nu-1 and q[0]==nu-1 else hexc(tint(steel,.80))
        for t in((A,B_,D),(A,D,E_)): f.append(list(t));c.append([cc]*3);e.append(em[1] if a[0]==nu-1 else em[0])
    m=solid(r,v,f,0xFFFFFF,b,0,13);t_=trimesh.Trimesh(v,f,process=False)
    c=np.array(c);
    if (m.f!=np.array(f)).any(): c=c[:,::-1]
    m.cc=np.clip(c,0,1);m.fc=m.cc.mean(1);m.em=np.array(e,float);return m
def axehead(r,P,b,at,k=1.,two=False,steel=0x7C889A,edge=0xB6C3D1,iron=0x4E5664,inlay=None,back=True,nick=(.30,),q=.021):
    """голова топора: проух с ободками, лезвие (или два), сзади клюв"""
    o=[]
    m=rod(r,[P(at-.066*k),P(at-.060*k),P(at-.046*k),P(at-.040*k),P(at+.040*k),P(at+.046*k),P(at+.060*k),P(at+.066*k)],k*np.array([.028,.036,.036,.032,.032,.036,.036,.028]),iron,b,10,crease=38);o.append(grade(m,.5+.5*unit_y(m),[tint(iron,.75),iron,tint(iron,1.35)]))
    o.append(bit(r,P,b,1,.016*k,.200*k,.150*k,steel,edge,inlay,nick,at=at,thick=.027*k))
    if two: o.append(bit(r,P,b,-1,.016*k,.200*k,.150*k,steel,edge,inlay,tuple(-n for n in nick),at=at,thick=.027*k))
    elif back: o.append(along(rod(r,[P(at,-.016*k),P(at,-.060*k),P(at-.006*k,-.105*k),P(at-.030*k,-.150*k)],k*np.array([.030,.026,.017,.0015]),steel,b,7,crease=60),P(at),P(at-.03*k,-.15*k),[iron,steel,edge]))
    for y in(-1,1): o.append(rod(r,[P(at,0,y*.030*k),P(at,0,y*.037*k),P(at,0,y*.040*k)],k*np.array([.013,.012,.005]),inlay or 0xB9C4D2,b,7,crease=50))
    o.append(along(rod(r,[P(at+.060*k),P(at+.085*k),P(at+.115*k)],k*np.array([.024,.020,.002]),iron,b,8,crease=50),P(at+.06*k),P(at+.115*k),[iron,tint(iron,1.6)]));return o
def axe(r,P,b,L=.62,k=1.,two=False,wood=0x6B4A2E,steel=0x7C889A,edge=0xB6C3D1,wrap=0x3A2A22,back=True,low=-.24,iron=0x4E5664,inlay=None,nick=(.30,),seed=1):
    q=.0205*k**.6;return haft(r,P,b,low,L+.02,q,[tint(wood,.70),wood,tint(wood,1.14)],8,((L-.11*k,.012*k),),iron,(-.105,.105,wrap,tint(wrap,1.45)),seed=seed)+axehead(r,P,b,L,k,two,steel,edge,iron,inlay,back,nick)
# ---------- молот ----------
def block(r,P,b,at,S,sec,n=20,pw=5.,crease=36):
    """тело вдоль s: сечения (s, полувысота вдоль древка, полутолщина); углы скруглены"""
    t=(np.arange(n)+.5)*2*np.pi/n;ca,sa=np.cos(t),np.sin(t);R_=(np.abs(ca)**pw+np.abs(sa)**pw)**(-1/pw);return loft(r,[np.array([P(at+a*x,s,y*z) for a,z in zip(ca*R_,sa*R_)]) for s,(x,y) in zip(S,sec)],0xFFFFFF,b,crease=crease)
def maul(r,P,b,at,hx,hq,iron=0x4E4A56,trim=0xB9823A,hot=None,waist=.80,vents=0,pw=5.,rivet=True,glow=None):
    """голова молота: два бойка с фаской, шейки поуже, обойма посередине; hot — раскалённые бойки и щели"""
    o=[];S=[];K=[];C=[];d,m_,l=tint(iron,.66),iron,tint(iron,1.42);ht=hexc(hot) if hot is not None else None
    half=[(1.,.74,l),(.992,.80,l),(.955,.95,l),(.90,1.,m_),(.70,1.,m_),(.655,.93,d),(.62,waist*1.03,d),(.56,waist,d),(.30,waist,m_)]
    for s,q,c in half: S.append(s*hx);K.append(q);C.append(hexc(c))
    S=S+[-s for s in S[::-1]];K=K+K[::-1];C=C+C[::-1];n=20;m=block(r,P,b,at,S,[(q*hq,q*hq) for q in K],n,pw)
    c=np.repeat(np.array(C),n,0);c=np.vstack([c,[C[0]],[C[-1]]]);c=c*(1+.16*unit_y(m))[:,None];m.cc=np.clip(c,0,1)[m.f];m.fc=m.cc.mean(1);o.append(m)
    g=block(r,P,b,at,np.array([-.30,-.285,-.25,.25,.285,.30])*hx,[(q*hq,q*hq) for q in(waist,.97,1.05,1.05,.97,waist)],n,pw);o.append(grade(g,.5+.5*unit_y(g),[tint(trim,.62),trim,tint(trim,1.30)]))
    if hot is not None:
        for s in(-1,1):
            f=block(r,P,b,at,s*hx*np.array([.985,1.012,1.020]),[(q*hq,q*hq) for q in(.70,.68,.02)],n,pw,crease=70);cc=(f.v-P(at,s*hx));q=np.linalg.norm(cc-np.outer(cc@unit(P(at,1)-P(at)),unit(P(at,1)-P(at))),axis=1)/hq/.72;o.append(grade(f,q,[0xFFE9A0,tint(hot,1.25),hot,tint(hot,.72)],1.))
    for i in range(vents):       # щели на обеих щеках: внутри жар
        for s in(-1,1):
            for y in(-1,1):
                p=lambda a,w:P(at+a*hq,s*hx*.80+(i-(vents-1)/2)*hx*.062,y*hq*(1.004+w));o.append(along(rod(r,[p(-.46,0),p(-.40,.004),p(.40,.004),p(.46,0)],[.003,hx*.017,hx*.017,.003],glow or hot,b,6,em=1,crease=60,sy=.5),p(-.46,0),p(.46,0),[glow or hot,tint(glow,1.35) if glow else 0xFFD76A,glow or hot],1.))
    if rivet:
        for y in(-1,1):
            for a in(-1,1):
                for s in(-1,1): o.append(rod(r,[P(at+a*hq*.62,s*hx*.13,y*hq*1.03),P(at+a*hq*.62,s*hx*.13,y*hq*1.09),P(at+a*hq*.62,s*hx*.13,y*hq*1.115)],hq*np.array([.095,.085,.03]),tint(trim,1.35),b,6,crease=60))
    return o
# ---------- лук ----------
def limbs(r,P,b,pts,rs,wood,tip,grip=0x3B2A22,n=8,m=21,bind=None):
    """плечи лука по сглаженной кривой: к концам светлее, роговые кончики, обмотка в руке и на изгибах"""
    A=np.array(pts,float);t=np.linspace(0,1,len(A));u=np.linspace(0,1,m);from scipy.interpolate import PchipInterpolator as I_
    a=I_(t,A[:,0])(u);s=I_(t,A[:,1])(u);q=I_(t,rs)(u);g=rod(r,[P(x,y) for x,y in zip(a,s)],q,wood,b,n,crease=80,sy=.72);k=np.repeat(np.abs(u-.5)*2,n);k=np.r_[k,1,1];o=[grade(g,k,[tint(wood,.72),wood,tint(wood,1.16),tint(wood,1.10),tip])]
    at=lambda v:P(np.interp(v,u,a),np.interp(v,u,s));w=lambda v:np.interp(v,u,q)
    for i in range(6): v=.455+.018*i;o.append(rod(r,[at(v-.008),at(v-.003),at(v+.003),at(v+.008)],w(.5)*np.array([1.05,1.30,1.30,1.05]),(grip,tint(grip,1.5))[i%2],b,n,crease=50,sy=.85))
    for v in(.27,.73,.12,.88): o.append(rod(r,[at(v-.012),at(v-.008),at(v+.008),at(v+.012)],w(v)*np.array([1.02,1.28,1.28,1.02]),bind or tip,b,n,crease=50,sy=.8))
    return o
# ---------- наплечник ----------
def spaulder(r,c,h,col,trim,b,rot=None,rivets=5,ridge=0.,n=20,rim=True):
    """наплечник: выпуклая пластина с ребром посередине, внизу валик, по нему заклёпки. h — полуразмеры, rot — наклон"""
    c=V(*c);h=V(*h);Q=rot.as_matrix() if rot is not None else np.eye(3);t=np.arange(n)*2*np.pi/n;o=[]
    def rg(y,q,k=0): return c+(np.c_[np.cos(t)*q,y+ridge*k*np.exp(-(np.abs(np.sin(t))/.16)**2),np.sin(t)*q]*h)@Q.T
    Y=[-.50,-.46,-.30,-.05,.22,.48,.70,.87,.97,1.0];Z=[.86,.985,1.0,.985,.925,.80,.63,.42,.20,.015];m=loft(r,[rg(y,q,min(1,(1-q)*1.6+.35) if i>1 else 0) for i,(y,q) in enumerate(zip(Y,Z))],col,b,crease=60);y=(m.v-c)@Q[:,1]/h[1];pale=lambda g:tint(col,min(g,1/hexc(col).max()));o.append(grade(m,(y+.5)/1.5,[tint(col,.55),tint(col,.86),col,pale(1.22),pale(1.42)]))      # золото не желтеет от пересвета
    if rim: k=loft(r,[rg(y,q) for y,q in((-.50,.90),(-.56,1.02),(-.46,1.085),(-.32,1.075),(-.25,.995))],trim,b,cap=False,crease=60);y=(k.v-c)@Q[:,1]/h[1];o.append(grade(k,(y+.56)/.31,[tint(trim,.60),trim,tint(trim,1.30)]))
    for i in range(rivets):
        a=np.pi*2*(i+.5)/rivets;d=V(np.cos(a),0,np.sin(a));p=c+Q@(V(d[0],-.12,d[2])*h*.985);u=Q@unit(V(d[0]*h[2],.18*h[1],d[2]*h[0]));w=h.min()*.13;o.append(rod(r,[p-u*w*.3,p+u*w*.30,p+u*w*.62,p+u*w*.80],[w,w*.92,w*.60,w*.06],tint(trim,min(1.2,1/hexc(trim).max())),b,8,crease=70))
    return o
def arc(r,c,h,trim,b,rot,at=-.58,w=.17,lift=.05):
    """широкая полоса каймы через весь купол наплечника (spaulder) поперёк плеча, место at от -1 до 1 вдоль плеча"""
    c=V(*c);h=V(*h);Q=rot.as_matrix();Y=[-.50,-.46,-.30,-.05,.22,.48,.70,.87,.97,1.0];Z=[.86,.985,1.0,.985,.925,.80,.63,.42,.20,.015];L=[]
    for x in(at-w/2,at+w/2):
        top=np.interp(abs(x),Z[:1:-1],Y[:1:-1]);y=np.r_[-.48,-.30,-.05,.20,.42,.60,.72,.82,.90]*(top+.0);y=np.r_[-.48,-.32,np.linspace(-.1,1,9)*top];q=np.interp(y,Y,Z);z=np.sqrt(np.maximum(q*q-x*x,0));z[-1]=0;P=np.c_[np.full(len(y),x),y,z];L.append(np.r_[P,(P*[1,1,-1])[:-1][::-1]])
    A,D=L;N=lambda P:P/np.linalg.norm(P*[1,1,1],axis=1)[:,None];f=lambda P,k:c+(P+N(P)*k)*h@Q.T;g=(D-A)*.12;rings=[np.array([f(A[i:i+1],-.02)[0],f(A[i:i+1],lift)[0],f((A+g)[i:i+1],lift*1.25)[0],f((D-g)[i:i+1],lift*1.25)[0],f(D[i:i+1],lift)[0],f(D[i:i+1],-.02)[0]]) for i in range(len(A))]
    return loft(r,rings,trim,b,crease=35)
def thorn(r,a,d,L,q,cols,b,bend=(0,0,0),n=7):
    """шип или рог: гладкий конус с лёгким изгибом"""
    a=V(*a);d=unit(d);B=V(*bend);t=np.array([0,.25,.5,.75,1.]);m=rod(r,[a+d*L*x+B*L*x*x for x in t],q*np.array([1.,.86,.62,.34,.015]),cols[0],b,n,crease=80);return along(m,a,a+d*L+B*L*.8,cols)
# ---------- дубина ----------
def club(r,P,b,prof,cols,metal=0x59616F,bands=(),n=10,seed=1,rough=.05):
    """дубина: корень дерева по точкам (вдоль, радиус), бугры и светлые жилы"""
    rng=np.random.default_rng(seed);A=np.array(prof,float);t=np.linspace(0,1,15);a=np.interp(t,np.linspace(0,1,len(A)),A[:,0]);from scipy.interpolate import PchipInterpolator as I_;q=np.maximum(.002,I_(A[:,0],A[:,1])(a));ph=np.arange(n)*2*np.pi/n;R_=[];K=[]
    for i,(x,w) in enumerate(zip(a,q)): e=1+rough*(np.sin(ph*3+x*9+seed)+.7*np.sin(ph*5-x*14))+rng.uniform(-.02,.02,n);R_.append(np.array([P(x,np.cos(p)*w*g,np.sin(p)*w*g) for p,g in zip(ph,e)]));K.append(.5+(e-1)/rough/3.2 if rough else np.full(n,.5))
    m=loft(r,R_,cols[0],b,crease=80);k=np.r_[np.concatenate(K),.6,.6];o=[grade(m,k,cols)]
    for x,h in bands: w=np.interp(x,A[:,0],A[:,1]);o.append(band(r,P,b,x,h,w*1.12,metal,n+2))
    return o

# ---------- арбалет и нож ----------
def beam(r,P,b,secs,cols,n=12,pw=3.2,crease=44):
    """брус по сечениям (вдоль, середина по высоте, полувысота, полуширина); верх светлее, вдоль тянутся волокна"""
    t=(np.arange(n)+.5)*2*np.pi/n;ca,sa=np.cos(t),np.sin(t);q=(np.abs(ca)**pw+np.abs(sa)**pw)**(-1/pw);m=loft(r,[np.array([P(a,h+x*hh,y*hw) for x,y in zip(ca*q,sa*q)]) for a,h,hh,hw in secs],cols[0],b,crease=crease);k=np.r_[np.tile(.5+.5*ca*q,len(secs)),.5,.5];return grade(m,k,cols)
def crossbow(r,p,b,wood=0x54392A,metal=0x59616F,tip=0xC3CDDA,cord=0xF3EAD8,mark=0xB64336,bolt=True):
    """арбалет: резное ложе с прикладом, стальная дуга, стремя, обвязка. p(вперёд, вверх, вбок). Возвращает части, дугу и тетиву отдельно: их гнёт игра"""
    o=[beam(r,p,b,[(-.345,.030,.050,.022),(-.330,.028,.066,.031),(-.24,.040,.060,.033),(-.14,.060,.036,.028),(-.02,.072,.030,.029),(.16,.076,.030,.033),(.34,.078,.028,.030),(.47,.080,.024,.026),(.525,.082,.016,.018)],[tint(wood,.62),wood,tint(wood,1.30)]),beam(r,p,b,[(-.20,.112,.004,.008),(-.17,.114,.010,.012),(.46,.114,.010,.012),(.49,.110,.005,.009)],[metal,tip],8)]
    o.append(along(rod(r,[p(-.02,.055),p(-.035,.0),p(-.02,-.055),p(.0,-.066)],[.017,.016,.013,.008],wood,b,7,crease=80),p(0,.055),p(0,-.06),[wood,tint(wood,.7)]));o.append(rod(r,[p(.06,.045),p(.055,.020),p(.035,.0)],[.007,.006,.004],metal,b,5,crease=80))
    o.append(beam(r,p,b,[(-.352,.029,.056,.026),(-.346,.029,.066,.034),(-.330,.029,.068,.035),(-.324,.029,.064,.033)],[tint(metal,.8),tint(metal,1.3)]));o.append(beam(r,p,b,[(.445,.082,.032,.034),(.452,.082,.038,.040),(.488,.084,.038,.040),(.495,.084,.032,.034)],[tint(mark,.7),mark,tint(mark,1.25)]))
    t=np.linspace(-1.9,1.9,9);o.append(rod(r,[p(.560+.045*np.cos(q),.085,.052*np.sin(q)) for q in t],[.007]*9,tip,b,5,crease=80))
    u=np.linspace(-1,1,17);arc=along(rod(r,[p(.503-.095*abs(x)**2.0-.012*(abs(x)>.97),.090,.402*x) for x in u],.030-.019*np.abs(u)**1.4,metal,b,8,crease=80,sy=.7),p(0,.05),p(0,.13),[tint(metal,.7),metal,tint(metal,1.35)])
    k=np.abs((arc.v-p(0,0))@unit(p(0,0,1)-p(0,0)))/.402;c=ramp([tint(metal,.85),metal,tint(metal,1.1),tip],np.clip(k,0,1));arc.cc=np.clip(.55*arc.cc+.5*c[arc.f],0,1);arc.fc=arc.cc.mean(1)
    for y in(-1,1): o.append(rod(r,[p(.462,.066,y*.030),p(.512,.112,y*.030)],[.010,.010],0xC9B48A,b,6,crease=80));o.append(rod(r,[p(.512,.066,y*.030),p(.462,.112,y*.030)],[.010,.010],0xB39C70,b,6,crease=80))
    if bolt: o.append(rod(r,[p(.1,.135),p(.46,.135)],[.008,.008],0xB08A5A,b,6,crease=80));o.append(rod(r,[p(.455,.135),p(.475,.135),p(.505,.135),p(.585,.135)],[.008,.022,.018,.001],tip,b,4,crease=12));o+=[loft(r,[np.array([p(a,.135+h*q-.002,w*q),p(a,.135+h*q+.002,w*q),p(a+.05,.135+h*q+.002,w*q),p(a+.05,.135+h*q-.002,w*q)]) for q in(.3,1.)],mark,b,crease=10) for a in(.11,) for h,w in((.030,0),(-.012,.028),(-.012,-.028))]
    return o,arc,rod(r,[p(.408,.095,-.392),p(.1,.125,0),p(.408,.095,.392)],[.005]*3,cord,b,4)
def knife(r,P,b,L=.40,steel=0x8894A6,edge=0xDCE5EF,gold=0xD9A441,grip=0x3A2620,curve=.16,back=0x55606F):
    """кривой нож: одна кромка, дол, изгиб к острию, витая рукоять, шарик на конце"""
    from arms import steel as forge
    n=8;S=[];X=unit(P(0,1)-P(0));Z=unit(P(1)-P(0))
    for i in range(n): u=i/(n-1);w=(.030+.020*np.sin(min(1,u*1.2)*np.pi*.8))*(1-u**5);a=u*.95*curve*4.2;S.append((P(.062+L*u,curve*u*u),unit(X*np.cos(a)-Z*np.sin(a)),-w*.72,w,.012*(1-.75*u) if i<n-1 else .0006,w*.14,w*.50,w*.22 if 0<i<n-2 else w*.03,-w*.12,.004*(1-u) if 0<i<n-2 else 0))
    o=[forge(r,S,b,edge,steel,tint(steel,.70),back=back)]
    for i in range(5): u=-.092+.028*i;o.append(rod(r,[P(u),P(u+.008),P(u+.020),P(u+.028)],[.014,.0175,.0175,.014],(grip,tint(grip,1.6))[i%2],b,7,crease=60))
    o.append(along(rod(r,[P(.050,-.050),P(.046,-.030),P(.056,0),P(.046,.034),P(.062,.060)],[.006,.011,.016,.011,.005],gold,b,7,crease=80),P(.05,0,-.016),P(.05,0,.016),[tint(gold,.7),tint(gold,1.25)]));o.append(rod(r,[P(-.124),P(-.114),P(-.102),P(-.090)],[.006,.018,.019,.010],gold,b,8,crease=80));return o
def sickle(r,P,b,L=.56,steel=0x4A4450,edge=0xFF7A22,gold=0xB9823A,grip=0x3A2620,em=.9,n=13,pts=((.07,.0),(.20,.055),(.34,.060),(.46,-.010),(.52,-.130),(.50,-.225)),ws=(.044,.066,.078,.066,.042,.002)):
    """серп: лезвие идёт по дуге, острая внутренняя кромка раскалена"""
    from arms import steel as forge;from scipy.interpolate import CubicSpline as C_
    t=np.linspace(0,1,len(pts));u=np.linspace(0,1,n);c=C_(t,np.array(pts)*L/.52)(u);w=np.maximum(.0015,np.interp(u,t,ws))*L/.52;X=unit(P(0,1)-P(0));Z=unit(P(1)-P(0));d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];S=[]
    for i in range(n): k=Z*d[i,1]-X*d[i,0];h=.013*(1-.75*u[i]) if i<n-1 else .0006;S.append((P(*c[i]),k,-w[i]*.5,w[i]*.5,h,w[i]*.14,w[i]*.30,w[i]*.12 if 0<i<n-2 else w[i]*.03,-w[i]*.12,h*.3 if 0<i<n-2 else 0))
    o=[forge(r,S,b,edge,steel,tint(steel,.6),(em,0,0),back=tint(steel,1.5))]
    for i in range(6): a=-.115+.026*i;o.append(rod(r,[P(a),P(a+.007),P(a+.019),P(a+.026)],[.0135,.0175,.0175,.0135],(grip,tint(grip,1.6))[i%2],b,7,crease=60))
    o.append(rod(r,[P(.045),P(.052),P(.072),P(.082)],[.020,.031,.031,.022],gold,b,9,crease=45));o.append(rod(r,[P(-.143),P(-.135),P(-.122),P(-.112)],[.005,.018,.020,.010],gold,b,8,crease=80));return o
def mace(r,P,b,a0,a1,low,q=.021,metal=0x6E6A72,trim=0xE2B65C,wood=0x3A2C26,fl=6,R0=.105):
    """булава: перья вокруг тулова, навершие шипом"""
    o=haft(r,P,b,low,a0+.02,q,[tint(wood,.7),wood,tint(wood,1.3)],metal=trim,wrap=(-.10,.12,0x2A201C,0x54443A));c=(a0+a1)/2;h=(a1-a0)/2
    o.append(along(rod(r,[P(a0-.02),P(a0),P(a0+h*.4),P(a1-h*.4),P(a1),P(a1+.015)],[.026,.044,.052,.052,.044,.026],metal,b,12,crease=50),P(c,0,-.05),P(c,0,.05),[tint(metal,.6),metal,tint(metal,1.3)]));o.append(thorn(r,P(a1),P(1)-P(0),.10,.030,[trim,tint(trim,1.35)],b))
    for i in range(fl):
        t=i*2*np.pi/fl;prof=[(-1.,.040),(-.78,.075),(-.30,R0),(.30,R0),(.78,.075),(1.,.040),(.5,.030),(-.5,.030)];v=[];f=[];cs,sn=np.cos(t),np.sin(t);m_=len(prof)
        for k in(-1,1): v+=[P(c+h*a,cs*x-sn*k*th,sn*x+cs*k*th) for (a,x),th in zip(prof,(.010,.007,.003,.003,.007,.010,.014,.014))]
        tri=[(0,1,7),(1,2,7),(2,3,7),(3,6,7),(3,4,6),(4,5,6)];f=[list(x) for x in tri]+[[a+m_ for a in x[::-1]] for x in tri]
        for a in range(m_): e=(a+1)%m_;f+=[[a,a+m_,e+m_],[a,e+m_,e]]
        m=solid(r,np.array(v),f,metal,b,0,20);x=np.linalg.norm((m.v-P(c))-np.outer((m.v-P(c))@unit(P(1)-P(0)),unit(P(1)-P(0))),axis=1)/R0;o.append(grade(m,(x-.3)/.7,[tint(metal,.7),metal,tint(metal,1.55)]))
    return o
