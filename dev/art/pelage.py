"""Меховой воротник с нарисованной шерстью (версия 363). Валик вокруг шеи гладкий, а клоки на нём нарисованы на плашке листа (skins.py), по краю торчат настоящие.
coat(...) лепит, tile(...) рисует плашку, place(...) говорит, какое место плашки у точки валика."""
import json,os,numpy as np
from PIL import Image,ImageDraw
TILES=5;TOP,SPAN=205.,310.          # сколько раз плашка повторяется вокруг шеи; с какого угла сечения начинается и сколько градусов охватывает
def centre(g,a):
    c,ra=g['c'],g['ra'];a=np.asarray(a,float)[...,None];C,S=np.cos(a),np.sin(a)
    return np.array(c)+np.concatenate([C*ra[0],-g['drop']*np.maximum(0,S)**1.6+g['back']*np.maximum(0,-S)-g['slope']*np.abs(C)**3,S*ra[1]],-1)
def thick(g,a): return g['w']*(1+.16*np.maximum(0,np.sin(a)))
def place(g,p):
    """точка валика: доля окружности (0…1), угол сечения в градусах и расстояние до его середины в толщинах"""
    c,ra=g['c'],g['ra'];a=np.arctan2((p[:,2]-c[2])/ra[1],(p[:,0]-c[0])/ra[0])
    for _ in range(3): o=p-centre(g,a);e=np.c_[np.cos(a),np.zeros(len(a)),np.sin(a)];x=np.c_[-np.sin(a),np.zeros(len(a)),np.cos(a)];a=a+(o*x).sum(1)/(np.array(ra).mean()+(o*e).sum(1))
    o=p-centre(g,a);h=thick(g,a);r=(o*e).sum(1)/h/.92;y=o[:,1]/h/.88;s=np.degrees(np.arctan2(y,r));s=np.where(s<TOP-SPAN-5,s+360,s);return (a/(2*np.pi))%1.,s,np.hypot(r,y)
def tile(W,H,cool=False,seed=5,K=3,rows=10,num=7,long=(2.1,2.8),fat=(.78,1.0),sway=.34,curl=.75,hairs=26,twist=False,soft=0.):
    """плашка: шерсть бежит от шеи (верх) наружу и вниз. Ряды клоков, как черепица, но каждый из кривых штрихов: корень в тени, конец светлый. По ширине смыкается сама с собой.
    Возвращает множитель цвета со средним около 1"""
    w,h=W*K,H*K;rng=np.random.default_rng(seed);im=Image.new('RGB',(w,h),tuple(int(v*136) for v in((.62,.67,.76) if cool else (.60,.53,.51))));d=ImageDraw.Draw(im);deep=np.array([.62,.67,.76] if cool else [.60,.53,.51]);pale=np.array([1.24,1.25,1.25] if cool else [1.32,1.30,1.27]);deep=deep+(pale-deep)*soft*.62
    u=np.linspace(0,1,9)
    def brush(x,y,an,L,wd,bend,tone,k0,k1):
        """один штрих: сужается к концу, светлеет от корня"""
        ang=an+(bend*np.sin(u*4.4+.3)*.62 if twist else bend*u);px=x+np.cumsum(np.r_[0,np.sin(ang[1:])])*L/8;py=y+np.cumsum(np.r_[0,np.cos(ang[1:])])*L/8;q=wd*np.clip(np.sin(np.pi*np.clip(u*.80+.16,0,1))**.8,.06,1)*np.where(u>.94,.25,1)
        for j in range(8):
            t=k0+(k1-k0)*(j+.5)/8;c=deep+(pale-deep)*np.clip(t,0,1)**.85;c=tuple(int(v) for v in np.clip(c*tone*128,0,255));nx,ny=np.cos(ang[j]),-np.sin(ang[j]);mx,my=np.cos(ang[j+1]),-np.sin(ang[j+1])
            for sh in(-w,0,w): d.polygon([(px[j]-nx*q[j]+sh,py[j]-ny*q[j]),(px[j]+nx*q[j]+sh,py[j]+ny*q[j]),(px[j+1]+mx*q[j+1]+sh,py[j+1]+my*q[j+1]),(px[j+1]-mx*q[j+1]+sh,py[j+1]-my*q[j+1])],fill=c)
    for r in range(rows+1,-2,-1):          # снизу вверх: верхние клоки ложатся на нижние
        for i in range(num):
            x=(i+.5*(r%2)+rng.uniform(-.22,.22))/num*w;y=(r-.55+rng.uniform(-.20,.20))/rows*h;L=h/rows*rng.uniform(*long);an=sway*np.sin(2*np.pi*x/w+r*.9)+rng.normal()*.16*min(1,sway*3);bend=rng.uniform(-curl,curl);tone=rng.uniform(.88,1.08);wide=w/num*rng.uniform(*fat)
            for b in range(11):          # тень под клоком
                f=rng.uniform(-1,1);brush(x+f*wide*.62,y+L*.10,an+f*.04,L*(1.02-.30*abs(f)),w/num*.10,bend*(1+.3*f),.80,.0,.22)
            for b in range(9): f=(b+.5)/9*2-1;brush(x+f*wide*.52,y,an-f*.10,L*(.96-.34*abs(f)**1.5),w/num*.13,bend*(1+.25*f),tone,.10,.66-.14*abs(f))          # тело клока, чтобы между штрихами не было дыр
            n=hairs
            for b in np.argsort(rng.random(n)):          # сам клок: штрихи сходятся к острию
                f=(b+.5)/n*2-1;brush(x+f*wide*.60,y,an-f*.17+rng.normal()*.04,L*(1-.34*abs(f)**1.5)*rng.uniform(.84,1.04),w/num*rng.uniform(.030,.070),bend*(1+.25*f)+rng.normal()*.10,tone*rng.uniform(.84,1.12),.02+.16*rng.random(),.62+.38*rng.random()*(1-.3*abs(f)))
    a=np.asarray(im.resize((W,H),Image.LANCZOS),float)/128.;return a/a.mean()
def note(name,kind,g):
    """записывает для skins.py, где на герое лежит плашка"""
    d=os.environ.get('OUT','models')+'/skin';os.makedirs(d,exist_ok=True);f=f'{d}/pelt_{name}.json';a=json.load(open(f)) if os.path.exists(f) else {};a={k:v for k,v in a.items() if isinstance(v,dict)};a[kind]=g;json.dump(a,open(f,'w'))
# ---------- борода одним куском ----------
A0,A1,V0,V1=-1.12,1.12,-.24,1.06          # какой кусок бороды (поперёк и вдоль) занимает плашка
def on_beard(g,a,v,h=0.):
    """точка на поверхности бороды, как kin.pelt"""
    a,v,h=[np.asarray(x,float) for x in np.broadcast_arrays(a,v,h)];k=np.linspace(0,1,len(g['W']));f=lambda A:np.interp(v,k,A);t=np.radians(np.clip(a,-1.15,1.15)*88);d=np.stack([np.sin(t),0*t,np.cos(t)],-1);y=(1.596+.060*np.abs(a)**2.2)*(1-v)+g['yr']*v
    return np.stack([d[...,0]*f(g['W']),y,f(g['Z'])+d[...,2]*f(g['D'])],-1)+d*h[...,None]
def place_beard(g,p):
    v=np.clip((1.606-p[:,1])/(1.606-g['yr']),-.3,1.1);k=np.linspace(0,1,len(g['W']))
    for _ in range(6): f=lambda A:np.interp(v,k,A);a=np.degrees(np.arctan2(p[:,0]/f(g['W']),np.maximum((p[:,2]-f(g['Z']))/f(g['D']),.02)))/88;top=1.596+.060*np.abs(a)**2.2;v=np.clip((top-p[:,1])/(top-g['yr']),-.4,1.2)
    return a,v,np.linalg.norm(p-on_beard(g,a,v),axis=1)
def beard(r,name,yr,W,Z,D,col,K=26,n=34,fat=.017,relief=.011):
    """сплошная борода: широкие волны прядей вылеплены мягко, волоски нарисованы на плашке по тем же волнам"""
    from tailor import web,rgb
    g=dict(yr=yr,W=list(W),Z=list(Z),D=list(D));note(name,'beard',g);G=[];O=[];sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));a=np.linspace(-1.06,1.06,n)
    for v in np.linspace(-.20,1.03,K):
        h=-.006+(fat+.006)*sm(-.20,.22,v)*(1-.25*v)+relief*(.5*np.sin(a*9+2.2*np.sin(v*5+a*2)+1.)+.35*np.sin(a*17-v*6)+.3*np.sin(a*5-v*11))*sm(-.05,.30,v)*(1-.35*v)-.012*sm(.90,1.06,np.abs(a));F=on_beard(g,a,np.full(n,v),h);b=F[::-1][2:-2:3].copy();c=F.mean(0);back=on_beard(g,np.array([0.]),np.array([v]),np.array([-.055]))[0];b[:,2]=np.minimum(b[:,2],back[2])-.004;b[:,0]*=.86;G.append(np.vstack([F,b]));O.append([0,c[1],(c[2]+back[2])/2])
    return web(r,G,rgb(col),'Head',O)
def strokes(W,H,cool=False): return tile(W,H,cool,seed=11,rows=6,num=6,long=(2.9,4.2),fat=(.86,1.2),sway=.10,curl=1.05,hairs=46,twist=True,soft=.95)
def coat(r,name,c,ra,w,cols,b='Chest',L=.088,W=.0100,seed=3,drop=.050,back=.035,slope=-.03,K=40,n=18,more=1.):
    """воротник: гладкий бугристый валик под плашку и настоящие клоки по верхнему и нижнему краю. cols — (корень, середина, конец) для клоков; валик цвета середины"""
    import tailor as TL
    from tailor import M,web,wrow,unit,rgb
    V=lambda *q:np.array(q,float);Y=V(0,1,0);g=dict(c=[float(v) for v in c],ra=[float(v) for v in ra],w=float(w),drop=drop,back=back,slope=slope);note(name,'ring',g)
    rng=np.random.default_rng(seed);ph=rng.uniform(0,6.28,6);ctr=lambda a:centre(g,np.array([a]))[0]
    def at(a,s,h=0.):
        bump=.085*np.sin(7*a+ph[0]+2.1*np.sin(s*2+ph[1]))*np.sin(s*3.+ph[2]+a*2)+.055*np.sin(13*a+ph[3]-s*4)+.030*np.sin(19*a+ph[4]+s*7)
        return ctr(a)+(V(np.cos(a),0,np.sin(a))*np.cos(s)*.92+Y*np.sin(s)*.88)*(thick(g,a)*(1+bump*(s>-1.6))+h)
    A=np.linspace(0,2*np.pi,K,endpoint=False);q=np.arange(n)*2*np.pi/n-np.pi/2;G=[[at(a,s if s<=np.pi else s-2*np.pi) for s in q] for a in A];base=np.mean([rgb(x[1])*.55+rgb(x[2])*.45 for x in cols],0)
    core=web(r,G,base,b,[ctr(a) for a in A],rows=True);U=np.array([0,.36,.72,1.]);SH=np.array([.85,1.,.62,.04]);PR=((-1.,0.),(0.,.40),(1.,0.));F=[];vs=[];fs=[];ns=[];cc=[];z=0
    for i in range(3):
        for j in range(3): a_,b_=i*3+j,i*3+(j+1)%3;F+=[[a_,b_,b_+3],[a_,b_+3,a_+3]]
    # ряды клоков: угол сечения, сколько их, длина, насколько приподняты
    for s0,num,ln,lift,fat,lum in((116,26,.62,.42,1.45,1.),(84,30,.78,.28,1.35,1.04),(40,20,.90,.14,1.1,1.06),(-4,24,1.0,.14,1.1,1.10),(-38,30,1.05,.18,1.15,1.18),(-62,26,1.0,.10,1.15,1.16)):
        num=int(num*more)
        for i in range(num):
            a=2*np.pi*(i+rng.uniform(-.35,.35))/num;s=np.radians(s0+rng.uniform(-10,10));e=V(np.cos(a),0,np.sin(a));N=unit(e*np.cos(s)+Y*np.sin(s));X=np.cross(e,Y);sw=.40*np.sin(3*a+ph[0]+s)+rng.normal()*.20;l0=L*ln*rng.uniform(.75,1.2);P3=cols[int(rng.integers(len(cols)))];tone=rng.uniform(.95,1.06)*lum
            for j in(-1,0,1):
                sj=sw+j*.20+rng.normal()*.05;l=l0*(1-.20*abs(j))*rng.uniform(.88,1.08);w_=W*fat*rng.uniform(.85,1.2);up=rng.uniform(.5,1.3)*lift;C=[];h=thick(g,a)
                for u in U: su=max(s-l*u/h,min(s,-1.25));C.append(at(a,su,-.006+.012*u+l*up*u*u)+X*((j*.9*W)+sj*l*u)-Y*(.10*l*u*u))
                C=np.array(C);dd=unit(C[-1]-C[0]);S_=unit(np.cross(dd,N));
                for u,x,c_ in zip(U,SH,C):
                    col=rgb(P3[0])+(rgb(P3[1])-rgb(P3[0]))*min(1,u*2) if u<.5 else rgb(P3[1])+(rgb(P3[2])-rgb(P3[1]))*(u*2-1);n_=unit(c_-ctr(a))
                    for px,py in PR: vs.append(c_+S_*px*x*w_+N*py*x*w_);ns.append(unit(S_*px*.16+n_+Y*.15));cc.append(col*tone)
                fs+=[[y+z for y in k] for k in F];z+=12
    vs=np.array(vs);fs=np.array(fs);ns=np.array(ns);cc=np.clip(np.array(cc),0,1);x=vs[fs];nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]);ce=x.mean(1)-vs.reshape(-1,3,3).mean(1)[fs.min(1)//3];flip=(nn*ce).sum(1)<0;fs[flip]=fs[flip][:,::-1]
    return [core,M(vs,fs,cc[fs].mean(1),wrow(r,len(vs),b),None,80,ns[fs],cc[fs])]
if __name__=='__main__':
    o=Image.new('RGB',(1500,760),(40,36,44))
    for i,(f,c,b,z) in enumerate(((tile,(.55,.52,.49),0,(200,300)),(tile,(.70,.77,.86),1,(200,300)),(strokes,(.76,.84,.93),1,(300,360)))):
        t=f(*z,bool(b));z=np.clip(t*np.array(c)*.9,0,1);o.paste(Image.fromarray((z*255).astype(np.uint8)).resize((480,720),1),(10+i*495,10))
    o.save('/tmp/shots/tile.jpg',quality=92)
