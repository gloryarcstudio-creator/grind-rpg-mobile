from quads import *
from fur import pelt,hue,unit
from maw import hinge,gaze
EU=lambda x=0,y=0,z=0:R.from_euler('yxz',[y,x,z],degrees=True)
def mkrig(d):
    """имя -> (родитель, место)"""
    return Rig(list(d),{n:p for n,(p,_) in d.items()},{n:V(*q) for n,(_,q) in d.items()},{n:R.identity() for n in d})
def author(r,T,fn,loop=False,hit=0,stride_=0,fps=24):
    """fn(u) -> (сдвиг корня, {кость: поворот})"""
    n=int(round(T*fps))+1;Q=[];P=[]
    for i in range(n):
        p,rot=fn(i/(n-1));P.append(p);Q.append([rot.get(b,R.identity()).as_quat() for b in r.names])
    return dict(T=T,q=np.array(Q),p=np.array(P,float),loop=loop,hit=hit,stride=stride_)
s_=lambda x:np.sin(2*np.pi*x);c_=lambda x:np.cos(2*np.pi*x);sm=lambda u,a,b:(lambda t:t*t*(3-2*t))(np.clip((u-a)/(b-a),0,1))
def grouse():
    r0=mkrig(dict(Body=(None,(0,.40,0)),Neck1=('Body',(0,.50,.15)),Head=('Neck1',(0,.78,.22)),TailF=('Body',(0,.46,-.20)),WingL=('Body',(.14,.50,.06)),WingR=('Body',(-.14,.50,.06)),LegL=('Body',(.08,.34,.0)),LegR=('Body',(-.08,.34,.0))));r=hinge(r0,True)
    d=0x2A3A46;d2=0x1C2830;br=0x6B4A35;gr=0x2F6B62
    b=sculpt(r,[ell((0,.42,.0),(.17,.18,.25),d,'Body',k=.06),ell((0,.40,.13),(.13,.15,.13),gr,'Body',k=.05),cone((0,.50,.15),(0,.74,.21),.10,.062,d2,'Neck1',k=.06),ell((0,.79,.235),(.068,.068,.082),d2,'Head',k=.03),cone((0,.79,.29),(0,.76,.385),.034,.006,0xE8DCC0,'Head',k=.006),cone((0,.735,.26),(0,.65,.27),.03,.006,d2,'Head',k=.02),ell((.046,.838,.252),(.020,.017,.036),0xD8402F,'Head',k=.004,bias=.006),ell((-.046,.838,.252),(.020,.017,.036),0xD8402F,'Head',k=.004,bias=.006),ell((0,.36,-.16),(.10,.10,.12),0x3A4C58,'Body',k=.04)],.018,1100)
    b=M.join([b,pelt(r,b,.085,.36,.10,.50,COOL,calm=0.,piece=clump_,short={'Head':.55,'Neck':.75},ok=lambda q,b_,u:not(b_=='Head' and (q[2]>.27 or q[1]>.80)),k=(.58,1.,1.45),under=.80,flow=lambda b_,q,u:V(0,-1,-.25) if b_!='Body' else V(0,-.35,-1))])
    # хвост веером: у каждого пера тёмное поле, белая перевязь и светлый кончик, соседние перья разной длины
    fe=[]
    for i in range(13):
        a=(i-6)*13.;q=EU(-38,0,0)*EU(0,0,-a);L=.45-.0016*(i-6)**2-(.02 if i%2 else 0);ts=(0,.48,.62,.90,1.);ww=(.016,.046,.052,.050,.024)
        v=[];[v.extend([(-w_,L*t,0),(0,L*t,.010),(w_,L*t,0)]) for t,w_ in zip(ts,ww)];v=np.array(v);v[:,2]-=.0035*abs(i-6)+(.006 if i%2 else 0);n_=len(v);v=np.vstack([v,v-[0,0,.012]]);v=q.apply(v)+V(0,.45,-.19);F=[];C=[]
        for k,c in enumerate((d2,0xE9E2D2,d,0xC9C2B4)):
            for e in(0,1):
                o=3*k+e
                for f in((o,o+1,o+4),(o,o+4,o+3)): F+=[list(f),[x+n_ for x in f[::-1]]];C+=[hexc(c)*(1. if e else .84)]*2
        fe.append(M(v,F,np.array(C),wrow(r,len(v),'TailF'),None,20))
    # крыло: два ряда кроющих перьев с бледной каймой, под ними длинные маховые
    wg=[]
    def plume(p,q,g,L,W,c,rim,bn):
        g=unit(g-q*(g@q));x=np.cross(q,g);v=[p-x*W*.5,p+q*.012,p+x*W*.5];v+=[p+g*L*.55-x*W+q*.006,p+g*L*.55+q*.020,p+g*L*.55+x*W+q*.006,p+g*L*.82-x*W*.86+q*.008,p+g*L*.82+q*.016,p+g*L*.82+x*W*.86+q*.008,p+g*L+q*.004];F=[[0,1,4],[0,4,3],[1,2,5],[1,5,4],[3,4,7],[3,7,6],[4,5,8],[4,8,7],[6,7,9],[7,8,9]];C=[hexc(c)*k for k in(.72,.72,.80,.80,.94,.94,1.05,1.05)]+[hexc(rim)]*2
        if np.cross(v[1]-v[0],v[4]-v[0])@q<0: F=[f[::-1] for f in F]
        F=F+[f[::-1] for f in F];return M(np.array(v),F,np.array(C+[c_*.6 for c_ in C]),wrow(r,10,bn),None,24)
    for s,bn in((1,'WingL'),(-1,'WingR')):
        def at(z,t,out=.0): k=np.sqrt(max(.05,1-((z+.03)/.29)**2));a=np.radians(t);n=unit(V(s*np.cos(a)/.19,np.sin(a)/.17,0));return V(s*(.185+out)*k*np.cos(a),.435+(.168+out)*k*np.sin(a),z),n
        wg.append(sculpt(r,[ell((s*.150,.445,-.03),(.045,.115,.19),0x5A3C2A,bn,EU(12),k=.02),ell((s*.176,.515,.105),(.020,.040,.040),0xEFE8DA,bn,k=.008)],.02,160))
        for k in range(5): p,n=at(-.16,48-22*k,.026);wg.append(plume(p,n,V(0,-.10-.05*k,-1),.27-.018*k,.036,0x3E2A20,0x8C6A4C,bn))
        for z,m_,c,L in((-.06,4,0x6E4730,.17),(.05,4,0x85583A,.15)):
            for k in range(m_): p,n=at(z,56-27*k+(9 if z>0 else 0),.034 if z<0 else .040);wg.append(plume(p,n,V(0,-.18-.06*k,-1),L,.040,c,0xD9B98C,bn))
    lg=[]
    for s,bn in((1,'LegL'),(-1,'LegR')):
        lg.append(rod(r,[V(s*.08,.36,0),V(s*.085,.22,-.01),V(s*.085,.035,.0)],[.055,.03,.015],[d2,0x8A7A5E],bn,6))
        for q in(-.05,0,.05): lg.append(rod(r,[V(s*.085,.03,-.01),V(s*.085+q,.012,.10)],[.014,.005],0x8A7A5E,bn,4))
        lg.append(rod(r,[V(s*.085,.03,0),V(s*.085,.012,-.06)],[.012,.004],0x8A7A5E,bn,4))
    m=M.join([b,fe,wg,lg,gaze(r,b,(.056,.80,.268),.019,0xC4622E,out=62,up=2,lid=0x4A5C68,frown=6,open_=38,pupil=(26,26))]);I0=R.identity()
    def walk(u,k=1.,flap=0):
        a=s_(u)*32*k;return (0,.018*abs(c_(u))*k,0),dict(LegL=EU(a),LegR=EU(-a),Neck1=EU(8*s_(2*u)+4),Head=EU(-8*s_(2*u)-4),Body=EU(4*k,0,3*s_(u)),TailF=EU(6*s_(2*u)),WingL=EU(0,0,flap*(30+30*s_(3*u))),WingR=EU(0,0,-flap*(30+30*s_(3*u))))
    def idle(u):
        pk=sm(u,.45,.52)*(1-sm(u,.62,.72));tap=abs(np.sin(u*2*np.pi*9))*pk;return (0,.004*s_(2*u),0),dict(Body=EU(34*pk),LegL=EU(-34*pk),LegR=EU(-34*pk),Neck1=EU(56*pk+12*tap),Head=EU(10*pk+3*s_(u),14*s_(u)*(1-pk)),TailF=EU(-6*s_(u)))
    def hit(u): k=np.exp(-u*3)*np.sin(min(1,u*6)*np.pi/2);return (0,.10*np.sin(np.pi*min(1,u*1.6)),-.06*k),dict(Body=EU(-24*k,0,10*k),Neck1=EU(-20*k),WingL=EU(0,0,80*k+20*k*s_(4*u)),WingR=EU(0,0,-80*k-20*k*s_(4*u)),TailF=EU(-20*k))
    def death(u): k=sm(u,0,.55);j=np.sin(np.pi*min(1,u*1.8));return (0,-.27*k+.25*j,-.2*k),dict(Body=EU(-30*j,40*k,-96*k),Neck1=EU(30*k,0,-20*k),LegL=EU(-50*k+10*s_(5*u)*(1-u)),LegR=EU(-30*k-10*s_(5*u)*(1-u)),WingL=EU(0,0,60*j),WingR=EU(0,0,-70*j-25*k))
    C=dict(Idle=author(r0,3.2,idle,True),Walk=author(r0,.5,lambda u:walk(u,.8),True,0,.75),Run=author(r0,.34,lambda u:walk(u,1.25,1),True,0,1.9),Hit=author(r0,.45,hit),Death=author(r0,.8,death));return save('grouse',r,m,C,1.0)
def beetle(n,body,height=1.15):
    """скелет и движения жука, тело(скелет) -> части строит shelled.py"""
    L=[('.L',1),('.R',-1)];d=dict(Body=(None,(0,.42,0)),Head=('Body',(0,.40,.46)),Maw=('Head',(0,.37,.60)),ShellL=('Body',(.03,.62,.22)),ShellR=('Body',(-.03,.62,.22)));Z=[.30,.02,-.28]
    for sd,s in L:
        for i,z in enumerate(Z): d[f'Up{i}{sd}']=('Body',(s*.26,.36,z));d[f'Lo{i}{sd}']=(f'Up{i}{sd}',(s*.55,.50,z+(.10,0,-.12)[i]))
    r=mkrig(d);o=body(r)
    m=M.join(o);Zr=lambda s,a:EU(0,0,s*a)
    def gait(u,k=1.):
        rot=dict(Body=EU(1.5*s_(2*u),0,2*s_(u)*k),Head=EU(3*s_(2*u)),ShellL=EU(0,0,1.5*s_(2*u)),ShellR=EU(0,0,-1.5*s_(2*u)))
        for sd,s in L:
            for i in range(3): ph=u+(.5 if (i+(s>0))%2 else 0);lift=max(0,c_(ph));rot[f'Up{i}{sd}']=EU(0,-s*24*s_(ph)*k,s*26*lift*k);rot[f'Lo{i}{sd}']=Zr(s,-18*lift*k)
        return (0,.015*abs(s_(u*2)),0),rot
    def idle(u): return (0,.012*s_(u),0),dict(Head=EU(3*s_(u),6*s_(u)),ShellL=EU(0,0,3+3*s_(2*u)),ShellR=EU(0,0,-3-3*s_(2*u)),**{f'Lo{i}{sd}':Zr(s,-2*s_(u)) for sd,s in L for i in range(3)})
    def att(u):
        w=sm(u,0,.32)*(1-sm(u,.38,.5));h=sm(u,.36,.46)*(1-sm(u,.6,.95));rot=dict(Body=EU(-16*w+10*h),Head=EU(26*w-44*h),ShellL=EU(0,-8*h,26*h),ShellR=EU(0,8*h,-26*h))
        for sd,s in L: rot['Up0'+sd]=EU(0,-s*(20*w-24*h),s*24*w)
        return (0,.05*w,-.16*w+.34*h),rot
    def hit(u): k=np.exp(-u*3.5)*np.sin(min(1,u*7)*np.pi/2);return (0,-.07*k,-.10*k),dict(Body=EU(-8*k,8*k),Head=EU(18*k),**{f'Up{i}{sd}':Zr(s,14*k) for sd,s in L for i in range(3)})
    def death(u):
        k=sm(u,.0,.5);j=np.sin(np.pi*min(1,u*2));rot=dict(Body=EU(-14*j,20*k,172*k),Head=EU(-20*k),ShellL=EU(0,0,16*k),ShellR=EU(0,0,-16*k))
        for sd,s in L:
            for i in range(3): tw=10*s_(u*4+i*.3)*(1-u)*k;rot[f'Up{i}{sd}']=Zr(s,34*k+tw);rot[f'Lo{i}{sd}']=Zr(s,-70*k-tw)
        return (0,.10*k+.5*j,0),rot
    C=dict(Idle=author(r,2.,idle,True),Walk=author(r,.62,lambda u:gait(u,.8),True,0,.75),Run=author(r,.42,lambda u:gait(u,1.1),True,0,1.8),Attack=author(r,.95,att,hit=.45),Hit=author(r,.4,hit),Death=author(r,1.,death));return save(n,r,m,C,height)
if __name__=='__main__':
    L=sys.argv[1:] or ['grouse']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(globals()[n]) for n in L]: print(q.result())
