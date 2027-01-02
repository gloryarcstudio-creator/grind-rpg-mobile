"""Вагонетки каменоломни: борта из досок разного тона, кованые пояса с заклёпками, колёса со спицами, внутри руда или угли.
trolley.py [имена]; потом lean.py, matter.py, trim.py ИМЯ:4, press.py (op.sh с PYB=trolley.py)."""
from ramparts import *
import facets as FC
from road import wheel
UP=V(0,1,0);IR,IR2,RV=0x566074,0x7C8AA0,0xE0B060
RAIL=[(1,.040,.072),(1,.016,.090),(1,.016,.115),(1,.032,.122),(1,.032,.140),(-1,.032,.140),(-1,.032,.122),(-1,.016,.115),(-1,.016,.090),(-1,.040,.072)]       # рельс в разрезе
def board(P,t,col):
    """доска борта: четыре угла снаружи, толщина t внутрь, верх светлее низа"""
    P=np.array(P,float);n=unit(np.cross(P[1]-P[0],P[3]-P[0]));c=P.mean(0);k=lambda q:c+(P-c)*q;R_=[P-n*t,P,k(.94)+n*.010];return loft(RG,R_,[tuple_mix(col,.6),col,tuple_mix(col,1.08)],B,crease=18)
def rivet(at,n,r=.020,col=RV):
    n=unit(n);x=unit(np.cross(n,V(.1,1,.2)));y=np.cross(n,x);w=np.arange(6)*np.pi/3;q=lambda k,h:at+(np.outer(np.cos(w),x)+np.outer(np.sin(w),y))*r*k+n*h;return loft(RG,[q(1.1,-.006),q(.9,.012),q(.25,.021)],[tuple_mix(col,.7),col,tuple_mix(col,1.2)],B,crease=50)
def minecart(kind=0):
    """0 — медная руда и бирюза, 1 — вагонетка кузницы с горячими углями"""
    s=S();rng=np.random.default_rng(3170+kind);ms=[];z0=.35;WOOD=((0xB0703A,0x9A5C30,0xC48448,0x8C5430),(0x6E4C56,0x5C404C,0x7E5862,0x543A46))[kind];TIE=((0x7A5638,0x8C6440,0x6A4A32),(0x54404A,0x64505A,0x4A3842))[kind]
    for k in range(12):         # шпалы лежат не по линейке
        q=PR.block(rng,(rng.uniform(-.03,.03),.035,-1.62+.30*k),(.47+rng.uniform(-.03,.05),.040,.082),TIE[k%3],.016,.2,EU(0,rng.uniform(-5,5),rng.uniform(-1.5,1.5)),True);ms.append(q)
    for sg in(-1,1):
        x=sg*.28;ms.append(loft(RG,[np.array([V(x+a*w_,y_,z) for a,w_,y_ in RAIL]) for z in(-1.80,1.80)],[IR,IR],B,crease=20))
        for k in range(0,12,2): ms.append(rivet(V(x+sg*.055,.078,-1.62+.30*k),UP,.022,IR2))
    lo,hi=(.285,.405),(.455,.630);y0,y1=.31,.87;at=lambda y,sx,sz:V(sx*(lo[0]+(hi[0]-lo[0])*(y-y0)/(y1-y0)),y,z0+sz*(lo[1]+(hi[1]-lo[1])*(y-y0)/(y1-y0)))
    for sz in(-1,1):            # торцы: пять досок, верх неровный
        for k in range(5):
            a,b=-1+.4*k+.014,-.6+.4*k-.014;t=y1+rng.uniform(-.012,.030);Q=[at(y0,a,sz),at(y0,b,sz),at(t,b,sz),at(t,a,sz)];ms.append(board(Q if sz>0 else Q[::-1],.045,tuple_mix(WOOD[int(rng.integers(4))],rng.uniform(.93,1.07))))
    for sx in(-1,1):            # бока: семь досок
        for k in range(7):
            a,b=-1+2*k/7+.010,-1+2*(k+1)/7-.010;t=y1+rng.uniform(-.012,.030);Q=[at(y0,sx,b),at(y0,sx,a),at(t,sx,a),at(t,sx,b)];ms.append(board(Q if sx>0 else Q[::-1],.045,tuple_mix(WOOD[int(rng.integers(4))],rng.uniform(.93,1.07))))
    ring=lambda y,g:np.array([at(y,-1,-1)+V(-g,0,-g),at(y,1,-1)+V(g,0,-g),at(y,1,1)+V(g,0,g),at(y,-1,1)+V(-g,0,g)])
    ms.append(loft(RG,[ring(y0-.03,-.01),ring(y0+.02,-.02)],[0x2A2630,0x2A2630],B,crease=20))
    ms.append(loft(RG,[ring(.84,-.050),ring(.62,-.050)],[0x3A2C30,0x241C24],B,cap=True,crease=20))
    for y,h,g in((.365,.040,.018),(.790,.046,.020)):        # кованые пояса
        ms.append(loft(RG,[ring(y-h,.002),ring(y-h,g),ring(y-h*.4,g+.008),ring(y+h*.4,g+.008),ring(y+h,g),ring(y+h,.002)],[IR,IR,IR2,IR2,IR,IR],B,cap=False,crease=14))
        for sx in(-1,1):
            for q in(-.72,-.24,.24,.72): ms.append(rivet(at(y,sx,q)+V(sx*(g+.008),0,0),V(sx,-.25,0)))
        for sz in(-1,1):
            for q in(-.5,.5): ms.append(rivet(at(y,q,sz)+V(0,0,sz*(g+.008)),V(0,-.25,sz)))
    for sx in(-1,1):            # угольники
        for sz in(-1,1):
            A_=[at(y0,sx,sz)+V(sx*.020,0,sz*.020),at(y1+.02,sx,sz)+V(sx*.020,0,sz*.020)];ms.append(rod(RG,A_,[.046,.046],IR,B,4,crease=14));ms.append(rivet(A_[1]+V(0,.006,0),UP,.040,IR2))
        for z in(-.26,.26):
            ms+=wheel(V(sx*.30,.285,z0+z),.150,col=IR2,rim=IR,w=.032,n=14,spokes=3);ms.append(rivet(V(sx*.372,.285,z0+z),V(sx,0,0),.045))
    ms.append(rod(RG,[at(y0+.05,0,-1)+V(0,0,-.02),at(y0+.05,0,-1)+V(0,.01,-.16)],[.034,.026],IR,B,6));w=np.arange(9)*2*np.pi/8;ms.append(rod(RG,[at(y0+.05,0,-1)+V(np.cos(a)*.062,np.sin(a)*.062+.01,-.20) for a in w],[.018]*9,IR2,B,5))        # сцепка с кольцом
    ms.append(rod(RG,[at(y1-.1,0,1)+V(-.18,.02,.03),at(y1-.1,0,1)+V(-.17,.03,.13),at(y1-.1,0,1)+V(.17,.03,.13),at(y1-.1,0,1)+V(.18,.02,.03)],[.022]*4,IR2,B,6))        # ручка
    ROCK=(0x7E8CA6,0x94A2B8,0x6C7892,0xC8784A) if kind==0 else (0x4A4250,0x3C3644,0x564C58,0x3C3644);load=[]
    for k,(x,z,y,q) in enumerate(((0,-.10,.86,.26),(.16,.28,.84,.24),(-.19,.20,.84,.22),(-.17,-.36,.82,.21),(.20,-.34,.83,.20),(.02,.45,.80,.17),(.02,.10,1.00,.20))):
        hot=kind==1 and k in(1,3,6)
        for _ in range(9):
            try: m=PR.boulder((x,y,z0+z),(q,q*.80,q*.94),ROCK[3] if kind==0 and k in(1,3,6) else ROCK[k%3],int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=14,wear=1.16,glow=(0xFFC44A,0xFF6A1E,.35) if kind else None)[0];break
            except Exception: pass
        load.append(m)
        if hot:                 # уголь: снизу раскалён добела, сверху тёмная корка с искрами на рёбрах
            h=m.v[m.f][...,1]-m.v[:,1].min();t=np.clip(h/h.max()*1.12-.12,0,1)[...,None];m.cc=np.clip(np.where(t<.45,hexc(0xFFE07A)*(1-t/.45)+hexc(0xFF8A22)*t/.45,hexc(0xFF8A22)*(1-(t-.45)/.55)+hexc(0xA83418)*(t-.45)/.55),0,1);m.em[:]=.95
    ms+=load
    if kind==0:
        for x,z,y,L,d in((-.06,-.20,1.00,.26,(-.35,1,-.3)),(.06,-.25,.98,.20,(.3,1,-.5)),(.28,.10,.95,.20,(.7,1,0)),(-.26,.02,.95,.17,(-.8,1,.1))): ms.append(FC.gem(RG,rng,V(x,y-.05,z0+z),d,L,.058,(0x1C8C94,0x36D0C4,0xA8FFEA),tip='point'))
    for k in range(6): a=(-1)**k;q=rng.uniform(.075,.13);ms.append(FC.chip(rng,a*rng.uniform(.62,.82),rng.uniform(-1.4,1.3),q,ROCK[(3,0,1,3,2,0)[k]] if kind==0 else ROCK[k%3]))
    s.mesh(ms,.60,dist=.55);return s.save(f'minecart{kind}')
if __name__=='__main__':
    for a in sys.argv[1:] or ['minecart0','minecart1']: print(a,minecart(int(a[-1])))
