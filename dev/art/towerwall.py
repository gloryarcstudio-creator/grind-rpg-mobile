"""Башня боссов в разрезе для окна башни: каменная кладка с зубцами, пять круглых окон под портреты хозяев и вымпел под номер этажа.
towerwall.py ПАПКА_ИКОНОК. Места окон те же, что в TowerHud.cs: шаг 109, середина окна на 15 правее середины башни (в точках экрана, здесь вдвое больше)."""
import sys,numpy as np
from PIL import Image
W,H=344,1212;CX,STEP,MID=202,218,606;R0,R1=82,103
def noise(h,w,seed,f=6,o=4):
    r=np.random.default_rng(seed);s=np.zeros((h,w));k=1.
    for i in range(o):
        n=f*2**i;g=r.random((int(n*h/w)+2,n+2));s+=k*np.asarray(Image.fromarray((g*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255;k*=.5
    return (s-s.min())/(s.max()-s.min())
hx=lambda c:np.array([c>>16&255,c>>8&255,c&255],float)/255
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bricks(h,w,seed,row=39):
    """кладка: для каждой точки расстояние до шва, оттенок камня и место внутри камня по высоте"""
    r=np.random.default_rng(seed);D=np.zeros((h,w));T=np.zeros((h,w));V=np.zeros((h,w));U=np.zeros((h,w));j=noise(h,w,seed+1,9,3)*7-3.5;Y,X=np.mgrid[:h,:w].astype(float);Yj=Y+j;Xj=X+np.roll(j,37,1)
    for k in range(-1,h//row+2):
        y0=k*row;x=-r.uniform(0,60)
        while x<w+20:
            l=r.uniform(46,92);m=(Yj>=y0)&(Yj<y0+row)&(Xj>=x)&(Xj<x+l)
            if m.any(): c=9.;dx=np.minimum(Xj-x,x+l-Xj);dy=np.minimum(Yj-y0,y0+row-Yj);d=np.minimum(dx,dy);q=(dx<c)&(dy<c);d=np.where(q,c-np.hypot(c-dx,c-dy),d);D[m]=d[m];T[m]=r.uniform(-1,1);V[m]=((Yj-y0)/row)[m];U[m]=((Xj-x)/l)[m]
            x+=l
    return D,T,V,U
def wall():
    D,T,V,U=bricks(H,W,5);n=noise(H,W,9,10,5);n2=noise(H,W,21,4,3);Y,X=np.mgrid[:H,:W].astype(float)
    base=hx(0x8E93AC)[None,None]+T[...,None]*np.array([.060,.050,.030])+(n[...,None]-.5)*.20;base=base*(1-.18*sm(.55,.8,n2)[...,None])+hx(0x9A8B7C)*.18*sm(.55,.8,n2)[...,None]
    e=np.clip(D/8,0,1);up=sm(.34,.02,V)*e;dn=sm(.62,1.,V);c=base*(1+.34*up-.34*dn-.10*(U-.5))[...,None];c*=(.30+.70*sm(1.0,5.5,D))[...,None];c=np.where((D<2.6)[...,None],hx(0x2A2B3E),c)
    # низ и тень окон мшистые
    mo=sm(.50,.72,noise(H,W,33,7,4)+.34*sm(700,1200,Y)-.22)*(1-.6*dn);c=c*(1-mo[...,None]*.75)+(hx(0x5E8A3C)*(.72+.6*n[...,None])*(1+.25*up[...,None]))*mo[...,None]*.75
    wide=np.full(H,W/2-15.);wide[(Y[:,0]<96)]=W/2-3;wide[Y[:,0]>1160]=W/2-3;t=(X-W/2)/wide[:,None];sh=np.sqrt(np.clip(1-t*t*.92,0,1));c*=(.34+.74*sh*(1-.16*t))[...,None]      # башня круглая, свет слева
    for y0,y1 in((88,104),(1152,1166)): b=sm(y0-2,y0+3,Y)*sm(y1+2,y1-3,Y);c*=(1-.55*b*(Y>(y0+y1)/2))[...,None]*(1+.25*b*(Y<=(y0+y1)/2))[...,None]
    a=(abs(t)<=1).astype(float)
    # зубцы
    tooth=np.zeros((H,W));
    for k in range(4): x0=3+k*(W-6)/3.5;tooth=np.maximum(tooth,((X>=x0)&(X<x0+(W-6)/7)).astype(float))
    top=Y<44;a=np.where(top,a*tooth,a);c=np.where((top&(Y<9))[...,None],np.clip(c*1.45,0,1),c);c*=np.where((Y>=44)&(Y<52),1.25,1)[...,None]
    # окна: кольцо клиновых камней, внутри тьма и тёплый свет снизу
    for i in range(5):
        cy=MID-(i-2)*STEP;dx,dy=X-CX,Y-cy;r=np.hypot(dx,dy);g=np.arctan2(dy,dx);ring=(r<R1)&(r>=R0);seg=np.abs(((g/(2*np.pi)*14+.5)%1)-.5)*2*np.pi/14*r;kk=np.floor(g/(2*np.pi)*14+.5)
        tone=.93+.14*np.sin(kk*12.9898+i*3);li=np.clip(.80-.42*(dy/np.maximum(r,1))-.22*(dx/np.maximum(r,1)),.3,1.5);rc=hx(0xB4B0BE)*(tone*li*(.86+.28*n))[...,None]*(.35+.65*sm(.5,4,np.minimum(seg,np.minimum(r-R0,R1-r)*1.3)))[...,None];c=np.where(ring[...,None],rc,c)
        out=(r>=R1)&(r<R1+13);c*=np.where(out,1-.55*sm(R1+13,R1,r)*(.6+.4*(dy>0)),1)[...,None];ins=r<R0;w_=sm(R0,R0*.2,np.hypot(dx,dy-50));ic=hx(0x17131F)*(1-w_[...,None])+hx(0x6A3A1E)*w_[...,None];ic*=(.45+.55*sm(R0,R0-16,r))[...,None];c=np.where(ins[...,None],ic,c)
    o=np.dstack([np.clip(c,0,1),a]);im=Image.fromarray((o*255+.5).astype('uint8'));return im
def pennant():
    w,h=84,180;Y,X=np.mgrid[:h,:w].astype(float);t=(X-w/2+.5)/(w/2-3);fork=h-6-34*(1-abs(t));a=((abs(t)<=1)&(Y<fork)&(Y>3)).astype(float);f=.86+.13*np.cos(t*7.5+Y*.012)+.05*noise(h,w,3,8,3)-.20*sm(60,178,Y)*.6-.18*sm(.55,1,t)
    hem=(abs(t)>.84)|(Y>fork-8);c=np.where(hem,f*1.0,f*.80);c=np.where((abs(abs(t)-.80)<.03),c*.72,c);c=np.where(Y<15,.52+.35*sm(12,5,Y),c);o=np.dstack([np.clip(c,0,1)]*3+[a]);return Image.fromarray((o*255+.5).astype('uint8'))
if __name__=='__main__':
    O=sys.argv[1];wall().save(O+'/tower_wall.png',optimize=True);pennant().save(O+'/tower_flag.png',optimize=True)
