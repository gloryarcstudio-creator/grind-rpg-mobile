"""Пламя на героях, нарядах и зверях. Кусок сетки, который светится и меняет цвет от жёлтого корня к рыжему кончику, получает метку в альфе:
247 у корня, 236 у кончика, между ними плавно. По ней EmberLit (EmberFlame в EmberCommon.cginc) рисует живой огонь: сердцевина, рыжие края, бегущие язычки.
Метка ставится при упаковке (press.py), исходники в models не меняются. Список вещей с огнём ниже: лава и раскалённый камень сюда не входят"""
import os,re
import numpy as np
ROOT,TIP=247,236
WARM,DEAD=(255,117,21),(45,195,171)          # цвета кратны трём: press.py округляет их, а шейдер узнаёт по ним огонь (EmberBurns)
BURNS=re.compile(r'(env/)?(hat_zola|star_(iskra|zola|bulat|voron)_\d|star_mara_[234]|wear_torch|gear_sword.*|imp|imp_archer|pyro|smith|stoker|zealot|cinder|hound|ashgoat|salamander|pet_fire|shrine5|shot_(zola|cinder|salamander|dragon|imp_archer|bonemage|necro))$')
def hue(C):
    c=C[:,:3]/255.;m=c.max(1);d=m-c.min(1)+1e-9;r,g,b=c.T
    h=np.where(m==r,((g-b)/d)%6,np.where(m==g,(b-r)/d+2,(r-g)/d+4))*60;return h,d/np.maximum(m,1e-9),m
def light(name,P,sc,N,C,S,I):
    """C с метками огня; остальное как было"""
    if C is None or not len(I) or not BURNS.match(name): return C
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components          # здесь, а не сверху: press.py зовут и там, где scipy нет
    T=np.asarray(I).reshape(-1,3);V=P*sc;_,w=np.unique(np.round(V*2e4).astype(np.int64),axis=0,return_inverse=True);w=w.ravel()
    e=w[T];k=w.max()+1;_,c=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),(k,k)),False);c=c[w];C=np.array(C);H,Q,B=hue(C);A=C[:,3].astype(int);n=0
    use=np.zeros(len(V),bool);use[T.ravel()]=True
    for i in np.unique(c[use]):
        v=(c==i)&use;h=np.where(H[v]>300,H[v]-360,H[v])
        if re.search('mara|bonemage|necro',name):          # мёртвое пламя: у корня белое, к кончику зелёное
            if A[v].max()<=20 and H[v].min()>155 and H[v].max()<180 and np.ptp(Q[v])>.3 and np.ptp(V[v],axis=0).max()>.085: C[v,3]=np.round(ROOT-(ROOT-TIP)*np.clip((Q[v]-Q[v].min())/np.ptp(Q[v]),0,1)**2.5);C[v,:3]=DEAD;n+=1
            continue
        if A[v].max()>45 or np.ptp(V[v],axis=0).max()<.085 or np.ptp(h)<13 or h.max()<39 or h.min()>34 or h.max()>66: continue
        rise=np.clip((h.max()-h)/np.ptp(h),0,1);C[v,3]=np.round(ROOT-(ROOT-TIP)*rise);C[v,:3]=WARM;n+=1
    light.count=n;return C
