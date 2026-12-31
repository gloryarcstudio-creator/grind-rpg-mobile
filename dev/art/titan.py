"""Мощь Титана: исполин, в которого превращается ведущий, алтарь в лесу и самоцветы.
Файлы: titan (на человеческом скелете с другими пропорциями, лепит его awake.py), env/altar (плиты и камни), env/altar_titan (статуя, ушедшая в землю),
env/altar_eyes (её глаза и трещины, загораются отдельно), env/titan_gem (самоцвет, цвет добавляет игра).
titan.py [имена] собирает только нужное."""
from monsters import *
from gear import static
from props import RG,B as RB
D1,D2,D3,D4=0x574950,0x463A42,0x6B5A5E,0x332A31;HOT,LAVA,SUN=0xFF7A22,0xFF5A14,0xFFC24A
GEMS=[0xFF3B30,0xFF8A1E,0xFFD93A,0x4FD65A,0x59D9FF,0x4A6BFF,0xB55CFF]
def flame(r,c,d,L,w,b,col=(LAVA,HOT,SUN),side=(1,0,0),bend=.25):
    """язык пламени: smithy.flame"""
    import smithy;return smithy.flame(r,c,d,L,w,b,col,side,bend)
KH=1.24   # голова крупнее человеческой: лицо должно читаться сверху
def gem():
    """огранённый самоцвет, вершиной вниз; белый, чтобы игра красила его в нужный цвет. Грани светлые и тёмные через одну: камень играет и без отражений"""
    n=8;a=np.arange(n)*2*np.pi/n;h=np.pi/n;R_=lambda r,y,t=0.:np.c_[np.cos(a+t)*r,np.full(n,y),np.sin(a+t)*r];m=loft(RG,[R_(.004,-.30),R_(.120,-.140,h),R_(.222,.028),R_(.222,.046),R_(.176,.124,h),R_(.122,.176)],0xFFFFFF,RB,crease=1)
    f=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);f/=np.linalg.norm(f,axis=1)[:,None]+1e-9;c=m.v[m.f].mean(1);rng=np.random.default_rng(3);k=V(-.42,.62,.66);k/=np.linalg.norm(k);z=V(.5,.1,.86);z/=np.linalg.norm(z)
    # низ тёмный с внутренним отблеском напротив света, корона из светлых и тёмных клиньев, площадка наверху ровная и светлая
    q=np.clip(f@k,0,1);w=np.clip(f@z,0,1)**5;j=np.arange(len(m.f))%2;low=c[:,1]<.03;t=np.where(low,.20+.32*q+.20*j+.50*w,.34+.54*q+.24*j);t=np.where(f[:,1]>.95,.92,t)+rng.uniform(-.05,.05,len(t));m.fc=np.clip(np.repeat(t[:,None],3,1)*V(.98,.98,1.04),.16,1);return m
def gloss(n):
    """прозрачность 251: глянец, на гранях загораются блики"""
    p=f'{OUT}/env/{n}.bytes';b=bytearray(open(p,'rb').read());c=int.from_bytes(b[8:12],'little');o=16+c*9;b[o+3:o+c*4:4]=bytes([251])*c;open(p,'wb').write(b)
AR=2.9
def stone_at(i):
    """место камня i относительно середины алтаря: то же, что Map.AltarStone; x здесь зеркальный, как у всех моделей"""
    if i==6: return V(0,0,3.1)
    a=np.radians(126-i*41 if i<3 else i*41-79);return V(-np.sin(a)*AR*(-1 if i<3 else 1),0,np.cos(a)*AR)
STONE,STON2,STON3,DARKS=0x7F8B95,0x6C7883,0x98A2A6,0x4C5762
def altar():
    o=[];rng=np.random.default_rng(8);rk=lambda c,h,col,sd,rot=None,**k:o.append(rock(RG,c,h,col,RB,sd,rot,**k))
    # пол: два кольца плит с щелями и круг в середине
    import floor as FL
    kw=dict(bevel=.05,mott=.05,tilt=.05,rough=.010,chip=.30,step=.5,top=.2)
    for r0,r1,n,h,cs in((.42,1.22,7,.10,(STONE,STON3)),(1.42,2.35,14,.07,(STON2,STONE,STON2)),(2.47,3.32,20,.04,(STON2,DARKS,STONE))):
        for i in range(n):
            if r0>2.4 and rng.random()<.12: continue
            t=i*2*np.pi/n;P=FL.ccw(FL.sector(r0,r1-(rng.random()*.08 if r0>1 else 0),t,t+2*np.pi/n,.022))
            for q in(FL.split(P,rng,.012) if r0>1 and rng.random()<.24 else [P]): o.append(FL.slab(q,h+rng.random()*.012,cs[i%len(cs)],rng,**kw))
    o.append(FL.slab(np.array([(np.cos(a)*.40,np.sin(a)*.40) for a in np.arange(14)*2*np.pi/14]),.15,DARKS,rng,**{**kw,'bevel':.06,'chip':0}))
    # шесть стоячих камней с гнездом для самоцвета наверху: monolith.post
    import monolith as MO
    for i in range(6):
        for m in MO.post(i): m.v=m.v+stone_at(i);o.append(m)
    return o
def statue(): import monolith as MO;return MO.idol()
def eyes(): import monolith as MO;return MO.eyes()
def one(n):
    if n=='titan': import awake;H,Sr=load();r,m,h,sp=awake.titan(H,Sr);return hsave('titan',r,m,h,.5,sp)
    if n=='titan_gem': r=static(gem(),n,.1);gloss(n);return n,r
    m=dict(altar=altar,altar_titan=statue,altar_eyes=eyes)[n]();
    return n,static(m,n,.0 if n=='altar_eyes' else .4)
if __name__=='__main__':
    L=sys.argv[1:] or ['titan','titan_gem','altar','altar_titan','altar_eyes']
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
