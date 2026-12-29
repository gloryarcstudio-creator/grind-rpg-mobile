"""Знаки ватаг, что идут набегом на посёлок. horde.py [look ПАПКА]
wear_flag0..5: вымпел за спиной рядового, wear_banner0..5: большое знамя вожака со знаком ватаги, обе вещи в осях кости Chest.
wear_torch: факел в левой руке, в осях Wrist.L. Знаки придуманы для игры, настоящих гербов и рун среди них нет."""
import os,sys
from bandits import *
from gear import static,local
# ткань, кайма, знак
COL=((0xD8A02E,0x7A2A1E,0x4A1C16),(0x2C2A33,0xE0601E,0xFF8A2E),(0x2B5FA8,0xE9EEF4,0xF4F7FA),(0xC23A2C,0x1F8F96,0xF6D25A),(0x4B1F58,0xF08A24,0xFFC04A),(0x2F6B5C,0xD9CFB4,0xF1EAD2))
W0=0x6B4526
def cloth(H,G,main,hem,b,rim=1):
    """полотнище по сетке точек: кайма по краям, обе стороны, складки чуть темнее"""
    n,m=G.shape[:2];v=G.reshape(-1,3);f=[];c=[]
    for r in range(n-1):
        for j in range(m-1):
            a=r*m+j;f+=[[a,a+m,a+m+1],[a,a+m+1,a+1]];edge=r<rim and n>4 or r>=n-1-rim or j==0 or j==m-2;c+=[hexc(hem if edge else main)*(1 if j%2 else .90)]*2
    k=len(v);f=np.array(f);t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]).sum(0);f=f if t[2]<0 else f[:,::-1];nn=V(0,0,-1) # лицом назад: игрок смотрит на ватагу сверху и сзади
    return M(np.vstack([v,v-nn*.012]),np.vstack([f,f[:,::-1]+k]),np.vstack([c,np.array(c)*.86]),wrow(H,2*k,b),None,50)
def tilt(m,c,a): q=EU(a);m.v=q.apply(m.v-c)+c;return m
def flag(H,i,b='Chest'):
    """узкий вымпел с двумя хвостами на гибком древке"""
    main,hem,sign=COL[i];c=H.pos[H.i(b)]+V(0,.02,-.17);z0=c+V(.02,-.22,0);top=1.02
    o=[rod(H,[z0,c+V(.02,.40,-.02),c+V(.02,top,.0)],[.019,.016,.012],W0,b,5),rod(H,[c+V(.02,top-.02,0),c+V(.02,top+.03,0),c+V(.02,top+.11,0)],[.012,.026,.002],sign if i!=2 else 0xC4CED9,b,5)]
    n,m=5,4;G=np.array([[(.03+.34*j/(m-1)*(1-.10*r/(n-1)),top-.04-.40*r/(n-1)-(.085 if r==n-1 and j in(0,m-1) else 0)-.03*j/(m-1),.03*np.sin(j*1.9+r*.8)) for j in range(m)] for r in range(n)])+c
    o.append(cloth(H,G,main,hem,b));return tilt(M.join(flatl(o)),c,-13)
def emblem(H,i,c,b,z):
    """знак ватаги: 0 скрещённые тесаки, 1 рога, 2 клыки, 3 глаз, 4 огонь, 5 челюсть"""
    k=COL[i][2];s=lambda p,r,sy=.45: rod(H,[c+V(x,y,z) for x,y in p],r,k,b,4,crease=12,sy=1)
    d=lambda x,y,rx,ry,col=k,dz=0: ell((c[0]+x,c[1]+y,c[2]+z+dz),(rx,ry,.018),col,b,k=.01)
    if i==0: return [s([(q*.20,-.24),(-q*.02,.02),(-q*.17,.25)],[.020,.036,.004]) for q in(-1,1)]+[s([(q*.10,-.20),(q*.21,-.13)],[.018,.018]) for q in(-1,1)]
    if i==1: return [s([(q*.03,-.16),(q*.19,-.05),(q*.23,.12),(q*.13,.27)],[.050,.046,.032,.003]) for q in(-1,1)]+[s([(0,-.27),(0,-.08)],[.004,.050])]
    if i==2: return [s([(q*.20,.20),(q*.17,-.02),(q*.05,-.22)],[.050,.042,.003]) for q in(-1,1)]+[s([(-.23,.22),(.23,.22)],[.026,.026]),s([(0,.18),(0,.0)],[.034,.003])]
    if i==3: return [sculpt(H,[d(0,0,.23,.13)],.022,260),sculpt(H,[d(0,0,.085,.095,0x7A1E1C,-.012)],.02,120)]+[s([(q*.13,.17),(q*.17,.27)],[.020,.004]) for q in(-1,1)]+[s([(0,.19),(0,.31)],[.022,.004])]
    if i==4: return [s([(x,-.22),(x+q*.4,-.02),(x-q*.1,.10),(x+q*.5,l)],[.05*w,.075*w,.045*w,.003]) for x,l,w,q in((0,.28,1.25,.12),(-.16,.10,.9,-.10),(.16,.10,.9,.10))]
    return [sculpt(H,[d(0,.09,.17,.15),d(0,-.05,.11,.06)]+[ell((c[0]+q*.068,c[1]+.08,c[2]+z-.01),(.042,.050,.04),k,b,k=.004,sub=True) for q in(-1,1)],.02,360)]+[s([(q*.055,-.12),(q*.052,-.21)],[.022,.014]) for q in(-1,0,1)]
def banner(H,i,b='Chest'):
    """знамя вожака: древко с перекладиной, широкое полотнище со знаком на обе стороны, на верхушке венец из шипов"""
    main,hem,sign=COL[i];c=H.pos[H.i(b)]+V(0,.02,-.20);top=1.72;Y=lambda y,x=0,z=0:c+V(x,y,z)
    o=[rod(H,[Y(-.26),Y(.6),Y(top)],[.030,.026,.022],W0,b,6),rod(H,[Y(top-.10,-.40),Y(top-.07),Y(top-.10,.40)],[.018,.022,.018],W0,b,6)]+[rod(H,[Y(top-.10,q*.40),Y(top-.10,q*.44),Y(top-.10,q*.50)],[.018,.034,.002],hem,b,5) for q in(-1,1)]
    o+=[rod(H,[Y(top-.02),Y(top+.03),Y(top+.07)],[.022,.050,.026],hem,b,7)]+[rod(H,[Y(top+.04,q*.02),Y(top+.13,q*.085),Y(top+.25,q*.075)],[.018,.017,.002],sign,b,4) for q in(-1,0,1)]
    n,m=7,7;G=np.array([[(-.36+.72*j/(m-1),top-.12-.84*r/(n-1)-(.13*(j%2==0) if r==n-1 else 0)-.02*np.sin(j/(m-1)*np.pi),.028*np.sin(r*.9+j*.9)-.03) for j in range(m)] for r in range(n)])+c
    o.append(cloth(H,G,main,hem,b));mid=c+V(0,top-.52,0);o+=emblem(H,i,mid,b,-.075)+emblem(H,i,mid,b,.015);return tilt(M.join(flatl(o)),c,-12)
def torch(H):
    """факел: обмотанная палка и языки пламени"""
    g,z,x,b=hand('.L');p=lambda a,s=0,y=0:g+z*a+x*s+V(0,y,0)
    o=[rod(H,[p(-.20),p(.0),p(.36)],[.016,.021,.023],0x7A5232,b,6),rod(H,[p(.34),p(.40),p(.47)],[.026,.044,.036],0x4A3A34,b,7)]
    o+=[flame(H,p(.44,.022*(k-1)),z+x*.22*(k-1)+V(0,.2,0),.36-.09*abs(k-1),.075,b,(LAVA,HOT,SUN),tuple(x),.12*(k-1)) for k in range(3)];return M.join(flatl(o))
def make(n):
    H,_=load();m,b=(torch(H),'Wrist.L') if n=='torch' else ((flag if n[:4]=='flag' else banner)(H,int(n[-1])),'Chest')
    if n!='banner3': m=local(H,m,b)
    else: m.v+=V(0,.34,.02)-H.pos[H.i(b)] # хан едет на варане: его знамя в осях кости Rider
    return static(m,'wear_'+n)
if __name__=='__main__':
    if sys.argv[1:2]==['look']:
        T=sys.argv[2];H,_=load();os.makedirs(T,exist_ok=True)
        for i in range(6): write_model(f'{T}/flag{i}.bytes',H,flag(H,i),'human',2,{});write_model(f'{T}/banner{i}.bytes',H,banner(H,i),'human',2,{})
        write_model(f'{T}/torch.bytes',H,torch(H),'human',2,{});sys.exit()
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in sys.argv[1:] or [f'{k}{i}' for k in('flag','banner') for i in range(6)]+['torch']: print(n,make(n))
