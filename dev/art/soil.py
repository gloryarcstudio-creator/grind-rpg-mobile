"""Бесшовная фактура почвы env/soil.png, плитка 6,4 м. Свет в неё уже запечён: солнце во всех кругах светит слева снизу.
красный — ветровая рябь (пески и заструги), зелёный — растрескавшаяся глина и каменные плиты, синий — щебень. Середина серого ничего не меняет."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree

OUT = os.environ.get('OUT', 'out')
N = 1024
Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
FX, FY = np.fft.fftfreq(N, 1 / N)[None, :], -np.fft.fftfreq(N, 1 / N)[:, None]  # строка 0 — верх картинки, а в мире верх — это плюс y
SUN = np.array([-.64, -.77])  # откуда светит, в осях мира


def noise(rng, low, high):
    """Плавный бесшовный шум: только волны, которых на плитке от low до high."""
    r = np.hypot(FX, FY)
    f = np.fft.fft2(rng.normal(size=(N, N))) * ((r >= low) & (r <= high))
    a = np.fft.ifft2(f).real
    return a / a.std()


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lit(h, k):
    """Свет на рельефе: насколько склон смотрит на солнце."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2
    return -(gx * -SUN[0] + gy * -SUN[1]) * k


def ripples():
    """Гребни из направленного шума: сами сливаются и ветвятся, как настоящая рябь."""
    rng = np.random.default_rng(4)
    way, wave = np.arctan2(.93, .36), 17.
    r, a = np.hypot(FX, FY), np.angle(np.exp(1j * (np.arctan2(FY, FX) - way)))
    band = np.exp(-((r - wave) / 3.) ** 2 - (a / .24) ** 2) * (r > 0)
    z = np.fft.ifft2(np.fft.fft2(rng.normal(size=(N, N))) * band)
    phase = (np.angle(z) / (2 * np.pi)) % 1
    size = np.abs(z)
    size = .12 + .88 * smooth(.05, .62, size / size.mean())
    # Ветер дует от солнца: пологий склон светлый и длинный, крутой за гребнем короткий и в тени
    rise = .72
    h = np.where(phase < rise, smooth(0, 1, phase / rise) ** 1.15, 1 - smooth(rise, 1, phase))
    h = gaussian_filter(h * size, 1.6, mode='wrap')
    crest = np.exp(-(((phase - rise + .03 + .5) % 1 - .5) / .05) ** 2) * size
    return np.clip(lit(h, 10), -1, .7) * .9 + crest * .16


def cells(rng, n, wobble):
    """Соты: расстояние до границы ближайшего куска в пикселях, номер куска и сдвиг от его середины."""
    step = N / n
    c = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5 + rng.uniform(-.42, .42, (n * n, 2))) * step
    tile = np.concatenate([c + np.array([i, j]) * N for i in (-1, 0, 1) for j in (-1, 0, 1)])
    p = np.stack([X + noise(rng, 6, 22) * wobble, Y + noise(rng, 6, 22) * wobble], -1).reshape(-1, 2)
    d, i = cKDTree(tile).query(p, k=2, workers=-1)
    a, b = tile[i[:, 0]], tile[i[:, 1]]
    edge = np.abs(((b - a) * ((a + b) / 2 - p)).sum(1)) / np.linalg.norm(b - a, axis=1)
    return edge.reshape(N, N).astype(np.float32), (i[:, 0] % (n * n)).reshape(N, N), (p - a).reshape(N, N, 2)


def plates():
    """Плиты: крупные куски с приподнятыми краями, между ними тёмные щели, внутри тонкие трещинки."""
    rng = np.random.default_rng(9)
    edge, who, off = cells(rng, 9, 3.2)
    gap = 5 + noise(rng, 3, 12) * 1.6
    body = smooth(gap - 2, gap + 3, edge)
    h = body * (1 - .35 * np.exp(-edge / 26))  # края чуть завёрнуты
    tone, tilt = rng.normal(0, .13, 81)[who], rng.normal(0, 1, (81, 2))[who]
    thin, _, _ = cells(rng, 21, 4)
    hair = np.exp(-(thin / 1.5) ** 2) * smooth(12, 30, edge) * smooth(.2, 1.1, noise(rng, 2, 6))
    s = np.clip(lit(gaussian_filter(h, 1.3, mode='wrap'), 7), -1, 1) * .75 + tone + (tilt * off / 60).sum(-1) * .1
    return s * body - (1 - body) * .95 - hair * .4 + noise(rng, 8, 30) * .05


def gravel():
    """Щебень: камешки от крошки до кулака, у каждого светлый бок к солнцу и тень с другой стороны."""
    rng = np.random.default_rng(21)
    h = np.zeros((N, N), np.float32)
    tone = np.zeros((N, N), np.float32)
    for k in range(2300):
        big = k / 2300
        r = 4.5 + 17 * rng.random() ** 3.2 * (1.25 - big * .4)
        x, y, a, flat = *rng.uniform(0, N, 2), rng.uniform(0, 3.14), rng.uniform(.62, .95)
        m = int(r * 1.5) + 2
        ix, iy = np.arange(int(x) - m, int(x) + m + 1), np.arange(int(y) - m, int(y) + m + 1)
        dx, dy = np.meshgrid(ix - x, iy - y)
        u, v = dx * np.cos(a) + dy * np.sin(a), (dy * np.cos(a) - dx * np.sin(a)) / flat
        # Многоугольник из шести-восьми сторон: верх плоский, бока крутые
        side = np.arange(rng.integers(6, 9))
        side = side * 2 * np.pi / len(side) + rng.uniform(-.3, .3, len(side))
        q = np.max([(u * np.cos(b) + v * np.sin(b)) / (r * rng.uniform(.72, 1)) for b in side], 0)
        up = np.clip((1 - q) * 2.6, 0, 1) * r * .5
        g = np.ix_(iy % N, ix % N)
        on = (q < 1) & (up + 1 > h[g])
        h[g] = np.where(on, up + 1, h[g])
        tone[g] = np.where(on, rng.normal(.06, .13), tone[g])
    cast = np.maximum(np.roll(h, (-3, 3), (0, 1)), np.roll(h, (-6, 5), (0, 1)))  # тень ложится вправо вверх
    dark = smooth(1.5, 6, cast - h)
    s = np.clip(lit(gaussian_filter(h, .9, mode='wrap'), .55), -1, 1) * .7 + tone
    return s - dark * .5


def soil():
    ch = []
    for f in (ripples, plates, gravel):
        a = f()
        a = a - a.mean()
        ch.append(np.clip(128 + a * 105, 0, 255))
    a = np.stack(ch, -1).astype('u1')
    os.makedirs(f'{OUT}/env', exist_ok=True)
    Image.fromarray(a).save(f'{OUT}/env/soil.png', optimize=True)
    return 'soil', [int(a[..., i].std()) for i in range(3)], os.path.getsize(f'{OUT}/env/soil.png') >> 10


if __name__ == '__main__':
    print(soil())
