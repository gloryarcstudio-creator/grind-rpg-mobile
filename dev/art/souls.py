"""Духи из своей стихии: огневик, дух стужи, джинн и плакальщица.

Тело остаётся обычной моделью, а подол, языки пламени и вихрь уезжают во вторую сетку на том же скелете: soul_ИМЯ.
Её рисует EmberGhost.shader: _Burn = 1 пламя, 2 вихрь, 3 саван. Кости Cape1-3 на пружинах, поэтому хвост отстаёт на бегу.

OUT=models python souls.py [ИМЯ…]      пишет ИМЯ.bytes сразу с лёгкой копией и тенью (lean.py не нужен) и soul_ИМЯ.bytes

Цвет вершин: у пламени и савана свой цвет, альфа — место от корня 0 до кончика 1.
У вихря красный канал — угол по кругу, зелёный — высота, синий — слой (0 дальняя стенка, 1 наружная), альфа — густота."""
import os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from gaunt import *
import brawn,lean
from emdl import write_model
OUT=os.environ.get('OUT','out');KEEP=('Cape1','Cape2','Cape3')

class Soul:
    def __init__(s,H): s.H=H;s.o=[]
    def put(s,P,N,C,A,w,closed=False):
        """сетка точек [ряд][столбец] со своими нормалями, цветами и альфой"""
        r,k=P.shape[:2];v=P.reshape(-1,3);n=N.reshape(-1,3)/np.maximum(np.linalg.norm(N.reshape(-1,3),axis=1,keepdims=True),1e-9);c=np.broadcast_to(C,(r,k,3)).reshape(-1,3);a=np.broadcast_to(A,(r,k)).reshape(-1);f=[]
        for i in range(r-1):
            for j in range(k if closed else k-1): p,q=i*k+j,i*k+(j+1)%k;f+=[[p,q,q+k],[p,q+k,p+k]]
        f=np.array(f);x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f[np.linalg.norm(x,axis=1)>1e-9];x=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=(x*n[f].mean(1)).sum(1)<0;f[b]=f[b][:,::-1]
        s.o.append(M(v,f,c[f].mean(1),w,1-a[f],60,n[f],c[f]))
    def lick(s,P,w,cols,weigh,sides=4,flat=.62,t0=0.,t1=1.,side=None):
        """язык пламени вдоль точек P: корень гаснет, кончик рвётся"""
        P=np.asarray(P,float);k=len(P);x=np.linspace(0,1,k);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);X=np.cross(d,V(0,0,1)) if side is None else np.tile(V(*side),(k,1));X-=d*(X*d).sum(1,keepdims=True);X/=np.maximum(np.linalg.norm(X,axis=1,keepdims=True),1e-9);Y=np.cross(d,X)
        R=np.interp(x,[0,.16,.36,.60,.82,1],[.50,1.,.98,.70,.36,.03])*w;q=np.arange(sides)*2*np.pi/sides;co,si=np.cos(q),np.sin(q)
        N=X[:,None]*co[None,:,None]+Y[:,None]*(si/flat)[None,:,None];Q=P[:,None]+(X[:,None]*co[None,:,None]+Y[:,None]*(si*flat)[None,:,None])*R[:,None,None]
        C=np.array([hexc(c) for c in cols]);z=x*(len(C)-1);i=np.minimum(z.astype(int),len(C)-2);C=C[i]*(1-(z-i))[:,None]+C[i+1]*(z-i)[:,None];s.put(Q,N,C[:,None],(t0+(t1-t0)*x)[:,None],weigh(Q.reshape(-1,3)),True)
    def whirl(s,prof,tab,ys,n=14,k=1.,layer=1.,dense=lambda h:1.,lean_=.05,tw=0.,inside=False,waves=0,amp=0.):
        """стенка вихря: поверхность вращения, угол и высота лежат в цвете, шейдер гонит по ней снег или песок"""
        S_=tail(s.H,prof,tab,tw,.94,lean_,.045);t=np.arange(n+1)*360./n;top=max(ys);bot=min(ys);P=[];N=[];C=[];A=[]
        for y in ys:
            c=S_.at(np.full(n+1,y),t);m=c[:-1].mean(0);e=c-m;e*=k*(1+amp*np.cos(rad(t)*waves+y*9)[:,None]);P.append(m+e);N.append(S_.normal(np.full(n+1,y),t));h=(y-bot)/(top-bot);C.append(np.c_[t/360,np.full(n+1,h),np.full(n+1,layer)]);A.append(np.full(n+1,dense(h)))
        P=np.array(P);N=np.array(N)*(-1 if inside else 1);s.put(P,N,np.array(C),np.array(A),S_.w(P.reshape(-1,3)))
    def veil(s,S_,y,a,L,w,cols,off=.014,lift=.03,t0=0.,t1=1.,n=6):
        """лоскут савана: лежит на теле, к острому концу тает. Виден с двух сторон"""
        x=np.linspace(0,1,n);us=y-L*x;k=np.interp(x,[0,.25,.5,.75,1],[1.,1.04,.88,.56,.05]);r=np.maximum(np.linalg.norm(S_.at(us,np.full(n,a))*[1,0,1],axis=1),.05);P=np.stack([S_.at(us,a+j*np.degrees(w*k/2/r),off+lift*x+(.014 if j==0 else 0)) for j in(-1,0,1)],1);N=np.stack([S_.normal(us,a+j*np.degrees(w*k/2/r)) for j in(-1,0,1)],1)
        b=S_.at(us,np.full(n,a))-S_.at(us,np.full(n,a+90.));b[:,1]=0;b/=np.maximum(np.linalg.norm(b,axis=1,keepdims=True),1e-9);side=P[:,2]-P[:,0];side/=np.maximum(np.linalg.norm(side,axis=1,keepdims=True),1e-9);N=N+np.stack([-side*.7,side*0,side*.7],1)
        C=np.array([hexc(c) for c in cols]);z=x*(len(C)-1);i=np.minimum(z.astype(int),len(C)-2);C=C[i]*(1-(z-i))[:,None]+C[i+1]*(z-i)[:,None];A=(t0+(t1-t0)*x)[:,None];W=S_.w(P.reshape(-1,3));s.put(P,-N,C[:,None]*.72,A,W);s.put(P,N,C[:,None],A,W)
    def mesh(s): return M.join(s.o)

# ---------- огневик ----------
HO,OR,SU,WH,RE=0xFF7A1A,0xFFA030,0xFFD24A,0xFFF2B4,0xF0501A
def blaze(H):
    s=Soul(H);T=Lean(H,False,1.20,1.06).T;prof={1.60:.13,1.40:.17,1.18:.185,1.04:.19,.94:.21,.80:.235,.64:.225,.48:.185,.34:.135,.20:.085,.08:.045,.0:.02};tab=dict(TAIL);tab.update({1.30:{'Abdomen':.4,'Torso':.6},1.5:{'Torso':1.}});B=tail(H,prof,tab,0,.92,.16,0.)
    # раскалённая сердцевина, внизу тает
    ys=np.array([1.08,.94,.78,.60,.42,.26,.12]);t=np.arange(10)*36.;P=np.stack([B.at(np.full(10,y),t,-.055*min(1,y*2)) for y in ys]);N=np.stack([B.normal(np.full(10,y),t) for y in ys]);C=np.array([hexc(c) for c in(OR,OR,SU,WH,SU,OR,HO)])[:,None];s.put(P,N,C,np.array([.62,.34,.24,.22,.26,.40,.80])[:,None],B.w(P.reshape(-1,3)),True)
    x=np.linspace(0,1,6)
    s.lick([B.at(z,0.)*[0,1,0]+(B.at(z,0.)+B.at(z,180.))*[.5,0,.5]+V(.03*np.sin(z*14),0,0) for z in(.40,.30,.21,.13,.06,-.01)],.085,(SU,SU,OR,HO),B.w,5,.9)
    # языки длинные и начинаются вразнобой, иначе подол похож на чешую
    for y,n,L,w,a,fl,sw in((.13,4,.66,.066,0,.02,70),(.38,6,.72,.084,20,.07,-60),(.66,7,.68,.088,0,.13,52),(.92,6,.50,.066,8,.16,-34)):
        for i in range(n): l=L*(1-.34*((i*5)%3)/2);y0=y+.13*(((i*3)%5)/4-.5);s.lick(B.at(y0+l*x,360*i/n+a+sw*x*(1 if i%2 else .6),.004+fl*x**1.7),w*(1-.20*((i*3)%4)/3),((WH,SU,OR,HO) if i%2 else (SU,OR,HO,RE)),B.w)
    # спина и плечи: огонь тянется назад и вверх
    for q,(y,a,L,w) in enumerate(((1.20,180,.46,.070),(1.34,158,.44,.062),(1.34,202,.44,.062),(1.44,180,.40,.058),(1.24,130,.30,.046),(1.24,230,.30,.046))): c=T.at(y,a,-.02);d=T.normal(y,a);s.lick([c+d*(.02+.20*z**1.4)*L/.44+V(0,1,0)*L*z+V(.05*np.sin(z*4+q),0,0)*z for z in x],w,(SU,OR,HO,RE),T.w)
    for sd,g in(('.L',1),('.R',-1)):
        i=H.i('UpperArm'+sd);j=H.i('Wrist'+sd);A,Z=H.pos[i],H.pos[j]
        for u,yy,zz,L,w,b in((.06,.040,-.02,.30,.050,'Shoulder'),(.22,.045,-.03,.27,.046,'UpperArm'),(.66,.030,.02,.25,.044,'LowerArm'),(.80,.000,-.045,.24,.040,'LowerArm'),(.90,.035,-.01,.24,.040,'LowerArm')): c=A+(Z-A)*u+V(0,yy,zz);s.lick([c+(V(0,1,0)*z-V(1,0,0)*g*(.55 if u>.5 else .1)*z**1.3-V(0,0,1)*.35*z**1.5)*L+V(0,0,.03*np.sin(z*5+u*9))*z for z in x],w,(SU,OR,HO,RE),lambda P,b=b+sd: wrow(H,len(P),b))
        w=H.pos[j]     # кулаки горят
        for z0,L in((-.035,.34),(.0,.40),(.035,.32)): s.lick([w+V(g*.072,.045,z0)+(V(0,1,0)*z-V(g*.35,0,0)*z**1.6+V(0,0,z0*5)*z)*L+V(.03*np.sin(z*5+z0*40),0,0)*z for z in x],.056,(WH,SU,OR,HO),lambda P,b='Wrist'+sd: wrow(H,len(P),b))
    return s
def hair(r,s,h):
    """огненные волосы: корни на темени, языки назад и вверх"""
    x=np.linspace(0,1,6)
    for i in range(9): q=np.pi/2+(i-4)*.66;c=h+V(np.cos(q)*.080,.150,np.sin(q)*.070-.05);L=.33-.028*abs(i-4);d=V(np.cos(q)*.45,1.25,np.sin(q)*.35-.45);d/=np.linalg.norm(d);s.lick([c+d*L*z+V(0,.10,-.06)*z*z+V(.04*np.sin(z*5+i*2),0,0)*z for z in x],.044,(SU,OR,HO,RE),lambda P: wrow(r,len(P),'Head'))
    for i in range(4): a=(i-1.5)*.55;c=h+V(np.sin(a)*.10,.04-.03*(i%2),-np.cos(a)*.09);s.lick([c+V(np.sin(a)*.10*z,.30*z,-.24*z**.8) for z in x],.060,(SU,OR,HO,RE),lambda P: wrow(r,len(P),'Head'))
# ---------- вихри ----------
def gale(H,sand):
    s=Soul(H);T=dict(TAIL)
    out={1.10:.150,1.02:.188,.92:.232,.80:.255,.66:.240,.52:.200,.38:.152,.24:.104,.12:.066,.02:.05} if sand else {1.08:.140,1.00:.182,.90:.236,.76:.272,.62:.262,.48:.220,.34:.166,.20:.112,.08:.070,.0:.05}
    ys=np.array([1.08,.98,.86,.72,.56,.40,.24,.10,.02]);bell=lambda h:np.interp(h,[0,.08,.30,.80,.93,1],[.55,.85,1.,.95,.62,.12]);l=.05 if sand else .30
    s.whirl(out,T,ys,12,1.10,.0,lambda h:bell(h)*.8,l,0,True)                        # дальняя стенка изнутри
    s.whirl(out,T,np.array([1.10,.96,.80,.60,.40,.20,.04]),10,.62,.5,lambda h:np.interp(h,[0,.2,.85,1],[.8,1.,1.,.7]),l)   # плотная сердцевина
    s.whirl(out,T,ys,14,1.12,1.,bell,l,0,False,3,.05)
    # лента вихря обвивает торс и сходит на нет под мышками
    x=np.linspace(0,1,17);q=rad(150+400*x);y=1.0+.36*x;R_=.235-.02*x;w_=.050*np.sin(np.pi*np.clip(x*.94+.03,0,1))+.012;P=np.stack([np.stack([np.sin(q)*R_*1.06,y+k*w_,np.cos(q)*R_*.88],-1) for k in(-1,0,1)],1);N=np.stack([np.stack([np.sin(q),k*.7+0*q,np.cos(q)],-1) for k in(-1,0,1)],1)
    C=np.stack([np.stack([x,.45+k*.05+0*x,1+0*x],-1) for k in(-1,0,1)],1);s.put(P,N,C,(1.12*np.sin(np.pi*np.clip(x,0,1))**.5).clip(0,1)[:,None],table(H,P.reshape(-1,3)[:,1],{.96:{'Body':.5,'Hips':.5},1.08:{'Hips':.3,'Abdomen':.7},1.22:{'Abdomen':.4,'Torso':.6},1.36:{'Torso':1.}}))
    # позёмка: плоский круг у самой земли расходится от кончика
    k=.0;S_=tail(H,out,T,0,.94,l,.045);c=S_.at(np.full(12,.03),np.arange(12)*30.).mean(0);t=np.arange(15)*360./14;P=[];N=[];C=[];A=[]
    for r_,y,g,a in((.07,.16,.55,.7),(.17,.085,.35,.95),(.30,.050,.18,.75),(.46,.030,.0,.0)): q=rad(t);P.append(c*[1,0,1]+np.c_[np.sin(q)*r_,np.full(15,y),np.cos(q)*r_]);N.append(np.c_[np.sin(q)*.5,np.full(15,1.),np.cos(q)*.5]);C.append(np.c_[t/360,np.full(15,g),np.full(15,.75)]);A.append(np.full(15,a))
    P=np.array(P);s.put(P,np.array(N),np.array(C),np.array(A),wrow(H,P.shape[0]*P.shape[1],'Cape3'));return s
# ---------- саван ----------
W1,W2,W3,GL=0xE8FFF8,0xB4E4DC,0x7CC4C8,0xA8FFF6
def shroud(H):
    s=Soul(H);tab={.10:{'Cape3':1.},.34:{'Cape3':.5,'Cape2':.5},.50:{'Cape2':1.},.68:{'Cape2':.4,'Cape1':.6},.82:{'Cape1':.7,'Body':.3},.96:{'Body':1.},1.04:{'Hips':.5,'Body':.5},1.10:{'Hips':.4,'Abdomen':.6}}
    B=tail(H,{1.05:.130,.96:.164,.84:.200,.70:.228,.56:.250,.42:.268,.28:.284,.12:.30},tab,22,.88,.16,.0);n=14;t=np.arange(n)*360./n;ys=np.linspace(1.05,.16,8);P=[];N=[]
    for y in ys: f=.024*np.cos(rad(t)*7)*smooth(1.03,.70,y);P.append(B.at(np.full(n,y),t,f-.014));N.append(B.normal(np.full(n,y),t))
    P=np.array(P);N=np.array(N);C=np.array([hexc(W2)*(1-z)+hexc(W3)*z for z in np.linspace(0,1,8)])[:,None];A=np.linspace(0,.96,8)[:,None];w=B.w(P.reshape(-1,3));s.put(P,-N,C*.62,A,w,True);s.put(P,N,C,A,w,True)
    for y,k,L,wd,c,a,l,t0,t1 in((.52,8,.46,.120,(W3,W3,W2),12,.07,.48,1.),(.80,8,.62,.150,(W3,W2,W2),0,.07,.20,1.),(1.02,7,.74,.165,(W2,W2,W2),25,.07,.02,.92)):
        for i in range(k): s.veil(B,y,360*i/k+a+7*((i*3)%4-1.5),L*(1-.42*((i*5)%7)/6),wd*(1-.25*((i*4)%5)/4),c,.012,l,t0,t1)
    # накидка за спиной: у плеч плотная, книзу тает
    v=np.linspace(0,1,8);h=np.linspace(-1,1,5);y=1.475-1.0*v;P=np.stack([np.stack([k*(.125+.13*v**.8)*(1-.0*v),y-.05*abs(k)*v+.03*np.cos(k*7)*v,-.115-.13*v**.7-.045*(1-abs(k))*v+.10*abs(k)**2*(1-v)+.030*np.cos(k*8)*v],-1) for k in h],1);N=np.stack([np.stack([k*.55+0*v,.12+0*v,-1+0*v],-1) for k in h],1)
    C=np.array([hexc(W1)*(1-z)+hexc(W3)*z for z in v])[:,None];A=(.95*v**1.1)[:,None];w=table(H,P.reshape(-1,3)[:,1],{.34:{'Cape2':1.},.60:{'Cape1':1.},.84:{'Cape1':.4,'Body':.6},1.0:{'Hips':.5,'Body':.5},1.10:{'Hips':.3,'Abdomen':.7},1.26:{'Abdomen':.2,'Torso':.8},1.40:{'Chest':1.}});s.put(P,N,C,A,w);s.put(P,-N,C*.6,A,w)
    return s

def onto(H,r,m,k,arm):
    """переносит сетку с человека на скелет духа. Костей хвоста у человека нет на этих местах, поэтому они идут за тазом"""
    import copy
    q=copy.copy(r);q.pos=np.array(r.pos,float).copy();b=H.i('Body')
    for c in KEEP: i=H.i(c);q.pos[i]=H.pos[i]*k+(r.pos[b]-H.pos[b]*k)
    return brawn.grow(H,q,m,k,arm)

def build(n):
    """тело без подола с лёгкой копией и тенью от целой фигуры, душа отдельно"""
    if n=='cinder': import fire as F
    elif n=='djinn': import desert as F
    elif n=='spirit': import monsters as F
    else: import dead as F
    H,S=F.load();r,m,h,sp=getattr(F,n)(H,S);k,arm=dict(cinder=(1.08,1.10),djinn=(1.10,1.12),spirit=(1.06,1.04),ghost=(1,1))[n]
    if n=='cinder': s=blaze(H);q=onto(H,r,s.mesh(),k,arm);e=Soul(r);hair(r,e,r.pos[r.i('Head')]);q=M.join([q,e.mesh()])
    elif n=='ghost': q=shroud(H).mesh()
    else: q=onto(H,r,gale(H,n=='djinn').mesh(),k,arm)
    hull=lambda prof,c: onto(H,r,tail(H,prof,TAIL,0,.92,.12,0).shell(np.linspace(1.05,.0,9),12,c,0.),k,arm)
    m,cast=m if isinstance(m,tuple) else (m,[]);whole=M.join([m,hull({1.06:.13,.9:.23,.7:.26,.5:.22,.3:.13,.14:.06,.0:.004} if n!='ghost' else {1.05:.130,.84:.20,.56:.25,.28:.27,.12:.20,.0:.05},0x808080)])
    if n=='ghost':
        z=F.headscale(r,m,1.10);P=r.pos.copy()
        for x in(whole,*cast): F.headscale(r,x,1.10);r.pos[:]=P
        m=z;r.rs=1.
    if n=='ghost':
        for b,p in dict(Cape1=(0,.84,-.04),Cape2=(0,.58,-.08),Cape3=(0,.30,-.14)).items(): i=r.i(b);r.pos[i]=V(*p);r.par[i]=0 if b=='Cape1' else r.i('Cape1' if b=='Cape2' else 'Cape2')
        sp=dict(sp);sp.update({'Cape1':((0,-.24,-.04),(40,6,.5,30)),'Cape2':((0,-.3,-.08),(24,5,.6,40)),'Cape3':((0,-.3,-.06),(16,4,.6,48))})
    if n=='ghost': import outlaws;outlaws.keep(n,(0,0,0),1.10)
    r.keep=KEEP;F.hsave(n,r,(m,cast) if cast else m,h,.6,sp);F.hsave(n+'_whole',r,(whole,cast) if cast else whole,h,.6,sp);a,b=f'{OUT}/{n}.bytes',f'{OUT}/{n}_whole.bytes';x=lean.lean(a);lean.lean(b)
    A,B=open(a,'rb').read(),open(b,'rb').read();open(a,'wb').write(A[:third(A)]+B[third(B):]);os.remove(b);q.v[:,1]=np.maximum(q.v[:,1],.0);q.w=np.pad(q.w,((0,0),(0,len(r.names)-q.w.shape[1])));r.keep=names(a);return x,write_model(f'{OUT}/soul_{n}.bytes',r,q,'human',h,sp,0.,rootscale=r.rs,grade=0.)
def names(path):
    """кости в готовом файле: у души они обязаны идти в том же порядке, что у тела"""
    b=open(path,'rb').read();o=4;o+=1+b[o]+8;n=b[o];o+=1;L=[]
    for _ in range(n): L.append(b[o+1:o+1+b[o]].decode());o+=1+b[o];o+=30+(28 if b[o+1]&2 else 0)
    return L
def third(b):
    """где в файле начинается третья сетка, силуэт для тени"""
    *_,e=lean.parse(b);return lean.surface(b,e,4)[-1]
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(build,n) for n in sys.argv[1:] or ('spirit','djinn','cinder','ghost')]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-1400:])
