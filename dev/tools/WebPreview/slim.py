# Облегчает готовое превью: python3 slim.py ПАПКА. Картинки с прозрачностью становятся webp, фактура земли jpg, а движок .NET сжимается:
# не каждый хостинг сжимает wasm сам, а весит он 11 МБ против трёх. Триста значков едут двумя пачками: icons/first.wasm нужна до старта
# (имена в first.txt), icons/rest.wasm докачивается уже в игре. host.js читает файлы под этими именами.
import concurrent.futures as cf, glob, gzip, hashlib, io, json, os, shutil, sys
from PIL import Image
out, cache = sys.argv[1] if len(sys.argv) > 1 else "", '/tmp/web-slim'
os.makedirs(cache, exist_ok=True)

def picture(f):
    raw = open(f, 'rb').read()
    kept = f'{cache}/{hashlib.md5(raw).hexdigest()}.webp'
    if not os.path.exists(kept):
        im, best = Image.open(io.BytesIO(raw)), None
        im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
        for how in (dict(lossless=True, quality=60), dict(quality=90, alpha_quality=96)):
            b = io.BytesIO()
            im.save(b, format='WEBP', method=5, **how)
            # Мелкие знаки с ровной заливкой лучше без потерь, даже если это чуть тяжелее
            if best is None or len(b.getvalue()) < len(best) * 0.75: best = b.getvalue()
        open(kept, 'wb').write(best)
    d = open(kept, 'rb').read()
    open(f[:-4] + '.webp', 'wb').write(d)
    os.remove(f)
    return len(raw), len(d)

# Число занимает всегда пять байт, поэтому начало данных стоит на известном месте: 15 + длина имени
def five(n): return bytes([n >> 7 * i & 127 | (128 if i < 4 else 0) for i in range(5)])
def wrap(name, data): return b'\0asm\1\0\0\0\0' + five(len(name) + 1 + len(data)) + bytes([len(name)]) + name.encode() + data
def bundle(files, cut=0): return b''.join(bytes([len(n)]) + n + os.path.getsize(f).to_bytes(4, 'little') + open(f, 'rb').read() for f in files for n in [os.path.basename(f)[:-cut or None].encode()])
def squeeze(a):
    name, files = a
    body = open(files[0], 'rb').read() if len(files) == 1 else bundle(files)
    d = wrap(name, gzip.compress(body, 9, mtime=0))
    open(f'{out}/net/{name}.wasm', 'wb').write(d)
    for f in files: os.remove(f)
    return len(body), len(d)

if __name__ == '__main__':
    with cf.ThreadPoolExecutor(4) as pool:
        p = list(pool.map(picture, glob.glob(out + '/icons/*.png') + glob.glob(out + '/loading/*.png') + glob.glob(out + '/atlas/*.png') + glob.glob(out + '/far/*.png')))
        rest = sorted(f for f in glob.glob(out + '/net/*.wasm') if not f.endswith('dotnet.native.wasm'))
        n = list(pool.map(squeeze, [('engine', [out + '/net/dotnet.native.wasm']), ('code', rest)]))
    first = set(open(os.path.dirname(os.path.abspath(__file__)) + '/first.txt').read().split())
    all_icons = sorted(glob.glob(out + '/icons/*.webp'))
    known = {os.path.basename(f)[:-5] for f in all_icons}
    if first - known: print('НЕТ КАРТИНОК', first - known)
    for t in ('ru', 'en', 'uk'): shutil.copy(f'{out}/icons/logo_{t}.webp', out + '/loading/')
    for name, L in ('first', [f for f in all_icons if os.path.basename(f)[:-5] in first]), ('rest', [f for f in all_icons if os.path.basename(f)[:-5] not in first]):
        open(f'{out}/icons/{name}.wasm', 'wb').write(wrap('icons', gzip.compress(bundle(L, 5), 1, mtime=0)))
        print('значки', name, len(L), os.path.getsize(f'{out}/icons/{name}.wasm') >> 10, 'КБ')
    for f in all_icons: os.remove(f)
    Image.open(out + '/art/soil.png').convert('RGB').save(out + '/art/soil.jpg', quality=92, subsampling=0)
    os.remove(out + '/art/soil.png')
    for what, r in ('картинки', p), ('движок', n): print(what, sum(x for x, _ in r) >> 10, 'КБ, стало', sum(y for _, y in r) >> 10, 'КБ')
    # Вес того, что качается до начала: по нему едет полоса загрузки
    sizes = {os.path.relpath(f, out): os.path.getsize(f) for f in sorted(glob.glob(out + '/net/*.wasm') + glob.glob(out + '/icons/*.wasm') + glob.glob(out + '/art/m_*.wasm'))}
    with open(out + '/loading/tips.js', 'a', encoding='utf8') as f: f.write(';self.sizes=' + json.dumps(sizes))
