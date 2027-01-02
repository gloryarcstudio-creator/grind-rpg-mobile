"""Роспись Морока по его портрету: сухая кость с трещинами и сбитыми кромками, тёмно-пурпурная ткань со складками, старое золото. Точки в метрах фигуры, x зеркален"""
import numpy as np
from scalework import hexc,sm,mix,ramp,SUN
import royalwork
BONE=(0x2E241C,0x6A5A48,0xA89880,0xD2C6AC,0xF0E8D4);EMBER=(0x041A0E,0x094022,0x107A3C,0x20AE56,0x5EE48A)
CLOTH=(0x080409,0x170822,0x2A103C,0x421D5A,0x6E4080);HORN=(0x120A08,0x2C1B14,0x523828,0x8A6C52,0xCDB594)
def paint(p,nn,c0,col,k,al,bulge,K,hsv):
    L=nn@SUN;H,S,V=hsv(c0);R=np.array([[.82,.57,0],[-.57,.82,0],[0,0,1.]]);dab=K.fbm(p@R.T,(8,22,12),3);fine=K.fbm(p@R,(30,76,46),2);big=K.fbm(p,2.4,3);grain=K.noise(p,170.)-.5
    seam=np.abs(K.fbm(p+2.3,4.2,3));on=sm(.0,.10,K.fbm(p+9.,1.9,2));crack=sm(.013,.004,seam)*on;lip=sm(.032,.015,seam)*(1-crack)*on
    gold=al==250
    if gold.any(): col[gold]=np.clip(royalwork.paint(p[gold],nn[gold],c0[gold],col[gold],k[gold],al[gold],bulge[gold],K)*[.62,.51,.38],0,1)
    f=(al>=236)&~gold&(S<.44)&(V>.30)&((H<75)|(H>340))          # кость
    if f.any(): v=.06+.80*V[f]+.15*dab[f]+.08*fine[f]+.05*big[f]+.05*grain[f]+.13*(L[f]-.25)+.26*sm(.14,.5,bulge[f])-.16*sm(-.1,-.45,bulge[f])+.10*lip[f];col[f]=mix(ramp(v,BONE),hexc(0x1E1510),.85*crack[f])
    f=(al>=236)&~gold&(H>8)&(H<46)&(S>=.34)&(V<=.56)          # рога, посох, ремни: штрихи вдоль колец
    if f.any(): v=.06+1.0*V[f]+.16*dab[f]+.10*fine[f]+.05*grain[f]+.12*(L[f]-.25)+.42*sm(.10,.5,bulge[f])-.20*sm(-.08,-.4,bulge[f]);c=ramp(v,HORN);col[f]=mix(c,c*(c0[f]/np.maximum(c0[f].mean(1,keepdims=True),.02))/np.maximum((c/np.maximum(c.mean(1,keepdims=True),.02)),.02),np.full(f.sum(),.35))
    f=(al>=236)&~gold&(H>250)&(H<320)&(S>.25)          # ткань: мазки вдоль складок, сбитые кромки светлее
    if f.any(): st=K.fbm(p[f],(16,3.,16),3);v=.10+.92*V[f]+.20*st+.10*dab[f]+.04*fine[f]+.05*big[f]+.03*grain[f]+.10*(L[f]-.2)+.20*sm(.15,.5,bulge[f]);col[f]=ramp(v,CLOTH)
    f=(al<236)&(al>70)&(H>100)&(H<185)&(S>.25)          # тлеющая ткань: струи вдоль полос, кончики светлее
    if f.any(): st=K.fbm(p[f],(34,3.2,34),3);v=.00+.96*V[f]+.34*st+.08*dab[f]+.05*fine[f]+.14*sm(.15,.5,bulge[f]);col[f]=ramp(v,EMBER)
    return np.clip(col,0,1)
