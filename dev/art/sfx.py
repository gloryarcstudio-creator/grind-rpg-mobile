"""Звуки игры: удары, шаги, магия, награды, боссы и живой фон локаций.

Запуск: OUT=../UnityProject/Assets/Resources/Audio python sfx.py
Имена с _1, _2, _3 это варианты одного звука, игра берёт их по очереди.
"""
import os, sys
import numpy as np
import synth
from synth import *

OUT = os.environ.get('OUT', '/tmp/audio')
SOUNDS = {}
ROOM = hall(0.9, 5000, 5)[:, 0]


def sound(name, variants=1, peak=0.8, room=0.0):
    def keep(f):
        SOUNDS[name] = (f, variants, peak, room)
        return f
    return keep


def fit(*waves):
    n = max(len(w) for w in waves)
    out = np.zeros(n)
    for w in waves:
        out[:len(w)] += w
    return out


def at(seconds, w):
    return np.concatenate([np.zeros(int(seconds * SR)), w])


def sweep(f0, f1, d, bend=1.0):
    t = T(d)
    return np.sin(TAU * np.cumsum(f0 + (f1 - f0) * (t / d) ** bend) / SR)


def whoosh(d, f0, f1, width=0.7, top=0.45):
    """Взмах: шум, у которого полоса едет от f0 к f1."""
    n = int(d * SR)
    x, out, parts = noise(d), np.zeros(n), 10
    t = np.linspace(0, 1, n)
    for i in range(parts):
        c = f0 * (f1 / f0) ** (i / (parts - 1))
        w = np.exp(-((t - i / (parts - 1)) * parts / 1.7) ** 2)
        out += band(x, c * (1 - width / 2), c * (1 + width / 2)) * w
    return out * np.sin(np.pi * t ** (np.log(0.5) / np.log(top))) ** 1.5


def thump(f0, f1, d, decay):
    t = T(d)
    return np.sin(TAU * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 45)) / SR) * np.exp(-t * decay) * ramp(len(t), 0.0008, 0.03)


def crackle(d, rate, low, high, size=0.004):
    """Треск: редкие короткие щелчки разной силы."""
    out = np.zeros(int(d * SR) + int(0.05 * SR))
    for _ in range(rng.poisson(rate * d)):
        i, k = int(rng.uniform(0, d) * SR), int(size * SR * rng.uniform(0.5, 2.5))
        out[i:i + k] += rng.uniform(-1, 1, k) * np.exp(-np.linspace(0, 6, k)) * rng.uniform(0.15, 1) ** 2
    return band(out, low, high)


def tone_(f, d, decay, parts=((1, 1), (2, .3), (3, .12))):
    t = T(d)
    return sum(a * np.sin(TAU * f * r * t) * np.exp(-t * decay * r ** 0.5) for r, a in parts) * ramp(len(t), 0.002, 0.05)


# ---------- Бой ----------
@sound('swing', 3, 0.34)
def swing(v):
    return whoosh(0.2 + 0.02 * v, 500 + 90 * v, 2300 + 260 * v, 0.8, 0.55)


@sound('spear', 2, 0.34)
def spear(v):
    return fit(whoosh(0.16, 900 + 150 * v, 3600, 0.6, 0.6), metal(3100 + 200 * v, 0.2, 22) * 0.12)


@sound('hit', 3, 0.62)
def hit(v):
    return fit(thump(210 - 18 * v, 68, 0.16, 26), band(noise(0.07), 500, 3200) * np.exp(-T(0.07) * 75) * 1.2, at(0.004, band(noise(0.03), 3500, 9000) * np.exp(-T(0.03) * 140) * 0.7))


@sound('thud', 3, 0.55)
def thud(v):
    """Стрела или чакрам попали."""
    return fit(tek(260 + 40 * v, 0.14, 1.2), thump(170, 80, 0.12, 34) * 0.8, at(0.012, whoosh(0.05, 3000, 1500) * 0.4))


@sound('spark', 3, 0.42, 0.12)
def spark(v):
    """Магия попала."""
    f = hz(79 + (0, 3, 7)[v])
    return fit(bell(f, 0.02, 0.22), at(0.02, bell(f * 1.5, 0.02, 0.18)) * 0.6, thump(240, 110, 0.1, 40) * 0.6, whoosh(0.16, 5200, 1700, 0.9, 0.25) * 0.8)


@sound('crit', 2, 0.85, 0.08)
def crit(v):
    return fit(thump(190, 46, 0.34, 13) * 1.2, band(noise(0.12), 300, 4200) * np.exp(-T(0.12) * 42) * 1.3, metal(1500 + 260 * v, 0.45, 10) * 0.55, at(0.008, metal(2720, 0.3, 16)) * 0.3)


@sound('chop', 2, 0.6)
def chop(v):
    """Удар по клетке: дерево."""
    return fit(tek(230 + 60 * v, 0.2, 0.6), tone_(410 + 70 * v, 0.12, 40), crackle(0.12, 60, 900, 6000) * 0.8, thump(150, 75, 0.12, 30) * 0.7)


@sound('timber', 2, 0.8, 0.16)
def timber(v):
    """Срубленное дерево: скрип волокон всё чаще, потом ствол с ветками бьёт о землю."""
    d = 0.72
    t = T(d)
    creak = np.tanh(sweep(150 + 20 * v, 88, d, 1.4) * 2.2) * (0.35 + 0.65 * (np.sin(TAU * (9 * t + 16 * t * t)) > 0.1)) * (t / d) ** 0.7
    return fit(band(creak, 180, 2600) * 0.5 * ramp(len(t), 0.03, 0.05), tek(210 + 40 * v, 0.2, 0.8), at(0.05, crackle(0.65, 70, 700, 5200, 0.006)) * 0.7, at(0.3, whoosh(0.5, 420, 2300, 1.0, 0.8)) * 0.6,
               at(d, thump(112, 38, 0.5, 9)) * 1.4, at(d, crackle(0.45, 170, 500, 5600, 0.01)) * 0.9, at(d + 0.02, whoosh(0.45, 2800, 700, 1.1, 0.15)) * 0.6)


@sound('clink', 3, 0.6, 0.06)
def clink(v):
    """Кирка по руде: звон металла и сухая крошка."""
    return fit(metal(1700 + 290 * v, 0.34, 15) * 0.7, metal(3150 + 210 * v, 0.2, 24) * 0.35, thump(210, 90, 0.1, 38) * 0.8, at(0.01, crackle(0.18, 90, 900, 5200, 0.005)) * 0.6)


@sound('tink', 2, 0.52, 0.2)
def tink(v):
    """Удар по льду: короткий стеклянный звон."""
    return fit(metal(2500 + 420 * v, 0.36, 14) * 0.6, bell(hz(88 + 5 * v), 0.004, 0.22) * 0.35, thump(240, 110, 0.08, 44) * 0.6, crackle(0.14, 130, 2200, 8500, 0.004) * 0.9)


@sound('shatter', 2, 0.78, 0.28)
def shatter(v):
    """Кристалл раскололся: хлопок и осколки, которые ещё долго звенят."""
    return fit(thump(150, 52, 0.28, 15) * 0.9, crackle(0.34, 240, 1800, 9000, 0.005) * 1.4, *[at(0.02 + 0.055 * i + 0.012 * ((i * 5 + v) % 3), metal(1800 + 380 * ((i * 4 + v * 2) % 6), 0.42, 12)) * (0.5 - 0.045 * i) for i in range(9)])


@sound('squish', 2, 0.6)
def squish(v):
    """Сочный стебель: глухой мокрый шлепок."""
    return fit(thump(200 - 20 * v, 82, 0.14, 26), whoosh(0.13, 1500 + 200 * v, 420, 1.1, 0.2) * 1.1, at(0.03, sweep(420 + 60 * v, 190, 0.07) * np.exp(-T(0.07) * 40)) * 0.6, crackle(0.12, 70, 500, 2600, 0.007) * 0.7)


@sound('stone', 2, 0.62)
def stone(v):
    """Удар по камню или панцирю."""
    return fit(metal(1150 + 330 * v, 0.2, 26) * 0.6, thump(180, 70, 0.14, 28), crackle(0.16, 90, 700, 5000, 0.006) * 0.8)


@sound('bow', 3, 0.42)
def bow(v):
    t = T(0.16)
    string = np.sin(TAU * np.cumsum(230 + 20 * v + 260 * np.exp(-t * 60)) / SR) * np.exp(-t * 24)
    return fit(np.tanh(string * 2) * 0.6, at(0.012, whoosh(0.15, 2600, 5200, 0.8, 0.3)) * 0.9, tek(900, 0.05) * 0.4)


@sound('disc', 2, 0.36)
def disc(v):
    """Чакрам: свистящая сталь."""
    t = T(0.34)
    spin = 0.55 + 0.45 * np.sin(TAU * (30 - 26 * t) * t)
    return fit(whoosh(0.34, 2600 + 300 * v, 4800, 0.5, 0.3) * spin, metal(2500 + 240 * v, 0.34, 9) * 0.3 * spin)


@sound('cast', 3, 0.38, 0.25)
def cast(v):
    n = (0, 2, 5)[v]
    return fit(whoosh(0.32, 900, 5200, 0.9, 0.6) * 0.7, *[at(0.03 * i, bell(hz(74 + n + k), 0.02, 0.25)) * (0.35 + 0.1 * i) for i, k in enumerate((0, 7, 12))])


@sound('leaf', 2, 0.36, 0.2)
def leaf(v):
    """Вереск: шелест и мягкий звон."""
    return fit(crackle(0.3, 130, 2500, 9000, 0.006) * np.linspace(1, 0.2, int(0.3 * SR) + int(0.05 * SR)), flute(hz(81 + 3 * v), 0.12, 0.2) * 0.4, whoosh(0.28, 1800, 4200) * 0.7)


@sound('hurt', 3, 0.7)
def hurt(v):
    return fit(thump(150 - 12 * v, 52, 0.26, 16), band(noise(0.14), 180, 1500) * np.exp(-T(0.14) * 34) * 1.5, at(0.01, metal(720 + 90 * v, 0.16, 26)) * 0.35)


@sound('cluck', 3, 0.4)
def cluck(v):
    """Всполошилась курица: короткое «ко» и второе, выше и длиннее."""
    return fit(growl(0.07, 430 + 30 * v, 560 + 40 * v, 1500, 0.35), at(0.12, growl(0.15 + 0.02 * v, 520 + 50 * v, 880 + 60 * v, 1900, 0.45)) * 1.2, at(0.13, crackle(0.12, 60, 1500, 6000, 0.004)) * 0.15)


@sound('bleat', 2, 0.5)
def bleat(v):
    """Напуганная овца: дребезжащее «бе-е», гласная с двумя яркими призвуками. Козлу, оленю и верблюду тот же голос ниже."""
    d = 0.46 + 0.1 * v
    t = T(d)
    k = t / d
    shake = np.sin(TAU * (9.5 + v) * t) * np.interp(k, [0, 0.2, 1], [0, 1, 0.7])
    f = np.interp(k, [0, 0.12, 0.6, 1], [330, 452, 430, 350]) * (1 + 0.035 * shake)
    ph = TAU * np.cumsum(f) / SR
    x = sum(np.sin(n * ph) / n ** 0.6 for n in range(1, 14)) + noise(d) * 0.35
    x = band(x, 300, 620) * 0.5 + band(x, 700, 1250) * 1.1 + band(x, 1900, 2700) * 0.7
    return x * (1 - 0.42 * (0.5 + 0.5 * shake)) * np.interp(k, [0, 0.08, 0.5, 1], [0, 1, 0.85, 0])


@sound('bite', 3, 0.42)
def bite(v):
    """Враг замахнулся: короткий рык."""
    return growl(0.26 + 0.03 * v, 120 + 28 * v, 78 + 12 * v, 700, 0.9)


def growl(d, f0, f1, mouth, rough=1.0):
    t = T(d)
    f = f0 + (f1 - f0) * t / d
    f = f * (1 + 0.05 * band(noise(d), None, 30) * 9)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    flutter = 1 - 0.5 * rough * (0.5 + 0.5 * np.sin(TAU * 27 * t + 3 * np.sin(TAU * 5 * t)))
    x = saw * flutter + band(noise(d), 200, 2500) * 0.7 * rough
    open_ = np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.7)
    out = band(x, mouth * 0.45, mouth * 1.1) * 1.4 * open_ + band(x, mouth * 1.8, mouth * 2.6) * 0.8 * open_ ** 2 + band(x, 60, 260) * 0.9
    return np.tanh(out * 1.6) * ramp(len(t), 0.05, d * 0.35)


@sound('roar', 2, 0.85, 0.35)
def roar(v):
    return fit(growl(1.25, 82 - 8 * v, 46, 520 + 60 * v), growl(1.15, 124 - 10 * v, 70, 860) * 0.5, thump(80, 38, 0.8, 5) * 0.5)


@sound('howl', 2, 0.62, 0.75)
def howl(v):
    """Волк на привале: взял ноту снизу, протянул с дрожью и отпустил."""
    d = 2.6 + 0.3 * v
    t = np.arange(int(d * SR)) / SR
    k = t / d
    top = (560, 505)[v]
    f = np.interp(k, [0, 0.13, 0.30, 0.62, 0.82, 1], [top * 0.55, top * 0.90, top, top * 0.97, top * 0.80, top * 0.62])
    f = f * (1 + 0.013 * np.sin(2 * np.pi * 5.2 * t) * np.interp(k, [0, 0.3, 0.7, 1], [0, 0.6, 1, 0.5]))
    p = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(p) + 0.34 * np.sin(2 * p) + 0.13 * np.sin(3 * p + 0.4) + 0.05 * np.sin(4 * p)
    x += 0.10 * band(rng.standard_normal(len(t)), 500, 2600)
    return x * np.interp(k, [0, 0.10, 0.28, 0.66, 1], [0, 0.55, 1, 0.8, 0]) ** 1.3


@sound('cackle', 2, 0.75, 0.3)
def cackle(v):
    """Гиена хохочет: частые вскрики вприпрыжку, каждый выше прежнего, и последний протяжный."""
    beats = ((0, .10, 1), (.13, .09, 1.12), (.25, .09, 1.22), (.37, .09, 1.18), (.49, .10, 1.32), (.62, .34, 1.5)) if v == 0 else ((0, .08, 1.2), (.11, .08, 1.3), (.22, .08, 1.2), (.33, .09, 1.35), (.45, .28, 1.1), (.78, .10, 1.3), (.90, .24, 1.5))
    n = int(1.35 * SR)
    x = np.zeros(n)
    for a, d, h in beats:
        m = int(d * SR)
        k = np.arange(m) / m
        f = 520 * h * (0.82 + 0.34 * np.sin(np.pi * k ** 0.7)) * (1 + 0.05 * np.sin(2 * np.pi * 31 * k * d))
        p = 2 * np.pi * np.cumsum(f) / SR
        y = np.sin(p) + 0.55 * np.sin(2 * p + 0.3) + 0.38 * np.sin(3 * p) + 0.16 * np.sin(4 * p + 0.8)
        y += 0.30 * band(rng.standard_normal(m), 700, 3200)
        i = int(a * SR)
        x[i:i + m] += (np.tanh(1.5 * y) * np.sin(np.pi * np.clip(k * 1.02, 0, 1)) ** 0.6)[:max(0, n - i)]
    return x


@sound('screech', 1, 0.7, 0.3)
def screech(v):
    """Царь-скорпион: скрежет панциря и шипение."""
    t = T(1.0)
    rasp = band(noise(1.0), 1400, 5200) * (0.35 + 0.65 * (np.sin(TAU * (46 - 18 * t) * t) > 0)) * np.sin(np.pi * t) ** 0.7
    return fit(rasp * 1.2, growl(1.0, 96, 60, 900, 1.0) * 0.7, crackle(0.9, 70, 1500, 7000, 0.006) * 0.8)


@sound('fall', 3, 0.5)
def fall(v):
    """Враг побеждён: мягкий удар о землю, а через треть секунды тело рассыпается дробью кубиков."""
    cubes = [at(0.3 + 0.036 * i + 0.011 * ((i * 5 + v) % 3), tek(620 + 95 * ((i * 7 + 2 * v) % 9), 0.07, 0.6)) * 0.34 * (1 - i / 15) for i in range(13)]
    return fit(thump(130 - 10 * v, 48, 0.24, 17), whoosh(0.34, 1500, 380, 1.0, 0.2) * 0.9, at(0.05, crackle(0.14, 60, 800, 4000)) * 0.4, at(0.28, whoosh(0.5, 900, 3600, 1.2, 0.35)) * 0.4, *cubes)


@sound('snap', 2, 0.75, 0.1)
def snap(v):
    """Клетка разлетелась."""
    return fit(*[at(0.03 * i + 0.012 * v, tek(180 + 70 * ((i * 3 + v) % 5), 0.2, 0.7)) * (1 - 0.11 * i) for i in range(6)], crackle(0.4, 110, 600, 6500, 0.007) * 1.1, thump(140, 50, 0.3, 14))


@sound('rubble', 2, 0.8, 0.15)
def rubble(v):
    return fit(thump(120, 38, 0.6, 8) * 1.2, crackle(0.75, 160, 250, 3800, 0.014) * np.linspace(1.4, 0.1, int(0.75 * SR) + int(0.05 * SR)), *[at(0.05 + 0.09 * i, metal(620 + 170 * ((i + v) % 4), 0.14, 34)) * 0.3 for i in range(6)])


@sound('slam', 1, 0.95, 0.25)
def slam(v):
    return fit(thump(105, 30, 0.95, 4.6) * 1.5, band(noise(0.5), 60, 1100) * np.exp(-T(0.5) * 11) * 1.3, at(0.06, crackle(0.6, 120, 300, 3500, 0.012)) * 0.8)


@sound('warn', 1, 0.5, 0.3)
def warn(v):
    """Сейчас будет удар по земле: нарастающий гул."""
    d = 0.75
    t = T(d)
    return fit(np.tanh(sweep(70, 190, d, 1.6) * 1.8) * (t / d) ** 1.3 * 0.8, whoosh(d, 260, 1700, 0.9, 0.82) * 0.9) * ramp(len(t), 0.02, 0.05)


@sound('horn', 1, 0.72, 0.35)
def horn(v):
    """Тревога в лагере: два коротких и один длинный звук рога."""
    def blow(f, d):
        t = T(d)
        bend = f * (1 + 0.05 * np.minimum(1, t / 0.09) - 0.05)
        body = sum(np.sin(TAU * np.cumsum(bend) / SR * k) * a for k, a in ((1, 1), (2, .8), (3, .62), (4, .4), (5, .26), (6, .16), (7, .1)))
        return (body * (1 + 0.12 * np.sin(TAU * 27 * t)) + band(noise(d), 500, 1800)[:len(t)] * 0.3) * ramp(len(t), 0.035, 0.09)
    return fit(blow(196, 0.2), at(0.25, blow(196, 0.2)), at(0.5, blow(262, 0.75)) * 1.15, thump(110, 50, 0.3, 12) * 0.5)


@sound('bell', 1, 0.7, 0.45)
def alarm_bell(v):
    """Набат в посёлке: частый треснутый колокол, под ним глухой удар языка."""
    d = 1.1
    t = T(d)
    ring = sum(np.sin(TAU * f * t + p) * a * np.exp(-t * k) for f, a, k, p in ((262, .5, 2.6, 0), (524, 1, 3.4, .4), (629, .75, 4.2, 1), (786, .6, 5, .2), (1048, .45, 6.5, .7), (1441, .3, 9, .1), (1870, .2, 13, .5)))
    return fit(ring * ramp(len(t), 0.001, 0.2) * (1 + 0.1 * np.sin(TAU * 5.5 * t)), tek(900, 0.05, 0.9) * 0.6, thump(170, 90, 0.12, 26) * 0.4)


@sound('rout', 1, 0.75, 0.4)
def rout(v):
    """Лагерь разгромлен: короткий туш с барабаном и звоном кристаллов."""
    b = 0.13
    top = ((0, 'D4', 1), (1, 'F#4', 1), (2, 'A4', 1.5), (3.5, 'A4', 1), (4.5, 'D5', 5))
    return fit(*[at(i * b, brass(hz(note(n)), d * b + 0.08)) for i, n, d in top], *[at(4.5 * b, brass(hz(note(n)), 5 * b)) * 0.45 for n in ('D4', 'F#4', 'A4')],
               *[at(i * b, drum(58, 145, 6, 0.4)) * 0.8 for i in (0, 2, 3.5, 4.5)], at(5 * b, chime(('A5', 'D6', 'F#6', 'A6', 'D7'), 0.06, 0.5)) * 0.45)


@sound('soul', 1, 0.4, 0.5)
def soul(v):
    """душа долетела: тихий выдох вверх и стеклянная нота"""
    d = 0.5
    t = T(d)
    breath = band(noise(d), 900, 3800) * np.sin(np.pi * np.clip(t / 0.34, 0, 1)) ** 2 * 0.5
    glide = np.sin(TAU * np.cumsum(520 + 700 * (1 - np.exp(-t * 9))) / SR) * np.exp(-t * 9) * 0.35
    return fit(breath, glide, at(0.09, chime(('E6', 'B6'), 0.05, 0.3, lambda f, x: bell(f, x, 0.5))) * 0.8)


@sound('soul_burst', 2, 0.75, 0.3)
def soul_burst(v):
    """душа рвётся наружу: втянутый воздух, удар и рассыпавшийся звон"""
    return fit(whoosh(0.22, 500, 3200) * 0.5, at(0.12, thump(150, 44, 0.42, 9)) * 0.9, at(0.12, band(noise(0.35), 300, 5200) * np.exp(-T(0.35) * 13)) * 0.5,
               at(0.16, chime((('E5', 'B5', 'E6', 'G#6'), ('D5', 'A5', 'D6', 'F#6'))[v % 2], 0.03, 0.5, lambda f, x: bell(f, x, 0.7))) * 0.45)


@sound('boon', 1, 0.6, 0.4)
def boon(v):
    """дар Древа раскрылся: три ступени вверх и тёплый гул корней"""
    return fit(chime(('E5', 'G#5', 'B5', 'E6'), 0.07, 0.5, lambda f, d: bell(f, d, 0.6)), at(0, thump(120, 82, 0.5, 6)) * 0.45, at(0.2, chime(('B6', 'E7'), 0.06, 0.3, lambda f, d: bell(f, d, 0.4))) * 0.35)


@sound('bless', 1, 0.62, 0.55)
def bless(v):
    """святыня отдала силу: каменный гул, выдох ветра и колокольный перебор на струнном аккорде"""
    st = lambda f, d: strings(f, d, 0.5, 0.12, 0.6).mean(1)
    return fit(thump(96, 48, 0.6, 6) * 0.7, whoosh(0.7, 500, 2600, 0.5, 0.5) * 0.35, *[at(0.1, st(hz(note(n)), 1.3)) * 0.22 for n in ('D4', 'A4', 'F#5')],
               at(0.12, chime(('D5', 'A5', 'D6', 'F#6', 'A6'), 0.085, 0.7, lambda f, d: bell(f, d, 0.7))) * 0.8)


@sound('tree_open', 1, 0.4, 0.5)
def tree_open(v):
    """окно Древа: шелест листвы и далёкий колокольчик"""
    d = 0.7
    t = T(d)
    rustle = band(noise(d), 1800, 7000) * np.sin(np.pi * np.clip(t / 0.55, 0, 1)) * (0.55 + 0.45 * np.sin(TAU * 17 * t + 3 * np.sin(TAU * 5 * t))) * 0.35
    return fit(rustle, at(0.05, bell(hz(note('B5')), 0.5, 0.6)) * 0.6, at(0.16, bell(hz(note('E6')), 0.5, 0.6)) * 0.45)


@sound('tree_grow', 1, 0.85, 0.5)
def tree_grow(v):
    """Древо выросло: скрип древесины, гул и широкий светлый аккорд"""
    d = 1.5
    t = T(d)
    creak = band(noise(d), 180, 900) * (0.5 + 0.5 * np.sign(np.sin(TAU * (9 + 14 * t) * t))) * np.exp(-t * 2.4) * 0.4
    return fit(creak, thump(90, 48, 0.9, 4) * 0.7, at(0.25, chime(('E4', 'B4', 'E5', 'G#5', 'B5', 'E6'), 0.09, 0.9, lambda f, x: bell(f, x, 0.8))) * 0.8,
               *[at(0.35, brass(hz(note(n)), 1.0)) * 0.22 for n in ('E3', 'B3', 'G#4')])


@sound('venom', 2, 0.5)
def venom(v):
    """Яд: шипение и пузыри."""
    hiss = band(noise(0.7), 2800, 9500) * np.exp(-T(0.7) * 4.2)
    pops = [at(rng.uniform(0.02, 0.5), sweep(260 + 60 * i, 620 + 90 * i, 0.06) * np.exp(-T(0.06) * 38)) * rng.uniform(0.3, 0.7) for i in range(7)]
    return fit(hiss * 0.55, *pops)


@sound('block', 1, 0.6, 0.12)
def block(v):
    return fit(metal(920, 0.5, 8) * 0.8, thump(200, 80, 0.14, 28), metal(1730, 0.3, 14) * 0.4)


# ---------- Шаги ----------
@sound('grass', 3, 0.17)
def grass(v):
    return fit(crackle(0.09, 260, 1800, 8000, 0.004) * 1.1, band(noise(0.09), 500, 2600) * np.sin(np.pi * T(0.09) / 0.09) ** 2 * 0.5, thump(110, 70, 0.06, 50) * 0.3)


@sound('gravel', 3, 0.19)
def gravel(v):
    return fit(crackle(0.1, 190, 900, 6000, 0.006), tek(520 + 80 * v, 0.05) * 0.3, thump(130, 75, 0.06, 50) * 0.4)


@sound('crunch', 3, 0.19)
def crunch(v):
    """Снег: скрип в два приёма."""
    return fit(crackle(0.07, 420, 1400, 7000, 0.005), at(0.06, crackle(0.08, 500, 1000, 5200, 0.005)) * 0.8, thump(95, 60, 0.07, 45) * 0.35)


@sound('sand', 3, 0.15)
def sand(v):
    return fit(band(noise(0.13), 1700 + 200 * v, 6500) * np.sin(np.pi * (T(0.13) / 0.13) ** 0.7) ** 2 * 0.8, thump(90, 60, 0.06, 50) * 0.35)


@sound('ash', 3, 0.16)
def ash(v):
    """Пепел: глухой мягкий шаг и хруст мелкого шлака."""
    return fit(band(noise(0.11), 300, 1500 + 150 * v) * np.sin(np.pi * (T(0.11) / 0.11) ** 0.6) ** 2 * 0.7, crackle(0.1, 120, 1200, 5200, 0.005) * 0.7, thump(100, 62, 0.07, 45) * 0.45)


# ---------- Огонь ----------
def flame_(d, low, high, shape):
    """Рёв пламени: шум с дрожью, у которого верх гаснет раньше низа."""
    t = T(d)
    flutter = 0.72 + 0.28 * np.clip(band(noise(d), 6, 28) * 5, -1, 1)
    return (band(noise(d), low, high) + band(noise(d), low * 0.4, low * 1.4) * 1.3) * flutter * shape(t / d)


@sound('fireball', 3, 0.42, 0.12)
def fireball(v):
    """Огненный шар сорвался с руки."""
    return fit(flame_(0.42, 420 + 60 * v, 3200, lambda u: np.minimum(1, u * 14) * (1 - u) ** 2.2), sweep(520 + 40 * v, 170, 0.22) * np.exp(-T(0.22) * 14) * 0.3, at(0.03, crackle(0.3, 60, 1500, 7000)) * 0.5)


@sound('boom', 3, 0.7, 0.25)
def boom(v):
    """Взрыв огня: короткий удар и осыпающиеся угли."""
    return fit(thump(120 - 8 * v, 38, 0.6, 7) * 1.3, flame_(0.7, 180, 2200, lambda u: np.minimum(1, u * 60) * (1 - u) ** 3.2) * 1.2, at(0.08, crackle(0.65, 85, 900, 6500, 0.007)) * 0.7)


@sound('vent', 2, 0.4, 0.3)
def vent(v):
    """Гейзер закипает: гул из-под земли растёт, сверху шипит пар."""
    d = 1.35
    t = T(d)
    x = fit(band(noise(d), 60, 190) * (t / d) ** 1.4 * 2.2, band(noise(d), 2600 + 300 * v, 8000) * (t / d) ** 2.2 * 0.35, crackle(d, 40, 300, 1800, 0.012) * 0.6)
    return x * ramp(len(x), 0.02, 0.1)


@sound('inhale', 1, 0.62, 0.3)
def inhale(v):
    """Дракон набирает воздух: хриплый вдох вверх."""
    d = 1.05
    t = T(d)
    return fit(whoosh(d, 260, 1500, 0.9, 0.78) * 1.2, growl(d, 44, 88, 420, 1.0) * (t / d) ** 1.2 * 0.7, crackle(d, 26, 1200, 6000) * 0.4)


@sound('breath', 1, 0.95, 0.3)
def breath(v):
    """Струя огня из пасти, секунда с небольшим."""
    d = 1.45
    hold = lambda u: np.minimum(1, u * 16) * np.clip((1 - u) * 3.2, 0, 1) ** 1.3
    return fit(flame_(d, 240, 3400, hold) * 1.5, growl(d, 62, 50, 380, 1.0) * 0.45, thump(110, 34, 0.7, 5) * 0.9, crackle(d, 90, 1000, 7500, 0.006) * 0.6)


@sound('dragon', 2, 0.92, 0.45)
def dragon(v):
    """Рёв Огнекрыла: ниже и длиннее обычного, с железным верхом."""
    d = 1.75
    t = T(d)
    metal_ = band(growl(d, 236 - 14 * v, 128, 1500, 0.8), 900, 4200)
    return fit(growl(d, 66 - 5 * v, 36, 430 + 40 * v), growl(d * 0.92, 101 - 7 * v, 58, 760) * 0.6, metal_ * 0.5 * np.sin(np.pi * (t / d) ** 0.6), thump(74, 30, 1.0, 4) * 0.6)


# ---------- Боссы ----------
@sound('fury', 1, 0.8, 0.45)
def fury(v):
    """Босс впал в ярость: два удара сердца и нарастающая низкая нота."""
    d = 1.3
    t = T(d)
    horn = np.tanh(sum(np.sin(TAU * f * t * (1 + 0.012 * (t / d))) for f in (55, 82.4, 110.3, 116.5)) * 0.8) * (t / d) ** 0.8 * ramp(len(t), 0.05, 0.35)
    return fit(thump(92, 34, 0.5, 8) * 1.3, at(0.22, thump(84, 32, 0.6, 7)) * 1.1, horn * 0.55, whoosh(1.1, 180, 1500, 0.9, 0.7) * 0.5)


@sound('rush', 1, 0.7, 0.15)
def rush(v):
    """Шатун бежит: тяжёлый галоп и ветер."""
    beats = [0, 0.07, 0.24, 0.31, 0.48, 0.55, 0.72]
    return fit(*[at(b, thump(100 - 5 * (i % 2), 40, 0.22, 17)) * (0.8 + 0.4 * (i % 2)) for i, b in enumerate(beats)], whoosh(0.95, 260, 1300, 0.9, 0.6) * 0.9, crackle(0.9, 60, 500, 3200, 0.008) * 0.5)


@sound('stun', 1, 0.7, 0.3)
def stun(v):
    """Врезался с разбега: глухой удар, треск дерева и звон в голове."""
    d = 0.9
    t = T(d)
    ringing = sum(np.sin(TAU * f * t + 2.2 * np.sin(TAU * 6.5 * t)) for f in (1180, 1770)) * np.exp(-t * 3.6) * ramp(len(t), 0.03, 0.2)
    return fit(thump(118, 36, 0.6, 7) * 1.5, *[at(0.02 + 0.035 * i, tek(150 + 60 * i, 0.22, 0.7)) * 0.7 for i in range(4)], crackle(0.5, 110, 500, 4200, 0.01) * 0.8, at(0.14, ringing) * 0.13)


@sound('crack', 2, 0.85, 0.2)
def crack(v):
    """Земля лопается полосой: сухой треск бежит вперёд и рушатся камни."""
    return fit(thump(104 - 8 * v, 34, 0.7, 7) * 1.3, *[at(0.045 * i, tek(240 - 14 * i + 20 * v, 0.14, 0.9)) * (1 - 0.09 * i) for i in range(7)], crackle(0.8, 190, 260, 3600, 0.013) * np.linspace(1.3, 0.1, int(0.8 * SR) + int(0.05 * SR)))


@sound('ice', 2, 0.7, 0.35)
def ice(v):
    """Лёд вырастает из земли: хруст и стеклянный звон."""
    return fit(thump(130, 52, 0.35, 12) * 0.8, crackle(0.5, 170, 1800, 8000, 0.006) * 1.3, *[at(0.015 + 0.035 * i, metal(1900 + 420 * ((i * 3 + v) % 5), 0.4, 13)) * 0.3 for i in range(6)], whoosh(0.4, 900, 5200, 0.8, 0.3) * 0.5)


@sound('dig', 1, 0.7, 0.1)
def dig(v):
    """Под песком кто-то идёт: рокот и шорох, который приближается."""
    d = 1.9
    t = T(d)
    pulse = 0.6 + 0.4 * np.sin(TAU * (5 * t + 1.1 * t * t))
    return fit(band(noise(d), 45, 170) * pulse * 2.4 * (0.5 + 0.5 * t / d), band(noise(d), 1500, 5500) * pulse * 0.4 * (0.4 + 0.6 * t / d), crackle(d, 55, 400, 2600, 0.012) * 0.5) * ramp(int(d * SR) + int(0.05 * SR), 0.12, 0.25)


@sound('emerge', 1, 0.9, 0.25)
def emerge(v):
    """Вырвался из песка: удар снизу и осыпающийся песок."""
    return fit(thump(96, 28, 0.9, 5) * 1.5, band(noise(0.9), 900, 6000) * np.exp(-T(0.9) * 4.5) * np.minimum(1, T(0.9) * 40) * 0.8, at(0.02, crackle(0.8, 120, 300, 3200, 0.011)) * 0.8)


# ---------- Погост ----------
def knock(f, d=0.07):
    """одна кость о другую: сухой высокий стук с пустотой внутри"""
    t = T(d)
    return (np.sin(TAU * f * t) * np.exp(-t * 62) + 0.55 * np.sin(TAU * f * 2.76 * t) * np.exp(-t * 95) + band(noise(d), 1500, 6000) * np.exp(-t * 170) * 0.5) * ramp(len(t), 0.0006, 0.02)


@sound('bone', 3, 0.5)
def bone(v):
    """удар по скелету"""
    return fit(thump(150, 70, 0.13, 26) * 0.7, knock((760, 640, 860)[v]), at(0.022, knock((980, 1150, 720)[v])) * 0.6, at(0.05, knock((1300, 880, 1010)[v], 0.05)) * 0.3)


@sound('bones', 2, 0.5, 0.1)
def bones(v):
    """скелет рассыпался: кости стучат всё реже"""
    o, when = [thump(110, 50, 0.2, 16) * 0.6], 0.0
    for i in range(13):
        o.append(at(when, knock(rng.uniform(520, 1350))) * (0.95 - 0.055 * i))
        when += rng.uniform(0.018, 0.034) * (1 + 0.16 * i)
    return fit(*o)


@sound('grave', 2, 0.55, 0.15)
def grave(v):
    """земля шевелится: низкий гул и осыпающиеся комья"""
    t = T(0.9)
    return fit(band(noise(0.9), 50, 190) * np.sin(np.pi * t / 0.9) ** 0.8 * 1.6, crackle(0.85, 70, 180, 1500, 0.014) * 0.8, at(0.3, thump(70, 36, 0.4, 9)) * 0.6)


@sound('wail', 1, 0.72, 0.5)
def wail(v):
    """Некромант: протяжный вой сквозь зубы, под ним хор без слов"""
    d = 1.5
    t = T(d)
    f = 210 + 150 * np.sin(np.pi * (t / d) ** 0.6) - 60 * t + 7 * np.sin(TAU * 5.5 * t)
    ph = np.cumsum(f) / SR
    voice = band(2 * (ph % 1) - 1, 420, 900) + 0.7 * band(2 * (ph * 1.006 % 1) - 1, 900, 1700) + 0.35 * band(noise(d), 1200, 3800)
    low = sum(np.sin(TAU * f0 * t + p) for f0, p in ((98, 0), (103.8, 1), (146.8, 2))) * 0.22
    shape = np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.55) ** 1.2
    return fit(np.tanh(voice * 1.5) * shape, low * shape, growl(1.2, 74, 48, 420) * 0.35)


@sound('fade', 1, 0.5, 0.45)
def fade(v):
    """растаял в дыму: порыв, который всасывает сам себя"""
    return fit(whoosh(0.75, 3200, 260, 0.8, 0.25), at(0.1, whoosh(0.5, 500, 2600, 0.5, 0.8)) * 0.4, at(0.02, chime_(('Eb5', 'C5', 'G4'), 0.09)) * 0.35)


def chime_(notes, step):
    return fit(*[at(i * step, bell(hz(note(n)), 0.05, 0.7, 0.4)) for i, n in enumerate(notes)])


@sound('reap', 3, 0.4, 0.15)
def reap(v):
    """коса Мары: широкий взмах и холодный звон лезвия"""
    f = (1480, 1660, 1320)[v]
    return fit(whoosh(0.36, 380, 3400, 0.7, 0.55), at(0.12, metal(f, 0.4, 9)) * 0.22, at(0.14, bell(hz((75, 79, 72)[v]), 0.03, 0.5, 0.4)) * 0.3)


# ---------- Коронные приёмы: звук длится столько же, сколько сам приём, и бьёт в те же мгновения ----------
def rise(d, f0, f1):
    """Нарастание перед ударом."""
    t = T(d)
    return whoosh(d, f0, f1, 0.8, 0.8) * (t / d) + sweep(f0 * 0.25, f1 * 0.2, d, 2) * (t / d) ** 2 * 0.25


@sound('crown_whirl', 1, 0.62, 0.15)
def crown_whirl(v):
    """Искра: шесть оборотов горящих клинков, рёв огня то ближе, то дальше."""
    d = 2.0
    t = T(d)
    roar_ = flame_(d, 260, 2600, lambda u: np.minimum(1, u * 7) * (1 - u) ** 0.7) * (0.6 + 0.4 * np.sin(TAU * 3.57 * (t - 0.18)))
    return fit(roar_ * 0.9, *[at(0.17 + 0.28 * i, whoosh(0.24, 700, 3400, 0.7, 0.5)) * 0.8 for i in range(6)], *[at(0.25 + 0.28 * i, metal(2100 + 160 * (i % 3), 0.25, 14)) * 0.14 for i in range(6)], at(1.65, thump(120, 40, 0.4, 9)) * 0.7)


@sound('crown_arrows', 1, 0.6, 0.2)
def crown_arrows(v):
    """Лиса: две стрелы ушли в небо, потом они сыплются дождём."""
    drops = [at(0.5 + 0.034 * i + rng.uniform(0, 0.02), fit(whoosh(0.13, 4200, 1500, 0.5, 0.7) * 0.5, at(0.11, tek(rng.uniform(260, 520), 0.07, 0.7)) * 0.55)) * rng.uniform(0.5, 1) for i in range(40)]
    return fit(at(0.4, bow(0)) * 1.1, at(0.52, bow(1)) * 0.9, at(0.42, whoosh(0.3, 1500, 6000, 0.6, 0.3)) * 0.6, *drops)


@sound('crown_roots', 1, 0.62, 0.35)
def crown_roots(v):
    """Вереск: посох в землю, корни скрипят и держат, сверху мягкое лечение."""
    d = 2.3
    t = T(d)
    creak = band(noise(d), 160, 800) * (0.5 + 0.5 * np.sign(np.sin(TAU * (7 + 5 * t) * t))) * np.minimum(1, t * 6) * np.exp(-t * 1.1)
    return fit(at(0.33, thump(110, 42, 0.6, 7)) * 1.1, at(0.35, creak) * 0.7, at(0.36, crackle(1.0, 90, 300, 3200, 0.012)) * 0.7, at(0.3, chime(('E5', 'G#5', 'B5', 'E6'), 0.12, 0.8, lambda f, x: bell(f, x, 0.8))) * 0.4, *[at(0.35 + 0.7 * i, whoosh(0.3, 300, 1500, 0.8, 0.4)) * 0.6 for i in range(4)])


@sound('crown_quake', 1, 0.95, 0.35)
def crown_quake(v):
    """Гром: взлёт, тишина и удар молота с раскатом."""
    roll_ = band(noise(1.9), 40, 320) * np.exp(-T(1.9) * 1.7) * (0.65 + 0.35 * np.sin(TAU * 5.3 * T(1.9) + 2 * np.sin(TAU * 1.3 * T(1.9))))
    return fit(whoosh(0.45, 300, 1900, 0.8, 0.45) * 0.45, at(0.55, thump(130, 28, 1.2, 3.6)) * 1.6, at(0.55, crackle(0.22, 700, 1500, 9000, 0.003)) * 1.6, at(0.6, roll_) * 2.2, at(0.66, crackle(0.9, 130, 260, 3400, 0.013)) * 0.8)


@sound('musket', 3, 0.62, 0.22)
def musket(v):
    """Мушкет: щелчок кремня, хлёсткий хлопок, дым шипит."""
    crackling = noise(0.05) * np.exp(-T(0.05) * 90)
    return fit(tek(1500 + 160 * v, 0.03, 0.5) * 0.4, at(0.018, crackling) * 1.5, at(0.018, thump(210 - 14 * v, 52, 0.28, 15)) * 1.2, at(0.02, whoosh(0.3, 5200, 520, 0.9, 0.1)) * 1.1, at(0.05, band(noise(0.4), 1800, 7000) * np.exp(-T(0.4) * 11)) * 0.16)


@sound('buckshot', 2, 0.8, 0.3)
def buckshot(v):
    """Залп картечи: тяжёлый удар, и дробь рассыпается веером."""
    return fit(at(0.01, noise(0.08) * np.exp(-T(0.08) * 50)) * 1.4, thump(150 - 12 * v, 36, 0.5, 8) * 1.5, whoosh(0.45, 3800, 260, 1.0, 0.09) * 1.5, at(0.05, crackle(0.32, 130, 1400, 7500, 0.003)) * 0.8)


@sound('crown_bolt', 1, 0.8, 0.25)
def crown_bolt(v):
    """Клык: ворот скрипит, тяжёлый щелчок и свист болта."""
    winch = fit(*[at(0.04 * i, tek(700 + 40 * i, 0.04, 0.8)) for i in range(9)])
    return fit(winch * 0.35, rise(0.4, 400, 2600) * 0.4, at(0.4, thump(170, 46, 0.45, 9)) * 1.3, at(0.4, tek(420, 0.16, 1.0)) * 1.1, at(0.41, whoosh(0.5, 5200, 700, 0.6, 0.16)) * 1.4, at(0.44, metal(1300, 0.6, 7)) * 0.2)


@sound('crown_blizzard', 1, 0.6, 0.35)
def crown_blizzard(v):
    """Север: вьюга воет, в конце всё схватывает льдом."""
    d = 2.45
    t = T(d)
    wind = sum(band(noise(d), f * 0.8, f * 1.25) * (0.5 + 0.5 * np.sin(TAU * r * t + p)) for f, r, p in ((420, 0.9, 0), (760, 1.4, 2), (1500, 2.1, 4)))
    howl = np.sin(TAU * np.cumsum(520 + 160 * np.sin(TAU * 0.8 * t) + 40 * np.sin(TAU * 2.3 * t)) / SR) * 0.12
    shape = np.minimum(1, t * 3.2) * (0.6 + 0.4 * t / d) * ramp(len(t), 0.02, 0.12)
    return fit((wind * 1.2 + howl) * shape, *[at(0.35 + 0.4 * i, metal(2300 + 300 * (i % 3), 0.25, 16)) * 0.16 for i in range(5)], at(2.34, ice(0)) * 1.1)


@sound('crown_spears', 1, 0.7, 0.2)
def crown_spears(v):
    """Яра: песок взвился, и два веера копий один за другим."""
    fan = lambda k: fit(whoosh(0.3, 700 + 200 * k, 4200, 0.8, 0.3) * 1.2, thump(150, 52, 0.3, 11) * 0.8, *[at(0.012 * i, metal(2500 + 210 * ((i * 3 + k) % 6), 0.22, 18)) * 0.13 for i in range(8)], *[at(0.19 + 0.012 * i, tek(330 + 30 * (i % 4), 0.06, 0.6)) * 0.3 for i in range(8)])
    return fit(rise(0.3, 500, 2400) * 0.5, crackle(0.5, 200, 2500, 9000, 0.004) * 0.4, at(0.3, fan(0)), at(0.75, fan(1)))


@sound('crown_orbit', 1, 0.42, 0.15)
def crown_orbit(v):
    """Вихрь: чакрамы ходят по кругу, сталь поёт."""
    d = 5.0
    t = T(d)
    spin = 0.35 + 0.65 * (0.5 + 0.5 * np.sin(TAU * 3.05 * t)) ** 2
    x = (band(noise(d), 1900, 5200) * 0.8 + sum(np.sin(TAU * f * t + 2.2 * np.sin(TAU * 1.02 * t + p)) * a for f, a, p in ((1180, .13, 0), (1770, .08, 2), (2365, .05, 4)))) * spin
    return fit(x * np.minimum(1, t * 4) * ramp(len(t), 0.02, 0.4), *[at(0.3 + 0.4 * i, whoosh(0.22, 1600, 4200, 0.6, 0.5)) * 0.35 for i in range(12)])


@sound('crown_meteor', 1, 0.95, 0.35)
def crown_meteor(v):
    """Зола: звезда с гулом валится с неба и взрывается."""
    d = 0.95
    t = T(d)
    fall_ = band(noise(d), 200, 2400) * (t / d) ** 2.2 * 1.4 + np.sin(TAU * np.cumsum(760 - 560 * (t / d) ** 0.8) / SR) * (t / d) ** 1.5 * 0.3
    return fit(fall_ * ramp(len(t), 0.02, 0.01), at(0.95, thump(125, 27, 1.2, 3.8)) * 1.7, at(0.95, flame_(1.2, 150, 2600, lambda u: np.minimum(1, u * 60) * (1 - u) ** 2.4)) * 1.7, at(1.0, crackle(1.1, 110, 600, 5500, 0.009)) * 0.9)


@sound('crown_cleave', 1, 0.8, 0.2)
def crown_cleave(v):
    """Булат: широкий взмах, и огонь бежит вперёд по земле."""
    return fit(whoosh(0.42, 260, 2600, 0.8, 0.8) * 1.0, at(0.35, thump(115, 40, 0.45, 8)) * 1.1, at(0.35, flame_(0.95, 320, 2900, lambda u: np.minimum(1, u * 18) * (1 - u) ** 1.3)) * 1.3, at(0.4, crackle(0.8, 90, 900, 6500, 0.007)) * 0.6, at(0.34, metal(980, 0.5, 8)) * 0.2)


@sound('crown_harvest', 1, 0.7, 0.45)
def crown_harvest(v):
    """Мара: вдох, широкий взмах косы и хор вырванных душ."""
    d = 1.5
    t = T(d)
    choir = sum(band(2 * (np.cumsum(hz(note(n)) * (1 + 0.006 * np.sin(TAU * 5.1 * t + i))) / SR % 1) - 1, 380, 1500) for i, n in enumerate(('A3', 'C4', 'E4', 'B4'))) * np.sin(np.pi * np.clip(t / d, 0, 1) ** 0.5) ** 1.3
    return fit(rise(0.45, 260, 1800) * 0.7, at(0.42, whoosh(0.5, 320, 3600, 0.8, 0.4)) * 1.3, at(0.45, thump(100, 36, 0.6, 7)) * 0.9, at(0.45, metal(1320, 0.7, 6)) * 0.25, at(0.4, choir) * 0.28)


@sound('crown_flock', 1, 0.75, 0.4)
def crown_flock(v):
    """Ворон: выстрел в небо, стая отвечает криком и бьёт крыльями."""
    calls = [at(t, caw(k)[: int(0.3 * SR)] * ramp(int(0.3 * SR), 0.004, 0.05)) * g for t, k, g in ((0.45, 0, 0.8), (0.72, 1, 0.55), (0.98, 0, 0.7), (1.5, 1, 0.5), (2.1, 0, 0.45))]
    wings = [at(0.42 + 0.115 * i, whoosh(0.13, 500 + 40 * (i % 3), 1900, 0.8, 0.4)) * (0.55 - 0.02 * i) for i in range(20)]
    return fit(at(0.34, musket(0)) * 0.9, *calls, *wings)


@sound('evolve', 1, 0.85, 0.5)
def evolve(v):
    """Герой эволюционирует: свет поднимается, удар и ясный аккорд."""
    fan = ('D4', 'A4', 'D5', 'F#5', 'A5', 'D6')
    return fit(rise(0.75, 300, 4200) * 0.6, at(0.75, thump(110, 34, 0.9, 4.5)) * 1.0, at(0.75, whoosh(0.7, 5000, 700, 0.9, 0.12)) * 0.6, *[at(0.75, brass(hz(note(n)), 1.3)) * 0.24 for n in ('D3', 'A3', 'D4', 'F#4')], at(0.78, chime(fan, 0.07, 0.9, lambda f, x: bell(f, x, 0.8))) * 0.6)


# ---------- Награды и события ----------
def chime(notes, step, d=0.12, make=bell, wet=1.0):
    return fit(*[at(i * step, make(hz(note(n)), d)) * (0.8 + 0.2 * i / max(1, len(notes) - 1)) for i, n in enumerate(notes)])


@sound('pick', 3, 0.34, 0.12)
def pick(v):
    return chime((('A5', 'E6'), ('B5', 'F#6'), ('C6', 'G6'))[v], 0.055, 0.03, lambda f, d: bell(f, d, 0.32, 0.3))


@sound('gem', 1, 0.42, 0.2)
def gem(v):
    return chime(('E6', 'B6', 'E7'), 0.05, 0.05, lambda f, d: bell(f, d, 0.4))


@sound('click', 1, 0.35)
def click(v):
    return fit(tek(740, 0.06, 0.5), marimba(hz(76), 0.02) * 0.6)


@sound('open', 1, 0.36)
def open_(v):
    return fit(whoosh(0.16, 700, 2600) * 0.7, marimba(hz(69), 0.05) * 0.5, at(0.05, marimba(hz(76), 0.05)) * 0.5)


@sound('board', 1, 0.42, 0.08)
def board(v):
    """листки на доске заказов: шелест бумаги на ветру и стук по дереву"""
    rustle = [at(0.035 * i + 0.012 * (i % 3), whoosh(0.09, 3200 + 500 * (i % 3), 5200, 0.8, 0.4)) * (0.8 - 0.09 * i) for i in range(6)]
    return fit(*rustle, at(0.17, thump(210, 120, 0.09, 30)) * 0.5, at(0.18, knock(620)) * 0.35)


@sound('stamp', 1, 0.6, 0.2)
def stamp(v):
    """печать на выполненный заказ: удар по столу, шорох листка и три монеты"""
    return fit(thump(170, 70, 0.16, 22), knock(430) * 0.6, at(0.05, whoosh(0.12, 4200, 2200, 0.8, 0.4)) * 0.4,
               *[at(0.16 + 0.055 * i, metal(3000 + 360 * i, 0.22, 15)) * 0.42 for i in range(3)], at(0.2, chime(('A5', 'E6'), 0.07, 0.14)) * 0.6)


@sound('no', 1, 0.45)
def no(v):
    return fit(marimba(hz(52), 0.05), at(0.1, marimba(hz(47), 0.08)))


@sound('buy', 1, 0.5, 0.15)
def buy(v):
    return fit(*[at(0.045 * i, metal(2900 + 330 * (i % 3), 0.2, 16)) * 0.5 for i in range(4)], at(0.12, chime(('E6', 'A6'), 0.07, 0.1)))


@sound('quest', 1, 0.6, 0.35)
def quest(v):
    harp = lambda f, d: pluck(f, d, 1.0, 0.9)
    return fit(chime(('A4', 'C5', 'E5', 'A5', 'C6', 'E6'), 0.06, 0.4, harp), at(0.36, chime(('E6', 'A6'), 0.0, 0.5)) * 0.5)


@sound('hero', 1, 0.7, 0.35)
def hero(v):
    top = [at(b * 0.17, brass(hz(note(n)), d)) for b, n, d in ((0, 'E4', 0.12), (1, 'E4', 0.12), (2, 'A4', 0.18), (3, 'C5', 0.16), (4, 'E5', 0.75))]
    low = [at(4 * 0.17, brass(hz(note(n)), 0.75)) * 0.6 for n in ('A3', 'C4', 'A4')]
    return fit(*top, *low, at(0.68, drum(66, 160, 5, 0.4)) * 0.9, at(0.68, chime(('A5', 'C6', 'E6', 'A6'), 0.05, 0.3)) * 0.45)


@sound('star_up', 1, 0.62, 0.4)
def star_up(v):
    """новая звезда: свист падения, удар на место и звонкий мажорный перебор вверх"""
    ring_ = lambda f, d: bell(f, d, 0.8)
    return fit(whoosh(0.5, 5200, 900, 0.7, 0.75) * 0.45, at(0.6, thump(150, 60, 0.3, 14)) * 0.8, at(0.6, metal(1500, 0.5, 9)) * 0.22,
               at(0.61, chime(('A4', 'C#5', 'E5', 'A5', 'C#6', 'E6', 'A6'), 0.055, 0.6, ring_)), at(1.05, chime(('E6', 'A6', 'C#7'), 0.03, 0.7, ring_)) * 0.4)


@sound('win', 1, 0.75, 0.4)
def win(v):
    b = 0.2
    top = ((0, 'A4', 1), (1, 'B4', 1), (2, 'C5', 1), (3, 'D5', 1), (4, 'E5', 2.6), (7, 'C5', 1), (8, 'D5', 2), (10, 'B4', 2), (12, 'C#5', 5))
    mid = ((4, ('A3', 'E4', 'C5'), 3), (8, ('G3', 'D4', 'B4'), 4), (12, ('A3', 'E4', 'A4'), 5))
    return fit(*[at(i * b, brass(hz(note(n)), d * b)) for i, n, d in top], *[at(i * b, brass(hz(note(n)), d * b)) * 0.45 for i, ns, d in mid for n in ns],
               *[at(i * b, drum(56, 140, 5, 0.4)) * 0.8 for i in (0, 4, 7, 8, 10, 11, 12)], at(12 * b, chime(('A5', 'C#6', 'E6', 'A6', 'C#7'), 0.07, 0.5)) * 0.4)


@sound('dead', 1, 0.65, 0.5)
def dead(v):
    st = lambda f, d: strings(f, d, 0.6, 0.08, 0.5).mean(1)
    return fit(*[at(i * 0.42, st(hz(note(n)), 0.45 if i < 3 else 1.1)) for i, n in enumerate(('E4', 'D4', 'C4', 'A3'))], *[at(1.26, st(hz(note(n)), 1.1)) * 0.6 for n in ('A2', 'E3')], at(1.26, drum(44, 100, 3, 0.2, 1.3)))


@sound('fire', 1, 0.7, 0.3)
def fire(v):
    """Очаг вспыхнул: огонь и тёплый аккорд."""
    t = T(0.9)
    puff = band(noise(0.9), 90, 1400) * np.exp(-((t - 0.16) * 5) ** 2) * 1.6
    return fit(puff, crackle(1.3, 45, 900, 7000, 0.005) * 0.8, at(0.12, chime(('A3', 'E4', 'A4', 'C#5', 'E5', 'A5'), 0.07, 0.8, lambda f, d: pluck(f, d, 0.9, 1.2))) * 0.8)


@sound('heal', 1, 0.36, 0.35)
def heal(v):
    return fit(chime(('D5', 'A5', 'D6', 'F#6'), 0.07, 0.2, lambda f, d: bell(f, d, 0.6, 0.6)), flute(hz(74), 0.35, 0.12) * 0.25)


@sound('grow', 1, 0.5, 0.25)
def grow(v):
    return fit(chime(('G5', 'B5', 'D6', 'G6'), 0.06, 0.1, lambda f, d: marimba(f, 0.2)), at(0.2, bell(hz(note('G6')), 0.1, 0.5)) * 0.4)


@sound('gate', 1, 0.9, 0.4)
def gate(v):
    d = 1.3
    t = T(d)
    grind = band(noise(d), 70, 900) * (0.6 + 0.4 * np.sin(TAU * 13 * t + 2 * np.sin(TAU * 3 * t))) * ramp(len(t), 0.15, 0.2)
    return fit(grind * 1.1, crackle(d, 60, 300, 3000, 0.012) * 0.7, at(d - 0.1, thump(100, 32, 0.9, 5)) * 1.5, at(d - 0.1, rubble(0)) * 0.6)


@sound('portal', 1, 0.65, 0.5)
def portal(v):
    d = 1.5
    t = T(d)
    air = whoosh(d, 220, 6500, 0.8, 0.85)
    return fit(air * 1.1, np.sin(TAU * np.cumsum(110 + 330 * (t / d) ** 2) / SR) * (t / d) ** 2 * 0.5 * ramp(len(t), 0.1, 0.05), *[at(0.12 * i, bell(hz(62 + k), 0.2, 0.7)) * (0.15 + 0.03 * i) for i, k in enumerate((0, 7, 12, 14, 19, 24, 26, 31, 36))])


@sound('luck', 1, 0.45, 0.25)
def luck(v):
    return chime(('C6', 'E6', 'G6', 'C7'), 0.045, 0.08, lambda f, d: bell(f, d, 0.45))


@sound('hoard', 1, 0.6, 0.3)
def hoard(v):
    """крышка сундука: скрип петель, стук дерева, россыпь монет"""
    d = 0.42
    t = T(d)
    creak = band(np.sign(np.sin(TAU * np.cumsum(60 + 90 * (t / d) + 14 * np.sin(TAU * 9 * t)) / SR)), 380, 2400) * np.sin(np.pi * t / d) ** 0.7
    coins = [at(0.5 + 0.035 * i + 0.03 * rng.random(), metal(2500 + 420 * (i % 4), 0.22, 15)) * (0.5 - 0.035 * i) for i in range(9)]
    return fit(creak * 0.38, at(0.40, thump(170, 70, 0.2, 22)) * 0.9, at(0.41, crackle(0.12, 70, 300, 2500)) * 0.4, *coins, at(0.5, chime(('A5', 'C#6', 'E6', 'A6'), 0.06, 0.25)) * 0.7)


@sound('rattle', 1, 0.5, 0.12)
def rattle(v):
    """сундук трясётся: дерево стучит о камень всё чаще, внутри звенит"""
    o, when = [], 0.0
    for i in range(11):
        o.append(at(when, thump(150 + 30 * (i % 3), 80, 0.09, 34)) * (0.45 + 0.05 * i))
        o.append(at(when, crackle(0.05, 90, 500, 3200)) * 0.22)
        if i % 2: o.append(at(when + 0.02, metal(1900 + 260 * (i % 4), 0.16, 18)) * (0.1 + 0.02 * i))
        when += 0.105 - 0.006 * i
    return fit(*o)


@sound('card', 2, 0.36, 0.12)
def card(v):
    """карточка вылетает и переворачивается"""
    return fit(whoosh(0.26, 700 + 150 * v, 5200), at(0.17, whoosh(0.1, 5200, 1800)) * 0.5, at(0.24, thump(320, 180, 0.06, 45)) * 0.4)


@sound('find', 1, 0.45, 0.3)
def find(v):
    """в сундуке обычный герой: короткий светлый ответ"""
    return fit(chime(('E5', 'A5', 'C#6'), 0.05, 0.2), at(0.0, thump(220, 120, 0.1, 30)) * 0.3)


@sound('findrare', 1, 0.6, 0.35)
def findrare(v):
    """редкий герой: удар и лесенка вверх"""
    return fit(thump(160, 60, 0.24, 14) * 0.7, chime(('A4', 'E5', 'A5', 'C#6', 'E6', 'A6'), 0.055, 0.32) * 0.9, at(0.3, metal(3300, 0.7, 5)) * 0.18, at(0.3, whoosh(0.7, 4200, 9000)) * 0.16)


@sound('findepic', 1, 0.72, 0.5)
def findepic(v):
    """эпический герой: низкий удар, хор и перезвон"""
    d = 1.5
    t = T(d)
    hall = sum(np.sin(TAU * hz(k) * t * (1 + 0.0015 * j)) * (0.6 ** (k > 70)) for k in (57, 64, 69, 73, 76) for j in (-1, 1)) * ramp(len(t), 0.08, 0.9)
    return fit(thump(110, 38, 0.6, 7), hall * 0.13, at(0.08, chime(('A4', 'C#5', 'E5', 'A5', 'C#6', 'E6', 'A6', 'C#7'), 0.06, 0.4)) * 0.8, at(0.55, chime(('E7', 'A6', 'C#7', 'E7'), 0.09, 0.3, lambda f, d: bell(f, d, 0.4))) * 0.35)


@sound('gear', 1, 0.55, 0.25)
def gear(v):
    """надели вещь: ремень, звон стали"""
    return fit(whoosh(0.2, 900, 3600) * 0.5, at(0.1, metal(1480, 0.5, 7)) * 0.8, at(0.1, metal(2230, 0.4, 9)) * 0.5, at(0.12, thump(150, 80, 0.12, 30)) * 0.6)


@sound('mirror', 1, 0.5, 0.25)
def mirror(v):
    return fit(whoosh(0.22, 5200, 900) * 0.5, chime(('E7', 'B6'), 0.05, 0.1, lambda f, d: bell(f, d, 0.4)), metal(3100, 0.35, 10) * 0.4)


@sound('gem_place', 1, 0.55, 0.4)
def gem_place(v):
    """самоцвет встал в гнездо: камень о камень и чистый звон, игра поднимает его с каждым следующим"""
    return fit(metal(980, 0.3, 14) * 0.35, thump(210, 90, 0.16, 26) * 0.7, at(0.02, chime(('A5', 'E6', 'A6'), 0.05, 0.4, lambda f, d: bell(f, d, 0.7))))


@sound('altar_wake', 1, 0.9, 0.5)
def altar_wake(v):
    """алтарь ожил: гул из земли, рёв исполина и хор"""
    d = 2.2
    t = T(d)
    st = lambda n, q: strings(hz(note(n)), q, 0.7, 0.5, 0.6).mean(1)
    hum_ = np.tanh((np.sin(TAU * 41 * t) + 0.6 * np.sin(TAU * 61.5 * t + 2 * np.sin(TAU * 0.7 * t))) * 1.5) * (t / d) * ramp(len(t), 0.4, 0.3)
    return fit(hum_ * 0.9, crackle(d, 26, 200, 2400, 0.014) * 0.5, at(0.9, growl(1.7, 58, 34, 420)) * 1.1, at(0.9, thump(80, 28, 1.2, 3.6)) * 1.4,
               *[at(0.95, st(n, 1.7)) * 0.5 for n in ('A2', 'E3', 'A3', 'C#4', 'E4')], at(1.1, chime(('A5', 'C#6', 'E6', 'A6'), 0.09, 0.6)) * 0.4)


@sound('titan_on', 1, 0.95, 0.4)
def titan_on(v):
    """превращение: огонь вздымается, удар и рёв"""
    d = 0.5
    t = T(d)
    return fit(whoosh(d, 200, 3200, 1.0, 0.8) * 1.1, np.tanh(sweep(50, 170, d, 1.8) * 1.6) * (t / d) * 0.6 * ramp(len(t), 0.05, 0.04), at(0.42, thump(90, 26, 1.2, 4)) * 1.7, at(0.42, crackle(0.8, 130, 250, 3600, 0.012)) * 0.8, at(0.45, growl(1.35, 74, 40, 470)) * 1.25, at(0.45, growl(1.3, 112, 60, 800)) * 0.5, at(0.42, crackle(1.4, 40, 900, 6500, 0.005)) * 0.5)


@sound('titan_step', 2, 0.6, 0.12)
def titan_step(v):
    return fit(thump(88 - 6 * v, 34, 0.4, 11) * 1.3, crackle(0.24, 80, 250, 2600, 0.009) * 0.5)


@sound('titan_blow', 3, 0.85, 0.2)
def titan_blow(v):
    return fit(thump(112 - 9 * v, 32, 0.6, 7.5) * 1.5, band(noise(0.3), 90, 1700) * np.exp(-T(0.3) * 17) * 1.1, at(0.03, crackle(0.45, 130, 300, 3800, 0.01)) * 0.7, at(0.02, metal(520 + 90 * v, 0.2, 24)) * 0.3)


@sound('titan_end', 1, 0.7, 0.3)
def titan_end(v):
    """камень осыпается, огонь гаснет"""
    return fit(rubble(0) * 1.0, whoosh(0.9, 1800, 160, 1.0, 0.15) * 0.8, at(0.15, thump(70, 30, 0.7, 6)) * 0.8, at(0.1, chime(('A4', 'E4', 'C#4'), 0.12, 0.3, lambda f, d: pluck(f, d, 0.7, 0.8))) * 0.35)


# ---------- Живой фон: кольца, которые играют без конца ----------
def slow(n, seed, low=0.0, periods=5):
    """Плавная случайная волна, замкнутая в кольцо."""
    r = np.random.default_rng(seed)
    t = np.arange(n) / n
    x = sum(r.uniform(0.4, 1) / k * np.sin(TAU * (k * t + r.uniform())) for k in range(1, periods + 1))
    x = (x - x.min()) / (x.max() - x.min())
    return low + (1 - low) * x


def ring_noise(n, curve, seed):
    """Шум нужного цвета, замкнутый в кольцо."""
    r = np.random.default_rng(seed)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = 10 ** (np.interp(np.log(np.maximum(f, 5)), [np.log(a) for a, _ in curve], [b for _, b in curve]) / 20)
    x = np.fft.irfft(np.exp(1j * r.uniform(0, TAU, len(f))) * g, n)
    return x / np.abs(x).max()


def drop(loop, seconds, w, gain, pan, wet=0.5):
    loop.add(seconds, w, gain, pan, wet)


def chirp(kind, r):
    """Птица: несколько быстрых нот с подъёмом."""
    out, t0 = [], 0.0
    base = r.uniform(2300, 4200)
    for _ in range(r.integers(2, 6) if kind == 0 else r.integers(5, 9)):
        d = r.uniform(0.06, 0.13) if kind == 0 else 0.045
        a, b = (base * r.uniform(0.9, 1.25), base * r.uniform(0.95, 1.4)) if kind == 0 else (base, base * 1.12)
        w = sweep(a, b, d, r.uniform(0.6, 1.7)) * np.sin(np.pi * T(d) / d) ** 0.8
        out.append(at(t0, w))
        t0 += d + (r.uniform(0.02, 0.09) if kind == 0 else 0.03)
    return fit(*out)


WIND = ((20, -40), (90, -8), (260, 0), (700, -10), (2000, -22), (6000, -34), (15000, -50))


def ambient_forest():
    L, r = Loop(17), np.random.default_rng(1)
    for c, p in ((0, -1), (1, 1)):
        L.dry[:, c] += ring_noise(L.n, ((20, -50), (300, -16), (1500, -4), (4000, 0), (9000, -10), (15000, -26)), 10 + c) * slow(L.n, 20 + c, 0.25) * 0.20
        L.dry[:, c] += ring_noise(L.n, WIND, 30 + c) * slow(L.n, 40 + c, 0.3) * 0.22
    for i in range(11):
        drop(L, r.uniform(0, 17), chirp(i % 3 == 2, r), r.uniform(0.05, 0.16), r.uniform(-0.9, 0.9), 0.8)
    return L


def ambient_quarry():
    L, r = Loop(16), np.random.default_rng(2)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -30), (60, 0), (180, -4), (500, -16), (2000, -36), (9000, -60)), 50 + c) * slow(L.n, 60 + c, 0.4) * 0.34
    for i in range(9):
        f = r.uniform(900, 2100)
        drop(L, r.uniform(0, 16), sweep(f, f * 1.7, 0.05) * np.exp(-T(0.05) * 60), r.uniform(0.08, 0.2), r.uniform(-0.8, 0.8), 1.8)
    for i in range(4):
        drop(L, r.uniform(0, 16), crackle(0.5, 28, 400, 3000, 0.012), 0.22, r.uniform(-0.8, 0.8), 1.4)
    return L


def ambient_snow():
    L = Loop(16)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, WIND, 70 + c) * slow(L.n, 80 + c, 0.25, 6) * 0.5
        whistle = ring_noise(L.n, ((20, -90), (480, -60), (620, 0), (760, -60), (15000, -90)), 90 + c)
        L.dry[:, c] += whistle * slow(L.n, 95 + c, 0.0, 7) ** 2 * 0.13
        L.dry[:, c] += ring_noise(L.n, ((20, -90), (2500, -30), (6000, 0), (14000, -8)), 100 + c) * slow(L.n, 80 + c, 0.1, 6) ** 2 * 0.06
    return L


def ambient_desert():
    L, r = Loop(16), np.random.default_rng(4)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -40), (120, -6), (400, 0), (1200, -8), (4000, -16), (12000, -32)), 110 + c) * slow(L.n, 120 + c, 0.15, 5) * 0.34
        L.dry[:, c] += ring_noise(L.n, ((20, -90), (3000, -20), (7000, 0), (14000, -6)), 130 + c) * slow(L.n, 120 + c, 0.0, 5) ** 2 * 0.09
    t = np.arange(L.n) / SR
    buzz = np.sin(TAU * 4300 * t) * (0.5 + 0.5 * np.sign(np.sin(TAU * 21 * t))) * slow(L.n, 140, 0.0, 4) ** 3
    L.dry[:, 0] += buzz * 0.012
    L.dry[:, 1] += np.roll(buzz, SR * 5) * 0.012
    return L


def ambient_mountain():
    """Гора: далёкий гул, вздохи огня и бульканье лавы."""
    L, r = Loop(16), np.random.default_rng(8)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -30), (45, -4), (110, 0), (300, -10), (900, -20), (3000, -34)), 170 + c) * slow(L.n, 180 + c, 0.35, 4) * 0.42
        L.dry[:, c] += ring_noise(L.n, ((60, -60), (400, -12), (900, 0), (2400, -8), (7000, -22)), 190 + c) * slow(L.n, 200 + c, 0.0, 6) ** 2 * 0.12
    for i in range(34):
        f = r.uniform(70, 210)
        d = r.uniform(0.09, 0.2)
        drop(L, r.uniform(0, 16), sweep(f, f * r.uniform(1.6, 2.6), d) * np.sin(np.pi * T(d) / d) ** 2, r.uniform(0.05, 0.16), r.uniform(-0.8, 0.8), 0.35)
    for i in range(70):
        drop(L, r.uniform(0, 16), crackle(0.05, 40, 1200, 7000, 0.004), r.uniform(0.02, 0.09), r.uniform(-0.9, 0.9), 0.3)
    return L


def ambient_graveyard():
    """Погост: ветер в голых ветках, сверчки, филин и далёкий скрип калитки"""
    L, r = Loop(18), np.random.default_rng(9)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, WIND, 210 + c) * slow(L.n, 220 + c, 0.2, 5) * 0.4
        L.dry[:, c] += ring_noise(L.n, ((20, -90), (330, -50), (430, 0), (540, -50), (15000, -90)), 230 + c) * slow(L.n, 240 + c, 0.0, 6) ** 2 * 0.10
    t = np.arange(L.n) / SR
    for c, f in ((0, 3950), (1, 4420)):
        trill = np.sin(TAU * f * t) * np.clip(np.sin(TAU * (15 if c == 0 else 17) * t), 0, 1) * slow(L.n, 250 + c, 0.0, 9) ** 2
        L.dry[:, c] += trill * 0.02
    for when, side, f in ((2.6, -0.7, 392), (9.8, 0.6, 349), (14.3, -0.3, 392)):
        for i, d in enumerate((0.34, 0.16, 0.5)):  # у-ху-хуу
            hoot = sweep(f * (1.02 if i < 2 else 1.06), f * 0.94, d, 0.8) * np.sin(np.pi * T(d) / d) ** 0.9
            drop(L, when + (0, 0.5, 0.74)[i], fit(hoot, band(noise(d), 300, 700) * np.sin(np.pi * T(d) / d) * 0.12), 0.13, side, 1.4)
    d = 0.8
    creak = band(np.sign(np.sin(TAU * np.cumsum(90 + 60 * np.sin(np.pi * T(d) / d)) / SR)), 600, 2200) * np.sin(np.pi * T(d) / d)
    drop(L, 6.4, creak, 0.045, 0.8, 1.2)
    drop(L, 12.1, creak[::-1], 0.03, 0.7, 1.2)
    return L


def ambient_water():
    L, r = Loop(9), np.random.default_rng(5)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -60), (200, -14), (700, 0), (2200, -8), (7000, -24), (15000, -44)), 150 + c) * slow(L.n, 160 + c, 0.25, 9) * 0.26
    for i in range(26):
        f = r.uniform(380, 1300)
        drop(L, r.uniform(0, 9), sweep(f, f * r.uniform(1.3, 1.9), 0.07) * np.sin(np.pi * T(0.07) / 0.07) ** 2, r.uniform(0.02, 0.09), r.uniform(-0.8, 0.8), 0.4)
    return L


def ambient_hearth():
    L, r = Loop(8), np.random.default_rng(6)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -30), (70, 0), (240, -5), (800, -18), (4000, -34), (12000, -50)), 170 + c) * slow(L.n, 180 + c, 0.4, 14) * 0.34
    for i in range(70):
        k = r.uniform(0.002, 0.012)
        drop(L, r.uniform(0, 8), band(r.uniform(-1, 1, int(0.03 * SR)), 900, 8000) * np.exp(-T(0.03) / k * 1.6), r.uniform(0.05, 0.7) ** 1.6, r.uniform(-0.6, 0.6), 0.1)
    return L


def ambient_rain():
    """Дождь: ровный шорох листвы и частые капли."""
    L, r = Loop(12), np.random.default_rng(12)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -60), (300, -22), (1200, -8), (3500, 0), (8000, -4), (15000, -16)), 310 + c) * slow(L.n, 320 + c, 0.55, 5) * 0.26
        L.dry[:, c] += ring_noise(L.n, ((20, -40), (90, -14), (260, -8), (700, -14), (2400, -40)), 330 + c) * slow(L.n, 340 + c, 0.5, 5) * 0.16
    for i in range(260):
        f = r.uniform(1400, 5200)
        drop(L, r.uniform(0, 12), sweep(f, f * r.uniform(0.7, 1.3), 0.018) * np.exp(-T(0.018) * 260), r.uniform(0.02, 0.13), r.uniform(-1, 1), 0.2)
    return L


def ambient_gale():
    """Сильный ветер: тяжёлые порывы и свист."""
    L = Loop(14)
    for c in (0, 1):
        L.dry[:, c] += ring_noise(L.n, ((20, -40), (70, -10), (220, 0), (600, -6), (1500, -16), (5000, -30), (15000, -50)), 350 + c) * slow(L.n, 360 + c, 0.35, 7) * 0.5
        L.dry[:, c] += ring_noise(L.n, ((20, -90), (380, -50), (520, 0), (690, -50), (15000, -90)), 370 + c) * slow(L.n, 380 + c, 0.0, 9) ** 2 * 0.12
        L.dry[:, c] += ring_noise(L.n, ((20, -90), (2200, -26), (5200, 0), (13000, -12)), 390 + c) * slow(L.n, 360 + c, 0.1, 7) ** 2 * 0.08
    return L


AMBIENT = dict(rain=(ambient_rain, -32), gale=(ambient_gale, -31), forest=(ambient_forest, -33), quarry=(ambient_quarry, -34), snow=(ambient_snow, -32), desert=(ambient_desert, -33), mountain=(ambient_mountain, -31), graveyard=(ambient_graveyard, -32), water=(ambient_water, -29), hearth=(ambient_hearth, -29))


@sound('talk', 3, 0.34)
def talk(v):
    """слог речи: гласная из двух формант, высоту голоса каждого жителя задаёт игра"""
    d = 0.085
    t = T(d)
    f0 = 196 * (1 + 0.10 * np.sin(np.pi * t / d + v)) * (1.0, 1.09, 0.94)[v]
    ph = TAU * np.cumsum(f0) / SR
    voice = sum(np.sin(k * ph) / k for k in range(1, 16))
    low, high = ((680, 1150), (480, 900), (520, 1750))[v]
    x = band(voice, low * 0.8, low * 1.25) + 0.55 * band(voice, high * 0.85, high * 1.2) + 0.25 * band(voice, 120, 420)
    return x * np.sin(np.pi * np.minimum(1, t / d * 1.15)) ** 0.8


@sound('accept', 1, 0.62, 0.4)
def accept(v):
    """задание принято: удар барабана, валторны вверх и арфа"""
    harp = lambda f, d: pluck(f, d, 1.0, 0.9)
    horns = [at(b, brass(hz(note(n)), d)) * g for b, n, d, g in ((0.0, 'A3', 0.2, 0.7), (0.0, 'E4', 0.2, 0.7), (0.22, 'C4', 0.85, 0.7), (0.22, 'G4', 0.85, 0.7), (0.22, 'E5', 0.85, 0.5))]
    return fit(drum(60, 150, 5, 0.35), at(0.22, drum(72, 170, 5, 0.35)), *horns, at(0.3, chime(('C5', 'E5', 'G5', 'C6', 'E6'), 0.07, 0.4, harp)) * 0.8)


@sound('place', 1, 0.5, 0.5)
def place(v):
    """вошли в новое место: мягкий удар, порыв ветра, два колокола"""
    ring_ = lambda f, d: bell(f, d, 0.9, 0.4)
    return fit(drum(54, 120, 4, 0.1) * 0.9, whoosh(0.9, 500, 1500, 0.5, 0.4) * 0.3, at(0.12, chime(('E4', 'B4'), 0.16, 0.9, ring_)) * 0.8)


@sound('land', 1, 0.6, 0.5)
def land(v):
    """вошли в новую локацию: два удара и низкие валторны"""
    horns = [at(0.3, brass(hz(note(n)), 1.0)) * g for n, g in (('A2', 0.8), ('E3', 0.8), ('A3', 0.6), ('B3', 0.35))]
    return fit(drum(48, 120, 4, 0.2), at(0.3, drum(52, 130, 4, 0.2)), *horns, at(0.55, chime(('A4', 'E5', 'B5'), 0.12, 0.8, lambda f, d: bell(f, d, 0.8, 0.4))) * 0.4)



@sound('map', 1, 0.5, 0.25)
def map_(v):
    """развернули карту: шорох бумаги в три складки"""
    folds = [at(t, whoosh(d, a, b, 1.2, 0.35)) * g for t, d, a, b, g in ((0, 0.16, 1800, 4200, 0.7), (0.13, 0.14, 2600, 5200, 0.9), (0.25, 0.22, 3200, 1500, 1.0))]
    return fit(*folds, at(0.3, drum(150, 210, 14, 0.05)) * 0.25)


@sound('flag', 1, 0.55, 0.3)
def flag(v):
    """воткнули метку: древко в землю и короткий звон"""
    return fit(drum(95, 190, 12, 0.12) * 0.9, at(0.05, chime(('A4', 'E5'), 0.07, 0.35, lambda f, d: bell(f, d, 0.9))) * 0.5)


@sound('travel', 1, 0.62, 0.45)
def travel(v):
    """перенос по огню: вспышка, порыв и тёплый аккорд на выходе"""
    return fit(drum(60, 150, 5, 0.2) * 0.6, whoosh(0.7, 300, 2400, 0.6, 0.6) * 0.8, at(0.35, whoosh(0.6, 2200, 400, 0.6, 0.2)) * 0.5, at(0.42, chime(('D4', 'A4', 'D5', 'F#5'), 0.05, 0.9, lambda f, d: bell(f, d, 0.8, 0.3))) * 0.7)


@sound('thunder', 2, 0.7, 0.6)
def thunder(v):
    """гром: далёкий треск и долгий раскат"""
    d = 3.4
    t = T(d)
    roll = band(noise(d), 28, 210 - 40 * v) * np.exp(-t * 1.1) * (0.55 + 0.45 * np.interp(t, np.linspace(0, d, 26), rng.uniform(0, 1, 26)))
    crack = band(noise(0.5), 180, 2600) * np.exp(-T(0.5) * (9 - 2 * v)) * 0.35
    return fit(ramp(len(t), 0.05, 1.2) * roll * 2.2, crack, at(0.16, thump(70, 32, 0.9, 4)) * 0.9)


@sound('flutter', 2, 0.42, 0.1)
def flutter(v):
    """стайка снимается с земли: частые хлопки крыльев"""
    out = np.zeros(int(1.1 * SR))
    for b in range(5):
        when, beat = rng.uniform(0, 0.12), rng.uniform(0.052, 0.07)
        for i in range(11):
            x = band(noise(0.045), 260, 2400) * np.sin(np.pi * T(0.045) / 0.045) ** 2 * (1 - i / 12) * rng.uniform(0.5, 1)
            j = int((when + i * beat * (1 + i * 0.02)) * SR)
            out[j:j + len(x)] += x[:len(out) - j]
    return out


@sound('caw', 2, 0.4, 0.4)
def caw(v):
    """ворона: хриплое кар"""
    def one(d, f):
        t = T(d)
        ph = TAU * np.cumsum(f * (1 - 0.16 * t / d) * (1 + 0.03 * np.sin(TAU * 38 * t))) / SR
        x = sum(np.sin(k * ph) / k ** 0.7 for k in range(1, 12)) + noise(d) * 0.8
        return band(x, 700, 2600) * np.sin(np.pi * np.minimum(1, t / d * 1.0)) ** 0.7
    return fit(one(0.26, 520 - 40 * v), at(0.36, one(0.3, 490 - 40 * v)) * 0.9)


@sound('splash', 2, 0.42, 0.12)
def splash(v):
    """рыба плюхнулась: мягкий шлепок, брызги и пара пузырей"""
    drops = crackle(0.42, 60, 1400, 5200, 0.006) * np.linspace(1, 0, int(0.42 * SR) + int(0.05 * SR)) ** 1.4
    bubble = lambda f, d: sweep(f, f * 1.9, d, 1.6) * np.exp(-T(d) * 26) * ramp(int(d * SR), 0.003, 0.02)
    return fit(thump(170 - 15 * v, 78, 0.16, 24) * 0.8, whoosh(0.3, 900 + 120 * v, 2600, 1.2, 0.16) * 0.7, drops * 0.55, at(0.10, bubble(430 + 60 * v, 0.11)) * 0.5, at(0.19, bubble(610 - 50 * v, 0.09)) * 0.34)


if __name__ == '__main__':
    only = sys.argv[1:]
    total = 0
    for name, (make, variants, peak, room) in SOUNDS.items():
        if only and name not in only:
            continue
        for v in range(variants):
            synth.rng = rng = np.random.default_rng(sum(map(ord, name)) * 17 + v)
            x = make(v)
            if room:
                m = min(len(ROOM), int(0.9 * SR))
                tail = np.convolve(x, ROOM[:m]) if len(x) < 2000 else np.fft.irfft(np.fft.rfft(x, len(x) + m) * np.fft.rfft(ROOM[:m], len(x) + m))
                x = fit(x, tail * room)
            x = band(x, 45, None)
            keep = np.nonzero(np.abs(x) > np.abs(x).max() * 0.004)[0][-1] + 1
            x = x[:keep] * ramp(keep, 0.0005, min(0.05, keep / SR * 0.3))
            x = x / np.abs(x).max() * peak
            path = f"{OUT}/Sfx/{name}{'_' + str(v + 1) if variants > 1 else ''}.ogg"
            save(path, x, 3)
            total += os.path.getsize(path)
    for name, (make, target) in AMBIENT.items():
        if only and name not in only:
            continue
        synth.rng = rng = np.random.default_rng(len(name) * 31)
        x = soften(level(make().mix(hall(1.6, 5000, 9)), target))
        path = f'{OUT}/Ambient/{name}.ogg'
        save(path, x, 0)
        total += os.path.getsize(path)
        print(f'{name:8} {len(x) / SR:5.1f} с  громкость {loudness(x):6.1f}  пик {np.abs(x).max():.2f}  {os.path.getsize(path) // 1024} КБ')
    print('всего', total // 1024, 'КБ')
