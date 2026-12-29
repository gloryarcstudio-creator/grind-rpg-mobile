"""Походка парящих: ноги тянутся следом, стопы висят носками вниз. Бег и шаг всех остальных в strides.py, brutes.py, hulks.py, titans.py и manners.py."""
from retarget import *
def gaits(rig,C,Pose,exaggerate,limbs,fin):
    X=lambda d:R.from_euler('x',d,degrees=True);Y=lambda d:R.from_euler('y',d,degrees=True);Z=lambda d:R.from_euler('z',d,degrees=True)
    ch=rig.i('Chest');P0,_=Pose(rig,C['Idle']['q'][0],C['Idle']['p'][0]).world();REST=P0[ch]
    # Мара не бежит, а плывёт над землёй: ноги тянутся следом, коса сзади
    def glide(name,k,T=1.2,n=29):
        q_=[];p_=[]
        for i in range(n):
            w=2*np.pi*i/(n-1);b=np.sin(w);p=Pose(rig,C['Idle']['q'][0],C['Idle']['p'][0]);p.turn('Body',X(9*k+1.5*b));limbs(p,(-16*k+4*b,-30*k-4*b),(16+14*k+5*b,30*k+6-5*b),2)
            for bn,v in(('Abdomen',.3),('Torso',.35),('Chest',.35)): p.turn(bn,X((15*k+2*b)*v)*Z(2.5*np.sin(w+1)*v))
            p.turn('Neck',X(-9*k));p.turn('Head',X(-7*k)*Z(-2*np.sin(w+1)))
            P,Q=p.world();at=P[ch]
            p.arm('.R',tuple(at+[-.36,-.26+.02*b,-.10-.12*k]),(-1,-.1,-.4),hand=(-.5,-.2,.85),thumb=(-.22,.95,-.42));p.arm('.L',tuple(at+[.36,-.30-.02*b,-.12-.16*k]),(1,.2,-.2),hand=(.45,-.65,-.6),thumb=(.1,.4,1))
            # Стопы висят носками вниз
            _,Q=p.world()
            for sd in('.L','.R'): p.turn('Foot'+sd,X(34*k+6))
            q,r=p.out();P,_=Pose(rig,q,r).world();r[1]+=.13+.05*k+.035*np.sin(w+.6)-min(P[rig.i('Foot'+s)][1] for s in('.L','.R'));q_.append(q);p_.append(r)
        fin(name,dict(T=T,q=np.array(q_),p=np.array(p_)),True,gr=False);C[name]['stride']=C['Run' if name[0]=='R' else 'Walk']['stride']
    glide('RunGlide',1.);glide('WalkGlide',.45)
