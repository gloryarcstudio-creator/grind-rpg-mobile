"""Ужимает модели и клипы для игры: art/models (полные файлы, их пишут все скрипты) -> UnityProject/Assets/Resources/Models.

python press.py [ИМЯ…]          ужать всё или только названные (hero_iskra, env/hat_iskra)
python press.py open [КУДА]     развернуть модели игры обратно, если папки art/models нет

Вид не меняется: точки округлены до 1/4096 размера модели (у героя это полмиллиметра), нормали до двух градусов, цвет до трёх единиц из 255.
Остальное за счёт порядка: точка описывается сдвигом от места, которое подсказывают соседние треугольники, нормаль отличием от нормали
самих треугольников, лёгкая сетка берёт точки у полной. Читает это Game/Pressed.cs, правила в обоих файлах должны совпадать."""
import sys,os,glob,struct,zlib,ctypes,numpy as np,flame
from concurrent.futures import ProcessPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__));RAW=HERE+'/models/';GAME=HERE+'/../UnityProject/Assets/Resources/Models/'
STEP,BEND,TONE,PART,TURN,BACK,FINE=8,4,3,3,4,16,8191 # шаг точек, нормалей, цвета, веса костей, поворотов; на сколько треугольников оглядываться
def zz8(a): a=((a+128)&255)-128;return ((a<<1)^(a>>7))&255
def zz16(a): a=((a+32768)&65535)-32768;return ((a<<1)^(a>>15))&65535
def un8(z): z=z.astype(int);return (z>>1)^-(z&1)
def low(z): return z.astype(np.uint8).T.tobytes()
def wide(z): return low(z>>8)+low(z&255)
def order(I,n):
    """ставит треугольники рядом с соседями, а вершины в порядке первой встречи; ненужные вершины пропадают"""
    from meshoptimizer._loader import lib
    U=ctypes.POINTER(ctypes.c_uint);I=I.astype(np.uint32);J=np.zeros_like(I);lib.meshopt_optimizeVertexCache(J.ctypes.data_as(U),I.ctypes.data_as(U),ctypes.c_size_t(len(I)),ctypes.c_size_t(n))
    u,f=np.unique(J,return_index=True);o=u[np.argsort(f)];new=np.full(n,-1);new[o]=np.arange(len(o));return o,new[J].reshape(-1,3)
def skins(B,W):
    """кости по убыванию веса, вес шагами по 3, сумма всегда 255"""
    s=np.argsort(-W,axis=1,kind='stable');B=np.take_along_axis(B,s,1);W=np.take_along_axis(W,s,1);w=np.round(W/PART).astype(int);w[:,0]=0;w[:,0]=255//PART-w.sum(1)
    s=np.lexsort((B.T.reshape(4,-1)*0+B.T,),axis=0) if 0 else np.argsort(-(w*256-B),axis=1,kind='stable');B=np.take_along_axis(B,s,1);w=np.take_along_axis(w,s,1);B=np.where(w==0,0,B);assert (w>=0).all();return np.c_[B,w]
def parents(T,P,m):
    """для каждого нового места: подсказка, где оно, и сосед, от которого считаются кости"""
    known=[False]*m;pred=np.zeros((m,3),int);near=np.zeros(m,int);last=-1;L=T.tolist();P=P.tolist()
    for i,(a,b,c) in enumerate(L):
        for v,x,y in((a,b,c),(b,c,a),(c,a,b)):
            if known[v]: continue
            kx,ky=known[x] and x!=v,known[y] and y!=v
            if kx and ky:
                e=-1
                for j in range(i-1,max(-1,i-1-BACK),-1):
                    t=L[j]
                    if x in t and y in t: e=t[0] if t[0]!=x and t[0]!=y else t[1] if t[1]!=x and t[1]!=y else t[2];break
                pred[v]=[P[x][k]+P[y][k]-P[e][k] for k in(0,1,2)] if e>=0 and known[e] else [(P[x][k]+P[y][k])>>1 for k in(0,1,2)];near[v]=x
            elif kx: pred[v]=P[x];near[v]=x
            elif ky: pred[v]=P[y];near[v]=y
            elif last>=0: pred[v]=P[last];near[v]=last
            known[v]=True;last=v
    return pred,near
def facing(T,P):
    """нормаль вершины по её треугольникам"""
    F=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);A=np.zeros(P.shape,np.int64)
    for i in range(3): np.add.at(A,T[:,i],F)
    A=A.astype(float);l=np.sqrt(A[:,0]*A[:,0]+A[:,1]*A[:,1]+A[:,2]*A[:,2]);l[l==0]=1;return np.floor(A/l[:,None]*(127/BEND)+.5).astype(int)
def before(T,n):
    """вершина того же треугольника, встреченная раньше"""
    _,f=np.unique(T.ravel(),return_index=True);X=T[f//3];v=np.arange(n);m=np.where(X<v[:,None],X,-1).max(1);return np.where(m>=0,m,v-1)
def surface(b,o,bones,painted):
    n,sc=struct.unpack_from('<If',b,o);o+=8;P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3).astype(int);o+=n*6;N=C=S=None
    if painted: N=np.frombuffer(b,'i1',n*3,o).reshape(-1,3).astype(int);o+=n*3;C=np.frombuffer(b,'u1',n*4,o).reshape(-1,4).astype(int);o+=n*4
    if bones: S=skins(np.frombuffer(b,'u1',n*4,o).reshape(-1,4).astype(int),np.frombuffer(b,'u1',n*4,o+n*4).reshape(-1,4).astype(int));o+=n*8
    t,=struct.unpack_from('<I',b,o);o+=4;return P,sc,N,C,S,np.frombuffer(b,'<u2',t,o),o+t*2
def part(P,sc,N,C,S,I,full,uv=None):
    if not len(I): return struct.pack('<IIIf',0,0,0,sc),None
    od,T=order(I,len(P));n=len(od);P=np.floor(P[od]/STEP+.5).astype(int);S=S[od] if S is not None else np.zeros((n,0),int);at={};pid=np.zeros(n,int);link=np.zeros(n,int);first=[]
    for i,key in enumerate(map(bytes,np.c_[P,S].astype('<i2'))):
        j=at.get(key)
        if j is None: at[key]=pid[i]=len(first);first.append(i)
        else: pid[i]=j;link[i]=len(first)-j
    m=len(first);own=full is None;F=T.ravel();o=[wide(np.r_[0,np.maximum.accumulate(F)[:-1]+1]-F),wide(link)];U=P[first]
    if own:
        pred,near=parents(pid[T],U,m);o.append(wide(zz16(U-pred)))
        if S.shape[1]: s=S[first];d=s-s[near];d[0]=s[0];o.append(low(zz8(d[:,[0,1,2,3,5,6,7]])))
    else:
        e=np.array([full.get(k,-1) for k in at]);last=0
        for i,k in enumerate(e.tolist()):      # шаг до места пишется двумя байтами: слишком далёкая точка в большой модели записывается целиком
            if k>=0:
                if abs(k-last)>32767: e[i]=-1
                else: last=k
        h=e[e>=0];q=np.zeros(m,int);q[e>=0]=zz16(np.diff(h,prepend=0))+1;x=np.nonzero(e<0)[0];s=S[first][x] # 0 — такой точки в полной сетке нет, она записана целиком
        o+=[wide(q),struct.pack('<I',len(x)),wide(U[x]&65535),low(s)]
    if N is not None:
        o.append(low(zz8(np.floor(N[od]/BEND+.5).astype(int)-facing(T,P))));c=C[od];q=np.round(c[:,:3]/TONE).astype(int);c=np.c_[q[:,1],q[:,0]-q[:,1],q[:,2]-q[:,1],c[:,3]];r=before(T,n);d=c-c[r];d[0]=c[0];o.append(low(zz8(d)))
        if uv is not None: u=np.round(uv[od]*FINE).astype(int);d=u-u[r];d[0]=u[0];o.append(wide(zz16(d)))         # развёртка героев, её пишет skins.py
    return struct.pack('<IIIf',n,m,len(T),sc*STEP)+b''.join(o),at
def head(b):
    o=4;o+=1+b[o]+8;n=b[o];o+=1
    for _ in range(n): o+=1+b[o];o+=30+(28 if b[o+1]&2 else 0)
    return o
def press(b,uv=None,thin=None,name=''):
    if b[:4]==b'EMA2': return clips(b)
    kind=b[:4]==b'EMM2';o=head(b) if kind else 8;h=b[4:o];parts=[];full=None
    for i in range(3):
        if o>=len(b): break
        *s,o=surface(b,o,kind,i<2);s[3]=flame.light(name,*s) if i<2 else s[3];p,at=part(*s,full if i==1 else None,(uv,thin,None)[i]);full=full or at;parts.append(p)
    assert o==len(b);return seal(1 if kind else 0,h,parts)
def clips(b):
    o=4;n=b[o];o+=1
    for _ in range(n): o+=1+b[o]
    h=b[4:o+2];k,=struct.unpack_from('<H',b,o);o+=2;d=[]
    for _ in range(k):
        a=o;o+=1+b[o]+15;f,=struct.unpack_from('<H',b,o-11);h+=b[a:o]
        R=np.frombuffer(b,'<i2',f*3,o).reshape(f,3).astype(int);o+=f*6;Q=np.floor(np.frombuffer(b,'<i2',f*n*4,o).reshape(f,n*4)/TURN+.5).astype(int);o+=f*n*8;Q=np.minimum(Q,32767//TURN)
        d.append(zz16(np.diff(np.c_[R,Q],axis=0,prepend=np.zeros((1,3+n*4),int))).T.ravel())
    assert o==len(b);return seal(2,h,[wide(np.concatenate(d))])
def seal(kind,h,parts,packed=True):
    z=[zlib.compress(p,9)[2:-4] if packed else p for p in parts];return b'EMP1'+struct.pack('<BBBI',kind,packed,len(parts),len(h))+h+b''.join(struct.pack('<II',len(p),len(q)) for p,q in zip(parts,z))+b''.join(z)
def split(b):
    assert b[:4]==b'EMP1';kind,packed,n,h=struct.unpack_from('<BBBI',b,4);o=11+h;z=[struct.unpack_from('<II',b,o+i*8) for i in range(n)];o+=n*8;p=[]
    for r,q in z: d=b[o:o+q];p.append(zlib.decompress(d,-15) if packed else d);o+=q
    return kind,b[11:11+h],p
def loose(b): return seal(*split(b),False)
class Cut:
    def __init__(s,b): s.b=b;s.o=16
    def low(s,n,k): a=np.frombuffer(s.b,'u1',n*k,s.o).reshape(k,n).T.astype(int);s.o+=n*k;return a
    def wide(s,n,k): h=s.low(n,k);return h<<8|s.low(n,k)
def unpart(b,kind,painted,full):
    n,m,t,sc=struct.unpack_from('<IIIf',b,0)
    if not n: return struct.pack('<IfI',0,sc,0),None
    r=Cut(b);d=r.wide(t*3,1).ravel();F=np.zeros(t*3,int);nx=0
    for i,x in enumerate(d.tolist()): F[i]=nx-x;nx+=x==0
    T=F.reshape(-1,3);l=r.wide(n,1).ravel();pid=np.zeros(n,int);k=0
    for i,x in enumerate(l.tolist()):
        if x: pid[i]=k-x
        else: pid[i]=k;k+=1
    S=None
    if full is None:
        D=un8(r.wide(m,3));U,near=grow(pid[T],D,m)
        if kind:
            d=un8(r.low(m,7));S=np.zeros((m,8),int);q=[0,1,2,3,5,6,7];S[0,q]=d[0]&255
            for i in near[1]: S[i,q]=(S[near[0][i],q]+d[i])&255
            S[:,4]=255//PART-S[:,5:].sum(1)
    else:
        q=r.wide(m,1).ravel();k,=struct.unpack_from('<I',b,r.o);r.o+=4;x=r.wide(k,3);x=((x+32768)&65535)-32768;i=np.where(q>0,un8(q-1),0).cumsum();U=full[0][i];U[q==0]=x
        if kind: S=full[1][i];S[q==0]=r.low(k,8)
    P=U[pid];o=struct.pack('<If',n,sc)+P.astype('<i2').tobytes()
    if painted:
        N=np.clip((un8(r.low(n,3))+facing(T,P))*BEND,-127,127);d=un8(r.low(n,4));rf=before(T,n);C=np.zeros((n,4),int);C[0]=d[0]&255
        for i in range(1,n): C[i]=(C[rf[i]]+d[i])&255
        G=C[:,0];c=np.c_[(G+C[:,1]&255)*TONE,G*TONE,(G+C[:,2]&255)*TONE,C[:,3]];o+=N.astype('i1').tobytes()+c.astype('u1').tobytes()
    if kind: s=S[pid];o+=s[:,:4].astype('u1').tobytes()+(s[:,4:]*PART).astype('u1').tobytes()
    if painted and r.o<len(b):
        d=un8(r.wide(n,2));rf=before(T,n);u=np.zeros((n,2),int);u[0]=d[0];[u.__setitem__(i,(u[rf[i]]+d[i])&65535) for i in range(1,n)];u=np.round(u/FINE*65535)
        if full is None: unpart.uv=u
        else: unpart.thin=u
    return o+struct.pack('<I',t*3)+F.astype('<u2').tobytes(),(U,S)
def grow(T,D,m):
    P=[None]*m;near=np.zeros(m,int);seq=[];last=-1;L=T.tolist();D=D.tolist()
    for i,(a,b,c) in enumerate(L):
        for v,x,y in((a,b,c),(b,c,a),(c,a,b)):
            if P[v] is not None: continue
            kx,ky=P[x] is not None and x!=v,P[y] is not None and y!=v;p=(0,0,0)
            if kx and ky:
                e=-1
                for j in range(i-1,max(-1,i-1-BACK),-1):
                    t=L[j]
                    if x in t and y in t: e=t[0] if t[0]!=x and t[0]!=y else t[1] if t[1]!=x and t[1]!=y else t[2];break
                p=[P[x][k]+P[y][k]-P[e][k] for k in(0,1,2)] if e>=0 and P[e] is not None else [(P[x][k]+P[y][k])>>1 for k in(0,1,2)];near[v]=x
            elif kx: p=P[x];near[v]=x
            elif ky: p=P[y];near[v]=y
            elif last>=0: p=P[last];near[v]=last
            P[v]=[p[k]+D[v][k] for k in(0,1,2)];last=v
            if len(seq) or v: seq.append(v)
    return np.array(P),(near,seq)
def unpress(b):
    kind,h,parts=split(b)
    if kind==2: return unclips(h,parts[0])
    o=(b'EMM2' if kind else b'EMS1')+h;full=None
    for i,p in enumerate(parts): s,f=unpart(p,kind,i<2,full if i==1 else None);full=full or f;o+=s
    return o
def unclips(h,d):
    b=h;o=0;n=b[0];o=1
    for _ in range(n): o+=1+b[o]
    k,=struct.unpack_from('<H',b,o);o+=2;out=b'EMA2'+b[:o];d=np.frombuffer(d,'u1');m=len(d)//2;d=un8(d[:m].astype(int)<<8|d[m:]);a=0
    for _ in range(k):
        s=o;o+=1+b[o]+15;f,=struct.unpack_from('<H',b,o-11);w=3+n*4;x=np.cumsum(d[a:a+w*f].reshape(w,f),axis=1).T;a+=w*f;out+=b[s:o]+x[:,:3].astype('<i2').tobytes()+(x[:,3:]*TURN).astype('<i2').tobytes()
    return out
def half(n):
    """где лист вещи в игре: герой и шапка слева, его наряды справа на том же листе, снаряжение на своём листе, со сдвигом на единицу. У боссов весь лист свой"""
    b=os.path.basename(n);return (.5,.5) if b.startswith('star_') else (1.,1.) if b.startswith(('gear_','wear_','hen')) else (.5,0.) if b.startswith(('hero_','hat_')) else (1.,0.)
def one(n):
    b=open(RAW+n+'.bytes','rb').read();q=f"{RAW}skin/{os.path.basename(n)}.uv";uv=np.fromfile(q,'<u2').reshape(-1,2)/65535 if os.path.exists(q) else None
    if uv is not None:
        o=head(b) if b[:4]==b'EMM2' else 8
        if struct.unpack_from('<I',b,o)[0]!=len(uv): print('развёртка от другой модели, запусти skins.py:',n);uv=None
    thin=None;q=q[:-3]+'.thin.uv'          # развёртка лёгкой копии, её пишет thin.py
    if uv is not None and os.path.exists(q):
        thin=np.fromfile(q,'<u2').reshape(-1,2)/65535;*_,o=surface(b,o,b[:4]==b'EMM2',True)
        if struct.unpack_from('<I',b,o)[0]!=len(thin): print('развёртка лёгкой копии от другой модели, запусти thin.py:',n);thin=None
    if uv is not None: k,a=half(n);uv=uv*[k,1]+[a,0];thin=None if thin is None else thin*[k,1]+[a,0]
    m=f"{RAW}skin/{os.path.basename(n)}.mat"          # порода и направление волокон, их пишет matter.py
    if uv is None and '/env/' in '/'+n and os.path.exists(m):
        uv=np.fromfile(m,'<u2').reshape(-1,2)/FINE
        if struct.unpack_from('<I',b,8)[0]!=len(uv): print('порода от другой модели, запусти matter.py:',n);uv=None
    z=press(b,uv,thin,n);f=GAME+n+'.bytes';old=open(f,'rb').read() if os.path.exists(f) else b''
    if z!=old: os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(z)
    return len(b),len(z)
def back(a):
    n,to=a;unpart.uv=unpart.thin=None;z=unpress(open(GAME+n+'.bytes','rb').read());f=to+n+'.bytes';os.makedirs(os.path.dirname(f),exist_ok=True);open(f,'wb').write(z)
    if unpart.uv is not None and unpart.uv[:,0].max()>=2*65535: (np.round(unpart.uv/65535*FINE)).astype('<u2').tofile((os.makedirs(to+'skin',exist_ok=True) or to)+f'skin/{os.path.basename(n)}.mat');return n
    for u,x in((unpart.uv,'uv'),(unpart.thin,'thin.uv')):
        if u is not None: k,a=half(n);os.makedirs(to+'skin',exist_ok=True);np.clip(np.round((u-[a*65535,0])/[k,1]),1,65535).astype('<u2').tofile(f'{to}skin/{os.path.basename(n)}.{x}')
if __name__=='__main__':
    a=sys.argv[1:];every=lambda d: sorted(f[len(d):-6] for f in glob.glob(d+'**/*.bytes',recursive=True) if '/skin/' not in f)          # в skin лежат исходники до покраски, в игру им нельзя
    with ProcessPoolExecutor(4) as ex:
        if a[:1]==['open']: L=every(GAME);to=(a[1].rstrip('/')+'/') if len(a)>1 else RAW;list(ex.map(back,[(n,to) for n in L],chunksize=4));print('развёрнуто',len(L),'в',to)
        else: r=list(ex.map(one,a or every(RAW),chunksize=4));print('файлов',len(r),'было',sum(x for x,_ in r)>>10,'КБ, стало',sum(y for _,y in r)>>10,'КБ')
