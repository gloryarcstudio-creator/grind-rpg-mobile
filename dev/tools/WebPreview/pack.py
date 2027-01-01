# Собирает модели и словари в сжатые пачки: длина имени, имя, длина, содержимое.
# Обёртка — пустой модуль wasm с разделом models: хостинг отдаёт такой файл как обычную часть страницы, а .bin считает загрузкой.
import concurrent.futures as cf, glob, gzip, os, shutil, struct, sys
root, out = '../../UnityProject/Assets/Resources/Models/', sys.argv[1]
os.makedirs(out, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../art')
from press import loose
from slim import wrap
# Пачек несколько, чтобы игра открылась, не дожидаясь дальних земель: base — общее, crew — отряд и спутники, 0..5 — земли, rest — окна и редкое.
# Где какая модель, написано в packs.txt (собирает tools/homes.js); чего там нет, едет в rest: игра всё равно получит модель, когда попросит
homes = {}
for l in open('packs.txt', encoding='utf8').read().split('\n'):
    if ':' in l: homes.update({n: l.split(':')[0].split(',') for n in l.split(':')[1].split()})
packs, known = {k: [] for k in ['base', 'crew', *'012345', 'rest']}, set()
def put(name, d, where):
    known.add(name)
    for k in where: packs[k].append((name, d))
# В проекте каждая модель сжата сама по себе, здесь сжимается вся пачка: браузер разжимает это быстрее, чем игра по одной
for f in sorted(glob.glob(root + '**/*.bytes', recursive=True)):
    name = f[len(root):-6]
    put('Models/' + name, loose(open(f, 'rb').read()), homes.get(name, ['rest']))
for f in sorted(glob.glob('../../UnityProject/Assets/Resources/Texts/*.txt')): put('Texts/' + os.path.basename(f)[:-4], open(f, 'rb').read(), ['base'])
put('Atlas/stamp', open('../../UnityProject/Assets/Resources/Atlas/stamp.txt', 'rb').read(), ['base'])
if homes.keys() - {n[7:] for n in known}: print('НЕТ МОДЕЛЕЙ из packs.txt', sorted(homes.keys() - {n[7:] for n in known}))
def squeeze(k):
    data = b''.join(bytes([len(n.encode())]) + n.encode() + struct.pack('<I', len(d)) + d for n, d in packs[k])
    open(f'{out}/m_{k}.wasm', 'wb').write(wrap('models', gzip.compress(data, 9, mtime=0)))
    return k, len(packs[k]), len(data) >> 10, os.path.getsize(f'{out}/m_{k}.wasm') >> 10
if os.path.exists(out + '/models.wasm'): os.remove(out + '/models.wasm')
with cf.ThreadPoolExecutor(4) as pool: print('модели:', ', '.join(f'{k} {n} шт. {a} КБ, сжато {b}' for k, n, a, b in pool.map(squeeze, packs)))
for n in ('detail', 'soil', 'lava', 'matter', 'scar', 'particles'): shutil.copy(f'{root}env/{n}.png', out)
# Советы для экрана загрузки страницы: те же строки, что в Loading.cs, на всех языках
import json, re
tips = re.findall(r'^            "(.+)",$', re.search(r'tips =\s*\{(.*?)\};', open('../../UnityProject/Assets/Scripts/Game/Loading.cs', encoding='utf8').read(), re.S).group(1), re.M)
texts = {os.path.basename(f)[:-4]: dict(re.findall(r'^"(.*)" = "(.*)"$', open(f, encoding='utf8').read(), re.M)) for f in sorted(glob.glob('../../UnityProject/Assets/Resources/Texts/*.txt'))}
os.makedirs(out + '/../loading', exist_ok=True)
for f in glob.glob('../../UnityProject/Assets/Resources/Loading/*.*g'): shutil.copy(f, out + '/../loading/')
open(out + '/../loading/tips.js', 'w', encoding='utf8').write('self.packs=' + json.dumps({k: ' '.join(n[7:] if n.startswith('Models/') else n for n, _ in v) for k, v in packs.items()}) + ';self.tips=' + json.dumps({'ru': tips, **{code: [d.get(t, t) for t in tips] for code, d in texts.items()}}, ensure_ascii=False))
print('советов', len(tips), 'без перевода', sum(t not in d for d in texts.values() for t in tips))
