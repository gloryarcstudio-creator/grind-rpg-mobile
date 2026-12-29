# лучи за портретом в окне победы: python rays.py ПАПКА
import sys, os, numpy as np
from PIL import Image
N = 512; y, x = np.mgrid[0:N * 2, 0:N * 2].astype(np.float32); x -= N - .5; y -= N - .5
r = np.hypot(x, y) / N; a = np.arctan2(y, x) * 14 / (2 * np.pi)
w = np.abs((a % 1) - .5) * 2                       # 0 в середине луча, 1 на границе
edge = np.clip((.5 - w) * r * 90 + .5, 0, 1)       # ровный край луча на любом расстоянии
fade = np.clip(1 - r, 0, 1) ** 1.3
im = np.zeros((N * 2, N * 2, 4), np.uint8); im[..., :3] = 255; im[..., 3] = (edge * fade * 255).astype(np.uint8)
Image.fromarray(im).resize((N, N), Image.LANCZOS).save(os.path.join(sys.argv[1], 'rays.png'))
