"""Ищет голые места у неподвижных предметов: рисует каждый сверху, как видит игровая камера, и мерит радиус самого большого
круга без единой границы, сколa или смены цвета.

python blank.py [ИМЯ…]               печатает радиус в метрах, худшие первыми
SHEET=вид.jpg python blank.py ИМЯ…  ещё и лист с картинками, пустой круг обведён"""
import os,sys,glob,numpy as np
from concurrent.futures import ProcessPoolExecutor
from scipy.ndimage import distance_transform_edt,maximum_filter,minimum_filter
from lean import surface
HERE=os.environ.get('OUT','models')+'/env';PX=48;UP=np.radians(52);SUN=np.array([-.45,.80,.40]);SUN/=np.linalg.norm(SUN);STEP=9
def paint(V,N,C,T,yaw):
    """картинка с одной стороны: глубина, цвет, номер треугольника; и как вернуться от точки картинки к месту на предмете"""
    d=np.array([np.cos(yaw)*np.cos(UP),np.sin(UP),np.sin(yaw)*np.cos(UP)]);a=np.cross([0,1.,0],d);a/=np.linalg.norm(a);u=np.cross(d,a)
    p=np.c_[V@a,V@u,V@d];lo=p.min(0);p=(p-lo)*[PX,PX,1];w,h=(p.max(0)[:2]+3).astype(int);H=np.full((h,w),-9e9);I=np.zeros((h,w,3),np.float32);G=np.full((h,w),-1);col=C[:,:3].astype(float)*(.45+.60*np.clip(N@SUN,0,1)+.12*N[:,1])[:,None]
    for i,t in enumerate(T):
        A,B,Q=p[t];x0,y0=np.ceil(np.minimum(np.minimum(A,B),Q)[:2]-.5).astype(int);x1,y1=np.floor(np.maximum(np.maximum(A,B),Q)[:2]-.5).astype(int)
        if x1<x0 or y1<y0: continue
        k=(B[0]-A[0])*(Q[1]-A[1])-(B[1]-A[1])*(Q[0]-A[0])
        if abs(k)<1e-9: continue
        X=np.arange(x0,x1+1)+.5-A[0];Y=(np.arange(y0,y1+1)+.5-A[1])[:,None];s=(X*(Q[1]-A[1])-Y*(Q[0]-A[0]))/k;r=((B[0]-A[0])*Y-(B[1]-A[1])*X)/k;z=A[2]+s*(B[2]-A[2])+r*(Q[2]-A[2]);on=(s>=0)&(r>=0)&(s+r<=1);W=H[y0:y1+1,x0:x1+1];on&=z>W
        if on.any(): W[on]=z[on];c=col[t];G[y0:y1+1,x0:x1+1][on]=i;I[y0:y1+1,x0:x1+1][on]=(c[0]+s[...,None]*(c[1]-c[0])+r[...,None]*(c[2]-c[0]))[on]
    return H,I,G,lambda x,y:a*((x+.5)/PX+lo[0])+u*((y+.5)/PX+lo[1])+d*(H[y,x]+lo[2])
def rooms(H,I):
    """расстояние от каждой точки до ближайшей границы, в метрах"""
    solid=np.pad(H>-1e8,2);I=np.pad(I,((2,2),(2,2),(0,0)));edge=~solid
    for c in range(3): edge|=(maximum_filter(I[...,c],3)-minimum_filter(I[...,c],3))>STEP
    return (distance_transform_edt(~edge)/PX)[2:-2,2:-2]
def empty(o,yaw):
    """для etch.py: радиус, место и нормаль самого большого пустого круга вместе с уже положенным рисунком"""
    V,N,C,T=o.V,o.N,o.C,o.T
    if o.k: T=np.vstack([T]+[t+len(V) for t in o.t]);V=np.vstack([V]+o.v);N=np.vstack([N]+o.n);C=np.vstack([C]+o.c)
    H,I,G,back=paint(V,N,C,T,yaw);D=rooms(H,I);y,x=np.unravel_index(D.argmax(),D.shape);r=D[y,x];g=G[max(0,int(y-r*PX*.6)):int(y+r*PX*.6)+1,max(0,int(x-r*PX*.6)):int(x+r*PX*.6)+1];n=N[T[g[g>=0]]].reshape(-1,3).mean(0);return r,back(x,y),n/np.linalg.norm(n)
def load(name):
    b=open(f'{HERE}/{name}.bytes','rb').read();P,sc,N,C,S,T,_=surface(b,8,0);return P*sc,N/(np.linalg.norm(N,axis=1)[:,None]+1e-9),C,T
def blank(name):
    best=0;o=load(name)
    for yaw in(np.pi/2,np.pi/2+2.1,np.pi/2+4.2):
        H,I,*_=paint(*o,yaw);D=rooms(H,I)
        if D.max()>best: best=D.max();view=I,H>-1e8,np.unravel_index(D.argmax(),D.shape)
    return best,name,view if os.environ.get('SHEET') else None
def sheet(r,path,W=330,cols=6):
    from PIL import Image,ImageDraw
    S=Image.new('RGB',(cols*W,-(-len(r)//cols)*W),(96,122,60))
    for i,(q,name,(I,solid,at)) in enumerate(r):
        h,w=solid.shape;A=np.where(solid[...,None],I.clip(0,255),[96,122,60]).astype(np.uint8)[::-1];m=Image.fromarray(A);d=ImageDraw.Draw(m);y,x=h-1-at[0],at[1];d.ellipse([x-q*PX,y-q*PX,x+q*PX,y+q*PX],outline=(255,0,200));k=W/max(h,w);m=m.resize((max(1,int(w*k)),max(1,int(h*k))));S.paste(m,(i%cols*W,i//cols*W));ImageDraw.Draw(S).text((i%cols*W+4,i//cols*W+4),f'{name} {q:.2f}',fill=(255,255,255))
    S.save(path,quality=88)
if __name__=='__main__':
    A=sys.argv[1:] or [os.path.basename(p)[:-6] for p in glob.glob(HERE+'/*.bytes') if not p.endswith(('_s.bytes','_l.bytes'))]
    with ProcessPoolExecutor(4) as ex: r=sorted(ex.map(blank,A),key=lambda q:-q[0])
    for q in r: print('%.2f %s'%q[:2])
    if os.environ.get('SHEET'): sheet(r,os.environ['SHEET'])
