"""Помост в окне героя: каменный круг в две ступени с золотым ободом и жаровня рядом с ним.
Файлы: env/stand (верх помоста на высоте 0), env/brazier (чаша с углями, пламя рисует игра).
stand.py [имена] собирает только нужное."""
from titan import *
def pedestal():
    o=[];rng=np.random.default_rng(31)
    # нижняя ступень из тёсаных камней, верхняя из плит с щелями, в середине круг
    for k,(rad,y,hh,n,cs) in enumerate(((1.62,-.47,.115,17,(STON2,DARKS,STONE)),(1.34,-.24,.125,13,(STONE,STON3,STON2)))):
        for i in range(n):
            a=(i+.5*k)*2*np.pi/n;w=np.pi*rad/n*.94;c=V(np.cos(a)*(rad-.17),y,np.sin(a)*(rad-.17));o.append(rock(RG,c,(w,hh,.20),cs[i%3],RB,200+k*40+i,R.from_euler('y',90-np.degrees(a),degrees=True),j=.05,bev=.72))
    o.append(loft(RG,[ring((0,y,0),q,28) for y,q in((-.62,1.50),(-.36,1.48),(-.355,1.20),(-.13,1.19),(-.115,1.12))],[DARKS,DARKS,DARKS,0x4A4452,DARKS],RB,crease=25))
    def slab(r0,r1,a0,a1,y,h,col,n=3):
        aa=np.linspace(a0,a1,n+1);k=2*(n+1);v=[(np.cos(q)*r_,yy,np.sin(q)*r_) for yy in(y-.06,h) for q in aa for r_ in(r0,r1)];f=[]
        for i in range(n): b=i*2;f+=[[k+b,k+b+2,k+b+3],[k+b,k+b+3,k+b+1],[b+1,b+3,k+b+3],[b+1,k+b+3,k+b+1],[b,k+b,k+b+2],[b,k+b+2,b+2]]
        f+=[[0,1,k+1],[0,k+1,k],[k-2,2*k-2,2*k-1],[k-2,2*k-1,k-1]];m=solid(RG,np.array(v,float),np.array(f)[:,::-1],col,RB,0,12)
        if np.cross(m.v[m.f[0,1]]-m.v[m.f[0,0]],m.v[m.f[0,2]]-m.v[m.f[0,0]])[1]<0: m.f=m.f[:,::-1]
        m.fc=np.clip(m.fc*(1+(rng.random((len(m.f),1))-.5)*.05),0,1);return m
    for r0,r1,n,cs in((.46,.90,8,(STONE,STON3)),(.92,1.13,16,(0xB9822F,0xD6A03E))):
        for i in range(n): o.append(slab(r0,r1,(i+(.025 if n==8 else .04))*2*np.pi/n,(i+(.975 if n==8 else .96))*2*np.pi/n,-.09,-.004 if n==8 else .012,cs[i%2],4 if n==8 else 2))
    o.append(slab(.012,.435,0,2*np.pi,-.09,-.002,STON3,20));o.append(loft(RG,[ring((0,y,0),q,28) for y,q in((-.10,1.15),(-.02,1.15))],[0x3A3440,0x3A3440],RB,crease=15))
    # мох и трава у подножия
    for i in range(26):
        a=rng.random()*2*np.pi;q=1.5+rng.random()*.24;c=V(np.cos(a)*q,-.58,np.sin(a)*q);o.append(rock(RG,c,(.10+.12*rng.random(),.045,.10+.08*rng.random()),(0x5E7A38,0x7E9A48,0x6E8A3E)[i%3],RB,300+i))
        for k in range(3): d=V((rng.random()-.5)*.5,1,(rng.random()-.5)*.5);o.append(rod(RG,[c,c+d*.12,c+d*.22+V((rng.random()-.5)*.1,0,0)],[.016,.012,.001],[0x4E6A30,0x8AA850],RB,3))
    return M.join(o)
def brazier():
    o=[];I1,I2,I3=0x3A3540,0x575060,0x26222C
    for k in range(3):
        a=k*2*np.pi/3+.5;e=V(np.cos(a),0,np.sin(a));o.append(rod(RG,[e*.40+V(0,0,0),e*.30+V(0,.10,0),e*.11+V(0,.52,0),e*.16+V(0,.98,0),e*.30+V(0,1.18,0),e*.34+V(0,1.36,0)],[.040,.034,.030,.032,.030,.012],[I1,I2,I1],RB,6,crease=30));o.append(rock(RG,e*.41+V(0,.03,0),(.07,.045,.07),I1,RB,400+k))
    o.append(loft(RG,[ring((0,y,0),q,14) for y,q in((.94,.03),(.96,.16),(1.03,.27),(1.14,.335),(1.19,.35),(1.19,.30),(1.13,.27))],[I3,I1,I2,I2,0xB9822F,0x8A5E22,I3],RB,crease=25));o.append(loft(RG,[ring((0,y,0),q,10) for y,q in((.50,.10),(.53,.14),(.56,.10))],[0x8A5E22,0xD6A03E,0x8A5E22],RB,crease=20))
    rng=np.random.default_rng(9)
    for i in range(13): a=rng.random()*2*np.pi;q=.24*np.sqrt(rng.random());m=rock(RG,V(np.cos(a)*q,1.14+.03*rng.random(),np.sin(a)*q),(.07,.045,.06),(0xFF6A1E,0xFF9A30,0x5A2A1C)[i%3],RB,420+i,em=.9 if i%3<2 else 0);o.append(m)
    return M.join(o)
def one(n): return n,static(dict(stand=pedestal,brazier=brazier)[n](),n,.6)
if __name__=='__main__':
    L=sys.argv[1:] or ['stand','brazier']
    with ProcessPoolExecutor(2) as ex:
        for q in [ex.submit(one,n) for n in L]:
            try: print(q.result())
            except Exception as e: import traceback;print(''.join(traceback.format_exception(e))[-1500:])
