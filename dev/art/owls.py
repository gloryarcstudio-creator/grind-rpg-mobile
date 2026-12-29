"""Четыре совы, каждая из своей земли: полярная с ледяным гребнем, пустынный сыч в бирюзе, пепельная неясыть с тлеющими перьями, могильный сыч с костяной личиной и свечой.
Тело, скелет и полёт общие, они в shells.bird. Здесь то, чем совы отличаются."""
from shells import *
from lodes import shard,ICE,on,unit
from titan import flame
from sculpt import loft,ring
H='Head';ro_=np.random.default_rng
def ball(r,p,k,col,b,em=0): return rod(r,[V(*p)-V(0,k,0),V(*p)-V(0,k*.5,0),V(*p)+V(0,k*.5,0),V(*p)+V(0,k,0)],[k*.3,k*.9,k*.9,k*.3],col,b,6,em=em,crease=30)
def back(r,rows,cols,L=.10,w=.034,b=B):
    """перья поперёк спины, видные сверху: (наклон от макушки, сколько штук)"""
    o=[]
    for j,(t,n) in enumerate(rows):
        for i in range(n):
            a=np.radians((i-(n-1)/2)*27);e=np.radians(t);u=V(np.sin(a)*np.sin(e),np.cos(e),-np.cos(a)*np.sin(e));p=V(0,.42,-.01)+u*V(.235,.285,.235);q=unit(V(u[0]*.35,-1,-.35));q=unit(q-u*(q@u)+u*.16);o.append(feather(r,p,q,u,L,w,cols,b,seg=2,prof=[.7,1,.15]))
    return o
def legs(r,cols,n=6,L=.10):
    """пышные штаны"""
    o=[]
    for s in(-1,1):
        for i in range(n): a=i*2*np.pi/n;u=V(np.cos(a),0,np.sin(a));o.append(feather(r,V(s*.088,.215,.045)+u*.030,V(u[0]*.35,-1,u[2]*.35+.35),u,L,.034,cols,'LegL' if s>0 else 'LegR',seg=2,prof=[.7,1,.15]))
    return o
def snowowl():
    def dress(r):
        g=ro_(5);k=dict(ems=(.30,.30,.25,.3),n=5,tip='point',flat=1.,at=(0,.25,.62,.72,1.),rs=(.8,1.,1.,.92,.04),face=.17);o=[]
        # ледяной гребень на темени и льдинки по хребту
        for x,y,z,d,l,q,j in((0,.835,.045,(0,1,-.35),.27,.036,0),(.062,.825,.030,(.38,1,-.40),.21,.030,1),(-.062,.825,.030,(-.38,1,-.40),.21,.030,1),(.115,.800,.02,(.85,1,-.45),.14,.024,2),(-.115,.800,.02,(-.85,1,-.45),.14,.024,2)): o+=on(r,[shard(g,(x,y,z),d,l,q,**(k|ICE[j]))],H)
        for x,y,z,l in((0,.655,-.150,.13),(.05,.590,-.205,.10),(-.05,.590,-.205,.10),(0,.520,-.235,.10)): o+=on(r,[shard(g,(x,y,z),(x*4,1,-1.1),l,.022,**(k|ICE[0]))],B)
        for i in range(5): x=(i-2)*.045;o.append(rod(r,[V(x,.31,-.36),V(x*1.2,.27,-.40),V(x*1.3,.17-.02*(i%2),-.43)],[.014,.016,.002],[0x9ADCFF,0xDDF6FF],'TailF',4,em=.3,crease=10))
        return o+back(r,((48,4),(66,5),(84,6),(102,5)),[0x24345E,0x44609A])+legs(r,[0xF8FAFF,0xCAD8EA],7,.12)
    return bird('snowowl',(0x5674AC,0x24345E,0xF8FAFF,0x6C80A6,0xFFC93A),False,1.08,1.15,dress,[0x3E5A94,0x24345E,0xE6F0FC,0x2E4478],(0,0,0),cov=[(0x2E4478,0xE6F0FC),(0x5674AC,0x24345E),(0x9DB8E0,0xFFFFFF)])
GO,TQ=0xF0B43C,0x2FB8AE
def sandowl():
    def dress(r):
        o=[]
        # ожерелье из бирюзы и золота, венец со скарабеевым камнем, кольца на лапах
        for i in range(15):
            a=(i-7)*.36;p=V(np.sin(a)*.178,.585-.045*np.cos(a),.02+np.cos(a)*.178);o.append(ball(r,p,.026 if i%2 else .020,TQ if i%2 else GO,B))
        for i in range(5): a=(i-2)*.36;p=V(np.sin(a)*.19,.555,.02+np.cos(a)*.19);o.append(rod(r,[p,p+V(0,-.035,.012),p+V(0,-.085+.012*abs(i-2),.018)],[.010,.026,.004],GO if i%2==0 else 0xE2603A,B,4,crease=10))
        o.append(rod(r,[V(np.sin(a)*.178,.815+.02*np.cos(a),.062+np.cos(a)*.150) for a in np.linspace(-1.9,1.9,11)],[.013]*11,GO,H,5,crease=30));o+=[ball(r,(0,.842,.215),.034,TQ,H,.25),rod(r,[V(0,.865,.205),V(0,.935,.175),V(0,1.02,.120)],[.020,.026,.003],[GO,TQ],H,4,crease=10)]
        for s in(-1,1): o+=[rod(r,[V(s*.085,.150,.075),V(s*.085,.178,.060)],[.040,.040],GO,'LegL' if s>0 else 'LegR',7,crease=20)]
        # полосы на спине: охра и терракота
        return o+back(r,((44,4),(62,5),(80,6),(98,5)),[0x54341F,0xF0D9AE])+legs(r,[0xF0D9AE,0xD8A860],6,.075)
    return bird('sandowl',(0xB07A46,0x54341F,0xF0D9AE,0x8A5A32,0xFF9A2E),True,1.12,1.3,dress,[0xB07A46,0x54341F,0xD9783A,0x54341F,0xF6E2BA],cov=[(0x54341F,0xF6E2BA),(0xB07A46,0x54341F),(0xD9783A,0xF0D9AE)])
def ashowl():
    E0,E1,E2=0xE8481E,0xFF8A2A,0xFFD060
    def dress(r):
        o=[]
        for s in(-1,1):     # уши и плечи горят
            o+=[flame(r,V(s*.112,.800,.05),V(s*.42,1,-.25),.33,.046,H,(E0,E1,E2),(s,0,0),.18),flame(r,V(s*.072,.812,-.005),V(s*.15,1,-.55),.22,.036,H,(E0,E1,E2),(-s,0,0),.2)]
        for t,x in((30,0),(46,.0),(62,0),(78,0),(94,0)): e=np.radians(t);u=V(0,np.cos(e),-np.sin(e));p=V(0,.42,-.01)+u*V(1,.27,.225);o.append(flame(r,p-u*.02,unit(u+V(0,.15,-.55)),.17-.0008*t,.026,B,(E0,E1,E2),(1 if t%4 else -1,0,0),.16))
        # трещины с жаром на груди
        for pts in([(-.05,.52,.215),(-.02,.46,.232),(-.055,.40,.236),(-.02,.33,.222)],[(.06,.50,.210),(.085,.44,.215),(.055,.38,.228)],[(.0,.50,.225),(.025,.45,.234)],[(-.10,.46,.19),(-.115,.40,.185),(-.09,.35,.19)]): o.append(rod(r,[V(*p) for p in pts],[.005]+[.011]*(len(pts)-2)+[.004],E1,B,4,em=1,crease=10))
        return o+back(r,((40,4),(58,5),(76,6),(94,5)),[0x231F2C,0x6A5464])+legs(r,[0x3A3240,0xE8562A],6,.085)
    return bird('ashowl',(0x4C4458,0x262032,0x8A6E72,0xE0602A,0xFF7A22),False,1.18,1.35,dress,[0x4C4458,0x262032,0x8E2C22,E1,E2],(0,.25,1.),cov=[(0x262032,0xFF8A2A),(0x4C4458,0x1C1826),(0x6A5464,0xB8402A)])
def graveowl():
    BO,BO2,GL=0xE6DEC4,0xB4A98C,0x7CFFB0
    def dress(r):
        o=[]
        # костяная личина: лоб, скулы, клюв
        o.append(sculpt(r,[ell((0,.775,.175),(.150,.075,.075),BO,H,k=.03),ell((0,.70,.225),(.035,.085,.060),BO,H,k=.02)]+[ell((s*.150,.690,.165),(.040,.085,.065),BO2,H,k=.025) for s in(-1,1)]+[ell((s*.090,.630,.215),(.060,.030,.040),BO,H,k=.02) for s in(-1,1)]+[ell((s*.084,.705,.270),(.066,.062,.075),BO,H,k=.012,sub=True) for s in(-1,1)],.014,900,crease=30))
        o.append(rod(r,[V(0,.71,.262),V(0,.675,.332),V(0,.605,.328)],[.040,.031,.004],BO2,H,6,crease=20))
        for s in(-1,1):
            o.append(rod(r,[V(s*.110,.820,.120),V(s*.190,.900,.070),V(s*.205,.990,.0),V(s*.165,1.06,-.04)],[.034,.028,.018,.003],[BO2,BO],H,5,crease=25))
            for i,(y,w) in enumerate(((.52,.115),(.455,.125),(.39,.110))): o.append(rod(r,[V(s*.012,y+.012,.225),V(s*w*.6,y,.215),V(s*w,y-.022,.165),V(s*(w+.035),y-.045,.10)],[.012,.014,.012,.004],BO,B,4,crease=25))   # рёбра поверх перьев
            o.append(rod(r,[V(s*.17,.515,.085),V(s*.45,.533,.098),V(s*.60,.540,.072)],[.014,.013,.017],[BO2,BO],'WingL' if s>0 else 'WingR',5,crease=25));o.append(rod(r,[V(s*.60,.540,.072),V(s*.82,.545,.050),V(s*.96,.540,.0)],[.017,.011,.003],[BO,BO2],'TipL' if s>0 else 'TipR',5,crease=25))
        o.append(rod(r,[V(0,.55,.222),V(0,.36,.238)],[.013,.009],BO,B,4,crease=20))
        # свеча на темени, воск натёк
        o+=[rod(r,[V(0,.825,.055),V(0,.845,.055),V(0,.855,.055),V(0,.985,.050)],[.070,.060,.036,.032],[0xE9DFC2,0xF5EFDB],H,7,crease=30),flame(r,V(0,.985,.050),V(0,1,-.12),.13,.026,H,(0x36D98C,GL,0xEAFFF2),(1,0,0),.12)]+[rod(r,[V(np.cos(a)*.034,.95-.02*i,.052+np.sin(a)*.034),V(np.cos(a)*.040,.90-.03*i,.052+np.sin(a)*.040)],[.010,.012],0xF5EFDB,H,4) for i,a in enumerate((.6,2.4,4.4))]
        return o+back(r,((40,4),(58,5),(76,6),(94,5)),[0x666C8A,0xD2D8E6])+legs(r,[0xD2D8E6,0x868CA0],5,.08)
    g=ro_(9).random(120);return bird('graveowl',(0xB9BED2,0x565C78,0xECEEF2,0x8E94AC,0x8CFF9A),False,1.15,1.3,dress,[0xB9BED2,0x666C8A,0xDDE2EE,0x86F0B8],(0,0,.45),lambda i:.62 if g[i]<.22 else .84+.22*g[i],cov=[(0x565C78,0xF2F4F8),(0x8E94AC,0x4A506A),(0xB9BED2,0xECEEF2)])
if __name__=='__main__':
    for f in(sys.argv[1:] or ['snowowl','sandowl','ashowl','graveowl']): print(str(globals()[f]())[:90])
