"""Инструменты для музыки и звуков: струны, флейты, колокольчики, барабаны, зал. Всё считается формулами, чужих записей нет."""
import os, subprocess, tempfile
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 32000
TAU = np.pi * 2
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def note(name):
    """'C#5' → номер ноты."""
    base = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[name[0]]
    return base + name.count('#') - name[1:].count('b') + 12 * (int(name[-1]) + 1)


def T(seconds):
    return np.arange(int(seconds * SR)) / SR


def band(x, low=None, high=None, order=2):
    """Фильтр: оставить полосу от low до high."""
    if low and high:
        sos = butter(order, [low, min(high, SR * 0.49)], 'band', fs=SR, output='sos')
    elif low:
        sos = butter(order, low, 'high', fs=SR, output='sos')
    else:
        sos = butter(order, min(high, SR * 0.49), 'low', fs=SR, output='sos')
    return sosfilt(sos, x)


def noise(seconds):
    return rng.uniform(-1, 1, int(seconds * SR))


def ramp(n, a, r):
    """Плавное начало длиной a и плавный конец длиной r секунд."""
    e = np.ones(n)
    i, o = min(n, max(1, int(a * SR))), min(n, max(1, int(r * SR)))
    e[:i] *= np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    e[-o:] *= np.cos(np.linspace(0, np.pi / 2, o)) ** 2
    return e


# ---------- Инструменты: (частота, длительность) → волна ----------
def pluck(f, d, bright=1.0, ring=1.0, spot=0.21, buzz=0.0):
    """Щипок струны: гармоники с разным затуханием. spot — место щипка, buzz — дребезг, как у уда."""
    t = T(d + 1.6 * ring)
    out = np.zeros_like(t)
    for n in range(1, 25):
        fn = f * n * np.sqrt(1 + 0.00012 * n * n)
        if fn > SR * 0.45:
            break
        a = np.sin(np.pi * n * spot) / n ** (1.5 - 0.35 * bright)
        out += a * np.exp(-t * (1.5 + 0.75 * n + f * 0.0016 * n) / ring) * np.sin(TAU * fn * t + n * 0.7)
    if buzz:
        out += buzz * np.tanh(out * 5) * np.exp(-t * 7) * 0.25
    k = int(0.012 * SR)
    out[:k] += band(noise(0.012), 700, 6000) * np.linspace(1, 0, k) * 0.22 * bright
    return out * ramp(len(t), 0.0015, 0.12)


def bell(f, d, ring=1.0, soft=0.0):
    """Челеста: почти чистый тон и короткий звон сверху."""
    t = T(d + 2.4 * ring)
    out = np.zeros_like(t)
    for r, a, k in ((1, 1, 1.7), (2, 0.28, 2.6), (3.01, 0.12 * (1 - soft), 4.5), (4.18, 0.2 * (1 - soft), 9), (6.9, 0.07 * (1 - soft), 16)):
        if f * r < SR * 0.45:
            out += a * np.exp(-t * k / ring) * np.sin(TAU * f * r * t)
    return out * ramp(len(t), 0.002 + soft * 0.01, 0.2)


def marimba(f, d):
    t = T(min(d + 0.5, 1.1))
    out = np.sin(TAU * f * t) * np.exp(-t * 5) + 0.3 * np.sin(TAU * f * 3.95 * t) * np.exp(-t * 14) + 0.1 * np.sin(TAU * f * 9.2 * t) * np.exp(-t * 40)
    return out * ramp(len(t), 0.001, 0.08)


def flute(f, d, air=0.05, odd=False, vibrato=0.006):
    """Флейта. odd — только нечётные гармоники, получается дудочка с деревянным тоном."""
    t = T(d + 0.12)
    vib = vibrato * np.sin(TAU * 5.1 * t) * np.clip((t - 0.25) * 2.5, 0, 1)
    slide = -0.012 * np.exp(-t * 26)
    ph = TAU * np.cumsum(f * (1 + vib + slide)) / SR
    parts = ((1, 1), (3, 0.34), (5, 0.12), (7, 0.05)) if odd else ((1, 1), (2, 0.32), (3, 0.11), (4, 0.035))
    out = sum(a * np.sin(ph * n) for n, a in parts)
    out = out * (0.86 + 0.14 * np.sin(TAU * 5.1 * t + 0.6) * np.clip((t - 0.25) * 2, 0, 1))
    out += band(noise(len(t) / SR + 0.001)[:len(t)], f * 0.9, min(f * 3.5, 9000)) * air * (1 + 2.5 * np.exp(-t * 18))
    return out * ramp(len(t), 0.055, 0.12)


def strings(f, d, dark=0.0, attack=0.5, release=0.9, voices=3):
    """Мягкие струнные: несколько чуть расстроенных голосов. Возвращает стерео."""
    t = T(d + release)
    out = np.zeros((len(t), 2))
    for v in range(voices):
        det = 1 + (v - (voices - 1) / 2) * 0.0032
        drift = 0.0012 * np.sin(TAU * (0.31 + 0.13 * v) * t + v * 2)
        ph = TAU * np.cumsum(f * det * (1 + drift)) / SR + v * 2.1
        w = np.zeros_like(t)
        for n in range(1, 13):
            if f * n > SR * 0.42:
                break
            w += np.sin(ph * n + n * v) / n ** (1.25 + 0.55 * dark) / (1 + (f * n / (2600 - 1500 * dark)) ** 2)
        p = 0.5 + 0.38 * (v - (voices - 1) / 2) / max(1, (voices - 1) / 2)
        out[:, 0] += w * np.sqrt(1 - p)
        out[:, 1] += w * np.sqrt(p)
    return out / voices * ramp(len(t), attack, release)[:, None]


def choir(f, d, attack=0.7, release=1.0):
    """Хор на «а»: гармоники поднимаются там, где у голоса форманты."""
    t = T(d + release)
    out = np.zeros((len(t), 2))
    for v in range(4):
        ph = TAU * np.cumsum(f * (1 + (v - 1.5) * 0.0028 + 0.004 * np.sin(TAU * (4.6 + 0.35 * v) * t + v))) / SR + v * 1.3
        w = np.zeros_like(t)
        for n in range(1, 18):
            fn = f * n
            if fn > 5000:
                break
            form = np.exp(-((fn - 760) / 260) ** 2) + 0.55 * np.exp(-((fn - 1180) / 260) ** 2) + 0.16 * np.exp(-((fn - 2700) / 420) ** 2) + 0.12
            w += form * np.sin(ph * n + n * v * 0.7) / n ** 0.35
        out[:, v % 2] += w * 0.75
        out[:, 1 - v % 2] += w * 0.35
    return out * 0.32 * ramp(len(t), attack, release)[:, None]


def brass(f, d):
    """Валторна: чем громче, тем ярче."""
    t = T(d + 0.18)
    env = ramp(len(t), 0.07, 0.18)
    ph = TAU * np.cumsum(f * (1 - 0.01 * np.exp(-t * 30) + 0.003 * np.sin(TAU * 4.8 * t) * np.clip(t - 0.3, 0, 1))) / SR
    out = sum(np.sin(ph * n) / n ** 1.05 * env ** (1 + n * 0.28) / (1 + (f * n / 1500) ** 2) for n in range(1, 13) if f * n < SR * 0.42)
    return out * 0.9


def spicc(f, d=0.16, bite=1.0):
    """Короткий удар смычком: двигает музыку вперёд."""
    t = T(d + 0.12)
    out = np.zeros_like(t)
    for det in (0.997, 1.0, 1.0035):
        for n in range(1, 14):
            if f * n > SR * 0.42:
                break
            out += np.sin(TAU * f * det * n * t + n * det * 40) / n ** 1.15 / (1 + (f * n / 2200) ** 2)
    k = int(0.02 * SR)
    out[:k] += band(noise(0.02), 1200, 5000)[:k] * np.linspace(1, 0, k) * 0.7 * bite
    return out / 3 * np.exp(-t * 9) * ramp(len(t), 0.006, 0.08)


def bass(f, d):
    t = T(d + 0.35)
    out = np.sin(TAU * f * t) + 0.42 * np.sin(TAU * 2 * f * t) * np.exp(-t * 3) + 0.16 * np.sin(TAU * 3 * f * t) * np.exp(-t * 6)
    return out * np.exp(-t * 1.1) * ramp(len(t), 0.008, 0.3)


# ---------- Ударные ----------
def drum(low=62, high=150, decay=6.0, skin=0.25, d=0.8):
    """Барабан: тон быстро падает от high к low, сверху хлопок кожи."""
    t = T(d)
    ph = TAU * np.cumsum(low + (high - low) * np.exp(-t * 34)) / SR
    out = np.sin(ph) * np.exp(-t * decay) + 0.25 * np.sin(ph * 1.59 + 1) * np.exp(-t * decay * 2.4)
    return (out + band(noise(d), 250, 2600) * np.exp(-t * 55) * skin * 2.2) * ramp(len(t), 0.001, 0.1)


def tek(f=420, d=0.22, dry=1.0):
    """Звонкий удар по краю."""
    t = T(d)
    out = 0.6 * np.sin(TAU * f * t) * np.exp(-t * 38) + 0.4 * np.sin(TAU * f * 2.27 * t) * np.exp(-t * 48)
    return (out + band(noise(d), 1500, 7000) * np.exp(-t * 60) * 0.9 * dry) * ramp(len(t), 0.0008, 0.05)


def shaker(d=0.09, low=5200, soft=0.4):
    x = band(noise(d), low, 14000)
    n = len(x)
    i = max(1, int(n * soft))
    e = np.concatenate([np.linspace(0, 1, i), np.exp(-np.linspace(0, 5, n - i))])
    return x * e


def metal(f=1900, d=0.7, damp=7.0):
    """Кирка по камню, бубенцы: негармоничный звон."""
    t = T(d)
    out = sum(a * np.sin(TAU * f * r * t + r) * np.exp(-t * damp * (0.7 + 0.35 * r)) for r, a in ((1, 1), (1.483, 0.7), (2.13, 0.55), (2.87, 0.4), (3.71, 0.25)) if f * r < SR * 0.46)
    k = int(0.004 * SR)
    out[:k] += noise(0.004)[:k] * 0.8
    return out * ramp(len(t), 0.0006, 0.1) * 0.5


# ---------- Зал и запись ----------
def hall(seconds=2.2, dark=4200, seed=3):
    r = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    ir = r.normal(0, 1, (n, 2)) * np.exp(-t * 6.9 / seconds)[:, None]
    ir[:int(0.012 * SR)] *= 0.1
    for c in range(2):
        ir[:, c] = band(band(ir[:, c], None, dark, 1), 180, None, 1)
    return ir / np.sqrt((ir ** 2).sum(0)).mean()


class Loop:
    """Кольцо длиной ровно в loop секунд: хвосты нот и эхо переходят из конца в начало, поэтому стык не слышен."""
    def __init__(self, seconds):
        self.n = int(round(seconds * SR))
        self.dry = np.zeros((self.n, 2))
        self.wet = np.zeros((self.n, 2))

    def add(self, at, wave, gain=1.0, pan=0.0, wet=0.3):
        if wave.ndim == 1:
            p = (pan + 1) / 2
            wave = np.stack([wave * np.sqrt(1 - p), wave * np.sqrt(p)], 1) * 1.414
        i = int(round(at * SR)) % self.n
        while len(wave):
            k = min(len(wave), self.n - i)
            self.dry[i:i + k] += wave[:k] * gain
            self.wet[i:i + k] += wave[:k] * gain * wet
            wave = wave[k:]
            i = 0

    def mix(self, ir):
        out = np.empty_like(self.dry)
        for c in range(2):
            pad = np.zeros(self.n)
            m = min(self.n, len(ir))
            pad[:m] = ir[:m, c]
            out[:, c] = self.dry[:, c] + np.fft.irfft(np.fft.rfft(self.wet[:, c]) * np.fft.rfft(pad), self.n)
        return out


def tone(x, curve):
    """Эквалайзер по точкам (частота, дБ). Считает кольцом, поэтому стык остаётся ровным."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = 10 ** (np.interp(np.log(np.maximum(f, 5)), [np.log(a) for a, _ in curve], [b for _, b in curve]) / 20)
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c]) * g, len(x)) for c in range(x.shape[1])], 1)


def soften(x, peak=0.89):
    """Мягкий потолок вместо обрезания пиков."""
    m = np.abs(x).max()
    if m < 1e-9:
        return x
    k = np.tanh(x * 1.15) / np.tanh(1.15)
    return k * min(1, peak / np.abs(k).max())


def loudness(x):
    """Громкость по средним и высоким частотам, как её слышно с телефона."""
    m = x if x.ndim == 1 else x.mean(1)
    m = band(m, 150, None)
    return 20 * np.log10(np.sqrt((m ** 2).mean()) + 1e-9)


def level(x, target):
    return x * 10 ** ((target - loudness(x)) / 20)


def save(path, x, quality=2):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix='.wav') as f:
        wavfile.write(f.name, SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f.name, '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact',
                        '-c:a', 'libvorbis', '-q:a', str(quality), path], check=True)
