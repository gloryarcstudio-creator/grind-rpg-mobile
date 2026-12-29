"""Стоячие камни и каменный исполин. Раньше их складывали из гранёных глыб, теперь это одно поле расстояний: тёсаные плоскости,
стёртые рёбра, резьба и щели прямо в камне, на верхних гранях мох. Кожу камню даёт canyon.weather, пласты у него здесь выключены.
idol каменный Титан у первого очага, post столб для самоцвета, eyes то, что в статуе загорается; их зовёт titan.py.
monolith.py [имена] собирает остальное: shrine0 и shrine1 (святилище и то, что на нём светится), menhir0..2, dolmen0, cairn0, obelisk0."""
from canyon import *
import sculpt as PS
from sculpt import ell,cone,box,blend,evalp,V,E
from stones import SIGNS,carve
from hewn import smax,hew,join,pebble,slope
GREY=dict(deep=0x465260,low=0x74848F,top=0xB4C0C8,pale=0x8E9CA6,sand=0x6A8440,edge=0xE2EAEE)
LIMES=dict(deep=0x7A6A54,low=0xC6BAA2,top=0xF0E8D4,pale=0xCCBEA2,sand=0x72823F,edge=0xFFF8E6)
BRZ,BRZ2=0xC08A3A,0xE8B85C
def field(ps):
    ps=PS.flatl(ps)
    def f(p):
        o=np.empty(len(p))
        for i in range(0,len(p),120000): q=p[i:i+120000];o[i:i+120000]=blend(evalp(ps,q),ps)
        return o
    return f
def stone(f,lo,hi,cell,tris,seed,pal=GREY,rough=.022,flute=.0,moss=0,h=30.,blur=.35,keen=.55,**k): k.update(blur=blur,keen=keen);return weather(f,lo,hi,cell,tris,seed,h,.0,(.05,.03),flute,rough,pal,0,0,foot=.0001,step=0,moss=moss,**k)
def line(P,r,k=.010): return [cone(P[i],P[i+1],r,r,0,B,k=k,sub=True) for i in range(len(P)-1)]
def ramp(cols,q):
    """цвет вдоль рога: плавно от корня к концу"""
    x=min(max(q*1.25-.2,0),1)*(len(cols)-1);i=min(int(x),len(cols)-2);k=x-i;return sum(int(round((cols[i]>>b&255)*(1-k)+(cols[i+1]>>b&255)*k))<<b for b in(16,8,0))
def horn_(P,rs,cols,n=12,rings=9):
    """рог: валики по длине, к концу светлее"""
    from scipy.interpolate import CubicSpline
    t=np.linspace(0,1,len(P));u=np.linspace(0,1,rings*2+1);C=CubicSpline(t,np.array(P))(u);r_=np.interp(u,t,rs)*np.where(np.arange(len(u))%2==0,.93,1.05);r_[-1]=rs[-1];return rod(RG,C,r_,[ramp(cols,q) for q in u],B,n,crease=88)
H0=V(0,1.62,-.06)
def idol_field():
    o=[box((0,.42,.34),(.92,.66,.52),0,B,rd=.24,k=.12)];h=H0
    for s in(-1,1):
        o+=[ell((s*.42,.84,-.08),(.47,.31,.27),0,B,E(-8,-s*14,s*8),k=.022),ell((s*.23,.46,-.17),(.225,.150,.16),0,B,k=.016),ell((s*.22,.18,-.16),(.215,.150,.15),0,B,k=.016),ell((s*.66,.36,-.02),(.20,.36,.24),0,B,E(0,0,-s*10),k=.022)]      # грудь, живот, косые мышцы
        # плечо: тело, поверх него тёсаная накладка с каймой
        o+=[ell((s*1.10,.86,.30),(.42,.36,.44),0,B,k=.08),ell((s*1.13,.99,.20),(.47,.37,.49),0,B,E(6,0,-s*17),k=.016),ell((s*1.17,.90,.18),(.52,.105,.54),0,B,E(6,0,-s*20),k=.012)]
        o+=[cone((s*1.24,.80,.16),(s*1.42,.46,-.10),.25,.21,0,B,k=.05),cone((s*1.42,.44,-.08),(s*1.40,.22,-.62),.22,.19,0,B,k=.05)]
        o+=[cone((s*1.42,.47,-.10),(s*1.40,.24,-.58),.315,.235,0,B,k=.016)]                # наруч
        o+=[box((s*1.38,.15,-.76),(.27,.14,.20),0,B,E(4,0,0),rd=.08,k=.04)]
        for j in range(4): x=s*1.38-.218+.145*j;o+=[box((x,.165,-.97),(.062,.075,.12),0,B,E(-10,0,0),rd=.045,k=.012),box((x,.085,-1.13),(.058,.080,.075),0,B,E(24,0,0),rd=.045,k=.014)]
        o+=[cone((s*1.12,.14,-.66),(s*1.03,.08,-.86),.085,.070,0,B,k=.03)]
    o+=[box((0,1.16,.06),(.34,.26,.28),0,B,rd=.10,k=.08)]
    # спина: лопатки и хребет
    for s in(-1,1): o+=[box((s*.44,.80,.74),(.38,.34,.20),0,B,E(16,s*10,-s*6),rd=.12,k=.035)]
    o+=[box((0,1.02-.26*j,.86+.05*j),(.105,.105,.09),0,B,E(20-14*j,0,0),rd=.05,k=.03) for j in range(3)]
    # голова
    o+=[box(h+V(0,.10,.06),(.44,.50,.42),0,B,rd=.20,k=.06),box(h+V(0,-.36,-.14),(.37,.21,.34),0,B,E(6,0,0),rd=.10,k=.05),box(h+V(0,-.47,-.42),(.20,.13,.13),0,B,E(-8,0,0),rd=.07,k=.04)]
    for s in(-1,1):
        o+=[box(h+V(s*.25,.205,-.44),(.27,.085,.15),0,B,E(-10,s*10,s*13),rd=.055,k=.025),box(h+V(s*.345,-.14,-.39),(.11,.14,.16),0,B,E(0,-s*22,s*8),rd=.06,k=.04)]       # брови и скулы
        o+=[box(h+V(s*.47,-.02,.02),(.065,.20,.15),0,B,E(0,s*8,0),rd=.045,k=.02),cone(h+V(s*.34,.38,.02),h+V(s*.52,.42,.01),.25,.21,0,B,k=.03)]                 # уши и основания рогов
    o+=[box(h+V(0,.04,-.50),(.075,.20,.10),0,B,E(-16,0,0),rd=.05,k=.03),box(h+V(0,-.105,-.575),(.115,.070,.085),0,B,E(-10,0,0),rd=.05,k=.03)]                 # нос
    o+=[box(h+V(0,.35,-.40),(.30,.27,.115),0,B,rd=.07,k=.03)]                       # оправа во лбу
    # борода: пять каменных прядей
    for j in range(-2,3): L=(.44,.36,.25)[abs(j)];o.append(box(h+V(j*.125,-.55-L*.5,-.40+.035*abs(j)),(.056,L*.62,.085),0,B,E(9,0,j*2.5),rd=.045,k=.014))
    # вырезано
    for s in(-1,1): o+=[ell(h+V(s*.235,.005,-.60),(.160,.092,.13),0,B,E(0,-s*10,-s*13),k=.02,sub=True)]
    o+=[ell(h+V(0,.36,-.56),(.175,.175,.12),0,B,k=.012,sub=True)]
    o+=[box(h+V(0,-.268,-.56),(.235,.045,.13),0,B,rd=.03,k=.015,sub=True)]
    for s in(-1,1): o+=line([V(s*.80,1.02,-.17),V(s*1.10,.97,-.19),V(s*1.42,.86,-.17)],.022)
    for s in(-1,1): o+=line([V(s*1.17,.50,-.52),V(s*1.42,.56,-.56),V(s*1.67,.47,-.52)],.020)+line([V(s*1.17,.30,-.60),V(s*1.42,.36,-.63),V(s*1.67,.27,-.60)],.020)
    o+=line([V(0,1.06,-.40),V(.02,.80,-.36),V(0,.50,-.34),V(0,.1,-.34)],.030)
    # щели, в которых потом загорится огонь
    for P in CR: o+=line([V(x,y,-.33) for x,y in P],.045,.02)
    return o
CR=([(-.52,1.02),(-.62,.84),(-.48,.66),(-.60,.46),(-.52,.26)],[(-.48,.66),(-.30,.56),(-.24,.40)],[(.50,.98),(.60,.80),(.46,.64),(.54,.44)])
_F=[]
def idol(tris=5200,cell=.034):
    ps=idol_field();f=field(ps);m=stone(f,(-1.85,-.10,-1.30),(1.85,2.55,1.05),cell,tris,71,crease=34);o=[m]+cracks(f,[((-1.2,1.0,.2),(-.6,.6,-1),((.10,.16),(-.02,.06),(.05,-.08),(-.06,-.22))),((.2,.6,.8),(0,.1,1),((-.30,.42),(-.12,.22),(-.22,.02),(-.05,-.18),(-.12,-.42))),((-.2,1.9,.3),(-.5,.2,1),((.05,.30),(-.08,.12),(.04,-.06),(-.05,-.30))),((-.9,.6,.8),(-.2,0,1),((.04,.3),(-.05,.1),(.06,-.1))),((.35,1.95,-.4),(.5,.1,-1),((.02,.12),(.08,-.02),(.0,-.16)))],.022)+cushions(f,((-1.06,.26,.26),(1.22,.12,.18),(.52,.62,.30),(-.40,.74,.24),(.22,.10,.17),(-.30,-.12,.10),(1.40,-.34,.13,.9),(-1.40,-.02,.10,.7)),31,tris=190);h=H0
    for s in(-1,1): o.append(horn_([h+V(s*.42,.40,.02),h+V(s*.76,.43,.0),h+V(s*1.02,.66,-.05),h+V(s*1.06,1.02,-.14),h+V(s*.90,1.36,-.26)],[.215,.195,.150,.095,.012],(0x4C5762,0x6C7883,0xA6B0B4)));o.append(rod(RG,[h+V(s*.50,.405,.01),h+V(s*.53,.41,.01),h+V(s*.61,.415,.0),h+V(s*.64,.42,.0)],[.20,.235,.235,.20],[BRZ,BRZ2,BRZ],B,14,crease=40))
    q=h+V(0,.36,-.52);a=np.arange(16)*2*np.pi/16;rg=lambda r,z:np.c_[q[0]+np.cos(a)*r,q[1]+np.sin(a)*r,np.full(16,q[2]+z)];o.append(loft(RG,[rg(.235,.04),rg(.265,-.02),rg(.235,-.075),rg(.175,-.05)],[BRZ,BRZ2,0x6A4A22],B,cap=False,crease=40))
    for k in range(4): t=np.pi/4+k*np.pi/2;e=V(np.cos(t),np.sin(t),0);o.append(rod(RG,[q+e*.23+V(0,0,.0),q+e*.275+V(0,0,-.09),q+e*.25+V(0,0,-.17),q+e*.18+V(0,0,-.22)],[.055,.050,.036,.010],[BRZ,BRZ2],B,7,crease=60))
    # шипы на плечах, как у ожившего Титана: крайние обломаны
    for s in(-1,1):
        for a,L,w in((-.30,.30,.085),(.06,.42,.10),(.42,.20,.085)):
            b=V(s*1.20,1.24,.22+a);e=V(s*.42,1,.10);e=e/np.linalg.norm(e);T=[b-e*.10,b+e*L*.5+V(s*.03,0,0),b+e*L+V(s*-.01,.03,0)];o.append(horn_(T,[w*1.15,w*.8,.045 if L<.35 else .010],(0x4C5762,0x6C7883,0xA6B0B4),9,4))
    rng=np.random.default_rng(5);P_=[]
    for i in range(11): a=i*.60+rng.uniform(-.15,.15);x,z=np.cos(a)*(1.15+.55*rng.random()),.30+np.sin(a)*(.70+.2*rng.random());q=rng.uniform(.13,.24);P_+=[] if z<-.35 and abs(x)<1.0 else [hew((x,q*.32,z),(q,q*.66,q*.82),700+i,EU(rng.uniform(-14,14),i*53,rng.uniform(-14,14)),8,.035,(.78,.92))]
    o.append(stone(join(P_,.008),(-2.2,-.1,-1.2),(2.2,.6,1.6),.034,900,83,crease=34));return o
def front(f,x,y,z0=-1.4,z1=.4):
    """где у статуи камень, если смотреть на неё спереди"""
    z=np.linspace(z0,z1,240);d=f(np.c_[np.full(240,x),np.full(240,y),z]);i=np.argmax(d<0);return z[i] if d[i]<0 else None
def eyes():
    """глаза, рот и трещины: белое, цвет даёт игра. Лежат в прорезанных местах"""
    o=[];h=H0
    for s in(-1,1): o.append(PS.sculpt(RG,[ell(h+V(s*.235,.0,-.535),(.135,.068,.07),0xFFFFFF,B,E(0,-s*10,-s*13),k=.001)],.018,110))
    o.append(PS.sculpt(RG,[box(h+V(0,-.268,-.515),(.215,.036,.05),0xFFFFFF,B,rd=.03,k=.001)],.016,90));f=field(idol_field())
    for P in CR:
        P=np.array(P);u=np.linspace(0,len(P)-1,len(P)*2-1);Q=np.c_[[np.interp(u,np.arange(len(P)),P[:,j]) for j in(0,1)]].T
        Q3=np.array([V(x,y,(front(f,x,y) or -.33)-.010) for x,y in Q]);w=.034*np.sin(np.pi*np.linspace(.12,.88,len(Q)))
        d=np.gradient(Q3,axis=0);n=np.cross(d,V(0,0,1));n/=np.linalg.norm(n,axis=1)[:,None]+1e-9;v=np.vstack([Q3-n*w[:,None],Q3+n*w[:,None]]);k=len(Q);F=[];[F.extend([[i,i+1,k+i+1],[i,k+i+1,k+i],[i,k+i+1,i+1],[i,k+i,k+i+1]]) for i in range(k-1)];o.append(M(v,F,np.ones((len(F),3)),wrow(RG,len(v),B),np.ones(len(F)),5))
    return M.join(o)
def tracks(f,at,face,lines,k,up=(0,1,0),step=.05,far=1.6):
    """линии знака, опущенные лучами на камень со стороны face"""
    n=V(*face);n/=np.linalg.norm(n);x=np.cross(up,n);x/=np.linalg.norm(x);y=np.cross(n,x);o=[]
    for L in lines:
        P=[]
        for a,b in zip(L[:-1],L[1:]): a,b=np.array(a,float),np.array(b,float);m=max(1,int(np.ceil(np.linalg.norm(b-a)*k/step)));P+=[a+(b-a)*j/m for j in range(m)]
        P=np.array(P+[np.array(L[-1],float)]);q=V(*at)+x*P[:,:1]*k+y*P[:,1:]*k+n*far;t=np.zeros(len(q))
        for _ in range(70): t+=np.clip(f(q-n*t[:,None]),-.2,.2)*.85
        o.append((q-n*t[:,None])[t<far*2])
    return o
def incise(f,T,w,k=.010):
    """прорезать линии: круглый жёлоб шириной w"""
    A=np.vstack([t[:-1] for t in T if len(t)>1]);D=np.vstack([t[1:]-t[:-1] for t in T if len(t)>1]);l=(D*D).sum(1)+1e-9;lo,hi=A.min(0)-.25,A.max(0)+.25
    def g(p):
        d=f(p);i=np.nonzero(((p>lo)&(p<hi)).all(1)&(np.abs(d)<.16))[0]
        for j in range(0,len(i),20000):
            I=i[j:j+20000];q=p[I][:,None]-A[None];s=np.clip((q*D).sum(-1)/l,0,1);e=np.sqrt(((q-s[...,None]*D)**2).sum(-1).min(1));d[I]=smax(d[I],w*.55-e,k)
        return d
    return g
def signed(f,cuts):
    """вырезать знаки: [(место, лицо, линии, размер, ширина[, верх])]; каждый ложится на ещё целый камень"""
    g=f
    for at,face,L,k,w,*u in cuts: g=incise(g,tracks(f,at,face,L,k,*(u or [(0,1,0)])),w)
    return g
def ribbon_(P,N,w,col,em):
    D=np.gradient(P,axis=0)
    if np.allclose(P[0],P[-1],atol=.01): D[0]=D[-1]=P[1]-P[-2]
    S_=np.cross(D,N);S_/=np.linalg.norm(S_,axis=1)[:,None]+1e-9;k=len(P);v=np.vstack([P-S_*w,P+S_*w]);F=[]
    for j in range(k-1): F+=[t if np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])@N[j]>0 else t[::-1] for t in([j,j+1,k+j+1],[j,k+j+1,k+j])]
    return M(v,np.array(F),np.tile(hexc(col),(len(F),1)),wrow(RG,2*k,B),np.full(len(F),float(em)),60)
def threads(f,cuts,col,glow,em=.9):
    """дно жёлоба: тёмная полоса и на ней янтарная нить; f камень до резьбы"""
    o=[]
    for at,face,L,k,w,*u in cuts:
        for P in tracks(f,at,face,L,k,*(u or [(0,1,0)])):
            if len(P)<2: continue
            N=slope(f,P);o+=[ribbon_(P-N*w*.10,N,w*.46,col,0),ribbon_(P+N*w*.06,N,w*.27,glow,em)]
    return o
def cracks(f,L,w=.020,col=0x2C2A2C):
    """трещины: тёмные щели, к концам сходят на нет; [(место, лицо, ломаная)]"""
    o=[]
    for at,face,l in L:
        P=tracks(f,at,face,(l,),1.,step=.07)[0];N=slope(f,P);u=np.linspace(0,1,len(P));o.append(ribbon_(P+N*.005,N,(w*np.minimum(1,np.minimum(u*5+.12,(1-u)*2+.08))*(.75+.25*np.sin(u*23)))[:,None],col,0))
    return o
GREEN=(0x5E7E34,0x7A9A40,0x92AE4E)
def soft(f,lo,hi,cell,tris,seed,cols):
    """гладкое тело из поля: свет из самого поля, снизу темнее, сверху светлее, пятнами"""
    lo,hi=V(*lo),V(*hi);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3);D=f(G).reshape(n);v,t,_,_=measure.marching_cubes(D,0);v=v*cell+lo;t=t[:,[0,2,1]] if trimesh.Trimesh(v,t,process=False).volume<0 else t
    for ag in(4,7):
        if len(t)>tris*1.05: v,t=fast_simplification.simplify(v.astype(np.float32),t.astype(np.int32),target_count=tris,agg=ag)
    v=v.astype(float);m=solid(RG,v,t,cols[1],B,0,80);p=v[t].reshape(-1,3);nn=slope(f,p,cell);w=np.clip(.15+.75*nn[:,1]+.9*(noise(p,(5.,5.,5.),seed)-.5),0,1)*2;C=np.array([hexc(c) for c in cols]);j=np.minimum(w.astype(int),1);q=(w-j)[:,None];m.nn=nn.reshape(-1,3,3);m.cc=(C[j]*(1-q)+C[j+1]*q).reshape(-1,3,3);return m
def cushions(f,L,seed,cols=GREEN,cell=.03,tris=190,high=.055):
    """подушки мха: [(x, z, размер[, откуда падать])]; мох облегает камень слоем, край неровный, толщина сходит на нет"""
    rng=np.random.default_rng(seed);o=[]
    for x,z,q,*t in L:
        y0=t[0] if t else 4.;c=V(x,y0,z)[None];d=0.
        for j in range(14):      # если под точкой камня нет, ищет рядом
            e=c+V(np.cos(j*2.4),0,np.sin(j*2.4))*.022*j;d=0.
            for _ in range(140): d+=np.clip(f(e-V(0,1,0)*d),-.2,.2)[0]*.8
            if e[0,1]-d>.05 and d>.02: break
        else: continue
        c=e[0]-V(0,d,0);ph=rng.random(4)*6
        def g(p,c=c,q=q,ph=ph):
            u=p-c;a=np.arctan2(u[:,2],u[:,0]);r=np.sqrt(u[:,0]**2+u[:,2]**2+(np.minimum(u[:,1],0)*.55)**2+(np.maximum(u[:,1]-.03,0)*3.2)**2)/(q*1.45*(1+.16*np.sin(2*a+ph[0])+.13*np.sin(3*a+ph[1])+.07*np.sin(5*a+ph[2])));h=high*np.clip(1.15-r**3*1.15,-1.6,1)*(.8+.4*noise(p,(6.,6.,6.),seed+9));return np.maximum(f(p)-h,-(f(p)+.05))
        e=q*1.45*1.4;o.append(soft(g,c-V(e,e*.9,e),c+V(e,.16+e*.5,e),max(.018,q*.12),tris,seed,cols))
    return o
def bowl(c,r,h,cols,n=20):
    """чаша: выпуклый бок, отогнутый край, внутри темнее"""
    a=np.arange(n)*2*np.pi/n;g=lambda y,q:np.c_[c[0]+np.cos(a)*r*q,np.full(n,c[1]+h*y),c[2]+np.sin(a)*r*q];return loft(RG,[g(0,.40),g(.10,.62),g(.45,.90),g(.80,.98),g(.92,1.07),g(1.0,1.05),g(.97,.90),g(.70,.72),g(.62,.10)],[cols[0],cols[0],cols[1],cols[1],cols[2],cols[2],cols[1],cols[0],cols[0]],B,crease=50)
def post(i):
    """столб под самоцвет: цоколь, тёсаный ствол со знаком и пояском, плита с бронзовым гнездом. Стоит в нуле, лицом к -z"""
    H=1.02+.10*(i%3==1);rng=np.random.default_rng(60+i);yw=(14,-9,6,-14,10,-5)[i];ro=EU(0,yw,0);f=join([hew((0,.12,0),(.39,.17,.35),300+i,EU(0,yw+8,0),6,.05,(.84,.95)),hew((0,.58,0),(.275,.47,.225),310+i,ro,7,.05,(.84,.95),.16),hew((0,H,0),(.325,.105,.275),320+i,EU(1.5,yw,(-1.5,2,0)[i%3]),6,.045,(.86,.96))],.012)
    cut=[((0,.62,0),(np.sin(np.radians(yw))*-1,0,-np.cos(np.radians(yw))),SIGNS[i%5],.56,.044)];f0=f;f=signed(f,cut)
    m=stone(f,(-.52,-.08,-.5),(.52,1.34,.5),.0235,560,(61,86,84,88,89,97)[i],rough=.016,crease=34);o=[m]+threads(f0,cut,0x4A3218,BRZ2,0)+cushions(f0,(((.24,.10,.10),(-.22,-.30,.09,.5)),((-.25,.0,.09),(.30,.24,.10,.5)),((.10,.22,.09),(-.30,.10,.09,.5)))[i%3],i+20,tris=90);q=V(0,H+.10,0);c=np.arange(14)*2*np.pi/14;rg=lambda y,r:np.c_[np.cos(c)*r,np.full(14,q[1]+y),np.sin(c)*r]
    o.append(loft(RG,[rg(-.02,.235),rg(.035,.225),rg(.045,.175),rg(.0,.13)],[BRZ,BRZ2,BRZ],B,cap=False,crease=40))
    for k in range(4): e=ro.apply(V(np.cos(np.pi/4+k*np.pi/2),0,np.sin(np.pi/4+k*np.pi/2)));o.append(rod(RG,[q+e*.20+V(0,-.01,0),q+e*.255+V(0,.075,0),q+e*.235+V(0,.15,0),q+e*.175+V(0,.215,0)],[.046,.044,.032,.009],[BRZ,BRZ2],B,7,crease=60))
    return o
def shrine():
    """стоячий камень с нишей, перед ним золотая чаша; знак и то, что светится, отдельной моделью"""
    from sights import RUNE
    s=S();F=[hew((0,.92,-.12),(.47,1.02,.27),401,EU(2,0,1.5),9,.10,(.82,.94),.26),hew((0,.24,.50),(.19,.24,.17),405,EU(0,12),6,.05,(.84,.94),-.12)]+[hew((sg*.48,.34,-.02),(.16,.38,.19),402+sg,EU(-2,sg*14,-sg*7),7,.06,(.82,.94),.2) for sg in(-1,1)]
    rng=np.random.default_rng(29)
    for k in range(9): a=k*2*np.pi/9+rng.uniform(-.1,.1);F.append(hew((np.cos(a)*.66,.05,np.sin(a)*.66-.04),(rng.uniform(.15,.21),.10,rng.uniform(.12,.17)),410+k,EU(rng.uniform(-6,6),-np.degrees(a)+90,rng.uniform(-6,6)),6,.045,(.80,.94)))
    base=join(F,.014);nic=blend_([box((0,1.06,.20),(.26,.46,.055),0,B,E(-4,0,0),rd=.05,k=.001),ell((0,1.40,.20),(.262,.22,.06),0,B,E(-4,0,0),k=.03)]);f=lambda p:smax(base(p),-nic(p),.012);cut=[((0,1.02,0),(0,0,1),[tuple(q) for q in RUNE],1.,.052)];f0=f;f=signed(f,cut)
    m=stone(f,(-1.0,-.08,-.95),(1.0,2.1,.95),.031,2300,94,crease=34);ms=[m]+cracks(f0,[((0,.8,-.1),(.8,0,.6),((.05,.60),(-.06,.34),(.05,.1),(-.05,-.2),(.02,-.44))),((0,1.2,-.1),(-.3,0,-1),((.2,.5),(.08,.26),(.18,.0),(.04,-.3)))])+cushions(f0,((-.16,-.16,.17),(.20,-.08,.10),(.50,.0,.11,1.0),(-.62,.36,.12,.5),(.12,-.70,.12,.5),(-.55,-.42,.10,.5)),9)+[bowl((0,.44,.50),.275,.17,(0x8A5A20,0xD69A38,0xFFD878))]
    s.mesh(ms,.42,dist=.4);a=s.save('shrine0');s=S();ms=[]
    for P in tracks(f0,(0,1.02,0),(0,0,1),[tuple(q) for q in RUNE],1.): N=slope(f0,P);ms.append(ribbon_(P+N*.012,N,.022,0xFFFFFF,1))
    c=np.arange(18)*2*np.pi/18;rg=lambda r:np.c_[np.cos(c)*r,np.full(18,.560),np.sin(c)*r+.50];ms.append(loft(RG,[rg(.225),rg(.02)],0xFFFFFF,B,crease=24))
    for k in range(7): t=-2.5+k*.32+np.pi/2-.02;ms.append(PS.sculpt(RG,[ell((np.cos(t+1.5)*.90,.05,np.sin(t+1.5)*.90-.05),(.05,.034,.05),0xFFFFFF,B,k=.001)],.016,40))
    for m in ms: m.em[:]=1
    s.mesh(ms,0);return a,s.save('shrine1')
def blend_(ps):
    ps=PS.flatl(ps);return lambda p:blend(evalp(ps,p),ps)
AMB_,DKG=0xFFB43C,0x54432E
def menhir(i):
    """стоячий камень: сколотая глыба, по лицу прорезан знак с янтарём; 0 высокий, 1 треснутый, 2 рухнул и раскололся"""
    from stones import ground_,tufts_;from courts import crystalset
    s=S();rng=np.random.default_rng(3600+i);X=(0,0,-1);up=(0,1,0)
    if i==0: F=[hew((.02,1.10,0),(.47,1.42,.30),501,EU(4,0,2.5),14,.05,(.82,.95),.24,planes=[((.55,1,.1),1.32)])];cut=[((.02,1.66,0),(0,.05,1),SIGNS[0],.92,.060),((.02,.98,0),(0,.05,1),SIGNS[3],.74,.054),((0,1.40,0),(0,0,-1),SIGNS[1],.80,.054)];b=(-1.05,-.1,-1.0),(1.05,2.75,1.0);n=1700;ck=[((0,.5,0),(.5,0,1),((.30,.62),(.16,.36),(.24,.14),(.10,-.14),(.16,-.40))),((0,1.9,0),(1,0,.1),((.02,.40),(-.08,.18),(.05,-.02),(-.04,-.30)))];mo=[(-.16,0,.20),(.14,.06,.13)]
    elif i==1:
        F=[hew((-.02,.70,0),(.47,.98,.30),511,EU(-4,0,-3),13,.05,(.82,.95),.10,planes=[((.35,1,.1),.80)]),hew((.12,1.80,.03),(.36,.32,.25),512,EU(20,4,16),11,.045,(.80,.94),planes=[((.1,-1,0),.24)]),hew((.76,.20,.46),(.30,.25,.25),513,EU(24,20,18),10,.04,(.80,.94))];cut=[((-.02,.92,0),(0,.05,1),SIGNS[1],.90,.056),((0,.9,0),(0,0,-1),SIGNS[2],.80,.054)];b=(-1.05,-.1,-1.0),(1.25,2.3,1.1);n=1900
        ck=[((-.02,1.0,0),(.35,0,1),((.36,.42),(.20,.30),(.34,.10),(.18,-.10),(.30,-.36),(.22,-.58))),((0,.6,0),(-1,0,-.4),((-.05,.5),(.06,.28),(-.04,.06),(.05,-.2)))];mo=[(.10,.0,.17),(.80,.46,.13),(-.28,.0,.10)]
    else: F=[hew((.04,.24,-.70),(.43,.29,.70),521,EU(5,3,4),13,.05,(.82,.95),planes=[((.2,0,1),.60)]),hew((-.05,.21,.76),(.40,.26,.56),522,EU(-10,-5,-5),12,.05,(.82,.95),planes=[((.2,0,-1),.48)])];cut=[((.04,.3,-.68),(0,1,0),SIGNS[2],1.0,.060,X),((-.05,.3,.74),(.05,1,0),SIGNS[4],.80,.052,X)];b=(-1.05,-.12,-1.75),(1.05,.85,1.75);n=1900;ck=[((.0,.3,-.7),(1,.2,0),((-.5,.05),(-.2,.0),(.0,.09),(.28,.0)))];mo=[(.24,-1.20,.13),(-.26,.42,.12),(.20,1.12,.10)]
    z=1.55 if i==2 else 1.
    for k in range(8): t=k*.785+rng.uniform(-.25,.25);q=rng.uniform(.09,.17);F.append(hew((np.cos(t)*rng.uniform(.62,.78),q*.35,np.sin(t)*rng.uniform(.62,.76)*z),(q,q*.66,q*.8),530+i*10+k,EU(rng.uniform(-12,12),k*47,rng.uniform(-12,12)),7,.03,(.76,.92)))
    f=join(F,.010);g=signed(f,cut);m=stone(g,*b,.028,n,(84,88,89)[i],LIMES,crease=34);ms=[m]+threads(f,cut,DKG,AMB_)+cracks(f,ck,col=0x4A3E30)+cushions(f,mo,i+3)+crystalset(rng,.60,.34,.26)+crystalset(rng,-.56,-.24,.20)
    s.mesh(ms,.45,dist=.45);tufts_(s,rng,ground_(rng,8,.55,.85),.24,(0x72823F,0x8A9A4C,0x9AA85A),5,.024);return s.save(f'menhir{i}')
LIME_=(0xA8987A,0xB8A888,0x968668,0xC4B596)
def dolmen():
    """каменный стол: три опоры, тяжёлая крышка с вырезанной волной, на ней чаша с янтарным огнём"""
    from courts import crystalset
    s=S();rng=np.random.default_rng(5730);F=[hew((-.76,.56,.05),(.21,.68,.36),601,EU(0,8,-3),8,.07,(.82,.94),.1),hew((.78,.56,.02),(.21,.68,.36),602,EU(0,-6,4),8,.07,(.82,.94),.1),hew((.05,.56,-.46),(.46,.68,.17),603,EU(4,0,0),8,.07,(.82,.94)),hew((0,1.36,-.04),(1.17,.22,.72),604,EU(3,3,-2.5),12,.09,(.84,.95))]
    for k in range(7): t=k*.9;q=rng.uniform(.13,.22);F.append(hew((np.cos(t)*1.08,q*.3,np.sin(t)*.78+.05),(q,q*.62,q*.8),610+k,EU(rng.uniform(-9,9),k*37,rng.uniform(-9,9)),6,.04,(.78,.93)))
    f=join(F,.012);u=np.linspace(-1,1,17);cut=[((0,1.35,0),(0,.0,1),[tuple((x*.80,.075*np.cos(x*np.pi*3)) for x in u)],1.,.050)];g=signed(f,cut);m=stone(g,(-1.45,-.1,-1.0),(1.45,1.85,1.1),.034,2100,33,LIMES,crease=34)
    ms=[m]+threads(f,cut,DKG,AMB_)+cracks(f,[((.6,1.36,0),(.25,0,1),((.10,.30),(.02,.12),(.12,-.04),(.05,-.24))),((-.76,.6,0),(-.3,0,1),((.0,.40),(-.08,.16),(.03,-.06),(-.05,-.32)))],col=0x4A3E30)+cushions(f,((-.72,-.10,.22),(-.42,.34,.12),(.80,.22,.17),(.60,-.42,.13)),7)+[bowl((0,1.55,-.05),.31,.21,(0x6E5F48,0xA8987A,0xD6C8AA))]
    from courts import put as put_
    ms+=put_(crystalset(rng,0,0,.26,n=6),(0,1.68,-.05));s.mesh(ms,.45,dist=.5);return s.save('dolmen0')
SNOWY=dict(deep=0x2E3850,low=0x4A5872,top=0x8494B0,pale=0x6A7A96,sand=0xEEF4FA,edge=0xB4C2DA)
SANDS=dict(deep=0x9A7040,low=0xD6AE72,top=0xFAE6B8,pale=0xE0C088,sand=0xE8CC92,edge=0xFFF2D0)
def cairn():
    """каменная пирамидка с красными лентами: так на перевале отмечают путь"""
    from road import ribbons,WD2
    s=S();rng=np.random.default_rng(31);F=[];y=0
    for k,(r,h) in enumerate(((.45,.17),(.37,.145),(.31,.13),(.235,.115),(.175,.10),(.115,.085))): c=(.035*np.sin(k*2.),y+h,.035*np.cos(k*3.));F.append(pebble(c,(r,h,r*.86),3200+k,EU(rng.uniform(-4,4),k*50,rng.uniform(-4,4))));y+=h*1.88;
    for k in range(5): t=k*1.3+.4;q=rng.uniform(.08,.14);F.append(pebble((np.cos(t)*.56,q*.4,np.sin(t)*.52),(q,q*.66,q*.82),3300+k,EU(0,k*70)))
    f=join(F,.007);m=stone(f,(-.8,-.08,-.8),(.8,y+.12,.8),.022,1500,32,SNOWY,crease=40,moss=1.2);ms=[m]+cushions(f,[(-.30,.16,.10,.42),(.32,-.18,.09,.42)],6,(0xA8C2E0,0xE2ECF6,0xFFFFFF),tris=70,high=.04)
    ms.append(rod(RG,[V(0,y-.10,0),V(.03,y+.72,0)],[.030,.022],WD2,B,7,crease=60));s.mesh(ms,.4,dist=.35);s.mesh(ribbons((.03,y+.66,0),((.5,.80,.135,(0xD8382E,0xB02820),0),(1.25,.62,.110,(0xF0BA3E,0xC88A26),.09),(-.25,.68,.120,(0xD8382E,0xB02820),.18))),.3);return s.save('cairn0')
def obelisk():
    """сломанный обелиск: столб со сколами, вырезанные столбцы знаков, золотые пояса, вершина лежит рядом"""
    from stones import tufts_,ground_
    s=S();rng=np.random.default_rng(3401);G=(0xA8741E,0xE8AC3C,0xFFE070)
    st=[hew((0,.10,0),(.61,.13,.61),801,None,8,.035,(.90,.985)),hew((0,.30,0),(.47,.11,.47),802,EU(0,2,0),8,.03,(.90,.985))];fr=[((.30,1,.10),1.10),((-.5,1,.6),1.26)]
    col_=hew((0,1.22,0),(.330,.90,.330),803,None,5,.028,(.95,1.0),.20,planes=[(n,o-.42) for n,o in fr]);Q=EU(38,3,97);tip=V(1.0,.20,.36);cap_=hew(tip+Q.apply(V(0,.15,0)),(.235,.20,.235),804,Q,5,.02,(.93,1.0),.05)
    F=st+[col_,cap_,hew((-.66,.12,.62),(.18,.12,.14),805,EU(40,20,14),8,.03,(.78,.93))]
    for k in range(7): t=k*.9+.3;q=rng.uniform(.08,.15);F.append(hew((np.cos(t)*.82,q*.35,np.sin(t)*.80),(q,q*.62,q*.8),810+k,EU(rng.uniform(-12,12),k*47,0),7,.025,(.78,.93)))
    f=join(F,.007);m=stone(f,(-1.05,-.1,-1.05),(1.45,2.3,1.15),.027,2300,52,SANDS,rough=.012,crease=34);ms=[m]
    for y,h in((.46,.055),(1.52,.05)): r=.330*(1-.20*((y+h/2-.32)/1.8))+.006;q=lambda y_,r_:np.array([V(x*r_,y_,z*r_) for x,z in((-1,-.86),(-.86,-1),(.86,-1),(1,-.86),(1,.86),(.86,1),(-.86,1),(-1,.86))]);ms.append(loft(RG,[q(y,r),q(y+h*.25,r+.014),q(y+h*.75,r+.014),q(y+h,r)],list(G),B,cap=False,crease=50))
    for k,(x,z) in enumerate(((0,1),(1,0),(0,-1),(-1,0))):
        ms+=carve([m],(0,1.04,0),(x,0,z),[((-.62,1.45),(.62,1.45),(.62,-1.45),(-.62,-1.45),(-.62,1.45))],.30,.016,0x8A6A40)
        for j in range(3): ms+=carve([m],(0,1.32-.28*j,0),(x,0,z),SIGNS[(k*2+j)%5],.30,.026,0x7A4A26,0xE8A83A if (k+j)%3==0 else None,0)
    sq=lambda y,r:np.array([V(-r,y,-r),V(r,y,-r),V(r,y,r),V(-r,y,r)])
    for t in (loft(RG,[sq(.33,.240),sq(.40,.240)],G[1],B,crease=10),loft(RG,[sq(.40,.215),sq(.74,.012)],[0xF0BC48],B,crease=10)): t.v=Q.apply(t.v)+tip;ms.append(t)
    ms+=cracks(f,[((0,1.6,0),(1,0,0),((.10,.42),(.0,.20),(.10,.02),(-.02,-.24),(.05,-.40))),((0,1.0,0),(-.1,0,1),((-.26,.8),(-.18,.5),(-.27,.3)))],.016,0x7A5630)+cushions(f,((-.42,.40,.15,.8),(.44,-.46,.12,.8),(-.40,-.36,.09,.8)),8,(0xC89E5E,0xDDB87A,0xEED09A),tris=170,high=.045)
    s.mesh(ms,.42,dist=.4);tufts_(s,rng,ground_(rng,4,.70,.85),.22,(0xB8A050,0xA08A44,0xC8B468),5,.020);return s.save('obelisk0')
JOBS_=dict(shrine0=shrine,menhir0=lambda:menhir(0),menhir1=lambda:menhir(1),menhir2=lambda:menhir(2),dolmen0=dolmen,cairn0=cairn,obelisk0=obelisk)
def job_(n): return JOBS_[n]()
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(job_,n)) for n in(sys.argv[1:] or list(JOBS_))]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-1500:])
