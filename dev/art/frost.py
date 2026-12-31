"""Снежный перевал вблизи: гранитные зубцы под снежными шапками, гряда глетчерного льда, сугробы-заструги, рябина с красными
ягодами и сухая трава из-под снега. Снег на скале это та же скала, поднятая вверх и чуть сжатая: он остаётся только там, где
склон пологий.
frost.py [имена] собирает только нужное."""
from dunes import *
from facets import gem,chip,pillow
GRN=(0x4C5A74,0x43506A,0x5A6884,0x505E78);SNW=0xEEF5FB;SNS=0xC4D8EC;NAST=0xCBDAEB;GLC=(0x2B7FAE,0x4FAFD6,0x9FE0F2,0xD6F4FC)
def grid(field,lo,hi,cell,tris):
    lo,hi=np.array(lo,float),np.array(hi,float);n=np.ceil((hi-lo)/cell).astype(int)+1;ax=[lo[i]+np.arange(n[i])*cell for i in range(3)];G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    v,f,_,_=measure.marching_cubes(field(G).reshape(n),0);v=v*cell+lo;f=f[:,[0,2,1]] if trimesh.Trimesh(v,f,process=False).volume<0 else f
    if len(f)>tris: v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris,agg=4);v=v.astype(float)
    return v,f
def crag(s,rng,field,lo,hi,cell=.055,tris=420,snow=260,up=.13,thin=.07,seed=1,cols=GRN,top=SNW,side=SNS,foot=0x7FA8CC):
    """скала и снег (или мох) на ней"""
    ph=rng.random((4,3))*9;fr=(rng.random((4,3))-.5)*8;w=lambda p:sum(np.sin(p@fr[i]+ph[i].sum()) for i in range(4))/4
    v,f=grid(lambda p:field(p)+.03*w(p),lo,hi,cell,tris);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12;m=solid(RG,v,f,cols[0],B,0,18);c=v[f].mean(1)
    k=np.array([hexc(cols[i]) for i in rng.integers(0,len(cols),len(f))]);t=np.clip(1-c[:,1]/.55,0,1)[:,None]**1.5;m.fc=np.clip((k*(.86+.34*np.clip(nn[:,1],0,1))[:,None])*(1-t*.45)+hexc(foot)*t*.45,0,1);s.mesh([m],.85,dist=.6)
    def cap(p): q=p-np.array([0,up,0]);return field(q)+.03*w(q)+thin+.030*np.sin(p[:,0]*6.1+seed)*np.sin(p[:,2]*5.3+seed)
    v,f=grid(cap,lo,np.array(hi)+[0,.2,0],cell,snow*3);inside=field(v[f].mean(1))+.03*w(v[f].mean(1))<-.03;f=f[~inside];nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-12
    m=solid(RG,v,f,top,B,0,60);t=np.clip(.5-nn[:,1],0,1)[:,None];m.fc=np.clip(hexc(top)*(1-t)+hexc(side)*t,0,1);s.mesh([m],.45,dist=.35)
def berg(rng,ms,x,z,r,h,tilt=(0,0),n=6,cap=True,em=.10):
    """ледяной столб: снизу глубокая синева, к верху светлеет без ступенек, рёбра стёрты и светятся, на срезе снежная шапка"""
    ms.append(gem(RG,rng,V(x-tilt[0]*.1,-.10,z-tilt[1]*.1),V(tilt[0],1,tilt[1]),h+.10,r,(0x1F6A9C,0x3B9CCB,0x84D2EC,0xCDEFFA),n=n,edge=0xEAFAFF,face=.17,flat=.96,tip='cut',ems=(em,em*1.6),glint=.42))
    if cap: ms.append(pillow(x+tilt[0]*h,h+.01,z+tilt[1]*h,r*1.02,rng,.46,.16))
SCAR=dict(deep=0x34405A,low=0x55647F,top=0x8D9DB8,pale=0x6F7F9C,sand=0xE4EEF8,edge=0xC6D6EA)
def snowrock(i):
    """скала перевала: гранёные столбы разной высоты, высеченные тем же weather, что скалы пустыни. На каждом уступе лежит толстая
    подушка снега, край свисает и синеет; у подножия намёт и ледяные зубцы"""
    from canyon import weather
    s=S();rng=np.random.default_rng(9300+i)
    # столб: низ, верх, полуширина внизу и вверху
    P=(((-.16,0),(-.10,1.12,.02),.74,.36),((.50,-.24),(.56,.70,-.20),.50,.31),((-.68,.34),(-.72,.42,.38),.40,.27),((.40,.50),(.42,.34,.54),.42,.29),((-.30,-.62),(-.32,.26,-.66),.36,.24)) if i==0 else (((.10,-.06),(.18,1.56,-.04),.66,.30),((-.46,.10),(-.52,.96,.12),.50,.28),((.66,.26),(.70,.52,.28),.40,.26),((.02,.62),(.0,.30,.66),.42,.29),((-.72,-.42),(-.74,.22,-.44),.30,.22),((.52,-.52),(.54,.24,-.54),.32,.23))
    g=[gauge(9310+10*i+k,13) for k in range(len(P))]
    def f(p):
        d=None
        for ((x,z),b,ra,rb),q in zip(P,g):
            e=np.maximum(tube(p,(x,-.3,z),(b[0],b[1]-rb*.5,b[2]),ra,rb,q),(p[:,1]+(p[:,0]-b[0])*.10-b[1])*.9);d=e if d is None else smin(d,e,.03)
        return d
    h=P[0][1][1];lo,hi=(-1.35,-.14,-1.2),(1.35,h+.2,1.3);s.mesh(weather(f,lo,hi,.04,1200,9320+i,.36,.055,(.22,-.12) if i==0 else (-.26,.16),.11,.026,SCAR,0,0,foot=.24,crease=24,step=.4),.7,dist=.6)
    ph=rng.random(3)*9;w=lambda p:np.sin(p[:,0]*7+ph[0])*np.sin(p[:,2]*6+ph[1])*.022
    def snow(p):      # подушка на каждом уступе: сплюснутый шар шире столба, снизу срезан скалой
        d=None
        for ((x,z),b,ra,rb),k in zip(P,range(9)):
            r=np.array([rb*1.04,.22+.10*rb,rb*1.02]);o=p-(b[0]+.03,b[1]-.02,b[2]);u=np.arctan2(o[:,2],o[:,0]);q=o/r/(1+.10*np.sin(u*3+k*2+i)+.05*np.sin(u*5+k))[:,None];q[:,1]+=.55*np.clip(np.hypot(q[:,0],q[:,2])-.55,0,1)*(1+.35*np.sin(u*4+k));e=(np.sqrt((q**2).sum(1)+1e-9)-1)*r[1]*1.1;d=e if d is None else smin(d,e,.05)
        return d+w(p)
    v,k=grid(snow,lo,(hi[0],hi[1]+.25,hi[2]),.045,820);k=k[f(v[k].mean(1))>-.05];n=np.cross(v[k[:,1]]-v[k[:,0]],v[k[:,2]]-v[k[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;m=solid(RG,v,k,SNW,B,0,75);nv=np.array(trimesh.Trimesh(v,k,process=False).vertex_normals);q=np.clip((.86-nv[:,1])*1.2,0,1)[:,None];m.cc=np.clip(hexc(0xF8FBFE)*(1-q)+hexc(0x8FB2DA)*q,0,1)[k];s.mesh(m,.30,dist=.35,sway=lambda v:1-PR.KEEP);ms=[]
    for x,z,r,h_,l in(((.02,.80,.15,.50,(.05,.24)),(.24,.92,.10,.30,(.3,.3)),(-.16,.88,.07,.22,(-.2,.4))) if i==0 else ((-.98,-.10,.16,.58,(-.22,-.06)),(-1.06,.14,.11,.36,(-.3,.1)),(-.92,-.34,.08,.24,(-.2,-.4)))): shard(ms,V(x,-.02,z),V(l[0],1,l[1]),h_,r,len(ms)+i*3)
    s.mesh(ms,.3,dist=.3);return s.save(f'snowrock{i}')
def shard(ms,c,d,h,r,k,em=.30,cols=(0x1E74B0,0x4FB0DE,0xB4E8FC)):
    """ледяной столбик с острой вершиной: цвет течёт от синего корня к светлому острию, рёбра светлые"""
    ms.append(gem(RG,np.random.default_rng(9000+k*7+int(h*1000)),np.asarray(c)-np.asarray(d)/np.linalg.norm(d)*.06,d,h+.06,r,cols,n=6,edge=0xF2FCFF,face=.20,flat=.92,tip='point',ems=(em,em),glint=.5))
def ice(i):
    """звено ледяной гряды: столбы глетчера плечом к плечу вдоль z"""
    s=S();rng=np.random.default_rng(9350+i);ms=[]
    for x,z,r,h in(((.04,-.44,.30,1.55),(-.06,.02,.36,2.10),(.05,.46,.30,1.35),(.34,-.18,.22,.80),(-.36,.26,.24,1.0),(-.32,-.36,.20,.62),(.36,.34,.18,.55)) if i==0 else ((-.04,-.42,.32,1.95),(.06,.06,.32,1.50),(-.04,.46,.30,1.80),(-.36,-.06,.22,.90),(.36,.24,.24,1.05),(.32,-.38,.19,.70),(-.34,.42,.17,.50))): berg(rng,ms,x,z,r,h,(rng.uniform(-.06,.06),rng.uniform(-.05,.05)))
    for k in range(5): a=k*1.26+i;ms.append(pillow(np.cos(a)*.44,.0,np.sin(a)*.52,.27,rng,.50,.2))
    s.mesh(ms,.5,dist=.45);return s.save(f'ice{i}')
def sweep(x,z,c,L,W,H,yaw,seed):
    """намёт в точке: с ветреной стороны длинный пологий подъём, наверху острый козырёк дугой, за ним выдутая вогнутая яма. Возвращает высоту и долю тени за козырьком"""
    t=np.radians(yaw);X,Z=x-c[0],z-c[1];X,Z=X*np.cos(t)+Z*np.sin(t),-X*np.sin(t)+Z*np.cos(t);u=np.clip(np.abs(X)/L,0,1);h=H*(1-u**2.2)**.85*(1+.10*np.sin(X/L*4+seed))
    lip=W*(.26-.40*(X/L)**2+.05*np.sin(X/L*4+seed*2));st=-W*np.sqrt(np.clip(1-u**2,0,1))*(1+.10*np.sin(X/L*6+seed*3));up=np.clip((Z-st)/np.maximum(lip-st,.03),0,1);down=np.clip((Z-lip)/(W*(.78-.25*u)),0,1)
    y=np.where(Z<=lip,h*(.5-.5*np.cos(np.pi*up**.85))**.9,h*(1-down)**1.7*(1-.06*np.minimum(down*9,1)));return y-.05*(y<=0)-.06*np.clip(np.abs(X)/L-1,0,1),np.where(Z>lip,(1-down*.65)*np.minimum(h/H*1.3,1)*(down<1),0)
def drift():
    """сугроб: ветер намёл три гребня один за другим, козырёк острый, за ним синяя тень; рядом отломленные комья наста и сухие стебли"""
    s=S();rng=np.random.default_rng(9380);D=(((-.10,.06),.96,.46,.27,6,1.),((.50,-.34),.58,.30,.15,-10,2.3))
    def top(p):
        y=None
        for q in D:
            e=sweep(p[:,0],p[:,2],*q)[0];y=e if y is None else -smin(-y,-e,.06)
        return y+.008*np.sin(p[:,0]*11+p[:,2]*5)*(y>.03)
    v,k=grid(lambda p:p[:,1]-top(p),(-1.25,-.03,-.75),(1.25,.42,.62),.026,430);k=k[v[k].mean(1)[:,1]>-.022]
    shade=np.max([sweep(v[:,0],v[:,2],*q)[1]*(sweep(v[:,0],v[:,2],*q)[0]>=top(v)-.04) for q in D],0);h=np.clip(v[:,1]/.30,0,1);t=np.clip(.30+.75*h**.7,0,1)*(1-.62*shade);m=solid(RG,v,k,SNW,B,0,46)
    c=np.clip(t,0,1)[:,None];m.cc=np.clip(np.where(c<.5,hexc(0x86A9D8)*(1-c*2)+hexc(0xC6DBF0)*c*2,hexc(0xC6DBF0)*(2-c*2)+hexc(0xF7FBFE)*(c*2-1)),0,1)[k];s.mesh([m],.12)
    ms=[]
    for x,z,r in((.26,.50,.085),(.44,.42,.050),(-.44,.46,.060),(1.02,-.02,.050),(.12,.60,.040)): ms.append(clod(rng,x,z,r))
    s.mesh(ms,.3)
    for k in range(9): a=rng.uniform(0,6.283);s.leaf(V(-.30+rng.normal()*.05,.10,-.10+rng.normal()*.04),V(np.cos(a)*.35,1,np.sin(a)*.35),V(np.cos(a+1.5),.2,np.sin(a+1.5)),rng.uniform(.26,.42),.020,hx((0xB8863E,0xD0A254,0x96682E)[k%3],rng.uniform(.85,1.1)),V(0,1,0),.6)
    return s.save('drift')
def clod(rng,x,z,r):
    """ком наста: угловатый обломок, верх белый, бока синеют"""
    q=trimesh.creation.icosahedron();v=q.vertices*V(1.15,.72,.95)*(1+.22*(rng.random((12,1))-.5));R_=turn(rng.uniform(0,360));v=R_.apply(v)*r;v=v-V(0,v[:,1].min()+r*.22,0)+V(x,0,z);m=solid(RG,v,q.faces,SNW,B,0,24);t=np.clip((v[:,1])/(r*1.1),0,1)[:,None];m.cc=np.clip(hexc(0x8FB0DA)*(1-t)+hexc(0xF4F9FD)*t,0,1)[q.faces];return m
def mound(rng,ms,r,h=.10): ms.append(pillow(0,0,0,r,rng,h/r,.12,(0xA9C2DE,0xCFDEEE,0xE8F1F9),sz=.86))
def tussock():
    """сухая трава, пробившая наст"""
    s=S();rng=np.random.default_rng(9360);ms=[];mound(rng,ms,.24,.07);s.mesh(ms,.3)
    for k in range(30):
        a=rng.uniform(0,6.283);q=.20*np.sqrt(rng.random());p=V(np.cos(a)*q,.02,np.sin(a)*q);L=rng.uniform(.34,.68);l=V(np.cos(a)*rng.uniform(.15,.55),1,np.sin(a)*rng.uniform(.15,.55));c=hx((0xB8863E,0xD0A254,0x96682E)[k%3],rng.uniform(.85,1.1));s.leaf(p,l,V(np.cos(a+1.5),.2,np.sin(a+1.5)),L,.032,c,V(0,1,0),.6)
    return s.save('tussock')
def berry(c,r,col,n=6):
    """гладкая ягода с бликом у макушки"""
    a=np.arange(n)*2*np.pi/n;G=[np.c_[c[0]+np.cos(a)*r*q,np.full(n,c[1]+r*y),c[2]+np.sin(a)*r*q] for y,q in((-1,.02),(-.55,.84),(.15,.99),(.72,.70),(1,.02))];h=hexc(col);C=np.array([np.tile(np.clip(h*k+l,0,1),(n,1)) for k,l in((.45,0),(.62,0),(.95,0),(1.05,.12),(1.05,.30))]);return sheet(RG,G,C,B,flip=True)
def berries():
    """рябинка под снегом: тёмные ветки, красные гроздья, сверху снежные комья"""
    s=S();rng=np.random.default_rng(9370);ms=[];sn=[];mound(rng,sn,.28,.09);tips=[]
    for k in range(6):
        a=k*1.05+rng.uniform(-.2,.2);d=V(np.cos(a),0,np.sin(a));h=rng.uniform(.55,.92);p=[V(0,-.02,0)+d*.05,d*.16+V(0,h*.55,0),d*rng.uniform(.30,.42)+V(0,h,0)];ms.append(rod(RG,p,[.030,.022,.010],[0x5A4038,0x6E4E42],B,5,crease=24));tips.append((p[2],d))
        if k%3==2: continue
        e=p[1]+np.cross(d,V(0,1,0))*.18*(-1)**k+V(0,.20,0);ms.append(rod(RG,[p[1],e],[.016,.008],0x6E4E42,B,4));tips.append((e,d))
    for k,(p,d) in enumerate(tips):
        for j in range(3): a=j*2.094+k;ms.append(berry(p+V(np.cos(a)*.052,-.055-.02*(j%2),np.sin(a)*.052),.05,(0xE8322E,0xC4201F,0xF0483A)[j%3]))
        if k%2==0: sn.append(pillow(p[0],p[1]+.02,p[2],.085,rng,.6,.25,n=8))
    s.mesh(ms,.45,sway=lambda v:.35*np.clip(v[1],0,1));s.mesh(sn,.3);return s.save('berries')
def pebbles():
    """камешки: осколки гранита под снегом"""
    s=S();rng=np.random.default_rng(6);ms=[]
    for k in range(6):
        a=k*2.4;r=.46*np.sqrt((k+.4)/6);z=rng.uniform(.07,.14);x,y=np.cos(a)*r,np.sin(a)*r;ms.append(chip(rng,x,y,z,GRN[k%4]))
        if k%2==0: ms.append(pillow(x,z*.72,y,z*.72,rng,.5,.25,n=8))
    s.mesh(ms,.45,dist=.3);return s.save('pebbles2')
ALL=dict(snowrock0=(snowrock,0),snowrock1=(snowrock,1),ice0=(ice,0),ice1=(ice,1),drift=(drift,),tussock=(tussock,),berries=(berries,),pebbles2=(pebbles,))
def one(n): f,*a=ALL[n];return f(*a)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for q in [ex.submit(one,n) for n in(sys.argv[1:] or ALL)]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-900:])
