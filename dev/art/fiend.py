"""Лица нечисти: бесы, гоблины, духи, великаны, мертвецы. Те же кости Maw и Lids, что у зверей (maw.py),
только на скелете человека: клипы общие, глаза закрывает и пасть открывает игра."""
from maw import *
def jaw(r,h,k=1.,y=-.060,z=.020,eyes=True): return hinge(r,eyes,Maw=('Head',V(*h)+V(0,y,z)*k))
def eyes_at(r,c,rad,iris,out=14,up=2,**kw):
    """глаза в заданном месте, а не на шкуре: под маской, в прорези, в капюшоне. c — у правой (+x) стороны"""
    o=[]
    for s,b in((1,'LidsL'),(-1,'LidsR')): i=r.i(b);r.pos[i]=V(s*c[0],c[1],c[2]);r.rot[i]=R.from_euler('yx',[s*out,-up],degrees=True);o.append(orb(r,c,s,rad,iris,out=out,up=up,lite=True,**kw))
    return [q for l in o for q in l]
def shift(r,m,k,a='Head',b='Maw'):
    """часть веса кости a уходит на кость b: k — доля в каждой точке"""
    i=r.i(a);j=r.i(b);d=m.w[:,i]*k;m.w=m.w.copy();m.w[:,j]+=d;m.w[:,i]-=d;return m
def plain(r,m,n):
    """лицо снова одним куском с головой: лишние кости отрезаны, осталось n первых"""
    h=r.i('Head');m.w=m.w.copy();m.w[:,h]+=m.w[:,n:].sum(1);m.w=m.w[:,:n];return m
def flatten(*a):
    o=[]
    for q in a: o+=flatten(*q) if isinstance(q,(list,tuple)) else [q]
    return o
def grim(r,h,k,skin,dark,light,iris,lid=None,ear=1.,nose=1.,throat=0xFF7A2A,glow=.7,cell=.0145,tris=760,fire=.85,lip=0x1C1216,extra=(),tooth=0xFFF3D6,low=((.60,.050,.013),(.86,.016,.009)),teeth=((.93,.013,.008),(.74,.022,.010),(.52,.017,.009))):
    """морда беса: скулы, надбровья, острый подбородок, широкая пасть с жаром внутри"""
    e=lambda x,y,z:V(*h)+V(x,y,z)*k;E_=lambda c,q,col,rot=None,kk=.03,**w:ell(c,tuple(np.array(q)*k),col,'Head',*(() if rot is None else (rot,)),k=kk*k,**w)
    ps=[E_(e(0,.030,-.004),(.122,.126,.134),skin,kk=.04),E_(e(0,-.066,.050),(.090,.064,.086),skin,kk=.045),cone(e(0,-.108,.088),e(0,-.150,.112),.032*k,.012*k,skin,'Head',k=.022*k)]
    for s in(-1,1): ps+=[cone(e(s*(.100 if ear else .076),.088 if ear else .074,.078 if ear else .104),e(s*.012,.044,.132),(.023 if ear else .019)*k,.020*k,dark,'Head',k=.018*k),E_(e(s*.082,-.020,.074),(.034,.021,.034),light,kk=.022),E_(e(s*.046,.018,.142),(.029,.022,.024),dark,kk=.012,sub=True)]
    if ear: ps+=[cone(e(s*.112,.028,-.012),e(s*(.12+.16*ear),.075+.045*ear,-.05-.03*ear),.040*k,.004,skin,'Head',k=.02*k,flat=(1,1,.5)) for s in(-1,1)]
    ps+=[cone(e(0,.030,.122),e(0,-.026,.150),.014*k,.019*k*nose,skin,'Head',k=.014*k)]+[E_(e(s*.011,-.034,.166),(.006,.008,.009),dark,kk=.004,sub=True) for s in(-1,1)]+list(extra)
    m=sculpt(r,ps,cell*k,tris,crease=36)
    return [gape(r,m,(h[1]-.066*k,h[2]+.020*k),.04,teeth=[(f,L*k,q*k) for f,L,q in teeth],low=[(f,L*k,q*k) for f,L,q in low],lip=lip,skin=throat,tongue=tuple_mix_(dark,.9),tooth=tooth,line=.006*k,glow=glow,arch=.40)]+[gaze(r,m,e(.047,.020,.128),.028*k,iris,out=17,up=3,sink=.30,glow=fire,lid=lid or dark,frown=26,open_=26,pupil=(8,24))]
def tuple_mix_(c,k): a=np.clip(hexc(c)*k*255,0,255).astype(int);return int(a[0])<<16|int(a[1])<<8|int(a[2])
