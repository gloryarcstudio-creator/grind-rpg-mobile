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
