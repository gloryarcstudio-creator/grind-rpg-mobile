"""Святыни: у каждой земли своя, все одного роста и с одним правилом. shrineN стоит неподвижно (в игре её склеивают с землёй), shrineglowN знаки,
которые загораются цветом силы, shrineheartN самоцвет силы: он парит над чашей, а у отданной святыни опускается и гаснет (Game/Sights.cs).
0 раковина у озера, 1 каменная ладонь в саду статуй, 2 ледяное зеркало, 3 каменный цветок пустыни, 4 когти праотца и его глаз, 5 ниша со свечами у часовни.
Лицом к +z. shrines.py [номера], потом lean.py, matter.py, trim.py и press.py env/ИМЯ. 
Значки: PICS=1 OUT=ПАПКА shrines.py, потом view.js ПАПКА/s portrait env/shrinepicN:…, потом shrines.py icons ПАПКА/s ИКОНКИ (shrineicons.sh делает всё сразу)."""
import sys
from monolith import *
import strikes as K
from strikes import leaf_,unit
from facets import gem,pillow,column
METAL,GLOSS=5.5/255,4.5/255
GOLD3=(0x7A4C18,0xD99A34,0xFFE39A)
def lathe(P,cols,n=24,em=0.,crease=34,at=(0,0,0),cap=True,squash=1.,turn_=0.,lump=None):
    """тело вращения: P [(радиус, высота)], цвет у каждого кольца свой"""
    a=np.arange(n)*2*np.pi/n+turn_;R_=[]
    for i,(r,y) in enumerate(P): k=1 if lump is None else 1+lump(a,i);R_.append(np.c_[np.cos(a)*r*k,np.full(n,y),np.sin(a)*r*k*squash]+V(*at))
    m=loft(RG,R_,0xFFFFFF,B,cap=cap,em=em,crease=crease);C=np.array([hexc(c) for c in(list(cols)*len(P))[:len(P)]]);i=np.r_[np.repeat(np.arange(len(P)),n),0,len(P)-1];m.cc=C[i[m.f]];return m
def hoop(r,y,w,h,cols=GOLD3,n=28,em=METAL,at=(0,0,0),crease=24):
    b=min(w,h)*.55;P=[(r-w,y-h),(r+w-b,y-h),(r+w,y-h+b),(r+w,y+h-b),(r+w-b,y+h),(r-w,y+h),(r-w,y-h)];return lathe(P,[cols[0],cols[0],cols[1],cols[1],cols[2],cols[1],cols[0]],n,em,crease,at,False)
def spun(m,rot,at=(0,0,0),by=(0,0,0)):
    """повернуть вокруг точки by и сдвинуть"""
    m.v=rot.apply(m.v-V(*by))+V(*by)+V(*at)
    if getattr(m,'nn',None) is not None: m.nn=rot.apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    return m
def facet(P,rise,mid,cols,em=.42,inner=.60,rng=None,back=True):
    """огранённая пластина по контуру P (x,y): скос, площадка и вершина с обеих сторон; у каждой грани свой тон"""
    P=np.array(P,float);P=P[::-1] if (P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum()<0 else P;n=len(P);c=P.mean(0);q=c+(P-c)*inner;rng=rng or np.random.default_rng(5);v=[];f=[];t=[]
    for s in((1,-1) if back else(1,)):
        o=len(v);v+=[[x,y,0] for x,y in P]+[[x,y,s*rise] for x,y in q]+[[c[0],c[1],s*mid]];t+=[0]*n+[.62]*n+[1.]
        for i in range(n):
            j=(i+1)%n
            for g in([i,j,n+j],[i,n+j,n+i],[n+i,n+j,2*n]): f.append([o+k for k in(g if s>0 else g[::-1])])
    v=np.array(v);f=np.array(f);m=solid(RG,v,f,0xFFFFFF,B,em,3);N=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if (N[:,2]*np.sign(v[f].mean(1)[:,2]+1e-6)).sum()<0: pass
    tt=np.array(t)[f];X=np.linspace(0,1,len(cols));C=np.array([hexc(c) for c in cols]);cc=np.stack([np.interp(tt,X,C[:,k]) for k in range(3)],-1);tone=np.clip(.92+.34*(N@unit(V(-.45,.8,.3))),.62,1.3)*rng.uniform(.95,1.06,len(f));m.cc=np.clip(cc*tone[:,None,None],0,1);return m
def drop(R_,h,cols,n=9,em=.42,seed=3,y=0.):
    """гранёная капля острием вверх, середина в нуле"""
    P=[(.02,-.42),(.62,-.32),(1.,-.08),(.80,.16),(.42,.36),(.02,.58)];rng=np.random.default_rng(seed);m=lathe([(r*R_,y+q*h) for r,q in P],[0xFFFFFF]*6,n,em,3);t=np.clip((m.v[m.f][...,1]-y)/h+.42,0,1);X=np.linspace(0,1,len(cols));C=np.array([hexc(c) for c in cols]);cc=np.stack([np.interp(t,X,C[:,k]) for k in range(3)],-1);tone=rng.uniform(.84,1.14,(len(m.f)+1)//2);m.cc=np.clip(cc*np.repeat(tone,2)[:len(m.f)][:,None,None],0,1);return m
def twin(h,w,cols,seed,em=.45,n=6):
    """кристалл о двух остриях, середина в нуле; цвет от нижнего острия к верхнему"""
    m=K.gem_(V(0,-h*.55,0),V(0,1,0),h,w,np.random.default_rng(seed),tuple((i/(len(cols)-1),c) for i,c in enumerate(cols)),n);m.em[:]=em;return m
def path(P,W,stops,rng,n=8,flat=1.,up=None,crease=60,em=0.,j=.04,fine=5):
    """трубка по плавной кривой через точки P"""
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t/=t[-1];u=np.linspace(0,1,(len(P)-1)*fine+1);v,f,tt=K.hose(CubicSpline(t,P)(u),np.interp(u,t if len(W)==len(P) else np.linspace(0,1,len(W)),W),n,flat,up);m=K.ramp(K.skin(v,f,crease),stops,tt,rng,j);m.em[:]=em;return m
def foliage(L,rng,cols,em=0.):
    """листья: [(место, куда, верх, длина, ширина)]"""
    o=[]
    for p,d,u,l,w in L: v,f=leaf_(V(*p),V(*d),V(*u),l,w);c=cols[int(rng.integers(len(cols)))];m=K.ramp(K.skin(v,np.array(f),20),((0,mixed_(c,.62)),(.5,c),(1,mixed_(c,1.22))),np.array([0,.45,1,.45,.5,.45]),rng,.06);m.em[:]=em;o.append(m)
    return o
def mixed_(c,k): q=np.clip(hexc(c)*k,0,1)*255;return (int(q[0])<<16)|(int(q[1])<<8)|int(q[2])
def threads_(f,at,face,lines,k,w=.024,lift=.012,em=1.):
    """знак на камне светлой нитью"""
    o=[]
    for P in tracks(f,at,face,lines,k):
        if len(P)>1: N=slope(f,P);o.append(ribbon_(P+N*lift,N,w,0xFFFFFF,em))
    return o
def ripple(y,rs,n=28,em=1.,at=(0,0,0),w=.018,sq=1.): return [lathe([(r-w,y),(r+w,y)],[0xFFFFFF],n,em,60,at,False,sq) for r in rs]
def out(i,base,glow,heart,ao_=.45):
    if os.environ.get('PICS'): return picture(i,base,glow,heart,ao_)
    s=S();s.mesh(base,ao_,dist=.4);a=s.save(f'shrine{i}');s=S()
    for m in flatl(glow): m.em[:]=np.where(m.em>.5,1,m.em)
    s.mesh(glow,0);b=s.save(f'shrineglow{i}');s=S();s.mesh(heart,0);return a,b,s.save(f'shrineheart{i}')
from sculpt import flatl
SEAT=((1.24,.08),(2.06,.04),(1.50,.40),(2.02,0),(1.16,0),(1.26,-.12));LIGHT=(0x5CE0FF,0xFFB43C,0x8FB8FF,0x7CF05A,0xFF6A3C,0x8CFFC0)      # как в Game/Sights.cs и Core/Sights.cs
def picture(i,base,glow,heart,ao_):
    """святыня целиком, одной моделью: с неё снимают значок для карты и заданий"""
    s=S();s.mesh(base,ao_,dist=.4)
    for m in flatl(glow): m.cc=np.tile(hexc(LIGHT[i]),(len(m.f),3,1)).astype(float);m.em[:]=np.where(m.em>.5,1,m.em)
    s.mesh(glow,0);k=1.35 if i!=4 else 1.12
    for m in flatl(heart): m.v=(E(-12,0,0) if i==4 else E(0,14,0)).apply(m.v)*k+V(0,SEAT[i][0]+(.06 if i!=3 else -.24),SEAT[i][1])
    s.mesh(heart,0);return s.save(f'shrinepic{i}')
def icons(src,dst):
    """снимки из view.js portrait -> значки 160 на 160 с тёмной обводкой, как у остальных"""
    from PIL import Image,ImageFilter
    for i in range(6):
        a=Image.open(f'{src}/env/shrinepic{i}.png').convert('RGBA');A=np.array(a).astype(float);b=Image.fromarray((A[...,3]>40).astype('u1')*255).getbbox();a=a.crop(b);k=144/max(a.size);a=a.resize((round(a.width*k),round(a.height*k)),Image.LANCZOS);o=Image.new('RGBA',(160,160));o.paste(a,((160-a.width)//2,(160-a.height)//2),a)
        big=o.getchannel('A').resize((640,640),Image.BICUBIC).filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3)).point(lambda v:min(255,int(v*1.6))).resize((160,160),Image.LANCZOS);r=Image.new('RGBA',(160,160),(26,20,40,0));r.putalpha(big);r.alpha_composite(o);r.save(f"{dst}/{'shrine' if i==0 else f'shrine_{i}'}.png")
# ---------- 0. раковина у озера ----------
LAKE=dict(deep=0x35506A,low=0x6F93AC,top=0xBFDCE8,pale=0x8FB2C6,sand=0x6A8440,edge=0xEAF8FC)
def scallop(c,R_,tilt,ribs=11,span=1.20):
    J=ribs*4+1;K_=9;th=np.linspace(-span,span,J);r=np.r_[.10,np.linspace(.22,1,K_-1)];rib=.5+.5*np.cos(th/span*np.pi*ribs);rib=rib**.8;G=[];C=[];pal=[0xFFF6EA,0xFFE0CC,0xFF9E8E,0xFFD2BE,0xF27F86,0xFFE9DA];X=np.array([0,.30,.52,.68,.86,1.])
    def side(q,back):
        R1=R_*(.80+.20*np.cos(th*1.15))*(1+.055*(rib-.5)*q);z=.40*R_*q**2.3*(1-.35*np.abs(np.sin(th)))+.22*R_*np.sin(th)**2*q+.075*R_*(rib-.5)*q**.7-(0 if not back else .055*R_)
        c_=np.array([[np.interp(q,X,[hexc(p)[k] for p in pal]) for k in range(3)]]*J)*(.80+.24*rib)[:,None]
        if back: c_=c_*np.array([.86,.70,.74])
        return np.c_[R1*q*np.sin(th),R1*q*np.cos(th),z],c_
    for q in r: g,k=side(q,False);G.append(g);C.append(k)
    for q in r[::-1]: g,k=side(q,True);G.append(g);C.append(k)
    m=PS.sheet(RG,np.array(G),np.array(C),B,GLOSS,wrap=False,crease=50);m.v=E(tilt,0,0).apply(m.v)+V(*c);m.nn=E(tilt,0,0).apply(m.nn.reshape(-1,3)).reshape(-1,3,3)
    if ((m.nn[:,0]*V(0,0,1)).sum(1)[:len(m.f)//2]).mean()<0: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1]
    return m
def whelk(p,k,turn_,rng,cols=((0,0xE98C7C),(.5,0xFFD9BE),(1,0xFFF6E8))):
    """витая ракушка: труба по спирали, к макушке тоньше"""
    t=np.linspace(0,1,34);a=t*2*np.pi*3.2;r=.11*(1-t)**1.1;P=np.c_[np.cos(a)*r,.05+t*.20,np.sin(a)*r];v,f,tt=K.hose(P,.085*(1-t)**.9+.006,7);m=K.ramp(K.skin(v,f,60),cols,tt,rng,.03);m.em[:]=GLOSS;m.v=(R.from_euler('yxz',turn_,degrees=True).apply(m.v))*k+V(*p);return m
def lake():
    rng=np.random.default_rng(700);F=[]
    for k in range(9): a=k*2*np.pi/9+rng.uniform(-.1,.1);F.append(pebble((np.cos(a)*.62,.09,np.sin(a)*.60),(rng.uniform(.19,.25),rng.uniform(.13,.18),rng.uniform(.16,.21)),700+k,EU(rng.uniform(-8,8),-np.degrees(a)+90,rng.uniform(-8,8))))
    F+=[pebble((0,.12,-.02),(.52,.22,.50),720),pebble((-.34,.24,-.44),(.26,.22,.20),721),pebble((.36,.22,-.42),(.24,.24,.20),722)];f=join(F,.014);ms=[stone(f,(-1.,-.08,-.98),(1.,.62,.95),.032,1500,701,LAKE,crease=34)]
    ms.append(lathe([(.20,.20),(.24,.30),(.44,.40),(.60,.52),(.655,.60),(.655,.645),(.60,.655),(.55,.60),(.50,.56)],[0x3F5E7A,0x5E86A2,0x7FA8C0,0xA6CADA,0xCDE6EE,0xE4F6FA,0xD2ECF2,0x7FB0C8,0x3C7FA6],28,GLOSS,40,(0,0,.02),lump=lambda a,i:.018*np.cos(a*14)*(2<i<7)))
    ms.append(hoop(.665,.60,.022,.020,at=(0,0,.02)))
    w=lathe([(.575,.602),(.40,.606),(.20,.606),(.0005,.606)],[0x1E86C8,0x36B4E4,0x7CE0F6,0xC8FAFF],26,.30,60,(0,0,.02),False);w.f,w.cc=(w.f,w.cc) if np.cross(w.v[w.f[0,1]]-w.v[w.f[0,0]],w.v[w.f[0,2]]-w.v[w.f[0,0]])[1]>0 else (w.f[:,::-1],w.cc[:,::-1]);ms.append(w)
    ms.append(scallop((0,.40,-.40),1.42,-11));ms.append(lathe([(.02,.30),(.17,.32),(.20,.42),(.13,.52),(.02,.55)],[0xF6C8B4,0xFFE6D4,0xFFF4E6,0xFFF4E6,0xFFF8F0],14,GLOSS,50,(0,0,-.36)))
    ms+=[whelk((-.74,.20,.36),1.15,(40,18,64),rng),whelk((.70,.14,.50),.95,(-60,10,-58),rng,((0,0x7A9AD0),(.5,0xD8E2FA),(1,0xFFFFFF))),whelk((.80,.24,-.18),.8,(20,0,-30),rng)]
    # кувшинка в чаше
    c=V(-.33,.612,.30);L=[]
    for k in range(9): a=k*2*np.pi/9;d=V(np.cos(a),.55,np.sin(a));L.append((c+V(np.cos(a),0,np.sin(a))*.02,d,V(-np.cos(a)*.5,1,-np.sin(a)*.5),.17,.052))
    for k in range(6): a=k*2*np.pi/6+.4;d=V(np.cos(a),1.5,np.sin(a));L.append((c,d,V(-np.cos(a),.6,-np.sin(a)),.15,.042))
    ms+=foliage(L,rng,(0xFFB6D2,0xFFD2E4,0xFF9CC4),GLOSS);ms.append(lathe([(.035,.61),(.045,.66),(.02,.70)],[0xF0A020,0xFFD050,0xFFF0A0],8,0,60,(c[0],0,c[2])))
    for a,r in((2.3,.50),(.25,.46)): p=np.arange(12)*2*np.pi/13+.35;q=np.c_[np.cos(p)*.15,np.zeros(12),np.sin(p)*.15];v=np.vstack([[0,.004,0],q]);v=v+V(np.cos(a)*r*.8,.612,np.sin(a)*r*.8);f=np.array([[0,k+2,k+1] for k in range(11)]);m=K.ramp(K.skin(v,f,60),((0,0x9ED860),(1,0x4E9A3E)),np.r_[0,np.ones(12)],rng,.05);ms.append(m)
    g=ripple(.618,(.16,.27),at=(0,0,.02))+ripple(.618,(.40,),at=(0,0,.02),w=.012)
    return out(0,ms,g,[drop(.21,.62,(0x1268C8,0x2EA6F0,0x86E4FF,0xF4FEFF),em=.40)])
# ---------- 1. каменная ладонь ----------
def fist():
    rng=np.random.default_rng(710);F=[hew((0,.15,0),(.66,.21,.60),711,EU(0,5,0),7,.05,(.86,.96)),hew((.02,.44,-.02),(.48,.13,.43),712,EU(1.5,-6,1),6,.045,(.86,.96)),hew((.76,.07,.40),(.13,.10,.12),713,EU(10,30,14),7,.04),hew((-.72,.06,.48),(.11,.09,.10),714,EU(-8,50,6),7,.04)];f=join(F,.012);cut=[((0,.15,0),(0,0,1),SIGNS[1],.50,.040)]
    ms=[stone(signed(f,cut),(-.95,-.08,-.75),(.95,.68,.75),.028,1000,711,LIMES,crease=34)]
    w=V(0,1.12,-.04);Y=V(0,1,0);o=[box((0,.80,-.05),(.185,.34,.165),0,B,E(0,8,0),rd=.07,k=.04),box(w+V(0,.13,-.01),(.30,.135,.25),0,B,E(9,0,0),rd=.075,k=.05),box(w+V(0,.05,.10),(.22,.10,.16),0,B,E(24,0,0),rd=.07,k=.05),ell(w+V(0,.33,.04),(.24,.17,.21),0,B,k=.05,sub=True)]
    for x,z,yaw,L,q in((-.235,-.10,-62,.94,.080),(-.095,-.20,-20,1.08,.084),(.070,-.21,16,1.12,.084),(.225,-.12,54,1.0,.080),(.285,.10,112,.80,.092)):      # пальцы сзади и с боков, большой спереди справа: ладонь открыта к зрителю
        ro=R.from_euler('y',180-yaw,degrees=True);d=ro.apply(V(0,0,1));b=w+V(x,.15,z);T=((58,.20),(8,.19),(-34,.17));p=b
        for j,(t,l) in enumerate(T):      # наклон фаланги от отвеса наружу
            u=Y*np.cos(np.radians(t))+d*np.sin(np.radians(t));l=l*L;e=p+u*l;ax=np.stack([np.cross(u,d),u,np.cross(np.cross(u,d),u)],1);h=q*(1-.08*j);o.append(box((p+e)/2,(h,l*.5+.028,h*.86),0,B,R.from_matrix(ax),rd=.034,k=.010 if j else .03));p=e
    h=field(o);hm=stone(h,(-.72,.44,-.72),(.72,1.98,.62),.0215,2900,716,LIMES,rough=.012,crease=32,h=60.);big=lambda m:(setattr(m,'v',(m.v-V(0,.74,-.05))*1.24+V(0,.74,-.05)),m)[1];hm.cc=np.clip(hm.cc*1.14,0,1);ms.append(big(hm))
    # наруч: кованая бронза в золотой кайме, янтарь в гнёздах
    ms.append(lathe([(.262,.56),(.300,.58),(.292,.72),(.262,.88),(.285,.96),(.262,.98),(.20,.95)],[0x5A3A22,0x8A5A30,0xA06C38,0xB47C42,0xCC9450,0xB07A40,0x5A3A22],20,METAL,34,(0,0,-.05)));ms+=[hoop(.300,.585,.026,.028,at=(0,0,-.05),n=22),hoop(.280,.965,.028,.026,at=(0,0,-.05),n=22),hoop(.283,.77,.020,.016,at=(0,0,-.05),n=22)]
    for k in range(5): a=np.pi*(.10+.20*k);p=V(np.cos(a)*.292,.675,np.sin(a)*.292-.05);n_=V(np.cos(a),0,np.sin(a));ms+=[spun(lathe([(.058,-.01),(.055,.018),(.040,.022)],GOLD3,10,METAL,30,cap=False),R.align_vectors([n_],[[0,1,0]])[0],p),spun(lathe([(.042,.0),(.034,.030),(.01,.042)],[0xD86A08,0xFFB030,0xFFF0B0],6,.40,6),R.align_vectors([n_],[[0,1,0]])[0],p)]
    ms+=cushions(f,((-.40,.22,.10),(.36,-.30,.13),(.56,.30,.07),(-.58,-.38,.09)),717,high=.04);L=[]
    for a0,a1,y0 in((.3,2.6,.56),(3.4,5.4,.50)):      # плющ обвил ступень
        t=np.linspace(0,1,12);P=np.c_[np.cos(a0+t*(a1-a0))*.50,y0-.30*t+.03*np.sin(t*9),np.sin(a0+t*(a1-a0))*.46];P=P-slope(f,P)*f(P)[:,None];N=slope(f,P);ms.append(path(P[::2]+N[::2]*.012,[.016,.012,.006],((0,0x5A4428),(1,0x6A8038)),rng,5));L+=[(P[i]+N[i]*.02,N[i]*.5+rng.normal(size=3)*.5+V(0,-.3,0),N[i],rng.uniform(.10,.15),.045) for i in range(1,12)]
    ms+=foliage(L,rng,(0x5E8E34,0x7CAE40,0x98C452))
    g=threads_(f,(0,.15,0),(0,0,1),SIGNS[1],.50)+[big(m) for m in threads_(h,(0,1.21,-.04),(0,.2,1),(((-.20,.0),(-.07,.05),(.05,-.02),(.21,.04)),((.05,-.02),(.02,-.12))),1.,.014)]
    return out(1,ms,g,[twin(.66,.17,(0xC85A00,0xFF9A1C,0xFFC850,0xFFF2C0),718)])
# ---------- 2. ледяное зеркало ----------
FROST=dict(deep=0x33608E,low=0x7FB0D6,top=0xD8EEFA,pale=0xA4CBE6,sand=0x8FB2DA,edge=0xFFFFFF)
def mirror():
    rng=np.random.default_rng(730);F=[hew((0,.15,-.05),(.60,.24,.42),731,EU(0,4,0),9,.05,(.84,.95),.10),hew((-.52,.12,.12),(.25,.17,.24),732,EU(4,24,8),8,.05),hew((.54,.11,.10),(.24,.16,.22),733,EU(-4,-30,-6),8,.05),hew((0,.42,-.08),(.34,.16,.22),734,EU(0,-5,0),7,.045,(.86,.96),.1)];f=join(F,.014)
    ms=[stone(f,(-.95,-.08,-.70),(.95,.70,.60),.030,1100,731,FROST,crease=30)];c=V(0,1.20,-.04);rot=E(-15,0,0);TW=lambda m:spun(m,rot,c)
    n=36;a=np.arange(n)*2*np.pi/n;G=[];C=[]
    for q in(.60,.50,.38,.24,.10,.0004):
        x,y=np.cos(a)*q,np.sin(a)*q;G.append(np.c_[x,y,np.full(n,.035+.05*(1-(q/.6)**2))]);u=np.clip((x*.55+y*.85)/1.2+.5,0,1);band=np.exp(-((x*.80-y*.60+.16)/.085)**2)*.75+np.exp(-((x*.80-y*.60-.06)/.035)**2)*.55
        C.append(np.clip(PS.ramp(u,(0x1C4E96,0x3E8FD6,0x8CD0F6,0xD6F2FF))*(1-band[:,None]*.8)+band[:,None]*.8,0,1))
    d=PS.sheet(RG,np.array(G),np.array(C),B,GLOSS,wrap=True,crease=80)
    if d.nn[:,0,2].mean()<0: d.f=d.f[:,::-1];d.nn=-d.nn[:,::-1];d.cc=d.cc[:,::-1]
    ms.append(TW(d));tw=lambda r,w,h,y,cols,n=36:TW(spun(hoop(r,y,w,h,cols,n),E(90,0,0)));SILV=GOLD3
    ms+=[tw(.655,.075,.060,0,SILV),tw(.655,.030,.090,.0,(0x1E3C78,0x3E6CC0,0x9CC8FF)),TW(spun(lathe([(.62,-.07),(.40,-.10),(.02,-.11)],[0x4A74A8,0x5C8CC4,0x7CACDC],24,GLOSS,50),E(90,0,0)))]
    for k in range(8): b=k*np.pi/4+np.pi/8;p=V(np.cos(b)*.655,np.sin(b)*.655,.06);ms.append(TW(spun(lathe([(.075,-.01),(.066,.03),(.03,.065)],[0x1450C0,0x3C9CFF,0xE4F8FF],6,.40,4),E(90,0,0),p)))
    ice=(0x143E94,0x2A7CD6,0x74C4F8,0xECFAFF)      # друзы растут с боков и сзади, вразнобой
    for b,L,w,z in((-162,.62,.12,-.16),(-138,.95,.14,-.20),(-112,.72,.11,-.22),(-84,1.02,.13,-.24),(-60,.60,.09,-.20),(-34,.50,.08,-.22),(38,.62,.09,-.22),(66,.92,.12,-.24),(92,.66,.10,-.20),(116,1.04,.14,-.22),(142,.66,.12,-.18),(164,.52,.11,-.15)):
        s_=V(np.sin(np.radians(b)),np.cos(np.radians(b)),0);p=V(0,.80,0)+V(s_[0]*.42,s_[1]*.30,z);ms.append(gem(RG,rng,p,V(s_[0],s_[1]+.42,-.10),L,w,ice,n=6,tip='blade' if abs(b)%3 else 'point',ems=(.05,.16)))
    for x,z,h,t in((-.66,.34,.40,-20),(-.50,.44,.26,8),(.62,.38,.46,18),(.80,.18,.28,34),(-.84,.10,.34,-36)): ms.append(gem(RG,rng,V(x,.02,z),V(np.sin(np.radians(t)),1,.25),h,.075,ice,n=6,tip='point',ems=(.04,.14)))
    ms+=[pillow(x,y,z,r,rng,.36) for x,y,z,r in((-.50,.27,.13,.24),(.52,.25,.10,.22),(.30,.36,-.36,.20),(-.22,.36,-.38,.20))]
    g=[TW(spun(m,E(90,0,0),(0,0,.075))) for m in ripple(0,(.565,),36,w=.016)]+threads_(f,(0,.19,0),(0,0,1),SIGNS[3],.44)
    P=[(0,.34),(.21,.27),(.27,.03),(.17,-.22),(0,-.38),(-.17,-.22),(-.27,.03),(-.21,.27)];return out(2,ms,g,[facet(P,.075,.115,(0xF0FAFF,0x3C86FF,0xB4DEFF),.40,.62)])
# ---------- 3. каменный цветок ----------
SANDY=dict(deep=0x8A4E2C,low=0xD09058,top=0xF6D49A,pale=0xE0AC74,sand=0xE8C084,edge=0xFFF0CC)
def bloom():
    rng=np.random.default_rng(740);F=[hew((np.cos(a)*.52,.10,np.sin(a)*.50),(.20,.15,.17),741+k,EU(0,-np.degrees(a)+90,0),6,.045,(.84,.95)) for k,a in enumerate(np.arange(8)*2*np.pi/8+.2)]+[hew((0,.16,0),(.44,.18,.42),750,EU(0,12,0),6,.05)];f=join(F,.010)
    ms=[stone(f,(-.90,-.08,-.88),(.90,.50,.88),.030,1000,741,SANDY,crease=34)]
    ms.append(lathe([(.30,.30),(.34,.36),(.30,.42),(.40,.50),(.53,.62),(.565,.74),(.52,.84),(.50,.88),(.585,.93),(.60,.985),(.55,1.0),(.50,.95),(.44,.90)],[0xA85A30,0xC8743E,0xB0602F,0xC8743E,0xDC8C50,0xE69A5C,0xD8874A,0xB0602F,0xE8A468,0xF6BE82,0xE8A468,0x8A4A28,0x5A3420],30,0,40))
    ms+=[hoop(.555,.835-.005,.022,.020,n=30),hoop(.585,.955,.028,.018,n=30),hoop(.335,.385,.022,.026,n=22)]
    for k in range(14):      # поясок из бирюзовых плиток
        a=k*2*np.pi/14;p=V(np.cos(a)*.566,.705,np.sin(a)*.566);q=R.align_vectors([V(np.cos(a),-.06,np.sin(a))],[[0,0,1]])[0];tl=facet([(-.085,.075),(.085,.075),(.085,-.075),(-.085,-.075)] if k%2 else [(0,.085),(.085,0),(0,-.085),(-.085,0)],.018,.022,(0x0E6A70,0x2CC2BC,0x9CF2E6) if k%2 else (0xB8741E,0xF0B848,0xFFE8A8),GLOSS,.72,rng,False);r_=np.degrees(np.arctan2(np.cos(a),np.sin(a)));ms.append(spun(tl,E(-6,r_,0),p))
    def petal(a,r0,y0,L,W,e0,e1,cols,T=.34):
        t=np.linspace(0,1,9);d=V(np.cos(a),0,np.sin(a));el=np.radians(e0+(e1-e0)*t);P=np.cumsum(np.vstack([[r0*d+V(0,y0,0)],(np.cos(el)[:,None]*d+np.sin(el)[:,None]*V(0,1,0))[1:]*L/8]),0);side=np.cross(V(0,1,0),d);v,f,tt=K.hose(P,W*np.array([.42,.66,.86,.98,1.,.90,.66,.34,.02]),8,T,lambda p:side);m=K.ramp(K.skin(v,f,46),cols,tt,rng,.05);m.em[:]=GLOSS;return m
    A=((0,0x2E6E4C),(.35,0x4FA868),(.72,0x9ADC86),(.90,0xF6A8B8),(1,0xE8487E));Bc=((0,0x3C8454),(.4,0x74C878),(.75,0xC2F0A0),(.92,0xFFB8C4),(1,0xF0588C))
    for n_,r0,y0,L,W,e0,e1,c in((9,.20,.90,.66,.175,8,52,A),(8,.15,.94,.54,.155,30,72,A),(6,.10,.97,.42,.125,52,92,Bc),(4,.05,1.0,.30,.09,70,100,Bc)):
        for k in range(n_): ms.append(petal(k*2*np.pi/n_+n_*.7+rng.uniform(-.06,.06),r0,y0,L*rng.uniform(.94,1.06),W,e0+rng.uniform(-4,4),e1+rng.uniform(-6,6),c))
    # у подножия круглые кактусы с цветком
    for x,z,r in((-.72,.42,.17),(-.52,.62,.11),(.74,.30,.14)):
        m=lathe([(r*.5,.0),(r*.95,r*.35),(r*1.02,r*.85),(r*.75,r*1.4),(r*.15,r*1.62)],[0x2A6A48,0x3E8E58,0x58B068,0x84CC7C,0xC4EC9C],20,0,60,(x,0,z),lump=lambda a,i:.09*np.cos(a*10));ms.append(m);ms+=foliage([(V(x,r*1.56,z),V(np.cos(q),.9,np.sin(q)),V(-np.cos(q),1,-np.sin(q)),r*.62,r*.20) for q in np.arange(6)*np.pi/3],rng,(0xFF5C9A,0xFF86B4))
    g=[lathe([(.578,.783),(.576,.803)],[0xFFFFFF],30,1.,60,cap=False),lathe([(.548,.605),(.556,.625)],[0xFFFFFF],30,1.,60,cap=False)]
    hc=(0x1E8A1E,0x5CD63A,0xC8FF6A,0xFFFFD8);H=[drop(.19,.56,hc,8,.42,741)]
    for k in range(5): a=k*2*np.pi/5;H.append(petal(a,.10,-.20,.26,.07,25,95,((0,0xC07A18),(.6,0xFFC24A),(1,0xFFF0B4)),.30))
    for q in H[1:]: q.em[:]=METAL
    return out(3,ms,g,H)
# ---------- 4. когти праотца ----------
CHAR=dict(deep=0x2A2028,low=0x5C4A54,top=0x9C8890,pale=0x74606A,sand=0x6A4A44,edge=0xD8C4C0)
def talons():
    rng=np.random.default_rng(760);F=[hew((np.cos(a)*r,h*.5-.04,np.sin(a)*r),(.19,h*.5+.06,.18),761+k,EU(rng.uniform(-5,5),rng.uniform(0,60),rng.uniform(-5,5)),7,.04,(.82,.94)) for k,(a,r,h) in enumerate(((.2,.55,.24),(.95,.60,.18),(1.75,.56,.22),(2.55,.60,.26),(3.3,.55,.34),(4.1,.58,.40),(4.9,.56,.44),(5.7,.58,.32)))]+[hew((0,.17,0),(.40,.22,.38),770,EU(0,20,0),8,.05)];f=join(F,.008)
    ms=[stone(f,(-.95,-.08,-.92),(.95,.62,.92),.030,1300,761,CHAR,crease=30)];horn=((0,0x2C1618),(.30,0x6A3226),(.62,0xD08A4C),(.86,0xF8DCA4),(1,0xFFF8E0));hide=((0,0x3C1C22),(.5,0x7A2E2C),(1,0x9C4030))
    for k,(a,h,s_) in enumerate(((.62,1.0,1.),(2.52,1.0,1.),(3.86,1.18,1.08),(5.56,1.18,1.08))):
        d=V(np.cos(a),0,np.sin(a));Y=V(0,1,0);P=[d*.50+Y*.10,d*.66+Y*.42*h,d*.70+Y*.78*h];Q=[P[2]-Y*.05,d*.66+Y*1.06*h,d*.50+Y*1.38*h,d*.25+Y*1.60*h];ms.append(path(P,[.17*s_,.155*s_,.135*s_],hide,rng,10))
        side=np.cross(Y,d)
        for j in range(5):      # чешуя находит сверху вниз
            y=.22+.135*j;c=d*np.interp(y,(.1,.42,.78),(.50,.66,.70))+Y*y*h
            for q in(-1,0,1): o=unit(d*np.cos(q*.85)+side*np.sin(q*.85));v,g_=leaf_(c+o*.118*s_+Y*.03,V(0,-1,0)+o*.28,o,.21*s_,.090*s_);m=K.ramp(K.skin(v,np.array(g_),20),((0,0x5E2424),(.5,0xA8402E),(1,0xF08A4A)),np.array([.0,.4,1,.4,.5,.4]),rng,.08);m.em[:]=GLOSS;ms.append(m)
        ms.append(path([P[2]-Y*.07-d*.0,P[2]+Y*.02],[.165*s_,.150*s_],((0,0xB47A2A),(1,0xFFDE90)),rng,12,em=METAL,crease=30,fine=2));m=path(Q,[.140*s_,.125*s_,.080*s_,.010],horn,rng,10,flat=.86,up=lambda p,side=side:side);m.em[:]=GLOSS;ms.append(m)
    for k in range(7): a=rng.uniform(0,6.3);r=rng.uniform(.74,.90);ms.append(gem(RG,rng,V(np.cos(a)*r,-.02,np.sin(a)*r),V(np.cos(a)*.3,1,np.sin(a)*.3),rng.uniform(.10,.20),.055,(0x8A2408,0xE85A18,0xFFC060),n=5,ems=(.2,.5)))
    g=threads_(f,(0,.18,0),(0,0,1),SIGNS[4],.55,.020)
    for a in np.arange(6)*np.pi/3+.3: t=np.linspace(.08,.60,8);P=np.c_[np.cos(a+.25*np.sin(t*7+a))*t,np.full(8,.9),np.sin(a+.25*np.sin(t*7+a))*t]; \
        d_=np.zeros(8);[d_.__iadd__(np.clip(f(P-np.c_[np.zeros(8),d_,np.zeros(8)]),-.2,.2)*.8) for _ in range(60)];P=P-np.c_[np.zeros(8),d_,np.zeros(8)];g.append(ribbon_(P+V(0,.012,0),np.tile(V(0,1,0),(8,1)),(.026*np.sin(np.pi*np.linspace(.15,.9,8)))[:,None],0xFFFFFF,1))
    # глаз: раскалённая радужка, щель зрачка, сзади корка
    r=.27;U=np.radians([0,9,18,27,36,45,54,62,70,84,104,128,152,180]);n=30;a=np.arange(n)*2*np.pi/n;G=[];C=[];pal=((0,0xFFF6B0),(.16,0xFFE070),(.34,0xFFA62A),(.42,0xF0601A),(.47,0x8A1E10),(.53,0x4A1418),(.75,0x3A1A20),(1,0x2A1218))
    for u in U: G.append(np.c_[np.sin(u)*np.cos(a)*r,np.sin(u)*np.sin(a)*r,np.full(n,np.cos(u)*r)]);q=u/np.pi;c=np.array([np.interp(q/.9 if q<.45 else q,[p[0] for p in pal],[hexc(p[1])[k] for p in pal]) for k in range(3)]);C.append(np.clip(np.tile(c,(n,1))*(1+(.22 if .05<q<.36 else .05)*np.where(np.arange(n)%2,1,-1))[:,None],0,1))
    e=np.where(np.degrees(U)<60,.55,np.where(np.degrees(U)<72,.2,GLOSS));m=PS.sheet(RG,np.array(G),np.array(C),B,e,wrap=True,crease=80)
    if (m.nn[:,0]*m.v[m.f[:,0]]).sum()<0: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1]
    t=np.linspace(-1,1,13);P=np.c_[np.zeros(13),t*.175,np.zeros(13)];P[:,2]=np.sqrt((r+.006)**2-P[:,1]**2);sl=ribbon_(P,P/r,(.048*(1-np.abs(t)**1.6)+.002)[:,None],0x160606,GLOSS);gl=lathe([(.034,0),(.004,.004)],[0xFFFFFF],8,.9,60,cap=False);gl=spun(gl,R.align_vectors([unit(V(-.34,.42,1))],[[0,1,0]])[0],unit(V(-.34,.42,1))*(r+.008))
    lid=[];
    for s_ in(1,-1):      # тяжёлые веки из чешуи
        for k in range(9): b=np.radians(20+k*17.5);z=np.radians(64);p=V(np.cos(b)*np.sin(z),s_*np.sin(b)*np.sin(z),np.cos(z))*(r+.012);d=unit(V(np.cos(b),s_*np.sin(b),-.6));v,g_=leaf_(p-d*.03,d,p/r,.17,.062);q=K.ramp(K.skin(v,np.array(g_),20),((0,0xC85A30),(.5,0x8A3428),(1,0x4A1C20)),np.array([0,.4,1,.4,.5,.4]),rng,.08);q.em[:]=GLOSS;lid.append(q)
    return out(4,ms,g,[m,sl,gl]+lid)
# ---------- 5. ниша со свечами ----------
CHAPEL=dict(deep=0x36424E,low=0x6E8088,top=0xB6C6C8,pale=0x889A9E,sand=0x55703C,edge=0xE4F0EE)
def lamp():
    rng=np.random.default_rng(780)
    def ogive(p,w,y0,c): x=np.abs(p[:,0]);r=w+c;return np.where(p[:,1]>y0,np.sqrt((x+c)**2+(p[:,1]-y0)**2)-r,x-w)
    wall=lambda p:smax(smax(ogive(p,.55,1.12,.42),np.abs(p[:,2]+.34)-.22,.03),.10-p[:,1],.02);hole=lambda p:np.maximum(ogive(p,.355,1.10,.36),np.maximum(-(p[:,2]+.36),.50-p[:,1]));rim=lambda p:np.maximum(np.abs(ogive(p,.455,1.11,.39))-.055,np.maximum(np.abs(p[:,2]+.10)-.05,.42-p[:,1]))
    seams=[]      # швы кладки: по дуге и по столбам
    def f0(p): return smax(np.minimum(wall(p),rim(p)),-hole(p),.02)
    def step(p,r,y): return smax(np.sqrt(p[:,0]**2+(p[:,2]+.10)**2)-r,np.abs(p[:,1]-y*.5)-y*.5,.03)
    def f1(p): return np.minimum(step(p,.86,.17),step(p,.62,.36))
    def cutr(p,r0,y0,y1,n,ph): a=np.arctan2(p[:,0],p[:,2]+.10);q=np.sqrt(p[:,0]**2+(p[:,2]+.10)**2);d=np.abs(((a/(2*np.pi)*n+ph)%1)-.5)*2*np.pi/n*q;return np.maximum(d-.011,np.maximum(r0-q,np.maximum(y0-p[:,1],p[:,1]-y1)))
    def f(p):
        d=np.minimum(f0(p),f1(p))
        for r0,y0,y1,n,ph in((.60,-.1,.2,13,.1),(.36,.17,.4,9,.3)): d=smax(d,-cutr(p,r0,y0,y1,n,ph),.012)
        for y in(.62,.88,1.13): d=smax(d,-np.maximum(np.abs(p[:,1]-y)-.010,np.maximum(.36-np.abs(p[:,0]),-.40-p[:,2])),.012)
        a=np.arctan2(p[:,0],p[:,1]-1.12)
        for b in(-1.02,-.60,-.20,.20,.60,1.02): d=smax(d,-np.maximum(np.abs((a-b)*np.sqrt(p[:,0]**2+(p[:,1]-1.12)**2))-.010,np.maximum(1.13-p[:,1],np.maximum(-ogive(p,.36,1.10,.36),-.42-p[:,2]))),.012)
        return d
    ms=[stone(f,(-.95,-.08,-.98),(.95,2.08,.82),.030,2700,781,CHAPEL,rough=.012,crease=36,h=60.)]
    ms.append(lathe([(.05,.0),(.085,.03),(.05,.07),(.10,.14),(.055,.23),(.01,.28)],[0x7A4C18,0xD99A34,0xB47A2A,0xFFD070,0xFFE8A8,0xFFF6D0],10,METAL,40,(0,1.97,-.34)))
    # чаша в нише
    ms.append(lathe([(.15,.36),(.16,.40),(.06,.46),(.055,.54),(.13,.60),(.20,.68),(.215,.74),(.19,.745),(.16,.70),(.05,.66)],[0x7A4C18,0xD99A34,0xB47A2A,0xD99A34,0xE8B048,0xF6CC70,0xFFE8A8,0xD99A34,0x8A5A24,0x5A3A1A],18,METAL,40,(0,0,-.16)))
    C=[(-.60,.17,.26,.30,.075),(-.42,.17,.44,.18,.065),(-.72,.17,.04,.22,.070),(.62,.17,.22,.34,.078),(.46,.17,.42,.20,.066),(.73,.17,-.04,.16,.062),(-.36,.36,.20,.26,.062),(.38,.36,.18,.22,.060),(-.14,.17,.60,.13,.060),(.18,.17,.58,.17,.062)]
    for x,y,z,h,r in C:
        ph=rng.random()*6;L=lambda a,i,ph=ph:(.10*np.maximum(np.sin(a*3+ph),0)+.05*np.sin(a*7+ph))*(i in(1,2,3));ms.append(lathe([(r*1.35,0),(r*1.18,.03),(r,.06),(r*1.02,h-.02),(r*.92,h+.008),(r*.55,h-.012),(.01,h-.016)],[0xE6D2A6,0xF2E2BC,0xF6EACB,0xFFF3D6,0xFFFAE6,0xFFE2A0,0xFFD078],12,.0,60,(x,y,z),lump=L));ms.append(rod(RG,[V(x,y+h-.02,z),V(x+.004,y+h+.03,z)],[.007,.006],[0x2A1E18],B,5))
        t=np.linspace(0,1,7);H=rng.uniform(.15,.19);v,g_,tt=K.hose(np.c_[x+.008*np.sin(t*4+ph),y+h+.012+t*H,np.full(7,z)],.036*np.array([.45,.90,1.,.82,.56,.28,.02]),8);m=K.ramp(K.skin(v,g_,60),((0,0xFFF6C0),(.35,0xFFD24A),(.7,0xFF8A1E),(1,0xF04A12)),tt,rng,.0);m.em[:]=1;ms.append(m)
    L=[]      # плющ: по правому столбу и дуге, слева только пара плетей
    for P,n_ in(([(.62,.14,-.02),(.60,.50,-.06),(.57,.90,-.05),(.50,1.30,-.06),(.34,1.62,-.06),(.10,1.90,-.08)],26),([(-.60,.30,-.14),(-.59,.62,-.10),(-.55,.92,-.08),(-.50,1.16,-.06)],12)):
        q=np.interp(np.linspace(0,1,n_)[:,None]*np.ones(3),np.linspace(0,1,len(P)),np.arange(len(P)));PP=np.stack([np.interp(q[:,k],np.arange(len(P)),np.array(P)[:,k]) for k in range(3)],1);ms.append(path(P,[.022,.018,.012,.006],((0,0x5A4428),(1,0x6A8038)),rng,5,fine=4))
        for p in PP: d=V(rng.normal()*.6,rng.uniform(-.8,.3),rng.uniform(.1,.7));L.append((p+V(rng.normal()*.03,0,.02),d,V(np.sign(p[0])*.4,.2,1),rng.uniform(.11,.16),.052))
    ms+=foliage(L,rng,(0x4E8040,0x66A04C,0x86BE5C,0x3E6E3C));ms+=cushions(f1,((-.70,-.42,.13),(.74,-.40,.14),(.05,.72,.07)),782)
    back=lambda p:np.maximum(ogive(p,.36,1.10,.36),np.abs(p[:,2]+.42)-.065);g=threads_(back,(0,1.22,-.36),(0,0,1),SIGNS[1],1.0,.022,.014)
    q=np.linspace(0,1,15);arc=[V(-.40,.50,-.045)]+[V(-(np.cos(t)*(.40+.375)-.375),1.105+np.sin(t)*(.775),-.045) for t in np.linspace(0,1.065,9)];arc=arc+[V(-p[0],p[1],p[2]) for p in arc[::-1]];P=np.array(arc);g.append(ribbon_(P,np.tile(V(0,0,1),(len(P),1)),np.full((len(P),1),.013),0xFFFFFF,1))
    leafy=[(0,.40),(.11,.22),(.17,.02),(.13,-.17),(0,-.32),(-.13,-.17),(-.17,.02),(-.11,.22)]
    return out(5,ms,g,[facet(leafy,.085,.13,(0xE8FFF4,0x3CD89A,0xB8FFDC),.42,.58)]+[facet([(x*.52+s_*.17,y*.52-.12+abs(s_)*.0) for x,y in leafy],.045,.07,(0xE8FFF4,0x2EB884,0x9CF6CC),.40,.58) for s_ in(1,-1)])
ALL=(lake,fist,mirror,bloom,talons,lamp)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as X
    if sys.argv[1:2]==['icons']: icons(*sys.argv[2:4]);sys.exit()
    A=[int(a) for a in sys.argv[1:]] or range(6)
    with X(3) as ex:
        for r in [ex.submit(ALL[i]) for i in A]: print(r.result())
