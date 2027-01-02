"""Портреты врагов и боссов в той же манере, что у героев и жителей: foes.py ПАПКА_СНИМКОВ ПАПКА_ИКОНОК [имена].
Снимки 1024 на 1024 с прозрачным фоном делает portraits.sh (bosses и beasts). Фон, дымка и свет по краю берутся от земли, где враг живёт (Land в Content.cs), рамка у врагов железная, у боссов красная с золотыми углами."""
import sys,os,re,glob,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from neighbours import card,frame,N
from faces import rgb
HERE=os.path.dirname(os.path.abspath(__file__))
# фон, дымка слева и справа, свет по краю
LAND=((0x16160E,0x66782E,0xA8601C,0xFFDC94),(0x12181E,0x3E6A92,0x8E6C3A,0xFFE2B4),(0x0C1424,0x2E68A8,0x6654A8,0xCCEEFF),(0x20140A,0xA66820,0x1E7672,0xFFE0A0),(0x1A0C0A,0xB04418,0x6E2030,0xFFB266),(0x100E1C,0x24786A,0x5C409A,0xB8FFE4))
BOSS=dict(bear=0,golem=1,frost=2,king=3,dragon=4,necro=5)
# где морда и какого она размера, если не посередине; сколько света ей добавить
SPOT=dict(bear=(.60,.56,.20,.16),dragon=(.62,.50,.18,.14),king=(.50,.48,.26,.18),frost=(.50,.50,.18,.14),golem=(.50,.46,.20,.16),necro=(.54,.56,.16,.24))
LIT=dict(bandit=.34,bowman=.34,chief=.4,hunter=.34,robber=.45,raider=.3,imp=.45,imp_archer=.45,cinder=.6,stoker=.6,smith=.8,brute=.6,ashgoat=.8,hound=.4,lavabeetle=.5,gravebeetle=.5,tomb=.5,zealot=.45,sheep=.05)
PALE=dict(sheep=.24)          # общая светлота, если шерсть выцветает (обычно .38)
IRON=(.66,.62,.70)
# питомцы и Титан: земля, откуда пришёл, и рамка по редкости (PetRank в PetWindow.cs), сколько света мордочке
PETS=dict(cub=(0,1),stone=(1,1),pup=(2,1),fawn=(2,2),owl=(3,2),drake=(4,1),fire=(4,3),mosol=(5,1),titan=(4,2))
def lands():
    s=open(HERE+'/../UnityProject/Assets/Scripts/Core/Content.cs').read();o={}
    for m in re.finditer(r'new EnemyDef \{ Id = "(\w+)",([^\n]*)',s): q=re.search(r'\bLand = (\d)',m[2]);o[m[1]]=int(q[1]) if q else 0
    return o
def fit(im,pad):
    """зверя целиком двигает к середине кадра и увеличивает, если вокруг много пустого места"""
    a=np.asarray(im)[...,3]>60;x=np.where(a.any(0))[0];y=np.where(a.any(1))[0];x0,x1,y0,y1=x[0],x[-1]+1,y[0],y[-1]+1;w,h=im.size
    if x0<=2 and x1>=w-2: return im                                   # широкий: уже во всю ширину
    side=max((x1-x0)*1.14,min((y1-y0)*1.10,h*.94));side=min(side,w);cx=(x0+x1)/2;top=max(y0-side*pad,0) if y1<h-2 or y1-y0<side else y0-side*pad
    if y1>=h-2: top=min(max(y0-side*pad,0),h-side)                     # грудь уходит за нижний край: край кадра остаётся краем
    else: top=(y0+y1)/2-side/2
    return im.crop((int(cx-side/2),int(top),int(cx+side/2),int(top+side)))
def disc(q,n,ring=None,cut=.09):
    """круглый портрет для карты и отметок: mug_X без ободка (его рисует игра), lord_X у босса с красным ободком, как face_* у героев"""
    S=4;Y,X=(np.mgrid[0:n*S,0:n*S]+.5)/S-n/2;R=np.hypot(X,Y)*128/n;m=int(N*cut);c=np.asarray(Image.fromarray((q[m:N-m,m:N-m]*255+.5).astype('uint8')).resize((n*S,)*2,Image.LANCZOS),float)/255
    c=np.clip(c*1.34,0,1)*np.clip(1.05-.5*np.clip((R-46)/16,0,1),0,1)[...,None]
    if ring:
        r=np.clip((R-55)*2,0,1)[...,None];c=c*(1-r)+rgb(ring)*np.clip(.85-.5*(Y*128/n/60),.35,1.4)[...,None]*r;l=np.clip(1.6-np.abs(R-55),0,1)+np.clip((R-61)*1.5,0,1);c*=(1-np.clip(l,0,1)*.88)[...,None]
    A=np.clip(63.3-R,0,1)[...,None];o=np.dstack([np.clip(c,0,1)*A,A]).reshape(n,S,n,S,4).mean((1,3));o[...,:3]/=np.maximum(o[...,3:],1e-4);return Image.fromarray((np.clip(o,0,1)*255+.5).astype('uint8'))
def pet(a):
    src,out,n=a;land,tile=PETS[n];name=n if n=='titan' else 'pet_'+n;im=fit(Image.open(f'{src}/{name}.png').convert('RGBA'),.07);q=card(n,im,LAND[land],(.50,.50,.22,.20),*DIM.get(n,(.25,.42)),1.7)
    frame(q,256,tile,None).save(f'{out}/{name}.png',optimize=True)
    if n in('cub','fire'): disc(q,112).save(f'{out}/mug_{n}.png',optimize=True)
DIM=dict(cub=(0,.33),stone=(.15,.37),drake=(.1,.38))  # свет мордочке и общая светлота, если шерсть выцветает
# хозяева золотых зон в окне VIP: снимки красит gild.py
GILT=dict(pack_vip_zone1=(.50,.50,.20,.18),pack_vip_zone2=(.50,.42,.18,.16))
def gilt(a):
    src,out,n=a;disc(card(n,fit(Image.open(f'{src}/{n}.png').convert('RGBA'),.07),(0x1C1206,0xA8781C,0x7A4A10,0xFFF0B8),GILT[n],.25,.44,1.4),128,None,.10).save(f'{out}/{n}.png',optimize=True)
def make(a):
    src,out,n,land=a;boss=n in BOSS;im=fit(Image.open(f'{src}/{"boss_" if boss else ""}{n}.png').convert('RGBA'),.07)
    q=card(n,im,LAND[BOSS[n] if boss else land],SPOT.get(n,(.50,.50,.20,.17)),LIT.get(n,.35),PALE.get(n,.38),1.55,.65)      # мазок слабее (версия 372): шерсть и так нарисована прядями, сильный дробил её на грани
    if boss: frame(q,256,4,None).save(f'{out}/boss_{n}.png',optimize=True);disc(q,128,0xF0584A,.05).save(f'{out}/lord_{n}.png',optimize=True)
    else: frame(q,192,0,IRON).save(f'{out}/who_{n}.png',optimize=True);disc(q,112).save(f'{out}/mug_{n}.png',optimize=True)
if __name__=='__main__':
    src,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);L=lands();P=[os.path.basename(f)[:-4].replace('boss_','') for f in sorted(glob.glob(src+'/*.png'))]
    A=[n for n in P if n.replace('pet_','') in PETS];G=[n for n in P if n in GILT];P=[n for n in P if n not in A+G and (not sys.argv[3:] or n in sys.argv[3:])]
    with ProcessPoolExecutor(4) as e: list(e.map(make,[(src,out,n,L.get(n,0)) for n in P]));list(e.map(gilt,[(src,out,n) for n in G]));list(e.map(pet,[(src,out,n.replace('pet_','')) for n in A]))
    print(len(P)+len(A)+len(G),'портретов')
