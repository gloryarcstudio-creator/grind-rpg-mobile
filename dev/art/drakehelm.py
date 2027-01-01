"""Булат: голова дракона, как на портрете. Череп, пасть и рога отлиты формулой (forge.cast), поверх уложена чешуя: каждая чешуйка отдельная пластина, острым концом назад.
helm(H) отдаёт готовую вещь, её зовёт fire.py. Посмотреть отдельно: python drakehelm.py ПАПКА (env/crown_dragon)."""
import numpy as np,forge,crowns as C
from sculpt import solid,hexc,loft
from kiln import *
from armory import VOID
from polish import GLOSS,METAL
K,Y0,P_,low=C.K,C.Y0,C.P_,C.low
EYE=(.0790,1.7700,.1300)          # середина глаза, по ней же его красит skins.py
mix_=lambda a,b,t:a*(1-t)+b*t
# горн рога: изгиб и толщина
P_H=[(.090,1.852,-.012),(.160,1.918,-.050),(.214,2.006,-.108),(.218,2.105,-.158),(.178,2.198,-.170)];R_H=[.057,.054,.044,.028,.002]
from scipy.interpolate import PchipInterpolator as Pc
t_=np.linspace(0,1,41);HC=np.stack([Pc(np.linspace(0,1,5),np.array(P_H)[:,k])(t_) for k in range(3)],1);HR=np.interp(t_,np.linspace(0,1,5),R_H)
real=lambda p:(p[0]*K,p[1]*K+Y0,p[2]*K)
# щиты черепа: на портрете темя гладкое и разбито трещинами на несколько крупных пластин
SEED=np.array([(0,1.915,-.010),(.046,1.870,.072),(.070,1.900,-.010),(0,1.846,.128),(.030,1.905,-.085),(.095,1.850,-.090)])
SEED=np.vstack([SEED,SEED[SEED[:,0]>0]*[-1,1,1]])
def crack(p):
    """борозда между щитами: 1 на дне, 0 на щите. Работает только выше глаз, ниже кожа цельная"""
    x,y,z=[np.asarray(v,float) for v in real(p)];w=.004*np.stack([np.sin(z*95+y*60),np.sin(x*80+z*70),np.sin(y*90+x*75)]);q=np.stack([x+w[0],y+w[1],z+w[2]],-1)
    d=np.full(x.shape,9.);e=np.full(x.shape,9.)
    for c in SEED: r=np.sqrt(((q-c)**2).sum(-1));e=np.where(r<d,d,np.minimum(e,r));d=np.minimum(d,r)
    return np.exp(-((e-d)/.0034)**2)*sm(1.800,1.822,y+.20*np.maximum(0,z-.10))
def hide(p):
    """алая шкура: светлее сверху, темнее в бороздах и снизу"""
    c=cloudy(0xA6221E,0x74181A,4)(p);x,y,z=real(p);g=crack(p);return c*(1-.58*g)[...,None]*(1+.12*sm(1.74,1.88,y))[...,None]
def hornpaint(p):
    """рог: у корня тёмная обмотка, дальше кость с годовыми кольцами, к концу светлее"""
    x,y,z=real(p);q=np.stack([abs(x),y,z],-1).reshape(-1,3);from scipy.spatial import cKDTree
    f=np.linspace(0,1,241);k=np.stack([np.interp(f,t_,HC[:,a]) for a in range(3)],1);t=f[cKDTree(k).query(q)[1]].reshape(np.shape(x));bone=mix(mix(rgb(0x7C5A3A),rgb(0xC9A676),sm(.24,.60,t)[...,None]),rgb(0xF0DDB4),sm(.60,.96,t)[...,None])*(1-.20*np.maximum(0,np.sin(t*95))**3*sm(.26,.32,t)*sm(.95,.80,t))[...,None]
    return mix(rgb(0x2B1E20)*(1+.22*np.sin(t*150))[...,None],bone,sm(.245,.262,t)[...,None])
def scene(m):
    m.update(red=Mat(hide,shine=.5,edge=.35,rise=lambda p:-.012*crack(p)+.008*fbm(p[0]*7,p[1]*7,p[2]*7)),jaw=Mat(cloudy(0x40363A,0x241C20,4),shine=.6,metal=False,edge=.9,rise=lambda p:.012*fbm(p[0]*7,p[1]*7,p[2]*7)),void=VOID,hot=C.bright(lambda p:mix(rgb(0x1A0A0C),rgb(0x8A2C14),sm(.42,.10,p[2])[:,None]),.12),
        bone=BONE,gold=GOLD,horn=Mat(hornpaint,shine=.5,rise=lambda p:.004*fbm(p[0]*9,p[1]*9,p[2]*9)),spike=C.hornmat(0x201618,0x3C2A28,0xEAD8B4,lambda p:abs(p[0])*1.0-p[2]*.8,.62,1.22),crest=C.hornmat(0x201618,0x6A4C3C,0xE6D2AC,lambda p:p[1],.62,1.06),nose=C.hornmat(0x3A2A26,0xB89A70,0xF6EACC,lambda p:p[1],.10,.36),chin=C.hornmat(0xB89A70,0xE0C89A,0xF6EACC,lambda p:-p[1],.52,.80))
    def s(i):
        E_,R_=i.egg,i.rod;dn=lambda c:(c[0],c[1]-.135*max(0,c[2]-.010),c[2]);Ej=lambda c,q,two=False:i.egg(dn(c),q,two);Rj=lambda a,b,ra,rb=None,two=False:i.rod(dn(a),dn(b),ra,rb,two)
        hd=blend(E_((0,1.786,-.045),(.117,.108,.146)),E_((.078,1.728,.020),(.048,.056,.088),True),.10)
        # морда: широкая, опущена, сверху спинка, спереди нос с крупными ноздрями
        mz=blend(R_((.026,1.748,.090),(.027,1.722,.196),.056,.040,True),R_((0,1.800,.070),(0,1.756,.196),.036,.026),.05);mz=blend(mz,E_((.029,1.731,.220),(.030,.028,.028),True),.045);mz=blend(mz,E_((0,1.730,.226),(.026,.024,.024)),.05)
        mz=blend(mz,low(R_((0,1.700,.236),(.044,1.699,.216),.0135,.0135),R_((-.044,1.699,.216),(0,1.700,.236),.0135,.0135),R_((.044,1.699,.216),(.078,1.702,.140),.0135,.0125,True),R_((.078,1.702,.140),(.096,1.716,.055),.0125,.0110,True)),.030)      # верхняя губа валиком
        hd=blend(hd,mz,.07)
        hd=blend(hd,R_((0,1.776,.150),(0,1.852,.030),.036,.060),.05)                                   # лобный щит
        hd=blend(hd,low(R_((.022,1.780,.178),(.064,1.804,.148),.0190,.0300,True),R_((.064,1.804,.148),(.124,1.846,.026),.0300,.0300,True)),.040);hd=blend(hd,R_((.040,1.832,.110),(.086,1.866,.010),.022,.030,True),.045)      # бровь: тяжёлый валик от переносицы к рогу
        hd=blend(hd,R_((.052,1.742,.182),(.112,1.746,.060),.0120,.0230,True),.030)                       # скула
        hd=cut(hd,E_((EYE[0]+.001,EYE[1]-.001,EYE[2]+.022),(.0405,.0215,.044),True))
        hd=blend(hd,low(R_((.046,1.7530,.176),(.078,1.7505,.150),.0045,.0060,True),R_((.078,1.7505,.150),(.112,1.7640,.090),.0060,.0045,True)),.014)      # нижнее веко
        hd=cut(hd,E_((.0385,1.7365,.2490),(.0120,.0090,.0200),True));hd=blend(hd,R_((.0240,1.7455,.2420),(.0520,1.7440,.2300),.0050,.0060,True),.012)          # ноздря под складкой
        hd=cut(hd,low(E_((0,1.668,.165),(.120,.0285,.150)),E_((0,1.640,.10),(.14,.050,.17))))
        # челюсть: воронёное железо, по верхнему краю губа, сбоку щёчная пластина
        jw=blend(Rj((.084,1.668,.020),(.046,1.634,.168),.036,.026,True),Rj((.028,1.630,.196),(0,1.630,.204),.025,.025,True),.05);jw=blend(jw,Ej((0,1.628,.095),(.072,.026,.120)),.05);jw=blend(jw,Rj((.096,1.706,.004),(.088,1.652,.004),.024,.036,True),.05);jw=blend(jw,Rj((0,1.634,.204),(0,1.600,.194),.024,.013),.04)
        jw=cut(jw,low(Ej((0,1.676,.120),(.066,.036,.110)),Rj((0,1.676,.120),(0,1.676,.32),.021,.022)))
        jw=blend(jw,low(Rj((0,1.6520,.2200),(.030,1.6530,.2080),.0070,.0075,True),Rj((.030,1.6530,.2080),(.060,1.6600,.1500),.0075,.0080,True),Rj((.060,1.6600,.1500),(.0900,1.6860,.0850),.0080,.0090,True),Rj((.0900,1.6860,.0850),(.1080,1.7240,.0400),.0090,.0080,True)),.012)
        pl=blend(Rj((.100,1.706,.002),(.095,1.650,.000),.036,.043,True),Rj((.095,1.655,.010),(.071,1.642,.092),.043,.034,True),.03);pl=np.maximum(pl,(.060/K-abs(i.p[0])))
        pl=np.maximum(pl,(K*i.p[2]-.108+.55*(K*i.p[1]+Y0-1.66))/K*.8);nk=E_((0,1.675,-.055),(.112,.096,.096))
        h=i.horn(P_H,R_H,12,True);rg=[]
        for k,w in((3,.0066),(8,.0066)): c=HC[k];d=HC[k+1]-HC[k-1];d/=np.linalg.norm(d);v=[abs(i.x)-c[0],i.y-c[1],i.z-c[2]];l=v[0]*d[0]+v[1]*d[1]+v[2]*d[2];q=np.sqrt(np.maximum(v[0]**2+v[1]**2+v[2]**2-l*l,0))-HR[k]-.001;rg.append((np.sqrt(np.maximum(abs(q)-.003,0)**2+np.maximum(abs(l)-w,0)**2)-.0035)/K*.9)
        sp=low(*[i.horn([(.106,y,z),(.106+L*.66,y+.008-.012*k,z-L*.42),(.106+L*1.02,y+.050-.034*k,z-L*1.12)],[r,r*.74,.0016],6,True) for k,(y,z,L,r) in enumerate(((1.812,-.055,.120,.026),(1.750,-.050,.108,.024),(1.690,-.045,.086,.020)))])
        cr=low(*[i.thorn((0,1.892-.080*u*u*1.25,.062-.235*u),(0,1.990-.020*u-.085*u*u*1.25,.010-.270*u),.031-.011*u) for u in np.linspace(0,1,6)],*[i.thorn((.042,1.884-.085*u*u*1.25,.022-.22*u),(.062,1.944-.012*u-.085*u*u*1.25,-.024-.250*u),.018,True) for u in(.08,.36,.64)])
        nh=i.horn([(0,1.758,.196),(0,1.800,.220),(0,1.860,.214)],[.026,.017,.0012],8);ch=i.horn([dn(c) for c in((0,1.612,.196),(0,1.572,.210),(0,1.536,.206))],[.019,.013,.0012],8)
        return [(hd,'red'),(jw,'jaw'),(pl,'jaw'),(nk,'jaw'),(E_((0,1.690,.060),(.060,.030,.085)),'hot'),(ch,'chin'),(nh,'nose'),(h,'horn'),(sp,'spike'),(cr,'crest'),(low(*rg),'gold')]
    return s
# ---------------------------------------------------------------- чешуя
TS=(0,.34,.68,1.);WS=(.74,1.,.74,.0)
def scute(p,n,d,w,l,lift,c,dome=.085,thick=True):
    """щиток: выпуклый, с остриём назад. Корень утоплен, у кромки светлее. Отдаёт точки, грани, цвет по точкам"""
    s=np.cross(n,d);D,B,E=[hexc(x) for x in c];V=[];Q=[];F_=[];A=np.linspace(-1,1,5)
    for t,g in zip(TS[:-1],WS[:-1]):
        for a in A: V.append(p+d*l*(t-.36)+s*a*w*g*.5+n*(dome*w*(1-a*a)+lift*t-(.006 if t==0 else .0015)*(1 if abs(a)>.9 or t==0 else 0)));Q.append(mix_(D,B,[.15,.75,1.][TS.index(t)])*(1-.22*abs(a)**3)*(1.06 if a==0 else 1.))
    V.append(p+d*l*.64+n*lift);Q.append(E);k=len(V)-1
    for r in(0,5):
        for a in range(4): F_+=[(r+a,r+a+1,r+a+6),(r+a,r+a+6,r+a+5)]
    for a in range(4): F_.append((10+a,11+a,k))
    if thick:          # кромка вниз, чтобы у приподнятого острия не было видно пустоты
        e=[0,5,10,k,14,9,4];b=len(V)
        for a in e: V.append(V[a]-n*(lift*[0,0,0,0,0,0,0][0]+.0035+lift*.5)-(d*l*.05 if a==k else 0));Q.append(Q[a]*.45)
        for a in range(6): F_+=[(e[a],b+a+1,b+a),(e[a],e[a+1],b+a+1)]
    return V,F_,np.array(Q)
def lay(H,ps,cols,rng):
    V_=[];F_=[];C_=[];k=0;R=[]
    for p,n,d,w,l,h in ps:
        v,f,c=scute(p,n,d,w,l,h,cols(p));v=np.array(v);f=np.array(f);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])[:20]
        if (g@n).sum()<0: f=f[:,::-1]
        V_.append(v);F_.append(f+k);C_.append(c*rng.uniform(.88,1.12));k+=len(v)
    v=np.concatenate(V_);f=np.concatenate(F_);c=np.concatenate(C_);m=solid(H,v,f,0xFFFFFF,'Head',GLOSS,48);cc=np.clip(c[m.f if len(m.f)==len(f) else f],0,1);m.cc=cc;m.fc=cc.mean(1);return m
def scales(H,b,seed=5):
    """чешуя рядами: шипастая кромка брови, щёки от мелкой к крупной, бахрома за щекой, крупные щиты на затылке. Темя, нос и губа остаются гладкими"""
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(seed);v,f=b.v,b.f;c=b.fc;t=v[f];q=t.mean(1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-12)[:,None]
    ok=(c[:,0]>2.1*c[:,1])&(c[:,0]>.10)&(c[:,2]<c[:,0]*.75)&(b.em.reshape(len(f),-1).max(1)<.05);Q=q[ok];N=n[ok];W=A[ok];T=cKDTree(Q)
    def onto(p,k=10):
        d,i=T.query(p,k=k);w=W[i]/(d+.004);m=(N[i]*w[:,None]).sum(0);m/=np.linalg.norm(m);o=(Q[i]*w[:,None]).sum(0)/w.sum();return np.array(p)+m*((o-p)@m),m
    brow=[];cheek=[];back=[]
    def put(o,p,dr,w,l,lift):
        for sd in(1,-1):
            a,m=onto(np.array(p)*[sd,1,1]);d=np.array(dr,float)*[sd,1,1];d=d-m*(d@m);d/=np.linalg.norm(d);o.append((a,m,d,w*rng.uniform(.95,1.05),l*rng.uniform(.95,1.05),lift))
    A_=np.array([(.026,1.798,.180),(.066,1.832,.146),(.104,1.858,.082),(.134,1.874,.018)]);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A_,axis=0),axis=1))];ln=lambda t:np.array([np.interp(t*L_[-1],L_,A_[:,k]) for k in range(3)])
    for k in range(7): t=(k+.35)/7;put(brow,ln(t),(.50,.50,-.66),.036+.014*t,.046+.022*t,.011+.008*t)                 # верхняя кромка: острия вверх и назад
    for k in range(6): t=(k+.80)/7;put(brow,ln(t)+[.014,-.022,.006],(.66,.26,-.66),.040+.014*t,.050+.016*t,.0035)
    for k in range(5): t=(k+.60)/6;put(brow,ln(t)+[-.018,.016,-.014],(.30,.42,-.80),.036+.012*t,.046+.014*t,.0035)        # лицо брови
    for r,(y,z0,z1,m_) in enumerate(((1.744,.130,.030,6),(1.729,.138,.020,6),(1.714,.120,.020,5))):                       # щека под глазом
        for k in range(m_): u=(k+.5*(r%2))/m_;z=z0+(z1-z0)*u;put(cheek,(.10+.02*u,y+.010*u,z),(.35,.03+.05*(1-r),-1.),.017+.014*u,.024+.020*u,.0035+.003*u)
    for y,z,w,l,dy in((1.806,.046,.040,.066,.16),(1.778,.030,.042,.074,.04),(1.750,.018,.042,.074,-.08),(1.724,.014,.038,.064,-.24)): put(back,(.124,y,z),(.85,dy,-.80),w,l,.016)      # бахрома за щекой
    for y,z,w,l,dy in((1.822,-.010,.046,.070,.10),(1.786,-.022,.048,.074,.0),(1.750,-.030,.046,.070,-.12)): put(back,(.126,y,z),(.50,dy,-.90),w,l,.012)
    for r,(z,y) in enumerate(((-.090,1.872),(-.130,1.838),(-.160,1.796),(-.172,1.752),(-.160,1.712))):                    # затылок: крупные щиты
        for x in((.0,.056,.100) if r%2 else (.028,.082)):
            if x==0: a,m=onto((0,y,z));d=np.array([0,-.75,-.66]);d-=m*(d@m);d/=np.linalg.norm(d);back.append((a,m,d,.058,.066,.006))
            else: put(back,(x,y-.010*(x>.07),z+.55*x*x/.1),(.12,-.75,-.62),.058,.066,.006)
    for z,y in((.158,1.790),(.136,1.812)): a,m=onto((0,y,z));d=np.array([0,.4,-1.]);d-=m*(d@m);d/=np.linalg.norm(d);brow.append((a,m,d,.030,.036,.004))
    o=brow+cheek+back;return [lay(H,o,lambda p:(0x581014,0xA02220,0xCC4A3C),rng)],len(o)
# зубы: x, z у корня, длина, толщина. Точёные конусы с изгибом внутрь, отдельно от литья, иначе острия выходят тупыми
UP=[(.0155,.2370,.040,.0115),(.0425,.2220,.052,.0145),(.0640,.1900,.036,.0118),(.0775,.1540,.045,.0130),(.0870,.1180,.030,.0108),(.0935,.0860,.022,.0090)]
LO=[(.0285,.2070,.050,.0135),(.0500,.1820,.032,.0108),(.0650,.1470,.038,.0115),(.0780,.1110,.026,.0095)]
def teeth(H):
    o=[]
    def fang(a,y,b,l,r,up):
        A=np.arange(8)*2*np.pi/8;R=[];out=np.array([a,0,b-.06]);out/=np.linalg.norm(out)
        for t,g in((0,1.06),(.18,1.),(.48,.74),(.78,.36),(1.,.02)): c=np.array([a,y,b])+out*(.10*l*np.sin(t*np.pi)-.10*l*t*t)+np.array([0,up*l*t,0]);R.append(np.c_[c[0]+np.cos(A)*r*g,np.full(8,c[1]),c[2]+np.sin(A)*r*g])
        if up>0: R=R[::1]
        return loft(H,R if up>0 else R[::-1],[0xB99E74,0xD9C498,0xEADCB8,0xF6ECD2] if up>0 else [0xF6ECD2,0xEADCB8,0xD9C498,0xB99E74],'Head',cap=True,crease=50)
    for sd in(1,-1):
        for a,b,l,r in UP: o.append(fang(a*sd,1.7000+np.interp(b,[.08,.15,.24],[.013,.005,.002]),b,l,r,-1))
        for a,b,l,r in LO: o.append(fang(a*.95*sd,1.6385+np.interp(b,[.10,.15,.21],[.022,.008,.001])-.135*(b-.010),b-.004,l+.004,r,1))
    return o
def varnish(b):
    """алая шкура блестит как лак: метка для шейдера (polish.GLOSS). Что светится, остаётся как было"""
    c=b.fc;y=b.v[b.f].mean(1);iron=(y[:,1]<1.735)&(y[:,2]>-.035)&(c.max(1)>.07)&(c.max(1)<.40)&(c.min(1)>.55*c.max(1));red=(c[:,0]>1.9*c[:,1])&(c[:,0]>.05)&(c[:,2]<c[:,0]*.8);e=b.em.reshape(len(b.f),-1);e=np.where(red[:,None]&(e<.012),GLOSS,np.where(iron[:,None]&(e<.012),METAL,e));b.em=e if b.em.ndim>1 else e[:,0]
def extras(H):
    """глаза: гладкие, горят целиком. Заклёпки на щёчной пластине"""
    import trimesh;o=[];ico=trimesh.creation.icosphere(subdivisions=2)
    for sd in(-1,1):
        ax=np.array([.66*sd,.26,-.70]);ax/=np.linalg.norm(ax);n=np.array([.62*sd,.06,.62]);n-=ax*(n@ax);n/=np.linalg.norm(n);u=np.cross(n,ax);v=ico.vertices;w=v*[.0335,.0185,.018];w[:,1]*=np.where(v[:,1]*u[1]>0,.62,.92);p=np.array(EYE)*[sd,1,1]+w[:,:1]*ax+w[:,1:2]*u+w[:,2:]*n
        t=np.hypot(v[:,0]*.8,v[:,1]*1.0)[:,None];t=np.clip((t-.18)/.62,0,1);c=np.clip(hexc(0xFFF9C8)*(1-t)**1.5+hexc(0xFFB41C)*(1-(1-t)**1.5)*(1-t**3)+hexc(0xFF5A08)*(1-(1-t)**1.5)*t**3,0,1);m=solid(H,p,ico.faces,0xFFFFFF,'Head',EYE_EM,60);m.cc=c[m.f if len(m.f)==len(ico.faces) else ico.faces];m.fc=m.cc.mean(1);o.append(m)
        for x,y,z in((.1365,1.702,.004),(.1095,1.642,.076)):
            s_=trimesh.creation.icosphere(subdivisions=1);o.append(solid(H,s_.vertices*[.0055,.0080,.0080]+[x*sd,y,z],s_.faces,0xC8A050,'Head',5/255,60))
    return o+teeth(H)
EYE_EM=1.
def helm(H,tris=10500):
    m={};g=scene(m);b=forge.cast(H,'Head',lambda p:g(C.In(p)),m,(np.eye(3)*K,np.array([0,Y0,0])),P_((-.27,1.50,-.26)),P_((.27,2.22,.30)),tris,.0135,.03,relief=('red',),up=(0,1,0));s,n=scales(H,b);varnish(b);helm.log=(len(b.f),n,sum(len(x.f) for x in s));return [b]+s+extras(H)
if __name__=='__main__':
    import sys,os,props,gear
    from make_heroes import hrig,human
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T;H=hrig(human()[1]);print(gear.static(helm(H),'crown_dragon'),helm.log)
