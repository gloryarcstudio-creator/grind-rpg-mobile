"""Знойные пески вблизи (скалы, арка и каменный гриб лежат в canyon.py, терновые корни и каменная кошка в briar.py): агавы, городская стена из
терракоты и древняя дорога из глазурованных плиток.
dunes.py [имена] собирает только нужное; потом shades.py (thorn)."""
from quarry import *
import trimesh
from road import flat,poly
from skimage import measure
import fast_simplification
TER,TER2,ROS,CRM,PLM,OCH=0xA8553E,0x984838,0xC07C5C,0xE8CBA0,0x7A444A,0xD09A62;DUNE=0xEBCFA6;TEAL,TEAL2,DEEP,DEEP2,GLD=0x3A918E,0x54A9A2,0x2A6278,0x3A7C92,0xE2A83C
smin=lambda a,b,k:np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)
def gauge(seed,n,flat=False):
    """гранёная мера вместо круглой: расстояние меряется до многогранника, поэтому у скалы ровные сколы, а не валики"""
    rng=np.random.default_rng(seed)
    if flat: a=(np.arange(n)+rng.uniform(-.30,.30,n))*2*np.pi/n;N=np.c_[np.cos(a),np.zeros(n),np.sin(a)]
    else: N=PR.fib(n)+rng.normal(size=(n,3))*.22;N/=np.linalg.norm(N,axis=1)[:,None]
    w=rng.uniform(.82,1.02,n);return lambda q:(q@(N/w[:,None]).T).max(1)
def egg(p,c,r,g): return (g((p-np.array(c))/np.array(r))-1)*min(r)
def tube(p,a,b,ra,rb,g): a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);return g(p-a-t[:,None]*d)-(ra+(rb-ra)*t)
def shards(rng,ms,L):
    for x,z,q in L: ms.append(PR.boulder((x,q*.45,z),(q,q*.6,q*.85),(TER,ROS,OCH,PLM)[int(rng.integers(4))],int(rng.integers(1e6)),EU(0,rng.uniform(0,360)),cuts=9)[0])
def sandwall(i):
    """городская стена: терракота, пояс изразцов, светлый карниз и зубцы уступами. Звено идёт вдоль z"""
    C=(0xB25A3C,0xA04C34,0xC26C48,0x8E4236);s=S();rng=np.random.default_rng(990+i);ms=[];y=-.04
    for k,(h,n) in enumerate(((.46,2),(.40,3),(.40,2))): ms+=PR.course(rng,y,h,.47-.02*k,n,C,shift=k+i);y+=h
    ms+=[loftbox3(RG,V(0,y+.075,-.435+.29*k),V(.458,.066,.138),(TEAL,GLD,DEEP,CRM)[(k+2*i)%4],B) for k in range(4)];y+=.15
    ms+=PR.course(rng,y,.15,.54,3,(0xE8CDA0,0xDDBC8C),bev=.035,chip=.6);y+=.15
    if i==0:       # два зубца уступами
        for g in(-1,1): ms+=[PR.block(rng,(0,y+.13,g*.30),(.34,.13,.215),C[2],.03,.5,None,True),PR.block(rng,(0,y+.35,g*.30),(.31,.09,.120),0xE8CDA0,.03,.5,None,True)]
    else:          # широкий зубец с глазурованным солнцем
        ms+=[PR.block(rng,(0,y+.16,0),(.34,.16,.40),C[2],.035,.6,None,True),PR.block(rng,(0,y+.41,0),(.31,.09,.24),0xE8CDA0,.03,.6,None,True)]
        for g in(-1,1): ms.append(rod(RG,[V(g*.33,y+.17,0),V(g*.365,y+.17,0)],[.125,.105],GLD,B,8,crease=20));ms.append(rod(RG,[V(g*.36,y+.17,0),V(g*.385,y+.17,0)],[.060,.045],TEAL,B,6,crease=20))
    s.mesh(ms,.75,moss=(DUNE,.88,3.),dist=.5);return s.save(f'sandwall{i}')
def blade(ms,p,az,L,W,lift,curl,c,edge,n=6):
    """мясистый лист агавы: жёлоб сверху, киль снизу, светлая кайма и бурый шип на конце"""
    d=V(np.cos(az),0,np.sin(az));x=V(-d[2],0,d[0]);C=[];U=[];a=lift;q=np.array(p,float)
    for i in range(n): C.append(q.copy());U.append(-d*np.sin(a)+V(0,np.cos(a),0));q=q+(d*np.cos(a)+V(0,np.sin(a),0))*L/(n-1);a+=curl/(n-1)
    w=W*np.array([.62,.96,1.,.80,.46,.02]);v=[];f=[];k=[];b=hexc(c);e=hexc(edge)
    for i in range(n): u=U[i];v+=[C[i]-x*w[i]+u*w[i]*.42,C[i]-x*w[i]*.80+u*w[i]*.30,C[i]+u*w[i]*.02,C[i]+x*w[i]*.80+u*w[i]*.30,C[i]+x*w[i]+u*w[i]*.42,C[i]-u*w[i]*.44]
    for i in range(n-1):
        t=(i+.5)/(n-1);tip=i==n-2
        for j,(g,col) in enumerate(((0,e),(1,b*(.80+.34*t)),(2,b*(.92+.34*t)),(3,e*.96),(4,b*(.52+.2*t)),(5,b*(.46+.2*t)))):
            h=(g+1)%6;o=i*6;f+=[[o+g,o+h,o+6+h],[o+g,o+6+h,o+6+g]];k+=[hexc(0x7A3E30) if tip and j in(0,1,2,3) else col]*2
    v=np.array(v);f=np.array(f);m0=np.array(C);ce=v[f].mean(1);ax_=np.array([m0[np.linalg.norm(m0-z,axis=1).argmin()] for z in ce])-np.array([U[np.linalg.norm(m0-z,axis=1).argmin()] for z in ce])*W*.10
    nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);top=np.array([j%12<8 for j in range(len(f))]);up=(nn*np.array([U[np.linalg.norm(m0-z,axis=1).argmin()] for z in ce])).sum(1);bad=np.where(top,up<0,up>0);f[bad]=f[bad][:,::-1];m=solid(RG,v,f,c,B,0,12);m.fc=np.clip(np.array(k),0,1);ms.append(m)
def agave(i):
    """агава: розетка сизых листьев со светлой каймой, у второй высокая стрелка с жёлтыми соцветиями"""
    s=S();rng=np.random.default_rng(9160+i);ms=[];CC=((0x74B4A2,0x62A294,0x88C2AC),(0x90B66A,0x7CA65C,0xA6C67A))[i];n=0
    for ring_,(m,L,lift,curl,W) in enumerate(((9,1.02,.16,.62,.150),(8,.92,.52,.55,.145),(6,.78,.92,.36,.125),(4,.60,1.25,.16,.095))):
        for j in range(m): az=j*2*np.pi/m+ring_*.42+rng.uniform(-.10,.10);blade(ms,V(np.cos(az)*.10,.02+.05*ring_,np.sin(az)*.10),az,L*rng.uniform(.88,1.08)*(1-.1*i),W,lift+rng.uniform(-.06,.08),curl,CC[(j+ring_)%3],0xE4DC9A);n+=1
    if i:
        P=[V(0,.1,0),V(.03,.9,.02),V(.0,1.7,-.02),V(.07,2.45,.0)];ms.append(rod(RG,P,[.060,.050,.040,.018],[0x9AA85C,0xA8AE60,0xB8B868],B,6,crease=30))
        for k in range(9):
            t=.42+.062*k;y=.1+2.35*t;a=k*2.4;l=.42*(1.12-t)+.10;b=V(.03,y,0);e=b+V(np.cos(a)*l,.10,np.sin(a)*l);ms.append(rod(RG,[b,(b+e)/2+V(0,-.01,0),e],[.018,.014,.012],0xA8AE60,B,4));PR.bloom(s,e+V(0,.01,0),V(np.cos(a)*.25,1,np.sin(a)*.25),.135*rng.uniform(.9,1.15),7,(0xF2B632,0xFFD25A)[k%2],0xE08A1E,rows=2,cup=.45,wide=1.2)
        PR.bloom(s,V(.07,2.46,0),V(.1,1,0),.13,7,0xFFD25A,0xE08A1E,rows=2,cup=.7,wide=1.2)
    s.mesh(ms,.7,dist=.45);return s.save(f'thorn{i+1}')
def pebbles():
    """камешки: осколки полосатых скал и редкий черепок глазури"""
    s=S();rng=np.random.default_rng(9180);ms=[]
    for k in range(7): a,q,z=k*2.4,.48*np.sqrt((k+.4)/7),rng.uniform(.055,.125);ms.append(chip(rng,np.cos(a)*q,np.sin(a)*q,z,(TER,CRM,ROS,OCH,PLM,CRM,ROS)[k]))
    m=PR.block(rng,(.18,.03,-.30),(.07,.014,.055),TEAL,.008,.8,R.from_euler('yz',(35,10),degrees=True));ms.append(m);s.mesh(ms,.5);return s.save('pebbles3')
ALL=dict(thorn1=(agave,0),thorn2=(agave,1),sandwall0=(sandwall,0),sandwall1=(sandwall,1),pebbles3=(pebbles,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
