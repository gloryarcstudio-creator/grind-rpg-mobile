"""Наряды жителей у очагов поверх тела из body.py, рядом с garb.py, где одеты герои. Каждая функция возвращает туловище, руки, ноги и обувь одной сеткой."""
from garb import *
def bib(f,rows,col,trim,off=.030,n=8,back=None):
    """нагрудник фартука: rows — (высота, половина ширины в градусах). По краю прострочка, верх загнут"""
    T=f.T;u=np.array([a for a,_ in rows]);w=np.array([b for _,b in rows]);s=np.linspace(-1,1,n+1);U=np.repeat(u[:,None],n+1,1);A=w[:,None]*s[None];P=T.at(U,A,off);nn=T.normal(U,A).reshape(-1,3)
    m=T.mesh(P,col,.90+.16*smooth(u[0],u[-1],U)-.10*np.abs(s)[None]**4,0,50);q=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])
    if (q*nn[m.f].mean(1)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
    o=[m]+[T.strap([(a,k*b) for a,b in rows],.014,off+.002,trim) for k in(-1,1)]+[T.strap([(u[-1]-.004,x) for x in np.linspace(-w[-1],w[-1],5)],.020,off+.003,trim)];return f.add(*o)
def braces(f,t0,u0,off,col,w=.026,edge=None,back=(1.03,1.20,1.40),bt=150):
    """лямки через плечи: от груди к пояснице"""
    return f.add(*[f.T.strap([(u0,s_*t0),(1.40,s_*(t0+3)),(1.445,s_*(t0+22)),(1.462,s_*90),(1.445,s_*(bt-10)),(back[2],s_*bt),(back[1],s_*(bt+8)),(back[0],s_*(bt+12))],w,off,col,edge=edge) for s_ in(-1,1)])
def lapel(f,y0,t0,wide,col,off,edge=None,top=1.455):
    """отвороты: лента вдоль разреза, на груди шире"""
    h=top-y0;return f.add(*[f.T.strap([(y0,s_*t0),(y0+h*.35,s_*t0),(y0+h*.62,s_*(t0+2)),(y0+h*.84,s_*(t0+9)),(top,s_*(t0+30))],[.020,.024,wide*.8,wide,wide*.7],off,col,edge=edge) for s_ in(-1,1)])
def coat(f,y0,y1,t0,col,trim,lining,drop,off=.024,flare=.10,k=8,amp=.009,ph=0.,girdle=.02,cut=None,back=None):
    """распашной кафтан: верх по груди и полы до drop"""
    T=f.T;f.add(T.shell(np.r_[y0,1.08,1.16,1.24,1.32,1.39,y1],20,col if back is None else (lambda u,t:back if 120<t%360<240 else col),off=lambda U,t:off+.006*smooth(1.08,y0,U)-.004*smooth(1.38,1.45,U),shade=lit(1.0,1.36,.84,1.08),t0=t0,t1=360-t0,rim=.012,crease=46,fold=creases(.0035,1.2,.6,1.12,.07)))
    return f.add(hem(T,drop,y0+.012,22,col,trim,t0,360-t0,off+.002,off+flare,k,ph,amp,5,cut,legs=f.L))
def patch(f,u0,u1,col,t0=110,t1=250,off=.012):
    """заплата на локте"""
    return f.both(lambda sd,q:f.A[sd].shell(np.linspace(u0,u1,4),7,col,off,t0=t0,t1=t1,rim=.007,crease=40))
def cuffed(f,u,col,h=.05,off=.010,flare=.012,trim=None): return f.both(lambda sd,q:[f.A[sd].shell([u-h,u-h*.5,u],10,col,lambda U,T:off+flare*smooth(u,u-h,U),rim=.009,crease=36)]+([f.A[sd].band(u-h+.004,.012,off+flare+.003,trim,10)] if trim else []))
def zigzag(sf,u0,u1,n,w,col,off,t0=0.,t1=360.):
    """вышивка ломаной лентой"""
    ts=np.linspace(t0,t1,n*2+1);return sf.strap([(u0 if i%2 else u1,t) for i,t in enumerate(ts)],w,.004,col,off)
def miron(H):
    co=0x535F2C;cd=0x3E4A20;su=0x7A4E2C;li=0xCDB68A;ve=0x62391F;le=0x4C2C1A;br=0xD9A441;sk=0xAE7249;pa=0x50392A
    f=Fit(H,False,1.0,1.03,belly=.014,baggy=.026,tuck=.42);T=f.T;f.trunk(lambda u,t:li if u>.985 else pa,fold=both(creases(.003,1.5,.4,1.14,.08,1.),creases(.003,1.2,2.,1.40,.05,1.)))
    # замшевый жилет на пуговицах, под ним рубаха
    f.add(T.shell(np.r_[.985,1.06,1.14,1.22,1.29,1.345],20,ve,off=lambda U,t:.012+.006*smooth(1.04,.98,U),shade=lit(1.0,1.33,.86,1.10),t0=4,t1=356,rim=.010,crease=46),T.strap([(.99,0),(1.12,0),(1.25,0),(1.34,0)],.016,.016,rgb(ve,1.3)),*[T.stud(y,3,.011,.011,br,7,.022) for y in(1.10,1.17,1.24,1.31)])
    coat(f,1.0,1.44,36,co,su,0x33381F,.60,off=.030,flare=.105,k=8,cut=lambda t:-.05*np.cos(rad(t)));lapel(f,1.0,37,.062,cd,.038,su)
    f.add(*[T.box(1.03,s_*58,.034,.026,.008,cd,.060) for s_ in(-1,1)],*[T.stud(1.045,s_*58,.008,.007,br,6,.070) for s_ in(-1,1)])
    f.sleeve(co,x1=.555,off=.012,k=11,fold=creases(.0045,1.1,.5,.325,.05,1.));patch(f,.295,.372,su,120,240,.018);cuffed(f,.560,su,.052,.014,.010);f.hands(sk,True)
    f.belt(1.005,.046,le,br,.044,buckle=(.032,.027),studs=0)
    f.legs(pa,fold=both(creases(.005,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.boots(0x7A4F30,0x2E2019,.40,su,.062,straps=1,strapc=le,buckle=br,slouch=.006,toe=0x5E3B24);return f.done()
def rada(H):
    bl=0x2F6FA8;bd=0x23527F;st=0xAEBBC8;sd_=0x8494A6;le=0x7A4A2C;l2=0x4A2D1E;br=0xE0B04A;fu=0xE6E2DA;dk=0x39404F;sk=0xE0A67E
    f=Fit(H,True,1.04,baggy=.030,tuck=.44,ak=1.04);T=f.T;f.trunk(bl,y0=.90)
    # стёганка: ромбы прострочки, поверх стальной нагрудник на ремнях
    f.add(hem(T,.72,1.02,22,bl,fu,26,334,.016,.072,11,.4,.008,4,lambda t:.03*np.cos(rad(t)*2),legs=f.L))
    rel_=lambda t:(np.asarray(t)+180)%360-180
    sw=lambda u:1.255+.060*np.abs(np.asarray(u)/60)**1.6          # край грудных пластин: к бокам выше
    f.add(T.shell(np.r_[1.075,1.11,1.15,1.19,1.23,1.27,1.31,1.35,1.385,1.41],26,lambda u,t:st if abs(rel_(t))<98 else sd_,lambda U,t:.018+.012*np.exp(-(rel_(t)/14)**2)*smooth(1.41,1.30,U)*smooth(1.08,1.16,U)+.009*np.exp(-((np.abs(rel_(t))-40)/26)**2)*np.exp(-((U-1.30)/.055)**2)+.010*smooth(1.12,1.07,U),lit(1.06,1.36,.78,1.12),rim=.012,crease=24))
    f.add(T.band(1.082,.020,.038,br,24),*[T.strap([(1.395,s_*150),(1.398,s_*100),(1.385,s_*70),(1.352,s_*44),(1.322,s_*20),(1.312,0)],.022,.030,br,edge=rgb(br,.62)) for s_ in(-1,1)])          # золотой кант воротом
    f.add(*[T.strap([(float(sw(t)),t) for t in np.linspace(s_*10,s_*92,7)],.013,.031,sd_,edge=rgb(sd_,.55)) for s_ in(-1,1)],*[T.strap([(1.215,s_*4),(1.180,s_*18),(1.150,s_*40),(1.140,s_*66)],.010,.030,rgb(br,.86),edge=rgb(br,.5)) for s_ in(-1,1)])          # вторая пластина и гравировка
    f.add(gem(T,1.262,0,.022,0xFFA02E,br,.036,sy=1.15),*[T.strap([(1.283,x*.4),(1.300,x*1.25),(1.318+h*.4,x*.95),(1.322+h,x*1.15)],w,.034,br,edge=rgb(br,.6)) for x,h,w in((-13,.012,.011),(0,.034,.013),(13,.012,.011))],T.strap([(1.240,-9),(1.232,0),(1.240,9)],.009,.034,br))          # три языка пламени над камнем
    f.add(*[T.stud(y,s_*t,.009,.008,br,6,.030) for s_ in(-1,1) for y,t in((1.12,34),(1.12,72),(1.355,66),(1.24,84))],*[T.strap([(1.13,s_*96),(1.20,s_*92),(1.28,s_*88)],.022,.028,le,edge=l2) for s_ in(-1,1)])
    # набедренные пластины в два ряда
    f.add(*[T.shell([y0,y0+.030,y0+.062],16,c_,lambda U,t,y0=y0,o_=o_:o_+.016*smooth(y0+.062,y0,U),lit(y0,y0+.062,.86,1.10),t0=-104,t1=104,rim=.009,crease=26) for y0,c_,o_ in((.920,sd_,.044),(.955,st,.034))])
    f.belt(1.020,.046,l2,br,.028,studs=0,buckle=(.028,.024));f.belt(.975,.030,le,br,.040,buckle=(.020,.017),tilt=lambda t:.022*np.sin(rad(t)))
    f.sleeve(lambda u,t:bl if int(u*100/2.4)%2 else bd,k=20,off=.007)
    f.both(lambda sd,q:[f.A[sd].shell([.105,.145,.185],9,st,lambda U,t:.020+.012*smooth(.15,.19,U),t0=-88,t1=92,rim=.009,crease=26),f.A[sd].shell([.170,.205,.240],9,sd_,lambda U,t:.014+.012*smooth(.20,.24,U),t0=-84,t1=88,rim=.009,crease=26),f.A[sd].band(.182,.012,.036,br,9,-88,92)])
    f.bracer(.395,.555,le,br,.011,lace=0xF3D9A8,studs=br);f.hands(sk,True)
    f.legs(dk,fold=both(creases(.005,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.both(lambda sd,q:[f.L[sd].strap([(.62,-30),(.56,-34),(.505,-30),(.490,0),(.505,30),(.56,34),(.62,30),(.635,0)],.012,.010,br,loop=True),f.L[sd].shell([.505,.535,.57,.615],5,st,lambda U,t:.012+.012*np.cos(rad(t)*2),t0=-28,t1=28,rim=.006,crease=30)])
    f.boots(0x6E4326,0x2A1C16,.42,fu,.060,straps=2,strapc=l2,buckle=br,toe=l2);return f.done()
def marta(H):
    sh=0x4E86A8;s2=0x3A6884;ap=0x9A5A34;a2=0x74402A;br=0xD9982F;ye=0xF2B632;dk=0x454452;le=0x5B3A26;st=0x7A838F;sk=0xE8AE84
    f=Fit(H,True,1.05,1.12,bust=1.15,belly=.022,ak=1.12,lk=1.05,baggy=.036,tuck=.40,puff=.008);T=f.T;f.trunk(sh,y0=.90,fold=both(creases(.0035,1.4,.4,1.12,.07,1.),creases(.003,1.2,2.,1.42,.05,1.)))
    f.add(T.strap([(1.36,0),(1.42,0),(1.47,0)],.026,.008,s2),*[T.stud(y,0,.008,.007,0xF6EAD0,6,.014) for y in(1.385,1.435)],*[T.strap([(1.445,s_*12),(1.468,s_*28),(1.480,s_*58)],.034,.010,s2,edge=rgb(sh,1.2)) for s_ in(-1,1)])
    # рабочий фартук: нагрудник, карман с инструментом, подол
    bib(f,[(1.02,58),(1.12,50),(1.22,42),(1.32,36),(1.355,34)],ap,br,.022);braces(f,30,1.345,.024,a2,.028,rgb(a2,1.35));f.add(*[T.box(1.335,s_*29,.016,.014,.008,br,.030) for s_ in(-1,1)])
    f.add(hem(T,.555,1.03,14,ap,br,-60,60,.030,.085,5,0,.006,5,lambda t:.05*(np.abs(t)/60)**3,legs=f.L),T.box(1.115,0,.052,.034,.008,a2,.032),*[T.box(1.150+.012*(i%2),t,.007,.030,.007,c,.034) for i,(t,c) in enumerate(((-11,st),(-2,0x8A5A33),(8,st)))])
    f.belt(1.025,.044,le,br,.036,studs=0);f.add(T.pouch(.995,82,.034,.036,.020,le,0x43291B,br,.034),T.pouch(.995,-84,.028,.034,.018,le,0x43291B,br,.034))
    # закатанные рукава и крепкие руки, рукавицы с жёлтым раструбом
    f.sleeve(lambda u,t:sh if u<.345 else sk,x1=.56,k=12,fold=lambda U,T_:.004*np.cos(rad(T_)*5+.4)*np.exp(-((U-.23)/.07)**2));f.both(lambda sd,q:[f.A[sd].band(.325,.034,.013,s2,10),f.A[sd].band(.350,.024,.010,rgb(sh,1.15),10)])
    f.both(lambda sd,q:[f.A[sd].shell([.485,.515,.550,.575],10,ye,lambda U,t:.012+.016*smooth(.56,.485,U),rim=.010,crease=36),f.A[sd].band(.562,.018,.014,0xB9741E,10)]);f.hands(0xC98A2A,True,glove=True)
    f.legs(dk,fold=both(creases(.006,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.both(lambda sd,q:[f.L[sd].shell([.475,.505,.55,.590],8,le,lambda U,t:.012+.018*np.exp(-((U-.535)/.030)**2)*np.maximum(0,np.cos(rad(t))),t0=-78,t1=78,rim=.010,crease=34),*[f.L[sd].band(y,.014,.009,rgb(le,.8),10) for y in(.49,.578)]])
    f.boots(0x6B4428,0x241A16,.37,None,straps=0,toe=st,lace=0xE8D2A0,k=1.06);return f.done()
def toivo(H):
    co=0x9A5E38;c2=0x74432A;cr=0xF1E3C8;re=0xC8392C;te=0x2E8E92;br=0xE0A83A;pa=0x4C3A32;fu=0xEDE6DA
    f=Fit(H,False,1.06,1.16,belly=.012,ak=1.16,lk=1.05,baggy=.030,tuck=.44);T=f.T;f.trunk(co,y0=.90,off=.010,fold=both(creases(.0045,1.3,.4,1.13,.08,1.),creases(.004,1.1,2.,1.38,.06,1.)))
    # вышитая планка и костяные застёжки
    f.add(T.shell([1.04,1.12,1.20,1.28,1.36,1.42],4,c2,lambda U,t:.016,t0=-15,t1=15,rim=.008),*[T.strap([(y,-15),(y+.006,0),(y,15)],.010,.026,cr) for y in(1.11,1.19,1.27,1.35)],*[T.stud(y,s_*15,.011,.011,br,6,.022) for y in(1.11,1.19,1.27,1.35) for s_ in(-1,1)])
    f.add(T.band(1.305,.060,.014,re,20,17,343),zigzag(T,1.288,1.322,11,.010,cr,.020,19,341),T.band(1.342,.012,.017,te,20,17,343),T.band(1.268,.012,.017,te,20,17,343))
    f.sleeve(co,x1=.56,off=.012,k=11,fold=creases(.005,1.0,.5,.325,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.445,.050,.018,re,12),zigzag(f.A[sd],.432,.458,7,.008,cr,.024),f.A[sd].band(.475,.010,.020,te,12),f.A[sd].band(.415,.010,.020,te,12)]);f.hands(re,True,glove=True)
    f.legs(pa,fold=creases(.006,1.0,.3,.50,.06,1.));f.boots(0x8A5A38,0x33241B,.41,fu,.075,straps=2,strapc=re,buckle=br,toe=c2,k=1.06);return f.done()
def zarina(H):
    tq=0x1FA39C;td=0x14787A;cr=0xF8EFDC;c2=0xE4D3AE;go=0xF0B63C;pk=0xD23F7E;pl=0x6E2A58;sk=0xB07248
    f=Fit(H,True,1.0,.99,puff=.018,baggy=.034,tuck=.30);T=f.T;f.trunk(lambda u,t:cr if u<1.43 else sk,y0=.90,fold=creases(.003,1.4,1.4,1.38,.05,1.))
    # расшитый короткий жилет, золотой кант, вставка со шнуровкой
    f.add(T.shell(np.r_[1.05,1.11,1.18,1.25,1.31,1.36,1.405],20,lambda u,t:tq if abs((t+180)%360-180)<120 else td,off=lambda U,t:.013+.008*smooth(1.09,1.05,U),shade=lit(1.03,1.32,.86,1.12),t0=15,t1=345,rim=.010,crease=44),*[T.strap([(1.05,s_*15),(1.18,s_*15),(1.31,s_*16),(1.40,s_*22)],.018,.019,go) for s_ in(-1,1)],T.lace(np.linspace(1.085,1.30,6),12,pk,0.,.0065,.010,0.,go),T.band(1.402,.014,.017,go,20,22,338))
    f.add(*[T.strap([(1.20+.050*np.cos(q+.5*s_),s_*52+17*np.sin(q+.5*s_)) for q in np.linspace(0,5.4,10)],.009,.017,go) for s_ in(-1,1)],*[T.stud(1.20,s_*52,.013,.012,pk,7,.016) for s_ in(-1,1)],*[T.stud(1.31,s_*t,.007,.007,go,5,.016) for s_ in(-1,1) for t in(48,66,84)])
    f.add(*[T.strap([(1.13,s_*112),(1.20,s_*96),(1.28,s_*78),(1.36,s_*64),(1.43,s_*64),(1.458,s_*76)],.028,.022,0x6B3A24,edge=0x8E5638) for s_ in(-1,1)])
    # рукава фонариком и широкие манжеты
    f.sleeve(cr,x1=.57,k=13,fold=lambda U,T_:.006*np.cos(rad(T_)*6)*np.exp(-((U-.235)/.07)**2)+.003*np.cos(rad(T_)*5)*np.exp(-((U-.42)/.06)**2));f.both(lambda sd,q:[f.A[sd].band(.312,.022,.012,go,10),f.A[sd].band(.195,.014,.022,c2,10),f.A[sd].shell([.445,.485,.525,.555],10,tq,lambda U,t:.012+.012*smooth(.53,.445,U),rim=.009,crease=36),f.A[sd].band(.450,.014,.028,go,10),*[f.A[sd].band(.545+.014*i,.010,.012,go if i%2 else pk,9) for i in range(2)]]);f.hands(sk,True)
    # шальвары и загнутые туфли
    f.legs(pl,y1=.90,k=9,fold=creases(.006,.9,1.,.30,.08,1.));f.both(lambda sd,q:[f.L[sd].band(.150,.028,.012,go,10)]);f.boots(pk,0x5A1E3C,.115,None,trim=go,point=1.,toe=0xF26AA0);return f.done()
def kuzma(H):
    sh=0xB05A38;s2=0x84402A;ap=0x7A4A32;a2=0x54301F;br=0xD9963A;pa=0x4A3A36;le=0x3E2A20;sk=0xD9986A;st=0x6A6674
    f=Fit(H,False,1.14,1.16,belly=.022,ak=1.26,lk=1.08,baggy=.022,tuck=.41);T=f.T;f.trunk(sh,y0=.90,fold=both(creases(.004,1.4,.4,1.12,.08,1.),creases(.0035,1.2,2.,1.40,.05,1.)))
    f.add(T.strap([(1.36,-6),(1.42,-10),(1.465,-20)],.024,.010,s2),T.strap([(1.36,6),(1.42,10),(1.465,20)],.024,.010,s2))
    bib(f,[(1.02,60),(1.12,52),(1.22,44),(1.31,37),(1.345,35)],ap,br,.026);braces(f,31,1.335,.028,a2,.032,rgb(a2,1.4));f.add(*[T.stud(1.325,s_*30,.015,.014,br,7,.034) for s_ in(-1,1)])
    f.add(hem(T,.48,1.03,14,ap,br,-62,62,.034,.095,5,0,.007,5,lambda t:.05*(np.abs(t)/62)**3,legs=f.L),T.box(1.13,18,.034,.030,.008,a2,.034),*[T.strap([(1.20,-20),(1.17,-8),(1.18,4)],.012,.034,s) for s in(rgb(ap,.7),)])
    f.belt(1.025,.050,le,br,.040,buckle=(.036,.029),studs=0);f.add(T.pouch(.995,84,.036,.038,.020,a2,le,br,.040))
    # закатанные рукава, мощные предплечья, толстые краги
    f.sleeve(lambda u,t:sh if u<.300 else sk,x1=.56,k=12,fold=lambda U,T_:.0045*np.cos(rad(T_)*5+.4)*np.exp(-((U-.22)/.06)**2)+.004*np.maximum(0,np.sin(rad(T_)))*np.exp(-((U-.40)/.04)**2));f.both(lambda sd,q:[f.A[sd].band(.278,.036,.014,s2,10),f.A[sd].band(.304,.026,.011,rgb(sh,1.18),10)])
    f.both(lambda sd,q:[f.A[sd].shell([.440,.480,.525,.572],10,a2,lambda U,t:.012+.020*smooth(.56,.44,U),rim=.011,crease=36),f.A[sd].band(.446,.018,.034,br,10),*[f.A[sd].strap([(x,20),(x,90),(x,160)],.012,.024,rgb(a2,1.45)) for x in(.485,.525)]]);f.hands(0x6B4028,True,glove=True)
    f.legs(pa,fold=both(creases(.006,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.both(lambda sd,q:[f.L[sd].shell([.62,.66,.70],6,0x7A5A48,.008,t0=-30,t1=44,rim=.006)] if q>0 else []);f.boots(0x4A3024,0x1C1412,.39,None,straps=3,strapc=0x6E4A34,buckle=br,toe=st,k=1.08);return f.done()
def savva(H):
    co=0x47645A;cd=0x33493F;tr=0xA8925C;li=0xC9BEA2;ve=0x8A5A8E;vd=0x6A4470;le=0x5A3E2C;br=0xC9A24A;pa=0x4E463C;sk=0xCF9C78
    f=Fit(H,False,.98,.98,baggy=.020,tuck=.43);T=f.T;f.trunk(lambda u,t:li if u>.985 else pa,fold=both(creases(.003,1.5,.4,1.14,.08,1.),creases(.003,1.2,2.,1.40,.05,1.)))
    f.add(T.shell(np.r_[.985,1.06,1.14,1.22,1.29,1.345],20,ve,off=lambda U,t:.011+.006*smooth(1.04,.98,U),shade=lit(1.0,1.33,.84,1.08),t0=4,t1=356,rim=.010,crease=46),T.strap([(.99,0),(1.12,0),(1.25,0),(1.34,0)],.016,.015,vd),*[T.stud(y,s_*9,.009,.009,br,6,.018) for y in(1.09,1.17,1.25,1.32) for s_ in(-1,1)],T.strap([(1.16,8),(1.128,24),(1.145,40)],.007,.022,br))
    coat(f,1.0,1.44,34,co,tr,0x283632,.40,off=.028,flare=.125,k=8,ph=.6,cut=lambda t:-.03*np.cos(rad(t)*3));lapel(f,1.0,35,.064,cd,.036,tr)
    f.add(*[T.stud(y,s_*50,.012,.011,br,7,.032) for y in(1.08,1.18) for s_ in(-1,1)],*[T.shell([1.375,1.41,1.445],6,cd,.040,t0=s_*90-50,t1=s_*90+50,rim=.010) for s_ in(-1,1)])
    f.sleeve(co,x1=.555,off=.011,k=11,fold=creases(.0045,1.1,.5,.325,.05,1.));patch(f,.295,.370,le,120,240,.017);cuffed(f,.560,cd,.060,.013,.014,tr);f.hands(sk,True)
    f.belt(1.005,.044,le,br,.042,studs=0);f.legs(pa,fold=creases(.005,1.0,.3,.50,.06,1.));f.boots(0x4E3A2C,0x1E1815,.42,None,straps=2,strapc=0x6E5440,buckle=br,slouch=.007,toe=0x3A2A20);return f.done()
