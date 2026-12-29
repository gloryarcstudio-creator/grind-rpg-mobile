"""Люди Огненной горы: огнепоклонник, метатель огня, кузнец пекла, их горшок с огнём
и постройки их лагерей: решётка из чёрного железа, плавильня, чаша с углями, чёрное знамя. cult.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from bandits import *
from dress import robe
import brawn,hats,backs,smithy as FG
from fire import EU,SDS,COAL,SOOT,ASH,LAVA,HOT,SUN
from titan import flame
from folk import apron
from hero_defs import held
from facets import chip,ember
BLK=0x2C2831;BLK2=0x3C3642;RUST=0x6A3A2A;BRONZE=0xC98A32;IR=0x3E3A46;IR2=0x5C5868;CR=0xB83420;CR2=0x7A1E18
def lit(m,k=1): m.em[:]=k;return m
def eyeslits(H,h,x=.044,y=.010,z=.142,col=0xFFC24A,tilt=12,w=(.026,.010,.012)):
    return [lit(sculpt(H,[ell(h+V(s*x,y,z),w,col,'Head',EU(0,0,s*tilt),k=.001)],.006,44)) for s in(-1,1)]
def ironmask(H,h,col=IR2,dark=IR,teeth=True):
    """глухая железная личина: лоб, скулы, клин носа, решётка рта"""
    n=11;a=np.linspace(-1.35,1.35,n);R_=[];o=[]
    for y,r,z in((.075,.108,.018),(.045,.122,.022),(.000,.124,.024),(-.050,.112,.030),(-.095,.080,.044),(-.120,.040,.060)): R_.append(np.c_[np.sin(a)*r,np.full(n,y),np.cos(a)*r*1.10+z]+h)
    v=np.array(R_).reshape(-1,3);f=[];c=[]
    for i in range(5):
        for j in range(n-1): k=i*n+j;f+=[[k,k+n,k+n+1],[k,k+n+1,k+1]];c+=[hexc(dark if i in(0,4) else col)*(1. if (i+j)%2 else .92)]*2
    q=len(v);f=np.array(f);o.append(M(np.vstack([v,(v-h)*V(.94,1,.94)+h]),np.vstack([f,f[:,::-1]+q]),np.vstack([c,np.array(c)*.5]),wrow(H,2*q,'Head'),None,34))
    o.append(rod(H,[h+V(0,.075,.142),h+V(0,.020,.166),h+V(0,-.040,.172),h+V(0,-.052,.150)],[.010,.015,.019,.006],col,'Head',4,crease=15))
    if teeth: o+=[rod(H,[h+V(x,-.066,.150-1.1*x*x),h+V(x*.9,-.108,.124-1.1*x*x)],[.006,.006],SOOT,'Head',4) for x in(-.045,-.022,0,.022,.045)]
    return o
def sickle(H,sd,L=.56):
    """серп с раскалённой кромкой, с него срывается пламя"""
    P,z,x,b=FG.frame(H,sd,hand);k=L/.52;return FG.sickle(H,P,b,L,IR2,HOT,BRONZE)+[flame(H,P(a*k,s*k),z*.35+x*.9+V(0,.5,0),l,.020,b,(LAVA,HOT,SUN),(0,1,0),.2) for (a,s),l in(((.30,.085),.14),((.44,.030),.13))]
def zealot(H,Sr):
    """огнепоклонник: чёрная ряса с тлеющим краем, глухая личина, два раскалённых серпа"""
    h=Sr['h'];sk=0xB98A6A;b=rogues.zealot(H);hd=h.get({'Head'},{SK:0x2A2226,'White':0x2A2226,'Brown':0x1A1618,'DarkBrown':CR2,'Black':0x1A1618},LD)
    hd=drop(hd,CR2);cw=hood(H,CR2,tuple_mix(CR2,.86),BRONZE,0x1A0E10)      # остроконечный капюшон со складками
    import hoods;cw=flatl([cw,hoods.candles(H,cw)])
    c=H.pos[H.i('Head')]+V(0,.100,.004);mask=ironmask(H,c)+eyeslits(H,c)
    rb=robe(H,BLK2,CR,(BRONZE,0xE86A2A),top=1.03,bot=.34,r0=.160,r1=.285,seed=21,dz=.86,inner=0x1E1618,front=.06,k=9,teeth=20)
    hem=[flame(H,(np.cos(q)*.268,.345,np.sin(q)*.235),(np.cos(q)*.4,1,np.sin(q)*.4),.105+.03*(i%2),.020,'Body',(LAVA,HOT,SUN),(np.cos(q),0,np.sin(q)),-.1) for i,q in enumerate(np.arange(9)*2*np.pi/9+.2)]
    for m in hem: m.w[:]=0;x=m.v[:,0];u=np.clip((x+.10)/.20,0,1);m.w[:,H.i('LowerLeg.L')]=u*.5;m.w[:,H.i('LowerLeg.R')]=(1-u)*.5;m.w[:,H.i('Body')]=.5
    mant=cape(H,CR2,BRONZE,0x3E1412,top=1.47,bot=1.02,w0=.17,w1=.27,jag=.12,wrap=.12,z1=-.20,rows=5,seed=19)
    tab=[feather(H,V(0,1.02,.176),V(0,-1,.26),V(0,0,1),.32,.060,[CR,CR2,CR],'Body',seg=5,tip=.6,prof=[1,1,1.05,1.1,.9])]
    bk=[rod(H,[V(0,1.02,.150),V(0,1.02,.172)],[.052,.044],BRONZE,'Hips',8),flame(H,(0,1.000,.174),(0,1,.1),.075,.020,'Hips',(LAVA,HOT,SUN),(1,0,0),.15)]
    sp=[rod(H,[V(s*.150,1.500,-.010),V(s*.225,1.560,-.012),V(s*.262,1.680,-.030)],[.034,.026,.002],[IR,IR2],'Shoulder'+sd,5,crease=18) for sd,s in SDS]
    return H,M.join(flatl([b,hd,cw,mask,rb,hem,mant,tab,pad(H,'.L',1,IR,BLK,1.05,BRONZE,2),pad(H,'.R',-1,IR,BLK,1.05,BRONZE,2),sp,bk,sickle(H,'.R'),sickle(H,'.L')])),1.98,springs(True)
def pot(r,c,b,k=1.,fire=True):
    """глиняный горшок с огнём: пузатый бок, обвязка, фитиль"""
    c=V(*c);o=[loft(r,[ring(c+V(0,y*k,0),q*k,9) for y,q in((-.085,.030),(-.070,.062),(-.010,.092),(.045,.072),(.066,.046),(.090,.056))],[0x5A2E22,0x8A4630,0xA4553A,0x8A4630,0x6A3626],b,crease=30),rod(r,[c+V(np.cos(q)*.094*k,.004*k,np.sin(q)*.094*k) for q in np.linspace(0,2*np.pi,10)],[.010*k]*10,0xC9B48A,b,4)]
    for a in(.7,2.8,4.9): o.append(lit(rock(r,c+V(np.cos(a)*.082*k,-.026*k,np.sin(a)*.082*k),(.017*k,.022*k,.017*k),HOT,b,3,j=.05,sub=0)))
    if fire: o+=[flame(r,c+V(x*k,.080*k,0),(x*4,1,0),l*k,.034*k,b,(LAVA,HOT,SUN),(0,0,1),.18) for x,l in((-.022,.15),(.020,.20))]
    return o
def pyro(H,Sr):
    """метатель огня: кожаный фартук, очки литейщика, корзина с горшками за спиной"""
    a=Sr['a'];sk=0xC58A62;b=rogues.pyro(H)
    hd=a.get({'Head'},{SK:sk,'Eyebrows':0x1E1614,'Hair':0x1E1614,'Face':dict(low_=True,iris=0xC87A2A,tilt=10,smile=.6,stub=.6,nose=1.1)},LD);c=H.pos[H.i('Head')]+V(0,.100,.004)
    cap=hats.fuse(H)+bandana(H,0xD08A2E,0x8A5220,True,False,None)[1:]
    gog=[rod(H,[V(np.sin(q)*.130,1.762+.010*np.sin(q+.4),np.cos(q)*.142-.002) for q in np.linspace(-2.2,2.2,11)],[.012]*11,0x3A2620,'Head',4)]
    for s in(-1,1): e=V(s*.046,1.745,.128);gog+=[rod(H,[e,e+V(s*.004,.002,.030)],[.036,.032],BRONZE,'Head',9,crease=24),lit(rod(H,[e+V(s*.004,.002,.026),e+V(s*.005,.002,.034)],[.024,.020],0xFFB23A,'Head',9))]
    # корзина: прутья, обод, три горшка
    k=V(0,1.20,-.235);n=10;bs=[loft(H,[ring(k+V(0,y,0),q,n) for y,q in((-.17,.100),(-.15,.128),(.02,.140),(.10,.150))],[0x6B4A2E,0x8A6238,0x7A5230],'Chest',cap=False,crease=16),rod(H,[k+V(np.cos(q)*.152,.10,np.sin(q)*.152) for q in np.linspace(0,2*np.pi,11)],[.016]*11,0x4A3026,'Chest',5)]
    bs+=flatl([pot(H,k+V(x,y,z),'Chest',.80,f_) for x,y,z,f_ in((-.062,.125,.035,False),(.068,.130,.020,True),(.0,.140,-.065,False))])
    g,z,x,bn=hand('.R');hp=pot(H,g+z*.02+V(0,.02,0)+x*.03,'Hold.R',.92,True)
    ex=[rod(H,[V(.158,1.0,.075),V(.170,.93,.085),V(.172,.86,.090)],[.010,.010,.008],0xC9B48A,'Hips',4),flame(H,(.172,.855,.090),(0,1,.3),.07,.014,'Hips',(LAVA,HOT,SUN),(1,0,0),.1)]
    return H,M.join(flatl([b,hd,cap,gog,bs,hp,ex,pad(H,'.L',1,0x4A2E22,0x3A241C,1.,BRONZE,2)])),1.95,{}
def smith(H,Sr):
    """кузнец пекла: гора мышц, чёрная борода в кольцах, железная рука, фартук, раскалённый молот"""
    r=hum(H,1.27,.84,1.05,1.16,1.46,1.28,1,.08);p=lambda n:r.pos[r.i(n)];sk=0xA8694A;sd2=0x8A5238;pt=0x2E2830;o=[];rk=lambda q,h_,col,b,sd,rot=None,**kw:o.append(rock(r,q,h_,col,b,sd,rot,**kw))
    c,t,h0=p('Chest'),p('Torso'),p('Body')
    ps=[];o.append(brawn.grow(H,r,brawn.smith(H),1.50,1.38,1.42))
    ps+=[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.130,.115,sk,'Neck',k=.045)];h=p('Head')+V(0,.10,.055)
    ps+=[ell(h,(.130,.142,.138),sk,'Head',k=.04),ell(h+V(0,-.085,.040),(.108,.066,.102),sk,'Head',k=.04),ell(h+V(0,.055,.118),(.092,.026,.034),sd2,'Head',k=.02),cone(h+V(0,.030,.130),h+V(0,-.028,.178),.022,.032,sk,'Head',k=.015)]+[ell(h+V(s*.130,-.005,-.005),(.022,.038,.030),sd2,'Head',k=.015) for s in(-1,1)]
    o.append(sculpt(r,ps,.024,950,noise=.003,nf=13,crease=36));o+=eyeslits(r,h,.050,.026,.132,0xFFB23A,14,(.022,.012,.012))
    # брови и борода тремя косами с бронзовыми кольцами
    for s in(-1,1): o.append(rod(r,[h+V(s*.018,.052,.150),h+V(s*.055,.066,.146),h+V(s*.100,.050,.112)],[.012,.018,.006],0x1E181C,'Head',5))
    o.append(sculpt(r,[ell(h+V(0,-.105,.085),(.118,.060,.078),0x241C20,'Head',k=.03),ell(h+V(-.095,-.060,.040),(.036,.075,.055),0x241C20,'Head',k=.03),ell(h+V(.095,-.060,.040),(.036,.075,.055),0x241C20,'Head',k=.03),cone(h+V(-.085,-.058,.142),h+V(0,-.046,.168),.018,.024,0x2E2428,'Head',k=.015),cone(h+V(.085,-.058,.142),h+V(0,-.046,.168),.018,.024,0x2E2428,'Head',k=.015)],.019,520,noise=.004,nf=30,crease=34))
    for x,L in((-.070,.21),(0,.29),(.070,.21)):
        q=h+V(x,-.135,.115);d=V(x*.5,-1,.30);d/=np.linalg.norm(d);o.append(rod(r,[q,q+d*L*.35,q+d*L*.55,q+d*L*.80,q+d*L],[.042,.036,.026,.030,.004],[0x241C20,0x2E2428,0x241C20,0x3A2A2A],'Head',7,crease=28));o.append(rod(r,[q+d*L*.50,q+d*L*.62],[.036,.034],BRONZE,'Head',8,crease=20))
    o+=backs.goggles(r,h);o+=backs.bellows(o[:1],r)
    # бронзовый знак с огнём
    o.append(rod(r,[c+V(0,-.07,.262),c+V(0,-.07,.284)],[.075,.066],BRONZE,'Chest',9,crease=24));o.append(flame(r,c+V(0,-.112,.290),(0,1,-.05),.105,.026,'Chest',(LAVA,HOT,SUN),(1,0,0),.14))
    # железная рука: пластины, заклёпки, раскалённый сустав. Второе плечо под сегментами
    a,e,w=p('UpperArm.L'),p('LowerArm.L'),p('Wrist.L')
    for i,(q,k_) in enumerate(((V(.03,.11,0),1.),(V(.10,.055,0),.92),(V(.165,-.01,0),.84))): o+=FG.spaulder(r,a+q-V(0,.02,0),(.195*k_,.125,.195*k_),IR2 if i%2==0 else IR,BRONZE,'Shoulder.L',EU(0,0,-14-10*i),7 if i==0 else 0)
    a=p('UpperArm.R');o+=FG.spaulder(r,a+V(-.03,.085,0),(.185,.125,.185),0x5A3A2A,0x8A5E30,'Shoulder.R',EU(0,0,16),7)
    # молот: головка раскалена с торцов
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.36;y=V(0,1,0);P=lambda a_,s_=0,y_=0:g+z*a_+x*s_+y*y_
    o+=FG.haft(r,P,bn,-.40,.86,.037,[0x2A1A14,0x4A3026,0x6B4A38],bands=((.66,.022),(.42,.014)),metal=BRONZE,wrap=(-.16,.18,0x2A2022,0x54342A),seed=3)+FG.maul(r,P,bn,.88,.300,.160,IR2,0x74481E,HOT,vents=3)
    for s in(-1,1): o+=[flame(r,P(.88+q,s*.30)+y*.09,y+x*s*.5+z*q*2,.20,.040,bn,(LAVA,HOT,SUN),(0,0,1),.15) for q in(-.06,.07)]
    return r,M.join(flatl(o)),2.42,{}
# ---------- снаряд и постройки ----------
def shot():
    s=St();s.mesh(pot(RG,(0,0,0),B,1.5,True),.6);return s.save('shot_pyro')
def grate(i):
    """звено ограды длиной 1.3 м: пики чёрного железа на базальтовой кладке. 1 — щит с пламенем, 2 — череп на пике"""
    s=St();rng=np.random.default_rng(1700+i);ms=[]
    for k in range(4): ms.append(PR.boulder((-.50+.33*k,.13+rng.uniform(-.02,.03),rng.uniform(-.03,.03)),(.190,.17+rng.uniform(0,.05),.20),(0x4E464E,0x3E373E,0x5A505A,0x463E46)[(k+i)%4],1700+10*i+k,EU(0,rng.uniform(-20,20),0),13,1.12)[0])
    for k in range(5):
        x=-.52+.26*k;H0=1.52+rng.uniform(-.06,.10)+(.16 if k==2 else 0);ln=rng.uniform(-.02,.02);ms.append(rod(RG,[V(x,.12,0),V(x+ln,H0-.22,0)],[.034,.030],IR,B,5,crease=20));e=V(x+ln,H0-.22,0)
        ms.append(rod(RG,[e,e+V(0,.05,0),e+V(0,.12,0),e+V(0,.30,0)],[.030,.060,.054,.001],[BRONZE,IR2,IR2],B,4,crease=14));ms+=[rod(RG,[e+V(0,.03,0),e+V(q*.065,.045,0),e+V(q*.085,.115,0)],[.018,.015,.002],IR,B,4,crease=14) for q in(-1,1)] if k%2==0 else []
    for y in(.50,1.12): ms.append(rod(RG,[V(-.70,y,-.035),V(.70,y,-.035)],[.030,.030],IR2,B,4,crease=14))
    if i!=1: ms+=[rod(RG,[V(-.26*q-.26,.53,-.03),V(-.26*q+.26,1.09,-.03)],[.014,.014],IR,B,4,crease=14) for q in(-1,1)]+[rod(RG,[V(-.26*q+.26,.53,-.045),V(-.26*q-.26,1.09,-.045)],[.014,.014],IR,B,4,crease=14) for q in(-1,1)]
    if i==1:
        an=np.linspace(0,2*np.pi,11)[:-1];ms.append(loft(RG,[np.array([V(np.cos(q)*r_,.86+np.sin(q)*r_,z_) for q in an]) for r_,z_ in((.30,.05),(.32,.10),(.27,.14),(.01,.175))],[IR,BRONZE,CR2],B,cap=False,crease=16))
        for x,l,q in((0,.34,0),(-.085,.23,-.35),(.085,.23,.35)): ms.append(lit(rod(RG,[V(x,.70,.165),V(x+q*.05,.70+l*.35,.185),V(x+q*.12,.70+l*.7,.180),V(x+q*.10,.70+l,.165)],[.045,.052,.030,.002],[LAVA,HOT,SUN],B,4,crease=12)))
    if i==2:
        from relics import skull0;ms+=flatl([skull0((0,1.72,0),1.02,180,True,170,HOT,-8)])
    s.mesh(ms,.6,moss=(0x8A7C80,.80,1.6),dist=.6);return s.save(f'grate{i}')
def bowl():
    """чаша с углями на трёх железных лапах"""
    s=St();n=12;q=np.arange(n)*2*np.pi/n;rg=lambda y,r_:np.c_[np.cos(q)*r_,np.full(n,y),np.sin(q)*r_]
    ms=[loft(RG,[rg(.34,.10),rg(.38,.28),rg(.56,.50),rg(.70,.56),rg(.74,.60),rg(.80,.58),rg(.72,.50)],[SOOT,IR,IR,IR2,BRONZE,IR],B,cap=False,crease=22),lit(sculpt(RG,[ell((0,.66,0),(.49,.12,.49),LAVA,B,k=.02)],.07,110))]
    rng=np.random.default_rng(1900)
    for k in range(11): a_=k*2.4;r_=.40*np.sqrt((k+.5)/11);ms.append((chip if k%3 else ember)(rng,np.cos(a_)*r_,np.sin(a_)*r_,.098,y=.755+.05*(1-r_/.4)))
    for a_ in(.5,2.6,4.7):
        d=V(np.cos(a_),0,np.sin(a_));ms+=[rod(RG,[d*.58+V(0,.80,0),d*.66+V(0,.55,0),d*.44+V(0,.25,0),d*.62+V(0,.02,0),d*.74+V(0,.03,0)],[.018,.040,.034,.040,.012],[BRONZE,IR,IR,IR2],B,5,crease=20)]
        for g_ in(.35,.55,.75): ms.append(rod(RG,[d*(.60+.02)+V(0,g_+.02,0)+V(-d[2],0,d[0])*.0,d*.70+V(0,g_+.05,0)],[.022,.002],IR2,B,4,crease=14))
    s.mesh(ms,.6,dist=.6);return s.save('brazier1')
BUILD=[(shot,()),(grate,(0,)),(grate,(1,)),(grate,(2,)),(bowl,()),(tower,(True,)),(standard,(0,True)),(standard,(1,True))]
def one(n):
    H,Sr=load();H=held(H,('.R',)) if n=='pyro' else H;r,m,h,sp=globals()[n](H,Sr)
    if r is H: m=headscale(H,m,1.08);r.rs=1.
    return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in('zealot','pyro','smith') if not L or n in L]+[ex.submit(f,*a) for f,a in BUILD if not L or f.__name__ in L or 'env' in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1300:])
