"""Сверяет вызовы игры и редакторского скрипта с открытыми исходниками Unity: есть ли такое в этой версии, открыто ли оно
и включён ли нужный модуль в Packages/manifest.json. Сами исходники в архив не входят, их берут у Unity:
git clone --depth 1 --branch 6000.0 https://github.com/Unity-Technologies/UnityCsReference
python3 check.py ПАПКА_С_ИСХОДНИКАМИ
Интерфейс (UnityEngine.UI) лежит в отдельном пакете, его здесь нет: его проверяет RefCheck."""
import re, os, sys, json, subprocess, collections, glob
R = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(HERE, '../../UnityProject'); bad = 0
# Модули, которые есть всегда: отдельного пакета у них нет
ALWAYS = {'SharedInternals', 'InputLegacy', 'Input', 'TextRendering', 'TextCoreFontEngine', 'TextCoreTextEngine', 'Grid', 'Localization', 'PerformanceReporting', 'Properties'}

def load(*dirs):
    d = {}
    for top in dirs:
        for a, _, c in os.walk(os.path.join(R, top)):
            for f in c:
                if f.endswith('.cs'): d[os.path.join(a, f)] = open(os.path.join(a, f), encoding='utf-8-sig', errors='replace').read()
    return d

def home(src, name): # файлы, где объявлен тип
    pat = re.compile(r'\b(?:class|struct|enum|interface|delegate\s+\w+)\s+' + name + r'\b')
    return [p for p in src if pat.search(src[p])]

def look(src, files, typ, member):
    """None — всё хорошо, иначе что не так."""
    seen = []; old = 0; enum = any(re.search(r'\benum\s+' + typ + r'\b', src[p]) for p in files)
    for p in files:
        s = src[p]
        for x in re.finditer(r'(?m)^[^\n]*\b' + member + r'\b\s*(?:<\w+>\s*)?(?:[({=;,]|$)', s):
            line = x.group().strip()
            if line.startswith(('//', '*', '[')) and ']' not in line: continue
            opened = re.search(r'\bpublic\b', line) or enum
            if not opened and not re.search(r'\b(internal|private|protected|extern|static)\b', line): continue
            seen.append(bool(opened))
            before = re.split(r'[;},]\s*\n', s[max(0, x.start() - 400):x.start()])[-1]
            if opened and re.search(r'Obsolete\([^\n]*true\s*\)', before): old += 1
    if not seen: return 'не найдено'
    if not any(seen): return 'закрыто от игр (internal)'
    if old and old == sum(seen): return 'убрано из этой версии'

def report(where, typ, member, why):
    global bad
    bad += 1; print(f'{where}: {typ}.{member}: {why}')

# ---------- Игра: берём из собранной RefCheck всё, что она зовёт ----------
subprocess.run(['dotnet', 'build', '-nodeReuse:false', '-v', 'q', '--no-incremental', '-p:DefineConstants=UNITY_ANDROID', os.path.join(HERE, '../RefCheck/RefCheck.csproj')], check=True, stdout=subprocess.DEVNULL)
subprocess.run(['dotnet', 'build', '-nodeReuse:false', '-v', 'q', os.path.join(HERE, 'ApiCheck.csproj'), '-o', '/tmp/apicheck'], check=True, stdout=subprocess.DEVNULL)
used = collections.defaultdict(set)
for l in subprocess.run(['dotnet', '/tmp/apicheck/ApiCheck.dll', os.path.join(HERE, '../RefCheck/bin/Debug/netstandard2.1/RefCheck.dll')], capture_output=True, text=True, check=True).stdout.split('\n'):
    if '|' in l: t, m = l.split('|'); used[t].add(m)
used.update({'UnityEngine.AndroidJavaObject': {'Call'}, 'UnityEngine.AndroidJavaClass': {'CallStatic', 'GetStatic'}} if 'AndroidJava' in open(P + '/Assets/Scripts/Game/Phone.cs').read() else {})
src = load('Runtime', 'Modules'); on = json.load(open(P + '/Packages/manifest.json'))['dependencies']; count = 0
for t, ms in sorted(used.items()):
    if '.UI.' in t or '.EventSystems.' in t or '.Events.' in t: continue
    name = re.split(r'[./]', t)[-1].split('`')[0]; files = home(src, name)
    if not files: report('игра', t, '', 'типа нет'); continue
    mods = {m[1] for m in (re.search(r'/Modules/(\w+)/', p) for p in files) if m and not m[1].endswith('Editor')}
    if mods and not any('/Runtime/' in p and '/Modules/' not in p for p in files) and not any(m in ALWAYS or 'com.unity.modules.' + m.lower() in on for m in mods): report('игра', t, '', 'не включён модуль ' + ', '.join(sorted(mods)))
    for m in sorted(ms):
        m = re.sub(r'^(get|set|add|remove)_', '', m)
        if not m or m == 'Item' or m.startswith(('.', 'op_')): continue
        count += 1; why = look(src, files, name, m)
        if why: report('игра', t, m, why)

# ---------- Имена: новый тип Unity не должен совпасть с нашим, иначе компилятор не поймёт, о каком речь ----------
theirs = set(); ours = set()
for s in src.values():
    for ns in re.finditer(r'(?ms)^namespace\s+UnityEngine\s*$(.*?)(?=^namespace |\Z)', s): theirs |= set(re.findall(r'(?m)^(?:    |\t)?(?:\[.*\]\s*)?public[\w ]*?\s(?:class|struct|enum|interface)\s+(\w+)', ns[1]))
for f in glob.glob(P + '/Assets/Scripts/Core/*.cs'): ours |= set(re.findall(r'(?m)^    (?:public |static |sealed |partial |readonly )*(?:class|struct|enum|interface)\s+(\w+)', open(f).read()))
for n in sorted(ours & theirs): report('имя', 'Ember.Core', n, 'так же называется тип в UnityEngine')

# ---------- Редактор ----------
code = re.sub(r'"[^"\n]*"', '""', re.sub(r'//.*', '', open(P + '/Assets/Scripts/Editor/ProjectSetup.cs').read())); ed = load('Editor', 'Modules', 'Runtime')
local = {'t': 'TextureImporter', 'a': 'AudioImporter', 's': 'AudioImporterSampleSettings', 'file': 'SerializedObject', 'p': 'SerializedProperty', 'summary': 'BuildSummary', 'report': 'BuildReport'}
skip = {'File', 'Directory', 'Ember', 'System', 'UnityEditor', 'UnityEngine', 'Reporting', 'Build', 'scene', 'assetPath'}
for typ, m in sorted(set(re.findall(r'(?=\b([A-Za-z]\w*)\.([A-Za-z]\w*))', code))):
    if typ in skip or m in skip or m in ('iOS', 'Android') and typ == 'PlayerSettings': continue
    typ = local.get(typ, typ); files = home(ed, typ); count += 1
    why = look(ed, files, typ, m) if files else 'типа нет'
    if why: report('редактор', typ, m, why)
print(f'проверено вызовов: {count}, {"ошибок: " + str(bad) if bad else "ошибок нет"}')
sys.exit(bad > 0)
