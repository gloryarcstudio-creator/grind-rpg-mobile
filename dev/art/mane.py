"""Грива зверя настоящими прядями (версия 402): прядь длинная, из трёх сходящихся в остриё лент, корень тёмный, середина рыжая, конец светлый.
Клоки fur.fleece с тремя круглыми концами вблизи похожи на пластины, поэтому вокруг морды Шатуна их заменяет grove()."""
import numpy as np
from sculpt import M,wrow
from fur import spots
LOG=[]          # оси лент для росписи: место, вдоль, поперёк, полуширина, пройденная длина, номер
HAIR_=7.2/255          # метка волос, альфа 248
unit=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
ID=[0]
ROWS=(0,.22,.45,.66,.84);WIDE=(.72,1.,.90,.62,.30)
def lock(p,n,d,L,W,lift,drop,paint,rng,strands=3,wave=.35):
    """одна прядь: p корень, n нормаль, d куда растёт; paint(доля длины) -> цвет"""
    d=unit(d-n*(d@n));x=np.cross(n,d);v=[];f=[];C=[];N=[];ph=rng.uniform(0,6.3);turn=rng.normal()*.10
    for s,l,w in((0,1.,1.),(1,rng.uniform(.66,.86),.78),(-1,rng.uniform(.66,.86),.78))[:strands]:
        a=p-n*L*.05-d*L*.10+x*W*.46*s;h=unit(d+x*(.16*s+turn));b=len(v);k=rng.uniform(.94,1.07)*(1. if s==0 else .95)
        at=lambda u:a+h*L*l*u+n*L*lift*(1.9*u-1.20*u*u)+np.array([0,-1.,0])*L*drop*u*u+x*W*wave*np.sin(u*3.4+ph)*u
        for u,ww in zip(np.linspace(0,1,13),np.interp(np.linspace(0,1,13),(*ROWS,1.),(*WIDE,.04))): q=at(u);e=unit(at(u+.05)-at(u-.05));LOG.append(np.r_[q,e,unit(np.cross(n,e)),W*w*ww,u*l*L,ID[0]])
        ID[0]+=1
        for u,ww in zip(ROWS,WIDE):
            q=at(u);e=unit(at(u+.05)-at(u-.05));y=unit(np.cross(n,e));m=unit(np.cross(e,y));g=W*w*ww;c=paint(u*l)
            v+=[q+y*g-m*g*.34,q+m*g*.30,q-y*g-m*g*.34];N+=[unit(m+y*.62),m,unit(m-y*.62)];C+=[c*.80*k,c*1.05*k,c*.80*k]
        v.append(at(1.));N.append(unit(at(1.)-at(.9)+n*L*.1));C.append(paint(l)*1.05*k);R=len(ROWS)
        for i in range(R-1):
            for j in(0,1): r=b+3*i+j;f+=[[r,r+1,r+4],[r,r+4,r+3]]
        r=b+3*(R-1);f+=[[r,r+1,r+3],[r+1,r+2,r+3]]
    return v,f,N,C
def grove(r,m,c,L,W,gap,ok,colour,seed=1,bone='Head',size=None,fall=(0,-.25,-.35),lift=.30,drop=.18,n=5000,stray=.10,strands=3,wave=.45,face=None):
    """пряди по готовой форме m, растут от точки c наружу. colour(место корня, доля длины) -> цвет"""
    rng=np.random.default_rng(seed+70);S=spots(m,n,lambda p,b,q:L*gap*(size(p) if size else 1),lambda p,b,q:ok(p,q),seed);v=[];f=[];N=[];C=[];c=np.array(c,float)
    for p,q,w,_,b in S:
        if face is not None: q=unit(q*[1,.1,1]+np.array(face,float))
        l=L*(size(p) if size else 1)*rng.uniform(.84,1.16);d=unit(p-c)+np.array(fall,float)+rng.normal(size=3)*stray;o=lock(p,q,d,l,l*W*rng.uniform(.88,1.12),lift*rng.uniform(.75,1.25),drop,lambda t:colour(p,t),rng,strands,wave);z=len(v);v+=o[0];f+=[[a+z for a in t] for t in o[1]];N+=o[2];C+=o[3]
    v=np.array(v);f=np.array(f);N=np.array(N);C=np.clip(np.array(C),0,1);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];print('   прядей',len(S),'треугольников',len(f));return M(v,f,C[f].mean(1),wrow(r,len(v),bone),np.full(len(f),HAIR_),80,N[f],C[f])
def shades(*L):
    """цвет по доле длины: (доля,цвет)…"""
    t0=[a for a,_ in L];K=np.array([[c>>16&255,c>>8&255,c&255] for _,c in L])/255.;return lambda t:np.array([np.interp(t,t0,K[:,i]) for i in range(3)])
