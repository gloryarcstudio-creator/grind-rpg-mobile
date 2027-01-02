"""Роспись Царя-скорпиона по его портрету: старое золото с гранями, трещинами и сбитыми кромками, кость с продольными штрихами, сливовый хитин с розовым отливом. Точки в метрах фигуры, x зеркален"""
import numpy as np
from scalework import hexc,sm,mix,ramp,SUN
PLUM=(0x120A16,0x2A1834,0x4A2E60,0x775492,0xB48CBE,0xE2C6DC);GOLD=(0x24120A,0x5E3714,0x9C6826,0xCC9640,0xEFC878,0xFFF0C4);IVORY=(0x54381F,0x94704A,0xC6A878,0xE4CFA4,0xF8ECD0)
def paint(p,nn,c0,col,k,al,bulge,K):
    L=nn@SUN;V=c0.max(1);S=(V-c0.min(1))/np.maximum(V,.01);R=np.array([[.82,.57,0],[-.57,.82,0],[0,0,1.]]);dab=K.fbm(p@R.T,(8,20,12),3);fine=K.fbm(p@R,(30,70,46),2);big=K.fbm(p,2.6,3);grain=K.noise(p,170.)-.5;lit=c0.mean(1)
    seam=np.abs(K.fbm(p+3.7,2.6,3));crack=sm(.014,.004,seam)*sm(.02,.12,K.fbm(p+9.,1.7,2));lip=sm(.034,.016,seam)*(1-crack)*sm(.02,.12,K.fbm(p+9.,1.7,2));mid=lambda f,a=.5: np.median(lit[f]) if f.any() else a
    gold=al==250
    G=np.random.default_rng(5).random(4096);own=G[(np.round(nn*3.2).astype(int)@np.array([1,57,911]))%4096]-.5;face=(p[:,2]>1.15)&(np.abs(p[:,0])<1.2)          # грань маски узнаём по направлению
    f=gold&(S>.42)          # золото: каждая грань своего тона, к свету желтее, кромки сбиты до белого
    if f.any(): v=.47+(.26+.16*face[f])*(L[f]-.25)+.20*own[f]*face[f]+.13*dab[f]+.07*fine[f]+.10*big[f]+.05*grain[f]+.9*(lit[f]-mid(f));v=v+.40*sm(.16,.50,bulge[f])-.22*sm(-.10,-.45,bulge[f])+.10*lip[f];col[f]=mix(ramp(v,GOLD),hexc(0x2A1408),.85*crack[f])
    f=gold&~(S>.42)         # светлые лучи короны
    if f.any(): v=.60+.22*(L[f]-.25)+.08*dab[f]+.08*fine[f]+.06*grain[f]+.7*(lit[f]-mid(f))+.25*sm(.16,.5,bulge[f]);col[f]=mix(ramp(v,(0x5A3A18,0x9A6E30,0xCDA052,0xE6C88C,0xFBEBC6)),hexc(0x3A2010),.8*crack[f])
    H=np.where(c0[:,2]>=V-1e-6,1,0);f=(al>=236)&~gold&(H==1)&(c0[:,0]>c0[:,1]*1.08)&(S>.15)          # хитин
    if f.any(): st=K.fbm(p[f],(26,7,15),3);v=.20+.72*V[f]+.15*dab[f]+.10*st+.06*big[f]+.04*grain[f]+.12*(L[f]-.2)+.24*sm(.14,.5,bulge[f])*(.6+.8*(st>.02));c=ramp(v,PLUM);col[f]=mix(c,c*[1.16,.92,.90],sm(-.05,.25,big[f]))
    f=(al>=236)&~gold&(c0[:,0]>=V-1e-6)&(c0[:,1]>c0[:,2])&(S<.62)&(V>.25)          # кость: рога, зубы, шипы
    if f.any(): st=K.fbm(p[f],(44,9,44),3);v=.06+.80*V[f]*(.94+.10*(S[f]<.3))+.15*st+.07*dab[f]+.05*grain[f]+.10*(L[f]-.25)+.12*sm(.16,.5,bulge[f])-.5*sm(.45,.62,S[f])*0;col[f]=mix(ramp(v,IVORY),hexc(0x5A3A20),.5*crack[f]*(p[f][:,1]>1.9))
    return col
