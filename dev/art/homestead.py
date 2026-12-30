"""Мелочь посёлков и дороги, отлитая по формулам: колоды, бочки, кувшины, грядка, наковальня, сани, снеговик, телега, куры.
Чертёж в метрах, y вверх, начало координат на земле под серединой вещи. Каждая функция ставит детали в очередь (job), put() отливает и сохраняет.
python homestead.py [имена], потом lean.py и press.py с env/ИМЯ."""
import sys,os,copy
from lodes import *
import veins as Z,kiln as Q
from colossi import pour,Rock,rockmat,moss
from critters import big
from whelps import plume,talon
from fur import EVEN
from sculpt import M,wrow
from kiln import rgb,mix,sm,fbm,Mat,cloudy,F,noise,horn,egg
from veins import low,local,far_,Heap,MOSSM
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Rt
import numpy as np
E_=lambda x=0,y=0,z=0:Rt.from_euler('yxz',[y,x,z],degrees=True).as_matrix()
def job(f,mats,lo,hi,tris,cell=.0105,**k): return big(RG,B,f,mats,lo,hi,tris,cell,**k)
def dup(m,at=(0,0,0),yaw=0.,k=1.,R=None):
    """ещё одна такая же отливка: повернуть, увеличить, поставить"""
    o=copy.copy(m);R=E_(0,yaw) if R is None else R;o.v=m.v@R.T*k+np.array(at);o.nn=None if m.nn is None else m.nn@R.T;return o
def put(n,ms):
    for m in ms: m.em=np.where(m.em<.05,0,m.em)
    s=S();s.mesh(ms,.35,dist=.3);return s.save(n)
def paintmat(a,b,f=5.,**k): return Mat(cloudy(a,b,f),**{**dict(shine=.25,edge=.6),**k})
IRON=lambda:Mat(lambda p:mix(rgb(0x333A46),rgb(0x76839A),sm(.30,.72,fbm(p[0]*11,p[1]*11,p[2]*11,3))[:,None]),shine=.55,edge=1.)
BRASS=lambda:Mat(cloudy(0xF6C45A,0x9A6622,8),shine=.6,edge=.9)
ROPEM=lambda:Mat(lambda p:mix(rgb(0x7E5C34),rgb(0xE4C486),(.5+.5*np.sin((p[0]+p[1]*1.3+p[2])*190))[:,None]),shine=.1,edge=.4)
def glow(a,b,k): m=Mat(cloudy(a,b,14),shine=.2);m.lit=k;return m
# ================================================================ доски и поленья
OAK=(0x5E3C22,0xA8713E,0xD09A5C);ASH=(0x6A4E36,0xBC9468,0xE4C496);DUSK=(0x352C38,0x6E5E66,0x96868A);PINEW=(0x7A5230,0xC48E56,0xEBBE82)
class Boards:
    """доски: L = [(середина, полуразмеры (вдоль волокна, поперёк, толщина), поворот)]; у каждой свой тон, сучки и трещины"""
    def __init__(s,L,col=OAK,r=.008,warp=.004,seed=1):
        g=np.random.default_rng(seed);s.L=[(np.array(c,float),np.array(h,float),np.eye(3) if R is None else np.array(R),g.uniform(.80,1.14),g.uniform(0,50)) for c,h,R in L];s.c=[rgb(x) for x in col];s.r=r;s.w=warp
    def q_(s,p,i): c,h,R,_,_=s.L[i];q=[p[k]-F(c[k]) for k in range(3)];return [sum(q[k]*F(R[k][j]) for k in range(3)) for j in range(3)]
    def one(s,p,i):
        h=s.L[i][1];o=s.L[i][4];x,y,z=s.q_(p,i);w=s.w*np.sin(x*9+o);return Q.box((x,y-w,z-w*.5),(0,0,0),tuple(h),min(s.r,h.min()*.8))
    def __call__(s,p): return far_([local(p,c,np.linalg.norm(h)*1.02,lambda q,i=i:s.one(q,i)) for i,(c,h,*_) in enumerate(s.L)])
    def mat(s,**k):
        def col(p):
            D=np.stack([s.one(p,i) for i in range(len(s.L))]);j=D.argmin(0);C=np.zeros((len(j),3),F)
            for i in np.unique(j):
                m=j==i;x,y,z=s.q_(tuple(a[m] for a in p),i);_,h,_,t,o=s.L[i];n=fbm(x*2.4+o,y*24+o,z*24,3);c=mix(mix(s.c[0],s.c[1],sm(.26,.52,n)[:,None]),s.c[2],(.8*sm(.54,.72,n))[:,None])
                kn=np.exp(-(((x-h[0]*np.sin(o))/.030)**2+((y-h[1]*.3*np.cos(o))/.018)**2));c=c*(1-.45*kn)[:,None];e=sm(h[0]-.010,h[0]-.004,abs(x));rg=.5+.5*np.sin(np.hypot(y*1.0+.02,z+h[2])*230);c=mix(c,mix(s.c[1],s.c[2],rg[:,None])*1.04,(e*.85)[:,None]);C[m]=c*t
            return np.clip(C,0,1)
        return Mat(col,**{**dict(shine=.18,edge=.65),**k})
class Logs:
    """поленья: L = [(откуда, куда, радиус, доля)], доля 0 круглое, 1 половина, 2 четверть; третий вектор — куда смотрит скол"""
    def __init__(s,L,bark=(0x3E2A1E,0x7E5A3C),wood=(0xC8904E,0xF2CC8C),seed=1):
        g=np.random.default_rng(seed);s.L=[];s.b=[rgb(x) for x in bark];s.w=[rgb(x) for x in wood]
        for a,b,r,k,up in L:
            a=np.array(a,float);b=np.array(b,float);l=np.linalg.norm(b-a);d=(b-a)/l;u=np.array(up,float);u-=d*(u@d);u/=np.linalg.norm(u);s.L.append((a,d,u,np.cross(d,u),l,r,k,g.uniform(0,50),g.uniform(.88,1.12)))
    def q_(s,p,i): a,d,u,v,*_=s.L[i];q=[p[k]-F(a[k]) for k in range(3)];return [sum(q[k]*F(e[k]) for k in range(3)) for e in(d,u,v)]
    def one(s,p,i):
        _,_,_,_,l,r,k,o,_=s.L[i];t,u,v=s.q_(p,i);R=np.hypot(u,v);a=np.arctan2(v,u);bk=.045*np.sin(a*9+2.2*np.sin(t*13+o)+o)+.03*np.sin(a*4+o);x=np.maximum(R-r*(1+bk),abs(t-l/2)-l/2+.006*np.sin(u*30+o)*(k>0))
        if k>0: x=np.maximum(x,u+.010*np.sin(t*19+o)*(r/.1))
        if k>1: x=np.maximum(x,v+.010*np.sin(t*15+o+2)*(r/.1))
        return x*.9
    def __call__(s,p): return far_([local(p,a+d*l/2,np.hypot(l/2,r)*1.06,lambda q,i=i:s.one(q,i)) for i,(a,d,u,v,l,r,*_) in enumerate(s.L)])
    def mat(s):
        def col(p):
            D=np.stack([s.one(p,i) for i in range(len(s.L))]);j=D.argmin(0);C=np.zeros((len(j),3),F)
            for i in np.unique(j):
                m=j==i;t,u,v=s.q_(tuple(a[m] for a in p),i);_,_,_,_,l,r,k,o,tn=s.L[i];R=np.hypot(u,v)/r;a=np.arctan2(v,u);n=fbm(a*3+o,t*5,R*0+o,3);bk=mix(s.b[0],s.b[1],sm(.30,.62,n*.6+.4*(.5+.5*np.sin(a*9+2.2*np.sin(t*13+o)+o)))[:,None])
                rg=.5+.5*np.sin(R*r*260+1.5*fbm(u*20,v*20,o+t*0,2)*4);face=mix(s.w[0],s.w[1],(.25+.75*rg)[:,None]);face=face*(1-.35*sm(.90,1.0,R))[:,None];sp=mix(s.w[0],s.w[1],sm(.30,.66,fbm(t*3+o,u*34,v*34,3))[:,None])
                end=(np.minimum(t,l-t)<.010);cutf=(k>0)&(R<.93)&~end;C[m]=np.where(end[:,None],face,np.where(cutf[:,None],sp,bk))*tn
            return np.clip(C,0,1)
        return Mat(col,shine=.12,edge=.55)
def shards(g,N,r0,r1,h=(.030,.010,.018),y=.008,clear=()):
    """щепки или осколки вокруг: коробочки вповалку"""
    L=[]
    while len(L)<N:
        a=g.uniform(0,6.28);r=g.uniform(r0,r1);k=g.uniform(.6,1.4);c=(np.cos(a)*r,y,np.sin(a)*r)
        if any(np.hypot(c[0]-x,c[2]-z)<q for x,z,q in clear): continue
        L.append((c,np.array(h)*k,E_(g.uniform(-14,14),g.uniform(0,360),g.uniform(-14,14))))
    return L
# ================================================================ колоды
def block0():
    """колода с зарубками, на ней половина чурбака, рядом наколотые поленья и щепа"""
    g=np.random.default_rng(5);W=(rgb(0xC08848),rgb(0xF4D090));R_=lambda x,y,z:.232+.085*np.exp(-np.maximum(y,-.03)/.075)*(.62+.38*np.sin(np.arctan2(z,x)*5+.8))+.010*np.sin(np.arctan2(z,x)*3)
    def f(p):
        x,y,z=p;a=np.arctan2(z,x);r=np.hypot(x,z);bk=.011*np.sin(a*17+2.4*np.sin(y*11)+1.3*np.sin(a*3));top=.420+.006*np.sin(x*21+z*9);d=np.maximum(r-R_(x,y,z)-bk*sm(.425,.39,y),y-top)
        for c,ang,w in(((.03,.06),.5,.10),((-.07,-.02),-.35,.085),((.06,-.09),1.9,.08),((-.02,.12),1.2,.07)):
            u=(x-c[0])*np.cos(ang)+(z-c[1])*np.sin(ang);v=-(x-c[0])*np.sin(ang)+(z-c[1])*np.cos(ang);d=np.maximum(d,-np.maximum(np.maximum(abs(v)*2.4-(y-.392)*1.,-9),abs(u)-w)*.38)
        mo=np.maximum(d-.007-.010*fbm(x*24,y*24,z*24,3),np.maximum(y-.11-.09*np.sin(a+2.6)-.045*np.sin(a*4+1)-.02*np.sin(a*9),-.02-y));mo=np.maximum(mo,-(np.sin(a+2.2)+.45)*.06);rr=low(*[np.hypot(r-q-.006*np.sin(a*3+q*40),y-top)-.0042 for q in(.075,.118,.160,.198)]);rr=np.maximum(rr,abs(y-top)-.0045);return [(d*.85,'w'),(mo*.8,'mo'),(rr*.8,'rr')]
    def wc(p):
        x,y,z=p;r=np.hypot(x,z);a=np.arctan2(z,x);bark=mix(rgb(0x3A271C),rgb(0x86603E),sm(.28,.70,fbm(a*3.4,y*3,r*0+2,3)*.55+.45*(.5+.5*np.sin(a*17+2.4*np.sin(y*11)+1.3*np.sin(a*3))))[:,None]);rg=.5+.5*np.sin(r*165+3*fbm(x*9,z*9,y*0,2)*3);face=mix(W[0],W[1],(.2+.8*rg)[:,None]);cr=np.exp(-((np.sin(a*2.5+1)*r)/.004)**2)*(r<.17)*.4;face=face*(1-cr-.35*sm(.205,.235,r))[:,None]
        return np.where(((y>.400)|((y>.36)&(r<.19)))[:,None],face,bark)
    J=[job(f,dict(w=Mat(wc,shine=.12,edge=.55),mo=MOSSM,rr=Mat(0xB07A40,shine=.1,edge=.2)),(-.36,-.05,-.36),(.36,.45,.36),2100,.0090)]
    up=Logs([((.015,.412,.0),(.02,.70,.012),.118,1,(.35,0,1))],seed=3);J.append(job(lambda p:[(up(p),'w')],dict(w=up.mat()),(-.13,.39,-.14),(.16,.73,.16),420,.0085))
    P=[((-.62,.062,.33),(-.33,.060,.10),.085,2,(-.3,-1,.2)),((-.74,.055,.02),(-.50,.058,-.20),.080,1,(0,1,.2)),((-.52,.060,-.22),(-.30,.062,-.52),.085,2,(.5,-.9,0)),((-.68,.165,.20),(-.40,.150,-.06),.078,2,(0,1,.5)),((.34,.060,.36),(.63,.062,.20),.085,1,(.2,1,.1)),((.46,.060,.04),(.76,.058,-.06),.080,2,(0,-1,.4)),((.33,.055,-.42),(.58,.060,-.20),.078,2,(-.4,.8,.3)),((.40,.160,.24),(.70,.150,.06),.074,2,(.1,1,-.6)),((-.20,.055,.60),(.08,.055,.56),.076,1,(0,1,-.5))]
    for S_ in(P[:4],P[4:8],P[8:]): l=Logs(S_,seed=len(J));A=np.array([q[:2] for q in S_]).reshape(-1,3);J.append(job(lambda p,l=l:[(l(p),'w')],dict(w=l.mat()),A.min(0)-.10,A.max(0)+.10,len(S_)*190,.0092))
    c=Boards(shards(g,22,.30,.78),PINEW,r=.003,seed=9);J.append(job(lambda p:[(c(p),'c')],dict(c=c.mat()),(-.84,-.02,-.84),(.84,.045,.84),420,.0072))
    return put('block0',pour(J))
def block1():
    """начатый каменный блок с резной каймой и листом, на нём киянка и зубило, вокруг осколки"""
    g=np.random.default_rng(6);bs=Heap([((-.02,.16,.0),(.31,.20,.25),71,dict(n=20,soft=.22,rough=.6)),((.25,.07,.20),(.13,.10,.12),72,{}),((-.29,.06,-.17),(.14,.10,.12),73,{})])
    def f(p):
        x,y,z=p;q=(x*np.cos(.10)-z*np.sin(.10),y,x*np.sin(.10)+z*np.cos(.10));sl=Q.box(q,(0,.425,0),(.265,.075,.205),.018);rough=np.maximum(sl-.030-.030*fbm(x*13,y*13,z*13,3),np.maximum(q[0]*.9+q[2]*.5-.04,-(q[0]+.40)));sl2=np.where(q[0]*.9+q[2]*.5<.04,rough,sl)
        u,v=q[0],q[2];gr=abs(np.maximum(abs(u)/.225,abs(v)/.165)-1)*.16-.008;e=np.maximum(gr,abs(y-.50)-.012);s_=np.maximum(sl,-e*.9);wk=(u*.9+v*.5>.04);d=np.where(wk,s_,np.minimum(sl2,9.))
        lf=low(*[np.maximum(np.sqrt(((((u-.12)*np.cos(t)+v*np.sin(t))-.050)/.050)**2+((-(u-.12)*np.sin(t)+v*np.cos(t))/.022)**2)*.022-.022,abs(y-.500)-.011) for t in np.radians((-100,-50,0,50,100))]);return [(d*.8,'sl'),(np.where(wk,lf,.05)*.8,'lf')]
    J=[job(lambda p:[(bs(p),'b')],dict(b=rockmat(0x4E4C5C,0x7E7C8E,0xA8A6B6,None,7,.25,.5)),(-.50,-.04,-.36),(.44,.42,.38),900,.0125),job(f,dict(sl=Mat(lambda p:mix(mix(rgb(0xA89A84),rgb(0xDCD0B8),sm(.3,.65,fbm(p[0]*7,p[1]*7,p[2]*7,3))[:,None]),rgb(0xF4ECDA),(.6*sm(.60,.75,fbm(p[0]*40,p[1]*40,p[2]*40,2)))[:,None]),shine=.15,edge=.8),lf=Mat(0xF2E8D0,shine=.2,edge=.8)),(-.34,.32,-.28),(.33,.54,.28),1300,.0088)]
    hd=Logs([((-.20,.560,-.09),(-.07,.560,-.02),.055,0,(0,1,0))],bark=(0x9A6432,0xD8A060),seed=4);h2=Logs([((-.150,.555,-.035),(-.225,.528,.155),.016,0,(0,1,0))],bark=(0x6E4424,0xB07A44),seed=5)
    def tl(p):
        ch=Q.rod(p,(.0,.520,.10),(-.10,.520,.02),.012,.010);tip=Q.rod(p,(.0,.520,.10),(.035,.516,.128),.011,.004);cl=Q.rod(p,(-.10,.520,.02),(-.112,.520,.010),.017,.017);return [(hd(p),'h'),(h2(p),'g'),(low(ch,tip),'st'),(cl,'br')]
    J.append(job(tl,dict(h=hd.mat(),g=h2.mat(),st=IRON(),br=BRASS()),(-.29,.49,-.17),(.06,.64,.19),620,.0062))
    R2=[]
    while len(R2)<18:
        a=g.uniform(0,6.28);r=g.uniform(.46,.80);k=g.uniform(.022,.060);R2.append(((np.cos(a)*r,k*.45,np.sin(a)*r),(k,k*.7,k*.8),int(g.integers(1e5)),dict(n=12,soft=.12,rough=.3)))
    s_=Heap(R2);J.append(job(lambda p:[(s_(p),'s')],dict(s=rockmat(0xA89A84,0xCFC2AA,0xEDE4D0,None,3,.2,.2)),(-.90,-.02,-.90),(.90,.10,.90),700,.0095))
    return put('block1',pour(J))
# ================================================================ бочки, ящики, мешки
def cask(p,at,k=1.,H=.64,n=13,seed=0):
    """бочка: клёпки, щели, четыре обруча с заклёпками; отдаёт (клёпки, обручи, заклёпки, нутро)"""
    x,y,z=[(p[i]-F(at[i]))/F(k) for i in range(3)];r=np.hypot(x,z);a=np.arctan2(z,x);R=.204+.058*np.maximum(np.sin(np.pi*np.clip(y/H,0,1)),0)**.85;s_=(a/(2*np.pi)*n)%1;gv=.010*np.exp(-(np.minimum(s_,1-s_)*2*np.pi*R/n/.0075)**2);i=np.floor(a/(2*np.pi)*n);top=H+.010*np.sin(i*2.3+seed)
    b=np.maximum(r-R+gv,np.maximum(y-top,-y));b=np.maximum(b,-np.maximum(r-R+.030,.50-y));ho=low(*[np.maximum(abs(r-R-.004)-.0075,abs(y-h-.003*np.sin(a*2+h*9))-w)*.9 for h,w in((.070,.026),(.185,.019),(.455,.019),(.572,.026))]);rv=low(*[egg((x,y,z),(np.cos(t)*(.204+.058*np.sin(np.pi*h/H)**.85+.013),h,np.sin(t)*(.204+.058*np.sin(np.pi*h/H)**.85+.013)),(.011,.011,.011)) for h,t in((.070,.6),(.185,.5),(.455,.7),(.572,.6),(.070,3.8),(.572,3.7),(.185,3.6),(.455,3.9),(.572,-1.0),(.070,-1.1),(.185,-1.2),(.455,-.9))])
    return b*k*.85,ho*k*.85,rv*k,(r-R+.020)*k
def caskmat(at,k,col,n=13,H=.64):
    c0,c1,c2=(rgb(c) for c in col)
    def c(p):
        x,y,z=[(p[i]-F(at[i]))/F(k) for i in range(3)];a=np.arctan2(z,x);r=np.hypot(x,z);i=np.floor(a/(2*np.pi)*n);n_=fbm(a*9+i*3,y*2.6+i,r*12,3);q=mix(mix(c0,c1,sm(.26,.52,n_)[:,None]),c2,(.75*sm(.55,.72,n_))[:,None])*(.92+.16*np.sin(i*2.7))[:,None];q=q*(1-.35*sm(.10,.0,y))[:,None];return np.where((y>H-.012)[:,None],mix(c1,c2,.5)*1.02,q)
    return Mat(c,shine=.2,edge=.6)
def crate(at,h,yaw,col,seed,gap=.10,lid=True):
    """ящик из дощечек: по три на сторону, стойки по углам"""
    R=E_(0,yaw);A=lambda x,y,z:tuple(np.array(at)+R@np.array([x,y,z])*h);L=[];T=h*.075
    for sg in(-1,1):
        for q in(-.64,0,.64):
            L.append((A(0,1+q,sg*.93),(h*.98,h*(.32-gap*.2),T),R));L.append((A(sg*.93,1+q,0),(h*.90,h*(.32-gap*.2),T),R@E_(0,90)))
        for sz in(-1,1): L.append((A(sg*.86,1.0,sz*1.03),(h*1.04,h*.13,T*.8),R@E_(0,0,90)))
    L.append((A(0,.10,0),(h*.9,h*.06,h*.9),R));return Boards(L,col,r=.006,warp=.003,seed=seed)
def sack(p,c,k=1.,tie=.0,yaw=0.):
    """мешок: брюхо, складки к завязке, раскрытый хохолок; отдаёт (ткань, верёвка)"""
    x,y,z=[(p[i]-F(c[i]))/F(k) for i in range(3)];a=np.arctan2(z,x)+yaw;fo=.010*np.sin(a*9)*sm(.12,.30,y)+.008*np.sin(a*3+1)
    d=egg((x,y,z),(0,.165,0),(.175,.175,.155));d=Q.blend(d,egg((x,y,z),(.03,.09,.02),(.180,.11,.165)),.05);d=Q.blend(d,horn((x,y,z),[(0,.29,0),(.006,.345,.0),(.010,.37,.0)],[.075,.036,.036],6),.045);t=np.maximum(np.hypot(x-.012,z)-(.036+.75*np.maximum(y-.365,0))*(1+.22*np.sin(a*6)),np.maximum(y-.425-.010*np.sin(a*5),.355-y));d=low(d,t);d=np.maximum(d-fo,-y);rp=(np.hypot(np.hypot(x-.008,z)-.044,(y-.352)/1.25)-.0105)
    return d*k*.8,rp*k*.85
SACK=lambda a=0xE2C68C,b=0x8E6C3E:Mat(lambda p:mix(rgb(b),rgb(a),np.clip(.30+.55*fbm(p[0]*8,p[1]*8,p[2]*8,2)+.22*np.sin(p[1]*330)*np.sin((p[0]+p[2])*330),0,1)[:,None]),shine=.05,edge=.5)
def fruit(c,L,r): return lambda p:low(*[egg(p,(c[0]+x,c[1]+y,c[2]+z),(r*k,r*k*.92,r*k)) for x,y,z,k in L])
def fruitmat(cs,f=7.): cs=[rgb(c) for c in cs];return Mat(lambda p:mix(mix(cs[0],cs[1],sm(.40,.56,noise(p[0]*f+3,p[1]*f,p[2]*f+7))[:,None]),cs[2],sm(.62,.80,noise(p[0]*f*1.7+9,p[1]*f*1.7,p[2]*f*1.7))[:,None]),shine=.75,edge=.5)
HEAPED=[(np.cos(a)*r,y,np.sin(a)*r,1.+.08*np.sin(a*3)) for a,r,y in((0,.135,0),(.9,.13,.006),(1.8,.135,0),(2.7,.13,.01),(3.6,.135,0),(4.5,.13,.008),(5.4,.135,0),(.5,.062,.052),(2.6,.062,.056),(4.6,.062,.050))]+[(0,.105,0,1.)]
def barrels(kind):
    A=((-.30,0,.10),1.05);C=((.29,0,.25),.95);col=((0x57351E,0xA0693A,0xCB9458),(0x2E2834,0x655A6A,0x8E8290))[kind];met=IRON() if kind==0 else BRASS();J=[]
    def bar(at,k,more,mats,tris,hi=.70):
        def f(p): b,ho,rv,inn=cask(p,at,k);return [(b,'b'),(low(ho,rv),'h')]+more(p,inn)
        J.append(job(f,dict(b=caskmat(at,k,col),h=met,**mats),(at[0]-.32*k,-.02,at[2]-.32*k),(at[0]+.32*k,hi,at[2]+.32*k),tris,.0088))
    water=Mat(lambda p:mix(rgb(0x1E5E8A) if kind==0 else rgb(0x243A5E),rgb(0x8ED8F0),sm(.52,.74,fbm(p[0]*16+2,p[2]*16,p[1]*0,3))[:,None]),shine=1.,edge=.2)
    def first(p,inn):
        x,y,z=p;at,k=A;w=np.maximum(inn,abs(y-.585*k)-.012-.004*np.sin((x-z)*46))
        if kind==0:      # ковш с длинной ручкой
            c=(at[0]+.06,.62,at[2]-.02);r=np.hypot(x-c[0],z-c[2]);cup=np.maximum(abs(np.maximum(r-.062-.12*(y-c[1]),c[1]-.050-y))-.007,y-c[1]-.045);hn=Q.rod(p,(c[0]+.06,c[1]+.035,c[2]-.02),(c[0]+.26,c[1]+.115,c[2]-.10),.013,.010);return [(w,'wa'),(low(cup,hn),'la')]
        tn=low(Q.rod(p,(at[0]+.02,.54,at[2]+.05),(at[0]+.20,.88,at[2]+.16),.013,.010),Q.rod(p,(at[0]+.06,.54,at[2]+.02),(at[0]+.13,.89,at[2]+.22),.013,.010),egg(p,(at[0]+.105,.70,at[2]+.105),(.022,.022,.022)));return [(w,'wa'),(tn,'la')]
    bar(*A,first,dict(wa=water,la=paintmat(0xE4B878,0x9A6A36,9) if kind==0 else IRON()),1900,.94)
    if kind==0:
        ap=fruit((C[0][0],.600,C[0][2]),HEAPED,.056);st=lambda p:low(*[Q.rod(p,(C[0][0]+x,.600+y+.046,C[0][2]+z),(C[0][0]+x*1.1+.006,.600+y+.072,C[0][2]+z),.0045,.0035) for x,y,z,k in HEAPED]);lf=lambda p:low(*[egg(p,(C[0][0]+x+.018,.600+y+.066,C[0][2]+z),(.020,.007,.011)) for x,y,z,k in HEAPED[1::3]])
        bar(*C,lambda p,inn:[(ap(p),'ap'),(low(st(p),np.maximum(inn,abs(p[1]-.56)-.02)),'st'),(lf(p),'lf')],dict(ap=fruitmat((0xE23A26,0xF2682E,0xFFC24A)),st=Mat(0x4A3020),lf=paintmat(0x8CC04A,0x4A8030,20)),2100,.76)
    else:
        co=Heap([((C[0][0]+x*1.05,.600+y,C[0][2]+z*1.05),(.062,.052,.058),900+i,dict(n=14,soft=.10,rough=.3)) for i,(x,y,z,k) in enumerate(HEAPED)]);hot=lambda p:np.maximum(np.hypot(p[0]-C[0][0],p[2]-C[0][2])-.17,abs(p[1]-.600)-.022)
        bar(*C,lambda p,inn:[(co(p),'co'),(hot(p),'hot')],dict(co=Mat(cloudy(0x4C4654,0x1C1A22,12),shine=.4,edge=.9),hot=glow(0xFFB23C,0xF2501A,.9)),2000,.74)
    if kind==0:
        cr=crate((.20,0,-.34),.20,14,PINEW,3);st=lambda p:Q.box(p,(.20,.31,-.34),(.17,.045,.17),.03)-.020*fbm(p[0]*24,p[1]*24,p[2]*24,2)
        CA=[((.10,.37,-.44),(.30,.40,-.30)),((.17,.37,-.47),(.35,.39,-.38)),((.06,.37,-.34),(.24,.40,-.22))]
        ca=lambda p:low(*[horn(p,[tuple(np.array(a)*(1-t)+np.array(b)*t) for t in(0,.5,1)],[.008,.024,.030],8)-.0012*np.sin((p[0]+p[2])*260) for a,b in CA]);gr=lambda p:low(*[horn(p,[b,(b[0]+.05+dx,b[1]+.045,b[2]+.05+dz),(b[0]+.075+dx*2,b[1]+.040,b[2]+.085+dz*2)],[.008,.011,.003],5) for a,b in CA for dx,dz in((0,0),(.022,-.014),(-.016,.016))])
        J.append(job(lambda p:[(cr(p),'c'),(st(p),'s'),(ca(p),'ca'),(gr(p),'gr')],dict(c=cr.mat(),s=Mat(lambda p:mix(rgb(0xA87A2E),rgb(0xF4D47C),(.5+.5*np.sin((p[0]*1.3+p[2])*210+4*np.sin(p[2]*60)))[:,None]),shine=.2,edge=.5),ca=paintmat(0xFF9A3A,0xE0601A,12,shine=.5),gr=paintmat(0x9AD04E,0x4C8A2E,18)),(-.04,-.02,-.60),(.50,.50,-.06),2100,.0085))
        J.append(job(lambda p:[(a,b) for a,b in zip(sack(p,(-.40,0,-.36),1.02,yaw=.6),('s','r'))]+[(np.maximum(sack(p,(-.40,0,-.36),1.02,yaw=.6)[0]-.007,np.maximum(abs(p[0]+.42)-.050,abs(p[1]-.16)-.045)),'pa')],dict(s=SACK(),r=ROPEM(),pa=paintmat(0x7E98B8,0x48607E,12)),(-.62,-.02,-.58),(-.18,.47,-.14),1100,.0085))
    else:
        cr=crate((.22,0,-.34),.20,14,(0x3A3038,0x7A6668,0xA08C88),4);ing=[((.13+.09*i,.415+.0,-.40),(.075,.036,.032),E_(0,78+4*i)) for i in range(3)]+[((.17+.09*i,.415,-.27),(.075,.036,.032),E_(0,84-5*i)) for i in range(2)];go=Boards(ing,(0xE09A2E,0xFFC24A,0xFFE48C),r=.012,warp=0)
        J.append(job(lambda p:[(cr(p),'c'),(go(p),'g'),(Q.box(p,(.22,.30,-.34),(.17,.07,.17),.02),'k')],dict(c=cr.mat(),g=Mat(cloudy(0xFFD25E,0xC07A1E,16),shine=.9,edge=1.),k=paintmat(0x4A3A40,0x2A2228,10)),(-.02,-.02,-.60),(.48,.50,-.08),1500,.0085))
        ba=lambda p:low(*[Q.box((lambda q:(q[0]*np.cos(.35)-q[2]*np.sin(.35),q[1],q[0]*np.sin(.35)+q[2]*np.cos(.35)))([p[0]+.34,p[1],p[2]+.42]),(0,y,z),(.23,.021,.021),.006) for y,z in((.025,-.055),(.025,0),(.025,.055),(.070,-.028),(.070,.028))]);J.append(job(lambda p:[(ba(p),'i')],dict(i=Mat(lambda p:mix(rgb(0x5A6478),rgb(0xA8B4C8),sm(.3,.7,fbm(p[0]*10,p[1]*40,p[2]*40,2))[:,None]),shine=.7,edge=1.)),(-.62,-.02,-.60),(-.06,.11,-.24),420,.0085))
    return put(f'barrels{kind}',pour(J))
def barrels0(): return barrels(0)
def barrels1(): return barrels(1)
# ================================================================ глина
CLAYM=lambda a,b,c:Mat(lambda p:mix(mix(rgb(b),rgb(a),sm(.0,.45,p[1])[:,None]),rgb(c),(.55*sm(.52,.74,fbm(p[0]*5+2,p[1]*3,p[2]*5,3)))[:,None]),shine=.3,edge=.5)
class Jar:
    """кувшин по очертанию (высоты, радиусы): стенка, нутро, глазурь с потёками, пояски и зубчатый узор, ручки"""
    def __init__(s,at,k,Y,R,glaze=None,zig=(),bands=(),ears=()):
        s.at,s.k=at,k;s.Y,s.f=Y,PchipInterpolator(Y,R);s.g,s.z,s.b,s.e=glaze,zig,bands,ears
    def __call__(s,p):
        x,y,z=[(p[i]-F(s.at[i]))/F(s.k) for i in range(3)];r=np.hypot(x,z);a=np.arctan2(z,x);T=s.Y[-1];q=np.clip(y,s.Y[0],T);R=s.f(q).astype(F);dR=s.f(q,1).astype(F);n=1/np.sqrt(1+np.minimum(dR*dR,6));w=(r-R)*n;o=lambda h:np.maximum(np.maximum(w-h,-(w+.012)),np.maximum(y-T,s.Y[0]-y))
        d=np.maximum(np.maximum(w,np.maximum(y-T,s.Y[0]-y)),-np.maximum((r-R+.024)*n,T-.16-y));lip=np.hypot(r-s.f(T)+.006,y-T)-.016;d=np.minimum(d,lip);L=[(d,'c')]
        if s.g is not None: L.append((np.maximum(o(.0085),s.g+.030*np.sin(a*5+1)+.018*np.sin(a*11)-y),'g'));L[-1]=(np.minimum(L[-1][0],lip-.004),'g')
        if s.b: L.append((low(*[np.maximum(o(.006),abs(y-h)-t) for h,t in s.b]),'b'))
        if s.z: L.append((low(*[np.maximum(o(.006),(abs(y-h-A*(abs(((a*N/6.2832)%1)*2-1)*2-1))-t)*.6) for h,A,N,t in s.z]),'z'))
        if s.e: L.append((low(*[horn((x,y,z),[(np.cos(t)*u,v,np.sin(t)*u) for u,v in s.e[1]],[s.e[2]]*len(s.e[1]),8) for t in s.e[0]]),'c'))
        return [(d*s.k*.85,n) for d,n in L]
    def box(s,pad=.03): m=float(max(s.f(np.linspace(s.Y[0],s.Y[-1],40))))+pad;m=max(m,max([u for u,_ in s.e[1]])+s.e[2]+pad if s.e else 0);return (s.at[0]-m*s.k,s.at[1]-.02,s.at[2]-m*s.k),(s.at[0]+m*s.k,s.at[1]+(s.Y[-1]+.04)*s.k,s.at[2]+m*s.k)
TEAL=lambda:Mat(cloudy(0x35BDB4,0x147A80,9),shine=.9,edge=.6);CREAM_=lambda:Mat(cloudy(0xF6E8C8,0xD2B484,9),shine=.3,edge=.5);BRICK=lambda:Mat(cloudy(0xD8502E,0x963018,9),shine=.4,edge=.5)
AMPH=([0,.03,.22,.44,.58,.66,.74,.78],[.095,.105,.215,.225,.150,.086,.098,.118]);POT=([0,.03,.18,.34,.46,.54,.60],[.10,.115,.215,.205,.120,.095,.125]);JUG=([0,.02,.14,.26,.38,.46,.50],[.080,.092,.155,.140,.075,.062,.085])
EARS=lambda a=0.,k=1.:((a,a+np.pi),[(.10*k,.70),(.19*k,.715),(.225*k,.62),(.205*k,.52)],.017)
def jars0():
    """кувшины в глазури, корзина с финиками и апельсинами, скатанный ковёр"""
    J=[]
    for q,m,t in((Jar((-.27,0,.14),1.03,*AMPH,glaze=.50,zig=((.325,.030,11,.011),),bands=((.385,.010),(.265,.010)),ears=EARS(.7)),dict(c=CLAYM(0xE88A50,0x9A4E2C,0xF6B074),g=TEAL(),b=CREAM_(),z=CREAM_()),1700),(Jar((.26,0,.20),1.0,*POT,zig=((.27,.026,10,.012),),bands=((.33,.009),(.21,.009),(.465,.014))),dict(c=CLAYM(0xF0AE6C,0xB06A3A,0xFFD09A),b=TEAL(),z=BRICK()),1200),(Jar((.03,0,-.26),.92,*JUG,glaze=.26,bands=((.15,.012),),ears=((2.4,),[(.07,.45),(.17,.46),(.185,.33),(.14,.22)],.017)),dict(c=CLAYM(0xD8703E,0x8A4022,0xF09A62),g=Mat(cloudy(0xF6C24A,0xC07A1E,9),shine=.9,edge=.6),b=CREAM_()),900)):
        lo,hi=q.box();J.append(job(q,m,lo,hi,t,.0090))
    c=(.45,-.27);rng=np.random.default_rng(2);G=[(np.cos(a)*r,y,np.sin(a)*r,1+.1*np.sin(a*7)) for a,r,y in((.2,.115,0),(1.25,.115,.004),(2.3,.115,0),(3.35,.115,.006),(4.4,.115,0),(5.45,.115,.003),(.9,.045,.045),(3.0,.05,.045),(5.0,.045,.05))]
    def bk(p):
        x,y,z=p[0]-F(c[0]),p[1],p[2]-F(c[1]);r=np.hypot(x,z);a=np.arctan2(z,x);R=.155+.062*np.clip(y/.24,0,1);wv=.0075*np.sin(a*14)*np.sin(y*3.1416/.034);d=np.maximum(np.maximum(r-R-wv,np.maximum(y-.235,.01-y)),-np.maximum(r-R+.028,.13-y));rim=np.hypot(r-.208,y-.238)-.019-.003*np.sin(a*26+y*120);cl=np.maximum(np.maximum(r-R-.014-.006*np.sin(a*12),abs(y-.165+.07*abs(np.sin(a*2+.4)))-.055),-(r-R+.004));return [(d*.8,'bk'),(rim*.8,'rm')]
    ap=fruit((c[0],.232,c[1]),G,.060);lv=lambda p:low(*[egg(p,(c[0]+x+.02,.232+y+.058,c[1]+z),(.026,.008,.014)) for x,y,z,k in G[6:]])
    J.append(job(lambda p:bk(p)+[(ap(p),'ap'),(lv(p),'lv')],dict(bk=Mat(lambda p:mix(rgb(0x8A5E2C),rgb(0xE8BC72),(.5+.5*np.sin(np.arctan2(p[2]-c[1],p[0]-c[0])*14)*np.sin(p[1]*3.1416/.034))[:,None]),shine=.15,edge=.5),rm=paintmat(0xF0CC84,0xA87A3C,16),ap=fruitmat((0xFF9A2E,0xF27A1E,0xFFC04A)),lv=paintmat(0x7CB84A,0x40762C,20)),(.20,-.01,-.52),(.70,.37,-.02),1500,.0080))
    a,b=np.array([-.64,.098,-.08]),np.array([-.30,.098,-.42]);d=(b-a)/np.linalg.norm(b-a);l=np.linalg.norm(b-a);e=np.array([-d[2],0,d[0]])
    def rug(p):
        q=[p[i]-F(a[i]) for i in range(3)];t=sum(q[i]*F(d[i]) for i in range(3));u=q[1];v=sum(q[i]*F(e[i]) for i in range(3));r=np.hypot(u,v);th=np.arctan2(u,v);sp=((r/.026-th/6.2832)%1);gr=.012*np.exp(-(np.minimum(sp,1-sp)/.16)**2)*(r>.02);en=abs(t-l/2)-l/2+gr;lap=.012*np.clip((th+3.14)/6.28,0,1);D=np.maximum(r-.082-lap,en);bd=np.maximum(r-.0875-lap,np.minimum.reduce([abs(t-h)-w for h,w in((.06,.016),(l-.06,.016),(l/2,.030))]));rp=low(*[np.hypot(r-.098,t-h)-.0085 for h in(.125,l-.125)])
        fr=low(*[horn(p,[tuple(a+d*(t0)+e*np.cos(w)*.075+np.array([0,1,0])*np.sin(w)*.075),tuple(a+d*(t0+sg*.045)+e*np.cos(w)*.080+np.array([0,1,0])*(np.sin(w)*.075-.018))],[.010,.004],3) for t0,sg in((0,-1),(l,1)) for w in(.3,1.2,2.1,3.0,4.2,5.4)]);return [(D*.85,'r'),(bd*.85,'y'),(rp,'rp'),(fr,'y')]
    J.append(job(rug,dict(r=Mat(cloudy(0xD8402E,0x8E1E22,7),shine=.05,edge=.5),y=Mat(cloudy(0xFFD27A,0xD0923A,9),shine=.1,edge=.5),rp=ROPEM()),(-.80,-.01,-.58),(-.14,.21,.08),1100,.0085));return put('jars0',pour(J))
def pots():
    """два кувшина кочевников, пиала и черепок"""
    J=[]
    for q,m,t in((Jar((-.16,0,.02),.94,*AMPH,glaze=.56,zig=((.30,.034,9,.013),),bands=((.375,.012),(.225,.012)),ears=EARS(2.2)),dict(c=CLAYM(0xE88A50,0x9A4E2C,0xF6B074),g=TEAL(),b=CREAM_(),z=TEAL()),1600),(Jar((.25,0,.08),.80,*POT,glaze=.34,zig=((.22,.024,9,.012),)),dict(c=CLAYM(0xF0AE6C,0xB06A3A,0xFFD09A),g=Mat(cloudy(0xF6C24A,0xC07A1E,9),shine=.9,edge=.6),z=BRICK()),900)): lo,hi=q.box();J.append(job(q,m,lo,hi,t,.0090))
    bw=Jar((.07,0,-.17),1.,[0,.02,.06,.105],[.040,.050,.090,.105],bands=((.075,.010),));sh=Jar((0,0,0),1.,*POT,bands=((.33,.009),),zig=((.27,.026,10,.012),));R=E_(74,20,30)
    def shd(p): q=[p[0]+.42,p[1]-.03,p[2]-.22];q=[sum(q[k]*F(R[k][j]) for k in range(3)) for j in range(3)];q[1]=q[1]+.30;q[0]=q[0]+.17;cutp=np.maximum(-(q[0]-.10+.02*np.sin(q[1]*60)),abs(q[1]-.29+.02*np.sin(q[2]*50))-.12);w=sh(q);r=np.hypot(q[0],q[2]);inn=-(r-sh.f(np.clip(q[1],0,.6)).astype(F)+.026);return [(np.maximum(np.maximum(d,cutp),inn),n) for d,n in w]
    J.append(job(bw,dict(c=CLAYM(0xF0AE6C,0xB06A3A,0xFFD09A),b=TEAL()),(-.07,-.01,-.31),(.21,.14,-.03),300,.0070));J.append(job(shd,dict(c=CLAYM(0xE88A50,0x9A4E2C,0xF6B074),b=CREAM_(),z=TEAL()),(-.68,-.02,-.02),(-.18,.26,.46),420,.0085));return put('pots',pour(J))
# ================================================================ грядка
class Wattle:
    """плетень: колья и прутья, что обходят их то с одной, то с другой стороны"""
    def __init__(s,hx,hz,nx,nz,H=.33):
        s.hx,s.hz,s.nx,s.nz,s.H=hx,hz,nx,nz,H;g=np.random.default_rng(4);s.K=[((x,-.04,z),(x+g.uniform(-.02,.02),H+g.uniform(.02,.09),z+g.uniform(-.02,.02))) for x,z in [(q,sg*hz) for q in np.linspace(-hx,hx,nx) for sg in(-1,1)]+[(sg*hx,q) for q in np.linspace(-hz,hz,nz)[1:-1] for sg in(-1,1)]]
    def sticks(s,p): return low(*[local(p,(np.array(a)+b)/2,.24,lambda q,a=a,b=b:np.maximum(Q.rod(q,a,b,.024,.021),(q[1]-b[1]+.5*(q[0]-b[0])+.012)*.8)) for a,b in s.K])
    def rods(s,p):
        x,y,z=p;D=[]
        for k,h in enumerate((.055,.105,.155,.205,.255)):
            sg=(-1)**k;yy=h+.010*np.sin(x*5+k*2)+.008*np.sin(z*6+k);wx=sg*.024*np.sin(np.pi*(x+s.hx)/(2*s.hx)*(s.nx-1)+np.pi/2);wz=sg*.024*np.sin(np.pi*(z+s.hz)/(2*s.hz)*(s.nz-1)+np.pi/2)
            D+=[np.maximum(np.hypot(y-yy,abs(z)-s.hz-wx*np.sign(z))-.0185,abs(x)-s.hx-.05),np.maximum(np.hypot(y-yy,abs(x)-s.hx-wz*np.sign(x))-.0185,abs(z)-s.hz-.04)]
        return low(*D)
WITHY=Mat(lambda p:mix(rgb(0x6A4628),rgb(0xD0A066),sm(.30,.66,fbm(p[0]*7,p[1]*46,p[2]*7,3))[:,None]),shine=.15,edge=.6)
def cabbage():
    """кочан: шар в жилках и три круга отогнутых листьев"""
    def f(p):
        x,y,z=p;L=[]
        for k,(n,R0,tl,yb) in enumerate(((5,.088,.62,.050),(5,.066,.30,.060))):
            t=6.2832/n;a=(np.arctan2(z,x)+k*.6+t/2)%t-t/2;r=np.hypot(x,z);u,v=r*np.cos(a),r*np.sin(a);cx=R0+.030*(k==0);h=yb+.95*np.maximum(u-.04,0)*(1.0 if k==0 else 1.9)+.012*np.sin(v*95)*sm(.03,.11,u);dd=np.maximum((abs(y-h)-.0075)*.6,(np.sqrt(((u-cx)/(.082-.012*k))**2+(v/.075)**2)-1)*.045);rib=np.maximum(np.hypot(v,y-h-.006)-.007,u-.15);L.append((dd,rib))
        hd=egg(p,(0,.128,0),(.088,.080,.088))-.005*abs(np.sin(np.arctan2(z,x)*5+y*20))*sm(.20,.12,y);return [(low(L[0][0]),'o'),(low(L[1][0]),'m'),(hd,'h'),(low(L[0][1],L[1][1])*.7,'r')]
    return job(f,dict(o=paintmat(0x5E9A44,0x2F6A30,14),m=paintmat(0x8CC25A,0x4C8A3A,14),h=Mat(lambda p:mix(rgb(0xBCDC7A),rgb(0xF0F8C0),sm(.42,.62,fbm(p[0]*16,p[1]*16,p[2]*16,3))[:,None]),shine=.4,edge=.6),r=Mat(0xE4F2BC,shine=.2)),(-.21,.0,-.21),(.21,.24,.21),580,.0085)
def pumpkin():
    """тыква: девять долей, хвостик крючком"""
    def f(p):
        x,y,z=p;a=np.arctan2(z,x);r=np.hypot(x,z);k=1-.085*(1-abs(np.sin(a*4.5)))**1.6;d=(np.sqrt((r/(.150*k))**2+((y-.105+.030*np.exp(-(r/.05)**2)*(y>.1))/.108)**2)-1)*.09;st=horn(p,[(0,.18,0),(.008,.235,.004),(.040,.262,.010)],[.026,.015,.013],6)-.003*np.cos(a*5);lf=np.maximum((np.sqrt(((x+.05)/.085)**2+((z-.05)/.070)**2)-1)*.05*(1+.2*np.sin(a*5)),abs(y-.208-.25*(x+.05)-.02*np.sin(z*40))-.006)*.7;return [(d,'p'),(st,'s'),(lf,'l')]
    return job(f,dict(p=Mat(lambda p:(lambda a:mix(rgb(0xC2480E),rgb(0xFF9A34),(abs(np.sin(a*4.5))**.7)[:,None]))(np.arctan2(p[2],p[0]))*(.9+.2*fbm(p[0]*9,p[1]*9,p[2]*9,2))[:,None],shine=.55,edge=.4),s=paintmat(0xA8A04A,0x5E6A2A,18),l=paintmat(0x6EAA44,0x376E2C,16)),(-.18,-.02,-.17),(.18,.28,.17),480,.0085)
def garden0():
    """грядка за плетнём: капуста, тыквы на плетях, морковная ботва и пугало в соломенной шляпе"""
    J=[];W=Wattle(1.12,.62,9,5);rows=(-.36,0,.36)
    def soil(p): x,y,z=p;h=low(*[abs(z-r)/.17 for r in rows]);t=.012+.095*np.maximum(1-h*h,0)+.050*(fbm(x*11,z*11,x*0+3,3)-.5);return [(np.maximum(np.maximum((y-t)*.72,-.09-y),np.maximum(abs(x)-1.05,abs(z)-.57)),'s')]
    J.append(job(soil,dict(s=Mat(lambda p:mix(mix(rgb(0x3A261C),rgb(0x6E4A34),sm(-.02,.10,p[1])[:,None]),rgb(0x96694A),(.7*sm(.54,.74,fbm(p[0]*14,p[1]*14,p[2]*14,3)))[:,None]),shine=.05,edge=.5)),(-1.08,-.10,-.60),(1.08,.15,.60),900,.0200))
    for lo,hi,t in(((-1.22,-.05,-.72),(0.005,.46,.0),860),((-.005,-.05,-.72),(1.22,.46,.0),860),((-1.22,-.05,0),(.005,.46,.72),860),((-.005,-.05,0),(1.22,.46,.72),860)): J.append(job(lambda p:[(W.sticks(p),'k'),(W.rods(p),'r')],dict(k=paintmat(0x8A6038,0x4E3220,14),r=WITHY),lo,hi,t,.0105))
    c0=len(J);J.append(cabbage());J.append(pumpkin())
    # ботва моркови
    CR=[(x,z) for x,z in((-.90,.02),(-.72,-.03),(-.54,.02),(.52,.03),(.70,-.02),(.88,.02))]
    def tops(p): return [(low(*[local(p,(cx,.18,cz),.14,lambda q,cx=cx,cz=cz,i=i:low(*[horn(q,[(cx,.085,cz),(cx+np.cos(a)*.045,.19,cz+np.sin(a)*.045),(cx+np.cos(a)*.105,.225-.02*(k%2),cz+np.sin(a)*.105)],[.0085,.0150,.0035],5) for k,a in enumerate(np.arange(5)*1.2566+i)])) for i,(cx,cz) in enumerate(CR)]),'g'),(low(*[egg(p,(cx,.094,cz),(.030,.026,.030)) for cx,cz in CR]),'c')]
    J.append(job(tops,dict(g=paintmat(0x8CC84C,0x3E8030,20),c=paintmat(0xFF9A3A,0xE0601A,12)),(-1.05,.05,-.17),(1.03,.27,.17),900,.0088))
    vn=lambda p:[(low(*[horn(p,P,[.010]*len(P),14) for P in([(-.78,.10,.30),(-.55,.115,.42),(-.34,.10,.30),(-.10,.115,.40),(.15,.10,.33),(.42,.11,.42),(.62,.10,.32),(.92,.09,.44)],)]),'v'),(low(*[local(p,(x,y,z),.12,lambda q,x=x,y=y,z=z,a=a:np.maximum((np.hypot((q[0]-x)*np.cos(a)+(q[2]-z)*np.sin(a),1.25*(-(q[0]-x)*np.sin(a)+(q[2]-z)*np.cos(a)))-.066*(1+.20*np.cos(3*np.arctan2(q[2]-z,q[0]-x)+a)))*.7,abs(q[1]-y-.5*np.hypot(q[0]-x,q[2]-z))-.006)*.7) for x,y,z,a in((-.55,.150,.46,.4),(-.10,.150,.44,1.6),(.17,.145,.27,2.6),(.62,.150,.27,.9),(.40,.150,.48,3.),(-.36,.145,.25,2.))]),'l')];J.append(job(vn,dict(v=paintmat(0x7E9A3E,0x4A6A28,16),l=paintmat(0x74B046,0x376E2C,16)),(-.92,.04,.14),(1.0,.23,.56),900,.0088))
    # пугало
    K=(0.02,0.)
    def scare(p):
        x,y,z=p[0]-F(K[0]),p[1],p[2]-F(K[1]);q=(x,y,z);po=low(Q.rod(q,(0,-.02,0),(0,1.02,0),.026,.022),Q.rod(q,(-.40,.70,.02),(.38,.80,-.01),.020,.018));r=np.hypot(x,z);a=np.arctan2(z,x)
        ax=(x,y-(.75+.125*x),z);sl=np.maximum(np.hypot(ax[1]*1.0+.010+.05*np.maximum(abs(x)-.1,0),ax[2])-(.050+.055*np.clip((abs(x)-.05)/.28,0,1))+.008*np.sin(x*48),abs(x+.01)-.315);bd=np.maximum(np.hypot(x/1.12,z)-(.105+.13*np.clip((.80-y)/.38,0,1))+.010*np.sin(a*6)*sm(.75,.5,y),np.maximum(y-.83,.43+.030*abs(((a*8/6.2832)%1)*2-1)-y));sh=Q.blend(sl,bd,.03);sh=np.maximum(sh,-np.maximum(bd+.02,y-.50))
        be=np.maximum(np.hypot(x/1.12,z)-(.105+.13*np.clip((.80-y)/.38,0,1))-.010,abs(y-.565)-.016);pt=low(np.maximum(bd-.006,np.maximum(abs(x-.06)-.045,abs(y-.68)-.040)),np.maximum(sl-.006,np.maximum(abs(x+.22)-.030,abs(y-.70)-.030)))
        hd=egg(q,(0,.945,.0),(.110,.115,.108));nk=(np.hypot(np.hypot(x,z)-.056,(y-.845)/1.2)-.014);st=low(*[horn(q,[(sg*.30,.74+.125*sg*.30,0),(sg*(.40+.02*k),.735+sg*.045+.025*np.sin(k*2),.03*np.cos(k*1.7)),(sg*(.455+.015*(k%2)),.70+sg*.05+.045*np.sin(k*2.),.065*np.cos(k*1.7))],[.013,.010,.003],4) for sg in(-1,1) for k in range(5)],*[horn(q,[(np.cos(t)*.13,.46,np.sin(t)*.13),(np.cos(t)*.17,.38,np.sin(t)*.17)],[.014,.004],3) for t in np.arange(7)*.9])
        by=y-1.012-.02*np.sin(a*2);br=np.maximum(abs(by+.10*np.maximum(r-.12,0))-.009,r-.225-.010*np.sin(a*7));cr=np.maximum(r-.112+.25*np.maximum(y-1.03,0),np.maximum(y-1.125,1.0-y));rb=np.maximum(r-.119+.25*np.maximum(y-1.03,0),abs(y-1.040)-.017);ey=low(*[np.maximum(np.hypot(x-e,y-.962)-.017,abs(z-.104)-.014) for e in(-.040,.040)]);mo=np.maximum(np.hypot((y-.915-1.6*x*x),(z-.098+.9*x*x)*1.0)-.0055,abs(x)-.052);ns=horn(q,[(0,.940,.10),(0,.932,.150)],[.018,.004],4)
        return [(po,'po'),(sh*.8,'sh'),(be*.8,'st'),(pt*.8,'pt'),(hd,'hd'),(nk*.8,'rp'),(st,'st'),(low(br,cr)*.8,'ha'),(rb*.8,'rb'),(low(ey,mo),'dk'),(ns,'ns')]
    J.append(job(scare,dict(po=paintmat(0x9A6A3E,0x553822,12),sh=Mat(cloudy(0x4E86B8,0x2A4E7A,7),shine=.05,edge=.5),st=Mat(cloudy(0xF6D478,0xB8862E,16),shine=.2,edge=.5),pt=paintmat(0xE0663A,0xA83E1E,12),hd=SACK(0xEBD29C,0xA88450),rp=ROPEM(),ha=Mat(lambda p:mix(rgb(0x9A6A2A),rgb(0xF2CC6A),(.5+.5*np.sin(np.hypot(p[0]-K[0],p[2])*170+p[1]*120))[:,None]),shine=.2,edge=.6),rb=paintmat(0xD8432E,0x8E241C,8),dk=Mat(0x2A2028,shine=.6),ns=paintmat(0xFF9A3A,0xE0601A,12)),(-.50,.05,-.28),(.52,1.16,.28),2250,.0098))
    m=pour(J);cb,pk=m[c0],m[c0+1];o=[q for i,q in enumerate(m) if i not in(c0,c0+1)];g=np.random.default_rng(8)
    o+=[dup(cb,(x,.045,-.36+dz),g.uniform(0,360),k) for x,dz,k in((-.84,.01,1.05),(-.44,-.01,1.15),(-.04,.01,1.0),(.36,-.01,1.12),(.78,.01,1.06))]+[dup(pk,(x,.055,z),g.uniform(0,360),k) for x,z,k in((-.76,.35,1.20),(-.24,.37,.92),(.28,.36,1.10),(.78,.37,1.28))]
    return put('garden0',o)
# ================================================================ у дороги
def bx(p,c,b,R=None,r=.02):
    """ящик под углом"""
    q=[p[k]-F(c[k]) for k in range(3)];q=q if R is None else [sum(q[k]*F(R[k][j]) for k in range(3)) for j in range(3)];return Q.box(q,(0,0,0),b,r)
STONED=lambda s:rockmat(0x38323E,0x5E5668,0x8A8296,None,s,.2,.2)
def anvil0():
    """наковальня на базальтовых ступенях с лавой в щелях, на ней раскалённый клинок, рядом молот и клещи"""
    J=[]
    def base(p):
        x,y,z=p;w=lambda c,b,sd:Q.box(p,c,b,.035)-.016*fbm(x*6+sd,y*6,z*6,3)+.008;gap=lambda d,v,t:np.maximum(d,-(np.hypot(np.maximum(abs(v)-.004,0),np.maximum(-d-.05,0))-t));a=gap(w((0,.09,0),(.86,.10,.62),1),x-.26-.04*np.sin(z*7),.014);a=gap(a,x+.40-.05*np.sin(z*6+1),.014);b=gap(w((0,.26,0),(.64,.10,.45),5),x+.02+.04*np.sin(z*9),.013);c=w((0,.42,0),(.40,.10,.30),9);return [(low(a,b,c)*.9,'s'),(low(Q.box(p,(0,.09,0),(.80,.075,.56),.02),Q.box(p,(0,.26,0),(.58,.075,.39),.02)),'l')]
    J.append(job(base,dict(s=STONED(3),l=glow(0xFFC050,0xF05A1A,.92)),(-.94,-.06,-.70),(.94,.58,.70),1500,.0165))
    def an(p):
        x,y,z=p;t=np.clip((y-.50)/.42,0,1);wx=.30-.42*t+.62*t*t;wz=.21-.36*t+.38*t*t;w=np.maximum(np.maximum(abs(x)-wx,abs(z)-wz)*.8,abs(y-.71)-.215);bl=Q.box(p,(-.04,.915,0),(.42,.085,.175),.022);hr=horn(p,[(.34,.905,0),(.60,.935,0),(.82,.985,0),(.95,1.035,0)],[.120,.092,.048,.010],10);hl=Q.box(p,(-.52,.955,0),(.13,.045,.165),.018);hl=np.maximum(hl,-(np.maximum(abs(x+.56),abs(z-.06))-.026));d=Q.blend(Q.blend(bl,w,.05),hr,.05);d=low(d,hl);tp=np.maximum(np.maximum(d-.006,.985-y),x-.40);ft=Q.box(p,(0,.525,0),(.34,.045,.24),.02)
        pl=np.maximum(low(np.maximum(abs(x)*.8+abs(y-.72)*1.3-.085,-(abs(x)*.8+abs(y-.72)*1.3-.055)),abs(x)*.8+abs(y-.72)*1.3-.030),abs(abs(z)-wz-.0)-.012)*.7;return [(low(d,ft)*.85,'i'),(tp*.85,'t'),(pl,'g')]
    J.append(job(an,dict(i=Mat(lambda p:mix(rgb(0x3E4256),rgb(0x7E88A2),sm(.30,.70,fbm(p[0]*7,p[1]*7,p[2]*7,3))[:,None]),shine=.55,edge=1.),t=Mat(cloudy(0xD8E2F0,0x98A4BA,8),shine=.9,edge=1.),g=BRASS()),(-.70,.46,-.28),(.99,1.08,.28),1900,.0120))
    R=E_(0,28);bd=lambda p:(lambda q:[(np.maximum(np.maximum(abs(q[2])-.040*np.clip((.36-q[0])/.16,0,1)**.7,abs(q[1])-.012+.10*np.maximum(abs(q[2])-.02,0)),abs(q[0]-.02)-.34)*.8,'h'),(low(np.maximum(np.maximum(abs(q[2])-.020,abs(q[1])-.012),abs(q[0]+.40)-.10),np.maximum(np.maximum(abs(q[2])-.075,abs(q[1])-.016),abs(q[0]+.315)-.018)),'d')])([(p[0]+.02)*F(R[0][0])+(p[2]-.0)*F(R[2][0]),p[1]-F(1.016),(p[0]+.02)*F(R[0][2])+(p[2]-.0)*F(R[2][2])])
    J.append(job(bd,dict(h=Mat(0xFFB040),d=IRON()),(-.52,.99,-.34),(.42,1.05,.34),420,.0095))
    a,b=np.array([-.98,.06,.56]),np.array([-.70,1.36,.30]);dr=(b-a)/np.linalg.norm(b-a);X=np.array([.86,-.12,.49]);X-=dr*(X@dr);X/=np.linalg.norm(X);RH=np.stack([X,dr,np.cross(X,dr)],1)
    def hm(p):
        q=[p[k]-F(b[k]) for k in range(3)];q=[sum(q[k]*F(RH[k][j]) for k in range(3)) for j in range(3)];h=Q.box(q,(0,.02,0),(.235,.105,.110),.03);h=np.maximum(h,-(np.hypot(abs(q[0])-.150,np.maximum(np.maximum(abs(q[1]-.02)-.105,abs(q[2])-.110),-.02)+.02)-.022));bn=low(Q.box(q,(0,.02,0),(.058,.116,.121),.012),*[Q.box(q,(sg*.205,.02,0),(.018,.112,.117),.010) for sg in(-1,1)]);hd=Q.rod(p,tuple(a),tuple(b),.036,.034)-.004*np.sin((p[0]+p[1]+p[2])*20);wr=np.maximum(Q.rod(p,tuple(a),tuple(b),.046,.044)-.005*np.sin(q[1]*150),abs(q[1]+.88)-.20);cp=np.maximum(Q.rod(p,tuple(a),tuple(b),.052,.050),abs(q[1]+1.27)-.05)
        return [(h*.9,'s'),(bn*.9,'g'),(hd,'w'),(wr*.8,'l'),(cp*.9,'g')]
    J.append(job(hm,dict(s=Mat(cloudy(0x8A94AC,0x4A5268,6),shine=.6,edge=1.),g=BRASS(),w=paintmat(0x9A6438,0x52301C,10),l=paintmat(0xB8432E,0x6E2018,16)),(-1.08,-.01,.12),(-.44,1.54,.66),1500,.0125))
    def tg(p): return [(low(*[horn(p,[(.62,.215,sg*.030+.50),(.44,.215,.50-sg*.004),(.36,.215,.50-sg*.040),(.27,.215,.50-sg*.006)],[.016,.018,.016,.010],8) for sg in(-1,1)],*[horn(p,[(.62,.215,.50+sg*.030),(.86,.215,.50+sg*.075)],[.016,.013],5) for sg in(-1,1)],np.maximum(np.hypot(p[0]-.44,p[2]-.50)-.026,abs(p[1]-.222)-.022)),'i')]
    J.append(job(tg,dict(i=IRON()),(.24,.18,.38),(.90,.26,.62),380,.0095));m=pour(J);h=m[2];w=h.em;c=h.cc if h.cc is not None else None
    if c is not None: hot=(c[...,0]>.55)&(c[...,2]<.5);h.em=np.where(hot,.88,h.em if h.em.ndim>1 else h.em[:,None]);h.cc=np.where(hot[...,None],np.clip(c*1.05,0,1),c)
    return put('anvil0',m)
SNOWM=lambda:Mat(lambda p:mix(rgb(0xD6E6F8),rgb(0xFFFFFF),sm(.32,.60,fbm(p[0]*8,p[1]*8,p[2]*8,3))[:,None]),shine=.25,edge=.2)
HIDEM=lambda a,b:Mat(lambda p:mix(rgb(b),rgb(a),sm(.36,.62,fbm(p[0]*22,p[1]*9,p[2]*22,3))[:,None]),shine=.1,edge=.55)
def sledge0():
    """сани северян: гнутые полозья с железом, дощатый верх, ящик, скатка шкур, фонарь и верёвка"""
    J=[]
    def run(p):
        x,y,z=p;X=abs(x);P=[(.44,.055,-1.05),(.44,.045,-.2),(.44,.045,.60),(.44,.16,.98),(.42,.44,1.19),(.385,.60,1.08),(.375,.54,.99)];r=horn((X,y,z),P,[.040,.042,.044,.042,.036,.030,.020],26);ir=np.maximum(horn((X,y+.022,z),P,[.036]*7,26),np.maximum(y-.060,abs(z+.2)-.86));po=low(*[Q.rod((X,y,z),(.44,.05,c),(.40,.36,c),.034,.030) for c in(-.82,-.12,.52)],*[np.maximum(np.maximum(abs(y-.322)-.026,abs(z-c)-.034),X-.45) for c in(-.82,-.12,.52)]);bk=low(Q.rod((X,y,z),(.42,.32,-.98),(.445,.70,-1.06),.034,.030),np.maximum(np.hypot(y-.675,z+1.052)-.030,X-.50),np.maximum(np.hypot(y-.52,z+1.02)-.022,X-.45));ls=low(*[np.maximum(np.maximum(abs(X-.435)-.050,abs(z-c)-.045),abs(y-.300)-.020-.006*np.sin(z*170)) for c in(-.82,-.12,.52)],np.hypot(np.hypot(X-.44,z+1.052)-.036,y-.660)-.013)
        return [(low(r,po,bk),'w'),(ir,'i'),(ls*.8,'r')]
    J.append(job(run,dict(w=Mat(lambda p:mix(rgb(0x4E2E1C),rgb(0x9A623A),sm(.30,.66,fbm(p[0]*14,p[1]*14,p[2]*3,3))[:,None]),shine=.2,edge=.7),i=IRON(),r=ROPEM()),(-.53,-.02,-1.14),(.53,.80,1.28),2300,.0125))
    dk=Boards([((-.36+.18*k,.366,-.16+.02*(k%2)),(.94,.022,.080),E_(0,90)) for k in range(5)],(0x6E4828,0xB07C48,0xD8A468),seed=5);sn=lambda p:egg(p,(.24,.385,.66),(.16,.045,.15));J.append(job(lambda p:[(dk(p),'w'),(sn(p),'n')],dict(w=dk.mat(),n=SNOWM()),(-.48,.32,-1.14),(.48,.46,.84),800,.0110))
    cr=crate((-.05,.388,-.60),.235,6,PINEW,7);R6=E_(0,6);ld=Boards([((-.05+.145*(k-1),.388+.492,-.60),(.245,.018,.066),E_(0,96)) for k in range(3)],(0x7A5230,0xC48E56,0xEBBE82),seed=8);cap=lambda p:np.maximum(bx(p,(-.08,.925,-.62),(.215,.030,.215),R6,.028)-.030*fbm(p[0]*8,p[2]*8,p[1]*0,2),.905-p[1])
    J.append(job(lambda p:[(cr(p),'c'),(ld(p),'l'),(cap(p),'n')],dict(c=cr.mat(),l=ld.mat(),n=SNOWM()),(-.36,.37,-.92),(.26,1.0,-.28),1500,.0100))
    def roll_(p):
        x,y,z=p;D=[]
        for i,(cy,cz,R_,w,sd) in enumerate(((.535,.03,.150,.37,1.),(.520,.33,.135,.35,3.),(.755,.17,.128,.33,5.))):
            r=np.hypot(y-cy,z-cz);th=np.arctan2(y-cy,z-cz);sp=(r/.034-th/6.2832)%1;gr=.014*np.exp(-(np.minimum(sp,1-sp)/.17)**2);D.append(np.maximum(r-R_-.012*fbm(x*9+sd,th*2.4,r*0+sd,3)-.010*np.clip((th+3.14)/6.28,0,1),abs(x+.01*sd-.03)-w+gr+.012*np.sin(th*3+sd)))
        st=low(*[np.maximum(low(*[np.hypot(y-cy,z-cz)-R_-.018 for cy,cz,R_ in((.535,.03,.150),(.520,.33,.135),(.755,.17,.128))]),abs(x-e)-.024) for e in(-.20,.20)]);return [(D[0]*.8,'a'),(D[1]*.8,'b'),(D[2]*.8,'c'),(st*.85,'s')]
    J.append(job(roll_,dict(a=HIDEM(0xE6D2B0,0x8E6E4C),b=HIDEM(0xB6764A,0x5E3420),c=HIDEM(0xF6F2EA,0xA8B4C4),s=paintmat(0xD8402E,0x8A201C,12)),(-.45,.36,-.18),(.47,.94,.52),2000,.0125))
    def lan(p):
        x,y,z=p[0]-F(.42),p[1],p[2]+F(1.05);q=(x,y,z);r=low(np.maximum(np.hypot(x,z)-.052,abs(y-.515)-.012),np.maximum(np.hypot(x,z)-.066+.55*np.maximum(y-.645,0),abs(y-.672)-.030),*[Q.rod(q,(np.cos(a)*.044,.515,np.sin(a)*.044),(np.cos(a)*.044,.65,np.sin(a)*.044),.0075,.0075) for a in(.78,2.36,3.93,5.5)],np.hypot(np.hypot(x,y-.730)-.026,z)-.0075);gl=egg(q,(0,.582,0),(.034,.056,.034));return [(r,'i'),(gl,'g')]
    J.append(job(lan,dict(i=BRASS(),g=glow(0xFFE28A,0xFFB23A,.95)),(.33,.49,-1.14),(.51,.78,-.96),520,.0080))
    rp=lambda p:[(low(horn(p,[(-.38,.58,1.08),(-.33,.24,1.52),(-.10,.040,1.86),(.14,.030,1.94),(.34,.030,1.78),(.24,.032,1.62),(.08,.034,1.72)],[.016]*7,24),horn(p,[(.38,.58,1.08),(.36,.26,1.40),(.36,.030,1.62),(.34,.030,1.78)],[.016]*4,14)),'r')];J.append(job(rp,dict(r=ROPEM()),(-.45,-.01,1.02),(.45,.64,2.0),620,.0110));return put('sledge0',pour(J))
def snowman0():
    """снеговик: три кома в отпечатках, ведро, шарф в полоску, морковка, угольки, прутья-руки и варежка"""
    J=[];sn=SNOWM()
    def bod(p):
        x,y,z=p;n=.018*fbm(x*5,y*5,z*5,3);a=egg(p,(0,.40,0),(.50,.44,.48));b=egg(p,(0,1.02,0),(.36,.33,.34));c=egg(p,(0,1.50,.01),(.25,.24,.24));sk=np.maximum(egg(p,(0,.0,0),(.62,.12,.60)),-.04-y);return [(low(Q.blend(Q.blend(a,sk,.08),b,.05),Q.blend(b,c,.04))-n,'s')]
    J.append(job(bod,dict(s=sn),(-.70,-.05,-.68),(.70,1.78,.68),1500,.0230))
    def face(p):
        x,y,z=p;an=np.radians(-7);X=(x-.02)*np.cos(an)+(y-1.66)*np.sin(an);Y=-(x-.02)*np.sin(an)+(y-1.66)*np.cos(an);r=np.hypot(X,z);R=.232-.20*Y;bk=np.maximum(r-R,np.maximum(-Y,Y-.30));bk=np.maximum(bk,-np.maximum(r-R+.018,.27-Y));ho=low(*[np.maximum(r-R-.007,abs(Y-h)-.013) for h in(.018,.215)],np.hypot(r-R+.006,Y-.30)-.012);hn=np.hypot(np.hypot(X,Y-.20)-.235,z)-.010;hn=np.maximum(hn,.20-Y);pt=np.maximum(np.maximum(r-R-.006,abs(X-.10)-.05),abs(Y-.11)-.045)
        nz=horn(p,[(0,1.500,.215),(.01,1.492,.38),(-.005,1.478,.54)],[.048,.030,.004],8)-.0025*np.sin(z*130);ey=low(*[egg(p,(sg*.088,1.575,.222),(.034,.036,.026)) for sg in(-1,1)],*[egg(p,(np.sin(t)*.135,1.440-.045*np.cos(t*1.6),.243-.03*abs(t)),(.016,.016,.014)) for t in(-.85,-.45,0,.45,.85)],*[egg(p,(0,h,d),(.034,.034,.026)) for h,d in((1.15,.325),(1.01,.342),(.70,.415),(.52,.472))]);br=low(*[horn(p,[(sg*.045,1.630-.010*sg,.222),(sg*.095,1.655,.212),(sg*.140,1.640+.012*sg,.180)],[.011,.014,.006],6) for sg in(-1,1)])
        return [(bk*.9,'b'),(ho*.9,'h'),(hn,'h'),(pt*.9,'p'),(nz,'n'),(ey,'e'),(br,'w')]
    J.append(job(face,dict(b=Mat(cloudy(0x8EA2BC,0x566880,6),shine=.6,edge=1.),h=IRON(),p=BRASS(),n=paintmat(0xFF9A3A,0xE0601A,12,shine=.4),e=Mat(cloudy(0x3A3642,0x16141C,20),shine=.5,edge=.9),w=paintmat(0x7E5434,0x452A1A,12)),(-.30,.44,-.27),(.30,2.02,.56),2300,.0110))
    def scf(p):
        x,y,z=p;a=np.arctan2(x,z);r=np.hypot(x,z/.96);y0=1.285+.022*np.sin(a*2+.5);d=np.sqrt(((r-.255)/.075)**2+((y-y0)/.062)**2)-1;d=d*.055-.0055*np.sin(a*30+(y-y0)*50);t=np.clip((1.27-y)/.42,0,1);xc=.150+.050*t+.02*np.sin(t*5);zc=.27+.13*np.sin(np.minimum(t*1.9,1.57));en=np.maximum(np.maximum(abs(x-xc)-.062-.012*t,abs(z-zc)-.020),np.maximum(y-1.29,.88-y))-.004*np.sin(y*110);xb=.05-.10*t;zb=.265+.11*np.sin(np.minimum(t*2.4,1.57));e2=np.maximum(np.maximum(abs(x-xb)-.055,abs(z-zb)-.018),np.maximum(y-1.27,1.02-y));fr=low(*[horn(p,[(.195+e,.885,.395),(.200+e*1.1,.815,.405)],[.013,.006],3) for e in(-.05,-.025,0,.025,.05)],*[horn(p,[(xb0+e,1.025,.375),(xb0+e*1.1,.965,.385)],[.012,.006],3) for xb0 in(-.05,) for e in(-.04,-.013,.013,.04)])
        sm_=low(d,en*.8,e2*.8);st=np.where(abs(((a*6/6.2832+.25)%1)-.5)<.17,1.,0.);return [(sm_,'s'),(fr,'y'),(np.maximum(sm_-.0045,np.where(y<1.235,abs(((y-.88)%.13)-.065)-.030,(.17-(.5-abs(((a*9/6.2832)%1)-.5))-0.)*.12)),'y')]
    J.append(job(scf,dict(s=paintmat(0xE0402E,0x92201C,10),y=paintmat(0xFFF0D0,0xE0B878,10)),(-.36,.79,-.36),(.38,1.39,.46),1500,.0110))
    def arm(p):
        o=[]
        for sg in(-1,1): e=(sg*.86,1.42,.10);o+=[horn(p,[(sg*.28,1.07,0),(sg*.46,1.17,.03),(sg*.62,1.22,.04),e],[.027,.023,.022,.010],10),horn(p,[(sg*.64,1.24,.05),(sg*.78,1.225,.13),(sg*.86,1.24,.19)],[.015,.012,.004],6),horn(p,[(sg*.70,1.29,.06),(sg*.72,1.42,.035),(sg*.70,1.52,.02)],[.014,.011,.004],6)]
        m=np.array([.835,1.405,.095]);q=[(p[i]-F(m[i]))/F(1.45) for i in range(3)];mt=Q.blend(egg(q,(.02,.04,.0),(.050,.075,.036)),egg(q,(-.040,.02,.02),(.026,.040,.024)),.02);cf=np.maximum(np.hypot(q[0]-.0,q[2])-.044,abs(q[1]+.035)-.022);return [(low(*o),'w'),(mt*1.45,'m'),(cf*1.45,'c')]
    J.append(job(arm,dict(w=paintmat(0x8E603A,0x46291A,14),m=paintmat(0x3E8CC8,0x235A8E,12),c=paintmat(0xFFFFFF,0xC4D4E8,16)),(-.92,1.02,-.06),(.98,1.62,.24),900,.0115));return put('snowman0',pour(J))
def cart0():
    """телега: окованные колёса, борта из досок, мешки, тыквы и свёрток, оглобли"""
    J=[];L=[((0,.52,-.30+.15*k),(.74,.026,.072),None) for k in range(5)]
    for sg in(-1,1): L+=[((0,.625+.118*k,sg*(.43+.018*k)),(.76+.02*k,.052,.020),E_(sg*8)) for k in range(3)]+[((sg*(.75+.02*k),.625+.118*k,0),(.41,.052,.020),E_(0,90)) for k in range(3)]
    bd=Boards(L,OAK,seed=11);P=Boards([((x,.74,sg*.485),(.245,.034,.020),E_(0,0,90)) for x in(-.62,0,.62) for sg in(-1,1)]+[((x,.475,0),(.52,.042,.045),E_(0,90)) for x in(-.45,.45)],(0x3E2618,0x74492C,0x9A6A40),seed=12);sh=lambda p:low(*[horn((p[0],p[1],abs(p[2])),[(.60,.515,.32),(1.0,.44,.28),(1.36,.30,.25)],[.036,.032,.028],8)])
    ir=lambda p:low(*[np.maximum(np.maximum(abs(abs(p[0])-.775)-.030,abs(abs(p[2])-.455)-.055),abs(p[1]-h)-.022) for h in(.63,.85)],np.maximum(np.hypot(p[1]-.31,p[0]-1.33)-.036,abs(abs(p[2])-.25)-.040))
    J.append(job(lambda p:[(bd(p),'b'),(P(p),'p'),(sh(p),'s'),(ir(p),'i')],dict(b=bd.mat(),p=P.mat(),s=paintmat(0x8A5A34,0x4A2C1A,10),i=IRON()),(-.86,.24,-.56),(1.42,1.0,.56),2500,.0140))
    def wh(p):
        x,y,z=p;r=np.hypot(x,y);a=np.arctan2(y,x);k=8;t=6.2832/k;b=(a+t/2)%t-t/2;fe=np.maximum(abs(r-.318)-.034,abs(z)-.036)+.004*np.exp(-((((a*6/6.2832)%1)-.5)/.02)**2);ti=np.maximum(abs(r-.360)-.012,abs(z)-.042);sp=np.maximum(np.hypot(r*np.sin(b),z)-(.020+.010*np.clip((.2-r)/.12,0,1)),np.maximum(r-.30,.05-r));hb=np.maximum(r-.082+.12*abs(z),abs(z)-.085);cp=low(np.maximum(abs(r-.074)-.010,abs(abs(z)-.052)-.013),np.maximum(r-.040,abs(z)-.108));nl=low(*[egg(p,(np.cos(q)*.345,np.sin(q)*.345,sg*.040),(.011,.011,.011)) for q in np.arange(8)*.7854 for sg in(-1,1)]);return [(low(fe,sp)*.9,'w'),(hb,'d'),(low(ti,cp)*.9,'i'),(nl,'n')]
    w0=len(J);J.append(job(wh,dict(w=Mat(lambda p:mix(rgb(0x6E4226),rgb(0xC08650),sm(.30,.66,fbm(np.arctan2(p[1],p[0])*3,np.hypot(p[0],p[1])*8,p[2]*20,3))[:,None]),shine=.2,edge=.7),d=paintmat(0x6E4226,0x3E2415,12),i=IRON(),n=BRASS()),(-.40,-.40,-.12),(.40,.40,.12),1050,.0115))
    S1=lambda p:sack(p,(-.42,.545,.06),1.18,yaw=.4);S2=lambda p:sack(p,(.02,.545,-.10),1.28,yaw=1.7);S3=lambda p:sack(p,(.45,.545,.12),1.10,yaw=2.9)
    J.append(job(lambda p:[(S1(p)[0],'a'),(S2(p)[0],'b'),(S3(p)[0],'c'),(low(S1(p)[1],S2(p)[1],S3(p)[1]),'r'),(np.maximum(S2(p)[0]-.007,np.maximum(abs(p[0]-.10)-.07,abs(p[1]-.80)-.055)),'pt')],dict(a=SACK(),b=SACK(0xD2AE76,0x7E5C34),c=SACK(0xEED6A2,0xA07C48),r=paintmat(0xD8402E,0x8A201C,12),pt=paintmat(0x7E98B8,0x48607E,12)),(-.70,.50,-.40),(.74,1.12,.44),1700,.0125))
    k0=len(J);J.append(pumpkin());m=pour(J);wl,pk=m[w0],m[k0];o=[q for i,q in enumerate(m) if i not in(w0,k0)];o+=[dup(wl,(0,.372,sg*.60),0,1.,E_(0,0,17*sg) if sg>0 else E_(0,180,30)) for sg in(-1,1)]+[dup(pk,(-.18,.68,.27),30,.86),dup(pk,(.27,.70,.27),130,.74),dup(pk,(.56,.66,-.23),200,.90),dup(pk,(-.52,.66,-.27),270,.70)];return put('cart0',o)
# ================================================================ куры и петухи
ed_=lambda h:rgb(h).astype(float)
def sew(L,back=.5):
    """перья одной сеткой; back — ещё и изнанка, темнее во столько раз"""
    v,f,c,nn=[],[],[],[];k0=0
    for a in L: v+=list(a[0]);f+=[[i+k0 for i in q] for q in a[1]];nn+=a[3];c+=a[4];k0+=len(a[0])
    f=np.array(f);c=np.clip(np.array(c,float),0,1);nn=np.array(nn,float);v=np.array(v,float);m=M(v,f,c.mean(1),wrow(RG,len(v),B),None,60,nn,c);o=[m]
    if back: g=M(v.copy(),f[:,::-1].copy(),c.mean(1)*back,wrow(RG,len(v),B),None,60,-nn[:,::-1],c[:,::-1]*back);o.append(g)
    for q in o: q.calm=0.;q.cast=True
    return o
def quill(P,n,W,cols,edge=None):
    """длинное гнутое перо по точкам P: ширина W по длине, стержень темнее"""
    P=np.array([np.array(q,float) for q in P]);t0=np.linspace(0,1,len(P));t=np.linspace(0,1,9);C=np.stack([PchipInterpolator(t0,P[:,i])(t) for i in range(3)],1);D=np.gradient(C,axis=0);D/=np.linalg.norm(D,axis=1)[:,None];n=np.array(n,float);v=[];c=[];N=[];w=np.interp(t,[0,.12,.45,.85,1],[.35,.75,1.,.85,.10])*W;cs=[ed_(x) for x in cols]
    for i in range(9):
        x=np.cross(n,D[i]);x/=np.linalg.norm(x);u=np.cross(D[i],x);u=u if u@n>0 else -u;q=t[i]*(len(cs)-1);j=min(int(q),len(cs)-2);b=cs[j]*(1-q+j)+cs[j+1]*(q-j)
        for sd in(-1,0,1): v.append(C[i]+x*w[i]*sd+u*w[i]*.28*(1-abs(sd)));c.append(b*(.72 if sd==0 else 1.12) if edge is None or sd==0 else ed_(edge)*(.5+.5*t[i])+b*(.5-.5*t[i]));N.append((lambda z:z/np.linalg.norm(z))(u+x*sd*.55))
    f=[]
    for i in range(8):
        for j in(0,1): a=3*i+j;f+=[[a,a+3,a+4],[a,a+4,a+1]]
    q=f[0]
    if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@N[q[0]]<0: f=[a[::-1] for a in f]
    return v,f,None,[[N[a] for a in q] for q in f],[[np.clip(c[a],0,1) for a in q] for q in f]
# порода: спина, кайма, грудь, крыло, маховые, хвост, шея (от корня к кончику), ноги, гребень, стрелка на пере
HENS=[dict(cock=1,back=0xB8481C,edge=0xF08A34,breast=0x1E3436,bedge=0x3E7A6C,wing=0xA83A18,wedge=0xE87A2E,prim=0x1C3A40,tail=(0x142024,0x1E5A54,0x3AA08A),neck=(0xD86A1E,0xFFC24A),leg=0xF0B23A),
 dict(back=0xF6F0E4,edge=0xFFFFFF,breast=0xFFFCF4,bedge=0xFFFFFF,wing=0xEDE4D4,wedge=0xFFFFFF,prim=0xE0D4C0,tail=(0xD8CCB8,0xF6F0E4,0xFFFFFF),neck=(0xF0E8D8,0xFFFFFF),leg=0xF2B03C),
 dict(back=0xA8502A,edge=0xE09A5C,breast=0xC87040,bedge=0xF0B47C,wing=0x9A4624,wedge=0xD88A4E,prim=0x5A2C1C,tail=(0x3A2018,0x6A3420,0xA85A34),neck=(0xC86A34,0xF2B06A),leg=0xE8A236),
 dict(back=0x5E6470,edge=0xF2F4F6,breast=0x7A808C,bedge=0xFFFFFF,wing=0x4E545F,wedge=0xE8ECF0,prim=0x3A404A,tail=(0x30353E,0x5E6470,0xE6EAEE),neck=(0x7C828E,0xFFFFFF),leg=0xE8C04A,head=0xC2C8D2),
 dict(back=0x2E2834,edge=0x7E5AA0,breast=0x383040,bedge=0x6A5A86,wing=0x282230,wedge=0x5C7CB0,prim=0x1C1824,tail=(0x16121C,0x342A48,0x6E5AA8),neck=(0x3A3046,0x9470BC),leg=0x7A7080,head=0x4E3F62),
 dict(back=0xD89A3A,edge=0xFFD98A,breast=0xEDB65A,bedge=0xFFE6AE,wing=0xC88630,wedge=0xF6C872,prim=0x8A5420,tail=(0x6A3E1C,0xB87830,0xF0C068),neck=(0xE8AE4C,0xFFE09A),leg=0xF0B23A),
 dict(cock=1,back=0xE6E2DA,edge=0xFFFFFF,breast=0x2A2C38,bedge=0x5C6480,wing=0xD8D4CC,wedge=0xFFFFFF,prim=0x2E3242,tail=(0x181A24,0x343C58,0x7484B4),neck=(0xE8E0CC,0xFFFFFF),leg=0xD8B04A)]
def torso(p):
    d=Q.blend(egg(p,(0,.205,-.005),(.092,.088,.135)),egg(p,(0,.212,.078),(.078,.086,.072)),.05);d=Q.blend(d,egg(p,(0,.262,-.105),(.052,.052,.068)),.05);d=Q.blend(d,egg(p,(0,.272,.098),(.048,.046,.044)),.04);q=(abs(p[0]),p[1],p[2]);return Q.blend(d,egg(q,(.050,.140,.012),(.034,.050,.042)),.02)
def skin_(c,d,f=torso):
    """где луч из c по d выходит из тела, и нормаль там"""
    c=np.array(c,float);d=np.array(d,float);d/=np.linalg.norm(d);t=np.linspace(0,.24,220);g=lambda q:f(tuple(q.T.astype(F)));v=g(c+d*t[:,None]);i=np.nonzero(v<0)[0];q=c+d*(t[i[-1]] if len(i) else 0);e=.004;n=np.array([(g((q+np.eye(3)[k]*e)[None])-g((q-np.eye(3)[k]*e)[None]))[0] for k in range(3)]);return q,n/np.linalg.norm(n)
def hen_body(b):
    h=HENS[b];ck=h.get('cock',0);g=np.random.default_rng(b+3);J=[job(lambda p:[(torso(p),'b')],dict(b=Mat(lambda p:mix(rgb(h['breast']),rgb(h['back']),sm(.18,.26,p[1])[:,None])*.80,shine=.1,edge=.3)),(-.12,.06,-.20),(.12,.34,.17),420,.0085)]
    for sg in(-1,1): J.append(talon(RG,B,(sg*.046,.014,.020),.052,h['leg'],0x4A3A30,.125,300,.0042))
    if ck: J.append(job(lambda p:[(low(*[horn(p,[(sg*.046,.050,.008),(sg*.048,.050,-.018),(sg*.050,.062,-.034)],[.0065,.005,.001],5) for sg in(-1,1)]),'s')],dict(s=Mat(0xF0E2C0,shine=.6)),(-.07,.03,-.05),(.07,.08,.02),60,.0036))
    L=[];tw=lambda c:ed_(c)*g.uniform(.88,1.12)
    for i,z in enumerate((.125,.100,.074,.048,.020,-.010,-.040,-.074,-.108,-.140)):          # туловище: ряды спереди назад
        fr=np.clip((z+.02)/.13,0,1);n_=13
        for k in range(n_):
            a=np.radians(-78+336*((k+.5*(i%2))/n_));q,n=skin_((0,.215+.035*(z<-.06),z),(np.cos(a),np.sin(a),.55*fr*(1 if z>.1 else .4)-.25*(z<-.12)))
            if n[1]<-.75 or abs(q[0])>.076 and -.08<z<.02 and .18<q[1]<.25: continue
            lo=n[1]<.12 or z>.09;L.append(plume(q,n,np.array([n[0]*.15,-.95*fr-.12-.25*(n[1]<0),-1+.6*fr]),.064-.008*fr,.0215,.12,tw(h['breast'] if lo else h['back']),EVEN,k=(.70,.98,1.10),edge=ed_(h['bedge'] if lo else h['edge']),spot=ed_(h['breast'] if lo else h['back'])*.76,sink=.02))
    body=sew(L,0);W=[]
    for s_ in(-1,1):                                                                      # сложенное крыло: маховые, два ряда кроющих
        P=lambda z,y,o:(np.array([s_*(.099+o-1.4*(z+.02)**2-2.2*(y-.225)**2),y,z]),np.array([s_,.22+2.5*(y-.215),-.6*(z+.02)]))
        for k in range(5): q,n=P(-.010-.012*k,.185+.015*k,.004+.0025*k);W.append(plume(q,n/np.linalg.norm(n),np.array([-.10*s_,.10-.05*k+.10,-1.]),.145-.008*k,.0200,.05,tw(h['prim']),EVEN,k=(.6,.98,1.2),edge=ed_(h['wedge'])*.75,round_=.5))
        for k in range(6): q,n=P(.034-.002*k,.172+.018*k,.012+.001*k);W.append(plume(q,n/np.linalg.norm(n),np.array([0,.02,-1.]),.078,.0195,.10,tw(h['wing']),EVEN,k=(.66,.98,1.12),edge=ed_(h['wedge']),spot=ed_(h['wing'])*.70))
        for k in range(5): q,n=P(.072-.006*abs(k-2),.180+.018*k,.013);W.append(plume(q,n/np.linalg.norm(n),np.array([0,-.12,-1.]),.056,.0190,.12,tw(h['wing'])*1.05,EVEN,k=(.66,.98,1.12),edge=ed_(h['wedge']),spot=ed_(h['wing'])*.72))
    T=[];t3=h['tail']
    if ck:
        for k,(up,bk,dn,sx) in enumerate(((.190,.12,.05,.012),(.165,.17,.09,.026),(.130,.20,.12,.040),(.090,.21,.14,.052),(.055,.19,.13,.060))):
            for s_ in(-1,1): x0=s_*(.008+.007*k);T.append(quill([(x0,.275,-.125),(x0+s_*sx*.4,.300+up*.62,-.150-bk*.18),(x0+s_*sx*.9,.300+up,-.160-bk*.55),(x0+s_*sx*1.2,.290+up*.85,-.170-bk*.95),(x0+s_*sx*1.3,.300+up*.85-dn,-.175-bk*1.18)],(s_,.25,.1),.0180-.001*k,(t3[0],t3[1],t3[2],t3[1])))
        for k in range(4):
            for s_ in(-1,1): T.append(quill([(s_*(.020+.008*k),.285-.012*k,-.110),(s_*(.045+.010*k),.275-.02*k,-.165),(s_*(.060+.012*k),.225-.02*k,-.200)],(s_,.5,-.2),.0120,(h['back'],h['edge'],h['neck'][1])))
    else:
        for k in range(6):
            for s_ in(-1,1): e=np.radians(74-13*k);x0=s_*(.004+.006*k);T.append(quill([(x0,.280-.004*k,-.115),(x0+s_*.012,.280-.004*k+np.sin(e)*.070,-.120-np.cos(e)*.070),(x0+s_*(.016+.004*k),.278-.004*k+np.sin(e)*.136,-.120-np.cos(e)*.136)],(s_,.25,.35),.0215,(t3[0],t3[1],t3[2]),edge=h['edge']))
    return put(f'hen{b}_body',pour(J)+body+sew(W,.5)+sew(T,.6))
def hen_head(b):
    h=HENS[b];ck=h.get('cock',0);g=np.random.default_rng(b+30);K=1.5 if ck else 1.;COMB=Mat(cloudy(0xF03A2C,0xB41A1C,26),shine=.5,edge=.6);nk=lambda p:Q.blend(horn(p,[(0,-.035,-.020),(0,.050,.006),(0,.115,.026)],[.054,.040,.033],8),egg(p,(0,.140,.040),(.036,.038,.045)),.02)
    def f(p):
        x,y,z=p;X=abs(x);cb=low(*[horn(p,[(0,.158+.004*k,.074-.024*k),(0,.176+.012*K+.004*(k==1),.082-.026*k*1.05-.004),(0,.176+(.026+.012*(k in(1,2)))*K,.078-.028*k*1.12-.010)],[.0125,.0115,.0040],6) for k in range(5 if ck else 4)],egg(p,(0,.166,.040),(.010,.018,.046)));cb=np.maximum(cb,X-.0085);fc=egg((X,y,z),(.026,.138,.060),(.0150,.020,.020))
        wt=low(egg((X,y,z),(.013,.103-.010*(K-1),.078),(.0085,.019*K,.013)),egg((X,y,z),(.031,.118,.040),(.007,.013*K,.009)));bk=low(horn(p,[(0,.140,.076),(0,.138,.098),(0,.124,.117)],[.0175,.0125,.0020],8),horn(p,[(0,.127,.078),(0,.123,.100)],[.0110,.0035],5))
        ir=egg((X,y,z),(.0335,.149,.056),(.0095,.0110,.0110));pu=egg((X,y,z),(.0405,.149,.0585),(.0045,.0066,.0066));gl_=egg((X,y,z),(.0445,.1525,.0605),(.0020,.0022,.0022));return [(nk(p),'n'),(cb,'c'),(fc,'c'),(wt,'c'),(bk,'b'),(ir,'i'),(pu,'p'),(gl_,'g')]
    J=[job(f,dict(n=Mat(lambda p:mix(rgb(h['neck'][0]),rgb(h.get('head',h['neck'][1])),sm(.05,.16,p[1])[:,None]),shine=.15,edge=.4),c=COMB,b=paintmat(0xFFC04A,0xC87A1E,20,shine=.6),i=Mat(0xFFA62E,shine=.8),p=Mat(0x15121A,shine=1.),g=Mat(0xFFFFFF,shine=1.)),(-.07,-.10,-.09),(.07,.245,.13),1300,.0056)]
    L=[];n0,n1=h['neck']
    for i,(y,l) in enumerate(((.012,1.),(.036,1.),(.062,.92),(.088,.80),(.110,.62))):
        n_=11
        for k in range(n_):
            a=6.2832*(k+.5*(i%2))/n_;q,n=skin_((0,y,-.012+.30*y),(np.sin(a),0,np.cos(a)),nk);L.append(plume(q,n,np.array([n[0]*.25,-1.,n[2]*.25-.10]),(.066 if ck else .050)*l,.0150 if ck else .0160,.16,ed_(n0)*g.uniform(.9,1.1),EVEN,k=(.70,1.,1.10),edge=ed_(n1),spot=ed_(n0)*.76 if not ck else ed_(0x5A2A10 if b==0 else 0x8A867E)))
    return put(f'hen{b}_head',pour(J)+sew(L,.5))
def hens():
    import colossi
    o=[]
    for b in range(len(HENS)): o.append(hen_body(b));o.append(hen_head(b))
    return o
ALL=['block0','block1','barrels0','barrels1','jars0','pots','garden0','anvil0','sledge0','snowman0','cart0','hens']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or ALL: print(str(globals()[n]())[:80],flush=True)
