#!/usr/bin/env python3
"""Royalty-free soundtrack for a WhyNot.lk Reel: an original music bed (written note by note here)
plus CC0 sound effects from tools/sfx (see tools/sfx/CREDITS.md), timed to the reel template.

Usage: python3 tools/soundtrack.py <reel.json> <video.mp4> <out.mp4> [--lead 0.4]
  --lead: seconds of still cover added before the animation (0 if none).
The video stream is copied unchanged; only the audio is replaced.
"""
import json, pathlib, subprocess, sys, wave
import numpy as np

SR = 44100
here = pathlib.Path(__file__).parent
args = sys.argv[1:]
lead = float(args[args.index("--lead") + 1]) if "--lead" in args else 0.0
data = json.loads(pathlib.Path(args[0]).read_text())
video, out = args[1], args[2]

n, ITEM, B = len(data["items"]), data.get("itemSeconds", 2.2), 0.7
T3 = 3.5 + B; T4 = T3 + n * ITEM; DUR = T4 + 3.0
total = lead + DUR
N = int(total * SR) + SR
mus = np.zeros((N, 2)); fx = np.zeros((N, 2))
rng = np.random.default_rng(7)

def add(buf, t, sig, gain=1.0, pan=0.0):
    i = int((t + lead) * SR)
    if i < 0 or i >= N: return
    sig = sig[: N - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    if sig.ndim == 1: buf[i:i + len(sig), 0] += sig * gain * l * 1.414; buf[i:i + len(sig), 1] += sig * gain * r * 1.414
    else: buf[i:i + len(sig)] += sig * gain

def env(n_, a=0.005, d=0.4):
    t = np.arange(n_) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def hz(m): return 440 * 2 ** ((m - 69) / 12)

def keys(m, dur=0.9, d=0.55):          # soft electric-piano style tone
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*2*f*t)*np.exp(-t/0.15) + 0.12*np.sin(2*np.pi*3*f*t)*np.exp(-t/0.08)
    return s * env(len(t), 0.004, d)

def pluck(m, dur=0.35):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + 0.25*np.sin(2*np.pi*2*f*t)) * env(len(t), 0.002, 0.12)

def bass(m, dur=0.42):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    s = np.sin(2*np.pi*f*t) + 0.3*np.sin(2*np.pi*2*f*t)
    return s * env(len(t), 0.008, 0.3)

def kick():
    t = np.arange(int(0.35 * SR)) / SR
    ph = 2*np.pi*np.cumsum(50 + 110*np.exp(-t/0.035)) / SR
    return np.sin(ph) * env(len(t), 0.001, 0.16)

def noise(dur, d, hp=True):
    x = rng.standard_normal(int(dur * SR))
    if hp: x = np.diff(x, prepend=0)
    return x * env(len(x), 0.001, d)

def load(name):
    with wave.open(str(here / "sfx" / f"{name}.wav")) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    return a.reshape(-1, 2)

# ---- music: 120 BPM (beat 0.5 s, bar 2 s), F major, I-vi-IV-V ----
beat = 0.5
chords = [[53, 57, 60, 65], [50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64]]  # F, Dm, Bb, C
roots = [41, 38, 34, 36]
groove_on, groove_off = 2.65, T4
melody = [72, 69, 67, 65, 67, 69, 72, 74]
for i in range(int(DUR / beat) + 1):
    t = i * beat
    if t > DUR - 0.6: break
    bar = int(t // 2) % 4; inbar = i % 4
    full = groove_on <= t < groove_off
    if inbar in (0, 2) or (full and inbar == 3):
        for m in chords[bar]: add(mus, t, keys(m, 1.0, 0.7 if inbar == 0 else 0.35), 0.05, pan=-0.2 + 0.13 * chords[bar].index(m))
    add(mus, t + beat/2, noise(0.06, 0.02), 0.03 if full else 0.018, pan=0.3)
    if full:
        add(mus, t, kick(), 0.42)
        add(mus, t, bass(roots[bar]), 0.2)
        if inbar in (1, 3): add(mus, t, noise(0.18, 0.06), 0.09, pan=-0.1)
        if inbar == 2: add(mus, t + beat/2, bass(roots[bar] + 12, 0.25), 0.09)
        add(mus, t + beat/2, pluck(melody[(i * 3) % len(melody)] + (0 if bar != 2 else -2)), 0.035, pan=0.35)
# end card: sustained chord swell
for m in chords[0] + [72]: add(mus, T4, keys(m, 3.0, 1.6), 0.06)

# ---- CC0 effects on the animation's beats ----
S = {k: load(v) for k, v in {
    "pop": "fs-824189-pop-in-sfx", "woosh": "fs-683101-quick-woosh", "impact": "fs524817",
    "swipe": "fs-702773-swipe-wav", "bell": "fs-571513-soft-notifications-bell-ding-d",
    "tick": "fs528561", "riser": "fs-685256-riser-sound-effect-short-wav",
    "confirm": "kenney-interface-confirmation-001", "swoosh": "fs-786514-swoosh-v2"}.items()}
add(fx, 0.25, S["pop"], 0.8)                 # shop badge pops in
add(fx, 0.45, S["swoosh"], 0.5)              # receipt rises
add(fx, 0.98, S["impact"], 0.9)              # FULL PRICE stamp
add(fx, 1.58, S["swipe"], 0.35)              # total crossed out
add(fx, 1.75, S["bell"], 0.6)                # saving revealed
add(fx, 1.95 + B - 0.15, S["woosh"], 0.6)   # green flood
add(fx, 2.15 + B, S["pop"], 0.6)             # big number
add(fx, 2.85 + B, S["confirm"], 0.5)         # call-to-action pill
add(fx, 3.35 + B - 0.05, S["swoosh"], 0.6)   # circle wipe to offers
for i in range(n):
    t = T3 + i * ITEM
    if i: add(fx, t - 0.16, S["swipe"], 0.4, pan=0.2)
    add(fx, t + 0.02, S["tick"], 0.6)
rl = len(S["riser"]) / SR
add(fx, T4 - min(rl, 1.6), S["riser"][-int(min(rl, 1.6) * SR):], 0.45)
add(fx, T4, S["impact"], 0.6)
add(fx, T4 + 0.9, S["bell"], 0.55)

mix = mus + fx
fade = int(0.8 * SR); end = int(total * SR)
mix[end - fade:end] *= np.linspace(1, 0, fade)[:, None]; mix = mix[:end]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= 0.89 / max(1e-9, np.abs(mix).max())
pcm = (mix * 32767).astype(np.int16)
tmpwav = pathlib.Path(out).with_suffix(".wav")
with wave.open(str(tmpwav), "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
tmp = pathlib.Path(out).with_suffix(".tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(tmpwav), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
tmp.replace(out); tmpwav.unlink()
print("done ->", out)
