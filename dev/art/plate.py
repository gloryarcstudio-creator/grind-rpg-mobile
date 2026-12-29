# Картинки табличек Icons/panel.png и круглых кнопок Icons/circle.png: форма в альфе, объём в цветах (см. EmberPlate.shader). python plate.py
import numpy as np
from PIL import Image
N, S = 128, 4  # размер, запас на гладкий край
y, x = (np.mgrid[0:N * S, 0:N * S] + 0.5) / S
def down(a): return a.reshape(N, S, N, S).mean((1, 3))
row = np.arange(N) + 0.5
def plate(name, R, Z, EDGE):  # радиус угла, сколько крайних точек не тянется, толщина грани
    q = np.maximum(np.stack([np.abs(x - N / 2), np.abs(y - N / 2)]) - (N / 2 - R), 0)
    far = R - np.hypot(*q)  # сколько до края внутрь
    shape, ring = far > 0, (far > 0) & (far < EDGE)
    up = np.interp(row, [0, Z, N / 2], [1, 0.12, 0])
    low = np.interp(row, [N / 2, N - Z, N], [0, 0.12, 1])
    line = np.interp(row, [0, Z, N - Z, N], [0.95, 0.4, 0.25, 0.1])
    a = down(shape.astype(float))
    o = np.stack([np.repeat(up[:, None], N, 1), np.repeat(low[:, None], N, 1), down(ring.astype(float)) / np.maximum(a, 0.01) * line[:, None], a], -1)
    Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(f'../UnityProject/Assets/Resources/Icons/{name}.png')
plate('panel', 40, 42, 4)
plate('circle', 64, 63, 6)
