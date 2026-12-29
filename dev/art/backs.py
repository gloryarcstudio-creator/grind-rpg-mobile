"""Спины и темя силачей. Игрок смотрит сверху, силачи дерутся согнувшись, поэтому у каждого на спине своя большая вещь, а на голове свой убор:
громила носит кабанью шкуру и красную гриву на шлеме, кузнец меха с кочергой и очки, мясник колоду с ножами, связку сосисок и мешок с ушами.
Точки ищутся лучом по уже выросшему телу, поэтому вещи сидят на спине, а не в воздухе."""
from sculpt import *
from pets import feather
from titan import flame
import fur
un=lambda v:v/np.linalg.norm(v)
def hit(ms,c,d):
    """самая дальняя грань по лучу из c вдоль d"""
    d=un(np.array(d,float));best=None
    for m in flatl(ms):
        a=m.v[m.f[:,0]];e=m.v[m.f[:,1]]-a;g=m.v[m.f[:,2]]-a;h=np.cross(d,g);q=(e*h).sum(1);ok=np.abs(q)>1e-9;q=np.where(ok,q,1);t=c-a;u=(t*h).sum(1)/q;w=np.cross(t,e);v=(w@d)/q;k=(g*w).sum(1)/q;ok&=(u>=0)&(v>=0)&(u+v<=1)&(k>0)
        if ok.any(): best=max(best or 0,k[ok].max())
    return c+d*(best or .0)
def back(ms,r,x,y,out=0.): 
    """точка на спине: x вбок, y вверх от груди"""
    c=r.pos[r.i('Chest')];return hit(ms,V(x,c[1]+y,c[2]),(0,0,-1))+V(0,0,-out)
def cord(r,ms,pts,w,col,bone='Chest',n=6,out=.02): return rod(r,[back(ms,r,x,y,out) for x,y in pts],[w]*len(pts),col,bone,n,crease=30)
def plank(r,o,ax,pts,t,col,rim,bone,lift=0.):
    """доска по обводу pts (в плоскости ax[0], ax[1]), толщина t вдоль ax[2]; верх чуть меньше низа, поэтому виден светлый край"""
    x,y,z=ax;P=np.array(pts,float);n=len(P);f=lambda k,h:[o+x*a*k+y*b*k+z*(h+lift) for a,b in P];v=np.array(f(1,0)+f(1,t*.7)+f(.90,t)+[o+z*(t+lift)]);F=[];C=[]
    for i in range(n): j=(i+1)%n;F+=[[i,j,j+n],[i,j+n,i+n],[i+n,j+n,j+2*n],[i+n,j+2*n,i+2*n],[i+2*n,j+2*n,3*n]];C+=[hexc(rim)*.8]*2+[hexc(rim)*1.12]*2+[hexc(col)]
    m=M(v,np.array(F),np.clip(np.array(C),0,1),wrow(r,len(v),bone),None,20);a=np.cross(v[m.f[:,1]]-v[m.f[:,0]],v[m.f[:,2]]-v[m.f[:,0]]);c=v.mean(0)
    if (a*(v[m.f].mean(1)-c)).sum()<0: m.f=m.f[:,::-1]
    return m
def frame(ms,r,x,y,dy=.10):
    """оси вещи, лежащей на спине: вбок, вверх по спине, наружу"""
    a,b=back(ms,r,x,y-dy),back(ms,r,x,y+dy);u=un(b-a);s=V(1,0,0);z=np.cross(s,u);z=z if z[2]<0 else -z;return s,u,z,(a+b)/2
# ---------- громила ----------
def pelt(ms,r,cols=(0x3A2C28,0x54413A,0x6E574A,0x8C7460),bone='Chest'):
    """кабанья шкура через плечи: четыре ряда косматых клочьев внахлёст, по хребту светлая щетина"""
    o=[];rng=np.random.default_rng(31);c=r.pos[r.i('Chest')]
    for row in range(6):
        y=-.13+.088*row;m=(8,10,11,11,10,8)[row];W=(.22,.31,.36,.37,.35,.28)[row]
        for i in range(m):
            x=(i/(m-1)*2-1)*W+rng.uniform(-.02,.02);e=back(ms,r,x,min(y,.24) if abs(x)>.22 else y,.012)
            if e[2]>c[2]-.06: continue      # мимо спины
            d=V(x*.40+rng.uniform(-.12,.12),-1.,-.20-.15*abs(x));L=rng.uniform(.20,.29)*(1 if row else 1.2);k=(row+i)%3
            o.append(feather(r,e+V(0,.05,-.01),d,V(x*.8,.35,-1),L,rng.uniform(.042,.058),[cols[0],cols[1+k%2],cols[2+k%2]],bone,seg=3,tip=.02,bend=-.10,prof=[.85,1.05,.70,.02],one=False))
    for row,z in enumerate((-.10,-.02,.07)): # воротник: клочья лежат на плечах сверху и свисают назад
        for x in np.linspace(-.36,.36,11)*(1-.10*row):
            if abs(x)<.085: continue
            e=hit(ms,V(x,c[1],c[2]+z),(0,1,0))+V(0,.014,0);k=int(rng.integers(3))
            if e[1]<c[1]+.05: continue
            o.append(feather(r,e,V(x*.9+rng.uniform(-.15,.15),.10,-1.),V(0,1,-.1),rng.uniform(.17,.23),rng.uniform(.046,.060),[cols[0],cols[1+k%2],cols[2+k%2]],bone,seg=3,tip=.02,bend=-.55,prof=[.85,1.05,.70,.02],one=False))
    for i in range(7): # щетина по хребту
        y=.33-.075*i;e=back(ms,r,0,y,.03);o.append(feather(r,e,V(0,-.35,-1.),V(0,1,-.2),.13-.010*i,.034,[cols[1],0xC9B08A,0xEBDDBE],bone,seg=3,tip=.02,bend=-.35,prof=[.8,1.,.6,.02]))
    # лапы завязаны на груди, коготь на узле
    f=lambda x,y:hit(ms,V(x,c[1]+y,c[2]),(0,0,1))
    a,b=f(-.20,.17)+V(0,.02,.02),f(.20,.17)+V(0,.02,.02);k=f(0,.10)+V(0,0,.035);o+=[rod(r,[a,(a+k)/2+V(0,-.012,.012),k],[.050,.040,.030],[cols[1],cols[2],cols[1]],bone,7,crease=30),rod(r,[b,(b+k)/2+V(0,-.012,.012),k],[.050,.040,.030],[cols[1],cols[2],cols[1]],bone,7,crease=30),rod(r,[k-V(.030,0,0),k+V(.030,0,0)],[.038,.038],cols[0],bone,7,crease=30)]
    for s in(-1,1): o.append(feather(r,k,V(s*.35,-1,.25),V(0,.2,1),.15,.036,[cols[1],cols[3],cols[2]],bone,seg=3,tip=.1,bend=.1))
    return o
def mane(r,h,cols=(0x7E1A1C,0xB82A26,0xDD4A30)):
    """красная грива от темени до лопаток: три ряда прядей, под ними железный гребень"""
    o=[];rng=np.random.default_rng(32)
    ar=[h+V(0,.180-.062*u*u-.02*u,.085-.225*u) for u in np.linspace(0,1,7)];o.append(rod(r,ar,[.018,.024,.027,.028,.028,.026,.018],[0x565E6C,0x8D95A3],'Head',6,crease=24))
    for i in range(12):
        u=i/11;q=h+V(0,.200-.062*u*u-.02*u,.080-.225*u)
        for s in((-1,0,1) if i%2 else (-.5,.5)):
            L=(.15+.17*u)*rng.uniform(.9,1.1);o.append(feather(r,q,V(s*.42,.80-1.15*u,-.55-.55*u),V(0,1,-.4+.2*u),L,.034,[cols[0],cols[1],cols[2] if (i+int(s*2))%2 else cols[1]],'Head',seg=4,tip=.06,bend=-.42,prof=[.6,1.05,1.,.7,.06]))
    return o
# ---------- кузнец ----------
def bellows(ms,r,br=0xD08C34,wd=0x7A4E2E,wl=0xA9743F,le=0x44291C,l2=0x6E4630,ir=0x565464):
    """кузнечные меха за спиной: две доски каплей, между ними складки кожи, носик вверх к плечу; рядом кочерга с раскалённым концом"""
    x,u,z,o0=frame(ms,r,.0,.10);t=np.radians(24);y=u*np.cos(t)+x*np.sin(t);xx=x*np.cos(t)-u*np.sin(t);o0=o0+z*.015-y*.03
    drop=[(np.sin(a)*.190*(1-.50*max(0,np.cos(a))**1.5),np.cos(a)*(.33 if np.cos(a)>0 else .215)) for a in np.arange(14)*2*np.pi/14];o=[plank(r,o0,(xx,y,z),drop,.022,wd,wl,'Chest')]
    for k in range(3): o.append(plank(r,o0,(xx,y,z),[(a*(.90 if k%2 else .80),b*(.90 if k%2 else .80)) for a,b in drop],.026,(l2,le)[k%2],(l2,le)[k%2],'Chest',.020+.020*k))
    top=plank(r,o0,(xx,y,z),drop,.026,wl,0xC9924F,'Chest',.082);o.append(top);T=o0+z*.110
    for a in(-.062,.062): o.append(rod(r,[T+xx*a-y*.17-z*.004,T+xx*a+y*.16-z*.004],[.006,.006],0x5E3A22,'Chest',4))
    for b,w in((.225,.075),(-.150,.128)): o.append(rod(r,[T+y*b-xx*w-z*.003,T+y*b+z*.004,T+y*b+xx*w-z*.003],[.016,.016,.016],br,'Chest',4,crease=20))
    o.append(rod(r,[o0+z*.055+y*.26,o0+z*.055+y*.36,o0+z*.055+y*.46],[.046,.032,.020],[ir,br],'Chest',8,crease=26));o.append(rod(r,[o0+z*.055+y*.455,o0+z*.055+y*.48],[.030,.030],br,'Chest',8,crease=20))
    o.append(rod(r,[T-y*.03-z*.006,T-y*.03+z*.008],[.052,.046],br,'Chest',9,crease=20));o.append(rod(r,[T-y*.03+z*.006,T-y*.03+z*.012],[.026,.024],0x2A2022,'Chest',7,crease=20))
    for a,b in((.0,.17),(.12,.02),(-.12,.02),(.09,-.12),(-.09,-.12)): o.append(rod(r,[T+xx*a+y*b-z*.006,T+xx*a+y*b+z*.012],[.016,.010],br,'Chest',6,crease=20))
    for s in(-1,1): o.append(rod(r,[o0+z*(.04+.05*(s>0))-y*.18,o0+z*(.04+.05*(s>0))-y*.30],[.020,.024],0x4A3026,'Chest',6,crease=26))
    # кочерга и клещи наискось
    t=np.radians(-30);y2=u*np.cos(t)+x*np.sin(t);e=o0+z*.03+x*.05;o+=[rod(r,[e-y2*.30,e+y2*.34],[.014,.014],ir,'Chest',6),rod(r,[e+y2*.34,e+y2*.43,e+y2*.47+xx*.05],[.015,.018,.004],[0xFF8A2A,0xFFD060],'Chest',6,em=1)]
    o.append(rod(r,[e-y2*.30+z*.0,e-y2*.33+xx*.035,e-y2*.37,e-y2*.33-xx*.035,e-y2*.30],[.010]*5,ir,'Chest',5));return o
def goggles(r,h,br=0xE0A040,le=0x3A241A):
    """очки, поднятые на лоб, ремень вокруг головы и коса с бронзовыми кольцами на затылке"""
    o=[];n=18;a=np.arange(n)*2*np.pi/n;rg=lambda y,k:h+np.c_[np.cos(a)*k,y+.030*np.sin(a),np.sin(a)*k*1.05+.002];o.append(loft(r,[rg(.052,.118),rg(.056,.131),rg(.088,.119),rg(.092,.106)],[le,0x5E3E28,le],'Head',cap=False,crease=30))
    for s in(-1,1):
        q=h+V(s*.056,.112,.124);d=un(V(s*.30,.62,.80));o+=[rod(r,[q-d*.02,q+d*.030],[.052,.050],br,'Head',10,crease=24),rod(r,[q+d*.026,q+d*.034],[.041,.036],0x2A1C1A,'Head',10,crease=20)];l=rod(r,[q+d*.030,q+d*.044],[.036,.022],[0xFF7A1E,0xFFC24A],'Head',9,em=.8,crease=50);o.append(l)
    o.append(rod(r,[h+V(-.016,.115,.142),h+V(.016,.115,.142)],[.016,.016],br,'Head',6))
    b=[h+V(0,.100,-.135),h+V(.004,.075,-.205),h+V(-.006,-.010,-.245),h+V(.008,-.115,-.255),h+V(0,-.215,-.250)];o.append(rod(r,[h+V(0,.106,-.115),h+V(0,.096,-.160)],[.050,.046],br,'Head',8,crease=24));S=np.linspace(0,1,5)
    for k in range(8):
        u=k/7;p=V(*[np.interp(u,S,[q[i] for q in b]) for i in range(3)]);w=.060*(1-.25*u);o+=[rod(r,[p+V(s*w*.75,.028,-.006),p+V(s*w*.45,0,-.018),p+V(-s*w*.12,-.028,-.010)],[w*.45,w*.78,w*.35],(0x2E2226,0x463438,0x382A2E)[(k+(s>0))%3],'Head',5) for s in(-1,1)]
    e=b[-1];o+=[rod(r,[e,e-V(0,.030,0)],[.040,.038],br,'Head',8,crease=24),rod(r,[e-V(0,.026,0),e-V(0,.07,0),e-V(0,.13,-.01)],[.028,.036,.003],[0x382A2E,0x2E2226],'Head',6)];return o
# ---------- мясник ----------
def block(ms,r,wd=0xB98A54,wl=0xE2BC82,bk=0x6A4630,st=0xB4BAC4,ro=0x8E5A34):
    """колода за спиной: спил бревна с кольцами, в неё всажены тесак и пила, сверху через плечо связка сосисок"""
    x,u,z,o0=frame(ms,r,0,.06);o0=o0+z*.03;P=[(np.sin(a)*.235*(1+.04*np.sin(a*3)),np.cos(a)*.235*(1+.04*np.cos(a*2))) for a in np.arange(16)*2*np.pi/16]
    o=[plank(r,o0,(x,u,z),P,.10,wd,bk,'Chest')]
    for k,(s,c) in enumerate(((.86,wl),(.66,wd),(.48,wl),(.28,wd),(.12,ro))): o.append(plank(r,o0,(x,u,z),[(a*s,b*s) for a,b in P],.012,c,c,'Chest',.094+.004*k))
    T=o0+z*.118
    # тесак всажен лезвием в колоду
    def blade(c,t,L,W,h1,h2):
        d=x*np.cos(t)+u*np.sin(t);n=np.cross(d,z);v=np.array([c+d*a+z*b+n*s for a,b in((-L/2,-.03),(L/2,-.03),(L/2,W),(-L/2,W)) for s in(-.010,.010)]);m=solid(r,v,[[0,2,4],[0,4,6],[1,5,3],[1,7,5],[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,7],[4,7,6],[6,7,1],[6,1,0]],0xffffff,'Chest',0,14);m.fc=np.array([hexc(st)*k for k in(.92,.92,1.06,1.06,.7,.7,1.1,1.1,1.25,1.25,.9,.9)]).clip(0,1);e=c+d*(L/2)+z*(W*.72);return [m,rod(r,[e-d*.01,e+d*.03],[.022,.024],0x8A6428,'Chest',6,crease=20),rod(r,[e+d*.02,e+d*.10,e+d*h1],[.020,.026,.018],h2,'Chest',7,crease=26)]
    o+=blade(T+u*.075-x*.02,np.radians(22),.20,.13,.19,0x4A3026);o+=blade(T-u*.085+x*.02,np.radians(200),.17,.085,.16,0x5E2A22)
    # сосиски: перевязь через левое плечо
    S=[(.27,.30),(.31,.20),(.30,.09),(.27,-.02),(.21,-.12),(.12,-.19),(.02,-.22)]
    for (a,b),(c,d) in zip(S[:-1],S[1:]):
        p,q=back(ms,r,a,b,.050),back(ms,r,c,d,.050);e=q-p;m=(p+q)/2+V(0,0,-.018);o.append(rod(r,[p+e*.06,p+e*.16,m,p+e*.84,p+e*.94],[.012,.036,.044,.036,.012],[0xB4543A,0xD8765A,0xD8765A,0xB4543A],'Chest',7,crease=50));o.append(rod(r,[p+e*.90,p+e*1.10],[.012,.012],0xE8D8B0,'Chest',5))
    # ремни
    for s in(-1,1): o.append(cord(r,ms,[(s*.24,.30),(s*.21,.16),(s*.20,.0),(s*.23,-.14)],.020,0x30221C))
    return o
def ears(r,h,K=0xB89A6A,K2=0x8E7248,rope=0x5E4630):
    """углы мешка, перевязанные верёвкой, торчат как уши; по темени грубый шов и заплата"""
    o=[]
    for s in(-1,1):
        a=h+V(s*.090,.125,-.020);d=un(V(s*.80,.95,-.12));o+=[rod(r,[a-d*.03,a+d*.045,a+d*.075,a+d*.120,a+d*.175+V(s*.018,-.006,-.01),a+d*.225+V(s*.050,-.034,-.02)],[.066,.046,.024,.050,.032,.003],[K,K,K2,K,K],'Head',8,crease=34),rod(r,[a+d*.066,a+d*.088],[.036,.036],rope,'Head',8,crease=24)]
        o.append(rod(r,[a+d*.078+V(0,0,-.03),a+d*.05+V(s*.03,-.06,-.05),a+d*.05+V(s*.04,-.12,-.055)],[.010,.009,.005],rope,'Head',4))
    y=lambda z:np.interp(z,[-.175,-.150,-.10,0,.08],[-.05,.05,.145,.200,.170]);Z=np.linspace(-.165,.06,8);L=[h+V(.004*(-1)**i,y(z)+.004,z) for i,z in enumerate(Z)];o.append(rod(r,L,[.008]*8,rope,'Head',4))
    for q,k in zip(L[1:-1],range(9)): o.append(rod(r,[q+V(-.036,.000,.006),q+V(0,.012,-.004),q+V(.036,.000,-.006)],[.007,.008,.007],0x2E201A,'Head',4))
    c=h+V(.085,.072,-.112);n=un(V(.60,.42,-.72));t=un(np.cross(n,V(0,1,0)));w=np.cross(t,n);w=w if w[1]>0 else -w;o.append(plank(r,c,(t,w,n),[(-.055,-.045),(.050,-.052),(.058,.040),(-.048,.050)],.012,0x9A4A3A,0x7E3A30,'Head'));return o
