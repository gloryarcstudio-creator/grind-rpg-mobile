"""Грибы: мухоморы, опята пучком и светящиеся грибы погоста. Шляпка гладкая, край волной, снизу пластинки, на ножке юбочка.
fungi.py [имена]; потом lean.py env/ИМЯ и press.py env/ИМЯ (op.sh с PYB=fungi.py)."""
from flora import *
from sculpt import sheet,ramp
def axes(d):
    """оси шляпки: вверх по ножке и две поперёк"""
    d=unit(d);x=unit(np.cross(d,V(.2,.1,1)));return x,d,np.cross(x,d)
def turned(t,ax,rings,n,wave,ph):
    """кольца вокруг наклонной оси: (радиус, высота, размах волны края)"""
    x,y,z=ax;w=np.arange(n)*2*np.pi/n;G=[]
    for r,h,q in rings: e=r*(1+wave*q*(.65*np.sin(3*w+ph)+.35*np.sin(5*w+ph*2.3)));u=h+r*wave*q*.9*np.sin(2*w+ph*1.7);G.append(t+np.outer(np.cos(w)*e,x)+np.outer(np.sin(w)*e,z)+np.outer(u,y))
    return G
def skin(G,C,em=0.,crease=80,out=None):
    """поверхность вращения: сама проверяет, что смотрит наружу"""
    m=sheet(RG,G,C,B,em,crease=crease);c=np.mean(G[0],0) if out is None else out;k=len(m.nn)//2
    return m if np.einsum('ij,ij->i',m.nn[:,0],m.v[m.f[:,0]]-c).sum()>0 else sheet(RG,G,C,B,em,flip=True,crease=crease)
def stalk(p,t,bend,rs,cols,n=7,em=0.):
    """ножка: гнутая, снизу клубенёк. rs — радиусы снизу вверх"""
    K=len(rs);u=np.linspace(0,1,K);m=(p+t)/2+bend;P=[p*(1-a)**2+2*m*a*(1-a)+t*a*a for a in u];G=[]
    for i,q in enumerate(P):
        d=unit(P[min(i+1,K-1)]-P[max(i-1,0)]);x=unit(np.cross(d,V(.2,.1,1)));z=np.cross(x,d);w=np.arange(n)*2*np.pi/n;G.append(q+(np.outer(np.cos(w),x)+np.outer(np.sin(w),z))*rs[i])
    C=np.repeat(ramp(u,cols)[:,None],n,1);return skin(G,C,em,out=p),unit(P[-1]-P[-2])
def cap(t,d,r,prof,cols,n,ph,wave=.05,fold=.10,em=0.):
    """шляпка по рисунку (доля радиуса, высота в радиусах, волна); у края светлее и темнее через одну складку"""
    ax=axes(d);G=turned(t,ax,[(r*a,r*h,q) for a,h,q in prof],n,wave,ph);K=len(prof);C=np.repeat(ramp(np.linspace(0,1,K),cols)[:,None],n,1)
    for i,(a,h,q) in enumerate(prof): C[i]*=1+fold*q*np.where(np.arange(n)%2,1,-1)[:,None]
    return skin(G,np.clip(C,0,1),em),G,ax
def gills(t,ax,r,hem,cols,n,ph,wave=.05,em=0.,neck=.24,up=.10):
    """испод: пластинки от ножки к краю, тёмная щель через одну"""
    G=turned(t,ax,[(r*neck,r*up,0),(r*hem[0]*.985,r*(hem[1]+.015),hem[2])],n,wave,ph);C=np.array([[hexc(cols[j%2])*(.72 if i==0 else 1) for j in range(n)] for i in range(2)])
    m=sheet(RG,G,C,B,em);return m if (m.nn[:,0]@ax[1]).sum()<0 else sheet(RG,G,C,B,em,flip=True)
def wart(at,nn,z,rng,lo=0xDCC8A4,hi=0xFFFBF0,n=7,em=0.):
    """хлопок на шляпке: неровная выпуклая лепёшка"""
    x=unit(np.cross(nn,V(.3,.2,1)));y=np.cross(nn,x);w=np.arange(n)*2*np.pi/n+rng.uniform(0,1);e=1+rng.uniform(-.20,.20,n);R_=[at+(np.outer(np.cos(w)*e,x)+np.outer(np.sin(w)*e,y))*z*k+nn*z*h for k,h in((1.06,-.12),(.94,.20),(.50,.42))]+[np.repeat((at+nn*z*.48)[None],n,0)]
    return skin(R_,np.repeat(ramp(np.linspace(0,1,4),(lo,hi,hi,hi))[:,None],n,1),em,out=at-nn*z)
def spot(G,prof,u,a,n):
    """точка и нормаль на шляпке: u по рисунку от края к макушке, a угол в оборотах"""
    K=len(G);i=min(int(u*(K-1)),K-2);f=u*(K-1)-i;j=a*n;j0=int(j)%n;g=j-int(j);P=lambda i,j:G[i][j%n]
    A=P(i,j0)*(1-g)+P(i,j0+1)*g;D=P(i+1,j0)*(1-g)+P(i+1,j0+1)*g;p=A*(1-f)+D*f;N=np.cross(P(i,j0+1)-P(i,j0),D-A) if np.linalg.norm(D-A)>1e-6 else UP;N=unit(N);return p,N
DOME=((.95,-.13,1.),(1.05,-.07,1.),(1.04,.08,.8),(.93,.30,.45),(.74,.50,.2),(.48,.645,0),(.22,.71,0),(0,.725,0))
def toadstool(ms,rng,p,h,r,lean,n,warts,red=(0xA81C14,0xC8281A,0xE23A22,0xEE4A28,0xF4582E,0xF8683A,0xFA7440,0xFA7440),open_=1.):
    """мухомор: p где растёт, h высота ножки, r радиус шляпки. open_ меньше единицы — молодой, шляпка шаром"""
    p=np.array(p,float);t=p+V(lean[0],h,lean[1]);ph=rng.uniform(0,6);st,d=stalk(p+V(0,-.01,0),t,V(-lean[0]*.3,0,-lean[1]*.3),[r*.34,r*.36,r*.22,r*.185,r*.18],(0xB89E78,0xE8D8B4,0xFFF4DC,0xFFF8E8,0xE8D2AC),8);ms.append(st)
    P=[(a*(open_ if h_<.3 else 1),h_/max(open_,.5)**.6,q*open_) for a,h_,q in DOME];c,G,ax=cap(t,d,r,P,red,n,ph);ms.append(c);ms.append(gills(t,ax,r,P[0],(0xF6E4BE,0xB8946A),n,ph))
    if open_>.8:        # юбочка на ножке, край рваный
        q=p+(t-p)*.66;m=10;G2=turned(q,ax,[(r*.19,r*.10,0),(r*.33,-r*.02,.6),(r*.44,-r*.17,1.6)],m,.10,ph);C=np.array([[hexc(v)*(1 if j%2 else .90) for j in range(m)] for v in(0xFFF6E0,0xFFF2D6,0xE4CFA4)]);a=skin(G2,C,out=q-d*r*.2);ms.append(a)
    for k in range(warts):
        u=(.93,.66,.70,.62,.68,.64,.40,.34,.42,.36,.44)[k%11];a=(0,.05,.26,.44,.64,.85,.14,.35,.55,.74,.95)[k%11]+ph;pt,N=spot(G,P,u,a%1,n);N=N if N@(pt-t)>0 else -N;ms.append(wart(pt-N*r*.01,N,r*(.17 if k==0 else .145 if k<6 else .105)*rng.uniform(.8,1.15),rng,n=7 if r>.13 else 6))
def mushrooms(i=0):
    """0 мухоморы, 1 опята пучком"""
    s=S();rng=np.random.default_rng(9530+i);ms=[]
    if i==0:
        toadstool(ms,rng,(-.02,0,-.05),.235,.185,(.03,.01),18,11);toadstool(ms,rng,(.235,0,.09),.145,.120,(.035,.02),14,8);toadstool(ms,rng,(-.17,0,.16),.085,.078,(-.02,.02),10,6,open_=.78);toadstool(ms,rng,(.10,0,.22),.040,.046,(.005,.01),8,3,open_=.72)
        s.mesh(ms,.45,sway=lambda v:1-KEEP,dist=.30);base(s,V(-.06,0,-.04),6,.20,.20,G,rng,.5);base(s,V(.17,0,.16),4,.13,.22,G,rng,.4)
    else:
        P=((.94,-.16,1.),(1.05,-.10,1.),(1.0,.08,.6),(.80,.30,.25),(.46,.47,0),(0,.53,0));H=((0,0,.27,.120),(.13,.05,.20,.105),(-.12,.07,.22,.108),(.03,.16,.15,.092),(-.03,-.14,.235,.100),(.16,-.10,.13,.080),(-.17,-.07,.12,.076),(.17,.19,.07,.058))
        for k,(x,z,h,r) in enumerate(H):
            ph=rng.uniform(0,6);n=12 if k<5 else 10;t=V(x*1.35,h,z*1.35);st,d=stalk(V(x*.55,-.01,z*.55),t,V(-x*.25,0,-z*.25),[r*.34,r*.24,r*.21,r*.20],(0x7A4E28,0xC08A4C,0xF2DCA8,0xF8E8C0),6);ms.append(st)
            base_=((0xFFE0A0,0xFFD27E,0xF0AC50,0xD98634,0xA85C22,0x8A4518),(0xFFE8B0,0xFFDC90,0xF6B85C,0xE0923C,0xB4682A,0x94501E))[k%2];c,G_,ax=cap(t,d+V(x,0,z)*.3+V(0,.25,0),r,P,base_,n,ph,.06,.07);ms+=[c,gills(t,ax,r,P[0],(0xFFEFC8,0xC89C60),n,ph,.06)]
            for j in range(5 if k<5 else 3): pt,N=spot(G_,P,(.58,.66,.60,.64,.56)[j],(j*.2+ph)%1,n);N=N if N@(pt-t)>0 else -N;ms.append(wart(pt-N*r*.01,N,r*.085,rng,0x8A4A1C,0xA8642C,5))        # чешуйки к середине темнее
        s.mesh(ms,.50,sway=lambda v:1-KEEP,dist=.28);base(s,V(.06,0,-.10),5,.17,.20,G,rng,.4)
    return s.save('mushrooms'+('' if i==0 else str(i)))
def boletes(ms,rng,L,cols=((0xE8CFA0,0xF6E6C4,0xFFF4DC,0xFFF8EA,0xF8E8CC,0xEED8B4),(0xC88A50,0xB87038,0xA65C2A,0x9A5024,0x8E481E,0x86421C))):
    """боровички на бревне: (x, y, z, высота ножки, радиус). Через один светлые и бурые"""
    P=((.94,-.16,1.),(1.05,-.10,1.),(1.0,.08,.6),(.80,.32,.25),(.46,.50,0),(0,.56,0))
    for k,(x,y,z,h,r_) in enumerate(L):
        p=V(x,y,z);l=V(rng.uniform(-.02,.02),h,rng.uniform(-.02,.02));st,d=stalk(p,p+l,V(0,0,0),[r_*.48,r_*.44,r_*.32,r_*.30],(0xC8A878,0xF0DCB4,0xFFF2D8,0xF0DCB8),7);ph=rng.uniform(0,6);n=12 if r_>.05 else 9
        c,G_,ax=cap(p+l,d+V(rng.uniform(-.15,.15),0,rng.uniform(-.15,.15)),r_,P,cols[k%2],n,ph,.05,.05);ms+=[st,c,gills(p+l,ax,r_,P[0],(0xFFEFC8,0xC8A068),n,ph,.05)]
def glowshroom():
    """светящиеся грибы: колокол с отогнутым светлым краем, снизу горят пластинки, по шляпке огоньки"""
    s=S();rng=np.random.default_rng(9560);ms=[];P=((.90,-.34,1.),(1.10,-.24,1.),(1.02,-.06,.8),(.84,.22,.4),(.66,.50,.15),(.42,.74,0),(.18,.86,0),(0,.885,0))
    for k,(a,q,h,r) in enumerate(((0,0,.40,.165),(1.1,.20,.27,.120),(2.9,.19,.31,.130),(4.4,.21,.20,.100),(5.5,.17,.13,.072),(2.0,.25,.10,.058))):
        o=V(np.cos(a),0,np.sin(a));ph=rng.uniform(0,6);n=(16,12,14,12,10,8)[k];t=o*(q+h*.28)+V(0,h,0);st,d=stalk(o*q*.6+V(0,-.01,0),t,-o*h*.16,[r*.30,r*.20,r*.15,r*.14,r*.15],(0x1E6A62,0x58C8A8,0xA8F4D4,0xC8FFE8,0x8CF0CC),6,(.10,.16,.25,.45,.6));ms.append(st)
        top=((0xB8FFE4,0x8CFCDC,0x36D8B4,0x1AA89A,0x147E86,0x145E78,0x184C6E,0x1A466A),(0xC8FFE0,0xA0FCD0,0x4CDCA4,0x22AC90,0x187F80,0x165E72,0x184C68,0x1A4664))[k%2];c,G_,ax=cap(t,d,r,P,top,n,ph,.06,.06,(.75,.62,.36,.20,.13,.10,.10,.10));ms+=[c,gills(t,ax,r,P[0],(0xD8FFE8,0x3CC8A4),n,ph,.06,.7)]
        for j in range((9,6,7,5,3,2)[k]):
            u=(.44,.62,.50,.66,.46,.60,.80,.42,.64)[j];pt,N=spot(G_,P,u,(j*.382+ph)%1,n);N=N if N@(pt-t)>0 else -N;ms.append(wart(pt-N*r*.01,N,r*(.115,.085,.10,.07)[j%4],rng,0x9CF8E0,0xF4FFF4,6,.8))
    s.mesh(ms,.30,dist=.25,sway=lambda v:1-KEEP);return s.save('glowshroom')
if __name__=='__main__':
    import sys
    A=sys.argv[1:] or ['mushrooms','mushrooms1','glowshroom']
    for a in A: print(a,mushrooms(0) if a=='mushrooms' else mushrooms(1) if a=='mushrooms1' else glowshroom())
