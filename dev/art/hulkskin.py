"""Громилы вблизи (версия 406): живая кожа вместо бурой шкуры, серый волчий воротник и красный гребень длинными прядями.
Кожа получает метку 187 (мягкий свет и роспись кожи в kit.py): раньше её метили кожаным ремнём, оттого она была бурой и пятнистой."""
import os,numpy as np
from scipy.spatial import cKDTree
from sculpt import *
from kiln import rgb
LEATHER=68/255.
HUES=dict(brute=((0xE0A57E,0xC88262),.060),smith=((0xCE8A64,0xB06A48,0xD8966E),.055),stoker=((0x9C86B4,0x746090,0xA48EBC,0x8A74A6,0x4E4068,0x6A5688),.045),imp=((0xD25238,0xDC5A3C,0xE87850,0xF08A5C,0xA43432,0x8A3030,0xA63A32),.070),imp_archer=((0xD45A3C,0xDC5A3C,0xF08A5C,0xA43432,0x92322E),.070),butcher=((0x9CBA7C,0x7EA064,0xE0B49A,0xD8977C,0xE8B49A),.060))
def flesh(n,m):
    """пометить кожу. Сталь, светящееся и волосы не трогаем"""
    import polish
    c=polish.tint(m);e=m.em if m.em.ndim==1 else m.em.max(1);f=np.zeros(len(c),bool);cols,far=HUES[n]
    for q in cols: f|=polish.like(c,q,far)
    if n=='stoker': h_,s_,_=polish.hsv(c);f|=(h_>253)&(h_<305)&(s_>.10)
    f&=(e<(.0215 if n in('stoker','imp','imp_archer') else .0185))&(c.max(1)>.22)          # лиловую кожу кочегара polish принимал за сталь
    m.em=m.em.copy();m.em[f]=LEATHER
    if os.environ.get('LOG'): print('кожа',n,int(f.sum()),'из',len(f))
    return m
# ---------------------------------------------------------------- мех и грива
GREY=((0,0x5A5866),(.35,0x8C8A96),(.75,0xC2BEC0),(1.,0xEFEAE2));RUST=((0,0x6E1418),(.35,0xB4242A),(.75,0xE0442E),(1.,0xFF8A4A))
def tone(rows,t):
    x=[a for a,_ in rows];c=np.array([rgb(b) for _,b in rows],float);return np.array([np.interp(t,x,c[:,i]) for i in range(3)])
def locks(r,S,L,W,rows,flow,seed,bone=None,lift=.24,drop=.14,strands=2,wave=.45,size=None):
    """пряди mane.lock по готовым местам S; оси лент копятся в mane.LOG, их пишет save"""
    import mane as MN
    rng=np.random.default_rng(seed);v=[];f=[];N=[];K=[];ws=[]
    for s in S:
        p,q,w=s[0],s[1],s[2];l=L*(size(p) if size else 1)*rng.uniform(.85,1.25);b=rng.uniform(.88,1.12);d=np.asarray(flow(p,q),float)+rng.normal(size=3)*.10
        o=MN.lock(p,q,d,l,l*W*rng.uniform(.9,1.15),lift,drop,lambda t:np.clip(tone(rows,t)*b,0,1),rng,strands,wave);z=len(v);v+=o[0];f+=[[a+z for a in x] for x in o[1]];N+=o[2];K+=o[3];ws+=[w]*len(o[0])
    v=np.array(v);f=np.array(f);N=np.array(N);K=np.array(K);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1];print('   прядей',len(S),'треугольников',len(f))
    return M(v,f,K[f].mean(1),np.array(ws),np.full(len(f),MN.HAIR_),80,N[f],K[f])
def cape(r,m):
    """волчий воротник: m основа по спине и плечам, по ней длинные серые пряди вниз и наружу"""
    from fur import spots
    c=r.pos[r.i('Chest')];m.fc[:]=rgb(0x5A5866);S=spots(m,9000,lambda p,b,q:.047,lambda p,b,q:True,8)
    return M.join([m,locks(r,S,.150,.20,GREY,lambda p,q:np.array([p[0]*.9,-1.,-.25 if p[2]<c[2]-.12 else -.9]),8)])
def crest(r,h):
    """красный гребень от темени до лопаток"""
    w=wrow(r,1,'Head')[0];ar=[h+V(0,.180-.062*u*u-.02*u,.085-.225*u) for u in np.linspace(0,1,7)];o=[rod(r,ar,[.018,.024,.027,.028,.028,.026,.018],[0x5C667A,0x8C98AA],'Head',6,crease=24)];S=[]
    for i in range(15):
        u=i/14;q=h+V(0,.196-.062*u*u-.02*u,.082-.225*u)
        for s in((-1.,-.35,.35,1.) if i%2 else(-.65,0.,.65)): S.append((q+V(s*.010,0,0),np.array([s*.9,.10+.3*u,-.2-.6*u])/np.linalg.norm([s*.9,.10+.3*u,-.2-.6*u]),w,u))
    L={tuple(np.round(a[0],6)):a[3] for a in S}
    o.append(locks(r,S,.215,.21,RUST,lambda p,q:np.array([q[0]*1.9,1.55-1.9*L[tuple(np.round(p,6))],-.55-.5*L[tuple(np.round(p,6))]]),9,lift=.05,drop=.30,strands=3,size=lambda p:.98+.45*L[tuple(np.round(p,6))]));return o
def save(n):
    """оси прядей для росписи (bearwork.paint)"""
    import mane as MN
    d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts');np.savez_compressed(f'{d}/{n}.npz',Q=np.array(MN.LOG,'f4'));MN.LOG.clear()
