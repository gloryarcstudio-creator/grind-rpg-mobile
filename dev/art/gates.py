"""Ворота между землями. gateK — столбы и перекладина, стоят всегда. leafK — одна створка: петля в начале координат,
полотно идёт к -x (в игре это +x), обе стороны одинаковые, вторую створку игра получает поворотом на 180 градусов.
sealK_l и sealK_r — половины печати босса, chain0 — цепь от столба к печати (тоже к -x).
K: 0 лес и каменоломня, 1 перевал, 2 пески, 3 гора, 4 погост; seal5 — корона VIP-калитки. Знаки выдуманы.
gates.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from courts import *
from props import block,timber,cut,moss as mossy,upper
from titan import HOT
from relics import horn
SAN_=(0xD9AE72,0xC89A5E,0xE4BF88,0xCFA268);TEAL=0x2E8C8A;GLD=0xE0B04A;RUST=0xB4442E;BAS=(0x4E444C,0x443B44,0x5A4F56);STO=(0x8A8391,0x7C7586,0x99929E,0x837C88);GRA=(0x56657F,0x4A5872,0x64738F,0x505F7A)
FEL=(0x3A3E4A,0x4C5160);IN=2.42;W=2.39       # внутренняя грань столба и длина створки
def rope(c,r,n=3,axis=(0,1,0),t=.030,col=ROPE,sy=1.):
    """обвязка: n витков вокруг бревна"""
    ax=V(*axis);o=[]
    for i in range(n):
        q=ring(V(*c)+ax*(i-(n-1)/2)*t*1.9,r,12,axis);q=np.vstack([q,q[:1]]);o.append(rod(RG,q,[t]*13,tuple_mix(col,(1,.86,.94)[i%3]),B,5,crease=40))
    return o
def rivet(p,r=.045,col=0x7A8294,z=-1): return rod(RG,[V(*p),V(p[0],p[1],p[2]+z*.035)],[r,r*.5],col,B,6,crease=24)
def ear(P):
    """треугольники простого контура"""
    P=np.array(P,float);x=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);n=len(P);I=list(range(n));area=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
    if area<0: I=I[::-1]
    T=[]
    while len(I)>3:
        for k in range(len(I)):
            a,b,c=I[k-1],I[k],I[(k+1)%len(I)]
            if x(P[a],P[b],P[c])<=1e-9: continue
            if any(x(P[a],P[b],P[j])>=0 and x(P[b],P[c],P[j])>=0 and x(P[c],P[a],P[j])>=0 for j in I if j not in(a,b,c)): continue
            T.append([a,b,c]);I.pop(k);break
        else: break
    if len(I)==3: T.append(I)
    return T
def prism(P,z0,z1,col,em=0,edge=None):
    """плоская фигура, лицом к -z. z1 — перед, z0 — зад"""
    P=np.array(P,float);n=len(P);v=np.vstack([np.c_[P,np.full(n,z1)],np.c_[P,np.full(n,z0)]]);T=ear(P);f=[list(t) for t in T];c=[col]*len(f);e=[em]*len(f);area=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
    for i in range(n):
        j=(i+1)%n;f+=[[i,j,n+j],[i,n+j,n+i]];c+=[edge or tuple_mix(col,.62)]*2;e+=[em*.5]*2
    f=np.array(f);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);k=len(T);b=np.zeros(len(f),bool);b[:k]=w[:k,2]>0
    for q in range(k,len(f)):
        i=(q-k)//2;d=P[(i+1)%n]-P[i];out=np.array([d[1],-d[0],0])*(1 if area>0 else -1);b[q]=w[q]@out<0
    f[b]=f[b][:,[0,2,1]];return M(v,f,np.array([hexc(x) for x in c]),wrow(RG,2*n,B),np.array(e,float),8)
def strip(P,w):
    """ломаная шириной w → контур"""
    P=np.array(P,float);w=np.broadcast_to(np.asarray(w,float),(len(P),));d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];s=np.c_[-d[:,1],d[:,0]]*w[:,None]/2;return np.vstack([P+s,(P-s)[::-1]])
oval=lambda x,y,a,b,n=8:np.array([(x+np.cos(t)*a,y+np.sin(t)*b) for t in np.arange(n)*2*np.pi/n])
flip=lambda ms,ang=180:[setattr(m,'v',turn(ang).apply(m.v)) or m for m in ms]
def both(f):
    """деталь на обеих сторонах створки: f(z) строит её лицом к z=-1 или z=1"""
    return f(-1)+f(1)
# ---------- печати ----------
JAG=((0,-.60),(.075,-.36),(-.085,-.13),(.085,.10),(-.07,.32),(.05,.60))
def sign(i):
    """правая половина знака: (контур, насколько выпуклый). Левая — её отражение"""
    if i==0: return [([(0,-.33),(.11,-.35),(.23,-.27),(.25,-.15),(.15,-.03),(0,.02)],0)]+[(oval(x,y,a,b),0) for x,y,a,b in((.095,.17,.066,.092),(.265,.07,.060,.085))]+[([(x-.032,y),(x+.032,y),(x+.03,y+.15)],0) for x,y in((.10,.28),(.29,.175))]
    if i==1: return [([(0,.17),(.12,.13),(.32,.24),(.36,.37),(.12,.27),(0,.30)],0),([(.07,.02),(.21,.12),(.29,.10),(.24,-.02),(.12,-.05)],0),([(0,-.15),(.24,-.09),(.29,-.21),(.20,-.34),(.145,-.24),(.075,-.36),(0,-.27)],0)]
    if i==2:
        o=[([(0,-.44),(.032,-.40),(.032,.40),(0,.44)],0)]
        for a in(30,-30):
            d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);o.append((strip([d*.04,d*.24,d*.43],(.06,.06,.035)),0))
            for g in(-1,1): e=np.radians(a+g*52);o.append((strip([d*.23,d*.23+np.array([np.cos(e),np.sin(e)])*.13],(.05,.028)),0))
        for y in(.22,-.22): o.append((strip([(.02,y),(.115,y*1.36)],(.05,.028)),0))
        return o
    if i==3: return [([(0,.12),(.11,.10),(.15,.0),(.11,-.10),(0,-.14)],0),([(0,-.17),(.075,-.17),(.065,-.25),(0,-.25)],0),([(0,-.28),(.055,-.28),(.045,-.35),(0,-.35)],0),([(0,-.37),(.06,-.38),(0,-.49)],0),(strip([(.11,.09),(.24,.13),(.27,.23)],(.055,.05,.05)),0),
        ([(.24,.22),(.15,.33),(.20,.46),(.25,.35),(.30,.48),(.38,.36),(.33,.23)],0)]+[(strip(p,(.040,.036,.020)),0) for p in([(.13,.03),(.28,.05),(.40,-.03)],[(.13,-.03),(.27,-.06),(.36,-.19)],[(.11,-.09),(.21,-.17),(.24,-.32)])]
    if i==4: return [([(0,.13),(.07,.22),(.14,.17),(.22,.31),(.37,.45),(.35,.24),(.27,.05),(.17,-.07),(.13,-.25),(.055,-.38),(0,-.40)],0),([(.055,.02),(.19,.11),(.17,.0),(.10,-.03)],1),([(.03,-.27),(.085,-.24),(.075,-.31)],1)]
    return [([(0,-.25),(.29,-.25),(.36,.17),(.19,.0),(0,.31)],0),([(0,-.13),(.065,-.13),(.065,-.03),(0,.03)],1),(oval(.18,-.13,.04,.05,6),1)]
SEAL=[(0x5E5148,0x3C4048,0xFFB03A),(0x837C88,0x5A5566,0xFFC24A),(0x4E86B4,0xC4E6F6,0xE4FAFF),(0xC49A5A,0x6A4A8A,0xC57CFF),(0x3A3236,0xC98A32,0xFF6A26),(0xB8862E,0xF0CC62,0xFFF2B8)]
def seal(i,side):
    s=S();ms=[];sg=1 if side=='r' else -1;pl,rm,gl=SEAL[i];rng=np.random.default_rng(4100+i);R0=.60
    arc=[(sg*np.sin(t)*R0,-np.cos(t)*R0) for t in np.linspace(.10,np.pi-.10,9)];jag=[(x,y) for x,y in JAG][::-1]
    ms.append(prism([JAG[0]]+arc+jag[:-1],.05,-.045,pl,0,tuple_mix(pl,.7)))
    a=np.linspace(.12,np.pi-.10,11);ms.append(rod(RG,[V(sg*np.sin(t)*.585,-np.cos(t)*.585,-.035) for t in a],[.082]*11,rm,B,10 if i==5 else 6,crease=60 if i==5 else 34))
    for t in(.55,1.05,1.57,2.09,2.59): ms.append(rivet((sg*np.sin(t)*.585,-np.cos(t)*.585,-.105),.042,tuple_mix(rm,1.35)))
    e=np.linspace(.18,np.pi-.18,9);ms.append(rod(RG,[V(sg*np.sin(t)*.475,-np.cos(t)*.475,-.050) for t in e],[.013]*9,gl,B,4,em=.8))
    for P,deep in sign(i): P=np.array(P)*np.array([sg,1]);ms.append(prism(P,-.03,-.085 if deep else -.070,tuple_mix(pl,.42) if deep else gl,0 if deep else 1,tuple_mix(gl,.55)))
    if i==5:
        for m in ms: m.em[:]=np.where(m.em>.05,m.em,5.2/255)       # печать сокровищницы золотая и блестит
    s.mesh(ms,.35,dist=.25);return s.save(f'seal{i}_{side}')
def chain(i=0):
    """цепь длиной 2.05 от столба к печати, чуть провисла"""
    s=S();ms=[];n=13;L=2.05;p=lambda t:V(-L*t,-.17*np.sin(np.pi*t),0)
    for k in range(n):
        t=(k+.5)/n;c=p(t);d=p(t+.01)-p(t-.01);d/=np.linalg.norm(d);u=V(0,0,1) if k%2 else np.cross(d,V(0,0,1));a=np.arange(7)*2*np.pi/6
        ms.append(rod(RG,[c+d*np.cos(q)*.112+u*np.sin(q)*.064 for q in a],[.024]*7,FEL[1] if k%2 else 0x5E6474,B,4,crease=40))
    s.mesh(ms,.3,dist=.15);return s.save('chain0')
# ---------- лес и каменоломня: брёвна ----------
def frame0():
    rng=np.random.default_rng(4000);s=S();ms=[];logs=[]
    for g in(-1,1):
        x=g*2.80
        for dx,dz,h,r in((0,0,3.55,.34),(g*.42,.16,2.45,.25),(g*.22,-.34,1.35,.20)):
            t=timber(rng,[V(x+dx,-.08,dz),V(x+dx+.02,h*.45,dz),V(x+dx,h,dz)],[r*1.10,r,r*.95]);ms.append(t);logs.append(t);ms+=cut(V(x+dx,h-.004,dz),V(x+dx,h+1,dz),r*.90,rng)
        ms+=rope((x+g*.12,1.05,-.02),.47,3,t=.036)+rope((x,2.86,0),.375,3)
        for k in range(4): a=k*1.7+g;ms.append(rock(RG,V(x+np.cos(a)*.52,.06,np.sin(a)*.44),(.20,.14,.18),STO[k%4],B,4001+k*3+g,EU(0,k*70,0),j=.14))
        ms+=lantern(RG,(g*1.98,2.92,-.30),B,2.6)
        ms.append(timber(rng,[V(g*2.62,2.28,-.02),V(g*1.98,3.02,-.02)],[.095,.085],(0x7A5742,0x6B4C3A),7))
    for y,z,r,b in((3.10,0,.215,.05),(3.50,.04,.175,-.04)): t=timber(rng,[V(-3.45,y+b,z),V(-1.2,y,z),V(1.2,y+b*.4,z),V(3.45,y-b*.5,z)],[r,r*1.04,r,r*.94],(0x7A5742,0x6B4C3A));ms.append(t);logs.append(t);ms+=cut(V(-3.44,y+b,z),V(-4,y+b,z),r*.92,rng)+cut(V(3.44,y-b*.5,z),V(4,y-b*.5,z),r*.86,rng)
    for x in(-2.80,2.80,-.02): ms+=rope((x,3.30,.02),.40 if x>-1 and x<1 else .43,2,(1,0,0),.034)
    ms+=put(skull((0,0,0),2.5,0,BONE,0,kind='bear'),(0,3.20,-.30),0,1.,turn(180,18))       # медвежий череп на перекладине
    AN=(0x6E5638,0xB09468,0xF0E2C0)       # рога лося: ствол и три отростка
    for g in(-1,1): ms+=[horn([V(g*.22,3.48,-.18),V(g*.52,3.60,-.24),V(g*.86,3.86,-.22),V(g*1.00,4.24,-.12),V(g*.92,4.56,-.02)],[.070,.062,.050,.034,.004],AN,.7,7,3)]+[horn([V(*a),V(*b),V(*c)],[.044,.032,.004],AN[1:],0,6,2) for a,b,c in(((g*.50,3.60,-.24),(g*.50,3.80,-.34),(g*.42,4.00,-.36)),((g*.84,3.84,-.22),(g*1.08,3.96,-.28),(g*1.24,4.18,-.26)),((g*.97,4.14,-.15),(g*1.18,4.32,-.12),(g*1.26,4.54,-.04)))]
    s.mesh(ms,.6,dist=.6)
    for t in logs: mossy(s,rng,upper(t,rng,44,.45),2,.24,(0x66883A,0x7A9A42,0x587A36),'green',.10)
    return s.save('gate0')
def leaf0():
    rng=np.random.default_rng(4010);s=S();ms=[];H=(2.42,2.60,2.48,2.66,2.52);w=W/5
    for k,h in enumerate(H):
        x=-(k+.5)*w;c=(0x8A5C3C,0x7A4E34,0x946844)[k%3];p=[(x-w*.47,.10),(x+w*.47,.10),(x+w*.47,h-.24),(x+.02,h),(x-w*.47,h-.22)]
        cn=np.array([x,1.2]);F=lambda q,z:np.c_[(np.array(p)-cn)*q+cn,np.full(5,z)];m=loft(RG,[F(.90,-.098),F(1,-.06),F(1,.06),F(.90,.098)],[tuple_mix(c,1.12),c,tuple_mix(c,1.12)],B,crease=14);z=m.v[m.f].mean(1);m.fc=np.clip(m.fc*(1+.13*np.sin(z[:,1]*7+k*2))[:,None],0,1);ms.append(m)
        for sd in(-1,1):       # трещины вдоль доски
            for q in range(2): a=rng.uniform(-.13,.13);y=rng.uniform(.4,1.5);ms.append(rod(RG,[V(x+a,y,sd*.096),V(x+a+rng.uniform(-.02,.02),y+rng.uniform(.35,.7),sd*.096)],[.010,.004],0x4A2E20,B,3))
    def side(z):
        o=[plank(rng,(-W/2,1.26,z*.135),(1.36,.105,.035),0x6A4630)];o[0].v=turn(0,0,-z*0+(-37)).apply(o[0].v-V(-W/2,1.26,0))+V(-W/2,1.26,0)
        for y in(.50,2.02):
            o.append(loftbox3(RG,V(-1.06,y,z*.165),V(1.07,.085,.022),FEL[0],B));o.append(rod(RG,[V(-2.10,y,z*.165),V(-2.34,y,z*.165)],[.12,.01],FEL[0],B,4,crease=10,sy=.3))
            o+=[rivet((-.16-.47*q,y,z*.185),.048,0x8E96A8,z) for q in range(5)]
        o+=[rod(RG,[V(-2.12+np.sin(q)*.12,1.28-np.cos(q)*.12,z*.17) for q in np.linspace(0,2*np.pi,11)],[.024]*11,0x8E96A8,B,5)];return o
    ms+=both(side);s.mesh(ms,.55,dist=.4);return s.save('leaf0')
# ---------- перевал: камни каменоломни подо льдом ----------
def frost(s,m,rng,n=36,only=None):
    """шапка снега на верхних гранях"""
    from scipy.spatial.transform import Rotation as R
    U=[u for u in upper(m,rng,n*4,.55) if only is None or only(u[0])][:n]
    if not U: return
    q=sculpt(RG,[ell(x+nn*.01,(.20*(.8+.5*rng.random()),.075,.18*(.8+.5*rng.random())),0xEAF2FA,B,k=.09) for x,nn,_ in U],.05,int(n*9),crease=70);s.mesh([q],.4,dist=.3)
def icicle(p,L,r=.055): return rod(RG,[V(*p),V(p[0],p[1]-L*.35,p[2]),V(p[0]+.01,p[1]-L,p[2])],[r,r*.72,.003],[0xD8F1FF,0x9CD2F0],B,5,crease=14)
def frame1():
    rng=np.random.default_rng(4020);s=S();ms=[];caps=[]
    for g in(-1,1):
        x=g*2.84;y=0
        for k,(h,w) in enumerate(((.62,.50),(.56,.46),(.60,.43),(.54,.45),(.40,.41))): m=block(rng,(x+rng.uniform(-.03,.03),y+h/2,0),(w,h/2-.008,.44-.02*k),GRA[k%4],.05,.5,turn(rng.uniform(-4,4)));ms.append(m);y+=h
        cap=block(rng,(x,y+.10,0),(.56,.13,.54),GRA[2],.05,.5);ms.append(cap);caps.append(cap)
        for k in range(5): a=k*1.3+g;d=V(np.cos(a)*.28,1,np.sin(a)*.22);ms.append(crystal(RG,V(x+np.cos(a)*.46,-.05,np.sin(a)*.40),d,.75+.35*(k%3),.15,(ICE2,ICE,ICE3)[k%3],B,6))
        for k in range(3): ms.append(crystal(RG,V(x+(k-1)*.22,y+.18,.04*(-1)**k),V((k-1)*.35,1,0),.62-.18*abs(k-1),.12,(ICE,ICE3,ICE)[k],B,6,em=.25))
        ms+=[icicle((x+g*.0+(k-1.5)*.24,y+.0,-.50),.28+.20*((k*7)%3)/2) for k in range(4)]
    for k in range(3): m=block(rng,((k-1)*1.98,3.10+.10*(k==1),.02),(1.02,.24,.34),GRA[(k+1)%4],.06,.6,turn(0,0,(3,0,-3)[k]));ms.append(m);caps.append(m)
    ms+=[icicle((-2.0+.37*k,2.90+.10*(2<k<8),-.12+.12*(k%3)),.24+.44*((k*5)%4)/3,.05+.02*(k%2)) for k in range(12)]
    ms+=[crystal(RG,V((k-1.5)*.32,3.40,-.05),V((k-1.5)*.35,1,-.1),.95-.24*abs(k-1.5),.13,(0x9CD8F6,0xD4F2FF)[k%2],B,6,em=.35) for k in range(4)]
    s.mesh(ms,.6,dist=.6)
    for m in caps: frost(s,m,rng,20)
    return s.save('gate1')
def leaf1():
    rng=np.random.default_rng(4030);s=S();ms=[];H=(2.35,2.62,2.44,2.70);w=W/4
    for k,h in enumerate(H):      # толстые ледяные плиты с гранёным верхом
        x=-(k+.5)*w;c=(0x86BEE2,0xA6D6F0,0x94C8E8)[k%3];p=[(x-w*.49,.10),(x+w*.49,.10),(x+w*.49,h-.30),(x+w*.12,h),(x-w*.28,h-.10),(x-w*.49,h-.36)];cn=np.array([x,1.2]);F=lambda q,z:np.c_[(np.array(p)-cn)*q+cn,np.full(6,z)]
        m=loft(RG,[F(.80,-.125),F(.98,-.07),F(.98,.07),F(.80,.125)],[tuple_mix(c,1.10),0xE2F5FF,tuple_mix(c,1.10)],B,crease=8);z=m.v[m.f].mean(1);m.fc=np.clip(m.fc*(.84+.12*z[:,1])[:,None],0,1);ms.append(m)
        for sd in(-1,1): a=rng.uniform(-.1,.1);y=rng.uniform(.5,1.2);ms.append(rod(RG,[V(x+a,y,sd*.124),V(x+a+.08,y+.3,sd*.124),V(x+a-.03,y+.62,sd*.124)],[.012,.016,.003],0xF4FCFF,B,3))
    def side(z):
        o=[]
        for y in(.52,1.96): o.append(loftbox3(RG,V(-1.14,y,z*.150),V(1.15,.095,.026),0x3E4A5E,B));o+=[rivet((-.18-.58*q,y,z*.174),.055,0xB8D4E8,z) for q in range(4)];o+=[icicle((-.3-.33*q,y-.08,z*.17),.14+.10*(q%3),.03) for q in range(6)]
        o.append(loftbox3(RG,V(-2.20,1.24,z*.150),V(.09,.80,.026),0x3E4A5E,B));return o
    ms+=both(side);s.mesh(ms,.5,dist=.4)
    for x in(-.5,-1.4,-2.1): s.mesh([sculpt(RG,[ell((x,.05,0),(.36,.13,.24),0xEAF2FA,B,k=.05)],.06,60,crease=70)],.3)
    return s.save('leaf1')
# ---------- пески: пилоны и солнце ----------
def frame2():
    rng=np.random.default_rng(4040);s=S();ms=[]
    for g in(-1,1):
        x=g*2.88;y=0
        for k in range(7):      # пилон сужается кверху, камни вразбежку
            h=.42;w=.56-.026*k;d=.50-.022*k
            if k%2: ms+=[block(rng,(x+q*w*.5,y+h/2,0),(w*.5-.006,h/2-.006,d),SAN_[(k+(q>0))%4],.032,.35) for q in(-1,1)]
            else: ms.append(block(rng,(x,y+h/2,0),(w,h/2-.006,d),SAN_[k%4],.032,.35))
            y+=h
        for q,c in((0,TEAL),(1,RUST),(2,TEAL)): ms.append(loftbox3(RG,V(x,.95+.72*q,-.49+.03*q),V(.30-.03*q,.045,.05),c,B))
        ms.append(prism([(x-.17,1.12),(x+.17,1.12),(x+.17,1.52),(x,1.62),(x-.17,1.52)],-.46,-.515,TEAL,0));ms.append(prism(oval(x,1.34,.10,.12,8),-.50,-.54,GLD,.15))      # око-самоцвет
        n=12;sec=[(y,.44),(y+.10,.46),(y+.24,.56),(y+.36,.68),(y+.44,.68),(y+.44,.40)];R_=[np.array([V(x+a*w,yy,b*w*.92) for a,b in((-1,-1),(-.33,-1),(.33,-1),(1,-1),(1,-.33),(1,.33),(1,1),(.33,1),(-.33,1),(-1,1),(-1,.33),(-1,-.33))]) for yy,w in sec]
        ms.append(loft(RG,R_,[RUST,SAN_[2],SAN_[2],GLD,SAN_[1]],B,crease=14))
        for k in range(5): ms.append(loftbox3(RG,V(x+(k-2)*.24,y+.24,-.545-.0),V(.045,.10,.03),TEAL if k%2 else RUST,B))
        ms.append(rod(RG,[V(x,y+.44,0),V(x,y+.52,0),V(x,y+.72,0)],[.16,.22,.40],GLD,B,10,crease=20))
        ms.append(rod(RG,[V(x,y+.68,0),V(x,y+.71,0)],[.33,.30],HOT,B,10,em=1))       # угли, пламя добавляет игра
    for k in range(4): ms.append(block(rng,(-1.62+1.08*k,3.10,0),(.535,.21,.34),SAN_[(k+1)%4],.035,.35))
    ms+=[block(rng,(-1.84+.92*k,3.36,.03),(.455,.06,.37),SAN_[(k+2)%4],.03,.5) for k in range(5)];ms.append(loftbox3(RG,V(0,3.36,-.37),V(2.30,.05,.05),GLD,B));ms.append(loftbox3(RG,V(0,2.90,-.34),V(2.20,.035,.03),TEAL,B))
    # крылатое солнце над входом
    ms.append(rod(RG,[V(0,3.42,-.30),V(0,3.42,-.44)],[.40,.36],GLD,B,18,crease=24));m=rod(RG,[V(0,3.42,-.43),V(0,3.42,-.50)],[.26,.20],0xFFC24A,B,14,crease=24);m.em[:]=.7;ms.append(m)
    for g in(-1,1):
        for k in range(6): a=np.radians(4+13*k);L=1.42-.13*k;ms.append(prism(np.array([(.34,-.07),(L*.8,-.075),(L,.0),(L*.8,.06),(.34,.05)])@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])*np.array([g,1])+np.array([0,3.38]),-.30-.012*k,-.355-.012*k,(TEAL,GLD,RUST)[k%3],0))
    s.mesh(ms,.55,moss=(0xF0CE92,.86,2.2),dist=.6);return s.save('gate2')
def leaf2():
    rng=np.random.default_rng(4050);s=S();ms=[loftbox3(RG,V(-W/2,1.37,0),V(W/2,1.29,.075),0x9C5A34,B)]
    def side(z):
        o=[]
        for x in(-.42,-1.20,-1.98):      # филёнки кедра в бронзовой раме
            for y,h in((.52,.30),(1.37,.42),(2.20,.30)): o.append(block(rng,(x,y,z*.075),(.32,h,.045),0xB4683A,.05,0))
        for y in(.13,.90,1.86,2.58): o.append(loftbox3(RG,V(-W/2,y,z*.105),V(W/2,.060,.030),TEAL,B));o+=[rivet((-.10-.44*q,y,z*.135),.040,GLD,z) for q in range(6)]
        for x in(-.05,-.80,-1.60,-2.34): o.append(loftbox3(RG,V(x,1.36,z*.100),V(.045,1.24,.028),TEAL,B))
        c=V(-W,1.44,z*.13);sg=1       # половина солнца у края створки
        a=np.linspace(-np.pi/2,np.pi/2,11);half=lambda r:[(-W+np.cos(t)*r,1.44+np.sin(t)*r) for t in a]
        for r,q,col,em in((.74,.150,GLD,0),(.58,.165,RUST,0)): m=prism(half(r),.10,-q,col,em);m.v[:,2]*=-z;m.f=m.f[:,::-1] if z>0 else m.f;o.append(m)
        for k in range(6): t=-np.pi/2+(k+.5)*np.pi/6;d=V(np.cos(t),np.sin(t),0);o.append(rod(RG,[c+d*.70,c+d*(1.12 if k%2 else .98)],[.075,.004],GLD,B,4,crease=10))
        return o
    ms+=both(side);s.mesh(ms,.5,dist=.35);return s.save('leaf2')
# ---------- гора: базальт, железо и лава ----------
def frame3():
    rng=np.random.default_rng(4060);s=S();ms=[]
    for g in(-1,1):
        x=g*2.84
        for k,(dx,dz,h) in enumerate(((0,0,3.42),(g*.40,.10,2.90),(-g*.02,.42,2.6),(g*.05,-.42,2.35),(g*.42,-.36,1.55),(g*.80,-.06,2.10))): c=BAS[k%3];ms.append(rod(RG,[V(x+dx,-.05,dz),V(x+dx,h-.05,dz),V(x+dx,h,dz)],[.245,.240,.205],[c,tuple_mix(c,1.35)],B,6,crease=8))
        for k,(dx,dz,h) in enumerate(((-.20,-.50,1.5),(.24,-.52,1.0),(.0,-.655,.9))): ms.append(rod(RG,[V(x+dx,.0,dz),V(x+dx+.03,h*.5,dz-.01),V(x+dx-.02,h,dz)],[.050,.042,.006],HOT,B,4,em=1))
        ms+=[rod(RG,[V(x,3.40,0),V(x,3.50,0),V(x,3.72,0)],[.20,.24,.42],0x2E2830,B,9,crease=20),rod(RG,[V(x,3.69,0),V(x,3.72,0)],[.36,.32],HOT,B,10,em=1)]
        ms+=rope((x+g*.12,2.02,-.05),.50,2,t=.045,col=0x6A6470)
    lin=[V(-2.7,3.02,.02),V(-1.3,3.22,.02),V(0,3.30,.02),V(1.3,3.22,.02),V(2.7,3.02,.02)];ms.append(rod(RG,lin,[.27,.25,.30,.25,.27],[BAS[0],BAS[2]],B,6,crease=8))
    for k in range(9): t=(k-4)/4;y=3.05-.22*t*t;ms.append(rod(RG,[V(t*2.05,y,-.04),V(t*2.0,y-.42+.12*abs(t),-.10)],[.085,.004],0xE4D4B0,B,5,crease=18))      # зубы свисают с перекладины
    ms+=put(skull((0,0,0),3.0,0,0xD8C6A2,0,HOT,kind='ox'),(0,3.20,-.26),0,1.,turn(180,16))
    for g in(-1,1): ms.append(horn([V(g*.22,3.55,-.14),V(g*.60,3.70,-.18),V(g*.96,3.98,-.14),V(g*1.12,4.34,-.06),V(g*1.00,4.70,.02)],[.135,.125,.096,.058,.004],(0x3E3030,0x8A6A4A,0xF0E0BC),1.,8,3))
    for x in(-1.9,-.95,.95,1.9): y=3.30-.05*abs(x);ms.append(rod(RG,[V(x-.22,y-.10,-.24),V(x,y+.02,-.265),V(x+.20,y-.06,-.24)],[.008,.030,.006],HOT,B,4,em=1))
    s.mesh(ms,.6,dist=.7);return s.save('gate3')
def leaf3():
    rng=np.random.default_rng(4070);s=S();ms=[];w=W/4
    for k in range(4): x=-(k+.5)*w;h=(2.30,2.42,2.36,2.50)[k];ms.append(block(rng,(x,h/2+.06,0),(w/2-.008,h/2-.02,.085),(0x47414C,0x3C3742,0x4E4852)[k%3],.03,.2));ms.append(rod(RG,[V(x,h+.02,0),V(x,h+.12,0),V(x,h+.42,0)],[.050,.090,.003],0x8A8494,B,4,crease=10))
    def side(z):
        o=[]
        for y in(.36,2.08): o.append(loftbox3(RG,V(-W/2,y,z*.105),V(W/2-.01,.095,.030),0x2E2A34,B));o+=[rod(RG,[V(-.16-.41*q,y,z*.13),V(-.16-.41*q,y,z*.24)],[.062,.006],0xC98A32,B,5,crease=16) for q in range(6)]
        for q in([(-2.36,1.20),(-2.02,1.46),(-1.60,1.30),(-1.12,1.66),(-.62,1.52),(-.12,1.78)],[(-1.60,1.30),(-1.30,.98),(-.86,1.06),(-.40,.70)],[(-1.12,1.66),(-1.00,1.92)],[(-2.02,1.46),(-1.92,1.80)],[(-.86,1.06),(-.70,1.30)]): o.append(rod(RG,[V(x,y,z*.092) for x,y in q],[.030]+[.036]*(len(q)-2)+[.006],HOT,B,4,em=1))
        return o
    ms+=both(side);s.mesh(ms,.5,dist=.35);return s.save('leaf3')
# ---------- погост: кованые створки ----------
def frame4():
    import graves as G
    rng=np.random.default_rng(4080);s=S();ms=[];Q=G.STONE;I2=G.IRN2;I=G.IRN;tops_=[]
    for g in(-1,1):
        x=g*2.86;ms.append(block(rng,(x,.24,0),(.56,.25,.54),Q[1],.05,.5));y=.49
        for k in range(6):
            if k%2: ms+=[block(rng,(x+q*.21,y+.18,0),(.205,.172,.41),Q[(k+(q>0))%4],.035,.45) for q in(-1,1)]
            else: ms.append(block(rng,(x,y+.18,0),(.42,.172,.41),Q[k%4],.035,.45))
            y+=.36
        cap=block(rng,(x,y+.09,0),(.56,.10,.54),Q[2],.045,.6);ms.append(cap);tops_.append(cap);ms.append(block(rng,(x,y+.25,0),(.40,.07,.40),Q[3],.03,.4))
        ms.append(rod(RG,[V(x,y+.30,0),V(x,y+.42,0),V(x,y+.58,0)],[.16,.20,.34],I2,B,9,crease=20));ms.append(rod(RG,[V(x,y+.55,0),V(x,y+.58,0)],[.29,.26],G.GL2,B,10,em=1))
        G.put(s,G.skull0((x,1.86,-.46),1.7,0,True))
    a=np.linspace(0,np.pi,15)
    for r,h,t in((2.80,1.02,.055),(2.56,.76,.040)): ms.append(rod(RG,[V(np.cos(q)*r,2.86+np.sin(q)*h,0) for q in a],[t]*15,I if t>.05 else I2,B,6))
    ms+=[rod(RG,[V(np.cos(q)*2.56,2.86+np.sin(q)*.76,0),V(np.cos(q)*2.80,2.86+np.sin(q)*1.02,0)],[.022,.022],I,B,4) for q in a[1:-1]]
    G.put(s,G.skull0((0,3.92,-.04),2.5,0,True,260)+[G.horn([V(g*.20,4.02,0),V(g*.44,4.10,0),V(g*.66,4.32,-.02),V(g*.68,4.60,-.05),V(g*.52,4.84,-.08)],[.100,.092,.070,.042,.004],(0x5E4A38,0x8A6E4C,0xC8AC7E,0xEAD8AE),1.,7,3) for g in(-1,1)])
    for g in(-1,1): ms+=lantern(RG,(g*1.30,3.42,0),B,2.4,G.GL)
    s.mesh(ms,.55,moss=(G.MOSSG,.80,2.2),dist=.6)
    for g in(-1,1): G.ivy(s,rng,(g*2.86,0,-.40),(g*3.30,0,-.40),2.6,30,-1);G.ivy(s,rng,(g*3.30,0,.40),(g*2.60,0,.40),2.2,16,1)
    for t in tops_: mossy(s,rng,upper(t,rng,46,.5),2,.21,(0x5E7A42,0x6E8A4A,0x4E6A3A),'green',.09)
    return s.save('gate4')
def leaf4():
    import graves as G
    s=S();ms=[];I,I2,BZ=G.IRN,G.IRN2,0x9A8248;h=lambda x:2.66-.80*(1-abs(x)/W)**1.3
    ms+=[rod(RG,[V(-.05,.10,0),V(-.05,h(-.05)+.05,0)],[.060,.055],I2,B,6),rod(RG,[V(-W+.03,.10,0),V(-W+.03,h(W)+.05,0)],[.055,.050],I2,B,6)]
    for k in range(6): x=-.38-.335*k;ms+=[rod(RG,[V(x,.12,0),V(x,h(x),0)],[.036,.032],I,B,6),rod(RG,[V(x,h(x)-.02,0),V(x,h(x)+.07,0),V(x,h(x)+.32,0)],[.034,.072,.001],BZ,B,4,crease=14)]
    for y in(.26,1.06): ms.append(loftbox3(RG,V(-W/2,y,0),V(W/2,.050,.055),I2,B))
    ms.append(rod(RG,[V(x,h(x)-.12,0) for x in np.linspace(-.05,-W+.03,7)],[.045]*7,I2,B,5))
    for k in range(4):
        c=V(-.42-.52*k,.66,0)
        for z in(-1,1): ms.append(rod(RG,[c+V(np.cos(q)*(.22-.018*q),np.sin(q)*(.22-.018*q),z*.035) for q in np.linspace(0,8.2,13)],[.022]*12+[.012],BZ if k%2 else I2,B,4))
    for z in(-1,1): ms.append(rod(RG,[V(-W+.35+np.cos(q)*.26*(1-q/9),1.62+np.sin(q)*.26*(1-q/9),z*.035) for q in np.linspace(0,7.4,13)],[.026]*12+[.010],BZ,B,4))
    s.mesh(ms,.5,dist=.35);return s.save('leaf4')
BUILD={**{f'gate{i}':(globals()[f'frame{i}'],) for i in range(5)},**{f'leaf{i}':(globals()[f'leaf{i}'],) for i in range(5)},**{f'seal{i}_{d}':(seal,i,d) for i in range(6) for d in'lr'},'chain0':(chain,)}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
