"""Music bed + sound design for the pilot (all synthesised)."""
import numpy as np, wave
import voice_tl as V, wave as wv
SR = 44100; N = V.N_OUT; L = int(SR*N/30)
rng = np.random.default_rng(11)
t = np.arange(L)/SR
def at(fr): return int(V.src2out(fr)/30*SR)
def lp(x, k): return np.convolve(x, np.ones(k)/k, 'same')

# ---- music: tense minor pulse (A minor), lighter in the "happy job" flashback ----
music = np.zeros(L)
bass_notes = [55.0, 55.0, 43.65, 49.0]          # A A F G
beat = 0.5                                       # seconds per bass note (120 bpm halves)
for i in range(int(L/SR/beat)):
    s = int(i*beat*SR); n = int(beat*SR); tt = np.arange(n)/SR
    fq = bass_notes[(i//4) % 4]
    env = np.exp(-tt*5)
    sig = (np.sin(2*np.pi*fq*tt) + 0.4*np.sin(2*np.pi*fq*2*tt))*env
    music[s:s+n] += sig[:max(0, min(n, L-s))]*0.5
pad = sum(np.sin(2*np.pi*f*t)*a for f, a in ((220, .05), (261.6, .04), (329.6, .035), (110.2, .05)))
pad *= 0.7 + 0.3*np.sin(2*np.pi*0.2*t)
music += pad
tick = np.zeros(L)
for i in range(int(L/SR/0.25)):
    s = int(i*0.25*SR); n = int(0.03*SR)
    if s+n < L: tick[s:s+n] += rng.normal(0, 1, n)*np.exp(-np.arange(n)/SR*200)*(0.25 if i % 2 else 0.12)
music += lp(tick, 2)*0.6
# section envelope: duck to silence before each turn, swell at the end
keys = [(0, .8), (44, .8), (47, .15), (56, .7), (160, .7), (170, .9), (420, .9), (470, .4), (505, .9),
        (1160, .9), (1170, .2), (1190, .2), (1200, .9), (1500, 1.0), (1610, 1.0), (1620, .3), (1680, .9),
        (1736, .9), (1740, .0), (1760, .0), (1770, 1.1), (1860, 1.0), (2010, .8), (2130, .0)]
env = np.interp(np.arange(L), [at(k) for k, _ in keys], [v for _, v in keys])
music *= env

sfx = np.zeros(L)
def add(fr, sig, g=1.0):
    s = at(fr); e = min(L, s+len(sig)); sfx[s:e] += sig[:e-s]*g
def thud(f0, f1, dur, decay, amp, noise=0.5):
    n = int(dur*SR); tt = np.arange(n)/SR; fq = np.linspace(f0, f1, n)
    return (np.sin(2*np.pi*np.cumsum(fq)/SR)*np.exp(-tt*decay) + lp(rng.normal(0, 1, n)*np.exp(-tt*60), 6)*noise)*amp
def click(fq, dur, decay, amp):
    n = int(dur*SR); tt = np.arange(n)/SR; return np.sin(2*np.pi*fq*tt)*np.exp(-tt*decay)*amp
def whoosh(dur, amp):
    n = int(dur*SR); return lp(rng.normal(0, 1, n), 10)*np.sin(np.linspace(0, np.pi, n))**2*amp
def blip(f1, f2, amp=0.3):
    return np.concatenate([click(f1, 0.07, 30, amp), click(f2, 0.09, 25, amp)])

# safe: slide, door slam, lock click, key turn
add(2, whoosh(0.5, 0.2)); add(46, thud(110, 60, 0.4, 9, 0.9, 0.7))
add(48, click(2400, 0.05, 80, 0.5)); add(49, click(1700, 0.05, 80, 0.4))
for fr in (56, 60, 64): add(fr, click(3000, 0.03, 120, 0.25))
# cuts get a soft whoosh
for fr in (100, 160, 260, 350, 420, 510, 600, 780, 870, 990, 1170, 1260, 1330, 1500, 1620, 1680, 1740, 1860, 2010):
    add(fr - 3, whoosh(0.22, 0.12))
# phone notifications
for fr in (175, 1190, 1272, 1290): add(fr, blip(1320, 1760))
# star tag ding, envelope rustle, empty-shake
add(268, click(1568, 0.4, 6, 0.18) + click(1568*1.5, 0.4, 6, 0.0))
for fr in (430, 455, 476, 484, 492): add(fr, lp(rng.normal(0, 1, int(0.12*SR)), 3)*0.15)
# fines: three stamp hits
for fr in (524, 548, 572): add(fr, thud(180, 120, 0.18, 25, 0.6, 0.6))
# rule cards: pop + bad buzz / good chime
for t0 in (600, 990, 1330):
    add(t0, click(880, 0.08, 40, 0.25))
    add(t0 + 18, click(220, 0.25, 12, 0.3) + click(233, 0.25, 12, 0.0))
    add(t0 + 22, np.concatenate([click(180, 0.12, 10, 0.25), click(150, 0.2, 10, 0.25)]))
    add(t0 + 60, np.concatenate([click(1046, 0.1, 18, 0.22), click(1318, 0.18, 14, 0.22)]))
# screenshots flying into the folder
for k in range(3): add(1050 + k*10, whoosh(0.15, 0.1))
# running footsteps
for k, fr in enumerate(range(1500, 1546, 7)): add(fr, thud(150, 90, 0.1, 45, 0.4, 0.9))
# phone ringback tones
for fr in (1625, 1655): add(fr, (np.sin(2*np.pi*425*np.arange(int(0.8*SR))/SR)*0.12))
# hand on shoulder: heavy grab + turnstile buzzer
add(1760, thud(90, 60, 0.3, 14, 0.8, 0.4))
for k in range(6): add(1744 + k*16, click(520, 0.12, 4, 0.07) + click(522, 0.12, 4, 0))
# choice reveal + end sting
add(1868, click(660, 0.2, 10, 0.25)); add(1882, click(440, 0.2, 10, 0.25))
n = int(2.5*SR); tt = np.arange(n)/SR
add(2012, sum(np.sin(2*np.pi*f*tt) for f in (220, 261.6, 329.6))*np.minimum(1, tt/0.05)*np.exp(-tt*1.2)*0.12)

# ---- voices ----
def load(name):
    w = wv.open(f'vo/{name}.wav'); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
VO = {n: load(n) for n in ('narr', 'artur', 'timur', 'hero', 'guard', 'final')}
voice = np.zeros(L)
for name, a, b, st in V.CLIPS:
    seg = VO[name][int(a*SR):int(b*SR)].copy(); f = int(0.01*SR)
    seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
    seg = seg/max(np.abs(seg).max(), 1e-6)*0.8
    s0 = int(st*SR); e0 = min(L, s0 + len(seg)); voice[s0:e0] += seg[:e0-s0]
act = lp(np.abs(voice) > 0.02, int(0.25*SR)).clip(0, 1)
music *= 1 - 0.6*act
mix = music*0.45 + sfx*0.75 + voice*1.0 + rng.normal(0, 0.002, L)
mix = np.tanh(mix*1.3)/np.tanh(1.3)
mix = mix/np.abs(mix).max()*0.9
st = np.stack([mix, mix], 1)
w = wave.open('pilot_mix.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print('ok')
