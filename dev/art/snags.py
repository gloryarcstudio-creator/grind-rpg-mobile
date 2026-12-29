"""Сухостой: голые деревья погоста (deadtree0..2) и горелые деревья огненной горы (charred0..1).
Ствол одной кожей: гребни коры идут винтом, у земли ствол сам расходится в корни; сучья ломаные, на сгибах отрастают ветви.
snags.py [имена]; потом trim.py .7 и press.py."""
import os,sys
from concurrent.futures import ProcessPoolExecutor
from lodes import *
import graves as GR
from relics import plug,put
B='Body';ASH=(0x4A4244,0x8A7E78,0xC2B6A6);COAL=(0x181316,0x3C3238,0x74666A);HOT=0xFF6A1E;LAVA=0xFFC04A;RED=0xB8380E;SOOT=0x6A2414     # жар в трещинах; soultree.py подставляет сюда свет душ
def tube(rng,P,rs,n,pal,ridge=.13,twist=.5,sub=2,flare=None,snap=None,cracks=(),b=B):
    """ветвь или ствол: гребни через один, борозды темнее; snap — цвет слома на конце; cracks — (борозда, от ряда, до ряда) с жаром внутри"""
    X=wood.smooth(np.array(P,float),sub);K=len(X);u=np.linspace(0,1,K);r=np.interp(np.linspace(0,len(P)-1,K),np.arange(len(P)),rs);T,U,W=wood.frames(X);j=np.arange(n)
    g=np.where(j%2,1-ridge*(.6+.8*rng.random(n)),1+.05*rng.random(n)) if n>4 else np.ones(n);G=g*(1+(rng.random((K,n))-.5)*.07);A=j*2*np.pi/n+twist*u[:,None];D=np.cos(A)[...,None]*U[:,None]+np.sin(A)[...,None]*W[:,None];Q=X[:,None]+D*(r[:,None]*G)[...,None]
    if flare is not None:
        ph,st,h0=flare;h=np.clip(1-(X[:,1]+.05)/h0,0,1)**2.1;dl=lambda q:np.exp(-(((np.arctan2(D[...,2],D[...,0])-q+np.pi)%(2*np.pi)-np.pi)/.40)**2);m=sum(s_*dl(q) for q,s_ in zip(ph,st))+.10;Q=X[:,None]+D*(r[:,None]*G*(1+m*h[:,None]))[...,None];Q[...,1]=np.where(h[:,None]>0,Q[...,1]-.05*h[:,None]*m,Q[...,1])
    d=np.clip((G-(1-ridge*1.1))/(ridge*1.15),0,1) if n>4 else np.full((K,n),.55)+.25*(j%2);C=ramp(d,pal)*(.88+.22*rng.random(n))[None,:,None]*(.86+.22*u)[:,None,None]*(1+.10*D[...,1])[...,None]
    e=np.zeros((K-1,n));seams=[]
    for c,i0,i1 in cracks:
        c=(2*c+1)%n
        i1=min(i1,K-2)
        for i in range(i0,i1+1): Q[i,c]=X[i]+(Q[i,c]-X[i])*.93;C[i,c]=hexc(RED) if i0<i<i1 else hexc(SOOT)
        for i in range(max(i0-1,0),i1+1): e[i,c]=e[i,(c-1)%n]=1
        L=[];w0=.24       # сама щель: узкая яркая лента по дну борозды
        for i in range(i0,i1+1): z=(.05 if i in(i0,i1) else 1.-.35*((i-i0)%2))*w0;q=X[i]+(Q[i,c]-X[i])*1.035;h=(Q[i,(c+1)%n]-Q[i,(c-1)%n])*z*.5;L.append([q-h,q,q+h])
        seams.append(sheet(RG,L,[[hexc(HOT),hexc(LAVA),hexc(HOT)]]*len(L),b,1.,wrap=False));z=seams[-1]
        if z.nn[0,0]@D[i0,c]<0: z.f=z.f[:,::-1];z.cc=z.cc[:,::-1];z.nn=-z.nn[:,::-1]
    m=sheet(RG,Q,C,b);m.em=np.repeat(e.reshape(-1),2)[:len(m.f)] if len(m.f)==(K-1)*n*2 else m.em
    if (m.nn[0,0]@D[0,m.f[0,0]%n])<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
    o=[m]+seams
    if snap is not None:      # слом: рваный край, светлая сердцевина
        t=T[-1];R1=Q[-1]+t*(r[-1]*np.where(j%2,.15,rng.uniform(.5,1.5,n)))[:,None];q=sheet(RG,[Q[-1],R1],[C[-1]*.9,np.tile(hexc(snap),(n,1))],b);q2=sheet(RG,[R1,np.tile(X[-1]-t*r[-1]*.2,(n,1))+D[-1]*r[-1]*.05],[np.tile(hexc(snap),(n,1)),np.tile(hexc(snap)*.55,(n,1))],b)
        for z,s_ in((q,1),(q2,1)):
            if (z.nn[0,0]@(D[-1,0] if z is q else t))<0: z.f=z.f[:,::-1];z.cc=z.cc[:,::-1];z.nn=-z.nn[:,::-1]
        o+=[q,q2]
    return o
def limbs(rng,p,d,L,r,dep,pal,o,tips,snap=None,wild=.5):
    """сук: идёт ломаной линией, на внешней стороне каждого сгиба ветвь поменьше, к концу тянется вверх"""
    n=(2,3,4)[dep];d=d/np.linalg.norm(d);ax=np.cross(d,V(0,1,0));ax=ax/(np.linalg.norm(ax)+1e-9) if abs(d[1])<.97 else V(1,0,0);up=np.cross(ax,d);P=[p];dd=d;turn_=[];sg=1 if rng.random()<.5 else -1
    for j in range(n):
        h=(up*rng.uniform(.25,.9)+ax*rng.uniform(.5,1.)*(1 if rng.random()<.5 else -1))*sg*wild if j else V(0,0,0);sg=-sg;dd=dd+h+V(0,.16+.10*(dep==2),0);dd/=np.linalg.norm(dd);P.append(P[-1]+dd*L/n*(1.12 if j%2 else .9));turn_.append((h,dd))
    broke=snap is not None and dep and rng.random()<.34;rs=[r*(1-.60*j/n) for j in range(n+1)];rs[0]*=1.18;rs[-1]=rs[-1] if broke else .006
    o+=tube(rng,P,rs,(3,4,6)[dep],pal,.12,.5,(1,1,2)[dep],snap=snap if broke else None);tips.append((P[-1],dep,dd))
    if dep:
        for j in range(1,n):
            h,q=turn_[j];h=-h;h=h/(np.linalg.norm(h)+1e-9);limbs(rng,P[j]-q*rs[j]*.4,q*.55+h*.85+V(0,.12,0),L*rng.uniform(.44,.62)*(1-.12*j),rs[j]*.66,dep-1,pal,o,tips,snap,wild)
        if not broke and dep==2: h=np.cross(dd,ax);limbs(rng,P[-2]+(P[-1]-P[-2])*.4,dd+ax*.7*sg,L*.42,rs[-2]*.62,dep-1,pal,o,tips,snap,wild)
def snag(rng,H,w,bend_,pal,az,snap,lobes=5,cracks=(),n=12,top=None):
    """дерево целиком: ствол дугой, у земли расходится в корни, наверху развилка"""
    o=[];tips=[];b0,b1=bend_;P=[V(0,-.08,0),V(b0[0]*.10,H*.16,b0[1]*.10),V(b0[0]*.75,H*.40,b0[1]*.75),V(b0[0]*.8+b1[0]*.45,H*.68,b0[1]*.8+b1[1]*.45),V(b0[0]*.4+b1[0],H,b0[1]*.4+b1[1])];rs=[w*1.18,w*.98,w*.80,w*.66,w*.46]
    ph=np.arange(lobes)*2*np.pi/lobes+rng.uniform(-.22,.22,lobes)+rng.uniform(0,1.2);st=rng.uniform(.75,1.35,lobes);o+=tube(rng,P,rs,n,pal,.15,.9,3,(ph,st,H*.34),snap,cracks)
    for q,s_ in zip(ph,st):       # корни продолжают выступы ствола и уходят в землю
        d=V(np.cos(q),0,np.sin(q));e=V(-d[2],0,d[0])*rng.uniform(-.8,.8);a=w*(1+s_);l=rng.uniform(.26,.46);o+=tube(rng,[d*a*.55+V(0,.085,0),d*a*.98+V(0,.045,0),d*(a+l*.5)+e*l*.30+V(0,.020,0),d*(a+l)+e*l*.95+V(0,-.05,0)],[w*.36,w*.33,w*.20,w*.05],5,pal,.12,.3,1)
    X=wood.smooth(np.array(P,float),3)
    for k,(a,f,el,L) in enumerate(az):
        i=int(f*(len(X)-1));p=X[i];r=np.interp(f,np.linspace(0,1,5),rs);limbs(rng,p,V(np.cos(a)*np.cos(el),np.sin(el),np.sin(a)*np.cos(el)),L,r*(.62 if f<.95 else .80),2,pal,o,tips,snap)
    return o,tips,X,rs
def shelf(p,d,k,b=B):
    """гриб-полка на стволе: светится, как грибы у часовни"""
    d=d/np.linalg.norm(d);x=np.cross(V(0,1,0),d);a=np.linspace(-1.5,1.5,7);o=[]
    row=lambda q,y:np.array([p+(d*np.cos(t)*q+x*np.sin(t)*q*1.1)*k+V(0,y*k,0) for t in a])
    for G,c,e,fl in(([row(.08,.42),row(.62,.30),row(1.,.05),row(1.02,-.04)],(0x155E6C,0x23958E,0x5CDCC0,0xA8FFE6),(.06,.10,.25,.5),1),([row(1.02,-.04),row(.10,-.14)],(LIT,0x3FAE98),(.8,.5),0)):
        m=sheet(RG,G,np.array([np.tile(hexc(z),(7,1)) for z in c]),b,e,wrap=False);w=1 if fl else -1
        if m.nn[len(m.f)//2,0][1]*w<0: m.f=m.f[:,::-1];m.cc=m.cc[:,::-1];m.nn=-m.nn[:,::-1]
        o.append(m)
    return o
def raven(q):
    """ворон на суку, глаза зелёные"""
    k=0x23242E;P_=GR.P_;GL=GR.GL;return [rock(RG,q,(.075,.085,.13),k,B,1,E(-24,0,0),j=.05,sub=1,bev=1.),rock(RG,q+V(0,.10,-.10),(.058,.056,.062),k,B,2,j=.05,sub=1,bev=1.),rod(RG,[q+V(0,.10,-.15),q+V(0,.08,-.24)],[.024,.002],0x6E6A5A,B,4),rod(RG,[q+V(0,-.0,.09),q+V(0,-.05,.26)],[.050,.018],0x17181F,B,4,crease=16,sy=.4)]+[rod(RG,[q+V(sg*.07,.03,-.03),q+V(sg*.075,-.03,.15)],[.050,.012],0x2C2E3C,B,4,crease=16) for sg in(-1,1)]+[P_(rock(RG,q+V(sg*.045,.115,-.13),(.014,.014,.010),GL,B,3,j=.02,sub=0)) for sg in(-1,1)]
def deadtree(i):
    """голое дерево погоста: дупло, грибы-полки; на втором ворон, на третьем фонарь"""
    s=S();rng=np.random.default_rng((11,22,33)[i]);H=(1.45,1.75,1.55)[i];bd=(((.22,.02),(-.34,.05)),((-.20,.05),(.22,-.04)),((.05,-.18),(-.42,.02)))[i]
    az=([(2.9,.70,.55,1.05),(.2,.86,.50,.95),(4.4,.97,.95,.95),(1.3,.99,.9,.80)],[(.1,.62,.45,1.05),(3.3,.80,.55,1.0),(1.9,.97,1.0,1.0),(5.2,.97,.75,.85)],[(3.2,.97,.45,1.15),(.3,.70,.55,1.05),(1.8,.90,.8,.85),(5.0,.99,.95,.85)])[i]
    o,tips,X,rs=snag(rng,H,.215,bd,ASH,az,0xD8C49C);k=(5,6,5)[i];d=(V(.35,.05,-1),V(-.3,.05,-1),V(.25,.05,-1))[i];d/=np.linalg.norm(d);p=X[k]+d*.150      # дупло с наплывом коры по краю
    ho=plug(p,d,.070,.115,deep=.35,n=10);a=np.arange(9)*2*np.pi/9;x=np.cross(V(0,1,0),d);y=np.cross(d,x);R1=[[p+(x*np.cos(t)*.070*q+y*np.sin(t)*.115*q)+d*z for t in a] for q,z in((.92,.030),(1.18,.045),(1.48,-.035))];lip=sheet(RG,R1,np.array([np.tile(hexc(c),(9,1)) for c in(0x2A2422,ASH[2],ASH[1])])*(1+.10*np.cos(a*4))[None,:,None],B)
    if lip.nn[4,0]@d<0: lip.f=lip.f[:,::-1];lip.cc=lip.cc[:,::-1];lip.nn=-lip.nn[:,::-1]
    o+=[ho,lip];e=[]
    for j,(q,a_,z) in enumerate((((3,2.4,.17),(4,2.0,.13),(5,2.6,.10)),((4,.5,.15),(5,.9,.11)),((2,3.6,.18),(3,4.0,.13),(4,3.3,.10)))[i]): dd=V(np.cos(a_),0,np.sin(a_));e+=shelf(X[q]+dd*np.interp(q,np.arange(len(X)),np.interp(np.linspace(0,4,len(X)),np.arange(5),rs))*.86,dd,z)
    if i==1: q=max((t for t,dp,_ in tips if dp==2),key=lambda t:t[1]-1.2*np.hypot(t[0],t[2]));e+=raven(q+V(0,.10,0))
    if i==2: e+=GR.lamp_(V(*min((t for t,dp,_ in tips if dp==1),key=lambda t:t[2]+1.4*abs(t[1]-1.75)))+V(0,-.02,0),1.25)
    put(s,o,.55,.4,moss=(GR.MOSSG,.86,2.6));s.mesh(e,.3,dist=.2);return s.save(f'deadtree{i}')
def charred(i):
    """горелое дерево: уголь потрескался, в бороздах жар, концы сломанных сучьев тлеют"""
    s=S();rng=np.random.default_rng((51,62)[i]);H=(1.60,1.85)[i];bd=(((.18,.02),(-.26,.04)),((-.16,-.03),(.26,.05)))[i];az=([(.2,.66,.45,.95),(3.2,.84,.55,.95),(1.6,.97,.95,.85)],[(3.0,.60,.45,.95),(.2,.80,.55,1.0),(4.6,.97,.95,.90)])[i]
    ck=((0,1,5),(2,4,8),(3,1,3),(5,2,7),(6,6,10),(4,8,11));o,tips,X,rs=snag(rng,H,.215,bd,COAL,az,0xFF7A2A,5,ck);e=[]
    for t,dp,d in tips:
        if dp==0 and rng.random()<.55: e.append(rod(RG,[t-d*.13,t-d*.05,t+d*.03],[.016,.020,.003],(HOT,LAVA)[int(rng.integers(2))],B,4,em=1))
    for k in range(5): a=k*1.3+.6;q=rng.uniform(.55,.85);z=rng.uniform(.05,.09);e.append(rock(RG,V(np.cos(a)*q,z*.4,np.sin(a)*q),(z,z*.6,z*.9),(0x2A2226,0x3E343A)[k%2],B,1180+k,E(0,k*50,0),j=.18,sub=0,bev=.7))
    put(s,o,.5,.4);s.mesh(e,.3,dist=.2);return s.save(f'charred{i}')
ALL=dict(deadtree0=(deadtree,0),deadtree1=(deadtree,1),deadtree2=(deadtree,2),charred0=(charred,0),charred1=(charred,1))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    os.makedirs(f'{OUT}/env',exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        for n,q in [(n,ex.submit(one,n)) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(n,''.join(traceback.format_exception(e))[-1200:])
