"""Очаги: у каждой земли свой. Лагерь — тренога с котлом и полосатые одеяла, лес — замшелые валуны и рыба на прутьях,
каменоломня — плиты с решёткой и чайник, перевал — ветролом из гранита и шкуры, пустыня — изразцовая чаша и ковры,
кузница — базальт с клещами в углях, погост — тёсаное кольцо со свечами.
Всё высокое стоит не дальше 0.9 м от середины, где ходить нельзя; подстилки плоские и лежат там, где отряд садится на заставке.
Угли — отдельная модель embers0: пока очаг не зажжён, её не видно. hearths.py [имена] собирает только нужное."""
import sys
from village import *
from gates import icicle
from tombs import wax
from courts import skull
import props as PR
from props import bark,cut,hx,AUT,mush
from fur import hue
SEAT=[(np.cos(np.radians(a))*1.8,np.sin(np.radians(a))*1.8) for a in(142,92,186,-4,222)]   # места отряда, как в World.Muster
SOOT=0x2A2422;ASH_=(0x4A4542,0x5A5450,0x3A3532,0x6A635E)
at=lambda i,side:(-SEAT[i][0]*side,SEAT[i][1])      # в файле ось x развёрнута
face_=lambda x,z:np.degrees(np.arctan2(-x,-z))       # поворот лицом к огню
def soot(m,r0=.62,k=.42):
    """грань, что смотрит в огонь, закопчена"""
    c=m.v[m.f].mean(1);n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
    r=np.hypot(c[:,0],c[:,2])+1e-6;t=-(n[:,0]*c[:,0]+n[:,2]*c[:,2])/r;w=np.clip(t*1.3+(r0-r)*1.6+.1,0,1)[:,None]*(1-k);m.fc=np.clip(m.fc*(1-w)+hexc(SOOT)*w*.9,0,1);return m
def rim(rng,n,r,h,cols,kind='rock',jit=.14,skip=(),lay=0.):
    """кольцо камней: h — полуразмеры (вдоль радиуса, вверх, по кругу)"""
    o=[]
    for i in range(n):
        if i in skip: continue
        a=(i+rng.uniform(-.12,.12))*2*np.pi/n+lay;q=np.array(h)*rng.uniform(.86,1.18,3);c=cols[int(rng.integers(len(cols)))];p=V(np.cos(a)*r,q[1]*.78,np.sin(a)*r);t=turn(-np.degrees(a),0,rng.uniform(-6,6))
        o.append(soot(rock(RG,p,q,tuple_mix(c,rng.uniform(.88,1.10)),B,int(rng.integers(1e6)),t,j=jit,sub=1) if kind=='rock' else PR.block(rng,p,q,c,.035,.5,t,True)))
    return o
LOGS=[(k*2*np.pi/6+.35+.2*(k%2),(.60,.54,.57)[k%3],(.40,.47,.36)[k%3]) for k in range(6)]
def wood(rng):
    """дрова шалашом: снизу кора, к верхушке уголь; под ними зола"""
    q=np.arange(18)*2*np.pi/18;w=1+.10*np.sin(q*3+1)+.06*np.sin(q*7);g=lambda r,y:np.c_[np.cos(q)*r*w,np.full(18,y),np.sin(q)*r*w];o=[loft(RG,[g(.66,.0),g(.60,.05),g(.36,.085),g(.10,.10)],[ASH_[2],ASH_[0],SOOT],B,crease=40)]
    for a,r,h in LOGS:
        d=V(np.cos(a),0,np.sin(a));A=d*r+V(0,.05,0);T=-d*.05+V(0,h,0);M_=A+(T-A)*.45;m=bark(rod(RG,[A,M_,A+(T-A)*.72,T],[.074,.070,.060,.046],[0x6E4C36,0x3E2C26,0x231C1C],B,7,crease=24),rng,T-A,.20,7);o+=[m]+cut(A,A-(T-A)*.03,.070,rng)[:2]
    return o
def embers():
    """жар: россыпь углей, красные трещины на дровах"""
    s=S();rng=np.random.default_rng(2100);ms=[]
    for k in range(30):
        a=k*2.4;r=.52*np.sqrt((k+.5)/30);z=rng.uniform(.045,.085);m=rock(RG,V(np.cos(a)*r,.085+.03*(1-r/.52)+rng.uniform(0,.02),np.sin(a)*r),(z,z*.7,z),(0xFF5A1C,0xFF7A24,0xF2401A,0xFFA038)[k%4],B,k+5,turn(k*40),j=.16,sub=0);m.em[:]=1.;ms.append(m)
    for a,r,h in LOGS:
        d=V(np.cos(a),0,np.sin(a));A=d*r+V(0,.05,0);T=-d*.05+V(0,h,0);u=(T-A)/np.linalg.norm(T-A);x=unit(np.cross(u,V(0,1,0)));y=np.cross(x,u)
        for k in range(5):
            t=.42+.12*k;p=A+(T-A)*t;R0=.070-.024*t;f=rng.uniform(0,6.28) if k%2 else rng.uniform(-.9,.9)-1.57;c=p+(x*np.cos(f)+y*np.sin(f))*R0*.92
            m=rod(RG,[c-u*.05,c,c+u*.055],[.004,.019,.004],(0xFF7A24,0xFFB040),B,4,crease=10);m.em[:]=1.;ms.append(m)
    s.mesh(ms,.1);return s.save('embers0',.6)
# ---------- Подстилки ----------
UP=lambda p:V(0,1,0)
def mat(rng,c,yaw,w,h,col,nu=10,nv=5,fr=None,wav=.012,y=.035,curl=.0,trim=None):
    """плоская подстилка: чуть волнится, угол завернулся; col(u,v) — рисунок. Изнанки нет, её не видно"""
    ph=rng.random(3)*6;t=turn(yaw);C=V(c[0],0,c[1])
    def P_(u,v): x,z=(u-.5)*w,(v-.5)*h;return t.apply(V(x*(1+.02*np.sin(v*7+ph[0])),0,z*(1+.03*np.sin(u*6+ph[1]))))+C+V(0,y+wav*np.sin(x*8+ph[0])*np.cos(z*7+ph[1])+curl*max(0,u+v-1.72)**1.3*3,0)
    v=[P_(i/nu,j/nv) for i in range(nu+1) for j in range(nv+1)];W=nv+1;f=[];cc=[];n=nu*W
    for i in range(nu):
        for j in range(nv): q=[i*W+j,i*W+j+1,(i+1)*W+j+1,(i+1)*W+j];f+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]];cc+=[hexc(col((i+.5)/nu,(j+.5)/nv))*rng.uniform(.95,1.05)]*2
    edge=[i*W for i in range(nu)]+[n+j for j in range(nv)]+[i*W+nv for i in range(nu,0,-1)]+[j for j in range(nv,0,-1)];k0=len(v);v+=[v[k]*V(1,0,1) for k in edge]
    for k,e in enumerate(edge): a,b=e,edge[(k+1)%len(edge)];p,q=k0+k,k0+(k+1)%len(edge);f+=[[a,b,q],[a,q,p]];cc+=[hexc(col(.02,.02))*.7]*2
    v=np.array(v);f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);o=v[f].mean(1)-v[:k0].mean(0);o[:nu*nv*2]=(0,1,0);bad=(nn*o).sum(1)<0;f[bad]=f[bad][:,::-1];o=[solid(RG,v,[list(q) for q in f],0xFFFFFF,B,0,40)];o[0].fc=np.clip(np.array(cc),0,1)
    if fr is not None:
        for e in(0.,1.):
            for k in range(int(h/.09)):
                z=(k+.5)/int(h/.09);p=P_(e,z);d=t.apply(V((1 if e else -1),0,rng.uniform(-.25,.25)));x=unit(np.cross(d,V(0,1,0)))*.017;o.append(solid(RG,np.array([p-x,p+x,p+d*.085-V(0,.018,0)]),[[0,1,2]],fr,B))
    return o
def pelt_(rng,c,yaw,k,cols,belly=None):
    """шкура: четыре лапы, загривок темнее, край рваный"""
    pts=[(0,.56),(.13,.52),(.20,.40),(.40,.46),(.47,.36),(.33,.24),(.27,.05),(.30,-.16),(.44,-.30),(.38,-.42),(.22,-.36),(.10,-.46),(0,-.62)];pts=pts+[(-x,z) for x,z in pts[-2:0:-1]];P0=np.array(pts)*k*np.array([1,.94]);n=len(P0);t=turn(yaw);C=V(c[0],0,c[1])
    sub=[]
    for i in range(n):
        a,b=P0[i],P0[(i+1)%n]
        for j in range(3): q=a+(b-a)*(j/3);sub.append(q*(1+rng.uniform(-.055,.055)))
    E_=np.array(sub);N=len(E_);lay=[(1.,.012),(.90,.045),(.55,.062),(.18,.070)];rg=[t.apply(np.c_[E_[:,0]*f,np.full(N,h)+rng.uniform(-.004,.004,N),E_[:,1]*f])+C for f,h in lay];m=loft(RG,rg,[cols[1],cols[0],cols[2]],B,crease=35)
    j=rng.uniform(.88,1.12,len(m.fc));m.fc=np.clip(m.fc*j[:,None],0,1);return [m]
def slice_(rng,c,r,h=.055):
    p=V(c[0],-.01,c[1]);return [bark(rod(RG,[p,p+V(0,h,0)],[r*1.02,r],0x6A4C38,B,14,crease=20),rng,V(0,1,0),.22,14)]+cut(p+V(0,h,0),p+V(0,h*2,0),r*.95,rng,(0xE2B87C,0xC8965A,0xEEC890,0xBE8850))
def pot(y,k=1.,col=0x33343A,soup=0xD07A34,lid=False):
    q=np.arange(12)*2*np.pi/12;g=lambda r,h:np.c_[np.cos(q)*r*k,np.full(12,y+h*k),np.sin(q)*r*k];o=[loft(RG,[g(.10,-.02),g(.22,.04),g(.27,.15),g(.255,.26),g(.225,.30),g(.255,.335),g(.250,.35),g(.215,.345),g(.20,.29)],[tuple_mix(col,.7),tuple_mix(col,.85),col,tuple_mix(col,1.15),col,tuple_mix(col,1.45),tuple_mix(col,1.3),SOOT],B,cap=True,crease=26)]
    if soup is not None:
        o.append(loft(RG,[g(.205,.300),g(.10,.306),g(.01,.306)],[soup,tuple_mix(soup,1.12)],B));rng=np.random.default_rng(3)
        for j in range(7): a=j*2.4;r=.15*np.sqrt((j+.6)/7);o.append(rock(RG,V(np.cos(a)*r,.312,np.sin(a)*r)*k+V(0,y,0),np.array([.034,.018,.030])*k,(0xF2B23A,0x8FB04A,0xE86A2A,0xF0DDB0)[j%4],B,j,turn(j*50),j=.1,sub=0))
    return o
def bail(y,k=1.,top=.62,col=0x55565E): return [rod(RG,[V(-.245*k,y+.27*k,0),V(-.20*k,y+(.27+top*.55)*k,0),V(0,y+(.27+top*.72)*k,0),V(.20*k,y+(.27+top*.55)*k,0),V(.245*k,y+.27*k,0)],[.013*k]*5,col,B,5)]
def links(a,b,n,r=.017,col=0x55565E): a,b=V(*a),V(*b);return [slat(tuple(a+(b-a)*(k+.5)/n),(r if k%2 else r*.4,np.linalg.norm(b-a)/n*.62,r*.4 if k%2 else r),col,turn()) for k in range(n)]
def kettle(c,k,yaw,cols=(0xB86A3A,0xD88A50,0x8E4C2A)):
    """чайник: пузатый, с носиком и дужкой"""
    q=np.arange(12)*2*np.pi/12;g=lambda r,h:np.c_[np.cos(q)*r,np.full(12,h),np.sin(q)*r];o=[loft(RG,[g(.12,0),g(.175,.05),g(.18,.12),g(.13,.21),g(.075,.245),g(.08,.262),g(.02,.285)],[cols[2],cols[0],cols[1],cols[0],cols[2],cols[1]],B,crease=30),rock(RG,V(0,.305,0),(.026,.026,.026),cols[2],B,3,j=.02,sub=1)]
    o.append(rod(RG,[V(.13,.08,0),V(.25,.13,0),V(.30,.23,0),V(.34,.245,0)],[.045,.034,.022,.024],cols[0],B,6));o.append(rod(RG,[V(.09,.22,0),V(.12,.36,0),V(0,.43,0),V(-.12,.36,0),V(-.09,.22,0)],[.012]*5,0x4A3428,B,5));return move([M.join(o)],None,(0,0,0)) if False else scaled(o,k,yaw,c)
def scaled(ms,k,yaw,c,rot=None):
    t=rot or turn(yaw)
    for m in ms: m.v=t.apply(m.v*k)+V(*c)
    return ms
def stripes(cols,at_=None,n=9): return lambda u,v:cols[int(u*n)%len(cols)]
def rug(base,edge,a,b):
    """ковёр: кайма, дорожка и три ромба"""
    def f(u,v):
        if min(u,1-u)<.05 or min(v,1-v)<.10: return edge
        if min(u,1-u)<.10 or min(v,1-v)<.20: return a
        d=abs((u-.10)/.80*3%1-.5)*2+abs(v-.5)*3.0;return b if d<.36 else a if d<.70 else base if d<1.25 else edge
    return f
def weave(c1,c2): return lambda u,v:(c1,c2)[(int(u*9)+int(v*6))%2]
def fish(p,d,k,cols):
    """рыбка на пруте: тело вдоль прута, хвост внизу"""
    p,d=V(*p),unit(V(*d));o=[rod(RG,[p-d*.03*k,p+d*.03*k,p+d*.12*k,p+d*.24*k,p+d*.31*k],[.012*k,.028*k,.058*k,.048*k,.008*k],[cols[0],cols[0],cols[1],cols[0]],B,6,crease=30,sy=.55)];x=unit(np.cross(d,V(0,1,0)))
    v=np.array([p-d*.01*k,p-d*.13*k+x*.06*k,p-d*.09*k,p-d*.13*k-x*.06*k,p-d*.07*k+unit(np.cross(x,d))*.012]);o.append(solid(RG,v,[[0,1,4],[4,1,2],[2,3,4],[4,3,0],[0,2,1],[0,3,2]],cols[2],B));return o
def twig(rng,a,b,r,col=0x7A5638): a,b=V(*a),V(*b);return [bark(rod(RG,[a,(a+b)/2+V(rng.uniform(-.02,.02),0,rng.uniform(-.02,.02)),b],[r*1.08,r,r*.85],col,B,6),rng,b-a,.16,6)]
# ---------- Очаги ----------
def base(i): s=S();rng=np.random.default_rng(2110+i);return s,rng,wood(rng)
def tufts(s,rng,n,r0,r1,cols,L=(.10,.20)):
    for _ in range(n): a=rng.uniform(0,6.28);r=rng.uniform(r0,r1);s.leaf(V(np.cos(a)*r,0,np.sin(a)*r),V(np.cos(a)*.6+rng.uniform(-.3,.3),1,np.sin(a)*.6+rng.uniform(-.3,.3)),V(0,0,1),rng.uniform(*L),.026,hx(cols[int(rng.integers(len(cols)))],rng.uniform(.86,1.12)),V(0,1,0),0)
def hearth0():
    """лагерь: полевые камни, тренога, котёл с похлёбкой, полосатые одеяла"""
    s,rng,ms=base(0);sd=1;ms+=rim(rng,12,.76,(.13,.15,.18),(0x9A9284,0x86807A,0xA89C88,0x7C7672));apex=V(0,1.86,0)
    for k in range(3): a=k*2.094+1.571;f=V(np.cos(a)*.86,-.03,np.sin(a)*.86);e=apex+(apex-f)*.10+V(np.cos(a+1)*.02,0,np.sin(a+1)*.02);ms+=twig(rng,f,e,.038,(0x8A6242,0x7A5638,0x96704C)[k]);ms+=cut(e,e+unit(e-f)*.01,.034,rng)[:2]
    for k in range(4): ms.append(rod(RG,[V(np.cos(q)*.062,1.825+.028*k+.012*np.sin(q*2),np.sin(q)*.062) for q in np.linspace(0,6.28,8)],[.017]*8,0xD2B988,B,4))
    ms+=links((0,1.81,0),(0,1.55,0),5);ms+=bail(.92,1.18)+pot(.92,1.18)
    ms+=[rod(RG,[V(.10,1.24,.06),V(.31,1.53,.16),V(.37,1.59,.17)],[.013,.013,.017],0xB08A54,B,5)]
    ms+=mat(rng,at(0,sd),face_(*at(0,sd))+4,.94,.62,stripes((0xC23A34,0xEAD9AE,0xC23A34,0x8E2A2A)),12,4,0xEAD9AE,curl=.05)
    ms+=mat(rng,at(1,sd),-3,.92,.60,stripes((0x2F6EA0,0xEAD9AE,0x2F6EA0,0x234E78)),12,4,0xEAD9AE)
    ms+=pelt_(rng,at(2,sd),face_(*at(2,sd))+8,.92,(0x8A6648,0x6A4A34,0x9A7452));ms+=pelt_(rng,at(3,sd),face_(*at(3,sd))-6,.90,(0xB89A76,0x8E6E50,0xCBB08C))
    ms+=mat(rng,at(4,sd),face_(*at(4,sd)),.86,.58,weave(0xD8BC72,0xBE9C54),10,6,None,wav=.006)
    # миски, ложка и вязанка хвороста у кольца
    for x,z,c in((.98,.42,0xA8794C),(.92,.66,0x8E6240)): q=np.arange(9)*2*np.pi/9;g=lambda r,h:np.c_[x+np.cos(q)*r,np.full(9,h),z+np.sin(q)*r];ms.append(loft(RG,[g(.05,0),g(.105,.055),g(.110,.066),g(.088,.060),g(.05,.030)],[c,tuple_mix(c,1.2),tuple_mix(c,.7),0xD07A34],B,crease=30))
    for k in range(5): z=-.10-.075*(k%3)-.03*(k//3);y=.045+.075*(k//3);ms+=twig(rng,(-.98,y,z-.22),(-1.02+.04*(k%2),y,z+.24),.036)
    s.mesh(ms,.58,dist=.4);tufts(s,rng,26,.90,1.08,(0x7FA03E,0x94B048,0x6C8C36));return s.save('hearth0',1.7)
def hearth1():
    """лес: замшелые валуны, рыба и грибы на прутьях, спилы вместо лавок, палая листва"""
    s,rng,ms=base(1);sd=-1;st=rim(rng,9,.78,(.17,.20,.23),(0x82847E,0x74766E,0x908E82),jit=.18)
    for k,a in enumerate((.25,1.05,1.95,2.85,3.75,5.45)):
        o=V(np.cos(a),0,np.sin(a));f=o*.96;e=o*.30+V(0,.92+.06*(k%2),0);d=unit(e-f);ms.append(rod(RG,[f,e],[.017,.011],0x9A7448,B,5))
        if k%2==0: ms+=fish(f+d*.62,d,1.15,((0xC88A4A,0xE8B870,0x9A5E30),(0xB87A44,0xDCA45C,0x8A5228))[k//2%2])
        else:
            for j,y in enumerate((.60,.78,.93)): p=f+d*y;ms+=[rod(RG,[p-d*.028,p,p+d*.030,p+d*.052],[.020,.062-.008*j,.050-.006*j,.010],[0xF0DEBC,(0xB4562E,0xC8743A)[j%2],(0xB4562E,0xC8743A)[j%2]],B,7,crease=40)]
    ms+=slice_(rng,at(0,sd),.40)+slice_(rng,at(1,sd),.37)+slice_(rng,at(2,sd),.38)+slice_(rng,at(3,sd),.39)
    ms+=pelt_(rng,at(4,sd),face_(*at(4,sd)),.92,(0xB4663A,0x8A4426,0xD0824C))
    ms+=mush(V(-.99,0,-.34),1.2)+mush(V(-1.08,0,-.22),.8)+mush(V(.72,0,.78),1.1,0xC98A4A)
    s.mesh(ms,.55,dist=.4);s.mesh(st,.60,moss=(0x6E9438,.52,2.6),dist=.4)
    for k in range(46):
        a=rng.uniform(0,6.28);r=rng.uniform(1.0,2.35);t=rng.uniform(0,6.28);s.leaf(V(np.cos(a)*r,.02+.02*rng.random(),np.sin(a)*r),V(np.cos(t),rng.uniform(-.04,.14),np.sin(t)),V(0,1,0),.15,.05,hx((0xE4762B,0xD9A13B,0xC9432C,0xF0A330)[k%4],rng.uniform(.84,1.1)),V(0,1,0),0)
    tufts(s,rng,30,.92,1.12,(0x7FA03E,0x94B048,0x6C8C36));return s.save('hearth1',1.2)
def hearth2():
    """каменоломня: сланцевые плиты на ребре, железная решётка, медный чайник, мешковина, кирка"""
    s,rng,ms=base(2);sd=-1;SL=(0x66788C,0x7A8CA0,0x586A7C,0x8A9AAC);n=8
    for i in range(n):
        a=(i+.5)*2*np.pi/n;h=rng.uniform(.15,.22) if i not in(1,2) else .27;ms.append(soot(PR.block(rng,(np.cos(a)*.78,h*.9,np.sin(a)*.78),(.085,h,.285),SL[i%4],.03,.55,turn(-np.degrees(a),0,rng.uniform(-5,7)),True)));b=a+np.pi/n;ms.append(rock(RG,V(np.cos(b)*.92,.05,np.sin(b)*.92),np.array([.11,.075,.10])*rng.uniform(.8,1.2),SL[(i+1)%4],B,i+40,turn(i*50),j=.15,sub=1))
    y=.47                                             # решётка лежит на дальних плитах и двух ножках
    for x in np.linspace(-.50,.50,7): ms.append(slat((x,y,.36),(.016,.014,.36),0x4A4A52,turn()))
    for z in(.02,.70): ms.append(slat((0,y+.004,z),(.56,.020,.020),0x5A5058,turn()))
    for x in(-.52,.52): ms.append(rod(RG,[V(x,y,.02),V(x*1.04,.05,-.02)],[.018,.018],0x4A4A52,B,5))
    ms+=kettle((.17,y+.02,.40),1.05,152);ms+=[M.join(scaled(pot(0,.50,0x44464E,0xD07A34),1,0,(-.27,y+.03,.42)))]
    BR=(0xB89A6A,0xA08252,0xC8AC7C)
    for i in(0,2,4): ms+=mat(rng,at(i,sd),face_(*at(i,sd))+(6,-8,3)[i//2],.90,.60,(lambda k:lambda u,v:0x7E5A3A if abs(u-.5)<.06 and k else BR[(int(u*8)+int(v*4)*2)%3])(i!=2),8,4,None,curl=.06,y=.075)
    ms+=mat(rng,at(1,sd),2,.92,.60,stripes((0x4E6E8E,0x6E90B0,0x4E6E8E,0xD8D0BC)),12,4,0xD8D0BC,y=.075);ms+=mat(rng,at(3,sd),face_(*at(3,sd)),.88,.58,stripes((0xB0683A,0xD08C54,0x8A4C2C)),9,4,0xE0C8A0,y=.075)
    p=V(-.92,.04,-.62);ms+=[rod(RG,[p,p+V(.66,.02,-.30)],[.026,.022],0x9A7048,B,6)];h=p+V(.60,.03,-.27);ms.append(rod(RG,[h+V(-.10,-.01,-.22),h+V(-.02,.02,-.10),h,h+V(-.0,.02,.12),h+V(-.12,-.01,.24)],[.004,.026,.036,.026,.004],[0xA8B2BE,0x7A8490,0x7A8490,0xA8B2BE],B,5,crease=20))
    s.mesh(ms,.58,dist=.4);tufts(s,rng,14,.98,1.14,(0x8A9A5A,0xA0A468));return s.save('hearth2',1.)
def hearth3():
    """перевал: гранитный ветролом с севера, снег снаружи подтаял, котелок на журавле, шкуры"""
    s,rng,ms=base(3);sd=1;G=(0x7A8698,0x8C98AA,0x6A7688,0x9AA6B6);SN=0xF2F7FC;ms+=rim(rng,11,.77,(.14,.15,.19),G,jit=.15)
    for lv,(r,y,hh) in enumerate(((.80,.38,.115),(.82,.58,.10),(.83,.75,.085))):
        n=(7,6,4)[lv]
        for k in range(n):
            a=np.pi/2+(k-(n-1)/2)*(.36,.36,.36)[lv]+rng.uniform(-.03,.03);ms.append(soot(PR.block(rng,(np.cos(a)*r,y,np.sin(a)*r),(.11,hh,.142),G[(k+lv)%4],.035,.5,turn(-np.degrees(a),0,rng.uniform(-4,4)))))
    def cap(a,r,y,w,h=.05): ms.append(rock(RG,V(np.cos(a)*r,y,np.sin(a)*r),(.115,h,w),SN,B,int(rng.integers(1e6)),turn(-np.degrees(a)),j=.10,bev=.7,sub=1))
    for a,y,w in((np.pi/2-.54,.86,.17),(np.pi/2-.18,.87,.19),(np.pi/2+.18,.86,.18),(np.pi/2+.54,.87,.17),(np.pi/2-.95,.70,.12),(np.pi/2+.95,.70,.12)): cap(a,.85,y,w)
    for k in range(9): a=2.75+k*.44;ms.append(rock(RG,V(np.cos(a)*1.00,.02,np.sin(a)*1.00),(.13,.075,.24),(SN,0xDCE9F5)[k%2],B,k+70,turn(-np.degrees(a)),j=.12,bev=.7,sub=1))
    ms+=twig(rng,(-.93,-.02,-.12),(.20,1.42,.06),.036,0x5E4636);ms+=twig(rng,(-.60,-.02,.42),(-.44,.62,.0),.030,0x6E5442)+twig(rng,(-.62,-.02,-.50),(-.43,.64,-.02),.030,0x6E5442)
    ms+=links((.10,1.30,.04),(.02,1.10,0),4);ms+=scaled(bail(.0,.92)+pot(.0,.92,0x3A3E4A,0xC8743A),1,0,(.0,.66,0))
    F=((0xE8E4DC,0xB8B4B0,0xF4F1EA),(0x7E6A5C,0x5A4A40,0x927C6C),(0xA8AEB8,0x7A828E,0xC0C6CE),(0x9A7450,0x6E4E34,0xB08A62),(0xD8D2C6,0xA49C90,0xEAE4D8))
    for i in range(5): ms+=pelt_(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-10,10),.96,F[i])
    s.mesh(ms,.55,dist=.4);return s.save('hearth3',1.5)
TQ,TQ2,SAF,CRM,SND=0x1F9AA0,0x157078,0xEBA62E,0xC03632,0xF0DFB4
def hearth4():
    """пески: глиняная чаша в изразцах, латунный кофейник, ковры и подушки"""
    s,rng,ms=base(4);sd=-1;n=20;q=np.arange(n)*2*np.pi/n;g=lambda r,y:np.c_[np.cos(q)*r,np.full(n,y),np.sin(q)*r];CL=0xC8784A
    m=loft(RG,[g(.92,-.03),g(.95,.05),g(.89,.09),g(.86,.25),g(.93,.30),g(.93,.345),g(.72,.345),g(.64,.24),g(.60,.06)],[tuple_mix(CL,.82),tuple_mix(CL,.95),CL,tuple_mix(CL,1.1),tuple_mix(CL,1.2),tuple_mix(CL,1.12),0x6A4232,SOOT],B,cap=False,crease=26);ms.append(m)
    for k in range(n):                                # изразцы по стенке и по борту
        a=(k+.5)*2*np.pi/n;t=turn(-np.degrees(a));c=(TQ,SND,TQ2,SAF)[k%4];ms.append(slat((np.cos(a)*.878,.17,np.sin(a)*.878),(.014,.062,.112),c,t));ms.append(slat((np.cos(a)*.890,.17,np.sin(a)*.890),(.008,.034,.034),(SAF,CRM,SND,TQ2)[k%4],R.from_euler('y',-np.degrees(a),degrees=True)*R.from_euler('x',45,degrees=True)));ms.append(slat((np.cos(a)*.825,.350,np.sin(a)*.825),(.070,.008,.112),(SND,TQ,SND,TQ2)[k%4],t))
    def dallah(c,k,yaw):
        w=np.arange(10)*2*np.pi/10;h=lambda r,y:np.c_[np.cos(w)*r,np.full(10,y),np.sin(w)*r];BRS=0xD8A23A;o=[loft(RG,[h(.10,0),h(.13,.05),h(.12,.12),h(.065,.21),h(.085,.30),h(.09,.315),h(.03,.38),h(.012,.43)],[tuple_mix(BRS,.8),BRS,tuple_mix(BRS,1.15),BRS,tuple_mix(BRS,1.2),tuple_mix(BRS,.9),BRS],B,crease=30)];o+=[rod(RG,[V(.07,.20,0),V(.16,.30,0),V(.23,.27,0)],[.030,.022,.006],BRS,B,5),rod(RG,[V(-.07,.29,0),V(-.17,.28,0),V(-.18,.15,0),V(-.10,.07,0)],[.014]*4,tuple_mix(BRS,.7),B,5)];return scaled(o,k,yaw,c)
    ms+=dallah((.60,.35,.56),.92,-140)
    for x,z in((-.20,.80),(-.02,.82)): w=np.arange(8)*2*np.pi/8;h=lambda r,y:np.c_[x+np.cos(w)*r,np.full(8,.355+y),z+np.sin(w)*r];ms.append(loft(RG,[h(.022,0),h(.040,.055),h(.034,.055),h(.020,.02)],[SND,TQ,0x6A3A22],B))
    K=((CRM,TQ2,SND,SAF),(TQ2,CRM,SND,SAF),(0x7A3A6E,SAF,SND,TQ),(SAF,CRM,SND,TQ2),(CRM,SAF,TQ,SND))
    for i in range(5): ms+=mat(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-6,6),1.02,.66,rug(K[i][0],K[i][1],K[i][2],K[i][3]),21,10,SND,wav=.008,y=.065)
    s.mesh(ms,.55,dist=.4);return s.save('hearth4',1.)
def hearth5():
    """кузница: базальтовые шестигранники разной высоты, в углях греются клещи и клинок, в щелях жар"""
    s,rng,ms=base(5);sd=1;BS=(0x3E3A48,0x4A4656,0x34303C,0x565264);n=13
    for i in range(n):
        a=i*2*np.pi/n+.1;h=rng.uniform(.20,.34)+(.34*max(0,np.sin(a))**2);r=.80;p=V(np.cos(a)*r,-.05,np.sin(a)*r);w=rng.uniform(.165,.195);c=BS[i%4];m=rod(RG,[p,p+V(0,h,0),p+V(0,h+.03,0)],[w,w,w*.80],[c,tuple_mix(c,1.35)],B,6,crease=10);ms.append(soot(m,.60,.55))
        if i%2: b=a+np.pi/n;ms.append(lit(slat((np.cos(b)*.78,.10,np.sin(b)*.78),(.10,.09,.018),0xFF6A1E,turn(-np.degrees(b))),1.))
    # клещи держат заготовку, рядом греется клинок
    ms+=[rod(RG,[V(.98,.52,-.30),V(.40,.30,-.12),V(.22,.24,-.06)],[.016,.018,.014],0x6A6E7A,B,5),rod(RG,[V(.98,.46,-.38),V(.42,.29,-.10),V(.24,.19,-.10)],[.016,.018,.014],0x7A7E8A,B,5),lit(slat((.12,.20,-.07),(.13,.035,.05),0xFFB040,turn(18,0,-8)),1.)]
    b=V(-.94,.50,-.42);d=unit(V(.86,-.30,.36));ms+=[rod(RG,[b,b+d*.20],[.028,.026],0x5A3424,B,6),rod(RG,[b+d*.20-V(.05,0,-.12),b+d*.20+V(.05,0,-.12)],[.018,.018],0xC8963A,B,5),blade(RG,b+d*.21,d,V(0,1,0),.36,.040,.012,0x8E96A4,0xB8C0CC,B,tip=.02),lit(blade(RG,b+d*.56,d,V(0,1,0),.34,.038,.012,0xFF8A2A,0xFFC050,B),1.)]
    H=((0x7A2E26,0x521C1A,0x98443A),(0x4A4048,0x302A32,0x5E525C))
    def scales(c1,c2): return lambda u,v:(c1,c2)[(int(u*10)+(int(v*6)%2)*1)%2]
    ms+=mat(rng,at(0,sd),face_(*at(0,sd))-5,.94,.62,scales(0x7A2E26,0x9A4632),12,6,None,curl=.05);ms+=mat(rng,at(1,sd),3,.94,.62,stripes((0x3E3844,0x8A3A2C,0x3E3844,0xC8803A)),12,4,0xC8803A)
    ms+=pelt_(rng,at(2,sd),face_(*at(2,sd)),.95,H[1]);ms+=mat(rng,at(3,sd),face_(*at(3,sd))+7,.92,.60,stripes((0x6E3A2A,0x8E5236,0x54281E)),9,4,0xB08A54);ms+=pelt_(rng,at(4,sd),face_(*at(4,sd)),.92,H[0])
    s.mesh(ms,.55,dist=.4);return s.save('hearth5',1.)
def hearth6():
    """погост: тёсаное кольцо с замком на лицевой стороне, свечи на камнях, котелок на кованом крюке, шерстяные пледы"""
    s,rng,ms=base(6);sd=-1;ST_=(0xA8A8B4,0x9494A4,0xB8B4BA,0x868698);n=12
    for i in range(n):
        a=(i+.5)*2*np.pi/n;ms.append(soot(PR.block(rng,(np.cos(a)*.80,.13,np.sin(a)*.80),(.13,.15,.198),ST_[i%4],.03,.5,turn(-np.degrees(a),0,rng.uniform(-3,3)),True)))
        if np.sin(a)>-.3 or i%2: ms.append(soot(PR.block(rng,(np.cos(a+.26)*.80,.345,np.sin(a+.26)*.80),(.115,.072,.19),ST_[(i+2)%4],.025,.5,turn(-np.degrees(a+.26),0,rng.uniform(-3,3)))))
    for k,(a,h) in enumerate(((.62,.15),(.78,.10),(2.36,.13),(2.55,.18),(2.72,.09),(3.9,.10),(5.6,.12))): r=.80+.03*(k%2);y=.415 if np.sin(a)>-.1 else .28;ms+=flatl([wax(V(np.cos(a)*r,y,np.sin(a)*r),h,(0xF4E8CE,0xE8D8B4)[k%2],1.15)])
    I=0x3C3A46;ms+=[rod(RG,[V(0,-.02,.93),V(0,1.30,.93),V(0,1.52,.84),V(0,1.58,.60),V(0,1.54,.30),V(0,1.46,.08)],[.032,.028,.026,.024,.022,.016],I,B,6),rod(RG,[V(0,1.10,.92),V(0,1.22,.66),V(0,1.52,.52)],[.014,.014,.014],I,B,5),rod(RG,[V(0,1.46,.08),V(0,1.40,.02),V(0,1.32,.0)],[.016,.014,.012],I,B,5)]
    ms+=links((0,1.34,0),(0,1.12,0),5,.015,I);ms+=scaled(bail(0,.95,.62,I)+pot(0,.95,0x34323E,0x9AA84A),1,0,(0,.64,0))
    W=((0x5A3E6E,0x7A5A90,0x5A3E6E,0xD8C8A0),(0x3E5A4A,0x587A62,0x3E5A4A,0xD8C8A0),(0x6E3444,0x8E4A5A,0x6E3444,0xC8B08A),(0x46506E,0x626E90,0x46506E,0xD0CCDC))
    for i in range(4): ms+=mat(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-7,7),.94,.62,stripes(W[i]),12,4,W[i][3],curl=.05*(i%2))
    ms+=pelt_(rng,at(4,sd),face_(*at(4,sd)),.92,(0x8E8898,0x6A6474,0xA8A2B0))
    s.mesh(ms,.55,dist=.4);tufts(s,rng,20,.96,1.12,(0x7E7A9A,0x6E8A5A,0x8E86A8));return s.save('hearth6',1.5)
def tongue(i):
    """язык пламени высотой 1 м: снизу жёлтый, к острию красный; 0 — тёплый, 1 — мёртвый зелёный. Светится целиком"""
    s=S();rng=np.random.default_rng(2130);pal=((0xFFE88A,0xFFCB45,0xFF9E2A,0xFA6A1C,0xE23E14),(0xD8FFD0,0x9CFFA0,0x4FEB82,0x22B878,0x147A66))[i];n=6;Y=(0,.10,.26,.46,.68,.86,1.);R_=(.12,.20,.225,.175,.105,.050,.004);rg=[]
    for k,(y,r) in enumerate(zip(Y,R_)): q=np.arange(n)*2*np.pi/n+y*1.1;c=V(.085*np.sin(y*5.2)*y,y,.050*np.sin(y*4+1)*y);rg.append(np.c_[np.cos(q)*r,np.zeros(n),np.sin(q)*r]*(1+rng.uniform(-.10,.10,(n,1)))+c)
    m=loft(RG,rg,0xFFFFFF,B);v=m.v;P0=np.array([hexc(c) for c in pal]);K=(0,.22,.45,.72,1.)
    y=v[m.f][:,:,1];cc=np.stack([np.interp(y,K,P0[:,j]) for j in range(3)],-1)*rng.uniform(.93,1.07,len(m.f))[:,None,None];m.cc=np.clip(cc,0,1);m.em[:]=1.;s.mesh([m],0);return s.save(f'tongue{i}',1.)
ALL=dict([('embers0',embers),('tongue0',lambda:tongue(0)),('tongue1',lambda:tongue(1))]+[(f'hearth{i}',globals()[f'hearth{i}']) for i in range(7)])
def one(n): return ALL[n]()
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,sys.argv[1:] or list(ALL)): print(r)
