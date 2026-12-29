"""Жители у очагов: лесник Мирон, дозорная Рада, рудокоп Марта, следопыт Тойво, караванщица Зарина и кузнец Кузьма.
Лица из исходных моделей (Quaternius), тела из body.py, наряды в smocks.py, шапки, бороды и вещи лепятся здесь. folk.py [имена] собирает только нужных."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from desert import *
import smocks,kin
def ringy(c,r,y,n=12,dz=1.,wob=0,k=3):
    a=np.arange(n)*2*np.pi/n;return np.c_[np.cos(a)*r+c[0],np.full(n,y)+wob*np.cos(a*k+.6),np.sin(a)*r*dz+c[2]]
def fur(H,c,rx,rz,bone,cols,n=13,r=.055,wob=.02,tris=460,seed=1):
    """меховой валик кольцом"""
    m=sculpt(H,[ell((c[0]+rx*np.cos(q),c[1]+wob*np.sin(q*4),c[2]+rz*np.sin(q)),(r*1.12,r*.95,r*1.05),cols[i%len(cols)],bone,k=.022) for i,q in enumerate(np.linspace(0,2*np.pi,n+1)[:-1])],.017,tris,noise=.007,nf=26,seed=seed)
    return ruff(H,m,L=r*1.35,gap=.5,seed=seed)
def beard(H,c1,c2,L=.24,w=.085,mus=None):
    """борода из прядей: рот и нос остаются видны"""
    mus=mus or c2;o=[ell((0,1.566,.062),(w*1.10,.050,.060),c1,'Head',k=.03)]
    for s in(-1,1): o+=[ell((s*.088,1.615,.040),(.024,.055,.042),c1,'Head',k=.025),cone((s*.062,1.560,.082),(s*.072,1.575-L*.58,.120),.040,.012,c2,'Head',k=.022),cone((s*.028,1.550,.100),(s*.034,1.565-L*.86,.142),.044,.012,c1,'Head',k=.022),cone((s*.006,1.634,.126),(s*.080,1.600,.108),.017,.008,mus,'Head',k=.010)]
    return beardy(H,sculpt(H,o+[cone((0,1.550,.104),(-.008,1.565-L,.150),.046,.012,c2,'Head',k=.022)],.0125,680),(c1,c2,mus),L=.4*L+.02)
def sleeves(m,skin,col,hand,x=.590):
    """голые руки исходной модели красит в рукав, кисти в перчатку"""
    c=np.abs(m.v[m.f].mean(1)[:,0]);k=(np.abs(m.fc-hexc(skin)).sum(1)<1e-3)&(c>.17);m.fc[k&(c<x)]=hexc(col);m.fc[k&(c>=x)]=hexc(hand);return m
def cuffs(H,col,trim,r=.05): return [rod(H,[V(s*.36,1.433,.01),V(s*.45,1.425,.018),V(s*.545,1.41,.032),V(s*.56,1.408,.034)],[r*.92,r*1.12,r*1.34,r*1.25],[col,col,trim],'LowerArm'+sd,9,crease=24) for sd,s in(('.L',1),('.R',-1))]
def apron(H,ap,edge,trim,back,wide=1.,out=0.):
    """кожаный фартук на груди и бёдрах; out — насколько низ отходит вперёд, чтобы лечь поверх юбки"""
    v=[];f=[];fc=[];rows=((1.36,.080,.152),(1.24,.105,.150),(1.10,.125,.146),(1.02,.140,.146),(.86,.150,.172),(.70,.155,.190),(.56,.145,.198))
    for y_,w_,z_ in rows:
        for t in np.linspace(-1,1,5): v.append((t*w_*wide,y_,z_*wide-.030*t*t+out*min(1,max(0,(1.10-y_)/.24))))
    for r in range(len(rows)-1):
        for c_ in range(4): a_=r*5+c_;f+=[[a_,a_+5,a_+6],[a_,a_+6,a_+1]];fc+=[hexc(trim if r==len(rows)-2 else ap if c_ in(1,2) else edge)]*2
    v=np.array(v);f=np.array(f);nn=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]]);f=f if nn[2]>0 else f[:,::-1];k_=len(v);v2=np.vstack([v,v-[0,0,.012]]);W=np.zeros((len(v2),len(H.names)));yy=v2[:,1]
    up=np.clip((yy-1.02)/.3,0,1);lo=np.clip((1.02-yy)/.45,0,1)*.62;W[:,H.i('Chest')]=up*.6;W[:,H.i('Torso')]=up*.4;W[:,H.i('Hips')]=(1-up)*(1-lo);mid=1/(1+np.exp(-v2[:,0]*22));W[:,H.i('UpperLeg.L')]=(1-up)*lo*mid;W[:,H.i('UpperLeg.R')]=(1-up)*lo*(1-mid)
    return M(v2,np.vstack([f,f[:,::-1]+k_]),np.array(fc+[hexc(back)]*len(fc)),W/W.sum(1,keepdims=True),None,55)
def lantern(H,c,b,k=1.,glow=0xFFC45A):
    """фонарь висит под точкой c"""
    c=V(*c);I=0x3A3238;o=[rod(H,[c,c-V(0,.05*k,0)],[.006,.006],I,b,5)]
    o.append(loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.05,.012),(.075,.055),(.088,.058))],[0xB9822F,0x8A5E22],b,crease=15));g=loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.09,.040),(.13,.046),(.18,.040))],glow,b,crease=15);g.em[:]=1;o.append(g)
    for i in range(6): a=i*np.pi/3;d=V(np.cos(a),0,np.sin(a));o.append(rod(H,[c-V(0,.086*k,0)+d*.05*k,c-V(0,.186*k,0)+d*.05*k],[.006*k,.006*k],I,b,4))
    o.append(loft(H,[ring(c-V(0,y*k,0),q*k,6) for y,q in((.182,.056),(.196,.060),(.206,.040))],[0x8A5E22,I],b,crease=15));return o
def miron(H,S):
    a=S['a'];dk=0x46532B;fe=0x9A6A40
    b=smocks.miron(H)
    hd=kin.head(H,'miron')
    # войлочная шляпа с пером
    n=16;q=np.arange(n)*2*np.pi/n;br=lambda y,r,w:np.c_[np.cos(q)*r,y+w*np.cos(q*2+.4)+.012*np.sin(q*3),np.sin(q)*r*1.04]
    hat=[loft(H,[br(1.772,.10,0),br(1.758,.245,.022),br(1.772,.255,.024),br(1.792,.150,.006)],[0x4A3826,fe,0x9A6A40],'Head',cap=False,crease=46),loft(H,[br(1.785,.148,0),br(1.84,.140,0),br(1.90,.118,.004),br(1.93,.072,.012),br(1.918,.012,.004)],[fe,fe,0x9A6A40,0x7A4E2B],'Head',cap=False,crease=40),loft(H,[br(1.788,.153,0),br(1.822,.150,0)],0x3E2C1E,'Head',cap=False,crease=40)]
    hat+=[feather(H,V(.135,1.80,.045),V(.35,1,-.42),V(1,0,.3),.26,.040,[0xD9482A,0xFFB627,0xF6EAD0],'Head',seg=3,tip=.6)]
    col=fur(H,(0,1.475,-.004),.112,.098,'Chest',[0x8E7A5E,0xA8937A,0x7A6650],seed=4);cp=cape(H,dk,fe,0x262B18,bot=.50,w0=.16,w1=.29,jag=.09,wrap=.10,z1=-.33,seed=21)
    bag=[sculpt(H,[ell((.165,.93,.055),(.055,.075,.075),0x8A5A33,'Hips',k=.02),ell((.178,.975,.055),(.055,.035,.080),0x6B4427,'Hips',k=.012)],.016,200),loftbox(H,V(.226,.945,.055),.008,.018,.016,GOLD,'Hips')]
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t     # посох с фонарём
    sf=[rod(H,[p(-.95),p(-.6,.012),p(-.2,-.012),p(.2,.012),p(.42,-.006),p(.60,0,.015),p(.71,0,.075),p(.72,0,.155),p(.66,0,.20)],[.016,.021,.020,.022,.021,.021,.019,.015,.008],0x6B4A33,bn,7)]+[rod(H,[p(a-.02),p(a),p(a+.02)],[.024,.029,.024],0xB9822F,bn,7) for a in(-.12,.12)]
    L=[];c=V(0,0,0)
    lt=lantern(H,(0,0,0),bn,1.15)      # фонарь висит вдоль посоха вниз
    B_=np.array([x,z,np.cross(x,z)]).T
    for m in flatl(lt): m.v=(B_@m.v.T).T+p(.665,0,.196);L.append(m)
    return M.join([b,hd,hat,col,cp,bag,sf,L]),springs(True)
def rada(H,S):
    h=S['h'];bl=0x2F5F8A;hair=0x5A2C1C;sk=0xF5C09A
    b=smocks.rada(H)
    hd=kin.head(H,'rada')
    # повязка с медной бляхой
    q=np.arange(14)*2*np.pi/14;bnd=[loft(H,[np.c_[np.cos(q)*rr,1.768+dy+.010*np.sin(q),np.sin(q)*rr*1.06-.004] for dy,rr in((-.020,.125),(-.014,.132),(.014,.132),(.020,.123))],[0xC23B2E,0xD9482A,0xC23B2E],'Head',cap=False,crease=24),rod(H,[V(0,1.772,.128),V(0,1.772,.140)],[.030,.024],0xE0B04A,'Head',8)]
    bnd+=[feather(H,V(s*.03,1.76,-.13),V(s*.25,-1,-.35),V(0,0,-1),.20,.026,[0xD9482A,0xC23B2E],'Tail1',seg=2,tip=1,prof=[1,1]) for s in(-1,1)]
    col=fur(H,(0,1.472,-.006),.118,.102,'Chest',[0xE6E2DA,0xCFC8BC,0xF4F1EA],n=12,r=.058,seed=8)
    cp=cape(H,bl,0xC9D2DC,0x1B3850,bot=.44,w0=.18,w1=.31,jag=.07,seed=23)
    # рог на перевязи и факел в руке
    hn=[rod(H,[V(-.11,1.00,.160),V(-.170,.96,.150),V(-.220,.97,.105),V(-.240,1.025,.055)],[.012,.026,.040,.054],[0x4A3422,0xEBDCC0,0xD8C4A0],'Hips',9,crease=30),rod(H,[V(-.239,1.023,.058),V(-.243,1.032,.047)],[.060,.058],0xE0B04A,'Hips',9)]
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t
    tr=[rod(H,[p(-.26),p(-.23),p(.26)],[.014,.020,.022],0x6B4A33,bn,7),rod(H,[p(.22),p(.26),p(.36),p(.38)],[.026,.044,.050,.030],[0x3A3238,0xB9822F,0x3A3238],bn,8)]
    fl=sculpt(H,[ell(p(.40),(.046,.046,.050),0xFF7A1E,bn,k=.02),cone(p(.40),p(.60,.01),.050,.006,0xFFA02E,bn,k=.03),cone(p(.42,.02),p(.53,.045),.026,.004,0xFFC94A,bn,k=.02),cone(p(.42,-.02),p(.51,-.035),.024,.004,0xFFC94A,bn,k=.02)],.013,150);fl.em[:]=1
    return M.join([b,hd,bnd,col,cp,hn,tr,fl]),springs(True,True,.16)
def marta(H,S):
    h=S['h'];ye=0xF2B632;sk=0xE8AE84;hair=0xC4602E
    b=smocks.marta(H)
    hd=kin.head(H,'marta')
    n=14;q=np.arange(n)*2*np.pi/n;R_=lambda y,r,dz=1.08,z=0:np.c_[np.cos(q)*r,np.full(n,y),np.sin(q)*r*dz+z]
    hl=[loft(H,[R_(1.768,.146),R_(1.80,.150),R_(1.86,.136),R_(1.91,.098),R_(1.935,.040),R_(1.938,.004)],[ye,ye,0xFFD063,ye],'Head',crease=44),loft(H,[R_(1.762,.140,1.08),R_(1.756,.172,1.16,.012),R_(1.768,.176,1.16,.012),R_(1.782,.150,1.08)],0xC9871E,'Head',cap=False,crease=36)]
    hl+=[loftbox(H,V(0,1.862,0),.016,.075,.150,0xC9871E,'Head'),rod(H,[V(0,1.835,.142),V(0,1.835,.175),V(0,1.835,.188)],[.034,.044,.040],0x59616F,'Head',10)];lamp=rod(H,[V(0,1.835,.186),V(0,1.835,.196)],[.034,.022],0xFFF2B0,'Head',10);lamp.em[:]=1;hl.append(lamp)
    # очки на шее, фартук, рукавицы
    gg=[]
    for s in(-1,1): gg.append(rod(H,[V(s*.040,1.452,.098),V(s*.041,1.452,.128),V(s*.041,1.452,.134)],[.036,.040,.034],0x59616F,'Chest',9));e=rod(H,[V(s*.041,1.452,.130),V(s*.041,1.452,.138)],[.030,.026],0x7FD4EE,'Chest',9);e.em[:]=.5;gg.append(e)
    gg.append(loft(H,[np.c_[np.cos(q)*.118,1.462+dy-.010*np.sin(q),np.sin(q)*.108-.004] for dy in(-.014,.014)],0x2E2A30,'Chest',cap=False))
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a,s=0,t=0:g+z*a+x*s+y*t       # кирка
    pk=[rod(H,[p(-.52),p(-.49),p(.44)],[.016,.023,.021],0x8A5A33,bn,7),loftbox(H,p(.42),.050,.036,.036,0x59616F,bn,ax=(x,y,z))]
    for s in(-1,1): pk.append(rod(H,[p(.42,s*.03),p(.415,s*.16),p(.37,s*.29),p(.30,s*.38)],[.034,.030,.022,.003],[0x59616F,0x8A929E,0xDCE4EC],bn,6,crease=22))
    return M.join([b,hd,hl,gg,pk]),springs(False)
def toivo(H,S):
    a=S['a'];co=0x9A5E38;fu=[0xEDE6DA,0xD8CDBC,0xF7F3EB];sk=0xF2BE98;hr=0xC27A38
    b=smocks.toivo(H)
    hd=kin.head(H,'toivo')
    # ушанка
    cap=[sculpt(H,[ell((0,1.845,-.006),(.132,.086,.138),0x5B4030,'Head',k=.03),ell((0,1.905,-.010),(.100,.040,.104),0x6B4C38,'Head',k=.03)],.018,260)]
    cap.append(sculpt(H,[ell((.128*np.cos(q),1.802+.006*np.sin(q*5),.134*np.sin(q)-.004),(.050,.048,.048),fu[i%3],'Head',k=.02) for i,q in enumerate(np.linspace(0,2*np.pi,13)[:-1])],.017,440,noise=.007,nf=26))
    for s in(-1,1): cap.append(sculpt(H,[ell((s*.128,1.700,.010),(.032,.090,.062),fu[0],'Head',EU(0,0,s*6),k=.02),ell((s*.150,1.705,.006),(.018,.080,.055),0x5B4030,'Head',EU(0,0,s*6),k=.01)],.015,190,noise=.005,nf=26));cap.append(rod(H,[V(s*.130,1.615,.020),V(s*.118,1.54,.050),V(s*.105,1.49,.085)],[.008,.007,.012],0x3E2C22,'Head',5))
    col=fur(H,(0,1.488,-.012),.138,.120,'Chest',fu,n=14,r=.066,tris=520,seed=5)
    coat=skirt(H,co,0xEDE6DA,top=1.05,bot=.44,r0=.178,r1=.295,n=18,rows=5,seed=9,dz=.88,inner=0x4A3224,front=.06);hem=[sculpt(H,[ell((.295*np.cos(q),.445+.012*np.sin(q*4),.262*np.sin(q)),(.052,.044,.048),fu[i%3],'UpperLeg.L' if np.cos(q)>0 else 'UpperLeg.R',k=.02) for i,q in enumerate(np.linspace(0,2*np.pi,19)[:-1])],.020,520,noise=.006,nf=24)]
    # лыжи за спиной крест-накрест
    ski=[]
    for s in(-1,1):
        d=V(s*.36,1,0);d/=np.linalg.norm(d);c_=V(0,1.20,-.235-.022*(s>0));sd_=np.cross(d,V(0,0,1));P=[-.78,-.70,.62,.74,.84];Z=[0,0,0,-.03,-.10];w_=[.022,.040,.042,.034,.006]
        rr=[np.array([c_+d*t+V(0,0,z_)+sd_*w*a_+V(0,0,1)*.010*b_ for a_,b_ in((1,1),(1,-1),(-1,-1),(-1,1))]) for t,z_,w in zip(P,Z,w_)];ski.append(loft(H,rr,[0xB5642A,0xD98A3C,0xD98A3C,0xC23B2E],'Chest',crease=20));ski.append(loftbox(H,c_+d*.02,.050,.030,.020,0x3E2C22,'Chest',ax=(sd_,d,V(0,0,1))))
    ski.append(sculpt(H,[ell((0,1.10,-.165),(.125,.150,.070),0x6B4C38,'Chest',k=.03),ell((0,1.265,-.170),(.130,.050,.078),0xC23B2E,'Chest',k=.015)],.022,260))
    g,z,x,bn=hand('.R');p=lambda a_,s=0,t=0:g+z*a_+x*s+V(0,1,0)*t     # лыжная палка-посох
    st=[rod(H,[p(-.98),p(-.93),p(.40),p(.44)],[.004,.013,.016,.022],[0x59616F,0xD9B27A,0xC23B2E],bn,7),rod(H,[p(.10),p(.12),p(.14)],[.022,.024,.022],0x3E2C22,bn,7),loft(H,[ring(p(-.84+h),r_,10,z) for h,r_ in((-.012,.070),(-.012,.082),(.012,.082),(.012,.070),(-.012,.070))],0x8A5A33,bn,cap=False)]
    for k in range(2): a_=k*np.pi/2+.3;d=x*np.cos(a_)+V(0,1,0)*np.sin(a_);st.append(rod(H,[p(-.84)-d*.074,p(-.84)+d*.074],[.006,.006],0x3E2C22,bn,4))
    return M.join([b,hd,cap,col,coat,hem,ski,st,belt(H,1.04,.190,0xC23B2E,GOLD,dz=.84,h=.036)]),springs(False)
def zarina(H,S):
    h=S['h'];pk=0xB8336A;cr=0xF6EAD0;tq=0x1FA39C;sk=0xB07248;hair=0x2A1A1E
    b=smocks.zarina(H)
    hd=kin.head(H,'zarina')
    # платок с монетами: капюшон, складки по бокам и хвост за спину
    hood=[sculpt(H,[ell((0,1.800,-.018),(.140,.100,.142),pk,'Head',k=.03),ell((.112,1.690,-.012),(.034,.120,.082),pk,'Head',EU(0,0,4),k=.025),ell((-.112,1.690,-.012),(.034,.120,.082),pk,'Head',EU(0,0,-4),k=.025),ell((0,1.690,-.105),(.108,.135,.052),0xA02A5A,'Head',k=.03),ell((0,1.700,.090),(.086,.105,.085),pk,'Head',k=.02,sub=True)],.0155,620,crease=46)]
    for i in range(7):
        q=np.pi/2+(i-3)*.30;c_=V(.136*np.cos(q),1.800-.004*abs(i-3),.142*np.sin(q)-.006);d=V(np.cos(q),0,np.sin(q));hood.append(rod(H,[c_,c_+d*.007],[.019,.017],GOLD if i%2 else 0xFFE08A,'Head',8))
    hood.append(rod(H,[V(.136*np.cos(q),1.822,.142*np.sin(q)-.010) for q in np.linspace(.35,np.pi-.35,9)],[.009]*9,GOLD,'Head',5))
    tail=[sculpt(H,[cone((0,1.70,-.17),(0,1.50,-.255),.060,.075,pk,'Tail2',k=.03,flat=(1.2,1,.5)),cone((0,1.50,-.255),(0,1.20,-.285),.075,.050,0xA02A5A,'Tail3',k=.03,flat=(1.3,1,.45))],.018,220)]
    neck=sculpt(H,[ell((.100*np.cos(q),1.472+.014*np.sin(3*q),.004+.090*np.sin(q)),(.056,.038,.053),pk if i%2 else 0xD0487E,'Chest',k=.028) for i,q in enumerate(np.linspace(0,2*np.pi,11)[:-1])],.017,340);bead=[rock(H,V(.085*np.sin(q),1.425-.055*np.cos(q)+.0,.128+.012*np.cos(q)),(.015,.015,.012),GOLD if i%2 else 0x35D0C8,'Chest',40+i,j=.04) for i,q in enumerate(np.linspace(-1.25,1.25,9))]
    sk1=skirt(H,tq,GOLD,top=1.03,bot=.16,r0=.146,r1=.325,n=18,rows=6,seed=12,dz=.88,inner=0x0E4F4C);sk2=skirt(H,cr,pk,top=1.04,bot=.62,r0=.152,r1=.268,n=16,rows=3,seed=13,dz=.88,inner=0xB8A982,front=-.10)
    # кушак с узлом и кистями
    sash=[loft(H,[np.c_[np.cos(q)*(r_),np.full(18,y_)+.006*np.sin(q*3),np.sin(q)*r_*.80] for q in[np.arange(18)*2*np.pi/18] for y_,r_ in((1.005,.152),(1.018,.168),(1.040,.166),(1.062,.164),(1.078,.146))],[0xD23F7E,0xA02A5A,0xD23F7E,0xA02A5A],'Hips',cap=False,crease=40),rod(H,[V(.085,1.045,.122),V(.090,1.040,.150)],[.030,.024],0xF26AA0,'Hips',8)]
    for x,l in((.070,.30),(.108,.24)): sash+=[feather(H,V(x,1.03,.145),V((x-.085)*2.2,-1,.42),V(0,0,1),l,.024,[0xD23F7E,0xF26AA0],'Hips',seg=3,tip=1,prof=[.7,1,1]),rod(H,[V(x+(x-.085)*2.0*l*.92,1.03-l*.92,.145+.40*l*.92),V(x+(x-.085)*2.0*l,.985-l,.145+.42*l)],[.010,.016],GOLD,'Hips',6)]
    # скатанные ковры за спиной
    rl=[]
    for i,(y_,z_,c1,c2,r_) in enumerate(((1.30,-.215,0xB43A34,GOLD,.074),(1.165,-.215,0x2E5C8A,cr,.074),(1.235,-.325,0x3E8A5A,0xE8622E,.066))):
        P=np.linspace(-.29,.29,8);rl.append(rod(H,[V(t,y_,z_) for t in P],[r_]*8,[c1,c2,c1,c1,c1,c2,c1],'Chest',10,crease=40))
        for s in(-1,1): rl+=[rod(H,[V(s*.288,y_,z_),V(s*.300,y_,z_)],[r_*.72,r_*.68],c2,'Chest',10),rod(H,[V(s*.298,y_,z_),V(s*.308,y_,z_)],[r_*.42,r_*.38],c1,'Chest',8)]
    for s in(-1,1): rl.append(rod(H,[V(s*.125,1.462,.045),V(s*.128,1.492,.0),V(s*.125,1.44,-.13),V(s*.125,1.36,-.29),V(s*.125,1.12,-.27),V(s*.110,1.05,-.10)],[.014]*6,0x6B3A24,'Chest',5))
    g,z,x,bn=hand('.R');lt=lantern(H,(0,0,0),bn,1.5,0xFFD070);L=[];B_=np.array([x,z,np.cross(x,z)]).T      # фонарь висит под правой рукой
    for m in flatl(lt): m.v=(B_@m.v.T).T+g-z*.045;L.append(m)
    L.append(rod(H,[g-z*.055,g+z*.055],[.012,.012],0x3A3238,bn,5))
    return M.join([b,hd,hood,tail,neck,bead,sk2,sk1,rl,sash,L]),springs(False,True,.18)
def kuzma(H,S):
    """кузнец у подножия огненной горы: чёрная борода, повязка, фартук, клещи с раскалённой заготовкой и молот на поясе"""
    a=S['a'];sk=0xD9986A;hr=0x3A2E30
    b=smocks.kuzma(H)
    hd=kin.head(H,'kuzma')
    n=14;q=np.arange(n)*2*np.pi/n;R_=lambda y,r,dz=1.08,z=0:np.c_[np.cos(q)*r,np.full(n,y)+.012*np.sin(q),np.sin(q)*r*dz+z]
    hl=[loft(H,[R_(1.745,.128),R_(1.785,.137),R_(1.845,.126),R_(1.893,.090),R_(1.915,.035),R_(1.918,.004)],[0xC23B2E,0xD9482A,0xC23B2E,0xB23228],'Head',crease=44)]+[feather(H,V(s*.03,1.76,-.135),V(s*.35,-1,-.40),V(0,0,-1),.19,.030,[0xD9482A,0xB23228],'Head',seg=2,tip=1,prof=[1,1]) for s in(-1,1)]
    tl=[rod(H,[V(-.215,1.03,.045),V(-.228,.80,.055)],[.014,.014],0x6B4427,'Hips',6),loftbox(H,V(-.228,.785,.055),.028,.036,.062,0x6A6674,'Hips')]
    g,z,x,bn=hand('.R');y=V(0,1,0);p=lambda a_,s=0,t=0:g+z*a_+x*s+y*t;I=0x4A4652      # клещи
    tg=[rod(H,[p(-.26,s*.045),p(-.05,s*.022),p(.16,0),p(.26,-s*.030),p(.40,-s*.014)],[.012,.014,.016,.014,.010],I,bn,5) for s in(-1,1)]+[rod(H,[p(.16,0,-.022),p(.16,0,.022)],[.026,.026],0x6A6674,bn,7)]
    br=loftbox(H,p(.47),.026,.020,.105,0xFFB03A,bn,em=1,ax=(x,y,z));tg+=[br,loftbox(H,p(.40),.027,.021,.040,0xFF6A1E,bn,em=1,ax=(x,y,z))]
    return M.join([b,hd,hl,tl,tg]),springs(False)
SD_=(('.L',1),('.R',-1))
def one(n):
    H,S=load();m,s=globals()[n](H,S);m=headscale(H,m);return n,write_model(f"{os.environ.get('OUT','out')}/folk_{n}.bytes",H,relief(m),'human',2.0,s)
if __name__=='__main__':
    L=sys.argv[1:] or ['miron','rada','marta','toivo','zarina','kuzma']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
