# режет снимки земель (tools/lands.js) на картинки для окна победы и окна «Сегодня»: python lands.py ОТКУДА КУДА.
# Лес снят так: AT='[[0,"",5.6,11.2]]' DPR=2 node lands.js. Маленькие копии mini_0..5 режутся из готовых картинок
import sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
W, H = 640, 300
TOP = {0: 190, 1: 112, 2: 0, 3: 158, 4: 8, 5: 128, 6: 0}  # верх полосы при ширине снимка 868
for n, top in TOP.items():
    path = os.path.join(src, f'land_{n}.png')
    if not os.path.exists(path): continue
    im = Image.open(path).convert('RGB'); k = im.width / 868
    im = im.crop((0, int(top * k), im.width, int(top * k) + int(im.width * H / W))).resize((W, H), Image.LANCZOS)
    im.quantize(255, Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG).save(os.path.join(out, f'land_{n}.png'))
    print(n, os.path.getsize(os.path.join(out, f'land_{n}.png')) // 1024, 'КБ')
# Золотые зоны для окна VIP: снимки делает tools/vippics.js. Левый верхний угол и ширина полосы
for name, (x, y, w) in {'vip_zone1': (285, 0, 960), 'vip_zone2': (290, 0, 960)}.items():
    path = os.path.join(src, name + '.png')
    if not os.path.exists(path): continue
    im = Image.open(path).convert('RGB').crop((x, y, x + w, y + w * 276 // 640)).resize((640, 276), Image.LANCZOS)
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
