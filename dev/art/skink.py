"""Ящеры: саламандра Огненной горы и пустынный варан (на нём же, другой масти, ездит всадник из bandits.py).
Тело гладкое, свет на нём от самой фигуры. У варана чешуя лежит рядами, как черепица (`scale` в рядах из ruff.py), гребень и воротник из гладких шипов;
у саламандры голая кожа с огненными пятнами, которые лежат точно по телу (`blot`), и горящий гребень.
skink.py [имена] собирает только нужное."""
import trimesh
from desert import srcw,quad,legs,clips,WOLF
from maw import hinge,gape,gaze
from titan import flame
import ruff
from fur import hue,unit,WARM,COOL
from chitin import *
LAVA,HOT,SUN=0xFF5A14,0xFF8A22,0xFFC24A
def skin(r,parts,cell,tris,back=None,dark=.72,light=1.12,ribs=0.):
    """гладкая кожа: верх светлее низа; back — цвет ремня вдоль хребта, к бокам он плавно сходит на нет, ribs — глубина складок между рёбрами"""
    m=sculpt_(r,parts,cell,tris,smooth=.010,jit=0.);y=m.nn[...,1];q=m.v[m.f];c=np.repeat(m.fc[:,None],3,1)*(dark+(light-dark)*(y*.5+.5))[...,None]
    if back is not None:
        leg=m.w[:,[i for i,n in enumerate(r.names) if 'Leg' in n or n[:2]=='FF']].sum(1)[m.f];u=np.clip((y-.18)/.62,0,1);u=u*u*(3-2*u)*(1-np.clip(leg*1.3-.2,0,.75));c=c*(1-u[...,None])+hexc(back)*(.85+.45*np.clip(np.abs(q[...,0])/.2,0,1))[...,None]*u[...,None]
    if ribs: k=np.clip(1-np.abs(q[...,2]-.03)/.42,0,1)**.5*np.clip(1-np.abs(y-.15)/.75,0,1);c=c*(1-ribs*k*(.5+.5*np.cos(q[...,2]*62.)))[...,None]
    m.cc=np.clip(c,0,1);return m
def limbs(h,L,W,gap,tone,k,lift=.10,face=None,names=('FrontUpper','BackLeg','BackUpper'),flow=(0,-1.,-.45),ok=lambda P,n:n[:,0]*np.sign(P[:,0])>-.25,seed=3):
    """чешуя на плечах и бёдрах, помельче и на морде: места занимаются сверху вниз, ряд за рядом"""
    rng=np.random.default_rng(seed);j=[i for i,n in enumerate(h.r.names) if n.startswith(names)];g=h.W[:,j].sum(1);n=h.N;I=np.where((g>.50)&ok(h.P,n)&(n[:,1]>-.6))[0];I=I[np.lexsort((h.P[I,2],-np.round(h.P[I,1]/(gap*.62))))];P=h.P[I];want=[];T=np.zeros((0,3))
    for i,p in zip(I,P):
        if len(T) and ((T-p)**2).sum(1).min()<gap**2: continue
        T=np.vstack([T,p]);want.append((i,1.,1.))
    return ruff.lay(h,want,L,W,lift,tone,k,rng,lambda b,p,n:V(*flow),face=face,make=scale,stray=.02)
def scale(p,n,d,L,W,lift,c,t,k,even=.45,bend=0.):
    """чешуйка: округлый щиток, корень утоплен под предыдущую, край к кончику светлый"""
    d=unit(d-n*(d@n));x=np.cross(n,d);P=[(-.42,0,-.10),(.02,1.,-.035),(.52,.80,lift*.55),(.88,0.,lift*.80),(.52,-.80,lift*.55),(.02,-1.,-.035),(.26,0,lift*.55+.16)];v=[p+d*L*(a-.16)+x*(W*b+L*bend*a)+n*L*h for a,b,h in P]
    N=[unit(n-d*.30),unit(n*.8+x*.70),unit(n*.8+x*.45+d*.40),unit(n*.75+d*.75),unit(n*.8-x*.45+d*.40),unit(n*.8-x*.70),n];C=[hue(c,z,t) for z in(k[0],k[0]*1.18,k[1],k[2]*1.04,k[1],k[0]*1.18,k[2]*.94)];f=[[i,(i+1)%6,6] for i in range(6)]
    if np.cross(v[1]-v[0],v[6]-v[0])@n<0: f=[z[::-1] for z in f]
    return v,f,[c]*6,[[N[i] for i in z] for z in f],[[C[i] for i in z] for z in f]
def blot(r,body,T,q,n,rad,seed,cols,h=.015,long=1.35,em=.6,N=11):
    """пятно на коже: неровный овал, каждая его точка лежит на теле и гнётся вместе с ним, середина чуть выпуклая и ярче"""
    rng=np.random.default_rng(seed);w=rng.random(3)*6;z=unit(V(0,0,1)-n*n[2]);x=np.cross(n,z);t=np.arange(N)*2*np.pi/N;f=1+.16*np.sin(2*t+w[0])+.10*np.sin(3*t+w[1]);G=[];C=[]
    for k,l,c in((1.,-.35,cols[0]),(.84,.55,cols[1]),(.45,.95,cols[2]),(0.,1.1,cols[2])):
        P=q+rad*k*f[:,None]*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*z*long);p,_,ix=trimesh.proximity.closest_point(T,P);nn=T.face_normals[ix];G.append(p+(nn*.5+n*.5)*h*l);C.append(np.tile(hexc(c),(N,1)))
    m=sheet(r,G,np.array(C),B,em)
    if (m.nn[len(m.f)-1,0]@n)<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    p,_,ix=trimesh.proximity.closest_point(T,m.v);b=trimesh.triangles.points_to_barycentric(T.triangles[ix],p);m.w=(body.w[T.faces[ix]]*np.clip(b,0,1)[...,None]).sum(1);m.w/=m.w.sum(1,keepdims=True);return m
def toes(r,e,bone,col,claw,k=1.,sp=(-.05,0,.05),L=.13):
    """три пальца с когтями"""
    o=[]
    for q in sp: a=e+V(q*k,-.004,.055*k);b=e+V(q*1.75*k,-.022,L*k);o+=[hose(r,[a,(a+b)/2+V(0,.012,0),b],[.026*k,.024*k,.017*k],[mix(col,.9),col],bone,6,1),hose(r,[b+V(0,.004,-.012),b+V(q*.22*k,.004,.026*k),b+V(q*.34*k,-.022,.050*k)],[.015*k,.011*k,.001],[mix(claw,.8),claw],bone,5,1)]
    return o
def ridge(r,T,z,x=0.):
    """верх тела над точкой (x, z)"""
    h,_,_=T.ray.intersects_location([[x,2.,z]],[[0,-1,0]]);return h[np.argmax(h[:,1])] if len(h) else None
def salamander():
    """саламандра: тело, морда и пятна отлиты в saurians.py; здесь скелет, живые языки пламени и движения"""
    import saurians as Z
    g,s,p=srcw();r=hinge(quad(s,.40,[(.44,-.42),(.48,-.14),(.50,.16),(.50,.40)],[(.54,.52),(.62,.62),(.70,.70),(.76,.78)],(.27,.42,.34),(.29,.42,-.40),foot=.055,ears=V(.14,.86,.76),tail=[(.40,-.64),(.30,-1.00),(.24,-1.36)]),True,Maw=('Head',V(0,.70,.90)))
    o,head,T=Z.salamander(r);F_=(LAVA,HOT,SUN)
    for i in range(15):       # гребень из огня: высокие языки через один, к хвосту ниже
        u=i/14;z=.66-1.98*u;y=float(T.top(z));b='Neck2' if z>.46 else 'Torso2' if z>.18 else 'Torso' if z>-.12 else 'Back' if z>-.5 else 'Tail1' if z>-.86 else 'Tail4';o.append(flame(r,(.010*(-1)**i,y-.045,z),(0,1,-.70),(.27-.10*u)*(1 if i%2 else .68),.043-.014*u,b,F_,(0,0,-1),.22))
    for sg in(-1,1):          # огненные жабры
        for q,d,l in(((.185,.810,.720),(.75,.75,-.75),.25),((.205,.760,.715),(1,.25,-.70),.27),((.195,.705,.725),(.95,-.25,-.75),.22)): o.append(flame(r,V(sg*q[0],*q[1:]),V(sg*d[0],*d[1:]),l,.034,'Head',F_,(0,1,0),.22))
    e=V(0,.24,-1.64);o+=[flame(r,e+V(q*.03,0,0),(q*.45,.9,-1),.33-.07*abs(q),.052,'Tail6',F_,(0,1,0),.2) for q in(-1,0,1)]
    o.append(gaze(r,head,(.186,.850,.950),.047,0xFFD23A,out=50,up=12,glow=.6,lid=0x4A1A22,frown=12,open_=36))
    return save('salamander',r,M.join(flatl(o)),clips(g,s,r,WOLF,.22),1.05)
def varan(pal=(0xA4C652,0x3E6630,0xF0E6B0,0xF26C2C)):
    """варан: тело, морда, гребень и лапы отлиты в saurians.py; здесь скелет и движения"""
    import saurians as Z
    g,s,p=srcw();r=hinge(quad(s,.40,[(.40,-.40),(.43,-.14),(.44,.14),(.43,.38)],[(.44,.50),(.46,.60),(.48,.70),(.50,.80)],(.25,.36,.34),(.26,.37,-.38),foot=.05,ears=V(.12,.6,.8),tail=[(.37,-.62),(.28,-.98),(.20,-1.34)]),True,Maw=('Head',V(0,.462,.90)))
    o,head=Z.varan(r,pal);o.append(gaze(r,head,(.142,.556,.935),.045,0xFFD23A,out=46,up=10,glow=.4,lid=pal[1],frown=14,open_=36))
    return save('varan',r,M.join(flatl(o)),clips(g,s,r,WOLF,.2),.8)
if __name__=='__main__':
    for n in sys.argv[1:] or ['salamander','varan']: print(globals()[n]())
