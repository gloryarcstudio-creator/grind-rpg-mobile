"""Боссы, питомцы и жители с нарисованных картин (версия 374): gallery.py ПАПКА_ИКОНОК [имена]. Картины лежат в painted/: b_X.webp босс, t_X.webp питомец (1536 на 1536), v_X.webp житель (лист 2048 на 1152 без фона: слева говорит, справа здоровается).
Кого нет в painted/, тот остаётся снимком с модели (portraits.sh). Босс: boss_X 256 в раме и lord_X 128 в красном кольце. Питомец: pet_X 256 в раме по редкости, mug_X 112 тем, кто встречается среди врагов.
Житель: talk_X и glad_X 800 на 800, к каждому заплатки _blink, _half, _wide, и folk_X 256 в раме. Строки для таблицы faces в Talk.cs печатаются в конце."""
import sys,os,numpy as np
from PIL import Image,ImageFilter,ImageChops
from scipy import ndimage as nd
from scipy.interpolate import PchipInterpolator
from faces import crop,rgb,HERE
from foes import disc,BOSS,PETS,N
from neighbours import frame,fog,sm,LOOK
# вырез картины для квадрата (середина x, y, сторона) и для кружка
VIEW=dict(bear=((.50,.50,.98),(.53,.53,.84)),golem=((.50,.50,.98),(.48,.46,.74)),frost=((.51,.50,.98),(.51,.45,.82)),king=((.48,.50,.95),(.455,.49,.78)),dragon=((.49,.50,.98),(.48,.52,.90)),necro=((.50,.50,.98),(.54,.47,.86)),
 cub=((.50,.50,.98),(.50,.52,.86)),fawn=((.49,.46,1.10),None),owl=((.50,.47,1.10),None))
OPEN=((.50,.49,.97),(.50,.49,.86))
def even(im,l=.37,lo=.92,hi=1.45):
    """общая светлота у всех одна: тёмная картина в маленьком кружке терялась бы"""
    a=np.asarray(im,float)/255;y,x=np.mgrid[-1:1:im.height*1j,-1:1:im.width*1j];w=np.exp(-(x*x+y*y)*1.4)[...,None];m=(a*w).sum()/(w.sum()*3);return np.clip(1-(1-np.clip(a,0,1))**np.clip(l/m,lo,hi),0,1) if l>m else a*np.clip(l/m,lo,1)
def view(im,c,n):
    """вырез; если он больше картины, фон по краям продолжается размытым отражением"""
    if c[2]<=1: return crop(im,c,n)
    a=np.asarray(im.resize((n,n),Image.LANCZOS),float);p=n//5;b=np.pad(a,((p,p),(p,p),(0,0)),'reflect');y,x=np.mgrid[0:n+2*p,0:n+2*p];d=np.maximum(np.maximum(p-x,x-p-n+1),np.maximum(p-y,y-p-n+1)).clip(0);k=np.clip(d/10,0,1)[...,None];b=b*(1-k)+np.stack([nd.gaussian_filter(b[...,i],n/22) for i in range(3)],-1)*k
    s=c[2]*n;u,v=c[0]*n+p-s/2,c[1]*n+p-s/2;return Image.fromarray(b.clip(0,255).astype('uint8')).resize((n,n),Image.LANCZOS,(max(u,0),max(v,0),min(u+s,n+2*p),min(v+s,n+2*p)))
def square(f,n,tile,ring,name,out,round_):
    im=Image.open(f).convert('RGB');a,b=VIEW.get(n,OPEN);q=even(view(im,a,N));frame(q,256,tile,None).save(f'{out}/{name}.png',optimize=True)
    if round_: disc(even(view(im,b or a,N),.46,.92,1.7)/1.34*1.06,112 if ring is None else 128,ring,.0).save(f'{out}/{round_}.png',optimize=True)
# лица жителей на листе: глаз = (левый угол, верх века, правый угол, низ века), рот = (левый угол, середина линии губ, правый угол), насколько открыт
FACE=dict(
 talk_miron=dict(eyes=(((450,466),(481,443.5),(508.5,455)),466.5,((561,446),(566,437),(574,428),(587,423.5),(602,427.5),(617,437)),447),mouth=((524,554.5),(553,552),(585,544.5)),gap=15),
 glad_miron=dict(eyes=(((1465,412.5),(1480,405),(1499,400),(1512,403.5),(1520,410.5),(1526,418.5)),420,((1571,421),(1591,409.5),(1618,430)),430),mouth=((1520,504.5),(1552,511.5),(1575,508.5)),gap=13))
S=2   # деформация считается вдвое крупнее листа
def para(p,x):
    """плавная дуга через точки: три дают параболу, больше идут подряд без выбросов"""
    if len(p)>3: q=np.array(p,float);return PchipInterpolator(q[:,0],q[:,1],extrapolate=False)(np.clip(x,q[0,0],q[-1,0]))
    (a,u),(b,v),(c,w)=p;return u*(x-b)*(x-c)/((a-b)*(a-c))+v*(x-a)*(x-c)/((b-a)*(b-c))+w*(x-a)*(x-b)/((c-a)*(c-b))
def take(a,y,x): return np.stack([nd.map_coordinates(a[...,i],(y,x),order=1,mode='nearest') for i in range(a.shape[-1])],-1)
def shut(a,f,x0,y0):
    """веки закрыты: кожа верхнего века тянется вниз, линия ресниц ложится почти на нижнее веко"""
    h,w=a.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(float);x=X/S+x0;y=Y/S+y0;src=y.copy();shade=np.ones((h,w))
    for up,low in((f['eyes'][0],f['eyes'][1]),(f['eyes'][2],f['eyes'][3])):
        L,R=up[0][0],up[-1][0];c=(L+R)/2;k=np.clip(1-((x-c)/((R-L)/2))**2,0,1);yu=para(up,x);yl=np.maximum(para((up[0],(c,low),up[-1]),x),yu);H=(R-L)*.24;t=(R-L)*.045
        yc=yu-H*(.35+.65*k);to=yu+(yl-yu)*.86;on=(x>L)&(x<R)
        # выше ресниц: [yc, yu-t] растянуть до [yc, to-t]; сами ресницы один к одному; ниже: кожа под глазом подтянута вверх
        m=on&(y>yc)&(y<=to-t);src[m]=(yc+(y-yc)*(yu-t-yc)/np.maximum(to-t-yc,.01))[m];shade[m]=(1-.13*np.clip((y-yc)/np.maximum(to-yc,.01),0,1)*k)[m]
        m=on&(y>to-t)&(y<=to+t*.9);src[m]=(y-to+yu)[m]
        g=(R-L)*.20;m=on&(y>to+t*.9)&(y<yl+g);src[m]=(yl+t*.9+(y-to-t*.9)*(g-t*.9)/np.maximum(yl+g-to-t*.9,.01))[m]
    return take(a,(src-y0)*S,X)*np.dstack([shade]*3+[np.ones((h,w))])
def say(a,f,x0,y0,k):
    """рот открыт: всё ниже линии губ уходит вниз и сжимается к подбородку, в щели тёмный рот, зубы и язык"""
    h,w=a.shape[:2];Y,X=np.mgrid[0:h,0:w].astype(float);x=X/S+x0;y=Y/S+y0;p=f['mouth'];L,R=p[0][0],p[2][0];c=(L+R)/2;hw=(R-L)/2;u=np.clip(1-((x-c)/(hw*.94))**2,0,1);D=f['gap']*k;gap=D*u**.75;m=para(p,x)
    far=D*.45*np.exp(-((x-c)/(hw*1.5))**2);d=y-m-gap;R0=hw*2.1;fall=np.where(d>0,np.clip(1-d/R0,0,1)**2*(3-2*np.clip(1-d/R0,0,1)),0);side=np.clip(d/(hw*.6),0,1);s=(gap*(1-side)+np.maximum(gap,far)*side)*fall
    o=take(a,(np.where(d>0,y-s,y)-y0)*S,X);v=np.clip((y-m)/np.maximum(gap,.01),0,1);hole=np.clip((np.minimum(y-m,m+gap-y)+.35)/.9,0,1)*(gap>.6)
    q=np.array([.17,.045,.045])*(1-v[...,None])+np.array([.36,.10,.09])*v[...,None];tongue=np.exp(-((x-c)/(hw*.5))**2)*sm(.55,.95,v);q=q+(np.array([.66,.27,.24])-q)*(tongue*.75)[...,None]
    teeth=sm(.0,.06,v)*sm(.36,.27,v)*sm(1,.72,np.abs(x-c)/(hw*.94))*(D>7);q=q+(np.array([.84,.77,.68])*(.72+.28*u[...,None])-q)*(teeth*.92)[...,None]
    o[...,:3]=o[...,:3]*(1-hole[...,None])+q*hole[...,None];o[...,3]=np.maximum(o[...,3],hole);return o
def half(a,j):
    """половина листа там же, где стоял снимок с модели"""
    c=Image.new('RGBA',(1120,1120));q=Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'));q=q.crop((1024*j,0,1024*j+1024,1152));c.paste(q,(48,-32));p=np.asarray(c,float)/255;p[...,:3]*=p[...,3:]
    p=np.stack([np.asarray(Image.fromarray(p[...,i].astype('f4')).resize((800,800),Image.LANCZOS)) for i in range(4)],-1).clip(0,1);p[...,:3]/=np.maximum(p[...,3:],1e-3);return p.clip(0,1)
def lined(p):
    """тонкий тёмный контур своего цвета: фигура не теряется на светлом месте"""
    A=p[...,3];k=nd.gaussian_filter(nd.maximum_filter(A,5),1.1).clip(0,1);f=lambda q:nd.gaussian_filter(q,7);c=np.stack([f(p[...,i]*A)/np.maximum(f(A),.02) for i in range(3)],-1)*.24+np.array([.03,.03,.045]);o=np.maximum(k*.85,A);q=(p[...,:3]*A[...,None]+c*(o-A)[...,None])/np.maximum(o,1e-3)[...,None]
    return Image.fromarray((np.dstack([q,o]).clip(0,1)*255+.5).astype('uint8'))
def box(a,b):
    d=np.abs(np.asarray(a.convert('RGB'),int)-np.asarray(b.convert('RGB'),int)).max(-1)>10;d=nd.median_filter(d,3);y=np.where(d.any(1))[0];x=np.where(d.any(0))[0];return max(0,x[0]-6)//4*4,max(0,y[0]-6)//4*4,min(800,(x[-1]+10)//4*4),min(800,(y[-1]+10)//4*4)
def fade(im,r=4):
    m=Image.new('L',im.size,0);m.paste(255,(r,r,im.width-r,im.height-r));im=im.copy();im.putalpha(ImageChops.multiply(im.getchannel('A'),m.filter(ImageFilter.GaussianBlur(r*.5))));return im
def villager(n,out):
    sheet=np.asarray(Image.open(f'{HERE}/painted/v_{n}.webp').convert('RGBA'),float)/255;rows=[]
    for j,pose in enumerate(('talk','glad')):
        k=f'{pose}_{n}';f=FACE[k];pts=[p for p in(*f['eyes'][0],*f['eyes'][2],*f['mouth'])];x0=int(min(p[0] for p in pts))-60;x1=int(max(p[0] for p in pts))+60;y0=int(min(p[1] for p in pts))-50;y1=int(max(p[1] for p in pts))+110
        part=np.asarray(Image.fromarray((sheet[y0:y1,x0:x1]*255).astype('uint8')).resize(((x1-x0)*S,(y1-y0)*S),Image.BICUBIC),float)/255
        def put(q): s=sheet.copy();s[y0:y1,x0:x1]=q.reshape(y1-y0,S,x1-x0,S,4).mean((1,3));return lined(half(s,j))
        base=put(part);base.save(f'{out}/{k}.png',optimize=True);v=dict(blink=put(shut(part,f,x0,y0)),half=put(say(part,f,x0,y0,.5)),wide=put(say(part,f,x0,y0,1.)))
        eyes=box(base,v['blink']);p,q=box(base,v['half']),box(base,v['wide']);mouth=(min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3]))
        for i,r in(('blink',eyes),('half',mouth),('wide',mouth)): fade(v[i].crop(r)).save(f'{out}/{k}_{i}.png',optimize=True)
        rows.append('            { "%s", new[] { %s } },'%(k,', '.join('new Vector4(%.4ff, %.4ff, %.4ff, %.4ff)'%((r[0]+r[2])/1600,1-(r[1]+r[3])/1600,(r[2]-r[0])/800,(r[3]-r[1])/800) for r in(eyes,mouth))))
        if j==0: portrait(n,half(sheet,0),out)
    return rows
# лицо жителя в квадрате: середина x, y и сторона в долях картинки talk_X
HEAD=dict(miron=(.515,.415,.56))
def portrait(n,p,out):
    a=np.pad(p,((240,240),(240,240),(0,0)));x,y,s=HEAD[n];x,y,s=x*800+240,y*800+240,s*800;im=Image.fromarray((a*255+.5).astype('uint8')).crop((int(x-s/2),int(y-s/2),int(x+s/2),int(y+s/2))).resize((N,N),Image.LANCZOS);p=np.asarray(im,float)/255;A=p[...,3:]
    back,left,right,rim=(rgb(c) for c in LOOK[n]);Y,X=np.mgrid[0:N,0:N]/N;f=fog(N,sum(map(ord,n)));b=back*(1.05-.35*np.hypot(X-.5,Y-.45))[...,None]+left*(sm(.6,-.05,X)*(.3+.9*f)*.55)[...,None]+right*(sm(.4,1.05,X)*(.3+.9*np.roll(f,N//3,1))*.55)[...,None]
    b=b*(1-.45*nd.gaussian_filter(A[...,0],34))[...,None];g=np.random.default_rng(len(n)*7)
    for _ in range(8): u,v=g.random(2)*N;r=g.uniform(1.6,3.6);b=b+rim*(np.exp(-((X*N-u)**2+(Y*N-v)**2)/(2*r*r))*g.uniform(.4,.9))[...,None]
    q=even(Image.fromarray(((p[...,:3]*A+b.clip(0,1)*(1-A)).clip(0,1)*255+.5).astype('uint8')),.38);frame(q).save(f'{out}/folk_{n}.png',optimize=True)
if __name__=='__main__':
    out=sys.argv[1];who=sys.argv[2:];os.makedirs(out,exist_ok=True);has=lambda p,n:(not who or n in who) and os.path.exists(f'{HERE}/painted/{p}_{n}.webp');rows=[]
    for n in BOSS:
        if has('b',n): square(f'{HERE}/painted/b_{n}.webp',n,4,0xF0584A,'boss_'+n,out,'lord_'+n)
    for n in PETS:
        if has('t',n): square(f'{HERE}/painted/t_{n}.webp',n,PETS[n][1],None,'pet_'+n,out,'mug_'+n if n in('cub','fire') else None)
    for n in LOOK:
        if has('v',n): rows+=villager(n,out)
    print('\n'.join(rows))
