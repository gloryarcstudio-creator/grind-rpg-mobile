"""Башня боссов снаружи: кладка из камней разной ширины, изогнутых по стене, цоколь из валунов, окна в проёмах, дощатый эркер под
черепицей, плющ, знамёна с вытканной башней, кованая чаша на вершине. spire — башня, spiredoor — дверь на засове, пока жив Шатун.
Из чего какой кусок, помечает camp.Kit, поэтому башня красится тем же kit.py, что и костры: свой лист Skins/spire.jpg.
Порядок: OUT=models keep.py, OUT=models kit.py spire, OUT=models kit.py spiredoor, OUT=models press.py env/spire env/spiredoor."""
import os,sys
from village import *
from courts import skull
from props import hx
import camp as C
import hearths
from hearths import ashlar
S0=1.5*np.pi                                                   # юг: туда смотрит дверь
STN=(0x8E9196,0x7C828B,0x9C9A92,0x70767F,0x868D98,0xA39C8C,0x787A80);LOW=(0x6E7076,0x5F646C,0x7A766E,0x666A70)
BRONZE=0xB07A34;GILT=0xE0AC4A;IRN=0x3E3C48;OAK=(0x7A5236,0x8C6242,0x6A4630);TILE=(0xB4543A,0xC4664A,0xA04832,0x8E3E30,0xBE7050);MOSSY=(0x6E8A3A,0x587632)
wall=lambda y:1.84+.42*(max(0,5-y)/5)**1.6                    # радиус стены на высоте y
P3=lambda a,r,y:V(np.cos(a)*r,y,np.sin(a)*r)
def moss(v,n,c,amount,seed=5):
    """мох: ложится сверху и в щели, пятнами"""
    w=(C.sm(.10,.80,n[:,1]*.8+.55*C.wob(v,3.1,seed)+.30*C.wob(v,11,seed+1)+amount))[:,None];g=C.rgb(MOSSY[0])*(.80+.25*C.wob(v,17,seed+2))[:,None];return c*(1-w)+g*w
def brick():
    """куб, у которого каждая грань поделена на 3 на 3, точки на рёбрах общие: узкие крайние ряды скругляются"""
    u=(-1.,-.5,.5,1.);ids={};f=[]
    for a in range(3):
        for sg in(-1,1):
            def at(i,j): p=[0,0,0];p[a]=sg;p[(a+1)%3]=u[i];p[(a+2)%3]=u[j];return ids.setdefault(tuple(p),len(ids))
            for i in range(3):
                for j in range(3): q=[at(i,j),at(i+1,j),at(i+1,j+1),at(i,j+1)];q=q if sg>0 else q[::-1];f+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    return np.array(list(ids)),np.array(f)
BRICK=brick();hearths.CUBE=BRICK                           # мелкой кладке вокруг окон хватает такого же
def block(rng,a,y,w,h,r,deep,col,j=.010,chip=3,lean=0.,flat=False,mossy=-1.2,gr=.052,out=0.,full=False):
    """тёсаный камень, изогнутый по кругу: a угол, w и h полуразмеры в метрах, r — радиус лица. flat: плита лицом вверх, h вдоль радиуса, deep толщина"""
    H=np.array([w,h,deep*.5]);g=min(gr,H.min()*.62);v,f=BRICK;e=v;v=np.where(np.abs(v)>.99,np.sign(v)*H,np.where(np.abs(v)>.4,np.sign(v)*(H-g*1.15),0));c=np.clip(v,-(H-g),H-g);o=v-c;L=np.linalg.norm(o,axis=1);v=c+o*np.where(L>1e-9,np.minimum(1,g/np.maximum(L,1e-9)),1)[:,None]
    for _ in range(chip):                                      # сколы по углам лица
        n=np.array([rng.choice([-1,1])*rng.uniform(.3,1),rng.choice([-1,1])*rng.uniform(.3,1),rng.uniform(.5,1.1)]);n/=np.linalg.norm(n);x=v@n;d=x.max()-rng.uniform(.010,.055);v=v-np.outer(np.maximum(x-d,0),n)
    u=v.copy();v=v+(C.wob(v,7,int(rng.integers(1e6)))*j)[:,None]*np.array([.3,.3,1.])*(v[:,2:]>0);keep=e[f][:,:,2].min(1)>-.99          # тыльной стороны не видно
    if full: keep[:]=True
    f=f[keep];used,f=np.unique(f,return_inverse=True);f=f.reshape(-1,3);v=v[used];u=u[used];v[:,2]+=deep*.5*0
    if flat: R_=r+v[:,1];yy=y+v[:,2];an=a+v[:,0]/r
    else: R_=r-deep*.5+v[:,2]+out;yy=y+v[:,1]+v[:,0]*lean;an=a+v[:,0]/r
    p=np.c_[np.cos(an)*R_,yy,np.sin(an)*R_];m=solid(RG,p,f,0xFFFFFF,B,0,44);cc=p.mean(0) if flat or full else P3(a,r-deep,y)
    q=p[m.f];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);bad=(n*(q.mean(1)-(cc-(V(0,deep,0) if flat and not full else 0)))).sum(1)<0;m.f[bad]=m.f[bad][:,::-1]
    k=C.vnorm(m.v,m.f);m.nn=k[m.f];c=np.tile(C.rgb(col)*rng.uniform(.86,1.12),(len(p),1))*(1+.07*C.wob(u,8,int(rng.integers(1e6)))+.10*u[:,1]/h)[:,None]
    if mossy>-1.1: c=moss(m.v,k,c,mossy)
    return C.of(C.paint(m,np.clip(c,0,1)),C.STONE)
def rows(rng,y0,y1,holes,cols,r=wall,deep=.26,wd=(.46,1.0),shift=0.,mossy=-1.2,out=0.):
    """ряд кладки: камни разной ширины по дугам между проёмами. holes: (угол, полуширина в метрах)"""
    y=(y0+y1)/2;R_=r(y);H=sorted((((a-S0)%(2*np.pi)),w/R_) for a,w in holes);cuts=[]
    if H:
        for i,(a,w) in enumerate(H): b,wb=H[(i+1)%len(H)];b=b+(2*np.pi if i==len(H)-1 else 0);cuts.append((S0+a+w,S0+b-wb))
    else: cuts=[(S0+shift,S0+shift+2*np.pi)]
    o=[]
    for a0,a1 in cuts:
        L=(a1-a0)*R_
        if L<.12: continue
        w=[];
        while sum(w)<L: w.append(rng.uniform(*wd))
        if len(w)>1 and sum(w)-L>w[-1]*.6: w.pop()
        w=np.array(w)*L/sum(w);t=a0
        for x in w:
            o.append(block(rng,t+x/2/R_,y,x/2-.009,(y1-y0)/2-.009,R_,deep,cols[int(rng.integers(len(cols)))],lean=0,mossy=mossy+(.35 if rng.random()<.12 else 0),out=out+rng.choice([0,0,0,.018,.034,-.016])));t+=x/R_
    return o
def frame(a,r,y):
    """местные оси на стене: вправо, вверх, наружу"""
    N=P3(a,1,0);T=np.cross(V(0,1,0),N);return lambda p:P3(a,r,y)+T*p[0]+V(0,1,0)*p[1]+N*p[2],R.from_matrix(np.c_[T,V(0,1,0),N])
def pane(q,w,h,z,arch=True):
    """светлое стекло: снизу жарче, к верху бледнее"""
    p=[(-w,0),(w,0),(w,h)]+([(w*np.cos(t),h+w*1.05*np.sin(t)) for t in np.linspace(0,np.pi,8)[1:-1]] if arch else [])+[(-w,h)];v=np.array([q((x,y,z)) for x,y in p]+[q((0,h*.55,z))]);n=len(p);f=np.array([[i,(i+1)%n,n] for i in range(n)]);g=solid(RG,v,f,0xFFFFFF,B,0,80);d=q((0,0,1))-q((0,0,0));x=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]])
    if x@d<0: g.f=g.f[:,::-1]
    t=np.array([y/(h+w) for _,y in p]+[.5])[:,None];C.paint(g,C.rgb(0xFF9A3A)*(1-t)+C.rgb(0xFFE08A)*t);g.em[:]=.95;return C.of(g,C.PLAIN)
def window(rng,a,y,r,w=.17,h=.40,cols=STN):
    """окно в проёме: косяки, подоконник, свод из клиньев, внутри свет и решётка"""
    q,t=frame(a,r,y);o=[pane(q,w+.03,h,-.13)]
    for x in(-w*.36,w*.36): o.append(C.pipe([q((x,0,-.10)),q((x,h+w*.9,-.10))],[.011,.011],IRN,6))
    for z in(.30,.75): o.append(C.pipe([q((-w,h*z,-.10)),q((w,h*z,-.10))],[.011,.011],IRN,6))
    hue=lambda:cols[int(rng.integers(len(cols)))]
    for s in(-1,1):
        for k in range(2): o.append(ashlar(rng,q((s*(w+.085),h*(.25+.5*k),-.055)),(.088-.012*((k+(s>0))%2),h*.25-.006,.125),hue(),t,0,1))
    o.append(ashlar(rng,q((0,-.075,-.01)),(w+.23,.062,.17),STN[2],t,0,1));n=5
    for k in range(n): b=(k+.5)/n*np.pi;big=k==n//2;o.append(ashlar(rng,q((np.cos(b)*(w+.095),h+np.sin(b)*(w+.095),-.045+.02*big)),(.098+.02*big,(w+.10)*np.pi/n*.5-.004,.125),hue(),t*R.from_euler('z',np.degrees(b),degrees=True),0,1))
    return o
def tapestry(w,h,n=5):
    """полотнище: на алом поле башня с огнём, золотая кайма"""
    def f(u,v):
        o=np.zeros(u.shape+(3,));o[:]=C.rgb(0xA62C34);x=(u-.5)*w;y=v*h;o[np.abs(np.abs(x)-w*.30)<.012]=C.rgb(0x7E1E2A);e=np.minimum(w/2-np.abs(x),np.minimum(y,h-y));gold=C.rgb(0xE8BE62);dark=C.rgb(0x5E1822)
        o[e<.052]=gold;o[e<.012]=dark;o[(e>=.052)&(e<.064)]=dark;cy=h*.46;X=x/(w*.5)/1.32;Y=(y-cy)/(w*.5)/1.32          # Y вниз
        body=(np.abs(X)<.26+.05*np.clip(Y,0,1))&(Y>.02)&(Y<.62);top=(np.abs(X)<.37)&(Y>-.12)&(Y<=.04);teeth=(np.abs(X)<.37)&(Y>-.24)&(Y<=-.12)&(np.abs(((X+.37)/.148)%2-.5)<.5);foot=(np.abs(X)<.42)&(Y>=.62)&(Y<.72);door=(np.abs(X)<.10)&(Y>.36)&(Y<.63);o[(body|top|teeth|foot)&~door]=gold
        fl=(Y>-.86)&(Y<-.26);tt=np.clip((Y+.86)/.60,0,1);wd=.25*np.sin(np.pi*np.clip(tt,0,1)**1.35*.92+.12)*(tt>0);o[fl&(np.abs(X-.07*np.sin(tt*5))<wd)]=C.rgb(0xF08A2E);o[fl&(np.abs(X-.05*np.sin(tt*5))<wd*.52)&(tt>.42)]=C.rgb(0xFFE28A);return o
    return f
def dense(k,step=.035):
    """точки с породой по всей поверхности, а не только в вершинах: иначе большой камень возле знамени берёт цвет ткани"""
    rng=np.random.default_rng(4);o=[]
    for kd in sorted({m.stuff for m in k.done}):
        t=np.concatenate([m.v[m.f] for m in k.done if m.stuff==kd]);A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;n=rng.poisson(A/step**2);t=np.repeat(t,n,0);u=rng.random((len(t),2));f=u.sum(1)>1;u[f]=1-u[f];o.append((t[:,0]+(t[:,1]-t[:,0])*u[:,:1]+(t[:,2]-t[:,0])*u[:,1:],kd))
    return o
def flag(k,rng,a,y,r,w,h,out=.21):
    """знамя на древке: ткань спадает волной, низ клином"""
    q,t=frame(a,r,y);N=q((0,0,1))-q((0,0,0));T=q((1,0,0))-q((0,0,0));p=C.Pic(C.cloth(tapestry(w,h),w,h,int(a*100),pitch=.0085,worn=.22),w,h,(0,0),0);p.t=R.from_matrix(np.c_[T,N,V(0,-1,0)]);p.c=q((0,-h/2,out));nu,nv=9,15;U=np.linspace(-.5,.5,nu);Z=np.linspace(0,1,nv);ph=rng.uniform(0,6);v=[]
    for z in Z:
        for u in U: tail=(.17*(1-abs(u)*2)-.02) if z==1 else 0;yy=-(z*h+tail*(z>.9));v.append(q((u*w*(1-.05*z)+.012*np.sin(z*7+ph),yy,out+.035*np.sin(u*9+z*3+ph)*z+.020*np.sin(z*8+ph)-.05*z)))
    v=np.array(v);ix=lambda i,j:i*nu+j;F=[]
    for i in range(nv-1):
        for j in range(nu-1): F+=[[ix(i,j),ix(i,j+1),ix(i+1,j+1)],[ix(i,j),ix(i+1,j+1),ix(i+1,j)]]
    F=np.array(F);n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);b=(n@N)<0;F[b]=F[b][:,::-1];K_=len(v);v2=np.vstack([v,v-N*.02]);F=np.vstack([F,F[:,::-1]+K_]);m=solid(RG,v2,F,0xFFFFFF,B,0,70);k.pics.append(p);c=p.take(v2,9);c[K_:]*=.6;o=[C.of(C.paint(m,c),C.RUG+100*(len(k.pics)-1))]
    o+=C.stick(rng,[q((x,.02,out)) for x in(-w*.5-.13,-.1,.1,w*.5+.13)],[.034,.036,.036,.034],(OAK[0],OAK[1],OAK[0]),9,.05,(1,1))
    for s in(-1,1): o+=[C.stone(rng,q((s*(w*.5+.15),.02,out)),(.05,.05,.05),GILT,None,0,1,0,1.,C.IRON),C.pipe([q((s*w*.36,.02,out)),q((s*w*.36,.04,-.12))],[.018,.024],IRN,6)];C.shiny(o[-2])
    return o
def shingles(rng,q,w,x0,x1,n,m,cols=TILE):
    """скат: ряды черепицы внахлёст. q(u, вдоль, вверх), u поперёк от -w до w, вдоль от конька x0 к краю x1"""
    o=[];L=(x1-x0)/n
    for i in range(n):
        for j in range(m+(i%2)):
            u=(j+.5-.5*(i%2))/m*2*w-w;hw=w/m*.95;u0,u1=max(-w-.03,u-hw),min(w+.03,u+hw)
            if u1-u0<.05: continue
            up=.030+rng.uniform(0,.012);s0=x0+(i-.25)*L;s1=x0+(i+1.02)*L+rng.uniform(-.012,.012);d=.34*(u1-u0);P=[(u0,s0),(u1,s0),(u1,s1-d*.42),((u0+u1)/2+(u1-u0)*.24,s1-d*.08),((u0+u1)/2,s1),((u0+u1)/2-(u1-u0)*.24,s1-d*.08),(u0,s1-d*.42)];z=lambda s,t:(.010+.060*(s-s0)/(s1-s0)*.8+up*t);lo=[q(a,b,z(b,0)) for a,b in P];hi=[q(a*.985+(u0+u1)/2*.015,b-(.012 if b>s0 else 0),z(b,1)) for a,b in P]
            K_=len(P);v=np.array(lo+hi);F=[[K_,K_+t,K_+t+1] for t in range(1,K_-1)]+sum([[[t,(t+1)%K_,K_+(t+1)%K_],[t,K_+(t+1)%K_,K_+t]] for t in range(1,K_)],[]);g=solid(RG,v,F,0xFFFFFF,B,0,32);mid=v.mean(0)-(q(0,0,1)-q(0,0,0))*.03;tr=v[g.f];nn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]);bad=(nn*(tr.mean(1)-mid)).sum(1)<0;g.f[bad]=g.f[bad][:,::-1]
            c=np.tile(C.rgb(cols[int(rng.integers(len(cols)))])*rng.uniform(.84,1.12),(len(v),1));c[[t for t in range(2*K_) if P[t%K_][1]>s0]]*=1.10;o.append(C.of(C.paint(g,np.clip(c,0,1)),C.CLAYW))
    return o
def plank(rng,p,h,t,col): m=ashlar(rng,p,h,col,t,0,0,j=.03);return C.of(m,C.LOG)
def bay(rng,a,y,r):
    """эркер: дощатая будка на подкосах, окно со светом, черепичный скат"""
    q,t=frame(a,r,y);W,D,H=.50,.62,.98;o=[pane(lambda p:q((p[0],p[1]+.36,p[2]+D+.02)),.15,.24,-.035)]
    for s in(-1,1): o+=C.stick(rng,[q((s*.36,-.70,-.12)),q((s*.36,-.36,.24)),q((s*.36,-.02,D+.02))],[.062,.058,.056],OAK,9,.05,(1,1));o+=C.stick(rng,[q((s*.36,-.04,-.2)),q((s*.36,-.04,.3)),q((s*.36,-.04,D+.12))],[.055]*3,OAK,8,.05,(0,1))
    o.append(plank(rng,q((0,.03,D*.5)),(W+.05,.035,D*.5+.06),t,OAK[2]))
    for k in range(6):                                         # доски лица, над и под окном короче
        x=(-.5+(k+.5)/6)*2*W;c=OAK[k%3]
        if k in(2,3): o+=[plank(rng,q((x,.20,D)),(W/6-.004,.145,.028),t,c),plank(rng,q((x,.86,D)),(W/6-.004,.115,.028),t,c)]
        else: o.append(plank(rng,q((x,.52,D+rng.uniform(-.006,.008))),(W/6-.004,.46,.028),t,c))
    for s in(-1,1):
        for k in range(4): o.append(plank(rng,q((s*W,.52+.07*(1-k/3.),(k+.5)/4*D-.03)),(.028,.46+.07*(1-k/3.),D/8-.004),t,OAK[(k+1)%3]))
        o.append(plank(rng,q((s*(W+.012),.50,D+.012)),(.045,.52,.045),t,OAK[2]))
    for y_,h_ in((.345,.028),(.735,.028)): o.append(plank(rng,q((0,y_,D+.035)),(.24,h_,.035),t,OAK[1]))
    for s in(-1,1): o.append(plank(rng,q((s*.19,.54,D+.035)),(.030,.19,.032),t,OAK[1]))
    o+=[C.pipe([q((0,.36,D+.01)),q((0,.72,D+.01))],[.012,.012],IRN,6),C.pipe([q((-.16,.54,D+.01)),q((.16,.54,D+.01))],[.012,.012],IRN,6)]
    L=1.02;sl=np.radians(35);roof=lambda u,s,z:q((u,1.52-s*np.sin(sl)+z*np.cos(sl),-.02+s*np.cos(sl)+z*np.sin(sl)));o.append(C.of(C.paint(M_box(roof,W+.13,L),np.tile(C.rgb(OAK[2])*.8,(8,1))),C.LOG));o+=shingles(rng,roof,W+.13,.0,L+.04,6,6);o.append(plank(rng,q((0,1.555,-.02)),(W+.10,.045,.05),t,OAK[2]))
    return o
def M_box(roof,w,L):
    v=np.array([roof(u,s,z) for z in(-.05,.0) for s in(0,L) for u in(-w,w)]);f=[[0,1,3],[0,3,2],[4,5,7],[4,7,6],[0,1,5],[0,5,4],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,3,7],[1,7,5]];g=solid(RG,v,f,0xFFFFFF,B,0,20);t=v[np.array(f)];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);bad=(n*(t.mean(1)-v.mean(0))).sum(1)<0;g.f=np.array(f);g.f[bad]=g.f[bad][:,::-1];return g
def ivy(s,rng,a0,a1,h,n):
    """плющ: стебли ползут по стене и расходятся, листья сердечком смотрят наружу"""
    ms=[];pts=[];cols=(0x5C8A3A,0x4A7434,0x78A046,0x8CAE4E);many=7
    for i in range(many):
        a=a0+(a1-a0)*(i+.5)/many;H=h*rng.uniform(.50,1.)*(1-.35*abs((i+.5)/many-.5)*2);sway=rng.uniform(-.16,.16);A=lambda t:a+sway*t+.05*np.sin(t*8+i);at=lambda t:P3(A(t),wall(H*t)+.035+.02*np.sin(t*9),.05+H*t);P=[at(t) for t in np.linspace(0,1,9)];ms.append(C.of(C.paint(rod(RG,P,np.linspace(.026,.006,9),0xFFFFFF,B,5,crease=60),np.tile(C.rgb(0x5E4834),(9*5+2,1))[:len(rod(RG,P,np.linspace(.026,.006,9),0xFFFFFF,B,5,crease=60).v)]),C.LOG))
        for j in range(n):
            t=rng.uniform(.04,1.);b=A(t)+rng.normal(0,.055)*(1.25-t*.7);y=.05+H*t+rng.uniform(-.10,.08);r=wall(y)+rng.uniform(.045,.10);N=P3(b,1,0);T=np.cross(V(0,1,0),N);d=T*rng.uniform(-1,1)+V(0,-1.,0)*rng.uniform(.25,1.1)+N*.35;d/=np.linalg.norm(d);up=N*.85+V(0,.45,0)+T*rng.uniform(-.3,.3);x=np.cross(d,up);x/=np.linalg.norm(x);l=rng.uniform(.13,.21)*(1.1-.35*t);k0=len(s.v);PR_foil(s,P3(b,r,y),d,x,up/np.linalg.norm(up),l,l*.50,hx(cols[int(rng.integers(4))],rng.uniform(.84,1.12)),up/np.linalg.norm(up));pts+=s.v[k0:]
    return ms,pts
def PR_foil(s,p,d,x,u,L,W,col,n):
    import props as PR
    PR.foil(s,p,d,x,u,L,W,col,n,(0,0),'heart','green',1.06)
def bowl(rng):
    """кованая чаша на каменной ступе: обод, заклёпки, четыре рога-держателя, жар"""
    o=[];
    for k in range(9): o.append(block(rng,k*2*np.pi/9,5.70,.29,.12,.68,.30,STN[k%7],mossy=-1.2))
    o.append(C.lathe(V(0,0,0),[(.44,5.72),(.40,5.86),(.34,5.96),(.40,6.05),(.62,6.13),(.84,6.26),(.955,6.42),(.985,6.50),(1.0,6.53),(.985,6.565),(.90,6.565),(.87,6.53),(.80,6.40),(.60,6.32)],[IRN,IRN,0x55525E,IRN,0x4A4854,0x55525E,BRONZE,GILT,GILT,GILT,GILT,BRONZE,0x2A2428,0x2A2428],30,40,False))
    o.append(C.lathe(V(0,0,0),[(.80,6.38),(.55,6.43),(.28,6.46),(.02,6.47)],[0x3A2A26,0x6A2A1C,0x9A3A1C,0xC04A1E],24,60,False,C.ASH,False))
    for k in range(16): a=k*2*np.pi/16;o.append(C.shiny(C.stone(rng,P3(a,.965,6.42),(.028,.028,.028),GILT,None,0,1,0,1.,C.IRON)))
    for k in range(4):
        a=(k+.5)*np.pi/2;P=C.arc([P3(a,.62,6.02),P3(a,.98,6.20),P3(a,1.17,6.52),P3(a,1.16,6.86),P3(a,1.02,7.14)],16);o.append(C.pipe(P,np.interp(np.linspace(0,1,len(P)),(0,.35,.75,1),(.050,.072,.048,.010)),IRN,9))
        for t in(.42,.60): i=int(t*len(P));d=P[i+1]-P[i-1];d/=np.linalg.norm(d);o.append(C.pipe([P[i]-d*.03,P[i]+d*.03],[.085-.02*(t>.5)]*2,GILT,10))
    for k in range(26):
        a=k*2.4;r=.72*np.sqrt((k+.5)/26);z=rng.uniform(.085,.13);hot=rng.random()<.62;m=C.stone(rng,P3(a,r,6.45+.10*(1-r/.72)+rng.uniform(0,.03)),(z,z*.72,z),(0xE8501A,0xF88A2A,0xC83A18,0xF06A1E)[k%4] if hot else (0x3A2C2A,0x4A3630)[k%2],turn(k*50),5,1,0,.8,C.PLAIN if hot else C.ASH)
        if hot: m.em[:]=1.
        o.append(m)
    return o
def hall(rng):
    """за порталом: лестница уходит вверх, со стен и потолка тёплый свет"""
    o=[];w=.74;z0,z1=-2.22,-1.02;top=2.16;dark,mid,lit=C.rgb(0x4A2416),C.rgb(0xB4581E),C.rgb(0xFFC462)
    def wall_(q,look):
        n=9;v=[];c=[]
        for a in np.linspace(0,1,n):
            for b in np.linspace(0,1,n): p=q(a,b);v.append(p);d=np.linalg.norm((p-V(0,1.35,z1))*[1,1,.8]);t=np.clip(1-d/1.25,0,1);c.append(dark*(1-t)+mid*t if t<.5 else mid*(2-2*t)+lit*(2*t-1))
        f=[];
        for i in range(n-1):
            for j in range(n-1): k=i*n+j;f+=[[k,k+1,k+n+1],[k,k+n+1,k+n]]
        g=solid(RG,np.array(v),np.array(f),0xFFFFFF,B,0,70);t=g.v[g.f];x=np.cross(t[0,1]-t[0,0],t[0,2]-t[0,0])
        if x@look<0: g.f=g.f[:,::-1]
        C.paint(g,np.array(c));g.em[:]=.85;return C.of(g,C.PLAIN)
    o+=[wall_(lambda a,b:V(w*(2*a-1),top*b,z1),V(0,0,-1)),wall_(lambda a,b:V(w*(2*a-1),top,z0+(z1-z0)*b),V(0,-1,0))]+[wall_(lambda a,b,sg=sg:V(sg*w,top*a,z0+(z1-z0)*b),V(-sg,0,0)) for sg in(-1,1)]
    for i in range(6):                                         # ступени: верх на свету, под свесом тень
        y=.36+.17*i;H=y*.5+.06;m=ashlar(rng,(rng.uniform(-.01,.01),H,-2.12+.19*i),(w-.04,H,.13),0xFFFFFF,turn(0),0,1);n=C.vnorm(m.v,m.f);t=np.clip((m.v[:,1]-(2*H-.17))/.17,0,1);k=i/5;c=(C.rgb(0x7A3414)*(1-t)[:,None]+C.rgb(0xD87E34)*t[:,None])*(.80+.42*k);up=C.sm(.35,.85,n[:,1])[:,None];c=c*(1-up)+C.rgb(0xFFCE7C)*(.82+.18*k)*up;C.paint(m,np.clip(c,0,1));m.em[:]=.50+.07*i;o.append(C.of(m,C.PLAIN))
    return o
def spire():
    s=S();rng=np.random.default_rng(1800);k=C.Kit();o=[];pi=np.pi
    # проёмы: дверь, окно над ней, окна по бокам и сзади
    WIN=[(S0,3.70),(S0-1.42,2.98),(S0+2.35,2.98),(S0+3.7,3.30)];Y=[-.10,.46,.92,1.36,1.76,2.14,2.52,2.90,3.27,3.63,3.98,4.31,4.62]
    for i in range(len(Y)-1):
        a,b=Y[i],Y[i+1];H=[];m=(a+b)/2
        if m<2.2: dw=.80 if m<1.36 else np.sqrt(max(0,.86**2-(m-1.36)**2));H+=[(S0,dw)] if dw>.1 else []
        H+=[(w,.24) for w,y in WIN if b>y-.02 and a<y+.60]
        o+=rows(rng,a,b,H,LOW+STN if i<2 else STN,shift=rng.uniform(0,6),mossy=(-.02,-.35,-.62)[i] if i<3 else -.98)
    core=[ring((0,y,0),wall(y)-.20,28) for y in(-.1,1.2,2.4,3.6,5.5)];g=C.of(C.paint(loft(RG,core,0xFFFFFF,B,cap=False,crease=60),np.tile(C.rgb(0x34343C),(28*5,1))),C.PLAIN);m=g.v[g.f].mean(1);cut=~((np.abs((np.arctan2(m[:,2],m[:,0])-S0+pi)%(2*pi)-pi)<.36)&(m[:,1]<2.4));o.append(solid(RG,g.v,g.f[cut],0xFFFFFF,B,0,60));C.of(C.paint(o[-1],np.tile(C.rgb(0x34343C),(28*5,1))),C.PLAIN);o+=hall(rng)
    for a,y in WIN: o+=window(rng,a,y+.08,wall(y+.3)+.03)
    # цоколь: валуны, между ними камни помельче
    n=19
    for i in range(n):
        a=S0+(i+.5)*2*pi/n
        if abs((a-S0+pi)%(2*pi)-pi)<.40: continue
        q=np.array([.33,.27,.37])*rng.uniform(.82,1.22,3);m=C.stone(rng,P3(a,2.42+rng.uniform(-.05,.07),q[1]*.55),q,LOW[i%4],turn(-np.degrees(a),0,rng.uniform(-8,8)),7,2,0,.72);c=m.cc.reshape(-1,3).copy();vv=np.zeros((len(m.v),3));vv[m.f.ravel()]=c;C.paint(m,moss(m.v,C.vnorm(m.v,m.f),vv,-.12));o.append(m)
        b=a+pi/n;z=rng.uniform(.10,.17);o.append(C.stone(rng,P3(b,2.74+rng.uniform(-.06,.08),z*.45),(z,z*.72,z*1.15),STN[i%7],turn(i*60),6,1,0))
    # крыльцо: три ступени из плит
    for i,(z,w,h) in enumerate(((-2.92,1.06,.17),(-2.68,.96,.27),(-2.44,.88,.37))):
        t=np.sort(rng.uniform(-.25,.25,2)+np.array([-.30,.30]));e=np.r_[-w,t*w*1.1,w]
        for j in range(3):
            m=ashlar(rng,((e[j]+e[j+1])/2,h/2-.02,z),((e[j+1]-e[j])/2-.006,h/2+.02,.27),STN[(i+j*2)%7],turn(0),0,1);vv=np.zeros((len(m.v),3));vv[m.f.ravel()]=m.cc.reshape(-1,3);C.paint(m,moss(m.v,C.vnorm(m.v,m.f)*[1,.35,1],vv,-.42,9));o.append(m)
    # портал: косяки, свод, замковый камень, тёмная глубина
    w,h=.62,1.36;zf=-2.24;v=[];bk=lambda x,y:-np.sqrt((wall(y)-.15)**2-min(abs(x),1.4)**2)          # тёмная кладка за аркой, чтобы свет не бил в щели
    for t in np.linspace(-.25,pi+.25,18):
        for rx,ry in((w+.05,w+.05),(1.15,1.12)): x,y=np.cos(t)*rx,h+np.sin(t)*ry;v.append(V(x,y,bk(x,y)))
    v=np.array(v);f=np.array(sum([[[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]] for i in range(17)],[]));g=solid(RG,v,f,0xFFFFFF,B,0,70);t=v[g.f];nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);b_=nn[:,2]>0;g.f[b_]=g.f[b_][:,::-1];o.append(C.of(C.paint(g,np.tile(C.rgb(0x34343C),(len(v),1))),C.PLAIN))
    for sg in(-1,1):
        for j in range(4): x=.150-.022*(j%2);o.append(ashlar(rng,(sg*(w+x),h*(j+.5)/4,zf),(x,h/8-.005,.30),(STN[2],STN[5],STN[0],STN[4])[(j+(sg>0))%4],turn(0),0,2))
    n=9
    for j in range(n): t=(j+.5)/n*pi;big=j==n//2;o.append(ashlar(rng,(np.cos(t)*(w+.155),h+np.sin(t)*(w+.155),zf-.05*big),(.155+.035*big,(w+.16)*pi/n*.5-.005,.30+.03*big),STN[(j*3+2)%7],R.from_euler('z',np.degrees(t),degrees=True),0,2))
    # череп с рогами над входом, фонари на цепях по бокам
    sk=skull((0,2.34,-2.26),2.25,180,horns=1.0);o+=[C.of(m,C.BONE) for m in flatl(sk)]
    for sg in(-1,1):
        a=S0+sg*.60;q,t=frame(a,wall(2.),1.98);o+=[C.pipe(C.arc([q((0,.0,-.1)),q((0,.10,.12)),q((0,.12,.34)),q((0,.03,.42))],12),np.linspace(.034,.018,13)[:len(C.arc([q((0,.0,-.1)),q((0,.10,.12)),q((0,.12,.34)),q((0,.03,.42))],12))],IRN,8),C.pipe([q((0,-.14,-.1)),q((0,-.10,.10)),q((0,.09,.24))],[.020,.022,.018],IRN,7)];c=q((0,-.02,.42))
        o+=C.links(c+V(0,.04,0),c-V(0,.10,0),3,.020,IRN);c=c-V(0,.10,0)
        o.append(C.lathe(c,[(.012,.0),(.05,-.03),(.125,-.10),(.132,-.115),(.10,-.12)],[IRN,IRN,0x5A5662,GILT,IRN],8,20));o.append(C.lathe(c,[(.075,-.12),(.088,-.22),(.075,-.32)],[0xFFE08A,0xFFC04A,0xFF9A30],8,60,True,C.PLAIN,False));o[-1].em[:]=1.;o.append(C.lathe(c,[(.10,-.32),(.118,-.33),(.10,-.36),(.03,-.39),(.008,-.43)],[IRN,GILT,IRN,IRN,IRN],8,20))
        for j in range(4): b=j*pi/2+.785;o.append(C.pipe([c+P3(b,.105,-.11),c+P3(b,.105,-.33)],[.010,.010],IRN,5))
    for sg in(-1,1): o+=flag(k,rng,S0+sg*.98,3.92,wall(3.9),.74,1.72)
    o+=bay(rng,S0+1.72,3.02,wall(3.3)-.06)
    # верх: каменный пояс, бронзовая лента с заклёпками, кронштейны, парапет
    n=17
    for i in range(n): o.append(block(rng,i*2*pi/n,4.69,pi*1.92/n-.008,.062,1.95,.24,STN[(i*3)%7]))
    o.append(C.lathe(V(0,0,0),[(1.80,4.75),(1.925,4.765),(1.945,4.79),(1.945,4.90),(1.925,4.925),(1.80,4.94)],[BRONZE,BRONZE,GILT,GILT,BRONZE,BRONZE],44,30,False))
    for i in range(26): a=i*2*pi/26;o.append(C.shiny(C.stone(rng,P3(a,1.95,4.845),(.026,.026,.026),0xF2CC74,None,0,0,0,1.,C.IRON)))
    n=20
    for i in range(n): a=(i+.5)*2*pi/n;c=STN[(i*2)%7];o+=[block(rng,a,5.02,.125,.085,2.06,.32,c),block(rng,a,5.18,.125,.080,2.24,.46,c)]
    n=17
    for i in range(n): o.append(block(rng,i*2*pi/n+.1,5.40,pi*2.36/n-.008,.145,2.38,.46,STN[(i*5+1)%7],mossy=-.92))
    fl=ring((0,5.50,0),2.10,30);v=np.vstack([fl,[0,5.50,0]]);f=np.array([[i,(i+1)%30,30] for i in range(30)]);nn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if nn[1]>0 else f[:,::-1];g=solid(RG,v,f,0xFFFFFF,B,0,20);g.f=f;o.append(C.of(C.paint(g,np.tile(C.rgb(0x4A5638),(31,1))),C.PLAIN))
    for r0,r1,n in((.70,1.10,9),(1.10,1.56,13),(1.56,2.02,17)):
        w_=rng.uniform(.8,1.2,n);w_=w_/w_.sum()*2*pi;t=rng.uniform(0,6)
        for x in w_:
            r=(r0+r1)/2;m=block(rng,t+x/2,5.545+rng.uniform(-.010,.012),x*r/2-.013,(r1-r0)/2-.012,r,.12,STN[int(rng.integers(7))],flat=True,j=.004,chip=2,gr=.026);t+=x;vv=np.zeros((len(m.v),3));vv[m.f.ravel()]=m.cc.reshape(-1,3);R_=np.hypot(m.v[:,0],m.v[:,2]);vv=moss(m.v,C.vnorm(m.v,m.f)*[1,.25,1],vv,-.40+.26*(R_>1.7),21);k_=(C.sm(1.55,.80,R_+.25*C.wob(m.v,6,4))*.62)[:,None];C.paint(m,vv*(1-k_)+C.rgb(C.SOOT)*k_);o.append(m)
    n=11
    for i in range(n):
        a=(i+.5)*2*pi/n
        if i==7: o+=[block(rng,a-.05,5.67,.22,.125,2.36,.36,STN[3],chip=6,mossy=-.55,full=True),C.stone(rng,P3(a+.12,2.02,5.68),(.12,.09,.10),STN[0],turn(30),7,1,0),C.stone(rng,P3(a-.10,1.90,5.655),(.07,.05,.08),STN[2],turn(70),7,1,0)];continue          # один зубец обвалился
        o+=[block(rng,a-.082,5.71,.165,.165,2.36,.36,STN[i%7],full=True),block(rng,a+.082,5.71,.165,.165,2.36,.36,STN[(i+3)%7],full=True),block(rng,a,6.00,.33,.125,2.37,.38,STN[(i+5)%7],full=True),block(rng,a,6.165,.365,.052,2.42,.47,STN[(i*2+2)%7],mossy=-.62,full=True)]
    o+=bowl(rng);iv,pts=ivy(s,rng,S0-2.55,S0-1.72,4.2,30);iv2,pts2=ivy(s,rng,S0+.62,S0+1.15,1.5,12);o+=iv+iv2;pts+=pts2
    ms=k.add(o);s.mesh(ms,.42,dist=.55);i=len(s.v)
    for _ in range(26):                                        # трава у цоколя
        a=rng.uniform(0,6.28)
        if abs((a-S0+pi)%(2*pi)-pi)<.45: continue
        p=P3(a,rng.uniform(2.70,2.90),0)
        for _ in range(4): s.leaf(p+V(rng.uniform(-.05,.05),0,rng.uniform(-.05,.05)),V(np.cos(a)*.4+rng.uniform(-.5,.5),1,np.sin(a)*.4+rng.uniform(-.5,.5)),V(0,0,1),rng.uniform(.16,.32),.026,hx((0x7FA03E,0x94B048,0x6C8C36)[int(rng.integers(3))],rng.uniform(.86,1.12)),V(0,1,0),0)
    k.save('spire',dense(k)+[(np.array(pts+s.v[i:]),C.LEAF)]);return s.save('spire')
def spiredoor():
    """створки из толстых досок, кованые петли, засов и бронзовый замок"""
    s=S();rng=np.random.default_rng(1810);k=C.Kit();o=[]
    for sg in(-1,1):
        for j in range(3): x=sg*(.103+.205*j);h=1.36+np.sqrt(max(0,.62**2-x*x))*.98;o.append(plank(rng,(x,h*.5+.02,-2.03+rng.uniform(-.008,.008)),(.100,h*.5,.05),turn(0),OAK[(j+(sg>0))%3]))
    for y in(.42,1.42):
        for sg in(-1,1): P=[V(sg*(.60-.56*t),y+.05*np.sin(t*3.1),-2.095) for t in np.linspace(0,1,7)];o.append(C.pipe(P,[.040,.038,.034,.030,.026,.030,.010],0x55525E,6))
        for x in(-.52,-.34,-.16,.16,.34,.52): o.append(C.shiny(C.stone(rng,(x,y+.05*np.sin((.60-abs(x))/.56*3.1),-2.135),(.026,.026,.02),0x9A96A4,None,0,1,0,1.,C.IRON)))
    o+=C.stick(rng,[V(x,.94,-2.17) for x in(-.80,-.3,.3,.80)],[.075,.080,.078,.074],(OAK[1],0x9A6E48,OAK[1]),10,.06,(1,1))
    for sg in(-1,1): o.append(C.pipe(C.arc([V(sg*.50,.80,-2.08),V(sg*.50,.80,-2.27),V(sg*.50,.94,-2.30),V(sg*.50,1.08,-2.27)],8),[.026]*9,IRN,7))
    o.append(C.shiny(ashlar(rng,(0,.86,-2.31),(.155,.135,.065),GILT,turn(0),0,0),250));C.of(o[-1],C.IRON);o.append(C.pipe(C.arc([V(-.09,.96,-2.31),V(-.085,1.12,-2.31),V(0,1.20,-2.31),V(.085,1.12,-2.31),V(.09,.96,-2.31)],12),[.024]*13,0xB8B4C0,8));o+=[C.of(m,C.PLAIN) for m in[C.lathe(V(0,0,0),[(.03,0),(.03,.012)],0x241C22,10,20,True,C.PLAIN,False)]]
    t=R.from_euler('x',-90,degrees=True);o[-1].v=t.apply(o[-1].v)+V(0,.875,-2.372);o.append(C.of(C.paint(rock(RG,V(0,.83,-2.378),(.012,.035,.010),0xFFFFFF,B,8,j=.02),np.tile(C.rgb(0x241C22),(len(rock(RG,V(0,.83,-2.378),(.012,.035,.010),0xFFFFFF,B,8,j=.02).v),1))),C.PLAIN))
    ms=k.add(o);s.mesh(ms,.42,dist=.3);k.save('spiredoor',dense(k,.02));return s.save('spiredoor')
if __name__=='__main__':
    for n in sys.argv[1:] or ['spire','spiredoor']: r=globals()[n]();print(n,r)
