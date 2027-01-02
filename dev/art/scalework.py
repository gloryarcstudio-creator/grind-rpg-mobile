"""Роспись Огнекрыла по его портрету: багровая чешуя с тёмным корнем и светлой кромкой, мелкая чешуя морды, светлая нижняя челюсть, пластины груди цвета песка, перепонка с тонкими жилами. Точки в метрах фигуры, x зеркален
Где какая часть, пишет note() при сборке модели в models/skin/tufts/dragon.npz."""
import numpy as np,os
from scipy.spatial import cKDTree
def hexc(h): return np.array([(h>>16)&255,(h>>8)&255,h&255])/255.
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*np.asarray(t,float)[:,None]
def ramp(t,L): L=np.array([hexc(x) for x in L]);k=np.clip(t,0,.9999)*(len(L)-1);i=k.astype(int);return L[i]+(L[i+1]-L[i])*(k-i)[:,None]
SUN=np.array([.35,.80,.50])/np.linalg.norm([.35,.80,.50])
def note(k):
    """k — во сколько раз фигура больше чертежа"""
    import wyrm
    P=[];part=[];pid=[]
    for L,i in wyrm.NOTE['part']:
        for j,m in enumerate(L):
            A=m.v[m.f]*k;e=max(np.linalg.norm(A-np.roll(A,1,1),axis=2).max(1).mean()*1.3,.001);n=int(np.clip(np.ceil(e/(.014 if i==2 else .035)),1,12));W=np.array([(a,b,n-a-b) for a in range(n+1) for b in range(n+1-a)],float)/n;q=np.einsum('wi,tij->wtj',W,A).reshape(-1,3);q=q[np.unique(np.round(q/(.006 if i==2 else .012)).astype(int),axis=0,return_index=True)[1]]          # точки по всей грани, не только в углах
            P.append(q);part.append(np.full(len(q),i));pid.append(np.full(len(q),j))
    B=np.array(wyrm.NOTE['belly']);B[:,[0,1,2,9,10,12]]*=k
    np.savez(os.path.join(os.path.dirname(os.path.abspath(__file__)),'models/skin/tufts/dragon.npz'),P=np.vstack(P),part=np.concatenate(part),pid=np.concatenate(pid),belly=B,head=np.r_[wyrm.PV,wyrm.KH,k])
FINE=18.;THROAT=96          # метка нёба: светится вполсилы
def tiles(u,v,k):
    """чешуя внахлёст: 0 у корня, 1 на кромке, номер чешуйки и насколько точка сбоку"""
    u,v=u*k,v*k;h=np.zeros_like(u);n=np.zeros(np.shape(u),int);s_=np.zeros_like(u)
    for j in(0,1,2): r=np.floor(v)+j;o=.5*(r%2);c=np.floor(u+o)+.5-o;x=(u-c)/.72;d=np.maximum(np.abs(x),0)**1.5+np.maximum((v-r)/-1.55,0)**1.25;on=d<1;h=np.where(on,d,h);s_=np.where(on,x,s_);n=np.where(on,(r*131+np.floor(c*2)*17).astype(int),n)
    return h,n%997,s_
def local(q,z):
    """точки в осях головы до увеличения: |x|, высота и вперёд от середины черепа"""
    PV=z['head'][:3];KH,M=z['head'][3:5];a=(q/M-PV)/KH+PV-[0,2.42,1.32];return np.abs(a[:,0]),a[:,1],a[:,2]
def mouth(X,Zj,Yj,ny,pid): return (pid==2)&(X<np.interp(Zj,[.02,.16,.32,.47,.532,.548],[.118,.104,.076,.052,.028,0.])-.006)&(Yj>-.075)&(ny>-.1)
def fangs(X,Y,Z,S,pid): return (S<.385)&(Z>.05)&((pid==1)&(Y<-.070)&(X<.17)|(pid==2)&(Y>-.139)&(X<.125))
def label(m,z,mark):
    """пластины груди светятся там, где на рисунке рыжее: жар в стыках. Зубы в вершинах светлее, иначе роспись их не поднимет, нёбо без блеска"""
    C=m['C']=m['C'].copy();P=(m['P']*m['sc']).astype(float)*[-1,1,1];d,i=cKDTree(z['P']).query(P);part=np.where(d<.03,z['part'][i],0);pid=z['pid'][i];own=C[:,3]>=236;C[(part==2)&own,3]=mark
    X,Y,Z=local(P,z);V=C[:,:3].max(1)/255.;S=(V-C[:,:3].min(1)/255.)/np.maximum(V,.01);t=(part==1)&own&(C[:,3]!=250)&fangs(X,Y,Z,S,pid);C[t,:3]=np.round(C[t,:3]/V[t][:,None]*.94)
    f=(part==1)&own&~t&mouth(X,Z-.02,Y+.125,np.ones(len(P)),pid);C[f,3]=THROAT;return m
RED=(0x1A0608,0x40100C,0x781810,0xA22A16,0xDE7040)
TAN=(0x3A1A0E,0x74462A,0xA87844,0xCBA56C,0xE8CFA0)
HOT=[0.]          # где роспись сама светится: там тень щелей не нужна
def paint(p,nn,c0,col,k,al,bulge,rel,K,z,SCALE,HORN):
    hot_=np.zeros(len(p));HOT[0]=hot_;q=p*[-1,1,1];d,i=cKDTree(z['P']).query(q,workers=-1);part=np.where(d<.06,z['part'][i],0);pid=z['pid'][i];L=nn@SUN;V=c0.max(1);S=(V-c0.min(1))/np.maximum(V,.01);G=np.random.default_rng(3).random((1000,2));dab=K.fbm(p@np.array([[.82,.57,0],[-.57,.82,0],[0,0,1.]]).T,(7,18,11),3);big=K.fbm(p,3.5,3);grain=K.noise(p,170.)-.5
    red=(c0[:,0]>c0[:,1]*2.1)&(S>.45)
    # чешуя тела: у каждой свой тон, корень почти чёрный, посередине ребро, кромка сбита до рыжего
    f=(part==0)&(k==SCALE)
    if f.any():
        t=np.clip(rel[f,1],0,1);own=rel[f,5];side=np.clip(np.abs(rel[f,6]),0,1);back=sm(.30,.16,c0[f].max(1));v=.12+.50*sm(.05,.85,t)+.10*(own-.5)+.07*dab[f]+.06*big[f]+.05*sm(.3,.0,side)*sm(.2,.6,t)+.05*grain[f]+.08*(L[f]-.2);c=ramp(v,RED);rim=sm(.28,.55,bulge[f])*sm(.45,.9,t);c=mix(c,ramp(.80+.12*own,RED),.62*rim);wine=ramp(v*.72,(0x12060C,0x2E0C16,0x5A1620,0x8C2A26,0xC86A4C));col[f]=mix(c,wine,.75*back)
    f=(part==0)&(k!=SCALE)&(k!=HORN)&(al>=236)&(al!=250)&(c0[:,0]>1.35*np.maximum(c0[:,1],c0[:,2]))&(V<.9)          # голая кожа между чешуёй
    if f.any(): col[f]=ramp(.34+.10*dab[f]+.06*grain[f]+.06*(L[f]-.2),RED)
    # голова: мелкая чешуя, нижняя челюсть и щёки светлые
    X,Y,Z=local(q,z);Zj,Yj=Z-.02,Y+.125
    f=(part==1)&(al>=236)&(al!=250)&red
    if f.any():
        low=pid[f]==2;u=np.where(low,np.arctan2(X[f],-Y[f])*.12,np.arctan2(X[f],Y[f]+.06)*.155);h,n,s_=tiles(u,Z[f]+np.where(low,0,.10*Y[f]),FINE);row=(Z[f]-.06)*13;nose=~low&(np.arctan2(X[f],Y[f]+.06)<.30)&(Z[f]>.06)&(Z[f]<.55);h=np.where(nose,1-(row-np.floor(row)),h);n=np.where(nose,np.floor(row).astype(int)%997,n);o=G[n];v=.50-.34*sm(.35,.0,h)+.20*sm(.25,.9,h)*(1-.0*h)-.30*sm(.90,1.,h)+.16*(o[:,0]-.5)+.06*dab[f]+.05*grain[f]+.12*(L[f]-.1)-.03*big[f];c=ramp(v,RED);lit=sm(.62,.84,h)*sm(.94,.88,h)*sm(-.2,.6,L[f]);c=mix(c,hexc(0xE07A4A),.34*lit);rim=sm(.34,.62,bulge[f]);col[f]=mix(c,hexc(0xE0844E),.40*rim)
    f=(part==1)&(al>=236)&(al!=250)&~red&(pid==2)&(k!=HORN)
    f=(part==1)&(pid<2)&(al>=236)&red;e=np.linalg.norm(np.c_[X-.071,Y-.011,(Z-.595)*.5],axis=1);col[f]=mix(col[f],hexc(0x140405),sm(.026,.018,e[f]))          # ноздри
    f=(part==1)&(pid==2)&(al>=236)&(al!=250)&~red&(S>.18)&(Y>-.27)&(X<.19)
    if f.any(): h,n,s_=tiles(np.arctan2(X[f],-Yj[f])*.12,Zj[f],15.);o=G[n];v=np.clip(.30+.62*V[f],0,1)-.20*sm(.34,.0,h)-.22*sm(.90,1.,h)+.10*(o[:,0]-.5)+.07*dab[f]+.04*grain[f]+.08*(L[f]-.1);col[f]=ramp(v,TAN)
    # пластины груди: мазки вдоль, нижний край светлый, под соседней тень с отсветом жара
    f=(part==2)&(al>=236)
    if f.any():
        g4,i4=cKDTree(z['P']).query(q[f],k=8,workers=-1);own=pid[f].copy();best=np.full(f.sum(),9.)
        for j in range(8):          # где пластины лежат друг на друге, точка принадлежит той, чью поверхность продолжает
            B=z['belly'][np.where(z['part'][i4[:,j]]==2,z['pid'][i4[:,j]],own)];r=q[f]-B[:,:3];t=(r*B[:,6:9]).sum(1)/B[:,9];pn=(r*B[:,3:6]).sum(1)-t*B[:,10];ab=np.abs(np.arctan2(r[:,0],pn)/B[:,11]);tb=t+.52*(1-np.minimum(ab,1))**1.15-.16;up=np.interp(tb,[-.15,.0,.30,.80,1.0,1.35],[.046,.053,.048,.036,.022,-.012])*(1-.30*ab*ab)*z['head'][4];e=np.abs(np.hypot(pn,r[:,0])-B[:,12]-up)+.5*g4[:,j]+.5*np.maximum(tb-1.30,0);on=(e<best)&(z['part'][i4[:,j]]==2);best[on]=e[on];own[on]=z['pid'][i4[on,j]]
        B=z['belly'][own];c,n_,e,se,sn,an,rr=B[:,:3],B[:,3:6],B[:,6:9],B[:,9],B[:,10],B[:,11],B[:,12];r=q[f]-c;t=(r*e).sum(1)/se;pn=(r*n_).sum(1)-t*sn;A=np.arctan2(r[:,0],pn)/an;ab=np.abs(A);tb=t+.52*(1-np.minimum(ab,1))**1.15-.16
        w=np.c_[A*9,tb*1.6,own*7.3];st=K.fbm(w,1.,3);w2=np.c_[A*26,tb*2.6,own*3.1];s2=K.fbm(w2,1.,2);v=.69-.22*sm(.30,.95,tb)+.16*st+.07*s2+.05*grain[f]+.08*np.exp(-(A/.10)**2)-.24*sm(.74,1.,ab)+.07*(G[own*7%1000,0]-.5)+.10*(L[f]-.2);o=ramp(v,TAN)
        edge=sm(.02,-.06,tb);o=mix(o,hexc(0xF2DDB0),.55*edge);wob=.05*K.noise(p[f],16.)-.025;hot=sm(.62,.86,tb+wob);o=mix(o,o*[1.12,.72,.44],.8*hot);g=sm(.84,.89,tb+wob)*sm(.96,.80,ab);deep=sm(1.02,1.14,tb);hot_[f]=np.maximum(np.maximum(g*(1-deep),.6*hot),.42);o=mix(o,hexc(0xFF7A12),g);o=mix(o,hexc(0xFFC040),sm(.90,.97,tb+wob)*g);o=mix(o,hexc(0x5E2A14),deep);col[f]=o
    # жар: в стыках пластин жёлто-рыжий, в пасти от жёлтого в горле к багровому у губ
    f=(part==2)&(al<200);hot_[f]=1
    if f.any(): h=np.clip(.55+.9*K.fbm(p[f],7.,2)+.4*(K.noise(p[f]+3,30.)-.5),0,1);col[f]=ramp(h,(0xB02808,0xE0500C,0xFF8418,0xFFB43C))
    f=(part==1)&(al<200)&(al!=THROAT)&(np.abs(Y+.09)<.10)&(pid<3)&(X<.11);hot_[f]=1
    if f.any(): g=np.hypot(X[f]/.083,(Z[f]-.085)/.125);col[f]=ramp(np.maximum(.06+.78*g**1.7,(Z[f]-.16)/.38)+.14*K.fbm(p[f],9.,2),(0xFFF0A0,0xFFB834,0xF8701A,0xC03410,0x6A180C,0x40100C))
    tooth=(part==1)&(al>=236)&(al!=250)&fangs(X,Y,Z,S,pid);f=(part==1)&(al==THROAT)          # нёбо и язык: к горлу горячее
    if f.any(): t_=sm(.5,.05,Zj[f]);tg=np.exp(-(X[f]/.034)**2)*sm(-.02,.005,Yj[f]);col[f]=ramp(.14+.26*tg+.62*t_+.08*dab[f]-.14*np.exp(-(X[f]/.006)**2)*tg,(0x3A0A08,0x8A1E12,0xC83A18,0xF4701C,0xFFB040));hot_[f]=.4+.5*t_
    f=tooth;hot_[f]=.7
    if f.any(): l=np.where(pid[f]==2,(Yj[f]+.012)/.05,(-.080-Y[f])/.06);col[f]=ramp(.35+.65*sm(-.1,.8,l)+.06*dab[f]+.05*grain[f],(0x8A5C3C,0xD8B888,0xF4E4BC,0xFFF6DE))
    # перепонка: просвечивает красным, у края рыжая, жилы тонкие и тёмные
    f=(part>=3)&red|(part>=3)&(S>.3)
    if f.any():
        m1=np.abs(K.fbm(p[f],4.2,3));m2=np.abs(K.fbm(p[f]+6,10.,2));ve=np.maximum(.8*sm(.034,.006,m1),.35*sm(.040,.01,m2));v=c0[f]*(1.16+.34*big[f]+.16*dab[f]+.08*grain[f])[:,None];v=v*mix(np.ones((f.sum(),3)),np.array([1.06,1.5,1.35]),sm(-.1,.5,big[f]));col[f]=np.clip(v*(1-.42*ve)[:,None]*mix(np.ones((f.sum(),3)),np.array([1.,.72,.8]),ve),0,1)
    return col
