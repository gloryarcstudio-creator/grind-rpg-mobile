"""Изваяния и мелочи погоста с гладким светом: каменные герои, крылья, плакальщик, ворон, холмик могилы, гроб.
Здесь только детали, а собирают их quarry.py (статуи), tombs.py (надгробия) и road.py (катафалк, гробы)."""
import numpy as np,trimesh
from scipy.spatial import cKDTree
from spire import *
from sculpt import corner_normals
import props as PR
RG,B=PR.RG,PR.B
unit=lambda v:np.asarray(v,float)/(np.linalg.norm(v)+1e-12)
def lum(c): return np.asarray(c)@np.array([.3,.59,.11])
def stoned(m,tris,seed,cols,streak=.07):
    """каменная кожа: форма проще, а свет остаётся от подробной модели, поэтому складки и лицо круглятся. Волосы, кожа и одежда
    чуть разного тона, книзу камень темнее, по нему идут потёки"""
    import fast_simplification
    N0=corner_normals(m.v,m.f,np.full(len(m.f),58.)).reshape(-1,3);P0=m.v[m.f].reshape(-1,3);L0=np.repeat(lum(m.fc),3)
    v,f=fast_simplification.simplify(m.v.astype(np.float32),m.f.astype(np.int32),target_count=tris,agg=4);v=v.astype(float);t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f[np.linalg.norm(t,axis=1)>1e-9]
    g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);g/=np.linalg.norm(g,axis=1)[:,None];K=cKDTree(P0);_,ix=K.query(v,k=24);nn=np.zeros((len(f),3,3))
    for i,q in enumerate(f):
        for k,c in enumerate(q):
            n=N0[ix[c]];d=n@g[i];w=np.clip(d-.55,0,1)**2;s=(n*w[:,None]).sum(0);nn[i,k]=s/np.linalg.norm(s) if w.max()>.02 else g[i]
    at={}                                     # похожие нормали одной точки сливаем: точек в файле вдвое меньше, а рёбра остаются
    for i,q in enumerate(f):
        for k,c in enumerate(q): at.setdefault(c,[]).append((i,k))
    for z in at.values():
        G=[]
        for i,k in z:
            n=nn[i,k];g=next((g for g in G if g[0]@n>.72*np.linalg.norm(g[0])),None)
            if g is None: G.append([n.copy(),[(i,k)]])
            else: g[0]+=n;g[1].append((i,k))
        for n,o in G:
            n=n/np.linalg.norm(n)
            for i,k in o: nn[i,k]=n
    rng=np.random.default_rng(seed);_,j=K.query(v,k=6);l=L0[j].mean(1);l=(l-np.median(l))/(l.std()+1e-6);y=v[:,1];h=y.max()
    tone=(.86+.16*np.clip(y/h,0,1)**.7+streak*np.sin(v[:,0]*23+np.sin(v[:,1]*3)*2)*np.sin(v[:,2]*19+1)*np.clip(1.2-y/h,0,1))[f]+(.045*np.clip(l,-1.4,1.4))[f]+.07*np.clip(nn[...,1],0,1)
    cc=np.clip(hexc(cols[0])*tone[...,None],0,1);return M(v,f,cc.mean(1),wrow(RG,len(v),B),np.zeros(len(f)),58,nn,cc)
def carved(m,tris,seed,cols,cell=.0105,cut=None,k=1.):
    """изваяние из одного куска: герой переводится в сплошную глыбу и сглаживается, как вытертый камень. В складках темно, на рёбрах светло.
    cut — на какой высоте статуя разломана: тогда вернёт нижнюю и верхнюю половины с рваным сколом"""
    import fast_simplification
    from scipy import ndimage as ND
    from skimage import measure
    from hewn import noise
    v=m.v*k;f=m.f;u=np.unique(f);lo=v[u].min(0)-cell*8;n=np.ceil((v[u].max(0)+cell*8-lo)/cell).astype(int);t=v[f];ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2
    g=np.random.default_rng(seed);N=int(ar.sum()/(cell*.42)**2);j=g.choice(len(f),N,p=ar/ar.sum());a,b=g.random((2,N));q=a+b>1;a[q],b[q]=1-a[q],1-b[q];P=t[j,0]+(t[j,1]-t[j,0])*a[:,None]+(t[j,2]-t[j,0])*b[:,None]
    G=np.zeros(n,bool);G[tuple(np.floor((P-lo)/cell).astype(int).T)]=True;G=ND.binary_closing(G,ND.generate_binary_structure(3,2),2);G=ND.binary_fill_holes(np.stack([ND.binary_fill_holes(G[:,y]) for y in range(n[1])],1));L,c=ND.label(G)
    if c>1: z=np.bincount(L.ravel());z[0]=0;G=(L>0)&(z[L]>z.max()*.02)
    o=[]
    for side in((0,) if cut is None else (-1,1)):
        A=G.astype(np.float32)
        if side:
            X,Y,Z=(lo[i]+(np.arange(n[i])+.5)*cell for i in range(3));xz=np.stack(np.meshgrid(X,Z,indexing='ij'),-1).reshape(-1,2);h=cut+.085*(noise(np.c_[xz[:,0],0*xz[:,0],xz[:,1]],(9.,9.,9.),seed+4).reshape(n[0],n[2])-.5)+.10*xz[:,0].reshape(n[0],n[2]);A*=((Y[None,:,None]-h[:,None,:])*side>0)
        S_=ND.gaussian_filter(A,.80);W=ND.gaussian_filter(A,5.)*.5+ND.gaussian_filter(A,2.4)*.5;vv,ff,_,_=measure.marching_cubes(S_,.5);T_=tris if not side else int(tris*.6)
        for ag in(4,6,8): vv,ff=fast_simplification.simplify(vv.astype(np.float32),ff.astype(np.int32),target_count=T_,agg=ag) if len(ff)>T_*1.05 else (vv,ff)
        vv=vv.astype(float)
        D=np.stack([ND.map_coordinates(ND.gaussian_filter(A,1.15,order=[int(i==x) for i in range(3)]),vv.T,order=1) for x in range(3)],-1);D=-D/(np.linalg.norm(D,axis=1)[:,None]+1e-9)
        e=np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]]);ok=np.linalg.norm(e,axis=1)>1e-9;ff=ff[ok];ff=ff if (e[ok]*D[ff].sum(1)).sum()>0 else ff[:,::-1]
        cv=ND.map_coordinates(W,vv.T,order=1);p=lo+(vv+.5)*cell;y=p[:,1];H_=y.max();w=noise(p,(3.,3.,3.),seed);d=noise(p,(16.,3.,16.),seed+1)
        tone=1.0-2.3*np.clip(cv-.43,-.12,.25)+.13*np.clip(D[:,1],-.6,1)+.10*(w-.5)-.16*np.clip(d-.58,0,.3)*2*np.clip(1.15-D[:,1],0,1);C=hexc(cols[0])*(1-np.clip((w-.45)*3,0,1))[:,None]+hexc(cols[2])*np.clip((w-.45)*3,0,1)[:,None];C=np.clip(C*np.clip(tone,.42,1.24)[:,None],0,1)
        if side: fr=np.clip((side*-D[:,1]-.55)*3,0,1)*(np.abs(y-cut)<.16);C=C*(1-fr[:,None])+hexc(0xE8DAB4)*fr[:,None]
        o.append(M(p,ff,C[ff].mean(1),wrow(RG,len(p),B),np.zeros(len(ff)),58,D[ff],C[ff]))
    return o[0] if cut is None else o
def slabrod(P,rs,cols,side,flat=.24,n=6):
    """плоская гладкая лопасть вдоль ломаной P: перо, доска, лист. side — куда смотрит широкая сторона"""
    P=np.array(P,float);D=np.gradient(P,axis=0);G=[]
    for p,r,d in zip(P,rs,D):
        d=unit(d);x=unit(np.asarray(side,float)-d*(np.asarray(side)@d));y=np.cross(d,x);a=np.arange(n)*2*np.pi/n;G.append(p+np.cos(a)[:,None]*x*r+np.sin(a)[:,None]*y*r*flat)
    C=np.repeat(ramp(np.linspace(0,1,len(P)),cols)[:,None],n,1);return sheet(RG,G,C,B,crease=62)
def wings(at,k,cols,rows=((7,1.10,.60,.165,-.045,0),(6,.74,.46,.155,.000,2),(5,.42,.30,.135,.045,1))):
    """каменные крылья вразлёт: три ряда перьев, у каждого гребень и круглый конец, поверх идёт плечо"""
    o=[];rng=np.random.default_rng(77)
    for sg in(-1,1):
        s0=V(sg*.09,at,-.17);el=s0+V(sg*.36,.50,-.06)*k;ti=el+V(sg*.40,.10,-.05)*k;P=lambda u:s0+(el-s0)*min(1,u*2)+(ti-el)*max(0,u*2-1)
        for n,L0,L1,w,off,c in rows:
            for j in range(n):
                u=(j+.5)/n;a=np.radians(-98+66*u**1.25);d=V(sg*np.cos(a),np.sin(a),-.06);L=(L1+(L0-L1)*np.sin(u*np.pi*.62+.35))*k;b=P(u)+V(0,.03,off);q=tuple_mix(cols[c],rng.uniform(.95,1.05))
                bow=V(sg*.05,.02,-.10)*L;pts=[b+d*L*t+bow*t*t for t in(0,.30,.74,.95,1.)]
                o.append(slabrod(pts,[w*k*r for r in(.42,.60,.66,.44,.14)],[tuple_mix(q,.80),q,tuple_mix(q,1.12)],np.cross(d,V(0,0,1)),.26,6))
        o.append(rod(RG,[s0+V(-sg*.03,-.10,.02),s0+V(0,.05,.02),s0+(el-s0)*.55+V(0,.03,.03),el+V(0,.04,.03),el+(ti-el)*.6+V(0,.03,.03),ti,ti+V(sg*.06,-.10,0)],[.060,.085,.082,.092,.075,.052,.016],[tuple_mix(cols[2],r) for r in(.92,1.,1.05,1.08,1.05,1.)],B,8,crease=70))
    return o
def robe(cl,seed=3):
    """плакальщик в капюшоне: одно изваяние, складки расходятся книзу, руки сложены у груди"""
    n=26;a=np.arange(n)*2*np.pi/n;G=[];C=[]
    for y,x,z,r1,r2,fold,t in((.44,0,.02,.30,.265,.085,.66),(.52,0,.02,.285,.25,.080,.78),(.74,0,.02,.235,.205,.065,.90),(.98,0,.02,.200,.175,.045,.98),(1.16,0,.01,.205,.170,.022,1.03),(1.29,0,-.01,.205,.165,.008,1.08),(1.38,0,-.03,.15,.135,.0,1.10),(1.43,0,-.045,.09,.09,.0,.96)):
        w=1+fold*np.cos(a*7+.6)+fold*.5*np.cos(a*4+2);G.append(np.c_[np.cos(a)*r1*w+x,np.full(n,y),np.sin(a)*r2*w+z]);C.append(hexc(cl)*(t*(1+.9*(w-1)))[:,None])
    o=[sheet(RG,G,np.array(C),B,flip=True)];dk=tuple_mix(cl,.40)
    o.append(sculpt(RG,[ell(V(0,1.50,-.07),(.135,.160,.145),cl,B,k=.03),cone(V(0,1.60,-.02),V(0,1.61,.12),.085,.03,cl,B,k=.06),ell(V(0,1.36,-.05),(.15,.09,.13),cl,B,k=.05),ell(V(0,1.475,-.205),(.082,.112,.095),dk,B,k=.012,sub=True)],.018,520,crease=70,jit=.0,smooth=.012))
    for sg in(-1,1): o.append(rod(RG,[V(sg*.17,1.30,-.02),V(sg*.225,1.18,-.05),V(sg*.215,1.03,-.13),V(sg*.10,1.04,-.225),V(sg*.03,1.07,-.245)],[.070,.088,.098,.088,.050],[tuple_mix(cl,q) for q in(1.06,1.04,.98,.92)],B,9,crease=75))
    o.append(rod(RG,[V(0,1.02,-.245),V(0,1.10,-.262),V(0,1.20,-.258),V(0,1.23,-.25)],[.030,.042,.030,.006],tuple_mix(cl,1.12),B,7,crease=70));return o
def raven(p,yaw,k=1.):
    """ворон сидит на камне: гладкое тело, сложенные крылья в три пера, глаз-бусина"""
    bk,b2,b3=0x262433,0x37344E,0x4C4A6C;q=R.from_euler('y',yaw,degrees=True);o=[sculpt(RG,[ell(V(0,.125,.035),(.066,.068,.105),bk,B,R.from_euler('x',24,degrees=True),k=.03),cone(V(0,.16,-.045),V(0,.225,-.105),.050,.040,b2,B,k=.03),ell(V(0,.238,-.118),(.043,.043,.050),b2,B,k=.02)],.0125,260,crease=80,jit=.0,smooth=.008)]
    o+=[rod(RG,[V(0,.240,-.150),V(0,.238,-.195),V(0,.222,-.238)],[.021,.014,.002],[0x6A6670,0x4A4652],B,6,crease=70)]
    for sg in(-1,1):
        for j,(y,L,w,c) in enumerate(((.150,.235,.050,b2),(.132,.275,.042,b3),(.112,.25,.036,bk))): s0=V(sg*(.050+.007*j),y+.012,-.035+.02*j);o.append(slabrod([s0,s0+V(sg*.022,-.012,L*.3),s0+V(sg*.014,-.045-.008*j,L*.72),s0+V(-sg*.012,-.075-.01*j,L)],[w*.7,w,w*.8,.006],[tuple_mix(c,.9),tuple_mix(c,1.15)],V(0,1,.25),.30,6))
        o.append(rod(RG,[V(sg*.028,-.002,.012),V(sg*.030,.075,.022)],[.008,.011],0x5E5A62,B,4));e=PR.rock(RG,V(sg*.036,.247,-.135),(.0105,.0105,.0105),0xFFB84A,B,3,j=0,sub=0);e.em[:]=1;o.append(e)
    for j in(-1,0,1): o.append(slabrod([V(j*.012,.105,.115),V(j*.030,.080,.21),V(j*.046,.062,.300)],[.022,.030,.012],[bk,b2],V(1,0,0),.28,6))
    for m in o:
        m.v=q.apply(m.v*k)+p
        if m.nn is not None: m.nn=q.apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    return o
def heap(rng,L,w,z0,soil,high=.20,n=22):
    """холмик могилы: вытянутый вал рыхлой земли, книзу темнее, по гребню светлые комья"""
    a=np.arange(n)*2*np.pi/n;ph=rng.random(4)*6;c=z0-L/2;lump=lambda x,z:.5*np.sin(x*17+ph[0])*np.sin(z*13+ph[1])+.5*np.sin(x*29+z*11+ph[2])
    G=[];C=[];sx=np.sign(np.cos(a))*np.abs(np.cos(a))**.72;sz=np.sign(np.sin(a))*np.abs(np.sin(a))**.72
    for r,h,t in((1.10,-.03,.62),(1.0,.02,.70),(.88,.55,.86),(.66,.88,1.02),(.36,1.,1.12),(.06,1.03,1.14)):
        x=sx*r*w*(1+.05*np.sin(a*5+ph[3]));z=sz*r*L/2*(1+.03*np.sin(a*4+ph[1]));u=lump(x,z);G.append(np.c_[x,np.full(n,h*high)+(u*.022 if h>.1 else 0),c+z]);C.append(hexc(soil)*(t*(1+.16*u))[:,None])
    return sheet(RG,G,np.clip(np.array(C),0,1),B,flip=True)
def clods(rng,L,w,z0,soil,n=6,high=.20):
    o=[]
    for k in range(n): q=rng.uniform(.028,.055);m=PR.rock(RG,V(rng.uniform(-w,w)*.62,high*.92,z0-rng.uniform(.18,L-.18)),(q,q*.7,q),tuple_mix(soil,rng.uniform(.9,1.3)),B,int(rng.integers(1e6)),j=.14,sub=0);m.worn=80;o.append(m)
    return o
def coffin(c,y,col,k=1.,tilt=0,lid=True):
    """гроб шестигранником: борта из досок, выпуклая крышка с фаской, медные полосы, ручки и спираль на крышке"""
    r=R.from_euler('yxz',[y,0,tilt],degrees=True);P=np.array([(-.15,-.80),(.15,-.80),(.30,-.42),(.17,.82),(-.17,.82),(-.30,-.42)]);n=6;o=[];BR,B2=0xC09A4E,0x8E6C34
    ring_=lambda q,h,s=0.:np.c_[P[:,0]*(1-s)*q,np.full(n,h),P[:,1]*(1-s*.45)*(1-(1-q)*(.45 if q<1 else .5))]
    def side(h0,s0,h1,s1,cl,seams=()):       # борт: каждая стенка со своим тоном, доски разной высоты
        G=[ring_(1.,h0,s0)]+[ring_(1.,h0+(h1-h0)*t,s0+(s1-s0)*t) for t in seams]+[ring_(1.,h1,s1)];v=[];f=[];cc=[]
        for a,(g,q) in enumerate(zip(G[:-1],G[1:])):
            for i in range(n):
                j=(i+1)%n;d=(q[i]-g[i])*.05;m=len(v);v+=[g[i]+d,g[j]+d,q[j]-d*.2,q[i]-d*.2];t=.90+.16*((a*5+i*3)%4)/3;cc+=[np.array([hexc(cl)*t*x for x in z]) for z in((.84,.84,1.10),(.84,1.10,1.10))];f+=[[m,m+1,m+2],[m,m+2,m+3]]
        v=np.array(v);f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(nn*(v[f].mean(1)*V(1,0,1))).sum(1)<0;f[bad]=f[bad][:,::-1];cc=np.array(cc);cc[bad]=cc[bad][:,::-1];return M(v,f,np.clip(cc.mean(1),0,1),wrow(RG,len(v),B),None,12,None,np.clip(cc,0,1))
    o.append(side(0,.10,.30,.0,col,(.34,.68)));o.append(loft(RG,[ring_(1.,.002,.11),ring_(1.,.292,.03)],tuple_mix(col,.42),B,crease=12))
    band=lambda z,h0,h1,wd,x:[loftbox3(RG,V(sg*x,(h0+h1)/2,z),V(.012,(h1-h0)/2,wd),BR,B) for sg in(-1,1)]
    if lid:
        G=[ring_(1.07,.285),ring_(1.09,.315),ring_(1.07,.350),ring_(.98,.375),ring_(.66,.435),ring_(.60,.440),ring_(.02,.448)];T=(.80,1.12,1.20,.94,1.10,1.02,.96);m=loft(RG,G,[tuple_mix(col,t) for t in T[:-1]],B,crease=14);m.worn=40;o.append(m)
        for z,wx in((-.42,.300),(.40,.214)):
            X=wx*1.09;o.append(rod(RG,[V(-X-.012,.30,z),V(-X*.95,.372,z),V(-X*.62,.442,z),V(0,.458,z),V(X*.62,.442,z),V(X*.95,.372,z),V(X+.012,.30,z)],[.030]*7,[BR,tuple_mix(BR,1.12)],B,4,crease=24,sy=.5))
        t=np.linspace(0,2*np.pi*1.5,15);o.append(rod(RG,[V((.012+.0125*q)*np.cos(q),.460,-.10+(.012+.0125*q)*np.sin(q)) for q in t],[.012]*15,BR,B,4));o+=[PR.rock(RG,V(sg*wx_,.40,z),(.020,.016,.020),B2,B,5,j=.02,sub=0) for sg in(-1,1) for z,wx_ in((-.42,.27),(.40,.19))]
    for sg in(-1,1):                          # ручки
        for z,x in((-.26,.292),(.18,.226)): o.append(rod(RG,[V(sg*x,.20,z-.075),V(sg*(x+.030),.165,z-.05),V(sg*(x+.034),.160,z),V(sg*(x+.030),.165,z+.05),V(sg*(x-.012),.20,z+.075)],[.011]*5,BR,B,5,crease=60))
    for q in o:
        q.v=r.apply(q.v*k)+V(*c)
        if q.nn is not None: q.nn=r.apply(q.nn.reshape(-1,3)).reshape(-1,3,3)
    return o
