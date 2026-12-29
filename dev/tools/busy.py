"""Сколько мелкой ряби в картинке. Снимки двенадцати мест делает c157.js: python busy.py ИМЯ [ИМЯ…]
Печатает по местам типичную разницу точки с размытой картинкой, чем меньше, тем спокойнее земля и заметнее бойцы. В роликах около 3, у нас было 14, стало 11."""
import sys
from PIL import Image,ImageFilter
import numpy as np
def ripple(p):
    a=Image.open(p).convert('L');w,h=a.size;a=a.resize((360,h*360//w));w,h=a.size;c=a.crop((0,int(h*.20),360,int(h*.88)))
    x=np.asarray(c).astype(np.int16);d=np.abs(x-np.asarray(c.filter(ImageFilter.GaussianBlur(4))).astype(np.int16));H,W=d.shape
    return np.median(d[:H//20*20,:W//20*20].reshape(H//20,20,W//20,20).mean((1,3)))
for n in sys.argv[1:]:
    r=[ripple(f'/tmp/shots/{n}_{i}.jpg') for i in range(12)];print(f'{n:8s}',' '.join(f'{v:5.1f}' for v in r),f'  среднее {np.mean(r):.1f}')
