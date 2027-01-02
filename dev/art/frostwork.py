"""Роспись льда Севера: чистые грани вместо мутных пятен, как на портрете. По меткам льда (альфа): 176-181 обруч венца, 145-152 кристаллы венца, остальное — кристаллы плеч и кольцо на бороде."""
import numpy as np
def hexc(h): return np.array([(h>>16)&255,(h>>8)&255,h&255])/255.
def sm(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t): t=np.asarray(t,float)[:,None];return a*(1-t)+b*t
def dot(*k):
    """случайное число 0..1 от целых номеров: у каждой грани свой тон"""
    s=sum(np.asarray(v,float)*m for v,m in zip(k,(12.9898,78.233,37.719)));return np.modf(np.abs(np.sin(s)*43758.5453))[0]
DEEP,MID,PALE,SNOW=(hexc(v) for v in(0x2A98D6,0x62BCEA,0xA2DAF8,0xE2F6FF))
def tone(t): t=np.clip(t,0,1)[:,None]*3;return np.where(t<1,DEEP+(MID-DEEP)*t,np.where(t<2,MID+(PALE-MID)*(t-1),PALE+(SNOW-PALE)*(t-2)))
def band(q,n,w=.030):
    """обруч: косые плоские грани, как у колотого льда, между ними тонкие белые рёбра, к верхнему и нижнему краю светлее"""
    a=np.arctan2(q[:,0],q[:,2]);dip=.0190*np.exp(-(np.abs(a)/.30)**1.3);v=np.clip((q[:,1]-(1.7960-dip-.0245))/.049,0,1);u=a*.140/w+.35;i=np.floor(u);x=u-i;c=.30+.40*dot(i,3);s=np.where(np.mod(i,2)>0,v,1-v);k=x-c-(s-.5)*.62;e=np.minimum(np.abs(k),np.minimum(x,1-x)*1.3)
    t=.30+.34*dot(i,k>0,7)+.20*np.abs(v-.5)*2+.16*(s-.5);return mix(tone(t),np.tile(SNOW,(len(q),1)),.85*sm(.055,.018,e))
def crystal(q,n,bulge,y0,y1):
    """кристалл: у каждой грани свой тон, у основания глубже, остриё почти белое, внутри тонкие светлые жилы вдоль роста, рёбра белые"""
    az=np.degrees(np.arctan2(n[:,0],n[:,2]));i=np.floor(az/30.+.5);h=np.clip((q[:,1]-y0)/(y1-y0),0,1);t=.16+.40*dot(i,1,2)+.46*h**1.2+.10*n[:,1];c=tone(t)
    a=q[:,0]*310+q[:,2]*190+q[:,1]*22+1.7*np.sin(q[:,1]*70+i);b=q[:,0]*120-q[:,2]*260+q[:,1]*35+1.2*np.sin(q[:,1]*47+2*i);vein=sm(.965,.995,np.sin(a*.5))+.7*sm(.97,.995,np.sin(b*.5+2));return mix(c,np.tile(SNOW,(len(q),1)),np.clip(.42*vein+.80*sm(.30,.52,bulge),0,.9))
def paint(q,y,n,al,bulge):
    """q — точки в осях головы, y — высота, al — метка, bulge — насколько выпукло место"""
    hi=q[:,1]>1.70;c=np.where(hi[:,None],crystal(q,n,bulge,1.765,1.96),crystal(q,n,bulge,1.46,1.60));r=~hi&(y<1.445);c[r]=mix(np.tile(MID,(len(q),1)),np.tile(SNOW,(len(q),1)),np.clip(.25+.55*dot(np.floor(np.degrees(np.arctan2(n[:,0],n[:,2]))/24),5)+.3*n[:,1],0,1))[r];b=hi&(al>=174)&(al<=183);c[b]=band(q,n)[b];e=hi&(al>=164)&(al<174);c[e]=mix(np.tile(PALE,(len(q),1)),np.tile(SNOW,(len(q),1)),sm(-.4,.7,n[:,1]))[e];return c

ABYSS,LAKE,SKY,RIME=(hexc(v) for v in(0x1360A4,0x2FA4EA,0x98E2FF,0xF6FDFF))
def boss(p,n,bulge,rel,ice,tones=None,inner=.14):
    """лёд босса: крупные грани с сильной разницей тонов; p — точки в метрах фигуры (x зеркальный), n — нормаль, rel — место в куске, ice — оси кристаллов из colossi.frost: a — основание, b — остриё, r — толщина; tones — четыре цвета от глубины к свету (cragwork.py красит так янтарь)"""
    deep,mid_,pale_,snow=tones or(ABYSS,LAKE,SKY,RIME)
    N=n/np.maximum(np.linalg.norm(n,axis=1),1e-6)[:,None];q=p*[-1,1,1];M=N*[-1,1,1];A,B,R=ice['a'],ice['b'],ice['r'];L=np.linalg.norm(B-A,axis=1);D=(B-A)/L[:,None];best=np.full(len(q),9.);who=np.zeros(len(q),int);u=np.zeros(len(q))
    for i in range(len(A)):          # ближайший кристалл и место на нём: 0 — основание, 1 — остриё
        t=np.clip(((q-A[i])@D[i])/L[i],0,1);d=np.linalg.norm(q-A[i]-t[:,None]*D[i]*L[i],axis=1)/R[i];w=d<best;best[w]=d[w];who[w]=i;u[w]=t[w]
    far=best>1.7;az=np.arctan2(N[:,0],N[:,2]);g=sm(.10,.90,.5+.5*np.sin(az*3.3+4.1*N[:,1]+.9));x=np.cross(D,[.13,.21,1.]);x/=np.linalg.norm(x,axis=1)[:,None];y=np.cross(D,x);an=np.degrees(np.arctan2((M*y[who]).sum(1),(M*x[who]).sum(1)));Z=np.exp(1j*np.radians(an*6));off=np.degrees(np.angle(np.array([Z[who==i].sum() if (who==i).any() else 1. for i in range(len(A))])))/6;an=an-off[who];face=np.round(an/60.);tip=(M*D[who]).sum(1)>.16
    tone_=.10+.34*np.mod(face,2)+.26*dot(who,np.mod(face,6),3)+.44*u**2.6+np.where(tip,.14+.30*dot(who,np.mod(face,6),8),0);tone_=np.where(far,.10+.50*g+.30*np.clip(rel[:,1],0,1)**1.3,tone_)
    s=np.where(far,p[:,1],u*L[who]);a=an*.16+5*who+1.6*np.sin(s*21+who);b=an*.11+3*who+1.3*np.sin(s*15+2*who);vein=sm(.93,.99,np.sin(a))+.6*sm(.94,.99,np.sin(b*1.7+2));mist=.5+.5*np.sin(s*23+2.2*np.sin(an*.05+who)+2.*np.sin(p[:,2]*15));glow=np.where(far,0,sm(.34 if tones is None else .62,.06,u))          # у корня лёд светится изнутри
    t=np.clip(tone_+.10*mist+inner*glow,0,1)[:,None]*3;c=np.where(t<1,deep+(mid_-deep)*t,np.where(t<2,mid_+(pale_-mid_)*(t-1),pale_+(snow-pale_)*(t-2)));return mix(c,np.tile(snow,(len(p),1)),np.clip(.26*vein+.85*sm(.22,.46,bulge),0,.92))
