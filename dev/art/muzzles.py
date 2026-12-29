# Морды зверей для листков и заданий: из снимка вырезается квадрат вокруг фигуры. muzzles.py ПАПКА_СНИМКОВ ПАПКА_ВЫРЕЗОК [доля роста у двуногих]
import sys, glob, os
from PIL import Image
src, out, share = sys.argv[1], sys.argv[2], float(sys.argv[3])
for f in sorted(glob.glob(src + '/*.png')):
    m = Image.open(f).convert('RGBA'); x0, y0, x1, y1 = m.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()
    w, h = x1 - x0, y1 - y0; side = max(w, h) * 1.06 if share >= 1 else max(h * share, w * .62) * 1.06
    if share >= 1 and w > h * 1.8: side = max(h * 1.3, w * .56)  # сова: крылья уходят за край
    cx, top = (x0 + x1) / 2, y0 - side * .03 if share < 1 else (y0 + y1) / 2 - side / 2
    if share >= 1 and f.endswith('beetle.png'): side = w * .82; cx, top = x1 - side * .48, (y0 + y1) / 2 - side / 2  # жук: лапы уходят за край, иначе голова мелкая
    if f.endswith('cinder.png'): side = h * .47; top = y0 + h * .025  # огневик: волосы и плечи горят далеко в стороны
    if f.endswith('courser.png'): side = h * .66; cx, top = x0 + w * .60, y0 + h * .10  # наездник на гиене: кончик сабли и лапы за краем, иначе лица мелкие
    b = [int(cx - side / 2), int(top), int(cx + side / 2), int(top + side)]
    q = Image.new('RGBA', (b[2] - b[0], b[3] - b[1])); q.paste(m, (-b[0], -b[1])); q.resize((512, 512), Image.LANCZOS).save(os.path.join(out, 'who_' + os.path.basename(f)))
