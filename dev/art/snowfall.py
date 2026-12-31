"""Снег на вещах: python snowfall.py ПАПКА_СТАРЫХ_MAT. Берёт прежний рисунок пород и заменяет его снегом (matter.py, порода 7) только там, где лежит снег: у остальных кусков ничего не меняется."""
import sys,os,glob,numpy as np
F=8191;OLD=sys.argv[1];ALL='house2 shed2 ice0 ice1 icewood0 icewood1 icewood2 board2 icethrone0 cairn0 mammoth0'.split();BARE='court2 gate1 gatpost0 pebbles2 snowpine0 snowpine1 snowman0 summit2 waypole0 waypole1 waypole2 yurt0'.split();NEW='berries drift snowrock0 snowrock1 tussock'.split()
for f in sorted(glob.glob('models/skin/*.mat')):
    n=os.path.basename(f)[:-4];o=f'{OLD}/{n}.mat'
    if n in NEW: continue
    if not os.path.exists(o): os.remove(f);continue
    a=np.fromfile(f,'<u2').reshape(-1,2);b=np.fromfile(o,'<u2').reshape(-1,2)
    if len(a)==len(b) and n in ALL+BARE:
        k=(a[:,1]>F)&((b[:,0]<2*F)|(n in ALL));b[k]=a[k];print(n,round(k.mean()*100),'% снега')
    b.tofile(f)
