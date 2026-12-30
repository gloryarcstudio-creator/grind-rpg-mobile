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
    """жук-олень: тело отлито в critters.stagbeetle"""
    import critters
    return own.beetle('beetle',critters.stagbeetle,1.15)
def lavabeetle():
    """жук-носорог: тело отлито в critters.rhino"""
    import critters
    return own.beetle('lavabeetle',critters.rhino,1.3)
def gravebeetle():
    """жук-могильщик: тело отлито в critters.sexton"""
    import critters
    return own.beetle('gravebeetle',critters.sexton,1.2)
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
    """каменная черепаха: тело отлито в carapace.garden"""
    import carapace
    return shells.tort('turtle',carapace.garden,1.12,1.45,{'Top':((0,.40,0),(46,5,.5,9))})
def sandturtle():
    """песчаный панцирник: тело отлито в carapace.pyramids"""
    import carapace
    return shells.tort('sandturtle',carapace.pyramids,1.3,1.5)
def lavaturtle():
    """лавовый панцирник: тело отлито в carapace.volcano"""
    import carapace
    return shells.tort('lavaturtle',carapace.volcano,1.32,1.75)
def boneturtle():
    """костяная черепаха: тело отлито в carapace.graves_"""
    import carapace
    return shells.tort('boneturtle',carapace.graves_,1.28,1.55)
ALL=dict(beetle=beetle_,lavabeetle=lavabeetle,gravebeetle=gravebeetle,turtle=turtle,sandturtle=sandturtle,lavaturtle=lavaturtle,boneturtle=boneturtle)
def one(n): return ALL[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result()[:3])
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1300:])
