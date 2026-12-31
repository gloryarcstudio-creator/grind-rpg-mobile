# режет снимки земель (tools/lands.js) на картинки для окна победы и окна «Сегодня»: python lands.py ОТКУДА КУДА.
# Лес снят так: AT='[[0,"",5.6,11.2]]' DPR=2 node lands.js. Маленькие копии mini_0..5 режутся из готовых картинок
import sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
W, H = 640, 300
TOP = {0: 148, 1: 96, 2: 108, 3: 104, 4: 96, 5: 96}  # верх полосы при ширине снимка 868


def shot(path):
    """снимок без пустых полей: на слабой машине игра рисует в часть холста"""
    im = Image.open(path).convert('RGB')
    return im.crop((0, 0) + im.point(lambda v: 255 if v > 4 else 0).getbbox()[2:])


for n, top in TOP.items():
    path = os.path.join(src, f'land_{n}.png')
    if not os.path.exists(path): continue
    im = shot(path); k = im.width / 868
    im = im.crop((0, int(top * k), im.width, int(top * k) + int(im.width * H / W))).resize((W, H), Image.LANCZOS)
    im.quantize(255, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(out, f'land_{n}.png'))
    print(n, os.path.getsize(os.path.join(out, f'land_{n}.png')) // 1024, 'КБ')
# Золотые зоны для окна VIP, снимки делает lands.js: N=3 WIDE=1 DPR=2 VIP=1 AT='[[8,"",19.2,74.6],[9,"",19.2,114.9]]'. Левый верхний угол и ширина полосы в долях ширины снимка
for shoot, name, (x, y, w) in ((8, 'vip_zone1', (.24, .075, .72)), (9, 'vip_zone2', (.27, .066, .71))):
    path = os.path.join(src, f'land_{shoot}.png')
    if not os.path.exists(path): continue
    im = shot(path); x, y, w = (int(v * im.width) for v in (x, y, w))
    im = im.crop((x, y, x + w, y + w * 276 // 640)).resize((640, 276), Image.LANCZOS)
    # углы прозрачные: рамка окна скруглена
    im = im.quantize(255, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    hole = Image.new('L', im.size, 255); ImageDraw.Draw(hole).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 17, fill=0)
    im.paste(255, (0, 0), hole)
    im.putpalette((im.getpalette()[:765] + [0] * 765)[:765] + [255, 140, 46])  # цвет рамки, чтобы по краю угла не было тёмной каймы
    im.save(os.path.join(out, name + '.png'), transparency=255)
    print(name, os.path.getsize(os.path.join(out, name + '.png')) // 1024, 'КБ')
for n in range(6):
    path = os.path.join(out, f'land_{n}.png')
    if not os.path.exists(path): continue
    im = Image.open(path).convert('RGB'); x = {0: 90, 1: 120, 2: 160, 3: 130, 4: 150, 5: 20}[n]
    im = im.crop((x, 0, x + 480, 300)).resize((224, 140), Image.LANCZOS)
    im.quantize(255, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(out, f'mini_{n}.png'))
