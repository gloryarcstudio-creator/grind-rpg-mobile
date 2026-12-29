"""Наездник на гиене: гоблин в очках и длинном шарфе верхом на пятнистой гиене. В отличие от наездников из станов
он не сидит в лагере, а скачет по пескам своим кругом. Гиена сделана из волка: загривок поднят, круп опущен, уши круглые,
хвост короткий. coursers.py собирает модель и клипы, дальше нужны moves.py, paces.py, lean.py и press.py courser courser.anim."""
from bandits import *
from quads import WOLFMAW,clips,WOLF,gape,gaze
from ruff import sleek,fleece,LEGS
from coats import dabs
from lupine import body,snout
import plush
from fur import pelt,crest,WARM,hue,bones
K=.46;COAT,CREAM,SPOT,SOOT,MANE=0xD9A24A,0xF2D9A0,0x5A3620,0x3A2822,0x4A2C1E
def sm01(x,a,b): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def shape(p,head=0.,tail=None):
    """волк становится гиеной: спина покатая, шея толще, голова больше. Одинаково гнёт шкуру и суставы"""
    p=np.array(p,float);x,y,z=p[...,0],p[...,1],p[...,2]
    f=.86+.27*sm01(z,-.45,.62);q=np.stack([x*(1+.16*sm01(z,.42,.70)*(1-sm01(z,.80,1.))),y*f,z],-1)
    c=V(0,.98*1.13,.93);h=np.asarray(head)[...,None];return q+(q-c)*.13*h
def hyena():
    g,s,p=srcw();r,m,ez,G=body(s,K,COAT,CREAM,SPOT,ears=False);nm=r.names;hd=[i for i,n in enumerate(nm) if n in('Head','Ear1.L','Ear1.R','Maw','LidsL','LidsR')]
    # уши у гиены круглые, их кладём отдельно
    v=m.v
    t1=r.pos[nm.index('Tail1')].copy();tl=[i for i,n in enumerate(nm) if n.startswith('Tail')];tw=m.w[:,tl].sum(1)
    cut=lambda q,w:q+(t1+(q-t1)*V(1,1,.52)-q)*np.asarray(w)[...,None]
    m.v=shape(cut(v,tw),m.w[:,hd].sum(1))
    m.nn=None;m.nn=plush.soft(m);ez=shape(V(0,.967*K/.43,ez),1.)[2]
    lids=[nm.index(n) for n in('LidsL','LidsR')]
    for i,n in enumerate(nm):
        if i in lids: continue
        r.pos[i]=shape(cut(r.pos[i],float(n.startswith('Tail') and n!='Tail1')),float(i in hd and n!='Head'))
    rng=np.random.default_rng(4);c=m.v[m.f].reshape(-1,3);bn=np.repeat(np.array(nm)[m.w[m.f[:,0]].argmax(1)],3)
    # масть: низ ног и морда тёмные, брюхо светлое
    leg=np.array([('Lower' in q or q[:2]=='FF') for q in bn]);dk=np.clip(leg*sm01(-c[:,1],-.40,-.16)+(bn=='Head')*sm01(c[:,2],1.02,1.16),0,1).reshape(-1,3,1);m.cc=plush.melt(m)*(1-dk)+hexc(SOOT)*dk;m.fc=m.cc.mean(1)
    # пятна разной величины по бокам, крупу и бёдрам
    P=[];tries=rng.uniform([-1,.42,-.62],[1,1.12,.72],(900,3))
    for a in tries:
        a=np.array([np.sign(a[0]),a[1],a[2]])
        if all(np.linalg.norm((a-q[0])*V(9,1,1))>.100+q[1] for q in P): P.append((a,rng.uniform(.052,.080)))
    def paint(q,b_,u,c_):
        if b_=='Head' or b_.startswith(('Tail','Neck')) or 'Lower' in b_ or u[1]<-.35: return c_
        for a,w in P:
            if a[0]*q[0]>0 and (q[1]-a[1])**2+((q[2]-a[2])*.8)**2<w*w: return hexc(SPOT)
        return c_
    # под седлом и чепраком шерсть не растёт
    dry=lambda q,b_,u:not(b_=='Head' and q[2]>ez) and not(-.13<q[2]<.33 and q[1]>.66);sleek(r,m,WARM,dry,paint)
    fur=fleece(r,m,.20,.048,WARM,(.60,1.,1.24),dry,neck=(1.44,.80,6),arc=.90,step=.16,back=((.40,.34,.9),(.24,.34,.9)),tail=(5,5,1.),leg=.78,face=lambda q,c_:hexc(SPOT) if np.sin(q[2]*23+q[0]*9)*np.sin(q[1]*21+q[2]*7+1.)>.45 else c_)
    fur=M.join([fur,dabs(r,m,[(.10+.17*i+.05*j,.26+.13*j,sg,(1.15,.9,1.05)[(i+j)%3]) for i in range(5) for j in range(3) for sg in(-1,1)],.052,SPOT,seed=5)])
    top=lambda z:max(m.v[(np.abs(m.v[:,2]-z)<.09)&(np.abs(m.v[:,0])<.09)][:,1])
    ln=[((0,top(z)-.05,z),b_,(0,.9,-.75)) for z,b_ in((1.00,'Head'),(.92,'Head'),(.84,'Neck3'),(.76,'Neck2'),(.68,'Neck1'),(.60,'Torso3'),(.52,'Torso3'),(.44,'Torso2'),(.37,'Torso2'))]
    mane=crest(r,ln,.30,.26,.62,[MANE,0x6A3E22],(-.045,0,.045),WARM);tb=r.pos[nm.index('Tail6')];tuft=[feather(r,tb+V(0,.0,.06),V(x,-.55,-1),V(0,1,-.5),.30,.055,[SPOT,MANE,SOOT],'Tail6',seg=3,tip=.3,bend=.3) for x in(-.18,0,.18)]
    H=r.pos[nm.index('Head')];E_=[]
    for sg,sd in((1,'.L'),(-1,'.R')):
        a=V(sg*.142,1.262,.905);n=V(sg*.50,.10,.86);n/=np.linalg.norm(n);x=np.cross(V(0,1,0),n);x/=np.linalg.norm(x);u=np.cross(n,x);q=np.arange(12)*2*np.pi/12
        ring=lambda w,h,d,dy=0:a+np.outer(np.cos(q)*w,x)+np.outer(np.sin(q)*h+dy,u)+n*d
        E_.append(loft(r,[ring(.030,.03,-.05,-.03),ring(.078,.090,-.035),ring(.090,.102,-.005),ring(.079,.090,.012),ring(.047,.060,-.012,-.01),ring(.01,.012,-.020,-.01)],[SPOT,COAT,COAT,CREAM,0xB9785A,0x8A4A3A],'Ear1'+sd,cap=True,crease=48))
    at=shape(V(.090,.967,.981)*K/.43,1.);gm=shape(V(0,G[0][0],G[0][1]),1.);m0=m
    m=gape(r,m,(gm[1],gm[2]),G[1],fur=fur,**dict(WOLFMAW,tongue=0xE0607A))
    face=gaze(r,m0,at,.040*K/.43,0xFFC83A,out=38,up=6,glow=.6,lid=SPOT,frown=20,open_=30)
    return r,s,g,m0,[m,mane,tuft,E_,face,snout(r,K/.43,lambda p:shape(p,1.))],top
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
    """седок: кожаный шлем с очками, шарф по ветру, кривая сабля"""
    r=hum(H,.82,.80,.94,1.06,.92,1.0,1,.06);h=r.pos[r.i('Head')]+V(0,.095,.030);r=jaw(r,h,1.12,-.080,.022);o=gobbody(H,r,True)+gobhead(r,h,1.12)+sash(r)
    CAP,CAP2=0x8E3B26,0x5E2418
    o.append(sculpt(r,[ell(h+V(0,.075,-.022),(.168,.128,.170),CAP,'Head',k=.02),ell(h+V(0,.03,-.115),(.130,.120,.075),CAP,'Head',k=.03)],.018,420,crease=34))
    o+=[rod(r,[h+V(0,.075+np.sin(q)*.134,-.022+np.cos(q)*.176) for q in np.linspace(.35,2.7,9)],[.015]*9,CAP2,'Head',5,crease=40),rod(r,[h+V(0,.205,-.02),h+V(0,.225,-.02)],[.026,.012],GOLD,'Head',6)]
    # очки подняты на лоб
    y,z=.108,.128;o+=[rod(r,[h+V(np.cos(q)*.176,y-.018*np.sin(q),-.020+np.sin(q)*.178) for q in np.linspace(0,2*np.pi,15)],[.016]*15,0x2E2622,'Head',5,crease=40)]
    for s in(-1,1):
        a=h+V(s*.066,y+.004,z);d=unit(V(s*.30,.30,1.));o+=[rod(r,[a-d*.02,a+d*.030,a+d*.046],[.056,.058,.046],[0xC98A32,GOLD,0xE8B84A],'Head',10,crease=26)];l=rod(r,[a+d*.040,a+d*.052],[.043,.026],0x3FE0D0,'Head',10,crease=26);l.em[:]=.35;o.append(l)
    # шарф: петля на шее и два хвоста назад
    c=r.pos[r.i('Neck')];o+=[rod(r,[c+V(np.cos(q)*.112,.030+.016*np.sin(q*2+1),np.sin(q)*.108+.004) for q in np.linspace(0,2*np.pi,13)],[.036]*13,[RED,0xE2572E],'Chest',6,crease=40)]
    for x,L,w,up in((-.16,.86,.080,-.62),(.13,.62,.070,-.85)): o.append(feather(r,c+V(x*.4,.02,-.10),V(x,up,-1),V(.35 if x>0 else -.35,1,.1),L,w,[RED,0xE2572E,RED,0xE2572E,0xF0A03A,RED,0xF0A03A],'Chest',seg=7,bend=.34,prof=[.55,.85,1,1.,.96,.92,.85,.6]))
    # колчан с дротиками за спиной
    b='Chest';e=lambda x,y,z:c+V(x,y,z);o+=[rod(r,[e(.10,-.40,-.150),e(-.07,-.02,-.185),e(-.085,.010,-.188)],[.050,.062,.066],[0x7A5230,0x7A5230,GOLD],b,8,crease=30)]
    for i,(x,L) in enumerate(((-.03,.22),(.0,.30),(.03,.25))): o+=[rod(r,[e(-.075+x,-.02,-.185-x),e(-.100+x,L,-.215-x)],[.008,.008],0xD9C195,b,4)]+[feather(r,e(-.098+x,L-.05,-.212-x),V(s*.5,1,0),V(0,0,1),.09,.022,[[TQ,0xEAD9AE,RED][i]],b,seg=2,tip=.3) for s in(-1,1)]
    g=r.pos[r.i('Wrist.R')]+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*.94;_,z,x,bn=hand('.R');q=lambda a,s=0:g+z*a+x*s
    o+=[rod(r,[q(-.12),q(-.09),q(.05)],[.024,.018,.018],[GOLD,0x3A2620],bn,6),rod(r,[q(.045),q(.070)],[.058,.050],GOLD,bn,8),blade(r,q(.065),z,x,.74,.075,.016,0xAEB9C6,0xF1F6FB,bn,tip=.42,curve=.26)]
    return r,M.join(flatl(o))
def courser(H,Sr):
    gob,m=racer(H);m,P=astride(gob,m,(-.22,.10,-.04),1.3);n0,s_,g_,skin,body,top=hyena();ax=n0.base if hasattr(n0,'base') else n0
    rr,m=saddled(gob,m,P,ax,V(0,top(.10)+.045,.06))
    ext=[n for n in n0.names if n not in ax.names];full=hinge(rr,True,Maw=('Head',n0.pos[n0.i('Maw')]))
    for n in('LidsL','LidsR'): full.pos[full.i(n)]=n0.pos[n0.i(n)];full.rot[full.i(n)]=n0.rot[n0.i(n)]
    b=M.join(flatl(body));w=np.zeros((len(b.v),len(full.names)))
    for i,n in enumerate(n0.names):
        if i<b.w.shape[1]: w[:,full.i(n)]+=b.w[:,i]
    b.w=w;w=np.zeros((len(m.v),len(full.names)))
    for i,n in enumerate(rr.names): w[:,full.i(n)]+=m.w[:,i]
    m.w=w;t='Torso';sd_=[]
    # чепрак по спине, край с бахромой
    n=13;a=np.linspace(-1.75,1.75,n);Z=((-.15,.030),(-.12,.045),(-.02,.045),(.10,.045),(.22,.045),(.30,.045),(.33,.030));v=np.array([shell(skin,n0,z,a,l) for z,l in Z]).reshape(-1,3);f=[];c=[]
    for i in range(len(Z)-1):
        for j in range(n-1): k=i*n+j;f+=[[k,k+1,k+n+1],[k,k+n+1,k+n]];rim=i in(0,len(Z)-2) or j in(0,n-2);c+=[hexc(0xEAD9AE if rim else TQ if (i+min(j,n-2-j))%3==0 else 0xB43A34 if (i+min(j,n-2-j))%3==1 else 0x8E2A2A)]*2
    f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(nn*(v[f].mean(1)-V(0,.72,.1))).sum(1)<0;f[bad]=f[bad][:,::-1];k=len(v);sd_.append(M(np.vstack([v,v*V(.96,.985,1)]),np.vstack([f,f[:,::-1]+k]),np.vstack([c,np.array(c)*.5]),wrow(full,2*k,t),None,40))
    for i in range(0,len(Z)):
        for j in(0,n-1): p=v[i*n+j];sd_.append(rod(full,[p,p+V(np.sign(p[0])*.012,-.075,0)],[.017,.006],[GOLD,RED],t,4))
    y=top(.10);sd_+=[sculpt(full,[ell((0,y+.030,.08),(.115,.040,.17),LEA,t,k=.03),ell((0,y+.085,-.09),(.105,.055,.035),0x7A5230,t,k=.03),ell((0,y+.090,.255),(.040,.065,.035),0x7A5230,t,k=.03)],.018,260,crease=36),rod(full,[V(0,y+.13,.258),V(0,y+.165,.262)],[.030,.016],GOLD,t,6)]
    for z in(.0,.21): sd_.append(rod(full,[*shell(skin,n0,z,np.linspace(1.6,2*np.pi-1.6,9),.022)],[.016]*9,LEA,t,5,crease=40))
    # тюки по бокам и свёрнутая циновка за седлом
    for s in(-1,1): p=shell(skin,n0,-.16,[s*1.30],.075)[0];sd_+=[sculpt(full,[ell(p,(.062,.095,.085),0xCDAA72,'Back',k=.02),ell(p+V(s*.012,.055,0),(.058,.035,.088),LEA,'Back',k=.012)],.018,150,crease=36),rod(full,[p+V(s*.066,.035,0),p+V(s*.074,.030,0)],[.018,.010],GOLD,'Back',6)]
    y2=top(-.20);sd_+=[rod(full,[V(-.20+.05*i,y2+.075,-.20),V(-.15+.05*i,y2+.075,-.20)],[.056,.056],[0xEAD9AE,TQ,0xEAD9AE,0xE8792E][i%4],'Back',8,crease=24) for i in range(8)]+[rod(full,[V(s*.11,y2+.075+np.sin(q)*.064,-.20+np.cos(q)*.064) for q in np.linspace(0,2*np.pi,9)],[.010]*9,0x5A3A24,'Back',4) for s in(-1,1)]
    # ошейник с клыками, поводья
    nk=shell(skin,n0,.70,np.linspace(0,2*np.pi,15),.045,.98,.75);sd_.append(rod(full,[*nk],[.026]*15,0x7A2A22,'Neck1',5,crease=40))
    for i in(5,6,7,8,9): sd_.append(rod(full,[nk[i],nk[i]+V(0,-.030,.03),nk[i]+V(0,-.095,.065)],[.018,.016,.002],0xF1E4C8,'Neck1',5))
    mz=n0.pos[n0.i('Maw')];sd_+=[thong(full,[V(s*.125,mz[1]+.055,mz[2]+.07),V(s*.215,mz[1]+.12,mz[2]-.18),V(s*.18,y+.17,.50),V(s*.05,y+.24,.34)],.011,0x7A2A22,('Head','Neck3','Neck1','Rider')) for s in(-1,1)]
    return 'courser',full,M.join([b,*sd_,m]),ridden(clips(g_,s_,ax,WOLF,K),ax)
if __name__=='__main__':
    H,Sr=load();n,r,m,C=courser(H,Sr);print(n,write_model(f'{OUT}/{n}.bytes',r,m,n,2.15,{},.55),write_anims(f'{OUT}/{n}.anim.bytes',r.base,C))
