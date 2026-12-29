"""Жители посёлков: дровосек, хозяйка и ребёнок. Тела общие на все земли: ткань помечена двумя ключами, цвет ей даёт игра (Look.Dyes).
Шапки и инструменты у каждой земли свои, их надевают как вещи: env/wear_cap0..5, wear_axe, wear_hammer, wear_broom, wear_sword.
Здесь же колода для дров, плита для камня и куры. dwellers.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from folk import *
from village import S as Still,RG,B,rock,slat,turn,box as plank,rod as _r
import rogues as G
KA=0xDC00DC;KB=0x00DCDC      # ключи ткани: главный цвет и отделка
def keyed(m):
    """переводит ключи в серый тон с меткой: 254 в четвёртом канале цвета — главный цвет, 253 — отделка"""
    c=m.fc;top=c.max(1)+1e-9;a=(c[:,1]<.2*top)&(abs(c[:,0]-c[:,2])<.12*top)&(top>.12);b=(c[:,0]<.2*top)&(abs(c[:,1]-c[:,2])<.12*top)&(top>.12)
    for k,e in((a,1.2),(b,2.2)):
        m.fc[k]=c[k].max(1)[:,None];m.em[k]=e/255
        if m.cc is not None: m.cc[k]=m.cc[k].max(2)[:,:,None]
    return m
def shawl(H,c,rx,rz,col,seed=1,r=.05): return sculpt(H,[ell((c[0]+rx*np.cos(q),c[1]+.014*np.sin(q*3+1),c[2]+rz*np.sin(q)),(r*1.3,r*.8,r*1.15),col,'Chest',k=.035) for q in np.linspace(0,2*np.pi,11)[:-1]],.018,300,noise=.003,nf=14,seed=seed)
def hewer_body(H,sk):
    """рубаха с закатанными рукавами, передник на лямках, штаны с заплатой, сапоги"""
    ap=0x7A5234;a2=0x54381F;br=0xC9973A;pa=0x5A4634
    f=G.Lean(H,False,1.06,1.09,belly=.014,ak=1.16,lk=1.05,baggy=.026,tuck=.42);T=f.T;f.trunk(lambda u,t:KA if u>.96 else pa,fold=G.both(G.creases(.004,1.4,.4,1.12,.08,1.),G.creases(.0035,1.2,2.,1.40,.05,1.)))
    f.add(G.hem(T,.74,1.03,16,KA,KB,20,340,.012,.070,8,.3,.008,4,lambda t:.02*np.cos(np.deg2rad(t)*2),legs=f.L));G.bib(f,[(1.02,56),(1.12,48),(1.22,41),(1.31,35),(1.345,33)],ap,rgb_(ap,1.35),.024,n=6);G.braces(f,29,1.335,.026,a2,.030,rgb_(a2,1.4))
    f.add(G.hem(T,.62,1.03,10,ap,rgb_(ap,1.35),-56,56,.030,.075,5,0,.007,3,lambda t:.04*(np.abs(t)/56)**3,legs=f.L),T.box(1.15,0,.046,.032,.008,a2,.032));f.belt(1.025,.046,0x4A2F1E,br,off=.036,buckle=(.030,.025))
    f.sleeve(lambda u,t:KA if u<.330 else sk,k=8,fold=G.creases(.005,1.1,.5,.25,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.318,.036,.013,KB,9)]);f.hands(sk)
    f.legs(lambda u,t:0x7A644A if .50<u<.60 and abs((t+180)%360-180)<50 else pa,fold=G.creases(.005,1.0,.3,.70,.06,1.));f.boots(0x5A3F2A,0x2A1E16,.38,None,straps=2,strapc=0x3E2C20,buckle=br,slouch=.006,toe=0x3E2C20);return f.done()
def wife_body(H,sk):
    """блуза с рукавами-фонариками и лиф на шнуровке; юбку надевают сверху"""
    f=G.Lean(H,True,1.02,1.04,bust=.62,puff=.004,cuff=.006);T=f.T;f.trunk(KB,y0=.90,fold=G.creases(.003,1.2,2.,1.40,.05,1.))
    f.add(T.shell(np.r_[1.02,1.09,1.16,1.23,1.30,1.345],14,KA,off=lambda U,t:.012+.006*G.smooth(1.07,1.02,U),shade=G.lit(1.0,1.33,.84,1.12),rim=.010,crease=44,t0=16,t1=344),*[T.strap([(1.03,s_*17),(1.18,s_*18),(1.335,s_*24)],.014,.020,rgb_(KA,.72)) for s_ in(-1,1)],*[T.strap([(y,s_*17),(y+.035,-s_*17)],.008,.022,0xF2E4C4) for y in(1.06,1.13,1.20,1.27) for s_ in(-1,1)])
    f.belt(1.035,.040,KB,0xE0B04A,off=.026);f.sleeve(lambda u,t:KB if u<.345 else sk,k=8,off=.010,fold=G.creases(.005,1.0,.5,.27,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.340,.024,.016,0xF2E4C4,9),f.A[sd].band(.520,.018,.008,0xE0B04A,8)]);f.hands(sk)
    f.legs(0x4A3428,y1=.50,k=5,n=5);f.boots(0x6B4830,0x2E2018,.30,None,straps=1,strapc=0x4A3428,buckle=0xE0B04A);return f.done()
def kid_body(H,sk):
    """рубаха навыпуск, подвёрнутые штаны, башмаки"""
    f=G.Lean(H,False,.96,1.0,belly=.012,ak=.94,lk=.98,baggy=.024,tuck=.30);T=f.T;f.trunk(KA,y0=.90,fold=G.both(G.creases(.004,1.4,.4,1.12,.08,1.),G.creases(.0035,1.2,2.,1.38,.05,1.)))
    f.add(G.hem(T,.60,1.03,16,KA,KB,8,352,.012,.092,8,.4,.010,4,lambda t:.02*np.cos(np.deg2rad(t)*2),legs=f.L),T.box(1.27,40,.036,.034,.006,KB,.014,10),*[T.strap([(1.34,s_*3),(1.44,s_*9)],.012,.010,KB) for s_ in(-1,1)])
    f.belt(1.025,.040,0x5A3A24,0xC9973A,off=.030);f.sleeve(lambda u,t:KA if u<.46 else sk,x1=.57,k=9,off=.008,fold=G.creases(.005,1.1,.5,.32,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.452,.036,.014,KB,9)]);f.hands(sk)
    f.legs(lambda u,t:0x6B4A34 if u>.27 else sk,fold=G.creases(.005,1.0,.3,.50,.06,1.));f.both(lambda sd,q:[f.L[sd].band(.285,.036,.014,0x8A6446,8)]);f.boots(0x4A3426,0x241A14,.17,None,straps=1,strapc=0x33241A,buckle=0xC9973A);return f.done()
rgb_=G.rgb
def hewer(H,S):
    """крепкий мужчина в рубахе с закатанными рукавами, жилете и сапогах"""
    sk=0xD9A27A
    b=hewer_body(H,sk)
    hd=kin.head(H,'hewer')
    return M.join([b,hd,shawl(H,(0,1.478,-.004),.108,.094,KB,3,.040)])
def wife(H,S):
    """хозяйка: длинная юбка, передник, платок на голове и шаль"""
    sk=0xEDBE98
    b=wife_body(H,sk)
    hd=kin.head(H,'wife')
    ks=sculpt(H,[ell((0,1.808,-.020),(.130,.088,.130),KB,'Head',k=.04),ell((0,1.700,-.090),(.112,.110,.062),KB,'Head',k=.05),cone((0,1.640,-.120),(0,1.500,-.165),.070,.016,KB,'Head',k=.04),ell((0,1.606,-.142),(.040,.030,.030),KB,'Head',k=.015)],.016,520,noise=.003,nf=14)
    n=16;q=np.arange(n)*2*np.pi/n;rim=loft(H,[np.c_[np.cos(q)*r_,1.806+dy+.030*np.sin(q),np.sin(q)*r_*1.03-.014] for dy,r_ in((-.016,.130),(-.010,.139),(.010,.138),(.016,.128))],KA,'Head',cap=False,crease=24)
    sk_=skirt(H,KA,KB,top=1.05,bot=.13,r0=.150,r1=.345,n=20,rows=7,seed=6,dz=.90,inner=0x4A3A34)
    # Передник лежит прямо на юбке: это её передние грани другого цвета
    c=sk_.v[sk_.f].mean(1);c=(c+c[np.arange(len(c))^1])/2;row=np.arange(len(c))//48;on=(np.abs(np.arctan2(c[:,0],c[:,2]))<.80)&(row<5);z=sk_.cc[on].max(2)/sk_.fc[on].max(1)[:,None];sk_.fc[on]=np.where((row[on]==4)[:,None],hexc(0xE0C48C),hexc(0xF2E4C4))
    sk_.cc[on]=[[hue(h,x,WARM) for x in q] for h,q in zip(sk_.fc[on],z)];
    bow=sculpt(H,[ell((s*.052,1.03,-.150),(.050,.034,.018),0xF2E4C4,'Hips',EU(0,0,s*18),k=.01) for s in(-1,1)]+[cone((s*.012,1.02,-.150),(s*.045,.86,-.175),.016,.010,0xE4D2AA,'Hips',k=.008) for s in(-1,1)],.012,160)
    return M.join([b,hd,ks,rim,sk_,bow,shawl(H,(0,1.462,-.008),.118,.100,KB,4,.044)])
def kid(H,S):
    """ребёнок с деревянным мечом: растрёпанные волосы, рубаха до колен и шарф"""
    sk=0xF0C09C
    b=kid_body(H,sk)
    hd=kin.head(H,'kid')
    sc=[shawl(H,(0,1.486,-.002),.106,.094,KB,5,.046),sculpt(H,[cone((.06,1.47,.105),(.085,1.27,.150),.034,.026,KB,'Chest',k=.02),cone((.03,1.47,.110),(.020,1.31,.158),.030,.022,KB,'Chest',k=.02)],.015,160)]
    return M.join([b,hd,sc])
# ---------- Шапки и инструменты ----------
def disc(n=16): return np.arange(n)*2*np.pi/n
def cap0(H):
    """соломенная шляпа"""
    q=disc(18);r=lambda y,R_,w=0:np.c_[np.cos(q)*R_,y+w*np.cos(q*2+.5),np.sin(q)*R_*1.04]
    return [loft(H,[r(1.775,.10),r(1.752,.262,.016),r(1.768,.272,.016),r(1.796,.152)],[0xB08434,0xE2BE5C,0xD0A644],'Head',cap=False,crease=40),loft(H,[r(1.785,.150),r(1.86,.140),r(1.925,.112),r(1.945,.05),r(1.945,.006)],[0xD9B24A,0xE2BE5C,0xD0A644,0xE2BE5C],'Head',cap=False,crease=26),loft(H,[r(1.790,.156),r(1.826,.152)],KB,'Head',cap=False,crease=40)]
def cap1(H):
    """суконная шапка каменотёса с козырьком"""
    q=disc();r=lambda y,R_,z=0:np.c_[np.cos(q)*R_,np.full(16,y),np.sin(q)*R_*1.08+z];pk=[np.c_[np.linspace(-.115,.115,7),1.782+dy-.03*np.linspace(-1,1,7)**2,.118+dz*np.cos(np.linspace(-1.2,1.2,7))] for dy,dz in((0,.0),(-.018,.105))]
    v=np.vstack([pk[0],pk[1],pk[0]-[0,.016,0],pk[1]-[0,.016,0]]);f=[]
    for i in range(6): f+=[[i,i+7,i+8],[i,i+8,i+1],[14+i,15+i,22+i],[14+i,22+i,21+i],[7+i,21+i,22+i],[7+i,22+i,8+i]]
    return [loft(H,[r(1.770,.136),r(1.806,.146),r(1.850,.158),r(1.888,.132),r(1.905,.070),r(1.906,.005)],[KB,KA,KA,KA,KA],'Head',cap=False,crease=34),solid(H,v,np.array(f),KB,'Head',0,30),rod(H,[V(0,1.902,0),V(0,1.916,0)],[.020,.014],KB,'Head',7)]
def cap2(H):
    """меховая шапка"""
    fu=(0xEDE6DA,0xD8CDBC,0xF7F3EB);return [sculpt(H,[ell((0,1.855,-.006),(.128,.090,.134),0x6B4C38,'Head',k=.03),ell((0,1.925,-.008),(.070,.032,.074),0x7A583F,'Head',k=.03)],.018,260),sculpt(H,[ell((.126*np.cos(q),1.806+.006*np.sin(q*5),.132*np.sin(q)-.004),(.052,.050,.050),fu[i%3],'Head',k=.02) for i,q in enumerate(disc(12))],.017,440,noise=.007,nf=26)]
def cap3(H):
    """тюрбан"""
    o=[]
    for k,(y,R_,t) in enumerate(((1.795,.118,.050),(1.838,.112,.052),(1.878,.086,.048))): o.append(sculpt(H,[ell((np.cos(q)*R_,y+.016*np.sin(q*2+k*2.1),np.sin(q)*R_*1.06-.004),(t*1.25,t*.82,t*1.1),KB if (i+k)%5==0 else 0xF0E6CC,'Head',k=.03) for i,q in enumerate(disc(12))],.018,300,noise=.002,nf=10,seed=k+2))
    return o+[sculpt(H,[ell((0,1.905,-.004),(.060,.030,.062),KB,'Head',k=.02)],.018,60),rock(H,V(0,1.842,.158),(.024,.030,.014),0x2FB0A8,'Head',5,j=.03),sculpt(H,[cone((-.06,1.80,-.135),(-.085,1.56,-.150),.036,.022,0xF0E6CC,'Head',k=.02)],.016,90)]
def cap4(H):
    """косынка кузнеца и защитные очки на лбу"""
    q=disc(14);r=lambda y,R_:np.c_[np.cos(q)*R_,y+.012*np.sin(q),np.sin(q)*R_*1.08]
    o=[loft(H,[r(1.768,.131),r(1.800,.139),r(1.850,.128),r(1.896,.092),r(1.917,.036),r(1.919,.004)],[KB,KA,KA,KA,KA],'Head',cap=False,crease=44)]+[feather(H,V(s*.03,1.77,-.138),V(s*.35,-1,-.40),V(0,0,-1),.17,.028,[KA,KA],'Head',seg=2,tip=1,prof=[1,1]) for s in(-1,1)]
    for s in(-1,1): o+=[rod(H,[V(s*.050,1.812,.128),V(s*.052,1.818,.166)],[.040,.037],0x6A5A4A,'Head',9)];e=rod(H,[V(s*.052,1.818,.164),V(s*.052,1.819,.172)],[.030,.024],0xFFB44A,'Head',9);e.em[:]=.6;o.append(e)
    return o
def cap5(H):
    """чёрная широкополая шляпа"""
    q=disc(18);r=lambda y,R_,w=0:np.c_[np.cos(q)*R_,y+w*np.cos(q*2+1.9),np.sin(q)*R_*1.02]
    return [loft(H,[r(1.780,.10),r(1.766,.246,.020),r(1.780,.252,.020),r(1.802,.152)],[0x2A2630,0x3A3444,0x4A4256],'Head',cap=False,crease=40),loft(H,[r(1.788,.150),r(1.90,.128),r(1.985,.108),r(2.000,.050),r(1.992,.006)],[0x3A3444,0x443C50,0x4A4256,0x3A3444],'Head',cap=False,crease=26),loft(H,[r(1.794,.156),r(1.836,.150)],KB,'Head',cap=False,crease=40),loftbox(H,V(0,1.815,.158),.026,.022,.008,0xC9B06A,'Head')]
def grip():
    g,z,x,b=hand('.R');y=V(0,1,0);return (lambda a,s=0,t=0:g+z*a+x*s+y*t),x,y,z,b
def axe(H):
    import smithy as FG;P,z,x,b=FG.frame(H,'.R',hand);return FG.haft(H,P,b,-.30,.52,.0205,[0x5E3E24,0x8A5E38,0xAA7A4C],bands=((.36,.010),),metal=0x59616F)+FG.axehead(H,(lambda a,s=0,y=0:P(a,-s,y)),b,.44,.95,steel=0x7E8A9B,edge=0xDCE5EF)
def mallet(H):
    import smithy as FG;P,z,x,b=FG.frame(H,'.R',hand);return FG.haft(H,P,b,-.28,.42,.021,[0x52341F,0x7A5232,0x9A6C46],metal=0x59616F)+FG.maul(H,P,b,.45,.138,.064,0x6E7886,0x9A6A2A,waist=.86)
def broom(H):
    p,x,y,z,b=grip();o=[rod(H,[p(-.70),p(-.2,.006),p(.2,-.006),p(.38)],[.018,.019,.018,.015],0xB08A56,b,7),rod(H,[p(-.60),p(-.66),p(-.70)],[.026,.044,.050],0x8A4A2E,b,8)];rng=np.random.default_rng(3)
    for k in range(17): a=k*2.4;r_=.045*np.sqrt((k+.5)/17);e=p(-.99+rng.uniform(-.03,.03),np.cos(a)*r_*3.1,np.sin(a)*r_*2.1);o.append(rod(H,[p(-.66,np.cos(a)*r_,np.sin(a)*r_),p(-.84,np.cos(a)*r_*2,np.sin(a)*r_*1.6),e],[.016,.017,.006],(0xD9B24A,0xC49A3C,0xE2C468)[k%3],b,4))
    return o
def sword(H):
    p,x,y,z,b=grip();return [rod(H,[p(-.14),p(-.11),p(.05)],[.018,.024,.021],0x7A5232,b,6),loftbox(H,p(.07),.110,.024,.024,0xA87A46,b,ax=(x,y,z)),loftbox(H,p(.36),.040,.016,.270,0xD9B07A,b,ax=(x,y,z)),rod(H,[p(.62),p(.70)],[.034,.004],0xD9B07A,b,4)]
WEAR=dict(cap0=cap0,cap1=cap1,cap2=cap2,cap3=cap3,cap4=cap4,cap5=cap5,axe=axe,hammer=mallet,broom=broom,sword=sword)
def wear(n):
    H,_=load();m=M.join(flatl([WEAR[n](H)]))
    if n[:3]=='cap': c=np.array((0,1.55,.01));m.v=c+(m.v-c)*1.16
    s=Still();s.mesh(keyed(m),.35);return s.save('wear_'+n)
# ---------- Колода, плита и куры ----------
def block0():
    """колода с чурбаком, рядом наколотые поленья"""
    s=Still();rng=np.random.default_rng(5);ms=[rod(RG,[V(0,-.04,0),V(0,.10,0),V(0,.42,0)],[.30,.25,.235],0x74503A,B,10,crease=30),rod(RG,[V(0,.418,0),V(0,.430,0)],[.215,.200],0xD9B07A,B,10),rod(RG,[V(.02,.42,0),V(.02,.70,.01)],[.115,.108],0x8A5E3A,B,9,crease=30),rod(RG,[V(.02,.698,.01),V(.02,.708,.01)],[.096,.088],0xE2C08A,B,9)]
    for k,(x,z,a) in enumerate(((-.46,.20,20),(-.60,-.06,-35),(-.40,-.28,64),(.50,.26,-12),(.62,.0,40),(.44,-.30,-70),(-.52,.10,5))):
        q=R.from_euler('y',a,degrees=True);y=.07+.12*(k==6);t=[np.array([V(0,-.06,0),V(.10,.02,0),V(.02,.11,0),V(-.09,.03,0)])@q.as_matrix().T+q.apply(V(0,0,e))+V(x,y,z) for e in(-.21,.21)];ms.append(loft(RG,t,[(0xC89A62,0xD9B07A,0x8A5E3A)[k%3]],B,crease=15))
    for k in range(14): a=rng.random()*6.28;r_=.34+.45*rng.random();ms.append(rock(RG,V(np.cos(a)*r_,.012,np.sin(a)*r_),(.045,.010,.022),(0xE2C08A,0xD9B07A)[k%2],B,60+k,turn(rng.random()*180)))
    s.mesh(ms,.5,dist=.4);return s.save('block0')
def block1():
    """каменная плита на козлах и осколки"""
    s=Still();rng=np.random.default_rng(6);ms=[rock(RG,V(0,.20,0),(.30,.22,.25),0x8C8490,B,71,j=.07),rock(RG,V(0,.455,0),(.24,.055,.19),0xCBBFA8,B,72,j=.04)]
    for k in range(16): a=rng.random()*6.28;r_=.36+.45*rng.random();ms.append(rock(RG,V(np.cos(a)*r_,.03,np.sin(a)*r_),(.05*rng.uniform(.6,1.5),.035,.045),(0xBDB09A,0xA89C88,0xCBBFA8)[k%3],B,80+k,turn(rng.random()*180),j=.12))
    s.mesh(ms,.5,dist=.4);return s.save('block1')
def hen_body():
    """курица без головы; цвет даёт игра, гребень и лапы свои"""
    s=Still();m=sculpt(RG,[ell((0,.20,.0),(.105,.095,.150),0xFFFFFF,B,k=.05),ell((0,.235,.095),(.070,.080,.070),0xFFFFFF,B,k=.05),ell((0,.215,.03),(.122,.066,.105),0xE6E2DA,B,k=.02)]+[cone((sx*.02,.24,-.10),(sx*.055,.375-.02*abs(sx),-.215+.02*abs(sx)),.050,.018,0xD8D2C8,B,k=.03) for sx in(-1,0,1)],.022,520,noise=.004,nf=16)
    lg=[rod(RG,[V(sx*.045,.13,.01),V(sx*.045,.012,.015)],[.012,.010],0xE8A23A,B,5) for sx in(-1,1)]+[rod(RG,[V(sx*.045,.010,.015),V(sx*.045+d,.006,.075-abs(d)*.4)],[.010,.004],0xE8A23A,B,4) for sx in(-1,1) for d in(-.028,0,.028)]
    s.mesh([m]+lg,.4,dist=.2);return s.save('hen_body')
def hen_head():
    """голова с шеей, начало осей у основания шеи"""
    s=Still();m=sculpt(RG,[cone((0,-.02,-.01),(0,.115,.030),.058,.042,0xFFFFFF,B,k=.03),ell((0,.135,.040),(.043,.045,.050),0xFFFFFF,B,k=.03)],.017,220,noise=.002,nf=16)
    o=[rod(RG,[V(0,.130,.080),V(0,.122,.128)],[.020,.003],0xE8A23A,B,5)]+[rock(RG,V(0,.186+dy,.040+dz),(.010,.022,.018),0xD8332A,B,3+i,j=.05) for i,(dy,dz) in enumerate(((0,.022),(.008,.0),(0,-.022)))]+[rock(RG,V(0,.092,.085),(.010,.022,.012),0xD8332A,B,9,j=.05)]+[rock(RG,V(sx*.038,.142,.060),(.007,.010,.010),0x1E1A20,B,11,j=.02) for sx in(-1,1)]
    s.mesh([m]+o,.3,dist=.2);return s.save('hen_head')
BODY=dict(hewer=(hewer,1.16),wife=(wife,1.16),kid=(kid,1.42));STONES=dict(block0=block0,block1=block1,hen_body=hen_body,hen_head=hen_head)
def body(n):
    H,S=load();f,k=BODY[n];m=headscale(H,keyed(f(H,S)),k);return n,write_model(f'{OUT}/dw_{n}.bytes',H,relief(m),'human',2.0 if n!='kid' else 2.08,{})
def make(n): return body(n) if n in BODY else wear(n) if n in WEAR else STONES[n]()
# Для просмотра: те же пары цветов, что Models.Dweller даёт в игре
DYES=dict(hewer=((0x4E8C6A,0xE2B04A),(0x5A7A9C,0xE8DCC0),(0x8E3E38,0xF0EDE6),(0x2E9C94,0xE4582A),(0x6E5C74,0xE87A2E),(0x5A6E64,0xB8A4D8)),wife=((0xC8553A,0xF2C23A),(0x7C5AA4,0xE8C25A),(0x3E6EA8,0xF4F0E8),(0xD8466E,0xF2C65A),(0xA83A32,0xE8A83C),(0x5E4A86,0x9CD8C0)),kid=((0x3E86B8,0xE4582A),(0xB8683E,0x5AB0C8),(0xC23B2E,0xF0EDE6),(0xE8A23A,0x2E8A8C),(0x5A6E8A,0xE87A2E),(0x4A7A8A,0xC8B04A)))
def look(a):
    """человек целиком, в цветах земли, с шапкой и инструментом: look ПАПКА"""
    T,n,land=a;H,S=load();f,k=BODY[n];m=headscale(H,keyed(f(H,S)),k);parts=[m]
    for w in dict(hewer=(f'cap{land}','hammer' if land in(1,4) else 'axe'),wife=('broom',),kid=('sword',))[n]:
        q=keyed(M.join(flatl([WEAR[w](H)])))
        if w[:3]=='cap': c=np.array((0,1.55,.01));q.v=c+(q.v-c)*1.16
        parts.append(q)
    m=M.join(parts)
    for e,col in zip((1.2,2.2),DYES[n][land]): i=abs(m.em-e/255)<1e-4;m.fc[i]=hexc(col)*m.fc[i]/.863;m.cc=m.own('cc');m.cc[i]=hexc(col)*m.cc[i]/.863;m.em[i]=0
    return write_model(f'{T}/{n}{land}.bytes',H,m,'human',2.0,{})
if __name__=='__main__':
    if sys.argv[1:2]==['look']:
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(look,[(sys.argv[2],n,k) for n in BODY for k in range(6)])))
        sys.exit()
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:] or [*BODY,*WEAR,*STONES]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
