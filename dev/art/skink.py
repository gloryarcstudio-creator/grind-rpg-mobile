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
    """саламандра: тёмная гладкая кожа, огненные пятна, горящий гребень"""
    g,s,p=srcw();r=hinge(quad(s,.40,[(.44,-.42),(.48,-.14),(.50,.16),(.50,.40)],[(.54,.52),(.62,.62),(.70,.70),(.76,.78)],(.27,.42,.34),(.29,.42,-.40),foot=.055,ears=V(.14,.86,.76),tail=[(.40,-.64),(.30,-1.00),(.24,-1.36)]),True,Maw=('Head',V(0,.70,.90)));c=0xA23A28;d=0x3E1C20;l=0xF2A24C
    ps=[ell((0,.45,-.36),(.235,.18,.32),c,'Back',k=.08),ell((0,.48,.0),(.28,.20,.36),c,'Torso',k=.10),ell((0,.50,.34),(.25,.20,.26),c,'Torso2',k=.09),ell((0,.36,.0),(.23,.11,.48),l,'Torso',k=.05),cone((0,.50,.48),(0,.66,.74),.20,.17,c,'Neck2',k=.08),ell((0,.55,.62),(.165,.13,.14),0xE8803A,'Neck2',k=.05,bias=.006),
        ell((0,.755,.88),(.215,.120,.20),c,'Head',k=.06),ell((0,.725,1.06),(.180,.085,.155),c,'Head',k=.07),ell((0,.672,1.02),(.160,.050,.175),l,'Head',k=.03),
        cone((0,.44,-.58),(0,.36,-.98),.18,.125,c,'Tail1',k=.06),cone((0,.36,-.98),(0,.26,-1.36),.125,.075,c,'Tail4',k=.04),cone((0,.26,-1.36),(0,.24,-1.72),.075,.018,d,'Tail6',k=.03)]
    for sg in(-1,1): ps+=[ell((sg*.130,.845,.90),(.066,.058,.074),c,'Head',k=.03),ell((sg*.175,.735,.76),(.060,.060,.070),c,'Head',k=.04)]
    ps+=legs(r,(.115,.08,.062,.075),(.135,.095,.068,.062,.080),c,d,None,.05);body=skin(r,ps,.024,2500,0x3E1C22,.62,1.16,.22);o=[]
    T=trimesh.Trimesh(body.v,body.f,process=False);nm=r.names;SP=(0xC8421A,0xFF9E2A,0xFFD860)
    # пятна двумя рядами вдоль спины, поменьше на боках, на ногах и на хвосте
    for i,(x,z,q) in enumerate(((.115,.40,.062),(.120,.17,.075),(.125,-.07,.070),(.115,-.30,.072),(.095,-.52,.055),(.060,-.74,.046),(.045,-.94,.040),(.030,-1.14,.032),(.205,.29,.040),(.225,.03,.046),(.205,-.19,.040),(.185,-.42,.036),(.085,.60,.046),(.100,.755,.036))):
        for sg in(-1,1):
            j=i*7+(sg>0);e=np.random.default_rng(j).normal(size=2)*.016;P=ridge(r,T,z+e[0]+sg*.02,sg*x+e[1]*.6)
            if P is None: continue
            _,_,ix=trimesh.proximity.closest_point(T,[P]);o.append(blot(r,body,T,P,T.face_normals[ix[0]],q*(1+.12*np.sin(j)),j,SP))
    for sg in(-1,1):       # на плечах, бёдрах и голенях
        for y,z,q in((.43,.36,.040),(.33,.33,.030),(.25,.36,.024),(.44,-.36,.050),(.36,-.47,.034),(.33,-.30,.030)):
            h,_,ix=T.ray.intersects_location([[sg*1.5,y,z]],[[-sg,0,0]])
            if len(h): k=np.argmax(h[:,0]*sg);o.append(blot(r,body,T,h[k],T.face_normals[ix[k]],q,int(y*999),SP,long=1.1))
    for i in range(16):
        u=i/15;z=.80-2.15*u;q=ridge(r,T,z);y=q[1];b='Head' if z>.66 else 'Neck2' if z>.46 else 'Torso2' if z>.18 else 'Torso' if z>-.12 else 'Back' if z>-.5 else 'Tail1' if z>-.86 else 'Tail4';o.append(flame(r,(.012*(-1)**i,y-.045,z),(0,1,-.60),(.21-.07*u)*(1 if i%2 else .75),.040-.012*u,b,(LAVA,HOT,SUN),(0,0,-1),.20))
    e=V(0,.24,-1.66);o+=[flame(r,e+V(q*.03,.0,0),(q*.4,.9,-1),.28-.05*abs(q),.05,'Tail6',(LAVA,HOT,SUN),(0,1,0),.2) for q in(-1,0,1)]
    o+=[toes(r,r.pos[r.i(n+sd)],n+sd,mix(d,1.25),0xFFB040,1.05,(-.045,0,.045),.125) for n in('FF','FFB') for sd in('.L','.R')]
    o+=[gape(r,body,(.70,.90),.0,teeth=((.86,.030,.009),(.70,.026,.009),(.54,.022,.008),(.38,.018,.007)),low=((.78,.026,.009),(.62,.020,.008)),line=.006,skin=0xE0561E,tongue=HOT,glow=.6),gaze(r,body,(.155,.868,.935),.046,0xFFD23A,out=48,up=14,glow=.6,lid=0x6E2A22,frown=12,open_=34)]
    for sg in(-1,1): o.append(ball(r,(sg*.058,.770,1.208),(.015,.011,.010),0x1A0E10,'Head',1,1,6,3))
    return save('salamander',r,M.join(flatl(o)),clips(g,s,r,WOLF,.22),1.05)
def varan(pal=(0x7E9A46,0x3A5226,0xE6DCA0,0xF06A2C)):
    """варан: чешуя рядами, тёмные полосы, гребень и воротник"""
    g,s,p=srcw();r=hinge(quad(s,.40,[(.40,-.40),(.43,-.14),(.44,.14),(.43,.38)],[(.44,.50),(.46,.60),(.48,.70),(.50,.80)],(.25,.36,.34),(.26,.37,-.38),foot=.05,ears=V(.12,.6,.8),tail=[(.37,-.62),(.28,-.98),(.20,-1.34)]),True,Maw=('Head',V(0,.462,.90)));c,d,l,o_=pal     # шкура, полосы, брюхо, гребень
    ps=[ell((0,.40,-.34),(.21,.155,.32),c,'Back',k=.08),ell((0,.42,.02),(.25,.17,.36),c,'Torso',k=.10),ell((0,.42,.34),(.22,.17,.26),c,'Torso2',k=.09),ell((0,.31,.0),(.20,.09,.48),l,'Torso',k=.05),cone((0,.43,.50),(0,.48,.74),.17,.14,c,'Neck2',k=.07),ell((0,.50,.86),(.165,.105,.19),c,'Head',k=.05),cone((0,.485,.96),(0,.455,1.22),.115,.07,c,'Head',k=.04),cone((0,.43,.92),(0,.415,1.18),.10,.058,l,'Head',k=.02),ell((0,.42,.62),(.14,.10,.16),o_,'Neck3',k=.05),
        cone((0,.40,-.58),(0,.33,-.96),.16,.105,c,'Tail1',k=.06),cone((0,.33,-.96),(0,.22,-1.34),.105,.06,c,'Tail4',k=.04),cone((0,.22,-1.34),(0,.13,-1.72),.06,.008,d,'Tail6',k=.03)]
    for sg in(-1,1): ps.append(ell((sg*.10,.575,.88),(.052,.042,.066),d,'Head',k=.02))
    ps+=legs(r,(.10,.07,.055,.066),(.12,.085,.06,.055,.070),c,d,d,.045);b=skin(r,ps,.024,2000);T=trimesh.Trimesh(b.v,b.f,process=False)
    H=ruff.Hide(r,b,22000);K=(.50,.92,1.24);D=hexc(d);bar=lambda q,c_:c_*.12+D*.88 if q[2]<-.5 and np.sin(q[2]*19.+abs(q[0])*5.)>.45 else c_       # чешуя рядами вдоль спины, каждый третий ряд тёмный; bar красит кольца хвоста
    top=lambda h:(h.N[:,1]>-.35)&~((h.head>.4)&((h.P[:,2]>.99)|(h.N[:,1]<.25)))
    R0=[(q,.0775*(i%2),.62,.155,1.) for i,q in enumerate(np.arange(1.62,-.06,-.105))];f=[ruff.tiers(H,R0[i::3],.150,.068,.10,COOL,K,ok=top,make=scale,face=f_,stray=.02,seed=1+i) for i,f_ in enumerate((None,None,lambda q,c_:c_*.10+D*.90))]+[
       ruff.brush(H,.130,.062,10,9,COOL,K,.10,(1.05,.92,.62),make=scale,face=bar,flare=.4,stray=.02),ruff.pants(H,.115,.052,[('FrontLower',.80,0,.8),('FrontLower',.45,.4,.8),('BackLower',.75,0,.8),('BackLower',.35,.4,.8)],COOL,K,.10,make=scale),limbs(H,.105,.052,.074,COOL,K,.02),limbs(H,.072,.036,.050,COOL,K,.02,names=('Head',),flow=(0,-.1,-1.),ok=lambda P,n:(P[:,2]>.985)&(P[:,2]<1.235)&(n[:,1]>.0))]
    f=M.join(f);sp=[]
    for i in range(14):       # гребень
        u=i/13;z=.72-1.80*u;q=ridge(r,T,z);h=.17*np.sin(np.pi*min(1,u*1.02+.10))+.045;n='Neck2' if z>.5 else 'Torso2' if z>.2 else 'Torso' if z>-.1 else 'Back' if z>-.5 else 'Tail1' if z>-.98 else 'Tail4';k_=1 if i%2 else .74;sp.append(hose(r,[q+V(0,-.03,.03),q+V(0,h*.45*k_,-.005),q+V(0,h*1.05*k_,-.10)],[.036,.026,.0015],[mix(o_,.70),o_,mix(o_,1.35)],n,6,1,1.5,up=(0,0,1),lit=.2))
    for sg in(-1,1):          # воротник
        for a,q,L in(((.125,.520,.750),(.300,.600,.590),1),((.140,.475,.740),(.325,.500,.560),1),((.130,.430,.730),(.290,.400,.570),1)): a,q=V(sg*a[0],*a[1:]),V(sg*q[0],*q[1:]);sp.append(hose(r,[a,(a+q)/2+V(0,.018,.02),q],[.040,.028,.0015],[mix(o_,.72),o_,mix(o_,1.35)],'Neck3',6,1,.62,lit=.25))
    cw=[toes(r,r.pos[r.i(n+sd)],n+sd,mix(d,1.10),0x3A2C26,.95) for n in('FF','FFB') for sd in('.L','.R')]
    th=[hose(r,[V(0,.435,1.12),V(0,.436,1.24),V(q*.034,.424,1.34)],[.014,.011,.0015],[0xB02840,0xE84A5E],'Maw',5,1) for q in(-1,1)]
    return save('varan',r,M.join(flatl([gape(r,b,(.462,.90),-.06,fur=f,teeth=((.88,.030,.009),(.74,.024,.008),(.60,.024,.008),(.45,.020,.008)),low=((.80,.024,.008),(.66,.018,.007)),line=.005),sp,gaze(r,b,(.125,.578,.92),.040,0xFFD23A,out=46,up=12,glow=.4,lid=d,frown=12,open_=34),cw,th])),clips(g,s,r,WOLF,.2),.8)
if __name__=='__main__':
    for n in sys.argv[1:] or ['salamander','varan']: print(globals()[n]())
