"""Люди Огненной горы: огнепоклонник, метатель огня, кузнец пекла, их горшок с огнём
и постройки их лагерей: решётка из чёрного железа, плавильня, чаша с углями, чёрное знамя. cult.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from bandits import *
from dress import robe
import brawn,hats,backs,smithy as FG,cultists as CT
from fire import EU,SDS,COAL,SOOT,ASH,LAVA,HOT,SUN
from titan import flame
from folk import apron
from hero_defs import held
from facets import chip,ember
from fiend import eyes_at,jaw
BLK=0x2C2831;BLK2=0x3C3642;RUST=0x6A3A2A;BRONZE=0xC98A32;IR=0x3E3A46;IR2=0x5C5868;CR=0xB83420;CR2=0x7A1E18
def lit(m,k=1): m.em[:]=k;return m
def zealot(H,Sr):
    """огнепоклонник: чёрная ряса, горящая изнутри личина, капюшон, венец из свечей, два раскалённых серпа (вещи в cultists.py)"""
    b=rogues.zealot(H);rb=robe(H,0xDCCAA2,CR,(BRONZE,0xE86A2A),top=1.03,bot=.34,r0=.160,r1=.285,seed=21,dz=.86,inner=0x1E1618,front=.06,k=9,teeth=20)
    CT.zealot(H,H.pos[H.i('Head')]+V(0,.100,.004));return H,(M.join(flatl([b,rb])),CT.pour()),1.98,springs(True)
def pyro(H,Sr):
    """поджигатель: шлем-бомба с фитилём, горящие очки, оскал на платке, короб горшков за спиной, один в руке (вещи в cultists.py)"""
    a=Sr['a'];sk=0xC58A62;b=rogues.pyro(H);hd=a.get({'Head'},{SK:sk,'Eyebrows':0x1E1614,'Hair':0x1E1614},LD);CT.pyro(H,H.pos[H.i('Head')]+V(0,.100,.004))
    ex=[flame(H,(.172,.855,.090),(0,1,.3),.07,.014,'Hips',(LAVA,HOT,SUN),(1,0,0),.1),rod(H,[V(.158,1.0,.075),V(.170,.93,.085),V(.172,.86,.090)],[.010,.010,.008],0xC9B48A,'Hips',4)]
    return H,(M.join(flatl([b,hd,ex])),CT.pour()),1.95,{}
def smith(H,Sr):
    """кузнец пекла: гора мышц, борода в косах с кольцами, железная рука, мехи за спиной, раскалённый молот (вещи в cultists.py)"""
    r=hum(H,1.27,.84,1.05,1.16,1.46,1.28,1,.08);p=lambda n:r.pos[r.i(n)];sk=0xCE8A64;o=[brawn.grow(H,r,brawn.smith(H),1.50,1.38,1.42)];c=p('Chest');h=p('Head')+V(0,.10,.055);r=jaw(r,h,1.25,-.050,.030)
    o.append(sculpt(r,[cone(p('Neck')+V(0,-.05,0),p('Head')+V(0,.02,.03),.130,.115,sk,'Neck',k=.045)],.024,160,crease=36));o+=eyes_at(r,h+V(.0520,.0125,.1190),.0290,0xFFB02A,out=12,up=2,glow=.55,lid=0xA0603E,frown=18,open_=21,pupil=(11,20),white=0xF0E0C4)
    # бронзовый знак с огнём
    o.append(rod(r,[c+V(0,-.07,.262),c+V(0,-.07,.284)],[.075,.066],BRONZE,'Chest',9,crease=24));o.append(flame(r,c+V(0,-.112,.290),(0,1,-.05),.105,.026,'Chest',(LAVA,HOT,SUN),(1,0,0),.14))
    g,z,x,bn=hand('.R');g=p('Wrist.R')+(g-H.pos[H.i('Wrist.R')])*1.36;CT.smith(r,h,g,z,x,bn,p);import outlaws;o+=outlaws.anvilbeard(r,h)
    return r,(M.join(flatl(o)),CT.pour()),2.42,{}
# ---------- снаряд и постройки ----------
def shot():
    """летящий горшок: тот же, что у поджигателя в руке"""
    import homestead;m=CT.lay(RG,B,'firepot',(0,0,0),1.5);m.cast=True;m.calm=.2;return homestead.put('shot_pyro',[m])
def grate(i):
    """звено ограды длиной 1.3 м: пики чёрного железа на базальтовой кладке. 1 — щит с пламенем, 2 — череп на пике"""
    s=St();rng=np.random.default_rng(1700+i);ms=[]
    for k in range(4): ms.append(PR.boulder((-.50+.33*k,.13+rng.uniform(-.02,.03),rng.uniform(-.03,.03)),(.190,.17+rng.uniform(0,.05),.20),(0x4E464E,0x3E373E,0x5A505A,0x463E46)[(k+i)%4],1700+10*i+k,EU(0,rng.uniform(-20,20),0),13,1.12)[0])
    for k in range(5):
        x=-.52+.26*k;H0=1.52+rng.uniform(-.06,.10)+(.16 if k==2 else 0);ln=rng.uniform(-.02,.02);ms.append(rod(RG,[V(x,.12,0),V(x+ln,H0-.22,0)],[.034,.030],IR,B,5,crease=20));e=V(x+ln,H0-.22,0)
        ms.append(rod(RG,[e,e+V(0,.05,0),e+V(0,.12,0),e+V(0,.30,0)],[.030,.060,.054,.001],[BRONZE,IR2,IR2],B,4,crease=14));ms+=[rod(RG,[e+V(0,.03,0),e+V(q*.065,.045,0),e+V(q*.085,.115,0)],[.018,.015,.002],IR,B,4,crease=14) for q in(-1,1)] if k%2==0 else []
    for y in(.50,1.12): ms.append(rod(RG,[V(-.70,y,-.035),V(.70,y,-.035)],[.030,.030],IR2,B,4,crease=14))
    if i!=1: ms+=[rod(RG,[V(-.26*q-.26,.53,-.03),V(-.26*q+.26,1.09,-.03)],[.014,.014],IR,B,4,crease=14) for q in(-1,1)]+[rod(RG,[V(-.26*q+.26,.53,-.045),V(-.26*q-.26,1.09,-.045)],[.014,.014],IR,B,4,crease=14) for q in(-1,1)]
    if i==1:
        an=np.linspace(0,2*np.pi,11)[:-1];ms.append(loft(RG,[np.array([V(np.cos(q)*r_,.86+np.sin(q)*r_,z_) for q in an]) for r_,z_ in((.30,.05),(.32,.10),(.27,.14),(.01,.175))],[IR,BRONZE,CR2],B,cap=False,crease=16))
        for x,l,q in((0,.34,0),(-.085,.23,-.35),(.085,.23,.35)): ms.append(lit(rod(RG,[V(x,.70,.165),V(x+q*.05,.70+l*.35,.185),V(x+q*.12,.70+l*.7,.180),V(x+q*.10,.70+l,.165)],[.045,.052,.030,.002],[LAVA,HOT,SUN],B,4,crease=12)))
    if i==2:
        from relics import skull0;ms+=flatl([skull0((0,1.72,0),1.02,180,True,170,HOT,-8)])
    s.mesh(ms,.6,moss=(0x8A7C80,.80,1.6),dist=.6);return s.save(f'grate{i}')
def bowl():
    """чаша с углями на трёх железных лапах"""
    s=St();n=12;q=np.arange(n)*2*np.pi/n;rg=lambda y,r_:np.c_[np.cos(q)*r_,np.full(n,y),np.sin(q)*r_]
    ms=[loft(RG,[rg(.34,.10),rg(.38,.28),rg(.56,.50),rg(.70,.56),rg(.74,.60),rg(.80,.58),rg(.72,.50)],[SOOT,IR,IR,IR2,BRONZE,IR],B,cap=False,crease=22),lit(sculpt(RG,[ell((0,.66,0),(.49,.12,.49),LAVA,B,k=.02)],.07,110))]
    rng=np.random.default_rng(1900)
    for k in range(11): a_=k*2.4;r_=.40*np.sqrt((k+.5)/11);ms.append((chip if k%3 else ember)(rng,np.cos(a_)*r_,np.sin(a_)*r_,.098,y=.755+.05*(1-r_/.4)))
    for a_ in(.5,2.6,4.7):
        d=V(np.cos(a_),0,np.sin(a_));ms+=[rod(RG,[d*.58+V(0,.80,0),d*.66+V(0,.55,0),d*.44+V(0,.25,0),d*.62+V(0,.02,0),d*.74+V(0,.03,0)],[.018,.040,.034,.040,.012],[BRONZE,IR,IR,IR2],B,5,crease=20)]
        for g_ in(.35,.55,.75): ms.append(rod(RG,[d*(.60+.02)+V(0,g_+.02,0)+V(-d[2],0,d[0])*.0,d*.70+V(0,g_+.05,0)],[.022,.002],IR2,B,4,crease=14))
    s.mesh(ms,.6,dist=.6);return s.save('brazier1')
BUILD=[(shot,()),(grate,(0,)),(grate,(1,)),(grate,(2,)),(bowl,()),(tower,(True,)),(standard,(0,True)),(standard,(1,True))]
def one(n):
    H,Sr=load();H=held(H,('.R',)) if n=='pyro' else H;r,m,h,sp=globals()[n](H,Sr)
    if r is H:
        q=m if isinstance(m,tuple) else (m,[]);a=headscale(r,q[0],1.08);P=r.pos.copy()
        for x in q[1]: headscale(r,x,1.08);r.pos[:]=P                # кости головы растут один раз
        m=(a,q[1]) if q[1] else a;r.rs=1.
    return hsave(n,r,m,h,.6,sp)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in('zealot','pyro','smith') if not L or n in L]+[ex.submit(f,*a) for f,a in BUILD if not L or f.__name__ in L or 'env' in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1300:])
