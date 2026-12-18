#!/usr/bin/env python3
"""Soundtrack for tools/promo-xmas2.html: an upbeat house arrangement of "Jingle Bells" (1857, public domain)
and the last line of "We Wish You a Merry Christmas" (traditional, public domain), synthesized here, plus CC0 effects.
Usage: python3 tools/promo2_audio.py <silent.mp4> <out.mp4> [--lead 0.0]"""
import pathlib, subprocess, sys, wave
import numpy as np

SR = 44100; here = pathlib.Path(__file__).parent
video, out = sys.argv[1], sys.argv[2]
LEAD = float(sys.argv[sys.argv.index('--lead') + 1]) if '--lead' in sys.argv else 0.0
B = 0.5; TC = 4.0; ITEM = 3.0; TD = 19.0; TE = 21.0; DUR = 25.0
N = int((DUR + 1) * SR)
mix = np.zeros((N, 2)); rng = np.random.default_rng(5)

def add(t, sig, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]
    if sig.ndim == 1:
        mix[i:i+len(sig), 0] += sig * g * (1 - pan); mix[i:i+len(sig), 1] += sig * g * (1 + pan)
    else: mix[i:i+len(sig)] += sig * g
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def adsr(n, a=.005, d=.3, s=.6, r=.03):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-t / d))
    k = int(r * SR); e[-k:] *= np.linspace(1, 0, k); return e
def lead(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR; f = hz(m) * (1 + .004 * np.sin(2*np.pi*5.5*t) * np.minimum(1, t/.25))
    ph = 2*np.pi*np.cumsum(f)/SR
    w = sum(np.sin(k*ph)/k * (0.9 if k > 1 else 1) for k in (1, 3, 5, 7, 9)) + .25*np.sin(2*ph)
    return w * adsr(n, .006, .25, .55, .04)
def glock(m):
    t = np.arange(int(1.0*SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)) * np.minimum(1, t/.002) * np.exp(-t/.35)
def stab(ms, dur=.28):
    n = int(dur*SR); t = np.arange(n)/SR
    return sum(sum(np.sin(2*np.pi*hz(m)*k*t)/k for k in range(1, 8)) for m in ms) * adsr(n, .004, .09, .15, .03)
def pad(ms, dur):
    n = int(dur*SR); t = np.arange(n)/SR
    return sum(np.sin(2*np.pi*hz(m)*t) + .3*np.sin(4*np.pi*hz(m)*t) for m in ms) * np.minimum(1, t/.25) * np.minimum(1, (dur - t)/.3)
def bass(m, dur=.22):
    n = int(dur*SR); t = np.arange(n)/SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .45*np.sin(4*np.pi*f*t) + .2*np.sin(6*np.pi*f*t)) * adsr(n, .004, .12, .5, .03)
def kick():
    t = np.arange(int(.32*SR))/SR
    return np.sin(2*np.pi*np.cumsum(46 + 120*np.exp(-t/.028))/SR) * np.minimum(1, t/.001) * np.exp(-t/.16)
def tom(f0):
    t = np.arange(int(.3*SR))/SR
    return np.sin(2*np.pi*np.cumsum(f0*(1 + .6*np.exp(-t/.03)))/SR) * np.exp(-t/.12)
def noise(n, d):
    x = np.diff(rng.standard_normal(n + 1)); return x * np.exp(-np.arange(n)/SR/d)
def clap():
    s = np.zeros(int(.2*SR))
    for o in (0, .011, .022): i = int(o*SR); s[i:] += noise(len(s) - i, .045 if o == .022 else .008)
    return s * .6
hat = lambda: noise(int(.05*SR), .012)
bells = lambda: noise(int(.09*SR), .03)
def load(n):
    with wave.open(str(here / "sfx" / f"{n}.wav")) as w:
        return (np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768).reshape(-1, 2)

C, Am, F, G = [60, 64, 67, 72], [57, 60, 64, 69], [57, 60, 65, 69], [55, 59, 62, 67]
ROOT = {id(C): 36, id(Am): 33, id(F): 41, id(G): 43}
# -- hook bar (0-2 s): a chord stab and a kick on every flash
for i, ch in enumerate([C, Am, F, G]):
    add(i*B, stab(ch), .07); add(i*B, kick(), .45); add(i*B, bass(ROOT[id(ch)], .4), .22)
for j in range(16): add(j*B/4, bells(), .05 if j % 2 else .08, pan=.35)
# -- the promise (2-4 s): pad, a jingle teaser, a tom fill into the drop
add(2.0, pad(C, 2.0), .03)
for k, m in enumerate([76, 76, 76]): add(2.0 + k*B, glock(m + 12), .07, -.2)
for j in range(8): add(2.0 + j*B/4, bells(), .05, pan=.35)
for k, f in enumerate([220, 185, 150, 120]): add(3.0 + k*.25, tom(f), .32)
add(3.5, kick(), .3); add(3.75, kick(), .3)
# -- the drop (4-20 s): Jingle Bells chorus, four-on-the-floor
MEL = [(76,0,1),(76,1,1),(76,2,2),(76,4,1),(76,5,1),(76,6,2),(76,8,1),(79,9,1),(72,10,1.5),(74,11.5,.5),(76,12,4),
       (77,16,1),(77,17,1),(77,18,1.5),(77,19.5,.5),(77,20,1),(76,21,1),(76,22,1),(76,23,.5),(76,23.5,.5),
       (79,24,1),(79,25,1),(77,26,1),(74,27,1),(72,28,4)]
for m, s, d in MEL:
    add(TC + s*B, lead(m, d*B*.95), .13, -.1); add(TC + s*B, glock(m + 12), .05, .2)
CH = [C, Am, C, C, F, C, G, C]
for bar, ch in enumerate(CH):
    t0 = TC + bar*4*B
    for b in range(4):
        tb = t0 + b*B
        add(tb, kick(), .42)
        add(tb + B/2, bass(ROOT[id(ch)]), .26)            # house off-beat bass
        add(tb + B/2, hat(), .05, .3)
        if b % 2: add(tb, clap(), .10)
        for s in range(4): add(tb + s*B/4, bells(), .035 if s % 2 else .05, pan=.35)
    for o in (0, 1.5, 3):                                   # chord rhythm: 1, 2-and, 4
        add(t0 + o*B, stab(ch, .22), .035)
    add(t0, pad(ch, 4*B), .022)
# -- breakdown (20-21 s)
add(20.0, pad(C, 1.2), .035)
for j in range(8): add(20.0 + j*B/4, bells(), .04, pan=.35)
add(20.5, kick(), .3); add(20.75, kick(), .3)
# -- end card (21-25 s): "...and a happy new year"
for m, s, d in [(67,0,.25),(67,.25,.25),(69,.5,.5),(74,1.0,.5),(71,1.5,.5),(72,2.0,2.0)]:
    add(TE + s, lead(m + 12, d*.95), .12, -.1); add(TE + s, glock(m + 24), .05, .2)
for s, ch in [(0, C), (.5, F), (1.5, G), (2.0, C)]:
    add(TE + s, stab(ch, .3), .05); add(TE + s, kick(), .4); add(TE + s, bass(ROOT[id(ch)], .4), .22)
add(TE + 2.0, pad([48, 55, 60, 64, 67, 72], 2.6), .03)
for k, m in enumerate([84, 88, 91, 96]): add(TE + 2.1 + k*.08, glock(m), .05)
for j in range(16): add(TE + j*B/4, bells(), .04, pan=.35)

# -- effects (CC0): thud on the two slams, a ting on every tick, a bell on "happy new year"
S = {k: load(v) for k, v in {"impact": "fs524817", "bell": "fs-571513-soft-notifications-bell-ding-d", "tick": "fs528561"}.items()}
add(2.5, S["impact"], .55); add(TD + .5, S["impact"], .55)
for i in range(5): add(TC + i*ITEM + 2.0, S["tick"], .5)
add(TE + 2.0, S["bell"], .4)

end = int(DUR*SR); m = mix[:end]; fade = int(.8*SR); m[-fade:] *= np.linspace(1, 0, fade)[:, None]
m = np.tanh(m * 1.3) / np.tanh(1.3); m *= .89 / max(1e-9, np.abs(m).max())
if LEAD: m = np.concatenate([np.zeros((int(LEAD*SR), 2)), m])
wav = pathlib.Path(out).with_suffix(".wav")
with wave.open(str(wav), "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype(np.int16).tobytes())
tmp = pathlib.Path(out).with_suffix(".tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
tmp.replace(out); wav.unlink(); print("done ->", out)
