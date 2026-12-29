"""Музыка игры. У каждой локации две дорожки одной длины: спокойная и боевая, вторая вступает поверх первой.

Запуск: OUT=../UnityProject/Assets/Resources/Audio/Music python music.py [forest quarry snow desert mountain graveyard boss]
"""
import os, sys, time
import numpy as np
from synth import *

OUT = os.environ.get('OUT', '/tmp/music')

# Телефонный динамик почти не играет низы, зато верх на нём помогает расслышать струны и флейту
PHONE = ((20, -30), (45, -8), (100, -2.5), (300, -1), (1000, 0.5), (2500, 5), (6000, 9), (12000, 8), (16000, 0))
PHONE_FIGHT = ((20, -30), (45, -11), (90, -5), (250, 0), (1000, 3), (2500, 6), (6000, 6), (12000, 4), (16000, 0))

CHORDS = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'sus': (0, 5, 7), '5': (0, 7)}


def chord(name):
    """'F#m7/E' → (бас, ноты аккорда), всё в пределах одной октавы от C3."""
    root, _, low = name.partition('/')
    k = 2 if len(root) > 1 and root[1] in '#b' else 1
    r = note(root[:k] + '3')
    tones = [r + i for i in CHORDS[root[k:]]]
    b = note(low + '2') if low else r - 12
    return b, tones


def line(text):
    """'E5 1.5 D5 .5 | - 1' → [(доля, длина, нота)]. Черта для глаз, минус это пауза."""
    out, at, w = [], 0.0, text.replace('|', ' ').split()
    for n, d in zip(w[::2], w[1::2]):
        d = float(d)
        if n != '-':
            out.append((at, d, note(n)))
        at += d
    return out, at


class Song:
    def __init__(self, name, bpm, bars, room=2.2, dark=4200):
        self.name, self.beat, self.bars = name, 60.0 / bpm, bars
        self.length = bars * 4 * self.beat
        self.calm, self.fight = Loop(self.length), Loop(self.length)
        self.ir = hall(room, dark)
        self.r = np.random.default_rng(len(name) * 101 + bpm)

    def human(self, ms=9):
        return self.r.normal(0, ms / 1000)

    def sing(self, loop, text, start_bar, make, gain, pan=0.0, wet=0.5, hold=0.96):
        notes, beats = line(text)
        for at, d, m in notes:
            loop.add((start_bar * 4 + at) * self.beat + self.human(6), make(hz(m), d * self.beat * hold), gain * self.r.uniform(0.9, 1.05), pan, wet)
        return beats

    def pattern(self, loop, steps, hits, start=0, bars=None, swing=0.0):
        """steps: строка на такт, по символу на долю сетки. hits: символ → (волна, громкость, сторона)."""
        grid = 4.0 / len(steps[0])
        for bar in range(start, start + (bars or self.bars - start)):
            row = steps[bar % len(steps)]
            for i, ch in enumerate(row):
                if ch not in hits:
                    continue
                make, gain, pan = hits[ch]
                late = swing * grid if i % 2 else 0
                loop.add((bar * 4 + i * grid + late) * self.beat + self.human(4), make(), gain * self.r.uniform(0.82, 1.08), pan, 0.22)

    def save(self, calm=-23.0, fight=-22.0):
        for tag, loop, target in (('', self.calm, calm), ('_fight', self.fight, fight)):
            if not np.abs(loop.dry).max():
                continue
            x = tone(loop.mix(self.ir), PHONE_FIGHT if tag else PHONE)
            x = soften(level(x, target))
            save(f'{OUT}/{self.name}{tag}.ogg', x, 2 if not tag else 1)
            size = os.path.getsize(f'{OUT}/{self.name}{tag}.ogg') // 1024
            print(f'{self.name + tag:14} {len(x) / SR:6.2f} с  громкость {loudness(x):6.1f}  пик {np.abs(x).max():.2f}  {size} КБ', flush=True)


def forest():
    """Рыжий лес: арфа, тёплые струнные и флейта, ля минор."""
    s = Song('forest', 76, 16)
    c = 'Am G FM7 Em Am C G Dsus F G Am Am/G FM7 C Dm7 E'.split()
    for bar, name in enumerate(c):
        b, t = chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b), 3.4 * s.beat), 0.34, 0, 0.12)
        for k, m in enumerate(t[:3]):
            s.calm.add(at * s.beat, strings(hz(m + (12 if k == 0 else 0)), 4 * s.beat, 0.6), 0.15, 0, 0.5)
        up = [t[0], t[2], t[0] + 12, t[1] + 12, t[2] + 12, t[1] + 12, t[0] + 12, t[2]]
        if bar % 4 == 3:
            up[5:] = [t[0] + 24, t[2] + 12, t[1] + 12]
        for i, m in enumerate(up):
            s.calm.add((at + i / 2) * s.beat + s.human(), pluck(hz(m), 0.5, 0.75, 1.15), (0.30 if i % 4 == 0 else 0.21) * s.r.uniform(0.85, 1.1), -0.3 + 0.09 * i, 0.42)
        # боевая дорожка: низкие смычки ровными восьмыми
        for i in range(16):
            if i % 4 == 1:
                continue
            m = b + 12 if i % 8 != 6 else t[2]
            s.fight.add((at + i / 4) * s.beat + s.human(4), spicc(hz(m), 0.13), 0.42 if i % 4 == 0 else 0.26, -0.25, 0.16)
    s.sing(s.calm, 'E5 1.5 D5 .5 C5 1 A4 1 | G4 1 C5 1 E5 1.5 D5 .5 | D5 2 B4 1 G4 1 | A4 3 - 1 |'
                   'C5 1 D5 .5 E5 .5 F5 1 E5 1 | D5 1.5 E5 .5 D5 1 B4 1 | C5 1.5 B4 .5 A4 2 | E4 1 A4 1 C5 1 E5 1 |'
                   'F5 2 E5 1 C5 1 | E5 2 D5 1 C5 1 | D5 1.5 C5 .5 A4 1 F4 1 | E4 1 G#4 1 B4 2', 4, flute, 0.24, 0.22, 0.6)
    s.pattern(s.fight, ['D..tD.t.D..tD.tt', 'D..tD.t.D.dtD.tt'], {'D': (lambda: drum(66, 150, 7, 0.3), 0.8, 0), 'd': (lambda: drum(88, 190, 9, 0.3, 0.5), 0.5, 0.2), 't': (lambda: tek(390), 0.32, 0.3)})
    s.pattern(s.fight, ['s.s.s.s.s.s.s.ss'], {'s': (shaker, 0.12, -0.4)})
    s.save()


def quarry():
    """Старая каменоломня: низкие струны, маримба, далёкие удары кирок, ми минор."""
    s = Song('quarry', 72, 16, 2.8, 3400)
    c = 'Em Em C D Em G Am B7 C D Em Em/D Am C F B7'.split()
    dig = {1: (2.5, 1650), 3: (1.0, 2050), 6: (3.0, 1500), 9: (2.0, 1850), 11: (0.5, 1650), 14: (2.5, 2200)}
    for bar, name in enumerate(c):
        b, t = chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b), 3.6 * s.beat), 0.38, 0, 0.15)
        s.calm.add(at * s.beat, strings(hz(b + 12), 4 * s.beat, 1.0), 0.2, 0, 0.5)
        s.calm.add(at * s.beat, strings(hz(t[2]), 4 * s.beat, 1.0), 0.15, 0, 0.5)
        for i, k in enumerate((0, 2, 1, 2, 0, 2, 1, 2)):
            if i in (3, 6) and bar % 2:
                continue
            s.calm.add((at + i / 2) * s.beat + s.human(), marimba(hz(t[k] + (12 if i in (2, 5) else 0)), 0.4), 0.22 if i % 4 == 0 else 0.15, 0.35 - 0.1 * i, 0.4)
        s.calm.add(at * s.beat + s.human(), pluck(hz(b + 12), 1.2, 0.5, 1.4), 0.30, -0.25, 0.35)
        s.calm.add((at + 2.5) * s.beat + s.human(), pluck(hz(t[2]), 0.8, 0.5, 1.2), 0.2, -0.15, 0.35)
        if bar in dig:
            beat, f = dig[bar]
            for j in range(3):
                s.calm.add((at + beat + j * 0.5) * s.beat, metal(f, 0.8, 9), 0.06 - 0.012 * j, -0.6 if bar % 2 else 0.6, 1.4)
        for i in range(8):
            s.fight.add((at + i / 2) * s.beat + s.human(4), spicc(hz(b + (12 if i % 4 != 3 else 19)), 0.2), 0.42 if i % 2 == 0 else 0.3, -0.2, 0.2)
    s.sing(s.calm, 'E4 1 G4 1 B4 1.5 A4 .5 | G4 2 D4 1 G4 1 | A4 1.5 B4 .5 C5 1 A4 1 | B4 3 - 1 |'
                   'G4 1 E4 1 C5 1.5 B4 .5 | A4 2 F#4 1 A4 1 | G4 1.5 F#4 .5 E4 2 | - 1 E4 1 G4 1 B4 1 |'
                   'C5 1.5 B4 .5 A4 1 E4 1 | G4 2 E4 2 | F4 1 A4 1 C5 1 A4 1 | B4 2 F#4 1 D#4 1', 4, lambda f, d: flute(f, d, 0.035, True, 0.004), 0.22, 0.2, 0.65)
    s.pattern(s.fight, ['D...t.D.D...t.t.', 'D...t.D.D.D.t.tt'], {'D': (lambda: drum(52, 130, 5, 0.35, 1.0), 0.95, 0), 't': (lambda: tek(300, 0.25), 0.4, 0.25)})
    s.pattern(s.fight, ['..m...m...m...m.'], {'m': (lambda: metal(2600, 0.25, 22), 0.13, 0.45)})
    s.save()


def snow():
    """Снежный перевал: челеста, высокий хор, много воздуха, си минор."""
    s = Song('snow', 68, 16, 3.4, 6000)
    c = 'Bm G D A Bm G Em F#m G A Bm D/F# G D Em7 F#'.split()
    for bar, name in enumerate(c):
        b, t = chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b), 3.6 * s.beat), 0.26, 0, 0.2)
        for k, m in enumerate(t[:3]):
            s.calm.add(at * s.beat, choir(hz(m + 12), 4 * s.beat), 0.10, 0, 0.7)
        s.calm.add(at * s.beat, strings(hz(t[0] + 12), 4 * s.beat, 0.4, 0.9), 0.08, 0, 0.6)
        for i, k in enumerate((0, 1, 2, 3, 2, 1)):
            m = (t[0], t[1], t[2], t[0] + 12)[k] + 24
            s.calm.add((at + (0, .5, 1, 1.5, 2.5, 3)[i]) * s.beat + s.human(12), bell(hz(m), 0.6, 0.9), 0.13 * s.r.uniform(0.75, 1.1), 0.5 - 0.2 * i, 0.7)
        for i in range(16):
            if i % 4 in (1,) or i in (7, 15):
                continue
            s.fight.add((at + i / 4) * s.beat + s.human(4), spicc(hz((b + 12) if i % 8 < 4 else t[1] if i % 8 < 6 else t[2]), 0.12), 0.38 if i % 4 == 0 else 0.24, -0.2, 0.25)
    s.sing(s.calm, 'F#5 2 D5 1 B4 1 | D5 1.5 E5 .5 D5 1 B4 1 | G4 1 B4 1 E5 2 | C#5 3 - 1 |'
                   'B4 1 D5 1 G5 1.5 F#5 .5 | E5 2 C#5 1 E5 1 | F#5 1.5 E5 .5 D5 2 | A4 1 D5 1 F#5 1 A5 1 |'
                   'G5 2 F#5 1 D5 1 | F#5 2 E5 1 D5 1 | E5 1.5 D5 .5 B4 1 G4 1 | A#4 2 C#5 2', 4, lambda f, d: flute(f, d, 0.09, False, 0.008), 0.17, 0.15, 0.9)
    s.pattern(s.fight, ['D.....D.D...D...', 'D.....D.D...D.D.'], {'D': (lambda: drum(48, 120, 4.2, 0.3, 1.2), 0.95, 0)})
    s.pattern(s.fight, ['b.b.b.b.b.b.b.b.'], {'b': (lambda: metal(3300, 0.22, 20), 0.10, -0.35)})
    s.pattern(s.fight, ['....t.......t..t'], {'t': (lambda: tek(330, 0.25), 0.42, 0.3)})
    s.save(-24, -22)


def desert():
    """Знойные пески: уд, най и дарбука, лад хиджаз от ре."""
    s = Song('desert', 84, 16, 1.9, 5000)
    c = 'D5 D5 Eb D5 D Gm Cm D Gm Gm Eb D Cm Eb Cm7 D'.split()
    riff = 'D4 .5 D4 .25 Eb4 .25 F#4 .5 G4 .5 F#4 .5 Eb4 .5 D4 1 | A3 .5 D4 .5 F#4 .5 A4 .5 G4 .5 F#4 .5 Eb4 .5 D4 .5 |' \
           'Eb4 .5 G4 .5 Bb4 .5 A4 .25 G4 .25 F#4 .5 G4 .5 Eb4 1 | D4 .5 F#4 .5 A4 .5 G4 .25 F#4 .25 D4 2'
    oud = lambda f, d: pluck(f, d, 1.15, 0.7, 0.13, 0.5)
    s.sing(s.calm, riff, 0, oud, 0.34, -0.2, 0.3)
    for bar, name in enumerate(c):
        b, t = (note('D2'), [note('D3'), note('A3'), note('D4')]) if name == 'D5' else chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b), 3.2 * s.beat), 0.34, 0, 0.12)
        s.calm.add(at * s.beat, strings(hz(note('D3')), 4 * s.beat, 0.9), 0.13, 0, 0.5)
        s.calm.add(at * s.beat, strings(hz(note({'Gm': 'Bb3', 'Eb': 'G3', 'Cm': 'G3', 'Cm7': 'G3'}.get(name, 'A3'))), 4 * s.beat, 0.9), 0.10, 0, 0.5)
        if bar >= 4:
            for i, k in ((0, 0), (1.5, 1), (2, 2), (3, 1), (3.5, 0)):
                s.calm.add((at + i) * s.beat + s.human(), oud(hz(t[k % len(t)] + (12 if k == 0 and i else 0)), 0.4), 0.24 if i == 0 else 0.17, -0.25, 0.3)
        for i in (0, 1.5, 2, 3, 3.5):
            s.fight.add((at + i) * s.beat + s.human(4), spicc(hz(b + 12), 0.2), 0.36, -0.25, 0.15)
    s.sing(s.calm, 'A4 1 Bb4 .5 A4 .5 G4 1 F#4 1 | G4 1.5 A4 .5 Bb4 1 G4 1 | C5 1 Bb4 .5 A4 .5 G4 1 Eb4 1 | F#4 1 Eb4 1 D4 2 |'
                   'D5 2 C5 .5 Bb4 .5 A4 1 | Bb4 1.5 A4 .5 G4 2 | G4 1 Bb4 1 Eb5 1 D5 1 | D5 1 C5 .5 Bb4 .5 A4 2 |'
                   'C5 1 Bb4 .5 C5 .5 Eb5 1 C5 1 | Bb4 1 A4 .5 G4 .5 Bb4 2 | G4 .5 A4 .5 Bb4 .5 A4 .5 G4 1 Eb4 1 | F#4 1 G4 .5 F#4 .5 D4 2',
           4, lambda f, d: flute(f, d, 0.13, False, 0.011), 0.24, 0.25, 0.55)
    s.pattern(s.calm, ['....j.......j...'], {'j': (lambda: metal(4200, 0.18, 24), 0.05, 0.5)})
    dum, tk, ka = (lambda: drum(74, 170, 8, 0.25, 0.6)), (lambda: tek(520, 0.18)), (lambda: tek(610, 0.12, 0.7))
    s.pattern(s.fight, ['D.t.k.t.D.k.t.k.', 'D.t.kkt.D.D.t.kk'], {'D': (dum, 0.95, 0), 't': (tk, 0.5, 0.2), 'k': (ka, 0.26, 0.35)})
    s.pattern(s.fight, ['j.jjj.jjj.jjj.jj'], {'j': (lambda: metal(4600, 0.1, 40), 0.07, -0.4)})
    s.save()


def mountain():
    """Огненная гора: наковальня, низкий хор и валторны, фригийский лад от ми."""
    s = Song('mountain', 76, 16, 2.8, 3800)
    c = 'E5 E5 F5 E5 Em Em F G Am G F Em Am F Em E5'.split()
    for bar, name in enumerate(c):
        five = name.endswith('5')
        b, t = chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b if b > note('D2') else b + 12), 3.7 * s.beat), 0.36, 0, 0.15)
        for m in t:
            s.calm.add(at * s.beat, choir(hz(m if five else m + 12), 4 * s.beat, 0.8, 1.2), 0.11 if five else 0.09, 0, 0.6)
        s.calm.add(at * s.beat, strings(hz(t[0]), 4 * s.beat, 0.95, 1.1), 0.12, 0, 0.5)
        # Струна мерцает на слабых долях, как угли
        for i, k in ((0.5, 0), (1.5, 1), (2.5, 2 % len(t)), (3.25, 1)):
            s.calm.add((at + i) * s.beat + s.human(14), pluck(hz(t[k] + 12), 0.9, 0.55, 1.3, 0.3), 0.13 * s.r.uniform(0.7, 1.1), -0.35 + 0.25 * i, 0.5)
        root = t[0] if t[0] < note('G3') else t[0] - 12
        fig = (0, 0, 0, 1, 0, 0, 7, 0) if bar % 2 == 0 else (0, 0, 0, 1, 0, 3, 1, 0)
        for i, k in enumerate(fig):
            s.fight.add((at + i / 2) * s.beat + s.human(3), spicc(hz(root + k), 0.16), 0.46 if i in (0, 3, 6) else 0.3, -0.25, 0.2)
        if bar % 4 == 3:
            for m in t[:2]:
                s.fight.add((at + 2) * s.beat, brass(hz(m), 1.8 * s.beat), 0.2, 0.15, 0.4)
    s.sing(s.calm, 'E4 2 F4 1 E4 1 | B4 3 A4 1 | A4 1 G4 1 F4 2 | G4 1 F4 .5 G4 .5 B4 2 |'
                   'C5 2 B4 1 A4 1 | B4 1.5 A4 .5 G4 2 | A4 1 G4 1 F4 1 A4 1 | G4 1 F4 1 E4 2 |'
                   'E5 2 D5 1 C5 1 | C5 1 B4 1 A4 1 F4 1 | G4 1.5 A4 .5 B4 2 | F4 1 E4 3', 4, lambda f, d: flute(f, d, 0.16, True, 0.012), 0.21, 0.2, 0.7)
    anvil = lambda: fit_(metal(1240, 0.9, 6), metal(2130, 0.5, 9))
    s.pattern(s.calm, ['a...............', '........a...a...'], {'a': (anvil, 0.05, 0.4)})
    s.pattern(s.fight, ['....a.......a...', '....a.......a.a.'], {'a': (anvil, 0.12, 0.3)})
    big, mid = (lambda: drum(44, 120, 3.6, 0.35, 1.3)), (lambda: drum(70, 160, 7, 0.35, 0.7))
    s.pattern(s.fight, ['D.....D.D.....d.', 'D.....D.D..d.dd.'], {'D': (big, 0.95, 0), 'd': (mid, 0.55, -0.2)})
    s.pattern(s.fight, ['s.s.s.s.s.s.s.ss'], {'s': (shaker, 0.08, -0.4)})
    s.save(-23, -21.5)


def graveyard():
    """Старый погост: колокол, челеста и низкий хор, гармонический до минор. В бою «пляска смерти»: костяной ксилофон и смычки."""
    s = Song('graveyard', 72, 16, 3.2, 3400)
    c = 'Cm Cm Ab G7 Cm Fm G7 G7 Ab Bb Cm Cm Fm Ab G7 G7'.split()
    for bar, name in enumerate(c):
        b, t = chord(name)
        at = bar * 4
        s.calm.add(at * s.beat, bass(hz(b if b > note('D2') else b + 12), 3.8 * s.beat), 0.32, 0, 0.2)
        for m in t[:3]:
            s.calm.add(at * s.beat, choir(hz(m), 4 * s.beat, 1.0, 1.4), 0.10, 0, 0.7)
        s.calm.add(at * s.beat, strings(hz(t[1] + 12), 4 * s.beat, 1.0, 1.4), 0.08, 0.2, 0.6)
        # Челеста: разложенный аккорд, последняя нота на полтона ниже тянет вперёд
        steps = ((0.5, t[0] + 24), (1, t[1] + 24), (1.5, t[2] + 24), (2.5, t[1] + 24), (3, t[0] + 23 if bar % 4 == 3 else t[2] + 12), (3.5, t[1] + 12))
        for i, m in steps:
            s.calm.add((at + i) * s.beat + s.human(12), bell(hz(m), 0.10, 1.1, 0.35), 0.085 * s.r.uniform(0.7, 1.1), -0.4 + 0.2 * i, 0.9)
        if bar % 4 == 0:
            s.calm.add(at * s.beat, fit_(bell(hz(note('C3')), 0.2, 4.2, 0.2), bell(hz(note('Eb4')), 0.2, 3.0, 0.4)), 0.3, 0.35, 1.0)  # колокол часовни
        # Ксилофон скачет по аккорду, как кости
        fig = (0, None, 1, 2, None, 1, 2, 0) if bar % 2 == 0 else (2, 1, None, 2, 1, None, 0, 1)
        for i, k in enumerate(fig):
            if k is not None:
                s.fight.add((at + i / 2) * s.beat + s.human(3), marimba(hz(t[k] + 24), 0.16), 0.3 if i % 4 == 0 else 0.22, 0.3 - 0.08 * i, 0.3)
        low = t[0] if t[0] < note('G3') else t[0] - 12
        for i, k in enumerate((0, 0, 3, 0, 7, 0, 3, -1) if bar % 2 == 0 else (0, 0, 3, 0, 8, 7, 3, 0)):
            third = t[1] - t[0]
            s.fight.add((at + i / 2) * s.beat + s.human(3), spicc(hz(low + (third if k == 3 else k)), 0.15), 0.42 if i in (0, 4) else 0.27, -0.25, 0.2)
        if bar % 4 >= 2:
            for m in t[:2]:
                s.fight.add((at + 2) * s.beat, brass(hz(m), 1.7 * s.beat), 0.17, 0.12, 0.45)
    s.sing(s.calm, 'G4 2 Eb4 1 F4 1 | G4 3 - 1 | Ab4 1.5 G4 .5 F4 1 Eb4 1 | D4 3 - 1 |'
                   'Eb4 1.5 F4 .5 G4 2 | Ab4 1 C5 1 Bb4 1 Ab4 1 | G4 2 F4 1 D4 1 | B3 3 - 1 |'
                   'C5 2 Bb4 1 Ab4 1 | Bb4 2 F4 1 D4 1 | Eb4 1 G4 1 C5 2 | B4 1 C5 1 G4 2 |'
                   'Ab4 2 F4 1 Ab4 1 | G4 1 Eb4 1 C4 2 | D4 1.5 Eb4 .5 F4 1 Ab4 1 | G4 1 F4 1 D4 2', 0, lambda f, d: strings(f, d, 0.35, 0.22, 0.5, 2), 0.2, -0.15, 0.6)
    s.pattern(s.fight, ['k..k..k.k..k.kk.', 'k..k..k.k.kk.k..'], {'k': (lambda: tek(620, 0.09, 1.3), 0.16, 0.45)})
    big, mid = (lambda: drum(46, 125, 3.8, 0.35, 1.3)), (lambda: drum(74, 165, 7, 0.35, 0.7))
    s.pattern(s.fight, ['D.....d.D.......', 'D.....d.D...d.d.'], {'D': (big, 0.9, 0), 'd': (mid, 0.5, -0.2)})
    s.pattern(s.fight, ['s.s.s.s.s.s.s.s.'], {'s': (shaker, 0.06, -0.4)})
    s.save(-23, -21.5)


def fit_(a, b):
    """Два звука разной длины вместе."""
    n = max(len(a), len(b))
    return np.pad(a, (0, n - len(a))) + 0.6 * np.pad(b, (0, n - len(b)))


def boss():
    """Бой с боссом: смычки шестнадцатыми, большие барабаны, валторны и хор, ре минор."""
    s = Song('boss', 126, 24, 2.4, 4200)
    c = 'Dm Dm Bb Bb Gm Gm A A Dm Dm F F Bb Bb C C Gm Gm Bb Bb A A A7 A7'.split()
    L = s.calm
    for bar, name in enumerate(c):
        b, t = chord(name)
        at = bar * 4
        fig = (0, 0, 12, 0, 0, 0, t[1] - t[0], 0) if bar % 2 == 0 else (0, 0, 12, 0, t[2] - t[0], 0, t[1] - t[0], 0)
        for i, k in enumerate(fig):
            L.add((at + i / 2) * s.beat + s.human(3), spicc(hz(b + 12 + k), 0.13), 0.5 if i % 2 == 0 else 0.36, -0.3, 0.2)
            if bar >= 8:
                L.add((at + i / 2 + 0.25) * s.beat + s.human(3), spicc(hz(b + 12), 0.08), 0.2, 0.3, 0.2)
        L.add(at * s.beat, bass(hz(b), 3.6 * s.beat), 0.42, 0, 0.12)
        if bar % 2 == 0:
            for m in t[:3]:
                L.add(at * s.beat, choir(hz(m + 12), 8 * s.beat, 0.5, 0.6), 0.10, 0, 0.6)
        if bar < 8 and bar % 2 == 1:
            for m in t[:3]:
                L.add((at + 3) * s.beat, brass(hz(m), 0.8 * s.beat), 0.16, 0.1, 0.4)
    s.sing(L, 'D4 2 F4 1 A4 1 | G4 3 F4 1 | A4 2 C5 1 A4 1 | G4 2 F4 2 | D5 3 C5 1 | Bb4 2 F4 2 | E4 2 G4 2 | C5 4 |'
              'Bb4 2 A4 1 G4 1 | D4 4 | D4 1 F4 1 Bb4 2 | A4 2 F4 2 | E4 2 A4 2 | C#5 4 | E5 2 D5 1 C#5 1 | A4 4', 8, brass, 0.34, 0.1, 0.45)
    big, mid = (lambda: drum(46, 130, 4.0, 0.4, 1.3)), (lambda: drum(78, 180, 7, 0.4, 0.7))
    s.pattern(L, ['D..d..D.D..d.d..', 'D..d..D.D.d.d.dd'], {'D': (big, 0.95, 0), 'd': (mid, 0.6, 0.2)})
    s.pattern(L, ['....t.......t...', '....t.......t.tt'], {'t': (lambda: tek(280, 0.3), 0.5, -0.2)}, 8)
    s.pattern(L, ['s.sss.sss.sss.ss'], {'s': (shaker, 0.09, 0.4)}, 8)
    s.save(-20.5)


SONGS = dict(forest=forest, quarry=quarry, snow=snow, desert=desert, mountain=mountain, graveyard=graveyard, boss=boss)
if __name__ == '__main__':
    for n in sys.argv[1:] or SONGS:
        t = time.time()
        SONGS[n]()
        print(f'   {time.time() - t:.0f} с', flush=True)
