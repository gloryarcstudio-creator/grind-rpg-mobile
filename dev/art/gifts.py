"""Дары Древа душ: три цветка (ярость, жизнь, удача), дно, оправа с гнёздами и камни уровней. Собирает их вместе Game/TreeWindow.cs.
gifts.py [ПАПКА] — по умолчанию Icons проекта. gift_N цветок ветви N, gift_Ng он же с золотым рядом (дар раскрыт полностью), gift_bedN дно,
gift_rimM оправа на M уровней (бронза), gift_goldM она же золотая, gift_gemN и gift_gemg камень уровня, gift_pick сияние вокруг выбранного."""
import sys,os
from multiprocessing import Pool
import numpy as np
import mint as M
from mint import Art,nd
import frames as F
from frames import grid,sm,rgb,aa,over,metal,rope
R0=36.          # на этом радиусе лежит край оправы, лепестки растут из-под неё; поле цветка 128
# ступени цвета лепестка: тень, полутень, цвет, свет, край
FLOWER=[dict(rows=((10,62.,13.5,'t',(0x2A0408,0x7A0E14,0xB8241A,0xE8502A,0xFF9A5A),.5),(10,57.,13.5,'t',(0x4A0608,0xB01E12,0xF0481E,0xFF8238,0xFFD08A),0.),(10,48.,11.,'t',(0x7A1A06,0xE0560E,0xFF9A26,0xFFCE58,0xFFF2B8),.5)),stamen=((0x7A3A08,0xE09418,0xFFD94E,0xFFF2A0,0xFFFFF0),(0x5A1408,0xB84410,0xF07A22,0xFFB050,0xFFE0A0))),
 dict(rows=((8,60.,18.5,'r',(0x04241C,0x0C5238,0x1A8450,0x3CB468,0x8AE48A),.5),(8,55.,16.5,'r',(0x083A20,0x178440,0x3CC452,0x86EA66,0xD6FF9E),0.),(8,46.5,13.,'r',(0x2A5410,0x6AA81E,0xB8E63C,0xE6FA7A,0xFFFFD0),.5)),stamen=((0x8A6A20,0xE8C04A,0xFFF0A0,0xFFFCE0,0xFFFFFF),(0x1E5A1E,0x4AA030,0x9ADE50,0xD0F890,0xFFFFE0))),
 dict(rows=((7,62.,17.,'l',(0x160834,0x3A1C86,0x5E34C4,0x8A60EA,0xC0A0FF),.5),(7,57.,15.5,'l',(0x2A0E5E,0x6A32C8,0x9E5CF4,0xC694FF,0xECD4FF),0.),(7,47.5,12.5,'l',(0x5A1E8E,0xB060E0,0xE09AFF,0xF8CCFF,0xFFF4FF),.5)),stamen=((0x7A4A08,0xE0A020,0xFFE060,0xFFF6B0,0xFFFFF0),(0x5A1A7A,0xA850D0,0xE8A0F8,0xFFD0FF,0xFFF0FF)))]
def petal(a,far,w,kind):
    """лепесток от середины вдоль угла a: t язык пламени с загнутым концом, r круглый с ямкой, l острый с широкой серединой"""
    t=np.linspace(0,1,26);r=R0-10+(far-R0+10)*t
    if kind=='t': q=np.clip((t-.42)/.58,0,1);h=w*np.where(t<.42,.72+.28*np.sin(t/.42*np.pi/2),(1-q)**1.02*(1+.42*q));bend=.30*np.clip(t-.35,0,1)**1.7
    elif kind=='r': h=w*np.sqrt(np.clip(1-np.clip((t-.52)/.48,0,1)**2.6,0,1))*(.55+.45*np.sin(np.pi*np.clip(t,0,.52)/1.04));bend=0*t
    else: q=np.clip((t-.48)/.52,0,1);h=w*np.where(t<.48,.66+.34*np.sin(t/.48*np.pi/2),(1-q)**.88*(1+.30*q));bend=0*t
    h=np.maximum(h,.05);A=a+bend;c=np.stack([np.cos(A),np.sin(A)],1);n=np.stack([-np.sin(A),np.cos(A)],1);L=64+c*r[:,None]-n*h[:,None];Q=64+c*r[:,None]+n*h[:,None]
    if kind=='r': tip=(L[-1]+Q[-1])/2-c[-1]*1.6;return np.vstack([L,[tip],Q[::-1]]),64+c*r[:,None]
    return np.vstack([L,Q[::-1]]),64+c*r[:,None]
def flower(b,gold=False,size=256):
    s=Art(size,4);D=FLOWER[b];x,y=s.xy();q=np.hypot(x-64,y-64)
    for j,(n,far,w,kind,col,turn) in enumerate(D['rows']):
        mat='gold' if gold and j==0 else col
        for k in range(n):
            a=(k+turn)*2*np.pi/n-np.pi/2+.06*np.sin(k*2.3+j);f=far*(1+.03*np.sin(k*3.7+j*2));P,mid=petal(a,f,w,kind);m=s.poly(*P);sl=None
            d=np.stack([np.cos(a),np.sin(a)]);u=np.clip(((x-64)*d[0]+(y-64)*d[1]-R0+4)/(f-R0),0,1);v=(-(x-64)*d[1]+(y-64)*d[0])/w
            def tex(s_,sh,dist,u=u,v=v,m=m):       # к корню темнее, к концу светлее, вдоль тонкие прожилки и ямка посередине
                c=s_.cut(m)[:2];uu,vv=u[c],v[c];return -.30*(1-uu)**1.5+.10*uu+.045*np.sin(vv*17)*(1-uu*.5)-.10*np.exp(-(vv/.10)**2)*(1-uu)+.10*np.exp(-((abs(vv)-.42)/.22)**2)*uu
            s.part(m,mat,'dome',r=w*.62,k=.62,spec=.34 if mat!='gold' else .7,pw=11,gap=1.0,sh=.50,grad=.10,tex=tex,rim=.30,rimc=0xFFC0A0 if b==0 else 0xC0FFE0 if b==1 else 0xC0B8FF)
    rng=np.random.default_rng(b);n=13                      # тычинки выглядывают из-под оправы
    for k in range(n):
        a=k*2*np.pi/n+rng.uniform(-.1,.1);r=R0+rng.uniform(3.2,6.5);p=64+np.array([np.cos(a),np.sin(a)])*r;e=64+np.array([np.cos(a),np.sin(a)])*(R0-3);s.part(s.line(np.array([e,p]),1.3),D['stamen'][1],'dome',gap=.55,sh=.3);s.part(s.disc(*p,2.1),D['stamen'][0],'dome',spec=.8,gap=.7,sh=.4)
    sh=np.clip(1-(q-R0)/6,0,1)**1.4*.55;s.c*=(1-sh)[...,None]
    return s.done(1.5)
# середина цветка под оправой не видна, но при росте мелькает, поэтому она залита тёмным
def bed(name,col,N=128):
    """дно: тёмная эмаль, к краю разгорается цветом ветви, сверху отсвет"""
    x,y=grid(N,N);r=np.hypot(x-N/2,y-N/2)/(N/2);d=(1-r)*N/2;c=rgb(col);t=sm(.10,1.,r)[...,None];C=(c*.20+rgb(0x0E0A18)*.55)*(1-t)+c*.92*t;C=C*(1-.40*sm(0,1,(N/2-y)/(N*.55))[...,None]*t)
    C=C+c*.55*np.exp(-(((x-N*.5)/(N*.34))**2+((y-N*.93)/(N*.16))**2))[...,None]                       # снизу отражённый свет
    C=C*(1-.62*np.exp(-np.maximum(d,0)/5.)*np.clip(1.25-y/N,0,1))[...,None]                              # тень от оправы
    e=((x-N*.43)/(N*.36))**2+((y-N*.27)/(N*.17))**2;g=.38*np.clip(1-e,0,1)**.55*np.clip(1.15-(y-N*.10)/(N*.34),0,1);C=C+g[...,None]*(1-C)*.8
    F.save(name,np.clip(C,0,1),aa(d-.5))
def rim(name,m,ramp,N=192):
    """оправа: валик, жёлоб с гнёздами под камни (m штук от верха по часовой), внутренний бортик"""
    x,y=grid(N,N);U=N/2;r=np.hypot(x-U,y-U);d=U-3-r;W=.262*U;c=np.zeros((*x.shape,3));a=.55*np.exp(-np.maximum(0,np.hypot(x-U,y-U-1.8)-(U-6))**2/9.)*(r<U)
    c,a=over(c,a,np.broadcast_to(rgb(0x0B0A12),c.shape),aa(d)*aa(W-d))
    H=np.maximum(rope(d,1.8,W*.30,W*.17),rope(d,W*.78,W-1.2,W*.13));H=np.maximum(H,W*.05*sm(1.8,4,d));
    # между гнёздами перемычки-лепестки
    A=np.arctan2(x-U,-(y-U));z=(A/(2*np.pi)*m+.5)%1-.5;rc=U-3-W*.54;arc=2*np.pi*rc/m;g=W*(.27 if m>5 else .31);w=abs(z)*arc
    if m<=5: s_=min(arc*.5-W*.42,W*(1.05 if m==3 else .62));D=g-np.hypot(np.maximum(w-s_,0),r-rc)       # гнездо вытянуто вдоль дуги
    else: D=g-np.hypot(w,r-rc)
    H=np.where(D>-W*.10,np.maximum(H,0),H);lip=rope(D,-W*.12,W*.015,W*.09);H=np.maximum(H*(D<-W*.06),0)+lip
    bump=np.clip(.5-np.minimum(1,abs(.5-abs(z))*arc/(W*.16)),0,.5)*(abs(r-rc)<W*.26);H=H+nd.gaussian_filter(bump*W*.20,F.S*.6)
    H=nd.gaussian_filter(H,F.S*.45);M_=metal(H,ramp,1.,.75);k=.80+.28*sm(1.,-.6,(y-U)/U);M_=M_*k[...,None]*(1-.34*np.clip(1-(np.abs(r-rc)/(W*.27))**4,0,1)*(D<-W*.10))[...,None];c,a=over(c,a,np.clip(M_,0,1),aa(d-1.4)*aa(W-.9-d))
    hole=rgb(0x14101E)*(1+.9*np.clip((r-rc)/(W*.3)*np.where(y>U,1,-1),-.6,1))[...,None];c,a=over(c,a,np.clip(hole,0,1),aa(D-.4));F.save(name,c,a)
def gem(name,cols,m,N=None):
    """камень гнезда. m=10 круглый, 5 и 3 изогнуты по дуге оправы: рисуется верхний, остальные код поворачивает"""
    U=96.;W=.262*U;rc=U-3-W*.54;arc=2*np.pi*rc/m;g=W*(.27 if m>5 else .31)*.94;s_=min(arc*.5-W*.42,W*(1.05 if m==3 else .62)) if m<=5 else 0;w0=h0=72;x,y=grid(w0,h0)
    X=x-w0/2;Y=y-h0/2+(s_*s_/rc)*.5*0;cy=rc+0.;px=X;py=Y-rc;r=np.hypot(px,py);A=np.arctan2(px,-py);w=abs(A)*rc;D=g-np.hypot(np.maximum(w-s_,0),r-rc);t=np.clip(D/g,0,1);H=np.sqrt(np.maximum(0,1-(1-t)**2))*g*.8
    gy,gx=np.gradient(H,1/F.S);n=np.stack([-gx,-gy,np.ones_like(H)]);n/=np.linalg.norm(n,axis=0);L=np.array([-.45,-.75,.50]);L/=np.linalg.norm(L);df=np.tensordot(L,n,1);C=np.array([rgb(q) for q in cols]);u=np.linspace(0,1,len(C));v=np.clip(.46+.52*(df-.45)+.26*np.clip((r-rc)/g*-1,-1,1)*-1*.6,0,1);c=np.stack([np.interp(v,u,C[:,i]) for i in range(3)],-1)
    sp=np.exp(-(((A*rc+s_*.55+g*.10)/(g*.55+s_*.35))**2+((r-rc-g*.38)/(g*.20))**2));c=c+(1-c)*sp[...,None]*.95;a=aa(D);F.save(name,np.clip(c,0,1),a)
GEMS=[(0x5A0A06,0xC22A0E,0xFF7A22,0xFFD27A,0xFFF6DC),(0x06381E,0x148A3E,0x4CE070,0xC2FFB0,0xF6FFEC),(0x2A0E66,0x6A2CD0,0xB478FF,0xE6C8FF,0xFCF4FF)];GOLDG=(0x6A2E06,0xC87A10,0xFFC93A,0xFFF0A0,0xFFFFF0)
def pick(name='gift_pick',N=256):
    """сияние выбранного дара: золотое кольцо и короткие лучи"""
    x,y=grid(N,N);U=N/2;r=np.hypot(x-U,y-U)/U;A=np.arctan2(y-U,x-U);ray=.5+.5*np.cos(A*12);a=.95*np.exp(-((r-.675)/.020)**2)+.55*np.exp(-np.abs(r-.68)/.060)+.42*np.clip(1-(r-.68)/.30,0,1)**1.6*(r>.68)*ray**3;a=np.clip(a,0,1)*sm(1.,.94,r);t=np.exp(-((r-.675)/.030)**2)[...,None];c=rgb(0xFFC24A)*(1-t)+rgb(0xFFF8DC)*t
    F.save(name,c,a)
def job(k):
    kind,*a=k
    if kind=='flower': b,g=a;flower(b,g).save(f'{F.OUT}/gift_{b}{"g" if g else ""}.png',optimize=True)
    else: globals()[kind](*a)
JOBS=[('flower',b,g) for g in(False,True) for b in range(3)]+[('bed',f'gift_bed{i}',c) for i,c in enumerate((0xD8441E,0x2FA04E,0x8848DC))]+[('bed','gift_bedx',0x465078)]+[('rim',f'gift_{n}{m}',m,r) for m in(3,5,10) for n,r in(('rim','bronze'),('gold','gold'))]+[('gem',f'gift_gem{b}_{m}',g,m) for m in(3,5,10) for b,g in zip('012g',GEMS+[GOLDG])]+[('pick',)]
if __name__=='__main__':
    os.makedirs(F.OUT,exist_ok=True)
    with Pool(4) as p: p.map(job,JOBS,chunksize=1)
