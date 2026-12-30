"""Камень и кость вблизи: колонны, рёбра и череп дракона, гора золота. Камера у боссов стоит у самой земли,
поэтому рёбра камней сколоты, барабаны колонн с желобками, знаки вырезаны по поверхности. Знаки выдуманы.
stones.py [имена] собирает только нужное; потом lean.py (column, ribs, dskull)."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from wood import *
from road import turn,slat,tuple_mix,GOLD
from courts import crystalset,LIME,SAND,AMB,coin,BONE
SANDY=0xD6B884;TEAL=0x2E8C8A;RUST=0xB4442E;DUSTY=0xD9B672
def shaded(m,vc): m.cc=np.clip(vc,0,1)[m.f];return m
def carve(ms,at,face,lines,k,w=.03,col=0x6A4E30,glow=None,em=.9,out=.006,up=(0,1,0)):
    """резьба: ломаные линии ложатся на поверхность камня лучами со стороны face; glow — светящаяся нить на дне"""
    t=trimesh.util.concatenate([trimesh.Trimesh(m.v,m.f,process=False) for m in ms]);I=trimesh.ray.ray_pyembree.RayMeshIntersector(t);n=np.array(face,float);n/=np.linalg.norm(n);x=np.cross(up,n);x/=np.linalg.norm(x);y=np.cross(n,x);o=[]
    def hit(p):
        q=V(*at)+x*p[0]*k+y*p[1]*k;loc,_,tri=I.intersects_location([q+n*4],[-n],multiple_hits=False);return (loc[0],t.face_normals[tri[0]]) if len(loc) else None
    for line in lines:
        P=[]
        for a,b in zip(line[:-1],line[1:]):
            a,b=np.array(a,float),np.array(b,float);m=max(1,int(np.ceil(np.linalg.norm(b-a)*k/.12)));P+=[a+(b-a)*j/m for j in range(m)]
        P.append(np.array(line[-1],float));H=[hit(p) for p in P];closed=np.allclose(line[0],line[-1])
        for q,(ww,oo,c,e) in enumerate(((w,out,col,0),(w*.45,out*1.8,glow,em)) if glow else ((w,out,col,0),)):
            L=[];run=[]
            for h in H+[None]:
                if h is None:
                    if len(run)>1: L.append(run)
                    run=[]
                else: run.append(h)
            for run in L:
                X=np.array([h[0]+h[1]*oo for h in run]);N=np.array([h[1] for h in run]);D=np.gradient(X,axis=0)
                if closed and len(run)==len(H): D[0]=D[-1]=X[1]-X[-2]
                S_=np.cross(D,N);S_/=np.linalg.norm(S_,axis=1)[:,None]+1e-9;v=np.vstack([X-S_*ww*.5,X+S_*ww*.5]);m=len(X);f=[]
                for j in range(m-1):
                    for tr in([j,j+1,m+j+1],[j,m+j+1,m+j]): f.append(tr if np.cross(v[tr[1]]-v[tr[0]],v[tr[2]]-v[tr[0]])@N[j]>0 else tr[::-1])
                o.append(M(v,np.array(f),np.tile(hexc(c),(len(f),1)),wrow(RG,2*m,B),np.full(len(f),float(e)),60))
    return o
def ringl(x,y,r,n=9): return tuple((x+r*np.cos(a),y+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n))
# выдуманные знаки-картинки, чтобы не походили на настоящие руны: горы под солнцем, спираль, глаз, кристалл, волны
SIGNS=((((-.38,-.26),(-.16,.08),(-.03,-.10),(.13,.16),(.38,-.26),(-.38,-.26)),ringl(-.10,.33,.085)),
    (tuple(((.05+.052*a)*np.cos(a),(.05+.052*a)*np.sin(a)) for a in np.linspace(0,2*np.pi*1.12,16)),),
    (((-.36,0),(-.17,.17),(.0,.21),(.17,.17),(.36,0),(.17,-.17),(.0,-.21),(-.17,-.17),(-.36,0)),ringl(0,0,.085)),
    (((0,.40),(.20,.16),(.13,-.32),(-.13,-.32),(-.20,.16),(0,.40)),((-.20,.16),(0,.04),(.20,.16)),((0,.04),(0,-.32))),
    tuple(((-.32,y-.03),(-.20,y+.06),(-.06,y-.04),(.08,y+.06),(.22,y-.04),(.33,y+.04)) for y in(.17,-.01,-.19)))
def drum(rng,y0,y1,r0,r1,col,n=18,flute=.10,top=None,bot=None,wear=.35):
    """барабан колонны: желобки темнее гребней, край местами сколот; top — рваный слом"""
    a=np.arange(n)*2*np.pi/n;fl=np.where(np.arange(n)%2==0,1,1-flute);c=hexc(col);H=y1-y0;L=[];C=[]
    chip=lambda:np.where(rng.random(n)<wear,rng.uniform(.03,.13,n),0)
    ct,cb=chip(),chip()
    for y,r,k,q in((y0,r0*.965,.80,cb*0),(y0+.035,r0,1.02,cb*1.2),(y0+H*.5,(r0+r1)/2,1.,0),(y1-.035,r1,1.05,ct*1.2),(y1,r1*.965,1.16,ct*0)):
        z=np.full(n,y)-(ct*.55 if y==y1 or y==y1-.035 else 0)+(cb*.4 if y<=y0+.035 else 0)
        if top is not None and y>=y1-.035: z=z+top(a)
        L.append(np.c_[np.cos(a)*r*fl*(1-q*.6),z,np.sin(a)*r*fl*(1-q*.6)]);C.append(c[None]*(k*np.where(np.arange(n)%2==0,1.05,.74)*(1+(rng.random(n)-.5)*.10))[:,None])
    m=loft(RG,L,col,B,crease=16);vc=np.vstack(C+[c[None]*.8,c[None]*1.12]);
    if top is not None:      # светлый излом
        k=len(L)*n+1;m.v[k]=m.v[(len(L)-1)*n:len(L)*n].mean(0)-V(0,.05,0)
    return shaded(m,vc)
def ringb(y,r,h,col,n=18,bulge=.012): a=np.arange(n)*2*np.pi/n;g=lambda y,r:np.c_[np.cos(a)*r,np.full(n,y),np.sin(a)*r];return loft(RG,[g(y,r),g(y+h*.2,r+bulge),g(y+h*.8,r+bulge),g(y+h,r)],[tuple_mix(col,.85),col,tuple_mix(col,1.12)],B,cap=False,crease=24)
def blk(rng,c,h,col,y=0,bev=.05,chip=.45,rot=None): return block(rng,c,h,col,bev,chip,rot or turn(y))
def rubble(rng,n,r0,r1,cols,q0=.09,q1=.20,sx=1.,sz=1.): 
    o=[]
    for k in range(n): t=k*6.283/n+rng.uniform(-.3,.3);d=rng.uniform(r0,r1);q=rng.uniform(q0,q1);w=(V(np.cos(t)*d*sx,q*.32,np.sin(t)*d*sz),(q,q*.72,q*.86),cols[k%len(cols)]);z=int(rng.integers(1e5));o.append(boulder(*w,z,turn(k*37),cuts=13)[0] if k%3==0 else rock(RG,*w,B,z,turn(k*37),j=.16,sub=0,bev=.8))
    return o
def petals(rng,y,r0,r1,h,n,cols):
    """капитель: лепестки раскрываются под плитой"""
    o=[]
    for k in range(n):
        a=k*2*np.pi/n;d=V(np.cos(a),0,np.sin(a));e=V(-d[2],0,d[0]);w=np.pi*r1/n*1.02;P=[(y,r0,w*.62),(y+h*.55,r0*.35+r1*.65,w*1.0),(y+h*.92,r1,w*.62),(y+h*.98,r1*1.05,.004)];v=[];
        for Y,R_,W in P: v+=[d*R_-e*W+V(0,Y,0),d*(R_+.028)+V(0,Y-.01,0),d*R_+e*W+V(0,Y,0)]
        f=[];c=[];col=cols[k%len(cols)]
        for j in range(3):
            i=3*j;f+=[[i,i+3,i+4],[i,i+4,i+1],[i+1,i+4,i+5],[i+1,i+5,i+2]];c+=[tuple_mix(col,(.8,1.,1.15)[j]*z) for z in(.9,1.,1.08,.96)]
        v=np.array(v);f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@d;f[nn<0]=f[nn<0][:,::-1];o.append(M(v,f,np.array([hexc(x) for x in c]),wrow(RG,12,B),None,30))
    return o
def column(i):
    """колонна храма: барабаны с желобками, расписные пояса, капитель с лепестками; вторая сломана, верх лежит в песке"""
    s=S();rng=np.random.default_rng(3300+i);c=SANDY;ms=[blk(rng,(0,.10,0),(.47,.15,.47),0xC4A674,3),blk(rng,(.01,.30,0),(.385,.06,.385),0xC8AA74,5),ringb(.35,.365,.08,0xCEB27C)]
    if i==0:
        Y=[.43,.98,1.50,2.02,2.50]
        for k in range(4): m=drum(rng,Y[k],Y[k+1]-.012,.315-.012*k,.305-.012*k,(c,0xCCAE78,0xDAC08C,0xCEB27C)[k]);q=turn(k*7,rng.uniform(-.8,.8),rng.uniform(-.8,.8));m.v=q.apply(m.v-V(0,Y[k],0))+V(rng.uniform(-.012,.012),Y[k],rng.uniform(-.012,.012));ms.append(m)
        ms+=[ringb(1.00,.322,.13,TEAL),ringb(1.135,.318,.045,GOLD),ringb(1.88,.300,.11,TEAL),ringb(1.835,.302,.04,RUST),ringb(2.42,.292,.06,GOLD)]
        core=drum(rng,2.46,2.80,.25,.36,0xCDB07C,14,.02);ms.append(core);ms+=petals(rng,2.48,.27,.47,.33,9,(TEAL,0xE2C080))
        ms+=[blk(rng,(0,2.88,0),(.40,.05,.40),0xC8AA74,4),blk(rng,(0,3.02,0),(.52,.10,.52),0xD4B67E,4,.06,.6)]
        cols=ms[3+0:7];ms+=carve(cols,(0,1.50,0),(0,0,1),SIGNS[3],.42,.028)+carve(cols,(0,1.50,0),(0,0,-1),SIGNS[1],.36,.028)+carve(cols,(0,.72,0),(1,0,.25),SIGNS[4],.34,.026)+carve(cols,(0,.72,0),(-1,0,-.2),SIGNS[2],.34,.026)
        ms+=rubble(rng,4,.52,.68,SAND,.07,.13)
    else:
        top=lambda a:.13*np.cos(a+.7)+.05*np.sin(a*3+1)+.05*np.sin(a*5);m0=drum(rng,.43,.95,.315,.305,c);m1=drum(rng,.96,1.32,.303,.298,0xCCAE78,top=top);ms+=[m0,m1,ringb(.98,.312,.10,TEAL)]
        ms+=carve([m0],(0,.68,0),(0,0,1),SIGNS[0],.40,.028)
        for (x,y,z),yaw,L,k in(((.88,.21,.40),24,.30,0),((1.42,.17,.72),-12,.22,1)): m=drum(rng,-L,L,.29-.01*k,.285-.01*k,(0xD0B07C,c)[k],top=(None if k==0 else lambda a:.05*np.sin(a*4)));b=ringb(-L*.2,.297-.01*k,.09,RUST if k==0 else GOLD);[setattr(q,'v',turn(yaw,4,90).apply(turn(k*40).apply(q.v))+V(x,y,z)) for q in(m,b)];ms+=[m,b]
        ms.append(blk(rng,(-.60,.13,.46),(.24,.09,.20),0xD4B67E,28,.06,.7,turn(28,14,8)));ms+=rubble(rng,6,.50,.78,SAND,.08,.17)
    s.mesh(ms,.70,moss=(DUSTY,.82,2.6),dist=.5);tufts_(s,rng,ground_(rng,3 if i==0 else 5,.52,.66),.20,(0xB8A050,0xA08A44,0xC8B468),5,.020);return s.save(f'column{i}')
def ground_(rng,n,r0,r1):
    o=[]
    for k in range(n): a=rng.uniform(0,6.28);r=rng.uniform(r0,r1);o.append((V(np.cos(a)*r,0,np.sin(a)*r),V(np.cos(a)*.3,1,np.sin(a)*.3)))
    return o
def shaft(rng,y0,y1,r0,r1,col,brk=None,n=5):
    """четырёхгранный столб со сколотыми рёбрами: у каждого угла фаска, местами выбоины"""
    L=[];C=[];c=hexc(col);Y=np.linspace(y0,y1,n)
    for j,y in enumerate(Y):
        t=j/(n-1);r=r0+(r1-r0)*t;ring_=[];cc=[]
        for q,(sx,sz) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
            b=r*(.10+(.16*rng.random() if rng.random()<.45 else 0));A=V(sx*r,y,sz*(r-b));D=V(sx*(r-b),y,sz*r);A,D=(D,A) if q%2==0 else (A,D);A,D=(A,D) if q%2 else (A,D);ring_+=[D,A] if q%2==0 else [A,D];cc+=[1.12,1.12]
        P=np.array(ring_);a=np.arctan2(P[:,2],P[:,0]);o=np.argsort(a);P=P[o]
        if brk is not None and j==n-1: P[:,1]+=brk(P)
        L.append(P);C.append(np.tile(c,(8,1))*(.92+.16*rng.random((8,1)))*(1+.10*t))
    m=loft(RG,L,col,B,crease=12);return shaded(m,np.vstack(C+[c[None]*.8,c[None]*1.15]))
def flame_(rng,c,k,cols=((0xFF7A2A,0xFFB03A),(0xFFC040,0xFFE890)),n=6):
    o=[]
    for j,(cc,z) in enumerate(zip(cols,(1.,.62))):
        for i in range(n if j==0 else 3): t=i*2*np.pi/(n if j==0 else 3)+j*.5;d=V(np.cos(t),0,np.sin(t));h=k*z*rng.uniform(.8,1.25);m=rod(RG,[V(*c)+d*.13*k*z,V(*c)+d*.17*k*z+V(0,.32*h,0),V(*c)+d*.07*k*z+V(0,.70*h,0),V(*c)-d*.02*k+V(0,1.05*h,0)],[.10*k*z,.115*k*z,.06*k*z,.004],[cc[0],tuple_mix(cc[0],1.1),cc[1]],B,5,crease=26);m.em[:]=.9;o.append(m)
    return o
def stela(i=0):
    """столб двора: 0 с огнём в медной чаше на лепестках, 1 опрокинут"""
    s=S();rng=np.random.default_rng(3500+i);ms=[blk(rng,(0,.11,0),(.45,.14,.45),0xC9A56E,3,.06,.5),blk(rng,(0,.30,0),(.36,.06,.36),0xCCAA72,6),ringb(.35,.335,.07,0xCEB27C)]
    if i==0:
        a=drum(rng,.41,.93,.30,.292,SANDY,16);b=drum(rng,.94,1.46,.290,.282,0xD0B07C,16);ms+=[a,b,ringb(.60,.306,.10,TEAL,16),ringb(.71,.304,.035,GOLD,16),ringb(1.28,.294,.05,GOLD,16),ringb(1.335,.292,.08,RUST,16)]
        ms+=carve([a,b],(0,1.10,0),(0,0,1),SIGNS[2],.34,.026)+carve([a,b],(0,1.10,0),(0,0,-1),SIGNS[0],.34,.026)+petals(rng,1.40,.25,.42,.24,8,(0xE2C080,TEAL));ms.append(blk(rng,(0,1.60,0),(.31,.05,.31),0xCCAA72,10))
        n=14;a_=np.arange(n)*2*np.pi/n;g=lambda y,r,z=0:np.c_[np.cos(a_)*r,np.full(n,y)+z*(np.arange(n)%2),np.sin(a_)*r];ms.append(loft(RG,[g(1.63,.23),g(1.69,.20),g(1.80,.33),g(1.92,.41),g(1.97,.43,.015),g(1.975,.375),g(1.88,.30)],[0x8A5228,0xA8683A,0xC8864A,0xE0A85A,0xF0C070,0x3A2214],B,crease=22));ms+=[rock(RG,V(np.cos(t)*.20,1.91,np.sin(t)*.20),(.09,.05,.08),0x2A1C18,B,k,turn(k*50),j=.15,sub=0) for k,t in enumerate(np.arange(6)*1.05)]
        # пламя рисуют листы (Flame.cs), здесь только жар между углями
        m=loft(RG,[g(1.90,.30),g(1.93,.16),g(1.94,.02)],[0xC8401A,0xFF9A2E,0xFFE08A],B,crease=40);m.em[:]=.9;ms.append(m)
    else:
        m=drum(rng,.41,.92,.30,.292,SANDY,16,top=lambda a:.10*np.cos(a+2)+.04*np.sin(a*4));ms+=[m,ringb(.56,.306,.09,TEAL,16)]+carve([m],(0,.72,0),(0,0,1),SIGNS[4],.30,.024)
        for z,L,y,c in((.98,.40,9,0xD0B07C),(1.92,.34,-15,SANDY)):
            q=turn(y,88);p=[drum(rng,-L,L,.292,.280,c,16),ringb(-L*.4,.300,.08,RUST,16),ringb(L*.5,.292,.04,GOLD,16)]
            for w in p: w.v=q.apply(turn(z*30).apply(w.v))+V(.05*(-1)**int(z),.23,z);ms.append(w)
    ms+=rubble(rng,6,.56,.74,SAND,.08,.17);s.mesh(ms,.68,moss=(DUSTY,.86,2.6),dist=.5);tufts_(s,rng,ground_(rng,3,.55,.7),.20,(0xB8A050,0xA08A44,0xC8B468),5,.020);return s.save(f'stela{i}')
def bone(rng,P,rs,n=8,sub=2,dirt=.0,flat=1.,c=(0x9A8264,0xD8C6A2,0xF2E6CC)):
    """кость: продольные выемки, основание потемнело от земли, кончик светлее"""
    b=Bole(rng,P,rs,'dead',n,.16,.25,sub,crease=30,grain=.05);C=[hexc(x) for x in c];d=np.clip((b.G-.84)/.16,0,1)[...,None];h=np.clip((b.R[...,1]-dirt)/.45,0,1)[...,None];v=(C[0]*(1-d)*.6+C[1]*(1-d)*.4+C[2]*d)*(.62+.38*h)*(1+(rng.random(d.shape)-.5)*.08);v=v.reshape(-1,3);b.m.cc=np.clip(np.vstack([v,C[1][None]])[b.m.f],0,1);return b
def ribs(i=0):
    """остов дракона: хребет с отростками, толстые изогнутые рёбра в трещинах, часть обломана"""
    s=S();rng=np.random.default_rng(3700);ms=[];Z=[-1.25+.56*k for k in range(5)];H=[1.42,1.56,1.50,1.30,1.02]
    for k,(z,h) in enumerate(zip(Z,H)):
        w=(.86,.98,.96,.84,.64)[k];tl=turn(rng.uniform(-6,6),(-10,-4,2,7,12)[k],rng.uniform(-4,4))
        g=[ell((0,0,0),(.15,.135,.20),0xD8C6A2,B,k=.03),ell((0,-.02,.17),(.17,.15,.05),0xF2E6CC,B,k=.03),ell((0,-.02,-.17),(.17,.15,.05),0xF2E6CC,B,k=.03),cone((0,.05,.02),(0,.40,-.16),.075,.025,0xE8DABA,B,k=.05,flat=(.55,1,1.2)),cone((.08,.04,0),(.30,.12,-.05),.06,.03,0xE8DABA,B,k=.04),cone((-.08,.04,0),(-.30,.12,-.05),.06,.03,0xE8DABA,B,k=.04)]
        m=sculpt(RG,g,.045,130,noise=.012,nf=12,seed=k,crease=26,jit=.08);m.v=tl.apply(m.v)+V(0,h,z);ms.append(m)
        for sg in(-1,1):
            if k==4 and sg>0: continue
            t=np.linspace(0,1,7);P=[V(sg*(.10+w*np.sin(x*np.pi*.62)),h*np.cos(x*np.pi*.50)**.8+.02-(.14 if x>.95 else 0),z-.22*x*x+.05*np.sin(x*5+k)) for x in t];rs=[.098,.088,.092,.088,.080,.066,.045];stop=7 if (k*2+sg)%5 else 4
            b=bone(rng,P[:stop],rs[:stop],6,1);ms.append(b.m)
            if stop<7:      # обломок лежит под своим ребром
                e=P[stop-1];ms.append(rock(RG,e+V(sg*.02,-.02,0),(.085,.07,.08),0xC8B48E,B,k,j=.35,sub=0));ms.append(bone(rng,[V(sg*(w*.75),.05,z+.10),V(sg*(w*1.0),.09,z+.34),V(sg*(w*1.12),.05,z+.62)],[.085,.075,.03],7,2,-.3).m)
    ms+=[bone(rng,[V(.0,.05,1.52),V(.05,.09,1.80),V(-.02,.05,2.02)],[.09,.07,.03],7,2,-.3).m]
    for k in range(9): a=k*.7;q=rng.uniform(.10,.20);ms.append(rock(RG,V(np.cos(a)*(.75+.25*rng.random()),q*.25,np.sin(a)*1.35),(q,q*.6,q*.85),(0x5A5058,0x4A424C)[k%2],B,3710+k,turn(k*37),j=.16,sub=0,bev=.8))
    s.mesh(ms,.62,moss=(0x8A7E7A,.92,3.),dist=.5);return s.save('ribs0')
def dskull():
    """череп дракона: надбровья, скулы, ноздри, зубы разной длины, рога кольцами, нижняя челюсть лежит отдельно"""
    s=S();rng=np.random.default_rng(3800);HOT=0xFF6A1E;c=0xDCCCA8;c2=0xC2AC84;dk=0x1E1614
    g=[ell((0,.66,-.10),(.40,.32,.44),c,B,k=.08),cone((0,.62,.18),(0,.44,1.12),.27,.17,c,B,k=.10,flat=(1.05,.72,1)),cone((0,.76,.10),(0,.56,.98),.075,.05,0xEADCBC,B,k=.06),ell((0,.52,1.10),(.175,.10,.13),c,B,k=.05)]
    for sg in(-1,1): g+=[cone((sg*.12,.83,-.08),(sg*.275,.755,.33),.080,.040,0xE8DABA,B,k=.10),cone((sg*.33,.55,.30),(sg*.36,.52,-.22),.07,.085,c2,B,k=.05),ell((sg*.265,.70,.24),(.10,.095,.14),dk,B,k=.02,sub=True),ell((sg*.075,.555,1.17),(.045,.050,.085),dk,B,k=.012,sub=True),ell((sg*.33,.66,-.10),(.07,.09,.12),dk,B,k=.03,sub=True)]
    g.append(ell((0,.30,.40),(.17,.10,.62),dk,B,k=.03,sub=True));m=sculpt(RG,g,.032,1200,noise=.010,nf=16,crease=28,jit=.06);h=np.clip((m.v[:,1]-.25)/.6,0,1);m.fc=np.clip(m.fc*(.78+.26*h[m.f].mean(1))[:,None],0,1);ms=[m]
    for sg in(-1,1):
        e=rock(RG,V(sg*.235,.69,.24),(.055,.050,.06),HOT,B,3,j=.05,sub=1);e.em[:]=1;ms.append(e)
        P=[V(sg*.24,.88,-.22),V(sg*.42,1.10,-.40),V(sg*.58,1.30,-.72),V(sg*.62,1.52,-1.02),V(sg*.52,1.82,-1.20)];b=Bole(rng,P,[.145,.120,.092,.060,.012],'oak',8,.10,.6,2,crease=26);R_=b.R;n=b.n      # кольца на рогах
        ms.append(b.m)
        for j in range(1,7): p=b.X[j];ms.append(rod(RG,[p-b.T[j]*.020,p,p+b.T[j]*.020],[b.r[j]*1.0,b.r[j]*1.15,b.r[j]*1.0],0x9A8260,B,8,crease=20))
        ms.append(Bole(rng,[V(sg*.36,.66,-.30),V(sg*.54,.70,-.46),V(sg*.62,.80,-.66)],[.075,.05,.006],'oak',6,.10,.3,2).m)
        for k in range(8): z=.30+.112*k;x=.268-.115*k/7;L=(.13,.20,.14,.24,.13,.18,.30,.16)[k];ms.append(rod(RG,[V(sg*x,.46-.012*k,z),V(sg*x*1.10,.46-.012*k-L*.5,z+.02),V(sg*x*1.02,.46-.012*k-L,z-.02)],[.036,.028,.002],[0xD8C49A,0xFFF4DC],B,5,crease=26))
    # нижняя челюсть лежит на земле, чуть сдвинута
    jw=[]
    for sg in(-1,1):
        jw.append(bone(rng,[V(sg*.36,.34,-.28),V(sg*.37,.13,-.10),V(sg*.31,.09,.36),V(sg*.19,.08,.84),V(sg*.05,.08,1.04)],[.085,.095,.085,.070,.055],8,2,-.35).m)
        for k in range(6): z=.22+.135*k;x=.325-.20*(k/5)**1.2;jw.append(rod(RG,[V(sg*x,.13,z),V(sg*x*.98,.13+(.10,.15,.09,.17,.10,.14)[k],z+.015)],[.032,.002],[0xF4E8CC],B,5,crease=26))
    q=turn(5)
    for m in jw: m.v=q.apply(m.v)+V(.03,0,.06)
    ms+=jw
    for k in range(7): a=k*.9+.4;z=rng.uniform(.09,.17);ms.append(rock(RG,V(np.cos(a)*.62,z*.25,np.sin(a)*.70+.2),(z,z*.6,z*.85),(0x5A5058,0x4A424C)[k%2],B,3810+k,turn(k*37),j=.16,sub=0,bev=.8))
    s.mesh(ms,.68,moss=(0x8A7E7A,.95,3.),dist=.5);return s.save('dskull0')
def coin_(rng,p,rot,r=.075,col=0xFFCF48):
    """монета: светлый ободок и чуть утопленная середина"""
    n=8;a=np.arange(n)*2*np.pi/n;g=lambda y,k:rot.apply(np.c_[np.cos(a)*r*k,np.full(n,y),np.sin(a)*r*k])+p;v=np.vstack([g(-.014,1.),g(.014,.97),[p]]);z=rng.uniform(.86,1.14);f=[];cc=[];C=[np.clip(hexc(col)*q*z,0,1) for q in(.70,1.16,.84)]
    for i in range(n): j=(i+1)%n;f+=[[i,n+j,j],[i,n+i,n+j],[n+i,2*n,n+j]];cc+=[[C[0],C[1],C[0]],[C[0],C[1],C[1]],[C[1],C[2],C[1]]]
    cc=np.array(cc);return M(v,np.array(f),cc.mean(1),wrow(RG,len(v),B),None,18,None,cc)
def trove():
    """гора золота: сотни монет россыпью, окованный сундук, корона, кубки, меч, щит, слитки и камни"""
    s=S();rng=np.random.default_rng(3900);ms=[]
    heap=sculpt(RG,[ell((0,-.06,-.10),(1.42,.86,1.06),0xB87E1E,B,k=.12),ell((-.72,-.02,.36),(.80,.46,.66),0xA87018,B,k=.12),ell((.84,-.02,.20),(.74,.52,.68),0xC08826,B,k=.12)],.085,760,noise=.05,nf=9,seed=9,crease=18,jit=.16);ms.append(heap);t=trimesh.Trimesh(heap.v,heap.f,process=False);N=t.face_normals;g=np.nonzero((N[:,1]>.12)&(t.triangles_center[:,1]>.03))[0];A=t.area_faces[g];P=[]
    for k in range(900):
        i=g[rng.choice(len(g),p=A/A.sum())];u,w=rng.random(2);u,w=(1-u,1-w) if u+w>1 else (u,w);T=t.triangles[i];p=T[0]+(T[1]-T[0])*u+(T[2]-T[0])*w
        if all(((p-q)**2).sum()>.128**2 for q in P): P.append(p);n=N[i]+rng.normal(size=3)*.30;n/=np.linalg.norm(n);ms.append(coin_(rng,p+n*.012,R.align_vectors([n],[[0,1,0]])[0]*turn(rng.uniform(0,360)),rng.uniform(.070,.092),(0xFFCF48,0xFFD860,0xF0B838)[int(rng.integers(3))]))
        if len(P)>=140: break
    for k in range(16): a=rng.random()*6.28;q=rng.uniform(1.42,1.86);ms.append(coin_(rng,V(np.cos(a)*q,.02,np.sin(a)*q*.80),turn(rng.uniform(0,360),rng.uniform(-6,6),rng.uniform(-6,6)),.075))
    WOOD=(0x7A4A2C,0x8A5632,0x6A3E24)
    # сундук: доски, оковка, замок, откинутая крышка
    r=turn(-24,-10,-8);c=V(-.60,.66,.26);b=lambda p,h,col,q=None:slat(tuple(r.apply(V(*p))+c),h,col,q or r)
    for k in range(3): ms.append(b((0,-.13+.13*k,.0),(.355-.004*k,.062,.24+.006*(k%2)),WOOD[k]))
    for x in(-.30,0,.30): ms.append(b((x,0,0),(.034,.205,.254),0xC88A2A if x else 0xE0A83A))
    ms+=[b((0,.185,.245),(.37,.026,.016),0xE0A83A),b((0,.185,-.245),(.37,.026,.016),0xE0A83A),b((0,.06,.262),(.055,.065,.018),0xFFE070),b((0,.045,.282),(.014,.026,.006),0x2A1C10)]
    n=7;a=np.linspace(0,np.pi,n);r2=r*turn(0,-68)
    lid=lambda x,k:r2.apply(np.c_[np.full(n,x),np.sin(a)*.20*k,np.cos(a)*.25*k])+r.apply(V(0,.40,-.36))+c
    for x0,x1,k,col in((-.355,.355,1.,0x7A4A2C),(-.335,-.265,1.06,0xC88A2A),(-.035,.035,1.06,0xE0A83A),(.265,.335,1.06,0xC88A2A)): ms.append(loft(RG,[lid(x0,k),lid(x1,k)],[col],B,crease=24))
    for k in range(22):
        p=r.apply(V(rng.uniform(-.27,.27),.19+.05*rng.random(),rng.uniform(-.18,.18)))+c;ms.append(coin_(rng,p,r*turn(rng.uniform(0,360),rng.uniform(-30,30),rng.uniform(-30,30)),.070))
    # корона
    q=np.arange(20)*2*np.pi/20;c=V(.12,.98,.04);r=turn(10,16,-10);R_=lambda y,k,z=0:r.apply(np.c_[np.cos(q)*k,np.full(20,y)+z*np.array([1,.25,0,.25])[np.arange(20)%4],np.sin(q)*k])+c;ms.append(loft(RG,[R_(0,.215),R_(.035,.235),R_(.07,.215),R_(.12,.225,.20),R_(.115,.205,.19),R_(.05,.195),R_(0,.195)],[0xF0B838,0xFFE890,0xFFCF48,0xFFE070,0xC88A2A,0xB87E1E],B,cap=False,crease=22))
    for k in range(5): d=V(np.cos(q[4*k])*.232,.33,np.sin(q[4*k])*.232);ms.append(rock(RG,r.apply(d)+c,(.028,.030,.028),0xFFF0B0,B,k,j=.02,sub=0));d=V(np.cos(q[4*k+2])*.235,.055,np.sin(q[4*k+2])*.235);m=rock(RG,r.apply(d)+c,(.030,.034,.030),(0xE03A3A,0x3A9AE8)[k%2],B,k,j=.02,sub=0);m.em[:]=.3;ms.append(m)
    # кубки
    q=np.arange(12)*2*np.pi/12
    for x,y,z,a_,tl in((.88,.52,.44,20,18),(-.12,.56,.80,-60,30),(-1.22,.30,.30,40,74)):
        r=turn(a_,tl,14);R2=lambda h,k:r.apply(np.c_[np.cos(q)*k,np.full(12,h),np.sin(q)*k])+V(x,y,z);ms.append(loft(RG,[R2(0,.095),R2(.022,.090),R2(.04,.030),R2(.085,.045),R2(.12,.026),R2(.17,.085),R2(.24,.115),R2(.32,.122),R2(.33,.105),R2(.22,.07)],[0xC88A2A,0xFFE070,0xF0B838,0xFFE890,0xF0B838,0xFFCF48,0xFFE070,0xFFF0B0,0x8A5A1C],B,crease=26))
        for k in range(4): m=rock(RG,r.apply(V(np.cos(q[3*k])*.118,.25,np.sin(q[3*k])*.118))+V(x,y,z),(.022,.026,.022),(0xE03A3A,0x3AC06A)[k%2],B,k,j=.02,sub=0);ms.append(m)
    # меч в груде, щит у подножия, стопка слитков
    p=V(.62,.58,-.34);d=V(.18,1,-.14);d/=np.linalg.norm(d);x=np.cross(d,V(0,0,1));x/=np.linalg.norm(x);ms+=[blade(RG,p+d*.66,-d,x,.86,.080,.022,0xB8C2D0,0xF4F8FC,B,tip=.12),rod(RG,[p+d*.68-x*.25+d*.05,p+d*.68-x*.10,p+d*.68+x*.10,p+d*.68+x*.25+d*.05],[.026,.040,.040,.026],GOLD,B,6,crease=26),rod(RG,[p+d*.70,p+d*.80,p+d*.95],[.032,.036,.028],0x8A2E34,B,7),rock(RG,p+d*1.0,(.060,.060,.060),0xE03A3A,B,4,j=.03)]
    n=14;q=np.arange(n)*2*np.pi/n;r=turn(28,66,0);L=[r.apply(np.c_[np.cos(q)*k,np.full(n,h),np.sin(q)*k])+V(.52,.32,1.02) for k,h in((.36,0),(.37,.04),(.31,.06),(.30,.05),(.12,.12),(.11,.15),(.04,.18))];ms.append(loft(RG,L,[0xC88A2A,0xFFE070,0xC88A2A,0x8A2E34,0xFFCF48,0xFFE070],B,crease=20))
    for k in range(5): m=loft(RG,[np.array([V(-.16*z,y,-.065*z),V(.16*z,y,-.065*z),V(.16*z,y,.065*z),V(-.16*z,y,.065*z)]) for y,z in((0,1.),(.085,.80))],[0xF0B838,0xFFE890],B,crease=10);w=turn(-34+(90 if k>=3 else 0));m.v=w.apply(m.v+V(0,.088*(k//3) if k<5 else .176,(-.15,0,.15,-.09,.09)[k]))+V(-1.28,.03,-.52);ms.append(m)
    for k in range(9): t=k*1.3;m=rock(RG,V(np.cos(t)*rng.uniform(.6,1.1),.50+.1*np.sin(k*2),np.sin(t)*.66+.05),(.075,.085,.075),(0xE03A3A,0x3AC06A,0x3A9AE8,0xB04AE0)[k%4],B,k+20,turn(k*30),j=.06,sub=0);p=t_=trimesh.Trimesh(heap.v,heap.f,process=False);o=V(m.v.mean(0)[0],3,m.v.mean(0)[2]);loc,_,_=trimesh.ray.ray_pyembree.RayMeshIntersector(p).intersects_location([o],[[0,-1,0]],multiple_hits=False);m.v+=V(0,(loc[0][1] if len(loc) else 0)+.05-m.v.mean(0)[1],0);m.em[:]=.35;ms.append(m)
    s.mesh(ms,.62,dist=.35);return s.save('trove0')
BUILD={**{'ribs0':(ribs,),'dskull0':(dskull,),'trove0':(trove,)},**{f'column{i}':(column,i) for i in(0,1)},**{f'stela{i}':(stela,i) for i in(0,1)}}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-700:])
