"""Ещё легче силуэты неподвижных предметов: в карту теней уходит столько треугольников, сколько нужно рисунку тени, и не больше.

OUT=models python dusk.py [ИМЯ…]     без имён берёт всё, что Scenery склеивает в куски теней

Смотрит на предмет с высоты солнца (46°) с четырёх сторон, упрощает прежний силуэт разными способами и берёт самый лёгкий, у которого
очертание тени почти не изменилось, а сам предмет не затеняет собственную освещённую сторону. Запускается после lean.py и shades.py, до press.py."""
import os,sys,glob,struct,ctypes,numpy as np
from concurrent.futures import ProcessPoolExecutor
from lean import surface,weld,first,flatless,fewer,lib,U,Fl,Z
SLOPPY=lib.meshopt_simplifySloppy;SLOPPY.restype=Z
OUT=os.environ.get('OUT','out')+'/env';PX=44;SUN=np.radians(46)
EDGE,OVER=.11,.02     # какой доле тени можно лечь иначе и какой доле предмета можно оказаться в ложной тени
def bones(b,o):
    """поверхность без нормалей и цветов: силуэт в конце файла"""
    n,sc=struct.unpack_from('<If',b,o);o+=8;P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3).astype(int);o+=n*6;t,=struct.unpack_from('<I',b,o);o+=4;return P,sc,np.frombuffer(b,'<u2',t,o).reshape(-1,3).astype(int),o+t*2
def sloppy(V,T,goal,err):
    T=T.astype(np.uint32).ravel();V=V.astype(np.float32);out=np.zeros(T.size,np.uint32)
    n=SLOPPY(out.ctypes.data_as(U),T.ctypes.data_as(U),Z(T.size),V.ctypes.data_as(Fl),Z(len(V)),Z(12),Z(goal*3),ctypes.c_float(err),None);return flatless(out[:n].reshape(-1,3).astype(int))
def seen(V,T,box,turn):
    """карта высот предмета, если смотреть от солнца"""
    c,s=np.cos(turn),np.sin(turn);x=V[:,0]*c+V[:,2]*s;z=V[:,2]*c-V[:,0]*s;y=V[:,1];u=x;v=y*np.cos(SUN)-z*np.sin(SUN);d=y*np.sin(SUN)+z*np.cos(SUN)
    n=int(box*2*PX)+2;H=np.full((n,n),-9e9,np.float32);p=np.c_[(u+box)*PX,(v+box)*PX,d][T];lo=np.maximum(np.ceil(p[:,:,:2].min(1)-.5),0).astype(int);hi=np.minimum(np.floor(p[:,:,:2].max(1)-.5),n-1).astype(int)
    for (a,b,q),(i0,j0),(i1,j1) in zip(p,lo,hi):
        if i1<i0 or j1<j0: continue
        w=(b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0])
        if abs(w)<1e-9: continue
        X=np.arange(i0,i1+1)+.5-a[0];Y=(np.arange(j0,j1+1)+.5-a[1])[:,None];s1=(X*(q[1]-a[1])-Y*(q[0]-a[0]))/w;s2=((b[0]-a[0])*Y-(b[1]-a[1])*X)/w
        h=np.where((s1>=-1e-6)&(s2>=-1e-6)&(s1+s2<=1.000001),a[2]+s1*(b[2]-a[2])+s2*(q[2]-a[2]),-9e9);S=H[j0:j1+1,i0:i1+1];np.maximum(S,h,out=S)
    return H
def judge(R,V,T,box,slack):
    """насколько тень другая и сколько предмета попало под собственный силуэт"""
    a=b=0
    for r,turn in R:
        H=seen(V,T,box,turn);on,was=H>-1e9,r>-1e9;area=max(was.sum(),1);a=max(a,(on^was).sum()/area);b=max(b,(on&was&(H>r+slack)).sum()/area)
    return a,b
def lighten(V,T,F=None,leafy=False):
    """V,T прежний силуэт, F полная сетка предмета. Возвращает новые треугольники по тем же вершинам"""
    full=(V,T) if F is None else F;box=float(np.linalg.norm(full[0],axis=1).max())+.05;R=[(seen(*full,box,t),t) for t in np.radians([20,110,200,290])];slack=.05
    e=judge(R,V,T,box,slack)
    if e[0]>.18 and F is not None: return lighten(V,T,None,leafy)     # часть предмета тени намеренно не отбрасывает: сравниваем с прежней тенью
    A,B=max(EDGE*(1.4 if leafy else 1),e[0]*1.3+.01),max(OVER*(3 if leafy else 1),e[1]*1.25+.005);best=T
    for k in(.1,.14,.19,.25,.32,.4,.5,.62,.75):
        goal=max(12,int(len(T)*k))
        if goal>=len(best): break
        for t in(fewer(V,T,goal,1,opts=8),sloppy(V,T,goal,1)):
            if len(t)>=len(best) or len(t)<8: continue
            q=judge(R,V,t,box,slack)
            if q[0]<=A and q[1]<=B: best=t
        if len(best)<len(T): break
    return best,e,judge(R,V,best,box,slack)
def dusk(path):
    b=open(path,'rb').read();name=os.path.basename(path)[:-6];h=b[:8]
    if name.endswith('_s'):
        P,sc,N,C,S,T,end=surface(b,8,0);S=np.zeros((len(P),0),int);w=weld(P,S);f=first(w);t=flatless(w[T])
        if len(t)<60: return
        t,e,q=lighten(P[f]*sc,t,None,True);u,t=np.unique(t,return_inverse=True);f=f[u];from lean import pack
        open(path,'wb').write(h+pack(P[f],sc,N[f],C[f],S[f],t.reshape(-1,3)));return name,len(T),t.size//3,e,q
    P,sc,N,C,S,T,o=surface(b,8,0)
    if o>=len(b): return
    skip=surface(b,o,0);at=skip[-1];Q,s2,t0,end=bones(b,at)
    if len(t0)<60: return
    t,e,q=lighten(Q*s2,t0,(P*sc,T));u,t=np.unique(t,return_inverse=True);from lean import pack
    none=np.zeros((0,0),int);open(path,'wb').write(b[:at]+pack(Q[u],s2,None,None,np.zeros((len(u),0),int),t.reshape(-1,3)));return name,len(t0),t.size//3,e,q
def every():
    L=[]
    for p in sorted(glob.glob(OUT+'/*.bytes')):
        n=os.path.basename(p)[:-6]
        if n.endswith('_s') and n[:-2]+'.bytes' and os.path.exists(f'{OUT}/{n[:-2]}.bytes'): L.append(p);continue
        if n.split('_')[0] in('gear','star','wear','hat','under','hit','shot','gain','left'): continue
        b=open(p,'rb').read()
        if b[:4]==b'EMS1' and surface(b,8,0)[-1]<len(b): L.append(p)
    return L
if __name__=='__main__':
    L=[f'{OUT}/{n}.bytes' for n in sys.argv[1:]] or every()
    with ProcessPoolExecutor(4) as ex: r=[x for x in ex.map(dusk,L) if x]
    for n,a,b,e,q in r: print(f'{n:14} {a:5} > {b:4}   очертание {e[0]:.3f} > {q[0]:.3f}   ложная тень {e[1]:.3f} > {q[1]:.3f}')
    print('всего',sum(x[1] for x in r),'>',sum(x[2] for x in r))
