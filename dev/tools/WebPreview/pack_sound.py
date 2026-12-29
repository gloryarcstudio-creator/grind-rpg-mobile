# Собирает звук в один файл art/sound.wasm (обёртка та же, что у моделей, см. pack.py).
# В проекте лежит ogg, а сюда кладётся mp3: его умеют все браузеры, и Safari тоже.
# У колец по краям добавлен запас, чтобы задержка кодека не попала на стык.
import concurrent.futures as cf, glob, hashlib, os, struct, subprocess, sys
root, out, cache = '../../UnityProject/Assets/Resources/Audio/', sys.argv[1], '/tmp/web-sound'
PAD, RATE = 0.25, 32000
os.makedirs(cache, exist_ok=True)

def one(f):
    name = 'Audio/' + f[len(root):-4]
    loop = '/Sfx/' not in f
    raw = open(f, 'rb').read()
    kept = f'{cache}/{hashlib.md5(raw + name.encode()).hexdigest()}.mp3'
    ch = '2' if loop and not name.endswith('_fight') else '1'
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', ch, '-ar', str(RATE), '-'], capture_output=True, check=True).stdout
    size = 2 * int(ch)
    seconds = len(pcm) / size / RATE
    if not os.path.exists(kept):
        k = int(PAD * RATE) * size
        body = pcm[-k:] + pcm + pcm[:k] if loop else pcm
        rate = ['-b:a', '64k' if ch == '2' else '40k'] if loop else ['-q:a', '6']
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ac', ch, '-ar', str(RATE), '-i', '-', '-map_metadata', '-1', '-c:a', 'libmp3lame', *rate, kept], input=body, check=True)
    d = open(kept, 'rb').read()
    n = name.encode()
    return bytes([len(n)]) + n + struct.pack('<ffI', PAD if loop else 0, seconds if loop else 0, len(d)) + d

def leb(n):
    b = b''
    while True:
        b += bytes([n & 127 | (128 if n > 127 else 0)])
        n >>= 7
        if not n: return b
with cf.ThreadPoolExecutor(4) as pool:
    data = b''.join(pool.map(one, sorted(glob.glob(root + '**/*.ogg', recursive=True))))
body = b'\x05sound' + data
open(out + '/sound.wasm', 'wb').write(b'\0asm\1\0\0\0\0' + leb(len(body)) + body)
print('звук', os.path.getsize(out + '/sound.wasm') >> 10, 'КБ')
