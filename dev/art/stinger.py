"""Обычный скорпион пустыни: панцирь, хвост, клешни и ноги отливаются теми же формулами, что у Царя (tyrants.py), но без золота и мозаики:
красный хитин с янтарными краями. Голова своя: щит с гребнями, глаза под бровями, жвалы с клыками."""
import contextlib
import tyrants as K
from tyrants import *
RED=[rgb(x) for x in(0x240A0C,0x651816,0xB8301E,0xEE6A34,0xFFC690)]
def cut(f): return lambda p:[q for q in f(p) if q[1]!='ti']
@contextlib.contextmanager
def plain(share):
    """Царь без царских одежд: другая краска хитина, янтарь вместо золота, меньше треугольников"""
    old={n:getattr(K,n) for n in('RAMP','TEAL','GOLD','JOINT','shoot','BAND','SAW')};K.BAND=False;K.SAW=0.;K.RAMP=RED;K.TEAL=0xF0A040;K.GOLD=Mat(cloudy(0xF6A648,0xDC7A2C,14),shine=.6,edge=.8);K.JOINT=lambda:Mat(cloudy(0x1A0A0C,0x3A1A1A,9),shine=.5,edge=.5)
    K.shoot=lambda H,b,f,m,lo,hi,tris,cell=.016,**k:shoot(H,b,cut(f),m,lo,hi,int(tris*share*(1.45 if b[:4]=='Tail' else .72 if b[:2] in('Up','Lo') else 1.)),cell*(1. if b[:4]=='Tail' else 1.22),**k)
    try: yield
    finally:
        for n,v in old.items(): setattr(K,n,v)
def head(H):
    SP=Spines([((s*.100,.535,.395),(s*.25,1,-.35),.085,.024,(0,0,-.030)) for s in(-1,1)]+[((s*.060,.560,.330),(s*.12,1,-.35),.075,.022,(0,0,-.030)) for s in(-1,1)]+[((s*.225,.420,.420),(s,.35,-.25),.080,.024,(0,.01,-.03)) for s in(-1,1)])
    EY=[(.178,.440,.492,.0175),(.204,.418,.448,.0145),(.034,.512,.512,.0175)]
    def f(p):
        x,y,z=p;q=(np.abs(x),y,z);X=q[0];d,th=shield(p);d=d-.012*g_(np.abs(th)-1.15,.09)*(.6+.4*np.sin(z*150))-.010*g_(np.abs(th)-.55,.09)*(.6+.4*np.sin(z*150+1))+.008*g_(th,.05)*sm(.55,.50,z)
        d=np.maximum(np.maximum(np.maximum(d,.315-y),.290-z),z-.592);so=egg(q,(.112,.447,.566),(.066,.058,.060));d=np.maximum(d,-so);d=blend(d,egg(q,(.135,.418,.505),(.070,.060,.060)),.012);d=np.maximum(d,-so);d=blend(d,low(*[ball(q,e[:3],e[3]*1.35) for e in EY]),.010);d=np.maximum(d,-low(*[ball(q,(e[0]*1.02,e[1]+.004,e[2]+.008),e[3]*1.02) for e in EY]))
        br=horn(q,[(.020,.446,.622),(.074,.488,.616),(.134,.516,.584),(.188,.522,.520),(.222,.500,.450)],[.013,.029,.034,.026,.006],12)-.0045*np.abs(np.sin((X+y*.6)*60));br=blend(br,egg(q,(0,.462,.606),(.036,.028,.030)),.02)
        ch=horn(q,[(.030,.398,.628),(.090,.392,.612),(.150,.398,.560),(.200,.420,.490)],[.020,.025,.024,.008],9)-.003*np.abs(np.sin(X*70));mo=egg(p,(0,.352,.560),(.120,.050,.070));ey=low(*[ball(q,e[:3],e[3]) for e in EY])
        return [(d,'ch'),(low(br,ch),'go'),(mo,'ho'),(ey,'ve'),(SP(p),'sp')]
    return shoot(H,'Head',f,dict(ch=K.chitin(lambda p:.24+.42*sm(.36,.50,p[1])+.26*g_(np.abs(np.arctan2(p[0],p[1]-.33))-.55,.10)+.24*g_(np.abs(p[0])-.16,.04)*sm(.38,.45,p[1]),3),go=K.GOLD,ho=Mat(0x1C080A,shine=.3),ve=venom(.95),sp=SP.mat()),(-.34,.265,.285),(.34,.665,.68),3000,.0098,colour=.05,ao=.75)
def fangs_(H):
    def f(p):
        q=(np.abs(p[0]),p[1],p[2]);b=horn(q,[(.058,.350,.525),(.088,.346,.590),(.092,.334,.655),(.080,.318,.700)],[.040,.050,.044,.026],10)-.004*np.abs(np.sin(p[2]*70));o=horn(q,[(.100,.322,.672),(.114,.300,.722),(.092,.272,.768),(.052,.254,.792)],[.026,.023,.015,.0015],10);i=horn(q,[(.062,.322,.676),(.046,.302,.718),(.034,.282,.752)],[.021,.016,.0015],7);t=low(*[horn(q,[(a,b_,c),(a-.022,b_-.006,c+.010)],[.009,.0012],3) for a,b_,c in((.092,.300,.722),(.082,.280,.752))]);return [(b,'ch'),(low(o,i,t),'bo')]
    return shoot(H,'Maw',f,dict(ch=K.chitin(lambda p:.30+.4*sm(.32,.39,p[1]),6),bo=Mat(lambda p:mix(rgb(0xE08A34),rgb(0xFFF6DC),sm(.69,.75,p[2])[:,None]),shine=.6,edge=.5)),(-.16,.225,.47),(.16,.42,.82),950,.0088,colour=.05,ao=.8)
def scorpion(H,TP,share=.46):
    with plain(share): pair=K.claw(H,1.)+K.legs(H,H);solo=K.back(H)+K.tail(H,TP)+[head(H),fangs_(H)];R=pour([i for _,i in pair]+solo)
    n=len(pair);return R+[mirror(H,m,b+'.R') for (b,_),m in zip(pair,R[:n])]
