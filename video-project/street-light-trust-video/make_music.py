"""Soft original background bed for the street light video (no samples).

Usage: python3 make_music.py out.wav seconds
Warm pad chords (C - Am - F - G) with a gentle plucked arpeggio, 44.1 kHz stereo.
"""
import sys
import wave
import numpy as np

SR = 44100
out, DUR = sys.argv[1], float(sys.argv[2])
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(3)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def place(sig, start, pan, gain):
    i0 = int(start * SR)
    if i0 < 0:
        sig, i0 = sig[-i0:], 0
    if i0 >= N:
        return
    sig = sig[: N - i0] * gain
    L[i0:i0 + len(sig)] += sig * np.cos((pan + 1) * np.pi / 4)
    R[i0:i0 + len(sig)] += sig * np.sin((pan + 1) * np.pi / 4)


def pad(freq, length):
    n = int(length * SR)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * freq * d * t + rng.uniform(0, 6)) for d in (0.997, 1.0, 1.004))
    s += 0.25 * np.sin(2 * np.pi * freq * 2 * t)
    env = np.minimum(1, t / 1.6) * np.minimum(1, (length - t) / 1.6)
    return s * env / 3.2


def pluck(freq, length=1.6):
    n = int(length * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2 * t)
    return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.005)


# C, Am, F, G (root, third, fifth) in MIDI
CHORDS = [[48, 52, 55, 60, 64], [45, 52, 57, 60, 64], [41, 53, 57, 60, 65], [43, 50, 55, 59, 62]]
BAR = 4.0
bar = 0
while bar * BAR < DUR:
    ch = CHORDS[bar % 4]
    start = bar * BAR
    for i, m in enumerate(ch):
        place(pad(hz(m), BAR + 1.6), start - 0.8, (-0.5 + i * 0.25), 0.16)
    place(pad(hz(ch[0] - 12), BAR + 1.6), start - 0.8, 0, 0.22)
    arp = [ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[3] + 12]
    for j in range(8):
        place(pluck(hz(arp[j % 4])), start + j * BAR / 8, 0.4 if j % 2 else -0.4, 0.10)
    bar += 1

# gentle fade in / out, normalize to about -14 dBFS peak
mix = np.stack([L, R], 1)
t = np.arange(N) / SR
mix *= (np.minimum(1, t / 2.0) * np.minimum(1, (DUR - t) / 3.0))[:, None]
mix *= 0.2 / max(1e-9, np.abs(mix).max())
pcm = (mix * 32767).astype(np.int16)
with wave.open(out, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print('wrote', out, DUR, 's')
