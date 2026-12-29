"""Кактусы Знойных песков: сагуаро с руками и семейка бочек с опунцией. Рёбра и цветы те же, что у кактусника (sting.py), но хвоя пыльнее,
чтобы неподвижный куст не путали с врагом. OUT=models cacti.py, дальше trim.py, shades.py, press.py."""
import sys
from sting import *
from props import S,RG,hx
G0=0x3A6A4C;G1=0x8FB56E;SP=0xF4E3B4
PINK=(0xB02A68,0xEE6C9E,0xFFD0E0);GOLD=(0xC9761E,0xF6B03E,0xFFE79C)
one=lambda n:[{B:1.}]*n
def spine(p,q,w=.011,r=RG,b=B):
    """игла: трёхгранная, без дна"""
    d=q-p;x=np.cross(d,V(.3,1,.2));x/=np.linalg.norm(x);y=np.cross(d,x);y/=np.linalg.norm(y);v=np.array([p+(x*np.cos(a)+y*np.sin(a))*w for a in(0,2.09,4.19)]+[q]);return solid(r,v,[[0,1,3],[1,2,3],[2,0,3],[2,1,0]],SP,b,0,60)
def bloom(c,ax,k,cols,n=7,turn=0.,r=RG,b=B):
    """цветок: два ряда лепестков чашей и жёлтая середина"""
    c=V(*c);z=V(*ax);z=z/np.linalg.norm(z);x=np.cross(z,V(.3,.1,1.));x/=np.linalg.norm(x);y=np.cross(z,x);o=[]
    for e,l,w,m in((.45,1.15,.62,n),(1.15,.80,.50,n-2)):
        for i in range(m): a=i*2*np.pi/m+turn+e;D=np.cos(a)*x+np.sin(a)*y;o.append(feather(r,c+z*.03*k,D+z*e,z-D*.4,k*l,k*w,cols,b,seg=2,tip=.42,bend=-.12,prof=[.35,1.,.42]))
    o.append(rod(r,[c,c+z*.20*k,c+z*.30*k],[.20*k,.19*k,.05*k],0xFFD34A,b,5,crease=40));return o
def barrel(ms,pts,rads,n,deep=.13,step=2,skip=0,L=.075,rng=None,r=RG,w=None,cols=(G0,G1)):
    """ребристый ствол и пучки игл на рёбрах; step — через сколько рядов пучок, w — веса рядов {кость: доля}"""
    w=w or one(len(pts));m,P=ribs(r,pts,rads,n,cols,w,deep,crease=40);ms.append(m)
    for k in range(0,n*2,2):
        for i in range(1+skip,len(pts)-1):
            if (i+k//2)%step: continue
            p=P[i,k];d=p-V(*pts[i]);d/=np.linalg.norm(d)+1e-9;d=d+V(0,.30,0);t=np.cross(V(0,1,0),d);t/=np.linalg.norm(t)+1e-9
            for g in(-.45,.45): ms.append(spine(p-d*.01,p+(d+t*g)*L*rng.uniform(.8,1.2),.011,r,max(w[i],key=w[i].get)))
    return P
def pad(ms,c,ax,rx,ry,turn,fruits,rng):
    """плоский лист опунции с плодами по верхнему краю"""
    T=EU(*ax)*EU(0,turn,0);c=V(*c);q=V(0,ry*.85,0);m=sculpt(RG,[ell(c+T.apply(q),(rx,ry,.050),0x94B870,B,T,k=.01)],.030,150,crease=44);y=(m.v[m.f].mean(1)-c)@T.apply(V(0,1,0));m.fc=np.clip(m.fc*(.62+.50*np.clip(y/(ry*1.8),0,1))[:,None],0,1);ms.append(m)
    for i in range(fruits):
        a=np.radians((i-(fruits-1)/2)*34);p=c+T.apply(V(np.sin(a)*rx*.95,ry*.85+np.cos(a)*ry*.98,0));u=T.apply(V(np.sin(a),np.cos(a),0));ms.append(rod(RG,[p-u*.01,p+u*.045,p+u*.080],[.022,.034,.018],[0xA8284A,0xDE4460],B,5,crease=40))
    for i in range(8): x,z=rng.uniform(-.62,.62)*rx,rng.uniform(.3,1.45)*ry;f=1 if i%2 else -1;p=c+T.apply(V(x,z,.042*f));ms.append(spine(p,p+T.apply(V(x*.3,.015,f*.055)),.009))
def saguaro():
    rng=np.random.default_rng(920);ms=[];Y=[(-.05,.250),(.30,.258),(.80,.266),(1.30,.272),(1.75,.256),(2.08,.205),(2.27,.125),(2.36,.035),(2.375,.003)]
    barrel(ms,[(.015*np.sin(y*2.2),y,0) for y,_ in Y],[r for _,r in Y],9,.13,2,0,.080,rng)
    for s,y,h,z in((1,.92,.78,.04),(-1,1.24,.62,-.05)):
        p=[(s*.18,y,0),(s*.34,y+.02,z*.4),(s*.50,y+.05,z),(s*.615,y+.15,z),(s*.655,y+.30,z),(s*.660,y+h*.72,z),(s*.655,y+h*.92,z),(s*.652,y+h*1.03,z),(s*.651,y+h*1.05,z)];r=[.105,.125,.135,.140,.140,.134,.105,.052,.003];barrel(ms,p,r,7,.13,2,2,.065,rng)
        ms+=bloom((s*.652,y+h*1.02,z),(s*.15,1,.1),.105,PINK,6,s)
        if s>0: ms+=bloom((s*.735,y+h*.90,z+.05),(s*.9,.8,.4),.070,PINK,5,2)
    for c,ax,k in(((0,2.34,.0),(.1,1,.2),.150),((.13,2.27,.10),(.7,1,.6),.100),((-.14,2.24,.05),(-.8,.9,.3),.090)): ms+=bloom(c,ax,k,PINK,7,k*30)
    return ms
def bunch():
    rng=np.random.default_rng(921);ms=[]
    for x,z,R_,n in((0,0,.43,10),(.56,.16,.28,8),(-.42,.34,.235,7)):
        Y=[(-.06,.72),(.32,.98),(.86,1.02),(1.28,.86),(1.56,.58),(1.68,.24),(1.71,.004)];barrel(ms,[(x,y*R_,z) for y,_ in Y],[q*R_ for _,q in Y],n,.10,2,0,.070,rng)
        big=R_>.4;m=4 if big else 2
        for i in range(m): a=i*2*np.pi/m+x*5;q=R_*(.30 if big else .20);ms+=bloom((x+np.cos(a)*q,R_*1.64,z+np.sin(a)*q),(np.cos(a)*.6,1,np.sin(a)*.6),R_*(.24 if big else .30),GOLD if big else PINK,6,i)
    for a in(((-.36,-.02,-.34),(-10,0,16),.200,.235,18,3),((-.24,.36,-.42),(-14,0,-10),.150,.185,-26,3),((-.52,.34,-.36),(-8,0,38),.140,.170,34,2)): pad(ms,*a,rng)
    return ms
def make(i): s=S();s.mesh((saguaro,bunch)[i](),.6,sway=lambda v:0);return s.save(f'cactus{i}')
if __name__=='__main__':
    for i in(0,1): print(make(i))
