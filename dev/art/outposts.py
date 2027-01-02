"""Лагеря врагов ярче: каменоломня (крашеные доски), огнепоклонники (пики на горячем базальте), погост (кованые пики со свечами), камни берега лавы.
outposts.py [имена]; потом lean.py env/ИМЯ, matter.py ИМЕНА, trim.py ИМЯ:4, press.py env/ИМЯ. Вышки tower1 и tower2 строит bandits.tower(1|2)."""
from ramparts import *
def drapery(rng,q,at,w,h,kind):
    """полотнище на перилах: складки, кайма, снизу зубцы. kind 0 алое с языком пламени, 1 лиловое с завитком"""
    cl,dk,hm,mk=((0xD8402C,0x9A2622,0xFFC04A,0xFFD87A),(0x8A5AC8,0x5A3A94,0xE8D49A,0xF4ECD8))[kind];n,m=9,7;G=[];C=[]
    for r in range(m):
        y=-h*r/(m-1)
        for j in range(n):
            u=j/(n-1)*2-1;f=np.sin(j*1.55+.6)*(.018+.030*r/(m-1));e=(.16*(1-abs((j%4)-2)/2) if r==m-1 else 0);G.append((u*w/2*(1-.03*r/(m-1)),y-e,f+.02));c=hexc(cl)*(1+.55*f*12*.5)
            if r in(0,m-1) or j in(0,n-1): c=hexc(hm)
            elif f<0: c=hexc(cl)*.62+hexc(dk)*.38
            C.append(c)
    G=np.array(G).reshape(m,n,3);C=np.clip(np.array(C).reshape(m,n,3),0,1);o=[]
    for d,fl in((0,False),(-.012,True)): o.append(sheet(RG,G+V(0,0,d),C*(1 if d==0 else .8),B,0.,wrap=False,flip=fl,crease=80))
    if kind==0:
        for x,l,t in((0,.44,0),(-.11,.28,-.4),(.11,.28,.4)): P=[(x-.06,-h*.72),(x-.075+t*.04,-h*.72+l*.35),(x+t*.16,-h*.72+l),(x+.075+t*.04,-h*.72+l*.35),(x+.06,-h*.72)];v=np.array([(a,b,.072) for a,b in P]);o.append(solid(RG,v,[[0,4,1],[1,4,3],[1,3,2]],mk,B,0,70))
    else:
        t=np.linspace(0,9.2,15);R0=.030+.020*t;P=np.c_[np.cos(t)*R0,-h*.48+np.sin(t)*R0,np.full(15,.070)];v=[];F=[]
        for k in range(15): d=unit(P[min(k+1,14)]-P[max(k-1,0)]);s=V(-d[1],d[0],0)*.021*(1-.4*k/14);v+=[P[k]-s,P[k]+s]
        for k in range(14): F+=[[2*k,2*k+2,2*k+1],[2*k+1,2*k+2,2*k+3]]
        v=np.array(v);F=np.array(F);N=np.cross(v[F[0,1]]-v[F[0,0]],v[F[0,2]]-v[F[0,0]]);o.append(solid(RG,v,F if N[2]>0 else F[:,::-1],mk,B,0,70))
    for a in o: a.v=q.apply(a.v+np.array(at,float))
    for a in o:
        if getattr(a,'nn',None) is not None: a.nn=q.apply(np.asarray(a.nn).reshape(-1,3)).reshape(-1,3,3)
    return o
def slag(i):
    """камень берега лавы: низкие оплывшие глыбы, снизу докрасна, сверху корка"""
    s=S();rng=np.random.default_rng(9900+i);o=[]
    for x,z,q,f in(((0,0,1.05,.52),(.78,.50,.55,.60),(-.74,.44,.44,.66)) if i==0 else ((-.16,0,.92,.64),(.66,-.34,.66,.50),(.30,.74,.38,.7))):
        for _ in range(9):
            try: m=PR.boulder((x,q*f*.52,z),(q,q*f,q*.86),0x5A4A56,int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=15,wear=1.10)[0];break
            except Exception: pass
        p=m.v[m.f].reshape(-1,3);y=np.clip(p[:,1]/(q*f*1.45),0,1);w=noise(p,(2.6,2.6,2.6),31+i);t=np.clip((.58+.40*(w-.5)*2-y)*3.0,0,1);c=(hexc(0x241C26)*(1-y[:,None])+hexc(0x3C323E)*y[:,None])*(.9+.25*w[:,None]);hot=hexc(0xF8480E)*(1-t[:,None])+hexc(0xFFB03A)*t[:,None];c=c*(1-t[:,None])+hot*t[:,None];m.cc=np.clip(c,0,1).reshape(-1,3,3);m.em=np.clip(t*1.1,0,.95).reshape(-1,3);o.append(m)
    s.mesh(o,.40,dist=.5);return s.save(f'slag{i}')
# ---------- каменоломня ----------
def scrap(i):
    import camps
    camps.GREY=(0xA8A09A,0xE2A63C,0x4A9CA6,0xC9BBA6);camps.RUST=(0xC8682E,0xB05426,0xDC7E3C);camps.SLT=(0x7C9AB6,0x8FAAC0,0x6484A4,0xA4BCCC);return camps.scrap(i)
# ---------- огнепоклонники ----------
def grate(i):
    """пики на базальтовых столбиках с раскалёнными стыками. 0 — вымпелы, 1 — щит с пламенем, 2 — череп"""
    import cult;from relics import skull0
    s=S();rng=np.random.default_rng(1700+i);ms=[];IR,IR2,BZ=0x4A4250,0x6E6474,0xE0A040;hot=(hexc(0xFF4A10),hexc(0xFFC850))
    for k in range(4):
        x=-.50+.335*k;h=(.40,.28,.46,.34)[(k+i)%4];ms.append(column(rng,x,rng.uniform(-.03,.03),.205,h,(0,0),step=(.16,.16),chips=1,plain=True,warm=.16,ash=.35));an=np.arange(6)*np.pi/3;ms.append(sheet(RG,[np.c_[x+np.cos(an)*.202,np.full(6,.08+d),np.sin(an)*.202] for d in(-.02,.018,.05)],np.array([np.tile(hot[w],(6,1)) for w in(0,1,0)]),B,(.9,1.,.8),flip=True))
    for k in range(5):
        x=-.52+.26*k;H=1.50+rng.uniform(-.06,.10)+(.18 if k==2 else 0);ln=rng.uniform(-.02,.02);e=V(x+ln,H-.22,0);ms.append(rod(RG,[V(x,.20,0),e],[.036,.031],IR,B,5,crease=20));ms.append(rod(RG,[e-V(0,.03,0),e+V(0,.03,0),e+V(0,.075,0)],[.040,.060,.030],BZ,B,6,crease=30));t=rod(RG,[e+V(0,.05,0),e+V(0,.14,0),e+V(0,.36,0)],[.030,.066,.001],[IR2,0xFF8A2A],B,4,crease=14);y=t.v[t.f][...,1];y=np.clip((y-e[1]-.10)/.24,0,1);t.cc=np.clip(hexc(0x7A6A78)*(1-y[...,None])+hexc(0xFF9A30)*y[...,None],0,1);t.em=.9*y;ms.append(t)
    for y in(.54,1.10): ms.append(rod(RG,[V(-.70,y,-.035),V(.70,y,-.035)],[.032,.032],IR2,B,4,crease=14))
    if i!=1: ms+=[rod(RG,[V(-.26*q-.26,.57,-.03),V(-.26*q+.26,1.07,-.03)],[.015,.015],IR2,B,4,crease=14) for q in(-1,1)]+[rod(RG,[V(-.26*q+.26,.57,-.045),V(-.26*q-.26,1.07,-.045)],[.015,.015],IR2,B,4,crease=14) for q in(-1,1)]
    if i==2: ms+=drapery(rng,EU(0,0,0),(0,1.13,.03),.44,.68,0)+drapery(rng,EU(0,180,0),(0,1.13,-.09),.44,.68,0)
    if i==1:
        an=np.linspace(0,2*np.pi,13)[:-1];ms.append(loft(RG,[np.array([V(np.cos(q)*r_,.86+np.sin(q)*r_,z_) for q in an]) for r_,z_ in((.32,.05),(.34,.10),(.28,.14),(.01,.18))],[IR,BZ,0xB4302A],B,cap=False,crease=16))
        for x,l,q in((0,.36,0),(-.09,.25,-.35),(.09,.25,.35)): m=rod(RG,[V(x,.68,.165),V(x+q*.05,.68+l*.35,.190),V(x+q*.12,.68+l*.7,.185),V(x+q*.10,.68+l,.165)],[.048,.056,.032,.002],[0xFF5A14,0xFF8A22,0xFFC24A],B,4,crease=12);m.em[:]=.9;ms.append(m)
    if i==2: ms+=list(flatten([skull0((0,1.80,0),1.05,180,True,170,0xFF8A22,-8)]))
    s.mesh(ms,.50,dist=.55);return s.save(f'grate{i}')
def flatten(x):
    for a in x:
        if isinstance(a,(list,tuple)): yield from flatten(a)
        else: yield a
# ---------- погост ----------
def bonefence(i):
    """камень под мхом, кованые пики с бронзой, зелёные свечи. 1 — череп с костями, 2 — рёбра"""
    import graves as GV
    s=S();rng=np.random.default_rng(3190+i);ms=[];IRN,IRN2,BZ=0x4C4A66,0x6A6886,0xC8A850
    for k in range(4): x=-.50+.335*k;ms.append(PR.block(rng,(x,.15+rng.uniform(-.02,.03),rng.uniform(-.02,.02)),(.160,.19+rng.uniform(0,.05),.19),(0xB4AAC4,0x9A92B4,0xC8C0D2,0xA89EBA)[(k+i)%4],.045,.35,turn(rng.uniform(-5,5)),True))
    for k in range(5):
        if i==2 and k in(1,2,3): continue
        x=-.52+.26*k;H=1.42+rng.uniform(-.08,.12)+(.16 if k==2 else 0);ln=rng.uniform(-.05,.05);e=V(x+ln,H-.20,0);ms.append(rod(RG,[V(x,.12,0),e],[.034,.030],IRN,B,5,crease=20));ms.append(rod(RG,[e-V(0,.03,0),e+V(0,.03,0),e+V(0,.07,0)],[.038,.058,.030],BZ,B,6,crease=30));ms.append(rod(RG,[e+V(0,.05,0),e+V(0,.13,0),e+V(0,.34,0)],[.026,.058,.001],0xA8B8B0,B,4,crease=14))
    for y in(.54,1.08): ms.append(rod(RG,[V(-.70,y,-.035),V(.70,y,-.035)],[.030,.030],IRN2,B,4,crease=14))
    for x in((-.36,.34) if i!=1 else (.50,)):                                # завитки ковки между пиками
        t=np.linspace(0,7.4,11);R0=.014+.012*t;ms.append(rod(RG,[V(x+.02+np.cos(a)*r,.80+np.sin(a)*r,-.01) for a,r in zip(t,R0)],[.014]*11,IRN2,B,4,crease=30)) if i!=2 else None
    for x,h in(((-.34,.16),(-.24,.10)) if i==0 else ((.36,.14),) if i==1 else ((.02,.17),(.13,.11),(-.10,.09))):
        y=.36;c=V(x,y,.10);ms.append(rod(RG,[c,c+V(0,h,0),c+V(0,h+.012,0)],[.040,.034,.022],[0xF2E8D0,0xE0D4B4],B,7,crease=40));m=rod(RG,[c+V(0,h,0),c+V(0,h+.045,0),c+V(.004,h+.13,0)],[.014,.030,.002],[0x7CFFB0,0xD8FFE0],B,5,crease=60);m.em[:]=.95;ms.append(m)
    if i==1: GV.put(s,GV.skull0((0,1.66,-.01),1.15,0,True)+GV.bone0((-.23,.58,-.095),(.23,1.02,-.095),.034)+GV.bone0((.23,.58,-.135),(-.23,1.02,-.115),.034))
    if i==2: GV.put(s,[GV.rib([V(0,.20,0),V(0,.80,.02),V(0,1.36,.02)],[.066,.052,.046],1.2,6,2)]+[GV.rib([V(sg*.02,1.24-.19*k,0),V(sg*.17,1.28-.19*k,-.10),V(sg*(.30-.02*k),1.14-.19*k,-.17),V(sg*(.27-.02*k),.96-.19*k,-.20)],[.030,.036,.030,.006],.9,5,2) for k in range(4) for sg in(-1,1)])
    s.mesh(ms,.55,moss=(GV.MOSSG,.84,2.2),dist=.55);return s.save(f'bonefence{i}')
def watch(k):
    import bandits;return bandits.tower(k)
if __name__=='__main__':
    ALL={**{f'slag{i}':(slag,i) for i in(0,1)},**{f'scrapwall{i}':(scrap,i) for i in range(3)},**{f'grate{i}':(grate,i) for i in range(3)},**{f'bonefence{i}':(bonefence,i) for i in range(3)},**{f'tower{i}':(watch,i) for i in(1,2)}}
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(*ALL[n])) for n in sys.argv[1:] or list(ALL)]:
            try: print(q.result())
            except Exception: import traceback;print(n,traceback.format_exc()[-900:])
