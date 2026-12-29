"""Значки главного экрана, свойств и наборов силы: вылеплены формулами и сняты в печи kiln.py, как снаряжение (armory.py) и кристаллы (wares.py).
trinkets.py [ПАПКА] [имя ...] — без имён все; по умолчанию кладёт в значки игры."""
import numpy as np
import armory as A
ARM=dict(A.ITEMS)
from armory import *
A.ITEMS.clear();item=A.item
from wares import TEAL,WOOD,brill,heap,mound,velvet
A.ITEMS.clear()
def candy(a,b,c,e=.35): return Mat(rgb(b),shine=1.,ice=(rgb(a),rgb(b),rgb(c)),edge=e,haze=.12)
RED=candy(0x9A0C2A,0xF4344E,0xFF9AA0);GREEN=candy(0x1C7A20,0x4CCB3A,0xC6FF9A);BLUE=candy(0x123E9E,0x2F86F2,0xA8DCFF);ORANGE=candy(0xA83A08,0xFF8A24,0xFFD890);VIOLET=candy(0x4A1A9E,0x9A52F0,0xE4C2FF)
CREAM=Mat(cloudy(0xF6E6C2,0xE0C898,3),shine=.3);PAPER=Mat(cloudy(0xFBEFCF,0xE6CF9C,4),shine=.08);PLUM=VOID;ROCK=Mat(cloudy(0xB4B8C8,0x7C8096,4),shine=.12,rise=stony(1.),edge=1.)
def mk(p,c,s,lean=0.): q=turn((p[0]-c[0],p[1]-c[1],p[2]-c[2]),lean,2);return (q[0]/s,q[1]/s,q[2]/s)
def scale(parts,s): return [(d*s,m) for d,m in parts]
def put(m,name,tag=''):
    """вещь из armory.py внутри другой: её материалы получают приставку"""
    k={};f=ARM[name][0](k);m.update({tag+n:v for n,v in k.items()});return lambda p,c,s,lean=0.:[(d*s,tag+n) for d,n in f(mk(p,c,s,lean))]
_S={}
def once(k,f):
    if k not in _S: _S[k]=f()
    return _S[k]
def heart_(p,c=(0,0,0),s=1.,lean=0.):
    H=once('heart',lambda:Shape([(.98*np.sin(t)**3,(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))/16.5+.08) for t in np.linspace(0,2*np.pi,90,endpoint=False)],soft=16));x,y,z=mk(p,c,s,lean);return puff(H(x,y),z,.42,.62)*s
def plus(p,c,s,r=.3): x,y,z=mk(p,c,s);return low(box((x,y,z),(0,0,0),(1.,r,.30),.14),box((x,y,z),(0,0,0),(r,1.,.30),.14))*s
def star_(n,a,b,t0=np.pi/2): return [(r*np.cos(t0+k*np.pi/n),r*np.sin(t0+k*np.pi/n)) for k in range(2*n) for r in((a if k%2==0 else b),)]
# ---------------------------------------------------------------- свойства
@item(yaw=-14,pitch=6)
def heart(m): m.update(h=RED);return lambda p:[(heart_(p),'h')]
@item(yaw=-14,pitch=6)
def regen(m): m.update(h=RED,g=GREEN);return lambda p:[(heart_(p,(-.10,.10,0),.92),'h'),(plus(p,(.62,-.52,.40),.36,.36),'g')]
@item(yaw=-16,pitch=8)
def star(m): S=Shape(star_(5,1.,.52));m.update(g=Mat(0xFFC83E,metal=True,rise=hammered(.25),rough=.35,edge=.8,glow=rgb(0xFF9A10)*.10));return lambda p:[(blade(S(p[0],p[1]+.05),p[2],.40,.70)-.02,'g')]
@item(yaw=-12,pitch=6)
def crit(m):
    P=[((1. if k%4==0 else .66 if k%2==0 else .34)*np.sin(k*np.pi/8),(1. if k%4==0 else .66 if k%2==0 else .34)*np.cos(k*np.pi/8)) for k in range(16)];S=Shape(P);m.update(a=candy(0xC84204,0xFF8C1E,0xFFDC80,.7),b=candy(0xFFA030,0xFFDC78,0xFFFFF0))
    return lambda p:[(blade(S(p[0],p[1]),p[2],.36,1.2)-.012,'a'),(egg(p,(0,0,.20),(.17,.17,.16)),'b')]
@item(yaw=-24,roll=-45)
def melee(m): f=put(m,'sword');return lambda p:[(d*.8,n) for d,n in f((p[0]/1.35,p[1]*1.06,p[2]/1.2),(0,0,0),1.)]
def staff(m,orb=0xA45CF2,tag=''):
    c=rgb(orb);m.update({tag+'wood':Mat(grain(0x9A6236,0x5A341A,1,9.),shine=.25,rise=woody(1,9.)),tag+'gold':GOLD,tag+'orb':Mat(c,shine=1.,ice=(c*.35,c,mix(c,np.ones(3,F),.6)),edge=.3,glow=c*.10)})
    def s(p):
        q=pair(p);cr=horn(q,[(.0,.28,0),(.36,.42,0),(.50,.78,0),(.30,1.16,0)],[.09,.12,.10,.004],9);return [(low(rod(p,(0,-1.22,0),(0,.30,0),.085,.075)),tag+'wood'),(low(cr,ring(p,(0,.20,0),.085,.04,1),ring(p,(0,-.30,0),.08,.032,1),ball(p,(0,-1.26,0),.12)),tag+'gold'),(ball(p,(0,.78,0),.31),tag+'orb')]
    return s
@item(yaw=-18,roll=-42)
def magic(m): return staff(m)
def arrow_(p,m=None,L=1.):
    q=(p[0],p[1],p[2]);r=np.sqrt(p[0]**2+p[2]**2);hd=crystal((p[0],p[1],p[2]),(0,.72,0),(0,1.24,0),.17,4,.92,0,.0);k,_=around((p[0],p[2],p[1]),3,.5);y=k[2];fl=np.maximum(np.maximum(abs(k[1])-.018,abs(k[0]-.11)-.13),np.maximum(-.62-y-.0-(k[0]*.9),y+.62-.30*0-.0-(k[0]*-.9)-.18)-.12)*.7
    return [(rod(p,(0,-1.0,0),(0,.76,0),.045),'shaft'),(hd,'steel'),(fl,'red'),(ring(p,(0,.70,0),.06,.03,1),'gold')]
def archery(m): m.update(shaft=WOOD(0xC48A50,0x8A5428,1),steel=STEEL,red=Mat(0xE0323A,shine=.25),gold=GOLD,bow=Mat(grain(0xA8662E,0x5E3216,0,8.),shine=.4,rise=woody(0,8.)),grip=wrap(0x7E3A1E,0x3A160C,14,1,.02,0),cord=Mat(0xF2E8D0,shine=.2))
def bow_(p):
    q=pair(p);return [(horn(q,[(0,.52,0),(.42,.46,0),(.82,.10,0),(1.02,-.30,0),(1.14,-.30,0)],[.085,.085,.065,.05,.03],14),'bow'),(rod(p,(-.20,.52,0),(.20,.52,0),.10),'grip'),(rod(q,(1.00,-.28,0),(0,-.62,0),.017),'cord'),(low(ring(p,(-.22,.52,0),.10,.028,0),ring(p,(.22,.52,0),.10,.028,0)),'gold')]
@item(yaw=-16,roll=-45)
def ranged(m): archery(m);return lambda p:bow_(p)+arrow_((p[0],p[1]-.0,p[2]-.12))
def crest(col,dark,emblem):
    def f(m):
        B=Shape(smooth([(-.74,.70),(-.36,.80),(0,.98),(.36,.80),(.74,.70),(.76,.16),(.58,-.40),(.30,-.76),(0,-1.02),(-.30,-.76),(-.58,-.40),(-.76,.16)],4));m.update(steel=Mat(0xD8E2F2,metal=True,rise=hammered(.6),rough=.2),field=candy(dark,col,0xFFFFFF,.2),gold=GOLD);g=emblem(m)
        def s(p):
            x,y,z=p;d=B(x,y);dome=.16*(1-(x/.8)**2);rim=np.maximum(plate(d,z-.03,.15,.06),-(d+.15));q=pair(p);return [(np.maximum(abs(z-dome)-.06,d+.08)*.85,'field'),(rim,'steel'),(low(*[egg(q,(a,b,.17),(.06,.06,.045)) for a,b in((.62,.60),(0,.86),(0,-.90))]),'gold')]+g(p)
        return s
    return f
def em_sword(m): f=put(m,'sword','s_');return lambda p:f((p[0]/1.25,p[1],p[2]-.27),(0,-.02,0),.50,-.62)
def em_staff(m): f=staff(m,0xFF8AD8,'s_');return lambda p:scale(f(mk((p[0],p[1],p[2]-.27),(-.02,-.02,0),.50,-.62)),.50)
def em_arrow(m): archery(m);return lambda p:scale(arrow_(mk((p[0],p[1],p[2]-.27),(0,-.02,0),.56,-.62)),.56)
def em_soul(m): return souls(m,[((0,-.04,.20),.52,0)])
A.ITEMS.update(armor=(crest(0x3A80EE,0x143A9A,em_sword),FRONT),ward=(crest(0x9A54EC,0x451A92,em_staff),FRONT),cover=(crest(0x58C042,0x1E6A1E,em_arrow),FRONT),veil=(crest(0x34C6C0,0x0C6676,em_soul),FRONT))
# ---------------------------------------------------------------- огонь и души
def tongue(p):
    """общая форма пламени: тело каплей и два язычка по бокам"""
    b=wisp(p,[-1.0,-.86,-.44,.0,.36,.70,.96,1.14],[0,0,0,-.06,-.12,-.05,.08,.20],[.0,.40,.68,.56,.36,.20,.09,.0],.92);b=blend(b,wisp(p,[-.70,-.40,-.05,.28,.56],[.34,.44,.60,.62,.54],[.10,.26,.20,.10,.0]),.12);return blend(b,wisp(p,[-.70,-.44,-.12,.12,.34],[-.34,-.46,-.60,-.64,-.60],[.10,.24,.17,.09,.0]),.12)
def glowing(deep,mid,core,k,at=None):
    """свет изнутри: от края к середине"""
    A_,B_,C_=rgb(deep),rgb(mid),rgb(core)
    def t(p):
        if at: p=mk(p,*at)
        return np.sqrt((p[0]*1.15)**2+((p[1]+.42)*(.66+.34*(p[1]<-.42)))**2)
    return Mat(lambda p:mix(B_,A_,sm(.30,.80,t(p))[:,None]),shine=.6,edge=.15,glow=lambda p:mix(A_*k,C_*.80,sm(.74,.10,t(p))[:,None]))
def soul_(m,tag='',at=None):
    m.update({tag+'soul':glowing(0x0E62E8,0x38B4FF,0xE4FFFF,.22,at),tag+'eye':Mat(0x0C1434,shine=1.),tag+'dot':Mat(0xFFFFFF,shine=.2,glow=rgb(0xFFFFFF)*.5)})
    def s(p): q=pair(p);return [(tongue(p),tag+'soul'),(egg(q,(.24,-.36,.585),(.105,.17,.08)),tag+'eye'),(low(*[ball(p,(a,-.28,.655),.040) for a in(-.275,.205)]),tag+'dot')]
    return s
def souls(m,L):
    """несколько огоньков: место, размер, наклон; у каждого своё свечение"""
    F_=[(soul_(m,f'o{i}_',a),a) for i,a in enumerate(L)];return lambda p:[t for f,a in F_ for t in scale(f(mk(p,*a)),a[1])]
@item(yaw=-8,pitch=2)
def soul(m): return soul_(m)
def flame(m,tag='',at=None): m[tag+'fire']=glowing(0xE83A06,0xFF9020,0xFFF2A8,.35,at);return lambda p:[(tongue(p),tag+'fire')]
@item(yaw=-8,pitch=2)
def fire(m): return flame(m)
# ---------------------------------------------------------------- главный экран
@item(yaw=-24,pitch=12)
def shop(m):
    def st(p): return np.where((np.floor(p[0]*3.3+.5)%2==0)[:,None],rgb(0xF23A36),rgb(0xFFF2DE))
    m.update(awn=Mat(st,shine=.3),wall=Mat(cloudy(0xFFF0CC,0xF2D8A4,3),shine=.1,rise=stony(.25),glow=rgb(0xFFE0A0)*.10),wood=WOOD(0xC4824A,0x8A4E24,1),beam=WOOD(0xB87440,0x7C441E,0),win=Mat(0xFFD870,shine=.8,glow=rgb(0xFFB030)*.40),gold=GOLD,void=VOID,roof=WOOD(0xD08A4C,0x94582A,0))
    def s(p):
        x,y,z=p;q=pair(p);body=box(p,(0,-.36,-.08),(.80,.56,.52),.03);t=(z-.10)/.72;surf=.62-.36*np.clip(t,0,1)**1.3;aw=np.maximum(np.maximum(abs(y-surf)-.045,abs(x)-.98),np.maximum(-z+.02,z-.82))*.8
        u=(x*3.3+.5)%1-.5;sc=np.maximum(np.maximum((np.sqrt((u/3.3)**2+(np.minimum(y-.24,0))**2)-.13),abs(z-.81)-.035),y-.28)*.8;sc=np.maximum(sc,abs(x)-.98);rf=box(p,(0,.66,-.12),(.92,.10,.62),.05);sg=box(p,(0,.88,.10),(.42,.17,.07),.05)
        door=box(p,(.36,-.52,.46),(.25,.38,.05),.03);fr=low(box(p,(.36,-.12,.47),(.31,.05,.07),.02),box(p,(.07,-.50,.47),(.045,.42,.07),.02),box(p,(.65,-.50,.47),(.045,.42,.07),.02));w=box(p,(-.36,-.34,.45),(.27,.21,.03),.02);wf=low(np.maximum(box(p,(-.36,-.34,.47),(.31,.25,.05),.02),-box(p,(-.36,-.34,.47),(.26,.20,.2),.01)),box(p,(-.36,-.34,.48),(.02,.22,.03),.01),box(p,(-.36,-.62,.52),(.38,.05,.11),.02))
        return [(body,'wall'),(low(aw,sc),'awn'),(low(rf),'roof'),(low(fr,wf,box(p,(0,-.92,.0),(.90,.07,.66),.03),*[box(q,(.80,-.36,a),(.06,.56,.06),.02) for a in(.42,-.56)]),'beam'),(door,'wood'),(w,'win'),(sg,'beam'),(low(ball(p,(.52,-.52,.54),.04),brill(p,(0,.90,.19),.13,.2)),'gold')]
    return s
@item(yaw=-20,pitch=9)
def today(m):
    S=Shape(star_(9,.50,.33));m.update(page=Mat(cloudy(0xFFFAEA,0xFFEECC,3),shine=.12,glow=rgb(0xFFE8C0)*.10),red=Mat(0xE83A34,shine=.55),steel=STEEL,sun=candy(0xE05006,0xFF9222,0xFFE088,.5),line=Mat(0xD8BE90,shine=.1),back=Mat(0x8E2020,shine=.4))
    def s(p):
        x,y,z=p;q=pair(p);u=(x,y+.26,z);return [(box(p,(0,-.12,0),(.84,.80,.17),.08),'page'),(np.maximum(box(p,(0,-.10,0),(.88,.84,.205),.09),.34-y),'red'),(np.maximum(box(p,(0,-.12,-.09),(.89,.86,.12),.09),-9),'back'),(low(rod(q,(.44,.62,.0),(.44,.98,.0),.075),egg(q,(.44,.98,0),(.085,.085,.085))),'steel'),(egg(q,(.44,.60,.20),(.13,.10,.03)),'back'),(low(blade(S(u[0],u[1]),z-.17,.09,.6),egg(u,(0,0,.19),(.25,.25,.10))),'sun')]
    return s
@item(yaw=-14,pitch=8)
def tree(m):
    B=[(0,.42,0,.50),(-.52,.22,.02,.36),(.52,.20,-.02,.38),(-.30,.62,-.10,.36),(.34,.62,-.08,.34),(.02,.10,.32,.32),(-.02,.82,-.05,.26)];m.update(leaf=Mat(cloudy(0x46EACA,0x1AA0A0,4),shine=.25,rise=lambda p:.05*np.sqrt(noise(p[0]*9,p[1]*9,p[2]*9)),edge=.4,glow=lambda p:rgb(0x30E0D0)*(.10*sm(.5,.9,noise(p[0]*7,p[1]*7,p[2]*7)))[:,None]),bark=Mat(cloudy(0xC48AF6,0x8446CC,5),shine=.3,rise=lambda p:.05*fbm(p[0]*10,p[1]*2.5,p[2]*10,3)),bud=Mat(0xFFD8FA,shine=.6,glow=rgb(0xFF90E8)*.35))
    D=[(-.62,.40,.30),(.10,.55,.47),(.60,.42,.32),(-.24,.10,.60),(.34,.04,.54),(-.32,.88,.22),(.30,.88,.20),(-.10,.34,.50),(.76,.06,.22),(-.80,.12,.18)]
    def s(p):
        x,y,z=p;q=pair(p);c=B[0];d=ball(p,c[:3],c[3])
        for a in B[1:]: d=blend(d,ball(p,a[:3],a[3]),.07)
        tr=blend(rod(p,(0,-.80,0),(0,.1,0),.21,.15),low(horn(q,[(.06,-.62,.06),(.26,-.84,.12),(.52,-.92,.16)],[.16,.11,.02],6),horn(p,[(0,-.62,.10),(-.06,-.86,.30),(-.02,-.94,.48)],[.15,.10,.02],6)),.08);br=horn(q,[(.05,-.35,.05),(.26,-.14,.10),(.44,.06,.08)],[.11,.09,.07],5);return [(d+.05*(fbm(x*7,y*7,z*7,2)-.5),'leaf'),(blend(tr,br,.05),'bark'),(low(*[ball(p,a,.070) for a in D]),'bud')]
    return s
@item(yaw=-20,pitch=16)
def tower(m):
    def brick(p): a=np.arctan2(p[0],p[2])*10/np.pi/1.0;v=p[1]*6.2;r=np.floor(v);u=a+.5*(r%2);e=np.minimum(np.minimum(u%1,1-u%1)*.32,np.minimum(v%1,1-v%1)*.16);return .035*sm(0,.028,e)+.03*fbm(p[0]*7,p[1]*7,p[2]*7,3)
    def tone(p): a=np.arctan2(p[0],p[2])*10/np.pi;v=p[1]*6.2;r=np.floor(v);u=np.floor(a+.5*(r%2));return mix(rgb(0x8086A0),rgb(0xB8BED0),noise(u*3.7,r*5.1,u*0)[:,None])
    m.update(rock=Mat(tone,shine=.12,rise=brick,edge=.8),door=Mat(0xFFC850,shine=.4,glow=rgb(0xFF9A20)*.55),frame=Mat(cloudy(0x747A94,0x565A74,4),shine=.12,rise=stony(.7)),band=BRONZE);fl=flame(m,'',((0,.74,0),.42))
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+z*z);b=np.maximum(np.maximum(r-(.60+.10*sm(-.5,-1.,y)),abs(y+.34)-.62),-9);top=np.maximum(np.maximum(r-.74,abs(y-.32)-.12),-(np.maximum(r-.54,.30-y)));q,k=around((x,z,y),8,.35);cr=np.maximum(box((q[0],q[1],q[2]),(.64,0,.50),(.105,.165,.13),.03),-9);dx=np.maximum(np.sqrt(np.maximum(y+.52,0)**2+x*x)-.20,-.94-y);dr=np.maximum(np.maximum(dx,abs(z-.56)-.12),-9);fr=np.maximum(np.maximum(dx-.08,-(dx-.0)),abs(z-.58)-.10)
        return [(low(np.maximum(b,-np.maximum(dx,.45-z)),top,cr),'rock'),(np.maximum(dx,abs(z-.50)-.04),'door'),(fr,'frame'),(low(ring(p,(0,.19,0),.69,.05,1),ring(p,(0,-.95,0),.72,.05,1)),'band')]+scale(fl(mk(p,(0,.74,0),.42)),.42)
    return s
def pawn(p,c,s): x,y,z=mk(p,c,s);b=np.maximum(blend(egg((x,y,z),(0,-.62,0),(.60,.60,.46)),egg((x,y,z),(0,-.20,0),(.26,.22,.24)),.12),-.72-y);return low(b,ball((x,y,z),(0,.24,.0),.36))*s
@item(yaw=-10,pitch=8)
def squad(m): m.update(o=ORANGE,g=GREEN,b=BLUE);return lambda p:[(pawn(p,(0,0,.45),1.08),'o'),(pawn(p,(-.72,.18,-.20),.84),'b'),(pawn(p,(.72,.18,-.20),.84),'g')]
@item(yaw=-26,pitch=8)
def tent(m):
    m.update(cloth=Mat(lambda p:np.where((np.floor(np.arctan2(p[0],p[2]+1e-5)*8/np.pi+.5)%2==0)[:,None],rgb(0x4CB83A),rgb(0x8ADC5C)),shine=.2,rise=lambda p:.02*fbm(p[0]*8,p[1]*8,p[2]*8,2)),wood=WOOD(0x9A6236,0x5A341A,1),glow=Mat(0xFFC050,shine=.1,glow=rgb(0xFF9A28)*.6),rope=Mat(0xE8CC90,shine=.2),floor=Mat(0x6E4A2A,shine=.1))
    def s(p):
        x,y,z=p;r=.92*(.72-y)/1.62;q,k=around((x,z,y),8,np.pi/8);c=np.maximum((q[0]-r)*.87,-.88-y);c=np.maximum(c,y-.70);op=np.maximum(abs(x)-.42*(.18-y)/1.06,np.maximum(y-.18,-z));shell=np.maximum(c,-((q[0]-r)*.87+.07));shell=np.maximum(shell,-np.maximum(op,.10-z));fl=np.maximum(abs(abs(x)-.44*(.20-y)/1.06-.03)-.055,np.maximum(y-.22,-.88-y));fl=np.maximum(np.maximum(fl,abs((q[0]-r)*.87)-.05),.1-z)*.8
        return [(low(shell),'cloth'),(fl,'rope'),(np.maximum(c+.10,-9)+.03,'glow'),(low(*[rod(p,(.30*np.cos(a),.36,.30*np.sin(a)),(-.20*np.cos(a),1.02,-.20*np.sin(a)),.045) for a in(.6,2.7,4.8)]),'wood'),(ring(p,(0,.70,0),.10,.055,1),'rope'),(np.maximum(np.sqrt(x*x+z*z)-.98,abs(y+.92)-.05),'floor')]
    return s
@item(yaw=-20,pitch=12)
def board(m):
    m.update(wood=WOOD(0xB47A44,0x6E401F,0),post=WOOD(0x8A5630,0x502C14,1),roof=Mat(lambda p:mix(rgb(0xB02A2A),rgb(0xF0503C),noise(np.floor(p[0]*5+.5*(np.floor(p[2]*6)%2))*3.1,np.floor(p[2]*6)*2.3,p[0]*0)[:,None]),shine=.25,rise=lambda p:.04*(1-(p[2]*6)%1)+.02*sm(0,.06,np.minimum((p[0]*5+.5*(np.floor(p[2]*6)%2))%1,1-(p[0]*5+.5*(np.floor(p[2]*6)%2))%1))),paper=PAPER,ink=Mat(0xA08458,shine=.05),red=Mat(0xE0323A,shine=.8),gold=GOLD)
    def s(p):
        x,y,z=p;q=pair(p);bd=np.maximum(box(p,(0,-.10,0),(.82,.46,.07),.03),-9);n=low(*[rod(p,(-.8,h,.075),(.8,h,.075),.008) for h in(-.26,.06)]);rf=np.maximum(np.maximum(abs(y-.72+.62*abs(z))-.06,abs(x)-1.04),abs(z)-.52)*.8;pp=low(*[box(turn(p,a,2,(c,-.08,0)),(c,h,.095),(.20,.27,.014),.01) for c,h,a in((-.52,-.06,.07),(0,-.12,-.04),(.52,-.05,.05))]);ln=low(*[box(turn(p,a,2,(c,-.08,0)),(c,h-k*.10+.03,.112),(.13,.017,.006),.004) for c,h,a in((-.52,-.06,.07),(0,-.12,-.04),(.52,-.05,.05)) for k in(0,1,2)])
        return [(np.maximum(bd,-n),'wood'),(low(rod(q,(.86,-1.0,0),(.86,.56,0),.10),box(p,(0,.42,0),(.96,.06,.10),.03),box(q,(.86,-.98,0),(.17,.07,.17),.03)),'post'),(rf,'roof'),(pp,'paper'),(ln,'ink'),(low(*[ball(p,(c,h,.13),.045) for c,h in((-.52,.16),(0,.10),(.52,.17))]),'red'),(rod(p,(-1.06,.76,0),(1.06,.76,0),.06),'gold')]
    return s
@item(yaw=-22,pitch=8,roll=-40)
def lens(m):
    m.update(gold=GOLD,wood=WOOD(0x9A5A2C,0x54290F,1),glass=Mat(lambda p:mix(mix(rgb(0x1E86D8),rgb(0x8CE0FF),sm(-.4,.6,p[1]-.35+p[0]*.5)[:,None]),rgb(0xFFFFFF),(sm(.05,.03,abs(p[1]-.62+p[0]*.7))*.7)[:,None]),shine=1.,glow=rgb(0x3098E0)*.18))
    return lambda p:[(low(ring(p,(0,.36,0),.62,.10),ring(p,(0,.36,.09),.52,.03),rod(p,(0,-.28,0),(0,-.46,0),.10,.12),ball(p,(0,-1.18,0),.12)),'gold'),(egg(p,(0,.36,0),(.56,.56,.12)),'glass'),(rod(p,(0,-.46,0),(0,-1.10,0),.105,.125),'wood')]
@item(yaw=-22,pitch=10)
def gear(m):
    m.update(steel=Mat(0xB4C2DA,metal=True,rise=hammered(.35),rough=.26),dark=DARK,gold=GOLD)
    def s(p):
        q,_=around(p,8,np.pi/8);b=blend(tube(p,(0,0,0),.70,.18,2,.05),box(q,(.80,0,0),(.19-.0*q[0],.17,.16),.05),.05);return [(np.maximum(b,-(np.sqrt(p[0]**2+p[1]**2)-.30)),'steel'),(np.maximum(ring(p,(0,0,.17),.50,.045),-9),'dark'),(ring(p,(0,0,.04),.32,.085,2,1.6),'gold')]
    return s
@item(yaw=-22,pitch=14)
def chop(m):
    f=lambda p:.5+.5*np.sin(np.sqrt(p[0]**2+p[2]**2)*46+3*noise(p[0]*4,p[1]*4,p[2]*4));m.update(bark=Mat(cloudy(0x8A5630,0x4E2C16,6),shine=.12,rise=lambda p:.09*fbm(np.arctan2(p[0],p[2])*5,p[1]*2,p[1]*0,3)),cut=Mat(lambda p:mix(rgb(0xF0C482),rgb(0xC08A4A),f(p)[:,None]),shine=.15),steel=STEEL,wood=WOOD(0xB47A44,0x6E401F,1),gold=GOLD,moss=MOSS)
    B=Shape(smooth([(-.10,.22),(.14,.22),(.44,.42),(.60,.10),(.56,-.26),(.36,-.46),(.16,-.18),(-.10,-.18)],6))
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+z*z);t=np.arctan2(z,x);w=.04*np.sin(t*5)+.03*np.sin(t*3+1);st=np.maximum(r-.74-w-.16*sm(-.5,-.95,y),abs(y+.66)-.28);u=turn(p,.72,2,(-.12,-.30,.12));v=(-(u[1]+.12),u[0]+.10,u[2]-.12)
        a=mk(p,(-.10,-.36,.10),1.,-.70);h=rod(a,(0,-.02,0),(0,1.42,0),.075,.085);ax=(a[0],a[1]-.10,a[2]);bl=blade(B(-ax[0]*1.05,ax[1]*1.05),ax[2],.10,.40);return [(np.maximum(st,-(np.maximum(r-.64-w,.02-9))),'bark'),(np.maximum(r-.66-w,abs(y+.42)-.06),'cut'),(bl,'steel'),(h,'wood'),(low(ring(a,(0,1.40,0),.08,.035,1),ring(a,(0,.36,0),.085,.03,1)),'gold'),(low(egg(p,(-.62,-.80,.40),(.20,.13,.18)),egg(p,(.70,-.86,.26),(.16,.10,.16))),'moss')]
    return s
def skull_(p,c=(0,0,0),s=1.):
    q=mk(p,c,s);h=pair(q);b=blend(egg(q,(0,.20,-.05),(.80,.70,.74)),box(q,(0,-.50,.16),(.40,.30,.36),.12),.18);b=blend(b,egg(h,(.52,-.10,.34),(.20,.18,.24)),.08);b=cut(b,low(egg(h,(.33,.02,.66),(.235,.25,.30)),egg(h,(.075,-.30,.72),(.065,.13,.20))));t=low(*[box(h,(a,-.78,.40),(.075,.13,.09),.04) for a in(.09,.27)]);return [(b*s,'bone'),(t*s,'bone'),(egg(h,(.33,.02,.36),(.24,.25,.16))*s,'void')]
@item(yaw=-14,pitch=4)
def skull(m): m.update(bone=BONE,void=VOID);return lambda p:skull_(p)
def cloth(p,w,h,top,cut_=.24,amp=.06): x,y,z=p;v=amp*np.sin(x*5+y*2.2)*sm(top,top-h,y);bot=top-h+cut_*(1-abs(((x/w+1)*1.)%1-.5)*2);return np.maximum(np.maximum(abs(z-v)-.035,abs(x)-w),np.maximum(y-top,bot-y))*.8
@item(yaw=-20,pitch=5)
def den(m):
    m.update(red=Mat(cloudy(0xE23A34,0xA01A22,3),shine=.15,rise=lambda p:.012*np.sin(p[0]*60)*np.sin(p[1]*60)),bone=BONE,void=VOID,wood=WOOD(0x8A5630,0x502C14,1),gold=GOLD)
    return lambda p:[(cloth(p,.66,1.42,.60,.26),'red'),(low(rod(p,(0,-1.16,-.12),(0,.98,-.12),.075),rod(p,(-.78,.64,-.02),(.78,.64,-.02),.07)),'wood'),(low(ball(p,(-.82,.64,-.02),.12),ball(p,(.82,.64,-.02),.12),thorn(p,(0,.94,-.12),(0,1.24,-.12),.12)),'gold')]+skull_(p,(0,-.02,.10),.42)
def banner(col,em):
    def f(m):
        m.update(c=Mat(cloudy(col[0],col[1],3),shine=.15,rise=lambda p:.012*np.sin(p[0]*60)*np.sin(p[1]*60)),wood=WOOD(0x8A5630,0x502C14,1),gold=GOLD,w=Mat(0xFFF4DC,shine=.4));S=Shape(star_(5,.40,.20));return lambda p:[(cloth(p,.64,1.40,.60,.26),'c'),(low(rod(p,(0,-1.16,-.12),(0,.98,-.12),.075),rod(p,(-.76,.64,-.02),(.76,.64,-.02),.07)),'wood'),(low(ball(p,(-.80,.64,-.02),.12),ball(p,(.80,.64,-.02),.12),thorn(p,(0,.94,-.12),(0,1.24,-.12),.12)),'gold'),(blade(S(p[0],p[1]+.02),p[2]-.07,.13,.6)-.01,'w')]
    return f
A.ITEMS['lead']=(banner((0xFF9432,0xD05A12),0),dict(yaw=-20,pitch=5))
@item(yaw=-16,pitch=6)
def flag(m):
    m.update(c=Mat(cloudy(0x4A9CFF,0x2E78E4,3),shine=.3),steel=STEEL,gold=GOLD,rock=ROCK)
    def s(p): x,y,z=p;v=.13*np.sin((x+.45)*4.6)*sm(-.5,.0,x);c=np.maximum(np.maximum(abs(z-v)-.04,abs(y-.44-.05*np.sin((x+.5)*4))-.40),np.maximum(-.50-x,x-.92+.24*(1-abs(y-.44)/.40)))*.75;return [(c,'c'),(rod(p,(-.52,-.92,0),(-.52,.94,0),.075),'steel'),(low(ball(p,(-.52,1.02,0),.14),ring(p,(-.52,.88,0),.08,.03,1),ring(p,(-.52,.0,0),.08,.03,1)),'gold'),(egg(p,(-.52,-.94,0),(.42,.20,.36)),'rock')]
    return s
@item(yaw=-20,pitch=12)
def cage(m):
    m.update(iron=Mat(0x8E9CB8,metal=True,rise=hammered(1.2),rough=.28),gold=GOLD,base=WOOD(0x8A5630,0x502C14,0),o=ORANGE,void=VOID)
    def s(p):
        x,y,z=p;q,_=around((x,z,y),10,.31);b=rod((q[0],q[2],q[1]),(.68,-.72,0),(.68,.34,0),.052);r=np.sqrt(x*x+z*z);d=np.maximum(egg(p,(0,.36,0),(.80,.50,.80)),.36-y);dm=np.maximum(d,-9);return [(b,'iron'),(dm,'iron'),(low(ring(p,(0,.36,0),.78,.075,1),ring(p,(0,-.76,0),.76,.085,1),ring(p,(0,1.02,0),.14,.045,2),ball(p,(0,.84,0),.09)),'gold'),(tube(p,(0,-.86,0),.80,.09,1,.04),'base'),(pawn(p,(0,-.20,0),.62),'o')]
    return s
@item(yaw=-20,pitch=8)
def lock(m):
    m.update(gold=Mat(0xFFC03C,metal=True,rise=hammered(.25),rough=.3,glow=rgb(0xFF9A10)*.05),steel=STEEL,void=VOID,rim=GOLD)
    def s(p): x,y,z=p;b=box(p,(0,-.40,0),(.74,.54,.32),.13);k=low(tube(p,(0,-.30,.30),.15,.12,2,.02),np.maximum(box(p,(0,-.54,.30),(.075,.22,.12),.02),-9));q=pair(p);sh=np.where(y>.30,ring(p,(0,.30,0),.44,.125),9);return [(cut(b,k),'gold'),(low(sh,rod(q,(.44,-.1,0),(.44,.32,0),.125)),'steel'),(low(np.maximum(box(p,(0,-.40,0),(.76,.56,.335),.13),abs(abs(y+.40)-.40)-.045),ring(p,(0,-.30,.32),.20,.030)),'rim'),(k+.05,'void'),(low(*[egg(q,(.58,h,.32),(.055,.055,.04)) for h in(-.0,-.80)]),'steel')]
    return s
@item(yaw=-18,pitch=6)
def quest(m): m.update(g=candy(0xE07A04,0xFFB826,0xFFF0A0,.5));return lambda p:[(low(rod((p[0],p[1],p[2]),(0,.78,0),(0,-.26,0),.30,.15),ball(p,(0,-.80,0),.235)),'g')]
@item(yaw=-8,pitch=6)
def paw(m): m.update(c=Mat(cloudy(0xFFF0D2,0xE4C89A,3),shine=.45));return lambda p:[(low(blend(egg(p,(0,-.34,0),(.56,.42,.34)),egg(pair(p),(.26,-.52,0),(.30,.28,.30)),.12),egg(turn(pair(p),-.18,2,(.26,.55,0)),(.26,.55,0),(.21,.31,.24)),egg(turn(pair(p),-.42,2,(.72,.18,0)),(.72,.18,0),(.19,.28,.22))),'c')]
@item(yaw=-18,pitch=8)
def clock(m):
    m.update(gold=GOLD,face=Mat(cloudy(0xFFF8E4,0xECDCB8,3),shine=.5),ink=Mat(0x3A2A44,shine=.4),red=Mat(0xE0323A,shine=.7))
    def s(p): q,_=around((p[0],p[1]+.10,p[2]),12,0.);return [(low(ring(p,(0,-.10,0),.74,.14),rod(p,(0,.66,0),(0,.86,0),.10),box(p,(0,.94,0),(.24,.08,.12),.05),rod(p,(.60,.52,0),(.74,.68,0),.09,.11)),'gold'),(tube(p,(0,-.10,-.02),.74,.10,2,.03),'face'),(low(box(q,(.54,0,.085),(.06,.022,.012),.008),rod(p,(0,-.10,.12),(0,.36,.12),.045,.03),rod(p,(0,-.10,.12),(.28,-.26,.12),.05,.035)),'ink'),(egg(p,(0,-.10,.14),(.08,.08,.06)),'red')]
    return s
@item(yaw=-18,pitch=10)
def portal(m):
    def sw(p): r=np.hypot(p[0],p[1]-.08);a=np.arctan2(p[1]-.08,p[0]);k=.5+.5*np.sin(a*3+r*11);return mix(rgb(0x1238C0),rgb(0x6CE4FF),(k*sm(.75,.1,r)*.8+sm(.30,.0,r))[:,None])
    m.update(rock=Mat(cloudy(0xA8AEC4,0x6E748E,4),shine=.12,rise=lambda p:.05*fbm(p[0]*6,p[1]*6,p[2]*6)+.05*sm(0,.05,np.minimum((np.arctan2(p[1]-.08,p[0])*5/np.pi)%1,1-(np.arctan2(p[1]-.08,p[0])*5/np.pi)%1)),edge=.9),gold=GOLD,sw=Mat(sw,shine=.6,glow=lambda p:sw(p)*.45))
    def s(p): u=(p[0],p[1]-.08,p[2]);q,_=around(u,5,np.pi/2);r=np.hypot(u[0],u[1]);return [(low(np.maximum(abs(r-.80)-.15,abs(p[2])-.17)-.03,box(p,(0,-.90,.06),(.74,.13,.34),.05),box(p,(0,-.72,.03),(.50,.10,.26),.05)),'rock'),(np.maximum(r-.70,abs(p[2])-.05),'sw'),(egg(q,(.80,0,.20),(.085,.085,.06)),'gold')]
    return s
@item(yaw=-20,pitch=10)
def shrine(m):
    m.update(rock=ROCK,drop=Mat(rgb(0x34D8F0),shine=1.,ice=(rgb(0x0A78B0),rgb(0x34D8F0),rgb(0xE6FFFF)),edge=.6,glow=rgb(0x30D8F0)*.30),moss=MOSS,gold=GOLD)
    def s(p): x,y,z=p;b=crystal((p[0],p[1],p[2]*1.5),(0,-.80,0),(.08,1.05,0),.60,6,.34,.26,.22)/1.5;dr=blend(ball(p,(.0,-.08,.26),.22),thorn(p,(0,.0,.26),(.02,.46,.22),.17),.10);return [(low(cut(b,egg(p,(0,.05,.42),(.34,.46,.16))),tube(p,(0,-.86,0),.86,.12,1,.05)),'rock'),(dr,'drop'),(low(egg(p,(-.62,-.74,.40),(.22,.12,.20)),egg(p,(.60,-.72,.34),(.20,.11,.18)),egg(p,(-.40,.50,.14),(.14,.10,.14))),'moss'),(ring(p,(0,-.72,0),.70,.045,1),'gold')]
    return s
# ---------------------------------------------------------------- наборы силы
@item(yaw=-14,pitch=6)
def pack_hp1(m): m.update(h=RED);return lambda p:[(heart_(p),'h')]
@item(yaw=-14,pitch=6)
def pack_hp2(m): m.update(h=RED);return lambda p:[(heart_(p,(.42,.26,-.32),.76,-.22),'h'),(heart_(p,(-.34,-.12,.22),.92,.16),'h')]
@item(yaw=-14,pitch=14)
def pack_hp3(m):
    m.update(h=RED,gold=GOLD,gem=gem(0x2A9AF8));L=[(-.50,.18,.20,.30,.3),(.02,.14,.42,.34,-.1),(.52,.18,.18,.30,-.3),(-.26,.50,.10,.32,.2),(.28,.52,.08,.32,-.2),(.0,.86,.0,.32,.05),(-.62,.26,-.2,.26,.4),(.64,.28,-.2,.26,-.4)]
    def s(p): x,y,z=p;r=np.sqrt(x*x+z*z);b=np.maximum(egg(p,(0,.02,0),(.88,.62,.88)),y-.02);b=np.maximum(b,-egg(p,(0,.08,0),(.76,.52,.76)));ft=low(rod(p,(0,-.60,0),(0,-.82,0),.12,.14),tube(p,(0,-.92,0),.42,.07,1,.04),ring(p,(0,-.70,0),.14,.05,1));q=pair(p);return [(low(b,ft,ring(p,(0,.03,0),.87,.065,1),horn(q,[(.84,-.02,0),(1.10,-.02,0),(1.06,-.34,0),(.72,-.40,0)],[.05,.055,.055,.04],10)),'gold'),(low(*[heart_(p,(a,b_,c),s_,w) for a,b_,c,s_,w in L]),'h'),(egg(p,(0,-.28,.80),(.12,.14,.08)),'gem')]
    return s
A.ITEMS['pack_melee1']=A.ITEMS['melee']
@item(yaw=0,pitch=4)
def pack_melee2(m):
    f=put(m,'sword');g=put(m,'sun','u_');sq=lambda p,k:(p[0]/k,p[1],p[2]);return lambda p:[(d*.85,n) for d,n in f((lambda q:(q[0]/1.25,q[1],q[2]))(turn((p[0]-.0,p[1],p[2]-.16),-.72,2)),(0,0,0),1.)]+[(d*.85,n) for d,n in f((lambda q:(q[0]/1.25,q[1],q[2]))(turn((p[0],p[1],p[2]+.10),.72,2)),(0,0,0),1.)]
@item(yaw=-14,pitch=14)
def pack_melee3(m):
    f=put(m,'sword');c=put(m,'icicle','i_');u=put(m,'fang','u_');m.update(wood=Mat(grain(0xB47A44,0x6E401F,1,7.),shine=.22,rise=lambda p:woody(1,7.)(p)+.05*sm(0,.05,np.minimum((np.arctan2(p[0],p[2])*8/np.pi)%1,1-(np.arctan2(p[0],p[2])*8/np.pi)%1))),band=STEEL,gold2=GOLD,void=VOID)
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+z*z);w=.60+.10*(1-((y+.46)/.5)**2);b=np.maximum(r-w,abs(y+.46)-.50);b=np.maximum(b,-np.maximum(r-w+.10,-.2-y));o=[(b,'wood'),(low(*[np.maximum(abs(r-w-.02)-.035,abs(y-h)-.055) for h in(-.06,-.78)]),'band'),(np.maximum(r-w+.08,abs(y+.22)-.04),'void')];o+=f((x/1.3,-y,z),(0,-.72,.18),.62,0);o+=[(d,n) for d,n in f((x/1.3,-y,z),(-.33,-.62,-.08),.58,-.26)];o+=[(d,n) for d,n in f((x/1.3,-y,z),(.33,-.62,-.08),.58,.26)];return o+[(egg(p,(0,-.44,.72),(.15,.15,.08)),'gold2')]
    return s
@item(yaw=-16,roll=-45)
def pack_ranged1(m): archery(m);return lambda p:[(d*.7,n) for d,n in arrow_((p[0]/1.5,p[1]*.98,p[2]/1.5))]
A.ITEMS['pack_ranged2']=A.ITEMS['ranged']
@item(yaw=-16,pitch=8,roll=-10)
def pack_ranged3(m):
    archery(m);C=[0xE83A3A,0x3A8AF0,0x4CC43A,0xF0B02A,0x9A52F0];m.update({f'f{i}':Mat(c,shine=.3) for i,c in enumerate(C)},hide=Mat(cloudy(0xA0562A,0x6A3216,4),shine=.35,rise=lambda p:.03*fbm(p[0]*10,p[1]*10,p[2]*10,3)),void=VOID,gem=gem(0x32D868));P=[(-.34,.02,.10,.16),(-.12,.16,-.06,.06),(.12,.10,.12,-.05),(.34,.04,-.04,-.16),(.02,.0,.26,.0)]
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+(z*1.15)**2);w=.46+.10*(y+.4);b=np.maximum(np.maximum(r-w,abs(y+.42)-.62),-np.maximum(r-w+.07,.0-y))*.9;o=[(b,'hide'),(low(*[np.maximum(abs(r-w-.02)-.04,abs(y-h)-.055)*.9 for h in(.16,-.36,-.98)]),'gold'),(egg(p,(0,-.10,.46),(.12,.15,.08)),'gem')]
        for i,(a,h,c,t) in enumerate(P):
            q=mk((x,-y,z),(a,-.52-h,c),.62,-t);A_=arrow_((q[0]*1.0,q[1],q[2]));o+=[(A_[0][0]*.62,'shaft'),(A_[2][0]*.62,f'f{i}')]
        return o
    return s
A.ITEMS['pack_magic1']=A.ITEMS['magic']
@item(yaw=0,pitch=4)
def pack_magic2(m): a,b=staff(m),staff(m,0x36C0FF,'b_');return lambda p:[(d,n) for d,n in a(turn((p[0],p[1],p[2]-.16),-.62,2))]+b(turn((p[0],p[1],p[2]+.12),.62,2))
@item(yaw=-18,pitch=12)
def pack_magic3(m):
    a,b,c=staff(m),staff(m,0x36C0FF,'b_'),staff(m,0xFF5A6A,'c_');m.update(b1=Mat(0x2A62C8,shine=.4,rise=hammered(2)),b2=Mat(0xC8323A,shine=.4,rise=hammered(2)),page=Mat(lambda p:mix(rgb(0xFFF4D8),rgb(0xD8C090),(.5+.5*np.sin(p[1]*150))[:,None]),shine=.1),gold3=GOLD)
    def book(p,y,w,ang): q=turn(p,ang,1);return [(low(box(q,(0,y+.115,0),(w,.03,.52),.02),box(q,(0,y-.115,0),(w,.03,.52),.02),box(q,(-w+.02,y,0),(.035,.14,.52),.03)),'cover'),(box(q,(.02,y,0),(w-.05,.10,.47),.01),'page'),(low(*[np.maximum(box(q,(0,y,0),(w+.012,.155,.532),.02),low(abs(q[0]-k)-.05)+0) for k in(-.55,.55)]),'gold3')]
    def s(p):
        o=[];B1=book(p,-.86,.86,.12);B2=book(p,-.56,.78,-.10);o+=[(d,'b1' if n=='cover' else n) for d,n in B1]+[(d,'b2' if n=='cover' else n) for d,n in B2]
        o+=scale(a(mk(p,(0,.36,.22),.66)),.66)+scale(b(mk(p,(-.50,.26,-.12),.60,.34)),.60)+scale(c(mk(p,(.50,.26,-.12),.60,-.34)),.60);return o
    return s
def flask(m,col,tag=''):
    c=rgb(col);m.update({tag+'glass':Mat(lambda p:np.broadcast_to(c,(len(p[0]),3)),shine=1.,ice=(c*.35,c,mix(c,np.ones(3,F),.7)),edge=.4,glow=c*.10),'cork':Mat(cloudy(0xD8A468,0x9A6A38,9),shine=.1,rise=lambda p:.03*fbm(p[0]*20,p[1]*20,p[2]*20,2)),'neck':Mat(rgb(0xC8F0FF),shine=1.,ice=(rgb(0x5A9AC0),rgb(0xAEE4FA),rgb(0xFFFFFF)),edge=.8),'white':Mat(0xFFFFFF,shine=.6),'rope':GOLD})
    def s(p): b=blend(ball(p,(0,-.34,0),.66),rod(p,(0,.1,0),(0,.42,0),.22),.12);return [(np.maximum(b,p[1]-.02),tag+'glass'),(np.maximum(b,.02-p[1]),'neck'),(ring(p,(0,.50,0),.25,.07,1),'neck'),(rod(p,(0,.50,0),(0,.80,0),.17,.20),'cork'),(ring(p,(0,.24,0),.23,.045,1),'rope'),(heart_(p,(0,-.34,.62),.25) if tag=='r_' else plus(p,(0,-.36,.66),.24,.34),'white')]
    return s
@item(yaw=-14,pitch=8)
def pack_regen1(m): return flask(m,0x4CD03A)
@item(yaw=-10,pitch=8)
def pack_regen2(m): a,b=flask(m,0x4CD03A),flask(m,0xF2405A,'r_');return lambda p:scale(b(mk(p,(.46,.20,-.36),.78,-.30)),.78)+scale(a(mk(p,(-.32,-.10,.22),.92,.18)),.92)
@item(yaw=-20,pitch=14)
def pack_regen3(m):
    a,b,c=flask(m,0x4CD03A),flask(m,0xF2405A,'r_'),flask(m,0x2F9AF6,'b_');m.update(wood=WOOD(),post=WOOD(0x8A5630,0x502C14,1),g=GREEN,white2=Mat(0xFFF6E4,shine=.3),void=VOID)
    def s(p):
        x,y,z=p;q=pair(p);bx=np.maximum(box(p,(0,-.62,0),(1.0,.38,.56),.03),-box(p,(0,-.30,0),(.92,.40,.48),.02));bx=np.maximum(bx,-np.maximum(abs(y+.62)-.016,-9));o=[(bx,'wood'),(low(*[box(q,(.97,-.60,t),(.075,.44,.075),.02) for t in(.54,-.54)]),'post'),(tube(p,(0,-.60,.57),.25,.04,2,.02),'white2'),(plus(p,(0,-.60,.63),.17,.36),'g')]
        for f,cx,cz in((a,-.62,.16),(b,0,.20),(c,.62,.16),(c,-.32,-.24),(a,.32,-.24)): o+=scale([t for t in f(mk(p,(cx,-.02 if cz>0 else .14,cz),.46)) if t[1]!='white'],.46)
        return o
    return s
@item(yaw=-12,pitch=2)
def pack_souls1(m): return soul_(m)
@item(yaw=-12,pitch=6)
def pack_souls2(m): return souls(m,[((-.58,-.42,.2),.64,.08),((.58,-.42,.2),.64,-.08),((0,.44,-.2),.68,0)])
@item(yaw=-20,pitch=10)
def pack_souls3(m):
    f=souls(m,[((-.22,-.30,.24),.36,0),((.26,-.32,.16),.34,0),((0,.08,-.1),.36,0),((-1.06,-.62,.50),.32,0),((1.06,-.64,.50),.30,0)]);m.update(gold=GOLD,iron=Mat(0x6E86B8,metal=True,rise=hammered(),rough=.28))
    def s(p):
        x,y,z=p;q,_=around((x,z,y),6,.0);b=rod((q[0],q[2],q[1]),(.66,-.64,0),(.66,.42,0),.055);d=np.maximum(egg(p,(0,.42,0),(.80,.44,.80)),.42-y);o=[(b,'gold'),(d,'iron'),(low(ring(p,(0,.42,0),.76,.08,1),ring(p,(0,-.70,0),.76,.09,1),ring(p,(0,1.04,0),.16,.05,2),ball(p,(0,.86,0),.10)),'gold'),(tube(p,(0,-.82,0),.84,.09,1,.04),'iron')]
        return o+f(p)
    return s
@item(yaw=-14,pitch=14)
def pack_souls4(m):
    H=[(-.50,.12,.24,.36),(.04,.08,.42,.38),(.54,.12,.22,.36),(-.26,.46,.04,.38),(.30,.46,.02,.38),(.02,.86,-.05,.38)];f=souls(m,[((a,b,c),k,0) for a,b,c,k in H]);m.update(iron=Mat(0x5E6C8C,metal=True,rise=hammered(1.5),rough=.3),gold=GOLD,gem=gem(0x2A9AF8))
    def s(p):
        x,y,z=p;q=pair(p);b=np.maximum(egg(p,(0,-.32,0),(.92,.62,.92)),y+.02);b=np.maximum(b,-egg(p,(0,-.22,0),(.80,.54,.80)));lg=low(*[horn((x,y,z),[(.56*np.cos(a),-.70,.56*np.sin(a)),(.70*np.cos(a),-.90,.70*np.sin(a)),(.66*np.cos(a),-1.06,.66*np.sin(a))],[.12,.09,.05],5) for a in(np.pi/2,np.pi/2+2.1,np.pi/2-2.1)]);o=[(low(b,lg),'iron'),(low(ring(p,(0,0,0),.86,.085,1),ring((q[0]-.98,y+.10,z),(0,0,0),.15,.045,2)),'gold')]
        return o+f(p)+[(egg(p,(0,-.36,.90),(.12,.15,.08)),'gem')]
    return s
@item(yaw=-18,pitch=8)
def pack_vip_luck(m):
    m.update(gold=GOLD,rim=Mat(0xFFC84A,metal=True,rise=hammered(.5),rough=.18),leaf=GREEN)
    def s(p): x,y,z=p;q,_=around((x,y-.03,z),4,np.pi/4);hq=mk((q[1],-(q[0]-.0),q[2]),(0,-.36,.12),.34);hf=heart_((q[1],q[0]-.0,q[2]),(0,.37,.13),.34);return [(tube(p,(0,0,0),.90,.11,2,.04),'gold'),(low(ring(p,(0,0,.08),.88,.10),ring(p,(0,0,.11),.72,.025)),'rim'),(low(hf,rod(p,(.04,-.10,.16),(.22,-.56,.13),.045,.035)),'leaf')]
    return s
@item(yaw=-18,pitch=6)
def pack_vip_slot(m):
    m.update(gold=GOLD,field=Mat(cloudy(0x2C3658,0x1C2238,3),shine=.3),b=BLUE,g=GREEN)
    def s(p): fr=np.maximum(box(p,(-.08,.08,0),(.86,.86,.14),.12),-box(p,(-.08,.08,.1),(.70,.70,.3),.08));return [(fr,'gold'),(box(p,(-.08,.08,-.02),(.74,.74,.06),.05),'field'),(np.maximum(pawn((p[0],p[1],p[2]),(-.08,.10,.10),.86),-.60-p[1]),'b'),(plus(p,(.70,-.66,.30),.34,.34),'g')]
    return s
for n_,(f_,v_) in list(A.ITEMS.items()): A.ITEMS[n_]=(f_,dict(v_,px=224 if n_.startswith('pack_') else 160)) # мелким значкам хватает 160
A.GEAR.clear()
if __name__=='__main__': A.run()
