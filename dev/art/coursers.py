"""Наездник на гиене: гоблин в очках и длинном шарфе верхом на пятнистой гиене. В отличие от наездников из станов
он не сидит в лагере, а скачет по пескам своим кругом. Гиена сделана из волка: загривок поднят, круп опущен, уши круглые,
хвост короткий. coursers.py собирает модель и клипы, дальше нужны moves.py, paces.py, lean.py и press.py courser courser.anim."""
from bandits import *
from quads import WOLFMAW,clips,WOLF,gape,gaze
from ruff import sleek,fleece,LEGS
from coats import dabs
from lupine import body,snout
import plush,trimesh,os
import ruffians as RF,greenskins as GS
from fur import pelt,crest,WARM,hue,bones
K=.46;COAT,CREAM,SPOT,SOOT,MANE=0xD9A24A,0xF2D9A0,0x5A3620,0x3A2822,0x4A2C1E
def sm01(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def shape(p,head=0.,tail=None):
    """волк становится гиеной: спина покатая, шея толще, голова больше. Одинаково гнёт шкуру и суставы"""
    p=np.array(p,float);x,y,z=p[...,0],p[...,1],p[...,2]
    f=.86+.27*sm01(z,-.45,.62);q=np.stack([x*(1+.16*sm01(z,.42,.70)*(1-sm01(z,.80,1.))),y*f,z],-1)
    c=V(0,.98*1.13,.93);h=np.asarray(head)[...,None];return q+(q-c)*.13*h
def warp(m,h=1.):
    m.v=shape(m.v,h);return m
def hyena():
    """туловище лепится как волчье и гнётся в гиену, голова и ноги отлиты в fauna.py, шерсть прядями с пятнами, грива торчком"""
    import fauna
    g,s,p=srcw();r,m,ez,G=body(s,K,COAT,CREAM,SPOT,ears=False,tris=1200,cast=True);nm=r.names;hd=[i for i,n in enumerate(nm) if n in('Head','Ear1.L','Ear1.R','Maw','LidsL','LidsR')];v=m.v
    t1=r.pos[nm.index('Tail1')].copy();tl=[i for i,n in enumerate(nm) if n.startswith('Tail')];tw=m.w[:,tl].sum(1)
    cut=lambda q,w:q+(t1+(q-t1)*V(1,1,.52)-q)*np.asarray(w)[...,None]
    m.v=shape(cut(v,tw),m.w[:,hd].sum(1));m.nn=None;m.nn=plush.soft(m);ez=shape(V(0,.967*K/.43,ez),1.)[2]
    lids=[nm.index(n) for n in('LidsL','LidsR')]
    for i,n in enumerate(nm):
        if i in lids: continue
        r.pos[i]=shape(cut(r.pos[i],float(n.startswith('Tail') and n!='Tail1')),float(i in hd and n!='Head'))
    L_,_=fauna.canine(r,lambda n:r.pos[r.i(n)],K/.43,COAT,0x6A4A32,SPOT,muzzle=0x4A3226,claws=0x1E1818,face=False)
    pc,ea=fauna.hyaenid(r,K/.43,COAT,CREAM,SPOT,SOOT);R_=[warp(q) for q in fauna.pour(pc+[ea])];head=R_[0];E2=R_[-1];er=fauna.mirror(r,E2,'Ear1.R')
    top=lambda z:max(m.v[(np.abs(m.v[:,2]-z)<.09)&(np.abs(m.v[:,0])<.09)][:,1])
    # пятна разной величины по бокам, крупу и бёдрам
    rng=np.random.default_rng(4);P=[];tries=rng.uniform([-1,.42,-.62],[1,1.12,.72],(900,3))
    for a in tries:
        a=np.array([np.sign(a[0]),a[1],a[2]])
        if all(np.linalg.norm((a-q[0])*V(9,1,1))>.105+q[1] for q in P): P.append((a,rng.uniform(.076,.104)))
    def paint(q,b_,u,c_):
        if b_.startswith('Tail'): return mix_(c_,SPOT,.25+.75*sm01(-q[2],.50,.70))
        if 'Upper' in b_ and q[1]<.42: return mix_(c_,SOOT,sm01(-q[1],-.44,-.30))
        if u[1]<-.35: return mix_(c_,CREAM,.6)
        for a,w in P:
            if a[0]*q[0]>0 and (q[1]+.02-a[1])**2+((q[2]-a[2])*.9)**2<w*w: return hexc(0x44261A)
        return c_
    mix_=lambda c,h,t:np.asarray(c)*(1-t)+hexc(h)*t
    dry=lambda q,b_,u:not(b_ in('Head',) and q[2]>shape(V(0,.9,.90)*K/.43,1.)[2]) and not(-.15<q[2]<.33 and q[1]>.70 and b_[:4]!='Neck')
    f=pelt(r,m,.195,.27,.16,.46,WARM,piece=fauna.lock3,skip=('FF','Ear'),short={'BackLeg':.74,'BackUpper':.62,'FrontUpper':.76,'Back':.82,'Torso':.84},long={'Neck':1.12,'Torso3':1.10,'Tail':1.15},ok=dry,paint=paint,under=.66,n=12000,k=(.44,.98,1.24),stray=.10)
    # грива торчком от макушки до холки одной отливкой, вес по ближайшим костям
    A=[];g2=np.random.default_rng(9);Zs=np.linspace(shape(V(0,1.05,.93),1.)[2],.37,13)
    for n,z in enumerate(Zs):
        u=n/12;yy=top(z)-.045;l=.200*(.62+.55*np.sin(np.pi*min(1,u*1.05+.08)));
        for x in((-.030,.0,.030) if n%2 else (-.016,.016)): k=g2.uniform(.85,1.2);d=V(x*5+g2.uniform(-.12,.12),.92,-.62-.25*u);d/=np.linalg.norm(d);b=V(x,yy-abs(x)*.5,z);A.append(([tuple(b-d*.02),tuple(b+d*l*k*.32+V(0,.004,0)),tuple(b+d*l*k*.70+V(0,0,-.010)),tuple(b+d*l*k+V(0,-.012,-.034))],[.0200,.0235,.0155,.0012]))
    f3=lambda p_:[(fauna.low(*[fauna.horn(p_,P_,Q_,6) for P_,Q_ in A]),'fu')]
    ys=np.array([p_[0][1] for p_,_ in A]);col=lambda p_:fauna.mix(fauna.rc(MANE)*.75,fauna.rc(0x8A5630),np.clip(fauna.sm(.05,.19,p_[1]-np.interp(p_[2],Zs[::-1],[top(z)-.045 for z in Zs[::-1]]))+.7*(fauna.streak(p_,60,20)-.5),0,1)[:,None])
    mane,tb=fauna.pour([fauna.piece(r,'Neck2',f3,dict(fu=fauna.hairy(col,.75,.0045,66,22)),(-.13,min(ys)-.05,.24),(.13,max(ys)+.27,Zs[0]+.05),1500,.0085,1.,relief=('fu',),colour=.06),
        fauna.piece(r,'Tail6',lambda p_,c=r.pos[nm.index('Tail6')]:[(fauna.low(*[fauna.horn(p_,[tuple(c+V(x*.3,.01,.10)),tuple(c+V(x*.7,-.02+y,-.03)),tuple(c+V(x,-.06+y*1.6,-.17)),tuple(c+V(x*.9,-.12+y*2,-.29))],[.024,.036,.026,.0014],7) for x,y in((-.045,.01),(.045,.0),(.0,.035),(.0,-.025),(-.03,-.02),(.03,.03))]),'fu')],dict(fu=fauna.hairy(lambda p_:fauna.rc(SOOT)*(.9+.7*fauna.streak(p_,60,60))[:,None],.7,.004,66,66)),r.pos[nm.index('Tail6')]-V(.12,.22,.36),r.pos[nm.index('Tail6')]+V(.12,.14,.16),420,.0085,1.,relief=('fu',))])
    ks=['Head','Neck3','Neck2','Neck1','Torso3','Torso2'];kz=np.array([.98,.84,.76,.68,.54,.38]);mane.w=np.zeros((len(mane.v),len(nm)));zz=np.clip(mane.v[:,2]+.05,kz[-1],kz[0]);o=np.argsort(kz);q=np.interp(zz,kz[o],np.arange(6)[o]);lo_=np.floor(q).astype(int);fr=q-lo_
    for i in range(len(zz)): mane.w[i,nm.index(ks[lo_[i]])]+=1-fr[i];mane.w[i,nm.index(ks[min(5,lo_[i]+1)])]+=fr[i]
    face=gaze(r,head,shape(V(.088,.970,.996)*K/.43,1.),.0360*K/.43,0xFFC83A,out=36,up=7,sink=-.10,glow=.6,lid=SPOT,frown=22,open_=28)
    if os.environ.get('LOG'): print('тело',len(m.f),'шерсть',len(f.f))
    return r,s,g,m,[m,f,mane,tb,face]+L_+R_+[er],top,head
def shell(m,r,z,ang,lift,cy=.72,lean=0.):
    """точки поперёк туловища на шкуре, приподнятые на lift: по ним ложатся чепрак, подпруга и ошейник. lean наклоняет круг вперёд"""
    legs_=np.array(['Leg' in n or n[:2]=='FF' or n=='Head' or n[:3]=='Ear' for n in r.names]);f=m.f[~legs_[m.w[m.f].sum(1).argmax(1)]]
    T=trimesh.Trimesh(m.v,f,process=False);o=[];C=V(0,cy,z)
    for a in ang:
        d=V(np.sin(a),np.cos(a)*np.cos(lean),-np.cos(a)*np.sin(lean));h,_,_=T.ray.intersects_location([C+d*1.2],[-d]);q=np.linalg.norm(h-C,axis=1);q=q[(h-C)@d>0].max() if len(h) and ((h-C)@d>0).any() else .15;o.append(C+d*(max(.12,q)+lift))
    return np.array(o)
def thong(r,pts,rad,col,bones_):
    """ремень, каждый конец которого держится за свою кость"""
    o=rod(r,pts,[rad]*len(pts),col,bones_[0],4);D=np.linalg.norm(o.v[:,None]-np.array(pts)[None],axis=2).argmin(1);o.w[:]=0
    for i,k in enumerate(D): o.w[i,r.i(bones_[k])]=1
    return o
def racer(H):
    """седок: гоблин в шлеме с очками, шарф по ветру, кривая сабля (вещи в greenskins.py)"""
    r=hum(H,.82,.80,.94,1.06,.92,1.0,1,.06);h=r.pos[r.i('Head')]+V(0,.095,.030);r=jaw(r,h,1.12,-.080,.022);o=gobbody(H,r,'courser')+GS.racer(H,r,h);return r,M.join(flatl(o)+RF.pour())
def courser(H,Sr):
    import quads as QK_;QK_.silky(1.45)
    gob,m=racer(H);m,P=astride(gob,m,(-.22,.10,-.04),1.3);n0,s_,g_,skin,body,top,head=hyena();ax=n0.base if hasattr(n0,'base') else n0
    rr,m=saddled(gob,m,P,ax,V(0,top(.10)+.045,.06))
    ext=[n for n in n0.names if n not in ax.names];full=hinge(rr,True,Maw=('Head',n0.pos[n0.i('Maw')]))
    full.eyes=getattr(n0,'eyes',[])
    for n in('LidsL','LidsR'): full.pos[full.i(n)]=n0.pos[n0.i(n)];full.rot[full.i(n)]=n0.rot[n0.i(n)]
    b=M.join(flatl(body));w=np.zeros((len(b.v),len(full.names)))
    for i,n in enumerate(n0.names):
        if i<b.w.shape[1]: w[:,full.i(n)]+=b.w[:,i]
    b.w=w;w=np.zeros((len(m.v),len(full.names)))
    for i,n in enumerate(rr.names): w[:,full.i(n)]+=m.w[:,i]
    m.w=w
    # седло по туловищу: на каждом срезе свой овал
    Z=np.linspace(-.30,.36,12);F=[]
    for z in Z:
        q=shell(skin,n0,z,np.linspace(-1.75,1.75,15),0.);best=None
        for cy in np.linspace(q[:,1].max()-.32,q[:,1].max()-.12,21):
            A=np.c_[q[:,0]**2,(q[:,1]-cy)**2];x,*_=np.linalg.lstsq(A,np.ones(len(q)),rcond=None)
            if (x>0).all(): e=np.abs(A@x-1).sum(); best=(e,cy,*x) if best is None or e<best[0] else best
        F.append((best[2]**-.5,best[3]**-.5,best[1]))
    F=np.array(F);F=np.array([np.convolve(np.pad(F[:,k],1,'edge'),[.25,.5,.25],'valid') for k in range(3)]).T;fit=lambda z:tuple(np.interp(z,Z,F[:,k]) for k in range(3))
    GS.seatfor('hyenaseat',fit,.09,((0x2A9AA2,0x125660),(0xE8742C,0x963A14),(0xF4E4BC,0xB49A66)),5200);GS.put(GS.lay,full,'Torso','hyenaseat',(0,0,0),1.)
    # ошейник с клыками, намордник
    nk=shell(skin,n0,.70,np.linspace(0,2*np.pi,17)[:-1],.050,.98,.75);C0=nk.mean(0);out=lambda p:(p-C0)/np.linalg.norm(p-C0)
    GS.loop('fangcollar',[(nk,.026,True)],(0x9A2E26,0x4A110E),2600,.0135,[(nk[k]+out(nk[k])*.012,out(nk[k])*.72+V(0,-.35,.62),.115-.012*abs(k-8),.0190) for k in(5,6,7,8,9,10,11)],[(nk[k]+out(nk[k])*.024,.0120) for k in(1,2,3,4,12,13,14,15)]);GS.put(GS.lay,full,'Neck1','fangcollar',(0,0,0),1.)
    H_=trimesh.Trimesh(head.v,head.f,process=False)
    def ring(z0,y0,n=14,up=.010,lean=0.):
        c=shape(V(0,y0,z0)*K/.43,1.);o=[]
        for a in np.arange(n)*2*np.pi/n:
            d=V(np.sin(a),np.cos(a),-lean*np.cos(a));d/=np.linalg.norm(d);h,_,_=H_.ray.intersects_location([c+d*.6],[-d]);k=max([(p-c)@d for p in h],default=.10);o.append(c+d*(max(k,.075)+up))
        return np.array(o)
    mz=ring(1.055,.915);r2=mz[[3,11]];ck=[V(s*abs(mz[3,0]),mz[3,1],mz[3,2]) for s in(1,-1)];eb=[shape(V(s*.128,.965,.900)*K/.43,1.)+V(s*.012,0,0) for s in(1,-1)];GS.loop('muzzle',[(mz,.0125,True)]+[([c,(c+e)/2+V(np.sign(c[0])*.014,-.006,0),e],.0115,False) for c,e in zip(ck,eb)],(0x9A2E26,0x4A110E),1500,.0110,(),[(c+V(np.sign(c[0])*.006,0,0),.0185) for c in ck]);GS.put(GS.lay,full,'Head','muzzle',(0,0,0),1.)
    sd_=RF.pour();y=top(.10)
    sd_+=[thong(full,[c+V(np.sign(c[0])*.010,0,-.01),V(np.sign(c[0])*.215,c[1]+.075,c[2]-.22),V(np.sign(c[0])*.17,y+.17,.50),V(np.sign(c[0])*.05,y+.24,.34)],.011,0x8E2A24,('Head','Neck3','Neck1','Rider')) for c in ck]
    return 'courser',full,M.join([b,*sd_,m]),ridden(clips(g_,s_,ax,WOLF,K),ax)
if __name__=='__main__':
    H,Sr=load();n,r,m,C=courser(H,Sr);import fur;fur.record(n,m,f'{os.path.dirname(os.path.abspath(__file__))}/models/skin/coat');print(n,write_model(f'{OUT}/{n}.bytes',r,m,n,2.15,{},.38),write_anims(f'{OUT}/{n}.anim.bytes',r.base,C))
