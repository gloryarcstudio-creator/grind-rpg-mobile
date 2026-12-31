# Живое лицо для разговора: из снимков жителя с закрытыми веками и открытым ртом вырезает только то, что меняется.
# talkface.py ПАПКА_С_ПОРТРЕТАМИ(a, blink, half, wide) ПАПКА_ИКОНОК → talk_ИМЯ_blink|half|wide.png, то же для glad_ИМЯ (радостная поза), и строки для таблицы faces в Talk.cs
import sys, os, glob
import numpy as np
from PIL import Image, ImageChops, ImageFilter
src, out = sys.argv[1:3]
def differs(a, b):
    """прямоугольник, где два снимка заметно расходятся, с запасом и чётными краями"""
    d = ImageChops.difference(a.convert('RGBa').convert('RGB') if 0 else a.convert('RGB'), b.convert('RGB')).convert('L').point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.MedianFilter(3))
    x0, y0, x1, y1 = d.getbbox()
    return max(0, x0 - 6) // 4 * 4, max(0, y0 - 6) // 4 * 4, min(a.width, (x1 + 9) // 4 * 4), min(a.height, (y1 + 9) // 4 * 4)
def fade(im, r=4):
    """края лоскута мягкие, чтобы шов не был виден"""
    m = Image.new('L', im.size, 0); m.paste(255, (r, r, im.width - r, im.height - r)); m = m.filter(ImageFilter.GaussianBlur(r * .5))
    im = im.copy(); im.putalpha(ImageChops.multiply(im.getchannel('A'), m)); return im
LIT = dict(savva=1.25, miron=1.2, toivo=1., marta=.9, zarina=.95, kuzma=.8, rada=.7)
def lit(im, eyes, k):
    """мягкий тёплый свет на лицо под шапкой: светлеют только полутени кожи, зрачки и линии остаются тёмными. Одинаков для всех снимков жителя, иначе лоскуты было бы видно"""
    w, h = im.size; a = np.asarray(im, float) / 255; y, x = np.mgrid[0:h, 0:w]; cx, cy = (eyes[0] + eyes[2]) / 2, (eyes[1] + eyes[3]) / 2 + .0364 * h; L = a[..., :3].mean(-1)
    u = np.exp(-(((x - cx) / (.105 * w)) ** 2 + ((y - cy) / (.085 * h)) ** 2) * .9); t = np.clip((L - .07) / .16, 0, 1); g = u * np.clip(1.15 - L * 1.75, 0, 1) * t * t * (3 - 2 * t) * k
    a[..., :3] = np.clip(a[..., :3] * (1 + g[..., None] * np.array([.80, .70, .62])), 0, 1); return Image.fromarray((a * 255 + .5).astype('uint8'))
for f in sorted(glob.glob(src + '/a/*.png')):
    n = os.path.basename(f); a = Image.open(f).convert('RGBA'); v = {k: Image.open(f'{src}/{k}/{n}').convert('RGBA') for k in ('blink', 'half', 'wide')}; w, h = a.size
    eyes = differs(a, v['blink']); p, q = differs(a, v['half']), differs(a, v['wide']); mouth = (min(p[0], q[0]), min(p[1], q[1]), max(p[2], q[2]), max(p[3], q[3]))
    k = LIT.get(n[5:-4], .8); a = lit(a, eyes, k); v = {i: lit(j, eyes, k) for i, j in v.items()}; a.save(f'{out}/{n}', optimize=True); row = []
    for k, r in (('blink', eyes), ('half', mouth), ('wide', mouth)): fade(v[k].crop(r)).save(f'{out}/{n[:-4]}_{k}.png')
    for r in (eyes, mouth): row.append('new Vector4(%.4ff, %.4ff, %.4ff, %.4ff)' % ((r[0] + r[2]) / 2 / w, 1 - (r[1] + r[3]) / 2 / h, (r[2] - r[0]) / w, (r[3] - r[1]) / h))
    print('            { "%s", new[] { %s } },' % (n[:-4], ', '.join(row)))
