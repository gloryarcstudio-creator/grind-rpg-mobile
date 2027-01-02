"""Огненная гора вблизи: мостовая с жаром в трещинах, мост, плавильня. Столбы, жерла и обсидиан лежат в basalt.py, огонь в чашах в strikes.py (fire_*).
scorch.py [имена] собирает только нужное."""
from molten import pool
from tombs import *
from own import EU
from titan import flame
ASHY=0xB9AAA6;BA=(0x5A505E,0x4B4352,0x665864,0x534A5C);HOTC,LAVA,SUN=0xFF8A22,0xFF5A14,0xFFC24A;WARMTH=np.array([1.38,.66,.42])
def prism(rng,pts,y0,y1,col,bev=.035,chips=1,tilt=(0,0),ash=.75,heat=.55,low=True,dust=ASHY):
    """кусок столба по контуру pts (x,z) от y0 до y1: стёртая кромка, сколы, пепел сверху. heat — до какой высоты камень прогрет от земли"""
    from scipy.spatial import ConvexHull,HalfspaceIntersection
    p=np.array(pts,float);c=p.mean(0);P=[];k=1-bev/np.linalg.norm(p-c,axis=1).mean()
    for y,q in((y0,1.),(y1-bev*.9,1.),(y1,k)): P+=[V(*((w-c)*q+c),y) for w in p]
    P=np.array(P)[:,[0,2,1]];P[:,1]+=(P[:,1]>y0+1e-6)*((P[:,0]-c[0])*tilt[0]+(P[:,2]-c[1])*tilt[1]);A=ConvexHull(P).equations;ex=[]
    for _ in range(chips):
        i=int(rng.integers(len(p)));d=V(p[i][0]-c[0],0,p[i][1]-c[1]);d/=np.linalg.norm(d);d=d+V(rng.uniform(-.4,.4),rng.uniform(.5,1.3),rng.uniform(-.4,.4));d/=np.linalg.norm(d);ex.append([*d,-((P@d).max()-rng.uniform(.03,.075))])
    if ex:
        X=HalfspaceIntersection(np.vstack([A,ex]),V(c[0],(y0+y1)/2,c[1])).intersections;X=np.unique(np.round(X,4),axis=0)
    else: X=P
    H=ConvexHull(X);v=X[H.vertices];ix={k_:i for i,k_ in enumerate(H.vertices)};f=np.array([[ix[k_] for k_ in t] for t in H.simplices]);nn=H.equations[:,:3]
    keep=nn[:,1]>-.9;f=f[keep];nn=nn[keep]
    fl=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*nn).sum(1)<0;f[fl]=f[fl][:,[0,2,1]];m=solid(RG,v,f,col,B,0,10);b=hexc(col);up=nn[:,1];side=np.abs(up)<.10
    turn_=.90+.20*np.abs(np.sin(np.arctan2(nn[:,2],nn[:,0])*1.5+c[0]*9));base=np.where(side[:,None],b*turn_[:,None],b*1.42);top=up>.93;base[top]=b*(1-ash)+hexc(dust)*ash;m.fc=np.clip(base,0,1)
    y=v[f][:,:,1];t=np.clip(1-y/heat,0,1)[...,None]**1.7*(~top)[:,None,None] if low else np.zeros(y.shape+(1,));dark=.80+.20*np.clip((y-y0)/(y1-y0+1e-6),0,1)[...,None];m.cc=np.clip(m.fc[:,None,:]*dark*(1-t)+(m.fc[:,None,:]*WARMTH+hexc(0x7A2410)*.42)*t,0,1);return m
hexp=lambda x,z,r,a=0:[(x+r*np.cos(a+k*np.pi/3),z+r*np.sin(a+k*np.pi/3)) for k in range(6)]
def coals(rng,ms,pts):
    """угли и осколки у подножия"""
    for k,(x,z,q) in enumerate(pts):
        hot=k%3!=2;m=rock(RG,V(x,q*.3,z),(q,q*.6,q*.85),(LAVA,HOTC,0x3E3744)[k%3],B,int(rng.integers(1e6)),EU(0,rng.uniform(0,180)),j=.2,sub=0)
        if hot: m.em[:]=.95
        ms.append(m)
def bridge():
    """мост через лаву: тёсаные плиты вровень с землёй, снизу подсвечены, парапет из сколотых камней, четыре столба с чашами огня"""
    import floor as FL
    s=S();rng=np.random.default_rng(8400);ms=[];T=[];z=-2.75;k=0;BR=(0x8E8088,0x7E7280,0x9A8A8C,0x746878)
    while z<2.70:
        d=min(rng.uniform(.50,.72),2.75-z);n=2+k%2;xs=np.linspace(-1.62,1.62,n+1);xs[1:-1]+=rng.uniform(-.14,.14,n-1)
        for q in range(n):
            P=FL.ccw(FL.inset(np.array([(xs[q],z),(xs[q+1],z),(xs[q+1],z+d),(xs[q],z+d)]),.018))
            for p in(FL.split(P,rng,.012) if rng.random()<.25 else [P]): m=FL.slab(p,rng.uniform(.026,.034),BR[int(rng.integers(4))],rng,bevel=.05,mott=.09,tilt=.05,chip=.4,step=.6,dark=.42);m.v[m.v[:,1]<0,1]=-.12;ms.append(m)
        z+=d;k+=1
    for sg in(-1,1):
        zz=-2.42
        while zz<2.40:
            l=min(rng.uniform(.42,.70),2.42-zz)
            if l>.12: b=PR.block(rng,(sg*1.76,.11,zz+l/2),(.17,.19+rng.uniform(-.03,.03),l/2-.010),BA[int(rng.integers(4))],.035,.6,turn(rng.uniform(-2,2)));ms.append(b);T.append(b)
            zz+=l
        for z0 in(-2.72,2.72):
            for y,h,w,c in((.12,.20,.27,BA[1]),(.44,.13,.22,BA[0]),(.68,.12,.215,BA[2])): ms.append(PR.block(rng,(sg*1.76,y,z0),(w,h-.004,w),c,.035,.6,turn(rng.uniform(-4,4))))
            ms+=[PR.block(rng,(sg*1.76,.84,z0),(.28,.05,.28),0xC98A32,.02,.4),rod(RG,[V(sg*1.76,.88,z0),V(sg*1.76,.95,z0),V(sg*1.76,1.04,z0),V(sg*1.76,1.05,z0)],[.12,.15,.24,.20],[0x2E2830,0x453C48],B,9,crease=20)]+carve([ms[-1]],(sg*1.76,.44,z0),(0,0,-1),MARK['tree'],.62,.026,0x2E2838,HOTC)
            ms.append(P_(rod(RG,[V(sg*1.76,.99,z0),V(sg*1.76,1.035,z0)],[.20,.12],[SUN,HOTC],B,9)))
    s.mesh(ms,.55,dist=.6);return s.save('bridge0')
def kiln():
    """плавильня: печь из рядов тёсаного камня в железных обручах, жерло смотрит вперёд, труба, мехи, жёлоб с металлом, наковальня"""
    s=S();rng=np.random.default_rng(8500);ms=[];rows=((-.05,.34,1.04,11),(.30,.33,1.06,11),(.64,.32,1.00,10),(.97,.30,.90,10),(1.28,.28,.75,8),(1.57,.24,.58,7),(1.82,.30,.42,6),(2.13,.30,.38,6),(2.44,.24,.36,6));K=(0x6E5B5C,0x5C4C52,0x7A6660,0x53464E);in_=lambda a,y,r_:abs(np.sin(a))*r_<.44 and np.cos(a)>0 and y<.74
    for q,(y,h,r_,n) in enumerate(rows):
        for k in range(n):
            a=(k+.5*(q%2))*2*np.pi/n;w=np.pi*r_/n
            if in_(a,y,r_): continue
            t=.17 if y<1.5 else .13;ms.append(PR.block(rng,(np.sin(a)*(r_-t),y+h/2,np.cos(a)*(r_-t)-(.10 if y>1.5 else .04*q/4)),(w*1.04-.006,h/2-.007,t+rng.uniform(-.01,.02)),K[int(rng.integers(4))],.030,.5,turn(np.degrees(a))))
    ms.append(rod(RG,[V(0,-.02,-.03),V(0,1.3,-.05),V(0,1.75,-.10),V(0,2.6,-.10)],[.80,.72,.36,.24],0x2A2028,B,9,crease=30))
    ms+=[rod(RG,[V(np.cos(a)*r_,y,np.sin(a)*r_-d) for a in np.linspace(0,2*np.pi,17)],[.034]*17,IRN,B,4,crease=14) for y,r_,d in((.97,1.015,.02),(1.82,.555,.09))]+[loft(RG,[ring(V(0,y,-.10),r_,10) for y,r_ in((2.62,.40),(2.80,.42),(2.82,.30),(2.70,.26))],[0xB8863A,0xD8A848],B,cap=False,crease=16),P_(rod(RG,[V(0,2.70,-.10),V(0,2.75,-.10)],[.29,.24],HOTC,B,9))]
    for i,a in enumerate(np.linspace(-.15,np.pi+.15,8)): ms.append(PR.block(rng,(np.cos(a)*.44,.42+np.sin(a)*.44,.96),(.105,.125,.15),(0x8C7672,0x6E5C60)[i%2],.03,.6,R.from_euler('z',np.degrees(a)-90,degrees=True)))
    ms.append(P_(sculpt(RG,[ell((0,.42,.84),(.38,.40,.17),LAVA,B,k=.02)],.06,90)));coals(rng,ms,((-.30,1.20,.08),(.28,1.16,.10),(-.52,1.24,.07),(.46,1.34,.06)))
    ms+=[PR.block(rng,(.02,.07,1.46),(.21,.07,.38),BA[1],.03,.5),P_(loftbox3(RG,V(.02,.146,1.46),V(.120,.010,.35),SUN,B))]
    bw=V(1.28,.52,.15);W2=0x5A3A2A;ms+=[loft(RG,[np.array([bw+V(.02+.42*u,np.sin(a)*(.10+.26*u),np.cos(a)*(.08+.17*u)) for a in np.arange(8)*np.pi/4]) for u in(0,.25,.5,.75,1)],[0x7A4A32,0x4A2C20,0x7A4A32,0x4A2C20],B,crease=14),rod(RG,[bw+V(-.30,-.06,0),bw+V(.04,0,0)],[.045,.060],IRN,B,6),rod(RG,[bw+V(.45,-.52,0),bw+V(.45,.35,0),bw+V(.78,.52,0)],[.045,.045,.035],W2,B,5)]
    an=V(-1.30,0,.35);ms+=[rod(RG,[an,an+V(0,.38,0)],[.21,.18],W2,B,8,crease=22),loftbox3(RG,an+V(0,.46,0),V(.11,.08,.10),IRN,B),loftbox3(RG,an+V(0,.58,0),V(.22,.055,.12),IRN2,B),rod(RG,[an+V(-.20,.59,0),an+V(-.42,.61,0)],[.085,.004],IRN2,B,5,crease=16),P_(loftbox3(RG,an+V(.05,.648,.0),V(.14,.012,.022),HOTC,B))]
    s.mesh(ms,.6,dist=.7);pool(s,(0,2.755,-.10),.29,n=14,seed=3);return s.save('kiln0')
ALL=dict(bridge0=(bridge,),kiln0=(kiln,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
