"""Срубленное: бревно, самородок, ледяной кристалл, плод кактуса, осколок обсидиана, шляпка светляка.
Вылетают из добычи после последнего удара и летят к отряду, см. Game/Thicket.cs. Середина вещи в начале координат. python harvest.py [имена], потом lean.py и press.py"""
from lodes import *
import veins as Z
from colossi import pour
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
def cast(n,L,more=()):
    """вещь отлита в veins.py; метки металла и глянца у вещей на поле не живут: там прозрачность вершины занята свечением"""
    o=pour(L)
    for m in o: m.em[m.em<.05]=0
    return out(n,o+list(more))
def copper(): return cast('copper',Z.coppernug(RG))
def rime(): return cast('rime',Z.shards(RG,Z.ICE_,7,tip=.36,lit=.35))
def glass(): return cast('glass',Z.shards(RG,Z.OBS_,8,tip=.44,lit=.35))
def bloom(): L,S_=Z.bloomfruit(RG,np.random.default_rng(3));return cast('bloom',L,S_)
def shroom(): return cast('shroom',Z.shroomcap(RG))
ALL=['fir','copper','rime','bloom','glass','shroom']
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or ALL: print(str(globals()[n]())[:80])
