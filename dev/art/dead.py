"""Жители старого погоста: скелет, костяной лучник, страж склепа, костяной чародей, плакальщица, мясник, некромант Морок
и героиня Мара с косой. dead.py [имена] собирает только нужных."""
import tailor as TL,os,sys,garb,brawn,gaunt,coifs,hats,backs
import crowns,weapons,capes
import ruffians as RF,revenants as RV
from concurrent.futures import ProcessPoolExecutor
from cult import *
from fiend import *
from monsters import springs2
from dress import robe
BN=0xE9DCC0;BN2=0xC2AF8E;BN3=0x9C8A6E;PIT=0x2A2420;GL=0x7CFF8E;GL2=0x3FE07A;PALE=0xD8FFE4
RUST1=0x8A6250;RUST2=0x5E4440;OLD=0x6E6A72;OLD2=0x4A4852
def glow(m,k=1.): m.em[:]=k;return m
from ossa import skull,arm,leg,trunk,bones
from dress import tatters
def headc(r,k=1.): return r.pos[r.i('Head')]+V(0,.100*k,.006)
# ---------- рядовые ----------
def skeleton(H,Sr):
    """скелет: ржавый шлем со стрелой, щербатые меч и щит, наплечник, обрывки туники. Вещи и черепа отливает revenants.py"""
    H=jaw(H,headc(H),1.06,-.045,.012,False);o=bones(H)+[tatters(H,0x6A322E,0x43251F,0x2E1A1C,r0=.150,r1=.238,fade=0x6E4636)];RV.skeleton(H,headc(H));return H,(M.join(flatl(o)),RV.pour()),1.92,{}
def bonearcher(H,Sr):
    """костяной лучник: рваный капюшон с оленьим черепом, плащ, костяной лук"""
    H=jaw(H,headc(H),1.02,-.045,.012,False);cl=0x92303E;cl2=0x5C1E30;o=bones(H)+[tatters(H,cl,cl2,0x241018,r0=.150,r1=.238,seed=34,fade=0x74333A),RF.cord(H,'.L')];RV.bonearcher(H,headc(H));return H,(M.join(flatl(o)),RV.pour()),1.92,springs(True)
def bonemage(H,Sr):
    """костяной чародей: длинная ряса, венец и ворот из рёбер, посох с черепом в зелёном огне"""
    H=jaw(H,headc(H),1.06,-.045,.012,False);cl=0x1F6A58;cl2=0x133F3A;tr=0xD2AE5A;o=trunk(H)
    for sd,s in SDS: o+=arm(H,sd,s)
    o+=[robe(H,cl,tr,(tr,0x8FE0B0),top=1.14,bot=.08,r0=.138,r1=.305,seed=35,dz=.86,inner=0x0E2422,front=.05,k=8,teeth=20),tatters(H,cl2,tr,0x0E2422,top=1.07,bot=.60,r0=.164,r1=.270,seed=36,jag=.16,dz=.86,edge=.016,fade=0x1E5A4E)]
    RV.bonemage(H,headc(H));return H,(M.join(flatl(o)),RV.pour()),1.98,springs(True)
def graveguard(H,Sr):
    """страж склепа: рослый костяк в позеленевших латах, глухой шлем с гребнем, щит-надгробие, булава"""
    r=hum(H,1.12,1.,1.02,1.02,1.14,1.08,1,.02);p=lambda n:r.pos[r.i(n)];TR=0xE2B65C;o=trunk(r,1.14)
    for sd,s in SDS: o+=arm(r,sd,s,1.12)+leg(r,sd,s,1.14)
    h=headc(r,1.12);r=jaw(r,h,1.14,-.045,.012,False);o+=fit(H,r,[tatters(H,0x3E2A48,TR,0x1A141E,top=1.03,bot=.55,r0=.166,r1=.266,seed=38,jag=.12,edge=.018,fade=0x54385A)])
    g=p('Wrist.R')+(hand('.R')[0]-H.pos[H.i('Wrist.R')])*1.12;_,z,x,bn=hand('.R');RV.graveguard(r,h,g,z,x,bn);return r,(M.join(flatl(o)),RV.pour()),2.2,{}
def ghost(H,Sr):
    """плакальщица: светлый силуэт в рваном саване, печальное лицо со слезами, длинные волосы текут, как в воде, венок из терний"""
    b=gaunt.ghost(H);import outlaws;hd=outlaws.head(H,'widow');RV.ghost(H,headc(H));m=M.join(flatl([b,hd]))
    for q in(m,*(cast:=RV.pour())): q.em=np.maximum(q.em,.24);t=V(.66,.80,.86);w=np.where(q.em>.6,0,1.) if q.em.ndim==1 else np.where(q.em.max(1)>.6,0,1.);q.fc=q.fc*(1+(t-1)*w[:,None]);q.cc=None if q.cc is None else q.cc*(1+(t-1)*w[:,None,None])          # темнее белого: на светящемся иначе не видно ни складок, ни прядей
    return H,(m,cast),1.95,springs(True,True,.17)
def butcher(H,Sr):
    """мясник: необъятный мертвец в сшитой свиной маске, тесак, крюк на цепи, колода за спиной (вещи в ashlings.py)"""
    import ashlings as AL
    r=hum(H,1.30,.80,1.06,1.10,1.50,1.42,1,.10);p=lambda n:r.pos[r.i(n)];sk=0x9FB08A;sk3=0xB9C6A2;b=brawn.grow(H,r,brawn.butcher(H),1.64,1.42,1.46);h=p('Head')+V(0,.095,.060)
    nk=sculpt(r,[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.150,.130,sk,'Neck',k=.05),ell(h+V(0,-.095,.020),(.120,.062,.100),sk3,'Head',k=.05)],.025,500,noise=.003,nf=13,crease=38);r=jaw(r,h,1.,-.045,.010)
    G=[]
    for sd in('.R','.L'): g,z,x,bn=hand(sd);G.append((p('Wrist'+sd)+(g-H.pos[H.i('Wrist'+sd)])*1.38,z,x,bn))
    x,u,z,o0=backs.frame([b],r,0,.06);e=AL.butcher(r,h,G[0],G[1],p,(x,u,z,o0+z*.075));return r,(M.join(flatl([b,nk,e])),AL.pour()),2.45,{}
def aged(m,y0,y1,dark,k=.62):
    """кость темнеет к низу и в пятнах, как в старом склепе"""
    q=m.v[m.f];t=np.clip((q[...,1]-y0)/(y1-y0),0,1);n=.5+.5*np.sin(q@V(61.,37.,23.)+2.2*np.sin(q@V(-29.,43.,17.)));w=np.clip((1-t)*k+.22*n*(1-t*.5),0,1)[...,None];m.cc=np.clip(m.fc[:,None,:]*((1-w)+w*hexc(dark)),0,1);m.fc=m.cc.mean(1);return m
def wither(m,y0,y1):
    """подол истлевает: выше y0 ткань как была, к y1 она уходит в зелёный огонь"""
    q=m.v[m.f][...,1];t=np.clip((y0-q)/(y0-y1),0,1);t=t*t*(3-2*t);C=m.own('cc').copy();C=np.where(np.isnan(C),m.fc[:,None,:],C);a=hexc(0x155A4A);b=hexc(0x6CFF9C);g=np.clip(t*1.7,0,1)[...,None];h=np.clip(t*2.2-1.2,0,1)[...,None]
    m.cc=np.clip((C*(1-g)+a*g)*(1-h)+b*h,0,1);m.fc=m.cc.mean(1);e=np.clip((t if m.em.ndim==2 else t.mean(1))*1.5-.45,0,.85);m.em=np.where(e>.04,e,m.em) if m.em.ndim==2 else np.maximum(m.em,e)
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
    """Морок: высокий некромант. Бараний череп с рогами вместо лица, наплечники-черепа, голая грудная клетка с пойманной душой, подол тает в холодном огне. Литые части в gravelord.py"""
    r=hum(H,1.42,1.02,1.04,1.06,1.30,1.12,1,.05);p=lambda n:r.pos[r.i(n)];Q=0x5C2A86;Q2=0x2C1648;TR=0xE0B24E;IN=0x120C1C;h=headc(r,1.40)+V(0,.02,.03);e=lambda x,y,z:h+V(0,.0,.035)+V(x,y,z)*1.18
    import rogues,gravelord,capes;o=[reshape(H,r,rogues.morok(H))];r=hinge(r,Maw=('Head',e(0,-.055,.075)))
    # мантия: подол истлел и тает в холодном огне, спереди полотнище со знаком; плащ сшит как у героев
    sk=[robe(H,Q,TR,(TR,0xB57CFF),top=1.06,bot=-.20,r0=.170,r1=.400,seed=45,dz=.88,inner=IN,front=.08,k=9,teeth=24),tatters(H,Q2,TR,IN,top=1.07,bot=.40,r0=.186,r1=.345,seed=46,jag=.20,edge=.018,dz=.88)]
    fl=lambda x,l,w,b:[(x+b*.10*np.sin(t*3.4),-.75+l*t) for t in np.linspace(0,1,7)]
    from giants import tabard
    tb=tabard(H,sk[0],1.05,.06,.088,.150,0x22123A,TR,GL,lift=.050,marks=[(fl(0,2.0,0,1.2),[.013,.026,.030,.026,.018,.010,.002]),(fl(-.34,1.25,0,-1.2),[.010,.018,.020,.017,.012,.007,.002]),(fl(.34,1.35,0,1.2),[.010,.018,.020,.017,.012,.007,.002]),([(-.80,.35),(-.86,-.25),(-.62,-.85),(-.20,-1.15),(0,-1.2),(.20,-1.15),(.62,-.85),(.86,-.25),(.80,.35)],[.002,.008,.012,.014,.015,.014,.012,.008,.002]),([(0,-1.35),(0,-1.95)],[.011,.002])])
    cp=[capes.mantle(H,Q2,TR,0x1E4A3A,top=1.485,bot=-.24,w0=.22,w1=.56,jag=.26,seed=47,z1=-.42,at=.86,R=.24,cord=0xF0C25A,hem=False,tris=3600,rows=28,cols=14),capes.crest(H,'morok',1.5)]
    for m_,y0,y1 in((sk[0],.16,-.20),(sk[1],.62,.40),(cp[0],.30,-.24),(tb[0],.24,.02)): wither(m_,y0,y1)
    o+=[reshape(H,r,m) for m in sk+tb]
    for sd,s in SDS: e_=p('LowerArm'+sd);w_=p('Wrist'+sd);o.append(rod(r,[e_+(w_-e_)*.72,e_+(w_-e_)*.95,w_+(w_-e_)*.10],[.056,.044,.035],[0x7C8E76,0x8FA088],'LowerArm'+sd,8))        # длинное иссохшее запястье
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.42
    return r,(M.join(flatl(o)),[reshape(H,r,m) for m in cp]+gravelord.necro(r,p,h,(g,z,x,bn))),3.0,springs2()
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
    cr=[crowns.make(H,'circlet')]
    hood=[sculpt(H,[ell((.135*np.cos(t),1.500+.020*np.cos(t*2),-.030+.110*np.sin(t)),(.050,.040,.046),dk,'Chest',k=.03) for i,t in enumerate(np.linspace(np.pi*.95,np.pi*2.05,9))]+[ell((0,1.47,-.165),(.110,.085,.062),dk,'Chest',k=.04)]+[cone((s*.125,1.515-.030*i,-.060-.030*i),(0,1.500-.052*i,-.222+.004*i),.012,.016,dk,'Chest',k=.012) for s in(-1,1) for i in range(3)],.014,620,crease=80,smooth=.006,jit=0.)]
    # как на портрете: стоячий бархатный ворот до подбородка и складки плаща вокруг него
    import muffler;neck_=[garb.collar(H,1.450,1.578,.092,.064,0x2C2044,0x4A3670,-1.6,-1.6,flare=.005)]+list(muffler.scarf(H,(0,1.492,-.022),(.094,.086),(0x38245A,0x181028),seed=23,out=.034,high=.030,low=.016,sag=(.004,.014),side=-1))
    sk1=robe(H,dr,sv,(0xD8D4EA,0x9A86DC),top=1.04,bot=.30,r0=.150,r1=.285,seed=51,inner=0x1E1630,dz=.86,front=.24);sk2=tatters(H,dk,li,0x1E1630,top=1.05,bot=.58,r0=.160,r1=.268,seed=52,jag=.16,edge=.016,dz=.86,fade=0x43346A);cp=capes.wear(H,'mara',dk,sv,0x3A6A7A,bot=.34,w0=.16,w1=.33,jag=.20,z1=-.35,seed=53,at=.86,R=.20,cord=0xC8C4DC,dots=0x6A4AC0);
    o=[]
    for sd,s in SDS:
        o+=TL.pauldron(H,s,sd,(.203,1.482,.004),(.098,.060,.102),0xA69CBE,0x776C92,tilt=20,low=[0x988EB0,0x80769A],ridge=.22,rivets=0,fem=True,u=(.165,.246),off=.012);o+=[TL.thorn(H,V(s*x,y,z),V(s*q,1,-.30),L,r_,[0x1E8C80,0x34C8B0,0x5CF0D2,0xC4FFF0],'Shoulder'+sd,(s*.04,0,-.08)) for x,y,z,q,L,r_ in((.190,1.524,-.006,.42,.175,.0260),(.232,1.508,-.012,.80,.110,.0210),(.158,1.520,-.030,.05,.095,.0190))]
    return M.join(flatl([b,hd,hat(cr),hood,neck_,sk1,sk2,cp,o,onhead(weapons.make(H,'reaper'))])),springs(True,True,.15)
def one(n):
    H,Sr=load('.L' if n=='bonearcher' else None)
    if n=='mara': m,s=mara(H,Sr);return n,save_hero(n,H,m,2.0,s)
    r,m,h,sp=globals()[n](H,Sr)
    if r is H or getattr(r,'base',None) is H:
        q=m if isinstance(m,tuple) else (m,[]);a=headscale(r,q[0],1.10);P=r.pos.copy()
        for x in q[1]: headscale(r,x,1.10);r.pos[:]=P                # кости головы растут один раз
        m=(a,q[1]) if q[1] else a;r.rs=1.
    return hsave(n,r,m,h,.6,sp)
MEN=('skeleton','bonearcher','bonemage','graveguard','butcher','necro','mara')
if __name__=='__main__':
    L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(one,n)) for n in MEN if not L or n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-1300:])
