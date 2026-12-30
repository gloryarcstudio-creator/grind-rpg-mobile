"""Кузница: снаряжение для игры отливается из тех же формул, по которым сняты значки (armory.py), поэтому вещь на герое та же, что в лавке.
cast() режет объём на треугольники, оставляет их там, где есть форма и рисунок, а свет, цвет и тень берёт из самих формул: ребро острое, купол круглый.
WEAPONS, HELMETS, SHIELDS: имя -> функция(H, сторона) в осях героя. Подгонка под руку, голову и предплечье здесь же."""
import ctypes,numpy as np
from skimage import measure
import kiln as K,armory as AR
from kiln import *
from sculpt import M,wrow
from lean import SIMPLIFY,U,Fl,Z
from polish import METAL,GLOSS
F=np.float32
def grid(scene,lo,hi,cell):
    """расстояния всех частей на мелкой сетке: вдали от поверхности хватает редкой"""
    n=np.ceil((np.array(hi)-lo)/cell).astype(int)//4*4+5;ax=[(lo[i]+np.arange(n[i])*cell).astype(F) for i in range(3)];c=[a[::4] for a in ax];G=np.meshgrid(*c,indexing='ij');q=scene(tuple(g.ravel() for g in G));names=[a[1] for a in q]
    D=[a[0].reshape(G[0].shape) for a in q];W=[]
    from scipy.ndimage import zoom,minimum_filter
    near=np.zeros(G[0].shape,bool)
    for d in D: near|=abs(d)<cell*9
    near=minimum_filter(~near,3)==0;I=np.arange(n[0])//4,np.arange(n[1])//4,np.arange(n[2])//4;I=[np.minimum((np.arange(m)+2)//4,k-1) for m,k in zip(n,near.shape)];mask=near[np.ix_(*I)]
    w=np.argwhere(mask);P=tuple(ax[i][w[:,i]] for i in range(3));out=[d[np.ix_(*I)].astype(F).copy() for d in D]
    for a in range(0,len(w),600000):
        r=scene(tuple(p[a:a+600000] for p in P));k=w[a:a+600000]
        for o,x in zip(out,r): o[k[:,0],k[:,1],k[:,2]]=x[0]
    return out,names,np.array(lo,float)
def thin(V,T,A,wt,goal,err=1e9,lock=None):
    """упростить всю вещь разом: каждый треугольник уходит туда, где он нужнее"""
    T=T.astype(np.uint32).ravel();V=np.ascontiguousarray(V,np.float32);A=np.ascontiguousarray(A,np.float32);wt=np.asarray(wt,np.float32);o=np.zeros(T.size,np.uint32);e=ctypes.c_float(0)
    n=SIMPLIFY(o.ctypes.data_as(U),T.ctypes.data_as(U),Z(T.size),V.ctypes.data_as(Fl),Z(len(V)),Z(12),A.ctypes.data_as(Fl),Z(4*A.shape[1]),wt.ctypes.data_as(Fl),Z(A.shape[1]),None,Z(goal*3),ctypes.c_float(err),4,ctypes.byref(e));thin.err=e.value;return o[:n].reshape(-1,3).astype(int)
def fins(X,R,dist,cell):
    """схлопнутая щель оставляет плавник: два листка спина к спине торчат из ровного места чёрной чёрточкой. dist(q, треугольники) — расстояние до своей части"""
    k=np.unique(np.round(X/2e-5).astype(np.int64)//2,axis=0,return_inverse=True)[1].reshape(-1)
    for _ in range(4):
        P=X[R];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);n/=np.maximum(np.linalg.norm(n,axis=1),1e-12)[:,None];c=P.mean(1);h=cell*.5;lost=np.nonzero((dist(c+n*h,R)-dist(c-n*h,R))/(2*h)<.30)[0]
        if not len(lost): break
        q=k[R[lost]];E=np.sort(np.vstack([q[:,[0,1]],q[:,[1,2]],q[:,[2,0]]]),1);t=np.tile(np.arange(len(lost)),3);o=np.lexsort((E[:,1],E[:,0]));E=E[o];t=t[o];bad=np.zeros(len(lost),bool)
        for j in(1,2,3): s=np.nonzero((E[j:]==E[:-j]).all(1))[0];a,b=t[s],t[s+j];f=(n[lost[a]]*n[lost[b]]).sum(1)<-.94;bad[a[f]]=True;bad[b[f]]=True
        if not bad.any(): break
        R=np.delete(R,lost[bad],0)
    return R
LIGHT=np.array([-.35,.80,.50]);LIGHT/=np.linalg.norm(LIGHT)
def paint(m,p,n,up,worn):
    """цвет, свечение и пометка материала в точках p с нормалями n"""
    q=tuple(p[:,i] for i in range(3));c=K.tint(m.color,q).astype(float).copy();e=np.zeros(len(p));mark=0.
    if m.ice is not None:
        a,b,l=m.ice;inn=fbm(q[0]*3.5,q[1]*3.5,q[2]*3.5);t=np.clip(.44+.30*(n@LIGHT)+.26*(n@up)+m.haze*(inn-.5)+m.spark*np.sin(n@np.array([15.1,9.7,12.3])),0,1);c=mix(a,b,sm(.0,.5,t)[:,None]);c=mix(c,l,sm(.5,1.05,t)[:,None]);e[:]=.34
    elif m.metal: mark=METAL
    elif m.shine>=.35: mark=GLOSS
    if m.rise is not None and m.ice is None:
        h=m.rise(q);s=h.std()
        if s>1e-6: c*=(1+(.05 if m.metal else .12)*np.clip((h-h.mean())/s,-1.6,1.6))[:,None]
    if m.ice is None: k=np.clip(worn*m.edge*(.9 if m.metal else .5),0,1)[:,None];c=c*(1-k)+np.clip(c*1.25+.16,0,1)*k       # стёртая кромка светлее
    e=np.maximum(e,getattr(m,'lit',0.))
    if m.glow is not None: g=K.tint(m.glow,q);c=c+g;e=np.maximum(e,np.clip(g.max(1)*1.25,0,1)*(not getattr(m,'warm',False)))      # warm: отсвет только в цвете. Свечение, что плавно сходит к нулю, по дороге проходит метки железа и глянца и чертит полоски
    e[e<.05]=0;return np.clip(c,0,1),np.where(e>0,e,mark)
def cast(H,bone,scene,mats,place,lo,hi,tris=4000,cell=.014,colour=.10,relief=(),bury=.018,skip=(),up=(0,1,0),ao=1.,bend=.006,shell=(),even=.965,tone=.16,only=()):
    """scene(p) -> [(расстояние, материал)] в осях чертежа; place = (матрица, сдвиг) в оси героя; relief — материалы, рельеф которых лепится настоящей формой"""
    up=np.array(up,float);A,t=place;A=np.array(A,float);raw=scene
    def scene(p): return [(d-mats[n].rise(p) if n in relief else d,n) for d,n in raw(p) if n not in skip]
    D,names,o=grid(scene,np.array(lo,float)+cell*np.array([.137,.291,.419]),np.array(hi,float),cell);V=[];T=[];C=[];W=[];k=0      # сдвиг, чтобы ровная плоскость не легла точно на узлы
    for w,(d,nm) in enumerate(zip(D,names)):
        if d.min()>=0 or d.max()<=0 or only and nm not in only: continue      # only — отлить лишь эти материалы, остальные рядом только затеняют
        v,f,_,_=measure.marching_cubes(d,0);v=v*cell+o;f=f[:,[0,2,1]] if np.einsum('ij,ij->',np.cross(v[f[:,0]],v[f[:,1]]),v[f[:,2]])<0 else f
        g=np.unique(np.round(v/(cell*.08)).astype(np.int64),axis=0,return_index=True,return_inverse=True);v=v[g[1]];f=g[2].reshape(-1)[f];f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
        V.append(v);T.append(f+k);W.append(np.full(len(f),w));C.append(K.tint(mats[nm].color,tuple(v.T.astype(F))).astype(float)+(K.tint(mats[nm].glow,tuple(v.T.astype(F))) if mats[nm].glow is not None else 0));k+=len(v)
    V=np.vstack(V);T=np.vstack(T);part=np.concatenate(W);own=np.zeros(len(V),int);own[T[:,0]]=part;own[T[:,1]]=part;own[T[:,2]]=part;I=np.arange(len(V));at=lambda q,w:np.stack([x[0] for x in scene(tuple(q.T.astype(F)))])[w,np.arange(len(q))]
    q=np.stack([a[0] for a in scene(tuple(V.T.astype(F)))]);q[own,I]=9;T=T[~(q.min(0)<-bury)[T].all(1)]       # что целиком внутри соседней части, никто не увидит
    Ainv=np.linalg.inv(A);X=V@A.T+t;big=np.ptp(X,0).max();n0=np.stack([at(V+np.eye(3)[i]*cell,own)-at(V-np.eye(3)[i]*cell,own) for i in range(3)],1);n0/=np.maximum(np.linalg.norm(n0,axis=1),1e-9)[:,None]
    if shell: d=V[T].mean(1);k=(n0[T].mean(1)[:,[0,2]]*d[:,[0,2]]).sum(1)<0;T=T[~(np.isin(own[T[:,0]],[i for i,n in enumerate(names) if n in shell])&k)]      # изнанка, которую закрывает голова
    R=thin(X+own[:,None]*2.3e-5,T,np.c_[np.vstack(C),n0]*big,(colour,)*3+(bend,)*3,tris);R=fins(X,R,lambda q,r:at((q-t)@Ainv.T,own[r[:,0]]),cell);part=own[R[:,0]];P=V[R];cast.log=(round(thin.err*1000,2),' '.join(f'{names[w]}:{(part==w).sum()}' for w in np.unique(part)))                 # ошибка цвета и сгиба считается в долях размера вещи; части чуть разведены, иначе совпавшие точки двух частей не упрощаются
    a=np.cross(X[R[:,1]]-X[R[:,0]],X[R[:,2]]-X[R[:,0]]);good=np.linalg.norm(a,axis=1)>1e-10;R,part,P=R[good],part[good],P[good]
    # углы: точку чуть сдвигаем внутрь своей грани, и формула сама говорит, куда смотрит поверхность по эту сторону ребра
    mid=P.mean(1,keepdims=True);Q=P+(mid-P)*np.minimum(.30,cell*1.1/np.maximum(np.linalg.norm(mid-P,axis=2,keepdims=True),1e-6));Q=Q.reshape(-1,3);w3=np.repeat(part,3);e=cell*.55
    def own_d(p,): r=np.stack([x[0] for x in scene(tuple(p.T.astype(F)))]);return r[w3,np.arange(len(p))]
    def all_d(p): return np.min(np.stack([x[0] for x in scene(tuple(p.T.astype(F)))]),0)
    N=np.stack([own_d(Q+np.eye(3)[i]*e)-own_d(Q-np.eye(3)[i]*e) for i in range(3)],1);N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fn/=np.maximum(np.linalg.norm(fn,axis=1),1e-12)[:,None];g=np.repeat(fn,3,0);bad=(N*g).sum(1)<.35;N[bad]=g[bad]
    he=.05;worn=sm(.15,.85,np.clip(1+all_d(Q-N*he)/he,0,1));col=np.zeros((len(Q),3));em=np.zeros(len(Q))
    for w in np.unique(part): i=w3==w;col[i],em[i]=paint(mats[names[w]],Q[i].astype(F),N[i],up,worn[i])
    s_=np.ones(len(Q))
    for s,k in((.03,.8),(.08,.6),(.16,.35),(.30,.18)): s_-=k*np.clip(s-all_d(Q+N*s),0,s)/s*.42*ao
    s_=np.clip(s_,.22,1);glow=np.where(em>.04,em,0);col*=np.maximum(s_,glow)[:,None]
    # углы одной точки, что смотрят почти в одну сторону, получают общий свет и цвет: купол гладкий, вершин втрое меньше
    r3=R.reshape(-1);by=np.argsort(r3,kind='stable');cut_=np.r_[0,np.nonzero(np.diff(r3[by]))[0]+1,len(by)]
    for a_,b_ in zip(cut_[:-1],cut_[1:]):
        L=list(by[a_:b_])
        while L:
            j=np.array(L);k0=(N[j]@N[j[0]]>even)&(np.abs(col[j]-col[j[0]]).max(1)<tone)&(np.abs(em[j]-em[j[0]])<.2);h=j[k0];q=N[h].sum(0);N[h]=q/np.linalg.norm(q);col[h]=col[h].mean(0);em[h]=em[h].mean() if em[h].max()>.05 else em[h].max();L=list(j[~k0])
    Ai=np.linalg.inv(A);N=N@Ai;N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    i,f=np.unique(R,return_inverse=True);f=f.reshape(-1,3);v=X[i];c3=col.reshape(-1,3,3);n3=N.reshape(-1,3,3);e3=em.reshape(-1,3)
    if np.linalg.det(A)<0: f=f[:,::-1];c3=c3[:,::-1];n3=n3[:,::-1];e3=e3[:,::-1]
    m=M(v,f,c3.mean(1),wrow(H,len(v),bone),e3,60,n3,c3);m.calm=0.;m.cast=True;return m
def draft(n,**k):
    """чертёж значка: формула и материалы"""
    m={};f=AR.ITEMS[n][0](m,**k);return f,m
def trim(f,w,lim=9.,low=None):
    """рукоять тоньше: w(y) — во сколько раз сжать поперёк; low=(y0,k) — ниже y0 она ещё и короче в 1/k раз, чтобы навершие не торчало сквозь щит"""
    def s(p):
        x,y,z=p;k=np.where(abs(x)<lim,w(y),1).astype(F);q=1.
        if low: q=low[1];y=np.where((y<low[0])&(abs(x)<lim),low[0]+(y-low[0])/q,y).astype(F)
        return [(d*k*q,n) for d,n in f((x/k,y,z/k))]
    return s
# ================================================================ оружие. a вдоль лезвия, s к кромке, y из плоскости; у рукояти a около нуля
def blade_place(H,sd,k,a0):
    from make_heroes import hand
    g,z,x,b=hand(sd);A=np.stack([x*k[0],z*k[1],np.array([0,1.,0])*k[2]],1);return (A,g+z*a0),b
def weapon(name,k,a0,lo,hi,tris,grip=None,more=None,skip=(),cell=.012,colour=.02,args={},lim=9.,low=None,**kw):
    def make(H,sd='.R'):
        f,m=draft(name,**args);g=trim(f,grip,lim,low) if grip else f;h=g;g=lambda p:h((p[0],p[1],abs(p[2])))          # камни и череп видны с обеих сторон
        if more: g=more(g,m)
        pl,b=blade_place(H,sd,k,a0);return cast(H,b,g,m,pl,lo,hi,tris,cell,colour,skip=skip,up=(0,1,0),**kw)
    return make
hold=lambda y0,y1,w:lambda y:w+(1-w)*sm(y0,y1,y)
def ember(f,m):
    """искра в доле меча: тлеет"""
    m['spark']=Mat(0xFFA030,glow=rgb(0xFF8A20)*.8)
    def s(p): x,y,z=p;v=np.clip((.84-y)/.5,0,1);return f(p)+[(np.maximum(np.maximum(abs(x)-.022*v,abs(z)-.082),abs(y-.17)-.60),'spark')]
    return s
def fire(f,m):
    """языки пламени на обухе клыка"""
    m['fire']=Mat(lambda p:mix(rgb(0xFF6A14),rgb(0xFFE070),sm(-.18,-.62,p[0])[:,None]));m['fire'].lit=.9
    L=[(-.18,-.22,.30,.075),(-.19,.06,.36,.085),(-.20,.34,.38,.085),(-.19,.62,.34,.075),(-.12,.90,.26,.06)]
    def s(p):
        x,y,z=p;o=[]
        for a,b,l,r in L:
            u=((x-a)*-.80+(y-b)*.60);v=((x-a)*.60+(y-b)*.80);o.append(wisp((v,u,z),[0,l*.3,l*.65,l*1.25],[0,-.015,.03,.10],[r*.8,r,r*.62,.0],1.))
        wing=[(d,n) for d,n in f((x,y,z))];return wing+[(np.minimum.reduce(o),'fire')]
    return s
WEAPONS=dict(
 sword=weapon('sword',(.31,.425,.36),.325,(-.75,-1.4,-.25),(.75,1.3,.25),2600,hold(-.72,-.56,.74),ember,low=(-.86,.74)),
 cleaver=weapon('cleaver',(.42,.425,.42),.325,(-.65,-1.45,-.3),(.7,1.32,.3),3400,hold(-.76,-.62,.62),low=(-.86,.80)),
 icicle=weapon('icicle',(.38,.43,.42),.33,(-.8,-1.5,-.3),(.8,1.4,.35),2600,hold(-.76,-.62,.66),low=(-.86,.68)),
 sun=weapon('sun',(.50,.43,.42),.33,(-.6,-1.5,-.3),(.6,1.4,.3),3800,hold(-.84,-.70,.55),low=(-.90,.64)),
 fang=weapon('fang',(.36,.43,.40),.33,(-1.05,-1.5,-.3),(1.05,1.42,.3),4200,hold(-.80,-.64,.66),fire,low=(-.86,.66)),
 sickle=weapon('sickle',(.55,.445,.50),.27,(-.3,-1.45,-.35),(1.55,1.55,.4),4600,hold(-.10,.22,.52),lim=.32,low=(-.72,.58),args=dict(C=[(-.10,.50),(.12,.84),(.52,1.0),(.92,.80),(1.08,.34),(1.0,-.14),(.74,-.46)],W=(.10,.18,.21,.21,.18,.13,0),I=[(.06,.58),(.28,.72),(.54,.76),(.76,.62),(.88,.28),(.84,-.10),(.72,-.40)],T=(((.02,.98),(-.12,1.24)),((.42,1.18),(.40,1.46)),((.88,1.04),(1.04,1.28)),((1.24,.56),(1.48,.66)),((1.22,.10),(1.46,.12))))))
# ================================================================ щиты. Чертёж: вверх к локтю, z наружу; изнанка из досок, подушки и двух ремней
def back(out,zb,cols,pad,strap,nail,k,m,dirs=1.):
    """изнанка: out(x,y) — расстояние до края, zb — где она начинается, k — размер щита, чтобы подушка всегда была по руке"""
    a,b=cols;PL=np.arange(-6,7)*.23+.115;C=np.random.default_rng(3).uniform(.82,1.12,14).astype(F);g=grain(a,b,1,6.);u=.30/k
    m.update(plank=Mat(lambda p:g(p)*C[np.searchsorted(PL,p[0])][:,None],shine=.2,rise=lambda p:.05*sm(0,.03,np.min(np.abs(p[0][:,None]-PL.astype(F)),1))),pad=Mat(cloudy(*pad,3),shine=.2,rise=lambda p:.02*np.abs(np.sin(p[0]*11/u)*np.sin(p[1]*11/u))),strap=Mat(strap,shine=.45),nail=nail)
    def s(p):
        x,y,z=p;X,Y,Z_=x/u,y/u,(z-zb)/u;gap=np.min(np.abs(x[:,None]-PL.astype(F)),1);o=[(np.maximum(plate(out(x,y),z-zb-.01,.05,.015),.012-gap-.02*sm(-.02,.0,z-zb-.0)*0),'plank')]
        o=[(plate(out(x,y),z-zb-.01+.012*sm(.03,.0,gap),.05,.015),'plank')]
        q=(X,Y,Z_);o.append(((egg(q,(0,.03,-.045),(.43,.34,.085))-.012*np.abs(np.sin(X*11)*np.sin(Y*11)))*u*.8,'pad'))
        for s_ in(-1,1):
            c=s_*.24;r=np.hypot(X/1.15,Z_+.02)-.185;o.append((np.maximum(np.maximum(abs(r)-.016,abs(Y-c)-.055),Z_+.02)*u*.9,'strap'));o.append((np.minimum(egg((abs(X),Y,Z_),(.215,c,-.05),(.05,.05,.075)),9)*u,'nail'))
        return o
    return s
def shield(name,k,zb,lo,hi,tris,out,cols,pad,strap,nail=GOLD,skip=(),cell=.014,colour=.02,shut=None,more=None,**kw):
    def make(H,sd='.L'):
        import gear as G
        f,m=draft(name);f=more(f,m) if more else f;b=back(out,zb,cols,pad,strap,nail,k,m);A=np.stack([-G.SX,G.SY,G.SN],1)*k;t=G.SC+G.SN*(-.012-(zb-.04)*k)
        def s(p): return [(np.maximum(d,zb-.01-p[2]) if shut is None or n in shut else d,n) for d,n in f(p)]+b(p)
        return cast(H,G.SB,s,m,(A,t),lo,hi,tris,cell,colour,skip=skip,up=(0,1,0),**kw)
    return make
def planks(f,m):
    """щели между досками настоящие, волокна мельче"""
    a=m['wood'].rise;w=woody(1,7.);m['wood'].edge=.12;m['wood'].rise=lambda p:a(p)-w(p)*.6-.055;return f
disc=lambda r:lambda x,y:np.hypot(x,y)-r
def poly(P,inset=0.):
    B=Shape(P);return lambda x,y:B(x,y)+inset
_t=np.linspace(0,np.pi,24)
SLAB=poly([(-.72,.70),(-.36,.86),(0,.94),(.36,.86),(.72,.70),(.76,.22),(.62,-.34),(.34,-.76),(0,-1.04),(-.34,-.76),(-.62,-.34),(-.76,.22)],.10)
SCALES=poly(smooth([(-.66,.66),(-.33,.74),(0,.90),(.33,.74),(.66,.66),(.68,.20),(.55,-.30),(.30,-.68),(0,-.98),(-.30,-.68),(-.55,-.30),(-.68,.20)],4),.06)
TOMB=poly([(.64,-1.0),(.70,.36),(.56,.36)]+[(.56*np.cos(t),.44+.54*np.sin(t)) for t in _t]+[(-.56,.36),(-.70,.36),(-.64,-1.0)],.09)
SHIELDS=dict(
 boards=shield('boards',.300,-.03,(-1.05,-1.05,-.45),(1.05,1.05,.45),4200,disc(.84),(0x9A6A3E,0x5C3820),(0xA8503A,0x6E2C22),0x5C3826,shut=(),relief=('wood',),colour=.03,more=planks),
 slab=shield('slab',.352,-.10,(-.95,-1.15,-.5),(.95,1.05,.35),4600,SLAB,(0x8A5A38,0x523420),(0x8C5038,0x5A2E20),0x5C3826,DARK,shut=()),
 shell=shield('shell',.318,-.06,(-1.15,-1.15,-.5),(1.15,1.15,.95),4400,disc(.80),(0x5C9CC4,0x2C5C88),(0x86B8D8,0x4E86B0),0x24405C,STEEL,shut=()),
 mirror=shield('mirror',.350,-.02,(-1.2,-1.2,-.45),(1.2,1.2,.35),4200,disc(.62),(0xA8743A,0x6A4220),(0x26A8A0,0x147068),0x7A2230,shut=()),
 scales=shield('scales',.348,-.05,(-1.15,-1.4,-.45),(1.15,1.25,.5),7000,SCALES,(0x6E2A2A,0x3C1418),(0xA83A2A,0x6A1C18),0x2A1014,relief=('red',),shut=()),
 tomb=shield('tomb',.366,-.11,(-.95,-1.2,-.5),(.95,1.1,.5),5200,TOMB,(0x5C4A42,0x342824),(0x5A4090,0x34205C),0x2C2636,BONE,shut=()))
# ================================================================ шлемы. Чертёж стоит вокруг уже увеличенной головы: середина лица на высоте 1.745
low_=lambda *a:np.minimum.reduce(a)
FACE=((0,1.735,.185),(.128,.150,.150))
def helmet(name,k,y0,z0,lo,hi,tris,more=None,skip=('void',),open_=(),face=FACE,cell=.014,colour=.02,f0=None,**kw):
    def make(H,sd=''):
        f,m=f0 if f0 else draft(name);g=more(f,m) if more else f
        def s(p):
            w=(p[0]*k,p[1]*k+y0,p[2]*k+z0);h=egg(w,*face)/k;return [(np.maximum(d,-h) if n in open_ else d,n) for d,n in g(p)]
        return cast(H,'Head',s,m,(np.eye(3)*k,np.array([0,y0,z0])),lo,hi,tris,cell,colour,skip=skip,up=(0,1,0),**kw)
    return make
def drape(p,R,y1,y0,flare=.1,fold=.03,nf=8,front=.1,lean=0.,hem=.0,nh=14,th=.03,top=None,zk=1.10,zc=-.02):
    """ткань вокруг затылка: от высоты y1 вниз до y0, книзу шире и складками; front — где кончается спереди"""
    x,y,z=p;a=np.arctan2(x,-(z-zc)/zk);u=np.clip((y1-y)/(y1-y0),0,1);r=R+flare*u**1.3+fold*u*np.cos(a*nf);q=np.hypot(x,(z-zc)/zk);d=np.abs(q-r)-th
    d=np.maximum(np.maximum(d,y-y1),y0+hem*np.abs(np.sin(a*nh/2))-y);return np.maximum(d,z-front-lean*(y-y1))*.75
def crest(f,m):
    """гребень из перьев: веер изогнутых прядей от макушки к затылку"""
    m['red']=Mat(lambda p:mix(rgb(0xFF4A34),rgb(0x9A1424),sm(.30,.78,fbm(p[0]*5,p[1]*3.2,p[2]*3.2,2))[:,None]),shine=.25)
    def s(p):
        x,y,z=p;o=[(np.maximum(d,z-.06-.25*(y+.1)) if n=='lam' else d+.022 if n=='bone' else d,n) for d,n in f(p) if n!='red'];L=[]
        for i,(a,l) in enumerate(((.35,.62),(-.05,.74),(-.45,.80),(-.85,.82),(-1.25,.80),(-1.65,.72),(-2.0,.58))):
            c,k=np.cos(a),np.sin(a);b=(.0,.90,-.02);e=.05*(-1)**i;P=[b,(e*.6,b[1]+c*l*.35,b[2]+k*l*.35),(e,b[1]+c*l*.72-.02,b[2]+k*l*.72-.05),(e*.8,b[1]+c*l-.13,b[2]+k*l-.13)]
            L.append(horn((x*1.55,y,z),[(q[0]*1.55,q[1],q[2]) for q in P],[.05,.115,.105,.006],7)*.7)
        return o+[(low_(*L),'red')]
    return s
def nemes(f,m):
    # полосы ровные: сверху купол одного цвета, на платке широкие ленты, край каждой чуть утоплен
    T1,T2,T3=rgb(0x13807E),rgb(0xDCC48E),rgb(0x0C5E62);wave=lambda p:(p[1]+.030*np.cos(np.arctan2(p[0],-p[2])*2))/.165;edge=lambda p:np.abs((wave(p)%1.)-.5)*2
    m['cloth']=Mat(lambda p:np.where((p[1]>-.17)[:,None],mix(T1,T3,sm(.2,.62,p[1])[:,None]*.35),mix(T1,T2,(np.floor(wave(p))%2)[:,None]))*(1-.30*sm(.86,1.,edge(p))*(p[1]<=-.17))[:,None],shine=.15,rise=lambda p:-.012*sm(.80,1.,edge(p))*(p[1]<=-.17))
    def s(p):
        o=[(d,n) for d,n in f(p)];d=drape(p,.625,-.20,-1.22,.16,.022,11,.02,.10,.07,22,.028);o.append((d,'cloth'))
        a=np.arctan2(p[0],-p[2]);hem=np.maximum(drape(p,.632,-.20,-1.24,.16,.022,11,.02,.10,.07,22,.034),p[1]+1.05);o.append((hem,'gold'));o.append((crystal(p,(0,-.22,-.60),(0,-.22,-.84),.13,6,.6),'sun'));return o
    return s
def nape(f,m):
    def s(p):
        o=[];x,y,z=p;q=(abs(x),y,z)
        for d,n in f(p):
            if n=='red': d=blend(d,blend(egg(p,(0,-.35,-.24),(.55,.62,.42)),rod((x/1.25,y,z),(0,-.72,-.30),(0,-1.12,-.44),.40,.30),.12),.14)
            o.append((d,n))
        L=[(-.30,-.66,.32,.08),(-.62,-.74,.28,.07),(-.92,-.78,.22,.06)];o.append((np.minimum.reduce([thorn(p,(0,a,b),(0,a+l*.45,b-l),r) for a,b,l,r in L]),'gold'));return o
    return s
def spine(f,m):
    """череп Морока поднят надо лбом, за ним капюшон в складках и костяной хребет"""
    m['cloth']=Mat(cloudy(0x6E3CB4,0x40207A,3),shine=.15);m['hem']=Mat(0x9A7AD8,shine=.3);m['horn']=Mat(lambda p:hornshade(p),shine=.45);u=lambda x,y,z:(x*4.3,(y-1.80)*4.3,z*4.3);U_=lambda c:tuple(v*4.3 for v in c)
    P=[];t=np.linspace(0,1,9);P=[u(.110+.205*np.sin(np.pi*min(1,a*.86))+.065*a,1.890+.125*np.sin(np.pi*1.45*a+.35)-.10*a,.005-.140*np.sin(np.pi*1.15*a)+.20*a*a) for a in t];R=[v*4.3 for v in(.056,.060,.058,.053,.046,.038,.029,.018,.002)]
    V_=[(1.925,-.060,1.),(1.880,-.125,1.05),(1.815,-.168,1.05),(1.745,-.188,1.),(1.675,-.200,.92),(1.608,-.212,.82)]
    def ribs(p):
        a=np.array(P);d=[];X=[np.interp(np.linspace(0,1,40),t,a[:,i]) for i in range(3)];r=np.interp(np.linspace(0,1,40),t,R);D=np.stack([np.sqrt((p[0]-X[0][i])**2+(p[1]-X[1][i])**2+(p[2]-X[2][i])**2)-r[i] for i in range(40)]);j=D.argmin(0);return .016*np.abs(np.sin(j*.80))
    def hornshade(p):
        a=np.array(P);X=np.stack([np.interp(np.linspace(0,1,60),t,a[:,i]) for i in range(3)]);q=np.stack([np.abs(p[0]),p[1],p[2]]);j=((q[:,None,:]-X[:,:,None])**2).sum(0).argmin(0)/59.;c=mix(rgb(0x3A2A34),rgb(0x8E6A52),sm(.0,.45,j)[:,None]);return mix(c,rgb(0xF0DDB4),sm(.42,1.,j)[:,None])*(.90+.14*np.abs(np.sin(j*59*.533)))[:,None]
    def s(p):
        x,y,z=p;q=(abs(x),y,z);E_=lambda c,r:egg(q,u(*c),U_(r))
        sk=blend(E_((0,1.812,.005),(.152,.112,.150)),E_((0,1.885,.085),(.112,.070,.100)),.12);sk=blend(sk,rod(q,u(0,1.892,.13),u(0,1.850,.268),.30,.17),.12);sk=blend(sk,E_((0,1.836,.262),(.052,.032,.040)),.06);sk=blend(sk,E_((.095,1.872,.110),(.048,.030,.064)),.08);sk=blend(sk,rod(q,u(.140,1.78,.030),u(.130,1.60,.075),.15,.06),.12)
        sk=cut(sk,low_(E_((.070,1.902,.170),(.038,.033,.050)),E_((.020,1.872,.300),(.012,.020,.030)),rod(p,u(.01,1.985,.06),u(-.012,1.955,.10),.014),rod(p,u(-.012,1.955,.10),u(.010,1.945,.13),.012)))
        teeth=low_(*[thorn(q,u(a,1.838,b),u(a,1.838-l,b+.004),r*4.3) for a,b,l,r in((.014,.292,.030,.011),(.036,.276,.040,.013),(.052,.244,.030,.011),(.060,.208,.026,.010))])
        h=horn(q,P,R,26);h=(h-ribs(q))*.9
        dome=np.maximum(np.maximum(abs(egg(p,(0,-.05,-.02),(.73,.72,.79)))-.03,z-.06),-y-.10);hood=low_(dome,drape(p,.715,-.05,-1.22,.17,.075,9,.06,.06,.10,18,.030))
        under=drape(p,.640,-.40,-1.46,.14,.05,9,.02,.06,.10,16,.026)
        sp=low_(*[low_(egg(p,u(0,a,b-.018),(.125*k,.095*k,.12*k)),thorn(p,u(0,a+.004,b-.034),u(0,a+.012*k,b-.100*k),.060*k),thorn(q,u(.012,a,b-.020),u(.088*k,a-.012,b-.004),.050*k)) for a,b,k in V_])
        gl=low_(*[crystal(p,(np.sin(a)*.86,-.98,-.02-np.cos(a)*.95),(np.sin(a)*.96,-.98,-.02-np.cos(a)*1.06),.075,4,.6) for a in np.radians((-64,-32,32,64))])
        return [(sk,'bone'),(teeth,'bone'),(h,'horn'),(E_((.070,1.898,.150),(.026,.024,.032)),'mint'),(hood,'cloth'),(under,'hem'),(sp,'bone'),(gl,'mint'),(egg(p,u(0,1.945,.128),(.075,.075,.06)),'gem'),(ring(p,u(0,1.945,.136),.085,.022),'gold')]
    return s
def pelt(f,m):
    """мех крупными прядями: рельеф лепится формой"""
    m['fur']=fur(0xBC7238,0x5E3016,15,.10);m['pale']=fur(0xF0CE9C,0xB08250,14,.07)
    def s(p):
        o=[];x,y,z=p;q=(abs(x),y,z);k=0
        for d,n in f(p):
            if n=='fur':
                k+=1
                if k>1: continue
                d=low_(d,blend(egg(p,(0,-.55,-.26),(.62,.62,.40)),egg(q,(.30,-.95,-.22),(.32,.36,.26)),.1)+.01);d=blend(d,rod(q,(.13,.30,.56),(.40,.40,.44),.075,.05)+.02,.05)
            if n=='eye': d=egg(q,(.255,.185,.590),(.098,.085,.075))
            if n=='nose' and k and len(o)>4: d=egg(q,(.250,.180,.655),(.034,.058,.030))
            o.append((d,n))
        return o
    return s
def beads(f,m):
    """капель льдинок на затылке"""
    def s(p):
        o=list(f(p));L=[]
        for i in range(9):
            a=np.radians(-84+i*21);l=.80-.0032*abs(-84+i*21)+.10*(i%2);e=np.array([np.sin(a),0,-np.cos(a)])*.655
            for j in range(3): u=(j+1)/3;h=.12+.03*j;y=-.50-l*u;c=e*(1+.06*u);L.append(crystal(p,(c[0],y+h*.6,c[2]),(c[0],y-h*.7,c[2]),.052+.014*j,5,.5,i*.7))
            o.append((rod(p,(e[0],-.48,e[2]),(e[0]*1.05,-.48-l,e[2]*1.05),.012),'trim'))
        o.append((low_(*L),'ice'));return o
    return s
HELMETS=dict(
 cap=helmet('cap',.262,1.812,.022,(-.95,-1.0,-1.2),(.95,1.65,1.0),6400,crest,relief=('lam',)),
 bearhood=helmet('bearhood',.285,1.895,.012,(-1.0,-1.45,-.95),(1.0,1.05,1.15),8000,pelt,relief=('fur',),open_=('fur','pale'),cell=.018),
 icecrown=helmet('icecrown',.272,1.915,.018,(-1.05,-1.5,-1.05),(1.05,1.15,1.05),5200,beads),
 sandcrown=helmet('sandcrown',.272,1.868,.018,(-1.15,-1.35,-1.05),(1.15,1.1,1.05),9500,nemes,relief=('cloth',),open_=('cloth',),colour=.12),
 wyrmhelm=helmet('wyrmhelm',.315,1.885,.012,(-1.25,-1.5,-1.15),(1.25,1.5,1.15),9000,nape,relief=('red',),open_=('red',)),
 hornskull=helmet('hornskull',.27,1.84,.010,(-1.75,-1.5,-1.35),(1.75,1.45,1.55),8000,spine,skip=('void',),open_=('bone','cloth','hem'),cell=.016))
ALL={**WEAPONS,**HELMETS,**SHIELDS}
if __name__=='__main__':
    # forge.py ПАПКА [имена]: вещи прямо, для view.js
    import sys,os,time,props,gear
    from make_heroes import hrig,human,OUT
    from concurrent.futures import ProcessPoolExecutor
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T
    def job(n):
        t=time.time();H=hrig(human()[1])
        try: m=gear.upright(H,n);r=gear.static(m,'icon_'+n);return n,len(m.f),r[3],round(time.time()-t,1),*__import__("forge").cast.log
        except Exception: import traceback;return n,traceback.format_exc()[-700:]
    import multiprocessing as mp
    with ProcessPoolExecutor(3,mp_context=mp.get_context('fork')) as ex:
        for r in ex.map(job,sys.argv[2:]): print(*r)
