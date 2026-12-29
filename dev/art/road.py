"""Дорога и то, что стоит вдоль неё. cob2_K — брёвна гати на перевале,
остальное по одному-три предмета на землю: воз, колодец, указатель, вагонетка, сани, навес торговца, катафалк.
Камни мостовой собирает cobs.py, здесь только гать перевала (cob2_K).
road.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from spire import *
from sights import plank,slat,turn
from folk import lantern
from roofs import plane,deck,thatch,tiles,snow,cloth,fringe,bundle,patch,wedge,WARM,COOL
WD=0x7A5232;WD2=0x5C3C26;WD3=0x94693F;ROPE=0xCBB083;HAY=0xD9B24A;HAY2=0xC0963A;IRN=0x4A4C58;SNOW=0xEEF4FA
def flat(s,pts,h,col,inset=.80,rng=None,**k):
    """плоский камень под ногами: объём ему даёт floor.slab. Выше 3,5 см нельзя: круги ударов лежат на высоте 4,5"""
    from floor import slab,ccw
    s.mesh(slab(ccw(pts),h,col,rng or np.random.default_rng(7),**{'bevel':.04,'step':.6,'chip':.2,**k}),.25,dist=.2);return s
def poly(rng,n,rx,rz,j=.16,ph=0): a=(np.arange(n)+(rng.random(n)-.5)*.5)*2*np.pi/n+ph;k=1+(rng.random(n)-.5)*2*j;return np.c_[np.cos(a)*rx*k,np.sin(a)*rz*k]
def brick(rng,hx,hz,cut=.10,j=.04): 
    p=np.array([(-hx+cut,-hz),(hx-cut,-hz),(hx,-hz+cut),(hx,hz-cut),(hx-cut,hz),(-hx+cut,hz),(-hx,hz-cut),(-hx,-hz+cut)]);return p+(rng.random(p.shape)-.5)*2*j
def cob(l,k):
    """гать перевала; камни остальных земель собирает cobs.py"""
    s=S();rng=np.random.default_rng(3000+l*10+k)
    if l==2:      # гать: тёсаное бревно поперёк дороги, концы присыпаны снегом
        n=9;hx=(1.12,1.02,1.18)[k];x=np.linspace(-hx,hx,n);w=.135+.012*np.sin(x*3+k);z=.02*np.sin(x*2.2+k*2);v=[];f=[];c=[];col=hexc((0x8A6242,0x74503A,0x9A7250)[k])
        for i in range(n): v+=[V(x[i],0,z[i]-w[i]),V(x[i],.030,z[i]-w[i]*.62),V(x[i],.035,z[i]+w[i]*.05),V(x[i],.030,z[i]+w[i]*.62),V(x[i],0,z[i]+w[i])]
        for i in range(n-1):
            for q in range(4):
                a=i*5+q;edge=(i<1+(q>1)) if k==0 else (n-2-i<1) if k==2 else False;f+=[[a,a+1,a+6],[a,a+6,a+5]];c+=[(hexc(SNOW)*(.96 if q in(1,2) else .84)) if edge else col*((.60,1.0,1.08,.66)[q]*(1+.05*np.sin(i*2.1+q)))]*2
        f=np.array(f);v=np.array(v);w_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=w_[:,1]<0;f[bad]=f[bad][:,::-1];s.mesh(M(v,f,np.clip(np.array(c),0,1),wrow(RG,len(v),B),np.zeros(len(f)),20),.2,dist=.2)
    return s.save(f'cob{l}_{k}')
def wheel(c,r,ax=V(1,0,0),col=WD2,rim=IRN,w=.05,n=14,spokes=4):
    """колесо: обод с железной шиной, спицы и ступица. ax — ось"""
    ax=ax/np.linalg.norm(ax);u=np.cross(ax,V(0,1,0));u/=np.linalg.norm(u);t=np.cross(u,ax);a=np.arange(n)*2*np.pi/n;R_=lambda k,z:np.array([c+u*np.cos(q)*k+t*np.sin(q)*k+ax*z for q in a])
    o=[loft(RG,[R_(r,-w),R_(r,w),R_(r*.80,w),R_(r*.80,-w),R_(r,-w)],[col,rim,col,col],B,cap=False,crease=30),rod(RG,[c-ax*w*2,c+ax*w*2],[r*.20,r*.16],col,B,7)]
    for k in range(spokes): q=k*np.pi/spokes+.3;e=(u*np.cos(q)+t*np.sin(q))*r*.86;o.append(rod(RG,[c-e,c+e],[r*.06,r*.06],col,B,4))
    return o
def fork(a,b,k=1.):
    a,b=V(*a),V(*b);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,V(0,0,1));x/=np.linalg.norm(x);o=[rod(RG,[a,b],[.022,.020],WD3,B,5)]
    for q in(-1,0,1): o.append(rod(RG,[b,b+x*q*.09*k+d*.05,b+x*q*.10*k+d*.30],[.014,.013,.004],IRN,B,4))
    return o
def heap(c,h,col,seed,tris=260): return sculpt(RG,[ell(tuple(c),tuple(h),col,B,k=.05),ell((c[0]+h[0]*.35,c[1]+h[1]*.30,c[2]-h[2]*.25),(h[0]*.62,h[1]*.72,h[2]*.6),tuple_mix(col,1.06),B,k=.05),ell((c[0]-h[0]*.40,c[1]+h[1]*.12,c[2]+h[2]*.22),(h[0]*.58,h[1]*.70,h[2]*.66),tuple_mix(col,.94),B,k=.05)],.075,tris,noise=.022,nf=9,seed=seed,crease=16,jit=.10)
def straws(rng,c,r,n,col=HAY,up=.0):
    o=[]
    for _ in range(n): a=rng.random()*6.28;q=V(np.cos(a),up+rng.uniform(-.1,.4),np.sin(a));p=V(*c)+q*V(*r);o.append(blade(RG,p,q+V(0,rng.uniform(-.4,.5),0),V(-np.sin(a),0,np.cos(a)),rng.uniform(.14,.26),.012,.004,col,tuple_mix(col,1.1),B))
    return o
def wagon():
    """воз с сеном: четыре колеса, решётчатые борта, оглобли на земле. Длиной вдоль Z"""
    s=S();rng=np.random.default_rng(3100);ms=[loftbox3(RG,V(0,.62,0),V(.56,.05,1.22),WD,B),loftbox3(RG,V(0,.52,.72),V(.66,.05,.06),WD2,B),loftbox3(RG,V(0,.52,-.78),V(.66,.05,.06),WD2,B)]
    for sg in(-1,1):
        for z,r in((.72,.36),(-.78,.46)): ms+=wheel(V(sg*.70,r-.01,z),r)
        for k in range(4): ms.append(slat((sg*(.60+.035*k),.74+.135*k,0),(.020,.045,1.24),(WD,WD3)[k%2],turn(0,0,-sg*6)))
        for z in(-1.12,-.38,.38,1.12): ms.append(rod(RG,[V(sg*.60,.58,z),V(sg*.74,1.30,z)],[.034,.028],WD2,B,5))
        ms.append(rod(RG,[V(sg*.36,.56,1.22),V(sg*.32,.30,1.95),V(sg*.30,.05,2.55)],[.045,.040,.032],WD2,B,5))
    for y in(.74,.90): ms.append(slat((0,y,-1.24),(.60,.05,.02),WD3,turn()))
    ms.append(rod(RG,[V(-.34,.10,2.42),V(.34,.10,2.42)],[.035,.035],WD2,B,5))
    hp=lambda sg:lambda u,v:V(sg*.80*np.sin(v*1.45),1.06+.50*(1-.5*abs(2*u-1)**3)*np.cos(v*1.40)*(1+.10*np.sin(u*8)),-1.24+2.38*u);ms.append(heap((0,1.00,-.05),(.62,.42,1.12),0x94702C,3,160))
    ms+=[thatch(rng,hp(sg),4,30,(HAY,HAY2,0xCFA544,0xD8B85A),L=.40,W=.036,lift=.08,eave=.9,mess=.30) for sg in(-1,1)];ms+=straws(rng,(0,1.02,-.05),(.70,.10,1.20),12)+fork((.30,.75,-.15),(.62,2.05,-.45))
    s.mesh(ms,.65,dist=.7);return s.save('wagon0')
def hay():
    """стожок на жерди, перехваченный верёвкой"""
    s=S();rng=np.random.default_rng(3110);n=12;a=np.arange(n)*2*np.pi/n;hp=lambda u,v:(lambda y:V(np.cos(u*6.2832)*(r_:=np.interp(y,(-.03,.35,.80,1.20,1.55,1.74),(.84,.92,.82,.58,.27,.05))),y,np.sin(u*6.2832)*r_))(1.74*(1-v)**1.15);R=((1.74,.05),(1.55,.27),(1.20,.58),(.80,.82),(.35,.92),(-.03,.84));rg=lambda y,r:np.c_[np.cos(a)*r*.93,np.full(n,y),np.sin(a)*r*.93]
    ms=[loft(RG,[rg(y-.03,r) for y,r in R],0x8A6828,B,crease=40),rod(RG,[V(0,1.5,0),V(.03,2.06,.02)],[.035,.025],WD2,B,5),thatch(rng,hp,7,40,(HAY,HAY2,0xCFA544,0xD8B85A),L=.44,W=.050,lift=.07,mess=.16)]
    for y,r in((.62,.955),(1.02,.76)): ms.append(rod(RG,[V(np.cos(q)*r,y,np.sin(q)*r) for q in np.linspace(0,2*np.pi,14)],[.026]*14,ROPE,B,4))
    ms+=straws(rng,(0,.10,0),(.96,.08,.96),12)+fork((-.98,-.03,.42),(-.62,1.28,.28));s.mesh(ms,.6,dist=.6);return s.save('hay0')
def signpost():
    """указатель на развилке: две доски-стрелы, крышка от дождя, камни у столба"""
    s=S();rng=np.random.default_rng(3121);ms=[rod(RG,[V(0,-.05,0),V(.02,1.0,0),V(-.01,2.02,.01)],[.085,.072,.064],WD,B,7)]
    for sg in(-1,1): P=plane((0,2.20,-.20),(0,2.20,.20),(sg*.36,1.96,.20),(sg*.36,1.96,-.20));ms+=[deck(P,0x5C3526,1,1,.03),tiles(rng,P,2,3,(0xB4613C,0xA2522F,0xC47248),'round',th=.022)]
    def arrow(y,sg,yaw,col):
        r=turn(yaw,0,sg*2);L=.52;p=[(-.20,-.12),(L,-.12),(L+.19,0),(L,.12),(-.20,.12),(-.12,0)];v=np.array([[a*sg,b,z] for z in(-.022,.022) for a,b in p]);n=6;f=[[0,1,5],[1,4,5],[1,2,3],[1,3,4]];f=f+[[a+n,c+n,b+n] for a,b,c in f];f+=[q for i in range(n) for q in([i,(i+1)%n,(i+1)%n+n],[i,(i+1)%n+n,i+n])]
        m=solid(RG,r.apply(v)+V(0,y,.075),f,col,B,0,10);o=[m]
        for k in range(3): o.append(slat(r.apply(V(sg*(.02+.17*k),.015*(k%2),.028))+V(0,y,.075),(.055,.022,.006),0x3E2A1C,r))
        return o
    ms+=arrow(1.66,1,14,WD3)+arrow(1.30,-1,-10,0xA87B4C)
    for k in range(5): q=k*1.256;ms.append(rock(RG,V(np.cos(q)*.20,.05,np.sin(q)*.20),(.12,.10,.11),(0x88908F,0x737D84)[k%2],B,3120+k,j=.14))
    s.mesh(ms+mush(V(.34,0,.16),.8),.6,moss=(0x6A8A3E,.90,2.),dist=.45);return s.save('signpost0')
def well():
    """колодец: каменное кольцо, вода, ворот с ведром под тесовой крышей"""
    s=S();rng=np.random.default_rng(3130);ms=[];n=11
    for row in range(3):
        for k in range(n): q=(k+.5*(row%2))*2*np.pi/n;ms.append(rock(RG,V(np.cos(q)*.68,.13+.225*row,np.sin(q)*.68),(.15,.125,.205),tuple_mix((0x88908F,0x737D84,0x989088)[int(rng.integers(3))],rng.uniform(.92,1.08)),B,int(rng.integers(1e6)),turn(-np.degrees(q)),j=.08,bev=.5))
    a=np.arange(12)*np.pi/6;ms.append(loft(RG,[np.c_[np.cos(a)*.60,np.full(12,y),np.sin(a)*.60] for y in(.40,.46)],0x2E6E84,B));
    for sg in(-1,1): ms.append(rod(RG,[V(sg*.74,0,0),V(sg*.74,1.86,0)],[.062,.052],WD2,B,6))
    ms+=[rod(RG,[V(-.86,1.30,0),V(.92,1.30,0)],[.058,.058],WD3,B,7),rod(RG,[V(.92,1.30,0),V(1.02,1.30,0),V(1.02,1.08,0),V(1.14,1.08,0)],[.022]*4,IRN,B,5)]+[rod(RG,[V(-.10+.05*k+np.cos(t)*0,1.30+np.cos(t)*.072,np.sin(t)*.072) for t in np.linspace(0,2*np.pi,7)],[.018]*7,ROPE,B,4) for k in range(5)]
    ms.append(rod(RG,[V(.02,1.25,.06),V(.02,.98,.06)],[.012,.012],ROPE,B,4));q=np.arange(9)*2*np.pi/9;rg=lambda y,r:np.c_[.02+np.cos(q)*r,np.full(9,y),.06+np.sin(q)*r];ms.append(loft(RG,[rg(.70,.115),rg(.92,.15),rg(.922,.125),rg(.80,.12)],[WD,WD2,0x2E6E84],B,crease=30));ms.append(loft(RG,[rg(.83,.142),rg(.86,.147)],IRN,B,cap=False))
    for sg in(-1,1): P=plane((-1.04,2.24,0),(1.04,2.24,0),(1.04,1.76,sg*.74),(-1.04,1.76,sg*.74),sag=.03);ms+=[deck(P,0x5C3526,3,2),tiles(rng,P,4,8,(0xB4613C,0xA2522F,0xC47248,0x96492C),'round',odd=(0x7C8A44,.06))]
    ms.append(rod(RG,[V(-1.06,2.24,0),V(1.06,2.24,0)],[.040,.040],WD2,B,5));s.mesh(ms,.65,moss=(0x6A8A3E,.93,2.),dist=.6);return s.save('well0')
def lamp(kind=0):
    """придорожный фонарь: 0 лесной, 1 северный с рогом, 2 железный у кузниц"""
    s=S();c=(WD,0x8C98A4,IRN)[kind];ms=[rod(RG,[V(0,-.05,0),V(0,1.9,0),V(0,2.02,0)],[.075,.058,.03],c,B,7)]
    if kind<2: ms+=[rod(RG,[V(0,1.80,0),V(.26,1.90,0),V(.44,1.86,0)],[.036,.032,.024],c,B,5),rod(RG,[V(0,1.44,0),V(.26,1.88,0)],[.024,.022],c,B,5)]
    else: ms+=[rod(RG,[V(0,1.86,0),V(.12,2.10,0),V(.32,2.14,0),V(.45,1.98,0),V(.44,1.86,0)],[.030]*5,c,B,5)]
    ms+=[rock(RG,V(np.cos(q)*.15,.04,np.sin(q)*.15),(.10,.08,.09),0x88908F,B,3140+k,j=.14) for k,q in enumerate(np.arange(4)*1.57)];ms+=flatl(lantern(RG,(.44,1.86,0),B,2.2));s.mesh(ms,.5,dist=.4);return s.save(f'lamp{kind}')
def rails(L,ms,ry=0,wood=WD2,iron=0x6A6E7C):
    for k in range(int(L/.30)): ms.append(slat((0,.045,-L/2+.18+.30*k),(.46,.035,.075),tuple_mix(wood,.9+.2*(k*7%5)/5),turn(((k*13)%7-3)*1.2)))
    for sg in(-1,1): ms.append(loftbox3(RG,V(sg*.28,.105,0),V(.022,.030,L/2),iron,B))
def minecart(kind=0):
    """вагонетка на рельсах: 0 — с медной рудой, 1 — из кузницы, с горячими углями"""
    s=S();rng=np.random.default_rng(3150+kind);ms=[];rails(3.6,ms,wood=(WD2,0x3E3034)[kind]);c=(WD,0x4A4450)[kind];z0=.35;q=lambda y,x,z:np.array([V(-x,y,z0-z),V(x,y,z0-z),V(x,y,z0+z),V(-x,y,z0+z)])
    ms.append(loft(RG,[q(.30,.30,.42),q(.84,.44,.62),q(.845,.39,.57),q(.66,.36,.52)],[c,IRN,0x2A2422],B,crease=20))
    for y,x,z in((.36,.325,.455),(.80,.442,.622)): ms.append(loft(RG,[q(y-.035,x-.006,z-.006),q(y+.035,x+.018,z+.018)],IRN,B,cap=False))
    for sg in(-1,1):
        for z in(-.26,.26): ms+=wheel(V(sg*.29,.26,z0+z),.14,col=IRN,w=.03,n=10,spokes=2)
        ms.append(loftbox3(RG,V(sg*.40,.58,z0),V(.025,.24,.05),IRN,B))
    ore=((0xC98050,0x7E7884,0x8A8490,0xD8935C,0x6E6874),(0xFF7A2A,0x3A3440,0x4A4450,0xFF9A3A,0x3A3440))[kind]
    for k in range(11): m=rock(RG,V(rng.uniform(-.24,.24),.80+rng.uniform(0,.12)+.10*(k<3),z0+rng.uniform(-.40,.40)),np.array([.15,.12,.14])*rng.uniform(.8,1.25),ore[k%5],B,3160+k,turn(k*40),j=.18);m.em[:]=.9 if kind and k%5 in(0,3) else 0;ms.append(m)
    for k in range(5): ms.append(rock(RG,V((-1)**k*rng.uniform(.62,.85),.06,rng.uniform(-1.2,1.0)),np.array([.13,.11,.12])*rng.uniform(.8,1.2),ore[(k+1)%5 if not kind else 1],B,3180+k,j=.18))
    s.mesh(ms,.65,dist=.6);return s.save(f'minecart{kind}')
def crane():
    """деревянный кран каменотёсов: стрела, ворот и глыба на верёвке"""
    s=S();ms=[]
    for sg in(-1,1): ms.append(rod(RG,[V(sg*.62,-.05,-.55),V(sg*.10,2.35,0)],[.085,.070],WD2,B,6))
    ms+=[rod(RG,[V(0,-.05,.62),V(0,2.38,-.02)],[.085,.070],WD2,B,6),rod(RG,[V(0,1.72,-.62),V(0,2.38,.10),V(0,3.05,1.42)],[.080,.085,.055],WD,B,6),rod(RG,[V(-.46,.72,-.42),V(.46,.72,-.42)],[.085,.085],WD3,B,8),rod(RG,[V(.46,.72,-.42),V(.62,.72,-.42)],[.03,.03],IRN,B,5)]
    for q in range(3): a=q*np.pi/3;ms.append(rod(RG,[V(.58,.72+np.sin(a)*.32,-.42+np.cos(a)*.32),V(.58,.72-np.sin(a)*.32,-.42-np.cos(a)*.32)],[.022,.022],WD3,B,4))
    ms+=[rod(RG,[V(0,.80,-.42),V(0,2.30,.12)],[.016,.016],ROPE,B,4),rod(RG,[V(0,3.02,1.36),V(0,1.34,1.36)],[.018,.018],ROPE,B,4)]+wheel(V(0,3.0,1.34),.13,n=10,spokes=2,w=.04)
    b=slat((0,.98,1.36),(.34,.28,.30),0xBDB09A,turn(18));ms.append(b)
    for y_ in(0,90): r=turn(18+y_);ms.append(rod(RG,[r.apply(V(x,y,0))+V(0,.98,1.36) for x,y in((0,.36),(.352 if y_==0 else .312,.29),(.352 if y_==0 else .312,-.29),(-.352 if y_==0 else -.312,-.29),(-.352 if y_==0 else -.312,.29),(0,.36))],[.017]*6,ROPE,B,4))
    s.mesh(ms,.55,dist=.6);return s.save('crane0')
def sledge():
    """сани северян: гнутые полозья, ящик, тюк под шкурой. Длиной вдоль Z"""
    s=S();ms=[]
    for sg in(-1,1):
        ms.append(rod(RG,[V(sg*.44,.05,-1.05),V(sg*.44,.04,.60),V(sg*.44,.16,.98),V(sg*.42,.46,1.18),V(sg*.38,.62,1.06)],[.045,.045,.045,.040,.035],WD2,B,6))
        for z in(-.80,-.10,.55): ms.append(rod(RG,[V(sg*.44,.05,z),V(sg*.40,.34,z)],[.032,.030],WD2,B,5))
    for k in range(5): ms.append(slat((-.36+.18*k,.36,-.14),(.080,.022,.94),(WD,WD3)[k%2],turn()))
    ms+=[rod(RG,[V(-.44,.62,-1.02),V(.44,.62,-1.02)],[.032,.032],WD2,B,5)]+[rod(RG,[V(sg*.42,.32,-.98),V(sg*.44,.66,-1.04)],[.032,.030],WD2,B,5) for sg in(-1,1)]
    ms+=[slat((-.06,.62,-.56),(.31,.24,.28),0x8A6242,turn(6))]+[slat((-.06+x,.62,-.56),(.03,.25,.29),WD2,turn(6)) for x in(-.22,.22)]
    ms.append(sculpt(RG,[ell((.02,.58,.24),(.36,.24,.40),0xB9C4D2,B,k=.05),ell((.05,.72,.18),(.26,.16,.28),0xDCE6EF,B,k=.05)],.055,260,noise=.018,nf=9,crease=16))
    for z in(.08,.40): ms.append(rod(RG,[V(np.cos(q)*.385,.58+np.sin(q)*.285,z) for q in np.linspace(.0,np.pi,8)],[.018]*8,0xB23A33,B,4))
    ms+=[rod(RG,[V(-.38,.60,1.08),V(-.30,.20,1.60),V(.05,.04,1.95),V(.32,.03,1.70)],[.016]*4,ROPE,B,4)];s.mesh(ms,.6,moss=(SNOW,.86,3.),dist=.6);return s.save('sledge0')
def ribbons(top,L,seed=0):
    """ленты на ветру: (поворот, длина, ширина, два цвета, на сколько ниже макушки). Широкие, с волной и раздвоенным концом, сверху видны плашмя"""
    ms=[]
    for k,(a,l,w0,C,low) in enumerate(L):
        d=V(np.cos(a),0,np.sin(a));x=V(-d[2],0,d[0]);p0=V(*top)-V(0,low,0);R=[]
        for u in(0,.2,.4,.6,.8,1): c=p0+d*l*u+V(0,-.16*u*u+.055*np.sin(u*6.5+(k+seed)*1.7),0);t_=x*np.cos(.5*np.sin(u*5+k+seed))+V(0,1,0)*np.sin(.5*np.sin(u*5+k+seed)+.35);R.append((c,t_,w0*(.45+.75*min(1,u*3))))
        v=np.array([c+t_*w_*q for c,t_,w_ in R for q in(-.5,.5)]+[R[-1][0]-d*.13]);n=len(R);f=[];[f.extend([[2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2]]) for i in range(n-2)];f+=[[2*n-4,2*n-3,2*n],[2*n-3,2*n-1,2*n],[2*n-4,2*n,2*n-2]];c=[C[(i//2)%2] for i in range(len(f))]
        ms.append(M(np.vstack([v,v-V(0,.004,0)]),np.array(f+[[q+len(v) for q in t_[::-1]] for t_ in f]),np.array([hexc(z) for z in c+c]),wrow(RG,2*len(v),B),None,40))
    return ms
RED=(0xD8382E,0xB02820);YEL=(0xF0BA3E,0xC88A26);WHT=(0xF2EADC,0xD2C4B0)
def waypole(kind):
    """вешка: жердь с лентами в снежной куче, по ним находят путь в метель. 0 — красные ленты, 1 — еловая ветка и жёлтая лента, 2 — сломанная"""
    s=S();H=(2.15,1.95,1.10)[kind];lean=(.05,-.07,.16)[kind];P=lambda y:V(lean*y,y,.02*np.sin(y*2));n=7;ms=[]
    for i in range(n):      # полосы краски: тёмная и светлая, издали видно на снегу
        a,b=H*i/n,H*(i+1)/n;r=lambda y:.052-.012*y/H;ms.append(rod(RG,[P(a-(.08 if i==0 else 0)),P(b)],[r(a),r(b)],(0x5C3C26,0xB9402F,0x5C3C26,0xE6D9C4,0x5C3C26,0xB9402F,0x7A5232)[(i+kind)%7],B,6))
    if kind==2: ms+=[rod(RG,[P(H),P(H)+V(.10,.10,.02)],[.038,.006],0xB98A54,B,5),rod(RG,[V(.30,.045,.40),V(.66,.06,1.05)],[.042,.034],0xB9402F,B,6)]
    else: ms+=[rock(RG,P(H)+V(0,.045,0),(.075,.06,.075),SNOW,B,3270+kind,j=.10)]
    if kind==1:
        for k in range(7):   # пучок лапника под макушкой
            a=k*.9;d=V(np.cos(a),-.62,np.sin(a));d/=np.linalg.norm(d);x=V(-np.sin(a),0,np.cos(a));ms.append(blade(RG,P(H-.12-.05*(k%3)),d,x,.40,.085,.02,0x2F6A56,0x4F9078,B))
        for q in np.linspace(0,1,2): ms.append(rod(RG,[P(H-.16-.07*q)-V(.06,0,0),P(H-.16-.07*q)+V(.06,0,0)],[.030,.030],ROPE,B,6))
    s.mesh(ms,.5,dist=.4)
    rng=np.random.default_rng(3290+kind);sn=[ell((0,.0,0),(.34,.15,.30),SNOW,B,k=.06),ell((.16,.0,.12),(.24,.10,.20),0xDCE8F4,B,k=.06)]+([ell((.48,.0,.72),(.22,.08,.20),SNOW,B,k=.05)] if kind==2 else [])
    s.mesh([sculpt(RG,sn,.075,150,noise=.012,nf=6,jit=.02,crease=40)],.4,dist=.4)
    R=([(.45,.78,.150,RED,.10),(1.15,.60,.120,WHT,.24),(-.2,.66,.130,RED,.36)],[(.60,.74,.140,YEL,.34),(-.1,.56,.115,RED,.46)],[(.5,.50,.120,RED,.12)])[kind]
    s.mesh(ribbons(P(H),R,kind),.3,sway=lambda p:.5*float(np.clip(np.hypot(p[0]-lean*H,p[2])/.7,0,1)));return s.save(f'waypole{kind}')
def gatlog(k):
    """бревно по краю настила: лежит вдоль, сверху снег. Длина 1,3 м по Z"""
    s=S();h=.68;c=(0x6E4C32,0x80593A)[k];zs=np.linspace(-h,h,6);bow=lambda z:V(.018*np.sin(z*3+k*2),.050+.006*np.sin(z*5+k),z);ms=[rod(RG,[bow(z) for z in zs],[.066+.006*np.sin(z*7+k) for z in zs],c,B,7)]
    for sg in(-1,1): e=bow(sg*h);ms.append(rod(RG,[e,e+V(0,0,sg*.008)],[.058,.050],0xC09868,B,7))
    ms+=[rod(RG,[V(-.075,.012,z),V(-.05,.118,z),V(.05,.118,z),V(.075,.012,z)],[.013]*4,ROPE,B,4) for z in(-.42+.1*k,.40)]
    s.mesh(ms,.5,moss=(SNOW,(.70,.84)[k],4.),dist=.35);return s.save(f'gatlog{k}')
def gatpost():
    """столбик у входа на настил: обмотан верёвкой, шапка снега, красная лента"""
    s=S();ms=[rod(RG,[V(0,-.05,0),V(.01,.50,0),V(0,1.02,.01)],[.085,.072,.066],WD,B,7),rod(RG,[V(0,1.02,.01),V(0,1.035,.01)],[.066,.045],0xB98A54,B,7)]
    for y in(.60,.655,.71): ms.append(rod(RG,[V(np.cos(q)*.082,y+.01*np.sin(q),np.sin(q)*.082) for q in np.linspace(0,2*np.pi,9)],[.026]*9,ROPE,B,4))
    s.mesh(ms,.5,dist=.4);s.mesh([sculpt(RG,[ell((0,1.07,.01),(.115,.060,.110),SNOW,B,k=.02)],.035,70,noise=.006,nf=8,jit=.01,crease=40),sculpt(RG,[ell((.02,0,.02),(.24,.11,.22),SNOW,B,k=.05)],.06,90,noise=.010,nf=6,jit=.02,crease=40)],.4,dist=.35)
    s.mesh(ribbons((.0,.66,0),[(.7,.42,.095,RED,0),(-.1,.34,.080,RED,.03)],3),.3,sway=lambda p:.4*float(np.clip(np.hypot(p[0],p[2])/.5,0,1)));return s.save('gatpost0')
def snowman():
    """снеговик в ведре и красном шарфе"""
    s=S();c=0xE6EEF6;ms=[sculpt(RG,[ell((0,.40,0),(.50,.44,.48),c,B,k=.04)],.07,300,noise=.012,nf=6,jit=.02,crease=40),sculpt(RG,[ell((0,1.02,0),(.36,.33,.34),c,B,k=.04)],.06,240,noise=.010,nf=6,jit=.02,crease=40),sculpt(RG,[ell((0,1.50,.01),(.25,.24,.24),c,B,k=.03)],.05,200,noise=.006,nf=6,jit=.02,crease=40)]
    ms.append(rod(RG,[V(0,1.50,.22),V(0,1.48,.52)],[.045,.004],0xE8782A,B,6));ms+=[rock(RG,V(x,y,z),(.030,.030,.024),0x23222A,B,3220+i) for i,(x,y,z) in enumerate(((-.09,1.57,.225),(.09,1.57,.225),(0,1.14,.345),(0,1.00,.350),(0,.70,.44)))]
    q=np.arange(11)*2*np.pi/11;rg=lambda y,r:np.c_[np.cos(q)*r+.02,np.full(11,y),np.sin(q)*r];m=loft(RG,[rg(1.66,.23),rg(1.96,.17),rg(1.965,.10)],[0x59616F,0x6B7484],B,crease=30);m.v=turn(0,0,-7).apply(m.v);ms.append(m)
    ms.append(rod(RG,[V(np.cos(a)*.26,1.29+.02*np.sin(a*2),np.sin(a)*.25) for a in np.linspace(0,2*np.pi,13)],[.055]*13,0xC8362E,B,6));ms+=[rod(RG,[V(.14,1.27,.24),V(.18,1.05,.37),V(.17,.86,.42)],[.05,.055,.045],0xC8362E,B,5)]
    for sg in(-1,1): e=V(sg*.86,1.42,.10);ms+=[rod(RG,[V(sg*.30,1.08,0),V(sg*.60,1.22,.04),e],[.026,.022,.012],WD2,B,5),rod(RG,[V(sg*.66,1.27,.05),V(sg*.80,1.20,.16)],[.014,.006],WD2,B,4),rod(RG,[V(sg*.70,1.30,.06),V(sg*.72,1.50,.02)],[.014,.006],WD2,B,4)]
    s.mesh(ms,.45,dist=.4);return s.save('snowman0')
def awning():
    """навес торговца: полосатое полотно на жердях, ковёр, корзины и кувшины"""
    s=S();rng=np.random.default_rng(3230);ms=[];hx,hz=1.25,.95;n=9;pt=lambda i,j:V(-hx+2*hx*i/n,1.86-.34*(j/4)-.10*np.sin(np.pi*i/n)-.05*np.sin(np.pi*j/4),-hz+2*hz*j/4)
    STR=(0xC4402E,0xF0DEB8,0x2C8583,0xF0DEB8);col=lambda i:STR[i%4];P=lambda u,v:V(-hx-.04+2*(hx+.04)*u,1.90-.36*v-.13*np.sin(np.pi*u)*(.6+.4*v)-.07*np.sin(np.pi*v)+.02*np.sin(u*np.pi*n),-hz-.03+2*(hz+.03)*v)
    ms.append(cloth(P,n*2,7,lambda u,v:0xD6A03E if v<.10 else col(int(u*n)),.55,shade=lambda u,v:1.08-.20*np.sin(np.pi*v)**2-.07*(round(u*n*2)%2==0)));ms+=[fringe(P,n,col,.20,trim=0xD6A03E),fringe(lambda u,v:P(u,1-v),n,col,.17,trim=0xD6A03E),patch(P,.61,.55,.035,.085,0x7E8C4E,9)]
    for sx in(-1,1): ms+=[rod(RG,[V(sx*hx,-.05,-hz),V(sx*hx,1.92,-hz)],[.045,.038],WD3,B,6),rod(RG,[V(sx*hx,-.05,hz),V(sx*hx,1.58,hz)],[.045,.038],WD3,B,6)]
    ms.append(loftbox3(RG,V(0,.022,.05),V(1.02,.014,.78),0x9A2E3A,B));ms+=[loftbox3(RG,V(0,.034,.05),V(.90,.010,.66),0xE3B24E,B),loftbox3(RG,V(0,.042,.05),V(.78,.010,.54),0x7A2440,B)]
    q=np.arange(10)*2*np.pi/10
    def pot(x,z,k,col): rg=lambda y,r:np.c_[x+np.cos(q)*r*k,np.full(10,y*k),z+np.sin(q)*r*k];ms.append(loft(RG,[rg(.02,.11),rg(.20,.22),rg(.42,.20),rg(.56,.09),rg(.64,.12),rg(.645,.08)],[col,tuple_mix(col,1.1),0x2E8A8C,col,col],B,crease=30))
    pot(-.86,-.52,1.15,0xC67A4A);pot(-.52,-.62,.85,0xD89A62);pot(.92,-.58,1.0,0xB8683E)
    for x,z,col in((.30,-.52,0xE8782A),(.62,-.30,0x8AA83A),(-.10,-.60,0xC8402E)):      # корзины с плодами
        rg=lambda y,r:np.c_[x+np.cos(q)*r,np.full(10,y),z+np.sin(q)*r];ms.append(loft(RG,[rg(.03,.15),rg(.24,.21),rg(.245,.17),rg(.19,.16)],[0xC9A15A,0xB58945,0x6B4A2E],B,crease=30));ms+=[rock(RG,V(x+np.cos(a)*r,.25,z+np.sin(a)*r),(.065,.06,.065),col,B,3240+i,j=.05) for i,(a,r) in enumerate(((0,.09),(1.3,.09),(2.5,.09),(3.8,.09),(5.1,.09),(0,0)))]
    ms.append(rod(RG,[V(-.95,.10,.55),V(-.15,.10,.62)],[.10,.10],0x2E8A8C,B,8));ms.append(rod(RG,[V(-.90,.10,.76),V(-.20,.10,.80)],[.09,.09],0xC8402E,B,8));s.mesh(ms,.6,dist=.7);return s.save('awning0')
def anvil():
    """каменная наковальня кузнецов горы на ступенях, рядом стоит молот"""
    s=S();b=lambda c,h,col,y=0:slat(c,h,col,turn(y));ms=[b((0,.09,0),(.86,.10,.62),0x5A5262),b((0,.27,0),(.66,.09,.46),0x4A4452),b((0,.50,0),(.30,.16,.22),0x6A6070),b((0,.80,0),(.46,.15,.24),0x7A7082)]
    ms+=[rod(RG,[V(.44,.86,0),V(.72,.90,0),V(.98,.95,0)],[.15,.10,.012],0x7A7082,B,8),b((-.55,.88,0),(.12,.06,.20),0x7A7082),b((0,.956,0),(.44,.010,.20),0xC8A24A)]
    e=slat((0,.50,.225),(.13,.030,.012),0xFF8A2E,turn());e.em[:]=.9;ms.append(e)
    ms+=[rod(RG,[V(-.98,.10,.52),V(-.72,1.34,.30)],[.040,.036],WD2,B,6),slat((-.70,1.44,.285),(.24,.13,.13),IRN,turn(12,0,12)),slat((-.70,1.44,.285),(.06,.14,.14),GOLD,turn(12,0,12))]
    s.mesh(ms,.65,dist=.6);return s.save('anvil0')
def chains():
    """столбы с провисшей цепью, на среднем огонёк"""
    s=S();ms=[];X=(-1.35,0,1.35)
    for i,x in enumerate(X):
        ms+=[slat((x,.10,0),(.17,.11,.17),0x4A4452,turn(i*20)),rod(RG,[V(x,.1,0),V(x,.92,0)],[.090,.070],0x5A5262,B,6),slat((x,.98,0),(.12,.07,.12),IRN,turn(45))]
        m=rod(RG,[V(x,1.03,0),V(x,1.16,0)],[.07,.004],0xFFA040 if i==1 else IRN,B,5);m.em[:]=.9 if i==1 else 0;ms.append(m)
    for a,b_ in((0,1),(1,2)):
        n=11
        for k in range(n): u=(k+.5)/n;x=X[a]+(X[b_]-X[a])*u;y=.88-.34*np.sin(np.pi*u);d=V(1,-.34*np.pi*np.cos(np.pi*u)/1.35,0);d/=np.linalg.norm(d);w=V(0,0,1) if k%2 else np.cross(d,V(0,0,1));p=V(x,y,0);ms.append(rod(RG,[p-d*.070,p-d*.02+w*.036,p+d*.02+w*.036,p+d*.070,p+d*.02-w*.036,p-d*.02-w*.036,p-d*.070],[.014]*7,0x3A3C48,B,4))
    s.mesh(ms,.5,dist=.4);return s.save('chains0')
def coffin(*a,**k): import effigy;return effigy.coffin(*a,**k)
def hearse():
    """катафалк: чёрная повозка с гробом и двумя фонарями. Длиной вдоль Z"""
    BK=0x3A3438;BK2=0x524A50;s=S();ms=[loftbox3(RG,V(0,.62,0),V(.50,.05,1.15),BK2,B)]
    for sg in(-1,1):
        for z,r in((.70,.34),(-.72,.44)): ms+=wheel(V(sg*.62,r-.01,z),r,col=BK,rim=0x6E7A74)
        for z in(-1.05,1.05): ms+=[rod(RG,[V(sg*.46,.62,z),V(sg*.46,1.62,z)],[.036,.030],BK,B,6),rock(RG,V(sg*.46,1.68,z),(.055,.07,.055),0xB8B4A4,B,3260,j=.04)]
        ms+=[rod(RG,[V(sg*.46,.80,-1.05),V(sg*.46,.80,1.05)],[.022,.022],BK,B,5),rod(RG,[V(sg*.30,.56,1.12),V(sg*.28,.05,2.05)],[.036,.028],BK,B,5)]
        ms+=flatl(lantern(RG,(sg*.46,1.40,1.16),B,1.7,0x8CFFC8))
    # полог на четырёх дугах: между дугами ткань провисает, по дугам нашита тесьма
    sag=lambda v:abs(np.sin(np.pi*v*3))**1.3;P=lambda u,v:V(-.66*np.cos(np.pi*u)*(1-.055*sag(v)),1.60+.38*np.sin(np.pi*u)*(1-.20*sag(v))-.02*sag(v),-1.26+2.52*v)
    ms.append(cloth(P,10,24,lambda u,v:0xB8A25E if v<.045 or v>.955 else 0x7A60A0 if abs((v*3+.5)%1-.5)<.10 else 0x4E3E5E,.5,tone=COOL,shade=lambda u,v:1.16-.34*sag(v)-.20*abs(2*u-1)**2+.05*np.sin(u*23+v*9)))
    for v in(1/3,2/3): ms.append(rod(RG,[P(u,v)+V(-np.cos(np.pi*u)*.014,np.sin(np.pi*u)*.014,0) for u in np.linspace(0,1,11)],[.016]*11,0xB8A25E,B,4,crease=60))
    ms+=[fringe(lambda u,v,e=e:P(e,u),8,lambda i:0x54425F,.17,trim=0xB8A25E,tone=COOL) for e in(0.,1.)]
    ms+=coffin((0,.68,-.02),0,0x5E4636,1.12);s.mesh(ms,.6,dist=.6);return s.save('hearse0')
def digger():
    """работа могильщика: свежая земля, гроб с приоткрытой крышкой, лопата"""
    s=S();ms=coffin((.10,.02,-.10),24,0x6A4E3A,1.05,0,False);ms+=coffin((-.62,.06,.10),40,0x5E4636,.95,62)
    import effigy as EF;from relics import skull0,put
    rng=np.random.default_rng(3271);ms+=[EF.heap(rng,1.15,.52,1.20,0x54453A,.34),EF.heap(rng,.70,.36,.80,0x5E4E42,.30)];ms[-2].v+=V(.72,0,0);ms[-1].v+=V(1.02,0,0)
    for q in EF.clods(rng,1.0,.50,1.15,0x6A5848,7,.33): q.v+=V(.74,0,0);ms.append(q)
    ms+=[rod(RG,[V(.82,.22,.55),V(1.02,1.42,.42)],[.024,.022],WD3,B,6,crease=70),rod(RG,[V(.90,1.44,.40),V(1.14,1.42,.44)],[.022,.022],WD3,B,6,crease=70),slat((.79,.16,.565),(.11,.15,.014),IRN,turn(-12,8,-9))]
    s.mesh(ms,.6,dist=.5);put(s,skull0((.13,.33,-.52),1.15,24,False,170,nod=38));return s.save('coffins0')
BUILD={**{f'cob{l}_{k}':(cob,l,k) for l in(0,1,2,5) for k in range(3)},'wagon0':(wagon,),'hay0':(hay,),'signpost0':(signpost,),'well0':(well,),'lamp0':(lamp,0),'lamp1':(lamp,1),'lamp2':(lamp,2),'minecart0':(minecart,0),'minecart1':(minecart,1),'crane0':(crane,),'sledge0':(sledge,),**{f'waypole{k}':(waypole,k) for k in range(3)},'gatlog0':(gatlog,0),'gatlog1':(gatlog,1),'gatpost0':(gatpost,),'snowman0':(snowman,),'awning0':(awning,),'anvil0':(anvil,),'chains0':(chains,),'hearse0':(hearse,),'coffins0':(digger,)}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L or n.rstrip('0123456789_') in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
