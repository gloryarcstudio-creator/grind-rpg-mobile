"""Чтение glTF: сетки, скелеты и клипы в мировых координатах без масштаба в костях."""
import json, struct, numpy as np
from scipy.spatial.transform import Rotation as R
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def trs(t,q,s): m=np.eye(4); m[:3,:3]=R.from_quat(q).as_matrix()*np.asarray(s); m[:3,3]=t; return m
class Gltf:
    def __init__(s,path):
        b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.bin=b[28+n:]
        s.nodes=s.j['nodes']; s.parent=[-1]*len(s.nodes)
        for i,x in enumerate(s.nodes):
            for c in x.get('children',[]): s.parent[c]=i
        s.skin=s.j['skins'][0] if s.j.get('skins') else None
        s.name=[x.get('name','') for x in s.nodes]
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; n=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); it=np.dtype(t).itemsize*n
        if st and st!=it: d=np.lib.stride_tricks.as_strided(np.frombuffer(s.bin,np.uint8,offset=o,count=st*(a['count']-1)+it),(a['count'],it),(st,1)).copy().view(t).reshape(-1,n)
        else: d=np.frombuffer(s.bin,t,offset=o,count=a['count']*n).reshape(-1,n)
        if a.get('normalized'): d=np.maximum(d.astype(np.float32)/np.iinfo(t).max,-1)
        return d
    def local(s,i,over=None):
        x=s.nodes[i]
        if 'matrix' in x and not over: return np.array(x['matrix']).reshape(4,4).T
        o=over or {}; return trs(o.get('translation',x.get('translation',[0,0,0])),o.get('rotation',x.get('rotation',[0,0,0,1])),o.get('scale',x.get('scale',[1,1,1])))
    def world(s,over={}):
        w={}
        def f(i):
            if i not in w: m=s.local(i,over.get(i)); w[i]=m if s.parent[i]<0 else f(s.parent[i])@m
            return w[i]
        for i in range(len(s.nodes)): f(i)
        return w
    def anim(s,name):
        c=[a for a in s.j['animations'] if a['name']==name] or [a for a in s.j['animations'] if a['name'].split('|')[-1]==name]
        return c[0]
    def sample(s,name,fps=24):
        """-> длительность и список мировых матриц по кадрам"""
        a=s.anim(name); ch=[]; T=0
        for c in a['channels']:
            sm=a['samplers'][c['sampler']]; t=s.acc(sm['input'])[:,0]; v=s.acc(sm['output']).astype(np.float64); T=max(T,t[-1])
            if sm.get('interpolation')=='CUBICSPLINE': v=v[1::3]
            ch.append((c['target']['node'],c['target']['path'],t,v,sm.get('interpolation','LINEAR')))
        n=max(2,int(round(T*fps))+1); out=[]
        for k in range(n):
            x=T*k/(n-1); over={}
            for node,path,t,v,ip in ch:
                if path=='weights': continue
                i=int(np.clip(np.searchsorted(t,x,side='right')-1,0,len(t)-1)); j=min(i+1,len(t)-1); f=0 if j==i or ip=='STEP' else min(1,max(0,(x-t[i])/(t[j]-t[i])))
                p,q=v[i],v[j]
                if path=='rotation' and np.dot(p,q)<0: q=-q
                y=p*(1-f)+q*f
                if path=='rotation': y=y/np.linalg.norm(y)
                over.setdefault(node,{})[path]=y
            out.append(s.world(over))
        return T,out
    def meshes(s,rest=None):
        """-> части: имя, материал, вершины в позе покоя, нормали, треугольники, кости (индексы узлов) и веса"""
        w=rest or s.world(); res=[]
        for i,x in enumerate(s.nodes):
            if 'mesh' not in x: continue
            for p in s.j['meshes'][x['mesh']]['primitives']:
                A=p['attributes']; v=s.acc(A['POSITION']).astype(np.float64); n=s.acc(A['NORMAL']).astype(np.float64); f=s.acc(p['indices']).reshape(-1,3).astype(int)
                uv=s.acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None
                if 'skin' in x and 'JOINTS_0' in A:
                    sk=s.j['skins'][x['skin']]; ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(np.float64)
                    M=np.array([w[j]@ib[k] for k,j in enumerate(sk['joints'])]); J=s.acc(A['JOINTS_0']).astype(int); W=s.acc(A['WEIGHTS_0']).astype(np.float64); W=W/np.maximum(W.sum(1,keepdims=True),1e-9)
                    m=np.einsum('vk,vkab->vab',W,M[J]); J=np.array(sk['joints'])[J]
                else:
                    m=np.repeat(w[i][None],len(v),0); k=i
                    J=np.full((len(v),4),i); W=np.tile([1.,0,0,0],(len(v),1))
                V=np.einsum('vab,vb->va',m[:,:3,:3],v)+m[:,:3,3]; N=np.einsum('vab,vb->va',m[:,:3,:3],n); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
                mat=s.j['materials'][p['material']]
                res.append(dict(name=s.j['meshes'][x['mesh']].get('name') or x.get('name',''),node=x.get('name',''),mat=mat['name'],col=mat.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1])[:3],v=V,n=N,f=f,j=J,w=W,uv=uv))
        return res
def split(m):
    """мировая матрица -> позиция, кватернион, масштаб"""
    s=np.cbrt(max(1e-12,abs(np.linalg.det(m[:3,:3])))); r=m[:3,:3]/s
    u,_,vt=np.linalg.svd(r); r=u@vt
    if np.linalg.det(r)<0: r=-r
    return m[:3,3].copy(),R.from_matrix(r),s
