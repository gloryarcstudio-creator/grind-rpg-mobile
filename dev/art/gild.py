"""Золотит снимок зверя: светлота остаётся, цвет берётся из золота. gild.py ОТКУДА.png КУДА.png"""
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA'))
light = a[..., :3] @ np.array([.30, .59, .11]); seen = a[..., 3] > 40
low, high = np.percentile(light[seen], (2, 98)); k = np.clip((light - low) / (high - low), 0, 1) ** 1.35
steps = np.array([0, .35, .7, 1]); gold = np.array([(118, 62, 14), (205, 134, 28), (248, 192, 62), (255, 240, 170)])
rgb = np.stack([np.interp(k, steps, gold[:, i]) for i in range(3)], -1)
Image.fromarray(np.dstack([rgb, a[..., 3]]).astype(np.uint8)).save(sys.argv[2])
