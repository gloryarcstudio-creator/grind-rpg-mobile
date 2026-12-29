"""Насколько враг отличается цветом от земли под ним. Снимки делает c156.js: python blend.py ИМЯ враг…
Сверху те, кого видно хуже всех. «Похожих на землю» больше четверти: врага пора перекрасить."""
import sys
from PIL import Image
import numpy as np
from PIL import ImageCms
T=ImageCms.buildTransform(ImageCms.createProfile('sRGB'),ImageCms.createProfile('LAB'),'RGB','LAB')
def conv(i):return ImageCms.applyTransform(i,T)
def sgn(x):return ((x.astype(np.int16)+128)%256)-128
N=sys.argv[1]
rows=[]
for i in sys.argv[2:]:
    a=np.asarray(Image.open(f'/tmp/shots/{N}_{i}.jpg').convert('RGB').resize((240,210))).astype(np.int16)
    b=np.asarray(Image.open(f'/tmp/shots/{N}_{i}_0.jpg').convert('RGB').resize((240,210))).astype(np.int16)
    # тень: все каналы темнеют примерно одинаково
    y,x=np.mgrid[0:210,0:240]
    near=(abs(x-120)<62)&(abs(y-100)<62)
    d=abs(a-b).max(-1)
    r=(a+4)/(b+4)
    shade=(r.max(-1)<.93)&((r.max(-1)-r.min(-1))<.16)
    body=(d>14)&near&~shade
    La,Lb=[np.asarray(conv(Image.fromarray(q.astype(np.uint8)))).astype(np.int16) for q in (a,b)]
    ga=[La[...,0]*100/255,sgn(La[...,1]),sgn(La[...,2])];gb=[Lb[...,0]*100/255,sgn(Lb[...,1]),sgn(Lb[...,2])]
    g=[q[near].mean() for q in gb]
    m=[q[body].mean() for q in ga] if body.sum()>30 else [0,0,0]
    dl=m[0]-g[0];dc=((m[1]-g[1])**2+(m[2]-g[2])**2)**.5
    de=((ga[0]-g[0])**2+(ga[1]-g[1])**2+(ga[2]-g[2])**2)**.5
    rows.append((( (dl**2+dc**2)**.5),i,int(body.sum()),dl,dc,float((de[body]<14).mean()) if body.sum() else 0,[round(v) for v in m],[round(v) for v in g]))
for r in sorted(rows):print(f'{r[1]:13s} dE {r[0]:5.1f}  dL {r[3]:6.1f}  dC {r[4]:5.1f}  похожих на землю {r[5]*100:3.0f}%  точек {r[2]:5d}  тело {r[6]} земля {r[7]}')
