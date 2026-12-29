"""Семь самоцветов Титана: у каждого своя огранка, свет внутри камня посчитан лучами. Камень задан плоскостями граней, луч входит сверху, преломляется,
отражается от нижних граней и приносит кусочек неба; яркость раскладывается по ступеням цвета, как у остальных значков (mint.py). Оправа золотая, с лапками.
jewels.py [ПАПКА] — jewel_0..6 для окна «Мощь Титана» (192) и gem_0..6 без оправы для карточек и подсказок (128)."""
import sys,os
from multiprocessing import Pool
import numpy as np
from scipy import ndimage as nd
from PIL import Image
import frames as F
from frames import rgb,sm,aa,over,metal,rope
HUES=[(0x3A0210,0xA80C22,0xFF3040,0xFF9A86,0xFFF4E8),(0x4A1204,0xC44A08,0xFF9222,0xFFD27C,0xFFFBE4),(0x5A3202,0xD09408,0xFFDC36,0xFFF4A2,0xFFFFF2),(0x02301C,0x0A8A3C,0x3CE06A,0xB6FFAE,0xF6FFF0),
 (0x043A58,0x0E8EC4,0x4ADCFF,0xBCF8FF,0xF6FFFF),(0x0A1058,0x2440D0,0x5488FF,0xB4D2FF,0xF4F9FF),(0x2C0660,0x7A24D0,0xC070FF,0xE8C4FF,0xFDF6FF)]
def poly(n,r,turn=0.,sx=1.,sy=1.): a=np.arange(n)*2*np.pi/n+turn;return np.stack([np.cos(a)*r*sx,np.sin(a)*r*sy],1)
# огранка: углы очертания и их скругление, число граней по кругу, доворот; step — ступенчатая
CUTS=[dict(P=poly(4,.62,np.pi/4),r=.30,n=20),dict(P=poly(6,.50,np.pi/2),r=.36,n=18),dict(P=np.zeros((1,2)),r=.92,n=22),dict(P=np.array([(-.44,-.84),(.44,-.84),(.70,-.58),(.70,.58),(.44,.84),(-.44,.84),(-.70,.58),(-.70,-.58)]),r=.05,step=True),
 dict(P=np.vstack([np.array([(0,-.96)]),poly(1,.0)+(0,.26)]),r=.0,drop=(0,.24,.64),n=18),dict(P=poly(8,.50,np.pi/8),r=.42,n=14),dict(P=poly(3,.60,-np.pi/2)+(0,.10),r=.36,n=20)]
def planes(c):
    """грани камня: нормаль и сдвиг. Площадка сверху, два ряда вниз к пояску, под ним два ряда к острию"""
    def h(t):
        d=np.stack([np.cos(t),np.sin(t)],-1)
        if 'drop' in c: x,y,r=c['drop'];return np.maximum(d@np.array([x,y])+r,d@c['P'][0])
        return (d@c['P'].T).max(-1)+c['r']
    N,D=[],[]
    def ring(t,al,up,k=1.,lift=0.):
        for a in t: N.append((np.cos(a)*np.sin(al),np.sin(a)*np.sin(al),up*np.cos(al)));D.append(h(np.array(a))*k*np.sin(al)+lift*np.cos(al))
    if c.get('step'):
        t=np.array([0,1,2,3])*np.pi/2;q=np.pi/4+t
        for al,k,l in((1.10,1.,.0),(.80,1.,.045),(.46,1.,.150)): ring(t,al,1,k,l);ring(q,al,1,k,l)
        for al,k,l in((1.05,1.,.0),(.84,1.,.07),(.62,1.,.21)): ring(t,al,-1,k,l);ring(q,al,-1,k,l)
        top=.30
    else:
        n=c['n'];a=np.arange(n)*2*np.pi/n+np.pi/n*.5+.12;b=a[::2]+np.pi/n;ring(a,1.02,1);ring(b,.66,1,1.,.035);ring(b+2*np.pi/n,.40,1,1.,.145);ring(a+np.pi/n,.98,-1);ring(b,.74,-1,1.,.02);top=.34
    ring(np.arange(24)*np.pi/12,np.pi/2,1);N.append((0,0,1));D.append(top);return np.array(N),np.array(D)
KEY=[(np.array(v)/np.linalg.norm(v),s,w) for v,s,w in(((-.55,-.62,.56),2.6,.16),((.10,-.80,.58),1.2,.22),((.66,.10,.74),.75,.20),((-.20,.60,.78),.9,.12),((.0,-.1,1.),.55,.30),((-.85,.15,.5),.9,.14),((.55,-.62,.56),1.1,.10))]
def sky(d):
    """что видно в стороне d: несколько ламп и мягкое небо, снизу темно"""
    v=.10+.34*np.clip(d[:,2],0,1)*np.clip(.55-d[:,1]*.6,0,1.2)
    for k,s,w in KEY: v=v+s*np.exp(-np.maximum(1-d@k,0)/(w*w*.9))
    return v
def cast(c,W,ior=1.95):
    """яркость камня по точкам поля W×W (сторона от -1.08 до 1.08) и его форма"""
    N,D=planes(c);y,x=(np.mgrid[0:W,0:W]+.5)/W*2.16-1.08;x=x.ravel();y=y.ravel();up=N[:,2]>.02;Z=(D[up][:,None]-N[up][:,0:1]*x-N[up][:,1:2]*y)/N[up][:,2:3];z=Z.min(0);f=np.where(up)[0][Z.argmin(0)]
    side=abs(N[:,2])<=.02;ok=((N[side][:,0:1]*x+N[side][:,1:2]*y)<=D[side][:,None]).all(0);P=np.stack([x,y,z],1);n=N[f];d=np.tile(np.array([0,0,-1.]),(len(x),1))
    ref=d-2*(d*n).sum(1)[:,None]*n;F0=((ior-1)/(ior+1))**2;R0=F0+(1-F0)*(1-np.clip(n[:,2],0,1))**5;L=R0*sky(ref);ci=-(d*n).sum(1);e=1/ior;ct=np.sqrt(np.maximum(0,1-e*e*(1-ci*ci)));d=e*d+(e*ci-ct)[:,None]*n;w=1-R0;A=np.zeros(len(x))
    for _ in range(9):
        nd_=d@N.T;t=np.where(nd_>1e-6,(D-P@N.T)/np.maximum(nd_,1e-6),9.);t=np.where(t<1e-5,9.,t);k=t.argmin(1);s=t[np.arange(len(k)),k];P=P+d*s[:,None];A+=s;m=N[k];c1=(d*m).sum(1);q=ior*ior*(1-c1*c1);tir=q>=1;c2=np.sqrt(np.maximum(0,1-q));o=ior*d+(c2-ior*c1)[:,None]*m;rs=((ior*c1-c2)/(ior*c1+c2+1e-9))**2;rp=((c1-ior*c2)/(c1+ior*c2+1e-9))**2;R=np.where(tir,1,(rs+rp)/2)
        L=L+w*(1-R)*np.where(o[:,2]>0,sky(o),.05)*np.exp(-.16*A);w=w*R;d=d-2*c1[:,None]*m
    return L.reshape(W,W),ok.reshape(W,W),f.reshape(W,W)
def ramp(i,t): C=np.array([rgb(q) for q in HUES[i]]);u=np.array([0,.26,.52,.80,1.]);return np.stack([np.interp(t,u,C[:,j]) for j in range(3)],-1)
def stone(i,N,k):
    """камень на поле N точек, k — доля поля под камнем: цвет, форма, расстояние до края"""
    S=F.S;W=N*S;w=int(W*k)//2*2;L,ok,f=cast(CUTS[i],w);L=nd.gaussian_filter(L,S*.22);v=L[ok];lo,hi=np.percentile(v,3),np.percentile(v,97);t=np.clip((L-lo)/(hi-lo),0,1);t=t**np.clip(np.log(.40)/np.log(np.clip(np.median(t[ok]),.05,.95)),.55,2.6)
    e=(nd.maximum_filter(f,3)!=nd.minimum_filter(f,3))*1.;e=nd.gaussian_filter(e,S*.28);y,x=(np.mgrid[0:w,0:w]+.5)/w*2-1;t=.08+.84*t+.15*np.clip(-x*.6-y*.8,-1,1);t=t+np.clip(e*1.1,0,.26)*(1-t);c=ramp(i,np.clip(t,0,1));C=np.zeros((W,W,3));M=np.zeros((W,W),bool);o=(W-w)//2;C[o:o+w,o:o+w]=c;M[o:o+w,o:o+w]=ok
    return C,M,(nd.distance_transform_edt(M)-nd.distance_transform_edt(~M))/S
def spark(c,a,N,d,r):
    """блик на верхнем левом краю камня"""
    y,x=(np.mgrid[0:N*F.S,0:N*F.S]+.5)/F.S;q=np.where(d>r*.42,-(x*.62+y*.78),-1e9);j=q.argmax();x0,y0=x.ravel()[j],y.ravel()[j];X=abs(x-x0)/r;Y=abs(y-y0)/r;g=np.clip(1-(X**.5+Y**.5),0,1);g=np.clip(g*3.2,0,1)+.6*np.exp(-(X*X+Y*Y)*10);return over(c,a,np.ones_like(c),np.clip(g,0,1)*np.minimum(1,a+g))
def icon(i,N=128):
    C,M,d=stone(i,N,.93);c=np.broadcast_to(rgb(0x14101E),C.shape).copy();a=aa(d+4.2);sh=1-.45*np.exp(-np.maximum(d,0)/1.6);c,a=over(c,a,C*sh[...,None],aa(d));c,a=spark(c,a,N,d,N*.17);F.save(f'gem_{i}',c,a)
def jewel(i,N=192):
    """камень в золотой оправе с лапками, под ним тень"""
    S=F.S;C,M,d=stone(i,N,.76);W=N*.062;y,x=(np.mgrid[0:N*S,0:N*S]+.5)/S;o=-d;c=np.zeros((*d.shape,3));a=.50*np.exp(-np.maximum(0,nd.shift(o,(2.5*S,0),order=1,mode='nearest')-W-2)**2/18.)
    c,a=over(c,a,np.broadcast_to(rgb(0x0F0B14),c.shape),aa(W+3.2-o));H=np.maximum(rope(o,.6,W*.52,W*.36),rope(o,W*.44,W+.4,W*.40));cx=cy=N/2;ang=np.arctan2(y-cy,x-cx);n=(8,6,8,8,7,8,6)[i];rot=(np.pi/4,np.pi/6,np.pi/8,np.pi/4,np.pi/2,np.pi/8,np.pi/6)[i]
    bead=np.zeros_like(d)
    for k in range(n):       # лапки: шарики, которые держат камень за край
        t=k*2*np.pi/n+rot;r_=np.arange(0,N*.5,.5);px=cx+np.cos(t)*r_;py=cy+np.sin(t)*r_;v=o[np.clip((py*S).astype(int),0,N*S-1),np.clip((px*S).astype(int),0,N*S-1)];j=np.argmin(abs(v-W*.30));q=W*.60;h=np.sqrt(np.maximum(0,q*q-((x-px[j])**2+(y-py[j])**2)));bead=np.maximum(bead,h)
    on=bead>0;H=np.where(on,bead+W*.18,H);m=metal(nd.gaussian_filter(H,S*.4),'gold',1.,.85);k=np.clip(.86+.22*(1-2*y/N),.6,1.1)[...,None]
    s=1-.60*np.exp(-np.maximum(d,0)/2.6)*(.6+.4*np.clip(1.4-2*y/N,0,1));c,a=over(c,a,C*s[...,None],aa(d));E=nd.distance_transform_edt(on)/S;c,a=over(c,a,np.broadcast_to(rgb(0x2A1206),c.shape),aa(np.where(on,1.,-nd.distance_transform_edt(~on)/S+1.3))*(o>-W)*.85)
    c,a=over(c,a,np.clip(m*k,0,1),np.maximum(aa(o-.4)*aa(W-o),aa(E-.3)));c,a=spark(c,a,N,d,N*.13);F.save(f'jewel_{i}',c,a)
def job(q): globals()[q[0]](q[1])
if __name__=='__main__':
    os.makedirs(F.OUT,exist_ok=True)
    with Pool(4) as p: p.map(job,[(n,i) for i in range(7) for n in('jewel','icon')],chunksize=1)
