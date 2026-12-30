"""Волчье тело, вылепленное целиком: волк, белый волк и угольный пёс. Скелет и движения прежние, раньше на них была чужая гранёная модель.
Размеры записаны для волка в k=.43, остальные крупнее во столько же раз."""
from sculpt import *
from plush import sculpt
from maw import hinge
def body(s,k,main,light,dark,inner=0x8C7F80,tris=2000,ears=True,cast=False):
    """s — исходный скелет, k — рост. Возвращает кости, шкуру, глубину, до которой растёт шерсть, и место, где режется пасть.
    cast — голову, уши и низ ног отливает fauna.py, здесь только туловище, шея, бёдра и хвост"""
    from quads import scaled
    z=k/.43;r=hinge(scaled(s,k),True,Maw=('Head',V(0,.878,.945)*z));q=lambda *a:V(*a)*z;p=lambda n:r.pos[r.i(n)]
    E_=lambda c,R_,col,b,**o:ell(q(*c),q(*R_),col,b,**{**o,'k':o.get('k',.06)*z,**({'bias':o['bias']*z} if 'bias' in o else {})})
    C_=lambda a,b_,ra,rb,col,b,b2=None,**o:cone(q(*a) if len(a)==3 else a,q(*b_) if len(b_)==3 else b_,ra*z,rb*z,col,b,b2,**{**o,'k':o.get('k',.06)*z,**({'bias':o['bias']*z} if 'bias' in o else {})})
    ps=[E_((0,.800,-.200),(.158,.178,.235),main,'Back',k=.10),E_((0,.790,.090),(.142,.158,.270),main,'Torso',k=.12),E_((0,.770,.400),(.178,.232,.255),main,'Torso2',k=.12),E_((0,.915,.430),(.115,.105,.200),main,'Torso3',k=.09),
        C_((0,.820,.500),(0,.925,.800),.170,.122,main,'Neck1','Neck3',k=.10)]
    if cast: ps.append(E_((0,.950,.860),(.090,.080,.080),main,'Head',k=.06))
    else: ps+=[E_((0,.955,.895),(.122,.108,.140),main,'Head',k=.06),E_((0,.900,.905),(.112,.085,.115),light,'Head',k=.05,bias=-.002),
        C_((0,.920,.960),(0,.896,1.165),.082,.054,light,'Head',k=.045),C_((0,.955,.940),(0,.930,1.150),.058,.036,main,'Head',k=.03,bias=.008),C_((0,.866,.940),(0,.853,1.115),.064,.042,light,'Head',k=.025)]
    for sg,sd in((1,'.L'),(-1,'.R')):
        if not cast: ps+=[C_((sg*.050,.982,.990),(sg*.106,1.020,.925),.012,.019,light,'Head',k=.014,bias=.005),E_((sg*.092,.905,.900),(.050,.062,.075),light,'Head',k=.04),
             *([] if not ears else [C_((sg*.070,1.020,.862),(sg*.112,1.200,.836),.066,.006,dark,'Ear1'+sd,k=.022,flat=(1,1,.42)),C_((sg*.074,1.045,.884),(sg*.109,1.160,.856),.040,.005,inner,'Ear1'+sd,k=.004,flat=(1,1,.42),bias=.008)])]
        a,m,e=p('FrontUpperLeg'+sd),p('FrontLowerLeg'+sd),p('FF'+sd);w=V(sg*.006,0,0)*z
        ps.append(cone(a+V(-sg*.022,.06,-.02)*z,m+V(0,0,.012)*z,.098*z,.068*z,main,'FrontUpperLeg'+sd,k=.07*z))
        if not cast: ps.append(cone(m+V(0,0,.012)*z,e+V(0,.03,-.010)*z,.064*z,.042*z,light,'FrontLowerLeg'+sd,k=.03*z))
        b,u,l,f=p('BackLeg'+sd),p('BackUpperLeg'+sd),p('BackLowerLeg'+sd),p('FFB'+sd)
        h=V(sg*.147,.275,-.345)*z;ps.append(ell(b+V(-sg*.030,-.110,-.005)*z,V(.092,.180,.150)*z,main,'BackLeg'+sd,k=.09*z))
        if cast: ps.append(cone(V(sg*.140,.540,-.130)*z,V(sg*.146,.400,-.330)*z,.094*z,.060*z,main,'BackUpperLeg'+sd,k=.06*z));continue
        ps+=[cone(V(sg*.140,.520,-.135)*z,h,.098*z,.050*z,main,'BackUpperLeg'+sd,k=.06*z),cone(h,f+V(0,.02,-.01)*z,.050*z,.040*z,light,'BackLowerLeg'+sd,k=.03*z)]
        for c,bn in((e,'FF'+sd),(f,'FFB'+sd)):
            ps.append(ell(c+V(0,-.008,.026)*z,V(.054,.034,.070)*z,light,bn,k=.02*z))
            ps+=[ell(c+V(d,-.014,.080-.35*abs(d))*z,V(.020,.021,.028)*z,light,bn,k=.007*z) for d in(-.030,0,.030)]
    ps+=[C_((0,.830,-.330),(0,.840,-.620),.048,.080,main,'Tail1','Tail4',k=.06),E_((0,.835,-.720),(.082,.082,.170),main,'Tail4',k=.05),C_((0,.832,-.780),(0,.815,-1.000),.070,.010,main,'Tail6',k=.05)]
    m=sculpt(r,ps,.0215*z,tris);return r,m,.930*z,((.878*z,.945*z),-.055)
def snout(r,z,f=lambda p:p): return sculpt(r,[ell(f(V(0,.918,1.196)*z),V(.040,.029,.026)*z,0x17151A,'Head',k=.01),ell(f(V(0,.934,1.212)*z),V(.012,.006,.006)*z,0x5A5866,'Head',k=.002)],.009*z,90)
