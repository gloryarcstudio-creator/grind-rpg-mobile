"""Окружение: деревья из листьев, ели, кусты, камни, трава, заборы, мелочи под ногами."""
from quads import *
from monsters import rock,crystal
from own import mkrig
import struct,sys
from PIL import Image,ImageDraw,ImageFilter
RG=mkrig(dict(Body=(None,(0,0,0)),Head=('Body',(0,0,0))));B='Body'
import roofs as RF_;RF_.bind(RG,B)
from roofs import plane,deck,thatch,tiles,snow,cloth,fringe,bundle,patch,wedge
def eased(v,f,crease=55):
    """свет со стёртых рёбер: у каждой точки главная та грань, что больше. Большая грань остаётся ровной, а узкая фаска
    переливается от одной соседней грани к другой и выглядит круглой, хотя треугольников столько же"""
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(fn,axis=1);un=fn/np.maximum(ar,1e-12)[:,None];d=np.round((un*v[f[:,0]]).sum(1),3)
    _,pl=np.unique(np.c_[np.round(un,2),np.round(d,2)],axis=0,return_inverse=True);pl=pl.ravel();A=np.bincount(pl,ar);_,ids=np.unique(np.round(v*2000).astype(int),axis=0,return_inverse=True);ids=ids.ravel();inc={}
    for i,t in enumerate(f):
        for c in t: inc.setdefault(ids[c],{})[pl[i]]=i
    o=np.zeros((len(f),3,3));cs=np.cos(np.radians(crease))
    for i,t in enumerate(f):
        for k,c in enumerate(t):
            q=inc[ids[c]];g=np.array(list(q.values()));w=A[np.array(list(q))]**2*((un[g]@un[i])>cs);n=(un[g]*w[:,None]).sum(0);L=np.linalg.norm(n);o[i,k]=n/L if L>1e-12 else un[i]
    return o
class S:
    """накопитель неподвижной модели: вершины, нормали, цвет, качание"""
    def __init__(s): s.v=[];s.n=[];s.c=[];s.a=[];s.t=[]
    def add(s,v,n,c,a,t): o=len(s.v);s.v+=list(v);s.n+=list(n);s.c+=list(c);s.a+=list(a);s.t+=[[x+o for x in q] for q in t]
    def mesh(s,ms,strength=.6,sway=None,moss=None,dist=.45,vk=None):
        for q in flatl(ms) if isinstance(ms,list) else [ms]:
            if getattr(q,'worn',0) and q.nn is None: q.nn=eased(q.v,q.f,q.worn)
        m=M.join(ms) if isinstance(ms,list) else ms;a=ao(m,strength,dist=dist);a=1-(1-a)*np.concatenate([np.full(len(q.v),getattr(q,'calm',1.)) for q in(flatl(ms) if isinstance(ms,list) else [ms]) if len(q.f) or not isinstance(ms,list)]);a=a*(1 if vk is None else vk);N=corner_normals(m.v,m.f,m.cr);N=N if m.nn is None else np.where(np.isnan(m.nn),N,m.nn);key={};o0=len(s.v)
        E=m.em if m.em.ndim>1 else np.repeat(m.em[:,None],3,1)      # свечение бывает своё у каждого угла
        for i,f in enumerate(m.f):
            q=[]
            for k,c in enumerate(f):
                col=m.fc[i] if m.cc is None or np.isnan(m.cc[i,k,0]) else m.cc[i,k]
                if moss is not None: w=np.clip((N[i,k][1]-moss[1])*moss[2],0,1);col=col*(1-w)+hexc(moss[0])*w
                col=np.clip(col*max(a[c],E[i,k]),0,1);kk=(c,*np.round(N[i,k]*50).astype(int),*np.round(col*200).astype(int),round(float(E[i,k])*255))
                if kk not in key: key[kk]=len(s.v);s.v.append(m.v[c]);s.n.append(N[i,k]);s.c.append(col);s.a.append(1-(sway(m.v[c]) if sway else 0) if not E[i,k] else 1-E[i,k])
                q.append(key[kk])
            s.t.append(q)
        return s
    def leaf(s,p,d,up,L,W,col,n,sw,fold=.25,tipk=1.12):
        """лист-ромб: p основание, d вдоль, смотрит на up"""
        d=d/np.linalg.norm(d);x=np.cross(d,up);x/=np.linalg.norm(x)+1e-9;u=np.cross(x,d);m=p+d*L*.45;s.add([p,m+x*W+u*W*fold,p+d*L,m-x*W+u*W*fold],[n]*4,[np.clip(col*k,0,1) for k in(.82,1.,tipk,1.)],[1-sw]*4,[[0,1,2],[0,2,3]])
    def save(s,n,height=None):
        v=vf(np.array(s.v));N=np.array(s.n);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);N=vf(N);sc=np.abs(v).max()/32000;c=np.clip(np.round(np.array(s.c)*255),0,255).astype('u1');a=np.clip(np.round(np.array(s.a)*255),0,255).astype('u1');t=np.array(s.t)
        # все треугольники смотрят наружу по своей нормали
        w=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);bad=(w*N[t].sum(1)).sum(1)<0;t[bad]=t[bad][:,[0,2,1]];assert len(v)<65500
        b=b'EMS1'+struct.pack('<fIf',height or float(v[:,1].max()),len(v),sc)+np.round(v/sc).astype('<i2').tobytes()+np.round(N*127).astype('i1').tobytes()+np.c_[c,a].astype('u1').tobytes()+struct.pack('<I',t.size)+t.reshape(-1).astype('<u2').tobytes();open(f'{OUT}/env/{n}.bytes','wb').write(b);return n,len(v),len(t),len(b)
hx=lambda h,k=1.:np.clip(hexc(h)*k,0,1)
def fib(n,rng=None,cut=-1.):
    i=np.arange(n)+.5;y=1-2*i/n;r=np.sqrt(1-y*y);t=i*2.399963;p=np.c_[np.cos(t)*r,y,np.sin(t)*r];return p[p[:,1]>cut]
TONE=dict(gold=((.74,1.04,1.25),(1.,.96,.56)),fall=((.72,1.28,1.05),(1.,.86,.42)),green=((1.35,.90,.80),(.95,1.,.40)),pine=((1.30,1.02,.86),(.70,.95,.75)),soul=((1.25,1.05,.72),(.80,1.,1.)))
def shade_(col,k,tone):
    """тень уводит цвет, а не просто гасит: осенняя листва в глубине краснеет, зелёная синеет, на свету обе желтеют"""
    g,sun=TONE[tone];c=np.array(col)*np.power(np.clip(k,.05,1.),g)
    if k>1: c=c+(k-1)*(np.array(sun)-c*.4)
    return np.clip(c,0,1)
_ico=trimesh.creation.icosphere(subdivisions=1);ICO=(np.array(_ico.vertices),np.array(_ico.faces));_ico=trimesh.creation.icosphere(subdivisions=0);ICO0=(np.array(_ico.vertices),np.array(_ico.faces))
# Очертания листа: доля длины, доля полуширины и свет каждой точки от черешка по левому краю к концу и обратно по правому. Половины разного света: лист согнут по жилке
FOIL=dict(oval=((0,0,.72),(.30,-.92,.90),(.68,-.80,1.02),(1,0,1.16),(.68,.80,1.16),(.30,.92,1.04)),heart=((0,0,.70),(.20,-1.,.88),(.56,-.86,1.),(1.04,0,1.18),(.56,.86,1.16),(.20,1.,1.02)))
FOILF=[[0,1,2],[0,2,3],[0,3,4],[0,4,5]]
def foil(s,p,d,x,u,L,W,col,n,sw,kind,tone=None,k=1.,fold=.30):
    """лист с очертаниями из FOIL: p черешок, d вдоль, x поперёк, u вверх. sw — покачивание черешка и конца"""
    F=FOIL[kind];s.add([p+d*L*a+x*W*b+u*W*abs(b)*fold for a,b,_ in F],[n]*len(F),[shade_(col,k*c,tone) if tone else np.clip(col*k*c,0,1) for *_,c in F],[1-sw[0]*(1-a)-sw[1]*min(a,1) for a,*_ in F],FOILF)
def crown(s,blobs,cols,rng,puff=.40,L=.21,W=.27,sw=.75,k0=.40,dens=1.,tone='fall',flat=.86,kind='oval'):
    """крона из клубков листвы. Каждое облако обрастает клубками, у клубка свой оттенок, светлая макушка и тёмный низ;
    между клубками глубокая тень. puff — радиус клубка, L — длина листа, W — его полуширина в долях длины"""
    B_=[(np.array(c,float),np.array(r,float)) for c,r in blobs];top=max(c[1]+r[1] for c,r in B_);bot=min(c[1]-r[1] for c,r in B_);mid=np.mean([c for c,r in B_],axis=0)
    # ядра облаков: не дают видеть крону насквозь
    for c,r in B_:
        v,f=ICO;p=c+v*r*.80;h=np.clip((p[:,1]-bot)/(top-bot),0,1);s.add(p,v*.8+V(0,.3,0),[shade_(hexc(cols[0]),k0*(.55+.35*q),tone) for q in h],np.full(len(v),1-sw*.8),f)
    P=[]
    for scale,gap in((1.,.60),(.74,.56),(.55,.52)):      # сперва крупные клубки, потом мелкие в просветы между ними
        for i,(c,r) in enumerate(B_):
            size=puff*(.8+.35*min(1,r.min()/.6))*scale;D=fib(70,cut=-.60);a=rng.uniform(0,6.28);rng.shuffle(D)
            for d in D:
                d=V(d[0]*np.cos(a)-d[2]*np.sin(a),d[1],d[0]*np.sin(a)+d[2]*np.cos(a));q=size*(.82+.36*rng.random());p=c+d*np.maximum(r-q*.55,r*.35)*(.95+.12*rng.random())
                if any((((p-c2)/(r2*.80))**2).sum()<1 for j,(c2,r2) in enumerate(B_) if j!=i) or any(((p-p2)**2).sum()<(gap*(q+q2))**2 for p2,q2,*_ in P): continue
                P.append((p,q,int(rng.integers(len(cols))),.90+.18*rng.random(),d,scale))
    C=np.array([p for p,*_ in P]);Q=np.array([q for _,q,*_ in P])
    for i,(p,q,hue,lum,d,scale) in enumerate(P):
        base=hexc(cols[hue]);v,f=ICO0;y=np.clip((p[1]+v[:,1]*q-bot)/(top-bot),0,1);s.add(p+v*(q*.86,q*flat*.86,q*.86),v*.7+d*.3+V(0,.3,0),[shade_(base,lum*(k0*.75+.28*(a*.5+.5)*b_),tone) for a,b_ in zip(v[:,1],y+.3)],np.full(len(v),1-sw*.85),f)
        n=int(dens*1.42*q*q*4*3.14/(L*L*W*2*1.15));a=rng.uniform(0,6.28)
        for e in fib(n):
            e=V(e[0]*np.cos(a)-e[2]*np.sin(a),e[1],e[0]*np.sin(a)+e[2]*np.cos(a))
            if e@d<-.22 or e[1]<-.55: continue
            x=p+e*(q,q*flat,q)*(.90+.18*rng.random())
            if any((((x-c2)/(r2*.80))**2).sum()<1 for c2,r2 in B_): continue
            g=np.linalg.norm(C-x,axis=1)/Q;g[i]=9
            if g.min()<.84: continue
            near=np.clip((g.min()-.84)/.42,0,1);h=np.clip((x[1]-bot)/(top-bot),0,1);u=np.clip(e[1]*.72+(e@d)*.28,-1,1)*.5+.5
            k=(k0+(1.16-k0)*(.36*h+.64*u*u*(3-2*u)))*(.52+.48*near)*lum*(.92+.16*rng.random())
            t=rng.normal(size=3);t-=e*(t@e);t/=np.linalg.norm(t)+1e-9;w=V(0,-1,0)-e*(-e[1]);dr=t*.44+w*.88+e*.36;l=L*(.78+.5*rng.random());dr/=np.linalg.norm(dr);nn=e*.62+d*.35+V(0,.32,0);o=len(s.v)
            xx=np.cross(dr,e);xx/=np.linalg.norm(xx)+1e-9;up=np.cross(xx,dr);w_=l*W*(.90+.30*rng.random());foil(s,x-dr*l*.35,dr,xx,up,l,w_,base*(.95+.10*rng.random(3)),nn,(sw*.85,sw),kind,tone,k)
# Кроны спокойнее героев: рыжего и красного не больше, чем в роликах, половина деревьев зелёная
AUT=[(0xB87A42,0xCB9450,0xA2663A),(0x7E8C40,0x98A24C,0x687838),(0xC79C48,0xD8B25C,0xB08640),(0x9A4C3C,0xB06248,0x7E3C36),(0x74903E,0x8EA64A,0x9CA04A)]
def trunk(rng,h,r,col,br,lean=.12):
    pts=[V(0,-.05,0),V(0,.12,0)]+[V(lean*np.sin(i*1.1+rng.random())*i/3,h*i/3,lean*np.cos(i*.9+rng.random())*i/3) for i in(1,2,3)];o=[rod(RG,pts,[r*1.75,r*1.15,r*.95,r*.8,r*.55],[col,col,tuple_mix(col,1.12),col],B,7,crease=30)]
    for i in range(4): a=i*1.57+rng.random();d=V(np.cos(a),0,np.sin(a));o.append(rod(RG,[d*r*.6+V(0,.16,0),d*r*1.9+V(0,.05,0),d*r*3.+V(0,-.06,0)],[r*.6,r*.42,r*.1],col,B,5,crease=30))
    for c,R_ in br: o.append(rod(RG,[pts[3]*.85,(pts[3]+c)/2+V(0,.05,0),c],[r*.6,r*.42,r*.15],col,B,5,crease=30))
    return o
def birch(rng,h,br):
    """белый ствол с тёмными чёрточками, тонкие ветви"""
    w=0xE9E4DA;d=0x4A4244;pts=[V(0,-.05,0),V(.01,.14,0),V(.03,h*.30,.02),V(.05,h*.55,.02),V(.04,h*.8,0),V(.06,h,0)];o=[rod(RG,pts,[.20,.125,.105,.092,.078,.05],[tuple_mix(w,.72),w,w,tuple_mix(w,.96),w],B,8,crease=30)]
    for k in range(15):
        y=.10+(h*.92-.10)*(k+rng.random())/15;a=rng.uniform(0,6.28);c=V(*(np.interp(y,[p[1] for p in pts],[p[j] for p in pts]) for j in range(3)));r=np.interp(y,[.14,h],[.127,.052]);q=[c+V(np.cos(a+z),0,np.sin(a+z))*r*(1.05 if abs(z)<.5 else .9)+V(0,.012*np.sin(k),0) for z in(-.62,0,.62)];o.append(rod(RG,q,[.004,.017,.004],d,B,4))
    for i in range(4): a=i*1.57+rng.random();e=V(np.cos(a),0,np.sin(a));o.append(rod(RG,[e*.08+V(0,.12,0),e*.24+V(0,.03,0),e*.36+V(0,-.06,0)],[.075,.05,.012],tuple_mix(w,.62),B,5,crease=30))
    for c in br: o.append(rod(RG,[pts[3]*.95,(pts[3]+c)/2+V(0,.06,0),c],[.045,.03,.012],tuple_mix(w,.86),B,5,crease=30))
    return o
def tree(i):
    """пять пород: рыжий клён, красный клён, берёза, багряный дуб, липа"""
    rng=np.random.default_rng(100+i);cols=AUT[i%5];s=S();h=(1.72,1.95,2.50,1.80,1.85)[i]
    bl=[[(V(0,h+.55,0),(.90,.72,.88)),(V(.72,h+.08,.22),(.60,.50,.58)),(V(-.66,h+.16,-.25),(.64,.52,.60)),(V(.05,h+.02,-.62),(.55,.44,.52)),(V(-.12,h+.10,.66),(.55,.45,.50))],
        [(V(.1,h+.85,0),(.70,.64,.68)),(V(-.45,h+.25,.2),(.70,.52,.64)),(V(.62,h+.22,-.18),(.62,.50,.60)),(V(.12,h+.05,.62),(.52,.42,.48))],
        [(V(.04,h+.80,0),(.44,.50,.44)),(V(.10,h+.26,.08),(.62,.54,.60)),(V(-.34,h-.12,.18),(.50,.42,.48)),(V(.44,h-.16,-.18),(.48,.42,.48)),(V(.0,h-.22,-.42),(.42,.34,.40))],
        [(V(-.05,h+.48,.05),(.88,.62,.86)),(V(.80,h+.16,-.10),(.70,.52,.66)),(V(.42,h-.02,.66),(.62,.46,.56)),(V(-.80,h+.08,.18),(.66,.50,.62)),(V(-.30,h+.02,-.70),(.62,.46,.56))],
        [(V(-.05,h+1.02,-.05),(.56,.52,.54)),(V(-.30,h+.42,.10),(.74,.56,.72)),(V(.46,h+.46,-.10),(.64,.54,.62)),(V(.36,h+.02,.44),(.56,.44,.52)),(V(-.52,h+.02,-.30),(.58,.44,.54))]][i]
    s.mesh(birch(rng,h+.3,[c for c,r in bl[2:5]]) if i==2 else trunk(rng,h+.2,(.15,.14,0,.18,.15)[i],(0x5E4334,0x5A3F36,0,0x54402F,0x625040)[i],[(c,r) for c,r in bl[1:4]]),.5);crown(s,bl,cols,rng,puff=(.42,.38,.34,.42,.40)[i],L=(.23,.24,.18,.22,.21)[i],W=(.33,.32,.30,.31,.31)[i],kind=('heart','heart','oval','oval','oval')[i]);return s.save(f'tree{i}')
def bough(s,p,d,L,W,droop,col,k,sway,snow=None,turn=0.,lift=.0,teeth=3,tip=None):
    """еловая лапа: ребро посередине, по краям зубцы, конец свисает. snow — цвета подушки снега сверху: край и верх; col — цвет хвои, k — свет, tip — цвет молодых концов"""
    tint=lambda t,g:(col if tip is None else col*(1-g*t*t)+tip*(g*t*t))*k
    x=np.cross(d,V(0,1,0));x/=np.linalg.norm(x);x=x*np.cos(turn)+V(0,1,0)*np.sin(turn);nn=d*.45+V(0,.85,0)
    ax=lambda t:p+d*L*t*(1-.10*t)+V(0,lift*L*t-droop*L*t**1.7,0);wd=lambda t:W*np.interp(t,[0,.16,.42,.72,1],[.35,.80,1.,.70,.05]);T=np.linspace(0,1,teeth+2);v=[];c=[];n=[];w=[]
    for t in T: v.append(ax(t)+V(0,.030,0));c.append(tint(t,.45)*(.50+.66*t));n.append(nn);w.append(1-sway*(.25+.75*t))
    f=[];q=len(T)
    for sg in(1,-1):
        o=len(v)
        for j in range(teeth+1): # впадина и зубец по очереди, зубцы смотрят к концу лапы
            t=T[j]+.03;v.append(ax(t)+x*sg*wd(t)*.56-V(0,.02,0));c.append(tint(t,.30)*(.46+.54*t));n.append(nn+x*sg*.35);w.append(1-sway*(.25+.75*t))
            if j<teeth: t=T[j]+.40;v.append(ax(t)+x*sg*wd(T[j]+.17)-V(0,.045,0));c.append(tint(min(t,1),.75)*(.86+.50*t));n.append(nn+x*sg*.45);w.append(1-sway*(.25+.75*t))
        for j in range(teeth+1): m=o+2*j;g=[[j,m,j+1]]+([[j+1,m,m+2],[m,m+1,m+2]] if j<teeth else []);f+=[r if sg>0 else r[::-1] for r in g]
    s.add(v,n,[np.clip(z,0,1) for z in c],w,f)
    if snow is None: return
    lo,hi=snow;A,B_=.08,.80;U=np.linspace(A,B_,4);v=[];c=[];n=[];w=[];f=[]
    for j,t in enumerate(U): v.append(ax(t)+V(0,.09+.085*np.sin((j+.6)/4.2*np.pi),0));c.append(hi);n.append(V(0,1,0)+d*(.25*(j-1)));w.append(1-sway*(.25+.75*t))
    for sg in(1,-1):
        for j,t in enumerate(U): z=(.62,.94,.98,.74)[j];v.append(ax(t)+x*sg*wd(min(t,.8))*z+V(0,.012,0));c.append(lo*(.90+.10*t));n.append(V(0,.55,0)+x*sg*.8+d*(.25*(j-1)));w.append(1-sway*(.25+.75*t))
        o=4 if sg>0 else 8
        for j in range(3): g=[[j,o+j,o+j+1],[j,o+j+1,j+1]];f+=[r if sg>0 else r[::-1] for r in g]
    e=len(v);t=.93;v.append(ax(t)+V(0,.020,0));c.append(lo);n.append(V(0,.5,0)+d*.8);w.append(1-sway);f+=[[3,7,e],[11,3,e]];v.append(ax(.02)+V(0,.05,0));c.append(lo*.8);n.append(V(0,1,0));w.append(1-sway*.25);f+=[[0,e+1,4],[0,8,e+1]]
    s.add(v,n,[np.clip(z,0,1) for z in c],w,f)
def fir(name,rng,H,base,T,wide,snow=None,teeth=3,tip=None):
    """ель из ярусов широких лап с зубцами. base — три цвета хвои, snow — цвета подушек снега: край и верх, tip — чем светлеют молодые концы лап"""
    s=S();s.mesh([rod(RG,[V(0,-.05,0),V(0,.12,0),V(.02,H*.5,0),V(0,H*.93,.01)],[.24,.15,.10,.02],0x4E3A2E,B,6,crease=30)],.4)
    for t in range(T):
        u=t/(T-1);y=.66+(H-.92)*u**.94;R_=1.20*(1-u)**.80+.22;n=int(round((7.4-3.2*u)*(1.12 if snow is None else 1)));a0=rng.uniform(0,6.28)
        for lay in range(2):
            m=n if lay==0 else max(3,n-1)
            for k in range(m):
                a=a0+(k+.5*lay)/m*2*np.pi+rng.uniform(-.09,.09);d=V(np.cos(a),0,np.sin(a));L=R_*(1-.27*lay)*(.90+.18*rng.random());col=hx(base[rng.integers(3)]);top=snow and (lay==1 or rng.random()<.80)
                bough(s,V(0,y+.15*lay,0)+d*.04,d,L,(wide-.15*u)*(1.04 if lay==0 else .96),.62-.12*lay-.14*u,col,(.66+.42*u)*(.92+.14*rng.random()+.10*lay),.5*(.3+u*.7),(snow[0]*(.90+.10*u),snow[1]*(.95+.05*u)) if top else None,rng.uniform(-.10,.10),.10,teeth,tip)
    q=V(0,H-.12,0);n=5
    for k in range(n): a=k*2*np.pi/n;d=V(np.cos(a),0,np.sin(a));bough(s,q+V(0,.12,0),d,.20,.10,1.25,hx(base[k%3]),1.15,.5,snow,0,.0,2,tip)
    s.mesh([rod(RG,[q,q+V(0,.17,0),q+V(0,.30,0)],[.055,.042,.004],0xDCE7F2 if snow else base[1],B,5,crease=40)],.2);return s.save(name)
def pine(i): return fir(f'pine{i}',np.random.default_rng(200+i),3.3+.35*(i%2),(0x2F5B47,0x3C6E50,0x28503F),6,.36,None,4,hx(0x7FB070))
def snowpine(i): return fir(f'snowpine{i}',np.random.default_rng(250+i),3.3+.35*(i%2),((0x2C605E,0x35706C,0x265254),(0x2A6652,0x33745C,0x235848))[i%2],6,.38,(hx(0x9DB8D6),hx(0xDCE7F2)))
def bush(i):
    rng=np.random.default_rng(300+i);s=S();cols=[(0x5F7E34,0x7A9940,0x4C6A2C),(0x7C8E38,0x9AA648,0x5F7230),(0x9C6A3C,0xB4844A,0x7E5434)][i];bl=[(V(0,.28,0),(.52,.40,.48)),(V(.38,.20,.16),(.36,.30,.34)),(V(-.34,.18,-.12),(.34,.28,.32))];crown(s,bl,cols,rng,puff=.26,L=.155,W=.30,sw=.35,k0=.44,tone='fall' if i==2 else 'green')
    if i<2:
        for k in range(9): c,r=bl[k%3];a=rng.uniform(0,6.28);u=rng.uniform(.25,1.1);p=np.array(c)+V(np.cos(a)*r[0]*np.cos(u),r[1]*np.sin(u),np.sin(a)*r[2]*np.cos(u))*1.13;m=rock(RG,p,(.05,.05,.05),0xD7263D if i==0 else 0x5B6FD0,B,k,j=.03,sub=0,bev=1.);nn=trimesh.Trimesh(m.v,m.f,process=False).vertex_normals;s.add(m.v,nn,[hx(0xE0304A if i==0 else 0x5B6FD0,.8+.3*z[1]) for z in nn],np.full(len(m.v),.8),m.f)
    return s.save(f'bush{i}')
def boulder(c,h,col,seed,rot=None,cuts=15,wear=1.24,glow=None):
    """валун, отколотый по плоскостям: крупные грани, стёртые светлые рёбра между ними. Возвращает модель и точки верха"""
    from scipy.spatial import HalfspaceIntersection,ConvexHull
    rng=np.random.default_rng(seed);N=fib(cuts);a=rng.uniform(0,6.28);N=np.c_[N[:,0]*np.cos(a)-N[:,2]*np.sin(a),N[:,1],N[:,0]*np.sin(a)+N[:,2]*np.cos(a)]+rng.normal(size=(cuts,3))*.20;N/=np.linalg.norm(N,axis=1)[:,None];D=rng.uniform(.70,.98,cuts)
    P_=np.unique(np.round(HalfspaceIntersection(np.c_[N,-D],np.zeros(3)).intersections,5),axis=0);P_*=np.minimum(1,1.28/np.linalg.norm(P_,axis=1))[:,None]
    # каждую грань чуть сжимаем к её середине: между гранями остаются узкие фаски
    pts=[];
    for n,d in zip(N,D):
        q=P_[np.abs(P_@n-d)<2e-3]
        if len(q)>2: m=q.mean(0);w=q-m;pts+=list(m+w*(1-.075/np.maximum(np.linalg.norm(w,axis=1),.12))[:,None])
    H_=ConvexHull(np.array(pts));v=np.array(pts)[H_.vertices];ix={k:i for i,k in enumerate(H_.vertices)};f=np.array([[ix[k] for k in t] for t in H_.simplices]);nn=H_.equations[:,:3];flip=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*nn).sum(1)<0;f[flip]=f[flip][:,[0,2,1]]
    side=np.abs(nn@N.T-1).min(1)<1e-3;big=(nn@N.T).argmax(1);tint=.90+.20*rng.random(cuts);q=v*np.array(h);q=rot.apply(q) if rot is not None else q;q=q+np.array(c);m=solid(RG,q,f,col,B,0,14);base=hexc(col)
    warm=np.array([1.03,1.,.95]);m.fc=np.clip(np.array([base*tint[g]*(warm if g%3==0 else 1) if ok else base*wear*(.94+.12*rng.random()) for ok,g in zip(side,big)]),0,1);mm=trimesh.Trimesh(q,f,process=False);up=mm.face_normals[:,1]>.5
    m.worn=48
    if glow:                                            # раскалённые щели: светится часть фасок, ближе к земле чаще
        z=mm.triangles_center;w=np.sin(z[:,0]*4.1+seed)+np.sin(z[:,2]*4.7+seed*1.7)+np.sin(z[:,1]*5.3)-(z[:,1]-c[1])/h[1]*.9;hot=~side&(w>glow[2]);m.em[hot]=1;m.fc[hot]=np.array([hexc(glow[0]) if x>glow[2]+.7 else hexc(glow[1]) for x in w])[hot]
    return m,(mm.triangles[up],mm.area_faces[up],mm.face_normals[up])
def tops(R_,big,rng,n,only=None):
    """точки на гранях, которые смотрят вверх и не спрятаны в соседнем камне: место и нормаль"""
    T=[];A=[];N=[];K=[]
    for i,(_,(t,a,nn)) in enumerate(R_):
        if only is None or i in only: T+=list(t);A+=list(a);N+=list(nn);K+=[i]*len(a)
    A=np.array(A);o=[]
    for g in rng.choice(len(A),n,p=A/A.sum()):
        u,w=rng.random(2);u,w=(1-u,1-w) if u+w>1 else (u,w);t=T[g];x=t[0]+(t[1]-t[0])*u+(t[2]-t[0])*w
        if not any((((x-V(*c))/np.array(h))**2).sum()<.62 for j,(c,h,*_) in enumerate(big) if j!=K[g]): o.append((x,N[g],K[g]))
    return o
KEEP=252/255      # метка для trim.py: эти точки не упрощать, у них свои нормали. Качание от неё в один процент не видно
def pad(s,x,nn,r,col,tone,rng,spots,n=8,h=.24):
    """подушка мха: низкий купол с рваным краем. Край темнее и утоплен в камень, макушка светлая.
    Каждая точка ложится на плоскость ближайшего места камня, поэтому подушка огибает его, а не торчит листом"""
    X=np.array([q[0] for q in spots]);Q=np.array([q[1] for q in spots])
    def lay(p,up): j=np.linalg.norm(X[None]-p[:,None],axis=2).argmin(1);return p-Q[j]*(((p-X[j])*Q[j]).sum(1)-up)[:,None]
    u=np.cross(nn,V(.3,.2,.9));u/=np.linalg.norm(u);w=np.cross(nn,u);a=(np.arange(n)+rng.uniform(-.28,.28,n))*2*np.pi/n+rng.uniform(0,6.28);d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w;q=r*rng.uniform(.84,1.16,n)[:,None]
    P=[*lay(x+d*q,np.full(n,-.018)),*lay(x+d*q*.66,r*h*rng.uniform(.70,1.0,n)),x+nn*r*h*1.15];N=[*(d*.55+nn*.8),*(d*.28+nn),nn]
    s.add(P,N,[shade_(col,.72,tone)]*n+[shade_(col,k,tone) for k in rng.uniform(.86,.98,n)]+[shade_(col,1.05,tone)],[KEEP]*(2*n+1),[t for k in range(n) for t in([k,(k+1)%n,n+(k+1)%n],[k,n+(k+1)%n,n+k],[n+k,n+(k+1)%n,2*n])])
def moss(s,rng,spots,n,size,cols,tone,L=.12):
    """мох: n кочек, каждая из нескольких подушек разной величины, прижатых к своему месту на камне; кое-где торчат молодые побеги"""
    C_=[]
    for x,nn,_ in spots:
        if len(C_)<n and all(((x-y)**2).sum()>(size*1.25)**2 for y,*_ in C_): C_.append((x,size*(.75+.6*rng.random()),int(rng.integers(len(cols)))))
    for y,r,hue in C_:
        own=[]
        for x,nn,_ in sorted(spots,key=lambda q:((q[0]-y)**2).sum()):
            q=np.linalg.norm(x-y)/r;k=size*(.62-.30*q)*rng.uniform(.85,1.15)
            if q>1.05: break
            if any(np.linalg.norm(x-z)<(k+l)*.52 for z,l in own): continue
            own.append((x,k));pad(s,x,nn,k,hx(cols[(hue+(len(own)%3==0))%len(cols)]),tone,rng,spots,8 if k>size*.55 else 6)
        for x,k in own[:3]:
            nn=min(spots,key=lambda q:((q[0]-x)**2).sum())[1]
            for _ in range(2): d=nn+rng.normal(size=3)*.45;d/=np.linalg.norm(d);z=np.cross(d,V(rng.normal(),.3,rng.normal()));z/=np.linalg.norm(z)+1e-9;foil(s,x+nn*k*.25,d,z,np.cross(z,d),L*.75,L*.20,hx(cols[hue]),nn,(1-KEEP,)*2,'oval',tone,1.18)
def bark(m,rng,axis,k=.30,n=15):
    """кора: продольные полосы разной светлоты вокруг оси"""
    c=m.v[m.f].mean(1)-m.v.mean(0);u=np.cross(axis,V(.3,.2,.9));u/=np.linalg.norm(u);w=np.cross(axis,u);g=(np.arctan2(c@w,c@u)/(2*np.pi)*n).astype(int)+n;z=1+(rng.random(2*n+2)-.5)*2*k;m.fc=np.clip(m.fc*z[g][:,None],0,1);return m
def cut(p,q,r,rng,cols=(0xD9A66B,0xC08A50,0xE6BC84,0xB67C45)):
    """спил с годовыми кольцами"""
    d=q-p;d/=np.linalg.norm(d);return [rod(RG,[p+d*.012*k,p+d*.012*(k+1)],[r*z]*2,cols[k%len(cols)],B,12,crease=5) for k,z in enumerate((1.,.72,.50,.24))]
def upper(m,rng,n,lim=.45):
    """точки на верхних гранях одной модели"""
    t=trimesh.Trimesh(m.v,m.f,process=False);g=t.face_normals[:,1]>lim;T=t.triangles[g];A=t.area_faces[g];N=t.face_normals[g];o=[]
    for i in rng.choice(len(A),n,p=A/A.sum()): u,w=rng.random(2);u,w=(1-u,1-w) if u+w>1 else (u,w);o.append((T[i][0]+(T[i][1]-T[i][0])*u+(T[i][2]-T[i][0])*w,N[i],0))
    return o
MOSS_=(0x66883A,0x7A9A42,0x587A36);ROPE_=0xCBB083
def stump(i=0):
    rng=np.random.default_rng(5);s=S();body=bark(rod(RG,[V(0,-.05,0),V(0,.06,0),V(0,.20,0),V(0,.40,0),V(0,.46,0)],[.50,.40,.335,.31,.295],[0x5E4334,0x6B4C3A,0x6B4C3A,0x7A5742],B,15,crease=16),rng,V(0,1,0),.24);ms=[body]+cut(V(0,.455,0),V(0,1,0),.272,rng)
    for k in range(6): a=k*1.047+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));e=V(-d[2],0,d[0])*rng.uniform(-.12,.12);ms.append(bark(rod(RG,[d*.24+V(0,.20,0),d*.46+V(0,.075,0)+e*.4,d*.80+V(0,-.05,0)+e],[.115,.085,.02],[0x6B4C3A,0x5E4334],B,7,crease=20),rng,d,.18))
    ms.append(rod(RG,[V(-.05,.44,-.26),V(-.09,.66,-.30),V(-.10,.72,-.31)],[.075,.045,.004],[0x7A5742,0xC08A50],B,5,crease=20))
    ms+=mush(V(.36,.22,.16),.8)+mush(V(.42,.14,.05),.6)+mush(V(.33,.17,.28),.5);s.mesh(ms,.75);moss(s,rng,[x for x in upper(body,rng,500,.05) if x[0][1]<.44 and x[0][0]<.1],5,.20,MOSS_,'green',.10);return s.save('stump0')
def log(i=0):
    """поваленный ствол: кора полосами, спил с кольцами, сук, мох ковром и грибы"""
    rng=np.random.default_rng(15);s=S();pts=[V(-.82,.17,.02),V(-.45,.185,.05),V(0,.20,.05),V(.42,.185,.0),V(.80,.165,-.06)];body=bark(rod(RG,pts,[.185,.205,.215,.20,.175],[0x5E4334,0x6B4C3A,0x5E4334,0x6B4C3A],B,13,crease=16),rng,V(1,0,0),.26);ms=[body]+cut(V(.795,.165,-.06),V(1.6,.15,-.18),.158,rng)+cut(V(-.815,.17,.02),V(-1.6,.17,-.02),.165,rng)
    ms+=[rod(RG,[V(-.1,.28,.05),V(-.03,.46,.18),V(.03,.60,.30)],[.07,.045,.015],[0x5E4334,0x7A5742],B,6,crease=25),rod(RG,[V(.45,.26,-.08),V(.52,.38,-.20)],[.055,.04],0x5E4334,B,6,crease=25),rod(RG,[V(.52,.38,-.20),V(.527,.39,-.21)],[.034,.034],0xD9A66B,B,6)]+mush(V(-.35,.37,.10),.9,0xE8DCC0)+mush(V(-.22,.39,.02),.7,0xE8DCC0)+mush(V(-.29,.36,-.05),.5,0xE8DCC0)
    s.mesh(ms,.7);moss(s,rng,upper(body,rng,420,.35),3,.27,MOSS_,'green',.12);return s.save('log')
def lathe(p,rh,cols,n,ph=0.,em=0,crease=60,lean=(0,0)):
    """тело вращения: пары радиус и высота, цвет каждого пояса"""
    q=np.arange(n)*2*np.pi/n+ph;top=max(h for _,h in rh);m=loft(RG,[np.c_[p[0]+np.cos(q)*r+lean[0]*h/top,np.full(n,p[1]+h),p[2]+np.sin(q)*r+lean[1]*h/top] for r,h in rh],cols,B,crease=crease);m.em[:]=em;return m
def mush(p,k=1.,col=0xD9482A,n=9):
    """гриб: ножка с утолщением, выгнутая шляпка с подвёрнутым краем и светлым исподом. У красных белые крапины"""
    p=np.array(p,float);red=hexc(col)[0]>.7 and hexc(col)[1]<.45;hi=tuple_mix(col,1.16);o=[lathe(p,((.040*k,0),(.030*k,.035*k),(.021*k,.13*k)),[0xE4D2B0,0xF6EBD2],6,crease=70),
        lathe(p,((.026*k,.128*k),(.084*k,.112*k),(.100*k,.130*k),(.092*k,.158*k),(.060*k,.194*k),(.016*k,.212*k)),[0xD9BE96,tuple_mix(col,.70),tuple_mix(col,.92),col,hi],n if k>.7 else 7,k*9,crease=70)]
    if red and k>.7:
        P=[(0,.99)]+[(a,q) for a,q in zip(np.arange(5)*1.2566+k*7,(.62,.66,.58,.64,.60))]
        for j,(a,q) in enumerate(P):      # крапина лежит на шляпке: пятиугольник чуть выше кожи
            up=q>.9;r=0 if up else .072*k;h=.216*k if up else .184*k;nn=V(0,1,0) if up else V(np.cos(a)*.72,.70,np.sin(a)*.72);x=np.cross(nn,V(.3,0,1));x/=np.linalg.norm(x);y=np.cross(nn,x);c=p+V(np.cos(a)*r,h,np.sin(a)*r)+nn*.004*k;z=(.022 if up else .017+.004*(j%2))*k;w=np.arange(5)*1.2566+j
            v=np.array([c+(x*np.cos(b)+y*np.sin(b))*z for b in w]);f=[[0,1,2],[0,2,3],[0,3,4]];f=f if np.cross(v[1]-v[0],v[2]-v[0])@nn>0 else [g[::-1] for g in f];o.append(M(v,f,np.tile(hexc(0xFFF6E6),(3,1)),wrow(RG,5,B),None,5))
    return o
def bloom(s,c,nn,r,n,col,mid,rows=1,cup=.25,edge=1.14,root=.72,sw=.5,wide=1.,turn=0.,heart=.30):
    """цветок: c середина, nn куда смотрит, r радиус, n лепестков в ряду, cup насколько чаша закрыта. Лепесток скруглён: у корня темнее, край светлее"""
    nn=np.array(nn,float);nn/=np.linalg.norm(nn);x=np.cross(nn,V(.21,.1,1));x/=np.linalg.norm(x);y=np.cross(nn,x);col=np.array(col) if not np.isscalar(col) else hexc(col)
    for q in range(rows):
        k=1-.34*q;cu=cup+.42*q
        for j in range(n):
            a=(j+.5*q)*2*np.pi/n+turn;d=x*np.cos(a)+y*np.sin(a);t=np.cross(nn,d);w=r*k*np.sin(np.pi/n)*1.04*wide;at=lambda u,v:c+d*r*k*u*(1-.35*cu*u)+t*w*v+nn*r*k*(cu*u**1.6+.06*q);b=(1-.12*q)*(.95+.10*(j%2))
            s.add([at(.10,0),at(.62,-1.),at(.98,-.46),at(.98,.46),at(.62,1.)],[nn*.8+V(0,.5,0)-d*.25*cu]*5,[np.clip(col*g*b,0,1) for g in(root,.96,edge,edge,1.04)],[1-sw]*5,[[0,1,2],[0,2,3],[0,3,4]])
    if mid is not None:
        w=np.arange(6)*1.0472+turn;h=r*heart;v=[c+nn*(h*.75+r*cup*.18)]+[c+(x*np.cos(b)+y*np.sin(b))*h+nn*r*.05 for b in w];m=hexc(mid);s.add(v,[nn]+[nn*.5+x*np.cos(b)+y*np.sin(b) for b in w],[np.clip(m*1.12,0,1)]+[m*.80]*6,[1-sw]*7,[[0,i+1,(i+1)%6+1] for i in range(6)])
def tent():
    s=S();ms=[];C=(0xB8703C,0xA9612F,0xC27C46);ST=0xE2C48C
    for sg in(-1,1):       # скат: конёк вдоль Z, между кольями полотно провисает, внизу подвёрнутый край
        def P(u,v,sg=sg): z=-1.18+2.36*u;t=min(1,v/.93);k=np.sin(np.pi*u);h=abs(np.sin(np.pi*u*2.5));return V(sg*(1.24*t**1.14+(.16 if v>.93 else 0)+.05*h*t),max(.035,1.74*(1-t)+.05-.13*np.sin(np.pi*t)*(.35+.65*k)-.05*k*(1-t)),z*(1+.07*t))
        ms.append(cloth(P,15,7,lambda u,v:0x7E4A28 if v>.86 else ST if .66<v<.74 or abs(u-.5)<.04 else C[int(u*5)%3],.42,shade=lambda u,v:(1.10-.34*v**2)*(1-.16*(abs(np.sin(np.pi*u*2.5))<.2)),crease=70))
        ms+=[patch(P,.24 if sg<0 else .78,.42,.075,.10,0x7E8C4E if sg<0 else 0x5E7E9A,8*sg),patch(P,.66 if sg<0 else .30,.56,.055,.07,0xD9A05A,-12)]
    for z in(-1.17,1.17):      # пологи: передний раскрыт, задний зашнурован
        fr=z<0
        for sg in(-1,1):
            def P(u,v,sg=sg): e=(.34*v**1.5 if fr else 0);x0=1.20*v**1.14;return V(sg*(x0*(1-u)+e*u),1.68*(1-v)+.03,z*(1+.03*v)-(.12*np.sin(u*np.pi)*v if fr else .02*np.sin(u*9)*v)*np.sign(1))
            ms.append(cloth(P,4,5,lambda u,v:0xE2C48C if fr and u>.72 else 0x9C5A30,.5,out=lambda p:V(0,.05,z),shade=lambda u,v:1.06-.30*v+.10*np.sin(u*9)))
    ms.append(M(np.array([V(-1.0,.04,-.9),V(1.0,.04,-.9),V(0,1.5,-.9)]),[[0,2,1]],hexc(0x24160F)[None],wrow(RG,3,B),None,5))
    for z in(-1.2,1.2): ms.append(rod(RG,[V(.05,-.02,z),V(-.03,1.95,z)],[.045,.035],0x5B3B2E,B,6))
    ms.append(rod(RG,[V(0,1.76,-1.35),V(0,1.76,1.35)],[.035,.035],0x5B3B2E,B,6))
    for sg in(-1,1):
        for z in(-.9,.9): ms.append(rod(RG,[V(sg*1.18,.15,z),V(sg*1.6,.02,z*1.1)],[.012,.012],0xE9DCC0,B,4));ms.append(rod(RG,[V(sg*1.58,-.05,z*1.1),V(sg*1.63,.14,z*1.1)],[.03,.02],0x5B3B2E,B,5))
    s.mesh(ms,.7,dist=.9);return s.save('tent0')
def cart():
    s=S();w=0x7A4E2D;d=0x5B3A21;ms=[loftbox3(RG,V(0,.52,0),V(.72,.04,.42),w,B)]
    for sg in(-1,1):
        for k in range(3): ms.append(loftbox3(RG,V(0,.63+.115*k,sg*(.42+.02*k)),V(.74+.02*k,.048,.022),w if k%2 else 0x8A5B36,B))
        for x in(-.62,0,.62): ms.append(loftbox3(RG,V(x,.72,sg*.47),V(.035,.21,.022),d,B))
        for k in range(3): ms.append(loftbox3(RG,V(sg*(.74+.02*k),.63+.115*k,0),V(.022,.048,.42),0x8A5B36 if k%2 else w,B))
        a=np.arange(14)*2*np.pi/14
        o=np.array([[np.c_[np.cos(a)*r,np.sin(a)*r+.37,np.full(14,sg*.56+z)]] for r,z in((.37,-.04),(.37,.04),(.29,.04),(.29,-.04),(.37,-.04))])[:,0];ms.append(loft(RG,list(o),[d,0x59616F,d,d],B,cap=False,crease=30));ms.append(rod(RG,[V(0,.37,sg*.49),V(0,.37,sg*.64)],[.08,.06],d,B,8))
        for k in range(4): q=k*np.pi/4;e=V(np.cos(q)*.32,np.sin(q)*.32,0);ms.append(rod(RG,[V(0,.37,sg*.56)-e,V(0,.37,sg*.56)+e],[.022,.022],w,B,4))
        ms.append(rod(RG,[V(.74,.54,sg*.30),V(1.35,.30,sg*.24)],[.035,.028],d,B,5))
    for k,(x,z,r,c) in enumerate(((-.40,.05,.27,0xC9A15A),(.05,-.08,.29,0xB58945),(.42,.10,.25,0xD0AE6E),(-.12,.18,.22,0xA97E3E))): ms.append(sculpt(RG,[ell((x,.80,z),(r,r*.80,r*.9),c,B,k=.03),ell((x,.80+r*.78,z),(.07,.06,.07),c,B,k=.03)],.05,160,noise=.012,nf=9));ms.append(rod(RG,[V(x-.05,.80+r*.72,z),V(x+.05,.80+r*.74,z)],[.05,.05],0x7A3A2A,B,5))
    s.mesh(ms,.75,dist=.6);return s.save('cart0')
def block(rng,c,h,col,bev=.035,chip=.35,rot=None,buried=False):
    """тёсаный камень: рёбра стёрты и круглятся на свету, у части углов сколы. Тон грани неровный: низ сырой и темнее, верх
    посветлее, посередине грани вмятина от резца"""
    from scipy.spatial import ConvexHull
    h=np.array(h,float);bev=min(bev,h.min()*.6);p=[]
    for x in(-1,1):
        for y in(-1,1):
            for z in(-1,1):
                s=np.array([x,y,z],float);k=bev*(rng.uniform(2.2,3.6) if rng.random()<chip else rng.uniform(.8,1.3))
                for a in range(3): q=s*h;q=q-s*k;q[a]=s[a]*h[a];p.append(q)
    p=np.array(p);H=ConvexHull(p);v=p[H.vertices];ix={k:i for i,k in enumerate(H.vertices)};f=np.array([[ix[k] for k in t] for t in H.simplices]);nn=H.equations[:,:3]
    if buried: k=nn[:,1]>-.9;f=f[k];nn=nn[k]      # низ камня в кладке не виден
    fl=(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*nn).sum(1)<0;f[fl]=f[fl][:,[0,2,1]];big=np.abs(nn).max(1)>.985
    b=hexc(col)*rng.uniform(.88,1.10);r2=np.random.default_rng(int(abs(b.sum()*1e6+h.sum()*1e5+len(f)))%2**31)
    F=[];K=[];tone=lambda q,n:(.90+.14*np.clip((q[1]/h[1]+1)/2,0,1)*(1 if n[1]<.9 else .5)+(.13 if n[1]>.9 else 0))*r2.uniform(.955,1.045);vt=[tone(q,V(0,0,0)) for q in v];v=list(v)
    for a,sg in((k,x) for k in range(3) for x in(-1,1)):             # большие грани: веер от вмятины
        o=[i for i in range(len(f)) if big[i] and nn[i][a]*sg>.98];e=sorted({int(j) for i in o for j in f[i]})
        if not o: continue
        w=sum(p_ for p_ in (v[j] for j in e))/len(e);u=[k for k in range(3) if k!=a];q=w.copy();q[u]+=r2.uniform(-.28,.28,2)*h[u];q[a]-=sg*min(.012,h[a]*.12)
        e.sort(key=lambda j:np.arctan2(v[j][u[1]]-q[u[1]],v[j][u[0]]-q[u[0]]));m=len(v);v.append(q);n=np.zeros(3);n[a]=sg;t0=tone(q,n)*.955;top=.10 if n[1]>.9 else 0
        for j,j2 in zip(e,e[1:]+e[:1]):
            t=[m,j,j2];t=t if np.cross(v[j]-q,v[j2]-q)@n>0 else [m,j2,j];F.append(t);K.append([t0]+[vt[x]+top for x in t[1:]])
    for i,t in enumerate(f):
        if not big[i]: F.append(list(t));K.append([vt[x]*1.13 for x in t])
    v=np.array(v);v=v if rot is None else rot.apply(v);m=solid(RG,v+V(*c),np.array(F),col,B,0,12);K=np.array(K);m.fc=np.clip(b*K.mean(1)[:,None],0,1);m.cc=np.clip(b*K[...,None],0,1);m.worn=62;return m
def timber(rng,pts,rs,cols=(0x6B4C3A,0x5E4334),n=11,k=.26):
    """бревно в коре: борозды идут вдоль ствола"""
    pts=np.array(pts,float);d=np.gradient(pts,axis=0);g=1+(rng.random(n)-.5)*.16;g[::3]*=.92;R_=[]
    for p,r,t in zip(pts,rs,d): q=ring(p,1.,n,t);R_.append(p+(q-p)*(r*g)[:,None])
    a=pts[-1]-pts[0];return bark(loft(RG,R_,list(cols),B,crease=20),rng,a/np.linalg.norm(a),k)
def course(rng,y,h,depth,n,cols,L=1.16,bev=.03,chip=.45,shift=0):
    """ряд кладки вдоль z: n камней разной длины на звено, края звена ровные"""
    q=np.r_[0,np.sort((np.arange(1,n)+rng.uniform(-.16,.16,n-1))/n),1]*L-L/2
    return [block(rng,(rng.uniform(-.012,.012),y+h/2,(a+b)/2),(depth*rng.uniform(.96,1.04),h/2-.005,(b-a)/2-.005),cols[(k*3+shift)%len(cols)],bev,chip,None,True) for k,(a,b) in enumerate(zip(q[:-1],q[1:]))]
def post(i):
    """кол лесной ограды: кора, затёсанное остриё, верёвка к соседям"""
    rng=np.random.default_rng(500+i);h=1.5+.22*i;c=((0x6B4C3A,0x5E4334),(0x5F4030,0x6F4B35),(0x7A5742,0x6B4C3A))[i];s=S();body=timber(rng,[V(0,-.06,0),V(.01,h*.5,.01),V(0,h,0)],[.27,.25,.235],c,9);ms=[body]
    n=6;R1=ring(V(0,h-.02,0),.225,n,turn=i);R2=ring(V(.02,h+.46,0),.030,n,turn=i);m=loft(RG,[R1,R2],0xD6AE7A,B,crease=8);m.fc=np.clip(m.fc*rng.uniform(.80,1.10,len(m.f))[:,None],0,1);ms.append(m)      # каждый удар топора своего тона
    ms+=[rod(RG,[V(-.31,h*.62+d,.225),V(0,h*.62+d-.03,.262),V(.31,h*.62+d,.225)],[.030]*3,ROPE_ if d else tuple_mix(ROPE_,.86),B,4) for d in(0,.062)]
    if i==2: ms.append(rod(RG,[V(.16,h*.80,.12),V(.32,h*.92,.20),V(.38,h*1.02,.22)],[.06,.045,.010],[c[0],0xC08A50],B,5,crease=20))
    s.mesh(ms,.55)
    if i<2: moss(s,rng,[x for x in upper(body,rng,60,-.2) if x[0][1]<.5][:14],3,.20,MOSS_,'green',.10)
    return s.save(f'post{i}')
def grass():
    """плитка травы 4x4 м; корни идут в сетке, высоту и цвет задаёт карта земли в шейдере"""
    out=[]
    for q in range(2):
        rng=np.random.default_rng(800+q);s=S();cl=rng.uniform(-2,2,(150,2))
        for cx,cz in cl:
            hh=rng.uniform(.75,1.25)
            for k in range(6):
                a=rng.uniform(0,6.28);p=V(cx+rng.normal()*.10,0,cz+rng.normal()*.10);h=.30*hh*rng.uniform(.7,1.3);w=.034*rng.uniform(.8,1.3);yaw=rng.uniform(-.9,.9);x=V(np.cos(yaw),0,np.sin(yaw));l=V(np.cos(a),0,np.sin(a))*h*rng.uniform(.15,.6);br=rng.uniform(.80,1.2)
                s.add([p-x*w,p+x*w,p+l+V(0,h,0)],[V(0,1,0)]*3,[V(.58,.58,.58)*br,V(.58,.58,.58)*br,V(1,1,1)*br*.82],[1,1,0],[[0,1,2]])
        s.c=[np.clip(c,0,1) for c in s.c];out.append(s.save(f'grass{q}'))
    return out
def decor():
    o=[]
    for n,c,ms_ in(('pebbles',0x9A8F88,None),):
        s=S();rng=np.random.default_rng(6);ms=[]
        for k in range(6): a=k*2.4;r=.46*np.sqrt((k+.4)/6);z=rng.uniform(.06,.13);ms.append(boulder((np.cos(a)*r,z*.34,np.sin(a)*r),(z,z*.66,z*.86),tuple_mix(c,rng.uniform(.8,1.1)),90+k,E(0,k*50,0),cuts=12,wear=1.1)[0])
        s.mesh(ms,.5,moss=ms_);o.append(s.save(n))
    o.append(log())
    s=S();rng=np.random.default_rng(9);ms=[]     # каменное кольцо очага и дрова
    for i in range(11): a=i*2*np.pi/11;ms.append(rock(RG,V(np.cos(a)*.74,.09,np.sin(a)*.74),(.21,.17,.18),tuple_mix(0x868A8C,rng.uniform(.8,1.12)),B,i+3,E(0,-np.degrees(a),0),j=.14,sub=1))
    for i in range(6): a=i*1.047+.3;d=V(np.cos(a),0,np.sin(a));ms.append(rod(RG,[d*.62+V(0,.06,0),d*.12+V(0,.42,0)],[.075,.062],[0x4E3327],B,6,crease=30));m=rod(RG,[d*.16+V(0,.38,0),d*.06+V(0,.47,0)],[.066,.05],0xFF8A2E,B,6);m.em[:]=1;ms.append(m)
    m=rock(RG,V(0,.05,0),(.52,.07,.52),0xFF6A1E,B,77,j=.1,sub=2);m.em[:]=.9;ms.append(m);s.mesh(ms,.7);o.append(s.save('hearth'))
    return o
def shots():
    o=[];A=V(0,0,1)
    def arrow(n,shaft,head,feather,L=.8,gl=0):
        s=S();ms=[rod(RG,[-A*L*.5,A*L*.42],[.022,.022],shaft,B,5),rod(RG,[A*L*.38,A*L*.42,A*L*.62],[.02,.065,.002],head,B,4,em=gl)]
        for q in(V(1,0,0),V(0,1,0)): e=-A*L*.5;t=np.array([e,e+A*.20,e+q*.09-A*.03,e-q*.09-A*.03]);ms.append(M(t,[[0,1,2],[0,2,1],[0,1,3],[0,3,1]],np.tile(hx(feather),(4,1)),wrow(RG,4,B),np.full(4,gl*.6),5))
        s.mesh(ms,.1);o.append(s.save(n))
    arrow('shot_lisa',0x9A6B42,0xE9F1F7,0xE4572E);arrow('shot_klyk',0x3A3F49,0xCFE0EE,0xB64336,.62);arrow('shot_imp_archer',0x2E2529,0xFF8A3C,0xFF7A2A,.8,.9)
    for n,c,c2 in(('shot_veresk',0x7BF29A,0xE6FFEA),('shot_sever',0x9FE8FF,0xFFFFFF),('shot_spirit',0x6FC4FF,0xDDF6FF)):
        s=S();ms=[]
        if n=='shot_veresk':
            ms.append(rock(RG,V(0,0,.05),(.17,.17,.2),c2,B,3,j=.05,sub=2,bev=1.));[ms.append(rod(RG,[V(.13*np.cos(a),.13*np.sin(a),.1),V(.2*np.cos(a+.6),.2*np.sin(a+.6),-.15),V(.08*np.cos(a+1.3),.08*np.sin(a+1.3),-.5)],[.03,.045,.002],c,B,4)) for a in(0,2.1,4.2)]
        else: ms+=[crystal(RG,-A*.35,A,.95,.10,c2,B,6),*[crystal(RG,V(.05*np.cos(a),.05*np.sin(a),-.1),V(np.cos(a)*.5,np.sin(a)*.5,-1),.42,.05,c,B,5) for a in(0,1.57,3.14,4.71)]]
        m=M.join(ms);m.em[:]=.85;s.mesh(m,.1);o.append(s.save(n))
    return o
def detail():
    """бесшовная фактура: красный — трава, зелёный — тропа с камешками, синий — снег и камень"""
    N=512;rng=np.random.default_rng(12);ch=[]
    def canvas(bg): return Image.new('L',(N*3,N*3),bg)
    def wrap(im): a=np.asarray(im.crop((N,N,2*N,2*N)).convert('F'));return a
    def put(d,fn,x,y):
        for ox in(0,N,2*N):
            for oy in(0,N,2*N): fn(d,x+ox,y+oy)
    im=canvas(96);d=ImageDraw.Draw(im)
    for i in range(2600):
        x,y=rng.uniform(0,N,2);h=rng.uniform(10,26);a=rng.uniform(-.6,.6);w=rng.uniform(1.6,3.6);k=i/2600;g=int(np.clip(70+k*95+rng.normal()*22,30,235));put(d,lambda d,X,Y:d.polygon([(X-w,Y),(X+w,Y),(X+np.sin(a)*h,Y-np.cos(a)*h)],fill=g),x,y)
    ch.append(wrap(im.filter(ImageFilter.GaussianBlur(.5))))
    im=canvas(128);d=ImageDraw.Draw(im)
    for i in range(1500): x,y=rng.uniform(0,N,2);r=rng.uniform(2,16);g=int(128+rng.normal()*9);put(d,lambda d,X,Y:d.ellipse([X-r*1.5,Y-r,X+r*1.5,Y+r],fill=g),x,y)
    im=im.filter(ImageFilter.GaussianBlur(3));d=ImageDraw.Draw(im)
    for i in range(150):
        x,y=rng.uniform(0,N,2);r=rng.uniform(2.5,8)*(1.5 if i%9==0 else 1);g=int(rng.uniform(138,190));ps=[(np.cos(t)*r*rng.uniform(.8,1.2)*1.2,np.sin(t)*r*rng.uniform(.75,1.1)*.85) for t in np.linspace(0,6.283,8)[:-1]]
        def f(d,X,Y): d.polygon([(X+a_+1.5,Y+b_+2.6) for a_,b_ in ps],fill=84);d.polygon([(X+a_,Y+b_) for a_,b_ in ps],fill=g);d.polygon([(X+a_*.6-1,Y+b_*.55-1.4) for a_,b_ in ps],fill=min(255,g+24))
        put(d,f,x,y)
    ch.append(wrap(im.filter(ImageFilter.GaussianBlur(.6))))
    im=canvas(132);d=ImageDraw.Draw(im)
    for i in range(420): x,y=rng.uniform(0,N,2);r=rng.uniform(8,46);g=int(132+rng.normal()*13);put(d,lambda d,X,Y:d.ellipse([X-r*1.9,Y-r*.62,X+r*1.9,Y+r*.62],fill=g),x,y)
    im=im.filter(ImageFilter.GaussianBlur(7));d=ImageDraw.Draw(im)
    for i in range(240): x,y=rng.uniform(0,N,2);put(d,lambda d,X,Y:d.ellipse([X-1.3,Y-1.3,X+1.3,Y+1.3],fill=205),x,y)
    ch.append(wrap(im.filter(ImageFilter.GaussianBlur(.7))))
    a=np.stack(ch,-1);a=np.clip(a-a.mean((0,1))+128,0,255).astype('u1');Image.fromarray(a).save(f'{OUT}/env/detail.png');return 'detail',[int(a[...,i].std()) for i in range(3)]
# частицы рисует motes.py
if __name__=='__main__':
    import os;os.makedirs(f'{OUT}/env',exist_ok=True);J=[(tree,(i,)) for i in range(5)]+[(pine,(i,)) for i in range(2)]+[(snowpine,(i,)) for i in range(2)]+[(bush,(i,)) for i in range(3)]+[(f,()) for f in(stump,tent,cart,grass,decor,shots,detail)]+[(post,(i,)) for i in range(3)]
    if sys.argv[1:]: J=[j for j in J if j[0].__name__ in sys.argv[1:]]
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(f,*a) for f,a in J]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1200:])
