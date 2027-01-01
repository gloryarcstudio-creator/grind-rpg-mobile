"""Перья звёздных нарядов (версия 394): венцы Яры, Вихря, Грома и Ворона, крылья Искры и Ворона.
Каждое перо лепится отдельно: голый стержень у корня, опахало из пучков бородок с зубцами по краю, пара разрывов, кончик отогнут. Рисунок (стержень, косые бородки, тень у стержня) кладёт kit.py по списку LOG: корень, оси, длина и ширина пера."""
import numpy as np
from sculpt import M,wrow
from kiln import rgb
unit=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
LOG=[]
# ширина опахала вдоль пера: маховое с закруглённым концом, острое и широкое для венца
SHAPES=dict(round=((0,.05,.13,.30,.50,.72,.86,.94,.98,1.),(.10,.14,.56,.90,1.,.98,.82,.60,.36,.0)),
            sharp=((0,.05,.13,.30,.48,.68,.84,.94,1.),(.10,.14,.58,.94,1.,.84,.54,.27,.0)),
            fan=((0,.06,.16,.34,.56,.76,.88,.94,.98,1.),(.08,.11,.34,.68,.94,1.,.88,.68,.40,.0)))
def mixc(C,t): t=np.clip(t,0,1)*(len(C)-1);i=int(min(t,len(C)-2));return C[i]+(C[i+1]-C[i])*(t-i) if len(C)>1 else C[0]
def feather(r,bone,a,d,up,L,w,cols,edge=None,bend=-.10,sweep=0.,clumps=7,cuts=2,seed=0,shape='round',em=0.,quill=None,curl=2.):
    """одно перо. a: корень, d: куда растёт, up: лицевая сторона, L: длина, w: половина ширины, cols и edge: краски от корня к кончику по стержню и по краю, bend: отгиб вперёд, sweep: увод вбок, clumps: пучков бородок, cuts: сколько разрывов"""
    rng=np.random.default_rng(seed);a=np.asarray(a,float);d=unit(d);s=unit(np.cross(d,up));n=np.cross(s,d);X,Y=SHAPES[shape];wd=lambda t:float(np.interp(t,X,Y));C=np.array([rgb(x) for x in cols],float).reshape(-1,3);E=C if edge is None else np.array([rgb(x) for x in edge],float).reshape(-1,3)
    xs=(-1,-.5,0,.5,1) if clumps>=5 else (-1,0,1);T=np.r_[0,.055,np.linspace(.055,.84,clumps)[1:],.925,.978];hit={int(k):int(g) for k,g in zip(rng.permutation(np.arange(2,clumps))[:cuts],rng.permutation([1,-1]*3))};rows=[]
    for i,t in enumerate(T):          # край ровный, зубец только там, где бородки разошлись
        c=(1.07 if i%2 else .95)+.03*rng.normal();g=[1+.035*rng.normal(),1+.035*rng.normal()]
        if i in hit:
            k=0 if hit[i]<0 else 1;q=[1.,1.];q[k]=1.05;rows.append((t-.004,g[0]*q[0],g[1]*q[1],.095,.05,c));q[k]=rng.uniform(.66,.76);rows.append((t+.004,g[0]*q[0],g[1]*q[1],.075,0.,c*.96));continue
        rows.append((t,g[0],g[1],.085*min(1,i/3)*(1 if t<.9 else .5 if t<.95 else .15),0.,c))
    v=[];N=[];K=[];pt=lambda t,x,h:a+d*L*t+n*(bend*L*abs(t)**curl+h)+s*(sweep*L*t*t+x)
    for t,l,g,f_,z,c in rows:
        p=w*wd(t)
        for x in xs:
            k=(l if x<0 else g if x>0 else 1.)*x;ax=abs(x);h=w*(.17*(1-ax)**1.3-.09*ax*ax)*min(1,wd(t)*1.4)+w*z*ax;v.append(pt(min(t+f_*ax*(1.1-t),1.03),p*k,h));N.append(unit(n+s*x*.55-d*.10*ax));o=mixc(C,t)*(1-ax)+mixc(E,t)*ax;K.append(np.clip(o*c*(1.05 if x>0 else .95 if x<0 else 1.),0,1))
    v.append(pt(1.005,0,-w*.03));N.append(unit(n+d*.3));K.append(np.clip(mixc(E,1.),0,1));m=len(xs);f=[];R=len(rows)
    for i in range(R-1):
        for j in range(m-1): p=i*m+j;f+=[[p,p+1,p+m+1],[p,p+m+1,p+m]]
    f+=[[(R-1)*m+j,(R-1)*m+j+1,R*m] for j in range(m-1)];v=np.array(v);N=np.array(N);K=np.array(K);f=np.array(f)
    if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])@n).sum()<0: f=f[:,::-1]
    # стержень отдельной полоской поверх опахала: нарисованный он выходил размытым
    st=np.linspace(0,.93,5 if clumps<5 else 7);ro=unit(d+n*.2);sv=[];sk_=np.clip(mixc(C,.45)*.40+np.array([.56,.50,.40]),0,1) if quill is None else np.array(rgb(quill),float)
    for side in(1,-1):
        for t in st: z=w*(.085*(1-t)+.014);h=w*.17*min(1,wd(t)*1.4)*side+w*.035*side-(.0006 if side<0 else 0)+(0 if side>0 else 2*w*.17*min(1,wd(t)*1.4));sv+=[pt(t,-z,h),pt(t,z,h)]
    sf=[];m_=len(st)
    for q in(0,1):
        for i in range(m_-1): p=q*2*m_+2*i;k=[[p,p+1,p+3],[p,p+3,p+2]];e=np.cross(np.array(sv[p+1])-sv[p],np.array(sv[p+3])-sv[p])@n*(1 if q==0 else -1);sf+=k if e>0 else [x[::-1] for x in k]
    b=len(v);F_=np.vstack([f,f[:,::-1]+b,np.array(sf)+2*b]);V_=np.vstack([v,v-n*.0006,sv]);N_=np.vstack([N,-N,np.repeat([n,-n],2*m_,0)]);K_=np.vstack([K,K*.86,np.tile(sk_,(4*m_,1))*np.tile(np.repeat(np.linspace(.80,1.05,m_),2),2)[:,None]]).clip(0,1);LOG.append(np.r_[a,d,s,n,L,w,bend,sweep,curl,rng.random()])
    o=M(V_,F_,K_[F_].mean(1),wrow(r,len(V_),bone),np.full(len(F_),float(em)),80,N_[F_],K_[F_]);o.pen=True;return o
def find(p,Q):
    """на каком пере лежит каждая точка: номер строки LOG или -1, место вдоль пера (0…1), поперёк в метрах, на стержне ли она"""
    n_=len(p);best=np.full(n_,9.);up_=np.zeros(n_,bool);I=np.full(n_,-1);T=np.zeros(n_);X=np.zeros(n_)
    for i,q in enumerate(Q):
        a,d,s,n,(L,w,bend,sweep,curl,_)=q[0:3],q[3:6],q[6:9],q[9:12],q[12:18];e=p-a;j=np.where((e*e).sum(1)<(1.25*L)**2)[0]
        if not len(j): continue
        e=e[j];t=e@d/L;x=e@s-sweep*L*t*t;h=np.abs(e@n-bend*L*np.abs(t)**curl);ok=(t>-.03)&(t<1.09)&(np.abs(x)<1.25*w)&(h<.34*w);g=h+.25*w*np.maximum(np.abs(x)/w-.9,0);k=ok&(g<best[j]);best[j[k]]=g[k];I[j[k]]=i;T[j[k]]=t[k];X[j[k]]=x[k];up_[j[k]]=(h[k]>.192*w*np.minimum(1,1.))&(np.abs(x[k])<.12*w)
    return I,T,X,up_
def nearest(p,Q): return find(p,Q)[0]
def painted(p,c,Q,tone=1.):
    """раскраска точек p на перьях Q (строки LOG). c: краска вершин. Возвращает цвет и отметку, какие точки лежат на перьях"""
    I,T,X,up_=find(p,Q)
    on=I>=0;o=c.copy()
    if not on.any(): return o,on
    from skins import sm
    i=I[on];L=Q[i,12];w=Q[i,13];z=Q[i,17]*91;t=T[on];x=X[on]/w;ax=np.abs(x);sd=np.sign(x);b=t*L-.85*w*ax
    def n1(y,k): y=y+k*13.7;f=np.floor(y);h=lambda a:np.modf(np.abs(np.sin(a*127.1+k*3.1)*43758.5453))[0];u=y-f;u=u*u*(3-2*u);return h(f)*(1-u)+h(f+1)*u
    pitch=np.maximum(.0125,w*.20)*(1.6 if len(Q)>60 else 1.)          # у крыльев точек листа на метр меньше, бородки крупнее
    pitch=pitch;r=(b/pitch+.9*n1(b/pitch*.37,z)+1.1*n1(ax*3,z+sd))%1;line=np.abs(r*2-1);fade=sm(.06,.22,ax)
    q=1+.32*(line-.5)*fade+.24*(n1(b/(pitch*3.2),z+sd*2)-.5)*fade                       # бородки и пучки бородок
    q=q*(1-.50*sm(.060,.0,np.abs(n1(b/(pitch*5.5),z+5+sd)-.5))*sm(.30,.95,ax))           # щели между пучками
    q=q*(1-.36*sm(.34,.07,ax))*(1+.18*sm(.55,1.,ax))*(.58+.42*sm(.0,.42,t))*(1+.06*sd)  # тень у стержня, светлый край, тёмный корень
    q=np.where(up_[on],1.,q);o[on]=np.clip(c[on]*(q*tone)[:,None],0,1);return o,on
# ---------- венцы: те же оси, что у regalia.py, до увеличения головы ----------
def crest(H,name):
    o=[];sc=lambda a:(np.sin(np.radians(a)),np.cos(np.radians(a)))
    def fan(y0,z0,lean): return lambda a,r0,ry,z:(lambda s,c:(np.array([s*r0,y0+ry*c,z0-lean*ry*c+z]),np.array([s,c,-lean*c]),np.array([0,lean,1.])))(*sc(a))
    if name=='yara':
        at=fan(1.800,-.050,.20);C=(((0x08443F,0x0F8A7E,0x14A89A,0xD89A2C),(0x0C5E56,0x1CB4A4,0x2CCAB8,0xF0B840)),((0x8A2A0C,0xCC4C14,0xE06420,0x0E8A80),(0xA83A12,0xE86C26,0xF88A3C,0x1CB4A4)),((0xA88C5C,0xDCCCA4,0xE6D8B4,0xC8501A),(0xC0A878,0xF0E4C4,0xF6ECD2,0xE8742C)))
        for k in range(9):
            a=(k-4)*20.5;p,d,u=at(a,.105,.045,.006*(-1)**k);c,e=C[abs(k-4)%3];o.append(feather(H,'Head',p,d,u,.455-.026*abs(k-4),.051,c,e,bend=-.10,sweep=.05*np.sign(k-4),clumps=8,cuts=2,seed=k+1,shape='fan'))
        for k in range(8):
            a=(k-3.5)*20.5;p,d,u=at(a,.104,.045,.013);c,e=C[(int(abs(k-3.5))+1)%3];o.append(feather(H,'Head',p,d,u,.300,.038,c,e,bend=-.08,sweep=.05*np.sign(k-3.5),clumps=5,cuts=1,seed=k+20,shape='fan'))
        for k,a in enumerate(np.linspace(-80,80,11)): p,d,u=at(a,.104,.045,.022);o.append(feather(H,'Head',p,d,u,.190,.029,(0x8A460C,0xD08A1C,0xE2A42C,0xD0641C),(0xA86014,0xECB034,0xFCCC58,0xF08A30),bend=-.04,clumps=4,cuts=1,seed=k+40,shape='fan'))
    if name=='voron':
        at=fan(1.845,-.125,.30);N=((0x0C1226,0x1C3164,0x2C4C92,0xE0A030),(0x1A2A50,0x34569C,0x4E7CCC,0xFFC850));G=((0x7A4610,0xC88A22,0xE0A434,0x24407E),(0xA0681A,0xE8B040,0xF8C658,0x4A74C0))
        for k in range(9):
            a=(k-4)*19.;p,d,u=at(a,.070,.045,.006*(-1)**k);c,e=(N,G)[k%2];o.append(feather(H,'Head',p,d,u,.400-.022*abs(k-4),.049,c,e,bend=-.10,sweep=.05*np.sign(k-4),clumps=8,cuts=3,seed=k+1,shape='fan'))
        for k in range(8):
            a=(k-3.5)*19.;p,d,u=at(a,.069,.045,.013);o.append(feather(H,'Head',p,d,u,.270,.037,*N,bend=-.08,sweep=.05*np.sign(k-3.5),clumps=5,cuts=2,seed=k+20,shape='sharp'))
        for k,a in enumerate(np.linspace(-74,74,10)): p,d,u=at(a,.068,.045,.022);o.append(feather(H,'Head',p,d,u,.180,.028,*G,bend=-.04,clumps=4,cuts=1,seed=k+40,shape='sharp'))
    if name=='vikhr':
        at=fan(1.845,.099,.42);B=((0x14286C,0x244CB4,0x3878DC,0xF0E8D0),(0x2040A0,0x3C74DC,0x62A8F8,0xFFF8E6));W=((0xA89878,0xDCD0B4,0xE8DEC8,0x2C58C4),(0xC0B090,0xEEE4CC,0xF8F0DC,0x5090F0))
        for k,(a,L,w,b) in enumerate(((0,.505,.056,0.),(-26,.440,.052,-.14),(26,.440,.052,.14),(-52,.345,.046,-.22),(52,.345,.046,.22))): p,d,u=at(a,.020,0,-.006*(k%2));o.append(feather(H,'Head',p,d,u,L,w,*(B if k in(1,2) else W),bend=-.12,sweep=b,clumps=8,cuts=2,seed=k+1,shape='fan'))
        for k,a in enumerate((-66,-40,-14,14,40,66)): p,d,u=at(a,.018,0,.011);o.append(feather(H,'Head',p,d,u,.265-.0012*abs(a),.034,*((W,B)[k%2]),bend=-.10,sweep=.14*np.sign(a),clumps=5,cuts=1,seed=k+20,shape='fan'))
    if name=='grom':
        W=((0x9A8460,0xD8CAAA,0xE4D8BC,0xC88420),(0xB8A47C,0xECE2CA,0xF4ECD8,0xF0B040));G=((0x7A460C,0xC07C1C,0xD89428),(0x9C5E14,0xE0A032,0xF4BC4C))
        for g in(1,-1):
            c0=np.array([g*.150,1.790,-.012]);e1=np.array([g*.50,0,-.866]);e2=np.array([0,1.,0]);e3=np.array([g*.866,0,.50])
            for k in range(5): s,c=sc(4+21*k);o.append(feather(H,'Head',c0+e1*(.010+.004*k)+e2*(.010-.004*k)-e3*.003*k,e1*s+e2*c,e3-.16*(e1*c-e2*s),(.37,.365,.335,.285,.225)[k],.041,*W,bend=.06,sweep=.10,clumps=7,cuts=2,seed=k+1,shape='round'))
            for k in range(5): s,c=sc(8+22*k);o.append(feather(H,'Head',c0+e1*.006+e2*.006+e3*.010-e3*.002*k,e1*s+e2*c,e3-.16*(e1*c-e2*s),(.205,.205,.185,.155,.125)[k],.031,*G,bend=.06,sweep=.08,clumps=4,cuts=1,seed=k+20,shape='round'))
            for k in range(4): s,c=sc(8+27*k);o.append(feather(H,'Head',c0+e1*.006+e2*.006-e3*.016,e1*s+e2*c,-e3-.10*(e1*c-e2*s),(.205,.195,.165,.135)[k],.033,*G,bend=-.02,sweep=-.08,clumps=4,cuts=1,seed=k+30,shape='round'))
    return o
# ---------- крылья: оси wings.py, начало между лопатками ----------
FLOCK=dict(iskra=(((0xE88418,0xD8480E,0x8E1408),(0xFFAE30,0xF8681A,0xC82A0C),.30),((0xF0A428,0xE87018,0xC43A0C),(0xFFC84E,0xFF942C,0xF05C18),.34),((0xFFD060,0xF8A82E,0xE8741A),(0xFFE48C,0xFFC84A,0xFF9C30),.38),'sharp'),
           voron=(((0x0A0F1E,0x16264E,0x223C76,0x2C4E96),(0x16223E,0x2A4680,0x3C64AE,0x5A88D4),0.),((0x0E162C,0x20386E,0x2C4C90,0xC08A2C),(0x1A2A4C,0x34589E,0x4A74BE,0xE8B448),0.),((0x6E420E,0xB67E20,0xD89C34),(0x96621A,0xD8A038,0xF4C45C),0.),'round'),
           mara=(((0x3A2284,0x8A5CE4,0x6CE8D8),(0x5A3CB0,0xAA84FA,0xA4FFF0),.34),((0x6440C0,0xB08CFA,0x9CFCEC),(0x8464DC,0xCCB2FF,0xD4FFF6),.38),None,'sharp'))
def wing(H,name):
    from wings import curve,ARM,ORIGIN
    if name not in FLOCK: return []
    C=curve(ARM);o=[];f1,f2,f3,sh=FLOCK[name];k_=.34;big=name=='mara'
    def row(g,n,a0,a1,L0,L1,w,u0,u1,z,col,nc,cuts,sw,back=False,seed=0,bend=.05):
        for j in range(n):
            t=j/(n-1);c=C[int((u0+(u1-u0)*t)*(len(C)-1))];a=np.radians(a0+(a1-a0)*t**.92);L=L0+(L1-L0)*t;s,q=np.sin(a),np.cos(a);p=ORIGIN+np.array([g*c[0],c[1],-k_*c[0]+z]);d=np.array([g*s,q,-k_*s]);n0=np.array([g*k_,0,1.]);v=np.array([g*q,-s,-k_*q]);u=(-n0-.12*v) if back else (n0-.16*v)
            o.append(feather(H,'Chest',p,d,u,L,w*(1-.12*t),col[0],col[1],bend=-bend if not back else .02,sweep=(sw*(1-t)+.02)*g*(-1 if back else 1),clumps=nc,cuts=cuts,seed=seed+j,shape=sh,em=col[2]))
    for g in(1,-1):
        if big: row(g,9,16,170,.68,.47,.054,1.,.06,0.,f1,7,3,.12);row(g,8,28,176,.38,.28,.044,.97,.05,.014,f2,5,2,.08,seed=20);row(g,8,28,176,.34,.25,.044,.97,.05,-.012,f2,4,1,.06,True,seed=40);continue
        row(g,11,14,170,.67,.41,.057,1.,.06,0.,f1,7,2,.10);row(g,10,26,176,.42,.28,.047,.97,.05,.014,f2,5,2,.07,seed=20);row(g,9,40,182,.225,.17,.038,.94,.06,.026,f3,4,1,.04,seed=40);row(g,9,34,180,.30,.21,.046,.95,.05,-.013,f2,4,1,.04,True,seed=60)
    return o
