"""Наряды героев поверх тела из body.py. Каждая функция возвращает туловище, руки, ноги и обувь одной сеткой."""
from body import *
from mien import WARMTH
def rgb(c,k): return int(min(255,((c>>16)&255)*k))<<16|int(min(255,((c>>8)&255)*k))<<8|int(min(255,(c&255)*k))
def lit(u0,u1,a=.80,b=1.06): return lambda U,T:a+(b-a)*smooth(u0,u1,U)
def ringed(sf,us,rs,n,col,crease=30): return sf.shell(us,n,col,off=lambda U,T:np.interp(U,us,rs),crease=crease)
class Fit:
    """мерка: туловище, руки и ноги одного человека и готовые части одежды"""
    def __init__(s,H,fem=False,k=1.,girth=1.,bust=1.,belly=0.,ak=1.,lk=1.,puff=0.,cuff=0.,baggy=0.,tuck=.42):
        s.H=H;s.fem=fem;s.T=torso(H,fem,k,girth,bust,belly);s.A={sd:arm(H,sd,fem,ak,puff,cuff) for sd,_ in SD};s.L={sd:leg(H,sd,fem,lk,baggy,tuck) for sd,_ in SD};s.o=[];s.skin=None
    def add(s,*m): s.o+=flatl(m);return s
    def both(s,f): return s.add(*[f(sd,1 if sd=='.L' else -1) for sd,_ in SD])
    def trunk(s,col,y0=.845,y1=1.515,off=.004,fold=None,n=18,shade=None):
        """рубаха или кожа на всё туловище"""
        us=np.r_[np.linspace(y0,1.00,4),np.linspace(1.06,1.30,5),1.345,1.39,1.43,1.462,1.488,y1];us=us[(us>=y0-1e-6)&(us<=y1+1e-6)];return s.add(s.T.shell(us,n,col,off,shade or lit(.95,1.35,.80,1.05),fold=fold))
    def sleeve(s,col,x0=.09,x1=.565,off=.004,fold=None,n=14,k=9,shade=None,rim=0.): return s.both(lambda sd,q:s.A[sd].shell(np.linspace(x0,x1,k),n,col,off,shade or lit(.05,.25,.92,1.05),fold=fold,rim=rim))
    def bracer(s,x0,x1,col,trim,off=.010,n=14,flare=.006,lace=None,studs=None,bump=0.):
        def f(sd,q):
            A=s.A[sd];us=np.linspace(x0,x1,4);o=[A.shell(us,n,col,lambda U,T:off+flare*smooth(x1,x0,U)+bump*np.maximum(0,np.cos(rad(T)))**3,rim=.008,crease=60),A.band(x0+.006,.014,off+flare+.005,trim,n),A.band(x1-.006,.012,off+.005,trim,n)]
            if lace: o+=[A.strap([(x,130),(x+.012,180),(x,230)],.010,off+.009,lace) for x in np.linspace(x0+.03,x1-.03,3)]
            if studs: o+=[A.stud(x,0,.011,.012,studs,6,off+.004) for x in np.linspace(x0+.035,x1-.035,2)]
            return o
        return s.both(f)
    def hands(s,skin,free=False,**k):
        """free: левая рука пустая, ладонь раскрыта"""
        s.skin=None if k.get('glove') else skin;return s.both(lambda sd,q:(palm if free and q>0 else fist)(s.H,sd,skin,1.06 if not s.fem else .98,**k))
    def legs(s,col,y0=.05,y1=.955,off=.003,fold=None,n=12,k=11,shade=None): return s.both(lambda sd,q:s.L[sd].shell(np.linspace(y0,y1,k),n,col,off,shade or (lambda U,T:(.80+.22*smooth(.25,.75,U))*(1-.10*np.maximum(0,-np.sin(rad(T))))),fold=fold))
    def boots(s,col,sole,top=.40,cuff=None,cuffh=.07,trim=None,straps=0,strapc=None,buckle=None,toe=None,off=.010,point=0.,k=1.,slouch=0.,flare=.014,lace=None):
        def f(sd,q):
            L=s.L[sd];us=np.linspace(.055,top,6);o=[L.shell(us,10,col,lambda U,T:off+flare*smooth(top-.12,top,U),lit(.03,.30,.84,1.04),fold=creases(.0045,1.1,1.,.16,.07) if not slouch else creases(slouch,1.4,.6,.24,.12),rim=.010,crease=50),shoe(s.H,sd,col,sole,toe,k*(.94 if s.fem else 1.04),point=point,trim=trim)]
            if cuff: o.append(L.shell([top-cuffh,top-cuffh*.45,top+.006],10,cuff,lambda U,T:off+flare+.010+.014*smooth(top-cuffh*.2,top-cuffh,U),rim=.012,crease=40))
            for i in range(straps):
                u=.13+(top-.20-(cuffh if cuff else 0))*i/max(1,straps-1) if straps>1 else .17;e=off+.006+flare*smooth(top-.12,top,u);o.append(L.band(u,.020,e+.004,strapc,10))
                if buckle: o.append(L.buckle(u,78,.013,.012,buckle,e))
            if lace: o.append(L.lace(np.linspace(.12,top-.05,5),16,lace,0.,.006,off+.006))
            return o
        return s.both(f)
    def belt(s,y,h,col,metal,off=.018,n=18,buckle=(.030,.024),edge=None,studs=0,tilt=None,pin=None):
        T=s.T;s.add(T.band(y,h,off,col,n,edge=edge or rgb(col,1.25),tilt=tilt),T.buckle(y+(tilt(np.array([0.]))[0] if tilt else 0),0,buckle[0],buckle[1],metal,off,pin))
        for i in range(studs): t=24+(312)*i/max(1,studs-1);s.add(T.stud(y+(tilt(np.array([t]))[0] if tilt else 0),t,.0075,.007,metal,5,off))
        return s
    def done(s):
        m=M.join(s.o)
        if s.skin is not None:      # кожа на руках светится изнутри так же, как лицо
            c=hexc(s.skin);k=m.fc.max(1)/c.max();m.em=np.where((k>.86)&(k<1.02)&(np.abs(m.fc/np.maximum(k,1e-6)[:,None]-c).max(1)<.02),np.maximum(m.em,WARMTH),m.em)
        return m
def clear(P,legs,gap=.012):
    """подол обходит бёдра: точка отодвигается от оси тела, пока не выйдет из ноги"""
    D=P*[1,0,1];r=np.linalg.norm(D,axis=-1);d=D/np.maximum(r,1e-6)[...,None];t=np.arange(12)*30.
    for L in legs.values():
        q=L.at_(*np.broadcast_arrays(np.clip(P[...,1],.10,.95)[...,None],t));c=q.mean(-2)*[1,0,1];R_=np.linalg.norm((q-q.mean(-2,keepdims=True))*[1,0,1],axis=-1).max(-1)+gap;b=(c*d).sum(-1);h=R_**2-((c*c).sum(-1)-b**2);r=np.maximum(r,np.where(h>0,b+np.sqrt(np.maximum(h,0)),0))
    return d*r[...,None]+P*[0,1,0]
def hem(sf,y0,y1,n,col,trim,f0,f1,off0,off1,k=6,ph=0.,amp=.010,rows=4,cut=None,shade=(1.04,.80),trimw=.018,legs=None):
    """распашной подол ниже пояса: f0,f1 — углы, где он открыт спереди; cut(t) укорачивает край"""
    us=np.linspace(0,1,rows);ts=np.linspace(f0,f1,n+1);U,T=np.meshgrid(us,ts,indexing='ij');Y=y1+(y0-y1)*U
    if cut is not None: Y=Y+cut(T)*U**2
    O=off0+(off1-off0)*U**1.1+amp*np.cos(rad(T)*k+ph)*U;P=sf.at(np.maximum(Y,.86),T,O);P[...,1]=Y;P=clear(P,legs) if legs else P;c0=sf.at(np.maximum(Y,.86),T,0.)
    S=(shade[0]+(shade[1]-shade[0])*(1-U))*(1+.16*np.cos(rad(T)*k+ph)*U);m=sf.mesh(P,col,S,0,60);n_=(P-c0).reshape(-1,3);q=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]])
    if (q*n_[m.f].mean(1)).sum()<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1]
    d=P-c0;d/=np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-6);I=M(m.v-d.reshape(-1,3)*.008,m.f[:,::-1],m.fc*.5,m.w,None,60,None,m.cc[:,::-1]*.5);o=[m,I]
    if trim:
        W=P+d*.004;dn=np.array([0,trimw,0]);rows_=[W[-1]-[0,.004,0],W[-1]+dn];z=sf.mesh(np.stack(rows_),trim,np.array([[.95],[1.08]]),0,30);q=np.cross(z.v[z.f[:,1]]-z.v[z.f[:,0]],z.v[z.f[:,2]]-z.v[z.f[:,0]]);nn=np.stack([d[-1],d[-1]]).reshape(-1,3)
        if (q*nn[z.f].mean(1)).sum()<0: z.f=z.f[:,::-1];z.cc=z.cc[:,::-1]
        o.append(z)
        for c,e in((0,1),(-1,-2)):
            e_=W[:,e]-W[:,c];e_/=np.maximum(np.linalg.norm(e_,axis=1,keepdims=True),1e-6);z=sf.mesh(np.stack([W[:,c],W[:,c]+e_*trimw*.8]),trim,np.array([[.95],[1.08]]),0,30);q=np.cross(z.v[z.f[:,1]]-z.v[z.f[:,0]],z.v[z.f[:,2]]-z.v[z.f[:,0]]);nn=np.stack([d[:,c]]*2).reshape(-1,3)
            if (q*nn[z.f].mean(1)).sum()<0: z.f=z.f[:,::-1];z.cc=z.cc[:,::-1]
            o.append(z)
    return M.join(o)
SKN=0xF8C094
NIGHT,NIGHT2=0x2748A8,0x1B3180      # синий плащ и куртка Искры: рыжие волосы на нём видны в любой земле
def iskra(H):
    red=NIGHT;dred=NIGHT2;gold=0xE8AE3C;lea=0x4A281C;lea2=0x351B13;dark=0x3A2E39;dk2=0x4C3D49
    f=Fit(H,True,puff=.006,baggy=.034,tuck=.40);T=f.T
    f.trunk(lambda u,t:red if u>.985 else dark,fold=both(creases(.0035,1.6,.4,1.05,.06),creases(.003,1.3,2.,1.42,.05,1.)))
    # кожаный корсаж со шнуровкой, вырез сердцем, прострочка
    top=lambda t:0.;C=T.shell(np.r_[1.045,1.10,1.16,1.225,1.275,1.31],20,lambda u,t:lea if abs((t+180)%360-180)<62 or u<1.1 else lea2,off=lambda U,T_:.013+.002*np.cos(rad(T_)*2),shade=lit(1.03,1.28,.84,1.08),t0=9,t1=351,rim=.010,crease=44);f.add(C,T.lace(np.linspace(1.075,1.285,6),9,0xF3D9A8,0.,.0065,.017,0.,gold))
    from padding import shoulder,METAL,GLOSS
    f.add(T.band(1.313,.019,.018,gold,20,9,351,em=METAL),*[T.strap([(1.05,t),(1.12,t*.97),(1.20,t*.95),(1.30,t*1.02)],.0065,.017,rgb(lea,1.35)) for t in(48,-48,100,-100)])
    # полы куртки и ворот
    f.add(hem(T,.80,1.015,18,red,gold,30,330,.014,.078,7,.3,.010,4,lambda t:.05*np.cos(rad(t)*2)+.0*t,legs=f.L))
    f.add(T.strap([(1.315,14),(1.36,15),(1.41,18),(1.455,26),(1.485,46)],.020,.012,gold,em=METAL),T.strap([(1.315,-14),(1.36,-15),(1.41,-18),(1.455,-26),(1.485,-46)],.020,.012,gold,em=METAL))
    f.belt(1.022,.044,0x3B2320,gold,.022,studs=8);f.add(T.pouch(1.0,64,.034,.032,.018,lea,lea2,gold,.018),T.pouch(1.0,-70,.026,.036,.016,lea2,lea,gold,.018))
    # плечи: стёганая кожа с золотым ободом, как на портрете; ниже синий рукав и наручи
    f.sleeve(red,fold=lambda U,T_:.0050*np.cos(rad(T_)*5)*np.exp(-((U-.285)/.040)**2)+.0025*np.sin(U*150)*np.exp(-((U-.36)/.04)**2),k=12,n=20)
    f.both(lambda sd,q:[*shoulder(f.A[sd]),f.A[sd].band(.385,.016,.011,dred,14)])
    f.bracer(.405,.545,lea,gold,lace=0xF3D9A8,studs=gold);f.hands(SKN)
    # штаны навыпуск и сапоги
    f.legs(lambda u,t:dark if not 74<t%360<108 else dk2,fold=both(creases(.005,1.0,.3,.46,.07,1.),creases(.004,.9,1.,.88,.06,2.)))
    f.both(lambda sd,q:[f.L[sd].strap([(y,91) for y in np.linspace(.92,.47,7)],.012,.006,gold)])
    f.boots(0x5A3224,0x2A1A18,.385,lea,.062,straps=2,strapc=lea2,buckle=gold,toe=lea2);return f.done()
def ridge(a,w=26,at=0.): return lambda U,T:a*np.exp(-((((T-at)+180)%360-180)/w)**2)
def cuirass(f,y0,y1,col,trim,off=.022,rise=.012,waist=1.10,tw=.016,edge=None,plain=False):
    """кираса: ребро посередине, расширение к груди, кант по краям и у горловины"""
    T=f.T;R_=ridge(rise,20);g=lambda U,t:off+R_(U,t)*smooth(y1+.01,y1-.10,U)+.010*smooth(waist+.04,y0,U)
    b=(T.shell(np.r_[y0,waist,1.17,1.24,1.31,1.37,y1],20,col,g,lit(y0,1.36,.84,1.10),rim=.012,crease=30),T.band(y0+.004,tw,off+.023,trim,20))
    if plain: return f.add(*b)          # без канта у горла и планки: их место займёт чешуя
    return f.add(*b,T.band(y1-.004,tw,off+.004,trim,20),T.strap([(y0+.03,0),(1.20,0),(1.30,0),(y1-.03,0)],[.014,.020,.026,.034],off+rise+.006,edge or trim))
def tassets(f,y0,y1,col,trim,off=.040,spans=((14,58),(62,112)),n=3):
    """набедренные пластины в три чешуи"""
    o=[]
    for a,b in spans:
        for s_ in(1,-1):
            for i in range(n):
                h=(y1-y0)/n;t0,t1=(a+i*1.5,b-i*1.5) if s_>0 else(360-b+i*1.5,360-a-i*1.5);yb=y1-h*(i+1)-.006;P=lambda U,T_,i=i:off+.012*(n-1-i)*0+.010*i+.014*smooth(1.,0.,(U-yb)/h);o.append(f.T.shell([yb,yb+h*.5,yb+h*1.12],4,col if i%2==0 else rgb(col,.86),P,lambda U,T_:.86+.22*smooth(yb+h,yb,U),t0=t0,t1=t1,rim=.008,crease=30))
            y=y0;o.append(f.T.strap([(yb+.008,t) for t in np.linspace(t0+2,t1-2,5)],.012,off+.010*(n-1)+.020,trim))
    return f.add(*o)
def scallop(n,a): return lambda t:a*np.abs(np.sin(rad(t)*n/2))
def vial(f,u,t,col,cork=0x8A5A34,off=.02,em=.6,h=.030):
    """склянка на поясе"""
    T=f.T;c,x,y,z=T.frame(u,t,off);p=c+z*.014;m=M.join([rod(f.H,[p-y*h,p-y*h*.75,p+y*h*.25,p+y*h*.55,p+y*h*.8],[.006,.014,.014,.006,.007],col,'Chest',6,em=em,crease=50),rod(f.H,[p+y*h*.78,p+y*h*1.15],[.0075,.0065],cork,'Chest',5)]);m.w=np.tile(T.w(c[None]),(len(m.v),1));return m
def gem(T,u,t,r,col,rimc,off=0.,em=1,sy=1.3):
    c,x,y,z=T.frame(u,t,off);q=np.arange(8)*np.pi/4;d=np.cos(q)[:,None]*x+np.sin(q)[:,None]*y*sy;ms=loft(T.H,[c+d*r*1.45-z*.004,c+d*r*1.35+z*.007,c+d*r*1.0+z*.008],rimc,'Chest',crease=30);g=loft(T.H,[c+d*r*1.02+z*.004,c+d*r*.62+z*(.006+r*.42),c+d*r*.02+z*(.006+r*.46)],col,'Chest',em=em,crease=20);return T.put(M.join([ms,g]))
def boss(T,u,t,r,col,off=0.):
    """круглая литая бляха: валик по краю, в середине выпуклый щит"""
    c,x,y,z=T.frame(u,t,off);q=np.arange(20)*np.pi/10;d=np.cos(q)[:,None]*x+np.sin(q)[:,None]*y;g=lambda k,h:c+d*r*k+z*h
    return T.put(M.join([loft(T.H,[g(1.12,-.006),g(1.16,.006),g(1.08,.013),g(.92,.013),g(.84,.006)],col,'Chest',cap=False,crease=50),loft(T.H,[g(.86,.004),g(.80,.007),g(.55,.013),g(.02,.016)],rgb(col,.86),'Chest',crease=60)]))
def lisa(H):
    g=0x447A3E;dg=0x2F5A32;lea=0x74452A;lea2=0x543019;dark=0x4A3A2C;gold=0xE0B04A;fox=0xE77E2E;cord=0xE8D2A0
    f=Fit(H,True,puff=.004,baggy=.016,tuck=.44);T=f.T;f.trunk(lambda u,t:g if u>.985 else dark,fold=creases(.0035,1.6,1.4,1.40,.06,1.))
    # кожаная безрукавка на петлях, под ней видна рубаха
    f.add(T.shell(np.r_[1.03,1.10,1.17,1.24,1.30,1.35,1.40],20,lea,off=lambda U,t:.012+.010*smooth(1.08,1.03,U),shade=lit(1.03,1.34,.84,1.08),t0=13,t1=347,rim=.010,crease=46),*[T.strap([(y,-19),(y+.004,0),(y,19)],.010,.020,cord) for y in(1.09,1.16,1.23,1.30)],*[T.stud(y,s_*20,.011,.012,gold,6,.016) for y in(1.09,1.16,1.23,1.30) for s_ in(-1,1)])
    f.add(*[T.strap([(1.03,s_*14),(1.17,s_*14),(1.30,s_*14),(1.395,s_*14)],.012,.018,rgb(lea,1.35)) for s_ in(-1,1)])
    # широкие кожаные лямки через плечи с прошитым краем, как на портрете; под ними стоячий ворот рубахи
    for s_ in(-1,1):
        y_=[(1.290,24),(1.345,30),(1.392,38),(1.428,47),(1.452,60),(1.460,80),(1.450,104),(1.420,128),(1.38,146),(1.33,154)];f.add(T.strap([(a,s_*b) for a,b in y_],.064,.021,lea,edge=rgb(lea,1.42)))
        for side in(-1,1): f.add(*[T.strap([(a,s_*(b+side*d)),(a+.007,s_*(b+.9+side*d))],.0030,.0245,cord) for a,b,d in((1.318,27.,8.6),(1.336,29.,8.8),(1.354,31.2,9.2),(1.372,34.2,9.8),(1.390,37.6,10.4),(1.408,41.8,11.2),(1.424,46.,12.))])
    f.add(collar(H,1.452,1.560,.096,.070,g,0x5E9A50,4.,26.,flare=.012))
    # подол листьями
    f.add(hem(T,.835,1.015,24,g,None,24,336,.014,.070,12,.2,.007,4,lambda t:-.070*np.abs(np.sin(rad(t)*6)),legs=f.L),hem(T,.90,1.02,20,dg,None,40,320,.022,.066,10,1.,.006,3,lambda t:-.05*np.abs(np.sin(rad(t)*5+.8)),legs=f.L))
    f.belt(1.028,.040,lea2,gold,.026,studs=0);f.add(T.pouch(1.0,-62,.032,.034,.018,lea,lea2,gold,.022),T.strap([(1.44,-70),(1.36,-42),(1.26,-14),(1.16,14),(1.06,44)],.034,.026,lea2,edge=rgb(lea2,1.4)),T.buckle(1.30,-26,.017,.021,gold,.028,turn=-32))
    f.sleeve(lambda u,t:g if u<.405 else 0xF8C094,x1=.57,fold=creases(.004,1.1,.5,.31,.05,1.),k=10);f.both(lambda sd,q:[f.A[sd].band(.392,.034,.011,dg,14),f.A[sd].band(.205,.014,.008,dg,14)])
    f.bracer(.440,.555,lea,cord,lace=cord,off=.008);f.hands(0xF8C094)
    f.legs(dark,fold=both(creases(.005,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.both(lambda sd,q:[f.L[sd].strap([(.62,-34),(.56,-38),(.50,-34),(.485,0),(.50,34),(.56,38),(.62,34),(.635,0)],.010,.008,lea,loop=True)])
    f.boots(lea,0x33241B,.41,fox,.055,slouch=.007,straps=1,strapc=lea2,buckle=gold,lace=None);return f.done()
def veresk(H):
    p=0x8450A0;dk=0x4A2F5C;gr=0x7BD88F;li=0xA673C0;gold=0xF5D061;sk=0xF5BC90
    f=Fit(H,True,puff=.016);T=f.T;f.trunk(p,y0=.90,fold=creases(.003,1.6,1.4,1.42,.05,1.))
    f.add(T.shell(np.r_[1.04,1.10,1.16,1.225,1.275,1.305],20,lambda u,t:dk if abs((t+180)%360-180)<66 else 0x5B3A6E,off=lambda U,t:.012+.012*smooth(1.09,1.04,U),shade=lit(1.03,1.28,.86,1.12),t0=11,t1=349,rim=.010,crease=44),T.lace(np.linspace(1.075,1.28,5),11,gr,0.,.0065,.017,0.,gold),T.band(1.308,.014,.018,gr,20,11,349),*[T.strap([(1.05,t),(1.16,t*.95),(1.30,t*1.02)],.0065,.017,li) for t in(44,-44,92,-92)])
    f.add(T.strap([(1.315,12),(1.37,17),(1.42,26),(1.465,48)],.020,.012,gr),T.strap([(1.315,-12),(1.37,-17),(1.42,-26),(1.465,-48)],.020,.012,gr),gem(T,1.462,0,.017,0x7BF29A,gold,.016),collar(H,1.455,1.586,.094,.066,p,gr,3.,15.))
    f.belt(1.032,.042,0x3A2350,gold,.026,buckle=(.026,.022));f.add(T.pouch(1.0,66,.032,.034,.018,0x6B4A34,0x54382A,gold,.026),vial(f,1.0,-44,0x7BF29A,off=.03),vial(f,1.0,-62,0xE8A8F2,off=.03),T.strap([(1.03,-96),(.965,-84),(.955,-60),(.985,-30),(1.03,-14)],.008,.034,gold))
    f.sleeve(p,x1=.40,k=9,fold=lambda U,T_:.0055*np.cos(rad(T_)*6)*np.exp(-((U-.235)/.06)**2));puff=lambda U,t:.010+.046*np.sin(np.pi*np.clip((U-.172)/.138,0,1)**.86)**.62*(1+.10*np.cos(rad(t)*9+U*16)+.05*np.cos(rad(t)*4+1.))          # пышный рукав фонариком, как на портрете, собран мятной лентой над локтем
    f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.172,.310,11),30,p,off=puff,crease=70),f.A[sd].band(.312,.024,.013,gr,14),f.A[sd].shell(np.linspace(.40,.57,4),10,sk,.001)]);bell(f,p,p,gr);f.hands(sk)
    f.legs(dk,y1=.90,k=6,n=8);f.boots(0x5B3A66,0x2A1C30,.34,None,lace=gr,toe=dk);return f.done()
def grom(H):
    st=0x8A95A6;dm=0x4A5262;bl=0x3E6C8F;gold=0xC9973A;lea=0x5B3A21;st2=0x717C8C
    f=Fit(H,False,1.10,1.12,ak=1.10,lk=1.06);T=f.T;f.trunk(lambda u,t:bl if u>.96 else dm,n=18,fold=pleat(.003,10,0,1.0,.86))
    cuirass(f,1.085,1.43,st,gold,.020,.016)
    f.add(T.shell([1.395,1.410,1.430,1.458,1.482,1.499],24,st2,lambda U,t:.014+.020*smooth(1.440,1.400,U)+.006*smooth(1.482,1.499,U),rim=.008,crease=40),T.band(1.494,.0065,.020,gold,20))          # стальной ворот под бородой
    for i in range(3): f.add(T.shell([.995+.030*i,1.012+.030*i,1.036+.030*i],20,st2 if i%2 else st,lambda U,t,i=i:.026-.002*i+.008*smooth(1.036+.030*i,.995+.030*i,U),rim=.008,crease=30))
    f.add(hem(T,.745,.99,20,bl,gold,16,344,.032,.098,10,0,.009,4,lambda t:.03*np.cos(rad(t)*2),legs=f.L));tassets(f,.80,.985,st,gold,.058,((16,56),(64,112)),3)
    f.belt(.998,.044,lea,gold,.040,buckle=(.034,.027));f.add(*[T.stud(y,s_*t,.010,.008,gold,6,.024) for s_ in(-1,1) for y,t in((1.39,42),(1.36,68),(1.13,60))])
    # кольчужный рукав, пластины на плече и локте, наручи и латные рукавицы
    f.sleeve(lambda u,t:dm if int(u*100/1.6)%2 else 0x5E687A,k=22,n=10,off=.005);f.both(lambda sd,q:[f.A[sd].shell([.312,.323,.334,.346,.358],12,st2,lambda U,t:.012+.016*np.exp(-((U-.334)/.014)**2)*np.maximum(0,np.cos(rad(t-20))),t0=-80,t1=120,rim=.008,crease=60)])
    f.bracer(.385,.560,st,gold,.012,flare=.012,bump=.004);f.hands(0x4A4F5C,glove=True,plate=(st,st2))
    f.legs(dm,k=9)
    f.both(lambda sd,q:[f.L[sd].shell([.60,.68,.77,.85],12,st,lambda U,t:.012+ridge(.008,24)(U,t),t0=-105,t1=105,rim=.010,crease=60),f.L[sd].shell([.485,.505,.525,.545,.580],12,st2,lambda U,t:.012+.024*np.exp(-((U-.535)/.022)**2)*np.maximum(0,np.cos(rad(t))),t0=-100,t1=100,rim=.010,crease=60),f.L[sd].band(.59,.014,.018,gold,8,-100,100),f.L[sd].shell([.10,.20,.31,.40,.47],14,st,lambda U,t:.012+ridge(.010,22)(U,t)+.008*smooth(.42,.47,U),rim=.010,crease=50),f.L[sd].band(.465,.014,.024,gold,10),shoe(H,sd,st2,0x2E3442,st,1.06,trim=gold)]);return f.done()
def klyk(H):
    w=0x8C2F39;wd=0x6B222C;lt=0x3B2C2E;pt=0x3E3436;bk=0x241A1C;gold=0xC8A24A;sk=0xC98F66;ink=0x3A3A4C;bone=0xE8E0CC
    f=Fit(H,False,1.02,.98,ak=1.02,lk=.98,baggy=.010,tuck=.42);T=f.T;f.trunk(lambda u,t:0x4A3B3C if u>.985 else pt,fold=creases(.003,1.5,.4,1.12,.07))
    # кожаный жилет с отворотами и длинными полами
    f.add(T.shell(np.r_[1.0,1.07,1.15,1.23,1.31,1.38,1.44],20,lambda u,t:w if abs((t+180)%360-180)<150 else wd,off=lambda U,t:.013+.008*smooth(1.06,1.0,U),shade=lit(1.0,1.36,.84,1.10),t0=17,t1=343,rim=.010,crease=44),T.strap([(1.0,18),(1.15,18),(1.27,19),(1.36,24),(1.44,40)],[.018,.022,.044,.060,.036],.020,wd,edge=rgb(w,1.25)),T.strap([(1.0,-18),(1.15,-18),(1.27,-19),(1.36,-24),(1.44,-40)],[.018,.022,.044,.060,.036],.020,wd,edge=rgb(w,1.25)))
    f.add(hem(T,.60,1.02,20,w,wd,30,330,.016,.110,8,.6,.014,5,lambda t:-.06*np.cos(rad(t)),legs=f.L));f.belt(1.018,.050,bk,gold,.030,buckle=(.032,.027),studs=9)
    # перевязь с болтами
    pa=[(1.45,-62),(1.37,-44),(1.28,-20),(1.19,4),(1.10,30),(1.04,52)];f.add(T.strap(pa,.044,.028,lt,edge=rgb(lt,1.5)));q=np.linspace(0,1,8);up=np.interp(q,np.linspace(0,1,6),[a for a,_ in pa]);tp=np.interp(q,np.linspace(0,1,6),[b for _,b in pa]);f.add(*[T.box(u,t,.0075,.024,.008,gold if i%2 else 0x9A7A38,.030,-38) for i,(u,t) in enumerate(zip(up,tp)) if 0<i<7])
    # рукав из тёмного сукна со складками у локтя, поверх намотан ремень, на руках кожаные перчатки
    cl=0x4F3A34;f.sleeve(lambda u,t:cl if u<.42 else rgb(cl,.86),x0=.09,x1=.57,k=16,fold=both(creases(.0055,1.2,.4,.300,.05,1.),creases(.0045,1.0,1.1,.205,.05,2.)))
    f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.09,.200,4),10,w,lambda U,t:.012+.010*smooth(.12,.20,U),rim=.010)])
    f.bracer(.415,.560,lt,gold,studs=gold,lace=0x8E6A4A);f.hands(0x46302A,glove=True)
    f.legs(pt,fold=both(creases(.005,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)));f.both(lambda sd,q:[f.L[sd].band(.71,.024,.010,bk,10),f.L[sd].buckle(.71,60,.013,.014,gold,.010)] if q<0 else [f.L[sd].band(.66,.020,.008,bk,10)])
    f.boots(0x2A2022,0x15100F,.43,lt,.05,straps=3,strapc=0x4A3436,buckle=gold,trim=0x4A3436);return f.done()
def sever(H):
    from padding import METAL;sv=0xB4CCDC
    ice=0x2F9BC1;dk=0x1E3A5F;lt=0xBDF1FF;pl=0x8FC9E0;wh=0xE8FBFF;sk=0xDDE6F0
    f=Fit(H,False,1.06,1.06);T=f.T;f.trunk(ice,y0=.90,fold=pleat(.0025,9,.2,1.1,.95));cuirass(f,1.12,1.405,pl,wh,.018,.016,1.15,edge=lt)
    f.add(gem(T,1.30,0,.022,0x9FF4FF,wh,.036),*[T.strap([(1.285,s_*12),(1.33,s_*28),(1.36,s_*52)],.014,.030,sv,taper=True,em=METAL) for s_ in(-1,1)],*[T.strap([(1.26,s_*12),(1.24,s_*30),(1.25,s_*52)],.012,.028,sv,taper=True,em=METAL) for s_ in(-1,1)])
    f.belt(1.055,.050,dk,lt,.026,buckle=(.032,.028));f.add(T.shell([.955,1.0,1.04],6,dk,lambda U,t:.024+.02*smooth(1.04,.95,U),t0=-18,t1=18,rim=.008),T.strap([(.965,-16),(.95,0),(.965,16)],.014,.052,lt))
    f.sleeve(ice,x1=.41,k=8,fold=creases(.004,1.1,.5,.31,.05,1.),shade=lit(.16,.36,1.12,1.05));f.both(lambda sd,q:[f.A[sd].band(.30,.022,.010,sv,18,em=METAL),f.A[sd].shell(np.linspace(.40,.57,4),8,dk,.004),f.A[sd].band(.548,.022,.010,sv,18,em=METAL)]);bell(f,ice,ice,wh);f.hands(0x2A4C78,glove=True)
    f.legs(dk,y1=.90,k=6,n=8);f.boots(0x24638E,0x122338,.36,wh,.05,toe=dk);return f.done()
def yara(H):
    t_=0x159086;td=0x0F6A64;sk=0xA66E4C;gold=0xF0B63C;cr=0xF6EAD0;lea=0x643C28;lea2=0x44261C;dark=0x4A2F2A;red=0xC4452E
    f=Fit(H,True,1.04,baggy=.040,tuck=.42,ak=1.04);T=f.T;f.trunk(lambda u,t:t_ if u>.985 else dark,fold=creases(.003,1.6,1.4,1.42,.05,1.))
    f.add(T.shell(np.r_[1.05,1.11,1.18,1.245,1.29],20,lea,off=lambda U,t:.012+.010*smooth(1.09,1.05,U),shade=lit(1.03,1.28,.84,1.08),rim=.010,crease=44),T.band(1.292,.016,.017,gold,20),*[T.strap([(1.055,t),(1.17,t*.96),(1.285,t)],.010,.017,rgb(lea,1.4)) for t in(28,-28,76,-76,150,-150)])
    f.add(*[T.strap([(1.30,s_*20),(1.36,s_*24),(1.42,s_*36),(1.465,s_*60)],.030,.014,lea2,edge=gold) for s_ in(-1,1)],gem(T,1.175,0,.017,0x3CF0D0,gold,.016,sy=1.),*[T.strap([(1.175+.030*np.cos(rad(a)),17*np.sin(rad(a))),(1.175+.054*np.cos(rad(a)),30*np.sin(rad(a)))],.010,.020,gold,taper=False) for a in range(0,360,45)])
    f.belt(1.028,.044,lea2,gold,.026,studs=8);f.add(T.pouch(1.0,-74,.030,.034,.018,lea,lea2,gold,.026))
    f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.09,.57,12),10,sk,0.,lit(.05,.25,.94,1.05)),f.A[sd].shell(np.linspace(.09,.205,4),10,t_,lambda U,t:.008+.008*smooth(.12,.20,U),rim=.010),f.A[sd].band(.203,.014,.018,gold,14),*[f.A[sd].band(.262+.017*i,.010,.006,gold,10,tilt=lambda t,i=i:.004*np.sin(rad(t))) for i in range(2)]])
    f.bracer(.395,.555,gold,cr,.010,bump=.006,flare=.010);f.both(lambda sd,q:[f.A[sd].strap([(.42,0),(.47,0),(.53,0)],[.030,.022,.012],.026,t_)]);f.hands(sk)
    f.legs(dark,fold=both(creases(.006,1.0,.3,.47,.07,1.),creases(.004,.9,1.,.88,.06,2.)))
    f.boots(t_,0x2E1D1C,.39,gold,.050,straps=3,strapc=lea,toe=lea);return f.done()
def vikhr(H):
    from padding import METAL
    cr=0xE8DEC8;cd=0xD0C2A4;ind=0x3A4FA8;idk=0x2A3A80;sk=0xA8683F;gold=0xD09A3E;red=0x8A3A2C;br=0xB98F58;lea=0x6E3A24
    f=Fit(H,False,1.0,.98,baggy=.030,tuck=.36,puff=.006);T=f.T;f.trunk(cr,y0=.90,fold=both(creases(.0035,1.3,.4,1.16,.09,1.),creases(.003,1.2,2.,1.42,.05,1.)))
    # запах рубахи и короткий синий жилет
    f.add(T.strap([(1.09,26),(1.18,14),(1.28,0),(1.37,-14),(1.45,-34)],.030,.010,cd),T.shell(np.r_[1.09,1.16,1.24,1.32,1.39,1.435],20,ind,off=lambda U,t:.014+.006*smooth(1.14,1.09,U),shade=lit(1.05,1.36,.84,1.12),t0=34,t1=326,rim=.010,crease=44),*[T.strap([(1.095,s_*41),(1.20,s_*41),(1.32,s_*42),(1.43,s_*48)],.028,.020,gold,em=METAL) for s_ in(-1,1)],*[T.box(1.335,s_*57,.012,.019,.007,gold,.026,s_*-10,em=METAL) for s_ in(-1,1)],T.band(1.10,.016,.026,gold,20,36,324))
    pa=[(1.45,-58),(1.37,-40),(1.28,-17),(1.19,6),(1.12,28)];f.add(T.strap(pa,.044,.030,lea,edge=gold),*[T.box(np.interp(q,np.linspace(0,1,5),[a for a,_ in pa]),np.interp(q,np.linspace(0,1,5),[b for _,b in pa]),.010,.019,.006,gold,.032,-38) for q in np.linspace(.12,.9,5)])
    # широкий кушак с узлом
    f.add(T.shell([1.0,1.03,1.06,1.09],20,red,lambda U,t:.022+.004*np.sin(U*190),rim=.008),T.strap([(1.075,-30),(1.04,0),(1.02,34)],.022,.030,rgb(red,1.3)),T.stud(1.045,38,.024,.026,rgb(red,1.25),7,.022),hem(T,.80,1.03,4,red,gold,32,56,.034,.075,8,0,.006,4,legs=f.L),T.pouch(1.0,-66,.032,.032,.018,lea,0x54301F,gold,.026))
    f.sleeve(lambda u,t:cr if u<.352 else sk,x1=.57,k=17,n=22,fold=lambda U,T_:.0085*(np.abs(np.sin(rad(T_)*2.5+U*16+.5*np.sin(rad(T_)*2)))**.55-.62)*np.exp(-((U-.275)/.075)**2));f.both(lambda sd,q:[f.A[sd].band(.340,.034,.014,cd,14)])
    # плечи жилета крыльями: светлая ткань лежит поверх рукава, по краю широкая синяя кайма (версия 393)
    wing=lambda U,t:.016+.020*smooth(.09,.215,U)+.010*np.cos(rad(t))*smooth(.06,.16,U)+.0035*np.sin(rad(t)*3+.6)*smooth(.10,.20,U)
    f.both(lambda sd,q:[f.A[sd].shell([.055,.085,.115,.145,.175,.203],16,cr,wing,lit(.05,.20,.90,1.08),t0=-112,t1=112,rim=.010,crease=50),f.A[sd].shell([.190,.198,.212,.226],16,ind,lambda U,t:wing(U,t)+.0015+.0045*smooth(.190,.200,U),t0=-112,t1=112,rim=.012,crease=50)])
    f.bracer(.405,.555,ind,gold,studs=gold,bump=.004);f.hands(sk)
    f.legs(br,k=9,fold=both(creases(.007,1.0,.3,.42,.07,1.),pleat(.004,7,0,.5,.8)));f.boots(0xD9C49A,0x4A3020,.33,None,straps=5,strapc=0x9A7A4E,point=1.,toe=0xB08D5C);return f.done()
def bell(f,col,col2,trim,x0=.350,x1=.585,wide=.046,em=0.):
    """широкий рукав колоколом от локтя: складки к низу, кант по краю и тёмная изнанка"""
    dk=rgb(col2,.45);off=lambda U,t:.007+wide*smooth(x0,x1,U)**1.15+.0060*np.cos(rad(t)*4+.6)*smooth(x0+.05,x1,U)
    def g(sd,q):
        A=f.A[sd];u=np.r_[np.linspace(x0,x1-.024,5),x1-.018,x1];a=A.shell(u,16,lambda U,t:col if U<(x0+x1)/2-.02 else col2 if U<x1-.020 else trim,lambda U,t:off(U,t)+.005*(U>x1-.021),lit(x0,x1,.86,1.08),crease=60);a.em=np.where(np.abs(a.fc-hexc(trim)).max(1)<.004,em,a.em);w=A.shell(u[2:],16,dk,lambda U,t:off(U,t)-.006);w.f=w.f[:,::-1];w.cc=w.cc[:,::-1];return [a,w]
    return f.both(g)
def zola(H):
    from padding import METAL,GLOSS
    dr=0x3E1626;rd=0x9E2420;hot=0xFFA63A;gold=0xC98A32;dk=0x2A2028;sk=0xE6AE8C
    f=Fit(H,True,puff=.010);T=f.T;f.trunk(dr,y0=.90,fold=creases(.003,1.6,1.4,1.42,.05,1.))
    f.add(T.shell(np.r_[1.05,1.11,1.17,1.23,1.275,1.305],20,lambda u,t:0x7C1C1E if abs((t+180)%360-180)<58 else 0x581418,off=lambda U,t:.012+.010*smooth(1.09,1.05,U)+.0*t,shade=lit(1.03,1.28,.80,1.12),t0=11,t1=349,rim=.010,crease=44),T.lace(np.linspace(1.08,1.28,5),11,hot,0.,.0065,.017,0.,gold),T.band(1.308,.016,.018,gold,20,11,349,em=METAL))
    f.add(*[T.strap([(1.06,s_*52),(1.13,s_*40),(1.19,s_*47),(1.25,s_*36),(1.295,s_*42)],[.012,.014,.011,.008,.004],.018,hot,em=.7) for s_ in(-1,1)],*[T.strap([(1.315,s_*12),(1.37,s_*18),(1.43,s_*30),(1.47,s_*52)],.020,.012,gold,em=METAL) for s_ in(-1,1)],gem(T,1.425,0,.020,0xFFD35A,gold,.014))
    f.belt(1.040,.044,dk,hot,.026,buckle=(.028,.024));f.add(vial(f,1.0,60,0xFFB347,off=.04),vial(f,1.0,76,0xE0502A,off=.04))
    f.sleeve(dr,x1=.41,k=9)
    # рукава буфами с прорезями: алые и тёмные доли через одну, внизу золотой обод, как на портрете
    f.both(lambda sd,q:[f.A[sd].shell(np.linspace(.095,.300,12),60,lambda u,t:rd if int((t%360)//30)%2 else 0x34101E,off=lambda U,t:.008+.034*np.sin(np.pi*np.clip((U-.085)/.222,0,1))**.75+.0065*np.abs(np.sin(rad(t)*6))**.6,shade=lambda U,t:.72+.36*np.abs(np.sin(rad(t)*6))**.7,em=GLOSS,crease=50),f.A[sd].band(.308,.024,.012,gold,18,em=METAL),f.A[sd].shell(np.linspace(.40,.57,4),10,sk,.001),f.A[sd].band(.545,.016,.006,gold,14)]);bell(f,dr,rd,hot,em=.4);f.hands(sk)
    f.legs(dk,y1=.90,k=6,n=8);f.boots(0x5A2A28,0x1C1418,.36,None,straps=2,strapc=gold,toe=dk);return f.done()
def neck(H,y,r,h,col,bone):
    """кольцо горжета: пластина вокруг шеи, книзу шире"""
    a=np.arange(12)*2*np.pi/12;return loft(H,[np.c_[np.sin(a)*q,np.full(12,yy),np.cos(a)*q*.96-.012] for yy,q in((y-h*.5,r*1.02),(y-h*.40,r*1.10),(y+h*.35,r),(y+h*.5,r*.90))],col,bone,cap=False,crease=30)
def collar(H,y0,y1,r0,r1,col,trim,open0=5.,open1=24.,flare=.010,lining=None,z0=-.012):
    """стоячий воротник: облегает шею, кверху раскрыт клином, по краю кайма"""
    from tailor import web,rgb as hue
    n=22;L=lining or rgb(col,.62);rows=[(y0,r0,0,col),(y0+(y1-y0)*.35,r0*.40+r1*.60,0,col),(y0+(y1-y0)*.70,r1,0,rgb(col,1.10)),(y1-.012,r1+flare*.6,0,rgb(col,1.14)),(y1-.010,r1+flare*.8,.004,trim),(y1,r1+flare,.004,trim),(y1+.001,r1+flare-.006,0,trim),(y1-.012,r1+flare*.5-.007,0,L),(y0+(y1-y0)*.5,r1-.006,0,L)];G=[];C=[]
    for y,r,o,c in rows:
        u=np.clip((y-y0)/(y1-y0),0,1);w=np.radians(open0+(open1-open0)*u**1.4);a=np.linspace(w,2*np.pi-w,n);dip=.012*u*np.cos(a);G.append(np.c_[np.sin(a)*(r+o),y-dip,np.cos(a)*(r+o)*.98+z0]);C.append(np.repeat(np.array(hue(c),float)[None],n,0))
    return web(H,np.array(G),np.array(C),lambda v:table(H,np.asarray(v)[:,1],{1.48:dict(Chest=1.),1.60:dict(Chest=.55,Neck=.45)}),ref=[(0,g[:,1].mean(),z0) for g in G],cols=False)
def bulat(H):
    rd=0x9A2C20;rd2=0x7E241C;rl=0xB23A26;dk=0x3A2A32;dk2=0x241C24;gold=0xF0B63C;bn=0xEBDCB8
    f=Fit(H,False,1.14,1.14,ak=1.12,lk=1.08);T=f.T;f.trunk(lambda u,t:dk if u>.96 else dk2);cuirass(f,1.085,1.42,0x5A1210,gold,.018,.004,plain=True)
    for i in range(3): f.add(T.shell([.995+.030*i,1.012+.030*i,1.036+.030*i],20,rd2 if i%2 else rd,lambda U,t,i=i:.028-.002*i+.010*smooth(1.036+.030*i,.995+.030*i,U),rim=.008,crease=30))
    # грудь чешуёй: ровные ряды крупных щитков, поверх дуга каймы, круглая бляха и планка до пояса
    import scutes;f.add(*scutes.coat(T,[(1.122+.0425*i,[(k-(5 if i%2 else 4.5))*18. for k in range(11 if i%2 else 10)]) for i in range(7)],18.,.0405,(0x921A1A,0xA2221E,0x841618,0x9A1E1C),off=.024,lift=.013))
    f.add(T.shell([1.392,1.404,1.425,1.455,1.480,1.497],24,0x37313A,lambda U,t:.016+.026*smooth(1.435,1.396,U)+.006*smooth(1.480,1.497,U),rim=.008,crease=40,em=5/255))      # горжет: воронёная сталь
    for s_ in(-1,1): f.add(T.strap([(1.424,s_*3),(1.418,s_*14),(1.422,s_*28),(1.436,s_*44),(1.456,s_*62)],[.020,.018,.018,.018,.016],.040,gold))
    f.add(T.strap([(1.090,0),(1.17,0),(1.26,0),(1.34,0),(1.415,0)],[.030,.030,.031,.033,.036],.050,gold),boss(T,1.420,0,.034,gold,.040));f.add(hem(T,.72,.99,20,dk2,gold,16,344,.032,.106,9,0,.010,4,lambda t:-.05*np.abs(np.sin(rad(t)*4)),legs=f.L));tassets(f,.77,.985,rd,gold,.062,((18,58),(66,114)),3)
    f.belt(1.0,.050,dk2,gold,.044,buckle=(.036,.030))
    f.sleeve(dk,k=9);f.both(lambda sd,q:[f.A[sd].shell([.312,.323,.334,.346,.358],12,rd,lambda U,t:.012+.020*np.exp(-((U-.334)/.014)**2)*np.maximum(0,np.cos(rad(t-20))),t0=-80,t1=120,rim=.008,crease=60)])
    f.bracer(.385,.560,rd,gold,.013,flare=.014,bump=.006);f.hands(dk2,glove=True,plate=(rd2,rd))
    f.legs(dk2,k=9);f.both(lambda sd,q:[f.L[sd].shell([.60,.68,.77,.85],12,rd,lambda U,t:.012+ridge(.010,24)(U,t),t0=-105,t1=105,rim=.010,crease=60),f.L[sd].shell([.485,.505,.525,.545,.580],12,rd2,lambda U,t:.012+.030*np.exp(-((U-.535)/.020)**2)*np.maximum(0,np.cos(rad(t))),t0=-100,t1=100,rim=.010,crease=60),f.L[sd].band(.59,.014,.018,gold,8,-100,100),f.L[sd].shell([.10,.20,.31,.40,.47],14,rd,lambda U,t:.012+ridge(.012,22)(U,t)+.010*smooth(.42,.47,U),rim=.010,crease=50),f.L[sd].band(.465,.014,.026,gold,10),shoe(H,sd,rd2,0x1C1418,rd,1.08,point=.6,trim=gold)]);f.add(*[neck(H,y,r,h_,c,b_) for y,r,h_,c,b_ in((1.500,.098,.040,rd2,'Chest'),(1.545,.084,.075,rd,'Chest'),(1.572,.080,.044,rd2,'Head'),(1.612,.076,.060,dk2,'Head'))]);return f.done()
def mara(H):
    dr=0x5A3A86;dk=0x2A2140;li=0x8E6AC8;sv=0xD8D2E6;so=0x8CFFE0;sk=0xEFC4AE
    f=Fit(H,True,.98);T=f.T;f.trunk(dk,y0=.90,fold=creases(.003,1.6,1.4,1.42,.05,1.))
    f.add(T.shell(np.r_[1.05,1.11,1.17,1.225,1.26],20,lambda u,t:dr if abs((t+180)%360-180)<120 else 0x46306A,off=lambda U,t:.012+.010*smooth(1.09,1.05,U)-.0*t,shade=lit(1.03,1.26,.82,1.12),rim=.010,crease=44),T.band(1.262,.014,.018,sv,20),T.lace(np.linspace(1.075,1.24,4),12,sv,0.,.0065,.018))
    # рёбра из серебра и камень
    f.add(gem(T,1.355,0,.018,so,sv,.020),T.strap([(1.27,0),(1.33,0),(1.41,0)],[.012,.016,.010],.016,sv),*[T.strap([(1.445-.044*k,s_*4),(1.462-.044*k,s_*24),(1.452-.044*k,s_*46),(1.430-.044*k,s_*62)],[.014,.014,.012,.004],.014,sv) for s_ in(-1,1) for k in range(4)])
    f.belt(1.040,.044,0x1E1630,sv,.026,buckle=(.026,.022));f.add(vial(f,1.0,58,so,off=.04,em=.8),T.strap([(1.03,-90),(.965,-74),(.96,-46),(.99,-18)],.009,.036,sv),T.stud(.955,-60,.014,.016,sv,7,.036))
    f.sleeve(dk,x1=.41,k=8,fold=creases(.004,1.1,.5,.31,.05,1.));f.both(lambda sd,q:[f.A[sd].band(.255,.012,.007,sv,14),f.A[sd].band(.315,.014,.007,sv,14),f.A[sd].shell(np.linspace(.40,.57,4),8,sk,.001)]);f.hands(sk,)
    f.legs(dk,y1=.92,k=8,n=10);f.boots(0x382C54,0x141020,.41,None,straps=3,strapc=0x1E1630,buckle=sv,toe=0x1E1630,point=.3);return f.done()
def voron(H):
    co=0x33415E;cd=0x232D44;li=0xD9A02C;gold=0xD29A3E;lea=0x6A4630;lea2=0x432C22;sh=0x8B8478;pt=0x3A3A46;bk=0x1D1F2A;bo=0xE6DAC0
    f=Fit(H,False,1.02,.97,ak=1.02,lk=1.0,baggy=.012,tuck=.44);T=f.T;f.trunk(lambda u,t:lea2 if u>.985 else sh,fold=creases(.003,1.5,.4,1.12,.07))
    # двубортный камзол: отвороты горчичного цвета, два ряда пуговиц, длинные полы
    f.add(T.shell(np.r_[1.0,1.07,1.15,1.23,1.31,1.38,1.44],20,lambda u,t:co if abs((t+180)%360-180)<150 else cd,off=lambda U,t:.014+.008*smooth(1.06,1.0,U),shade=lit(1.0,1.36,.84,1.10),t0=8,t1=352,rim=.010,crease=44))
    for s_ in(-1,1): f.add(T.strap([(1.20,s_*10),(1.28,s_*17),(1.36,s_*25),(1.44,s_*40)],[.012,.050,.082,.050],.020,0xDDA02C,edge=rgb(li,.72)),*[T.stud(y,s_*q,.0115,.011,gold,7,.018) for y,q in((1.05,20),(1.12,20),(1.19,21),(1.26,27),(1.33,36))],T.strap([(1.0,s_*9),(1.10,s_*9),(1.20,s_*10)],.012,.018,rgb(co,1.35)))
    f.add(hem(T,.50,1.02,22,co,li,20,340,.026,.135,8,.5,.014,6,lambda t:-.05*np.cos(rad(t)),legs=f.L));f.belt(1.018,.052,lea2,gold,.030,buckle=(.034,.028),studs=0)
    # перевязь с деревянными пороховыми зарядами
    pa=[(1.45,58),(1.37,42),(1.28,20),(1.19,-4),(1.10,-28),(1.04,-50)];f.add(T.strap(pa,.040,.030,lea,edge=rgb(lea,1.4)));q=np.linspace(0,1,7);up=np.interp(q,np.linspace(0,1,6),[a for a,_ in pa]);tp=np.interp(q,np.linspace(0,1,6),[b for _,b in pa])
    for i,(u,t) in enumerate(zip(up,tp)):
        if not 0<i<6: continue
        c,x,y,z=T.frame(u,t,.040);p=c-V(0,.012,0);m=M.join([rod(H,[p-V(0,.034,0),p-V(0,.028,0),p+V(0,.010,0),p+V(0,.018,0)],[.009,.0145,.0145,.010],0xB4793E if i%2 else 0x9A6432,'Chest',6,crease=50),rod(H,[p+V(0,.016,0),p+V(0,.032,0)],[.0095,.008],gold,'Chest',5)]);f.add(T.put(m))
    f.add(T.pouch(1.0,-66,.036,.036,.020,lea,lea2,gold,.030),T.pouch(1.0,96,.030,.034,.018,lea2,lea,gold,.030))
    # рукава с широкими горчичными обшлагами, перчатки
    f.sleeve(co,x1=.46,k=10,fold=both(creases(.004,1.1,.5,.31,.05,1.),creases(.003,1.0,2.,.20,.05)))
    f.both(lambda sd,q:[f.A[sd].shell([.395,.425,.465,.500],10,li,lambda U,t:.012+.016*smooth(.50,.395,U),lit(.39,.50,1.06,.88),rim=.010,crease=34),f.A[sd].band(.396,.012,.030,rgb(li,.72),10),*[f.A[sd].stud(u,60,.0085,.009,gold,6,.024) for u in(.42,.462)],f.A[sd].shell(np.linspace(.49,.57,4),8,lea2,.006)])
    f.hands(lea2,glove=True)
    f.legs(pt,fold=both(creases(.005,1.0,.3,.50,.06,1.),creases(.004,.9,1.,.88,.06,2.)))
    f.boots(0x3B2A24,0x17110F,.45,lea,.075,straps=2,strapc=lea,buckle=gold,trim=lea2,toe=0x2E211D,flare=.020);return f.done()
OUTFIT=dict(iskra=iskra,lisa=lisa,veresk=veresk,grom=grom,klyk=klyk,sever=sever,yara=yara,vikhr=vikhr,zola=zola,bulat=bulat,mara=mara,voron=voron)
