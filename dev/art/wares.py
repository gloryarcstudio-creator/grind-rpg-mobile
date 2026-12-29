"""Значки товаров: кристаллы и их наборы, корона и сундук VIP. Те же формулы и печь, что у снаряжения (armory.py, kiln.py).
wares.py [ПАПКА] [имя ...] — без имён все; по умолчанию кладёт в значки игры."""
import numpy as np
import armory as A
from armory import *
A.ITEMS.clear();item=A.item
TEAL=ice(0x05666A,0x1EDCC0,0xBFFFF0);TEAL.spark=.30;TEAL.edge=1.1;WOOD=lambda a=0xB47A44,b=0x6E401F,d=0:Mat(grain(a,b,d,8.),shine=.22,rise=woody(d,8.))
def brill(p,c,s,a=.2,lean=0.,side=0.):
    """бриллиант: площадка сверху, поясок, остриё снизу"""
    q=turn(turn((p[0]-c[0],p[1]-c[1],p[2]-c[2]),lean,2),side,0);x,y,z=[v/s for v in q];y=y/1.22;R=np.sqrt(x*x+z*z);t=np.arctan2(z,x)+a;f=lambda o:R*np.cos((t+o+np.pi/8)%(np.pi/4)-np.pi/8)
    k,h=f(0.),f(np.pi/8);return np.maximum.reduce([y-.44,k*.74+y*.67-.83,h*.52+y*.86-.655,k*.77-y*.64-.72,h*.86-y*.52-.835])*s
def heap(p,L): return np.minimum.reduce([brill(p,(a,b,c),s,.7*i,.34*np.sin(i*2.3),.45*np.cos(i*1.7)-.15) for i,(a,b,c,s) in enumerate(L)])
def mound(w,h,y,n=3,s=.24,d=.5):
    """горка: ряды камней, каждый следующий уже"""
    o=[]
    for r in range(n):
        k=n-r+(1 if n<4 else 0);W=w*(1-r/(n+.3))
        for i in range(k): u=(i-(k-1)/2)/max(1,(k-1)/2) if k>1 else 0;o.append((u*W,y+h*r/n+.03*((i+r)%2),d*(1-.35*r/n)*np.sqrt(max(0,1-u*u*.75))-.08*r,s*(1+.12*((i*2+r)%3-1))))
    return o
CV=dict(yaw=-14,pitch=12)
@item(yaw=0,pitch=8)
def crystal_(m): m.update(c=TEAL);return lambda p:[(brill(p,(0,.2,0),1.,.17),'c')]
A.ITEMS['crystal']=(crystal_,dict(yaw=5,pitch=3,px=192,star=(-.34,.40,.30)));del A.ITEMS['crystal_']
@item(**CV)
def pack_crystals1(m): m.update(c=TEAL);return lambda p:[(np.minimum.reduce([brill(p,(-.62,.42,-.2),.62,.1,.22),brill(p,(.64,.40,-.2),.62,.5,-.22),brill(p,(0,-.16,.35),.78,.15,0)]),'c')]
@item(**CV)
def pack_crystals2(m): m.update(c=TEAL);L=mound(1.05,1.15,-.45,4,.36,.55);return lambda p:[(heap(p,L),'c')]
@item(**CV)
def pack_crystals3(m):
    m.update(c=TEAL,sack=Mat(cloudy(0xC07A42,0x7E4822,3),shine=.15,rise=lambda p:.10*np.abs(np.sin(np.arctan2(p[0],p[2])*6+p[1]*2))**2*sm(-.75,.25,p[1])+.02*fbm(p[0]*14,p[1]*14,p[2]*14,2)),rope=Mat(0xFFD070,shine=.3,rise=lambda p:.03*np.sin(np.arctan2(p[0],p[2])*30+p[1]*30)));L=mound(.48,.70,.52,3,.27,.36);F_=[(-.98,-.72,.55,.24),(.92,-.76,.62,.27),(.62,-.80,.92,.17)]
    def s(p):
        x,y,z=p;b=blend(egg(p,(0,-.36,0),(.92,.64,.74)),rod(p,(0,.0,0),(0,.36,0),.50,.44),.16);col=np.maximum(ring(p,(0,.44,0),.50,.085,1),-9);return [(b,'sack'),(col,'sack'),(ring(p,(0,.27,0),.485,.055,1),'rope'),(low(heap(p,L),heap(p,F_)),'c'),(brill(p,(0,-.28,.72),.24,.1,0,.05),'c'),(low(rod(p,(.10,.27,.50),(.22,.02,.66),.045),rod(p,(.10,.27,.50),(.02,.04,.66),.045)),'rope')]
    return s
@item(**CV)
def pack_crystals4(m):
    def weave(p): a=np.arctan2(p[0],p[2])*11/np.pi;b=p[1]*9;return .05*np.abs(np.sin(a*np.pi+np.floor(b)*np.pi/2*2))*np.sqrt(np.clip(1-(2*(b%1)-1)**2,0,1))+.02*np.sqrt(np.clip(1-(2*(b%1)-1)**2,0,1))
    def tone(p): a=np.arctan2(p[0],p[2])*11/np.pi;b=p[1]*9;return mix(rgb(0x8A5226),rgb(0xE0A45E),np.clip(np.sqrt(np.clip(1-(2*(b%1)-1)**2,0,1))*(.55+.45*np.sign(np.sin(a*np.pi*2+np.floor(b)*np.pi))),0,1)[:,None])
    m.update(c=TEAL,cane=Mat(tone,shine=.25,rise=weave),rim=Mat(lambda p:mix(rgb(0x8A5226),rgb(0xE8B06A),(.5+.5*np.sin(np.arctan2(p[0],p[2])*22+p[1]*20))[:,None]),shine=.25,rise=lambda p:.04*np.sin(np.arctan2(p[0],p[2])*22+p[1]*20)));L=mound(.80,.95,.28,4,.29,.52);F_=[(-1.12,-.74,.45,.24),(1.10,-.76,.52,.25)]
    def s(p):
        x,y,z=p;r=np.sqrt(x*x+z*z);b=np.maximum(np.maximum(r-(.84+.24*y),abs(y+.36)-.50),-9)*.94;return [(b-.01,'cane'),(low(ring(p,(0,.16,0),.89,.095,1),ring(p,(0,-.86,0),.64,.075,1)),'rim'),(low(heap(p,L),heap(p,F_)),'c')]
    return s
def opened(p,rich,heap_=None):
    """сундук с откинутой крышкой: низ как у trunk, крышка сзади, внутри бархат"""
    from armory import trunk
    x,y,z=p;q=pair(p);b=lambda g:box(p,(0,-.32,0),(.80+g*.6,.42+g*.4,.50+g),.03);o=[(np.maximum(b(0),-box(p,(0,.10,0),(.70,.30,.40),.03)),'wood')];st=np.maximum(b(.055),abs(abs(x)-.50)-.105)-.012;ed=np.maximum(np.maximum(b(.045),np.minimum(abs(y-.05)-.075,abs(y+.70)-.06)),-box(p,(0,.10,0),(.72,.4,.42),.03))-.012;cor=np.maximum(np.maximum(b(.045),.735-abs(x)),-np.maximum(np.maximum(abs(y+.32)-.33,abs(z)-.41),.60-abs(x)))-.01
    l=turn(p,-1.15,0,(0,.10,-.50));lx,ly,lz=l;pr=lambda g:np.maximum((np.sqrt(np.maximum(ly-.10,0)**2/.92**2+lz**2)-.52-g)*.94,.04-ly);lid=np.maximum(pr(0),abs(lx)-.80);hol=np.maximum(pr(-.10),abs(lx)-.70);hol=np.maximum((np.sqrt((ly-.10)**2/.92**2+lz**2)-.42)*.94,abs(lx)-.70)
    ls=np.maximum(np.maximum(np.maximum(pr(.05),abs(lx)-.83),np.minimum(abs(abs(lx)-.50)-.105,.735-abs(lx))),-hol)-.012;lr=np.maximum(np.maximum(pr(.05),abs(lx)-.83),abs(ly-.08)-.07);lr=np.maximum(lr,-hol)-.01
    o+=[(np.maximum(lid,-hol),'wood'),(np.maximum(np.maximum(pr(-.085),abs(lx)-.72),-np.maximum((np.sqrt((ly-.10)**2/.92**2+lz**2)-.40)*.94,abs(lx)-.69)),'velvet'),(low(st,ed,cor,ls,lr),'gold'),(low(*[egg(q,(.50,a,.575),(.045,.045,.04)) for a in(-.20,-.50)]),'riv')]
    if A.LOCK is None: trunk(p,rich)
    f=A.LOCK(x,y+.10);o+=[(plate(f,z-.58,.05,.02),'plate'),(plate(f+.045,z-.62,.03,.01),'gold'),(egg(p,(0,-.06,.65),(.085,.085,.06)),'red'),(low(ring((q[0]-.88,y+.22,z),(0,0,0),.13,.035,0)),'riv')];return o
def velvet(m): m['velvet']=Mat(cloudy(0xC02848,0x7A1230,4),shine=.25,rise=lambda p:.03*np.abs(np.sin(p[0]*9))*np.abs(np.sin(p[1]*9)))
@item(**dict(CV,yaw=-20,pitch=17))
def pack_crystals5(m): paint(m,False);velvet(m);m['c']=TEAL;m['plate']=GOLD;L=mound(.58,.62,.12,4,.23,.30);F_=[(-1.10,-.60,.35,.21),(1.12,-.60,.45,.23)];return lambda p:opened(p,False)+[(low(heap(p,L),heap(p,F_)),'c')]
@item(**dict(CV,yaw=-20,pitch=15))
def pack_crystals6(m):
    m.update(c=TEAL,wood=WOOD(0xAC7440,0x663A1C),steel=STEEL,dark=DARK,gold=GOLD);L=mound(.92,1.0,.34,5,.27,.42);F_=[(-1.30,-.88,.62,.20),(1.28,-.88,.55,.22)]
    def s(p):
        x,y,z=p;q=pair(p);k=1+.20*(y+.1);b=box((x/k,y,z/k),(0,-.10,0),(.92,.40,.54),.05)*.86;pl=np.minimum(abs(y+.10),9)-.012;b=np.maximum(b,-np.maximum(pl,-9)+0*x) if False else b;st=np.maximum(box((x/k,y,z/k),(0,-.10,0),(.955,.43,.575),.05)*.86,abs(abs(x/k)-.62)-.085);rm=np.maximum(box((x/k,y,z/k),(0,-.10,0),(.99,.46,.60),.05)*.86,abs(y-.27)-.075);lo=np.maximum(box((x/k,y,z/k),(0,-.10,0),(.97,.45,.58),.05)*.86,abs(y+.44)-.06)
        w=(q[0]-.62,y+.62,z-.70);sp,_=around(w,6,.3);wh=low(ring(w,(0,0,0),.29,.055),ring(w,(0,0,.0),.29,.075,2,.6));return [(b,'wood'),(low(st,rm,lo),'dark'),(low(*[egg((q[0]/k,y,z/k),(.62,h,.60),(.045,.045,.035)) for h in(.10,-.26)]),'gold'),(wh,'steel'),(rod(sp,(.05,0,0),(.27,0,0),.034),'wood'),(low(egg(w,(0,0,.03),(.10,.10,.09)),rod(p,(-.62,-.62,.62),(.62,-.62,.62),.05)),'gold'),(low(heap(p,L),heap(p,F_)),'c')]
    return s
# ---------------------------------------------------------------- VIP
def crown(p,c,s,n=8,open_=False):
    """корона: обруч, пять зубцов с шариками, самоцветы, бархат внутри"""
    x,y,z=[(p[i]-c[i])/s for i in range(3)];r=np.sqrt(x*x+z*z);a=np.arctan2(z,x)-np.pi/2;t=np.abs(((a/(2*np.pi/n)+.5)%1)-.5)*2;flare=.80+.16*np.clip(y,0,1);top=.74-.62*t**.8;wall=np.maximum(np.maximum(abs(r-flare)-.045,y-top)*.62,-.42-y);q,k=around((x,z,y),n,np.pi/2)
    if open_: wall=np.maximum(wall,-z-.10)
    return [(low(wall,np.maximum(ring((x,y,z),(0,-.36,0),.82,.085,1),-9),ring((x,y,z),(0,-.04,0),.82,.045,1))*s,'gold'),(np.where(z>-.2,egg(q,(.945,0,.80),(.12,.12,.12)),9)*s if open_ else egg(q,(.945,0,.80),(.10,.10,.10))*s,'gold'),(np.where(k%2==0,egg(q,(.86,0,-.20),(.07,.10,.10)),9)*s,'red'),(np.where(k%2==1,egg(q,(.86,0,-.20),(.07,.09,.09)),9)*s,'blue'),(np.maximum(egg((x,y,z),(0,-.30 if open_ else -.05,0),(.76,.45 if open_ else .62,.76)),-.36-y)*s,'velvet')]
def jewels(m): m.update(gold=GOLD,red=gem(0xF0302A),blue=gem(0x2A9AF8));velvet(m)
@item(yaw=-10,pitch=13)
def vip(m):
    jewels(m);m['gold']=Mat(0xFFC43C,metal=True,rise=hammered(.5),rough=.16)
    def s(p): return crown(p,(0,0,0),1.,6,True)+[(crystal(p,(0,.17,.80),(0,.17,1.0),.20,4,.6,0,.1,.8),'red')]
    return s
@item(**dict(CV,yaw=-20,pitch=17))
def pack_vip_daily(m):
    paint(m,True);velvet(m);m['c']=TEAL;L=mound(.58,.50,.12,3,.25,.30);return lambda p:opened(p,True)+[(heap(p,L),'c')]+crown(turn(p,-.10,2,(0,.86,.12)),(0,.86,.12),.36)
@item(**CH)
def daily(m): paint(m,True);velvet(m);return lambda p:trunk(p,True,False)[:-2]+trunk(p,True)[-1:]+crown(turn(p,.12,0,(0,.82,.0)),(0,.82,.0),.36)
A.GEAR.clear()
if __name__=='__main__': A.run()
