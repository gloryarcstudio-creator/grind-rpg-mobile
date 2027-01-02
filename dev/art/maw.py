"""Морды зверей: глаз с радужкой и щелью зрачка, веки на кости Lids и нижняя челюсть на кости Maw.
Кости нужны только модели: в клипах их нет, глаза закрывает и пасть открывает сама игра (Mien в Actors.cs)."""
from sculpt import *
from emdl import *
from rig import Rig
from mien import sheet,soft
import numpy as np,trimesh,glance
from scipy.spatial.transform import Rotation as R
V=lambda *a:np.array(a,float)
def hinge(r,eyes=False,**add):
    """тот же скелет с костями морды: имя=(родитель, место). .base — скелет, для которого пишутся клипы.
    eyes — у каждого глаза своё веко (LidsL, LidsR): место и наклон им даст gaze"""
    if eyes: add={'LidsL':('Head',(0,0,0)),'LidsR':('Head',(0,0,0)),**add}
    N=list(r.names);P={n:r.pos[i] for i,n in enumerate(N)};Q={n:r.rot[i] for i,n in enumerate(N)};A={n:(N[r.par[i]] if r.par[i]>=0 else None) for i,n in enumerate(N)}
    for n,(a,p) in add.items(): N.append(n);P[n]=V(*p);Q[n]=R.identity();A[n]=a
    o=Rig(N,A,P,Q);o.__dict__.update({k:v for k,v in r.__dict__.items() if k not in o.__dict__});o.base=r;return o
def orb(r,c,s,rad,iris,out=22,up=4,slit=True,glow=.0,lid=None,open_=34,frown=10,white=None,tone=1.,lite=False,pupil=None,shine=None,under=26,bag=None,fine=False,ring=None):
    """один глаз: c — середина у правой (+x) стороны, s — сторона. out — насколько смотрит вбок, frown — злой прищур, lid — цвет века;
    lite — вдвое меньше треугольников, для зверей, которых в кадре много; pupil — свои полуоси зрачка в градусах; shine — блики: (размер, (вбок, вверх)); under — докуда поднято нижнее веко, ring — радиус радужки в градусах, bag — его цвет, если он не как у верхнего"""
    c=V(s*c[0],c[1],c[2]);T=R.from_euler('yx',[s*out,-up],degrees=True);glance.note(r,c=c,T=T.as_matrix(),rad=float(rad),s=s,iris=int(iris),white=None if white is None else int(white),lid=None if lid is None else int(lid),pupil=list(pupil or ((11,30) if slit else (19,19))),open=open_,frown=frown,under=under,fine=fine,disc=float(ring or (50. if fine else 46.)));iris=hexc(iris);o=[]
    def at(a,f,k):
        a,f,k=np.broadcast_arrays(a,f,k);a=np.radians(a);f=np.radians(f);return c+rad*k[...,None]*T.apply(np.stack([np.sin(a),np.cos(a)*np.sin(f),np.cos(a)*np.cos(f)],-1).reshape(-1,3)).reshape(np.shape(a)+(3,))
    def w(n,b='Head'): z=np.zeros((n,len(r.names)));z[:,r.i(b)]=1;return z
    def disc(rx,ry,cols,k,em=0.,n=12,mid=(0.,0.)):
        n=round(n*2.4) if fine else max(5,round(n*.75)) if lite else n
        q=np.arange(n+1)*2*np.pi/n;S=np.array([.0 if fine else .02]+[(i+1)/(len(cols)-1) for i in range(len(cols)-1)]);A=mid[0]+rx*S[:,None]*np.cos(q);F=mid[1]+ry*S[:,None]*np.sin(q);C=np.array([[np.clip((hexc(x) if np.ndim(x)==0 else x)*(1-.22*max(0,np.sin(u))+(.34*max(0,-np.sin(u))-.16*max(0,np.sin(u)) if fine else 0)),0,1) for u in q] for x in cols]);o.append(sheet(r,at(A,F,k),C,w(A.size),em=em))
    A=np.linspace(-84,84,15 if fine else 5 if lite else 7);F=np.linspace(-82,82,11) if fine else np.array([-78,-26,26,78.] if lite else [-80,-40,0,40,80.]);G,Q=np.meshgrid(A,F);b=hexc(white) if white is not None else iris*.30;o.append(sheet(r,at(G,Q,np.ones_like(G)),np.tile(b,G.shape+(1,)),w(G.size)))
    disc(*((ring,ring) if ring else (50,50) if fine else (46,46)),[iris*1.15+.08,iris*1.0,iris*.45] if lite else [iris*1.15+.08,iris*1.05,iris*.90,iris*.45],1.03 if lite else 1.015,glow)
    big=pupil is not None and min(pupil)>26;disc(*(pupil or ((11,30) if slit else (19,19))),[0x0A0708]*(3 if big else 2 if lite else 4),1.06 if lite else 1.04,n=10)
    for q,mid in shine or [(13 if lite else 9,(-15,20))]: disc(q,q,[0xFFFFFF]*2,1.078 if fine and lite else 1.055 if fine else 1.09 if big else 1.07 if lite else 1.065,1.,7,mid)
    if lid is not None:
        L=hexc(lid)*tone;S=[0,8,22,42,66,98] if fine else [0,32,62,98] if lite else [0,14,40,95];P=np.array([[at(np.array(a),np.array(open_-frown*(-a*s)/60+q),(1.23 if lite else 1.13)-.04*(q>60)) for a in A] for q in S]);o.append(sheet(r,P,np.array([[L*(.72 if q==0 else 1.) for a in A] for q in S]),w(P.shape[0]*P.shape[1],'Lids' if 'LidsL' not in r.names else 'LidsL' if s>0 else 'LidsR')))
        S=[0,8,28,55] if fine else [0,55] if lite else [0,12,55];P=np.array([[at(np.array(a),np.array(-under-q),(1.15 if lite else 1.09)-.03*(q>20)) for a in A] for q in S]);D=L if bag is None else hexc(bag)*tone;o.append(sheet(r,P,np.array([[D*(.82 if q==0 else .95) for a in A] for q in S]),w(P.shape[0]*P.shape[1])))
    for q in o:        # лицом наружу от середины глаза, куда бы он ни смотрел
        x=np.cross(q.v[q.f[:,1]]-q.v[q.f[:,0]],q.v[q.f[:,2]]-q.v[q.f[:,0]])
        if (x*(q.v[q.f].mean(1)-c)).sum()<0: q.f=q.f[:,::-1];q.cc=q.cc[:,::-1]
    return o
def gaze(r,m,c,rad,iris,out=40,up=4,sink=.42,fine=True,**k):
    """пара глаз обычного зверя: c — примерное место, сам глаз садится на шкуру m, утопленный на долю sink"""
    t=trimesh.Trimesh(m.v,m.f,process=False);o=[]
    for s,b in((1,'LidsL'),(-1,'LidsR')):
        T=R.from_euler('yx',[s*out,-up],degrees=True);d=T.apply(V(0,0,1));p=V(s*c[0],c[1],c[2]);h,_,_=t.ray.intersects_location([p+d*rad*6],[-d]);p=h[((h-p)@d).argmax()] if len(h) else p
        e=p-d*rad*sink;i=r.i(b);r.pos[i]=e;r.rot[i]=T;o.append(orb(r,(s*e[0],e[1],e[2]),s,rad,iris,out=out,up=up,lite=not fine,fine=fine,**k))
    return o
def fang(r,a,b,ra,bone,col=0xFFF3D6,bend=V(0,0,0)): return rod(r,[V(*a),(V(*a)+V(*b))/2+bend,V(*b)],[ra,ra*.72,.002],col,bone,5)
def fangs(r,row,bone,col=0xFFF3D6):
    """row: (x, y, z, длина со знаком, толщина) — по обе стороны"""
    return [fang(r,(s*x,y,z),(s*x*1.04,y+h,z+.01),t,bone,col) for x,y,z,h,t in row for s in((-1,1) if x else (1,))]
def on(m,x,y,up=.0):
    """точка на шкуре прямо перед мордой"""
    t=trimesh.Trimesh(m.v,m.f,process=False);h,_,_=t.ray.intersects_location([[x,y,9.]],[[0,0,-1.]]);return V(x,y,(h[:,2].max() if len(h) else m.v[:,2].max())+up)
def scar(r,m,pts,ra,col,bone='Head'): return rod(r,[on(m,x,y,ra*.15) for x,y in pts],[.003]+[ra]*(len(pts)-2)+[.003],col,bone,5,sy=.6)
def unit_(a): return a/max(1e-9,np.linalg.norm(a))
def pairs(f):
    """какие треугольники держатся вместе: общая точка"""
    a={};o=[]
    for i,t in enumerate(f):
        for q in t:
            if q in a: o.append((a[q],i))
            a[q]=i
    return np.array(o) if o else np.zeros((0,2),int)
def cut(m,sel,side):
    """режет выбранные треугольники плоскостью: side — расстояние до неё в каждой точке. Возвращает (верх, низ, остальное) как списки кусков"""
    def pick(i): return M(m.v,m.f[i],m.fc[i],m.w,m.em[i],m.cr[i],None if m.nn is None else m.nn[i],None if m.cc is None else m.cc[i])
    d=side[m.f];up=(d>=0).all(1);lo=(d<=0).all(1)&~up;mix_=sel&~up&~lo;V_=[];W_=[];F_=([],[]);A_=([],[])
    for i in np.where(mix_)[0]:
        q=d[i];c=[(1.*(np.arange(3)==k)) for k in range(3)];ring=[]
        for k in range(3):
            j=(k+1)%3;ring.append((c[k],q[k]))
            if q[k]*q[j]<0: t=q[k]/(q[k]-q[j]);ring.append((c[k]*(1-t)+c[j]*t,0.))
        for z,sg in((0,1),(1,-1)):
            P=[b for b,x in ring if x*sg>=0]
            for k in range(1,len(P)-1): F_[z].append((i,np.array([P[0],P[k],P[k+1]])))
    def build(L):
        if not L: return None
        i=np.array([a for a,_ in L]);B=np.array([b for _,b in L]);v=np.einsum('nab,nbc->nac',B,m.v[m.f[i]]).reshape(-1,3);w=np.einsum('nab,nbc->nac',B,m.w[m.f[i]]).reshape(len(v),-1);g=lambda a:None if a is None else np.einsum('nab,nbc->nac',B,a[i])
        return M(v,np.arange(len(v)).reshape(-1,3),m.fc[i],w,m.em[i],m.cr[i],g(m.nn),g(m.cc))
    return [pick(sel&up),build(F_[0])],[pick(sel&lo),build(F_[1])],pick(~sel)
def gape(r,m,hinge_,slope=0.,z1=None,soft_=.04,teeth=(),low=(),lip=0x2A1A1C,skin=0x8E3B3C,tongue=0xC4555A,tooth=0xFFF3D6,line=.006,glow=0.,arch=.35,lick=1.,n=13,fur=None,bone='Head',ends=78,seal=0):
    """разрезает готовую морду по линии рта и отдаёт низ кости Maw. hinge_ — (y, z) сустава челюсти, slope — наклон линии рта вперёд;
    teeth, low — верхние и нижние зубы: (место вдоль рта 0..1 от угла к носу, длина, толщина), fur — шерсть, которую надо поделить так же, seal — на сколько градусов у угла рта сходит разрез, glow — жар в глотке; lick — толщина языка"""
    y0,z0=hinge_;Y=lambda z:y0+slope*(z-z0);h=m.w[:,r.i(bone)]+m.w[:,r.i('Maw')]>.5;sel=h[m.f].all(1)&(m.v[m.f][:,:,2].max(1)>z0)
    t=trimesh.Trimesh(m.v,m.f[sel],process=False);I=trimesh.ray.ray_pyembree.RayMeshIntersector(t);u=np.linspace(-1,1,n);th=np.radians(np.sign(u)*np.abs(u)**1.5*ends);R0=[]
    for a in th:       # линия рта: последнее попадание луча из сустава
        d=unit_(V(np.sin(a),slope*np.cos(a),np.cos(a)));x,_,_=I.intersects_location([V(0,y0,z0)],[d],multiple_hits=True);R0.append(V(0,y0,z0)+d*(np.linalg.norm(x-V(0,y0,z0),axis=1).max() if len(x) else np.nan))
    R0=np.array(R0);bad=np.isnan(R0[:,0])
    if bad.any(): raise ValueError('линия рта мимо морды')
    R0=(R0+R0[::-1]*V(-1,1,1))/2;up,lo,rest=cut(m,sel,m.v[:,1]-Y(m.v[:,2]))
    def drop(q):       # низ морды уходит на челюсть, у сустава плавно
        if q is None: return None
        k=np.clip((q.v[:,2]-z0)/soft_,0,1);
        if seal: k=k*np.clip((ends+seal*.4-np.degrees(np.arctan2(np.abs(q.v[:,0]),q.v[:,2]-z0)))/seal,0,1)
        b=r.i(bone);j=r.i('Maw');s=q.w[:,b]+q.w[:,j];q.w=q.w.copy();q.w[:,j]=s*k;q.w[:,b]=s*(1-k);return q
    def tidy(q):
        i=np.unique(q.f);o=np.zeros(len(q.v),int);o[i]=np.arange(len(i));return M(q.v[i],o[q.f],q.fc,q.w[i],q.em,q.cr,q.nn,q.cc)
    o=[rest]+[q for q in up if q is not None]+[drop(tidy(q)) for q in lo if q is not None and len(q.f)];o=[tidy(q) if len(q.f) else q for q in o]
    if fur is not None:
        lab=trimesh.graph.connected_component_labels(pairs(fur.f),node_count=len(fur.f));w=fur.w.copy();b=r.i(bone);j=r.i('Maw')
        root=fur.v[fur.f[:,0]]
        for g in np.unique(lab):
            i=np.unique(fur.f[lab==g]);p=fur.v[i].mean(0)
            if w[i[0],b]>.5 and p[2]>z0+soft_*.5 and p[1]<Y(p[2]): w[i,j]=w[i,b];w[i,b]=0
        o.append(M(fur.v,fur.f,fur.fc,w,fur.em,fur.cr,fur.nn,fur.cc))
    C=V(0,y0,z0+.0);wide=np.abs(R0[:,0]).max()
    def inner(sg,b):   # нёбо и дно пасти
        P=np.array([[C+(q-C)*k+V(0,sg*wide*arch*(1-k*k)*(.2+.8*np.clip((q[2]-z0)/(R0[:,2].max()-z0+1e-9),0,1)),0) for q in R0] for k in(.999,.66,.33,.02)]);c=np.array([hexc(lip),hexc(skin),hexc(skin)*.72,hexc(skin)*.35]);w=np.zeros((P.shape[0]*n,len(r.names)));k=np.clip((P.reshape(-1,3)[:,2]-z0)/soft_,0,1) if b=='Maw' else np.zeros(P.shape[0]*n);w[:,r.i('Maw')]=k;w[:,r.i(bone)]=1-k
        q=sheet(r,P,np.repeat(c[:,None],n,1),w,75,glow);nn=np.cross(q.v[q.f[:,1]]-q.v[q.f[:,0]],q.v[q.f[:,2]]-q.v[q.f[:,0]])[:,1].sum()
        if nn*sg>0: q.f=q.f[:,::-1];q.cc=q.cc[:,::-1]
        return q
    o+=[inner(1,bone),inner(-1,'Maw')]
    if line:           # тёмная губа по обе стороны разреза: узкая полоска, которая чуть выступает над шкурой
        for sg,b in((1,bone),(-1,'Maw')):
            e=np.clip((1-np.abs(u))*4,.25,1)[:,None];d=(R0-C)/np.maximum(np.linalg.norm(R0-C,axis=1),1e-9)[:,None];P=np.array([R0-d*line*1.5,R0+d*line*1.5*e+V(0,sg*line*.5,0)*e,R0-d*line*.4+V(0,sg*line*2.2,0)*e]);w=np.zeros((3*n,len(r.names)));w[:,r.i(b)]=1;c=hexc(lip);q=sheet(r,P,np.repeat(np.array([c*.6,c,c*1.25])[:,None],n,1),w,60)
            x=np.cross(q.v[q.f[:,1]]-q.v[q.f[:,0]],q.v[q.f[:,2]]-q.v[q.f[:,0]]);z=(x*(q.v[q.f].mean(1)-C)*V(1,0,1)).sum(1).sum()
            if z<0: q.f=q.f[:,::-1];q.cc=q.cc[:,::-1]
            o.append(q)
    def rim(f):        # точка на линии рта: f от угла к носу
        s=f*(n//2);i=min(int(s),n//2-1);return R0[i]*(1-(s-i))+R0[i+1]*(s-i)
    for row,sg,b in((teeth,-1,bone),(low,1,'Maw')):
        for f,L,ra in row:
            p=rim(f);q=C+(p-C)*.93
            for s in((-1,1) if f<.999 else (1,)): a=q*V(-s,1,1);o.append(fang(r,a-V(0,sg*L*.12,0),a+V(-s*0,sg*L,L*.12),ra,b,tooth))
    if tongue is not None: e=C+(rim(1.)-C)*.80;k=wide*.40*lick;o.append(rod(r,[C+V(0,-k*.55,(e[2]-z0)*.12),(C+e)/2+V(0,-k*.20,0),e+V(0,-k*.35,0)],[k*.7,k*.9,k*.35],tongue,'Maw',6,crease=80,sy=.45))
    return M.join(o)
