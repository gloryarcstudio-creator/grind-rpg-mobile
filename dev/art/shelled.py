"""Те, кто носит панцирь: три жука и четыре черепахи. Скелет и движения общие (own.beetle, shells.tort), а тело у каждого своё:
beetle жук-олень из сланца с янтарём, lavabeetle носорог в базальте над лавой, gravebeetle могильщик с черепом на спинке и лапами-лопатами,
turtle носит сад, sandturtle ступенчатые пирамиды, lavaturtle вулкан, boneturtle кусок погоста.
shelled.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
import own,shells
from own import *
from monsters import rock,crystal
from maw import hinge,gape,gaze
from chitin import *
B='Body';AMB=0xFFB03A;LAVA=0xFF5A14;HOT=0xFF9A2E;GL=0x7CFFA0
mix=tuple_mix
def lerp(a,b,t): return hexc(a)*(1-t)+hexc(b)*t
def glow(m,e): m.em[:]=e;return m
def face(m,c):
    """треугольники лицом наружу от точки c"""
    n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);b=(n*(m.v[m.f].mean(1)-c)).sum(1)<0;m.f[b]=m.f[b][:,::-1]
    if m.cc is not None: m.cc[b]=m.cc[b][:,::-1]
    return m
def bent0(r,pts,rs,col,bone,n=6,sy=1.,crease=26,em=0.): m=rod(r,[V(*p) for p in pts],rs,col,bone,n,crease=crease,sy=sy);m.em[:]=em;return m      # гранёные трубка и камень: ими ещё пользуется кактусник
def lump0(r,c,h,col,bone,seed,rot=None,sub=1,j=.10,em=0.): m=rock(r,V(*c),V(*h),col,bone,seed,rot,j=j,sub=sub);m.em[:]=em;return m
def bent(r,pts,rs,col,bone,n=6,sy=1.,crease=0,em=0.):
    """гладкая трубка: тупой конец закруглён, цвет от начала к концу"""
    C=list(col) if isinstance(col,(list,tuple)) else [mix(col,.78),mix(col,1.08)];P=[V(*p) for p in pts];q=list(rs);k=len(P);t=np.gradient(np.array(P),axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9
    if q[-1]>.006: e=(P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2]);P.append(P[-1]+e*q[-1]*.45);q.append(.002)
    m=hose(r,P,q,C,bone,n,2 if k>3 else 1,sy,(0,1,0) if np.abs(t[:,1]).max()<.90 else (.15,.25,1.),lit=0. if em else .34);m.em[:]=em;return m
def lump(r,c,h,col,bone,seed,rot=None,sub=1,j=.10,em=0.): return pebble(r,c,h,col,bone,seed,rot,j,em,*((8,4) if sub else (6,3)),top=1.1 if em else 1.24,low=.95 if em else .62)
def sculpt(r,parts,cell,tris,**k):
    """тело без граней: нормали от поля расстояний, верх чуть светлее низа"""
    k.pop('crease',0);k.pop('noise',0);k.pop('nf',0);k['jit']=0.;m=sculpt_(r,parts,cell,tris,smooth=max(.004,min(.012,cell*.25)),**k);return sunny(m)
def sunny(m,lo=.80,hi=1.16): c=m.own('cc');c=np.where(np.isnan(c),m.fc[:,None],c);m.cc=np.clip(c*(lo+(hi-lo)*(m.nn[...,1]*.5+.5))[...,None],0,1);return m
def shard(r,c,d,L,w,col,bone,n=5,em=.6):
    """кристалл: грани остаются, у корня темнее, к острию светлее"""
    m=crystal(r,V(*c),V(*d),L,w,col,bone,n,em=em);d=V(*d)/np.linalg.norm(V(*d));u=np.clip((m.v[m.f]-V(*c))@d/L,0,1)[...,None];m.cc=np.clip(hexc(col)*(.60+.40*u)+(1-hexc(col))*.45*u**2,0,1);return m
def scute(r,F,poly,h,cols,bone=B,peak=0.,gap=.05,inset=.76,base=-.02,em=0.,crease=26,rim=None,round_=.17,slim=False):
    """щиток-подушка: многоугольник в развёртке, F(p,q,lift) кладёт его на купол. cols: бок, край, середина, макушка"""
    K=(tuple(cols)+(cols[-1],)*4)[:4];P=rounded(poly,round_) if round_ and len(poly)>4 else np.array(poly,float);g=1-gap;C=[hexc(x) for x in K]
    if slim or len(poly)<5: return pillow(r,F,P,[(g,base,C[0]*.62),(g,h*.60,C[0]*1.05),((g*.55+inset*.45),h,C[1]),(0.,h+peak,C[3])],bone,em)
    return pillow(r,F,P,[(g,base,C[0]*.62),(g,h*.60,C[0]*1.05),((g*.62+inset*.38),h*.98,C[1]),(inset*.86,h+peak*.35,C[2]),(0.,h+peak,C[3])],bone,em)
def rings_(r,F,poly,h,c,bone=B,gap=.05,k=3,round_=.17):
    """щиток с годовыми кольцами: ступени-бороздки от края к середине"""
    P=rounded(poly,round_);g=1-gap;c=hexc(c) if np.isscalar(c) else c;prof=[(g,-.02,c*.55),(g,h*.55,c*.95),(g-.045,h,c*1.30)];q=g-.13;l=h
    for i in range(k-1): prof+=[(q,l*.985,c*.98),(q-.030,l*.95,c*.62),(q-.075,l*1.17,c*(1.26-.05*i))];q-=.27;l*=1.20
    return pillow(r,F,P,prof+[(0.,l*1.02,c*.98)],bone)
def eye(r,c,rad,col,bone='Head',dark=0x1A1418,em=1.):
    """глаз жука: тёмная оправа и светлая выпуклая капля с бликом"""
    o=[]
    for s in(-1,1): e=V(s*c[0],c[1],c[2]);o.append(ball(r,e,(rad*1.26,rad*1.20,rad*.98),dark,bone,1.4,.8,9,4));o.append(glow(ball(r,e+V(s*rad*.52,rad*.12,rad*.42),(rad*1.06,rad,rad*1.04),col,bone,1.12,.72,9,5),em*.8));o.append(glow(ball(r,e+V(s*rad*1.08,rad*.66,rad*1.00),(rad*.24,)*3,0xFFFFFF,bone,1.,1.,5,2),1.))
    return o
def leaves(r,cores,cols,rng,bone,L=.075,W=.034,dens=1.):
    """листва из комков: на каждом лежат внахлёст двухцветные листья. cores — (центр, радиусы, цвет)"""
    v=[];f=[];cc=[];nn=[];E=((0,0,.78),(.38,-1.,.90),(.72,-.62,1.02),(1.05,0,1.22),(.72,.62,1.18),(.38,1.,1.04))
    for c,h,col in cores:
        c,h=V(*c),V(*h);N=int(dens*26*(h.mean()/.12)**2);K=hexc(col)
        for i in range(N):
            y=1-1.75*(i+.5)/N;a=i*2.39996+rng.random();q=V(np.sqrt(max(0,1-y*y))*np.cos(a),y,np.sqrt(max(0,1-y*y))*np.sin(a));p=c+q*h*1.0;d=V(0,-1.,0)+q*V(1,0,1)*.9+rng.normal(size=3)*.35;d-=q*(d@q)*.75;d/=np.linalg.norm(d);x=np.cross(q,d);x/=np.linalg.norm(x)+1e-9;l=L*rng.uniform(.8,1.25);t=(.62+.52*(y*.5+.5))*rng.uniform(.9,1.1);b=len(v);n=q*.8+V(0,.5,0);n/=np.linalg.norm(n)
            for u,w,k in E: v.append(p-d*l*.4+d*l*u+x*W*w+q*(.012+.010*(u<.9)-.012*abs(w)));cc.append(np.clip(K*t*k,0,1));nn.append(n)
            f+=[[b,b+1,b+2],[b,b+2,b+3],[b,b+3,b+4],[b,b+4,b+5]]
    v=np.array(v);f=np.array(f);cc=np.array(cc);nn=np.array(nn);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=(z*nn[f[:,0]]).sum(1)<0;f[b]=f[b][:,::-1];return M(v,f,cc[f].mean(1),wrow(r,len(v),bone),None,60,nn[f],cc[f])
# ---------- жуки ----------
def elyt(s,p,q,l=0.,W=.40,H=.34,Z0=.20,Z1=-.66):
    """надкрылье: p от шва к боку, q от спинки к концу"""
    z=Z0+(Z1-Z0)*q;m=(Z0+Z1)/2;t=np.clip(abs(z-m)/((Z0-Z1)/2+.02),0,1);w=np.sqrt(max(0.,1-t**2.5));a=p*np.pi/2*1.10;y=.44+H*w**.85*np.cos(a);x=.010+W*w**.8*np.sin(a);n=V(np.sin(a)/W,np.cos(a)/H,(z-m)*4.2);n/=np.linalg.norm(n);return V(s*(x+n[0]*l),y+n[1]*l,z+n[2]*l)
def wing(r,s,bn,paint,l=0.,nu=12,nv=8,em=0.,crease=44,warp=None,q1=1.,**k):
    """гладкое надкрылье целиком: сетка от шва к боку, край подвёрнут внутрь"""
    v=[];C=[];f=[];E=[]
    for i in range(nu+1):
        for j in range(nv+2):
            p=min(1.,j/nv);q=i/nu*q1;q=q if warp is None else warp(p,q);x=elyt(s,p,q,l,**k)
            if j>nv: x=x*V(.93,1,1)-V(0,.05,0)
            v.append(x);C.append(paint(p,q,j>nv))
    n=nv+2
    for i in range(nu):
        for j in range(nv+1): a=i*n+j;f+=[[a,a+1,a+n+1],[a,a+n+1,a+n]]
    v=np.array(v);f=np.array(f);C=np.array(C);m=M(v,f,np.clip(C[f].mean(1),0,1),wrow(r,len(v),bn),np.full(len(f),float(em)),crease);m.cc=np.clip(C[f],0,1);return face(m,V(0,.42,-.2))
def limbs(r,c,claw,k=1.,spines=3,joint=None,front=True):
    """шесть ног: бедро, голень с шипами, лапка с двумя крючками"""
    o=[];c0,c1,c2=c
    for sd,s in(('.L',1),('.R',-1)):
        for i,z in enumerate((.30,.02,-.28)):
            up,lo=f'Up{i}{sd}',f'Lo{i}{sd}';a=r.pos[r.i(up)];b=r.pos[r.i(lo)];f=V(s*.72,.02,z+(.20,0,-.24)[i]);d=f-b;fw=V(0,0,(.8,.15,-.8)[i])
            o.append(bent(r,[a-V(s*.05,0,0),a*.62+b*.38+V(0,.055,0),a*.25+b*.75+V(0,.050,0),b],[.050*k,.082*k,.074*k,.046*k],[c0,c1,c0],up,7,crease=34));o.append(lump(r,b+V(0,.012,0),(.048*k,.045*k,.048*k),joint or c2,lo,int(40+i*3+s),sub=0,j=.03))
            if not(front and i==0):
                o.append(bent(r,[b,b+d*.35+V(s*.045,.015,0),b+d*.72+V(s*.03,.0,0),f+V(0,.02,0)],[.050*k,.056*k,.044*k,.022*k],[c1,c0,c0],lo,6,sy=.8,crease=30))
                for g in range(spines): p=b+d*(.30+.20*g)+V(s*.055,.01,0);o.append(bent(r,[p-V(s*.03,0,0),p+V(s*.055,.020-.05*g*.3,0)+fw*.03],[.020*k,.002],claw,lo,4,crease=16))
                for g in(-.5,.6): o.append(bent(r,[f+V(0,.022,0),f+V(s*.05,.018,0)+fw*.05+V(0,0,g*.05),f+V(s*.085,-.018,0)+fw*.07+V(0,0,g*.10)],[.018*k,.015*k,.002],claw,lo,4,crease=16))
    return o
def feelers(r,col,tip,a=(.10,.43,.66),fan=3,em=0.):
    """усики коленом, на конце веер"""
    o=[]
    for s in(-1,1):
        p=V(s*a[0],a[1],a[2]);q=p+V(s*.15,.07,.05);e=q+V(s*.03,.07,.17);o.append(bent(r,[p,p*.5+q*.5+V(0,.025,0),q],[.014,.015,.013],col,'Head',4));o.append(bent(r,[q,q*.5+e*.5,e],[.013,.012,.012],col,'Head',4))
        for g in range(fan): u=(g-(fan-1)/2)*.42;o.append(bent(r,[e,e+V(s*.055*np.cos(u)+.0,.040*np.sin(u)+.01,.070)],[.012,.024],tip,'Head',5,sy=.5,em=em))
    return o
def beetle_():
    """жук-олень: спина черепицей из сланца, в швах янтарь, челюсти ветвями"""
    SL=(0x45536A,0x52627A,0x3B475A,0x617289);DK=0x232A36;TIP=0xE8DEC6
    def body(r):
        rng=np.random.default_rng(41);o=[]
        o.append(sculpt(r,[ell((0,.42,-.20),(.36,.24,.48),DK,B,k=.05),ell((0,.42,.22),(.30,.19,.22),DK,B,k=.05)],.045,360,noise=.004,crease=30))
        for s,bn in((1,'ShellL'),(-1,'ShellR')):
            o.append(wing(r,s,bn,lambda p,q,e:lerp(0x39424E,0x2A313B,q),-.020,8,5));F=lambda p,q,l,s=s:elyt(s,p,q,l)
            for row in range(5,-1,-1):       # чешуи кладут от конца к спинке, задний край каждой лежит на следующей
                q=.075+.170*row;m=4 if row<4 else 3
                for c in range(m):
                    p=((.115,.365,.615,.865) if m==4 else (.15,.49,.83))[c]+(.045*(row%2)-.02);dp=.150 if m==4 else .195;t=np.arange(10)*2*np.pi/10+.314;K=hexc(SL[int(rng.integers(4))])*rng.uniform(.86,1.12)
                    P=[(np.clip(p+dp*np.sign(np.cos(a))*abs(np.cos(a))**.75,.012,1.06),np.clip(q+(.125 if np.sin(a)>0 else .085)*np.sign(np.sin(a))*abs(np.sin(a))**.85,.0,.985)) for a in t]
                    o.append(pillow(r,F,P,[(1.,-.010,K*.42),(.985,.020,K*1.0),(.86,.036,K*1.46),(.58,.041,K*1.02),(0.,.046,K*.90)],bn,tilt=lambda x,q=q:.040*np.clip((x[1]-q)/.21+.5,0,1)))
            for q,p,l,w in((.22,.06,.22,.050),(.36,.10,.15,.038),(.64,.06,.18,.043),(.80,.09,.11,.030),(.50,.60,.15,.036),(.18,.64,.13,.030),(.40,.95,.10,.028)): x=elyt(s,p,q,.03);d=elyt(s,p,q,.2)-x;d=d/np.linalg.norm(d)+V(s*.20,.1,-.30);o.append(shard(r,x,d,l,w,AMB,bn,5,.62))
            for p,q,a in((.30,.16,.075),(.52,.72,.066)):       # подушки мха
                for dx,dz,k in((0,0,1.),(.9,.35,.62),(-.5,.95,.55)): x=elyt(s,p+dx*a*1.5,q+dz*a*1.1,.066);y=elyt(s,p+dx*a*1.5,q+dz*a*1.1,.3)-x;y/=np.linalg.norm(y);o.append(pebble(r,x,(a*k,.036*k+.008,a*k*1.05),0x72903E if s>0 else 0x64823A,bn,70+int(q*10)+s+int(k*9),R.align_vectors([y],[[0,1,0]])[0],.10,0,9,4,1.42,.42))
        for a_,b_,w in((-.655,-.735,.125),(-.56,-.675,.200)): o.append(bead(r,(0,.42+(a_+.56)*.35,a_),(0,.41+(b_+.56)*.40,b_),w,((0,.92),(.35,1.),(.7,1.02),(.92,.92),(1.,.62),(1.02,.05)),[(0,mix(SL[2],.5)),(.5,mix(SL[2],.9)),(.82,mix(SL[0],1.25)),(1.,mix(SL[2],.7))],B,12,.86,(0,1,0)))
        # спинка: гладкий щит со светлым краем, перед ним воротник поуже
        pat=lambda x,g=1.:lambda t:hexc(x)*g*(1+.20*np.exp(-(t/13)**2)-.34*np.exp(-((abs(t)-36)/12)**2)+.06*np.sin(t*.35))
        kl=((0,.05),(36,-.03),(-36,-.03),(66,.05),(-66,.05));LP=[lambda t:mix(SL[3],1.55),lambda t:mix(SL[3],1.30),lambda t:mix(SL[2],.7)]
        o+=plate(r,[(.470,.170,.075,.415),(.455,.205,.110,.418),(.400,.262,.160,.422),(.300,.318,.198,.425),(.180,.342,.214,.425),(.085,.350,.218,.425),(.055,.358,.224,.425),(.036,.350,.217,.425),(.050,.300,.170,.425)],[lambda t:mix(SL[3],1.45),pat(SL[3],1.15),pat(SL[0],1.),pat(SL[1],1.05),pat(SL[0],1.05),pat(SL[3],1.1)]+LP,B,17,100,kl,.05,3)
        for i,(z,l,y) in enumerate(((.10,.13,.640),(.25,.16,.610),(.37,.12,.555))): o.append(shard(r,V(0,y,z),V(0,1,-.55),l,.036,AMB,B,5,.62))
        for s in(-1,1): o.append(bent(r,[(s*.27,.47,.34),(s*.38,.51,.46),(s*.40,.55,.58),(s*.34,.60,.66)],[.058,.046,.028,.003],[SL[2],SL[1],TIP,0xFFFFFF],B,7))
        o.append(sculpt(r,[ell((0,.39,.54),(.215,.125,.155),0x46525F,'Head',k=.03),ell((0,.36,.69),(.13,.06,.08),0x55626F,'Head',k=.03)],.030,220));o+=eye(r,(.175,.42,.625),.046,AMB)
        o+=plate(r,[(.715,.080,.050,.385),(.690,.115,.080,.388),(.640,.150,.112,.390),(.575,.172,.130,.390),(.545,.176,.134,.390),(.525,.170,.128,.390),(.535,.140,.100,.390)],[pat(SL[2],.8),pat(SL[0],1.),pat(SL[1],1.1),pat(SL[3],1.15)]+LP,'Head',11,84,((0,.10),(34,.05),(-34,.05)),.03,3)
        for s in(-1,1):      # челюсти-рога
            P=[(s*.10,.355,.70),(s*.24,.355,.84),(s*.325,.385,1.02),(s*.29,.425,1.20),(s*.15,.455,1.31)];o.append(bent(r,P,[.066,.068,.058,.040,.004],[DK,SL[2],SL[1],SL[3],TIP],'Maw',8,sy=.78))
            for p,q in(((s*.31,.395,1.02),(s*.17,.40,1.07)),((s*.315,.415,1.13),(s*.20,.43,1.17)),((s*.22,.36,.83),(s*.11,.355,.90))): o.append(bent(r,[p,q],[.036,.003],[TIP],'Maw',5,crease=14))
            o.append(bent(r,[(s*.32,.39,1.06),(s*.42,.42,1.17)],[.030,.003],[TIP],'Maw',5,crease=14))
        return o+feelers(r,DK,0xB0863E)+limbs(r,(0x3E4955,0x56646F,SL[1]),TIP,1.05,joint=SL[3],front=False)
    return own.beetle('beetle',body,1.15)
def cellsq(rows,cols,off=.5):
    """соты в развёртке надкрылья"""
    o=[];a=1/rows;b=1/cols
    for i in range(rows):
        for j in range(cols+1):
            c=np.array([(j+off*(i%2)-.0)*b,(i+.5)*a]);P=[(c[0]+dx*b,c[1]+dy*a) for dx,dy in((0,-.66),(.5,-.33),(.5,.33),(0,.66),(-.5,.33),(-.5,-.33))];P=[(min(1.02,max(.03,x)),min(.97,max(.03,y))) for x,y in P];Q=np.array(P)
            if np.ptp(Q[:,0])>.12 and np.ptp(Q[:,1])>.08: o.append([p for k,p in enumerate(P) if np.hypot(p[0]-P[k-1][0],p[1]-P[k-1][1])>.02])
    return o
def lavabeetle():
    """жук-носорог: базальтовые соты, под ними жар, рог клещами"""
    BS=(0x1E2138,0x272C4A,0x171A2C,0x343B60);DK=0x15162A
    def body(r):
        rng=np.random.default_rng(42);o=[sculpt(r,[ell((0,.42,-.20),(.36,.25,.48),DK,B,k=.05),ell((0,.42,.22),(.30,.20,.22),DK,B,k=.05)],.045,360,noise=.004,crease=30)]
        for i in range(3): z=-.60-.07*i;w=.215-.055*i;o.append(bead(r,(0,.47-.035*i,z+.06),(0,.465-.035*i,z-.06),w,((0,.86),(.3,1.),(.7,1.02),(.92,.9),(1.,.5)),[(0,mix(BS[2],.8)),(.5,BS[1]),(.8,mix(BS[3],1.3)),(1.,BS[2])],B,10,.8,(0,1,0)))
        F=lambda s:lambda p,q,l:elyt(s,p,q,l,.43,.42)
        for s,bn in((1,'ShellL'),(-1,'ShellR')):
            o.append(wing(r,s,bn,lambda p,q,e:lerp(0xFFC048,0xF0541A,min(1,p*.9+.2*abs(q-.4))),-.012,9,6,em=.92,W=.43,H=.42))
            for k,P in enumerate(cellsq(5,3)): c=BS[int(rng.integers(4))];t=rng.uniform(.88,1.12);o.append(scute(r,F(s),P,rng.uniform(.030,.055),(mix(c,.70*t),mix(c,2.1*t),mix(c,1.05*t),mix(c,.88*t)),bn,peak=.014,gap=.18,inset=.74,base=-.03,slim=True))
        # спинка поднята горбом и переходит в длинный рог
        o.append(sculpt(r,[ell((0,.52,.26),(.35,.23,.22),BS[1],B,k=.04),ell((0,.66,.28),(.17,.14,.17),BS[3],B,k=.06),ell((.26,.45,.34),(.10,.10,.11),BS[0],B,k=.03),ell((-.26,.45,.34),(.10,.10,.11),BS[0],B,k=.03)],.048,290,noise=.010,nf=11,crease=12,jit=.08))
        o.append(bent(r,[(0,.66,.34),(0,.84,.54),(0,.925,.80),(0,.90,1.06),(0,.815,1.24)],[.125,.096,.070,.046,.003],[BS[0],BS[1],0x5A4844,0xC89060,0xFFE4B4],B,10))
        for z,y,w in((.62,.873,.088),(.74,.912,.077)): o.append(glow(loft(r,[ring((0,y,z-.012),w,8,(0,.25,1)),ring((0,y+.003,z+.010),w,8,(0,.25,1))],[LAVA],B,cap=False,crease=40),1))
        for s in(-1,1): o.append(bent(r,[(s*.03,.90,.80),(s*.11,.89,.90),(s*.12,.86,.98)],[.034,.024,.003],[BS[1],0xF0C890],B,5,crease=14));o.append(bent(r,[(s*.20,.62,.34),(s*.31,.72,.44),(s*.30,.80,.54)],[.062,.042,.003],[BS[1],0xE0A060],B,6,crease=16))
        for s in(-1,1): o.append(glow(bent(r,[(s*.05,.79,.22),(s*.14,.74,.30),(s*.20,.64,.38),(s*.27,.52,.42)],[.004,.017,.015,.004],HOT,B,4),1))
        o.append(sculpt(r,[ell((0,.40,.54),(.20,.13,.155),BS[2],'Head',k=.03),ell((0,.46,.60),(.16,.075,.12),BS[0],'Head',k=.03),ell((0,.36,.69),(.12,.06,.08),BS[1],'Head',k=.03)],.040,200,noise=.008,nf=12,crease=10,jit=.08));o+=eye(r,(.165,.43,.615),.044,0xFFC23A)
        o.append(bent(r,[(0,.46,.66),(0,.54,.84),(0,.66,.99),(0,.80,1.04)],[.080,.062,.044,.004],[BS[0],BS[1],0xF0C890],'Head',7,crease=20))
        for s in(-1,1): o.append(bent(r,[(s*.08,.33,.70),(s*.145,.325,.80),(s*.09,.33,.88)],[.046,.036,.003],[BS[1],0xF0C890],'Maw',6,crease=18))
        o.append(glow(lump(r,(0,.345,.735),(.055,.018,.03),LAVA,'Maw',9,j=.02),.95));return o+feelers(r,DK,HOT,(.13,.40,.66),3,.8)+limbs(r,(BS[2],BS[1],LAVA),0xF0C890,1.22,joint=0x5E5468,front=False)
    return own.beetle('lavabeetle',body,1.3)
def gravebeetle():
    """могильщик: чёрный лак с рыжими зигзагами, на спинке череп, передние лапы лопатами"""
    BK=0x2A2832;BK2=0x3A3846;OR=0xF08A2E;BN=0xD9CDB2;SO=0x4A3A34
    def body(r):
        o=[sculpt(r,[ell((0,.42,-.20),(.34,.23,.46),BK,B,k=.05),ell((0,.42,.22),(.28,.19,.22),BK,B,k=.05)],.045,340,noise=.003,crease=34)]
        # брюшко выходит из-под коротких надкрылий: четыре кольца
        for i in range(4): z=-.46-.105*i;w=.30-.055*i;o.append(loft(r,[ring((0,.44-.030*i,z+.06),w*.94,12,(0,0,1),sy=.80),ring((0,.44-.030*i,z+.01),w,12,(0,0,1),sy=.80),ring((0,.435-.030*i,z-.045),w*.90,12,(0,0,1),sy=.80)],[BK2,0x9A5A2A if i%2 else BK2],B,crease=26))
        o.append(bent(r,[(0,.34,-.80),(0,.30,-.90)],[.075,.004],BK2,B,7))
        zig=lambda p:.055*(1-2*abs(((p*2.6)%1)-.5)*2)
        def warp(p,q): return q+zig(p)*np.sin(np.pi*min(1,q/.82))
        def paint(p,q,e):
            c=q-zig(p)*np.sin(np.pi*min(1,q/.82));band=.14<c<.33 or .54<c<.70;return lerp(OR,0xD8641C,p) if band and .05<p<.96 else lerp(0x46445A,0x1E1C26,min(1,p*.8+.35*q))
        for s,bn in((1,'ShellL'),(-1,'ShellR')): o.append(wing(r,s,bn,paint,.012,17,15,warp=warp,Z1=-.60,W=.385,H=.33))
        for s in(-1,1): o.append(glow(bent(r,[elyt(s,0,q,.022,W=.385,H=.33,Z1=-.60) for q in(.10,.35,.62,.90)],[.004,.012,.011,.003],GL,'ShellL' if s>0 else 'ShellR',4),1))
        # спинка: костяной череп смотрит вперёд и вверх
        T=EU(-34);at=lambda x,y,z:T.apply(V(x,y,z))+V(0,.53,.27)
        o.append(sculpt(r,[ell((0,.50,.25),(.33,.18,.20),BK2,B,k=.03)],.045,170,crease=34))
        o.append(sculpt(r,[ell(at(0,.085,-.02),(.235,.150,.19),BN,B,T,k=.03),ell(at(0,.05,.175),(.140,.085,.085),BN,B,T,k=.04)]+[ell(at(s*.098,.160,.085),(.070,.075,.060),0x1A151C,B,T,k=.012,sub=True) for s in(-1,1)]+[ell(at(0,.125,.215),(.028,.030,.034),0x1A151C,B,T,k=.008,sub=True)],.024,620,noise=.002,nf=16,crease=36))
        for s in(-1,1): o.append(glow(sculpt(r,[ell(at(s*.098,.125,.075),(.036,.036,.030),GL,B,T,k=.001)],.014,50),1))
        for i in range(5): o.append(bent(r,[at((i-2)*.044,.075,.245),at((i-2)*.046,.020,.262)],[.022,.016],0xEFE6D0,B,5,crease=16))
        o.append(sculpt(r,[ell((0,.39,.55),(.19,.12,.15),BK2,'Head',k=.03),ell((0,.36,.68),(.12,.065,.09),BK,'Head',k=.03),ell((0,.455,.60),(.07,.035,.07),OR,'Head',k=.01)],.034,260,noise=.002,crease=34));o+=eye(r,(.155,.41,.615),.040,GL)
        for s in(-1,1): o.append(bent(r,[(s*.08,.34,.69),(s*.18,.335,.80),(s*.15,.35,.94),(s*.03,.36,.99)],[.044,.042,.030,.003],[BK2,0x8A8494,0xCFC6D2],'Maw',6,sy=.7,crease=18))
        # лопаты: широкая пластина с четырьмя зубцами
        for sd,s in(('.L',1),('.R',-1)):
            b=r.pos[r.i('Lo0'+sd)];f=V(s*.62,.06,.66);d=f-b;y=V(s*.55,.50,.62);y/=np.linalg.norm(y);z=d/np.linalg.norm(d);x=np.cross(y,z);x/=np.linalg.norm(x);y=np.cross(z,x);R0=R.from_matrix(np.c_[x,y,z]);lo='Lo0'+sd
            o.append(bent(r,[b,b+d*.35],[.056,.060],[BK2],lo,6));o.append(lump(r,b+d*.72,(.125,.036,.185),0x6A6474,lo,5+s,R0,1,.05));o.append(lump(r,b+d*.70+y*.022,(.085,.024,.13),0x8A8494,lo,8+s,R0,1,.04))
            for g in range(4): u=(g-1.5)*.066;p=b+d*.98+x*u;o.append(bent(r,[p-z*.05,p+z*(.115-.012*abs(g-1.5)*2)-y*.012],[.030,.004],0xD9CFC2,lo,5,crease=14))
            o.append(lump(r,b+d*.86+y*.045,(.075,.035,.065),SO,lo,21+s,R0,1,.18))
        return o+feelers(r,BK,OR,(.11,.44,.64),4)+limbs(r,(BK,BK2,0x4A4858),0xB0A4A0,1.0,joint=0x6A3A1C)
    return own.beetle('gravebeetle',body,1.2)
# ---------- черепахи ----------
def dome(H=.33,W=.47,L=.575,y0=.37,z0=-.02):
    """развёртка купола: p вбок (к +x), q вперёд, край на расстоянии единица"""
    def F(p,q,l=0.):
        d=np.hypot(p,q);h=min(1.12,d)*np.pi/2;a=np.arctan2(p,q);n=V(np.sin(h)*np.sin(a)/W,np.cos(h)/H,np.sin(h)*np.cos(a)/L);n/=np.linalg.norm(n);return V(np.sin(h)*np.sin(a)*W,y0+np.cos(h)*H,z0+np.sin(h)*np.cos(a)*L)+n*l
    return F
BZ=(.80,.46,.15,-.17,-.48,-.80);MID=[(a+b)/2 for a,b in zip(BZ[:-1],BZ[1:])];ANG=(20,58,90,121,156)
def spine(w0=.15,w1=.27): return [[(-w0*(.8 if i==0 else 1),BZ[i]),(w0*(.8 if i==0 else 1),BZ[i]),(w1,MID[i]),(w0*(.8 if i==4 else 1),BZ[i+1]),(-w0*(.8 if i==4 else 1),BZ[i+1]),(-w1,MID[i])] for i in range(5)]
def sides(w0=.15,w1=.27,R_=.82):
    at=lambda a:(R_*np.sin(np.radians(a)),R_*np.cos(np.radians(a)));o=[]
    for i in range(4): P=[(w1,MID[i]),(w0,BZ[i+1]),(w1,MID[i+1]),at(ANG[i+1]),at((ANG[i]+ANG[i+1])/2),at(ANG[i])];o+=[P,[(-x,y) for x,y in P]]
    return o
def border(n=22,R0=.85,R1=1.10): 
    a=np.radians(np.arange(n+1)*360/n+360/n/2);return [[(R0*np.sin(a[i]),R0*np.cos(a[i])),(R1*np.sin(a[i]),R1*np.cos(a[i])),(R1*np.sin(a[i+1]),R1*np.cos(a[i+1])),(R0*np.sin(a[i+1]),R0*np.cos(a[i+1]))] for i in range(n)]
def flesh(r,skin,skin2,nail,beak,iris,horn=False,scales=None,eyeglow=0.,skull=False):
    """всё, что выглядывает из панциря: шея в складках, голова с клювом, лапы в щитках, хвост"""
    o=[];li=mix(skin,1.12);hd=sculpt(r,[cone((0,.32,.36),(0,.42,.62),.128,.100,skin,'Neck1',k=.05),ell((0,.455,.70),(.135,.112,.155),skin,'Head',k=.05),ell((0,.415,.80),(.105,.068,.090),li,'Head',k=.03)]+[ell((s*.082,.522,.71),(.062,.036,.085),skin2,'Head',k=.02) for s in(-1,1)],.022,540,noise=.003,nf=14,crease=40)
    for i in range(3): p=V(0,.33+.035*i,.42+.055*i);o.append(loft(r,[ring(p-V(0,0,.018),.122-.006*i,12,(0,.35,1)),ring(p,.134-.007*i,12,(0,.35,1)),ring(p+V(0,.006,.020),.120-.006*i,12,(0,.35,1))],[skin2,skin],'Neck1',cap=False,crease=50))
    o+=[gape(r,hd,(.425,.72),-.06,line=.006),gaze(r,hd,(.112,.488,.775),.041,iris,out=44,up=6,glow=eyeglow,lid=skin2,frown=14,open_=32,pupil=(14,26))]
    o+=[rod(r,[V(0,.462,.858),V(0,.440,.920),V(0,.378,.915)],[.060,.040,.003],beak,'Head',7,crease=22),rod(r,[V(0,.392,.845),V(0,.384,.888),V(0,.404,.900)],[.046,.028,.003],beak,'Maw',6,crease=25)]
    for s in(-1,1):       # надбровные щитки
        for i,(x,y,z,a) in enumerate(((.085,.555,.735,.050),(.075,.553,.655,.046),(.030,.565,.700,.036))): o.append(lump(r,(s*x,y,z),(a,.016,a*.9),mix(scales or skin2,1.0+.08*(i%2)),'Head',80+i+3*s,EU(6,0,-s*(24 if i<2 else 6)),1,.08))
        if horn: o.append(bent(r,[(s*.095,.545,.63),(s*.15,.585,.56),(s*.165,.605,.48)],[.034,.024,.003],nail,'Head',5,crease=14))
    o.append(rod(r,[V(0,.27,-.50),V(0,.20,-.64),V(0,.15,-.76)],[.075,.048,.004],skin,'TailA',7,crease=34))
    for i in range(3): o.append(lump(r,(0,.330-.050*i,-.55-.075*i),(.040-.007*i,.026,.036),scales or skin2,'TailA',90+i,EU(-28),1,.08))
    for nm,s,z in(('LegFL',1,.32),('LegFR',-1,.32),('LegBL',1,-.33),('LegBR',-1,-.33)):
        f=.03 if z>0 else -.02;o.append(sculpt(r,[cone((s*.31,.30,z),(s*.42,.09,z+f),.118,.094,skin,nm,k=.04),ell((s*.43,.055,z+f+.02),(.110,.055,.125),skin2,nm,k=.025)],.026,210,crease=42))
        for i,(h,y,b) in enumerate(((.42,.245,.052),(.47,.175,.058),(.495,.105,.050))):       # щитки на лапе снаружи и спереди
            o.append(lump(r,(s*h,y,z+f+.030),(.022,.038,b),scales or skin2,nm,100+i+int(z*30)+7*s,EU(0,-s*24 if z>0 else s*10,s*-22),0,.05))
            if z>0: o.append(lump(r,(s*(h-.085),y-.01,z+f+.105-.004*i),(b*.95,.036,.020),mix(scales or skin2,1.1),nm,120+i+7*s,EU(-14,s*16,0),0,.05))
        for q in(-.062,0,.062): o.append(rod(r,[V(s*.43+q,.052,z+f+.105),V(s*.43+q*1.1,.040,z+f+.155),V(s*.43+q*1.15,.010,z+f+.185)],[.028,.022,.003],nail,nm,5,crease=20))
    return o
def under(r,col,belly,em=0.,F=None): 
    o=sculpt(r,[ell((0,.30,0),(.41,.115,.53),belly,B,k=.04),ell((0,.38,-.02),(.44,.30,.545),col,B,k=.02,bias=.002)],.040,420,noise=.003,nf=9,crease=34)
    if em: o.em=np.where(o.v[o.f].mean(1)[:,1]>.36,em,0.)
    return o
def turf(r,c,n,rng,col,k=.10,bone='Top',spread=.05):
    """пучок травы: узкие листья конусом"""
    o=[]
    for i in range(n): a=rng.random()*6.28;d=V(np.cos(a)*.42,1,np.sin(a)*.42);p=V(*c)+V(np.cos(a),0,np.sin(a))*spread*rng.random();o.append(bent(r,[p-V(0,.02,0),p+d*k*.5*rng.uniform(.8,1.1),p+d*k*rng.uniform(.8,1.2)+V(np.cos(a),-.2,np.sin(a))*k*.25],[.012,.010,.001],mix(col,rng.uniform(.85,1.2)),bone,3,crease=60))
    return o
def turtle():
    """каменная черепаха: на спине вырос сад, кривое деревце, грибы, мох и стоячий камень"""
    SL=(0x66778A,0x74869A,0x586879,0x8292A4);MS=(0x6E8E3A,0x7FA044,0x5E7E34)
    def body(r):
        rng=np.random.default_rng(51);F=dome();o=[under(r,0x2E3640,0x5C6844)];moss={1,2,7,10}
        for i,P in enumerate(spine()+sides()):
            if i in moss: c=MS[i%3];o.append(scute(r,F,P,.066,(mix(c,.55),mix(c,.82),c,mix(c,1.15)),peak=.022,inset=.62,crease=50))
            else: o.append(rings_(r,F,P,.046,mix(SL[int(rng.integers(4))],rng.uniform(.90,1.08)),k=3))
        for i,P in enumerate(border()): c=mix(SL[(i*3)%4],.92+.12*(i%2));o.append(scute(r,F,P,.040,(mix(c,.7),mix(c,1.15),c,c),peak=.008,gap=.07,inset=.66))
        # деревце
        g=F(-.02,.02,.05);o.append(bent(r,[g-V(0,.06,0),g+V(.05,.12,.02),g+V(-.03,.25,.0),g+V(.04,.38,-.03)],[.062,.044,.036,.020],[0x5A4230,0x6E5240],'Top',7,crease=34))
        for q in((.13,.05,.06),(-.12,.02,-.03),(.02,-.02,-.12)): o.append(bent(r,[g+V(0,.0,0),g+V(q[0]*.7,.0,q[2]*.7),g+V(q[0],-.045+q[1]*.2,q[2])],[.030,.022,.004],0x5A4230,'Top',5))
        o.append(bent(r,[g+V(-.02,.24,0),g+V(-.12,.33,.03),g+V(-.17,.41,.04)],[.022,.016,.004],0x6E5240,'Top',5))
        CR=[(g+V(x,y,z),V(a,a*.80,a*.95),c) for x,y,z,a,c in((.05,.47,-.03,.165,0xDC662A),(-.15,.45,.04,.115,0xF0982E),(.17,.41,.06,.105,0xC84E24),(.02,.60,.0,.110,0xF6B03E),(-.06,.44,-.14,.105,0xD25A26))]
        for i,(c_,h,c) in enumerate(CR): o.append(pebble(r,c_,h*.90,mix(c,.74),'Top',400+i,None,.08,0,8,4))
        o.append(leaves(r,CR,None,rng,'Top',.098,.044,1.35))
        for p,q,h,c in((.36,.30,.10,0xC23A28),(.43,.22,.07,0xC23A28),(.34,.18,.055,0xD8502E)):      # мухоморы
            x=F(p,q,.05);o.append(bent(r,[x-V(0,.03,0),x+V(.01,h,0)],[.022,.016],0xF1E4CB,'Top',5));o.append(pebble(r,x+V(.01,h+.004,0),(h*.66,h*.46,h*.66),c,'Top',int(h*999),None,.03,0,9,4,1.25,.6,.7))
            for a in range(3): o.append(lump(r,x+V(.01+np.cos(a*2.1)*h*.34,h+h*.28,np.sin(a*2.1)*h*.34),(.011,.007,.011),0xFFF6E4,'Top',a,None,0,.02))
        x=F(-.38,-.24,.04);o.append(lump(r,x+V(0,.085,0),(.062,.135,.040),SL[3],'Top',77,EU(8,30,-10),1,.10));o.append(glow(lump(r,x+V(-.015,.11,.040),(.018,.030,.010),AMB,'Top',78,EU(8,30,-10),1,.05),.9))      # стоячий камень
        for p,q,l,w in((.30,-.34,.15,.036),(.38,-.26,.10,.028),(-.40,.34,.13,.034)): x=F(p,q,.03);d=F(p,q,.3)-x;o.append(shard(r,x,d/np.linalg.norm(d)+V(0,.6,0),l,w,AMB,B,5,.62))
        for p,q in((-.16,.36),(.14,-.30),(-.30,.10),(.30,.02),(.04,.44)): o+=turf(r,F(p,q,.05),5,rng,MS[1],.11)
        return o+flesh(r,0x7E8E58,0x55663C,0xD8CDB0,0x4B4A3C,0xE8A83A,scales=0x687A48)
    return shells.tort('turtle',body,1.12,1.45,{'Top':((0,.40,0),(46,5,.5,9))})
def turn_(a): return EU(0,a,0)
def sandturtle():
    """песчаный панцирник: щитки ступенчатыми пирамидами, вершины золотые, по краю глазурь"""
    SD=(0xC08A4C,0xD09C5C,0xB27C42);TC=0xA8552F;TQ=0x2FA39A;GO=0xF0BC48;LZ=0x2C5596
    def body(r):
        F=dome(.31,.48,.585);o=[under(r,0x4E2E1E,0xA88858)]
        def steps(P,h,n,k):
            prof=[];b=0.
            for i in range(n):
                q=1-i*(.80/n) if i<n-1 else .27;t=hexc(SD[(k+i)%3])*(1.05-.05*(i%2)) if i<n-1 else hexc(GO);l=b+h*(1.15-.25*i)/n;g=.95 if i==0 else .985
                prof+=[(q*g,b-(.02 if i==0 else -.002),t*.56),(q*(g-.015),l-.012,t*.98),(q*(g-.055),l,np.clip(t*1.30,0,1))];b=l
            prof.append((0.,b+.040,np.clip(hexc(GO)*1.18,0,1)));o.append(pillow(r,F,rounded(P,.10) if len(P)<6 else np.array(P,float),prof,B))
        for i,P in enumerate(spine()): steps(P,(.13,.18,.20,.17,.12)[i],4,i)
        for i,P in enumerate(sides()): steps(P,(.12,.15,.14,.11)[i//2],4,i)
        for i,P in enumerate(border()):
            t=(TQ,TC,TQ,0xD8C49A)[i%4];o.append(scute(r,F,P,.046,(mix(t,.62),mix(t,1.2),t,t),peak=.006,gap=.06,inset=.72,crease=14))
        for s in(-1,1):       # шипы воротника и боков
            for a,l in((34,.10),(62,.13),(96,.13),(130,.11)): p=F(1.02*np.sin(np.radians(a))*s,1.02*np.cos(np.radians(a)),.03);d=V(s*np.sin(np.radians(a)),.42,np.cos(np.radians(a))*.8);d/=np.linalg.norm(d);o.append(bent(r,[p-d*.02,p+d*l*.5,p+d*l+V(0,.02,0)],[.042,.030,.003],[0xD8C49A,0xF6E8C4],B,5,crease=14))
        return o+flesh(r,0xC09A62,0x8A5E36,0xF0E2C0,0x5A3E28,0xF0A030,True,0xA06A3A)
    return shells.tort('sandturtle',body,1.3,1.5)
def lavaturtle():
    """лавовый панцирник: на спине вулкан, лава стекает между базальтовыми щитками"""
    BS=(0x302B3B,0x3A3447,0x272332,0x474056)
    def body(r):
        rng=np.random.default_rng(53);F=dome(.32,.47,.575);o=[under(r,0xFF8A28,0x4A2C28,.95)]
        for i,P in enumerate(spine()+sides()): c=mix(BS[int(rng.integers(4))],rng.uniform(.9,1.12));o.append(scute(r,F,P,.052+.012*(i%2),(mix(c,.70),mix(c,2.1),mix(c,1.05),mix(c,.88)),peak=.018,gap=.19,inset=.72,base=-.03,crease=14))
        for i,P in enumerate(border()): c=mix(BS[(i*3)%4],.95+.1*(i%2));o.append(scute(r,F,P,.046,(mix(c,.7),mix(c,1.8),c,c),peak=.010,gap=.10,inset=.66,crease=14))
        # гора: ребристый конус с рваной кромкой, внутри озеро
        g=F(0,-.02,.0);n=14;a=np.arange(n)*2*np.pi/n;w=1+.10*np.sin(a*3+1)+.07*np.sin(a*5);top=.40+.05*np.sin(a*2+.6)+.03*np.sin(a*5+2);R_=lambda q,y:np.c_[g[0]+np.cos(a)*q*w,np.broadcast_to(g[1]+y,(n,)),g[2]+np.sin(a)*q*w*1.10]
        RW=[(R_(.315,-.09),BS[2],.7),(R_(.245,.08),BS[0],1.),(R_(.185,.21),BS[1],1.1),(R_(.140,top-.05),0x7A5A5E,1.),(R_(.118,top),0xB06A4C,1.1),(R_(.088,top-.035),0xD8501A,1.),(R_(.082,.24),0xF07A20,1.)]
        cone_=sheet(r,[q for q,*_ in RW],np.array([hexc(c)[None]*k*(1+.55*(w-1)*2)[:,None] for _,c,k in RW]),'Top',flip=False);i_=n*2*2
        if (cone_.nn[i_,0]*(cone_.v[cone_.f[i_,0]]-g)*V(1,0,1)).sum()<0: cone_.f=cone_.f[:,::-1];cone_.cc=cone_.cc[:,::-1];cone_.nn=-cone_.nn[:,::-1]
        o.append(cone_);o.append(loft(r,[R_(.090,.28),R_(.086,.325)],[HOT],'Top',em=1.,crease=40))
        for t,L in((.5,1.),(2.3,.86),(3.7,1.),(5.2,.8)):      # потоки
            d=V(np.cos(t),0,np.sin(t));P=[(.112,top.mean()-.012),(.150,.300),(.195,.20),(.255,.085),(.33*L,-.005),(.40*L,-.075)];o.append(glow(bent(r,[g+V(d[0]*q*1.03,y,d[2]*q*1.13)+V(-d[2],0,d[0])*.020*np.sin(i*1.7+t) for i,(q,y) in enumerate(P)],[.022,.034,.032,.046,.050,.012],[0xFFC040,HOT,0xFF7A1E,LAVA],'Top',6,sy=.42),1.))
        for i in range(9): t=i*.70+.3;q=.30+.05*rng.random();p=g+V(np.cos(t)*q,-.045,np.sin(t)*q*1.1);o.append(lump(r,p,(.055,.048,.050),BS[i%4],'Top',500+i,turn_(i*40),1,.16))
        for s in(-1,1):
            for a_,l in((50,.12),(84,.14),(118,.12)): p=F(1.0*np.sin(np.radians(a_))*s,1.0*np.cos(np.radians(a_)),.03);d=V(s*np.sin(np.radians(a_)),.55,np.cos(np.radians(a_))*.7);d/=np.linalg.norm(d);o.append(bent(r,[p-d*.02,p+d*l*.55,p+d*l],[.046,.032,.003],[BS[1],0xE8762A],B,5,crease=12))
        return o+flesh(r,0x8E3A28,0x5A2622,0xF0D0A0,0x2A2430,HOT,True,0x322C3C,.6)
    return shells.tort('lavaturtle',body,1.32,1.75)
def boneturtle():
    """костяная черепаха: рёбра поверх тёмного купола, на нём надгробие, черепа и свечи; голова голый череп"""
    BN=(0xD8CCB0,0xC8BA9C,0xE6DCC4);ST=(0x6A687E,0x7A7890,0x5A586C);DK=0x2E2A34
    def body(r):
        rng=np.random.default_rng(54);F=dome(.32,.46,.565);o=[under(r,DK,0x4A5046)]
        for i,P in enumerate(spine(.11,.17)): c=mix(BN[i%3],.92);o.append(scute(r,F,P,.075,(mix(c,.60),mix(c,1.1),c,mix(c,.86)),peak=.030,gap=.12,inset=.60,crease=30))
        for i in range(5):       # отростки хребта
            p=F(0,MID[i],.08);o.append(bent(r,[p,p+V(0,.055,-.03),p+V(0,.085,-.075)],[.034,.024,.004],BN[2],B,5,crease=20)) if i in(0,4) else None
        for s in(-1,1):       # рёбра от хребта к краю
            for k,(a,q0) in enumerate(((30,.62),(52,.36),(76,.12),(100,-.10),(124,-.34),(150,-.60))):
                e=np.array([np.sin(np.radians(a)),np.cos(np.radians(a))]);b=np.array([.10,q0]);P=[F(s*(b[0]*(1-u)+e[0]*u*1.0),b[1]*(1-u)+e[1]*u,.030+.040*np.sin(np.pi*u)) for u in(0,.22,.45,.70,.92)];o.append(bent(r,P,[.036,.032,.030,.031,.024],[BN[1],BN[0],BN[2]],B,6,sy=.8,crease=34))
        for i,P in enumerate(border(20)): c=mix(BN[(i*2)%3],.90+.10*(i%2));o.append(scute(r,F,P,.046,(mix(c,.58),mix(c,1.1),c,mix(c,.9)),peak=.012,gap=.10,inset=.62,crease=24))
        def stone(at,h,w,t,yaw_,lean,c):      # надгробие с закруглённым верхом и глазом
            q=np.linspace(0,np.pi,7);out=[(-w,-.10),(w,-.10)]+[(w*np.cos(a),h-w+w*np.sin(a)) for a in q];T=EU(lean,yaw_,rng.uniform(-9,9));n=len(out);k=.88;v=[T.apply(V(x*(k if z!=0 else 1),y if y<0 else y*(1 if z==0 else .985),z*t+(0 if z else 0)))+at for z in(-1,-.6,.6,1) for x,y in out];f=[]
            v=[T.apply(V(x*(k if abs(z)==1 else 1),y,z*t))+at for z in(-1,-.6,.6,1) for x,y in out]
            for i_ in range(3):
                for j in range(n): a=i_*n+j;b=i_*n+(j+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]]
            v+=[T.apply(V(0,h*.45,-t))+at,T.apply(V(0,h*.45,t))+at];m_=len(v)
            for j in range(n): f+=[[j,(j+1)%n,m_-2],[3*n+j,3*n+(j+1)%n,m_-1]]
            v=np.array(v);f=np.array(f);u=np.clip((v@T.apply(V(0,1,0))-at@T.apply(V(0,1,0)))/h,0,1);m=M(v,f,np.tile(hexc(c),(len(f),1)),wrow(r,m_,'Top'),None,34);m.cc=np.clip(hexc(c)*(.62+.62*u[f])[...,None]*np.where((np.arange(len(f))//2//n)[:,None,None]==1,1.,1.12),0,1);o.append(face(m,at+T.apply(V(0,h*.4,0))))
            g=[T.apply(V(x*w*2.4,h*.62+y*w*2.4,t*1.06))+at for x,y in((-.20,0),(-.08,.10),(.08,.10),(.20,0),(.08,-.10),(-.08,-.10),(-.20,0))];o.append(glow(bent(r,g,[.009]*7,GL,'Top',4),.9));return T
        stone(F(-.04,-.16,.02),.46,.135,.045,14,-10,ST[1]);stone(F(.34,.16,.0),.27,.085,.034,-24,-14,ST[0]);stone(F(-.36,-.36,.0),.24,.080,.034,34,-8,ST[2])
        def skull(c,k,y):
            T=EU(-8,y,0);p=lambda *a:T.apply(V(*a)*k)+c;o.append(sculpt(r,[ell(p(0,.10,0),V(.115,.10,.125)*k,BN[2],'Top',T,k=.02*k),ell(p(0,.05,.09),V(.075,.05,.06)*k,BN[0],'Top',T,k=.03*k)]+[ell(p(s*.048,.095,.105),V(.034,.036,.035)*k,DK,'Top',T,k=.004*k,sub=True) for s in(-1,1)],.026*k,200,crease=36))
            for s in(-1,1): o.append(lump(r,p(s*.047,.092,.085),V(.026,.026,.018)*k,DK,'Top',7,T,0,.02))
        skull(F(-.28,.20,.03),.95,-18);skull(F(.22,-.44,.03),.80,150);skull(F(.16,.40,.03),.72,24)
        for p_,q,h in((-.14,.34,.12),(-.42,.04,.09),(.40,-.10,.13),(.30,-.22,.08),(.10,-.02,.07)):      # свечи с зелёным огнём
            x=F(p_,q,.02);o.append(bent(r,[x-V(0,.03,0),x+V(0,h*.6,0),x+V(.004,h,0)],[.030,.024,.021],[0xE8DEC4,0xF4ECD6],'Top',6));o.append(glow(bent(r,[x+V(.004,h,0),x+V(.004,h+.028,0),x+V(.006,h+.085,0)],[.008,.021,.001],[0xD8FFE0,GL],'Top',5),1.))
        # голова-череп: кость поверх шеи, тёмные глазницы, зелёные огни
        o.append(sculpt(r,[cone((0,.32,.36),(0,.42,.60),.105,.075,0x5C6654,'Neck1',k=.05)],.030,150,crease=40))
        for i in range(4): p=V(0,.355+.032*i,.40+.055*i);o.append(lump(r,p+V(0,.055,0),(.052,.050,.030),BN[1],'Neck1',30+i,EU(-22),1,.06))
        o.append(sculpt(r,[ell((0,.475,.70),(.150,.120,.165),BN[0],'Head',k=.04),ell((0,.440,.84),(.100,.070,.095),BN[2],'Head',k=.04)]+[ell((s*.100,.545,.70),(.065,.030,.10),BN[2],'Head',k=.03) for s in(-1,1)]+[ell((s*.118,.485,.790),(.052,.050,.055),DK,'Head',k=.012,sub=True) for s in(-1,1)]+[ell((s*.034,.470,.930),(.016,.020,.025),DK,'Head',k=.006,sub=True) for s in(-1,1)],.021,760,noise=.002,nf=16,crease=38))
        for s in(-1,1): o.append(lump(r,(s*.100,.485,.770),(.040,.040,.034),DK,'Head',3,None,1,.02));o.append(glow(sculpt(r,[ell((s*.112,.488,.792),(.024,.024,.020),GL,'Head',k=.001)],.010,50),1.));o.append(bent(r,[(s*.12,.55,.62),(s*.19,.60,.54),(s*.19,.65,.45)],[.036,.026,.003],[BN[1],BN[2]],'Head',6,crease=16))
        o.append(rod(r,[V(0,.468,.900),V(0,.440,.962),V(0,.372,.950)],[.062,.040,.003],BN[2],'Head',7,crease=22));o.append(sculpt(r,[ell((0,.375,.78),(.095,.030,.13),BN[1],'Maw',k=.02),cone((0,.378,.88),(0,.402,.930),.040,.008,BN[2],'Maw',k=.02)],.020,160,crease=30))
        for i in range(4):
            for s in(-1,1): o.append(bent(r,[(s*(.085-.010*i),.412,.78+.032*i),(s*(.083-.010*i),.385,.785+.032*i)],[.012,.003],0xF2EAD6,'Head',4,crease=14))
        # лапы: тёмная плоть, поверх кости
        for nm,s,z in(('LegFL',1,.32),('LegFR',-1,.32),('LegBL',1,-.33),('LegBR',-1,-.33)):
            f=.03 if z>0 else -.02;o.append(sculpt(r,[cone((s*.31,.30,z),(s*.42,.09,z+f),.100,.074,0x5C6654,nm,k=.04),ell((s*.43,.050,z+f+.02),(.100,.050,.115),0x48513F,nm,k=.025)],.028,170,crease=42));o.append(bent(r,[(s*.40,.29,z+f+.03),(s*.475,.20,z+f+.045),(s*.505,.09,z+f+.04)],[.038,.026,.038],[BN[0],BN[2]],nm,6,sy=.8,crease=30))
            for q in(-.062,0,.062): o.append(rod(r,[V(s*.43+q,.056,z+f+.075),V(s*.43+q*1.1,.052,z+f+.140),V(s*.43+q*1.15,.008,z+f+.190)],[.026,.024,.003],BN[2],nm,5,crease=20))
        for i in range(5): p=V(0,.285-.034*i,-.53-.060*i);o.append(lump(r,p,(.050-.007*i,.046-.006*i,.034),BN[i%3],'TailA',60+i,EU(28),1,.06))
        return o
    return shells.tort('boneturtle',body,1.28,1.55)
ALL=dict(beetle=beetle_,lavabeetle=lavabeetle,gravebeetle=gravebeetle,turtle=turtle,sandturtle=sandturtle,lavaturtle=lavaturtle,boneturtle=boneturtle)
def one(n): return ALL[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result()[:3])
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1300:])
