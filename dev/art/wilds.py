"""Дикое вблизи: берлога, ободранные сосны, терновник. Камера у боссов стоит у самой земли,
поэтому у стволов настоящая кора бороздами, у корней толщина, у берлоги вход, корневая стена и трава.
wilds.py [имена] собирает только нужное. Сухие и горелые деревья живут в snags.py."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from wood import *
from road import turn,slat,tuple_mix
from courts import bonerod,skull,ribs as ribcage,fan,put,PALE,BARK2
import graves as G_
GRASS=(0x66883A,0x7A9A42,0x587A36,0x8AA64C)
def earth(parts,cell,tris,seed,noise=.05,nf=9): return sculpt(RG,parts,cell,tris,noise=noise,nf=nf,seed=seed,jit=.10,crease=20)
def ground(rng,n,r0,r1,sx=1.,sz=1.,cut=None):
    o=[]
    for _ in range(n*6):
        a=rng.uniform(0,6.283);r=rng.uniform(r0,r1);p=V(np.cos(a)*r*sx,0,np.sin(a)*r*sz)
        if len(o)<n and (cut is None or not cut(p)): o.append((p,V(p[0],1.2,p[2])/np.linalg.norm(V(p[0],1.2,p[2]))))
    return o
def den():
    """берлога: рухнувшая ель вывернула корнями землю, под ней лаз. Вход смотрит на +z, сзади заросший травой холм"""
    s=S();rng=np.random.default_rng(5601);ms=[]
    hill=earth([ell((.05,.20,-.50),(1.50,.88,1.12),0x5E4432,B,k=.10),ell((-1.02,.16,.02),(.62,.66,.70),0x6A4E38,B,k=.10),ell((1.05,.14,.0),(.66,.62,.66),0x5A4030,B,k=.10),ell((.55,.70,-.45),(.70,.42,.60),0x644936,B,k=.10),ell((0,.22,.62),(.58,.62,.95),0,B,k=.05,sub=True)],.07,1150,3);ms.append(hill)
    # лаз: чёрная глубина и утоптанная земля
    q=np.linspace(0,np.pi,11);hole=M(np.array([V(0,.30,-.30)]+[V(np.cos(t)*.62,-.02+np.sin(t)*.88,.02) for t in q]),np.array([[0,i+1,i+2] for i in range(10)]),np.tile(hexc(0x0C0808),(10,1)),wrow(RG,12,B),None,20)
    pit=[hole,fan([(np.cos(t)*.62,.26+np.sin(t)*.66) for t in np.linspace(0,6.283,13)[:-1]],.025,0x1C1312),fan([(np.cos(t)*.86*(1+.12*np.sin(t*5)),.72+np.sin(t)*.62) for t in np.linspace(0,6.283,17)[:-1]],.014,0x4A3628)]
    # ствол лежит поперёк холма, дальний конец обломан
    P=[V(-1.02,1.10,-.20),V(-.45,1.10,-.30),V(.25,1.13,-.42),V(.95,1.02,-.60),V(1.62,.80,-.82)];b=Bole(rng,P,[.40,.345,.315,.285,.25],'fir',16,.22,.5,2,'broken',knots=5);ms.append(b.m)
    for u,a,L in((.42,1.5,.42),(.62,.6,.55),(.80,2.3,.30),(.55,3.6,.25)):
        p,d=b.at(u,a,.8);d=d+V(.35,.15,0);ms.append(Bole(rng,[p,p+d*L*.5,p+d*L+V(.03,.05,0)],[.085,.062,.045],'fir',7,.16,.3,1,'broken').m)
    # корневая стена: ком земли с камнями и корни, которые расходятся и ветвятся
    c=V(-1.18,1.06,-.16);ax=V(-1,.02,.14);ax/=np.linalg.norm(ax);ms.append(earth([ell(tuple(c+ax*.02),(.24,.80,.80),0x4E3828,B,E(-8,0,0),k=.05),ell(tuple(c+V(-.02,-.52,.12)),(.30,.42,.52),0x5A4230,B,k=.12),ell(tuple(c+V(-.10,.18,-.10)),(.24,.46,.44),0x604632,B,k=.10)],.075,420,5,.06))
    for i in range(11):
        a=i*2*np.pi/11+rng.uniform(-.13,.13);u=V(0,np.sin(a),np.cos(a));L=rng.uniform(.62,.92)*(1.12 if np.sin(a)>.2 else .85);k=rng.uniform(-.35,.35);w=V(0,np.cos(a),-np.sin(a))*k
        if np.sin(a)<-.75: continue
        Q=[c-ax*.02+u*.10,c+ax*.20+u*L*.45,c+ax*.26+u*L*.85+w*.25,c+ax*(.12+.2*rng.random())+u*L*1.15+w*.6];Q[3][1]-=.10*rng.random();ms.append(Bole(rng,Q,[.17,.125,.085,.022],('oak','fir')[i%2],8,.18,.4,2).m)
        for sg in((-1,1) if i%2 else (1,)): z=Q[2];h=u*.8+V(0,np.cos(a),-np.sin(a))*sg*.8+ax*.2;ms.append(Bole(rng,[z-h*.03,z+h*L*.22,z+h*L*.42+V(0,-.05,0)],[.055,.036,.010],'oak',5,.14,.3,1).m)
    for k in range(5): a=rng.uniform(0,6.28);r=rng.uniform(.2,.55);z=rng.uniform(.08,.15);ms.append(rock(RG,c+ax*.24+V(0,np.sin(a)*r,np.cos(a)*r),(z,z*.8,z),(0x88908F,0x737D84)[k%2],B,5640+k,turn(k*50),j=.14,sub=0,bev=.8))
    # вход: два стоячих камня, корневая притолока и корни занавесью
    for x,h,y,cc in((-.74,.50,14,0x847C88),(.76,.44,-20,0x948C92)): ms.append(boulder(V(x,h*.55,.34),V(.27,h,.25),cc,int(5650+x*10),turn(y,0,x*-8))[0])
    ms.append(Bole(rng,[V(-1.10,.62,.30),V(-.55,.98,.42),V(.05,1.05,.44),V(.62,.94,.40),V(1.12,.48,.36),V(1.30,.0,.50)],[.10,.135,.14,.12,.09,.05],'oak',9,.20,.7,2,knots=3).m)
    for x,L,z in((-.38,.40,.50),(-.16,.30,.53),(.10,.46,.52),(.34,.28,.50),(.22,.20,.55)): ms.append(Bole(rng,[V(x,1.0,z-.04),V(x+.04,1.0-L*.5,z+.05),V(x-.03,1.0-L,z+.02)],[.034,.024,.006],'oak',5,.10,.2,1).m)
    for sg in(-1,1): ms.append(Bole(rng,[V(sg*.60,.92,.36),V(sg*.86,.60,.62),V(sg*.92,.22,.80),V(sg*1.22,-.05,1.02)],[.095,.085,.065,.015],'fir',8,.18,.4,2).m)
    # камни у подножия, следы жизни хозяина
    for k,(x,z,r) in enumerate(((-1.30,.72,.24),(1.42,.62,.27),(1.52,-.62,.30),(-.62,-1.42,.26),(.72,-1.52,.34),(.20,-1.62,.20),(-1.48,-.80,.25))): ms.append(boulder(V(x,r*.35,z),V(r,r*.78,r*.9),(0x7D7670,0x857C80,0x746C6A)[k%3],5660+k,turn(k*40),cuts=12)[0])
    bones=skull((.52,.02,1.22),1.35,-24,horns=1.2)+bonerod((-.55,.05,1.30),(-.14,.05,1.10),.038)+bonerod((-.72,.05,1.05),(-.44,.06,1.42),.034)+ribcage((-.98,.0,1.12),.62,64,5)
    s.mesh(ms,.75,moss=(0x64853A,.46,2.1),dist=.7);s.mesh(pit,.0);s.mesh(bones,.5,dist=.3)
    up=[(p,n) for p,n,_ in upper(hill,rng,170,.42)];tufts_(s,rng,[x for x in up if not(abs(x[0][0])<.7 and x[0][2]>.0)][:104],.24,GRASS,4,.030);tufts_(s,rng,ground(rng,30,1.35,1.75,1.,.95,lambda p:p[2]>.5 and abs(p[0])<1.1),.28,GRASS,5,.030)
    moss(s,rng,[x for x in upper(b.m,rng,420,.55)],4,.30,MOSS_,'green',.11)
    ms=[];[ms.extend(mush(V(*p),k,c_)) for p,k,c_ in(((.52,1.33,-.10),1.1,0xE8DCC0),((.66,1.26,-.16),.8,0xE8DCC0),((.42,1.30,-.02),.7,0xE8DCC0),((1.02,.62,.42),1.0,0xD8502E),((1.16,.55,.34),.7,0xD8502E))];s.mesh(ms,.3)
    return s.save('den0')
def gash(b,u,a,L,w,cols=(0xE8BE86,0xD2A268)):
    """след когтей: четыре длинные раны рядом, в глубине светлая древесина, края потемнели"""
    o=[]
    for k in range(4):
        a0=a+(k-1.5)*.26;l=L*(1,1.2,1.12,.85)[k];N=6;up=[];dn=[]
        for q,(cw,co,col) in enumerate(((1.75,1.035,0x2A1C14),(1.,1.055,cols[k%2]))):
            v=[]
            for j in range(N): t=j/(N-1);uu=u+l*(.5-t);aa=a0+.30*t;ww=w*cw*np.sin(np.pi*np.clip(t*.92+.04,0,1))**.7;A,d=b.at(uu,aa-ww,co);C,_=b.at(uu,aa+ww,co);v+=[A,C]
            f=np.array([t for j in range(N-1) for t in([2*j,2*j+1,2*j+3],[2*j,2*j+3,2*j+2])]);v=np.array(v);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);c=b.X.mean(0);bad=(nn*(v[f].mean(1)-V(c[0],0,c[2])*1.-V(0,1,0)*v[f].mean(1)[:,1:2])).sum(1)<0;f[bad]=f[bad][:,::-1];o.append(M(v,f,np.tile(hexc(col),(len(f),1)),wrow(RG,len(v),B),None,40))
    return o
def plate(rng,b,u,a,L,w,curl):
    """пласт коры отстал от ствола и загнулся вниз"""
    n=5;v=[];c=[]
    for j in range(n):
        t=j/(n-1);p,d=b.at(u-L*t*(1-.35*t),a,1.03+curl*t*t);e=V(-d[2],0,d[0]);ww=w*(1-.35*t)*(1+.1*(-1)**j);v+=[p-e*ww,p+e*ww,p-e*ww*.9-d*.035,p+e*ww*.9-d*.035]
    f=[];col=[]
    for j in range(n-1):
        i=4*j;f+=[[i,i+1,i+5],[i,i+5,i+4],[i+2,i+7,i+3],[i+2,i+6,i+7],[i,i+4,i+6],[i,i+6,i+2],[i+1,i+3,i+7],[i+1,i+7,i+5]];col+=[0x6E4C36]*2+[0xD2A268]*2+[0x3A281E]*4
    i=4*(n-1);f+=[[i,i+1,i+3],[i,i+3,i+2]];col+=[0x3A281E]*2;return solid(RG,np.array(v),f,col,B,crease=18)
def scratched(i=0):
    """сосна, сломанная медведем: кора бороздами, раны от когтей до светлого дерева, щепа"""
    s=S();rng=np.random.default_rng(5620+i);h=(2.30,1.50)[i];lean_=(.10,-.07)[i];ms=[]
    b=Bole(rng,[V(0,-.06,0),V(0,.16,0),V(.01,h*.30,0),V(lean_*.4,h*.62,.02),V(lean_,h,.03)],[.45,.335,.285,.265,.25],'fir',16,.20,.35,2,'broken',knots=3);ms.append(b.m)
    ms+=gash(b,.72,1.35,.34,.085)+gash(b,.44,2.05,.26,.080)+gash(b,.66,5.2,.30,.085)
    ms.append(plate(rng,b,.90,2.75,.34,.12,.75));ms.append(plate(rng,b,.62,.35,.28,.11,.9))
    ms+=roots(rng,6,.30,.52,'fir',.26,7,a0=.35)
    for k in range(9): t=k*.71;q=rng.uniform(.42,.85);r=turn(np.degrees(t)*2.3,rng.uniform(-14,14));ms.append(slat((np.cos(t)*q,.03,np.sin(t)*q),(.030,.012,rng.uniform(.07,.17)),(PALE,0x6E4C36,0xE0B47C)[k%3],r))
    if i==0:
        t=Bole(rng,[V(.60,.17,.62),V(.95,.18,.12),V(1.34,.16,-.44),V(1.66,.13,-1.02)],[.235,.215,.185,.15],'fir',14,.20,.4,2,'broken','cut',knots=2);ms.append(t.m)
        for u,a,L in((.45,2.4,.40),(.70,1.2,.50),(.62,3.4,.26)): p,d=t.at(u,a,.8);d=d+V(.1,.1,-.25);ms.append(Bole(rng,[p,p+d*L*.55,p+d*L+V(.02,.06,0)],[.055,.038,.024],'fir',6,.14,.3,1,'broken').m)
        body=[b.m,t.m]
    else: body=[b.m]
    s.mesh(ms,.65,moss=(0x5F7F36,.90,3.),dist=.5);tufts_(s,rng,ground(rng,9,.42,.75),.22,GRASS,5,.026)
    if i==0: moss(s,rng,upper(t.m,rng,200,.6),2,.24,MOSS_,'green',.10)
    ms=mush(V(.36,.10,.20),.9)+mush(V(.42,.05,.08),.6);s.mesh(ms,.3);return s.save(f'claw{i}')
BUILD={**{'den0':(den,)},**{f'claw{i}':(scratched,i) for i in(0,1)}}
def make(n): f,*a=BUILD[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in BUILD if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
