"""Терновые корни и каменная кошка Знойных песков (корни как в роликах).
thorn0 клубок ростом с героя, root3 чаща, root4 одинокий завиток, root1 каменная кошка, ушедшая в песок по грудь.
briar.py [имена]; потом shades.py thorn0, trim.py .9, press.py."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from dunes import *
import wood
from sculpt import sheet,ramp
from canyon import noise
from sting import hose,ball,thorn,bead
mix=tuple_mix;BARK=(0x2A1C1A,0x5E4438,0x8E6E54,0xC8A47A);SPIKE=(0x8A3418,0xD0642A,0xF7B45C,0xFFE9BE)
def whip(rng,ms,pts,rs,n=30,every=2,k=1.,sides=12):
    """терновый корень: витой жгут из трёх тяжей, в бороздах тёмный, по гребням светлый; по хребту загнутые рыжие шипы"""
    pts=np.array(pts,float);from sights import smooth
    n=int(n*.86);p=smooth(pts,n);u=np.linspace(0,1,n);r=np.interp(u,np.linspace(0,1,len(rs)),rs)*(1+.05*np.sin(np.arange(n)*1.3+rng.random()*6));r[-1]=.003 if rs[-1]<.05 else r[-1]
    T,U,W=wood.frames(p);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];q=np.arange(sides)*2*np.pi/sides;ph=rng.random()*6;tw=L[:,None]*2.6/(.4+4*max(rs));A=q[None]+tw*.55
    z=np.tile(np.array([1.,.62,0.]),sides//3)[None];D=np.cos(A)[...,None]*U[:,None]+np.sin(A)[...,None]*W[:,None];knob=np.clip(np.sin(L*7/(1+2*max(rs))+ph),0,1)[:,None]**3
    G=p[:,None]+D*(r[:,None]*(.80+.30*z+.07*knob))[...,None];C=ramp(np.clip(.06+.62*z+.10*knob+.20*D[...,1]+rng.uniform(-.04,.04,(n,sides)),0,1),BARK)*(.90+.16*u)[:,None,None]
    m=sheet(RG,G,C,B)
    if (m.nn[0,0]@(m.v[m.f[0,0]]-p[0]))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    ms.append(m);c=p.mean(0);d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9
    for i in range(2,n-1,every):
        if r[i]<.022: continue
        o=p[i]-c;o=o/(np.linalg.norm(o)+1e-9)+V(0,.55,0)+rng.normal(size=3)*.38;o-=d[i]*(o@d[i]);o/=np.linalg.norm(o)+1e-9
        if p[i][1]+o[1]*r[i]<.04: continue
        l=(.15+1.30*r[i])*rng.uniform(.75,1.25)*k;w=.026+.24*r[i];e=p[i]+o*r[i]*.72;ms.append(hose(RG,[e,e+o*l*.45+d[i]*l*.04,e+o*l+d[i]*l*.42],[w*1.25,w*.62,.0015],SPIKE,B,5,1,lit=.12,up=tuple(d[i])))
def snail(rng,ms,at,az,W,H,r,turns=1.35,lean=.25,n=34,back=.5):
    """побег: выходит из песка, встаёт дугой и сворачивается улиткой"""
    d=V(np.cos(az),0,np.sin(az));x=V(-d[2],0,d[0]);c=V(*at)+d*W+V(0,H-W,0);P=[V(*at)-d*back+V(0,-.25,0),V(*at)-d*back*.35+V(0,H*.30,0)]
    for t in np.linspace(0,1,15): a=np.pi*(1-t*2*turns);q=W*(1-.80*t**.8);P.append(c+d*np.cos(a)*q+V(0,1,0)*np.sin(a)*q+x*lean*t)
    whip(rng,ms,P,[r*1.12,r,r*.88,r*.62,r*.36,r*.12],n,2)
def knot(rng,ms,at,R0,az,tilt,r,turns=1.25,n=30):
    """кольцо, упавшее набок: одним краем в песке, концы уходят под землю"""
    q=R.from_rotvec(np.radians(tilt)*V(np.cos(az),0,np.sin(az)));P=[]
    for t in np.linspace(0,1,14): a=az+t*2*np.pi*turns;P.append(V(*at)+q.apply(V(np.cos(a)*R0*(1-.18*t),0,np.sin(a)*R0*.86*(1-.18*t)))+V(0,.10+.30*t,0))
    P[0][1]=-.18;P[-1][1]=-.15;P[-1]+=(P[-1]-V(*at))*.35;whip(rng,ms,P,[r*.92,r,r,r*.9,r*.6],n,2)
def bramble(i):
    """терновник, как в роликах: 0 клубок ростом с героя, 1 чаща, 2 одинокий завиток"""
    s=S();rng=np.random.default_rng(9190+i);ms=[]
    if i==0:
        knot(rng,ms,(-.12,0,.10),.72,.4,14,.125,1.2,26);knot(rng,ms,(.30,.05,-.16),.46,2.2,52,.105,1.1,22);snail(rng,ms,(-.35,0,-.25),.5,.40,1.55,.115,1.3,.12,28,.35);snail(rng,ms,(.45,0,.35),2.7,.28,.95,.090,1.2,-.10,24,.28)
    elif i==1:
        knot(rng,ms,(-.35,0,.35),1.0,.6,16,.185,1.25,30);knot(rng,ms,(.50,.05,.10),.78,2.4,58,.165,1.15,26);knot(rng,ms,(-.10,.10,-.55),.74,4.4,46,.150,1.1,24)
        snail(rng,ms,(-.55,0,-.45),.35,.62,2.75,.185,1.45,.22,36,.55);snail(rng,ms,(.75,0,-.35),2.4,.46,2.05,.150,1.35,-.18,30,.45);snail(rng,ms,(.15,0,.95),4.0,.34,1.35,.115,1.25,.10,26,.35)
        whip(rng,ms,[(-1.15,-.2,-.2),(-1.25,.7,-.35),(-1.02,1.35,-.30),(-1.12,1.85,-.10)],[.13,.11,.08,.01],14,2)
    else:
        snail(rng,ms,(-.10,0,0),.15,.62,2.75,.20,1.5,.20,40,.18);knot(rng,ms,(.05,-.02,.20),.50,1.1,24,.115,1.15,22)
    s.mesh(ms,.6,dist=.45);return s.save(('thorn0','root3','root4')[i])
CA=dict(low=0xA8744E,mid=0xDDB083,top=0xE9C595,cheek=0xEBC796)
def ear(ms,g,tipless):
    """ухо: выгнутая треугольная раковина, внутри бирюза с тёмным дном; у одного кончик отбит"""
    a,b,t=V(g*.10,2.00,.20),V(g*.57,1.84,.14),V(g*(.40 if tipless else .46),2.44 if tipless else 2.70,.02);G=[];C=[];H=[];K=[]
    for u in np.linspace(0,1,6):
        w=(1-u**1.35)*(1 if not tipless else 1)+(.20*u if tipless else .012*u);m=(a+b)/2*(1-u)+t*u+V(0,0,-.02*np.sin(np.pi*u));x=(b-a)/2;q=np.arange(12)*2*np.pi/12;G.append(m+np.cos(q)[:,None]*x*w+np.sin(q)[:,None]*V(0,.02,.150)*(.25+.75*w)-V(0,0,.03));C.append(np.tile(hexc(CA['mid'])*(.86+.26*u),(12,1))*(1+.10*np.cos(q)[:,None]*g))
    m=sheet(RG,G,np.array(C),B);i=len(m.f)//2
    if (m.nn[i,0]@(m.v[m.f[i,0]]-(a+b+t)/3))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    ms.append(m)
    for u in np.linspace(.06,.86,6):
        w=(1-u**1.35)*.70;m=(a+b)/2*(1-u)+t*u;x=(b-a)/2;q=np.linspace(-1,1,5);H.append(np.array([m+x*w*k+V(0,.02,.150)*(.25+.75*(1-u**1.35))*(1-.45*(1-k*k))-V(0,0,.012) for k in q]));K.append([hexc(DEEP)*(.75+.2*u) if abs(k)<.1 else hexc(TEAL)*(.95+.35*u) if abs(k)<.7 else hexc(TEAL2)*(1.05+.3*u) for k in q])
    m=sheet(RG,H,np.array(K),B,wrap=False)
    if m.nn[0,0][2]<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    ms.append(m)
def slate(ms,q,o,c,bev=.10):
    """клин глазури с мягкой гранью: светлый верхний край, тёмный нижний"""
    q=np.array(q);ce=q.mean(0);r0,r1,r2=q,q+o*.75,ce+(q-ce)*(1-bev*2)+o;v=[r0,r1,r2];G=np.array(v);C=np.array([[hexc(c)*.62]*4,[hexc(c)*1.02,hexc(c)*1.02,hexc(c)*.86,hexc(c)*.86],[hexc(c)*1.24,hexc(c)*1.24,hexc(c)*1.0,hexc(c)*1.0]]);m=sheet(RG,G,C,B,crease=30);n=o/np.linalg.norm(o)
    i=0;
    if (m.nn[i,0]@(m.v[m.f[i,0]]-ce))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    F=np.array([[0,1,2],[0,2,3]]);F=F if np.cross(r2[1]-r2[0],r2[2]-r2[0])@n>0 else F[:,::-1];t=M(r2,F,np.tile(hexc(c)*1.12,(2,1)),wrow(RG,4,B),np.zeros(2),40,np.tile(n,(2,3,1)));t.cc=np.clip(C[2][F],0,1);ms+=[m,t]
def cat():
    """каменная кошка, ушедшая в песок по грудь: гладкий песчаник, полосатый ошейник из глазури, золотая серьга, отбитый кончик уха"""
    s=S();rng=np.random.default_rng(9150);ms=[];C=CA['mid'];tl=R.from_euler('xz',(-7,8),degrees=True);k=1.12
    f=[ell((0,.45,.12),(.56,.86,.46),C,B,k=.14),ell((0,.12,-.80),(.66,.66,1.0),C,B,k=.16),ell((0,.35,-1.35),(.58,.52,.46),C,B,k=.14),cone((0,.95,.02),(0,1.40,.10),.42,.40,C,B,k=.10),ell((0,1.72,.16),(.58,.44,.47),C,B,k=.08),ell((.34,1.58,.26),(.30,.24,.26),C,B,k=.08),ell((-.34,1.58,.26),(.30,.24,.26),C,B,k=.08),ell((0,1.52,.55),(.20,.15,.20),C,B,k=.07)]
    f+=[ell((g*.12,1.47,.64),(.145,.115,.14),C,B,k=.03) for g in(-1,1)]+[ell((g*.30,1.62,.36),(.24,.20,.20),C,B,k=.07) for g in(-1,1)]+[cone((g*.09,1.93,.52),(g*.40,2.00,.36),.055,.045,C,B,k=.05) for g in(-1,1)]
    f+=[ell((0,1.36,.60),(.10,.06,.10),C,B,k=.03)]+[ell((g*.225,1.78,.545),(.125,.080,.09),C,B,k=.025,sub=True) for g in(-1,1)]
    f+=[ell((g*.36,.02,.98),(.21,.20,.40),C,B,k=.06) for g in(-1,1)]+[ell((g*.36+j*.125,.03,1.33),(.075,.12,.11),C,B,k=.03) for g in(-1,1) for j in(-1,0,1)]
    m=sculpt(RG,f,.040,1500,noise=.006,nf=5,smooth=.010,jit=0.);p=m.v[m.f].reshape(-1,3);n=m.nn.reshape(-1,3)
    y=np.clip(p[:,1]/2.2,0,1);w=np.clip(.10+.40*y+.42*(n[:,1]*.5+.5)+.30*(noise(p,(2.2,3.4,2.2),4)-.5),0,1);col=ramp(w,(CA['low'],CA['mid'],CA['top']))
    ck=np.exp(-(((p[:,1]-1.47)/.13)**2+((np.abs(p[:,0])-.10)/.17)**2))*(p[:,2]>.55);col=col*(1-.75*ck[:,None])+hexc(CA['cheek'])*1.06*.75*ck[:,None]      # светлая мордочка
    lay=.5+.5*np.sin((p[:,1]+.10*noise(p,(1.5,.5,1.5),9))*19);col=col*(1-.20*(lay**8)[:,None]);g=(np.clip(1-p[:,1]/.30,0,1)*.55)[:,None];col=col*(1-g)+hexc(DUNE)*g;m.cc=np.clip(col,0,1).reshape(-1,3,3);ms.append(m)
    for g in(-1,1):
        ear(ms,g,g<0)
        e=ball(RG,(g*.225,1.775,.500),(.112,.066,.050),0x49E6D0,B,1.35,.75,10,4);e.em[:]=.6;ms.append(e);ms.append(ball(RG,(g*.222,1.775,.543),(.022,.060,.014),0x10262E,B,1.3,.9,6,3));h=ball(RG,(g*.222+.028,1.800,.552),(.016,.014,.008),0xFFFFFF,B,1.,1.,5,2);h.em[:]=.8;ms.append(h)
        ms.append(hose(RG,[(g*.225+x*.140,1.775+y_*.092,.548-.03*abs(x)) for x,y_ in((-1.05,-.35),(-.55,.80),(.25,1.0),(1,.35),(1.75,.75))],[.012,.026,.028,.022,.004],[DEEP,DEEP2,DEEP],B,6,2))      # подводка глаз
        ms.append(hose(RG,[(g*.225+x*.135,1.775+y_*.085,.550-.03*abs(x)) for x,y_ in((-1.05,-.35),(-.2,-.98),(1.0,.30))],[.010,.016,.010],[DEEP,DEEP2],B,5,2))
        for j in(-1,0,1): ms.append(hose(RG,[(g*.20,1.485+j*.036,.725),(g*.34,1.480+j*.055,.680),(g*.50,1.475+j*.090,.560)],[.013,.010,.002],[CA['low'],CA['low']],B,4,1,up=(0,0,1)))
        for j in(0,1): ms.append(hose(RG,[(g*(.50+.05*j),1.60-.13*j,.41-.05*j),(g*(.605+.02*j),1.62-.13*j,.26-.04*j),(g*(.625-.02*j),1.64-.13*j,.10)],[.008,.030,.004],[DEEP,DEEP2,DEEP],B,6,2))
    ms.append(ball(RG,(0,1.605,.742),(.066,.042,.046),0x8C4A3C,B,1.45,.7,8,3));ms.append(hose(RG,[(0,1.57,.770),(0,1.50,.772)],[.010,.008],[0x7A4A38],B,4,1,up=(0,0,1)))       # нос и рот
    for g in(-1,1): ms.append(hose(RG,[(0,1.50,.772),(g*.06,1.462,.775),(g*.135,1.468,.745)],[.009,.012,.003],[0x7A4A38],B,4,2,up=(0,0,1)))
    er=V(.50,2.10,.10);ms.append(hose(RG,[er+V(np.cos(a)*.03,np.sin(a)*.11-.06,np.cos(a)*.11) for a in np.linspace(0,6.1,10)],[.024]*10,[GLD,0xF8D070,GLD],B,6,1,up=(1,0,0)))
    n_=18                    # ошейник: клинья глазури и золота вокруг шеи, спереди солнце
    for j in range(n_):
        a=j*2*np.pi/n_;d=V(np.sin(a),0,np.cos(a));top=V(0,1.27,.09)+d*V(.46,1,.45);bot=V(0,.93,.10)+d*V(.66,1,.58);t=V(np.cos(a),0,-np.sin(a));w0,w1=.078,.113;slate(ms,[top-t*w0,top+t*w0,bot+t*w1,bot-t*w1],d*.055+V(0,.035,0),mix((TEAL,GLD,DEEP)[j%3],rng.uniform(.94,1.08)))
    rg=lambda y,rx,rz,z0,w:hose(RG,[(np.sin(a)*rx,y,z0+np.cos(a)*rz) for a in np.linspace(0,2*np.pi,17)],[w]*17,[GLD,GLD],B,6,1,up=(0,1,0),flat=True)
    ms+=[rg(1.285,.475,.465,.09,.032),rg(.925,.685,.605,.10,.036)]
    d=V(0,-.25,1);d/=np.linalg.norm(d);c0=V(0,.98,.70);ms.append(bead(RG,c0,c0+d*.09,.17,((0,1.),(.4,1.06),(.75,.98),(1.,.76),(1.02,.70)),[(0,mix(GLD,.7)),(.5,GLD),(.9,0xF8D070),(1.,mix(GLD,.75))],B,14,1.,(0,1,0)));ms.append(ball(RG,c0+d*.080,(.098,.098,.050),0xE4572E,B,1.45,.75,10,4))
    m=ball(RG,(0,2.068,.478),(.088,.124,.050),0xF07A2A,B,1.45,.85,10,4,R.from_euler('x',-52,degrees=True));m.em[:]=.45;ms.append(m)       # самоцвет на лбу в золотой оправе
    qf=R.from_euler('x',-52,degrees=True);ms.append(hose(RG,[V(0,2.068,.478)+qf.apply(V(np.sin(a)*.104,np.cos(a)*.140,.008)) for a in np.linspace(0,2*np.pi,11)],[.018]*11,[GLD,0xF8D070,GLD],B,5,1,up=(0,.6,.8),flat=True))
    rib=lambda P,w:ms.append(hose(RG,P,[w*.25]+[w]*(len(P)-2)+[w*.15],[DEEP,DEEP2,DEEP],B,6,2,sy=.7))
    for j in(-1,1): rib([V(j*.17,2.150,-.05),V(j*.180,2.150,.14),V(j*.165,2.085,.33)],.036)      # полосы на темени
    rib([V(0,2.175,-.12),V(0,2.175,.10),V(0,2.140,.27)],.040)
    for j in range(4):       # полосы на спине
        z=-.55-.27*j;rib([V(np.sin(a)*.680*np.sqrt(max(.05,1-((z+.80)/1.0)**2)),.12+np.cos(a)*.66*np.sqrt(max(0,1-((z+.80)/1.0)**2))+.015,z) for a in np.linspace(-1.0,1.0,7)],.040)
    for m in ms: m.v=tl.apply(m.v*k)+V(0,-.06,.22);m.nn=None if m.nn is None else tl.apply(m.nn.reshape(-1,3)).reshape(m.nn.shape)
    shards(rng,ms,((1.28,.62,.17),(-1.22,.75,.14)));s.mesh(ms,.6,dist=.5);return s.save('root1')
ALL=dict(root1=(cat,),thorn0=(bramble,0),root3=(bramble,1),root4=(bramble,2))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]: print(q.result())
