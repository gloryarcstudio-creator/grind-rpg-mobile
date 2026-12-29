"""Древо душ в первом лагере: четыре возраста, от ростка до цветущего. soultreeN: ствол одной кожей с гребнями коры, в бороздах бежит свет душ,
в дупле горит сердце, на сучьях висят души-плоды, вокруг окатанные камни и кристаллы. soultreeN_l: крона, плакучие пряди и цветы, качаются на ветру.
soulvein0..11: три ветви с дарами в окне Древа, по куску на дар.
soultree.py [возраст | veins]; потом press.py env/soultree0 … (мягкие нормали хранить: через trim.py не гонять)."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
import snags as SN,hewn as HW
from snags import *
from props import S,crown,foil,bloom,hx
SN.HOT,SN.LAVA,SN.RED,SN.SOOT=0x46DFFF,0xE2FFFF,0x2C86C8,0x39509A
BARK_=(0x2C2552,0x6C60A2,0xBDB0EC);STONE=(0x4A4768,0x8E8CAE,0xC4C6E0);MOSS=(0x4F8F86,.50,2.6)
SOUL=0x9CF6FF;VEIN=0x4FDCFF
LEAF=(0x27A7C6,0x3FC6D6,0x74E4E0,0x928AF0);LILAC=(0xA98BFF,0xCDB2FF,0xF0C8FF)
AGE=[dict(h=.72,r=.045,n=7,lobes=3,lean=.10,ring=.40,fruit=1),dict(h=1.35,r=.125,n=10,lobes=4,lean=.16,ring=.78,fruit=4),dict(h=1.95,r=.215,n=14,lobes=5,lean=.20,ring=1.0,fruit=8),dict(h=2.50,r=.310,n=18,lobes=6,lean=.24,ring=1.20,fruit=13)]
un=lambda v:v/(np.linalg.norm(v)+1e-9)
def ground(o,i,rng):
    """бугор земли, вокруг кольцо окатанных камней, между ними друзы светлых кристаллов"""
    R_=AGE[i]['ring'];u=np.linspace(0,1,6);a=np.arange(18)*2*np.pi/18;w=1+.05*np.sin(a*3+i)+.04*np.sin(a*5+1)
    G=[[V(np.cos(t)*R_*.98*q*k,(.11+.025*i)*(1-q**2.2)-.03,np.sin(t)*R_*.98*q*k) for t,k in zip(a,w)] for q in u*.97+.03];C=[np.tile(ramp(q,(0x3A3458,0x4C5A78,0x56907F,0x5E9C78)),(18,1))*(.86+.28*rng.random((18,1))) for q in u];o.append(sheet(RG,G,C,B,flip=False))
    if o[-1].nn[:,:,1].mean()<0: m=o[-1];m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    n=(7,10,13,15)[i];c=(.022,.032,.036,.040)[i]
    for k in range(n):
        t=k/n*2*np.pi+rng.uniform(-.12,.12);q=rng.uniform(.82,1.28);r=V((.085,.13,.155,.175)[i]*q,(.07,.10,.115,.125)[i]*q*rng.uniform(.85,1.35),(.075,.115,.14,.155)[i]*q);p=V(np.cos(t)*R_,r[1]*.55,np.sin(t)*R_)*V(1.,1.,1.)*V(1+.03*(k%3),1,1+.03*(k%3));rt=E(-np.degrees(t)+90,rng.uniform(-12,12),rng.uniform(-12,12))
        f=HW.pebble(p,r,1600+20*i+k,rt,2.8,6,(.78,.93),r.min()*.22);h=np.ones(3)*r.max()*1.12;o.append(HW.skin(RG,f,p-h,p+h,c,(44,70,86,92)[i],STONE,B,k,edge=.7))
    for k in range((0,3,4,6)[i]):       # друза: три-четыре гранёных кристалла светятся изнутри
        t=k/(3,3,4,6)[i]*2*np.pi+.55;p=V(np.cos(t),0,np.sin(t))*R_*.80
        for j in range(3+k%2): a_=j*2.1+k;d=un(V(np.cos(a_)*.42*(j>0),1,np.sin(a_)*.42*(j>0)));shard(o,p+V(np.cos(a_),0,np.sin(a_))*.05*(j>0)*(1+.3*i),d,(.13,.17,.20)[i-1]*(1.25-.24*j),(.026,.034,.040)[i-1]*(1.15-.14*j),(0x7FE9FF,0xB79BFF)[k%2])
def shard(o,p,d,L,w,col):
    """шестигранный кристалл: внизу густой, к острию светлый"""
    x=un(np.cross(d,V(.3,.1,1)));y=np.cross(d,x);R_=[[p+d*L*h+(x*np.cos(t)+y*np.sin(t))*w*k for t in np.arange(6)*np.pi/3] for h,k in((-.12,.85),(.70,1.),(1.,.02))];C=[np.array([hexc(col)*g*(1.10 if j%2 else .82) for j in range(6)]) for g in(.42,.95,1.25)]
    m=sheet(RG,R_,np.clip(C,0,1),B,(.30,.62,.9));N=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if (N*(m.v[m.f].mean(1)-p-d*L*.4)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];N=-N
    m.nn=np.repeat(N[:,None],3,1);o.append(m)
def face(m,d):
    """сетка смотрит в сторону d"""
    if (m.nn.mean(1)@d).mean()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    return m
def heart(o,p,d,a,b):
    """дупло: наплыв коры по краю, внутри свет, ярче к середине"""
    d=un(d);x=un(np.cross(V(0,1,0),d));y=np.cross(d,x);n=12;t=np.arange(n)*2*np.pi/n;w=1+.07*np.sin(t*3+1);R_=lambda q,z:[p+(x*np.cos(s)*a+y*np.sin(s)*b*(1.12 if np.sin(s)>0 else .95))*q*k+d*z for s,k in zip(t,w)]
    o.append(face(sheet(RG,[R_(2.15,-.34*a),R_(1.62,.10*a),R_(1.26,.26*a),R_(1.04,.30*a),R_(.90,.12*a)],[np.tile(hexc(c),(n,1)) for c in(0x5E5492,0x8478BC,0xA99CDC,0x8E9CE6,0x3C6FC4)],B,(0,0,0,.1,.6)),d))
    o.append(face(sheet(RG,[R_(.93,.16*a),R_(.62,.20*a),R_(.30,.22*a),R_(.02,.22*a)],[np.tile(hexc(c),(n,1)) for c in(0x2C86D8,0x5FE0FF,0xD8FFFF,0xFFFFFF)],B,(.8,1.,1.,1.)),d))
def fruit(o,p,L,k,col):
    """душа на нити: капля света под чашечкой из коры"""
    q=p-V(0,L,0);o+=SN.tube(np.random.default_rng(7),[p,(p+q)/2+V(.012,0,.01),q],[.007,.006,.008],3,BARK_,.1,0,1);n=8;t=np.arange(n)*2*np.pi/n;H=((.012,.010),(-.02,.040),(-.060,.060),(-.105,.062),(-.150,.042),(-.185,.004));c=(col,col,SOUL,0xE8FFFF,SOUL,col)
    o.append(sheet(RG,[[q+V(np.cos(s)*r*k,h*k,np.sin(s)*r*k) for s in t] for h,r in H],[np.tile(hexc(z),(n,1)) for z in c],B,1.));m=o[-1];z=m.v[m.f].mean(1)-(q-V(0,.09*k,0))
    if (m.nn.mean(1)*z).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    cap=sheet(RG,[[q+V(np.cos(s)*r*k,h*k,np.sin(s)*r*k) for s in t[::2]] for h,r in((.030,.010),(.012,.040),(-.030,.052))],[np.tile(hexc(z),(4,1)) for z in(BARK_[2],BARK_[1],BARK_[0])],B);o.append(face(cap,V(0,1,0)))
def tree(i):
    A=AGE[i];rng=np.random.default_rng((1600,1611,1604,1633)[i]);s=S();o=[];e=[];sh=[];h,r=A['h'],A['r'];ground(e,i,rng);ln=A['lean'];top=V(ln*.35,h,-ln*.2)
    # ствол: одна кожа с гребнями, у земли расходится в корни; свет бежит по бороздам
    y=(.30,.58,.84,1.10)[i];P=[V(0,-.06,0),V(ln*.36,h*.18,ln*.14),V(ln*.80,h*.42,ln*.32),V(ln*.62,h*.72,ln*.08),top,top+V(.03,y*.5,.03),top+V(-.02,y,0)];rs=[r*1.10,r*.94,r*.82,r*.78,r*.66,r*.38,r*.08];n=A['n'];sub=(3,4,5,5)[i];K=4*sub
    L=A['lobes'];ph=np.arange(L)*2*np.pi/L+rng.uniform(-.16,.16,L)+.35;st=rng.uniform(.85,1.35,L)
    ck=[(k,int(K*a),int(K*b)) for k,a,b in((0,.05,1.2),(2,.30,.95),(4,.08,.62),(6,.42,1.3),(8,.10,.80))[:(1,3,4,5)[i]] if 2*k+1<n]
    o+=SN.tube(rng,P,rs,n,BARK_,.17,1.5 if i else .8,sub,(ph,st,h*(.30 if i else .2)),None,ck)
    for q,z in zip(ph,st):
        d=V(np.cos(q),0,np.sin(q));x=V(-d[2],0,d[0])*rng.uniform(-.7,.7);a=r*(1+z);l=(.16,.30,.40,.52)[i]*rng.uniform(.85,1.2)
        o+=SN.tube(rng,[d*r*.75+V(0,.95*r+.05,0),d*a*.66+V(0,.38*r+.05,0),d*a*1.02+V(0,.17*r+.05,0),d*(a+l*.5)+x*l*.30+V(0,.10*r+.055,0),d*(a+l)+x*l*.95+V(0,-.03,0)],[r*.10,r*.36,r*.36,r*.23,r*.05],(5,6,7,8)[i],BARK_,.14,.4,2 if i else 1,None,None,[(1,4,7)] if i>1 and rng.random()<.6 else ())
    X=wood.smooth(np.array(P,float),sub)
    if i>1: q=X[int(K*.36)];d=un(V(.28,.10,-1));heart(o,q+d*r*.86,d,r*.40,r*.60)
    # сучья выходят из ствола плавной дугой, на сгибе отрастает ветвь поменьше
    arms=(2,3,4,5)[i];blobs=[];tips=[]
    for k in range(arms):
        a=k*2*np.pi/arms+.9+.3*i;d=V(np.cos(a),0,np.sin(a));side=V(-d[2],0,d[0]);reach=(.22,.56,1.06,1.50)[i]*(1+.12*np.sin(k*2.3));up=(.26,.46,.62,.80)[i]*(1+.36*np.cos(k*1.9));z=.80+.05*(k%3);b=X[int(z*K)];w=side*reach*.16*(-1)**k;p1=top+d*reach+V(0,up,0)
        Q=[b+d*r*.42-V(0,.24*h,0),b+d*r*.52-V(0,.03*h,0),b+d*(r*.45+reach*.22)+V(0,(top[1]-b[1])*.55+up*.05,0)+w*.5,top+d*reach*.60+V(0,up*.28,0)+w,p1-w*.2];R1=[r*.10,r*.46,r*.48,r*.33,r*.10]
        o+=SN.tube(rng,Q,R1,(5,7,8,10)[i],BARK_,.15,.8,(1,2,3,3)[i],None,None,[(k%3,4,(2,4,8,10)[i])] if i>1 and k%2==0 else ());tips.append(p1)
        if i:
            for g,f in((1,.55),(-1,.78))[:1+(i>1)]: z_=wood.smooth(np.array(Q[1:]),3);j=int(f*9);v=un(un(z_[min(j+1,9)]-z_[j-1])*.5+side*g*.8+V(0,.45,0));l=reach*(.42,.36)[g<0];o+=SN.tube(rng,[z_[j],z_[j]+v*l*.5+V(0,-.02,0),z_[j]+v*l+V(0,l*.22,0)],[r*.26,r*.18,r*.04],(4,5,6)[i-1],BARK_,.12,.5,2)
        c=(.24,.40,.62,.78)[i]*(1+.10*np.cos(k*3.1));blobs.append((p1+V(0,c*.18,0),(c,c*.68,c)))
    c=(.22,.42,.66,.86)[i];blobs.insert(0,(top+V(0,y,0),(c,c*.80,c)))
    for k in range(A['fruit']):
        c,q=blobs[1+k%(len(blobs)-1)];a=k*2.4+.5;p=c+V(np.cos(a)*q[0]*.66,-q[1]*.55,np.sin(a)*q[2]*.66) if i else tips[1]-V(0,.01,0);fruit(o,p,(.10,.16,.24,.34)[i]*(.7+.6*rng.random()),(.95,1.0,1.25,1.45)[i],VEIN if k%3 else 0xB79BFF)
    if i>1:     # грибы-полки на теневой стороне ствола
        for j,(f,a,k) in enumerate(((.24,2.2,.62),(.31,1.8,.48),(.27,4.6,.55))): q=X[int(f*K)];d=V(np.cos(a),0,np.sin(a));sh+=SN.shelf(q+d*np.interp(f,np.linspace(0,1,5),rs[:5])*.93,d,r*k)
    s.mesh(o,.5,dist=.45);s.mesh(e[:1],.3,dist=.4);s.mesh(e[1:],.45,moss=MOSS if i else None,dist=.4)
    if sh: s.mesh(sh,.3,dist=.3)
    return s.save(f'soultree{i}'),leaves(i,rng,blobs,tips,top,X)
def leaves(i,rng,blobs,tips,top,X):
    l=S()
    if i==0:        # у ростка ещё нет кроны: пары крупных листьев вдоль стебля и на верхушках
        for k in range(11):
            q=X[4+k%5] if k<5 else tips[k%2]+V(0,-.05*(k-5),0) if k<9 else top+V(0,.30,0);a=k*2.4;d=un(V(np.cos(a),.55,np.sin(a)));x=un(np.cross(d,V(0,1,0)));foil(l,q,d,x,np.cross(x,d),.25+.05*(k%3),.085,hexc(LEAF[k%3]),un(V(0,1,0)*.7+d*.3),(.1,.5),'oval','soul',.95)
    else: crown(l,blobs,LEAF,rng,puff=(0,.24,.35,.42)[i],L=(0,.15,.20,.235)[i],W=.30,sw=.6,k0=.36,tone='soul')
    # плакучие пряди по краю кроны: листья парами, к концу мельче и светлее
    for k in range((0,6,15,24)[i]):
        c,q=blobs[1+k%(len(blobs)-1)];a=np.arctan2(c[2],c[0])+rng.uniform(-1.25,1.25);out=V(np.cos(a),0,np.sin(a));p=c+V(np.cos(a)*q[0]*.92,-q[1]*.20,np.sin(a)*q[2]*.92);n=(0,4,6,8)[i]+k%3;st=(0,.095,.115,.13)[i]
        for g in range(n):
            z=g/n;pp=p+V(0,-st*g,0)+out*.10*np.sin(z*2.2);cl=hexc(LEAF[(g+k)%3])*(1-z)+hexc(SOUL)*z
            for sg in(-1,1): d=un(V(-out[2],0,out[0])*sg*(.62+.2*rng.random())+V(0,-1,0)+out*.22*rng.random());x=un(np.cross(d,out));foil(l,pp,d,x,np.cross(x,d),st*1.9*(1-.35*z),st*.44*(1-.35*z),np.clip(cl*(.60+.5*z),0,1),un(out+V(0,.4,0)),(.35+.5*z,.45+.5*z),'oval')
    # цветы: сиреневые шапки по верху кроны, у взрослого Древа их больше и в них белые
    for k in range((0,9,20,34)[i]):
        c,q=blobs[k%len(blobs)];d=rng.normal(size=3);d[1]=abs(d[1])*.8+.12;d=un(d);p=c+d*q*V(1.06,1.10,1.06)
        if any((((p-c2)/(np.array(r2)*.98))**2).sum()<1 for c2,r2 in blobs): continue
        R0=(0,.075,.095,.115)[i];x=un(np.cross(d,V(0,1,.2)));y=np.cross(d,x)
        for j in range(3): t=j*2.1+k;b=p+(x*np.cos(t)+y*np.sin(t))*R0*.95*(j>0 or 1)+d*.02*j;bloom(l,b,un(d+(x*np.cos(t)+y*np.sin(t))*.35),R0*(1.1-.14*j),5,(LILAC+(0xFFF2FF,))[(k+j)%(4 if i>1 else 3)],0xFFE9A8,cup=.30,sw=.6,turn=t)
    return l.save(f'soultree{i}_l')
def limb(b,j):
    """место дара: ветвь b, дар j. То же самое, что Limb в Game/PodiumTree.cs: меняешь там, меняй и тут"""
    if b==1: return V((.05,-.1,.08,-.03)[j],.88+j*.98,0)
    return V((-1 if b==0 else 1)*(.86,1.32,1.44,1.2)[j],.62+j*.96,0)
def veins(b):
    """живая ветвь окна Древа: soulvein(b*4+j) идёт от прошлого дара к дару j. Кора гребнями, листья, усики, набухшая почка у дара"""
    rng=np.random.default_rng(2500+b);P=[V((b-1)*.1,-.5,0)]+[limb(b,j) for j in range(4)];L=[]
    for j in range(4):
        p0=P[0]-V(0,.8,0) if j==0 else P[j-1];p1,p2=P[j],P[j+1];p3=P[j+2] if j<3 else p2*2-p1
        L+=[.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3) for t in np.arange(9)/9]
    X=np.array(L+[P[4]]);K=len(X);n=11;T,U,W=wood.frames(X);u=np.linspace(0,1,K);r=(.125*(1-u)**1.15+.040)*(1+.10*np.sin(np.arange(K)*1.9+b));r[0]*=1.5;r[1]*=1.2;j_=np.arange(n);g=np.where(j_%2,.80,1.04)*(1+(rng.random((K,n))-.5)*.08);A=j_*2*np.pi/n+5.*u[:,None]
    D=np.cos(A)[...,None]*U[:,None]+np.sin(A)[...,None]*W[:,None];G=X[:,None]+D*(r[:,None]*g)[...,None];C=ramp(np.clip((g-.76)/.30,0,1),BARK_)*(.90+.16*rng.random((K,n)))[...,None]*(1+.12*D[...,1])[...,None];o=[]
    for j in range(4):
        s=S();a,z=j*9,j*9+10;m=sheet(RG,G[a:z],C[a:z],B)
        if (m.nn[0,0]@(m.v[m.f[0,0]]-X[a]))<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
        ms=[m]
        for q in range(2 if j else 0):         # усик: выходит из коры и закручивается
            i=a+2+q*4+int(rng.integers(2));hand=1 if (q+j+b)%2 else -1;x=V(T[i][1],-T[i][0],0)*hand;l=.20*(1-.10*j);t=np.linspace(0,1,9);w=t*4.6;c=X[i]+x*(r[i]+l*.55)+T[i]*l*.75;Q=[X[i]+x*r[i]*.6+(c-X[i])*0+(x*l*.55*np.sin(k*1.4)+T[i]*l*(.95*k))*1. if k<.55 else c+(x*np.cos(v-2.2)+T[i]*np.sin(v-2.2))*l*.34*(1.35-k) for k,v in zip(t,w)]
            ms+=SN.tube(rng,Q,list(np.linspace(.024,.007,9)),4,(0x3E5E9C,0x4FA6C6,0x7FE0E0),.1,0,1)
        s.mesh(ms,.25,dist=.2)
        for q in range(5):         # листья парами по сторонам, лицом к игроку
            i=a+1+int(q*1.7);hand=1 if q%2 else -1;x=V(T[i][1],-T[i][0],0)*hand;d=un(x*.95+T[i]*.70+V(0,0,-.35));y=un(np.cross(d,V(0,0,-1)));k=rng.uniform(.85,1.15)*(1-.07*j);foil(s,X[i]+x*r[i]*.7-V(0,0,r[i]*.5),d,y,np.cross(y,d)*(1 if np.cross(y,d)[2]<0 else -1),.235*k,.072*k,hexc(LEAF[int(rng.integers(4))]),un(V(0,.55,-1)+x*.4),(0,0),'oval','soul',1.)
        o.append(s.save(f'soulvein{b*4+j}'))
    return o
if __name__=='__main__':
    if sys.argv[1:]==['veins']:
        for b in range(3): print(veins(b))
        sys.exit()
    N=[int(a) for a in sys.argv[1:]] or range(4);os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for q in list(ex.map(tree,N))+([] if sys.argv[1:] else list(ex.map(veins,range(3)))): print(q)
