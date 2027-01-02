"""Перья на голове совы (версия 377): лицевой диск в пушистой бахроме, вокруг него венчик мелких перьев, белые брови и перьевые «ушки» из отдельных острых перьев.
Раньше ободок был литым жгутом, а брови и уши литыми рогами. Чертёж совёнка, большие совы передают shift."""
import numpy as np,trimesh
from sculpt import M,wrow
from kiln import rgb
from fur import fleece,COOL,WARM,EVEN,hue
unit=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
MID=np.array([0,.470,.030])          # середина головы
RIM=np.array([(.004,.548,.184),(.030,.569,.180),(.074,.583,.166),(.120,.573,.142),(.157,.540,.116),(.174,.490,.100),(.168,.436,.104),(.138,.393,.120),(.090,.366,.136),(.040,.362,.150),(.004,.370,.156)])
BROW=np.array([(.014,.545,.190),(.040,.575,.184),(.078,.600,.164),(.118,.617,.134),(.158,.634,.096),(.196,.656,.058)])
def along(P,u):
    """точка и направление на ломаной, u от 0 до 1"""
    from scipy.interpolate import PchipInterpolator as I
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];l/=l[-1];f=[I(l,P[:,i]) for i in range(3)];u=np.clip(u,0,1);return np.array([g(u) for g in f]),unit([g(u,1) for g in f])
def blade(p,n,d,L,W,c,t,bend=.16,k=(.66,.96,1.14),edge=None,seed=0,back=.55,nick=1.,grad=None):
    """длинное острое перо: стержень, два крыла с зазубринами, лёгкий изгиб; видно с обеих сторон"""
    rng=np.random.default_rng(seed);d=unit(d-n*(d@n));x=np.cross(n,d);c=np.asarray(c,float);ed=c if edge is None else np.asarray(edge,float);v=[];C=[];N=[];f=[];U=(0,.16,.34,.52,.68,.82);R_=(.42,.86,1.,.90,.70,.42)
    for i,(u,w) in enumerate(zip(U,R_)):
        m=p+d*L*u+n*L*bend*u*u;z=k[0]+(k[2]-k[0])*u
        for s in(-1,0,1):
            g=(1-.20*nick*rng.random()*(i>1))*w;e=d*L*(.075*nick*(1+rng.random()) if s and i>1 else 0);v.append(m+x*W*g*s+e-n*W*.22*abs(s));g_=c if grad is None else np.array([np.interp(u+.10*abs(s),np.linspace(0,1,len(grad)),[k_[a] for k_ in grad]) for a in range(3)]);C.append(hue(g_ if grad is not None else c*.35+ed*.65 if s and i>1 else c,z*(1.06 if s==0 else .97),t));N.append(unit(n*1.3+x*s*.55))
    v.append(p+d*L*1.06+n*L*bend*1.1);C.append(hue(ed if grad is None else np.asarray(grad[-1],float),k[2]*1.04,t));N.append(unit(n+d*.4))
    for i in range(5):
        for j in(0,1): a=3*i+j;f+=[[a,a+3,a+4],[a,a+4,a+1]]
    f+=[[15,18,16],[16,18,17]];q=f[0]
    if np.cross(v[q[1]]-v[q[0]],v[q[2]]-v[q[0]])@n<0: f=[a[::-1] for a in f]
    b=len(v);h=f+[[a+b for a in t_[::-1]] for t_ in f];v=v+[a-n*.0004 for a in v];C=C+[a*back for a in C];N=N+[-a for a in N]
    return v,h,[c]*len(h),[[N[a] for a in q] for q in h],[[C[a] for a in q] for q in h]
def bunch(r,bone,Q):
    """отдельные перья одной сеткой"""
    v,f,c,n,cc,z=[],[],[],[],[],0
    for o in Q: v+=list(o[0]);f+=[[a+z for a in t] for t in o[1]];c+=o[2];n+=o[3];cc+=o[4];z+=len(o[0])
    m=M(v,f,c,wrow(r,len(v),bone),None,80,np.array(n),np.clip(np.array(cc),0,1));m.calm=0.;m.cast=True;return m
def puffed(m,d):
    """та же сетка, чуть надутая: на ней лежит платок поверх перьев"""
    from copy import copy;from fur import normals
    o=copy(m);o.v=m.v+normals(m.v,m.f)*d;return o
def face(r,skin,k,shift=(0,0,0),seed=1,ears=True):
    """skin: готовая голова (сетки), k: lv перо, dp тёмное, cr диск, edge кайма, brow цвет бровей, tone. Возвращает сетки обеих сторон"""
    sh=np.array(shift,float);t=trimesh.util.concatenate([trimesh.Trimesh(m.v,m.f,process=False) for m in skin]);rng=np.random.default_rng(seed);E=lambda q:rgb(k[q]).astype(float) if isinstance(k[q],int) else np.asarray(k[q],float);lv,dp,cr,ed,bw=(E(q) for q in('lv','dp','cr','edge','brow'));T=COOL if k.get('cool',True) else WARM;TC=WARM if cr[0]>=cr[2] else COOL;Q=[];j=lambda a=.08:1+rng.uniform(-a,a)
    def sit(p,up=0.):
        """ближайшее место на шкуре по лучу от середины головы"""
        u=unit(p-MID);h,_,_=t.ray.intersects_location([MID+sh],[u]);l=np.linalg.norm(h-MID-sh,axis=1);l=l[l<.26];return MID+u*((l.max() if len(l) else np.linalg.norm(p-MID))+up),u
    DC=np.array([.084,.470,.13])
    def ring(n,inset,L,W,lift,go,col,tip,span=(0,1),up=.001,tone=T,sz=lambda u:1.,k_=(.86,1.,1.10)):
        for i in range(n):
            u=span[0]+(span[1]-span[0])*(i+.5+rng.uniform(-.18,.18))/n;g,tn=along(RIM,u);o=g-DC;o[2]=0;o=unit(o);p,nn=sit(g-o*inset,up);nn=unit(nn+[0,0,.55]);d=tn*go[0]+o*go[1]+np.array([0,0,-1.])*go[2]+rng.normal(size=3)*.09;l=L*sz(u)*j(.14)
            Q.append(fleece(p,nn,unit(d),l,W*l*j(),lift*j(.2),col(u)*j(.05),tone,k_,sink=.03,even=.35,tip=tip))
    # венчик: задний ряд длиннее и темнее, передний короче, за ними бахрома диска
    ring(26,-.004,.054,.40,.20,(.80,.62,.50),lambda u:lv*.80+dp*.20,.55,k.get('span',(0,1)),k_=(.72,.96,1.10));ring(28,.005,.044,.42,.22,(.95,.34,.22),lambda u:lv*1.02,.5,k.get('span',(0,1)),up=.003,k_=(.74,1.,1.16))
    if k.get('fringe',True): ring(30,.016,.034,.36,.16,(.20,1.,.42),lambda u:cr*(.97+.05*np.sin(u*40)),.5,(.36,1.),up=.006,tone=TC,sz=lambda u:.72+.36*np.sin(np.pi*np.clip((u-.05)/.95,0,1)),k_=(.94,1.,1.05))
    # переносица: пушок от клюва вверх и в стороны
    for y,n,L in() if k.get('bridge',True) is False else((.505,3,.036),(.525,3,.042),(.545,4,.046),(.562,3,.040)):
        for i in range(n): x=.002+(i+.35)*(.010+.10*(y-.505));p,nn=sit(np.array([x,y,.18]),.002);Q.append(fleece(p,unit(nn+[0,0,.4]),unit([x*11,1.,-.25]+rng.normal(size=3)*.06),L*j(.12),L*.36,.18,cr*j(.04),TC,(.92,1.,1.06),sink=.03,even=.35,tip=.5))
    if k.get('brows',True) is False: BR=()
    else: BR=((.012,.080,.30,9,.16),(.002,.076,.05,11,.0),(-.007,.054,-.14,8,.0))
    # брови: белые у клюва, к виску уходят в цвет оперения
    for row,(dy,L,tilt,n,a) in enumerate(BR):
        for i in range(n):
            u=.02+.80*(i+.3*(row%2))/n;g,tn=along(BROW,u);p,nn=sit(g+[0,dy,0],.006+.004*(row==1));p=p*(1-max(0,u-.55))+(g+[0,dy,0])*max(0,u-.55);w=np.clip((u-.30-k.get('snow',0.)*(row>0))/.60+a*(.5 if row or not k.get('snow') else 2.),0,1);c=bw*(1-w)+(lv*.45+ed*.55)*w
            Q.append(fleece(p,unit(nn+[0,.25,.45]),unit(tn+[0,tilt,0]+rng.normal(size=3)*.05),L*k.get('brow_',1.)*(.72+.5*u)*j(.1),L*k.get('brow_',1.)*.27,.20,c*j(.04),T if w>.5 else TC,(.84,1.,1.08),sink=.03,even=.3,tip=.65))
    o=[bunch(r,'Head',Q)]
    if ears:
        A=[]
        for q,d,L,W,c,n in EARS: A.append(blade(np.array(q),unit(n),np.array(d,float),L,W,lv*(1-c)+dp*c,T,edge=ed*.55+lv*.45,seed=int(L*9999),back=.86))
        o.append(bunch(r,'Head',A))
    for m in o: m.v=m.v+sh
    from fur import twin
    for m in list(o): w=twin(m,r,'Head');w.calm=0.;w.cast=True;o.append(w)
    return o
# ушко: корень, куда растёт, длина, ширина, доля тёмного, куда смотрит лицом. Два больших пера внахлёст, у корня короткие
EARS=[((.104,.592,.064),(.50,1.,-.30),.168,.034,.22,(-.30,.25,1.)),((.120,.586,.070),(.78,.86,-.34),.150,.032,.30,(-.34,.35,1.)),((.090,.596,.080),(.34,1.,-.22),.104,.027,.05,(-.25,.3,1.)),((.132,.578,.076),(1.0,.62,-.36),.116,.027,.10,(-.32,.5,1.)),((.108,.592,.090),(.62,.86,-.16),.090,.026,.0,(-.3,.4,1.)),((.112,.588,.052),(.56,1.,-.40),.158,.032,.30,(1.,-.2,.40)),((.126,.580,.054),(.84,.84,-.42),.136,.030,.38,(1.,-.5,.35)),((.100,.592,.066),(.42,1.,-.30),.110,.026,.12,(1.,-.1,.5))]
def cowlick(r,skin,at,L,W,c,light,seed=3,tone=WARM,lean=.5,depth=.11,wide=.050):
    """вихор на макушке детёныша: мягкие клоки рядами от лба к затылку, растрёпаны и клонятся набок (версия 377). Раньше литая чёлка смотрелась короной"""
    rng=np.random.default_rng(seed);Q=[];c=np.asarray(c,float);light=np.asarray(light,float);t=trimesh.Trimesh(skin.v,skin.f,process=False)
    for j,v in enumerate(np.linspace(0,1,6)):
        n=(2,3,4,4,3,2)[j];w=wide*(.45,.8,1.,1.,.8,.5)[j];h=L*(.62,.86,1.,.96,.80,.62)[j]
        for i in range(n):
            x=w*((i+.5)/n-.5)*2+rng.normal()*w*.10;z=at[2]-depth*v+rng.normal()*.004;l,_,k=t.ray.intersects_location([[x,at[1]+.5,z]],[[0,-1.,0]])
            if not len(l): continue
            o=l[:,1].argmax();p=l[o];s=x/wide;d=unit([s*.55+lean*.45+rng.normal()*.22,1.,-.35-.75*v+rng.normal()*.12]);nn=unit([-lean*.25,.35-.2*v,1.]);m=rng.uniform(.25,.75)
            Q.append(fleece(p-d*h*.10,nn,d,h*rng.uniform(.85,1.15),W*rng.uniform(.85,1.1),.22*(1 if v<.5 else -.6),c*(1-m*.55)+light*m*.55,tone,(.80,1.,1.14),sink=.02,even=.4,tip=.6))
            Q.append(fleece(p-d*h*.10-np.array([0,0,.006]),-nn,d,h*.94,W*.92,.05,c*.92,tone,(.80,1.,1.10),sink=.02,even=.4,tip=.6))
    return bunch(r,'Head',Q)
def coverts(r,s,arm,tip,top,low_,tone=COOL,seed=5,z=1.):
    """кроющие перья руки крыла: сверху три ряда и передний край, снизу два ряда посветлее. Перья лежат наискось к концу крыла, как на картине.
    arm и tip: (кость, x начала, x конца, середина (y,z), полуоси (y,z))"""
    rng=np.random.default_rng(seed);ms=[]
    for part,(bone,x0,x1,(yc,zc),(hy,hz)) in enumerate((arm,tip)):
        Q=[];k=(1-.12*part)*z
        for side,rows in((1,((-.34,.120,.36,.0,.55),(.06,.100,.38,.014,.70),(.46,.080,.40,.024,.95),(.90,.062,.46,.030,2.2))),(-1,((-.20,.105,.36,.0,.55),(.36,.084,.40,.010,.85),(.84,.060,.46,.020,2.2)))):
            for i_,(q,L,W,a,ob) in enumerate(rows):
                L=L*k;n=int(round((x1-x0)/(L*W*.80)))
                for i in range(n):
                    u=(i+.5*(i_%2)+.25)/n;x=x0+(x1-x0)*u;th=q*np.pi/2;e_=1-.55*part*u**1.4;y=yc+side*(hy*np.cos(th)+.002*z+a*.25*z)*e_;z_=zc+hz*np.sin(th)*e_;nn=unit([.0,side*np.cos(th)+side*.25,np.sin(th)*.9]);c=(top if side>0 else low_);c=np.asarray(c[min(i_,len(c)-1)],float)*rng.uniform(.93,1.07);d=np.array([s*(ob+.45*part*u),0,-1.])+rng.normal(size=3)*.05
                    Q.append(fleece(np.array([s*x,y,z_]),nn,d,L*e_*rng.uniform(.92,1.08),L*W*(.35+.65*e_),.07,c,tone,(.80,1.,1.12),sink=.02,even=.6,tip=.12))
        ms.append(bunch(r,bone,Q))
    return ms
def rows(r,bone,skin,c,axis,up,levels,L,W,col,lift=.10,gap=.78,tip=.1,tone=COOL,ok=None,rad=.15,seed=9,flow=None,piece=fleece,k=(.78,1.,1.12),wide=1.):
    """ровные ряды перьев внахлёст вокруг тела или головы. c: середина, axis: ось, от которой считается угол, levels: углы рядов от оси в градусах, по порядку снизу вверх"""
    rng=np.random.default_rng(seed);t=trimesh.Trimesh(skin.v,skin.f,process=False);a=unit(axis);e=unit(np.asarray(up,float)-a*(np.asarray(up,float)@a));s=np.cross(a,e);c=np.array(c,float);Q=[]
    for j,g in enumerate(levels):
        g=np.radians(g);R=rad*np.sin(g);n=max(5,int(round(2*np.pi*R/(L*W*gap))));U=[]
        for i in range(n):
            f=2*np.pi*(i+.5*(j%2)+rng.uniform(-.10,.10))/n;U.append(a*np.cos(g+rng.uniform(-.02,.02))+(e*np.cos(f)+s*np.sin(f))*np.sin(g))
        h,ir,it=t.ray.intersects_location(np.tile(c,(n,1)),np.array(U));
        for i,u in enumerate(U):
            q=h[ir==i]
            if not len(q): continue
            p=q[np.linalg.norm(q-c,axis=1).argmax()];nn=unit(t.face_normals[it[ir==i][np.linalg.norm(q-c,axis=1).argmax()]]*.5+u*.5)
            if ok and not ok(p,nn): continue
            d=(-a+u*(a@u)) if flow is None else flow(p,nn);cc,tn=col(p);l=L*(wide(p) if callable(wide) else wide)*rng.uniform(.92,1.08);Q.append(piece(p,nn,unit(unit(d)+rng.normal(size=3)*.05),l,l*W,lift*rng.uniform(.85,1.2),np.asarray(cc,float)*rng.uniform(.93,1.07),tn or tone,k,sink=.02,even=.5,tip=tip))
    return bunch(r,bone,Q)
