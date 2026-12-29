"""Башня боссов: сама башня у первого лагеря (spire, запертая дверь spiredoor) и площадка на её вершине
(roofwall — стена, уходящая вниз; сами площадки шести боссов в summit.py).
spire.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from desert import *
from props import *
ST=(0x7C8590,0x6C7580,0x8B9296,0x5F6873);DK=0x424A54;GOLD=0xD6A03E;GOLD2=0xB9822F;IRON=0x3A3540;WOOD=0x6B452B;WOOD2=0x563622;RED=0xA8323A;RED2=0x7E242E;WARM=0xFFC46A
def yaw(a): return R.from_euler('y',90-np.degrees(a),degrees=True)
def P3(a,r,y): return V(np.cos(a)*r,y,np.sin(a)*r)
def slab(rng,r0,r1,a0,a1,y0,y1,col,n=3,jit=.10,em=0):
    """плита-долька: верх со скошенным краем"""
    aa=np.linspace(a0,a1,n+1);b=.035;v=[];f=[]
    for (q0,q1,yy,da) in((r0,r1,y0,0),(r0,r1,y1-b,0),(r0+b,r1-b,y1,b)):
        for i,q in enumerate(aa): t=q+(da/max(r1,.3) if i==0 else -da/max(r1,.3) if i==n else 0);v+=[P3(t,q0,yy),P3(t,q1,yy)]
    k=2*(n+1)
    for L in(0,1):
        o=L*k
        for i in range(n): p=o+i*2;f+=[[p,p+2,p+2+k],[p,p+2+k,p+k],[p+1,p+3,p+3+k],[p+1,p+3+k,p+1+k]]
        for p in(o,o+k-2): f+=[[p,p+1,p+1+k],[p,p+1+k,p+k]]
    for i in range(n): p=2*k+i*2;f+=[[p,p+2,p+3],[p,p+3,p+1]]
    v=np.array(v);f=np.array(f);mid=v.mean(0);c=v[f].mean(1);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(nn*(c-mid)).sum(1)<0;f[bad]=f[bad][:,::-1]
    return M(v,f,np.tile(hexc(col)*(1+(rng.random()-.5)*2*jit),(len(f),1)),wrow(RG,len(v),B),np.full(len(f),float(em)),14)
def brick(rng,c,h,rot,col,j=.05,top=False):
    """тёсаный камень без задней стороны: h — половины ширины, высоты и глубины, лицо смотрит на +z своего поворота"""
    x,y,z=h;b=min(x,y)*.28;v=[[sx*x,sy*y,-z] for sy in(-1,1) for sx in(-1,1)]+[[sx*x,sy*y,z-b] for sy in(-1,1) for sx in(-1,1)]+[[sx*(x-b),sy*(y-b),z] for sy in(-1,1) for sx in(-1,1)]
    v=np.array(v)*(1+(rng.random((12,1))-.5)*2*j)+(rng.random((12,3))-.5)*2*j*min(x,y,z)*.8;f=[]
    for o in(0,4): f+=[[o+a,o+b_,o+4+b_] for a,b_ in((0,1),(1,3),(3,2),(2,0))]+[[o+a,o+4+b_,o+4+a] for a,b_ in((0,1),(1,3),(3,2),(2,0))]
    f+=[[8,9,11],[8,11,10]];f=np.array(f);t=v[f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);bad=(n*(t.mean(1)-v.mean(0))).sum(1)<0;f[bad]=f[bad][:,::-1]
    fc=np.tile(hexc(col),(len(f),1));return M(rot.apply(v)+np.array(c),f,np.clip(fc,0,1),wrow(RG,12,B),np.zeros(len(f)),24)
def course(rng,ms,y,h,r,n,skip=None,off=0.,cs=ST,deep=.34,j=.06,seed=0):
    """ряд тёсаных камней по кругу; skip(угол) — где камня нет"""
    for i in range(n):
        a=(i+off)*2*np.pi/n
        if skip and skip(a,y): continue
        w=np.pi*r/n*.97;ms.append(brick(rng,P3(a,r-deep*.5,y),(w,h*.485,deep*.5+rng.uniform(0,.05)),yaw(a),tuple_mix(cs[int(rng.integers(len(cs)))],rng.uniform(.86,1.14)),j))
def arch(rng,ms,w,h,z,n=9,col=ST[2],t=.26,deep=.24):
    """каменный обвод двери: столбы и клинья свода, лицом на -z"""
    for sg in(-1,1):
        for k in range(4): ms.append(rock(RG,V(sg*(w+t*.45),h*(k+.5)/4,z),(t*.62,h/8*1.02,deep),tuple_mix(col,rng.uniform(.9,1.1)),B,700+k+9*sg,j=.05,bev=.5))
    for k in range(n):
        a=(k+.5)/n*np.pi;ms.append(rock(RG,V(np.cos(a)*(w+t*.45),h+np.sin(a)*(w+t*.45),z),(t*.62,(w+t)*np.pi/n*.5,deep*(1.25 if k==n//2 else 1)),GOLD if k==n//2 else tuple_mix(col,rng.uniform(.9,1.1)),B,730+k,R.from_euler('z',np.degrees(a),degrees=True),j=.05,bev=.5))
def archfill(w,h,z,col,em=0,n=12):
    """плоская заливка проёма"""
    p=[V(-w,0,z),V(w,0,z)]+[V(np.cos(a)*w,h+np.sin(a)*w,z) for a in np.linspace(0,np.pi,n)];v=np.array(p);c=len(v);v=np.vstack([v,V(0,h*.7,z)]);o=list(range(c));f=np.array([[o[i],o[(i+1)%c],c] for i in range(c)])
    nn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if nn[2]<0 else f[:,::-1];return M(v,f,np.tile(hexc(col),(len(f),1)),wrow(RG,len(v),B),np.full(len(f),float(em)),10)
def window(rng,ms,a,y,r,k=1.):
    """узкое окно со светом внутри"""
    q=yaw(a);T=lambda p:q.apply(V(*p)*k)+P3(a,r,y)
    v=np.array([T(p) for p in((-.13,-.26,.05),(.13,-.26,.05),(.13,.18,.05),(0,.34,.05),(-.13,.18,.05))]);f=np.array([[0,1,2],[0,2,3],[0,3,4]]);n=np.cross(v[1]-v[0],v[2]-v[0]);f=f if n@P3(a,1,0)>0 else f[:,::-1]
    ms.append(M(v,f,np.tile(hexc(WARM),(3,1)),wrow(RG,5,B),np.full(3,.95),10))
    for p,h_ in(((-.21,-.03,.03),(.08,.32,.09)),((.21,-.03,.03),(.08,.32,.09)),((0,-.34,.05),(.30,.07,.13)),((-.11,.36,.03),(.15,.075,.09)),((.11,.36,.03),(.15,.075,.09))):
        rot=q*R.from_euler('z',(40 if p[0]<0 else -40) if p[1]>.3 else 0,degrees=True);ms.append(rock(RG,T(p),V(*h_)*k,tuple_mix(ST[2],rng.uniform(.9,1.08)),B,int(rng.integers(1e6)),rot,j=.05,bev=.5))
def banner(ms,x,y,z,L,w):
    """полотнище с золотой каймой и черепом"""
    n=6;v=[];f=[];c=[]
    for i in range(n+1):
        u=i/n;b=.05*np.sin(u*5+x);wd=w*(1-.06*u)
        v+=[V(x-wd,y-L*u+(0 if i<n else .16),z-b),V(x,y-L*u-(0 if i<n else .10),z-b-.02),V(x+wd,y-L*u+(0 if i<n else .16),z-b)]
    for i in range(n):
        for j in(0,1): p=i*3+j;f+=[[p,p+1,p+4],[p,p+4,p+3]];c+=[hexc(GOLD if i==0 else RED if (i+j)%2 else RED2)]*2
    v=np.array(v);f=np.array(f);nn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if nn[2]<0 else f[:,::-1];ms.append(M(v,f,np.array(c),wrow(RG,len(v),B),np.zeros(len(f)),30))
    ms.append(rod(RG,[V(x-w-.10,y+.02,z),V(x+w+.10,y+.02,z)],[.035,.035],WOOD2,B,5))
    q=V(x,y-L*.45,z-.10);ms.append(rock(RG,q,(.13,.115,.05),0xE9DCC0,B,61,j=.05,sub=2,bev=.9));ms.append(rock(RG,q-V(0,.13,0),(.075,.05,.04),0xD8C8A6,B,62,j=.05,bev=.7))
    for sg in(-1,1): ms.append(rock(RG,q+V(sg*.055,.005,-.045),(.034,.036,.02),0x2A2028,B,63,j=.02,bev=.9))
def spire():
    s=S();rng=np.random.default_rng(1800);ms=[];door=lambda a,y:abs((a-1.5*np.pi+np.pi)%(2*np.pi)-np.pi)<.42 and y<2.15
    # основание: валуны и две ступени к двери
    for i in range(17):
        a=i*2*np.pi/17+.1
        if door(a,0): continue
        ms.append(rock(RG,P3(a,2.42+rng.uniform(-.06,.08),.12),(.36+.12*rng.random(),.30+.16*rng.random(),.30),tuple_mix(ST[3],rng.uniform(.85,1.05)),B,40+i,yaw(a),j=.14))
    for k in range(3): ms.append(rock(RG,V(0,.06+.10*k,-2.86+.22*k),(.98-.10*k,.10,.34),tuple_mix(ST[2],1-.05*k),B,90+k,j=.04,bev=.45))
    # ствол: сужается кверху, ряды камней вразбежку
    y=.32;k=0
    core=[ring((0,q,0),r_-.10,20) for q,r_ in((0,2.2),(2.2,2.02),(4.4,1.84),(5.1,1.80))];ms.append(loft(RG,core,[0x343A42]*3,B,crease=30))
    while y<4.75:
        r_=2.24-.095*y;h=.50-.012*k;course(rng,ms,y,h,r_,15-(k>4),door,.5*(k%2),seed=100+k*30);y+=h*.985;k+=1
    # золотой поясок и выступающая вершина с зубцами
    ms.append(loft(RG,[ring((0,q,0),r_,22) for q,r_ in((4.72,1.80),(4.76,1.95),(4.90,1.95),(4.95,1.80))],[GOLD2,GOLD,GOLD2],B,crease=20))
    for i in range(14): a=i*2*np.pi/14;ms.append(brick(rng,P3(a,1.95,5.14),(.11,.24,.26),yaw(a),ST[1]))
    course(rng,ms,5.50,.34,2.32,16,seed=560,deep=.40);ms.append(loft(RG,[ring((0,5.34,0),2.05,20),ring((0,5.62,0),2.05,20)],[0x565E68],B,crease=20))
    for r0,r1,n in((.86,1.44,11),(1.47,2.10,17)):
        for j in range(n): ms.append(slab(rng,r0,r1,j*2*np.pi/n+.02,(j+1)*2*np.pi/n-.02,5.56,rng.uniform(5.64,5.665),(0x8E969E,0x828A93,0x9A9FA2)[int(rng.integers(3))],2,.05))
    for i in range(10): a=(i+.5)*2*np.pi/10;ms.append(rock(RG,P3(a,2.12,5.92),(.36,.30,.19),tuple_mix(ST[i%3],1.05),B,600+i,yaw(a),j=.06,bev=.5))
    # чаша с огнём на вершине
    ms.append(loft(RG,[ring((0,q,0),r_,14) for q,r_ in((5.60,.70),(5.72,.46),(6.02,.34),(6.20,.62),(6.42,.92),(6.52,.98),(6.52,.84),(6.36,.74))],[IRON,DK,IRON,DK,GOLD2,GOLD,IRON],B,crease=25))
    for i in range(18): a=rng.random()*6.28;q=.66*np.sqrt(rng.random());ms.append(rock(RG,P3(a,q,6.36+.06*rng.random()),(.15,.09,.13),(0xFF6A1E,0xFF9A30,0x5A2A1C)[i%3],B,640+i,em=.9 if i%3<2 else 0,sub=0))
    for i in range(4): a=(i+.5)*np.pi/2;ms.append(rod(RG,[P3(a,.80,6.30),P3(a,1.12,6.62),P3(a,1.10,7.02),P3(a,.92,7.22)],[.07,.085,.055,.008],[IRON,DK,GOLD2],B,5,crease=30))
    # дверной проём, окна, полотнища, рога над аркой
    ms.append(archfill(.62,1.36,-1.96,0x1E1824));arch(rng,ms,.62,1.36,-2.10)
    for a in(1.5*np.pi-.80,1.5*np.pi+.80): window(rng,ms,a,3.05,1.96)
    window(rng,ms,1.5*np.pi,4.12,1.86,1.1)
    for a in(.35,1.6,2.8): window(rng,ms,a,3.4,1.93)
    banner(ms,-1.02,3.0,-1.90,1.50,.30);banner(ms,1.02,3.0,-1.90,1.50,.30)
    sk=V(0,2.62,-2.18);ms.append(rock(RG,sk,(.30,.27,.20),0xE4D6B8,B,801,j=.05,sub=2,bev=.85));ms.append(rock(RG,sk+V(0,-.27,-.03),(.18,.13,.13),0xCDBD9A,B,802,j=.05,bev=.7))
    for sg in(-1,1): ms.append(rock(RG,sk+V(sg*.125,-.01,-.165),(.075,.08,.05),0x2A1A20,B,803,j=.03,bev=.9));ms.append(rod(RG,[sk+V(sg*.24,.12,0),sk+V(sg*.60,.22,-.03),sk+V(sg*.80,.52,-.06),sk+V(sg*.72,.84,-.08)],[.10,.085,.05,.006],[0x5A4A3E,0x8A745C,0xC9B48A],B,6,crease=30))
    s.mesh(ms,.75,moss=(0x5E7C38,.70,1.3),dist=.7);return s.save('spire')
def spiredoor():
    """створки, засов и замок: висят, пока Шатун жив"""
    s=S();rng=np.random.default_rng(1810);ms=[]
    for sg in(-1,1):
        for k in range(3): x=sg*(.10+.20*k);h=1.36+np.sqrt(max(0,.62**2-x*x))*.98;ms.append(loftbox3(RG,V(x,h*.5+.02,-2.03),V(.095,h*.5,.05),tuple_mix((WOOD,WOOD2,0x74492E)[k],rng.uniform(.92,1.08)),B))
    for y in(.42,1.42): ms.append(loftbox3(RG,V(0,y,-2.095),V(.60,.055,.025),IRON,B))
    for y in(.42,1.42):
        for x in(-.5,-.3,-.1,.1,.3,.5): ms.append(rock(RG,V(x,y,-2.13),(.026,.026,.02),0x8C8494,B,5,j=.02,bev=.9))
    ms.append(loftbox3(RG,V(0,.94,-2.16),V(.74,.075,.06),0x7A4E2D,B));ms.append(rock(RG,V(0,.90,-2.27),(.15,.13,.06),GOLD,B,7,j=.03,bev=.45));ms.append(rod(RG,[V(-.09,1.00,-2.27),V(-.08,1.15,-2.27),V(0,1.21,-2.27),V(.08,1.15,-2.27),V(.09,1.00,-2.27)],[.025]*5,0xB8B0C0,B,5));ms.append(rock(RG,V(0,.90,-2.335),(.028,.045,.012),0x2A2028,B,8,j=.02))
    s.mesh(ms,.55,dist=.3);return s.save('spiredoor')
def roofwall():
    """башня под площадкой: выступ на каменных кронштейнах, ряды кладки и светлые окна, книзу тонет в тумане"""
    s=S();rng=np.random.default_rng(1830);ms=[];MIST=hexc(0x7FA0C4)
    ms.append(loft(RG,[ring((0,q,0),r_,48) for q,r_ in((-.10,9.40),(-.55,9.40),(-.60,8.75),(-15,8.2))],[ST[3],DK,0x565E68],B,cap=False,crease=20))
    for i in range(40): a=(i+.5)*2*np.pi/40;ms.append(brick(rng,P3(a,9.0,-.92),(.20,.42,.42),yaw(a),tuple_mix(ST[1],.94)))
    front=lambda a,y:np.sin(a)>.42   # со спины стены не видно
    for k in range(13): course(rng,ms,-1.75-k*.98,.96,8.86-.045*k,34,front,.5*(k%2),seed=3100+k*50,deep=.42)
    for k,(a,y) in enumerate(((-.62,-3.2),(-1.25,-4.6),(-1.95,-3.4),(-2.6,-4.8),(-.95,-7.2),(-1.65,-7.8),(-2.25,-7.0))): window(rng,ms,a,y,8.80,2.1)
    for m in ms:
        y=m.v[m.f].mean(1)[:,1];k=np.clip((-1.2-y)/10.5,0,.96)[:,None];m.fc=m.fc*(1-k)+MIST*k
    s.mesh(ms,.5,dist=.8);return s.save('roofwall')
def one(n): return globals()[n]()
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:] or ['spire','spiredoor','roofwall']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
