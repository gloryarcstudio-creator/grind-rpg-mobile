"""Капюшон Лисы по портрету: две половины ткани сходятся швом от макушки к затылку. Край стоит ромбом: вершина над лбом, углы у челюсти, оттуда ткань уходит под косы.
Край подвёрнут валиком, вдоль него тёмная строчка, сзади кожаная полоса со шнуровкой. Уши отдельно: рыжая раковина с тёмным краем, внутри мех веером.
Посмотреть: python vixen.py ПАПКА, затем view.js с моделью hero_lisa"""
from sculpt import *
from tress import C0,RAD,curve,weights,lock
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rgb=lambda c:hexc(c) if np.isscalar(c) else np.asarray(c,float)
unit=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
# край от ворота (0) до вершины над лбом (1), правая половина
RIM=[(.070,1.478,.094),(.112,1.528,.070),(.144,1.580,.056),(.160,1.630,.048),(.153,1.690,.056),(.132,1.752,.070),(.100,1.808,.086),(.056,1.850,.100),(.0,1.874,.106)]
# шов от затылка у ворота (0) через темя к той же вершине (1)
SEAM=[(0,1.490,-.118),(0,1.560,-.150),(0,1.640,-.182),(0,1.730,-.192),(0,1.812,-.166),(0,1.874,-.104),(0,1.902,-.024),(0,1.898,.050),(0,1.874,.106)]
def line(P,n):
    c=curve(P,n*6);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,c[:,k]) for k in range(3)],1)
def cloth(nt=60,nw=34,shrink=0.,fold=1.):
    """правая половина: nt рядов от ворота к вершине, nw точек от края к шву. shrink — насколько внутрь (подкладка)"""
    F=line(RIM,nt);S=line(SEAM,nt);t=np.linspace(0,1,nt)[:,None];w=np.linspace(0,1,nw)[None,:,None]
    tf=np.gradient(F,axis=0);out=unit(F-V(0,1.69,-.02))                      # куда ткань уходит от края: назад и немного наружу
    d0=unit(np.c_[.34*out[:,0]*(1-t[:,0]**3),.30*sm(t[:,0],.62,1.),-np.ones(nt)]);L=np.linalg.norm(S-F,axis=1)[:,None]
    P1=F+d0*L*(.50-.14*t);P2=S+V(1,0,0)*np.maximum(L*.52*(1-.35*t),.0)+V(0,0,1)*0
    G=((1-w)**3)*F[:,None]+3*((1-w)**2)*w*P1[:,None]+3*(1-w)*w*w*P2[:,None]+(w**3)*S[:,None]
    N=unit(np.cross(np.gradient(G,axis=1),np.gradient(G,axis=0)+1e-9));N=np.where(((G-V(0,1.69,-.02))*N).sum(-1,keepdims=True)<0,-N,N);N[:,-1,0]=0;N[-1]=unit(V(0,1,.35));N=unit(N)
    u=np.linspace(0,1,nt)[:,None];q=np.linspace(0,1,nw)[None]
    # складки: от угла у челюсти две мягкие к затылку, у ворота ткань собрана, у виска один залом
    k=-.0050*np.exp(-((u-.34-.16*q)/.034)**2)*sm(q,.10,.34)*sm(q,1.,.72)-.0060*np.exp(-((u-.21-.05*q)/.030)**2)*sm(q,.06,.30)*sm(q,1.,.80)+.0052*np.sin(q*26+1.2+u*4)*sm(u,.20,.03)*sm(q,.0,.12)-.0042*np.exp(-((u-.60+.22*q)/.036)**2)*sm(q,.16,.40)*sm(q,.96,.60)+.0030*np.exp(-((q-.985)/.030)**2)*sm(u,1.,.9)
    G=G+N*(k*fold-shrink)[...,None];return G,N,F
def both(r,G,C,em=0.,flip=False,b='Head'):
    import tailor as T
    o=[]
    for s in(1,-1):
        m=T.web(r,G*[s,1,1],C,b,ref=None,cols=False,em=em);ctr=V(0,1.69,-.02);z=np.cross(m.v[m.f[:,1]]-m.v[m.f[:,0]],m.v[m.f[:,2]]-m.v[m.f[:,0]]);
        if ((z*(m.v[m.f].mean(1)-ctr)).sum()<0)!=flip: m.f=m.f[:,::-1];m.nn=-m.nn[:,::-1];m.cc=m.cc[:,::-1] if getattr(m,'cc',None) is not None else None
        o.append(m)
    return o
def hood(r,fox=0xC86A2C,dark=0x8A3F16,lin=0x4A2210,hem=0xB65A22,st=0x5A2A10,lea=0x6A3A1E,lace=0xD8A868):
    G,N,F=cloth();nt,nw=G.shape[:2];u=np.linspace(0,1,nt)[:,None];q=np.linspace(0,1,nw)[None];o=[]
    c=rgb(fox)[None,None]*np.ones((nt,nw,1));low=(sm(u,.34,.02)*.55+np.exp(-((u-.34-.16*q)/.05)**2)*.16+np.exp(-((u-.21-.05*q)/.045)**2)*.16)[...,None];c=c*(1-low)+rgb(dark)*low
    o+=both(r,G,c)
    I,_,_=cloth(40,20,.0105,.6);o+=both(r,I,rgb(lin)*(.72+.5*np.linspace(1,0,20)[None,:,None]**2),flip=True)
    # валик края: от подкладки через край на лицо
    E,NE=G[:,0],N[:,0];back=unit(G[:,3]-G[:,0]);rows=[]
    for a in np.linspace(-.15,1.10,9):
        an=np.pi*a;rows.append(E-NE*(.0052)-back*(np.sin(an)*.0078-.0010)+NE*np.cos(an)*.0078)
    R=np.stack(rows,1);kk=np.array([1.02,1.06,1.10,1.08,1.,.90,.76,.62,.5])[None,:,None];o+=both(r,R,rgb(hem)*kk)
    return o,(G,N)
def stitches(r,G,N,col=0x4E240E,gap=.0240,long=.0150,w=.0021,off=.024):
    """тёмная строчка вдоль края"""
    d=np.r_[0,0];o=[];n=G.shape[0];P=[];Q=[]
    for i in range(n):
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[i],axis=0),axis=1))]
        if l[-1]<off*1.3: continue
        P.append([np.interp(off,l,G[i,:,k]) for k in range(3)]);Q.append([np.interp(off,l,N[i,:,k]) for k in range(3)])
    P=np.array(P);Q=unit(np.array(Q));P=np.vstack([P,[[0,P[-1,1]+.004,P[-1,2]-.004]]]);Q=np.vstack([Q,[unit(V(0,1,.4))]])
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];at=lambda A,t:np.array([np.interp(t,l,A[:,k]) for k in range(3)])
    for s in(1,-1):
        for t in np.arange(gap*.5,l[-1],gap):
            v=[];a=at(P,t-long/2);b=at(P,t+long/2);z=unit(at(Q,t));x=unit(np.cross(z,b-a))
            for e,g in((-.5,.35),(-.25,1.),(.25,1.),(.5,.35)):
                p=at(P,t+long*e);v+=[p-x*w*g+z*.0002,p+z*(.0004+.0017*g),p+x*w*g+z*.0002]
            v=np.array(v)*[s,1,1];f=[]
            for j in range(3):
                for k in range(2): a_=j*3+k;f+=[[a_,a_+1,a_+4],[a_,a_+4,a_+3]]
            f=np.array(f);zz=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
            if zz@(z*[s,1,1])<0: f=f[:,::-1]
            nn=np.tile(np.array([unit(z-x*.6),z,unit(z+x*.6)])*[s,1,1],(4,1));c=np.tile(hexc(col),(len(v),1));o.append(M(v,f,np.tile(hexc(col),(len(f),1)),wrow(r,len(v),'Head'),None,80,nn[f],c[f]))
    return o
def spine(r,G,N,lea=0x6A3A1E,lace=0xD8A868):
    """кожаная полоса по шву и шнуровка крест-накрест: в игре капюшон виден почти всегда со спины"""
    import tailor as T
    from props import rod
    S=line(SEAM,80)[:54];t=np.gradient(S,axis=0);t=unit(t);n=unit(np.cross(V(1,0,0),t));n=np.where((n*(S-V(0,1.69,-.02))).sum(1,keepdims=True)<0,-n,n);h=.0255+.006*np.linspace(1,0,len(S));o=[]
    prof=[(-1.06,-.004),(-1.,.0050),(-.80,.0068),(0,.0076),(.80,.0068),(1.,.0050),(1.06,-.004)]
    B=np.stack([S+V(1,0,0)*(h*x)[:,None]+n*y-n*(abs(x)**2*.0045) for x,y in prof],1);c=rgb(lea)*np.array([.7,1.15,1.,.92,1.,1.15,.7])[None,:,None];m=T.web(r,B,c,'Head',ref=S-n*.05,cols=False);o.append(m)
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))];at=lambda A,x:np.array([np.interp(x,l,A[:,k]) for k in range(3)]);per=.036
    for i,x in enumerate(np.arange(.020,l[-1]-per,per)):
        for s in(1,-1):
            p=[at(S,x+per*e)+V(s*g*.0185,0,0)+at(n,x+per*e)*(.0075+(.0032 if (i+(s>0))%2 else .0018)*(1-abs(g))) for e,g in((0,-1),(.25,-.5),(.5,0),(.75,.5),(1.,1))];o.append(rod(r,p,[.0034,.0040,.0042,.0040,.0034],lace,'Head',5))
    return o
E0=np.array([.098,1.812,-.006]);AX=unit(V(.40,1.,-.10));FR=V(.20,0,1.);FR=unit(FR-AX*(FR@AX));SD=np.cross(AX,FR);LONG=.236
wide=lambda v:.076*np.maximum(1-v,0)**.66*(1+.42*v)          # полуширина уха по высоте
def _ears():
    import crowns
    from crowns import crown,fur,blend,K
    @crown('foxears',(-.28,1.76,-.16),(.28,2.11,.14),4200,cell=.0125)
    def foxears(m):
        m.update(ear=fur(0xD0702C,0x9C4618,16,.05),pale=fur(0xA88462,0x8A6648,16,.04),tip=fur(0x4A2616,0x32180E,14,.04))
        def s(i):
            x,y,z=abs(i.x)-E0[0],i.y-E0[1],i.z-E0[2];U=x*SD[0]+y*SD[1]+z*SD[2];V_=x*AX[0]+y*AX[1]+z*AX[2];W=x*FR[0]+y*FR[1]+z*FR[2];l=LONG
            v=np.clip(V_/l,0,1);w=wide(v)+.002;o=np.sqrt(U**2+(W/.56)**2)-w;o=np.maximum(np.maximum(o,V_-l),-V_-.050);n=np.sqrt(U**2+((W-.022*(1-v)-.006)/.56)**2)-w*.86;n=np.maximum(n,-(V_+.046));sh=np.maximum(o,-n)/K*.6
            pl=np.maximum(np.maximum(o+.003,abs(n)-.0055),V_-l*.90)/K*.6
            # тёмный кант: верх уха и наружная кромка, вниз сходит на нет
            e=np.maximum(o-.0016,-(V_-l*(.74-.50*sm(.0,.8,U/np.maximum(w,.01)))+.010*np.sin(U*260+V_*90)*.5))/K*.6;e=np.maximum(e,-n/K*.6);return [(sh,'ear'),(pl,'pale'),(e,'tip')]
        return s
def ears(r):
    """мех в ушах, как на портрете: снизу серо-рыжий подшёрсток, поверх длинные светлые пряди от внутреннего края и от основания, у корня уха рыжие клочья ложатся на капюшон"""
    o=[];rng=np.random.default_rng(8);wd=lambda v:wide(min(max(v,0.),.99))
    under=[0x8A6548,0xA8825E,0xC4A27A];mid=[0xA8845F,0xCFB28C,0xE8D6B8];top=[0xC0A27E,0xE4D2B4,0xF8F0E0];fox=[0xA44E1C,0xC86A28,0xE08A3C]
    for s in(-1,1):
        P=lambda u,v,h:(E0+SD*(u*wd(v))+AX*(LONG*v)+FR*h)*[s,1,1];L=[]
        for n,u in enumerate(np.linspace(-.84,.84,9)): L.append((u*.9,-.08,u*.92,.92-.46*abs(u)**1.3+.04*np.sin(n*2.1),.022,.0165,under))
        for n in range(10): v=-.04+.64*n/9;L.append((-.94,v,-.10+.26*np.sin(n*1.3),min(v+.36+.05*np.sin(n*2.7),.93),.032+.004*(n%2),.0112,mid if n%3 else top))      # от внутреннего края наискось вверх
        for n in range(5): v=.02+.40*n/4;L.append((.92,v,.40+.14*np.sin(n*1.9),min(v+.32,.88),.030,.0100,under if n%2 else mid))                     # от наружного края короче
        for n,u in enumerate(np.linspace(-.72,.60,9)): L.append((u*.60-.06,-.16,u*.96-.10,.54-.26*abs(u+.1)+.11*(n%2)+.05*np.sin(n*2.9),.042+.006*(n%2),.0112,top if n%3 else mid))      # от основания веером
        for i,(u0,v0,u1,v1,h,w,c) in enumerate(L): m=(u0+u1)/2+.05*np.sin(i*2.3);q=(v0+v1)/2;o.append(lock(r,[P(u0,v0,h*.5),P(m,q,h),P(u1+.05*np.sin(i*1.7),v1,h*.72)],w,c,n=7,t=.26,shape=(.60,.98,1.05,.92,.66,.34,.02),leaf=.048,out=tuple(P(0,.3,-.12)),seed=300+i+60*(s>0)))
        for i in range(26):          # рыжие клочья у корня: тонкие, вниз и наружу
            g=i/25*2-1;u=1.02*np.sign(g)*abs(g)**.5;v=.24-.44*(1-abs(g))**.8+.03*np.sin(i*2.1);h=.012+.034*(1-abs(g))**.7;a=P(u*.94,v+.10,h*.9);b=P(u*1.06,v-.03,h+.004);d=P(u*(1.16+.05*np.sin(i*1.7)),v-.17-.05*(i%3),h-.003)
            o.append(lock(r,[a,b,d],.0068,fox if i%3 else [0x8A3E18,0xB05A22,0xC87432],n=5,t=.34,shape=(.6,1.,.92,.56,.03),leaf=.05,out=tuple(P(0,.0,-.14)),seed=420+i+40*(s>0)))
    from coifs import hair
    return hair(r,o,5200)
def build(r):
    import crowns
    if 'foxears' not in crowns.ITEMS: _ears()
    h,(G,N)=hood(r);return h+stitches(r,G,N)+spine(r,G,N)+[crowns.make(r,'foxears')]+ears(r)
if __name__=='__main__':
    import sys,os;os.environ['OUT']=sys.argv[1];os.makedirs(sys.argv[1],exist_ok=True)
    import hero_defs as D,coifs,polish
    from mien import visage
    H=D.hrig(D.human()[1]);sk,f=coifs.FACES['lisa'];q=build(H);h=coifs.hair(H,[x for g in coifs.lisa(H) for x in D.flatl(g)],coifs.TRIS['lisa']);n=sum(len(x.f) for x in q);m=D.headscale(H,M.join([visage(H,sk,**f)]+h+q));print('капюшон',n,D.write_model(f'{sys.argv[1]}/hero_lisa.bytes',H,m,'human',2.,{}))
