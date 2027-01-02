"""Приметы шести арен крупно: ледяной трон, замёрзшие искатели, голова царя в песке, кладка скорпионов, гнездо Огнекрыла,
мамонт во льду, колода диких пчёл. Отлиты по формулам (kiln, colossi.pour), как сами боссы, а не сложены из гранёных кусков.
landmarks.py [имена]; потом lean.py env/ИМЯ, matter.py ИМЕНА, trim.py ИМЯ:6, press.py env/ИМЯ."""
from conifers import *
from colossi import smax,low,glowgem,lift,moss as cover,rime,strands_
from crowns import SILVER
from sculpt import hexc,M
from strata import dune,SANDY
from frost import shard
from molten import pool
from scipy.spatial.transform import Rotation as Rot
import colossi,sights as SI,effigy as EF,fungi as FG

import props as PR
KEEP=lambda v:1-PR.KEEP
def cast(*L): return [setattr(m,'calm',0.) or m for m in colossi.pour(list(L))]
def spun(m,r,at=(0,0,0)):
    m.v=r.apply(m.v)+V(*at);m.nn=None if m.nn is None else r.apply(m.nn.reshape(-1,3)).reshape(m.nn.shape);return m
def both(p): return (np.abs(p[0]),p[1],p[2])
SN=lambda:Mat(cloudy(0xFFFFFF,0xDCEAF8,6),shine=.25,edge=.5)
def ny_(f,p,e=.02): return (f((p[0],p[1]+e,p[2]))-f((p[0],p[1]-e,p[2])))/(2*e)
GOLDEN=lambda:Mat(cloudy(0xFFC648,0xD8902A,5),metal=True,rise=hammered(.5),rough=.22,edge=1.1)
# ---------------------------------------------------------------- перевал
def icethrone():
    """трон Хозяина Стужи: веер ледяных клинков за спиной, высокая спинка с камнем, подлокотники валиком, шкура на сиденье"""
    s=S();rng=np.random.default_rng(5800)
    def body(p):
        q=both(p);x,y,z=q
        st=low(box(q,(0,.07,.16),(1.06,.11,.92),.05),box(q,(0,.24,.10),(.86,.09,.72),.05));seat=box(q,(0,.50,.0),(.56,.24,.46),.06)
        arm=blend(box(q,(.70,.66,-.02),(.15,.44,.46),.06),tube(q,(.70,1.08,.30),.20,.19,0,.05),.05);foot=box(q,(.70,.36,.42),(.19,.12,.12),.04)
        bk=np.maximum(box(q,(0,1.30,-.42),(.66,1.02,.15),.06),(x*.62+(y-2.28)*.78)-.02);pan=np.maximum(box(q,(0,1.40,-.27),(.42,.70,.06),.04),(x*.62+(y-2.02)*.78)-.02);bk=smax(bk,-pan,.03)
        return low(st,seat,arm,foot,bk)
    def f(p):
        q=both(p);x,y,z=q;d=body(p)+.012*(fbm(p[0]*6,p[1]*6,p[2]*6,3)-.5);e=.030
        rim=np.maximum(np.abs(np.maximum(x-.47,(x*.62+(y-2.02)*.78)-.045))-.035,np.maximum(np.abs(z+.265)-.045,.72-y));sc=low(ring(q,(.895,1.08,.30),.135,.026,0),ball(q,(.895,1.08,.30),.060))
        band=low(np.maximum(box(q,(.70,.24+.02,-.02),(.185,.035,.50),.015),-9*np.ones_like(x)),box(q,(0,.745,.475),(.56,.030,.030),.012))
        g=crystal(p,(0,1.30,-.28),(0,1.86,-.28),.155,6,.30,.52,.0);g=low(g,crystal(p,(0,1.32,-.28),(0,1.04,-.28),.155,6,.85,.52,.0))
        W=strands(p,15);hg=low(box(p,(0,.79,.02),(.50,.07,.44),.06),box(p,(0,.56,.52),(.40-.10*sm(.6,.2,y),.28,.055),.05),box(p,(0,1.02,-.25),(.40,.24,.045),.05));hg=hg-.030*(W-.35)+.05*sm(.42,.24,y)*np.abs(np.sin(x*17))
        sn=cover(lambda t:low(box(q,(0,.07+t,.16),(1.06,.11,.92),.05),box(q,(.70,.66+t,-.02),(.15,.44,.46),.06),np.maximum(box(q,(0,1.30+t,-.42),(.66,1.02,.15),.06),(x*.62+(y-t-2.28)*.78)-.02)),p,3.,.34,.055,.5)
        return [(d,'ice'),(low(rim,sc,band)*.85,'ag'),(g,'gem'),(hg*.8,'fur'),(np.maximum(sn,-hg+.02)*.8,'sn')]
    def col(p):
        y=p[1];n=fbm(p[0]*3.2,p[1]*2.2+1,p[2]*3.2,3);a=mix(rgb(0x2A78C4),rgb(0x6CC4F2),sm(.0,1.5,y+.9*(n-.5))[:,None]);a=mix(a,rgb(0xD6F2FF),(sm(1.1,2.5,y)*.75)[:,None]);v=np.abs(fbm(p[0]*4+9,p[1]*4,p[2]*4,3)-.5);return mix(a,rgb(0xE6F8FF),(sm(.030,.004,v)*.55)[:,None])
    gm=glowgem(0x0C62BE,0x34ACF2,0xD2F6FF,.75);FU=Mat(lambda p:mix(mix(rgb(0x6E8CB4),rgb(0xC6D8EC),sm(.28,.50,strands(p,15))[:,None]),rgb(0xFFFFFF),sm(.50,.70,strands(p,15))[:,None]),shine=.1,edge=.5)
    m,=cast(big(RG,B,f,dict(ice=Mat(col,shine=.95,edge=1.5,spark=.1),ag=Mat(cloudy(0xF2F6FC,0x9FB2CC,6),metal=True,rough=.2,edge=1.2),gem=gm,fur=FU,sn=SN()),(-1.15,-.06,-.80),(1.15,2.40,1.15),6400,.026,.05));s.mesh([m],.25,dist=.6)
    ms=[]
    for k,(x,h,r_) in enumerate(((0,3.25,.25),(-.34,2.85,.21),(.34,2.90,.21),(-.66,2.30,.19),(.66,2.36,.19),(-.96,1.62,.17),(.96,1.70,.17))): shard(ms,V(x*.80,.0,-.62),V(x*.42,1,-.12),h,r_,k,.24,(0x1A62AC,0x3EA4DC,0x8ED8F8,0xDCF6FF))
    for k,(x,z,h,r_,l) in enumerate(((-1.18,.70,.62,.12,-.3),(1.20,.58,.74,.13,.3),(-1.02,1.02,.36,.085,-.4),(1.00,.98,.42,.09,.4))): shard(ms,V(x,0,z),V(l,1,.25),h,r_,k+9,.22)
    s.mesh(ms,.5,dist=.6);b=[pillow_(x,z,r,rng) for x,z,r in((-1.05,.25,.34),(1.08,.15,.30),(-.55,1.10,.26),(.62,1.12,.30),(.0,-.95,.42),(-.9,-.55,.34),(.92,-.5,.36))];s.mesh(b,.3,dist=.3,sway=KEEP);return s.save('icethrone0')
def pillow_(x,z,r,rng,h=.42):
    from facets import pillow
    return pillow(x,-.01,z,r,rng,h,.14,(0x9FC0E4,0xDCEAF7,0xFCFEFF),sz=.8)
def frozen(i):
    """прежний искатель, схваченный льдом по пояс: цельная синяя фигура с лицом, на плечах снег, вокруг чистые кристаллы"""
    s=S();rng=np.random.default_rng(5820+i)
    def pose(H):
        if i==0: a,_=SI.reach(H,'.R',(-.34,1.75,.34),(-1,-.3,0));b,_=SI.reach(H,'.L',(.26,1.35,.42),(1,-.6,0));return {**a,**b,'Head':PR_turn(-14,-12)}
        a,_=SI.reach(H,'.R',(-.20,1.42,.40),(-1,-.6,0));b,_=SI.reach(H,'.L',(.22,1.42,.40),(1,-.6,0));return {**a,**b,'Head':PR_turn(16,-12)}
    was=SI.stoned;SI.stoned=lambda m,t,q:m
    try: m,H=SI.figure(('klyk','veresk')[i],pose,1.,0,0)
    finally: SI.stoned=was
    m=EF.carved(m,7600,7+i,(0x9A9A9A,0x9A9A9A,0xA2A2A2),.0098,None,1.14);y=m.v[m.f][...,1];g=m.cc.mean(2);lo,hi=np.percentile(g,(4,92));g=np.clip((g-lo)/(hi-lo),0,1)[...,None]
    C=np.where(g<.5,hexc(0x123C86)*(1-g*2)+hexc(0x3F9EE2)*g*2,hexc(0x3F9EE2)*(2-g*2)+hexc(0xC4ECFF)*(g*2-1));h=np.clip(y/1.5,0,1)[...,None];C=C*(hexc(0x86A8D8)*(1-h)+hexc(0xFFFFFF)*h)
    from hewn import noise
    w=np.clip((m.nn[...,1]-.58)*4,0,1)*np.clip((noise(m.v[m.f].reshape(-1,3),(5.,5.,5.),40+i).reshape(y.shape)-.30)*5,0,1)*(y>.7);m.cc=np.clip(C*(1-w[...,None])+hexc(0xFAFDFF)*w[...,None],0,1);m.fc=m.cc.mean(1);s.mesh([m],.3,dist=.5,sway=KEEP)
    ms=[]
    for k in range(15):
        t=k*2.399+i;u=(.20,.34,.50)[k%3];h=rng.uniform(.80,1.45)*(1.,.72,.46)[k%3];shard(ms,V(np.cos(t)*u,0,np.sin(t)*u*.85),V(np.cos(t)*.34,1,np.sin(t)*.34),h,rng.uniform(.10,.17)*(1.05,1.,.85)[k%3],k+i*20,.20,(0x1A62AC,0x46AEE2,0xC8F0FF))
    s.mesh(ms,.5,dist=.6);s.mesh([pillow_(np.cos(a)*.62,np.sin(a)*.58,r,rng) for a,r in((.3,.26),(1.7,.30),(2.9,.24),(4.2,.28),(5.3,.22))],.3,dist=.3,sway=KEEP);return s.save(f'frozen{i}')
from scipy.spatial.transform import Rotation as _R
def PR_turn(y=0,x=0,z=0): return _R.from_euler('yxz',[y,x,z],degrees=True)
def mammoth():
    """мамонт, вмёрзший в озеро: череп со лбом и глазницами, витые бивни, гребень рёбер, снег шапками"""
    s=S();rng=np.random.default_rng(2600)
    def skull(p):
        q=both(p);x,y,z=q
        d=blend(egg(p,(0,1.10,.06),(.54,.56,.50)),egg(p,(0,1.48,-.08),(.40,.36,.38)),.14);d=blend(d,egg(q,(.40,.98,.18),(.20,.16,.34)),.10);d=blend(d,rod(p,(0,.92,.42),(0,.36,.74),.30,.24),.12);d=blend(d,rod(q,(.17,.74,.56),(.27,.40,.80),.17,.19),.06);d=blend(d,egg(p,(0,.66,-.10),(.44,.32,.42)),.10)
        d=blend(d,horn(q,[(.10,1.14,.56),(.30,1.20,.50),(.50,1.08,.32)],[.07,.085,.07],6),.05)
        d=smax(d,-egg(q,(.35,.98,.50),(.155,.15,.20)),.03);d=smax(d,-egg(p,(0,1.02,.64),(.125,.19,.18)),.03);d=smax(d,-rod(p,(0,.66,.94),(0,.20,1.02),.085,.12),.04);return d
    def sk(p):
        d=skull(p);cr=np.abs(fbm(p[0]*3.4+5,p[1]*3.4,p[2]*3.4,3)-.5);o=[(d+.014*(fbm(p[0]*7,p[1]*7,p[2]*7,3)-.5)+.012*sm(.014,.0,cr),'bo'),(cover(lambda t:skull(lift(p,t)),p,8.,.40,.075,.5)*.8,'sn')]
        return o
    inn=lambda p:np.maximum(sm(.17,.05,np.abs(ball(both(p),(.35,.98,.44),0))),sm(.20,.08,ball(p,(0,1.0,.56),0)))
    def bone(p):
        n=fbm(p[0]*5,p[1]*5,p[2]*5,3);c=mix(rgb(0xF6EACF),rgb(0xCFAE80),sm(.42,.70,n)[:,None]);c=mix(c,rgb(0x7E9CC4),(sm(.55,.05,p[1])*.6)[:,None]);return mix(c,rgb(0x3A2C34),inn(p)[:,None]*.85)
    BO=Mat(bone,shine=.35,edge=.8);SNO=SN();L=[big(RG,B,sk,dict(bo=BO,sn=SNO),(-.68,-.06,-.68),(.68,2.0,1.16),4600,.026,.05)]
    T=[(.23,.58,.74),(.44,.26,1.18),(.88,.16,1.78),(1.24,.52,2.30),(1.12,1.16,2.60),(.74,1.64,2.54)]
    def tk(p):
        q=both(p);d=horn(q,T,[.170,.155,.135,.105,.065,.010],16);u=np.sqrt((q[0]-.2)**2+(q[1]-.6)**2+(q[2]-.7)**2);return [(d-.006*np.sin(u*34)*sm(1.6,.3,u),'tu'),(np.maximum(horn(q,T[:3],[.195,.175,.150],6)+.01,u-.30+.05*np.sin(np.arctan2(q[1]-.5,q[0]-.3)*5)),'bo')]
    def tusk(p):
        q=both(p);u=np.sqrt((q[0]-.2)**2+(q[1]-.6)**2+(q[2]-.7)**2);c=mix(rgb(0xB98A54),rgb(0xFBF2DC),sm(.1,1.5,u)[:,None]);return c*(.90+.12*np.sin(u*34+2*fbm(p[0]*3,p[1]*3,p[2]*3,2)))[:,None]
    L.append(big(RG,B,tk,dict(tu=Mat(tusk,shine=.8,edge=.8),bo=BO),(-1.42,-.02,.48),(1.42,1.76,2.78),3000,.030,.05))
    J=[]
    for k in range(6):
        z=-1.0-.52*k;h=1.55-.12*abs(k-1.5);w=.98-.07*abs(k-1.5);J.append((z,h,w,[sg for sg in(-1,1) if (k,sg) not in((4,1),(2,-1))],k))
    def rb(p):
        o=[];sn=[]
        for z,h,w,sd,k in J:
            v=blend(egg(p,(0,h,z),(.15,.17,.21)),rod(p,(0,h+.08,z),(0,h+.38+.06*(k<3),z-.14),.075,.030),.05);v=blend(v,rod(both(p),(.05,h,z),(.22,h+.04,z-.05),.06,.04),.04);o.append(v)
            for sg in sd: o.append(horn((p[0]*sg,p[1],p[2]),[(.08+w*np.sin(x*np.pi*.60),h*np.cos(x*np.pi*.5)**.8-(.14 if x>.95 else 0),z-.18*x) for x in np.linspace(0,1,7)],[.085,.095,.088,.078,.068,.056,.040],9))
        d=low(*o);return [(d+.010*(fbm(p[0]*8,p[1]*8,p[2]*8,2)-.5),'bo'),(np.maximum(low(*[egg(p,(0,h+.15,z),(.125,.075,.16)) for z,h,w,_,k in J]),-9)*.8,'sn')]
    L.append(big(RG,B,rb,dict(bo=BO,sn=SNO),(-1.14,-.12,-4.0),(1.14,2.08,-.74),6200,.036,.05));ms=cast(*L);s.mesh(ms,.3,dist=.5)
    q=[PR_rod([V(-1.75,.05,-1.9),V(-1.5,.10,-1.4),V(-1.35,.06,-.8)],[.10,.06,.09]),PR_rod([V(1.5,.06,-2.6),V(1.72,.09,-2.1)],[.07,.05])];s.mesh(q,.5,dist=.4)
    s.mesh([pillow_(x,z,r,rng,.34) for x,z,r in((0,-.60,.52),(.70,.25,.34),(-.74,-.10,.38),(-1.0,-1.9,.34),(.98,-2.6,.32),(.05,-3.7,.44),(1.02,-1.2,.26),(-.98,-3.1,.28))],.3,dist=.3,sway=KEEP);ic=[]
    for k,(x,z,h,r,l) in enumerate(((.62,.95,.50,.10,.5),(-.66,.80,.62,.11,-.5),(-.80,1.10,.34,.08,-.4),(1.12,-3.2,.46,.09,.3))): shard(ic,V(x,0,z),V(l,1,.2),h,r,k+40,.22)
    s.mesh(ic,.4,dist=.4);return s.save('mammoth0')
def PR_rod(P,R):
    from sculpt import rod as rd
    return rd(RG,P,R,[0xE8D8B8]*(len(P)-1),B,8,crease=60)
# ---------------------------------------------------------------- пустыня
KT=PR_turn(-10,-6,9)
def colossus():
    """голова древнего царя, ушедшая в песок по подбородок: спокойное лицо, подведённые глаза из бирюзы, полосатый платок, золотой хвост скорпиона на лбу"""
    s=S();rng=np.random.default_rng(5900)
    def face(p):
        q=both(p);x,y,z=q;d=blend(egg(p,(0,1.00,.02),(.50,.64,.48)),egg(p,(0,.74,.20),(.40,.52,.42)),.10);d=blend(d,egg(p,(0,.36,.34),(.24,.20,.24)),.12);d=blend(d,egg(q,(.25,.72,.42),(.15,.17,.14)),.10)
        d=smax(d,-egg(q,(.195,.935,.63),(.155,.085,.13)),.05);d=blend(d,horn(q,[(.05,1.055,.60),(.20,1.10,.58),(.40,1.02,.44)],[.050,.048,.028],7),.035);d=blend(d,rod(p,(0,1.05,.575),(0,.765,.715),.052,.080),.045);d=blend(d,egg(q,(.075,.755,.66),(.060,.050,.060)),.025)
        lid=np.maximum(egg(q,(.195,.930,.515),(.130,.082,.095)),.945-y+.10*(x-.195)**2*9);d=blend(d,lid,.008)
        up=horn(q,[(0,.585,.655),(.06,.600,.645),(.165,.560,.575)],[.030,.034,.012],6);lo_=horn(q,[(0,.515,.640),(.07,.520,.625),(.155,.555,.575)],[.040,.040,.012],6);d=blend(d,up,.02);d=blend(d,lo_,.02);d=smax(d,-horn(q,[(0,.553,.690),(.09,.558,.672),(.18,.552,.60)],[.010,.010,.006],6),.012)
        return blend(d,egg(q,(.475,.86,.10),(.06,.15,.10)),.02)
    def eye(p): return egg(both(p),(.195,.925,.510),(.118,.070,.082))
    def hood(p):
        q=both(p);x,y,z=q;sh=egg(p,(0,1.10,-.06),(.66,.72,.62));front=z-(.20-.10*sm(1.1,1.6,y)+.16*sm(1.25,1.55,y));d=smax(smax(sh,front,.03),-(ball((x/.50,(y-.72)/.72,(z-.5)/1.2),(0,0,0),1.)*.5),.02)
        lp=box((x-(y-.9)*-.10,y,z),(.64,.42,.10),(.17-.02*sm(.3,.9,y),.62,.27),.07);d=blend(d,lp,.05);return d
    def tail(p):
        T=[(0,1.50,.48),(0,1.80,.60),(0,2.06,.52),(0,2.22,.30),(0,2.22,.04)];o=[egg(p,t,(.115-.012*i,.135-.012*i,.115-.012*i)) for i,t in enumerate(T)];return low(*o,horn(p,T,[.07,.06,.055,.05,.045],9))
    def f(p):
        q=both(p);x,y,z=q;e=.012*(fbm(p[0]*6,p[1]*6,p[2]*6,3)-.5);chip=ball(p,(-.70,1.56,.10),.30)+.10*fbm(p[0]*7,p[1]*7,p[2]*7,2);h=hood(p);ph=stripe(p);h=h-.016*np.sqrt(np.clip(1-(2*(ph%1)-1)**2,0,1));h=smax(h,-chip,.02);h=smax(h,-(egg(p,(.62,.10,.44),(.22,.20,.20))+.06*fbm(p[0]*9,p[1]*9,p[2]*9,2)),.02)
        bd=np.maximum(np.abs(egg(p,(0,1.10,-.04),(.655,.72,.66))-.005)-.030,np.maximum(np.abs(y-1.34-.10*(z-.3))-.065,-.02-z));bd=low(bd,ring(q,(0,1.40,.535),.085,.026,2,1.),horn(q,[(.09,1.40,.56),(.26,1.50,.62),(.34,1.48,.78)],[.045,.050,.040],6),horn(q,[(.34,1.48,.78),(.30,1.47,.92),(.22,1.45,.98)],[.045,.030,.006],5),horn(q,[(.34,1.48,.78),(.42,1.48,.90),(.38,1.46,1.02)],[.045,.030,.006],5))
        br=rod(p,(0,.30,.52),(0,-.25,.60),.105,.13);b2=low(*[np.maximum(rod(p,(0,.30,.52),(0,-.25,.60),.125,.15),np.abs(y-c)-.028) for c in(.20,.06,-.08)])
        return [(face(p)+e,'st'),(h,'cl'),(low(bd,tail(p),b2)*.9,'go'),(br+.010*np.sin(y*52+np.arctan2(x,z-.52)*3),'br'),(eye(p),'ey'),(low(ball(p,(0,1.40,.545),.072),horn(p,[(0,2.22,.04),(0,2.20,-.06),(0,2.06,-.14),(0,1.90,-.12)],[.055,.085,.055,.004],8)),'gm')]
    def stripe(p):
        x,y,z=np.abs(p[0]),p[1],p[2];a=np.arctan2(x,np.maximum(y-.62,.001))*3.4;return np.where(y>1.12,np.sqrt(x*x+(y-.9)**2*.35+.0)*7.2,(1.12-y)*6.4+np.sqrt(x*x+.22**2*.35)*7.2)
    def cloth(p):
        t=stripe(p);k=(np.floor(t)%2)[:,None];w=sm(.56,.74,fbm(p[0]*6+3,p[1]*6,p[2]*6,3))[:,None];c=mix(mix(rgb(0x1E9AA0),rgb(0x2FC0B4),fbm(p[0]*4,p[1]*4,p[2]*4,2)[:,None]),mix(rgb(0xF2B93E),rgb(0xD8922A),fbm(p[0]*4+5,p[1]*4,p[2]*4,2)[:,None]),k);return mix(c,rgb(0xDDB684),w*.8)
    def stone(p):
        x,y,z=np.abs(p[0]),p[1],p[2];n=fbm(p[0]*4,p[1]*4,p[2]*4,3);c=mix(rgb(0xF2D29C),rgb(0xCB9860),sm(.38,.70,n)[:,None]);s_=.5+.5*np.sin(y*30+5*fbm(x*2,y*2,z*2,2));c=c*(.95+.07*s_)[:,None]
        k=egg((x,y,z),(.200,.930,.53),(.155,.082,.14))/.05;line=np.maximum(sm(1.1,.3,np.abs(egg((x,y,z),(.195,.925,.53),(.140,.082,.12)))/.016),sm(.022,.010,np.abs(y-.925+.05*(x-.30)))*sm(.28,.32,x)*sm(.46,.42,x))*sm(.30,.42,z);c=mix(c,rgb(0x174E58),(line*.92)[:,None])
        br=horn((x,y,z),[(.06,1.085,.63),(.20,1.135,.62),(.40,1.055,.47)],[.020,.022,.010],7);c=mix(c,rgb(0x1E5E66),(sm(.022,.0,br)*.85)[:,None]);lp=np.minimum(horn((x,y,z),[(0,.585,.67),(.06,.60,.655),(.165,.56,.585)],[.028,.03,.01],6),horn((x,y,z),[(0,.515,.655),(.07,.52,.64),(.155,.555,.585)],[.036,.036,.01],6));return mix(c,rgb(0xC46A4A),(sm(.016,-.004,lp)*.62)[:,None])
    gm=glowgem(0x0E8A7C,0x3CE6C8,0xDCFFF4,.7);ey=Mat(lambda p:mix(rgb(0x8CF6DC),rgb(0x1E9C98),sm(.030,.046,np.hypot(np.abs(p[0])-.195,p[1]-.915))[:,None]),shine=1.,edge=0.);ey.lit=.55
    hi=big(RG,B,f,dict(st=Mat(stone,shine=.2,edge=.8),cl=Mat(cloth,shine=.35,edge=.9),go=GOLDEN(),br=Mat(cloudy(0x2FB4AA,0x1B7C84,6),shine=.4,edge=.8),ey=ey,gm=gm),(-.90,-.28,-.72),(.90,2.42,1.10),7600,.0225,.05)
    m,=cast(hi);spun(m,KT,(0,-.06,0));s.mesh([m],.25,dist=.6)
    def sand(p):
        x,y,z=p;th=np.arctan2(z-.05,x);r=np.hypot(x/1.10,(z-.05)/.92);w=1+.10*np.sin(th*3+.6)+.06*np.sin(th*7+2);h=(.20+.10*np.sin(th*2+1.)+.07*np.sin(th*5))*sm(1.45*w,.45,r)+.014*np.sin(r*26+4*np.sin(th*2+1))*sm(1.3,.8,r)-.07*sm(1.15*w,1.5*w,r);return [((y-h)*.8,'sa')]
    g,=cast(big(RG,B,sand,dict(sa=Mat(lambda p:mix(rgb(0xCFAA80),rgb(0xE2C294),sm(.0,.30,p[1]+.10*(fbm(p[0]*5,p[1]*5,p[2]*5,2)-.5))[:,None]),shine=.05,edge=.3)),(-1.95,-.09,-1.70),(1.95,.50,1.75),1500,.042,.05));s.mesh([g],.35,dist=.5)
    from strata import scree
    s.mesh(scree(rng,((1.42,.98,.22),(-1.36,.92,.17),(1.58,.30,.13),(-1.52,.30,.12))),.5,dist=.4);return s.save('colossus0')
def eggs(L,prof=.30):
    """яйца: [(x,y,z,высота,наклон,поворот)]; отдаёт поле и место на яйце (доля высоты, угол)"""
    Q=[(V(x,y,z),h,PR_turn(t,a,b).as_matrix()) for x,y,z,h,t,a,b in L]
    def f(p):
        D=np.full(np.shape(p[0]),9.,F);U=np.zeros_like(D);A=np.zeros_like(D);I=np.zeros(np.shape(p[0]),np.int32)
        for i,(c,h,R_) in enumerate(Q):
            q=[p[j]-c[j] for j in range(3)];q=[sum(q[j]*R_[j,k] for j in range(3)) for k in range(3)];u=q[1]/h;w=.36*h*np.sqrt(np.clip(1-((u-.46)/.56)**2,0,1))*(1-prof*(u-.42));d=egg((q[0]/(1-prof*(np.clip(u,0,1)-.42)),q[1]-h*.46,q[2]/(1-prof*(np.clip(u,0,1)-.42))),(0,0,0),(h*.36,h*.54,h*.36));k=d<D
            D=np.where(k,d,D);U=np.where(k,u,U);A=np.where(k,np.arctan2(q[2],q[0]),A);I=np.where(k,i,I)
        return D,U,A,I
    return f
def clutch():
    """кладка скорпионов в песчаной воронке: яйца в крапинку, по трещинам зелень, одно уже проклюнулось"""
    s=S();rng=np.random.default_rng(5950);L=[(0,.0,-.04,.96,0,4,-5),(.42,.0,.16,.74,60,10,-12),(-.42,.0,.14,.78,130,8,13),(.16,-.02,-.46,.70,200,-14,-5),(-.30,-.02,-.36,.62,250,-10,12),(.04,.0,.48,.66,20,15,-2)];E_=eggs(L)
    WT=[]
    for n,(x,y,z,h,tu,ax,bz) in enumerate(L):
        R_=PR_turn(tu,ax,bz)
        for k in range(9):
            u=.34+.055*k;a=k*2.399+n;w=.36*np.sqrt(max(0,1-((u-.46)/.54)**2))*(1-.30*(u-.42))*h;q=R_.apply(V(np.cos(a)*w,h*u,np.sin(a)*w))+V(x,y,z);WT.append((q,h*(.052,.036,.044)[k%3]))
    def f(p):
        d,u,a,i=E_(p);d=d-.007*np.cos(a*9+6*u+i)*sm(0,.3,u)*sm(1.,.6,u);x,y,z=p;r=np.hypot(x*.94,z);th=np.arctan2(z,x);R=1.02+.05*np.sin(th*3+1)+.04*np.sin(th*7);h=.30*np.exp(-((r-R*.92)/.20)**2)*(1+.25*np.sin(th*5+2)+.12*np.sin(th*11))+.05*sm(.2,.9,r)+.03+.010*np.sin(r*46+3*np.sin(th*2))*sm(.5,.8,r);h=h-.42*sm(1.12,1.40,r);sa=(y-h)*.72
        wt=low(*[ball(p,tuple(c),q_) for c,q_ in WT])
        bn=low(horn(p,[(.80,.20,.62),(1.02,.30,.46),(1.14,.22,.22)],[.045,.034,.050],7),horn(p,[(-.92,.24,-.36),(-1.02,.44,-.20),(-.92,.56,.0)],[.05,.04,.008],7),ball(p,(.80,.22,.64),.060))
        return [(d,'eg'),(wt,'in'),(sa,'sa'),(bn,'bo')]
    def col(p):
        d,u,a,i=E_(p);c=mix(rgb(0x4A2478),rgb(0xA45CDC),sm(.05,.70,u)[:,None]);c=mix(c,rgb(0xF0B8FF),(sm(.66,1.0,u)*.75)[:,None]);return c*(.90+.16*np.cos(a*9+6*u+i))[:,None]
    sand=Mat(lambda p:mix(mix(rgb(0xA87E58),rgb(0xD2AA7E),sm(-.02,.24,p[1]+.16*(fbm(p[0]*5,p[1]*5,p[2]*5,2)-.5))[:,None])*(.95+.06*np.sin(np.hypot(p[0],p[2])*46+3*np.sin(np.arctan2(p[2],p[0])*2)))[:,None],rgb(0x86E04A),(sm(.72,.30,np.hypot(p[0],p[2]))*.50)[:,None]),shine=.05,edge=.5)
    gr=Mat(rgb(0x8CF048),shine=.2,edge=0.);gr.lit=.95;m,=cast(big(RG,B,f,dict(eg=Mat(col,shine=.95,edge=.7),**{'in':gr},sa=sand,bo=Mat(cloudy(0xF6EACF,0xCFAE80,4),shine=.35,edge=.8)),(-1.34,-.10,-1.30),(1.34,1.02,1.30),6400,.0235,.05));s.mesh([m],.3,dist=.4)
    from strata import scree
    s.mesh(scree(rng,((1.06,.50,.20),(-1.10,.36,.24),(-.66,.92,.15),(.52,-1.02,.22),(-.50,-1.04,.16),(.34,1.12,.18),(1.14,-.34,.15))),.5,dist=.3);return s.save('clutch0')
# ---------------------------------------------------------------- пекло
def nest():
    """гнездо Огнекрыла: обугленные сучья с тлеющими концами, внутри жар, три яйца в чешуе и трещинах, по краю бивни"""
    s=S();rng=np.random.default_rng(6010);J=[]
    for lv in range(3):
        for k in range(12):
            t=(k+.5*(lv%2))*2*np.pi/12+rng.uniform(-.07,.07);u=t+.66;r0=1.03-.05*lv;y=.10+.17*lv;p=V(np.cos(t)*r0,y+rng.uniform(-.04,.04),np.sin(t)*r0);q=V(np.cos(u)*r0*1.03,y+.12+rng.uniform(-.04,.06),np.sin(u)*r0*1.03);e=q-p;J.append((p-e*.25,(p+q)/2+V(np.cos((t+u)/2),0,np.sin((t+u)/2))*.07,q+e*.34,rng.uniform(.070,.100)))
    for k in range(7): a=k*.9+rng.uniform(-.2,.2);r=.95;J.append((V(np.cos(a)*r,.45,np.sin(a)*r),V(np.cos(a)*(r+.20),.62,np.sin(a)*(r+.20)),V(np.cos(a+.15)*(r+.42),.66+rng.uniform(0,.22),np.sin(a+.15)*(r+.42)),.055))
    L=[(-.30,.16,.14,.78,20,10,-8),(.32,.16,.20,.72,80,-12,10),(.02,.16,-.32,.84,150,6,4)];E_=eggs(L,.34)
    def sticks(p,tip=False):
        D=np.full(np.shape(p[0]),9.,F);T=np.zeros_like(D)
        for a,b,c,r in J:
            d1=rod(p,tuple(a),tuple(b),r*.95,r);d2=rod(p,tuple(b),tuple(c),r,r*.34);d=np.minimum(d1,d2);k=d<D;D=np.where(k,d,D)
            if tip: dc=sum((p[i]-c[i])**2 for i in range(3))**.5;da=sum((p[i]-a[i])**2 for i in range(3))**.5;T=np.where(k,np.maximum(sm(.30,.04,dc),.8*sm(.16,.03,da)),T)
        return (D,T) if tip else D
    def scl(p): d,u,a,i=E_(p);h,g=scaly(a*1.6+i,-u*3.1,1.9);return d,u,h,g
    crack=lambda p:np.abs(fbm(p[0]*3.1+4,p[1]*3.1,p[2]*3.1,2)-.5)
    def f(p):
        d,u,h,g=scl(p);st=sticks(p);w=fbm(p[0]*11,p[1]*11,p[2]*11,2);bed=egg(p,(0,.04,0),(.98,.16,.96))+.03*(fbm(p[0]*6,p[1]*6,p[2]*6,2)-.5)
        return [(d-.020*h*sm(1.02,.9,u)+.016*sm(.018,0,crack(p)),'eg'),(st-.022*(w-.4),'wd'),(bed,'ash')]
    def col(p):
        d,u,h,g=scl(p);c=mix(rgb(0x8E1E1C),rgb(0xE8562A),sm(.05,.75,u)[:,None]);c=mix(c,rgb(0xFFC860),sm(.66,1.0,u)[:,None]);c=c*(.66+.46*h)[:,None];return mix(c,rgb(0xFFE08A),sm(.020,.006,crack(p))[:,None])
    eglow=lambda p:(sm(.026,.004,crack(p)))[:,None]*np.array([1.,.62,.16],F)*.95
    def wood(p):
        D,T=sticks(p,True);w=fbm(p[0]*11,p[1]*11,p[2]*11,2);c=mix(rgb(0x2A2028),rgb(0x6E5650),sm(.34,.68,w)[:,None]);return mix(c,mix(rgb(0xE84A12),rgb(0xFF9A34),sm(.45,.95,T)[:,None]),(sm(.12,.55,T+.35*(w-.5)))[:,None])
    wglow=lambda p:(sm(.15,.7,sticks(p,True)[1]+.35*(fbm(p[0]*11,p[1]*11,p[2]*11,2)-.5)))[:,None]*np.array([1.,.42,.08],F)*.85
    ash=Mat(lambda p:mix(rgb(0xF0641A),rgb(0x3A2428),sm(.34,.54,fbm(p[0]*5+2,p[1]*5,p[2]*5,3)+.25*(np.hypot(p[0],p[2])-.55))[:,None]),shine=.05,edge=.2,glow=lambda p:sm(.50,.32,fbm(p[0]*5+2,p[1]*5,p[2]*5,3)+.25*(np.hypot(p[0],p[2])-.55))[:,None]*np.array([.9,.30,.04],F))
    def tk(p): return [(low(*[horn(p,[tuple(V(np.cos(t),0,np.sin(t))*1.08+V(0,.0,0)),tuple(V(np.cos(t),0,np.sin(t))*1.34+V(0,.42,0)),tuple(V(np.cos(t),0,np.sin(t))*1.40+V(0,.88,0)),tuple(V(np.cos(t),0,np.sin(t))*1.20+V(0,1.36,0))],[.120,.115,.075,.008],9) for t in[k*1.256+.4 for k in range(5)]]),'bo')]
    TU=Mat(lambda p:mix(mix(rgb(0x4A2E2C),rgb(0xB98A5C),sm(.10,.50,p[1])[:,None]),rgb(0xFFF0D0),sm(.45,1.15,p[1])[:,None])*(.93+.09*np.sin(p[1]*38))[:,None],shine=.7,edge=.8)
    a,b=cast(big(RG,B,f,dict(eg=Mat(col,shine=.9,edge=.7,glow=eglow),wd=Mat(wood,shine=.12,edge=.9,glow=wglow),ash=ash),(-1.62,-.10,-1.62),(1.62,1.12,1.62),8600,.0285,.05),big(RG,B,tk,dict(bo=TU),(-1.56,-.04,-1.56),(1.56,1.42,1.56),1100,.034,.05));s.mesh([a,b],.3,dist=.5);return s.save('nest0')
# ---------------------------------------------------------------- трофеи дракона и двор Морока
def frame_(c,y=0,x=0,z=0):
    """свои оси вещи: точка c, поворот"""
    R_=PR_turn(y,x,z).as_matrix()
    def g(p): q=[p[j]-c[j] for j in range(3)];return tuple(sum(q[j]*R_[j,k] for j in range(3)) for k in range(3))
    return g
def pike():
    """что осталось от прежних отрядов: копья с листовидными наконечниками, рваные вымпелы, расписные щиты, шлем на колу, обугленные камни"""
    s=S();rng=np.random.default_rng(6030);SP=[]
    for k,(x,z,lx,lz,h) in enumerate(((0,0,.10,-.06,2.45),(.30,.12,.30,.10,2.05),(-.28,.08,-.34,.12,2.15),(.10,-.26,.20,-.34,1.55))): d=V(lx,1,lz);d/=np.linalg.norm(d);a=V(x,-.05,z);SP.append((a,d,h))
    SH=[(frame_((.44,.36,.44),24,-62+34),0),(frame_((-.48,.35,.36),-30,-60+34),1)]
    FL=[(SP[0][0]+SP[0][1]*SP[0][2]*.80,1,.62),(SP[1][0]+SP[1][1]*SP[1][2]*.80,1,.46),(SP[2][0]+SP[2][1]*SP[2][2]*.80,-1,.50)]
    def flag(p,i):
        a,sg,L=FL[i];x=(p[0]-a[0])*sg;y=p[1]-a[1]+.34*x*x/L;z=p[2]-a[2]-.07*np.sin(x*9+i*2)*sm(0,.3,x);w=.165*(1-.55*np.clip(x/L,0,1));e=np.maximum(np.maximum(np.abs(y)-w,x-L*(1-.34*np.exp(-(y/.055)**2))+.05*(fbm(p[0]*14,p[1]*14,p[2]*3,2)-.5)),-x);hole=.045-np.hypot(x-.30*L/.5,y+.02);return np.maximum(np.maximum(e,hole),np.abs(z)-.014)*.7,x/L,y/np.maximum(w,.02)
    def f(p):
        sp=[];bl=[];go=[]
        for a,d,h in SP:
            sp.append(rod(p,tuple(a),tuple(a+d*h*.86),.036,.030));c=a+d*h*.84;u=sum((p[j]-c[j])*d[j] for j in range(3));X=N3(np.cross(d,V(.1,.0,1.)));Z=np.cross(X,d);v=sum((p[j]-c[j])*X[j] for j in range(3));w=sum((p[j]-c[j])*Z[j] for j in range(3));W=.088*np.interp(u,(0,.10,.20,.42),(.45,.95,1.,.0));bl.append(np.maximum(np.maximum((np.abs(v)-W)*.8,np.abs(w)*3.2+np.abs(v)*.9-W*.9),np.maximum(-u,u-.42))*.55);go.append(rod(p,tuple(c-d*.05),tuple(c+d*.03),.050,.040))
        o=[(low(*sp),'wd'),(low(*bl),'ir'),(low(*go),'go')]
        for i in range(3): o.append((flag(p,i)[0],'f%d'%i))
        sh=[];rm=[];bs=[]
        for g,i in SH: x,y,z=g(p);r=np.hypot(x,y);dome=z-.11*(1-(r/.38)**2);bite=.10-np.hypot(x-.30,y-.28)+.03*(fbm(x*20,y*20,0*x,2)-.5) if i==0 else -9*np.ones_like(x);sh.append(np.maximum(np.maximum(np.maximum(r-.37,np.abs(dome)-.026),bite),-.006+0*x+.012*0-np.minimum(np.abs(((x*5.2)%1)-.5)*.0+.1,.1))*.85);rm.append(np.maximum(np.maximum(np.abs(r-.365)-.032,np.abs(z-.01)-.040),bite-.01));bs.append(np.maximum(ball((x,y,z-.07),(0,0,0),.105),-.3-z))
        q=frame_(tuple(SP[3][0]+SP[3][1]*1.50),20,-14)(p);hm=np.maximum(np.maximum(egg(q,(0,0,0),(.155,.185,.175)),-egg(q,(0,-.02,0),(.135,.165,.155))),-.10-q[1]);hm=np.maximum(hm,-box(q,(0,-.03,.17),(.085,.035,.08),.02));hm=np.maximum(hm,-box(q,(0,-.10,.17),(.022,.08,.08),.01));cr=np.maximum(np.abs(q[0])-.016,np.maximum(egg(q,(0,.02,0),(.20,.215,.215)),-q[1]+.03))
        return o+[(low(*sh),'sh'),(low(*rm),'ir'),(low(*bs),'go'),(hm*.9,'ir'),(cr*.9,'go')]
    def paint(p):
        o=np.zeros((len(p[0]),3),F);B_=np.full(len(p[0]),9.,F)
        for g,i in SH:
            x,y,z=g(p);r=np.hypot(x,y);d=np.abs(z-.05)+np.maximum(r-.38,0);a=np.arctan2(y,x);k=(np.floor((a/np.pi+1)*3)%2);c=mix(rgb((0xC8382E,0x2E62B4)[i]),rgb(0xF4E6C4),k[:,None]);pl=sm(.06,.0,np.abs(((x*6.)%1)-.5)*0+np.abs((x*6.)%1-.02));w=sm(.60,.70,fbm(x*9+i,y*9,z*2,3));c=mix(c,rgb(0x8A6040),(w*.8)[:,None]);c=c*(1-.45*pl)[:,None];u=d<B_;B_=np.where(u,d,B_);o=np.where(u[:,None],c,o)
        return o
    def cloth(i,a,b):
        def c(p): _,x,y=flag(p,i);q=mix(rgb(a),rgb(b),sm(.10,.02,np.abs(np.abs(y)-.72))[:,None]);q=mix(q,rgb(b),sm(.9,.6,np.hypot((x-.36)*3.2,y*1.1)*2.1)[:,None]);return q*(.80+.25*np.sin(x*12+i)*.5+.12)[:,None]*(1-.5*sm(.75,1.,x))[:,None]
        return Mat(c,shine=.1,edge=.3)
    IR=Mat(lambda p:mix(mix(rgb(0xB4BED0),rgb(0x6A748C),sm(.35,.7,fbm(p[0]*7,p[1]*7,p[2]*7,2))[:,None]),rgb(0x9A5630),(sm(.58,.72,fbm(p[0]*5+3,p[1]*5,p[2]*5,3))*.7)[:,None]),metal=True,rough=.28,edge=1.2)
    m,=cast(big(RG,B,f,dict(wd=Mat(grain(0x9A6840,0x56341E,1,8.),shine=.15,edge=.7),ir=IR,go=GOLDEN(),f0=cloth(0,0xC22A2E,0xF2C04A),f1=cloth(1,0x2A5CB0,0xE8EEF6),f2=cloth(2,0xD88A1E,0x7A2A22),sh=Mat(paint,shine=.25,edge=.5)),(-1.35,-.06,-1.02),(1.35,2.50,1.02),7000,.0215,.05,bury=.0));s.mesh([m],.25,dist=.5)
    from courts import skull;ms=skull((.05,.02,.66),1.1,8,0xF0E4CC,kind='man')
    for k in range(7):
        t=k*.9;q_=rng.uniform(.12,.22)
        for _ in range(9):
            try: b=PR.boulder((np.cos(t)*.46,q_*.28,np.sin(t)*.44),(q_,q_*.6,q_*.85),(0x5A4A54,0x463A46,0x6A5660)[k%3],int(rng.integers(1e6)),PR_turn(rng.uniform(0,360)),cuts=9)[0];break
            except Exception: pass
        ms.append(b)
    s.mesh(ms,.6,dist=.5);return s.save('pike0')
def N3(v): return v/np.linalg.norm(v)
def bonethrone():
    """трон Морока: стрельчатая спинка из тёмного камня с золотом, за ней крылья из рёбер, зелёный камень, лиловая подушка, ковёр по ступеням, черепа"""
    s=S();rng=np.random.default_rng(6100);arch=lambda x,y,w,h:np.maximum(np.maximum(np.hypot(x+w*.75,np.maximum(y-h,0))-w*1.75,x-w),-9)
    def f(p):
        q=both(p);x,y,z=q;e=.014*(fbm(p[0]*7,p[1]*7,p[2]*7,3)-.5)
        st=low(box(q,(0,.08,.10),(1.05,.12,.86),.04),box(q,(0,.27,.04),(.84,.09,.68),.04));seat=box(q,(0,.52,-.02),(.52,.22,.44),.05);arm=blend(box(q,(.60,.74,-.02),(.13,.34,.44),.05),box(q,(.60,1.04,.02),(.17,.05,.50),.04),.03)
        bk=np.maximum(arch(x,y,.52,1.72),np.abs(z+.40)-.13);bk=np.maximum(bk,.3-y);pan=np.maximum(arch(x,y,.38,1.62),np.maximum(np.abs(z+.27)-.05,.80-y));bk=smax(bk,-pan,.02);d=low(st,seat,arm,bk)+e
        rim=np.maximum(np.maximum(np.abs(arch(x,y,.44,1.68))-.036,np.abs(z+.265)-.040),.72-y);rim=low(rim,box(q,(0,.765,.43),(.50,.026,.028),.010),box(q,(.60,1.095,.02),(.185,.018,.515),.008),horn(q,[(0,2.34,-.40),(.10,2.48,-.40),(.05,2.64,-.40),(0,2.80,-.40)],[.07,.055,.035,.006],7),ball(q,(.47,1.78,-.34),.060))
        cu=low(blend(box(q,(0,.80,.0),(.43,.065,.38),.06),egg(q,(0,.82,0),(.40,.11,.36)),.03),blend(box(q,(0,1.18,-.24),(.32,.30,.05),.05),egg(q,(0,1.18,-.22),(.30,.30,.09)),.03));cu=low(cu,box(q,(0,.47,.475),(.24,.25,.026),.02),box(q,(0,.385,.64),(.24,.022,.14),.018),box(q,(0,.30,.755),(.24,.10,.022),.018),box(q,(0,.215,.90),(.24,.022,.15),.018),box(q,(0,.10,1.005),(.24,.13,.022),.018))
        cu=cu-.010*np.cos(x*40)*sm(.5,.6,y)*0
        ribs=low(*[horn(q,[(.30,.80+.1*k,-.50),(.66+.10*k,1.30+.24*k,-.60),(.98-.05*k,1.72+.34*k,-.50),(.92-.16*k,2.16+.30*k,-.26),(.66-.16*k,2.44+.26*k,-.12)],[.070,.078,.066,.046,.006],10) for k in range(3)]);ve=low(*[egg(q,(.0,.5+.22*k,-.60),(.13,.10,.12)) for k in range(8)])
        g=low(crystal(p,(0,1.72,-.25),(0,2.06,-.25),.105,6,.34,.52,.0),crystal(p,(0,1.74,-.25),(0,1.50,-.25),.105,6,.80,.52,.0))
        return [(d,'st'),(rim*.9,'go'),(cu,'cu'),(low(ribs,ve),'bo'),(g,'gm')]
    def stone(p):
        n=fbm(p[0]*3.2,p[1]*3.2,p[2]*3.2,3);c=mix(rgb(0x54486E),rgb(0x8A7EAE),sm(.34,.66,n)[:,None]);v=np.abs(fbm(p[0]*3+7,p[1]*3,p[2]*3,3)-.5);c=mix(c,rgb(0x2A2240),(sm(.016,.003,v)*.8)[:,None]);return mix(c,rgb(0x5E8E5E),(sm(.60,.74,fbm(p[0]*5+2,p[1]*5,p[2]*5,2))*sm(.9,.1,p[1])*.6)[:,None])
    def vel(p): x=np.abs(p[0]);y,z=p[1],p[2];c=mix(rgb(0x7A2CB8),rgb(0x4A1680),sm(.3,.7,fbm(p[0]*6,p[1]*6,p[2]*6,2))[:,None]);run=(z>.42)|((y<.74));return mix(c,rgb(0xF0BC48),np.where(run,sm(.165,.180,x)*sm(.235,.215,x),0)[:,None])
    bo=Mat(lambda p:mix(rgb(0xF4E6C6),rgb(0xB08C62),sm(.42,.72,fbm(p[0]*5,p[1]*5,p[2]*5,3))[:,None])*(.94+.07*np.sin(p[1]*40))[:,None],shine=.4,edge=.8)
    m,=cast(big(RG,B,f,dict(st=Mat(stone,shine=.35,edge=1.2),go=GOLDEN(),cu=Mat(vel,shine=.25,edge=.5),bo=bo,gm=glowgem(0x0E7A4A,0x46F09A,0xE0FFE8,.8)),(-1.16,-.06,-.82),(1.16,3.06,1.10),7800,.0255,.05));s.mesh([m],.3,dist=.6)
    from courts import skull;ms=[]
    for sg in(-1,1): ms+=skull((sg*.60,1.10,.34),1.45,sg*12,horns=.8,glow=0x5CF08A,tris=320)
    for k in range(9):
        t=k*.70+.30;ms+=skull((np.cos(t)*1.18,.0,np.sin(t)*.98),rng.uniform(1.0,1.3),90-np.degrees(t)+rng.uniform(-25,25),(0xE8DCC0,0xD0BC98)[k%2],kind='man',glow=0x5CF08A if k%3==0 else None,tris=170)
    s.mesh(ms,.6,dist=.4);return s.save('bonethrone0')
def pyre():
    """жаровня Морока: груда черепов, столбик из позвонков, бронзовая чаша с когтями, в ней зелёный жар"""
    from courts import skull
    s=S();rng=np.random.default_rng(6110);ms=[]
    for lv,(n,r_) in enumerate(((8,.44),(6,.30),(4,.16))):
        for k in range(n): t=k*2*np.pi/n+lv*.4;ms+=skull((np.cos(t)*r_,.165*lv,np.sin(t)*r_),1.25,90-np.degrees(t)+rng.uniform(-12,12),(0xF0E4C8,0xD8C6A2,0xE4D6B8)[k%3],kind='man',tris=150,glow=0x5CF08A if lv==1 and k%3==0 else None)
    s.mesh(ms,.65,dist=.4)
    def f(p):
        x,y,z=p;r=np.hypot(x,z);a=np.arctan2(z,x);d=np.maximum(np.maximum(egg(p,(0,1.20,0),(.385,.30,.385)),-egg(p,(0,1.22,0),(.335,.20,.335))),y-1.185);d=low(d+.010*np.cos(a*12)*sm(1.16,1.0,y),ring(p,(0,1.185,0),.365,.034,1,1.),ring(p,(0,1.03,0),.285,.022,1,1.),egg(p,(0,.93,0),(.12,.05,.12)))
        cl=low(*[horn(p,[(np.cos(t)*.36,1.08,np.sin(t)*.36),(np.cos(t)*.47,1.24,np.sin(t)*.47),(np.cos(t)*.47,1.44,np.sin(t)*.47),(np.cos(t)*.35,1.64,np.sin(t)*.35)],[.045,.050,.036,.004],8) for t in[k*np.pi/2+.4 for k in range(4)]]);ve=low(*[egg(p,(0,.40+.125*k,0),(.100,.062,.100)) for k in range(5)],rod(p,(0,.3,0),(0,.95,0),.055))
        bd=low(*[ball(p,(np.cos(t)*.385,1.10,np.sin(t)*.385),.030) for t in[k*np.pi/4+.4+np.pi/8 for k in range(8)]]);return [(d,'br'),(low(cl,ve),'bo'),(bd,'gm')]
    BR=Mat(lambda p:mix(mix(rgb(0xB08A4A),rgb(0x6E5238),sm(.35,.68,fbm(p[0]*7,p[1]*7,p[2]*7,2))[:,None]),rgb(0x3E8E74),(sm(.54,.70,fbm(p[0]*6+3,p[1]*6,p[2]*6,3))*.8)[:,None]),metal=True,rough=.3,edge=1.3)
    m,=cast(big(RG,B,f,dict(br=BR,bo=Mat(lambda p:mix(rgb(0x8A6A4A),rgb(0xF6EACC),sm(1.15,1.5,p[1]+(p[1]<.96)*1.)[:,None]),shine=.4,edge=.9),gm=glowgem(0x0E7A4A,0x46F09A,0xE0FFE8,.7)),(-.55,.28,-.55),(.55,1.70,.55),2600,.0165,.05,bury=0.));s.mesh([m],.3,dist=.4)
    from molten import GHOUL
    pool(s,(0,1.105,0),.315,GHOUL);ms=[]
    for k in range(6): t=k*1.05+.3;ms.append(EMB(np.cos(t)*.17,1.135,np.sin(t)*.17,.062,rng))
    s.mesh(ms,.4,dist=.2);return s.save('pyre0')
def EMB(x,y,z,q,rng):
    for _ in range(20):
        try: return PR.boulder((x,y,z),(q,q*.7,q*.85),(0x1E3A34,0x28483E)[int(rng.integers(2))],int(rng.integers(1e6)),PR_turn(rng.uniform(0,360)),cuts=8)[0]
        except Exception: pass
# ---------------------------------------------------------------- лес
def bee(p,c,d,k=1.):
    """пчела на месте c, носом вдоль d (в плоскости земли)"""
    a=np.arctan2(d[0],d[1]);x=p[0]-c[0];y=p[1]-c[1];z=p[2]-c[2];u=(x*np.cos(a)-z*np.sin(a))/k;w=(x*np.sin(a)+z*np.cos(a))/k;y=y/k;q=(u,y,w);w2=(np.abs(u),y,w)
    return (low(egg(q,(0,.03,-.03),(.040,.038,.062)),ball(q,(0,.035,.045),.030))*k,egg(w2,(.055,.072,-.035),(.050,.010,.028))*k,np.sin(w*95))
def hive():
    """колода диких пчёл: бревно повалено и разодрано когтями, в проломе соты, мёд течёт на землю"""
    s=S();rng=np.random.default_rng(5630);bm,bh=bark(0x8A5E40,0x44291C,7.);C0=(0,.44);R0=.43;BE=[((-.12,.66,.62),(.3,1)),((.17,.52,.68),(-1,.4)),((.10,.86,.05),(1,.2)),((-.10,.90,-.28),(-.5,1)),((.30,.05,1.16),(-.6,-1))]
    rr=lambda p:np.hypot(p[0],p[1]-C0[1])
    def hole(p): t=np.arctan2(p[0],p[1]-C0[1]);return low(np.maximum(.30-p[2]+.0,np.abs(t-.1)-.0)*0+9,(np.sqrt((t/.95)**2+((p[2]-.52)/.52)**2)-1)*.34+.05*(fbm(p[0]*9,p[1]*9,p[2]*9,2)-.5))
    def hexa_(u,v,k=10.5):
        u,v=u*k,v*k;b=np.full(u.shape,9.);b2=b.copy();
        for dx,dy in((0,0),(.5,.8660)):
            cu=np.round(u-dx)+dx;cv=np.round((v-dy)/1.7320)*1.7320+dy;X,Y=np.abs(u-cu),np.abs(v-cv);h=np.maximum(X,X*.5+Y*.8660);b=np.minimum(b,h)
        return .5-b           # до стенки
    def comb(p): t=np.arctan2(p[0],p[1]-C0[1]);return hexa_(t*.36,p[2])
    def claw(p): t=np.arctan2(-p[0],p[1]-C0[1])*.43;return low(*[np.sqrt((t-.34-.10*k-.05*np.sin(p[2]*5))**2+(.9*np.maximum(np.abs(p[2]+.28)-.26+.05*k,0))**2)-.022 for k in range(3)])
    def f(p):
        x,y,z=p;r=rr(p);q=(y-C0[1],z+3.,x);sh=R0*(1-.05*z)+.045*(bh(q)-.35);shell=np.maximum(np.maximum(r-sh,np.abs(z)-.92),(R0*.80-r)*1.)*.85;shell=smax(shell,-(z-.90+.16*np.sin(np.arctan2(x,y-C0[1])*5)+.10*np.sin(np.arctan2(x,y-C0[1])*9)),.0) if False else shell
        shell=np.maximum(shell,-hole(p));shell=np.maximum(shell,-claw(p)*.8);back=np.maximum(np.maximum(r-R0*.86,np.abs(z+.80)-.10),-9);edge=np.maximum(np.maximum(np.abs(r-R0*.88)-.062,np.abs(np.abs(z)-.915)-.018),-hole(p))
        h=comb(p);co=np.maximum(np.maximum(r-R0*.72-.030*sm(.30,.06,h)+.02,np.abs(z-.05)-.80),.10-r)*.85
        g=fbm(x*3+1,y*3,z*3,2);pud=np.maximum((np.sqrt(((x-.10)/(.56+.16*np.sin(np.arctan2(x-.1,z-1.14)*3+1)))**2+((z-1.14)/.46)**2)-1)*.36,0);po=np.sqrt(np.maximum(pud,0)**2+np.maximum(np.abs(y-.0)-.0,0)**2)-.042
        dr=low(horn(p,[(-.10,.40,.66),(-.11,.24,.92),(-.10,.08,1.00),(-.06,.0,1.12)],[.075,.060,.055,.090],9),horn(p,[(.13,.36,.66),(.17,.22,.94),(.20,.06,1.02),(.22,.0,1.16)],[.065,.050,.050,.085],9),horn(p,[(.34,.52,.55),(.425,.36,.50),(.445,.22,.46),(.44,.15,.45)],[.05,.035,.028,.040],8),horn(p,[(-.35,.50,.34),(-.43,.36,.30),(-.445,.26,.28)],[.045,.030,.036],7));ho=blend(po,dr,.06)
        bs=[bee(p,c,d,1.25) for c,d in BE];mu=cover(lambda t:np.maximum(rr((x,y-t,z))-R0*1.03,np.abs(z)-.90),p,2.,.58,.050,.45);mu=np.maximum(mu,-hole(p)+.03)
        iron=[np.maximum(np.maximum(np.abs(r-R0*1.07)-.022,np.abs(z-c)-.048),-hole(p)) for c in(-.62,)]
        return [(shell,'bk'),(low(back,edge),'cu'),(co,'co'),(ho*.9,'ho'),(low(*[b[0] for b in bs]),'be'),(low(*[b[1] for b in bs]),'wi'),(mu*.8,'mo'),(low(*iron),'ir')]
    def bcol(p): return tint(bm.color,(p[1]-C0[1],p[2]+3.,p[0]))
    def cocol(p): h=comb(p);c=mix(rgb(0x8A4A0E),rgb(0xFFC64A),sm(.34,.12,h)[:,None]);n=noise(p[0]*6,p[1]*6,p[2]*6);return mix(c,rgb(0xFFE896),(sm(.10,.02,h)*.7)[:,None])*(.86+.24*n)[:,None]
    def becol(p):
        o=np.full(len(p[0]),9.,F);w=np.zeros(len(p[0]),F)
        for c,d in BE: a,_,t=bee(p,c,d,1.25);k=a<o;o=np.where(k,a,o);w=np.where(k,t,w)
        return mix(rgb(0xFFC22E),rgb(0x2A1C18),sm(-.2,.25,w)[:,None])
    ho=Mat(cloudy(0xFFB42A,0xF08A12,3),shine=1.,edge=1.1);ho.lit=.22;cm=Mat(cocol,shine=.6,edge=.4,glow=lambda p:np.full((len(p[0]),1),.16,F)*np.array([1.,.62,.12],F))
    m,=cast(big(RG,B,f,dict(bk=Mat(bcol,shine=.1,edge=.6),cu=Mat(lambda p:mix(rgb(0xC08A50),rgb(0xF0CC92),(.5+.5*np.cos(rr(p)*95+2*fbm(p[0]*4,p[1]*4,p[2]*4,2)))[:,None]),shine=.1,edge=.6),co=cm,ho=ho,be=Mat(becol,shine=.5,edge=.3),wi=Mat(0xDCF0FF,shine=.8,edge=.3),mo=colossi.mossmat(),ir=Mat(cloudy(0x8A92A6,0x4E5468,8),metal=True,edge=1.)),(-.78,-.08,-1.0),(.86,1.10,1.72),7000,.0215,.05))
    s.mesh([m],.25,dist=.5);ms=[];FG.boletes(ms,rng,((-.40,.10,-.50,.13,.10),(-.50,.02,-.34,.10,.08),(-.44,.04,-.66,.08,.06)));s.mesh(ms,.4,sway=KEEP,dist=.3)

    return s.save('hive0')
ALL=dict(icethrone0=(icethrone,),frozen0=(frozen,0),frozen1=(frozen,1),mammoth0=(mammoth,),colossus0=(colossus,),clutch0=(clutch,),nest0=(nest,),pike0=(pike,),bonethrone0=(bonethrone,),pyre0=(pyre,),hive0=(hive,))
if __name__=='__main__':
    for n in sys.argv[1:] or ALL: f,*a=ALL[n];f(*a);print('готово',n,flush=True)
