# Портреты героев и питомцев для кнопок: снимок модели, тёмный контур и мягкая тень снизу. portraits.py ПАПКА_СНИМКОВ ПАПКА_ИКОНОК [размер]
import sys, glob, os
from PIL import Image, ImageFilter, ImageChops, ImageEnhance
src, out = sys.argv[1:3]
px = int(sys.argv[3]) if len(sys.argv) > 3 else 256
for f in sorted(glob.glob(src + '/*.png')):
    m = Image.open(f).convert('RGBA')
    a = m.getchannel('A')
    big = m.width > 700  # портрет для разговора: контур той же толщины на экране
    ring = a.filter(ImageFilter.MaxFilter(13 if big else 15)).filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: min(255, int(v * 1.5)))
    m = ImageEnhance.Color(m).enhance(1.12)
    m.putalpha(a)
    o = Image.new('RGBA', m.size, (27, 36, 48, 0)); o.putalpha(ring)
    o.alpha_composite(m)
    o.resize((px, round(px * m.height / m.width)), Image.LANCZOS).save(os.path.join(out, os.path.basename(f).replace('icon_', 'gear_')))
