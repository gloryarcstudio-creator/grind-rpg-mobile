"""Из чего сделаны предметы и постройки: python matter.py [ИМЯ…] пишет models/skin/ИМЯ.mat, потом press.py env/ИМЯ. python matter.py sheet рисует общий лист matter.png.
Модель разбирается на цельные куски. Кусок по цвету и форме получает породу: 1 камень, 2 дерево, 3 ткань, 4 кость, 5 обожжённая глина и железо, 6 солома, 7 снег,
и направление волокон. Рисунок накладывает EmberLit.shader по месту в мире, поэтому развёртка не нужна, а запись почти ничего не весит.
Число: порода + 1 + поворот волокон вокруг вертикали (доля полуоборота), второе — наклон вверх. Проверить глазами: VIEW=папка кладёт туда копии, где цвет значит породу."""
import sys,os,re,glob,numpy as np
import lean
from skins import weld,comps
HERE=os.path.dirname(os.path.abspath(__file__));RAW=os.environ.get('OUT') or HERE+'/models';FINE=8191
SKIP=re.compile(r'^(shrineglow|shrineheart|gear_|hat_|star_|wear_|hen\d|hit_|big_|left_|loot_|gain_|shot_|sign_[atgm]|soul|aur_|crim_|gold_|moon_|grass|flowers|leaf|lily|fern|reeds|lava|rose|dry|dead?leaves|leaves|bush|burntbush|glowshroom|mushrooms|fire|crystal|icecrystal|under_|portal|particles|detail|soil|candles|embers|cinders|titan_gem|altar_eyes|cactus|hexskull|hornskull|seal|spire$|frozen|icefan|elite|hoard|gem|glade|trove|riches|booty|mound0|thorn)|_s$|_g$|_l$')
FEW=re.compile(r'^(drift|snowrock|tussock|berries|pebbles2)')                 # здесь рисунок только у снега и камня
CLOTH=re.compile(r'^(tent[012]|yurt|awning|standard|ragwall|carpet|hearse|stand)')
STRAW=re.compile(r'^(hay|yurt|house|shed|wagon|well|den|nest)')
PRECIOUS=('gate5','leaf5','seal5_l','seal5_r','giltpost0','riches0','riches1')
CLAY=re.compile(r'^(jars|pots)')
STONY=re.compile(r'^(shrine|rock|wall|sandrock|sandwall|basalt|menhir|dolmen|stela|column|pillar|obelisk|ruin|grave|statue|crypt|altar|cairn|obsidian|lavarock|pebbles|summit|plaza|arch|chapel|colossus|block|kiln|anvil|gravewall|vaultfloor|vent|colossus|bridge|hearth|tower|gate\d|grey|ice\d)')
STRATA=re.compile(r'^(sandrock\d|pillar0|root0|root2|lavarock\d|slag\d|wall\d)$')
BONY=re.compile(r'^(bones|skulls|dskull|mammoth|ribs|bonefence|bonethrone|claw|tongue|wyrm)')
def hsv(c):
    m=c.max(-1);d=m-c.min(-1);r,g,b=c.T;q=np.where(d<1e-6,1,d);h=np.where(m==r,((g-b)/q)%6,np.where(m==g,(b-r)/q+2,(r-g)/q+4))*60;return np.where(d<1e-6,0,h),d/np.maximum(m,1e-6),m
DARK=re.compile(r'^(nest|tower|tent3|hearse|gate\d|gat|tent|ragwall|crane|cart|wagon|minecart|post|palisade|board|scrapwall|coffins|bonefence|standard|pike|waypole|signpost|charred|deadtree|yurt|shed|house|pyre)')
def kind(n,h,s,v,L,al,sway,lone,iso,tr,low,area):
    """порода куска. L — его размеры от большего к меньшему, iso — насколько поровну он смотрит во все стороны, al — средняя прозрачность вершин, low — низ куска"""
    if STRATA.match(n): return 1 if L[0]>.30 and(not(58<h<172 and s>.25) or n.startswith('wall') and L[2]>.05) and L[1]>.12 else 0      # слоистые скалы: рисунок камня на всём, кроме растений
    if n in('colossus0','clutch0'): return 0                     # лицо царя и яйца гладкие, трещины на них только мешают
    if re.match(r'^(icethrone|frozen)\d$',n): return 7 if v>.80 and s<.24 and al>251 else 0      # лёд чистый, рисунок только у снега
    if n.startswith('left_cage') and L[0]<1.6 and L[2]<.10 and L[1]>.30 and(n[-1]=='4' and 30<h<50 and s>.30 and v>.6 or n[-1]=='5' and 250<h<300 and s>.35 or n[-1]=='1' and v>.45 and 15<h<50): return 3      # нашитое пламя, покрывало и рогожа в клетках
    if n=='left_cage5' and 20<h<62 and s<.40 and v>.5: return 4
    if re.match(r'^(brazier\d|kiln0)$',n) and 26<h<52 and s>.40 and L[0]>.5 and v>.5: return 0                         # золотые и бронзовые обода без каменных трещин
    if n.startswith('post'): return 2 if 8<h<46 and L[0]>.25 and s<.62 else 0                       # колья: затёс тоже дерево, не ткань
    if re.match(r'^(ice|snowrock)\d$',n) and al>=246 and L[0]>.35: return 7 if v>.80 and s<.30 else 1           # снег на льду и камне без трещин
    if n.startswith('statue') and 251.5<al<252.5: return 0      # тело статуи гладкое: трещины на лице и складках только мешают, они остаются на постаменте
    if n.startswith('shrine'): return 0 if al<252.5 or L[0]<.30 or 58<h<172 and s>.25 else 5 if n=='shrine3' and s>.62 else 1      # святыни: рисунок только у камня и глины, раковина, рога и бронза гладкие
    if L[0]<.10 or al<246 and not sway and not n.startswith(('standard','ragwall')): return 0
    if n in PRECIOUS and 248.5<al<251.5: return 0                       # золото и жемчуг VIP-зон блестят сами
    if n.startswith('deadtree'): return 2 if s<.5 and area>.02 else 0
    if sway and n.startswith('snowpine') and s<.24 and v>.78 and 180<h<240: return 7   # снег на лапах
    if sway: return 2 if low<.7 and s>.2 and 8<h<46 and v>.16 and area>.12 and not(h>28 and s>.6) else 0      # у деревьев рисунок только на стволе
    if s<.24 and v>.80 and 185<h<235 and L[1]>.05: return 7              # снег: шапки, намёты, сугробы
    long=L[0]/max(L[1],1e-3);blob=iso>.19 and L[2]/L[0]>.45 and tr>=36;sheet=iso<.055 and long<2.6 and(L[2]/L[0]<.35 or area>8);brown=12<=h<46 and s>.24
    if STONY.match(n) and area>.35 and 46<=h<130 and s<.6: return 1     # валун вместе с мхом
    if STONY.match(n) and 58<h<130 and s>.25 and L[0]>.14 and L[1]>.10 and(tr>=24 or 251<al<253 and tr>=12): return 1      # подушка мха на камне: мох рисует EmberMoss, он узнаёт его по зелёному цвету
    if 58<h<172 and s>.20 and not(n.startswith(('standard','ragwall')) and sheet): return 0                                    # мох, листья, крашенная зелень
    if 172<=h<215 and s>.5 and L[2]<.03: return 0                      # вода
    if s>.74 and v>.45 and(blob or L[0]<.4 or h>34): return 0          # яблоки, морковь, позолота
    if BONY.match(n) and s<.38 and v>.5: return 4
    if n.startswith('yurt') and iso<.02 and low>.5 and v<.6 or n.startswith('hay') and 12<h<56 and v>.3 and L[2]<.12: return 6
    if n.startswith('tent') and area>1 and L[2]/L[0]>.1 and not brown and long<2: return 3
    if n.startswith(('gate1','gate2','gate5')) and brown: return 1
    if n.startswith('den') and brown: return 2 if long>3 else 1
    if n.startswith('barrels') and blob and s<.24: return 2
    if n.startswith('pyre') and blob: return 4
    if n.startswith('nest') and blob: return 0
    if n.startswith(('shed','log','stump')) and long<1.25 and L[2]/L[0]<.3 and tr<40 and v>.45: return 2
    if STRAW.match(n) and 30<h<56 and s>.42 and v>.55 and not(n.startswith('house') and area>2.5): return 6
    if brown and blob:
        if STONY.match(n) or area>2.5 or v<.36 and not n.startswith('barrels'): return 1
        if n.startswith('barrels') and (L[0]>.6 or s>.47): return 2
        return 5 if h<30 and s>.45 and v>.5 else 6 if s>.52 else 2 if n.startswith('sledge') else 3
    if n.startswith(('grave','coffins')) and brown and v<.33 and iso>.1 and tr>90: return 1
    if CLOTH.match(n) and sheet and area>.6 and(s>.24 or 230<h<345 and s>.12): return 3
    if brown and h<21 and s>.5 and v>.42 and long<4 and not CLOTH.match(n): return 5                # черепица и горшки
    if brown and v<.68 and not(STONY.match(n) and s<.36): return 2
    if s<.24 and v<.42 and long>2.6 and DARK.match(n) and not blob: return 2
    if s<.24: return 7 if v>.86 and 170<h<280 else 4 if v>.80 and long>3 and not STONY.match(n) else 1 if L[1]>.05 else 5
    if STONY.match(n): return 1
    if CLOTH.match(n) and h>=0: return 3 if iso<.12 else 5
    if brown: return 1 if v>.6 and s<.56 else 5
    return 1 if s<.42 else 5
def main(n):
    f=f'{RAW}/env/{n}.bytes';b=open(f,'rb').read();h,k,P,sc,N,C,S,T,e=lean.parse(b);X=P*sc
    if not len(T): return
    w=weld(X);l=comps(w,T);_,l=np.unique(l,return_inverse=True);l=l.ravel();m=l.max()+1;cr=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);ar=np.linalg.norm(cr,axis=1)+1e-9;cr=cr/ar[:,None]
    col=C[T][...,:3].mean(1)/255.;al=C[T][...,3].mean(1);out=np.zeros((len(P),2),int);tag=np.zeros(m,int);rng=np.random.default_rng(len(P));sway=n.startswith(('tree','palm','willow','yew','pine','snowpine','gildtree','charred'))
    order=np.argsort(l,kind='stable');cut=np.r_[0,np.cumsum(np.bincount(l,minlength=m))]
    for i in range(m):
        t=order[cut[i]:cut[i+1]];a=ar[t];c=(col[t]*a[:,None]).sum(0)/a.sum();v=np.unique(T[t]);p=X[v];p=p-p.mean(0)
        q=T[t].ravel();y=X[q]-X[q].mean(0);u,s_,V=np.linalg.svd((y*np.sqrt(np.repeat(a,3))[:,None]).T@(y*np.sqrt(np.repeat(a,3))[:,None]));ax=u.T;L=np.ptp(p@ax.T,axis=0);o=np.argsort(-L);L=L[o];d=ax[o[0]]
        H,Sx,Vx=(float(z[0]) for z in hsv(c[None]));iso=np.linalg.eigvalsh((cr[t]*a[:,None]).T@cr[t]/a.sum())[0];low=X[v][:,1].min();g=kind(n,H,Sx,Vx,L,(al[t]*a).sum()/a.sum(),sway,m<3,iso,len(t),low,a.sum()/2)
        if sway and g not in((0,2,7) if n.startswith('snowpine') else (0,2)): g=0
        if FEW.match(n) and g not in(1,7): g=0
        if n=='court2' and g==7 and low>-.03: g=0                                   # битый лёд и трещины, а не намёты
        tag[i]=g
        if not g: continue
        if g==7: out[v]=[round(2.5*FINE),round(1.25*FINE)];continue                 # снег: порода камня, второе число больше единицы, в игре оно меньше нуля (EmberSnow)
        if g in(1,4,5) : d=np.array([.0,1.,0])+rng.normal(0,.05,3)*[1,0,1]          # у камня «волокна» смотрят вверх: сколы ловят свет сверху
        elif L[0]/max(L[1],1e-3)<1.25 and L[2]/L[0]<.15 and len(t)<40 and g==2: d=ax[o[2]]    # спил: годовые кольца
        elif L[0]/max(L[1],1e-3)<1.25 and abs(d[1])<.8 and g==2 and L[2]>.3*L[0]: d=np.array([0,1.,0])   # чурбак: волокна стоят
        d=d/np.linalg.norm(d)
        if d[2]<0 or(abs(d[2])<1e-9 and d[0]<0): d=-d
        az=np.arctan2(d[2],d[0])/np.pi%1.;el=np.arcsin(np.clip(d[1],-1,1))/np.pi+.5
        out[v]=[round((g+1+.02+.96*az)*FINE),round((.01+.98*(1-el))*FINE)]
    os.makedirs(RAW+'/skin',exist_ok=True);q=f'{RAW}/skin/{n}.mat'
    if (out>0).any(): out.astype('<u2').tofile(q)
    elif os.path.exists(q): os.remove(q)
    if os.environ.get('VIEW'):
        pal=np.array([[90,90,90],[90,140,230],[200,120,40],[230,70,160],[250,250,230],[230,60,40],[240,220,60],[120,240,255]]);d=os.environ['VIEW']+'/env';os.makedirs(d,exist_ok=True);D=C.copy();kv=np.zeros(len(P),int);kv[T.ravel()]=np.repeat(tag[l],3);D[:,:3]=pal[kv];D[:,3]=255
        z=bytearray(b);o=8+8+len(P)*6+len(P)*3;z[o:o+len(P)*4]=D.astype('u1').tobytes();open(f'{d}/{n}.bytes','wb').write(z)
    a=np.bincount(tag[l],ar,minlength=8);return n,(a/a.sum()*100).round().astype(int).tolist()
# ---------- общий лист ----------
SHEET=1024
def turning(seed):
    """шум, который сходится сам с собой на краях листа"""
    return np.random.default_rng(seed).random((128,128)).astype(np.float32)
def tile(x,y,fx,fy,seed,n=1,g=.5):
    """слоистый шум на торе: fx, fy — целое число пятен на весь лист, от −1 до 1"""
    from scipy.ndimage import map_coordinates
    o=0;t=0;w=1.
    for i in range(n):
        L=turning(seed+i)[:fy,:fx] if max(fx,fy)<=128 else np.random.default_rng(seed+i).random((fy,fx)).astype(np.float32)
        q=np.array([y*fy,x*fx]);f=np.floor(q);r=q-f;r=r*r*(3-2*r);f=f.astype(int);a=lambda i,j:L[(f[0]+i)%fy,(f[1]+j)%fx]
        o=o+w*(((a(0,0)*(1-r[1])+a(0,1)*r[1])*(1-r[0])+(a(1,0)*(1-r[1])+a(1,1)*r[1])*r[0])*2-1);t+=w;w*=g;fx*=2;fy*=2
    return o/t
def cells(x,y,k,seed,sx=1.,jit=.8):
    """соты на торе: расстояние до ближнего и до границы, номер соты. sx растягивает по высоте"""
    kx,ky=k,max(1,int(round(k*sx)));rng=np.random.default_rng(seed);P=.5+jit*(rng.random((ky,kx,2))-.5);I=rng.random((ky,kx));qx,qy=x*kx,y*ky;ix,iy=np.floor(qx).astype(int),np.floor(qy).astype(int)
    a=np.full(x.shape,9.);b=a.copy();who=np.zeros(x.shape);vx=np.zeros(x.shape);vy=vx.copy()
    for j in(-1,0,1):
        for i in(-1,0,1):
            c=P[(iy+j)%ky,(ix+i)%kx];dx=ix+i+c[...,0]-qx;dy=iy+j+c[...,1]-qy;d=np.hypot(dx,dy);near=d<a;b=np.where(near,a,np.minimum(b,d));who=np.where(near,I[(iy+j)%ky,(ix+i)%kx],who);vx=np.where(near,dx,vx);vy=np.where(near,dy,vy);a=np.where(near,d,a)
    return a,b-a,who,vx,vy
def sheet():
    """matter.png: красный — камень (верх листа — верх камня), зелёный — дерево (волокна вдоль высоты), синий — ткань, прозрачность — кость и штукатурка. 0.5 — цвет как есть"""
    from PIL import Image
    from scipy.ndimage import gaussian_filter as blur
    st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));y,x=np.mgrid[0:SHEET,0:SHEET]/SHEET;G=lambda a,s:blur(a,s,mode='wrap')
    wx=x+.018*tile(x,y,7,7,11,3);wy=y+.018*tile(x,y,7,7,21,3)
    # камень: крупные мазки, плоские сколы со светлым верхним ребром и тёмным нижним, редкие трещины, крап
    H=.55*tile(wx,wy,4,5,31,4)+.0;a,e,w,vx,vy=cells(wx+.03*tile(x,y,9,9,36,2),wy,6,41,1.3);chip=(w-.5)*st(0,.16,e)
    a2,e2,w2,_,_=cells(wx,wy,15,43,1.2);H=H+.42*chip+.16*(w2-.5)*st(0,.2,e2)*st(-.2,.4,tile(x,y,3,3,47,2))
    rl=G(H,1.6);light=np.roll(rl,-3,0)-np.roll(rl,3,0)                                    # строка меньше — выше: свет падает сверху
    crack=np.zeros_like(x)
    jx=wx+.022*tile(x,y,17,17,52,3);jy=wy+.022*tile(x,y,17,17,54,3)                       # трещины идут по границам крупных сот, но не везде: петель не бывает
    for k,sd,wd in((3,51,.035),(6,57,.030)):
        c=cells(jx,jy,k,sd,1.2,.95)[1];gate=st(.02,.34,tile(x,y,4,4,sd+7,2));crack=np.maximum(crack,(1-st(wd*.3,wd*(.6+.8*gate),c))*gate)
    spk=st(.62,.86,tile(x,y,110,110,61))-st(.62,.86,tile(x,y,104,104,62))
    lip=np.roll(crack,3,0)*(1-crack)
    stone=.5+.15*tile(wx,wy,3,3,30,5,.6)+.10*chip+1.5*light+.06*tile(x,y,38,38,33,3)-.24*G(crack,.8)+.10*lip+.04*spk
    # дерево: длинные волокна, сучки с кольцами, тёмные щели, годичные полосы
    kn=[(.23,.31,.050),(.71,.77,.040),(.52,.09,.026)];ux=x.copy();ring=np.zeros_like(x);core=np.zeros_like(x)
    for cx,cy,rr in kn:
        dx=(x-cx+.5)%1-.5;dy=(y-cy+.5)%1-.5;d=np.hypot(dx,dy*.52)/rr;push=np.exp(-(d*.62)**2);ux=ux+np.sign(dx)*rr*.9*push*st(0,.6,np.abs(dx)/rr);ring=ring+np.exp(-(d*.85)**4)*np.sin(d*15+1.5*tile(x,y,12,12,71,2));core=np.maximum(core,1-st(.18,.46,d))
    ux=ux+.012*tile(x,y,3,3,72,2);band=tile(ux,y,9,2,73,3,.6);line=tile(ux,y,60,3,74,3,.7);fine=tile(ux,y,128,6,79,1)
    slit=st(.40,.62,tile(ux,y,26,3,81,2,.4));wood=.5+.16*band+.12*line+.045*fine-.20*slit+.07*np.roll(slit,4,1)*(1-slit)+.06*ring-.20*core
    # ткань: переплёт нитей, складки, пятна, редкие зацепки
    n=30;u=x*n+.10*tile(x,y,40,40,91,2);v=y*n+.10*tile(x,y,40,40,93,2);over=((np.floor(u)+np.floor(v))%2);tx=np.sin((u%1)*np.pi)**.7;ty=np.sin((v%1)*np.pi)**.7;weave=np.where(over>0,tx*(.72+.28*ty),ty*(.72+.28*tx))-.62
    thr=.5*np.random.default_rng(95).normal(0,1,n)[np.floor(u).astype(int)%n]+.5*np.random.default_rng(96).normal(0,1,n)[np.floor(v).astype(int)%n]
    fold=G(tile(wx+.10*tile(x,y,3,3,97,2),wy*1.,6,3,98,2),6);cloth=.5+.13*weave+.03*thr+.13*fold+.07*tile(wx,wy,4,4,99,4)-.04*st(.25,.6,tile(wx,wy,6,6,101,3))
    # кость и штукатурка: поры, волосные трещины, желтизна пятнами
    da,_,dw,_,_=cells(x,y,34,111,1.,.9);pore=(1-st(.10,.30,da/(.25+1.1*dw)))*(dw>.45)*st(-.5,.3,tile(x,y,5,5,112,2));hair=np.zeros_like(x)
    for k,sd in((3,113),(5,117)): hair=np.maximum(hair,(1-st(.006,.022,cells(jx,jy,k,sd,.8,.95)[1]))*st(.0,.35,tile(x,y,4,4,sd+5,2)))
    bone=.5+.13*tile(wx,wy,3,3,121,4)+.06*tile(x,y,30,12,125,2)-.12*G(pore,.8)+.04*np.roll(pore,3,0)-.18*G(hair,.7)+.06*np.roll(hair,3,0)
    out=[]
    for q in(stone,wood,cloth,bone): q=q-q.mean()+.5;out.append(np.clip(q,.1,.9))
    im=np.stack(out,-1);q=os.environ.get('SHEETTO') or HERE+'/../UnityProject/Assets/Resources/Models/env/matter.png';Image.fromarray((im*255).round().astype('u1'),'RGBA').save(q)
    if os.environ.get('VIEW'): Image.fromarray(np.hstack([(im[...,i]*255).astype('u1') for i in range(4)])).resize((2000,500),3).save(os.environ['VIEW']+'/sheet.png')
    print('лист',[(round(float(im[...,i].std()),3)) for i in range(4)])
def names(): return [q for q in sorted(os.path.basename(p)[:-6] for p in glob.glob(RAW+'/env/*.bytes')) if not SKIP.search(q)]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1:]==['sheet']: sheet();sys.exit()
    A=sys.argv[1:] or names()
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(main,A,chunksize=4):
            if r: print(r[0],r[1])
