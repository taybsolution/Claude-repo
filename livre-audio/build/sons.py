# Génère une musique d'ambiance douce (pads + arpège piano) et des effets sonores.
import numpy as np, wave, sys, os
SR = 44100
out = sys.argv[1]
os.makedirs(out, exist_ok=True)

def save(name, x):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    st = x if x.ndim == 2 else np.stack([x, x], 1)
    with wave.open(os.path.join(out, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())

def note(f, dur, decay=1.5, harm=(1, .5, .25, .12)):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2*np.pi*f*(i+1)*t) for i, a in enumerate(harm))
    env = np.minimum(t / 0.01, 1) * np.exp(-t / decay)
    return s * env

def midi(m): return 440 * 2 ** ((m - 69) / 12)

# Progression apaisante : Cmaj7 - Am7 - Fmaj7 - G6 (8 s chacun)
chords = [[48, 55, 59, 64], [45, 52, 55, 60], [41, 48, 52, 57], [43, 50, 55, 59]]
cd = 8.0; loop = len(chords) * cd; N = int(loop * SR)
L = np.zeros(N); R = np.zeros(N)
t_all = np.arange(N) / SR
rng = np.random.default_rng(7)
for ci, ch in enumerate(chords):
    s0 = int(ci * cd * SR); n = int(cd * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / cd) ** 0.6  # fondu doux de chaque accord
    for m in ch:
        f = midi(m)
        pad = (np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*2*f*t + 1)) * env
        L[s0:s0+n] += pad * (1 + 0.003*np.sin(2*np.pi*0.2*t))
        R[s0:s0+n] += np.sin(2*np.pi*f*1.003*t) * env + 0.3*np.sin(2*np.pi*2*f*1.003*t) * env
    # arpège de piano doux, une note toutes les 1 s
    arp = [m + 12 for m in ch] + [ch[1] + 24, ch[2] + 12]
    for k in range(8):
        m = arp[(k * 3) % len(arp)]
        nt = note(midi(m), 3.0, decay=1.2) * 0.9
        st = s0 + int(k * SR)
        e = min(st + len(nt), N)
        pan = rng.uniform(0.3, 0.7)
        L[st:e] += nt[:e-st] * (1 - pan) * 2.2
        R[st:e] += nt[:e-st] * pan * 2.2
# réverbération simple par échos amortis
def reverb(x):
    y = x.copy()
    for d, g in [(0.031, .5), (0.047, .4), (0.071, .35), (0.113, .3), (0.163, .25), (0.241, .2)]:
        k = int(d * SR); y[k:] += g * x[:-k]
    return y
L, R = reverb(L), reverb(R)
music = np.stack([L, R], 1)
save('musique_boucle.wav', music)

# Effet 1 : carillon de transition (cloches cristallines)
t = np.arange(int(3.5 * SR)) / SR; ch = np.zeros_like(t)
for i, m in enumerate([84, 88, 91, 96]):
    st = int(i * 0.18 * SR)
    nt = note(midi(m), 3.5 - i*0.18, decay=0.9, harm=(1, 0, .3, 0, .1))
    ch[st:st+len(nt)] += nt[:len(ch)-st]
save('carillon.wav', reverb(ch))

# Effet 2 : pièces de monnaie (tintements métalliques)
t = np.arange(int(1.6 * SR)) / SR; coins = np.zeros_like(t)
for i in range(7):
    st = int(rng.uniform(0, 0.9) * SR); n = int(0.5 * SR); tt = np.arange(n) / SR
    f = rng.uniform(2500, 5200)
    s = (np.sin(2*np.pi*f*tt) + .6*np.sin(2*np.pi*f*2.76*tt) + .4*np.sin(2*np.pi*f*5.4*tt)) * np.exp(-tt/0.09)
    s[:200] += rng.normal(0, 1, 200) * np.linspace(1, 0, 200)
    e = min(st + n, len(coins)); coins[st:e] += s[:e-st] * rng.uniform(.5, 1)
save('pieces.wav', reverb(coins))

# Effet 3 : souffle « whoosh » doux
n = int(1.8 * SR); t = np.arange(n) / SR
noise = rng.normal(0, 1, n)
k = 400; noise = np.convolve(noise, np.ones(k)/k, 'same') * 20
env = np.sin(np.pi * t / t[-1]) ** 2
save('souffle.wav', noise * env)
print('ok')
