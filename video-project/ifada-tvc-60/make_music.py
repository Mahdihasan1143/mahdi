"""Original synthesized score + SFX for the IFADA Solar 60s TVC.

Writes music.wav (44.1 kHz stereo, 60 s). No samples, no third-party audio.
Usage: python3 make_music.py out_dir
"""
import sys
import wave
import numpy as np

SR = 44100
DUR = 60.0
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(7)

L = np.zeros(N)
R = np.zeros(N)


def note_hz(name):
    names = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7,
             "G#": 8, "A": 9, "A#": 10, "B": 11}
    n, o = name[:-1], int(name[-1])
    midi = 12 * (o + 1) + names[n]
    return 440.0 * 2 ** ((midi - 69) / 12)


def add(sig, start, pan=0.0, gain=1.0):
    i0 = int(start * SR)
    if i0 >= N:
        return
    sig = sig[: N - i0]
    lg = np.cos((pan + 1) * np.pi / 4) * gain
    rg = np.sin((pan + 1) * np.pi / 4) * gain
    L[i0:i0 + len(sig)] += sig * lg
    R[i0:i0 + len(sig)] += sig * rg


def env_adsr(n, a, d, s, r, total):
    e = np.ones(n) * s
    ia, id_, ir = int(a * SR), int(d * SR), int(r * SR)
    ia = max(ia, 1)
    e[:ia] = np.linspace(0, 1, ia)
    e[ia:ia + id_] = np.linspace(1, s, len(e[ia:ia + id_]))
    rel_start = max(int(total * SR) - ir, 0)
    e[rel_start:] *= np.linspace(1, 0, len(e[rel_start:]))
    return e


def pad(freqs, start, length, gain=0.06):
    n = int(length * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for f in freqs:
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            for h, amp in ((1, 1.0), (2, 0.35), (3, 0.12), (4, 0.05)):
                s += amp * np.sin(2 * np.pi * ff * h * tt + rng.uniform(0, 6.28))
    s *= env_adsr(n, 1.2, 0.5, 0.9, 1.5, length)
    s /= max(len(freqs) * 3, 1)
    add(s, start, pan=-0.25, gain=gain)
    add(s, start + 0.013, pan=0.25, gain=gain)


def pluck(freq, start, length=1.6, gain=0.12, pan=0.0):
    n = int(length * SR)
    tt = np.arange(n) / SR
    s = np.zeros(n)
    for h, amp in ((1, 1.0), (2, 0.5), (3, 0.22), (4, 0.12), (5, 0.06)):
        s += amp * np.exp(-tt * (2.2 + h * 1.1)) * np.sin(2 * np.pi * freq * h * tt)
    s *= np.minimum(tt / 0.004, 1)
    add(s, start, pan=pan, gain=gain)


def kick(start, gain=0.35):
    n = int(0.35 * SR)
    tt = np.arange(n) / SR
    f = 50 + 70 * np.exp(-tt * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-tt * 9)
    add(s, start, gain=gain)


def shaker(start, gain=0.025):
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    s = rng.standard_normal(n)
    s = np.diff(np.concatenate([[0], s]))  # crude high-pass
    s *= np.exp(-tt * 60)
    add(s, start, pan=0.3, gain=gain)


def power_off(start):
    """Light switching off: low thunk + falling hum."""
    n = int(1.2 * SR)
    tt = np.arange(n) / SR
    hum = np.sin(2 * np.pi * (100 - 60 * tt) * tt) * np.exp(-tt * 3) * 0.25
    thunk = np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 25) * 0.6
    noise = rng.standard_normal(n) * np.exp(-tt * 40) * 0.08
    add(hum + thunk + noise, start, gain=0.9)


def crickets(start, length):
    n = int(length * SR)
    tt = np.arange(n) / SR
    chirp = np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 28 * tt) > 0.3)
    gate = (np.sin(2 * np.pi * 1.6 * tt) > 0.2).astype(float)
    s = chirp * gate * 0.02
    s *= np.minimum(tt / 0.5, 1) * np.minimum((length - tt) / 0.5, 1)
    add(s, start, pan=0.5)


def riser(start, length, gain=0.08):
    n = int(length * SR)
    tt = np.arange(n) / SR
    noise = rng.standard_normal(n)
    k = np.linspace(0.02, 0.4, n)  # one-pole lowpass opening up
    y = np.zeros(n)
    acc = 0.0
    for i in range(n):
        acc += k[i] * (noise[i] - acc)
        y[i] = acc
    y *= (tt / length) ** 2
    add(y, start, gain=gain)


def chime(start, gain=0.1):
    for i, nm in enumerate(["C6", "E6", "G6", "C7"]):
        pluck(note_hz(nm), start + i * 0.09, length=3.0, gain=gain, pan=-0.3 + i * 0.2)


# ---------- 0–31 s: night, poor light, four small stories ----------
night = [("A2", "E3", "C4"), ("F2", "C3", "A3"), ("D2", "A2", "F3"), ("E2", "B2", "G#3")]
for k, start in enumerate(np.arange(0.0, 31.0, 4.0)):
    ch = night[k % 4]
    pad([note_hz(n) for n in ch], start, 4.8, gain=0.05)
for i, tt0 in enumerate(np.arange(0.4, 30.0, 1.0)):
    pluck(note_hz(["A4", "E4", "C5", "E4", "F4", "C5", "A4", "C5"][i % 8]), tt0, gain=0.035, pan=0.2)
crickets(0.2, 5.8)
crickets(31.0, 1.5)
riser(27.5, 3.6)
# bulb fitted and switched on (father, ~29 s)
n = int(0.08 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 80), 28.1, gain=0.25)   # screw-in click
add(np.sin(2 * np.pi * 1600 * tt) * np.exp(-tt * 90), 28.95, gain=0.3)   # switch
chime(29.05, gain=0.05)

# ---------- 31–55 s: street lights on, happy ending (C – G – Am – F) ----------
prog = [
    ("C3", "G3", "E4", ["C5", "E5", "G5", "E5"]),
    ("G2", "D3", "B3", ["B4", "D5", "G5", "D5"]),
    ("A2", "E3", "C4", ["A4", "C5", "E5", "C5"]),
    ("F2", "C3", "A3", ["A4", "C5", "F5", "C5"]),
]
bar = 2.0
for k, start in enumerate(np.arange(31.0, 55.0, bar)):
    root, fifth, third, arp = prog[k % 4]
    pad([note_hz(root), note_hz(fifth), note_hz(third)], start, bar + 1.2, gain=0.065)
    for j, nm in enumerate(arp):
        pluck(note_hz(nm), start + j * 0.5, gain=0.07, pan=-0.2 + 0.13 * j)
    if start >= 33:
        kick(start, 0.22)
        kick(start + 1.0, 0.18)
        for j in range(4):
            shaker(start + 0.25 + j * 0.5)
    if start >= 49:
        pluck(note_hz(root), start, length=2.0, gain=0.09)
# street lights popping on one by one
for i in range(6):
    pluck(note_hz(["C6", "D6", "E6", "G6", "A6", "C7"][i]), 31.1 + 0.18 * i, length=1.2, gain=0.05, pan=-0.5 + 0.2 * i)

# ---------- 55–60 s: logo ----------
pad([note_hz("C3"), note_hz("G3"), note_hz("E4"), note_hz("C5")], 55.0, 5.0, gain=0.07)
kick(55.0, 0.3)
chime(55.3, gain=0.08)

# ---------- master ----------
mix = np.stack([L, R], axis=1)
fade_out = np.ones(N)
fo = int(1.5 * SR)
fade_out[-fo:] = np.linspace(1, 0, fo)
mix *= fade_out[:, None]
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.8

out = sys.argv[1] if len(sys.argv) > 1 else "."
with wave.open(f"{out}/music.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("wrote music.wav")
