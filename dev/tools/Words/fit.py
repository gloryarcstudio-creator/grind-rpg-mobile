# Влезают ли переведённые строки в свои места: меряет их настоящим шрифтом игры. Нужен Pillow.
#   python3 fit.py [en]
import os, re, sys
from PIL import ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import words
FONT = words.ROOT + 'Resources/Fonts/Ember%s.ttf'  # от 27 капитель, мельче обычные буквы: Ui.Loud
code = sys.argv[1] if len(sys.argv) > 1 else 'en'
d = {k.replace('\\n', '\n'): v.replace('\\n', '\n') for k, v in words.table(f'{words.ROOT}Resources/Texts/{code}.txt').items()}
fonts = {}
def wide(s, size):
    f = fonts.setdefault(size, ImageFont.truetype(FONT % ('Caps' if size >= 27 else 'Text'), size))
    return f.getlength(s)
def lines(s, size, w):
    n = 0
    for part in s.split('\n'):
        cur = ''
        for word in part.split(' '):
            t = cur + ' ' + word if cur else word
            if cur and wide(t, size) > w: n += 1; cur = word
            else: cur = t
        n += 1
    return n
bad = 0
def check(what, s, size, w, most):
    global bad
    n = lines(s, size, w)
    if n > most or any(wide(x, size) > w for x in s.split()): bad += 1; print(f'{what}: строк {n}, а места на {most}: {s}')
src = lambda f: open(f'{words.ROOT}Scripts/{f}.cs', encoding='utf-8').read()
def each(f, key): return [m for m in re.findall(key + r' = "((?:[^"\\]|\\.)*)"', src(f))]
for m in re.finditer(r'new QuestDef \{ Title = "([^"]*)", Text = "([^"]*)"([^\n]*)', src('Core/Content')):
    count = re.search(r'Count = (\d+)', m[3])
    check('Имя задания', d[m[1]], 25, 280, 1)
    check('Задание', d[m[2]] + ('  0/' + count[1] if count else ''), 21, 284, 2)
story = src('Core/Story')
for block, what in (('Hints', 0), ('Thanks', 1), ('Lines', 1)):
    for m in re.finditer(block + r' = new\[\]\s*\{((?:[^"}]|"(?:[^"\\]|\\.)*")*)\}', story):
        for t in re.findall(r'"((?:[^"\\]|\\.)*)"', m[1]):
            if what == 0: check('Совет жителя', d[t], 21, 266, 3); continue
            rows, at = [''], 0
            for word in d[t].split(' '):
                if rows[-1] and len(rows[-1]) + 1 + len(word) > 39: rows.append(word)
                else: rows[-1] = rows[-1] + ' ' + word if rows[-1] else word
            if len(rows) > 3 or max(wide(r, 28) for r in rows) > 650: bad += 1; print(f'Речь: строк {len(rows)}, ширина {max(wide(r, 28) for r in rows):.0f} из 650:', d[t])
for t in re.findall(r'case Tip\.\w+: return Lang\.T\("([^"]*)"\)', src('Game/Guide')): check('Подсказка', d[t], 24, 540, 2)
for m in re.finditer(r'(?:Toast|Tell|Cue)\((.*)', src('Game/GameRoot')):
    for t in re.findall(r'Lang\.T\("([^"]*)"\)', m[1]):
        if len(t) > 20: check('Баннер', d[t], 21, 480, 2)
print(code, 'не влезает:', bad)
