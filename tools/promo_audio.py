#!/usr/bin/env python3
"""Festive soundtrack for tools/promo-xmas.html: original music (written here note by note) + CC0 effects from tools/sfx.
Usage: python3 tools/promo_audio.py <silent.mp4> <out.mp4>"""
import pathlib, subprocess, sys, wave
import numpy as np

SR = 44100; here = pathlib.Path(__file__).parent
video, out = sys.argv[1], sys.argv[2]
T2, T3, TAGD = 2.7, 4.6, 2.3; T4 = T3 + 3 * TAGD; T5 = T4 + 3.6; DUR = 19.5
N = int(DUR * SR) + SR
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(3)

def add(buf, t, sig, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i]
    if sig.ndim == 1:
        buf[i:i+len(sig), 0] += sig * g * (1 - pan) ; buf[i:i+len(sig), 1] += sig * g * (1 + pan)
    else: buf[i:i+len(sig)] += sig * g
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def tone(m, dur, d, parts):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return sum(a * np.sin(2*np.pi*f*k*t) * np.exp(-t*k*q) for k, a, q in parts) * env(len(t), 0.003, d)
glock = lambda m: tone(m, 1.2, 0.5, [(1, 1, 0), (2.76, .35, 3), (5.4, .15, 8)])          # bell-like, inharmonic partials
keys  = lambda m, d=0.6: tone(m, 1.4, d, [(1, 1, 0), (2, .3, 5), (3, .1, 9)])
bass  = lambda m: tone(m, .45, .28, [(1, 1, 0), (2, .3, 2)])
def kick():
    t = np.arange(int(.3 * SR)) / SR
    return np.sin(2*np.pi*np.cumsum(48 + 100*np.exp(-t/.03)) / SR) * env(len(t), .001, .14)
def shake(d=.035):
    x = np.diff(rng.standard_normal(int(.08 * SR)), prepend=0); return x * env(len(x), .004, d)
def load(n):
    with wave.open(str(here / "sfx" / f"{n}.wav")) as w:
        return (np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768).reshape(-1, 2)

beat = 0.5  # 120 BPM
chords = [[60, 64, 67], [57, 60, 64], [53, 57, 60, 65], [55, 59, 62, 67]]   # C Am F G
roots = [36, 33, 29, 31]
mel = [[76, 79, 81, 79], [76, 72, 74, 76], [77, 76, 74, 72], [74, 76, 79, None],
       [79, 81, 84, 81], [79, 76, 77, 79], [81, 79, 77, 76], [74, 72, 74, None]]       # original 8-bar tune
for i in range(int((DUR - 1.2) / beat)):
    t = i * beat; bar = int(t // 2); ib = i % 4; ch = bar % 4
    full = t >= T2
    if ib == 0:
        for m in chords[ch]: add(mus, t, keys(m, 0.9), .045, pan=.15 * (m % 3 - 1))
    if full and ib == 2:
        for m in chords[ch]: add(mus, t, keys(m, .35), .03)
    for s in range(2):                                                             # sleigh shaker on 8ths
        add(mus, t + s * beat / 2, shake(), (.05 if s else .03) * (1 if full else .6), pan=.4)
    if full:
        add(mus, t, kick(), .38)
        add(mus, t, bass(roots[ch]), .22)
        if ib == 3: add(mus, t + beat / 2, bass(roots[ch] + 7), .1)
    note = mel[bar % 8][ib]
    if note and (full or bar >= 0): add(mus, t, glock(note), .075 if full else .06, pan=-.25)
for m in [60, 64, 67, 72, 76]: add(mus, T5 + .2, keys(m, 2.2), .05)                 # end chord
for k, m in enumerate([84, 88, 91, 96]): add(mus, T5 + .5 + k * .09, glock(m), .06)

S = {k: load(v) for k, v in {"impact": "fs524817", "bell": "fs-571513-soft-notifications-bell-ding-d",
     "tick": "fs528561", "confirm": "kenney-interface-confirmation-001"}.items()}
add(fx, 1.9, S["impact"], .8)                  # FULL PRICE? stamp
add(fx, T2 + .1, S["bell"], .45)                # green screen
for i in range(3): add(fx, T3 + i * TAGD + .05, S["tick"], .5)   # each gift tag
add(fx, T4 + 1.0, S["confirm"], .45)            # tap on My cards
add(fx, T5 + .25, S["bell"], .5)                # end card

mix = mus + fx; end = int(DUR * SR); fade = int(.9 * SR)
mix = mix[:end]; mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix *= .89 / max(1e-9, np.abs(mix).max())
wav = pathlib.Path(out).with_suffix(".wav")
with wave.open(str(wav), "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
tmp = pathlib.Path(out).with_suffix(".tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
tmp.replace(out); wav.unlink(); print("done ->", out)
