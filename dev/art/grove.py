"""Рыжий лес вблизи: гранитные валуны под мхом и ковёр опавшей листвы под каждым деревом.
grove.py [имена] собирает только нужное."""
from frost import *
from props import AUT,mush,foil,moss,upper
from flora import fern
from canyon import weather
GRANITE=dict(deep=0x4C4A4E,low=0x747068,top=0xA29C8E,pale=0x8C8478,sand=0x5E7A34,edge=0xD0C8B6)
def rockm(i):
    """гранитный валун: стёртые сколы, трещины сверху вниз, светлые рёбра (weather из canyon.py). Мох лежит подушками на пологих местах"""
    s=S();rng=np.random.default_rng(9400+i);g=[gauge(9410+10*i+k,13) for k in range(4)]
    if i==0:
        f=lambda p:smin(smin(tube(p,(-.10,-.3,0),(-.06,.50,.02),.74,.46,g[0]),tube(p,(.46,-.3,-.20),(.50,.26,-.18),.50,.32,g[1]),.03),smin(tube(p,(.58,-.3,.42),(.58,.08,.42),.32,.22,g[2]),tube(p,(-.56,-.3,.50),(-.56,.04,.52),.26,.18,g[3]),.02),.02)
        lo,hi,t=(-1.1,-.12,-1.0),(1.2,1.15,1.0),(.22,-.10)
    else:
        f=lambda p:smin(smin(tube(p,(.10,-.3,-.04),(.16,.74,0),.70,.36,g[0]),tube(p,(-.46,-.3,.18),(-.50,.34,.20),.52,.30,g[1]),.03),smin(tube(p,(.62,-.3,.40),(.62,.10,.42),.32,.20,g[2]),tube(p,(-.10,-.3,.66),(-.10,.02,.68),.26,.18,g[3]),.02),.02)
        lo,hi,t=(-1.1,-.12,-.9),(1.15,1.3,1.1),(-.30,.16)
    m=weather(f,lo,hi,.036,1100,71+i,.34,.035,t,.09,.030,GRANITE,0,0,foot=.20,crease=24,step=.45,moss=.80);s.mesh(m,.6,dist=.55)
    up=[q for q in upper(m,rng,900,.55) if q[0][1]>.12];moss(s,rng,up,3,.36,(0x66863A,0x74923F,0x5E7C36),'green',.11)
    if i==0: fern(s,-.30,.78,.60,rng);s.mesh(mush(V(.18,0,.72),1.3)+mush(V(.32,0,.80),.9),.4)
    else: fern(s,.80,-.10,.55,rng)
    for k in range(5):      # пара упавших листьев
        a=rng.uniform(0,6.28);r=rng.uniform(.80,1.08);d=V(np.cos(k*2.1),.1,np.sin(k*2.1));x=np.cross(d,V(0,1,0));x/=np.linalg.norm(x);foil(s,V(np.cos(a)*r,.05,np.sin(a)*r),d,x,V(0,1,0),.20,.075,hx(AUT[0][k%3]),V(0,1,0),(0,0),'oval')
    return s.save(f'rock{i}')
def bed(i):
    """листва под деревом той же породы: гуще у ствола, к краю реже"""
    s=S();rng=np.random.default_rng(9450+i);c=AUT[i]
    for k in range(76):
        a=k*2.39996+rng.uniform(-.3,.3);r=.30+1.75*np.sqrt((k+.5)/76)*rng.uniform(.75,1.12);q=rng.uniform(0,6.283)
        d=V(np.cos(q),rng.uniform(-.12,.22),np.sin(q));d/=np.linalg.norm(d);x=np.cross(d,V(rng.uniform(-.3,.3),1,rng.uniform(-.3,.3)));x/=np.linalg.norm(x);foil(s,V(np.cos(a)*r,.05+.05*rng.random(),np.sin(a)*r),d,x,np.cross(x,d),rng.uniform(.21,.30),rng.uniform(.080,.105),hx(c[k%3],rng.uniform(.62,1.08)),V(0,1,0),(0,0),'heart' if i<2 else 'oval')
    return s.save(f'leafbed{i}')
ALL=dict(rock0=(rockm,0),rock1=(rockm,1),**{f'leafbed{i}':(bed,i) for i in range(5)})
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
