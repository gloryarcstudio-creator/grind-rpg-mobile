# Сверяет слова игры со словарями. Без ключей: чего в словаре нет и что в нём лишнее. С ключом list: все строки по порядку.
#   python3 words.py            проверка, код выхода 1, если чего-то не хватает
#   python3 words.py list       номер и строка, как она записана в коде
import glob, os, re, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../UnityProject/Assets/')
RU = re.compile('[а-яА-ЯёЁ]')
VOWELS = 'аоуэыяёеиюіїєaeiouy'  # буквы, а не слова: по ним открывается рот жителя
ALIEN = {'en': RU, 'uk': re.compile('[ыэъёЫЭЪЁ]')}  # букв этих в переводе быть не должно

def literals(s):
    """Строки в кавычках вместе с номером строки файла. Примечания пропускаются."""
    i = 0
    while i < len(s):
        if s.startswith('//', i): i = (s + '\n').find('\n', i); continue
        if s.startswith('/*', i): i = s.index('*/', i) + 2; continue
        if s[i] in '"\'':
            q = s[i]; j = i + 1
            while s[j] != q: j += 2 if s[j] == '\\' else 1
            if q == '"': yield s.count('\n', 0, i) + 1, s[i + 1:j], s[max(0, i - 24):i]
            i = j + 1; continue
        i += 1

def words():
    seen = {}
    for f in sorted(glob.glob(ROOT + 'Scripts/Core/*.cs')) + sorted(glob.glob(ROOT + 'Scripts/Game/*.cs')):
        for line, text, before in literals(open(f, encoding='utf-8').read()):
            if (RU.search(text) or before.endswith("Lang.T(")) and not before.endswith('Exception(') and not f.endswith('Lang.cs') and 'ending = ' not in before and not text in ('-го', '-й') and not text.startswith(' !') and text != VOWELS:
                seen.setdefault(text, f'{os.path.basename(f)}:{line}')
    return seen

def table(path):
    d = {}
    for n, line in enumerate(open(path, encoding='utf-8'), 1):
        line = line.strip()
        if not line.startswith('"'): continue
        m = re.fullmatch(r'"((?:[^"\\]|\\.)*)" = "((?:[^"\\]|\\.)*)"', line)
        if not m: print(f'{os.path.basename(path)}:{n}: строка записана не по образцу: {line[:80]}'); continue
        if m[1] in d: print(f'{os.path.basename(path)}:{n}: повтор: {m[1][:60]}')
        d[m[1]] = m[2]
    return d

if __name__ == '__main__':
    all_ = words()
    if sys.argv[1:] == ['list']:
        for i, (t, at) in enumerate(all_.items()): print(i, '|', t)
        sys.exit()
    bad = 0
    for path in sorted(glob.glob(ROOT + 'Resources/Texts/*.txt')):
        d = table(path)
        lost = [t for t in all_ if t not in d]
        old = [t for t in d if t not in all_]
        alien = ALIEN[os.path.basename(path)[:-4]]
        odd = [t for t in d if t in all_ and (alien.search(d[t]) or (t[:1] == ' ') != (d[t][:1] == ' ') and d[t] or (t[-1:] == ' ') != (d[t][-1:] == ' ') and d[t] and not d[t].endswith(('×', '\\n')))]
        for t in lost: print('НЕТ ПЕРЕВОДА', all_[t], '|', t)
        for t in old: print('ЛИШНЕЕ', '|', t)
        for t in odd: print('ПРОВЕРЬ', '|', t, '|', d[t])
        print(f'{os.path.basename(path)}: строк в игре {len(all_)}, переведено {len(all_) - len(lost)}')
        bad += len(lost)
    sys.exit(1 if bad else 0)
