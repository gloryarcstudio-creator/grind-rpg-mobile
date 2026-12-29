from build_rigs import *
KMAP={'Body':'hips','Hips':'hips','Abdomen':'spine','Torso':'spine','Chest':'chest','Neck':'head','Head':'head'}
for s,k in(('.L','.l'),('.R','.r')): KMAP.update({'Shoulder'+s:'chest','UpperArm'+s:'upperarm'+k,'LowerArm'+s:'lowerarm'+k,'Wrist'+s:'hand'+k,'UpperLeg'+s:'upperleg'+k,'LowerLeg'+s:'lowerleg'+k,'Foot'+s:'foot'+k})
class Kay:
    def __init__(s,f='glb/Knight.glb'):
        s.g=Gltf(f); s.J,_=binds(s.g); s.bind={s.g.name[j]:split(m) for j,m in s.J.items()}
    def clip(s,name,rig,fps=24,neck=.5):
        T,fr=s.g.sample(name,fps); g=s.g; rots=[];roots=[]; k=rig.pos[0][1]/s.bind['hips'][0][1]*.62   # ноги длиннее, чем у источника: сдвиг таза смягчаем
        for w in fr:
            D={b:split(w[g.name.index(b)])[1]*s.bind[b][1].inv() for b in set(KMAP.values())}
            W=[]
            for i,n in enumerate(rig.names):
                d=D[KMAP[n]]
                if n=='Neck': d=R.concatenate([D['chest'],D['head']]).mean()
                W.append(d*rig.rot[i])
            rots.append([(W[p].inv()*W[i] if p>=0 else W[i]).as_quat() for i,p in enumerate(rig.par)])
            h=w[g.name.index('hips')][:3,3]-s.bind['hips'][0]; roots.append(h*k)
        return dict(T=T,q=np.array(rots),p=np.array(roots))
def fk(rig,q,p):
    """мировые позиции и повороты костей в кадре"""
    lp,_=rig.local(); P=[];Q=[]
    for i,a in enumerate(rig.par):
        r=R.from_quat(q[i])
        if a<0: P.append(rig.pos[i]+p);Q.append(r)
        else: P.append(P[a]+Q[a].apply(lp[i]));Q.append(Q[a]*r)
    return np.array(P),Q
def ground(rig,c,feet=('Foot.L','Foot.R'),y=None):
    """прижимает самую низкую стопу к земле, чтобы никто не висел и не проваливался"""
    ids=[rig.i(f) for f in feet]; y=min(rig.pos[i][1] for i in ids) if y is None else y; low=[]
    for q,p in zip(c['q'],c['p']): P,_=fk(rig,q,p); low.append(P[ids,1].min()-y)
    return np.array(low)
def stride(rig,c,feet=('Foot.L','Foot.R')):
    """скорость опорной стопы: столько метров в секунду проходит цикл без проскальзывания"""
    n=len(c['q']); P=np.array([fk(rig,q,p)[0] for q,p in zip(c['q'],c['p'])]); dt=c['T']/(n-1); v=[]
    for f in feet:
        i=rig.i(f); y=P[:,i,1]; z=P[:,i,2]; d=np.gradient(z,dt); g=y<y.min()+.25*(y.max()-y.min()); v+=list(-d[g])
    return float(np.median([x for x in v if x>0] or [1]))
if __name__=='__main__':
    g,r=human(); k=Kay()
    for n in ['Run','Walk','Idle_Sword','Death','Sword_Slash']:
        c=bake(g,n,r,'Body'); c['p']-=[0,r.pos[0][1],.027]; print(n,round(c['T'],2),'stride',round(stride(r,c),2),'low',ground(r,c).round(2)[:12])
    for n in ['Running_A','Walking_A','Idle','2H_Melee_Attack_Chop','Dualwield_Melee_Attack_Chop','Sit_Floor_Idle','Death_A','Spellcast_Shoot']:
        c=k.clip(n,r); print(n,round(c['T'],2),'stride',round(stride(r,c),2),'low',ground(r,c).round(2)[:12])
