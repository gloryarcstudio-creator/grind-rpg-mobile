"""Капюшон Лисы по портрету: две половины ткани сходятся швом от макушки к затылку. Край стоит ромбом: вершина над лбом, углы у челюсти, оттуда ткань уходит под косы.
Край подвёрнут валиком, вдоль него тёмная строчка, сзади кожаная полоса со шнуровкой. Уши отдельно: рыжая раковина с тёмным краем, внутри мех веером.
Посмотреть: python vixen.py ПАПКА, затем view.js с моделью hero_lisa"""
import os
import os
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
    @crown('foxears',(-.28,1.76,-.16),(.28,2.11,.14),2600,cell=.0125)
    def foxears(m):
        m.update(ear=fur(0xD0702C,0x9C4618,16,.05),pale=fur(0xA88462,0x8A6648,16,.04),tip=fur(0x4A2616,0x32180E,14,.04))
        def s(i):
            x,y,z=abs(i.x)-E0[0],i.y-E0[1],i.z-E0[2];U=x*SD[0]+y*SD[1]+z*SD[2];V_=x*AX[0]+y*AX[1]+z*AX[2];W=x*FR[0]+y*FR[1]+z*FR[2];l=LONG
            v=np.clip(V_/l,0,1);w=wide(v)+.002;o=np.sqrt(U**2+(W/.56)**2)-w;o=np.maximum(np.maximum(o,V_-l),-V_-.050);n=np.sqrt(U**2+((W-.022*(1-v)-.006)/.56)**2)-w*.86;n=np.maximum(n,-(V_+.046));sh=np.maximum(o,-n)/K*.6
            pl=np.maximum(np.maximum(o+.003,abs(n)-.0055),V_-l*.90)/K*.6
            # тёмный кант: верх уха и наружная кромка, вниз сходит на нет
            e=np.maximum(o-.0012,-(V_-l*(.66-.24*sm(.0,.8,U/np.maximum(w,.01)))))/K*.6;e=np.maximum(e,-n/K*.6);return [(sh,'ear'),(pl,'pale'),(e,'tip')]
        return s
def ears(r):
    """мех ушей (версия 395), как на портрете: спинка рыжая, верх тёмно-бурый с рваной границей, внутри песочный подшёрсток и кремовые пряди от корня и от внутреннего края, по наружному краю они торчат бахромой.
    Каждая прядь лежит на поверхности уха: back и face дают точку по (u поперёк −1…1, v вверх 0…1, h над поверхностью)"""
    from foxtail import RED
    from sculpt import wrow
    rng=np.random.default_rng(8);wd=lambda v:float(wide(min(max(v,0.),.985)));C=lambda *c:np.array([rgb(x) for x in c],float)
    back=lambda u,v,h:E0+SD*((wd(v)+.0025+h)*np.sin(u*np.pi/2))+AX*(LONG*v)-FR*(.56*(wd(v)+.0025+h)*np.cos(u*np.pi/2))
    face=lambda u,v,h:E0+SD*(u*wd(v)*.96)+AX*(LONG*v)+FR*(wd(v)*(.20+.10*max(0,1-u*u))+.005+h)
    v_=[];f_=[];N_=[];C_=[];SH=((0,.60),(.16,.96),(.38,1.04),(.62,.86),(.82,.50))
    def strand(S,a,b,w,c,s=1.,lift=.006,bow=0.,sag=.0012):
        """прядь от a до b по поверхности S: w полуширина в метрах, lift насколько отходит кончик, bow прогиб вбок"""
        n0=len(v_);a=np.array(a,float);b=np.array(b,float);d_=b-a;at=lambda t,k=0.,h=0.:(lambda q:S(q[0],q[1],h))(a+d_*t+np.array([bow*4*t*(1-t),0])+np.array([k/wd(a[1]+d_[1]*t),0]))
        for t,g in SH:
            p=at(t);d=unit(at(t+.02)-at(t-.02));n=unit(at(t,0,.01)-p);x=np.cross(d,n);h=.0016+lift*max(0,t-.35)**1.5;o=c[0]+(c[1]-c[0])*min(1,t*2.2) if t<.45 else c[1]+(c[2]-c[1])*(t-.45)/.55
            for z in(-1,0,1): v_.append(p+x*w*g*z+n*(h+(.22*w if z==0 else -sag)));N_.append(unit(n+x*z*.22));C_.append(o*s*(1.03 if z==0 else .93))
        v_.append(at(1.)+unit(at(1.,0,.01)-at(1.))*(.0016+lift*.55));N_.append(N_[-2]);C_.append(c[2]*s)
        for i in range(4):
            for k in(0,1): q=n0+3*i+k;f_.extend([[q,q+1,q+4],[q,q+4,q+3]])
        q=n0+12;f_.extend([[q,q+1,q+3],[q+1,q+2,q+3]])
    fox=C(0xB4561C,0xD8702A,0xEC8E40)/1.28;dark=C(0x42200F,0x542814,0x74401F)/1.28          # skins.py высветляет рыжее на капюшоне в 1.36 раза, см. TONES
    sand=C(0x9A7A58,0xBFA07A,0xDCC6A2);cream=C(0xC4A884,0xEADAC0,0xFFF8EA)
    for k,v0 in enumerate((-.10,.04,.17,.30,.43,.55,.66,.76,.84)):          # спинка: ярусы снизу вверх
        n=(8,8,8,7,7,6,5,4,3)[k]
        for i in range(n):
            u=(i+.5*(k%2)+rng.uniform(-.15,.15)+.25)/n*2-1;u=np.clip(u,-.97,.97);e=v0+rng.uniform(-.02,.02);c=dark if e+.24*max(0,u)>.56+.05*np.sin(i*2.9+k) else fox;strand(back,(u,e),(u*.90+rng.uniform(-.05,.05),min(e+rng.uniform(.24,.30),1.045)),wd(e+.06)*np.pi/2/n*rng.uniform(1.15,1.4)*.9,c,rng.uniform(.94,1.05),lift=.010)
    for i,u in enumerate(np.linspace(-.86,.86,11)): strand(face,(u*.92,-.10),(u*.88,.90-.34*abs(u)**1.4+.03*np.sin(i*2.1)),.0098,sand,.92+.06*(i%2),lift=.002)          # подшёрсток
    for i in range(7): v=.30+.56*i/6;strand(face,(.80,v),(.34,min(v+.22,.97)),.0066,sand,1.,lift=.004)
    for i in range(15):          # от внутреннего края наискось вверх
        v=-.06+.80*i/14;strand(face,(-.97,v),(-.14+.20*np.sin(i*1.9)-.30*max(0,v-.45),min(v+.30+.05*np.sin(i*2.7),.96)),.0068,cream,rng.uniform(.95,1.03),lift=.012,bow=.10)
    for k,(v0,m,ln) in enumerate(((-.14,11,.50),(-.10,10,.38),(-.10,9,.27))):          # от корня веером
        for i in range(m): u=(i+.5)/m*2-1;strand(face,(u*.72,v0),(u*1.02-.05,v0+ln*(1-.30*abs(u+.1))+.05*(i%2)+rng.uniform(-.03,.03)),.0066,cream if (i+k)%4 else sand,rng.uniform(.94,1.03),lift=.014+.004*k,bow=.06*np.sign(u))
    for i in range(20):          # бахрома по наружному краю: неровная, вверх сходит на нет
        v=-.12+.60*(i/19)**1.15;g=rng.uniform(.55,1.)*(1-.45*i/19);strand(face,(.74+.10*(i%2),v),(.90+.34*g,v+.10+.12*rng.uniform(.5,1.)),.0042+.0024*rng.uniform(0,1),(cream,cream,sand,cream,fox)[int(rng.integers(0,5))] if i>3 else cream,rng.uniform(.95,1.03),lift=.004+.008*rng.uniform(0,1),bow=-.05)
    for S,us in((face,np.linspace(-.9,.98,9)),(back,np.linspace(-.5,.98,8))):          # рыжие клочья корня ложатся на капюшон и прячут низ раковины
        for i,u in enumerate(us): strand(S,(u*.94,.05+.05*max(0,u)),(u*1.06,-.24-.12*max(0,u)-.05*(i%2)),.0095,fox,rng.uniform(.94,1.04),lift=.003)
    v=np.array(v_);f=np.array(f_);N=np.array(N_);c=np.clip(np.array(C_),0,1);k=len(v);v=np.vstack([v,v*[-1,1,1]]);N=np.vstack([N,N*[-1,1,1]]);c=np.vstack([c,c]);f=np.vstack([f,f+k]);g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);bad=(g*N[f].mean(1)).sum(1)<0;f[bad]=f[bad][:,::-1]
    Q=[np.array([np.r_[(E0+AX*(LONG*q))*[z,1,1],AX*[z,1,1],SD*[z,1,1],max(.012,wd(q)*.82),LONG*q] for q in np.linspace(-.18,1.05,60)]) for z in(-1,1)];os.makedirs('models/skin/feathers',exist_ok=True);np.save('models/skin/feathers/ears_lisa.npy',np.array(Q))          # оси ушей: по ним skins.py рисует волоски
    o=M(v,f,c[f].mean(1),wrow(r,len(v),'Head'),np.zeros(len(f)),80,N[f],c[f]);o.pen=True;print('   уши: треугольников',len(f));return [o]
def build(r):
    import crowns
    if 'foxears' not in crowns.ITEMS: _ears()
    h,(G,N)=hood(r);return h+stitches(r,G,N)+spine(r,G,N)+[crowns.make(r,'foxears')]+ears(r)
if __name__=='__main__':
    import sys,os;os.environ['OUT']=sys.argv[1];os.makedirs(sys.argv[1],exist_ok=True)
    import hero_defs as D,coifs,polish
    from mien import visage
    H=D.hrig(D.human()[1]);sk,f=coifs.FACES['lisa'];q=build(H);h=coifs.hair(H,[x for g in coifs.lisa(H) for x in D.flatl(g)],coifs.TRIS['lisa']);n=sum(len(x.f) for x in q);m=D.headscale(H,M.join([visage(H,sk,**f)]+h+q));print('капюшон',n,D.write_model(f'{sys.argv[1]}/hero_lisa.bytes',H,m,'human',2.,{}))
