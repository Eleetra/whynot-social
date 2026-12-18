#!/usr/bin/env python3
"""Soundtrack for tools/promo-gift.html: ElevenLabs voice + a Jingle Bells dance arrangement (1857, public domain)
synthesized here and ducked under the voice + CC0 effects. Loudness -14 LUFS, true peak -1.5 dB.
Usage: python3 tools/gift_audio.py <silent.mp4> <voice.mp3> <out.mp4>"""
import pathlib, subprocess, sys, wave
import numpy as np

SR = 44100; here = pathlib.Path(__file__).parent
video, vo_path, out = sys.argv[1:4]
VO_AT = 0.15; DUR = 29.5; B = 0.5; DROP = 3.7
GIFTS = [3.7, 9.85, 13.6, 17.25]; ROWS = {0: 4, 3: 6}; STAGGER = {0: .32, 3: .24}
N = int((DUR + 1) * SR)
mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(5)

def add(buf, t, sig, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    sig = sig[: N - i]
    if sig.ndim == 1: buf[i:i+len(sig), 0] += sig*g*(1-pan); buf[i:i+len(sig), 1] += sig*g*(1+pan)
    else: buf[i:i+len(sig)] += sig*g
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def adsr(n, a=.005, d=.3, s=.6, r=.03):
    t = np.arange(n)/SR; e = np.minimum(1, t/a) * (s + (1-s)*np.exp(-t/d)); k = int(r*SR); e[-k:] *= np.linspace(1, 0, k); return e
def glock(m, d=.35):
    t = np.arange(int(1.0*SR))/SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4)) * np.minimum(1, t/.002) * np.exp(-t/d)
def lead(m, dur):
    n = int(dur*SR); t = np.arange(n)/SR; ph = 2*np.pi*np.cumsum(hz(m)*(1 + .004*np.sin(2*np.pi*5.5*t)))/SR
    return (sum(np.sin(k*ph)/k for k in (1, 3, 5, 7)) + .25*np.sin(2*ph)) * adsr(n, .006, .25, .55, .04)
def stab(ms, dur=.26):
    n = int(dur*SR); t = np.arange(n)/SR
    return sum(sum(np.sin(2*np.pi*hz(m)*k*t)/k for k in range(1, 8)) for m in ms) * adsr(n, .004, .09, .15, .03)
def pad(ms, dur):
    n = int(dur*SR); t = np.arange(n)/SR
    return sum(np.sin(2*np.pi*hz(m)*t) + .3*np.sin(4*np.pi*hz(m)*t) for m in ms) * np.minimum(1, t/.25) * np.minimum(1, (dur-t)/.3)
def bass(m, dur=.22):
    n = int(dur*SR); t = np.arange(n)/SR; f = hz(m)
    return (np.sin(2*np.pi*f*t) + .45*np.sin(4*np.pi*f*t) + .2*np.sin(6*np.pi*f*t)) * adsr(n, .004, .12, .5, .03)
def kick():
    t = np.arange(int(.32*SR))/SR
    return np.sin(2*np.pi*np.cumsum(46 + 120*np.exp(-t/.028))/SR) * np.minimum(1, t/.001) * np.exp(-t/.16)
def tom(f0):
    t = np.arange(int(.3*SR))/SR
    return np.sin(2*np.pi*np.cumsum(f0*(1 + .6*np.exp(-t/.03)))/SR) * np.exp(-t/.12)
def noise(n, d): x = np.diff(rng.standard_normal(n + 1)); return x*np.exp(-np.arange(n)/SR/d)
def clap():
    s = np.zeros(int(.2*SR))
    for o in (0, .011, .022): i = int(o*SR); s[i:] += noise(len(s)-i, .045 if o == .022 else .008)
    return s*.6
hat = lambda: noise(int(.05*SR), .012)
bells = lambda: noise(int(.09*SR), .03)
def load(n):
    with wave.open(str(here/"sfx"/f"{n}.wav")) as w:
        return (np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768).reshape(-1, 2)

C, Am, F, G = [60, 64, 67, 72], [57, 60, 64, 69], [57, 60, 65, 69], [55, 59, 62, 67]
ROOT = {id(C): 36, id(Am): 33, id(F): 41, id(G): 43}
# -- hook (0 - 3.7): sleigh bells + soft kick while the box shakes, a stab when the lid bursts
add(mus, 0, pad(C, 1.6), .03)
for j in range(int(DROP/(B/4))): add(mus, j*B/4, bells(), .05 if j % 2 else .07, .35)
for j in range(3): add(mus, j*B, kick(), .22)
add(mus, 1.6, stab(C, .4), .08); add(mus, 1.6, kick(), .45); add(mus, 1.6, bass(36, .5), .25)
add(mus, 1.6, pad(F, 1.6), .03)
for k, m in enumerate([76, 76, 76]): add(mus, 2.0 + k*B, glock(m + 12), .06, -.2)
for k, f in enumerate([220, 185, 150, 120]): add(mus, 3.2 + k*.125, tom(f), .25)
# -- groove from the drop to the end card (3.7 - 27.0), Jingle Bells chorus then its first bars again
MEL = [(76,0,1),(76,1,1),(76,2,2),(76,4,1),(76,5,1),(76,6,2),(76,8,1),(79,9,1),(72,10,1.5),(74,11.5,.5),(76,12,4),
       (77,16,1),(77,17,1),(77,18,1.5),(77,19.5,.5),(77,20,1),(76,21,1),(76,22,1),(76,23,.5),(76,23.5,.5),
       (79,24,1),(79,25,1),(77,26,1),(74,27,1),(72,28,4)]
MEL += [(m, s + 32, d) for m, s, d in MEL if s < 16]
CH = [C, Am, C, C, F, C, G, C] * 2
END = 27.0
for m, s, d in MEL:
    t0 = DROP + s*B
    if t0 >= END - .05: continue
    add(mus, t0, lead(m, min(d*B*.95, END - t0)), .07, -.1); add(mus, t0, glock(m + 12), .05, .2)
bar = 0
while DROP + bar*4*B < END:
    t0 = DROP + bar*4*B; ch = CH[bar % len(CH)]
    for b in range(4):
        tb = t0 + b*B
        if tb >= END: break
        add(mus, tb, kick(), .4); add(mus, tb + B/2, bass(ROOT[id(ch)]), .24); add(mus, tb + B/2, hat(), .045, .3)
        if b % 2: add(mus, tb, clap(), .09)
        for s in range(4): add(mus, tb + s*B/4, bells(), .03 if s % 2 else .045, .35)
    for o in (0, 1.5, 3):
        if t0 + o*B < END: add(mus, t0 + o*B, stab(ch, .22), .03)
    add(mus, t0, pad(ch, min(4*B, END - t0)), .02)
    bar += 1
# -- end (27.0 - 29.5): "...and a happy new year"
for m, s, d in [(67,0,.2),(67,.2,.2),(69,.4,.35),(74,.75,.35),(71,1.1,.35),(72,1.45,1.4)]:
    add(mus, END + s, lead(m + 12, d*.95), .1, -.1); add(mus, END + s, glock(m + 24), .05, .2)
for s, ch in [(0, C), (.4, F), (1.1, G), (1.45, C)]:
    add(mus, END + s, stab(ch, .3), .05); add(mus, END + s, kick(), .35); add(mus, END + s, bass(ROOT[id(ch)], .4), .2)
add(mus, END + 1.45, pad([48, 55, 60, 64, 67, 72], 1.6), .03)
for k, m in enumerate([84, 88, 91, 96]): add(mus, END + 1.55 + k*.08, glock(m), .05)

# -- effects (CC0): thud on the burst and on "One site", a soft bell pluck when each bow pops,
#    a ting on every reveal / bank card, the bell on the end card
thud, ting, bell = load("fs524817"), load("fs528561"), load("fs-571513-soft-notifications-bell-ding-d")
add(fx, 1.6, thud, .5)
for i, a in enumerate(GIFTS):
    add(fx, a + .65, glock(88, .2), .05); add(fx, a + .65, glock(95, .15), .03)
    if i in ROWS:
        for j in range(ROWS[i]): add(fx, a + .85 + .15 + j*STAGGER[i] + .3, ting, .32)
    else: add(fx, a + .85 + .12 + .15, ting, .45)
add(fx, 23.45, thud, .5)
add(fx, END + 1.45, bell, .35)

# -- voice + ducking (music ~10 dB down while she speaks)
vo_wav = pathlib.Path(out).with_suffix(".vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo_path, "-ar", str(SR), "-ac", "1", str(vo_wav)], check=True)
with wave.open(str(vo_wav)) as w: vo = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
vo_wav.unlink()
voice = np.zeros(N); i0 = int(VO_AT*SR); voice[i0:i0+len(vo)] = vo[:N-i0]
win = int(.05*SR); env = np.sqrt(np.convolve(voice**2, np.ones(win)/win, mode="same"))
act = (env > .02).astype(float)
sm = np.zeros(N); a_up, a_dn = 1 - np.exp(-1/(.03*SR)), 1 - np.exp(-1/(.35*SR)); v = 0.0
for k in range(0, N, 64):                         # smooth the gate (attack 30 ms, release 350 ms), block-wise
    tgt = act[k:k+64].max(); v += (tgt - v) * (1 - (1 - (a_up if tgt > v else a_dn))**64); sm[k:k+64] = v
duck = 1 - .68*sm
mus *= .7
mix = mus*duck[:, None] + fx + np.stack([voice, voice], 1)*1.0
m_on = sm > .9
print("voice vs music while speaking: %.1f dB" % (20*np.log10(np.sqrt((voice[m_on]**2).mean())/np.sqrt(((mus[:, 0]*duck)[m_on]**2).mean()))))
end = int(DUR*SR); mix = mix[:end]; fade = int(.6*SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix *= .9/np.abs(mix).max()
wav = pathlib.Path(out).with_suffix(".wav")
with wave.open(str(wav), "w") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
tmp = pathlib.Path(out).with_suffix(".tmp.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                "-movflags", "+faststart", str(tmp)], check=True)
tmp.replace(out); wav.unlink(); print("done ->", out)
