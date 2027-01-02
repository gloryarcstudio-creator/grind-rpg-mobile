"""Жар в чашах, печах и ящиках: круг с плавным переходом от белого жара в середине к тёмной корке у края."""
import numpy as np
HEAT=(0x7A1C12,0xC83A10,0xFF6A18,0xFF9A2C,0xFFC850,0xFFE08A);GHOUL=(0x0E4A48,0x1A8A70,0x36C890,0x6CF0A8,0xA8FFC8,0xD8FFE0)
_hx=lambda c:np.array([(c>>16&255),(c>>8&255),c&255],float)/255
def pool(s,c,R,cols=HEAT,ems=(.25,.7,1,1,1,1),n=18,dome=.05,amp=.06,seed=1,rs=(1.,.86,.66,.44,.22,0.),hx=None):
    """s.add: кольца вокруг c; чётные языки ярче, поэтому жар выглядит неровным, а не крашеным кругом"""
    g=np.random.default_rng(seed);w=np.arange(n)*2*np.pi/n;ph=g.random(4)*6;D=[];C=[];E=[]
    for k,r in enumerate(rs):
        q=R*r*(1+(amp if k else 0)*(np.sin(w*3+ph[0]+k)+.6*np.sin(w*5+ph[1]+2*k)));y=c[1]+dome*(1-r*r)
        for a,x in zip(w,q):
            t=np.clip(k+(.55*np.sin(a*4+ph[2]+k*1.3)+.35*np.sin(a*7+ph[3]) if 0<k<len(rs)-1 else 0),0,len(cols)-1);i=int(min(t,len(cols)-2));f=t-i
            D.append(np.array([c[0]+np.cos(a)*x,y,c[2]+np.sin(a)*x]));C.append(_hx(cols[i])*(1-f)+_hx(cols[i+1])*f);E.append(float(np.interp(t,range(len(ems)),ems)))
    m=8;u_=np.arange(m)*2*np.pi/m;s.add([np.array([c[0],c[1]-.004,c[2]])]+[np.array([c[0]+np.cos(a)*R*.94,c[1]-.012,c[2]+np.sin(a)*R*.94]) for a in u_],[np.array([0,1.,0])]*(m+1),[_hx(cols[3])]+[_hx(cols[1])]*m,[1.]*(m+1),[t for k in range(m) for t in([0,1+k,1+(k+1)%m],)])   # подложка: в швы не видно тёмного дна
    K=len(rs);s.add(D,[np.array([0,1.,0])]*len(D),C,E,[t for k in range(K-1) for u in range(n) for t in([k*n+u,k*n+(u+1)%n,(k+1)*n+(u+1)%n],[k*n+u,(k+1)*n+(u+1)%n,(k+1)*n+u])])
