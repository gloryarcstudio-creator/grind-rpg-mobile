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
    import critters
    from pets import feather
    b=sculpt(r,[ell((0,.42,.0),(.165,.175,.245),0x242E38,'Body',k=.06),ell((0,.40,.13),(.128,.148,.128),0x145A52,'Body',k=.05),cone((0,.50,.15),(0,.72,.205),.098,.064,0x1C2A36,'Neck1',k=.06),ell((0,.36,-.16),(.10,.10,.12),0x2A3640,'Body',k=.04)],.020,900)
    K_,head=critters.grouse(r);m=M.join([b]+K_+critters.grouseplumes(r,b)+critters.grousewings(r,feather)+[gaze(r,head,(.052,.803,.272),.0285,0xF0982E,out=60,up=2,lid=0x24333F,frown=8,open_=48,pupil=(22,22),fine=True)])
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
