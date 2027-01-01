from heroes import *
from dress import cape,skirt,robe,tress,beardy,ruff,brush,relief,LOW,WARM,COOL,EVEN
from mien import FACE,FACEPAR,FACEPOS,visage,hang
import os
OUT=os.environ.get('OUT','out')
I=R.identity()
# Головной убор героя снимается: под шлемом из снаряжения его нет. Убор и то, что видно вместо него, лежат отдельными файлами
HAT,UNDER=[],[]
def hat(*m):
    """убор: файл env/hat_ГЕРОЙ, надет, пока нет шлема"""
    HAT.extend(flatl(m));return []
def under(*m):
    """волосы или лицо, которые убор закрывает целиком: файл env/under_ГЕРОЙ, надеты вместе со шлемом"""
    UNDER.extend(flatl(m));return []
SOLID=[]
def onhead(*m):
    """отлитая вещь, которая остаётся на герое и под шлемом: маска, повязка"""
    SOLID.extend(flatl(m));return []
def save_hero(n,rig,m,height,s):
    """WHOLE=1 пишет героя вместе с убором одним файлом: таким его снимают на портреты.
    Отлитые вещи (crowns.py) приходят со своим светом и пометками металла, поэтому рельеф и polish их обходят"""
    from props import S
    import polish as PL
    def ready(L,kind):
        a=[x for x in L if not getattr(x,'cast',False)];b=[x for x in L if getattr(x,'cast',False)];o=[]
        if a: o.append(PL.look(relief(headscale(rig,M.join(a))),rig,n,*kind) or None)
        for x in b: headscale(rig,x);x.calm=.25;o.append(x)
        return o
    import muffler
    for x in getattr(rig,'cloth',[])+muffler.FAIR: headscale_(rig,x)
    h=[ready(x,(k,)) for x,k in zip((HAT,UNDER),('hat','under'))];m=ready([m]+SOLID,());HAT.clear();UNDER.clear();SOLID.clear()
    def one(L): cv=np.concatenate([np.full(len(x.v),getattr(x,'calm',1.)) for x in L]);q=M.join(L);q.cv=cv;return q
    if os.environ.get('WHOLE'): return write_model(f'{OUT}/hero_{n}.bytes',rig,one(m+h[0]),'human',height,s)
    for x,k in zip(h,('hat','under')):
        if x: q=S();q.mesh(x,.35);q.save(f'{k}_{n}')
    return write_model(f'{OUT}/hero_{n}.bytes',rig,one(m),'human',height,s)
CH=['Cape1','Cape2','Cape3','Tail1','Tail2','Tail3']+FACE;CP=dict({'Cape1':'Chest','Cape2':'Cape1','Cape3':'Cape2','Tail1':'Head','Tail2':'Tail1','Tail3':'Tail2'},**FACEPAR)
def hrig(rig,tail=((0,1.76,-.13),(0,1.66,-.24),(0,1.48,-.28)),cape=((0,1.44,-.115),(0,1.14,-.19),(0,.82,-.23))):
    names=rig.names+CH;par=dict(HPAR,**CP);pos={n:rig.pos[i] for i,n in enumerate(rig.names)};rot={n:rig.rot[i] for i,n in enumerate(rig.names)}
    for i in range(3): pos[CH[i]]=V(*cape[i]);pos[CH[3+i]]=V(*tail[i]);rot[CH[i]]=rot[CH[3+i]]=I
    for n in FACE: pos[n]=V(*FACEPOS[n]);rot[n]=I
    return Rig(names,par,pos,rot)
# пружины: конец кости относительно неё, жёсткость, затухание, вес, предел в градусах
def springs(cape=True,tail=False,tl=.2):
    s={}
    if cape: s.update({'Cape1':((0,-.30,-.06),(60,9,1.2,38)),'Cape2':((0,-.32,-.04),(34,7,1.6,45)),'Cape3':((0,-.34,-.02),(24,6,1.6,50))})
    if tail: s.update({'Tail1':((0,-.1,-.11),(70,8,.6,40)),'Tail2':((0,-.18,-.04),(40,6,1,50)),'Tail3':((0,-tl,-.01),(30,5,1,55))})
    return s
def inflate(m,k):
    t=trimesh.Trimesh(m.v,m.f,process=False);m.v=m.v+t.vertex_normals*k;return m
def headscale_(rig,x):
    """только точки, кости уже не трогать"""
    keep=rig.pos.copy();headscale(rig,x);rig.pos[:]=keep
def headscale(rig,m,k=1.16,c=(0,1.55,.01)):
    own=[n for n in('Maw','LidsL','LidsR') if n in rig.names]      # морды нечисти: их кости тоже растут вместе с головой
    c=np.array(c);i=rig.i('Head');h=m.w[:,i:i+1]+m.w[:,[rig.i(n) for n in('Tail1','Tail2','Tail3',*FACE,*own)]].sum(1,keepdims=True);m.v=m.v+(m.v-c)*(k-1)*h
    for n in own: rig.pos[rig.i(n)]=c+(rig.pos[rig.i(n)]-c)*k
    for n in FACE: rig.pos[rig.i(n)]=c+(V(*FACEPOS[n])-c)*k      # веки и челюсть крутятся вокруг своих мест на выросшей голове
    return m
def wchain(rig,m,ys,bones):
    """веса по высоте между костями цепочки"""
    y=m.v[:,1];w=np.zeros((len(y),len(rig.names)))
    for i,b in enumerate(bones):
        a=np.interp(-y,[-v for v in ys],np.eye(len(ys))[i]);w[:,rig.i(b)]=a
    m.w=w/w.sum(1,keepdims=True);return m
def scalp(rig,col):
    """волосы под снятым убором: темя, затылок и пряди у висков"""
    return sculpt(rig,[ell((0,1.793,-.012),(.110,.082,.116),col,'Head',k=.03),ell((0,1.685,-.070),(.104,.116,.060),col,'Head',k=.03)]+[ell((s*.052,1.812,.082),(.054,.036,.048),col,'Head',E(0,0,-s*24),k=.02) for s in(-1,1)]+[cone((s*.100,1.78,.060),(s*.112,1.61,.070),.026,.008,col,'Head',k=.02) for s in(-1,1)],.016,360)
def eyepatch(rig,s):
    """повязка на глаз: выпуклый кожаный щиток, сверху широкий, книзу уже, по краю шов. s — сторона лица"""
    q=np.arange(18)*2*np.pi/18;C,S_=np.cos(q),np.sin(q);K=(np.abs(C)**3.2+np.abs(S_)**3.2)**(-1/3.2);X,Y=C*K,S_*K;X=X*np.where(Y<0,1-.34*Y*Y,1.);Y=Y+np.where(Y>0,.10*s*X,0)
    return loft(rig,[np.stack([s*.0430+w*X,1.6965+h*Y,.104+z-.60*(w*X)**2-np.where(s*X>.3,.012*e*(s*X-.3)/.7,0)],1) for w,h,z,e in((.037,.031,0,1),(.037,.031,.007,1),(.0335,.0275,.0105,.9),(.032,.026,.0100,.85),(.024,.019,.0145,.6),(.010,.008,.0165,0))],[0x120C0A,0x261A15,0x0E0908,0x150E0C,0x1A120F],'Head',crease=40)
GR={'.R':V(-.695,1.408,.032),'.L':V(.695,1.408,.032)}
WRIST={'.R':V(-.5678376,1.4333395,.0383166),'.L':V(.5678376,1.4333395,.0383166)}      # запястья того скелета, на котором заданы хваты
def hand(sd): return GR[sd],V(0,0,1),V(-1 if sd=='.R' else 1,0,0),'Wrist'+sd      # точка хвата, вдоль клинка, наружу от кисти
def dualblade(rig,sd,L=.78,core=0xFFE9B0,hot=0xFF7A22,guard=0xFFC24A,grip=0x3A2320):
    g,z,x,b=hand(sd);p=lambda a,s=0,y=0:g+z*a+x*s+V(0,y,0);o=[]
    o.append(rod(rig,[p(-.12),p(-.1),p(.09)],[.012,.017,.016],grip,b,6));o.append(rod(rig,[p(-.155),p(-.135),p(-.115)],[.008,.026,.008],guard,b,6))
    o.append(loft(rig,[np.array([p(.085,s*q,y*q) for s,y in((.09,.0),(.0,.03),(-.07,0),(0,-.03))]) for q in(.6,1)]+[np.array([p(.115,s,y) for s,y in((.115,.0),(.0,.018),(-.085,0),(0,-.018))])],guard,b))
    o.append(blade(rig,p(.11),z,x,L,.046,.014,hot,core,b,em=1,tip=.3,curve=.1));return o
def loftbox(rig,c,hx,hy,hz,col,b,em=0,bev=.8,ax=None):
    """ящик со скосами; оси: ax=(X,Y,Z)"""
    X,Y,Z=ax if ax else (V(1,0,0),V(0,1,0),V(0,0,1));o=[]
    for t,k in((-1,bev),(-.72,1),(.72,1),(1,bev)): o.append(np.array([c+X*hx*t+Y*hy*k*a+Z*hz*k*d for a,d in((1,bev),(1,-bev),(bev,-1),(-bev,-1),(-1,-bev),(-1,bev),(-bev,1),(bev,1))]))
    return loft(rig,o,col,b,em=em,crease=20)
def hammer(rig):
    """молот Грома: стальные бойки, золотая обойма, ледяные щели"""
    import smithy as FG;P,z,x,b=FG.frame(rig,'.R',hand);return FG.haft(rig,P,b,-.42,.72,.0245,[0x3E2718,0x6B4327,0x8A5C38],bands=((.60,.016),),metal=0xC9973A,wrap=(-.10,.14,0x3B2A22,0x5E463A))+FG.maul(rig,P,b,.78,.262,.132,0x7E8796,0xD8A63E,vents=2,glow=0x7FDCFF)+[FG.along(rod(rig,[P(.90),P(.935),P(1.0)],[.050,.040,.002],0xD8A63E,b,8,crease=80),P(.9),P(1.),[0xB98A2E,0xFFD87A])]
def strung(rig,sd='.L',far=8.):
    """добавляет кости лука ('.L') или арбалета ('.R'): LimbU и LimbD гнут плечи, Nock водит середину тетивы. Он висит в far метрах сбоку:
    игра передаёт только повороты, а малый поворот на длинном рычаге и есть сдвиг по прямой. Гнёт их Bowstring.cs"""
    g,z,x,b=grasp(rig,sd);y=V(0,1,0);at=dict(LimbU=g+z*.10,LimbD=g-z*.10,Nock=g-x*.10+y*far) if sd=='.L' else dict(LimbU=g+x*.485+y*.10+z*.09,LimbD=g+x*.485-y*.10+z*.09,Nock=g+x*.10+z*(.125+far))
    names=rig.names+list(at);r=Rig(names,dict({k:(rig.names[rig.par[i]] if rig.par[i]>=0 else None) for i,k in enumerate(rig.names)},**{k:b for k in at}),dict({k:rig.pos[i] for i,k in enumerate(rig.names)},**at),dict({k:rig.rot[i] for i,k in enumerate(rig.names)},**{k:I for k in at}))
    for k,v in vars(rig).items(): r.__dict__.setdefault(k,v)
    r.bare=rig;return r
def held(rig,sides):
    """добавляет кости Hold.R и Hold.L, совпадающие с запястьем: на них висит то, что бросают. Игра убирает такую вещь из руки, пока та летит, см. Thrown.cs"""
    at={'Hold'+s:rig.i('Wrist'+s) for s in sides};names=rig.names+list(at)
    r=Rig(names,dict({k:(rig.names[rig.par[i]] if rig.par[i]>=0 else None) for i,k in enumerate(rig.names)},**{k:rig.names[i] for k,i in at.items()}),dict({k:rig.pos[i] for i,k in enumerate(rig.names)},**{k:rig.pos[i] for k,i in at.items()}),dict({k:rig.rot[i] for i,k in enumerate(rig.names)},**{k:rig.rot[i] for k,i in at.items()}))
    for k,v in vars(rig).items(): r.__dict__.setdefault(k,v)
    return r
def grasp(rig,sd):
    """то же, что hand(), но на скелете с другими пропорциями: кисть там в другом месте"""
    g,z,x,b=hand(sd);return g+rig.pos[rig.i(b)]-WRIST[sd],z,x,b
def bent(rig,m,pick):
    """переписывает кости вершин: pick(точка) даёт имя кости"""
    m.w[:]=0
    for i,v in enumerate(m.v): m.w[i,rig.i(pick(v))]=1
    return m
def bow(rig,wood=0x7A4A28,tip=0xE07A2F):
    import smithy as FG;g,z,x,b=grasp(rig,'.L');P=lambda a,s=0,y=0:g+z*a+x*s+V(0,y,0);o=FG.limbs(rig,P,b,[(-.62,-.13),(-.58,-.06),(-.46,.03),(-.28,.085),(-.12,.05),(0,.01),(.12,.05),(.28,.085),(.46,.03),(.58,-.06),(.62,-.13)],[.006,.012,.016,.021,.022,.02,.022,.021,.016,.012,.006],wood,tip)
    s='Nock' in rig.names;o.append(rod(rig,[P(a,-.1) for a in((-.6,0,.6) if s else (-.6,.6))],[.0045]*(2+s),0xF3EAD8,b,3))
    if s:
        for m in o: bent(rig,m,lambda v:(lambda a:'LimbU' if a>.11 else 'LimbD' if a<-.11 else 'Nock' if m is o[-1] else b)((v-g)@z))
    return o
def arrow_in(rig,a,d,col,b,L=.62): 
    a=np.array(a,float);d=np.array(d,float);d/=np.linalg.norm(d);s=np.cross(d,[0,0,1.]);o=[rod(rig,[a,a+d*L],[.007,.007],0x9A6B42,b,4)]
    for k in(s,np.cross(d,s)): e=a+d*L;o.append(M(np.array([e-d*.13,e-d*.1+k*.03,e+k*.03,e,e-d*.1-k*.03,e-k*.03]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2],[0,5,4],[0,3,5],[0,4,5],[0,5,3]],np.tile(hexc(col),(8,1)),wrow(rig,6,b),None,5))
    return o
def quiver(rig,b='Chest',col=0x7A4A28,feather=0xE4572E,at=(.02,1.2,-.17),tilt=-28):
    q=R.from_euler('z',tilt,degrees=True);d=q.apply([0,1,0]);a=V(*at)-d*.2;o=[rod(rig,[a,a+d*.02,a+d*.36,a+d*.4],[.045,.055,.066,.07],[col,col,0xD8A63E],b,8)]
    for i,(x,y) in enumerate(((.03,0),(-.03,.01),(0,.03),(0,-.03))): o+=arrow_in(rig,a+V(x,0,y)+d*.05,d+V(x,0,y)*.6,feather if i%2 else 0xF3EAD8,b,.5)
    return o
def crossbow(rig):
    """арбалет: вперёд вдоль предплечья, вверх к большому пальцу. Тетиву и плечи гнёт игра, болт она же кладёт отдельной вещью"""
    import smithy as FG;g,z,x,b=hand('.R');P=lambda a,h=0,w=0:g+x*a+z*h+V(0,w,0);n='Nock' in rig.names;o,arc,cord=FG.crossbow(rig,P,b,bolt=not n);side=lambda v:v[1]-g[1]
    if n: bent(rig,arc,lambda v:'LimbU' if side(v)>.11 else 'LimbD' if side(v)<-.11 else b);bent(rig,cord,lambda v:'LimbU' if side(v)>.11 else 'LimbD' if side(v)<-.11 else 'Nock')
    return o+[arc,cord]
def crystal(rig,c,d,L,r,col,b,n=6,em=1,mid=.35): d=np.array(d,float);d/=np.linalg.norm(d);c=np.array(c,float);return rod(rig,[c,c+d*L*mid,c+d*L],[r*.35,r,.001],col,b,n,em=em,crease=5)
def staff(rig,wood=0x6B4A33,gem=0x7BF29A,kind='wood'):
    g,z,x,b=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t;o=[]
    if kind=='wood':
        o.append(rod(rig,[p(-.72),p(-.5,.012),p(-.2,-.01),p(.1,.008),p(.4,-.012),p(.62,.01)],[.013,.018,.02,.021,.022,.028],wood,b,9,crease=70))
        for k in range(3): a=k*2.094;c=np.cos(a);s=np.sin(a);o.append(rod(rig,[p(.58),p(.68,.07*c,.07*s),p(.8,.1*c,.1*s),p(.92,.055*c,.055*s),p(.97,.02*c,.02*s)],[.022,.021,.017,.012,.003],wood,b,7,crease=70))
        o.append(crystal(rig,p(.68),z,.22,.055,gem,b));o.append(rod(rig,[p(.52),p(.55),p(.58)],[.026,.036,.026],0xD8A63E,b,7))
        for k in range(3): a=k*2.094+1;c=np.cos(a);s=np.sin(a);import tailor as TL;o.append(TL.leaflet(rig,p(.47,.026*c,.026*s),z*.28+x*c+y*s,z-(x*c+y*s)*.3,.150,.038,(0x3E8A3E,0x86D66E),b,bend=.30))
    else:
        o.append(rod(rig,[p(-.75),p(-.6),p(.6)],[.004,.018,.02],[0xBDF1FF,0xDDEBF5],b,9,crease=70));
        for a in(-.3,-.02,.3): o.append(rod(rig,[p(a-.02),p(a),p(a+.02)],[.02,.03,.02],0x5AB7DA,b,6))
        o.append(rod(rig,[p(.56),p(.6),p(.64)],[.022,.05,.03],0x5AB7DA,b,6));o.append(crystal(rig,p(.62),z,.36,.062,gem,b))
        for k in range(4): a=k*np.pi/2+.4;c=np.cos(a);s=np.sin(a);o.append(crystal(rig,p(.62,.035*c,.035*s),z+(x*c+y*s)*.75,.2,.03,gem,b,5))
    return o
def feat(rig,col,bone,ps,cell=.012,tris=300,em=None,**o): return sculpt(rig,ps,cell,tris,**o)
def belt(rig,y,r,col,buckle,b='Hips',dz=.78,zc=.0,h=.035,n=14): 
    o=[loft(rig,[np.c_[np.cos(a)*(r+e),np.full(n,yy),np.sin(a)*(r+e)*dz+zc] for a in [np.arange(n)*2*np.pi/n] for yy,e in((y-h,-.004),(y-h*.8,.01),(y+h*.8,.01),(y+h,-.004))],col,b,cap=False)];o.append(loftbox(rig,V(0,y,(r+.012)*dz+zc),.036,.036,.012,buckle,b));return o
HEADC=V(0,1.69,.0)
def split_beard(m,keep='hair'):
    """у источника борода и волосы — одна деталь: борода ниже носа и спереди"""
    c=m.v[m.f].mean(1);b=(c[:,1]<1.70)&(c[:,2]>.028)|(c[:,1]<1.6);k=~b if keep=='hair' else b;m.f=m.f[k];m.fc=m.fc[k];m.em=m.em[k];m.cr=m.cr[k];return m
def prune(m):
    u,i=np.unique(m.f,return_inverse=True);m.f=i.reshape(-1,3);m.v=m.v[u];m.w=m.w[u];return m
