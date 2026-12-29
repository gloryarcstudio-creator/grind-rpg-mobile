"""Огненная гора: угольный пёс, огневик, лавовый жук, горновой, пепельный козёл, лавовая черепаха, сыч,
герои Зола и Булат, базальт, обсидиан, горелые деревья, кости дракона, стены, врата и кузница. Дракон лежит в dragon.py.
fire.py [имена] собирает только нужное."""
from desert import *
import garb,brawn,gaunt,coifs,smithy as FG
from roofs import plane,deck,tiles
from titan import flame
from fiend import *
from fur import pelt,crest,curls,WARM,COOL,EVEN
from monsters import furcol
import own,quads,shells
COAL,SOOT,ASH,LAVA,HOT,SUN=0x37323A,0x231F26,0x6A6068,0xFF5A14,0xFF8A22,0xFFC24A
# ---------- звери ----------
def hound():
    """угольный пёс: волчье тело, по хребту горит огонь, на боках трещины"""
    k=.47;g,s,p=srcw();ey=0xFFB02E;from lupine import body,snout
    r,m,ez,G=body(s,k,0x20223A,0x3A3854,0x161828,0x5A3A44)
    o=[];top=lambda z:m.v[(np.abs(m.v[:,2]-z)<.10*k)&(np.abs(m.v[:,0])<.14*k)][:,1].max()
    for i in range(2,15):
        u=i/14;z=(1.98-2.45*u)*k;y=top(z)+.020-.01*u;b='Neck1' if u<.18 else 'Torso3' if u<.38 else 'Torso2' if u<.55 else 'Torso' if u<.78 else 'Back';L=(.33-.10*u)*(1 if i%2 else .74);o.append(flame(r,(.018*(-1)**i,y-.04,z),(0,1,-.75-.3*u),L,.040-.010*u,b,(LAVA,HOT,SUN),(0,0,-1),.22))
    CR=[(y*k,z*k) for y,z in((1.72,.62),(1.60,.48),(1.70,.36),(1.54,.24),(1.86,.16),(1.72,.06),(1.80,-.08),(1.62,-.18),(1.90,-.42),(1.74,-.52),(1.80,-.66),(1.60,-.74))];CR=np.array(CR+[((a[0]+b[0])/2,(a[1]+b[1])/2) for i,(a,b) in enumerate(zip(CR,CR[1:])) if i%4<3])
    m.nn=plush.soft(m) if m.nn is None else m.nn       # перед глазами шерсть не растёт, иначе закроет взгляд
    dry=lambda q,b,u:not(b=='Head' and q[2]>ez);quads.sleek(r,m,COOL,dry);fur=quads.fleece(r,m,.33*k/.43,.066*k/.43,COOL,(.60,1.,1.26),lambda q,b,u:q[2]<ez-.02 and ((CR-[q[1]+.03,q[2]+.05])**2).sum(1).min()>.050**2,step=.145);o+=[gape(r,m,*G,fur=fur,**dict(quads.WOLFMAW,skin=0xD8481E,tongue=HOT,glow=.5)),gaze(r,m,V(.090,.967,.981)*k/.43,.036*k/.43,ey,out=38,up=6,glow=.9,lid=0x2A2226,frown=22,open_=28)]
    t=[r.pos[r.i(n)] for n in TAILS];tb=t[-1]+(t[-1]-t[-2])*.7
    for i,(q,b) in enumerate(((t[1],'Tail4'),((t[1]+t[2])/2,'Tail4'),(t[2],'Tail6'),((t[2]+tb)/2,'Tail6'),(tb,'Tail6'))): d=(t[-1]-t[-2]);d/=np.linalg.norm(d);o.append(flame(r,q-d*.03,d+V(0,.5,-.2),.20+.02*i,.045,b,(LAVA,HOT,SUN),(0,1,0),.18))
    T=trimesh.Trimesh(m.v,m.f,process=False)       # трещины ложатся на шкуру: точки берутся лучом сбоку
    for sg in(-1,1):
        for bn,pts in(('Torso2',((1.72,.62),(1.60,.48),(1.70,.36),(1.54,.24))),('Torso',((1.86,.16),(1.72,.06),(1.80,-.08),(1.62,-.18))),('Back',((1.90,-.42),(1.74,-.52),(1.80,-.66),(1.60,-.74)))):
            q=[]
            for y,z in pts:
                h,_,_=T.ray.intersects_location([[sg*2.,y*k*1.0,z*k]],[[-sg,0,0]])
                if len(h): q.append(h[np.argmax(h[:,0]*sg)]+V(sg*.006,0,0))
            if len(q)>2: o.append(rod(r,q,[.003]+[.013]*(len(q)-2)+[.003],HOT,bn,4,em=1))
    o.append(snout(r,k/.43));return save('hound',r,M.join(o),clips(g,s,r,WOLF,k),1.3)
def ashgoat():
    def fire(r):
        o=[]
        for i in range(8): u=i/7;o.append(flame(r,(.012*(-1)**i,1.33-.21*u,.60-.62*u),(0,1,-.7),.20-.05*u,.036,'Neck3' if u<.2 else 'Neck1' if u<.45 else 'Torso3' if u<.7 else 'Torso2',(LAVA,HOT,SUN),(0,0,-1),.2))
        for n in('FF','FFB'):
            for sd in('.L','.R'): e=r.pos[r.i(n+sd)];o.append(rod(r,[e+V(0,.040,-.005),e+V(0,.055,-.005)],[.050,.046],HOT,n+sd,8,em=1))
        return o
    return quads.goat('ashgoat',0xC2B8B4,0x5A4C50,0xC4B8B0,1.,0x3A2E34,1,fire,0x3A3036)
# ---------- духи и великаны ----------
def cinder(H,Sr):
    """огневик: живой костёр в каменной маске"""
    r=hum(H,1.10,1.05,1.05,1.12,1.02,1.,1,.04);p=lambda n:r.pos[r.i(n)];c=p('Chest');y0=r.pos[0][1]/H.pos[0][1];o=[];rk=lambda q,h,b,sd,rot=None,col=0x3A343C,**kw:o.append(rock(r,q,h,col,b,sd,rot,**kw))
    o.append(brawn.grow(H,r,gaunt.cinder(H),1.08,1.10));m=sculpt(r,[cone(p('Neck')+V(0,-.04,0),p('Head')+V(0,.06,.0),.09,.10,HOT,'Neck',k=.05),ell(p('Head')+V(0,.12,.01),(.125,.145,.13),SUN,'Head',k=.04)],.024,300,crease=60);m.em[:]=.9;back=np.clip((p('Head')[2]+.045-m.v[:,2])/.05,0,1)[m.f].mean(1);m.fc=np.where(back[:,None]>.5,hexc(0x3A2A2E),m.fc);m.cc=None;m.em=np.where(back>.5,0,m.em);o.append(m)
    r=jaw(r,p('Head')+V(0,.10,.06),1.,-.080,.0);p=lambda n:r.pos[r.i(n)]
    # каменная маска, грудная плита, наплечники, браслеты и когти
    h=p('Head')+V(0,.10,.06);rk(h+V(0,.082,.070),(.125,.040,.055),'Head',3,E(8,0,0),j=.08);rk(h+V(0,-.004,.110),(.026,.052,.030),'Head',4,j=.06);rk(h+V(0,-.128,.066),(.090,.036,.062),'Maw',5,j=.08);rk(h+V(0,-.155,.100),(.040,.030,.028),'Maw',9,j=.08)
    for s in(-1,1): rk(h+V(s*.052,-.052,.098),(.050,.018,.030),'Head',60+s,E(0,s*22,-s*10),j=.08);o+=[rod(r,[h+V(s*x,-.066,z),h+V(s*x*.96,-.066-L_,z+.004)],[.012,.002],0x5A4A48,'Head',4) for x,z,L_ in((.018,.122,.026),(.050,.110,.030),(.080,.088,.022))];o+=[rod(r,[h+V(s*x,-.104,z),h+V(s*x*.96,-.104+L_,z+.004)],[.012,.002],0x5A4A48,'Maw',4) for x,z,L_ in((.034,.116,.026),(.066,.100,.024))]
    m=sculpt(r,[ell(h+V(0,-.085,.045),(.080,.040,.058),0xFFE08A,'Head',k=.001)],.016,90);m.em[:]=1;o.append(m)
    for s in(-1,1):
        rk(h+V(s*.098,-.010,.058),(.030,.080,.055),'Head',6+s,E(0,s*24,0),j=.08);rk(h+V(s*.052,.058,.100),(.050,.016,.026),'Head',63+s,E(0,s*18,s*20),j=.06)
        o.append(rod(r,[h+V(s*.10,.09,.05),h+V(s*.19,.15,.04),h+V(s*.23,.27,.02)],[.036,.028,.002],[0x3A343C,0x5A4A48],'Head',5,crease=20))
        rk(c+V(s*.090,.03,.125),(.080,.085,.040),'Chest',10+s,E(-6,s*20,-s*8),j=.10);rk(c+V(s*.075,-.10,.120),(.058,.045,.035),'Chest',13+s,E(4,s*16,0),j=.10)
    for sd,s in SDS:
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);rk(a+V(s*.01,.065,0),(.115,.065,.110),'Shoulder'+sd,20+s,E(0,0,-s*16),j=.12);rk((e+w)/2+V(s*.02,.0,0),(.085,.070,.072),'LowerArm'+sd,23+s,j=.12)
        o.append(rod(r,[a+V(s*.0,.10,0),a+V(s*.05,.19,-.02),a+V(s*.11,.27,-.05)],[.034,.026,.002],[0x3A343C,HOT],'Shoulder'+sd,5,crease=20))
        g=sculpt(r,[ell(w+V(s*.075,.075,.0),(.070,.070,.070),SUN,'Wrist'+sd,k=.001)],.022,110);g.em[:]=1;o.append(g)
    o+=eyes_at(r,h+V(.050,.018,.082),.030,0xFFF0A0,out=14,lid=0x3A343C,frown=24,open_=26,glow=1.,pupil=(8,22))
    for bn,q in dict(Cape1=(0,.80,-.01),Cape2=(0,.55,-.02),Cape3=(0,.26,-.06)).items(): i=r.i(bn);r.pos[i]=V(*q);r.par[i]=0 if bn=='Cape1' else r.i('Cape1' if bn=='Cape2' else 'Cape2')
    sp={'Cape1':((0,-.24,-.02),(40,6,.5,35)),'Cape2':((0,-.29,-.04),(24,5,.6,45)),'Cape3':((0,-.24,-.03),(16,4,.6,55))};return r,M.join(o),2.15,sp
SDS=(('.L',1),('.R',-1))
def stoker(H,Sr):
    """горновой: великан с топкой в животе, в руке молот, на спине трубы"""
    r=hum(H,1.34,.76,1.05,1.24,1.55,1.45,1,.13);p=lambda n:r.pos[r.i(n)];sk=0x8A5A4A;sd2=0x6A4238;ir=0x3E3A44;ir2=0x5A5560;br=0xC98A32;o=[];rk=lambda q,h,col,b,sd,rot=None,**kw:o.append(rock(r,q,h,col,b,sd,rot,**kw))
    c,t,h0=p('Chest'),p('Torso'),p('Body')
    ps=[];o.append(brawn.grow(H,r,brawn.stoker(H),1.66,1.50,1.52))
    ps+=[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.15,.13,sk,'Neck',k=.05)];h=p('Head')+V(0,.10,.07);r=jaw(r,h,1.5,-.056,.034);ps+=[ell(h,(.165,.165,.165),sk,'Head',k=.05),ell(h+V(0,-.100,.060),(.140,.082,.125),sk,'Head',k=.05)]
    for s in(-1,1): ps.append(cone(h+V(s*.15,.0,-.01),h+V(s*.27,.05,-.06),.045,.006,sk,'Head',k=.02,flat=(1,1,.5)))
    b=sculpt(r,ps,.028,1000,noise=.004,nf=13,crease=34);o.append(b)
    # лицо отдельным куском помельче: нос картошкой, брови, мешки под глазами, пасть с жаром
    e=lambda x,y,z:h+V(x,y,z);fp=[ell(e(0,.005,.030),(.158,.150,.150),sk,'Head',k=.04),ell(e(0,-.098,.072),(.138,.080,.120),sk,'Head',k=.05),ell(e(0,-.014,.186),(.040,.034,.036),sd2,'Head',k=.02),cone(e(0,.050,.160),e(0,.0,.186),.024,.026,sk,'Head',k=.02)]
    for s_ in(-1,1): fp+=[ell(e(s_*.034,-.024,.176),(.020,.017,.020),sd2,'Head',k=.012),cone(e(s_*.128,.078,.100),e(s_*.018,.050,.170),.032,.030,sd2,'Head',k=.022),ell(e(s_*.098,-.030,.118),(.048,.034,.046),0xA06A52,'Head',k=.03),ell(e(s_*.062,.014,.170),(.036,.026,.026),0x4A2A26,'Head',k=.012,sub=True)]
    fc=sculpt(r,fp,.020,900,crease=36);o+=[gape(r,fc,(h[1]-.084,h[2]+.050),.02,teeth=((.95,.026,.015),(.76,.028,.015),(.54,.024,.013)),low=((.64,.094,.022),(.90,.024,.014),(.42,.022,.012)),lip=0x3A1C1A,skin=0xFF7A22,tongue=0x8A2A1E,line=.007,glow=.8,arch=.38),gaze(r,fc,e(.062,.018,.160),.036,0xFFC62A,out=17,up=2,sink=.30,glow=.9,lid=sd2,frown=24,open_=26,pupil=(10,22))]
    # топка: чугунная рама, жар и решётка
    q=t+V(0,-.10,.385);R0=E(-4,0,0);m=sculpt(r,[ell(q+V(0,0,-.05),(.185,.165,.08),SUN,'Torso',R0,k=.01)],.022,260,crease=80);d_=np.linalg.norm((m.v-q)[:,:2]/V(.185,.165),axis=1);o.append(FG.grade(m,d_,[0xFFF0B0,SUN,HOT,LAVA],1.))
    n=20;an=np.arange(n)*2*np.pi/n;rg=lambda ra,z:np.array([q+R0.apply(V(np.cos(a_)*ra*1.12,np.sin(a_)*ra,z)) for a_ in an]);o.append(loft(r,[rg(.165,-.10),rg(.168,.018),rg(.178,.032),rg(.228,.032),rg(.242,.016),rg(.255,-.11)],[ir,ir2,FG.tint(ir2,1.25),ir2,ir],'Torso',cap=False,crease=36))
    for k_ in range(4): x=-.105+.07*k_;o.append(rod(r,[q+V(x,-.165,.020),q+V(x,.165,.010)],[.016,.016],ir2,'Torso',5))
    for k_ in range(10): a_=k_*np.pi/5;o.append(rock(r,q+R0.apply(V(np.cos(a_)*.232,np.sin(a_)*.208,.030)),(.018,.018,.014),br,'Torso',30+k_,j=.0,sub=1))
    for k_ in range(3): o.append(flame(r,q+V(-.07+.07*k_,.10,.03),(0,1,.35),.20+.05*(k_==1),.045,'Torso',(LAVA,HOT,SUN),(1,0,0),.2*(k_-1)))
    # ремни, пояс, фартук, наплечники, трубы на спине
    o+=FG.spaulder(r,p('UpperArm.L')+V(.11,.030,0),(.205,.13,.215),ir,br,'Shoulder.L',E(0,0,-34),0)+FG.spaulder(r,p('UpperArm.L')+V(.03,.105,0),(.235,.16,.235),ir2,br,'Shoulder.L',E(0,0,-16),8)
    for z in(-.09,.09): o.append(FG.thorn(r,p('UpperArm.L')+V(.05,.20,z),V(.28,1,z*2),.25,.046,[ir2,br,0xFFE0A0],'Shoulder.L',(.10,0,0)))
    for s,L_ in((1,.62),(-1,.48)):
        a=c+V(s*.17,.02,-.27);o.append(rod(r,[a,a+V(s*.02,L_*.5,-.06),a+V(s*.04,L_,-.12)],[.095,.090,.085],ir,'Chest',14,crease=40));e=a+V(s*.04,L_,-.12);o.append(rod(r,[e-V(0,.05,0),e+V(0,.03,-.01)],[.110,.112],br,'Chest',14,crease=40));o.append(rod(r,[e+V(0,.02,0),e+V(0,.034,0)],[.078,.070],HOT,'Chest',12,em=1));o+=[flame(r,e+V(k_*.03,.02,0),(k_*.3,1,-.2),.20-.05*abs(k_),.052,'Chest',(LAVA,HOT,SUN),(1,0,0),.2*k_) for k_ in(-1,0,1)]
    rk(c+V(0,.02,-.25),(.27,.24,.10),ir2,'Chest',44,j=.06)
    # лицо: глаза-угли, клыки, борода-пламя, кузнечная шапка
    for k_ in range(7): x=(k_-3)*.040;o.append(flame(r,h+V(x,-.150-.006*abs(k_-3),.165-abs(x)*.55),(x*2.2,-1,.42),.25-.040*abs(k_-3),.036,'Maw',(LAVA,HOT,SUN),(1,0,0),.10*(k_-3)))
    o.append(rod(r,[h+V(0,.085,-.01),h+V(0,.12,-.01),h+V(0,.185,-.02),h+V(0,.205,-.02)],[.172,.180,.130,.02],[br,ir,ir],'Head',16,crease=40))
    # молот
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.34;y=V(0,1,0);P_=lambda a_,s_=0,t_=0:g+z*a_+x*s_+y*t_;o+=FG.haft(r,P_,bn,-.36,.80,.037,[0x34211A,0x5A3A2A,0x7A5440],bands=((.60,.022),),metal=br,wrap=(-.15,.18,0x2A2022,0x4A3A38))+FG.maul(r,P_,bn,.82,.325,.152,ir2,0x7E5222,HOT,vents=2)
    return r,M.join(o),2.75,{}
# ---------- герои ----------
def zola(H,Sr):
    """Зола: огненная чародейка. Пепельные волосы с тлеющими концами, венец из огней, посох с жаровней"""
    h=Sr['h'];dr=0x4A2A3A;rd=0xB23A22;sk=0xE6AE8C;hr=0xD8D2D6;hr2=0xA79EA8
    b=garb.zola(H);hd=coifs.head(H,'zola')
    q=np.arange(14)*2*np.pi/14;cr=[loft(H,[np.c_[np.cos(q)*rr,1.782+dy+.014*np.sin(q),np.sin(q)*rr*1.06-.004] for dy,rr in((-.012,.128),(-.008,.136),(.010,.136),(.014,.128))],[0x3A343C,0x5A5058,0x3A343C],'Head',cap=False,crease=24)]
    for i in range(5): a=np.pi/2+(i-2)*.46;c=V(.134*np.cos(a),1.800-.003*abs(i-2),.142*np.sin(a)-.004);cr.append(flame(H,c,(np.cos(a)*.25,1,np.sin(a)*.25),.17-.030*abs(i-2),.026,'Head',(LAVA,HOT,0xFFF0B0),(1,0,0),.08*(i-2)))
    sk1=skirt(H,dr,HOT,top=1.04,bot=.18,r0=.150,r1=.315,seed=14,inner=0x24161E,dz=.86,front=.16);sk2=skirt(H,rd,0xD9762A,top=1.05,bot=.66,r0=.158,r1=.258,n=14,rows=3,seed=15,dz=.86,inner=0x5A1E18,front=-.10);cp=cape(H,0x5A2230,HOT,0x2A141C,bot=.50,w0=.15,w1=.27,jag=.13,z1=-.355,seed=16,sign='ember',sc=(HOT,0xFFF0B0),sy=.62,sk=.125)
    fur_=sculpt(H,[ell((.120*np.cos(t),1.475+.016*np.sin(t*4),-.010+.100*np.sin(t)),(.058,.046,.054),0x4A444C if i%2 else 0x5E5660,'Chest',k=.025) for i,t in enumerate(np.linspace(0,2*np.pi,12)[:-1])],.018,420,noise=.008,nf=26);fur_=ruff(H,fur_);
    sl=[]
    for sd,s in SDS: sl+=[rod(H,[V(s*.36,1.433,.01),V(s*.45,1.425,.02),V(s*.57,1.405,.035)],[.045,.058,.088],[dr,rd],'LowerArm'+sd,9),rod(H,[V(s*.56,1.405,.035),V(s*.575,1.403,.036),V(s*.585,1.402,.037)],[.086,.095,.084],HOT,'LowerArm'+sd,9,em=.4)]
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t;I=0x3A343C      # посох: чугунная чаша, в ней огонь
    st=[rod(H,[p(-.86),p(-.82),p(-.3,.008),p(.2,-.008),p(.60)],[.010,.022,.020,.021,.022],0x4A2E2A,bn,7)]+[rod(H,[p(a-.02),p(a),p(a+.02)],[.024,.030,.024],0xC98A32,bn,7) for a in(-.14,.14,.52)]
    rg=lambda a,r_:np.array([p(a)+(x*np.cos(t)+y*np.sin(t))*r_ for t in np.arange(8)*np.pi/4]);st.append(loft(H,[rg(.58,.030),rg(.64,.085),rg(.72,.105),rg(.735,.112),rg(.72,.090),rg(.66,.060)],[I,0x5A5058,0xC98A32,I,HOT],bn,crease=20))
    for k in range(4): t=k*np.pi/2+.4;d=x*np.cos(t)+y*np.sin(t);st.append(rod(H,[p(.70)+d*.100,p(.82)+d*.125,p(.95)+d*.070],[.014,.012,.002],[I,0xC98A32],bn,4,crease=20))
    m=sculpt(H,[ell(p(.76),(.075,.075,.075),SUN,bn,k=.02)],.022,110);m.em[:]=1;st.append(m);st+=[flame(H,p(.76,.03*(k-1),.02*(-1)**k),z*1.+x*(k-1)*.35,.34-.08*abs(k-1),.062,bn,(LAVA,HOT,0xFFF0B0),y,.12*(k-1)) for k in range(3)]
    return M.join([b,hd,hat(cr),sk1,sk2,cp,fur_,sl,st]),springs(True,True,.17)
def bulat(H,Sr):
    """Булат: драконий рыцарь. Багровые латы чешуёй, шлем-пасть с рогами, плащ-перепонка, чёрный меч с раскалённой кромкой"""
    mo=Sr['m'];rd=0x9A2C20;dk=0x3A2A32;dk2=0x241C24;bn_=0xEBDCB8
    b=garb.bulat(H);o=[]
    # шлем: голова дракона из стальных пластин. Надбровья сведены, морда клином, в приоткрытой пасти зубы и жар, рога вверх и назад
    rl=0xB63C28;rd2=0x7A2219;PIT=0x2A0E0C;ps=[ell((0,1.785,-.022),(.140,.146,.152),rd,'Head',k=.03),ell((0,1.700,-.070),(.128,.110,.105),dk,'Head',k=.04),cone((0,1.800,.075),(0,1.735,.222),.092,.046,rd,'Head',k=.035,flat=(1.08,.78,1)),ell((0,1.742,.232),(.046,.030,.026),rl,'Head',k=.02),
        cone((0,1.668,.030),(0,1.632,.185),.082,.040,dk,'Head',k=.03,flat=(1.12,.62,1))]
    for s in(-1,1): ps+=[cone((s*.018,1.808,.176),(s*.138,1.868,.014),.026,.037,rl,'Head',k=.012),cone((s*.112,1.735,.020),(s*.060,1.708,.180),.046,.026,rd2,'Head',k=.025),cone((s*.108,1.680,.0),(s*.060,1.645,.140),.036,.018,dk2,'Head',k=.02),ell((s*.074,1.790,.142),(.040,.017,.036),PIT,'Head',EU(0,s*28,s*20),k=.006,sub=True),ell((s*.021,1.748,.262),(.010,.008,.014),PIT,'Head',k=.004,sub=True)]
    ps.append(ell((0,1.684,.190),(.110,.013,.110),PIT,'Head',EU(-14,0,0),k=.005,sub=True));o.append(sculpt(H,ps,.0125,1500,crease=34))
    g_=sculpt(H,[ell((0,1.688,.110),(.074,.012,.075),HOT,'Head',EU(-14,0,0),k=.001)],.012,60);g_.em[:]=.9;o.append(g_)
    for s in(-1,1):
        o.append(crystal(H,V(s*.071,1.783,.128),V(s*.62,.10,1),.034,.026,SUN,'Head',6,em=1,mid=.5))
        o.append(rod(H,[V(s*.100,1.858,.0),V(s*.165,1.930,-.040),V(s*.205,2.010,-.110),V(s*.205,2.100,-.165),V(s*.170,2.185,-.180)],[.046,.041,.032,.020,.002],[dk,0x7A5A40,0xC9A878,bn_],'Head',8,crease=30))
        for q,r_ in((.16,.050),(.34,.046)): c=V(s*(.100+.065*q*2),1.858+.072*q*2,-.040*q*2);d=V(s*.065,.072,-.040);d/=np.linalg.norm(d);o.append(rod(H,[c-d*.010,c,c+d*.010],[r_*.92,r_*1.10,r_*.92],GOLD,'Head',8,crease=24))
        for k,(y,z,L,rr) in enumerate(((1.790,-.045,.115,.028),(1.735,-.040,.100,.025),(1.680,-.035,.080,.021))): o.append(rod(H,[V(s*.118,y,z),V(s*(.118+L*.55),y+.010-.012*k,z-L*.45),V(s*(.118+L*.85),y+.045-.030*k,z-L*1.15)],[rr,rr*.72,.002],[dk,0xC9A878,bn_],'Head',6,crease=20))
        for x,z,L in((.016,.243,.022),(.036,.222,.030),(.050,.190,.022),(.062,.158,.018)): o.append(rod(H,[V(s*x,1.712,z),V(s*x*1.02,1.712-L*.6,z+.003),V(s*x,1.712-L*1.3,z)],[.0095,.007,.001],0xFFF3D6,'Head',5))
        for x,z,L in((.026,.196,.018),(.045,.165,.014)): o.append(rod(H,[V(s*x,1.652,z),V(s*x,1.652+L,z+.004)],[.008,.001],0xFFF3D6,'Head',4))
    o.append(rod(H,[V(0,1.760,.215),V(0,1.800,.236),V(0,1.852,.236)],[.022,.015,.001],[dk,bn_],'Head',6,crease=20));o.append(rod(H,[V(0,1.640,.180),V(0,1.612,.200),V(0,1.572,.196)],[.018,.012,.001],[dk2,bn_],'Head',5,crease=20))
    for i in range(6): u=i/5;q=V(0,1.918-.085*u*u*1.2,.055-.225*u);o.append(rod(H,[q-V(0,.03,0),q+V(0,.045,-.035),q+V(0,.085-.02*u,-.100)],[.026,.019,.002],[dk,GOLD],'Head',4,crease=14))
    hat(o);o=[b]
    # лицо под шлемом: смуглый, с тёмной бородой
    under(mo.get({'Head'},{SK:0xB9805A,'Hair_White':0x2A2026,'Eyebrows':0x1E161A,'Face':dict(iris=0x8A5A2A,tilt=9,brow=1.4,jaw=1.1,ridge=1.2,nose=1.15,stub=.4,scars=[([(.030,1.745),(.040,1.722),(.052,1.668),(.050,1.650)],.0022,0x8A4A3C)])},HD,skip=('Gold',)),sculpt(H,[ell((0,1.60,.070),(.098,.062,.066),0x2A2026,'Head',k=.04),cone((0,1.585,.095),(0,1.47,.135),.070,.016,0x3A2A2E,'Head',k=.05),cone((0,1.645,.130),(.085,1.605,.110),.020,.009,0x3A2A2E,'Head',k=.012),cone((0,1.645,.130),(-.085,1.605,.110),.020,.009,0x3A2A2E,'Head',k=.012)],.014,320))
    for sd,s in SDS:      # наплечники в три чешуи с шипами
        for k,(x,y,rr) in enumerate(((.200,1.500,.118),(.250,1.455,.108),(.290,1.405,.092))): o.append(sculpt(H,[ell((s*x,y,.008),(rr,rr*.60,rr*1.10),(rd,0x7E241C,rd)[k],'UpperArm'+sd if k else 'Shoulder'+sd,E(0,0,-s*(20+8*k)),k=.01),ell((s*x,y-.078,.008),(rr*1.4,.056,rr*1.5),GOLD,'Shoulder'+sd,E(0,0,-s*(20+8*k)),k=.014,sub=True)],.017,190))
        for k in range(3): q=V(s*(.150+.055*k),1.565-.020*k,.012);o.append(rod(H,[q-V(0,.03,0),q+V(s*.022,.065,-.012),q+V(s*.060,.125-.015*k,-.035)],[.030,.022,.002],[dk,bn_],'Shoulder'+sd,5,crease=20))
        o+=[rod(H,[V(s*(.42+.05*k),1.480,.014),V(s*(.41+.05*k),1.525,.0),V(s*(.385+.05*k),1.555,-.01)],[.020,.014,.001],[dk,bn_],'LowerArm'+sd,4,crease=15) for k in range(2)]
    cp=cape(H,0xB5441E,0xFFB03A,0x5A1A16,top=1.47,bot=.26,w0=.20,w1=.40,jag=.20,seed=21,rows=11,sign='shield',sc=(0xFFB03A,0x7E241C),sy=.40,sk=.165);o.append(cp)
    tr=[rod(H,[V(s*.05,1.44,-.165),V(s*.13,.90,-.275),V(s*.26,.30,-.335)],[.020,.014,.006],dk,'Cape1' if s else 'Cape1',5) for s in(-1,1)]
    ap=[feather(H,V(x,1.02,z),V(x*.8,-1,z*.4),V(0,0,1 if z>0 else -1),L_,.075,[rd,0x7E241C,GOLD],'Body',seg=4,tip=.7,prof=[1,1.05,1.1,1,.7]) for x,z,L_ in((0,.160,.46),)]
    # двуручный меч: чёрная сталь, по кромке жар, гарда крыльями
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t;sw=[rod(H,[p(-.30),p(-.27),p(.10)],[.020,.022,.020],0x2A1E1E,bn,7),rock(H,p(-.33),(.036,.036,.036),SUN,bn,4,j=.05,em=1)]+[rod(H,[p(a-.012),p(a),p(a+.012)],[.022,.027,.022],GOLD,bn,7) for a in(-.18,-.06)]
    sw.append(blade(H,p(.12),z,x,1.20,.088,.020,0x2E2830,HOT,bn,em=.0,tip=.24));k_=sw[-1];lit=np.abs(k_.fc-np.clip(hexc(HOT),0,1)).sum(1)<.02;k_.em[lit]=.85
    sw.append(rod(H,[p(.16,0,.017),p(.55,0,.017),p(.95,0,.012)],[.010,.014,.002],SUN,bn,4,em=1));sw.append(rod(H,[p(.16,0,-.017),p(.55,0,-.017),p(.95,0,-.012)],[.010,.014,.002],SUN,bn,4,em=1))
    for s in(-1,1): sw.append(rod(H,[p(.10,s*.01),p(.115,s*.10),p(.17,s*.19),p(.26,s*.235)],[.030,.030,.022,.002],[GOLD,0xC98A32,bn_],bn,6,crease=20));sw.append(rod(H,[p(.13,s*.06),p(.21,s*.105),p(.28,s*.115)],[.022,.016,.001],[GOLD,bn_],bn,4,crease=20))
    return M.join([o,ap,sw]),springs(True)
def hero(n): H,Sr=load();m,s=globals()[n](H,Sr);return n,save_hero(n,H,m,2.0,s)
def giant(n): H,Sr=load();r,m,h,sp=globals()[n](H,Sr);return hsave(n,r,m,h,.6,sp)
# ---------- окружение ----------
BAS,BAS2,TOP,DUST=0x5C5058,0x4A4048,0x84767C,0x9A8C90
BASALT=dict(deep=0x2A2026,low=0x40363E,top=0x6E626A,pale=0x54484E,sand=0x5A5058,edge=0x9A8C90)
def lavarock(i):
    """базальтовый валун: остывшая корка треснула на куски, в глубоких трещинах видно раскалённое нутро"""
    from canyon import weather,gauge,tube,smin
    from skimage import measure
    import fast_simplification
    s=St();rng=np.random.default_rng(1121+i);g=[gauge(1130+10*i+k,12) for k in range(4)]
    if i==0:
        f=lambda p:smin(smin(tube(p,(-.06,-.3,0),(-.02,.36,.02),.88,.56,g[0]),tube(p,(.58,-.3,.34),(.60,.18,.36),.42,.28,g[1]),.02),smin(tube(p,(-.56,-.3,.42),(-.56,.06,.44),.30,.22,g[2]),tube(p,(-.44,-.3,-.44),(-.46,.12,-.46),.36,.24,g[3]),.02),.02);hi=(1.3,1.45,1.15);t=(.16,-.12)
    else:
        f=lambda p:smin(smin(tube(p,(.06,-.3,-.04),(.12,.60,-.04),.80,.46,g[0]),tube(p,(-.54,-.3,.20),(-.58,.30,.22),.48,.30,g[1]),.02),tube(p,(.44,-.3,.52),(.46,.06,.54),.34,.22,g[2]),.02);hi=(1.15,1.5,1.2);t=(-.22,.14)
    lo=(-1.25,-.12,-1.15);q=rng.normal(size=(600,3));q[:,1]=np.abs(q[:,1])*.9-.1;q/=np.linalg.norm(q,axis=1)[:,None];C=[]      # куски делят камень лучами из середины: трещина всегда идёт вглубь
    for x in q:
        if all(x@y<.70 for y in C): C.append(x)
    C=np.array(C)
    def crack(p):
        w=(p-(.03,.02,.02))/(.85,1.,.80);w=w/(np.linalg.norm(w,axis=1)[:,None]+1e-6);w=w+.07*np.stack([np.sin(p[:,1]*8+i),np.sin(p[:,2]*7+1),np.sin(p[:,0]*7+2)],1);e=np.sort(np.linalg.norm(w[:,None]-C,axis=2),1);return np.clip(1.25-(e[:,1]-e[:,0])/.115,0,1)
    m=weather(lambda p:f(p)-.06+crack(p)*.15,lo,hi,.036,1700,1140+i,.5,.02,t,.0,.022,BASALT,0,0,foot=.10,crease=24,step=.2);s.mesh(m,.7,moss=(DUST,.93,3.),dist=.6)
    c=.07;ax=[np.arange(a,b,c) for a,b in zip(lo,hi)];P=np.stack(np.meshgrid(*ax,indexing='ij'),-1);v,k,_,_=measure.marching_cubes((f(P.reshape(-1,3))-.06+.085).reshape(P.shape[:3]),0);v=v*c+np.array(lo);v,k=fast_simplification.simplify(v.astype(np.float32),k.astype(np.int32),target_count=200,agg=5)
    ce=v[k].mean(1);N=np.cross(v[k[:,1]]-v[k[:,0]],v[k[:,2]]-v[k[:,0]]);k=k[:,[0,2,1]] if (N*(ce-ce.mean(0))).sum()<0 else k
    h=solid(RG,v.astype(float),k,LAVA,B,1.,0);y=np.clip(ce[:,1]/hi[1]+rng.uniform(-.15,.15,len(k)),0,1)[:,None];h.fc=hexc(SUN)*(1-y)+hexc(LAVA)*y;s.mesh(h,.1);return s.save(f'lavarock{i}')
def forge():
    """кузня: горн под навесом, наковальня, бочка и меха"""
    s=St();rng=np.random.default_rng(1230);ms=[];w=0x6B4632;w2=0x4E3226
    for x,z,h in((-1.05,-.85,1.75),(1.05,-.85,1.75),(-1.05,.85,2.2),(1.05,.85,2.2)): ms.append(rod(RG,[V(x,-.05,z),V(x*1.01,h,z)],[.085,.075],w2,B,7,crease=24))
    P=plane((-1.44,2.44,1.24),(1.44,2.44,1.24),(1.44,1.84,-1.24),(-1.44,1.84,-1.24),sag=.05);ms+=[deck(P,0x35211C,3,3,.06),tiles(rng,P,6,8,(0x6E4636,0x5C3A30,0x7E5240,0x4A3230),'shake',lap=1.35,th=.04,odd=(0x5C5564,.12),skew=3)]
    for z,h in((-.85,1.74),(.85,2.18)): ms.append(rod(RG,[V(-1.3,h,z),V(1.3,h,z)],[.065,.065],w2,B,6))
    for q in range(5):       # горн из камня с трубой
        for k in range(4): ms.append(loftbox3(RG,V(-.45+.30*k+.10*(q%2),.12+.20*q,.55),V(.145,.095,.34-.02*q),tuple_mix(0x5C5058,rng.uniform(.85,1.15)),B))
    ms.append(loftbox3(RG,V(.02,1.75,.62),V(.34,.75,.26),BAS2,B));ms.append(loftbox3(RG,V(.02,2.70,.62),V(.24,.42,.20),BAS2,B));ms.append(loftbox3(RG,V(.02,3.13,.62),V(.30,.06,.26),0x2E2830,B))
    m=loftbox3(RG,V(.02,.70,.21),V(.30,.20,.05),SUN,B);m.em[:]=1;ms.append(m);
    I=0x5A5662;ms+=[rod(RG,[V(.55,-.02,-.55),V(.55,.36,-.55)],[.22,.20],w,B,9,crease=26),loftbox3(RG,V(.55,.44,-.55),V(.13,.08,.10),I,B),loftbox3(RG,V(.55,.58,-.55),V(.30,.075,.13),tuple_mix(I,1.2),B),rod(RG,[V(.84,.585,-.55),V(1.00,.59,-.55),V(1.12,.60,-.55)],[.075,.055,.004],tuple_mix(I,1.2),B,6)]       # наковальня, на ней заготовка
    m=loftbox3(RG,V(.50,.675,-.55),V(.22,.020,.045),HOT,B);m.em[:]=1;ms.append(m)
    n=12;q=np.arange(n)*2*np.pi/n;rg=lambda y,r_:np.c_[-.85+np.cos(q)*r_,np.full(n,y),-.45+np.sin(q)*r_];ms.append(loft(RG,[rg(-.02,.21),rg(.28,.26),rg(.58,.22),rg(.585,.19),rg(.50,.19)],[w,0x7A523A,I,0x3E7A9A],B,crease=30))
    for y in(.14,.44): ms.append(loft(RG,[rg(y-.025,.258),rg(y+.025,.258)],0x3A3640,B,cap=False))
    s.mesh(ms,.6,moss=(DUST,.92,2.5),dist=.8);return s.save('tent2')
def lavatex(N=512,g=6):
    """фактура лавы, повторяется без шва: красный — насколько далеко до края плиты, зелёный — тон плиты, синий — мягкие разводы жара"""
    from PIL import Image
    rng=np.random.default_rng(1340);q=(np.stack(np.mgrid[0:N,0:N],-1)+.5)/N;soft=np.zeros((N,N))
    for k in range(26): f=rng.integers(-5,6,2);soft+=np.sin(2*np.pi*(q@f)+rng.uniform(0,6.28))/(1+np.hypot(*f))
    soft=(soft-soft.min())/np.ptp(soft)
    q=q+.012*np.stack([np.sin(2*np.pi*(q[...,1]*4+soft*1.5)),np.sin(2*np.pi*(q[...,0]*4+soft*1.5))],-1)
    P=np.array([((i+rng.uniform(.08,.92))/g,(j+rng.uniform(.08,.92))/g) for i in range(g) for j in range(g)]);tone=rng.permutation(len(P))/(len(P)-1)
    # расстояние до границы с каждым соседом; углы скруглены мягким минимумом
    P9=np.concatenate([P+(a,b) for a in(-1,0,1) for b in(-1,0,1)]);T9=np.tile(tone,9)
    d2=((q[:,:,None]-P9)**2).sum(-1);near=np.argsort(d2,-1)[...,:9];c=near[...,0];C=P9[c];acc=np.zeros((N,N));K=62.
    for k in range(1,9):
        o=P9[near[...,k]];v=o-C;L=np.hypot(v[...,0],v[...,1]);e=((o+C)/2-q);acc+=np.exp(-K*np.clip((e*v).sum(-1)/L,-.05,1))
    dist=np.clip(-np.log(acc)/K,0,1)
    a=np.stack([np.clip(dist/.075,0,1),T9[c],soft],-1);Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f'{OUT}/env/lava.png');return 'lava',[round(float(a[...,i].mean()),2) for i in range(3)]
def fireshots():
    o=[];A=V(0,0,1)
    for n,k,cols,tl in(('shot_zola',1.05,(0xFFF3C0,HOT,LAVA),7),('shot_cinder',.92,(0xFFE08A,HOT,LAVA),6),('shot_salamander',.70,(0xFFD25A,LAVA,0xE03A10),5),('shot_dragon',1.75,(0xFFF3C0,HOT,LAVA),9)):
        s=St();ms=[rock(RG,V(0,0,.05*k),(.13*k,.13*k,.15*k),cols[0],B,3,j=.08,sub=2,bev=1.)]
        for q in range(tl): a=q*2.39996;d=V(np.cos(a),np.sin(a),0);ms.append(flame(RG,d*.055*k+A*(.06-.02*(q%3))*k,-A*1.+d*.30,(.44-.05*(q%3))*k,.070*k,B,(cols[1],cols[2],cols[2]) if q%2 else (cols[0],cols[1],cols[2]),d,-.10))
        m=M.join(ms);m.em[:]=1.;s.mesh(m,.1);o.append(s.save(n))
    return o
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);J=[(f,()) for f in(hound,ashgoat)]+[(giant,('stoker',)),(hero,('zola',)),(hero,('bulat',))]+[(f,()) for f in(forge,lavatex,fireshots)]+[(f,(i,)) for f in(lavarock,) for i in(0,1)]
    if sys.argv[1:]: J=[j for j in J if (j[1][0] if j[0] in(giant,hero) else j[0].__name__) in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(f,*a) for f,a in J]:
            try: print(q.result())
            except Exception: import traceback;print(traceback.format_exc()[-1100:])
