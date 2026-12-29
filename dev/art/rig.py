"""Скелеты игры: берём позу привязки и клипы из исходных моделей, убираем лишние кости."""
from gltf import *
import pickle, os
YUP=R.from_euler('x',-90,degrees=True)
HUMAN=['Body','Hips','Abdomen','Torso','Chest','Neck','Head']+[b+s for s in('.L','.R') for b in('Shoulder','UpperArm','LowerArm','Wrist')]+[b+s for s in('.L','.R') for b in('UpperLeg','LowerLeg','Foot')]
HPAR={'Body':None,'Hips':'Body','Abdomen':'Hips','Torso':'Abdomen','Chest':'Torso','Neck':'Chest','Head':'Neck'}
for s in('.L','.R'): HPAR.update({'Shoulder'+s:'Chest','UpperArm'+s:'Shoulder'+s,'LowerArm'+s:'UpperArm'+s,'Wrist'+s:'LowerArm'+s,'UpperLeg'+s:'Body','LowerLeg'+s:'UpperLeg'+s,'Foot'+s:'LowerLeg'+s})
BEAST=['Body','Back','Torso','Torso2','Torso3','Neck1','Neck2','Neck3','Head']+[b+s for s in('.L','.R') for b in('Ear1','FrontShoulder','FrontUpperLeg','FrontLowerLeg','FF','BackShoulder','BackLeg','BackUpperLeg','BackLowerLeg','FFB')]
BPAR={'Body':None,'Back':'Body','Torso':'Back','Torso2':'Torso','Torso3':'Torso2','Neck1':'Torso3','Neck2':'Neck1','Neck3':'Neck2','Head':'Neck3'}
for s in('.L','.R'): BPAR.update({'Ear1'+s:'Head','FrontShoulder'+s:'Torso2','FrontUpperLeg'+s:'FrontShoulder'+s,'FrontLowerLeg'+s:'FrontUpperLeg'+s,'FF'+s:'FrontLowerLeg'+s,'BackShoulder'+s:'Back','BackLeg'+s:'BackShoulder'+s,'BackUpperLeg'+s:'BackLeg'+s,'BackLowerLeg'+s:'BackUpperLeg'+s,'FFB'+s:'BackLowerLeg'+s})
TAILS=['Tail1','Tail4','Tail6'];BEAST+=TAILS;BPAR.update({'Tail1':'Back','Tail4':'Tail1','Tail6':'Tail4'})
def binds(g,ref=0):
    """мировые матрицы привязки всех костей и поправка для каждой сетки"""
    out=[]
    for sk in g.j['skins']:
        ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); out.append((sk['joints'],ib))
    J={j:np.linalg.inv(out[ref][1][k]) for k,j in enumerate(out[ref][0])}
    fix=[J[js[0]]@ib[0] for js,ib in out]
    return J,fix
def frame(g,J,body):
    """перевод из пространства привязки в метры, Y вверх"""
    w=g.world(); b=g.name.index(body); k=split(w[b])[2]/split(J[b])[2]; C=np.eye(4); C[:3,:3]=YUP.as_matrix()*k; return C
class Rig:
    def __init__(s,names,par,pos,rot): s.names=names; s.par=[names.index(par[n]) if par[n] else -1 for n in names]; s.pos=np.array([pos[n] for n in names]); s.rot=[rot[n] for n in names]; s.clips={}
    def i(s,n): return s.names.index(n)
    def local(s):
        lp=[];lr=[]
        for i,p in enumerate(s.par):
            if p<0: lp.append(s.pos[i]); lr.append(s.rot[i])
            else: q=s.rot[p].inv(); lp.append(q.apply(s.pos[i]-s.pos[p])); lr.append(q*s.rot[i])
        return np.array(lp),lr
def bake(g,clip,rig,root,ground=0,fps=24,scale=1,src=None):
    """клип -> локальные повороты и сдвиг корня относительно привязки"""
    T,fr=g.sample(clip,fps); src=src or {n:g.name.index(n) for n in rig.names}; rots=[];roots=[]
    for w in fr:
        W=[split(w[src[n]])[1] for n in rig.names]
        rots.append([ (W[p].inv()*W[i] if p>=0 else W[i]).as_quat() for i,p in enumerate(rig.par)]); roots.append(w[src[root]][:3,3]*scale)
    return dict(T=T,q=np.array(rots),p=np.array(roots))
