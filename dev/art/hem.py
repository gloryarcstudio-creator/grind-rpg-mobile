"""Полы, юбки и фартуки, которые не пропускают ногу. Ткань у пояса держится за таз, и в боевой стойке поднятое бедро выходило сквозь неё.
Здесь каждая точка ткани, под которой есть нога, проверяется во всех движениях этого бойца и получает ровно столько веса от ноги, сколько нужно, чтобы бедро не вышло наружу.
Соседние точки ткани тянутся следом, поэтому полотно не ломается.
hem.py [ИМЕНА] правит веса в art/models на месте, без имён берёт всех из WEAR. Порядок после пересборки человека: его скрипт, lean.py, hem.py, lean.py again, press.py.
Дважды на одну и ту же модель не запускать: слои одежды разойдутся ещё раз. hem.py look [ИМЕНА] только считает."""
import re,sys,os
import numpy as np,trimesh
from concurrent.futures import ProcessPoolExecutor
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix,coo_matrix
from scipy.sparse.csgraph import connected_components as cc
import lean
from moves import name
from sculpt import R
import struct
HUM='models/human.anim.bytes';CODE='../UnityProject/Assets/Scripts/Game/Models.cs'
HOLD='folk_miron folk_rada folk_kuzma folk_savva'.split()     # у кого на поясе сумка, рог, молот, ключи или фонарь: мелкая вещь, что висит на тазе целиком, так на нём и остаётся и не гнётся вместе с полой
WEAR='''bandit bonearcher bowman brute butcher chief dw_hewer dw_kid dw_wife folk_kuzma folk_marta folk_miron folk_rada folk_savva folk_toivo folk_zarina frost goblin graveguard
 hero_bulat hero_grom hero_iskra hero_klyk hero_lisa hero_mara hero_sever hero_veresk hero_vikhr hero_voron hero_yara hero_zola hunter imp imp_archer necro pyro raider robber skeleton smith stoker tomb zealot'''.split()
LAYERS='zealot dw_hewer hero_zola hero_mara hero_vikhr frost necro folk_zarina bowman smith tomb'.split()     # у кого одежда в несколько слоёв и они почти касались: их надо развести
SOFT=('Body','Hips','Abdomen','Torso')
def bones(b):
    """кости модели в мерке файла: имена, родители, сдвиги, повороты"""
    o=4;_,o=name(b,o);height,rs=struct.unpack_from('<ff',b,o);o+=8;n=b[o];o+=1;N=[];P=[];L=[];Q=[]
    for _ in range(n):
        k,o=name(b,o);par,fl=struct.unpack_from('<bB',b,o);o+=2;L.append(struct.unpack_from('<3f',b,o));Q.append(struct.unpack_from('<4f',b,o+12));o+=28+(28 if fl&2 else 0);N.append(k);P.append(par)
    return N,P,np.array(L),np.array(Q),rs
def clips(f):
    b=open(f,'rb').read();n=b[4];o=5;N=[]
    for _ in range(n): k,o=name(b,o);N.append(k)
    m,=struct.unpack_from('<H',b,o);o+=2;C={}
    for _ in range(m):
        k,o=name(b,o);T,fr,loop,st,hit=struct.unpack_from('<fHBff',b,o);o+=15;o+=fr*6;q=np.frombuffer(b,'<i2',fr*n*4,o).reshape(fr,n,4)/32000;o+=fr*n*8;C[k]=q
    return N,C
def moves(n):
    """какие движения бывают у этой модели: стойка, шаг, бег, удары, ранение, радость на помосте. Берутся из описаний в Models.cs"""
    s=open(CODE).read();i=[m.start() for m in re.finditer(r'File = "%s"'%re.escape(n),s)];o={'Walk','Run','Hit'}
    for a in i:
        t=s[s.rfind('new Look',0,a):s.find('new Look',a) if s.find('new Look',a)>0 else a+900][:1500];g=re.search(r'Gait = "(\w+)"',t);w=set(re.findall(r'"(\w+)"',t));o|=w
        for x in list(w)+([g[1]] if g else []): o|={p+x for p in('Run','Walk','Guard','Stand','Hit','Own','Cheer','Look','Roll')}
        if g: o-={'Walk','Run'}-{g[1]}
    return o
def world(P,L,Q):
    """мировые повороты и места костей для пачки поз Q[поза,кость,4]"""
    n=len(P);W=[None]*n;X=[None]*n
    for i in range(n):
        q=R.from_quat(Q[:,i]);
        if P[i]<0: W[i]=q;X[i]=np.repeat(L[i][None],len(Q),0)
        else: W[i]=W[P[i]]*q;X[i]=X[P[i]]+W[P[i]].apply(np.repeat(L[i][None],len(Q),0))
    return np.stack([w.as_matrix() for w in W],1),np.stack(X,1)
class Man:
    """модель, её движения и сама ткань"""
    def __init__(s,path,clipfile=HUM,step=2):
        s.path=path;s.raw=open(path,'rb').read();s.h,s.k,P,s.sc,N,C,S,T,s.end=lean.parse(s.raw);s.P=P*s.sc;s.N8=N;s.C=C;s.S=S;s.T=T;s.n,s.par,s.L,s.Q,s.rs=bones(s.raw);s.W=np.zeros((len(P),len(s.n)));r=np.arange(len(P))
        for j in range(4): np.add.at(s.W,(r,S[:,j]),S[:,4+j]/255.)
        s.W0=s.W.copy();K,CL=clips(clipfile);want=moves(os.path.basename(path)[:-6]);s.clips=[c for c in CL if c in want];q=np.concatenate([CL[c][::step] for c in s.clips]);G=np.repeat(s.Q[None],len(q),0)
        for i,b in enumerate(s.n):
            if b in K: G[:,i]=q[:,K.index(b)]
        s.tag=np.concatenate([[c]*len(CL[c][::step]) for c in s.clips]);L=s.L.copy();s.RW,s.XW=world(s.par,L,G);r0,x0=world(s.par,L,s.Q[None]);s.r0=r0[0];s.x0=x0[0]
        s.A=np.einsum('pbij,bkj->pbik',s.RW,s.r0);s.B=s.XW-np.einsum('pbij,bj->pbi',s.A,s.x0);s.At=s.A.transpose(1,0,2,3).astype('f4');s.Bt=s.B.transpose(1,0,2).astype('f4')      # перенос из привязки в позу: кость, поза
    def mix(s,w): return np.tensordot(w,s.At,1),np.tensordot(w,s.Bt,1)
def study(m,cloth,spare=.012,fine=False):
    """точки ткани над ногой: веса ноги под ними и какая доля хода ткани должна достаться ноге, чтобы та не прошла насквозь.
    Нога считается трубой: если в мерке ноги путь точки от привязки до позы входит в трубу, нога прошла через ткань. Точка сбоку от трубы ноге не мешает и висит как висела."""
    I={b:i for i,b in enumerate(m.n)};legs=[I[b+s] for b in('UpperLeg','LowerLeg') for s in('.L','.R') if b+s in I];soft=[i for i,b in enumerate(m.n) if b in SOFT or 'Leg' in b]
    MP,MW,from_=m.P,m.W,None
    if fine:                                # между точками полотно плоское, а бедро круглое: пробуем и середины граней и сторон
        T=m.T;y=m.P[T][...,1].max(1);T=T[(y<m.x0[I['UpperLeg.L']][1]*1.12)&cloth[T].all(1)];B=np.array([[1/3,1/3,1/3],[.5,.5,0],[0,.5,.5],[.5,0,.5]]);MP=np.concatenate([np.einsum('j,ijk->ik',b,m.P[T]) for b in B]);MW=np.concatenate([np.einsum('j,ijk->ik',b,m.W[T]) for b in B]);from_=(np.tile(T,(4,1)),np.repeat(B,len(T),0))
    wl=MW[:,legs].sum(1);hold=MW[:,soft].sum(1)
    u=m.x0[I['UpperLeg.L']];f=m.x0[I['Foot.L']];P=MP;C=np.where((hold>.95)&(P[:,1]<u[1]*1.04)&(P[:,1]>f[1])&(True if fine else cloth))[0]
    t=trimesh.Trimesh(m.P,m.T,process=False);ray=trimesh.ray.ray_pyembree.RayMeshIntersector(t);side=np.where((P[C,0]>0)==(u[0]>0),0,1);A=np.empty((len(C),3));X=np.empty((len(C),3))
    for q,sd in enumerate(('.L','.R')):
        a,b,c=(m.x0[I[x+sd]] for x in('UpperLeg','LowerLeg','Foot'));i=side==q;y=P[C[i],1];up=(y>b[1])[:,None];A[i]=np.where(up,b+(a-b)*np.clip((y-b[1])/(a[1]-b[1]),0,1)[:,None],c+(b-c)*np.clip((y-c[1])/(b[1]-c[1]),0,1)[:,None]);X[i]=np.where(up,(a-b)/np.linalg.norm(a-b),(b-c)/np.linalg.norm(b-c))
    D=A-P[C];D-=X*(D*X).sum(1,keepdims=True);far=np.linalg.norm(D,axis=1);D/=far[:,None]+1e-9;H,ri,ti=ray.intersects_location(P[C]+D*.0015,D,multiple_hits=True);d=((H-P[C][ri])*D[ri]).sum(1);fn=t.face_normals[ti];W3=m.W[m.T[ti]].mean(1);ok=(d<far[ri])&(d<.18*u[1])&((fn*D[ri]).sum(1)<-.2)&(W3[:,legs].sum(1)>.35)&~cloth[m.T[ti][:,0]]
    ri,ti,H,d=ri[ok],ti[ok],H[ok],d[ok];v=C[ri]
    if not len(v): return v,np.zeros((0,len(m.n))),d,np.zeros((len(m.tag),0))
    b=np.clip(trimesh.triangles.points_to_barycentric(t.triangles[ti],H),0,1);w=(m.W[m.T[ti]]*b[...,None]).sum(1);w/=w.sum(1,keepdims=True)
    M,b1=m.mix(w);M0,b0=m.mix(MW[v]);Z=np.einsum('ipjk,ik->ipj',M0-M,P[v].astype('f4'))+b0-b1;U=np.einsum('ipjk,ipk->ipj',np.linalg.inv(M),Z).transpose(1,0,2)      # ход ткани относительно ноги, в мерке ноги
    x=X[ri];p0=-D[ri]*far[ri][:,None];r=far[ri];R=r-d+np.minimum(spare,d*.5);U=U-x*(U*x).sum(2,keepdims=True);aa=(U*U).sum(2);bb=(U*p0).sum(2);cc=r*r-R*R;q=bb*bb-aa*cc;hit=(q>0)&(bb<0);k=np.where(hit,(-bb-np.sqrt(np.maximum(q,0)))/np.maximum(aa,1e-12),9.)
    ask=np.where(k<1,1-k,0.)*(aa>1e-6)
    top=ask.max(0) if len(v) else np.zeros(0);o=np.lexsort((d,-top,v));_,one=np.unique(v[o],return_index=True);o=o[one];v,w,d,ask,top=v[o],w[o],d[o],ask[:,o],top[o]      # слоёв под тканью бывает несколько: нога, нижняя юбка; слушаемся того, что проходит дальше всех
    return (v,w,d,ask) if not fine else (from_[0][v],from_[1][v],w,top)
def pieces(m):
    """номер отдельного куска для каждой точки, куски ищутся по местам"""
    _,w=np.unique(np.round(m.P,5),axis=0,return_inverse=True);w=w.ravel();q=w[m.T];e=np.vstack([q[:,:2],q[:,1:]]);n=w.max()+1;_,l=cc(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False);return l[w]
def finer(m,cloth,edge=.062,rounds=2):
    """мельче режет грани одежды: крупная грань не может обогнуть бедро, и оно торчит посреди неё. Форма при этом не меняется"""
    lim=edge*m.x0[m.n.index('UpperLeg.L')][1]/.9
    for _ in range(rounds):
        T=m.T;E=np.sort(np.stack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1),2);long=(np.linalg.norm(m.P[E[...,0]]-m.P[E[...,1]],axis=2)>lim)&cloth[E].all(2)
        if not long.any(): break
        key=E[...,0].astype(np.int64)*len(m.P)+E[...,1];u=np.unique(key[long]);a,b=u//len(m.P),u%len(m.P);n0=len(m.P);mid=np.where(long,n0+np.searchsorted(u,key),-1)
        half=lambda x:(x[a]+x[b])/2.
        q=np.round(half(np.round(m.P/m.sc)))*m.sc;N=half(m.N8);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);m.P=np.vstack([m.P,q]);m.N8=np.vstack([m.N8,N]);m.C=np.vstack([m.C,np.round(half(m.C)).astype(int)]);m.W=np.vstack([m.W,half(m.W)]);cloth=np.r_[cloth,np.ones(len(u),bool)];o=[T[~long.any(1)]]
        for t,k in zip(T[long.any(1)],mid[long.any(1)]):
            r=[];
            for i in range(3):
                r.append(t[i])
                if k[i]>=0: r.append(k[i])
            if len(r)==6: o.append(np.array([[r[0],r[1],r[5]],[r[1],r[2],r[3]],[r[3],r[4],r[5]],[r[1],r[3],r[5]]]));continue
            if len(r)==4: i=next(i for i in range(4) if r[i]>=n0);r=r[i:]+r[:i];o.append(np.array([[r[0],r[1],r[2]],[r[0],r[2],r[3]]]));continue
            i=next(i for i in range(5) if r[i]<n0 and r[i-1]>=n0 and r[(i+1)%5]>=n0);r=r[i:]+r[:i];o.append(np.array([[r[0],r[1],r[4]],[r[1],r[2],r[4]],[r[2],r[3],r[4]]]))
        m.T=np.vstack(o)
    m.W0=m.W.copy();m.S=bind(m,m.W,True)
def still(m,lab):
    out=np.zeros(len(m.P),bool)
    if os.path.basename(m.path)[:-6] in HOLD:
        n=lab.max()+1;lo=np.full((n,3),9.);hi=-lo;np.minimum.at(lo,lab,m.P);np.maximum.at(hi,lab,m.P);w=np.bincount(lab,m.W0[:,m.n.index('Hips')],n)/np.bincount(lab,minlength=n);out=((w>.99)&(hi[:,0]-lo[:,0]<.24)&(hi[:,1]-lo[:,1]<.32)&(lo[:,1]>.66))[lab]
    return out
def garment(m,lab):
    """точки одежды, которая висит от пояса поверх ног: юбки, полы, фартуки, пластины, ленты. Штаны, сапоги и туловище не в счёт"""
    I={b:i for i,b in enumerate(m.n)};u=m.x0[I['UpperLeg.L']];k=m.x0[I['LowerLeg.L']];hip=u[1];leg=[i for i,b in enumerate(m.n) if 'Leg' in b];n=lab.max()+1;num=np.bincount(lab,minlength=n)
    wl=np.bincount(lab,m.W0[:,leg].sum(1),n)/num;soft=np.bincount(lab,m.W0[:,leg+[i for i,b in enumerate(m.n) if b in SOFT]].sum(1),n)/num;dn=np.full(n,9.);up=np.full(n,-9.);np.minimum.at(dn,lab,m.P[:,1]);np.maximum.at(up,lab,m.P[:,1]);fit=(soft>.95)&(wl<.97)&(dn<hip*.9)&(up<hip*1.2);no=apron(m,lab)|still(m,lab);g=(fit&(up>k[1]))[lab]&~no;T=m.T[g[m.T].all(1)]
    if len(T):         # знаки и кайма ниже колена, которые лежат на этой одежде
        B=np.array([(i,j,6-i-j) for i in range(7) for j in range(7-i)])/6.;q=np.einsum('bk,tkx->btx',B,m.P[T]).reshape(-1,3);by=cKDTree(q).query(m.P)[0]<.022*hip/.9;g|=(fit&(np.bincount(lab,by,n)>.6*num))[lab]&~no
    return g
def asks(m,cloth,spare):
    """для каждой точки ткани: какая доля нужна ноге и чьи веса брать. Складывает пробы в самих точках и внутри граней"""
    v,w,d,ask=study(m,cloth);full=np.zeros(len(m.P));aim=np.zeros_like(m.W);known=np.zeros(len(m.P),bool)
    if not len(v): return known,full,aim
    full[v]=ask.max(0);aim[v]=w;known[v]=True;tri,part,w2,n2=study(m,cloth,spare*.5,True);b=n2>.01;tri,part,w2,n2=tri[b],part[b],w2[b],n2[b]
    pv=tri.ravel();pn=(n2[:,None]*(part>0)).ravel();own=np.repeat(np.arange(len(tri)),3);o=np.lexsort((-pn,pv));pv,pn,own=pv[o],pn[o],own[o];_,f=np.unique(pv,return_index=True);pv,pn,own=pv[f],pn[f],own[f]
    up=(pn>full[pv])|(~known[pv]&(pn>0));full[pv[up]]=pn[up];aim[pv[up]]=w2[own[up]];known[pv[up]]=True;return known,full,aim
class Tube:
    """вся одежда, разложенная на трубе вокруг таза: место на трубе одно на все слои, и веса тоже одни. Что было снаружи, снаружи и останется"""
    def __init__(s,m,lab,near=.045):
        I={b:i for i,b in enumerate(m.n)};u=m.x0[I['UpperLeg.L']];s.hip=u[1];s.size=s.hip/.9;s.C=np.where(garment(m,lab))[0];p=m.P[s.C]-[0,0,u[2]];p[:,[0,2]]*=.17*s.size/np.maximum(np.hypot(p[:,0],p[:,2]),1e-4)[:,None];s.p=p;K=cKDTree(p)
        nb=K.query_ball_point(p,near*s.size);r=np.repeat(np.arange(len(p)),[len(x) for x in nb]);c=np.concatenate([np.array(x) for x in nb]);G=csr_matrix((np.exp(-((p[r]-p[c])**2).sum(1)/(near*s.size*.6)**2),(r,c)),(len(p),)*2);s.G=csr_matrix(G.multiply(1/np.asarray(G.sum(1))))
        s.twin=[np.array(x) for x in K.query_ball_point(p,.032*s.size)];s.a=np.zeros(len(p));s.fall=np.clip((s.hip+.07*s.size-m.P[s.C][:,1])/(.09*s.size),0,1);s.W0=m.W[s.C].copy();s.base=s.W0
        for _ in range(3): s.base=s.G@s.base
    def pull(s,m,known,full,goal,rounds=40,ease=.96):
        """новые веса: ровно столько от ноги, чтобы она не вышла наружу"""
        req,aim,know=full[s.C],goal[s.C],known[s.C].astype(float);big=np.array([x[np.argmax(req[x])] for x in s.twin]);up=req[big]>req;aim[up]=aim[big[up]];know[up]=1;req=np.where(up,req[big],req);req=1-(1-s.a)*(1-req)
        a=req.copy();T=aim.copy();c=know.copy()
        for _ in range(rounds):
            a=np.maximum(req,s.G@a*ease*s.fall);nc=s.G@c;T=np.where(know[:,None]>0,aim,(s.G@(T*c[:,None]))/np.maximum(nc,1e-9)[:,None]);c=np.where(know>0,1.,np.minimum(1,nc))
        T=np.where((c>1e-6)[:,None],T,s.base)
        for _ in range(2): T=s.G@T
        s.a=a;W=s.base*(1-a[:,None])+T*a[:,None];k=np.clip(a/.08,0,1)[:,None];m.W[s.C]=s.W0*(1-k)+W*k
def apron(m,lab):
    """узкие передники и хвосты между ног, которые свисают ниже юбки или висят без неё: бедро проходит сбоку от них, тянуть их за ногой нельзя.
    Передник на длинной юбке сюда не входит, он идёт вместе с юбкой"""
    if hasattr(m,'aprons'): return m.aprons
    I={b:i for i,b in enumerate(m.n)};u=m.x0[I['UpperLeg.L']];lx=abs(u[0]);hip=u[1];x,y=m.P[:,0],m.P[:,1];n=lab.max()+1;lo=np.full(n,9.);hi=np.full(n,-9.);dn=np.full(n,9.);up=np.full(n,-9.);np.minimum.at(lo,lab,x);np.maximum.at(hi,lab,x);np.minimum.at(dn,lab,y);np.maximum.at(up,lab,y)
    wl=m.W[:,[i for i,b in enumerate(m.n) if 'Leg' in b]].sum(1);lw=np.bincount(lab,wl)/np.bincount(lab);soft=np.bincount(lab,m.W[:,[i for i,b in enumerate(m.n) if b in SOFT or 'Leg' in b]].sum(1))/np.bincount(lab);k=(soft>.95)&(up<hip*1.2)&(up>hip*.9)
    skirts=np.where(k&(lo<-1.5*lx)&(hi>1.5*lx)&(dn<hip*.8)&(lw<.8))[0];hem=dn[skirts].min() if len(skirts) else 9.
    a=(k&(np.maximum(-lo,hi)<.8*lx)&(abs(lo+hi)<.4*lx)&(hi-lo>.4*lx)&(lw<.5)&(dn<min(hip*.8,hem-.04*hip/.9)))[lab]
    m.aprons=a;return a
def bind(m,W,every=False):
    """веса обратно в файл: четыре кости на точку"""
    o=np.argsort(-W,axis=1)[:,:4];w=np.take_along_axis(W,o,1);w/=w.sum(1,keepdims=True);q=np.round(w*255).astype(int);q[:,0]+=255-q.sum(1);o=np.where(q>0,o,0);ch=np.ones(len(W),bool) if every else (np.abs(W-m.W)>1/255).any(1);S=np.zeros((len(W),8),int) if every else m.S.copy();S[ch]=np.c_[o,q][ch];return S
def spread(m,lab,t,layers,gap=.015,most=.045):
    """раздвигает слои одежды: верхняя юбка в каждой точке должна быть чуть дальше от ноги, чем нижняя, иначе на сгибе они проходят друг сквозь друга"""
    C=t.C;k=t.size;Q=m.P[C];u=m.x0[m.n.index('UpperLeg.L')];q=Q-[0,0,u[2]];r=np.hypot(q[:,0],q[:,2]);own=lab[C];size=np.bincount(own);L=own.copy()
    # мелочь (знаки, черепа, книга, пряжки) ездит на том полотне, на котором лежит
    small=[l for l in np.unique(own) if np.ptp(Q[own==l],axis=0).max()<.26*k];sheet=~np.isin(own,small)
    if not sheet.any(): return 0.
    # кайма, которая касается полотна, идёт вместе с ним
    e=cKDTree(Q).query_pairs(.006*k,output_type='ndarray');e=e[(own[e[:,0]]!=own[e[:,1]])&sheet[e].all(1)];x=np.vstack([np.c_[own[e[:,0]],own[e[:,1]],e[:,0]],np.c_[own[e[:,1]],own[e[:,0]],e[:,1]]])
    for l,o in sorted({(i,j) for i,j,_ in x},key=lambda p:size[p[0]]):
        if size[l]<=size[o] and len(np.unique(x[(x[:,0]==l)&(x[:,1]==o),2]))>.25*size[l]: L[L==l]=L[own==o][0]
    mean=t.G@r;turn=np.degrees(np.arctan2(q[:,0],q[:,2]));ring=lambda l:len(np.unique((turn[L==l]+180)//15))>16;done=np.zeros(len(C),bool);r0=r.copy()
    def below(v,o,n): d,i=cKDTree(t.p[o]).query(t.p[v],k=min(n,len(o)),distance_upper_bound=.035*k);i=np.minimum(i,len(o)-1).reshape(len(v),-1);return np.where(np.isfinite(d.reshape(len(v),-1)),r[o][i],-1).max(1)
    for l in sorted(np.unique(L[sheet]),key=lambda l:(not ring(l),np.median((r-mean)[L==l]))):      # круговая юбка всегда под тем, что висит с одной стороны
        v=np.where(L==l)[0]
        if layers and done.any():
            low=below(v,np.where(done)[0],6);need=np.where(low<0,0,np.clip(low+gap*k-r[v],0,most*k));g=t.G[v][:,v];w=np.maximum(np.asarray(g.sum(1)).ravel(),1e-9)
            for _ in range(6): need=np.maximum(need,(g@need)/w)
            r[v]+=need*t.fall[v]
        done[v]=True
    for l in np.unique(own[sheet]):         # нашитая кайма чуть приподнята над своим полотном
        v=np.where(own==l)[0];o=np.where((L==L[v[0]])&(size[own]>3*size[l]))[0]
        if len(o): low=below(v,o,4);i=low>0;r[v]+=np.clip(np.median(low[i]+.010*k-r[v][i]),0,.016*k) if i.any() else 0
    d=(r/np.maximum(r0,1e-4)-1)[:,None]*q*[1,0,1];o=np.where(sheet)[0];K=cKDTree(Q[o])
    for l in small:
        v=np.where(own==l)[0];x,i=K.query(Q[v],k=min(4,len(o)));x=x.reshape(len(v),-1);w=1/(x+.004)**2;f=(d[o][i.reshape(len(v),-1)]*w[...,None]).sum(1)/w.sum(1)[:,None]
        if np.median(x[:,0])<.06*k: d[v]=f+q[v]*[1,0,1]/np.maximum(r[v],1e-4)[:,None]*.004*k
    m.P[C]=np.round((Q+d)/m.sc)*m.sc;return float(np.linalg.norm(d,axis=1).max())
def mend(n,to=None,rounds=4):
    f=f'models/{n}.bytes';m=Man(f);lab=pieces(m);cloth=garment(m,lab)
    if not cloth.any(): return n,0,0,0.,0
    far=0.
    was=left(m,cloth);old=m.S;n0=len(m.P);finer(m,cloth);m.S[:n0]=old;del m.aprons;lab=pieces(m);cloth=garment(m,lab);t=Tube(m,lab);far=spread(m,lab,t,n.split('/')[-1] in LAYERS)
    for i in range(rounds):
        known,full,goal=asks(m,cloth,.012)
        if full.max()<.02: break
        t.pull(m,known,full,goal)
    W=m.W;m.W=m.W0;ch=(np.abs(W-m.W0)>1/255).any(1)
    if not ch.any(): return n,0,was,0.,was
    S=bind(m,W);b=m.h+lean.pack(np.round(m.P/m.sc).astype(int),m.sc,m.N8,m.C,S,m.T)+m.raw[m.end:];open(to or f,'wb').write(b)
    return n,int(ch.sum()),was,far,left(Man(to or f),cloth)
def left(m,cloth,much=.1):
    """сколько проб на ткани нога ещё проходит насквозь"""
    return int((study(m,cloth,.004,True)[3]>much).sum())
def report(n):
    m=Man(f'models/{n}.bytes');c=garment(m,pieces(m));return n,int(c.sum()),left(m,c) if c.any() else 0
def stamp(path):
    """отпечаток точек модели: hem.py меняет только веса и раздвигает слои, поэтому после него и после lean.py again он тот же"""
    import hashlib;_,_,P,sc,*_=lean.parse(open(path,'rb').read());return hashlib.md5(np.unique(np.round(np.asarray(P,float)*sc,3),axis=0).tobytes()).hexdigest()
def sewn(n,path):
    """прошла ли эта сборка модели через hem.py. Спрашивает skins.py: без подола нога в бою проходит сквозь юбку"""
    f=f'models/skin/hem/{n}.txt';return n not in WEAR or os.path.exists(f) and open(f).read()==stamp(path)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['look']:
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(report,a[1:] or WEAR): print('%-12s точек ткани %5d, нога проходит в %5d местах'%r)
    else:
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(mend,a or WEAR): print('%-12s поправлено точек %5d, нога проходила у %5d, слои раздвинуты до %.3f, осталось %5d'%r)
        os.makedirs('models/skin/hem',exist_ok=True)
        for n in a or WEAR: open(f'models/skin/hem/{n}.txt','w').write(stamp(f'models/{n}.bytes'))
