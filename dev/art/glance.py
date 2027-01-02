"""живые глаза зверей (версия 384): радужка, зрачок, белок и веки рисуются на листе точка за точкой, а не цветом редких вершин.
maw.orb записывает каждый глаз в r.eyes, emdl.write_model кладёт их в models/skin/eyes/ИМЯ.json, kit.tile красит."""
import json,os
import numpy as np
from scipy.spatial import cKDTree
HERE=os.path.dirname(os.path.abspath(__file__));DIR=HERE+'/models/skin/eyes'
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
mix=lambda a,b,t:a+(b-a)*np.asarray(t,float)[...,None]
rgb=lambda h:np.array([h>>16&255,h>>8&255,h&255])/255. if np.ndim(h)==0 else np.asarray(h,float)
def note(r,**k):
    """запомнить глаз"""
    if not hasattr(r,'eyes'): r.eyes=[]
    r.eyes.append({a:(b.tolist() if isinstance(b,np.ndarray) else b) for a,b in k.items()})
def save(n,eyes):
    os.makedirs(DIR,exist_ok=True);f=f'{DIR}/{n}.json'
    if eyes: json.dump(eyes,open(f,'w'))
    elif os.path.exists(f): os.remove(f)
def load(n): f=f'{DIR}/{n}.json';return json.load(open(f)) if os.path.exists(f) else []
def clear(v,eyes):
    """насколько место далеко от глаз: 0 у самого глаза, 1 дальше 1.9 радиуса. Тени в глазнице мягкие, без чёрного кольца"""
    k=np.ones(len(v))
    for e in eyes: k=np.minimum(k,sm(1.25,1.95,np.linalg.norm(v-np.array(e['c']),axis=1)/e['rad']))
    return k
def polar(e,p):
    """точки листа в осях глаза: вбок и вверх в градусах, расстояние в радиусах. Модель в файле отражена по x"""
    d=((p*[-1,1,1])-np.array(e['c']))@np.array(e['T'])/e['rad'];l=np.linalg.norm(d,axis=1);return np.degrees(np.arcsin(np.clip(d[:,0]/np.maximum(l,1e-6),-1,1))),np.degrees(np.arctan2(d[:,1],d[:,2])),l
def parts(eyes,P,T,cp,cnt,C,lid=None):
    """куски модели: 1 глазное яблоко, радужка и зрачок, 2 блик, 3 верхнее веко, 4 нижнее. Второй ответ: чей глаз"""
    k=np.zeros(cnt,int);own=np.zeros(cnt,int);pts=[None]*cnt;o=np.argsort(cp,kind='stable');b=np.searchsorted(cp[o],np.arange(cnt+1));al=np.round(C[:,3])
    for j,e in enumerate(eyes):
        a,f,l=polar(e,P)
        for i in range(cnt):
            v=np.unique(T[o[b[i]:b[i+1]]])
            if lid is not None and lid[v].mean()>.9 and (al[v]==251).mean()>.9: continue          # ресницы (tots.py)
            if lid is not None and lid[v].mean()>.9:          # верхнее веко сидит на своей кости
                if l[v].max()<1.5: k[i]=3;own[i]=j
                continue
            if len(v)<5 or l[v].min()<.90 or l[v].max()>1.20: continue
            if l[v].max()<1.10 and len(v)<40 and np.ptp(a[v])<50 and np.ptp(f[v])<50 and np.abs(C[v,:3].astype(float).std(1)).max()<3 and C[v,:3].min()>120: k[i]=2          # блик белый
            elif l[v].max()<1.062: k[i]=1
            else: k[i]=3 if f[v].mean()>0 else 4
            own[i]=j
    return k,own
def hairs(a,f,n=34.):
    """тонкие волоски на веке, от ресниц к брови"""
    return np.sin(np.radians(a)*n+1.7*np.sin(np.radians(f)*5.3+a*.09))*.5+np.sin(np.radians(a)*n*2.3+f*.11)*.5
noise_=lambda p:np.sin(p[:,0]*310+2*np.sin(p[:,1]*190))*np.sin(p[:,1]*270+1.5*np.sin(p[:,2]*230))
def iris(e,a,f):
    """цвет открытого глаза по направлению"""
    R=e.get('disc',46.);I=rgb(e['iris']);W=rgb(e['white']) if e['white'] is not None else I*.30;pr=e['pupil'];r=np.hypot(a,f)/R;n=np.arctan2(f,a);up=f/R
    ray=.5+.5*np.sin(n*23+1.3*np.sin(n*7+.6)+r*2.)*np.cos(n*41+r*3.)
    light=np.clip(I*1.45+np.array([.10,.10,.06]),0,1);deep=np.clip(I*np.array([.50,.42,.46]),0,1)
    c=mix(np.tile(deep,(len(a),1)),np.tile(np.clip(I*1.05,0,1),(len(a),1)),sm(.55,-.30,up));c=mix(c,np.tile(light,(len(a),1)),sm(.05,-.62,up)*sm(.98,.70,r)*.85)
    c=c*(1+.26*(ray-.5)*sm(.35,.60,r)*sm(1.,.80,r))[:,None];c=mix(c,np.tile(I*.20,(len(a),1)),sm(.80,.99,r)*.88)          # тёмный ободок
    q=np.hypot(a/pr[0],f/pr[1]);c=mix(c,np.tile([.035,.022,.030],(len(a),1)),sm(1.10,.94,q))
    low=np.exp(-((np.hypot(a/pr[0],(f+1.)/pr[1])-.80)/.16)**2)*sm(-.35,-.9,np.sin(n));c=c+(I*.30)[None]*(low*(q<1))[:,None]          # отсвет снизу в зрачке
    w=W*(1-.42*sm(12,52,f)-.20*sm(34,80,np.abs(a)))[:,None]*np.array([1.,.985,.97]);return np.clip(mix(c,w,sm(.985,1.045,r)),0,1)
def coat_(e,p,o,c1,fur):
    """цвет шерсти вокруг глаза, сверху и снизу"""
    l=np.linalg.norm(p*[-1,1,1]-np.array(e['c']),axis=1)/e['rad'];y=(p[:,1]-e['c'][1])/e['rad'];R=[]
    for s in(1,-1): f=fur&(l<2.1)&(l>1.3)&(y*s>.35);R.append(np.median(o[f],0) if f.sum()>20 else rgb(e['lid']))
    a,b=R[0].mean(),R[1].mean();R[0]=R[0]+(R[1]-R[0])*.45*(a<b*.75);return R          # под нависшей бровью темно, веко берёт цвет и со щеки
def paint(eyes,p,o,c1,ct,kind,own,al,n=''):
    """перекрасить точки листа у глаз. ct: кусок каждой точки"""
    o=o.copy();k=kind[ct];w=own[ct];fur=(k==0)&(al>=236)
    for j,e in enumerate(eyes):
        top,low=coat_(e,p,o,c1,fur);owl=n.endswith('owl');top=rgb(e['lid']) if owl else top          # у совы вокруг глаз лицевой диск из перьев, его не трогаем, веко своего цвета
        lash=np.clip(np.minimum(top,low)*np.array([.26,.20,.24]),0,1)+.015
        g=(k==1)&(w==j);a,f,_=polar(e,p[g]);o[g]=iris(e,a,f)
        g=(k==2)&(w==j);o[g]=1.
        g=(k==3)&(w==j);a,f,_=polar(e,p[g]);v=f-(e['open']+e['frown']*a*e['s']/60);h=1+.07*hairs(a,f)+.05*noise_(p[g]);c=top*(np.interp(v,(0,14,40,62,72,95),(.86,.97,1.0,.92,.78,.82))*h*(1-.16*sm(40,78,np.abs(a))))[:,None];o[g]=mix(np.clip(c,0,1),np.tile(lash,(g.sum(),1)),sm(e.get('lash',16.),e.get('lash',16.)*.62,v))
        g=(k==4)&(w==j);a,f,_=polar(e,p[g]);v=-e['under']-f;c=low*(np.interp(v,(0,10,40),(.92,1.,.96))*(1+.05*hairs(a,f)))[:,None];o[g]=mix(np.clip(c,0,1),np.tile(lash,(g.sum(),1)),sm(5.,2.2,v)*.85)
        l=np.linalg.norm(p*[-1,1,1]-np.array(e['c']),axis=1)/e['rad'];g=fur&(l<(1.8 if e.get('rim') else 1.2 if owl else 1.75));y=(p[g,1]-e['c'][1])/e['rad'];b=mix(np.tile(low,(g.sum(),1)),np.tile(top,(g.sum(),1)),sm(-.7,.7,y))          # вокруг глаза обычная шерсть, у самого края тонкая тёмная кромка
        o[g]=mix(o[g],b*(.97+.06*noise_(p[g]))[:,None],sm(1.70,1.28,l[g])*(0. if owl else .9 if e.get('fine') else .45));o[g]=mix(o[g],np.tile(rgb(e['rim']),(g.sum(),1))*(.93+.06*np.sin(18*np.arctan2(y,(p[g,0]*-1-e['c'][0])/e['rad']))-.16*sm(.35,1.1,y))[:,None],sm(1.75,1.35,l[g])*.85) if e.get('rim') else o[g];o[g]=mix(o[g],np.tile(lash,(g.sum(),1)),sm(1.17,1.03,l[g])*.85)
    return o
LIVE=('pet_cub','pet_pup','pet_fawn','pet_owl','pet_fire','pet_stone','pet_drake','pet_mosol','wolf','snowwolf','deer','paledeer','boar','rabbit','goat','ram','ashgoat','hound','camel','courser','bear','dragon','king','sheep','hedgehog','grouse','snowowl','sandowl','ashowl','graveowl')          # у кого глаза рисуются на листе
def ease(a,m,rig,eyes,path):
    """тени в вершинах: у глаз из LIVE глазница не чернеет, её рисует paint. Заодно глаза записываются для росписи"""
    n=os.path.basename(path).split('.')[0]
    if not eyes: return a
    eyes=[dict(e) for e in eyes]
    for e in eyes:          # зверя после сборки могли увеличить (совы, рябчик): глаз едет за своей костью
        b='LidsL' if e['s']>0 else 'LidsR'
        if b in rig.names: p=np.asarray(rig.pos[rig.names.index(b)],float);k=p[1]/e['c'][1];e.update(c=(p*1.).tolist(),rad=e['rad']*k) if abs(k-1)>.01 else None
    L=[i for i,x in enumerate(rig.names) if x in('LidsL','LidsR')]
    if n in LIVE and L:          # веко в вершинах светлее: роспись поднимает цвет не больше чем вдвое
        g=(m.w[:,L].sum(1)>.5)[m.f].all(1)&~(np.abs(np.asarray(m.em if np.ndim(m.em)<2 else m.em.max(1))-4.2/255)<1e-4);m.fc=m.fc.copy();m.fc[g]=np.maximum(m.fc[g],.5)
        if m.cc is not None: m.cc=m.cc.copy();m.cc[g]=np.maximum(m.cc[g],.5)
    save(n,eyes);return 1-(1-a)*clear(m.v,eyes) if n in LIVE else a
