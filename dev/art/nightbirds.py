"""Четыре совы, отлитые по формулам (shells.bird и owls.py зовут их отсюда): лицевые диски лучами, крючок клюва, когтистые лапы, перья рядами внахлёст.
Общая порода в strix, чем совы отличаются, лежит в функциях frost_, desert_, ash_, grave_."""
from critters import *
from critters import soul_,bone_
from gravelord import groove
SH=(0,.222,.072)      # чертёж совёнка из whelps.owl поднят на высоту большой совы
def laid(r,L,bone,back=.5):
    """перья plume, уложенные руками, в одну сетку с изнанкой"""
    v,f,c,nn=[],[],[],[];k=0
    for a in L: v+=list(a[0]);f+=[[i+k for i in q] for q in a[1]];nn+=a[3];c+=a[4];k+=len(a[0])
    f=np.array(f);c=np.clip(np.array(c),0,1);v=np.array(v);nn=np.array(nn);w=wrow(r,len(v),bone);m=M(v,f,c.mean(1),w,None,60,nn,c);o=[m]
    if back: o.append(M(v.copy(),f[:,::-1].copy(),c.mean(1)*back,w.copy(),None,60,-nn[:,::-1],c[:,::-1]*back))
    for q in o: q.calm=0.;q.cast=True
    return o
def strix(r,k):
    """голова, клюв, лапы. k: lv перо, dp тёмное, cr лицо, tn лучи, beak цвета клюва, ears уши из перьев, toe лапа, nail когти"""
    LV,DP,CR,TN=(rc(k[q]) for q in('lv','dp','cr','tn'));EC=(.079,.482,.182);ER=(.049,.051,.034);D0=(.080,.478);L=[]
    br=[([(.016,.560,.190),(.052,.578,.190),(.098,.588,.164),(.140,.586,.124),(.176,.572,.084)],.0155),([(.022,.576,.180),(.060,.598,.170),(.102,.608,.142),(.144,.608,.098),(.182,.596,.058)],.0150)]
    er=[([(.080,.604,.138),(.112,.640,.102),(.136,.684,.066),(.152,.730,.038),(.158,.776,.018)],.0205),([(.102,.600,.110),(.138,.636,.074),(.162,.672,.042),(.180,.712,.016),(.190,.748,-.004)],.0180),([(.060,.606,.140),(.088,.644,.108),(.112,.690,.078),(.130,.738,.054)],.0155)] if k.get('ears') else []
    def pol(q): dx,dy=q[0]-D0[0],(q[1]-D0[1])*.96;return np.hypot(dx,dy),np.arctan2(dy,dx)
    def f(p_):
        q=X_(p_);x,y,z=q;d=egg(q,(0,.470,.032),(.192,.160,.160));ro,a=pol(q);ray=np.abs(np.sin(a*13));d=d+.017*(1-np.clip(ro/.092,0,1)**2)*sm(.02,.08,z)-.0018*ray*sm(.045,.06,ro)*(1-sm(.088,.094,ro));rf=horn(q,[(.012,.540,.182),(.050,.566,.172),(.112,.566,.150),(.160,.520,.118),(.168,.462,.108),(.140,.402,.122),(.086,.374,.140),(.030,.382,.156),(.004,.400,.160)],[.005,.0095,.0120,.0130,.0130,.0125,.0115,.0095,.006],18)-.0060*np.abs(np.sin(a*11.))**.7+.002
        d=np.maximum(d,-egg(q,EC,ER));fz=horn(q,[(0,.560,.176),(0,.525,.190),(0,.496,.196)],[.010,.018,.008],8)-.0025*np.abs(np.sin(y*150));w_=lambda T:low(*[horn(q,P,[w*.55,w,w*.86,w*.50,.0010][-len(P):] if len(P)==4 else [w*.55,w,w*.86,w*.50,.0010],12) for P,w in T])-.0036*np.abs(np.sin((x*.9+y)*62+z*30));d=np.maximum(d,low(ro-.100,np.maximum(x-.070,np.abs(y-.470)-.085))*.8)
        o=[(np.maximum(d,.045+.065*sm(.105,.150,x)-z),'fc'),(rf,'rf'),(fz,'fz'),(w_(br),'bw')]
        if er: o.append((w_(er),'b2'))
        return o
    def fcc(p_):
        q=X_(p_);ro,a=pol(q);r_=.5+.5*np.sin(a*26);c=mix(CR*1.02,TN,(sm(.050,.088,ro)*(.45+.55*r_))[:,None]);c=mix(c,LV,sm(.094,.104,ro)[:,None]);return mix(c,DP*.6,(.9*sm(ER[0]*1.35,ER[0]*1.02,ball(q,EC,0)))[:,None])
    st=lambda p_,k_=60:streak((p_[0],p_[2],p_[1]),k_,24)-.5
    m=dict(fc=Mat(fcc,shine=.1,edge=.3),rf=Mat(lambda p_:mix(DP*1.1,LV*1.10,np.clip(.45+.55*np.sin(pol(X_(p_))[1]*18.),0,1)[:,None]),shine=.1,edge=.7),fz=Mat(lambda p_:CR*(.95+.3*st(p_))[:,None],edge=.5),bw=Mat(lambda p_:mix(DP*1.05,LV*1.15,np.clip(.35+2.2*st(p_,90)+.4*sm(.06,.14,np.abs(p_[0])),0,1)[:,None]),edge=.8),b2=Mat(lambda p_:mix(LV,DP,np.clip(sm(.62,.72,p_[1])+.8*st(p_),0,1)[:,None]),edge=.6));lo,hi=(-.23,.355,-.03),(.23,.80 if er else .66,.225)
    L.append(('=Head',piece(r,'Head',f,m,lo,hi,2100,.0056,only=('fc','fz'),shift=SH)));L.append(('=',piece(r,'Head',f,m,lo,hi,1700 if er else 1200,.0056,only=('rf','bw','b2'),shift=SH)))
    BK=ramp(k['beak']);L.append(('=',piece(r,'Head',lambda q:[(np.maximum(horn(q,[(0,.500,.176),(0,.488,.214),(0,.455,.236),(0,.418,.230),(0,.400,.218)],[.0235,.0265,.0215,.0110,.0012],12)+.0016*g_(np.abs(q[0])-.012,.002),-(ball(X_(q),(.0105,.489,.239),.0040))),'bk')],dict(bk=Mat(lambda q:BK(np.clip((.505-q[1])/.10,0,1)),shine=.6,edge=.6)),(-.04,.385,.14),(.04,.535,.275),260,.0038,shift=SH)))
    L.append(('=',piece(r,'Maw',lambda q:[(horn(q,[(0,.448,.170),(0,.435,.202),(0,.418,.214)],[.0185,.0145,.0020],9),'bk'),(horn(q,[(0,.454,.170),(0,.448,.200)],[.0110,.0035],6),'to')],dict(bk=Mat(rgb(k['beak'][2]),shine=.6,edge=.6),to=Mat(0xE0707A,shine=.5)),(-.03,.395,.14),(.03,.475,.23),130,.0036,shift=SH)))
    L.append(('Leg',talon(r,'LegL',(.085,.090,.072),.098,k['toe'],k['nail'],.075,tris=440,cell=.0048)))
    return L
def cloak(r,b,k):
    """перья на теле: спина с каймой, грудь со стрелками"""
    c,d,l,l2,ed=(rgb(x).astype(float) for x in(k['lv'],k['dp'],k['cr'],k['spot'],k['edge']));belly=lambda q,b_: b_=='Body' and q[2]>.075 and (abs(q[0])/.158)**2+((q[1]-.395)/.205)**2<1;S=lambda q:q-np.array(SH);hd=k.get('bare')
    def ok(q,b_,u):
        s=S(q)
        if b_=='Head': return not(s[2]>(.055 if abs(s[0])<.115 else .105) and (np.hypot(abs(s[0])-.080,(s[1]-.478)*.96)<.092 or abs(s[0])<.06 and s[1]<.545)) and u[1]>-.80
        return b_=='Body' and not belly(q,b_) and u[1]>-.86
    back=lambda b_,q,u:np.array([q[0]*3,.9 if q[2]>.11 and q[1]>.74 else -.6,-1.]) if b_=='Head' else np.array([q[0]*.4,-1.,-.45])
    a=pelt(r,b,.098,.42,.15,.45,COOL if k.get('cool') else WARM,calm=0.,n=12000,k=(.46,.96,1.20),under=.58,mix=.12,crease=30,piece=partial(plume,edge=ed),stray=.06,seed=3,short={'Head':.68},ok=ok,flow=back,order=lambda q,b_:q[1],paint=lambda q,b_,u,c_:c*(1.-.10*np.sin(q[1]*46)))
    e=pelt(r,b,.080,.46,.14,.46,WARM,calm=0.,n=14000,k=(.72,1.,1.08),under=1.,mix=.06,crease=30,piece=partial(plume,spot=l2),stray=.04,seed=5,ok=lambda q,b_,u:belly(q,b_),flow=lambda b_,q,u:np.array([q[0]*.6,-1.,.1]),order=lambda q,b_:q[1],paint=lambda q,b_,u,c_:l);return [a,e]
def pinions(r,feather,k):
    """крылья: маховые в перевязях, над ними четыре ряда кроющих внахлёст; хвост веером, штаны"""
    fl=k['quill'];em=k.get('glow',0);rg=k.get('rag') or (lambda i:1.);o=[];E_=lambda x:rgb(x).astype(float);T=EVEN;rng=np.random.default_rng(4)
    # кроющие (версия 354+): три ряда длинных мягких перьев ложатся друг на друга на две трети, рука крыла того же цвета, что передний ряд, у каждого ряда свой тон; раньше четыре ряда коротких кругляшей смотрелись чешуёй
    ROWS=((-.018,.215,.050,8),(.026,.165,.046,9),(.078,.140,.041,11))
    for s in(-1,1):
        w,t=('WingL','TipL') if s>0 else ('WingR','TipR')
        for i in range(8): u=i/7;o.append(feather(r,(s*(.20+.42*u),.503,.0),(s*(.08+.22*u),0,-1),(0,1,0),(.31+.05*u)*rg(i*3+s),.054,fl,w,em,seg=5,prof=[.72,1,1.06,1.06,.98,.55]))
        for i in range(8): u=i/7;o.append(feather(r,(s*(.62+.27*u),.528,-.01),(s*(.3+1.5*u),0,-1+.62*u),(0,1,0),(.37+.05*u-.1*u*u)*rg(i*3+s+40),.050,fl,t,em,seg=5,prof=[.72,1,1.06,1.06,.95,.42]))
        A=[];B_=[]
        for j,(z,L_,W_,N_f) in enumerate(ROWS):
            a_,b_=k['cov'][min(j,2)]
            for i in range(N_f):
                u=(i+.5*(j%2))/(N_f-.5);x=.155+.735*u-.05*(j==3);far=x>.60;h=(.024 if far else .034)*np.sqrt(max(.05,1-((z-(0 if far else .012))/(.080 if far else .108))**2));q=np.array([s*x,(.533 if far else .513)+h+.003+.005*j,z*(1-.35*u*u)]);n=np.array([0,1.,(.0,.25,.55,.9)[j]]);c=E_(a_)*rng.uniform(.88,1.10);(B_ if far else A).append(plume(q,unit(n),np.array([s*(.12+.5*u*u),0,-1.]),L_*(1-.25*u)*rng.uniform(.92,1.06),W_*(1-.12*u)*rng.uniform(.94,1.06),.05,c,T,k=(.80,1.,1.08),edge=c+(E_(b_)-c)*.35,round_=.45))
        o+=laid(r,A,w)+laid(r,B_,t)
    for i in range(9): a=(i-4)*.21;o.append(feather(r,(.010*(i-4),.335-.004*abs(i-4),-.165),(np.sin(a),-.2,-np.cos(a)),(0,1,-.2),(.325-.012*abs(i-4))*rg(i+80),.054,fl,'TailF',em,seg=5,prof=[.55,.95,1.05,1.05,.98,.6]))
    # штаны: два ряда перьев вокруг голени
    c,ed=E_(k['cr']),E_(k['pants'])
    for s in(-1,1):
        L=[]
        for y,R_,n,l in((.150,.030,7,.085),(.215,.046,8,.115)):
            for i in range(n): a=(i+.5*(y<.2))*2*np.pi/n;u=np.array([np.cos(a),0,np.sin(a)]);L.append(plume(np.array([s*.086,y,.050-.010*(y>.2)])+u*R_,u,np.array([u[0]*.10,-1.,u[2]*.10+.12]),l,.034,.10,c*rng.uniform(.9,1.06),T,k=(.62,.98,1.08),edge=ed))
        o+=laid(r,L,'LegL' if s>0 else 'LegR')
    return o
def ring_(q,P,R_,r_): return horn(q,P,[R_]*len(P),r_)
def frost_(r):
    """полярная: ледяной гребень, льдинки на хребте, сосульки на хвосте"""
    I=glowgem(0x2F86D8,0x8FD4FF,0xF4FCFF,.40);J=glowgem(0x6A5AD0,0xB4A4FF,0xF6F0FF,.40);cr=lambda L:(lambda q:low(*[crystal(q,tuple(np.array(a)-N_(d)*.03),tuple(np.array(a)+N_(d)*l),w,6,.40,i*1.3,.16,.9) for i,(a,d,l,w) in enumerate(L)]))
    A=[((0,.840,.045),(0,1,-.35),.28,.036),((.064,.828,.030),(.38,1,-.40),.21,.030),((-.064,.828,.030),(-.38,1,-.40),.21,.030),((.034,.835,.090),(.22,1,.05),.12,.022),((-.034,.835,.090),(-.22,1,.05),.12,.022)];B_=[((.118,.800,.02),(.85,1,-.45),.15,.024),((-.118,.800,.02),(-.85,1,-.45),.15,.024),((0,.825,-.030),(0,1,-.9),.19,.027)];C=[((x,y,z),(x*4,1,-1.1),l,.024) for x,y,z,l in((0,.655,-.140,.15),(.055,.590,-.195,.12),(-.055,.590,-.195,.12),(0,.520,-.225,.12))]
    L=[('=',piece(r,'Head',lambda q:[(cr(A)(q),'i'),(cr(B_)(q),'j')],dict(i=I,j=J),(-.30,.74,-.26),(.30,1.16,.16),700,.0068,ao=.4)),('=',piece(r,'Body',lambda q:[(cr(C)(q),'i')],dict(i=I),(-.14,.46,-.40),(.14,.80,-.09),320,.0068,ao=.4))]
    ic=lambda q:[(low(*[horn(q,[((i-2)*.045,.305,-.36),((i-2)*.054,.260,-.405),((i-2)*.058,.165-.03*(i%2),-.430)],[.017,.017,.0012],7) for i in range(5)]),'i')];L.append(('=',piece(r,'TailF',ic,dict(i=I),(-.16,.11,-.46),(.16,.34,-.33),260,.0064,ao=.4)));return L
GOLD_=Mat(cloudy(0xF6C24A,0xB87A22,16),metal=True,shine=.8,edge=.8)
def desert_(r):
    """пустынный сыч: ожерелье из бирюзы и золота, венец с камнем и пером, кольца на лапах"""
    TQ_=glowgem(0x0E8A88,0x3AD0C2,0xE4FFF8,.30);RD=Mat(cloudy(0xE4663A,0xA83A20,20),shine=.7);P=[(np.sin(a)*.182,.585-.048*np.cos(a),.020+np.cos(a)*.180) for a in np.linspace(-2.5,2.5,17)];PE=[((np.sin(a)*.196,.545-.012*abs(i-2)*0,.020+np.cos(a)*.196),abs(i-2)) for i,a in enumerate((-.76,-.38,0,.38,.76))]
    def f(q):
        co=horn(q,P,[.0085]*len(P),40);be=low(*[egg(q,p,(.021,.021,.021)) for p in P[1::2]]);go=low(*[egg(q,p,(.024,.018,.024)) for p in P[::2]]);pe=[];pt=[]
        for (c,j) in PE: d=horn(q,[c,(c[0]*1.02,c[1]-.040,c[2]+.012),(c[0]*1.03,c[1]-.090+.012*j,c[2]+.020)],[.012,.026,.002],8);(pe if j%2==0 else pt).append(d)
        return [(low(co,go,low(*[ball(q,(c[0],c[1]+.004,c[2]),.0135) for c,_ in PE])),'go'),(be,'tq'),(low(*pe),'rd'),(low(*pt),'tq')]
    L=[('=',piece(r,'Body',f,dict(go=GOLD_,tq=TQ_,rd=RD),(-.24,.42,-.20),(.24,.68,.26),1500,.0064))]
    A=[(np.sin(a)*.190,.792+.036*np.cos(a),.098+np.cos(a)*.158) for a in np.linspace(-2.5,2.5,15)]
    def f(q):
        b=horn(q,A,[.015]*len(A),34);b=b-.0025*np.cos(np.arctan2(q[0],q[2]-.098)*44);se=egg(q,(0,.834,.252),(.050,.044,.026));ge=egg(q,(0,.836,.266),(.034,.030,.024));u=np.clip((q[1]-.870)/.20,0,1);x,z=q[0],q[2]-(.236-.42*(q[1]-.870));fe=np.maximum(np.maximum(np.abs(z)-.006-.004*g_(x,.004),np.abs(x)-.036*np.maximum(np.sin(np.pi*np.clip(u*.86+.08,0,1)),0)**.7-.004*np.sin(u*60)),np.maximum(.868-q[1],q[1]-1.085));return [(low(b,se),'go'),(ge,'tq'),(fe,'fe')]
    FE=Mat(lambda q:mix(mix(rgb(0xD8602E),rgb(0x2FB8AC),sm(.92,.95,q[1])[:,None]),rgb(0xFFF0C8),sm(1.02,1.05,q[1])[:,None])*(.75+.35*np.minimum(np.abs(q[0])/.02,1))[:,None],shine=.3,edge=.6);L.append(('=',piece(r,'Head',f,dict(go=GOLD_,tq=TQ_,fe=FE),(-.23,.77,-.12),(.23,1.10,.31),1400,.0062)))
    L.append(('Leg',piece(r,'LegL',lambda q:[(low(*[np.hypot(np.hypot(q[0]-.085,q[2]-(.066-.0)) -.030,(q[1]-y))-.0090 for y in(.138,.160)]),'go')],dict(go=GOLD_),(.035,.115,.01),(.135,.18,.12),200,.0050)));return L
def ash_(r):
    """пепельная: по груди и крыльям расходятся раскалённые трещины; язычки пламени добавляет owls.ashowl"""
    la=lavamat();OFF=-.014;T=[[(-.05,.535,.205),(-.015,.465,.236),(-.055,.400,.240),(-.02,.325,.226),(-.045,.270,.200)],[(.060,.520,.206),(.090,.445,.214),(.055,.375,.234),(.085,.310,.205)],[(0,.500,.226),(.028,.450,.238),(.018,.410,.242)],[(-.105,.475,.186),(-.125,.405,.182),(-.090,.340,.202)],[(-.015,.465,.236),(-.060,.470,.222)],[(.055,.375,.234),(.010,.345,.238)]]
    L=[('=',piece(r,'Body',lambda q:[(low(*[horn((q[0],q[1],q[2]-OFF),P,[.004]+[.0125]*(len(P)-2)+[.003],12) for P in T])-.004*(noise(q[0]*60,q[1]*60,q[2]*60)-.5),'la')],dict(la=la),(-.15,.25,.14),(.12,.56,.27),520,.0052,ao=0.))]
    return L
def grave_(r):
    """могильный сыч: костяная личина, рога, рёбра поверх перьев, кости на крыльях, свеча с зелёным огнём"""
    BO=bone_();SO=soul_([]);WX=Mat(cloudy(0xF8EED6,0xDCCBA2,16),shine=.4,edge=.4);HN=Mat(lambda q:mix(rgb(0x8E7450),rgb(0xFFF4D8),sm(.86,1.02,q[1])[:,None]),shine=.5,edge=.6)
    def f(q):
        x=X_(q);d=blend(egg(x,(0,.785,.165),(.158,.078,.085)),egg(x,(0,.705,.222),(.040,.090,.066)),.03);d=blend(d,egg(x,(.156,.690,.160),(.042,.090,.072)),.03);d=blend(d,egg(x,(.095,.622,.212),(.066,.034,.044)),.025);d=np.maximum(d,-egg(x,(.082,.705,.275),(.066,.064,.085)));d=np.maximum(d,-egg(x,(.020,.660,.292),(.010,.016,.022)));d=np.maximum(d,.07-q[2]);d=groove(d,q[0],q[1],[(.03,.84),(.01,.81),(.05,.785)],.004,.008);d=groove(d,q[0],q[1],[(-.10,.825),(-.07,.80)],.004,.008)
        h=horn(x,[(.105,.825,.125),(.190,.900,.075),(.215,.995,.005),(.170,1.085,-.045)],[.038,.031,.021,.0015],14)-.0035*np.maximum(np.sin(q[1]*150),0)*sm(1.04,.96,q[1]);return [(d,'bo'),(h,'hn')]
    L=[('=',piece(r,'Head',f,dict(bo=BO,hn=HN),(-.25,.56,-.08),(.25,1.11,.32),2600,.0062))]
    def f(q):
        x=X_(q);b=low(horn(q,[(0,.555,.222),(0,.45,.244),(0,.345,.240)],[.013,.016,.007],8),*[horn(x,[(.006,y+.014,.236),(w*.6,y,.226),(w,y-.022,.172),(w+.040,y-.050,.095)],[.0125,.0155,.0140,.004],9) for y,w in((.525,.120),(.458,.134),(.392,.120))]);return [(b,'bo')]
    L.append(('=',piece(r,'Body',f,dict(bo=BO),(-.20,.31,.07),(.20,.58,.27),900,.0060)))
    L.append(('Wing',piece(r,'WingL',lambda q:[(low(horn(q,[(.17,.515,.095),(.30,.532,.112),(.45,.538,.110),(.60,.545,.080)],[.020,.0135,.0135,.021],10),ball(q,(.60,.545,.080),.025)),'bo')],dict(bo=BO),(.13,.47,.04),(.64,.59,.15),260,.0062)))
    L.append(('Tip',piece(r,'TipL',lambda q:[(low(horn(q,[(.60,.545,.080),(.74,.550,.066),(.88,.550,.032),(.985,.545,-.02)],[.018,.0125,.0135,.0015],10),horn(q,[(.88,.550,.032),(.92,.562,.052),(.95,.550,.066)],[.012,.009,.001],6)),'bo')],dict(bo=BO),(.57,.50,-.05),(1.01,.60,.12),240,.0062)))
    def f(q):
        x,y,z=q[0],q[1],q[2]-.052;ro=np.hypot(x,z);a=np.arctan2(z,x);w=smax(ro-np.interp(y,[.82,.845,.86,.99],[.072,.060,.037,.032]).astype(F)-.006*np.maximum(np.sin(a*3+y*20),0),np.maximum(y-.985,.81-y),.008);dr=low(*[horn((x,y,z),[(np.cos(t)*.034,.975-.01*i,np.sin(t)*.034),(np.cos(t)*.040,.93-.02*i,np.sin(t)*.040),(np.cos(t)*.043,.895-.022*i,np.sin(t)*.043)],[.008,.0095,.013],7) for i,t in enumerate((.6,2.4,4.4))]);fl=horn((x,y,z),[(0,.985,0),(0,1.020,0),(0,1.065,-.006),(.006,1.130,-.018)],[.010,.027,.019,.0010],10);return [(low(w,dr),'wx'),(fl,'so')]
    L.append(('=',piece(r,'Head',f,dict(wx=WX,so=SO),(-.09,.79,-.04),(.09,1.15,.15),620,.0062)));return L
KIND=dict(
    snowowl=dict(lv=0x6888C2,dp=0x24345E,cr=0xF8FAFF,tn=0xB8CCE8,spot=0x5C74A4,edge=0xDCEBFF,pants=0xC4D8F0,beak=(0x5A6478,0x3C4458,0x2A3040,0x161A26),toe=0xD8E4F4,nail=0x2A3148,cool=True,iris=0xFFC93A,quill=[0x24345E,0x5674AC,0xF0F6FF,0x3E5A94,0xE6F0FC,0x2E4478,0xF4FAFF],cov=[(0x3E5A94,0xE6F0FC),(0x6888C2,0xF4FAFF),(0xA8C4E8,0xFFFFFF)],more=frost_),
    sandowl=dict(lv=0xB07A46,dp=0x4A2C1A,cr=0xF6E4C0,tn=0xC88A50,spot=0x8A5A32,edge=0xE8C68C,pants=0xD8A860,beak=(0xFFD878,0xF0A838,0xB8701E,0x5E3412),toe=0xE8A94A,nail=0x3A2618,ears=True,iris=0xFFA02E,quill=[0x4A2C1A,0xB07A46,0x54341F,0xD98A44,0x54341F,0xF6E2BA],cov=[(0x6E4426,0xF6E2BA),(0xA8703E,0xF0D098),(0xD9783A,0xFFE4B0)],more=desert_),
    ashowl=dict(lv=0x584E66,dp=0x1E1826,cr=0x9A7C7E,tn=0x54424E,spot=0xE8602A,edge=0x8E7A8C,pants=0xE8562A,beak=(0x6A5A66,0x453A48,0x2C2430,0x141018),toe=0x6A5660,nail=0x1C161E,iris=0xFF8A22,quill=[0x262032,0x4C4458,0x262032,0x8E2C22,0xFF7A22,0xFFD060],glow=[0,0,0,.2,.7,1.],cov=[(0x2A2436,0xFF8A2A),(0x4C4458,0xE8602A),(0x6A5A70,0xC24A2C)],more=ash_),
    graveowl=dict(lv=0xB4BACE,dp=0x4A506A,cr=0xE8EAF0,tn=0x9AA2B8,spot=0x868CA6,edge=0xF2F5FA,pants=0xA6ACC0,beak=(0xF2E8CC,0xD8C9A2,0xA8946A,0x6A583A),toe=0xCDBF9A,nail=0x4A4036,cool=True,iris=0x8CFF9A,quill=[0x4A506A,0xB9BED2,0x666C8A,0xDDE2EE,0x666C8A,0x86F0B8],glow=[0,0,0,0,.1,.6],cov=[(0x666C8A,0xF2F4F8),(0x98A0B8,0xF2F4F8),(0xC4CADA,0xFFFFFF)],more=grave_))
def build(n,r,rag=None):
    """всё тело совы: (куски, голова)"""
    from own import sculpt,ell
    from pets import feather
    k=dict(KIND[n],rag=rag);D=mix(rc(k['lv']),rc(k['dp']),.6);D=int(D[0]*255)<<16|int(D[1]*255)<<8|int(D[2]*255);A_=k['cov'][2][0]
    b=sculpt(r,[ell((0,.42,-.01),(.192,.242,.192),D,'Body',k=.06),ell((0,.40,.06),(.158,.202,.153),k['cr'],'Body',k=.03,bias=.004),ell((0,.70,.08),(.183,.158,.160),D,'Head',k=.05)]+[ell((s*.38,.513,.015),(.25,.030,.082),A_,'WingL' if s>0 else 'WingR',k=.02) for s in(-1,1)]+[ell((s*.74,.531,.0),(.19,.022,.060),A_,'TipL' if s>0 else 'TipR',k=.03) for s in(-1,1)],.019,900,noise=0,crease=60)
    L=strix(r,k)+k['more'](r);R_=pour([i for _,i in L]);o=list(R_)+[mirror(r,m,b_+'R') for (b_,_),m in zip(L,R_) if b_[0]!='='];return [b]+o+cloak(r,b,k)+pinions(r,feather,k),R_[0],k
