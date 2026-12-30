"""Жители посёлков: дровосек, хозяйка и ребёнок. Тела общие на все земли: ткань помечена двумя ключами, цвет ей даёт игра (Look.Dyes).
Шапки мастеров (env/wear_cap0..5), уборы хозяек (wear_veil0..5), детские шапки (wear_lid0..5), поклажа (wear_pack0..5) и инструмент
(wear_axe, wear_hammer, wear_broom, wear_sword) надеваются как вещи и у каждой земли свои. Чертежи лежат в homely.py.
Здесь же колода для дров, плита для камня и куры. dwellers.py [имена] собирает только нужное."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from folk import *
from village import S as Still,RG,B,rock,slat,turn,box as plank,rod as _r
import rogues as G
import settlers as ST,homely as HM
KA=0xDC00DC;KB=0x00DCDC      # ключи ткани: главный цвет и отделка
def keyed(m):
    """переводит ключи в серый тон с меткой: 254 в четвёртом канале цвета — главный цвет, 253 — отделка"""
    c=m.fc;top=c.max(1)+1e-9;a=(c[:,1]<.2*top)&(abs(c[:,0]-c[:,2])<.12*top)&(top>.12);b=(c[:,0]<.2*top)&(abs(c[:,1]-c[:,2])<.12*top)&(top>.12)
    for k,e in((a,1.2),(b,2.2)):
        m.fc[k]=c[k].max(1)[:,None];m.em[k]=e/255
        if m.cc is not None: m.cc[k]=m.cc[k].max(2)[:,:,None]
    return m
def hewer_body(H,sk):
    """рубаха с закатанными рукавами, передник на лямках, штаны с заплатой, сапоги"""
    ap=0x7A5234;a2=0x54381F;br=0xC9973A;pa=0x5A4634
    f=G.Lean(H,False,1.06,1.09,belly=.014,ak=1.16,lk=1.05,baggy=.026,tuck=.42);T=f.T;f.trunk(lambda u,t:KA if u>.96 else pa,fold=G.both(G.creases(.004,1.4,.4,1.12,.08,1.),G.creases(.0035,1.2,2.,1.40,.05,1.)))
    f.add(G.hem(T,.74,1.03,16,KA,KB,20,340,.012,.070,8,.3,.008,4,lambda t:.02*np.cos(np.deg2rad(t)*2),legs=f.L));G.bib(f,[(1.02,56),(1.12,48),(1.22,41),(1.31,35),(1.345,33)],ap,rgb_(ap,1.35),.024,n=6);G.braces(f,29,1.335,.026,a2,.030,rgb_(a2,1.4))
    f.add(G.hem(T,.62,1.03,10,ap,rgb_(ap,1.35),-56,56,.030,.075,5,0,.007,3,lambda t:.04*(np.abs(t)/56)**3,legs=f.L),*[T.stud(1.325,s_*28,.015,.014,br,7,.034) for s_ in(-1,1)]);f.belt(1.025,.046,0x4A2F1E,br,off=.036,buckle=(.030,.025))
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
    ST.put(ST.lay,H,'Chest','neckcloth',(0,1.478,-.004),1.);ST.put(ST.lay,H,'Chest','toolpocket',(.012,1.165,ST.front(b,1.165)+.004),1.12);ST.girt(H,b,1.022);ST.put(ST.lay,H,'Hips','satchel',(-.190,.945,.040),1.05,ST.yaw(-80))
    return M.join([b,hd])
def wife(H,S):
    """хозяйка: длинная юбка, передник, платок на голове и шаль"""
    sk=0xEDBE98
    b=wife_body(H,sk)
    hd=kin.head(H,'wife')
    sk_=robe(H,KA,KB,(KB,KB),top=1.05,bot=.13,r0=.150,r1=.335,seed=6,dz=.90,inner=0x4A3A34,k=8,teeth=20)
    # передник: своё полотнище поверх юбки в тех же складках, понизу вышивка и кайма
    ap=robe(H,0xF8EEDC,KA,(KB,KA),top=1.06,bot=.40,r0=.160,r1=.308,seed=6,dz=.90,inner=0xF8EEDC,k=8,teeth=20,wave=.72);k=np.abs(np.arctan2(ap.v[:,0],ap.v[:,2]))[ap.f].max(1)<.96;k[len(k)//2:]=False      # изнанки нет: сзади полотнище не видно
    ap.f,ap.fc,ap.cc,ap.em=ap.f[k],ap.fc[k],ap.cc[k],ap.em[k]
    bow=sculpt(H,[ell((s*.052,1.03,-.150),(.050,.034,.018),0xF2E4C4,'Hips',EU(0,0,s*18),k=.01) for s in(-1,1)]+[cone((s*.012,1.02,-.150),(s*.045,.86,-.175),.016,.010,0xE4D2AA,'Hips',k=.008) for s in(-1,1)],.012,160)
    ST.put(ST.lay,H,'Chest','shawl',(0,1.470,-.004),1.);ST.put(ST.lay,H,'Hips','keys',(.150,.975,.128),1.25,ST.yaw(44));ST.put(ST.lay,H,'Hips','satchel',(-.186,.940,.050),1.05,ST.yaw(-74));ST.girt(H,b,1.035)
    return M.join([b,hd,sk_,ap,bow])
def kid(H,S):
    """ребёнок с деревянным мечом: растрёпанные волосы, рубаха до колен и шарф"""
    sk=0xF0C09C
    b=kid_body(H,sk)
    hd=kin.head(H,'kid')
    ST.put(ST.lay,H,'Chest','kidscarf',(0,1.482,-.002),1.);ST.put(ST.lay,H,'Hips','satchel',(.176,.945,.050),1.12,ST.yaw(74));ST.put(ST.lay,H,'Hips','slingshot',(-.085,1.060,-.150),1.15,ST.yaw(196)@HM.rz(16));ST.girt(H,b,1.022)
    return M.join([b,hd])
# ---------- Шапки, поклажа и инструменты ----------
WEAR=[f'{k}{i}' for k in('cap','veil','lid','pack') for i in range(6)]+['axe','hammer','broom','sword']
def piece(H,n):
    """вещь в осях человека; голова у жителей крупнее, шапка растёт вместе с ней"""
    q,k=HM.fixed(H,n)
    if k=='pack': return ST.lay(H,'Chest',q,(0,1.215,-.150),1.)
    if k=='tool': return ST.hold(H,q)
    m=ST.wear(H,q);c=np.array((0,1.55,.01));m.v=c+(m.v-c)*(BODY['kid'][1] if n[:3]=='lid' else BODY['wife'][1]);return m
def wear(n): H,_=load();s=Still();s.mesh(piece(H,n),.35);return s.save('wear_'+n)
def outfit(n,land): return dict(hewer=(f'cap{land}',f'pack{land}','hammer' if land in(1,4) else 'axe'),wife=(f'veil{land}','broom'),kid=(f'lid{land}','sword'))[n]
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
def whole(H,S,n,rel=True):
    """тело и одежда с рельефом, отлитые вещи со своим светом"""
    f,k=BODY[n];m=headscale(H,keyed(f(H,S)),k);L=[relief(m) if rel else m];L[0].calm=1.
    for x in ST.pour(): L.append(headscale(H,keyed(x),k))
    cv=np.concatenate([np.full(len(x.v),x.calm) for x in L]);q=M.join(L);q.cv=cv;return q
def body(n): H,S=load();return n,write_model(f'{OUT}/dw_{n}.bytes',H,whole(H,S,n),'human',2.0 if n!='kid' else 2.08,{})
def make(n): return body(n) if n in BODY else wear(n) if n in WEAR else STONES[n]()
# Для просмотра: те же пары цветов, что Models.Dweller даёт в игре
DYES=dict(hewer=((0x4E8C6A,0xE2B04A),(0x5A7A9C,0xE8DCC0),(0x8E3E38,0xF0EDE6),(0x2E9C94,0xE4582A),(0x6E5C74,0xE87A2E),(0x5A6E64,0xB8A4D8)),wife=((0xC8553A,0xF2C23A),(0x7C5AA4,0xE8C25A),(0x3E6EA8,0xF4F0E8),(0xD8466E,0xF2C65A),(0xA83A32,0xE8A83C),(0x5E4A86,0x9CD8C0)),kid=((0x3E86B8,0xE4582A),(0xB8683E,0x5AB0C8),(0xC23B2E,0xF0EDE6),(0xE8A23A,0x2E8A8C),(0x5A6E8A,0xE87A2E),(0x4A7A8A,0xC8B04A)))
def dyed(m,c):
    """те же краски, что даст игра, прямо в цвет граней"""
    m.cc=m.own('cc')
    for e,col in zip((1.2,2.2),c):
        i=abs(m.em-e/255)<1e-4;i=i.any(1) if i.ndim>1 else i;m.fc[i]=hexc(col)*m.fc[i]/.863;m.cc[i]=hexc(col)*m.cc[i]/.863;m.em[i]=0
    return m
def look(a):
    """человек целиком, в цветах земли, с шапкой и инструментом: look ПАПКА"""
    T,n,land=a;H,S=load();m=whole(H,S,n);parts=[m]
    parts+=[piece(H,w) for w in outfit(n,land)]
    m=M.join(parts)
    dyed(m,DYES[n][land])
    return write_model(f'{T}/{n}{land}.bytes',H,m,'human',2.0,{})
if __name__=='__main__':
    if sys.argv[1:2]==['look']:
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(look,[(sys.argv[2],n,k) for n in BODY for k in range(6)])))
        sys.exit()
    os.makedirs(f'{OUT}/env',exist_ok=True);L=sys.argv[1:] or [*BODY,*WEAR,*STONES]
    with ProcessPoolExecutor(2 if set(L)&{*BODY} else 4) as ex:
        for n,q in [(n,ex.submit(make,n)) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-900:])
