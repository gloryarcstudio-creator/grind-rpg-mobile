"""Древо душ в первом лагере: четыре возраста, от ростка до цветущего. Ствол со светящимися жилами и души-плоды — soultreeN,
листва — soultreeN_l (качается на ветру). soultree.py собирает все восемь моделей."""
import os
from concurrent.futures import ProcessPoolExecutor
from desert import *
from props import crown
BARK=0x7C7599;DARK=0x57506F;PALE=0xA49CC4;VEIN=0x62E6FF;SOUL=0x9CF6FF;STONE=0x7E7A8E;MOSS=(0x5E8F7A,.62,3.)
LEAF=(0x2FA9C4,0x4FD0DC,0x86EDEA);LILAC=(0x7E6BE0,0xA08DF2,0xC7B8FF);BLOOM=(0xF2D9FF,0xFFFFFF)
AGE=[dict(h=.70,r=.036,arms=2,lean=.09,fruit=1),dict(h=1.35,r=.105,arms=3,lean=.16,fruit=4),dict(h=2.05,r=.190,arms=4,lean=.24,fruit=8),dict(h=2.75,r=.290,arms=5,lean=.32,fruit=14)]
def curve(a,b,c,n):
    t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def glow(m,k=1.): m.em[:]=k;return m
def ground(ms,i,rng):
    """кольцо замшелых камней, внутри рыхлая земля; с возрастом камни растрескались и светятся"""
    R_=(.40,.78,1.0,1.20)[i];ms.append(sculpt(RG,[ell((0,-.02,0),(R_*.92,.12+.02*i,R_*.92),0x5A4A52,B,k=.03)],.10,130))
    n=(7,10,13,15)[i]
    for k in range(n):
        a=k/n*2*np.pi+rng.uniform(-.1,.1);p=V(np.cos(a)*R_,.05,np.sin(a)*R_);ms.append(rock(RG,p,((.09,.14,.17,.19)[i],(.07,.11,.12,.13)[i]+.04*rng.random(),(.085,.13,.16,.18)[i]),STONE,B,1600+20*i+k,EU(rng.uniform(-12,12),-np.degrees(a),rng.uniform(-10,10)),j=.13))
        if i and k%3==0: q=p*V(.80,1,.80)+V(0,.02,0);ms.append(glow(rock(RG,q,(.05,.07,.05),VEIN,B,1650+k,j=.2,sub=0),.9))
def fruit(ms,p,L,k,col):
    """душа на нити: капля света с белым сердцем"""
    q=p-V(0,L,0);ms.append(rod(RG,[p,(p+q)/2+V(.01,0,.01),q],[.007,.005,.006],PALE,B,3))
    ms.append(glow(rod(RG,[q+V(0,.015,0),q-V(0,.035*k,0),q-V(0,.100*k,0),q-V(0,.150*k,0),q-V(0,.170*k,0)],[.004,.036*k,.062*k,.040*k,.003],[SOUL,col,col,SOUL],B,6),1.))
def tree(i):
    A=AGE[i];rng=np.random.default_rng(1600+i);s=St();ms=[];h,r=A['h'],A['r'];ground(ms,i,rng)
    # ствол из двух сплетённых стволов
    N=7;u=np.linspace(0,1,N);lean=A['lean'];core=np.c_[lean*np.sin(u*3.1),u*h-.05,lean*.6*np.sin(u*4.4+.6)]
    w=r*np.array([1.7,1.12,.92,.84,.78,.72,.62])
    for sg in(0,1):
        if sg and i==0: break
        off=np.c_[np.cos(u*5.2+sg*np.pi),u*0,np.sin(u*5.2+sg*np.pi)]*(r*.62*(1 if i else 0));ms.append(rod(RG,list(core+off),list(w*(.86 if i else 1)),[BARK,DARK if sg else PALE,BARK,PALE if sg else BARK,BARK,PALE],B,8 if i>1 else 6,crease=34))
    # жилы света вьются вверх по стволу
    for k in range(1 if i==0 else 2+(i>2)):
        m=22;t=np.linspace(.04,1.0,m);c=np.c_[np.interp(t,u,core[:,0]),np.interp(t,u,core[:,1]),np.interp(t,u,core[:,2])];q=t*7.5+k*2*np.pi/3;R_=np.interp(t,u,w)*(1.42 if i else 1.0);R_[-1]*=.6
        ms.append(glow(rod(RG,list(c+np.c_[np.cos(q)*R_,q*0,np.sin(q)*R_]),[.004]+[.010+.008*i/3]*(m-2)+[.004],VEIN,B,4),.95))
    # корни
    for k in range(3+i):
        a=k*2*np.pi/(3+i)+.4;d=V(np.cos(a),0,np.sin(a));L=.36+.19*i;ms.append(rod(RG,[core[0]+d*r*.7+V(0,.20+.05*i,0),d*r*2.1+V(0,.12,0),d*L*.78+V(0,.07,0),d*L*1.15+V(0,-.06,0)],[r*.62,r*.55,r*.34,r*.08],[BARK,DARK,BARK],B,5,crease=32))
    top=core[-1];blobs=[];tips=[]
    for k in range(A['arms']):
        a=k*2*np.pi/A['arms']+.9+.3*i;d=V(np.cos(a),0,np.sin(a));reach=(.22,.56,1.06,1.52)[i]*(1+.12*np.sin(k*2.3));up=(.26,.46,.60,.74)[i]*(1+.42*np.cos(k*1.9));e=top+d*reach+V(0,up,0);pts=curve(top-V(0,.12*h,0),top+d*reach*.62+V(0,up*.22,0),e,5)
        ms.append(rod(RG,list(pts),list(r*np.array([.52,.44,.34,.24,.12])),[BARK,PALE,BARK,PALE],B,6 if i>1 else 4,crease=34));tips.append(e)
        c=(.24,.40,.62,.78)[i]*(1+.10*np.cos(k*3.1));blobs.append((e+V(0,c*.18,0),(c,c*.68,c)))
    c=(.22,.42,.66,.86)[i];blobs.insert(0,(top+V(0,(.30,.58,.84,1.10)[i],0),(c,c*.80,c)))
    ms.append(rod(RG,[top-V(0,.05,0),top+V(.02,(.16,.34,.48,.62)[i],0),top+V(0,(.30,.6,.86,1.1)[i],0)],[r*.60,r*.40,r*.12],[BARK,PALE],B,6 if i>1 else 4,crease=34))
    # плоды висят по нижнему краю кроны, соцветия на верхушках
    for k in range(A['fruit']):
        c,q=blobs[1+k%(len(blobs)-1)];a=k*2.4+.5;p=c+V(np.cos(a)*q[0]*.66,-q[1]*.55,np.sin(a)*q[2]*.66) if i else tips[1]-V(0,.01,0);fruit(ms,p,(.10,.16,.24,.34)[i]*(.7+.6*rng.random()),(.95,1.0,1.25,1.45)[i],VEIN if k%3 else 0xB79BFF)
    s.mesh(ms,.55,moss=MOSS,dist=.6);a=s.save(f'soultree{i}')
    l=St()
    if i==0:        # у ростка ещё нет кроны: пары крупных листьев вдоль стебля и на верхушках
        for k in range(9):
            u_=.45+.55*k/8;q=V(*(np.interp(u_,u,core[:,j]) for j in range(3))) if k<5 else tips[k%2]+V(0,-.05*(k-5),0) if k<8 else top+V(0,.30,0);a_=k*2.4;d=V(np.cos(a_),.55,np.sin(a_));l.leaf(q,d,V(0,1,0),.24+.05*(k%3),.085,hexc(LEAF[k%3]),V(0,1,0)*.7+d*.3,.5)
    else: crown(l,blobs,LEAF,rng,puff=(0,.24,.36,.45)[i],L=(0,.16,.23,.28)[i],W=.29,sw=.6,k0=.50,tone='soul')
    # плакучие пряди по краю кроны
    for k in range((0,5,14,24)[i]):
        c,q=blobs[1+k%(len(blobs)-1)];a_=np.arctan2(c[2],c[0])+rng.uniform(-1.25,1.25);p=c+V(np.cos(a_)*q[0]*.92,-q[1]*.20,np.sin(a_)*q[2]*.92);n=(0,3,5,7)[i]+k%2;out=V(np.cos(a_),0,np.sin(a_));st=(0,.12,.145,.165)[i]
        for g in range(n):
            z=g/n;pp=p+V(0,-st*g,0)+out*.10*np.sin(z*2.2);cl=hexc(LEAF[g%3])*(1-z)+hexc(SOUL)*z;[l.leaf(pp,V(-out[2],0,out[0])*sg*.75+V(0,-.8,0)+out*.15,out,st*1.35*(1-.35*z),st*.42*(1-.35*z),np.clip(cl*(.62+.5*z),0,1),out+V(0,.4,0),.75+.25*z,.3) for sg in(-1,1)]
    # верхушка кроны сиреневая, у взрослого Древа в ней белые цветы
    for k in range(int(len(blobs)*(0,7,12,19)[i])):
        c,q=blobs[k%len(blobs)];d=rng.normal(size=3);d[1]=abs(d[1])*.8+.25;d/=np.linalg.norm(d);p=c+d*q*1.02;t=np.cross(d,V(0,1,.2));t/=np.linalg.norm(t);L=(.16,.20,.27,.32)[i];bloom=i>1 and k%4==0
        if bloom:
            t2=np.cross(d,t);cl=hexc(BLOOM[k%2])
            for g in range(5): z=g*2*np.pi/5;l.leaf(p,t*np.cos(z)+t2*np.sin(z)+d*.35,d,L*.52,L*.20,cl,d,.5,tipk=1.)
        else: cl=hexc(LILAC[k%3]);[l.leaf(p,t*sg*.8+d*.6,d,L,L*.36,np.clip(cl*(.85+.3*rng.random()),0,1),d,.6) for sg in(-1,1)]
    return a,l.save(f'soultree{i}_l')
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in ex.map(tree,range(4)): print(q)
