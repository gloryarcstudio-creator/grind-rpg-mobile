"""Логова боссов. courtL — пол площадки в земле L, всё ниже 3,5 см, кроме костей и мелочи: круги ударов лежат выше.
Вокруг стоят den0, claw0, hive0 (Шатун), menhir0..2, dolmen0 (Голем), icethrone0, frozen0, icefan0 (Хозяин Стужи),
colossus0, stela0, clutch0 (Царь-скорпион), trove0, nest0, pike0 (Огнекрыл), bonethrone0, pyre0 (Морок).
den0 и claw лепит wilds.py, menhir и dolmen0 лепит monolith.py, stela и trove0 лепит stones.py. Передом предметы смотрят на +z, игра поворачивает их к середине. Знаки на камнях выдуманы. courts.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from road import *
from facets import gem,pillow
from floor import slab,split,groove,arc,sector,cells,clip,ccw,inset,mound,gouge,rift,shatter
BONE=0xE4D8BE;BONE2=0xC4B498;AMB=0xFFB03A;ICE=0xBFE4F6;ICE2=0x8CC4E4;ICE3=0xE8F6FF;SLATE=(0x5B6B7E,0x6C7E92,0x4F5E70,0x788A9C);LIME=(0xBDB09A,0xAC9F8D,0xCBBFA8,0xA0937F);SAND=(0xE2C795,0xD0B07C,0xEBD5A8,0xC4A26A);CHAR=(0x3A3236,0x2E282C,0x483E40)
def fan(P,y,col,em=0,edge=None,rise=0.):
    """плоское пятно: веер от середины, края можно сделать темнее, середину приподнять"""
    P=np.asarray(P,float);n=len(P);c=P.mean(0);v=[V(a,y,b) for a,b in P]+[V(c[0],y+rise,c[1])];f=[[i,(i+1)%n,n] for i in range(n)];v=np.array(v);f=np.array(f);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=w[:,1]<0;f[b]=f[b][:,::-1]
    m=M(v,f,np.tile(hexc(col),(n,1)),wrow(RG,n+1,B),np.full(n,float(em)),20)
    if edge is not None: m.cc=np.where((m.f<n)[:,:,None],hexc(edge),hexc(col))
    return m
def ribbon(P,W,y,col,em=0,rim=None,h=0.):
    """полоса по ломаной P шириной W в каждой точке; rim — валик по краям"""
    P=np.asarray(P,float);n=len(P);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;s=np.c_[-d[:,1],d[:,0]];W=np.asarray(W,float)[:,None];o=[]
    def band(a,b,ya,yb,c,e):
        v=np.array([V(p[0],ya,p[1]) for p in a]+[V(p[0],yb,p[1]) for p in b]);f=[];[f.extend([[i,i+1,n+i+1],[i,n+i+1,n+i]]) for i in range(n-1)];f=np.array(f);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);q=w[:,1]<0;f[q]=f[q][:,::-1]
        o.append(M(v,f,np.tile(hexc(c),(len(f),1)),wrow(RG,len(v),B),np.full(len(f),float(e)),30))
    band(P-s*W,P+s*W,y,y,col,em)
    if rim is not None:
        for g in(-1,1): band(P+s*W*g,P+s*(W+.045*np.minimum(1,W*20))*g,y,y+h,rim,0);band(P+s*(W+.045*np.minimum(1,W*20))*g,P+s*(W*1.0+.11*np.minimum(1,W*20))*g,y+h,.002,tuple_mix(rim,.86),0)
    return o
def bonerod(a,b,r=.035,col=BONE):
    """длинная кость с двумя головками на концах; лепка одна, потом только тянется на нужное место"""
    from relics import bone0;from scipy.spatial.transform import Rotation as R_
    a,b=V(*a),V(*b);L=max(np.linalg.norm(b-a),.05);key=round(L/r)
    if key not in ROD: ROD[key]=bone0((0,0,0),(0,0,key),1.,tris=50 if key<16 else 96)[0]
    q=ROD[key];d=(b-a)/L;x=np.cross(V(0,1,0),d);x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-3 else V(1,0,0);A=np.stack([x,np.cross(d,x),d],1);t=hexc(col)/hexc(BONE)
    m=M((q.v*V(r,r,L/key))@A.T+a,q.f.copy(),q.fc*t,q.w.copy(),None,60,(q.nn.reshape(-1,3)@A.T).reshape(-1,3,3) if q.nn is not None else None,np.clip(q.cc*t,0,1));return [m]
ROD={}
def skull(c,k=1.,y=0,col=BONE,horns=0,glow=None,kind=None,tris=None):
    """череп носом на +z. kind: wolf, bear, ox (рогатый) или man; лепят их beast и skull0 в relics.py"""
    from relics import beast,skull0
    kind=kind or('ox' if horns else 'wolf')
    if kind=='man':
        o=skull0(V(*c)+V(0,.135*k,0),k,y+180,False,tris or 118,nod=14);t=hexc(col)/hexc(BONE);o[0].cc=np.clip(o[0].cc*t,0,1);o[0].fc=o[0].cc.mean(1)
        if glow:
            for m in o[1:3]: v=m.v.mean(0);d=turn(y).apply(V(0,.006,.014)*k);o.append(M(v+(m.v-v)*.62+d,m.f.copy(),np.tile(hexc(glow),(len(m.f),1)),m.w.copy(),np.full(len(m.f),.9),60,m.nn.copy()))
        return o
    return beast(c,k,y,kind,col,horns,glow,tris or(150 if k<2 else 420))
def ribs(c,k,y,n=5,col=BONE):
    """рёбра зверя: хребет с позвонками, рёбра дугой уходят в землю"""
    from relics import horn
    r=turn(y);q=lambda p:r.apply(V(*p)*k)+V(*c);C=[tuple_mix(col,.62),col,tuple_mix(col,1.10)];o=[]
    m=horn([q((0,.05,-.5)),q((0,.10,-.2)),q((0,.10,.2)),q((0,.05,.5))],[.026*k,.034*k,.034*k,.016*k],(C[1],C[2],C[1]),0,5,2);o.append(m)
    for i in range(n+1):
        z=-.42+.84*i/n;a=.115-.21*z*z;o.append(horn([q((0,a-.02,z)),q((0,a+.035,z-.012)),q((0,a+.075,z-.035))],[.040*k,.026*k,.005*k],(C[1],C[2]),0,5,1))
    for i in range(n):
        z=-.36+.72*i/(n-1);w=.30*(1-.5*abs(z))
        for g in(-1,1): o.append(horn([q((g*.02,.09,z)),q((g*w*.72,.215,z+.02)),q((g*w*1.02,.12,z+.06)),q((g*w*.80,-.02,z+.09))],[.024*k,.024*k,.019*k,.008*k],(C[1],C[2],C[1],C[0]),0,5,2))
    return o
def paw(c,y,k,col,rim=None):
    """след: подушка, пять пальцев и когти; rim — выдавленная по краю земля"""
    r=turn(y);f=lambda x,z:(lambda p:(p[0]+c[0],p[2]+c[1]))(r.apply(V(x,0,z)*k));el=lambda x,z,rx,rz,n:[f(x+np.cos(t)*rx,z+np.sin(t)*rz) for t in np.arange(n)*2*np.pi/n]
    pad=[(-.165,-.02),(-.15,.075),(-.075,.118),(0,.100),(.075,.118),(.15,.075),(.165,-.02),(.11,-.095),(0,-.075),(-.11,-.095)];o=[]
    if rim is not None: o+=[fan([f(a*1.17,b*1.24) for a,b in pad],.004,rim)]+[fan(el(-.17+.085*i,.196-.035*abs(i-2)**1.3,.054,.066,9),.004,rim) for i in range(5)]
    o.append(fan([f(*q) for q in pad],.0065,tuple_mix(col,.8),edge=col))
    for i in range(5): x=-.17+.085*i;z=.196-.035*abs(i-2)**1.3;o.append(fan(el(x,z,.039,.051,9),.0065,tuple_mix(col,.8),edge=col));o.append(fan([f(x*1.12-.013,z+.075),f(x*1.12+.013,z+.075),f(x*1.22,z+.17)],.0065,tuple_mix(col,.85)))
    return o
def disc(rng,r,j=.10,n=36,ph=0): a=np.arange(n)*2*np.pi/n;k=1+j*(.6*np.sin(a*3+ph)+.4*np.sin(a*5+ph*2.3))+j*.5*(rng.random(n)-.5);return np.c_[np.cos(a)*r*k,np.sin(a)*r*k]
def spots(rng,n,r0,r1,gap):
    P=[]
    for _ in range(4000):
        a=rng.random()*6.283;r=np.sqrt(rng.uniform(r0*r0,r1*r1));p=np.array([np.cos(a)*r,np.sin(a)*r])
        if len(P)<n and all(np.linalg.norm(p-q)>gap for q in P): P.append(p)
    return P
def put(ms,at,y=0,k=1.,rot=None):
    r=rot if rot is not None else turn(y)
    for m in ms:
        m.v=r.apply(m.v*k)+V(*at)
        if m.nn is not None: m.nn=r.apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    return ms
# ---------- полы ----------
def court0():
    """берлога: утоптанная земля, глубокие борозды от когтей с вывернутыми краями, следы, рыбьи хребты и соты"""
    s=S();rng=np.random.default_rng(5000);ms=[];SOIL=(0x3C2618,0x7A5838,0xA88256)
    for k,(x,z,y,L) in enumerate(((-2.6,1.5,20,1.6),(2.3,2.2,-35,1.4),(-.6,-2.9,75,1.7),(3.2,-1.4,10,1.3),(-3.5,-1.9,-30,1.4),(.6,4.0,95,1.3))):
        r=turn(y)
        for i in range(4):
            t=np.linspace(-.5,.5,9);l=L*(1-.13*abs(i-1.5))*rng.uniform(.88,1.06);P=[(lambda p:(p[0]+x,p[2]+z))(r.apply(V((i-1.5)*.235+.10*np.sin(u*2.4+k),0,u*l+.05*(i%2)))) for u in t];ms.append(gouge(P,.052*np.clip(np.sin(np.pi*np.clip(t+.52,0,1)**.8),0,1)**.6+.004,.03,SOIL))
        for q in range(5): p=r.apply(V(rng.uniform(-.42,.42),0,L*.5+rng.uniform(.02,.30)));z_=rng.uniform(.030,.062);ms.append(rock(RG,p+V(x,z_*.35,z),(z_,z_*.7,z_*.9),(0x7A5838,0x8E6A46,0x64462C)[q%3],B,5040+k*9+q,turn(q*50),j=.12,sub=0,bev=.8))
    for i in range(13): a=i*.483+.2;r_=2.05+.85*np.sin(i*1.7);ms+=paw((np.cos(a)*r_*1.25,np.sin(a)*r_*1.25),90-np.degrees(a)+90+rng.uniform(-14,14),1.30,0x4E3220,0x8E6A46)
    for x,z,y in((-1.7,3.6,40),(4.2,.7,-20),(1.5,-4.3,110),(-4.5,.2,70)): ms+=fishbone((x,0,z),1.25,y)
    for x,z,y,L in((-3.2,3.3,25,.55),(3.6,3.0,130,.50),(-1.9,-4.1,80,.60),(4.6,-2.5,15,.46),(-4.9,-1.2,100,.5),(2.6,-3.2,50,.42)): r=turn(y);ms+=bonerod(r.apply(V(0,.045,-L/2))+V(x,0,z),r.apply(V(0,.045,L/2))+V(x,0,z),.040)
    ms+=ribs((-3.9,0,2.2),1.1,35)+skull((3.4,0,-3.4),1.35,-150,horns=1)+skull((-2.6,0,4.6),1.0,160)
    for x,z,q,h,y in((-4.6,3.0,.62,.085,30),(4.7,-3.0,.70,.10,-20),(3.9,4.2,.55,.075,60),(-3.0,-4.5,.60,.08,100),(5.2,1.6,.50,.07,10)): ms.append(mound((x,z),q,q*.62,h,y,rng,(0x6A4A30,0x9A7650)))
    for x,z,y in((2.0,3.9,0),(4.7,1.9,40),(-4.4,-3.0,80)):       # обломки сот в лужице мёда
        r=turn(y);ms.append(mound((x+.05,z-.10),.36,.27,.022,y,rng,(0xC47814,0xF2A62C),14,0))
        for i,(u,w) in enumerate(((0,0),(.15,.087),(.15,-.087),(0,.174),(-.15,.087),(.30,0),(0,-.174))):
            p=r.apply(V(u,0,w))+V(x,0,z);a=np.arange(6)*np.pi/3+np.radians(-y);h=.05+.022*((i*5)%3);H=lambda k,h_:np.c_[p[0]+np.cos(a)*k,np.full(6,h_),p[2]+np.sin(a)*k];m=loft(RG,[H(.088,0),H(.088,h),H(.066,h+.004),H(.058,h-.022)],[0xB87418,0xF0B03C,0xFFD472,0x9A5A10],B,crease=16);ms.append(m)
    s.mesh(ms,.35,dist=.3);return s.save('court0')
def fishbone(c,k,y,col=BONE):
    """рыбий скелет: голова с глазом, хребет, рёбра дугой и хвост"""
    r=turn(y);q=lambda a,b,h=.03:r.apply(V(a,h,b)*k)+V(*c);from relics import horn;C=(tuple_mix(col,.86),tuple_mix(col,1.08));o=[horn([q(0,.30),q(.015,.05,.036),q(0,-.27)],[.017*k,.014*k,.008*k],(C[1],C[0]),0,5,2)]
    for i in range(6):
        z=-.16+.075*i;w=.060+.065*np.sin((i+1)/7*np.pi)
        for g in(-1,1): o.append(horn([q(g*.005,z,.032),q(g*w*.65,z-.022,.044),q(g*w,z-.065,.012)],[.010*k,.009*k,.003*k],(C[1],C[0]),0,4,1))
    h=loft(RG,[np.array([q(np.cos(t)*w,z,.030+np.sin(t)*w*.55) for t in np.arange(8)*np.pi/4]) for z,w in((.285,.030),(.335,.066),(.40,.060),(.46,.022))],[C[0],C[1],C[1],C[0]],B,crease=50);o.append(h)
    for g in(-1,1): e=rock(RG,q(g*.052,.385,.052),(.013*k,.010*k,.013*k),0x2A2226,B,3,r,j=.01,sub=0);o.append(e)
    for g in(-1,1): o.append(fan([q(0,-.25)[[0,2]],q(g*.075,-.34)[[0,2]],q(g*.120,-.44)[[0,2]],q(g*.035,-.385)[[0,2]]],.030,C[1],edge=C[0]))
    return o
def court1():
    """каменный круг: кольца сланца и известняка через одно, янтарная инкрустация, часть плит треснула или вывернута"""
    s=S();rng=np.random.default_rng(5100);ms=[];lost=[];spot=[]
    def tile(P,col,p_split): ms.extend(slab(q,.034,tuple_mix(col,rng.uniform(.94,1.06)),rng) for q in(split(P,rng) if rng.random()<p_split else [P]))
    rings=((.62,1.45,7,0,.15),(1.75,2.65,12,.09,.22),(2.65,3.55,16,.0,.0),(3.85,4.75,21,.10,.25),(4.75,5.45,26,.34,.25))
    for i,(r0,r1,n,miss,sp) in enumerate(rings):
        o=rng.random()*6
        for k in range(n):
            a0,a1=o+k*2*np.pi/n,o+(k+1)*2*np.pi/n;am=(a0+a1)/2;rm=(r0+r1)/2
            if rng.random()<miss: lost.append((np.cos(am)*rm,np.sin(am)*rm));continue
            tile(sector(r0,r1,a0,a1),(LIME if i in(1,3) else SLATE)[int(rng.integers(4))],sp)
            if i==2 and k%2==0: spot.append((am,k//2))
    a=np.arange(12)*np.pi/6;ms.append(slab(np.c_[np.cos(a),np.sin(a)]*.56,.034,0xCBBFA8,rng,chip=0))
    for r_,n in((1.60,5),(3.70,9)):      # янтарная борозда местами забита землёй
        o=rng.random()*6
        for k in range(n): a0=o+k*2*np.pi/n;ms+=groove(arc(r_,a0,a0+2*np.pi/n-rng.uniform(.03,.30)),.036,.012,AMB,.85,0x3A3026,lift=.010)
    def sign(x,z,y,k,i):      # выдуманные знаки карьера: двойная гора, песочные часы, глаз камня, квадрат в квадрате
        r=turn(y);L=(((-.3,-.2),(0,.3),(.3,-.2)),((-.16,-.2),(0,.05),(.16,-.2))),(((-.24,-.28),(.24,-.28),(-.24,.28),(.24,.28),(-.24,-.28)),),(((-.3,0),(0,.22),(.3,0),(0,-.22),(-.3,0)),((-.05,0),(.05,0))),(((-.28,-.28),(.28,-.28),(.28,.28),(-.28,.28),(-.28,-.28)),((-.12,-.12),(.12,-.12),(.12,.12),(-.12,.12),(-.12,-.12)))
        for l in L[i%4]:
            P=[]
            for a,b in zip(l[:-1],l[1:]): P+=[a,(np.array(a)*.5+np.array(b)*.5)]
            P=np.array([(lambda q:(q[0]+x,q[2]+z))(r.apply(V(u[0]*k,0,u[1]*k))) for u in P+[l[-1]]]);ms.extend(groove(P,.030*k,.0358,AMB,.8,0x2C3440))
    for a,k in spot: sign(np.cos(a)*3.1,np.sin(a)*3.1,90-np.degrees(a),.98,k)
    sign(0,0,30,1.15,2)
    for x,z in lost:       # на месте выломанной плиты щебень и мох
        for q in range(5): a=rng.random()*6.28;d=rng.uniform(.05,.34);w=rng.uniform(.06,.13);ms.append(slab(poly(rng,6,w*1.2,w,.16)+np.array([x+np.cos(a)*d,z+np.sin(a)*d]),.022,tuple_mix(LIME[q%4],.92),rng,bevel=.022,step=1))
        if rng.random()<.6: ms.append(mound((x+.05,z),.30,.20,.045,rng.uniform(0,180),rng,(0x55583C,0x80804E),12))
    for x,z in spots(rng,18,4.4,6.2,.60): q=rng.uniform(.10,.24);ms.append(rock(RG,V(x,q*.28,z),(q,q*.42,q*.85),LIME[int(rng.integers(4))],B,int(rng.integers(1e6)),turn(rng.uniform(0,90)),j=.16,sub=0,bev=.8))
    for x,z in spots(rng,7,4.0,5.8,1.5): ms+=crystalset(rng,x,z,.17)
    s.mesh(ms,.4,dist=.3);return s.save('court1')
def crystalset(rng,x,z,k,col=0xF0A83C,tip=0xFFD88A,em=.55,n=4):
    o=[]
    for i in range(n): a=i*6.283/n+rng.random();d=V(np.cos(a)*.45,1,np.sin(a)*.45);d/=np.linalg.norm(d);L=k*rng.uniform(.8,1.7);m=rod(RG,[V(x,-.02,z)+d*0,V(x,0,z)+d*L*.7,V(x,0,z)+d*L],[k*.26,k*.24,k*.02],[col,tip],B,5,crease=10);m.em[:]=em;o.append(m)
    return o
def court2():
    """замёрзшее зеркало: звезда битого льда посередине, от неё живые трещины, по краю намёты. Сам лёд рисует EmberGround.shader, рыб подо льдом водит Fishes.cs"""
    s=S();rng=np.random.default_rng(5200);ms=[];R0=5.3;W=(0xE6F5FD,0xC2E0F2,0xD4EBF8,0x9CC8E6);ways=[]
    for k,c in enumerate(shatter(rng,9,.50,1.02)): ms.append(slab(inset(c,.012),.034,W[(k*3+int(rng.integers(2)))%4],rng,bevel=.040,mott=.04,tilt=.22,rough=.004,chip=.1,dark=.55,lite=1.06,edge=hexc(0xFFFFFF),step=9))
    for k in range(9):
        t=k*.698+rng.uniform(-.16,.16);q,P=rift(np.array([np.cos(t),np.sin(t)])*1.0,t,rng.uniform(2.9,4.2),.021,rng);ms+=q;ways.append(P)
    for r_ in(1.55,2.75,3.8):       # поперечные трещины связывают лучи в паутину
        for k in range(9):
            if rng.random()<(.25 if r_<2 else .45): continue
            near=lambda P:P[np.abs(np.linalg.norm(P,axis=1)-r_*(1+.0*k)).argmin()];a,b=near(ways[k]),near(ways[(k+1)%9])
            if min(np.linalg.norm(a),np.linalg.norm(b))<r_-.3 or np.linalg.norm(a-b)>3.2: continue
            n=max(5,int(np.linalg.norm(b-a)/.17));u=np.linspace(0,1,n+1);m=(a+b)/2*1.07;P=np.outer((1-u)**2,a)+np.outer(2*u*(1-u),m)+np.outer(u*u,b);P[1:-1]+=rng.normal(0,.028,(n-1,2));ms+=ribbon(P,(.004+.007*np.sin(np.pi*u))*rng.uniform(.6,1.3,n+1),.0165,0xE6F5FD)
    for x,z in spots(rng,7,1.7,4.6,1.5):       # белёсые сколы там, куда приходились удары
        for q in range(4): a=q*1.6+rng.random();ms+=rift((x+np.cos(a)*.05,z+np.sin(a)*.05),a,rng.uniform(.25,.55),.009,rng,.017,0xF4FBFF,.15,1,.09)[0]
        ms.append(slab(poly(rng,6,.075,.065,.2)+np.array([x,z]),.022,0xFFFFFF,rng,bevel=.02,step=9,rough=.002,mott=.02,lite=1.,edge=hexc(0xE6F5FD)))
    for k in range(17):       # намёты по кромке: длинной стороной вдоль берега
        t=k*.3696+rng.uniform(-.07,.07);q=rng.uniform(.55,.98);r_=R0+rng.uniform(.02,.34);ms.append(mound((np.cos(t)*r_,np.sin(t)*r_),q,q*rng.uniform(.34,.48),.09+.12*q*rng.random(),-np.degrees(t)-90,rng,(0xA9C3E2,0xF8FCFF),14,.18))
    for x,z in spots(rng,13,3.9,5.5,.8):        # отколотые льдины: толстые, со светлым краем
        q=rng.uniform(.15,.31);h=rng.uniform(.09,.17);m=slab(poly(rng,6,q,q*.78,.18),h,(ICE,ICE3,ICE2)[int(rng.integers(3))],rng,bevel=.040,mott=.04,tilt=.10,rough=.004,chip=0,dark=.74,lite=1.06,edge=hexc(0xF4FCFF),step=9,top=1);g=turn(rng.uniform(0,360),rng.uniform(-9,9));m.v=g.apply(m.v)+V(x,-.015,z);m.nn=g.apply(m.nn.reshape(-1,3)).reshape(-1,3,3);ms.append(m)
    s.mesh(ms,.30,dist=.3);return s.save('court2')
def court3():
    """засыпанный двор: солнце из цветной плитки, между лучами дикий камень, половину занесло песком"""
    s=S();rng=np.random.default_rng(5300);ms=[];TQ=(0x2E9A96,0x3CB0A8,0x268480);TC=(0xC4603A,0xB4502E,0xD4744A);GD=(0xE0A83A,0xECBC56,0xC98E28);SANDY=0xDDBB82
    buried=lambda x,z:np.sin(x*.9+1.2)+np.sin(z*1.1-x*.5+.4)+.35*np.sin(x*2.7+z*2.1)
    def tile(P,cs,lim=.75,h=.034,p_split=.10,**k):
        x,z=P.mean(0);q=buried(x,z)
        if q>lim: return
        c=tuple_mix(cs[int(rng.integers(len(cs)))],rng.uniform(.94,1.06));sand=np.clip((q-lim+.5)/.5,0,1);c=hexmix(c,SANDY,.55*sand)
        for w in(split(P,rng,.008) if rng.random()<p_split else [P]): ms.append(slab(w,h*(1-.45*sand),c,rng,bevel=.034,dark=.52,**k))
    ring=lambda r0,r1,n,cs,lim,o=0,**k:[tile(sector(r0,r1,o+i*2*np.pi/n,o+(i+1)*2*np.pi/n,.016),cs(i),lim,**k) for i in range(n)]
    a=np.arange(10)*np.pi/5;ms.append(slab(np.c_[np.cos(a),np.sin(a)]*.25,.034,TQ[0],rng,chip=0));ring(.27,.66,8,lambda i:GD,9);ring(.66,1.05,16,lambda i:TC if i%2 else GD,3,p_split=0);rays=[]
    for k in range(16):       # лучи: длинный через короткий, каждый из трёх плиток
        a=k*np.pi/8+np.pi/16;L=2.92 if k%2 else 2.25;w=.18;d=np.array([np.cos(a),np.sin(a)]);t=np.array([-d[1],d[0]]);q=np.array([(1.09,-w),(L*.62,-w*.86),(L,0),(L*.62,w*.86),(1.09,w)]);P=q[:,:1]*d+q[:,1:]*t;rays.append(inset(ccw(P),-.022))
        if buried(*(d*1.9))>1.1: continue
        cs=(GD if k%2 else TC);cut=[1.09,1.09+(L-1.09)*.33,1.09+(L-1.09)*.64,L+.1]
        for i in range(3): c=clip(clip(ccw(P),d*(cut[i]+(.009 if i else 0)),d),d*(cut[i+1]-(.009 if i<2 else 0)),-d);len(c)>2 and tile(ccw(c),(cs[(k+i)%3],),3,p_split=0,step=.5)
    for c in cells(rng,1.09,2.96,.40,rays):       # песчаник между лучами
        tile(inset(ccw(c),.016),(0xD2B886,0xC4A672,0xCEB27C,0xBE9E68),.25,.028,0,mott=.06,step=.6,lite=1.12)
    for r0,r1,n,cs in((3.0,3.42,30,TQ),(3.42,4.05,34,SAND),(4.05,4.40,42,TC),(4.40,5.35,36,SAND)): ring(r0,r1,n,lambda i:cs,.55 if r0<4 else .15,p_split=.12 if cs is SAND else .03)
    for k in range(10): a=k*.65+.4;r_=rng.uniform(2.6,5.5);ms.append(mound((np.cos(a)*r_,np.sin(a)*r_),rng.uniform(.6,1.05),rng.uniform(.34,.55),rng.uniform(.045,.075),rng.uniform(-30,30),rng,(0xD2B080,0xEBD2A0)))
    ms+=skull((3.7,0,-3.2),1.3,-140,horns=1.6)+skull((-4.3,0,1.6),1.1,80)+ribs((-3.3,0,-3.7),1.35,60)
    for x,z,y,L in((4.4,1.5,60,.5),(-2.2,4.3,15,.45),(1.4,-4.7,100,.5)): r=turn(y);ms+=bonerod(r.apply(V(0,.04,-L/2))+V(x,0,z),r.apply(V(0,.04,L/2))+V(x,0,z),.036)
    for x,z,y in((2.9,4.0,30),(-4.8,-1.5,120)):      # сброшенные панцири скорпионов
        r=turn(y)
        for i in range(5): w=.20-.022*i;m=mound((0,0),w,.085,.10-.008*i,0,rng,(0x4A3068,0x9070B4),12,.1);m.v=r.apply(m.v+V(0,.02,-.13*i))+V(x,0,z);m.nn=None if m.nn is None else r.apply(m.nn.reshape(-1,3)).reshape(-1,3,3);ms.append(m)
        from relics import horn
        for g in(-1,1): ms.append(horn([r.apply(V(g*.14,.05,.05))+V(x,0,z),r.apply(V(g*.30,.07,.20))+V(x,0,z),r.apply(V(g*.20,.05,.36))+V(x,0,z)],[.035,.045,.006],(0x5A3C7A,0x8A68B0),0,6,3))
    s.mesh(ms,.35,dist=.3);return s.save('court3')
def hexmix(a,b,t): p,q=hexc(a) if not isinstance(a,int) else hexc(a),hexc(b);c=np.clip(np.round((p*(1-t)+q*t)*255),0,255).astype(int);return int(c[0])<<16|int(c[1])<<8|int(c[2])
def coin(rng,x,z,y=.0,r=.050,tilt=8):
    g=turn(rng.uniform(0,360),rng.uniform(-tilt,tilt));q=np.arange(7)*2*np.pi/7;m=loft(RG,[np.c_[np.cos(q)*r,np.zeros(7),np.sin(q)*r],np.c_[np.cos(q)*r,np.full(7,.016),np.sin(q)*r]],[0xB9822F,(0xF0C040,0xFFD860,0xE0A830)[int(rng.integers(3))]],B,crease=10);m.v=g.apply(m.v)+V(x,y+.008,z);return m
def court4():
    """гнездо: спёкшаяся корка с огнём в трещинах, монеты, обугленные кости и оплавленное оружие"""
    from scipy.spatial import Voronoi
    s=S();rng=np.random.default_rng(5400);ms=[];P=np.array(spots(rng,64,0,5.6,.95));R1=9;o=np.arange(24)*2*np.pi/24;Q=np.vstack([P,np.c_[np.cos(o),np.sin(o)]*R1]);vo=Voronoi(Q)
    for i,p in enumerate(P):
        r_=np.linalg.norm(p);g=vo.regions[vo.point_region[i]]
        if -1 in g or not g: continue
        c=vo.vertices[g];c=c[np.linalg.norm(c,axis=1)<7.2]
        if len(c)<4 or r_>5.3 or (r_>4.4 and rng.random()<.45): continue
        m=c.mean(0);k=.93-.05*rng.random()
        if np.linalg.norm(c-m,axis=1).max()>1.35 or np.linalg.norm(c,axis=1).max()>6.6: continue      # у края бывают огромные куски
        ang=np.argsort(np.arctan2(*(c-m).T));c=c[ang];rim=np.stack([c,(c+np.roll(c,-1,0))/2],1).reshape(-1,2);c=m+(c-m)*k;mid=(c+np.roll(c,-1,0))/2;c=np.stack([c+(m-c)*.10,mid+(rng.random(mid.shape)-.5)*.07],1).reshape(-1,2)
        heat=lambda q:np.clip(1.25-np.linalg.norm(q,axis=1)/4.6+.28*np.sin(q[:,0]*1.3+.5)*np.sin(q[:,1]*1.1+.9),0,1);hot=float(heat(m[None])[0]);col=tuple_mix(CHAR[int(rng.integers(3))],rng.uniform(1.0,1.25));edge=hexc(col)*1.25*(1-.42*hot)+hexc(0x9A3A1C)*.42*hot      # край корки у жара краснеет
        W=split(c,rng,.016) if rng.random()<.42 else [c];seam=getattr(split,'seam',None) if len(W)>1 else None
        for w in W: ms.append(slab(w,.034,col,rng,bevel=.060,mott=.10,tilt=.05,rough=.020,chip=.45,edge=edge,dark=.4,step=.36))
        if seam is not None: ms+=ribbon(seam,[.017]*len(seam),.0135,0xFF7A1C,.75*hot)
        n=len(c);e,z=heat(rim),heat(c)*.8;tone=lambda e,A,Z:hx(A)*(1-e[:,None])+hx(Z)*e[:,None]      # расплав между плитами: посередине щели рыжий, у камня тёмно-красный, к
        s.add([V(q[0],.010,q[1]) for q in np.vstack([rim,m+(c-m)*.88])],[V(0,1,0)]*2*n,np.vstack([tone(e,0x3A2A2C,0xFF8A24),tone(z,0x2A1C1E,0xA8240C)]),np.concatenate([1-e,1-z]),[t for u in range(n) for t in([u,(u+1)%n,n+(u+1)%n],[u,n+(u+1)%n,n+u])])
    for x,z in spots(rng,64,1.2,5.6,.30): ms.append(coin(rng,x,z,.034 if rng.random()<.5 else .0,rng.uniform(.045,.062)))
    for x,z in((3.3,2.6),(-3.0,3.4),(-3.9,-2.2)):      # горки монет
        for k in range(12): a=rng.random()*6.28;q=rng.random()**.6*.32;ms.append(coin(rng,x+np.cos(a)*q,z+np.sin(a)*q,.09*(1-q/.34),.055,24))
    for x,z,y in((2.2,-3.7,30),(-1.8,4.4,-60),(4.4,-1.0,100)):        # мечи и щиты прежних охотников
        r=turn(y);f_=lambda a,b,h:r.apply(V(a,h,b))+V(x,0,z);ms.append(blade(RG,f_(0,0,.05),r.apply(V(0,0,1)),r.apply(V(1,0,0)),.95,.065,.018,0x6E6874,0x9A94A2,B,tip=.16));ms+=[slat(f_(0,-.02,.05),(.17,.028,.030),0x8A6A2E,r),rod(RG,[f_(0,0,.05),f_(0,-.24,.05)],[.022,.022],0x3A2A24,B,5)]
    q=np.arange(10)*2*np.pi/10
    for x,z,col in((-4.2,.8,0x7E3A34),(1.0,4.7,0x4A5A74)): m=loft(RG,[np.c_[np.cos(q)*r_,np.full(10,h),np.sin(q)*r_] for r_,h in((.36,0),(.35,.05),(.27,.10),(.10,.13))],[0x8A8490,col,0x9A94A2],B,crease=20);m.v=turn(20,9).apply(m.v)+V(x,.03,z);ms.append(m)
    ms+=skull((-3.6,0,-3.7),1.5,40,0x8A7E72,1.4)+ribs((4.0,0,-3.6),1.5,-40,6,0x7A6E64);
    for x,z,y,L in((-4.9,-.6,30,.6),(2.6,4.4,100,.5),(-.4,-5.0,70,.6)): r=turn(y);ms+=bonerod(r.apply(V(0,.05,-L/2))+V(x,0,z),r.apply(V(0,.05,L/2))+V(x,0,z),.044,0x8A7E72)
    s.mesh(ms,.35,dist=.3);return s.save('court4')
def court5():
    """круг некроманта: кольца чёрных плит под горящим знаком, между ними битый пол, кости лучами, черепа по краю"""
    s=S();rng=np.random.default_rng(5500);ms=[];D=(0x5C5468,0x4C465A,0x6A6076,0x544C62);OLD=(0x4A4458,0x564E62,0x403A4C)
    for r0,r1,n,miss,sp in((5.50,6.62,40,.08,.16),(1.92,2.72,18,.04,.18),(.42,1.12,8,0,.12)):
        for k in range(n):
            if rng.random()<miss: continue
            for q in(lambda P:split(P,rng) if rng.random()<sp else [P])(sector(r0,r1,k*2*np.pi/n,(k+1)*2*np.pi/n,.022)): ms.append(slab(q,.033,tuple_mix(D[int(rng.integers(4))],rng.uniform(.94,1.08)),rng,bevel=.05,lite=1.28))
    a=np.arange(12)*np.pi/6;ms.append(slab(np.c_[np.cos(a),np.sin(a)]*.37,.034,0x746A84,rng,chip=0,lite=1.25))
    for c in cells(rng,2.78,5.42,.82):      # битый пол: чем дальше от кольца, тем больше выбито
        r=np.linalg.norm(c.mean(0))
        if rng.random()<.16+.30*abs(np.sin(np.arctan2(*c.mean(0))*1.5+.6)): continue
        for q in(split(inset(ccw(c),.026),rng) if rng.random()<.2 else [inset(ccw(c),.026)]): ms.append(slab(q,.022,tuple_mix(OLD[int(rng.integers(3))],rng.uniform(.92,1.08)),rng,bevel=.045,mott=.09,tilt=.06,rough=.02,chip=.5,lite=1.2,step=.42))
    for r_,a0,a1 in((1.52,0,6.2832),(1.72,0,6.2832)): ms+=groove(arc(r_,a0,a1),.018,.012,0x9A8CB4,.0,0x241E30,False,.010)
    for k in range(12): a=k*np.pi/6;d=np.array([np.cos(a),np.sin(a)]);t=np.array([-d[1],d[0]]);ms+=groove(np.array([d*1.55,d*1.62+t*.05,d*1.69]),.014,.012,0x9A8CB4,0,0x241E30,False,.010)
    q=np.linspace(.6,9.6,40);ms+=groove(np.c_[np.cos(q),np.sin(q)]*(.028*q)[:,None],.016,.0355,0x2C2438,0,0x2C2438)      # завиток, вырезанный в среднем камне
    for k in range(14):
        a=(90+k*360/14+12.8)*np.pi/180;d=V(np.cos(a),0,np.sin(a));ms+=bonerod(d*3.05+V(0,.050,0),d*(3.05+.62)+V(0,.050,0),.040)
        if k%2: ms+=skull(tuple(d*4.0+V(0,.02,0)),1.05,90-np.degrees(a)+180,kind='man')
    for x,z in spots(rng,12,3.2,5.2,1.1): y=rng.uniform(0,360);r=turn(y);L=rng.uniform(.3,.5);ms+=bonerod(r.apply(V(0,.045,-L/2))+V(x,0,z),r.apply(V(0,.045,L/2))+V(x,0,z),.030,BONE2)
    for x,z in spots(rng,16,1.3,5.4,.9): q=rng.uniform(.05,.11);ms.append(rock(RG,V(x,q*.4,z),(q,q*.6,q*.85),OLD[int(rng.integers(3))],B,int(rng.integers(1e6)),turn(rng.uniform(0,90)),j=.12,sub=0,bev=.8))
    s.mesh(ms,.4,dist=.3);return s.save('court5')
# ---------- что стоит вокруг ----------
BARK=0x5E4634;BARK2=0x7A5C42;PALE=0xC9A070;HONEY=0xF0A830
def hump(parts,cell,tris,seed,noise=.03): return sculpt(RG,parts,cell,tris,noise=noise,nf=6,seed=seed,jit=.05,crease=26)
def hive():
    """колода диких пчёл: повалена и разодрана, мёд течёт на землю"""
    s=S();rng=np.random.default_rng(5630);n=12;a=np.arange(n)*2*np.pi/n;rg=lambda z,r,y=.42:np.c_[np.cos(a)*r,y+np.sin(a)*r,np.full(n,z)];ms=[loft(RG,[rg(-.85,.36),rg(-.80,.42),rg(.55,.40),rg(.62,.37),rg(.60,.29),rg(.05,.27)],[PALE,BARK2,BARK,PALE,0x4A3222],B,crease=24)]
    for z in(-.55,.25): ms.append(loft(RG,[rg(z-.05,.425),rg(z+.05,.425)],0x4A4C58,B,cap=False,crease=20))
    for k,(x,y,z) in enumerate(((0,.42,.45),(.13,.50,.50),(-.13,.50,.50),(0,.60,.47),(.13,.34,.50),(-.13,.34,.50),(0,.26,.48),(.22,.42,.46),(-.22,.42,.46))): m=rod(RG,[V(x,y,z-.1),V(x,y,z+.10)],[.078,.070],[(HONEY,0xF8C050,0xD88A20)[k%3]]*1,B,6,crease=10);m.em[:]=.25;ms.append(m)
    ms+=[rod(RG,[V(x,.24,.62),V(x*1.1,.10,.72),V(x*1.3,.01,.90)],[.035,.045,.05],HONEY,B,6) for x in(-.10,.12)];ms.append(fan(disc(rng,.42,.22,14,1)*np.array([1,.8])+np.array([.02,1.10]),.02,0xF0A830,edge=0xC87E1E,rise=.02))
    for sg in(-1,1): ms.append(rod(RG,[V(sg*.42,-.03,-.4),V(sg*.42,.25,-.42)],[.07,.05],BARK,B,5))
    r=turn(35,0,4);ms.append(loft(RG,[r.apply(ring(V(0,0,0),.40,12))+V(.85,.06,.55),r.apply(ring(V(0,.07,0),.38,12))+V(.85,.06,.55)],[BARK2,PALE],B,crease=20))
    for k in range(8): t=k*2.4;L=V(np.cos(t)*.55,.78+.22*np.sin(k*1.9),np.sin(t)*.45+.35);ms.append(rock(RG,L,(.035,.028,.050),(0xF0B830,0x2A2226)[k%2],B,k,turn(k*70),j=.03,sub=0))
    s.mesh(ms,.6,moss=(0x5E7E36,.93,3.),dist=.5);return s.save('hive0')
def incised(at,k,y,lines,col=AMB,w=.035,tilt=0,em=.85):
    """знак на передней грани камня: ломаные линии в плоскости XY"""
    o=[];r=turn(y,tilt)
    for l in lines:
        for a,b in zip(l[:-1],l[1:]):
            a_=np.array(a)*k;b_=np.array(b)*k;d=b_-a_;L=np.linalg.norm(d);an=np.degrees(np.arctan2(d[1],d[0]));m=slat((0,0,0),(L/2+w*.5,w,.02),col,turn());m.v=r.apply(R.from_euler('z',an,degrees=True).apply(m.v)+V(*(a_+b_)/2,0))+V(*at);m.em[:]=em;o.append(m)
    return o
def shard(p,d,L,r,col=(0x1C6496,0x3F9FD0,0x9ADCF2,0xDDF5FC),em=.12):
    d=V(*d)/np.linalg.norm(d);p=V(*p);return gem(RG,np.random.default_rng(int(abs(p@V(311,177,97)+L*1000))+7),p-d*.1,d,L+.1,r,col,n=6,edge=0xF4FCFF,face=.18,flat=.92,tip='point',ems=(em,em),glint=.5)
def icethrone():
    """ледяной трон: спинка веером из сосулек, волчьи шкуры на сиденье"""
    s=S();rng=np.random.default_rng(5800);ms=[]
    for k,(x,h,r_) in enumerate(((0,2.9,.24),(-.32,2.5,.20),(.32,2.55,.20),(-.62,1.95,.18),(.62,2.0,.18),(-.92,1.35,.16),(.92,1.40,.16))): ms.append(shard((x*.72,.0,-.42),(x*.34,1,-.10),h,r_))
    ms.append(rock(RG,V(0,.10,.05),(1.10,.16,.86),0xCFE2F0,B,5801,j=.05,bev=.5));ms.append(rock(RG,V(0,.42,-.02),(.62,.26,.50),ICE2,B,5802,j=.04,bev=.45));ms.append(rock(RG,V(0,1.05,-.32),(.52,.62,.13),ICE,B,5803,j=.05,bev=.5))
    for sg in(-1,1): ms.append(rock(RG,V(sg*.68,.62,.02),(.15,.40,.46),ICE,B,5804,j=.05,bev=.5));ms.append(shard((sg*.70,.90,.38),(sg*.2,.75,.55),.52,.09));ms.append(rock(RG,V(sg*.68,1.04,.10),(.19,.06,.44),ICE3,B,5806,j=.05,bev=.5))
    ms.append(hump([ell((0,.70,.05),(.50,.09,.42),0xDCE6EF,B,k=.04),ell((0,.55,.46),(.42,.20,.10),0xB9C4D2,B,k=.05)],.05,220,7,.02))
    g=shard((0,1.62,-.18),(0,1,0),.36,.13,(0x4AB4F0,0x9ADCFF,0xE8F6FF),.75);ms.append(g)
    for k in range(9): t=k*.70;q=rng.uniform(.20,.42);ms.append(rock(RG,V(np.cos(t)*1.10,.02,np.sin(t)*.85),(q,q*.38,q*.7),0xEEF4FA,B,5810+k,turn(k*50),j=.08))
    ice=[m for m in ms if np.max(m.em)>.05];s.mesh(ice,.5,dist=.6);s.mesh([m for m in ms if np.max(m.em)<=.05],.55,moss=(SNOW,.90,4.),dist=.7);return s.save('icethrone0')
def frozen(i):
    """прежний искатель, схваченный льдом по пояс"""
    from sights import figure,reach
    s=S();rng=np.random.default_rng(5820+i);ms=[]
    def pose(H):
        if i==0: a,_=reach(H,'.R',(-.34,1.75,.34),(-1,-.3,0));b,_=reach(H,'.L',(.26,1.35,.42),(1,-.6,0));return {**a,**b,'Head':turn(-14,-12)}
        a,_=reach(H,'.R',(-.20,1.42,.40),(-1,-.6,0));b,_=reach(H,'.L',(.22,1.42,.40),(1,-.6,0));return {**a,**b,'Head':turn(16,14),'Neck':turn(0,10)}
    m,H=figure(('klyk','veresk')[i],pose,1.12,1300,7+i);m.fc=np.clip(m.fc.mean(1)[:,None]*np.array([.62,.86,1.10])+np.array([.02,.03,.04]),0,1);ms.append(m)
    for k in range(13): t=k*2.399;u=.16+.26*(k%3)/2;h=rng.uniform(.55,1.35)*(1-.25*(k%3)/2);ms.append(shard((np.cos(t)*u,0,np.sin(t)*u*.85),(np.cos(t)*.28,1,np.sin(t)*.28),h,rng.uniform(.13,.20)))
    ms.append(rock(RG,V(0,.12,0),(.62,.22,.55),0xCFE2F0,B,5830+i,j=.08))
    s.mesh(ms[1:-1],.5,dist=.6);s.mesh([ms[0],ms[-1]],.55,moss=(SNOW,.80,3.),dist=.6);return s.save(f'frozen{i}')
def icefan():
    """торосы: лёд вздыбился веером наружу"""
    s=S();rng=np.random.default_rng(5840);ms=[]
    for k in range(9): x=(k-4)*.235;h=1.9-.36*abs(k-4)+rng.uniform(-.15,.25);ms.append(shard((x,0,-.05+.10*(k%2)),(x*.75,1.5,-.55-.25*(k%2)),h,rng.uniform(.13,.21)))
    for k in range(5): x=(k-2)*.42;ms.append(shard((x,0,.28),(x*.8,1,.55),rng.uniform(.4,.75),.11))
    for k in range(7): x=(k-3)*.34;q=rng.uniform(.18,.32);ms.append(pillow(x,.0,rng.uniform(-.1,.45),q*1.15,rng,.42,.15,sz=.75))
    s.mesh(ms[:14],.5,dist=.6);s.mesh(ms[14:],.4,dist=.3);return s.save('icefan0')
def colossus():
    """голова древнего царя, ушедшая в песок по подбородок, в короне-скорпионе"""
    s=S();rng=np.random.default_rng(5900);ms=[];C=0xD8B47A;C2=0xC79E62;tl=turn(-10,-6,9)
    f=[box((0,.86,.02),(.60,.78,.44),C,B,rd=.20,k=.08),ell((0,.62,.34),(.46,.52,.30),C,B,k=.10),ell((0,.78,.66),(.115,.26,.12),C,B,k=.05),ell((0,.42,.60),(.22,.055,.10),C2,B,k=.03),ell((0,.31,.58),(.18,.050,.09),C2,B,k=.03),ell((0,.12,.48),(.24,.16,.18),C,B,k=.07),cone((-.42,1.10,.46),(.42,1.10,.46),.075,.075,C,B,k=.05)]
    f+=[ell((sg*.25,.92,.52),(.13,.075,.10),0,B,k=.03,sub=True) for sg in(-1,1)];ms.append(sculpt(RG,f,.05,1100,noise=.012,nf=7,crease=22))
    for sg in(-1,1):
        e=rock(RG,V(sg*.25,.915,.475),(.10,.055,.05),0x3CE0C8,B,3,j=.02);e.em[:]=.6;ms.append(e)
        for k in range(7): ms.append(slat((sg*(.70+.012*k),1.42-.215*k,.10-.02*k),(.13+.035*np.sin(k*.5),.095,.34),(0x2E8A8C,GOLD)[k%2],turn(0,0,sg*(6-2*k))))       # полосатый платок
    for k in range(6): a=(k-2.5)*.42;ms.append(slat((np.sin(a)*.62,1.55,.02+np.cos(a)*.44),(.14,.12,.05),(GOLD,0x2E8A8C)[k%2],turn(np.degrees(a))))
    P=[V(0,1.62,.50),V(0,1.95,.52),V(0,2.22,.32),V(0,2.30,.02),V(0,2.12,-.10)];ms+=[rod(RG,[P[i],P[i+1]],[.10-.012*i,.092-.012*i],(GOLD,0xE8B84A)[i%2],B,7,crease=20) for i in range(3)];ms.append(rod(RG,[P[3],P[3]+V(0,.02,.20),P[3]+V(0,-.16,.30)],[.07,.05,.004],0x3CE0C8,B,6));ms[-1].em[:]=.5
    for sg in(-1,1): ms.append(rod(RG,[V(sg*.10,1.60,.52),V(sg*.36,1.72,.60),V(sg*.46,1.62,.80)],[.05,.06,.045],GOLD,B,6));ms+=[rod(RG,[V(sg*.46,1.62,.80),V(sg*(.40+.12*j),1.60,.98)],[.045,.006],GOLD,B,5) for j in(0,1)]
    for m in ms: m.v=tl.apply(m.v)+V(0,-.10,0)
    for k in range(9): t=k*.70;q=rng.uniform(.45,.80);ms.append(rock(RG,V(np.cos(t)*.95,-.04,np.sin(t)*.72+.1),(q,.13+.10*rng.random(),q*.7),0xDDB87C,B,5910+k,turn(k*40),j=.06))
    for x,z,q in((1.25,.95,.24),(-1.20,.90,.18),(1.45,.35,.14)): ms.append(rock(RG,V(x,q*.4,z),(q,q*.7,q*.8),C2,B,int(x*50+99),turn(x*60),j=.14,bev=.55))
    s.mesh(ms,.7,dist=.7);return s.save('colossus0')
def clutch():
    """кладка скорпионов в песчаной лунке: внутри яиц теплится зелень"""
    s=S();rng=np.random.default_rng(5950);ms=[]
    for k in range(12): t=k*.5236;ms.append(rock(RG,V(np.cos(t)*.78,.03,np.sin(t)*.72),(.34,.17+.08*rng.random(),.26),0xD6B074,B,5960+k,turn(90-np.degrees(t)),j=.08))
    for k,(x,z,h) in enumerate(((0,0,.40),(.30,.14,.32),(-.28,.18,.34),(.10,-.32,.30),(-.24,-.22,.28),(.36,-.18,.26),(.04,.40,.27))):
        n=8;q=np.arange(n)*2*np.pi/n;r=turn(k*40,rng.uniform(-14,14),rng.uniform(-14,14));pr=((0,.45),(.25,.80),(.55,.88),(.82,.55),(1.,.06));L=[r.apply(np.c_[np.cos(q)*h*.62*w,np.full(n,h*1.5*u),np.sin(q)*h*.62*w])+V(x,.03,z) for u,w in pr];ms.append(loft(RG,L,[0x4A3868,0x6A4A8A,0x7E5C9E,0x9A78B8],B,crease=30))
        for j in range(3): t=j*2.09+k;p=r.apply(V(np.cos(t)*h*.545,h*(.70+.15*j),np.sin(t)*h*.545))+V(x,.03,z);m=rock(RG,p,(h*.13,h*.16,h*.13),0x8CF050,B,k*3+j,j=.03,sub=0);m.em[:]=.8;ms.append(m)
    ms+=bonerod((.95,.05,.55),(1.25,.05,.15),.036);s.mesh(ms,.65,dist=.5);return s.save('clutch0')
def nest():
    """гнездо из обугленных стволов, в нём три горячих яйца"""
    s=S();rng=np.random.default_rng(6010);ms=[]
    for lv in range(3):
        for k in range(11): t=(k+.5*(lv%2))*2*np.pi/11+rng.uniform(-.06,.06);u=t+.62;r0=1.02-.05*lv;y=.10+.17*lv;p=V(np.cos(t)*r0,y+rng.uniform(-.04,.04),np.sin(t)*r0);q=V(np.cos(u)*r0*1.03,y+.12+rng.uniform(-.04,.05),np.sin(u)*r0*1.03);e=(q-p);ms.append(rod(RG,[p-e*.22,(p+q)/2+V(np.cos((t+u)/2),0,np.sin((t+u)/2))*.05,q+e*.30],[.085,.078,.028],(0x3A3034,0x4A3E40,0x2E262A)[int(rng.integers(3))],B,5))
    ms.append(rock(RG,V(0,.10,0),(.88,.16,.86),0x4A3A38,B,6011,j=.06))
    for k in range(9): t=k*.7;m=rock(RG,V(np.cos(t)*.62,.24,np.sin(t)*.60),(.10,.06,.09),0xFF7A2A,B,6020+k,turn(k*30),j=.14,sub=0);m.em[:]=.85;ms.append(m)
    n=9;a=np.arange(n)*2*np.pi/n
    for k,(x,z,h) in enumerate(((-.28,.12,.50),(.30,.18,.46),(.02,-.32,.54))):
        r=turn(k*50,(8,-10,6)[k],(-9,8,3)[k]);L=[r.apply(np.c_[np.cos(a+.2*j)*h*.52*w,np.full(n,h*1.45*u),np.sin(a+.2*j)*h*.52*w])+V(x,.20,z) for j,(u,w) in enumerate(((0,.42),(.2,.80),(.45,.95),(.70,.78),(.90,.42),(1.,.06)))];m=loft(RG,L,[0x8A2E28,0xA83A2C,0xC04A30,0xD8683A,0xF09A50],B,crease=14);ms.append(m)
        for j in range(5): t=j*1.257+k;p=r.apply(V(np.cos(t)*h*.50,h*(.45+.13*(j%3)),np.sin(t)*h*.50))+V(x,.20,z);e=rock(RG,p,(h*.09,h*.15,h*.09),0xFFB040,B,j+k*7,turn(j*50),j=.05,sub=0);e.em[:]=.85;ms.append(e)
    for k in range(5): t=k*1.256+.4;d=V(np.cos(t),0,np.sin(t));ms.append(rod(RG,[d*1.05+V(0,.10,0),d*1.42+V(0,.75,0),d*1.22+V(0,1.32,0)],[.085,.070,.008],0xC4B498,B,6))      # бивни по краю
    s.mesh(ms,.75,dist=.6);return s.save('nest0')
def pike():
    """частокол из копий и щитов: всё, что осталось от прежних отрядов"""
    s=S();rng=np.random.default_rng(6030);ms=[]
    for k,(x,z,lx,lz,h) in enumerate(((0,0,.10,-.06,2.35),(.30,.12,.30,.10,1.95),(-.28,.08,-.34,.12,2.05),(.12,-.26,.16,-.36,1.75))):
        d=V(lx,1,lz);d/=np.linalg.norm(d);p=V(x,-.05,z);ms.append(rod(RG,[p,p+d*h*.86],[.034,.028],(0x4A3A34,0x3A2E2C)[k%2],B,5));ms.append(blade(RG,p+d*h*.84,d,(1,0,0),.34,.075,.022,0x6E6874,0xA8A2B0,B,tip=.45))
        if k<3:
            q=[p+d*h*(.80-.05*j)+V(0,-.02*j,0)+V(.20*j*(.8 if k%2 else -.8),-.05*j*j,.06*np.sin(j*1.5)) for j in range(4)];v=np.array([w+V(0,s_*(.15-.02*j),0) for j,w in enumerate(q) for s_ in(-1,1)]);f=[];[f.extend([[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]) for i in range(3)];f=np.array(f);c=np.tile(hexc((0x8A2E34,0x4A5A74,0x7A5A2C)[k]),(6,1))*np.repeat([1,.85,1.05],2)[:,None];w=wrow(RG,8,B);ms+=[M(v,f,c,w,None,40),M(v-V(0,0,.004),f[:,::-1],c*.8,w,None,40)]
    n=10;q=np.arange(n)*2*np.pi/n
    for x,z,y,col in((.42,.42,24,0x7E3A34),(-.46,.34,-30,0x4A5A74)):
        r=turn(y,62);L=[r.apply(np.c_[np.cos(q)*r_,np.full(n,h),np.sin(q)*r_])+V(x,.33,z) for r_,h in((.36,0),(.35,.05),(.26,.09),(.09,.13))];ms.append(loft(RG,L,[0x8A8490,col,0x9A94A2],B,crease=20))
    ms+=skull((.05,.02,.62),1.1,8,0xB4A898,kind='man')
    for k in range(7): t=k*.9;q_=rng.uniform(.12,.22);ms.append(rock(RG,V(np.cos(t)*.42,q_*.3,np.sin(t)*.40),(q_,q_*.6,q_*.85),CHAR[k%3],B,6040+k,turn(k*37),j=.16,sub=0,bev=.8))
    s.mesh(ms,.6,dist=.5);return s.save('pike0')
def bonethrone():
    """костяной трон: спинка из рёбер, черепа на подлокотниках, зелёный камень"""
    s=S();rng=np.random.default_rng(6100);ms=[]
    for y,w,d in((.10,1.05,.85),(.30,.82,.66)): ms.append(rock(RG,V(0,y,0),(w,.12,d),0x4A464E,B,6101+int(w*9),j=.04,bev=.42))
    ms.append(rock(RG,V(0,.62,.0),(.52,.22,.46),0x5A545E,B,6103,j=.04,bev=.45));ms.append(rock(RG,V(0,1.35,-.36),(.44,.75,.11),0x3E3A44,B,6104,j=.05,bev=.45))
    for k in range(7):
        x=(k-3)/3;ms.append(rod(RG,[V(x*.34,.75,-.30),V(x*.80,1.55-.20*abs(x),-.42),V(x*.92,2.25-.45*abs(x),-.30),V(x*.62,2.75-.62*abs(x),-.05)],[.065,.060,.045,.008],(BONE,BONE2)[k%2],B,6))
    for sg in(-1,1): ms.append(rock(RG,V(sg*.58,.92,.06),(.12,.11,.44),0x4A464E,B,6106,j=.04,bev=.45));ms+=skull((sg*.58,1.00,.36),1.35,sg*12,horns=.8,glow=0x5CF08A);ms+=bonerod((sg*.62,.40,.40),(sg*.60,.86,.36),.05)
    e=crystal_(V(0,1.95,-.20),.17,.26,0x5CF08A);ms.append(e);ms+=skull((0,.42,.72),1.6,0,glow=0x5CF08A,kind='man',tris=220)
    for k in range(9): t=k*.70;ms+=skull((np.cos(t)*1.12,.0,np.sin(t)*.92),rng.uniform(.9,1.2),90-np.degrees(t)+rng.uniform(-25,25),(BONE,BONE2)[k%2],kind='man')
    s.mesh(ms,.7,dist=.6);return s.save('bonethrone0')
def crystal_(c,r,h,col): m=rod(RG,[c-V(0,h,0),c,c+V(0,h,0)],[.004,r,.004],[tuple_mix(col,.8),col],B,6,crease=8);m.em[:]=.8;return m
def pyre():
    """жаровня на груде черепов, пламя зелёное"""
    s=S();rng=np.random.default_rng(6110);ms=[]
    for lv,(n,r_) in enumerate(((8,.44),(6,.30),(4,.16))):
        for k in range(n): t=k*2*np.pi/n+lv*.4;ms+=skull((np.cos(t)*r_,.165*lv,np.sin(t)*r_),1.25,90-np.degrees(t)+rng.uniform(-12,12),(BONE,BONE2,0xD4C6AA)[k%3],kind='man')
    q=np.arange(9)*2*np.pi/9;g=lambda y,r:np.c_[np.cos(q)*r,np.full(9,y),np.sin(q)*r];ms.append(rod(RG,[V(0,.3,0),V(0,.95,0)],[.09,.06],0x3A3540,B,6));ms.append(loft(RG,[g(.92,.10),g(1.02,.28),g(1.18,.36),g(1.185,.29),g(1.10,.24)],[0x3A3540,0x4E4856,0x5E5866,0x1E2A22],B,crease=22))
    for k in range(4): t=k*np.pi/2+.4;d=V(np.cos(t),0,np.sin(t));ms.append(rod(RG,[d*.33+V(0,1.15,0),d*.44+V(0,1.36,0),d*.36+V(0,1.56,0)],[.035,.030,.004],0x3A3540,B,5))
    # пламя рисуют листы (Flame.cs), здесь только угли в чаше
    m=loft(RG,[g(1.10,.245),g(1.13,.13),g(1.14,.02)],[0x2E8A5A,0x5CF0A0,0xA8FFC8],B,crease=40);m.em[:]=.9;ms.append(m)
    for k in range(6): t=k*1.05+.3;ms.append(rock(RG,V(np.cos(t)*.15,1.13,np.sin(t)*.15),(.055,.038,.050),(0x22342C,0x2C4238)[k%2],B,6120+k,j=.12,sub=0))
    s.mesh(ms,.65,dist=.45);return s.save('pyre0')
BUILD={**{'hive0':(hive,),'icethrone0':(icethrone,),'frozen0':(frozen,0),'frozen1':(frozen,1),'icefan0':(icefan,),
 'colossus0':(colossus,),'clutch0':(clutch,),'nest0':(nest,),'pike0':(pike,),'bonethrone0':(bonethrone,),'pyre0':(pyre,)},**{f'court{i}':(globals()[f'court{i}'],) for i in range(6)}}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
