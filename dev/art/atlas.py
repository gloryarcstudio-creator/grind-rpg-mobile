"""Склейка снимков tools/atlas.js в карту мира: пять плиток 1024×1024 и мелкий снимок всего мира для миникарты."""
import glob, os, re, shutil
import numpy as np
from PIL import Image, ImageFilter
SRC, OUT = '/tmp/shots', os.environ.get('OUT', '../UnityProject/Assets/Resources/Atlas')
X0, Y0, BAND, W, H = -30, -18, 15, 2048, 512
EDGE = [-99, 36, 80, 123, 168, 212, 999]
def shine(px, k): return px * k if k <= 1 else np.where(px * k < .7, px * k, .7 + .3 * (1 - np.exp(-(px * k - .7) / .3)))   # ярче, но белое не выгорает
LIFT = [1.0, 1.08, .96, .97, 1.36, 1.08]           # тёмные земли на карте светлее, чем в игре: иначе на них не видно меток
os.makedirs(OUT, exist_ok=True)
# Границы изогнуты так же, как в Core/Bounds.cs: числа берутся прямо оттуда
code = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../UnityProject/Assets/Scripts/Core/Bounds.cs')).read()
bends = [[float(v.strip().rstrip('f')) for v in r.split(',')] for r in re.findall(r'new\[\] \{ ([^}]*) \}', code[code.index('bends =\n'):].split('};')[0])]
x = X0 + (np.arange(W) + .5) * -2 * X0 / W; far = np.abs(x)
def smooth(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bend(i): b = bends[i]; return np.where(x < 0, b[0], b[2]) * smooth(4, 14, far) + np.where(x < 0, b[1], b[3]) * smooth(14, 26, far)
SHIFT = [0 * x] + [bend(i) for i in range(1, 6)] + [0 * x]
rows = []
for n in range(20):
    north = Y0 + BAND * (n + 1) - (np.arange(H) + .5) * BAND / H      # широта каждой строки снимка
    row, sum_ = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 1), np.float32)
    for land in range(6):
        p = f'{SRC}/map_{n}_{land}.png'
        if not os.path.exists(p): continue
        a, b = EDGE[land], EDGE[land + 1]
        k = np.clip((north[:, None] - a - SHIFT[land]) / 4 + .5, 0, 1) * np.clip((b + SHIFT[land + 1] - north[:, None]) / 4 + .5, 0, 1)
        k = k.astype(np.float32)[:, :, None]
        if k.max() == 0: continue
        px = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255
        row += k * shine(px, LIFT[land]); sum_ += k
    rows.insert(0, np.uint8(np.clip(row / np.maximum(sum_, 1e-3), 0, 1) * 255 + .5))
all_ = Image.fromarray(np.concatenate(rows))                            # 2048 × 10240, север сверху
fine = all_.resize((1024, 5120), Image.LANCZOS)
for n in range(5): fine.crop((0, 5120 - 1024 * (n + 1), 1024, 5120 - 1024 * n)).save(f'{OUT}/world{n}.jpg', quality=84, subsampling=0 if n == 9 else 2)
small = all_.resize((512, 2560), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 60, 0)); small.save(f'{OUT}/world.jpg', quality=84)
shutil.copy(f'{SRC}/map_stamp.txt', f'{OUT}/stamp.txt')
for f in sorted(glob.glob(OUT + '/*.jpg')): print(os.path.basename(f), os.path.getsize(f) // 1024, 'КБ')
