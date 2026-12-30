"""Четыре совы, каждая из своей земли: полярная с ледяным гребнем, пустынный сыч в бирюзе, пепельная неясыть с тлеющими перьями, могильный сыч с костяной личиной и свечой.
Тело и убор отлиты в nightbirds.py, скелет и полёт общие, они в shells.bird."""
from shells import *
from lodes import shard,ICE,on,unit
from titan import flame
from sculpt import loft,ring
H='Head';ro_=np.random.default_rng
def snowowl(): return bird('snowowl',(0x5674AC,0x24345E,0xF8FAFF,0x6C80A6,0xFFC93A),False,1.08,1.15)
def sandowl(): return bird('sandowl',(0xB07A46,0x54341F,0xF0D9AE,0x8A5A32,0xFF9A2E),True,1.12,1.3)
def ashowl():
    E0,E1,E2=0xE8481E,0xFF8A2A,0xFFD060
    def dress(r):      # уши и хребет горят
        o=[]
        for s in(-1,1): o+=[flame(r,V(s*.112,.800,.05),V(s*.42,1,-.25),.33,.046,H,(E0,E1,E2),(s,0,0),.18),flame(r,V(s*.072,.812,-.005),V(s*.15,1,-.55),.22,.036,H,(E0,E1,E2),(-s,0,0),.2)]
        for t in(30,46,62,78,94): e=np.radians(t);u=V(0,np.cos(e),-np.sin(e));p=V(0,.42,-.01)+u*V(1,.27,.225);o.append(flame(r,p-u*.02,unit(u+V(0,.15,-.55)),.17-.0008*t,.026,B,(E0,E1,E2),(1 if t%4 else -1,0,0),.16))
        return o
    return bird('ashowl',(0x4C4458,0x262032,0x8A6E72,0xE0602A,0xFF7A22),False,1.18,1.35,dress)
def graveowl():
    g=ro_(9).random(120);return bird('graveowl',(0xB9BED2,0x565C78,0xECEEF2,0x8E94AC,0x8CFF9A),False,1.15,1.3,None,None,0,lambda i:.62 if g[i]<.22 else .84+.22*g[i])
if __name__=='__main__':
    for f in(sys.argv[1:] or ['snowowl','sandowl','ashowl','graveowl']): print(str(globals()[f]())[:90])
