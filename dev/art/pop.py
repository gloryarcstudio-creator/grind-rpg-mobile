"""Насколько герой отделяется от фона: pop.py ИМЯ [ИМЯ…] берёт пары /tmp/shots/ИМЯ_N_a.png (с героем) и _b.png (без него) от tools/c209.js.
Печатает по каждому месту: отрыв (насколько цвет героя далёк от пяти главных цветов вокруг), пестрота фона, его насыщенность и светлота."""
import sys,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2
def lab(c):
    c=np.asarray(c,float)/255;c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92)@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/[.9505,1,1.089];f=np.where(c>.008856,np.cbrt(c),7.787*c+16/116);return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def one(p):
    A,B=(np.asarray(Image.open(p%k).convert('RGB').resize((280,280),1)).astype(float) for k in'ab');d=np.abs(A-B).max(-1)>14;r=(A+4)/(B+4);sh=(r.max(-1)-r.min(-1)<.10)&(r.mean(-1)<.95)
    m=nd.binary_opening(d&~sh,iterations=1);l,n=nd.label(nd.binary_dilation(m,iterations=2));s=nd.sum(m,l,range(1,n+1)) if n else []
    if not len(s) or max(s)<300: return None
    m&=l==1+int(np.argmax(s));ring=nd.binary_dilation(m,iterations=34)&~nd.binary_dilation(m,iterations=2);La,Lb=lab(A),lab(B);bg=Lb[ring];np.random.seed(1);c,k=kmeans2(bg[::3],5,minit='++',seed=1);w=np.bincount(k,minlength=5)/len(k);c=c[w>.06]
    far=np.sqrt(((La[m][:,None]-c[None])**2).sum(-1)).min(1);L=Lb[...,0];sd=np.sqrt(np.maximum(0,nd.uniform_filter(L*L,9)-nd.uniform_filter(L,9)**2))
    return far.mean(),(far<18).mean()*100,sd[ring].mean(),np.hypot(bg[:,1],bg[:,2]).mean(),bg[:,0].mean()
if __name__=='__main__':
    for n in sys.argv[1:]:
        R=[(p,one(p.replace('_a.png','_%s.png'))) for p in sorted(glob.glob(f'/tmp/shots/{n}_*_a.png'))];R=[(p,r) for p,r in R if r]
        if sys.stdout.isatty() or len(sys.argv)==2:
            for p,r in R: print(p[-8:-6],' '.join('%5.1f'%v for v in r))
        print(n,'мест',len(R),'отрыв %.1f, сливается %.0f%% тела, пестрота %.1f, насыщенность %.0f, светлота %.0f'%tuple(np.mean([r for _,r in R],0)))
