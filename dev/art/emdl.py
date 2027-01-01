"""Запись моделей и клипов в формат игры. Здесь же переход в левую систему координат Unity: x меняет знак."""
import struct, numpy as np
from sculpt import *
import glance
def s8(x): b=x.encode();return struct.pack('<B',len(b))+b
def qf(q): q=np.asarray(q,float);return q*np.array([1,-1,-1,1])
def vf(p): return np.asarray(p,float)*np.array([-1,1,1])
from rig import Rig
EXTRA={'Cape1','Cape2','Cape3','Tail1','Tail2','Tail3','Tail4','Tail6','Ear1.L','Ear1.R','Lids','Mouth'}
UPPER={'Torso','Chest','Neck','Head','Neck1','Neck2','Neck3','Ear1.L','Ear1.R'}|{b+s for b in('Shoulder','UpperArm','LowerArm','Wrist') for s in('.L','.R')}
def drape_(*q):
    import muffler;return muffler.ease(*q)          # внутри: muffler сам берёт этот файл через sculpt
def write_model(path,rig,m,rigname,height,springs={},strength=.55,rootscale=1.,grade=.16):
    cv=getattr(m,'cv',None);eyes=getattr(rig,'eyes',[]);cloth=getattr(rig,'cloth',[]);u,i=np.unique(m.f,return_inverse=True);cv=1. if cv is None else cv[u];m=M(m.v[u],i.reshape(-1,3),m.fc,m.w[u],m.em,m.cr,m.nn,m.cc)
    used=m.w.sum(0)>1e-6;need=used.copy()
    for i in range(len(rig.names)-1,-1,-1):
        if need[i] and rig.par[i]>=0: need[rig.par[i]]=True
    keep=[i for i,n in enumerate(rig.names) if need[i] or n not in EXTRA or n in getattr(rig,'keep',())]
    if len(keep)<len(rig.names): rig=Rig([rig.names[i] for i in keep],{rig.names[i]:(rig.names[rig.par[i]] if rig.par[i]>=0 else None) for i in keep},{rig.names[i]:rig.pos[i] for i in keep},{rig.names[i]:rig.rot[i] for i in keep});m.w=m.w[:,keep]
    a=1-(1-ao(m,strength))*cv;a=np.where(m.w[:,rig.i('Lids')]>.5,np.maximum(a,.93),a) if 'Lids' in rig.names else a;a=glance.ease(a,m,rig,eyes,path);a=drape_(a,m,rig,cloth,path);N=corner_normals(m.v,m.f,m.cr);N=N if m.nn is None else np.where(np.isnan(m.nn),N,m.nn);h=m.v[:,1].max();a=a*(1-grade+grade*np.clip(m.v[:,1]/max(h,1e-6)*1.6,0,1))
    if m.w.shape[1]<4: m.w=np.hstack([m.w,np.zeros((len(m.w),4-m.w.shape[1]))])
    order=np.argsort(-m.w,axis=1)[:,:4];W=np.take_along_axis(m.w,order,1);W/=W.sum(1,keepdims=True);W8=np.round(W*255).astype(int);W8[:,0]+=255-W8.sum(1);order=np.where(W8>0,order,0)
    key={};vo=[];idx=[]
    for i,t in enumerate(m.f):
        for k,c in enumerate(t):
            n=np.round(N[i,k]*100).astype(int);col=np.clip(np.round((m.fc[i] if m.cc is None or np.isnan(m.cc[i,k,0]) else m.cc[i,k])*a[c]*255),0,255).astype(int);e=255-int((m.em[i] if m.em.ndim==1 else m.em[i,k])*255);q=(c,*n,*col,e)
            if q not in key: key[q]=len(vo);vo.append((c,N[i,k],col,e))
            idx.append(key[q])
    idx=np.array(idx).reshape(-1,3)[:,[0,2,1]].reshape(-1)
    C=np.array([v[0] for v in vo]);pos=vf(m.v[C]);sc=np.abs(pos).max()/32000;nn=vf(np.array([v[1] for v in vo]))
    b=b'EMM2'+s8(rigname)+struct.pack('<ff',height,rootscale)+struct.pack('<B',len(rig.names));lp,lr=rig.local()
    for i,n in enumerate(rig.names):
        fl=(1 if n in UPPER else 0)|(2 if n in springs else 0);b+=s8(n)+struct.pack('<bB',rig.par[i],fl)+struct.pack('<3f',*vf(lp[i]))+struct.pack('<4f',*qf(lr[i].as_quat()))
        if fl&2: b+=struct.pack('<3f4f',*vf(springs[n][0]),*springs[n][1])
    b+=struct.pack('<If',len(C),sc)+np.round(pos/sc).astype('<i2').tobytes()+np.round(nn*127).astype('i1').tobytes()+np.array([[*v[2],v[3]] for v in vo],'u1').tobytes()+order[C].astype('u1').tobytes()+W8[C].astype('u1').tobytes()
    b+=struct.pack('<I',len(idx))+idx.astype('<u2').tobytes();open(path,'wb').write(b);assert len(C)<65500;return len(C),len(idx)//3,len(b)
def write_anims(path,rig,clips):
    """clips: имя -> dict(T,q[кадр,кость,4],p[кадр,3],loop,stride,hit)"""
    b=b'EMA2'+struct.pack('<B',len(rig.names))+b''.join(s8(n) for n in rig.names)+struct.pack('<H',len(clips))
    for n,c in clips.items():
        q=qf(c['q']).copy();q*=np.where(q[...,3:]<0,-1,1);p=vf(c['p']);b+=s8(n)+struct.pack('<fHBff',c['T'],len(q),1 if c.get('loop') else 0,c.get('stride',0),c.get('hit',0))
        b+=np.round(np.clip(p,-7.9,7.9)*4096).astype('<i2').tobytes()+np.round(q*32000).astype('<i2').tobytes()
    open(path,'wb').write(b);return len(b)
