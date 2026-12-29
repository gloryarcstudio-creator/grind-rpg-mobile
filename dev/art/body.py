"""Тело и одежда людей. Туловище, рука и нога заданы поверхностями: точка по высоте (или длине) и углу. На поверхность слоями ложатся
рубаха, жилет, ремни, шнуровка, канты и заклёпки, поэтому всё сидит по фигуре и двигается вместе с ней. Кисти с пальцами, сапоги с подошвой."""
from dress import *
from scipy.interpolate import PchipInterpolator as Curve
rad=np.radians
SD=(('.L',1),('.R',-1))
def curve(d): k=sorted(d);return Curve(k,[d[i] for i in k],extrapolate=True)
def smooth(a,b,x): return sm(a,b,x)
class Surf:
    """поверхность: at(u,t) точка, weigh(P) веса костей. t в градусах, u растёт вверх или наружу, mid — где проверить, куда смотрит нормаль"""
    def __init__(s,H,at,weigh,mid=1.2):
        s.H=H;s.at_=at;s.w=weigh;s.flip=False;t=np.arange(8)*45.;p=at(np.full(8,mid),t);s.flip=((p-p.mean(0))*s.normal(np.full(8,mid),t)).sum()<0
    def at(s,u,t,off=0.):
        u=np.asarray(u,float);t=np.asarray(t,float);u,t=np.broadcast_arrays(u,t);p=s.at_(u,t)
        return p if np.ndim(off)==0 and off==0 else p+s.normal(u,t)*np.asarray(off,float)[...,None]
    def normal(s,u,t):
        a=s.at_(u+.004,t)-s.at_(u-.004,t);b=s.at_(u,t+3)-s.at_(u,t-3);n=np.cross(a,b)*(-1 if s.flip else 1);return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9)
    def mesh(s,P,col,shade=None,em=0,crease=60,closed=False,lone=None):
        """сетка точек [ряд][столбец]. col: цвет, список по рядам или функция (ряд,столбец)"""
        P=np.asarray(P,float);r,k=P.shape[:2];v=P.reshape(-1,3);f=[];fc=[];cc=[];get=col if callable(col) else (lambda i,j:col[min(i,len(col)-1)]) if isinstance(col,(list,tuple)) else (lambda i,j:col);sh=np.ones((r,k)) if shade is None else np.broadcast_to(shade,(r,k));sh=sh.reshape(-1);T={}
        for i in range(r-1):
            for j in range(k if closed else k-1):
                a=i*k+j;b=i*k+(j+1)%k;c=get(i,j)
                if c is None: continue
                q=[[a,b,b+k],[a,b+k,a+k]] if np.linalg.norm(v[a]-v[b+k])<=np.linalg.norm(v[b]-v[a+k]) else [[a,b,a+k],[b,b+k,a+k]];C=T.setdefault(c,(hexc(c),tone_(c)))
                for t in q:
                    if np.linalg.norm(np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]]))<1e-9: continue
                    f.append(t);fc.append(C[0]);cc.append([hue(C[0],sh[x],C[1]) for x in t])
        f=np.array(f);w=s.w(v) if lone is None else wrow(s.H,len(v),lone);return M(v,f,np.array(fc),w,np.full(len(f),float(em)),crease,None,np.array(cc))
    def _out(s,m,ref):
        """развернуть треугольники лицом наружу: ref — точки внутри"""
        n=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);c=m.v[m.f].mean(1)
        if (n*(c-ref(c))).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1] if m.cc is not None else None
        return m
    def shell(s,us,n,col,off=0.,shade=None,t0=0.,t1=360.,rim=0.,em=0,crease=60,fold=None):
        """одежда: ряды us, n столбцов. rim: толщина края. off и fold — отступ числом или функцией (u,t); col(u,t), shade(u,t) можно функцией"""
        us=np.asarray(us,float);full=t1-t0>=359.9;ts=t0+(t1-t0)*np.arange(n if full else n+1)/n;U,T=np.meshgrid(us,ts,indexing='ij')
        O=np.broadcast_to(off(U,T) if callable(off) else off,U.shape).astype(float).copy()
        if fold is not None: O=O+fold(U,T)
        P=s.at(U,T,O);C=(lambda i,j:col((us[min(i,len(us)-1)]+us[min(i+1,len(us)-1)])/2,(ts[j]+(ts[j+1] if j+1<len(ts) else t1))/2)) if callable(col) else col
        S=np.ones(U.shape) if shade is None else np.broadcast_to(shade(U,T),U.shape).copy()
        if fold is not None: d=fold(U,T);S=S*(1+.20*np.clip(d/max(1e-6,np.abs(d).max()),-1,1))
        o=[s.mesh(P,C,S,em,crease,full)]
        if rim:      # загнутый край: виден как толщина ткани
            Q=s.at(U,T,O-rim);gc=C if callable(C) else (lambda i,j:col[min(i,len(col)-1)]) if isinstance(col,(list,tuple)) else (lambda i,j:col)
            for r in(0,len(us)-1): o.append(s.mesh(np.stack([P[r],Q[r]]),lambda i,j,r=r:gc(min(r,len(us)-2),j),np.stack([S[r]*1.04,S[r]*.70]),em,20,full))
            if not full:
                for c in(0,len(ts)-1): o.append(s.mesh(np.stack([P[:,c],Q[:,c]]),lambda i,j,c=c:gc(j,min(c,len(ts)-2)),np.stack([S[:,c]*1.04,S[:,c]*.70]),em,20))
        n_=s.normal(U,T).reshape(-1,3);V_=P.reshape(-1,3);m=o[0];q=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])
        if (q*n_[m.f].mean(1)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
        for e in o[1:]: e.f=np.vstack([e.f,e.f[:,::-1]]);e.cc=np.concatenate([e.cc,e.cc[:,::-1]]);e.fc=np.vstack([e.fc]*2);e.em=np.r_[e.em,e.em];e.cr=np.r_[e.cr,e.cr]
        if rim: # край нужен только наружной стороной
            c0=V_.mean(0)
            for k,e in enumerate(o[1:]):
                r=k if k<2 else None;h=len(e.f)//2;q=np.cross(e.v[e.f[:h,1]]-e.v[e.f[:h,0]],e.v[e.f[:h,2]]-e.v[e.f[:h,0]])
                if k<2: ax=(P[0]-P[min(1,len(us)-1)]).mean(0) if k==0 else (P[-1]-P[-2]).mean(0)
                else: ax=(P[:,0]-P[:,1]).mean(0) if k==2 else (P[:,-1]-P[:,-2]).mean(0)
                a=slice(0,h) if (q@ax).sum()>0 else slice(h,None);o[k+1]=M(e.v,e.f[a],e.fc[a],e.w,e.em[a],e.cr[a],None,e.cc[a])
        return M.join(o)
    def band(s,u,w,h,col,n=16,t0=0.,t1=360.,off=0.,em=0,edge=None,tilt=None):
        """выпуклый обруч: кант, манжета, пояс. tilt(t) сдвигает его по u"""
        full=t1-t0>=359.9;ts=t0+(t1-t0)*np.arange(n if full else n+1)/n;d=tilt(ts) if tilt else 0.;R_=[(-.5,-.004),(-.40,h),(.40,h),(.5,-.004)];P=np.stack([s.at(u+w*a+d,ts,off+b) for a,b in R_])
        m=s.mesh(P,[edge or col,col,edge or col],np.array([[.72],[1.06],[1.06],[.72]]),em,24,full);U=np.stack([np.broadcast_to(u+w*a+d,ts.shape) for a,_ in R_]);nn=s.normal(U,np.stack([ts]*4)).reshape(-1,3);q=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])
        if (q*nn[m.f].mean(1)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
        return m
    def strap(s,path,w,h,col,off=0.,em=0,loop=False,edge=None,taper=False):
        """лента по точкам (u,t): ремень, шов, вышивка. w — число или список"""
        p=np.array(path,float);p=np.vstack([p,p[:1]]) if loop else p;C=s.at(p[:,0],p[:,1],off);N=s.normal(p[:,0],p[:,1]);d=np.gradient(C,axis=0) if len(C)>2 else np.array([C[1]-C[0]]*2)
        if loop: d[0]=d[-1]=C[1]-C[-2]
        x=np.cross(N,d);x/=np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9);k=np.broadcast_to(np.asarray(w,float),len(C)).copy()/2
        if taper: k[0]*=.12;k[-1]*=.12
        P=np.stack([C-x*k[:,None]-N*.004,C-x*k[:,None]*.82+N*h,C+x*k[:,None]*.82+N*h,C+x*k[:,None]-N*.004],1)
        cols=[edge or col,col,edge or col];m=s.mesh(P,lambda i,j:cols[j],np.array([[.72,1.06,1.06,.72]]),em,24);nn=np.repeat(N,4,axis=0);q=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])
        if (q*nn[m.f].mean(1)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
        return m
    def frame(s,u,t,off=0.,turn=0.):
        """оси вещи на поверхности: вбок, вдоль u, наружу"""
        c=s.at(u,t,off);n=s.normal(u,t);y=s.at_(np.asarray(u+.01),np.asarray(float(t)))-s.at_(np.asarray(u-.01),np.asarray(float(t)));y=y-n*(y@n);y/=np.linalg.norm(y);x=np.cross(y,n);a=rad(turn);return c,x*np.cos(a)+y*np.sin(a),y*np.cos(a)-x*np.sin(a),n
    def put(s,m,u=None): m.w=s.w(m.v);return m
    def stud(s,u,t,r,h,col,n=6,off=0.,em=0):
        c,x,y,z=s.frame(u,t,off);q=np.arange(n)*2*np.pi/n+.3;d=np.cos(q)[:,None]*x+np.sin(q)[:,None]*y;v=np.vstack([c-z*.002+d*r,c+z*h*.7+d*r*.78,c+z*h]);f_=[t for i in range(n) for j in[(i+1)%n] for t in([i,j,n+j],[i,n+j,n+i],[n+i,n+j,2*n])]
        if np.cross(v[f_[0][1]]-v[f_[0][0]],v[f_[0][2]]-v[f_[0][0]])@(v[f_[0][0]]-c)<0: f_=[t[::-1] for t in f_]
        return s.put(M(v,f_,np.tile(hexc(col),(len(f_),1)),np.zeros((len(v),1)),np.full(len(f_),float(em)),50))
    def box(s,u,t,hx,hy,hz,col,off=0.,turn=0.,bev=.8,em=0): c,x,y,z=s.frame(u,t,off,turn);return s.put(brick(s.H,c+z*hz*.7,hx,hy,hz,col,(x,y,z),em,bev))
    def buckle(s,u,t,w,h,col,off=0.,pin=None,turn=0.):
        """пряжка: рамка и язычок"""
        c,x,y,z=s.frame(u,t,off,turn);o=[];k=.007
        for a,b,hx,hy in((0,h,w+k,k),(0,-h,w+k,k),(w,0,k,h),(-w,0,k,h)): o.append(s.put(brick(s.H,c+x*a+y*b+z*.004,hx,hy,.006,col,(x,y,z))))
        o.append(s.put(brick(s.H,c+x*w*.2+z*.008,w*.8,.0035,.005,pin or col,(x,y,z))));return M.join(o)
    def lace(s,us,t,col,at=0.,w=.0065,h=.005,off=0.,studs=None):
        """шнуровка крест-накрест между краями at-t и at+t"""
        o=[]
        for a,b in zip(us[:-1],us[1:]): o+=[s.strap([(a,at-t),(b,at+t)],w,h,col,off),s.strap([(a,at+t),(b,at-t)],w,h*1.5,col,off)]
        if studs: o+=[s.stud(u,at+k*t,.007,.007,studs,5,off) for u in us for k in(-1,1)]
        return M.join(o)
    def pouch(s,u,t,w,h,d,col,flap,clasp,off=0.):
        """подсумок на поясе с клапаном"""
        c,x,y,z=s.frame(u,t,off);X=(x,y,z);o=[brick(s.H,c+z*d*.8,w,h,d,col,X),brick(s.H,c+z*d*.95+y*h*.45,w*1.08,h*.58,d*.98,flap,X),brick(s.H,c+z*d*1.95+y*h*.02,w*.20,h*.22,.005,clasp,X)]
        m=M.join(o);m.w=np.tile(s.w(c[None]),(len(m.v),1));return m
def brick(H,c,hx,hy,hz,col,ax,em=0,k=.72):
    """низкий брусок без дна: рамки пряжек, пластинки, застёжки"""
    x,y,z=ax;v=np.array([c+x*hx*a+y*hy*b-z*hz for a,b in((1,1),(-1,1),(-1,-1),(1,-1))]+[c+x*(hx-min(hx,hy)*(1-k))*a+y*(hy-min(hx,hy)*(1-k))*b+z*hz for a,b in((1,1),(-1,1),(-1,-1),(1,-1))]);f=[[4,5,6],[4,6,7]]
    for i in range(4): j=(i+1)%4;f+=[[i,j,4+j],[i,4+j,4+i]]
    m=M(v,f,np.tile(hexc(col),(10,1)),np.zeros((8,len(H.names))),np.full(10,float(em)),20);q=np.cross(v[5]-v[4],v[6]-v[4])@z
    if q<0: m.f=m.f[:,::-1]
    t=m.v[m.f];n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);bad=(n*(t.mean(1)-c)).sum(1)<0;m.f[bad]=m.f[bad][:,::-1];return m
def loftbox_(H,c,hx,hy,hz,col,b,em,bev,ax):
    from hero_defs import loftbox
    return loftbox(H,c,hx,hy,hz,col,b,em,bev,ax)
# ---------- веса ----------
def table(H,x,T):
    """веса по таблице {координата:{кость:доля}}"""
    k=sorted(T);w=np.zeros((len(x),len(H.names)))
    for n in {b for r in T.values() for b in r}: w[:,H.i(n)]=np.interp(x,k,[T[i].get(n,0.) for i in k])
    return w/np.maximum(w.sum(1,keepdims=True),1e-9)
def wtorso(H):
    T={.72:dict(leg=.92,Hips=.04,Body=.04),.84:dict(leg=.74,Hips=.12,Body=.14),.92:dict(leg=.40,Hips=.30,Body=.30),.99:dict(leg=.16,Hips=.46,Body=.38),1.05:dict(Hips=.22,Abdomen=.52,Body=.26),1.13:dict(Abdomen=.66,Torso=.34),1.23:dict(Torso=.84,Abdomen=.16),1.33:dict(Torso=.66,Chest=.20,arm=.14),1.40:dict(Torso=.20,Chest=.50,arm=.30),1.46:dict(Chest=.64,arm=.36),1.51:dict(Chest=.70,arm=.12,Neck=.18),1.56:dict(Chest=.15,Neck=.85)}
    def f(P):
        P=np.asarray(P,float).reshape(-1,3);k=sorted(T);g=lambda n:np.interp(P[:,1],k,[T[i].get(n,0.) for i in k]);w=np.zeros((len(P),len(H.names)))
        for n in('Hips','Body','Abdomen','Torso','Chest','Neck'): w[:,H.i(n)]+=g(n)
        l=g('leg');side=smooth(-.07,.07,P[:,0]);w[:,H.i('UpperLeg.L')]+=l*side;w[:,H.i('UpperLeg.R')]+=l*(1-side);a=g('arm');q=smooth(.02,.15,np.abs(P[:,0]))
        w[:,H.i('Shoulder.L')]+=a*q*(P[:,0]>0);w[:,H.i('Shoulder.R')]+=a*q*(P[:,0]<=0);w[:,H.i('Chest')]+=a*(1-q);return w/w.sum(1,keepdims=True)
    return f
def warm(H,sd):
    T={.06:{'Chest':.55,'Shoulder'+sd:.45},.11:{'Shoulder'+sd:.80,'Chest':.20},.150:{'Shoulder'+sd:.60,'UpperArm'+sd:.40},.195:{'Shoulder'+sd:.18,'UpperArm'+sd:.82},.245:{'UpperArm'+sd:1.},.295:{'UpperArm'+sd:1.},.334:{'UpperArm'+sd:.5,'LowerArm'+sd:.5},.375:{'LowerArm'+sd:1.},.535:{'LowerArm'+sd:1.},.568:{'LowerArm'+sd:.5,'Wrist'+sd:.5},.60:{'Wrist'+sd:1.}}
    return lambda P:table(H,np.abs(np.asarray(P).reshape(-1,3)[:,0]),T)
def wleg(H,sd):
    T={.03:{'Foot'+sd:1.},.075:{'Foot'+sd:.72,'LowerLeg'+sd:.28},.125:{'LowerLeg'+sd:1.},.465:{'LowerLeg'+sd:1.},.534:{'LowerLeg'+sd:.5,'UpperLeg'+sd:.5},.605:{'UpperLeg'+sd:1.},.84:{'UpperLeg'+sd:1.},.93:{'UpperLeg'+sd:.62,'Hips':.20,'Body':.18},1.0:{'UpperLeg'+sd:.16,'Hips':.46,'Body':.38}}
    return lambda P:table(H,np.asarray(P).reshape(-1,3)[:,1],T)
# ---------- фигура ----------
def torso(H,fem=False,k=1.,girth=1.,bust=1.,belly=0.):
    """туловище от паха (0.84) до шеи (1.53). k — ширина плеч и груди, girth — толщина, belly — живот"""
    if fem: a=curve({.84:.128,.90:.153,.96:.156,1.02:.136,1.09:.112,1.16:.112,1.24:.124,1.32:.136,1.39:.141,1.445:.128,1.475:.092,1.50:.060,1.54:.049});F=curve({.84:.066,.90:.088,.96:.094,1.02:.090,1.09:.083,1.16:.084,1.24:.092,1.32:.097,1.39:.088,1.445:.070,1.475:.056,1.50:.048,1.54:.046});B=curve({.84:.072,.90:.098,.96:.098,1.02:.082,1.09:.070,1.16:.073,1.24:.082,1.32:.088,1.39:.088,1.445:.080,1.475:.068,1.50:.056,1.54:.050})
    else: a=curve({.84:.120,.90:.140,.96:.142,1.02:.136,1.09:.132,1.16:.137,1.24:.148,1.32:.160,1.39:.166,1.445:.150,1.475:.108,1.50:.070,1.54:.057});F=curve({.84:.066,.90:.088,.96:.096,1.02:.100,1.09:.102,1.16:.106,1.24:.112,1.32:.114,1.39:.104,1.445:.082,1.475:.064,1.50:.054,1.54:.050});B=curve({.84:.070,.90:.094,.96:.096,1.02:.088,1.09:.082,1.16:.088,1.24:.098,1.32:.104,1.39:.104,1.445:.092,1.475:.076,1.50:.062,1.54:.055})
    def at(u,t):
        q=rad(t);c=np.cos(q);s_=np.sin(q);w=a(u)*(1+(k-1)*smooth(1.0,1.25,u)*smooth(1.53,1.44,u))*girth;f=F(u)*girth+belly*np.exp(-((u-1.06)/.10)**2);b=B(u)*girth;p=.86;x=np.sign(s_)*np.abs(s_)**p*w;z=np.where(c>0,f,b)*np.sign(c)*np.abs(c)**p
        tt=(np.asarray(t)+180)%360-180
        if fem: z=z+.030*bust*np.exp(-((np.abs(tt)-33)/20)**2-((u-1.318)/.050)**2)*np.where(u>1.318,1,1)
        else: z=z+.011*np.exp(-((np.abs(tt)-32)/22)**2-((u-1.350)/.045)**2)
        z=z+np.where(np.abs(tt)>120,-.008*np.exp(-((np.abs(tt)-150)/18)**2-((u-1.36)/.07)**2),0);return np.stack([x,np.broadcast_to(u,x.shape),z-.004],-1)
    return Surf(H,at,wtorso(H))
def arm(H,sd,fem=False,k=1.,puff=0.,cuff=0.):
    """рука от плеча (0.10) до запястья (0.60). t: 0 вверх, 90 вперёд"""
    s=1 if sd=='.L' else -1
    R1=curve({.08:.044,.12:.052,.16:.055,.20:.052,.26:.046,.32:.042,.35:.042,.40:.044,.46:.038,.54:.027,.60:.024} if fem else {.08:.056,.12:.068,.16:.073,.20:.069,.26:.059,.32:.051,.35:.049,.40:.053,.46:.045,.54:.032,.60:.028});cz=curve({.06:.0,.15:.010,.25:.010,.334:.008,.45:.022,.568:.038,.62:.041})
    def at(u,t):
        q=rad(t);r=R1(u)*k+puff*np.exp(-((u-.23)/.05)**2)+cuff*smooth(.42,.57,u);x=np.broadcast_to(u,q.shape) if np.ndim(u)<np.ndim(q) else u;y=1.433+np.cos(q)*r*np.where(np.cos(q)<0,1.0+.10*smooth(.2,.12,u),1.)-.010*smooth(.18,.08,u);z=cz(u)+np.sin(q)*r*np.interp(u,[.12,.2,.45,.58],[1.05,1.02,1.04,1.22]);return np.stack([np.broadcast_to(x*s,y.shape),y,z],-1)
    return Surf(H,at,warm(H,sd),.4)
def leg(H,sd,fem=False,k=1.,baggy=0.,tuck=.42):
    """нога от бедра (0.95) до щиколотки (0.05). baggy — напуск штанов над сапогом на высоте tuck. t: 0 вперёд, 90 наружу"""
    s=1 if sd=='.L' else -1
    R1=curve({.04:.036,.10:.036,.16:.040,.26:.052,.36:.056,.44:.051,.52:.054,.58:.060,.68:.073,.78:.084,.88:.090,.96:.080} if fem else {.04:.042,.10:.042,.16:.047,.26:.060,.36:.064,.44:.059,.52:.062,.58:.067,.68:.077,.78:.086,.88:.090,.96:.080});cx=curve({.04:.118,.30:.116,.53:.114,.75:.102,.90:.090,.96:.084});cz=curve({.04:.012,.20:.010,.34:.012,.53:.028,.70:.016,.90:.002,.96:.0})
    def at(u,t):
        q=rad(t);r=R1(u)*k+baggy*np.exp(-((u-tuck-.055)/.075)**2)*np.where(u>tuck,1,np.exp(-((u-tuck)/.02)**2));c=np.cos(q);b=np.where(c<0,1+.16*np.exp(-((u-.34)/.09)**2),1+.10*np.exp(-((u-.53)/.04)**2));y=np.broadcast_to(u,q.shape) if np.ndim(u)<np.ndim(q) else u
        return np.stack([s*(cx(u)+np.sin(q)*r),np.broadcast_to(y,q.shape),cz(u)+c*r*b*1.04],-1)
    return Surf(H,at,wleg(H,sd),.4)
# складки ткани
def creases(amp,f=3.,ph=0.,u0=None,w=.05,slope=0.):
    """поперечные складки у сгиба u0: гребни идут наискось вокруг"""
    return lambda U,T:amp*np.sin(U*2*np.pi*f/.1+rad(T)*slope+ph+1.3*np.sin(rad(T)*2+ph))*(1. if u0 is None else np.exp(-((U-u0)/w)**2))
def pleat(amp,n,ph=0.,u0=0.,u1=1.): return lambda U,T:amp*np.cos(rad(T)*n+ph)*smooth(u0,u1,U)
def both(*f): return lambda U,T:sum(g(U,T) for g in f)
# ---------- кисть и ступня ----------
def fist(H,sd,skin,k=1.,nail=None,glove=False,plate=None):
    """кисть, сжатая вокруг рукояти: ладонь, четыре пальца по три сустава и большой палец поверх"""
    s=1 if sd=='.L' else -1;b='Wrist'+sd;C=V(.655,1.415,.045);q=lambda x,y,z:(V(x,y,z)-C)*k*[1,1,1]+C;m=lambda p:p*[s,1,1];o=[];a=np.arange(8)*2*np.pi/8+.39
    pal=[(.560,1.433,.037,.025,.031),(.590,1.434,.040,.025,.033),(.626,1.432,.044,.028,.044),(.664,1.430,.046,.029,.051),(.692,1.428,.046,.020,.050)]
    o.append(loft(H,[np.array([m(q(x,y+np.sign(np.sin(t))*abs(np.sin(t))**.75*ry,z+np.sign(np.cos(t))*abs(np.cos(t))**.75*rz)) for t in a]) for x,y,z,ry,rz in pal],skin,b,crease=70))
    dk=lambda c,x:(int(((c>>16)&255)*x)<<16)|(int(((c>>8)&255)*x)<<8)|int((c&255)*x);r0=.0158 if glove else .0146
    for i in range(4):
        z=.0835-.0252*i;d=(.0,.004,.002,-.006)[i];P=[(.672,1.436,z),(.712+d,1.440,z),(.7365+d,1.420,z),(.7360+d,1.392,z),(.710+d,1.3730,z),(.678+d,1.3790,z)];r=np.array([1.0,1.10,1.04,1.0,.96,.72])*r0*(.90 if i==3 else 1.)
        o.append(rod(H,[m(q(*p)) for p in P],r*k,[skin,dk(skin,.97),skin,dk(skin,.95),dk(skin,.90)],b,6,crease=70))
    o.append(rod(H,[m(q(*p)) for p in((.600,1.424,.062),(.628,1.406,.090),(.658,1.388,.101),(.687,1.374,.090),(.703,1.369,.074))],np.array([1.50,1.42,1.25,1.15,.70])*.0145*k,skin,b,6,crease=70))
    lump=rod(H,[m(q(*p)) for p in((.700,1.406,.098),(.702,1.406,.080),(.702,1.406,.022),(.699,1.404,.002))],np.array([.012,.026,.026,.012])*k,dk(skin,.74),b,6);o.append(lump)      # мякоть ладони: в пустом кулаке нет дыры, а рукоять проходит сквозь неё
    if plate:      # латная рукавица: пластины на тыле ладони и на костяшках
        c1,c2=plate;o.append(loftbox_(H,m(q(.640,1.460,.044)),.034*k,.007,.043*k,c1,b,0,.8,(V(s,-.05*s,0),V(0,1,0),V(0,0,1))))
        for i in range(4): z=.0815-.0238*i;o.append(loftbox_(H,m(q(.706,1.449,z)),.017*k,.007,.0108*k,c2,b,0,.75,(V(s*.9,-.35,0)/np.hypot(.9,.35),V(s*.35,.9,0)/np.hypot(.9,.35),V(0,0,1))))
    return M.join(o)
def palm(H,sd,skin,k=1.,glove=False,curl=.55):
    """раскрытая кисть: ладонь, чуть согнутые пальцы веером и отставленный большой палец. Для руки, в которой ничего нет"""
    s=1 if sd=='.L' else -1;b='Wrist'+sd;C=V(.655,1.415,.045);q=lambda x,y,z:(V(x,y,z)-C)*k*[1,1,1]+C;m=lambda p:p*[s,1,1];o=[];a=np.arange(8)*2*np.pi/8+.39
    pal=[(.560,1.433,.037,.025,.031),(.590,1.434,.040,.024,.033),(.626,1.432,.044,.024,.042),(.664,1.430,.046,.022,.050),(.694,1.427,.046,.014,.048)]
    o.append(loft(H,[np.array([m(q(x,y+np.sign(np.sin(t))*abs(np.sin(t))**.75*ry,z+np.sign(np.cos(t))*abs(np.cos(t))**.75*rz)) for t in a]) for x,y,z,ry,rz in pal],skin,b,crease=70))
    dk=lambda c,x:(int(((c>>16)&255)*x)<<16)|(int(((c>>8)&255)*x)<<8)|int((c&255)*x);r0=.0160 if glove else .0142
    for i in range(4):
        z=.0835-.0252*i;f=(.10,.02,-.06,-.16)[i];n=(.92,1.0,.95,.78)[i];d=(0,.10,.22,.42)[i]*curl      # f веер, n длина, d сгиб
        P=[(.676,1.430,z)];w=-.10-.25*d;c=V(.696,1.431,z)
        for L in(.0,.038,.030,.024): c=c+V(np.cos(w)*np.cos(f),np.sin(w),np.sin(f))*L*n;P.append(tuple(c));w-=.24*curl+.5*d
        o.append(rod(H,[m(q(*p)) for p in P],np.array([.90,1.10,1.04,.98,.62])*r0*(.90 if i==3 else 1.)*k,[skin,skin,dk(skin,.97),skin],b,6,crease=70))
    o.append(rod(H,[m(q(*p)) for p in((.600,1.424,.062),(.626,1.412,.092),(.652,1.402,.116),(.680,1.396,.128),(.698,1.393,.130))],np.array([1.45,1.40,1.18,1.08,.62])*r0*k,skin,b,6,crease=70))
    return o
def shoe(H,sd,col,sole,toe=None,k=1.,lift=0.,point=0.,turn=5,trim=None):
    """ступня: подошва с каблуком, союзка и носок. toe — другой цвет носка, point — острый загнутый нос"""
    s=1 if sd=='.L' else -1;b='Foot'+sd;rot=R.from_euler('y',s*turn,degrees=True);c0=V(s*.118,0,0);L=k
    def put(m,wt=None):
        m.v=rot.apply(m.v*[s,1,1])+c0
        if s<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1] if m.cc is not None else None
        m.w=wleg(H,sd)(np.c_[m.v[:,0],np.maximum(m.v[:,1],0),m.v[:,2]]);up=smooth(.05,.02,m.v[:,2])*0;return m
    Z=np.array([-.050,-.030,.015,.060,.105,.150,.185,.207])*L;W=np.array([.028,.040,.040,.044,.052,.049,.036,.014 if not point else .008])*(.5+.5*L);T=np.array([.070,.094,.112,.104,.076,.058,.046,.030]);T[-3:]+=point*np.array([0,.004,.020]);Y0=np.array([0,0,0,0,0,0,point*.008,point*.026]);out=np.array([0,0,0,.002,.006,.004,-.002,-.006])
    hs=.016+lift;n=9;a=np.linspace(-.12*np.pi,1.12*np.pi,n);R_=[]
    for i in range(8):
        x=np.cos(a)*W[i];y=np.maximum(np.sin(a),-.0)*(T[i]-hs)+hs*.9+Y0[i];ring_=np.c_[x+out[i],y,np.full(n,Z[i])];R_.append(ring_)
    up=loft(H,R_,[col]*5+[toe or col]*2,b,crease=60);o=[put(up)]
    R_=[]
    for i in range(8): x=np.array([1,1,-1,-1])*(W[i]+.006);y=np.array([0,hs,hs,0])+Y0[i];R_.append(np.c_[x+out[i],y,np.full(4,Z[i]+(-.006 if i==0 else .006 if i==7 else 0))])
    o.append(put(loft(H,R_,sole,b,crease=24)))
    if trim is not None: # ранты и ремешок через подъём
        i=np.array([2.6,3.2]);r=lambda q:np.array([np.interp(q,range(8),A) for A in(W,T,Z)])
        rr=[]
        for q,e in((2.45,0.),(2.55,.006),(3.15,.006),(3.25,0.)): w,t_,z=r(q);rr.append(np.c_[np.cos(a)*(w+e),np.maximum(np.sin(a),0)*(t_-hs+e)+hs*.9,np.full(n,z)])
        o.append(put(loft(H,rr,trim,b,cap=False,crease=24)))
    return M.join(o)
