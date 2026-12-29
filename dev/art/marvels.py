"""Диковины следующих кругов: в каждом круге на той же карте растёт своё. Показывает их Game/Marvels.cs.
2 лунный — колокольчики, лунный камень, ночные лилии; 3 багровый — терновник с угольками, алый кристалл, маки;
4 сияющий — светящиеся грибы, спиральный папоротник, трубочки; 5 золотой — золотой побег, янтарь, одуванчики.
В имени s0 — большое (у стволов и камней), s1 — кристалл, s2 — мелкое. Альфа вершин здесь означает свечение (кусок рисует Gfx.Solid).
python marvels.py [ИМЕНА], потом lean.py и press.py"""
import sys
from strikes import *
Y=V(0,1,0)
def dirs(n,rng,j=.25): return [V(np.cos(a),0,np.sin(a)) for a in (np.arange(n)*2*np.pi/n+rng.uniform(0,6.28)+rng.uniform(-j,j,n))]
def stem(s,P,w,cols,rng,n=4,em=0): v,f,t=hose(P,w,n);m=ramp(skin(v,f,60),cols,t,rng,.05);m.em[:]=em;s.mesh([m],.25);return s
def leafy(s,p,d,L,W,col,em=0,up=Y): v,f=leaf_(p,d,up,L,W);m=solid(RG,v,f,col,B,0,20);m.em[:]=em;s.mesh([m],0)
def cup(c,ax,prof,cols,n,flare,rng,em):
    """чашечка цветка: кольца prof=(вдоль, радиус), края лепестков вынесены на flare"""
    ax=unit(ax);x=unit(np.cross(ax,V(.2,.1,1)));y=np.cross(ax,x);v=[];f=[];K=len(prof);N=n*2;ph=np.arange(N)*np.pi/n+rng.uniform(0,1)
    for i,(h,r) in enumerate(prof):
        e=(i/(K-1))**2*flare
        for j in range(N): q=r*(1+(e if j%2==0 else -e*.6));z=h+(e*.10 if j%2==0 else -e*.10);v.append(c+ax*z+(np.cos(ph[j])*x+np.sin(ph[j])*y)*q)
    v=np.array(v);t=np.repeat(np.arange(K)/(K-1),N)
    for i in range(K-1):
        for j in range(N): p,q=i*N+j,i*N+(j+1)%N;f+=[[p,q,q+N],[p,q+N,p+N]]
    f=np.array(f);g=f[:,::-1];m=[]
    for ff,k in((f,1.),(g,.82)):
        w=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]]);o=solid(RG,v,ff.tolist(),0xFFFFFF,B,0,50);ramp(o,cols,t,None);o.cc=np.clip(o.cc*k,0,1);o.em[:]=em;m.append(o)
    return m
def bead(c,r,col,em=1.):
    """росинка: восемь граней"""
    v=c+r*np.array([[1,0,0],[0,0,1],[-1,0,0],[0,0,-1],[0,1.1,0],[0,-1.1,0]]);m=solid(RG,v,[[1,0,4],[2,1,4],[3,2,4],[0,3,4],[0,1,5],[1,2,5],[2,3,5],[3,0,5]],col,B,0,95);m.em[:]=em;return m
def prick(p,q,a,w):
    """шип в три грани"""
    e=unit(np.cross(a,q))*w;v=np.array([p-e,p+e,p+a*w*1.6,p+q*w*4.2]);m=solid(RG,v,[g if np.cross(v[g[1]]-v[g[0]],v[g[2]]-v[g[0]])@(v[list(g)].mean(0)-v.mean(0))>0 else g[::-1] for g in([0,1,3],[1,2,3],[2,0,3])],0xD8584A,B,0,10);return m
def stones(s,rng,n,r0,r1,cols,z=(.05,.12)):
    s.mesh([clod(rng,V(d[0]*q,.015,d[2]*q),rng.uniform(*z),cols,i) for i,(d,q) in enumerate(zip(dirs(n,rng),rng.uniform(r0,r1,n)))],.4)
def arc(d,h,out,rng,K=6,sag=.35):
    """побег: вверх и наружу, конец клонится"""
    t=np.linspace(0,1,K);return [d*(.05+out*q**1.6)+Y*(h*np.sin(min(q*1.0,1)*np.pi*.5)-sag*h*max(q-.70,0)**2*6)+V(rng.uniform(-.01,.01),0,rng.uniform(-.01,.01)) for q in t]
# ---------- лунный ----------
def moon0():
    s=S();rng=np.random.default_rng(3100);D=dirs(6,rng)
    for k,d in enumerate(D):
        h=(1.05,.70,.90,.58,.80,.48)[k];P=arc(d,h,.42+.10*(k%2),rng);stem(s,P,[.032,.028,.024,.019,.014,.008],((0,0x1E3F58),(.6,0x3F7E8C),(1,0x9CC8E8)),rng)
        tip=np.array(P[-1]);a=unit(np.array(P[-1])-np.array(P[-2]));z=(.30,.24,.27,.21,.25,.19)[k]
        s.mesh(cup(tip,-Y+d*.25+a*.2,((0,.02),(.10*z/.27,.34*z),(.55*z,.42*z),(z,.60*z)),((0,0x4A78E0),(.45,0x8FB8FF),(1,0xF4FAFF)),4,.34,rng,.62)+[bead(tip-Y*z*.72,.035,0xFFF6C8)],0)
        for i in(2,3): p=np.array(P[i]);e=unit(np.cross(d,Y))*(1 if i==3 else -1);leafy(s,p,e+d*.4+Y*.3,.22,.062,(0x3F8C94,0x2F7484)[i==3])
    for k,d in enumerate(dirs(7,rng)): leafy(s,d*.05,d+Y*rng.uniform(.25,.6),rng.uniform(.30,.44),.075,(0x2E6E80,0x3B8590,0x255C74)[k%3])
    return s.save('moon_s0')
def druse(name,seed,cols,rocks_,em,h,n=6,spread_=.55):
    s=S();rng=np.random.default_rng(seed);ms=[shard(V(0,0,0),V(.12,1,.05),h,.17,rng,cols,6)]
    for k,d in enumerate(dirs(n,rng)): big=k%2==0;ms.append(shard(d*(.17 if big else .26),Y+d*rng.uniform(.35,.8)*spread_/.55,h*(rng.uniform(.52,.70) if big else rng.uniform(.26,.38)),.105 if big else .068,rng,cols,5))
    for m in ms: m.em[:]=em
    s.mesh(ms,.3);stones(s,rng,7,.26,.46,rocks_);return s,rng
def moon1(): s,_=druse('moon_s1',3101,((0,0x3450B0),(.30,0x6F94EE),(.65,0xBCD2FF),(1,0xFFFFFF)),(0x5B6890,0x47527A,0x7684AC),.50,1.05);return s.save('moon_s1')
def rosette(s,c,n,L,W,rise,cols,rng,em,fold=.3):
    for k,d in enumerate(dirs(n,rng,.06)): v,f=leaf_(c,d+Y*rise,Y,L,W);m=solid(RG,v,f,0xFFFFFF,B,0,20);grad(m,((0,cols[0]),(L*.5,cols[1]),(L,cols[2])),lambda q,c=c:np.linalg.norm(q-c,axis=1));m.em[:]=em;s.mesh([m],0)
def moon2():
    s=S();rng=np.random.default_rng(3102)
    for k,d in enumerate(dirs(3,rng)):
        c=d*(.05 if k==0 else .30)+Y*(.20,.12,.15)[k];z=(1.,.72,.82)[k];stem(s,[c*V(1,0,1),c*V(1,.6,1)+V(.02,0,0),c],[.018,.016,.022],((0,0x245068),(1,0x4F98A0)),rng,4)
        rosette(s,c,7,.24*z,.062*z,.35,(0x4C6CD8,0xA8C2FF,0xF6FAFF),rng,.55);rosette(s,c+Y*.015,5,.15*z,.045*z,1.1,(0x8FA8F0,0xD8E4FF,0xFFFFFF),rng,.7);s.mesh([bead(c+Y*.05,.035*z,0xFFF2B0)],0)
    for k,d in enumerate(dirs(6,rng)): leafy(s,d*.12+Y*.01,d+Y*.12,.28,.085,(0x2A6478,0x35788A)[k%2])
    return s.save('moon_s2')
# ---------- багровый ----------
def crim0():
    s=S();rng=np.random.default_rng(3110)
    for k,d in enumerate(dirs(5,rng)):
        e=unit(np.cross(d,Y));K=8;h=(1.05,.62,.88,.50,.74)[k];o=(.62,.50,.55,.42,.6)[k];t=np.linspace(0,1,K);P=[d*(.06+o*q)+e*(.16*np.sin(q*5+k))+Y*(-.05+h*np.sin(np.pi*min(q*.82,1))**.8) for q in t];W=np.interp(t,(0,.2,.8,1),(.060,.052,.028,.006))*(1 if k%2==0 else .8)
        stem(s,P,W,((0,0x2A1620),(.6,0x5C2430),(1,0xA8303A)),rng,4)
        for i in range(1,K-1):
            p=np.array(P[i]);a=unit(np.array(P[i+1])-np.array(P[i-1]));q=unit(np.cross(a,V(np.cos(i*2.3),.3,np.sin(i*2.3))));s.mesh([prick(p+q*W[i]*.7,q,a,.021)],0)
        p=np.array(P[-1]);s.mesh([bead(p,.050,0xFFB046)],0);rosette(s,p-Y*.02,5,.13,.04,.9,(0x8C1C2C,0xE03A34,0xFF9A50),rng,.45)
        p=np.array(P[4]);leafy(s,p,e+Y*.4,.19,.06,0x8E2430);leafy(s,p,-e+Y*.3,.16,.055,0xB03436)
    stones(s,rng,5,.16,.36,(0x4A3038,0x5E3A3E,0x38242C));return s.save('crim_s0')
def crim1():
    s,rng=druse('crim_s1',3111,((0,0x5A0C24),(.30,0xB81C34),(.62,0xFF4A3C),(1,0xFFD08A)),(0x40282E,0x55333A,0x301E26),.48,.95,7,.8)
    for k,d in enumerate(dirs(5,rng)):                    # трещины с жаром
        e=unit(np.cross(d,Y));l=rng.uniform(.42,.68);v=np.array([d*.2-e*.05,d*.2+e*.05,d*l*.7+e*.09,d*l,d*l*.6-e*.02])+Y*.018;m=solid(RG,v,[[0,1,4],[1,2,4],[4,2,3],[0,4,3]],0xFF7A30,B,0,60);m.em[:]=.9;s.mesh([m],0)
    return s.save('crim_s1')
def crim2():
    s=S();rng=np.random.default_rng(3112)
    for k,d in enumerate(dirs(5,rng)):
        h=(.46,.34,.40,.28,.36)[k];c=d*(.10+.16*(k%3)/2+.05)+Y*h;stem(s,[c*V(.7,0,.7),c*V(.9,.55,.9)+V(.02,0,.01),c],[.014,.012,.010],((0,0x4A2A2A),(1,0x9A4038)),rng,4)
        z=(1.,.8,.92,.72,.85)[k];s.mesh(cup(c,Y+d*.35,((0,.03*z),(.05*z,.10*z),(.12*z,.15*z)),((0,0x5A0E1E),(.5,0xD8262E),(1,0xFF6A3E)),4,.22,rng,.42)+[bead(c+Y*.05*z+d*.02,.036*z,0xFFD060)],0)
    for k,d in enumerate(dirs(6,rng)): leafy(s,d*.05,d+Y*rng.uniform(.3,.7),rng.uniform(.18,.28),.035,(0x5E3030,0x7A3834)[k%2])
    return s.save('crim_s2')
# ---------- сияющий ----------
def cap(c,r,h,cols,spots,rng,em):
    """шляпка гриба: купол, край завёрнут, снизу пластинки светятся сильнее"""
    ms=[];N=8;prof=((0,.02),(.14,.50),(.55,.94),(.88,1.0),(1.0,.62));ph=np.arange(N)*2*np.pi/N+rng.uniform(0,1);v=[];f=[]
    for z,q in prof:
        for j in range(N): v.append(c+V(np.cos(ph[j])*r*q,h*(1-z),np.sin(ph[j])*r*q))
    v=np.array(v);K=len(prof)
    for i in range(K-1):
        for j in range(N): p,q=i*N+j,i*N+(j+1)%N;f+=[[p,q,q+N],[p,q+N,p+N]]
    f+=[[j,(j+1)%N,0] for j in range(1,N-1)];v=np.vstack([v,[c+Y*h*.10]]);f+=[[(K-1)*N+j,(K-1)*N+(j+1)%N,len(v)-1] for j in range(N)]
    mid=c+Y*h*.35;f=[g if np.cross(v[g[1]]-v[g[0]],v[g[2]]-v[g[0]])@(v[g].mean(0)-mid)>0 else g[::-1] for g in f];m=solid(RG,v,f,0xFFFFFF,B,0,50);t=np.r_[np.repeat([p[0] for p in prof],N),1.];ramp(m,cols,t,rng,.03);m.em[:]=em;ms.append(m)
    for i in range(spots): a=i*2.4+.5;q=.35+.30*(i%2);p=c+V(np.cos(a)*r*q,h*(.93-.42*q),np.sin(a)*r*q);ms.append(bead(p,r*.085,0xF2FFE8,.9))
    return ms
def aur0():
    s=S();rng=np.random.default_rng(3120)
    for k,d in enumerate(dirs(5,rng)):
        h=(.92,.60,.42,.72,.28)[k];r=(.34,.25,.18,.27,.13)[k];o=(.06,.30,.36,.28,.40)[k];base=d*o;top=d*(o+.06)+Y*h;stem(s,[base,base*.7+top*.3+V(.02,0,0),top],[.075*r/.3,.050*r/.3,.045*r/.3],((0,0x3A4A8C),(.6,0x7FA8E0),(1,0xC8F4FF)),rng,6,.25)
        A_=((0,0x14B8A4),(.45,0x2FE0C0),(.80,0x9CFFE0),(1,0xC890FF));B_=((0,0x7A48E0),(.45,0xA070FF),(.8,0xE0B8FF),(1,0x7CFFE0));s.mesh(cap(top-Y*.03,r,r*.62,A_ if k%3 else B_,4 if r>.2 else 2,rng,.50),0)
    stones(s,rng,4,.2,.42,(0x3C4A6C,0x51608A,0x2E3A5A));return s.save('aur_s0')
def aur1():
    s=S();rng=np.random.default_rng(3121)
    for k,d in enumerate(dirs(6,rng)):
        h=(1.0,.66,.84,.54,.92,.48)[k];K=13;t=np.linspace(0,1,K);P=[]
        for q in t:                                        # вверх, потом завиток
            if q<.5: u=q/.5;P.append(d*(.05+.26*u**1.5)+Y*h*u*.86)
            else: u=(q-.5)/.5;a=np.pi-u*np.pi*2.9;r=.17*h*(1-.72*u);c=d*(.31+.17*h)+Y*h*.86;P.append(c+d*np.cos(a)*r+Y*np.sin(a)*r)
        v,f,tt=hose(P,np.interp(t,(0,.5,.9,1),(.036,.028,.024,.014)),4);m=ramp(skin(v,f,60),((0,0x1C4A60),(.45,0x2F9A90),(.75,0x6CF0C8),(1,0xD8A8FF)),tt,rng,.05);M_=tt[m.f].mean(1);m.em[:]=np.where(M_>.52,.55,0.);s.mesh([m],.2);s.mesh([bead(np.array(P[-1]),.045,0xF0D8FF)],0)
        e=unit(np.cross(d,Y))
        for i in(2,3,4,5): p=np.array(P[i]);[leafy(s,p,g*e+Y*.35+d*.2,.24-.025*i,.050,(0x2E9C8C,0x3FB8A0)[i%2]) for g in(1,-1)]
    return s.save('aur_s1')
def aur2():
    s=S();rng=np.random.default_rng(3122);ms=[]
    for k,d in enumerate(dirs(8,rng)):
        h=rng.uniform(.16,.40);o=rng.uniform(.04,.26);p=d*o;lean_=d*.25*h;c=((0,0x2C5AA8),(.6,0x35D8C0),(1,0xD8FFE8)) if k%3 else ((0,0x4A2C98),(.6,0xA468FF),(1,0xF4D8FF));v,f,t=hose([p-Y*.02,p+Y*h*.5+lean_*.4,p+Y*h*.92+lean_,p+Y*h+lean_],[.030,.040,.062,.020],6);m=ramp(skin(v,f,40),c,t,rng);m.em[:]=.52;ms.append(m)
    s.mesh(ms,.4);return s.save('aur_s2')
# ---------- золотой ----------
def gold0():
    s=S();rng=np.random.default_rng(3130);G=(0xFFC93A,0xF2A41E,0xFFE27A)
    for k,d in enumerate(dirs(4,rng)):
        h=(1.12,.74,.92,.56)[k];P=arc(d,h,.28+.08*(k%2),rng,7,.12);stem(s,P,np.linspace(.040,.010,7),((0,0x6A3E1C),(.6,0xA86A24),(1,0xE0A838)),rng)
        for i in range(2,7):
            p=np.array(P[i]);a=i*2.3+k;q=V(np.cos(a),.35,np.sin(a));m_=leaf_(p,q,Y,.34-.018*i,.095);m=solid(RG,*m_,G[(i+k)%3],B,0,20);m.em[:]=.38;s.mesh([m],0);m_=leaf_(p,q*V(-1,1,-1),Y,.30-.018*i,.085);m=solid(RG,*m_,G[(i+k+1)%3],B,0,20);m.em[:]=.38;s.mesh([m],0)
        s.mesh([bead(np.array(P[-1])+Y*.03,.045,0xFFF6C0)],0)
    stones(s,rng,5,.14,.34,(0x7A5A34,0xA87C3C,0x5E4630));return s.save('gold_s0')
def gold1(): s,_=druse('gold_s1',3131,((0,0x9A4E0C),(.30,0xE88A14),(.62,0xFFC848),(1,0xFFF8D0)),(0x7A5C3A,0x94703E,0x5C4632),.46,.98);return s.save('gold_s1')
def gold2():
    s=S();rng=np.random.default_rng(3132)
    for k,d in enumerate(dirs(4,rng)):
        h=(.52,.36,.44,.28)[k];c=d*(.08+.07*k)+Y*h;r=(.135,.100,.118,.085)[k];stem(s,[c*V(.6,0,.6),c*V(.8,.6,.8),c],[.013,.011,.009],((0,0x7A6A24),(1,0xC8A838)),rng,4);s.mesh([bead(c,r*.34,0xE89420,.4)],0)
        for e in fib(14): b_=unit(e+V(.01,.02,.01));o=unit(np.cross(b_,V(.3,1,.2)));q=c+b_*r;v=np.array([c+b_*r*.3,q+o*r*.34,q+b_*r*.34,q-o*r*.34]);m=solid(RG,v,[[0,1,2],[0,2,3],[2,1,0],[3,2,0]],0xFFE28A,B,0,60);m.em[:]=.6;s.mesh([m],0)
    for k,d in enumerate(dirs(6,rng)): leafy(s,d*.04,d+Y*.35,.24,.045,(0xB08C28,0xD0A830)[k%2])
    return s.save('gold_s2')
ALL={f.__name__[:-1]+'_s'+f.__name__[-1]:f for f in(moon0,moon1,moon2,crim0,crim1,crim2,aur0,aur1,aur2,gold0,gold1,gold2)}
def one(n): return ALL[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:] or list(ALL)): print(r)
