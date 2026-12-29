"""Вершина Башни боссов: у каждого босса своя площадка, он принёс наверх кусок своей земли.
0 пень великана и мшистые плиты, 1 сланец с янтарными жилами, 2 лёд со снежной звездой, 3 мозаика со скорпионом,
4 базальт над лавой и драконий глаз, 5 надгробия вокруг горящей спирали.
Борт у всех одного размера, чаши стоят в одних и тех же восьми местах (их ищет Spire.cs), полы не выше 3,5 см: на 4,5 см лежат круги ударов.
summit.py [имена] собирает только нужное."""
import floor as FL,courts as CO,scorch as SC,tombs as TO,frost as FR,stones as SO
from spire import *
IN=8.62;AMB=CO.AMB;turn=CO.turn
def cut(P,n,d):
    """часть выпуклого многоугольника, где p·n <= d"""
    o=[];k=len(P)
    for i in range(k):
        a,b=P[i],P[(i+1)%k];u,w=a@n-d,b@n-d
        if u<=0: o.append(a)
        if u*w<0: o.append(a+(b-a)*(u/(u-w)))
    return o
def cells(rng,r0,r1,n,relax=5):
    """кольцо от r0 до r1, разбитое на n неровных плит без щелей"""
    q=rng.random((n*60,2));A=q[:,0]*2*np.pi;D=np.sqrt(r0*r0+(r1*r1-r0*r0)*q[:,1]);T=np.c_[np.cos(A)*D,np.sin(A)*D];p=T[:n].copy()
    for _ in range(relax): j=((T[:,None]-p[None])**2).sum(2).argmin(1);p=np.array([T[j==i].mean(0) if (j==i).any() else p[i] for i in range(n)])
    out=[]
    for i in range(n):
        P=[p[i]+np.array(d)*3. for d in((-1,-1),(1,-1),(1,1),(-1,1))]
        for j in np.argsort(((p-p[i])**2).sum(1))[1:18]: d=p[j]-p[i];P=cut(P,d,(d@(p[j]+p[i]))/2) or P
        t=np.arctan2(p[i][1],p[i][0])
        for a in t+np.linspace(-.5,.5,9): P=cut(P,np.array([np.cos(a),np.sin(a)]),r1)
        if r0>0:
            w=np.array([np.cos(t),np.sin(t)]);P=cut(P,-w,-r0*.995)
        if len(P)>2: out.append(np.array(P))
    return out
def stone(rng,P,h,col,gap=.022,bev=.045,wear=.09,em=0,seam=.58):
    """плита со стёртым краем и сколами (floor.slab), gap это щель вокруг"""
    P=FL.ccw(P);m=FL.slab(FL.inset(P,gap),h,tuple_mix(col,1+rng.uniform(-wear,wear)*.5),rng,bevel=bev,mott=.07,tilt=.04,rough=.008,chip=.22,step=.6,lite=1.15,dark=seam*.82);m.em[:]=float(em);return m
def split(rng,P): return FL.split(P,rng,.004)
def fill(rows,y,n=40):
    """круглый пол: кольца (радиус, цвет, свет) от середины"""
    a=np.arange(n)*2*np.pi/n;v=[V(0,y,0)]+[V(np.cos(t)*r,y,np.sin(t)*r) for r,_,_ in rows[1:] for t in a];f=[];C=[];E=[];c=[hexc(q[1]) for q in rows]
    for i in range(n): j=(i+1)%n;f.append([0,1+j,1+i]);C.append([c[0],c[1],c[1]]);E.append(rows[0][2])
    for k in range(len(rows)-2):
        for i in range(n): j=(i+1)%n;p,q=1+k*n,1+(k+1)*n;f+=[[p+i,p+j,q+j],[p+i,q+j,q+i]];C+=[[c[k+1],c[k+1],c[k+2]],[c[k+1],c[k+2],c[k+2]]];E+=[rows[k+1][2]]*2
    v=np.array(v);f=np.array(f);C=np.array(C);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1]<0;f[w]=f[w][:,::-1];C[w]=C[w][:,::-1];m=M(v,f,C.mean(1),wrow(RG,len(v),B),np.array(E,float),60);m.cc=C;return m
def arc(r,a0,a1,n=5): a=np.linspace(a0,a1,n);return np.c_[np.cos(a)*r,np.sin(a)*r]
def sector(r0,r1,a0,a1,n=3): return np.r_[arc(r1,a0,a1,n),arc(r0,a1,a0,n)]
def polar(*p): return np.array([(np.cos(a)*r,np.sin(a)*r) for a,r in p])
def coalset(rng,ms,c,k,cols):
    for g in range(6): t=rng.random()*6.28;ms.append(rock(RG,c+P3(t,.17*np.sqrt(rng.random()),1.33),(.09,.06,.08),cols[g%3],B,2300+k*8+g,em=.9 if g%3<2 else 0,sub=0))
FIRE=(0xFF6A1E,0xFF9A30,0x5A2A1C)
def bowls(rng,ms,ped,trim,metal,cols=FIRE,edge=None):
    """восемь чаш на столбах борта"""
    for j in range(8):
        a=j*np.pi/4;c=P3(a,8.98,0);ms.append(rock(RG,c+V(0,.62,0),(.40,.40,.36),tuple_mix(ped,rng.uniform(.94,1.06)),B,2200+j,yaw(a),j=.05,bev=.5));ms.append(rock(RG,c+V(0,1.02,0),(.46,.09,.42),trim,B,2230+j,yaw(a),j=.03,bev=.45))
        ms.append(loft(RG,[ring(c+V(0,q,0),r_,10) for q,r_ in((1.08,.16),(1.20,.30),(1.36,.38),(1.40,.32),(1.32,.26))],[metal,tuple_mix(metal,1.25),edge or trim,metal],B,crease=25));coalset(rng,ms,c,j,cols)
def gaps(): return [(j,(j+.5)*2*np.pi/32) for j in range(32) if j%4 in(1,2)]   # между чашами по два зубца
def leaf(rng,p,y,k,col):
    """палый лист: пять кончиков"""
    t=rng.random()*6.28;P=[(np.cos(t+a)*r*k+p[0],np.sin(t+a)*r*k+p[1]) for a,r in((0,1.),(.5,.45),(1.15,.85),(1.75,.42),(2.5,.62),(3.14,.40),(3.8,.62),(4.55,.42),(5.15,.85),(5.8,.45))];return CO.fan(P,y,col,edge=tuple_mix(col,.78),rise=.02)
# ---------- 0. Шатун: пень великана ----------
def summit0():
    s=S();rng=np.random.default_rng(1900);ms=[];up=[];MS=(0x5E686A,0x6B7472,0x525C60,0x77796E)
    ms.append(fill([(0,0x2C3424,0),(4.4,0x2C3424,0),(IN+.1,0x3A4A2A,0)],-.03))
    for P in cells(rng,3.42,IN,104):
        c=P.mean(0);r=np.linalg.norm(c)
        if rng.random()<.07:      # плиты нет: трава и листья
            for _ in range(9): p=c+rng.uniform(-.32,.32,2);t=rng.random()*6.28;s.leaf(V(p[0],-.02,p[1]),V(np.cos(t)*.6,1,np.sin(t)*.6),V(-np.sin(t),0,np.cos(t)),rng.uniform(.12,.22),.03,hx((0x5E7C34,0x7A9440)[_%2],rng.uniform(.85,1.1)),V(0,1,0),.6)
            continue
        for q in (split(rng,P) if rng.random()<.16 else [P]): ms.append(stone(rng,q,rng.uniform(.008,.028),tuple_mix(MS[int(rng.integers(4))],rng.uniform(.86,1.08)),gap=.034))
    # спил: годовые кольца чуть смещены, как у живого дерева
    n=56;a=np.arange(n)*2*np.pi/n;K=17;v=[];f=[];C=[];w=.05*np.sin(a*3+.6)+.035*np.sin(a*5+2)+.02*np.sin(a*9);O=np.array([.34,-.22])
    R_=lambda k:3.12*(k/K)**.92*(1+w*(k/K))
    for k in range(1,K+1): q=1-k/K;v+=[V(np.cos(t)*R_(k)[i]+O[0]*q,.026,np.sin(t)*R_(k)[i]+O[1]*q) for i,t in enumerate(a)]
    v=[V(O[0],.026,O[1])]+v;W=[hexc(c) for c in(0x84583A,0x9E6E42,0x74492E,0x926240,0x7E5436)];g=lambda k:W[(k*7)%5]*(1.06-.20*k/K)
    for i in range(n): j=(i+1)%n;f.append([0,1+j,1+i]);C.append([g(0)]*3)
    for k in range(K-1):
        for i in range(n): j=(i+1)%n;p,q=1+k*n,1+(k+1)*n;f+=[[p+i,p+j,q+j],[p+i,q+j,q+i]];z=g(k+1);C+=[[z*.86,z*.86,z*1.06],[z*.86,z*1.06,z*1.06]]
    v=np.array(v);f=np.array(f);C=np.array(C);b=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1]<0;f[b]=f[b][:,::-1];C[b]=C[b][:,::-1];m=M(v,f,np.clip(C.mean(1),0,1),wrow(RG,len(v),B),np.zeros(len(f)),60);m.cc=np.clip(C,0,1);ms.append(m)
    for i in range(34):      # кора кусками
        t0=i*2*np.pi/34;t1=t0+2*np.pi/34;ro=3.12*(1+w[int(t0/2/np.pi*n)%n]);ms.append(stone(rng,sector(ro-.02,ro+rng.uniform(.22,.34),t0,t1,3),rng.uniform(.026,.034),(0x4E3422,0x5C3E28,0x442C1E)[i%3],gap=.012,bev=.06))
    for t,L in((.5,2.2),(1.9,1.5),(2.8,2.5),(4.2,1.7),(5.3,2.3)): ms+=CO.ribbon([(np.cos(t+d)*r+0,np.sin(t+d)*r) for r,d in((3.1,0),(3.1-L*.5,.05),(3.1-L,.02))],[.07,.04,.006],.0275,0x4A2E1A)      # трещины к середине
    n0=len(ms);ms+=CO.paw((.0,-.1),0,4.3,0x4A2A18,0x9A6A40)
    for m in ms[n0:]: m.v[:,1]=.0275+m.v[:,1]*.25
    for x,z,y,L in((-1.9,1.5,30,1.5),(2.0,1.3,-28,1.3),(1.3,-2.0,80,1.1)):      # борозды от когтей
        r=turn(y)
        for i in range(4): t=np.linspace(-.5,.5,6);ms+=CO.ribbon([(lambda p:(p[0]+x,p[2]+z))(r.apply(V((i-1.5)*.17+.07*np.sin(u*2.4),0,u*L*(1-.12*abs(i-1.5))))) for u in t],.040*np.sin(np.pi*(t+.5)*.96+.06)**.7+.003,.028,0x432819)
    for i in range(9):      # корни уходят по плитам к борту
        t=i*.70+.2;P=[P3(t,3.2,-.05)];d=t
        for k in range(1,7): d+=rng.uniform(-.13,.13)/(1+k*.2);P.append(P3(d,3.2+k*rng.uniform(.50,.78),-.085-.004*k))
        ms.append(rod(RG,P,np.linspace(.17,.05,7)*np.array([1,.86,.80,.80,.86,.95,.9])+.03,(0x6A4A30,0x5A3E28),B,6,crease=40))
    for _ in range(300):      # листья: у борта ворохом, к середине редкие
        r=IN-.1-abs(rng.normal(0,1.5));t=rng.choice((.6,1.5,2.6,3.7,4.9,5.8))+rng.normal(0,.30)
        if r>1.2: up.append(leaf(rng,(np.cos(t)*r,np.sin(t)*r),.030+.03*(r>7.9)*rng.random(),rng.uniform(.10,.17),(0xC4451E,0xE0842A,0xD9A834,0xA83222,0xB86A24)[int(rng.integers(5))]))
    for t,r in((.35,8.35),(.42,8.12),(2.05,8.3),(3.0,8.38),(3.1,8.2),(5.1,8.3),(5.62,8.4)):      # мухоморы
        c=P3(t,r,0);h=rng.uniform(.13,.24);ms.append(rod(RG,[c-V(0,.05,0),c+V(.01,h,0)],[.045,.032],0xE4DAC4,B,6));ms.append(rock(RG,c+V(.01,h+.02,0),(.13,.07,.13),0xB4321F,B,int(rng.integers(1e6)),j=.04,sub=1,bev=.9))
        for g in range(4): ms.append(rock(RG,c+V(.01+np.cos(g*1.6)*.07,h+.068,np.sin(g*1.6)*.07),(.022,.014,.022),0xF2EADA,B,g,sub=0))
    course(rng,ms,.10,.52,9.24,46,seed=2000,deep=.62,j=.05,cs=(0x66746A,0x5A6862,0x74806E,0x505E58))
    for j,a in gaps(): ms.append(rock(RG,P3(a,8.98,.62),(.52,.30,.21),tuple_mix(MS[j%4],1.1),B,2100+j,yaw(a),j=.07,bev=.5))
    bowls(rng,ms,0x5C6A60,0x8A5E34,0x3E3428);s.mesh(ms,.5,moss=(0x66802F,.985,3.2),dist=.45);s.mesh(up,.2,dist=.2);return s.save('summit0')
# ---------- 1. Голем: сланец с янтарными жилами ----------
def summit1():
    s=S();rng=np.random.default_rng(1910);ms=[];SL=(0x46566A,0x53647A,0x3D4B5E,0x5C6F84);LM=(0xA2957E,0x948872,0xB0A48C,0x887C68)
    ms.append(fill([(0,0x2A3038,0),(4,0x2A3038,0),(IN+.1,0x2A3038,0)],-.03));edge=[]
    for (r0,r1,n) in((2.02,4.86,42),(5.46,IN,74)):
        for P in cells(rng,r0,r1,n):
            edge+=[(P[i],P[(i+1)%len(P)]) for i in range(len(P))]
            for q in (split(rng,P) if rng.random()<.14 else [P]): ms.append(stone(rng,q,rng.uniform(.004,.028),tuple_mix(SL[int(rng.integers(4))],rng.uniform(.84,1.12)),gap=.030))
    for k in range(30): t=k*2*np.pi/30+.05;ms.append(stone(rng,sector(4.90,5.42,t,t+2*np.pi/30,3),rng.uniform(.016,.030),tuple_mix(LM[k%4],rng.uniform(.88,1.05)),gap=.020))
    # жилы: золотой камень затёк в щели, гуще четырьмя рукавами
    for a,b in edge:
        c=(a+b)/2;r=np.linalg.norm(c);t=np.arctan2(c[1],c[0]);k=np.cos(4*(t-.32*r))+.5*np.sin(c[0]*1.9+c[1]*1.1)
        if np.linalg.norm(b-a)>.12 and k>.52: ms+=CO.ribbon([a,(a+b)/2,b],[.032+.012*k]*3,.022,AMB if r<6.5 else 0xE89A2C,.80)
    # середина: известняковый круг, на нём гора с солнцем
    for k in range(14): t=k*2*np.pi/14;ms.append(stone(rng,sector(1.42,1.98,t,t+2*np.pi/14,3),.030,tuple_mix(LM[(k*3)%4],rng.uniform(.9,1.06)),gap=.018))
    for t in np.arange(3)*2*np.pi/3+.4: ms.append(stone(rng,np.r_[arc(1.38,t,t+2*np.pi/3,8),[[0,0]]],.026,LM[int(t)%4],gap=.014))
    for L in SO.SIGNS[0]: 
        for a,b in zip(L[:-1],L[1:]):      # отрезками: на острых углах сплошная лента худеет
            a,b=np.array(a)*2.5,np.array(b)*2.5;d=(b-a)/np.linalg.norm(b-a)
            for w,y,c,e in((.085,.0355,0x5A4C38,0),(.052,.0385,AMB,.85)): ms+=CO.ribbon([a-d*w*.7,(a+b)/2,b+d*w*.7],[w]*3,y,c,e)
    n=60;t=np.arange(n+1)*2*np.pi/n
    for k in range(n):
        if np.sin(k*.9)+np.sin(k*.37)>-1.1: ms+=FL.groove(arc(1.70,t[k],t[k+1],3),.028,.0355,AMB,.8,0x5A4C38,False,.003)
    for _ in range(26):      # крошка у борта
        a=rng.random()*6.28;c=P3(a,rng.uniform(7.7,8.5),0);q=rng.uniform(.05,.13);ms.append(rock(RG,c,(q,q*.5,q*.8),SL[int(rng.integers(4))] if rng.random()<.6 else LM[0],B,int(rng.integers(1e6)),turn(rng.uniform(0,90)),j=.16,sub=0,bev=.8))
    course(rng,ms,.10,.52,9.24,46,seed=2010,deep=.62,j=.05,cs=LM)
    for j,a in gaps():
        if j%8==5: 
            for k in range(3): ms.append(rock(RG,P3(a+rng.uniform(-.04,.04),8.95+.12*k,.46+.02*k),(.26,.14,.20),LM[k],B,2100+j*3+k,yaw(a+rng.uniform(-.3,.3)),j=.13,bev=.6))      # зубец обломан
        else: ms.append(rock(RG,P3(a,8.98,.62),(.52,.30,.21),tuple_mix(LM[j%4],1.02),B,2100+j,yaw(a),j=.05,bev=.5))
    for a in(.40,1.18,1.96,2.76,3.52,4.30,5.12,5.90):      # друзы янтаря у подножия борта
        c=P3(a,8.50,0);ms+=CO.crystalset(rng,c[0],c[2],.30 if np.sin(a)>-.3 else .20,n=5)
    bowls(rng,ms,0x53647A,0xA2957E,0x3E4650,edge=0x5E9A84);s.mesh(ms,.5,moss=(0x72823F,.99,5.),dist=.45);return s.save('summit1')
# ---------- 2. Хозяин Стужи: лёд со снежной звездой ----------
def summit2():
    s=S();rng=np.random.default_rng(1920);ms=[];sn=[];ICE=6.05;G=FR.GRN
    ms.append(fill([(0,0x173F6C,0),(1.6,0x1C4E7E,0),(3.4,0x25628F,0),(5.0,0x3B7FA6,0),(ICE,0x5F9DBE,0)],.010,48));ms.append(fill([(0,0x9DB6D2,0),(ICE-.05,0x9DB6D2,0),(IN+.1,0xA9C0DA,0)],-.012))
    for P in cells(rng,ICE+.05,IN,50):
        if rng.random()<.10: continue
        for q in (split(rng,P) if rng.random()<.12 else [P]): ms.append(stone(rng,q,rng.uniform(.010,.030),tuple_mix(G[int(rng.integers(4))],rng.uniform(.9,1.15)),gap=.050))
    # под льдом тени прежних бойцов: мечи и щиты
    DEEP=0x0F3054
    for x,z,y,k in((-2.6,2.2,40,1.),(2.9,1.6,-60,1.15),(1.6,-3.4,15,.95),(-3.4,-1.7,110,1.05)):
        r=turn(y);q=lambda P:[(lambda p:(p[0]+x,p[2]+z))(r.apply(V(a*k,0,b*k))) for a,b in P]
        ms.append(CO.fan(q(((-.07,-.10),(.07,-.10),(.06,.95),(0,1.15),(-.06,.95))),.0125,DEEP));ms.append(CO.fan(q(((-.26,-.16),(.26,-.16),(.26,-.08),(-.26,-.08))),.0128,DEEP));ms.append(CO.fan(q(((-.04,-.48),(.04,-.48),(.04,-.14),(-.04,-.14))),.0128,DEEP))
    for x,z,k in((3.7,-1.5,.46),(-1.5,3.9,.42),(-.9,-4.3,.44)): ms.append(CO.fan([(x+np.cos(a)*k,z+np.sin(a)*k) for a in np.arange(12)*np.pi/6],.0125,DEEP));ms.append(CO.fan([(x+np.cos(a)*k*.32,z+np.sin(a)*k*.32) for a in np.arange(8)*np.pi/4],.0135,0x235A86))
    # звезда инея: шесть лучей с ветками, по краям иней реже
    W=0xE8F6FD;rime=lambda P,w,y:CO.ribbon(P,np.array(w)*2.1+.004,y-.005,0x7FB4DC)+CO.ribbon(P,np.array(w)*1.45,y-.0025,0xB4DAF0)+CO.ribbon(P,np.array(w)*.8,y,W)
    for i in range(6):
        t=i*np.pi/3+np.pi/6;d=np.array([np.cos(t),np.sin(t)]);e=np.array([-d[1],d[0]]);ms+=rime([d*r for r in(.42,1.6,3.0,4.1)],[.075,.060,.045,.004],.020)
        for r,L in((1.10,.62),(1.80,.95),(2.55,.80),(3.20,.48)):
            for g in(-1,1): p=d*r;q=d*.62*L+e*g*L*.78;ms+=rime([p,p+q*.5,p+q],[.040,.030,.004],.021)
        h=[d*.52+(np.cos(a)*d+np.sin(a)*e)*.0 for a in(0,)];ms.append(CO.fan([d*.20,d*.42+e*.13,d*.72,d*.42-e*.13],.023,0xF6FCFF))
    ms.append(CO.fan([(np.cos(a)*.17,np.sin(a)*.17) for a in np.arange(6)*np.pi/3],.024,0xF6FCFF))
    def crack(p,t,L,w,deep):
        P=[p]
        for _ in range(int(L/.45)+1): t+=rng.uniform(-.36,.36);P.append(P[-1]+np.array([np.cos(t),np.sin(t)])*.45)
        P=[q for q in P if np.linalg.norm(q)<ICE-.05]
        if len(P)<3: return
        ms.extend(CO.ribbon(np.array(P),np.linspace(w,.004,len(P)),.016,(0xBFE2F2,0xA4D2E8)[deep>0]))
        if deep<1:
            for i in range(2,len(P)-1):
                if rng.random()<.5: crack(P[i],t+rng.choice([-1,1])*rng.uniform(.6,1.1),L*.4,w*.6,deep+1)
    for k in range(7): t=k*.9+rng.uniform(-.2,.2);p=np.array([np.cos(t),np.sin(t)])*(ICE-.1);crack(p,t+np.pi+rng.uniform(-.5,.5),rng.uniform(1.6,2.8),.045,0)
    for k in range(56):      # кромка льда занесена снегом
        t=k*2*np.pi/56+rng.uniform(-.03,.03);r=ICE+rng.uniform(-.06,.12);sn.append(rock(RG,P3(t,r,-.02),(rng.uniform(.26,.46),rng.uniform(.035,.055),rng.uniform(.14,.24)),FR.NAST,B,int(rng.integers(1e6)),yaw(t),j=.06,bev=.9,sub=1))
    for k in range(30):      # намело к борту
        t=rng.random()*6.28;r=rng.uniform(8.05,8.55);h=.05+.16*(r-8.05)*(1.4 if np.sin(t)>0 else .8);sn.append(rock(RG,P3(t,r,-.01),(rng.uniform(.5,.95),h,rng.uniform(.26,.42)),FR.SNW if k%3 else FR.NAST,B,int(rng.integers(1e6)),yaw(t+rng.uniform(-.2,.2)),j=.05,bev=.9,sub=1))
    course(rng,ms,.10,.52,9.24,46,seed=2020,deep=.62,j=.05,cs=G)
    for j,a in gaps():
        ms.append(rock(RG,P3(a,8.98,.60),(.52,.28,.21),tuple_mix(G[j%4],1.1),B,2100+j,yaw(a),j=.06,bev=.5));sn.append(rock(RG,P3(a,8.97,.90),(.54,.075,.24),FR.SNW,B,2150+j,yaw(a),j=.07,bev=.85,sub=1))
    for j in range(8):      # глыбы льда между столбами, с южной стороны низкие
        a=(j+.5)*np.pi/4;h=.62+.66*max(0,np.sin(a))
        for g,(d,k) in enumerate(((0,1.),(.036,.66),(-.034,.52))): q=P3(a+d,9.16-.10*g,.30);FR.berg(rng,ms,q[0],q[2],.17,h*k,(np.cos(a)*.10,np.sin(a)*.10),cap=False);m=ms[-1];m.v[:,1]+=.30
    for j in range(46):      # сосульки по внутреннему краю борта
        a=j*2*np.pi/46+.02;L=rng.uniform(.10,.26);q=P3(a,8.90,.36);sn.append(rod(RG,[q,q-V(0,L*.5,0),q-V(0,L,0)],[.035,.022,.003],(0xCDEBF8,0x8CC8E4),B,4,crease=10))
    bowls(rng,ms,0x5A6884,0xB8C8DA,0x3A4458,(0x4FB8F0,0xA8E8FF,0x2A4A6A),edge=0xD8ECF8);s.mesh(ms,.5,dist=.45);s.mesh(sn,.3,dist=.35);return s.save('summit2')
# ---------- 3. Царь скорпионов: мозаика ----------
def scorp(ms,k,y,col,dark):
    """золотой скорпион: клешни вперёд (к +z), хвост кольцом"""
    rng=np.random.default_rng(77)
    def F(P,h=0):      # кусок смальты: выпуклый, по краю тень
        m=FL.slab(np.array(P)*k,.030+h,col,rng,bevel=.06,mott=.05,tilt=.05,rough=0,chip=0,step=3,lite=1.24,dark=.40,least=.035);m.v[:,1]=np.maximum(m.v[:,1],y-.003);ms.append(m)
    limb=lambda P,w:ms.extend(CO.ribbon(np.array(P)*k,np.array(w)*k*1.7,y-.0005,0x16294E)+CO.ribbon(np.array(P)*k,np.array(w)*k,y+.004,dark)+CO.ribbon(np.array(P)*k,np.array(w)*k*.55,y+.007,col))
    el=lambda x,z,rx,rz,n=10,t=0:[(x+np.cos(a)*rx*np.cos(t)-np.sin(a)*rz*np.sin(t),z+np.cos(a)*rx*np.sin(t)+np.sin(a)*rz*np.cos(t)) for a in np.arange(n)*2*np.pi/n]
    F(el(0,.30,.20,.24));[F(el(0,.02-.132*i,.215-.018*i,.058)) for i in range(4)]
    P=[(0,-.48),(.06,-.62),(.20,-.72),(.36,-.70),(.46,-.58),(.47,-.42),(.40,-.30)]      # хвост
    for i,p in enumerate(P): F(el(*p,.082-.006*i,.066-.005*i,8,i*.6),.001)
    F([(.41,-.24),(.33,-.27),(.24,-.12),(.36,-.17)],.002)
    for g in(-1,1):
        for i in range(4): z=.24-.12*i;limb([(g*.20,z),(g*(.40+.03*i),z+.10-.09*i),(g*(.56+.02*i),z-.05-.12*i)],[.030,.026,.008])
        limb([(g*.14,.44),(g*.36,.56),(g*.40,.69)],[.040,.036,.040]);F(el(g*.38,.82,.115,.15,10,g*.25),.001)
        F([(g*.30,.86),(g*.36,.93),(g*.30,1.13),(g*.23,.98)],.002);F([(g*.42,.90),(g*.48,.84),(g*.47,1.06),(g*.38,1.12)],.002)
def summit3():
    s=S();rng=np.random.default_rng(1930);ms=[];sd=[];SS=(0xA47C4A,0xB28954,0x966E42,0xAA8250);TC=(0xA8583A,0xB86844,0x984C34);TQ=(0x2E9C94,0x3CB0A4,0x278A8A);LZ=(0x2A4E8C,0x34609E);CR=(0xD8C49A,0xC8B288)
    ms.append(fill([(0,0x5E4630,0),(4,0x5E4630,0),(IN+.1,0x6E5236,0)],-.03))
    def row(r0,r1,n,cols,off=0,miss=0,gap=.018,h=(.008,.026),m=3):
        for k in range(n):
            if rng.random()<miss: continue
            t=(k+off)*2*np.pi/n;ms.append(stone(rng,sector(r0,r1,t,t+2*np.pi/n,m),rng.uniform(*h),tuple_mix(cols[int(rng.integers(len(cols)))] if len(cols)>2 else cols[k%2],rng.uniform(.90,1.08)),gap=gap))
    ms.append(fill([(0,0x24457E,0),(1.2,0x2A4E8C,0),(1.96,0x1E3A6C,0)],.012,40));row(1.98,2.24,26,(0xD6A03E,0xB9822F),gap=.010,h=(.026,.032),m=2)
    row(2.26,3.44,13,TC,.2);row(3.46,3.86,34,(TQ[0],CR[0]),0,.05,.012,(.014,.028),2);row(3.88,5.46,17,SS,.5,.0)
    # пояс углов: бирюза и терракота через один
    n=40
    for k in range(n):
        t0=k*2*np.pi/n;t1=t0+2*np.pi/n;tm=(t0+t1)/2
        if rng.random()>.07: ms.append(stone(rng,polar((t0,5.50),(t1,5.50),(tm,6.10)),.026,TQ[k%3],gap=.016,bev=.03))
        if rng.random()>.07: ms.append(stone(rng,polar((tm,6.12),(t1,5.52),(tm+2*np.pi/n,6.12)),.022,TC[k%3],gap=.016,bev=.03))
    row(6.14,6.40,60,(LZ[0],CR[1]),0,.05,.012,(.014,.026),2);row(6.42,7.55,26,SS,.3,.02);row(7.57,IN,32,SS,.1,.05)
    scorp(ms,1.42,.0145,0xE8B24A,0xB07A26)
    for k in range(24):       # золотые капли по кругу
        t=k*2*np.pi/24;c=arc(1.74,t,t,1)[0]
        ms.append(CO.fan([(c[0]+np.cos(a)*.044,c[1]+np.sin(a)*.044) for a in np.arange(6)*np.pi/3],.0145,0xF6CC6A,edge=0xA87426))
    def sand(cx,cz,r,sx,ph,y=.030):      # язык песка с рябью
        P=CO.disc(rng,r,.16,26,ph)*np.array([sx,1.]);T=turn(np.degrees(-np.arctan2(cz,cx))+90);Q=[(lambda p:(p[0]+cx,p[2]+cz))(T.apply(V(a,0,b))) for a,b in P];Q=[q for q in Q];Q=[(a*min(1,8.84/np.hypot(a,b)),b*min(1,8.84/np.hypot(a,b))) for a,b in Q];sd.append(CO.fan(Q,y-.028,0xC49A5C,edge=0xB08850,rise=.034+.03*(np.hypot(cx,cz)>8)))
        for i in range(-3,4):
            w=r*sx*.62*np.sqrt(max(.05,1-(i/4.2)**2));t=np.linspace(-1,1,7);P=[(lambda p:(p[0]+cx,p[2]+cz))(T.apply(V(u*w,0,i*r*.24+.05*np.sin(u*5+i)))) for u in t]
            if max(np.hypot(*p) for p in P)<8.6: sd.extend(CO.ribbon(P,.022*np.sin(np.pi*(t+1)/2)**.6+.002,y+.004,0xDDB87A))
    sand(-5.9,5.2,2.1,1.7,.4);sand(7.6,2.6,1.5,1.9,1.3);sand(3.2,-7.4,1.3,2.0,2.2);sand(-7.7,-2.8,1.2,1.9,3.1);sand(-2.6,3.0,.62,1.5,4.4)
    for k in range(34): t=rng.random()*6.28;sd.append(rock(RG,P3(t,rng.uniform(8.45,8.66),-.02),(rng.uniform(.4,.8),rng.uniform(.06,.15),rng.uniform(.16,.28)),0xBE9458,B,int(rng.integers(1e6)),yaw(t),j=.05,bev=.9,sub=1))
    for m in sd: 
        b=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])[:,1]<0
        if len(m.f)<40 and m.v[:,1].max()-m.v[:,1].min()<.08: m.f[b]=m.f[b][:,::-1]
    course(rng,ms,.02,.36,9.24,46,seed=2030,deep=.62,j=.04,cs=TC);course(rng,ms,.28,.15,9.26,64,seed=2040,deep=.62,j=.03,cs=TQ)
    for j,a in gaps():
        c=SS[j%4]
        for y,w in((.48,.52),(.69,.35),(.89,.17)): ms.append(rock(RG,P3(a,8.98,y),(w,.115,.22),tuple_mix(c,rng.uniform(.96,1.08)),B,2100+j+int(y*100),yaw(a),j=.04,bev=.4))
    bowls(rng,ms,0xA8583A,0xD6A03E,0x4E3A2A,edge=0x3CB0A4);s.mesh(ms,.5,dist=.45);s.mesh(sd,.2,dist=.3);return s.save('summit3')
# ---------- 4. Дракон: базальт над лавой ----------
def summit4():
    s=S();rng=np.random.default_rng(1940);ms=[];BS=(0x39333D,0x453C48,0x302B34,0x4D4350);H=.62
    ms.append(fill([(0,0xFF8A2A,.8),(2.6,0xFF7A20,.85),(4.6,0xE0480E,.70),(6.6,0x8A2208,.45),(IN+.1,0x3A1410,.2)],-.035))
    hexs=[(H*1.5*q,H*np.sqrt(3)*(r+q/2)) for q in range(-12,13) for r in range(-14,15)]
    for x,z in hexs:
        r=np.hypot(x,z)
        if r<2.05 or r>IN+.25: continue
        P=[np.array([x+H*np.cos(k*np.pi/3),z+H*np.sin(k*np.pi/3)]) for k in range(6)]
        for a in np.arctan2(z,x)+np.linspace(-.12,.12,5): P=cut(P,np.array([np.cos(a),np.sin(a)]),IN+.05)
        w=np.array([x,z])/r;P=cut(P,-w,-2.28)
        if len(P)<3: continue
        P=np.array(P)
        if np.ptp(P[:,0])*np.ptp(P[:,1])<.06: continue
        k=np.clip((7.4-r)/5,0,1);c=tuple_mix(BS[int(rng.integers(4))],rng.uniform(.86,1.14));g=.018+.034*k*rng.uniform(.5,1.2)
        for q in (split(rng,P) if rng.random()<.20 else [P]): ms.append(stone(rng,q,rng.uniform(.0,.030),c,gap=g,bev=.05,seam=.9))
    for k in range(20): t=k*2*np.pi/20;ms.append(stone(rng,sector(1.84,2.24,t,t+2*np.pi/20,3),.030,tuple_mix((0x5A4A48,0x4A3C3E)[k%2],rng.uniform(.9,1.1)),gap=.014))
    # глаз: радужка лучами, узкий зрачок
    n=44;a=np.arange(n)*2*np.pi/n;ro=1.82;v=[];f=[];C=[]
    ry=lambda t,k:np.array([np.cos(t)*(.17+(ro-.17)*k),np.sin(t)*(1.30+(ro-1.30)*k)])
    for k in(0,.35,.75,1.): v+=[V(ry(t,k)[0],.012,ry(t,k)[1]) for t in a]
    G=[hexc(c) for c in(0xFFE07A,0xF6A22C,0xC4560F,0x5E1A0A)]
    for k in range(3):
        for i in range(n):
            j=(i+1)%n;p,q=k*n,(k+1)*n;z=1.12 if (i*7)%5<2 else .82;f+=[[p+i,p+j,q+j],[p+i,q+j,q+i]];C+=[[G[k]*z,G[k]*z,G[k+1]*z],[G[k]*z,G[k+1]*z,G[k+1]*z]]
    v=np.array(v);f=np.array(f);C=np.clip(np.array(C),0,1);b=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:,1]<0;f[b]=f[b][:,::-1];C[b]=C[b][:,::-1];m=M(v,f,C.mean(1),wrow(RG,len(v),B),np.full(len(f),.42),60);m.cc=C;ms.append(m)
    ms.append(CO.fan([(np.cos(t)*.17,np.sin(t)*1.30) for t in a],.013,0x160A0C))
    for _ in range(22):      # пепел намело к борту
        t=rng.random()*6.28;r=rng.uniform(7.9,8.6);ms.append(rock(RG,P3(t,r,-.02),(rng.uniform(.3,.7),.04+.10*(r-7.9),rng.uniform(.2,.36)),(0x6E646A,0x5C5258)[_%2],B,int(rng.integers(1e6)),yaw(t),j=.06,bev=.9,sub=1))
    for t0 in(.75,2.45,5.45):       # монеты
        for _ in range(26): t=t0+rng.normal(0,.10);r=8.35-abs(rng.normal(0,.45));q=P3(t,r,0);m=CO.coin(rng,q[0],q[2],.012+.05*(r>8.1)*rng.random(),.062);ms+=m if isinstance(m,list) else [m]
    ms+=CO.ribs((-5.7,0,5.6),1.35,45,col=0x6A5A50)+CO.skull((5.4,0,5.9),1.7,215,0x74645A,horns=1)+CO.skull((-7.7,0,-2.2),1.2,70,0x6E5E54,horns=0)
    course(rng,ms,.10,.52,9.24,46,seed=2040,deep=.62,j=.07,cs=BS)
    for j,a in gaps():      # борт из столбов: к югу ниже
        for g,(d,k) in enumerate(((-.040,.72),(.0,1.),(.042,.60))): c=P3(a+d,8.98+.10*(g%2),0);ms.append(SC.prism(rng,SC.hexp(c[0],c[2],.235,a+g),.26,.34+(.34+.40*max(0,np.sin(a)))*k*rng.uniform(.85,1.15)+.10,BS[(j+g)%4],chips=1,tilt=(rng.uniform(-.2,.2),rng.uniform(-.2,.2)),heat=.42,ash=.5))
    bowls(rng,ms,0x453C48,0x8A5A2C,0x2A2428,edge=0xC87A2A);s.mesh(ms,.5,dist=.45);return s.save('summit4')
# ---------- 5. Морок: надгробия и спираль ----------
def summit5():
    s=S();rng=np.random.default_rng(1950);ms=[];TB=(0x4C4A5E,0x57546A,0x434154,0x625E74);GRN=0x6CF08A
    ms.append(fill([(0,0x1C1A26,0),(3.2,0x1C1A26,0),(5.6,0x2A3228,0),(IN+.1,0x2E3A2A,0)],-.02))
    def tomb(t,r0,L,w,col,mark):      # плита лежит головой к борту
        d=np.array([np.cos(t),np.sin(t)]);e=np.array([-d[1],d[0]]);q=np.linspace(0,np.pi,7);P=[d*r0-e*w,d*r0+e*w]+[d*(r0+L-w*.72)+e*np.cos(a)*w+d*np.sin(a)*w*.72 for a in q];h=rng.uniform(.018,.032);m=stone(rng,P,h,col,gap=.0,bev=.06);ms.append(m)
        if mark is not None:
            k=w*1.5;c=d*(r0+L*.60)
            for l in mark: 
                l=[(c+(-e*x+d*y)*k) for x,y in l];ms.extend(CO.ribbon(np.array(l),[.020]*len(l),h+.003,tuple_mix(col,.55)))
            for i in range(3): p=d*(r0+L*(.16+.10*i));ms.extend(CO.ribbon([p-e*w*(.62-.1*(i%2)),p,p+e*w*.62],[.014]*3,h+.003,tuple_mix(col,.58)))
    MK=[TO.MARK['moon'],TO.MARK['eye'],TO.MARK['tree'],None,[SO.SIGNS[1][0]],TO.MARK['eye'],None]
    for k in range(17): t=k*2*np.pi/17+.1;tomb(t,3.42,1.92+rng.uniform(-.1,.08),.50,tuple_mix(TB[k%4],rng.uniform(.88,1.1)),MK[k%7])
    for k in range(17):       # клинья между плитами внутреннего ряда
        t=(k+.5)*2*np.pi/17+.1;ms.append(stone(rng,sector(4.78,5.42,t-.075,t+.075,3),.016,tuple_mix(TB[(k*3)%4],.86),gap=.02))
    for k in range(24):
        if k in(5,13,20): continue
        t=k*2*np.pi/24;tomb(t+rng.uniform(-.02,.02),5.66,2.62+rng.uniform(-.25,.12),rng.uniform(.60,.66),tuple_mix(TB[(k*3+1)%4],rng.uniform(.86,1.1)),MK[(k*2+1)%7])
    for k in(5,13,20):       # раскопанные могилы: чёрная земля и кости
        t=k*2*np.pi/24;c=P3(t,6.95,0);ms.append(CO.fan(sector(5.80,8.15,t-.09,t+.09,4),-.012,0x14101A,edge=0x3A2E34));ms+=CO.bonerod(P3(t-.03,6.5,.0),P3(t+.03,7.0,.0),.035,0xB8AE9C)+CO.skull((c[0],-.03,c[2]),.9,np.degrees(-t)+200,0xC4BAA6)
    # чёрный круг и спираль
    for k in range(16): t=k*2*np.pi/16;ms.append(stone(rng,sector(2.62,3.36,t,t+2*np.pi/16,3),rng.uniform(.018,.028),tuple_mix((0x35323F,0x2C2A36)[k%2],rng.uniform(.9,1.1)),gap=.02))
    for k in range(9): t=k*2*np.pi/9;ms.append(stone(rng,np.r_[arc(2.44,t,t+2*np.pi/9,4),arc(.0,0,0,1)],.012,tuple_mix((0x26242E,0x2C2A36,0x22202A)[k%3],1),gap=.008))
    t=np.linspace(0,2*np.pi*2.6,64);r=.12+2.08*(t/t[-1])**.9;L=np.c_[np.cos(t)*r,np.sin(t)*r];w=.060*np.sin(np.pi*np.linspace(.10,.93,64))**.5+.012;ms+=CO.ribbon(L,w*1.7,.020,0x12241E)+CO.ribbon(L,w,.024,0x3FBF6A,.7)+CO.ribbon(L,w*.45,.027,0xC8FFD4,.95)
    t=np.linspace(0,2*np.pi,61);L=arc(2.53,0,2*np.pi,61);ms+=CO.ribbon(L,[.056]*61,.020,0x12241E)+CO.ribbon(L,[.032]*61,.024,0x3FBF6A,.7)+CO.ribbon(L,[.013]*61,.027,0xC8FFD4,.95)
    for k in range(12): t=k*np.pi/6+.12;ms+=CO.ribbon(polar((t,2.74),(t+.03,3.0),(t,3.24)),[.022,.030,.008],.031,GRN,.75)
    def cluster(t,r,n):       # свечи
        for i in range(n): q=P3(t+rng.uniform(-.05,.05),r+rng.uniform(-.14,.14),0);m=TO.wax(q,rng.uniform(.10,.30),k=1.2);ms.extend(m if isinstance(m,list) else [m])
    for t in(.40,1.20,2.02,2.74,3.55,4.33,5.10,5.92): cluster(t,8.42,4)
    for t,k,y in((.62,1.1,0),(2.2,1.2,1),(3.32,1.,2),(4.95,1.,3),(5.7,1.1,4)): c=P3(t,8.36,0);ms+=CO.skull((c[0],0,c[2]),k,np.degrees(-t)-90+y*8,0xCFC4AE);c=P3(t+.045,8.44,0);ms+=CO.skull((c[0],0,c[2]),k*.8,np.degrees(-t)-60,0xB8AC98)
    for _ in range(90):      # вереск в щелях
        t=rng.random()*6.28;r=rng.choice((5.55,8.30,8.45))+rng.normal(0,.10);p=P3(t,min(r,8.55),-.02);u=rng.random()*6.28;s.leaf(p,V(np.cos(u)*.5,1,np.sin(u)*.5),V(-np.sin(u),0,np.cos(u)),rng.uniform(.10,.22),.030,hx((0x7A5A8E,0x5C7040,0x8E6AA2)[_%3],rng.uniform(.8,1.1)),V(0,1,0),.6)
    course(rng,ms,.10,.52,9.24,46,seed=2050,deep=.62,j=.06,cs=(0x4C4A5E,0x57546A,0x434154))
    for j,a in gaps():      # зубцы стрелкой, между ними пики
        w=.44;h=.86 if np.sin(a)>-.35 else .62;m=TO.stele(rng,[(-w,-.05),(w,-.05),(w,h*.62),(0,h),(-w,h*.62)],.16,-.16,TB[j%4],3,rot=yaw(a),off=P3(a,8.98,.32));ms.append(m)
    for j in range(8):
        a=(j+.5)*np.pi/4;q=P3(a,8.98,0);ms.append(rod(RG,[q+V(0,.3,0),q+V(0,1.10,0),q+V(0,1.16,0),q+V(0,1.42,0)],[.030,.026,.060,.003],0x2A2832,B,5,crease=20))
    bowls(rng,ms,0x4C4A5E,0x6E6A84,0x26242E,(0x4CE07A,0xB8FFC0,0x1E4A34),edge=0x8A86A0);s.mesh(ms,.5,moss=(0x4A5A34,.985,4.),dist=.45);return s.save('summit5')
def one(n): return globals()[n]()
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:] or [f'summit{i}' for i in range(6)]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
