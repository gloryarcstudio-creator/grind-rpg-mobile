"""Полы арен боссов: плиты со стёртыми краями, сколами и трещинами, инкрустация, битый лёд, борозды в земле, намёты.
Всё лежит ниже 3,5 см (круги ударов рисуются на 4,5), поэтому объём здесь делает свет: у края плиты нормаль наклонена наружу.
Арены собирает courts.py, слоем выше их никто не клеит."""
from road import *
def ccw(P): P=np.asarray(P,float);x,y=P[:,0],P[:,1];return P if (x*np.roll(y,-1)-y*np.roll(x,-1)).sum()>0 else P[::-1]
def area(P): return 0. if len(P)<3 else abs((P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum())/2
def inset(P,d):
    """многоугольник внутрь на d вдоль биссектрис; острый угол не выстреливает"""
    e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None]+1e-9;n=np.c_[-e[:,1],e[:,0]];b=n+np.roll(n,1,0);L=np.linalg.norm(b,axis=1)[:,None];b/=L+1e-9;return P+b*np.minimum(d/np.maximum(L/2,.45),d*1.9)
def out(P): e=np.roll(P,-1,0)-P;e/=np.linalg.norm(e,axis=1)[:,None]+1e-9;n=-np.c_[-e[:,1],e[:,0]];b=n+np.roll(n,1,0);return b/(np.linalg.norm(b,axis=1)[:,None]+1e-9)
def clip(P,a,n):
    """часть выпуклого многоугольника по ту сторону прямой, куда смотрит n"""
    d=(P-a)@n;o=[]
    for i in range(len(P)):
        j=(i+1)%len(P)
        if d[i]>=0: o.append(P[i])
        if (d[i]>=0)!=(d[j]>=0): o.append(P[i]+(P[j]-P[i])*d[i]/(d[i]-d[j]))
    return np.array(o)
def tidy(P,least=.085):
    """слипшиеся точки сливаются, иначе на них торчат шипы"""
    P=[np.array(p) for p in P]
    while len(P)>3:
        L=[np.linalg.norm(P[i]-P[i-1]) for i in range(len(P))];i=int(np.argmin(L))
        if L[i]>=least: break
        P[i-1]=(P[i]+P[i-1])/2;P.pop(i)
    return np.array(P)
def worn(P,rng,step=.30,rough=.012,chip=.30,big=.10,least=.085):
    """обводка плиты, по которой ходили: углы сбиты, длинные края чуть выщерблены"""
    P=tidy(ccw(P),least);n=len(P);o=[]
    for i in range(n):
        a,p,b=P[i-1],P[i],P[(i+1)%n];u,v=a-p,b-p;lu,lv=np.linalg.norm(u),np.linalg.norm(v);u/=lu+1e-9;v/=lv+1e-9
        if u@v>-.86:      # настоящий угол
            c=min(rng.uniform(.11,.17) if u@v>.70 else rng.uniform(.018,.045) if rng.random()>chip else rng.uniform(.05,big),(.46 if u@v>.70 else .34)*lu,(.46 if u@v>.70 else .34)*lv)      # острый носок отламывается первым
            o+=[p+u*c*rng.uniform(.7,1.2),p+v*c*rng.uniform(.7,1.2)]
        else: o.append(p)
        L=np.linalg.norm(b-p);k=int(L/step);q=np.array([-(b-p)[1],(b-p)[0]])/(L+1e-9)
        for j in range(1,k+1):
            t=j/(k+1)+rng.uniform(-.10,.10)/(k+1);o.append(p+(b-p)*t+q*rng.uniform(0,rough*2))
    return np.array(o)
def slab(P,h,col,rng,bevel=.045,mott=.07,tilt=.035,rough=.012,chip=.30,big=.10,step=.30,lite=1.17,dark=.46,sink=0.,top=.0350,edge=None,least=.085):
    """плита: тёмный бок, светлый стёртый край, верх в мягких пятнах"""
    P=worn(P,rng,step,rough,chip,big,least);n=len(P);c=P.mean(0);R=np.linalg.norm(P-c,axis=1).min();b=min(bevel,R*.42);Q=[P,inset(P,b),inset(P,b+min(.085,R*.34))];O=out(P);e=hexc(col);small=area(P)<.13
    tl=rng.normal(0,tilt,2);H=lambda q,y:h*y+((q-c)@tl)*.10-sink;y0=np.zeros(n)
    v=np.vstack([np.c_[Q[0][:,0],y0-.004,Q[0][:,1]],np.c_[Q[1][:,0],np.minimum(H(Q[1],1.),top),Q[1][:,1]],np.c_[Q[2][:,0],np.minimum(H(Q[2],.985),top),Q[2][:,1]],[[c[0],min(h*.975-sink,top),c[1]]]])
    f=[];[f.extend([[k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n],[k*n+i,(k+1)*n+(i+1)%n,(k+1)*n+i]]) for k in(0,1) for i in range(n)];f+=[[2*n+i,2*n+(i+1)%n,3*n] for i in range(n)];f=np.array(f)[:,::-1]
    N=np.vstack([np.c_[O[:,0]*.88,np.full(n,.47),O[:,1]*.88],np.c_[O[:,0]*.36,np.full(n,.93),O[:,1]*.36],np.c_[O[:,0]*.03+tl[0],np.ones(n),O[:,1]*.03+tl[1]],[[tl[0],1,tl[1]]]]);N/=np.linalg.norm(N,axis=1)[:,None]
    ph=rng.random(4)*6;m_=lambda q:1+mott*(np.sin(q[:,0]*5.3+ph[0])*np.sin(q[:,1]*4.7+ph[1])+.5*np.sin(q[:,0]*11+q[:,1]*7+ph[2]))
    warm=np.array([1.02,1.,.97]);E_=e if edge is None else np.asarray(edge,float);C=np.vstack([np.tile(e*dark if edge is None else E_*.8,(n,1)),E_*warm*(lite*(1+.06*np.sin(np.arange(n)*2.1+ph[3])))[:,None],e*m_(Q[2])[:,None],(e*.97*m_(c[None])[:,None])]);C=np.clip(C,0,1)
    if small: g=f[:2*n].tolist()+[[n+i,3*n,n+(i+1)%n] for i in range(n)];f=np.array(g)      # мелочи второе кольцо ни к чему
    m=M(v,f,C[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,N[f],C[f]);m.calm=.35;return m      # calm: углы плиты почти не темнеют от соседей, иначе от них по верху бегут лучи
def split(P,rng,gap=.011):
    """плита треснула: два куска с ломаным швом между ними. Тонких осколков не бывает; шов остаётся в split.seam"""
    P=ccw(P);n=len(P);L=np.linalg.norm(np.roll(P,-1,0)-P,axis=1);s=np.r_[0,np.cumsum(L)];split.seam=None
    def at(t): i=min(int(np.searchsorted(s,t,side='right'))-1,n-1);return i,P[i]+(P[(i+1)%n]-P[i])*(t-s[i])/L[i]
    for _ in range(30):
        t0=rng.random()*s[-1];t1=(t0+s[-1]*rng.uniform(.36,.64))%s[-1];(i,a),(j,b)=sorted((at(t0),at(t1)),key=lambda q:q[0]);d=b-a;D=np.linalg.norm(d)
        if i==j or D<.20: continue
        cos=[abs(d@(P[(k+1)%n]-P[k]))/(D*L[k]+1e-9) for k in(i,j)]
        if max(cos)>.62 or min(min(np.linalg.norm(q-P[k]),np.linalg.norm(q-P[(k+1)%n])) for q,k in((a,i),(b,j)))<.10: continue
        q=np.array([-d[1],d[0]])/D;k=max(2,int(D/.20));T=[a+d*(u+1+rng.uniform(-.25,.25))/(k+1)+q*rng.uniform(.010,.055)*(1 if u%2 else -1) for u in range(k)];A=np.array([a]+T+[b]);X=np.vstack([A+q*gap,P[j+1:],P[:i+1]]);Y=np.vstack([A[::-1]-q*gap,P[i+1:j+1]])
        if min(area(X),area(Y))>.24*area(P): split.seam=A;return [X,Y]
    return [P]
def groove(L,w,y,col,em=.8,dark=0x2A2622,ends=True,lift=.0022):
    """борозда с заливкой: тёмный край, внутри цвет. L ломаная (n,2)"""
    from courts import ribbon
    L=np.asarray(L,float);n=len(L);W=np.full(n,w);K=W*1.75
    if ends: W[[0,-1]]*=.25;K[[0,-1]]*=.35
    return ribbon(L,K,y,dark)+ribbon(L,W,y+lift,col,em)
def arc(r,a0,a1,step=.16): t=np.linspace(a0,a1,max(3,int(abs(a1-a0)*r/step)+1));return np.c_[np.cos(t)*r,np.sin(t)*r]
def sector(r0,r1,a0,a1,g=.020,step=.42):
    """кусок кольца со швом g"""
    k=lambda r:max(2,int((a1-a0)*r/step)+2);A=np.linspace(a0+g/r1,a1-g/r1,k(r1));q=max(r0,.12);D=np.linspace(a1-g/q,a0+g/q,k(r0)) if r0>.15 else np.array([(a0+a1)/2]);return np.vstack([np.c_[np.cos(A),np.sin(A)]*(r1-g),np.c_[np.cos(D),np.sin(D)]*(r0+g)])
def cells(rng,R0,R1,gap,cut=()):
    """дикий камень между кругами R0 и R1: ячейки, обрезанные по фигурам cut (выпуклые многоугольники)"""
    from scipy.spatial import Voronoi
    P=[]
    for _ in range(9000):
        a=rng.random()*6.2832;r=np.sqrt(rng.uniform(max(0,R0-.2)**2,(R1+.2)**2));p=np.array([np.cos(a)*r,np.sin(a)*r])
        if all(((p-q)**2).sum()>gap*gap for q in P): P.append(p)
    o=np.arange(30)*2*np.pi/30;vo=Voronoi(np.vstack([P,np.c_[np.cos(o),np.sin(o)]*(R1+2)]+([[[0,0]]] if R0>1 else [])));res=[]
    for i,p in enumerate(P):
        g=vo.regions[vo.point_region[i]]
        if -1 in g or len(g)<3: continue
        c=vo.vertices[g];c=ccw(c[np.argsort(np.arctan2(*(c-c.mean(0)).T))]);m=c.mean(0);r=np.linalg.norm(m)
        if r<R0 or r>R1: continue
        u=m/r;c=clip(c,u*R0,u)
        for da in(-.22,0,.22):
            if len(c)<3: break
            w=np.array([u[0]*np.cos(da)-u[1]*np.sin(da),u[0]*np.sin(da)+u[1]*np.cos(da)]);c=clip(c,w*R1,-w)
        for F in cut:       # отрезаем по той стороне фигуры, от которой ячейка дальше всего
            if len(c)<3: break
            F=ccw(F);e=np.roll(F,-1,0)-F;nn=np.c_[e[:,1],-e[:,0]]/(np.linalg.norm(e,axis=1)[:,None]+1e-9);best=max((clip(c,F[k],nn[k]) for k in range(len(F))),key=area);c=best
        if len(c)>=3:
            if area(c)>.035: res.append(c)
    return res
def mound(c,rx,rz,h,yaw,rng,cols,n=16,lean=.25):
    """намёт песка или холмик земли: край уходит в землю, свет мягкий"""
    a=np.arange(n)*2*np.pi/n;w=1+.08*np.sin(a*3+c[0]*9)+.06*np.sin(a*5+c[1]*7);t=turn(yaw);G=[];C=[]
    for k,y in((1.06,-.35),(.94,.10),(.78,.42),(.52,.80),(.26,.96),(.02,1.)): p=t.apply(np.c_[np.cos(a)*rx*w*k,np.full(n,h*y),np.sin(a)*rz*w*k+lean*rz*(1-k)])+V(c[0],0,c[1]);G.append(p);q=np.clip((y+.05)/.7,0,1);C.append(np.tile(hexc(cols[0])*(1-q)+hexc(cols[1])*q,(n,1)))
    return sheet(RG,G,np.vstack(C),B,flip=True)
def gouge(P,W,deep,cols):
    """борозда от когтя: по краям вывернутая земля, внутри темно. P ломаная, W полуширина в каждой точке"""
    P=np.asarray(P,float);n=len(P);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]+1e-9;s=np.c_[-d[:,1],d[:,0]];W=np.asarray(W,float);K=np.clip(W/(W.max()+1e-9),0,1);rows=[];N=[];C=[];dk,md,rm=[hexc(c) for c in cols]
    for u,y,nx,c in((-2.5,-.004,.10,md),(-1.55,.030,-.10,rm),(-.95,.017,.95,dk*1.5),(0,.005,0,dk),(.95,.017,-.95,dk*1.5),(1.55,.030,.10,rm),(2.5,-.004,-.10,md)):
        a=P+s*(W*u)[:,None];rows.append(np.c_[a[:,0],y*(.25+.75*K) if y>0 else np.full(n,y),a[:,1]]);q=np.c_[s[:,0]*nx,np.ones(n),s[:,1]*nx];o=np.sign(u)*(.75 if abs(u)==1.55 else .30 if abs(u)>2 else 0);q=q+np.c_[s[:,0]*o,np.zeros(n),s[:,1]*o];N.append(q/np.linalg.norm(q,axis=1)[:,None]);C.append(np.tile(c,(n,1))*(1+.05*np.sin(np.arange(n)*1.9+u))[:,None])
    v=np.vstack(rows);N=np.vstack(N);C=np.clip(np.vstack(C),0,1);f=[];[f.extend([[k*n+i,k*n+i+1,(k+1)*n+i+1],[k*n+i,(k+1)*n+i+1,(k+1)*n+i]]) for k in range(len(rows)-1) for i in range(n-1)];f=np.array(f);w=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);b=w[:,1]<0;f[b]=f[b][:,::-1]
    return M(v,f,C[f].mean(1),wrow(RG,len(v),B),np.zeros(len(f)),60,N[f],C[f])
def rift(p,t,L,w,rng,y=.018,col=0xF4FBFF,branch=.30,deep=0,step=.17,pull=.5):
    """трещина во льду: дрожит, то шире, то уже, ветвится под острым углом и сходит на нет. Отдаёт сетки и саму ломаную"""
    from courts import ribbon
    P=[np.asarray(p,float)];a=t;n=max(4,int(L/step))
    for _ in range(n): a+=rng.normal(0,.30)+(t-a)*pull;P.append(P[-1]+np.array([np.cos(a),np.sin(a)])*step*rng.uniform(.7,1.3))
    P=np.array(P);u=np.linspace(0,1,len(P));W=w*(1-u)**.75*rng.uniform(.55,1.35,len(P))+.0035;W[-1]=.001;o=ribbon(P,W,y-.002*deep,col)
    if deep<2:
        g=1
        for i in range(2,len(P)-2):
            if rng.random()<branch*(.8 if deep else 1): g=-g;o+=rift(P[i],np.arctan2(*(P[i+1]-P[i])[::-1])+g*rng.uniform(.45,.95),L*(1-u[i])*rng.uniform(.30,.6),W[i]*.62,rng,y,(0xE4F3FC,0xD4EAF8)[deep],branch*.8,deep+1,step*.85,pull)[0]
    return o,P
def shatter(rng,n,r1,r2):
    """звезда удара по льду: клинья сходятся к середине, снаружи второй ряд осколков; рёбра рваные"""
    a=np.arange(n)*2*np.pi/n+rng.uniform(-.13,.13,n);d=np.c_[np.cos(a),np.sin(a)];q=r1*rng.uniform(.72,1.25,n);w=r2*rng.uniform(.70,1.30,n);o=[]
    for i in range(n):
        j=(i+1)%n;o.append(np.array([d[i]*.05,d[i]*q[i],d[j]*q[j],d[j]*.05]))
        if rng.random()<.8: m=(d[i]*w[i]+d[j]*w[j])/2*rng.uniform(.85,1.25);o.append(np.array([d[i]*q[i],d[i]*w[i],m,d[j]*w[j],d[j]*q[j]]))
    return [ccw(p) for p in o]
