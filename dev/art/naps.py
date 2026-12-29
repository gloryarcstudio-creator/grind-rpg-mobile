"""Отдых питомцев: Nap — спит у костра (петля), Yawn — потянулся и зевнул. Дописывает клипы в готовые файлы,
поэтому запускается после moves.py. Летуны садятся на землю и складывают крылья: высоту полёта убирает сама игра.
Запуск: OUT=ПАПКА python naps.py [имена]"""
import sys
from moves import *
MINE=('Nap','Yawn');BELLY=dict(pet_cub=.150,pet_pup=.225,pet_fawn=.415,pet_mosol=.255)
X=lambda a:R.from_euler('x',a,degrees=True)
def point(z,b,child,d):
    """повернуть кость так, чтобы следующая оказалась в стороне d"""
    P,_=z.world();v=P[z.r.i(child)]-P[z.r.i(b)];v=v/np.linalg.norm(v);d=np.array(d,float);d/=np.linalg.norm(d);a=np.cross(v,d);s=np.linalg.norm(a);z.turn(b,R.from_rotvec(a/max(s,1e-9)*np.arctan2(s,v@d)))
def lie(n,r,I,breath=0.,head=0.):
    """лежит на животе: лапы вытянуты вперёд, голова на лапах, немного набок"""
    b=BELLY[n];z=Pose(r,I[0],I[1]+np.array([0,-b+.012+.006*breath,0]));_,W=Pose(r,*I).world();y=lambda k:z.world()[0][r.i(k)][1]
    z.turn('Back',X(1.2*breath));L=lambda a,c:np.linalg.norm(r.pos[r.i(a)]-r.pos[r.i(c)])
    for sd,s in(('.L',1),('.R',-1)):
        l=L('FrontUpperLeg'+sd,'FrontLowerLeg'+sd);h=np.clip((y('FrontUpperLeg'+sd)-.062)/l,-.4,.96);point(z,'FrontUpperLeg'+sd,'FrontLowerLeg'+sd,(s*.10,-h,-np.sqrt(1-h*h)))
        l=L('FrontLowerLeg'+sd,'FF'+sd);h=np.clip((y('FrontLowerLeg'+sd)-.045)/l,-.5,.9);point(z,'FrontLowerLeg'+sd,'FF'+sd,(-s*.02,-h,np.sqrt(1-h*h)));z.setw('FF'+sd,W[r.i('FF'+sd)])
        l=L('BackUpperLeg'+sd,'BackLowerLeg'+sd);h=np.clip((y('BackUpperLeg'+sd)-.055)/l,-.6,.9);point(z,'BackUpperLeg'+sd,'BackLowerLeg'+sd,(s*.35,-h,-np.sqrt(1-h*h)))
        l=L('BackLowerLeg'+sd,'FFB'+sd);h=np.clip((y('BackLowerLeg'+sd)-.045)/l,-.5,.9);point(z,'BackLowerLeg'+sd,'FFB'+sd,(s*.10,-h,np.sqrt(1-h*h)));z.setw('FFB'+sd,W[r.i('FFB'+sd)])
    p=dict(pet_cub=(30,26,16,-46),pet_pup=(30,26,18,-52),pet_fawn=(40,30,20,-62),pet_mosol=(30,26,18,-52))[n]
    for b,a in zip(('Neck1','Neck2','Neck3'),p): z.turn(b,R.from_euler('yx',[9,a+head],degrees=True))
    z.turn('Head',R.from_euler('yxz',[8,p[3]+head*.5,9],degrees=True))
    for b,k in(('Tail1',30),('Tail4',34),('Tail6',30)):
        if b in r.names: z.turn(b,R.from_euler('yx',[k,(-16 if n in('pet_cub','pet_fawn') else -58) if b=='Tail1' else 0],degrees=True))
    return z.out()
def nap4(n,r,I):
    T=3.4;m=int(round(T*20))+1;q=[];p=[]
    for i in range(m): u=i/(m-1);a,b=lie(n,r,I,s_(u),1.6*s_(u-.12));q.append(a);p.append(b)
    return dict(T=T,q=np.array(q),p=np.array(p),loop=True,hit=0)
def yawn(r,I):
    """потянулся, как щенок: грудь к земле, зад вверх, голова назад"""
    Q=Quad(r,I);p=Q.pose;return clip([(0,I),(.45,p(-13,-24,-20,30,10,0,-.10,-.10,tail=(0,30))),(.95,p(-15,-32,-26,34,12,0,-.13,-.11,tail=(14,36))),(1.3,p(-14,-30,-24,33,12,0,-.12,-.11,tail=(-14,34))),(1.8,I)],.7)
def mirror(q): x,y,z,w=q.as_quat();return R.from_quat([x,-y,-z,w])
def wing(x,out=(1,0,0)):
    """поворот, который кладёт левое крыло вдоль x, верхней стороной наружу"""
    x=np.array(x,float);x/=np.linalg.norm(x);y=np.array(out,float);y-=x*(y@x);y/=np.linalg.norm(y);return R.from_matrix(np.c_[x,y,np.cross(x,y)])
def loop(r,T,f): c=author(r,T,f,True,fps=20);c['loop']=True;return c
def fold(d,**k):
    for b,q in k.items(): d[b+'L']=q;d[b+'R']=mirror(q)
    return d
def nap_owl(r):
    def f(u): b=s_(u);return (0,-.030+.003*b,0),fold(dict(Body=EU(3+.8*b),Head=EU(15+1.6*s_(u-.1),24,12),TailF=EU(-16)),Wing=wing((.13,-.82,-.42)),Tip=EU(0,38+2*b,0),Leg=EU(-3-.8*b))
    return loop(r,3.6,f)
def nap_fire(r):
    def f(u): b=s_(u);return (0,-.165+.003*b,0),fold(dict(Body=EU(-6+.8*b),Neck1=EU(26+1.4*s_(u-.1),14),Head=EU(12,30,10),TailA=EU(2),TailB=EU(6),TailC=EU(2)),Wing=wing((.26,-.16,-.88),(.42,.90,0)),Mid=EU(0,8+2*b,0),Tip=EU(0,8,0),Leg=EU(-70))
    return loop(r,3.6,f)
def nap_drake(r):
    def f(u): b=s_(u);return (0,-.115+.003*b,0),fold(dict(Body=EU(9+1.0*b),Neck1=EU(56+1.4*s_(u-.1),8),Head=EU(-34,16,10),TailA=EU(-9,16),TailB=EU(2,30),TailC=EU(0,34)),Wing=wing((.42,-.05,-.80),(.8,.6,0)),Tip=EU(0,-22,-60),Arm=EU(-52),Leg=EU(-40))
    return loop(r,3.4,f)
def make(n):
    r,H,N,C,I,Iq=stance(n);new=dict(Nap=nap4(n,r,I),Yawn=yawn(r,I)) if n in BELLY else dict(Nap=globals()['nap_'+n[4:]](r));fit(new,r,N,Iq);store(f'{OUT}/{n}.anim.bytes',N,C,new,MINE);return n,list(new)
if __name__=='__main__':
    for n in sys.argv[1:] or [*BELLY,'pet_owl','pet_fire','pet_drake']: print(*make(n))
