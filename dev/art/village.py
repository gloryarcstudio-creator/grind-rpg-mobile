"""Посёлки у очагов: дом и сарай для каждой земли, доска заказов, бочки, кувшины и грядка.
Фасад смотрит в минус Z, к камере. village.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from road import *
PAPER=0xEADCB4;SKETCH=0x4A382A;CREAM=0xE9DDC2;WARMW=0xFFC868
def move(ms,rot=None,at=(0,0,0)):
    for m in ms: m.v=(rot.apply(m.v) if rot is not None else m.v)+V(*at)
    return ms
def box(c,h,col,y=0,x=0,z=0): return slat(c,h,col,turn(y,x,z))
def lit(m,e=.9): m.em[:]=e;return m
def skin(rng,side,hx,run,y0,y1,rows,cols,pal,th=.05,over=.18,jx=.02,jy=.02,lap=1.22,bend=0.):
    """скат кровли, конёк вдоль X. side −1 — к камере, run — вынос ската, bend — насколько скат прогнут"""
    a=np.arctan2(y1-y0,run);L=np.hypot(y1-y0,run)/rows;o=[]
    for r in range(rows):
        t=(r+.5)/rows;y=y0+(y1-y0)*t-bend*np.sin(np.pi*t);z=side*run*(1-t);w=2*(hx+over)/cols;sh=(r%2)*.5
        for c in range(cols+(r%2)):
            x=-hx-over+w*(c+.5-sh);l,rr=max(x-w/2,-hx-over),min(x+w/2,hx+over);x=(l+rr)/2;hw=(rr-l)/2
            if hw<.03: continue
            o.append(slat((x+rng.uniform(-jx,jx),y+rng.uniform(-jy,jy)+.012*(c%2),z),(hw*.97,th*rng.uniform(.85,1.2),L*lap/2),tuple_mix(pal[int(rng.integers(len(pal)))],rng.uniform(.90,1.10)),turn(rng.uniform(-2.,2.),side*np.degrees(a)+rng.uniform(-2.5,2.5),0)))
    return o
def gable(rng,hx,run,y0,y1,rows,cols,pal,ridge=None,**k):
    o=skin(rng,-1,hx,run,y0,y1,rows,cols,pal,**k)+skin(rng,1,hx,run,y0,y1,rows,cols,pal,**k);ov=k.get('over',.18)
    if ridge is not None: o.append(rod(RG,[V(-hx-ov-.04,y1+.05,0),V(0,y1+.02,0),V(hx+ov+.04,y1+.05,0)],[.075,.07,.075],ridge,B,6))
    return o
def tri(hx,hz,y0,y1,col,th=.05):
    """щипец под двускатной крышей с коньком вдоль X: треугольники на обоих торцах"""
    o=[]
    for sg in(-1,1): v=np.array([[sg*hx+d,y,z] for d in(-th,th) for y,z in((y0,-hz),(y0,hz),(y1,0))]);o.append(solid(RG,v,[[0,1,2],[3,5,4],[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]],col,B,0,10))
    return o
def footing(rng,hx,hz,cols,h=.16,n=7):
    o=[]
    for sg in(-1,1):
        for k in range(n): u=-1+2*(k+.5)/n;o.append(rock(RG,V(u*hx,h*.6,sg*hz),(hx/n*1.12,h,.11),cols[int(rng.integers(len(cols)))],B,int(rng.integers(1e6)),j=.10,bev=.5))
        m=max(3,int(n*hz/hx))
        for k in range(m): u=-1+2*(k+.5)/m;o.append(rock(RG,V(sg*hx,h*.6,u*hz),(.11,h,hz/m*1.12),cols[int(rng.integers(len(cols)))],B,int(rng.integers(1e6)),j=.10,bev=.5))
    return o
def door(x,z,w=.27,h=.60,col=WD,frame=WD2,y=.10,knob=0xD6A03E):
    o=[box((x+(-1+(2*k+1)/3)*w,y+h,z),(w/3*.94,h,.035),tuple_mix(col,(1.,.88,1.08)[k])) for k in range(3)]
    o+=[box((x-w-.05,y+h,z-.01),(.05,h+.05,.06),frame),box((x+w+.05,y+h,z-.01),(.05,h+.05,.06),frame),box((x,y+2*h+.05,z-.02),(w+.13,.055,.08),frame)]
    return o+[box((x,y+h*q,z-.045),(w*.94,.035,.012),IRN) for q in(.5,1.5)]+[rock(RG,V(x+w*.66,y+h,z-.07),(.035,.035,.03),knob,B,5,j=.04)]
def pane(x,y,z,w=.20,h=.20,glow=WARMW,frame=WD2,shut=None):
    o=[lit(box((x,y,z),(w,h,.02),glow),.85),box((x,y,z-.03),(.018,h,.012),frame),box((x,y,z-.03),(w,.018,.012),frame)]
    for sg in(-1,1): o+=[box((x+sg*(w+.03),y,z-.02),(.035,h+.06,.045),frame),box((x,y+sg*(h+.03),z-.02),(w+.06,.035,.05),frame)]
    if shut is not None:
        for sg in(-1,1): o.append(box((x+sg*(w*1.62+.06),y,z-.035),(w*.52,h*1.05,.018),shut,sg*14))
    return o
def bloom(rng,x,y,z,w,cols,n=9):
    o=[box((x,y,z),(w,.06,.07),WD2)]
    for k in range(n): u=-1+2*(k+.5)/n;o.append(rock(RG,V(x+u*w*.92,y+.09+rng.uniform(0,.05),z+rng.uniform(-.04,.04)),(.045,.045,.045),(cols+(0x5E8A3A,0x6E9A42))[int(rng.integers(len(cols)+2))],B,int(rng.integers(1e6)),j=.12))
    return o
def chimney(rng,x,z,y0,y1,cols,r=.17,glow=False):
    o=[];y=y0;k=0
    while y<y1: o.append(slat((x+rng.uniform(-.015,.015),y+.085,z),(r*rng.uniform(.94,1.05),.085,r*rng.uniform(.94,1.05)),cols[k%len(cols)],turn(rng.uniform(-6,6))));y+=.165;k+=1
    o.append(slat((x,y+.03,z),(r*1.22,.045,r*1.22),cols[1%len(cols)],turn(3)));e=slat((x,y+.076,z),(r*.72,.006,r*.72),0xFF8A2E if glow else 0x2A2428,turn(3))
    return o+[lit(e) if glow else e]
def logs(rng,hx,hz,y0,n,r,col,gap=()):
    """сруб: брёвна вдоль всех стен, концы торчат на углах"""
    o=[]
    for k in range(n):
        y=y0+r+k*r*1.82
        for sg in(-1,1):
            c=tuple_mix(col,rng.uniform(.88,1.12));o.append(rod(RG,[V(-hx-.16,y+r*.9,sg*hz),V(hx+.16,y+r*.9,sg*hz)],[r*rng.uniform(.96,1.06)]*2,c,B,7));c=tuple_mix(col,rng.uniform(.84,1.08));o.append(rod(RG,[V(sg*hx,y,-hz-.16),V(sg*hx,y,hz+.16)],[r*rng.uniform(.96,1.06)]*2,c,B,7))
    return o
def lampon(x,y,z,k=1.7,glow=0xFFC45A): return [rod(RG,[V(x,y+.06,z+.18),V(x,y+.10,z+.02),V(x,y,z)],[.02,.018,.012],IRN,B,5)]+flatl(lantern(RG,(x,y,z),B,k,glow))
# кровля каждой земли: рыжая черепица, сланец, дранка под снегом, солома, железные листы, лиловая черепица остриём
STRAW=(0xCFA544,0xC39A3E,0xD8B254,0xB48B38);CLAY=(0xB4613C,0xA2522F,0xC47248,0x96492C);SLATE=(0x6E7C8C,0x5E6C7C,0x8290A0,0x66707E);SHAKE=(0x7A563C,0x6B4A34,0x8A6448);IRON=(0x5C5564,0x4E4856,0x6A6072);PURP=(0x54425F,0x463850,0x64507A,0x4C3D5A)
def cover(rng,kind,P,rows,cols,snowy=1.):
    """кровля по виду земли на готовом скате"""
    if kind==0: return [deck(P,0x5C3526,3,3),tiles(rng,P,rows+1,cols+1,CLAY,'round',odd=(0x7C8A44,.05))]
    if kind==1: return [deck(P,0x3E4650,3,3),tiles(rng,P,rows+2,cols+2,SLATE,'slab',lap=1.35,th=.03,tone=COOL,odd=(0x7E8C4A,.05),skew=3)]
    if kind==2: return [deck(P,0x3E2A20,3,3),tiles(rng,P,rows,cols,SHAKE,'shake',lap=1.4,skew=3),snow(rng,P,14,8,.15*snowy,bare=.16)]
    if kind==3: return [deck(P,0x8A6A28,3,3),thatch(rng,P,rows+1,cols*6,STRAW)]
    if kind==4: return [deck(P,0x2A2630,3,3),tiles(rng,P,max(2,rows-2),max(3,cols-3),IRON,'slab',lap=1.15,th=.03,lift=.03,tone=COOL,odd=(0x9A5636,.14),k=(.66,1.,1.12),skew=.6)]
    return [deck(P,0x2A2232,3,3),tiles(rng,P,rows+2,cols+2,PURP,'point',tone=COOL,odd=(0x6E7E52,.06),skew=2.5)]
# ---------- Дома ----------
RIDGE=(0x8E4A2E,0x54606E,None,None,0x3A3C48,None)
def roof(rng,kind,hx,run,y0,y1,rows,cols,over=.18,bend=0.,ridge=True,snowy=1.):
    """двускатная кровля, конёк вдоль X; прогиб bend прогибает скаты к коньку"""
    x=hx+over;o=[]
    for sg in(-1,1): o+=cover(rng,kind,plane((-x,y1,0),(x,y1,0),(x,y0,sg*run),(-x,y0,sg*run),bend=bend),rows,cols,snowy)
    if ridge and RIDGE[kind] is not None: o.append(rod(RG,[V(-x-.04,y1+.05,0),V(0,y1+.02,0),V(x+.04,y1+.05,0)],[.075,.07,.075],RIDGE[kind],B,6))
    return o
def house0():
    """лесной дом: белёные стены в тёмных балках, соломенная крыша, цветы под окном"""
    s=S();rng=np.random.default_rng(4000);hx,hz=1.18,1.02;ms=footing(rng,hx,hz,(0x88908F,0x737D84,0x989088));ms.append(box((0,.80,0),(hx-.05,.68,hz-.05),CREAM))
    for sx in(-1,1):
        for sz in(-1,1): ms.append(box((sx*(hx-.03),.80,sz*(hz-.03)),(.075,.70,.075),WD2))
        ms+=[box((sx*(hx-.01),1.44,0),(.055,.07,hz),WD2),box((sx*(hx-.01),.80,0),(.045,.055,hz),WD2)]
    ms+=[box((0,1.44,sg*(hz-.01)),(hx,.07,.055),WD2) for sg in(-1,1)]+[box((.95,.52,-hz+.02),(.045,.34,.045),WD2,0,0,24),box((.30,.80,-hz+.02),(.045,.64,.045),WD2)]
    # щипец смотрит на камеру: крыша собрана вдоль X и повёрнута
    ms+=move(tri(hz-.02,hx-.03,1.48,2.55,CREAM,.04)+roof(rng,0+3,hz,hx+.42,1.26,2.72,5,7,.24),turn(90))
    ms.append(rod(RG,[V(0,2.80,-hz-.32),V(0,2.77,0),V(0,2.80,hz+.32)],[.13,.12,.13],0xB08434,B,7))
    for z in(-1.05,-.35,.35,1.05): ms+=[rod(RG,[V(-.30,2.66,z),V(.10,3.00,z+.02)],[.025,.022],WD2,B,4),rod(RG,[V(.30,2.66,z),V(-.10,3.00,z-.02)],[.025,.022],WD2,B,4)]
    ms+=[box((0,2.02,-hz-.02),(.05,.52,.05),WD2),box((0,1.80,-hz-.02),(.70,.05,.05),WD2)];ms+=straws(rng,(0,1.32,-hz-.22),(1.5,.02,.05),12)
    ms+=door(-.42,-hz-.01,.28,.60,0xA85A32)+pane(.64,.92,-hz-.01,.20,.20,shut=0x3E7E72)+bloom(rng,.64,.60,-hz-.10,.30,(0xE8483A,0xF2C23A,0xF0EAF4));ms+=lampon(-.98,1.36,-hz-.20)
    ms+=chimney(rng,.72,.42,1.6,2.95,(0x88908F,0x737D84,0x989088));ms.append(rock(RG,V(-.42,.05,-hz-.22),(.34,.07,.17),0x989088,B,4001,j=.08))
    s.mesh(ms,.6,moss=(0x7A9440,.985,4.),dist=.8);return s.save('house0')
def house1():
    """дом каменотёса: тёсаные блоки, сланцевая крыша с крошечным чердачным окном"""
    s=S();rng=np.random.default_rng(4010);hx,hz=1.32,.98;ms=[];cols=(0xBDB09A,0xAC9F8D,0xCBBFA8,0xB3A692);ms.append(box((0,.76,0),(hx-.10,.76,hz-.10),0x9A8E7C))
    for row in range(6):
        y=.13+.245*row
        for sg in(-1,1):
            n=6;off=.5*(row%2)
            for k in range(n+(row%2)):
                l,r=max(-1,-1+2*(k-off)/n),min(1,-1+2*(k+1-off)/n);w=(r-l)/2*hx
                if w>.05: ms.append(box(((l+r)/2*hx,y,sg*hz),(w*.95,.112,.10*rng.uniform(.9,1.15)),tuple_mix(cols[int(rng.integers(4))],rng.uniform(.93,1.06))))
            for k in range(4): ms.append(box((sg*hx,y,-hz+hz*2*(k+.5)/4),(.10*rng.uniform(.9,1.15),.112,hz/4*.95),tuple_mix(cols[int(rng.integers(4))],rng.uniform(.90,1.02))))
    ms+=tri(hx-.02,hz-.02,1.50,2.32,0xA89C88,.07)+roof(rng,1,hx,hz+.36,1.32,2.42,4,8,.20)
    # слуховое окошко на переднем скате
    ms+=[box((.42,1.98,-.92),(.24,.24,.30),0xAC9F8D)]+pane(.42,1.98,-1.225,.13,.12)+move(roof(rng,1,.30,.34,2.16,2.42,0,1,.06,ridge=False)+[rod(RG,[V(-.38,2.45,0),V(.38,2.45,0)],[.04,.04],0x54606E,B,5)],turn(90),(.42,0,-.96))
    ms+=door(-.50,-hz-.11,.27,.58,0x7A5232,0x6E6456)+pane(.62,.86,-hz-.11,.19,.19,frame=0x6E6456,shut=0x4A6E8E);ms+=lampon(.05,1.30,-hz-.34)
    ms+=chimney(rng,-.86,.30,1.8,2.78,(0xAC9F8D,0xBDB09A,0x9A8E7C),.19)+[box((-.50,.06,-hz-.34),(.38,.06,.20),0xAC9F8D)]+[box((1.02,.16,-hz-.36),(.22,.16,.17),0xCBBFA8,14),box((1.00,.40,-hz-.34),(.17,.09,.14),0xBDB09A,-9)]
    s.mesh(ms,.6,moss=(0x72823F,.985,4.),dist=.8);return s.save('house1')
def house2():
    """зимовье: сруб под снежной шапкой, рога над дверью, сосульки"""
    s=S();rng=np.random.default_rng(4020);hx,hz=1.14,1.02;ms=[box((0,.72,0),(hx-.04,.70,hz-.04),0x4E382A)]+logs(rng,hx,hz,.02,6,.125,0x8A6242)
    s.mesh(ms,.6,moss=(SNOW,.97,3.),dist=.8);q=move(tri(hz-.02,hx-.02,1.42,2.42,0x74503A,.05)+roof(rng,2,hz,hx+.40,1.18,2.58,5,6,.26,snowy=1.25),turn(90))
    q.append(rod(RG,[V(0,2.72,-hz-.27),V(0,2.76,-.3),V(0,2.71,.4),V(0,2.74,hz+.27)],[.15,.18,.16,.14],0xC9D7EA,B,8))
    for sg in(-1,1):
        for k in range(6): z=-hz-.12+.42*k;L=(.24,.14,.30,.18,.26,.12)[k];q.append(rod(RG,[V(sg*(hx+.44),1.24,z),V(sg*(hx+.44),1.22-L,z)],[.035,.003],0xBFE4F6,B,5))
    q+=door(-.36,-hz-.13,.28,.58,0x5E7E9A,0x4E382A)+pane(.60,.88,-hz-.13,.19,.19,frame=0x4E382A,shut=0xB23A33)+lampon(-.94,1.18,-hz-.36)
    for sg in(-1,1): q+=[rod(RG,[V(0,1.86,-hz-.08),V(sg*.20,1.94,-hz-.16),V(sg*.40,2.10,-hz-.15),V(sg*.44,2.32,-hz-.10)],[.045,.04,.032,.008],0xE4D8BE,B,5),rod(RG,[V(sg*.24,1.98,-hz-.16),V(sg*.26,2.18,-hz-.18)],[.028,.006],0xE4D8BE,B,4),rod(RG,[V(sg*.36,2.06,-hz-.15),V(sg*.54,2.12,-hz-.16)],[.026,.006],0xE4D8BE,B,4)]
    q.append(sculpt(RG,[ell((-.36,.02,-hz-.40),(.46,.07,.22),0xCBDAEB,B,k=.03),ell((.86,.06,-hz-.28),(.34,.15,.22),0xCBDAEB,B,k=.03),ell((hx+.24,.04,.2),(.24,.18,.80),0xCBDAEB,B,k=.03),ell((-hx-.24,.04,.1),(.22,.16,.70),0xCBDAEB,B,k=.03)],.08,300,noise=.01,nf=6,crease=40))
    q+=chimney(rng,.56,.44,1.9,2.98,(0x73879D,0x64788E,0x8296AA));s.mesh(q,.5,dist=.6);return s.save('house2')
def house3():
    """глиняный дом песков: скруглённые стены, купол, бирюзовая дверь, лестница и ткань на балках"""
    s=S();rng=np.random.default_rng(4030);hx,hz=1.30,1.02
    def rr(y,x,z,r=.26,n=5):
        p=[]
        for cx,cz,a0 in((x-r,z-r,0),(-x+r,z-r,90),(-x+r,-z+r,180),(x-r,-z+r,270)):
            for k in range(n): a=np.radians(a0+90*k/(n-1));p.append(V(cx+np.cos(a)*r,y+.012*np.sin(k*3+a0),cz+np.sin(a)*r))
        return np.array(p)
    C=(0xD8A86C,0xDDB078,0xE4BC86);ms=[loft(RG,[rr(0,hx+.05,hz+.05),rr(.7,hx,hz),rr(1.50,hx-.05,hz-.05),rr(1.72,hx-.04,hz-.04),rr(1.74,hx-.12,hz-.12),rr(1.58,hx-.15,hz-.15)],[C[0],C[1],C[2],0xEBC998,0xC99A60],B,crease=34)]
    q=np.arange(20)*2*np.pi/20;rg=lambda y,r:np.c_[-.36+np.cos(q)*r,np.full(20,y),.10+np.sin(q)*r];ms.append(loft(RG,[rg(1.55,.70),rg(1.80,.70),rg(1.84,.64),rg(2.00,.62),rg(2.20,.53),rg(2.36,.40),rg(2.47,.23),rg(2.54,.03)],[C[1],0x2E8A8C,C[1],C[2],0xEBC998,C[2],C[1],C[1]],B,crease=34))
    ms+=[rod(RG,[V(-.36,2.50,.10),V(-.36,2.86,.10)],[.028,.012],0xD6A03E,B,5),rock(RG,V(-.36,2.66,.10),(.07,.06,.07),0xD6A03E,B,3,j=.02)]
    for k in range(5): ms.append(rod(RG,[V(-.96+.48*k,1.44,-hz-.24),V(-.96+.48*k,1.44,-hz+.2)],[.055,.055],WD3,B,6))
    # дверь под аркой
    a=np.linspace(0,np.pi,9);arc=np.array([V(-.42+np.cos(t)*.32,.86+np.sin(t)*.32,-hz-.06) for t in a]);ms.append(rod(RG,[V(-.10,.02,-hz-.07)]+list(arc)+[V(-.74,.02,-hz-.07)],[.06]*11,0x2E8A8C,B,6))
    ms+=[box((-.42+(k-1)*.18,.50,-hz-.03),(.085,.50+(.13 if k==1 else .04),.03),(0x7A5232,0x8A6040,0x74492C)[k]) for k in range(3)]+[rock(RG,V(-.24,.52,-hz-.09),(.035,.035,.03),0xD6A03E,B,5,j=.03)]
    ms+=pane(.52,.92,-hz-.03,.15,.22,frame=0x2E8A8C);ms+=[rod(RG,[V(.52+x,.72,-hz-.09),V(.52+x,1.12,-hz-.09)],[.012,.012],WD2,B,4) for x in(-.08,.08)]
    # полотно от солнца
    P=lambda u,v:V(.08+.98*u,1.44-.34*v-.06*np.sin(np.pi*u)-.05*np.sin(np.pi*v),-hz-.02-.64*v)
    ms+=[cloth(P,14,5,lambda u,v:(0xC4402E,0xF0DEB8)[int(u*7)%2],.55,shade=lambda u,v:1.06-.16*np.sin(np.pi*v)-.10*(1-v)),fringe(P,7,lambda i:(0xC4402E,0xF0DEB8)[i%2],.13,trim=0xD6A03E)]
    ms+=[rod(RG,[V(x,0,-hz-.60),V(x,1.10,-hz-.61)],[.030,.026],WD3,B,5) for x in(.16,.98)]
    # лестница на крышу
    for sg in(-1,1): ms.append(rod(RG,[V(hx+.34,0,.30+sg*.17),V(hx-.06,2.02,.30+sg*.15)],[.030,.026],WD3,B,5))
    ms+=[rod(RG,[V(hx+.34-.40*t,2.02*t,.12),V(hx+.34-.40*t,2.02*t,.48)],[.022,.022],WD,B,4) for t in np.linspace(.12,.90,6)]
    g=np.arange(10)*2*np.pi/10
    for x,z,k_,col in((1.06,-hz-.24,.9,0xC67A4A),(-1.10,-hz-.22,1.05,0xB8683E)): rq=lambda y,r:np.c_[x+np.cos(g)*r*k_,np.full(10,y*k_),z+np.sin(g)*r*k_];ms.append(loft(RG,[rq(.02,.11),rq(.20,.22),rq(.42,.20),rq(.56,.09),rq(.64,.12),rq(.645,.08)],[col,tuple_mix(col,1.1),0x2E8A8C,col,col],B,crease=30))
    ms+=[rod(RG,[V(.42,1.80,.46),V(1.02,1.80,.52)],[.10,.10],0xC8402E,B,8),rod(RG,[V(.46,1.80,.20),V(.98,1.80,.24)],[.09,.09],0x2E8A8C,B,8)];s.mesh(ms,.6,dist=.8);return s.save('house3')
def house4():
    """кузница горы: чёрный базальт в железных скобах, крыша из листов, в горне огонь"""
    s=S();rng=np.random.default_rng(4040);hx,hz=1.30,.98;ms=[];cols=(0x5A5262,0x4A4452,0x6A6070,0x544C5C);ms.append(box((0,.74,.06),(hx-.10,.74,hz-.14),0x3A3440))
    for row in range(5):
        y=.15+.29*row
        for sg in(-1,1):
            n=5;off=.5*(row%2)
            for k in range(n+(row%2)):
                l,r=max(-1,-1+2*(k-off)/n),min(1,-1+2*(k+1-off)/n);w=(r-l)/2*hx;x=(l+r)/2*hx
                if w<.05 or sg<0 and abs(x-.42)<.50+w*.4 and y<1.12: continue
                ms.append(box((x,y,sg*hz),(w*.95,.132,.11*rng.uniform(.9,1.2)),tuple_mix(cols[int(rng.integers(4))],rng.uniform(.93,1.08))))
            for k in range(4): ms.append(box((sg*hx,y,-hz+hz*2*(k+.5)/4),(.11*rng.uniform(.9,1.15),.132,hz/4*.95),tuple_mix(cols[int(rng.integers(4))],rng.uniform(.90,1.04))))
    # горн за широкой аркой
    ms+=[lit(box((.42,.52,-hz+.22),(.46,.50,.04),0xFF8A2E),.9),lit(box((.42,.24,-hz+.08),(.40,.10,.12),0xFFB44A),.95)]+[rock(RG,V(.42+x,.36,-hz+.06),(.09,.07,.08),0x2E2830,B,4041+i,j=.18) for i,x in enumerate((-.30,-.10,.12,.31))]
    a=np.linspace(0,np.pi,8);
    for i in range(7): t=(a[i]+a[i+1])/2;ms.append(slat((.42+np.cos(t)*.56,.66+np.sin(t)*.48,-hz-.05),(.13,.10,.13),cols[i%4],turn(0,0,np.degrees(t)-90)))
    for sg in(-1,1): ms+=[box((.42+sg*.56,.33,-hz-.05),(.10,.33,.13),0x6A6070),box((sg*(hx-.02),.74,-hz+.02),(.05,.76,.14),IRN)]
    ms+=door(-.70,-hz-.10,.25,.56,0x4E4450,IRN,knob=0xC8A24A)+[box((0,1.50,sg*hz),(hx+.06,.06,.14),IRN) for sg in(-1,1)]
    ms+=tri(hx-.02,hz-.02,1.52,2.18,0x544C5C,.07)+roof(rng,4,hx,hz+.34,1.40,2.28,5,8,.18)
    for sg in(-1,1):
        for k in range(5): ms+=[rock(RG,V(-1.20+.60*k,1.66+.30*j,sg*(hz+.34)*(1-(.26+.30*j)/.88)*1.0),(.035,.03,.035),0xC8A24A,B,7,j=.02) for j in range(2)]
    ms+=chimney(rng,.42,.10,1.9,3.06,(0x5A5262,0x4A4452,0x6A6070),.25,True)+[box((.42,2.36,.10),(.29,.04,.29),IRN),box((.42,2.86,.10),(.29,.04,.29),IRN)]
    ms+=[rod(RG,[V(1.05,0,-hz-.34),V(1.02,1.0,-hz-.16)],[.03,.028],WD2,B,5),box((1.02,1.02,-hz-.15),(.17,.08,.08),IRN,0,0,8)];s.mesh(ms,.6,dist=.8);return s.save('house4')
def house5():
    """сторожка погоста: перекошенные доски, острая лиловая крыша, свеча в круглом окне, ворон на коньке"""
    s=S();rng=np.random.default_rng(4050);hx,hz=1.05,.98;ms=footing(rng,hx,hz,(0x7C8380,0x6E7572,0x8C9390));lean=lambda ms:ms
    ms.append(box((0,.86,0),(hx-.06,.80,hz-.06),0x4A524E))
    for sg in(-1,1):
        for k in range(9): x=-hx+.02+2*hx*(k+.5)/9;ms.append(box((x,.86+rng.uniform(-.04,.04),sg*(hz-.02)),(hx/9*.92,.78,.04),tuple_mix(0x74807A,rng.uniform(.80,1.12)),0,0,rng.uniform(-2,2)))
        for k in range(8): z=-hz+.02+2*hz*(k+.5)/8;ms.append(box((sg*(hx-.02),.86+rng.uniform(-.04,.04),z),(.04,.78,hz/8*.92),tuple_mix(0x6A766F,rng.uniform(.80,1.10)),0,rng.uniform(-2,2),0))
    ms+=[box((sx*(hx+.01),.86,sz*(hz+.01)),(.07,.84,.07),0x4A3E3A) for sx in(-1,1) for sz in(-1,1)]
    ms+=move(tri(hz-.03,hx-.03,1.62,3.02,0x5C6862,.05)+roof(rng,5,hz,hx+.34,1.36,3.20,7,7,.22,bend=.12),turn(90))
    ms.append(rod(RG,[V(0,3.28,-hz-.32),V(.05,3.20,-.2),V(-.04,3.24,.4),V(0,3.26,hz+.28)],[.07,.065,.065,.07],0x3A2E42,B,6))
    q=np.arange(12)*np.pi/6;rg=lambda r,z:np.c_[np.cos(q)*r,1.98+np.sin(q)*r,np.full(12,z)];ms+=[lit(loft(RG,[rg(.24,-hz-.05),rg(.24,-hz-.09)],0xFFC45A,B),.85),rod(RG,[V(np.cos(a)*.27,1.98+np.sin(a)*.27,-hz-.08) for a in np.linspace(0,2*np.pi,13)],[.045]*13,0x4A3E3A,B,5),box((0,1.98,-hz-.11),(.018,.25,.012),0x4A3E3A),box((0,1.98,-hz-.11),(.25,.018,.012),0x4A3E3A)]
    ms+=door(-.34,-hz-.05,.27,.60,0x5E4A40,0x4A3E3A,knob=0xB8B4A4)+pane(.54,.94,-hz-.04,.16,.18,0xFFC45A,0x4A3E3A)+[box((.54,1.0,-hz-.10),(.30,.05,.02),0x5E4A40,0,0,-14)]
    ms+=lampon(-.88,1.30,-hz-.26,1.7,0x8CFFC8)
    # ворон
    c=V(.02,3.44,-.72);ms+=[sculpt(RG,[ell(tuple(c),(.10,.10,.17),0x2A2630,B,k=.03),ell(tuple(c+V(0,.11,-.13)),(.07,.07,.075),0x332E3A,B,k=.03)],.03,160,noise=0,crease=30),rod(RG,[c+V(0,.11,-.19),c+V(0,.09,-.30)],[.025,.003],0x6E6A5A,B,4),box(tuple(c+V(0,-.02,.20)),(.05,.012,.10),0x221E28,0,-14)]
    ms+=chimney(rng,.52,.40,2.0,3.10,(0x7C8380,0x6E7572),.16)+[box((.94,.62,-hz-.16),(.02,.62,.02),WD2,0,-7),box((.94,1.18,-hz-.02),(.15,.18,.012),IRN,0,-7)];s.mesh(ms,.6,moss=(0x5E7A48,.985,4.),dist=.8);return s.save('house5')
# ---------- Сараи ----------
def shed(kind):
    """навес на столбах: дрова, плиты, снопы, руда или ящики могильщика — у каждой земли своё"""
    s=S();rng=np.random.default_rng(4100+kind);P=(WD2,0x6E6456,0x4E382A,WD3,IRN,0x4A3E3A)[kind];ms=[]
    for sx in(-1,1): ms+=[rod(RG,[V(sx*.92,-.04,.52),V(sx*.92,1.22,.52)],[.055,.048],P,B,6),rod(RG,[V(sx*.92,-.04,-.56),V(sx*.92,1.56,-.56)],[.055,.048],P,B,6)]
    ms+=[rod(RG,[V(-1.02,1.56,-.56),V(1.02,1.56,-.56)],[.045,.045],P,B,5),rod(RG,[V(-1.02,1.22,.52),V(1.02,1.22,.52)],[.045,.045],P,B,5)]
    s.mesh(cover(rng,kind,plane((-1.16,1.74,-.96),(1.16,1.74,-.96),(1.16,1.21,.90),(-1.16,1.21,.90),sag=.05),5,8),.6,moss=None if kind!=0 else (0x7A9440,.99,4.),dist=.6)
    if kind in(0,2,5):      # поленница
        for y in range(4):
            for k in range(7-(y%2)): x=-.76+.255*k+.127*(y%2);z=rng.uniform(-.03,.03);c=tuple_mix((0x8A5E3A,0x74503A,0x74503A,0,0,0x6A5A50)[kind],rng.uniform(.85,1.12));ms.append(rod(RG,[V(x,.13+.215*y,-.38+z),V(x,.13+.215*y,.40+z)],[.118,.118],c,B,7));ms.append(rod(RG,[V(x,.13+.215*y,-.395+z),V(x,.13+.215*y,-.39+z)],[.092,.092],0xE0B884 if kind!=5 else 0xB8A890,B,7))
        ms+=[rod(RG,[V(.62,.02,-.86),V(.44,.72,-.62)],[.022,.020],WD3,B,5),slat((.44,.72,-.63),(.12,.07,.020),IRN,turn(8,0,-12))]
    if kind==1:     # тёсаные плиты
        for k in range(5): ms.append(box((-.42+.02*k,.09+.155*k,.0),(.36,.07,.34),(0xBDB09A,0xAC9F8D,0xCBBFA8)[k%3],rng.uniform(-6,6)))
        ms+=[box((.46,.22,.04),(.26,.22,.26),0xB3A692,12),box((.46,.52,.04),(.20,.08,.20),0xCBBFA8,-8)]
    if kind==3:     # снопы и кувшин
        for x,z in((-.55,.1),(-.05,.16),(.42,.06)): ms+=[rod(RG,[V(x,.0,z),V(x,.36,z),V(x+.03,.74,z)],[.19,.10,.20],0xB08836,B,8),rod(RG,[V(x,.33,z),V(x,.41,z)],[.135,.135],ROPE,B,8),bundle(rng,(x,.40,z),(x,.0,z),(.09,.13,.20),0,15,STRAW,L=.30,W=.055,rows=1),bundle(rng,(x,.36,z),(x+.03,.80,z),(.10,.17,.24),0,16,(0xE2BE5C,0xD8B254,0xCFA544),L=.27,W=.055,rows=1,k=(.6,1.,1.2))]
    if kind==4:     # руда и угли
        for k in range(16): a=k*2.4;r=.62*np.sqrt((k+.5)/16);m=rock(RG,V(-.2+np.cos(a)*r,.12+.30*(1-r/.62),np.sin(a)*r*.6),np.array([.17,.14,.16])*rng.uniform(.8,1.15),(0x4A4450,0x3A3440,0xFF8A2E,0x59525F)[k%4],B,4110+k,j=.18);m.em[:]=.9 if k%4==2 else 0;ms.append(m)
        ms+=[box((.62,.17,.06),(.22,.17,.24),0x59525F,8),box((.62,.36,.06),(.18,.03,.20),0xC8A24A,8)]
    s.mesh(ms,.6,moss=((0x7A9440,.985,4.),(0x72823F,.985,4.),(SNOW,.80,4.),None,None,(0x5E7A48,.985,4.))[kind],dist=.6);return s.save(f'shed{kind}')
# ---------- Доска заказов ----------
def sheet(rng,x,y,w,h,kind,tilt):
    """листок: 0 — зверь и строчки, 1 — разыскивается, с красной печатью"""
    r=turn(0,0,tilt);at=lambda a,b,z=0:tuple(r.apply(V(a,b,0))+V(x,y,-.085-z));o=[slat(at(0,0),(w,h,.010),tuple_mix(PAPER,rng.uniform(.92,1.05)),r),rock(RG,V(*at(0,h*.86,.018)),(.018,.018,.012),0xB8322A if kind else IRN,B,2,j=.02)]
    m=rock(RG,V(0,0,0),(w*.44,h*.27,.010),SKETCH,B,int(rng.integers(1e6)),j=.10,bev=.9);m.v=r.apply(m.v)+V(*at(0,h*.24,.012));o.append(m)
    for sg in(-1,1): o.append(slat(at(sg*w*.30,h*.52,.012),(w*.10,h*.13,.007),SKETCH,turn(0,0,tilt-sg*24)))
    for k in range(2+kind): o.append(slat(at(0,-h*(.24+.21*k),.012),(w*(.66 if k%2 else .52),h*.045,.004),0xB8322A if kind and k==0 else 0x8A7450,r))
    if kind: o+=[slat(at(-w*.12,h*.26,.026),(.022,.016,.004),PAPER,r),slat(at(w*.12,h*.26,.026),(.022,.016,.004),PAPER,r)]
    return o
def board(kind):
    s=S();rng=np.random.default_rng(4200+kind);P=(WD2,0x6E6456,0x4E382A,WD3,IRN,0x4A3E3A)[kind];Q=(0xA87B4C,0x9A8E7C,0x8A6242,0xC9A06A,0x7A6A62,0x7C8078)[kind];ms=[]
    for sx in(-1,1): ms+=[rod(RG,[V(sx*.80,-.05,0),V(sx*.80,1.98,0)],[.075,.062],P,B,7)]+[rock(RG,V(sx*.80+np.cos(q)*.13,.05,np.sin(q)*.13),(.09,.08,.08),(0x88908F,0xAC9F8D,0x8296AA,0xD0B07C,0x5A5262,0x7C8380)[kind],B,4210+k,j=.14) for k,q in enumerate(np.arange(4)*1.57)]
    for k in range(5): ms.append(box((0,.72+.215*k,0),(.79,.102,.035),tuple_mix(Q,rng.uniform(.88,1.10)),0,0,rng.uniform(-.8,.8)))
    ms+=[box((0,.58,-.02),(.86,.04,.065),P),box((0,1.72,-.02),(.86,.04,.065),P)]
    ms+=sheet(rng,-.50,1.18,.185,.27,0,5)+sheet(rng,.0,1.14,.205,.33,1,-2)+sheet(rng,.51,1.20,.185,.26,0,-6)
    if kind==3:     # полосатое полотно вместо крыши
        for sg in(-1,1): pl=lambda u,v,sg=sg:V(-1.0+2.0*u,2.22-.24*v-.03*np.sin(np.pi*u)-.03*np.sin(np.pi*v),sg*.40*v);ms+=[cloth(pl,16,4,lambda u,v:(0xC4402E,0xF0DEB8)[int(u*8)%2],.55,shade=lambda u,v:1.08-.18*v),fringe(pl,8,lambda i:(0xC4402E,0xF0DEB8)[i%2],.12,trim=0xD6A03E)]
        ms.append(rod(RG,[V(-1.06,2.235,0),V(1.06,2.235,0)],[.034,.034],WD3,B,6))
    else: ms+=roof(rng,kind,.86,.36,1.94,2.22,1,8,.16,ridge=False,snowy=.55)+[rod(RG,[V(-1.05,2.25,0),V(1.05,2.25,0)],[.042,.042],0xC9D7EA if kind==2 else P,B,6)]
    if kind==5: ms+=[rock(RG,V(0,2.36,-.02),(.10,.105,.12),0xE4D8BE,B,8,j=.05)]+[rock(RG,V(sg*.040,2.37,-.125),(.026,.030,.016),0x2A2630,B,9,j=.02) for sg in(-1,1)]
    ms+=lampon(.98,1.62,-.10,1.8,0x8CFFC8 if kind==5 else 0xFF9A3A if kind==4 else 0xFFC45A)+[rod(RG,[V(.80,1.72,0),V(.98,1.76,-.04),V(.98,1.66,-.09)],[.022,.020,.014],IRN,B,5)]
    ms+=[box((-.62,.10,-.16),(.16,.09,.12),P,18)];s.mesh(ms,.55,moss=(SNOW,.72,5.) if kind==2 else None,dist=.5);return s.save(f'board{kind}')
# ---------- Пожитки ----------
def barrel(x,y,z,k=1.,col=WD,hoop=IRN,full=None,lying=False):
    """бочка: клёпки разного тона, четыре обруча, края клёпок стоят над дном"""
    n=12;q=np.arange(n)*2*np.pi/n;R_=lambda h:.200+.056*np.sin(np.pi*np.clip(h/.64,0,1))**.8;rg=lambda h,r:np.c_[np.cos(q)*r*k,np.full(n,h*k),np.sin(q)*r*k]
    b=loft(RG,[rg(h,R_(h)) for h in(0,.16,.32,.48,.64)]+[rg(.645,.172),rg(.585,.168)],[col,tuple_mix(col,1.06),tuple_mix(col,1.12),tuple_mix(col,1.04),tuple_mix(col,1.25),full or 0x3E2C20],B,crease=28)
    c=b.v[b.f].mean(1);g=np.round((np.arctan2(c[:,2],c[:,0])/(2*np.pi)*n-.5)).astype(int)%n;w=np.hypot(c[:,0],c[:,2])>.17*k;b.fc=np.where(w[:,None],np.clip(b.fc*np.array([.84,1.06,.95,1.12,.88,1.02])[g%6][:,None],0,1),b.fc)
    m=[b]+[loft(RG,[rg(h-u,R_(h-u)+.003),rg(h-u,R_(h-u)+.017),rg(h+u,R_(h+u)+.017),rg(h+u,R_(h+u)+.003)],[tuple_mix(hoop,.8),hoop,tuple_mix(hoop,1.15)],B,cap=False,crease=20) for h,u in((.065,.026),(.185,.019),(.455,.019),(.575,.026))]
    return move(m,R.from_euler('x',90,degrees=True) if lying else None,(x,y,z))
def crate(rng,x,y,z,h,yaw,col=0xA87B4C):
    o=[box((0,h,0),(h*.94,h*.94,h*.94),tuple_mix(col,.72))]
    for sg in(-1,1):
        o+=[box((sg*h*.86,h,sz*h*.95),(h*.13,h,h*.06),col) for sz in(-1,1)]+[box((0,h+sg*h*.86,sz*h*.95),(h,h*.13,h*.06),tuple_mix(col,1.06)) for sz in(-1,1)]+[box((sg*h*.95,h+q*h*.86,0),(h*.06,h*.13,h),tuple_mix(col,.94)) for q in(-1,1)]
    o+=[box(((-.66+.44*k)*h,2*h,0),(h*.20,h*.05,h),tuple_mix(col,rng.uniform(.94,1.1))) for k in range(4)];return move(o,turn(yaw),(x,y,z))
def barrels(kind):
    s=S();rng=np.random.default_rng(4300+kind);c=(WD,0x59525F)[kind];ms=barrel(-.30,0,.10,1.05,c,(IRN,0xC8A24A)[kind])+barrel(.28,0,.26,.95,tuple_mix(c,.9),(IRN,0xC8A24A)[kind],None if kind else 0xD9482A)
    ms+=crate(rng,.22,0,-.32,.20,14,(0xA87B4C,0x6A5A5A)[kind])
    if kind==0: ms+=[rock(RG,V(.28+np.cos(a)*r,.60,.26+np.sin(a)*r),(.06,.055,.06),(0xD9482A,0xE8A23A)[i%2],B,4310+i,j=.05) for i,(a,r) in enumerate(((0,.09),(1.3,.09),(2.5,.09),(3.8,.09),(5.1,.09),(0,0)))]+[sculpt(RG,[ell((-.42,.17,-.38),(.19,.20,.17),0xC9B084,B,k=.05),ell((-.42,.38,-.38),(.07,.08,.07),0xB89E70,B,k=.04)],.045,200,noise=.012,crease=24)]
    else: ms+=[lit(rock(RG,V(.22+x,.44,-.32+z),(.08,.06,.07),0xFF9A3A,B,4320+i,j=.16)) for i,(x,z) in enumerate(((-.07,-.05),(.07,.02),(-.01,.09)))]+[rod(RG,[V(-.50,.06,-.40),V(-.16,.06,-.52)],[.06,.06],0x8A8490,B,6),rod(RG,[V(-.52,.06,-.26),V(-.18,.06,-.36)],[.06,.06],0x7A7480,B,6)]
    s.mesh(ms,.6,dist=.5);return s.save(f'barrels{kind}')
def jars():
    s=S();rng=np.random.default_rng(4330);ms=[];q=np.arange(12)*np.pi/6
    for x,z,k,col in((-.28,.16,1.25,0xC67A4A),(.26,.22,1.0,0xD89A62),(.02,-.24,.85,0xB8683E)): rg=lambda y,r:np.c_[x+np.cos(q)*r*k,np.full(12,y*k),z+np.sin(q)*r*k];ms.append(loft(RG,[rg(.02,.11),rg(.20,.22),rg(.42,.20),rg(.56,.09),rg(.64,.12),rg(.645,.08)],[col,tuple_mix(col,1.1),0x2E8A8C,col,col],B,crease=30))
    rg=lambda y,r:np.c_[.44+np.cos(q)*r,np.full(12,y),-.28+np.sin(q)*r];ms.append(loft(RG,[rg(.03,.15),rg(.24,.21),rg(.245,.17),rg(.19,.16)],[0xC9A15A,0xB58945,0x6B4A2E],B,crease=30));ms+=[rock(RG,V(.44+np.cos(a)*r,.25,-.28+np.sin(a)*r),(.065,.06,.065),0xE8782A,B,4340+i,j=.05) for i,(a,r) in enumerate(((0,.09),(1.3,.09),(2.5,.09),(3.8,.09),(5.1,.09),(0,0)))]
    ms.append(rod(RG,[V(-.62,.09,-.10),V(-.34,.09,-.42)],[.09,.09],0xC8402E,B,8));s.mesh(ms,.6,dist=.5);return s.save('jars0')
def garden():
    """грядка с капустой и тыквами за низкой плетёной оградой"""
    s=S();rng=np.random.default_rng(4350);ms=[]
    for z in(-.36,0,.36): ms.append(sculpt(RG,[ell((0,.02,z),(1.02,.11,.15),0x6A4A34,B,k=.04)],.07,160,noise=.02,nf=8,seed=int(z*10)+9,crease=20))
    for k in range(4):
        x=-.72+.48*k;ms.append(rock(RG,V(x,.17,-.36),(.11,.10,.11),0x9CC25A,B,4351+k,j=.06))
        for a in np.arange(5)*1.257: ms.append(rock(RG,V(x+np.cos(a)*.11,.12,-.36+np.sin(a)*.11),(.085,.075,.03),(0x6E9A42,0x7CAA4A)[int(a*3)%2],B,4360+k,turn(90-np.degrees(a)),j=.10))
    for k,(x,z,q) in enumerate(((-.62,.34,1.2),(-.08,.02,.9),(.42,.36,1.05),(.74,.0,.8),(-.70,.0,.7))):
        ms+=[rock(RG,V(x+np.cos(a)*.07*q,.13*q+.03,z+np.sin(a)*.07*q),(.085*q,.11*q,.085*q),(0xE8782A,0xD96A22)[i%2],B,4370+k,j=.03,bev=1.) for i,a in enumerate(np.arange(5)*1.257)]+[rod(RG,[V(x,.24*q+.03,z),V(x+.03,.32*q+.03,z)],[.018,.014],0x5E7A34,B,4)]
    for x in np.linspace(-1.12,1.12,7):
        for sg in(-1,1): ms.append(rod(RG,[V(x,-.03,sg*.62),V(x,.34+.03*np.sin(x*9),sg*.62)],[.026,.022],WD2,B,4))
    for sg in(-1,1):
        for y in(.13,.25): ms.append(rod(RG,[V(x,y+.012*np.sin(x*8),sg*.62+.022*(-1)**i) for i,x in enumerate(np.linspace(-1.12,1.12,7))],[.020]*7,WD3,B,4))
        ms+=[rod(RG,[V(sg*1.12,y,-.62),V(sg*1.12,y,.62)],[.020,.020],WD3,B,4) for y in(.13,.25)]
    s.mesh(ms,.55,dist=.4);return s.save('garden0')
BUILD={**{f'house{k}':(globals()[f'house{k}'],) for k in range(6)},**{f'shed{k}':(shed,k) for k in range(6)},**{f'board{k}':(board,k) for k in range(6)},'barrels0':(barrels,0),'barrels1':(barrels,1),'jars0':(jars,),'garden0':(garden,)}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L or n.rstrip('0123456789_') in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
