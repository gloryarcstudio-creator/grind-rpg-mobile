"""Камни дорог. cobL_K: K-й камень мостовой земли L: 0 лесной булыжник, 1 тёсаный камень карьера, 3 глазурованная плитка песков,
4 шестигранный базальт горы, 5 битые плиты погоста. Гать перевала (cob2_K) собирает road.py. Первые чаще, последние (расколотые) реже: так их раскладывает Paving.cs.
Плиты объёмные: край стёрт, углы сбиты, всё ниже 3,5 см.
cobs.py [имена] собирает только нужное; потом lean.py, SOFT=1 TONE=14 LOOSE=.004 trim.py .8, hone.py, press.py."""
from floor import *
from courts import ribbon,fan
from scorch import hexp,LAVA,HOTC,SUN
from dunes import TEAL,TEAL2,DEEP,DEEP2,GLD
N=5
def tinge(m,rng,col,at,r,k=.8):
    """подтёк мха или сажи: у точек ближе r к месту at цвет уходит в col"""
    q=m.v[m.f][:,:,[0,2]]-np.asarray(at);w=np.clip(1.25-np.linalg.norm(q,axis=2)/r,0,1)*k;w=w*(.75+.25*np.sin(q[:,:,0]*31+q[:,:,1]*23));m.cc=m.cc*(1-w[...,None])+hexc(col)*w[...,None];m.fc=m.cc.mean(1);return m
def forest(k,rng):
    C=(0x87929A,0x717D87,0x9C9C92,0x7E8A86,0x8D8A94);MOSS=0x6E7E44;kw=dict(bevel=.075,mott=.06,tilt=.10,rough=.006,chip=.05,step=.9,lite=1.12,dark=.48);o=[]
    if k==3:      # три камешка вместо одного
        for a,r in((.4,.17),(2.6,.15),(4.5,.14)): o.append(slab(poly(rng,8,r,r*.86,.08)+np.array([np.cos(a),np.sin(a)])*.185,.030,C[(k+int(a))%5],rng,**{**kw,'bevel':.05}))
        return o
    P=poly(rng,(9,8,10,0,9)[k],(.27,.235,.26,0,.29)[k],(.215,.25,.20,0,.24)[k],.07)
    if k==4: o+=[slab(q,.034,C[4],rng,**kw) for q in split(P,rng,.014)]
    else: o.append(slab(P,.034,C[k],rng,**kw))
    q=(.5,2.6,4.4,0,1.5)[k];d=np.array([np.cos(q),np.sin(q)]);o.append(slab(poly(rng,7,.09,.075,.10)+d*.345,.026,C[(k+1)%5],rng,**{**kw,'bevel':.04}))
    if k in(0,2,4): tinge(o[0],rng,MOSS,-d*.24,.20)
    return o
def quarry(k,rng):
    C=(0xBDB09A,0xAC9F8D,0xCBBFA8,0xB8AEA4,0xC4B494);kw=dict(bevel=.040,mott=.07,tilt=.05,rough=.010,chip=.45,big=.09,step=.45,dark=.46)
    if k==2: return [slab(brick(rng,.17,.215,.02,.02)+np.array([-.185,.0]),.034,C[3],rng,**kw),slab(brick(rng,.155,.19,.02,.02)+np.array([.175,.02]),.031,C[1],rng,**kw)]
    P=brick(rng,(.36,.30,0,.33,.35)[k],(.24,.235,0,.225,.24)[k],(.03,.09,0,.03,.03)[k],.03)
    return [slab(q,.034,C[k],rng,**kw) for q in(split(P,rng,.012) if k>2 else [P])]
def tile(k,rng):
    """плитка древней дороги: 0 бирюза с ромбом, 1 светлая со сколом, 2 синяя с золотой каплей, 3 расколотая бирюза, 4 светлая с солнцем"""
    h=(.262,.254,.264,.262,.258)[k];P=np.array([(-h,-h),(h,-h),(h,h),(-h,h)]);col=(TEAL,0xD8BE92,DEEP,TEAL,0xDCC49A)[k];kw=dict(bevel=.036,mott=.05,tilt=.02,rough=.004,chip=(.2,.9,.2,.3,.2)[k],big=.13,step=.7,lite=1.20,dark=.44)
    if k in(1,3): return [slab(q,.034,col,rng,**kw) for q in(split(P,rng,.011) if k==3 else [P])]
    o=[slab(P,.0305,col,rng,**kw,top=.0310)];ring=lambda r,n,t=0:np.array([(np.cos(a+t)*r,np.sin(a+t)*r) for a in np.arange(n+1)*2*np.pi/n])
    line=lambda L,w,c:o.append(ribbon(L,np.full(len(L),w),.0335,c))
    if k==0: line(ring(.185,4),.016,TEAL2);o.append(fan(ring(.075,4)[:-1],.0335,0xBFE4D6))
    if k==2: q=ring(.18,4,np.pi/4);line(q,.012,DEEP2);o.append(fan(np.array([(0,-.10),(.055,.0),(.045,.055),(0,.075),(-.045,.055),(-.055,.0)]),.0335,GLD))
    if k==4: line(ring(.17,10),.012,0xC2704A);o.append(fan(ring(.075,8)[:-1],.0335,0xC2704A))
    return o
def basalt(k,rng):
    """шестигранник: 0 и 1 целые со стёртым краем, 2 с выбитым углом, 3 расколотый с жаром в щели, 4 треснувший натрое"""
    C=(0x5F5567,0x55495E,0x6D6170,0x64596A,0x584D60);kw=dict(bevel=.045,mott=.08,tilt=.03,rough=.006,chip=.22,big=.07,step=.7,lite=1.26,dark=.42);P=np.array([np.array(p) for p in hexp(0,0,.368)]);o=[]
    def coal(L,w=.022): L=np.asarray(L);n=len(L);W=np.full(n,w);W[[0,-1]]*=.35;o.append(ribbon(L,W*1.5,.006,LAVA,.9));o.append(ribbon(L,W*.6,.009,HOTC,.95))
    if k==3:
        q=split(P,rng,.018);o+=[slab(a,.034,C[3],rng,**kw) for a in q]
        if split.seam is not None: coal(split.seam)
    elif k==4:
        for a in split(P,rng,.014):
            L=split.seam
            o+=[slab(b,rng.uniform(.028,.034),C[4],rng,**kw) for b in(split(a,rng,.010) if len(o)==0 else [a])]
            if L is not None: coal(L,.016)
    elif k==2:
        a=ccw(P);c=a[1];a0,a1=a[0]*.45+c*.55,a[2]*.50+c*.50;o.append(slab(np.vstack([a[:1],[a0],[a1],a[2:]]),.034,C[2],rng,**kw));t=c*.62+(a0+a1)/2*.38;o.append(slab(t+np.array([(.06,-.05),(.04,.06),(-.06,.05),(-.05,-.04)]),.024,C[4],rng,**{**kw,'bevel':.025}))
    else: o.append(slab(P,.034,C[k],rng,**kw))
    if k==0:
        for L in([(.27,.10),(.12,.05),(.05,.12),(-.10,.08)],[(-.12,-.30),(-.08,-.19),(-.15,-.10)]): o.append(ribbon(np.array(L),np.linspace(.008,.002,len(L)),.0352,0x2E2634))
    if k==1: o.append(ribbon(np.array([(-.29,.08),(-.14,.03),(-.02,.10),(.12,.05)]),[.002,.007,.006,.002],.0352,0x2E2634))
    return o
def grave(k,rng):
    C=(0x8C9390,0x7C8380,0x9AA096,0x868A92,0x90968C);kw=dict(bevel=.045,mott=.09,tilt=.07,rough=.010,chip=.30,step=.55,lite=1.14,dark=.42);P=poly(rng,(5,6,5,6,6)[k],(.45,.38,.36,.42,.44)[k],(.38,.36,.32,.34,.37)[k],.12,.6)
    o=[slab(q,.034,C[k],rng,**kw) for q in(split(P,rng,.014) if k>2 else [P])]
    if k==2: o.append(slab(poly(rng,5,.10,.08,.12)+np.array([.36,.24]),.024,C[0],rng,**{**kw,'bevel':.03}))
    if k in(0,3): a=rng.random()*6.28;tinge(o[0],rng,0x5E6E4A,np.array([np.cos(a),np.sin(a)])*.34,.24,.7)
    return o
KIND={0:forest,1:quarry,3:tile,4:basalt,5:grave}
def cob(l,k): s=S();rng=np.random.default_rng(3700+l*10+k);s.mesh(KIND[l](k,rng),.25,dist=.2);return s.save(f'cob{l}_{k}')
ALL={f'cob{l}_{k}':(cob,l,k) for l in KIND for k in range(N)}
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or ALL: f,*a=ALL[n];print(f(*a))
