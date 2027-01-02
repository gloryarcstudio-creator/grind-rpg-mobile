"""Наряды разбойников, налётчиков и огнепоклонников поверх тела из body.py. В кадре их бывает десяток, поэтому сетка реже, чем у героев."""
from smocks import *
class Lean(Fit):
    """та же мерка с крупной сеткой"""
    def trunk(s,col,**k): return super().trunk(col,**{'n':14,**k})
    def sleeve(s,col,**k): return super().sleeve(col,**{'n':8,'k':7,**k})
    def legs(s,col,**k): return super().legs(col,**{'n':8,'k':8,**k})
    def belt(s,y,h,col,metal,**k): return super().belt(y,h,col,metal,**{'n':14,**k})
def sling(f,pts,w,off,col,metal,at=2,turn=-36,edge=None):
    """перевязь через грудь с пряжкой"""
    a,b=pts[at];return f.add(f.T.strap(pts,w,off,col,edge=edge or rgb(col,1.45)),f.T.buckle(a,b,.016,.021,metal,off+.004,turn=turn))
DOWN=[(1.45,-62),(1.37,-44),(1.28,-20),(1.19,4),(1.10,30),(1.03,54)]
def torn(n,a,ph=0.): return lambda t:a*(np.abs(((t*n/360+ph)%1)*2-1)-.5)+a*.5*np.sin(rad(t)*3+ph)      # рваный край
def bandit(H):
    li=0xC8AA78;le=0x7E5636;l2=0x563A28;dk=0x453A3C;br=0xC9A24A;sk=0xD9A47A;red=0xB83A2C
    f=Lean(H,False,1.02,.99,baggy=.026,tuck=.40);T=f.T;f.trunk(lambda u,t:li if u>.985 else dk,fold=both(creases(.0035,1.4,.4,1.14,.08,1.),creases(.003,1.2,2.,1.40,.05,1.)))
    f.add(T.strap([(1.30,4),(1.38,7),(1.45,14)],.018,.007,rgb(li,.78)),T.strap([(1.30,-4),(1.38,-7),(1.45,-14)],.018,.007,rgb(li,.78)))
    # кожаная безрукавка нараспашку, заплата, рваные полы
    f.add(T.shell(np.r_[1.0,1.08,1.17,1.26,1.35,1.44],14,lambda u,t:le if abs((t+180)%360-180)<150 else l2,off=lambda U,t:.014+.007*smooth(1.06,1.0,U),shade=lit(1.0,1.34,.84,1.10),t0=22,t1=338,rim=.010,crease=46),*[T.strap([(1.0,s_*23),(1.18,s_*23),(1.34,s_*24),(1.44,s_*32)],.016,.020,rgb(le,1.35)) for s_ in(-1,1)],T.box(1.11,58,.030,.026,.005,rgb(le,1.3),.018,8))
    f.add(hem(T,.72,1.02,16,le,None,26,334,.016,.085,9,.5,.010,4,torn(9,.085),legs=f.L));sling(f,DOWN,.040,.030,l2,br)
    f.belt(1.005,.046,l2,br,off=.030);f.belt(.972,.034,red,br,off=.042,tilt=lambda t:.016*np.sin(rad(t)))
    # закатанные рукава, обмотки
    f.sleeve(lambda u,t:li if u<.335 else sk,x1=.57,k=9,fold=lambda U,T_:.004*np.cos(rad(T_)*5+.4)*np.exp(-((U-.23)/.07)**2));f.both(lambda sd,q:[f.A[sd].band(.318,.036,.012,rgb(li,.88),9)]+[f.A[sd].band(.425+.030*i,.026,.008,0xA8946A if i%2 else 0x8A7450,8,tilt=lambda t:.006*np.sin(rad(t))) for i in range(4)]);f.hands(sk)
    f.legs(lambda u,t:0x6E5A48 if .60<u<.70 and 330<(t+20)%360 or .60<u<.70 and (t+20)%360<60 else dk,fold=creases(.005,1.0,.3,.50,.06,1.));f.boots(0x5E4230,0x241A16,.36,None,straps=2,strapc=l2,buckle=br,slouch=.006,toe=l2);return f.done()
def robber(H,P,snow=False):
    g,dk,le,l2,br,wrap=P;sk=0xC99870
    f=Lean(H,True,1.12,1.10,bust=.35,ak=1.12,lk=1.08,baggy=.034,tuck=.42);T=f.T;f.trunk(lambda u,t:g if u>.985 else dk,fold=both(creases(.0035,1.4,.4,1.12,.08,1.),creases(.003,1.2,2.,1.42,.05,1.)))
    # короткий кожаный доспех на ремнях
    f.add(T.shell(np.r_[1.04,1.10,1.18,1.26,1.33,1.39],14,lambda u,t:le if abs((t+180)%360-180)<70 else l2,off=lambda U,t:.013+.010*smooth(1.09,1.04,U),shade=lit(1.03,1.32,.84,1.10),rim=.010,crease=40),T.strap([(1.045,0),(1.18,0),(1.30,0),(1.385,0)],.018,.018,rgb(le,1.35)),*[T.strap([(y,-44),(y-.006,0),(y,44)],.016,.020,l2,edge=rgb(l2,1.4)) for y in(1.10,1.20,1.30)],*[T.buckle(y-.004,14,.010,.012,br,.024) for y in(1.10,1.20,1.30)])
    f.add(hem(T,.76,1.03,14,g,None,30,330,.014,.072,8,.3,.008,3,torn(8,.07,.2),legs=f.L));f.belt(1.015,.042,l2,br,off=.028,studs=0);f.add(T.pouch(.99,66,.030,.034,.018,le,l2,br,.028))
    f.sleeve(g,fold=creases(.004,1.1,.5,.325,.05,1.));f.both(lambda sd,q:[f.A[sd].shell([.125,.165,.215],8,le,lambda U,t:.012+.010*smooth(.16,.21,U),t0=-86,t1=92,rim=.009,crease=30)])
    f.bracer(.400,.555,le,br,lace=0xE8D2A0,n=8);f.hands(0x7A5036,glove=True)
    f.legs(dk,fold=creases(.005,1.0,.3,.50,.06,1.));f.both(lambda sd,q:[f.L[sd].band(.70,.024,.009,l2,8)] if q>0 else [])
    f.boots(le,0x241A16,.40,wrap if snow else None,.07,straps=2,strapc=l2,buckle=br,toe=l2);return f.done()
def chief(H):
    red=0xA8302A;rd=0x7A201E;go=0xC9A24A;st=0x6E7382;s2=0x5E6270;le=0x5A3626;dk=0x3A3034;sk=0xC98F66
    f=Lean(H,False,1.08,1.08,belly=.014,ak=1.16,lk=1.06,baggy=.026,tuck=.43);T=f.T;f.trunk(red,y0=.90,fold=both(creases(.004,1.4,.4,1.12,.08,1.),creases(.003,1.2,2.,1.40,.05,1.)))
    # чешуйчатый нагрудник с чеканным краем
    f.add(T.shell(np.r_[1.035,1.10,1.18,1.26,1.33,1.36],18,0x4A4E5C,lambda U,t:.012+.006*smooth(1.10,1.035,U),lit(1.03,1.34,.80,1.05),t0=-106,t1=106,rim=.010,crease=60))
    import tailor;f.add(*tailor.scales(T,[(1.085+.036*i,[(k-(3 if i%2 else 3.5))*16.5+180*(q>0)*0 for q in(0,) for k in range(7 if i%2 else 8)]) for i in range(7)],.036,.0275,(0x8A92A4,0x747C8E,0x9AA2B2,0x7E8698),off=.026,lift=.013))
    f.add(T.band(1.046,.020,.030,go,18,-106,106),T.band(1.352,.022,.026,go,16,-106,106),*[T.strap([(1.36,s_*44),(1.42,s_*50),(1.455,s_*72)],.034,.018,le,edge=go) for s_ in(-1,1)])
    f.add(hem(T,.60,1.03,18,red,go,20,340,.018,.110,9,.3,.011,4,torn(9,.05),legs=f.L));tassets(f,.80,1.0,s2,go,.050,((18,60),(66,112)),2)
    f.belt(1.025,.056,0x2E2426,go,off=.036,buckle=(.040,.034),studs=0);f.sleeve(lambda u,t:red if u<.335 else sk,k=8,fold=creases(.005,1.1,.5,.27,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.322,.032,.013,go,9)])
    f.bracer(.395,.560,s2,go,.013,flare=.012,bump=.004,studs=go);f.hands(0x70452F,glove=True)
    f.legs(dk,fold=creases(.005,1.0,.3,.50,.06,1.));f.both(lambda sd,q:[f.L[sd].shell([.49,.52,.55,.59],7,st,lambda U,t:.012+.022*np.exp(-((U-.54)/.022)**2)*np.maximum(0,np.cos(rad(t))),t0=-96,t1=96,rim=.010,crease=26)]);f.boots(le,0x1E1614,.43,0x4A382C,.07,straps=3,strapc=0x3A2620,buckle=go,toe=s2);return f.done()
def bowman(H):
    bl=0x64708A;b2=0x4C566C;red=0xA8342A;rd=0x7A241C;le=0x6A4830;l2=0x46301F;st=0x9AA4B2;br=0xC9A24A;dk=0x40404E;sk=0xD2A07A
    f=Lean(H,False,1.03,1.05,belly=.010,ak=1.10,baggy=.022,tuck=.41);T=f.T;f.trunk(lambda u,t:bl if u>.96 else dk)
    # стёганый поддоспешник: ромбы, кольчужный ворот
    q=lambda u,t:bl if (int(np.floor(u/.05+t/40))+int(np.floor(u/.05-t/40+900)))%2 else b2;f.add(T.shell(np.linspace(1.0,1.42,9),18,q,off=lambda U,t:.012+.004*np.cos(rad(t)*9)*np.cos(U*125),shade=lit(1.0,1.34,.86,1.08),rim=.009,crease=50),T.band(1.425,.030,.016,st,14),hem(T,.68,1.02,18,bl,b2,14,346,.016,.092,9,0,.007,4,lambda t:.03*np.cos(rad(t)*2),legs=f.L))
    # накидка-табард с кантом
    f.add(*[T.strap([(1.43,s_*22),(1.34,s_*18),(1.20,s_*17),(1.03,s_*18)],.018,.026,br) for s_ in(-1,1)],T.shell([1.02,1.12,1.22,1.32,1.43],4,red,.020,lit(1.0,1.36,.86,1.08),t0=-19,t1=19,rim=.006),hem(T,.60,1.03,5,red,br,-20,20,.028,.092,4,0,.004,4,legs=f.L),T.box(1.27,0,.030,.036,.006,br,.024,45))
    f.belt(1.005,.044,l2,br,off=.034);f.sleeve(lambda u,t:bl if int(u*100/2.8)%2 else b2,k=14,off=.007);f.both(lambda sd,q_:[f.A[sd].shell([.315,.335,.362],7,st,lambda U,t:.012+.014*np.exp(-((U-.335)/.014)**2)*np.maximum(0,np.cos(rad(t-20))),t0=-80,t1=120,rim=.008,crease=24)])
    f.bracer(.400,.555,le,br,n=8,studs=br);f.hands(0x80583A,glove=True)
    f.legs(dk,fold=creases(.005,1.0,.3,.50,.06,1.));f.boots(le,0x241A16,.39,None,straps=3,strapc=l2,buckle=br,toe=l2);return f.done()
def raider(H):
    bl=0x3E6288;b2=0x2C4766;fu=0xD8CDBA;st=0x9AA8BA;s2=0x6E7E94;le=0x6A4830;l2=0x44301F;br=0xB98F42;dk=0x3E4658;sk=0xE0B08C
    f=Lean(H,False,1.06,1.05,belly=.010,ak=1.14,lk=1.04,baggy=.028,tuck=.42);T=f.T;f.trunk(bl,y0=.90,fold=both(creases(.004,1.4,.4,1.12,.08,1.),creases(.003,1.2,2.,1.40,.05,1.)))
    # кожаный панцирь с бляхами
    f.add(T.shell(np.r_[1.04,1.10,1.18,1.26,1.33,1.385],14,lambda u,t:le if abs((t+180)%360-180)<110 else l2,off=lambda U,t:.014+.010*smooth(1.09,1.04,U),shade=lit(1.03,1.32,.84,1.10),rim=.011,crease=40),T.band(1.384,.018,.020,br,14),T.band(1.046,.018,.030,br,14),*[T.stud(y,t,.020,.014,st,8,.016) for y in(1.13,1.23,1.32) for t in(-54,-18,18,54)])
    f.add(hem(T,.62,1.03,18,bl,fu,18,342,.018,.105,9,.2,.010,4,lambda t:.03*np.cos(rad(t)*2),legs=f.L),*[T.strap([(1.0,t),(.93,t),(.87,t)],.030,.046,le,edge=l2) for t in(-34,34,-70,70)],*[T.stud(.885,t,.010,.009,br,6,.052) for t in(-34,34,-70,70)])
    f.belt(1.020,.050,l2,0xD8DEE6,off=.034,buckle=(.034,.030));f.sleeve(lambda u,t:bl if u<.35 else sk,k=8,fold=creases(.005,1.1,.5,.27,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.338,.030,.013,br,9)])
    f.bracer(.400,.555,le,fu,.012,n=8,lace=0xE8D2A0);f.hands(sk)
    f.legs(dk,fold=creases(.005,1.0,.3,.50,.06,1.));f.boots(le,0x241A16,.42,None,straps=3,strapc=fu,toe=l2);return f.done()
def zealot(H):
    bk=0xD2BE98;b2=0xA88C66;ru=0xA23A2A;br=0xD08C34;ir=0x5C5868;sk=0xB98A6A;cr=0xC23A22
    f=Lean(H,False,1.0,.98,puff=.010,cuff=.020);T=f.T;f.trunk(bk,y0=.90,fold=pleat(.003,9,.2,1.1,.95))
    f.add(T.shell(np.r_[1.05,1.11,1.18,1.25,1.32,1.38],14,lambda u,t:ru if abs((t+180)%360-180)<58 else 0x74281E,off=lambda U,t:.013+.010*smooth(1.10,1.05,U),shade=lit(1.03,1.32,.84,1.10),rim=.010,crease=38),T.band(1.378,.016,.019,br,14),*[T.strap([(1.09+.075*i,s_*4),(1.115+.075*i,s_*22),(1.105+.075*i,s_*46)],.013,.019,br,taper=True) for i in range(3) for s_ in(-1,1)],gem(T,1.325,0,.019,0xFF8A2A,br,.018,sy=1.2))
    f.belt(1.018,.050,0x2A2026,br,off=.030);f.sleeve(bk,x1=.41,k=6,fold=creases(.004,1.1,.5,.31,.05,1.));f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.40,.57,4),7,b2,.004)]);f.bracer(.405,.560,ir,br,.012,flare=.012,n=8);f.hands(0x2E2830,glove=True,plate=(ir,ir))
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.05,0),H.pos[H.i('Neck')]+V(0,.02,.0),H.pos[H.i('Neck')]+V(0,.10,.01)],[.098,.074,.070],[b2,bk],'Neck',9))
    f.legs(b2,y1=.90,k=6,n=7);f.boots(0x4A3028,0x1A1416,.38,None,straps=2,strapc=br,toe=ir,point=.6);return f.done()
def pyro(H):
    sh=0xE0CFA6;s2=0xB49A6C;ap=0x2C7C86;a2=0x5A3A26;br=0xE0A040;dk=0xC4AC7E;le=0x6A4028;sk=0xD89A70
    f=Lean(H,False,1.02,1.04,ak=1.10,baggy=.030,tuck=.38,puff=.006);T=f.T;f.trunk(sh,y0=.90,fold=both(creases(.004,1.4,.4,1.12,.08,1.),creases(.0035,1.2,2.,1.40,.05,1.)))
    bib(f,[(1.02,56),(1.12,48),(1.22,41),(1.32,35),(1.355,33)],ap,br,.024,n=6);braces(f,29,1.345,.026,a2,.030,rgb(a2,1.4));f.add(hem(T,.52,1.03,11,ap,br,-60,60,.032,.090,5,0,.007,4,lambda t:.05*(np.abs(t)/60)**3,legs=f.L),T.box(1.12,0,.050,.034,.008,a2,.034),*[T.box(1.155+.010*(i%2),t,.008,.026,.008,c,.036) for i,(t,c) in enumerate(((-11,0xC8643A),(-1,0xE0B04A),(9,0xC8643A)))],*[T.box(y,t,.016,.010,.003,0x2E2220,.027,k_) for y,t,k_ in((1.24,-20,20),(1.18,26,-30),(1.29,14,50))])      # подпалины
    f.belt(1.025,.048,0x2E2220,br,off=.038,buckle=(.032,.027));f.add(T.pouch(.995,80,.032,.034,.018,a2,le,br,.038))
    f.sleeve(lambda u,t:sh if u<.345 else sk,k=8,fold=creases(.005,1.1,.5,.27,.06,1.));f.both(lambda sd,q:[f.A[sd].band(.328,.034,.013,s2,9),f.A[sd].shell([.430,.470,.520,.572],8,le,lambda U,t:.012+.022*smooth(.56,.43,U),rim=.011,crease=36),f.A[sd].band(.436,.018,.036,br,8)]);f.hands(0x5A3A28,glove=True)
    f.legs(dk,fold=creases(.006,1.0,.3,.50,.06,1.));f.boots(0x4E3428,0x1C1412,.35,None,straps=3,strapc=a2,buckle=br,toe=0x5C5868,k=1.04);return f.done()
def frostlord(H):
    nv=0x2A4270;n2=0x1B2C4E;st=0x6E94BE;s2=0x466A96;ic=0x9FE8FF;le=0x26365C;sk=0x5C8AB8
    f=Lean(H,False,1.10,1.10,ak=1.16,lk=1.08,cuff=.012);T=f.T;f.trunk(nv,y0=.90)
    # латы из чёрного льда: грани, кант, пластины по животу
    cuirass(f,1.135,1.398,st,ic,.022,.018,1.17,.020)
    f.add(T.band(1.398,.020,.024,ic,14),*[T.shell([1.015+.050*i,1.045+.050*i,1.082+.050*i],14,s2 if i%2 else st,off=lambda U,t,i=i:.012+.012*smooth(1.07+.05*i,1.015+.05*i,U),rim=.009,crease=60) for i in range(3)])
    f.belt(1.010,.054,le,ic,off=.036,studs=0);f.sleeve(nv,k=6);f.both(lambda sd,q:[f.A[sd].shell([.20,.245,.295],8,st,lambda U,t:.014+.010*smooth(.24,.295,U),rim=.010,crease=24)])
    f.bracer(.395,.560,st,ic,.014,flare=.016,bump=.005);f.hands(s2,glove=True,plate=(st,ic))
    f.legs(n2,k=6,n=7);f.both(lambda sd,q:[f.L[sd].shell([.46,.50,.545,.59],7,st,lambda U,t:.014+.030*np.exp(-((U-.54)/.024)**2)*np.maximum(0,np.cos(rad(t))),t0=-100,t1=100,rim=.011,crease=24)]);f.boots(s2,0x16223E,.43,0xDCE8F4,.07,straps=2,strapc=le,buckle=ic,toe=st,point=.4);return f.done()
def morok(H):
    Q=0x4A2470;Q2=0x26123E;TR=0xB0762C;le=0x4A3426;l2=0x342418;sk=0x8FA088;st=0x6A7468;l2=0x1E0F32
    f=Lean(H,False,1.0,.97,puff=.012,cuff=.024);T=f.T;f.trunk(Q,y0=.90,fold=pleat(.004,10,.2,1.1,.95))
    f.add(T.shell(np.r_[1.05,1.12,1.20,1.28,1.36],14,lambda u,t:Q2,off=lambda U,t:.013+.008*smooth(1.10,1.05,U),shade=lit(1.03,1.34,.84,1.12),rim=.010,crease=38,t0=-68,t1=68),*[T.strap([(1.05,s_*66),(1.20,s_*64),(1.36,s_*58)],.016,.021,TR) for s_ in(-1,1)],T.strap([(1.36,-58),(1.345,0),(1.36,58)],.016,.021,TR))
    f.sleeve(lambda u,t:Q if u<.42 else sk,x1=.572,k=8,fold=creases(.004,1.1,.5,.31,.05,1.));f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.36,.555,4),7,Q2,.006)]);f.bracer(.420,.560,le,TR,.010,n=7);f.hands(sk)
    f.add(rod(H,[H.pos[H.i('Neck')]+V(0,-.05,0),H.pos[H.i('Neck')]+V(0,.02,.0),H.pos[H.i('Neck')]+V(0,.10,.01)],[.100,.078,.074],Q2,'Neck',9))
    f.legs(l2,y1=.90,k=6,n=7);f.boots(le,0x1A1416,.36,None,straps=2,strapc=TR,toe=st,point=.8);return f.done()
