"""Живая мелочь под ногами: папоротник, цветы трёх сортов, грибы, опавшие листья, сухой и выжженный куст, огнецвет, чёрная роза,
светящиеся грибы, ледяная друза, кувшинки, камыш, косточки. Растения сделаны не из ромбов: у папоротника перья сходятся к стеблю,
у лепестков круглый край, стебли гнутся.
flora.py [имена] собирает только нужное."""
from frost import *
from props import AUT,S,foil,hx,mush,bloom,lathe,KEEP
UP=V(0,1,0)
def unit(v): v=np.array(v,float);return v/(np.linalg.norm(v)+1e-9)
def ribbon(s,pts,ws,cols,n=UP,sway=(0,.4),face=None):
    """лента по точкам: стебель или травинка. face — куда смотрит плоская сторона"""
    pts=[np.array(p,float) for p in pts];N=len(pts);v=[];c=[];w=[]
    for i,p in enumerate(pts):
        d=unit(pts[min(i+1,N-1)]-pts[max(i-1,0)]);x=np.cross(d,face if face is not None else V(.3,0,1));x=unit(x) if np.linalg.norm(x)>1e-6 else V(1,0,0);t=i/(N-1);col=np.array(cols[min(i,len(cols)-1)]);v+=[p-x*ws[i],p+x*ws[i]];c+=[col*.92,col*1.06];w+=[1-(sway[0]*(1-t)+sway[1]*t)]*2
    s.add(v,[n]*len(v),[np.clip(z,0,1) for z in c],w,[q for i in range(N-1) for q in([2*i,2*i+1,2*i+3],[2*i,2*i+3,2*i+2])])
def twig(s,pts,rs,cols,n=UP,sway=(0,.4)):
    """трёхгранный стебель по точкам: виден с любой стороны"""
    pts=[np.array(p,float) for p in pts];N=len(pts);v=[];c=[];w=[];nn=[]
    for i,p in enumerate(pts):
        d=unit(pts[min(i+1,N-1)]-pts[max(i-1,0)]);x=unit(np.cross(d,V(.31,.1,1)));y=np.cross(d,x);t=i/(N-1);col=np.array(cols[min(i,len(cols)-1)])
        for j in range(3): b=j*2.0944+.5;e=x*np.cos(b)+y*np.sin(b);v.append(p+e*rs[i]);c.append(np.clip(col*(.86+.24*max(e[1],e[0]*.6)),0,1));nn.append(e*.8+n*.5);w.append(1-(sway[0]*(1-t)+sway[1]*t))
    s.add(v,nn,c,w,[q for i in range(N-1) for j in range(3) for q in([3*i+j,3*i+(j+1)%3,3*i+3+(j+1)%3],[3*i+j,3*i+3+(j+1)%3,3*i+3+j])])
def sliver(s,p,d,L,W,col,n,sw):
    """мелкий листик из трёх граней, конец круглый"""
    d=unit(d);x=unit(np.cross(d,UP));u=np.cross(x,d);s.add([p,p+d*L*.5-x*W+u*W*.3,p+d*L-x*W*.4,p+d*L+x*W*.4,p+d*L*.5+x*W+u*W*.3],[n]*5,[np.clip(col*k,0,1) for k in(.70,.90,1.02,1.16,1.10)],[1-sw]*5,[[0,1,2],[0,2,3],[0,3,4]])
def frond(s,p,d,L,rise,W,col,tip,k=1.,n=8,fall=2.45,sway=.45):
    """вайя: перья сходятся к стеблю без просветов, к концу короче, концы перьев светлее"""
    d=unit(d);x=np.cross(d,UP);ax=lambda t:p+d*L*(t-.10*t*t)+V(0,rise*np.sin(min(t,1)*fall),0);wd=lambda t:W*np.sin(np.pi*(.16+.84*t)**.80)**.9 if t<1 else 0
    for j in range(n):
        t0=.10+.90*j/n;t1=.10+.90*(j+1)/n;a=ax(t0);b=ax(t1);w=wd(t0);g=k*(.60+.46*t0)
        for sg in(-1,1):
            e=a+x*sg*w+d*w*.62-V(0,w*.22,0);m=a+x*sg*w*.52+d*w*.02-V(0,w*.03,0);q=k*(1.04 if sg>0 else .92)*(.96 if j%2 else 1.04);nn=UP+d*.3+x*sg*.30;sw=[1-sway*u for u in(t0,t0+.1,min(1,t0+.2),t1)]
            s.add([a,m,e,b],[UP+d*.3,nn,nn,UP+d*.3],[np.clip(col*g*.72,0,1),np.clip(col*g*q,0,1),np.clip((col*.45+tip*.55)*(.80+.40*t0)*q,0,1),np.clip(col*g*.80,0,1)],sw,[[0,1,2],[0,2,3]])
def fern(s=None,x=0,z=0,k=1.,rng=None,n=6,name=None):
    """куст папоротника: длинные вайи по кругу и короткие стоячие внутри. С s сажается у подножия камня"""
    own=s is None;s=s or S();rng=rng or np.random.default_rng(9470);c=V(x,0,z);A,B_=hexc(0x4F8434),hexc(0xA9CC5C)
    for i in range(n): a=(i+rng.uniform(-.16,.16))*2*np.pi/n;L=rng.uniform(.60,.74)*k;frond(s,c,V(np.cos(a),0,np.sin(a)),L,.34*k*rng.uniform(.8,1.1),.175*k,A,B_,rng.uniform(.92,1.08),8 if own else 6)
    m=4 if own else 3
    for i in range(m): a=(i+.5+rng.uniform(-.2,.2))*2*np.pi/m;frond(s,c+V(0,.02,0),V(np.cos(a),0,np.sin(a)),.40*k,.44*k*rng.uniform(.9,1.1),.13*k,hexc(0x68A03C),hexc(0xC4DE72),1.05,5,1.9)
    return s.save(name or 'fern') if own else None
def base(s,c,n,L,W,cols,rng,up=.35,kind='oval',sway=(0,.25)):
    """листья у корня"""
    a0=rng.uniform(0,6.28)
    for i in range(n): a=a0+i*2*np.pi/n+rng.uniform(-.25,.25);d=unit(V(np.cos(a),up*rng.uniform(.6,1.3),np.sin(a)));x=unit(np.cross(d,UP));l=L*rng.uniform(.8,1.2);foil(s,c+V(0,.01,0),d,x,unit(np.cross(x,d)),l,l*W,hx(cols[i%len(cols)]),UP+d*.2,sway,kind,None,rng.uniform(.9,1.08),.25)
G=(0x5C8C38,0x74A242,0x4C7A34)
def stem(s,p,q,rng,w=.011,col=0x5E8C38,bend=.05,sway=.5): m=(p+q)/2+V(rng.uniform(-bend,bend),0,rng.uniform(-bend,bend));twig(s,[p,m,q],[w*1.2,w,w*.8],[hx(col,.75),hx(col,.95),hx(col,1.1)],sway=(0,sway));return m
def flowers(i=0):
    """0 ромашки, 1 колокольчики на высоких стеблях, 2 золотые чаши"""
    s=S();rng=np.random.default_rng(9500+i)
    if i==0:
        for k in range(6):
            a=k*2.39996;q=.10+.30*np.sqrt(k/6);p=V(np.cos(a)*q*.7,0,np.sin(a)*q*.7);h=rng.uniform(.20,.36)*(1.1-.4*q);t=V(np.cos(a)*q,h,np.sin(a)*q);stem(s,p,t,rng);bloom(s,t,V(np.cos(a)*.45,1,np.sin(a)*.45),rng.uniform(.098,.125)*(1 if k<5 else .75),9,0xF2ECF4,0xF6B62E,1,.10,1.04,.66,wide=.78,turn=k)
        for k in range(3): a=k*2.1+.6;base(s,V(np.cos(a)*.14,0,np.sin(a)*.14),4,.17,.22,G,rng,.45)
    elif i==1:
        for k in range(4):
            a=k*1.7+.4;p=V(np.cos(a)*.13,0,np.sin(a)*.13)*(k>0);h=(.60,.46,.52,.38)[k];l=V(np.cos(a)*.10,h,np.sin(a)*.10);twig(s,[p,p+l],[.013,.004],[hx(0x4F7E38),hx(0x74A048)],sway=(0,.6))
            for j in range(8):      # колокольчики по спирали, к макушке мельче
                u=.36+.62*j/7;b=j*2.4+k;o=V(np.cos(b),0,np.sin(b));c=p+l*u+o*.012;r=.062*(1.25-.75*(u-.36)/.62);dn=unit(o+V(0,-.35+.7*(u>.9),0));bloom(s,c+dn*r*.2,dn+V(0,.25,0),r,4,(0x7C6FE0,0x9A86F0,0x6A5AD0)[(j+k)%3],0xF2EAC0 if j<5 else None,1,.55,1.30,.70,sw=.6,wide=1.1,turn=j,heart=.22)
        base(s,V(0,0,0),7,.24,.17,G,rng,.55)
    else:
        for k in range(5):
            a=k*2.39996+1;q=.27*np.sqrt(k/5);p=V(np.cos(a)*q*.6,0,np.sin(a)*q*.6);h=(.34,.27,.31,.22,.26)[k];t=V(np.cos(a)*q,h,np.sin(a)*q);stem(s,p,t,rng,.012);bloom(s,t,V(np.cos(a)*.4,1,np.sin(a)*.4),(.125,.11,.118,.10,.105)[k],5,(0xFFC93A,0xFFB42C)[k%2],0xC8641C,1,.52,1.14,.62,wide=.98,turn=k,heart=.24)
        for k in range(3): a=k*2.1;base(s,V(np.cos(a)*.10,0,np.sin(a)*.10),3,.21,.34,G,rng,.4,'heart')
    return s.save('flowers'+('' if i==0 else str(i)))
def mushrooms(i=0):
    """0 мухоморы, 1 опята пучком"""
    s=S();rng=np.random.default_rng(9510+i)
    if i==0: s.mesh(mush(V(0,0,0),1.75)+mush(V(.20,0,.08),1.2)+mush(V(-.13,0,.17),.95)+mush(V(.10,0,-.16),.65),.5);base(s,V(-.05,0,-.05),5,.18,.20,G,rng,.5)
    else:
        ms=[]
        for k in range(6): a=k*2.4;q=.21*np.sqrt(k/6);ms+=mush(V(np.cos(a)*q,0,np.sin(a)*q),(1.5-3.4*q)*rng.uniform(.8,1.05),(0xC98A44,0xD89E54,0xB87838)[k%3],7)
        s.mesh(ms,.55,dist=.25);base(s,V(.06,0,-.10),4,.16,.20,G,rng,.4)
    return s.save('mushrooms'+('' if i==0 else str(i)))
def litter(n,name,cols,k0,L,R_,seed,curl=.16):
    """горсть опавших листьев: лежат по-разному, края приподняты"""
    s=S();rng=np.random.default_rng(seed)
    for k in range(n):
        a=k*2.39996+rng.uniform(-.4,.4);r=R_*np.sqrt((k+.5)/n)*rng.uniform(.8,1.1);q=rng.uniform(0,6.28);d=unit(V(np.cos(q),rng.uniform(-.05,.20),np.sin(q)));x=unit(np.cross(d,V(rng.uniform(-curl,curl),1,rng.uniform(-curl,curl))));l=rng.uniform(*L);foil(s,V(np.cos(a)*r,.03+.03*rng.random(),np.sin(a)*r)-d*l*.5,d,x,np.cross(x,d),l,l*rng.uniform(.27,.35),hx(cols[k%len(cols)]),UP,(0,0),('oval','heart')[k%2],None,k0*rng.uniform(.86,1.1),.26)
    return s.save(name)
def shrub(s,rng,n,R_,H,wood,tip,leaf=None,ends=None,hot=0.):
    """куст из гнутых веток: каждая расходится надвое, листики сидят вдоль, на концах почки или цветы"""
    E=[]
    for k in range(n):
        a=k*2.39996+rng.uniform(-.2,.2);u=np.sqrt((k+.6)/n);d=V(np.cos(a),0,np.sin(a));p0=d*.03;p1=d*R_*.42*u+V(0,H*(.62-.12*u),0);p2=d*R_*.80*u+V(0,H*(1.02-.34*u*u),0);twig(s,[p0,p1,p2],[.020,.014,.005],[hx(wood,.80),hx(wood,1.),hx(tip)],UP+d*.4,(0,.4));x=np.cross(d,UP);E.append((p2,d))
        for sg,t in((-1,.45),(1,.72)):
            b=p1*(1-t)+p2*t;e=b+x*sg*R_*.30+d*R_*.12+V(0,H*.16,0);twig(s,[b,e],[.010,.004],[hx(wood),hx(tip)],UP+d*.3,(.2,.4));E.append((e,unit(e-b)))
        if leaf:
            for j in range(6): t=.30+.66*j/5;b=(p1*(1-t)+p2*t) if j%3 else E[-1-(j//3)%2][0];q=unit(rng.normal(size=3)*V(1,.4,1)+d*.6+V(0,.35,0));sliver(s,b,q,rng.uniform(.09,.13),.031,hx(leaf[j%len(leaf)],rng.uniform(.8,1.12)),UP+d*.3,.4)
    if ends: ends(E)
def drybush():
    """сухой куст пустыни: серебристая листва и мелкие жёлтые цветы"""
    s=S();rng=np.random.default_rng(61);shrub(s,rng,9,.52,.50,0x8E6A40,0xD6B06A,(0xA8AC62,0x8F9C58,0xBDB878),lambda E:[bloom(s,e,V(0,1,0)+d*.5,.044,5,0xF6CB48,0xC87A1E,1,.2,turn=i,sw=.5) for i,(e,d) in enumerate(E) if i%5==1]);return s.save('drybush')
def burntbush():
    """выжженный куст: угольные ветки, на концах тлеют угольки"""
    s=S();rng=np.random.default_rng(1260)
    def ends(E):
        for i,(e,d) in enumerate(E):
            z=.034 if i%3==0 else .024;x=unit(np.cross(d,V(.1,1,.2)));y=np.cross(x,d);v=[e+d*z*2.2,e+x*z,e+y*z,e-x*z,e-y*z,e-d*z*.8];nn=[unit(q-e) for q in v];s.add(v,nn,[hx(0xFFD46A),hx(0xFF8A2A),hx(0xF0601A),hx(0xFF8A2A),hx(0xF0601A),hx(0x8A2A18)],[.35]*6,[[0,1,2],[0,2,3],[0,3,4],[0,4,1],[5,2,1],[5,3,2],[5,4,3],[5,1,4]])
    shrub(s,rng,9,.52,.56,0x3E3238,0x7A4A3C,None,ends);return s.save('burntbush')
def fireflower():
    """огнецвет: узкие лепестки отогнуты наружу, внутри ещё ряд и светлая сердцевина"""
    s=S();rng=np.random.default_rng(1270);D,M_,H_=hexc(0xC8281A),hexc(0xFF7A1E),hexc(0xFFD85A)
    for k in range(3):
        a=k*2.1+.4;p=V(np.cos(a)*.06,0,np.sin(a)*.06);h=(.50,.36,.42)[k];o=V(np.cos(a),0,np.sin(a));t=p+o*(.05,.17,.15)[k]+V(0,h,0);twig(s,[p,(p+t)/2+o*-.03,t],[.017,.013,.011],[hx(0x4A262E),hx(0x7A3A34),hx(0x8E4A38)],sway=(0,.3));ax=unit(o*.35+UP);x=unit(np.cross(ax,V(.2,0,1)));y=np.cross(ax,x);R_=(.21,.17,.18)[k]
        for row,(n,L,out,w) in enumerate(((6,1.,1.,.30),(5,.74,.42,.26))):
            for j in range(n):
                b=(j+.5*row)*2*np.pi/n+k;d=x*np.cos(b)+y*np.sin(b);q=np.cross(ax,d);at=lambda u,z:t+(d*(out*(.25*u+.80*u*u))+ax*(1.05*u-.62*u*u*out))*R_*L*1.15+q*R_*z*w;v=[at(0,0),at(.42,-1),at(.42,1),at(.78,-.62),at(.78,.62),at(1.12,0)];c=[D*.8,D*.6+M_*.4,D*.6+M_*.4,M_*1.0,M_*1.08,H_];s.add(v,[ax*.8+UP*.4-d*.2]*6,[np.clip(z*(1.-.0*row)+(.10 if row else 0),0,1) for z in c],[.62]*6,[[0,1,2],[1,3,2],[2,3,4],[3,5,4]])
        for j in range(5): b=j*1.257;d=unit(ax+(x*np.cos(b)+y*np.sin(b))*.35);e=t+d*R_*.95;u=unit(np.cross(d,V(.3,.1,1)));s.add([t,e-u*.012,e+u*.012,e+d*.035],[UP]*4,[H_*.8,H_,H_,hexc(0xFFF6C8)],[.4]*4,[[0,1,2],[1,3,2]])
    base(s,V(0,0,0),7,.27,.21,(0x6E2C3C,0x8A3A40,0x562434),rng,.45,sway=(0,.2));return s.save('fireflower')
def rose():
    """чёрная роза: чаша из трёх рядов круглых лепестков, край светлее"""
    s=S();rng=np.random.default_rng(3280)
    for k in range(4):
        a=k*1.75+.3;q=V(np.cos(a)*.08,0,np.sin(a)*.08)*(k>0);h=(.44,.30,.36,.25)[k];t=q+V(np.cos(a)*(.0,.15,.13,.16)[k],h,np.sin(a)*(.0,.15,.13,.16)[k]);m=stem(s,q,t,rng,.012,0x48684A,.05,.4);nn=V(np.cos(a)*.35*(k>0),1,np.sin(a)*.35*(k>0));r=(.125,.10,.11,.06)[k]
        bloom(s,t,nn,r,5,0x7E1E50,None,3 if k<3 else 1,.42 if k<3 else .95,1.45,.55,wide=1.18,turn=k,sw=.4)
        if k<3: bloom(s,t+unit(nn)*r*.34,nn,r*.30,3,0x4E1034,0x3A0A28,1,.8,1.2,.7,wide=1.2,turn=k,sw=.4,heart=.5)
        for j in range(3): b=a+j*2.2;d=unit(V(np.cos(b),.30,np.sin(b)));x=unit(np.cross(d,UP));l=.15;foil(s,q*(1-j*.3)+m*(j*.3),d,x,np.cross(x,d),l,l*.36,hx((0x4C6E48,0x5E8052,0x3E5C44)[j]),UP,(.1,.35),'heart',None,1.,.25)
    return s.save('rose')
def glowshroom():
    """светящиеся грибы: тонкие гнутые ножки, гладкий купол от тёмной макушки к светлому краю, выпуклые крапины"""
    from lodes import sheet,vine,ramp
    s=S();ms=[];n=8;w=np.arange(n)*2*np.pi/n
    for k in range(5):
        a=k*2.4;q=.30*np.sqrt(k/6);h=(.34,.21,.27,.14,.23,.11)[k];p=V(np.cos(a)*q,-.01,np.sin(a)*q);l=V(np.cos(a)*.06*h/.2,h,np.sin(a)*.06*h/.2);r=.055+h*.31;t=p+l;ms.append(vine(RG,[p,p+l*V(.25,.5,.25),t+V(0,r*.1,0)],[.030,.017,.015],(0x5E7E70,0xCFE6CC,0xE6FFE0),B,5,1,0,(0,.1,.5)))
        U=((.86,-.34),(1.05,-.20),(.98,.14),(.76,.44),(.42,.66),(.03,.76));wv=1+.05*np.sin(w*3+k*2);G=[np.c_[t[0]+np.cos(w)*r*e*wv,np.full(n,t[1]+r*y),t[2]+np.sin(w)*r*e*wv] for e,y in U];C=np.array([np.tile(hexc(c),(n,1)) for c in(0xA8FFC4,0x8CF8B0,0x4ED68C,0x27A46C,0x17785A,0x105A4C)]);d=sheet(RG,G,C,B,(.7,.5,.3,.16,.10,.10))
        d=sheet(RG,G,C,B,(.7,.5,.3,.16,.10,.10),flip=True) if d.nn[-1,0][1]<0 else d;g=sheet(RG,[G[0],np.c_[t[0]+np.cos(w)*r*.2,np.full(n,t[1]-r*.02),t[2]+np.sin(w)*r*.2]],np.array([np.tile(hexc(c),(n,1)) for c in(0x9CFFC0,0xD8FFE4)]),B,(.8,.95));ms+=[d,g]
        for j in range(4 if k<3 else 2):
            b=j*2.4+k;e=(.22,.52,.62,.76,.84)[j];y=np.interp(-e,[-u for u,_ in U[1:]],[v for _,v in U[1:]]);nn=unit(V(np.cos(b)*e,.75-.4*e,np.sin(b)*e));x=unit(np.cross(nn,UP));z=np.cross(nn,x);c=t+V(np.cos(b)*r*e,r*y,np.sin(b)*r*e);f=np.arange(6)*1.0472;m=r*(.20-.08*e);R_=[np.array([c+(x*np.cos(v)+z*np.sin(v))*m*q_+nn*o_*r for v in f]) for q_,o_ in((1,-.002),(.02,.075))]
            m=sheet(RG,R_,np.array([np.tile(hexc(v),(6,1)) for v in(0xC8F8CC,0xF8FFF0)]),B,(.5,.8));ms.append(m if m.nn[-1,0]@nn>0 else sheet(RG,R_,np.array([np.tile(hexc(v),(6,1)) for v in(0xC8F8CC,0xF8FFF0)]),B,(.5,.8),flip=True))
    s.mesh(ms,.35,dist=.25,sway=lambda v:1-KEEP);return s.save('glowshroom')
def icecrystal():
    """ледяная друза: гранёные столбики веером, грань светлая, грань тёмная, у подножия наст"""
    s=S();rng=np.random.default_rng(9390);ms=[]
    for k,(a,q,l,h,r) in enumerate(((0,0,.10,.86,.115),(.5,.13,.42,.62,.090),(2.0,.12,.38,.54,.085),(3.3,.14,.50,.66,.088),(4.6,.12,.46,.48,.078),(5.5,.20,.80,.34,.060),(1.3,.22,.85,.30,.055))):
        o=V(np.cos(a),0,np.sin(a));shard(ms,o*q,o*l+UP,h,r,k,.34)
    s.mesh(ms,.3,dist=.3);ms=[]
    ms=[pillow(0,0,0,.34,rng,.30,.12)]+[pillow(np.cos(a)*.27,.0,np.sin(a)*.25,.13,rng,.55,.2,n=9) for a in(.9,3.9,5.2)]
    s.mesh(ms,.4,dist=.25);return s.save('icecrystal')
def lily():
    """кувшинки: листья с вырезом, приподнятым краем и лучами, двухрядный цветок"""
    s=S();rng=np.random.default_rng(64);n=13
    for i,(x,z,r) in enumerate(((0,0,.30),(.44,.20,.21),(-.26,.38,.18))):
        t=.6+i*2.1+np.arange(n)*5.75/(n-1);c=V(x,.018,z);ray=np.array([1.06 if j%2 else .92 for j in range(n)]);g=hexc((0x5DAA4C,0x6CB654,0x53A04A)[i])
        v=[c]+[c+V(np.cos(b)*r*.62,.004,np.sin(b)*r*.62) for b in t]+[c+V(np.cos(b)*r,.026,np.sin(b)*r) for b in t];s.add(v,[UP]*(1+2*n),[g*.70]+[np.clip(g*.92*q,0,1) for q in ray]+[np.clip(g*1.18*q+V(.05,.03,0),0,1) for q in ray],[1]*(1+2*n),[[0,j+1,j+2] for j in range(n-1)]+[q for j in range(n-1) for q in([j+1,j+1+n,j+2+n],[j+1,j+2+n,j+2])])
    c=V(.03,.045,.0);bloom(s,c,UP,.185,8,0xFFC4DA,None,1,.30,1.10,.80,sw=0,wide=.92);bloom(s,c+V(0,.02,0),UP,.125,7,0xFFE6F0,0xFFC83E,1,.62,1.06,.78,sw=0,wide=.95,turn=.4,heart=.34);return s.save('lily')
def reeds():
    """камыш: длинные листья ломаются к концу, бархатные початки на тонких стеблях"""
    s=S();rng=np.random.default_rng(64);ms=[]
    for k in range(13):
        a=k*2.39996+rng.uniform(-.3,.3);q=.30*np.sqrt((k+.5)/13);p=V(np.cos(a)*q,0,np.sin(a)*q);h=rng.uniform(.60,1.02);o=V(np.cos(a),0,np.sin(a));f=rng.uniform(.10,.30);g=(0x5E9A48,0x7FB457,0x4A8240)[k%3];ribbon(s,[p,p+o*f*.25+V(0,h*.55,0),p+o*f*.9+V(0,h*.92,0),p+o*(f*1.7)+V(0,h*.86,0)],[.026,.032,.022,.003],[hx(g,.68),hx(g,.95),hx(g,1.12),hx(g,1.22)],UP+o*.4,(0,.6),face=o+np.cross(o,UP)*(-.7,0,.7)[k%3])
    for k in range(4):
        a=k*1.7+.5;p=V(np.cos(a)*.13,0,np.sin(a)*.13);h=(1.04,.86,.96,.74)[k];l=V(np.cos(a)*.10,h,np.sin(a)*.10);twig(s,[p,p+l*1.12],[.010,.003],[hx(0x6E9A4C),hx(0x9AB45C)],sway=(0,.7));s.mesh([rod(RG,[p+l*u for u in(.76,.79,.96,1.0)],[.012,.034,.032,.010],[0x5A3620,0x7A4C2A,0x8E5C34],B,6,crease=60)],.1,sway=lambda v:.55)
    return s.save('reeds')
def bones():
    """косточки зверя: длинный череп с глазницами и зубами, рёбра дугой из земли, две мослатые кости"""
    import relics as RL
    s=S();C=RL.CB;ho=[ell((g*.074,.138,.045),(.036,.040,.046),RL.PIT,B,k=.008,sub=True) for g in(-1,1)]+[cone((g*.018,.080,.335),(g*.020,.105,.265),.014,.010,RL.PIT,B,k=.006,sub=True) for g in(-1,1)]
    ps=[ell((0,.125,-.05),(.098,.080,.100),0,B,k=.02),cone((0,.115,.04),(0,.062,.30),.070,.040,0,B,k=.03),ell((0,.060,.315),(.046,.032,.046),0,B,k=.02)]+[cone((g*.066,.165,-.02),(g*.084,.145,.09),.026,.016,0,B,k=.025) for g in(-1,1)]+[cone((g*.088,.085,.09),(g*.040,.058,.22),.020,.012,0,B,k=.02) for g in(-1,1)]+[cone((0,.185,-.08),(0,.135,-.17),.026,.014,0,B,k=.03)]+ho
    m=RL.sculpt(RG,ps,.0145,230,smooth=.005);RL.pour(m,lambda v,n:RL.bony(v,n,.01,.20,ho,C,.013));ms=[m]+[RL.plug((g*.069,.140,.047),(g,.35,.35),.033,.030,n=7) for g in(-1,1)]+[RL.plug((g*.018,.086,.300),(g*.35,.8,.6),.012,.030,up=(0,.6,-1),n=6) for g in(-1,1)]
    ms+=[RL.horn([V(g*x,.050,z),V(g*x*1.06,.022,z+.004),V(g*x*1.02,-.004,z+.010)],[.013,.011,.002],(0xD8C49A,0xFFF8E6),0,4,1) for g in(-1,1) for x,z in((.026,.310),(.036,.245),(.045,.185))]
    for k in range(4):
        z=-.24-.115*k;w=.20-.022*k;h=.215-.026*k;L=[V(.015,h*1.02,z+.015),V(.55*w,h*.98,z+.01),V(.94*w,h*.70,z+.005),V(1.02*w,.08,z),V(.80*w,-.02,z)]
        for g in(-1,1):
            if g<0 or k%2==0: ms.append(RL.rib([q*V(g,1,1) for q in(L if g<0 or k else L[:3])],[.016,.018,.017,.015,.010][:5 if g<0 or k else 3],.16,5,1))
        ms.append(RL.pour(RL.sculpt(RG,[ell((0,h*1.02,z+.015),(.030,.026,.034),0,B),cone((0,h,z+.01),(0,h+.055,z-.02),.014,.006,0,B,k=.01)],.013,40,smooth=.005),lambda v,n:RL.bony(v,n,.02,.28,(),C)))
    for p,q in((V(.26,.035,-.02),V(.44,.030,-.26)),(V(-.36,.03,.08),V(-.22,.032,.28))): ms+=RL.bone0(p,q,.021)
    s.mesh(ms,.55,sway=lambda v:1-KEEP,dist=.35);return s.save('bones')
ALL=dict(fern=(fern,),flowers=(flowers,0),flowers1=(flowers,1),flowers2=(flowers,2),mushrooms=(mushrooms,0),mushrooms1=(mushrooms,1),
    leaves=(litter,16,'leaves',(0xB87A42,0xC0984C,0x9A4C3C,0xCBA050),1.,(.17,.25),.80,4),deadleaves=(litter,14,'deadleaves',(0x6A4A34,0x7A5A3A,0x5A4A40,0x6E4444),1.,(.16,.23),.62,3300,.3),
    drybush=(drybush,),burntbush=(burntbush,),fireflower=(fireflower,),rose=(rose,),glowshroom=(glowshroom,),icecrystal=(icecrystal,),lily=(lily,),reeds=(reeds,),bones=(bones,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(one,n)) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
