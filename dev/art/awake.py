"""Живой Титан: та же статуя, что спит у первого костра (monolith.idol), только проснулась. Тёсаные плиты лежат на лавовом нутре, в щелях жар,
во лбу седьмой самоцвет, борода из каменных прядей и огня, бронза на рогах, наплечниках и наручах. Кости и движения прежние (hum, titans.py).
Зовёт его titan.py titan."""
from titan import *
from hewn import shades,plate,body,seam,spread,horn,skin,hew,pebble,join,slope,noise,smax
from gaunt import tongue
from sculpt import ell,cone,box,blend,evalp,flatl
S1,S2,S3,S4=0x5C586A,0x494655,0x6C687A,0x35323E;BR,BR2,BR3=0x9A6424,0xD69A3C,0xFFD680;FIRE=(0xC22A14,0xFF6A1C,0xFFB23A,0xFFF0A8);EMB=0xFF8A2A
SPIN=[((.05+.052*a)*np.cos(a),(.05+.052*a)*np.sin(a)) for a in np.linspace(0,2*np.pi*1.12,18)];ZIG=[(x,.10*(1 if k%2 else -1)) for k,x in enumerate(np.linspace(-.42,.42,7))]
def lava(r,ps):
    """нутро: гладкое, пятна корки темнее, прожилки светлее"""
    m=sculpt(r,ps,.045,1050);fp=flatl(ps);f=lambda p:blend(evalp(fp,p),fp);p=m.v[m.f].reshape(-1,3);m.nn=slope(f,p,.02).reshape(-1,3,3);w=np.clip(noise(p,(4.,4.,4.),5)*1.3-.1,0,1)*2.;C=np.array([hexc(c) for c in(0xE8400E,0xFF7A20,0xFFC04A)]);i=np.minimum(w.astype(int),1);q=(w-i)[:,None];m.cc=(C[i]*(1-q)+C[i+1]*q).reshape(-1,3,3);m.fc=m.cc.mean(1);m.em[:]=.95;return m
def band(r,P,rs,bone,n=14,rot=None,cols=(BR,BR2,BR3)):
    """бронзовое кольцо вдоль отрезка P: два валика и желобок; rs полуоси поперёк"""
    a,b=V(*P[0]),V(*P[1]);d=(b-a);L=np.linalg.norm(d);d/=L;x=np.cross(d,V(0,0,1) if abs(d[2])<.8 else V(0,1,0));x/=np.linalg.norm(x);y=np.cross(x,d);t=np.arange(n)*2*np.pi/n;R_=[]
    for u,k in((0,.93),(.16,1.05),(.5,.99),(.84,1.05),(1,.93)): c=a+d*L*u;R_.append(np.array([c+x*np.cos(q)*rs[0]*k+y*np.sin(q)*rs[1]*k for q in t]))
    return loft(r,R_,[cols[0],cols[2],cols[1],cols[2]],bone,cap=False,crease=60)
def titan(H,Sr):
    r=hum(H,1.72,.88,1.04,1.10,1.55,1.5,1,.11);h=r.pos[r.i('Head')]+V(0,.16,.09);r=hinge(r,Maw=('Head',h+KH*V(0,-.085,-.03)));p=lambda n:r.pos[r.i(n)];o=[]
    def rc(*a,**k): k.setdefault('edge',.85);m=plate(r,*a,**k);o.append(m);return m
    def cut(m,at,face,L,k,w,bone,up=(0,1,0),col=EMB): o.extend(seam(r,m.f0,spread(at,face,L,k,up),w,col,bone))
    c,t,h0=p('Chest'),p('Abdomen'),p('Body')
    ps=[ell(c+V(0,-.02,.0),(.42,.29,.26),LAVA,'Chest',k=.08),ell(p('Torso')+V(0,.0,.02),(.31,.26,.22),LAVA,'Torso',k=.08),ell(t+V(0,-.02,.02),(.26,.20,.20),LAVA,'Abdomen',k=.08),ell(h0+V(0,.06,.0),(.32,.17,.22),LAVA,'Body',k=.08),ell(p('Neck')+V(0,.03,.02),(.15,.16,.15),LAVA,'Neck',k=.06)]
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        ps+=[ell(a,(.19,.18,.18),LAVA,'Shoulder'+sd,k=.06),cone(a,e,.135,.115,LAVA,'UpperArm'+sd,k=.05),cone(e,w,.115,.12,LAVA,'LowerArm'+sd,k=.05),cone(u+V(0,.04,0),l,.165,.125,LAVA,'UpperLeg'+sd,k=.05),cone(l,f+V(0,.08,0),.13,.115,LAVA,'LowerLeg'+sd,k=.05)]
    core=lava(r,ps);tr=p('Torso');fl=flatl(ps);fc=lambda p:blend(evalp(fl,p),fl)
    # ---------- корпус ----------
    # плиты лежат по мышцам: грудь, трапеция, широчайшие, живот; каждая округлая глыба со сколами (pw), между ними щели с жаром
    for s in(-1,1):
        m=rc(c+V(s*.212,.030,.185),(.238,.195,.180),S1 if s>0 else S3,'Chest',2+s,E(-6,s*20,-s*13),tris=300,cuts=12,wear=(.83,.95),pw=2.7);cut(m,c+V(s*.25,.03,.40),(s*.28,.12,1),[(-.17,.02),(-.05,-.05),(.04,.06),(.17,-.01)] if s>0 else [(-.16,.10),(-.05,.02),(-.10,-.06),(.02,-.15)],1.,.020,'Chest')
        rc(c+V(s*.205,.225,-.015),(.265,.125,.205),S2,'Chest',5+s,E(4,0,-s*25),tris=190,pw=2.5)                                    # трапеция
        rc(c+V(s*.345,-.115,.045),(.130,.250,.215),S2,'Chest',8+s,E(0,s*20,s*15),tris=190,pw=2.5,taper=-.25)
        m=rc(c+V(s*.190,.070,-.195),(.245,.275,.135),S1 if s<0 else S3,'Chest',11+s,E(6,-s*13,-s*8),tris=230,wear=(.84,.96),pw=2.8,taper=-.12);cut(m,c+V(s*.20,.12,-.33),(-s*.1,.15,-1),SPIN if s>0 else [(-x,y) for x,y in SPIN],.30,.022,'Chest')
        for k in range(3): q=(tr*(1-k/2.6)+t*(k/2.6))+V(s*(.112-.010*k),.045-.022*k,.205-.012*k);rc(q,(.112-.006*k,.076,.082),(S3,S1,S2)[k],'Torso' if k<2 else 'Abdomen',14+k*2+s,E(4*k,s*16,-s*5),tris=130,cuts=8,pw=2.5)
        rc(tr+V(s*.255,-.03,.035),(.120,.235,.195),S2,'Torso',21+s,E(0,s*14,s*12),tris=180,pw=2.5);rc(t+V(s*.20,-.05,.02),(.115,.150,.180),S1,'Abdomen',215+s,E(0,s*10,-s*6),tris=140,pw=2.5);rc(tr+V(s*.130,-.02,-.17),(.155,.235,.110),S4,'Torso',24+s,E(0,-s*8,0),tris=150,pw=2.6)
    for k,(y,z) in enumerate(((.16,-.315),(-.02,-.33),(-.20,-.315))): rc(c+V(0,y,z),(.066,.092,.066),S4,'Chest',235+k,E(24-14*k,0,0),tris=90,pw=2.4)                 # хребет
    # сердце алтаря в бронзовой оправе
    q=c+V(0,-.045,.315);o.append(band(r,(q-V(0,0,.045),q+V(0,0,.040)),(.105,.135),'Chest',18));o.append(gemlet(r,q+V(0,0,.008),(.082,.110,.060),0xFFD870,'Chest',1.,None,120))
    # пояс: бронза, пряжка с завитком, шесть самоцветов; седьмой во лбу
    rc(h0+V(0,.03,-.02),(.365,.135,.275),S2,'Body',30,tris=230,pw=2.7)
    o.append(band(r,(h0+V(0,-.015,-.015),h0+V(0,.100,-.015)),(.392,.300),'Body',24))
    m=plate(r,h0+V(0,.042,.285),(.130,.112,.050),BR2,'Body',31,tris=150,cuts=5,wear=(.90,.98),heat=None,pw=2.6);o.append(m);o+=seam(r,m.f0,spread(h0+V(0,.045,.34),(0,0,1),SPIN,.22),.024,0xFFC24A,'Body',.9,0x4A2A12)
    for i in range(6): q=(-2.9,-1.95,-1.05,1.05,1.95,2.9)[i]*.42;z=V(np.sin(q)*.392,.042,np.cos(q)*.300-.015);o.append(gemlet(r,h0+z,(.050,.054,.050),GEMS[i],'Body',.85))
    # каменная юбка: длинные пластины с заточенным низом, по две в глубину: передние светлее и с бронзовой каймой
    for i,(x,L) in enumerate(((-.245,.40),(-.085,.58),(.085,.55),(.245,.38))):
        for z,sg in((.215,1),(-.205,-1)):
            q=h0+V(x*1.10,-.09,z);Q=E(-sg*6,x*30*sg,x*34);pl=(((.8,-1,0),L*.29),((-.8,-1,0),L*.29));rc(q+V(0,-L*.40,sg*.02),(.082,L*.45,.040),S1 if (i+(sg>0))%2 else S3,'Body',40+i*2+(sg>0),Q,tris=110,cuts=5,taper=-.12,planes=pl,rd=.8)
            if sg>0: o.append(plate(r,q+V(0,-L*.40,sg*.012),(.092,L*.47,.026),BR2,'Body',240+i,Q,tris=80,cuts=2,wear=(.95,.99),taper=-.12,planes=tuple((n,d*1.09) for n,d in pl),rd=.8,heat=None))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        # наплечник: каменный купол, под ним бронзовый кант и нижняя плита; из купола торчат тлеющие шипы
        Q=E(0,0,-s*20);up=Q.apply(V(0,1,0));m=rc(a+V(s*.045,.055,0),(.305,.270,.300),S1 if s>0 else S3,'Shoulder'+sd,50+s,Q,tris=380,cuts=16,wear=(.82,.95),pw=2.35,planes=((-up,.015),));cut(m,a+V(s*.06,.34,.02),Q.apply(V(0,1,.12)),ZIG,.42,.026,'Shoulder'+sd,(0,0,1));cut(m,a+V(s*.07,.15,.33),(s*.1,.35,1),SPIN if s>0 else [(-x,y) for x,y in SPIN],.24,.020,'Shoulder'+sd)
        o.append(band(r,(a+V(s*.045,.055,0)-up*.062,a+V(s*.045,.055,0)+up*.030),(.306,.302),'Shoulder'+sd,22));rc(a+V(s*.100,-.045,0),(.250,.115,.262),S2,'Shoulder'+sd,56+s,E(0,0,-s*32),tris=190,pw=2.5)
        for k in range(3): q=a+V(s*.045,.055,0)+Q.apply(V(s*(-.12+.125*k),.225-.02*k,-.12+.02*k));g=(1.2,1.05,.85)[k];o.append(horn(r,[q-up*.04,q+V(s*.03,.13,-.05)*g,q+V(s*(.09+.03*k),.27,-.14)*g],[.082*g,.056*g,.004],[S4,0x5A3A34,EMB,0xFFD870],'Shoulder'+sd,9,4,.05,.8))
        # плечо, трицепс и локоть
        L=(e-a);yw=E(0,0,-s*90);rc((a+e)/2+V(s*.045,.022,.030),(.140,.185,.135),S1,'UpperArm'+sd,60+s,yw,tris=180,pw=2.4);rc((a+e)/2+V(s*.030,-.030,-.075),(.120,.165,.105),S2,'UpperArm'+sd,63+s,yw,tris=130,pw=2.4)
        rc(e+V(0,.030,-.105),(.105,.105,.085),S3,'LowerArm'+sd,66+s,tris=110,pw=2.3)
        # наруч: глыба, которая расширяется к кулаку; бронза у локтя и запястья, знак сверху
        L=w-e;x=L/np.linalg.norm(L);n_=np.linalg.norm(L);G=R.align_vectors([x,V(0,0,1)],[V(0,1,0),V(0,0,1)])[0];m=rc(e+L*.54,(.165,n_*.47,.160),S1 if s<0 else S3,'LowerArm'+sd,70+s,G,tris=360,cuts=15,wear=(.82,.95),pw=2.9,taper=-.26)
        cut(m,e+L*.55+V(0,.24,0),(0,1,0),SPIN,.42,.026,'LowerArm'+sd,(0,0,1))
        for z in(1,-1): cut(m,e+L*.55+V(0,.0,z*.24),(0,0,z),ZIG,.40,.024,'LowerArm'+sd)
        o+=[band(r,(e+L*.13,e+L*.25),(.142,.142),'LowerArm'+sd,18),band(r,(e+L*.84,e+L*.95),(.196,.204),'LowerArm'+sd,20)]
        for k in range(3): q=e+L*(.32+.20*k)+V(0,.03,-.165);o.append(horn(r,[q,q+V(-s*.02,.03,-.12),q+V(-s*.12,.07,-.24)],[.060,.042,.003],[S4,0x5A3A34,EMB,0xFFD870],'LowerArm'+sd,8,3,.05,.8))
        # кулак одним телом: ладонь, четыре пальца из двух фаланг и большой палец
        P=[pebble(w+V(s*.170,.005,0),(.185,.178,.225),80+s,None,3.1,9,(.86,.96),.02)]
        for k in range(4): z=-.174+.116*k;P+=[pebble(w+V(s*.372,.022,z),(.100,.112,.057),83+k*2+s,E(0,0,-s*10),3.4,4,(.92,.99),.010),pebble(w+V(s*.350,-.145,z),(.092,.078,.054),92+k*2+s,E(0,0,s*16),3.2,4,(.92,.99),.010)]
        P+=[pebble(w+V(s*.20,-.080,.238),(.135,.076,.066),101+s,E(0,-s*26,0),2.8,5,(.86,.96),.012),pebble(w+V(s*.305,-.130,.208),(.078,.064,.060),103+s,E(0,-s*50,0),2.7,5,(.88,.97),.012)]
        m=body(r,P,w+V(s*.24,-.02,.02),(.36,.28,.34),S3 if s>0 else S1,'Wrist'+sd,80+s,760,.005,.0165,heat=None);o.append(m)
        for k in range(4): z=-.174+.116*k;q=w+V(s*.395,.100,z);o.append(horn(r,[q-V(s*.02,.03,0),q+V(s*.045,.035,0),q+V(s*.085,.030,0)],[.036,.026,.003],[S4,0x5A3A34,EMB],'Wrist'+sd,6,2,.0,.6))        # костяшки
        # нога: бедро двумя глыбами, острый наколенник в бронзе, голень с поножем, ступня одним телом
        rc((u+l)/2+V(s*.045,.050,.050),(.185,.275,.165),S1,'UpperLeg'+sd,104+s,E(-5,s*14,s*4),tris=230,taper=-.30,pw=2.6);rc((u+l)/2+V(s*.020,.045,-.080),(.170,.260,.130),S2,'UpperLeg'+sd,107+s,E(4,0,s*2),tris=160,taper=-.26,pw=2.6)
        kn=l+V(0,.040,.125);Qk=E(-8,0,0);pl=(((.75,-1,0),.128),((-.75,-1,0),.128),((1,.9,0),.150),((-1,.9,0),.150));rc(kn,(.128,.165,.062),S3,'LowerLeg'+sd,110+s,Qk,tris=150,cuts=3,wear=(.9,.98),planes=pl,rd=.7);o.append(horn(r,[kn+V(0,.11,.02),kn+V(0,.19,.075),kn+V(0,.30,.090)],[.050,.036,.003],[S4,0x5A3A34,EMB,0xFFD870],'LowerLeg'+sd,8,3,.04,.7))     # наколенник щитком, из него рог
        m=rc((l+f)/2+V(s*.01,-.010,.045),(.172,.265,.156),S1 if s<0 else S3,'LowerLeg'+sd,113+s,E(4,0,0),tris=250,taper=-.28,pw=2.9,wear=(.82,.95));cut(m,(l+f)/2+V(s*.01,-.01,.24),(0,0,1),[(0,.30),(-.09,.10),(.0,.02),(.09,.10),(0,.30)],.60,.022,'LowerLeg'+sd)
        rc((l+f)/2+V(0,.02,-.075),(.150,.225,.125),S2,'LowerLeg'+sd,116+s,tris=150,taper=-.30,pw=2.6);o.append(band(r,(f+V(0,.070,.01),f+V(0,.150,.01)),(.172,.192),'LowerLeg'+sd,18))
        P=[pebble(f+V(0,.055,.050),(.190,.125,.262),119+s,None,2.9,8,(.86,.96),.02,0,(((0,1,.42),.112),))]+[pebble(f+V(k*.118,.026,.330),(.066,.072,.110),122+k+s*3,E(9,k*8,0),2.8,5,(.88,.97),.012) for k in(-1,0,1)];o.append(body(r,P,f+V(0,.05,.10),(.25,.19,.39),S1,'Foot'+sd,119+s,320,.012,.020,heat=None))
        for k in(-1,0,1): q=f+V(k*.122,.030,.420);o.append(horn(r,[q-V(0,0,.03),q+V(k*.004,.0,.035),q+V(k*.006,-.028,.070)],[.034,.026,.003],[S4,0x5A3A34,0xC8A078],'Foot'+sd,6,2,.0))
    # ---------- голова ----------
    q=lambda x,y,z:h+KH*V(x,y,z);K3=lambda x:tuple(KH*i for i in x)
    B=lambda c,hh,rot=None,rd=.02,k=.012,sub=False:box(q(*c),K3(hh),0,'Head',rot,rd=KH*rd,k=KH*k,sub=sub)
    hd=[B((0,.055,-.005),(.150,.150,.150),None,.075,.04),B((0,.165,-.02),(.124,.072,.134),None,.062,.045),B((0,.135,.130),(.082,.078,.036),E(-8,0,0),.018,.014)]
    hd+=[B((0,.000,.172),(.029,.066,.040),E(-13,0,0),.015,.012),B((0,-.043,.194),(.045,.024,.032),None,.015,.010),B((0,-.080,.140),(.100,.021,.056),None,.013,.010)]
    for s in(-1,1): hd+=[B((s*.090,.083,.142),(.090,.031,.056),E(6,s*16,s*19),.018,.010),B((s*.117,-.033,.110),(.046,.050,.062),E(0,s*24,-s*10),.022,.014),B((s*.150,-.020,.0),(.035,.118,.080),E(0,s*8,s*3),.024,.02),B((s*.182,.025,-.015),(.022,.060,.046),E(0,s*10,s*6),.016,.008),cone(q(s*.120,.140,.0),q(s*.185,.150,.005),KH*.080,KH*.068,0,'Head',k=KH*.016)]
    for s in(-1,1): hd+=[ell(q(s*.078,.028,.178),K3((.058,.034,.050)),0,'Head',E(0,s*14,s*9),k=KH*.010,sub=True)]
    hd+=[ell(q(0,.142,.180),K3((.050,.050,.032)),0,'Head',k=KH*.006,sub=True)];hf=flatl(hd);fh=lambda p:blend(evalp(hf,p),hf)
    o.append(skin(r,fh,q(-.25,-.17,-.20),q(.25,.27,.28),.0185,1000,shades(S1),'Head',7,heat=0xFF5A14,mott=.22,edge=.75));o+=seam(r,fh,spread(q(-.075,.17,.2),(-.2,.3,1),[(-.02,.09),(.01,.03),(-.03,-.02)],1.),.018,EMB,'Head')
    o+=seam(r,fh,spread(q(0,.14,-.2),(0,.1,-1),[(-.09,.13),(-.02,.05),(-.06,-.02),(.03,-.09),(.0,-.17)],1.),.024,EMB,'Head')
    for s in(-1,1): o.append(gemlet(r,q(s*.079,.026,.131),K3((.046,.026,.022)),0xFF7A14,'Head',1.,E(0,s*15,s*13)));o.append(gemlet(r,q(s*.074,.025,.150),K3((.013,.016,.011)),0xFFF0B0,'Head',1.,E(0,s*15,s*13),40))
    g=q(0,.142,.158);o.append(band(r,(g,g+KH*V(0,0,.034)),(KH*.060,KH*.060),'Head'));o.append(gemlet(r,g+KH*V(0,0,.020),K3((.045,.045,.034)),0xC46CFF,'Head',.9))
    for s in(-1,1):
        o.append(horn(r,[q(s*.150,.145,.0),q(s*.25,.165,.01),q(s*.335,.265,.03),q(s*.340,.40,.075),q(s*.270,.515,.135)],[KH*x for x in(.072,.066,.052,.032,.003)],[S4,S4,0x5A3A34,EMB,0xFFE08A],'Head',12,8,.06,.9));o.append(band(r,(q(s*.180,.149,.0),q(s*.218,.156,.004)),(KH*.080,KH*.080),'Head'))
        for x,z,L,w in((.030,.176,.036,.013),(.066,.162,.066,.018),(.098,.128,.038,.013)): o.append(horn(r,[q(s*x,-.086,z),q(s*x*1.04,-.086-L*.6,z+.008),q(s*x*1.02,-.086-L,z+.002)],[KH*w,KH*w*.75,.002],[0xC8B08A,0xF2E6C8,0xFFF8E6],'Head',8,2,.0))
        for x,z,L,w in((.050,.160,.042,.014),(.092,.140,.094,.022)): o.append(horn(r,[q(s*x,-.142,z),q(s*x*1.12,-.142+L*.6,z+.014),q(s*x*1.10,-.142+L,z+.006)],[KH*w,KH*w*.75,.002],[0xC8B08A,0xF2E6C8,0xFFF8E6],'Maw',8,2,.0))
    # челюсть своя: в рёве за ней видно лаву
    J=lambda c,hh,rot=None,rd=.02,k=.012:box(q(*c),K3(hh),0,'Maw',rot,rd=KH*rd,k=KH*k);jd=[J((0,-.150,.095),(.100,.036,.082),None,.022,.016),J((0,-.186,.122),(.058,.040,.052),E(-8,0,0),.022,.016)]+[J((s*.108,-.122,.035),(.033,.046,.105),E(6,s*12,-s*10),.02,.016) for s in(-1,1)];jf=flatl(jd)
    o.append(skin(r,lambda p:blend(evalp(jf,p),jf),q(-.19,-.26,-.12),q(.19,-.04,.24),.0175,330,shades(S2),'Maw',8,heat=0xFF5A14,mott=.2))
    o.append(gemlet(r,q(0,-.118,.075),K3((.082,.020,.082)),0xFF7A22,'Maw',1.,None,60));o.append(gemlet(r,q(0,-.075,.060),K3((.092,.050,.080)),0xFF5A14,'Head',1.,None,80))
    # борода: каменные пряди, между ними огонь
    for i in range(-2,3): L=(.235,.190,.125)[abs(i)];b=q(i*.050,-.165+.014*abs(i),.126-.012*abs(i));o.append(plate(r,b+KH*V(i*.008,-L*.48,.020),(KH*.027,KH*L*.56,KH*.030),(S3,S1,S2)[abs(i)],'Maw',170+i,E(-9,0,i*4.5),tris=90,cuts=5,rd=.7,wear=(.84,.96),taper=-.45,heat=None))
    for i in range(6): x=(i-2.5)*.046;o.append(tongue(r,q(x,-.150+.10*abs(x),.118),V(x*2.8,-1,.46),.36-.055*abs(i-2.5),.046,'Maw',FIRE,.14,None,6,.95,.62))
    # грива: три ряда языков от темени к лопаткам
    rng=np.random.default_rng(12)
    for n,y,z,dy,dz,L,w,sp in((7,.195,-.03,1.,-.45,.46,.066,1.5),(8,.10,-.115,.55,-.85,.50,.070,2.0),(7,-.02,-.130,.10,-1.,.42,.062,2.3)):
        for i in range(n): j=i-(n-1)/2;x=j*.046;o.append(tongue(r,q(x,y-abs(x)*.55,z+abs(x)*.25),V(x*sp*2,dy,dz),L*(1-.10*abs(j))*rng.uniform(.82,1.12),w*rng.uniform(.85,1.1),'Head',FIRE,.16*rng.choice((-1,1)),None,6,.95,.60))
    for i,(x,y,z) in enumerate(((0,.29,-.20),(-.13,.27,-.21),(.13,.27,-.21),(0,.10,-.33))): o.append(tongue(r,c+V(x,y,z),V(x*1.6,.80,-1),.40-.05*i,.070,'Chest',FIRE,.18,V(0,1,0) if i==9 else None,6,.95,.6))
    cp=cape(H,0x9C2A22,0xE8641E,0x4A1614,top=1.40,bot=.30,w0=.27,w1=.44,jag=.20,seed=21,rows=10,cols=12,z0=-.235,z1=-.40,wrap=.05,sign='flame',sc=(0xFFC04A,0xFFF0B0),sy=.46,sk=.19);reshape(H,r.base,cp);cp.w=np.pad(cp.w,((0,0),(0,len(r.names)-cp.w.shape[1])));o.append(cp)
    return r,M.join(clear(r,core,fc,o)),3.45,springs2()
def clear(r,core,fc,o):
    """чего никогда не видно: изнанка плит внутри лавы и лава под плитами на той же кости"""
    keep=np.ones(len(core.f),bool);b=core.w.argmax(1);out=[core]
    def drop(m,k):
        for n in('f','fc','em','nn','cc'):
            q=getattr(m,n,None)
            if q is not None and np.ndim(q): setattr(m,n,np.asarray(q)[k])
    for m in o:
        f=getattr(m,'f0',None)
        if f is not None:
            i=m.w[0].argmax();keep&=~(((f(core.v)<-.012)&(b==i))[core.f].all(1));drop(m,~((fc(m.v)<-.018)[m.f].all(1)))
        out.append(m)
    drop(core,keep);return out
def gemlet(r,c,R_,col,bone,em,rot=None,tris=70):
    """гладкий светящийся камень: кабошон, глаз, сердце"""
    c=V(*c);R_=V(*R_);Q=(rot if rot is not None else E(0,0,0));t=trimesh.creation.icosphere(subdivisions=1 if tris<100 else 2);n=t.vertices/R_;n/=np.linalg.norm(n,axis=1)[:,None];v=Q.apply(t.vertices*R_)+c;m=solid(r,v,t.faces,col,bone,em,80);N=Q.apply(n);m.nn=N[t.faces];C=hexc(col);w=np.clip(.55+.45*N[:,1]+.35*N[:,2],0,1)[:,None];m.cc=(np.clip(C*(.72+.45*w)+.30*w**3,0,1))[t.faces];m.fc=m.cc.mean(1);return m
