"""Сила, которая вылетает из побеждённого врага: сердце, меч, лук, посох, щиты, сапог и другие. По одной вещи на каждую характеристику, рисунок повторяет её значок.
Файлы env/gain_ИМЯ, имена те же, что у значков (Ui.StatIcon). Лицом к +z, середина в нуле, размер около метра: игра сама ставит их к камере, см. Game/Gains.cs. gains.py [имена]"""
from quarry import *
from sculpt import loft,ring,solid,rod
from lodes import RG,B,S,on
GOLD,LGOLD,INK=0xF2B437,0xFFE08A,0x2A3348
def orient(p): p=np.asarray(p,float);x,y=p.T;return p if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else p[::-1]
def grow(p,k):
    """контур толще или тоньше на k: каждая точка идёт по биссектрисе"""
    p=orient(p);a=p-np.roll(p,1,0);b=np.roll(p,-1,0)-p;n=lambda d:np.c_[d[:,1],-d[:,0]]/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9);na,nb=n(a),n(b);m=na+nb;m/=np.maximum((m*na).sum(1,keepdims=True),.45)*np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-9)**0
    return p+m*k/1.
def tri2(p):
    """треугольники плоского контура, уши отрезаются по одному"""
    p=orient(p);i=list(range(len(p)));o=[];cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);guard=0
    while len(i)>3 and guard<999:
        guard+=1
        for k in range(len(i)):
            a,b,c=i[k-1],i[k],i[(k+1)%len(i)]
            if cr(p[a],p[b],p[c])<=1e-9: continue
            if any(q not in(a,b,c) and cr(p[a],p[b],p[q])>=0 and cr(p[b],p[c],p[q])>=0 and cr(p[c],p[a],p[q])>=0 for q in i): continue
            o.append([a,b,c]);i.pop(k);break
        else: break
    return o+[i] if len(i)==3 else o
def plate(p,z0,z1,bev,face,side,back=None,em=.12):
    """толстая фишка по контуру: спереди и сзади скошенный край"""
    p=orient(p);n=len(p);q=grow(p,-bev);lay=[(q,z0),(p,z0+bev),(p,z1-bev),(q,z1)];v=np.vstack([np.c_[a,np.full(n,z)] for a,z in lay]);f=[];c=[]
    for r in range(3):
        for i in range(n):
            a=r*n+i;b=r*n+(i+1)%n;f+=[[a,b,b+n],[a,b+n,a+n]];c+=[side[0] if r==1 else side[1] if r==2 else side[-1]]*2
    for t in tri2(q): f+=[[t[0]+3*n,t[1]+3*n,t[2]+3*n],[t[2],t[1],t[0]]];c+=[face,back or side[0]]
    m=solid(RG,v,f,c,B,em,18);return m
def turn(ms,deg=0,at=(0,0,0),k=1.,yaw=0,pitch=0):
    ro=R.from_euler('zyx',(deg,yaw,pitch),degrees=True)
    for m in ms: m.v=ro.apply(m.v*k)+V(*at)
    return ms
def heartline(k,n=34):
    t=np.linspace(0,2*np.pi,n,endpoint=False)+np.pi/n;return np.c_[16*np.sin(t)**3,13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)+2.4]*k/17
def pillow(p,lv,cols,em=.16):
    """выпуклая вещь по контуру: уровни (доля контура, высота)"""
    p=orient(p);c=V(0,-.02,0)[:2];R_=[np.c_[c+(p-c)*s,np.full(len(p),z)] for s,z in lv];return loft(RG,R_,cols,B,crease=44,em=em)
def heart(col=(0xC21832,0xEF2C46,0xFF4A5E,0xFF6A78),k=.52):
    lv=[(.05,-.21),(.55,-.185),(.86,-.115),(1.,0),(.95,.075),(.80,.155),(.55,.215),(.28,.243),(.03,.25)];m=pillow(heartline(k),lv,[col[0],col[0],col[1],col[1],col[2],col[2],col[3],col[3]])
    g=[rod(RG,[V(-.335,.13,.150),V(-.325,.235,.165),V(-.25,.315,.160),V(-.165,.325,.150)],[.012,.040,.040,.012],0xFFD9DC,B,6,em=.5,crease=60)];return [m]+g
def plus(k,z,at):
    a,b=k*.34,k;p=[(a,a),(a,b),(-a,b),(-a,a),(-b,a),(-b,-a),(-a,-a),(-a,-b),(a,-b),(a,-a),(b,-a),(b,a)];return turn([plate(np.array(p)*1.18,-.045,.045,.02,0xF2FFE9,(0xF2FFE9,0xF2FFE9)),plate(p,-.075,.085,.025,0x5EE05A,(0x2E9E3C,0x8CF07C),em=.3)],0,(*at,z))
def regen(): return turn(heart((0xD8455E,0xFF6F86,0xFF8FA0,0xFFB0BB),.46),0,(-.06,.06,0))+plus(.20,.16,(.27,-.25))
def melee():
    o=[]
    bl=np.array([(-.115,-.16),(-.125,.52),(-.04,.70),(0,.74),(.04,.70),(.125,.52),(.115,-.16)]);n=len(bl)
    # клинок: шестигранник с долом
    Rn=[(-.16,.118),(.30,.128),(.52,.118),(.66,.066),(.745,.004)];ring_=lambda y,w:np.array([(-w,y,0),(-w*.42,y,.052),(0,y,.030),(w*.42,y,.052),(w,y,0),(w*.42,y,-.052),(0,y,-.030),(-w*.42,y,-.052)])*np.array([1,1,1])
    m=loft(RG,[ring_(y,w) for y,w in Rn],0xDDE7F2,B,crease=12,em=.16);k=np.arange(len(m.f));side=(k//2)%8;c={0:0xFFFFFF,1:0xAFC0D4,2:0x9DB0C6,3:0xCBD8E6};q=k<(len(Rn)-1)*16;m.fc[q]=np.array([hexc(c.get(int(s),0xB7C6D8)) for s in side[q]]);o.append(m)
    o.append(plate([(-.27,-.135),(-.30,-.20),(-.24,-.265),(-.08,-.235),(.08,-.235),(.24,-.265),(.30,-.20),(.27,-.135),(.08,-.165),(-.08,-.165)],-.075,.075,.022,GOLD,(0xC9861E,LGOLD)))
    o+=[rod(RG,[V(0,-.22,0),V(0,-.34,0),V(0,-.46,0)],[.055,.062,.052],[0x8A4A2A,0x6E3820],B,8,crease=25)]+[rod(RG,[V(0,y-.012,0),V(0,y+.012,0)],[.068,.068],0xB06A3C,B,8) for y in(-.29,-.36,-.43)]
    o+=[rod(RG,[V(0,-.45,0),V(0,-.50,0),V(0,-.56,0),V(0,-.60,0)],[.05,.088,.088,.03],[0xC9861E,GOLD,LGOLD],B,8,em=.12,crease=30),rod(RG,[V(0,-.20,.06),V(0,-.20,.105)],[.05,.028],0xFF4256,B,6,em=.4)]
    return turn(o,-38,(-.04,-.05,0))
def arrow(L=.62,head=0xF4F8FC,wood=0xEBCB94,fl=0xF05A34):
    o=[rod(RG,[V(0,-L*.72,0),V(0,L*.60,0)],[.026,.026],wood,B,6),rod(RG,[V(0,L*.50,0),V(0,L*.58,0),V(0,L*.98,0)],[.03,.105,.002],[0xB9C6D6,head],B,4,em=.14,crease=5,)]
    for s in(-1,1): o.append(plate([(s*.02,-L*.46),(s*.11,-L*.60),(s*.11,-L*.88),(s*.02,-L*.74)],-.018,.018,.006,fl,(0xB83A20,0xFF8A5A)))
    return o
def ranged():
    a=np.radians(np.linspace(-68,68,11));P_=[V(np.cos(q)*.50-.20,np.sin(q)*.62,0) for q in a];k=[.028,.040,.050,.056,.062,.066,.062,.056,.050,.040,.028]
    o=[rod(RG,P_,k,[0xC9772C,0xE08D3A,0xC9772C,0xE08D3A,0x7A4022,0x7A4022,0xE08D3A,0xC9772C,0xE08D3A,0xC9772C],B,8,em=.08,crease=40)]
    for p,s in((P_[0],-1),(P_[-1],1)): o.append(rod(RG,[p-V(0,s*.03,0),p+V(-.07,s*.10,0)],[.045,.012],GOLD,B,6,em=.12))
    for i in(3,7): o.append(rod(RG,[P_[i]-(P_[i+1]-P_[i])*.16,P_[i]+(P_[i+1]-P_[i])*.16],[.072,.072],GOLD,B,8,em=.12))
    n=V(-.30,0,0);o+=[rod(RG,[P_[0]+V(-.02,0,0),n],[.012,.012],0xFFF6DC,B,4,em=.3),rod(RG,[P_[-1]+V(-.02,0,0),n],[.012,.012],0xFFF6DC,B,4,em=.3)]
    o+=turn(arrow(.60),-90,(.10,0,.02));return turn(o,38,(-.05,-.05,0))
def magic():
    o=[rod(RG,[V(0,-.74,0),V(.012,-.30,0),V(-.010,.10,0),V(0,.24,0)],[.040,.046,.042,.060],[0x7A4626,0x9A5C32,0x7A4626],B,7,crease=30)]
    o+=[rod(RG,[V(0,y-.03,0),V(0,y+.03,0)],[.064,.064],GOLD,B,8,em=.12) for y in(-.62,.06)]
    t=np.radians(np.linspace(-90,90,9));o.append(loft(RG,[ring(V(0,.46+np.sin(q)*.235,0),max(np.cos(q)*.235,1e-3),12) for q in t],[0x6A34C8,0x7C44E0,0x8A55F0,0x9A66FA,0xAE80FF,0xBE98FF,0xD0B4FF,0xE0CCFF],B,crease=40,em=.42))
    for i in range(4): q=np.pi/4+i*np.pi/2;d=V(np.cos(q),0,np.sin(q));o.append(rod(RG,[V(0,.20,0),d*.17+V(0,.25,0),d*.265+V(0,.40,0),d*.245+V(0,.58,0),d*.17+V(0,.68,0)],[.045,.042,.034,.028,.006],[0xC9861E,GOLD,GOLD,LGOLD],B,5,em=.12,crease=30))
    o.append(rod(RG,[V(-.085,.53,.185),V(-.045,.585,.175)],[.035,.028],0xFFFFFF,B,6,em=.7));return turn(o,-38,(.0,.02,0))
SH=[(-.42,.40),(-.22,.44),(0,.56),(.22,.44),(.42,.40),(.415,.05),(.33,-.22),(.18,-.42),(0,-.56),(-.18,-.42),(-.33,-.22),(-.415,.05)]
def shield(lo,hi,dark,emblem):
    p=np.array(SH);o=[plate(p,-.10,.03,.03,GOLD,(0xC9861E,LGOLD,0x8A5A1A),0x7A4A2A)];q=grow(p,-.075);n=len(q);v=np.vstack([np.c_[q,np.full(n,.03)],np.c_[q*.62,np.full(n,.105)],[[0,.02,.135]]]);f=[];c=[]
    q=orient(p);q=grow(p,-.075);v=np.vstack([np.c_[q,np.full(n,.03)],np.c_[q*.62,np.full(n,.105)],[[0,.0,.135]]])
    for i in range(n):
        j=(i+1)%n;x=(q[i,0]+q[j,0])/2;w=hi if x<0 else lo;f+=[[i,j,j+n],[i,j+n,i+n],[i+n,j+n,2*n]];c+=[dark if (q[i,1]+q[j,1])/2<-.1 and x>0 else w,dark if (q[i,1]+q[j,1])/2<-.1 and x>0 else w,w]
    o.append(solid(RG,v,f,c,B,.10,26));o+=[rod(RG,[V(x,y,.02),V(x,y,.055)],[.035,.018],LGOLD,B,6,em=.2) for x,y in((-.355,.345),(.355,.345),(0,-.475))]
    for m in emblem: m.em[:]=np.maximum(m.em,.22)
    return o+emblem
def small(ms,k,z,deg=0,at=(0,0)): return turn(ms,deg,(*at,z),k)
def armor(): return shield(0x4E86C8,0x8FC0EE,0x3C6CA8,small(turn(melee(),38),.52,.135,-38,(-.03,.05)))
def cover(): return shield(0x3E9E4C,0x86D982,0x2F7E40,small(arrow(.62,fl=0xFFE08A),.64,.135,-38,(-.03,.03)))
def ward():
    p=[(0,.27),(.17,.0),(0,-.27),(-.17,.0)];n=4;v=np.vstack([np.c_[np.array(p),np.zeros(4)],[[0,0,.12]]]);g=solid(RG,v,[[(i+1)%4,i,4] for i in range(4)],[0xFFE58A,0xFFC84A,0xE8A030,0xFFF6CC],B,.45,8)
    o=[g]
    for k in range(6): a=k*np.pi/3+np.pi/6;o.append(rod(RG,[V(np.cos(a)*.235,np.sin(a)*.27,-.02),V(np.cos(a)*.235,np.sin(a)*.27,.035)],[.034,.012],0xFFF0B0,B,5,em=.6))
    return shield(0x7A48D0,0xB890F6,0x5E34A8,small(o,.95,.115,0,(0,.02)))
def chance():
    """удачный удар: вспышка с острыми лучами, в середине раскалённое ядро"""
    rng=np.random.default_rng(4);n=9;a=np.arange(n*2)*np.pi/n+.12;r=np.where(np.arange(n*2)%2==0,.60,.31)*np.where(np.arange(n*2)%4==0,1.08,.94);s=np.c_[np.cos(a)*r,np.sin(a)*r];o=[]
    def spike(p,h,cols,em):
        m=len(p);v=np.vstack([np.c_[p,np.zeros(m)],[[0,0,h]],[[0,0,-h*.8]]]);f=[];c=[]
        for i in range(m): j=(i+1)%m;f+=[[i,j,m],[j,i,m+1]];c+=[cols[i%2],cols[2]]
        return solid(RG,v,f,c,B,em,5)
    o=[spike(s,.20,(0xFF4A2A,0xD8221E,0xA81818),.22),turn([spike(s*.62,.33,(0xFFC23A,0xFF8E1E,0xE86A14),.4)],10)[0],turn([spike(s*.30,.42,(0xFFFFFF,0xFFF0A8,0xFFD050),.75)],0)[0]];return o
def edge():
    """сила удачного удара: три следа когтей"""
    o=[]
    for x,y,k in((-.30,.05,.86),(.0,.0,1.),(.30,-.02,.78)):
        t=np.linspace(0,1,8);cx=lambda u:.13*np.sin(u*np.pi)*1.;pts=[V(cx(u)-.05,.56-1.12*u,0) for u in t];w=[.004,.055,.092,.108,.100,.076,.042,.002]
        R1=[np.array([p+V(-a,0,0),p+V(-a*.2,0,.62*a+.02),p+V(a,0,0),p+V(0,0,-.5*a)]) for p,a in zip(pts,w)];m=loft(RG,R1,0xFF5A34,B,crease=14,em=.3);j=np.arange(len(m.f));z=(j//2)%4;c={0:0xFFD2A0,1:0xFF6A3A,2:0xB02A1C,3:0xC83822};q=j<7*8;m.fc[q]=np.array([hexc(c[int(s)]) for s in z[q]]);o+=turn([m],24,(x,y,0),k)
    return o
def speed():
    LE,DL,SO=0xC97A34,0x9A5524,0xFFF4DE
    p=[(-.24,.36),(-.25,.02),(-.29,-.24),(-.29,-.38),(.40,-.38),(.42,-.24),(.34,-.12),(.16,-.03),(.07,.08),(.08,.36)]
    o=[plate(p,-.15,.15,.055,LE,(DL,0xE39A50),DL),plate([(-.315,-.36),(-.315,-.46),(.445,-.46),(.445,-.36)],-.175,.175,.03,SO,(0xE4D2B0,0xFFFFFF)),plate([(-.29,.30),(-.29,.47),(.13,.47),(.13,.30)],-.19,.19,.045,GOLD,(0xC9861E,LGOLD))]
    o+=[rod(RG,[V(-.10+.10*i,-.02-.055*i,.13),V(.02+.09*i,.03-.075*i,.165)],[.02,.02],LGOLD,B,5,em=.2) for i in range(2)]
    # крылышко у пятки
    for i,(L,a) in enumerate(((.44,150),(.37,168),(.29,188))):
        q=np.radians(a);d=np.array([np.cos(q),np.sin(q)]);n=np.array([-d[1],d[0]]);b=np.array([-.16,.13-.09*i]);o.append(plate([b-n*.05,b+d*L*.5-n*.085,b+d*L,b+d*L*.55+n*.055,b+n*.05],.16-.012*i,.235-.012*i,.018,0xFFFFFF,(0xBFD2E8,0xFFFFFF),em=.3))
    return turn(o,8,(.02,.02,0))
ALL=dict(heart=heart,regen=regen,melee=melee,ranged=ranged,magic=magic,armor=armor,cover=cover,ward=ward,chance=chance,edge=edge,speed=speed)
def make(n):
    s=S();s.mesh(ALL[n](),.22,dist=.25);return s.save('gain_'+n,1.)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    for n in (sys.argv[1:] or ALL): print(n,str(make(n))[:80])
