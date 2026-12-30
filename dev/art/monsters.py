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
    m,cast=m if isinstance(m,tuple) else (m,[])      # отлитое по формулам уже со своим светом: его не трогаем
    if m is not None: m=relief(m)
    if m is not None and n in PL.FOES: PL.look(m,r,n,'foe')          # сталь, золото, кожа и лёд блестят, см. polish.py
    if cast: m=M.join(([] if m is None else [m])+cast)
    return n,write_model(f'{OUT}/{n}.bytes',r,m,'human',height,spr,st,rootscale=r.rs)
def cracks(r,b,pts,w=.012,col=0xFF6A1E):
    o=[]
    for i in range(len(pts)-1):
        a=V(*pts[i]);c=V(*pts[i+1]);d=c-a;n=np.cross(d,[0,0,1.]);n/=np.linalg.norm(n)+1e-9;ww=w*(1-.5*i/len(pts));o.append(M(np.array([a-n*ww,a+n*ww,c+n*ww*.8,c-n*ww*.8]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.tile(hexc(col),(4,1)),wrow(r,4,b),np.ones(4),5))
    return o
def reshape(H,r,m):
    """перенос готового тела на скелет с другими пропорциями"""
    n=len(H.names);d=np.zeros((m.w.shape[1],3));d[:n]=r.pos[:n]-H.pos;m.v=m.v+m.w@d;return m
def imp(H,S):
    """пепельник: рогатая морда с трещинами жара, тлеющая дубина, огонь на хвосте (вещи в ashlings.py)"""
    import brawn,gaunt,ashlings as AL
    r=hum(H,.88,.86,.95,1.12,1.12,1.1,1,.10);b=brawn.grow(H,r,gaunt.imp(H),1.04,1.04,1.0);h=r.pos[r.i('Head')]+V(0,.09,.015);r=jaw(r,h,1.18,-.066,.020)
    g,z,x,bn=hand('.R');g=r.pos[r.i('Wrist.R')]+(g-H.pos[H.i('Wrist.R')])*1.04;tail=gaunt.imptail(r,0x4A434A);e=AL.imp(r,h,g,z,x,bn,lambda n:r.pos[r.i(n)],gaunt.TAILEND(r))
    return r,(M.join(flatl([b,tail,e])),AL.pour()),1.85,springs(False,True,.2)
def imp_archer(H,S):
    """пепельный стрелок: огненный гребень, лук из рога, тлеющие стрелы"""
    import brawn,gaunt,capes,ashlings as AL
    r=hum(H,.9,.9,.95,1.05,1.0,1.,1,.07);b=brawn.grow(H,r,gaunt.imp_archer(H),.97,.96,.94);h=r.pos[r.i('Head')]+V(0,.10,.015);r=jaw(r,h,1.08,-.066,.020);r=strung(r,'.L');e=AL.imp_archer(H,r,h)
    AL.put(lambda:reshape(H,r,capes.quiver(H,(.03,1.27,-.235),-28,'klyk',AL.RF.QUIV['ember'])));AL.put(lambda:reshape(H,r,capes.mantle(H,0x7E2A22,0xE8862E,0x2A1214,top=1.46,bot=.86,w0=.16,w1=.27,jag=.13,wrap=.09,z1=-.22,seed=8,cord=0xE8A048,tris=1900)))
    return r,(M.join(flatl([b,e,AL.RF.cord(r,'.L')])),AL.pour()),1.8,springs(True)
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
    r=hum(H,1.62,.72,1.08,1.28,1.85,1.75,1,.16);h=r.pos[r.i('Head')]+V(0,.12,.10);r=hinge(r,Maw=('Head',h+V(0,-.075,-.06)));import colossi
    return r,(None,colossi.golem(r,lambda n:r.pos[r.i(n)],h)),3.05,{}
def furcol(m,lo,hi,c0,k=.5):
    y=m.v[m.f].mean(1)[:,1];t=np.clip((y-lo)/(hi-lo),0,1)[:,None];m.fc=m.fc*(1-k*(1-t))+hexc(c0)*k*(1-t);return m
def yeti(H,S):
    """йети: гибкое тело в прядях шерсти, морда, рога, лапы и лёд отлиты (snowbeast.py)"""
    import snowbeast as SB
    r=hum(H,1.34,.78,1.05,1.30,1.45,1.35,1,.17);h=r.pos[r.i('Head')]+V(0,.09,.06);r=hinge(r,True,Maw=('Head',h+V(0,-.095,.05)));w=0x8E78E0;p=lambda n:r.pos[r.i(n)];c=p('Chest');ps=[ell(c+V(0,-.02,.0),(.40,.34,.31),w,'Chest',k=.12),ell(p('Torso')+V(0,-.04,.03),(.33,.30,.28),w,'Torso',k=.12),ell(p('Body')+V(0,.08,.0),(.31,.24,.27),w,'Body',k=.12),ell(p('Torso')+V(0,-.06,.17),(.20,.25,.17),0xE4EEF6,'Torso',k=.06),ell(c+V(0,.18,-.10),(.34,.22,.24),w,'Chest',k=.12)]
    ps+=[ell(h+V(0,.03,-.02),(.19,.19,.17),w,'Head',k=.07)]
    for sd,s in(('.L',1),('.R',-1)):
        a,e,wr=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        ps+=[ell(a+V(0,.02,0),(.22,.21,.22),w,'Shoulder'+sd,k=.1),cone(a,e,.17,.14,w,'UpperArm'+sd,k=.08),cone(e,wr,.15,.12,w,'LowerArm'+sd,k=.08),cone(u+V(0,.04,0),l,.20,.15,w,'UpperLeg'+sd,k=.08),cone(l,f+V(0,.10,0),.155,.125,w,'LowerLeg'+sd,k=.06)]
    b=furcol(sculpt(r,ps,.04,1900,noise=.006,nf=12,crease=32),.1,1.6,0x4E3AA2,.45)
    def fl(b_,q,u):       # грудь и спина вниз, руки к кисти, голова назад и в стороны
        s=1 if q[0]>0 else -1
        if 'Arm' in b_ or 'Wrist' in b_: return V(s*.8,-.75,-.05)
        if 'Shoulder' in b_: return V(s*.7,-.8,-.1)
        if b_=='Head': return V(q[0]*5,.35 if u[2]>.2 else -.4,-1.)
        return V(q[0]*.4,-1,0)
    fur=SB.coat(r,b,h,fl);q=b.v[b.f].mean(1);dim=np.where((q[:,2]<.02)&(q[:,1]<1.2),.62,1.)[:,None];b.fc=b.fc*dim;b.cc=None if b.cc is None else b.cc*dim[:,None] # просветы на пояснице прячем в тень
    o=[b,fur]+eyes_at(r,h+V(.0690,.0300,.1900)*1.10,.0400,0x7FE6FF,out=12,up=3,glow=.85,lid=0x2C3074,frown=26,open_=22,pupil=(12,21),white=0xD8F4FF);SB.yeti(r,h,p);return r,(M.join(o),SB.ST.pour()),2.55,{}
def frost(H,S):
    r=hum(H,1.6,1.,1.02,1.08,1.28,1.12,1,.04);m=S['m'];nv=0x22355A;ic=0x9FE8FF;st=0x5B7FA8
    import rogues;b=reshape(H,r,rogues.frostlord(H));p=lambda n:r.pos[r.i(n)];h=p('Head')+V(0,.13,.02);o=[b]
    r=jaw(r,h,1.5,-.060,.040);e=lambda x,y,z:h+V(x,y,z)
    o.append(sculpt(r,[ell(h,(.17,.2,.18),0x6FA2D0,'Head',k=.03),cone(e(0,.125,.185),e(0,.030,.222),.026,.012,0x86B6E0,'Head',k=.015),ell(h+V(.142,-.055,.075),(.034,.120,.080),0x86B6E0,'Head',k=.03),ell(h+V(-.142,-.055,.075),(.034,.120,.080),0x86B6E0,'Head',k=.03),ell(e(0,-.030,.150),(.112,.120,.110),0x5C8CBC,'Head',k=.012,sub=True)],.022,900))
    # лицо старого великана: ледяная кожа, тяжёлые брови, скулы и пасть с зубами-сосульками
    sk_=0x8FBCE4;s2=0x5E90C2;s3=0xB8DCF6;ps=[ell(e(0,.010,.060),(.122,.120,.105),sk_,'Head',k=.03),ell(e(0,-.090,.085),(.098,.072,.090),sk_,'Head',k=.04),cone(e(0,.040,.165),e(0,-.032,.205),.018,.026,s3,'Head',k=.018)]
    for s in(-1,1): ps+=[cone(e(s*.108,.062,.120),e(s*.016,.030,.172),.028,.026,s2,'Head',k=.02),ell(e(s*.080,-.030,.120),(.036,.026,.040),s3,'Head',k=.025),ell(e(s*.054,.008,.178),(.034,.024,.026),s2,'Head',k=.012,sub=True)]
    fc=sculpt(r,ps,.017,900,crease=36)
    o+=[gape(r,fc,(h[1]-.082,h[2]+.045),.03,teeth=((.94,.026,.011),(.76,.040,.013),(.56,.030,.012),(.38,.020,.010)),low=((.86,.026,.011),(.64,.036,.012),(.44,.022,.010)),lip=0x16243C,skin=0x2C5A8C,tongue=0x86B8E0,tooth=0xE8FAFF,line=.005,glow=.30,arch=.40),gaze(r,fc,e(.054,.010,.170),.034,0x8FF0FF,out=16,up=2,sink=.30,glow=1.,lid=s2,frown=28,open_=24,pupil=(9,22))]
    import giants as G_
    sk=robe(H,0x28416E,ic,(0xDFF6FF,0x5FA4DC),top=1.06,bot=.16,r0=.18,r1=.335,seed=9,inner=0x101B30,dz=.88,front=.25,k=9,teeth=22);import capes;cp=[capes.mantle(H,0x24467C,0xDCEFFB,0x142443,bot=.10,w0=.20,w1=.42,jag=.13,seed=12,z1=-.36,at=.92,R=.22,cord=0xC8DCF0,dots=0x58C8FF),capes.crest(H,'sever',1.15)];o+=[reshape(H,r,sk)]
    o+=[reshape(H,r,q) for q in G_.tabard(H,sk,1.0,.36,.080,.125,0x3A5F9C,0x9FD6F2,0xDFF6FF)]
    import smithy as FG;g=p('Wrist.R')+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*1.5;q,z,x,bn=FG.frame(r,'.R',hand,g)
    import colossi;return r,(M.join(o),[reshape(H,r,x) for x in cp]+colossi.frost(r,p,h,(g,z,x,bn))),3.35,springs2()
def springs2(): return {'Cape1':((0,-.46,-.08),(46,9,1.2,30)),'Cape2':((0,-.52,-.06),(26,7,1.6,40)),'Cape3':((0,-.58,-.02),(18,6,1.6,45))}
def one2(n):
    H,S=load();r,m,h,sp=globals()[n](H,S);return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    L=sys.argv[1:] or ['imp','imp_archer','golem','yeti','frost']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one2,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
