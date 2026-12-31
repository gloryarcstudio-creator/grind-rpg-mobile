"""Прилавок над окном лавки: полог с бахромой, столбы и фонари спереди, тёмный полог сзади. Это не предмет мира, а две картинки для интерфейса:
OUT=ПАПКА stall.py лепит env/stalltop и env/stallback, stall.sh снимает их, продавщицу и складывает в Resources/Icons (stall_top, stall_back, keeper_0, keeper_1).
Один метр здесь 151 точка интерфейса: столбы стоят на углах рамы, низ прячется за ней."""
from shrines import *
RED_,CREAM_,GOLDM=(0x9C1E2A,0xCC3034),(0xD8C096,0xEEDCB8),(0x7A4C18,0xE0A038,0xFFE8A0)
HX=2.30;N=13;SUB=8
def fold(P,cols,em=0.,crease=70):
    """полотнище по сетке точек P[ряд][столбец], цвет у каждой клетки"""
    P=np.asarray(P,float);R_,C_=P.shape[:2];f=[];cc=[]
    for i in range(R_-1):
        for j in range(C_-1): a,b,c,d=i*C_+j,i*C_+j+1,(i+1)*C_+j+1,(i+1)*C_+j;f+=[[a,d,c],[a,c,b]];cc+=[cols[i][j]]*2
    m=solid(RG,P.reshape(-1,3),np.array(f),0xFFFFFF,B,em,crease);m.cc=np.repeat(np.clip(np.array(cc),0,1)[:,None],3,1);return m
def top():
    rng=np.random.default_rng(3470);ms=[];u=np.linspace(0,1,N*SUB+1);x=(u*2-1)*HX;fr=(u*N)%1;fr=np.where(np.isclose(fr,1),0,fr);puff=np.sin(np.pi*fr);sag=.05*np.cos(np.pi*x/2/HX)
    st=lambda j:(RED_,CREAM_)[int(np.clip(j//SUB,0,N-1))%2]
    # скат: круто к зрителю, между рейками полотно провисает
    V_=np.linspace(0,1,9);G=[];C=[]
    for v in V_: G.append(np.c_[x*(1-.05*(1-v)),1.86-.56*v**.88-sag*v-.030*puff*np.sin(np.pi*v),-.42+.86*v+.020*puff])
    for i in range(8): v=(i+.5)/8;C.append([hexc(st(j)[0])*(1-t)+hexc(st(j)[1])*t for j in range(len(u)-1) for t in[(.30+.70*v)*(.72+.28*np.sin(np.pi*((j%SUB)+.5)/SUB))]])
    ms.append(fold(G,C))
    y0=1.30-sag;z0=.44;L=.13+.135*np.sqrt(np.clip(1-(2*fr-1)**2,0,1));G=[];C=[]
    for v in np.linspace(0,1,6): G.append(np.c_[x,y0-L*v,z0+.03+.05*v*puff+.02*np.sin(v*3)])
    for i in range(5): C.append([hexc(st(j)[0])*(1-t)+hexc(st(j)[1])*t for j in range(len(u)-1) for t in[(.95-.35*i/4)*(.60+.40*np.sin(np.pi*((j%SUB)+.5)/SUB))]])
    ms.append(fold(G,C))
    # тесьма: по кромке ската и по каждому фестону, в стыках кисти
    ms.append(path(np.c_[x,y0+.004,np.full(len(x),z0+.045)][::4],[.026]*len(x[::4]),((0,GOLDM[1]),(1,GOLDM[1])),rng,8,em=METAL,fine=2,j=.10))
    for k in range(N):
        s_=slice(k*SUB,(k+1)*SUB+1);q=np.c_[x[s_],y0[s_]-np.r_[L[s_][:1]*0+.13,L[s_][1:-1],.13],np.full(SUB+1,z0+.075)+.05*np.sin(np.pi*np.linspace(0,1,SUB+1))];ms.append(path(q,[.0165]*(SUB+1),((0,GOLDM[1]),(1,GOLDM[1])),rng,6,em=METAL,fine=2,j=.12))
    for k in range(N+1):
        p=V(x[min(k*SUB,len(x)-1)],y0[min(k*SUB,len(x)-1)]-.14,z0+.095);ms.append(lathe([(.010,.03),(.030,.012),(.026,-.012),(.016,-.028),(.036,-.05),(.044,-.12),(.034,-.135)],[GOLDM[2],GOLDM[2],GOLDM[1],GOLDM[0],0xE0A038,0xC4802A,0x8A5418],8,GLOSS,30,p))
    # брус и столбы
    ms.append(path([(-HX+.02,1.235,.20),(0,1.20,.20),(HX-.02,1.235,.20)],[.052]*3,((0,0x6E4326),(1,0x6E4326)),rng,8,j=.08,fine=6))
    WOOD_=[0x5A3218,0x8A5228,0x7A4622,0x9C6032,0x8A5228,0x8A5228,0x9C6032,0x7A4622,0x9C6032,0xB4763E,0x9C6032,0x7A4622,0x9C6032,0x8A5228]
    for s_ in(-1,1):
        at=(s_*2.215,0,.24);ms.append(lathe([(.085,-.6),(.085,-.42),(.070,-.38),(.070,-.10),(.085,-.04),(.085,.02),(.060,.06),(.066,.34),(.082,.50),(.066,.64),(.060,.94),(.078,1.02),(.062,1.08),(.062,1.34)],WOOD_,14,0,40,at))
        ms+=[hoop(.072,.06,.022,.026,n=16,at=at),hoop(.066,.345,.018,.018,n=16,at=at),hoop(.066,.645,.018,.018,n=16,at=at),hoop(.070,1.03,.022,.022,n=16,at=at)]
        for k in range(5): ms.append(hoop(.084,.44+.032*k,.014,.013,(0xA8864E,0xCDAE74,0xE6CE98),14,GLOSS,at))
        e=(s_*(HX-.075),1.30,.52);ms.append(lathe([(.03,-.05),(.066,-.03),(.040,-.005),(.078,.055),(.080,.085),(.052,.135),(.022,.16),(.030,.185),(.004,.235)],[GOLDM[0],GOLDM[1],GOLDM[0],GOLDM[1],GOLDM[2],GOLDM[1],GOLDM[0],GOLDM[2],GOLDM[2]],14,METAL,40,e))
        # подвязанная занавесь у столба
        q=np.linspace(0,1,17);Y=(1.20,1.0,.80,.62,.50,.42,.30,.05,-.55);W=(.42,.36,.27,.17,.10,.10,.16,.22,.26);G=[];C=[]
        for y,w in zip(Y,W): G.append(np.c_[s_*(2.13-.02)-s_*q*w,np.full(17,y),.20+.035*np.cos(q*np.pi*8)*(w/.42+.35)]);
        G=[g[::-1] if s_>0 else g for g in G]
        for i in range(len(Y)-1): C.append([hexc(RED_[0])*(.62+.42*(np.cos((j+.5)/16*np.pi*8)*.5+.5)) for j in range(16)][::-1 if s_>0 else 1])
        ms.append(fold(G,C));ms.append(spun(lathe([(.060,-.022),(.075,0),(.060,.022)],[GOLDM[0],GOLDM[2],GOLDM[0]],14,METAL,30,cap=False,squash=.75),E(0,0,s_*14),(s_*2.065,.455,.20)))
        # фонарь на цепочке
        l=V(s_*1.36,.80,.36)
        for k in range(6): ms.append(spun(lathe([(.020,-.005),(.026,0),(.020,.005)],[GOLDM[0],GOLDM[1],GOLDM[0]],8,METAL,30,cap=False,squash=1.5),E(90,90*(k%2),0),l+V(0,.18+.045*k,0)))
        ms+=[lathe([(.012,.17),(.03,.155),(.05,.135),(.115,.085),(.118,.070)],[GOLDM[2],GOLDM[1],GOLDM[1],GOLDM[0],GOLDM[1]],6,METAL,20,l),lathe([(.088,.07),(.098,-.02),(.080,-.10)],[0xFFB43A,0xFFE9A0,0xFFB43A],6,.92,10,l),lathe([(.098,-.095),(.104,-.115),(.070,-.140),(.020,-.155),(.012,-.19)],[GOLDM[1],GOLDM[2],GOLDM[0],GOLDM[1],GOLDM[2]],6,METAL,20,l)]
        for k in range(6): a=k*np.pi/3;ms.append(rod(RG,[l+V(np.cos(a)*.100,.075,np.sin(a)*.100),l+V(np.cos(a)*.108,-.02,np.sin(a)*.108),l+V(np.cos(a)*.088,-.10,np.sin(a)*.088)],[.010]*3,GOLDM[1],B,5));ms[-1].em[:]=METAL
    s=S();s.mesh(ms,.5,dist=.3);return s.save('stalltop')
def back():
    """задний полог: тёмная ткань складками, чтобы продавщица и товар не терялись на фоне игры"""
    q=np.linspace(-1,1,105);G=[];C=[]
    for i,y in enumerate(np.linspace(1.52,-.95,17)): G.append(np.c_[q*2.42,np.full(105,y),-.62+.045*np.cos(q*np.pi*17+.4*np.sin(y*2))])
    for i in range(16): C.append([hexc(0x453A74)*(.40+.24*(np.cos((q[j]+.0096)*np.pi*17)*.5+.5))*(1-.35*abs(q[j])**2) for j in range(104)])
    s=S();s.mesh([fold(G,C)],0);return s.save('stallback')
if __name__=='__main__': print(top(),back())
