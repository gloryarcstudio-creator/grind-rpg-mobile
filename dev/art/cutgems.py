"""Самоцветы Титана для алтаря и хранителей: та же огранка и тот же свет внутри, что на значках (jewels.py), но настоящими гранями и в золотой оправе.
Пишет models/env/titan_gem0..6, их развёртку в models/skin и общий лист Skins/gems.jpg (4 на 2 клетки). Потом press.py env/titan_gem0 ... env/titan_gem6.
Камень лежит лицом к -z, верх картинки вверху, середина в нуле; половина ширины примерно R метра. Рисунок — сам цвет (вершины белые), поэтому игра его не красит, только гасит пустое гнездо."""
import sys,os
from multiprocessing import Pool
import numpy as np
from scipy import ndimage as nd
from PIL import Image
import jewels as J, frames as F
from props import S
HERE=os.path.dirname(os.path.abspath(__file__));RAW=os.environ.get('OUT') or HERE+'/models';SKINS=HERE+'/../UnityProject/Assets/Resources/Skins/'
R=.25;CELL=256;K=.95;GLOW=.50          # размер камня, клетка листа, доля клетки под камнем, сколько цвета светится само
GOLD=[(.55,.33,.10),(.93,.66,.22),(1.,.80,.36),(.80,.52,.16),(.46,.27,.08)]
PRONGS=(8,6,8,8,7,8,6);TURN=(np.pi/4,np.pi/6,np.pi/8,np.pi/4,np.pi/2,np.pi/8,np.pi/6)
def clip(P,a,b,c):
    """оставить от выпуклого многоугольника ту часть, где a*x+b*y<=c"""
    o=[];n=len(P);d=[a*x+b*y-c for x,y in P]
    for i in range(n):
        j=(i+1)%n
        if d[i]<=0: o.append(P[i])
        if (d[i]<0)!=(d[j]<0) and abs(d[i]-d[j])>1e-12: t=d[i]/(d[i]-d[j]);o.append((P[i][0]+(P[j][0]-P[i][0])*t,P[i][1]+(P[j][1]-P[i][1])*t))
    return o
def picture(i):
    """клетка листа: цвет камня, у края чуть темнее, за краем тот же цвет, чтобы оправа не ловила чужого"""
    C,M,d=J.stone(i,CELL,K);s=1-.45*np.exp(-np.maximum(d,0)/5.);C=C*s[...,None];q=nd.distance_transform_edt(~M,return_distances=False,return_indices=True);C=C[q[0],q[1]]
    w=F.S;return C.reshape(CELL,w,CELL,w,3).mean((1,3))
def rim(N,D,t):
    """где край камня в стороне t"""
    side=abs(N[:,2])<=.02;u=np.stack([np.cos(t),np.sin(t)],-1);q=u@N[side][:,:2].T;r=np.where(q>1e-6,D[side]/np.maximum(q,1e-6),9).min(1);return u*r[:,None]
def ball():
    """шарик из двадцатигранника, поделённого один раз; изнанка не нужна"""
    from scipy.spatial import ConvexHull
    g=(1+5**.5)/2;V=np.array([p for a in(-1,1) for b in(-g,g) for p in((0,a,b),(a,b,0),(b,0,a))]);V/=np.linalg.norm(V,axis=1)[:,None];H=ConvexHull(V).simplices
    V=np.vstack([V]+[(V[a]+V[b])[None]/np.linalg.norm(V[a]+V[b]) for a,b in {tuple(sorted((f[k],f[k-1]))) for f in H for k in range(3)}]);f=ConvexHull(V).simplices;return V,f[V[f].mean(1)[:,2]>-.25]
def build(i):
    N,D=J.planes(J.CUTS[i]);s=S();UV=[];up=np.where(N[:,2]>.02)[0];side=np.where(abs(N[:,2])<=.02)[0]
    put=lambda p:np.array([-p[0]*R,-p[1]*R,-p[2]*R])        # поле камня (y вниз, z к зрителю) в место модели
    def face(ps,n,c,a,uv=None):
        o=len(s.v);s.v+=[put(p) for p in ps];s.n+=[np.array([-n[0],-n[1],-n[2]])]*len(ps) if np.ndim(n[0])==0 else [np.array([-q[0],-q[1],-q[2]]) for q in n];s.c+=[np.array(c)]*len(ps) if np.ndim(c[0])==0 else list(c);s.a+=[a]*len(ps)
        s.t+=[[o,o+k,o+k+1] for k in range(1,len(ps)-1)];UV.extend(uv if uv is not None else [(0,0)]*len(ps))
    x0,y0=i%4,i//4
    def at(x,y): return((x0+.5+x/2.16*K)/4,(y0+.5+y/2.16*K)/2)
    for g in up:
        P=[(-1.2,-1.2),(1.2,-1.2),(1.2,1.2),(-1.2,1.2)];a=N[g]
        for h in side: P=clip(P,N[h,0],N[h,1],D[h])
        for h in up:
            if h!=g: b=N[h];P=clip(P,-a[0]/a[2]+b[0]/b[2],-a[1]/a[2]+b[1]/b[2],D[h]/b[2]-D[g]/a[2])
            if len(P)<3: break
        if len(P)<3 or abs(sum(P[k][0]*P[k-1][1]-P[k][1]*P[k-1][0] for k in range(len(P))))<1e-4: continue
        face([(x,y,(D[g]-a[0]*x-a[1]*y)/a[2]) for x,y in P],a,(1,1,1),1-GLOW,[at(x,y) for x,y in P])
    n=40;t=np.arange(n)*2*np.pi/n+.01;E=rim(N,D,t);z=np.zeros(n)
    for k in range(n):          # низ камня: простой конус, его почти не видно
        A,B=E[k],E[(k+1)%n];m=np.cross(np.array([B[0]-A[0],B[1]-A[1],0]),np.array([-A[0],-A[1],-.62]));m/=np.linalg.norm(m)
        if m@np.array([A[0],A[1],-.3])<0: m=-m
        face([(A[0],A[1],-.02),(B[0],B[1],-.02),(0,0,-.62)],m,np.array(F.rgb(J.HUES[i][1])),1-GLOW)
    # оправа: валик по краю, у каждого ряда свой оттенок золота
    d=np.roll(E,-1,0)-np.roll(E,1,0);o=np.stack([d[:,1],-d[:,0]],1);o/=np.linalg.norm(o,axis=1)[:,None]+1e-9;o*=np.sign((o*E).sum(1))[:,None]
    sec=[(-.055,.045),(.0,.115),(.075,.110),(.135,.03),(.115,-.09),(.02,-.12)];j=len(sec);V_=np.array([[(*(E[k]+o[k]*a),b) for a,b in sec] for k in range(n)]);mid=np.array([.045,-.005]);NN=np.array([[(*(o[k]*(a-mid[0])),b-mid[1]) for a,b in sec] for k in range(n)]);NN/=np.linalg.norm(NN,axis=2)[...,None]
    G=[GOLD[0],GOLD[2],GOLD[1],GOLD[3],GOLD[4],GOLD[4]]
    for k in range(n):
        l=(k+1)%n
        for q in range(j-1): face([V_[k,q],V_[l,q],V_[l,q+1],V_[k,q+1]],[NN[k,q],NN[l,q],NN[l,q+1],NN[k,q+1]],[G[q],G[q],G[q+1],G[q+1]],250/255)
    # лапки: шарики на валике
    BV,BF=ball()
    for k in range(PRONGS[i]):
        t_=TURN[i]+k*2*np.pi/PRONGS[i];e=rim(N,D,np.array([t_]))[0];u=e/np.linalg.norm(e);c=np.array([*(e+u*.045),.085])
        for f in BF: face([c+BV[q]*.105 for q in f],[BV[q] for q in f],[GOLD[2] if BV[q][1]<.2 else GOLD[3] for q in f],250/255)
    name=f'titan_gem{i}';s.save(name);uv=np.array(UV);assert len(uv)==len(s.v);np.clip(np.round(uv*65535),0,65535).astype('<u2').tofile(f'{RAW}/skin/{name}.uv');return name,len(s.v),len(s.t)
if __name__=='__main__':
    with Pool(4) as p: C=p.map(picture,range(7),chunksize=1);B=p.map(build,range(7),chunksize=1)
    A=np.full((2*CELL,4*CELL,3),.5)
    for i,c in enumerate(C): y,x=i//4*CELL,i%4*CELL;A[y:y+CELL,x:x+CELL]=c
    Image.fromarray(np.round(np.clip(A*.5,0,.5)*255).astype('u1')).save(SKINS+'gems.jpg',quality=95,subsampling=0);print(*B)
