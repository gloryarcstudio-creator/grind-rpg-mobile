"""Удары героев: то, что вырастает там, куда пришёлся удар, и снаряды. Радиус венца 1, под врага его растягивает игра (Game/Strikes.cs).
hit_thorn — терновник, hit_ice — ледяные друзы, hit_flame — языки огня, hit_soul — призрачные серпы, hit_rock — вставшая дыбом земля, hit_swirl — вихрь:
как они растут и вянут, решают EmberBloom.shader и EmberGhost.shader по альфе вершин. hit_cut — росчерк клинка вдоль x; враги бьют отряд: hit_claw — следы когтей, hit_fangs — ряд клыков, hit_horn — вспышка от рогов. strikes.py [имена] собирает только нужное."""
import sys
from village import *
from props import hx
from hearths import tongue
def lit_(m,e): m.em[:]=e;return m
def grad(m,stops,key,rng=None,j=.05):
    """цвет вершин по высоте или длине: stops — (место, цвет)"""
    X=[s[0] for s in stops];C=np.array([hexc(s[1]) for s in stops]);t=key(m.v)[m.f];cc=np.stack([np.interp(t,X,C[:,i]) for i in range(3)],-1)
    if rng is not None: cc=cc*rng.uniform(1-j,1+j,len(m.f))[:,None,None]
    m.cc=np.clip(cc,0,1);return m
# Альфа вершин у заклинаний говорит, когда кусок появится (EmberBloom.shader, EmberGhost.shader):
# меньше половины — кусок выскакивает из земли, чем больше, тем позже; больше половины — побег растёт вдоль себя, .55 у корня, 1 на кончике.
# У прозрачных (огонь, духи, ветер) альфа просто место вдоль языка, серпа или струи, от 0 до 1.
RISE=lambda late:.02+.42*np.clip(late,0,1)
CREEP=lambda t:.55+.45*np.clip(t,0,1)
def put(s,m,al):
    """кладёт кусок в модель: al — альфа, одна на всех или по вершинам"""
    N=corner_normals(m.v,m.f,m.cr);al=np.broadcast_to(np.asarray(al,float),(len(m.v),));key={}
    for i,f in enumerate(m.f):
        q=[]
        for k,c in enumerate(f):
            col=m.fc[i] if m.cc is None else m.cc[i,k];kk=(c,*np.round(N[i,k]*40).astype(int),*np.round(col*160).astype(int))
            if kk not in key: key[kk]=len(s.v);s.v.append(m.v[c]);s.n.append(N[i,k]);s.c.append(np.clip(col,0,1));s.a.append(al[c])
            q.append(key[kk])
        s.t.append(q)
def hose(P,W,n=6,flat=1.,up=None):
    """трубка вдоль P без перекрутки: точки, треугольники и место каждой точки вдоль пути. up — куда смотрит широкая сторона плоской трубки"""
    P=np.array(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=unit(np.cross(T[0],V(.3,1,.2) if up is None else up(P[0])));v=[];K=len(P);a=np.arange(n)*2*np.pi/n
    for i in range(K):
        if up is None: u=unit(u-T[i]*(u@T[i]))
        else: u=unit(up(P[i])-T[i]*(up(P[i])@T[i]))
        w=np.cross(T[i],u);v.append(P[i]+max(W[i],1e-3)*(np.cos(a)[:,None]*u+flat*np.sin(a)[:,None]*w))
    v=np.vstack(v+[P[:1],P[-1:]]);f=[];A,B_=K*n,K*n+1
    for i in range(K-1):
        for j in range(n): p,q=i*n+j,i*n+(j+1)%n;f+=[[p,q,q+n],[p,q+n,p+n]]
    for j in range(n): q=(j+1)%n;f+=[[A,q,j],[B_,(K-1)*n+j,(K-1)*n+q]]
    t=np.r_[np.repeat(np.arange(K)/(K-1),n),0,1];return v,np.array(f),t
def ramp(m,stops,t,rng=None,j=.05,side=None):
    """цвет вдоль пути t; side — насколько разнятся соседние грани"""
    X=[q[0] for q in stops];C=np.array([hexc(q[1]) for q in stops]);tt=t[m.f];cc=np.stack([np.interp(tt,X,C[:,i]) for i in range(3)],-1)
    if rng is not None: cc=cc*rng.uniform(1-j,1+j,len(m.f))[:,None,None]
    m.cc=np.clip(cc,0,1);return m
def skin(v,f,crease): return solid(RG,v,f,0xFFFFFF,B,0,crease)
def leaf_(p,d,up,L,W):
    """листок с хребтом, виден с обеих сторон"""
    d=unit(d);x=unit(np.cross(d,up));u=np.cross(x,d);v=np.array([p,p+d*L*.45+x*W+u*L*.10,p+d*L,p+d*L*.45-x*W+u*L*.10,p+d*L*.5-u*L*.02,p+d*L*.45-u*L*.09]);f=[[0,1,4],[1,2,4],[2,3,4],[3,0,4],[1,0,5],[2,1,5],[3,2,5],[0,3,5]]
    mid=v.mean(0);f=[q if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@(u if i<4 else -u)>0 else q[::-1] for i,q in enumerate(f)];return np.array(v),f
def clod(rng,c,r,cols,seed,squash=.75):
    m=rock(RG,c,np.array([r,r*squash,r*.9])*rng.uniform(.8,1.2,3),cols[seed%len(cols)],B,seed,turn(rng.uniform(0,360)),j=.18,sub=0);m.cc=None;return m
SOIL=(0x5A4334,0x6E5440,0x463429,0x7D6249)
def thorn():
    """терновник: шесть побегов с шипами и листьями выползают из земли по кругу и обвивают врага, на концах цветы вереска"""
    s=S();rng=np.random.default_rng(2200)
    for k in range(6):
        big=k%2==0;a0=k*np.pi/3+rng.uniform(-.12,.12);way=1 if k%3 else -1;H=rng.uniform(1.0,1.14) if big else rng.uniform(.62,.74);K=14;P=[]
        for i in range(K):
            u=i/(K-1);w=min(u,.76);a=a0+way*(1.25 if big else 1.0)*w;r=1.0+.12*np.sin(w*np.pi*1.3)-.42*w**2;P.append(V(np.cos(a)*r,-.10+(H+.10)*w**.82/.76**.82,np.sin(a)*r)+V(rng.uniform(-.012,.012),0,rng.uniform(-.012,.012)))
        e=P[int(.76*(K-1))];g=unit(P[int(.76*(K-1))]-P[int(.76*(K-1))-1]);o=unit(-V(e[0],0,e[2]));cr=.15 if big else .11   # кончик закручен к врагу
        for i in range(int(.76*(K-1))+1,K): q=(i/(K-1)-.76)/.24*4.4;P[i]=e+g*np.sin(q)*cr*(1-.10*q)+(unit(o+V(0,.5,0)))*(1-np.cos(q))*cr*(1-.10*q)
        t=np.linspace(0,1,K);W=(.088 if big else .066)*(1-.80*t**1.25)*(1+.10*np.sin(t*31+k));v,f,tt=hose(P,W,5);m=ramp(skin(v,f,60),((0,0x33301C),(.16,0x2A5528),(.50,0x3D8232),(.82,0x6DB53E),(1,0xC6E87A)),tt);put(s,m,CREEP(tt))
        T=np.gradient(np.array(P),axis=0)
        for j in range(2,K-3,1 if big else 2):          # шипы по кругу вокруг побега
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*2.4),np.cos(j*2.4),.3)));p=P[j]+n*W[j]*.7;v,f,tt=hose([p-d*.02,p+n*(.150 if big else .11)+d*.05],[.036,.002],3);put(s,ramp(skin(v,f,10),((0,0x6E8A3C),(1,0xF4EFC4)),tt),CREEP(t[j]+.03))
        for j in ((3,6,8) if big else (3,6)):          # листья парами
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*1.7+k),.4,np.cos(j*1.7+k))))
            for g_ in(1,-1): v,f=leaf_(P[j]+n*g_*W[j]*.6,unit(n*g_+d*.55+V(0,.25,0)),V(0,1,0),rng.uniform(.17,.23),.062);m=skin(np.array(v),f,8);m.cc=None;m.fc[:]=hexc((0x4F9E38,0x6DBB45)[j%2]);m.fc[4:]*=.72;put(s,m,CREEP(t[j]+.06))
        for j in range(2):                               # цветы у кончика
            c=P[K-3-j*2]+V(0,.03,0);q0=rng.uniform(0,6)
            for q in range(5): e_=unit(V(np.cos(q0+q*1.2566),.55,np.sin(q0+q*1.2566)));v,f,tt=hose([c,c+e_*.055,c+e_*.115],[.010,.038,.003],3,.6);put(s,ramp(skin(v,f,10),((0,0xFFE9FF),(.4,0xD38BFF),(1,0x9A4FE0)),tt),CREEP(t[K-3-j*2]+.05))
        for j in range(3): b_=a0+rng.uniform(-.24,.24);r=rng.uniform(.88,1.16);put(s,clod(rng,V(np.cos(b_)*r,.015,np.sin(b_)*r),rng.uniform(.055,.10),SOIL,k*3+j),RISE(rng.uniform(0,.25)))
    return s.save('hit_thorn',1.)
def shard(c,ax,h,w,rng,cols,n=6):
    """кристалл: гранёный столбик, который к вершине сходится скошенным остриём; у каждой грани свой тон"""
    ax=unit(ax);x=unit(np.cross(ax,V(.2,.1,1)));y=np.cross(ax,x);q=rng.uniform(0,1);ph=np.arange(n)*2*np.pi/n+q;rad=w*rng.uniform(.82,1.18,n);R=np.cos(ph)[:,None]*x+np.sin(ph)[:,None]*y;lo=c-ax*.16+R*(rad*.80)[:,None];hi=c+R*rad[:,None]+ax*(h*(.60+.12*np.cos(ph+q))[:,None]);tip=c+ax*h+x*w*rng.uniform(-.3,.3)
    v=np.vstack([lo,hi,[tip]]);f=[]
    for i in range(n): j=(i+1)%n;f+=[[i,j,n+j],[i,n+j,n+i],[n+i,n+j,2*n]]
    mid=v.mean(0);f=[g if np.cross(v[g[1]]-v[g[0]],v[g[2]]-v[g[0]])@(v[g].mean(0)-mid)>0 else g[::-1] for g in f];m=solid(RG,v,f,0xFFFFFF,B,0,4);t=np.clip(((v-c)@ax)/h,0,1);X=[p[0] for p in cols];C=np.array([hexc(p[1]) for p in cols]);cc=np.stack([np.interp(t[m.f],X,C[:,i]) for i in range(3)],-1)
    tone=np.repeat(rng.uniform(.80,1.16,n),3);tone[2::3]*=1.10;m.cc=np.clip(cc*tone[:,None,None],0,1);return m
ICE_=((0,0x2A74C4),(.30,0x55B2F0),(.62,0xA6E2FF),(1,0xF7FDFF))
def ice():
    """ледяные иглы: семь друз выбивает из земли одну за другой по кругу, под ними звёзды инея"""
    s=S();rng=np.random.default_rng(2201);n=7
    for k in range(n):
        a=k*2*np.pi/n+rng.uniform(-.10,.10);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);c=d*rng.uniform(.76,.88);h=(1.12,.74,.96)[k%3]*rng.uniform(.92,1.08);late=k/n;put(s,shard(c,V(0,1,0)+d*rng.uniform(.30,.48)+t*rng.uniform(-.12,.12),h,rng.uniform(.115,.145),rng,ICE_),RISE(late))
        for g in(1,-1): put(s,shard(c+t*g*rng.uniform(.13,.18)+d*.05,V(0,1,0)+d*rng.uniform(.4,.7)+t*g*rng.uniform(.45,.75),h*rng.uniform(.42,.60),rng.uniform(.060,.082),rng,ICE_,5),RISE(late+.12))
        put(s,shard(c+d*.17,V(0,.75,0)+d,h*.36,.055,rng,ICE_,4),RISE(late+.2))
        for g in range(5):                              # иней звездой по земле
            q=a+(g-2)*.42;e=V(np.cos(q),0,np.sin(q));l=rng.uniform(.22,.42);b_=d*.86+V(0,.022,0);o=V(-e[2],0,e[0]);v=np.array([b_-o*.05,b_+e*l*.5-o*.035,b_+e*l,b_+e*l*.5+o*.035,b_+o*.05]);m=solid(RG,v,[[0,2,1],[0,3,2],[0,4,3]],0xDDF5FF,B,0,60);m.f=np.array([q_ if np.cross(v[q_[1]]-v[q_[0]],v[q_[2]]-v[q_[0]])[1]>0 else q_[::-1] for q_ in m.f]);put(s,m,CREEP(np.array([0,.5,1,.5,0])*.8))
    return s.save('hit_ice',1.)
def tonguelet(s,rng,c,ax,h,w,late,cols,K=9,n=8):
    """язык пламени: пузатая трубка, которую шейдер рвёт на лоскуты; альфа растёт к кончику"""
    ax=unit(ax);sd=unit(np.cross(ax,V(rng.uniform(-1,1),.2,rng.uniform(-1,1))));t=np.linspace(0,1,K);P=[c+ax*h*q+sd*w*.55*np.sin(q*4.2+late*6)*q for q in t];W=w*np.interp(t,(0,.12,.32,.55,.8,1),(.62,.96,1.,.78,.40,.04));v,f,tt=hose(P,W,n);put(s,ramp(skin(v,f,89),cols,tt),np.clip(tt*.98+.01,0,1))
FL=((0,0xFFC24A),(.35,0xFF9A2A),(.7,0xFF6A18),(1,0xF2420E))
def flame():
    """огонь: языки по кругу и один большой посередине, живым его делает EmberGhost.shader"""
    s=S();rng=np.random.default_rng(2202);tonguelet(s,rng,V(0,0,0),V(.05,1,0),1.55,.40,0,FL)
    for k in range(7): a=k*2*np.pi/7+rng.uniform(-.15,.15);d=V(np.cos(a),0,np.sin(a));tonguelet(s,rng,d*.62,V(0,1,0)+d*rng.uniform(.10,.30),rng.uniform(.85,1.25),rng.uniform(.24,.32),k/7,FL)
    return s.save('hit_flame',1.)
def sickle(s,a0,span,y0,y1,r0,r1,wide,cols,K=18,thin=.5,lean=.35):
    """полоса по дуге вокруг врага: серп или струя ветра"""
    t=np.linspace(0,1,K);P=[V(np.cos(a0+span*q)*(r0+(r1-r0)*q),y0+(y1-y0)*q,np.sin(a0+span*q)*(r0+(r1-r0)*q)) for q in t];W=wide*np.interp(t,(0,.2,.62,.86,1),(.04,.42,1.,.70,.03));v,f,tt=hose(P,W,6,thin,lambda p:unit(V(p[0]*lean,1,p[2]*lean)));put(s,ramp(skin(v,f,89),cols,tt),tt)
def soul():
    """призрачные серпы: три прозрачных лезвия проносятся по кругу, поднимаясь, между ними огоньки душ"""
    s=S();rng=np.random.default_rng(2203);C=((0,0x5A34E0),(.45,0x2FB4D0),(1,0x9CFFEA))
    for k in range(3): sickle(s,k*2*np.pi/3,2.5,.16,1.05,.98,.80,.135,C,16)
    for k in range(3): sickle(s,k*2*np.pi/3+.9,1.9,.10,.62,.70,.95,.065,C,10)
    return s.save('hit_soul',1.)
def swirl():
    """вихрь: струи ветра закручены вокруг врага, широкие внизу и тонкие наверху"""
    s=S();rng=np.random.default_rng(2205);C=((0,0x6FB4EE),(.5,0xA8DAFF),(1,0xF2FBFF))
    for k in range(4): sickle(s,k*np.pi/2,3.9,.10,1.10,.66,1.02,.15,C,17,.30,.2)
    for k in range(4): sickle(s,k*np.pi/2+.7,2.6,.05,.42,.95,1.18,.07,C,11,.30,.2)
    return s.save('hit_swirl',1.)
EARTH=((0,0x382A23),(.40,0x5C4738),(.74,0x7C644D),(1,0xA08866))
def fang(rng,c,d,t,h,w,lean=(.38,.62),cols=EARTH):
    """клык земли: грубый камень, который сужается кверху и смотрит в сторону d"""
    q=trimesh.creation.icosphere(subdivisions=1).vertices.copy();q=np.sign(q)*np.abs(q)**.8;q*=1+(rng.random((len(q),1))-.5)*.34;y=(q[:,1]+1)/2;q[:,[0,2]]*=(1.12-.72*np.clip(y,0,1.1))[:,None];q=trimesh.convex.convex_hull(q);F=q.faces;q=q.vertices;y=np.clip((q[:,1]+1)/2,0,1);o=unit(V(0,1,0)+d*rng.uniform(*lean)+t*rng.uniform(-.2,.2));x=unit(np.cross(o,d));z=np.cross(x,o)
    v=c-V(0,.12,0)+(q[:,1:2]+1)/2*(h+.12)*o+q[:,:1]*w*x+q[:,2:]*w*.72*z;return ramp(solid(RG,v,F,0xFFFFFF,B,0,8),cols,y,rng,.12)
def rocks():
    """вздыбленная земля: плиты встают одна за другой, между ними комья, от врага бегут трещины"""
    s=S();rng=np.random.default_rng(2204);n=8
    for k in range(n):
        a=k*2*np.pi/n+rng.uniform(-.12,.12);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);h=rng.uniform(.78,.98) if k%2 else rng.uniform(.46,.60);w=rng.uniform(.20,.27) if k%2 else rng.uniform(.22,.30)
        late=k/n*.8;P_=[(0,0,1.,h,w)]+([(rng.choice((-1,1))*.16,.05,.6,h*.55,w*.62)] if k%2 else [])   # клык земли и обломок у его бока
        for sx,sd,_,hh,ww in P_:
            put(s,fang(rng,d*(rng.uniform(.72,.82)+sd)+t*sx,d,t,hh,ww),RISE(late+(.1 if sx else 0)))
        for j in range(3): q=a+rng.uniform(-.34,.34);r=rng.uniform(.62,1.22);put(s,clod(rng,V(np.cos(q)*r,.03,np.sin(q)*r),rng.uniform(.05,.115),(0x7C6552,0x5E4A3B,0x96805F,0x4A3A30),k*3+j,.8),RISE(rng.uniform(0,.7)))
        q=a+.39;p=V(np.cos(q),0,np.sin(q))*.42+V(0,.018,0);Q=[p];l=5   # трещина: ломаная от врага наружу, к концу сходит на нет
        for j in range(l): q+=rng.uniform(-.55,.55)*.6;q+=(a+.39-q)*.5;Q.append(Q[-1]+V(np.cos(q),0,np.sin(q))*rng.uniform(.18,.24))
        v=[];f=[]
        for j,p in enumerate(Q): g=unit((Q[min(j+1,l)]-Q[max(j-1,0)]));o_=V(-g[2],0,g[0])*.045*(1-j/l)+V(1,0,1)*1e-4;v+=[p-o_,p+o_]
        for j in range(l): f+=[[2*j,2*j+1,2*j+3],[2*j,2*j+3,2*j+2]]
        v=np.array(v);f=[g if np.cross(v[g[1]]-v[g[0]],v[g[2]]-v[g[0]])[1]>0 else g[::-1] for g in f];put(s,solid(RG,v,f,0x2A1F1B,B,0,60),CREEP(np.repeat(np.linspace(0,1,l+1),2)))
    return s.save('hit_rock',1.)
# ---------- большие приёмы ----------
def spread(n,lo,hi):
    """n мест на кольце от lo до hi: золотой угол кладёт их ровно и без рядов"""
    for i in range(n): a=i*2.39996;yield i,a,np.sqrt(lo*lo+(hi*hi-lo*lo)*(i+.5)/n)
def field(name,n,lo,hi,h,seed):
    """ледяное поле: друзы бегут от середины наружу"""
    s=S();rng=np.random.default_rng(seed)
    for i,a,far in spread(n,lo,hi):
        d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);c=d*far;late=(far-lo)/(hi-lo)*.75+rng.uniform(0,.12);H=h*rng.uniform(.66,1.12);put(s,shard(c,V(0,1,0)+d*rng.uniform(.12,.40)+t*rng.uniform(-.2,.2),H,rng.uniform(.13,.19),rng,ICE_),RISE(late))
        g=rng.choice((-1,1));put(s,shard(c+t*g*.19+d*.06,V(0,1,0)+d*rng.uniform(.3,.6)+t*g*rng.uniform(.4,.7),H*rng.uniform(.40,.58),rng.uniform(.075,.10),rng,ICE_,5),RISE(late+.1))
        if i%2: put(s,shard(c-t*g*.17+d*.12,V(0,1,0)+d*rng.uniform(.5,.8)-t*g*.6,H*.36,.07,rng,ICE_,4),RISE(late+.16))
        for q in range(3): u=rng.uniform(0,6.28);e=V(np.cos(u),0,np.sin(u));l=rng.uniform(.30,.52);b_=c+V(0,.022,0);o=V(-e[2],0,e[0]);v=np.array([b_-o*.06,b_+e*l*.5-o*.04,b_+e*l,b_+e*l*.5+o*.04,b_+o*.06]);m=solid(RG,v,[q_ if np.cross(v[q_[1]]-v[q_[0]],v[q_[2]]-v[q_[0]])[1]>0 else q_[::-1] for q_ in([0,2,1],[0,3,2],[0,4,3])],0xDDF5FF,B,0,60);put(s,m,CREEP(np.array([0,.5,1,.5,0])*.7+.1))
    return s.save(name,1.)
def big_ring(): return field('big_ring',34,3.6,7.4,1.18,2210)
def big_frost(): return field('big_frost',20,.5,3.,1.0,2211)
def big_roots():
    """клубок корней: толстые плети вылезают из земли, гнутся к середине и закручиваются, на них шипы, мох и молодые листья"""
    s=S();rng=np.random.default_rng(2212)
    for i in range(13):
        h=rng.random();a=i*2.39996;inner=i<4;far=.8+h*.5 if inner else 1.9+h*1.1;H=(1.55 if inner else 1.2)*(.8+.5*h);K=13;e=V(np.cos(a),0,np.sin(a));side=V(-e[2],0,e[0])*rng.choice((-1,1));P=[]
        for k in range(K): u=k/(K-1);P.append(e*(far*(1-.42*u**1.6))+side*(.55*np.sin(u*2.6)*(.6+h*.6))+V(0,-.16+(H+.16)*np.sin(min(1,u*1.18)*np.pi/2)**.9-.30*max(0,u-.72)/.28*(u>.72),0)+V(*rng.uniform(-.03,.03,3)))
        t=np.linspace(0,1,K);W=(.20 if inner else .165)*(1-.86*t**1.2)*(1+.12*np.sin(t*19+i));v,f,tt=hose(P,W,6);put(s,ramp(skin(v,f,48),((0,0x3A2619),(.3,0x64422A),(.7,0x94683C),(1,0xC9A05C)),tt,rng,.05),CREEP(tt));T=np.gradient(np.array(P),axis=0)
        for j in range(2,K-3,2):
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j*2.4),np.cos(j*2.4),.3)));p=P[j]+n*W[j]*.7;v,f,tt=hose([p-d*.03,p+n*.22+d*.06],[.052,.003],4);put(s,ramp(skin(v,f,10),((0,0x7A5530),(1,0xE8D6A0)),tt),CREEP(t[j]+.03))
        for j in(3,6,9):
            d=unit(T[j]);n=unit(np.cross(d,V(np.sin(j+i),.4,np.cos(j+i))))
            for g in(1,-1): v,f=leaf_(P[j]+n*g*W[j]*.6,unit(n*g+d*.5+V(0,.3,0)),V(0,1,0),rng.uniform(.26,.36),.10);m=skin(np.array(v),f,8);m.fc[:]=hexc((0x5FA83A,0x86C94C)[j%2]);m.fc[4:]*=.7;put(s,m,CREEP(t[j]+.06))
        for j in range(4): q=a+rng.uniform(-.16,.16);r=far+rng.uniform(-.25,.30);put(s,clod(rng,V(np.cos(q)*r,.02,np.sin(q)*r),rng.uniform(.09,.18),SOIL,i*4+j),RISE(rng.uniform(0,.3)))
    return s.save('big_roots',1.)
def big_stones():
    """каменный венец вокруг удара молота: клыки смотрят наружу"""
    s=S();rng=np.random.default_rng(2213)
    for i,a,far in spread(20,2.2,3.7):
        d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);late=(far-2.2)/1.5*.7+rng.uniform(0,.1);put(s,fang(rng,d*far,d,t,rng.uniform(.62,1.08),rng.uniform(.26,.38),(.3,.75)),RISE(late))
        for j in range(2): q=a+rng.uniform(-.16,.16);r=far+rng.uniform(-.4,.45);put(s,clod(rng,V(np.cos(q)*r,.03,np.sin(q)*r),rng.uniform(.08,.17),(0x7C6552,0x5E4A3B,0x96805F,0x4A3A30),i*2+j,.8),RISE(late+.15))
    return s.save('big_stones',1.)
def big_crag():
    """кусок каменной гряды: из таких складывается трещина голема. Вдоль z от -.8 до .8"""
    s=S();rng=np.random.default_rng(2214);X=V(1,0,0);Z=V(0,0,1)
    for i in range(6): sd=-1 if i%2 else 1;z=-.68+i*.27;put(s,fang(rng,X*sd*rng.uniform(.10,.40)+Z*z,unit(X*sd+Z*.4),Z,rng.uniform(.62,1.12),rng.uniform(.20,.30),(.15,.5)),RISE(i/6*.7))
    for i in range(9): z=rng.uniform(-.8,.8);put(s,clod(rng,X*rng.uniform(-.75,.75)+Z*z+V(0,.03,0),rng.uniform(.07,.16),(0x7C6552,0x5E4A3B,0x96805F,0x4A3A30),i,.8),RISE((z+.8)/1.6*.8))
    return s.save('big_crag',1.)
def slab_(rng,a,da,r0,r1,lift,hot):
    """плита вздыбленной земли: сектор кольца от r0 до r1, внутренний край ушёл вниз, наружный задран; изломы тёмные, у ямы раскалённые"""
    n=5;th=rng.uniform(.13,.19);q0=np.linspace(a-da*rng.uniform(.62,.9),a+da*rng.uniform(.62,.9),n-2);q1=np.linspace(a+da*rng.uniform(.8,1.),a-da*rng.uniform(.8,1.),n-1)
    P=[(q,r0*rng.uniform(.92,1.08)) for q in q0]+[(q,r1*rng.uniform(.88,1.10)) for q in q1];m_=len(P);tw=rng.uniform(-.16,.16);y=lambda q,r:-.05+lift*np.clip((r-r0)/(r1-r0),0,1.2)**1.15+tw*(q-a)*r
    top=[V(np.cos(q)*r,y(q,r)+rng.uniform(-.015,.015),np.sin(q)*r) for q,r in P];mid=np.mean(top,0)+V(0,.045,0);low=[p*V(.94,1,.94)+V(0,-th,0)-V(np.cos(a),0,np.sin(a))*lift*.22 for p in top];v=np.array(top+low+[mid,np.mean(low,0)]);f=[];col=[]
    for i in range(m_):
        j=(i+1)%m_;f+=[[i,2*m_,j],[i,j,m_+j],[i,m_+j,m_+i],[m_+i,m_+j,2*m_+1]];k=rng.uniform(.90,1.10);E_=[0x75604A,0x695541,0x816B53][i%3];inner=i<n-2 and hot
        col+=[(E_,k),(0x4C392C,k),(0x4C392C,k),(0x3A2A21,1)] if not inner else [(E_,k),(0x6E4028,1),(0xFF7A22,1),(0xFF5A14,1)]
    c=v.mean(0);f=[q if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@(v[q].mean(0)-c)>0 else q[::-1] for q in f];m=solid(RG,v,f,0xFFFFFF,B,0,20);m.fc=np.clip(np.array([hexc(x)*k for x,k in col]),0,1);m.cc=None;return m
def crater(name,rings,seed,crumbs):
    """яма от кулака: кольца плит встают от середины наружу, между ними комья. rings: (сколько, от, до, высота, раскалены ли)"""
    s=S();rng=np.random.default_rng(seed);far=max(r[2] for r in rings)
    for k,(n,r0,r1,h,hot) in enumerate(rings):
        o=rng.uniform(0,6.28)
        for i in range(n): a=o+(i+rng.uniform(-.12,.12))*2*np.pi/n;w=rng.uniform(.82,1.18);put(s,slab_(rng,a,np.pi/n*rng.uniform(.80,.95),r0*w**.5,r1*w,h*rng.uniform(.65,1.25),hot),RISE(k/len(rings)*.62+rng.uniform(0,.16)))
    for i in range(crumbs): q=i*2.39996;r=far*rng.uniform(.35,1.18);put(s,clod(rng,V(np.cos(q)*r,.03,np.sin(q)*r),rng.uniform(.05,.13)*(.75+.25*far),(0x7C6552,0x5E4A3B,0x96805F,0x4A3A30),i,.8),RISE(rng.uniform(.1,.8)))
    return s.save(name,1.)
def big_dent(): return crater('big_dent',[(7,.42,1.12,.50,True)],2260,12)
def big_quake(): return crater('big_quake',[(8,.80,1.72,.62,True),(12,1.92,2.85,.60,False)],2261,30)
def big_star():
    """упавшая звезда: раскалённое ядро, на нём корка из плит, между ними светится жар"""
    s=S();rng=np.random.default_rng(2215);q=trimesh.creation.icosphere(subdivisions=1);v=q.vertices*(1+(rng.random((len(q.vertices),1))-.5)*.30)*V(.86,.86,1.05);m=solid(RG,v*.86,q.faces,0xFFFFFF,B,0,89);m.cc=np.broadcast_to(hexc(0xFFB23A),(len(m.f),3,3)).copy();m.em[:]=1;s.mesh([m],0)
    for k,f in enumerate(q.faces):
        T=v[f];c=T.mean(0);k0=.80+rng.uniform(-.10,.06);up=1+rng.uniform(0,.14);O=(c+(T-c)*k0)*up;I=(c+(T-c)*k0)*.80;vv=np.vstack([O,I]);ff=[[0,1,2]]
        for j in range(3): n=(j+1)%3;ff+=[[j,j+3,n+3],[j,n+3,n]]
        m=solid(RG,vv,ff,(0x46332E,0x5A4038,0x35272A,0x6B4A3C)[int(rng.integers(4))],B,0,8);m.cc=None;s.mesh([m],0)
    return s.save('big_star',1.)
def big_comet():
    """огонь вокруг звезды: летит носом к +z, языки обнимают её и сходятся сзади длинным хвостом"""
    s=S();rng=np.random.default_rng(2216);C=((0,0xFFE08A),(.25,0xFFB23A),(.6,0xFF7A1E),(1,0xE83A0C))
    for k in range(9):
        a=k*2*np.pi/9+rng.uniform(-.12,.12);d=V(np.cos(a),np.sin(a),0);L=rng.uniform(2.2,3.6);K=11;t=np.linspace(0,1,K);z=.80-(L+.80)*t;w=np.interp(t,(0,.14,.32,.6,1),(.16,.72,.98,.66,.10));P=[d*w[i]+V(0,0,z[i])+V(-d[1],d[0],0)*.35*np.sin(t[i]*3+k)*t[i] for i in range(K)];v,f,tt=hose(P,.46*np.interp(t,(0,.15,.4,.75,1),(.30,.85,1.,.62,.05)),6);put(s,ramp(skin(v,f,89),C,tt),np.clip(tt*.98,0,1))
    K=9;t=np.linspace(0,1,K);v,f,tt=hose([V(.12*np.sin(q*5),.1*np.cos(q*4),.2-4.6*q) for q in t],.86*np.interp(t,(0,.2,.5,.8,1),(.7,1.,.72,.36,.03)),8);put(s,ramp(skin(v,f,89),C,tt),np.clip(tt*.98,0,1))
    return s.save('big_comet',1.)
def soul_wisp():
    """душа: синий огонёк, живым его делает EmberGhost.shader"""
    s=S();rng=np.random.default_rng(2217);C=((0,0xC8F6FF),(.3,0x6FD8FF),(.7,0x2FA0F0),(1,0x2A62D8));tonguelet(s,rng,V(0,-.32,0),V(.06,1,.03),1.15,.30,0,C)
    for k in range(4): a=k*np.pi/2+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));tonguelet(s,rng,d*.17+V(0,-.30,0),V(0,1,0)+d*rng.uniform(.10,.25),rng.uniform(.50,.72),rng.uniform(.14,.18),k/4,C)
    return s.save('soul_wisp',1.)
def blaze_(s,rng,c,h,w,n=3,wind=.0):
    """живой огонь в чаше: большой язык и несколько малых вокруг"""
    C=((0,0xFFD25A),(.30,0xFFA22E),(.68,0xFF6A18),(1,0xE8400E));tonguelet(s,rng,V(*c),V(.04+wind,1,.03),h,w,0,C,7,7)
    for k in range(n): a=k*2*np.pi/n+rng.uniform(-.3,.3);d=V(np.cos(a),0,np.sin(a));tonguelet(s,rng,V(*c)+d*w*.62-V(0,h*.03,0),V(wind,1,0)+d*rng.uniform(.10,.30),h*rng.uniform(.48,.70),w*rng.uniform(.48,.62),k/n,C,6,6)
def fire_bridge():
    """огонь в четырёх чашах моста через лаву (scorch.py bridge)"""
    s=S();rng=np.random.default_rng(2230)
    for sg in(-1,1):
        for z in(-2.72,2.72): blaze_(s,rng,(sg*1.76,.98,z),.78,.20)
    return s.save('fire_bridge',1.)
def fire_pole():
    """огонь на шесте знамени огнепоклонников (bandits.py standard)"""
    s=S();blaze_(s,np.random.default_rng(2231),(0,3.02,0),.74,.17);return s.save('fire_pole',1.)
def fire_forge():
    """огонь в горне кузни (fire.py forge)"""
    s=S();rng=np.random.default_rng(2232)
    for x in(-.16,.06,.24): blaze_(s,rng,(x,.60,.10),.42,.12,2)
    return s.save('fire_forge',1.)
def fire_kiln():
    """огонь в жерле плавильни (scorch.py kiln)"""
    s=S();rng=np.random.default_rng(2233)
    for x in(-.18,.02,.20): blaze_(s,rng,(x,.16,1.02),.56-.4*abs(x),.13,2)
    return s.save('fire_kiln',1.)
def cut_():
    s=S();N=9;v=[];f=[]                      # тонкий ромб в сечении: острый с концов, самый широкий у трети
    for j in range(N): t=j/(N-1);x=-1+2*t;w=.092*np.sin(np.pi*t**.75)**1.3+.001;y=.16*(1-x*x);v+=[V(x,y+w,0),V(x,y,w*.45),V(x,y-w*.7,0),V(x,y,-w*.45)]
    for j in range(N-1):
        for q in range(4): a,b=j*4+q,j*4+(q+1)%4;f+=[[a,b,b+4],[a,b+4,a+4]]
    m=solid(RG,np.array(v),f,0xFFFFFF,B,0,30);m.em[:]=1;s.mesh([m],0);return s.save('hit_cut',1.)
def blade_(p,q,w,bow,N=8,th=.45):
    """заострённый с обоих концов росчерк от p к q, выгнутый на bow; лежит в плоскости xy"""
    p,q=np.array(p,float),np.array(q,float);d=(q-p)/np.linalg.norm(q-p);n=np.array([-d[1],d[0],0]);v=[];f=[];Z=V(0,0,1)
    for j in range(N): t=j/(N-1);c=p+(q-p)*t+n*bow*4*t*(1-t);k=w*np.sin(np.pi*t**.8)**1.2+.001;v+=[c+n*k,c+Z*k*th,c-n*k*.75,c-Z*k*th]
    for j in range(N-1):
        for r in range(4): a,b=j*4+r,j*4+(r+1)%4;f+=[[a,b,b+4],[a,b+4,a+4]]
    return np.array(v),f
def flat_(bits):
    s=S();ms=[]
    for v,f in bits: m=solid(RG,v,f,0xFFFFFF,B,0,30);m.em[:]=1;ms.append(m)
    s.mesh(ms,0);return s
def claw():
    return flat_([blade_((-.86+.10*abs(k),.40*k,0),(.86-.16*abs(k),.40*k-.06,0),.085-.012*abs(k),.13) for k in(-1,0,1)]).save('hit_claw',1.)
def fangs():
    """верхняя челюсть остриями вниз: дуга дёсен и четыре клыка, крайние длинные и загнуты внутрь. Нижняя — та же, повёрнутая на пол-оборота"""
    b=[blade_((-.70,.02,0),(.70,.02,0),.036,.27,10)]
    for x,h,w,l in((-.58,.60,.085,.16),(-.20,.30,.065,.04),(.20,.30,.065,-.04),(.58,.60,.085,-.16)):
        y=-.04+.34*(1-(x/.80)**2)-.01;P=[V(x-w,y,0),V(x,y+.03,w*.8),V(x+w,y,0),V(x,y+.03,-w*.8)];m=V(l*.25,-h*.55,0);M=[p*V(1,1,.62)+m+V((x-p[0])*.36,0,0) for p in P]
        v=np.array(P+M+[V(x+l,y-h,0)]);f=[]
        for r in range(4): c=(r+1)%4;f+=[[c,r,r+4],[c,r+4,c+4],[c+4,r+4,8]]
        b.append((v,f+[[0,1,2],[0,2,3]]))
    return flat_(b).save('hit_fangs',1.)
def horn():
    rng=np.random.default_rng(2207);b=[]
    for k in range(9):
        a=k*2*np.pi/9+rng.uniform(-.12,.12);d=V(np.cos(a),np.sin(a),0);r=1. if k%2==0 else rng.uniform(.55,.72);b.append(blade_(d*.20,d*r,.075 if k%2==0 else .055,0,5))
    return flat_(b).save('hit_horn',1.)
def bud():
    """снаряд Вереска: светлое семя в спирали колючих листьев, позади лепестки"""
    s=S();rng=np.random.default_rng(2206);Z=V(0,0,1);seed=rod(RG,[-Z*.10,Z*.06,Z*.22,Z*.36],[.06,.160,.125,.004],0xFFFFFF,B,6,crease=10);ms=[lit_(grad(seed,((-.1,0x5CE070),(.15,0xB8FF90),(.36,0xF6FFE0)),lambda v:v[:,2],rng),1.)]
    for k in range(6):
        a=k*np.pi/3;d=V(np.cos(a),np.sin(a),0);t=V(-np.sin(a),np.cos(a),0);P=[-Z*.12+d*.06,Z*.02+d*.20+t*.05,-Z*.10+d*.30+t*.14,-Z*.34+d*.30+t*.26];ms.append(lit_(grad(rod(RG,P,[.03,.062,.045,.003],0xFFFFFF,B,4,crease=10),((-.34,0x2FA84A),(.05,0x9CF26A)),lambda v:v[:,2],rng),.7))
    for k in range(4): a=k*np.pi/2+.5;d=V(np.cos(a),np.sin(a),0);p=-Z*(.34+.07*(k%2))+d*.12;ms.append(lit_(rod(RG,[p,p-Z*.07+d*.03,p-Z*.16+d*.02],[.006,.045,.003],(0xD07BFF,0xF0A8FF)[k%2],B,4,crease=8),.9))
    s.mesh(ms,.1);return s.save('shot_veresk')
# ---------- приёмы боссов ----------
BONE_=((0,0x6B5238),(.16,0xB39A6E),(.45,0xE9DEC0),(1,0xFBF5E2))
def bone_(s,a,b,r,al,rng,cols=BONE_,flat=1.,knob=1.55,n=5,bow=None):
    """косточка: тонкая в середине, с шишками на концах"""
    a,b=np.array(a,float),np.array(b,float);t=np.array([0,.12,.30,.72,.90,1]) if n>4 else np.array([0,.17,.42,.86,1]);W=r*(np.interp(t,(0,.12,.30,.72,.90,1),(.75,knob,.94,.90,knob*.94,.7)) if n>4 else np.array([.8,knob,.82,knob*.92,.7]));P=a+(b-a)*t[:,None]
    if bow is not None: P=P+np.asarray(bow)*np.sin(t*np.pi)[:,None]
    v,f,tt=hose(P,W,n,flat);put(s,ramp(skin(v,f,58),cols,tt,rng,.04),al)
def hand_(s,rng,foot,lean,face,L,al,curl,way):
    """костяная рука вылезла по локоть: две кости предплечья, запястье, ладонь веером и скрюченные пальцы. lean — куда тянется, face — куда загребает"""
    up=unit(lean);face=unit(face-up*(face@up));sd=np.cross(up,face)*way;q=lambda x,y,z:foot+(sd*x+up*y+face*z)*L
    bone_(s,q(-.075,-.25,0),q(-.055,.60,0),.052*L,al,rng,bow=-sd*.02*L);bone_(s,q(.085,-.25,.02),q(.060,.60,.01),.042*L,al,rng,((0,0x5E4730),(.2,0xA38A60),(.5,0xD9CBA6),(1,0xF0E6CA)),bow=sd*.035*L)
    for x,y,r in((-.07,.655,.058),(.02,.668,.062),(.085,.650,.050)): put(s,clod(rng,q(x,y,.012),r*L,(0xE6D9B8,0xD8C9A2,0xF0E7CC),int(x*99)+9,.9),al)
    for g in range(4):                                   # пясть и три фаланги; указательный и мизинец расходятся в стороны
        x=(g-1.5);root=q(x*.044,.70,.01);kn=q(x*.088,.93-abs(x)*.022,.03);bone_(s,root,kn,.034*L,al,rng,((0,0xCDBB92),(.5,0xEFE5C9),(1,0xFBF5E2)),n=4)
        bend=curl*(.75+.18*g*rng.uniform(.8,1.2));ang=.18;p=kn;fan=unit(sd*x*.26+up)
        for j,(l,r) in enumerate(((.185,.031),(.135,.027),(.115,.024))):
            ang+=bend*(.55,1.0,.85)[j];d=fan*np.cos(ang)+face*np.sin(ang);e=p+d*l*(1-.10*abs(x-.4))*L
            if j<2: bone_(s,p,e,r*L,al,rng,((0,0xE0D3AE),(1,0xF9F2DC)),n=4)
            else: v,f,tt=hose([p,p+(e-p)*.18,p+(e-p)*.6,e],np.array([.9,1.35,.85,.08])*r*L,4);put(s,ramp(skin(v,f,40),((0,0xEFE5C9),(.45,0xD9C79A),(1,0x4C3B33)),tt),al)
            p=e
    p=q(.075,.70,.02);k=q(.185,.83,.085);bone_(s,p,k,.034*L,al,rng,((0,0xCDBB92),(1,0xF4EBD0)),n=4);d=unit(sd*.35+up*.75+face*(.55+curl*.4));e=k+d*.14*L;bone_(s,k,e,.030*L,al,rng,((0,0xE0D3AE),(1,0xF9F2DC)),n=4);d=unit(up*.55-sd*.25+face*(.8+curl*.4));f_=e+d*.11*L;v,f,tt=hose([e,e+(f_-e)*.2,e+(f_-e)*.6,f_],np.array([.9,1.35,.85,.08])*.026*L,4);put(s,ramp(skin(v,f,40),((0,0xEFE5C9),(.45,0xD9C79A),(1,0x4C3B33)),tt),al)
    # Лохмотья истлевшего рукава: рваные языки вокруг предплечья
    m=7;y1=rng.uniform(.36,.46);C=(0x4B5A54,0x3A4744,0x5F6E60);R_=.135
    for j in range(m):
        a0,a1=j*2*np.pi/m,(j+1)*2*np.pi/m;h=lambda a,y,r:q(np.cos(a)*r,y,np.sin(a)*r*.85);am=(a0+a1)/2+rng.uniform(-.1,.1);yl=y1-rng.uniform(.20,.42)
        v=np.array([h(a0,y1+.02*np.sin(j*2.1),R_*.86),h(a1,y1+.02*np.sin((j+1)%m*2.1),R_*.86),h(a1,y1-.13,R_*1.10),h(a0,y1-.13,R_*1.10),h(am,yl,R_*1.34)]);c=v.mean(0);ax=q(0,y1-.1,0);F=[]
        for t in([0,1,2],[0,2,3],[3,2,4]): w=t if np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])@(c-ax)>0 else t[::-1];F+=[w,w[::-1]]
        m_=skin(v,F,12);m_.cc=None;m_.fc[:]=hexc(C[j%3]);m_.fc[1::2]*=.55;put(s,m_,al)
def hands_(name,seed):
    """руки мертвецов: одна большая в середине, три вокруг лезут вразнобой и загребают к середине; у корней взрытая земля"""
    s=S();rng=np.random.default_rng(seed);n=3
    for i in range(n+1):
        mid=i==n;a=i*2*np.pi/n+rng.uniform(-.3,.3);d=V(np.cos(a),0,np.sin(a));t=V(-d[2],0,d[0]);r=0.02 if mid else rng.uniform(.60,.76);L=1.08 if mid else rng.uniform(.74,.94);c=d*r;al=RISE(.10 if mid else rng.uniform(.0,.75))
        hand_(s,rng,c,V(0,1,0)+(d*.10 if mid else d*rng.uniform(.05,.20)+t*rng.uniform(-.22,.22)),(d if mid else -d)+t*rng.uniform(-.5,.5),L,al,rng.uniform(.42,.78),1 if rng.random()<.5 else -1)
        for j in range(6 if mid else 5): q=rng.uniform(0,6.28);g=rng.uniform(.13,.26)*L;put(s,clod(rng,c+V(np.cos(q)*g,.015,np.sin(q)*g),rng.uniform(.045,.105),(0x4E3D30,0x3A2C24,0x655040,0x2E2420),i*6+j,.8),al)
    return s.save(name,1.)
def big_hands0(): return hands_('big_hands0',2221)
def big_hands1(): return hands_('big_hands1',2226)
MOON_=((0,0x3E5CC0),(.28,0x7FA2F4),(.62,0xC6D8FF),(1,0xFFFFFF))
def gem_(c,ax,h,w,rng,cols,n=6):
    """кристалл с двумя остриями: нижнее длинное, им он втыкается"""
    ax=unit(ax);x=unit(np.cross(ax,V(.2,.1,1)));y=np.cross(ax,x);ph=np.arange(n)*2*np.pi/n+rng.uniform(0,1);R=np.cos(ph)[:,None]*x+np.sin(ph)[:,None]*y;rad=w*rng.uniform(.84,1.16,n);lo=c+ax*(h*(.46+.05*np.cos(ph*2))[:,None])+R*rad[:,None];hi=c+ax*(h*(.74+.05*np.sin(ph*2))[:,None])+R*(rad*.90)[:,None];v=np.vstack([[c],lo,hi,[c+ax*h+x*w*.2]]);f=[]
    for i in range(n): j=(i+1)%n;f+=[[0,1+i,1+j],[1+i,1+n+i,1+n+j],[1+i,1+n+j,1+j],[1+n+i,1+2*n,1+n+j]]
    mid=c+ax*h*.55;f=[g if np.cross(v[g[1]]-v[g[0]],v[g[2]]-v[g[0]])@(v[g].mean(0)-mid)>0 else g[::-1] for g in f];m=solid(RG,v,f,0xFFFFFF,B,0,4);t=np.clip(((v-c)@ax)/h,0,1);X=[p[0] for p in cols];C=np.array([hexc(p[1]) for p in cols]);cc=np.stack([np.interp(t[m.f],X,C[:,i]) for i in range(3)],-1);tone=np.repeat(rng.uniform(.78,1.18,n),4);tone[3::4]*=1.1;m.cc=np.clip(cc*tone[:,None,None],0,1);return m
def falling(name,cols,seed,ahead=0):
    """осколок, который падает остриём вниз: большой кристалл, к нему приросли три малых"""
    s=S();rng=np.random.default_rng(seed);ms=[gem_(V(0,0,0),V(0,1,0),1.45,.27,rng,cols)]
    for k in range(3): a=k*2.1+.4;d=V(np.cos(a),0,np.sin(a));ms.append(gem_(V(0,.42+.10*k,0)+d*.08,V(0,1,0)+d*rng.uniform(.45,.75),.62-.08*k,.105,rng,cols,5))
    for m in ms:
        m.em[:]=.42
        if ahead: m.v=np.c_[m.v[:,0],m.v[:,2],ahead-m.v[:,1]]   # летит носом к +z, как все снаряды
    s.mesh(ms,0);return s.save(name,1.)
def shot_moon(): return falling('shot_moon',MOON_,2230)
def shot_hail(): return falling('shot_hail',ICE_,2231,.5)
def big_moon():
    """упавшие лунные осколки торчат из земли кустом, вокруг лучами легла лунная пыль"""
    s=S();rng=np.random.default_rng(2232);put(s,shard(V(0,0,0),V(.10,1,.06),1.28,.25,rng,MOON_),RISE(0))
    for k in range(6):
        a=k*np.pi/3+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));big=k%2==0;put(s,shard(d*(.26 if big else .40),V(0,1,0)+d*rng.uniform(.45,.85),(.86 if big else .48)*rng.uniform(.9,1.1),.155 if big else .095,rng,MOON_,6 if big else 5),RISE(.12+.1*k))
        for g in range(2): q=a+(g-.5)*.5;e=V(np.cos(q),0,np.sin(q));l=rng.uniform(.45,.85);b_=e*.30+V(0,.022,0);o=V(-e[2],0,e[0]);v=np.array([b_-o*.07,b_+e*l*.4-o*.045,b_+e*l,b_+e*l*.4+o*.045,b_+o*.07]);put(s,solid(RG,v,[q_ if np.cross(v[q_[1]]-v[q_[0]],v[q_[2]]-v[q_[0]])[1]>0 else q_[::-1] for q_ in([0,2,1],[0,3,2],[0,4,3])],0xCFE0FF,B,0,60),CREEP(np.array([0,.5,1,.5,0])*.8))
        for j in range(2): q=rng.uniform(0,6.28);r=rng.uniform(.35,.62);put(s,clod(rng,V(np.cos(q)*r,.02,np.sin(q)*r),rng.uniform(.04,.09),(0x8AA6E8,0x5E7CD0,0xC6D8FF),k*2+j,.8),RISE(rng.uniform(0,.4)))
    return s.save('big_moon',1.)
def pike():
    """копьё Яры, остриём к +z: листовидный наконечник с ребром, золотое гнездо, бирюзовые ленты"""
    s=S();rng=np.random.default_rng(2233);Z=V(0,0,1);ms=[]
    v,f,tt=hose([Z*z for z in(-1.10,-.96,-.5,.0,.36)],[.020,.036,.032,.034,.038],6);ms.append(ramp(skin(v,f,58),((0,0x5B3820),(.5,0x9A6638),(1,0x7A4A28)),tt,rng,.05))
    for z,r,c in((-.98,.052,0xE8B93A),(-.10,.044,0x1FA89C),(-.03,.044,0xE8B93A),(.04,.044,0x1FA89C),(.34,.070,0xE8B93A),(.40,.058,0xFFD873)): v,f,tt=hose([Z*(z-.030),Z*(z-.012),Z*(z+.012),Z*(z+.030)],[r*.7,r,r,r*.7],6);m=skin(v,f,30);m.cc=None;m.fc[:]=hexc(c);ms.append(m)
    K=[(.40,.030),(.48,.075),(.56,.118),(.66,.104),(.80,.062),(.96,.004)];v,f,tt=hose([Z*z for z,_ in K],[w for _,w in K],4,.26,up=lambda p:V(1,0,0));m=ramp(skin(v,f,6),((0,0xC98F2A),(.3,0xFFD873),(.7,0xFFEFB8),(1,0xFFFFFF)),tt);ms.append(lit_(m,.35))
    for k in range(3):                                   # ленты вьются назад
        a=k*2.09+.5;d=V(np.cos(a),np.sin(a),0);P=[Z*.34+d*.05,Z*.20+d*.13,Z*.02+d*(.12+.03*k),Z*-.18+d*.20,Z*(-.34-.05*k)+d*.15];v,f,tt=hose(P,[.020,.042,.040,.034,.004],4,.3);ms.append(ramp(skin(v,f,30),((0,0x128A80),(.6,0x2FD0BE),(1,0xB6FFF0)),tt))
    s.mesh(ms,0);return s.save('shot_pike',1.)
def mound():
    """вал песка, под которым ползёт Царь-скорпион, нос к +z: бугор вспучен, корка перед ним встаёт плитами, позади борозда, наружу торчат шипы спины и хвост с жалом"""
    s=S();rng=np.random.default_rng(2240);A,Q=22,17;Z0,Z1=-3.5,1.45;n0=rng.random((9,9))
    def noise(x,z): u,w=x*1.7+20,z*1.7+20;i,j,a,b=int(u)%9,int(w)%9,u%1,w%1;return (n0[i,j]*(1-a)+n0[(i+1)%9,j]*a)*(1-b)+(n0[i,(j+1)%9]*(1-a)+n0[(i+1)%9,(j+1)%9]*a)*b
    wide=lambda z:max(.05,1.42*np.sqrt(max(0,1-(max(z,0)/Z1)**2)) if z>0 else (1.42-.80*(-z/3.5)**.8)*(1+.16*np.sin(z*2.3)))
    def H(x,z):
        ax=min(1,abs(x)/wide(z));bulge=1.06*np.exp(-(((z-.0)/(.98 if z<0 else 1.08))**2))*max(0,1-ax**1.9)**.95;fade=np.clip((-z-.3)/.8,0,1)*np.clip((z-Z0)/1.8,0,1);ridge=(.34*np.exp(-((ax-.64)/.21)**2)+.02)*fade
        return bulge+ridge+.055*np.sin(z*7.5+3*ax)*(1-ax)*(z<.6)+(noise(x,z)-.5)*.24*(1-ax**2)
    v=[];
    for i in range(A):
        z=Z1+(Z0-Z1)*(i/(A-1))**1.05
        for j in range(Q): x=j/(Q-1)*2-1;v.append(V(x*wide(z),-.07 if abs(x)>.985 or i in(0,A-1) else max(H(x*wide(z),z),-.05),z))
    v=np.array(v);f=[]
    for i in range(A-1):
        for j in range(Q-1): p=i*Q+j;f+=[[p,p+1,p+Q+1],[p,p+Q+1,p+Q]] if (i+j)%2 else [[p,p+1,p+Q],[p+1,p+Q+1,p+Q]]
    f=np.array(f);nr=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f[nr[:,1]<0]=f[nr[:,1]<0][:,::-1];m=skin(v,f,34);t=np.clip(v[:,1]/1.05,0,1)[m.f];X=(0,.12,.45,1);C=np.array([hexc(c) for c in(0x8F6638,0xB4854C,0xD6A868,0xF0CF96)]);steep=np.abs(nr[:,1])/np.linalg.norm(nr,axis=1);m.cc=np.clip(np.stack([np.interp(t,X,C[:,i]) for i in range(3)],-1)*(.72+.32*steep*rng.uniform(.94,1.04,len(m.f)))[:,None,None],0,1);m.em[:]=0;ms=[m]
    for k in range(13):                                  # корка встаёт дыбом перед носом и по бортам
        a=(k/12*2-1)*2.0+rng.uniform(-.08,.08);d=V(np.sin(a),0,np.cos(a));z=d[2]*1.22;c=V(d[0]*1.26,.0,z);big=1-abs(a)/2.6;ms.append(fang(rng,c,d,V(-d[2],0,d[0]),rng.uniform(.34,.52)*(.6+big*.7),rng.uniform(.20,.30),(.55,1.0),((0,0x8F6638),(.6,0xC1935A),(1,0xF2D9A6)) if k%4 else ((0,0x7A5630),(.55,0x2C9C92),(1,0x6FE0D2))))
    for k in range(16): a=rng.uniform(-2.5,2.5);r=rng.uniform(1.35,1.75);ms.append(clod(rng,V(np.sin(a)*r,.03,np.cos(a)*r),rng.uniform(.07,.15),(0xD2A468,0xB98A50,0xE3BE84,0x9E7340) if k%6 else (0xD9743A,),k,.8))
    for k in range(6):                                   # шипы спины
        z=.70-.32*k;y=H(0,z);h=.56+.20*np.sin(k*.9+.5);v_,f_,tt=hose([V(0,y-.14,z+.03),V(0,y+h*.45,z-.05),V(0,y+h,z-.26)],[.185,.125,.004],5,.62);ms.append(ramp(skin(v_,f_,12),((0,0x8E6A1E),(.4,0xE3B734),(1,0xFFF0AE)),tt))
        for g in(-1,1): x=g*(.46+.05*min(k,2));zz=z-.12;y=H(x,zz);v_,f_,tt=hose([V(x,y-.12,zz),V(x*1.14,y+h*.36,zz-.04),V(x*1.42,y+h*.66,zz-.18)],[.135,.085,.004],4,.7);ms.append(ramp(skin(v_,f_,12),((0,0x3A2B78),(.45,0x6A50C8),(1,0xF0C93E)),tt))
    p=V(0,-.12,-1.30);K=8                                # хвост: членики по дуге вперёд, на конце жало
    for k in range(K):
        a=-.46+k*.35;d=V(0,np.cos(a),np.sin(a));l=.37-.014*k;e=p+d*l;r=.205-.012*k;v_,f_,tt=hose([p-d*.02,p+d*l*.35,p+d*l*.80,e],[r*.72,r*1.05,r*1.12,r*.66],6);ms.append(ramp(skin(v_,f_,24),((0,0x2B2058),(.55,0x4C3A9C),(.80,0x6A50C8),(.86,0xF0C93E),(1,0xC9962A)),tt));p=e
    a+=.30;d=V(0,np.cos(a),np.sin(a));v_,f_,tt=hose([p-d*.03,p+d*.15,p+d*.32,p+d*.52+V(0,-.09,.07),p+d*.64+V(0,-.30,.07)],[.10,.195,.160,.062,.004],6);m=ramp(skin(v_,f_,30),((0,0x4C3A9C),(.25,0x5FB82E),(.6,0xA9F04A),(1,0xF4FFC8)),tt);ms.append(lit_(m,.35))
    s.mesh(ms,0);return s.save('mound0',1.)
# ---------- осколки облика вокруг босса ----------
def sign(name,ms,glow=.38):
    s=S()
    for m in ms: m.em[:]=np.maximum(m.em,glow)
    s.mesh(ms,0);return s.save(name,1.)
def sign_moon():
    """лунный серп: гранёное лезвие, рогами наружу, между рогами висит осколок"""
    rng=np.random.default_rng(2250);K=17;a=np.radians(np.linspace(-124,124,K));t=np.linspace(0,1,K);P=[V(np.cos(q)*.31,np.sin(q)*.31,0) for q in a];W=.105*np.sin(t*np.pi)**.8+.004;v,f,tt=hose(P,W,6,.46,up=lambda p:unit(V(p[0],p[1],0)));m=skin(v,f,14);r=np.hypot(v[:,0],v[:,1])[m.f];X=(.20,.30,.42);C=np.array([hexc(c) for c in(0x6F93EC,0xC6D8FF,0xFFFFFF)]);m.cc=np.clip(np.stack([np.interp(r,X,C[:,i]) for i in range(3)],-1)*rng.uniform(.93,1.05,len(m.f))[:,None,None],0,1)
    return sign('sign_moon',[m,gem_(V(-.13,-.13,0),V(.1,1,0),.27,.050,rng,MOON_,5)])
def sign_thorn():
    """багровый шип: изогнутое жало из тёмной чашечки"""
    rng=np.random.default_rng(2251);C=((0,0x4A0C18),(.35,0xB01C2C),(.75,0xF04A40),(1,0xFFD0B0));v,f,tt=hose([V(0,-.16,0),V(0,-.04,0),V(.01,.14,0),V(.05,.34,.02),V(.14,.60,.03)],[.05,.125,.105,.062,.003],5);ms=[ramp(skin(v,f,10),C,tt,rng,.06)]
    for k in range(4): b=k*np.pi/2+.4;d=V(np.cos(b),0,np.sin(b));v,f,tt=hose([d*.05+V(0,-.10,0),d*.15+V(0,-.02,0),d*.19+V(0,.14,0)],[.05,.048,.003],4,.6);ms.append(ramp(skin(v,f,10),((0,0x3A0A14),(1,0xC22A36)),tt))
    return sign('sign_thorn',ms,.30)
AUR_=((0,0x1F6E78),(.35,0x46E0BE),(.65,0xA8FFE4),(1,0xE8D6FF))
def sign_aurora():
    """осколок сияния: два сросшихся кристалла цвета северного неба"""
    rng=np.random.default_rng(2252);return sign('sign_aurora',[gem_(V(0,-.36,0),V(0,1,0),.82,.135,rng,AUR_),gem_(V(.10,-.26,.02),V(.55,1,.1),.46,.070,rng,AUR_,5),gem_(V(-.09,-.20,-.02),V(-.7,1,-.2),.34,.055,rng,AUR_,5)])
def sign_gold():
    """янтарь в золотой оправе"""
    rng=np.random.default_rng(2253);C=((0,0xA8480E),(.4,0xFF9A1E),(.7,0xFFD26A),(1,0xFFF6D0));ms=[gem_(V(0,-.25,0),V(0,1,0),.52,.120,rng,C)];K=19
    v,f,tt=hose([V(np.cos(q)*.215,np.sin(q)*.29,0) for q in np.linspace(.35,2*np.pi-.35,K)+np.pi/2],.036*np.sin(np.linspace(0,1,K)*np.pi)**.5+.006,5);m=ramp(skin(v,f,30),((0,0xFFE28A),(.5,0xD08E22),(1,0xFFE28A)),tt,rng,.05);ms.append(m)
    for q in(-1,1): v,f,tt=hose([V(q*.21,-.05,0),V(q*.30,.02,0),V(q*.40,.16,0)],[.040,.036,.003],4);ms.append(ramp(skin(v,f,12),((0,0xD08E22),(1,0xFFF0B0)),tt))
    return sign('sign_gold',ms)
ALL=dict(fire_bridge=fire_bridge,fire_pole=fire_pole,fire_forge=fire_forge,fire_kiln=fire_kiln,sign_moon=sign_moon,sign_thorn=sign_thorn,sign_aurora=sign_aurora,sign_gold=sign_gold,big_hands0=big_hands0,big_hands1=big_hands1,big_moon=big_moon,shot_moon=shot_moon,shot_hail=shot_hail,shot_pike=pike,mound0=mound,hit_thorn=thorn,hit_ice=ice,hit_flame=flame,hit_soul=soul,hit_rock=rocks,hit_swirl=swirl,hit_cut=cut_,hit_claw=claw,hit_fangs=fangs,hit_horn=horn,shot_veresk=bud,big_ring=big_ring,big_frost=big_frost,big_roots=big_roots,big_stones=big_stones,big_crag=big_crag,big_star=big_star,big_dent=big_dent,big_quake=big_quake,big_comet=big_comet,soul_wisp=soul_wisp)
def one(n): return ALL[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:] or list(ALL)): print(r)
