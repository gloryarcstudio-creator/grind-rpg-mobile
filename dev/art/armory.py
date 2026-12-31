"""Значки снаряжения и сундуков: каждая вещь вылеплена формулами и снята в печи kiln.py.
armory.py [ПАПКА] [имя ...] — gear_* и chest*, без имён все; по умолчанию кладёт в значки игры."""
import sys,os
from multiprocessing import Pool
import numpy as np
from kiln import *
OUT='../UnityProject/Assets/Resources/Icons';ITEMS={}
def item(**view):
    def d(f): ITEMS[f.__name__]=(f,view);return f
    return d
low=lambda *a:np.minimum.reduce(a)
pair=lambda p:(abs(p[0]),p[1],p[2]) # левая и правая половины одинаковы
def around(p,n,off=0.,i=0,j=1):
    """n одинаковых вещей по кругу: поворачивает точку в сектор ближайшей"""
    a=np.arctan2(p[j],p[i]);k=np.round((a-off)/(2*np.pi/n));w=off+k*2*np.pi/n;q=list(p);q[i]=p[i]*np.cos(w)+p[j]*np.sin(w);q[j]=-p[i]*np.sin(w)+p[j]*np.cos(w);return tuple(q),(k%n).astype(int)
SIDE=dict(yaw=-24,pitch=0,roll=-45);FRONT=dict(yaw=-20,pitch=10);HEAD=dict(yaw=-22,pitch=11)
LEATHER=Mat(cloudy(0xB4602C,0x7E3A18,3),shine=.35,rise=lambda p:.02*fbm(p[0]*12,p[1]*12,p[2]*12,3));VOID=Mat(0x120E1A,shine=.05,edge=0.)
MINT=Mat(0x1A7A58,shine=.6,glow=rgb(0x38F0A8)*.75)
# ================================================================ оружие: лезвие вдоль y, рукоять внизу
@item(**SIDE)
def sword(m):
    B=Shape([(-.25,-.5),(-.28,.50),(-.31,.68),(-.25,.90),(0,1.24),(.25,.90),(.31,.68),(.28,.50),(.25,-.5)]);m.update(steel=STEEL,gold=GOLD,gem=gem(0xFF7A1E),grip=wrap(0xB04A2E,0x4A1712,9))
    def s(p):
        x,y,z=p;d=B(x,y);v=np.clip((.84-y)/.5,0,1);b=cut(blade(d,z,.095,.58),np.maximum(abs(x)-.052*v,abs(abs(z)-.102)-.03));q=pair(p)
        guard=low(rod(q,(.10,-.47,0),(.48,-.43,0),.105,.075),rod(q,(.48,-.43,0),(.58,-.29,0),.075,.095));core=box(turn(p,np.pi/4,2,(0,-.47,0)),(0,-.47,0),(.135,.135,.125),.03);pom=blend(ball(p,(0,-1.17,0),.135),tube(p,(0,-1.05,0),.09,.03,1),.03)
        return [(b,'steel'),(low(np.maximum(np.maximum(abs(x)-.040*v,abs(z)-.074),abs(y-.17)-.67),guard,core,ring(p,(0,-.47,.125),.092,.026),ring(p,(0,-.57,0),.085,.03,1),pom,ring(p,(0,-1.17,.12),.062,.02)),'gold'),(low(egg(p,(0,-.47,.13),(.085,.085,.06)),egg(p,(0,-1.17,.125),(.055,.055,.035))),'gem'),(rod(p,(0,-1.04,0),(0,-.52,0),.08,.085),'grip')]
    return s
@item(**SIDE)
def cleaver(m):
    B=Shape(smooth([(-.17,-.55),(-.21,-.1),(-.24,.45),(-.25,.98),(-.16,1.20),(.06,1.24),(.27,1.02),(.36,.62),(.33,.15),(.20,-.25),(.17,-.55)],6));m.update(steel=Mat(cloudy(0x9CACC6,0x6A7A98,2.5),metal=True,rise=hammered(1.6),rough=.36),dark=DARK,bone=BONE,gold=BRONZE,grip=wrap(0xE8CFA0,0x7A5530,9),fur=fur(0x9A5C2E,0x40220E,30),wood=Mat(0x4A3024,shine=.5))
    def s(p):
        x,y,z=p;b=blade(B(x,y),z,.085,.55);spine=np.maximum(B(x,y)+.012,np.maximum(x+.10,abs(z)-.10));claw=low(*[rod((x,y,abs(z)),(-.05,h,.095),(.20,h+.17,.075),.034,.016) for h in(.16,.36,.56)]);b=cut(b,claw);t=low(*[thorn(p,(-.18,h,0),(-.46,h+.13,0),.10) for h in(.02,.32,.62,.92)])
        return [(b,'steel'),(spine,'dark'),(low(*[rod(p,(-.05,h,0),(.19,h+.16,0),.074,.050) for h in(.16,.36,.56)]),'gold'),(t,'bone'),(low(*[ball(p,(-.165,h,.10),.032) for h in(-.15,.17,.47,.77)]),'gold'),(low(box(p,(0,-.52,0),(.36,.085,.11),.05),ring(p,(0,-1.0,0),.085,.03,1)),'dark'),(low(egg(pair(p),(.24,-.50,.0),(.20,.15,.17)),egg(p,(0,-.44,0),(.24,.13,.16)))+.0,'fur'),(low(thorn(pair(p),(.34,-.52,0),(.56,-.36,0),.075),thorn(pair(p),(.05,-1.14,.04),(.14,-1.36,.06),.05)),'bone'),(ball(p,(0,-1.12,0),.125),'wood'),(rod(p,(0,-1.04,0),(0,-.55,0),.082),'grip')]
    return s
@item(**SIDE)
def icicle(m):
    m.update(ice=ice(),deep=ice(0x0A2E8A,0x2A7AE8,0xBCE4FF),steel=STEEL,grip=wrap(0x2E4E9E,0x101E48,9))
    def s(p):
        q=pair(p);main=crystal((p[0],p[1],p[2]*1.9),(0,-.45,0),(0,1.32,0),.27,6,.30,0,.10)/1.5;sh=low(crystal(p,(-.12,-.1,0),(-.40,.46,-.02),.12,5,.5,.3),crystal(p,(.12,.06,.0),(.42,.66,-.03),.13,5,.5,.1),crystal(p,(-.12,.35,0),(-.31,.88,-.02),.095,5,.5,.7))
        return [(main,'ice'),(sh,'ice'),(low(crystal(q,(.06,-.48,0),(.66,-.34,0),.13,6,.5,.2),crystal(q,(.05,-.5,.02),(.38,-.80,.0),.09,5,.6)),'deep'),(low(egg(p,(0,-.49,0),(.20,.14,.17)),ring(p,(0,-.62,0),.085,.03,1),ring(p,(0,-1.02,0),.085,.03,1)),'steel'),(crystal(p,(0,-.47,.10),(0,-.47,.26),.10,6,.4),'deep'),(crystal(p,(0,-1.0,0),(0,-1.40,0),.13,6,.55),'ice'),(rod(p,(0,-1.04,0),(0,-.55,0),.082),'grip')]
    return s
@item(**SIDE)
def sun(m):
    C=[(0,-.55),(-.07,-.1),(-.07,.35),(.05,.85),(.36,1.28)];B=Shape(sweep(C,[.13,.17,.22,.20,0]));G=Shape(sweep([(-.10,-.55),(-.19,-.1),(-.22,.35),(-.10,.88),(.33,1.27)],[.035,.06,.065,.055,0]));T=Shape(sweep([(-.01,-.35),(-.08,0),(-.09,.35),(.0,.72),(.12,.95)],[.02,.055,.062,.05,0]))
    m.update(steel=Mat(cloudy(0xBEBAC6,0x9A98AC,2.5),metal=True,rise=hammered(1.3),rough=.36),gold=GOLD,sea=Mat(0x12B8AC,shine=.9,edge=.7),gem=gem(0xFF3A2A),grip=wrap(0xC22E38,0x50101C,9))
    def s(p):
        x,y,z=p;q,_=around(p,10,.0);r=low(rod(q,(.10,0,0),(.27,0,0),.05,.01));g=(x,y+.52,z);q,k=around(g,12,.13);ray=thorn(q,(.12,0,0),(.33,0,0),.07)
        return [(cut(blade(B(x,y),z,.07,.5),np.maximum(T(x,y),abs(abs(z)-.07)-.025)),'steel'),(plate(G(x,y),z,.095,.03),'gold'),(plate(T(x,y),z,.076,.01),'sea'),(low(ray,egg(g,(0,0,0),(.19,.19,.13)),ring(g,(0,0,.10),.11,.03),ring(p,(0,-.70,0),.085,.03,1),ring(p,(0,-1.02,0),.085,.03,1),blend(ball(p,(0,-1.15,0),.12),thorn(p,(0,-1.2,0),(0,-1.40,0),.09),.05)),'gold'),(low(egg(g,(0,0,.12),(.095,.095,.07)),egg(p,(0,-1.15,.10),(.06,.06,.045))),'gem'),(rod(p,(0,-1.04,0),(0,-.55,0),.08),'grip')]
    return s
@item(**SIDE)
def fang(m):
    P=sweep([(0,-.5),(.02,0),(-.02,.5),(.03,.95),(.16,1.34)],[.17,.21,.22,.17,0],44);P[:44:5]+=(-.075,.03);B=Shape(P);W=Shape([(.08,-.62),(.34,-.52),(.44,-.60),(.52,-.42),(.68,-.40),(.66,-.20),(.86,-.02),(.54,-.10),(.30,-.24),(.08,-.34)])
    def hot(p): d=-B(p[0],p[1]);return rgb(0xFF5A10)*sm(.11,.0,d)[:,None]*.75+rgb(0xFFC040)*sm(.045,.0,d)[:,None]*.5
    m.update(steel=Mat(lambda p:mix(rgb(0xE84A1E),rgb(0x8A2430),sm(.02,.17,-B(p[0],p[1]))[:,None]),metal=True,rise=hammered(1.6),rough=.25,glow=hot),skin=Mat(lambda p:mix(rgb(0xD2401E),rgb(0xFF9A34),sm(.1,.7,p[0]*0+abs(p[0]))[:,None]),shine=.35,rise=lambda p:.03*fbm(p[0]*9,p[1]*9,p[2]*9,2)),bone=BONE,red=Mat(0x9A2028,metal=True,rise=hammered(),rough=.3),gold=GOLD,eye=Mat(0xFFC21E,shine=1.,glow=rgb(0xFFA010)*.35),slit=VOID,grip=wrap(0x7E1C26,0x2C0A12,9))
    def s(p):
        x,y,z=p;q=pair(p);rib=low(rod(q,(.08,-.42,.0),(.86,-.02,0),.055,.022),rod(q,(.10,-.46,0),(.68,-.40,0),.04,.018),rod(q,(.10,-.50,0),(.44,-.60,0),.04,.018))
        return [(blade(B(x,y),z,.085,.5),'steel'),(np.maximum(np.maximum(abs(x-.01)-.045,abs(z)-.105),np.maximum(y-.62,-y-.5))+.004,'gold'),(plate(W(abs(x),y),z,.026,.015),'skin'),(low(rib,egg(p,(0,-.46,0),(.20,.18,.16)),ring(p,(0,-.64,0),.085,.03,1),ring(p,(0,-1.02,0),.085,.032,1)),'red'),(low(thorn(q,(.85,-.03,0),(.97,.16,0),.04),thorn(q,(.10,-1.08,0),(.13,-1.42,.02),.055),thorn((x,y,abs(z)),(0,-1.08,.10),(0,-1.42,.13),.055)),'bone'),(egg(p,(0,-.46,.13),(.10,.12,.06)),'eye'),(egg(p,(0,-.46,.185),(.022,.085,.02)),'slit'),(ball(p,(0,-1.20,0),.105),'eye'),(rod(p,(0,-1.06,0),(0,-.58,0),.082),'grip')]
    return s
@item(yaw=-22,pitch=0,roll=-38)
def sickle(m,C=[(-.10,.52),(.16,.80),(.55,.84),(.88,.56),(.98,.14),(.84,-.26)],W=(.10,.17,.19,.17,.11,0),I=[(.10,.60),(.33,.62),(.58,.60),(.76,.42),(.84,.10),(.80,-.20)],T=(((.10,.90),(-.02,1.16)),((.46,1.0),(.50,1.27)),((.86,.84),(1.06,1.04)))):
    B=Shape(sweep(C,W,70));E=Shape(sweep(I,[0,.045]+[.06]*(len(I)-4)+[.045,0],70))
    edge=lambda p:rgb(0x46FFC0)*(sm(.05,.0,E(p[0],p[1]))*.55)[:,None]
    m.update(steel=Mat(lambda p:mix(rgb(0x9A62F0),rgb(0x8CF4DC),sm(.05,.0,E(p[0],p[1]))[:,None]),metal=True,rise=hammered(1.2),rough=.22,glow=edge),bone=BONE,mint=MINT,void=VOID,gold=Mat(0xB8A8D8,metal=True,rise=hammered(),rough=.25),gem=gem(0x9A3CF0),grip=wrap(0x6A3CA8,0x24103E,7))
    def s(p):
        x,y,z=p;q=pair(p);sk=(q[0],p[1],p[2]);skull=blend(egg(p,(0,.56,.05),(.21,.20,.21)),box(p,(0,.38,.10),(.11,.10,.11),.05),.06);eyes=egg(q,(.085,.53,.23),(.062,.07,.07));skull=cut(skull,low(eyes,egg(p,(0,.44,.24),(.025,.04,.05))))
        return [(blade(B(x,y),z,.075,.5),'steel'),(low(*[thorn(p,(*a,0),(*b,0),.08) for a,b in T]),'bone'),(skull,'bone'),(egg(q,(.085,.53,.19),(.045,.05,.05)),'mint'),(low(*[rod(p,(h,.33,.19),(h,.27,.19),.024) for h in(-.07,-.023,.023,.07)]),'bone'),(low(rod(p,(0,.36,0),(0,.24,0),.10),ring(p,(0,.16,0),.075,.035,1),ring(p,(0,-.98,0),.08,.035,1),ring(p,(0,-.40,0),.075,.028,1)),'gold'),(crystal(p,(0,-1.0,0),(0,-1.36,0),.12,6,.55),'gem'),(rod(p,(0,-1.02,0),(0,.36,0),.07),'grip')]
    return s
# ================================================================ шлемы
def rows(p,k): h,g=scaly(np.arctan2(p[0],p[2])*.75,p[1],k);return h,g
def scale_mat(a,b,k,flat=False,shine=.5,metal=False):
    f=(lambda p:scaly(p[0],p[1],k)) if flat else (lambda p:rows(p,k));A,B=rgb(a),rgb(b);return Mat(lambda p:mix(A,B,sm(.35,1.,f(p)[1])[:,None])*(.88+.24*noise(p[0]*3,p[1]*3,p[2]*3))[:,None],shine=shine,rise=lambda p:.030*f(p)[0],metal=metal,edge=.35)
@item(**HEAD)
def cap(m):
    m.update(hide=LEATHER,steel=STEEL,gold=GOLD,bone=BONE,red=Mat(lambda p:mix(rgb(0xF0342A),rgb(0x8E1020),sm(.35,.7,fbm(p[0]*3,p[1]*22,p[2]*22,2))[:,None]),shine=.25,rise=lambda p:.05*fbm(p[0]*6,p[1]*26,p[2]*26,2)),lam=scale_mat(0xC87434,0x6A3014,6.5,shine=.3),void=VOID)
    def s(p):
        x,y,z=p;dome=np.maximum(egg(p,(0,.02,0),(.66,.74,.72)),-y);shell=egg(p,(0,.02,0),(.70,.785,.76));bands=np.maximum(shell,np.minimum(abs(x),abs(z))-.085);bands=np.maximum(bands,-y);r=np.sqrt((x/.70)**2+(z/.76)**2)-1;brim=np.maximum(abs(r)*.70-.045,abs(y)-.115);brim=np.maximum(brim,-.2-0*x)-.012
        q,k=around((x/.70,z/.76,y),14,.22);riv=ball((q[0],q[1],q[2]),(1.075,0,0),.058)*.7;neck=np.maximum(np.maximum(abs(np.sqrt((x/.70)**2+(z/.74)**2)-1.)*.7-.04,abs(y+.36)-.30),z-.30-.25*(y+.1))
        pl=low(*[rod(p,(.02*k,.92,-.02),(.10*(-1)**k,1.30+.22*np.sin(t*2.6+.5)-.70*t**1.6,.12-1.0*t),.10,.075+.05*(k%2)) for k,t in enumerate(np.linspace(0,1,9))])
        return [(dome,'hide'),(low(bands,tube(p,(0,.82,0),.15,.06,1)),'steel'),(brim,'steel'),(low(riv,ball(p,(0,.90,0),.10)),'gold'),(pl,'red'),(neck,'lam'),(blend(egg(pair(p),(.66,-.40,.20),(.075,.30,.22)),egg(pair(p),(.66,-.20,.12),(.07,.2,.26)),.05),'hide'),(low(*[thorn(p,(h,-.10,.74*np.sqrt(1-(h/.72)**2)),(h*1.02,-.32+.10*abs(h),.76*np.sqrt(1-(h/.72)**2)),.062) for h in(-.42,-.21,0,.21,.42)]),'bone'),(np.maximum(np.maximum((np.sqrt((x/.66)**2+(z/.70)**2)-1)*.66,abs(y+.24)-.28),z-.02),'void')]
    return s
@item(**dict(HEAD,yaw=-13,pitch=4))
def bearhood(m):
    m.update(fur=fur(0xBC7238,0x5E3016,26,.085),pale=fur(0xF0CE9C,0xB08250,34,.045),nose=Mat(0x241A20,shine=.9),eye=Mat(0xFFB81E,shine=1.,glow=rgb(0xFF9A10)*.25),void=VOID,bone=BONE,gum=Mat(0x6A1C22,shine=.4))
    def s(p):
        x,y,z=p;q=pair(p);n=.06*fbm(x*11,y*2.4,z*11,2)-.03
        head=blend(egg(p,(0,.12,0),(.70,.62,.60)),egg(q,(.42,-.20,.18),(.32,.34,.34)),.12);head=blend(head,egg(q,(.24,.34,.42),(.24,.12,.18)),.06);ear=cut(egg(q,(.52,.64,-.04),(.23,.23,.14)),egg(q,(.53,.64,.12),(.13,.13,.10)));head=blend(head,ear,.05)
        drape=low(egg(q,(.50,-.62,.02),(.27,.46,.34)),egg(p,(0,-.45,-.22),(.60,.60,.34)));tail=low(*[thorn(q,(h,-.80,g),(h*1.06,-1.18,g+.03),.13) for h,g in((.38,.16),(.56,.12),(.70,-.02))]);fur_=blend(low(blend(head,drape,.08)),tail,.05)+n
        muz=blend(egg(p,(0,-.06,.62),(.30,.23,.30)),egg(q,(.13,-.16,.72),(.17,.13,.17)),.05)+n*.6
        mouth=np.maximum(egg(p,(0,-.40,.42),(.33,.26,.26)),y+.20)
        return [(cut(fur_,egg(p,(0,-.46,.52),(.33,.30,.34))),'fur'),(low(muz,egg(q,(.53,.64,.03),(.13,.13,.05))),'pale'),(low(egg(p,(0,.07,.90),(.13,.09,.08)),rod(p,(0,.0,.93),(0,-.17,.88),.014)),'nose'),(egg(q,(.25,.17,.555),(.085,.075,.06)),'eye'),(egg(q,(.245,.168,.60),(.03,.055,.03)),'nose'),(low(thorn(q,(.20,-.24,.74),(.21,-.52,.76),.062),thorn(q,(.09,-.26,.80),(.09,-.38,.82),.036)),'bone'),(egg(p,(0,-.24,.60),(.24,.05,.20)),'gum'),(egg(p,(0,-.46,.20),(.34,.30,.28)),'void'),(egg(q,(.27,.305,.55),(.17,.06,.09)),'fur')]
    return s
def band(p,y,h,R=.64,w=.045): x,Y,z=p;return np.maximum(abs(np.sqrt(x*x+z*z)-R)-w,abs(Y-y)-h)-.012
@item(**dict(HEAD,yaw=-14,pitch=15))
def icecrown(m):
    m.update(ice=ice(),deep=ice(0x0A2E8A,0x2A7AE8,0xBCE4FF),steel=Mat(0x5C8CE0,metal=True,rise=hammered(),rough=.22),trim=Mat(0xE4EEFA,metal=True,rough=.2),frost=Mat(0xEAF8FF,shine=.6))
    H=[1.18,.72,.92,.56,.70,.50,.62,.50,.70,.56,.92,.72]
    def s(p):
        x,y,z=p;cr=[]
        for k,h in enumerate(H):
            a=np.pi/2-k*np.pi/6;c,s_=np.cos(a),np.sin(a);r=.150 if k%2==0 else .10;cr.append(crystal(p,(.62*c,-.27,.62*s_),((.62+.16*h)*c,-.32+h*1.1,(.62+.16*h)*s_),r,6,.42,k*.7,.05))
        q,k=around((x,z,y),12,np.pi/2);bead=ball(q,(.70,0,-.36),.045);d=[crystal(p,(.66*np.cos(a),-.36,.66*np.sin(a)),(.80*np.cos(a),-.36,.80*np.sin(a)),.12,4,.6,0) for a in(np.pi/2,np.pi/2-1.05,np.pi/2+1.05)]
        drop=low(*[crystal(p,(.66*np.cos(a),-.52,.66*np.sin(a)),(.66*np.cos(a),-.52-l,.66*np.sin(a)),.055,5,.6) for a,l in((np.pi/2-.52,.24),(np.pi/2+.52,.24),(np.pi/2-1.4,.30),(np.pi/2+1.4,.30))])
        return [(low(*cr),'ice'),(band(p,-.36,.13),'steel'),(low(ring(p,(0,-.22,0),.66,.038,1),ring(p,(0,-.50,0),.66,.038,1)),'trim'),(low(*d),'deep'),(drop,'ice')]
    return s
@item(**dict(HEAD,yaw=-14,pitch=12))
def sandcrown(m):
    def stripe(p): a=.5+.5*np.sign(np.sin(p[1]*20+.6*np.sin(np.arctan2(p[0],p[2])*2)));return mix(rgb(0x16B4AC),rgb(0xFFF0C8),a[:,None])
    m.update(gold=GOLD,cloth=Mat(stripe,shine=.15,rise=lambda p:.02*fbm(p[0]*8,p[1]*8,p[2]*8,2)+.012*np.abs(np.sin(p[1]*20+.6*np.sin(np.arctan2(p[0],p[2])*2)))),sea=Mat(0x12B8AC,shine=.9),red=gem(0xF0302A),sun=gem(0xFF8A1E),bone=BONE)
    def s(p):
        x,y,z=p;q=pair(p);sp=low(*[thorn(p,(.62*np.cos(a),-.06,.62*np.sin(a)),(.72*np.cos(a),.44+.10*(k%2),.72*np.sin(a)),.105) for k,a in enumerate(np.linspace(0,2*np.pi,15)[:-1])]);h=horn(q,[(.60,-.10,.05),(.86,.10,.05),(.98,.50,.03),(.86,.96,0)],[.16,.15,.10,.004],10)
        g,k=around((x,y-.34,z),12,np.pi/2);ray=thorn((g[0],g[1],g[2]),(.16,0,.70),(.33,0,.72),.05);lap=np.maximum(box(q,(.60,-.62,.16),(.15,.42,.05),.04),-1.2-0*x)
        b,_=around((x,z,y),10,np.pi/2);st=box((b[0],b[1],b[2]),(.70,0,-.22),(.035,.075,.075),.02)
        return [(low(band(p,-.22,.15),ring(p,(0,-.06,0),.66,.04,1),ring(p,(0,-.38,0),.66,.04,1),sp,ray,tube(p,(0,.34,.70),.19,.05,2,.03),ring(p,(0,.34,.755),.145,.028)),'gold'),(h,'gold'),(low(np.maximum(egg(p,(0,-.1,-.04),(.60,.62,.60)),-y-.2),lap),'cloth'),(egg(p,(0,.34,.75),(.12,.12,.075)),'sun'),(np.where(_%2==0,st,9),'red'),(np.where(_%2==1,st,9),'sea'),(low(box(q,(.60,-1.03,.16),(.165,.035,.06),.02)),'gold')]
    return s
@item(**dict(HEAD,yaw=-18,pitch=5))
def wyrmhelm(m):
    Fi=Shape([(0,0),(.16,.34),(.22,.22),(.42,.36),(.40,.16),(.60,.10),(.42,-.06),(.46,-.26),(.24,-.16),(.12,-.24)])
    m.update(red=scale_mat(0xF03A22,0x8E1418,7.),plate=Mat(cloudy(0xC02420,0x8A1018,4),shine=.55,rise=lambda p:.02*fbm(p[0]*8,p[1]*8,p[2]*8,2)),gold=GOLD,bone=BONE,eye=Mat(0xFFC21E,shine=1.,glow=rgb(0xFFA010)*.45),void=VOID,skin=Mat(lambda p:mix(rgb(0xE2521E),rgb(0xFFB040),sm(.6,1.1,abs(p[0]))[:,None]),shine=.35),horn=Mat(lambda p:mix(rgb(0x6A3A24),rgb(0xF6E2B8),sm(.55,1.0,p[1])[:,None]),shine=.5,rise=lambda p:.018*np.sin(p[1]*34)))
    def s(p):
        x,y,z=p;q=pair(p);head=blend(egg(p,(0,.12,-.05),(.58,.56,.60)),egg(q,(.36,-.32,.06),(.22,.46,.36)),.10);sn=blend(egg(p,(0,-.06,.56),(.30,.20,.40)),egg(q,(.14,.03,.80),(.12,.10,.12)),.06);head=blend(head,sn,.10);head=cut(head,low(egg(q,(.12,.06,.93),(.04,.03,.06)),egg(p,(0,-.52,.46),(.30,.36,.42))))
        brow=rod(q,(.12,.20,.60),(.46,.38,.34),.075,.05);h=horn(q,[(.30,.52,-.10),(.46,.84,-.22),(.62,1.10,-.22),(.70,1.40,-.08)],[.15,.115,.075,.004],10);cr=low(*[thorn(p,(0,a,b),(0,a+c,b+d),r) for a,b,c,d,r in((.14,.62,.20,.0,.07),(.40,.48,.28,-.02,.09),(.62,.22,.34,-.10,.10),(.66,-.10,.34,-.18,.10))])
        f=turn(q,-.55,1,(.50,.05,-.10));fin=plate(Fi((f[0]-.50)/1.05,(f[1]-.05)/1.05)*1.05,f[2]+.10,.024,.015);ribs=low(*[rod(f,(.50,.05,-.10),(.50+a*1.05,.05+b*1.05,-.10),.035,.012) for a,b in((.16,.34),(.42,.36),(.60,.10),(.46,-.26))])
        return [(head,'red'),(low(brow,ribs),'plate'),(h,'horn'),(low(cr,ring(p,(0,.0,.0),.0,.0)+9),'gold'),(egg(q,(.27,.17,.505),(.10,.075,.08)),'eye'),(egg(q,(.285,.17,.575),(.02,.06,.03)),'void'),(fin,'skin'),(low(*[thorn(q,(a,-.18,b),(a,-.18-l,b+.02),r) for a,b,l,r in((.08,.90,.12,.035),(.17,.84,.20,.045),(.24,.68,.12,.035),(.27,.54,.12,.035))],*[thorn(q,(.40,-.70+.0*k,.22-.12*k),(.40+.02*k,-1.0,.26-.14*k),.07) for k in range(3)]),'bone'),(egg(p,(0,-.44,.12),(.34,.36,.34)),'void')]
    return s
@item(**dict(HEAD,yaw=-16,pitch=4))
def hornskull(m):
    fold=lambda p:.05*np.abs(np.sin(np.arctan2(p[0],p[2]-.1)*5+p[1]*1.5))**1.5
    m.update(bone=BONE,mint=MINT,void=VOID,horn=Mat(lambda p:mix(rgb(0xB08A5E),rgb(0x5E4030),sm(.3,.7,fbm(p[0]*7,p[1]*7,p[2]*7,3))[:,None]),shine=.35,rise=lambda p:.02*fbm(p[0]*9,p[1]*9,p[2]*9,2)),cloth=Mat(cloudy(0x6E3CB4,0x40207A,3),shine=.15,rise=fold),gold=GOLD,gem=gem(0x32E8A0))
    P=[(.26,.46,.06),(.62,.72,.0),(.98,.52,-.02),(1.04,.06,.04),(.80,-.20,.16),(.62,-.02,.28),(.72,.14,.34)];R=[.17,.185,.17,.135,.10,.06,.01]
    def s(p):
        x,y,z=p;q=pair(p);h=horn(q,P,R,26);sk=blend(egg(p,(0,.26,.08),(.42,.38,.40)),rod(p,(0,.05,.30),(0,-.66,.52),.25,.155),.12);sk=blend(sk,egg(q,(.26,.10,.36),(.14,.11,.14)),.06);sk=cut(sk,low(egg(q,(.215,.085,.52),(.125,.105,.16)),egg(q,(.055,-.60,.68),(.032,.085,.08)),rod(p,(.03,.62,.36),(-.03,.36,.47),.016),rod(p,(-.03,.36,.47),(.05,.25,.50),.012)))
        hood=np.maximum(egg(p,(0,-.05,-.18),(.60,.86,.52)),-(egg(p,(0,-.1,.20),(.46,.72,.60))));hood=np.maximum(hood,z-.22);tr=np.maximum(abs(egg(p,(0,-.05,-.18),(.62,.88,.54)))-.03,abs(z-.17)-.055)
        return [(sk,'bone'),(h,'horn'),(egg(q,(.215,.085,.43),(.08,.07,.07)),'mint'),(hood,'cloth'),(tr,'gold'),(low(*[rod(q,(a,-.70,.60),(a,-.80,.60),.030) for a in(.035,.10)]),'bone'),(egg(p,(0,.33,.485),(.06,.085,.04)),'gem'),(ring((x,(y-.33)*.72,z),(0,0,.475),.066,.02),'gold')]
    return s
# ================================================================ щиты
def crack(P): return lambda p:low(*[rod((p[0],p[1],p[2]*0),(a[0],a[1],0),(b[0],b[1],0),.012,.006) for a,b in zip(P,P[1:])])
@item(**FRONT)
def boards(m):
    PL=np.array([-.52,-.26,0,.26,.52]);C=np.array([1.0,.84,1.08,.92,.80,1.02],F);g=grain(0xC99A60,0x7C4E2A,1,7.)
    m.update(wood=Mat(lambda p:g(p)*C[np.searchsorted(PL,p[0])][:,None],shine=.25,rise=lambda p:woody(1,7.)(p)+.05*sm(0,.03,np.min(np.abs(p[0][:,None]-PL.astype(F)),1))),steel=STEEL,gold=GOLD)
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+y*y);dome=.14*(1-r**2);q,_=around(p,8,np.pi/8);body=np.maximum(abs(z-dome)-.05,r-.86)*.9;q2,_=around(p,8,0.)
        return [(body,'wood'),(low(ring(p,(0,0,.02),.88,.115),ring(p,(0,0,.075),.745,.024)),'steel'),(egg(q,(.88,0,.125),(.060,.060,.05)),'gold'),(blend(egg(p,(0,0,.14),(.24,.24,.25)),tube(p,(0,0,.14),.36,.04,2,.02),.05),'steel'),(egg(q2,(.31,0,.19),(.035,.035,.03)),'gold')]
    return s
@item(**FRONT)
def slab(m):
    B=Shape([(-.72,.70),(-.36,.86),(0,.94),(.36,.86),(.72,.70),(.76,.22),(.62,-.34),(.34,-.76),(0,-1.04),(-.34,-.76),(-.62,-.34),(-.76,.22)]);ck=crack([(.34,.94),(.26,.62),(.40,.44),(.32,.26)]);c2=crack([(-.66,-.30),(-.44,-.26),(-.36,-.44)])
    m.update(stone=Mat(cloudy(0xB4B8C8,0x7C8096,4),shine=.12,rise=lambda p:stony(1.)(p)+.05*sm(0,.02,low(ck(p),c2(p))),edge=1.),deep=Mat(cloudy(0x7E849A,0x565A72,5),shine=.1,rise=stony(1.2)),sign=Mat(0xFFB02A,metal=True,rough=.2,glow=rgb(0xFF8A10)*.30),moss=MOSS,steel=DARK)
    def s(p):
        # лик Старого Голема: каменные брови и нос, глаза и трещина рта горят янтарём
        x,y,z=p;d=B(x,y);rim=np.maximum(plate(d,z-.02,.14,.05),-(d+.17));q=pair(p)
        brow=low(rod(q,(.03,.20,.13),(.47,.42,.11),.092),rod(p,(0,.30,.10),(0,-.10,.15),.078),egg(p,(0,-.12,.13),(.13,.085,.10)))
        sg=low(rod(q,(.15,.10,.115),(.36,.21,.10),.062),rod(q,(0,-.40,.105),(.11,-.31,.105),.040),rod(q,(.11,-.31,.105),(.22,-.42,.105),.040),rod(q,(.22,-.42,.105),(.33,-.32,.10),.036))
        ms=low(*[egg(p,c,r) for c,r in(((-.66,.62,.10),(.22,.15,.13)),((-.76,.44,.08),(.10,.18,.10)),((-.46,.76,.10),(.14,.08,.10)),((.62,-.18,.11),(.13,.20,.12)),((.70,.02,.08),(.08,.12,.09)),((-.34,-.68,.12),(.18,.11,.11)),((-.20,-.84,.10),(.12,.10,.09)))])
        return [(low(rim,brow),'stone'),(plate(d+.10,z,.07,.03),'deep'),(sg,'sign'),(ms,'moss'),(low(*[egg(p,(a,b,.155),(.05,.05,.035)) for a,b in((.60,.58),(0,.84),(0,-.90))]),'steel')]
    return s
@item(**dict(FRONT,yaw=-18))
def shell(m):
    N=[(np.cos(a)*np.sin(t),np.sin(a)*np.sin(t),np.cos(t),h) for t,h,o in((.95,.745,0.),(.52,.545,.5)) for a in(np.arange(8)+o)*np.pi/4]
    m.update(ice=ice(),deep=ice(0x0A2E8A,0x2A7AE8,0xBCE4FF),snow=Mat(cloudy(0xFFFFFF,0xD6E8FA,5),shine=.35,rise=lambda p:.030*fbm(p[0]*7,p[1]*7,p[2]*7,2),edge=.2),steel=STEEL,dark=Mat(0x6E90C8,metal=True,rise=hammered(),rough=.25))
    def s(p):
        x,y,z=p;dome=np.maximum.reduce([x*a+y*b+z*c-h for a,b,c,h in N]);dome=np.maximum(np.maximum(dome,z-.44),-z-.05);q,k=around(p,6,np.pi/6)
        return [(dome,'ice'),(ring(p,(0,0,.02),.86,.135)+.02*np.sin(np.arctan2(y,x)*9),'snow'),(ring(p,(0,0,.11),.725,.035),'dark'),(low(thorn(q,(.74,0,.14),(1.02,0,.42),.085)),'steel'),(tube(q,(.78,0,.13),.105,.04,2,.02),'dark'),(crystal(p,(0,0,.38),(0,0,.82),.20,6,.75),'deep')]
    return s
@item(**dict(FRONT,yaw=-16,pitch=8))
def mirror(m):
    m.update(gold=GOLD,glass=Mat(lambda p:mix(mix(rgb(0x2E9AD8),rgb(0x9CE6FA),sm(-.5,.5,p[1]*.8-p[0]*.4)[:,None]),rgb(0xFFFFFF),(np.maximum(sm(.075,.055,abs(p[1]*.8-p[0]*.6-.12)),sm(.030,.015,abs(p[1]*.8-p[0]*.6+.04)))*.75)[:,None]),shine=1.,glow=rgb(0x40A8E0)*.16),sea=Mat(0x12B8AC,shine=.9),red=gem(0xF0302A))
    def s(p):
        x,y,z=p;q,k=around(p,8,0.);o,_=around(p,8,np.pi/8);flat=lambda v:(v[0],v[1],v[2]*1.0);big=crystal(flat(q),(.60,0,0),(1.10,0,0),.15,4,.85,0);small=crystal(flat(o),(.60,0,0),(.92,0,0),.10,4,.85,0)
        return [(low(big,small,ring(p,(0,0,.02),.66,.10),ring(p,(0,0,.09),.49,.035)),'gold'),(np.maximum(egg(p,(0,0,-.02),(.52,.52,.16)),-z),'glass'),(ring(p,(0,0,.065),.565,.045),'sea'),(egg(o,(.66,0,.10),(.062,.062,.05)),'red')]
    return s
@item(**FRONT)
def scales(m):
    B=Shape(smooth([(-.66,.66),(-.33,.74),(0,.90),(.33,.74),(.66,.66),(.68,.20),(.55,-.30),(.30,-.68),(0,-.98),(-.30,-.68),(-.55,-.30),(-.68,.20)],4))
    m.update(red=scale_mat(0xF03A22,0x8E1418,6.2,True),rim=Mat(0x8E3436,metal=True,rise=hammered(1.4),rough=.3),gold=GOLD,bone=BONE,eye=Mat(lambda p:mix(rgb(0xFFE050),rgb(0xF07A10),sm(.05,.22,np.hypot(p[0],p[1]-.08))[:,None]),shine=1.,glow=rgb(0xFFA010)*.22),slit=VOID,lid=Mat(cloudy(0xB82420,0x7A1016,5),shine=.5,rise=lambda p:.02*fbm(p[0]*9,p[1]*9,p[2]*9,2)))
    def s(p):
        x,y,z=p;d=B(x,y);dome=.13*(1-(x/.8)**2);q=pair(p);u=(x,(y-.08),z)
        rim=np.maximum(plate(d,z-.03,.12,.04),-(d+.085));sp=low(*[thorn(q,(a,b,.06),(c,e,.10),r) for a,b,c,e,r in((.60,.62,.92,1.0,.12),(.66,.12,1.04,.20,.11),(.44,-.50,.74,-.74,.10),(0,-.90,0,-1.30,.12),(0,.86,0,1.14,.10))]);bs=low(*[tube(turn(q,0,2),(a,b,.06),.135,.07,2,.03) for a,b in((.60,.62),(.66,.12),(.44,-.50),(0,-.90),(0,.86))])
        lid=np.maximum(egg(u,(0,0,.14),(.40,.265,.20)),-egg(u,(0,0,.32),(.31,.165,.24)))
        return [(np.maximum(abs(z-dome)-.05,d+.03)*.85,'red'),(rim,'rim'),(bs,'gold'),(sp,'bone'),(lid,'lid'),(egg(u,(0,0,.16),(.285,.20,.15)),'eye'),(egg(u,(0,0,.295),(.035,.145,.03)),'slit')]
    return s
@item(**dict(FRONT,yaw=-22))
def tomb(m):
    a=np.linspace(0,np.pi,24);B=Shape([(.64,-1.0),(.70,.36),(.56,.36)]+[(.56*np.cos(t),.44+.54*np.sin(t)) for t in a]+[(-.56,.36),(-.70,.36),(-.64,-1.0)]);ck=crack([(.58,.86),(.40,.62),(.46,.42),(.36,.28)]);c2=crack([(-.70,-.10),(-.46,-.20),(-.42,-.42)])
    m.update(stone=Mat(cloudy(0xA8ACC0,0x70748C,4),shine=.12,rise=lambda p:stony(1.)(p)+.05*sm(0,.02,low(ck(p),c2(p))),edge=1.),deep=Mat(cloudy(0x6E7290,0x4A4C68,5),shine=.1,rise=stony(1.2)),bone=BONE,mint=MINT,void=VOID,moss=MOSS,steel=Mat(0x7A6AA8,metal=True,rise=hammered(),rough=.3))
    def s(p):
        x,y,z=p;d=B(x,y);q=pair(p);rim=np.maximum(plate(d,z-.02,.15,.05),-(d+.13));sk=blend(egg(p,(0,.40,.10),(.30,.28,.24)),box(p,(0,.13,.14),(.15,.12,.13),.06),.08);sk=cut(sk,low(egg(q,(.12,.35,.32),(.088,.095,.10)),egg(p,(0,.215,.33),(.034,.055,.07))))
        dm=low(*[crystal(p,(c,-.24,.05),(c,-.24,.13),.072,4,.5,np.pi/4) for c in(-.33,-.11,.11,.33)])
        ms=low(*[egg(p,c,r) for c,r in(((-.58,.42,.10),(.17,.13,.13)),((-.66,.28,.08),(.09,.15,.10)),((.56,-.72,.12),(.15,.20,.13)),((.40,-.92,.12),(.20,.10,.12)),((-.52,-.92,.12),(.20,.12,.12)))])
        return [(rim,'stone'),(plate(d+.08,z,.06,.03),'deep'),(sk,'bone'),(egg(q,(.12,.35,.255),(.055,.06,.05)),'mint'),(low(*[rod(p,(c,.06,.265),(c,-.01,.26),.031) for c in(-.10,-.034,.034,.10)]),'bone'),(dm,'mint'),(ms,'moss'),(low(box(p,(0,-.50,.09),(.40,.035,.03),.02),box(p,(0,-.66,.09),(.28,.035,.03),.02)),'stone')]
    return s
# ================================================================ сундуки
LOCK=None
def trunk(p,rich,gemmy=True):
    """сундук шириной 1.7: доски, ремни, замок. rich — сиреневый с самоцветами"""
    global LOCK
    if LOCK is None: LOCK=Shape(smooth([(-.20,.16),(0,.18),(.20,.16),(.20,-.08),(0,-.30),(-.20,-.08)],5),260,1.2)
    x,y,z=p;q=pair(p)
    prof=lambda g:low(np.maximum((np.sqrt(np.maximum(y-.10,0)**2/.92**2+z*z)-.52-g)*.94,.04-y),np.maximum(abs(y+.32)-.42-g,abs(z)-.50-g))
    def hull(g):
        lid=np.maximum((np.sqrt(np.maximum(y-.10,0)**2/.92**2+z*z)-.52-g)*.94,abs(x)-.80-g*.6);base=box(p,(0,-.32,0),(.80+g*.6,.42+g*.4,.50+g),.03);return low(np.maximum(lid,.04-y),base)
    o=[(hull(0),'wood')];st=np.maximum(hull(.055),abs(abs(x)-.50)-.105)-.012;ed=np.maximum(hull(.045),np.minimum(abs(y-.06)-.075,abs(y+.70)-.06))-.012;cor=np.maximum(np.maximum(hull(.045),.735-abs(x)),-prof(-.085))-.01
    o.append((low(st,ed,cor),'gold'));o.append((low(*[egg(q,(.50,a,b),(.045,.045,.04)) for a,b in((-.20,.575),(-.50,.575),(.33,.545))]),'riv'));f=LOCK(x,y+.02);o.append((low(plate(f,z-.58,.05,.02)),'plate'));o.append((np.maximum(plate(f+.045,z-.62,.03,.01),-9),'gold'))
    if rich: o.append((egg(p,(0,.03,.65),(.085,.085,.06)),'red'));o.append((egg(q,(.50,.38,.52),(.075,.075,.06)),'blue'));o.append((low(crystal(p,(0,.56,0),(0,.98,0),.11,6,.5),crystal(q,(.30,.54,.02),(.36,.84,.02),.085,6,.5,.3),crystal(q,(.62,.52,0),(.70,.74,0),.065,6,.5,.6)),'ice'))
    else: o.append((low(tube(p,(0,.03,.65),.05,.03,2,.01),rod(p,(0,.0,.65),(0,-.10,.65),.028)),'void'))
    o.append((low(ring((q[0]-.88,y+.22,z),(0,0,0),.13,.035,0)),'riv'));return o
def paint(m,rich):
    P=np.array([-.62,-.44,-.25,-.06,.20,.36,.50]);A,B=(0x9A5CF0,0x5526A8) if rich else (0xB47A44,0x6E401F);g=grain(A,B,0,7.)
    m.update(wood=Mat(g,shine=.35 if rich else .22,rise=lambda p:woody(0,7.)(p)+.05*sm(0,.028,np.min(np.abs(p[1][:,None]-P.astype(F)),1))),gold=GOLD,riv=Mat(0xFFD468,metal=True,rough=.2),plate=GOLD if rich else STEEL,void=VOID,red=gem(0xF0302A),blue=gem(0x2A9AF8),ice=ice())
CH=dict(yaw=-26,pitch=16)
def single(rich):
    def f(m): paint(m,rich);return lambda p:trunk(p,rich)
    return f
def stack(rich):
    def f(m):
        paint(m,rich);L=[(-.86,-.62,.10,.10),(.88,-.62,-.05,-.14),(.04,.50,-.10,-.05)]
        def s(p):
            o=[]
            for a,b,c,w in L: o+=trunk(turn((p[0]-a,p[1]-b,p[2]-c),w,1),rich)
            return o
        return s
    return f
ITEMS.update(hoard=(single(False),CH),chest=(single(False),CH),chest_elite=(single(True),CH),chest_veteran=(stack(False),dict(CH,yaw=-16,ink=2.4,far=7.)),chest_champion=(stack(True),dict(CH,yaw=-16,ink=2.4,far=7.)))
GEAR=[n for n in ITEMS if not n.startswith('chest')]
def one(a):
    n,out,px=a;m={};f,v=ITEMS[n];s=f(m);v=dict(v);px=v.pop('px',px);os.makedirs(out,exist_ok=True);bake(s,m,px,**v).save(os.path.join(out,('gear_' if n in GEAR else '')+n+'.png'),optimize=True);return n
def run():
    a=sys.argv[1:];out=a.pop(0) if a and '/' in a[0] else OUT;px=int(os.environ.get('PX',256))
    with Pool(4) as q:
        for n in q.imap_unordered(one,[(n,out,px) for n in(a or ITEMS)],1): print(n,flush=True)
if __name__=='__main__': run()
