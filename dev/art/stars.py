"""Что герой надевает с каждой звездой: наплечники, украшенное оружие, знак на плаще, венец и крылья легенды.
Файлы env/star_ГЕРОЙ_ЗВЕЗДА лежат в осях всей модели, а не кости. На какую кость их вешать, сказано в таблице WHERE, такая же есть в игре (Models.StarBones).
stars.py [имена] собирает файлы, stars.py look ПАПКА [имена] собирает героев со звёздами целиком, чтобы посмотреть через view.js."""
import hero_defs as HERO
import os,sys
from concurrent.futures import ProcessPoolExecutor
import polish as PL
from dead import *
import make_heroes as MH,desert as DE,fire as FI,dead as DD,raven
from graves import skull0
HEROES='iskra lisa veresk grom klyk sever yara vikhr zola bulat mara voron'.split()
# звёздочка: левая или правая кость по стороне точки, пусто: вес берётся у ближайшей точки самого героя
WHERE={1:'Shoulder.*',2:'Wrist.R',3:'',4:'Head',5:'Chest'}
OWN={('iskra',2):'LowerArm.*',('iskra',4):'Chest',('lisa',2):'Wrist.L',('lisa',5):'Body',('vikhr',2):'Wrist.*'}
def where(h,n): return OWN.get((h,n),WHERE[n])
def both(f): return [x for s in(1,-1) for x in flatl([f(s,'.L' if s>0 else '.R')])]
def gl(ms,k=1.):
    for m in flatl([ms]): m.em[:]=k
    return ms
# ---------- плоские узоры на плаще: x вправо, y вверх, высота узора идёт в -z, потом узор ложится на ткань ----------
def rib(P,W,col,h=.016,em=0,edge=None):
    """полоса с гребнем посередине вдоль ломаной"""
    P=np.array(P,float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;n=np.c_[-d[:,1],d[:,0]];W=np.broadcast_to(W,len(P));v=[];f=[]
    for p,q,w in zip(P,n,W): v+=[(*(p-q*w),0),(*p,-h*min(1,w/.012)),(*(p+q*w),0)]
    for i in range(len(P)-1):
        for k in(0,1): a=i*3+k;f+=[[a,a+1,a+4],[a,a+4,a+3]]
    return face(v,f,[edge or col if (i//2)%2 else col for i in range(len(f))],em)
def disk(c,r,col,h=.018,n=14,em=0,hole=0.):
    a=np.arange(n)*2*np.pi/n;C=np.array([*c,0.]);R_=lambda k,z:[tuple(C+V(np.cos(t)*k,np.sin(t)*k,-z)) for t in a]
    v=R_(r,0)+R_(r*.86,h)+(R_(hole,h) if hole else [tuple(C+V(0,0,-h*1.15))]);f=[]
    for i in range(n):
        j=(i+1)%n;f+=[[i,j,n+j],[i,n+j,n+i]];f+=[[n+i,n+j,2*n+j],[n+i,2*n+j,2*n+i]] if hole else [[n+i,n+j,2*n]]
    return face(v,f,[col]*len(f),em)
def face(v,f,c,em):
    v=np.array(v,float);f=np.array(f);t=v[f];k=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]>0;f[k]=f[k][:,::-1]    # наружу, к -z
    return M(v,f,np.array([hexc(x) for x in c]),wrow(RG,len(v),B),np.full(len(f),float(em)),14)
def moved(m,at,turn=0,k=1.): m.v=E(0,0,turn).apply(m.v*k)+V(*at,0);return m
def leafy(L,w,col,at=(0,0),turn=0,em=0,h=.02,edge=None): return moved(rib([(0,0),(0,L*.2),(0,L*.5),(0,L*.8),(0,L)],[w*.25,w*.85,w,w*.5,.001],col,h,em,edge),at,turn)
def onto(ms,body,H,y,gap=.010):
    """кладёт узор с серединой на высоте y на плащ: глубину берёт у ткани"""
    m=M.join(flatl([ms]));i=[H.i(b) for b in('Cape1','Cape2','Cape3')];cl=body.w[:,i].sum(1)[body.f].min(1)>(.12 if y>1.2 else .3)
    T=trimesh.Trimesh(body.v,body.f[cl],process=False);p=m.v+V(0,y,0);o=np.c_[p[:,0],p[:,1],np.full(len(p),-3.)];hit,ray,_=T.ray.intersects_location(o,np.tile([0,0,1.],(len(o),1)));z=np.full(len(p),np.nan)
    for q,r_ in zip(hit,ray): z[r_]=np.nanmin([z[r_],q[2]])
    if np.isnan(z).any(): ok=~np.isnan(z);assert ok.sum()>len(z)*.6,'узор мимо плаща';z[~ok]=[z[ok][np.argmin(((p[ok][:,:2]-q[:2])**2).sum(1))] for q in p[~ok]]
    m.v=np.c_[p[:,:2],z+m.v[:,2]-gap];return m
# ---------- общие детали ----------
def plate(H,s,sd,col,trim,r=.125,at=(.215,1.505),tilt=22,flat=.62):
    """выпуклая пластина на плече с каймой"""
    x,y=at;q=E(0,0,-s*tilt);n=16;a=np.arange(n)*2*np.pi/n;R_=lambda k,h:q.apply(np.c_[np.cos(a)*r*k*.92,np.full(n,h),np.sin(a)*r*k*1.08])+V(s*x,y,.006)
    return [loft(H,[R_(1.0,-.030),R_(1.02,0),R_(.86,r*flat*.55),R_(.52,r*flat*.9),R_(.08,r*flat)],col,'Shoulder'+sd,crease=34),loft(H,[R_(.99,-.044),R_(1.10,-.038),R_(1.10,-.012),R_(1.0,.004)],trim,'Shoulder'+sd,cap=False,crease=20)]
def horn(H,pts,r,cols,b,n=5,em=0): k=np.linspace(1,0,len(pts))**.8;return rod(H,pts,[max(.0015,r*q) for q in k],list(cols),b,n,em=em,crease=22)
def fan(n,a0,a1,f): return [f(i,i/(n-1),V(np.cos(t),np.sin(t),0)) for i,t in enumerate(np.radians(np.linspace(a0,a1,n)))]
def web(H,s,b,root,tips,col,rim,claw,low=.55):
    """перепончатое крыло: пальцы из точки root, между ними перепонка с провисшим краем"""
    root=V(*root);T=[V(*t) for t in tips];o=[];v=[];f=[];c=[]
    for t in T: m=(root+t)/2+V(0,.035,-.02);o+=[rod(H,[root,m,t],[.024,.017,.006],rim,b,5,crease=24),rod(H,[t,t+(t-root)/np.linalg.norm(t-root)*.07],[.013,.001],claw,b,4)]
    for a,e in zip(T,T[1:]):
        K=4;P=[root+(a-root)*.98,root+(e-root)*.98];mid=root+((a+e)/2-root)*(low+.16);edge=[P[0]*(1-u)**2+2*u*(1-u)*(2*mid-(P[0]+P[1])/2)+P[1]*u*u for u in np.linspace(0,1,K+1)];k=len(v);v+=[root]+edge
        for i in range(K): f+=[[k,k+1+i,k+2+i],[k,k+2+i,k+1+i]];c+=[hexc(col)*(1.06 if i%2 else .92)]*2
    v=np.array(v);o.append(M(v,f,np.clip(np.array(c),0,1),wrow(H,len(v),b),None,8));return o
# ---------- герои: функция возвращает кусок для каждой из пяти звёзд ----------
FL=(0xFF5A14,0xFF9A2A,0xFFE9A8);GD,GD2,PALEG=0xF0B63C,0xC98A2A,0xFFE6A0
def iskra(H,body,n):
    """Искра: пламя и золото"""
    if n==1: return both(lambda s,sd:[plate(H,s,sd,0x2748A8,GD),[flame(H,V(s*(.175+.042*k),1.565-.018*k,.01),(s*(.5+.35*k),1,-.25),.20-.03*k,.032,'Shoulder'+sd,FL,(0,0,-1),.15) for k in range(3)]])
    if n==2: return both(lambda s,sd:[rod(H,[V(s*.36,1.433,.010),V(s*.41,1.433,.012),V(s*.50,1.433,.026),V(s*.555,1.433,.034)],[.052,.066,.058,.052],[GD,0x2748A8,GD],'LowerArm'+sd,9,crease=20),crystal(H,V(s*.46,1.482,.020),V(0,1,0),.05,.026,0xFF9A2A,'LowerArm'+sd),[flame(H,V(s*(.41+.05*k),1.475,-.02),(-s*.55,1,-.5),.15-.02*k,.024,'LowerArm'+sd,FL,(0,0,-1),.2) for k in range(3)]])
    if n==3: return onto([rib([(np.sin(t)*.125,np.cos(t)*.125) for t in np.linspace(.5,2*np.pi-.5,20)],.013,GD,.014),leafy(.23,.052,0xFF8A22,(0,-.085),0,1,.024,0xFFC24A),leafy(.15,.034,0xFF6A1A,(-.045,-.08),20,1,.020),leafy(.15,.034,0xFF6A1A,(.045,-.08),-20,1,.020)],body,H,.92)
    if n==4: return both(lambda s,sd:[[flame(H,V(s*np.sin(t)*.150,1.475,-np.cos(t)*.105-.03),(s*np.sin(t)*.8,1,-np.cos(t)*.55),L,.040,'Chest',FL,(0,0,-1),.12) for t,L in((.62,.40),(.98,.36),(1.34,.28),(1.70,.19))],rod(H,[V(s*np.sin(t)*.150,1.468,-np.cos(t)*.105-.03) for t in np.linspace(.45,1.9,7)],[.024]*7,GD,'Chest',6)])
    return both(lambda s,sd:[fan(7,80,-40,lambda i,u,d:feather(H,V(s*(.06+.05*u),1.42-.09*u,-.215-.004*i),(s*d[0],d[1],-.26),(-s*d[1]*.3,d[0]*.3,-1),(.80,.88,.84,.74,.60,.46,.34)[i],.092-.006*i,[0xD93A12,0xFF6A1A,0xFFA02A,0xFFE9A8],'Chest',seg=5,tip=.04,bend=-.10,prof=[.35,.85,1.1,.95,.55,.04],em=[.45,.6,.8,.9,1.])),fan(6,66,-24,lambda i,u,d:feather(H,V(s*(.07+.05*u),1.41-.08*u,-.245-.004*i),(s*d[0],d[1],-.30),(-s*d[1]*.3,d[0]*.3,-1),(.44,.48,.44,.38,.30,.22)[i],.066-.004*i,[0xFF8A22,0xFFC24A,0xFFF2C4],'Chest',seg=4,tip=.04,bend=-.10,prof=[.4,1,1.05,.7,.04],em=.95))])
def lisa(H,body,n):
    """Лиса: листва, золото и хвосты"""
    G1,G2,G3=0x3E7A3C,0x67B04E,0xBFE36A;fox,tip=0xE77E2E,0xFBE9D2
    if n==1: return both(lambda s,sd:[[feather(H,V(s*(.15+.03*k),1.515-.012*k,.0),V(s*(.55+.32*k),.62-.36*k,z*(.5-.1*k)),V(-s*.4,1,0),.25-.02*k,.066,[G1,G2,G3],'Shoulder'+sd,seg=4,tip=.02,bend=-.25,prof=[.5,1,1.05,.7,.02]) for k in range(3) for z in(-1,1)],crystal(H,V(s*.185,1.525,.0),V(s*.3,1,0),.075,.034,GD,'Shoulder'+sd,em=0)])
    if n==2:
        g,z,x,b=hand('.L');o=[]
        for q in(-1,1): o+=[blade(H,g+z*q*.40+x*.055,z*q*.75+x*.75,x,.24,.034,.012,GD,PALEG,b,tip=.6,curve=.03),blade(H,g+z*q*.58-x*.06,z*q*1-x*.25,x,.24,.030,.012,GD,PALEG,b,tip=.6,curve=-.05),crystal(H,g+z*q*.30+x*.085,x+z*q*.3,.10,.026,0x9CFF6A,b),feather(H,g+z*q*.20+x*.05,x*1+z*q*.55,V(0,1,0),.15,.040,[G1,G2,G3],b,seg=3)]
        return o
    if n in(3,5):
        gold=n==5;o=[];L=((-62,.80),(-38,.98),(-14,1.10),(14,1.10),(38,.98),(62,.80)) if gold else ((-30,.62),(30,.62));c1,c2=(GD,0xFFF2C4) if gold else (fox,tip)
        for k,(a,l) in enumerate(L):
            d=E(0,0,-a).apply(V(0,1,0)) if gold else E(0,0,a).apply(V(0,-1,0));w=np.cross(d,V(0,0,1))*(1 if a>0 else -1);z0=-.30 if gold else -.20;P=[V(d[0]*.05,1.0,z0),V(0,1.0,z0)+d*l*.35+w*.05+V(0,0,-.05),V(0,1.0,z0)+d*l*.70+w*.03+V(0,0,-.07),V(0,1.0,z0)+d*l*.88-w*.01+V(0,0,-.06),V(0,1.0,z0)+d*l*1.0-w*.06+V(0,0,-.05)]
            o+=[sculpt(H,[cone(P[0],P[1],.028,.074,c1,'Body',k=.05),cone(P[1],P[2],.074,.082,c1,'Body',k=.05),cone(P[2],P[3],.080,.050,c2,'Body',k=.03),cone(P[3],P[4],.048,.004,c2,'Body',k=.03)],.024,190,noise=.005,nf=22)]
            if gold: k_=o[-1];k_.em[np.abs(k_.fc-hexc(c2)).sum(1)<.25]=.8
        return o
    if n==4: return both(lambda s,sd:[rod(H,[V(s*.050,1.860,.02),V(s*.095,1.960,-.02),V(s*.150,2.050,-.05),V(s*.165,2.170,-.06)],[.022,.019,.014,.002],[GD2,GD],'Head',6,crease=24),rod(H,[V(s*.085,1.935,-.012),V(s*.055,2.010,.03),V(s*.060,2.080,.05)],[.014,.010,.001],GD,'Head',5),rod(H,[V(s*.142,2.035,-.045),V(s*.215,2.085,-.02),V(s*.245,2.150,-.01)],[.013,.009,.001],GD,'Head',5),[feather(H,V(*p),V(*d),V(0,0,1),.10,.036,[G2,G3],'Head',seg=3,em=.25) for p,d in(((s*.105,1.975,-.02),(s*1,.35,.3)),((s*.155,2.10,-.05),(-s*.8,.6,.2)),((s*.225,2.10,-.015),(s*.9,.1,.3)))]])+[rod(H,[V(np.sin(q)*.128,1.842+.012*np.cos(q),np.cos(q)*.128+.004) for q in np.linspace(-1.5,1.5,9)],[.013]*9,GD,'Head',5),crystal(H,V(0,1.835,.128),V(0,1,.25),.075,.024,0x9CFF6A,'Head')]
def veresk(H,body,n):
    """Вереск: луна, мотыльки и мятный свет"""
    MN,PU,PU2,LI=0x7BF2A8,0x6B3E92,0x9A64C8,0xE6FFEA
    def moon(c,r,X,Y,b,col=GD,w=.040,a=2.25,m=13): Q=np.linspace(-a,a,m);return rod(H,[V(*c)+X*np.sin(q)*r-Y*np.cos(q)*r for q in Q],[max(.002,w*np.cos(q/a*np.pi/2)) for q in Q],col,b,5,crease=26)
    if n==1: return both(lambda s,sd:[plate(H,s,sd,PU,MN,.120),moon((s*.225,1.625,.0),.080,V(1,0,0),V(0,1,0),'Shoulder'+sd,GD,.024),crystal(H,V(s*.225,1.590,.0),V(0,1,0),.085,.024,MN,'Shoulder'+sd)])
    if n==2: g,z,x,b=hand('.R');y=V(0,1,0);c=g+z*.86;return [moon(c-z*.02,.215,x,z,b,GD,.034),moon(c-z*.02,.215,y,z,b,GD2,.024)]+[crystal(H,c+(x*np.cos(t)+y*np.sin(t))*.165+z*.08,z+(x*np.cos(t)+y*np.sin(t))*.2,.15,.030,MN,b) for t in np.arange(4)*np.pi/2+.78]
    if n==3: return onto([rib([(np.sin(q)*.115-.02,np.cos(q)*.115) for q in np.linspace(.75,2*np.pi-.75,18)],[max(.002,.036*np.sin(t*np.pi)) for t in np.linspace(0,1,18)],GD,.022,0,PALEG)]+[leafy(L,.020,MN,(.045,.0),a,1,.018) for a,L in((0,.070),(90,.050),(180,.070),(270,.050))]+[disk((-.10,-.165),.013,MN,.012,8,1),disk((.10,.165),.013,MN,.012,8,1)],body,H,.98)
    if n==4: return [moon((0,2.045,-.03),.205,V(1,0,0),V(0,.94,-.34),'Head',GD,.036)]+[x for k in range(8) for t in[k*np.pi/4+.39] for e in[V(np.cos(t)*.305,1.765,np.sin(t)*.305)] for x in(rod(H,[e,e-V(0,.045,0)],[.006,.006],GD,'Head',4),crystal(H,e-V(0,.035,0),V(0,-1,0),.080,.022,MN if k%2 else 0xD58BE8,'Head'))]+[crystal(H,V(0,1.835,.150),V(0,1,.1),.11,.034,MN,'Head')]
    def wing(s,sd):
        o=[]
        for (rx,ry),c,t in(((.36,.25),(.40,1.62),-34),((.25,.19),(.30,1.16),30)):
            q=E(0,0,s*-t);a=np.linspace(0,2*np.pi,15)[:-1];sh=lambda k,h:np.array([V(s*c[0],c[1],-.25-.30*(c[0]+0))+q.apply(V(np.cos(u)*rx*k*(1+.10*np.cos(3*u)),np.sin(u)*ry*k*(1+.12*np.sin(2*u)),0))+V(0,0,h) for u in a])
            o+=[loft(H,[sh(1.0,-.006),sh(1.04,0),sh(1.0,.006)],MN,'Chest',em=.75,crease=20),loft(H,[sh(.90,-.010),sh(.91,0),sh(.90,.010)],PU,'Chest',em=.12,crease=20),loft(H,[sh(.60,-.013),sh(.61,0),sh(.60,.013)],PU2,'Chest',em=.25,crease=20),loft(H,[sh(.24,-.017),sh(.25,0),sh(.24,.017)],LI,'Chest',em=1,crease=20)]
        o+=[rod(H,[V(s*.02,1.42,-.20),V(s*.14,1.44,-.25),V(s*.24,1.54,-.30)],[.024,.018,.006],GD,'Chest',5),rod(H,[V(s*.02,1.36,-.20),V(s*.12,1.27,-.25),V(s*.20,1.20,-.29)],[.020,.015,.005],GD,'Chest',5)];return o
    return both(wing)
def grom(H,body,n):
    """Гром: молнии и барабаны бури"""
    ST,ST2,BL,LT=0xAEB7C6,0x6E7A8E,0x3E7CB8,0x9FE8FF
    bolt=lambda c,X,Y,k,b,w=.030:[blade(H,V(*c)+X*.030*k+Y*.13*k,-Y-X*.42,X,.17*k,w*k,.012,LT,0xF2FEFF,b,em=1,tip=.35),blade(H,V(*c)-X*.030*k-Y*.13*k,Y+X*.42,X,.17*k,w*k,.012,LT,0xF2FEFF,b,em=1,tip=.35)]
    if n==1: return both(lambda s,sd:[plate(H,s,sd,ST,GD,.142,(.220,1.515)),plate(H,s,sd,BL,GD,.112,(.290,1.440),46),[horn(H,[V(s*(.19+.055*k),1.595-.02*k,.0),V(s*(.215+.075*k),1.665-.02*k,-.01),V(s*(.225+.105*k),1.750-.03*k,-.03)],.030,(GD2,GD,PALEG),'Shoulder'+sd) for k in range(2)]])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);c=g+z*.78;o=[]
        for s in(-1,1): o+=[loftbox(H,c+x*s*.265,.018,.155,.155,GD,b,ax=(x,y,z)),crystal(H,c+x*s*.27,x*s,.17,.085,LT,b,4,mid=.2)]+[horn(H,[c+x*s*.265+y*t*.12+z*q*.12,c+x*s*.32+y*t*.17+z*q*.17,c+x*s*.40+y*t*.18+z*q*.18],.026,(GD2,GD),b) for t in(-1,1) for q in(-1,1)]
        return o+[loftbox(H,c+z*.125,.13,.05,.018,GD,b,ax=(x,y,z)),crystal(H,c+z*.13,z,.18,.045,LT,b)]+bolt(c+y*.125,x,z,.62,b)+bolt(c-y*.125,x,z,.62,b)
    if n==3: return onto([disk((0,0),.150,GD,.012,18,0,.118),rib([(.055,.165),(-.035,.015),(.030,.005),(-.050,-.170)],[.004,.036,.036,.002],LT,.026,1)]+[leafy(.055,.020,GD,(np.sin(t)*.145,np.cos(t)*.145),-np.degrees(t),0,.016) for t in np.arange(8)*np.pi/4+.39],body,H,1.0)
    if n==4: return both(lambda s,sd:[[feather(H,V(s*.138,1.800-.012*k,-.02-.012*k),V(s*(.42+.22*k),1-.22*k,-.55-.12*k),V(s,0,.4),.36-.045*k,.052,[GD2,GD,PALEG],'Head',seg=4,tip=.12,bend=.12,prof=[.6,1,1,.8,.1]) for k in range(5)],disc3(H,V(s*.150,1.795,-.01),V(s,0,0),.045,GD,'Head'),disc3(H,V(s*.162,1.795,-.01),V(s,0,0),.026,LT,'Head',1)])+[crystal(H,V(0,1.86,.135),V(0,1,.25),.12,.032,LT,'Head')]
    c=V(0,1.44,-.36);o=[rod(H,[c+V(np.sin(t)*.47,np.cos(t)*.47,0) for t in np.linspace(-2.55,2.55,25)],[.017]*25,GD2,'Chest',5)]
    for t in np.linspace(-2.45,2.45,7): p=c+V(np.sin(t)*.47,np.cos(t)*.47,.0);o+=[rod(H,[p+V(0,0,.05),p-V(0,0,.05)],[.092,.092],BL,'Chest',10,crease=30),rod(H,[p+V(0,0,.062),p+V(0,0,.044)],[.100,.100],GD,'Chest',10,crease=30),rod(H,[p-V(0,0,.044),p-V(0,0,.062)],[.100,.100],GD,'Chest',10,crease=30)]+[rod(H,[p+V(0,0,q*.060),p+V(0,0,q*.068)],[.076,.070],0xF6EFDC,'Chest',10) for q in(-1,1)]+[disc3(H,p-V(0,0,.069),V(0,0,-1),.036,LT,'Chest',1)]
    for t in np.linspace(-2.05,2.05,6): d=V(np.sin(t),np.cos(t),0);o+=bolt(c+d*.62,V(d[1],-d[0],0),d,.72,'Chest')
    return o
def disc3(H,c,ax,r,col,b,em=0,h=.012): return rod(H,[c,c+ax*h],[r,r*.86],col,b,10,em=em,crease=30)
def klyk(H,body,n):
    """Клык: кость, красная кожа и перепончатые крылья"""
    RD,RD2,DK,BO,BO2,EY=0x9A2A34,0x5E1A24,0x2A1E22,0xF1E6CF,0xCDBD9C,0xFF4A3A
    if n==1: return both(lambda s,sd:[plate(H,s,sd,RD2,BO2,.125),[horn(H,[V(s*(.165+.048*k),1.565-.018*k,.03-.03*k),V(s*(.200+.072*k),1.665-.030*k,.02-.03*k),V(s*(.180+.105*k),1.765-.050*k,.0-.03*k)],.034,(BO2,BO),'Shoulder'+sd) for k in range(3)]])
    if n==2:
        g,z,x,b=hand('.R');f=x;u=z;w=V(0,1,0);p=lambda a,h=0,q=0:g+f*a+u*h+w*q;o=[blade(H,p(.56,.085),f,w,.26,.040,.014,0xC9CFDA,0xF4F7FB,b,tip=.55),crystal(H,p(.30,.135),u,.085,.034,EY,b)]
        for q in(-1,1): o+=[horn(H,[p(.47,.09,q*.22),p(.60,.09,q*.32),p(.76,.09,q*.34)],.034,(BO2,BO),b),horn(H,[p(.40,.09,q*.40),p(.34,.09,q*.54),p(.20,.09,q*.62)],.032,(BO2,BO),b),horn(H,[p(.42,.09,q*.38),p(.52,.09,q*.50),p(.66,.09,q*.55)],.026,(BO2,BO),b),crystal(H,p(.44,.115,q*.28),u,.05,.024,EY,b)]
        return o
    if n==3: return onto([rib([(x-.030,.15-.02*abs(k)),(x+.004,.05),(x+.010,-.05),(x-.012,-.16+.03*abs(k))],[.002,.024,.022,.002],EY,.022,.85) for k,x in((-1,-.075),(0,0),(1,.075))]+[rib([(-.125,.115),(-.135,0),(-.095,-.125)],[.003,.013,.003],BO,.012),rib([(.125,.115),(.135,0),(.095,-.125)],[.003,.013,.003],BO,.012)],body,H,.82)
    if n==4:
        o=[horn(H,[V(0,1.835-.10*u*u,.085-.23*u),V(0,1.955-.09*u*u,.075-.30*u),V(0,2.055-.10*u-.05*u*u,.020-.37*u)],.040,(DK,RD,EY),'Head') for u in np.linspace(0,1,7)]
        return o+both(lambda s,sd:[horn(H,[V(s*.110,1.780,.055),V(s*.175,1.810,.095),V(s*.195,1.885,.125),V(s*.175,1.960,.130)],.030,(BO2,BO),'Head'),disc3(H,V(s*.112,1.770,.040),V(s,0,.3),.040,BO2,'Head')])+[rod(H,[V(np.sin(q)*.124,1.768,np.cos(q)*.130) for q in np.linspace(-2.2,2.2,13)],[.016]*13,RD2,'Head',5),crystal(H,V(0,1.768,.132),V(0,1,.2),.055,.024,EY,'Head')]
    return both(lambda s,sd:web(H,s,'Chest',(s*.09,1.42,-.22),[(s*.34,2.10,-.34),(s*.70,1.90,-.44),(s*.80,1.52,-.46),(s*.66,1.16,-.42),(s*.36,.98,-.34)],RD,DK,BO))
def sever(H,body,n):
    """Север: лёд и снежные узоры"""
    IC,IC2,LT,WH=0x2F9BC1,0x7FD4EE,0xBDF6FF,0xF4FDFF
    if n==1: return both(lambda s,sd:[plate(H,s,sd,IC,WH,.130),[crystal(H,V(s*(.165+.040*k),1.545-.018*k,.03*(-1)**k),V(s*(.22+.42*k),1,-.12*(-1)**k),.29-.045*k,.044-.004*k,(LT,IC2)[k%2],'Shoulder'+sd,5,em=.55) for k in range(4)]])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);c=g+z*.80;o=[crystal(H,c+z*.05,z,.36,.080,LT,b,6)]
        for k in range(6):
            d=x*np.cos(k*np.pi/3)+y*np.sin(k*np.pi/3);e=x*np.cos(k*np.pi/3+1.57)+y*np.sin(k*np.pi/3+1.57);o.append(crystal(H,c+d*.05,d+z*.18,.24,.034,(LT,IC2)[k%2],b,5));o+=[crystal(H,c+d*.15,d*.7+e*q*.7+z*.2,.075,.018,WH,b,4) for q in(-1,1)]
        return o
    if n==3:
        o=[disk((0,0),.030,WH,.020,6,1)]
        for k in range(6): a=k*60;o+=[leafy(.175,.017,LT,(0,0),a,1,.020)]+[moved(rib([(0,0),(q*.040,.045)],[.011,.003],WH,.016,1),tuple(E(0,0,a).apply(V(0,h,0))[:2]),a) for q in(-1,1) for h in(.070,.115)]
        return onto(o,body,H,.92)
    if n==4: return [crystal(H,V(np.cos(q)*.130,1.800,np.sin(q)*.138),V(np.cos(q)*.38,1,np.sin(q)*.38),.34-.050*abs(i-4),.036,(LT,IC2)[i%2],'Head',5,mid=.35) for i in range(9) for q in[np.pi/2+(i-4)*.56]]+[rod(H,[V(0,1.800,.150),V(0,1.800,.168)],[.034,.028],WH,'Head',6),crystal(H,V(0,1.77,.165),V(0,1,.05),.10,.034,0x59C8FF,'Head',6,mid=.5)]
    return both(lambda s,sd:[fan(6,78,-30,lambda i,u,d:crystal(H,V(s*(.07+.05*u),1.42-.08*u,-.24),V(s*d[0],d[1],-.26),(.78,.86,.80,.66,.50,.36)[i],.060-.004*i,(LT,IC2)[i%2],'Chest',5,em=.8,mid=.42)),fan(5,68,-16,lambda i,u,d:crystal(H,V(s*(.07+.05*u),1.41-.07*u,-.265),V(s*d[0],d[1],-.28),.40-.045*i,.034,WH,'Chest',5,em=.9,mid=.42)),rod(H,[V(s*.02,1.46,-.225),V(s*.13,1.44,-.25),V(s*.16,1.30,-.25)],[.034,.030,.010],WH,'Chest',6)])
def yara(H,body,n):
    """Яра: солнце, перья и бирюза"""
    TQ,TQ2,CR,OR=0x159086,0x3CF0D0,0xF6EAD0,0xE8622E
    if n==1: return both(lambda s,sd:[plate(H,s,sd,GD,CR,.120),[feather(H,V(s*(.18+.030*k),1.530-.022*k,z),V(s*(.62+.22*k),.50-.34*k,z*3.4),V(-s*.4,1,0),.30-.03*k,.046,[(TQ,OR,CR)[k],(0x1FA99C,0xFF8A3C,CR)[k],GD],'Shoulder'+sd,seg=4,tip=.1,bend=-.2,prof=[.6,1,1,.85,.1]) for k in range(3) for z in(-.055,.0,.055)],crystal(H,V(s*.205,1.575,.0),V(s*.2,1,0),.06,.034,TQ2,'Shoulder'+sd)])
    if n==2: g,z,x,b=hand('.R');y=V(0,1,0);c=g+z*.98;return [blade(H,c+z*.02,z,x,.60,.080,.022,TQ,TQ2,b,em=.5,tip=.6)]+[blade(H,c+x*s*.03,z*.42+x*s,z,.30,.040,.014,GD,PALEG,b,tip=.6,curve=.10) for s in(-1,1)]+[blade(H,c+y*s*.03,z*.42+y*s,z,.24,.034,.014,GD,PALEG,b,tip=.6,curve=.08) for s in(-1,1)]+[crystal(H,c-z*.02+d*.045,d,.06,.030,TQ2,b,4) for d in(x,-x,y,-y)]+[feather(H,c-z*.06+(x*np.cos(t)+y*np.sin(t))*.03,-z*.9+x*np.cos(t)*.5+y*np.sin(t)*.5,x*np.sin(t)-y*np.cos(t),.34,.036,[(TQ,CR)[k%2],GD],b,seg=3) for k in range(6) for t in[k*1.047]]
    if n==3: return onto([disk((0,0),.070,GD,.022,16),disk((0,0),.038,TQ2,.030,10,1)]+[leafy(.105 if k%2 else .070,.020,(GD,PALEG)[k%2],(-np.sin(t)*.078,np.cos(t)*.078),np.degrees(t),0,.016) for k in range(12) for t in[k*np.pi/6]],body,H,.92)
    if n==4: return [feather(H,V(np.sin(t)*.120,1.820+.03*np.cos(t),-.05),V(np.sin(t)*1.02,np.cos(t)*1.0+.12,-.22),V(0,0,1),L,.050,[c,c2,GD,CR],'Head',seg=4,tip=.12,prof=[.6,1,1,.9,.12]) for i in range(9) for t in[(i-4)*.36] for L in[.42-.028*abs(i-4)] for c,c2 in[((TQ,0x1FA99C),(OR,0xFF8A3C),(CR,0xFFFFFF))[abs(i-4)%3]]]+[rod(H,[V(np.sin(q)*.128,1.800,np.cos(q)*.134-.004) for q in np.linspace(-2.3,2.3,13)],[.019]*13,GD,'Head',5),disc3(H,V(0,1.800,.128),V(0,0,1),.046,GD,'Head'),disc3(H,V(0,1.800,.139),V(0,0,1),.028,TQ2,'Head',1)]
    c=V(0,1.62,-.34);k=lambda t,r:c+V(np.sin(t)*r,np.cos(t)*r,0);q=np.linspace(0,2*np.pi,25)
    return [rod(H,[k(t,.30) for t in q],[.026]*25,GD,'Chest',5),rod(H,[k(t,.235) for t in q],[.012]*25,TQ2,'Chest',4,em=1)]+[blade(H,k(t,.32),V(np.sin(t),np.cos(t),0),V(np.cos(t),-np.sin(t),0),(.34,.20)[i%2],(.050,.034)[i%2],.014,(GD,0xFFD25A)[i%2],PALEG,'Chest',em=(.55,.3)[i%2],tip=.75) for i in range(16) for t in[i*np.pi/8]]+[crystal(H,k(t,.265)-V(0,0,.01),V(0,0,-1),.05,.024,TQ2,'Chest',5) for t in np.arange(8)*np.pi/4]
def vikhr(H,body,n):
    """Вихрь: ветер, сапфиры и кольца"""
    IN,IN2,SA,CR=0x3A4FA8,0x5F7CE0,0x59B8FF,0xF1E3C2
    curl=lambda c,X,Y,r,t0,b,col,w=.022,em=.8,m=12,tn=4.4:rod(H,[V(*c)+(X*np.cos(t0+t)+Y*np.sin(t0+t))*r*(1-.16*t) for t in np.linspace(0,tn,m)],[max(.002,w*np.sin(min(1,u*1.25+.04)*np.pi*.8+.3)*(1-.5*u)) for u in np.linspace(0,1,m)],col,b,4,em=em,crease=20)
    if n==1: return both(lambda s,sd:[plate(H,s,sd,IN,GD,.124),curl((s*.235,1.640,.0),V(s,0,0),V(0,1,0),.120,-1.4,'Shoulder'+sd,SA,.028),curl((s*.235,1.615,-.08),V(s,0,0),V(0,1,0),.085,-1.2,'Shoulder'+sd,CR,.018,.3),crystal(H,V(s*.215,1.585,.055),V(0,1,.4),.06,.030,SA,'Shoulder'+sd)])
    if n==2:
        o=[]
        for sd in('.R','.L'):
            g,z,x,b=hand(sd);c=g+z*.17;y=V(0,1,0)
            for i in range(6): t=i*np.pi/3+.3;d=z*np.cos(t)+x*np.sin(t);e=np.cross(y,d);o.append(blade(H,c+d*.225,d*.55+e*.95,d,.24,.046,.014,SA,0xF2FBFF,b,em=.8,tip=.7,curve=-.05))
            o.append(loft(H,[np.array([c+(z*np.cos(t)+x*np.sin(t))*r_+y*h for t in np.arange(18)*np.pi/9]) for r_,h in((.235,-.022),(.262,0),(.235,.022))],GD,b,cap=False,crease=20))
        return o
    if n==3: return onto([moved(rib([(np.cos(t)*r_,np.sin(t)*r_) for t in np.linspace(0,3.6,14) for r_ in[.150*(1-.22*t)]],[max(.002,.026*np.sin(min(1,u+.06)*np.pi*.9)) for u in np.linspace(0,1,14)],(SA,0xD9F0FF,SA)[k],.020,.9),(0,0),k*120) for k in range(3)]+[disk((0,0),.022,GD,.024,10)],body,H,.86)
    if n==4: return [feather(H,V((k-1)*.030,1.865,.105),V((k-1)*.42,1,-.25-.1*abs(k-1)),V(0,.3,1),.46-.08*abs(k-1),.054,[(IN2,CR,IN2)[k],(SA,0xFFFFFF,SA)[k],0xE6F6FF],'Head',seg=5,tip=.15,bend=-.30,prof=[.4,.9,1.05,.9,.15],em=.15) for k in range(3)]+[disc3(H,V(0,1.840,.112),V(0,.25,1),.052,GD,'Head'),crystal(H,V(0,1.815,.128),V(0,1,.05),.085,.034,SA,'Head',6,mid=.5)]+[rod(H,[V(np.sin(q)*.158,1.795+.02*np.cos(q*2),np.cos(q)*.160-.004) for q in np.linspace(-2.6,2.6,17)],[.011]*17,GD,'Head',5)]
    o=[]
    for c,k in((V(0,2.02,-.36),1.0),(V(.56,1.56,-.36),.86),(V(-.56,1.56,-.36),.86)): o+=chakram(H,c,V(0,0,1),V(0,1,0),.20*k,'Chest',1.4)
    for s in(-1,1): o+=[curl((s*.30,1.62,-.34),V(s,0,0),V(0,1,0),.40,-1.9,'Chest',SA,.030,.9,16,3.4),curl((s*.26,1.40,-.33),V(s,0,0),V(0,1,0),.30,-2.2,'Chest',CR,.020,.5,14,3.2)]
    return o
def zola(H,body,n):
    """Зола: лава и кольцо огня"""
    IR,OB=0x3A343C,0x241C24
    if n==1: return both(lambda s,sd:[plate(H,s,sd,IR,HOT,.125),[rock(H,V(s*(.175+.050*k),1.575-.025*k,.02*(-1)**k),(.034,.060,.034),OB,'Shoulder'+sd,k+3,E(0,0,-s*(10+18*k)),j=.10,sub=0) for k in range(3)],[flame(H,V(s*(.195+.045*k),1.580-.03*k,-.01),(s*(.3+.4*k),1,-.1),.24-.05*k,.036,'Shoulder'+sd,(LAVA,HOT,0xFFF0B0),(0,0,1),.15) for k in range(3)]])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);c=g+z*.74;o=[]
        for k in range(4): t=k*np.pi/2+.78;d=x*np.cos(t)+y*np.sin(t);o+=[horn(H,[c-z*.10+d*.06,c-z*.02+d*.19,c+z*.16+d*.23,c+z*.32+d*.13],.032,(IR,0x5A5058,GD),b),flame(H,c+z*.02+d*.12,z+d*.45,.26,.040,b,(LAVA,HOT,0xFFF0B0),np.cross(z,d),.15)]
        return o+[flame(H,c+z*.05,z,.46,.080,b,(LAVA,HOT,0xFFF0B0),x,.06),rod(H,[c-z*.13,c-z*.10,c-z*.07],[.030,.062,.030],GD,b,8)]
    if n==3: return onto([leafy(.170,.034,HOT if k%2 else LAVA,(0,0),k*60,1,.022,SUN) for k in range(6)]+[leafy(.085,.018,0xFFF0B0,(0,0),k*60+30,1,.026) for k in range(6)]+[disk((0,0),.026,0xFFF0B0,.030,8,1)],body,H,.66)
    if n==4: return [flame(H,V(np.cos(a)*.134,1.800,np.sin(a)*.140-.004),(np.cos(a)*.42,1,np.sin(a)*.42),.34-.040*abs(i-4),.044,'Head',(LAVA,HOT,0xFFF0B0),(-np.sin(a),0,np.cos(a)),.12*(-1)**i) for i in range(9) for a in[np.pi/2+(i-4)*.58]]+[loft(H,[np.c_[np.cos(q)*r_,np.full(16,1.786+h),np.sin(q)*r_*1.05-.004] for q in[np.arange(16)*np.pi/8] for r_,h in((.136,-.020),(.150,-.014),(.150,.014),(.136,.020))],GD,'Head',cap=False,crease=20),crystal(H,V(0,1.765,.152),V(0,1,.1),.09,.032,SUN,'Head')]
    c=V(0,1.46,-.36);q=np.linspace(0,2*np.pi,23);o=[rod(H,[c+V(np.sin(t)*.40,np.cos(t)*.40,0) for t in q],[.030 if i%2 else .042 for i in range(23)],[OB,IR],'Chest',5,crease=15),rod(H,[c+V(np.sin(t)*.40,np.cos(t)*.40,-.022) for t in q],[.026]*23,HOT,'Chest',4,em=1)]
    for i in range(13): t=(i-6)*.40;d=V(np.sin(t),np.cos(t),0);o.append(flame(H,c+d*.40,d+V(0,.25,-.05),(.40,.27)[i%2]*(1-.05*abs(i-6)),.052,'Chest',(LAVA,HOT,0xFFF0B0),(d[1],-d[0],0),.14*(-1)**i))
    return o
def bulat(H,body,n):
    """Булат: дракон"""
    RD,RD2,DK,BO=0x9A2C20,0x7E241C,0x3A2A32,0xEBDCB8
    if n==1: return both(lambda s,sd:[plate(H,s,sd,RD2,GD,.158,(.225,1.545),18),[horn(H,[V(s*(.150+.052*k),1.640-.012*k,.045-.045*k),V(s*(.185+.082*k),1.755-.025*k,.035-.055*k),V(s*(.235+.105*k),1.840-.050*k,-.01-.055*k)],.040,(DK,GD2,GD),'Shoulder'+sd) for k in range(3)],crystal(H,V(s*.24,1.615,.105),V(s*.2,1,.6),.07,.036,SUN,'Shoulder'+sd)])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);p=lambda a,s=0:g+z*a+x*s;o=[horn(H,[p(.13,s*.05),p(.10,s*.19),p(.20,s*.30),p(.34,s*.32)],.038,(DK,GD2,GD),b) for s in(-1,1)]
        for s in(-1,1): o+=[flame(H,p(.30+.17*k,s*.070),z*1+x*s*.75,.21-.012*k,.034,b,(LAVA,HOT,0xFFF0B0),x*-s,.12) for k in range(5)]
        return o+[crystal(H,p(.115)+y*.022,y,.05,.040,SUN,b,6),crystal(H,p(.115)-y*.022,-y,.05,.040,SUN,b,6),flame(H,p(1.24),z,.26,.050,b,(LAVA,HOT,0xFFF0B0),x,.05)]
    if n==3: return onto([rib([(np.cos(t)*.19,np.sin(t)*.095) for t in np.linspace(0,2*np.pi,21)],.015,GD,.016),disk((0,0),.088,HOT,.018,16,1),leafy(.150,.024,DK,(0,-.075),0,0,.034)]+[leafy(.12,.026,GD,(s*.10*k,.070),-s*(14+16*k),0,.018) for s in(-1,1) for k in(.5,1.2)],body,H,.88)
    if n==4: return both(lambda s,sd:[horn(H,[V(s*.085,1.870,.045),V(s*.155,1.990,.050),V(s*.170,2.120,-.005),V(s*.120,2.250,-.080)],.050,(GD2,GD,PALEG),'Head',6),horn(H,[V(s*.140,1.780,.0),V(s*.245,1.800,-.010),V(s*.300,1.890,.0),V(s*.300,1.980,.030)],.036,(GD2,GD,PALEG),'Head',6)])+[flame(H,V(0,1.900-.09*u*u,.050-.215*u),(0,1,-.55-.4*u),.30-.08*u,.042,'Head',(LAVA,HOT,0xFFF0B0),(0,0,-1),.16) for u in np.linspace(0,1,5)]+[crystal(H,V(0,1.845,.142),V(0,1,.2),.09,.034,SUN,'Head')]
    return both(lambda s,sd:web(H,s,'Chest',(s*.11,1.46,-.25),[(s*.40,2.26,-.38),(s*.80,2.02,-.50),(s*.92,1.58,-.52),(s*.76,1.14,-.48),(s*.40,.92,-.38)],0xD9532A,0x5A1A16,GD))
def mara(H,body,n):
    """Мара: кость, серебро и свет душ"""
    SV,DR,SO,HO,LI=0xD8D2E6,0x5A3A86,0x8CFFE0,0x3CE0C0,0xB48CF0;SP=(0x6A4AC0,LI,0xE8D8FF)
    if n==1: return both(lambda s,sd:[plate(H,s,sd,DR,SV,.122),skull(H,V(s*.225,1.590,.035),.62,SO,cell=.0145,tris=300) and [bone_to(m,H,'Shoulder'+sd) for m in flatl([skull(H,V(s*.225,1.600,.030),.62,SO,cell=.0155,tris=260)])],[horn(H,[V(s*(.255+.03*k),1.560-.03*k,-.045*k),V(s*(.325+.04*k),1.615-.02*k,-.055*k),V(s*(.365+.04*k),1.715-.03*k,-.07*k)],.030,(SV,BN),'Shoulder'+sd) for k in range(2)]])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);q=lambda a,s=0:g+z*a+x*s;o=[flame(H,q(a,s),z*1.0+x*t,l,.036,b,(HO,SO,0xF2FFFC),y,.10) for a,s,t,l in((1.00,.14,-.25,.24),(1.03,.28,.0,.26),(.98,.42,.2,.24),(.88,.56,.45,.22),(.74,.68,.75,.18))]
        return o+[blade(H,q(.82,-.03),-x*1+z*.25,z,.34,.050,.016,SV,SO,b,em=.35,tip=.75,curve=-.10),glow(rock(H,q(.82,0),(.052,.052,.052),SO,b,4,j=.05,sub=1)),horn(H,[q(.90,0),q(1.02,-.02),q(1.16,.02)],.034,(SV,BN),b)]
    if n==3:
        m=[x for x in skull0((0,0,0),1.05,0,False,260)];o=[]
        for x in m: x.v=x.v*V(1,1,.42);x.v[:,2]=np.minimum(x.v[:,2],0)-.004;o.append(x)
        o+=[disk((s*.050,.005),.024,SO,.075,8,1) for s in(-1,1)]+[rib([(s*.10,-.10),(s*.165,.0),(s*.150,.13),(s*.085,.20)],[.004,.022,.020,.002],SV,.016) for s in(-1,1)]+[leafy(.10,.022,SO,(x,.125),a,1,.018) for x,a in((-.05,14),(0,0),(.05,-14))]
        return onto(o,body,H,.86)
    if n==4:
        c=V(0,1.90,-.075);k=lambda t,r_,z=0:c+V(np.sin(t)*r_,np.cos(t)*r_,z);Q=np.linspace(-2.0,2.0,17)
        return [rod(H,[k(t,.235) for t in Q],[max(.003,.026*np.cos(t/2.0*np.pi/2)) for t in Q],SV,'Head',5,crease=22),rod(H,[k(t,.180) for t in Q],[max(.002,.011*np.cos(t/2.0*np.pi/2)) for t in Q],SO,'Head',4,em=1)]+[blade(H,k(t,.250),V(np.sin(t),np.cos(t),-.12),V(np.cos(t),-np.sin(t),0),.24-.035*abs(i-3),.034,.012,LI if i%2 else SV,SO if i%2 else 0xFFFFFF,'Head',em=.35,tip=.75) for i in range(7) for t in[(i-3)*.46]]
    def wing(s,sd):
        o=[feather(H,V(s*(.06+.012*i),1.43-.030*i,-.222-.006*i),(s*np.cos(a),np.sin(a),-.26),(-s*np.sin(a)*.3,np.cos(a)*.3,-1),L,.088-.006*i,[0x3E2A78,0x7A56D0,LI,SO],'Chest',seg=5,tip=.03,bend=-.14,prof=[.3,.8,1.1,1,.6,.03],em=[.25,.4,.55,.8,1.]) for i,(a,L) in enumerate(((1.31,.78),(1.00,.88),(.68,.84),(.36,.72),(.02,.56),(-.34,.42)))]
        o+=[feather(H,V(s*(.07+.012*i),1.42-.030*i,-.250-.006*i),(s*np.cos(a),np.sin(a),-.30),(-s*np.sin(a)*.3,np.cos(a)*.3,-1),L,.050-.004*i,[HO,SO,0xF2FFFC],'Chest',seg=4,tip=.03,bend=-.14,prof=[.4,1,1.05,.7,.03],em=.95) for i,(a,L) in enumerate(((1.15,.40),(.84,.46),(.50,.42),(.16,.34)))]
        return o+[rod(H,[V(s*.02,1.46,-.215),V(s*.10,1.45,-.235),V(s*.13,1.30,-.24)],[.030,.026,.008],SV,'Chest',6)]
    return both(wing)
def voron(H,body,n):
    """Ворон: воронье перо, латунь и янтарный огонь"""
    NV,NV2,SH,GO,AM,AM2=0x26304E,0x161C30,0x5A7AC0,0xE8A83A,0xFFB43A,0xFFE9A8
    if n==1: return both(lambda s,sd:[plate(H,s,sd,NV,GO,.130,(.246,1.482),34),crystal(H,V(s*.300,1.520,.095),V(s*.7,.5,.9),.060,.032,AM,'Shoulder'+sd,6)]+[feather(H,V(s*(.275+.012*k),1.520-.022*k,.070-.060*k),(s*.95,.52-.24*k,-.12-.22*k),(-s*.4,1,.1),.215-.022*k,.040-.003*k,(NV2,SH,GO),'Shoulder'+sd,seg=4,tip=.06,bend=.20,prof=[.5,1,1,.7,.06]) for k in range(4)])
    if n==2:
        g,z,x,b=hand('.R');y=V(0,1,0);p=lambda a,h=0,w=0:g+x*a+z*h+y*w
        o=[blade(H,p(.80,.046),x,z,.34,.026,.010,0xC8D0E0,0xF4F8FF,b,tip=.55),rod(H,[p(.785,.060),p(.815,.060)],[.040,.040],GO,b,10,crease=26)]
        for a in(.23,.42,.60): o.append(gl(rod(H,[p(a-.011,.074),p(a,.074),p(a+.011,.074)],[.030,.0365,.030],AM,b,9)))
        o+=[feather(H,p(.13-.05*k,.060-.012*k,w*.030),x*-1+z*(.42-.16*k)+y*w*.38,z,.20-.02*k,.032,(NV2,SH,GO),b,seg=4,tip=.05,bend=.10*1,prof=[.5,1,1,.7,.05]) for w in(-1,1) for k in range(2)]
        return o+[crystal(H,p(-.20,.024),z,.055,.030,AM,b,6),flame(H,p(.885,.086),x*1+z*.35,.13,.030,b,(0xFF7A1E,AM,AM2),z,.10)]
    if n==3: return onto([disk((0,.02),.092,GO,.016,18,0,.066),disk((0,.02),.052,AM,.022,14,1)]+[leafy(L,w,c,(s*.062,.02+dy),-s*a,0,.020) for s in(-1,1) for a,L,w,dy,c in((62,.165,.024,.045,GO),(88,.180,.024,.012,0xF6E7C2),(114,.150,.022,-.020,GO))]+[leafy(L,.022,GO if a else 0xF6E7C2,(0,-.060),180+a,0,.020) for a,L in((-24,.13),(0,.17),(24,.13))],body,H,.86)
    if n==4:
        c=V(0,1.845,-.130)
        return fan(7,18,162,lambda i,u,d:feather(H,c+V(d[0]*.075,d[1]*.050,-.004*abs(i-3)),d+V(0,.12,-.34),(0,.25,1),.40-.045*abs(i-3),.056-.003*abs(i-3),(NV2,NV,SH,GO) if i%2 else (NV2,0x9A6A20,GO,AM2),'Head',seg=6,tip=.04,bend=-.12,prof=[.35,.8,1.05,1,.65,.04]))+fan(7,18,162,lambda i,u,d:glow(rock(H,c+V(d[0]*(.30-.03*abs(i-3)),d[1]*(.30-.03*abs(i-3))+.036,-.075),(.021,.021,.014),AM,'Head',2,j=.03,sub=1)))+[crystal(H,V(0,1.850,.150),V(0,1,.5),.075,.034,AM,'Head',6)]
    def wing(s,sd):
        o=[feather(H,V(s*(.06+.013*i),1.45-.030*i,-.222-.006*i),(s*np.cos(a),np.sin(a),-.26),(-s*np.sin(a)*.3,np.cos(a)*.3,-1),L,.098-.006*i,[NV2,NV,SH,AM],'Chest',seg=5,tip=.03,bend=-.16,prof=[.3,.8,1.1,1,.6,.03],em=[0,.05,.15,.45,.95]) for i,(a,L) in enumerate(((1.20,.92),(.92,1.02),(.64,1.00),(.36,.90),(.08,.76),(-.22,.60)))]
        o+=[feather(H,V(s*(.07+.012*i),1.44-.030*i,-.252-.006*i),(s*np.cos(a),np.sin(a),-.30),(-s*np.sin(a)*.3,np.cos(a)*.3,-1),L,.058-.004*i,[NV2,0x9A6A20,GO,AM2],'Chest',seg=4,tip=.03,bend=-.16,prof=[.4,1,1.05,.7,.03],em=[.1,.25,.5,.9]) for i,(a,L) in enumerate(((1.06,.46),(.78,.54),(.48,.50),(.16,.42)))]
        return o+[rod(H,[V(s*.02,1.47,-.215),V(s*.11,1.47,-.235),V(s*.15,1.32,-.24)],[.032,.028,.008],GO,'Chest',6)]
    return both(wing)
def bone_to(m,H,b): m.w[:]=0;m.w[:,H.i(b)]=1;return m
# ---------- сборка ----------
def base(h):
    import hero_defs as HD_;H,Sr=load();H=HD_.held(H,('.R','.L')) if h=='vikhr' else H;F=raven if h=='voron' else MH if h in('iskra','lisa','veresk','grom','klyk','sever') else DE if h in('yara','vikhr') else FI if h in('zola','bulat') else DD;m,s=getattr(F,h)(H,Sr);m=M.join([m]+HERO.HAT);HERO.HAT.clear();HERO.UNDER.clear();return H,headscale(H,m),s
def piece(H,body,h,n):
    m=globals()[h](H,body,n);m=M.join(flatl([m]));b=where(h,n)
    if b=='Head': c=np.array((0,1.55,.01));m.v=c+(m.v-c)*1.16        # головы у героев крупнее, см. headscale
    m.w=weights(H,body,m.v,b);return m
def weights(H,body,v,b):
    w=np.zeros((len(v),len(H.names)))
    if b=='':
        from scipy.spatial import cKDTree
        return body.w[cKDTree(body.v).query(v)[1]]
    if b.endswith('*'): w[v[:,0]>0,H.i(b[:-1]+'L')]=1;w[v[:,0]<=0,H.i(b[:-1]+'R')]=1
    else: w[:,H.i(b)]=1
    return w
def job(h):
    H,body,_=base(h);o=[]
    for n in range(1,6): m=PL.look(piece(H,body,h,n),H,h,'star');s=St();s.mesh(m,.35);o.append(s.save(f'star_{h}_{n}')[1:])
    return h,o
def look(a):
    h,T=a;H,body,s=base(h);parts=[body];o=[]
    for n in range(1,6): parts.append(PL.look(piece(H,body,h,n),H,h,'star'));o.append(write_model(f'{T}/{h}{n}.bytes',H,M.join(parts),'human',2.0,s)) if n in(1,3,5) else None
    return h
if __name__=='__main__':
    import shutil
    A=sys.argv[1:]
    if A[:1]==['look']:
        T=A[1];os.makedirs(T,exist_ok=True);shutil.copy(f'{OUT}/human.anim.bytes',T)
        with ProcessPoolExecutor(4) as ex: print(list(ex.map(look,[(h,T) for h in A[2:] or HEROES])))
    else:
        with ProcessPoolExecutor(4) as ex:
            for r in ex.map(job,A or HEROES): print(r)
