"""Логова разбойников: у каждой земли свой стан. Рыжий лес — ёлка вперемешку с берёзой, каменоломня — доски, ржавые рельсы и сланец,
перевал — лежачие брёвна под снегом и бивни, пустыня — бамбук, лоскуты и маски гоблинов. Звено ограды 1.3 м длиной, наружу смотрит +z.
camps.py [имена] собирает только нужное."""
import sys
from facets import chip,ember
from concurrent.futures import ProcessPoolExecutor
from village import *
from gates import icicle
from road import coffin
from tombs import wax
import props as PR
from courts import skull,ribs,bonerod
from props import bark,cut,hx,AUT
from fur import hue
BARK=(0x5E4433,0x6E503B,0x523A2E,0x7A5A42);HEW=(0xE2BE86,0xD2A66C,0xF0D3A0);BIRCH=0xE9E2D4;ROP=0xD2B988;GREY=(0x7E7F86,0x6E7078,0x8E8E90,0x646670);RUST=(0x8A5038,0x744030,0x9C5E40)
SLT=(0x5F7084,0x74869A,0x536376,0x8495A6);REED=(0xC9A85A,0xB8964A,0xD8BC72,0xA99A52);TEAL,SAFF,CRIM,PLUM,SAND=0x1F8E92,0xE8A02E,0xC23A34,0x6E3E7E,0xEAD9AE
lit_=lambda m,e=.9:(m.em.__setitem__(slice(None),e),m)[1]
def tip(rng,p,d,r,L,cols=HEW):
    """затёсанный топором конец: четыре-пять неровных граней, верхушка чуть сбита"""
    d=unit(d);n=int(rng.integers(5,7));m=rod(RG,[p-d*.01,p+d*L*.62+V(rng.uniform(-.02,.02),0,rng.uniform(-.02,.02)),p+d*L],[r*1.0,r*.50,.018],[cols[0],cols[2]],B,n,crease=6);nn=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    m.fc=np.clip(m.fc*(.84+.26*np.abs(np.sin(np.arctan2(nn[:,2],nn[:,0])*1.5+rng.random()*6)))[:,None],0,1);return m
def pale(rng,x,z,h,r,birch=False,lean=.05,L=None,flat=False):
    """кол: кора полосами, у берёзы чёрные чёрточки, сверху затёс или спил"""
    a,b=rng.uniform(-lean,lean,2);A,T=V(x,-.08,z),V(x+a,h,z+b);d=unit(T-A);M_=(A+T)/2+V(rng.uniform(-.02,.02),0,rng.uniform(-.015,.015));c=BIRCH if birch else BARK[int(rng.integers(4))];o=[bark(rod(RG,[A,M_,T],[r*1.06,r,r*.94],[tuple_mix(c,.92),c],B,8,crease=20),rng,d,.07 if birch else .20,9)]
    if birch:
        for k in range(5): q=rng.uniform(0,6.28);y=rng.uniform(.15,.92);p=A+(T-A)*y+V(np.cos(q),0,np.sin(q))*r*.93;o.append(slat(tuple(p),(rng.uniform(.03,.055),.011,.012),0x3A3434,turn(90-np.degrees(q),0,rng.uniform(-8,8))))
    return o+(cut(T,T+d,r*.92,rng)[:3] if flat else [tip(rng,T,d,r*.94,L or r*rng.uniform(1.9,2.7))])
def lash(rng,xs,y,z,r,back=-.10,col=ROP):
    """обвязка: у каждого кола своя петля, она стягивает кол с поперечиной"""
    o=[]
    for x in xs:
        t=rng.uniform(-.05,.05);w=r+.012;P=[V(x-w,y-t,z),V(x-w*.6,y-t*.5,z+w*.85),V(x+w*.6,y+t*.5,z+w*.85),V(x+w,y+t,z),V(x+w*.7,y,back-.055),V(x-w*.7,y,back-.055),V(x-w,y-t,z)];o.append(rod(RG,P,[.022]*7,tuple_mix(col,rng.uniform(.88,1.08)),B,4,crease=40))
    return o
def tufts(s,rng,n,z=(.10,.26),cols=(0x6A9440,0x84A84A,0x587A36),L=(.16,.30),x=.66):
    for _ in range(n):
        p=V(rng.uniform(-x,x),0,rng.choice([-1,1])*rng.uniform(*z));l=rng.uniform(*L);s.leaf(p,V(rng.uniform(-.4,.4),1,rng.uniform(-.4,.4)),V(0,0,1),l,.030,hx(cols[int(rng.integers(len(cols)))],rng.uniform(.8,1.1)),V(0,1,0)+V(0,0,np.sign(p[2]))*.4,.25)
def disk(c,R0,nrm,cols,rim,boss,k=6,seed=0):
    """круглый щит из досок: c центр, nrm куда смотрит"""
    rng=np.random.default_rng(seed);N=unit(V(*nrm));X=unit(np.cross(V(0,1,0),N));Y=np.cross(N,X);a0=rng.uniform(-.3,.3);X,Y=X*np.cos(a0)+Y*np.sin(a0),Y*np.cos(a0)-X*np.sin(a0);c=V(*c);pt=lambda x,y,h:c+X*x+Y*y+N*h;o=[];w=2*R0/k
    for i in range(k):
        x0=-R0+w*i+.004;x1=x0+w-.008;y=lambda x:np.sqrt(max(.0009,R0*R0*.96-x*x));a,d=y(x0),y(x1);v=np.array([pt(x0,-a,.03),pt(x1,-d,.03),pt(x1,d,.03),pt(x0,a,.03),pt(x0,-a,0),pt(x1,-d,0),pt(x1,d,0),pt(x0,a,0)]);o.append(solid(RG,v,[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],[tuple_mix(cols[i%len(cols)],rng.uniform(.9,1.08))]*2+[0x4A3628]*2,B,0,12))
    a=np.linspace(0,2*np.pi,15);o.append(rod(RG,[pt(np.cos(q)*R0,np.sin(q)*R0,.018) for q in a],[.028]*15,rim,B,4,crease=30));q=np.arange(9)*2*np.pi/9;o.append(loft(RG,[np.array([pt(np.cos(t)*r,np.sin(t)*r,h) for t in q]) for r,h in((.32*R0,.03),(.30*R0,.07),(.10*R0,.11))],[boss,tuple_mix(boss,1.12)],B,crease=24));return o,pt
# ---------- Ограды ----------
def forest(i):
    """ёлка вперемешку с берёзой, верёвка змейкой, трава и палая листва у корней. 1 — щит и застрявшие стрелы, 2 — рогатка наружу и рога"""
    s=S();rng=np.random.default_rng(1700+i);ms=[];n=6;xs=np.linspace(-.55,.55,n);bi=((1,),(4,),(0,3))[i]
    rr=[]
    for k,x in enumerate(xs): r=rng.uniform(.096,.130);rr.append(r);ms+=pale(rng,x+rng.uniform(-.02,.02),rng.uniform(-.03,.03),rng.uniform(1.18,1.62)*(1 if k!=(3,2,5)[i] else .82),r*(.86 if k in bi else 1),k in bi,.045,flat=k==(3,2,5)[i])
    for y in(.46,1.02): ms.append(bark(rod(RG,[V(-.70,y+rng.uniform(-.04,.04),-.165),V(.70,y+rng.uniform(-.04,.04),-.165)],[.055,.050],BARK[2],B,6),rng,V(1,0,0),.16,7));ms+=lash(rng,xs[(0 if y<1 else 1)::2],y,0,.122,-.165)
    if i==1:
        d,pt=disk((.06,.98,.155),.30,(.12,.18,1),(0x8E2E22,0x8E2E22,0x3A2A2A),0x4A505E,0xB4BECB,seed=3);ms+=d
        for x,y,a in((-.34,1.12,.3),(.40,.72,-.25),(-.42,.70,-.1)): p=V(x,y,.10);e=p+unit(V(a,.55,1.))*.42;ms+=[rod(RG,[p,e],[.011,.011],0xB08A54,B,4),slat(tuple(e),(.034,.004,.05),0xE8E0CC,turn(np.degrees(np.arctan2(a,1.)),-29)),slat(tuple(e),(.004,.034,.05),RED,turn(np.degrees(np.arctan2(a,1.)),-29))]
    if i==2:
        for x in(-.40,.02,.42): p=V(x,.28,.02);d=unit(V(rng.uniform(-.12,.12),.62,.86));ms+=[bark(rod(RG,[p,p+d*.72],[.058,.050],BARK[3],B,6,crease=20),rng,d,.18,7),tip(rng,p+d*.72,d,.050,.17)]
        ms+=skull((.02,1.20,.13),1.05,0,horns=0)
        from relics import horn;AN=(0x7A6040,0xB8986A,0xEFE0BE)
        for g in(-1,1): b=V(.02+g*.07,1.34,.12);ms+=[horn([b,b+V(g*.17,.10,0),b+V(g*.26,.30,.02),b+V(g*.21,.48,.04)],[.030,.026,.018,.002],AN,.6,5,3),horn([b+V(g*.21,.17,.01),b+V(g*.33,.25,.04),b+V(g*.38,.38,.06)],[.020,.015,.002],AN[1:],0,5,2)]
    s.mesh(ms,.62,moss=(0x6E8C3C,.70,1.8),dist=.5);tufts(s,rng,16)
    for k in range(9): a=rng.uniform(0,6.28);s.leaf(V(rng.uniform(-.62,.62),.03,rng.choice([-1,1])*rng.uniform(.14,.34)),V(np.cos(a),.12,np.sin(a)),V(0,1,0),.17,.06,hx(AUT[0][k%3],rng.uniform(.8,1.1)),V(0,1,0),0)
    return s.save(f'palisade{i}')
RED=0xC23A2C
def scrap(i):
    """каменоломня: цоколь из сланца, серые доски разной длины, ржавый рельс и железные заплаты. 1 — колесо вагонетки, 2 — арматура наружу"""
    s=S();rng=np.random.default_rng(1720+i);ms=[];x=-.66
    while x<.60: w=rng.uniform(.30,.44);w=min(w,.67-x);ms.append(PR.block(rng,(x+w/2,.17+rng.uniform(-.02,.03),rng.uniform(-.02,.02)),(w/2-.008,.20+rng.uniform(-.02,.03),.19),SLT[int(rng.integers(4))],.035,.6,turn(rng.uniform(-3,3)),True));x+=w
    x=-.62;k=0
    while x<.62:
        w=rng.uniform(.085,.125);h=rng.uniform(.92,1.46)*(1 if k%4!=2 else .8);t=rng.uniform(-3.5,3.5);r=turn(rng.uniform(-3,3),0,t);c=GREY[int(rng.integers(4))] if rng.random()<.8 else 0x9A7A58;zz=.045*(1 if k%2 else -1);C=(x+w,.30+h/2,zz)
        sl=rng.uniform(-.09,.09);v=np.array([[sx*w,sy*h/2+(sl*sx if sy>0 else 0),sz*.034] for sy in(-1,1) for sz in(-1,1) for sx in(-1,1)]);F=[[4,5,7],[4,7,6],[2,3,7],[2,7,6],[0,5,1],[0,4,5],[1,5,7],[1,7,3],[0,2,6],[0,6,4]];m=solid(RG,v,F,[0xC9BCA6]*2+[c]*2+[c]*2+[tuple_mix(c,.72)]*4,B,0,8);m.v=r.apply(m.v)+V(*C);ms.append(m)
        if rng.random()<.6: ms.append(slat((x+w+rng.uniform(-.03,.03),.45+h*rng.uniform(.2,.6),zz+.03*(1 if k%2 else -1)*1.0),(.010,rng.uniform(.08,.16),.004),tuple_mix(c,.62),turn(0,0,t)))
        x+=w*1.92;k+=1
    for y,z in((.62,.098),(.62,-.098),(1.02,.098),(1.02,-.098)):
        if y>1 and z>0 and i==1: continue
        ms.append(slat((0,y+rng.uniform(-.02,.02),z),(.69,.034,.022),RUST[int(rng.integers(3))],turn(0,0,rng.uniform(-2,2))));ms.append(slat((0,y+.036,z),(.69,.010,.036),tuple_mix(RUST[2],1.05),turn()))
        for xx in(-.46,0,.46): ms.append(rock(RG,V(xx+rng.uniform(-.04,.04),y,z+.024*np.sign(z)),(.026,.026,.018),0xC6A890,B,int(rng.integers(1e6)),j=.02,sub=0))
    pl=((-.30,.96),(.30,.80),(.10,1.0))[i];ms.append(slat((pl[0],pl[1],.128),(.20,.17,.012),0x4E5664,turn(0,0,rng.uniform(-9,9))));ms+=[rock(RG,V(pl[0]+a*.15,pl[1]+b*.12,.146),(.022,.022,.014),0xB0B8C4,B,int(rng.integers(1e6)),j=.02,sub=0) for a in(-1,1) for b in(-1,1)]
    if i==0: p=V(.34,.0,.30);ms+=[rod(RG,[p,V(.40,.98,.12)],[.024,.020],0x8A6242,B,5),rod(RG,[V(.16,.90,.17),V(.40,1.0,.12),V(.62,.92,.13)],[.006,.034,.006],0x8D97A6,B,4,crease=15)]
    if i==1: ms+=wheel(V(-.22,1.02,.20),.30,V(.10,.12,1),col=0x59606E,rim=RUST[1],w=.035,n=14,spokes=3)
    if i==2:
        for k,xx in enumerate((-.50,-.18,.16,.50)): p=V(xx,.36,.12);d=unit(V(rng.uniform(-.2,.2),rng.uniform(.45,.8),1));ms.append(rod(RG,[p,p+d*.40,p+d*.62],[.026,.024,.002],[RUST[k%3],0xB0B8C4],B,5,crease=16))
    for k in range(4): z=rng.choice([-1,1])*rng.uniform(.26,.36);ms.append(rock(RG,V(rng.uniform(-.55,.55),.04,z),np.array([.11,.07,.09])*rng.uniform(.7,1.2),SLT[k],B,int(rng.integers(1e6)),turn(k*50),j=.14,sub=0))
    s.mesh(ms,.62,moss=(0x7A9A48,.90,3.),dist=.5);tufts(s,rng,8,(.22,.36));return s.save(f'scrapwall{i}')
SNOW1,SNOW2=0xF2F7FC,0xBCD3EA
def drift(rng,ms,x,y,z,hx_,hy,hz,seed=None): ms.append(rock(RG,V(x,y,z),(hx_,hy,hz),SNOW1,B,int(rng.integers(1e6)) if seed is None else seed,turn(rng.uniform(-8,8)),j=.06,bev=.85,sub=1))
def snowcap(rng,a,b,r,th=.07,n=13):
    """снег на лежачем бревне: наплыв с округлыми концами, край то свисает, то подтаял, снизу голубая тень"""
    a,b=V(*a),V(*b);ph=rng.random(5)*6;q=np.linspace(-1,1,7);rows=[]
    for i in range(n):
        t=i/(n-1);c=a+(b-a)*t;e=np.sin(np.pi*min(.5,t*3.5,(1-t)*3.5))**.5;k=(1+.30*np.sin(t*8+ph[0])+.16*np.sin(t*17+ph[1]))*e;L,R_=1.30+.38*np.sin(t*11+ph[2]),1.30+.38*np.sin(t*9+ph[3])
        rows.append([c+V((t-.5)*.05*(1-abs(z)),np.cos(u)*r+th*k*max(0,1-abs(z)**2.2)+.012,np.sin(u)*(r+.030*e*np.sin(np.pi*min(1,abs(z)*1.05)))) for z in q for u in(z*(L if z<0 else R_),)])
    v=np.array(rows).reshape(-1,3);w=len(q);f=[];c=[]
    for i in range(n-1):
        for j in range(w-1): o=i*w+j;f+=[[o,o+1,o+w+1],[o,o+w+1,o+w]];c+=[hexc((SNOW2,0xDCE9F5,SNOW1,SNOW1,0xDCE9F5,SNOW2)[j])]*2
    f=np.array(f);cc=v[f].mean(1);out=cc-(a+b)/2;out[:,0]=0;nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(nn*out).sum(1)<0;f[bad]=f[bad][:,::-1];return M(v,f,np.array(c),wrow(RG,len(v),B),None,75)
def tusk(p,d,up,L,r,seg=7,col=(0xD9C7A2,0xF3E8CF)):
    """бивень: дуга с тёмным корнем"""
    p=V(*p);d=unit(V(*d));up=unit(V(*up));P=[];q=p.copy();a=0
    for k in range(seg): P.append(q.copy());q=q+(d*np.cos(a)+up*np.sin(a))*L/(seg-1);a+=1.75/(seg-1)
    return rod(RG,P,list(r*np.linspace(1,.08,seg)**.8),[tuple_mix(0x9A8264,1.)]+[col[1 if k>1 else 0] for k in range(seg-2)],B,6,crease=30)
def north(i):
    """перевал: лежачие брёвна между столбами, снег сверху и сугроб снаружи, сосульки. 1 — два расписных щита, 2 — бивни наружу"""
    s=S();rng=np.random.default_rng(1740+i);ms=[];D=(0x5A4436,0x4C3A30,0x66503E);y=.10
    for sx in(-.62,.62): r=.105;t=V(sx,1.32+rng.uniform(-.04,.10),0);ms+=[bark(rod(RG,[V(sx,-.08,0),t],[r*1.1,r],D[1],B,8,crease=20),rng,V(0,1,0),.18,9),bark(rod(RG,[t,t+V(0,.05,0),t+V(0,.09,0),t+V(0,.24,0)],[r,r*.62,r*1.05,.02],[0xB23A2C,D[2],0xC9955E],B,7,crease=14),rng,V(0,1,0),.08,7),rod(RG,[t+V(0,.135,0),t+V(0,.155,0),t+V(.01,.215,0),t+V(.015,.262,0)],[r*.80,r*.84,r*.44,.004],[SNOW2,SNOW1],B,7,crease=60)]
    k=0
    while y<1.10: r=rng.uniform(.115,.145);y+=r;ms.append(bark(rod(RG,[V(-.68,y+rng.uniform(-.015,.015),rng.uniform(-.02,.02)),V(.68,y+rng.uniform(-.015,.015),rng.uniform(-.02,.02))],[r,r*rng.uniform(.9,1.05)],D[k%3],B,8,crease=20),rng,V(1,0,0),.20,9));y+=r*.92;k+=1
    ms.append(snowcap(rng,(-.67,y-.13,0),(.67,y-.13,0),.13,.105))
    for sg,m in((1,4),(-1,3)):
        for q in range(m): x=-.52+1.04*(q+.5)/m+rng.uniform(-.08,.08);drift(rng,ms,x,.03,sg*.22,.22,.10+.05*rng.random(),.16)
    for x,sg in((-.34,1),(-.22,1),(.12,1),(.24,-1),(-.10,-1),(.40,1)): ms.append(icicle((x,y-.16,sg*.145),rng.uniform(.12,.26),.028))
    if i==1:
        for x,yy,R0,c,sd in((-.27,.72,.27,(0x2E6EA8,0x2E6EA8,0xE8EDF2),1),(.30,.66,.25,(0xE8EDF2,0xC2402E,0xC2402E),2)): d,_=disk((x,yy,.17),R0,(0,.25,1),c,0x6A7484,0xD8A64A,seed=sd);ms+=d
    if i==2:
        for x in(-.36,.0,.36): ms.append(tusk((x+rng.uniform(-.04,.04),.34,.10),(rng.uniform(-.12,.12),.10,1),(0,1,0),rng.uniform(.80,1.0),.066));ms.append(rod(RG,[V(x+.085*np.cos(q),.36+.085*np.sin(q),.17) for q in np.linspace(0,2*np.pi,8)],[.020]*8,ROP,B,4))
    s.mesh(ms,.55,dist=.5);return s.save(f'icewood{i}')
def cane(rng,a,b,r,col=None,knots=True):
    """бамбук: светлое колено, тёмный поясок, сверху косой срез"""
    a,b=V(*a),V(*b);L=np.linalg.norm(b-a);d=(b-a)/L;c=REED[int(rng.integers(4))] if col is None else col;P=[a];R_=[r];C=[];y=0
    while True:
        h=rng.uniform(.30,.44);y+=h
        if y>L-.10 or not knots: break
        for e,k,q in((-.014,1.,c),(.014,1.16,0x8A6A34)): P.append(a+d*(y+e));R_.append(r*k);C.append(tuple_mix(q,rng.uniform(.92,1.10)))
    P.append(b);R_.append(r*.94);C.append(c);return [rod(RG,P,R_,C,B,5,crease=40),rod(RG,[b,b+d*.004],[r*.62,r*.60],0x5E4424,B,5,crease=5)]
def mask(rng,c,k,cols=(0x7FA63A,0x5E8230),yaw=0,pitch=0):
    """маска гоблина на доске: уши врозь, жёлтые глаза, кривая ухмылка"""
    r=turn(yaw,pitch);q=lambda x,y,z:r.apply(V(x,y,z)*k)+V(*c);o=[]
    out=[(-.17,.20),(0,.25),(.17,.20),(.23,.08),(.20,-.10),(.09,-.25),(0,-.28),(-.09,-.25),(-.20,-.10),(-.23,.08)];v=np.array([q(x,y,0) for x,y in out]+[q(x*.9,y*.9,.055) for x,y in out]+[q(0,0,.075)]);n=len(out);f=[];cc=[]
    for a in range(n): b=(a+1)%n;f+=[[a,b,n+b],[a,n+b,n+a],[n+a,n+b,2*n]];cc+=[cols[1]]*2+[cols[0]]
    f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);z=r.apply(V(0,0,1));bad=((v[f].mean(1)-q(0,0,-.1))*nn).sum(1)<0;f[bad]=f[bad][:,::-1];o.append(solid(RG,v,[list(t) for t in f],cc,B,0,14))
    for g in(-1,1):
        ea=np.array([q(g*.20,.13,.02),q(g*.50,.24,-.01),q(g*.22,-.02,.02),q(g*.24,.08,.06)]);t=[[0,1,3],[1,2,3],[0,2,1]];t=t if g>0 else [x[::-1] for x in t];ff=np.array(t);ce=ea.mean(0);w=np.cross(ea[ff[:,1]]-ea[ff[:,0]],ea[ff[:,2]]-ea[ff[:,0]]);bad=((ea[ff].mean(1)-ce)*w).sum(1)<0;ff[bad]=ff[bad][:,::-1];o.append(solid(RG,ea,[list(x) for x in ff],cols[0],B,0,10))
        e=rock(RG,q(g*.085,.075,.070),(.058*k,.048*k,.030*k),0xFFD23A,B,3,r,j=.02,sub=1);o.append(e);o.append(rock(RG,q(g*.080,.070,.098),(.016*k,.034*k,.012*k),0x1E1A16,B,4,r,j=.02,sub=0));o.append(slat(tuple(q(g*.090,.140,.075)),(.080*k,.018*k,.020*k),0x3E5A24,r*turn(0,0,g*18)))
    o.append(rod(RG,[q(0,.05,.06),q(0,-.02,.15),q(0,-.06,.16)],[.022*k,.034*k,.012*k],cols[1],B,5));o.append(rod(RG,[q(-.13,-.10,.055),q(-.05,-.145,.065),q(.05,-.145,.065),q(.14,-.085,.055)],[.012*k,.022*k,.022*k,.012*k],0x3A1A1A,B,4))
    for x,y,h in((-.075,-.120,.05),(-.02,-.13,.035),(.045,-.130,.055),(.10,-.10,.035)): o.append(rod(RG,[q(x,y+.012,.072),q(x+.004,y-h,.080)],[.015*k,.002],0xF6EED8,B,4))
    return o
def rag(rng,x0,x1,y0,y1,z,cols,bow=.05,n=6,m=5,fr=True):
    """лоскутное полотнище на верёвке: полосы, заплатки, бахрома"""
    ph=rng.random(2)*6;P=lambda u,v:V(x0+(x1-x0)*u,y1-(y1-y0)*v-.045*np.sin(np.pi*u)*(1-v),z+bow*np.sin(np.pi*u)*(.4+.6*v)+.018*np.sin(u*9+ph[0]+v*2));out=lambda p:V(0,0,1);o=[cloth(P,n,m,lambda u,v:cols[int(u*len(cols)*.999)],.62,shade=lambda u,v:1.08-.22*v+.10*np.sin(u*11+ph[1]),out=out)]
    o.append(patch(P,rng.uniform(.25,.75),rng.uniform(.3,.6),.16,.18,PLUM if cols[0]!=PLUM else SAFF,rng.uniform(-14,14),.014,out))
    if fr: o.append(fringe(P,7,lambda i:cols[i%len(cols)],.10,trim=SAND))
    return o
def goblin(i):
    """пустыня: бамбук вразнобой и лоскутные полотнища. 1 — маска, 2 — череп на шесте и терновые побеги"""
    from briar import whip
    s=S();rng=np.random.default_rng(1760+i);ms=[];xs=np.linspace(-.60,.60,8)
    for k,x in enumerate(xs): h=rng.uniform(1.15,1.95)*(1. if k%3 else .85);ms+=cane(rng,(x,-.08,rng.uniform(-.03,.03)),(x+rng.uniform(-.08,.08),h,rng.uniform(-.07,.07)),rng.uniform(.042,.058))
    for y in(.34,1.02): ms+=cane(rng,(-.70,y+rng.uniform(-.03,.03),-.085),(.70,y+rng.uniform(-.03,.03),-.085),.036,knots=False);ms+=lash(rng,xs[(1 if y>1 else 0)::2],y,0,.062,-.085,0xB23A33 if y>1 else ROP)
    P=((TEAL,SAND),(SAFF,CRIM),(CRIM,SAND,TEAL))[i];ms+=rag(rng,-.60,.10,.34,1.06,.085,P);ms+=rag(rng,.10,.62,.42,1.00,-.125,((SAFF,),(TEAL,SAND),(PLUM,SAFF))[i],-.05,5,4)
    if i==1: ms+=mask(rng,(.22,.92,.15),1.05,yaw=4,pitch=-14)
    if i==2:
        ms+=skull((.36,1.62,.06),1.15,8,horns=2);whip(rng,ms,[(-.55,-.12,.20),(-.40,.26,.36),(-.05,.34,.40),(.22,.12,.34),(.34,-.12,.30)],[.065,.060,.055,.045,.03],12,2,.9,6)
    if i==0: q=np.arange(9)*2*np.pi/9;rg=lambda y,r:np.c_[.44+np.cos(q)*r,np.full(9,y),.26+np.sin(q)*r];ms.append(loft(RG,[rg(0,.08),rg(.12,.145),rg(.25,.12),rg(.31,.06),rg(.35,.085),rg(.352,.055)],[0xB8683E,0xC67A4A,TEAL,0xC67A4A,0x4A2E20],B,crease=30))
    for x in(-.38,.30): ms.append(rod(RG,[V(x,1.30,.02),V(x+.02,1.12,.05)],[.006,.006],ROP,B,3));ms.append(rock(RG,V(x+.02,1.07,.05),(.030,.045,.030),0xE8B23A,B,7,j=.02,sub=0))
    s.mesh(ms,.58,moss=(0xE8CF9A,.93,3.),dist=.45);return s.save(f'ragwall{i}')
# ---------- Вышки: 2.3 м до помоста, лаз смотрит на −z ----------
def floor_(rng,ms,H0,hw,cols,n=7,rag_=.06):
    for k in range(n): w=2*hw/n;ms.append(slat((-hw+w*(k+.5),H0+rng.uniform(-.012,.012),rng.uniform(-rag_,rag_)),(w*.47,.040,hw),tuple_mix(cols[k%len(cols)],rng.uniform(.88,1.12)),turn(rng.uniform(-1.5,1.5))))
def ladder(rng,ms,H0,z0,z1,col,x=0,w=.19):
    for sg in(-1,1): ms.append(rod(RG,[V(x+sg*w,-.05,z0),V(x+sg*w,H0+.16,z1)],[.036,.032],col,B,5))
    for k in range(7): u=(k+.6)/7.4;ms.append(rod(RG,[V(x-w-.04,H0*u,z0+(z1-z0)*u),V(x+w+.04,H0*u+rng.uniform(-.02,.02),z0+(z1-z0)*u)],[.026,.026],tuple_mix(col,rng.uniform(1.05,1.3)),B,5))
def flagon(ms,p,cols,L=.62,w=.14): ms.append(feather(RG,V(*p),V(1,-.05,.2),V(0,1,0),L,w,cols,B,seg=3,tip=.1,prof=[1,.9,.6,.2]))
def tower0():
    """лес: помост на обхватном дубовом пне с корнями, плетёные перила, крыша из дранки под мхом и палой листвой, рога"""
    s=S();rng=np.random.default_rng(1800);ms=[];H0=2.25;n=11;a=np.arange(n)*2*np.pi/n;w=1+.10*np.sin(a*3+1)+.05*np.sin(a*5);rg=lambda y,r,k=1.:np.c_[np.cos(a)*r*(1+(w-1)*k),np.full(n,y),np.sin(a)*r*(1+(w-1)*k)]
    t=bark(loft(RG,[rg(-.08,.80,2.4),rg(.12,.62,1.8),rg(.45,.50,1.2),rg(1.15,.45),rg(1.8,.47),rg(H0-.03,.52)],[0x4E3A2E,0x5E4433,0x6E503B,0x5E4433,0x6E503B],B,crease=22),rng,V(0,1,0),.22,17);ms.append(t)
    for k in range(6): q=k*1.047+.4;d=V(np.cos(q),0,np.sin(q));ms.append(bark(rod(RG,[d*.42+V(0,.42,0),d*.70+V(0,.14,0),d*1.02+V(d[2]*.12,-.06,-d[0]*.12)],[.16,.12,.03],[0x5E4433,0x4E3A2E],B,6,crease=24),rng,d,.18,9))
    ms.append(rock(RG,V(.10,1.0,.455),(.13,.20,.05),0x241A18,B,4,j=.10,bev=.9));ms.append(rod(RG,[V(.10+.15*np.cos(q),1.0+.22*np.sin(q),.45) for q in np.linspace(0,2*np.pi,10)],[.035]*10,0x7A5A42,B,5))      # дупло
    for k in range(4): q=k*np.pi/2+np.pi/4;d=V(np.cos(q),0,np.sin(q));ms.append(bark(rod(RG,[d*.42+V(0,1.55,0),d*1.10+V(0,H0-.06,0)],[.060,.052],BARK[3],B,6,crease=24),rng,d,.18,7))
    floor_(rng,ms,H0,.94,(0x9A6E48,0x86603F,0xAE7E54,0x7A5638),8)
    C=[(sx*.80,sz*.80) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k,(x,z) in enumerate(C): c=BIRCH if k in(1,3) else BARK[1];ms+=pale(rng,x,z,1.0,.058,k in(1,3),.02,flat=True)[:1];ms[-1].v[:,1]=(ms[-1].v[:,1]+.08)*1.62+H0-.10
    for k in range(4):        # плетень вместо борта, спереди лаз
        A,Z=V(C[k][0],0,C[k][1]),V(C[(k+1)%4][0],0,C[(k+1)%4][1]);o=unit(np.cross(Z-A,V(0,1,0)))
        spans=((.0,.26),(.74,1.)) if k==0 else ((.0,1.),)
        for u0,u1 in spans:
            m=max(2,round((u1-u0)*6))
            for j in range(m+1): p=A+(Z-A)*(u0+(u1-u0)*j/m);ms.append(rod(RG,[p+V(0,H0,0),p+V(0,H0+.56+rng.uniform(-.03,.05),0)],[.020,.016],0x6E503B,B,4))
            for r_ in range(4): y=H0+.12+.125*r_;ms.append(rod(RG,[A+(Z-A)*(u0+(u1-u0)*j/m)+o*.028*(-1)**(j+r_)+V(0,y,0) for j in range(m+1)],[.030]*(m+1),(0x9A7044,0xB4875A,0x86603F)[r_%3],B,4,crease=40))
    top=V(0,H0+2.16,0);ca=[V(sx*1.12,H0+1.40,sz*1.12) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4): a_,b_=ca[k],ca[(k+1)%4];P=plane(top-(b_-a_)*.03,top+(b_-a_)*.03,b_,a_,bend=.05);ms+=[deck(P,0x3E2A20,3,3,.06),tiles(rng,P,5,6,(0x7A5638,0x6B4A34,0x8E6A48,0x5E4433),'shake',lap=1.4,skew=4,odd=(0x7E9A42,.16))]
    for c in ca: ms.append(rod(RG,[top+V(0,.04,0),(top+c)/2+V(0,.01,0),c+V(0,.03,0)],[.055,.048,.042],0x5E4433,B,5))
    ms.append(rod(RG,[top-V(0,.1,0),top+V(0,.52,0)],[.045,.02],BARK[1],B,6));flagon(ms,top+V(0,.47,0),[RED,0x8E2420])
    ms+=skull((0,H0+1.36,-1.16),1.25,180)
    for g in(-1,1): b=V(g*.09,H0+1.52,-1.12);ms+=[rod(RG,[b,b+V(g*.20,.10,0),b+V(g*.30,.36,-.03),b+V(g*.24,.56,-.04)],[.030,.026,.018,.003],0xC9B08A,B,5),rod(RG,[b+V(g*.25,.22,-.01),b+V(g*.42,.34,-.06)],[.018,.002],0xC9B08A,B,4)]
    ladder(rng,ms,H0,-1.50,-.96,0x7A5638);ms+=lampon(.98,H0+1.12,-.98,1.7)
    s.mesh(ms,.58,moss=(0x6E8C3C,.93,2.6),dist=.7)
    for x,n_,_ in PR.upper(t,rng,18,.10): s.leaf(x,V(rng.normal(),.6,rng.normal()),n_,.15,.05,hx((0x6A9440,0x84A84A,0x587A36)[int(rng.integers(3))]),n_+V(0,.4,0),0)
    for k in range(34):      # листва, нападавшая на крышу
        q=ca[k%4];e=ca[(k+1)%4];u,v=rng.random(),rng.random()**.7;p=top*(1-v)+(q*(1-u)+e*u)*v+V(0,.075,0);n_=unit(np.cross(e-top,q-top));n_=n_ if n_[1]>0 else -n_;a_=rng.uniform(0,6.28);s.leaf(p,V(np.cos(a_),-.2,np.sin(a_)),n_,.19,.065,hx(AUT[0][k%3],rng.uniform(.8,1.1)),n_,0)
    return half(s).save('tower0')
def tower3():
    """каменоломня: строительные леса на сланцевых тумбах, сланцевая крыша с латкой, стрела с бадьёй и рында"""
    s=S();rng=np.random.default_rng(1810);ms=[];H0=2.30;c0=(0x6E6A6C,0x5E5C62,0x7E7A78);C=((-1,-1),(1,-1),(1,1),(-1,1));P=lambda c,y,k:V(c[0]*k,y,c[1]*k)
    for c in C:
        for j in range(3): ms.append(PR.block(rng,(c[0]*.86,.10+.19*j,c[1]*.86),(.235-.03*j,.10,.235-.03*j),SLT[int(rng.integers(4))],.03,.6,turn(rng.uniform(-9,9)),True))
        ms.append(slat((c[0]*.755,(H0+1.72)/2+.24,c[1]*.755),(.075,(H0+1.24)/2,.075),c0[1],turn(0,c[1]*-1.6,c[0]*1.6)))
    for k in range(4):
        a_,b_=C[k],C[(k+1)%4]
        for q,w in(((a_,b_),0),((b_,a_),1)): u,v=P(q[0],.75,.84),P(q[1],1.95,.80);d=v-u;m=(u+v)/2;ms.append(rod(RG,[u,v],[.042,.042],RUST[(k+w)%3],B,4,crease=20))
        m=(P(a_,1.35,.84)+P(b_,1.35,.84))/2;ms.append(rock(RG,m,(.075,.075,.075),0x9AA4B2,B,k,j=.03,sub=0));ms.append(rod(RG,[P(a_,H0+.60,.78),P(b_,H0+.60,.78)],[.036,.036],RUST[2],B,5))
    floor_(rng,ms,H0,.96,c0,7)
    for sg in(-1,1): ms.append(slat((0,H0-.09,sg*.74),(.99,.065,.065),c0[1],turn()))
    for f_ in range(4):
        q=turn(90*f_)
        for k in range(5):
            if f_==0 and k in(1,2,3): continue
            h=.27+rng.uniform(-.05,.06);ms.append(slat(tuple(q.apply(V(-.58+.29*k,H0+h,-.80))),(.125,h,.024),tuple_mix(GREY[int(rng.integers(4))] if k!=3 else 0x9A7A58,rng.uniform(.9,1.1)),q*turn(0,0,rng.uniform(-4,4))))
    ms.append(slat((.33,H0+.30,.832),(.24,.19,.012),0x4E5664,turn(0,0,7)));ms+=[rock(RG,V(.33+a*.19,H0+.30+b*.14,.85),(.024,.024,.014),0xB0B8C4,B,3,j=.02,sub=0) for a in(-1,1) for b in(-1,1)]
    top=V(0,H0+2.30,0);ca=[V(x*1.10,H0+1.56,z*1.10) for x,z in C]
    for k in range(4): a_,b_=ca[k],ca[(k+1)%4];Q_=plane(top-(b_-a_)*.05,top+(b_-a_)*.05,b_,a_,bend=.03);ms+=[deck(Q_,0x343C46,3,3,.06),tiles(rng,Q_,7,7,SLATE,'slab',lap=1.35,th=.03,tone=COOL,odd=(0xA8744A,.07),skew=3.5)]
    for c in ca: ms.append(rod(RG,[top+V(0,.03,0),(top+c)/2+V(0,.01,0),c+V(0,.03,0)],[.05,.045,.04],0x454E5A,B,5))
    n=unit(np.cross(ca[1]-ca[0],top-ca[0]));n=n if n[1]>0 else -n      # дыру в крыше забили досками
    for j in range(3): p=(top*.42+(ca[0]*.62+ca[1]*.38)*.58)+n*(.085+.012*j)+V(-.14+.15*j,.02*(j%2),0);r=R.align_vectors([n],[[0,1,0]])[0]*turn(-8+7*j);ms.append(slat(tuple(p),(.066,.014,.30),(0xA8845C,0x9A7A58,0xB89468)[j],r))
    A_=V(.40,H0+1.70,0);E_=V(1.72,H0+1.98,0);ms+=[rod(RG,[V(-.3,H0+1.50,0),A_,E_],[.055,.060,.045],0x7A5E48,B,6),rod(RG,[V(.70,H0+.62,0),V(1.24,H0+1.86,0)],[.04,.036],0x7A5E48,B,5),rod(RG,[E_-V(.04,.02,0),V(1.68,H0+.42,0)],[.014,.014],ROP,B,4)]+wheel(E_-V(.04,.07,0),.11,V(0,0,1),n=9,spokes=2,w=.03)
    q=np.arange(10)*2*np.pi/10;rg=lambda y,r:np.c_[1.68+np.cos(q)*r,np.full(10,H0+y),np.sin(q)*r];ms.append(loft(RG,[rg(-.02,.13),rg(.30,.18),rg(.302,.15),rg(.24,.14)],[0x7A5E48,IRN,0x3A3430],B,crease=30))
    ms+=[rod(RG,[V(1.68-.17,H0+.30,0),V(1.68,H0+.46,0),V(1.68+.17,H0+.30,0)],[.011]*3,IRN,B,4)]+[lit_(rock(RG,V(1.68+x,H0+.31,z),(.07,.07,.07),0xFFA22E,B,30+k,j=.16,sub=0),.6) for k,(x,z) in enumerate(((-.05,.04),(.06,.02),(0,-.07)))]
    bl=V(-.92,H0+1.12,-.92);q=np.arange(9)*2*np.pi/9;rg=lambda y,r:bl+np.c_[np.cos(q)*r,np.full(9,y),np.sin(q)*r];ms.append(loft(RG,[rg(-.13,.135),rg(-.10,.11),rg(.02,.085),rg(.09,.05),rg(.11,.01)],[0xB8862E,0xD8A64A,0xC8963A,0xB8862E],B,crease=30));ms.append(rod(RG,[bl+V(.06,.46,.06),bl+V(0,.10,0)],[.012,.012],IRN,B,4))
    ladder(rng,ms,H0,-1.52,-.98,0x7E7A78);ms.append(rod(RG,[top-V(0,.1,0),top+V(0,.50,0)],[.03,.018],RUST[1],B,5));flagon(ms,top+V(0,.46,0),[0xE0A02E,0x9A6420]);s.mesh(ms,.55,moss=(0x7A9A48,.95,3.),dist=.7);return half(s).save('tower3')
def tower4():
    """перевал: сруб на сваях, крутая крыша под толстым снегом, скрещённые коньки, шкура на перилах и рог"""
    s=S();rng=np.random.default_rng(1820);ms=[];H0=2.20;D=(0x5A4436,0x4C3A30,0x66503E);C=((-1,-1),(1,-1),(1,1),(-1,1))
    for c in C: a_,b_=V(c[0]*.90,-.08,c[1]*.90),V(c[0]*.72,H0+.02,c[1]*.72);ms.append(bark(rod(RG,[a_,b_],[.125,.105],D[1],B,8,crease=20),rng,unit(b_-a_),.18,9));drift(rng,ms,c[0]*.92,.04,c[1]*.92,.30,.17,.28)
    for y,k in((.62,.86),(1.45,.78)):
        for j in range(4): a_,b_=C[j],C[(j+1)%4];d=(np.array(b_)-np.array(a_))*.12;ms.append(bark(rod(RG,[V(a_[0]*k-d[0],y+.05*(j%2),a_[1]*k-d[1]),V(b_[0]*k+d[0],y+.05*(j%2),b_[1]*k+d[1])],[.065,.060],D[j%3],B,7,crease=24),rng,V(1,0,0) if j%2==0 else V(0,0,1),.16,7))
    floor_(rng,ms,H0,.98,(0x8A6A50,0x745640,0x9A785A),7);g=logs(rng,.80,.80,H0+.02,3,.092,0x6E5442)
    ms+=[m for m in g if not(m.v[:,2].max()<-.60)]
    for sg in(-1,1):
        for k in range(3): y=H0+.02+.092+k*.092*1.82+.083;ms.append(rod(RG,[V(sg*.96,y,-.80),V(sg*.36,y,-.80)],[.092,.090],tuple_mix(0x6E5442,rng.uniform(.88,1.12)),B,7))
    for c in C: ms.append(rod(RG,[V(c[0]*.80,H0,c[1]*.80),V(c[0]*.76,H0+1.62,c[1]*.76)],[.070,.062],D[0],B,7,crease=24))
    y0,y1=H0+1.28,H0+2.46;x_=1.06
    for sg in(-1,1): P=plane((-x_,y1,0),(x_,y1,0),(x_,y0,sg*1.16),(-x_,y0,sg*1.16),bend=.12);ms+=[deck(P,0x3E2A20,3,3),tiles(rng,P,5,7,SHAKE,'shake',lap=1.4,skew=3),snow(rng,P,14,8,.21,bare=.14)]
    for sg in(-1,1):         # щипцы и скрещённые доски с завитком
        v=np.array([[sg*.86+d,y,z] for d in(-.03,.03) for y,z in((y0+.16,-.94),(y0+.16,.94),(y1-.06,0))]);ms.append(solid(RG,v,[[0,1,2],[3,5,4],[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]],0x745640,B,0,10))
        for g_ in(-1,1): ms.append(rod(RG,[V(sg*1.10,y0-.10,g_*1.20),V(sg*1.10,y1+.02,-g_*.02),V(sg*1.10,y1+.34,-g_*.30),V(sg*1.10,y1+.46,-g_*.24),V(sg*1.10,y1+.42,-g_*.15)],[.050,.052,.046,.034,.012],0x7E5C42,B,6,crease=26))
        ms.append(rock(RG,V(sg*1.12,y1-.32,0),(.03,.16,.16),0x2E6EA8,B,5,j=.02,bev=.9))
    P=lambda u,v:V(-.52+1.0*u+.04*np.sin(v*7),H0+.62-.62*v,.945+.05*np.sin(u*5));ms.append(cloth(P,6,5,lambda u,v:(0xE4D8C2,0xCDBB9C)[int(u*5+v*2)%2],.6,tone=EVEN_,out=lambda p:V(0,0,1)));ms.append(fringe(P,9,lambda i:0xD8C8AA,.16,trim=0xA8926E))
    ms+=[rod(RG,[V(-.98,H0+.92,-.92),V(-.93,H0+.76,-.98),V(-.78,H0+.67,-1.02),V(-.58,H0+.70,-1.04)],[.026,.044,.066,.092],[0x4A3A30,0xD9C7A2,0xF3E8CF],B,8,crease=30),rod(RG,[V(-.96,H0+.86,-.95),V(-.80,H0+1.10,-.88),V(-.66,H0+.70,-1.02)],[.012]*3,0x8E2E22,B,4)]
    ladder(rng,ms,H0,-1.52,-1.0,D[2]);ms+=lampon(1.0,H0+1.06,-.98,1.7)
    for x,z in((-.8,-1.16),(-.3,-1.2),(.25,-1.18),(.7,-1.2),(-.5,1.18),(.1,1.2),(.62,1.17)): ms.append(icicle((x,y0+.02,z),rng.uniform(.16,.34),.036))
    s.mesh(ms,.55,dist=.7);return half(s).save('tower4')
def tower5():
    """пустыня: бамбуковые ноги враскоряку, круглый помост, зонт из цветных клиньев, гонг и маска"""
    s=S();rng=np.random.default_rng(1830);ms=[];H0=2.30;n=6;K=10
    for k in range(n): q=k*np.pi/3+np.pi/6;d=V(np.cos(q),0,np.sin(q));e=V(np.cos(q+.55),0,np.sin(q+.55));ms+=cane(rng,d*1.02-V(0,.08,0),e*.62+V(0,H0,0),.058);e2=V(np.cos(q-.55),0,np.sin(q-.55));ms+=cane(rng,d*1.0-V(0,.06,0),e2*.66+V(0,H0-.1,0),.045)
    ms.append(rod(RG,[V(np.cos(q)*.80,1.22,np.sin(q)*.80) for q in np.linspace(0,2*np.pi,13)],[.036]*13,CRIM,B,5))
    a=np.arange(16)*np.pi/8;rg=lambda y,r:np.c_[np.cos(a)*r,np.full(16,y),np.sin(a)*r];ms.append(loft(RG,[rg(H0-.09,.90),rg(H0-.02,1.02),rg(H0+.04,1.0),rg(H0+.045,.62),rg(H0+.05,.30),rg(H0+.05,.02)],[0x8A6A34,0xB8964A,SAND,TEAL,SAFF],B,crease=16))
    for k in range(10):
        q=k*2*np.pi/10-np.pi/2+np.pi/10;p=V(np.cos(q),0,np.sin(q))*.94;ms+=cane(rng,p+V(0,H0,0),p*1.05+V(0,H0+.58+rng.uniform(-.08,.12),0),.036,knots=False)
    for y in(.24,.46): Q_=[V(np.cos(q)*.97,H0+y,np.sin(q)*.97) for q in np.linspace(-np.pi/2+.32,1.5*np.pi-.32,17)];ms.append(rod(RG,Q_,[.028]*17,ROP if y<.4 else 0xC9A85A,B,4))
    out=lambda p:V(p[0],0,p[2])
    for k,(a0,a1,c) in enumerate(((.35,1.35,(TEAL,SAND)),(2.0,2.95,(CRIM,SAFF)))):
        P=lambda u,v,a0=a0,a1=a1:V(np.cos(a0+(a1-a0)*u)*(1.0+.05*np.sin(np.pi*v)),H0+.48-.62*v,np.sin(a0+(a1-a0)*u)*(1.0+.05*np.sin(np.pi*v)));ms+=[cloth(P,6,4,lambda u,v,c=c:c[int(u*4)%2],.6,shade=lambda u,v:1.08-.2*v,out=out),fringe(P,7,lambda i,c=c:c[i%2],.10,trim=SAND)]
    ms+=cane(rng,(0,H0,0),(0,H0+2.35,0),.062)
    top,W=H0+2.16,2*np.pi/K;UM=(SAFF,TEAL,CRIM,SAND,PLUM)
    for k in range(K):
        P=wedge(((top,.05),(top-.16,.42),(top-.42,.86),(top-.74,1.24)),k*W,(k+1)*W,.05,.04);c=UM[k%5];ms.append(cloth(P,4,5,lambda u,v,c=c:c if v<.82 else SAND,.55,shade=lambda u,v:(1.12 if .2<u<.8 else .86)-.12*v,out=lambda p:V(p[0],1.2,p[2])));ms.append(fringe(P,3,lambda i,c=c:c,.17,trim=0xF6E8C4))
        q=k*W;ms.append(rod(RG,[V(0,top-.10,0),V(np.cos(q)*.86,top-.43,np.sin(q)*.86),V(np.cos(q)*1.27,top-.75,np.sin(q)*1.27)],[.018,.022,.018],0x8A6A34,B,4))
    ms.append(rock(RG,V(0,top+.17,0),(.085,.085,.085),0xE8B23A,B,3,j=.02,sub=1))
    for k,x in enumerate((-.5,.1,.6)): ms.append(feather(RG,V(0,top+.20,0),V(x,1,-.25),V(0,.2,1),.36,.05,[(CRIM,SAFF,TEAL)[k]],B,seg=3,tip=.5,bend=.4))
    ms+=mask(rng,(0,H0+.24,-1.03),1.10,yaw=180,pitch=0) if 0 else mask(rng,(.86,H0+.30,-.66),1.0,yaw=128)
    ms+=cane(rng,(-.80,H0-.08,-.52),(-1.08,H0+1.34,-.66),.036)+cane(rng,(-1.06,H0+1.26,-.70),(-1.36,H0+1.30,-1.18),.030,knots=False)
    q=np.arange(12)*np.pi/6;g=V(-1.30,H0+.86,-1.06);N=unit(V(-.5,0,-.86));X=unit(np.cross(V(0,1,0),N));ms.append(loft(RG,[np.array([g+X*np.cos(t)*r+V(0,1,0)*np.sin(t)*r+N*h for t in q]) for r,h in((.24,-.03),(.25,.03),(.20,.04),(.09,.05),(.07,.08),(.01,.085))],[0x9A6A20,0xE8B23A,0xC8922E,0xE8B23A,0xF6CE62],B,crease=22));ms+=[rod(RG,[g+X*sg*.16+V(0,.19,0),V(-1.32,H0+1.30,-1.10)],[.010,.010],ROP,B,3) for sg in(-1,1)]
    ladder(rng,ms,H0,-1.55,-1.0,0xB8964A);s.mesh(ms,.52,dist=.65);return half(s).save('tower5')
# ---------- Добыча ----------
def sack(rng,x,z,r,col=0xC9A878,band=0x8A3A2C,tilt=0,cone=None):
    """мешок с перетянутым горлом; cone — раскрытый, с горкой пряности"""
    k=0
    if cone is None: m=[sculpt(RG,[ell((0,r*.72,0),(r,r*.86,r*.92),col,B,k=.03),ell((0,r*1.55,0),(r*.34,r*.36,r*.34),tuple_mix(col,1.06),B,k=.05)],r*.20,190,noise=.012,nf=9,seed=int(rng.integers(99)),crease=26),rod(RG,[V(np.cos(q)*r*.27,r*1.44,np.sin(q)*r*.27) for q in np.linspace(0,2*np.pi,8)],[r*.09]*8,band,B,4)]
    else:
        n=11;q=np.arange(n)*2*np.pi/n;w=1+.07*np.sin(q*3+rng.random()*6);rg=lambda y,k:np.c_[np.cos(q)*r*k*w,np.full(n,r*y),np.sin(q)*r*k*w];m=[loft(RG,[rg(-.02,.80),rg(.45,1.06),rg(.95,.94),rg(1.08,1.02),rg(1.10,.92),rg(.98,.82)],[tuple_mix(col,.9),col,tuple_mix(col,1.1),tuple_mix(col,1.16),tuple_mix(col,.8)],B,cap=False,crease=34),loft(RG,[rg(.98,.86),rg(1.22,.50),rg(1.42,.05)],[cone,tuple_mix(cone,1.10)],B,crease=26)]
    return move(m,turn(rng.uniform(0,90),tilt),(x,0,z))
def bale(rng,c,h,col,yaw,trim=0xD8A64A,cord=0x5B3B2E):
    """тюк ткани: складки сбоку, верёвка крестом"""
    c=V(*c);r=turn(yaw);o=[]
    for k in range(4): y=-h[1]+h[1]*2*(k+.5)/4;o.append(slat(tuple(c+r.apply(V(rng.uniform(-.012,.012),y,rng.uniform(-.012,.012)))),(h[0]*rng.uniform(.95,1.03),h[1]/4*.94,h[2]*rng.uniform(.95,1.03)),tuple_mix(col if k!=2 else trim,rng.uniform(.92,1.08)),r))
    for a,b in(((1,0),(0,1)),((0,1),(1,0))): P=[c+r.apply(V(a[0]*x*h[0]*1.07,y*h[1]*1.10,a[1]*x*h[2]*1.07)) for x,y in((-1,-1),(-1,1),(1,1),(1,-1),(-1,-1))];o.append(rod(RG,P,[.016]*5,cord,B,4))
    return o
def roll(rng,a,b,r,cols,end=0xE8D8B0):
    """скатанный ковёр: полосы, на торце спираль"""
    a,b=V(*a),V(*b);d=unit(b-a);n=len(cols);P=[a+(b-a)*t for t in np.linspace(0,1,n+1)];o=[rod(RG,P,[r]*(n+1),cols,B,9,crease=50)];x=unit(np.cross(d,V(0,1,0)));y=np.cross(x,d)
    for e,sg in((a,-1),(b,1)): o.append(rod(RG,[e+d*sg*.006+(x*np.cos(q)+y*np.sin(q))*r*(.92-.80*q/13) for q in np.linspace(0,13,16)],[.013]*16,end,B,3));o.append(rod(RG,[e-d*sg*.01,e+d*sg*.006],[r*.98,r*.96],tuple_mix(cols[0],.62),B,9,crease=5))
    return o
def coins(rng,c,r,n):
    o=[]
    for k in range(n): a=k*2.4;q=r*np.sqrt(k/n);p=V(*c)+V(np.cos(a)*q*1.3,.06*(1-k/n)+rng.uniform(0,.02),np.sin(a)*q*.85);t=turn(rng.uniform(0,90),rng.uniform(-22,22),rng.uniform(-22,22)).apply(V(0,1,0));o.append(rod(RG,[p,p+t*.018],[.044,.044],(0xFFCF4A,0xE8B23A,0xFFDE7A)[k%3],B,7,crease=20))
    return o
def spear(p,q,col=0x7A5638,steel=0xB4BECB,rib=None):
    p,q=V(*p),V(*q);d=unit(q-p);o=[rod(RG,[p,q],[.023,.019],col,B,5),rod(RG,[q,q+d*.10,q+d*.32],[.028,.058,.002],steel,B,4,crease=14)]
    if rib is not None: o.append(feather(RG,q-d*.05,V(.6,-.8,.1),V(0,0,1),.26,.035,[rib],B,seg=3,tip=.4))
    return o
def booty0():
    """лес: открытый ящик с яблоками под полосатым пологом, бочки, сундук с монетами, тюк синей ткани, копья"""
    s=S();rng=np.random.default_rng(1900);ms=crate(rng,-.46,0,-.08,.33,10,0xA87B4C)+crate(rng,.24,0,-.30,.28,-18,0x8E6A44)+crate(rng,-.40,.68,-.12,.22,34,0xB88A58)[:-4]
    ms+=[rock(RG,V(-.40+np.cos(a)*r,1.10+.05*(r<.05),-.12+np.sin(a)*r),(.075,.070,.075),(0xD9402A,0xE8A23A,0xB8C04A)[i%3],B,1901+i,j=.05) for i,(a,r) in enumerate([(j*1.05,.115) for j in range(6)]+[(0,0),(2.1,.05),(4.2,.05)])]
    P=lambda u,v:V(.24-.40+.80*u,.612+.02*np.sin(u*8)-(.40*max(0,v-.62)/.38 if v>.62 else 0),-.62+.62*min(1,v/.62)+.05*max(0,v-.62));ms.append(cloth(P,8,6,lambda u,v:(RED,0xF0E0C0)[int(u*8)%2],.6,shade=lambda u,v:1.08-.28*max(0,v-.6)*2,out=lambda p:V(0,1,.35)))
    ms+=barrel(.70,0,.22,1.05,0x9A6E46)+barrel(.86,.21,-.42,.82,0x86603F,lying=True)+sack(rng,.16,.56,.22,0xC9A878)+sack(rng,.50,.70,.17,0xB89868,0x2E6E8E,8)+bale(rng,(-.86,.18,.36),(.20,.17,.24),0x2E6E9A,18)
    ms+=[loftbox3(RG,V(-.36,.15,.64),V(.27,.15,.18),0x8E2E22,B)]+[loftbox3(RG,V(-.36+x,.16,.64),V(.030,.165,.195),GOLD_,B) for x in(-.19,.19)]+[slat((-.36,.42,.42),(.28,.14,.035),0x8E2E22,turn(0,-24)),slat((-.36,.42,.45),(.29,.03,.04),GOLD_,turn(0,-24))]+coins(rng,(-.36,.30,.62),.17,18)+coins(rng,(-.02,.02,.86),.13,7)
    for x,y,c in((.16,1.50,None),(.27,1.66,CRIM),(.39,1.42,None)): ms+=spear((x,0,-.72),(x*.94,y,-.52),rib=c)
    s.mesh(ms,.58,dist=.6);tufts(s,rng,9,(.3,.9),x=.9);return s.save('booty0')
def booty1():
    """каменоломня: ящики с янтарём, медные слитки пирамидкой, бочонки огненного порошка, кирки и лопата"""
    s=S();rng=np.random.default_rng(1910);g=0x8A8078;ms=crate(rng,-.44,0,-.10,.33,8,g)[:-4]+crate(rng,.26,0,-.34,.27,-14,0x9A7A58)
    for k in range(9): a=k*2.4;q=.20*np.sqrt(k/9);d=unit(V(np.cos(a)*.6*q*4,1,np.sin(a)*.6*q*4));b=V(-.44+np.cos(a)*q,.60,-.10+np.sin(a)*q);L=rng.uniform(.20,.34);m=rod(RG,[b,b+d*L*.7,b+d*L],[.070,.078,.01],[(0xF08A20,0xFFA22E)[k%2],0xFFD27A],B,6,crease=8);m.em[:]=.55;ms.append(m)
    for y,m in((0,4),(1,3),(2,2)):       # слитки
        for j in range(m): x=.16+(j-(m-1)/2)*.185;z=.46;Y=.02+.105*y;v=np.array([[x+sx*hw,Y+hh,z+sz*hl] for hh,hw,hl in((0,.082,.20),(.095,.056,.17)) for sz in(-1,1) for sx in(-1,1)]);ms.append(solid(RG,v,[[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],tuple_mix(0xD07A46,rng.uniform(.88,1.14)),B,0,8))
    for x,y,z,k in((.74,0,.10,.85),(.84,0,-.38,.85),(.76,.54,-.14,.80)): ms+=barrel(x,y,z,k,0x5A4A42,0xB23A2C);ms.append(lit_(rock(RG,V(x,y+.33*k,z+.262*k),(.05*k,.08*k,.014),0xFF9A2E,B,5,j=.10,sub=0),.35))
    ms+=[rod(RG,[V(.76,1.05,-.14),V(.80,1.16,-.10),V(.90,1.20,-.02),V(.94,1.10,.06)],[.012]*4,ROP,B,4)]
    for x,yw in((-.74,.12),(-.92,-.10)): ms+=[rod(RG,[V(x,0,.34),V(x+yw,1.02,-.02)],[.026,.022],0x9A7A58,B,5),rod(RG,[V(x+yw-.26,.94,.04),V(x+yw,1.03,-.02),V(x+yw+.26,.94,-.06)],[.005,.036,.005],0x8D97A6,B,4,crease=15)]
    ms+=[rod(RG,[V(-.52,0,.62),V(-.34,.86,.22)],[.024,.022],0xA8845C,B,5),slat((-.29,1.02,.13),(.11,.15,.012),0x8D97A6,turn(0,-24,-12))]
    for k in range(7): a=k*.9+.4;ms.append(rock(RG,V(np.cos(a)*rng.uniform(.75,.95),.05,np.sin(a)*rng.uniform(.75,.95)),np.array([.12,.08,.10])*rng.uniform(.7,1.2),SLT[k%4],B,1911+k,turn(k*40),j=.14,sub=0))
    s.mesh(ms,.58,dist=.6);return s.save('booty1')
def booty2():
    """перевал: скатки мехов, вязанка бивней, бочка с рыбой, тюк синей шерсти, заснеженные ящики"""
    s=S();rng=np.random.default_rng(1920);ms=crate(rng,-.46,0,-.18,.34,8,0x7E5C44)+crate(rng,-.06,0,-.56,.26,-20,0x8A6A50)
    ms.append(rock(RG,V(-.46,.735,-.18),(.35,.085,.33),SNOW1,B,3,turn(8),j=.05,bev=.86,sub=1));ms.append(rock(RG,V(-.06,.56,-.56),(.26,.07,.25),SNOW1,B,4,turn(-20),j=.05,bev=.86,sub=1))
    for x,y,z,c in((.34,.17,.0,0xB8A488),(.34,.17,.36,0x8A705A),(.34,.45,.18,0xE4D8C2)): ms+=roll(rng,(x-.34,y,z),(x+.34,y,z),.165,[tuple_mix(c,q) for q in(.92,1.04,.96,1.06,.92)],0x5A4638);ms+=[rod(RG,[V(x+e,y+np.sin(q)*.175,z+np.cos(q)*.175) for q in np.linspace(0,2*np.pi,10)],[.016]*10,0x8E2E22,B,4) for e in(-.18,.18)]
    q=np.arange(11)*2*np.pi/11;bx,bz=.80,-.40;ms+=barrel(bx,0,bz,1.10,0x7A5A44,full=0x9CC8DC)
    for k,(x,z,a) in enumerate(((-.08,.02,.4),(.07,.07,2.2),(.04,-.09,4.0),(-.05,-.10,5.4))):       # рыбьи хвосты торчат из бочки
        d=unit(V(np.cos(a)*.35,1,np.sin(a)*.35));b=V(bx+x,.62,bz+z);c=(0x7FA6C0,0xE08A6A,0x9AB8CC)[k%3];ms.append(rod(RG,[b,b+d*.16,b+d*.27],[.055,.044,.016],c,B,6,crease=40));e=b+d*.27;w=unit(np.cross(d,V(.3,.1,1)));ms+=[rod(RG,[e,e+d*.09+w*sg*.09],[.020,.006],tuple_mix(c,.8),B,4,sy=.4) for sg in(-1,1)]
    for k in range(5): ms.append(tusk((-.92+.06*k,.06+.075*(k%2),.62-.03*k),(1,.06,-.05*k),(0,.35,1),.92-.05*k,.060))
    ms+=[rod(RG,[V(x,.09+np.sin(t)*.15,.60+np.cos(t)*.17) for t in np.linspace(0,2*np.pi,9)],[.018]*9,ROP,B,4) for x in(-.78,-.48)]
    ms+=bale(rng,(-.86,.17,.16),(.17,.16,.22),0x2E6EA8,-12,0xE8EDF2);d,_=disk((-.06,.27,-.27),.25,(0,.30,1),(0xE8EDF2,0xC2402E,0xC2402E),0x6A7484,0xD8A64A,seed=4);ms+=d
    for k in range(6): a=k*1.05+.3;drift(rng,ms,np.cos(a)*.86,.02,np.sin(a)*.80,.22,.09,.18)
    s.mesh(ms,.55,dist=.6);return s.save('booty2')
def booty3():
    """пустыня: скатанные ковры, мешки с горками пряностей, расписные кувшины, медная лампа, бамбуковый короб"""
    s=S();rng=np.random.default_rng(1930);ms=[]
    for y0,h in((0,.46),):       # короб
        for sx in(-1,1):
            for sz in(-1,1): ms+=cane(rng,(-.48+sx*.30,-.03,-.34+sz*.26),(-.48+sx*.30,h+.10,-.34+sz*.26),.036,knots=False)
        for j in range(4): y=.06+.12*j;ms+=[rod(RG,[V(-.80,y,-.34+sz*.26),V(-.16,y,-.34+sz*.26)],[.050,.050],REED[j],B,5) for sz in(-1,1)]+[rod(RG,[V(-.48+sx*.30,y,-.62),V(-.48+sx*.30,y,-.06)],[.050,.050],REED[(j+2)%4],B,5) for sx in(-1,1)]
        ms.append(slat((-.48,.45,-.34),(.30,.03,.26),0x6A4A2E,turn()))
    L=(((CRIM,SAFF,CRIM,TEAL,CRIM),(-.95,.62,-.42),(-.05,.62,-.30),.125),((TEAL,SAND,PLUM,SAND,TEAL),(-.92,.62,-.18),(-.02,.62,-.06),.125),((SAFF,CRIM,SAND,CRIM,SAFF),(-.94,.83,-.30),(-.02,.83,-.18),.120));
    for c,a,b,r in L: ms+=roll(rng,a,b,r,list(c))
    for x,z,r,c,k in((.16,.30,.21,SAFF,0xD9B98A),(.60,.44,.19,CRIM,0xC9A878),(.36,.74,.17,TEAL,0xE4CFA0),(-.06,.70,.16,0x8A3E9A,0xC9A878)): ms+=sack(rng,x,z,r,k,cone=c)
    q=np.arange(12)*np.pi/6
    for x,z,k,col,b_ in((.44,-.32,1.35,0xC67A4A,TEAL),(.84,-.10,1.0,0x2A8A8E,SAFF),(.86,-.52,.85,0xD89A62,CRIM)): rg=lambda y,r:np.c_[x+np.cos(q)*r*k,np.full(12,y*k),z+np.sin(q)*r*k];ms.append(loft(RG,[rg(.0,.11),rg(.18,.215),rg(.30,.222),rg(.40,.20),rg(.54,.09),rg(.62,.12),rg(.625,.08)],[col,tuple_mix(col,1.1),b_,col,tuple_mix(col,.94),col],B,crease=30));ms+=[rod(RG,[V(x+sg*.09*k,.56*k,z),V(x+sg*.19*k,.52*k,z),V(x+sg*.185*k,.40*k,z)],[.020*k]*3,col,B,4) for sg in(-1,1)]
    c=V(-.56,.0,.52);n=10;a=np.arange(n)*2*np.pi/n;rg=lambda y,r:c+np.c_[np.cos(a)*r*1.25,np.full(n,y),np.sin(a)*r];ms+=[loft(RG,[rg(.0,.09),rg(.03,.05),rg(.07,.07),rg(.14,.145),rg(.20,.13),rg(.24,.05),rg(.31,.035),rg(.34,.005)],[0xB8862E,0xD8A64A,0xE8B23A,0xF2C85A,0xD8A64A,0xE8B23A,0xC2402E],B,crease=30),rod(RG,[c+V(.14,.15,0),c+V(.28,.17,0),c+V(.36,.25,0)],[.05,.034,.022],0xE8B23A,B,6),rod(RG,[c+V(-.15,.18,0),c+V(-.25,.25,0),c+V(-.27,.14,0),c+V(-.17,.10,0)],[.016]*4,0xD8A64A,B,4)]
    ms+=coins(rng,(-.28,.02,.86),.15,9);ms+=[rock(RG,V(-.78+.12*k,.06,.80-.05*k),(.07,.06,.07),(0xE8782A,0xF0A03A)[k%2],B,k,j=.05) for k in range(3)];s.mesh(ms,.55,dist=.55);return s.save('booty3')
def booty4():
    """огнепоклонники: окованные чёрные ящики с жаром в щелях, раскалённые слитки, корзина углей, связка глеф"""
    s=S();rng=np.random.default_rng(1940);ms=[];K=0x4A3E46
    for x,z,h,y,yw in((-.44,-.12,.34,0,9),(.26,-.36,.28,0,-16),(-.38,-.10,.22,.70,30)):
        o=crate(rng,0,0,0,h,0,K);o[0]=lit_(box((0,h,0),(h*.90,h*.90,h*.90),0xE8541A),.55);ms+=move(o,turn(yw),(x,y,z))
        r=turn(yw);ms+=[rock(RG,r.apply(V(a*h*.92,h*(1+b*.9),h*.99))+V(x,y,z),(.035,.035,.025),0xC8963A,B,3,j=.02,sub=0) for a in(-1,1) for b in(-1,1)]
    for y,m in((0,4),(1,3),(2,2)):
        for j in range(m): x=.18+(j-(m-1)/2)*.185;z=.46;Y=.02+.105*y;v=np.array([[x+sx*hw,Y+hh,z+sz*hl] for hh,hw,hl in((0,.082,.20),(.095,.056,.17)) for sz in(-1,1) for sx in(-1,1)]);t=(j+y)%3==0;b=solid(RG,v,[[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],0xFF7A2A if t else 0x6A6072,B,0,8);ms.append(lit_(b,.85) if t else b)
    q=np.arange(11)*2*np.pi/11;rg=lambda y,r:np.c_[.80+np.cos(q)*r,np.full(11,y),.02+np.sin(q)*r];ms.append(loft(RG,[rg(0,.20),rg(.34,.28),rg(.345,.23),rg(.26,.21)],[0x3E3640,0x8A6A34,0xE8541A],B,crease=28));ms+=[(ember if k%2 else chip)(rng,.80+np.cos(a)*r,.02+np.sin(a)*r,.105,y=.35) for k,(a,r) in enumerate([(j*1.05,.15) for j in range(6)]+[(0,0)])]
    for x,y in((.18,1.52),(.30,1.70),(.42,1.46)): p,e=V(x,0,-.76),V(x*.94,y,-.54);d=unit(e-p);ms+=[rod(RG,[p,e],[.024,.020],0x4A3230,B,5)]+[lit_(rod(RG,[e-d*.10,e+d*.10+V(sg*.10,0,0),e+d*.36+V(sg*.02,0,0)],[.012,.036,.002],0xFF8A2A,B,4,crease=14),.55) if sg>0 else rod(RG,[e-d*.10,e+d*.06+V(sg*.09,0,0),e+d*.20+V(sg*.12,0,0)],[.012,.030,.002],0x7A6A78,B,4,crease=14) for sg in(-1,1)]
    ms+=sack(rng,-.18,.60,.19,0x6A4A44,0xE0A02E)+sack(rng,-.56,.62,.22,0x7A5448,0xE0A02E,6)
    for k in range(6): a=k*1.05;ms.append(chip(rng,np.cos(a)*.88,np.sin(a)*.86,.11*rng.uniform(.7,1.2)))
    s.mesh(ms,.55,dist=.55);return s.save('booty4')
def booty5():
    """погост: гробик с утварью, стопка книг со свечой, урны, черепа и лопаты"""
    s=S();rng=np.random.default_rng(1950);ms=[]
    ms+=coffin(V(-.40,.02,-.16),12,0x6A5A68,.82);ms+=crate(rng,.34,0,-.44,.27,-14,0x6E6470)
    for k,(c,w) in enumerate(((0x5E3A72,.20),(0x2E6A5A,.18),(0x8A3040,.19),(0x3E4A7A,.155))): y=.575+.072*k;t=turn(-14+rng.uniform(-22,22));ms+=[slat((.34,y,-.44),(w,.032,w*.74),c,t),slat((.35,y,-.44),(w*.96,.022,w*.77),0xE8DCC0,t)]
    ms+=[x for x in flatl(wax(V(.34,.83,-.44),.16))]+[x for x in flatl(wax(V(-.02,.0,.86),.20))]+[x for x in flatl(wax(V(.14,.0,.80),.12))]
    q=np.arange(11)*2*np.pi/11
    for x,z,k,col in((.80,.0,1.25,0x7C8390),(.70,.42,.95,0x8E7E9A),(.94,-.40,.90,0x6A7A74)): rg=lambda y,r:np.c_[x+np.cos(q)*r*k,np.full(11,y*k),z+np.sin(q)*r*k];ms.append(loft(RG,[rg(0,.10),rg(.05,.07),rg(.12,.14),rg(.32,.19),rg(.42,.12),rg(.45,.15),rg(.50,.13),rg(.58,.03),rg(.60,.004)],[col,tuple_mix(col,.8),col,tuple_mix(col,1.12),0xC8A24A,tuple_mix(col,.9),col,0xC8A24A],B,crease=30))
    for x,y,z,k,yw in((-.62,0,.60,1.1,20),(-.32,0,.70,1.0,-30),(-.48,.17,.62,1.0,5)): ms+=skull((x,y,z),k,yw,glow=0x6CFFB0 if y else None,kind='man')
    for x,yw in((-.92,.10),(-.80,-.06)): ms+=[rod(RG,[V(x,0,.10),V(x+yw,1.10,-.16)],[.024,.022],0x5E5048,B,5),slat((x+yw*1.12,1.24,-.20),(.10,.15,.012),0x8A93A0,turn(0,-12,-yw*40))]
    s.mesh(ms,.55,moss=(0x5E7A4A,.95,3.),dist=.55);return s.save('booty5')
GOLD_=0xD8A64A
# ---------- Знамёна ----------
def banner(k,broken=0):
    """1 каменоломня: чёрно-жёлтое с кирками, 2 перевал: синее с рогатым шлемом, 3 пустыня: лоскутное с рожей гоблина. broken — стан разгромлен"""
    s=S();rng=np.random.default_rng(1980+k);ms=[];W_,W1_=((0x5E5C62,0x7E7A78),(0x4C3A30,0x66503E),(0xB8964A,0xC9A85A))[k-1];H=2.95;stone=(SLT[0],0xDCE9F5,0xD8A878)[k-1]
    ms+=[rock(RG,V(.13*np.cos(q*1.57+.5),.06,.13*np.sin(q*1.57+.5)),(.13,.10,.12),tuple_mix(stone,rng.uniform(.92,1.06)),B,q,j=.10) for q in range(4)]
    cols=((0xE0A02E,0x2E2A32),(0x2E6EA8,0x24568A),(SAFF,TEAL))[k-1]
    if not broken: P=lambda u,v:V(-.54+1.08*u*(1 if k!=2 else 1)-(0 if k!=2 else (u-.5)*.55*max(0,v-.55)*2),2.60-1.42*v-((.18 if int(u*4+.5)%2 else 0)*(v>.99) if k==1 else .34*(1-abs(2*u-1))*v if k==2 else .30*abs(np.sin(u*np.pi*2))*(v>.86)*(v-.86)/.14),.05+.055*np.sin(v*7.2+u*4.8)*min(1,v*3))
    else: P=lambda u,v:V(.62+.95*u-.45*v,.075+.035*np.sin(v*10+u*6)+.04*np.sin(u*11),.20+.55*u+.85*v)
    paint=(lambda u,v:cols[0] if v<.12 or v>.88 or .30<u-(v-.5)*.0<.30 else cols[1]) if k==1 else (lambda u,v:0xE8EDF2 if v<.12 or abs(u-.5)>.42 else cols[(int(v*8))%2 if v>.8 else 0]) if k==2 else (lambda u,v:(SAFF,TEAL,CRIM,SAND,PLUM,SAFF)[(int(u*3)+int(v*3)*2)%6])
    up=(lambda p:V(0,0,1)) if not broken else (lambda p:V(0,1,0));dim=1 if not broken else .80;c_=cloth(P,8,10,paint,.7,shade=lambda u,v:dim*(1.06-.16*v+.12*np.sin(v*7.2+u*4.8)),out=up);ms.append(c_)
    if k==3: ms+=[patch(P,u,v,.10,.08,c,t,.014,up) for u,v,c,t in((.18,.22,PLUM,8),(.84,.70,CRIM,-12))]
    if not broken:
        if k==3: ms+=cane(rng,(0,-.05,0),(0,H,0),.050)+cane(rng,(-.64,2.62,.02),(.64,2.62,.02),.036)
        else: ms+=[rod(RG,[V(0,-.05,0),V(0,H,0)],[.060,.045],W_,B,7),rod(RG,[V(-.62,2.62,.02),V(.62,2.62,.02)],[.042,.042],W1_,B,6)]
        z=.14
        if k==1:
            for sg in(-1,1): a_,b_=V(-sg*.26,1.42,z),V(sg*.20,2.18,z);d=unit(b_-a_);x=V(d[1],-d[0],0);ms+=[rod(RG,[a_,b_],[.024,.024],0xF0D9A0,B,5),rod(RG,[b_+x*.27-d*.12,b_+x*.13+V(0,0,.01),b_-x*.13+V(0,0,.01),b_-x*.27-d*.12],[.004,.036,.036,.004],0xE0A02E,B,5,sy=.6)]
            ms+=[rod(RG,[V(-.26,H-.06,0),V(0,H+.05,0),V(.26,H-.06,0)],[.006,.046,.006],0x9AA4B2,B,5,crease=16)]
            m=rod(RG,[V(0,H+.04,0),V(0,H+.16,0),V(0,H+.26,0)],[.05,.062,.004],[0xFFA22E,0xFFD27A],B,6,crease=8);ms.append(m)
        if k==2:
            w=0xEEF2F6;q=np.linspace(0,np.pi,9);ms+=[rod(RG,[V(np.cos(t)*.17,1.94+np.sin(t)*.19,z) for t in q],[.030]*9,w,B,4),rod(RG,[V(-.20,1.94,z),V(.20,1.94,z)],[.030,.030],w,B,4),rod(RG,[V(0,2.10,z),V(0,1.72,z)],[.030,.018],w,B,4)]
            for sg in(-1,1): ms+=[rod(RG,[V(sg*.17,2.02,z),V(sg*.29,2.06,z),V(sg*.34,2.22,z)],[.036,.028,.004],w,B,5),rod(RG,[V(sg*.10+.055*np.cos(t),1.84+.040*np.sin(t),z) for t in np.linspace(0,2*np.pi,8)],[.016]*8,0xD8A64A,B,4)]
            for sg in(-1,1): b=V(sg*.02,H,0);ms+=[rod(RG,[b,b+V(sg*.20,.10,0),b+V(sg*.30,.30,.0),b+V(sg*.26,.50,.02)],[.036,.030,.022,.004],0xC9B08A,B,5),rod(RG,[b+V(sg*.24,.18,0),b+V(sg*.42,.28,.04)],[.020,.003],0xC9B08A,B,4)]
            for x in(-.52,-.32,.32,.52): ms.append(rod(RG,[V(x,2.60,.03),V(x+.02,2.42,.04),V(x-.01,2.26,.05)],[.045,.050,.006],0xF2EEE4,B,5))
            ms.append(rock(RG,V(0,2.665,.02),(.62,.035,.055),SNOW1,B,3,j=.04,sub=1))
        if k==3:
            ms+=mask(rng,(0,1.96,z-.02),1.05)
            for j,x in enumerate((-.7,-.35,0,.35,.7)): ms.append(feather(RG,V(0,H-.02,0),V(x,1,-.1),V(0,.1,1),.42,.055,[(CRIM,SAFF,TEAL,SAFF,CRIM)[j]],B,seg=3,tip=.5,bend=.3))
            for x in(-.5,.5): ms.append(rod(RG,[V(x,2.60,.03),V(x,2.48,.10)],[.007,.007],ROP,B,3));ms.append(rock(RG,V(x,2.42,.12),(.045,.065,.045),0xE8B23A,B,7,j=.02,sub=0))
    else:
        ms+=[rod(RG,[V(0,-.05,0),V(.02,.95,.02),V(.05,1.04,.03)],[.060,.052,.012],[W_,0xE2BE86],B,7),rod(RG,[V(.10,.90,.05),V(1.15,.10,.75),V(1.60,.06,1.05)],[.052,.045,.042],W_,B,7)]
    s.mesh(ms,.55,sway=(lambda p:.35*np.clip((2.6-p[1])/1.5,0,1)*(abs(p[0])>.06) if not broken and p[1]<2.6 else 0),dist=.7);return s.save(f'standard{4+2*k+broken}')
# ---------- Хибара каменотёсов ----------
def shack():
    """каменоломня: хибара из досок у сланцевой стенки, крыша из сланца и железа, труба, верстак с киркой"""
    s=S();rng=np.random.default_rng(1990);ms=footing(rng,1.02,.82,SLT,.17,6);h=1.34
    for sg in(-1,1):
        for k in range(8):
            x=-.94+.27*k+.0
            if sg<0 and k in(3,4): continue
            c=tuple_mix(GREY[int(rng.integers(4))] if rng.random()<.72 else 0x9A7A58,rng.uniform(.9,1.12));hh=h/2+rng.uniform(-.09,-.05);ms.append(box((x,.16+hh,sg*.78),(.127,hh,.035),c,0,0,rng.uniform(-1.6,1.6)))
    for sg in(-1,1):
        for k in range(6): z=-.66+.264*k;hh=(h-.16+.62*(1-abs(z)/.80))/2;ms.append(box((sg*.98,.16+hh,z),(.035,hh,.125),tuple_mix(GREY[int(rng.integers(4))] if rng.random()<.75 else 0x9A7A58,rng.uniform(.88,1.1)),0,rng.uniform(-1.6,1.6)))
    ms+=[box((0,.74,-.60),(.27,.60,.02),0x241E22),box((-.31,.78,-.80),(.055,.64,.055),0x5E5C62),box((.31,.78,-.80),(.055,.64,.055),0x5E5C62),box((0,1.44,-.80),(.42,.06,.065),RUST[0])]
    P=lambda u,v:V(-.27+.40*u,1.38-1.02*v,-.80-.03*np.sin(u*8)-.05*v);ms.append(cloth(P,5,4,lambda u,v:0x8A5038,.6,shade=lambda u,v:1.05-.2*v+.12*np.sin(u*9),out=lambda p:V(0,0,-1)));ms.append(patch(P,.5,.55,.24,.16,0xC9A85A,8,.012,lambda p:V(0,0,-1)))
    ms+=roof(rng,1,1.0,1.04,1.34,2.14,4,7,.20,bend=.05);n=unit(V(0,1.04,-.80))
    for j in range(2): ms.append(slat((-.55+.34*j,1.80-.10*j,-.56-.06*j),(.16,.014,.32),(0x59606E,0x8A5038)[j],R.align_vectors([n],[[0,1,0]])[0]*turn(-6+9*j)))
    ms+=[rod(RG,[V(.62,1.5,.42),V(.62,2.42,.42)],[.095,.090],0x454E5A,B,8),rod(RG,[V(.62,2.42,.42),V(.62,2.46,.42),V(.62,2.58,.42)],[.12,.15,.01],0x59606E,B,8,crease=20),lit_(rod(RG,[V(.62,2.38,.42),V(.62,2.425,.42)],[.10,.10],0xFF9A3A,B,8),.7)]
    ms+=lampon(-.52,1.22,-.96,1.6)+pane(.64,.92,-.83,.15,.15,0xFFC45A,0x5E5C62)
    ms+=[slat((.66,.40,-1.10),(.34,.030,.16),0x9A7A58,turn(4))]+[rod(RG,[V(.66+x,0,-1.10+z),V(.66+x*.9,.38,-1.10+z*.9)],[.030,.028],0x7E7A78,B,5) for x in(-.28,.28) for z in(-.11,.11)]+[rod(RG,[V(.44,.45,-1.06),V(.90,.47,-1.12)],[.022,.022],0xA8845C,B,5),rod(RG,[V(.86,.46,-1.32),V(.92,.48,-1.12),V(.86,.46,-.92)],[.005,.034,.005],0x8D97A6,B,4,crease=15)]+barrel(-.92,0,-1.06,.85,0x5E5C62,RUST[1],0x5AA6C8)
    s.mesh(ms,.58,moss=(0x7A9A48,.96,3.),dist=.6);return s.save('tent3')
from fur import EVEN as EVEN_
ALL={**{f'palisade{i}':(forest,i) for i in range(3)},**{f'scrapwall{i}':(scrap,i) for i in range(3)},**{f'icewood{i}':(north,i) for i in range(3)},**{f'ragwall{i}':(goblin,i) for i in range(3)},'tower0':(tower0,),'tower3':(tower3,),'tower4':(tower4,),'tower5':(tower5,),**{f'booty{i}':(globals()[f'booty{i}'],) for i in range(6)},**{f'standard{4+2*k+b}':(banner,k,b) for k in(1,2,3) for b in(0,1)},'tent3':(shack,)}
def half(s): k=V(-1,1,-1);s.v=[q*k for q in s.v];s.n=[q*k for q in s.n];return s      # лаз смотрит внутрь стана
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    L=sys.argv[1:] or list(ALL)
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-900:])
