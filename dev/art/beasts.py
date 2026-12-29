"""Четвероногие: скелеты волка и оленя, их клипы и готовые модели."""
from retarget import *
from emdl import *
def beast(f):
    g=Gltf(f'glb/{f}.glb');J,fix=binds(g);C=frame(g,J,'Body');names=[n for n in BEAST if n in g.name];pos={};rot={};nm={g.name.index(n):n for n in g.name if n}
    jn={g.name[j]:m for j,m in J.items()};par={}
    for n in names:
        p,r,_=split(C@jn[n]);pos[n]=p;rot[n]=r;q=BPAR[n]
        while q and q not in names:q=BPAR[q]
        par[n]=q
    parts=[]
    for x in g.nodes:
        if 'mesh' not in x or 'skin' not in x: continue
        F=C@fix[x['skin']];js=g.j['skins'][x['skin']]['joints']
        for p in g.j['meshes'][x['mesh']]['primitives']:
            A=p['attributes'];v=g.acc(A['POSITION']).astype(float);v=(F[:3,:3]@v.T).T+F[:3,3];fc=g.acc(p['indices']).reshape(-1,3).astype(int);j=g.acc(A['JOINTS_0']).astype(int);w=g.acc(A['WEIGHTS_0']).astype(float);W=np.zeros((len(v),len(names)))
            up={c:i for i,n in enumerate(g.nodes) for c in n.get('children',[])}
            def near(i):
                while g.name[i] not in names:
                    if g.name[i].startswith('IK'): return ('FFB' if 'Back' in g.name[i] else 'FF')+g.name[i][-2:]   # лапа в исходнике висит на управляющей кости, у нас она идёт за стопой
                    if i not in up: return 'Body'
                    i=up[i]
                return g.name[i]
            for k in range(4): np.add.at(W,(np.arange(len(v)),[names.index(near(js[a])) for a in j[:,k]]),w[:,k])
            parts.append((g.j['materials'][p['material']]['name'],v,fc,W/np.maximum(W.sum(1,keepdims=True),1e-9)))
    wr=g.world()
    for i,x in enumerate(g.nodes):
        if 'mesh' in x and 'skin' not in x:
            h=g.name.index('Head');F=C@jn['Head']@np.linalg.inv(wr[h])@wr[i]
            for p in g.j['meshes'][x['mesh']]['primitives']:
                v=g.acc(p['attributes']['POSITION']).astype(float);v=(F[:3,:3]@v.T).T+F[:3,3];W=np.zeros((len(v),len(names)));W[:,names.index('Head')]=1;parts.append(('horn',v,g.acc(p['indices']).reshape(-1,3).astype(int),W))
    fl=min(v[:,1].min() for _,v,_,_ in parts);zc=(max(v[:,2].max() for _,v,_,_ in parts)+min(v[:,2].min() for _,v,_,_ in parts))/2*0
    for n in names: pos[n]=pos[n]-[0,fl,0]
    parts=[(m,v-[0,fl,0],f_,W) for m,v,f_,W in parts];r=Rig(names,par,pos,rot);r.fl=fl;return g,r,parts
def wm(parts,pal,skip=()):
    o=[]
    for m,v,f,W in parts:
        if m in skip: continue
        t=np.round(v*20000).astype(int);_,a,b=np.unique(t,axis=0,return_index=True,return_inverse=True);f2=b.reshape(-1)[f];f2=f2[(f2[:,0]!=f2[:,1])&(f2[:,1]!=f2[:,2])&(f2[:,0]!=f2[:,2])]
        if m not in pal: print('нет цвета',m)
        o.append(M(v[a],f2,np.tile(hexc(pal.get(m,0xff00ff)),(len(f2),1)),W[a],None,35))
    return M.join(o)
if __name__=='__main__':
    np.set_printoptions(precision=2,suppress=True)
    for f in ['wolf','fox','stag','deer']:
        g,r,p=beast(f);print(f,len(r.names),[(m,len(f_)) for m,_,f_,_ in p],'размер',np.vstack([v for _,v,_,_ in p]).min(0),np.vstack([v for _,v,_,_ in p]).max(0));print({n:(x.round(2).tolist(),r.names[r.par[i]] if r.par[i]>=0 else '') for i,(n,x) in enumerate(zip(r.names,r.pos)) if not n.endswith('.R')});print([x for x in g.name if x and x not in BEAST][:40])
        w=g.world();print('rest',split(w[g.name.index('Body')])[0]);print([a['name'].split('|')[-1] for a in g.j['animations']])
