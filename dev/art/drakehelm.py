"""Булат: голова дракона, как на портрете. Череп, пасть и рога отлиты формулой (forge.cast), поверх уложена чешуя: каждая чешуйка отдельная пластина, острым концом назад.
helm(H) отдаёт готовую вещь, её зовёт fire.py. Посмотреть отдельно: python drakehelm.py ПАПКА (env/crown_dragon)."""
import numpy as np,forge,crowns as C
from sculpt import solid,hexc
from kiln import *
from armory import VOID
K,Y0,P_,low=C.K,C.Y0,C.P_,C.low
DARK,RED_,EDGE=0x560E12,0x8E1816,0xB8331F
def scene(m):
    m.update(red=Mat(cloudy(0xA02018,0x5E1018,4),shine=.5,edge=.35,rise=lambda p:.010*fbm(p[0]*9,p[1]*9,p[2]*9)),jaw=Mat(cloudy(0x4A3436,0x20161A,4),shine=.6,metal=False,edge=.8,rise=lambda p:.014*fbm(p[0]*7,p[1]*7,p[2]*7)),void=VOID,hot=C.bright(lambda p:mix(rgb(0x1A0A0C),rgb(0xD0501C),sm(.42,.10,p[2])[:,None]),.45),
        eye=C.bright(lambda p:mix(rgb(0xFF7A10),rgb(0xFFF7B0),sm(.105,.020,np.hypot(abs(p[0])-.275,(p[1]-.190)*1.7))[:,None]),1.),bone=BONE,gold=GOLD,
        horn=C.hornmat(0x2A1C1A,0x7E5C3C,0xE2CCA0,lambda p:p[1]-abs(p[0])*.2,.40,1.85),spike=C.hornmat(0x1C1620,0x3A2C34,0xEAD8B4,lambda p:abs(p[0])*1.0-p[2]*.8,.62,1.22),crest=C.hornmat(0x1C1620,0x54404A,0xE6D2AC,lambda p:p[1],.72,1.10),nose=C.hornmat(0x2A2024,0xA88C66,0xF0E2C0,lambda p:p[1],.17,.40))
    T=[(.014,.246,.021,.0112),(.032,.232,.032,.0146),(.046,.202,.021,.0120),(.057,.170,.027,.0128),(.066,.138,.018,.0104),(.073,.108,.014,.0088)]
    P=[(.088,1.850,-.012),(.158,1.915,-.050),(.212,2.004,-.108),(.216,2.105,-.158),(.176,2.200,-.170)];Rh=[.057,.053,.043,.027,.002]
    from scipy.interpolate import PchipInterpolator as Pc
    t=np.linspace(0,1,41);Hc=np.stack([Pc(np.linspace(0,1,5),np.array(P)[:,k])(t) for k in range(3)],1);Hr=np.interp(t,np.linspace(0,1,5),Rh)
    def s(i):
        E_,R_=i.egg,i.rod
        hd=blend(E_((0,1.778,-.045),(.118,.112,.148)),E_((.074,1.735,.010),(.054,.060,.094),True),.10)
        sn=blend(rod((i.p[0],i.p[1]*1.16-.02,i.p[2]),P_((0,1.768,.09)),P_((0,1.748,.210)),.076/K,.046/K),E_((0,1.750,.226),(.055,.030,.036)),.05);sn=blend(sn,E_((.034,1.768,.234),(.021,.018,.026),True),.03)
        hd=blend(hd,sn,.09);hd=blend(hd,R_((0,1.806,.190),(0,1.878,.040),.014,.030),.05)
        hd=blend(hd,E_((0,1.826,.062),(.082,.050,.096)),.07)                                   # лоб
        # надбровье нависает над глазом: от переносицы к рогам
        hd=blend(hd,low(R_((.018,1.792,.190),(.060,1.808,.156),.015,.022,True),R_((.060,1.808,.156),(.120,1.836,.040),.022,.020,True)),.050)
        hd=blend(hd,R_((.050,1.752,.196),(.104,1.752,.070),.014,.026,True),.04)                       # скула
        hd=cut(hd,low(E_((.036,1.766,.262),(.0105,.0085,.020),True),E_((.075,1.784,.152),(.041,.023,.048),True)));hd=cut(hd,low(E_((0,1.690,.190),(.096,.032,.125)),E_((0,1.640,.10),(.13,.050,.17))))
        jw=blend(rod((i.p[0]*.92,i.p[1]*1.32+.106,i.p[2]),P_((0,1.658,.04)),P_((0,1.640,.198)),.068/K,.034/K),E_((.086,1.694,.010),(.034,.060,.066),True),.04);jw=blend(jw,R_((0,1.604,.070),(0,1.613,.206),.008,.012),.030);jw=blend(jw,R_((.046,1.652,.196),(.082,1.664,.060),.010,.014,True),.025);jw=cut(jw,E_((0,1.704,.165),(.056,.044,.102)))
        pl=np.maximum(E_((.086,1.690,.016),(.028,.050,.060),True),-E_((.078,1.690,.016),(.024,.044,.054),True)) ;nk=E_((0,1.675,-.055),(.116,.100,.100))
        tt=low(*[i.thorn((a,1.720+np.interp(b,[.10,.17,.21,.25],[.012,.010,.011,.014]),b),(a*1.05,1.720-l,b+.006),r,True) for a,b,l,r in T],*[i.thorn((a*.84,1.650,b-.004),(a*.90,1.658+l,b),r*.96,True) for a,b,l,r in((.022,.220,.030,.0122),(.042,.196,.024,.0112),(.054,.160,.021,.0102),(.062,.126,.016,.0088))])
        h=i.horn(P,Rh,12,True)+.0011/K*np.sin((i.y-abs(i.x)*.4)*190)*sm(1.93,1.99,i.y)*sm(2.17,2.08,i.y);rg=[]
        for k in(4,8,13): c=Hc[k];d=Hc[k+1]-Hc[k-1];d/=np.linalg.norm(d);v=[abs(i.x)-c[0],i.y-c[1],i.z-c[2]];l=v[0]*d[0]+v[1]*d[1]+v[2]*d[2];q=np.sqrt(np.maximum(v[0]**2+v[1]**2+v[2]**2-l*l,0))-Hr[k];rg.append((np.sqrt(np.maximum(abs(q)-.003,0)**2+np.maximum(abs(l)-(.007 if k!=8 else .004),0)**2)-.0035)/K*.9)
        sp=low(*[i.horn([(.106,y,z),(.106+L*.66,y+.008-.012*k,z-L*.42),(.106+L*1.02,y+.050-.034*k,z-L*1.12)],[r,r*.74,.0016],6,True) for k,(y,z,L,r) in enumerate(((1.812,-.055,.120,.026),(1.750,-.050,.108,.024),(1.690,-.045,.086,.020)))])
        cr=low(*[i.thorn((0,1.900-.085*u*u*1.25,.070-.245*u),(0,1.985-.012*u-.085*u*u*1.25,.012-.270*u),.026-.006*u) for u in np.linspace(0,1,6)],*[i.thorn((.040,1.892-.085*u*u*1.25,.040-.22*u),(.058,1.946-.012*u-.085*u*u*1.25,-.012-.250*u),.017,True) for u in(.08,.36,.64)])
        nh=i.horn([(0,1.772,.208),(0,1.812,.236),(0,1.868,.230)],[.025,.016,.0012],6);ch=low(i.horn([(0,1.630,.192),(0,1.590,.210),(0,1.550,.204)],[.021,.014,.0012],6),*[i.horn([(a,1.640,b),(a+.016,1.614,b-.004),(a+.026,1.588,b-.014)],[.0130,.0090,.0010],6,True) for a,b in((.040,.160),(.050,.118))] if 0 else [9*np.ones_like(i.x)])
        return [(hd,'red'),(jw,'jaw'),(pl,'jaw'),(nk,'jaw'),(E_((0,1.690,.075),(.062,.022,.085)),'hot'),(tt,'bone'),(ch,'bone'),(nh,'nose'),(h,'horn'),(sp,'spike'),(cr,'crest'),(low(*rg),'gold')]
    return s
def plate(rng,p,n,d,w,l,lift,c,ridge=.07):
    """чешуйка: щиток с ребром, корень утоплен, острый конец приподнят. Точки и цвет по точкам"""
    s=np.cross(n,d);b=p-d*l*.42-n*.003;L=p-s*w*.5-n*.002;R=p+s*w*.5-n*.002;m=p+n*w*ridge-d*l*.05;l2=p-s*w*.40+d*l*.26+n*lift*.35;r2=p+s*w*.40+d*l*.26+n*lift*.35;t=p+d*l*.62+n*lift
    v=[b,L,R,m,l2,r2,t,l2-n*(lift*.35+.004),r2-n*(lift*.35+.004),t-n*(lift+.003)-d*l*.12];f=[(0,3,1),(0,2,3),(1,3,4),(3,2,5),(4,3,6),(3,5,6),(4,6,7),(7,6,9),(6,5,8),(6,8,9)];D,B,E=[hexc(x) for x in c];k=rng.uniform(.86,1.12)
    return v,f,np.array([D,mix_(D,B,.45),mix_(D,B,.45),mix_(B,E,.35),mix_(B,E,.25),mix_(B,E,.25),E,D*.7,D*.7,D*.7])*k
mix_=lambda a,b,t:a*(1-t)+b*t
def lay(H,ps,rng,cols):
    V_=[];F_=[];C_=[];k=0
    for p,n,d,w,l,h in ps: v,f,c=plate(rng,p,n,d,w,l,h,cols(p));V_+=v;F_+=[tuple(a+k for a in t[::-1]) for t in f];C_.append(c);k+=len(v)
    v=np.array(V_);f=np.array(F_);c=np.concatenate(C_);a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ref=np.repeat(np.array([x[1] for x in ps]),10,0)
    m=solid(H,v,f,0xFFFFFF,'Head',0,52);cc=np.clip(c[m.f if len(m.f)==len(f) else f],0,1);m.cc=cc;m.fc=cc.mean(1);return m
def scales(H,b,seed=5):
    """чешуя по красной шкуре: мелкая на морде, крупная на темени и щеках, вокруг глаз и ноздрей чисто"""
    rng=np.random.default_rng(seed);v,f=b.v,b.f;c=b.fc;t=v[f];q=t.mean(1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);A=np.linalg.norm(n,axis=1);n/=np.maximum(A,1e-12)[:,None]
    ok=(c[:,0]>2.1*c[:,1])&(c[:,0]>.16)&(c[:,2]<c[:,0]*.7)&(b.em.reshape(len(f),-1).max(1)<.05)&(q[:,1]>1.700)
    i=rng.choice(np.nonzero(ok)[0],16000,p=A[ok]/A[ok].sum());u=rng.random((16000,2));u=np.where(u.sum(1,keepdims=True)>1,1-u,u);P=t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:];N=n[i];o=[]
    size=lambda p:np.interp(p[2],[-.12,.02,.09,.15,.18],[.046,.040,.031,.022,.018])
    eye=lambda p:np.hypot((abs(p[0])-.074)/.036,np.hypot((p[1]-1.782)/.021,(p[2]-.140)/.050));nos=lambda p:np.linalg.norm([abs(p[0])-.036,p[1]-1.766,p[2]-.258])
    # надбровье и лоб: ровные ряды вдоль гребня, как черепица, а не россыпь
    A_=np.array([(.018,1.792,.190),(.060,1.808,.156),(.120,1.836,.040)]);L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A_,axis=0),axis=1))];ln=lambda t:np.array([np.interp(t*L_[-1],L_,A_[:,k]) for k in range(3)])
    def row(sd,phi,off,n,rad,w,l,lift):
        for k in range(n):
            t=.10+(k+off)*.90/n;q=ln(t);a=ln(min(t+.06,1.05))-ln(t-.06);a/=np.linalg.norm(a);up=np.array([-.25,1,.15]);up-=a*(up@a);up/=np.linalg.norm(up);sde=np.cross(a,up);sde*=np.sign(sde[0]);e=up*np.cos(phi)+sde*np.sin(phi);g=.62+.50*t;S_=np.array([sd,1,1]);o.append(((q+e*rad*(.80+.25*t))*S_,e*S_,a*S_,w*g,l*g,lift*g))
    for sd in(-1,1):
        for phi,off,n in((1.55,.35,8),): row(sd,phi,off,n,.0205,.028,.042,.0060)      # кромка брови: острые чешуи наружу, дальше россыпь
    def near(p):
        q=np.array([abs(p[0]),p[1],p[2]])
        for a,b in zip(A_[:-1],A_[1:]):
            t=np.clip((q-a)@(b-a)/((b-a)@(b-a)),0,1)
            if np.linalg.norm(q-a-(b-a)*t)<.0235 and (q-a)@np.array([.75,-.66,0])>.008: return True
        return False
    for p,m in zip(P,N):
        if near(p): continue
        s=size(p)
        if eye(p)<1. or nos(p)<.017 or m[1]<-.55 or(p[1]<1.735 and p[2]>.10) or p[2]>.168+.012*np.sin(p[0]*90) : continue
        if any(((p-a[0])**2).sum()<(s*.67)**2 for a in o): continue
        g=np.array([np.sign(p[0])*(.25+.5*(abs(p[0])>.05)),.16+.25*(p[2]<.02),-1.]);d=g-m*(g@m);d/=np.linalg.norm(d)+1e-9;o.append((p,m,d,s*rng.uniform(.96,1.14),s*rng.uniform(1.25,1.5),s*rng.uniform(.05,.085)))
    big=[]
    for sd in(-1,1):          # шипастые пластины: бровь и бахрома на щеке
        for a,l,w,dr in(((.116,1.808,.070),.054,.036,(1,.10,-.9)),((.120,1.776,.050),.060,.040,(1,-.05,-.9)),((.120,1.742,.040),.060,.040,(1,-.20,-.9)),((.112,1.712,.034),.052,.036,(1,-.40,-.8)),((.128,1.792,.000),.066,.044,(1,.12,-.8)),((.128,1.752,-.006),.066,.044,(1,-.05,-.8)),((.120,1.716,-.010),.058,.040,(1,-.30,-.8))):
            d=np.array(dr,float)*(sd,1,1);d/=np.linalg.norm(d);p=np.array(a)*(sd,1,1);m=np.array([sd*.8,.45,.35]);m-=d*(m@d);m/=np.linalg.norm(m);big.append((p+d*l*.2,m,d,w,l,.004))
    pal=lambda p:(DARK,RED_ if p[2]>-.02 else 0x98201A,EDGE)
    return [lay(H,o,rng,pal),lay(H,big,rng,lambda p:(0x4A0C10,0x941A15,0xBC3420))],len(o)
def extras(H):
    """глаза (гладкие, горят целиком) и воронёная броня на челюсти с заклёпками"""
    import trimesh;o=[];ico=trimesh.creation.icosphere(subdivisions=2)
    for sd in(-1,1):
        ax=np.array([.66*sd,.29,-.70]);ax/=np.linalg.norm(ax);n=np.array([.62*sd,.10,.62]);n-=ax*(n@ax);n/=np.linalg.norm(n);u=np.cross(n,ax);v=ico.vertices;w=v*[.031,.0165,.018];w[:,1]*=np.where(v[:,1]*u[1]>0,.50,1.);p=np.array([.0745*sd,1.783,.124])+w[:,:1]*ax+w[:,1:2]*u+w[:,2:]*n
        t=np.hypot(v[:,0]*.8,v[:,1]*1.0)[:,None];t=np.clip((t-.18)/.62,0,1);c=np.clip(hexc(0xFFF9C8)*(1-t)**1.5+hexc(0xFFB41C)*(1-(1-t)**1.5)*(1-t**3)+hexc(0xFF5A08)*(1-(1-t)**1.5)*t**3,0,1);m=solid(H,p,ico.faces,0xFFFFFF,'Head',EYE_EM,60);m.cc=c[m.f if len(m.f)==len(ico.faces) else ico.faces];m.fc=m.cc.mean(1);o.append(m)
        Z=[(-.034,1.716),(.004,1.728),(.040,1.722),(.066,1.698),(.092,1.682),(.142,1.670),(.156,1.652),(.140,1.634),(.080,1.620),(.020,1.612),(-.040,1.636)];X=lambda z,y:np.interp(z,[-.05,.03,.10,.20,.22],[.116,.134,.112,.078,.060])-.25*max(0,1.645-y)
        q=np.array([(X(z,y)*sd,y,z) for z,y in Z]);c=q.mean(0);out=np.array([sd*.95,-.05,.30]);k=len(q);inn=c+(q-c)*[1,.84,.92]+out*.0065;v=np.vstack([q-out*.012,q+out*.003,inn,[inn.mean(0)+out*.004]]);f=[]
        for a in range(k):
            b=(a+1)%k
            for r0 in(0,1): f+=[(r0*k+a,r0*k+b,(r0+1)*k+b),(r0*k+a,(r0+1)*k+b,(r0+1)*k+a)]
            f.append((2*k+a,2*k+b,3*k))
        f=np.array(f);t=v[f];g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);f=f if (g@out).sum()>0 else f[:,::-1]
        cc=[0x2A242E]*(2*k)+[0]*0;col=[]
        for a in range(k): col+=[0x16131A,0x16131A,0x5C5260,0x5C5260,0x2C2730]
        o.append(solid(H,v,f,col,'Head',5/255,24))
        for z,y in((.000,1.690),(.098,1.652)):
            s_=trimesh.creation.icosphere(subdivisions=1);o.append(solid(H,s_.vertices*[.0055,.0085,.0085]+[(X(z,y)+.012)*sd,y,z],s_.faces,0xC8A050,'Head',5/255,60))
    return o
EYE_EM=1.
def helm(H,tris=8600):
    m={};g=scene(m);b=forge.cast(H,'Head',lambda p:g(C.In(p)),m,(np.eye(3)*K,np.array([0,Y0,0])),P_((-.27,1.54,-.26)),P_((.27,2.22,.30)),tris,.0145,.03,up=(0,1,0));s,n=scales(H,b);helm.log=(len(b.f),n,sum(len(x.f) for x in s));return [b]+s+extras(H)
if __name__=='__main__':
    import sys,os,props,gear
    from make_heroes import hrig,human
    T=sys.argv[1];os.makedirs(T+'/env',exist_ok=True);props.OUT=T;H=hrig(human()[1]);print(gear.static(helm(H),'crown_dragon'),helm.log)
