"""Срубленное: бревно, самородок, ледяной кристалл, плод кактуса, осколок обсидиана, шляпка светляка.
Вылетают из добычи после последнего удара и летят к отряду, см. Game/Thicket.cs. Середина вещи в начале координат. python harvest.py [имена], потом lean.py и press.py"""
from lodes import *
def out(n,ms): s=S();s.mesh(ms,.3,dist=.2);return s.save('loot_'+n)
def fir():
    """бревно: кора продольными бороздами, спил с кольцами, обрубок сука и зубчатые веточки, как у самой ели"""
    rng=np.random.default_rng(3);n=15;L=.36;P=[V(q,.014*np.sin(i*2.1),.012*np.cos(i*1.7)) for i,q in enumerate((-L,-L*.4,L*.3,L))];dk=0x4E3424;lt=0x9A6A46
    ring_=lambda p,r:np.array([p+V(0,np.cos(a),np.sin(a))*r*(1.05 if j%2 else .93) for j,a in enumerate(np.arange(n-1)*2*np.pi/(n-1))])
    body=loft(RG,[ring_(p,r) for p,r in zip(P,(.150,.146,.142,.147))],[dk]*3,B,crease=24);c=body.v[body.f]-body.v[body.f].mean(1,keepdims=True)
    h=np.hypot(body.v[:,1],body.v[:,2]);t=np.clip((h[body.f]-.132)/.022,0,1)[...,None];z=(1+(rng.random(n*4)-.5)*.22)[(np.arange(len(body.f))//2)%(n-1)][:,None,None]      # борозда тёмная, гребень коры светлый
    body.cc=np.clip((hexc(dk)*(1-t)+hexc(lt)*t)*z,0,1);o=[body]
    for q in(1,-1):
        e=P[-1] if q>0 else P[0]
        o+=[rod(RG,[e+V(q*.010*k,0,0),e+V(q*.010*(k+1),0,0)],[r,r],h_,B,14,crease=5) for k,(r,h_) in enumerate(((.134,0xF4D49C),(.108,0xD9A25E),(.086,0xF0CB90),(.058,0xD29A58),(.034,0xEFC88C)))]
    o+=[rod(RG,[V(-.10,.10,.03),V(-.07,.20,.06),V(-.055,.255,.075)],[.052,.042,.036],[dk,lt],B,7,crease=24),rod(RG,[V(-.055,.253,.075),V(-.052,.262,.077)],[.031,.028],0xF4D49C,B,7,crease=5)]
    for d,w,k in(((.55,.80,.25),.30,1.05),((-.15,.95,-.55),.27,.92),((.85,.45,-.35),.25,1.14)): o.append(G.paw(RG,V(.13,.11,-.02),d,w,.115,.10,0x4C9A48,0xB2E27A,k,B,3,0.,.10))
    return out('fir',o)
def copper():
    rng=np.random.default_rng(5);return out('copper',[q for q in crown(rng,(0,-.08,0),.25)]+[rock(RG,V(-.05,-.15,.02),(.20,.10,.17),SL[1],B,61,j=.18,sub=1,bev=.7)])
def gemlike(name,L,**k):
    rng=np.random.default_rng(7);o=[]
    for (d,l,r0),c in zip((((.12,1,.05),.62,.125),((-.55,1,.25),.40,.085),((.62,1,-.2),.36,.08)),L): o.append(shard(rng,(d[0]*.10,-.24,d[2]*.12),d,l,r0,**(k|dict(c))));o.append(shard(rng,(d[0]*.10,-.22,d[2]*.12),(-d[0]*.4,-1,-d[2]*.4),l*.26,r0*.86,**(k|dict(c))))
    return out(name,o)
def rime(): return gemlike('rime',ICE,ems=(.55,.40,.26,.20,.30),n=6,tip='point',flat=1.,face=.17)
def glass(): return gemlike('glass',OBS,ems=(1.,.62,.26,.10,.08),n=5)
def bloom():
    """плод кактуса: малиновый, с зелёными чешуйками и цветком на макушке"""
    P=[(0,-.27,0),(0,-.20,0),(0,-.06,0),(0,.08,0),(0,.19,0),(0,.23,0)];o=G.ribbed(RG,P,[.02,.13,.195,.185,.12,.05],B,0xE8437F,8);hi=hexc(0xFF8AB0);m=o[0]
    for i in range(0,len(m.f),2): m.fc[i]=hexc(0xE8437F)*.55+hi*.45
    for i in range(7): a=i*2.4;y=-.12+.045*i;q=.185*np.cos(np.clip(y/.30,-1,1)*1.2);o.append(G.bough(RG,V(np.cos(a)*q,y,np.sin(a)*q),V(np.cos(a)*.55,.75,np.sin(a)*.55),.12,.032,0x8FD06A,B,1.25,.008))
    return out('bloom',o+G.flower(RG,(0,.21,0),(.05,1,.1),1.05,B,0xFFC23E))
def shroom():
    rng=np.random.default_rng(9);o=[stalk(RG,[V(0,-.28,0),V(.01,-.12,0),V(0,.02,0)],[.095,.075,.08],B,8)]+cap(RG,rng,(0,.0,0),.36,B,(.08,1,.10),8,12,3);return out('shroom',o)
ALL=['fir','copper','rime','bloom','glass','shroom']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or ALL: print(str(globals()[n]())[:80])
