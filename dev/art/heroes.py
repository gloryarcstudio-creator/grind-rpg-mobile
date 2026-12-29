from retarget import *
from emdl import *
import sys
FING=lambda n: any(n.startswith(x) for x in('Index','Middle','Ring','Pinky','Thumb'))
class Src:
    """исходный человек, приведённый к общему скелету, кисти сжаты в кулак"""
    def __init__(s,f,rig,clip='Run'):
        g=s.g=Gltf(f'glb/{f}.glb');J,fix=binds(g);C=frame(g,J,'Body');nm=g.name;B={nm[j]:split(C@m) for j,m in J.items()}
        _,fr=g.sample(clip,24);w=fr[0];Pz={nm[j]:split(w[j]) for j in J};TM={}
        def mat(p,r): m=np.eye(4);m[:3,:3]=r.as_matrix();m[:3,3]=p;return m
        for n in B:
            sd=n[-2:]
            if FING(n):
                W='Wrist'+sd;i=rig.i(W);bw=mat(rig.pos[i],rig.rot[i]);TM[n]=(bw@np.linalg.inv(mat(*Pz[W][:2]))@mat(*Pz[n][:2])@np.linalg.inv(mat(*B[n][:2])),W)
            elif n in rig.names: i=rig.i(n);TM[n]=(mat(rig.pos[i],rig.rot[i])@np.linalg.inv(mat(*B[n][:2])),n)
            else: TM[n]=None
        s.parts=[]
        for x in g.nodes:
            if 'mesh' not in x or 'skin' not in x: continue
            js=g.j['skins'][x['skin']]['joints'];F=C@fix[x['skin']]
            for p in g.j['meshes'][x['mesh']]['primitives']:
                A=p['attributes'];v=g.acc(A['POSITION']).astype(float);v=(F[:3,:3]@v.T).T+F[:3,3];f=g.acc(p['indices']).reshape(-1,3).astype(int);jn=g.acc(A['JOINTS_0']).astype(int);wt=g.acc(A['WEIGHTS_0']).astype(float);wt/=np.maximum(wt.sum(1,keepdims=True),1e-9)
                Mx=np.zeros((len(js),4,4));bi=np.zeros(len(js),int)
                for k,j in enumerate(js):
                    t=TM.get(nm[j]) or (np.eye(4)@mat(rig.pos[0]-B['Body'][0],R.identity()),'Body');Mx[k]=t[0];bi[k]=rig.i(t[1])
                m=np.einsum('vk,vkab->vab',wt,Mx[jn]);v=np.einsum('vab,vb->va',m[:,:3,:3],v)+m[:,:3,3];W=np.zeros((len(v),len(rig.names)))
                for k in range(4): np.add.at(W,(np.arange(len(v)),bi[jn[:,k]]),wt[:,k])
                s.parts.append((x['name'].split('_')[-1],g.j['materials'][p['material']]['name'],v,f,W))
    def get(s,which,pal,dec={},crease=42,skip=()):
        """собирает части с палитрой; dec — доля граней для тяжёлых кусков"""
        o=[];face=pal.get('Face') if set(which)=={'Head'} else None
        if face is not None:       # лицо у источника грубое: берём от него только волосы, а голову лепим сами
            from mien import visage
            face=dict(face);skip=set(skip)|{'Skin','Eyebrows','Eye','Brown'};o.append(visage(s.H,pal['Skin'],pal.get('Eyebrows',pal.get('Brown',0x2A2024)),face.pop('iris',0x4A3426),**face))
        for part,mat,v,f,W in s.parts:
            if part not in which or (part,mat) in skip or mat in skip: continue
            col=pal.get((part,mat),pal.get(mat));
            if col is None: print('нет цвета',part,mat);col=0xff00ff
            t=np.round(v*20000).astype(int);_,a,b=np.unique(t,axis=0,return_index=True,return_inverse=True);v2=v[a];W2=W[a];f2=b.reshape(-1)[f];f2=f2[(f2[:,0]!=f2[:,1])&(f2[:,1]!=f2[:,2])&(f2[:,0]!=f2[:,2])]
            r=dec.get((part,mat),dec.get(mat,dec.get(part,1)))
            if r<1:
                v3,f3=fast_simplification.simplify(v2.astype(np.float32),f2.astype(np.int32),target_reduction=1-r,agg=2);from scipy.spatial import cKDTree
                d,i=cKDTree(v2).query(v3,k=3);k=1/(d+1e-4);k/=k.sum(1,keepdims=True);W2=(W2[i]*k[...,None]).sum(1);v2=v3.astype(float);f2=f3.astype(int)
            o.append(M(v2,f2,np.tile(hexc(col),(len(f2),1)),W2,None,crease))
        return M.join(o)
if __name__=='__main__':
    g,rig=human()
    for f in ['adventurer','hooded_adventurer','monarch']:
        s=Src(f,rig);print(f,[(a,b,len(t)) for a,b,_,t,_ in s.parts])
        pal={m:int(sum(int(255*min(1,(c**(1/2.2))))<<(16-8*i) for i,c in enumerate(x['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1])[:3]))) for m,x in ((x['name'],x) for x in s.g.j['materials'])}
        m=s.get({p[0] for p in s.parts},pal,{('Body','Skin'):.35,'Hair':.35,'Hair_White':.4,'White':.6});print(write_model(f'out/{f}.bytes',rig,m,'human',1.8))
