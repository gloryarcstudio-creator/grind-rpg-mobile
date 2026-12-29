"""Пленник в клетке: сидит, обняв колени, или стоит у решётки, трясёт прутья и машет рукой наружу.
Прутья стоят в .44 перед грудью, на .20 в стороны: на столько пленник отходит от решётки (см. Captives.cs)."""
from retarget import *
def captives(H,C,Pose,rig,keys,fin):
    at=H['at'];X=lambda d:R.from_euler('x',d,degrees=True);Y=lambda d:R.from_euler('y',d,degrees=True)
    # ---------- сидит: голова на коленях, вздыхает, один раз поднимает взгляд ----------
    I=C['Sit'];N=len(I['q']);o=[]
    ease=lambda t:t*t*(3-2*t)
    def look(t): return ease(np.clip((t-.52)/.10,0,1))*(1-ease(np.clip((t-.86)/.10,0,1)))
    for i in range(0,N,2):
        t=i/(N-1);p=Pose(rig,I['q'][i],I['p'][i]);u=look(t);b=np.sin(t*4*np.pi)
        for n,w in(('Abdomen',.4),('Torso',.35),('Chest',.25)): p.turn(n,X((20-9*u+1.6*b)*w))
        p.turn('Head',Y(16*np.sin((t-.52)*np.pi*2.6)*u)*X(26-46*u+1.5*b));W=p.world()[0];kn=[W[rig.i('LowerLeg'+s)] for s in('.R','.L')];y=min(k[1] for k in kn)+.02;z=max(k[2] for k in kn)
        p.arm('.R',(-.05,y-.04,z+.10),(-1,-.2,.1),hand=(.95,-.2,.15),thumb=(0,1,.1));p.arm('.L',(.05,y-.08,z+.13),(1,-.2,.1),hand=(-.95,-.2,.1),thumb=(0,1,.1));o.append(p.out())
    fin('Pine',dict(T=I['T'],q=np.array([a for a,_ in o]),p=np.array([b for _,b in o])),True,gr=False)
    # ---------- у решётки: два раза дёргает прутья, потом высовывает руку и машет ----------
    G=.44
    grip=lambda s,y=1.30:((s*.20,y,G),(s,-.55,-.35),(-s*.25,.15,1),(-s*.55,1,.15))
    def pull(k,y_=0): return at(grip(-1),grip(1,1.34),lean=12-26*k,twist=y_*.4,roll=y_*.12*k,head=(-8+12*k,y_,-y_*.4*k),thigh=(18+14*k,4),shin=(18+24*k,14+18*k),spread=8)
    def wave(k): return at(grip(-1),((.24+.17*k,1.60,.66),(1,-.7,.1),(.65*k,1,.35),(-1,.1,.4)),lean=11,twist=-14,roll=-3*k,head=(-8,-6*k,6*k),thigh=(18,-6),shin=(18,12),spread=6)
    ks=[(0,pull(0))]+[(.17+.34*i+d,pull(k,y_),e) for i,y_ in enumerate((0,10,-8)) for d,k,e in((0,1,'o'),(.17,0,'i'))]
    ks=[k for k in ks]+[(1.45,wave(1),'o'),(1.65,wave(-1)),(1.85,wave(1)),(2.05,wave(-1)),(2.25,wave(1)),(2.60,pull(0))]
    fin('Plead',keys(ks),True,gr=True)
