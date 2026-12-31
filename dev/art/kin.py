"""Лица, волосы и бороды жителей у костров и трёх героев: Грома, Клыка, Севера. Пряди, косы и бусины берёт из coifs.py; борода ходит за челюстью (hang в mien.py)."""
from coifs import *
from mien import visage,hang
hang_=hang
def hang(r,m):
    if isinstance(m,Tress): m.hang=True;return m
    return hang_(r,m)
soft_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def jaw(a,k=0.,h=0.):
    """точка на челюсти: a от −1 (правое ухо) через подбородок до 1, k — ряд от нижнего края к щеке, h — над кожей"""
    t=np.radians(a*88);d=V(np.sin(t),0,np.cos(t));q=abs(a);return V(0,1.594+.062*q**2.2+k*.032*soft_(.22,.52,q),.026)+d*V(.076-.004*k,1,.074+.004*k)+d*h
def base_(r,col,w=1.):
    """подложка под прядями бороды, чтобы не просвечивала кожа"""
    return sculpt(r,[ell((0,1.578,.058),(.066*w,.034,.044),col,'Head',k=.03)]+[ell((s*.072,1.622,.040),(.013,.044,.034),col,'Head',k=.02) for s in(-1,1)],.0095,200,crease=60,jit=0.)
def whiskers(r,tip,cols,w=.022,n=(9,8),k=(0.,1.),out=.020,wave=0.,shape=(.55,.95,1.,.92,.74,.44,.04),span=.94,t=.55,skip=.30,m=7,seed=0):
    """ряды прядей по челюсти: tip(a, ряд) — куда приходит конец пряди. Ряд у щёк не закрывает рот: skip — сколько места ему оставить"""
    o=[]
    for q,(num,kk) in enumerate(zip(n,k)):
        for i,a in enumerate(np.linspace(-span,span,num)):
            if q and abs(a)<skip: continue
            p=jaw(a,kk,-.004);e=V(*tip(a,q));d=unit_(p*[1,0,1]-V(0,0,.02));mid=p*.55+e*.45+d*(out+.008*q);b=p+d*(.010+.006*q)-V(0,.008,0);s=np.sin(i*2.1+q)*wave
            o.append(lock(r,[p,b,mid+V(s,0,0),e],w*(1.-.10*q),cols,n=m,t=t,shape=shape,out=(0,1.66,-.03),seed=seed+i+20*q))
    return o
def tache(r,ends,cols,w=.0125,seed=0,z=.121,shape=(.60,1.,1.,.80,.52,.05)):
    """усы: ends — концы прядей левой половины, правая зеркальна"""
    o=[]
    for i,(x,y,zz,k) in enumerate(ends):
        for s in(-1,1): o.append(lock(r,[V(s*.002,1.6440-.004*i,z-.002*i),V(s*(.022+.004*i),1.6420-.007*i,z-.002),V(s*x*.72,1.634*.45+y*.55+.003,zz+.010),V(s*x,y,zz)],w*k,cols,n=7,t=.62,shape=shape,out=(0,1.640,.02),seed=seed+i*2+(s>0)))
    return o
def under_hat(r,azs,y,w,cols,el=30,top=True,wave=0.,low=1.62):
    """волосы ниже края шапки: по бокам и сзади. y — докуда, число или функция от азимута"""
    o=[cap_(r,cols[0],60,low,tris=300)] if top else []
    for i,az in enumerate(azs):
        t=np.radians(az);e=y(az) if callable(y) else y;s=np.sin(i*1.7)*wave;m=(1.690+e)/2;o.append(lock(r,[on(az,el,.004),on(az,4,.012),V(np.sin(t)*.108+s,m,np.cos(t)*.112-.010),V(np.sin(t)*.098-s*.5,e+.012*(i%2),np.cos(t)*.110-.014)],w,cols,n=7,shape=(.6,1.,1.,.95,.80,.50,.05),seed=60+i))
    return o
def both(f): return [x for s in(-1,1) for x in flatl([f(s)])]
FACES_=dict(
    miron=(0xF4C29A,dict(hair=0xF0ECE4,iris=0x5A8FB8,sock=.20,old=1.,brow=1.9,browy=-.001,arch=.9,tilt=-6,nose=1.34,bridge=1.12,tip=-.002,fat=.5,smile=1.1,blush=1.1,low=20.,lid=21.)),
    rada=(0xEDB48C,dict(fem=1,hair=0x3A1E18,iris=0x5FA84A,sock=.22,smile=.35,tilt=7,arch=.7,brow=.92,eyes=1.02,lid=20.,slant=2.6,jaw=.98,chin=1.05,wide=1.03,bone=.005,cheek=1.08,fat=.25,nose=.86,bridge=.96,mouth=.96,lips=.90,long=.25,blush=.55,wing=.9)),
    marta=(0xF0B48C,dict(fem=1,hair=0x8A3E1C,iris=0x4F9AD0,sock=.20,smile=1.3,tilt=-5,arch=1.2,brow=.85,eyes=1.08,fat=1.35,jaw=1.03,chin=1.12,wide=1.06,long=-.5,nose=.96,bridge=1.12,tip=.004,mouth=1.08,lips=.82,old=.12,frec=16,blush=1.35)),
    toivo=(0xF2BE98,dict(hair=0xB96A2A,iris=0x4A9AD0,sock=.18,nose=1.06,bridge=.95,smile=.8,brow=1.35,tilt=4,blush=1.2,jaw=1.02,cheek=1.05)),
    zarina=(0xB07248,dict(fem=1,hair=0x120C10,iris=0xA8742A,sock=.30,wing=1.6,lash=6.6,smirk=.8,smile=1.0,tilt=3,arch=1.6,brow=.72,eyes=1.14,slant=3.8,jaw=.90,chin=.86,wide=1.03,bone=.004,fat=.55,nose=.86,bridge=.92,tip=-.001,mouth=.94,lips=1.2,lip=0xB23A4A,blush=.8,scars=[([(.0315,1.6385),(.0330,1.6390),(.0345,1.6385)],.0019,0x3A1E16)])),
    kuzma=(0xCB8A5C,dict(hair=0x2A2024,iris=0x8A6A3A,sock=.24,old=.5,fat=.8,nose=1.42,bridge=1.22,brow=1.9,tilt=9,jaw=1.14,cheek=1.10,wide=1.05,ridge=1.05,browy=.001)),
    savva=(0xE4B794,dict(hair=0xC9C6BE,iris=0x7A9AAA,sock=.42,old=1.,brow=1.5,tilt=-9,arch=.4,nose=1.22,bridge=.82,tip=-.003,smile=-.1,cheek=1.16,bone=.006,lid=15,blush=.35,jaw=.92,chin=.9,long=.9,fat=0.)),
    hewer=(0xD9A27A,dict(low_=True,hair=0x5A3820,iris=0x6A7A4A,sock=.18,smile=.8,tilt=2,brow=1.4,nose=1.2,bridge=1.1,fat=.5,jaw=1.08,cheek=1.05,blush=.8)),
    wife=(0xEDBE98,dict(low_=True,fem=1,hair=0x6A3A20,iris=0x5A8AB0,sock=.18,smile=1.2,tilt=-3,brow=.9,eyes=1.08,fat=.9,wide=1.03,chin=1.02,mouth=1.05,lips=.95,blush=1.1)),
    kid=(0xF0C09C,dict(low_=True,hair=0xA86A2C,iris=0x6A9AC8,sock=.10,smile=1.2,tilt=-4,brow=.8,jaw=.92,chin=.62,fat=1.5,wide=1.05,nose=.60,eyes=1.34,blush=1.3,ridge=.5,lips=.6)),
    grom=(0xEBAC7E,dict(hair=0x9A4414,iris=0x3E86C8,rad=25.,lid=12.,low=14.,sock=.22,old=.35,nose=1.36,bridge=1.16,tip=.002,jaw=1.10,cheek=1.10,wide=1.05,ridge=1.1,brow=1.75,tilt=10,fat=.7,blush=1.0,smile=.5,scars=[([(.0200,1.7520),(.0265,1.7400),(.0300,1.7290)],.0022,0xC87A5A)])),
    klyk=(0xC08458,dict(hair=0x1E181C,iris=0xE8A02A,sock=.30,old=.30,stub=.55,nose=1.10,bridge=1.06,tip=-.003,jaw=1.02,chin=1.12,cheek=1.08,bone=.006,wide=1.02,brow=1.15,tilt=14,arch=.6,slant=3.0,eyes=1.04,rad=26.,lid=12.5,low=14.,smirk=0.,smile=.2,long=.45,fat=.1,blush=.4,scars=[([(-.0560,1.7660),(-.0530,1.7520),(-.0500,1.7400)],.0034,0x8E4636),([(-.0420,1.6640),(-.0385,1.6500),(-.0360,1.6370)],.0034,0x8E4636)])),
    sever=(0xBEDCF4,dict(hair=0xF4FAFF,iris=0x2F9FE8,sock=.18,old=.85,nose=1.20,bridge=.92,tip=-.004,jaw=.96,chin=.95,cheek=1.12,bone=.005,wide=1.02,ridge=1.05,brow=1.2,tilt=6,rad=26.,lid=15.,low=16.,long=.6,fat=0.,blush=.42,lip=0x9AA6C0,smile=.5)))
def face(r,n):
    sk,f=FACES_[n];return visage(r,sk,**f)
def miron(r):
    """длинная белая борода волной и пушистые усы, седые волосы до плеч"""
    a,b,d=0x958F84,0xCBC5B9,0xF2EEE4;c=[a,b,b,d];L=lambda x,q:(x*.052*(1+.4*q),(1.335+.030*abs(x*9%1-.5) if not q else 1.415)+.150*abs(x)**1.6,.140-.045*abs(x)+.006*q)
    o=[base_(r,a)]+whiskers(r,L,c,.0235,(9,8),wave=.009,out=.034,m=9)+tache(r,[(.060,1.560,.106,1.05),(.082,1.592,.088,1.0)],[b,d,d])
    return [face(r,'miron')]+[hang(r,x) for x in o]+under_hat(r,(64,84,104,126,150,180,210,234,256,276,296),lambda z:1.515 if 100<z<260 else 1.560,.026,[0x9A968C,0xC8C4BA,0xE8E4DA],wave=.006)
def toivo(r):
    """рыжая борода, заплетённая в две косы с кольцами, густые усы"""
    a,b,d=0x8A4218,0xD27A2E,0xF2A850;c=[a,b,b];L=lambda x,q:(np.sign(x or 1)*(.022+.020*abs(x)),1.508+.075*abs(x)**1.5+.030*q,.122-.040*abs(x)+.004*q)
    o=[base_(r,a)]+whiskers(r,L,c,.0240,(8,8),out=.026,shape=(.55,.95,1.,.95,.85,.70,.40))+tache(r,[(.056,1.580,.108,1.15),(.078,1.612,.092,1.15)],[b,d,d])
    for s in(-1,1): o+=[bead(r,V(s*.028,1.508,.126),V(0,1,-.1),.0165,0xC9D2DC,'Head',.9)]+braid(r,[V(s*.028,1.512,.125),V(s*.031,1.462,.172),V(s*.034,1.385,.190),V(s*.034,1.335,.182)],.0200,[b,0xB45E20],n=5,end=0xD9A23A,tip=[b,d],out=(0,1.44,-.02))
    return [face(r,'toivo')]+[hang(r,x) for x in o]+under_hat(r,(96,118,142,166,194,218,242,264),1.585,.028,[a,0xA8581E,b])
def kuzma(r):
    """широкая чёрная борода лопатой с седой прядью, прямые усы, серьга"""
    a,b,d=0x1A1416,0x382C30,0x5A4A4E;c=[a,b,d];cut=(.55,.95,1.05,1.08,1.05,1.,.82);L=lambda x,q:(x*.086*(1+.10*q),1.470+.060*abs(x)**2.4+.018*q,.138-.062*abs(x)+.004*q)
    o=[base_(r,a,1.1)]+whiskers(r,L,c,.0245,(9,8),out=.027,shape=cut)+tache(r,[(.062,1.590,.106,1.25),(.086,1.606,.088,1.20)],[a,b,b]);G=[0x4A4246,0x7A7276,0x968E90]
    for s in(-1,1): o.append(lock(r,[jaw(s*.20,0,.002),jaw(s*.20,0,.018)-V(0,.010,0),V(s*.032,1.545,.150),V(s*.030,1.474,.146)],.0170,G,n=6,shape=cut,out=(0,1.66,-.03),seed=90+s))
    return [face(r,'kuzma')]+[hang(r,x) for x in o]+under_hat(r,(100,124,150,180,210,236,260),1.600,.026,[a,b,0x4A3E42])+[bead(r,V(.112,1.662,-.002),V(0,.2,1),.0095,0xF0C04A,'Head',.45)]
def savva(r):
    """седые бакенбарды, длинные вислые усы и узкая бородка клином"""
    a,b,d=0x7E7A72,0xB2AEA4,0xDCD8CE;c=[a,b,d];o=[]
    for s in(-1,1):
        for i,(x,y,z,ey) in enumerate(((.092,1.690,.022,1.628),(.090,1.668,.034,1.604),(.084,1.648,.050,1.588),(.076,1.630,.064,1.578))): o.append(lock(r,[V(s*(x-.006),y,z),V(s*(x+.008),y-.020,z+.004),V(s*(x+.012),(y+ey)/2-.010,z+.002),V(s*(x+.004),ey-.018,z+.006)],.0170,c,n=6,t=.6,shape=(.5,1.,1.,.85,.5,.05),out=(0,1.66,0),seed=i+5*(s>0)))
    for i,x in enumerate((-.022,-.011,0,.011,.022)): o.append(lock(r,[V(x,1.594,.094-.3*abs(x)),V(x*1.3,1.578,.112-.3*abs(x)),V(x*1.0,1.52,.128),V(x*.25,1.425+.9*abs(x),.140)],.0135,[a,b,d],n=8,t=.7,out=(0,1.6,.02),seed=30+i))
    o+=tache(r,[(.052,1.520,.112,.95),(.044,1.552,.114,.85)],[b,d,d],shape=(.55,.95,1.,.85,.6,.04))
    return [face(r,'savva')]+[hang(r,x) for x in o]+under_hat(r,(70,88,108,130,154,180,206,230,252,272,290),lambda z:1.500 if 100<z<260 else 1.590,.022,[0x7E7A74,0xA8A49C,0xCFCBC2],wave=.004)
def rada(r,c=(0x26120E,0x5A2C1E,0x8A4A30)):
    """волосы собраны в узел на затылке, косая чёлка, у висков по тонкой пряди"""
    a,b,d=c;m=0x452018;knot=V(0,1.745,-.140);o=[cap_(r,m,58,1.645,back=-.004)]
    for i,az in enumerate((-100,-80,-58,-34,-12,12,34,58,80,100)):
        s=np.sign(az);e0=54 if abs(az)<45 else 54-(abs(az)-45)*.80;o.append(lock(r,[on(az,e0,.004),on(az*1.10,min(80,e0+26),.015) if abs(az)<50 else on(az+s*26,e0+6,.014),on(s*(180-(180-abs(az))*.40),46-abs(az)*.12,.015),knot+V(s*.020,-.002,.010)],.0240,[a,m,b],n=7,shape=(.5,.95,1.05,1.,.85,.62,.4),seed=i))
    for i,az in enumerate((-155,-125,125,155)): o.append(lock(r,[on(az,-32,.004),on(az,0,.013),knot+V(np.sign(az)*.016,-.016,.004)],.026,[a,m,b],n=5,shape=(.5,1.,.95,.7,.4),seed=20+i))
    for i,(q,w) in enumerate(((0,.030),(72,.029),(144,.030),(216,.029),(288,.030))):      # узел: пряди закручены по кругу
        t=np.radians(q);f=lambda u,h:knot+V(np.sin(t+u)*.040*h,np.cos(t+u)*.040*h,-.026-.016*(1-h));o.append(lock(r,[f(0,1.15),f(.8,1.25),f(1.6,1.0),f(2.4,.35)],w,[a,b,d,b],n=6,t=.6,shape=(.5,1.,1.1,.9,.5,.2),out=knot+V(0,0,.05),seed=40+i))
    for i,(x,ex,ey,w) in enumerate(((-.052,.020,1.742,.0215),(-.038,.052,1.738,.0225),(-.024,.080,1.718,.0205),(-.060,-.084,1.706,.0185))): o.append(lock(r,[V(x,1.812,.086),V(x*.7+ex*.3,1.818,.112),V(x*.2+ex*.8,1.782,.124-.25*abs(ex)),V(ex,ey,.122-.32*abs(ex))],w,[m,b,b,d],n=7,shape=(.5,.95,1.05,.95,.75,.45,.04),seed=50+i))
    for s in(-1,1): o.append(lock(r,[on(s*72,24,.004),V(s*.100,1.700,.068),V(s*.106,1.640,.076),V(s*.094,1.570,.086)],.0115,[m,b,d],n=7,seed=60+s))
    return [face(r,'rada')]+o
def marta(r,c=(0x7A3414,0xC4602E,0xEE9A58)):
    """круглое веснушчатое лицо, крупные кудри из-под каски и одна толстая коса через левое плечо"""
    a,b,d=c;m=0x9A461E;o=[cap_(r,m,60,1.625)]
    for i,az in enumerate((-68,-86,-106,-128,-152,180,152,128,106)):      # кудри: витки на ветру
        t=np.radians(az);R0=lambda y,k:V(np.sin(t)*.106,y,np.cos(t)*.112-.008)+V(np.cos(t),0,-np.sin(t))*k;e=1.565+.022*(i%2);o.append(lock(r,[on(az,26,.006),on(az,2,.018),R0(1.665,.016),R0(1.630,-.014),R0(1.598,.012),R0(e-.010,-.004)],.0235,[a,m,b,b,d],n=11,t=.60,shape=(.5,.9,1.,1.,.95,1.,.90,.95,.75,.45,.05),seed=i))
    for s,L in((-1,((.072,1.722,.100),(.090,1.672,.080))),(1,((.066,1.728,.104),(.090,1.700,.080)))):
        for i,(x,y,z) in enumerate(L): o.append(lock(r,[V(s*.010,1.800,.112),V(s*(x*.55),1.782,.122),V(s*x*.98,(1.782+y)/2,z+.012),V(s*x,y,z),V(s*(x-.012),y-.010,z+.010)],.0165,[m,b,b,d],n=8,t=.55,seed=20+i+3*(s>0)))
    B=[('Head',0),('Head',.10),('Chest',.72),('Chest',1.)];o+=[lock(r,[on(az,22,.010),on(az-4,-4,.022),V(.112,1.650,.020)],.026,[a,m,b],n=5,shape=(.5,1.,1.,.8,.5),seed=30+i) for i,az in enumerate((84,104,124))]
    o+=braid(r,[V(.108,1.668,.016),V(.130,1.590,.050),V(.132,1.480,.106),V(.112,1.370,.146),V(.100,1.265,.156)],.0390,[b,0xA84C22],n=8,bone=B,end=0x3E9BD0,tip=[b,d],out=(0,1.40,-.05),k=.64)
    return [face(r,'marta')]+o
def zarina(r,c=(0x100A0E,0x2E1E26,0x5C3C44)):
    """чёрные локоны из-под платка, стрелки, родинка и серьги с монетами"""
    a,b,d=c;m=0x20141A;o=[cap_(r,m,60,1.63,fat=-.002)]
    for s in(-1,1):
        for i,(x0,el,x,z,w) in enumerate(((4,66,.070,.100,.0190),(18,60,.088,.082,.0195))): o.append(lock(r,[on(s*x0,el,.008),on(s*(x0+20),el-14,.018),V(s*x*.95,1.735,z+.008),V(s*x,1.690+.014*i,z)],w,[m,b,d],n=7,shape=(.4,.9,1.,1.,.8,.5,.05),seed=i+3*(s>0)))
        for i,(x,z,y,w) in enumerate(((.094,.070,1.440,.0190),(.082,.092,1.505,.0165))):
            p=[on(s*66,24,.004),V(s*.094,1.700,.078)]+[V(s*(x+.016*np.sin(k*1.7+i*2)),yy,z+.012*k+.014*np.cos(k*1.7+i*2)) for k,yy in enumerate(np.linspace(1.645,y,5))];o.append(lock(r,p,w,[m,b,b,d],n=13,t=.6,shape=(.4,.8,1.,1.,.95,1.,.9,1.,.85,.9,.7,.4,.04),seed=10+i+3*(s>0)))
        o+=[bead(r,V(s*.103,1.652,.040),V(0,1,0),.0060,0xE0B04A,'Head',1.2),bead(r,V(s*.104,1.628,.042),V(.2*s,0,1),.0155,0xFFD060,'Head',.16)]
    f=face(r,'zarina');return [f]+o
# ---------- люди посёлков: те же пряди, но крупнее и проще, в кадре их несколько сразу ----------
def hewer(r):
    """каштановая борода лопатой и короткие волосы под шапку"""
    a,b,d=0x4A2C18,0x70462A,0x96643E;c=[a,b,d];L=lambda x,q:(x*.074,1.490+.070*abs(x)**2.+.03*q,.134-.056*abs(x)+.004*q)
    o=[base_(r,a)]+whiskers(r,L,c,.0300,(6,6),out=.026,shape=(.55,1.,1.05,.95,.70,.10),m=5)+tache(r,[(.070,1.600,.100,1.7)],[b,d,d])
    return [face(r,'hewer')]+[hang(r,x) for x in o]+[cap_(r,a,62,1.640,tris=200)]+[lock(r,[on(z,58,.004),on(z,20,.014),on(z,-22,.008)],.034,c,n=5,shape=(.6,1.,1.,.7,.10),seed=i) for i,z in enumerate((84,112,146,180,214,248,276))]+[lock(r,[on(z,84,.006),on(z*.8,62,.016),on(z*1.5+18,36,.010)],.032,c,n=5,shape=(.5,1.,1.,.7,.08),seed=20+i) for i,z in enumerate((-52,-18,18,50))]
def wife(r):
    """пробор под платком, волна у каждой щеки"""
    a,b,d=0x5A2E18,0x8A4E2A,0xB87444;c=[a,b,d];o=[cap_(r,a,60,1.66,tris=180,fat=-.004)]
    for s in(-1,1): o+=[lock(r,[on(s*3,64,.006),on(s*26,48,.018),on(s*62,20,.015),on(s*82,-6,.010)],.032,c,n=6,shape=(.4,1.,1.,.9,.6,.08),seed=s+3),lock(r,[on(s*64,26,.006),V(s*.094,1.690,.070),V(s*.102,1.620,.072),V(s*.080,1.545,.082)],.0190,c,n=6,shape=(.5,1.,1.,.9,.6,.05),seed=s+8)]
    B=[('Head',0),('Head',.10),('Chest',.72),('Chest',1.)];o+=[lock(r,[on(az,22,.010),on(az-4,-4,.022),V(.112,1.650,.020)],.026,[a,b,d],n=5,shape=(.5,1.,1.,.8,.5),seed=30+i) for i,az in enumerate((84,104,124))]
    o+=braid(r,[V(.108,1.668,.016),V(.134,1.590,.050),V(.142,1.480,.120),V(.126,1.370,.172),V(.112,1.255,.176)],.0400,[b,0x74401F],n=8,bone=B,end=0xE8B04A,tip=[b,d],out=(0,1.40,-.05),k=.64)
    return [face(r,'wife')]+o
def kid(r):
    """соломенные вихры: крупные пряди от макушки во все стороны, концы торчат"""
    a,b,d=0xB87A32,0xDC9C46,0xF4C870;c=[a,b,b,d];o=[cap_(r,0xC88A3C,56,1.625,tris=240,fat=.006)]
    for i,(az,e,h) in enumerate(((-72,-10,.026),(-98,-22,.024),(-128,-34,.024),(-156,-42,.020),(180,-38,.026),(156,-44,.020),(128,-32,.024),(98,-20,.024),(72,-8,.026))): o.append(lock(r,[on(az,72,.004),on(az,44,.020),on(az,12,.022),on(az+(8 if i%2 else -8),e,h)],.034,c,n=6,shape=(.55,1.,1.1,1.,.62,.04),seed=i))
    for i,(az,az2,e,h) in enumerate(((-30,-56,16,.034),(-8,-30,6,.026),(16,2,18,.036),(40,30,6,.028))): o.append(lock(r,[on(az+20,86,.004),on(az,64,.026),on((az+az2)/2,38,.028),on(az2,e,h)],.031,c,n=6,shape=(.55,1.,1.1,1.,.62,.04),seed=20+i))
    for i,(az,e0,e1,h) in enumerate(((160,60,70,.030),(200,64,58,.026),(20,72,58,.030),(-60,74,52,.028),(90,76,50,.028))): o.append(lock(r,[on(az+(170 if i<2 else 185),84,.004),on(az,min(88,e0+20),.022),on(az,(e0+e1)/2,.036),on(az,e1-22,h)],.034,[b,b,d],n=6,shape=(.6,1.,1.1,.95,.55,.04),seed=30+i))
    return [face(r,'kid')]+o
# ---------- трое героев: борода Грома, волчья грива Клыка, иней Севера ----------
def grom(r):
    """огненная борода: посередине толстая коса с золотым кольцом, по бокам густые пряди; закрученные усы, две косицы от висков"""
    a,b,d=0x6E260E,0xC64A18,0xEE7E32;m=0x96380F;c=[a,b,b,d];L=lambda x,q:(x*.094*(1+.10*q),1.430+.120*abs(x)**1.5+.020*q,.146-.070*abs(x)+.006*q)
    o=[base_(r,a,1.1)]+whiskers(r,L,c,.0265,(8,8),out=.034,t=.60,m=8)+tache(r,[(.070,1.588,.112,1.45)],[m,b,d])
    for s in(-1,1): o.append(lock(r,[V(s*.004,1.6440,.124),V(s*.034,1.6360,.126),V(s*.074,1.6180,.116),V(s*.112,1.6230,.098),V(s*.126,1.6500,.090),V(s*.114,1.6640,.094)],.0165,[m,b,d,d],n=10,t=.70,shape=(.55,.95,1.05,1.,.85,.62,.40,.06),out=(0,1.60,.02),seed=70+s))
    o+=braid(r,[V(0,1.560,.128),V(0,1.490,.176),V(0,1.400,.200),V(0,1.330,.198)],.0370,[b,0xD65A1E],n=6,end=0xD8A03A,tip=[b,d,d],out=(0,1.44,-.02),k=.66);o.append(bead(r,V(0,1.452,.190),V(0,1,-.18),.0330,0xF0B83A,'Head',.42))
    h=[cap_(r,m,58,1.625)]
    for i,(az,to,e) in enumerate(((-62,-98,34),(-40,-84,46),(-18,-40,60),(4,28,62),(26,62,54),(46,86,44),(64,98,34))):      # ото лба назад
        s=1 if to>0 else -1;w=180-abs(to)*.62;h.append(lock(r,[on(az,e,.003),on(az+(to-az)*.25,min(80,e+18),.022),on(s*(90+w*.28),76,.028),on(s*w,54,.026),on(s*(w+4),22,.030)],.0320,[a,m,b,d],n=9,t=.55,shape=(.45,.95,1.05,1.05,1.,.9,.7,.4,.05),seed=i))
    for i,az in enumerate((100,122,146,170,190,214,238,260)):
        t=np.radians(az);e=1.545-.030*(i%2)+.030*abs(abs(az-180)/80);h.append(lock(r,[on(az,52,.008),on(az,16,.020),V(np.sin(t)*.112,1.655,np.cos(t)*.116-.014),V(np.sin(t)*.112,e,np.cos(t)*.128-.022)],.0330,c,n=8,t=.50,shape=(.6,1.,1.05,1.,.9,.7,.42,.05),seed=30+i))
    B=[('Head',0),('Head',.18),('Chest',.85),('Chest',1.)]
    for s in(-1,1): h+=braid(r,[V(s*.100,1.704,.052),V(s*.112,1.640,.066),V(s*.126,1.560,.098),V(s*.124,1.470,.140),V(s*.114,1.395,.158)],.0190,[b,m],n=8,bone=B,end=0xF0B83A,tip=[b,d],out=(0,1.45,-.05))
    return [face(r,'grom')]+[hang(r,x) for x in o]+h
def klyk(r):
    """чёрная волчья грива назад с двумя седыми прядями, баки, короткая бородка и косица с клыком"""
    a,b,d=0x120E12,0x2E252B,0x5A4C54;g=[0x3A3438,0x7E777A,0xB8B0AE];c=[a,b,b,d];o=[cap_(r,0x1C161A,49,1.630)]
    for i,(az,e,k) in enumerate(((-66,24,0),(-46,37,1),(-24,48,0),(-4,51,0),(16,49,0),(36,42,1),(58,30,0))):      # ряд ото лба: приподнят и зачёсан назад
        s=np.sign(az);o.append(lock(r,[on(az,e-5,.002),on(az*.98,min(80,e+12),.040),on(az*1.30+s*4,min(84,e+34),.050),on(s*(180-(180-abs(az))*.55),58,.036),on(s*(180-(180-abs(az))*.45),40,.034+.010*k),on(s*(180-(180-abs(az))*.42),14 if k else 26,.046)],.0270 if k else .0260,g if k else c,n=10,t=.62,shape=(.55,1.,1.08,1.05,1.,.9,.72,.5,.28,.04),seed=i))
    for i,(q,w) in enumerate((([on(14,60,.010),on(24,58,.052),on(38,44,.056),on(50,26,.044),V(.098,1.700,.084),V(.104,1.668,.082)],.0125),([on(8,58,.008),on(16,54,.050),on(28,42,.054),on(38,26,.042),on(44,12,.030)],.0095),([on(-40,48,.010),on(-52,46,.048),on(-64,30,.046),V(-.112,1.700,.060),V(-.116,1.650,.062)],.0120))): o.append(lock(r,q,w,c,n=9,t=.6,shape=(.45,.9,1.05,1.,.85,.62,.36,.04),seed=90+i))      # выбились вперёд через повязку
    for i,(az,e) in enumerate(((-108,40),(-134,48),(-160,52),(174,54),(150,50),(124,44),(102,36))):      # второй ряд: клочья на темени и затылке
        o.append(lock(r,[on(az,min(84,e+30),.008),on(az,e+6,.028),on(az,e-22,.032),on(az+(9 if i%2 else -9),e-46,.054)],.0270,c,n=7,t=.66,shape=(.5,1.,1.08,1.,.8,.45,.04),seed=20+i))
    for i,az in enumerate((94,112,132,154,180,206,228,248,266)):      # низ гривы торчит над воротником
        t=np.radians(az);e=1.568-.034*(i%2)-.020*np.cos(np.radians(az-180));o.append(lock(r,[on(az,22,.006),on(az,-4,.020),V(np.sin(t)*.106,1.640,np.cos(t)*.114-.014),V(np.sin(t+.10*(-1)**i)*.128,e,np.cos(t)*.162-.018)],.0260,g if i in(3,6) else c,n=7,t=.55,shape=(.6,1.,1.05,.95,.75,.45,.04),seed=40+i))
    k=[]
    for s in(-1,1):
        for i,(x,y,z,ey) in enumerate(((.092,1.700,.022,1.632),(.089,1.676,.036,1.606),(.083,1.652,.052,1.586))): k.append(lock(r,[V(s*(x-.006),y,z),V(s*(x+.006),y-.020,z+.004),V(s*(x+.009),(y+ey)/2-.006,z+.003),V(s*(x+.002),ey-.006,z+.010)],.0150,[a,b,d],n=6,t=.55,shape=(.5,1.,1.,.85,.5,.05),out=(0,1.66,0),seed=60+i+5*(s>0)))
        k.append(lock(r,[V(s*.003,1.6420,.122),V(s*.026,1.6370,.118),V(s*.042,1.6180,.108),V(s*.040,1.5960,.104)],.0072,[a,b,b],n=6,t=.6,out=(0,1.64,.02),seed=70+s))
    for i,x in enumerate((-.024,-.012,0,.012,.024)): k.append(lock(r,[V(x,1.600,.096-.3*abs(x)),V(x*1.25,1.584,.114-.3*abs(x)),V(x*.95,1.560,.124-.2*abs(x)),V(x*.40,1.522+.5*abs(x),.128)],.0125,[a,b,d],n=6,t=.7,out=(0,1.6,.02),seed=80+i))
    B=[('Head',0),('Head',.25),('Chest',.95),('Chest',1.)]
    q=braid(r,[V(.098,1.694,.046),V(.110,1.640,.062),V(.122,1.575,.086),V(.124,1.510,.112)],.0125,[b,0x4A3E46],n=6,bone=B,end=0x9A2B33,out=(0,1.45,-.05));e=V(.124,1.500,.115);w=weights(r,B,[1.])[0];q.append(lock(r,[e,e+V(.002,-.016,.004),e+V(.001,-.034,.002),e+V(-.004,-.048,-.006)],.0090,[0xC8B48A,0xF4ECD8,0xFFFFFF],n=5,t=.9,shape=(.8,1.,.8,.45,.05),bone=w,out=e-V(0,0,1),seed=9))
    return [face(r,'klyk')]+o+[hang(r,x) for x in k]+q
def pelt(r,yr,W,Z,D,h0=0.):
    """большая борода одной волной: точка на её поверхности. a — от правого уха к левому, v — от челюсти к кольцу, h — над поверхностью"""
    u=np.linspace(0,1,len(W));f=lambda A,v:np.interp(v,u,A)
    def at(a,v,h=0.):
        t=np.radians(np.clip(a,-1,1)*88);y=(1.596+.060*abs(a)**2.2)*(1-v)+yr*v;d=V(np.sin(t),0,np.cos(t));return V(d[0]*f(W,v),y,f(Z,v)+d[2]*f(D,v))+d*(h+h0)
    return at
def sever(r):
    """густая белая борода одной волной до ледяного кольца на груди и кисть под ним, длинные усы, кустистые брови, волнистые волосы по плечам"""
    a,b,d,e=0x9DB6D2,0xCFDDEC,0xF3F7FB,0xDDF1FA;c=[a,b,d,d,b];g=[b,d,d,d,e];yr=1.408
    at=pelt(r,yr,(.076,.095,.099,.090,.071,.048,.027),(.030,.042,.062,.084,.104,.122,.138),(.074,.082,.082,.072,.056,.040,.024));o=[base_(r,b,1.1)]
    def strand(a0,a1,v0,v1,h,w,cols,am=.0,ph=0.,n=9,m=7,shape=(.60,1.,1.05,1.02,.96,.86,.70,.50),out=None,seed=0,keep=False,t=.55):
        p=[at(a0+(a1-a0)*u**.9+am*np.sin(u*np.pi*2.+ph)*np.sin(u*np.pi)**.5,v0+(v1-v0)*u,-.004+(h+.004)*min(1,u*4)*(1-.35*u)) for u in np.linspace(0,1,m)];q=lock(r,p,w,cols,n=n,t=t,shape=shape,out=out or (0,1.56,.02),seed=seed);q.keep=keep;return q
    for i,x in enumerate(np.linspace(-.92,.92,9)): o.append(strand(x,x*.80,.02,1.,.000,.0265,c,.10,i*1.3,n=10,seed=i,keep=True))                      # нижний слой: сплошная масса
    for s in(-1,1):
        for i,(x0,x1,v0,v1,h,w,am,ph,k) in enumerate(((.97,.86,-.16,.96,.008,.0235,.05,.2,0),(.82,.62,-.20,1.02,.013,.0245,.09,.5,0),(.62,.36,-.12,1.02,.011,.0235,.11,.8,0),(.42,.14,-.02,1.02,.015,.0225,.12,1.1,0),(.20,.42,.04,1.02,.010,.0205,.12,1.4,0))):      # верхний слой: крупные волны внахлёст
            o.append(strand(s*x0,s*x1,v0,v1,h,w,g if i%2 else c,am*s,ph,n=13,seed=20+i+7*(s>0)))
        for i,(x0,x1,v0,v1,h,w) in enumerate(((.98,1.,-.10,.62,.018,.0155),(.86,1.,.02,.80,.020,.0150))):      # выбившиеся: кончики в стороны
            o.append(strand(s*x0,s*x1,v0,v1,h+.006,w,g,.10*s,i*2.,n=9,shape=(.45,.95,1.05,1.,.85,.60,.34,.04),seed=40+i+5*(s>0)))
    o+=[lock(r,[V(x,1.6085,.102-.2*abs(x)),V(x*1.3,1.592,.124-.2*abs(x)),V(x*1.5+.004,1.556,.150),V(x*1.1-.003,1.505,.170),V(x*.5,1.450,.172)],.0150,g,n=9,t=.55,shape=(.40,.95,1.05,1.,.85,.60,.30,.04),out=(0,1.55,.02),seed=60+i) for i,x in enumerate((-.017,0,.017))]      # из-под губы
    for i,(q,w) in enumerate((((( .003,1.6470,.1215),(.024,1.6440,.1250),(.052,1.6270,.1200),(.070,1.5920,.1190),(.070,1.5480,.1360),(.056,1.5020,.1530)),.0155),(((.003,1.6430,.1210),(.022,1.6390,.1260),(.044,1.6200,.1250),(.055,1.5840,.1310),(.050,1.5450,.1480),(.034,1.5050,.1630)),.0145),(((.004,1.6500,.1200),(.028,1.6500,.1230),(.060,1.6380,.1120),(.086,1.6060,.0980),(.098,1.5680,.0980),(.094,1.5350,.1080)),.0140))):      # усы: дугой вокруг рта, вливаются в бороду
        for s in(-1,1): o.append(lock(r,[V(s*x,y,z) for x,y,z in q],w,[b,d,d,d],n=10,t=.60,shape=(.45,.95,1.08,1.08,1.,.82,.50,.05),out=(0,1.61,.01),seed=70+i*2+(s>0)))
    Z=V(0,yr,.158);o.append(bead(r,Z,V(0,1,-.10),.0325,0x8FDDF2,'Head',.44))
    for i,(x,ex,ey,w) in enumerate(((-.016,-.034,1.262,.0165),(.016,.032,1.275,.0165),(0,-.004,1.228,.0185),(-.008,-.014,1.244,.0155),(.009,.018,1.236,.0155))): z=.006*(i>1);o.append(lock(r,[Z+V(x*.8,.004,z-.004),Z+V(x*1.9,-.040,.012+z),V(ex*1.25+x*.4,(yr+ey)/2-.020,.176+z),V(ex*.9,ey+.040,.176+z),V(ex*.55,ey,.170+z)],w,[b,d,d,e],n=9,t=.6,shape=(.62,.98,1.1,1.08,.92,.66,.34,.04),out=(0,1.33,.05),seed=80+i))
    for s in(-1,1):
        for i,(x,y,ex,ey,w) in enumerate(((.013,1.7235,.058,1.7425,.0088),(.026,1.7275,.082,1.7465,.0100),(.042,1.7335,.104,1.7430,.0092))):      # брови: три длинные пряди от переносицы к виску, концы уходят за край лица
            zz=lambda q:.1185-1.9*max(0,q-.022)**1.35;q=lock(r,[V(s*(x+(ex-x)*u),y+(ey-y)*u+.005*np.sin(u*np.pi)*(1+.4*i),zz(x+(ex-x)*u)-.002+.009*min(1,u*3)) for u in(0,.2,.45,.7,1)],w,[b,d,d],n=9,t=.72,shape=(.45,.95,1.08,1.,.80,.46,.04),out=(0,1.70,.02),seed=50+i+6*(s>0));q.keep=True;o.append(q)
    h=[cap_(r,0xC4D4E6,58,1.630)];pt=6
    for s in(-1,1):
        for i,(p,w) in enumerate((([on(pt,66,.012),on(s*30+pt*.6,56,.030),on(s*62,30,.026),V(s*.108,1.678,.052),V(s*.118,1.610,.056),V(s*.108,1.545,.072),V(s*.122,1.480,.098)],.0270),([on(pt,56,.006),on(s*28+pt*.5,46,.020),on(s*54,24,.018),V(s*.100,1.690,.066),V(s*.108,1.640,.070),V(s*.102,1.590,.080)],.0190))): h.append(lock(r,p,w,c,n=11,t=.6,shape=(.42,.88,1.06,1.05,1.,.92,.74,.46,.04),seed=i+4*(s>0)))
        for i,(az,x,z,y,w,ph,f) in enumerate(((74,.116,.040,1.300,.0300,.4,.060),(90,.130,.006,1.270,.0340,2.0,.052),(108,.124,-.036,1.300,.0340,3.6,.012))):
            h.append(lock(r,fall(s,pt,az,x,z,y,.013,ph+(s>0)*.9,f,.026,6,76),w,c,n=14,t=.6,shape=(.35,.8,1.,1.05,1.,1.05,1.,1.05,.98,.96,.80,.50,.04),bone=[('Head',0),('Head',.45),('Chest',.90),('Chest',1.)],seed=10+i+5*(s>0)))
    for i,(az,to) in enumerate(((-36,-142),(-14,-162),(14,162),(36,142),(0,180))): h.append(lock(r,[on(az,58,.004),on(az*1.4,80,.022),on(to,70,.026),on(to,42,.026),on(to,8,.030),V(np.sin(np.radians(to))*.10,1.62,-.142)],.0340,c,n=10,t=.45,shape=(.4,.95,1.05,1.05,1.05,1.,.9,.7,.4,.05),seed=30+i))
    return [face(r,'sever')]+[hang(r,x) for x in o]+h+mane(r,1.215,c,.0350,off=.050)
SCULPT=dict(grom=6400,klyk=6400,sever=9400)      # у кого волосы лепные и сколько треугольников на них; у остальных пряди лентами, их видно только издали
def head(r,n):
    L=flatl(globals()[n](r));return M.join(hair(r,L,SCULPT[n]) if n in SCULPT else [x.flat(r) if isinstance(x,Tress) else x for x in L])
if __name__=='__main__':
    import sys,os;os.environ['OUT']=sys.argv[1];os.makedirs(sys.argv[1],exist_ok=True)
    import hero_defs as D
    H=D.hrig(D.human()[1])
    for n in sys.argv[2:] or list(FACES_): m=D.headscale(H,head(H,n));print(n,len(m.f),D.write_model(f'{sys.argv[1]}/hero_{n}.bytes',H,m,'human',2.,{}))
