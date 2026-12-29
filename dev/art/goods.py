"""Витрина лавки: наборы кристаллов, силы и душ объёмными предметами, от горсти до вагонетки.
Это только картинки для кнопок, в самой игре таких моделей нет. goods.py ПАПКА [имена], снимает их goods.sh."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from village import *
from hero_defs import crystal
CR=(0x3FCFD4,0x7DEDEA,0x2BB2C4,0x55DADB);GO=0xF0B63C;GO2=0xD9952A;BL=0xC9D5E2;BL2=0xF2F7FC
rot=lambda x,y,z:R.from_euler('xyz',[x,y,z],degrees=True)
def ring(r,h,n=10,sz=1.,ph=0): q=np.arange(n)*2*np.pi/n+ph;return np.c_[np.cos(q)*r,np.full(n,h),np.sin(q)*r*sz]
def gem(c,r,q,col,em=.30):
    """огранённый камень, как на значке кристалла: площадка, пояс и остриё"""
    m=loft(RG,[ring(r*.58,r*.42,8),ring(r,.05*r,8),ring(r*.52,-r*.55,8),ring(.004,-r*1.12,8)],col,B,em=em,crease=4)
    g=np.random.default_rng(int(abs(c[0]*977+c[2]*571+c[1]*313)*10)).random(len(m.fc));m.fc=np.clip(m.fc*(.86+.30*g[:,None])+(g>.86)[:,None]*.22,0,1);return move([m],q,c)[0]
def heap(rng,n,R0,H0,r,c=(0,0,0),em=.30,floor=0):
    """горка камней: снизу широкая, кверху сходится, камни смотрят в разные стороны"""
    o=[];c=V(*c)
    for i in range(n):
        u=(i+.5)/n;h=H0*(1-u)**.9;a=i*2.399963+.4;d=R0*np.sqrt(u);s=r*rng.uniform(.82,1.2)*(1.12 if i<2 else 1)
        p=c+V(np.cos(a)*d,max(floor,h)+s*.55,np.sin(a)*d);o.append(gem(p,s,rot(rng.uniform(-55,55),rng.uniform(0,360),rng.uniform(-55,55)),CR[int(rng.integers(4))],em))
    return o
def core(R0,H0,c=(0,0,0),col=0x1A7C90): return move([loft(RG,[ring(R0,0,12),ring(R0*.86,H0*.4,12),ring(R0*.5,H0*.8,12),ring(.01,H0,12)],col,B,em=.1)],None,c)
# --- кристаллы
def crystals1():
    rng=np.random.default_rng(11);return [gem(V(x,y,z),r,rot(*q),CR[i]) for i,(x,y,z,r,q) in enumerate(((-.30,.22,.08,.27,(18,10,14)),(.30,.21,.10,.26,(20,40,-18)),(.0,.50,-.06,.34,(24,0,4))))]
def crystals2():
    rng=np.random.default_rng(12);return core(.40,.36)+heap(rng,24,.62,.62,.185)
def crystals3():
    """мешок, из которого сыплются камни"""
    rng=np.random.default_rng(13);S1,S2=0xB98A55,0x9A6F42;pr=((.34,0),(.52,.10),(.56,.30),(.47,.52),(.36,.66),(.43,.78),(.36,.74))
    o=[loft(RG,[ring(r*(1+.0*i),h,14)*V(1,1,.88) for i,(r,h) in enumerate(pr)],[S1,S1,S1,S1,S2,S1][:len(pr)-1],B,crease=40)]
    k=len(o[0].fc);w=np.arange(k)%14;o[0].fc=np.clip(o[0].fc*(1+.09*np.sin(w*2.6)[:,None]),0,1)
    o+=[loft(RG,[ring(.385,.63,14)*V(1,1,.88),ring(.385,.69,14)*V(1,1,.88)],0xE4C27A,B,cap=False),rod(RG,[V(.30,.66,.22),V(.36,.60,.32),V(.34,.46,.40)],[.03,.028,.012],0xE4C27A,B,5)]
    o+=heap(rng,10,.27,.20,.15,(0,.72,0))
    # нашивка с кристаллом
    o+=[gem(V(0,.32,.50),.16,rot(90,0,0),CR[0],.4)]
    o+=[gem(V(x,.13,z),r,rot(rng.uniform(-40,40),rng.uniform(0,360),rng.uniform(-40,40)),CR[i%4]) for i,(x,z,r) in enumerate(((-.62,.22,.16),(-.40,.50,.13),(.62,.18,.17),(.44,.50,.14),(.12,.64,.12)))];return o
def crystals4():
    """корзина с ручкой, гружённая доверху"""
    rng=np.random.default_rng(14);o=[];W=(0xC08A4A,0xA3713A)
    for i in range(6):
        h=.03+.085*i;r=.42+.035*i;o.append(loft(RG,[ring(r,h,20),ring(r+.028,h+.045,20),ring(r+.01,h+.09,20)],W[i%2],B,cap=False,crease=20))
        k=np.arange(len(o[-1].fc))//2%20;o[-1].fc=np.clip(o[-1].fc*np.where((k+i)%2,1.12,.84)[:,None],0,1)
    o+=[loft(RG,[ring(.40,.0,16),ring(.40,.03,16)],W[1],B),loft(RG,[ring(.655,.53,20),ring(.69,.57,20),ring(.655,.62,20),ring(.58,.60,20),ring(.56,.50,20)],0xD9A65C,B,cap=False)]
    a=np.linspace(-.05,np.pi+.05,13);o.append(rod(RG,[V(np.cos(q)*.64,.56+np.sin(q)*.74,0) for q in a],[.045]*13,0xB07C40,B,6))
    for q in a[1:-1:2]: o.append(rod(RG,[V(np.cos(q-.05)*.64,.56+np.sin(q-.05)*.74,0),V(np.cos(q+.05)*.64,.56+np.sin(q+.05)*.74,0)],[.056,.056],GO,B,6))
    o+=core(.50,.20,(0,.52,0))+heap(rng,26,.52,.42,.170,(0,.50,0));o+=[gem(V(x,.14,z),r,rot(rng.uniform(-40,40),rng.uniform(0,360),rng.uniform(-40,40)),CR[i%4]) for i,(x,z,r) in enumerate(((-.72,.30,.17),(.70,.34,.18),(-.42,.66,.14),(.36,.70,.15)))];return o
def crystals5():
    """раскрытый кованый сундук"""
    import gear;rng=np.random.default_rng(15);b=gear.hoard();l=gear.lid();l.v=E(-108,0,0).apply(l.v)+V(0,.41,-.36);o=[b,l]
    o+=core(.34,.16,(0,.40,0))
    for i,m in enumerate(heap(rng,26,.46,.36,.150,(0,.38,0))): m.v=(m.v-V(0,.38,0))*V(1,1,.72)+V(0,.38,0);o.append(m)
    o+=[gem(V(x,.13,z),r,rot(rng.uniform(-40,40),rng.uniform(0,360),rng.uniform(-40,40)),CR[i%4]) for i,(x,z,r) in enumerate(((-.66,.42,.17),(.64,.46,.18),(-.34,.62,.14),(.10,.60,.16),(.36,.72,.13),(-.80,.12,.13)))];return o
def crystals6():
    """вагонетка из каменоломни с горой камней"""
    rng=np.random.default_rng(16);ms=[];q=lambda y,x,z:np.array([V(-x,y,-z),V(x,y,-z),V(x,y,z),V(-x,y,z)]);W=0x8A5A34
    for z in(-.40,.40): ms.append(loftbox3(RG,V(0,.05,z),V(1.05,.035,.035),0x9AA6B4,B))
    for x in(-.75,-.25,.25,.75): ms.append(loftbox3(RG,V(x,.015,0),V(.075,.03,.56),0x6B4630,B))
    ms.append(loft(RG,[q(.28,.52,.32),q(.78,.74,.48),q(.785,.68,.42),q(.60,.62,.38)],[W,GO,0x2A2422],B,crease=20))
    for y,x,z in((.34,.555,.345),(.74,.735,.475)): ms.append(loft(RG,[q(y-.035,x-.006,z-.006),q(y+.035,x+.018,z+.018)],GO,B,cap=False))
    for sg in(-1,1):
        for x in(-.36,.36): ms+=wheel(V(x,.22,sg*.38),.17,ax=V(0,0,1),col=0x5A6474,rim=0xB9C4D0,w=.035,n=12,spokes=2)
        ms.append(loftbox3(RG,V(sg*.0,.54,.46),V(.05,.22,.022),GO2,B)) if sg>0 else None
        ms.append(loftbox3(RG,V(sg*.46,.54,.45),V(.035,.22,.022),GO2,B))
    ms=[m for m in ms if m is not None]+[gem(V(0,.54,.50),.17,rot(90,0,0),CR[1],.45)]
    ms+=core(.50,.34,(0,.72,0))
    for m in heap(rng,40,.62,.62,.185,(0,.68,0)): m.v=(m.v-V(0,.7,0))*V(1.05,1,.72)+V(0,.7,0);ms.append(m)
    ms+=[gem(V(x,.16,z),r,rot(rng.uniform(-40,40),rng.uniform(0,360),rng.uniform(-40,40)),CR[i%4]) for i,(x,z,r) in enumerate(((-.86,.52,.18),(.84,.56,.19),(-.40,.74,.15),(.34,.78,.16)))];return ms
# --- сила: мечи, стрелы, посохи
def sword(at,q,k=1.,grip=0x5A3424):
    """клинок остриём вверх, рукоять в нуле"""
    y=V(0,1,0);x=V(1,0,0);o=[rod(RG,[V(0,-.20,0),V(0,.0,0)],[.032,.028],grip,B,6),rod(RG,[V(0,-.27,0),V(0,-.23,0),V(0,-.19,0)],[.02,.052,.02],GO,B,7),loftbox3(RG,V(0,.02,0),V(.17,.034,.045),GO,B),rod(RG,[V(0,.02,.03),V(0,.02,.065)],[.035,.02],0xFF7A3C,B,6,em=.5)]
    o.append(blade(RG,V(0,.05,0),y,x,.95,.075,.030,0xAEBBCB,BL2,B,tip=.24));o.append(blade(RG,V(0,.06,0),y,x,.62,.018,.040,0x8FA0B4,0xC9D5E2,B,tip=.4))
    for m in o: m.v=m.v*k
    return move(o,q,at)
def arrow(at,q,k=1.,fl=0xD8432E,L=1.05):
    o=[rod(RG,[V(0,0,0),V(0,L,0)],[.018,.018],0xC79A62,B,6),rod(RG,[V(0,L-.03,0),V(0,L+.02,0),V(0,L+.17,0)],[.022,.062,.002],0xE4EBF2,B,4,crease=5)]
    for j in range(3):
        a=j*2.0944+.5;d=V(np.cos(a),0,np.sin(a));v=np.array([V(0,.02,0)+d*.015,V(0,-.03,0)+d*.10,V(0,.20,0)+d*.10,V(0,.30,0)+d*.015]);n=np.cross(d,V(0,1,0))*.006;v=np.vstack([v-n,v+n]);o.append(M(v,[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],np.tile(hexc(fl),(4,1)),wrow(RG,8,B),np.full(4,.45),5))
    for m in o: m.v=m.v*k
    return move(o,q,at)
def staff(at,q,k=1.,orb=0x9A62E0,hi=0xC79BFF):
    o=[rod(RG,[V(0,-.55,0),V(.01,-.2,0),V(-.01,.2,0),V(0,.55,0)],[.030,.034,.034,.042],0x7A4A2A,B,7)]
    for j in range(3): a=j*2.0944;c=np.cos(a);s=np.sin(a);o.append(rod(RG,[V(0,.50,0),V(.12*c,.60,.12*s),V(.17*c,.74,.17*s),V(.10*c,.88,.10*s)],[.030,.030,.024,.004],0x8E5A34,B,5))
    o+=[rod(RG,[V(0,.40,0),V(0,.45,0),V(0,.50,0)],[.04,.062,.04],GO,B,8),gem(V(0,.74,0),.155,rot(0,0,0),orb,.55)]
    for m in o: m.v=m.v*k
    return move(o,q,at)
def tub(k=1.,col=0x8A5A34): return barrel(0,0,0,1.55*k,col,0xC8A24A)
def melee1(): return sword((0,.1,0),rot(0,0,-38),1.1)
def melee2(): return sword((-.34,.10,.06),rot(0,0,-36),1.1)+sword((.34,.10,-.06),rot(0,0,36),1.1)
def melee3():
    o=tub(1.05)
    for x,z,a,b in((-.16,-.10,20,-8),(.17,-.12,-20,-8),(0,.0,0,-4),(-.20,.13,34,8),(.21,.13,-34,8)): o+=sword((x,.88,z),rot(b,0,a),.86)
    return o
def ranged1(): return arrow((-.36,.0,0),rot(0,0,-38),1.15)
def bow(at,q,k=1.):
    a=np.linspace(-1.15,1.15,11);p=[V(np.cos(t)*.62-.28,np.sin(t)*.72,0) for t in a];o=[rod(RG,p,[.014,.028,.036,.040,.044,.046,.044,.040,.036,.028,.014],0xB06A32,B,6),rod(RG,[p[4]*1.0,p[5],p[6]],[.056,.058,.056],0x5A3424,B,7),rod(RG,[p[0],V(p[0][0],0,0),p[-1]],[.009,.009,.009],0xF1E6CF,B,4)]
    for m in o: m.v=m.v*k
    return move(o,q,at)
def ranged2(): return bow((.10,.62,-.08),rot(0,0,38),1.12)+arrow((-.42,.10,.10),rot(0,0,-42),1.1)+arrow((-.22,.0,.14),rot(0,0,-30),1.1,0x3F9BF0)
def ranged3():
    """колчан со стрелами на бочке и лук рядом"""
    o=[loft(RG,[ring(.20,0,12),ring(.27,.10,12),ring(.30,.55,12),ring(.33,.86,12),ring(.29,.86,12),ring(.27,.6,12)],[0x8E4A2E,0x8E4A2E,0x9C5636,GO,0x3A2418],B,crease=30)]
    for h,r in((.12,.285),(.50,.305),(.80,.335)): o.append(loft(RG,[ring(r,h-.035,12),ring(r+.006,h+.035,12)],GO,B,cap=False))
    o.append(gem(V(0,.42,.31),.10,rot(90,0,0),0x5CC46A,.4));C=(0xD8432E,0x3F9BF0,0xF0B63C,0x5CC46A)
    for i,(x,z,a,b) in enumerate(((-.15,-.08,14,-6),(.14,-.08,-14,-6),(0,-.12,2,-8),(-.08,.06,7,4),(.10,.07,-9,5),(-.20,.04,22,2),(.21,.03,-22,2))): 
        m=arrow((0,0,0),None,.98,C[i%4],1.0);
        for t in m: t.v=(t.v-V(0,1.0,0))*V(1,-1,1);t.f=np.asarray(t.f)[:,::-1]
        o+=move(m,rot(b,0,a),(x,.40,z))
    o=move(o,rot(0,0,8),(.16,0,.08));return bow((-.20,.72,-.26),rot(0,0,14),1.2)+o
def magic1(): return staff((0,.42,0),rot(0,0,-36),1.05)
def magic2(): return staff((-.04,.45,.06),rot(0,0,-34),1.05)+staff((.04,.45,-.06),rot(0,0,34),1.05,0x3F9BF0,0x8FCBFF)
def book(at,q,col):
    o=[loftbox3(RG,V(0,.0,0),V(.34,.022,.25),col,B),loftbox3(RG,V(.012,.085,0),V(.315,.066,.225),0xF1E6CF,B),loftbox3(RG,V(0,.17,0),V(.34,.022,.25),col,B),rod(RG,[V(-.33,.085,-.25),V(-.33,.085,.25)],[.10,.10],col,B,8)]+[loftbox3(RG,V(.27,.085,sz*.19),V(.075,.112,.045),GO,B) for sz in(-1,1)];return move(o,q,at)
def magic3():
    """книги, шар на подставке и посохи за ними"""
    o=book((0,.02,.02),rot(0,8,0),0x5A3FA6)+book((.02,.22,.0),rot(0,-10,0),0x2F7FC4);o+=staff((-.34,.62,-.30),rot(-6,0,16),.98)+staff((.36,.62,-.30),rot(-6,0,-16),.98,0x3F9BF0)
    o+=[rod(RG,[V(0,.42,0),V(0,.47,0),V(0,.53,0)],[.21,.15,.19],GO,B,10),sculpt(RG,[ell(V(0,.76,0),(.27,.27,.27),0x9A62E0,B)],.03,900,em=.45),sculpt(RG,[ell(V(-.12,.88,.20),(.07,.05,.04),0xF6EAFF,B,rot=rot(0,0,35))],.02,60,em=.9)];return o
# --- здоровье: сердца и зелья
def heart(c,r,q=None,col=0xF0394C,em=.22):
    P=[]
    for s in(-1,1): P+=[cone(V(s*.36,.30,0),V(0,-.62,0),.46,.05,col,B,k=.10,flat=(1,1,.74)),ell(V(s*.40,.34,0),(.47,.45,.36),col,B,k=.10)]
    m=sculpt(RG,P,.075,900,em=em);m.v=m.v*r
    y=m.v[m.f].mean(1);m.fc=np.clip(m.fc*(1+.22*np.clip(y[:,1:2]/r,-.7,.7)),0,1);g=[m];g.append(sculpt(RG,[ell(V(-.44,.50,.33)*r,(.15*r,.085*r,.05*r),0xFFE3E6,B,rot=rot(0,0,32))],.03*r+.004,90,em=.8));return move(g,q,c)
def hp1(): return heart((0,.5,0),.62)
def hp2(): return heart((-.30,.46,.02),.50,rot(0,0,12))+heart((.34,.54,-.10),.56,rot(0,0,-14))
def hp3():
    """золотая чаша, полная сердец"""
    o=[loft(RG,[ring(.34,0,14),ring(.30,.06,14),ring(.10,.13,14),ring(.09,.24,14),ring(.34,.34,14),ring(.58,.52,14),ring(.66,.74,14),ring(.60,.74,14),ring(.50,.56,14)],[GO2,GO,GO,GO2,GO,GO,0xFFD978,GO2],B,crease=30)]+[gem(V(np.sin(a)*.585,.56,np.cos(a)*.585),.075,rot(80,np.degrees(a),0),0xF0394C,.5) for a in(-.9,-.3,.3,.9)]
    for x,y,z,r,a in((-.30,.86,.18,.30,14),(.32,.86,.16,.30,-16),(0,.84,.34,.27,3),(-.18,1.10,-.10,.32,10),(.22,1.12,-.08,.32,-12),(.02,1.36,.02,.34,2)): o+=heart((x,y,z),r,rot(-8,0,a))
    return o
def potion(at,k=1.,q=None,col=0x4FD46A,em=.35):
    """круглый флакон с зелёным зельем и крестом восстановления"""
    g=(0xD8F3EE,)
    o=[sculpt(RG,[ell(V(0,.40,0),(.42,.40,.40),col,B,k=.05),cone(V(0,.70,0),V(0,.96,0),.155,.135,0xBFE9DE,B,k=.05)],.045,900,em=em),loft(RG,[ring(.17,.93,12),ring(.19,.96,12),ring(.19,1.02,12),ring(.16,1.05,12)],0xE7F6F2,B),rod(RG,[V(0,1.0,0),V(0,1.12,0),V(0,1.20,0)],[.115,.125,.10],0xB07C40,B,8),loft(RG,[ring(.172,.80,12),ring(.172,.87,12)],GO,B,cap=False)]
    y=o[0].v[o[0].f].mean(1);o[0].fc=np.clip(o[0].fc*(1+.30*(y[:,1:2]-.40)),0,1);o+=[loftbox3(RG,V(0,.40,.40),V(.17,.058,.035),0xF4FFF4,B),loftbox3(RG,V(0,.40,.40),V(.058,.17,.035),0xF4FFF4,B),sculpt(RG,[ell(V(-.24,.60,.24),(.075,.05,.04),0xF4FFF4,B,rot=rot(0,0,40))],.02,60,em=.9)]
    for m in o: m.v=m.v*k
    return move(o,q,at)
def regen1(): return potion((0,0,0),.85)
def regen2(): return potion((-.36,0,.06),.86,rot(0,10,6))+potion((.36,0,-.06),1.0,rot(0,-10,-5))
def regen3():
    o=[];c=0xA87B4C;ms=[]
    for y in(.06,.21,.36): ms+=[box((0,y,sz*.46),(.86,.066,.035),tuple_mix(c,1+.06*(y>.1)),0) for sz in(-1,1)]+[box((sx*.84,y,0),(.035,.066,.46),tuple_mix(c,.9),0) for sx in(-1,1)]
    ms+=[box((sx*.80,.23,sz*.46),(.07,.24,.055),0x8A5A34,0) for sx in(-1,1) for sz in(-1,1)]+[box((0,.02,0),(.84,.03,.45),0x6B4630,0),box((0,.21,.50),(.17,.17,.012),0xF4EAD2,0),box((0,.21,.516),(.11,.035,.01),0x3FAE58,0),box((0,.21,.516),(.035,.11,.01),0x3FAE58,0)]
    for x,z,k in((-.54,-.14,.80),(.0,-.18,.90),(.54,-.14,.80),(-.28,.18,.70),(.28,.18,.70)): ms+=potion((x,.14,z),k,rot(0,x*20,-x*6))
    return ms
# --- души: огоньки с глазами, фонарь, банка и котёл
SL=(0x1FA9CC,0x3CD0E6,0x9AF6FA)
def soul(c,r,q=None,lean=.16):
    P=[ell(V(0,0,0),(.46,.46,.42),SL[0],B,k=.16),cone(V(0,.20,0),V(lean,.86,0),.34,.03,SL[0],B,k=.16),cone(V(-.16,.18,0),V(-.40,.56,0),.18,.02,SL[0],B,k=.10)];m=sculpt(RG,P,.07,900,em=.62)
    y=m.v[m.f].mean(1);w=np.clip((.55-np.hypot(y[:,0],y[:,1]+.02))/.40,0,1)*np.clip(y[:,2]*3,0,1);t=np.clip(y[:,1:2]*.55,0,.5);m.fc=np.clip(m.fc*(1-t)+hexc(SL[1])*t,0,1);m.fc=m.fc*(1-w[:,None]*.92)+hexc(0xE2FFFF)*w[:,None]*.92
    o=[m]+[sculpt(RG,[ell(V(s*.145,.02,.385),(.066,.105,.05),0x0F3F55,B)],.03,90) for s in(-1,1)]
    for t in o: t.v=t.v*r
    return move(o,q,c)
def souls1(): return soul((0,.45,0),1.)
def souls2(): return soul((-.40,.40,.10),.72,rot(0,8,6),.1)+soul((.42,.40,.08),.72,rot(0,-8,-6),.24)+soul((.02,.88,-.14),.86,rot(0,0,2))
def souls3():
    """фонарь, набитый огоньками"""
    I=0x4A5468;o=[loft(RG,[ring(.62,0,8),ring(.66,.06,8),ring(.60,.14,8)],[I,GO2],B),loft(RG,[ring(.60,1.22,8),ring(.68,1.28,8),ring(.40,1.52,8),ring(.12,1.62,8),ring(.10,1.70,8)],[GO2,I,I,GO],B)]
    for i in range(8):
        if i%2==0: a=i*np.pi/4;o.append(rod(RG,[V(np.cos(a)*.57,.12,np.sin(a)*.57),V(np.cos(a)*.57,1.24,np.sin(a)*.57)],[.035,.035],GO2,B,5))
    a=np.linspace(0,np.pi,9);o.append(rod(RG,[V(np.cos(t)*.20,1.68+np.sin(t)*.26,0) for t in a],[.032]*9,GO,B,6))
    for x,y,z,r in((-.22,.40,.16,.46),(.24,.42,.12,.46),(0,.84,.02,.52)): o+=soul((x,y,z),r,rot(0,x*20,0))
    return o+soul((-.80,.20,.36),.42,rot(0,14,10))+soul((.82,.22,.34),.44,rot(0,-14,-8))
def souls4():
    """котёл, через край которого лезут души"""
    I=0x3E4658;o=[loft(RG,[ring(.20,.10,14),ring(.52,.16,14),ring(.74,.40,14),ring(.76,.66,14),ring(.62,.88,14),ring(.70,.94,14),ring(.72,1.0,14),ring(.62,1.0,14),ring(.55,.90,14)],[I,I,I,I,GO2,GO,GO,0x1A2A36],B,crease=34),loft(RG,[ring(.55,.90,14),ring(.01,.96,14)],SL[1],B,em=.9)]
    for a in(.5,2.64,4.71): o.append(rod(RG,[V(np.cos(a)*.44,.26,np.sin(a)*.44),V(np.cos(a)*.58,.0,np.sin(a)*.58)],[.09,.05],I,B,6))
    for s in(-1,1): t=np.linspace(-1.2,1.2,7);o.append(rod(RG,[V(s*(.72+np.cos(q)*.16),.62+np.sin(q)*.16,0) for q in t],[.032]*7,GO,B,5))
    o.append(gem(V(0,.54,.75),.13,rot(90,0,0),SL[1],.7))
    for x,y,z,r in((-.36,1.10,.14,.46),(.38,1.12,.12,.46),(.0,1.16,.30,.46),(-.20,1.44,-.10,.50),(.26,1.46,-.12,.50),(.02,1.80,.0,.52)): o+=soul((x,y,z),r,rot(-6,x*24,-x*14))
    return o+soul((-.92,.22,.42),.42,rot(0,16,10))+soul((.94,.24,.40),.42,rot(0,-16,-10))
# --- VIP: карты пяти достоинств, клевер удачи, сундук дня, место в отряде
def slab(pts,z0,z1,col,side=None,bev=.02):
    """плоская фигура толщиной z0..z1 со скошенной кромкой, лицом к зрителю"""
    p=np.array(pts,float);c=p.mean(0);k=lambda s:c+(p-c)*s;L=lambda q,z:np.c_[q,np.full(len(q),z)]
    w=np.abs(p-c).max();return loft(RG,[L(k(1-bev/w),z0),L(p,z0+bev),L(p,z1-bev),L(k(1-bev/w),z1)],[side or col,side or col,col],B,crease=20)
def rounded(w,h,r,n=5):
    o=[]
    for cx,cy,a0 in((w-r,h-r,0),(r-w,h-r,90),(r-w,r-h,180),(w-r,r-h,270)):
        for i in range(n+1): a=np.radians(a0+90*i/n);o.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    return o
def crowned(z,col,hi,stone,k=1.,cy=0.):
    """выпуклая корона из значка VIP"""
    tips=((-.41,.14),(.41,.14),(0,.25));o=[] # три зубца внахлёст, средний чуть впереди
    for tri,d in((((-.34,-.18),(.12,-.18),tips[0]),0),(((-.12,-.18),(.34,-.18),tips[1]),.004),(((-.27,-.18),(.27,-.18),tips[2]),.016)): o.append(slab([(x*k,y*k+cy) for x,y in tri],z-.01,z+.05+d,col,bev=.012))
    o.append(slab([(x*k,y*k+cy) for x,y in((-.36,-.27),(.36,-.27),(.36,-.18),(-.36,-.18))],z-.01,z+.07,hi,bev=.012))
    o+=[sculpt(RG,[ell(V(x*k,y*k+.03+cy,z+.03),(.06*k,.06*k,.05*k),hi,B)],.02*k,120) for x,y in tips];o.append(gem(V(0,-.055*k+cy,z+.05),.075*k,rot(90,0,0),stone,.6));return o
CARDS=((0x6B7788,0x8E9BAD,0x55606F,0x9AA7B8,0x7C8796),(0xB9713C,0xE39A5C,0x96562A,0xF0B27C,0xFF7A4A),(0x9FB0C6,0xE2EAF4,0x7F90A8,0xF7FBFF,0x55B4FF),(0xF0B63C,0xFFDC74,0xD9952A,0xFFF0B0,0xFF4A5E),(0x5B3FB4,0x7E62DC,0xF0B63C,0xFFDC74,0x66F0FF))
def card(i):
    base,face,rim,crown,stone=CARDS[i];o=[slab(rounded(.62,.80,.13),-.05,.05,rim,bev=.03),slab(rounded(.54,.72,.09),.03,.075,base,bev=.012),slab(rounded(.49,.67,.07),.06,.09,face,bev=.012)]
    o+=crowned(.09,crown,crown,stone,.92,.20)
    o.append(slab(rounded(.40,.13,.05),.08,.12,base,bev=.012));o[-1].v[:,1]-=.42
    # внизу гладкое поле под номер уровня, его пишет игра
    for sx in(-1,1):
        for sy in(-1,1): o.append(gem(V(sx*.52,sy*.70,.05),.062,rot(90,0,0),stone,.5) if i>1 else stud(V(sx*.52,sy*.70,.05),.04,crown))
    return o
def stud(c,r,col): return rod(RG,[c-V(0,0,.02),c+V(0,0,.03),c+V(0,0,.045)],[r,r,r*.4],col,B,8)
def vip_card0(): return card(0)
def vip_card1(): return card(1)
def vip_card2(): return card(2)
def vip_card3(): return card(3)
def vip_card4(): return card(4)
def vip_luck():
    """клевер с четырьмя листьями на золотой монете"""
    o=[]
    for a in(45,135,225,315):
        l=heart((0,.0,0),.36,None,0x46B84C,.18);l[0].v[:,2]*=.55;q=rot(0,0,a)
        for m in l: m.v=m.v+V(0,.30,0)
        o+=[m for m in move(l,q,(0,.62,.14))]
    a=np.arange(20)*np.pi/10;o.append(slab([(np.cos(t)*.72,np.sin(t)*.72+.62) for t in a],-.10,.02,GO,GO2,bev=.03));o.append(slab([(np.cos(t)*.60,np.sin(t)*.60+.62) for t in a],-.02,.04,0xD9952A,bev=.012))
    o.append(rod(RG,[V(.02,.60,.16),V(.10,.30,.18),V(.24,.02,.16)],[.035,.035,.05],0x2F8C3C,B,6));o.append(stud(V(0,.62,.24),.07,0xFFE58A));return o
def vip_daily():
    """сундук дня: раскрыт, полон камней, над ним корона"""
    import gear;rng=np.random.default_rng(21);b=gear.hoard(1);l=gear.lid(1);l.v=E(-104,0,0).apply(l.v)+V(0,.41,-.36);o=[b,l]
    o+=core(.34,.16,(0,.40,0))
    for m in heap(rng,24,.46,.30,.145,(0,.38,0)): m.v=(m.v-V(0,.38,0))*V(1,1,.72)+V(0,.38,0);o.append(m)
    c=crowned(0,GO,0xFFDC74,0xFF4A5E,.78);o+=move(c,rot(-14,0,0),(0,.86,.30))
    return o+[gem(V(x,.13,z),r,rot(rng.uniform(-40,40),rng.uniform(0,360),rng.uniform(-40,40)),CR[i%4]) for i,(x,z,r) in enumerate(((-.70,.36,.15),(.68,.40,.16),(.38,.62,.13)))]
def vip_slot():
    """ещё один боец: силуэт за щитом и золотой плюс"""
    D,D2=0x5C86BE,0x86AEE2
    o=[sculpt(RG,[ell(V(0,1.12,0),(.27,.31,.26),D2,B,k=.05),cone(V(0,.70,0),V(0,.24,0),.15,.13,D,B,k=.08),ell(V(0,.42,0),(.52,.36,.27),D,B,k=.12),ell(V(-.40,.50,0),(.20,.20,.20),D2,B,k=.10),ell(V(.40,.50,0),(.20,.20,.20),D2,B,k=.10)],.06,1500)]
    for x,y in((.10,.32),(.32,.10)): p=slab([(-x,-y),(x,-y),(x,y),(-x,y)],-.06,.06 if x<y else .059,0xFFD24A,GO2,bev=.025);o.append(move([p],None,(.40,.28,.42))[0])
    return o
# имя: (как собрать, поворот к зрителю, наклон)
GOODS={**{f'crystals{i}':(y,p) for i,(y,p) in enumerate(((0,10),(0,20),(-12,16),(-10,18),(-20,18),(-24,16)),1)},'melee1':(0,0),'melee2':(0,0),'melee3':(0,12),'ranged1':(0,0),'ranged2':(0,0),'ranged3':(0,8),'magic1':(0,0),'magic2':(0,0),'magic3':(-6,14),'hp1':(-12,0),'hp2':(-6,0),'hp3':(0,12),'regen1':(-10,6),'regen2':(0,6),'regen3':(-10,14),'souls1':(0,0),'souls2':(0,0),'souls3':(-8,8),'souls4':(0,10),**{f'vip_card{i}':(-14,-4) for i in range(5)},'vip_luck':(-10,0),'vip_daily':(-16,18),'vip_slot':(-10,4)}
def shown(n):
    """вещь лицом к зрителю, вписанная в единичный квадрат: так её снимает view.js"""
    yaw,pitch=GOODS[n];m=M.join(flatl(globals()[n]()));m.v=R.from_euler('x',pitch,degrees=True).apply(R.from_euler('y',yaw,degrees=True).apply(m.v));lo,hi=m.v.min(0),m.v.max(0);m.v=(m.v-(lo+hi)/2)/(hi-lo)[:2].max();m.v[:,1]+=.5
    s=S();s.mesh(m,.55,dist=.12);return s.save('pack_'+n)
if __name__=='__main__':
    import props
    props.OUT=sys.argv[1];os.makedirs(props.OUT+'/env',exist_ok=True)
    with ProcessPoolExecutor(4,initializer=lambda p:setattr(props,'OUT',p),initargs=(props.OUT,)) as ex: print([r[0] for r in ex.map(shown,sys.argv[2:] or GOODS)])
