"""Огнекрыл, отлитый по формулам: морда в щитках, рога с кольцами, пластины брюха с жаром в щелях, лезвия гребня, пальцы с когтями, перепонка с жилами.
Скелет и движения в dragon.py, мягкое тело, шея и хвост под чешуёй остались в lords.py: они гнутся вместе с костями."""
import numpy as np
from kiln import *
from colossi import shoot,pour,low,N_,lavamat,hair,E
from tyrants import Spines,ringon,mirror,tube_at,GOLD,DGOLD,BONE_,frame3,loc,g_
from sculpt import V,M,wrow
from fur import hue,unit
import scalework as SW
F=np.float32
KH=1.26;PV=np.array([0,2.34,1.20])          # голова крупнее на столько, точка опоры у загривка (версия 399)
TAN=lambda t:TAN_(t)
NOTE={}          # что записать для росписи (scalework.py)
R0,R1,R2,R3,R4=0x2A0C14,0x6A1616,0xAE2A1C,0xE05A28,0xFFB45A;HOT=0xFF9A2E
def ramp(L): L=np.array([rgb(x) for x in L]);return lambda t:(lambda k,i:L[i]*(1-(k-i))[:,None]+L[i+1]*(k-i)[:,None])(*(lambda k:(k,k.astype(int)))(np.clip(t,0,.999)*(len(L)-1)))
RED=ramp((0x22080E,0x520E14,0x94191A,0xC4301E,0xF08A50));DUSK=ramp((0x12080E,0x2E1018,0x5A1C1E,0x9A3A24));AMBER=ramp((0x4A1C10,0xA04E1E,0xE8943A,0xFFD27A,0xFFF0C0));HORN=ramp((0x1A0F10,0x33201A,0x5E4230,0xA47E4E,0xD2B47E,0xEBD8AC));TAN_=ramp((0x3A160E,0x74462A,0xA87844,0xCBA56C,0xE8CFA0));RING=Mat(cloudy(0xE8A83A,0xB4761E,7),metal=True,rise=hammered(.35),rough=.2)
def scl(u,v,k):
    """чешуя внахлёст: от 0 у корня, выглядывающего из-под соседней, до 1 на кромке"""
    u,v=u*k,v*k;h=np.zeros_like(u)
    for j in(0,1,2): r=np.floor(v)+j;s=.5*(r%2);c=np.floor(u+s)+.5-s;d=np.sqrt(((u-c)/.80)**2+((v-r)/1.60)**2);h=np.where(d<1,d,h)
    return np.clip((h-.50)/.50,0,1)
def lit(f,shine=.4,edge=.7): return Mat(f,shine=shine,edge=edge)
def scute(p,n,d,L,W,lift,c,t,k=(.42,.95,1.30),sink=.03,round_=.42):
    """чешуя щитком: шесть граней вокруг ребра, корень в тени, кромка светлая"""
    d=unit(d-n*(d@n));x=np.cross(n,d);e=unit(d+n*lift);u=unit(n-e*(n@e)+d*.15);A=p-n*L*sink-d*L*.18
    v=[A,A+e*L*.30+x*W*.92,A+e*L*.74+x*W*.80-u*L*.02,A+e*L*1.04,A+e*L*.74-x*W*.80-u*L*.02,A+e*L*.30-x*W*.92,A+e*L*.60+u*L*.17]
    C=[hue(c,z,t) for z in(k[0],k[0]*1.25,k[1],k[2],k[1]*.86,k[0]*1.15,k[2]*.96)];N=[n,unit(u+x*round_*1.8),unit(u+x*round_*1.5+d*.25),unit(u+d*.55),unit(u-x*round_*1.5+d*.25),unit(u-x*round_*1.8),u];f=[[i,(i+1)%6,6] for i in range(6)]
    if np.cross(v[1]-v[0],v[6]-v[0])@n<0: f=[a[::-1] for a in f]
    return v,f,[c]*6,[[N[a] for a in q] for q in f],[[C[a] for a in q] for q in f]
class Fins:
    """лезвия гребня: L = [(точка, куда, длина, полуширина, завал назад)]: широкие вдоль хребта, с жилами, у острия раскалены"""
    def __init__(s,L,lateral=None,thick=.30):
        s.L=[]
        for q,d,l,w,b in L:
            q,d=np.array(q,float),N_(d);x=np.array([1.,0,0]) if abs(d[0])<.6 else np.array([0,0,1.]);x=N_(x-d*(x@d));y=np.cross(d,x);y=y if y[2]<0 else -y;s.L.append((q,d,x,y,l,w,b))
        s.t=thick
    def uv(s,p,i): q,d,x,y,l,w,b=s.L[i];r=[p[k]-F(q[k]) for k in range(3)];D=lambda a:sum(r[k]*F(a[k]) for k in range(3));u=D(d)/l;return u,D(y)-l*b*np.clip(u,0,1.2)**2,D(x),l,w
    def one(s,p,i):
        u,v,x,l,w=s.uv(p,i);k=np.clip(u,0,1);W=w*np.where(u<.25,.86+.56*k,1.0*np.maximum(1-np.maximum((k-.25)/.75,0)**1.5,0));D=np.abs(v+w*.10*np.sin(k*6))-W;h=np.minimum(np.maximum(-D,0)*.62,w*s.t)+.0035*np.cos(v/w*11)*sm(.02,.20,k)*(1-sm(.7,.95,k))
        return np.maximum(np.maximum((np.abs(x)-h)*.72,D*.72),np.maximum(-u*l-w*.6,(u-1)*l))
    def __call__(s,p): return low(*[s.one(p,i) for i in range(len(s.L))])
    def mat(s,hot=1.):
        def t_(p):
            b=np.full(len(p[0]),1e9);t=np.zeros(len(b));e=np.zeros(len(b))
            for i in range(len(s.L)): u,v,x,l,w=s.uv(p,i);d=np.maximum(np.abs(v)-w,0)+np.maximum(u-1,0)*l+np.maximum(-u-.3,0)*l+np.abs(x)*.5;j=d<b;b[j]=d[j];t[j]=np.clip(u,0,1)[j];e[j]=np.clip(v/w,-1,1)[j]
            return t,e
        C=ramp((0x1C0A10,0x4A1218,0x9A2418,0xE8641E,0xFFC25A))
        def col(p): t,e=t_(p);return C(.06+.80*t**1.15+.20*sm(.2,.9,e)*t+.10*np.cos(e*11)*sm(.1,.3,t)*(1-t))
        m=Mat(col,shine=.4,edge=.7)
        if hot: m.glow=lambda p:(sm(.45,1.,t_(p)[0])*hot)[:,None]*np.array([.60,.22,.03],F);m.warm=True
        return m
def box_(L,pad): a=np.array([q[0] for q in L]);b=np.array([q[0]+q[1]*q[4]+q[3]*q[4]*q[6] for q in L]);return np.minimum(a,b).min(0)-pad,np.maximum(a,b).max(0)+pad
# ================================================================ голова
def head(H,h):
    h=np.array(h,float);HP=([(.095,.120,-.05),(.182,.240,-.19),(.275,.325,-.37),(.330,.415,-.56),(.325,.545,-.75),(.250,.740,-.92)],[.098,.100,.088,.068,.040,.003]);TT=[(.150,.056,.0145),(.215,.105,.0195),(.285,.060,.0150),(.350,.070,.0160),(.415,.054,.0140),(.478,.098,.0185),(.535,.050,.0130)]
    lipP=[(0,-.076,.594),(.050,-.075,.576),(.084,-.071,.500),(.110,-.066,.36),(.148,-.074,.20),(.178,-.055,.06),(.186,-.010,-.05)];xz=lambda z:np.interp(z,[.0,.20,.36,.50,.592],[.176,.138,.112,.092,.052])
    Lc=lambda p:(np.abs(p[0]),p[1]-F(h[1]),p[2]-F(h[2]))
    def skull(q):
        X,Y,Z=q;a=egg(q,(0,0,0),(.188,.168,.215));sn=rod((X/1.08,(Y+.0)/.84,Z),(0,.0,.10),(0,-.050,.520),.146,.086)*.84;d=blend(a,sn,.07);d=blend(d,egg(q,(.132,-.055,.03),(.080,.100,.140)),.04);d=blend(d,egg(q,(.048,.012,.560),(.044,.038,.058)),.025);d=blend(d,rod(q,(0,.105,.15),(0,.052,.50),.040,.024),.03);return d
    def rel(q):
        """щитки: по переносице крупные, по бокам чешуя"""
        X,Y,Z=q;u=np.arctan2(X,Y+.06);hh=sm(.50,1.,SW.tiles(u*.155,Z+.10*Y,SW.FINE)[0]);side=hh*sm(.30,.50,u)*(1-sm(.50,.56,Z));k=(Z-.06)*13;f=k-np.floor(k);top=(1-f)*(1-sm(.24,.36,u))*sm(.03,.08,Z)*(1-sm(.53,.57,Z));return side,top
    def f(p):
        q=Lc(p);X,Y,Z=q;d=skull(q);sd,tp=rel(q);d=d-.0095*sd-.0135*tp+.007;d=np.maximum(d,-(Y+.094-.035*sm(.16,.02,Z)*1.0)*sm(.02,.12,Z)-9*(Z<.02)) if False else np.maximum(d,np.where(Z>.06,-(Y+.096),-1.))
        d=np.maximum(d,-egg(q,(.128,.062,.200),(.062,.058,.070)));d=blend(d,egg(q,(.060,.010,.556),(.038,.032,.046)),.020);no=rod(q,(.066,.006,.640),(.078,.018,.560),.013,.019);d=np.maximum(d,-no)
        br=horn(q,[(.024,.086,.365),(.078,.108,.290),(.140,.136,.196),(.196,.158,.080),(.214,.168,-.05)],[.014,.034,.045,.044,.016],12);k=(Z+.05)*16;br=br-.007*(k-np.floor(k));rim=np.maximum(np.sqrt((egg(q,(.066,.031,.590),(.024,.020,.030)))**2+(Z-.592+.25*(X-.06))**2)-.0085,-9)
        lp=horn(q,lipP,[.015,.017,.017,.017,.020,.023,.010],18);k=Z*17;lp=lp-.0055*np.abs(np.sin(k*np.pi/1.))**.6+.003
        HN=[tuple(a) for a in HP[0]];t=np.clip((-.05-Z)/.88,0,1);hn=horn(q,HN,HP[1],18)-(.013*np.abs(np.sin(t**.85*30))**1.5+.002)*(1-sm(.60,.92,t));go=low(*[ringon(q,HN,HP[1],t_,.012,.0145,1.5) for t_ in(.215,.290)]);go=low(go,low(*[egg(q,c,(.02,.02,.02)) for c in((.265,.300,-.215),)])if False else go)
        ck=low(horn(q,[(.140,.020,-.05),(.270,.045,-.19),(.345,.090,-.30),(.385,.155,-.42)],[.055,.044,.028,.0025],9),*[horn(q,[(.140,-.060,-.02),tuple((np.array((.140,-.060,-.02))+np.array(e))/2+[.02,0,0]),e],[.030,.021,.0025],7) for e in((.278,-.02,-.385),(.338,-.135,-.305),(.328,-.255,-.185),(.255,-.340,-.045))])
        bs=low(*[thorn(q,a,b,r) for a,b,r in(((.205,.180,.030),(.305,.285,-.110),.030),((.176,.178,.118),(.256,.290,-.005),.030),((.134,.158,.212),(.190,.262,.100),.025),((.088,.132,.290),(.122,.216,.196),.020),((.046,.108,.350),(.062,.168,.280),.014),((.0,.150,.10),(.0,.262,-.03),.027),((.0,.122,.22),(.0,.205,.11),.022),((.0,.096,.33),(.0,.155,.25),.016))])
        gum=egg(q,(0,-.092,.36),(.098,.026,.215));thr=egg(q,(0,-.085,.10),(.088,.040,.120));te=low(*[horn(q,[(xz(z),-.080,z),(xz(z)+.006,-.080-l*.5,z+.012),(xz(z)-.003,-.080-l,z+.002)],[r,r*.74,.0018],5) for z,l,r in TT]+[horn(q,[(.022,-.080,.598),(.024,-.108,.606),(.022,-.132,.600)],[.0125,.009,.0018],5)])
        return [(d,'sk'),(low(br,lp),'pl'),(low(hn,ck,bs),'hn'),(go,'go'),(gum,'gu'),(te,'bo'),(thr,'em')]
    def skc(p): q=Lc(p);sd,tp=rel(q);k=np.maximum(sd,tp);n=fbm(p[0]*9,p[1]*9,p[2]*9,2);return mix(RED(.12+.50*k**1.3+.20*(n-.5)),DUSK(.25+.65*k),(sm(.045,.125,q[1]+.14*q[2]-.02)*.85)[:,None])
    def plc(p): q=Lc(p);k=q[2]*17;return mix(DUSK(.30+.60*np.abs(np.sin(k*np.pi))),RED(.08+.34*np.abs(np.sin(k*np.pi))),(sm(.02,-.04,q[1]))[:,None])
    def hnc(p):
        q=Lc(p);X,Y,Z=q;t=np.where((Z<-.03)&(Y>.0)&(Y>.02-.36*Z-.02),np.clip((-.02-Z)/.86,0,1)**.8,np.clip((np.hypot(X-.14,Z+.02)+np.abs(Y+.04)*.4)/.34,0,1)*.85);t=np.where(Z>-.03,np.clip((Y-.12)/.10,0,1)*.6,t);t=np.where(horn(q,[tuple(a) for a in HP[0]],[w+.012 for w in HP[1]],10)<0,np.clip((-.04-Z)/.86,0,1)**.8,t);return HORN(.04+.92*t)*(.84+.32*fbm(p[0]*34,p[1]*34,p[2]*12,2)-np.where(Z<-.05,.42*np.abs(np.sin(np.clip((-.05-Z)/.88,0,1)**.85*30))**2*(1-sm(.6,.9,t)),0))[:,None]
    em=lavamat();em.lit=.95;gum_=Mat(lambda p:ramp((0xFFB03A,0xF0661A,0xA0240E,0x4A0E0C))((Lc(p)[2]-.10)/.44));gum_.lit=.5
    o=[shoot(H,'Head',f,dict(sk=lit(skc),pl=lit(plc),gu=gum_,em=em,hn=lit(hnc,.5,.6),go=RING,bo=BONE_),h+[-.47,-.40,-1.0],h+[.47,.82,.68],6000,.0125,only=('sk','pl','gu','em'),colour=.05,ao=.8)]
    o.append(shoot(H,'Head',f,dict(sk=lit(skc),pl=lit(plc),gu=gum_,em=em,hn=lit(hnc,.5,.6),go=RING,bo=BONE_),h+[-.47,-.40,-1.0],h+[.47,.82,.68],4600,.0125,only=('hn','go','bo'),colour=.05,ao=.8))
    j=h+[0,-.125,.02];TJ=[(.170,.050,.0135),(.245,.044,.0130),(.320,.075,.0165),(.390,.046,.0130),(.455,.060,.0145)];xj=lambda z:np.interp(z,[.10,.30,.50],[.108,.078,.054])
    def g(p):
        q=(np.abs(p[0]),p[1]-F(j[1]),p[2]-F(j[2]));X,Y,Z=q;d=rod((X/1.10,Y/.64,Z),(0,-.04,.03),(0,-.085,.500),.108,.066)*.64;d=blend(d,egg(q,(.105,-.02,.02),(.055,.065,.09)),.03);d=np.maximum(d,Y-.012+.08*np.maximum(Z-.1,0));d=np.maximum(d,-egg(q,(0,.03,.27),(.070,.045,.22)));k=Z*15;fr=k-np.floor(k);bot=sm(-.030,-.060,Y);d=d-.008*(1-fr)*bot-.006*sm(.5,1.,SW.tiles(np.arctan2(X,-Y)*.12,Z,15.)[0])*(1-bot)+.004
        lp=horn(q,[(0,-.024,.548),(.036,-.020,.532),(.058,-.013,.47),(.080,-.002,.32),(.108,.006,.16),(.120,.012,.02)],[.014,.014,.014,.014,.016,.008],14)-.004*np.abs(np.sin(Z*17*np.pi))**.6
        sp=low(*[horn(q,[(x,-.055,z),(x+.014,-.095,z-.035),(x+.026,-.118,z-.095)],[.024,.016,.002],6) for i,(x,z) in enumerate(((.050,.36),(.080,.16)))],horn(q,[(0,-.085,.52),(0,-.135,.545),(0,-.175,.520)],[.024,.016,.002],5))
        te=low(*[horn(q,[(xj(z),-.012,z),(xj(z)+.007,-.012+l*.5,z+.008),(xj(z)+.002,-.012+l,z+.004)],[r,r*.74,.0018],5) for z,l,r in TJ]);to=horn((X/1.5,Y,Z),[(0,.0,.04),(0,.012,.18),(0,.022,.30),(0,.036,.40),(0,.030,.492)],[.036,.040,.038,.028,.004],14)+.007*g_(X,.010);fi=egg(q,(0,.020,.09),(.082,.040,.110))
        return [(d,'jw'),(lp,'pl'),(sp,'hn'),(te,'bo'),(to,'to'),(fi,'em')]
    def jc(p): Y=p[1]-j[1];Z=p[2]-j[2];k=Z*15;return mix(RED(.38+.0*Z),TAN(.46+.44*(1-(k-np.floor(k)))),sm(-.004,-.030,Y+.05*np.maximum(.12-Z,0))[:,None])
    def jp(p): return RED(.08+.34*np.abs(np.sin((p[2]-j[2])*17*np.pi)))
    def js(p): return HORN(np.clip((j[1]-.05-p[1])/.14,0,1)*.85+.06)
    o.append(shoot(H,'Jaw',g,dict(jw=lit(jc),pl=lit(jp),hn=lit(js,.5),bo=BONE_,to=Mat(cloudy(0xC8382E,0x8A1C22,12),shine=.12,edge=.3),em=em),j+[-.20,-.33,-.12],j+[.20,.12,.62],3300,.0115,colour=.05,ao=.8));return o
def frill(H,h):
    """перепонка веера за щекой"""
    o=[]
    for s in(1,-1):
        root=h+V(s*.150,-.065,-.02);T=[h+V(s*a,b,c) for a,b,c in((.345,.090,-.30),(.278,-.02,-.385),(.338,-.135,-.305),(.328,-.255,-.185),(.255,-.340,-.045))]
        for a,b in zip(T[:-1],T[1:]): o.append(web(H,lambda u,v,a=a,b=b:root+((a*(1-v)+b*v)-root)*(.12+.80*u*(1-.26*np.sin(np.pi*v))),lambda u,v:{'Head':1.},6,6,ramp((0x3A0C16,0x8E1F18,0xE8641E,0xFFB850)),V(s*.02,0,0)))
    return o
def web(H,P,W,K,J,col,bulge,vein=None,tear=None,th=.006,dark=None):
    """перепонка: P(u,v) — точка (u от кости к краю, v поперёк), W — веса; жилы приподняты и темнее, изнанка своя"""
    G=np.zeros((K+1,J+1,3));w=np.zeros((K+1,J+1,len(H.names)));C=np.zeros((K+1,J+1,3))
    for i in range(K+1):
        for j in range(J+1):
            u,v=i/K,j/J;q=u*(1-(tear[j] if tear is not None else 0));G[i,j]=P(q,v)+np.asarray(bulge)*np.sin(np.pi*v)*np.sin(np.pi*min(1,q*1.05))
            for b,x in W(q,v).items(): w[i,j,H.i(b)]+=max(x,0)
            w[i,j]/=w[i,j].sum();ve=(1. if j%4==0 else .45 if j%2==0 else 0.) if vein is None else vein(i,j);t=.04+.94*q**1.15;c=col(np.array([t*(1-.0*ve)]))[0]
            c=c*(1-.46*ve*(1-.35*q))*(1+.16*np.sin(np.pi*v))*(.93+.14*np.sin(i*2.1+j*1.7));c=c*(.62 if i==K else 1.) ;C[i,j]=np.clip(c,0,1)
    du=np.gradient(G,axis=0);dv=np.gradient(G,axis=1);n=np.cross(du,dv);n/=np.maximum(np.linalg.norm(n,axis=2),1e-9)[...,None];rid=np.array([[(1. if j%4==0 else .4 if j%2==0 else 0) for j in range(J+1)]]*(K+1))[...,None];v=[];f=[];N=[];CC=[]
    a=np.arange((K+1)*(J+1)).reshape(K+1,J+1);Q=np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],-1).reshape(-1,4);A=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);L=(K+1)*(J+1);top=(G+n*(th+.010*rid)).reshape(-1,3);bot=(G-n*(th+.010*rid)).reshape(-1,3);nn=n.reshape(-1,3);c=C.reshape(-1,3)
    # на жиле нормаль смотрит в стороны, поэтому она читается светом
    f=np.vstack([A,A[:,::-1]+L]);cc=np.vstack([c[A],np.clip(c[A[:,::-1]]*.82+[.05,.01,0],0,1)]);N=np.vstack([nn[A],-nn[A[:,::-1]]]);m=M(np.vstack([top,bot]),f,cc.mean(1),np.vstack([w.reshape(L,-1)]*2),np.zeros((len(f),3)),50,N,cc);m.calm=0.;m.cast=True;return m
# ================================================================ брюхо, гребень, лапы
def belly(H,line):
    """широкие пластины внахлёст, как черепица: нижний край острым углом лежит поверх следующей, под ним полоска жара"""
    o=[];NOTE['belly']=[]
    for i,(c,rr,n,w,bn) in enumerate(line):
        n=N_(n);c=np.array(c,float);x=np.array([1.,0,0]);k=min(i+1,len(line)-1);st=np.array(line[k][0])+N_(line[k][2])*line[k][1]-(c+n*rr) if k>i else np.cross(n,x)*-.12;e=st-n*(st@n);se=np.linalg.norm(e);e/=se;sn=st@n;ang=w/rr*1.30;NOTE['belly'].append(np.r_[c,n,e,se,sn,ang,rr])
        def co(p,c=c,n=n,e=e,se=se,sn=sn,ang=ang):
            r=[p[k]-F(c[k]) for k in range(3)];pe=sum(r[k]*F(e[k]) for k in range(3));t=pe/se;pn=sum(r[k]*F(n[k]) for k in range(3))-t*sn;a=np.arctan2(r[0],pn)/ang;ab=np.abs(a);return np.hypot(pn,r[0]),t,a,ab,t+.52*(1-np.minimum(ab,1))**1.15-.16
        def f(p,se=se,rr=rr,ang=ang,co=co):
            R,t,a,ab,tb=co(p);up=np.interp(tb,[-.15,.0,.30,.80,1.0,1.35],[.046,.053,.048,.036,.022,-.012])*(1-.30*a*a)+.012*g_(a,.09)*sm(1.1,.6,tb)
            d=np.maximum(np.maximum(R-rr-up,rr-.05-R),np.maximum((ab-1)*rr*ang,np.maximum(-tb-.10,tb-1.32+.34*sm(.45,.92,ab))*se));return [(d,'pl')]
        def col(p,co=co): R,t,a,ab,tb=co(p);return TAN(.86-.36*sm(.35,.95,tb)+.10*g_(a,.12)-.22*sm(.78,1.,ab))
        em=lavamat();em.lit=.9;Q=[c+n*r_+e*se*t_ for r_ in(rr*.5,rr+.07) for t_ in(-.55,1.45)]+[c+n*r_+st*1.1 for r_ in(rr*.5,rr+.07)];a=np.min(Q,0)-.06;b=np.max(Q,0)+.06;a[0]=-w*1.35-.05;b[0]=w*1.35+.05
        o.append(shoot(H,bn,f,dict(pl=lit(col,.5,.9)),a,b,420,.0115,colour=.05,ao=.5))
    return o
def tuck(b,line,names):
    """тело под пластинами груди утоплено: ни в движении, ни в лёгкой копии оно не вылезает красными клиньями"""
    for (c,rr,n,w,bn),q in zip(line,NOTE['belly']):
        c,n,e,se,sn,ang=q[:3],q[3:6],q[6:9],q[9],q[10],q[11];r=b.v-c;t=(r@e)/se;pn=r@n-t*sn;R=np.hypot(pn,r[:,0]);a=np.abs(np.arctan2(r[:,0],pn))/ang;f=(a<.90)&(t>-.45)&(t<1.1)&(R>rr-.045)&(R<rr+.12)&(pn>0);k=(rr-.045)/np.maximum(R,1e-6);d=r[:,[0]]*np.array([1.,0,0])+pn[:,None]*n;b.v[f]=(b.v-d*(1-k)[:,None])[f]
def crest(H,S,tail):
    """S: (точка, куда, длина, полуширина, кость, завал)"""
    o=[]
    for bn in dict.fromkeys(q[4] for q in S+tail):
        A=Fins([(q,d,l,w,b) for q,d,l,w,n,b in S if n==bn],thick=.30) if any(q[4]==bn for q in S) else None;B_=Fins([(q,d,l,w,b) for q,d,l,w,n,b in tail if n==bn],thick=.42) if any(q[4]==bn for q in tail) else None;L=(A.L if A else [])+(B_.L if B_ else []);a,b=box_(L,.13)
        f=lambda p,A=A,B_=B_:([(A(p),'a')] if A else [])+([(B_(p),'b')] if B_ else []);m={}
        if A: m['a']=A.mat(.55)
        if B_: m['b']=B_.mat(1.)
        o.append(shoot(H,bn,f,m,a,b,170*len(L),.0135,colour=.06,ao=.5))
    return o
def feet(H,p):
    """лапы левые: пальцы в щитках, когти; правые зеркалом"""
    o=[]
    for n,ln,k in(('Paw',.10,1.),('Foot',.14,1.04)):
        w=np.array(p(n+'.L'),float);T=[([w+V(q*.8,-.030,ln-.10),w+V(q*1.10,.012,ln+.02),w+V(q*1.30,-.012,ln+.125),w+V(q*1.36,-.040,ln+.175)],[w+V(q*1.33,-.018,ln+.135),w+V(q*1.42,.010,ln+.215),w+V(q*1.50,-.045,ln+.300),w+V(q*1.52,-.122,ln+.330)]) for q in(-.088,0,.088)]+[([w+V(0,-.02,-.02),w+V(0,-.005,-.10),w+V(0,-.03,-.145)],[w+V(0,-.012,-.11),w+V(0,.0,-.18),w+V(0,-.05,-.235),w+V(0,-.112,-.250)])]
        def f(q,T=T,w=w,ln=ln):
            z=q[2]-w[2];pad=egg(q,tuple(w+V(0,-.045,ln*.55)),(.135,.070,.165));k=z*19;to=low(*[horn(q,A,[.052,.056,.050,.036][:len(A)],9) for A,_ in T]);d=blend(pad,to,.03);d=np.maximum(d-.007*(1-(k-np.floor(k)))*(q[1]>w[1]-.045)+.003,w[1]-.125-q[1]);return [(d,'to'),(low(*[horn(q,[tuple(a) for a in B],[.036,.034,.022,.0025],10) for _,B in T])-0.,'cl')]
        def tc(q,w=w): k=(q[2]-w[2])*19;return DUSK(.18+.75*(1-(k-np.floor(k)))*sm(-.09,.0,q[1]-w[1]))
        def cc(q,w=w,ln=ln): z=q[2]-w[2]-ln;t=np.where(z>0,np.clip((z-.12)/.20,0,1),np.clip((-z-ln-.10)/.14,0,1));return HORN(.08+.86*t)
        o.append((n,shoot(H,n+'.L',f,dict(to=lit(tc),cl=lit(cc,.7,.5)),w+V(-.21,-.15,-.31),w+V(.21,.11,ln+.40),1150,.0125,colour=.05,ao=.7)))
    return o
def fingers(H,p,tips):
    """пальцы крыла: кость с суставами, на конце коготь; на сгибах крюки"""
    W=np.array(p('WingC.L'),float);E_=np.array(p('WingB.L'),float);o=[]
    for i,e in enumerate(tips):
        e=np.array(e,float);d=e-W;m=(W+e)/2+V(.03,.10-.02*i,.02);P=[W,W+d*.25+V(0,.07,0),m,W+d*.78+V(0,.05,0),e+d*.05];L=np.linalg.norm(d);u=N_(d)
        def f(q,P=P,W=W,u=u,L=L):
            t=sum((q[k]-F(W[k]))*F(u[k]) for k in range(3))/L;R=horn(q,P,[.062,.046,.040,.030,.004],18)-.012*g_(t-.52,.035)-.010*g_(t-.80,.030)-.0028*np.sin(t*70)*(t<.8);return [(R,'b')]
        def c(q,W=W,u=u,L=L): t=sum((q[k]-F(W[k]))*F(u[k]) for k in range(3))/L;return mix(RED(.10+.30*sm(.0,.7,t)+.20*(g_(t-.52,.05)+g_(t-.80,.05))+.10*np.sin(t*70)),HORN(.35+.62*sm(.80,1.,t)),sm(.80,.88,t)[:,None])
        P_=np.array(P);o.append((f'Fin{i}',shoot(H,f'Fin{i}.L',f,dict(b=lit(c,.5,.8)),P_.min(0)-.09,P_.max(0)+.09,560,.0135,colour=.06,ao=.4)))
    hk=[[W+V(-.02,.0,.0),W+V(.05,.20,.07),W+V(.10,.36,.12),W+V(.19,.42,.25)],[W+V(0,-.01,.02),W+V(.12,.12,.12),W+V(.24,.17,.22),W+V(.34,.12,.33)]]
    def kf(q): r=[q[k]-F(W[k]) for k in range(3)];return scl(np.arctan2(r[0],r[2])*.09,-r[1],15.)
    def kn(q): return egg(q,tuple(W),(.098,.092,.098))-.012*kf(q)+.005
    kc=lambda q:mix(DUSK(.2+.6*kf(q)),RED(.10+.50*kf(q)),.5)
    def f(q): return [(low(horn(q,hk[0],[.058,.050,.034,.003],10),horn(q,hk[1],[.050,.044,.030,.003],10)),'h'),(kn(q),'k')]
    hc=lambda q:HORN(.04+.95*np.clip((np.sqrt(sum((q[k]-F(W[k]))**2 for k in range(3)))-.06)/.38,0,1));o.append(('WingC',shoot(H,'WingC.L',f,dict(h=lit(hc,.6,.5),k=lit(kc)),W-[.13,.13,.13],W+[.42,.50,.40],760,.0125,colour=.05,ao=.4)))
    e=E_+V(0,.05,-.05);P=[e,e+V(.02,.13,-.06),e+V(.02,.22,-.16),e+V(.02,.25,-.32)];hc2=lambda q:HORN(.04+.95*np.clip((np.sqrt(sum((q[k]-F(e[k]))**2 for k in range(3)))-.04)/.34,0,1));o.append(('WingB',shoot(H,'WingB.L',lambda q:[(horn(q,P,[.056,.048,.032,.003],10),'h')],dict(h=lit(hc2,.6,.5)),e-[.09,.08,.40],e+[.12,.34,.10],300,.0125,colour=.05,ao=.4)));return o
SAIL=ramp((0x3A0A14,0x741018,0xA81C1A,0xC8301C,0xE0562A,0xF89A4C))
def sail(H,p,s,sd,tips,side,B):
    """полотнища между пальцами, рукой и боком: жилы веером, край рваный и раскалённый"""
    W,E_,A=(np.array(p(n+sd),float) for n in('WingC','WingB','WingA'));Fg=[np.array(q,float) for q in tips];hip=A+V(-s*.02,-.10,-.10);o=[];g=np.random.default_rng(5)
    def tear(J,big): t=g.uniform(0,.045,J+1);t[[0,-1]]=0;t[big]=.15;t[big+1]=.05;return t
    one=lambda n,m,t:{n:1-t,m:t}
    def mixw(a,b,u): r={k:x*(1-u) for k,x in a.items()};[r.__setitem__(k,r.get(k,0)+x*u) for k,x in b.items()];return r
    for a,b,big in((0,1,6),(1,2,9)):
        wt=lambda v,a=a,b=b:{'WingC'+sd:.4,f'Fin{a}{sd}':.6*(1-v),f'Fin{b}{sd}':.6*v};wb=lambda v,a=a,b=b:one(f'Fin{a}{sd}',f'Fin{b}{sd}',v);o.append(web(H,lambda u,v,a=a,b=b:W+((Fg[a]*(1-v)+Fg[b]*v)-W)*u*(1-.23*np.sin(np.pi*v)),lambda u,v,wt=wt,wb=wb:mixw(wt(v),wb(v),u),13,16,SAIL,V(0,-.055,-.035),tear=tear(16,big)))
    top=lambda t:(W*(1-t*2)+E_*t*2) if t<.5 else (E_*(2-t*2)+hip*(t*2-1));wt=lambda t:one('WingC'+sd,'WingB'+sd,t*2) if t<.5 else one('WingB'+sd,'WingA'+sd,t*2-1);wb=lambda t:{f'Fin2{sd}':(1-t)**1.5,'WingB'+sd:.9*t*(1-t),'WingA'+sd:t*.4,B:t*t*.9}
    o.append(web(H,lambda u,v:top(v)*(1-u*(1-.24*np.sin(np.pi*v)))+(Fg[2]*(1-v)+side*v)*u*(1-.24*np.sin(np.pi*v)),lambda u,v:mixw(wt(v),wb(v),u),13,20,SAIL,V(0,-.06,-.035),tear=tear(20,11)));return o
def spikes_(H,p):
    """шипы локтей, колен и пяток, левые"""
    e,h,k=(np.array(p(n+'.L'),float) for n in('Fore','Hock','Knee'));o=[]
    for n,L in(('Fore',[(e+V(.02,.05,-.05),(.25,.1,-1),.27,.032,(0,.05,0)),(e+V(.04,-.06,-.05),(.3,-.1,-1),.17,.024,(0,.03,0))]),('Hock',[(h+V(0,.03,-.04),(.1,.35,-1),.27,.032,(0,.05,0))]),('Knee',[(k+V(.07,.06,.08),(.35,.7,.7),.19,.030,(0,.02,-.05)),(k+V(.09,-.04,.06),(.6,.3,.8),.13,.022,(0,.02,-.03))])):
        S_=Spines(L,(0x1E1014,0x5A3426,0xC89A5E,0xFFF3D0));a=np.array([q for q,*_ in L]);o.append((n,shoot(H,n+'.L',lambda q,S_=S_:[(S_(q),'s')],dict(s=S_.mat()),a.min(0)-[.10,.12,.36],a.max(0)+[.20,.26,.24],150*len(L),.0125,colour=.05,ao=.4)))
    return o
def dragon(H,p,h,line,S,tail,tips,side,B):
    """все литые части; p(имя) — место кости"""
    pair=feet(H,p)+fingers(H,p,tips)+spikes_(H,p);hd=head(H,h);be=belly(H,line);solo=hd+be+crest(H,S,tail);R=pour([i for _,i in pair]+solo);n=len(pair);fr=frill(H,np.array(h,float));q=n+len(hd)
    for m in R[n:q]+fr: m.v=PV+(m.v-PV)*KH
    NOTE['part']=[(R[n:q],1),(R[q:q+len(be)],2)];o=R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]+fr
    z=[]
    for sd,s in(('.L',1),('.R',-1)): z+=sail(H,p,s,sd,[V(s*q[0],q[1],q[2]) for q in tips],V(s*side[0],side[1],side[2]),B)
    NOTE['part']+=[(z,3),(fr,4)];o+=z
    return o
