"""Звери, которые дают броню: ёж, черепахи и совы. Аргументы командной строки: какие модели собрать."""
from own import *
from monsters import rock,crystal
from pets import feather
from maw import hinge,gape,gaze
from fur import pelt,WARM,COOL,EVEN,unit
import sys
B='Body'
# ---------- ёж ----------
def hedgehog():
    r0=mkrig(dict(Body=(None,(0,.26,0)),Head=('Body',(0,.27,.24)),LegFL=('Body',(.12,.15,.15)),LegFR=('Body',(-.12,.15,.15)),LegBL=('Body',(.12,.15,-.16)),LegBR=('Body',(-.12,.15,-.16))));r=hinge(r0,True,Maw=('Head',(0,.246,.36)))
    skin=0xC79A6C;face=0xE9CDA2;mask=0x6B4A36;dark=0x4A3528;q0=0x3B2C25;q1=0xD8C29A
    b=sculpt(r,[ell((0,.28,-.03),(.235,.215,.29),q0,B,k=.05),ell((0,.20,.02),(.195,.13,.27),skin,B,k=.05,bias=.014),ell((0,.285,.24),(.140,.130,.13),face,'Head',k=.05),cone((0,.268,.30),(0,.262,.50),.076,.024,mask,'Head',k=.035)]
        +[x for s in(-1,1) for x in(ell((s*.058,.325,.315),(.048,.046,.060),mask,'Head',k=.012,bias=.007),ell((s*.095,.235,.275),(.062,.058,.075),0xF6E6C8,'Head',k=.02,bias=.006),ell((s*.112,.395,.185),(.044,.048,.024),mask,'Head',k=.012),ell((s*.114,.395,.200),(.026,.030,.016),0xC98C74,'Head',k=.004,bias=.004))],.016,1500,noise=.0015,nf=30,crease=42)
    o=[gape(r,b,(.246,.36),-.06,line=.003,lip=0x3A2620,low=((.9,.010,.006),),teeth=((.7,.010,.006),)),gaze(r,b,(.066,.328,.350),.031,0x3E2216,out=44,up=6,lid=mask,frown=-6,open_=44,pupil=(30,32))]
    # щёки пушистые
    o.append(pelt(r,b,.055,.32,.10,.40,EVEN,calm=0.,piece=clump_,ok=lambda q,b_,u:b_=='Head' and abs(q[0])>.085 and q[2]<.33 and q[1]<.36,k=(.66,1.,1.12),under=.84,flow=lambda b_,q,u:V(q[0]*3.,-.6,-1.)))
    # иголки по спирали на всей спине, отогнуты назад, у каждой тёмная серединка и светлый конец; морда и живот остаются голыми
    rng=np.random.default_rng(7);N=230
    def quill(p,d,L,bn): o.append(rod(r,[p-d*.015,p+d*L*.42,p+d*L*.66,p+d*L],[.021,.018,.012,.002],[q0,0x5A4536,q1],bn,3,crease=20))
    for i in range(N):
        y=1-2*(i+.5)/N;a=i*2.39996;w=np.sqrt(1-y*y);q=V(w*np.cos(a),y,w*np.sin(a))
        if y<-.18-.25*(q[2]<-.6) or q[2]>.62-.30*(1-max(y,0)): continue
        p=V(q[0]*.232,.28+q[1]*.212,-.03+q[2]*.285);d=q*V(1,1,.8)+V(0,.10,-.75);d/=np.linalg.norm(d);d+=rng.normal(0,.08,3);quill(p,d,.125+.03*max(y,0)+rng.uniform(-.015,.02),B)
    for t,n in((34,5),(14,6),(-8,7)):      # чёлка из коротких иголок заходит на лоб до самых бровей
        for i in range(n): a=np.radians((i-(n-1)/2)*26);e=np.radians(t);u=V(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e));p=V(0,.285,.235)+u*V(.136,.126,.126);d=unit(u+V(0,.10,-.95));quill(p,d,.105-.0006*t,'Head')
    o.append(sculpt(r,[ell((0,.274,.505),(.032,.027,.026),0x1C1618,'Head',k=.001)],.009,80,crease=70))
    for n,s,z in(('LegFL',1,.15),('LegFR',-1,.15),('LegBL',1,-.16),('LegBR',-1,-.16)): o.append(sculpt(r,[cone((s*.12,.16,z),(s*.135,.045,z+.02),.05,.034,skin,n,k=.02),ell((s*.137,.03,z+.045),(.042,.028,.06),dark,n,k=.012)],.013,120,crease=45))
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
def tort(n,body,k,height,springs={}):
    """скелет и движения черепахи, тело(скелет) -> части строит shelled.py. Top — то, что стоит на панцире: на эту кость не ложится попона"""
    r0=mkrig(dict(Body=(None,(0,.34,0)),Neck1=('Body',(0,.33,.42)),Head=('Neck1',(0,.42,.62)),TailA=('Body',(0,.26,-.52)),LegFL=('Body',(.34,.28,.30)),LegFR=('Body',(-.34,.28,.30)),LegBL=('Body',(.34,.27,-.32)),LegBR=('Body',(-.34,.27,-.32))));r=hinge(r0,True,Maw=('Head',(0,.425,.72)),Top=('Body',(0,.66,-.02)));o=body(r)
    m=M.join(o)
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
    ps=[ell((0,.42,-.01),(.20,.25,.20),c,B,k=.06),ell((0,.40,.06),(.165,.21,.16),l,B,k=.03,bias=.004),ell((0,.70,.08),(.195,.17,.175),c,'Head',k=.05)]+[ell((s*.082,.70,.20),(.10,.108,.058),l,'Head',k=.02,bias=.004) for s in(-1,1)]+[ell((0,.79,.17),(.03,.07,.07),d if tuft else l2,'Head',k=.03,bias=.006)]
    if tuft: ps+=[cone((s*.12,.82,.08),(s*.21,.99,.02),.055,.006,d,'Head',k=.03,flat=(1,1,.6)) for s in(-1,1)]
    o=[sculpt(r,ps,.019,1200,noise=.0015,nf=28,crease=40)]
    o.append(pelt(r,o[0],.115,.34,.10,.50,COOL if not tuft else WARM,calm=0.,piece=clump_,short={'Head':.72},ok=lambda q,b_,u:u[1]>-.75 and not(b_=='Head' and (q[2]>.145 or tuft and q[1]>.845 and abs(q[0])>.10)) and not(b_=='Body' and q[2]>.10),k=(.62,.98,1.12),under=.82,mix=.10,flow=lambda b_,q,u:V(q[0]*(4 if b_=='Head' else .5),-.9 if b_!='Head' else -.5,-.55 if b_!='Head' else -1.),paint=lambda q,b_,u,c_:hexc(d)*.55+c_*.45 if b_=='Body' and u[2]<.25 and (int(q[1]*26)%2==0) and int(abs(q[0])*22+q[1]*13)%2 else c_))
    for q in range(4):            # крапины на груди чешуёй
        for j in range(4-(q%2)): x=(j-(3-(q%2))/2)*.082;y=.53-.075*q;z=.06+.165*np.sqrt(max(.05,1-(x/.175)**2-((y-.40)/.24)**2));o.append(feather(r,(x,y+.028,z+.006),(0,-1,.05),(0,.05,1),.055,.022,[l2,l2],B,seg=2,prof=[.5,1,.1]))
    for s in(-1,1):
        q=EU(0,s*17);e=V(s*.084,.705,.255)
        o.append(rod(r,[e+q.apply(V(-s*.05,.052,.012)),e+q.apply(V(0,.062,.02)),e+q.apply(V(s*.055,.082,.0))],[.012,.017,.003],d,'Head',5,crease=20))     # сердитая бровь
        w,t=('WingL','TipL') if s>0 else ('WingR','TipR');o.append(sculpt(r,[ell((s*.38,.515,.015),(.25,.033,.085),c,w,k=.02),ell((s*.74,.535,.0),(.19,.024,.062),c,t,k=.03)],.02,420,crease=40))
        for i in range(8): u=i/7;o.append(feather(r,(s*(.20+.42*u),.505,.0),(s*(.08+.22*u),0,-1),(0,1,0),(.30+.05*u)*rg(i*3+s),.052,fl,w,glow,seg=3,prof=[.8,1,1,.95,.5]))
        for i in range(8): u=i/7;o.append(feather(r,(s*(.62+.27*u),.53,-.01),(s*(.3+1.5*u),0,-1+.62*u),(0,1,0),(.36+.05*u-.1*u*u)*rg(i*3+s+40),.048,fl,t,glow,seg=3,prof=[.8,1,1,.9,.4]))
        # плечо крыла сверху закрыто тремя рядами перьев внахлёст, как черепицей: с игровой камеры это самое заметное место
        for j,(z,L_,W_,N_) in enumerate(((.020,.165,.046,9),(.052,.105,.040,10),(.082,.072,.034,11))):
            a_,b_=(cov or [(c,d),(c,l2),(c,d)])[j]
            for i in range(N_):
                u=(i+.5*(j%2))/(N_-.5);x=.17+.70*u-.05*(j==2);far=x>.60;h=(.024 if far else .033)*np.sqrt(max(.04,1-((z-(0 if far else .015))/(.075 if far else .100))**2))
                o.append(feather(r,(s*x,(.535 if far else .515)+h+.004+.003*j,z*(1-.35*u*u)),(s*(.15+.5*u*u),.02 if j==0 else -.10,-1),(0,1,0),L_*(1-.25*u),W_,[a_,a_,b_],t if far else w,seg=2,prof=[.7,1,.25],one=True))
        for q_ in(-.045,0,.045): o.append(rod(r,[V(s*.085+q_*.5,.22,.04),V(s*.085+q_,.13,.10),V(s*.085+q_,.085,.075)],[.034,.020,.003],[l,0x2A2420],'LegL' if s>0 else 'LegR',5,crease=20))
    o.append(gaze(r,o[0],(.084,.705,.25),.058,am,out=17,up=2,bag=l,sink=.30,glow=.5,lid=tuple_mix(c,.8),frown=18,open_=40,pupil=(27,29)));o.append(rod(r,[V(0,.668,.235),V(0,.652,.278),V(0,.630,.294)],[.027,.020,.003],0x2A2422 if not tuft else 0x9A6420,'Maw',6,crease=30))
    o.append(rod(r,[V(0,.70,.255),V(0,.67,.315),V(0,.615,.310)],[.034,.027,.003],0x3A332E if not tuft else 0xE0A03A,'Head',6,crease=30))
    for i in range(7): a=(i-3)*.26;o.append(feather(r,(0,.33,-.17),(np.sin(a),-.2,-np.cos(a)),(0,1,-.2),.30*rg(i+80),.055,fl,'TailF',glow,seg=3,prof=[.6,1,1,.95,.6]))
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
