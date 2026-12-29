"""Тело великана на его собственном скелете: стопы и кулаки ставятся в точки, поэтому они и правда достают до земли и до врага.
На нём стоят движения Титана (titans.py), голема, йети и Хозяина Стужи (brutes.py). В клипе остаются только повороты костей
и ход таза, делённый на рост, так что проигрывать его можно только на том, для кого он сделан."""
from retarget import *
from monsters import hum,load
from anims import Pose,aim
X=lambda d:R.from_euler('x',d,degrees=True);Y=lambda d:R.from_euler('y',d,degrees=True);Z=lambda d:R.from_euler('z',d,degrees=True)
class Heavy:
    def __init__(s,rig,shape,unit=1.):
        """shape — те же числа, с которыми hum() лепит модель; unit — в чём меряются точки поз (рост модели или метры)"""
        r=hum(load()[0],*shape);names=rig.names
        s.r=r=Rig(names,{n:(names[rig.par[i]] if rig.par[i]>=0 else None) for i,n in enumerate(names)},{n:r.pos[r.i(n)] for n in names},{n:rig.rot[i] for i,n in enumerate(names)})
        s.q0=np.array([(rig.rot[a].inv()*rig.rot[i] if a>=0 else rig.rot[i]).as_quat() for i,a in enumerate(rig.par)]);s.K=shape[1]*shape[0];s.u=unit
    def po(s,n): return s.r.pos[s.r.i(n)]
    def leg(s,p,sd,foot,yaw,tip,out):
        """стопа в точку (x, высота, z); yaw — носок наружу, tip — пятка вверх, out — колено наружу"""
        r=s.r;s_=1 if sd=='.L' else -1;P,_=p.world();a=P[r.i('UpperLeg'+sd)];A,B,C=s.po('UpperLeg'+sd),s.po('LowerLeg'+sd),s.po('Foot'+sd);l1,l2=np.linalg.norm(B-A),np.linalg.norm(C-B);t=np.array([foot[0]*s.u,C[1]+foot[1]*s.u,foot[2]*s.u],float);d=t-a;L=np.clip(np.linalg.norm(d),abs(l1-l2)+.01,l1+l2-.006);d/=np.linalg.norm(d)
        c=(l1*l1+L*L-l2*l2)/(2*L);h=np.sqrt(max(0,l1*l1-c*c));q=np.array([s_*out,0,1.]);q=q-d*(q@d);q/=np.linalg.norm(q);e=a+d*c+q*h;w=a+d*L;n=[1.,0,0]
        side=np.cross(q,d);p.delta('UpperLeg'+sd,aim(B-A,n,e-a,side if side[0]>0 else -side));p.delta('LowerLeg'+sd,aim(C-B,n,w-e,side if side[0]>0 else -side));p.delta('Foot'+sd,Y(s_*yaw)*X(tip))
    def make(s,hip=(0,0,0),yaw=0,pitch=0,roll=0,lean=0,twist=0,side=0,head=(0,0,0),L=(.42,0,.12),R_=(-.42,0,-.10),toe=(16,16),tip=(0,0),out=(.35,.35),right=None,left=None,shrug=(0,0)):
        """hip — таз от покоя; yaw, pitch, roll — поворот таза; lean, twist, side — спина; head — кивок, взгляд вбок, наклон (в мире, не вслед за спиной)"""
        p=Pose(s.r,s.q0,np.array(hip,float)*s.u);p.turn('Body',Y(yaw)*X(pitch)*Z(roll))
        for b,w in(('Abdomen',.34),('Torso',.36),('Chest',.30)): p.turn(b,Y(twist*w)*X(lean*w)*Z(side*w))
        full=pitch+lean;p.turn('Neck',X(-full*.42)*Y(-(yaw+twist)*.4));p.turn('Head',Z(head[2])*Y(head[1]-(yaw+twist)*.5)*X(head[0]-full*.40))
        for sd,k,v in(('.L',1,shrug[0]),('.R',-1,shrug[1])): p.turn('Shoulder'+sd,Z(k*v))
        for sd,t in(('.L',left),('.R',right)):
            if t: p.arm(sd,np.array(t[0],float)*s.u,t[1],hand=t[2],thumb=t[3])
        s.leg(p,'.L',L,toe[0],tip[0],out[0]);s.leg(p,'.R',R_,toe[1],tip[1],out[1]);q,o=p.out();return q,o/s.K
    def loop(s,T,n,f):
        """круг из n шагов: f(доля круга) даёт позу"""
        k=[f(i/n) for i in range(n+1)];return dict(T=T,q=np.array([a for a,_ in k]),p=np.array([b for _,b in k]))
    def flinch(s,g,keys,hard=1.):
        """вздрагивает от удара прямо из своей стойки: спину и голову откидывает, руки идут за плечами"""
        def jolt(k,turn):
            q,o=np.array(g[0]),np.array(g[1],float)
            for b,m in(('Abdomen',X(-5*k)*Y(3*turn)),('Torso',X(-6*k)*Y(4*turn)),('Chest',X(-5*k)*Y(4*turn)),('Head',X(-9*k)*Z(5*turn)),('UpperArm.L',Z(5*k)),('UpperArm.R',Z(-5*k))): i=s.r.i(b);q[i]=(R.from_quat(q[i])*m).as_quat()
            return q,o+np.array([0,.012*k,-.05*k])*s.u/s.K
        return keys([(0,g),(.09,jolt(hard,1.),'o'),(.22,jolt(hard*.55,-.35)),(.54,g)])
