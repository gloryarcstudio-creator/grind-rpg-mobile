# Портреты героев и питомцев для кнопок: снимок модели, тёмный контур и мягкая тень снизу. portraits.py ПАПКА_СНИМКОВ ПАПКА_ИКОНОК [размер]
# Портрет для разговора (большой): контур тоньше и своего цвета у каждого места, белое не выбито, лёгкая живописная мягкость
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
src, out = sys.argv[1:3]
px = int(sys.argv[3]) if len(sys.argv) > 3 else 256


def calm(m, a):
    """снимок по пояс: верх яркости сжат, чтобы в белом меху и бороде читались пряди, тени чуть теплее и светлее"""
    q = np.asarray(m.convert('RGB'), float) / 255
    l = q.max(2, keepdims=True)
    t = np.where(l > .76, .76 + .215 * (1 - np.exp(-(l - .76) / .215)), l)          # плавное плечо вместо обрыва в белое
    q = q * t / np.maximum(l, 1e-4)
    q = q + (1 - l) ** 3 * np.array([.026, .020, .032])
    return Image.fromarray((q.clip(0, 1) * 255 + .5).astype('uint8')).convert('RGBA')


def edge(m, a):
    """цвет контура: тёмный вариант того цвета, который рядом"""
    k = np.asarray(a, float)[..., None] / 255
    q = np.asarray(m.convert('RGB'), float) / 255 * k
    f = lambda x: np.asarray(Image.fromarray((x.clip(0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)), float) / 255
    c = f(q) / np.maximum(f(np.repeat(k, 3, 2)), .02)
    c = c * .26 + np.array([.035, .035, .055])
    return Image.fromarray((c.clip(0, 1) * 255).astype('uint8')).convert('RGBA')


for f in sorted(glob.glob(src + '/*.png')):
    m = Image.open(f).convert('RGBA')
    a = m.getchannel('A')
    big = m.width > 700  # портрет для разговора: контур той же толщины на экране
    ring = a.filter(ImageFilter.MaxFilter(9 if big else 15)).filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, int(v * 1.5)))
    if big:
        a = a.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))          # крайние точки снимка светлые: без них вокруг фигуры нет белой нитки
        m = calm(m, a)
        o = edge(m, a)
        m = ImageEnhance.Color(m).enhance(1.14)
    else:
        m = ImageEnhance.Color(m).enhance(1.12)
        o = Image.new('RGBA', m.size, (27, 36, 48, 0))
    m.putalpha(a)
    o.putalpha(ring)
    o.alpha_composite(m)
    o.resize((px, round(px * m.height / m.width)), Image.LANCZOS).save(os.path.join(out, os.path.basename(f).replace('icon_', 'gear_')))
