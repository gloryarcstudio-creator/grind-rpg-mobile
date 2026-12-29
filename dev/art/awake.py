"""Живой Титан: та же статуя, что спит у первого костра (monolith.idol), только проснулась. Тёсаные плиты лежат на лавовом нутре, в щелях жар,
во лбу седьмой самоцвет, борода из каменных прядей и огня, бронза на рогах, наплечниках и наручах. Кости и движения прежние (hum, titans.py).
Зовёт его titan.py titan."""
from titan import *
from hewn import shades,plate,body,seam,spread,horn,skin,hew,pebble,join,slope,noise,smax
from gaunt import tongue
from sculpt import ell,cone,box,blend,evalp,flatl
S1,S2,S3,S4=0x6C6878,0x585563,0x7E7A89,0x3E3B46;BR,BR2,BR3=0x9A6424,0xD69A3C,0xFFD680;FIRE=(0xC22A14,0xFF6A1C,0xFFB23A,0xFFF0A8);EMB=0xFF8A2A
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
    def rc(*a,**k): m=plate(r,*a,**k);o.append(m);return m
    def cut(m,at,face,L,k,w,bone,up=(0,1,0),col=EMB): o.extend(seam(r,m.f0,spread(at,face,L,k,up),w,col,bone))
    c,t,h0=p('Chest'),p('Abdomen'),p('Body')
    ps=[ell(c+V(0,-.02,.0),(.42,.29,.26),LAVA,'Chest',k=.08),ell(p('Torso')+V(0,.0,.02),(.31,.26,.22),LAVA,'Torso',k=.08),ell(t+V(0,-.02,.02),(.26,.20,.20),LAVA,'Abdomen',k=.08),ell(h0+V(0,.06,.0),(.32,.17,.22),LAVA,'Body',k=.08),ell(p('Neck')+V(0,.03,.02),(.15,.16,.15),LAVA,'Neck',k=.06)]
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        ps+=[ell(a,(.19,.18,.18),LAVA,'Shoulder'+sd,k=.06),cone(a,e,.135,.115,LAVA,'UpperArm'+sd,k=.05),cone(e,w,.115,.12,LAVA,'LowerArm'+sd,k=.05),cone(u+V(0,.04,0),l,.165,.125,LAVA,'UpperLeg'+sd,k=.05),cone(l,f+V(0,.08,0),.13,.115,LAVA,'LowerLeg'+sd,k=.05)]
    core=lava(r,ps);tr=p('Torso');fl=flatl(ps);fc=lambda p:blend(evalp(fl,p),fl)
    # ---------- корпус ----------
    for s in(-1,1):
        m=rc(c+V(s*.232,.035,.205),(.222,.195,.150),S1 if s>0 else S3,'Chest',2+s,E(-8,s*16,-s*7),tris=190,cuts=9,wear=(.84,.96));cut(m,c+V(s*.25,.03,.36),(s*.28,.12,1),[(-.17,.02),(-.05,-.05),(.04,.06),(.17,-.01)] if s>0 else [(-.16,.10),(-.05,.02),(-.10,-.06),(.02,-.15)],1.,.020,'Chest')
        rc(c+V(s*.25,.205,.06),(.235,.115,.235),S2,'Chest',5+s,E(0,0,-s*9),tris=170)                                    # трапеция
        rc(c+V(s*.37,-.10,.06),(.125,.195,.215),S2,'Chest',8+s,E(0,s*24,s*8),tris=140)
        m=rc(c+V(s*.180,.09,-.205),(.225,.265,.120),S1 if s<0 else S3,'Chest',11+s,E(6,-s*10,-s*4),tris=180,wear=(.84,.96));cut(m,c+V(s*.20,.12,-.33),(-s*.1,.15,-1),SPIN if s>0 else [(-x,y) for x,y in SPIN],.30,.022,'Chest')
        for k in range(3): q=(tr*(1-k/2.6)+t*(k/2.6))+V(s*(.122-.008*k),.03-.02*k,.20-.012*k);rc(q,(.110,.072,.075),(S3,S1,S2)[k],'Torso' if k<2 else 'Abdomen',14+k*2+s,E(4*k,s*13,-s*3),tris=110,rd=.55,cuts=6)
        rc(tr+V(s*.27,-.05,.03),(.115,.215,.195),S2,'Torso',21+s,E(0,s*10,s*6),tris=140);rc(t+V(s*.21,-.05,.02),(.10,.125,.175),S1,'Abdomen',215+s,tris=110);rc(tr+V(s*.135,-.02,-.19),(.150,.215,.09),S4,'Torso',24+s,E(0,-s*5,0),tris=130)
    for k,(y,z) in enumerate(((.16,-.315),(-.02,-.33),(-.20,-.315))): rc(c+V(0,y,z),(.062,.080,.060),S4,'Chest',235+k,E(24-14*k,0,0),tris=80,rd=.5)                 # хребет
    # сердце алтаря в бронзовой оправе
    q=c+V(0,-.045,.315);o.append(band(r,(q-V(0,0,.045),q+V(0,0,.035)),(.098,.128),'Chest'));o.append(gemlet(r,q+V(0,0,.005),(.078,.105,.055),0xFFD870,'Chest',1.,None,120))
    # пояс: бронза, пряжка с завитком, шесть самоцветов; седьмой во лбу
    rc(h0+V(0,.03,-.02),(.355,.115,.265),S2,'Body',30,tris=200,rd=.5)
    o.append(band(r,(h0+V(0,-.005,-.015),h0+V(0,.095,-.015)),(.385,.290),'Body',20))
    m=plate(r,h0+V(0,.045,.275),(.115,.105,.040),BR2,'Body',31,tris=120,rd=.6,cuts=5,wear=(.90,.98),heat=None);o.append(m);o+=seam(r,m.f0,spread(h0+V(0,.045,.32),(0,0,1),SPIN,.22),.024,0xFFC24A,'Body',.9,0x4A2A12)
    for i in range(6): q=(-2.9,-1.95,-1.05,1.05,1.95,2.9)[i]*.42;z=V(np.sin(q)*.385,.045,np.cos(q)*.290-.015);o.append(gemlet(r,h0+z,(.046,.050,.046),GEMS[i],'Body',.85))
    # каменная юбка: длинные пластины с заточенным низом
    for i,(x,L) in enumerate(((-.235,.40),(-.08,.56),(.08,.53),(.235,.38))):
        for z,sg in((.205,1),(-.205,-1)): q=h0+V(x*1.12,-.09,z);rc(q+V(0,-L*.40,sg*.02),(.078,L*.44,.036),S1 if (i+(sg>0))%2 else S3,'Body',40+i*2+(sg>0),E(-sg*5,0,x*30),tris=90,cuts=4,taper=-.12,planes=(((.8,-1,0),L*.30),((-.8,-1,0),L*.30)))
    for sd,s in(('.L',1),('.R',-1)):
        a,e,w=p('UpperArm'+sd),p('LowerArm'+sd),p('Wrist'+sd);u,l,f=p('UpperLeg'+sd),p('LowerLeg'+sd),p('Foot'+sd)
        # наплечник: верхняя плита, бронзовый кант, нижняя плита; из верхней торчат тлеющие шипы
        Q=E(0,0,-s*17);m=rc(a+V(s*.035,.135,0),(.285,.150,.275),S1 if s>0 else S3,'Shoulder'+sd,50+s,Q,tris=230,cuts=12,wear=(.80,.94),taper=.20,rd=.36,k=.07);cut(m,a+V(s*.06,.30,-.03),Q.apply(V(0,1,-.12)),ZIG,.42,.026,'Shoulder'+sd,(0,0,1));cut(m,a+V(s*.06,.14,.29),(s*.1,.25,1),SPIN if s>0 else [(-x,y) for x,y in SPIN],.24,.020,'Shoulder'+sd)
        o.append(plate(r,a+V(s*.040,-.005,0),(.288,.036,.283),BR2,'Shoulder'+sd,53+s,E(0,0,-s*17),tris=130,cuts=5,wear=(.90,.98),rd=.8,heat=0xFF9A40));rc(a+V(s*.115,-.065,0),(.225,.085,.245),S2,'Shoulder'+sd,56+s,E(0,0,-s*27),tris=150)
        for k in range(3): q=a+Q.apply(V(s*(-.13+.135*k),.13,-.16+.02*k));o.append(horn(r,[q,q+V(s*.03,.12,-.05),q+V(s*(.09+.03*k),.24-.02*k,-.13)],[.064,.046,.004],[S4,S4,EMB,0xFFD870],'Shoulder'+sd,8,3,.05,.8))
        # плечо и локоть
        rc((a+e)/2+V(s*.035,.040,0),(.150,.110,.150),S2,'UpperArm'+sd,60+s,tris=140);rc((a+e)/2+V(s*.025,-.085,.0),(.140,.062,.125),S1,'UpperArm'+sd,63+s,tris=100)
        rc(e+V(0,.035,-.105),(.100,.092,.070),S3,'LowerArm'+sd,66+s,tris=90,rd=.7,cuts=5)
        # наруч: одна большая плита, бронза у локтя и запястья, знак сверху
        L=w-e;x=L/np.linalg.norm(L);n_=np.linalg.norm(L);yw=np.degrees(np.arctan2(-L[2],L[0]))+(180 if s<0 else 0);m=rc(e+L*.55,(n_*.36,.182,.175),S1 if s<0 else S3,'LowerArm'+sd,70+s,E(0,yw,0),tris=260,cuts=12,wear=(.78,.93),rd=.45,k=.07)
        cut(m,e+L*.55+V(0,.2,0),(0,1,0),SPIN,.42,.026,'LowerArm'+sd,(0,0,1))
        for z in(1,-1): cut(m,e+L*.55+V(0,.0,z*.2),(0,0,z),ZIG,.40,.024,'LowerArm'+sd)
        o+=[band(r,(e+L*.13,e+L*.23),(.180,.185),'LowerArm'+sd),band(r,(e+L*.86,e+L*.95),(.168,.176),'LowerArm'+sd)]
        for k in range(3): q=e+L*(.34+.21*k)+V(0,.02,-.150);o.append(horn(r,[q,q+V(-s*.02,.02,-.10),q+V(-s*.10,.05,-.20)],[.050,.036,.003],[S4,EMB,0xFFD870],'LowerArm'+sd,8,3,.05,.8))
        # кулак одним телом: ладонь, четыре пальца из двух фаланг и большой палец
        P=[hew(w+V(s*.185,.0,0),(.175,.165,.215),80+s,None,7,.06,(.84,.95))]
        for k in range(4): z=-.163+.109*k;P+=[hew(w+V(s*.372,.015,z),(.085,.095,.050),83+k*2+s,E(0,0,-s*8),4,.034,(.88,.97)),hew(w+V(s*.350,-.135,z),(.078,.060,.047),92+k*2+s,E(0,0,s*14),4,.030,(.88,.97))]
        P+=[hew(w+V(s*.20,-.085,.232),(.120,.062,.056),101+s,E(0,-s*26,0),4,.035,(.86,.96)),hew(w+V(s*.300,-.130,.200),(.062,.052,.050),103+s,E(0,-s*50,0),4,.030,(.88,.97))]
        m=body(r,P,w+V(s*.24,-.02,.02),(.34,.27,.33),S3 if s>0 else S1,'Wrist'+sd,80+s,470,.010,.0185,heat=None);o.append(m)
        # нога: бедро из двух плит, наколенник, голень с поножем, ступня одним телом
        rc((u+l)/2+V(s*.045,.06,.055),(.170,.250,.130),S1,'UpperLeg'+sd,104+s,E(-5,s*14,s*3),tris=170,taper=-.22,rd=.5,wear=(.76,.92));rc((u+l)/2+V(s*.015,.05,-.095),(.170,.240,.100),S2,'UpperLeg'+sd,107+s,tris=130,taper=-.18,rd=.5,wear=(.76,.92))
        rc(l+V(0,.035,.115),(.108,.108,.080),S3,'LowerLeg'+sd,110+s,tris=110,rd=.7,cuts=5)
        m=rc((l+f)/2+V(s*.01,-.015,.050),(.168,.240,.130),S1 if s<0 else S3,'LowerLeg'+sd,113+s,E(4,0,0),tris=190,taper=-.26,rd=.45,wear=(.80,.94));cut(m,(l+f)/2+V(s*.01,-.01,.2),(0,0,1),[(0,.30),(-.09,.10),(.0,.02),(.09,.10),(0,.30)],.60,.022,'LowerLeg'+sd)
        rc((l+f)/2+V(0,-.0,-.085),(.158,.225,.100),S2,'LowerLeg'+sd,116+s,tris=120,taper=-.24,rd=.5,wear=(.78,.92));o.append(band(r,(f+V(0,.075,.01),f+V(0,.145,.01)),(.165,.185),'LowerLeg'+sd))
        P=[hew(f+V(0,.060,.055),(.170,.100,.235),119+s,None,6,.05,(.86,.96),planes=(((0,1,.42),.108),))]+[hew(f+V(k*.112,.022,.335),(.055,.062,.095),122+k+s*3,E(9,k*8,0),4,.034,(.88,.97)) for k in(-1,0,1)];o.append(body(r,P,f+V(0,.05,.10),(.24,.18,.37),S1,'Foot'+sd,119+s,280,.012,.020,heat=None))
    # ---------- голова ----------
    q=lambda x,y,z:h+KH*V(x,y,z);K3=lambda x:tuple(KH*i for i in x)
    B=lambda c,hh,rot=None,rd=.02,k=.012,sub=False:box(q(*c),K3(hh),0,'Head',rot,rd=KH*rd,k=KH*k,sub=sub)
    hd=[B((0,.055,-.005),(.150,.150,.150),None,.055,.03),B((0,.165,-.02),(.122,.068,.132),None,.045,.03),B((0,.135,.130),(.082,.078,.036),E(-8,0,0),.018,.014)]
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
