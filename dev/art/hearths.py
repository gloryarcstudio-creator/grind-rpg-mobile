"""Очаги: у каждой земли свой. Лагерь — тренога с котлом и полосатые одеяла, лес — замшелые валуны и рыба на прутьях,
каменоломня — плиты с решёткой и чайник, перевал — ветролом из гранита и шкуры, пустыня — изразцовая чаша и ковры,
кузница — базальт с клещами в углях, погост — тёсаное кольцо со свечами.
Всё высокое стоит не дальше 0.9 м от середины, где ходить нельзя; подстилки плоские и лежат там, где отряд садится на заставке.
Угли — отдельная модель embers0: пока очаг не зажжён, её не видно. hearths.py [имена] собирает только нужное, потом OUT=models kit.py camp (рисованная
текстура, общий лист camp) и press.py env/hearth0…"""
import sys
from village import *
from gates import icicle
from tombs import wax
from courts import skull
import props as PR
from props import bark,cut,hx,AUT,mush
from fur import hue
import camp as C
SEAT=[(np.cos(np.radians(a))*1.8,np.sin(np.radians(a))*1.8) for a in(142,92,186,-4,222)]   # места отряда, как в World.Muster
at=lambda i,side:(-SEAT[i][0]*side,SEAT[i][1])      # в файле ось x развёрнута
face_=lambda x,z:np.degrees(np.arctan2(-x,-z))       # поворот лицом к огню
def embers():
    """жар: россыпь углей, красные трещины на дровах"""
    s=S();rng=np.random.default_rng(2100);ms=[]
    for k in range(30):
        a=k*2.4;r=.52*np.sqrt((k+.5)/30);z=rng.uniform(.045,.085);m=rock(RG,V(np.cos(a)*r,.105+.035*(1-r/.52)+rng.uniform(0,.02),np.sin(a)*r),(z,z*.7,z),(0xFF5A1C,0xFF7A24,0xF2401A,0xFFA038)[k%4],B,k+5,turn(k*40),j=.16,sub=0);m.em[:]=1.;ms.append(m)
    for a,r,h in C.LOGS:
        d=V(np.cos(a),0,np.sin(a));A,T=C.logline(a,r,h);u=(T-A)/np.linalg.norm(T-A);x=unit(np.cross(u,V(0,1,0)));y=np.cross(x,u)
        for k in range(5):
            t=.42+.12*k;p=A+(T-A)*t;R0=.076-.022*t;f=rng.uniform(0,6.28) if k%2 else rng.uniform(-.9,.9)-1.57;c=p+(x*np.cos(f)+y*np.sin(f))*R0*.92
            m=rod(RG,[c-u*.05,c,c+u*.055],[.004,.019,.004],(0xFF7A24,0xFFB040),B,4,crease=10);m.em[:]=1.;ms.append(m)
    s.mesh(ms,.1);return s.save('embers0',.6)
# ---------- Очаги ----------
def base(i): s=S();rng=np.random.default_rng(2110+i);k=C.Kit();return s,rng,k,k.add(C.wood(rng))
def tufts(s,rng,n,r0,r1,cols,L=(.10,.20)):
    """пучки травы у камней"""
    o=[]
    for _ in range(n):
        a=rng.uniform(0,6.28);r=rng.uniform(r0,r1);p=V(np.cos(a)*r,0,np.sin(a)*r)
        for _ in range(3): i=len(s.v);s.leaf(p+V(rng.uniform(-.03,.03),0,rng.uniform(-.03,.03)),V(np.cos(a)*.5+rng.uniform(-.5,.5),1,np.sin(a)*.5+rng.uniform(-.5,.5)),V(0,0,1),rng.uniform(*L),.020,hx(cols[int(rng.integers(len(cols)))],rng.uniform(.86,1.12)),V(0,1,0),0);o+=s.v[i:]
    return o
def fallen(s,rng,n,cols):
    """палая листва"""
    o=[]
    for k in range(n): a=rng.uniform(0,6.28);r=rng.uniform(1.0,2.35);t=rng.uniform(0,6.28);i=len(s.v);s.leaf(V(np.cos(a)*r,.02+.02*rng.random(),np.sin(a)*r),V(np.cos(t),rng.uniform(-.04,.14),np.sin(t)),V(0,1,0),.15,.05,hx(cols[k%len(cols)],rng.uniform(.84,1.1)),V(0,1,0),0);o+=s.v[i:]
    return o
CREAM=0xEAD9AE
def hearth0():
    """лагерь: полевые камни, тренога, котёл с похлёбкой, полосатые одеяла"""
    s,rng,k,ms=base(0);sd=1;ms+=k.add(C.rim(rng,12,.77,(.135,.155,.185),(0x7E766A,0x6A6560,0x8A7F6E,0x625C5A)));apex=V(0,1.86,0);o=[]
    for j in range(3): a=j*2.094+1.571;f=V(np.cos(a)*.86,-.03,np.sin(a)*.86);e=apex+(apex-f)*.10+V(np.cos(a+1)*.02,0,np.sin(a+1)*.02);t=np.linspace(0,1,8)[:,None];w=np.cross(e-f,V(0,1,0));w/=np.linalg.norm(w);o+=C.stick(rng,f+(e-f)*t+w*(.022*np.sin(t*6+j*2)),np.linspace(.043,.031,8),(0x7A563A,0x94704C,0x8A6242),10,.08)
    for j in range(5): o.append(C.of(rod(RG,[V(np.cos(q)*.066,1.812+.024*j+.012*np.sin(q*2+j),np.sin(q)*.066) for q in np.linspace(0,6.28,13)],[.016]*13,(0xD2B988,0xC2A672)[j%2],B,6,crease=70),C.PLAIN))
    o+=C.links((0,1.80,0),(0,1.52,0),6)+C.pot((0,.92,0),1.12)
    P=C.arc([V(.05,1.24,.05),V(.17,1.37,.09),V(.30,1.53,.14),V(.36,1.60,.15)],9);o.append(C.pipe(P,np.linspace(.012,.017,len(P)),0xB08A54,8,C.LOG,False))
    o+=k.rug(rng,at(0,sd),face_(*at(0,sd))+4,.94,.62,C.bands((2,0xC23A34),(1.1,CREAM,'zig',0x8E2A2A),(1,0xC23A34),(.5,CREAM),(2.2,0x7E2628,'dia',0xE8BE66,5),(.5,CREAM),(1,0xC23A34),(1.1,CREAM,'zig',0x8E2A2A),(2,0xC23A34)),CREAM,curl=.05,seed=11)
    o+=k.rug(rng,at(1,sd),-3,.92,.60,C.bands((1.6,0x2F6EA0),(.4,CREAM),(1.8,0x234E78,'dia',CREAM,5),(.4,CREAM),(2.4,0x2F6EA0,'zig',0x7FB2D2),(.4,CREAM),(1.8,0x234E78,'dia',CREAM,5),(.4,CREAM),(1.6,0x2F6EA0)),CREAM,seed=12)
    o+=k.pelt(rng,at(2,sd),face_(*at(2,sd))+8,.94,(0x8A6648,0x553A2A,0xC29A70),21);o+=k.pelt(rng,at(3,sd),face_(*at(3,sd))-6,.92,(0xB48E64,0x7E5A3C,0xE2C89C),22,0xF0E2C4)
    o+=k.rug(rng,at(4,sd),face_(*at(4,sd)),.86,.58,C.bands((1,0xD8BC72),(.5,0x9A7A3E),(3,0xD8BC72,'dot',0xB08E4C,9),(.5,0x9A7A3E),(3,0xD8BC72,'dot',0xB08E4C,9),(.5,0x9A7A3E),(1,0xD8BC72)),0xC8A85C,seed=13,pitch=.019,rough=.16)
    # миски и вязанка хвороста у кольца
    o+=C.bowl(1.02,.42,0xA8794C)+C.bowl(.94,.70,0x8E6240)
    for j in range(7): z=-.10-.07*(j%4)-.035*(j//4);y=.045+.066*(j//4);x=-1.05;q=rng.uniform(-.04,.04);o+=C.stick(rng,[V(x+q,y,z-.24),V(x+.01,y+.008,z),V(x-q,y,z+.24)],[.034,.036,.032],(0x7A5A40,0x8E6A4A,0x7A5A40),8,.09,(1,1))
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth0',[(np.array(tufts(s,rng,16,.93,1.10,(0x7FA03E,0x94B048,0x6C8C36))),C.LEAF)]);return s.save('hearth0',1.7)
def hearth1():
    """лес: замшелые валуны, рыба и грибы на прутьях, спилы вместо лавок, палая листва"""
    s,rng,k,ms=base(1);sd=-1;st=k.add(C.rim(rng,9,.79,(.175,.205,.235),(0x6E716A,0x60635C,0x7C7A6E),cuts=7));o=[]
    for j,a in enumerate((.25,1.05,1.95,2.85,3.75,5.45)):
        q=V(np.cos(a),0,np.sin(a));f=q*.96;e=q*.30+V(0,.92+.06*(j%2),0);d=unit(e-f);o+=C.stick(rng,[f,f+(e-f)*.5,e],[.018,.015,.011],(0x8A6640,0xB08A5C),7,.05,(0,1))
        if j%2==0: o+=C.fish(f+d*.60,d,1.15,((0x8E6A48,0xE8B870,0x9A5E30),(0x7E6248,0xDCA45C,0x8A5228))[j//2%2])
        else:
            for i,y in enumerate((.58,.74,.89)): o+=C.shroom(f+d*(y-.07),1.0-.10*i,(0xB4562E,0xC8743A)[i%2],d=d)
    for i,r in((0,.40),(1,.37),(2,.38),(3,.39)):
        c=at(i,sd);n=26;q=np.arange(n)*2*np.pi/n+rng.uniform(0,6);w=r*(1+.035*np.sin(q*3+i)+.02*np.sin(q*8));R=[np.c_[c[0]+np.cos(q)*w*z,np.full(n,y),c[1]+np.sin(q)*w*z] for z,y in((1.05,-.01),(1.03,.03),(1.,.070),(.955,.080))];m=loft(RG,R,0xFFFFFF,B,cap=False,crease=50);v=m.v;o.append(C.of(C.paint(m,np.tile(hexc(0x6A4C38),(len(v),1))*(1+.16*C.wob(v,38,i))[:,None]),C.LOG))
        v=np.vstack([R[-1],[[c[0],.083,c[1]]]]);m=solid(RG,v,[[j,(j+1)%n,n] for j in range(n)],0xFFFFFF,B,0,60)
        if np.cross(m.v[m.f[0][1]]-m.v[m.f[0][0]],m.v[m.f[0][2]]-m.v[m.f[0][0]])[1]<0: m.f=m.f[:,::-1]
        o.append(C.of(C.paint(m,np.vstack([np.tile(hexc(0xA87A48),(n,1)),hexc(0xC89C66)])),C.END))
    o+=k.pelt(rng,at(4,sd),face_(*at(4,sd)),.94,(0xB4622E,0x7E3C1E,0xEAB070),23)
    o+=C.shroom((-1.02,0,-.34),1.7,0xD9482A)+C.shroom((-1.10,0,-.20),1.1,0xD9482A)+C.shroom((.74,0,.80),1.5,0xC98A4A)+C.shroom((.86,0,.74),1.0,0xC98A4A)
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);s.mesh(st,.42,moss=(0x6E9438,.50,2.4),dist=.4);l=fallen(s,rng,46,(0xE4762B,0xD9A13B,0xC9432C,0xF0A330))+tufts(s,rng,18,.95,1.14,(0x7FA03E,0x94B048,0x6C8C36));k.save('hearth1',[(np.array(l),C.LEAF)]);return s.save('hearth1',1.2)
def cube():
    """куб, у которого каждая грань поделена на 4 на 4: узкие ряды у рёбер скругляются"""
    u=(-1.,-.5,0.,.5,1.);v=[];f=[]
    for a in range(3):
        for s in(-1,1):
            k=len(v)
            for x in u:
                for y in u: p=[0,0,0];p[a]=s;p[(a+1)%3]=x;p[(a+2)%3]=y;v.append(p)
            for i in range(4):
                for j in range(4): q=[k+i*5+j,k+i*5+j+1,k+(i+1)*5+j+1,k+(i+1)*5+j];q=q if s<0 else q[::-1];f+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    v=np.array(v,float);u_,i=np.unique(v,axis=0,return_inverse=True);return u_,i.ravel()[np.array(f)]
CUBE=cube()
def ashlar(rng,p,h,col,t,sooty=.8,cuts=0,bev=.30,j=.035):
    """тёсаный камень со стёртыми рёбрами: гладкий свет на рёбрах, плоские грани чуть волнистые"""
    h=np.array(h,float);g=.20*h.min();v,f=CUBE;e=np.sign(v)*np.maximum(np.abs(v)-.5,0)*2;v=np.where(np.abs(v)>.99,np.sign(v)*h,np.where(np.abs(v)>.4,np.sign(v)*(h-g*1.2),0));c=np.clip(v,-(h-g),h-g);o=v-c;L=np.linalg.norm(o,axis=1);v=c+o*np.where(L>1e-9,np.minimum(1,g/np.maximum(L,1e-9)),1)[:,None]
    for _ in range(3+cuts): n=np.array([rng.choice([-1,1]),rng.choice([-1,1]),rng.choice([-1,1])])*rng.uniform(.5,1,3);n/=np.linalg.norm(n);x=v@n;d=x.max()*rng.uniform(.86,.96);v=v-np.outer(np.maximum(x-d,0),n)
    u=v.copy();v=v+j*h.min()*C.wob(v,14,int(rng.integers(1e6)))[:,None]*np.sign(v);v=t.apply(v)+np.array(p,float);m=solid(RG,v,f,0xFFFFFF,B,0,40);c=np.tile(hexc(col)*rng.uniform(.92,1.08),(len(v),1))*(1+.06*C.wob(u,9,3)+.12*u[:,1]/h[1])[:,None];return C.of(C.paint(m,C.soot_(m,c,sooty) if sooty else c),C.STONE)
def hearth2():
    """каменоломня: сланцевые плиты на ребре, железная решётка, медный чайник, мешковина, кирка"""
    s,rng,k,ms=base(2);sd=-1;SL=(0x54657A,0x64768A,0x4A5B6D,0x708294);n=8;o=[]
    for i in range(n):
        a=(i+.5)*2*np.pi/n;h=rng.uniform(.15,.22) if i not in(1,2) else .27;o.append(ashlar(rng,(np.cos(a)*.78,h*.9,np.sin(a)*.78),(.085,h,.285),SL[i%4],turn(-np.degrees(a),0,rng.uniform(-5,7)),cuts=2));b=a+np.pi/n;o.append(C.stone(rng,V(np.cos(b)*.92,.05,np.sin(b)*.92),np.array([.11,.075,.10])*rng.uniform(.8,1.2),SL[(i+1)%4],turn(i*50),7,1,0,.6))
    y=.47                                             # решётка лежит на дальних плитах и двух ножках
    for x in np.linspace(-.50,.50,9): o.append(C.pipe([V(x,y,0),V(x,y,.72)],[.013,.013],0x54545E,7))
    for z in(.02,.70): o.append(C.pipe([V(-.57,y+.008,z),V(.57,y+.008,z)],[.019,.019],0x625864,8))
    for x in(-.52,.52): o.append(C.pipe([V(x,y,.02),V(x*1.02,.25,.0),V(x*1.04,.05,-.02)],[.018]*3,0x54545E,7))
    o+=C.kettle((.17,y+.02,.40),1.05,152)+C.pot((-.27,y+.045,.42),.50,0x44464E)
    P_=((.70,.30,.12,.17,0xA08252),(.34,.70,.10,.15,0x8E6A44));Q_=((.30,.32,.11,.16,0x7E8A92),(.72,.66,.12,.15,0x9A7448))
    for i,y0,f in((0,.03,C.sack(0xB89A6A,0x7E5A3A,P_)),(2,.03,C.sack(0xA98C60,0x5E6E7E,Q_)),(4,.03,C.sack(0xC4A874,0x7E5A3A,Q_[::-1]))): o+=k.rug(rng,at(i,sd),face_(*at(i,sd))+(6,-8,3)[i//2],.90,.60,f,0xC8AC7C,.076,.05,seed=14+i,pitch=.019,rough=.18,n=11)
    o+=k.rug(rng,at(1,sd),2,.92,.60,C.bands((1.4,0x4E6E8E),(.4,0xD8D0BC),(1,0x6E90B0),(1.2,0xD8D0BC,'tri',0x3E5A78,9),(1.6,0x4E6E8E),(1.2,0x3E5A78,'tri',0xD8D0BC,9),(1,0x6E90B0),(.4,0xD8D0BC),(1.4,0x4E6E8E)),0xD8D0BC,seed=18)
    o+=k.rug(rng,at(3,sd),face_(*at(3,sd)),.88,.58,C.bands((1.2,0xB0683A),(.4,0xE0C8A0),(1.8,0x7E4226,'dia',0xE0B070,4),(.4,0xE0C8A0),(2,0xB0683A),(.4,0xE0C8A0),(1.8,0x7E4226,'dia',0xE0B070,4),(.4,0xE0C8A0),(1.2,0xB0683A)),0xE0C8A0,seed=19)
    p=V(-.94,.04,-.62);q=p+V(.66,.02,-.30);o+=C.stick(rng,[p,(p+q)/2,q],[.027,.024,.025],(0x9A7048,0xB08658),9,.03,(1,1));h=p+V(.60,.03,-.27);P=C.arc([h+V(-.12,-.01,-.25),h+V(-.03,.02,-.12),h,h+V(-.02,.02,.12),h+V(-.12,-.01,.26)],12);o.append(C.pipe(P,.034*np.clip(1.05-np.abs(np.linspace(-1,1,len(P)))**1.6,.12,1),0x9AA4B0,8));o.append(C.pipe([h-V(.05,.0,-.02),h+V(.05,0,-.02)],[.040,.040],0x7E8894,8))
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth2',[(np.array(tufts(s,rng,10,.98,1.14,(0x8A9A5A,0xA0A468))),C.LEAF)]);return s.save('hearth2',1.)
def hearth3():
    """перевал: гранитный ветролом с севера, снег снаружи подтаял, котелок на журавле, шкуры"""
    s,rng,k,ms=base(3);sd=1;G=(0x626E80,0x707C8E,0x566274,0x7C889A);SN=0xE8EFF7;o=C.rim(rng,11,.77,(.145,.155,.19),G)
    for lv,(r,y,hh) in enumerate(((.80,.38,.115),(.82,.58,.10),(.83,.75,.085))):
        n=(7,6,4)[lv]
        for j in range(n): a=np.pi/2+(j-(n-1)/2)*.36+rng.uniform(-.03,.03);o.append(ashlar(rng,(np.cos(a)*r,y,np.sin(a)*r),(.115,hh,.148),G[(j+lv)%4],turn(-np.degrees(a),0,rng.uniform(-4,4)),.8,1))
    snow=lambda p,q,t:C.stone(rng,p,q,SN,t,2,2,0,1.,C.ASH)
    for a,y,w in((np.pi/2-.54,.86,.17),(np.pi/2-.18,.87,.19),(np.pi/2+.18,.86,.18),(np.pi/2+.54,.87,.17),(np.pi/2-.95,.70,.13),(np.pi/2+.95,.70,.13)): o.append(snow(V(np.cos(a)*.85,y,np.sin(a)*.85),(.125,.055,w),turn(-np.degrees(a))))
    for j in range(9): a=2.75+j*.44;o.append(snow(V(np.cos(a)*1.00,.015,np.sin(a)*1.00),(.15,.080,.26),turn(-np.degrees(a))))
    for a,b,r in(((-.93,-.02,-.12),(.20,1.42,.06),.036),((-.60,-.02,.42),(-.44,.62,.0),.030),((-.62,-.02,-.50),(-.43,.64,-.02),.030)): a,b=V(*a),V(*b);o+=C.stick(rng,[a,a+(b-a)*.33+V(.012,0,.01),a+(b-a)*.66-V(.008,0,.012),b],[r*1.08,r,r*.95,r*.85],(0x56402F,0x6E5442,0x7E6450),10,.08)
    o+=C.links((.10,1.31,.04),(.02,1.13,0),4)+C.put(C.pot((0,0,0),.98,0x3E424E,0xC8743A),1,0,(.0,.50,0))
    F=((0xDCD8D0,0xA8A4A2,0xFFFFFF),(0x7A6456,0x4E3E36,0xAE9684),(0x9CA2AE,0x5E6674,0xD6DCE4),(0x96683E,0x5E3E26,0xCC9C68),(0xCCC4B6,0x8E867A,0xF4EEE0))
    for i in range(5): o+=k.pelt(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-10,10),.97,F[i],30+i,(None,None,None,0xF0E2C4,0x7E766C)[i],1.15)
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth3');return s.save('hearth3',1.5)
TQ,TQ2,SAF,CRM,SND=0x1F9AA0,0x157078,0xEBA62E,0xC03632,0xF0DFB4
def hearth4():
    """пески: глиняная чаша в изразцах, латунный кофейник, ковры и подушки"""
    s,rng,k,ms=base(4);sd=-1;n=40;CL=0xC8784A;n2=20;d=lambda q:tuple(hexc(CL)*q);o=[C.lathe((0,0,0),[(.92,-.03),(.955,.02),(.945,.06),(.895,.09),(.872,.16),(.870,.22),(.895,.27),(.935,.295),(.950,.320),(.935,.345),(.88,.352),(.74,.348),(.70,.330),(.64,.24),(.60,.06)],[d(.78),d(.9),d(1.),d(.9),d(.95),d(1.),d(1.05),d(1.15),d(1.22),d(1.2),d(1.1),d(.9),hexc(0x6A4232),hexc(0x3A2A26),hexc(0x2A2422)],n,60,False,C.CLAYW,False)]
    for i in range(n2):                                # изразцы по стенке и по борту
        a=(i+.5)*2*np.pi/n2;t=turn(-np.degrees(a));c=(TQ,SND,TQ2,SAF)[i%4]
        for p,h,q in(((np.cos(a)*.872,.17,np.sin(a)*.872),(.020,.062,.118),c),((np.cos(a)*.884,.17,np.sin(a)*.884),(.014,.030,.030),(SAF,CRM,SND,TQ2)[i%4])): m=slat(p,h,q,t if h[1]>.04 else t*turn(0,45));o.append(C.shiny(C.of(m,C.FOOD),251))
        a=i*2*np.pi/n2;m=slat((np.cos(a)*.84,.350,np.sin(a)*.84),(.050,.010,.048),(CRM,SAF,TQ,SND)[i%4],turn(-np.degrees(a)));o.append(C.shiny(C.of(m,C.FOOD),251))
    def dallah(c,k_,yaw):
        BRS=0xD8A23A;d=lambda q:tuple(np.clip(hexc(BRS)*q,0,1));m=[C.lathe((0,0,0),[(.09,0),(.128,.03),(.138,.08),(.115,.14),(.070,.20),(.066,.22),(.085,.29),(.092,.312),(.084,.322),(.040,.37),(.014,.40),(.020,.42),(.004,.44)],[d(.75),d(.85),d(1),d(1.05),d(.95),d(1.15),d(1),d(1.2),d(.85),d(1),d(1.1),d(1.25),d(1.2)],20)]
        P=C.arc([V(.10,.13,0),V(.18,.17,0),V(.20,.27,0),V(.27,.33,0)],10);m.append(C.pipe(P,np.linspace(.030,.012,len(P)),BRS,8));P=C.arc([V(-.08,.28,0),V(-.19,.29,0),V(-.20,.17,0),V(-.115,.08,0)],12);m.append(C.pipe(P,[.013]*len(P),0x4A3226,7,C.LOG,False));return C.put(m,k_,yaw,c)
    o+=dallah((.60,.355,.56),.92,-140)
    for x,z in((-.20,.81),(-.02,.835)): o.append(C.lathe((x,.355,z),[(.020,0),(.034,.02),(.042,.055),(.040,.060),(.034,.054),(.020,.030)],[SND,TQ,SND,SAF,0x6A3A22,0x4A2A1A],14,60,True,C.FOOD,False))
    K=((CRM,TQ2,SND,SAF,TQ),(TQ2,CRM,SND,SAF,0xD8703A),(0x7A3A6E,0x3E2448,SND,SAF,TQ),(0xC8842A,0x7E2A2A,SND,TQ2,CRM),(0x8E2A2C,0x2A3E5E,SND,SAF,TQ))
    for i in range(5): o+=k.rug(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-6,6),1.02,.66,C.carpet(*K[i],n=3 if i%2==0 else 5,asp=1.54),SND,seed=40+i,n=17)
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth4');return s.save('hearth4',1.)
def hearth5():
    """кузница: базальтовые шестигранники разной высоты, в углях греются клещи и клинок, в щелях жар"""
    s,rng,k,ms=base(5);sd=1;BS=(0x3E3A46,0x48444F,0x34303C,0x524E5C);n=13;o=[]
    for i in range(n):
        a=i*2*np.pi/n+.1;h=rng.uniform(.20,.34)+(.34*max(0,np.sin(a))**2);r=.80;w=rng.uniform(.168,.198);u=rng.uniform(0,1);q=np.repeat(np.arange(6)*np.pi/3+u,3)+np.tile([-.13,0,.13],6);e=np.tile([.985,1.,.985],6);p=V(np.cos(a)*r,0,np.sin(a)*r);R=[np.c_[p[0]+np.cos(q)*w*z*e*(1+.012*np.sin(y*40+i)),np.full(18,y),p[2]+np.sin(q)*w*z*e] for z,y in((1.,-.05),(1.01,h*.33),(.995,h*.66),(1.,h-.02),(.965,h+.004),(.86,h+.018),(.40,h+.022+.012*np.sin(i)))];m=loft(RG,R,0xFFFFFF,B,crease=34);c=hexc(BS[i%4])*rng.uniform(.92,1.08);y=m.v[:,1];cc=c*(1+.35*C.sm(h-.03,h+.01,y))[:,None]*(1+.05*C.wob(m.v,20,i))[:,None];o.append(C.of(C.paint(m,C.soot_(m,cc,.6)),C.STONE))
        if i%2: b=a+np.pi/n;o.append(C.of(lit(slat((np.cos(b)*.78,.10,np.sin(b)*.78),(.10,.09,.018),0xFF6A1E,turn(-np.degrees(b))),1.),C.PLAIN))
    # клещи держат заготовку, рядом греется клинок
    for a in((V(.98,.52,-.30),V(.70,.42,-.20),V(.40,.30,-.12),V(.22,.24,-.06)),(V(.98,.46,-.38),V(.70,.39,-.24),V(.42,.29,-.10),V(.24,.19,-.10))): P=C.arc(a,9);o.append(C.pipe(P,np.linspace(.017,.013,len(P)),0x767A86,7))
    o.append(C.of(lit(slat((.12,.20,-.07),(.13,.035,.05),0xFFB040,turn(18)),1.),C.PLAIN))
    b=V(-.94,.50,-.42);d=unit(V(.86,-.30,.36));o+=[C.pipe([b,b+d*.10,b+d*.20],[.026,.030,.026],0x5A3424,9,C.LOG,False),C.pipe([b+d*.20-V(.05,0,-.12),b+d*.20+V(.05,0,-.12)],[.018,.018],0xC8963A,8),C.stone(rng,b-d*.02,(.032,.032,.032),0xC8963A,None,0,1,0,1.,C.IRON)];o.append(C.shiny(C.of(blade(RG,b+d*.21,d,V(0,1,0),.36,.040,.012,0x8E96A4,0xB8C0CC,B,tip=.3),C.IRON)));o.append(C.of(lit(rod(RG,[b+d*.44,b+d*.56,b+d*.62],[.013,.013,.003],0xFF8A30,B,6),1.),C.PLAIN))
    o+=k.rug(rng,at(0,sd),face_(*at(0,sd))-5,.94,.62,C.scaly(0x8A3428,0xB45236,0x3E1A1A),None,.076,.05,seed=50,pitch=.004,rough=.03,worn=.2)
    o+=k.rug(rng,at(1,sd),3,.94,.62,C.bands((1.6,0x3E3844),(.5,0xC8803A),(1.4,0x8A3A2C),(1.6,0x3E3844,'zig',0xE09A4A),(1.4,0x8A3A2C),(1.6,0x3E3844,'zig',0xE09A4A),(1.4,0x8A3A2C),(.5,0xC8803A),(1.6,0x3E3844)),0xC8803A,seed=51)
    o+=k.pelt(rng,at(2,sd),face_(*at(2,sd)),.96,(0x4E444C,0x2E2830,0x86787E),52);o+=k.rug(rng,at(3,sd),face_(*at(3,sd))+7,.92,.60,C.bands((1.6,0x6E3A2A),(.4,0xB08A54),(2,0x54281E,'dia',0xC8803A,4),(.4,0xB08A54),(1.6,0x8E5236),(.4,0xB08A54),(2,0x54281E,'dia',0xC8803A,4),(.4,0xB08A54),(1.6,0x6E3A2A)),0xB08A54,seed=53);o+=k.pelt(rng,at(4,sd),face_(*at(4,sd)),.94,(0x7A342A,0x4A1E1C,0xBE6A4A),54)
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth5');return s.save('hearth5',1.)
def hearth6():
    """погост: тёсаное кольцо с замком на лицевой стороне, свечи на камнях, котелок на кованом крюке, шерстяные пледы"""
    s,rng,k,ms=base(6);sd=-1;ST_=(0x7E7E8C,0x6E6E7E,0x8C8890,0x626274);n=12;o=[]
    for i in range(n):
        a=(i+.5)*2*np.pi/n;o.append(ashlar(rng,(np.cos(a)*.80,.13,np.sin(a)*.80),(.135,.155,.202),ST_[i%4],turn(-np.degrees(a),0,rng.uniform(-3,3))))
        if np.sin(a)>-.3 or i%2: o.append(ashlar(rng,(np.cos(a+.26)*.80,.350,np.sin(a+.26)*.80),(.12,.076,.194),ST_[(i+2)%4],turn(-np.degrees(a+.26),0,rng.uniform(-3,3))))
    for j,(a,h) in enumerate(((.62,.15),(.78,.10),(2.36,.13),(2.55,.18),(2.72,.09),(3.9,.10),(5.6,.12))): r=.80+.03*(j%2);y=.425 if np.sin(a)>-.1 else .285;o+=[C.of(m,C.PLAIN) for m in flatl([wax(V(np.cos(a)*r,y,np.sin(a)*r),h,(0xF4E8CE,0xE8D8B4)[j%2],1.15)])]
    I=0x4A4856;P=C.arc([V(0,-.02,.93),V(0,.70,.93),V(0,1.30,.93),V(0,1.52,.84),V(0,1.58,.60),V(0,1.54,.30),V(0,1.44,.08),V(0,1.36,.0),V(0,1.40,-.07)],30);o.append(C.pipe(P,np.linspace(.031,.013,len(P)),I,9));P=C.arc([V(0,1.02,.92),V(0,1.12,.74),V(0,1.30,.60),V(0,1.54,.54)],12);o.append(C.pipe(P,[.014]*len(P),I,7))
    for y in(.62,.70): o.append(C.pipe([V(0,y,.93),V(0,y+.03,.93)],[.042,.042],I,9))
    o+=C.links((0,1.35,0),(0,1.13,0),5,.014,I)+C.put(C.pot((0,0,0),1.0,0x3A3A46,0x9AA84A),1,0,(0,.47,0))
    W=((0x5A3E6E,0x7A5A90,0xD8C8A0,0x9A4A5A),(0x3E5A4A,0x587A62,0xD8C8A0,0x9A7A3A),(0x6E3444,0x8E4A5A,0xC8B08A,0x3E4A6E),(0x46506E,0x626E90,0xD0CCDC,0x8E4A5A))
    for i in range(4): o+=k.rug(rng,at(i,sd),face_(*at(i,sd))+rng.uniform(-7,7),.94,.62,C.plaid(*W[i]),W[i][2],curl=.05*(i%2),seed=60+i)
    o+=k.pelt(rng,at(4,sd),face_(*at(4,sd)),.94,(0x8A8494,0x564F60,0xC6C0CE),64)
    ms+=k.add(o);s.mesh(ms,.42,dist=.4);k.save('hearth6',[(np.array(tufts(s,rng,14,.98,1.12,(0x7E7A9A,0x6E8A5A,0x8E86A8))),C.LEAF)]);return s.save('hearth6',1.5)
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
