"""Голем и Хозяин Стужи вблизи: камни, сколотые по плоскостям, трещины с жаром, мох и деревце на плече; ледяная борода прядями,
меховой ворот, слоистые наплечники и нагрудник с инеем. Тела и движения прежние, их собирает monsters.py."""
from sculpt import *
from fur import hue,unit,WARM,COOL,EVEN
from hero_defs import crystal
import props
from hewn import plate,pebble,hew,join,skin,horn
def on(r,m,bone): m.w=wrow(r,len(m.v),bone);return m
def stone(r,c,h,col,bone,seed,rot=None,cuts=13,wear=1.26): return on(r,props.boulder(tuple(c),tuple(h),col,seed*7+3,rot,cuts,wear)[0],bone)
TONE=lambda col:tuple(int(sum(int(np.clip(x*k+d,0,1)*255)<<q for x,q in zip(hexc(col),(16,8,0)))) for k,d in((.80,0),(1.38,.01),(1.80,.07)))
def lump(r,c,h,col,bone,seed,rot=None,em=0):
    """камень голема: валун со стёртыми сколами; em раскалённый, гладкий"""
    if em: m=plate(r,c,h,col,bone,seed,rot,70,3,.9,heat=None);m.em[:]=em;return m
    c=V(*c);h=V(*h);rng=np.random.default_rng(seed);f=pebble(c,h*1.04,seed,rot,3.4,14 if h.max()>.2 else 9,(.70,.90),.045*h.min());Q=np.abs((rot if rot is not None else E(0,0,0)).as_matrix())@h*1.12;cell=np.clip(h.min()*.22,.012,.034)
    return skin(r,f,c-Q-cell*2,c+Q+cell*2,cell,int(np.clip(60+560*np.sqrt(h[0]*h[1]+h[1]*h[2]+h[0]*h[2]),80,260)),TONE(col),bone,seed,mott=.40,edge=.95)
def visage(r,h,face,tooth,c1,c2):
    """лицо одним куском: череп, брови, нос, скулы; челюсть отдельно; зубы гладкие"""
    o=[]
    for b,c,k,n in(('Head',c1,.014,900),('Maw',c2,.012,300)):
        F=[pebble(q,np.array(z)*1.04,sd,rot,3.0,9,(.78,.93),.012) if max(z)>.2 else hew(q,np.array(z)*1.02,sd,rot,7,.40*min(z),(.82,.95)) for q,z,sd,rot in face[b]];lo=np.min([V(*q)-max(z)*1.25 for q,z,*_ in face[b]],0);hi=np.max([V(*q)+max(z)*1.25 for q,z,*_ in face[b]],0);o.append(skin(r,join(F,k),lo,hi,.0195,n,TONE(c),b,5,mott=.30,edge=.95))
    for c,z,sd,rot in tooth: c=V(*c)+V(0,0,.012);up=1 if sd<66 else -1;o.append(horn(r,[c-V(0,up*z[1],0),c+V(0,up*z[1]*.2,.004),c+V(0,up*z[1]*1.15,0)],[z[0]*1.1,z[0]*.95,.004],[0xB8AC96,0xE4DAC8,0xFFFAEE],'Maw' if up>0 else 'Head',8,2,.0))
    return o
class Tufts:
    """листики мха и деревца: растут из точек на верхних гранях"""
    def __init__(s): s.v=[];s.f=[];s.c=[];s.n=[]
    def leaf(s,p,d,up,L,W,col,n,sw=0,fold=.25,tipk=1.14):
        d=unit(d);x=unit(np.cross(d,up));u=np.cross(x,d);m=p+d*L*.45;o=len(s.v);s.v+=[p,m+x*W+u*W*fold,p+d*L,m-x*W+u*W*fold];c=[np.clip(col*k,0,1) for k in(.80,1.,tipk,1.)]
        for t in([0,1,2],[0,2,3]): s.f.append([o+k for k in t]);s.c.append([c[k] for k in t]);s.n.append([unit(n)]*3)
        a,b,c_=(s.v[o+k] for k in(0,1,2))
        if np.cross(b-a,c_-a)@n<0:
            for i in(-1,-2): s.f[i]=s.f[i][::-1];s.c[i]=s.c[i][::-1]
    def mesh(s,r,bone): cc=np.array(s.c);return M(np.array(s.v),np.array(s.f),cc.mean(1),wrow(r,len(s.v),bone),None,20,np.array(s.n),cc)
def mossy(r,ms,bone,seed,n=150,size=.10,spots_=5,L=.085,low=.35,cols=(0x7FA648,0x94B552,0x6A9440)):
    """мох на верхних гранях камней ms"""
    rng=np.random.default_rng(seed);t=trimesh.util.concatenate([trimesh.Trimesh(m.v,m.f,process=False) for m in ms]);up=np.where(t.face_normals[:,1]>low)[0];A=t.area_faces[up]*(t.triangles_center[up][:,1]-t.bounds[0,1]);s=Tufts();P=[]
    I=trimesh.ray.ray_pyembree.RayMeshIntersector(t)
    for g in rng.choice(up,n*3,p=A/A.sum()):
        u,w=rng.random(2);u,w=(1-u,1-w) if u+w>1 else (u,w);q=t.triangles[g];x=q[0]+(q[1]-q[0])*u+(q[2]-q[0])*w;nn=t.face_normals[g]
        if not I.intersects_any([x+nn*.01],[V(0,1,0)])[0]: P.append((x,nn))
    C=[]
    for x,nn in P:
        if len(C)<spots_ and all(np.linalg.norm(x-y)>size*1.4 for y,_,_ in C): C.append((x,size*rng.uniform(.8,1.5),int(rng.integers(len(cols)))))
    k=0
    for x,nn in P:
        for y,R_,h in C:
            q=np.linalg.norm(x-y)/R_
            if q>1.1 or rng.random()<q-.35: continue
            d=rng.normal(size=3);d-=nn*(d@nn);d=unit(d+(x-y)/R_*.8);s.leaf(x+nn*.006,d+nn*.45,nn,L*rng.uniform(.7,1.2),L*.40,hue(hexc(cols[h]),.62+.5*(1-q)*rng.uniform(.8,1.1),EVEN),unit(nn+V(0,.5,0)));k+=1;break
        if k>=n: break
    return s.mesh(r,bone) if s.v else None
def cracks(r,ms,bone,at,face,lines,k,w=.034,glow=0xFFB03A,col=0x3A2A26,em=.95):
    """трещины с жаром: ломаные линии ложатся на камни ms"""
    from stones import carve
    return [on(r,m,bone) for m in carve(ms,tuple(at),face,lines,k,w,col,glow,em)]
def jag(rng,a,b,n=4,j=.16):
    a,b=np.array(a,float),np.array(b,float);d=b-a;q=np.array([-d[1],d[0]]);return [tuple(a+d*i/n+q*(rng.uniform(-j,j) if 0<i<n else 0)) for i in range(n+1)]
def sapling(r,p,bone,k=1.,seed=4):
    """кривое деревце с рыжей кроной"""
    rng=np.random.default_rng(seed);p=np.array(p,float);wd=[0x5E4334,0x6B4C3A,0x7A5A44];o=[rod(r,[p-V(0,.05,0),p+V(.02,.10,-.01)*k,p+V(-.02,.22,.01)*k,p+V(.03,.34,0)*k],[.034*k,.026*k,.020*k,.010*k],wd,bone,6,crease=30)]
    for a,b in((V(-.01,.18,0),V(-.13,.30,.03)),(V(.0,.24,0),V(.13,.33,-.03)),(V(.0,.12,0),V(.10,.20,.05))): o.append(rod(r,[p+a*k,p+(a*.4+b*.6+V(0,.01,0))*k,p+b*k],[.015*k,.010*k,.004*k],wd[1],bone,5))
    s=Tufts()
    for c,R_ in((V(.03,.40,0),.13),(V(-.13,.33,.03),.10),(V(.14,.36,-.03),.10),(V(.10,.23,.05),.06)):
        for _ in range(int(230*R_/.13)): n=unit(rng.normal(size=3));x=p+(c+n*R_*V(1,.82,1)*rng.uniform(.72,1.05))*k;d=unit(np.cross(n,rng.normal(size=3))+n*.5+V(0,-.2,0));s.leaf(x,d,n,.060*k,.020*k,hue(hexc((0xF08A2A,0xF6A83A,0xE0602A)[rng.integers(3)]),.70+.38*(n[1]*.5+.5)*rng.uniform(.85,1.1),WARM),unit(n+V(0,.4,0)))
    return o+[s.mesh(r,bone)]
# ---------- Хозяин Стужи ----------
def lockrod(r,P,rs,cols,bone,n=5,sy=.55): return rod(r,P,rs,cols,bone,n,crease=34,sy=sy)
def beard(r,h,bone='Maw',top='Head',seed=2):
    """борода до середины груди: прядь за прядью, на концах сосульки. Усы и волосы из-под шлема"""
    rng=np.random.default_rng(seed);W=[0xAFCBE6,0xD6E6F6,0xF2F8FF,0xE4F2FF,0xBFEAFF];o=[]
    for lay,(m,y0,z0,L,out,w) in enumerate(((9,-.115,.090,.38,.030,.034),(9,-.130,.128,.46,.062,.036),(8,-.128,.158,.55,.085,.036),(5,-.150,.176,.46,.105,.032))):
        for i in range(m):
            x=((i+.5)/m-.5)*2;a=x*.105;q=h+V(a,y0+.040*abs(x)**1.5,z0-.075*abs(x)**1.6);l=L*(1-.42*abs(x)**1.4)*rng.uniform(.90,1.08);b=rng.uniform(-.015,.015);wv=rng.uniform(.010,.022)*(1 if i%2 else -1)
            P=[q,q+V(a*.42+wv,-l*.22,out*.75),q+V(a*.50+b-wv,-l*.50,out*1.10),q+V(a*.26+b+wv*.6,-l*.78,out*1.05),q+V(-a*.05+b,-l,out*.90)];k=w*rng.uniform(.88,1.12);o.append(lockrod(r,P,[k*.8,k*1.15,k*1.05,k*.66,.002],(W[:4] if lay>1 else [0x9DBBDA,0xBFD6EC,0xDCEBFA,0xD6ECFA]) if lay else [0x7FA0C4,0x9DBBDA,0xB9D2EA,0xCFE4F6],bone))
            if lay>1 and i%2==0: o.append(crystal(r,P[-1]+V(0,.035,0),V(-a*.4,-1,.02),.11,.014,0xBFF2FF,bone,5,em=.55,mid=.3))
    for s in(-1,1):
        P=[h+V(s*.012,-.052,.215),h+V(s*.060,-.066,.214),h+V(s*.112,-.120,.196),h+V(s*.128,-.215,.206),h+V(s*.110,-.320,.232)];o.append(lockrod(r,P,[.012,.027,.025,.017,.002],[0xDCEBFA,0xF6FBFF,0xE8F3FF,0xCFE8FA],top,6,.62));o.append(lockrod(r,[p+V(s*.008,.014,-.012) for p in P[:4]]+[P[4]+V(s*.030,.05,-.01)],[.010,.022,.020,.013,.002],[0xA9C6E2,0xC6DCF2],top))
    for i in range(15):
        a=np.radians(68+224*(i+.5)/15);d=V(np.sin(a),0,np.cos(a));l=rng.uniform(.34,.46);q=h+V(d[0]*.150,-.060,d[2]*.155-.005);s=1 if i%2 else -1
        o.append(lockrod(r,[q+V(0,.07,0),q+V(d[0]*.045,-l*.25,d[2]*.050),q+V(d[0]*.085+s*.012,-l*.58,d[2]*.105),q+V(d[0]*.12,-l,d[2]*.155)],[.030,.040,.032,.003],[0x9DBBDA if i%2 else 0xB9D2EA,0xDCEBFA,0xF2F8FF],top,5,.7))
    return o
def pauldron(r,a,s,bone,ic,st,seed):
    """наплечник в три пластины, сверху снег, по краю сосульки"""
    rng=np.random.default_rng(seed);o=[]
    for i,(x,y,z,rx,ry) in enumerate(((.165,-.055,.0,.215,.085),(.10,.035,.0,.235,.100),(.020,.115,.0,.235,.110))):
        o.append(stone(r,a+V(s*x,y,z),(rx,ry,.265-.012*i),(0x4C6E9A,0x5F86B4,0x7299C4)[i],bone,seed*5+i,E(0,0,-s*(30-8*i)),16,1.42))
    sn=stone(r,a+V(s*.03,.185,-.01),(.205,.055,.225),0xE2EEFA,bone,seed+40,E(0,0,-s*16),14,1.08);o.append(sn)
    for k in range(7): z=(k-3)*.072;o.append(crystal(r,a+V(s*(.300-.022*abs(k-3)),-.075+.012*abs(k-3),z),V(s*.18,-1,.02),rng.uniform(.11,.21),.021,0xBFF2FF,bone,5,em=.45,mid=.2))
    return o
def breast(r,c,ic,body):
    """нагрудник: сердце из льда в оправе, от него по латам идёт иней"""
    rng=np.random.default_rng(5);o=[];p=c+V(0,-.125,.240);t_=trimesh.Trimesh(body.v,body.f,process=False);I=trimesh.ray.ray_pyembree.RayMeshIntersector(t_)
    def lay(q):      # точка на латах под этой
        d=I.intersects_location([V(q[0],q[1],1.2)],[V(0,0,-1)],multiple_hits=False)[0];return V(q[0],q[1],d[0][2]+.004) if len(d) and d[0][2]>.02 else None
    for i in range(6): a=i*np.pi/3+np.pi/6;o.append(stone(r,p+V(np.cos(a)*.098,np.sin(a)*.112,-.012),(.046,.040,.034),0x7299C4 if i%2 else 0x4C6E9A,'Chest',70+i,E(0,0,np.degrees(a)),12,1.4))
    o.append(rod(r,[p-V(0,.105,0),p+V(0,0,.050),p+V(0,.105,0)],[.004,.066,.004],[0xE8FBFF,0x9FE8FF],'Chest',6,em=.95,crease=5))
    for a,L in((24,.26),(-20,.20),(156,.26),(200,.20),(-58,.30),(238,.30),(-88,.24)):
        t=[p[:2]+np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])*.10];d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))])
        for i in range(5): t.append(t[-1]+(d+rng.uniform(-.45,.45,2))*L/5)
        P=[lay(q) for q in t];P=[q for q in P if q is not None]
        if len(P)>2: o.append(rod(r,P,list(np.linspace(.013,.003,len(P))),0xBFF2FF,'Chest',4,em=.8))
        for k in range(1,len(P)-1):
            e=np.array([-d[1],d[0]])*(1 if k%2 else -1)*.055+d*.035;q=[lay(P[k][:2]+e*u) for u in(0,.5,1)]
            if all(x is not None for x in q): o.append(rod(r,q,[.008,.005,.001],0xDFF8FF,'Chest',4,em=.7))
    return o
def cuff(r,p,d,R,bone,seed,n=20):
    """меховая опушка кольцом вокруг руки: клочья в два ряда"""
    rng=np.random.default_rng(seed);d=unit(d);x=unit(np.cross(d,V(.3,.2,1)));y=np.cross(d,x);o=[]
    for lay in(0,1):
        for i in range(n):
            a=2*np.pi*(i+.5*lay)/n;e=x*np.cos(a)+y*np.sin(a);q=p+e*R*(.86+.10*lay)-d*(.03-.03*lay);l=rng.uniform(.075,.105);o.append(rod(r,[q-d*.012,q+d*l*.45+e*.030,q+d*l+e*.022],[.020,.022,.001],[(0xBFD2E4,0xE4EEF8)[lay],(0xD6E4F0,0xF4F9FF)[lay]],bone,4,crease=30))
    return o
def tabard(H,sk,top,bot,w0,w1,col,trim,sign,lift=.014,marks=None):
    """полотнище поверх юбки sk: лежит на её складках и ходит вместе с ней; кайма и придуманная снежинка
    или свой знак marks: [(точки в клетке от -1 до 1, толщины)]"""
    from scipy.spatial import cKDTree
    t_=trimesh.Trimesh(sk.v,sk.f,process=False);I=trimesh.ray.ray_pyembree.RayMeshIntersector(t_);T=cKDTree(sk.v);last={}
    def lay(x,y,up=0):
        q=I.intersects_location([V(x+e,y,2.) for e in(-.02,0,.02)],[V(0,0,-1)]*3,multiple_hits=False)[0];z=max(q[:,2]) if len(q) else None;k=round(x,2)
        if z is None or z<last.get(k,-9)-.03: z=last.get(k,.2)+.004
        last[k]=max(z,last.get(k,-9));return V(x,y,z+lift+up)
    def W(v): d,i=T.query(np.array(v),14);k=1/(d+.03)**2;return (sk.w[i]*(k/k.sum(1,keepdims=True))[...,None]).sum(1)
    n=7;m=10;v=[];f=[];c=[]
    for j in range(m):
        t=j/(m-1);hw=w0+(w1-w0)*t
        for i in range(n): x=i/(n-1)*2-1;v.append(lay(x*hw,top+(bot-top)*t-(.06*(1-abs(x)) if j==m-1 else 0)))
    for j in range(1,m):
        for i in range(n): a=v[j*n+i];a[2]=max(a[2],v[(j-1)*n+i][2]+.002)
    for j in range(m-1):
        for i in range(n-1):
            a=j*n+i;e=i in(0,n-2) or j==m-2
            for q in([a,a+n,a+1],[a+1,a+n,a+n+1]): f.append(q);c.append(hexc(trim if e else col)*(.84+.05*j if not e else 1))
    v=np.array(v);f=np.array(f);k=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]]);f=f if k[2]>0 else f[:,::-1];N=len(v);w=W(v);o=[M(np.vstack([v,v-V(0,0,.008)]),np.vstack([f,f[:,::-1]+N]),np.clip(np.vstack([np.array(c),np.array(c)*.5]),0,1),np.vstack([w,w]),None,40)]
    from scipy.interpolate import LinearNDInterpolator
    Z=LinearNDInterpolator(v[:,:2],v[:,2]);Q=LinearNDInterpolator(v[:,:2],w);yc=top+(bot-top)*.52;R_=(w0+w1)*.34
    def line(P,rs):
        P=[V(x,y,float(Z(x,y))+.013) for x,y in P];q=rod(H,P,rs,sign,'Body',4,em=.75);q.w=np.array(Q(q.v[:,:2]));assert np.isfinite(q.w).all();o.append(q)
    for P,rs in marks or (): line([np.array([0,yc])+R_*np.array(q) for q in P],rs)
    for i in range(6 if marks is None else 0):
        d=np.array([np.sin(i*np.pi/3),np.cos(i*np.pi/3)]);c0=np.array([0,yc]);line([c0+d*R_*.16,c0+d*R_],[.0085,.004])
        for g,l in((.42,.34),(.68,.24)):
            for s in(-1,1): e=np.array([np.sin(i*np.pi/3+s*.85),np.cos(i*np.pi/3+s*.85)]);line([c0+d*R_*g,c0+d*R_*g+e*R_*l],[.0065,.003])
    return o
