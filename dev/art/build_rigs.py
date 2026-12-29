from rig import *
def human():
    g=Gltf('glb/adventurer.glb'); J,fix=binds(g); C=frame(g,J,'Body'); pos={};rot={}
    for n in HUMAN: p,r,_=split(C@J[g.name.index(n)]); pos[n]=p;rot[n]=r
    fl=min((C@np.c_[ (fix[k][:3,:3]@g.acc(p['attributes']['POSITION']).T).T+fix[k][:3,3],np.ones(g.j['accessors'][p['attributes']['POSITION']]['count'])].T)[1].min() for x in g.nodes if 'mesh' in x and 'skin' in x for k in [x['skin']] for p in g.j['meshes'][x['mesh']]['primitives'])
    for n in pos: pos[n]=pos[n]+[0,-fl,.1]
    r=Rig(HUMAN,HPAR,pos,rot); r.floor=fl; return g,r
if __name__=='__main__':
    np.set_printoptions(precision=3,suppress=True)
    g,r=human(); print({n:p.round(2).tolist() for n,p in zip(r.names,r.pos)}); print('floor',r.floor)
    w=g.world(); print('rest body world',w[g.name.index('Body')][:3,3])
    c=bake(g,'Run',r,'Body'); print(c['T'],c['q'].shape,c['p'][:4])
    c=bake(g,'Idle',r,'Body'); print(c['p'][:3])
