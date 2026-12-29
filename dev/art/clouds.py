"""Четыре клуба облаков для карты: шары, освещённые сверху слева. Клубы лежат рядами, и у каждого видна только верхняя половина,
поэтому свет собран на макушках, а тень начинается уже от середины: иначе всё сливается в белый лист."""
import os
import numpy as np
from PIL import Image
OUT = os.environ.get('OUT', '../UnityProject/Assets/Resources/Atlas')
N, K = 256, 3                                    # сторона клуба и запас точек
S = N * K
y, x = np.mgrid[0:S, 0:S].astype(np.float32)
x, y = (x + .5) / S * 2 - 1, 1 - (y + .5) / S * 2
L = np.array([-.42, .66, .62]); L /= np.linalg.norm(L)
def blob(seed):
    r = np.random.default_rng(seed)
    balls = [(0, -.02, .1, .66)]                 # x, y, z, радиус: середина глухая, по краю шары помельче
    turn = r.uniform(0, 6.28)
    for i in range(11):
        a = turn + i * 6.283 / 11 + r.uniform(-.12, .12); rad = r.uniform(.2, .34); d = .95 - rad - r.uniform(0, .09)
        balls.append((np.cos(a) * d, np.sin(a) * d * .97, r.uniform(-.02, .12), rad))
    for i in range(7):
        a = r.uniform(0, 6.28); d = r.uniform(.15, .5); rad = r.uniform(.24, .34)
        balls.append((np.cos(a) * d, np.sin(a) * d, .42 - d * .3, rad))
    soft, edge = np.zeros((S, S), np.float32), np.full((S, S), 9, np.float32)
    for bx, by, bz, br in balls:                 # шары сплавлены: между ними ложбинки, а не резкие стыки
        dx, dy = (x - bx) / br, (y - by) / br; q = dx * dx + dy * dy
        soft += np.exp(15 * np.where(q < 1, bz + np.sqrt(np.maximum(0, 1 - q)) * br, bz - (np.sqrt(q) - 1) * br * 2.2))
        edge = np.minimum(edge, (np.sqrt(q) - 1) * br)
    z = np.log(soft) / 15
    for f, k in ((5.3, .035), (11, .014)):       # мелкая рябь, чтобы бока не были гладкими, как у шарика
        p1, p2 = r.uniform(0, 6.28, 2); z += k * np.sin(x * f + 1.7 * np.sin(y * f * .8 + p1)) * np.sin(y * f + 1.7 * np.sin(x * f * .7 + p2))
    w = int(S / 90) | 1; z = np.pad(z, w, mode='edge')
    for ax in (0, 1): z = sum(np.roll(z, i, ax) * (w + 1 - abs(i)) for i in range(-w, w + 1)) / (w + 1) ** 2
    z = z[w:-w, w:-w]
    gy, gx = np.gradient(z, 2 / S); gy = -gy; m = np.sqrt(gx * gx + gy * gy + 1)
    lit = np.clip((-gx * L[0] - gy * L[1] + L[2]) / m, 0, 1)
    fall = np.clip((y + .34) / 1.16, 0, 1); fall = fall * fall * (3 - 2 * fall)          # от середины вниз темнеет
    hug = np.clip(1 - (-edge) / .30, 0, 1) * np.clip(y * 1.3 - x * .5 + .1, 0, 1)         # свет, который обнимает верхний край
    t = np.clip(.06 + .56 * fall + .42 * (lit - .62) * 1.7 * (.45 + .55 * fall) + .20 * hug, 0, 1)
    steps = np.array([0, .30, .58, .82, 1.]); ramp = np.array([[112, 120, 172], [152, 163, 208], [198, 208, 236], [234, 238, 250], [255, 253, 247.]])
    c = np.stack([np.interp(t, steps, ramp[:, i]) for i in range(3)], -1)
    a = np.clip(-edge / .055, 0, 1); a = a * a * (3 - 2 * a)
    im = Image.fromarray(np.uint8(np.dstack([np.clip(c, 0, 255), a * 255])))
    return im.resize((N, N), Image.BOX)
sheet = Image.new('RGBA', (N * 2, N * 2), (212, 224, 243, 0))
for i in range(4): sheet.paste(blob(40 + i * 7), (i % 2 * N, (1 - i // 2) * N))
px = np.array(sheet); px[px[..., 3] == 0, :3] = (212, 224, 243)
Image.fromarray(px).save(f'{OUT}/clouds.png')
