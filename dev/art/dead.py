"""Жители старого погоста: скелет, костяной лучник, страж склепа, костяной чародей, плакальщица, мясник, некромант Морок
и героиня Мара с косой. dead.py [имена] собирает только нужных."""
import tailor as TL,os,sys,garb,brawn,gaunt,coifs,hats,backs
from concurrent.futures import ProcessPoolExecutor
from cult import *
from fiend import *
from monsters import springs2
from dress import robe
BN=0xE9DCC0;BN2=0xC2AF8E;BN3=0x9C8A6E;PIT=0x2A2420;GL=0x7CFF8E;GL2=0x3FE07A;PALE=0xD8FFE4
RUST1=0x8A6250;RUST2=0x5E4440;OLD=0x6E6A72;OLD2=0x4A4852
def glow(m,k=1.): m.em[:]=k;return m
def skull(r,h,k=1.,eye=GL,jaw=1.,cell=.0135,tris=560,col=BN):
    """череп: лоб, скулы, глазницы с огнём, зубы. Если у скелета есть кость Maw, нижняя челюсть висит на ней и клацает"""
    e=lambda x,y,z:h+V(x,y,z)*k;j=-.012*jaw;J='Maw' if 'Maw' in r.names else 'Head'
    ps=[ell(e(0,.040,-.012),(.122*k,.118*k,.134*k),col,'Head',k=.03),ell(e(0,-.030,.062),(.092*k,.060*k,.074*k),col,'Head',k=.03),ell(e(0,.040,.108),(.098*k,.026*k,.032*k),BN2,'Head',k=.02)]
    ps+=[ell(e(s*.078,-.026,.076),(.034*k,.022*k,.036*k),BN2,'Head',k=.015) for s in(-1,1)]
    ps+=[ell(e(s*.047,.010,.134),(.034*k,.032*k,.040*k),PIT,'Head',k=.006,sub=True) for s in(-1,1)]+[ell(e(0,-.040,.140),(.014*k,.022*k,.024*k),PIT,'Head',k=.004,sub=True)]
    o=[sculpt(r,ps,cell*k,tris,crease=34)]
    o.append(sculpt(r,[ell(e(0,-.114+j,.070),(.068*k,.024*k,.056*k),BN2,J,k=.02),ell(e(0,-.118+j,.112),(.030*k,.024*k,.022*k),BN2,J,k=.015)]+[cone(e(s*.064,-.108+j,.050),e(s*.092,-.040,.010),.019*k,.016*k,BN2,J,k=.015) for s in(-1,1)],.016*k,240))
    o.append(rod(r,[e(np.sin(a)*.060,-.080+j*.5,.066+np.cos(a)*.052) for a in np.linspace(-1.1,1.1,7)],[.014*k]*7,PIT,'Head',4))
    for a in np.linspace(-.80,.80,5): o.append(rod(r,[e(np.sin(a)*.060,-.104+j,.068+np.cos(a)*.054),e(np.sin(a)*.060,-.078+j,.068+np.cos(a)*.054)],[.011*k,.007*k],0xF1E6C8,J,4))
    for a in np.linspace(-.95,.95,6): o.append(rod(r,[e(np.sin(a)*.064,-.062,.068+np.cos(a)*.056),e(np.sin(a)*.064,-.092,.068+np.cos(a)*.056)],[.011*k,.008*k],0xFBF3DE,'Head',4))
    for s in(-1,1): o.append(glow(rock(r,e(s*.047,.010,.120),(.017*k,.017*k,.014*k),eye,'Head',3,j=.04,sub=0)))
    return o
def arm(r,sd,s,k=1.,col=BN):
    """рука скелета: плечевая, две кости предплечья, кисть, сжатая на рукояти"""
    p=lambda n:r.pos[r.i(n+sd)];a,e,w=p('UpperArm'),p('LowerArm'),p('Wrist');d=(e-a);f=(w-e);up=V(0,.021,0)*k;b2='LowerArm'+sd
    o=[rod(r,[a-d*.06,a+d*.05,a+d*.35,a+d*.72,a+d*.94,a+d*1.02],[.026*k,.052*k,.029*k,.027*k,.044*k,.020*k],[col,col,BN2,col],'UpperArm'+sd,6,crease=40)]
    o+=[rod(r,[e+f*.02+q,e+f*.16+q,e+f*.85+q,e+f*1.0+q*.7],[.026*k,.022*k,.020*k,.026*k],[col,BN2 if i else col,col],b2,5,crease=40) for i,q in enumerate((up,-up))]
    g=w+V(s*.062,-.006,.004)*k;ps=[ell(g,(.056*k,.026*k,.046*k),col,'Wrist'+sd,k=.02),ell(w,(.030*k,.030*k,.030*k),BN2,'Wrist'+sd,k=.02)]
    for i in range(4):
        z=(-.042+.027*i)*k;q=w+V(s*.100*k,-.004*k,z);ps+=[cone(q,q+V(s*.040,-.012,0)*k,.0135*k,.0125*k,col,'Wrist'+sd,k=.006),cone(q+V(s*.040,-.012,0)*k,q+V(s*.034,-.048,0)*k,.0125*k,.010*k,BN2,'Wrist'+sd,k=.006)]
    q=w+V(s*.050*k,-.022*k,.040*k);ps.append(cone(q,q+V(s*.050,-.026,-.004)*k,.014*k,.010*k,col,'Wrist'+sd,k=.008));o.append(sculpt(r,ps,.0145*k,230));return o
def leg(r,sd,s,k=1.,col=BN):
    p=lambda n:r.pos[r.i(n+sd)];u,l,f=p('UpperLeg'),p('LowerLeg'),p('Foot');d=l-u;q=f-l
    o=[rod(r,[u-d*.04,u+d*.05,u+d*.40,u+d*.78,u+d*.95,u+d*1.02],[.026*k,.056*k,.034*k,.031*k,.052*k,.024*k],[col,col,BN2,col],'UpperLeg'+sd,6,crease=40)]
    o+=[rod(r,[l+q*.0,l+q*.10,l+q*.45,l+q*.96],[.030*k,.046*k,.026*k,.032*k],[col,BN2,col],'LowerLeg'+sd,6,crease=40),rod(r,[l+q*.10+V(s*.034,0,-.012)*k,l+q*.90+V(s*.026,0,-.008)*k],[.014*k,.015*k],BN2,'LowerLeg'+sd,4)]
    y0=max(.035*k,0);ps=[ell(V(f[0],y0+.012,f[2]+.010),(.040*k,.036*k,.054*k),col,'Foot'+sd,k=.02)]+[cone(V(f[0]+x*k*.5,y0+.012,f[2]+.035*k),V(f[0]+x*k,y0-.012,f[2]+.150*k),.018*k,.014*k,col if i%2 else BN2,'Foot'+sd,k=.008) for i,x in enumerate((-.030,0,.030))]
    o.append(sculpt(r,ps,.0155*k,170));return o
def trunk(r,k=1.,col=BN,ribs=5):
    """позвоночник, рёбра, грудина, ключицы, таз"""
    p=lambda n:r.pos[r.i(n)];h,t,c,n=p('Hips'),p('Torso'),p('Chest'),p('Neck');o=[];Y=lambda y:y
    lo=h[1]-.02;hi=n[1]+.05;m=11
    for i in range(m):
        y=lo+(hi-lo)*i/(m-1);b='Hips' if y<t[1]-.10 else 'Torso' if y<c[1]-.02 else 'Chest' if y<n[1]-.03 else 'Neck';z=np.interp(y,[h[1],t[1],c[1],n[1]],[h[2]-.02,t[2]-.030,c[2]-.050,n[2]-.01])
        o.append(rock(r,V(0,y,z),(.043*k,.030*k,.042*k),col if i%2 else BN2,b,80+i,j=.06,sub=0))
    o.append(sculpt(r,[ell(h+V(s*.074*k,.012,-.012),(.066*k,.058*k,.052*k),col,'Hips',EU(0,0,-s*24),k=.02) for s in(-1,1)]+[ell(h+V(0,-.028,.034),(.052*k,.028*k,.030*k),BN2,'Hips',k=.02),ell(h+V(0,.0,-.040),(.050*k,.062*k,.030*k),BN2,'Hips',k=.02)],.021*k,260))
    top=c[1]+.105*k
    for i in range(ribs):
        y=top-.066*k*i;rx=(.120,.150,.162,.158,.140)[i]*k;rz=(.090,.112,.124,.122,.108)[i]*k;cz=c[2]-.002;b='Chest' if y>c[1]-.10 else 'Torso';full=i<4
        for s in(-1,1):
            a=np.linspace(np.pi*.98,.26 if full else .85,7);pts=[V(s*np.sin(q)*rx,y+.020*k*np.cos(q)-.020*k*(q<1),cz+np.cos(q)*rz) for q in a];o.append(rod(r,pts,[.016*k,.021*k,.022*k,.022*k,.021*k,.019*k,.014*k],col if i%2 else BN2 if s>0 else col,b,4,crease=50))
    o.append(rod(r,[V(0,top+.020*k,c[2]+.088*k),V(0,top-.10*k,c[2]+.124*k),V(0,top-.225*k,c[2]+.118*k)],[.030*k,.026*k,.012*k],col,'Chest',5,crease=40,sy=.6))
    for sd,s in SDS: a=p('UpperArm'+sd);o.append(rod(r,[V(s*.018*k,top+.022*k,c[2]+.082*k),V(s*.095*k,top+.046*k,c[2]+.050*k),a+V(0,.030*k,.0)],[.018*k,.017*k,.026*k],col,'Shoulder'+sd,5));o.append(sculpt(r,[ell(a+V(-s*.055*k,-.030*k,-.062*k),(.052*k,.074*k,.018*k),BN2,'Shoulder'+sd,EU(0,s*16,0),k=.01)],.018*k,70))
    return o
def bones(r,k=1.,col=BN,arms=True,legs=True):
    o=trunk(r,k,col)
    for sd,s in SDS:
        if arms: o+=arm(r,sd,s,k,col)
        if legs: o+=leg(r,sd,s,k,col)
    return o
def rags(H,col,trim,inner,top=1.02,bot=.60,r0=.128,r1=.215,seed=31,n=14,jag=.10):
    """истлевшая ткань с рваным краем"""
    m=skirt(H,col,trim,top=top,bot=bot,r0=r0,r1=r1,n=n,rows=3,seed=seed,dz=.84,inner=inner,front=0);rng=np.random.default_rng(seed);k=n;y=m.v[:,1];low=np.where(y<bot+.05)[0];d=rng.uniform(-jag,.6*jag,n)
    for i in low: m.v[i,1]+=d[i%n]
    return m
def headc(r,k=1.): return r.pos[r.i('Head')]+V(0,.100*k,.006)
# ---------- рядовые ----------
def skeleton(H,Sr):
    """скелет: ржавый клинок, щербатый круглый щит, наплечник, обрывки туники"""
    H=jaw(H,headc(H),1.06,-.045,.012,False);o=bones(H)+skull(H,headc(H),1.06)+hats.ruin(H,headc(H),1.06)
    o+=[rags(H,0x6E3A38,0x4A2628,0x2E1A1C),belt(H,1.02,.142,0x3A2A22,0xB08A4A,dz=.84),pad(H,'.R',-1,RUST1,RUST2,1.02,0xB08A4A,2),strapx(H,0x4A3426,0xB08A4A,-1)]
    g,z,x,b=hand('.R');q=lambda a,s=0:g+z*a+x*s
    o+=[FG.along(rod(H,[q(.052,-.125),q(.060,-.110),q(.070,-.05),q(.070,.05),q(.060,.110),q(.052,.125)],[.010,.021,.019,.019,.021,.010],OLD2,b,8,crease=60),q(.06,0)-V(0,.02,0),q(.06,0)+V(0,.02,0),[0x34323A,OLD2,0x7A7884]),blade(H,q(.075),z,x,.66,.056,.015,0x8A7264,0xC9B8A2,b,tip=.28)]+[rod(H,[q(-.118+.027*i),q(-.111+.027*i),q(-.098+.027*i),q(-.091+.027*i)],[.0145,.0190,.0190,.0145],(0x3A2A22,0x5E463A)[i%2],b,7,crease=60) for i in range(6)]+[rod(H,[q(-.150),q(-.142),q(-.126),q(-.116)],[.006,.022,.024,.012],OLD2,b,8,crease=80)]
    o+=[rock(H,q(.075+.62*u,.052*s),(.022,.017,.0155),0x5E4440,b,90+i,j=.12,sub=1) for i,(u,s) in enumerate(((.30,1),(.62,-1)))]
    o.append(shield(H,(0x7A5A40,0x6A4A34,0x8A6A48,0x5E4230),OLD2,OLD,.25))
    return H,M.join(flatl(o)),1.92,{}
def bonearcher(H,Sr):
    """костяной лучник: рваный капюшон, плащ, костяной лук"""
    H=jaw(H,headc(H),1.02,-.045,.012,False);o=bones(H)+skull(H,headc(H),1.02);cl=0x92303E;cl2=0x5C1E30;tr=0xE0B060;h=headc(H)
    o.append(sculpt(H,[ell(h+V(0,.030,-.030),(.158,.180,.172),cl,'Head',k=.03),cone(h+V(0,.150,-.090),h+V(0,.175,-.255),.090,.020,cl2,'Head',k=.05),ell(h+V(0,-.155,-.020),(.150,.060,.150),cl2,'Head',k=.03),ell(h+V(0,-.005,.120),(.104,.140,.170),0x180C14,'Head',k=.02,sub=True),ell(h+V(0,-.02,-.01),(.128,.140,.140),0x180C14,'Head',k=.01,sub=True)],.020,760,noise=.003,nf=16))
    o.append(rod(H,[h+V(np.sin(q)*.108,.0+np.cos(q)*.146,.100+.030*np.cos(q*2)*0+.016*abs(np.sin(q))) for q in np.linspace(-2.5,2.5,15)],[.013]*15,tr,'Head',4))
    import hoods;o.append(hoods.stag(H,h,1.))
    o+=[cape(H,cl,cl2,0x241018,top=1.46,bot=.66,w0=.16,w1=.26,jag=.26,wrap=.12,z1=-.22,rows=6,seed=33),rags(H,cl,cl2,0x241018,seed=34),belt(H,1.02,.142,0x3A2A22,0xB08A4A,dz=.84),strapx(H,0x4A3426,0xB08A4A),quiver(H,at=(.03,1.26,-.22),col=0x4A3426,feather=0xF0DCC0),bow(H,BN2,GL2)]
    return H,M.join(flatl(o)),1.92,springs(True)
def bonemage(H,Sr):
    """костяной чародей: длинная ряса, ворот из костей, посох с черепом в зелёном огне"""
    H=jaw(H,headc(H),1.06,-.045,.012,False);o=trunk(H)+skull(H,headc(H),1.06,PALE);cl=0x1F6A58;cl2=0x133F3A;tr=0xD2AE5A
    for sd,s in SDS: o+=arm(H,sd,s);o.append(rod(H,[V(s*.225,1.452,.004),V(s*.33,1.440,.008),V(s*.44,1.425,.016),V(s*.50,1.415,.022)],[.062,.066,.086,.104],[cl,cl,tr],'LowerArm'+sd if False else 'UpperArm'+sd,9,crease=40))
    o+=[skirt(H,cl,tr,top=1.14,bot=.10,r0=.138,r1=.300,n=16,rows=6,seed=35,dz=.86,inner=0x0E2422,front=.05),rags(H,cl2,tr,0x0E2422,top=1.06,bot=.62,r0=.160,r1=.262,seed=36,jag=.14)]
    o.append(cape(H,cl2,tr,0x0C1C1C,top=1.48,bot=.40,w0=.17,w1=.32,jag=.24,seed=37,wrap=.13));h=headc(H)
    for i,a in enumerate(np.linspace(-2.5,2.5,9)): b=V(np.sin(a)*.135,1.470,np.cos(a)*.110-.012);d=V(np.sin(a)*.6,1,np.cos(a)*.4);o.append(rod(H,[b-V(0,.03,0),b+d*.05,b+d*(.16 if abs(a)>1 else .07)],[.022,.018,.002],[BN2,BN],'Chest',4,crease=24))
    o+=hats.ribs(H,h,1.06)
    g,z,x,bn=hand('.R');y=V(0,1,0);q=lambda a,s=0,t=0:g+z*a+x*s+y*t
    o+=[rod(H,[q(-.74),q(-.70),q(-.2,.008),q(.3,-.008),q(.60)],[.010,.022,.019,.021,.024],0x4A3A34,bn,6)]+[rod(H,[q(a-.02),q(a),q(a+.02)],[.022,.029,.022],BN2,bn,6) for a in(-.16,.14,.50)]
    c=q(.72);o.append(sculpt(H,[ell(c,(.066,.070,.078),BN,bn,k=.02),ell(c-z*.055+x*.0,(.044,.050,.040),BN2,bn,k=.02)]+[ell(c+x*.055*0+y*(-.055)+z*.012+x*s*.028,(.021,.030,.021),PIT,bn,k=.004,sub=True) for s in(-1,1)],.0145,240))
    o+=[flame(H,c+z*.03+x*a,z+x*a*3,l,.050,bn,(GL2,GL,PALE),y,.12*a*8) for a,l in((-.030,.24),(.0,.34),(.032,.22))]
    for s in(-1,1): o.append(rod(H,[c-z*.02+x*s*.05,c+x*s*.13+z*.02,c+x*s*.16+z*.13,c+x*s*.10+z*.22],[.020,.018,.012,.002],[BN2,BN],bn,5,crease=24))
    return H,M.join(flatl(o)),1.98,springs(True)
def graveguard(H,Sr):
    """страж склепа: рослый костяк в позеленевших латах, глухой шлем с гребнем, щит-надгробие, булава"""
    r=hum(H,1.12,1.,1.02,1.02,1.14,1.08,1,.02);p=lambda n:r.pos[r.i(n)];A=0xA05A38;A2=0x6E3426;TR=0xE2B65C;o=trunk(r,1.14)
    for sd,s in SDS: o+=arm(r,sd,s,1.12)+leg(r,sd,s,1.14)
    h=headc(r,1.12);r=jaw(r,h,1.14,-.045,.012,False);o+=skull(r,h,1.14)
    n=14;an=np.arange(n)*2*np.pi/n;rg=lambda y,q_,z=0:h+np.c_[np.cos(an)*q_,np.full(n,y),np.sin(an)*q_*1.12+z]
    o+=[loft(r,[rg(.060,.158),rg(.075,.172),rg(.100,.172),rg(.112,.158),rg(.165,.134),rg(.205,.070),rg(.218,.010)],[A2,TR,A2,A,A,A],'Head',cap=False,crease=26)]+[rod(r,[h+V(s*.146,.07,.06),h+V(s*.150,-.03,.066),h+V(s*.120,-.12,.09)],[.034,.036,.012],A,'Head',4,crease=20) for s in(-1,1)]+[rod(r,[h+V(0,.085,.176),h+V(0,.015,.192),h+V(0,-.045,.182)],[.024,.018,.004],TR,'Head',4,crease=20)]
    for i in range(6): u=i/5;q=h+V(0,.205-.075*u*u,.10-.24*u);o.append(rod(r,[q-V(0,.03,0),q+V(0,.075,-.02),q+V(0,.130-.03*u,-.06)],[.026,.022,.004],[0x1F7A6C,0x4FC4A4],'Head',4,crease=16))
    # кираса открыта снизу, видно рёбра; наплечники внахлёст
    c,t=p('Chest'),p('Torso');o.append(sculpt(r,[ell(c+V(0,.045,.010),(.205,.120,.165),A,'Chest',k=.03),ell(c+V(0,-.150,.010),(.30,.120,.26),A2,'Chest',k=.02,sub=True),ell(c+V(0,.150,.03),(.095,.060,.100),A2,'Chest',k=.02,sub=True)],.020,520))
    o.append(rod(r,[c+V(0,.050,.170),c+V(0,.052,.196)],[.050,.036],TR,'Chest',8,crease=20));o.append(glow(rock(r,c+V(0,.052,.200),(.020,.024,.012),GL,'Chest',4,j=.04)))
    for sd,s in SDS:
        a=p('UpperArm'+sd)
        for i,(x,y,q_) in enumerate(((.0,.075,.150),(.062,.030,.134),(.118,-.022,.112))): o.append(sculpt(r,[ell(a+V(s*x,y,.0),(q_,q_*.62,q_*1.08),(A,A2,A)[i],'Shoulder'+sd if i<2 else 'UpperArm'+sd,EU(0,0,-s*(16+9*i)),k=.01),ell(a+V(s*x,y-q_*.62,.0),(q_*1.4,q_*.42,q_*1.5),TR,'Shoulder'+sd,EU(0,0,-s*(16+9*i)),k=.014,sub=True)],.020,170))
        e,w=p('LowerArm'+sd),p('Wrist'+sd);d=w-e;o.append(rod(r,[e+d*.16,e+d*.24,e+d*.78,e+d*.90],[.062,.074,.060,.070],[TR,A,TR],'LowerArm'+sd,8,crease=22));l,f=p('LowerLeg'+sd),p('Foot'+sd);d=f-l;o.append(rod(r,[l-d*.04,l+d*.06,l+d*.62,l+d*.72],[.066,.080,.064,.070],[TR,A,TR],'LowerLeg'+sd,8,crease=22))
    fs=[rags(H,0x3A2A3E,TR,0x1A141E,top=1.03,bot=.56,r0=.152,r1=.246,seed=38,jag=.12),belt(H,1.03,.166,0x2A201C,TR,dz=.86,h=.042)];o+=fit(H,r,flatl(fs))
    # щит-надгробие на левой руке: тёсаный камень с выбитым огоньком
    w=p('LowerArm.L')*.45+p('Wrist.L')*.55;X=V(1,0,0);N=V(0,.94,-.34);Y=np.cross(N,X);cc=w+N*.075;pt=lambda x,y,z_:cc+X*x+Y*y+N*z_
    out=np.array([(-.20,-.34),(-.07,-.35),(.07,-.35),(.20,-.34),(.215,-.20),(.220,-.05),(.222,.10),(.205,.19),(.160,.265),(.09,.320),(.0,.342),(-.09,.320),(-.160,.265),(-.205,.19),(-.222,.10),(-.220,-.05),(-.215,-.20)])*1.
    for z0,z1,k,cl in((-.034,.030,1.,0x767A80),(.026,.050,.84,0x9A9E9E)): sl=loft(r,[np.array([pt(x*k*e,y*k*e,z) for x,y in out]) for z,e in((z0,.95),(z0+.010,1.),(z1-.012,1.),(z1-.004,.975),(z1,.93))],0xFFFFFF,'LowerArm.L',crease=40);h_=((sl.v-cc)@Y+.35)/.70;o.append(FG.grade(sl,h_,[FG.tint(cl,.62),FG.tint(cl,.9),cl,FG.tint(cl,1.16)]))
    for q0,q1 in(((.17,-.33),(.10,-.24)),((.10,-.24),(.145,-.17)),((-.215,.02),(-.13,.06)),((-.13,.06),(-.10,.13))): o.append(rod(r,[pt(*q0,.0505),pt(*q1,.0505)],[.006,.004],0x3A3E46,'LowerArm.L',4))
    fl=[(-.005,-.17),(.070,-.13),(.092,-.05),(.064,.035),(.030,.085),(.026,.185),(-.030,.115),(-.058,.045),(-.050,-.005),(-.088,-.055),(-.070,-.13)]
    for k,z_,cl in((1.,.050,0x565C70),(.52,.054,0xB9BCC6)): o.append(loft(r,[np.array([pt(x*k,(y+.17)*k-.17*k-.045*(k<1),z_-.010) for x,y in fl]),np.array([pt(x*k,(y+.17)*k-.17*k-.045*(k<1),z_) for x,y in fl])],[cl,cl],'LowerArm.L',crease=12))
    # булава
    g=p('Wrist.R')+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*1.12;P,z,x,bn=FG.frame(r,'.R',hand,g);o+=FG.mace(r,P,bn,.43,.64,-.20,metal=OLD,trim=TR)
    return r,M.join(flatl(o)),2.2,{}
def ghost(H,Sr):
    """плакальщица: светлый силуэт в рваном саване, длинные волосы, пустое лицо со слезами"""
    o=[];W=0xDDF5EE;W2=0xA8D8D2;W3=0x6FB4BC;DK=0x24424E;h=headc(H)
    o.append(gaunt.ghost(H))
    # лицо и волосы
    H=jaw(H,h,1.,-.052,.030);e=lambda x,y,z:h+V(x,y,z);ps=[ell(h,(.100,.128,.112),W,'Head',k=.03),ell(e(0,-.072,.034),(.070,.064,.070),W,'Head',k=.03),cone(e(0,.020,.106),e(0,-.026,.122),.010,.012,W,'Head',k=.012)]+[cone(e(s*.070,.036,.092),e(s*.024,.054,.112),.009,.008,W,'Head',k=.012) for s in(-1,1)]+[ell(e(s*.042,.010,.110),(.030,.027,.028),DK,'Head',EU(0,0,-s*18),k=.006,sub=True) for s in(-1,1)]+[ell(e(s*.060,-.048,.092),(.020,.030,.020),W2,'Head',k=.010,sub=True) for s in(-1,1)]
    fc=sculpt(H,ps,.0135,680);o+=[gape(H,fc,(h[1]-.058,h[2]+.034),-.10,lip=0x4A8A94,skin=0x1E4450,tongue=None,line=.004,arch=.55,ends=52),eyes_at(H,e(.042,.010,.088),.022,0x9CFFF6,out=12,lid=W2,frown=-16,open_=30,under=30,glow=1.,pupil=(6,6))]
    # слёзы бегут по щекам: полоски лежат на коже
    for s in(-1,1):
        pt=[on(fc,s*x,h[1]+y,.0035) for x,y in((.042,-.018),(.046,-.036),(.047,-.052),(.045,-.070))];q=rod(H,pt,[.0045,.0065,.0075,.001],0x9CFFF6,'Head',4);q.em[:]=1;o.append(shift(H,q,soft(h[1]-.056,h[1]-.062,q.v[:,1])))
    hs=[ell(h+V(0,.045,-.022),(.124,.118,.128),W3,'Head',k=.03),ell(h+V(0,-.060,-.070),(.108,.140,.072),W3,'Head',k=.04)]+[cone(h+V(s*.098,.060,.040),h+V(s*.124,-.200,.040),.040,.026,W3,'Head',k=.03) for s in(-1,1)]+[ell(h+V(0,-.02,.120),(.070,.095,.060),W3,'Head',k=.02,sub=True)];o.append(sculpt(H,hs,.018,560,noise=.004,nf=22))
    for i,x in enumerate(np.linspace(-.105,.105,7)): z_=-.02*(i%2);m=rod(H,[V(x,1.68,-.080),V(x*1.15,1.50,-.150+z_),V(x*1.35,1.30,-.195+z_),V(x*1.55,1.10,-.215+z_),V(x*1.75+.02*(i%3-1),.92-.07*(i%2),-.235)],[.034,.040,.036,.026,.002],W3,'Tail1' if i%2 else 'Tail2',6,crease=80);o.append(gaunt.grade(m,(1.68-m.v[:,1])/.76+.10*(i%2),(0x5A9EAA,W3,W2,W)))
    m=M.join(flatl(o));m.em[:]=np.maximum(m.em,.24+.30*np.clip((1.0-m.v[:,1])/1.0,0,1) if len(m.em)==len(m.v) else m.em);return H,m,1.95,springs(True,True,.17)
def butcher(H,Sr):
    """мясник: необъятный мертвец в кожаной маске, тесак и крюк на цепи"""
    r=hum(H,1.30,.80,1.06,1.10,1.50,1.42,1,.10);p=lambda n:r.pos[r.i(n)];sk=0x9FB08A;sd2=0x7E9270;sk3=0xB9C6A2;pt=0x3E3A44;o=[];c,t,h0=p('Chest'),p('Torso'),p('Body')
    ps=[];o.append(brawn.grow(H,r,brawn.butcher(H),1.64,1.42,1.46))
    ps+=[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.150,.130,sk,'Neck',k=.05)];h=p('Head')+V(0,.095,.060);ps+=[ell(h,(.135,.140,.138),sk,'Head',k=.04),ell(h+V(0,-.095,.035),(.135,.070,.112),sk3,'Head',k=.05)]
    o.append(sculpt(r,ps,.025,900,noise=.003,nf=13,crease=38))
    # маска из мешковины: швы, прорези, верёвка на шее
    r=jaw(r,h,1.,-.020,.0);tug=lambda q:shift(r,q,soft(h[1]-.030,h[1]-.075,q.v[:,1])*soft(h[2]+.02,h[2]+.12,q.v[:,2])*.9)
    n=16;an=np.arange(n)*2*np.pi/n;K=0xB89A6A;K2=0x8E7248;rg=lambda y,q_,z=0,w_=0:h+np.c_[np.cos(an)*q_,np.full(n,y)+w_*np.cos(an*4),np.sin(an)*q_*1.04+z]
    o+=[loft(r,[rg(-.150,.158,.012,.012),rg(-.130,.166,.012),rg(-.060,.164,.010),rg(.040,.158,.004),rg(.120,.130,-.006),rg(.172,.082,-.012),rg(.194,.044,-.020),rg(.200,.018,-.022),rg(.201,.004,-.022)],[K2,K,K,K,K,K,K,K],'Head',cap=False,crease=40),rod(r,[h+V(np.cos(q)*.170,-.126,np.sin(q)*.176+.012) for q in np.linspace(0,2*np.pi,15)],[.017]*15,0x5E4630,'Head',5)]+backs.ears(r,h)+backs.block(o[:1],r)
    sack=next(q for q in o if isinstance(q,M) and len(q.v)==9*n);tug(sack);sf=lambda x,y:h+V(x,y,1.04*np.sqrt(max(.0,(.163 if y<.04 else .163-.45*(y-.04))**2-x*x))+.006)
    o+=eyes_at(r,h+V(.056,.030,.138),.027,0xFFE04A,out=16,lid=0x5E4630,frown=22,open_=28,glow=.85,pupil=(9,9))
    for s in(-1,1): o.append(rod(r,[sf(s*.056+.036*np.cos(q),.030+.027*np.sin(q)) for q in np.linspace(0,2*np.pi,9)],[.008]*9,0x4A3626,'Head',4));o.append(rod(r,[sf(s*.100,.082),sf(s*.060,.074),sf(s*.018,.052)],[.006,.012,.008],K2,'Head',4))
    # зашитый рот: разрез, а поперёк стежки, которые натягиваются, когда он ревёт
    mo=lambda x:-.066-.10*x*x*4;o.append(sculpt(r,[ell(h+V(0,-.066,.118),(.074,.018,.040),0x2A1A18,'Head',k=.001)],.012,110));xs=np.linspace(-.084,.084,9)
    for sg,bn in((1,'Head'),(-1,'Maw')): o.append(rod(r,[sf(x,mo(x)+sg*.012*(1-(x/.09)**2)) for x in xs],[.004]+[.009]*7+[.004],0x5E4630,bn,4))
    for x in(-.054,-.027,0,.027,.054):
        q=rod(r,[sf(x-.004,mo(x)+.030)+V(0,0,.006),sf(x,mo(x))+V(0,0,.010),sf(x+.004,mo(x)-.030)+V(0,0,.006)],[.0065,.0055,.0065],0x2E201A,'Head',4);o.append(shift(r,q,soft(h[1]+mo(x)+.012,h[1]+mo(x)-.012,q.v[:,1])))
    # тесак
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.38;q=lambda a,s=0:g+z*a+x*s;o+=[rod(r,[q(-.20),q(-.17),q(.14)],[.024,.034,.030],0x4A3426,bn,7),rod(r,[q(.13),q(.17)],[.044,.044],OLD2,bn,7)]
    out=[(.16,-.045),(.80,-.060),(.86,.020),(.82,.330),(.30,.300),(.20,.080)];N=V(0,1,0);tk=[.024,.022,.018,.003,.003,.020];n=len(out);v=np.array([q(a,s)+N*k_ for (a,s),k_ in zip(out,tk)]+[q(a,s)-N*k_ for (a,s),k_ in zip(out,tk)]);F=[[0,1,2],[0,2,5],[2,3,5],[3,4,5]];C_=[0xA7ADB6,0xA7ADB6,0xC9CED6,0xC9CED6];F2=F+[[a_+n,c_+n,b_+n] for a_,b_,c_ in F]
    for i in range(n): j=(i+1)%n;F2+=[[i,j,j+n],[i,j+n,i+n]]
    o.append(solid(r,v,F2,C_+C_+[0xE9EEF4 if i in(3,3) else 0x8A9099 for i in range(n) for _ in(0,1)],bn,0,12));o.append(rod(r,[q(.74,.04)+N*.030,q(.74,.04)-N*.030],[.030,.030],0x2A2622,bn,8,crease=14))
    # крюк на цепи в левой руке
    g,z,x,bn=hand('.L');g=p('Wrist.L')+(g-H.pos[H.i('Wrist.L')])*1.38;q=lambda a,s=0,t_=0:g+z*a+x*s+N*t_
    for i in range(5): o.append(rod(r,[q(.03+.055*i)+(x if i%2 else N)*np.cos(w_)*.022+z*np.sin(w_)*.036 for w_ in np.linspace(0,2*np.pi,7)],[.010]*7,OLD if i%2 else OLD2,bn,4))
    o.append(rod(r,[q(.30),q(.44),q(.54,.03),q(.60,.11),q(.55,.20),q(.44,.22),q(.36,.17)],[.020,.024,.026,.026,.024,.018,.002],[OLD2,OLD,OLD],bn,6,crease=30));o+=[rod(r,[q(-.05+.05*i),q(-.03+.05*i)],[.030,.030],OLD2,bn,6) for i in range(3)]
    return r,M.join(flatl(o)),2.45,{}
def aged(m,y0,y1,dark,k=.62):
    """кость темнеет к низу и в пятнах, как в старом склепе"""
    q=m.v[m.f];t=np.clip((q[...,1]-y0)/(y1-y0),0,1);n=.5+.5*np.sin(q@V(61.,37.,23.)+2.2*np.sin(q@V(-29.,43.,17.)));w=np.clip((1-t)*k+.22*n*(1-t*.5),0,1)[...,None];m.cc=np.clip(m.fc[:,None,:]*((1-w)+w*hexc(dark)),0,1);m.fc=m.cc.mean(1);return m
def wither(m,y0,y1):
    """подол истлевает: выше y0 ткань как была, к y1 она уходит в зелёный огонь"""
    q=m.v[m.f][...,1];t=np.clip((y0-q)/(y0-y1),0,1);t=t*t*(3-2*t);C=m.own('cc').copy();C=np.where(np.isnan(C),m.fc[:,None,:],C);a=hexc(0x155A4A);b=hexc(0x6CFF9C);g=np.clip(t*1.7,0,1)[...,None];h=np.clip(t*2.2-1.2,0,1)[...,None]
    m.cc=np.clip((C*(1-g)+a*g)*(1-h)+b*h,0,1);m.fc=m.cc.mean(1);m.em=np.maximum(m.em,np.clip(t.mean(1)*1.5-.45,0,.85))
def cowl(r,h,col,fold,trim,inner):
    """капюшон из складок: жёсткий край с каймой, острая макушка, хвост падает на спину"""
    from sting import net
    A=np.linspace(-128,128,17);o=[];a=np.radians(A)
    def row(z,rx,ry,y,wav=0.,peak=0.,tail=0.): c=np.cos(a);k=1+wav*np.cos(a*9);return np.c_[np.sin(a)*rx*k,y+c*ry*k+peak*np.exp(-(A/26.)**2)-tail*np.clip(-c,0,1),np.full(len(a),z)-.05*np.clip(-c,0,1)]+h
    R_=[row(.145,.158,.170,.028,0,.050,.05),row(.150,.190,.205,.026,0,.062,.06),row(.105,.205,.212,.024,.012,.058,.08),row(.030,.212,.212,.018,.020,.050,.12),row(-.060,.206,.198,.005,.026,.034,.15),row(-.150,.170,.160,-.020,.030,.020,.17),row(-.220,.105,.105,-.060,.030,.0,.14),row(-.255,.020,.020,-.110)]
    Fk=lambda i:lambda k:(mix_(fold if k%2 else col,1.02-.07*i),mix_(fold if k%2 else col,.95-.07*i));o.append(net(r,R_,[mix_(trim,1.),(mix_(trim,.8),mix_(col,1.2))]+[Fk(i) for i in range(5)],'Head',30,None,h+V(0,0,-.05)))
    I=[row(.147,.160,.172,.026,0,.048,.05),row(.060,.150,.165,.020,0,.03,.05),row(-.02,.05,.06,.0)];m=net(r,I,[mix_(inner,1.3),mix_(inner,.8)],'Head',40,None,h+V(0,0,.02));m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];o.append(m);return o
def mix_(h,k): return np.clip(hexc(h)*k,0,1)
def necro(H,Sr):
    """Морок: высокий некромант. Бараний череп с рогами вместо лица, наплечники-черепа, голая грудная клетка с пойманной душой, подол тает в холодном огне, посох с пойманной душой"""
    r=hum(H,1.42,1.02,1.04,1.06,1.30,1.12,1,.05);p=lambda n:r.pos[r.i(n)];Q=0x5C2A86;Q2=0x2C1648;TR=0xE0B24E;IN=0x120C1C;h=headc(r,1.40)+V(0,.02,.03);o=[];hs=Sr['h']
    import rogues;b=reshape(H,r,rogues.morok(H));o.append(b)
    # капюшон-глубина и бараний череп поверх
    o+=cowl(r,h,Q2,0x4A2A72,TR,IN)
    c=0xEDE2C8;dk=0x8E7650;e=lambda x,y,z:h+V(0,.0,.035)+V(x,y,z)*1.18
    ps=[ell(e(0,.088,.098),(.112,.088,.096),c,'Head',k=.03),cone(e(0,.066,.138),e(0,-.150,.240),.080,.044,c,'Head',k=.045,flat=(1.0,1,.86)),ell(e(0,-.168,.240),(.052,.038,.046),BN2,'Head',k=.025),cone(e(0,.130,.170),e(0,-.060,.232),.026,.020,c,'Head',k=.03)]
    for s in(-1,1): ps+=[cone(e(s*.050,.098,.178),e(s*.118,.078,.120),.026,.024,c,'Head',k=.018),cone(e(s*.104,.010,.130),e(s*.052,-.050,.186),.026,.018,BN2,'Head',k=.018),ell(e(s*.070,.046,.196),(.038,.031,.052),PIT,'Head',EU(0,0,s*24),k=.006,sub=True),ell(e(s*.021,-.118,.292),(.012,.040,.026),PIT,'Head',EU(0,0,-s*10),k=.004,sub=True),ell(e(s*.060,-.080,.200),(.020,.050,.030),PIT,'Head',EU(0,0,-s*16),k=.012,sub=True)]
    r=hinge(r,Maw=('Head',e(0,-.055,.075)));o.append(aged(sculpt(r,ps,.0155,1000,crease=34),h[1]-.20,h[1]+.24,dk))
    o.append(sculpt(r,[cone(e(s*.058,-.070,.080),e(s*.020,-.212,.215),.026,.022,BN2,'Maw',k=.02,flat=(1,1,.9)) for s in(-1,1)]+[ell(e(0,-.222,.224),(.040,.022,.034),BN2,'Maw',k=.02)],.016,260,crease=36))
    for i in range(4): x=(i-1.5)*.024;o.append(rod(r,[e(x,-.215,.246-.4*abs(x)),e(x,-.186,.250-.4*abs(x))],[.010,.004],0xF1E6C8,'Maw',4))
    o.append(sculpt(r,[ell(e(0,-.115,.130),(.040,.060,.060),PIT,'Head',k=.001)],.02,80))
    for s in(-1,1):
        o.append(glow(rock(r,e(s*.070,.046,.176),(.022,.018,.014),GL,'Head',3,j=.04,sub=0)));o.append(glow(rod(r,[e(s*.074,.050,.186),e(s*.128,.086,.166),e(s*.200,.140,.095)],[.015,.011,.001],GL2,'Head',4)))
        a=np.linspace(0,1,13);pts=[e(s*(.085+.215*np.sin(np.pi*min(1,u*.86))+.07*u),.135+.135*np.sin(np.pi*1.45*u+.35)-.10*u,.040-.150*np.sin(np.pi*1.15*u)+.11*u*u*1.7) for u in a];o.append(rod(r,pts,[.062,.066,.064,.061,.057,.053,.048,.043,.038,.032,.025,.016,.002],[0x6E5C4A,0x8A7660]*6,'Head',7,crease=20))
    for i in range(5): x=(i-2)*.026;o.append(rod(r,[e(x,-.180,.250-.4*abs(x)),e(x,-.215,.246-.4*abs(x))],[.011,.004],0xFBF3DE,'Head',4))
    for i,x in enumerate((-.07,0,.07)): q=e(x,.165-.02*(i%2),.090);o.append(rod(r,[q-V(0,.03,0),q+V(0,.10+.06*(i==1),-.02),q+V(0,.17+.10*(i==1),-.07)],[.026,.020,.002],[BN2,c],'Head',5,crease=20))
    tm=M.join([m for m in o if len(m.f)>800]);
    for P_ in(((.048,.148),(.036,.130),(.024,.095)),((.036,.130),(.060,.118)),((-.045,.030),(-.030,-.010),(-.042,-.045)),((.030,-.020),(.018,-.060))): q=[on(tm,h[0]+x*1.18,h[1]+y*1.18,.001) for x,y in P_];o.append(rod(r,q,[.001]+[.0052]*(len(q)-2)+[.001],0x4A3A2C,'Head',4))
    for P_ in(((-.030,.118),(0,.150),(.030,.118),(0,.088),(-.030,.118)),((0,.074),(0,.046))): q=[on(tm,h[0]+x*1.18,h[1]+y*1.18,.004) for x,y in P_];o.append(rod(r,q,[.0070]*len(q),TR,'Head',4,crease=24))
    q=on(tm,h[0],h[1]+.118*1.18,.004);o.append(glow(rock(r,q,(.016,.020,.012),GL,'Head',9,j=.04,sub=0)))
    # мантия: подол истлел и тает в холодном огне, спереди полотнище с оком
    sk=[skirt(H,Q,TR,top=1.06,bot=-.20,r0=.170,r1=.400,n=18,rows=7,seed=45,dz=.88,inner=IN,front=.08),rags(H,Q2,TR,IN,top=1.07,bot=.40,r0=.186,r1=.345,seed=46,n=16,jag=.16),cape(H,Q2,TR,0x1E4A3A,top=1.50,bot=-.24,w0=.24,w1=.58,jag=.28,seed=47,rows=11,z1=-.42,sign='gaze',sc=(0x6CE8A8,0xB8FFD0),sy=.34,sk=.21)]
    sp=[(.62*t/9*np.cos(t*.95),.62*t/9*np.sin(t*.95)) for t in range(10)];lid=lambda z:[(x*1.15,z*.80*(1-abs(x)**1.6)) for x in np.linspace(-1,1,9)]
    from giants import tabard
    tb=tabard(H,sk[0],1.05,.06,.088,.150,0x22123A,TR,GL,lift=.050,marks=[(sp,[.0080]*10),(lid(1),[.003]+[.0085]*7+[.003]),(lid(-1),[.003]+[.0085]*7+[.003])]+[([(.42*i_,1.02-.07*i_*i_),(.52*i_,1.50-.12*i_*i_)],[.0085,.002]) for i_ in(-2,-1,0,1,2)]+[([(0,-1.0),(0,-1.75)],[.0085,.002]),([(-.30,-1.0),(-.36,-1.40)],[.0075,.002]),([(.30,-1.0),(.36,-1.40)],[.0075,.002])])
    for m_,y0,y1 in((sk[0],.16,-.20),(sk[1],.62,.40),(sk[2],.30,-.24),(tb[0],.24,.02)): wither(m_,y0,y1)
    o+=[reshape(H,r,m) for m in sk+tb];cst=p('Chest')
    # голая грудная клетка поверх мантии, в ней бьётся пойманная душа
    for i_ in range(4):
        y=cst[1]+.085-.078*i_;w_=.172-.016*i_;bn='Chest' if i_<3 else 'Torso'
        for s in(-1,1): o.append(rod(r,[V(s*w_,y+.030,cst[2]+.020),V(s*w_*1.02,y+.012,cst[2]+.115),V(s*w_*.74,y-.012,cst[2]+.196),V(s*.040,y-.036-.012*i_,cst[2]+.226)],[.016,.021,.019,.012],[BN2,BN,0xF6EBD2],bn,5,crease=34))
    o.append(rod(r,[cst+V(0,.090,.205),cst+V(0,.040,.232),cst+V(0,-.10,.236),cst+V(0,-.215,.215),cst+V(0,-.275,.190)],[.014,.030,.022,.024,.003],[BN,0xF6EBD2,BN,BN2],'Chest',5,crease=30,sy=.6))
    for s in(-1,1): o.append(glow(rock(r,cst+V(s*.070,-.045,.178),(.044,.070,.030),GL2,'Chest',5+s,EU(0,0,s*10),j=.06,sub=0),.9))
    o+=[rod(r,[cst+V(np.cos(q)*.185,.175+.02*np.sin(q*2),np.sin(q)*.165-.01) for q in np.linspace(0,2*np.pi,15)],[.052]*15,0x5A4A66,'Chest',7,crease=30)]
    for i,a in enumerate(np.linspace(-2.7,2.7,11)): b_=cst+V(np.sin(a)*.190,.18,np.cos(a)*.165-.01);d=V(np.sin(a)*.75,1,np.cos(a)*.55);L=.10+.22*min(1,abs(a)/2);o.append(rod(r,[b_-V(0,.03,0),b_+d*L*.45,b_+d*L+V(0,.03,-.04)],[.026,.021,.002],[BN2,BN],'Chest',5,crease=22))
    for sd,s in SDS:
        a=p('UpperArm'+sd);sc=a+V(s*.045,.095,.03);J='Shoulder'+sd;rt=EU(8,s*34,-s*12)
        for m_ in skull(r,V(0,0,0),1.14,GL,.4,.0225,330): m_.v=rt.apply(m_.v)+sc;m_.nn=None;m_.w=wrow(r,len(m_.v),J);o.append(aged(m_,sc[1]-.16,sc[1]+.10,dk) if len(m_.f)>150 else m_)
        for i in range(3): q=sc+rt.apply(V((i-1)*.060,.090,-.02));o.append(rod(r,[q-V(0,.03,0),q+V(s*(.02+.03*i),.10,-.02),q+V(s*(.05+.05*i),.20-.02*i,-.05)],[.030,.023,.002],[TR,BN],J,5,crease=20))
        e_=p('LowerArm'+sd);w_=p('Wrist'+sd);o.append(rod(r,[e_+(w_-e_)*.72,e_+(w_-e_)*.95,w_+(w_-e_)*.10],[.056,.044,.035],[0x7C8E76,0x8FA088],'LowerArm'+sd,8))        # длинное иссохшее запястье
        o+=fit(H,r,[rod(H,[V(s*.33,1.436,.008),V(s*.45,1.425,.02),V(s*.57,1.402,.035)],[.052,.072,.118],[Q,Q2],'LowerArm'+sd,10),rod(H,[V(s*.565,1.402,.035),V(s*.58,1.400,.036),V(s*.590,1.398,.037)],[.116,.126,.112],TR,'LowerArm'+sd,10)])
    o+=fit(H,r,flatl([belt(H,1.04,.186,0x2A1E1A,TR,dz=.86,h=.044)]))
    # на поясе цепь с тремя черепками
    hp=p('Hips')
    for i_,(x,y,z) in enumerate(((-.150,-.115,.205),(.150,-.115,.205))):
        c_=hp+V(x,y,z);o.append(sculpt(r,[ell(c_,(.046,.044,.046),BN,'Hips',k=.012),ell(c_+V(0,-.034,.014),(.030,.024,.030),BN2,'Hips',k=.012)]+[ell(c_+V(s*.018,-.002,.040),(.013,.013,.018),PIT,'Hips',k=.003,sub=True) for s in(-1,1)],.0125,170));o+=[glow(rock(r,c_+V(s*.018,-.002,.032),(.008,.008,.006),GL,'Hips',3,j=.03,sub=0)) for s in(-1,1)];o.append(rod(r,[c_+V(0,.040,0),c_+V(0,.115,-.015)],[.008,.008],OLD,'Hips',4))
    # книга и склянки на поясе
    hp=p('Hips');q=hp+V(.255,-.13,.06);o+=[loftbox(r,q,.045,.120,.095,0x5A2A34,'Hips'),loftbox(r,q+V(.004,0,0),.036,.108,.100,0xE9DCC0,'Hips'),rod(r,[q+V(.048,0,-.10),q+V(.050,0,.10)],[.012,.012],TR,'Hips',4)]+[rod(r,[hp+V(-.245-.01*i,-.05,.02+.07*i),hp+V(-.255-.01*i,-.10,.02+.07*i),hp+V(-.26-.01*i,-.17,.02+.07*i),hp+V(-.258-.01*i,-.19,.02+.07*i)],[.012,.030,.036,.022],GL if i else 0xB57CFF,'Hips',6,em=.7) for i in(0,1)]
    # посох: кривое древко, рога полумесяцем, внутри пойманная душа
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.42;y=V(0,1,0);q=lambda a,s=0,t_=0:g+z*a+x*s+y*t_
    o+=[rod(r,[q(-1.02),q(-.98),q(-.45,.018),q(.0,-.006),q(.45,.016),q(.86)],[.010,.030,.027,.028,.030,.034],[0x4A3A34,0x3A2C28,0x4A3A34],bn,7,crease=30)]+[rod(r,[q(a-.03),q(a),q(a+.03)],[.032,.042,.032],TR,bn,7) for a in(-.22,.22,.80)]
    for s in(-1,1): o.append(rod(r,[q(.84,s*.01),q(.92,s*.13),q(1.06,s*.215),q(1.24,s*.200),q(1.38,s*.095)],[.040,.040,.034,.024,.002],[BN2,BN,BN2,BN],bn,6,crease=24));o.append(rod(r,[q(.96,s*.17),q(.98,s*.26)],[.022,.002],BN,bn,4,crease=16))
    m=sculpt(r,[ell(q(1.10),(.082,.086,.092),PALE,bn,k=.03)],.026,140);o.append(glow(m));o+=[flame(r,q(1.10,a),z*1.+x*a*4,l,.070,bn,(GL2,GL,PALE),y,.12*a*10) for a,l in((-.055,.34),(.0,.46),(.058,.32))]
    for a,b_ in((.55,.0),(.65,.035)): o.append(rod(r,[q(a,b_),q(a-.16,.10+b_,-.02),q(a-.34,.09+b_,-.03)],[.010,.026,.002],[0x5A4A66,Q],bn,4))
    return r,M.join(flatl(o)),3.0,springs2()
# ---------- героиня ----------
def scythe(H,L=.80,soul=0x8CFFE0,hot=0x3CE0C0):
    """коса: тёмное древко, хребет из кости, светлое лезвие души"""
    g,z,x,b=hand('.R');y=V(0,1,0);q=lambda a,s=0,t=0:g+z*a+x*s+y*t;o=[rod(H,[q(-.78),q(-.74),q(-.30,.014),q(.15,-.010),q(.56,.010),q(.80)],[.008,.022,.019,.020,.020,.024],[0x3A2E4A,0x4A3C5E,0x3A2E4A],b,7,crease=30)]+[rod(H,[q(a-.02),q(a),q(a+.02)],[.024,.031,.024],0xD8D2E6,b,7) for a in(-.18,.16,.70)]
    o.append(rod(H,[q(-.74),q(-.86)],[.024,.001],0xD8D2E6,b,5,crease=20))
    P=[(.80,-.02),(.93,.10),(.96,.28),(.90,.46),(.78,.62),(.62,.74)];W=(.060,.105,.125,.110,.070,.003);v=[];f=[];c=[];e=[];n=len(P)
    for i,(a,s) in enumerate(P):
        t=np.array(P[min(n-1,i+1)])-np.array(P[max(0,i-1)]);t=t/np.linalg.norm(t);nr=np.array([t[1],-t[0]]);A=np.array((a,s))+nr*W[i]*.35;B_=np.array((a,s))-nr*W[i]*.65;k=.017*(1-i/n*.7);v+=[q(*A)+y*k,q(*A)-y*k,q(*B_)]
    for i in range(n-1):
        a=3*i;d=a+3
        for tr,cl,em in(((a,d,d+2),0xE6E0F2,.0),((a,d+2,a+2),soul,.9),((a+1,d+2,d+1),0xE6E0F2,.0),((a+1,a+2,d+2),soul,.9),((a,a+1,d+1),0x4A3C5E,0),((a,d+1,d),0x4A3C5E,0)): f.append(list(tr));c.append(cl)
    m=solid(H,np.array(v),f,c,b,0,10);k=np.abs(m.fc-hexc(soul)).sum(1)<.03
    if len(m.em)==len(m.f): m.em[k]=.9
    else: m.em[np.unique(m.f[k])]=.75
    o.append(m);o+=[rod(H,[q(.74,-.02),q(.80,-.10),q(.90,-.15)],[.034,.026,.002],[0x4A3C5E,BN],b,5,crease=20),glow(rock(H,q(.84,.015,.030),(.026,.026,.016),soul,b,4,j=.05)),glow(rock(H,q(.84,.015,-.030),(.026,.026,.016),soul,b,4,j=.05))]
    o+=[flame(H,q(a,s),z*.9-x*.2,l,.022,b,(hot,soul,0xE8FFF8),y,.2) for a,s,l in((1.00,.20,.15),(.985,.36,.13))];return o
def mara(H,Sr):
    """Мара: жница душ. Светлые волосы до плеч, глубокий капюшон за спиной, сиреневый наряд с серебром, коса"""
    h=Sr['h'];dr=0x5A3A86;dk=0x2A2140;li=0x8E6AC8;sv=0xD8D2E6;sk=0xEFC4AE;hr=0xE9E2F4;hr2=0xB9AED2;so=0x8CFFE0
    b=garb.mara(H);hd=coifs.head(H,'mara')
    # венец-полумесяц
    cr=[rod(H,[V(np.sin(q)*.133,1.800+.012*np.cos(q),np.cos(q)*.142-.004) for q in np.linspace(-1.9,1.9,11)],[.008]*11,sv,'Head',4),rod(H,[V(-.050,1.868,.128),V(-.036,1.824,.142),V(0,1.806,.148),V(.036,1.824,.142),V(.050,1.868,.128)],[.002,.012,.016,.012,.002],sv,'Head',5,crease=24),glow(rock(H,V(0,1.842,.144),(.014,.018,.010),so,'Head',3,j=.04))]
    hood=[sculpt(H,[ell((.135*np.cos(t),1.500+.020*np.cos(t*2),-.030+.110*np.sin(t)),(.050,.040,.046),dk,'Chest',k=.03) for i,t in enumerate(np.linspace(np.pi*.95,np.pi*2.05,9))]+[ell((0,1.47,-.165),(.110,.085,.062),dk,'Chest',k=.04)]+[cone((s*.125,1.515-.030*i,-.060-.030*i),(0,1.500-.052*i,-.222+.004*i),.012,.016,dk,'Chest',k=.012) for s in(-1,1) for i in range(3)],.014,620,crease=80,smooth=.006,jit=0.)]
    sk1=robe(H,dr,sv,(0xD8D4EA,0x9A86DC),top=1.04,bot=.30,r0=.150,r1=.285,seed=51,inner=0x1E1630,dz=.86,front=.24);sk2=rags(H,dk,li,0x1E1630,top=1.05,bot=.58,r0=.160,r1=.268,seed=52,jag=.14);cp=cape(H,dk,sv,0x3A6A7A,bot=.34,w0=.16,w1=.33,jag=.24,z1=-.35,seed=53,sign='moon',sc=(sv,so),sy=.50,sk=.155);
    o=[]
    for sd,s in SDS:
        o+=TL.pauldron(H,s,sd,(.203,1.482,.004),(.096,.056,.100),sv,0x8E84A8,tilt=20,low=[0xB6ACCC,0x9A90B4],ridge=.22,rivets=0,fem=True,u=(.165,.246),off=.012);o+=[TL.thorn(H,V(s*(.168+.045*k),1.522-.012*k,-.006),V(s*(.38+.14*k),1,-.38),.150-.018*k,.021,[0x8E84A8,sv,so,0xD8FFF6],'Shoulder'+sd,(s*.06,0,-.20)) for k in range(2)]
    return M.join(flatl([b,hd,hat(cr),hood,sk1,sk2,cp,o,scythe(H)])),springs(True,True,.15)
def one(n):
    H,Sr=load('.L' if n=='bonearcher' else None)
    if n=='mara': m,s=mara(H,Sr);return n,save_hero(n,H,m,2.0,s)
    r,m,h,sp=globals()[n](H,Sr)
    if r is H or getattr(r,'base',None) is H: m=headscale(r,m,1.10);r.rs=1.
    return hsave(n,r,m,h,.6,sp)
MEN=('skeleton','bonearcher','bonemage','graveguard','butcher','necro','mara')
if __name__=='__main__':
    L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(one,n)) for n in MEN if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-1300:])
