"""Старый погост вблизи: восемь надгробий, склеп, часовня, развалины, фонарь и свечи. Камень тёсаный, со сколами, резьбой, лишайником и мхом;
у стен плющ с багровыми листьями. Знаки придуманные. Лицом надгробия смотрят на -z, к игроку. tombs.py [имена] собирает только нужное."""
from stones import *
import props as PR
import effigy as EF
unit=lambda v:v/np.linalg.norm(v)
from graves import BN,BN2,PIT,skull0,put,P_,loftbox3,slat,plane,tiles,COOL,IRN,IRN2,WOOD,WOOD2,SOIL,SOIL2
STN=(0xA7A2B2,0x8F8C9E,0xBDB6BE,0x7F8296,0xB4A8A4);DRK=0x5C5A6C;DEEP=0x47445A;MOSS=(0x6E8E4A,0x88A45A,0x587A48);LICH=(0xC9A85A,0xB7BE92,0xD9CFA8)
AMBER=0xFFC468;HOT=0xFFF0B8
VINE=(0x4E7A48,0x3E6840,0x6A9050,0x9A3E50,0xB85A4A)
def stele(rng,out,zb,zf,col,chips=4,bev=.035,rot=None,off=(0,0,0),keep=0):
    """плита по выпуклому контуру out (x,y снизу вверх): фаска по краю, несколько углов отколото, низ темнее и сырой"""
    from scipy.spatial import ConvexHull
    p=np.array(out,float);cn=p.mean(0);P=[]
    for z,k in((zf,1-bev*1.9),(zf+bev,1.),(zb-bev,1.),(zb,1-bev*1.9)): P+=[V(*((q-cn)*k+cn),z) for q in p]
    P=np.array(P);H0=ConvexHull(P);A=H0.equations
    from scipy.spatial import HalfspaceIntersection
    # сколы: плоскость срезает угол
    ex=[];up=[i for i,q in enumerate(p) if q[1]>p[:,1].min()+.12]
    for _ in range(chips):
        i=up[int(rng.integers(len(up)))];c=V(*p[i],(zb+zf)/2+rng.uniform(-.5,.5)*(zb-zf));d=V(*(p[i]-cn),0);d/=np.linalg.norm(d);d=d+V(0,rng.uniform(-.2,.5),rng.uniform(-.9,.9));d/=np.linalg.norm(d);far=(P@d).max();ex.append([*d,-(far-rng.uniform(.03,.085))])
    A=np.vstack([A,ex]) if ex else A;X=HalfspaceIntersection(A,V(*cn,(zb+zf)/2)).intersections;X=np.unique(np.round(X,4),axis=0);H=ConvexHull(X);v=X[H.vertices];ix={k:i for i,k in enumerate(H.vertices)};f=np.array([[ix[k] for k in t] for t in H.simplices]);nn=H.equations[:,:3]
    fl=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*nn).sum(1)<0;f[fl]=f[fl][:,[0,2,1]];b=hexc(col);big=np.abs(nn[:,2])>.97;y0,y1=v[:,1].min(),v[:,1].max();t=(v[f][:,:,1]-y0)/(y1-y0+1e-6)
    m=solid(RG,v,f,col,B,0,14);k=np.where(big,1.,1.26)*np.where(nn[:,1]>.6,1.06,1);m.fc=np.clip(b*k[:,None],0,1);m.cc=np.clip(m.fc[:,None,:]*(.66+.44*t**.6)[...,None],0,1)
    if rot is not None: m.v=rot.apply(m.v)
    m.v=m.v+V(*off);m.worn=52;return m
def arch(w,h,r=None,n=9): r=r or w;a=np.linspace(0,np.pi,n);return [(-w,-.08),(w,-.08)]+[(w*np.cos(q),h-r+r*np.sin(q)) for q in a]
def lichen(rng,ms,n,box,face=(0,0,-1),r=(.03,.08)):
    """пятна лишайника на грани"""
    t=trimesh.util.concatenate([trimesh.Trimesh(m.v,m.f,process=False) for m in ms]);I=trimesh.ray.ray_pyembree.RayMeshIntersector(t);d=np.array(face,float);o=[]
    for _ in range(n):
        x,y=rng.uniform(box[0],box[1]),rng.uniform(box[2],box[3]);loc,_i,tri=I.intersects_location([V(x,y,0)+d*4],[-d],multiple_hits=False)
        if not len(loc): continue
        nn=t.face_normals[tri[0]];c=loc[0]+nn*.006;u=np.cross(nn,V(.2,1,.1));u/=np.linalg.norm(u);w=np.cross(nn,u);k=6;q=rng.uniform(*r);a=np.arange(k)*2*np.pi/k+rng.random();R_=q*rng.uniform(.6,1.2,k);v=np.vstack([[c],c+np.cos(a)[:,None]*R_[:,None]*u+np.sin(a)[:,None]*R_[:,None]*w]);f=np.array([[0,1+i,1+(i+1)%k] for i in range(k)]);g=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])@nn;f=f if g>0 else f[:,::-1];o.append(M(v,f,np.tile(hexc(LICH[int(rng.integers(3))])*rng.uniform(.8,1.),(k,1)),wrow(RG,k+1,B),None,60))
    return o
def bed(rng,ms,L=1.2,w=.42,z0=-.24,kerb=True,flowers=0,s=None):
    """могила: низкий холмик в каменном бортике"""
    ms.append(EF.heap(rng,L-.06,w*.92,z0+.02,SOIL));ms+=EF.clods(rng,L,w,z0,SOIL2)
    if kerb:
        for sg in(-1,1):
            z=z0
            while z>z0-L+.1:
                l=rng.uniform(.26,.42)
                if rng.random()<.86: ms.append(PR.block(rng,(sg*w+rng.uniform(-.02,.02),.05,z-l/2),(.065,rng.uniform(.075,.105),l/2-.012),STN[int(rng.integers(5))],.025,.6,turn(rng.uniform(-5,5),rng.uniform(-3,3),rng.uniform(-5,5)),True))
                z-=l
        for x in(-.27,.0,.27): ms.append(PR.block(rng,(x*w/.42,.045,z0-L+rng.uniform(-.02,.02)),(.125,.085,.065),STN[int(rng.integers(5))],.025,.6,turn(rng.uniform(-6,6)),True))
    if s is not None:
        for k in range(flowers):
            p=V(rng.uniform(-.6,.6)*w,.185,z0-rng.uniform(.2,L-.2))
            PR.bloom(s,p+V(0,.045,0),V(np.sin(k*2.4)*.2,1,-.2),.078+.012*(k%2),(7,5,6)[k%3],(0xF2E4F0,0xE8788E,0xF0C860)[k%3],(0xF0B83A,0x8E2A48,0xB8641C)[k%3],1,.30,turn=k,sw=.2)
def grow(s,rng,ms,n=5,size=.13,lim=.45,k=14,L=.09):
    for m in ms: PR.moss(s,rng,PR.upper(m,rng,k,lim),n,size,MOSS,'green',L)
def tuft(s,rng,pts,n=7,L=(.16,.30)):
    """трава у подножия камня"""
    for x,z in pts:
        for _ in range(n): a=rng.uniform(0,6.28);d=V(np.cos(a)*.45,1,np.sin(a)*.45);s.leaf(V(x,0,z)+V(np.cos(a),0,np.sin(a))*.05,d,V(np.cos(a+1.5),0,np.sin(a+1.5)),rng.uniform(*L),.020,hx((0x5C6A74,0x6E7A7E,0x7A6A88)[int(rng.integers(3))]),V(0,1,0),.5)
def wax(p,h,c=0xF4E8CE,k=1.):
    """свеча: оплывший столбик, лужица воска, жёлтый огонь"""
    m=[rod(RG,[p,p+V(0,h*.5,0),p+V(0,h*.92,0),p+V(0,h,0)],[.050*k,.040*k,.042*k,.026*k],[c,c,0xFFE2A8],B,9,crease=50),rock(RG,p+V(0,.012,0),(.078*k,.020,.070*k),0xE2D2AE,B,3,j=.12,sub=0),rod(RG,[p+V(.040*k,h*.86,.01),p+V(.050*k,h*.55,.012),p+V(.046*k,h*.36,.01)],[.010,.014,.004],0xFFF4DC,B,4)]
    f_=rod(RG,[p+V(0,h-.004,0),p+V(0,h+.018*k,0),p+V(0,h+.045*k,0),p+V(.002,h+.078*k,0),p+V(.005,h+.112*k,0),p+V(.010,h+.158*k,0)],[.010*k,.026*k,.034*k,.026*k,.012*k,.001],[0xFFC04A,0xFFD36A,0xFFE79A,0xFFDC7E,0xFFC452,0xFFA836],B,8,crease=80);return m+[P_(f_)]
# знаки: спираль, огонёк Искры, глаз, строки
MARK=dict(moon=[[((.03+.030*a)*np.cos(a),(.03+.030*a)*np.sin(a)) for a in np.linspace(0,2*np.pi*1.05,13)]],
    tree=[[(0,-.24),(-.13,-.10),(-.14,.02),(-.05,.13),(-.03,.27),(.07,.16),(.06,.05),(.13,.09),(.15,-.05),(.09,-.17),(0,-.24)],[(0,-.16),(-.05,-.08),(.0,.03),(.05,-.08),(0,-.16)]],
    eye=[[(-.20,0),(-.08,.10),(.08,.10),(.20,0),(.08,-.10),(-.08,-.10),(-.20,0)],[(0,.05),(.05,0),(0,-.05),(-.05,0),(0,.05)]],
    lines=[[(-.17,y),(.17-.05*(k%2),y)] for k,y in enumerate((.0,-.085,-.17))])
def carved(ms,at,name,k=1.,w=.026,face=(0,0,-1),col=DEEP,glow=None): return carve(ms,at,face,MARK[name],k,w,col,glow,out=.007)
def grave(i):
    s=S();rng=np.random.default_rng(7000+i*13);ms=[];up=[];tp=[];c=STN[(0,2,1,0,4,2,1,3)[i]]
    if i==0:       # закруглённый камень: череп в нише, строки
        m=stele(rng,arch(.38,1.12),.12,-.11,c,3);up.append(m);tp=[m];up+=carve([m],(0,.62,0),(0,0,-1),[[(x*.80,(y-.52)*.84+.02) for x,y in arch(.38,1.12)+[(-.38,-.08)]]],1.,.022,DRK,out=.006)
        k=skull0((0,.76,-.115),1.12,0,False,150)
        for q in k: q.v[:,2]=-.115+(q.v[:,2]+.115)*.62;q.fc=np.clip(q.fc*hexc(0xC8BCC4)*1.05,0,1)
        for q in k:
            if q.cc is not None: q.cc=np.clip(q.cc*hexc(0xC8BCC4)*1.05,0,1)
        put(s,k);up+=carved([m],(0,.44,0),'lines',1.1);up+=lichen(rng,[m],5,(-.3,.3,.15,1.0));bed(rng,ms,s=s,flowers=5);ms+=wax(V(.30,.10,-.42),.16)+wax(V(.20,.10,-.52),.10)
    elif i==1:     # плакальщик в капюшоне на постаменте
        b1=PR.block(rng,(0,.10,0),(.42,.13,.34),STN[1],.04,.6);b2=PR.block(rng,(0,.36,0),(.33,.15,.26),c,.035,.5);up+=[b1,b2];tp=[b1,b2];up+=carved([b2],(0,.35,0),'eye',.75)
        rb=EF.robe(STN[2]);up+=rb;up+=lichen(rng,rb[:1],4,(-.15,.15,.6,1.2));bed(rng,ms,z0=-.36,L=1.1,s=s,flowers=3)
    elif i==2:     # треснувшая плита, верх лежит на холмике
        m=stele(rng,[(-.40,-.08),(.40,-.08),(.40,.50),(.10,.66),(-.40,.44)],.12,-.12,c,3);up.append(m);tp=[m];up+=carved([m],(-.02,.34,0),'lines',1.2);w=stele(rng,[(-.40,-.02),(.10,.20),(.40,.06),(.36,.34),(.18,.55),(-.12,.56),(-.34,.36)],.11,-.11,c,4,rot=turn(18,76,0),off=(.05,.24,-.36));ms.append(w);tp.append(w)
        cr=[rock(RG,V(x,.05,z),(q,q*.7,q),STN[k%5],B,7100+k,j=.18,sub=0) for k,(x,z,q) in enumerate(((.46,-.32,.09),(-.44,-.42,.07),(.36,.24,.08),(.52,-.55,.05)))];ms+=cr;up+=lichen(rng,[m],4,(-.3,.3,.1,.5));bed(rng,ms,s=s,flowers=0)
    elif i==3:     # круглая стела с луной
        b1=PR.block(rng,(0,.10,0),(.36,.13,.27),STN[3],.04,.6);sh=stele(rng,[(-.20,.10),(.20,.10),(.155,.86),(-.155,.86)],.10,-.10,c,2);a=np.arange(14)*2*np.pi/14;d=stele(rng,[(.40*np.cos(q),1.12+.40*np.sin(q)) for q in a],.11,-.11,c,3,.04);up+=[b1,sh,d];tp=[b1,d];up+=carve([d],(0,1.12,0),(0,0,-1),[[(.30*np.cos(q),.30*np.sin(q)) for q in np.linspace(0,2*np.pi,17)]],1.,.024,DRK)+carved([d],(-.02,1.12,0),'moon',1.12)+carved([sh],(0,.52,0),'lines',.55,.02);up+=lichen(rng,[d,sh],5,(-.3,.3,.3,1.4));bed(rng,ms,s=s,flowers=4)
    elif i==4:     # деревянный столбик под кровлей, с фонарём и венком
        up+=[PR.timber(rng,[V(0,-.06,0),V(.01,.7,0),V(0,1.36,0)],[.105,.095,.085],(WOOD,WOOD2),8)]
        for sg in(-1,1):            # кровля: три доски внахлёст, нижняя темнее
            for k in range(3): m=slat((sg*(.095+.155*k),1.545-.112*k+.010*(2-k),-.02+rng.uniform(-.012,.012)),(.100,.017,.25+.012*k),tuple_mix((0x74504C,0x8A6258)[sg>0],(1.12,1.,.86)[k]*rng.uniform(.95,1.05)),turn(rng.uniform(-1.5,1.5),0,-sg*36));m.worn=50;up.append(m)
        up+=[slat((0,1.60,-.02),(.05,.045,.28),0x5A3E40,turn(0)),slat((0,1.18,-.01),(.30,.035,.04),WOOD2,turn(0)),PR.block(rng,(0,.86,-.115),(.20,.24,.030),0x9A7A5E,.02,.3)];up+=carved([up[-1]],(0,.86,0),'tree',.80,.024,col=0x4A3228)
        up+=lamp(V(.24,1.17,-.02),.72)
        t=np.linspace(0,2*np.pi,15);up.append(rod(RG,[V(np.cos(a)*.185,.38+np.sin(a)*.170,-.130) for a in t],[.030]*15,(0x4E6E40),B,5,crease=70))
        for k in range(30): a=k*2.4;w=V(np.cos(a),np.sin(a),0);h=V(-w[1],w[0],0);j=(k%3-1)*.9;d=unit(h+w*j+V(0,0,-.45));x=unit(np.cross(d,V(0,0,-1)));PR.foil(s,V(0,.38,-.145)+V(w[0]*.185,w[1]*.170,0),d,x,V(0,0,-1),.135,.042,hx((0x587A48,0x6E8E4A,0x4A6A44)[k%3]),V(0,.35,-1),(1-PR.KEEP,)*2,'oval','green',rng.uniform(.85,1.15))
        for k in range(5): a=k*1.257+.4;PR.bloom(s,V(np.cos(a)*.185,.38+np.sin(a)*.170,-.175),V(0,.25,-1),.058+.010*(k%2),6,(0xD85A6A,0xF2E4F0,0xF0C860)[k%3],(0x8E2A48,0xF0B83A,0xB8641C)[k%3],1,.25,turn=k,sw=.0)
        up+=[PR.boulder(V(np.cos(a)*.20,.05,np.sin(a)*.18+.02),(.13,.11,.13),STN[k%5],7210+k,cuts=11)[0] for k,a in enumerate(np.arange(5)*1.257)];bed(rng,ms,s=s,flowers=5)
    elif i==5:     # обелиск с урной под покрывалом
        b=[PR.block(rng,(0,.10,0),(.42,.13,.38),STN[1],.04,.6),PR.block(rng,(0,.35,0),(.32,.14,.29),c,.035,.5)];sq=lambda y,w:np.array([V(x*w,y,z*w) for x,z in((-1,-.5),(-.5,-1),(.5,-1),(1,-.5),(1,.5),(.5,1),(-.5,1),(-1,.5))]);ob=loft(RG,[sq(.46,.235),sq(.52,.225),sq(1.36,.150),sq(1.40,.195),sq(1.48,.195),sq(1.52,.12)],[tuple_mix(c,.8),c,tuple_mix(c,1.2),tuple_mix(c,1.1),tuple_mix(c,1.2)],B,crease=14);ur=loft(RG,[ring(V(0,y,0),q,10) for y,q in((1.50,.06),(1.57,.09),(1.68,.165),(1.80,.150),(1.88,.085),(1.93,.110),(1.98,.03))],[c,tuple_mix(c,1.1),STN[4],tuple_mix(c,1.1),c,tuple_mix(c,1.2)],B,crease=26)
        up+=b+[ob,ur];tp=b;up+=carved([ob],(0,.98,0),'tree',.75,.024)+carved([b[1]],(0,.36,0),'lines',.55,.02)+lichen(rng,[ob],5,(-.15,.15,.6,1.3));up+=[rod(RG,[V(-.15,1.80,-.06),V(-.02,1.72,-.185),V(.13,1.78,-.08),V(.19,1.50,-.10),V(.20,1.16,-.14)],[.030,.050,.045,.040,.012],0x7A6A98,B,6,crease=40)];bed(rng,ms,z0=-.40,L=1.05,s=s,flowers=3);ms+=wax(V(-.33,.22,-.24),.18)+wax(V(-.24,.22,-.31),.11)+wax(V(.32,.22,-.27),.13)
    elif i==6:     # каменный гроб, крышка сдвинута, внутри зелёный свет
        z0=-.62;up+=[PR.block(rng,(0,.06,z0),(.52,.09,.86),STN[3],.035,.6),PR.block(rng,(0,.32,z0),(.38,.19,.70),c,.03,.4)];g=loftbox3(RG,V(0,.515,z0),V(.30,.012,.62),0x3FE07A,B);g.em[:]=.9;up.append(g);lid=PR.block(rng,(.13,.60,z0+.05),(.42,.075,.76),STN[2],.04,.7,turn(-13,0,-5));up.append(lid);tp=[lid,up[0]]
        up+=carve([lid],(.13,.6,z0+.05),(0,1,0),[[(x*1.7,y*1.7) for x,y in l] for l in MARK['tree']],1.,.034,DRK,up=(0,0,1))+[PR.block(rng,(sg*.385,.32,z0+dz),(.022,.13,.16),STN[4],.012,.2) for sg in(-1,1) for dz in(-.36,.02,.40)]+carve([up[1]],(0,.32,z0),(0,0,-1),MARK['eye'],.9,.026,DRK)
        m=stele(rng,arch(.30,1.02),.12,-.08,STN[1],3);up+=[m]+carved([m],(0,.84,0),'moon',.8);tp.append(m);ms+=wax(V(-.42,.14,-1.26),.17)+wax(V(-.33,.14,-1.36),.10)
    else:          # три камушка рядом, у среднего свечи и цветы
        for k,(x,w,h,z,t) in enumerate(((-.44,.22,.62,.02,8),(.02,.26,.84,.06,-3),(.46,.20,.52,-.03,-11))): m=stele(rng,arch(w,h),.09,-.09,STN[(3,2,0)[k]],2,rot=turn(rng.uniform(-8,8),rng.uniform(-7,3),t),off=(x,0,z));up.append(m);tp.append(m);up+=carve([m],(x,h*.60,0),(0,0,-1),MARK[('eye','tree','moon')[k]],.72,.022,DEEP,out=.007)
        q=EF.heap(rng,1.24,.34,.62,SOIL,.13);t=turn(90);q.v=t.apply(q.v)+V(0,0,-.42);q.nn=t.apply(q.nn.reshape(-1,3)).reshape(-1,3,3);ms+=[q]+wax(V(-.12,.08,-.36),.16)+wax(V(.10,.08,-.42),.11)+wax(V(.22,.08,-.32),.20)
        for k in range(7):
            p=V(rng.uniform(-.5,.5),.125,-rng.uniform(.3,.62))
            PR.bloom(s,p+V(0,.045,0),V(np.sin(k*2.4)*.2,1,-.2),.078+.012*(k%2),(7,5,6)[k%3],(0xF2E4F0,0xE8788E,0xF0C860)[k%3],(0xF0B83A,0x8E2A48,0xB8641C)[k%3],1,.30,turn=k,sw=.2)
    q=turn((3,0,-6,4,2,-3,0,0)[i],(-5,0,-8,3,-3,1,0,0)[i],(4,1,5,-5,3,-1,0,0)[i])
    for m in up: m.v=q.apply(m.v)
    ms+=up;s.mesh(ms,.62,dist=.45);grow(s,rng,tp,3,.13);tuft(s,rng,[(rng.uniform(-.45,.45),rng.uniform(-.1,.25)) for _ in range(4)]);return s.save(f'grave{i}')
def lamp(c,k=1.):
    """кованый фонарь с тёплым огнём висит под точкой c"""
    q=lambda x,y,z:c+V(x,y,z)*k;o=[rod(RG,[c,q(0,-.10,0)],[.012*k]*2,IRN,B,4),loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.07,.012),(.10,.045),(.15,.125),(.175,.130))],[IRN2,IRN2,IRN],B,crease=15),loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.42,.105),(.45,.115),(.47,.060),(.50,.02))],[IRN,IRN2,IRN],B,crease=15)];g=loft(RG,[ring(q(0,-y,0),r_*k,6) for y,r_ in((.17,.078),(.29,.092),(.42,.080))],[AMBER,HOT],B,crease=15);o.append(P_(g))
    return o+[rod(RG,[q(np.cos(a)*.104,-.17,np.sin(a)*.104),q(np.cos(a)*.108,-.43,np.sin(a)*.108)],[.011*k]*2,IRN,B,4) for a in np.arange(6)*np.pi/3]
def gravelamp():
    s=S();rng=np.random.default_rng(7400);ms=[PR.block(rng,(0,.10,0),(.24,.13,.24),STN[1],.035,.6),PR.block(rng,(0,.29,0),(.17,.08,.17),STN[2],.03,.5)];tp=ms[:]
    ms+=[rod(RG,[V(0,.34,0),V(0,.42,0),V(0,.46,0),V(0,1.70,0)],[.070,.070,.040,.032],[IRN2,IRN2,IRN],B,6,crease=24),rod(RG,[V(0,.92,0),V(0,.97,0),V(0,1.02,0)],[.034,.058,.034],IRN2,B,6),rod(RG,[V(0,1.68,0),V(0,1.74,0),V(0,1.94,0)],[.034,.060,.002],IRN2,B,5,crease=18)]
    ms+=[rod(RG,[V(0,1.60,0),V(.16,1.76,0),V(.36,1.83,0),V(.54,1.78,0),V(.62,1.68,0),V(.585,1.62,0)],[.028,.026,.025,.022,.018,.012],IRN,B,5),rod(RG,[V(0,1.32,0),V(.12,1.36,0),V(.24,1.48,0),V(.30,1.66,0),V(.24,1.74,0)],[.020,.020,.018,.016,.006],IRN2,B,4)]+lamp(V(.585,1.62,0),1.25)
    s.mesh(ms,.5,dist=.4);grow(s,rng,tp,2,.12);return s.save('gravelamp')
def candles():
    s=S();ms=[]
    for x,z,h,k in((0,0,.30,1.15),(.13,.05,.19,1.),(-.11,.09,.24,1.05),(.05,-.14,.13,.95),(-.15,-.07,.10,.9),(.17,-.10,.08,.9)): ms+=wax(V(x,0,z),h,0xF4E8CE,k)
    s.mesh(ms,.4,dist=.3);return s.save('candles')
# ---------- кладка ----------
def run(ms,rng,a,b,h,th=.24,bw=.50,bh=.27,hole=None,tops=None,cols=STN,core=True):
    """стена из тёсаных камней от a до b: одни выступают, другие утоплены, верх осыпался. tops собирает верхние камни для мха"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);d=(b-a)/L;yaw=np.degrees(np.arctan2(-d[2],d[0]));q=turn(yaw);y=0;row=0;hm=max(h(u) for u in np.linspace(0,1,21))
    while y<hm:
        x=-(row%2)*bw*.5;hh=bh*(1.08 if row%3==0 else .96)
        while x<L-.02:
            w=bw*rng.uniform(.70,1.30);x0=max(0,x);x1=min(L,x+w)
            if L-x1<.18: x1=L
            c=(x0+x1)/2;t=h(c/L)
            if x1-x0>.08 and y+hh*.45<t+rng.uniform(-.12,.10) and not(hole and hole(c,y+hh/2)):
                last=y+hh*1.45>=t-.05 or bool(hole and hole(c,y+hh*1.5));k=rng.random();col=tuple_mix(cols[int(rng.integers(len(cols)))],rng.uniform(.84,1.08)*(.80+.20*min(1,y/1.0)))
                m=PR.block(rng,(0,0,0),((x1-x0)/2-.008,hh/2-.006,th*(rng.uniform(.93,1.0) if k<.75 else rng.uniform(1.06,1.14))),col,.032,.55 if last else .28,q*turn(rng.uniform(-1.5,1.5),0,rng.uniform(-1.2,1.2)+(rng.uniform(-4,4) if last else 0)),True);m.v=m.v+a+d*c+V(0,y+hh/2,0);ms.append(m)
                if last and tops is not None: tops.append(m)
            x=x1 if x1>x else x+w
        y+=hh;row+=1
def creeper(s,rng,a,b,h,n=60,side=-1,th=.27):
    """плющ: плети от земли, листья гроздьями, выше краснеют"""
    a=V(*a);b=V(*b);L=np.linalg.norm(b-a);d=(b-a)/L;nr=np.cross(d,V(0,1,0))*side
    for k in range(max(2,n//14)):
        x=rng.uniform(.08,.92)*L;y=0;H=h*rng.uniform(.55,1.);dx=rng.uniform(-.25,.25);g=0
        while y<H and g<16:
            g+=1;p=a+d*x+nr*th+V(0,y,0)
            for _ in range(1 if g>8 else 2):
                e=rng.normal(size=3)*V(.10,.07,0);u=p+d*e[0]+V(0,e[1],0)+nr*rng.uniform(0,.05);t=y/h+rng.uniform(-.2,.2);l=rng.uniform(.17,.25)*(1-.25*y/h);v=d*rng.uniform(-1,1)+V(0,-.8,0)+nr*.30;v/=np.linalg.norm(v);z=np.cross(v,nr);PR.foil(s,u,v,z/np.linalg.norm(z),nr,l,l*.48,hx(VINE[int(rng.integers(3)) if t<.62 else 3+int(rng.integers(2))]),nr+V(0,.6,0),(1-PR.KEEP,)*2,'heart','green',rng.uniform(.85,1.15))
            y+=rng.uniform(.10,.17);x+=dx*.12+rng.uniform(-.05,.05)
def bits(ms,rng,pts):
    for x,z,q in pts: ms.append(PR.boulder(V(x,q*.38,z),(q,q*.72,q*.88),STN[int(rng.integers(5))],int(rng.integers(1e6)),turn(rng.uniform(0,180)),cuts=11)[0] if q>.14 else rock(RG,V(x,q*.4,z),(q,q*.72,q*.85),STN[int(rng.integers(5))],B,int(rng.integers(1e6)),j=.16,sub=0,bev=.6))
def ruin(i):
    s=S();rng=np.random.default_rng(7500+i);ms=[];T=[]
    if i==0:
        run(ms,rng,(-.15,0,0),(3.5,0,0),lambda u:1.55-.95*u+.12*np.sin(u*14),tops=T);run(ms,rng,(0,0,.22),(0,0,2.75),lambda u:1.50-1.0*u+.10*np.sin(u*11),tops=T);P=[PR.block(rng,(-.05,y+h/2,-.02),(w,h/2-.006,w),STN[k%5],.04,.5) for k,(y,h,w) in enumerate(((-.04,.52,.34),(.48,.48,.325),(.96,.50,.31),(1.46,.44,.30)))]+[PR.block(rng,(-.05,1.98,-.02),(.40,.085,.40),STN[2],.05,.7)];ms+=P+raven(V(-.05,2.06,-.02),35);T+=P[-1:]
        bits(ms,rng,((3.75,.25,.22),(3.4,-.42,.17),(.45,2.7,.19),(-.35,2.95,.15),(1.6,-.45,.13),(4.05,-.12,.11)));s.mesh(ms,.62,dist=.6);creeper(s,rng,(.2,0,0),(2.2,0,0),1.15,60,1)
    else:
        run(ms,rng,(-2.45,0,0),(2.45,0,0),lambda u:1.25-.55*abs(u-.35)*2+.14*np.sin(u*17),tops=T);P=[PR.block(rng,(-2.45,y+h/2,0),(w,h/2-.006,w+.02),STN[k%5],.04,.5) for k,(y,h,w) in enumerate(((-.04,.48,.31),(.44,.42,.295),(.86,.40,.28)))]+[PR.block(rng,(-2.45,1.31,0),(.36,.08,.38),STN[2],.05,.7),PR.boulder(V(-2.45,1.52,0),(.19,.19,.19),STN[4],7510,cuts=18)[0]];ms+=P;T+=P[-2:-1]
        bits(ms,rng,((2.75,.25,.21),(2.5,-.42,.16),(.6,-.44,.15),(-1.1,.45,.13),(3.05,-.1,.11)));s.mesh(ms,.62,dist=.6);creeper(s,rng,(-2.2,0,0),(.4,0,0),1.05,56,1)
    grow(s,rng,T,2,.15);return s.save(f'ruin{i}')
raven=EF.raven
def chapel():
    """часовня без крыши: стены стоят там же, где раньше (они повторены в Graves.cs); окна со стрельчатыми рамами и витражом, каменные скамьи, свечи"""
    s=S();rng=np.random.default_rng(7600);ms=[];T=[]
    win=lambda c,w,y0,y1:lambda x,y:abs(x-c)<w*(1 if y<y1-.45 else max(0,(y1-y)/.45)) and y>y0
    W=[win(c,.40,.95,2.75) for c in(1.5,4.0,6.5)]
    run(ms,rng,(-4,0,2.8),(4,0,2.8),lambda u:3.35-.9*max(0,u-.55)*2-.35*np.sin(u*9)**2,.28,.62,.31,lambda x,y:any(f(x,y) for f in W),T)
    R0=win(2.8,.62,1.05,3.05);run(ms,rng,(-4,0,-2.8),(-4,0,2.8),lambda u:1.0+2.6*min(1,u*1.5)*(1 if u<.86 else .95),.28,.62,.31,R0,T)
    run(ms,rng,(-4,0,-2.8),(.4,0,-2.8),lambda u:.95-.25*np.sin(u*8)**2,.28,tops=T);run(ms,rng,(2.5,0,-2.8),(4,0,-2.8),lambda u:.90-.2*u,.28,tops=T)
    for sg in(-1,1): run(ms,rng,(4,0,sg*1.7),(4,0,sg*2.8),lambda u:2.3-.1*u if sg>0 else 1.5-.2*u,.30,tops=T)
    for x in(-2.75,-.25,2.25): ms+=[PR.block(rng,(x,.42,3.20),(.28,.44,.28),STN[1],.05,.6),PR.block(rng,(x,1.18,3.17),(.25,.33,.24),STN[3],.05,.6),PR.block(rng,(x,1.80,3.12),(.22,.30,.18),STN[0],.05,.6)]
    for c in(-2.5,0,2.5):      # рама окна из клиньев
        pts=[V(c-.46,.95,2.50),V(c-.46,1.45,2.50),V(c-.46,1.95,2.50),V(c-.40,2.36,2.50),V(c-.22,2.70,2.50),V(c,2.98,2.50),V(c+.22,2.70,2.50),V(c+.40,2.36,2.50),V(c+.46,1.95,2.50),V(c+.46,1.45,2.50),V(c+.46,.95,2.50)]
        for k,(p,q) in enumerate(zip(pts[:-1],pts[1:])): e=q-p;ms.append(PR.block(rng,(p+q)/2,(np.linalg.norm(e)/2-.006,.085,.11),STN[(k*2)%5],.022,.35,turn(0,0,np.degrees(np.arctan2(e[1],e[0])))))
        ms.append(PR.block(rng,(c,.90,2.46),(.60,.08,.15),STN[2],.035,.6));ms.append(rod(RG,[V(c,.95,2.78),V(c,2.75,2.78)],[.030,.030],IRN,B,4))
    for c,cs in((-2.5,(0xE8A04A,0xD85A6A,0x8E6AD8)),(0,(0x5A8AE0,0xE8C05A,0xB05AC8))):
        for a in range(2):
            for b_ in range(4):
                if rng.random()<.20: continue
                x0=c-.36+.38*a;y0=1.02+.38*b_;m=loftbox3(RG,V(x0+.17,y0+.17,2.80),V(.165*(1 if b_<3 else .62),.17,.018),cs[(a+b_)%3],B);m.em[:]=.6;ms.append(m)
    for sg in(-1,1):
        H=((.02,.62),(.64,.60),(1.24,.62),(1.86,.66)) if sg>0 else ((.02,.60),(.62,.58),(1.20,.50))
        ms+=[PR.block(rng,(4,y+h/2,sg*1.55),(.31,h/2-.006,.25),STN[(k*3+1)%5],.045,.55) for k,(y,h) in enumerate(H)];y=H[-1][0]+H[-1][1];cp=PR.block(rng,(4,y+.07,sg*1.55),(.40,.08,.34),STN[2],.05,.7);ms.append(cp);T.append(cp)
    put(s,skull0((4.0,2.80,1.55),1.6,90,True))
    # пол плитами, скамьи, жертвенник со свечами у восточной стены
    for x in np.arange(-3.4,4.2,.86):
        for z in np.arange(-2.2,2.5,.86):
            if rng.random()<.86: ms.append(PR.block(rng,(x+rng.uniform(-.03,.03),.0,z+rng.uniform(-.03,.03)),(.41,.05,.41),tuple_mix(STN[int(rng.integers(5))],rng.uniform(.74,.94)),.03,.5,turn(rng.uniform(-2,2),rng.uniform(-1,1),rng.uniform(-1,1)),True))
    al=PR.block(rng,(-3.35,.34,0),(.26,.34,.62),STN[1],.04,.5);tp=PR.block(rng,(-3.35,.74,0),(.34,.07,.74),STN[2],.04,.6);ms+=[al,tp]+carve([al],(-3.35,.36,0),(1,0,0),[[(x*1.5,y*1.1) for x,y in l] for l in MARK['tree']],1.,.034,DRK)
    for z,h,k in((-.46,.22,1.),(-.30,.34,1.2),(.22,.30,1.2),(.40,.18,1.),(.54,.12,.9)): ms+=wax(V(-3.32,.80,z),h,0xF4E8CE,k)
    bits(ms,rng,((.7,-3.0,.18),(2.2,-3.1,.22),(4.45,-2.7,.22),(4.5,2.55,.17),(-4.5,-2.4,.24),(3.3,2.3,.18),(-3.45,-2.35,.16),(1.4,-3.25,.12),(-1.5,3.6,.2)))
    for x,z,y in((-1.4,1.75,4),(1.6,1.95,-7),(-.6,-2.0,3)): ms+=[slat((x,.34,z),(.66,.04,.15),(WOOD,WOOD2)[z>1.8],turn(y))]+[PR.block(rng,(x+sg*.48,.15,z-sg*.48*np.sin(np.radians(y))),(.08,.16,.14),STN[3],.02,.5) for sg in(-1,1)]
    for x,z,h in((-3.45,1.75,.30),(-3.30,1.98,.18),(-3.52,-1.70,.26),(-3.30,-1.92,.15),(3.45,-1.95,.2),(3.30,-2.12,.13)): ms+=wax(V(x,.04,z),h)
    s.mesh(ms,.62,dist=.7);grow(s,rng,T[::2],1,.17,k=10);creeper(s,rng,(-4,0,2.6),(-1.0,0,2.6),2.6,84,1,.05);creeper(s,rng,(1.4,0,2.6),(3.8,0,2.6),1.9,56,1,.05);creeper(s,rng,(-3.6,0,-2.8),(-.8,0,-2.8),.85,44,1,.30);return s.save('chapel0')
def crypt():
    """склеп: ступени, колонны, приоткрытая дверь, внутри зелёный свет, на коньке ворон"""
    s=S();rng=np.random.default_rng(7700);ms=[];T=[];b=[PR.block(rng,(-.65,.10,.05),(.66,.14,1.27),STN[3],.05,.6),PR.block(rng,(.65,.10,.05),(.66,.14,1.27),STN[1],.05,.6),PR.block(rng,(-.36,.08,1.36),(.37,.10,.24),STN[0],.04,.6),PR.block(rng,(.37,.08,1.36),(.36,.10,.24),STN[2],.04,.6)];ms+=b;T+=b
    for sg in(-1,1): run(ms,rng,(sg*1.0,.0,-.95),(sg*1.0,0,.80),lambda u:1.75,.18,.46,.27)
    run(ms,rng,(-1.0,0,-.95),(1.0,0,-.95),lambda u:1.75,.18,.46,.27);run(ms,rng,(-1.0,0,.80),(1.0,0,.80),lambda u:1.75,.18,.40,.27,lambda x,y:abs(x-1)<.42 and y<1.38)
    g=loftbox3(RG,V(0,.75,.68),V(.40,.60,.02),0x3FE07A,B);g.em[:]=.95;ms.append(g);D=0x4A4658
    d=PR.block(rng,(0,0,0),(.20,.62,.045),D,.02,.4);dc=[d]+carve([d],(0,.1,0),(0,0,1),MARK['eye'],.72,.024,0x9A8A5A)+[loftbox3(RG,V(0,y,.045),V(.20,.035,.015),0x9A8A5A,B) for y in(-.40,.42)];q=turn(-38)
    for m in dc: m.v=q.apply(m.v)+V(.30,.82,1.02)
    ms+=dc+[PR.block(rng,(-.22,.82,.86),(.20,.62,.045),D,.02,.4)]+[loftbox3(RG,V(-.22,y,.90),V(.20,.035,.015),0x9A8A5A,B) for y in(.45,1.20)]
    for sg in(-1,1): ms+=[PR.block(rng,(sg*.74,.30,1.04),(.19,.08,.19),STN[2],.03,.5),drum(rng,.37,.98,.135,.128,STN[0],12,.10),drum(rng,.985,1.56,.126,.120,STN[4],12,.10),PR.block(rng,(sg*.74,1.63,1.04),(.19,.075,.19),STN[2],.03,.5)];ms[-3].v+=V(sg*.74,0,1.04);ms[-2].v+=V(sg*.74,0,1.04)
    ar=PR.block(rng,(0,1.82,.04),(1.28,.115,1.20),STN[2],.05,.7);ms.append(ar);F=stele(rng,[(-1.24,1.92),(1.24,1.92),(.0,2.66)],1.02,1.24,STN[1],0,.03);bk=stele(rng,[(-1.24,1.92),(1.24,1.92),(.0,2.66)],-1.16,-1.0,STN[1],0,.03)
    ms+=[bk,F]
    for sg in(-1,1): P=plane((0,2.72,-1.28),(0,2.72,1.34),(sg*1.46,1.90,1.34),(sg*1.46,1.90,-1.28));t=tiles(rng,P,5,8,(0x6E6A84,0x5E5A74,0x7E7A92,0x565470),'slab',lap=1.3,th=.055,lift=.04,tone=COOL,odd=(0x6E8E4A,.12),skew=3.);ms.append(t);T.append(t)
    rg=[PR.block(rng,(0,2.73,z),(.115,.085,.33),STN[k%5],.035,.6,turn(rng.uniform(-3,3))) for k,z in enumerate((-.98,-.32,.34,1.0))];ms+=rg;T+=rg;ms+=raven(V(0,2.80,.95),200,1.35)
    sk=skull0((0,0,0),1.6,180,True)
    for m in sk: m.v=m.v+V(0,2.18,1.26)
    put(s,sk)
    for x,z,h,k in((.98,1.12,.24,1.1),(1.10,1.0,.14,1.),(-1.0,1.10,.16,1.),(-.86,1.22,.28,1.2),(-1.12,1.24,.11,.9)): ms+=wax(V(x,.22,z),h,0xF4E8CE,k)
    bits(ms,rng,((1.46,.9,.17),(-1.5,.6,.20),(1.40,-1.1,.18),(-1.3,1.55,.13)));s.mesh(ms,.62,dist=.7);grow(s,rng,T,3,.17,.5,16);creeper(s,rng,(1.0,0,-.8),(1.0,0,.6),1.6,44,-1,.20);creeper(s,rng,(-1.0,0,.6),(-1.0,0,-.8),1.5,44,-1,.20);return s.save('crypt0')
def portal():
    """кольцо некроманта: клинья кладки со сколами, рёбра-шипы, рогатый череп в замке свода, корни с багровым листом. Знаки и вихрь рисует игра: знаки ложатся на камни через один"""
    s=S();rng=np.random.default_rng(7800);ms=[];T=[];C=V(0,2.45,0);n=20;K=(0x6A6684,0x5C5874,0x767292);DK=(0x37334C,0x403B57)
    for k in range(n):       # на камнях с нечётным номером будут знаки: они ровнее, темнее и выступают к игроку
        a=(k+.5)*18+rng.uniform(-.8,.8);sg=k%2==1;r0,r1=(1.80,2.46) if sg else (1.84,2.40+rng.uniform(0,.08));h=np.radians(8.7);w=lambda r:r*np.tan(h);m=stele(rng,[(r0-2.1,-w(r0)),(r1-2.1,-w(r1)),(r1-2.05,-w(r1)*.45),(r1-2.05,w(r1)*.45),(r1-2.1,w(r1)),(r0-2.1,w(r0))],.32 if sg else .26,-.36 if sg else -.27+rng.uniform(-.03,.03),DK[k//2%2] if sg else K[k//2%3],0 if sg else 3,.045,R.from_euler('z',a,degrees=True),off=(0,0,0))
        e=V(np.cos(np.radians(a)),np.sin(np.radians(a)),0);m.v=m.v+C+e*2.1;ms.append(m)
        if e[1]>-.2: T.append(m)
        if not sg and not 232<a<308 and abs(a-90)>14: l=.62 if k%4==0 else .44;f=V(-e[1],e[0],0)*(1 if e[0]>0 else -1);ms+=[rod(RG,[C+e*2.34,C+e*(2.42+l*.35)+f*.03,C+e*(2.42+l*.75)+f*.13,C+e*(2.42+l)+f*.27],[.115,.092,.052,.004],[0x8A7E72,BN2,BN],B,7,crease=30)]
    # помост из плит в две ступени, тумбы, рёбра по бокам
    for y,x1,z0,z1,h,nx in((.09,2.10,-1.50,.80,.10,6),(.27,1.66,-.86,.66,.09,5)):
        w=2*x1/nx
        for i in range(nx):
            for z,dz in((z0+.24,.235),((z0+.48+z1)/2,(z1-z0-.48)/2-.006)): b=PR.block(rng,(-x1+w*(i+.5),y+rng.uniform(-.012,.012),z),(w/2-.008,h,dz),(0x6E6A86,0x625E7A,0x7C7894)[int(rng.integers(3))],.03,.6,turn(0,rng.uniform(-1,1),rng.uniform(-1,1)));ms.append(b);T.append(b)
    for sg in(-1,1):
        for y,h,w in((.24,.26,.55),(.74,.23,.50),(1.12,.15,.47)): b=PR.block(rng,(sg*2.05,y,0),(w,h-.006,w),K[int(rng.integers(3))],.05,.6,turn(rng.uniform(-3,3)));ms.append(b)
        b=PR.block(rng,(sg*2.05,1.32,0),(.60,.075,.60),0x8A86A4,.04,.7);ms.append(b);T.append(b);ms+=carve([ms[-3]],(sg*2.05,.74,0),(0,0,-1),MARK['eye'],1.7,.036,DRK)
        for k in range(3): ms.append(rod(RG,[V(sg*(2.44+.32*k),-.02,.22-.32*k),V(sg*(2.72+.34*k),.45-.06*k,.14-.33*k),V(sg*(2.78+.33*k),.98-.18*k,.04-.34*k),V(sg*(2.62+.29*k),1.62-.34*k,-.06-.35*k)],[.14,.12,.085,.004],[0xA89A86,BN2,BN],B,8,crease=30))
        for x,z,k,y in((1.30,-1.72,1.5,.14),(1.72,-1.46,1.4,.15),(.98,-1.80,1.1,.11),(2.34,-1.02,1.6,.17),(2.02,-1.30,1.2,.13)): put(s,skull0((sg*x,y,z),k,rng.uniform(-30,30),False,120))
        for x,z,y,h,k in((.95,-.66,.36,.26,1.4),(1.14,-.52,.36,.16,1.2),(1.42,-.70,.36,.12,1.2),(1.78,-1.12,.19,.22,1.3),(1.86,-.30,1.39,.24,1.4),(2.12,-.42,1.39,.15,1.2),(2.34,-.24,1.39,.30,1.4)): ms+=wax(V(sg*x,y,z),h,0xF4E8CE,k)
    # рогатый череп в замке свода
    h=C+V(0,2.42,-.24);e=lambda x,y,z:h+V(x,y,-z);c=0xE6DAC2
    ms.append(sculpt(RG,[ell(e(0,.10,.0),(.40,.33,.32),c,B,k=.06),cone(e(0,.02,.12),e(0,-.46,.34),.29,.16,c,B,k=.10,flat=(1.05,1,.8)),ell(e(0,-.50,.32),(.18,.10,.13),BN2,B,k=.05)]+[ell(e(sg*.20,.155,.24),(.17,.07,.12),BN2,B,turn(0,0,-sg*16),k=.05) for sg in(-1,1)]+[ell(e(sg*.17,.03,.31),(.115,.095,.13),PIT,B,turn(0,0,-sg*14),k=.02,sub=True) for sg in(-1,1)]+[ell(e(sg*.055,-.42,.48),(.035,.085,.07),PIT,B,k=.01,sub=True) for sg in(-1,1)],.031,1500,crease=34))
    for sg in(-1,1):
        ms.append(P_(rock(RG,e(sg*.17,.03,.25),(.060,.050,.04),0xFF4A3A,B,4,j=.03)));t=np.linspace(0,1,15);H=[np.array([.28,.24,0.]),np.array([.74,.40,.0]),np.array([1.10,.86,.05]),np.array([1.06,1.36,.13]),np.array([.70,1.70,.22])]
        from scipy.interpolate import CubicSpline
        q=CubicSpline(np.linspace(0,1,5),np.array(H))(t);r_=.175*(1-t**1.5)*(1+.085*(np.arange(15)%2))+.004;ms.append(rod(RG,[e(sg*a,b,z) for a,b,z in q],list(r_),[(0x3A3044,0x453A4C)[i%2] if u<.36 else (0x6E5E58,0x5E5050)[i%2] if u<.58 else (0x9A8A74,0x857662)[i%2] if u<.80 else BN for i,u in enumerate(t)],B,10,crease=24))
    for k in range(5): x=(k-2)*.07;ms.append(rod(RG,[e(x,-.55,.36-.5*abs(x)),e(x,-.68,.35-.5*abs(x))],[.034,.006],0xFBF3DE,B,4))
    # железный обруч держит череп, обрывки цепей
    for sg in(-1,1):
        for k in range(7): p=C+V(sg*(1.02+.012*k),-.02+1.70-.150*k,-.34);ms.append(rod(RG,[p+V(0,.075,0),p+(V(.040,0,0) if k%2 else V(0,0,.040)),p-V(0,.075,0),p-(V(.040,0,0) if k%2 else V(0,0,.040)),p+V(0,.075,0)],[.016]*5,IRN2,B,4))
        ms+=lamp(C+V(sg*1.10,.66,-.34),1.5)
    bits(ms,rng,((-2.9,-1.0,.20),(3.05,-.9,.17),(-3.4,-.1,.24),(2.5,-1.7,.13),(-2.4,-1.75,.15)));s.mesh(ms,.6,dist=.7);grow(s,rng,T,2,.15,.55,14)
    # корни поднимаются по кольцу слева
    for x0,a0,a1,z in((-2.7,206,164,-.33),(2.75,-28,64,-.34)):
        an=np.radians(np.linspace(a0,a1,9));P=[V(x0,0,-.62),V(x0*.94,.5,-.52)]+[C+V(np.cos(a)*(2.13+.17*np.sin(i*1.9)),np.sin(a)*(2.13+.17*np.sin(i*1.9)),z-.05*(i%2)) for i,a in enumerate(an) if C[1]+np.sin(a)*2.13>.9]
        s.mesh([rod(RG,P,list(np.linspace(.085,.012,len(P))),[0x4A3A40,0x5E4A4C],B,6,crease=50)],.5,dist=.4)
        for p in P[1:]:
            for _ in range(5): u=p+rng.normal(size=3)*V(.11,.13,.03)+V(0,0,-.05);s.leaf(u,V(rng.uniform(-.8,.8),-1,-.3),V(0,0,-1),rng.uniform(.14,.23),.070,hx((0x2F4A44,0x3C5A4C,0x7A2E48,0x8E3A4E,0x5A3458)[int(rng.integers(5))],rng.uniform(.85,1.1)),V(rng.uniform(-.4,.4),rng.uniform(0,.6),-1),.3)
    return s.save('portal1')
ALL=dict({f'grave{i}':(grave,i) for i in range(8)},gravelamp=(gravelamp,),candles=(candles,),ruin0=(ruin,0),ruin1=(ruin,1),chapel0=(chapel,),crypt0=(crypt,),portal1=(portal,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1200:])
