"""Чешуйчатый доспех Булата, как на портрете: крупные щитки в ровный ряд, каждый выпуклый, с ребром и светлой кромкой, верхний ряд накрывает нижний.
Ширина щитка берётся из расстояния до соседа, поэтому на талии они уже, чем на груди, и не налезают друг на друга."""
import numpy as np
from body import *
# контур щитка: доля высоты (1 у корня, -1 у острия) и полуширина
S=((1.,.80),(.45,1.),(-.15,.97),(-.62,.66),(-1.,0))
A=np.array([-1,-.55,0,.55,1])
def coat(T,rows,step,h,cols,off=.026,lift=.012,dome=.20,seed=1,wide=1.04,skip=None,em=4.2/255):
    """rows — [(высота, [углы])] снизу вверх, step — шаг по углу в градусах, h — половина высоты щитка"""
    rng=np.random.default_rng(seed);o=[]
    for j,(u,ts) in enumerate(rows):
        for i,t in enumerate(ts):
            if skip and skip(u,t): continue
            c,x,y,z=T.frame(u,t,off);w=np.linalg.norm(T.frame(u,t+step,off)[0]-T.frame(u,t-step,off)[0])/4*wide;col=hexc(cols[(i+2*j)%len(cols)])*rng.uniform(.94,1.06);V=[];N=[];C=[];F=[]
            for r,(b,g) in enumerate(S[:-1]):
                for a in A:
                    q=a*g;f=(1-b)/2;V.append(c+x*q*w+y*b*h+z*(dome*w*(1-a*a)*(.5+.5*min(1,(1-b)*1.4))+lift*f-(.006 if r==0 else .002*abs(a)**3)))
                    N.append(z*1.15+x*a*.62+y*(.30-.35*f)+x*np.sign(a)*.10);C.append(col*([.46,.82,1.,1.14][r])*(1-.10*abs(a)+.14*(abs(a)==1)*(r>0))*(1.10 if a==0 and r>0 else 1))
            V.append(c-y*h+z*lift*1.05);N.append(z-y*.10);C.append(col*1.34);k=len(V)-1
            for r in range(len(S)-2):
                for a in range(4): n=r*5+a;F+=[(n,n+1,n+6),(n,n+6,n+5)]
            n=(len(S)-2)*5;F+=[(n+a,n+a+1,k) for a in range(4)]
            # кромка вниз: щиток толстый, под остриём не видно пустоты
            e=[5,10,15,k,19,14,9];m=len(V)
            for a in e: V.append(V[a]-z*(.0045+lift*.45)+(y*h*.05 if a==k else 0));N.append(-y*.9+z*.3+(V[a]-c)@x/w*x*.9);C.append(col*.36)
            for a in range(6): F+=[(e[a],m+a+1,m+a),(e[a],e[a+1],m+a+1)]
            V=np.array(V);F=np.array(F);N=np.array(N);N/=np.linalg.norm(N,axis=1)[:,None];C=np.clip(np.array(C),0,1)
            g=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
            if (g[:20]@z).sum()<0: F=F[:,::-1]
            o.append(T.put(M(V,F,C[F].mean(1),np.zeros((len(V),1)),np.full(len(F),em),60,N[F],C[F])))
    return o
def lizard(p,n,c,bulge,seed=5):
    """шкура дракона под лаком: крупные мазки, свет сверху, мелкая зернистая чешуя, на выпуклом светлее и протёрто"""
    from smelt import dabs,sm
    t,_=dabs(p,.024,seed,(1.,.6,1.));g,e=dabs(p,.0085,seed+1,(1.,.8,1.15));k=(.84+.34*sm(-.3,.85,n[:,1]))*(1+.09*t+.03*g)*(1-.16*sm(.20,.02,e));o=c*k[:,None];w=np.clip(sm(.50,.86,bulge)*.30+.50*sm(.62,.98,n[:,1]*.72+n[:,2]*.55+.10*t),0,.7);return o*(1-w[:,None])+np.clip(o*1.40+[.15,.085,.075],0,1)*w[:,None]
