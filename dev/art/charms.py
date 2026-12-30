"""Знаки умений, привычек врагов, настроек и подсказок: вылеплены формулами и сняты в печи kiln.py, как и trinkets.py.
charms.py [ПАПКА] [имя ...] — без имён все; по умолчанию кладёт в значки игры."""
import armory as A
import trinkets as T
ARM2={**T.ARM,**A.ITEMS}
from trinkets import *
from wares import crown,jewels
A.ITEMS.clear();item=A.item
def own(m,name,tag=''): f=ARM2[name][0];k={};s=f(k);m.update({tag+n:v for n,v in k.items()});return lambda p,c=(0,0,0),k_=1.,lean=0.:[(d*k_,tag+n) for d,n in s(mk(p,c,k_,lean))]
ENAMEL=lambda h,d=None:Mat(lambda p,a=rgb(h),b=rgb(h if d is None else d):mix(b,a,np.clip(.55+.45*p[1]+.25*(fbm(p[0]*2,p[1]*2,p[2]*2,2)-.5),0,1)[:,None]),shine=.85,edge=.6)
RED=candy(0x8A0A16,0xE82630,0xFF8272,.35)
WHITE=Mat(cloudy(0xFFFFFF,0xE2E8F6,3),shine=.7,edge=.5)
SKY=candy(0x1558C8,0x38AEFF,0xD8F6FF);YELL=candy(0xD87808,0xFFC42A,0xFFF6B0,.5);LEAF=candy(0x14701E,0x4CCB3A,0xD2FF9C,.4)
def arc(a0,a1,R,w,n=26): t=np.linspace(a0,a1,n);return [(R*np.cos(a),R*np.sin(a),0) for a in t]
def looped(p,R,a0,a1,r,hd,z=0.,sq=.8):
    """стрелка по дуге: тело от a0 к a1 и острый наконечник"""
    x,y,Z=p;a=np.arctan2(y,x);m=(a0+a1)/2;h=abs(a1-a0)/2;u=(a-m+np.pi)%(2*np.pi)-np.pi;u=np.clip(u,-h,h)+m;b=np.sqrt((x-R*np.cos(u))**2+(y-R*np.sin(u))**2+((Z-z)/sq)**2)*sq-r*sq
    s=np.sign(a1-a0);c,k=np.cos(a1),np.sin(a1);q=((x-R*c)*(-k*s)+(y-R*k)*(c*s),(x-R*c)*c+(y-R*k)*k,Z-z);t=np.clip(q[0]/hd,0,1);d=np.maximum(np.maximum(abs(q[1])-hd*.80*(1-q[0]/hd),0)*.78+np.minimum(abs(q[1])-hd*.80*(1-q[0]/hd),0)*.78,-q[0]);return low(b,(np.maximum(d,abs(q[2])-r*sq*1.15*(1.-.75*t))-.018)*.9)
def fan(p,L,f): return low(*[f(turn(p,a),k) for k,a in enumerate(L)])
# ---------------------------------------------------------------- стрелки и простые знаки
def flat(P,mat,h=.26,slope=.9,soft=0,**v):
    def f(m): S=Shape(P,soft=soft);m['a']=mat;return lambda p:[(blade(S(p[0],p[1])+.03,p[2],h,slope)-.03,'a')]
    return f
UP=[(0,.98),(.86,.08),(.36,.08),(.36,-.92),(-.36,-.92),(-.36,.08),(-.86,.08)];TRI=[(0,.84),(.94,-.78),(-.94,-.78)];flip=lambda P:[(x,-y) for x,y in P][::-1]
ST=dict(yaw=-10,pitch=8)
A.ITEMS.update(up=(flat(UP,LEAF),ST),down=(flat(flip(UP),RED),ST),strong=(flat(TRI,LEAF,.34),ST),feeble=(flat(flip(TRI),RED,.34),ST),arrow=(flat([(0,1.),(.92,-.96),(0,-.42),(-.92,-.96)],GOLD,.40,.75),dict(yaw=0,pitch=0)))
@item(**ST)
def mighty(m): S=Shape([(0,.52),(.92,-.44),(-.92,-.44)]);m['a']=LEAF;return lambda p:[(blade(S(p[0],p[1]-k)+.03,p[2]-z,.28,.9)-.03,'a') for k,z in((.44,0),(-.50,.10))]
@item(yaw=-16,pitch=8)
def ask(m): m['g']=GOLD;return lambda p:[(horn(p,[(-.52,.42,0),(-.36,.80,0),(.06,.94,0),(.48,.72,0),(.50,.34,0),(.16,.04,0),(.0,-.18,0),(0,-.42,0)],[.17,.18,.19,.20,.20,.19,.17,.15],34),'g'),(ball(p,(0,-.84,0),.20),'g')]
@item(yaw=-14,pitch=6)
def moon(m):
    S=Shape(smooth([(.10,.98),(-.42,.86),(-.86,.44),(-.98,-.06),(-.80,-.56),(-.36,-.92),(.20,-.98),(.70,-.72),(.94,-.36),(.50,-.52),(.10,-.42),(-.18,-.10),(-.24,.32),(-.10,.70)],8));S4=Shape(star_(4,1.,.24))
    pit=lambda p:-.05*low(*[np.sqrt((p[0]-a)**2+(p[1]-b)**2)-r for a,b,r in((-.62,.16,.12),(-.48,-.42,.15),(-.10,-.70,.09),(-.52,.56,.08))]).clip(-.05,0)*-20
    m.update(a=Mat(cloudy(0xFFE28A,0xF2B848,3),shine=.45,rise=lambda p:pit(p)+.01*fbm(p[0]*8,p[1]*8,p[2]*8),edge=.6,glow=rgb(0xFFB030)*.12),s=Mat(0xFFF8D8,shine=.8,glow=rgb(0xFFF0B0)*.35))
    return lambda p:[(puff(S(p[0],p[1]),p[2],.34,.34),'a'),(low(*[(blade(S4((p[0]-a)/k,(p[1]-b)/k)*k,p[2]-.05,.08,.6)-.012)*.9 for a,b,k in((.52,.56,.34),(.86,.06,.20))]),'s')]
@item(yaw=-16,pitch=6)
def music(m):
    m['g']=GOLD
    def s(p):
        x,y,z=p;h=low(*[egg(turn(p,.38,2,(a,b,0)),(a,b,0),(.32,.23,.20)) for a,b in((-.58,-.66),(.50,-.42))]);st=low(rod(p,(-.33,-.60,0),(-.33,.62,0),.075),rod(p,(.75,-.36,0),(.75,.86,0),.075));bm=np.maximum(np.maximum(abs(x-.21)-.60,abs(y-.74-(x-.21)*.222)-.125),abs(z)-.105)*.93-.02;return [(low(h,st,bm),'g')]
    return s
def horn_(m): m.update(w=WHITE,g=GOLD,v=Mat(0x2A3050,shine=.5),r=RED,b=SKY)
def speaker(p):
    x,y,z=p;r=np.sqrt(y*y+z*z);t=np.clip((x+.52)/.62,0,1);c=np.maximum(np.maximum(r-(.26+.50*t),abs(x+.21)-.31)*.80,-np.maximum(r-(.17+.50*t),-(x+.36)))
    return [(c-.02,'w'),(ring(p,(.10,0,0),.76,.065,0),'g'),(tube(p,(-.66,0,0),.34,.17,0,.06),'g'),(egg(p,(-.12,0,0),(.12,.26,.26)),'g'),(np.maximum(r-.62,abs(x+.05)-.02),'v')]
@item(yaw=-30,pitch=8)
def sound(m): horn_(m);return lambda p:speaker(p)+[(low(*[looped((p[0]-.05,p[1],p[2]),R,-.62,.62,.07,.001) for R in(.98,1.28)]),'b')]
@item(yaw=-30,pitch=8)
def mute(m): horn_(m);return lambda p:speaker(p)+[(low(rod(p,(.62,.34,.10),(1.22,-.34,.10),.115),rod(p,(.62,-.34,.10),(1.22,.34,.10),.115)),'r')]
@item(yaw=-20,pitch=8)
def buzz(m):
    m.update(s=STEEL,g=Mat(lambda p:mix(rgb(0x1E6AF0),rgb(0x8CE4FF),sm(-.7,.7,p[1]+p[0]*.5)[:,None]),shine=1.,glow=rgb(0x2A7AF0)*.25),d=GOLD,o=YELL,k=Mat(0x20263E,shine=.8))
    return lambda p:[(cut(box(p,(0,0,0),(.50,.92,.13),.12),box(p,(0,.08,.17),(.41,.66,.08),.05)),'s'),(box(p,(0,.08,.085),(.42,.67,.03),.05),'g'),(egg(p,(0,-.76,.125),(.09,.09,.05)),'d'),(box(p,(0,.83,.125),(.14,.025,.02),.02),'k'),(low(*[looped((abs(p[0])-.05,p[1],p[2]),R,-.5,.5,.065,.001) for R in(.80,1.04)]),'o')]
def lands(p):
    r=np.sqrt(p[0]**2+p[1]**2+p[2]**2)+1e-6;d=np.full_like(r,-9)
    for a,b,c,w in((-.42,.42,.80,.62),(-.16,.10,.98,.34),(.60,-.10,.78,.46),(.46,.62,.60,.36),(.04,-.62,.78,.34),(-.86,-.28,.42,.40),(0,-1,0,.42),(.9,.2,-.3,.5)): d=np.maximum(d,w-np.sqrt((p[0]/r-a)**2+(p[1]/r-b)**2+(p[2]/r-c)**2))
    return d-.13+.42*(fbm(p[0]/r*3+4,p[1]/r*3+2,p[2]/r*3+1,3)-.5)
@item(yaw=-16,pitch=12)
def globe(m):
    m.update(sea=Mat(lambda p:mix(rgb(0x3FB4FF),rgb(0x1450CC),sm(-.02,-.34,lands((p[0],p[1]-.12,p[2])))[:,None]),shine=1.,edge=.3),land=Mat(lambda p:mix(rgb(0x3FA83A),rgb(0xD8DC6A),sm(.10,.42,lands((p[0],p[1]-.12,p[2])))[:,None]),shine=.25,rise=lambda p:.02*fbm(p[0]*9,p[1]*9,p[2]*9,3)),g=GOLD)
    def s(p):
        q=turn(p,.36);u=(p[0],p[1]-.12,p[2]);r=ball(u,(0,0,0),.76);l=(ball(u,(0,0,0),.80)+.40*np.clip(-lands(u)+.03,0,.4))*.7
        g=np.maximum(ring((q[0],q[1]-.12,q[2]),(0,0,0),.92,.06,2),-(q[0]+.10));return [(r,'sea'),(np.maximum(l,-.2),'land'),(low(g,ball((q[0],q[1]-.12,q[2]),(0,.90,0),.10),ball((q[0],q[1]-.12,q[2]),(0,-.90,0),.10),rod(p,(-.10,-.80,0),(0,-.98,0),.07),egg(p,(.02,-1.02,0),(.42,.09,.34))),'g')]
    return s
@item(yaw=-20,pitch=8)
def play(m):
    S=Shape([(-.24,.34),(.40,0),(-.24,-.34)]);m.update(f=GOLD,b=Mat(lambda p:mix(rgb(0x141A34),rgb(0x2E4A8C),sm(-.4,.8,p[1]+.3*p[0])[:,None]),shine=1.),w=Mat(0xFFFFFF,shine=.6,glow=rgb(0xBFE4FF)*.30),e=ENAMEL(0x2F7CF0,0x1E58C8))
    return lambda p:[(cut(box(p,(0,.10,0),(1.0,.74,.20),.20),box(p,(0,.10,.26),(.78,.52,.16),.12)),'e'),(low(cut(box(p,(0,.10,.12),(.86,.60,.12),.14),box(p,(0,.10,.2),(.77,.51,.4),.10)),box(p,(0,-.88,0),(.44,.08,.26),.06),rod(p,(0,-.60,0),(0,-.88,0),.12)),'f'),(box(p,(0,.10,.05),(.80,.54,.05),.1),'b'),(plate(S(p[0],p[1]-.10)+.0,p[2]-.14,.07,.05),'w')]
@item(yaw=-12,pitch=6)
def hand(m):
    m.update(g=Mat(cloudy(0xFFEFD0,0xFFE2B4,3),shine=.40,edge=.5,glow=rgb(0xFFD8A0)*.10,rise=lambda p:.006*fbm(p[0]*14,p[1]*14,p[2]*14)),c=ENAMEL(0x2F7CF0,0x1E58C8),o=GOLD)
    def s(p):
        x,y,z=p;b=egg(p,(.10,-.30,0),(.46,.40,.26));b=blend(b,rod(p,(.02,-.62,0),(.06,-.40,0),.28,.32),.10);f=low(rod(p,(-.14,.0,.02),(-.16,.82,.02),.19,.165),horn(p,[(.12,-.02,.04),(.13,.20,.16),(.13,.10,.32),(.12,-.08,.30)],[.15,.155,.145,.13],10),horn(p,[(.36,-.06,.03),(.38,.12,.15),(.37,.02,.30),(.35,-.14,.28)],[.145,.15,.14,.125],10),horn(p,[(.56,-.16,.0),(.59,-.02,.11),(.58,-.12,.25),(.54,-.26,.23)],[.13,.13,.12,.11],10))
        t=horn(p,[(-.16,-.52,.10),(-.44,-.26,.16),(-.62,-.02,.16)],[.18,.155,.125],10);d=blend(blend(b,f,.05),t,.09);el=np.sqrt(((x-.04)/.42)**2+(z/.33)**2);cu=np.maximum((el-1)*.33,abs(y+.82)-.17)-.02;return [(d,'g'),(cu,'c'),(low(*[np.sqrt(((el-1.02)*.34)**2+(y-h)**2)-.055 for h in(-.67,-.98)]),'o')]
    return s
# ---------------------------------------------------------------- глаза, удары
def looker(iris,core,lid,rim,slit=False,brow=False,up=.40):
    def f(m):
        S=Shape(sweep([(-1.02,0),(-.5,.02),(0,.03),(.5,.02),(1.02,0)],[0,.40,.54,.40,0],90))
        def ir(p): r=np.sqrt(p[0]**2+p[1]**2);a=np.arctan2(p[1],p[0]);k=noise(a*7,r*3,r*0);return mix(mix(rgb(core),rgb(iris),sm(.10,.30,r)[:,None]),rgb(iris)*.35,sm(.34,.42,r)[:,None])*(.75+.45*k)[:,None]
        m.update(w=Mat(lambda p:mix(rgb(0xFFFFFF if not slit else 0x2A2036),rgb(0xB8C2DC if not slit else 0x120C1C),sm(.4,.95,np.sqrt(p[0]**2+(p[1]*1.4)**2))[:,None]),shine=1.,edge=.1),i=Mat(ir,shine=1.,glow=lambda p:rgb(core)*(.38*sm(.36,.05,np.sqrt(p[0]**2+(p[1]+.1)**2)))[:,None],edge=.1),k=Mat(0x0A0C1A,shine=1.),d=Mat(0xFFFFFF,glow=rgb(0xFFFFFF)*.5),l=lid,g=rim)
        def s(p):
            x,y,z=p;d=S(x,y);b=np.maximum(ball(p,(0,0,-.42),1.02),d+.05);e=ball(p,(0,0,-.42),1.055);r=np.sqrt(x*x+y*y);ii=np.maximum(np.maximum(e,r-.415),d+.05);k=np.maximum(np.maximum(ball(p,(0,0,-.42),1.075),np.sqrt((x/.40)**2+y*y)*.6-.24 if slit else r-.19),d+.05)
            L=np.sqrt(np.maximum(abs(d-.03)-.0,0)**2+(z-.24-.18*(1-np.clip(abs(x),0,1)**2))**2)-.085;lidd=np.maximum(np.maximum(ball(p,(0,.0,-.42),1.13),d+.02),up-y-.10*(1-x*x));back=plate(d-.05,z-.02,.14,.06)
            o=[(b,'w'),(ii,'i'),(k,'k'),(L*.9,'g'),(lidd,'l'),(back,'g'),(low(ball(p,(-.13,.15,.625),.052),ball(p,(.10,-.12,.635),.024)),'d')]
            if brow: q=pair(p);o.append((low(*[horn(q,[(.06+.1*i,.50+.02*i,.20),(.40+.12*i,.80+.03*i-.05*i*i,.16),(.80+.10*i,.86-.16*i,.02)],[.10,.13,.01],8) for i in(0,1)]),'l'))
            return o
        return s
    return f
A.ITEMS['eye']=(looker(0x2A7CF0,0x9AF0FF,ENAMEL(0x2F7CF0,0x1E58C8),GOLD),dict(yaw=-10,pitch=4))
A.ITEMS['star_ambush']=(looker(0xF29A10,0xFFF27A,ENAMEL(0x9A54EC,0x5A24AC),Mat(0x8E7AC0,metal=True,rise=hammered(),rough=.25),True,True,.34),dict(yaw=-10,pitch=2))
@item(yaw=-14,pitch=6)
def edge(m):
    m.update(r=RED,h=Mat(0xFFB060,shine=.6,glow=rgb(0xFF7A28)*.55));PS=([(-.96,.80),(-.80,.34),(-.52,-.16),(-.30,-.60),(-.12,-.98)],[(-.34,.98),(-.12,.42),(.14,-.10),(.34,-.50),(.50,-.86)],[(.30,.98),(.50,.56),(.70,.14),(.84,-.20),(.94,-.52)]);L=[(Shape(sweep(P,[0,.12,.19,.13,0])),Shape(sweep(P,[0,.02,.075,.03,0]))) for P in PS]
    return lambda p:[t for i,(S,H) in enumerate(L) for t in((plate(S(p[0],p[1]),p[2]-.1*i,.12,.09),'r'),(blade(H(p[0],p[1]),p[2]-.1*i-.10,.07,1.2),'h'))]
@item(yaw=-12,pitch=6)
def chance(m): S=Shape(star_(10,1.,.72));m.update(r=RED,w=WHITE,g=GOLD,d=ENAMEL(0xB8101E,0x6E0814));return lambda p:[(blade(S(p[0],p[1]),p[2],.22,.95)-.02,'r'),(low(rod(p,(-.30,-.38,.30),(.30,.38,.30),.075),*[ring(p,(a,b,.28),.135,.066) for a,b in((-.29,.24),(.29,-.24))]),'w'),(ring(p,(0,0,.20),.66,.05),'g'),(tube(p,(0,0,.10),.64,.10,2,.03),'d')]
@item(yaw=-14,pitch=8)
def evolve(m):
    S=Shape(star_(5,1.,.52));C=Shape([(0,-.30),(.98,-.72),(.98,-1.10),(0,-.68),(-.98,-1.10),(-.98,-.72)]);m.update(g=Mat(0xFFC83E,metal=True,rise=hammered(.25),rough=.35,edge=.8,glow=rgb(0xFF9A10)*.10),o=ORANGE,r=GOLD)
    return lambda p:[(blade(S(p[0]/.88,(p[1]-.18)/.88)*.88,p[2]-.12,.36,.70)-.02,'g'),(plate(C(p[0],p[1])+.05,p[2]+.02,.12,.04),'o'),(plate(C(p[0],p[1])-.01,p[2]+.06,.10,.04),'r')]
@item(yaw=-8,pitch=4)
def habit_burst(m):
    r=np.random.RandomState(4);a=np.arange(22)*np.pi/11+.1;S=Shape([(R*np.cos(t),R*np.sin(t)) for t,R in zip(a,[(.80+.22*r.rand()) if i%2==0 else .46 for i in range(22)])]);S2=Shape([(R*np.cos(t),R*np.sin(t)) for t,R in zip(a+.28,[(.50+.14*r.rand()) if i%2==0 else .30 for i in range(22)])])
    m.update(a=RED,b=candy(0xE85A06,0xFFA020,0xFFF0A0),c=Mat(0xFFE88A,shine=.6,glow=rgb(0xFFD870)*.7));return lambda p:[(blade(S(p[0],p[1]),p[2],.20,.6)-.015,'a'),(blade(S2(p[0],p[1]),p[2]-.16,.20,.9)-.012,'b'),(egg(p,(0,0,.30),(.23,.23,.18)),'c')]
@item(yaw=-14,pitch=10)
def habit_leap(m): m.update(b=SKY,s=ROCK);return lambda p:[(looped((p[0]/.95,p[1]+.42,p[2]),.80,np.pi*.98,.30,.17,.50)*.93,'b'),(low(*[(ring(p,(-.76,-.62,0),R,.045,1)) for R in(.20,.38)]),'b'),(low(egg(p,(-.76,-.80,0),(.46,.13,.36)),egg(p,(.80,-.80,0),(.36,.12,.30)))+.03*fbm(p[0]*5,p[1]*5,p[2]*5,2)*.8,'s')]
def hexa(R,t0=np.pi/2): return [(R*np.cos(t0+k*np.pi/3),R*np.sin(t0+k*np.pi/3)) for k in range(6)]
@item(yaw=-16,pitch=8)
def habit_shell(m): S=Shape(hexa(1.));m.update(c=TEAL,s=GOLD);return lambda p:[(np.maximum(blade(S(p[0],p[1])+.10,p[2],.34,.62),abs(p[2])-.26),'c'),(np.maximum(plate(S(p[0],p[1]),p[2],.16,.05),-(S(p[0],p[1])+.12)),'s')]
# ---------------------------------------------------------------- вещи на карте и в окнах
@item(yaw=-10,pitch=5)
def nofire(m): f=flame(m,'',((0,0,0),.96));m['r']=RED;return lambda p:scale(f(mk(p,(0,0,0),.96)),.96)+[(rod(p,(-.88,.62,.62),(.86,-.72,.62),.12),'r')]
@item(yaw=-10,pitch=5)
def wrath(m): f=flame(m);m['fire']=glowing(0xD02A04,0xFF6A12,0xFFB040,.32);w=own(m,'sword','s_');return lambda p:f(p)+w((p[0],p[1],p[2]-.66),(0,-.10,0),.74)
@item(yaw=-28,pitch=10)
def raid(m):
    T_=[((-.52,.52,-.35),.62),((.46,.56,-.40),.58),((0,.72,-.45),.72)];F_=[(flame(m,f'f{i}_',a),a) for i,a in enumerate(T_)]
    tile=lambda p:.035*(1-(p[1]*6.5)%1)+.02*sm(0,.08,np.minimum((p[2]*4.5+.5*(np.floor(p[1]*6.5)%2))%1,1-(p[2]*4.5+.5*(np.floor(p[1]*6.5)%2))%1))
    m.update(w=Mat(cloudy(0xFFEBC4,0xE8CB96,3),shine=.1,rise=stony(.3)),b=WOOD(0x9A6236,0x5A341A,1),r=Mat(cloudy(0xF0483A,0xB02A2A,5),shine=.3,rise=tile),d=Mat(0x1E1420,shine=.1),l=Mat(0xFFD060,glow=rgb(0xFF8A20)*.7))
    def s(p):
        x,y,z=p;q=pair(p);b=np.maximum(np.maximum(abs(x)-.62,abs(z)-.52),np.maximum(-.94-y,(y-.36+.80*abs(x))*.78));rf=np.maximum(np.maximum(abs(y-.44+.80*abs(x))*.78-.07,abs(z)-.68),abs(x)-.90);dr=np.maximum(np.maximum(np.sqrt(np.maximum(y+.42,0)**2+x*x)-.17,-.94-y),abs(z-.52)-.02)
        return [(b,'w'),(rf,'r'),(dr,'d'),(np.maximum(np.maximum(np.sqrt(np.maximum(y+.42,0)**2+x*x)-.24,-.94-y),np.maximum(abs(z-.53)-.05,-(np.sqrt(np.maximum(y+.42,0)**2+x*x)-.16))),'b'),(low(box(q,(.60,-.40,.50),(.075,.54,.075),.02),box(p,(0,-.92,0),(.72,.07,.62),.03)),'b'),(tube(p,(0,.02,.53),.11,.02,2),'l'),(ring(p,(0,.02,.54),.12,.035),'b')]+[t for f,a in F_ for t in scale(f(mk(p,*a)),a[1])]
    return s
@item(yaw=-14,pitch=6)
def speed(m):
    B=Shape(smooth([(-.32,.60),(.22,.60),(.22,.10),(.34,-.22),(.70,-.38),(.86,-.56),(.84,-.74),(.20,-.78),(-.34,-.76),(-.36,-.40),(-.30,.0)],8));m.update(l=Mat(cloudy(0xC46A32,0x8A4620,2),shine=.5,edge=.7),s=Mat(0x3A2A30,shine=.4),f=fur(0xFFF4DC,0xD8C09A,30.,.09),g=GOLD,w=Mat(cloudy(0xE4F8FF,0x8CD4FF,4),shine=.6,edge=.6),b=SKY)
    W=[Shape(sweep(P,[.02,.10,.13,.10,0])) for P in([(-.10,-.10),(-.34,.16),(-.62,.36),(-.92,.48),(-1.22,.50)],[(-.10,-.18),(-.36,.0),(-.62,.10),(-.86,.12),(-1.08,.06)],[(-.10,-.26),(-.34,-.18),(-.54,-.16),(-.74,-.20),(-.90,-.30)])]
    def s(p):
        x,y,z=p;return [(puff(B(x,y),z,.34,.36),'l'),(np.maximum(plate(B(x,y)-.05,z,.33,.06),y+.66),'s'),(low(egg(p,(-.05,.70,0),(.42,.18,.40))),'f'),(low(ring((x,(y-.02-.1*x),z),(-.04,0,0),.33,.05,1),egg(p,(.10,.0,.33),(.10,.09,.05))),'g')]+[((blade(S(x,y),z-.36-.05*i,.05,.5)-.012),'w') for i,S in enumerate(W)]
    return s
@item(yaw=-16,pitch=8,roll=-45)
def treat(m): m['b']=BONE;return lambda p:[(blend(rod(p,(0,-.70,0),(0,.70,0),.17),low(*[egg(pair(p),(.20,k*.86,0),(.26,.25,.22)) for k in(-1,1)]),.12),'b')]
def skull_(p,c=(0,0,0),s=1.):
    """череп: (кость, глазницы); глазницы — отдельным материалом"""
    q0=mk(p,c,s);x,y,z=q0;q=pair(q0);h=egg(q0,(0,.24,0),(.62,.58,.56));h=blend(h,egg(q,(.34,-.10,.20),(.24,.17,.24)),.10);h=blend(h,box(q0,(0,-.42,.16),(.32,.22,.28),.12),.14);e=low(egg(q,(.25,.08,.52),(.17,.18,.20)),egg(q,(.045,-.20,.52),(.055,.10,.14)),*[box(q,(a,-.60,.44),(.012,.12,.10),.008) for a in(.0,.11,.22)]);return cut(h,e)*s,low(egg(q,(.25,.08,.36),(.10,.10,.08)))*s
@item(yaw=-14,pitch=5)
def wanted(m):
    wv=lambda p:p[2]-.05*np.sin(p[1]*3.2)-.03*np.sin(p[0]*4);R=np.random.RandomState(2);P=[(a+.05*R.rand()*np.sign(-a),b+.05*R.rand()*np.sign(-b)) for a,b in [(-.74,1.)]+[(-.74+.185*i,1.) for i in range(1,8)]+[(.74,1.)]+[(.74,1.-.2*i) for i in range(1,10)]+[(.74,-1.)]+[(.74-.185*i,-1.) for i in range(1,8)]+[(-.74,-1.)]+[(-.74,-1+.2*i) for i in range(1,10)]];S=Shape(P)
    m.update(p=Mat(lambda q:mix(rgb(0xFBE9BE),rgb(0xC48E4A),(sm(-.22,.0,S(q[0],q[1]))*.8+.25*fbm(q[0]*4,q[1]*4,q[2]*0))[:,None]),shine=.08,edge=.4),r=Mat(cloudy(0xE8323C,0xA8142C,4),shine=.5),k=Mat(0x3A0A14),i=Mat(0x8A5226,shine=.05),g=GOLD)
    def s(p):
        x,y,z=p;w=wv(p);b,e=skull_((x,y,w-.10),(0,.12,0),.66);return [((plate(S(x,y),w,.035,.02))*.9,'p'),(b*.9,'r'),(e,'k'),(low(box((x,y,w),(0,-.60,.035),(.46,.035,.02),.02),box((x,y,w),(0,-.76,.035),(.30,.03,.02),.02),box((x,y,w),(0,.70,.035),(.44,.04,.02),.02)),'i'),(ball(p,(0,.90,.12),.11),'g')]
    return s
# ---------------------------------------------------------------- звёздные умения героев
@item(yaw=-10,pitch=6)
def star_scatter(m):
    m.update(g=GOLD,o=candy(0xC83A04,0xFF8418,0xFFD070,.3),c=Mat(0xFFE88A,shine=.8,glow=rgb(0xFFC860)*.6),t=Mat(0xFF7A1E,shine=.4,glow=rgb(0xFF5A10)*.35));L=[-1.12,-.56,0,.56,1.12]
    def one_(p,k): r=.98 if k%2==0 else .86;return ball(p,(0,r-.36,0),.155)
    return lambda p:[(fan((p[0],p[1]+.36,p[2]),L,lambda q,k:ball(q,(0,1.16 if k==2 else 1.0,0),.17)),'o'),(fan((p[0],p[1]+.36,p[2]),L,lambda q,k:rod(q,(0,.36,0),(0,1.0 if k==2 else .84,0),.035,.10)),'t'),(ball(p,(0,-.36,.04),.30),'c'),(low(ring(p,(0,-.52,.04),.27,.06,1),rod(p,(0,-.62,.04),(0,-.98,.04),.10,.13),ring(p,(0,-.78,.04),.12,.035,1),*[horn(pair(p),[(.12,-.70,.04),(.40,-.56,.04),(.44,-.26,.04)],[.07,.075,.01],8)]),'g')]
@item(yaw=-12,pitch=5)
def star_fan(m): archery(m);return lambda p:[t for a,z in((-.50,-.10),(.50,-.10),(0,.10)) for t in scale(arrow_(mk((p[0],p[1]+.80,p[2]-z),(0,0,0),.86,a) if False else tuple(v/.86 if i!=1 else v/.86-.94 for i,v in enumerate(turn((p[0],p[1]+.84,p[2]-z),a)))),.86)]
def cycled(m,col): m['c']=col;return lambda p,R=.86:[(looped(p,R,a,a-2.35,.10,.40),'c') for a in(2.75,2.75-np.pi)]
@item(yaw=-10,pitch=6)
def star_mastery(m): c=cycled(m,SKY);w=own(m,'star','s_');return lambda p:c(p)+w(p,(0,-.02,.05),.56)
@item(yaw=-10,pitch=6)
def star_around(m): c=cycled(m,ORANGE);w=own(m,'sword','s_');return lambda p:c(p)+w((p[0],p[1],p[2]-.12),(-.02,-.03,0),.66,-.72)
@item(yaw=-10,pitch=8)
def star_legend(m):
    w=own(m,'star','s_');m.update(l=LEAF,g=GOLD);S=Shape(sweep([(0,0),(.12,.0),(.26,.0),(.38,.0)],[0,.10,.09,0]))
    def s(p):
        q=pair(p);o=[];st=horn(q,[(.05,-.94,0),(.56,-.74,0),(.86,-.22,0),(.80,.44,0),(.60,.80,0)],[.05,.05,.045,.035,.02],16);L=[]
        for a,b,t in((.52,-.76,-.1),(.78,-.44,.45),(.88,-.06,.9),(.84,.32,1.3),(.70,.64,1.75)):
            for d,z in((-.62,.04),(.62,-.02)): u=turn(q,t+d,2,(a,b,0));L.append((blade(S(u[0]-a,u[1]-b),p[2]-z,.055,.7)-.014)*.95)
        return w(p,(0,.04,.05),.60)+[(low(*L),'l'),(low(st,egg(p,(0,-.94,.05),(.13,.09,.09))),'g')]
    return s
SH=smooth([(-.78,.70),(-.38,.82),(0,1.0),(.38,.82),(.78,.70),(.80,.16),(.60,-.42),(.31,-.78),(0,-1.04),(-.31,-.78),(-.60,-.42),(-.80,.16)],4)
@item(yaw=-14,pitch=7)
def star_breaker(m):
    B=Shape(SH);Z=[(.12,1.4),(-.06,.62),(.16,.36),(-.12,.02),(.10,-.30),(-.08,-.62),(.02,-1.4)];G=lambda y:np.interp(-y,[-b for a,b in Z],[a for a,b in Z]);m.update(f=ENAMEL(0x3A80EE,0x1C4AB0),s=STEEL,c=ice(0x0C4E9E,0x5AC0FF,0xF0FBFF))
    def half(p,k):
        q=turn((p[0]-k*.13,p[1],p[2]),-k*.10,2,(0,-.9,0));x,y,z=q;d=B(x,y);g=np.maximum(-k*(x-G(y))+.02,-9)*.8;dome=.16*(1-(x/.8)**2);return np.maximum(np.maximum(abs(z-dome)-.075,d+.10)*.85,g),np.maximum(np.maximum(plate(d,z-.03,.16,.06),-(d+.15)),g)
    def s(p): a,b=half(p,-1),half(p,1);return [(low(a[0],b[0]),'f'),(low(a[1],b[1]),'s'),(low(crystal(p,(.05,.86,.15),(.02,1.12,.2),.09,4,.6),crystal(p,(.74,-.66,.1),(.96,-.84,.12),.10,4,.6),crystal(p,(-.74,-.70,.1),(-.96,-.86,.12),.09,4,.6),crystal(p,(.0,-.05,.22),(.06,.20,.34),.08,4,.6)),'c')]
    return s
@item(yaw=-14,pitch=8)
def star_grove(m):
    L=Shape(sweep([(0,0),(.26,.16),(.58,.26),(.86,.24),(1.10,.10)],[.02,.24,.32,.22,0],70));vein=lambda p:-.045*np.exp(-(abs(p[1]-.0-.0)/.03)**2);m.update(l=Mat(lambda p:mix(rgb(0x2E9A30),rgb(0x9CE858),sm(-.3,.95,p[1])[:,None]),shine=.65,edge=.7),s=Mat(cloudy(0x5CB83C,0x3A8A2C,4),shine=.4),v=Mat(0xD2FF9C,shine=.4),e=Mat(cloudy(0x8A5630,0x5A341A,5),shine=.1,rise=lambda p:.05*fbm(p[0]*9,p[1]*9,p[2]*9,3)))
    def leaf(p,a,c,k,sx): u=turn(((p[0]-c[0])*sx,p[1]-c[1],p[2]-c[2]),a);x,y,z=[v/k for v in u];d=L(x,y);bend=.16*np.sin(np.clip(x,0,1.1)*2.6);return (blade(d,z-bend,.05,.4)-.022)*k*.85,np.maximum(rod((x,y,z-bend-.05),(.05,.03,0),(.98,.17,0),.028,.008),-9)*k*.85
    def s(p): a=leaf(p,.62,(0,.04,.05),1.0,1);b=leaf(p,.52,(.0,-.06,.03),.86,-1);return [(low(a[0],b[0]),'l'),(low(a[1],b[1]),'v'),(horn(p,[(.04,-.90,0),(-.05,-.50,.02),(.0,-.08,.04),(.02,.06,.05)],[.10,.085,.075,.05],10),'s'),(np.maximum(egg(p,(.03,-.98,0),(.52,.26,.44)),-9)+.04*fbm(p[0]*6,p[1]*6,p[2]*6,2),'e')]
    return s
@item(yaw=-12,pitch=6)
def star_reaper(m):
    B=Shape(sweep([(.30,.80),(-.04,.84),(-.42,.66),(-.74,.34),(-.94,-.06)],[.13,.17,.15,.10,0],80));at=((.52,-.50,.30),.50);so=soul_(m,'o_',at);m.update(s=STEEL,w=WOOD(0x9A6236,0x5A341A,1),g=GOLD)
    return lambda p:[(blade(B(p[0],p[1]),p[2],.075,.5),'s'),(rod(turn(p,-.20,2,(.30,.8,0)),(.30,-1.0,0),(.30,.92,0),.08,.075),'w'),(low(box(turn(p,-.20,2,(.30,.8,0)),(.30,.78,0),(.13,.19,.13),.04),ring(turn(p,-.20,2,(.30,.8,0)),(.30,-.20,0),.09,.035,1),ball(turn(p,-.20,2,(.30,.8,0)),(.30,-1.0,0),.11)),'g')]+scale(so(mk(p,*at)),at[1])
@item(yaw=-14,pitch=6)
def star_discs(m):
    S=Shape([(R*np.cos(t),R*np.sin(t)) for k in range(5) for t,R in((k*2*np.pi/5,.50),(k*2*np.pi/5+.42,.56),(k*2*np.pi/5+.80,1.0),(k*2*np.pi/5+.98,.62))]);m.update(s=STEEL,g=GOLD,r=gem(0x2A9AF8));L=[((-.44,.42,-.10),.56,.2),((.50,.20,.0),.56,.9),((-.06,-.46,.14),.60,.55)]
    def one_(p,c,k,a): x,y,z=mk(p,c,k,a);d=S(x,y);r=np.sqrt(x*x+y*y);return [(np.maximum(blade(d,z,.08,.42),.36-r)*k,'s'),(ring((x,y,z),(0,0,0),.46,.13)*k,'g')]
    return lambda p:[t for a in L for t in one_(p,*a)]
@item(yaw=-14,pitch=6)
def star_swift(m):
    S=Shape([(.40,1.02),(-.34,-.06),(.08,-.06),(-.22,-1.02),(.80,.26),(.34,.26),(.86,1.02)]);m.update(y=YELL,b=SKY);return lambda p:[(blade(S(p[0]-.08,p[1])+.02,p[2],.24,.9)-.03,'y'),(low(*[rod(p,(a,h,0),(b,h,0),.075,.035) for a,b,h in((-.34,-.92,.40),(-.46,-1.10,.0),(-.40,-.86,-.40))]),'b')]
@item(yaw=-16,pitch=8)
def star_rock(m):
    B=Shape(SH);R=np.random.RandomState(9);P=np.array([(a+.16*R.randn(),b+.13*R.randn()) for a in(-.6,-.1,.42) for b in(-.72,-.25,.2,.68)])
    def cell(p): d=np.stack([np.sqrt((p[0]-a)**2+(p[1]-b)**2) for a,b in P]);o=np.sort(d,0);return o[1]-o[0],np.argmin(d,0)
    m.update(s=Mat(lambda p:mix(rgb(0x868CA4),rgb(0xCDD2DE),((cell(p)[1]*.37)%1*.7+.3*fbm(p[0]*5,p[1]*5,p[2]*5))[:,None])*sm(0,.05,cell(p)[0])[:,None]**.5,shine=.15,rise=lambda p:.05*sm(0,.12,cell(p)[0])+.05*fbm(p[0]*6,p[1]*6,p[2]*6,3),edge=1.),f=Mat(cloudy(0x747A94,0x565A74,4),shine=.2,rise=stony(.8),edge=1.),m=Mat(cloudy(0x8ED84A,0x4C9A2E,5),shine=.2,rise=lambda p:.05*fbm(p[0]*14,p[1]*14,p[2]*14,2)))
    def s(p): x,y,z=p;d=B(x,y);dome=.18*(1-(x/.85)**2);mo=low(egg(p,(-.62,.60,.18),(.24,.15,.14)),egg(p,(-.40,.74,.17),(.16,.11,.12)),egg(p,(.56,-.40,.18),(.17,.13,.12)))+.05*fbm(x*8,y*8,z*8,2)-.02;return [(np.maximum(abs(z-dome)-.09-.03*sm(0,.09,cell(p)[0]),d+.08)*.75,'s'),(np.maximum(plate(d,z-.03,.17,.07),-(d+.16)),'f'),(mo,'m')]
    return s
@item(yaw=-12,pitch=8)
def star_fortune(m):
    m.update(l=Mat(lambda p:mix(rgb(0x1E8A2C),rgb(0x84E04C),sm(.10,.80,np.sqrt(p[0]**2+p[1]**2))[:,None]),shine=.8,edge=.7),g=GOLD,s=Mat(cloudy(0x5CB83C,0x2E7A28,4),shine=.4),v=Mat(0xC8F88C,shine=.4))
    def s(p):
        q,k=around((p[0],p[1]-.10,p[2]),4,np.pi/4);u=(q[1],q[0]-.52,p[2]-.06*np.clip(q[0],0,1)-.0);h=(heart_((u[0],u[1],u[2]*1.7),(0,0,0),.47))*.8;v=rod((u[0],u[1],u[2]),(0,-.36,.19),(0,.10,.215),.022,.010);return [(h,'l'),(v,'v'),(egg(p,(0,.10,.20),(.13,.13,.10)),'g'),(horn(p,[(.02,.02,-.02),(.10,-.50,-.02),(.38,-.98,.02)],[.05,.065,.085],9),'s')]
    return s
@item(yaw=-14,pitch=8)
def star_cold(m):
    m.update(i=ice(0x1A78D8,0x66CCFF,0xFFFFFF),c=ice(0x3AA0F0,0xB4ECFF,0xFFFFFF),g=STEEL)
    def s(p):
        q,k=around(p,6,np.pi/2);w=(q[1],q[0],q[2]);u=pair(w);return [(low(crystal(w,(0,.10,0),(0,1.02,0),.085,4,.22,np.pi/4,0),crystal(u,(.0,.50,0),(.30,.82,0),.062,4,.35,np.pi/4,0),crystal(u,(.0,.30,0),(.20,.50,0),.052,4,.35,np.pi/4,0)),'i'),(np.maximum(blade(Shape6(p[0],p[1]),p[2],.20,.9),-9)-.01,'c')]
    return s
Shape6=Shape(hexa(.27,0))
@item(yaw=-14,pitch=6)
def star_chain(m):
    O=[(-.72,.68,0),(.02,-.02,.12),(.72,-.72,0)];m.update(o=VIOLET,b=candy(0x1E8AE8,0x74E4FF,0xFFFFFF,.4),g=GOLD);m['b'].glow=rgb(0x38C0FF)*.25;Z=[Shape([(a+e*.62-n*.10,b-e*.62-n*.10) for a,b in((0,0),) for e,n in((.10,0),(.42,.9),(.40,.1),(.92,0),(.58,-.9),(.60,-.1))]) for _ in(0,)]
    def bolt(p,a): return low(*[rod(p,u,v,r,t) for u,v,r,t in(((a[0],a[1],0),(a[0]+.40,a[1]-.20,.06),.05,.075),((a[0]+.40,a[1]-.20,.06),(a[0]+.30,a[1]-.46,.06),.075,.075),((a[0]+.30,a[1]-.46,.06),(a[0]+.72,a[1]-.70,.0),.075,.05))])
    return lambda p:[(low(*[ball(p,c,.27) for c in O]),'o'),(low(bolt(p,(-.70,.68)),bolt(p,(.02,-.02))),'b'),(low(*[ring(turn(p,.6*i,1,c),c,.285,.032,1) for i,c in enumerate(O)]),'g')]
@item(yaw=-14,pitch=5)
def star_hunter(m):
    m.update(b=BONE,h=Mat(lambda p:mix(rgb(0xE8CE9A),rgb(0x5E4030),sm(.62,.98,np.sqrt(p[0]**2+p[1]**2))[:,None]),shine=.4,rise=lambda p:.02*fbm(p[0]*9,p[1]*9,p[2]*9,2)),e=Mat(0xE81A0A,shine=.8,glow=rgb(0xF02408)*.55))
    def s(p): b,e=skull_(p,(0,-.22,0),.86);return [(b,'b'),(e,'e'),(horn(pair(p),[(.36,.10,.0),(.70,.16,.02),(.94,.46,.04),(.86,.94,.10)],[.19,.18,.12,.01],16),'h')]
    return s
@item(yaw=-16,pitch=6)
def star_pierce(m):
    m.update(w=WOOD(0x9A6236,0x5A341A,1),i=ice(0x0C4E9E,0x34AEEE,0xD4F6FF),g=GOLD,r=RED)
    def s(p): q=turn(p,-.785);u=turn(q,.0);t=lambda h,R:ring(turn(q,.50,0,(0,h,0)),(0,h,0),R,.058,1);return [(rod(q,(0,-1.25,0),(0,.62,0),.065),'w'),(crystal(q,(0,.52,0),(0,1.24,0),.24,4,.78,np.pi/4,.4),'i'),(low(ring(q,(0,.54,0),.10,.055,1),ring(q,(0,.42,0),.08,.04,1),ball(q,(0,-1.24,0),.11)),'g'),(low(t(-.02,.34),t(-.52,.42)),'r')]
    return s
@item(yaw=-10,pitch=6)
def star_eye(m):
    archery(m);m.update(f=Mat(lambda p:np.where((np.floor(np.sqrt((p[0]+.10)**2+(p[1]+.08)**2)/.205)%2==0)[:,None],rgb(0xF0323A),rgb(0xFFF4DE)),shine=.5,edge=.4),b=WOOD(0x9A6236,0x5A341A,0))
    def s(p):
        c=(-.10,-.08,0);k=.62;Y=-np.array([.60,.52,.60]);Y/=np.linalg.norm(Y);X_=np.cross(Y,[0,0,1.]);X_/=np.linalg.norm(X_);Z_=np.cross(X_,Y);d=(p[0]+.10,p[1]+.08,p[2]-.06);o=lambda V:sum(d[i]*V[i] for i in range(3))/k;r=np.sqrt((p[0]+.10)**2+(p[1]+.08)**2);return [(tube(p,c,.86,.10,2,.05)+.018*sm(.03,.0,abs((r/.205)%1-.0)*.205),'f'),(ring(p,(-.10,-.08,0),.86,.10),'gold'),(tube(p,(-.10,-.08,-.12),.80,.06,2),'b')]+scale(arrow_((o(X_),o(Y)+1.16,o(Z_))),k)
    return s
@item(yaw=-12,pitch=6)
def star_wind(m):
    m.update(w=candy(0x6FA8E8,0xD8EEFF,0xFFFFFF,.5),t=candy(0x0C8E9A,0x3CE0D0,0xDCFFF6,.5));spir=lambda x0,x1,y,R,s,z:[(x0,y,z),((x0+x1)/2,y,z)]+[(x1+R_*np.sin(a),y+s*(R-R_*np.cos(a)) ,z+.0) for a,R_ in((0,R),(.8,R),(1.57,R),(2.4,R),(3.14,R*.98),(3.9,R*.9),(4.7,R*.72),(5.4,R*.58))]
    H=[(spir(-1.0,.30,.34,.30,1,-.06),'w'),(spir(-.92,.66,.0,.27,1,.10) ,'t'),(spir(-1.0,.14,-.34,.29,-1,-.02),'w')]
    return lambda p:[(horn(p,P,[.03,.085]+[.105]*6+[.085,.02][:2],34),n) for P,n in H]
# ---------------------------------------------------------------- карты VIP: рама, эмаль, корона и тёмная табличка под надпись
def card(rim,a,b,stud):
    def f(m):
        jewels(m);rays=lambda p:mix(rgb(a),rgb(b),(.25+.55*(np.sin(np.arctan2(p[0],p[1]-.18)*14)>0)*sm(1.0,.1,np.sqrt(p[0]**2+(p[1]-.18)**2)))[:,None]);m.update(f=rim,e=Mat(rays,shine=.8,edge=.3),k=Mat(cloudy(0x3A3E58,0x23263A,3),shine=.5),s=gem(stud))
        def s(p):
            q=(abs(p[0]),abs(p[1]),p[2]);fr=cut(box(p,(0,0,0),(.78,1.08,.12),.12),box(p,(0,0,.14),(.63,.93,.14),.06));return [(fr,'f'),(box(p,(0,0,.0),(.66,.96,.07),.04),'e'),(egg(q,(.68,.98,.13),(.10,.10,.09)),'s'),(ring(q,(.68,.98,.11),.105,.032),'f'),(cut(box(p,(0,-.58,.06),(.56,.25,.08),.07),box(p,(0,-.58,.16),(.49,.18,.05),.05)),'f'),(box(p,(0,-.58,.06),(.52,.21,.06),.05),'k')]+crown((p[0],p[1],p[2]*1.25),(0,.26,.30),.50,6,True)
        return s
    return f
CV_=dict(yaw=-9,pitch=5)
for i,(r,a,b,c) in enumerate(((STEEL,0x5A6484,0x8A96B8,0x3AA0FF),(BRONZE,0x8A4420,0xC87038,0xFF8A24),(STEEL,0x1C50C0,0x4A92FF,0x2AC0FF),(GOLD,0xC04808,0xFF9A30,0xF0302A),(GOLD,0x5A20B8,0xA864FF,0xF0307A))): A.ITEMS[f'pack_vip_card{i}']=(card(r,a,b,c),CV_)
for n_,(f_,v_) in list(A.ITEMS.items()): A.ITEMS[n_]=(f_,dict(v_,px=224 if n_.startswith('pack_') else 160))
A.GEAR.clear()
if __name__=='__main__': A.run()
