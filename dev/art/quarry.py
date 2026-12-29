"""Старая каменоломня вблизи (сланцевые глыбы лежат в canyon.py): стена сухой кладки, статуи из светлого известняка, тёсаные блоки, янтарь.
quarry.py [имена] собирает только нужное."""
from scorch import *
from facets import gem,chip
import sights as SI,effigy as EF
from road import WD,WD2,WD3
SL=(0x5F7084,0x74869A,0x536376,0x8495A6);SLT=0xA9B8C6;RUSTY=0xA8744A;CREAM=(0xCBB68C,0xBAA27A,0xD6C39A,0xAE9670);AMB,AMB2=0xFFA22E,0xFFD27A;MO=(0x6F9A3C,0x86AE48,0x5C8434)
def blob(rng,n,rx,rz,j=.14):
    a=(np.arange(n)+(rng.random(n)-.5)*.55)*2*np.pi/n+rng.random()*6;k=1+(rng.random(n)-.5)*2*j;return np.c_[np.cos(a)*rx*k,np.sin(a)*rz*k]
def lay(m,rot,at): m.v=rot.apply(m.v)+V(*at);return m
def amber(rng,ms,x,z,k,n=5,y=-.02):
    """друза янтаря: гранёные кристаллы веером"""
    for i in range(n):
        a=i*2*np.pi/n+rng.uniform(-.3,.3);q=0 if i==0 else 1;d=V(np.cos(a)*.62*q,1,np.sin(a)*.62*q);d/=np.linalg.norm(d);L=k*(1.5 if i==0 else rng.uniform(.75,1.15));b=V(x,y,z)+V(np.cos(a),0,np.sin(a))*k*.22*q
        ms.append(gem(RG,rng,b-d*.04,d,L+.04,k*.235,(0xC85A10,0xF08A1E,0xFFC04A,0xFFE79A) if i%2 else (0xB84C0C,0xE87A18,0xFFAE34,0xFFDC80),n=5+i%2,edge=0xFFF6CC,face=.22,flat=.85,tip='blade' if i else 'point',ems=(.55,.62)))
def pads(rng,ms,src,n,k=1.,lim=.8):
    """подушки мха на верхних гранях"""
    for m in src:
        for x,nn,_ in PR.upper(m,rng,n,lim): z=rng.uniform(.07,.13)*k;ms.append(rock(RG,x+nn*z*.05,(z,z*.34,z*.8),MO[int(rng.integers(3))],B,int(rng.integers(1e6)),R.align_vectors([nn],[[0,1,0]])[0]*turn(rng.uniform(0,180)),j=.2,sub=0,bev=.9))
unit=lambda v:v/np.linalg.norm(v)
def wall(i):
    """звено сухой кладки: длинные плоские сланцы, сверху ряд плит на ребре. У 1 в кладке белёсый камень-перевязка"""
    s=S();rng=np.random.default_rng(8650+i);ms=[];y=-.04;row=0;top=[]
    while y<1.28:
        h=rng.uniform(.17,.27);n=2+(row%2);xs=np.linspace(-.68,.68,n+1);xs[1:-1]+=rng.uniform(-.09,.09,n-1)
        for k in range(n):
            c=RUSTY if rng.random()<.08 else CREAM[1] if i and row==2 and k==1 else SL[int(rng.integers(4))];ms.append(PR.block(rng,(rng.uniform(-.03,.03),y+h/2,(xs[k]+xs[k+1])/2),(.44-.10*y/1.3+rng.uniform(-.03,.03),h/2-.008,(xs[k+1]-xs[k])/2-.008),c,.030,.5,turn(rng.uniform(-2,2)),True))
        y+=h;row+=1
    z=-.66
    while z<.60:
        w=rng.uniform(.13,.20);h=rng.uniform(.13,.21);m=PR.block(rng,(rng.uniform(-.02,.02),y+h-.02,z+w/2),(.32,h,w/2-.010),SL[int(rng.integers(4))],.028,.6,R.from_euler('x',rng.uniform(4,13),degrees=True),True);ms.append(m);top.append(m);z+=w
    pads(rng,ms,top[::3],1,.9,.5);s.mesh(ms,.75,dist=.45);return s.save(f'wall{i}')
def blocks():
    """тёсаный известняк: три блока со следами долота, верхний раскалывают клиньями, рядом кувалда и щебень"""
    s=S();rng=np.random.default_rng(8700);ms=[];L=[]
    for c,h,y,k in(((-.46,.29,.02),(.43,.29,.35),4,0),((.47,.27,-.05),(.40,.27,.37),-7,1),((-.04,.83,.02),(.46,.25,.34),14,2),((.34,.18,.76),(.34,.18,.24),38,3)): m=PR.block(rng,c,h,CREAM[k],.04,.55,turn(y));ms.append(m);L.append((c,h,y,k))
    for c,h,y,k in L:        # борозды долота на передней грани
        r=turn(y)
        for j in range(5 if h[0]>.4 else 3):
            x=-h[0]*.72+j*.18;ms+=[slat(tuple(r.apply(V(x,rng.uniform(-.03,.03),h[2]+.002))+V(*c)),(.010,h[1]*.55,.004),tuple_mix(CREAM[k],.72),r*R.from_euler('z',rng.uniform(-14,14),degrees=True))]
    r=turn(14)
    for k in range(4): p=r.apply(V(-.30+.20*k,.25,.02))+V(-.04,.83,.02);ms.append(rod(RG,[p-V(0,.03,0),p+V(0,.11,0),p+V(0,.13,0)],[.014,.036,.044],[IRN,IRN2],B,5,crease=12))
    a,b=r.apply(V(-.38,.252,.02))+V(-.04,.83,.02),r.apply(V(.38,.252,.02))+V(-.04,.83,.02);ms.append(rod(RG,[a,(a+b)/2+V(0,0,.012),b],[.007,.012,.004],0x6A5640,B,4))
    ms+=[rod(RG,[V(-.92,.02,.56),V(-.44,.92,.44)],[.030,.027],WD3,B,6),PR.block(rng,(-.42,.97,.435),(.18,.080,.080),IRN2,.02,.4,R.from_euler('z',27,degrees=True))]
    for k in range(9): q=k*.72+.3;z_=rng.uniform(.05,.11);ms.append(rock(RG,V(np.cos(q)*(1.0+.12*(k%2)),z_*.35,np.sin(q)*.86),(z_,z_*.7,z_*.9),CREAM[k%4],B,3190+k,j=.2,sub=0,bev=.6))
    pads(rng,ms,ms[:2],2);s.mesh(ms,.7,dist=.6);return s.save('blocks0')
def scraps():
    """осколки сланца под ногами и янтарная друза"""
    s=S();rng=np.random.default_rng(8720);ms=[]
    for k in range(9):
        a=rng.uniform(0,6.28);q=.52*np.sqrt(rng.random());z=rng.uniform(.06,.16);m=prism(rng,blob(rng,5+k%3,z,z*.7,.2),-.01,z*.28,(RUSTY if k==4 else SL[k%4]),.012,0,(0,0),.45,low=False,dust=SLT);ms.append(lay(m,R.from_euler('xz',(rng.uniform(-14,14),rng.uniform(-14,14)),degrees=True),(np.cos(a)*q,.01,np.sin(a)*q)))
    s.mesh(ms,.4,dist=.3);o=s.save('pebbles1');s=S();ms=[];amber(rng,ms,0,0,.26,6)
    for k in range(4): a=k*1.6+.4;ms.append(chip(rng,np.cos(a)*.21,np.sin(a)*.21,.11,SL[k]))
    s.mesh(ms,.4,dist=.3);return o,s.save('crystal')
STN=(0xBFAB86,0xAA9672,0xCDBA94);COP=(0x4F9484,0x7CBFA8)
def figure(*a,**k):
    was=SI.stoned;SI.stoned=lambda m,tris,seed:EF.stoned(m,tris,seed,STN)
    try: return SI.figure(*a,**k)
    finally: SI.stoned=was
def plinth(rng,ms,h=.52,w=.62):
    """постамент из тёсаных блоков: ступень, четыре камня тела с угловыми швами, карниз. Спереди медная табличка с глазом"""
    ms+=[PR.block(rng,(0,.08,0),(w+.18,.10,w+.18),STN[1],.05,.6,turn(rng.uniform(-2,2)),True),PR.block(rng,(0,.225,0),(w+.06,.055,w+.06),STN[2],.03,.5,None,True)]
    for x in(-1,1):
        for z in(-1,1): ms.append(PR.block(rng,(x*(w-.06)/2,.28+h/2,z*(w-.06)/2),((w-.06)/2-.006,h/2,(w-.06)/2-.006),STN[int(rng.integers(2))],.035,.5,None,True))
    m=PR.block(rng,(0,.28+h+.05,0),(w+.05,.055,w+.05),STN[2],.03,.6);ms.append(m);ms.append(loftbox3(RG,V(0,.28+h*.52,w-.055),V(.24,.13,.012),COP[0],B))
    ms+=[rod(RG,[V(np.cos(a)*.13,.28+h*.52+np.sin(a)*.065,w-.040) for a in np.linspace(0,2*np.pi,9)],[.010]*9,COP[1],B,4),rock(RG,V(0,.28+h*.52,w-.040),(.030,.030,.014),COP[1],B,3,j=.02,sub=0)];return .28+h+.105
def statue(i):
    s=S();rng=np.random.default_rng(2500+i);ms=[];k=1.22
    if i==0:         # воин опирается на меч
        top=plinth(rng,ms,.50);W={}
        def pose(H):
            y=1.06;a,W['R']=SI.reach(H,'.R',(-.045,y,.33),(-1,-.35,.1));b,W['L']=SI.reach(H,'.L',(.045,y+.05,.33),(1,-.35,.1));return {**a,**b,'Head':turn(0,10),'Neck':turn(0,6)}
        m,H=figure('grom',pose,k,2600,1);m.v[:,1]+=top;ms.append(m);q=V(0,top+1.06*k,.40*k)
        ms+=[blade(RG,q+V(0,-.10,0),(0,-1,0),(1,0,0),1.10,.105,.028,COP[0],COP[1],B,tip=.14),loftbox3(RG,q+V(0,-.10,0),V(.30,.04,.05),COP[1],B),rod(RG,[q+V(0,-.10,0),q+V(0,.20,0)],[.04,.036],STN[1],B,6),rock(RG,q+V(0,.24,0),(.075,.075,.075),STN[2],B,5,j=.05,bev=.9)]
        SI.moss(ms,rng,((.34,.10,.52,.20),(-.50,.10,.30,.17),(-.38,top,.30,.13),(.20,top+1.72*k,-.06,.10),(-.28,top+1.42*k,-.05,.10)))
    elif i==1:       # крылатая дева с чашей
        top=plinth(rng,ms,.62)
        def pose(H): a,_=SI.reach(H,'.R',(-.30,2.06,.16),(-1,-.2,-.3));b,_=SI.reach(H,'.L',(.26,1.02,.16),(1,0,-.5));return {**a,**b,'Head':turn(-14,-8)}
        m,H=figure('iskra',pose,k,2400,2);m.v[:,1]+=top;ms.append(m)
        ms+=EF.wings(top+1.44*k,k,STN)
        c=V(-.30*k,top+2.10*k,.16*k);ms.append(loft(RG,[ring(c+V(0,q,0),r_,9) for q,r_ in((-.06,.05),(.04,.17),(.15,.24),(.18,.20),(.10,.12))],[COP[0],COP[1],COP[1],COP[0]],B,crease=24))
        SI.moss(ms,rng,((.40,.10,.48,.19),(-.46,.10,.44,.16),(.30,top,.34,.12),(.14,top+1.50*k,-.16,.10)))
    elif i==2:       # чародей с посохом
        top=plinth(rng,ms,.46)
        def pose(H): a,_=SI.reach(H,'.R',(-.34,1.30,.30),(-1,-.6,0));b,_=SI.reach(H,'.L',(.20,1.18,.32),(1,-.5,0));return {**a,**b,'Head':turn(12,4)}
        m,H=figure('veresk',pose,k,2400,3);m.v[:,1]+=top;ms.append(m);q=V(-.36*k,top,.32*k)
        ms+=[rod(RG,[q,q+V(.01,1.1*k,0),q+V(0,1.86*k,0)],[.035,.038,.03],STN[1],B,6)]+[rod(RG,[q+V(np.cos(a)*.03,1.84*k,np.sin(a)*.03),q+V(np.cos(a)*.16,1.98*k,np.sin(a)*.16),q+V(np.cos(a)*.05,2.16*k,np.sin(a)*.05)],[.03,.028,.008],COP[1],B,5) for a in(0,2.09,4.19)]
        SI.moss(ms,rng,((-.44,.10,.46,.20),(.48,.10,.20,.16),(.26,top,.30,.12),(.26,top+1.40*k,0,.10)))
    else:            # разбитая: ноги на постаменте, остальное лежит рядом
        top=plinth(rng,ms,.44)
        def pose(H): a,_=SI.reach(H,'.R',(-.24,1.02,.10),(-1,0,-.2));b,_=SI.reach(H,'.L',(.20,1.50,.36),(1,-.6,0));return {**a,**b}
        m,H=figure('grom',pose,k,2700,4);y=m.v[m.f][:,:,1];cut=1.02*k;low=y.max(1)<cut;up=y.min(1)>cut-.02
        def part(sel): return M(m.v.copy(),m.f[sel],m.fc[sel],m.w,m.em[sel],m.cr[sel],m.nn[sel],m.cc[sel])
        lo=part(low);lo.v[:,1]+=top;ms.append(lo);ms.append(rock(RG,V(0,top+cut-.04,0),(.24,.09,.17),STN[2],B,31,j=.3,bev=.6))
        hi=part(up);hi.v-=V(0,cut,0);rot=turn(35,0,0)*turn(0,0,96);hi.v=rot.apply(hi.v);hi.nn=rot.apply(hi.nn.reshape(-1,3)).reshape(-1,3,3);hi.v+=V(1.02,.22,.62);ms.append(hi);ms.append(rock(RG,V(1.02,.24,.62),(.10,.20,.18),STN[2],B,33,turn(35),j=.3,bev=.6))
        for x,z,q in((.72,-.35,.17),(-.86,.40,.14),(.60,1.10,.12),(-.72,-.50,.20),(1.62,1.05,.10)): ms.append(rock(RG,V(x,q*.5,z),(q,q*.7,q*.8),STN[int(rng.integers(3))],B,int(rng.integers(1e6)),j=.2,bev=.6))
        SI.moss(ms,rng,((.42,.10,.46,.22),(-.50,.10,.10,.20),(.0,top+cut+.02,0,.15),(1.3,.36,.70,.14),(.1,top,.34,.14)))
    for m in ms:     # лишние вершины после разреза не нужны
        u,q=np.unique(m.f,return_inverse=True);m.v=m.v[u];m.w=m.w[u];m.f=q.reshape(-1,3)
    s.mesh(ms,.62,moss=(SI.MOSS,.955,5.),dist=.5);return s.save(f'statue{i}')
def arch():
    """обломок арки: столбы из тёсаных камней, свод обрывается, на уцелевшем клине медный глаз, по столбам плющ"""
    s=S();rng=np.random.default_rng(8800);ms=[];pil=[];w=1.35;h=1.75;X=w+.24
    for sg in(-1,1):
        ms+=[PR.block(rng,(sg*X,.10,0),(.46,.14,.46),STN[1],.05,.6,turn(rng.uniform(-3,3)),True),PR.block(rng,(sg*X,.29,0),(.39,.06,.39),STN[2],.03,.5,None,True)]
        for q in range(4): m=PR.block(rng,(sg*X+rng.uniform(-.012,.012),.52+.355*q,rng.uniform(-.012,.012)),(.30,.170,.30),STN[(q+(sg>0))%3],.040,.6,turn(rng.uniform(-3,3)),True);ms.append(m);pil.append(m)
        ms+=[PR.block(rng,(sg*X,h+.13,0),(.36,.045,.36),COP[0],.02,.4),PR.block(rng,(sg*X,h+.24,0),(.41,.070,.41),STN[2],.04,.6,turn(rng.uniform(-2,2)))]
    for q in range(9):
        a=(q+.5)/9*np.pi
        if q in(3,4,5): continue
        o=V(np.cos(a)*X,h+.30+np.sin(a)*(w+.12),0);ms.append(PR.block(rng,o,(.27,.245,.275),STN[q%3],.045,.65,R.from_euler('z',np.degrees(a),degrees=True)))
        if q in(2,6): ms+=[rod(RG,[o+V(np.cos(b)*.13,np.sin(b)*.075,.285) for b in np.linspace(0,2*np.pi,9)],[.014]*9,COP[1],B,4),rock(RG,o+V(0,0,.285),(.036,.036,.016),COP[1],B,3,j=.02,sub=0)]
    for x,z,q in((.25,.75,.24),(-.35,.95,.17),(.75,1.15,.14),(-.10,-.80,.19)): ms.append(PR.block(rng,(x,q*.55,z),(q,q*.72,q*.8),STN[int(rng.integers(3))],.04,.8,R.from_euler('yxz',(rng.uniform(0,90),rng.uniform(-18,18),rng.uniform(-14,14)),degrees=True)))
    pads(rng,ms,[ms[0],ms[8]],2,1.2,.7);s.mesh(ms,.62,dist=.5)
    for sg,n in((-1,46),(1,30)):       # плющ: лоза обвивает столб, листья сидят парами
        vine=[V(sg*X+np.cos(u*7.5)*.37,.12+u*(h+.30),np.sin(u*7.5)*.37) for u in np.linspace(0,1,15)];s.mesh([rod(RG,vine,[.022]*15,0x5E4630,B,4)],.3,dist=.3)
        for q in range(n): u=q/n;a=u*7.5+rng.uniform(-.12,.12);o=V(np.cos(a),0,np.sin(a));p=V(sg*X,.12+u*(h+.30)+rng.uniform(-.07,.07),0)+o*.39;s.leaf(p,unit(V(-np.sin(a),rng.uniform(-.9,.5),np.cos(a))),unit(o+V(0,.35,0)),rng.uniform(.13,.20),.10,hx(MO[int(rng.integers(3))],rng.uniform(.85,1.15)),o+V(0,.3,0),.12)
    return s.save('arch0')
def plaza():
    """круглая мостовая сада: плиты кольцами, кое-где выбиты, между ними трава"""
    import floor as FL
    s=S();rng=np.random.default_rng(2570);ms=[];AMB=0xF2A83C;kw=dict(bevel=.05,mott=.08,tilt=.05,rough=.012,chip=.35)
    for k,(r0,r1,n) in enumerate(((.42,1.0,7),(1.06,1.62,11),(1.68,2.22,15),(2.28,2.86,19))):
        for j in range(n):
            t=j*2*np.pi/n+.4*k
            if k>1 and rng.random()<(.06 if k==2 else .20):      # плиту вынули: щебень и мох
                for _ in range(3): a=t+rng.uniform(.05,.25);r=rng.uniform(r0+.1,r1-.1);ms.append(FL.slab(FL.poly(rng,6,.07,.06)+np.array([np.cos(a),np.sin(a)])*r,.026,STN[_%3],rng,bevel=.025,step=.9))
                a=t+.16;r=(r0+r1)/2;ms.append(FL.mound(np.array([np.cos(a),np.sin(a)])*r,.19,.15,.030,rng.random()*6,rng,(0x55583C,0x80804E),10));continue
            P=FL.ccw(FL.sector(r0,r1,t,t+2*np.pi/n,.020));col=tuple_mix(STN[int(rng.integers(3))],(.96,.80,1.0,.86)[k]*rng.uniform(.94,1.06))
            for q in(FL.split(P,rng,.012) if rng.random()<.22 else [P]): ms.append(FL.slab(q,rng.uniform(.029,.034),col,rng,**kw))
    ms.append(FL.slab(FL.poly(rng,12,.38,.38,.03),.033,tuple_mix(STN[1],1.05),rng,bevel=.05));q=np.arange(5)*np.pi/2
    ms+=FL.groove(np.c_[np.cos(q),np.sin(q)]*.20,.022,.036,AMB,.7,0x4A4034,False,.003)
    for r,n in((1.03,3),(2.25,5)):
        for i in range(n): a=i*2*np.pi/n+.3;ms+=FL.groove(FL.arc(r,a,a+2*np.pi/n-rng.uniform(.10,.5)),.024,.012,AMB,.5,0x4A4034,lift=.010)
    s.mesh(ms,.25,dist=.2);return s.save('plaza0')
ALL=dict(wall0=(wall,0),wall1=(wall,1),blocks0=(blocks,),scraps=(scraps,),arch0=(arch,),plaza0=(plaza,),**{f'statue{i}':(statue,i) for i in range(4)})
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
