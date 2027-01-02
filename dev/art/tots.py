"""Питомцы ближе к своим портретам (версия 404): голова и глаза крупнее, на щеках, ушах и чубе настоящие длинные пряди со светлыми концами (mane.py), ресницы.
grown() раздаёт голову уже собранного зверя вместе с костями, глазами и записями для росписи. Роспись в totwork.py"""
import os
import numpy as np
import fur,mane as MN
from sculpt import M,wrow
from fur import twin
GLOSS=4.2/255          # метка блеска, альфа 251
HERE=os.path.dirname(os.path.abspath(__file__))
unit=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
def start(): MN.LOG.clear();MN.ID[0]=0
def grown(n,r,m,K,P,D=(0,0,0),neck=()):
    """голова крупнее в K раз от точки P и сдвинута на D; кости шеи neck=((имя,доля)…) едут на свою долю сдвига"""
    from scipy.spatial import cKDTree
    P=np.array(P,float);D=np.array(D,float);up=lambda q:P+(np.asarray(q,float)-P)*K+D;dn=lambda q:P+(np.asarray(q,float)-D-P)/K
    nm=r.names;top=[i for i,x in enumerate(nm) if x.startswith(('Head','Maw','Lids','Ear'))];v0=m.v.copy();m.v=v0+m.w[:,top].sum(1)[:,None]*(up(v0)-v0)
    for b,k in neck: m.v+=m.w[:,nm.index(b)][:,None]*D*k
    T=cKDTree(v0)
    for a in('P','Q'):
        if a in fur.VEST: d,i=T.query(fur.VEST[a]);fur.VEST[a]=fur.VEST[a]+(m.v-v0)[i]
    for i,x in enumerate(nm):
        if x.startswith(('Maw','Lids','Ear')): r.pos[i]=up(r.pos[i])
    for b,k in (*neck,('Head',1.)): r.pos[nm.index(b)]=r.pos[nm.index(b)]+D*k
    for e in getattr(r,'eyes',()): e['c']=up(e['c']).tolist();e['rad']*=K
    F=fur.FACE
    if F:
        F.update(nose=(up(F['nose'][0]),np.array(F['nose'][1],float)*K),eye=(up(F['eye'][0]),np.array(F['eye'][1],float)*K),lip=[tuple(up(q)) for q in F['lip']],size=F['size']*K,reach=F.get('reach',.20)*K)
        if 'paint' in F: old=F['paint'];F['paint']=lambda p_:old(tuple(dn(np.stack([np.asarray(x,float) for x in p_],-1)).T))
    if MN.LOG:
        Q=np.array(MN.LOG);MN.LOG.clear();Q=np.vstack([Q,Q*np.r_[-1,1,1,-1,1,1,-1,1,1,1,1,1]+np.r_[np.zeros(11),1000]]);Q[:,:3]=up(Q[:,:3]);Q[:,9:11]*=K;d_=HERE+'/models/skin/tufts';os.makedirs(d_,exist_ok=True);np.savez_compressed(f'{d_}/{n}.npz',Q=Q.astype('f4'))
    return m
def lashes(r,col=0x1E1628,wide=5.,spikes=((.60,12.,9.),(.80,17.,14.),(.99,23.,19.))):
    """ресницы по краю верхнего века: тонкая тёмная дуга, к внешнему уголку толще и с тремя завитками. Сидят на кости века, поэтому моргают вместе с ним"""
    o=[];c=np.array([col>>16&255,col>>8&255,col&255])/255.
    for e in r.eyes:
        C,T,R,s=np.array(e['c']),np.array(e['T']),e['rad'],e['s'];b='LidsL' if s>0 else 'LidsR'
        def at(a,f,k): a=np.radians(a*s);f=np.radians(f);return C+R*k*(T@np.array([np.sin(a),np.cos(a)*np.sin(f),np.cos(a)*np.cos(f)]))
        lid=lambda a:e['open']+e['frown']*a/60;v=[];f=[]
        A=np.linspace(-58,70,15);n=len(A)
        for a in A: t=(a+58)/128;h=wide*(.20+.80*t**1.3);k=1.19+.05*t;v+=[at(a,lid(a)-h*.25,k-.05),at(a,lid(a)+h*.35,k+.055),at(a,lid(a)+h,k-.02)]
        for i in range(n-1):
            for j in(0,1): q=3*i+j;f+=[[q,q+3,q+4],[q,q+4,q+1]]
        for u,da,df in spikes:
            a=-58+128*u;b0=len(v);w=3.6;v+=[at(a-w,lid(a-w)+1,1.20),at(a+w,lid(a+w)+1,1.20),at(a+da*.55,lid(a)+df*.62+3,1.30),at(a+da,lid(a)+df+4,1.34)];f+=[[b0,b0+1,b0+2],[b0+1,b0+3,b0+2]]
        v=np.array(v);f=np.array(f);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*(v[f].mean(1)-C)).sum(1)<0;f[bad]=f[bad][:,::-1];f=np.vstack([f,f[:,::-1]]) if False else f
        o.append(M(v,f,np.tile(c,(len(f),1)),wrow(r,len(v),b),np.full(len(f),GLOSS),80))
    return o
def over(r,m,side,rows,shade,L,W,bone='Head',seed=4,lift=.2,strands=3,wave=.2):
    """пряди по списку мест: (место, куда растёт, множитель длины); место садится на готовую форму m. Четвёртым можно назвать, куда прядь смотрит лицом: так чуб встаёт дыбом"""
    import trimesh
    t=trimesh.Trimesh(m.v,m.f,process=False);rng=np.random.default_rng(seed);v=[];f=[];N=[];C=[]
    for p,d,k,*up in rows:
        q,_,i=t.nearest.on_surface([p]);q=q[0];n=unit(up[0]) if up else t.face_normals[i[0]];o=MN.lock(q-n*L*.02,n,np.array(d,float),L*k,W*min(1,k+.1),lift,0.,shade,rng,strands,wave);z=len(v);v+=o[0];f+=[[a+z for a in x] for x in o[1]];N+=o[2];C+=o[3]
    v=np.array(v);f=np.array(f);N=np.array(N);C=np.clip(np.array(C),0,1);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];return M(v,f,C[f].mean(1),wrow(r,len(v),bone),np.full(len(f),MN.HAIR_),80,N[f],C[f])
