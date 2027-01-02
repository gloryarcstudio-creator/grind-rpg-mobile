"""Кости: гладкий скелет для жителей погоста. Череп с надбровьями и скулами, настоящая грудная клетка, позвонки с отростками, таз, кисти и стопы.
Свет везде идёт от самой фигуры, граней не видно; кость темнеет во впадинах и снизу. Внутри рёбер тлеет огонёк души."""
from sculpt import *
from tailor import web
from scipy.interpolate import CubicSpline
BONE,AGED,DIRT=hexc(0xF2E6CA),hexc(0xB99F74),hexc(0x6E5638);PIT_=0x2A2420;GLOW=0x7CFF8E;FAT=1.14
SDS=(('.L',1),('.R',-1))
unit=lambda a:a/max(np.linalg.norm(a),1e-9)
def stain(v,seed=0.): return .5+.5*np.sin(v@V(41.,29.,37.)+seed+2.1*np.sin(v@V(-23.,31.,19.)+seed*1.7))
def tone(v,n,hollow=0.,seed=0.,pale=BONE,mid=AGED,dirt=DIRT):
    """цвет кости в точке: v место, n нормаль, hollow впадина 0..1"""
    d=np.clip(.40*stain(v,seed)**1.5+.42*np.clip(-n[...,1],0,1)+.14*np.clip(-n[...,2],0,1),0,1)[...,None];h=np.clip(hollow,0,1)[...,None] if np.ndim(hollow) else hollow
    c=pale*(1-d)+mid*d;return np.clip(c*(1-h)+dirt*h,0,1)
def bend(m):
    """изгиб поверхности в каждом углу сетки: впадины > 0, рёбра < 0"""
    v,f=m.v,m.f;_,q=np.unique(np.round(v*20000).astype(int),axis=0,return_inverse=True);g=q.ravel()[f];n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;c=v[f].mean(1)
    E=np.sort(np.vstack([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]),1);F=np.tile(np.arange(len(f)),3);o=np.lexsort((E[:,1],E[:,0]));E=E[o];F=F[o];s=np.where((E[1:]==E[:-1]).all(1))[0];A=F[s];B=F[s+1]
    d=np.einsum('ij,ij->i',n[A],c[B]-c[A])+np.einsum('ij,ij->i',n[B],c[A]-c[B]);h=np.clip(d/np.maximum(np.linalg.norm(c[A]-c[B],axis=1),1e-6),-1,1);K=np.zeros(g.max()+1);Z=np.zeros(g.max()+1)
    for j in(0,1): np.add.at(K,E[s,j],h);np.add.at(Z,E[s,j],1)
    return (K/np.maximum(Z,1))[g]
def carve(r,ps,cell,tris,seed=0.,k=.9,base=.0,**kw):
    """вылепить и покрасить: тон считается в каждой точке, поэтому переходы мягкие"""
    m=sculpt(r,ps,cell,tris,jit=0.,smooth=cell*.6,crease=80,**kw);m.cc=tone(m.v[m.f],m.nn,np.clip(bend(m)*k+base,0,.85),seed);m.fc=m.cc.mean(1);return m
def shaft(r,P,R,b,n=8,rows=7,flat=None,seed=0.,side=(0,0,1),dark=.0,pale=BONE,mid=AGED):
    """длинная кость: P точки оси, R толщина вдоль неё (u,r), flat сплющивание поперёк (u,k)"""
    P=np.array(P,float);x=np.linspace(0,1,len(P));S=CubicSpline(x,P) if len(P)>2 else (lambda t,d=0:P[0]+(P[1]-P[0])*t if d==0 else P[1]-P[0]);uu,rr=np.array(R,float).T;u=np.unique(np.r_[np.linspace(0,1,rows),uu]);a=np.arange(n)*2*np.pi/n;G=[];O=[];K=[];rm=np.median(rr)
    fl=(lambda t:1.) if flat is None else (lambda t:np.interp(t,*np.array(flat,float).T))
    for t in u:
        d=unit(np.asarray(S(t,1)));X=np.array(side,float);X=unit(X-d*(X@d));Y=np.cross(d,X);p=np.asarray(S(t));q=np.interp(t,uu,rr);N=X*np.cos(a)[:,None]*1.+Y*np.sin(a)[:,None];O.append(p);g=p+(X*np.cos(a)[:,None]*fl(t)+Y*np.sin(a)[:,None])*q;G.append(g);K.append(tone(g,N,np.full(n,dark+.10*(q<rm)),seed,pale,mid))
    return web(r,G,K,b,O)
def ball(r,c,q,b,rot=None,n=8,rows=6,seed=0.,**kw):
    """округлый кусочек: суставная головка, коленная чашка, позвонок"""
    t=np.linspace(.02,np.pi-.02,rows);a=np.arange(n)*2*np.pi/n;q=np.array(q if np.ndim(q) else [q]*3,float);G=[];K=[]
    for w in t:
        N=np.c_[np.sin(w)*np.cos(a),np.full(n,np.cos(w)),np.sin(w)*np.sin(a)];g=N*q
        if rot is not None: g=rot.apply(g);N=rot.apply(N)
        g=g+np.array(c,float);G.append(g);K.append(tone(g,N,np.zeros(n),seed,**kw))
    return web(r,G,K,b,np.repeat(np.array(c,float)[None],rows,0))
def lit(m,k=1.): m.em[:]=k;return m
def tooth(r,a,b_,w,b,col=hexc(0xF7ECD2)):
    """зуб: чуть расширен посередине, край закруглён"""
    d=b_-a;return shaft(r,[a,b_],[(0,w*.80),(.45,w),(.86,w*.90),(1,w*.45)],b,5,2,pale=col,mid=col*.86)
def skull(r,h,k=1.,eye=GLOW,jaw=1.,cell=.0100,tris=980,col=None,seed=0.,few=False):
    """череп: высокий лоб, хмурые надбровья, скуловые дуги, глазницы с огнём, зубы. Нижняя челюсть висит на Maw и клацает"""
    e=lambda x,y,z:h+V(x,y,z)*k;j=-.012*jaw;J='Maw' if 'Maw' in r.names else 'Head';C=0xFFFFFF;L=lambda *q:tuple(np.array(q)*k)
    ps=[ell(e(0,.046,-.016),L(.121,.116,.133),C,'Head',k=.03),ell(e(0,.066,.052),L(.098,.074,.080),C,'Head',k=.04),ell(e(0,-.034,.074),L(.070,.052,.060),C,'Head',k=.030),cone(e(0,.030,.128),e(0,.006,.140),.016*k,.012*k,C,'Head',k=.016)]
    for s in(-1,1):
        ps+=[cone(e(s*.016,.034,.134),e(s*.082,.062,.094),.0205*k,.0135*k,C,'Head',k=.022),ell(e(s*.076,-.026,.082),L(.030,.021,.030),C,'Head',k=.016),cone(e(s*.088,-.022,.066),e(s*.114,-.012,-.010),.0125*k,.0115*k,C,'Head',k=.014)]
    for s in(-1,1): ps+=[ell(e(s*.134,.028,.052),L(.022,.036,.044),C,'Head',k=.024,sub=True),ell(e(s*.047,.011,.132),L(.031,.028,.050),C,'Head',E(0,0,s*14),k=.008,sub=True),ell(e(s*.0105,-.040,.142),L(.0100,.021,.030),C,'Head',E(0,0,s*13),k=.004,sub=True)]
    m=carve(r,ps,cell*k,tris if not few else 330,seed)
    q=(m.v[m.f]-h)/k;g=np.zeros(q.shape[:2])
    for s in(-1,1): g=np.maximum(g,np.clip(1.55-np.linalg.norm((q-V(s*.047,.011,.110))/V(.034,.031,.044),axis=2),0,1));g=np.maximum(g,np.clip(1.6-np.linalg.norm((q-V(s*.0105,-.042,.120))/V(.011,.022,.026),axis=2),0,1)*(q[...,2]>.098))
    W=np.zeros(q.shape[:2])
    for s in(-1,1): W=np.maximum(W,np.exp(-(np.linalg.norm((q-V(s*.047,.011,.105))/V(.030,.027,.040),axis=2)/.95)**2))
    m.cc=m.cc*(1-g[...,None])+(hexc(0x33281F)+hexc(eye)*.42*W[...,None])*g[...,None];m.fc=m.cc.mean(1);o=[m]        # впадины тёмные, вокруг огня их подсвечивает
    # нижняя челюсть: дуга с подбородком и ветвями к вискам
    A=np.linspace(-1.45,1.45,9);pts=[e(np.sin(a)*.072,-.112+j+.006*abs(a)**2,.050+np.cos(a)*.066) for a in A];o.append(shaft(r,[e(-.090,-.034+j*.4,-.004),e(-.084,-.082+j,.020),*pts[1:-1],e(.084,-.082+j,.020),e(.090,-.034+j*.4,-.004)],[(0,.010*k),(.10,.017*k),(.25,.019*k),(.5,.0215*k),(.75,.019*k),(.90,.017*k),(1,.010*k)],J,6 if not few else 5,13 if not few else 9,seed=seed+1,side=(0,1,0),flat=[(0,1.25),(.5,1.25),(1,1.25)]))
    o.append(ball(r,e(0,-.122+j,.116),L(.026,.018,.014),J,n=6,rows=4,seed=seed))
    o.append(shaft(r,[e(np.sin(a)*.056,-.084+j*.5,.060+np.cos(a)*.050) for a in np.linspace(-1.2,1.2,5)],[(0,.016*k),(1,.016*k)],'Head',4,5,pale=hexc(0x2A1E1A),mid=hexc(0x2A1E1A)))        # тьма между зубами
    T=lambda a,y:e(np.sin(a)*.0605,y,.071+np.cos(a)*.0565);up=np.linspace(-1.0,1.0,8 if not few else 5);lo=np.linspace(-.88,.88,7 if not few else 4)
    for i,a in enumerate(up): o.append(tooth(r,T(a,-.058),T(a,-.090-.004*(i in(1,6))),(.0092 if not few else .013)*k,'Head'))
    for a in lo: o.append(tooth(r,T(a,-.107+j)-V(0,0,.004),T(a,-.080+j)-V(0,0,.004),(.0085 if not few else .012)*k,J))
    # огонь в глазницах: ядро и язычок, вытянутый к виску
    c2=hexc(eye)*.55+.45
    for s in(-1,1): o.append(lit(ball(r,e(s*.046,.009,.114),L(.0205,.0190,.013),'Head',n=7,rows=5,pale=c2,mid=hexc(eye))))
    return o
def arm(r,sd,s,k=1.,seed=0.):
    """рука: плечевая с головкой и мыщелками, лучевая и локтевая, кисть, сжатая на рукояти"""
    K=k;k=k*FAT
    p=lambda n:r.pos[r.i(n+sd)];a,e,w=p('UpperArm'),p('LowerArm'),p('Wrist');d=e-a;f=w-e;up=V(0,.0205,0)*k;b1,b2,b3='UpperArm'+sd,'LowerArm'+sd,'Wrist'+sd
    o=[shaft(r,[a-d*.07,a+d*.5,e+d*.02],[(0,.006*k),(.03,.036*k),(.09,.050*k),(.17,.043*k),(.30,.029*k),(.60,.0265*k),(.82,.031*k),(.92,.042*k),(.98,.036*k),(1,.010*k)],b1,7,5,[(0,1),(.7,1),(.92,1.25),(1,1.2)],seed)]
    for i,q in enumerate((up,-up)): o.append(shaft(r,[e+f*(-.03 if i else .02)+q*.8,e+f*.45+q*1.25,e+f*.99+q*.9],[(0,.008*k),(.05,.028*k),(.16,.0225*k),(.55,.0175*k),(.86,.021*k),(.95,.026*k),(1,.010*k)],b2,6,4,None,seed+i,dark=.05*i))
    ps=[ell(w+V(s*.012,0,.002)*k,(.027*k,.024*k,.036*k),0xFFFFFF,b3,k=.014)]
    for i in range(4): z=(-.040+.0265*i)*k;ps.append(cone(w+V(s*.026*k,.004*k,z*.62),w+V(s*.094*k,-.001*k,z),.0125*k,.0120*k,0xFFFFFF,b3,k=.007))
    o.append(carve(r,ps,.0105*k,230,seed,1.1))
    for i in range(4):
        z=(-.040+.0265*i)*k;q=w+V(s*.099*k,-.004*k,z);x=q+V(s*.034,-.020,0)*k;y=x+V(-s*.010,-.040,0)*k;t=y+V(-s*.034,-.010,0)*k
        for j,(u,v_) in enumerate(((q,x),(x,y),(y,t))): o.append(shaft(r,[u,v_],[(0,.0105*k),(.15,.0140*k),(.5,.0092*k),(.88,.0125*k)] if j<2 else [(0,.0115*k),(.4,.0090*k),(1,.003*k)],b3,5,3,None,seed+i+j,dark=.06*j))
    q=w+V(s*.040*k,-.018*k,.040*k);x=q+V(s*.040,-.014,.016)*k;y=x+V(s*.026,-.026,-.010)*k
    o+=[shaft(r,[q,x],[(0,.010*k),(.15,.0140*k),(.5,.0100*k),(.86,.0135*k),(1,.006*k)],b3,5,3,None,seed),shaft(r,[x,y],[(0,.0120*k),(.4,.0095*k),(1,.003*k)],b3,5,3,None,seed)];return o
def leg(r,sd,s,k=1.,seed=0.):
    k=k*FAT
    p=lambda n:r.pos[r.i(n+sd)];u,l,f=p('UpperLeg'),p('LowerLeg'),p('Foot');d=l-u;q=f-l;b1,b2,b3='UpperLeg'+sd,'LowerLeg'+sd,'Foot'+sd
    o=[shaft(r,[u+V(-s*.020,.030,0)*k,u+V(s*.014,-.010,0)*k,u+d*.5+V(s*.006,0,.008)*k,l+d*.02],[(0,.020*k),(.04,.032*k),(.12,.036*k),(.24,.034*k),(.42,.031*k),(.66,.030*k),(.82,.036*k),(.92,.049*k),(.975,.044*k),(1,.014*k)],b1,8,6,[(0,1),(.7,1),(.92,1.12),(1,1.1)],seed)]
    o.append(ball(r,l+V(0,.010,.044)*k,(.026*k,.030*k,.016*k),b2,n=7,rows=5,seed=seed))
    o.append(shaft(r,[l-q*.02,l+q*.5+V(0,0,.008)*k,l+q*.97],[(0,.014*k),(.03,.045*k),(.09,.046*k),(.20,.034*k),(.50,.0265*k),(.82,.027*k),(.94,.036*k),(.985,.032*k),(1,.012*k)],b2,8,5,None,seed+1))
    o.append(shaft(r,[l+q*.06+V(s*.040,0,-.014)*k,l+q*.5+V(s*.034,0,-.010)*k,l+q*.98+V(s*.030,0,-.004)*k],[(0,.006*k),(.05,.019*k),(.18,.0130*k),(.80,.0125*k),(.93,.021*k),(1,.008*k)],b2,5,4,None,seed+2,dark=.05))
    y0=max(.035*k,0);C=0xFFFFFF;ps=[ell(V(f[0],y0+.010,f[2]-.028*k),(.027*k,.032*k,.036*k),C,b3,k=.016),ell(V(f[0],y0+.024,f[2]+.022*k),(.032*k,.024*k,.040*k),C,b3,k=.018)]
    for i,x in enumerate((-.032,-.011,.011,.032)): ps+=[cone(V(f[0]+x*k*.55,y0+.022,f[2]+.040*k),V(f[0]+x*k*1.05,y0-.002,f[2]+.112*k),.0125*k,.0125*k,C,b3,k=.006),cone(V(f[0]+x*k*1.05,y0-.002,f[2]+.116*k),V(f[0]+x*k*1.22,y0-.016,f[2]+(.156-.10*abs(x))*k),.0125*k,.0090*k,C,b3,k=.004)]
    o.append(carve(r,ps,.0110*k,250,seed,1.1));return o
def trunk(r,k=1.,ribs=6,soul=GLOW,arms=True,seed=0.,fire=1.,low=0.):
    """позвоночник с отростками, рёбра, грудина с хрящами, ключицы, лопатки, таз; soul: огонёк в груди"""
    p=lambda n:r.pos[r.i(n)];h,t,c,n=p('Hips'),p('Torso'),p('Chest'),p('Neck');o=[];lo=h[1]+.03*k;hi=n[1]+.055*k;m=13;zz=lambda y:np.interp(y,[h[1],t[1],c[1],n[1]],[h[2]-.02,t[2]-.034,c[2]-.058,n[2]-.01])
    for i in range(m):
        y=lo+(hi-lo)*i/(m-1);b='Hips' if y<t[1]-.10 else 'Torso' if y<c[1]-.02 else 'Chest' if y<n[1]-.03 else 'Neck';w=np.interp(i,(0,4,9,12),(.052,.047,.038,.033))*k;H=(hi-lo)/(m-1);q=V(0,y,zz(y))
        o.append(shaft(r,[q-V(0,H*.50,0),q+V(0,H*.50,0)],[(0,w*.45),(.14,w),(.5,w*.78),(.86,w),(1,w*.45)],b,6,2,None,seed+i))
        o.append(shaft(r,[q+V(0,0,-w*.6),q+V(0,-.012*k,-w*1.75)],[(0,.012*k),(.6,.0105*k),(1,.004*k)],b,4,2,None,seed+i,dark=.12))
    C=0xFFFFFF;ps=[ell(h+V(0,.010,-.044)*k,(.044*k,.062*k,.026*k),C,'Hips',k=.018),cone(h+V(-.030,-.046,.040)*k,h+V(.030,-.046,.040)*k,.018*k,.018*k,C,'Hips',k=.016)]
    for s in(-1,1): ps+=[ell(h+V(s*.072,.026,-.018)*k,(.052*k,.062*k,.020*k),C,'Hips',E(0,-s*32,-s*22),k=.018),cone(h+V(s*.098,.058,.000)*k,h+V(s*.080,-.020,.030)*k,.015*k,.019*k,C,'Hips',k=.016),cone(h+V(s*.080,-.020,.030)*k,h+V(s*.026,-.046,.042)*k,.019*k,.017*k,C,'Hips',k=.014),ell(h+V(s*.056,-.040,.004)*k,(.022*k,.020*k,.040*k),C,'Hips',k=.010,sub=True)]
    o.append(carve(r,ps,.0125*k,460,seed,1.))
    top=c[1]+.108*k;st=lambda u:V(0,top+.016*k-.190*k*u,c[2]+(.092+.036*np.sin(u*1.9))*k)      # грудина
    RX=(.100,.130,.148,.154,.148,.128);RZ=(.080,.104,.118,.122,.116,.100);car=hexc(0xDCCB9E)
    for i in range(ribs):
        y=top+.022*k-.0545*k*i;rx=RX[i]*k;rz=RZ[i]*k;cz=c[2]-.004;b='Chest' if y>c[1]-.10 else 'Torso';full=i<5
        for s in(-1,1):
            a=np.linspace(np.pi*.985,.50 if full else .95,8);P=[V(s*np.sin(q)*rx,y-.030*k*(1+np.cos(q))*(1.1+.10*i)*.62,cz+np.cos(q)*rz) for q in a];w=.0162-.0008*abs(i-2)
            o.append(shaft(r,P,[(0,.011*k),(.10,.0135*k),(.45,w*k),(.90,w*1.06*k),(1,.0085*k)],b,6,6,[(0,1),(.3,1.45),(.95,1.45),(1,1.2)],seed+i+s,side=(0,1,0)))
            if full: e_=P[-1];g=st(.10+.185*i);o.append(shaft(r,[e_-(P[-2]-e_)*-.10,(e_+g)/2+V(0,-.004,.008)*k,g+V(s*.010*k,0,-.003)],[(0,.0105*k),(.5,.0100*k),(1,.0095*k)],b,5,4,[(0,1.25),(1,1.25)],seed,side=(0,1,0),pale=car,mid=car*.84))
    o.append(shaft(r,[st(0),st(.35),st(.75),st(1.12)],[(0,.010*k),(.04,.025*k),(.16,.027*k),(.28,.0175*k),(.62,.0200*k),(.84,.0165*k),(1,.004*k)],'Chest',8,7,[(0,.55),(1,.55)],seed))
    for sd,s in SDS:
        a=p('UpperArm'+sd);J='Shoulder'+sd;o.append(shaft(r,[st(-.02)+V(s*.020,.004,-.004)*k,V(s*.070*k,top+.034*k,c[2]+.082*k),V(s*.130*k,top+.050*k,c[2]+.034*k),a+V(-s*.010*k,.044*k,.004)],[(0,.010*k),(.05,.0190*k),(.25,.0135*k),(.65,.0135*k),(.92,.0205*k),(1,.010*k)],J,6,8,None,seed))
        o.append(carve(r,[ell(a+V(-s*.066,-.040,-.070)*k,(.046*k,.078*k,.012*k),C,J,E(0,s*24,-s*10),k=.012),cone(a+V(-s*.092,.006,-.084)*k,a+V(s*.006,.040,-.030)*k,.0125*k,.016*k,C,J,k=.012)],.0140*k,190,seed,1.))
    if soul is not None:      # огонёк души за рёбрами, fire — во сколько раз он больше, low — насколько ниже: под рёбрами его не закрывает перевязь
        K_=k;k=k*fire
        q=V(0,top-(.115+low)*K_,c[2]+(.018+low*.25)*K_);g=hexc(soul);W=g*.35+.65;P=[q+V(0,-.052,0)*k,q+V(0,-.020,.004)*k,q+V(.004,.022,0)*k,q+V(-.006,.070,-.006)*k];m=shaft(r,P,[(0,.004*k),(.16,.034*k),(.36,.044*k),(.60,.030*k),(.82,.014*k),(1,.002*k)],'Chest',8,8,None,0.,pale=g,mid=g)
        u=np.clip((m.v[m.f][...,1]-q[1])/(.075*k),-.7,1)[...,None];m.cc=np.clip(W*(1-np.abs(u))+g*np.abs(u),0,1);m.fc=m.cc.mean(1);o.append(lit(m))
    return o
def bones(r,k=1.,arms=True,legs=True,soul=GLOW,seed=0.,fire=1.,low=0.):
    o=trunk(r,k,soul=soul,seed=seed,fire=fire,low=low)
    for sd,s in SDS:
        if arms: o+=arm(r,sd,s,k,seed+s)
        if legs: o+=leg(r,sd,s,k,seed+s*2)
    return o
