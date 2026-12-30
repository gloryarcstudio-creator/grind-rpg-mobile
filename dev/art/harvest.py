"""Срубленное: бревно, самородок, ледяной кристалл, плод кактуса, осколок обсидиана, шляпка светляка.
Вылетают из добычи после последнего удара и летят к отряду, см. Game/Thicket.cs. Середина вещи в начале координат. python harvest.py [имена], потом lean.py и press.py"""
from lodes import *
import veins as Z
from colossi import pour
def out(n,ms): s=S();s.mesh(ms,.3,dist=.2);return s.save('loot_'+n)
def fir():
    import conifers as Q;return Q.loot_fir()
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
