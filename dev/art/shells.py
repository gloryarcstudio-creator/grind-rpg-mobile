"""Звери, которые дают броню: ёж, черепахи и совы. Аргументы командной строки: какие модели собрать."""
from own import *
from monsters import rock,crystal
from pets import feather
from maw import hinge,gape,gaze
from fur import pelt,WARM,COOL,EVEN,unit
import os,sys
B='Body'
# ---------- ёж ----------
def hedgehog():
    r0=mkrig(dict(Body=(None,(0,.26,0)),Head=('Body',(0,.27,.24)),LegFL=('Body',(.12,.15,.15)),LegFR=('Body',(-.12,.15,.15)),LegBL=('Body',(.12,.15,-.16)),LegBR=('Body',(-.12,.15,-.16))));r=hinge(r0,True,Maw=('Head',(0,.246,.36)))
    import critters
    b=sculpt(r,[ell((0,.28,-.03),(.222,.202,.276),0x2E211C,B,k=.05),ell((0,.195,.02),(.190,.125,.262),0xD9B88C,B,k=.05,bias=.014)],.020,520,noise=0,nf=30,crease=60)
    o,head=critters.hedgehog(r);o+=critters.spikes_of(r)+[b,critters.ruff(r,head),gaze(r,head,(.066,.330,.352),.0335,0x94582A,out=44,up=6,lid=0x4A3024,frown=-8,open_=50,pupil=(26,28),fine=True)]
    # тёплый мех по краю шубы и на пузе
    import fur;o.append(pelt(r,b,.074,.36,.16,.52,WARM,calm=0.,piece=fur.fleece,hem=lambda b_,p,u,front:p[1]>.135 and u[1]>-.75,ok=lambda q,b_,u:q[1]<.262 and q[2]<.22,k=(.80,1.,1.12),under=.84,flow=lambda b_,q,u:V(q[0]*.6,-.75,-.8),paint=lambda q,b_,u,c_:hexc(0xE6C89A)*(.80+.9*np.clip(q[1]-.10,0,.16))))
    if os.environ.get('LOG'): print('части',[len(M.join([x]).f) for x in o])
    m=M.join(o)
    def gait(u,k=1.): a=s_(u)*34*k;return (0,.014*abs(c_(u))*k,0),dict(LegFL=EU(a),LegBR=EU(a),LegFR=EU(-a),LegBL=EU(-a),Body=EU(0,3*s_(u),4*s_(u)*k),Head=EU(5*s_(2*u)))
    def idle(u): sn=sm(u,.35,.42)*(1-sm(u,.62,.7));return (0,.004*s_(2*u),0),dict(Head=EU(16*sn+3*s_(6*u)*sn,20*s_(u)*(1-sn)),Body=EU(4*sn))
    def att(u):    # сворачивается и катится колючим мячом
        w=sm(u,0,.28);q=sm(u,.24,.62);b=1-sm(u,.66,1);k=w*b;return (0,.16*np.sin(np.pi*np.clip((u-.22)/.42,0,1)),.40*np.sin(np.pi*np.clip((u-.22)/.6,0,1))-.08*w*(1-q)),dict(Body=EU(360*q),Head=EU(46*k),LegFL=EU(-50*k),LegFR=EU(-50*k),LegBL=EU(50*k),LegBR=EU(50*k))
    def hit(u): k=np.exp(-u*3.5)*np.sin(min(1,u*7)*np.pi/2);return (0,-.03*k,-.07*k),dict(Body=EU(-10*k,0,8*k),Head=EU(30*k))
    def death(u):
        k=sm(u,0,.5);j=np.sin(np.pi*min(1,u*2));t=(1-u)*k;return (0,.02*k+.26*j,0),dict(Body=EU(-8*j,16*k,172*k),Head=EU(-14*k),LegFL=EU(14*s_(5*u)*t,0,16*k),LegFR=EU(-14*s_(5*u)*t,0,-16*k),LegBL=EU(-14*s_(5*u)*t,0,16*k),LegBR=EU(14*s_(5*u)*t,0,-16*k))
    C=dict(Idle=author(r0,3.,idle,True),Walk=author(r0,.42,lambda u:gait(u,.8),True,0,.45),Run=author(r0,.30,lambda u:gait(u,1.1),True,0,.9),Attack=author(r0,.9,att,hit=.5),Hit=author(r0,.4,hit),Death=author(r0,.9,death));return save('hedgehog',r,m,C,.72)
# ---------- черепахи ----------
def grown(r,m,k):
    """голова на шее в k раз больше: с игровой камеры маленькую морду под панцирем не разглядеть. Сустав шеи остаётся на месте"""
    J=[r.i(b) for b in('Neck1','Head','Maw')];c=r.pos[J[0]].copy();g=np.clip(m.w[:,J].sum(1),0,1)[:,None];m.v=m.v+(m.v-c)*(k-1)*g
    for j in J[1:]: r.pos[j]=c+(r.pos[j]-c)*k
def tort(n,body,k,height,springs={}):
    """скелет и движения черепахи, тело(скелет) -> части строит shelled.py. Top — то, что стоит на панцире: на эту кость не ложится попона"""
    r0=mkrig(dict(Body=(None,(0,.34,0)),Neck1=('Body',(0,.33,.42)),Head=('Neck1',(0,.42,.62)),TailA=('Body',(0,.26,-.52)),LegFL=('Body',(.34,.28,.30)),LegFR=('Body',(-.34,.28,.30)),LegBL=('Body',(.34,.27,-.32)),LegBR=('Body',(-.34,.27,-.32))));r=hinge(r0,True,Maw=('Head',(0,.425,.72)),Top=('Body',(0,.66,-.02)));o=body(r)
    m=M.join(o);grown(r,m,1.34)
    def gait(u,q=1.): a=s_(u)*24*q;l=lambda p:max(0,c_(p))*13*q;return (0,.016*abs(s_(2*u)),0),dict(LegFL=EU(-a,0,l(u)),LegBR=EU(-a,0,-l(u)),LegFR=EU(a,0,-l(u+.5)),LegBL=EU(a,0,l(u+.5)),Body=EU(1.5*s_(2*u),0,3.5*s_(u)*q),Neck1=EU(5*s_(2*u),6*s_(u)),Head=EU(-4*s_(2*u)),TailA=EU(0,14*s_(u)))
    def idle(u): return (0,.008*s_(u),0),dict(Neck1=EU(-6*s_(u)-4,18*s_(u)),Head=EU(4*s_(2*u),10*s_(u)),TailA=EU(0,10*s_(2*u)))
    def att(u):   # втягивает голову и бьёт панцирем
        w=sm(u,0,.32)*(1-sm(u,.38,.5));h=sm(u,.37,.47)*(1-sm(u,.6,.95));return (0,-.05*w+.05*h,-.18*w+.36*h),dict(Body=EU(-13*w+15*h),Neck1=EU(28*w-10*h),Head=EU(16*w-26*h),LegFL=EU(22*w-34*h),LegFR=EU(22*w-34*h),LegBL=EU(18*w+26*h),LegBR=EU(18*w+26*h))
    def hit(u): q=np.exp(-u*3.5)*np.sin(min(1,u*7)*np.pi/2);return (0,-.06*q,-.05*q),dict(Body=EU(5*q,0,5*q),Neck1=EU(34*q),Head=EU(20*q),**{f'Leg{a}':EU(0,0,14*q*(1 if a[1]=='L' else -1)) for a in('FL','FR','BL','BR')})
    def death(u):
        q=sm(u,0,.5);j=np.sin(np.pi*min(1,u*2));t=(1-u)*q;return (0,.10*q+.46*j,0),dict(Body=EU(-10*j,24*q,170*q),Neck1=EU(-26*q+8*s_(4*u)*t),Head=EU(-22*q),TailA=EU(20*q),LegFL=EU(20*s_(4*u)*t,0,18*q),LegFR=EU(-20*s_(4*u)*t,0,-18*q),LegBL=EU(-20*s_(4*u)*t,0,18*q),LegBR=EU(20*s_(4*u)*t,0,-18*q))
    C=dict(Idle=author(r0,3.2,idle,True),Walk=author(r0,.95,lambda u:gait(u,.85),True,0,.62),Run=author(r0,.62,lambda u:gait(u,1.15),True,0,1.0),Attack=author(r0,1.,att,hit=.46),Hit=author(r0,.45,hit),Death=author(r0,1.1,death))
    r.pos=r.pos*k;m.v=m.v*k
    for c in C.values(): c['p']=c['p']*k;c['stride']*=k
    r0.pos=r0.pos*k;return save(n,r,m,C,height,springs=springs)
# ---------- совы ----------
def bird(n,pal,tuft,k,height,dress=None,quill=None,glow=0,rag=None,cov=None):
    """сова. quill — цвета маховых перьев от корня к концу, glow — чем светятся их части, rag(i) — длина i-го пера, dress(r) — то, чем одна сова отличается от другой: см. owls.py. cov — три ряда перьев поверх плеча крыла от заднего к переднему: (у корня, на конце)"""
    c,d,l,l2,am=pal;fl=quill or [c,d,l];rg=rag or (lambda i:1)     # спина, полосы, грудь, крапины, глаза
    r0=mkrig(dict(Body=(None,(0,.42,0)),Head=('Body',(0,.60,.07)),WingL=('Body',(.17,.50,.0)),WingR=('Body',(-.17,.50,.0)),TipL=('WingL',(.62,.53,-.02)),TipR=('WingR',(-.62,.53,-.02)),TailF=('Body',(0,.31,-.22)),LegL=('Body',(.08,.24,.02)),LegR=('Body',(-.08,.24,.02))));r=hinge(r0,True,Maw=('Head',(0,.668,.245)))
    import nightbirds
    o,head,kd=nightbirds.build(n,r,rag);o.append(gaze(r,head,(.079,.704,.256),.054,am,out=17,up=2,bag=kd['tn'],sink=.22,glow=.5,lid=kd['dp'],frown=18,open_=46,pupil=(23,25),fine=True,shine=[(10,(-16,17)),(5,(15,-17))],white=sum(int((am>>q&255)*.14+4)<<q for q in(0,8,16))))
    if dress: o+=dress(r)
    m=M.join(o)
    def fly(u,q=1.,lean=0): a=c_(u);f=34*a*q;t=26*c_(u-.17)*q;return (0,-.07*c_(u-.02)*q,0),dict(Body=EU(18+lean+2*s_(u)),Head=EU(-18-lean*.85-2*s_(u)),WingL=EU(0,0,f+7),WingR=EU(0,0,-f-7),TipL=EU(0,0,t),TipR=EU(0,0,-t),TailF=EU(8*s_(u)-lean*.3),LegL=EU(30+lean),LegR=EU(30+lean))
    def idle(u): p,q=fly((u*4)%1,.75);y=34*(sm(u,.1,.2)-sm(u,.4,.5))-34*(sm(u,.55,.65)-sm(u,.85,.95));q['Head']=EU(-18+3*s_(u),y,.3*y);return p,q
    def att(u):   # взмывает и падает когтями вперёд
        w=sm(u,0,.30)*(1-sm(u,.36,.48));h=sm(u,.34,.46)*(1-sm(u,.62,1));z=1-w-h;return (0,.16*w-.45*h,-.18*w+.42*h),dict(Body=EU(18*z-24*w-34*h),Head=EU(-18*z+16*w+26*h),WingL=EU(0,-20*h,56*w+40*h+7*z),WingR=EU(0,20*h,-56*w-40*h-7*z),TipL=EU(0,0,22*w-14*h),TipR=EU(0,0,-22*w+14*h),LegL=EU(30*z-66*h),LegR=EU(30*z-66*h),TailF=EU(-26*h))
    def hit(u): q=np.exp(-u*3)*np.sin(min(1,u*6)*np.pi/2);return (0,-.08*q,-.14*q),dict(Body=EU(18-34*q,0,14*q),Head=EU(-18+6*q),WingL=EU(0,0,7+44*q*c_(3*u)),WingR=EU(0,0,-7-44*q*c_(3*u)),LegL=EU(30),LegR=EU(30))
    def death(u): q=sm(u,0,.5);return (0,-.22*q,-.1*q),dict(Body=EU(18-92*q,20*q,14*q),Head=EU(-18+34*q),WingL=EU(0,16*q,7-26*q),WingR=EU(0,-10*q,-7+20*q),TipL=EU(0,0,-10*q),TipR=EU(0,0,14*q),LegL=EU(30-50*q),LegR=EU(30-60*q))
    C=dict(Idle=author(r0,3.2,idle,True),Walk=author(r0,.62,lambda u:fly(u,.9,12),True,0,1.2),Run=author(r0,.48,lambda u:fly(u,1.1,26),True,0,2.4),Attack=author(r0,.85,att,hit=.46),Hit=author(r0,.4,hit),Death=author(r0,.8,death))
    r.pos=r.pos*k;m.v=m.v*k
    for c_2 in C.values(): c_2['p']=c_2['p']*k;c_2['stride']*=k
    r0.pos=r0.pos*k;return save(n,r,m,C,height)
if __name__=='__main__':
    for f in(sys.argv[1:] or ['hedgehog']): print(f,globals()[f]())
