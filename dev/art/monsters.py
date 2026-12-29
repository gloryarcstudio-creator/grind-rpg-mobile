from maw import hinge,orb,fangs,gape,gaze;import polish as PL
from fiend import *
from make_heroes import *
import make_heroes as MH
from quads import save as qsave, eyes as qeyes, wool, tuple_mix, beast, quad, clips, WOLF, OUT
from anims import Pose, keys
import quads as QD
from fur import pelt,crest,hue,WARM,COOL,EVEN
from plush import tuft as clump_
def hum(H,sy=1,leg=1,torso=1,arm=1,wide=1,hip=1,neck=1,hunch=0):
    """другие пропорции на скелете человека"""
    P={};p=lambda n:H.pos[H.i(n)];h0=p('Body')[1]*leg
    for n in H.names:
        q=p(n).copy()
        if n[:8] in('UpperLeg','LowerLeg') or n[:4]=='Foot': q[1]*=leg;q[0]*=hip;q[2]*=leg
        elif n=='Body': q[1]*=leg
        else: q[1]=h0+(q[1]-p('Body')[1])*torso
        P[n]=q
    for sd,s in(('.L',1),('.R',-1)):
        for n in('Shoulder','UpperArm','LowerArm','Wrist'): P[n+sd][0]=s*(abs(p('UpperArm'+sd)[0])*wide+(abs(p(n+sd)[0])-abs(p('UpperArm'+sd)[0]))*(arm if n!='Shoulder' else wide))
    f=np.clip((np.array([P[n][1] for n in H.names])-h0)/max(1e-6,P['Head'][1]-h0),0,1.3)
    for n,k in zip(H.names,f):
        if n not in CH and 'Leg' not in n and 'Foot' not in n: P[n]=P[n]+V(0,0,hunch*k*k)
        P[n]=P[n]*sy
    for n in FACE: P[n]=p(n)+P['Head']-p('Head')
    r=Rig(H.names,{n:(H.names[H.par[i]] if H.par[i]>=0 else None) for i,n in enumerate(H.names)},P,{n:H.rot[i] for i,n in enumerate(H.names)});r.rs=leg*sy;return r
def rock(r,c,h,col,b,seed=1,rot=None,j=.16,em=0,sub=1,bev=.72):
    """угловатый камень"""
    rng=np.random.default_rng(seed);t=trimesh.creation.icosphere(subdivisions=sub);v=t.vertices.copy();v=np.sign(v)*np.abs(v)**bev;v/=np.abs(v).max();v*=1+(rng.random((len(v),1))-.5)*2*j;v=trimesh.convex.convex_hull(v);F=v.faces;v=v.vertices*np.array(h)
    if rot is not None: v=rot.apply(v)
    m=solid(r,v+np.array(c),F,col,b,em,12);m.fc=np.clip(m.fc*(1+(rng.random((len(F),1))-.5)*.22),0,1);return m
def hsave(n,r,m,height,st=.55,spr={}):
    m=relief(m)
    if n in PL.FOES: PL.look(m,r,n,'foe')          # сталь, золото, кожа и лёд блестят, см. polish.py
    return n,write_model(f'{OUT}/{n}.bytes',r,m,'human',height,spr,st,rootscale=r.rs)
def imphead(r,base,ember=0xFF7A2A,horn=0x2A2326,c=(0,1.66,.02),k=1.):
    """рогатая голова беса: лицо из fiend.py, рога с раскалёнными концами, шипы по темени"""
    c=np.array(c);e=lambda x,y,z:c+V(x,y,z)*k;o=grim(r,c,k,base,tuple_mix(base,.62),tuple_mix(base,1.14),ember,fire=.9)
    for s in(-1,1): o.append(rod(r,[e(s*.070,.110,.030),e(s*.130,.185,.040),e(s*.170,.280,.005),e(s*.155,.375,-.055)],[.040*k,.033*k,.021*k,.002],[horn,0x3B3134,tuple_mix(ember,.8)],'Head',6,crease=22))
    for i in range(3): o.append(rod(r,[e(0,.140-.012*i*i,.055-.075*i),e(0,.205-.016*i*i,.035-.095*i)],[.020*k,.001],horn,'Head',4))
    return o
def cracks(r,b,pts,w=.012,col=0xFF6A1E):
    o=[]
    for i in range(len(pts)-1):
        a=V(*pts[i]);c=V(*pts[i+1]);d=c-a;n=np.cross(d,[0,0,1.]);n/=np.linalg.norm(n)+1e-9;ww=w*(1-.5*i/len(pts));o.append(M(np.array([a-n*ww,a+n*ww,c+n*ww*.8,c-n*ww*.8]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.tile(hexc(col),(4,1)),wrow(r,4,b),np.ones(4),5))
    return o
def reshape(H,r,m):
    """перенос готового тела на скелет с другими пропорциями"""
    n=len(H.names);d=np.zeros((m.w.shape[1],3));d[:n]=r.pos[:n]-H.pos;m.v=m.v+m.w@d;return m
def imp(H,S):
    import brawn,gaunt,smithy as FG
    r=hum(H,.88,.86,.95,1.12,1.12,1.1,1,.10);ash=0x5E565C;emb=0xFF7A2A;b=brawn.grow(H,r,gaunt.imp(H),1.04,1.04,1.0);hy=r.pos[r.i('Head')]+V(0,.09,.015);r=jaw(r,hy,1.18,-.066,.020)
    pads=[]
    for sd,s in(('.L',1),('.R',-1)): p=r.pos[r.i('UpperArm'+sd)];pads+=FG.spaulder(r,p+V(s*.03,.050,0),(.125,.080,.125),0x4A4146,0x8A4A26,'Shoulder'+sd,E(0,0,-s*16),5)+[FG.thorn(r,p+V(s*.02,.10,q),V(s*.30,1,q*3),.17,.026,[0x2A2326,0x5A4A48,0xFF9A3A],'Shoulder'+sd,(s*.10,0,0)) for q in(-.05,.05)]
    b=[b]+gaunt.imptail(r,0x4A434A,emb)
    g,z,x,bn=hand('.R');g=r.pos[r.i('Wrist.R')]+(g-H.pos[H.i('Wrist.R')])*1.04;p=lambda q,s=0,y=0:g+z*q+x*s+V(0,y,0);club=FG.club(r,p,bn,[(-.21,.012),(-.18,.024),(.0,.023),(.20,.030),(.42,.050),(.56,.064),(.645,.044),(.665,.006)],[0x2A1C16,0x553A2C,0x7A5640],0x4A4146,((.235,.018),));rng=np.random.default_rng(2)
    for i in range(9): q=.26+.034*i;t=i*2.4;d=x*np.cos(t)+V(0,1,0)*np.sin(t);c=p(q)+d*(.03+.03*(q-.2)/.35);th=FG.thorn(r,c-d*.012,d,.080,.017,[0x8A7A68,0xD8CBB4,0xF4EBD8] if i%2 else [0xD8481A,emb,0xFFD98A],bn,n=5);th.em[:]=0 if i%2 else 1;club.append(th)
    return r,M.join([b,imphead(r,ash,c=hy,k=1.18),pads,club]),1.85,springs(False,True,.2)
def imp_archer(H,S):
    r=hum(H,.9,.9,.95,1.05,1.0,1.,1,.07);h=S['h'];emb=0xFF7A2A;ash=0x6A5F66
    import brawn,gaunt
    b=brawn.grow(H,r,gaunt.imp_archer(H),.97,.96,.94);hy=r.pos[r.i('Head')]+V(0,.10,.015);r=jaw(r,hy,1.08,-.066,.020);ey=grim(r,hy,1.08,0x5A4E58,0x342A32,0x6A5C66,emb,fire=.95)
    import hoods;ey.append(hoods.blaze(r,hy,1.08))
    for s in(-1,1): ey.append(rod(r,[hy+V(s*.085,.100,.045),hy+V(s*.165,.150,.050),hy+V(s*.215,.250,.020),hy+V(s*.205,.350,-.030)],[.040,.033,.021,.002],[0x2A2326,0x3B3134,emb],'Head',6,crease=22))
    r=strung(r,'.L');bw=bow(r,0x2E2529,emb)
    qv=quiver(H,at=(.03,1.24,-.19),col=0x2E2529,feather=emb)
    for q in qv: reshape(H,r,q)
    mant=cape(H,0x5A2420,0x2E1716,0x2A1414,top=1.46,bot=.86,w0=.16,w1=.27,jag=.12,wrap=.09,z1=-.22,rows=6,seed=8);reshape(H,r,mant)
    return r,M.join(flatl([b,ey,bw,qv,mant])),1.8,springs(True)
def spirit(H,S):
    r=hum(H,1.05,1.05,1.05,1.05,1.,1.,1,.03);h=S['h'];ic=0xB4ECFF;dk=0x35648C
    hd=reshape(H,r,h.get({'Head'},{SK:0x0E1E30,'DarkBrown':0x2A4F8A,'Black':0x0E1E30,'White':0x0E1E30,'Brown':0x0E1E30},HD,skip=('White',)));hy=r.pos[r.i('Head')]+V(0,.10,.01);fc=hy+V(0,.002,.040);r=jaw(r,fc,.86,-.066,.020);o=[hd,grim(r,fc,.86,0x8CC4EA,0x3A6EA6,0xC4E8FA,0xD8F6FF,ear=0,nose=.8,lip=0x12263E,throat=0x9FE8FF,glow=.85,tris=560,fire=1.,tooth=0xE8FAFF,teeth=((.93,.020,.008),(.74,.030,.010),(.52,.018,.008)),low=((.86,.018,.008),(.62,.026,.009),(.40,.016,.008))),rod(r,[r.pos[r.i('Neck')]+V(0,-.05,-.005),r.pos[r.i('Head')]+V(0,.02,.0)],[.062,.052],0x1F3E64,'Neck',7)]
    hy2=hy+V(0,.1,.0)
    for i in range(5): q=np.pi/2+(i-2)*.7;o.append(crystal(r,hy2+V(.11*np.cos(q),.03,.11*np.sin(q)-.02),V(np.cos(q)*.35,1,np.sin(q)*.3),.27-.045*abs(i-2),.034,(ic,0x7CCBF6)[i%2],'Head',6,em=.5))
    for q,l in((-.9,.12),(.9,.12),(-2.2,.10),(2.2,.10)): o.append(crystal(r,hy2+V(.125*np.sin(q),.0,.125*np.cos(q)-.02),V(np.sin(q)*.6,1,np.cos(q)*.4),l,.020,0xDDF7FF,'Head',5,em=.4))
    import brawn,gaunt
    o.append(brawn.grow(H,r,gaunt.spirit(H),1.06,1.04))
    for bn,p in dict(Cape1=(0,.86,-.02),Cape2=(0,.62,-.06),Cape3=(0,.32,-.16)).items(): i=r.i(bn);r.pos[i]=V(*p);r.par[i]=0 if bn=='Cape1' else r.i('Cape1' if bn=='Cape2' else 'Cape2')
    sp={'Cape1':((0,-.24,-.04),(40,6,.5,35)),'Cape2':((0,-.3,-.1),(24,5,.6,45)),'Cape3':((0,-.3,-.06),(16,4,.6,55))};return r,M.join(o),2.0,sp
def golem(H,S):
    r=hum(H,1.62,.72,1.08,1.28,1.85,1.75,1,.16);h=r.pos[r.i('Head')]+V(0,.12,.10);r=hinge(r,Maw=('Head',h+V(0,-.075,-.06)));g1=0x7E5C44;g2=0x5A4032;g3=0x9C7454;L=0xFFA63A;o=[];p=lambda n:r.pos[r.i(n)];from dress import robe
    import giants as G_;by={};face={};tooth=[]
    def rc(c,h,col,b,sd,rot=None,**k):
        big=not k.get('em') and b not in('Head','Maw');
        if b in('Head','Maw') and not k.get('em'): (tooth if col==0xCFC4B4 else face.setdefault(b,[])).append((c,h,sd,rot));return
        m=G_.lump(r,c,h,col,b,sd,rot,k.get('em',0));o.append(m)
        if big: by.setdefault(b,[]).append(m)
    c=p('Chest');rc(c+V(0,.02,.02),(.50,.36,.36),g1,'Chest',1,E(8,0,0));[o.append(crystal(r,c+V(0,-.03,.24)+V(np.cos(q)*u,np.sin(q)*u,0),V(np.cos(q)*u*3.2,np.sin(q)*u*3.2,1),z,.060,k,'Chest',6,em=.9,mid=.6)) for q,u,z,k in((0,0,.24,0xFFE08A),(.5,.075,.19,L),(1.6,.075,.18,0xFFC050),(2.7,.078,.19,L),(3.8,.075,.18,0xFFC050),(4.9,.075,.19,L),(5.7,.080,.15,0xFFC050))];rc(c+V(-.29,.05,.27),(.19,.24,.13),g3,'Chest',2,E(0,-18,8));rc(c+V(.29,.05,.27),(.19,.24,.13),g2,'Chest',3,E(0,18,-8));rc(c+V(0,.21,.28),(.24,.11,.12),g3,'Chest',4);rc(c+V(0,-.24,.25),(.24,.10,.12),g2,'Chest',5)
    rc(c+V(0,.22,-.16),(.40,.26,.28),g2,'Chest',6);t=p('Abdomen');rc(t+V(0,.02,.03),(.31,.20,.25),g2,'Abdomen',7);rc(p('Body')+V(0,.05,.03),(.38,.19,.28),g1,'Body',8);rc(t+V(0,.13,.10),(.15,.13,.12),L,'Torso',42,em=1);rc(t+V(0,.17,-.03),(.29,.17,.22),g1,'Torso',101);rc(t+V(0,.31,-.05),(.25,.13,.19),g2,'Torso',103)
    # голова: тяжёлые брови, щели глаз с белым жаром, скулы, а за каменной челюстью видна лава
    rc(h+V(0,.03,0),(.21,.19,.21),g1,'Head',9,sub=2,j=.08);rc(h+V(0,.12,.07),(.22,.06,.15),g2,'Head',10);rc(h+V(0,-.085,.09),(.125,.055,.105),L,'Head',45,em=1);rc(h+V(0,.0,.205),(.040,.055,.045),g3,'Head',46)
    rc(h+V(0,-.055,.175),(.150,.032,.062),g3,'Head',47,j=.10);rc(h+V(0,-.165,.07),(.175,.070,.165),g3,'Maw',11);rc(h+V(0,-.215,.17),(.095,.045,.070),g1,'Maw',48)
    for s in(-1,1):
        rc(h+V(s*.115,.095,.185),(.115,.034,.060),g2,'Head',49+s,E(0,s*14,s*17),j=.09);rc(h+V(s*.092,.032,.200),(.058,.030,.036),L,'Head',12+s,E(0,s*8,s*10),em=1);rc(h+V(s*.086,.031,.230),(.022,.015,.014),0xFFF3C4,'Head',52+s,em=1);rc(h+V(s*.155,-.035,.12),(.060,.065,.085),g1,'Head',55+s)
        for x,z,t in((.045,.215,.030),(.105,.185,.042)): rc(h+V(s*x,-.100+.02*(t>.04),z),(.024,t,.022),0xCFC4B4,'Maw',58+s+int(x*100),j=.10)
        rc(h+V(s*.075,-.095,.225),(.020,.032,.020),0xCFC4B4,'Head',66+s,j=.10)
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);rc(a+V(s*.04,.08,0),(.31,.26,.31),g3 if s>0 else g1,'Shoulder'+sd,14+s,E(0,0,-s*14));rc((a+e)/2+V(s*.08,0,0),(.20,.15,.16),g2,'UpperArm'+sd,17+s);rc(e,(.12,.11,.12),L,'LowerArm'+sd,43+s,em=1);rc((e+w)/2+V(s*.06,0,0),(.28,.20,.22),g1,'LowerArm'+sd,20+s);rc(w+V(s*.22,-.02,0),(.23,.21,.25),g3,'Wrist'+sd,23+s)
        for k in range(3): rc(w+V(s*.42,-.06,-.14+.14*k),(.085,.10,.062),g2,'Wrist'+sd,26+k+s)
        u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd);rc((u+l)/2+V(0,.02,0),(.20,.26,.21),g2,'UpperLeg'+sd,30+s);rc((l+f)/2+V(0,.02,0),(.23,.27,.23),g1,'LowerLeg'+sd,33+s);rc(l+V(0,.02,.03),(.15,.13,.15),g3,'LowerLeg'+sd,92+s);rc(u+V(s*.02,.04,0),(.17,.15,.17),g3,'UpperLeg'+sd,95+s);rc(f+V(0,.13,.0),(.15,.12,.15),g2,'Foot'+sd,98+s);rc(f+V(0,.045,.08),(.24,.10,.31),g3,'Foot'+sd,36+s)
    o+=G_.visage(r,h,face,tooth,g1,g3)
    # трещины с жаром от сердца по груди, на плечах вырезанные знаки, на кулаках и голенях трещины
    rng=np.random.default_rng(6);moss=[];C_=by['Chest'];J=G_.jag
    moss+=G_.cracks(r,C_,'Chest',c+V(0,.0,.0),(0,0,1),[J(rng,(.17*np.cos(a),.17*np.sin(a)),(q*np.cos(a+.2),q*np.sin(a+.2))) for a,q in((.35,.46),(-.45,.44),(2.8,.46),(3.6,.42),(1.25,.36),(1.95,.34),(-1.3,.34),(-1.9,.33))],1.,.030)
    from stones import SIGNS
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);moss+=G_.cracks(r,by['Shoulder'+sd],'Shoulder'+sd,a+V(s*.06,.06,0),(s*.45,.1,1),SIGNS[2 if s>0 else 0],.36,.034)
        moss+=G_.cracks(r,by['LowerArm'+sd],'LowerArm'+sd,(e+w)/2+V(s*.06,0,0),(s*.2,0,1),[J(rng,(-.16,-.10),(.14,.12)),J(rng,(-.02,.02),(.10,-.12),3)],1.,.024)
        l=(p('LowerLeg'+sd)+p('Foot'+sd))/2;moss+=G_.cracks(r,by['LowerLeg'+sd],'LowerLeg'+sd,l,(0,0,1),[J(rng,(-.08,.20),(.05,-.16)),J(rng,(.0,.04),(.13,.12),3)],1.,.024)
        q=G_.mossy(r,by['Shoulder'+sd],'Shoulder'+sd,9+s,150,.13,5);moss+=[q]
        for k in range(5): z=k*1.3+s;moss.append(G_.stone(r,e+V(np.cos(z)*.15,np.sin(z)*.13,np.sin(z*2.1)*.10),(.055,.045,.050),(g1,g2,g3)[k%3],'LowerArm'+sd,80+k+3*s,None,9))
    moss+=[G_.mossy(r,C_,'Chest',21,230,.16,7),G_.mossy(r,by['Body']+by['Abdomen'],'Body',23,60,.09,4)]
    # друза на загривке и деревце на левом плече
    for x,z,L_,q in((-.24,-.26,.42,.080),(-.08,-.30,.56,.095),(.09,-.27,.40,.075),(-.17,-.17,.26,.055),(.02,-.20,.28,.050)): moss.append(crystal(r,c+V(x,.33,z),V(x*1.1,1,-.50+z*.3),L_,q,0xFFC86A if q>.07 else 0xFFE0A0,'Chest',6,em=.75,mid=.55))
    moss+=G_.sapling(r,p('UpperArm.L')+V(.10,.31,-.04),'Shoulder.L',1.35)
    return r,M.join(o+moss),3.05,{}
def furcol(m,lo,hi,c0,k=.5):
    y=m.v[m.f].mean(1)[:,1];t=np.clip((y-lo)/(hi-lo),0,1)[:,None];m.fc=m.fc*(1-k*(1-t))+hexc(c0)*k*(1-t);return m
def yeti(H,S):
    r=hum(H,1.34,.78,1.05,1.30,1.45,1.35,1,.17);h=r.pos[r.i('Head')]+V(0,.09,.06);r=hinge(r,True,Maw=('Head',h+V(0,-.095,.05)));w=0x9C88E4;sk_=0x3A3A80;sk2=0x5C5CB4;p=lambda n:r.pos[r.i(n)];c=p('Chest');ps=[ell(c+V(0,-.02,.0),(.40,.34,.31),w,'Chest',k=.12),ell(p('Torso')+V(0,-.04,.03),(.33,.30,.28),w,'Torso',k=.12),ell(p('Body')+V(0,.08,.0),(.31,.24,.27),w,'Body',k=.12),ell(p('Torso')+V(0,-.06,.17),(.20,.25,.17),0xE4EEF6,'Torso',k=.06),ell(c+V(0,.18,-.10),(.34,.22,.24),w,'Chest',k=.12)]
    ps+=[ell(h,(.19,.20,.18),w,'Head',k=.07),ell(h+V(0,-.02,.12),(.14,.140,.09),sk_,'Head',k=.03),ell(h+V(0,.095,.165),(.145,.038,.065),w,'Head',k=.03),ell(h+V(0,-.095,.140),(.130,.085,.095),sk2,'Head',k=.03),ell(h+V(0,.0,.215),(.040,.032,.030),0x1F2A50,'Head',k=.01)]
    for sd,s in(('.L',1),('.R',-1)):
        a,e,wr=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        ps+=[ell(a+V(0,.02,0),(.22,.21,.22),w,'Shoulder'+sd,k=.1),cone(a,e,.17,.14,w,'UpperArm'+sd,k=.08),cone(e,wr,.15,.15,w,'LowerArm'+sd,k=.08),ell(wr+V(s*.13,-.01,0),(.15,.10,.13),sk_,'Wrist'+sd,k=.03),cone(u+V(0,.04,0),l,.20,.15,w,'UpperLeg'+sd,k=.08),cone(l,f+V(0,.08,0),.155,.13,w,'LowerLeg'+sd,k=.06),ell(f+V(0,.03,.08),(.13,.085,.21),sk_,'Foot'+sd,k=.03)]
        for k in range(4): ps.append(cone(wr+V(s*.2,-.02,-.09+.06*k),wr+V(s*.33,-.07,-.10+.066*k),.04,.03,sk_,'Wrist'+sd,k=.02))
    b=furcol(sculpt(r,ps,.04,2300,noise=.006,nf=12,crease=32),.1,1.6,0x6250B4,.45);o=[]
    def fl(b_,q,u):       # грудь и спина вниз, руки к кисти, голова назад и в стороны
        s=1 if q[0]>0 else -1
        if 'Arm' in b_ or 'Wrist' in b_: return V(s*.8,-.75,-.05)
        if 'Shoulder' in b_: return V(s*.7,-.8,-.1)
        if b_=='Head': return V(q[0]*5,.35 if u[2]>.2 else -.4,-1.)
        return V(q[0]*.4,-1,0)
    def coat(q,b_,u,c_):      # спина и лапы тёмно-синие, загривок и брюхо в снегу
        if b_=='Torso' and q[2]>.10: return hexc(0xF2F7FB)
        back=np.clip(.55-u[2]*.55,0,1)*(1-.75*np.clip((q[1]-1.30)/.25,0,1));limb=.75*np.clip((1.05-q[1])/.6,0,1) if 'Leg' in b_ or 'Arm' in b_ else 0.;t=min(.92,max(back,limb));return c_*(1-t)*1.06+hexc(0x4C3696)*t
    fur=(pelt(r,b,.27,.26,.15,.36,COOL,calm=0.,piece=clump_,skip=('Foot','Wrist'),short={'Head':.62,'LowerArm':1.05,'LowerLeg':.8},long={'Shoulder':1.2,'Chest':1.15},ok=lambda q,b_,u:not(b_=='Head' and q[2]>h[2]+.06 and q[1]<h[1]+.10) and not(b_=='Torso' and q[2]>.22 and abs(q[0])<.14),flow=fl,under=.62,k=(.42,.98,1.42),n=14000,paint=coat))
    q=b.v[b.f].mean(1);dim=np.where((q[:,2]<.02)&(q[:,1]<1.2),.62,1.)[:,None];b.fc=b.fc*dim;b.cc=None if b.cc is None else b.cc*dim[:,None] # просветы на пояснице прячем в тень
    o+=[gape(r,b,(h[1]-.095,h[2]+.05),.20,fur=fur,teeth=((.88,.022,.012),(.72,.034,.013),(.45,.024,.011)),low=((.62,.085,.019),(.85,.022,.012),(.36,.026,.011)),line=.008,skin=0x7A3444),gaze(r,b,h+V(.066,.030,.19),.037,0x7FE6FF,out=14,up=4,sink=.45,glow=.7,lid=0x1F2A50,frown=30,open_=22,pupil=(17,21))]+[rod(r,[h+V(s*.018,.046,.222),h+V(s*.070,.070,.226),h+V(s*.140,.118,.165)],[.024,.038,.012],0xF2F7FB,'Head',6,crease=40) for s in(-1,1)]
    for s in(-1,1):
        o.append(rod(r,[h+V(s*.14,.12,.0),h+V(s*.27,.15,.02),h+V(s*.33,.27,.04),h+V(s*.29,.40,.03)],[.066,.058,.038,.003],[0x2B3350,0x46537A,0xBFE6FF],'Head',8,crease=20));[o.append(rod(r,[h+V(s*q[0],q[1],q[2])-V(0,.014,0),h+V(s*q[0],q[1],q[2])+V(0,.014,0)],[q[3]]*2,0x9FE4FF,'Head',8,crease=20)) for q in((.205,.137,.012,.066),(.300,.215,.030,.054))]
        wr=p('Wrist'+('.L' if s>0 else '.R'))
        for k in range(4): o.append(rod(r,[wr+V(s*.32,-.065,-.10+.066*k),wr+V(s*.41,-.12,-.105+.07*k)],[.030,.001],0xCFF2FF,'Wrist'+('.L' if s>0 else '.R'),5))
    # лёд: гребень на загривке, друзы на плечах и предплечьях, сосульки в бороде
    ic=(0x8FE0FF,0xC4F2FF,0x6CC8F4);k=0
    for x,y,z,L_,q in((0,.30,-.24,.34,.070),(.10,.27,-.25,.25,.055),(-.11,.28,-.24,.27,.055),(.03,.12,-.31,.24,.052),(-.09,.06,-.31,.18,.042),(.12,.04,-.30,.17,.040),(0,-.10,-.30,.16,.040)): o.append(crystal(r,c+V(x,y-.03,z+.04),V(x*1.6,.95,-.75),L_,q,ic[k%3],'Chest',6,em=.45));k+=1
    for sd,s in(('.L',1),('.R',-1)):
        a,e,wr=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd)
        for x,y,z,L_,q in((.04,.17,-.03,.24,.055),(.13,.12,.05,.18,.044),(.12,.12,-.12,.17,.042),(-.03,.17,.08,.14,.036)): o.append(crystal(r,a+V(s*x,y-.02,z),V(s*(.35+x*3),1,z*2.5),L_,q,ic[k%3],'Shoulder'+sd,6,em=.45));k+=1
        for u,z,L_,q in((.35,-.10,.17,.040),(.60,-.11,.21,.046),(.82,-.09,.15,.036)): m_=e*(1-u)+wr*u;o.append(crystal(r,m_+V(s*.05,.08,z*.6),V(s*.45,.55,-.8),L_,q,ic[k%3],'LowerArm'+sd,5,em=.45));k+=1
    for x,L_ in((0,.17),(.045,.13),(-.045,.14),(.088,.10),(-.088,.09)): o.append(crystal(r,h+V(x,-.150,.185-abs(x)*.4),V(x*.6,-1,.12),L_,.022,ic[k%3],'Maw',5,em=.35));k+=1
    return r,M.join(o),2.55,{}
def frost(H,S):
    r=hum(H,1.6,1.,1.02,1.08,1.28,1.12,1,.04);m=S['m'];nv=0x22355A;ic=0x9FE8FF;st=0x5B7FA8
    import rogues;b=reshape(H,r,rogues.frostlord(H));p=lambda n:r.pos[r.i(n)];h=p('Head')+V(0,.13,.02);o=[b]
    r=jaw(r,h,1.5,-.060,.040);e=lambda x,y,z:h+V(x,y,z)
    o.append(sculpt(r,[ell(h,(.17,.2,.18),0x2C4266,'Head',k=.03),ell(h+V(0,.105,.125),(.17,.045,.075),st,'Head',k=.03),cone(e(0,.125,.185),e(0,.030,.222),.026,.012,st,'Head',k=.015),ell(h+V(.142,-.055,.075),(.034,.120,.080),st,'Head',k=.03),ell(h+V(-.142,-.055,.075),(.034,.120,.080),st,'Head',k=.03),ell(e(0,-.030,.150),(.112,.120,.110),0x0D1626,'Head',k=.012,sub=True)],.022,900))
    # лицо старого великана: ледяная кожа, тяжёлые брови, скулы и пасть с зубами-сосульками
    sk_=0x7FAEDA;s2=0x4A78AA;s3=0xA9D2F0;ps=[ell(e(0,.010,.060),(.122,.120,.105),sk_,'Head',k=.03),ell(e(0,-.090,.085),(.098,.072,.090),sk_,'Head',k=.04),cone(e(0,.040,.165),e(0,-.032,.205),.018,.026,s3,'Head',k=.018)]
    for s in(-1,1): ps+=[cone(e(s*.108,.062,.120),e(s*.016,.030,.172),.028,.026,s2,'Head',k=.02),ell(e(s*.080,-.030,.120),(.036,.026,.040),s3,'Head',k=.025),ell(e(s*.054,.008,.178),(.034,.024,.026),s2,'Head',k=.012,sub=True)]
    fc=sculpt(r,ps,.017,900,crease=36)
    o+=[gape(r,fc,(h[1]-.082,h[2]+.045),.03,teeth=((.94,.026,.011),(.76,.040,.013),(.56,.030,.012),(.38,.020,.010)),low=((.86,.026,.011),(.64,.036,.012),(.44,.022,.010)),lip=0x16243C,skin=0x2C5A8C,tongue=0x86B8E0,tooth=0xE8FAFF,line=.005,glow=.30,arch=.40),gaze(r,fc,e(.054,.010,.170),.034,0x8FF0FF,out=16,up=2,sink=.30,glow=1.,lid=s2,frown=28,open_=24,pupil=(9,22))]
    for s in(-1,1): o.append(rod(r,[e(s*.012,.040,.196),e(s*.050,.058,.194),e(s*.100,.086,.160),e(s*.150,.128,.120)],[.012,.022,.018,.001],0xDDF1FF,'Head',5,crease=30))      # седые брови вразлёт
    for i in range(7): q=np.pi/2+(i-3)*.60;hh=.62-.10*abs(i-3);o.append(crystal(r,h+V(np.cos(q)*.15,.13,np.sin(q)*.15-.01),V(np.cos(q)*.42,1,np.sin(q)*.25-.12),hh,.055,ic if i%2 else 0xDDF8FF,'Head',5,em=.75,mid=.25))
    import giants as G_
    o+=G_.beard(r,h)
    # обруч короны с камнями
    q=np.linspace(0,2*np.pi,19);o.append(rod(r,[h+V(np.cos(x)*.168,.118+.012*np.sin(x*3),np.sin(x)*.182-.004) for x in q],[.024]*19,0x7FA6D0,'Head',5))
    for i in range(7): x=np.pi/2+(i-3)*.46;o.append(crystal(r,h+V(np.cos(x)*.180,.118,np.sin(x)*.196-.004),V(np.cos(x),0,np.sin(x)),.034,.020 if i-3 else .030,0xE8FBFF,'Head',6,em=.9,mid=.4))
    for sd,s in(('.L',1),('.R',-1)):
        a=p('UpperArm'+sd);o+=G_.pauldron(r,a+V(s*.01,.02,0),s,'Shoulder'+sd,ic,st,3+s)
        for k in range(4): o.append(crystal(r,a+V(s*(.0+.075*k),.18-.025*k,-.08+.05*(k%2)),V(s*(.25+.28*k),1,-.25),.52-.09*k,.07,ic,'Shoulder'+sd,5,em=.6,mid=.25))
        w=p('Wrist'+sd);e=p('LowerArm'+sd);o.append(rod(r,[e+V(s*.06,0,0),e+V(s*.14,0,0),w-V(s*.02,0,0)],[.10,.125,.10],st,'LowerArm'+sd,8));o.append(crystal(r,e+V(s*.12,.06,0),V(-s*.5,1,0),.24,.045,ic,'LowerArm'+sd,5,em=.6));o+=G_.cuff(r,e+V(s*.055,0,0),V(-s,0,0),.105,'LowerArm'+sd,7+s)+G_.cuff(r,w-V(s*.035,0,0),V(s,0,0),.108,'LowerArm'+sd,17+s)
        for u in(.35,.68): q=e+(w-e)*u;o.append(rod(r,[q-V(s*.020,0,0),q+V(s*.020,0,0)],[.127,.127],0x9FD6F2,'LowerArm'+sd,8,em=.12))
    sk=robe(H,0x28416E,ic,(0xDFF6FF,0x5FA4DC),top=1.06,bot=.16,r0=.18,r1=.335,seed=9,inner=0x101B30,dz=.88,front=.25,k=9,teeth=22);cp=cape(H,0x1B2F57,0x9FD6F2,0x0F1B33,bot=.06,w0=.21,w1=.44,jag=.16,seed=12,rows=11,z1=-.34,sign='snow',sc=(0xDFF6FF,0x9FD6F2),sy=.36,sk=.175);o+=[reshape(H,r,sk),reshape(H,r,cp)]
    fur=sculpt(r,[ell(p('Chest')+V(.27*np.cos(q),.16+.03*np.sin(q*4),-.03+.21*np.sin(q)),(.12,.10,.11),0xEAF2FA if i%2 else 0xC6D8E8,'Chest',k=.05) for i,q in enumerate(np.linspace(0,2*np.pi,14)[:-1])],.036,520,noise=.014,nf=16);from dress import ruff;o.append(ruff(r,fur,.13,.30,.36,COOL,seed=6))
    c=p('Chest');o+=G_.breast(r,c,ic,b);o+=[reshape(H,r,q) for q in G_.tabard(H,sk,1.0,.36,.080,.125,0x3A5F9C,0x9FD6F2,0xDFF6FF)]
    import smithy as FG;g=p('Wrist.R')+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*1.5;q,z,x,bn=FG.frame(r,'.R',hand,g)
    o+=FG.haft(r,q,bn,-.47,.95,.036,[0x111C33,0x1B2946,0x35507E],metal=0x7FA6D0,bands=((.60,.022),(.34,.014)),wrap=(-.16,.18,0x0F1830,0x2B4470))+[crystal(r,q(-.45),-z,.22,.05,ic,bn,5)]
    for s_,L in((1,.60),(-1,.42)):
        o.append(FG.bit(r,q,bn,s_,.02,L,.40 if s_>0 else .30,0x4E9FD4,0xBCE4F8,0x9FDCF8,(),.30,.93,(.10,.22),.035,.062))
        for k in(-1,1): o.append(crystal(r,q(.93+k*.12,s_*.05,0),x*s_*1.+z*k*.9,.34*L/.6,.045,0xA8E6FF,bn,5,em=.45,mid=.35))
    for y in(-1,1): o.append(crystal(r,q(.93,0,y*.045),V(0,y,0),.06,.055,0xE8FBFF,bn,6,em=.9,mid=.3))
    o.append(crystal(r,q(1.0),z,.55,.075,0xE8FBFF,bn,5,em=.8));return r,M.join(o),3.35,springs2()
def springs2(): return {'Cape1':((0,-.46,-.08),(46,9,1.2,30)),'Cape2':((0,-.52,-.06),(26,7,1.6,40)),'Cape3':((0,-.58,-.02),(18,6,1.6,45))}
def one2(n):
    H,S=load();r,m,h,sp=globals()[n](H,S);return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    L=sys.argv[1:] or ['imp','imp_archer','golem','yeti','frost']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one2,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
