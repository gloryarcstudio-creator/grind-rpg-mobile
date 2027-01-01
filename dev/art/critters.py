"""Мелкие звери ближних земель, отлитые по формулам: ёж, глухарь и три жука (shells.py, own.py и shelled.py зовут их отсюда).
Ёж и глухарь начерчены в метрах; у ежа иголки полосатые, у глухаря перья лежат рядами, у жуков панцирь выложен плитами."""
from fauna import *
from whelps import talon,plume,paw,leaf,scl
from fur import pelt,WARM,COOL,EVEN
from sculpt import M,wrow
from functools import partial
from wyrm import ramp
def fuse(L):
    """много одинаковых деталек (точки, грани, цвета, нормали) в одну сетку"""
    v=[];f=[];c=[];n=[];k=0
    for a,b,q,m in L: v.append(a);f.append(np.asarray(b)+k);c.append(q);n.append(m);k+=len(a)
    v,f,c,n=(np.vstack(x) for x in(v,f,c,n));return v,f,c,n
def quills(r,L,bone,cols,U=(0,.26,.47,.60,.80),W=(.84,1.08,1.02,.86,.54),n=3):
    """полосатые иголки: L = [(корень, куда, длина, толщина, изгиб назад, оттенок)]"""
    C=np.array([rgb(x) for x in cols],float);o=[]
    for p,d,l,w,b,t in L:
        d=unit(d);x=unit(np.cross(d,(0,1,.31)));y=np.cross(x,d);v=[];nn=[];cc=[]
        for i,(u,k) in enumerate(zip(U,W)):
            c=p+d*l*u+b*u*u
            for j in range(n): a=(j+.5*(i%2))*2*np.pi/n;q=x*np.cos(a)+y*np.sin(a);v.append(c+q*w*k);nn.append(q);cc.append(np.clip(C[i]*t,0,1))
        v.append(p+d*l+b);nn.append(d);cc.append(np.clip(C[-1]*t,0,1));f=[];m=len(U)
        for i in range(m-1):
            for j in range(n): a=i*n+j;e=i*n+(j+1)%n;s=0 if i%2==0 else 1;f+=([[a,a+n,e],[e,a+n,e+n]] if s==0 else [[a,a+n,e+n],[a,e+n,e]])
        for j in range(n): f.append([(m-1)*n+j,m*n,(m-1)*n+(j+1)%n])
        v=np.array(v);f=np.array(f);nn=np.array(nn);g=np.cross(v[f[0][1]]-v[f[0][0]],v[f[0][2]]-v[f[0][0]])
        if g@nn[f[0][0]]<0: f=f[:,::-1]
        o.append((v,f,np.array(cc),nn))
    v,f,c,nn=fuse(o);m=M(v,f,c[f].mean(1),wrow(r,len(v),bone),None,60,nn[f],c[f]);m.calm=0.;m.cast=True;return m
# ================================================================ ёж
def hedgehog(r):
    """острая мордочка вверх, чёрный мокрый нос, уши-ложки, лапки с коготками, на иголках осенние листья и гриб"""
    FA,LT,DK=rc(0xD2A878),rc(0xFAEACB),rc(0x5A3C2C);EC=(.066,.330,.338);ER=(.034,.036,.030);y0=lambda z:.262-.05*(z-.36);L=[]
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.292,.235),(.146,.134,.135));d=blend(d,egg(q,(.082,.250,.285),(.070,.062,.072)),.05);d=blend(d,horn(q,[(0,.282,.30),(0,.272,.38),(0,.272,.44),(0,.286,.492)],[.082,.056,.040,.024],10),.045);d=blend(d,egg(q,(.024,.262,.425),(.030,.026,.040)),.018)
        d=np.maximum(d,np.where(z>.315,y0(z)-2.4*np.maximum(0,.372-z)-y,-1.));d=np.maximum(d,-egg(q,EC,ER));no=blend(egg(q,(0,.292,.505),(.031,.025,.025)),egg(q,(.013,.288,.512),(.014,.013,.015)),.010);no=np.maximum(no,-egg(q,(.0145,.286,.527),(.0062,.0052,.010)))
        lp=horn(q,[(0,.247,.462),(.018,.244,.452),(.034,.246,.420),(.046,.252,.380),(.054,.262,.345)],[.0036,.0042,.0042,.0040,.001],9)
        return [(d,'fu'),(no,'no'),(lp,'lp')]
    def fc(p_):
        q=X_(p_);x,y,z=q;s=streak(p_,60,16)-.5;c=mix(rc(0xDDB888),LT,np.clip(.30+.5*s+.9*sm(.31,.24,y),0,1)[:,None]);m=sm(.014,-.010,rod(q,(.088,.350,.270),(.010,.300,.480),.036,.020)+.022*s);c=mix(c,rc(0x7A4E34)*(1+.5*s)[:,None],(.92*m)[:,None]);return mix(c,rc(0x2A1A16),sm(ER[0]*1.35,ER[0]*1.05,ball(q,EC,0))[:,None]*.9)
    m=dict(fu=hairy(fc,.45,.0045,60,18),no=Mat(0x1D1618,shine=.9,edge=.5),lp=Mat(0x3A211C,shine=.4))
    L.append(('=Head',piece(r,'Head',f,m,(-.17,.17,.12),(.17,.45,.55),2300,.0058)))
    def j(p_):
        q=X_(p_);x,y,z=q;d=horn(q,[(0,.258,.30),(0,.246,.38),(0,.240,.445)],[.068,.046,.021],9);d=np.maximum(d,y-y0(z)+.008);to=horn(q,[(0,.246,.34),(0,.249,.40),(0,.246,.438)],[.020,.017,.008],7);return [(d,'fu'),(to,'to')]
    L.append(('=Maw',piece(r,'Maw',j,dict(fu=hairy(lambda p_:LT*(.86+.4*(streak(p_,60,18)-.5))[:,None],.4,.004,60,18),to=Mat(0xE07A78,shine=.6)),(-.09,.17,.24),(.09,.28,.48),320,.0056)))
    # уши-ложки
    A,T=V3(.108,.372,.205),V3(.150,.462,.176)
    def e(p_):
        x,y,z=p_;ax=N_(T-A);n=N_(V3(.35,-.10,1.));n=N_(n-ax*(n@ax));sd=np.cross(ax,n);q=[p_[i]-F(((A+T)/2)[i]) for i in range(3)];D=lambda v:sum(q[i]*F(v[i]) for i in range(3));u,v,w=D(ax),D(sd),D(n);o=egg((u,v,w),(0,0,0),(.056,.050,.026));cup=egg((u,v,w),(.002,0,.022),(.042,.037,.024));ed=np.maximum(o,-cup);i_=np.maximum(egg((u,v,w),(.002,0,.014),(.041,.036,.018)),-egg((u,v,w),(.002,0,.026),(.044,.039,.022)));return [(ed,'fu'),(i_,'pk')]
    L.append(('Head',piece(r,'Head',e,dict(fu=hairy(lambda p_:mix(DK*1.1,FA,np.clip(streak(p_,60,20)*1.2,0,1)[:,None]),.6,.004,60,20),pk=Mat(0xE2A48C,edge=.2)),(.04,.32,.13),(.22,.51,.25),420,.0056)))
    for n,z,b in(('LegF',.15,0),('LegB',-.16,1)):
        P=[(.112,.185,z-.01),(.128,.120,z-.015*b),(.134,.060,z+.012)];L.append((n,limb(r,n+'L',P,[.056,.046,.034],hairy(lambda p_:mix(rc(0xB98858),rc(0x7A5438),np.clip(sm(.13,.05,p_[1])+.8*(streak((p_[0],p_[2],p_[1]),50,16)-.5),0,1)[:,None]),.45,.004,50,18),190,cell=.0070)));L.append((n,paw(r,n+'L',(.136,.030,z+.020),.12,lambda p_:mix(rc(0x6A4636),rc(0x4A3028),fbm(p_[0]*40,p_[1]*40,p_[2]*40,2)[:,None]),.037,.044,0xE9D9BC,250)))
    # на иголках застряли листья и гриб
    lf=lambda a,b:(lambda q:mix(rgb(a),rgb(b),np.clip(noise(q[0]*26,q[1]*26,q[2]*26)*1.4-.2,0,1)[:,None]))
    def lv(q): return [(leaf(q,(.075,.560,-.02),(.62,.18,-.72),(.35,1,.05),.17,.058),'a'),(leaf(q,(-.150,.500,-.150),(-.55,.05,-.85),(-.75,.8,-.2),.155,.052),'b'),(leaf(q,(-.045,.578,.030),(-.80,.22,.42),(-.1,1,.1),.13,.046),'c')]
    L.append(('=',piece(r,'Body',lv,dict(a=Mat(lf(0xE0641E,0xF4A52E),shine=.3,edge=.8),b=Mat(lf(0xC03A1C,0xE8782A),shine=.3,edge=.8),c=Mat(lf(0xE8A02A,0xF7D45A),shine=.3,edge=.8)),(-.30,.42,-.33),(.24,.66,.14),760,.0062)))
    def mu(q):
        c=V3(.030,.600,-.150);x,y,z=[q[i]-F(c[i]) for i in range(3)];ca=np.maximum(egg((x,y,z),(0,0,0),(.066,.050,.066)),-y-.004);ca=np.maximum(ca,-egg((x,y,z),(0,-.012,0),(.052,.020,.052)));st=horn((x,y,z),[(0,-.070,.004),(0,-.030,0),(0,.010,0)],[.020,.015,.017],6);do=low(*[egg((x,y,z),(.066*s*np.cos(a)*.97,.050*c_*.97,.066*s*np.sin(a)*.97),(.012,.0075,.012)) for a,s,c_ in((.3,.55,.84),(2.2,.62,.79),(4.2,.50,.87),(1.3,.90,.44),(3.2,.88,.47),(5.3,.90,.44),(0.,0.,1.))]);return [(ca,'ca'),(st,'st'),(do,'do')]
    L.append(('=',piece(r,'Body',mu,dict(ca=Mat(cloudy(0xD8382A,0xA82420,20),shine=.6,edge=.5),st=Mat(0xF3E7CE),do=Mat(0xFFF6E4)),(-.06,.51,-.24),(.12,.67,-.06),420,.0052)))
    R_=pour([i for _,i in L]);O=R_+[mirror(r,m_,b+'R' if b!='Head' else 'Head') for (b,_),m_ in zip(L,R_) if b[0]!='=']
    import plumage as P_;from fur import fleece,twin,fuzz;rng=np.random.default_rng(12)
    mug(((0,.292,.505),(.036,.029,.034)),(EC,(.035,.037,.034)),[(0,.246,.466),(.018,.243,.455),(.034,.245,.421),(.046,.251,.381),(.054,.260,.345)],.060,fc)          # мордочка в нарисованном меху (версия 378)
    import trimesh;hm=trimesh.Trimesh(R_[0].v,R_[0].f,process=False);MC=np.array([0,.292,.235])
    bw=[]          # брови мягкими прядками
    for i in range(6): u=i/5;p=np.array([.030+.062*u,.369+.014*np.sin(np.pi*u)-.004*u,.364-.048*u*u-.008*u]);h_=hm.ray.intersects_location([MC],[P_.unit(p-MC)])[0];l_=np.linalg.norm(h_-MC,axis=1);p=MC+P_.unit(p-MC)*min(np.linalg.norm(p-MC),(l_.max() if len(l_) else 9)+.003);bw.append(fleece(p,P_.unit([.35+.5*u,.62,.75-.4*u]),P_.unit([.9,.10-.35*u,-.30]),.038-.010*u,.0135,.30,rgb(0x553626).astype(float)*rng.uniform(.92,1.1),EVEN,(.80,1.,1.2),sink=.0,even=.4,tip=.3))
    bw=P_.bunch(r,'Head',bw);O+=[bw,twin(bw,r,'Head')]
    for n,z,b in(('LegF',.15,0),('LegB',-.16,1)):          # лапы в шерсти
        Q=[]
        for j,(y,R0,l) in enumerate(((.082,.036,.040),(.106,.041,.046),(.132,.046,.052),(.160,.052,.058))):
            t=(.185-y)/.125;ce=np.array([.112+.022*t,y,z-.01+(.022*t if not b else .022*t-.008)])
            for i in range(9+j): a=2*np.pi*(i+.5*(j%2))/(9+j);u=np.array([np.cos(a),0,np.sin(a)]);Q.append(fleece(ce+u*R0,u,np.array([u[0]*.15,-1.,u[2]*.15])+rng.normal(size=3)*.07,l*rng.uniform(.9,1.12),l*.56,.12,rgb(0xC79A68).astype(float)*(.80+.07*j)*rng.uniform(.94,1.06),WARM,(.80,1.,1.12),sink=.02,even=.5,tip=.25))
        g=P_.bunch(r,n+'L',Q);O+=[g,twin(g,r,n+'R')]
    return O,R_[0]
def spikes_of(r):
    """шуба из иголок: по спирали на спине и чёлкой на лбу"""
    rng=np.random.default_rng(7);N=500;B_=[];H_=[]
    for i in range(N):
        y=1-2*(i+.5)/N;a=i*2.39996;w=np.sqrt(1-y*y);q=np.array([w*np.cos(a),y,w*np.sin(a)])
        if y<-.16-.25*(q[2]<-.6) or q[2]>.92-.24*(1-max(y,0))**1.5: continue
        p=np.array([q[0]*.226,.28+q[1]*.206,-.03+q[2]*.279]);d=unit(q*[1,1,.8]+np.array([0,.12,-.72]))+rng.normal(0,.075,3);l=.128+.034*max(y,0)+rng.uniform(-.016,.022)-.022*max(q[2],0);B_.append((p,d,l,.0098,np.array([0,-.10,-.16])*l,rng.uniform(.86,1.12)))
    for t,n in((40,8),(22,10),(4,11),(-14,11),(-32,10)):
        for i in range(n): a=np.radians((i-(n-1)/2)*(17+.12*(30-t)));e=np.radians(t);u=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]);p=np.array([0,.285,.235])+u*[.137,.127,.127];l=.088-.0007*t+rng.uniform(-.008,.01);H_.append((p,unit(u+np.array([0,.12,-.95]))+rng.normal(0,.05,3),l,.0100,np.array([0,-.08,-.12])*l,rng.uniform(.88,1.12)))
    C=(0x2A1C18,0x5E4030,0xEBD3A4,0x4A3226,0xA87E54,0xFFF4D8);return [quills(r,B_,'Body',C),quills(r,H_,'Head',C)]
def ruff(r,head):
    """мех на щеках и загривке прячет стык головы с шубой"""
    from fur import fuzz
    return fuzz(r,head,(0,.28,.46),.068,.34,.26,.40,lambda p,n:p[2]<.285 and n[2]<.60 and p[1]<.395 and abs(p[0])>.05,WARM,3,size=lambda p:.80+.4*float(np.clip((.34-p[1])/.14,0,1)),fall=(0,-.35,-.45),tint=lambda p,q:rgb(0xF0D8AE).astype(float)*(.90+.5*np.clip(.32-p[1],0,.2)),k=(.86,1.,1.10))
# ================================================================ глухарь
def grouse(r):
    """голова с крючком клюва, алая бровь в бугорках, борода, лапы в перьях до пальцев"""
    L=[];EC=(.052,.803,.266);ER=(.031,.031,.026)
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.795,.232),(.068,.068,.082));d=blend(d,egg(q,(.030,.776,.278),(.034,.032,.040)),.025);d=blend(d,horn(q,[(0,.76,.215),(0,.70,.205),(0,.66,.20)],[.060,.064,.070],6),.03);d=np.maximum(d,.690-y);d=np.maximum(d,-egg(q,EC,ER))
        return [(d,'sk')]
    def skc(p_):
        x,y,z=X_(p_);s=scl(x*1.2+z*.3,y-z*.5,62.);n=fbm(p_[0]*44,p_[1]*44,p_[2]*44,2);c=mix(rc(0x141C26),rc(0x3B5468),np.clip(.15+.75*s+.6*(n-.5),0,1)[:,None]);c=mix(c,rc(0x1F6E68)*(.6+.7*s)[:,None],(.55*sm(.76,.70,y))[:,None]);return mix(c,rc(0x0C1016),(sm(ER[0]*1.5,ER[0]*1.05,ball((x,y,z),EC,0))*.8)[:,None])
    L.append(('=Head',piece(r,'Head',f,dict(sk=Mat(skc,shine=.35,edge=.6,rise=lambda p_:.0035*scl(np.abs(p_[0])*1.2+p_[2]*.3,p_[1]-p_[2]*.5,62.)),br=Mat(cloudy(0xF0402A,0xB81E1A,40),shine=.5,edge=.6)),(-.09,.67,.13),(.09,.88,.34),1500,.0040)))
    BK=ramp((0xFFF8E2,0xEBDCB4,0xB79A6C,0x6A5640))
    def bk(q):
        up=horn(q,[(0,.796,.292),(0,.800,.322),(0,.786,.352),(0,.758,.374),(0,.742,.374)],[.0290,.0265,.0205,.0100,.0012],12);up=np.maximum(up,-(ball(X_(q),(.017,.800,.322),.0048)));lo=horn(q,[(0,.768,.288),(0,.760,.322),(0,.752,.352)],[.0200,.0150,.0030],8);return [(up+.0014*g_(np.abs(q[0])-.012,.002),'bk'),(lo,'b2')]
    L.append(('=',piece(r,'Head',bk,dict(bk=Mat(lambda q:BK(np.clip(.05+(.815-q[1])/.085,0,1)),shine=.6,edge=.5),b2=Mat(0xB79A6C,shine=.5)),(-.04,.725,.26),(.04,.84,.39),380,.0036)))
    # борода и перья на лбу
    # лапа: пух на голени, гребешки на пальцах
    P=[(.080,.350,0),(.086,.230,-.012),(.086,.120,-.006),(.086,.066,.0)];L.append(('Leg',limb(r,'LegL',P,[.074,.052,.036,.028],hairy(lambda p_:mix(rc(0x6A5A48),rc(0xD8C8A8),np.clip(.35+1.6*(streak((p_[0],p_[2],p_[1]),60,20)-.5)+.8*sm(.25,.08,p_[1]),0,1)[:,None]),.55,.007,60,20),300,cell=.0058)))
    L.append(('Leg',talon(r,'LegL',(.086,.020,.012),.098,0x8A7656,0x2A221E,.060,tris=420,cell=.0046)))
    R_=pour([i for _,i in L]);import plumage as P_;from fur import WARM,EVEN,fleece,twin;rng=np.random.default_rng(4);Q=[]
    for j,(y,R0) in enumerate(((.078,.030),(.112,.035),(.148,.041),(.186,.047),(.226,.053),(.268,.060),(.312,.068))):
        n_=8+j
        for i in range(n_): a=2*np.pi*(i+.5*(j%2))/n_;u=np.array([np.cos(a),0,np.sin(a)]);Q.append(fleece(np.array([.086,y,-.004])+u*R0,u,np.array([u[0]*.14,-1.,u[2]*.14])+rng.normal(size=3)*.05,(.058+.004*j)*rng.uniform(.92,1.1),.030+.002*j,.12,rgb(0xD8C8A8).astype(float)*(1-.06*j)*rng.uniform(.93,1.06),WARM,(.78,1.,1.12),sink=.02,even=.5,tip=.3))
    for x,z,d,l in((0,.268,(0,-1.,.22),.115),(.018,.262,(.10,-1.,.18),.098),(-.018,.262,(-.10,-1.,.18),.098),(.034,.248,(.20,-1.,.10),.080),(-.034,.248,(-.20,-1.,.10),.080),(.008,.276,(.03,-1.,.35),.080),(-.008,.276,(-.03,-1.,.35),.080)): R_.append(P_.bunch(r,'Head',[P_.blade(np.array((x,.748,z+.022)),P_.unit(np.array([x*8,.15,1.])),np.array(d),l,.017,rgb(0x2C4254).astype(float),COOL,edge=rgb(0x5A86A0).astype(float),seed=int(l*9999),back=.8,bend=.22)]))          # борода
    def hd(p): return rgb(0x3A566C).astype(float)*(1.+.14*np.sin(p[1]*95+p[2]*60)),COOL
    def ok(p,n): x=abs(p[0]);return ((p[1]-EC[1])**2+(p[2]-EC[2])**2)**.5>.041 and not(p[2]>.288 and x<.040) and p[1]>.715
    R_.append(P_.rows(r,'Head',R_[0],(0,.790,.225),(0,.10,1),(0,1,0),(168,154,140,126,113,100,88,76,65,55,45,36),.030,.62,hd,rad=.074,ok=ok,tip=.2,lift=.10,gap=.74,seed=8))          # голова в мелких перьях
    import trimesh;hm=trimesh.Trimesh(R_[0].v,R_[0].f,process=False);MC=np.array([0,.790,.225])
    for s in(-1,1):          # алая бровь: два ряда коротких перьев дугой над глазом
        A=[]
        for j,(rr,n_,l) in enumerate(((.0335,8,.027),(.0395,7,.025))):
            for i in range(n_):
                a=np.radians(36+112*(i+.5*j)/(n_-1+.5*j));u=P_.unit(np.array([s*.0560,EC[1]+np.sin(a)*rr,EC[2]+np.cos(a)*rr*1.10])-MC);h_=hm.ray.intersects_location([MC],[u])[0]
                if not len(h_): continue
                p=h_[np.linalg.norm(h_-MC,axis=1).argmax()]+u*.002
                if abs(p[0])<.041: continue
                A.append(fleece(p,P_.unit(u+[s*.5,0,0]),P_.unit([-s*.35*np.sin(a),np.sin(a)*.55+.25,np.cos(a)*.5-.55]),l,l*.66,.16,rgb(0xD62A1C if (i+j)%3 else 0xE84630).astype(float),EVEN,(.72,1.,1.18),sink=.0,even=.4,tip=.3))
        R_.append(P_.bunch(r,'Head',A))
    lg=P_.bunch(r,'LegL',Q);rt=twin(lg,r,'LegR');rt.calm=0.;rt.cast=True
    return R_[:len(L)]+[mirror(r,m_,'LegR') for (b,_),m_ in zip(L,R_) if b[0]!='=']+R_[len(L):]+[lg,rt],R_[0]
def grouseplumes(r,b):
    """грудь зелёная с отливом, шея сизая, спина бурая в крапинку, на боках белые пестрины"""
    ed=lambda x:rgb(x).astype(float)
    def col(q,b_,u,c_):
        if b_=='Neck1': return ed(0x2C4152)*(1.+.25*np.sin(q[1]*70))
        g=np.clip((q[2]-.10)/.07,0,1)*np.clip((.60-q[1])/.05,0,1);t=np.clip((q[1]-.36)/.16,0,1);a=ed(0x27323E)*(1-t)+ed(0x5A4334)*t;return a*(1-g)+ed(0x17776A)*g
    import plumage as P;from fur import WARM,fleece          # с версии 378 перья лежат ровными рядами, см. plumage.rows
    bd=lambda p:(col(p,'Body',None,None)*1.06,COOL if p[2]>.02 else WARM);nk=lambda p:(ed(0x35506A)*(1.06+.22*np.sin(p[1]*70)),COOL);hd=lambda p:(ed(0x2E4458)*(1.+.10*np.sin(p[1]*90)),COOL)
    o=[P.rows(r,'Body',b,(0,.43,-.03),(0,.30,1),(0,1,0),(172,162,151,140,129,118,107,96,85,74,63,52,41,30,19,9),.088,.58,bd,rad=.19,ok=lambda p,n:p[2]>-.30 and p[1]<.598-.3*max(0,p[2]-.06) ,tip=.15,lift=.11,gap=.74,seed=3),
       P.rows(r,'Neck1',b,(0,.600,.170),(0,1,.16),(0,0,1),(158,147,135,120,106,92,78,65,53,42,32,23,15),.060,.56,nk,rad=.10,ok=lambda p,n:p[1]>.47,tip=.25,lift=.12,gap=.72,seed=5),
       P.rows(r,'Neck1',b,(0,.545,.175),(0,1,.16),(0,0,1),(114,97),.062,.56,lambda p:(nk(p)[0]*.96+ed(0x1E8A7C)*.16,COOL),rad=.105,tip=.2,lift=.14,gap=.72,seed=6)]
    return o
def grousewings(r,feather):
    """крыло сложено: три ряда кроющих с палевой каймой, белое пятно на плече, длинные маховые; хвост веером с мраморной перевязью"""
    o=[];ed=lambda x:rgb(x).astype(float)
    for s,bn in((1,'WingL'),(-1,'WingR')):
        def at(z,t,out=0.): k=np.sqrt(max(.05,1-((z+.03)/.30)**2));a=np.radians(t);n=unit(np.array([s*np.cos(a)/.19,np.sin(a)/.17,0]));return np.array([s*(.176+out)*k*np.cos(a),.430+(.160+out)*k*np.sin(a),z]),n
        sh=sculpt_(r,s,bn);o.append(sh)
        for k in range(8): p,n=at(-.13-.012*k,58-13.5*k,.022-.0015*k);o.append(feather(r,p,(0,-.06-.045*k,-1),tuple(n),.285-.012*k,.036,[0x2E2019,0x4A3426,0x2E2019,0x6E523C,0x2E2019,0xC4A078],bn,seg=5,prof=[.8,1,1.02,1,.9,.45]))
        import plumage as P;from fur import WARM,fleece;B_=[];rng=np.random.default_rng(6+s)          # кроющие сложенного крыла: шесть рядов от маховых к плечу, на плече белое пятно
        for j,(z,m_,c_,L_,ou) in enumerate(((-.150,7,0x5E3E2A,.125,.026),(-.095,8,0x7A5236,.115,.032),(-.040,9,0x8C6040,.105,.036),(.012,9,0xA0714A,.095,.038),(.062,8,0x8C6040,.085,.037),(.108,7,0x7A5236,.075,.032),(.145,5,0x6A4630,.062,.022))):
            for k in range(m_):
                an=66-(112/(m_-1))*(k+.5*(j%2))+rng.normal()*2;p,n=at(z+rng.normal()*.003,an,ou);w_=j==5 and -12<an<44;cc=ed(0xF2ECDE) if w_ else ed(c_)*rng.uniform(.92,1.10);B_.append(fleece(p,n,np.array([0,-.16-.05*k*.8,-1.])+rng.normal(size=3)*.04,L_*rng.uniform(.94,1.08),L_*.56,.09,cc,WARM,(.76,1.,1.20),sink=.02,even=.5,tip=.12))
        o.append(P.bunch(r,bn,B_))
    for row,(N_f,L0,W_,y_) in enumerate(((15,.44,.054,0.),(11,.20,.050,.014))):
        for i in range(N_f):
            a=(i-(N_f-1)/2)*(168./(N_f-1));q=EU_(-38,0,0)*EU_(0,0,-a);d=q.apply([0,1,0]);n=q.apply([0,0,1]);l=L0-.0011*(a/12)**2-(.018 if i%2 else 0);C=[0x141A22,0x1C2630,0x2A3844,0xF2ECDC,0x26323E,0x1A222C,0xD8D0BC] if row==0 else [0x1A2028,0x2C3642,0x3C4A58,0xE4DCCA];o.append(feather(r,np.array([0,.45+y_,-.185])+n*(.006 if i%2 else 0.)-n*.0016*abs(i-(N_f-1)/2),tuple(d),tuple(n),l,W_,C,'TailF',seg=6 if row==0 else 3,prof=[.42,.72,.96,1.08,1.10,1.0,.55] if row==0 else [.5,.95,1.1,.6]))
    return o
from scipy.spatial.transform import Rotation as Rot_
EU_=lambda x=0,y=0,z=0:Rot_.from_euler('yxz',[y,x,z],degrees=True)
def sculpt_(r,s,bn):
    from own import sculpt,ell
    return sculpt(r,[ell((s*.145,.445,-.03),(.045,.115,.20),0x4A3226,bn,EU_(12),k=.02)],.02,140)
# ================================================================ жуки: чертёж в метрах, крупные, поэтому льются без увеличения
def big(H,bone,f,m,lo,hi,tris,cell=.0135,colour=.05,**k):
    colossi.JOBS.append(((H,bone,f,m,(np.eye(3),np.zeros(3)),np.array(lo,float),np.array(hi,float),tris,cell,colour),dict(dict(bury=.03,even=.88,tone=.22,ao=.85),**k)));return len(colossi.JOBS)-1
class Cells:
    """ячейки по ближайшей точке: край e — до середины шва, i — номер ячейки"""
    def __init__(s,P): s.P=np.array(P,F)
    def __call__(s,p):
        n=len(p[0]) if np.ndim(p[0])==1 else np.shape(p[0]);a=np.full(np.shape(p[0]),9.,F);b=a.copy();i=np.zeros(np.shape(p[0]),np.int32)
        for k,c in enumerate(s.P): d=np.sqrt((p[0]-c[0])**2+(p[1]-c[1])**2+(p[2]-c[2])**2);w=d<a;b=np.where(w,a,np.minimum(b,d));i=np.where(w,k,i);a=np.where(w,d,a)
        return (b-a)*.5,i
def wingdome(p,W=.40,H=.34,Z0=.20,Z1=-.66,y0=.42):
    """купол надкрылий: в плане скруглённый прямоугольник"""
    x,y,z=p;t=np.abs(z-(Z0+Z1)/2)/((Z0-Z1)/2);k=np.sqrt((x/W)**2+((y-y0)/H)**2+t**2.6);return (k-1)*.36
def shadow(m,f):
    """материал с поправкой яркости f(p)"""
    g=m.color;m.color=lambda p,g=g:K_tint(g,p)*f(p)[:,None];return m
from kiln import tint as K_tint
def limbset(r,mats,k,rough,spines=3,front=True,ridge=0.):
    """шесть ног: бедро в щитках, шарнир, голень с шипами, лапка из члеников с двумя крючками"""
    L=[]
    for i,z in enumerate((.30,.02,-.28)):
        a=r.pos[r.i(f'Up{i}.L')];b=r.pos[r.i(f'Lo{i}.L')];f_=V3(.72,.02,z+(.20,0,-.24)[i]);d=f_-b;fw=V3(0,0,(.8,.15,-.8)[i]);P=[a-V3(.05,0,0),a*.62+b*.38+V3(0,.055,0),a*.25+b*.75+V3(0,.050,0),b]
        def up(q,P=P,b=b):
            t=np.clip((q[0]-F(P[0][0]))/F(P[3][0]-P[0][0]),0,1);e=horn(q,[tuple(x) for x in P],[.052*k,.084*k,.078*k,.050*k],10)-rough*(fbm(q[0]*14,q[1]*14,q[2]*14,2)-.5)-(lambda c:ridge*(1-(c-np.floor(c)))**.7*sm(.0,.10,c-np.floor(c)))(t*3.6+.15)+ridge*.5;return [(e,'le'),(ball(q,tuple(b+V3(0,.016,0)),.056*k),'jo')]
        lo=np.min(P,0)-.10*k-.01;hi=np.max(P,0)+.10*k+.01;L.append((f'Up{i}',big(r,f'Up{i}.L',up,mats,lo,hi,330,.0125)))
        if not front and i==0: continue
        Q=[b,b+d*.35+V3(.045,.015,0),b+d*.68+V3(.032,0,0),f_+V3(0,.035,0)]
        def low_(q,b=b,d=d,f_=f_,fw=fw,Q=Q):
            e=horn(q,[tuple(x) for x in Q],[.042*k,.062*k,.048*k,.030*k],10)-rough*.7*(fbm(q[0]*16,q[1]*16,q[2]*16,2)-.5);tt=np.clip((b[1]-q[1])/F(b[1]-f_[1]),0,1)*3.4;e=e-ridge*(1-(tt-np.floor(tt)))**.7*sm(.0,.10,tt-np.floor(tt))+ridge*.5;sp=[]
            for g in range(spines): p=b+d*(.26+.19*g)+V3(.055,.01,0);n=N_(V3(.8,.42-.25*g,0)+fw*.35);sp.append(horn(q,[tuple(p-n*.03),tuple(p+n*.055),tuple(p+n*.135+V3(0,-.018,0))],[.032*k,.022*k,.0012],6))
            for g in(-.5,.6): sp.append(horn(q,[tuple(f_+V3(-.01,.030,0)),tuple(f_+V3(.05,.026,0)+fw*.05+V3(0,0,g*.06)),tuple(f_+V3(.088,-.014,0)+fw*.07+V3(0,0,g*.12))],[.024*k,.018*k,.0012],6))
            return [(e,'le'),(low(*sp),'cl')]
        lo=np.min(Q+[f_+V3(-.03,-.03,-.10)],0)-.07;hi=np.max(Q+[f_+V3(.10,.05,.10)],0)+.10;L.append((f'Lo{i}',big(r,f'Lo{i}.L',low_,mats,lo,hi,400,.0120)))
    return L
def feel(q,a=(.10,.43,.66),fan=3,w=.024,l=.075):
    """усики коленом, на конце веер пластинок"""
    p=V3(*a);k=p+V3(.15,.07,.05);e=k+V3(.03,.07,.17);st=low(horn(q,[tuple(p),tuple((p+k)/2+V3(0,.025,0)),tuple(k)],[.016,.017,.015],6),horn(q,[tuple(k),tuple((k+e)/2),tuple(e)],[.015,.014,.014],6),ball(q,tuple(k),.020));fa=[]
    for g in range(fan): u=(g-(fan-1)/2)*.46;t=e+V3(.060*np.cos(u),.046*np.sin(u)+.012,l);fa.append(horn(q,[tuple(e),tuple((e+t)/2),tuple(t)],[.010,w*.8,w],6))
    return st,low(*fa)
def shut(r,L):
    """отлить и отразить: кость без стороны получает правую пару"""
    R_=pour([i for _,i in L]);o=list(R_)
    for (b,_),m in zip(L,R_):
        if b[0]=='=': continue
        o.append(mirror(r,m,'ShellR' if b=='Shell' else b if b in('Head','Maw','Body') else b+'.R'))
    return o
def under(r,col,seg,W=(.36,.24,.48),n=3,base=-.60,w0=.215,step=.07,mat=None):
    """мягкое тело под панцирем и кольца брюшка сзади"""
    from own import sculpt,ell
    return sculpt(r,[ell((0,.42,-.20),W,col,'Body',k=.05),ell((0,.42,.22),(.30,.19,.22),col,'Body',k=.05)],.045,360,noise=0.,crease=60)
def stagbeetle(r):
    """жук-олень: спина из сланцевых плит, в щелях мох, сверху янтарь; челюсти ветвистые, как рога"""
    from shelled import elyt
    g=np.random.default_rng(41);am=glowgem(0xD8720A,0xFFB52E,0xFFF0A8,.70);SP=[]
    for row in range(6):
        m=4 if row<4 else 3
        for c in range(m): SP.append(elyt(1,((.10,.36,.62,.90) if m==4 else (.14,.50,.86))[c]+.05*(row%2)-.02+g.uniform(-.03,.03),min(.97,.08+.170*row+g.uniform(-.02,.02))))
    C1=Cells(SP);hh=g.uniform(-.010,.012,len(SP)).astype(F);tt=g.uniform(.84,1.16,len(SP)).astype(F);tilt=g.normal(0,.10,(len(SP),3)).astype(F);tilt[:,2]-=.16
    def stone(p,C,H_,T_,h=.036,w=.020):
        e,i=C(p);c=C.P;s=T_[i][...,0]*(p[0]-c[i][...,0])+T_[i][...,1]*(p[1]-c[i][...,1])+T_[i][...,2]*(p[2]-c[i][...,2]);return h*sm(.002,w,e)+(H_[i]+s)*sm(.002,.014,e)+.010*(fbm(p[0]*15,p[1]*15,p[2]*15,3)-.5),e,i
    def slate(C,T): return shadow(rockmat(0x566782,0x3E4B62,0x8194B0,None,4,tilt=.2,lichen=.35),lambda p:(lambda e,i:T[i]*(.62+.38*sm(.0,.018,e)+.30*g_(e-.016,.007)))(*C(p)))
    mo=mossmat();ro=Mat(cloudy(0x2A3240,0x1B212C,8),shine=.1);iv=Mat(lambda p:mix(rgb(0xC9B894),rgb(0xFFF6DE),fbm(p[0]*22,p[1]*22,p[2]*22,2)[:,None]),shine=.5,edge=.5)
    CR=[(.22,.06,.21,.050),(.36,.10,.15,.038),(.64,.06,.17,.043),(.80,.09,.11,.030),(.50,.60,.14,.036),(.18,.64,.12,.030),(.40,.95,.10,.028)];cr=[]
    for q,p,l,w in CR: x=elyt(1,p,q,.012);d=N_(elyt(1,p,q,.2)-x);cr.append((x-d*.03,x+N_(d+V3(.20,.1,-.30))*l,w))
    L=[]
    def sh(q,y=0.):
        if y: q=(q[0],q[1]-F(y),q[2])
        d=wingdome(q);h,e,i=stone(q,C1,hh,tilt);d=d-h+.012;return np.maximum(smax(d,.008-q[0],.014),.350-q[1])
    def f(q): return [(sh(q),'ro'),(moss(lambda y:sh(q,y),q,3,.55,.032),'mo'),(low(crystals(q,cr)),'am')]
    L.append(('Shell',big(r,'ShellL',f,dict(ro=slate(C1,tt),mo=mo,am=am),(-.01,.32,-.74),(.50,.98,.28),3000,.0125)))
    # спинка: щит из девяти плит с воротником и двумя рогами
    S2=[V3(x,y,z) for x,y,z in((0,.66,.30),(0,.66,.12),(.17,.60,.37),(-.17,.60,.37),(.20,.61,.18),(-.20,.61,.18),(.33,.47,.30),(-.33,.47,.30),(.34,.48,.12),(-.34,.48,.12),(0,.55,.45))];C2=Cells(S2);h2=g.uniform(-.006,.010,11).astype(F);t2=g.uniform(.88,1.14,11).astype(F);tl2=g.normal(0,.07,(11,3)).astype(F)
    def f(q):
        d=egg(q,(0,.42,.225),(.350,.222,.235));h,e,i=stone(q,C2,h2,tl2,.030);d=np.maximum(d-h+.010,.345-q[1]);x=X_(q);rim=horn(x,[(0,.600,.435),(.13,.580,.425),(.24,.510,.395),(.315,.410,.350)],[.024,.026,.026,.020],10)-.006*np.abs(np.sin(np.arctan2(x[0],q[1]-.4)*12));sp=horn(x,[(.27,.47,.34),(.385,.51,.46),(.40,.555,.585),(.335,.615,.675)],[.060,.048,.030,.0015],10);return [(d,'ro'),(rim,'ri'),(sp-.003*np.sin(q[2]*110)*sm(.60,.45,q[2]),'iv'),(low(crystals(q,[((0,.60,.10),(0,.785,.03),.040),((0,.60,.25),(0,.80,.17),.044),((0,.56,.37),(0,.715,.32),.036)])),'am')]
    ivs=Mat(lambda p:mix(rgb(0x4A586E),mix(rgb(0xD9C8A2),rgb(0xFFFAEA),sm(.56,.66,p[2])[:,None]),sm(.40,.54,p[2])[:,None]),shine=.5,edge=.6);L.append(('=',big(r,'Body',f,dict(ro=slate(C2,t2),ri=Mat(cloudy(0x8394AE,0x55647E,12),shine=.4,edge=.9),iv=ivs,am=am),(-.47,.32,-.05),(.47,.83,.72),2300,.0125)))
    # голова: надбровья уступом, янтарные глаза, усики веером
    def f(q):
        x=X_(q);d=blend(egg(x,(0,.40,.55),(.210,.125,.155)),egg(x,(0,.36,.69),(.135,.066,.085)),.05);d=blend(d,box(x,(.085,.480,.600),(.075,.022,.070),.018),.03)-.008*(fbm(q[0]*18,q[1]*18,q[2]*18,2)-.5);li=box(x,(.150,.478,.640),(.070,.020,.050),.016);d=low(d,li);d=np.maximum(d,-egg(x,(.186,.420,.640),(.056,.052,.054)));ey=egg(x,(.176,.417,.630),(.056,.053,.056));fr=low(*[box(x,(cx,cy,cz),(sx,.016,.036),.013) for cx,cy,cz,sx in((.050,.470,.690,.052),(.048,.520,.600,.050),(.050,.440,.740,.036))]);d=low(d,fr);st,fa=feel(x);return [(d,'ro'),(ey,'am'),(st,'dk'),(fa,'or')]
    L.append(('=',big(r,'Head',f,dict(ro=shadow(rockmat(0x566782,0x3E4B62,0x8194B0,None,7,tilt=.2,lichen=.2),lambda p:.9+0*p[0]),am=am,dk=Mat(0x39465A,shine=.4),**{'or':Mat(cloudy(0xC98A3A,0x8E5A22,20),shine=.4,edge=.6)}),(-.36,.24,.36),(.36,.60,1.0),1900,.0110)))
    # челюсти
    def f(q):
        x=X_(q);P=[(.09,.355,.68),(.235,.350,.84),(.330,.385,1.02),(.295,.430,1.20),(.150,.465,1.325)];d=horn(x,P,[.068,.074,.064,.044,.0022],14)-.004*np.sin(q[2]*75)*sm(1.16,1.0,q[2]);b=[horn(x,a,R_,7) for a,R_ in(([(.315,.392,1.01),(.235,.405,1.055),(.155,.402,1.075)],[.046,.030,.0015]),([(.310,.418,1.13),(.245,.432,1.170),(.180,.438,1.180)],[.036,.024,.0015]),([(.225,.355,.83),(.160,.352,.885),(.100,.358,.915)],[.046,.030,.0015]),([(.325,.395,1.05),(.395,.412,1.110),(.440,.440,1.185)],[.038,.026,.0015]))];return [(low(d,*b),'iv')]
    def jc(p):
        x,y,z=X_(p);C=np.array([.315,.40,1.0]);t=sm(.72,1.16,z)*.75;t=np.maximum(t,sm(.03,.10,np.minimum(ball((x,y,z),(.315,.392,1.03),0)-.06,np.where(x<.29,.2,.0)))*.9*(z<1.2));e=np.minimum.reduce([ball((x,y,z),c,0) for c in((.150,.465,1.325),(.155,.402,1.075),(.180,.438,1.180),(.100,.358,.915),(.440,.440,1.185))]);t=np.maximum(t*.55,sm(.20,.02,e));n=fbm(p[0]*20,p[1]*20,p[2]*20,2);return mix(mix(rgb(0x44526A),rgb(0x8A97AC),sm(.0,.5,t+.3*(n-.5))[:,None]),rgb(0xFFF3D6),sm(.42,.95,t+.2*(n-.5))[:,None])
    L.append(('=',big(r,'Maw',f,dict(iv=Mat(jc,shine=.45,edge=.8)),(-.49,.25,.58),(.49,.54,1.36),1500,.0120)))
    L+=limbset(r,dict(le=shadow(rockmat(0x566782,0x3E4B62,0x8194B0,None,9,tilt=.3,lichen=.3),lambda p:.96+0*p[0]),jo=Mat(cloudy(0x8394AE,0x5A6880,14),shine=.4,edge=.8),cl=iv),.98,.022,3,True,.020)
    return shut(r,L)+[under(r,0x232A36,None)]
BASALT=lambda sd,k=1.:shadow(rockmat(0x2E3352,0x1D2038,0x555E8A,None,sd,tilt=.1,lichen=0.),lambda p:k+0*p[0])
def comb(W,H,n,seed=5):
    """n почти равных ячеек на правом надкрылье: точки купола, разогнанные друг от друга"""
    g=np.random.default_rng(seed);a=g.uniform(0,np.pi*.62,9000);z=g.uniform(-.655,.195,9000);t=np.abs(z+.23)/.43;w=np.sqrt(np.maximum(1-t**2.6,0));P=np.stack([W*w*np.sin(a),.42+H*w*np.cos(a),z],1);P=P[(P[:,1]>.33)&(P[:,0]>.004)]
    k=[]                 # густота точек выравнивается отсевом
    from scipy.spatial import cKDTree
    d=cKDTree(P).query(P,12)[0][:,-1];P=P[g.random(len(P))<np.clip((d/np.quantile(d,.9))**2,0,1)];C=P[g.choice(len(P),n,False)]
    for _ in range(60): i=cKDTree(C).query(P)[1];C=np.array([P[i==j].mean(0) if (i==j).any() else C[j] for j in range(n)])
    t=np.abs(C[:,2]+.23)/.43;k=np.sqrt((C[:,0]/W)**2+((C[:,1]-.42)/H)**2+t**2.6);return C/1.+(C-[0,.42,-.23])*(1/k-1)[:,None]
def rhino(r):
    """жук-носорог: базальтовые столбы сотами, под ними лава, на загривке глыбы, рог клещами с раскалёнными кольцами"""
    from shelled import elyt
    g=np.random.default_rng(42);la=lavamat();S=.066;W_,H_=.43,.41
    CB=Cells(comb(W_,H_,46));hh=g.uniform(0,1,46).astype(F)
    def col_(q): e,i=CB(q);return e,hh[i]
    def f(q):
        d=wingdome(q,W_,H_)+.010;e,h=col_(q);top=np.minimum(.022+.036*h,(e-.0085)*2.1)+.006*(fbm(q[0]*17,q[1]*17,q[2]*17,2)-.5);sh=np.maximum(smax(d-top,.008-q[0],.012),.350-q[1]);l=np.maximum(np.maximum(d+.004,.004-q[0]),.352-q[1]);return [(sh,'ro'),(l,'la')]
    ba=BASALT(4);ba=shadow(ba,lambda p:(lambda e,h:(1.0+.62*h)*(.84+.60*g_(e-.022,.009)))(*col_(p)))
    L=[('Shell',big(r,'ShellL',f,dict(ro=ba,la=la),(-.01,.32,-.72),(.53,.95,.26),3300,.0120))]
    # загривок: глыбы вокруг горячей середины, большой рог и два малых
    RK=[Rock(c,h,s_,E(*a)) for c,h,s_,a in(((0,.585,.27),(.21,.175,.215),3,(-14,0,0)),((.215,.500,.22),(.165,.180,.200),5,(0,10,-24)),((-.215,.500,.22),(.165,.180,.200),6,(0,-10,24)),((.17,.455,.395),(.150,.125,.110),8,(12,24,-10)),((-.17,.455,.395),(.150,.125,.110),9,(12,-24,10)),((0,.700,.30),(.125,.100,.130),11,(-18,0,0)))]
    HP=[(0,.69,.33),(0,.845,.53),(0,.935,.79),(0,.915,1.05),(0,.835,1.255)];HR_=[.125,.100,.074,.050,.0020]
    def f(q):
        x=X_(q);ro=low(*[R_(q) for R_ in RK]);la_=np.maximum(egg(q,(0,.49,.24),(.315,.215,.215)),.33-q[1]);h=horn(q,HP,HR_,16);tw=q[2]*1.-q[1]*.25;h=h-.0075*np.maximum(np.sin(tw*62),0)*sm(.36,.50,q[2])*sm(1.12,.95,q[2]);b=low(horn(x,[(.02,.905,.78),(.105,.905,.885),(.125,.875,.985)],[.044,.032,.0015],7),horn(x,[(.20,.60,.33),(.315,.715,.43),(.315,.815,.545)],[.070,.050,.0015],8))
        gl=low(*[np.maximum(horn(q,HP,[a+.0052 for a in HR_],16),np.abs(tw-t)-.0085) for t in(.452,.553,.654)]);return [(ro,'ro'),(la_,'la'),(low(h,b),'ho'),(gl,'la2')]
    HC=ramp((0x23263F,0x343A5E,0x6A4F4A,0xC68A52,0xFFE6B4))
    def hc(p):
        x=np.abs(p[0]);t=np.maximum(sm(.45,1.25,p[2]),sm(.75,1.0,p[2])*sm(.05,.12,x));t=np.maximum(t,sm(.62,.80,p[1])*(x>.24)*1.);return HC(np.clip(t+.18*(fbm(p[0]*20,p[1]*20,p[2]*20,2)-.5),0,1))
    L.append(('=',big(r,'Body',f,dict(ro=BASALT(5,1.12),la=la,la2=la,ho=Mat(hc,shine=.4,edge=.8)),(-.42,.30,-.02),(.42,1.02,1.28),3600,.0130)))
    # голова: малый рог навстречу большому
    def f(q):
        x=X_(q);d=blend(egg(x,(0,.405,.55),(.205,.130,.155)),egg(x,(0,.36,.69),(.130,.065,.085)),.05);d=blend(d,box(x,(.095,.500,.585),(.075,.030,.080),.020),.02);d=blend(d,box(x,(0,.480,.680),(.050,.030,.060),.018),.03)-.012*(fbm(q[0]*14,q[1]*14,q[2]*14,2)-.5);d=np.maximum(d,-egg(x,(.178,.432,.622),(.054,.050,.052)));ey=egg(x,(.168,.428,.614),(.054,.051,.052));h=horn(q,[(0,.45,.65),(0,.545,.85),(0,.675,1.00),(0,.815,1.055)],[.084,.066,.046,.0018],12);h=h-.006*np.maximum(np.sin((q[1]+q[2])*60),0)*sm(.72,.60,q[1]);st,fa=feel(x,(.13,.40,.66));mo=egg(x,(0,.340,.745),(.058,.018,.030));return [(d,'ro'),(ey,'ey'),(h,'ho'),(st,'dk'),(fa,'em'),(mo,'la')]
    HC2=lambda p:HC(np.clip(sm(.50,.82,p[1])+.18*(fbm(p[0]*20,p[1]*20,p[2]*20,2)-.5),0,1));em=Mat(0xFF9A2E);em.lit=.8
    L.append(('=',big(r,'Head',f,dict(ro=BASALT(7,1.1),ey=glowgem(0xE05A08,0xFFC23A,0xFFF4B8,.85),ho=Mat(HC2,shine=.4,edge=.8),dk=Mat(0x23263F,shine=.4),em=em,la=la),(-.40,.24,.36),(.40,.86,1.10),2300,.0115)))
    def f(q): x=X_(q);return [(horn(x,[(.075,.335,.68),(.150,.325,.80),(.130,.330,.885),(.075,.335,.925)],[.050,.042,.026,.0015],10),'ho')]
    L.append(('=',big(r,'Maw',f,dict(ho=Mat(lambda p:HC(np.clip(sm(.72,.93,p[2]),0,1)),shine=.4,edge=.8)),(-.21,.26,.62),(.21,.40,.95),520,.0110)))
    jo=lavamat();L+=limbset(r,dict(le=BASALT(9,1.15),jo=jo,cl=Mat(cloudy(0xF0C890,0xB87A48,20),shine=.5,edge=.6)),1.14,.030,3,True,.024)
    return shut(r,L)+[under(r,0x191A30,None,(.36,.25,.48))]
def sexton(r):
    """жук-могильщик: чёрный лак с рыжими перевязями, на спинке череп с огнём в глазницах, передние лапы лопатами"""
    from shelled import elyt
    LQ=lambda k=1.:Mat(lambda p:mix(rgb(0x1B1A24),rgb(0x46445E),fbm(p[0]*7,p[1]*7,p[2]*7,2)[:,None])*k,shine=.9,edge=.7);OR=Mat(lambda p:mix(rgb(0xF59A34),rgb(0xD0601A),np.clip(1.5*fbm(p[0]*9,p[1]*9,p[2]*9,2)-.3,0,1)[:,None]),shine=.8,edge=.5);W_,H_,Z1=.385,.33,-.60
    zig=lambda a:.060*(1-2*np.abs(np.mod(a*1.62,1.)-.5)*2)
    def sh(q,o=0.):
        a=np.arctan2(np.maximum(q[0],0),q[1]-F(.43));st=np.abs(np.sin(a*13.));d=wingdome(q,W_,H_,.20,Z1-.06,.43)-.004*st+.004;d=smax(smax(d-o,.007-q[0]-o*0,.012),F(-.500)-q[2],.030);return np.maximum(d,.355-q[1]),a
    def f(q):
        d,a=sh(q);s=q[2]-zig(a);b=np.minimum(np.abs(s-F(.030))-.062,np.abs(s+F(.265))-.056);b=np.maximum(b,-(q[0]-.030))
        return [(d,'lq'),(np.maximum(np.maximum(d-.0075,b*.8),-(d+.02)),'or')]
    L=[('Shell',big(r,'ShellL',f,{'lq':LQ(),'or':OR},(-.01,.33,-.56),(.46,.85,.28),3400,.0115))]
    # брюшко: четыре кольца, рыжие через одно
    def f(q):
        o=[[],[]]
        for i in range(5): z=-.44-.090*i;w=.300-.047*i;y=.440-.026*i;d=np.sqrt((q[0]/w)**2+((q[1]-y)/(w*.82))**2+((q[2]-z)/.070)**2);o[i%2].append((d-1)*.062)
        return [(low(*o[0],horn(q,[(0,.345,-.80),(0,.32,-.87),(0,.31,-.93)],[.075,.045,.004],6)),'lq'),(low(*o[1]),'or')]
    L.append(('=',big(r,'Body',f,{'lq':LQ(1.1),'or':OR},(-.33,.16,-.95),(.33,.72,-.36),1000,.0140)))
    # спинка и череп
    T=E(-34,0,0).as_matrix().astype(F);C0=V3(0,.545,.275);SO=soul_([(.088,.110,.150)])
    def loc(q): v=[q[i]-F(C0[i]) for i in range(3)];return [sum(v[j]*T[j,i] for j in range(3)) for i in range(3)]
    def f(q):
        pn=egg(q,(0,.42,.235),(.340,.180,.215));rim=horn(X_(q),[(0,.520,.425),(.15,.505,.405),(.27,.455,.350),(.325,.400,.260),(.325,.390,.140)],[.020,.021,.021,.020,.014],12);pn=np.maximum(pn,.33-q[1])
        l=loc(q);x=(np.abs(l[0]),l[1],l[2]);s=egg(x,(0,.092,-.030),(.212,.160,.200));s=blend(s,egg(x,(0,.060,.130),(.125,.085,.105)),.05);s=blend(s,egg(x,(.128,.052,.095),(.062,.032,.070)),.03);s=blend(s,horn(x,[(.018,.168,.158),(.085,.186,.150),(.155,.150,.105)],[.018,.026,.016],8),.020)
        s=np.maximum(s,-egg(x,(.088,.112,.178),(.062,.056,.075)));s=np.maximum(s,-np.maximum(egg(x,(.017,.050,.240),(.020,.034,.040)),x[1]*0-1));s=groove(s,l[0],l[2],[(.02,-.20),(.05,-.12),(.03,-.05),(.075,.01),(.06,.06)],.006,.012);s=groove(s,l[0],l[2],[(-.11,-.14),(-.08,-.07),(-.12,-.02)],.005,.010)
        te=low(*[rod(l,((i-2.5)*.036,.020,.222-abs(i-2.5)*.012),((i-2.5)*.038,-.034,.236-abs(i-2.5)*.013),.0185,.0135) for i in range(6)]);fl=low(*[horn(x,[(.088,.108,.120),(.090,.120,.160),(.096,.165,.190),(.098,.215,.190)],[.030,.030,.017,.001],8)]);return [(low(pn,rim),'lq'),(s,'bo'),(te,'to'),(fl,'so')]
    BO=bone_();bo=shadow(BO,lambda p:(lambda l:1-.72*sm(.058,.030,np.sqrt((np.abs(l[0])-.088)**2+(l[1]-.112)**2))*sm(.05,.12,l[2]))(loc(p)))
    L.append(('=',big(r,'Body',f,dict(lq=LQ(1.05),bo=bo,to=Mat(cloudy(0xF6E9C6,0xCDB182,40),shine=.5,edge=.5),so=SO),(-.40,.30,-.02),(.40,.90,.62),3000,.0110)))
    # голова: рыжее темя, серпы челюстей
    def f(q):
        x=X_(q);d=blend(egg(x,(0,.40,.55),(.190,.120,.150)),egg(x,(0,.36,.685),(.120,.066,.090)),.04);d=np.maximum(d,-egg(x,(.166,.425,.620),(.050,.047,.050)));ey=egg(x,(.157,.421,.614),(.050,.048,.049));t=np.maximum(np.maximum(d-.007,np.hypot(q[0]/1.1,q[2]-.585)-.075),.43-q[1]);st,fa=feel(x,(.11,.44,.64),4);return [(d,'lq'),(ey,'ey'),(t,'or'),(st,'dk'),(fa,'or')]
    L.append(('=',big(r,'Head',f,{'lq':LQ(1.1),'or':OR,'ey':glowgem(0x1E9A5A,0x7CFFA0,0xE8FFE8,.8),'dk':Mat(0x23222C,shine=.6)},(-.36,.26,.36),(.36,.60,1.0),1700,.0105)))
    def f(q): x=X_(q);return [(low(horn(x,[(.070,.345,.68),(.180,.338,.79),(.165,.350,.92),(.045,.362,.995)],[.048,.047,.034,.0015],12),horn(x,[(.165,.345,.86),(.110,.345,.885),(.070,.345,.895)],[.030,.018,.0015],6)),'ja')]
    L.append(('=',big(r,'Maw',f,dict(ja=Mat(lambda p:mix(rgb(0x3A384A),rgb(0xE4DCE6),sm(.74,.97,p[2])[:,None]),shine=.7,edge=.8)),(-.25,.27,.62),(.25,.42,1.02),560,.0105)))
    K0=dict(le=LQ(1.15),jo=Mat(cloudy(0x9A5526,0x5A3018,16),shine=.5,edge=.7),cl=Mat(cloudy(0xC8BCB6,0x857A7E,20),shine=.5,edge=.6));L+=limbset(r,K0,1.0,.0,3,False,.014)
    # лопаты: широкая гнутая пластина с четырьмя зубцами и налипшей землёй
    b=r.pos[r.i('Lo0.L')];f0=V3(.62,.06,.66);d_=f0-b;y=N_((.55,.50,.62));z=N_(d_);x=N_(np.cross(y,z));y=np.cross(z,x)
    def f(q):
        v=[q[i]-F(b[i]) for i in range(3)];D=lambda a:sum(v[i]*F(a[i]) for i in range(3));u,h,w=D(x),D(y),D(z);le=np.linalg.norm(d_);arm=rod((u,h,w),(0,0,0),(0,0,le*.45),.056,.060);k=np.clip((w/le-.35)/.65,0,1);wd=.075+.075*np.sin(np.pi*np.clip(k*.75+.10,0,1));h2=h+1.6*u*u-.010;pl=np.maximum(np.maximum(np.abs(h2)-.030-.016*(1-(u/.15)**2),np.abs(u)-wd),np.abs(w-le*.72)-le*.36);pl=smax(pl,np.abs(u)-wd,.03);ri=horn((u,h2,w),[(0,.030,le*.30),(0,.052,le*.60),(0,.036,le*.98)],[.030,.034,.016],7)
        te=low(*[horn((u,h,w),[((g-1.5)*.066,-1.6*((g-1.5)*.066)**2+.006,le*.98),((g-1.5)*.074,-1.6*((g-1.5)*.074)**2+.010,le*1.12),((g-1.5)*.080,-.020-1.6*((g-1.5)*.08)**2,le*(1.30-.03*abs(g-1.5)*2))],[.034,.028,.002],7) for g in range(4)]);so=egg((u,h2,w),(.01,.026,le*.90),(.115,.034,.080))-.034*(fbm(q[0]*20,q[1]*20,q[2]*20,3)-.5);return [(low(arm,pl,ri),'le'),(te,'cl'),(so,'so')]
    L.append(('Lo0',big(r,'Lo0.L',f,dict(le=LQ(1.5),cl=Mat(cloudy(0xE4DACE,0xA89C96,20),shine=.5,edge=.6),so=Mat(cloudy(0x5E4838,0x38281F,26),shine=.05,edge=.5)),(.34,-.06,.24),(.86,.62,.96),1000,.0125)))
    return shut(r,L)+[under(r,0x201E28,None,(.33,.22,.44))]
from gravelord import groove,bone as bone_
def soul_(at): m=Mat(lambda p:mix(rgb(0x2FC870),rgb(0xD8FFE0),np.clip(noise(p[0]*22,p[1]*22,p[2]*22)*1.3-.2,0,1)[:,None]));m.lit=.92;return m
