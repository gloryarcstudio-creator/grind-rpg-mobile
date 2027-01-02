"""Кости вблизи: человеческий череп для вещей и кладбища, длинная кость, череп рогатого зверя в пустыне.
Свет на них мягкий: нормали берутся от самой фигуры, поэтому и редкая сетка не выглядит гранёной.
relics.py [skulls hornskull] собирает только нужное; потом trim.py .8 и press.py. Череп берут graves.py, gates.py, stars.py, tombs.py."""
import os,sys
from wood import *
from road import turn
import sculpt as SC
from sculpt import ell,cone,evalp,rod,loft,wrow,hexc,V,M
sculpt=lambda *a,**k:SC.sculpt(*a,agg=(3,5,7,9,11),**k)
B='Body';DUST=0x9A8C90
def line(p,n):
    from scipy.interpolate import CubicSpline
    p=np.array(p,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(t,p)(np.linspace(0,t[-1],n))
BNL,BND,BNG,PIT=0xF6ECD4,0xCDB78F,0x8E7650,0x241C1A
CB=(0x7E6A50,0xCDB894,0xF6E9CC)     # кость дракона: грязь, тень, свет
def pour(m,f,k=1.):
    """цвет по точкам, а не по граням: f(точки, нормали) отдаёт цвет"""
    n=m.nn if m.nn is not None else None;v=m.v[m.f];q=np.repeat(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,None],3,1) if n is None else n;q=q/(np.linalg.norm(q,axis=2,keepdims=True)+1e-9)
    m.cc=np.clip(f(v.reshape(-1,3),q.reshape(-1,3)).reshape(-1,3,3)*k,0,1);m.fc=m.cc.mean(1);return m
def bony(v,n,lo,hi,holes=(),c=(BNG,BND,BNL),tau=.008):
    """кость: сверху светлая, снизу и у земли темнее, в глазницах чернота"""
    h=np.clip((v[:,1]-lo)/(hi-lo+1e-6),0,1);t=np.clip(.46+.42*h+.24*n[:,1],0,1)[:,None];C=[hexc(x) for x in c];o=np.where(t<.5,C[0]+(C[1]-C[0])*(t*2),C[1]+(C[2]-C[1])*(t*2-1));o=o*(1+.035*np.sin(v@V(61,37,53)))[:,None]
    if len(holes): d=evalp(list(holes),v).min(0);w=np.clip(.62-d/tau,0,1)[:,None];o=o*(1-w)+hexc(PIT)*w
    return o
def plug(c,d,a,b,up=(0,1,0),deep=.6,n=9,col=PIT):
    """темнота в глазнице: выпуклая чёрная шляпка, край которой уходит в кость. c середина, d куда смотрит, a и b полуоси"""
    c,d=V(*c),V(*d);d=d/np.linalg.norm(d);y=V(*up)-d*(V(*up)@d);y/=np.linalg.norm(y);x=np.cross(y,d);t=np.arange(n)*2*np.pi/n;r=x*(np.cos(t)*a)[:,None]+y*(np.sin(t)*b)[:,None];h=min(a,b)*deep
    v=np.vstack([[c+d*h],c+r*.62+d*h*.62,c+r-d*h*.35]);f=np.array([g for k in range(n) for g in([0,1+k,1+(k+1)%n],[1+k,n+1+k,n+1+(k+1)%n],[1+k,n+1+(k+1)%n,1+(k+1)%n])]);z=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if z@d>0 else f[:,::-1]
    nn=np.vstack([[d],d+r/max(a,b)*.8,d*.5+r/max(a,b)]);nn/=np.linalg.norm(nn,axis=1)[:,None];return M(v,f,np.tile(hexc(col),(len(f),1)),wrow(RG,len(v),B),None,60,nn[f])
def skull0(c,k=1.,yaw=0,eye=True,tris=170,glow=0x7CFF8E,nod=0):
    """череп для вещей: смотрит на -z. Свод, надбровья, впалые виски, скулы, глазницы, нос и ряд зубов. nod — насколько запрокинут"""
    c=V(*c);rt=R.from_euler('y',180+yaw,degrees=True)*R.from_euler('x',-nod,degrees=True);e=lambda x,y,z:V(x,y,z)*k;big=tris>=200
    ho=[ell(e(s*.049,-.012,.116),(.039*k,.037*k,.048*k),PIT,B,E(0,0,s*14),k=.007*k,sub=True) for s in(-1,1)]+[cone(e(0,-.030,.146),e(0,-.062,.134),.007*k,.021*k,PIT,B,k=.004*k,sub=True)]
    ps=[ell(e(0,.036,-.022),(.119*k,.108*k,.138*k),BNL,B,k=.02*k),ell(e(0,.020,.086),(.092*k,.030*k,.040*k),BNL,B,k=.025*k),ell(e(0,-.078,.072),(.060*k,.046*k,.054*k),BNL,B,k=.025*k)]+[ell(e(s*.074,-.044,.070),(.028*k,.022*k,.044*k),BNL,B,k=.018*k) for s in(-1,1)]
    ps+=[ell(e(s*.136,-.020,.050),(.030*k,.046*k,.055*k),0,B,k=.03*k,sub=True) for s in(-1,1)]+ho
    m=sculpt(RG,ps,.0165*k,int(tris*(1.7 if big else 1.5)),smooth=.006*k);pour(m,lambda v,n:bony(v,n,-.12*k,.14*k,ho,tau=.010*k));o=[m]
    # темнота в глазницах и носу: отдельные чёрные комки, край у них чёткий
    o+=[plug(e(g*.049,-.013,.106),(g*.30,.05,1),.039*k,.037*k,n=9 if big else 7) for g in(-1,1)]+[plug(e(0,-.053,.122),(0,.1,1),.016*k,.021*k,n=5)]
    # зубы: светлая полоска с тёмными щелями, у крупных черепов каждый зуб отдельно
    N=7 if big else 5;A=np.linspace(-1.02,1.02,N+1)
    for j in range(N):
        a,b=A[j]+.045,A[j+1]-.045;P=[V(np.sin(t)*r_*k,y*k,(.062+np.cos(t)*r_*1.02)*k) for y,r_ in((-.104,.059),(-.134,.055)) for t in(a,b)];f=np.array([[0,1,3],[0,3,2]]);v=np.array(P);n=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if n[2]>0 else f[:,::-1];t_=M(v,f,np.tile(hexc(0xFFF8E6),(2,1)),wrow(RG,4,B),None,10);t_.cc=np.array([[hexc(0xFFF8E6) if q<2 else hexc(0xD9C49A) for q in g] for g in f]);o.append(t_)
    q=np.linspace(-1.05,1.05,6);v=np.array([V(np.sin(t)*.052*k,y*k,(.060+np.cos(t)*.052)*k) for y in(-.098,-.130) for t in q]);f=np.array([g for i in range(5) for g in([i,i+1,i+7],[i,i+7,i+6])]);n=np.cross(v[f[4,1]]-v[f[4,0]],v[f[4,2]]-v[f[4,0]]);f=f if n[2]>0 else f[:,::-1];o.append(M(v,f,np.tile(hexc(0x3A2C24),(len(f),1)),wrow(RG,len(v),B),None,30))
    if eye:
        for s in(-1,1): g=plug(e(s*.049,-.012,.1215),(s*.25,.05,1),.022*k,.022*k,n=7,col=glow);g.em[:]=1;o.append(g)
    for m in o:
        m.v=rt.apply(m.v)+c
        if m.nn is not None: m.nn=rt.apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    return o
BEAST={}
def beast(c,k=1.,yaw=0,kind='wolf',col=None,horns=0,glow=None,tris=150):
    """звериный череп, мордой на +z: свод, надбровья, скулы, длинная морда, клыки. kind: wolf, bear или ox; horns длина рогов.
    Лепится один раз на вид и густоту, дальше только переносится"""
    key=(kind,tris);c=V(*c);rt=turn(yaw);big=tris>=260
    if key not in BEAST:
        W,L,H,T={'wolf':(.92,1.08,1.,1.),'bear':(1.12,.92,1.05,1.25),'ox':(1.02,1.22,.98,0)}[kind];z=lambda q:.05+(q-.05)*L
        ho=[ell((g*.084*W,.122,z(.075)),(.036,.036,.044),PIT,B,k=.008,sub=True) for g in(-1,1)]+[cone((g*.020*W,.106,z(.284)),(g*.021*W,.118,z(.232)),.013,.006,PIT,B,k=.008,sub=True) for g in(-1,1)]
        ps=[ell((0,.112,-.030),(.108*W,.088*H,.118),BNL,B,k=.02),cone((0,.180*H,-.115),(0,.172*H,.030),.014,.020,BNL,B,k=.03),cone((0,.112,.055),(0,.074,z(.262)),.074*W,.050*W,BNL,B,k=.03),ell((0,.068,z(.262)),(.052*W,.036,.036),BNL,B,k=.022)]
        ps+=[cone((g*.040*W,.172,.052),(g*.098*W,.150,.050),.020,.018,BNL,B,k=.022) for g in(-1,1)]+[cone((g*.112*W,.078,-.045),(g*.068*W,.056,z(.145)),.022,.022,BNL,B,k=.02) for g in(-1,1)]
        ps+=[ell((g*.142*W,.135,-.018),(.038,.040,.056),0,B,k=.022,sub=True) for g in(-1,1)]+ho
        m=sculpt(RG,ps,.0135 if big else .0175,tris,smooth=.005);pour(m,lambda v,n:bony(v,n,.0,.20,ho,tau=.010));o=[m]
        o+=[plug((g*.080*W,.124,z(.080)),(g*1.,.30,.62),.036,.034,n=9 if big else 7) for g in(-1,1)]+[plug((g*.021*W,.106,z(.268)),(g*.3,.75,.62),.014,.026,up=(0,.6,-1),n=6 if big else 5) for g in(-1,1)]
        te=[]
        if T: te+=[(g*.036*W,.050,z(.258),.054*T,.015*T) for g in(-1,1)]
        te+=[(g*(.044+.007*j)*W,.050,z(.205-.036*j),.026,.013) for g in(-1,1) for j in range(4 if big else 2)]
        if big: te+=[(x*W,.046,z(.290),.022,.010) for x in(-.017,0,.017)]
        for x,y,zz,h,r in te: o.append(horn([V(x,y,zz),V(x,y-h*.55,zz+.003),V(x,y-h,zz-.004)],[r,r*.8,r*.12],(0xE2CFA4,0xFFF6E0),0,5 if big else 4,1))
        BEAST[key]=o
    o=[]
    for m in BEAST[key]:
        q=M(m.v.copy(),m.f.copy(),m.fc.copy(),m.w.copy(),m.em.copy(),m.cr,None if m.nn is None else m.nn.copy(),None if m.cc is None else m.cc.copy());o.append(q)
    n=len(o);W={'wolf':.92,'bear':1.12,'ox':1.02}[kind]
    if col is not None:       # свой оттенок кости: темнота в глазницах и зубы остаются
        t=hexc(col)/hexc(0xE4D8BE);o[0].cc=np.clip(o[0].cc*t,0,1);o[0].fc=o[0].cc.mean(1)
    if glow:
        for m in o[1:3]:
            v=m.v.mean(0);e=M(v+(m.v-v)*.62+V(np.sign(v[0])*.012,.004,.008),m.f.copy(),np.tile(hexc(glow),(len(m.f),1)),m.w.copy(),np.ones(len(m.f)),60,m.nn.copy());o.append(e)
    if horns:
        for g in(-1,1): o.append(horn([V(g*.070*W,.155,-.030),V(g*(.150+.03*horns),.195,-.055),V(g*(.215+.07*horns),.265+.02*horns,-.035),V(g*(.235+.09*horns),.360+.05*horns,.010),V(g*(.205+.09*horns),.430+.08*horns,.045)],[.038,.034,.027,.016,.002],(0x5E4A38,0x9C7E54,0xEAD8AE),.8 if big else 0,7 if big else 5,3 if big else 2))
    for m in o:
        m.v=rt.apply(m.v*k)+c
        if m.nn is not None: m.nn=rt.apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    return o
def bone0(a,b,r=.022,n=6,c=(BNG,BND,BNL),tris=50):
    """длинная кость: тонкая середина, на концах по две головки"""
    a,b=V(*a),V(*b);d=b-a;L=np.linalg.norm(d);d/=L;x=np.cross(d,V(0,1,0));x=x/(np.linalg.norm(x)+1e-9) if np.linalg.norm(x)>1e-3 else V(1,0,0)
    P=[cone(a+d*r,b-d*r,r*.82,r*.82,BNL,B,k=r)]+[ell(p+x*s*r*.85-q*d*r*.15,(r*1.32,)*3,BNL,B,k=r*1.0) for p,q in((a,1),(b,-1)) for s in(-1,1)]
    m=sculpt(RG,P,r*.75,tris,smooth=r*.3);lo=m.v[:,1].min();return [pour(m,lambda v,n:bony(v,n,lo,lo+r*3.4,c=c))]
def horn(P,rs,cols,rings=0,n=7,sub=3):
    """рог: гладкий переход от тёмного основания к светлому острию, поперёк кольца"""
    X=smooth(P,sub);K=len(X);r=np.interp(np.linspace(0,len(P)-1,K),np.arange(len(P)),rs);u=np.linspace(0,1,K);C=np.array([hexc(c) for c in cols]);c=np.stack([np.interp(u,np.linspace(0,1,len(C)),C[:,i]) for i in range(3)],1)
    if rings: q=np.arange(K)%2;f=np.clip(1-u*1.35,0,1);r=r*(1+.13*(q*2-1)*f*rings);c=c*(1+.16*(q*2-1)*f)[:,None]
    T,U,W=frames(X);a=np.arange(n)*2*np.pi/n;g=[X[i]+(np.cos(a)[:,None]*U[i]+np.sin(a)[:,None]*W[i])*r[i] for i in range(K)];v=np.vstack(g+[X[-1:]+T[-1]*r[-1]]);f=[t for i in range(K-1) for k in range(n) for t in([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n],[i*n+k,(i+1)*n+(k+1)%n,(i+1)*n+k])]+[[(K-1)*n+k,(K-1)*n+(k+1)%n,K*n] for k in range(n)]
    f=np.array(f);nn=np.vstack([(p-X[i])/(np.linalg.norm(p-X[i],axis=1)[:,None]+1e-9) for i,p in enumerate(g)]+[T[-1:]]);z=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if z@nn[0]>0 else f[:,::-1];vc=np.vstack([np.repeat(c,n,0),c[-1:]]);return M(v,f,vc[f].mean(1),wrow(RG,len(v),B),None,60,nn[f],np.clip(vc[f],0,1))
def rib(P,rs,dirt=.5,n=6,sub=3,c=CB):
    """ребро или кость крыла: у хребта головка, к концу тоньше и темнее от пепла"""
    m=horn(P,rs,(c[2],c[2]),0,n,sub);return pour(m,lambda v,n_:bony(v,n_,0,dirt,c=c))
def put(s,ms,ao=.6,dist=.4,**k):
    """кости отдельной сеткой: метка KEEP бережёт мягкие нормали от trim.py"""
    s.mesh(ms,ao,sway=lambda v:1-KEEP,dist=dist,**k)
def aged(ms,seed,k=.9):
    """старая кость: бурые разводы и потёки, чистое белое остаётся пятнами"""
    from hewn import noise
    for m in ms:
        if m.cc is None: continue
        p=m.v[m.f].reshape(-1,3);c=m.cc.reshape(-1,3);w=np.clip((noise(p,(9.,6.,9.),seed)-.42)*2.6,0,1)*.62+np.clip((noise(p,(34.,8.,34.),seed+5)-.60)*4,0,1)*.45;w=(w*(c.mean(1)>.45))[:,None]
        m.cc=np.clip((c*(1-w)+c*hexc(0xC99A5C)*1.02*w)*k,0,1).reshape(-1,3,3);m.fc=m.cc.mean(1)
def skulls():
    """кучка черепов и костей"""
    s=S();ms=[]
    for x,z,y,k,a,w in((-.01,-.06,.135,1.14,8,30),(.225,.05,.125,1.04,-38,26),(-.215,.04,.120,1.0,44,34),(.02,.08,.310,1.06,-12,22)): ms+=skull0((x,y,z),k,a,False,230,nod=w)
    for k in range(5): a=k*1.3+.2;p=V(np.cos(a)*.32,.030+.012*(k%2),np.sin(a)*.32);d=V(np.cos(a+1.),.05*(k%2),np.sin(a+1.))*(.17-.02*(k%3));ms+=bone0(p-d,p+d,.021,tris=90)
    aged(ms,3);s.mesh(ms,.6,sway=lambda v:1-KEEP,moss=(0x5E7A42,.985,3.),dist=.35);return s.save('skulls')
def hornskull():
    """череп рогатого зверя в пустыне: длинная морда, пустые глазницы, кручёные рога, рядом рёбра в песке"""
    s=S();c=(0x9A7A50,0xDCC498,0xFBF0D6);ho=[ell((g*.098,.165,.075),(.040,.044,.050),PIT,B,k=.010,sub=True) for g in(-1,1)]+[cone((g*.026,.105,.405),(g*.030,.135,.300),.018,.012,PIT,B,k=.008,sub=True) for g in(-1,1)]
    ps=[ell((0,.170,-.02),(.128,.092,.130),BNL,B,k=.03),cone((0,.150,.06),(0,.080,.36),.088,.052,BNL,B,k=.04),ell((0,.075,.375),(.062,.040,.062),BNL,B,k=.03)]+[cone((g*.085,.205,-.01),(g*.108,.175,.13),.034,.022,BNL,B,k=.03) for g in(-1,1)]+[cone((g*.10,.115,.10),(g*.052,.075,.26),.024,.016,BNL,B,k=.02) for g in(-1,1)]+[ell((g*.185,.205,-.055),(.080,.045,.045),BNL,B,E(0,0,g*8),k=.03) for g in(-1,1)]+ho
    m=sculpt(RG,ps,.017,440,smooth=.006);pour(m,lambda v,n:bony(v,n,.02,.25,ho,c,.016));ms=[m]+[plug((g*.092,.168,.078),(g,.35,.35),.040,.036) for g in(-1,1)]+[plug((g*.026,.112,.372),(g*.35,.75,.7),.017,.042,up=(0,.6,-1),n=7) for g in(-1,1)]
    for g in(-1,1): ms.append(horn([V(g*.22,.210,-.060),V(g*.36,.235,-.075),V(g*.47,.330,-.050),V(g*.49,.460,.010),V(g*.43,.560,.060)],[.046,.042,.033,.020,.003],(0x6E5638,0xA08458,0xE6D2A6),1.,7,3))
    for k in range(4):       # рёбра торчат из песка
        z=-.24-.115*k;h=(.24,.27,.24,.17)[k]
        for g in(-1,1): 
            if (k,g)!=(2,1): ms.append(horn([V(g*.015,h,z),V(g*.13,h*.97,z-.01),V(g*.20,h*.55,z-.03),V(g*.19,-.03,z-.05)],[.017,.019,.016,.010],(0xF6EACB,0xDCC498,0xA88A5C),0,5,2))
        ms.append(sculpt(RG,[ell((0,h,z),(.034,.030,.036),BNL,B,k=.01),cone((0,h,z),(0,h+.065,z-.03),.016,.006,BNL,B,k=.012)],.013,60,smooth=.005));pour(ms[-1],lambda v,n:bony(v,n,.05,.34,(),c))
    s.mesh(ms,.55,sway=lambda v:1-KEEP,dist=.35);return s.save('hornskull')
def wing(root,tips,cols,rng,ragged=.5):
    """обрывки перепонки между пальцами: у пальцев держится, посередине провисла и порвана"""
    ms=[];C=[hexc(x) for x in cols]
    for j in range(len(tips)-1):
        a,b=V(*tips[j]),V(*tips[j+1]);nu,nw=7,7;w=np.linspace(0,1,nw);cut=ragged*(.62+.38*np.abs(2*w-1)**1.3)*(1+.24*np.sin(np.arange(nw)*2.6+j*1.7))*rng.uniform(.88,1.1);g=[]
        for i in range(nu):
            u=.10+(.92*cut-.10)*i/(nu-1);q=V(*root)+((a-V(*root))[None]*(1-w)[:,None]+(b-V(*root))[None]*w[:,None])*u[:,None];q[:,1]+=.10*np.sin(np.pi*np.clip(u,0,1))-.07*np.sin(np.pi*w)+.02;q[:,1]=np.maximum(q[:,1],.035+.01*rng.random(nw));g.append(q)
        v=np.vstack(g);f=[];hole=(3+(j%2),2+j%3)
        for i in range(nu-1):
            for k in range(nw-1):
                if (i,k)==hole: continue
                f+=[[i*nw+k,(i+1)*nw+k,(i+1)*nw+k+1],[i*nw+k,(i+1)*nw+k+1,i*nw+k+1]]
        f=np.array(f);z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);f=f if z[:,1].sum()>0 else f[:,::-1];z=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn=np.zeros_like(v)
        for k in range(3): np.add.at(nn,f[:,k],z)
        nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9;e=np.repeat(np.linspace(0,1,nu),nw);fold=np.tile(np.abs(np.sin(w*np.pi*3)),nu);vc=C[0]+(C[1]-C[0])*(.65*fold+.35*(1-e))[:,None];vc=vc*(1-.45*np.clip(e*1.6-.8,0,1))[:,None]+C[2]*(.45*np.clip(e*1.6-.8,0,1))[:,None];ms.append(M(v,f,vc[f].mean(1),wrow(RG,len(v),B),None,70,nn[f],np.clip(vc[f],0,1)))
    return ms
def wyrmhead(k,at,q):
    """череп дракона с раскрытой пастью: надбровья, ноздри, рога кольцами, зубы разной длины. Смотрит на +z"""
    ho=[ell((g*.285,.80,.26),(.115,.105,.15),PIT,B,k=.02,sub=True) for g in(-1,1)]+[ell((g*.33,.74,-.12),(.07,.10,.13),PIT,B,k=.03,sub=True) for g in(-1,1)]+[ell((g*.085,.665,1.17),(.042,.045,.085),PIT,B,k=.012,sub=True) for g in(-1,1)]
    ps=[ell((0,.78,-.08),(.40,.32,.44),BNL,B,k=.08),cone((0,.74,.20),(0,.56,1.12),.27,.165,BNL,B,k=.10,flat=(1.05,.74,1)),cone((0,.88,.10),(0,.68,1.00),.07,.045,BNL,B,k=.06),ell((0,.63,1.12),(.17,.095,.12),BNL,B,k=.05)]
    ps+=[cone((g*.13,.98,-.08),(g*.29,.90,.36),.080,.040,BNL,B,k=.09) for g in(-1,1)]+[cone((g*.35,.68,.32),(g*.37,.64,-.24),.07,.085,BNL,B,k=.05) for g in(-1,1)]+[ell((g*.24,.98,-.24),(.13,.11,.13),BNL,B,k=.05) for g in(-1,1)]+ho+[ell((0,.42,.40),(.17,.10,.66),PIT,B,k=.03,sub=True)]
    m=sculpt(RG,ps,.036,760,smooth=.012);pour(m,lambda v,n:bony(v,n,.35,1.02,ho,CB,.030));o=[m]
    for g in(-1,1):
        o+=[plug((g*.262,.80,.262),(g,.12,.34),.112,.100,deep=.5),plug((g*.082,.690,1.165),(g*.45,.6,.75),.036,.060,up=(0,.4,-1),n=7,deep=.5)]
        e=plug((g*.292,.795,.280),(g,.12,.40),.044,.052,n=6,deep=.5,col=0xFF7A26);e.em[:]=1;o.append(e)
        o.append(horn([V(g*.25,1.00,-.24),V(g*.42,1.20,-.44),V(g*.58,1.38,-.78),V(g*.62,1.62,-1.10),V(g*.50,1.96,-1.32)],[.140,.124,.098,.062,.006],(0x5A4634,0x7E654A,0xBFA37A,0xE8D4AC),1.,8,4))
        o.append(horn([V(g*.37,.80,-.30),V(g*.60,.82,-.56),V(g*.70,.98,-.88)],[.080,.055,.005],(0x6A543E,0xC9AE84),1.,6,3))
        for j in range(8): z=.30+.112*j;x=.275-.115*j/7;L=(.15,.23,.16,.27,.15,.21,.33,.18)[j];o.append(horn([V(g*x,.575-.012*j,z),V(g*x*1.10,.575-.012*j-L*.5,z+.02),V(g*x*1.02,.575-.012*j-L,z-.02)],[.038,.029,.002],(0xD8C49A,0xFFF6E0),0,5,1))
        j_=horn([V(g*.37,.56,-.26),V(g*.37,.26,-.02),V(g*.32,.15,.36),V(g*.20,.10,.86),V(g*.06,.11,1.06)],[.085,.100,.085,.070,.060],(BNL,BNL),0,7,3);o.append(pour(j_,lambda v,n:bony(v,n,.0,.5,c=CB)))
        for j in range(6): z=.24+.135*j;x=.33-.20*(j/5)**1.2;L=(.13,.19,.12,.22,.13,.17)[j];o.append(horn([V(g*x,.17,z),V(g*x*.98,.17+L*.6,z+.03),V(g*x*.96,.17+L,z+.01)],[.034,.024,.002],(0xD8C49A,0xFFF6E0),0,5,1))
    for x in o:
        x.v=q.apply(x.v*k)+V(*at)
        if x.nn is not None: x.nn=q.apply(x.nn.reshape(-1,3)).reshape(-1,3,3)
    return o
def wyrm():
    """скелет дракона: рёбра держатся на хребте, под ними проход; голова на +z, хвост уходит в пепел, сбоку крыло с обрывками перепонки"""
    s=S();rng=np.random.default_rng(2700);ms=[];sp=line([(1.5,.02,-7.4),(.9,.16,-6.2),(.25,.75,-4.8),(0,1.75,-3.3),(0,2.42,-1.4),(0,2.52,.4),(0,2.28,2.0),(0,1.72,3.3),(0,1.12,4.3)],30);n=len(sp);d=np.gradient(sp,axis=0)
    # один позвонок: тело с перетяжкой, остистый отросток назад, два боковых
    def vert(side,tris):
        g=[cone((0,0,-.11),(0,0,.11),.125,.125,BNL,B,k=.03),ell((0,0,-.13),(.155,.140,.045),BNL,B,k=.03),ell((0,0,.13),(.155,.140,.045),BNL,B,k=.03),cone((0,.10,.0),(0,.42,-.16),.062,.026,BNL,B,k=.05,flat=(.6,1,1.5))]
        if side: g+=[cone((x*.10,.03,0),(x*.34,.07,-.05),.050,.030,BNL,B,k=.04) for x in(-1,1)]
        return sculpt(RG,g,.030,tris,smooth=.012)
    big,small=vert(True,92),vert(False,52)
    for i in range(n):
        t=d[i]/np.linalg.norm(d[i]);k=.30+.75*np.sin(np.pi*np.clip((i+1)/(n*.75),0,1))**.6 if i<n*.5 else 1.05-.22*(i-n*.5)/(n*.5);q=turn(np.degrees(np.arctan2(t[0],t[2])),-np.degrees(np.arcsin(t[1])),rng.uniform(-3,3));side=k>.62 and i%2==0;b=big if side else small;v=q.apply(b.v*V(k,k*rng.uniform(.94,1.08),min(1.,k+.25)))+sp[i];nn=q.apply(b.nn.reshape(-1,3)).reshape(-1,3,3)
        m=M(v,b.f,b.fc,b.w,None,60,nn);y=sp[i][1];pour(m,lambda v,n_:bony(v,n_,y-.30*k,y+.34*k,c=CB),rng.uniform(.93,1.04));ms.append(m)
    ms.append(pour(horn(sp[1:-1:2],[.05+.05*np.sin(np.pi*min(1,i/9)) for i in range(len(sp[1:-1:2]))],(BNG,BNG),0,5,1),lambda v,n_:np.tile(hexc(0x8E7A5E),(len(v),1))))      # тёмные хрящи между позвонками
    for q,z in enumerate(np.linspace(-2.75,2.15,9)):     # рёбра
        h=np.interp(z,sp[:,2],sp[:,1]);k=1-.045*abs(q-4)**1.35
        for sg in(-1,1):
            if (q,sg)==(7,1): continue
            brk=(q,sg) in((2,-1),(5,1));t=np.linspace(0,.55 if brk else 1,6 if brk else 10);w=1.86*k;P=[V(sg*(.12+w*np.sin(np.pi*(.62*x+.02))**.9),h*np.cos(x*np.pi*.5)**.72-(.22 if x>.97 else 0),z-.30*x+.06*np.sin(x*4+q)) for x in t]
            rs=[(.088 if x<.06 else .118-.058*x)*(k*.3+.7)*(1.1 if x<.2 else 1.) for x in t]
            if brk: rs[-1]=.05
            ms.append(rib(P,rs,.9,6,1))
    ms+=wyrmhead(1.24,V(0,.0,4.72),turn(9,0,4))
    # крыло: плечо, предплечье и пальцы веером по земле, между ними обрывки перепонки
    a=V(.55,1.55,1.2);e=V(2.3,.55,1.9);w=V(3.1,.16,.5);bump=lambda p,r:pour(sculpt(RG,[ell(p,(r,r*.85,r),BNL,B)],r*.5,56,smooth=.01),lambda v,n_:bony(v,n_,0,.9,c=CB));ms+=[rib([a,(a*2+e)/3+V(0,.05,0),(a+e*2)/3+V(0,.06,0),e],[.145,.092,.090,.130],1.2,7,3),rib([e,(e*2+w)/3+V(.04,.02,0),(e+w*2)/3+V(.04,.02,0),w],[.120,.078,.076,.120],.7,7,3),bump(e,.165),bump(w,.150)]
    T=[V(x,.05,z) for x,z in((5.4,2.2),(5.9,.5),(5.4,-1.3),(4.0,-2.6))]
    for j,f in enumerate(T): m_=(w+f)/2;ms+=[rib([w,w+(m_-w)*.5+V(0,.07,0),m_+V(0,.08,0)],[.085,.062,.075],.5,6,3),rib([m_+V(0,.08,0),m_+(f-m_)*.5+V(0,.05,0),f],[.075,.045,.006],.4,6,3)]
    ms+=wing(w,T,(0x43302E,0x6E4C40,0x2E2422),rng,1.02)
    for x,z,q in((.4,-6.6,.62),(3.1,.4,.42),(0,5.75,.66),(1.9,.2,.44),(-1.9,-1.6,.46),(1.8,-2.6,.40),(-1.75,1.0,.38)):      # намело пепла
        m=sculpt(RG,[ell((x,-.06,z),(q,.20,q*.78),DUST,B),ell((x+q*.45,-.07,z+q*.3),(q*.6,.15,q*.5),DUST,B,k=.08)],.07,90,smooth=.02);ms.append(pour(m,lambda v,n_:hexc(0x6E626A)+(hexc(0xAFA0A2)-hexc(0x6E626A))*np.clip(.25+.6*n_[:,1]+1.2*v[:,1],0,1)[:,None]))
    s.mesh(ms,.62,sway=lambda v:1-KEEP,dist=.7);return s.save('wyrm0')
JOBS=dict(skulls=skulls,hornskull=hornskull,wyrm0=wyrm)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or JOBS: print(str(JOBS[n]())[:100])
