"""Лихой люд и гоблины: разбойник, лучник, атаман, громила, арбалетчик, северный налётчик, гоблин, наездник на варане
и постройки их станов (частокол, вышка, ворота, добыча). bandits.py [имена] собирает только нужных."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from desert import *
from fiend import *
import rogues,brawn,gaunt,hats,backs
import sculpt as SC
from folk import fur,beard,sleeves,cuffs,ringy,lantern
from fire import EU,SDS,LAVA,HOT,SUN
from facets import chip
from titan import flame
from retarget import fk
from hero_defs import quiver,bow,crossbow,hammer,eyepatch
from anims import Pose
import smithy as FG
from roofs import plane,deck,thatch,tiles,unit,COOL,EVEN
RED=0xC23A2C;IRON=0x5C6472;STEEL=0xB4BECB;LEA=0x6B4427;DARK=0x2E2622
LD={('Body',SK):.22,'Hair':.13,'White':.3,'Hair_White':.3,'Feet':.36,'Body':.52,'Legs':.55}      # врагов в кадре много: тело проще, чем у героев
def limbs(H,m,cols,x=((.17,.36),(.36,.60),(.60,9))):
    """красит голую кожу рук по участкам: плечо, предплечье, кисть"""
    skin,cs=cols;c=np.abs(m.v[m.f].mean(1)[:,0]);k=np.abs(m.fc-hexc(skin)).sum(1)<1e-3
    for (a,b),q in zip(x,cs):
        if q is not None: m.fc[k&(c>=a)&(c<b)]=hexc(q)
    return m
def axe(H,sd='.R',L=.62,k=1.,two=False,wood=0x6B4A2E,steel=0x7C889A,edge=0xB6C3D1,wrap=0x3A2A22,back=True,low=-.24,**o):
    P,z,x,b=FG.frame(H,sd,hand);return FG.axe(H,P,b,L,k,two,wood,steel,edge,wrap,back,low,**o)
def bandana(H,c1,c2,mask=True,knot=True,dots=0xF2E2C8):
    """платок на голове: складки сбегаются к узлу на затылке, по полотну горошек; и повязка на лице"""
    n=26;an=np.arange(n)*2*np.pi/n;K=V(0,1.772,-.150)
    L_=[(1.748,.127,.141,-.004,.024),(1.756,.138,.152,-.005,.023),(1.782,.138,.152,-.006,.021),(1.790,.131,.145,-.007,.019),(1.832,.127,.141,-.012,.012),(1.872,.104,.117,-.017,.006),(1.900,.068,.079,-.021,.0),(1.914,.028,.034,-.024,0),(1.918,.004,.005,-.026,0)]
    R_=[np.c_[np.cos(an)*rx,np.full(n,y)+t*np.sin(an),np.sin(an)*rz+z] for y,rx,rz,z,t in L_];C=V(0,1.78,-.010)
    for i,g in enumerate(R_):
        d=g-K;r=np.linalg.norm(d,axis=1);ph=np.arctan2(d[:,1],np.abs(d[:,0])+.02)*7+(d[:,0]>0)*.8;amp=(.0,.004,.004,.004,.0075,.0085,.006,.002,.0)[i]*np.clip(1.25-r/.30,.25,1);o_=g-C;o_/=np.linalg.norm(o_,axis=1)[:,None]+1e-9;g+=o_*(np.cos(ph)*amp)[:,None]
    m=loft(H,R_,[c2,c2,c1,c1,c1,c1,c1,c1],'Head',cap=False,crease=34);o=[m]
    if dots is not None:
        c=m.v[m.f].mean(1);nn=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;P=[]
        for i in np.argsort(-c[:,1]*7919%1):
            if c[i][1]<1.798 or any(np.linalg.norm(c[i]-q)<.046 for q in P): continue
            P.append(c[i]);x=np.cross(nn[i],V(.2,.1,1));x/=np.linalg.norm(x);y=np.cross(nn[i],x);q=c[i]+nn[i]*.0035;v=np.array([q+(x*np.cos(t)+y*np.sin(t))*.0125 for t in np.arange(5)*2*np.pi/5]);o.append(M(v,np.array([[0,1,2],[0,2,3],[0,3,4]]),np.tile(hexc(dots),(3,1)),wrow(H,5,'Head'),None,5))
    if knot:
        o+=[feather(H,V(s_*.014,1.762,-.150),V(s_*.42,-1,-.60),V(0,.35,-1),q_,.044,[c2,c1,c1,c2],'Head',seg=5,tip=.35,bend=.35,prof=[.45,.9,1.1,1.05,.8]) for s_,q_ in((-1,.20),(1,.26))]+[sculpt(H,[ell((0,1.766,-.156),(.036,.028,.026),c2,'Head',k=.012),ell((.022,1.780,-.160),(.018,.016,.018),c1,'Head',k=.008)],.010,110)]
    if mask:
        n2=13;a2=np.linspace(-1.25,1.25,n2);rows=[];tip=np.maximum(0,np.cos(a2*1.15))**2                    # складки от скул к углу платка на груди
        for i,(y,r,z0) in enumerate(((1.692,.098,.030),(1.658,.107,.034),(1.612,.102,.034),(1.562,.082,.036),(1.520,.058,.046))): q=r+.0035*i/4*np.cos(a2*9)+(.004 if i==0 else 0);rows.append(np.c_[np.sin(a2)*q*1.03,y-.012*np.cos(a2)-(.045*tip if i==4 else .012*tip if i==3 else 0),np.cos(a2)*q*1.14+z0-.010])
        v=np.array(rows).reshape(-1,3);f=[];c=[]
        for i in range(4):
            for j in range(n2-1): a_=i*n2+j;f+=[[a_,a_+n2,a_+n2+1],[a_,a_+n2+1,a_+1]];c+=[hexc(c2 if i==0 else c1)*(1-.05*i+(.035*np.cos(a2[j]*9+.9) if i else 0))]*2
        k_=len(v);f=np.array(f);o.append(M(np.vstack([v,v*V(.95,1,.95)]),np.vstack([f,f[:,::-1]+k_]),np.vstack([c,np.array(c)*.5]),wrow(H,2*k_,'Head'),None,60))
    return o
unit_=lambda v:v/np.linalg.norm(v)
def drop(m,*cols):
    """снимает с модели грани этих цветов"""
    k=np.ones(len(m.f),bool)
    for c in cols: k&=np.abs(m.fc-hexc(c)).sum(1)>2e-2
    return M(m.v,m.f[k],m.fc[k],m.w,m.em[k] if m.em is not None and np.ndim(m.em) else m.em,m.cr[k] if np.ndim(m.cr) else m.cr,None if m.nn is None else m.nn[k],None if m.cc is None else m.cc[k])
def hood(H,col,fold,trim,inner,k=(.80,.76,.88),at=(0,1.732,-.004),fur_=None,leaves=None,seed=5):
    """капюшон со складками и каймой. fur_ — меховая опушка, leaves — листья и веточки, воткнутые для маскировки"""
    from dead import cowl
    c=V(*at);o=cowl(H,V(0,0,0),col,fold,trim,inner)
    k=V(*k)
    for m in o: m.v=m.v*k+c
    rng=np.random.default_rng(seed)
    if fur_:         # меховая опушка: тот же воротник, поставленный на ребро
        f=fur(H,(0,0,0),.150,.158,'Head',list(fur_),n=15,r=.034,tris=420,seed=seed);f.v=f.v@np.array([[1,0,0],[0,0,1],[0,-1,0]]).T;f.v[:,1]+=.040*np.exp(-(f.v[:,0]/.06)**2)*(f.v[:,1]>0);f.v+=c+V(0,.024,.128);f.nn=None;o.append(f)
    if leaves:
        for i in range(12):
            a=rng.uniform(-1.5,1.5);z=rng.uniform(-.17,.09);r_=(.205 if z>-.05 else .205-.55*(-.05-z))*.985;n_=unit_(V(np.sin(a)*.95,np.cos(a),-.15-2.2*max(0,-z-.05)));p=c+V(np.sin(a)*r_,.02+np.cos(a)*r_+.05*np.exp(-(a/.45)**2),z)*k;t=np.cross(n_,V(rng.normal(),rng.normal(),rng.normal()));t/=np.linalg.norm(t);q=np.cross(n_,t);L=.040*rng.uniform(.8,1.2);h=hexc(leaves[i%len(leaves)]);v=np.array([p-t*L,p+q*L*.42+n_*.004,p+t*L*1.1+n_*.018,p-q*L*.42+n_*.004,p+n_*.010]);f=[[0,1,4],[1,2,4],[2,3,4],[3,0,4]];f=f+[x[::-1] for x in f];o.append(M(v,np.array(f),np.array([h*1.0,h*1.12,h*.92,h*.84]+[h*.6]*4),wrow(H,5,'Head'),None,5))
    return o
def strapx(H,c1,buckle,s=1,w=.026):
    """ремень через грудь"""
    o=[]
    for u in np.linspace(0,1,7): b='Chest' if u<.55 else 'Torso';o.append(loftbox(H,V(s*(-.125+.25*u),1.43-.36*u,.128+.030*np.sin(np.pi*min(1,u*1.2+.1))-.012*u),.024,w*1.35,.010,c1,b,ax=(E(0,0,-s*55).apply([1,0,0]),E(0,0,-s*55).apply([0,1,0]),V(0,0,1))))
    o.append(loftbox(H,V(0,1.25,.166),.024,.024,.010,buckle,'Chest'));return o
def pad(H,sd,s,c1,c2,k=1.,studs=0xC9A24A,n=2):
    """кожаный наплечник внахлёст с заклёпками"""
    o=[]
    for i in range(n):
        x=.205+.050*i;y=1.482-.048*i;r=(.108-.010*i)*k;o.append(sculpt(H,[ell((s*x,y,.010),(r,r*.60,r*1.08),c1 if i%2==0 else c2,'UpperArm'+sd if i else 'Shoulder'+sd,E(0,0,-s*(22+8*i)),k=.01),ell((s*x,y-.075*k,.010),(r*1.4,.055*k,r*1.5),c2,'Shoulder'+sd,E(0,0,-s*(22+8*i)),k=.014,sub=True)],.016,190))
        if studs:
            for j in range(3): a=-.9+.9*j;o.append(rod(H,[V(s*(x+.030),y+.045*k-.012*abs(j-1),.010+.075*np.sin(a)),V(s*(x+.040),y+.062*k-.012*abs(j-1),.010+.080*np.sin(a))],[.013,.004],studs,'UpperArm'+sd if i else 'Shoulder'+sd,5))
    return o
def spikes(H,sd,s,col,n=3,base=0x3A3E48,L=.10):
    return [FG.thorn(H,V(s*(.165+.048*k),1.515-.018*k,.010),V(s*(.10+.10*k),1,0),L+.055,.025,[base,FG.tint(col,.80),col,FG.tint(col,1.12)],'Shoulder'+sd,(s*.10,0,0)) for k in range(n)]
def shield(H,cols,rim=IRON,boss=STEEL,R0=.30,sd='.L'):
    """круглый щит из досок на левом предплечье"""
    s=1 if sd=='.L' else -1;c=V(s*.500,1.500,-.012);b='LowerArm'+sd;n=16;X=V(1,0,0);N=V(0,.94,-.34);Y=np.cross(N,X);o=[]
    pt=lambda x,y,h:c+X*x+Y*y+N*h;k=6;w=2*R0/k
    for i in range(k):
        x0=-R0+w*i+.004;x1=x0+w-.008;y=lambda x:np.sqrt(max(0,R0*R0*.98-x*x));a,d=y(x0),y(x1);h=lambda x:.055-.55*(x*x);v=np.array([pt(x0,-a,h(x0)),pt(x1,-d,h(x1)),pt(x1,d,h(x1)),pt(x0,a,h(x0))]+[pt(x0,-a,h(x0)-.024),pt(x1,-d,h(x1)-.024),pt(x1,d,h(x1)-.024),pt(x0,a,h(x0)-.024)]);o.append(solid(H,v,[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[1,5,6],[1,6,2],[2,6,7],[2,7,3],[3,7,4],[3,4,0]],[cols[i%len(cols)]]*2+[LEA]*10,b,0,12))
    a=np.linspace(0,2*np.pi,n+1);o.append(rod(H,[pt(np.cos(q)*R0,np.sin(q)*R0,.055-.55*(np.cos(q)*R0)**2-.012) for q in a],[.022]*(n+1),rim,b,5,crease=30))
    m=12;an=np.arange(m)*2*np.pi/m;o.append(loft(H,[np.array([pt(np.cos(q)*r,np.sin(q)*r,h) for q in an]) for r,h in((.088,.045),(.086,.070),(.060,.108),(.022,.125))],[rim,boss,boss],b,crease=24))
    for i in range(8): q=i*np.pi/4+.2;o.append(rod(H,[pt(np.cos(q)*(R0-.045),np.sin(q)*(R0-.045),.040-.30*(np.cos(q)*R0)**2),pt(np.cos(q)*(R0-.045),np.sin(q)*(R0-.045),.066-.36*(np.cos(q)*R0)**2)],[.015,.007],0xD8DEE6,b,5))
    return o
def move(ms,d):
    for q in flatl(ms): q.v=q.v+d
    return ms
def fit(H,r,ms):
    """всё, что слеплено на обычном скелете, переносит на скелет других пропорций"""
    for q in flatl(ms): reshape(H,r,q)
    return ms
# ---------- лес: разбойники ----------
def bandit(H,Sr):
    a=Sr['a'];sk=0xD9A47A;b=rogues.bandit(H)
    hd=a.get({'Head'},{SK:sk,'Eyebrows':0x2E2018,'Hair':0x3A2A20,'Face':dict(low_=True,iris=0x6A5A3A,tilt=11,brow=1.3,smile=-.3,nose=1.15,stub=.7)},LD);hd=tress(H,hd,(0x3A2A20,),L=.10,W=.017,gap=.046,ok=LOW)
    pouch=[sculpt(H,[ell((-.158,.945,.060),(.045,.060,.055),0x8A5A33,'Hips',k=.02),ell((-.165,.982,.060),(.046,.028,.060),LEA,'Hips',k=.012)],.015,150)]
    kn=[rod(H,[V(.150,1.02,.075),V(.165,.98,.080),V(.200,.84,.085)],[.016,.020,.014],[0x3A2A22,LEA],'Hips',6),rod(H,[V(.146,1.035,.074),V(.150,1.02,.075)],[.026,.026],0xC9A24A,'Hips',6)]
    return H,M.join([b,hd,bandana(H,RED,0x8E2420),pad(H,'.R',-1,LEA,0x8A5A33),fur(H,(.0,1.475,-.006),.108,.094,'Chest',[0x5A4636,0x6E5844,0x4A3A2C],r=.042,tris=300),pouch,kn,axe(H,L=.44,k=.98)]),1.95,{}
def robber(H,Sr,P=(0x6A5A34,0x33302A,0x8E2E22,0x5E1E1A,0x3E1614,0xB8A070,0x8A7448,RED,0x5E4028),snow=False):
    """лучник: капюшон, маска, короткая накидка"""
    h=Sr['h'];sk=0xC99870;g,dk,hd_,tr,inn,m1,m2,fe,wd=P
    b=rogues.robber(H,(g,dk,0x7E5636 if not snow else 0x8A6A50,0x4A3020,0xB9822F,0xE8E4DC),snow);hd=h.get({'Head'},{SK:sk,'White':0x3A2A20,'Brown':0x241A16,'DarkBrown':hd_,'Black':0x241C1A,'Face':dict(low_=True,iris=0x7A8A4A if not snow else 0x5AA8D8,tilt=11,brow=1.2,lid=17)},LD)
    hd=drop(hd,hd_);cw=hood(H,hd_,tuple_mix(hd_,.89 if not snow else .92),tr if not snow else 0xDCE8F4,inn,fur_=(0xF6F2EA,0xDCD6CA,0xC9C2B6) if snow else None,leaves=None)
    import hoods;cw=hoods.foxhat(H) if snow else flatl([cw,hoods.leafy(H,cw)])
    mant=cape(H,hd_,tr,inn,top=1.46,bot=.92,w0=.16,w1=.27,jag=.13,wrap=.10,z1=-.22,rows=6,seed=9)
    ex=[fur(H,(0,1.480,-.010),.135,.110,'Chest',[0xE8E4DC,0xC9C2B6,0xF6F2EA],r=.054,tris=420,seed=17)]+[fur(H,(H.pos[H.i('LowerLeg'+sd)][0],.36,H.pos[H.i('LowerLeg'+sd)][2]),.068,.074,'LowerLeg'+sd,[0xE8E4DC,0xC9C2B6],n=8,r=.036,tris=130,seed=3) for sd,s in SDS] if snow else []
    return H,M.join(flatl([b,hd,cw,bandana(H,m1,m2,True,False,None)[1:],mant,ex,quiver(H,at=(.03,1.26,-.24),col=LEA,feather=fe),bow(H,wd,fe)])),1.95,springs(True)
def hunter(H,Sr): return robber(H,Sr,(0x3A4E80,0x232E4C,0x3E5C9C,0xE8EEF4,0x2E3C5E,0x9C3A34,0x64201F,0x9FE8FF,0x8A7A66),True)
def chief(H,Sr):
    """атаман: широкий, с бородой и повязкой на глазу, меховой плащ, двойной топор"""
    r=hum(H,1.10,.98,1.03,1.05,1.12,1.06,1,.02);m=Sr['m'];a=Sr['a'];sk=0xC98F66
    b=rogues.chief(H);hd=a.get({'Head'},{SK:sk,'Eyebrows':0x241A18,'Hair':0x241A18,'Face':dict(iris=0xC86A2A,tilt=13,brow=1.6,nose=1.35,jaw=1.1,fat=.5,old=.5,ridge=1.25)},LD);hd=tress(H,hd,(0x241A18,),L=.10,W=.017,gap=.046,ok=LOW);bd=beard(H,0x2E2220,0x463430,.25,.092,0x5A443C)
    ban=hats.slouch(H)
    patch=[eyepatch(H,1)]+[rod(H,[V(np.sin(q)*.128,1.750+.030*np.sin(q+.4),np.cos(q)*.140-.002) for q in np.linspace(-1.9,1.9,9)],[.009]*9,0x1A1618,'Head',4)]
    er=[rod(H,[V(-.122+.018*np.sin(q),1.655+.022*np.cos(q),.012) for q in np.linspace(0,2*np.pi,9)],[.005]*9,0xFFD24A,'Head',4)]
    cp=cape(H,0x7A1E1C,0xC9A24A,0x3E1412,bot=.34,w0=.20,w1=.36,jag=.16,seed=13,z0=-.15,sign='skull',sc=(0xE8DCC0,0x5A1614),sy=.44,sk=.135);fu=fur(H,(0,1.478,-.012),.170,.132,'Chest',[0x4A382C,0x6E5644,0x342820],r=.062,tris=560,seed=6)
    pd=[pad(H,sd,s,0x5A5E6A,0x3E424E,1.12,0xC9A24A) for sd,s in SDS]+[spikes(H,sd,s,0xE4D6B4,3,L=.13) for sd,s in SDS]
    ax_=axe(H,L=.66,k=1.42,two=True,wood=0x4A3026,low=-.36,inlay=0xB08A3A,nick=(.28,-.52))
    return r,M.join(fit(H,r,flatl([b,hd,bd,ban,patch,er,cp,fu,pd,ax_]))),2.2,springs(True)
# ---------- каменоломня ----------
def brute(H,Sr):
    """громила: гора мышц в железной маске, дубина с шипами"""
    r=hum(H,1.22,.84,1.04,1.16,1.42,1.24,1,.09);p=lambda n:r.pos[r.i(n)];sk=0xC58A62;sd2=0xAE7450;pt=0x4A3A3E;o=[]
    c,t,h0=p('Chest'),p('Torso'),p('Body')
    ps=[];o.append(brawn.grow(H,r,brawn.brute(H),1.46,1.34,1.38))
    ps+=[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.125,.110,sk,'Neck',k=.045)];h=p('Head')+V(0,.10,.055);ps+=[ell(h,(.128,.138,.135),sk,'Head',k=.04),ell(h+V(0,-.085,.040),(.105,.066,.100),sk,'Head',k=.04)]
    for s in(-1,1): ps.append(ell(h+V(s*.128,-.005,-.005),(.022,.036,.028),sd2,'Head',k=.015))
    o.append(sculpt(r,ps,.024,900,noise=.003,nf=13,crease=36))
    # железная маска: лоб, нос, прорези глаз, решётка
    n=14;an=np.arange(n)*2*np.pi/n;rg=lambda y,rx,rz,z=0:h+np.c_[np.cos(an)*rx,np.full(n,y),np.sin(an)*rz+z]
    o.append(loft(r,[rg(.045,.142,.150),rg(.060,.150,.158),rg(.110,.138,.146,-.004),rg(.160,.090,.100,-.010),rg(.178,.012,.014,-.012)],[IRON,0x747E8E,IRON,0x747E8E],'Head',cap=False,crease=26))
    for s in(-1,1):
        e=sculpt(r,[ell(h+V(s*.050,.022,.130),(.024,.011,.014),0xFF8A3A,'Head',EU(0,0,s*14),k=.001)],.007,40);e.em[:]=1;o.append(e);o.append(rock(r,h+V(s*.075,-.045,.118),(.058,.040,.024),0x4A505E,'Head',5+s,EU(0,s*32,0),j=.03,sub=0))
    o.append(rock(r,h+V(0,.0,.150),(.018,.060,.022),0x747E8E,'Head',4,j=.03,sub=0));o+=[rod(r,[h+V(x,-.050,.150-.9*x*x),h+V(x,-.125,.130-.9*x*x)],[.009,.009],0x8D95A3,'Head',5) for x in(-.045,-.015,.015,.045)]
    o+=backs.mane(r,h);o+=backs.pelt(o[:1],r)
    # наплечник с шипами
    for sd,s in SDS:
        a=p('UpperArm'+sd)
        if s<0: o+=FG.spaulder(r,a+V(s*.03,.085,0),(.190,.135,.190),0x59616F,0x8A6A34,'Shoulder'+sd,EU(0,0,-s*18),7);o+=[FG.thorn(r,a+V(s*.045,.175,q),V(s*.24,1,q*1.6),.17,.034,[0x59616F,0xC9BA96,0xF1E6CB],'Shoulder'+sd,(s*.12,0,0)) for q in(-.095,0,.095)]
    # дубина: ствол, окованный железом, с шипами
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.35;q=lambda a_,s_=0,y_=0:g+z*a_+x*s_+V(0,y_,0)
    o+=FG.club(r,q,bn,[(-.27,.024),(-.22,.036),(-.05,.034),(.10,.037),(.42,.072),(.70,.110),(.86,.118),(.945,.070),(.965,.010)],[0x3A2618,0x6B4A2E,0x8C6842],0x59616F,((.46,.030),(.80,.030)))
    for i in range(14): a_=.52+.030*i;w_=i*2.4;d=x*np.cos(w_)+V(0,1,0)*np.sin(w_);rr=.072+.10*(a_-.46);o.append(FG.thorn(r,q(a_)+d*rr*.85,d,.105,.021,[0x4E5664,0xA9B5C4,0xE2E9F1],bn,n=5))
    return r,M.join(o),2.35,{}
def bowman(H,Sr):
    """арбалетчик: стёганый доспех, шапель, арбалет"""
    a=Sr['a'];sk=0xD2A07A;b=rogues.bowman(H)
    hd=a.get({'Head'},{SK:sk,'Eyebrows':0x3A2A20,'Hair':0x4A3626,'Face':dict(low_=True,iris=0x6A5A3A,tilt=11,brow=1.4,nose=1.25,jaw=1.12,fat=.7,smile=-.4,stub=.7)},LD);hd=tress(H,hd,(0x4A3626,),L=.10,W=.017,gap=.046,ok=LOW)
    hl=hats.kettle(H)
    hood=fur(H,(0,1.485,-.004),.098,.090,'Chest',[0x8E2E22,0x7A241C,0xA2382A],r=.044,tris=300,seed=9)
    bag=[loftbox(H,V(.180,.925,.030),.040,.080,.060,LEA,'Hips')]+[rod(H,[V(.180+.016*(i%2),.99,-.005+.022*i),V(.186+.016*(i%2),1.075,-.006+.022*i)],[.006,.010],[0x9A6B42,RED],'Hips',4) for i in range(4)]
    return H,M.join([b,hd,hl,hood,bag,pad(H,'.L',1,IRON,0x3E424E,1.,0xC9A24A,2),pad(H,'.R',-1,IRON,0x3E424E,1.,0xC9A24A,1),crossbow(H)]),2.0,{}
# ---------- перевал ----------
def raider(H,Sr):
    """налётчик: рогатый шлем с полумаской, рыжая борода, шкура, топор и круглый щит"""
    r=hum(H,1.08,1.,1.02,1.03,1.08,1.05,1,.02);a=Sr['a'];m=Sr['m'];sk=0xE0B08C
    b=rogues.raider(H);hd=a.get({'Head'},{SK:sk,'Eyebrows':0xA8560F,'Hair':0xB9651B,'Face':dict(low_=True,iris=0x4A9AD0,tilt=11,brow=1.5,nose=1.2,jaw=1.06)},LD);hd=tress(H,hd,(0xB9651B,),L=.10,W=.017,gap=.046,ok=LOW);bd=beard(H,0xC46A1C,0xA8560F,.27,.086,0xE08A3A)
    hl=hats.horned(H)
    fu=fur(H,(0,1.480,-.010),.165,.125,'Chest',[0xC9BBA8,0xA8967E,0xE8DCC8],r=.066,tris=620,seed=12);cp=cape(H,0x8E7E6A,0xC9BBA8,0x5A4C3E,bot=.56,w0=.20,w1=.32,jag=.14,seed=15,z0=-.155)
    lg=[fur(H,(H.pos[H.i('LowerLeg'+sd)][0],.40,H.pos[H.i('LowerLeg'+sd)][2]),.072,.078,'LowerLeg'+sd,[0xC9BBA8,0xA8967E],n=8,r=.040,tris=150,seed=3) for sd,s in SDS]
    return r,M.join(fit(H,r,flatl([b,hd,bd,hl,fu,cp,lg,axe(H,L=.50,k=1.18,wood=0x7A5230,steel=0x8296AA,inlay=0x3E6C8F),shield(H,(0x3E6C8F,0x3E6C8F,0xD8CDBA,0xD8CDBA))]))),2.2,springs(True)
# ---------- пески: гоблины ----------
GR1=0x7FA63A;GR2=0x5E8230;GRL=0xA6C45A
def gobhead(r,h,k=1.,cap=None,hood=None):
    """лысая голова: длинный нос, уши в стороны, жёлтые глаза, кривые клыки"""
    e=lambda x,y,z:h+V(x,y,z)*k;DK=0x3F5A22;ps=[ell(e(0,.03,-.01),(.135*k,.120*k,.138*k),GR1,'Head',k=.04),ell(e(0,-.066,.045),(.112*k,.064*k,.092*k),GR1,'Head',k=.04),cone(e(0,.010,.115),e(0,-.036,.232),.034*k,.018*k,GR2,'Head',k=.02),ell(e(0,-.032,.230),(.022*k,.020*k,.022*k),GR2,'Head',k=.012),ell(e(0,-.112,.082),(.042*k,.026*k,.038*k),GR1,'Head',k=.02)]
    for s in(-1,1): ps+=[cone(e(s*.110,.030,-.010),e(s*.345,.115,-.085),.052*k,.006,GR1,'Head',k=.025,flat=(1,1,.45)),cone(e(s*.135,.030,.010),e(s*.300,.095,-.060),.030*k,.005,GRL,'Head',k=.008,flat=(1,1,.4),bias=.006),ell(e(s*.084,-.024,.080),(.034*k,.023*k,.034*k),GRL,'Head',k=.02),cone(e(s*.102,.088,.090),e(s*.014,.052,.136),.024*k,.021*k,GR2,'Head',k=.016),ell(e(s*.052,.020,.146),(.033*k,.026*k,.024*k),DK,'Head',k=.010,sub=True),ell(e(s*.013,-.046,.236),(.007*k,.007*k,.008*k),DK,'Head',k=.003,sub=True)]
    m=sculpt(r,ps,.0145,980,crease=38)
    o=[gape(r,m,(h[1]-.080*k,h[2]+.022*k),.03,teeth=((.94,.012*k,.008*k),(.72,.020*k,.010*k),(.50,.013*k,.008*k)),low=((.58,.046*k,.012*k),(.84,.014*k,.008*k),(.36,.014*k,.008*k)),lip=0x2A3A18,skin=0x8A2E3A,tongue=0xD8606E,line=.005,arch=.42),gaze(r,m,e(.053,.022,.130),.034*k,0xFFD02A,out=16,up=3,sink=.32,glow=.35,lid=GR2,frown=16,open_=32,pupil=(10,22))]
    o.append(rod(r,[e(.300+.022*np.sin(q),.062+.026*np.cos(q),-.062) for q in np.linspace(0,2*np.pi,9)],[.006]*9,GOLD,'Head',4));return o
def knife(H,sd,L=.40,g=None):
    P,z,x,b=FG.frame(H,sd,hand,g);return FG.knife(H,P,b,L)
def gobbody(H,r,rider=False):
    """жилистое тело гоблина с нарядом: gaunt.goblin"""
    return [brawn.grow(H,r,gaunt.goblin(H,rider),.96,.94,.90)]
TQ=0x2FA79E;TQ2=0x1F7D7C
def sash(r,k=1.):
    """полосатый кушак с узлом на боку"""
    h=r.pos[r.i('Hips')];y=h[1]+.075*k;e=lambda q,d=0:V(np.sin(q)*(.150+d)*k,y+.010*np.sin(q*3),h[2]+.012+np.cos(q)*(.128+d)*k);o=[]
    for i in range(12): q=i*np.pi/6;o.append(rod(r,[e(q),e(q+.27),e(q+.54)],[.030*k]*3,(TQ,0xE8792E,TQ,0xEAD9AE)[i%4],'Hips',5,crease=40))
    a=e(-1.15,.016);o+=[rod(r,[a+V(0,.03,0),a,a-V(0,.03,0)],[.018*k,.040*k,.018*k],0xE8792E,'Hips',6)]+[feather(r,a,V(x,-1,z),V(-1,0,.4),L*k,.040*k,[TQ,0xEAD9AE,0xE8792E,TQ2],'Hips',seg=4,prof=[.6,.9,1,1,.7]) for x,z,L in((-.10,.10,.30),(-.02,-.22,.24))]
    return o
def plunder(r):
    """награбленное за спиной: скатанный ковёр, мешок с заплатой, из мешка торчат подсвечник, кубок и поварёшка"""
    b='Chest';c=r.pos[r.i(b)];e=lambda x,y,z:c+V(x,y,z);SK=0xCDAA72
    o=[sculpt(r,[ell(e(0,-.13,-.175),(.135,.130,.105),SK,b,k=.05),ell(e(.05,-.20,-.180),(.085,.075,.085),SK,b,k=.05),ell(e(.01,.015,-.175),(.060,.045,.050),0xE0C48E,b,k=.02)],.022,360,noise=.003,crease=40)]
    o.append(rod(r,[e(.01+np.cos(q)*.056,-.012,-.175+np.sin(q)*.048) for q in np.linspace(0,2*np.pi,9)],[.014]*9,0xB43A34,b,4))
    from growths import skin
    for x,y,w,t,k in((-.050,-.10,.040,14,0xB86A3A),(.075,-.19,.032,-20,0x7A8A52)):    # заплаты лежат по мешку
        q=EU(0,0,t);m=e(0,-.13,-.12);g=[skin(o[:1],m,e(x,y,-.30)+q.apply(V(a*w,d*w,0)),u) for u in(.012,-.01) for a,d in((-1,-1),(1,-1),(1,1),(-1,1))];g+=[skin(o[:1],m,e(x,y,-.30),.014)]
        o.append(solid(r,g,[[0,1,8],[1,2,8],[2,3,8],[3,0,8],[4,6,5],[4,7,6],[0,5,1],[0,4,5],[1,6,2],[1,5,6],[2,7,3],[2,6,7],[3,4,0],[3,7,4]],k,b,crease=10))
    # ковёр поперёк плеч
    xs=np.linspace(-.27,.27,10);cs=[0xEAD9AE,RED,GOLD,TQ,0xEAD9AE,TQ,GOLD,RED,0xEAD9AE];y=.085
    for i,k in enumerate(cs): o.append(rod(r,[e(xs[i],y+.012*np.sin(i),-.155),e(xs[i+1],y+.012*np.sin(i+1),-.155)],[.058,.058],k,b,8,crease=24))
    for s in(-1,1): o+=[rod(r,[e(s*.272,y,-.155),e(s*.279,y,-.155)],[.044,.030],0xB43A34,b,8),rod(r,[e(s*.280,y,-.155),e(s*.284,y,-.155)],[.018,.012],0xEAD9AE,b,6)]+[rod(r,[e(s*.13+np.cos(q)*.0,y+np.sin(q)*.066,-.155+np.cos(q)*.066) for q in np.linspace(0,2*np.pi,9)],[.009]*9,0x5A3A24,b,4)]
    # добыча торчит вверх
    o+=[rod(r,[e(.060,.03,-.215),e(.085,.16,-.240),e(.090,.185,-.243),e(.092,.200,-.244),e(.096,.260,-.250)],[.014,.013,.040,.022,.018],[GOLD,GOLD,0xF6D070,0xF4EEDC],b,6,crease=20),rod(r,[e(-.055,.02,-.225),e(-.075,.10,-.255),e(-.082,.135,-.265),e(-.092,.195,-.280),e(-.090,.185,-.279)],[.014,.012,.036,.046,.020],[0xD8DEE6,0xD8DEE6,0xF2F6FA,0x7A5A3A],b,7,crease=20),rod(r,[e(.0,.0,-.235),e(.005,.21,-.290)],[.009,.009],0x8A5A33,b,4),rod(r,[e(.005,.205,-.288),e(.008,.23,-.300),e(.010,.262,-.304)],[.014,.040,.030],0x8D95A3,b,6)]
    # лямки
    for s in(-1,1): o.append(rod(r,[e(s*.10,.075,-.115),e(s*.112,.112,-.02),e(s*.112,.070,.085),e(s*.105,-.03,.140),e(s*.125,-.13,.110),e(s*.150,-.16,.0),e(s*.115,-.17,-.10)],[.013,.018,.018,.018,.015,.013,.013],0x6B4226,b,4,crease=30))
    return o
def goblin(H,Sr):
    r=hum(H,.84,.80,.94,1.10,.92,1.0,1,.11);h=r.pos[r.i('Head')]+V(0,.095,.030);r=jaw(r,h,1.12,-.080,.022);o=gobbody(H,r)+gobhead(r,h,1.12)+plunder(r)+sash(r)
    # медный шлем набекрень с хвостом
    n=14;an=np.arange(n)*2*np.pi/n;Q=EU(-8,0,9);rg=lambda y,q,z=0:h+V(0,.01,-.01)+Q.apply(np.c_[np.cos(an)*q,np.full(n,y),np.sin(an)*q*1.04+z])
    o+=[loft(r,[rg(.085,.146),rg(.095,.160),rg(.118,.158),rg(.125,.146),rg(.175,.118),rg(.215,.060),rg(.228,.010)],[0x7A4A22,0xC98A32,0x7A4A22,0xB4732A,0xC98A32,0xB4732A],'Head',cap=False,crease=28),rod(r,[h+Q.apply(V(0,.20,-.01)),h+Q.apply(V(0,.30,-.02))],[.018,.010],GOLD,'Head',6)]+[feather(r,h+Q.apply(V(0,.28,-.02)),V(x,-.12,-1),V(0,1,0),.24,.036,[RED,0xE8622A,RED],'Head',seg=4,tip=.5,bend=.5) for x in(-.35,.05,.4)]
    # заклёпки, бирюзовая повязка под шлемом с узлом на затылке
    o+=[rod(r,[h+Q.apply(V(np.cos(q)*.152,.107,np.sin(q)*.158-.01)),h+Q.apply(V(np.cos(q)*.172,.107,np.sin(q)*.178-.01))],[.014,.007],GOLD,'Head',5) for q in np.arange(9)*2*np.pi/9]
    w=lambda q,y=.074:h+Q.apply(V(np.cos(q)*.146,y+.006*np.sin(q*4),np.sin(q)*.150-.01));o+=[rod(r,[w(q) for q in np.linspace(0,2*np.pi,15)],[.021]*15,[TQ,TQ2],'Head',5,crease=40)]
    a=w(-np.pi/2-.35);o+=[rod(r,[a+V(-.03,0,0),a+V(0,0,-.012),a+V(.03,0,0)],[.012,.032,.012],TQ,'Head',6)]+[feather(r,a+V(0,-.01,-.01),V(x,-.75,-.8),V(0,.6,-.6),L,.030,[TQ2,TQ,0x6FD0C2],'Head',seg=3,prof=[.6,1,1,.6]) for x,L in((-.45,.20),(.05,.25))]
    for sd in('.R','.L'): g=r.pos[r.i('Wrist'+sd)]+(hand(sd)[0]-H.pos[H.i('Wrist'+sd)])*.94;o+=knife(r,sd,.40,g)
    return r,M.join(flatl(o)),1.6,{}
def bake_pose(r,m,q,p,D=None):
    """застывшая поза: вершины проходят обычный скиннинг"""
    P,Q=fk(r,q,p);w=m.w[:,:len(r.names)];o=np.zeros_like(m.v)
    for i in range(len(r.names)):
        k=w[:,i]>1e-6
        if k.any(): o[k]+=w[k,i:i+1]*((Q[i]*r.rot[i].inv()).apply(m.v[k]-r.pos[i])+P[i])
    m.v=o;return m,P,Q
def pennon(r):
    """флажок наездника за спиной: виден издалека"""
    b='Chest';c=r.pos[r.i(b)];e=lambda x,y,z:c+V(x,y,z);T=e(.03,.80,-.225)
    o=[rod(r,[e(.03,-.20,-.115),e(.03,.35,-.175),T],[.017,.015,.012],0x7A5230,b,5),rod(r,[T-V(0,.01,0),T+V(0,.03,-.003),T+V(0,.09,-.008)],[.014,.030,.002],GOLD,b,6,crease=15)]
    for y,L,w,k in((-.17,.62,.165,[0xE8792E,0xEAD9AE,TQ,0xEAD9AE,0xE8792E]),(-.44,.36,.085,[TQ,0xEAD9AE,TQ2])): o.append(feather(r,T+V(0,y,0),V(.02,-.03,-1),V(1,0,0),L,w,k,b,seg=6,bend=.10,prof=[1,.98,.86,.70,.50,.28,.06]))
    o.append(rod(r,[T+V(.0,-.17,-.15)+V(0,np.sin(q)*(.014+.011*q),np.cos(q)*(.014+.011*q)) for q in np.linspace(0,4.6*np.pi/1.3,15)],[.011]*15,0x5A2A1C,b,4))   # завиток на полотнище
    o+=[rod(r,[e(-.13,-.10,.0),e(-.09,.02,.115),e(.02,.10,.10),e(.10,.13,.0),e(.05,.06,-.115)],[.014,.017,.017,.015,.013],0x6B4226,b,4,crease=30)]
    return o
def astride(r,m,arm=(-.17,.03,.10),lean=1.):
    """посадка верхом: ноги в стороны, правая рука с оружием поднята, левая на поводьях"""
    base=np.array([x_.as_quat() for x_ in r.rot]);lp,lr=r.local();ps=Pose(r,np.array([x_.as_quat() for x_ in lr]),np.zeros(3))
    for sd,s in SDS:
        ps.delta('UpperLeg'+sd,EU(-52,0,0)*EU(0,0,s*46)*R.identity());ps.delta('LowerLeg'+sd,EU(16,0,s*14));ps.delta('Foot'+sd,EU(-8,s*20,0))
    ps.delta('Torso',EU(8*lean));ps.delta('Chest',EU(14*lean));ps.delta('Neck',EU(6/lean));ps.delta('Head',EU(2-22*(lean-1)))
    P,_=ps.world();sh=P[r.i('UpperArm.R')];sl=P[r.i('UpperArm.L')]
    ps.arm('.R',sh+V(*arm),(-.7,-.8,-.4),hand=(.0,.35,1),thumb=(0,1,-.30));ps.arm('.L',sl+V(-.02,-.17,.30),(.8,-.6,-.2),hand=(-.2,-.1,1),thumb=(-.2,1,.1))
    m,P,_=bake_pose(r,m,[x_.as_quat() for x_ in ps.q],ps.p);return m,P
def saddled(gob,m,P,n0,seat):
    """пересаживает седока на спину зверя: к скелету зверя добавлены три его кости с собственными движениями"""
    d=seat-P[gob.i('Body')];m.v=m.v+d;P=P+d
    names=['Rider','RiderHead','RiderArm'];par={'Rider':'Torso','RiderHead':'Rider','RiderArm':'Rider'};pos={'Rider':P[gob.i('Body')],'RiderHead':P[gob.i('Neck')],'RiderArm':P[gob.i('UpperArm.R')]}
    rr=Rig(n0.names+names,dict({n:(n0.names[n0.par[i]] if n0.par[i]>=0 else None) for i,n in enumerate(n0.names)},**par),dict({n:n0.pos[i] for i,n in enumerate(n0.names)},**pos),dict({n:n0.rot[i] for i,n in enumerate(n0.names)},**{n:R.identity() for n in names}))
    w=np.zeros((len(m.v),len(rr.names)))
    for i,n in enumerate(gob.names):
        k='RiderHead' if n in('Neck','Head','Maw','LidsL','LidsR') else 'RiderArm' if n in('UpperArm.R','LowerArm.R','Wrist.R') else 'Rider';w[:,rr.i(k)]+=m.w[:,i]
    m.w=np.pad(w,((0,0),(0,3)));return rr,m
def ridden(C,n0):
    """движения седока поверх клипов зверя"""
    tau=2*np.pi
    for n,c_ in C.items():
        k=len(c_['q']);ex=np.zeros((k,3,4))
        for i in range(k):
            u=i/max(1,k-1);sw=np.sin(tau*u)
            if n=='Idle': A,B,D_=EU(2*sw),EU(3*sw,7*np.sin(tau*u+.6)),EU(3*np.sin(tau*u+.3))
            elif n in('Look','Eat'): A,B,D_=EU(3*sw,4*sw),EU(4*sw,26*sw),EU(4*sw)
            elif n=='Walk': A,B,D_=EU(3*np.sin(2*tau*u),0,4*sw),EU(-3*np.sin(2*tau*u),0,-3*sw),EU(4*np.sin(2*tau*u+.5))
            elif n=='Run': A,B,D_=EU(12+7*np.sin(tau*u+.4)),EU(-8-6*np.sin(tau*u+.2)),EU(-6+8*np.sin(tau*u+.9))
            elif n=='Attack':       # замах копьём за голову и укол вниз
                w1=np.clip(u/.30,0,1);w1=w1*w1*(3-2*w1);w2=np.clip((u-.30)/.14,0,1);w2=1-(1-w2)**3;w3=np.clip((u-.56)/.44,0,1);w3=w3*w3*(3-2*w3);A=EU(-14*w1+40*w2-26*w3,16*w1-34*w2+18*w3);B=EU(8*w1-24*w2+16*w3);D_=EU(-34*w1+78*w2-44*w3)
            elif n=='Hit': k2=np.exp(-u*3.2)*np.sin(min(1,u*7)*np.pi/2);A,B,D_=EU(-24*k2,14*k2,8*k2),EU(-18*k2,-10*k2),EU(-30*k2,0,-20*k2)
            else: k2=min(1,u*1.7);k2=k2*k2*(3-2*k2);A,B,D_=EU(38*k2,0,54*k2),EU(24*k2,14*k2),EU(60*k2,0,-30*k2)
            ex[i]=[A.as_quat(),B.as_quat(),D_.as_quat()]
        # кости седока стоят прямо относительно мира, а у родителя своя исходная ориентация
        i0=n0.i('Torso');inv=n0.rot[i0].inv()
        for i in range(k): ex[i,0]=(inv*R.from_quat(ex[i,0])).as_quat()
        c_['q']=np.concatenate([c_['q'],ex],1)
    return C
def rider(H,Sr):
    """наездник: гоблин с копьём на варане. К скелету ящера добавлены кости седока с собственными движениями"""
    import quads as QD
    r=hum(H,.80,.80,.94,1.06,.92,1.0,1,.06);h=r.pos[r.i('Head')]+V(0,.095,.030);r=jaw(r,h,1.12,-.080,.022);o=gobbody(H,r,True)+gobhead(r,h,1.12)+pennon(r)+sash(r)
    # тюрбан
    o+=[rod(r,[h+V(np.cos(q)*.128,.100+.018*np.sin(q*2),np.sin(q)*.134-.012) for q in np.linspace(0,2*np.pi,13)],[.036]*13,0xD9C9A0,'Head',6,crease=40),rod(r,[h+V(np.cos(q)*.098,.150+.014*np.sin(q*2+1),np.sin(q)*.104-.014) for q in np.linspace(0,2*np.pi,12)],[.036]*12,0xEBDDB8,'Head',6,crease=40),sculpt(r,[ell(h+V(0,.165,-.014),(.085,.040,.088),0xD9C9A0,'Head',k=.01)],.016,120),rod(r,[h+V(0,.118,.142),h+V(0,.122,.160)],[.024,.014],0x3CF0D0,'Head',6)]+[feather(r,h+V(0,.13,.14),V(.1,1,-.25),V(0,.2,1),.20,.030,[RED,0xFFB627],'Head',seg=3,tip=.6)]
    g=r.pos[r.i('Wrist.R')]+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*.94;_,z,x,bn=hand('.R');q=lambda a,s=0:g+z*a+x*s
    o+=[rod(r,[q(-.62),q(.0),q(.78)],[.014,.018,.016],0x7A5230,bn,6),blade(r,q(.76),z,x,.30,.052,.016,0xAEB9C6,0xF1F6FB,bn,tip=.6),rod(r,[q(.70),q(.74),q(.78)],[.018,.034,.018],GOLD,bn,6)]+[feather(r,q(.71),V(s,-.4,-.9),V(0,0,1),.18,.028,[RED,0x7A241C],bn,seg=3,tip=.6) for s in(-.4,.4)]
    m=M.join(flatl(o));gob=r
    m,P=astride(gob,m);g_,s_,p_=srcw();n0=varanrig(s_)
    rr,m=saddled(gob,m,P,n0,V(0,.60,.02))
    vm,vr=varanmesh(n0,(0xC98A3A,0x7A4A22,0xF0DDA8,0xB43A2A));k_=len(n0.names);vm.w=np.hstack([vm.w[:,:k_],np.zeros((len(vm.v),3)),vm.w[:,k_:]])
    # веки и челюсть ящера: в клипах их нет, поэтому клипы пишутся для скелета без них
    ax=rr;rr=hinge(ax,True,Maw=('Head',vr.pos[vr.i('Maw')]))
    for n in('LidsL','LidsR'): rr.pos[rr.i(n)]=vr.pos[vr.i(n)];rr.rot[rr.i(n)]=vr.rot[vr.i(n)]
    # седло, поводья, намордник
    t='Torso';sd_=[]
    a=np.linspace(-1.5,1.5,11);rows=[]
    for z_,e in((-.26,.012),(-.22,.026),(.20,.026),(.24,.012)): rows.append(np.c_[np.sin(a)*(.262+e),.42+np.cos(a)*(.178+e),np.full(11,z_)])
    v=np.array(rows).reshape(-1,3);f=[];c=[]
    for i in range(3):
        for j in range(10): b_=i*11+j;f+=[[b_,b_+1,b_+12],[b_,b_+12,b_+11]];c+=[hexc(GOLD if i in(0,2) or j in(0,9) else 0x2E7A8C if (j//2)%2 else 0xB43A34)]*2
    f=np.array(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);oo=v[f].mean(1)-V(0,.40,0);bad=(nn*oo).sum(1)<0;f[bad]=f[bad][:,::-1];k_=len(v);sd_.append(M(np.vstack([v,v*V(.97,.985,1)]),np.vstack([f,f[:,::-1]+k_]),np.vstack([c,np.array(c)*.5]),wrow(rr,2*k_,t),None,40))
    sd_+=[rod(rr,[V(-.13,.625,z_),V(0,.66,z_),V(.13,.625,z_)],[.030,.036,.030],LEA,t,6) for z_ in(-.21,.19)]+[sculpt(rr,[ell((s*.245,.43,-.17),(.055,.085,.080),0x8A5A33,t,k=.02),ell((s*.262,.48,-.17),(.050,.035,.082),LEA,t,k=.012)],.018,130) for s in(-1,1)]
    hb='Head';sd_+=[rod(rr,[V(np.cos(q)*.112,.460+.072*np.sin(q),1.06) for q in np.linspace(0,np.pi,7)],[.013]*7,0x7A2A22,hb,5),rod(rr,[V(-.118,.458,1.06),V(.118,.458,1.06)],[.010,.010],0xB8A070,hb,5)]+[rod(rr,[V(s*.108,.465,1.06),V(s*.165,.52,.86),V(s*.120,.60,.66)],[.010,.010,.010],0x7A2A22,hb,4) for s in(-1,1)]
    return 'rider',rr,M.join([vm,sd_,m]),ridden(clips(g_,s_,n0,WOLF,.2),n0)
def varanrig(s): return quad(s,.40,[(.40,-.40),(.43,-.14),(.44,.14),(.43,.38)],[(.44,.50),(.46,.60),(.48,.70),(.50,.80)],(.25,.36,.34),(.26,.37,-.38),foot=.05,ears=V(.12,.6,.8),tail=[(.37,-.62),(.28,-.98),(.20,-1.34)])
def varanmesh(r,cols):
    """тот же варан, что бегает по пескам, но другой масти и без гребня на спине: там седло"""
    import skink as D;got={};s0=D.save
    def cap(n,rig,m,C,height,*a,**k): got.update(m=m,r=rig);return n
    D.save=cap;D.varan(cols);D.save=s0;m=got['m']
    c=m.v[m.f].mean(1);kf=~((c[:,1]>.60)&(np.abs(c[:,0])<.09)&(c[:,2]<.27)&(c[:,2]>-.30));m.f=m.f[kf];m.fc=m.fc[kf];m.em=m.em[kf];m.cr=m.cr[kf];m.nn=m.nn[kf];m.cc=m.cc[kf];return prune(m),got['r']
# ---------- постройки ----------
W1=0x7A5636;W2=0x5E4029;W3=0x8E6A44;PALE=0xD8B684
def stake(x,z,h,r,c,rng,lean=.05):
    a,b=rng.uniform(-lean,lean,2);t=V(x+a,h,z+b);d=V(a,h,b)/h;return [rod(RG,[V(x,-.08,z),V(x,h*.5,z)+V(a,0,b)*.5+V(rng.uniform(-.02,.02),0,0),t],[r*1.05,r,r*.95],[c,tuple_mix(c,1.10)],B,7,crease=26),rod(RG,[t,t+d*r*3.1],[r*.93,.004],PALE,B,7,crease=26)]
def palisade(i):
    """звено частокола длиной 1.3 м: заострённые брёвна, перевязанные верёвкой"""
    s=St();rng=np.random.default_rng(1500+i);ms=[];n=5
    for k in range(n): ms+=stake(-.52+.26*k,rng.uniform(-.03,.03),1.55+rng.uniform(-.16,.22),.135+rng.uniform(-.012,.014),(W1,W2,W3)[(k+i)%3],rng)
    for y in(.52,1.18): ms.append(rod(RG,[V(-.70,y+rng.uniform(-.03,.03),-.165),V(.70,y+rng.uniform(-.03,.03),-.165)],[.058,.052],W2,B,6))
    for k in(0,2,4): x=-.52+.26*k;ms+=[rod(RG,[V(x+.15*np.cos(q),y,-.02+.20*np.sin(q)) for q in np.linspace(0,2*np.pi,7)],[.020]*7,0xC9B48A,B,4) for y in(.52,1.18)]
    if i==1:      # щит с красным знаком, прибитый к брёвнам
        an=np.linspace(0,2*np.pi,13);ms.append(loft(RG,[np.array([V(np.cos(q)*r_,.92+np.sin(q)*r_,z_) for q in an[:-1]]) for r_,z_ in((.31,.10),(.33,.15),(.29,.19),(.09,.215),(.07,.26),(.01,.275))],[IRON,IRON,0x8E2E22,IRON,STEEL],B,cap=False,crease=24));ms+=[rod(RG,[V(-.17*q,.75,.20),V(.17*q,1.09,.20)],[.028,.028],0xF0E0C0,B,4) for q in(-1,1)]
    if i==2: ms+=[rod(RG,[V(x,.40+.1*k,.10),V(x+.04,.85+.1*k,.42),V(x+.05,1.0+.1*k,.52)],[.060,.050,.003],[W1,PALE],B,6) for k,x in enumerate((-.36,.02,.38))]      # колья наружу
    s.mesh(ms,.6,moss=(0x5E7C38,.62,1.2),dist=.6);return s.save(f'palisade{i}')
def tower(cult=0):
    """сторожевая вышка: четыре столба, помост с перилами, крыша, лестница и фонарь. cult: 1 — из обугленных брёвен под железной крышей, 2 — кладбищенская, из серых досок под сланцем"""
    g_=globals();W1,W2,W3=((g_["W1"],g_["W2"],g_["W3"]),(0x5E4A48,0x3E3034,0x6E5856),(0x6A625A,0x463F3C,0x7C746A))[int(cult)];RF=((0xC39A3E,0xB48B38,0xCFA544),(0x7A2A22,0x8E3428,0x66221E),(0x4C5862,0x5A6670,0x424C58))[int(cult)]
    s=St();rng=np.random.default_rng(1510);ms=[];H0=2.35
    for sx in(-1,1):
        for sz in(-1,1): ms.append(rod(RG,[V(sx*.92,-.08,sz*.92),V(sx*.70,H0,sz*.70),V(sx*.66,H0+1.62,sz*.66)],[.105,.095,.070],W2,B,7,crease=26))
    for a_,b_ in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
        P=lambda c,y,k:V(c[0]*k,y,c[1]*k);ms+=[rod(RG,[P(a_,.35,.885),P(b_,1.85,.750)],[.045,.045],W1,B,5),rod(RG,[P(b_,.35,.885),P(a_,1.85,.750)],[.045,.045],W1,B,5)]
        ms.append(rod(RG,[P(a_,H0+.62,.70),P(b_,H0+.62,.70)],[.045,.045],W3,B,5))
    for k in range(7): ms.append(loftbox3(RG,V(-.84+.28*k,H0+rng.uniform(-.01,.01),0),V(.128,.045,.92),W1 if k%2 else W3,B))
    for sg in(-1,1): ms.append(loftbox3(RG,V(0,H0-.08,sg*.72),V(.95,.06,.06),W2,B))
    for f_ in range(4):        # борта из досок, спереди лаз
        q=EU(0,90*f_,0)
        for k in range(5):
            if f_==0 and k in(1,2,3): continue
            ms.append(loftbox3(RG,q.apply(V(-.56+.28*k,H0+.31,.71)),np.abs(q.apply(V(.115,.27+rng.uniform(-.03,.03),.022))),W3 if k%2 else W1,B))
    top=V(0,H0+2.42,0);ca=[V(sx*1.08,H0+1.52,sz*1.08) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))]
    for k in range(4):         # крыша: четыре ската, у дозорных солома, у культа железо, на погосте сланец
        a_,b_=ca[k],ca[(k+1)%4];P=plane(top-(b_-a_)*.02,top+(b_-a_)*.02,b_,a_,bend=.05)
        if cult==0: ms+=[deck(P,0x7E5E24,3,3,.07),thatch(rng,P,5,22,RF,L=.52,W=.05)]
        else: ms+=[deck(P,0x2E1C1C if cult==1 else 0x2E363E,3,3,.06),tiles(rng,P,5 if cult==1 else 7,6 if cult==1 else 7,RF,'slab',lap=1.3,th=.03,tone=WARM if cult==1 else COOL,odd=(0x4A4048,.18) if cult==1 else (0x6E7E52,.06),skew=2.5)]
    for c in ca: ms.append(rod(RG,[top+V(0,.03,0),(top+c)/2+V(0,.0,0),c+V(0,.02,0)],[.05,.045,.04],(0x9A7430,0x3E3034,0x3E4850)[int(cult)],B,5))
    ms.append(rod(RG,[top-V(0,.1,0),top+V(0,.55,0)],[.05,.02],W2,B,6));ms.append(feather(RG,top+V(0,.50,0),V(1,-.05,.2),V(0,1,0),.62,.14,([RED,0x8E2420],[0xFFB23A,0xE8541A],[0x7A52B8,0x4A2E80])[int(cult)],B,seg=3,tip=.1,prof=[1,.9,.6,.2]))
    for sx in(-.17,.17): ms.append(rod(RG,[V(sx,-.05,1.42),V(sx,H0+.10,.86)],[.040,.036],W2,B,5))
    for k in range(8): u=(k+.6)/8.4;ms.append(rod(RG,[V(-.20,H0*u,1.42-.56*u),V(.20,H0*u,1.42-.56*u)],[.028,.028],W3,B,5))
    L=lantern(RG,(.88,H0+1.42,.88),B,1.7);ms+=flatl(L)
    s.mesh(ms,.55,dist=.8);return s.save(f'tower{int(cult)}')
def booty():
    """добыча: ящики, бочка, мешки, сундучок с монетами и оружие в связке"""
    s=St();rng=np.random.default_rng(1520);ms=[]
    def crate(c,h,turn,col):
        q=EU(0,turn,0);X,Y,Z=q.apply(V(1,0,0)),V(0,1,0),q.apply(V(0,0,1));ms.append(loftbox(RG,V(*c),h,h,h,col,B,ax=(X,Y,Z)))
        for sx in(-1,1):
            for f_ in(X,Z): o=Z if f_ is X else X;ms.append(loftbox(RG,V(*c)+f_*h*1.01+o*sx*h*.82,h*.16 if o is X else h*.05,h*1.03,h*.16 if o is Z else h*.05,W2,B,ax=(X,Y,Z)));ms.append(loftbox(RG,V(*c)-f_*h*1.01+o*sx*h*.82,h*.16 if o is X else h*.05,h*1.03,h*.16 if o is Z else h*.05,W2,B,ax=(X,Y,Z)))
    crate((-.45,.34,.05),.34,12,W3);crate((.26,.28,-.20),.28,-20,W1);crate((-.36,.93,-.02),.25,38,W1)
    n=12;q=np.arange(n)*2*np.pi/n;rg=lambda y,r_:np.c_[.86+np.cos(q)*r_,np.full(n,y),.16+np.sin(q)*r_];ms.append(loft(RG,[rg(-.02,.24),rg(.34,.30),rg(.70,.25),rg(.705,.21),rg(.66,.205)],[W1,W3,W2,W2],B,crease=30))
    for y,r_ in((.14,.283),(.54,.290)): ms.append(loft(RG,[rg(y-.03,r_),rg(y+.03,r_)],0x3A3640,B,cap=False))
    for x,z,r_,c in((.10,.52,.23,0xC9A15A),(.48,.60,.20,0xB58945)): ms.append(sculpt(RG,[ell((x,r_*.7,z),(r_,r_*.85,r_*.92),c,B,k=.03),ell((x,r_*1.55,z),(.06,.07,.06),c,B,k=.03)],.045,170,noise=.010,nf=9));ms.append(rod(RG,[V(x-.045,r_*1.42,z),V(x+.045,r_*1.44,z)],[.045,.045],0x7A3A2A,B,5))
    ms.append(loftbox3(RG,V(-.42,.16,.66),V(.27,.16,.18),0x8E2E22,B));ms+=[loftbox3(RG,V(-.42+x,.17,.66),V(.030,.175,.195),GOLD,B) for x in(-.18,.18)]
    for k in range(16): a_=k*2.4;r_=.045*np.sqrt(k);ms.append(rod(RG,[V(-.42+np.cos(a_)*r_*1.3,.325+.05*(1-k/16),.66+np.sin(a_)*r_*.8),V(-.42+np.cos(a_)*r_*1.3,.345+.05*(1-k/16),.66+np.sin(a_)*r_*.8)],[.045,.045],0xFFCF4A if k%3 else 0xE8B23A,B,7))
    for k,(x,l_) in enumerate(((.20,1.45),(.30,1.62),(.40,1.38))): ms.append(rod(RG,[V(x,0,-.62),V(x*.9,l_,-.40)],[.024,.020],W2,B,5));ms.append(rod(RG,[V(x*.9,l_,-.40),V(x*.89,l_+.10,-.386),V(x*.87,l_+.30,-.36)],[.030,.060,.002],STEEL,B,4,crease=14))
    s.mesh(ms,.6,dist=.7);return s.save('booty0')
def standard(i,cult=False):
    """знамя стана: шест с черепом и полотнище. 0 стоит, 1 сломано: стан разгромлен. cult — чёрное, с пламенем вместо черепа"""
    s=St();ms=[];n=9;m=7;hem,cloth=(0xC98A32,0x2E2630) if cult else (0x7A1E1C,0xC23A2C)
    if i==0:
        ms+=[rod(RG,[V(0,-.05,0),V(0,2.95,0)],[.060,.045],W2,B,7),rod(RG,[V(-.62,2.62,.02),V(.62,2.62,.02)],[.042,.042],W1,B,6)]+[chip(np.random.default_rng(k),.14*np.cos(k*1.57+.5),.14*np.sin(k*1.57+.5),(.15,.12,.14,.13)[k],0x6E6670 if cult else 0x8A8490,13) for k in range(4)]
        G=np.array([[(-.52+1.04*j/(m-1),2.60-1.45*r/(n-1)-(.20*abs(np.sin((j)*np.pi/3)) if r==n-1 else 0),.05+.055*np.sin(r*.9+j*.8)) for j in range(m)] for r in range(n)])
    else:
        ms+=[rod(RG,[V(0,-.05,0),V(.02,.95,.02),V(.05,1.02,.03)],[.060,.052,.02],[W2,PALE],B,7),rod(RG,[V(.10,.90,.05),V(1.15,.10,.75),V(1.60,.06,1.05)],[.052,.045,.042],W2,B,7)]+[chip(np.random.default_rng(k),.14*np.cos(k*1.57+.5),.14*np.sin(k*1.57+.5),(.15,.12,.14,.13)[k],0x6E6670 if cult else 0x8A8490,13) for k in range(4)]
        G=np.array([[(.62+.95*j/(m-1)-.45*r/(n-1),.075+.035*np.sin(r*1.3+j*1.1)+.05*(j%2),.20+.55*j/(m-1)+.85*r/(n-1)) for j in range(m)] for r in range(n)])
    v=G.reshape(-1,3);f=[];c=[]
    for r in range(n-1):
        for j in range(m-1): a_=r*m+j;f+=[[a_,a_+m,a_+m+1],[a_,a_+m+1,a_+1]];c+=[hexc(hem if r in(0,n-2) else cloth)*(1 if (j+r)%2 else .95)*(1 if i==0 else .78)]*2
    k_=len(v);f=np.array(f);nn=V(0,0,1) if i==0 else V(0,1,0);t=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if t@nn>0 else f[:,::-1];ms.append(M(np.vstack([v,v-nn*.02]),np.vstack([f,f[:,::-1]+k_]),np.vstack([c,np.array(c)*.8]),wrow(RG,2*k_,B),None,50))
    if i==0 and cult:        # на полотнище три языка пламени, на шесте чаша с огнём
        for x,l,w_,q in((0,.92,.115,.10),(-.20,.58,.085,-.35),(.20,.58,.085,.35)):
            for k,(cs,g) in enumerate((((0xF0641C,0xE8481A,0xC42E14),1.),((0xFFE08A,0xFFC04A,0xFF9428),.60))):       # нашитый лоскут: гладкий край, цвет от светлого низа к тёмному кончику
                u=np.linspace(0,1,9);w2=w_*g*np.interp(u,(0,.10,.28,.5,.75,1),(.30,.80,1.,.78,.40,.01));xc=x+q*g*.30*np.sin(u*4.2)*u**.6;y_=1.40+.06*k+l*g*u;z=.128+.020*k;e=SC.sheet(RG,[np.c_[xc[h]+np.array((-1,-.6,0,.6,1))*w2[h],np.full(5,y_[h]),z+np.array((-.012,.006,.012,.006,-.012))] for h in range(9)],SC.ramp(np.repeat(u[:,None],5,1),cs),B,.75,wrap=False)
                if e.nn[0,0][2]<0: e.f=e.f[:,::-1];e.nn=-e.nn[:,::-1];e.cc=e.cc[:,::-1]
                ms.append(e)
        ms+=[rod(RG,[V(0,2.92,0),V(0,2.98,0),V(0,3.08,0)],[.07,.10,.17],0x3E3A46,B,8,crease=20),rod(RG,[V(0,3.05,0),V(0,3.075,0)],[.145,.09],[0xFFC24A,0xFF8A22],B,8,em=1)]       # сам огонь ставит игра: strikes.py fire_pole
    elif i==0:        # на полотнище череп и скрещённые топоры
        z=.135;w=0xF3E6CC;ms+=[sculpt(RG,[ell((0,2.02,z),(.185,.165,.045),w,B,k=.02),ell((0,1.86,z),(.105,.070,.040),w,B,k=.02)]+[ell((sg*.072,2.0,z+.035),(.052,.050,.035),w,B,k=.004,sub=True) for sg in(-1,1)],.020,300)]+[rod(RG,[V(sg*.30,1.50,z),V(-sg*.26,2.30,z)],[.024,.024],w,B,5) for sg in(-1,1)]
        ms+=[sculpt(RG,[ell((0,3.02,0),(.125,.120,.135),0xF0E4C8,B,k=.02),ell((0,2.92,.075),(.075,.055,.070),0xF0E4C8,B,k=.02)],.022,160)]+[rod(RG,[V(sg*.10,3.06,-.01),V(sg*.24,3.12,-.02),V(sg*.27,3.30,.01)],[.040,.030,.002],[0x6E5844,0xD9C195],B,6) for sg in(-1,1)]+[sculpt(RG,[ell((sg*.048,3.03,.115),(.030,.030,.020),0x1A1412,B,k=.001)],.012,40) for sg in(-1,1)]
    s.mesh(ms,.55,sway=(lambda p:.35*np.clip((2.6-p[1])/1.5,0,1)*(abs(p[0])>.06) if i==0 and p[1]<2.6 else 0),dist=.7);return s.save(f'standard{i+2*cult}')
def yurt():
    """меховая юрта северян: шкуры на жердях, полог, рога над входом"""
    s=St();rng=np.random.default_rng(1540);ms=[];n=9;W=2*np.pi/n;h0=-np.pi/2+W/2;out=lambda p:V(p[0],0,p[2]);HIDE=(0xA89478,0x7E6850,0xC2B198,0x6A5644,0x978064)
    for k in range(n):       # шкуры внахлёст: каждая своего тона, с тёмным подпалом по краю и рваным низом
        a0=k*W+h0;c=HIDE[(k*2)%5];d=HIDE[(k*2+3)%5];g=rng.uniform(.9,1.4,6)
        ms.append(cloth(wedge(((1.14,1.14),(.62,1.21),(-.02,1.32)),a0-.03,a0+W+.03,-.02),4,4,lambda u,v,d=d:tuple_mix(d,.80),.5,tone=EVEN,shade=lambda u,v:.86+.20*np.sin(np.pi*u)-.18*v,out=out)) if k!=n-1 else None
        P0=wedge(((2.16,.13),(1.94,.38),(1.62,.76),(1.22,1.20),(.90,1.44)),a0-.05,a0+W+.05,-.015+.03*(k%2),.02);P=lambda u,v,P0=P0,g=g,k=k:P0(u,v*(1 if v<.9 else 1+.05*np.interp(u,np.linspace(0,1,6),g)-.05))+V(0,.022*(k%2),0)
        ms.append(cloth(P,5,5,lambda u,v,c=c:c,.5,tone=EVEN,shade=lambda u,v,k=k:(1.10 if .15<u<.85 else .80)-.26*(v>.93)+.10*np.sin(u*7+k)*np.sin(v*6+k*2)-.16*(1-v)**3))
        ms.append(thatch(rng,P,6,7,(c,tuple_mix(c,.9),tuple_mix(c,1.1)),L=.34,W=.055,tone=EVEN,lift=.10,eave=.8,k=(.70,.95,1.10),mess=.20))
    ms=[m for m in ms if m is not None]
    ms+=[rod(RG,[V(np.cos(a_)*.14,2.0,np.sin(a_)*.14),V(-np.cos(a_)*.22,2.62+.08*(k%2),-np.sin(a_)*.22)],[.034,.026],W2,B,5) for k,a_ in enumerate(np.arange(5)*1.257)]
    for y,r_ in((.30,1.27),(.72,1.21)): ms.append(rod(RG,[V(np.cos(a_)*r_,y,np.sin(a_)*r_) for a_ in np.linspace(0,2*np.pi,17)],[.022]*17,0x5B3B2E,B,4))
    d=np.array([V(-.38,0,-1.32),V(.38,0,-1.32),V(.26,.92,-1.24),V(-.26,.92,-1.24)]);ms.append(M(np.vstack([d,d]),[[0,1,2],[0,2,3],[4,6,5],[4,7,6]],np.tile(hexc(0x1E1614),(4,1)),wrow(RG,8,B),None,5))
    ms.append(M(np.array([V(.26,.94,-1.25),V(.40,0,-1.33),V(.86,.02,-1.40),V(.66,.88,-1.12)]),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],np.tile(hexc(0x8E2E22),(4,1)),wrow(RG,4,B),None,5))
    for sg in(-1,1): ms.append(rod(RG,[V(sg*.06,1.08,-1.30),V(sg*.30,1.18,-1.36),V(sg*.42,1.42,-1.36),V(sg*.34,1.60,-1.34)],[.055,.045,.030,.003],[0x8A7458,0xD9C195,0xF1E4C8],B,6))
    ms.append(sculpt(RG,[ell((0,1.10,-1.32),(.11,.13,.09),0xEBDFC4,B,k=.02)],.024,110))
    k_=26;q=np.arange(k_)*2*np.pi/k_;w1=.10*np.sin(q*3+1)+.07*np.sin(q*7)+.04*np.sin(q*11+2);w2=.03*np.sin(q*5)+.02*np.sin(q*9+1)      # снежная шапка с подтаявшим краем
    rg=lambda y,r_,a=0.,b=0.:np.c_[np.cos(q)*(r_+a*w1+b*w2),y-a*w1*.95,np.sin(q)*(r_+a*w1+b*w2)]
    ms.append(loft(RG,[rg(1.50,.90,1.),rg(1.55,.99,1.,.5),rg(1.66,.94,.9,1.),rg(1.86,.72,.5,1.),rg(2.06,.46,.2,1.),rg(2.20,.22,0,.5),rg(2.24,.10)],[0x9CBADF,0xBCD3EA,0xDCE8F4,0xE8F0F8,0xF2F7FC,0xE8F0F8],B,cap=False,crease=70))
    s.mesh(ms,.6,moss=(0xEAF3FB,.72,2.),dist=.8);return s.save('yurt0')
def brazier():
    """костёр стана: брёвна шалашом, котёл на треноге"""
    s=St();ms=[];rng=np.random.default_rng(1540)
    ms+=[chip(np.random.default_rng(k+20),.46*np.cos(a_),.46*np.sin(a_),(.14,.12,.15)[k%3],(0x7E7884,0x6E6876,0x8A848E)[k%3],13) for k,a_ in enumerate(np.arange(9)*2*np.pi/9)]
    for k in range(5): a_=k*1.257;ms.append(rod(RG,[V(np.cos(a_)*.34,.02,np.sin(a_)*.34),V(-np.cos(a_)*.04,.40,-np.sin(a_)*.04)],[.058,.044],[0x3A2A22],B,6))
    m=sculpt(RG,[ell((0,.07,0),(.26,.07,.26),0xFF7A2A,B,k=.02)],.05,60);m.em[:]=1;ms.append(m)
    ft=[V(np.cos(a_)*.62,0,np.sin(a_)*.62) for a_ in(.5,2.6,4.7)];ms+=[rod(RG,[p,V(0,1.42,0)],[.036,.030],W2,B,5) for p in ft]+[rod(RG,[V(0,1.42,0),V(0,.98,0)],[.010,.010],IRON,B,4)]
    n=12;q=np.arange(n)*2*np.pi/n;rg=lambda y,r_:np.c_[np.cos(q)*r_,np.full(n,y),np.sin(q)*r_];ms.append(loft(RG,[rg(.60,.08),rg(.64,.19),rg(.78,.24),rg(.92,.20),rg(.95,.225),rg(.96,.19),rg(.90,.18)],[0x2E2C34,0x3A3842,0x3A3842,0x4A4854,0x4A4854,0x8A5A2A],B,crease=30))
    s.mesh(ms,.6,dist=.6);return s.save('brazier0')
BUILD=[(palisade,(0,)),(palisade,(1,)),(palisade,(2,)),(tower,()),(tower,(2,)),(booty,()),(standard,(0,)),(standard,(1,)),(yurt,()),(brazier,())]
MEN=('bandit','robber','hunter','chief','brute','bowman','raider','goblin')
STRUNG=dict(robber='.L',hunter='.L',bowman='.R')      # у кого гнётся тетива
def one(n):
    H,Sr=load(STRUNG.get(n))
    if n=='rider': nm,rr,m,C=rider(H,Sr);a=write_model(f'{OUT}/rider.bytes',rr,m,'rider',1.75,{},.55);b=write_anims(f'{OUT}/rider.anim.bytes',rr.base,C);return n,a,b
    r,m,h,sp=globals()[n](H,Sr)
    if r is H: m=headscale(H,m,1.08);r.rs=1.
    return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(*MEN,'rider') if not L or n in L]+[ex.submit(f,*a) for f,a in BUILD if not L or f.__name__ in L or 'env' in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1300:])
