"""Спящий Титан (версия 403): та же фигура, что у живого, но вся из холодного камня, на плечах и темени мох. Берёт готовую модель титана, меняет краски и метки.
OUT=models python idol.py -> models/titan_idol.bytes, потом lean.py не нужен, сразу kit.py titan_idol и press.py titan_idol. Роспись в idolwork.py."""
import os,numpy as np,lean
RAW=os.environ.get('OUT','models')
MOSS_=(0x98,0xB8,0x50)
def cushion(c,n,r,h,rng,seg=12,rings=4):
    """подушка мха: пологий бугор с неровным краем, лежит по нормали"""
    n=n/np.linalg.norm(n);x=np.cross(n,[.3,.2,1.]);x/=np.linalg.norm(x);y=np.cross(n,x);ph=rng.uniform(0,6.3,3);v=[c+n*h];N=[n];t=[]
    for i in range(1,rings+1):
        u=i/rings
        for j in range(seg):
            a=j*2*np.pi/seg;e=1+.20*np.sin(a*2+ph[0])+.13*np.sin(a*5+ph[1])*u;d=x*np.cos(a)+y*np.sin(a);k=h*(np.cos(u*np.pi/2)**.7)*(1+.22*np.sin(a*3+ph[2]+u*5))-(.05*r if i==rings else 0)
            v.append(c+d*r*u*e+n*k-np.array([0,1,0])*.25*r*u*u*(1-n[1]));m=n*(1-.75*u*u)+d*u;N.append(m/np.linalg.norm(m))
    for j in range(seg):
        k=(j+1)%seg;t.append([0,1+j,1+k])
        for i in range(rings-1): a=1+i*seg;t+=[[a+j,a+seg+j,a+seg+k],[a+j,a+seg+k,a+k]]
    return np.array(v),np.array(N),np.array(t)
def build():
    b=open(f'{RAW}/skin/plain/titan.bytes','rb').read();h,k,P,sc,N,C,S,T,end=lean.parse(b);X=P*sc;C=np.asarray(C).copy();N=np.asarray(N,float);a=C[:,3].copy();c=C[:,:3]/255.
    gold=a==250;core=a<100;gem=(np.ptp(C[:,:3],axis=1)>40)&(a>244)&(a<254)&~gold
    C[:,:3]=(168,172,180);C[:,3]=249;C[gold,:3]=(178,172,162);C[core,:3]=(124,126,134)
    rng=np.random.default_rng(4);f=np.where((N[:,1]>.55)&(X[:,1]>.9)&~((X[:,2]>.12)&(np.abs(X[:,0])<.45)&(X[:,1]>2.3)))[0];f=f[np.argsort(-(N[f,1]+.5*rng.random(len(f))))];take=[]
    for i in f:
        if all(np.linalg.norm(X[i]-X[j])>.24 for j in take): take.append(i)
        if len(take)>=26: break
    PP=[P];NN=[N];CC=[C];SS=[S];TT=[T];o=len(P)
    for i in take:
        r=rng.uniform(.07,.15)*(1 if X[i,1]>2.2 else .7);v,n,t=cushion(X[i]-N[i]*.012,N[i]*.6+np.array([0,.6,0]),r,r*.42,rng);w=lean.corner_normals(v,t,np.full(len(t),180.))[0] if 0 else n
        # кость та же, что у самой весомой кости под подушкой
        q=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);t=np.where(((q*n[t].mean(1)).sum(1)<0)[:,None],t[:,::-1],t)
        PP.append(np.round(v/sc).astype(int));NN.append(n);CC.append(np.tile([*MOSS_,255],(len(v),1)));SS.append(np.tile(S[i],(len(v),1)));TT.append(t+o);o+=len(v)
    P,N,C,S,T=(np.vstack(q) for q in(PP,NN,CC,SS,TT));sc2=sc
    if np.abs(P).max()>32767: g=np.abs(P).max()/32767.;P=np.round(P/g).astype(int);sc2=sc*g
    open(f'{RAW}/titan_idol.bytes','wb').write(h+lean.pack(P,sc2,N,C,S,T)+b[end:]);print('подушек',len(take),'точек',len(P),'треугольников',len(T))
if __name__=='__main__': build()
