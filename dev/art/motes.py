"""Атлас частиц 4x4, клетка 256: дым, пламя, искры, снежинки, листья. python motes.py [куда.png]

Красный это форма: у дыма и огня он ещё и толщина, по ней шейдер EmberParticles рвёт клуб на клочья от краёв к середине.
Зелёный и синий это наклон поверхности вправо и вверх (128 плоско): по нему клуб освещён сверху слева.
Номера клеток: Particles.cs (Glow, Flame, …), запасные рисунки дыма и огня в Cells там же."""
import sys, numpy as np
from PIL import Image, ImageDraw
N = 256
y, x = np.mgrid[0:N, 0:N]
u = (x + .5) / N * 2 - 1
v = 1 - (y + .5) / N * 2
r = np.hypot(u, v)
FLAT = np.full((N, N), .5)

def soft(a, b, t):
    q = np.clip((t - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)

def blur(a, k):
    t = np.arange(-int(3 * k) - 1, int(3 * k) + 2); g = np.exp(-t * t / (2 * k * k)); g /= g.sum()
    a = np.apply_along_axis(lambda q: np.convolve(q, g, 'same'), 0, a.astype(float)); return np.apply_along_axis(lambda q: np.convolve(q, g, 'same'), 1, a)

def noise(seed, cells):
    """гладкий шум 0..1, несколько размеров пятен"""
    rng = np.random.default_rng(seed); out = np.zeros((N, N)); top = 0
    for i, c in enumerate(cells):
        a = Image.fromarray(rng.random((c, c)).astype('f4')).resize((N, N), Image.BICUBIC); k = .6 ** i
        out += np.asarray(a) * k; top += k
    out /= top
    return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)

def slope(h, k):
    """наклон поверхности высотой h: сколько она смотрит вправо и вверх"""
    gy, gx = np.gradient(h * N / 2)
    nx, ny = -gx * k, gy * k; l = np.sqrt(1 + nx * nx + ny * ny)
    return nx / l * .5 + .5, ny / l * .5 + .5

def puff(seed, lobes):
    """клуб: два-три больших шара рядом и мелкие по краю, вразнобой, чтобы вышло кучевое облачко, а не цветок"""
    rng = np.random.default_rng(seed); a = rng.uniform(0, 6.28); way = lambda a, d: (np.cos(a) * d, np.sin(a) * d)
    balls = [(*way(a, .20), .52), (*way(a + 3.14 + rng.uniform(-.5, .5), .34), rng.uniform(.42, .48)), (*way(a + rng.uniform(1.4, 1.9), .36), rng.uniform(.38, .46))]
    for i in range(lobes):
        x, y, q = balls[rng.integers(0, 3)]; b = np.arctan2(y, x) + rng.uniform(-1.2, 1.2); w = rng.uniform(.17, .32)
        x, y = x + np.cos(b) * q * .8, y + np.sin(b) * q * .8; far = np.hypot(x, y) + w; k = min(1, .93 / far); balls.append((x * k, y * k, w * min(1, k * 1.05)))
    high = np.zeros((N, N)); edge = np.full((N, N), -1.)
    for k, (cx, cy, q) in enumerate(balls):
        d2 = q * q - (u - cx) ** 2 - (v - cy) ** 2; lift = .05 * (k > 2)
        high = np.maximum(high, np.where(d2 > 0, np.sqrt(np.maximum(d2, 0)) + lift, 0)); edge = np.maximum(edge, q - np.hypot(u - cx, v - cy))
    nx, ny = slope(blur(high, 7), 1.)
    n = noise(seed + 9, (7, 13, 26))
    thick = np.clip(edge / .16, 0, 1) ** .7 * (.30 + .70 * np.clip(.75 * n + .55 * np.clip(edge / .5, 0, 1), 0, 1))
    return thick, nx, ny

def haze(seed):
    """марево: большое мягкое облако без края, для бурь и тумана"""
    n = noise(seed, (4, 9, 18)); k = (1 - soft(.25, .98, r + .22 * (noise(seed + 1, (5, 9)) - .5))) * (.38 + .62 * n)
    nx, ny = slope(blur(k * .5, 10), .9)
    return k, nx, ny

def flame(seed, lean):
    """язык огня: снизу круглый, кверху острый и изогнутый; внутри толще, туда шейдер прячет жар"""
    t = np.clip((v + .92) / 1.86, 0, 1); mid = lean * np.sin(t * 2.6) * t * .30
    w = .60 * np.sqrt(np.clip(t / .30, 0, 1)) * np.clip((1 - t) / .74, 0, 1) ** .92 + 1e-3
    d = 1 - np.abs(u - mid) / w; low = np.clip(t / .16, 0, 1)
    side = (u - mid - lean * .34); t2 = np.clip((v + .55) / 1.0, 0, 1); w2 = .22 * np.sqrt(np.clip(t2 / .3, 0, 1)) * np.clip((1 - t2) / .7, 0, 1) + 1e-3   # малый язычок сбоку
    d = np.maximum(d * low, (1 - np.abs(side - lean * t2 * .16) / w2) * (t2 > 0) * (t2 < 1) * .7)
    n = noise(seed, (5, 11, 22))
    return np.clip(d, 0, 1) ** .75 * (.62 + .38 * n) * (r < .99), FLAT, FLAT

def glint():
    """блёстка: четыре острых луча, между ними короткие, в середине свечение"""
    s = np.sqrt(np.abs(u)) + np.sqrt(np.abs(v)); a, b = (u + v) * .7071 * 1.9, (u - v) * .7071 * 1.9; q = np.sqrt(np.abs(a)) + np.sqrt(np.abs(b))
    k = np.maximum(soft(1.0, .72, s), soft(1.0, .70, q) * .75)
    return np.clip(k + .62 * np.clip(1 - r / .62, 0, 1) ** 2.4, 0, 1) * (r < .985), FLAT, FLAT

def snow():
    """хлопья: шесть лучей с веточками, мягкие, чтобы вдали остался пушок"""
    k = np.zeros((N, N))
    for i in range(6):
        a = i * np.pi / 3 + .26; p = u * np.cos(a) + v * np.sin(a); q = np.abs(-u * np.sin(a) + v * np.cos(a))
        k = np.maximum(k, np.clip(1 - q / .075, 0, 1) * soft(-.02, .02, p) * soft(.90, .74, p))
        for at, l in ((.36, .24), (.60, .17)):
            along = (p - at) * .55 + q * .835; off = np.abs((p - at) * .835 - q * .55)
            k = np.maximum(k, np.clip(1 - off / .062, 0, 1) * (along > 0) * soft(l + .05, l - .02, along))
    return np.clip(blur(np.clip(k * 1.5, 0, 1), 1.6) + .55 * np.clip(1 - r / .42, 0, 1) ** 1.5 + .16 * np.clip(1 - r / .9, 0, 1), 0, 1), FLAT, FLAT

def leaf():
    """лист, сложенный по жилке: одна половина смотрит на свет, другая от него"""
    k = soft(0, .06, .42 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (1 - .25 * v) - np.abs(u))
    return k, .5 + .30 * np.sign(u) * soft(0, .03, np.abs(u)), .5 + .06 * v

def heart():
    M = 4; yy, xx = np.mgrid[0:N * M, 0:N * M]; q = ((xx + .5) / (N * M / 2) - 1) / .76; e = ((1 - (yy + .5) / (N * M / 2)) + .10) / .76
    k = ((q * q + e * e - 1) ** 3 - q * q * e ** 3 < 0).reshape(N, M, N, M).mean((1, 3)); h = np.sqrt(np.clip(blur(k, 26) - .30, 0, 1))
    return (k, *slope(blur(h * .42, 6), .9))

def zed():
    def seg(ax, ay, bx, by):
        t = np.clip(((u - ax) * (bx - ax) + (v - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0, 1); return np.hypot(u - ax - t * (bx - ax), v - ay - t * (by - ay))
    return 1 - soft(.14, .18, np.minimum(np.minimum(seg(-.5, .6, .5, .6), seg(.5, .6, -.5, -.6)), seg(-.5, -.6, .5, -.6))), FLAT, FLAT

def maple():
    P = [(0, .92), (.13, .60), (.34, .72), (.30, .40), (.66, .62), (.62, .40), (.92, .30), (.62, .10), (.70, -.12), (.30, -.16), (.34, -.40), (.05, -.36)]
    P += [(.035, -.90), (-.035, -.90)] + [(-a, b) for a, b in P[::-1] if a > 0]; tips = ((0, .92), (.66, .62), (-.66, .62), (.92, .30), (-.92, .30)); root = (0, -.34)
    im = Image.new('L', (N * 4, N * 4), 0); d = ImageDraw.Draw(im); X = lambda p: ((p[0] * .94 + 1) * N * 2, (1 - p[1] * .94) * N * 2); d.polygon([X(p) for p in P], fill=255)
    for q in tips: d.line([X(root), X((q[0] * .8, root[1] + (q[1] - root[1]) * .8))], fill=165, width=14)
    k = np.asarray(im.resize((N, N), Image.BOX)) / 255.
    nx = FLAT.copy(); best = np.full((N, N), 9.)     # между жилками лист чуть сложен
    for a, b in tips:
        a *= .94; b *= .94; L = np.hypot(a - root[0], b - root[1]); dx, dy = (a - root[0]) / L, (b - root[1]) / L; s = (u - root[0]) * dy - (v - root[1]) * dx; f = (u - root[0]) * dx + (v - root[1]) * dy
        dist = np.where(f > 0, np.abs(s), 9); near = dist < best; best = np.where(near, dist, best); nx = np.where(near, .5 + .22 * np.sign(s) * soft(0, .05, np.abs(s)), nx)
    return k, nx, FLAT

def plus():
    q = np.minimum(np.hypot(np.maximum(np.abs(u) - .68, 0), np.maximum(np.abs(v) - .14, 0)), np.hypot(np.maximum(np.abs(u) - .14, 0), np.maximum(np.abs(v) - .68, 0))) - .14
    return (1 - soft(.0, .03, q), *slope(blur(soft(.02, -.12, q) * .10, 3), 1.))

glow = ((1 - soft(0, .96, r)) ** 1.6, FLAT, FLAT)
w = np.maximum(.20 * (1 - np.abs(v)) ** .7, 1e-3)
spark = (np.clip(np.clip(1 - np.abs(u) / w, 0, 1) * 1.25, 0, 1) * soft(.99, .80, np.abs(v)), FLAT, FLAT)
ring = (soft(.62, .88, r) ** 1.4 * (1 - soft(.90, .97, r)), FLAT, FLAT)
CELLS = [glow, flame(3, .8), spark, puff(4, 8), glint(), leaf(), ring, snow(), heart(), zed(), puff(6, 8), maple(), plus(), flame(8, -1.0), puff(10, 8), haze(4)]

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'models/env/particles.png'
    a = np.vstack([np.hstack([np.dstack(c) for c in CELLS[i:i + 4]]) for i in (0, 4, 8, 12)])
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(out); print(out, a.shape)
