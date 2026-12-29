"""Уборы стрелков и огнепоклонника. Все пятеро ходили в одинаковых гладких капюшонах, сверху от них был виден один цветной шар.
Теперь силуэт у каждого свой: на лесном стрелке капюшон из листьев и гнездо с яйцами, на ледяном шапка-лиса с хвостом,
у пепельного стрелка горящий гребень, у огнепоклонника венец из свечей, у костяного лучника череп оленя с рогами."""
from sculpt import *
from titan import flame
from backs import hit,un
from hats import shell,ell_ring,HB
from helms import stud
import fur
def way(yaw,el): y,e=np.radians(yaw),np.radians(el);return V(np.sin(y)*np.cos(e),np.sin(e),np.cos(y)*np.cos(e))      # yaw 0 — лицо, el 90 — темя
def leaf(r,p,n,d,L,W,c,both=False,vein=.82,bone=HB,lift=.22):
    """лист на поверхности: круглые бока, острый конец, одна половина светлее; n наружу, d куда смотрит кончик"""
    n=un(n);d=un(d-n*(d@n));x=np.cross(n,d);e=un(d+n*lift);q=lambda a,s,z=0.: p+e*L*a+x*W*s+n*W*z
    v=np.array([q(0,0),q(.30,.92,-.10),q(.66,.80,-.12),q(1.,0,-.05),q(.66,-.80,-.12),q(.30,-.92,-.10),q(.42,0,.16)]);f=[[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6]];h=hexc(c);C=[np.clip(h*k,0,1) for k in(1.10,1.16,1.12,vein,vein*.95,vein)]
    if np.cross(v[1]-v[0],v[6]-v[0])@n<0: f=[a[::-1] for a in f]
    if both: f=f+[a[::-1] for a in f];C=C+[k*.62 for k in C]
    return M(v,np.array(f),np.array(C),wrow(r,7,bone),None,8)
# --- лесной стрелок: листья лежат рядами, как черепица, на макушке гнездо
def leafy(r,cw,c=V(0,1.745,-.03),cols=(0xC2432A,0xD8642A,0xA8362A,0xE0923A,0xC2432A,0x7E8F3C,0xD8642A,0x96302A),egg=0x8FD6E4):
    rng=np.random.default_rng(4);o=[];k=0
    for el,m,L in((-24,11,.120),(-4,12,.120),(17,12,.115),(38,11,.110),(58,8,.100)):
        for i in range(m):
            yw=(i+.5*(k%2)+rng.uniform(-.16,.16))*360/m;a=(yw+180)%360-180
            if abs(a)<(62 if el<30 else 0): continue
            d=way(a,el+rng.uniform(-3,3));p=hit(cw,c,d)+d*.004;down=V(0,-1,0)*1.0+d*.0+V(rng.uniform(-.25,.25),0,rng.uniform(-.25,.25))
            if el>50: down=un(V(d[0],-.25,d[2]))+V(rng.uniform(-.2,.2),0,rng.uniform(-.2,.2))
            o.append(leaf(r,p+V(0,.030,0),un(d+V(0,.10,0)),down,L*rng.uniform(.92,1.12),L*.46,cols[(i*3+k*5)%len(cols)],el<0 or abs(a)<75,lift=.30))
        k+=1
    for i in range(9):      # козырёк из листьев над лицом
        a=-60+i*15;d=way(a,46-6*abs(a)/60);p=hit(cw,c,d)+d*.006
        if np.linalg.norm(p-c)>.12: o.append(leaf(r,p,un(d+V(0,.3,.2)),un(V(np.sin(np.radians(a))*.9,-.42,np.cos(np.radians(a)))),.098,.046,cols[(i*2+1)%len(cols)],True,lift=.10))
    t=hit(cw,c,(0,1,-.10))+V(0,-.012,0);tw=(0x6B4A2E,0x8A6440,0x54392A,0xA57C50)
    for i in range(26):     # прутья гнезда
        a=i*2.399;R=.092+.020*((i%3)-1);y=.012+.052*(i/26);e=V(np.cos(a),0,np.sin(a));s=V(-e[2],0,e[0])*(1 if i%2 else -1);L=.105*rng.uniform(.8,1.15);m=t+e*R+V(0,y,0);u=rng.uniform(-.22,.30)
        o.append(rod(r,[m-s*L*.62-e*.030+V(0,-.012,0),m+e*.010,m+s*L*.70-e*.004+V(0,L*u,0)],[.012,.013,.005],tw[i%4],HB,4,crease=30))
    o.append(shell(r,[np.c_[np.cos(q:=np.arange(9)*2*np.pi/9)*R,np.full(9,y),np.sin(q)*R]+t for y,R in((.062,.088),(.034,.070),(.026,.004))],lambda a,u,i:0x4A3424 if i else 0x7A5838,20,None,True))
    for x,z,q in((-.032,.012,.4),(.030,.020,-.3),(.002,-.034,1.2)): o.append(sculpt(r,[ell(t+V(x,.058,z),(.027,.036,.027),egg,HB)],.011,90,crease=60))
    return o
# --- ледяной стрелок: шапка из лисы, морда над лбом, уши, пушистый хвост до пояса
def foxhat(r,fu=0xE2762A,dk=0xB4521E,wh=0xF8EFE2,bl=0x2C2226):
    y0=1.752;c=V(0,y0,-.004);o=[]
    b=[ell(c+V(0,.028,-.010),(.156,.142,.170),fu,HB,k=.03),ell(c+V(0,.120,.062),(.104,.072,.096),fu,HB,k=.04)]
    b+=[cone(c+V(0,.112,.110),c+V(0,.078,.262),.062,.024,fu,HB,k=.03),ell(c+V(0,.066,.190),(.040,.028,.074),wh,HB,k=.02)]
    b+=[ell(c+V(s*.074,.048,.096),(.044,.042,.052),wh,HB,k=.02) for s in(-1,1)]
    b+=[ell(c+V(0,-.060,.070),(.128,.128,.170),fu,HB,k=.02,sub=True),ell(c+V(0,-.130,-.02),(.170,.090,.20),fu,HB,k=.02,sub=True)]
    o.append(sculpt(r,b,.0155,820,crease=34))
    o.append(sculpt(r,[ell(c+V(0,.084,.268),(.023,.018,.018),bl,HB)],.009,70,crease=60))
    for s in(-1,1):
        o.append(rod(r,[c+V(s*.036,.128,.170),c+V(s*.062,.146,.140),c+V(s*.094,.126,.112)],[.004,.015,.004],bl,HB,4))     # глаз закрыт: шапка спит
        a=c+V(s*.082,.140,.010);t=c+V(s*.142,.300,-.006);f=V(s*.25,.10,1);
        w=un(np.cross(t-a,f));F=un(f);T=t-a;v=np.array([a-w*.056,a+w*.056,a-F*.050,t]);q=[[0,1,3],[1,2,3],[2,0,3],[0,2,1]];g=v.mean(0)
        q=[k if np.cross(v[k[1]]-v[k[0]],v[k[2]]-v[k[0]])@(v[k].mean(0)-g)>0 else k[::-1] for k in q];o.append(M(v,np.array(q),np.array([hexc(k) for k in(fu,dk,dk,dk)]),wrow(r,4,HB),None,10))
        N_=un(np.cross(v[q[0][1]]-v[q[0][0]],v[q[0][2]]-v[q[0][0]]));v=np.array([a-w*.034+T*.06,a+w*.034+T*.06,a+T*.66])+N_*.004;k=[0,1,2] if np.cross(v[1]-v[0],v[2]-v[0])@N_>0 else [0,2,1];o.append(M(v,np.array([k]),np.array([hexc(wh)]),wrow(r,3,HB),None,10))
        m=a+T*.64-F*.012;o.append(rod(r,[m,t+un(T)*.012],[.027,.002],bl,HB,5,crease=10))
    tuft=lambda p,n,d,L,W,l,k: (lambda q:M(q[0],q[1],q[2],wrow(r,len(q[0]),k),None,24,np.array(q[3]),np.array(q[4])))
    def hair(p,n,d,L,W,col,bone=HB,lift=.24): v,f,a1,a2,a3=fur.tuft(p,un(n),d,L,W,lift,hexc(col),fur.WARM);return M(v,f,a1,wrow(r,len(v),bone),None,24,np.array(a2),np.array(a3))
    for i in range(17):     # опушка по краю: белая у щёк, рыжая сзади
        a=np.radians(62+i*236/16);e=V(np.sin(a),0,np.cos(a));p=c+V(e[0]*.150,-.030-.030*(1-abs(np.cos(a/2)))*0,e[2]*.164);o.append(hair(p,e,V(0,-1,0)+e*.25,.098,.044,wh if i<3 or i>13 else (fu,dk)[i%2]))
    for el,m in((14,12),(38,10),(62,7)):
        for i in range(m):
            a=np.radians(88+(i+.5*(m==10))*184/(m-1));e=V(np.sin(a)*np.cos(np.radians(el)),np.sin(np.radians(el)),np.cos(a)*np.cos(np.radians(el)));p=c+V(0,.028,-.010)+e*V(.152,.138,.166);o.append(hair(p,e,V(0,-1,0)+V(e[0],0,e[2])*.3,.092,.044,(fu,0xEC8A3C,dk)[(i*2+m)%3],lift=.16))
    P=[c+V(.010,.030,-.160),c+V(.030,.010,-.250),c+V(.045,-.110,-.315),c+V(.030,-.260,-.330),c+V(-.010,-.400,-.310),c+V(-.030,-.480,-.330)];S=np.linspace(0,1,6);at=lambda u:V(*[np.interp(u,S,[q[k] for q in P]) for k in range(3)])
    R=lambda u:np.interp(u,[0,.15,.5,.8,1],[.030,.050,.076,.060,.010]);n=8;us=np.linspace(0,1,9);W=wrow(r,1,HB)
    o.append(rod(r,[at(u) for u in us],[R(u)*.86 for u in us],[fu]*6+[wh,wh],HB,n,crease=40))
    for i in range(46):
        u=.06+.90*(i/46);a=i*2.399;t=un(at(min(1,u+.04))-at(max(0,u-.04)));x=un(np.cross(t,V(1,0,.1)));y=np.cross(t,x);e=x*np.cos(a)+y*np.sin(a);o.append(hair(at(u)+e*R(u)*.80,e,t,.098,.044,wh if u>.70 else (fu,0xEC8A3C,dk)[i%3],lift=.30))
    return o
# --- пепельный стрелок: гребень огня от лба до затылка в железных скобах
def blaze(r,h,k=1.,ir=0x2A2326,fire=(0xE8421A,0xFF8A22,0xFFE27A)):
    o=[];e=lambda x,y,z:h+V(x,y,z)*k;N=9
    for i in range(N):
        u=i/(N-1);a=np.radians(-28+u*150);d=V(0,np.cos(a),-np.sin(a));b=e(0,.020,-.010)+d*V(0,.150,.158)*k;L=(.15+.13*np.sin(np.pi*min(1,u*1.15+.10)))*k;g=un(d+V(0,.10,-.62))
        for j,(x,l,q) in enumerate(((0,1.,.042),(.026,.70,.030),(-.026,.74,.030))): o.append(flame(r,b+V(x*k,-.012,0),g+V(x*7,0,0),L*l,q*k,HB,fire,V(1 if (i+j)%2 else -1,0,0),.13))
    for a in(-14,42,98): q=np.radians(a);d=V(0,np.cos(q),-np.sin(q));o.append(rod(r,[e(0,.018,-.010)+(d*np.cos(t)+V(np.sin(t),0,0))*V(.150,.156,.164)*k for t in np.linspace(-.62,.62,7)],[.012,.017,.020,.021,.020,.017,.012],ir,HB,5,crease=24))
    return o
# --- огнепоклонник: железный обруч на капюшоне, на нём оплывшие свечи
def candles(r,cw,c=V(0,1.745,-.03),ir=0x3A3238,br=0xC98A3A,wax=(0xF6E6C4,0xE8CFA0),fire=(0xFF8A22,0xFFC04A,0xFFF2B0)):
    rng=np.random.default_rng(3);n=22;o=[];P=np.array([p for p in(hit(cw,c,way(i*10,40)) for i in range(36)) if np.linalg.norm(p-c)>.12]);z0,z1=P[:,2].min(),P[:,2].max();y=np.median(P[:,1])
    A=np.arange(n)*2*np.pi/n;R=np.c_[np.sin(A)*(np.abs(P[:,0]).max()+.004),y+.030*np.cos(A),(z0+z1)/2+np.cos(A)*((z1-z0)/2+.006)]
    ax=R.mean(0);out=np.array([un((p-ax)*V(1,0,1)) for p in R]);sec=((-.010,-.016),(.018,-.018),(.022,.012),(-.006,.018),(-.010,-.016));o.append(loft(r,[R+out*a+V(0,b,0) for a,b in sec],[ir,0x54484E,br,ir],HB,cap=False,crease=24))
    for i in range(9):
        q=i*n/9;a=int(q)%n;f=q-int(q);p=R[a]*(1-f)+R[(a+1)%n]*f;e=un((p-ax)*V(1,0,1));p=p+e*.006+V(0,.010,0);L=.070+.050*((i*4)%9)/8;w=wax[i%2];o.append(rod(r,[p,p+V(0,.012,0)],[.034,.030],br,HB,7,crease=20))
        o.append(rod(r,[p+V(0,.008,0),p+V(0,.020,0),p+V(0,L*.7,0),p+V(0,L,0),p+V(0,L+.004,0)],[.026,.021,.020,.023,.010],[wax[1],w,w,0xFFF6DC],HB,6,crease=30));t=p+V(0,L+.004,0)
        for s in(0,1): d=V(np.cos(i*2+s*2.3),0,np.sin(i*2+s*2.3));o.append(rod(r,[t+d*.018+V(0,-.004,0),t+d*.024+V(0,-.026-.016*s,0),t+d*.021+V(0,-.044-.016*s,0)],[.007,.009,.003],0xFFF6DC,HB,4))
        o.append(flame(r,t-V(0,.004,0),V(rng.uniform(-.1,.1),1,rng.uniform(-.1,.1)),.090,.021,HB,fire,V(1,0,0),.10*(1 if i%2 else -1)))
    return o
# --- костяной лучник: олений череп поверх капюшона, рога в разные стороны, правый обломан
def stag(r,h,k=1.,bn=(0xF2E8CC,0xD2C19A,0x9A875F),dk=0x2A1C22):
    e=lambda x,y,z:h+V(x,y,z)*k;o=[]
    o.append(sculpt(r,[ell(e(0,.176,.030),(.086*k,.050*k,.100*k),bn[0],HB,k=.03),cone(e(0,.168,.100),e(0,.112,.250),.058*k,.030*k,bn[0],HB,k=.03),ell(e(0,.098,.262),(.030*k,.018*k,.026*k),bn[1],HB,k=.02)]+[ell(e(s*.068,.172,.096),(.030*k,.032*k,.034*k),dk,HB,k=.006,sub=True) for s in(-1,1)]+[ell(e(s*.014,.122,.262),(.010*k,.016*k,.022*k),dk,HB,k=.004,sub=True) for s in(-1,1)],.0125,560,crease=30))
    P=((.060,.196,-.010),(.130,.240,-.050),(.205,.295,-.080),(.250,.380,-.075),(.245,.465,-.035),(.210,.530,.010))
    for s in(-1,1):
        m=6 if s>0 else 4;pts=[e(s*a,b,z) for a,b,z in P[:m]];rs=[.030,.026,.023,.019,.014,.003] if s>0 else [.030,.026,.023,.017];o.append(rod(r,pts,[q*k for q in rs],[bn[2],bn[1],bn[0],bn[0],bn[0]][:m-1],HB,6,crease=30))
        if s<0: q=pts[-1];o.append(rod(r,[q,q+V(-.004,.014,.004)*k],[.017*k,.006*k],bn[2],HB,6,crease=10))       # скол
        o.append(rod(r,[e(s*.052,.182,-.004),e(s*.070,.204,-.014)],[.040*k,.036*k],bn[2],HB,7,crease=20))
        for i,(a,b,z,w) in enumerate(((.150,.290,.075,.018),(.315,.335,-.120,.017),(.335,.440,-.070,.014))[:3 if s>0 else 2]): c=pts[i+1];t=e(s*a,b,z);o.append(rod(r,[c,(c+t)/2+V(0,-.012,0)*k,t],[w*k,w*.8*k,.002],[bn[0],bn[0]],HB,5,crease=26))
    return o
