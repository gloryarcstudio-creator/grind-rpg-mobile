"""Языки пламени сеткой, как на портретах: капля с изогнутым кончиком, по краям рыжая, в середине жёлтая, внутри светлое ядро. Лепка формулой давала рваные края и ровный жёлтый цвет."""
from sculpt import *
unit=lambda a:np.asarray(a,float)/max(np.linalg.norm(a),1e-9)
PROF=((0,.04,.10,.19,.30,.42,.55,.70,.85,1.),(.0,.52,.86,1.,.93,.71,.47,.27,.12,.0))
FLOW=((0,.10,.22,.36,.50,.64,.78,.90,1.),(.0,.30,.66,.94,1.,.80,.48,.20,.0))          # язычок на пряди: у корня сходит на нет, чтобы не было видно, где он начался
MID=(0xFFF3BE,0xFFE486,0xFFC244,0xFB9226,0xF2661A,0xE04414);EDGE=(0xFF9C2A,0xF9791C,0xEE5616,0xDA3A12,0xC42C10)
def ramp(c,t): q=np.clip(t,0,1)*(len(c)-1);j=min(int(q),len(c)-2);return hexc(c[j])+(hexc(c[j+1])-hexc(c[j]))*(q-j)
def tongue(r,c,h,w,n,up=(0,1,0),s=1,curl=.20,lean=0.,mid=MID,edge=EDGE,deep=.46,rings=13,k=12,bone='Head',em=.80,prof=PROF):
    """c — корень, h и w — рост и полуширина, n — куда смотрит пламя, s — в какую сторону загнут кончик"""
    c=np.asarray(c,float);up=unit(up);n=unit(np.asarray(n,float)-up*(up@np.asarray(n,float)));e=np.cross(up,n);V_=[];C=[]
    for t in np.linspace(0,1,rings):
        g=w*np.interp(t,*prof);x=-s*h*curl*np.sin(2*np.pi*t*.92)*(.25+.5*t)          # изгиб буквой S, кончик завёрнут обратно
        o=c+up*h*t+e*x+n*(h*lean*t)
        for a in np.arange(k)*2*np.pi/k: V_.append(o+e*np.cos(a)*g+n*np.sin(a)*g*deep);q=abs(np.cos(a))**2.2;C.append(ramp(mid,t)*(1-q)+ramp(edge,t)*q)
    V_=np.array(V_);C=np.clip(np.array(C),0,1);f=[]
    for i in range(rings-1):
        for j in range(k): a=i*k+j;b=i*k+(j+1)%k;f+=[[a,b,b+k],[a,b+k,a+k]]
    f=np.array(f);z=np.cross(V_[f[:,1]]-V_[f[:,0]],V_[f[:,2]]-V_[f[:,0]]);ok=np.linalg.norm(z,axis=1)>1e-10;f=f[ok];z=z[ok];m=V_.reshape(rings,k,3).mean(1)[f[:,0]//k]
    if (z*(V_[f].mean(1)-m)).sum()<0: f=f[:,::-1]
    return M(V_,f,C[f].mean(1),wrow(r,len(V_),bone) if isinstance(bone,str) else np.tile(bone,(len(V_),1)),np.full(len(f),em),80,None,C[f])
def flame(r,c,h,w,n,s=1,up=(0,1,0),bone='Head',em=.80,lean=0.):
    """огонь как на портрете: круглое тело внизу, кончик загнут, сбоку язычки поменьше, середина у корня светлая (цветом, без отдельной сетки: у неё был виден край)"""
    c=np.asarray(c,float);up=unit(up);n=unit(np.asarray(n,float)-up*(up@np.asarray(n,float)));e=np.cross(up,n);k=dict(bone=bone,em=em,lean=lean)
    return [tongue(r,c,h,w,n,up,s,.36,rings=18,k=16,**k),tongue(r,c+e*w*.50*s+n*w*.10+up*h*.07,h*.56,w*.52,n,up,-s,.34,rings=11,k=10,**k),tongue(r,c-e*w*.46*s-n*w*.10+up*h*.05,h*.66,w*.50,n,up,s,.30,rings=11,k=10,**k)]
def crown(r):
    """огни венца Золы: над каждым зубцом свой"""
    o=[]
    for j,(q,h,w) in enumerate(((.0,.235,.0370),(-.62,.165,.0285),(.62,.175,.0290),(-1.20,.150,.0270),(1.22,.140,.0262),(-1.86,.120,.0270),(1.88,.126,.0270),(-2.62,.110,.0260),(2.64,.114,.0260))): o+=flame(r,(np.sin(q)*.1335,1.790,np.cos(q)*.1415-.004),h,w,(np.sin(q),0,np.cos(q)),(1,-1,1,1,-1,-1,1,1,-1)[j],lean=.06)
    return o
FALL=dict(prof=FLOW,mid=(0xEE9A5A,0xF4722A,0xFFB238,0xFFC850,0xFA8A28),edge=(0xE88848,0xD84A1C,0xE4501A,0xE0481A,0xC42E10))
def ends(r):
    """концы прядей у лица горят: язычки стекают вниз по волосам и завиваются на концах, как на портрете"""
    o=[]
    for s in(-1,1):
        n=(s*.30,0,1)
        for x,y,z,h,w,q,ln in ((.095,1.510,.120,.225,.0125,1,.20),(.084,1.470,.140,.140,.0085,-1,.14),(.109,1.465,.134,.175,.0095,1,.13),(.101,1.430,.146,.120,.0075,-1,.16)):
            o.append(tongue(r,(s*x,y,z),h,w,n,(0,-1,0),-s*q,.17,ln,deep=.62,rings=16,**FALL))
        for x,y,z,h,w,q in ((.120,1.430,.062,.150,.0160,1),): o.append(tongue(r,(s*x,y,z),h,w,(s,0,.4),(0,-1,0),s*q,.16,.06,deep=.4,**FALL))
    return o
