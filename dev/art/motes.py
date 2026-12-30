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

def puff(seed, lobes, M=112):
    """клуб дыма, посчитанный объёмом: облако из круглых комков трёх размеров просвечено насквозь.
    Красный: сколько он закрывает, у кромки сходит на нет. Зелёный и синий: насколько он светлее, когда свет справа, чем когда слева, и сверху против снизу;
    шейдер берёт их как наклон поверхности, поэтому тень в складках мягкая и поворачивается вместе с клубом"""
    from scipy.spatial import cKDTree
    from scipy.ndimage import zoom, gaussian_filter
    rng = np.random.default_rng(seed); t = (np.arange(M) + .5) / M * 2 - 1; Z, Y, X = np.meshgrid(t, -t, t, indexing='ij'); P = np.c_[X.ravel(), Y.ravel(), Z.ravel()]
    a = rng.uniform(0, 6.28); balls = [(0, 0, 0, .47)] + [(np.cos(b) * d, np.sin(b) * d, rng.uniform(-.2, .2), q) for b, d, q in [(a + i * 6.28 / lobes + rng.uniform(-.35, .35), rng.uniform(.30, .43), rng.uniform(.24, .37)) for i in range(lobes)]]
    body = np.full(len(P), -9.)
    for cx, cy, cz, q in balls: body = np.maximum(body, 1 - np.sqrt((P[:, 0] - cx) ** 2 + (P[:, 1] - cy) ** 2 + (P[:, 2] - cz) ** 2) / q)
    warp = np.stack([gaussian_filter(rng.normal(size=(M, M, M)), 9, mode='wrap') for _ in range(3)], -1).reshape(-1, 3); warp /= warp.std(); knots = np.zeros(len(P))
    for n, k in ((70, .46), (520, .34), (3400, .20)):      # комки: чем ближе к своей середине, тем гуще
        d, _ = cKDTree(rng.uniform(-1.05, 1.05, (n, 3))).query(P + warp * .035, workers=4); knots += k * np.clip(1 - d * (n ** (1 / 3)) / 1.55, 0, 1)
    knots = (knots - knots.mean()) / knots.std(); D = np.clip(body * 1.25 + .10 + knots * .36, 0, .62).reshape(M, M, M); D = gaussian_filter(D, .7); h = 2. / M
    def lit(ax, back, k):                                # сколько света дошло вдоль оси ax
        q = np.flip(D, ax) if back else D; c = np.cumsum(q, ax) * h * k; return np.exp(-(np.flip(c, ax) if back else c))
    see = np.exp(-np.cumsum(D, 0) * h * 17); w = see * D; W = w.sum(0) + 1e-6; full = 1 - np.exp(-D.sum(0) * h * 4.6)
    side = lambda ax: ((w * (lit(ax, True, 13) - lit(ax, False, 13))).sum(0) / W)
    big = lambda q: np.clip(zoom(q, N / M, order=1, mode='nearest', grid_mode=True), -1, 1)
    r_ = soft(1.0, .84, r); return big(full) * r_, .5 + .5 * big(side(2)), .5 - .5 * big(side(1))

def haze(seed):
    """марево: большое мягкое облако без края, для бурь и тумана"""
    n = noise(seed, (4, 9, 18)); k = (1 - soft(.25, .98, r + .22 * (noise(seed + 1, (5, 9)) - .5))) * (.38 + .62 * n)
    nx, ny = slope(blur(k * .5, 10), .9)
    return k, nx, ny

def flame(seed, lean):
    """клок огня: несколько языков из одного корня, каждый гнётся по-своему, края рвёт тянущийся вверх шум; внутри толще, туда шейдер прячет жар"""
    rng = np.random.default_rng(seed); n = noise(seed, (4, 8, 16)); m = noise(seed + 7, (3, 7)); t = (v + .90) / 1.80
    x = u + (m - .5) * .34 * np.clip(t, 0, 1) + (n - .5) * .10                                  # воздух качает языки тем сильнее, чем выше
    d = np.zeros_like(u)
    for at, top, wide, bow in ((0, 1.0, .52, lean * .5), (-.24, .70, .33, -.22), (.23, .80, .35, .24), (.10 * np.sign(lean), .52, .36, -lean * .3)):
        top *= rng.uniform(.93, 1.05); q = np.clip(t / top, 0, 1); mid = at * (.55 + .75 * q) + bow * q * q * .55 + .06 * np.sin(q * 6 + seed + at * 9)
        w = wide * np.clip(q / .22, 0, 1) ** .5 * (1 - q) ** .80 + 1e-3; d = np.maximum(d, np.clip(1 - np.abs(x - mid) / w, 0, 1) * (t > 0) * (t < top * .985) * (1 - .35 * q))
    thin = np.interp(((v * .9 + 1) % 2), np.linspace(0, 2, 9), rng.uniform(-.5, .5, 9)); streak = .5 + .5 * np.sin((x + .12 * np.sin(v * 5 + seed)) * 21 + thin * 3 + n * 5)
    k = d ** .70 * (.70 + .30 * streak) * (.72 + .42 * n); foot = np.clip((t + .02 - .16 * n) / .20, 0, 1)      # снизу не круглый, а оборванный
    return np.clip(k * 1.12, 0, 1) * foot * (1 - soft(.90, .99, np.maximum(np.abs(u), np.abs(v)))), FLAT, FLAT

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
