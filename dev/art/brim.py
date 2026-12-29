"""Кайма по краям экрана для вспышки победы: Icons/brim.png. Тянется на весь экран, поэтому по высоте тоньше вдвое. python brim.py"""
from PIL import Image

W, H, SIDE, TOP = 128, 256, 9, 9
img = Image.new('RGBA', (W, H))
for y in range(H):
    for x in range(W):
        a = max(0, 1 - min(x, W - 1 - x) / SIDE)
        b = max(0, 1 - min(y, H - 1 - y) / TOP)
        k = 1 - (1 - a ** 2) * (1 - b ** 2)
        img.putpixel((x, y), (255, 255, 255, round(255 * k)))
img.save('../UnityProject/Assets/Resources/Icons/brim.png')
