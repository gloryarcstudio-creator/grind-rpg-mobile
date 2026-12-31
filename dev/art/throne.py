"""Королевская сокровищница над окном VIP: балдахин с короной и колонны спереди, трон, арка и сундучная стена сзади, две горы золота.
Это не предметы мира, а картинки интерфейса: OUT=ПАПКА throne.py лепит env/thronetop, env/throneback, env/hoardpile0, env/hoardpile1,
throne.sh снимает их вместе с золотыми зверями и складывает в Resources/Icons. Масштаб и кадр те же, что у прилавка (stall.py)."""
from stall import *
VIO=(0x2C1450,0x5A2C9A,0x8450D0);MARB=(0x9A86B4,0xD8C8E4,0xFFF6FF);DEEP=0x1E1238
G3=(0x7A4C18,0xE0A038,0xFFE8A0)
RUBY,SAPH,EMER,AQUA=0xE8304A,0x3A78F0,0x34C46A,0x3FD8D0
def stone(c,r,col,seed=1):
    """огранённый камень в оправе, лицом к зрителю"""
    a=np.arange(8)*np.pi/4+np.pi/8;m=facet(np.c_[np.cos(a)*r,np.sin(a)*r],.35*r,.55*r,(col,col,0xFFFFFF),.10,.58,np.random.default_rng(seed),False);m.v=m.v+V(*c);return m
def board(P,z,d,col,em=METAL,bev=.018,face=None):
    """доска по контуру P (x,y) с фаской, лицо на z+d"""
    P=np.array(P,float);P=P[::-1] if (P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum()<0 else P;n=len(P);e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None]+1e-9;N=np.c_[e[:,1],-e[:,0]];q=N+np.roll(N,1,0);q/=np.linalg.norm(q,axis=1)[:,None]+1e-9
    R=[np.c_[P,np.full(n,z)],np.c_[P,np.full(n,z+d-bev)],np.c_[P-q*bev,np.full(n,z+d)]]
    v=np.vstack(R);f=[];c=[]
    for r in range(2):
        for i in range(n): a,b=r*n+i,r*n+(i+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]];c+=[(G3[0],G3[2])[r] if face is None else (col,col)[r]]*2
    V2,F2=ear(P-q*bev);o=len(v);v=np.vstack([v,np.c_[V2,np.full(len(V2),z+d)]]);
    for t in F2: f.append([o+t[0],o+t[1],o+t[2]]);c.append(col)
    m=solid(RG,v,np.array(f),0xFFFFFF,B,em,24);cc=np.array([hexc(x) for x in c]);m.cc=np.repeat(cc[:,None],3,1);return m
def ear(P):
    """уши: разбить многоугольник (против часовой) на треугольники"""
    P=np.asarray(P);I=list(range(len(P)));F=[];x=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);k=0
    while len(I)>3 and k<9999:
        k+=1
        for j in range(len(I)):
            a,b,c=I[j-1],I[j],I[(j+1)%len(I)];A,B_,C_=P[a],P[b],P[c]
            if x(A,B_,C_)<=1e-12: continue
            if any(x(A,B_,P[q])>=-1e-12 and x(B_,C_,P[q])>=-1e-12 and x(C_,A,P[q])>=-1e-12 for q in I if q not in(a,b,c)): continue
            F.append((a,b,c));I.pop(j);break
        else: break
    F.append(tuple(I[:3]));return P,F
def gold(P,W,rng,n=8,fine=4,flat=1.): return path(P,W if np.ndim(W) else [W]*len(P),((0,G3[1]),(.5,G3[2]),(1,G3[1])),rng,n,flat,em=METAL,j=.06,fine=fine)
def ball(c,r,cols=None,em=METAL,n=12): a=np.linspace(-np.pi/2,np.pi/2,7);return lathe([(max(.002,np.cos(q)*r),np.sin(q)*r) for q in a],cols or [G3[0],G3[0],G3[1],G3[1],G3[2],G3[2],G3[2]],n,em,60,c)
def crown(c,k=1.,velvet=VIO[1]):
    """корона: обруч с камнями, пять зубцов с шариками, бархат внутри"""
    o=[lathe([(.215*k,0),(.235*k,.012*k),(.235*k,.028*k),(.222*k,.036*k),(.222*k,.085*k),(.236*k,.094*k),(.236*k,.108*k),(.218*k,.114*k)],[G3[0],G3[1],G3[2],G3[1],G3[1],G3[2],G3[2],G3[0]],28,METAL,30,c,False,.62),lathe([(.205*k,.05*k),(.20*k,.16*k),(.13*k,.24*k),(.01*k,.262*k)],[VIO[0],velvet,velvet,VIO[2]],20,0,60,c,True,.62)]
    for i in range(8):
        a=np.pi/2+(i-4)*np.pi/4;h=(.27 if i%2==0 else .19)*k;w=.385
        q=[V(np.cos(a+s*w*(1-t))*.222*k*(1+.16*t),.10*k+h*t,np.sin(a+s*w*(1-t))*.222*k*.62*(1+.16*t)) for s,t in((-1,0),(1,0),(0,1))];q2=[p-V(np.cos(a),0,np.sin(a)*.62)*.018*k for p in q]
        v=np.array(q+q2+[(q[0]+q[1])/2+V(np.cos(a),0,np.sin(a))*.012*k]);f=np.array([[0,6,2],[6,1,2],[4,3,5],[3,0,2],[3,2,5],[1,4,5],[1,5,2],[0,3,4],[0,4,1]]);t=v[f];g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);d=V(np.cos(a),0,np.sin(a));ck=v.mean(0);fl=((t.mean(1)-ck)*g).sum(1)<0;f[fl]=f[fl][:,::-1]
        v=v+V(*c);m=solid(RG,v,f,0xFFFFFF,B,METAL,16);m.cc=np.repeat(np.array([hexc(G3[2] if x<2 else G3[1]) for x in range(len(f))])[:,None],3,1);o.append(m);p=q[2]+V(*c);o.append(ball(p+V(0,.018*k,0),.032*k if i%2==0 else .024*k))
        if np.sin(a)>.1: o.append(stone(V(*c)+V(np.cos(a)*.222*k,.060*k,np.sin(a)*.222*k*.62+.006),.026*k,(RUBY,SAPH,EMER)[i%3],i))
    return o
def tassel(p,k=1.,cols=G3): return lathe([(.010*k,.03*k),(.030*k,.012*k),(.026*k,-.012*k),(.016*k,-.028*k),(.036*k,-.05*k),(.044*k,-.12*k),(.034*k,-.135*k)],[cols[2],cols[2],cols[1],cols[0],0xE0A038,0xC4802A,0x8A5418],8,GLOSS,30,p)
def top():
    rng=np.random.default_rng(3500);ms=[];arch=lambda x:.12*(1-(np.asarray(x)/2.35)**2)-.24
    # карниз: резной золотой пояс с лиловой полосой, выгнут дугой
    X=np.linspace(-HX,HX,61);prof=[(1.44,.30),(1.44,.47),(1.475,.50),(1.50,.47),(1.51,.44),(1.60,.44),(1.61,.47),(1.63,.51),(1.665,.51),(1.69,.44),(1.69,.28)];cl=(G3[0],G3[1],G3[2],G3[0],VIO[1],G3[0],G3[1],G3[2],G3[1],G3[0]);G=[];C=[]
    for y,z in prof: G.append(np.c_[X,y+arch(X),np.full(61,z)])
    for i in range(10): C.append([hexc(cl[i])*(.92+.16*((j//3)%2)*(i==4)) for j in range(60)])
    gd=fold([g[::-1] for g in G],[c[::-1] for c in C],METAL,24);ms.append(gd)
    for k in range(13):
        x=(k-6)*.345
        if abs(x)>.3: ms.append(ball((x,1.555+float(arch(x)),.455),.030,None if k%2 else [RUBY,RUBY,RUBY,0xF05068,0xFF90A0,0xFFFFFF,0xFFFFFF],METAL if k%2 else GLOSS))
    # ламбрекен: семь бархатных подхватов с золотой бахромой
    n=7;w=2*HX/n;lo=[]
    for k in range(n):
        x0=-HX+k*w;q=np.linspace(0,1,17);G=[];C=[];dip=lambda v:(.08+.13*v)*np.sin(np.pi*q)**.8*v+.08*v
        for v in np.linspace(0,1,9): x=x0+q*w;y=1.452+arch(x0+w*q)-.10*v-dip(v)-0;fz=.05*np.sin(np.pi*q)*v+.026*np.cos(v*np.pi*5.)*np.sin(np.pi*q);G.append(np.c_[x,y,.40+fz])
        for i in range(8): v=(i+.5)/8;C.append([hexc(VIO[0])*(1-t)+hexc(VIO[2])*t for j in range(16) for t in[(.50+.42*np.cos(v*np.pi*5.+.6))*(.45+.55*np.sin(np.pi*(j+.5)/16))+.06]])
        ms.append(fold(G,C));e=G[-1]+V(0,0,.02);lo.append(e);ms.append(gold(e[::2],.018,rng,6,2))
        for j in range(1,16): p=e[j];ms.append(lathe([(.012,0),(.016,-.03),(.013,-.075),(.004,-.08)],[G3[2],G3[1],G3[1],G3[0]],5,GLOSS,40,p))
    for k in range(n+1): x=-HX+k*w;ms+=[tassel((np.clip(x,-HX+.03,HX-.03),1.36+float(arch(x))-.05,.50),1.3),ball((np.clip(x,-HX+.03,HX-.03),1.385+float(arch(x)),.47),.048)]
    # корона над серединой на бархатной подушке, по краям навершия
    y=1.70+float(arch(0));ms+=[lathe([(.02,-.04),(.29,-.04),(.32,-.01),(.28,.03),(.05,.04)],[G3[0],VIO[0],VIO[1],VIO[2],VIO[2]],24,0,50,(0,y-.02,.36),True,.5)]+[tassel((s*.35,y-.03,.36),.8) for s in(-1,1)]+crown((0,y-.02,.36),.86,0xC02848)
    for k in range(-14,15):      # резной гребень по карнизу: листок высокий, листок низкий
        x=k*.152
        if abs(x)<.40: continue
        h=.115 if k%2==0 else .070;ms.append(spun(lathe([(.004,h),(.022,h*.62),(.030,h*.30),(.012,-.01)],[G3[2],G3[2],G3[1],G3[0]],7,METAL,40,squash=.5),E(0,0,-x*7),(x,1.685+float(arch(x)),.44)))
    for s_ in(-1,1):
        # колонна: мрамор, золотые пояса и вьющаяся лента
        at=(s_*2.215,0,.24);ms.append(lathe([(.13,-.6),(.13,-.40),(.105,-.36),(.105,-.30),(.085,-.26),(.082,.2),(.080,.7),(.082,.88),(.10,.94),(.10,.98),(.125,1.02),(.14,1.10),(.14,1.20)],[MARB[0],MARB[1],MARB[1],MARB[0],MARB[1],MARB[2],MARB[2],MARB[1],MARB[1],MARB[0],MARB[1],MARB[2],MARB[1]],18,GLOSS,40,at))
        for r,yy,w_,h in((.108,-.33,.026,.03),(.086,-.21,.022,.02),(.084,.88,.022,.022),(.104,.96,.028,.022),(.142,1.12,.02,.03)): ms.append(hoop(r,yy,w_,h,n=20,at=at))
        t=np.linspace(0,1,34);ms.append(gold(np.c_[at[0]+np.cos(t*4*2*np.pi)*.094,-.18+1.04*t,at[2]+np.sin(t*4*2*np.pi)*.094],.016,rng,6,2,.7))
        for k in range(8): a=k*np.pi/4;ms.append(spun(lathe([(.004,.11),(.026,.07),(.030,.03),(.014,-.02)],[G3[2],G3[2],G3[1],G3[0]],6,METAL,40),E(np.sin(a)*22,0,-np.cos(a)*22),(at[0]+np.cos(a)*.115,1.02,at[2]+np.sin(a)*.115)))
        e=(s_*(HX-.075),1.69+float(arch(HX)),.40);ms.append(lathe([(.05,-.03),(.085,-.01),(.050,.02),(.094,.09),(.096,.12),(.062,.18),(.026,.21),(.036,.235),(.004,.30)],[G3[0],G3[1],G3[0],G3[1],G3[2],G3[1],G3[0],G3[2],G3[2]],14,METAL,40,e))
        # подвязанный бархат
        q=np.linspace(0,1,17);Y=(1.20,1.0,.80,.62,.50,.42,.30,.05,-.55);W=(.50,.45,.34,.21,.12,.12,.19,.26,.30);G=[]
        for y_,w_ in zip(Y,W): G.append(np.c_[s_*2.13-s_*q*w_,np.full(17,y_),.16+.040*np.cos(q*np.pi*8)*(w_/.5+.35)])
        G=[g[::-1] if s_>0 else g for g in G];C=[[hexc(VIO[0])*(1-t)+hexc(VIO[2])*t for j in range(16) for t in[.08+.80*(np.cos((j+.5)/16*np.pi*8)*.5+.5)]][::-1 if s_>0 else 1] for i in range(8)]
        ms.append(fold(G,C));ms.append(gold([g[0 if s_>0 else -1]+V(0,0,.03) for g in G],.020,rng,6,3));ms.append(spun(lathe([(.075,-.026),(.092,0),(.075,.026)],[G3[0],G3[2],G3[0]],14,METAL,30,cap=False,squash=.75),E(0,0,s_*14),(s_*2.05,.455,.17)));ms.append(tassel((s_*2.00,.41,.26),1.3))
    s=S();s.mesh(ms,.5,dist=.3);return s.save('thronetop')
def seat(rng):
    """трон: лиловая стёганая спинка в золотой раме, подлокотники с шарами, подушка"""
    o=[];z=-.52;W=lambda y:.33+.07*np.clip(y/1.1,0,1);H=1.02
    n_=49;q=np.linspace(-1,1,n_);G=[];C=[];ys=np.linspace(-.05,1,53)
    for t in ys:
        y=t*H;w=W(y)*(1. if t<.80 else np.sqrt(max(0.0009,1-((t-.80)/.22)**2)));tuft=np.minimum(1,np.hypot(((q*w/.15+(np.floor((y+.09)/.18)%2)*.5+50)%1-.5)*.15,((y+.09)/.18%1-.5)*.18)/.070)**.6;G.append(np.c_[q*w,np.full(n_,y),z+.045+.050*np.sqrt(np.clip(1-q**2,0,1))-.030*(1-tuft)])
        C.append([hexc(0x3E1876)*(1-k)+hexc(0x8E54D8)*k for j in range(n_-1) for k in[.10+.80*(tuft[j]+tuft[j+1])/2*(.5+.5*np.sqrt(1-min(1,abs(q[j]))**2))]])
    o.append(fold([g[::-1] for g in G],[c[::-1] for c in C[:-1]]))
    for r in range(6):
        for m_ in range(-3,3):
            x=(.5-.5*(r%2)+m_)*.15;y=r*.18
            if abs(x)<W(y)*(.86 if y<.8 else .6): o.append(ball((x,y,z+.040+.050*np.sqrt(max(0,1-(x/W(y))**2))-.020),.014))
    fr=[(-.36,-.10)]+[(-W(y)-.03,y) for y in(.2,.5,.80*H)]+[(np.cos(a)*(W(H)+.035),.80*H+np.sin(a)*.27) for a in np.linspace(np.pi*.86,np.pi*.14,7)]+[(W(y)+.03,y) for y in(.80*H,.5,.2)]+[(.36,-.10)];o.append(gold([(x,y,z+.05) for x,y in fr],.050,rng,10,4))
    o.append(gold([(x*.86,y*.97+.01,z+.085) for x,y in fr],.014,rng,6,3))
    for s in(-1,1):
        o+=[lathe([(.052,-.02),(.066,.0),(.046,.03),(.074,.09),(.074,.12),(.046,.17),(.018,.20),(.028,.225),(.003,.28)],[G3[0],G3[1],G3[0],G3[1],G3[2],G3[1],G3[0],G3[2],G3[2]],14,METAL,40,(s*.425,.80,z+.05)),stone((s*.405,.60,z+.105),.034,SAPH,3),stone((s*.385,.30,z+.105),.030,EMER,4)]
        o.append(gold([(s*.40,.36,z+.06),(s*.47,.37,z+.25),(s*.50,.345,z+.50),(s*.50,.30,z+.60)],[.040,.046,.050,.046],rng,10));o.append(ball((s*.50,.285,z+.63),.072));o.append(lathe([(.05,-.55),(.066,-.50),(.040,-.42),(.052,-.10),(.036,.10),(.056,.20),(.040,.25)],[G3[0],G3[2],G3[1],G3[1],G3[0],G3[2],G3[1]],12,METAL,40,(s*.49,.02,z+.56)))
        G=[[(s*.44,y,z+.1+.12*k) for k in range(5)] for y in(.33,-.10)];o.append(fold(G if s<0 else [g[::-1] for g in G],[[hexc(0x3A1A6A)]*4]))
    y=H*.80+.27;o+=[stone((0,y-.005,z+.115),.070,RUBY,7)]+[spun(lathe([(.004,.20),(.034,.12),(.040,.05),(.018,-.02)],[G3[2],G3[2],G3[1],G3[0]],8,METAL,40,squash=.6),E(0,0,-k*27),(k*.105,y+.03-abs(k)*.022,z+.05)) for k in(-2,-1,0,1,2)]
    # сиденье: подушка и золотой фартук
    q=np.linspace(-1,1,15);G=[];C=[]
    for i,(zz,yy) in enumerate(((.08,.10),(.18,.135),(.32,.15),(.46,.14),(.54,.10),(.555,.05),(.54,.0))): G.append(np.c_[q*.43,yy-.05*np.abs(q)**4,np.full(15,z+zz)]);C.append([hexc(0x5A2A9C)*(.75+.35*(i>1)*(i<5)+.1*np.cos(j)) for j in range(14)])
    o.append(fold(G,C[:-1]));o.append(board([(-.46,.02),(-.46,-.16),(-.30,-.20),(0,-.27),(.30,-.20),(.46,-.16),(.46,.02)],z+.50,.07,G3[1]));o.append(stone((0,-.105,z+.585),.050,AQUA,8));o+=[ball((s*.25,-.08,z+.575),.024) for s in(-1,1)]
    return o
def coins(rng,n,hill,x0,x1,z0,z1,r=.052):
    """монеты вповалку по холму y=hill(x,z)"""
    v=[];f=[];c=[];N=11;a=np.arange(N)*2*np.pi/N;k=0
    ring=np.r_[np.c_[np.cos(a),np.zeros(N),np.sin(a)],np.c_[np.cos(a),np.full(N,.30),np.sin(a)],np.c_[np.cos(a)*.72,np.full(N,.22),np.sin(a)*.72],[[0,.22,0]]]
    F=[]
    for t in range(2):
        for i in range(N): j=(i+1)%N;F+=[[t*N+i,(t+1)*N+j,t*N+j],[t*N+i,(t+1)*N+i,(t+1)*N+j]]
    for i in range(N): F.append([2*N+i,3*N,2*N+(i+1)%N])
    F=np.array(F);T=np.r_[np.full(2*N,.12),np.ones(2*N),np.full(N,.58)]
    for i in range(n):
        x,z=rng.uniform(x0,x1),rng.uniform(z0,z1);y=hill(x,z)
        if y<-.60: continue
        e=.03;nm=unit(V(-(hill(x+e,z)-hill(x-e,z))/(2*e),1,-(hill(x,z+e)-hill(x,z-e))/(2*e)));nm=unit(nm+rng.normal(0,.20,3)+V(0,0,.10));u=unit(np.cross(nm,V(.3,.1,1)));w=np.cross(nm,u);s=r*rng.uniform(.88,1.12);q=ring*s;v.append(V(x,y,z)+q[:,:1]*u+q[:,1:2]*nm+q[:,2:]*w*-1);f.append(F+k);k+=len(ring);g=rng.uniform(.82,1.12);silver=rng.random()<.07;lo,hi=(0x8A8FA6,0xF4F6FF) if silver else (0xB87820,0xFFDE7A);c.append(np.clip((hexc(lo)*(1-T)[:,None]+hexc(hi)*T[:,None])*g,0,1))
    v=np.vstack(v);f=np.vstack(f);t=v[f];g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);m=solid(RG,v,f,0xFFFFFF,B,METAL,34);cc=np.vstack(c);m.cc=np.repeat(cc[:,None],3,1);return m
def under(hill,x0,x1,z0,z1,n=22): X=np.linspace(x0,x1,n);Z=np.linspace(z0,z1,n);G=[np.c_[X,[hill(x,z)-.03 for x in X],np.full(n,z)] for z in Z];return fold(G,[[hexc(0xC48A2A)*(.8+.3*((i*7+j*5)%4)/3) for j in range(n-1)] for i in range(n-1)],METAL)
def gems(rng,n,hill,x0,x1,z0,z1,r=.06):
    o=[]
    for i in range(n):
        x,z=rng.uniform(x0,x1),rng.uniform(z0,z1);y=hill(x,z)+.02
        if y<-.5: continue
        c=(RUBY,SAPH,EMER,AQUA,0xB45CF0)[i%5];k=r*rng.uniform(.75,1.25);m=lathe([(k*.05,-k*.8),(k,-k*.05),(k*1.02,k*.08),(k*.62,k*.46),(k*.02,k*.47)],[c,c,mixed_(c,1.35),mixed_(c,1.7),0xFFFFFF],8,.16,3);o.append(spun(m,E(rng.uniform(20,75),rng.uniform(0,360),rng.uniform(-35,35)),(x,y,z)))
    return o
def goblet(p,k=1.,tilt=0.):
    body=lathe([(.09*k,0),(.09*k,.015*k),(.03*k,.04*k),(.018*k,.09*k),(.034*k,.11*k),(.020*k,.13*k),(.07*k,.18*k),(.098*k,.26*k),(.10*k,.31*k),(.085*k,.31*k),(.06*k,.20*k)],[G3[0],G3[2],G3[1],G3[1],G3[2],G3[0],G3[1],G3[1],G3[2],G3[0],0x4A2A10],16,METAL,40,cap=True)
    gems=[ball((.092*k*np.cos(a),.250*k,.092*k*np.sin(a)),.025*k,[c]*7,GLOSS,8) for a,c in zip(np.arange(6)*np.pi/3+.5,(0xE02848,0x2890E8,0x28C070)*2)]
    return spun(M.join([body]+gems),E(0,0,tilt),p)
def lower(m): m.v=m.v*V(.90,.86,.90)+V(0,-.16,0);return m
def back():
    rng=np.random.default_rng(3501);ms=[];z=-.95
    # арка за троном: золотой обод с камнями и пилястры
    a=np.linspace(-.16,np.pi+.16,29);R=.92;ms.append(gold(np.c_[np.cos(a)*R*1.06,.10+np.sin(a)*R*.86,np.full(29,z+.10)][::2],.055,rng,10,3));ms.append(gold(np.c_[np.cos(a)*R*.95,.10+np.sin(a)*R*.77,np.full(29,z+.12)][::2],.020,rng,6,3))
    for k in range(9): q=np.pi*(k+.5)/9;ms.append(stone((np.cos(q)*R*1.06,.10+np.sin(q)*R*.86,z+.165),.034,(RUBY,AQUA,SAPH)[k%3],k))
    for s in(-1,1):
        for x in(1.22,1.86): ms.append(lathe([(.10,-.7),(.10,-.3),(.075,-.26),(.070,.5),(.072,1.05),(.10,1.10),(.115,1.20),(.115,1.7)],[0x5A4A86,0x6A589A,0x5A4A86,0x6A589A,0x7E6CB0,0x6A589A,0x7E6CB0,0x5A4A86],14,0,40,(s*x,0,z+.05)));ms.append(hoop(.078,1.07,.026,.026,n=16,at=(s*x,0,z+.05)));ms.append(hoop(.076,-.24,.026,.026,n=16,at=(s*x,0,z+.05)))
        # дальние горы монет у стены, на них сундук-ларец и кубок
        hill=lambda x,zz,s=s:-.02+.36*np.exp(-((x-s*1.52)/.46)**2-((zz+.72)/.40)**2)-.35+.25*np.exp(-((x-s*1.5)/.9)**2)-.62*np.clip((zz+.50)/.45,0,1)**1.4;ms.append(under(hill,s*1.5-.95,s*1.5+.95,-.90,-.05));ms.append(coins(rng,470,hill,s*1.5-.85,s*1.5+.85,-.88,-.08));ms+=gems(rng,14,hill,s*1.5-.6,s*1.5+.6,-.7,-.15)
        ms.append(goblet((s*1.30,hill(s*1.30,-.45)-.01,-.45),1.15,s*-10))
    s=S();s.mesh(ms,.5,dist=.3);a_=s.save('throneback');ms=[lower(m) for m in seat(rng)]
    # ступени с ковром
    for r,y,h in((1.05,-.42,.10),(.80,-.31,.09)): ms.append(lathe([(r,y-h),(r+.03,y-h+.02),(r+.03,y-.03),(r,y),(.02,y)],[0x5A4A86,G3[1],G3[2],0x6A589A,0x6A589A],40,0,30,(0,0,-.35),True,.62))
    s=S();s.mesh(ms,.5,dist=.3);return a_,s.save('throneseat')
def pile(k):
    """гора золота для переднего плана: 0 с кубком и самоцветами, 1 выше, с короной на вершине"""
    rng=np.random.default_rng(3510+k);H=(.52,.66)[k];hill=lambda x,z:H*(1-(np.hypot(x/.92,z/.70))**1.35)*(1+.10*np.sin(x*7+k)+.07*np.sin(z*9))-.04;ms=[under(hill,-.92,.92,-.68,.68,26),coins(rng,760,hill,-.92,.92,-.12,.70,.064)]+gems(rng,26,hill,-.72,.72,-.05,.55,.070)
    if k==0: ms+=[goblet((-.44,hill(-.44,.12)-.04,.12),1.25,20),goblet((.40,hill(.40,.22)-.03,.22),.95,-48)];ms+=[spun(lathe([(.10,-.018),(.118,0),(.10,.018),(.082,0),(.10,-.018)],[G3[0],G3[2],G3[1],G3[0],G3[0]],20,METAL,40,cap=False),E(58,20,0),(.10,hill(.10,.40)+.04,.42))]
    else: ms+=[spun(M.join(crown((0,0,0),1.05,0xC02848)),E(10,0,-9),(.02,hill(0,.05)-.05,.02)),goblet((-.46,hill(-.46,.22)-.02,.22),1.15,30)]+[spun(lathe([(.10,-.018),(.118,0),(.10,.018),(.082,0),(.10,-.018)],[G3[0],G3[2],G3[1],G3[0],G3[0]],20,METAL,40,cap=False),E(62,-30,0),(.42,hill(.42,.28)+.03,.30))]
    s=S();s.mesh(ms,.5,dist=.3);return s.save(f'hoardpile{k}')
if __name__=='__main__': print(top(),back(),pile(0),pile(1))
