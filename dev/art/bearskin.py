"""Медвежья шапка: снятая с медведя голова надета капюшоном. Гладкая голова с мордой и ушами отлита формулой, как шапки героев (crowns.py),
сверху крупные клочья меха лентами, рядами, как черепица: сверху шапка видна весь бой, и мелкий мех там рябит.
Посмотреть одну: python bearskin.py ПАПКА, потом MODELS=ПАПКА node view.js … env/h_bearhood"""
from sculpt import *
import crowns as CR,coifs,forge
from kiln import Mat,mix,rgb,sm,BONE
from fur import WARM
In=CR.In;K=CR.K;low=CR.low
ROOT,MID,TIP=0x54301C,0x8C532C,0xBC8048
def shape(i):
    """сама голова: шапка, мантия, лоб, щёки, морда. Метры, внутрь — меньше нуля"""
    b=forge.blend
    O=b(i.egg((0,1.775,-.022),(.176,.205,.184)),i.egg((0,1.600,-.050),(.186,.150,.150)),.22);O=b(O,i.egg((0,1.500,-.066),(.214,.085,.150)),.16)
    O=b(O,i.egg((0,1.905,.070),(.128,.078,.120)),.16);O=b(O,i.egg((.082,1.868,.118),(.062,.052,.066),True),.12);O=b(O,i.rod((.030,1.945,.150),(.088,1.950,.120),.024,.018,True),.08)
    return O
@CR.crown('bearhood',(-.27,1.40,-.30),(.27,2.10,.32),6400,cell=.0150)
def bearhood(m):
    skin=lambda p:mix(rgb(0x96592E),rgb(0x6E3E20),sm(.05,-.75,p[2])[:,None]*.8)
    m.update(hide=Mat(skin,shine=.1,edge=.3),lin=Mat(0x4A2A1C,shine=.1),pale=Mat(lambda p:mix(rgb(0xE8C392),rgb(0xB98450),sm(.95,.55,p[2])[:,None]),shine=.1),nose=Mat(0x261A1E,shine=.9),eye=Mat(0xFFB320,shine=1.),dark=Mat(0x2A1814,shine=.2),bone=BONE,ear=Mat(0x8A5029,shine=.1),inn=Mat(0xC98F62,shine=.1))
    def s(i):
        x,y,z=i.x,i.y,i.z;a=i.a(-.03);O=shape(i);up=np.where(y>1.700,(y-1.700)/.150,(y-1.700)/.90);q=np.hypot(x/.118,up);face=(q-1)*.118/K*.8;face=np.maximum(face,-(z-.02)/K)
        sh=np.maximum(np.maximum(O,-(O+.011/K)),-face);sh=np.maximum(sh,-(y-1.462-.010*np.sin(a*5))/K);sh=np.minimum(sh,np.maximum(np.maximum(O,-(z-.02)/K),-(y-1.852)/K))      # над лицом голова сплошная
        rim=np.maximum(np.hypot((q-1.02)*.118,np.clip(O*K+.004,-9,9))-.0120,-z/K)/1.
        rim=np.maximum(np.hypot((q-1.02)*.118,np.clip(O*K+.004,-9,9))-.0120,-z)/K*.72;rim=np.maximum(rim,-(y-1.470)/K)
        b=forge.blend;sn=b(i.egg((0,1.872,.205),(.066,.047,.086)),i.egg((.028,1.858,.238),(.038,.032,.046),True),.05)
        no=low(i.egg((0,1.898,.286),(.030,.021,.020)),i.rod((0,1.885,.292),(0,1.848,.284),.0045))
        ey=i.egg((.054,1.922,.176),(.0165,.0150,.0150),True);sock=i.egg((.054,1.922,.168),(.0245,.0205,.0200),True)
        te=low(i.thorn((.034,1.838,.258),(.036,1.785,.266),.0125,True),i.thorn((.013,1.836,.270),(.013,1.812,.274),.0075,True),i.thorn((.050,1.842,.222),(.053,1.808,.226),.0090,True))
        # уши: круглые раковины
        e0=(.132,1.962,-.010);ea=i.egg(e0,(.058,.060,.034),True);hol=i.egg((e0[0]+.004,e0[1]+.002,e0[2]+.034),(.040,.042,.026),True);ea=np.maximum(ea,-hol);inn=np.maximum(i.egg(e0,(.050,.052,.022),True),-i.egg((e0[0]+.004,e0[1]+.002,e0[2]+.044),(.040,.042,.028),True))
        return [(sh,'hide'),(rim,'lin'),(sn,'pale'),(no,'nose'),(ey,'eye'),(sock,'dark'),(te,'bone'),(ea,'ear'),(inn,'inn')]
    return s
def probe(az,y,cz=-.03):
    """точка на шкуре по азимуту (0 — лицо, градусы) и высоте, и куда там смотрит поверхность"""
    a=np.radians(az);d=np.array([np.sin(a),0,np.cos(a)]);r=np.linspace(.05,.36,125);X=np.array([0,y,cz])+d*r[:,None]
    f=lambda Q:shape(In((Q[:,0]/K,(Q[:,1]-CR.Y0)/K,Q[:,2]/K)))*K
    v=f(X);j=np.where(v<0)[0];p=X[j[-1]] if len(j) else X[0];e=.004;n=np.array([(f((p+np.eye(3)[k]*e)[None])-f((p-np.eye(3)[k]*e)[None]))[0] for k in range(3)]);return p,n/max(np.linalg.norm(n),1e-9)
def tufts(H):
    o=[];rng=np.random.default_rng(11);HB='Head'
    def lock(p,n,d,L,w,lift=.30,sag=.0,cols=(ROOT,MID,TIP),t=.34,sink=.004):
        d=d-n*(d@n);d=d/max(np.linalg.norm(d),1e-9);X=np.cross(n,d);v=rng.uniform(-.09,.09)*L;q=p-n*sink;a=q+d*L*.52+n*L*lift*.42+X*v;b=q+d*L+n*L*(lift*.42)-X*v*.8+np.array([0,-sag,0]);c=tuple(q-n*.12)
        o.append(coifs.ribbon(H,[q-d*L*.10,q+d*L*.20+n*L*lift*.24+X*v*.5,a,b],w,cols,t,6,(.55,.92,1.,.80,.48,.03),HB,out=c,seed=int(rng.integers(1e6))))
    down=np.array([0,-1.,0]);row=lambda y,a0,a1,k:[(y,a) for a in np.linspace(a0,a1,k)]
    R=[(1.520,62,298,19,.135,.0230),(1.590,66,294,19,.165,.0245),(1.665,62,298,18,.180,.0255),(1.745,68,292,16,.185,.0270),(1.820,78,282,13,.185,.0280),(1.885,92,268,9,.180,.0290)]
    for j,(y,a0,a1,k,L,w) in enumerate(R):
        for i,a in enumerate(np.linspace(a0,a1,k)):
            a=a+rng.uniform(-4,4);p,n=probe(a,y+rng.uniform(-.022,.022));sd=np.array([np.cos(np.radians(a)),0,-np.sin(np.radians(a))]);back=abs((a+180)%360-180)/180;dk=.80+.20*(1-back)
            lock(p,n,down+sd*rng.uniform(-.24,.24),L*rng.uniform(.80,1.18),w*rng.uniform(.80,1.16),rng.uniform(.13,.24) if j else .34,cols=[int(''.join(f'{int(v*dk*255):02x}' for v in hexc(c)),16) for c in(ROOT,MID,TIP)])
    # макушка: клочья от лба назад, посередине грива повыше
    P=[(0,2.004,.085),(0,2.012,.030),(0,1.998,-.030),(0,1.968,-.085),(0,1.925,-.135)]
    for j,(x0,y0,z0) in enumerate(P):
        for s,dx in((0,0.),(-1,.056),(1,.056)):
            if j==0 and s: dx=.050
            c=np.array([s*dx,y0-.02,z0]);f=lambda Q:shape(In((Q[:,0]/K,(Q[:,1]-CR.Y0)/K,Q[:,2]/K)))*K
            dr=np.array([s*dx*1.6,1.,(z0-.0)*2.2]);dr/=np.linalg.norm(dr);r=np.linspace(-.10,.12,111);X=c+dr*r[:,None];v=f(X);jn=np.where(v<0)[0];p=X[jn[-1]] if len(jn) else c;n=dr
            lock(p,n,np.array([s*.35+rng.uniform(-.12,.12),-.1-.5*j/3,-1.]),.150 if s==0 else .140,.029 if s==0 else .026,.36 if s==0 else .22)
    # щёки: пышные баки вдоль выреза
    for s in(-1,1):
        for y,a,L in((1.800,52,.080),(1.745,50,.090),(1.690,50,.098),(1.632,52,.100),(1.575,54,.100),(1.520,56,.092)):
            p,n=probe(s*a,y);lock(p,n,np.array([s*.28,-1.,.18]),L*1.25,.0215,.26)
        e=np.array([s*.132,1.962,-.012])          # пушок на ушах
        for t in(-40,10): d=np.array([s*np.sin(np.radians(t)),np.cos(np.radians(t)),0]);p=e+d*np.array([.052,.054,0]);lock(p-d*.012,np.array([0,.0,-1.]),d+np.array([0,0,-.8]),.040,.015,.10,sink=0)
    return o
def make(H): return M.join([CR.make(H,'bearhood')]+tufts(H))
if __name__=='__main__':
    import gear,props,sys,os
    from make_heroes import hrig,human
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T;H=hrig(human()[1]);m=make(H);print('граней',len(m.f),CR.forge.cast.log);print(gear.static(m,'h_bearhood'))
