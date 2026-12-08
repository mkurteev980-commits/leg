"""«Свидетель» серия 1 — music bed, ambience and SFX (synthesised) + voices -> svid_mix.wav"""
import numpy as np, wave
import svid_tl as TL
import svid_ep1 as E

SR = 44100; L = int(SR*TL.TOTAL) + SR
t = np.arange(L)/SR
rng = np.random.default_rng(7)
def S(x): return int(x*SR)
def lp(x, k): return np.convolve(x, np.ones(k)/k, 'same')
def env(n, a=0.005, d=0.2):
    e = np.ones(n); na = max(1, int(a*SR)); e[:na] = np.linspace(0, 1, na); return e*np.exp(-np.arange(n)/SR/d)
def add(buf, x, at, g=1.0):
    i = S(at); j = min(L, i + len(x))
    if j > i: buf[i:j] += x[:j - i]*g

mus = np.zeros(L); amb = np.zeros(L); sfx = np.zeros(L)
night_end = TL.T(7) - 0.2; day_end = TL.T(11)
# ---- music: low drone + slow minor pad + soft pulse, tension rises in the stairwell
drone = 0.22*np.sin(2*np.pi*55*t) + 0.12*np.sin(2*np.pi*82.4*t + 0.3*np.sin(2*np.pi*0.1*t))
pad = sum(a*np.sin(2*np.pi*f*t) for f, a in ((220, .035), (261.6, .03), (311.1, .025)))*(0.6 + 0.4*np.sin(2*np.pi*0.13*t))
mus += drone + pad
for i in range(int(TL.TOTAL/0.75)):           # muffled pulse
    at = i*0.75; n = S(0.25); tt = np.arange(n)/SR
    g = 0.25 if at < night_end else (0.12 if at < day_end else 0.35)
    add(mus, np.sin(2*np.pi*48*tt)*np.exp(-tt*14), at, g)
# music box motif (night & ending)
notes = [659.3, 523.3, 493.9, 440.0, 493.9, 392.0]
for i in range(40):
    at = 0.5 + i*1.1
    if night_end - 0.5 < at < TL.T(16): continue
    if at > TL.END_VOICE: break
    f = notes[i % len(notes)]; n = S(1.0); tt = np.arange(n)/SR
    add(mus, (np.sin(2*np.pi*f*tt) + 0.3*np.sin(2*np.pi*2*f*tt))*np.exp(-tt*3.5), at, 0.06)
# ---- ambience
wind = lp(rng.normal(0, 1, L), 60)*0.6*(0.6 + 0.4*np.sin(2*np.pi*0.07*t))
mask_n = (t < night_end).astype(float); mask_d = ((t >= night_end) & (t < day_end)).astype(float); mask_l = (t >= day_end).astype(float)
amb += wind*mask_n*0.5
for i in range(int(night_end*3)):            # crickets
    at = i/3 + rng.uniform(0, 0.1); n = S(0.06); tt = np.arange(n)/SR
    add(amb, np.sin(2*np.pi*4200*tt)*(np.sin(2*np.pi*60*tt) > 0)*np.exp(-tt*30), at, 0.025)
for i in range(int((day_end - night_end)*1.3)):   # birds in the morning
    at = night_end + i/1.3 + rng.uniform(0, 0.3); n = S(0.12); tt = np.arange(n)/SR
    f = 2600 + 900*np.sin(2*np.pi*14*tt); add(amb, np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*18), at, 0.04)
hum = (0.05*np.sin(2*np.pi*100*t) + 0.02*np.sin(2*np.pi*200*t))*mask_l         # stairwell bulb hum
amb += hum
for k in range(int(TL.T(1)*1.0)):            # clock ticks in the room
    n = S(0.02); add(sfx, rng.normal(0, 1, n)*np.exp(-np.arange(n)/SR*300), k + 0.02, 0.12)

# ---- SFX
def crunch(at, g=0.6):
    n = S(0.35); x = lp(rng.normal(0, 1, n), 3)*env(n, 0.003, 0.08); tt = np.arange(n)/SR
    x += 0.8*np.sin(2*np.pi*70*tt)*np.exp(-tt*25); add(sfx, x, at, g)
for at in E.DIG_T:
    if at < TL.T(3): crunch(at, 0.45)
for w in E.WORDS:
    at, word = w[0], w[1]
    if word == 'ХРУСТ': crunch(at, 0.8)
    if word == 'ШУРХ!':
        n = S(0.5); add(sfx, lp(rng.normal(0, 1, n), 2)*env(n, 0.02, 0.15), at - 0.35, 0.35)
        n = S(0.4); tt = np.arange(n)/SR; add(sfx, np.sin(2*np.pi*60*tt)*np.exp(-tt*12) + lp(rng.normal(0, 1, n), 8)*np.exp(-tt*20), at, 0.9)
    if word == 'ЩЁЛК':
        n = S(0.04); add(sfx, rng.normal(0, 1, n)*np.exp(-np.arange(n)/SR*250), at, 0.7)
        n = S(0.03); add(sfx, rng.normal(0, 1, n)*np.exp(-np.arange(n)/SR*300), at + 0.06, 0.5)
    if word == 'СКРИП…':
        n = S(1.6); tt = np.arange(n)/SR; f = 420 + 160*np.sin(2*np.pi*1.3*tt) + 60*np.sin(2*np.pi*7*tt)
        ph = np.cumsum(f)/SR; x = (2*((ph*1.0) % 1) - 1)*(0.5 + 0.5*np.sin(2*np.pi*23*tt))*env(n, 0.05, 0.9)
        add(sfx, lp(x, 4), at - 0.1, 0.25)
        n = S(0.15); add(sfx, rng.normal(0, 1, n)*np.exp(-np.arange(n)/SR*60), at - 0.45, 0.25)   # lock click
def beat(at, g):
    n = S(0.3); tt = np.arange(n)/SR; x = np.sin(2*np.pi*52*tt)*np.exp(-tt*16); add(sfx, x, at, g); add(sfx, x, at + 0.22, g*0.7)
for k in range(3): beat(TL.T(17) + 0.2 + k*0.9, 0.6)
beat(TL.END_VOICE + 0.15, 1.1)
n = S(2.0); tt = np.arange(n)/SR
boom = np.sin(2*np.pi*42*tt)*np.exp(-tt*2.5) + lp(rng.normal(0, 1, n), 30)*np.exp(-tt*4)*0.6
add(sfx, boom, TL.END_VOICE + 0.9, 1.0)
# whoosh on each cut
for c in E.CUTS:
    n = S(0.25); x = lp(rng.normal(0, 1, n), 12)*np.sin(np.linspace(0, np.pi, n)); add(sfx, x, c - 0.12, 0.12)

# ---- voices + ducking
vo = np.zeros(L)
def load(name):
    w = wave.open(f'svid/vo/{name}.wav'); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
V = {n: load(n) for n in ('narr', 'mama', 'liza', 'gleb')}
for c in TL.CL:
    x = V[c['v']][S(c['a']):S(c['b'])].copy(); f = min(len(x)//2, S(0.012))
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    add(vo, x, c['t'], 1.0)
duck = lp((np.abs(vo) > 0.01).astype(float), S(0.25))
duck = 1 - 0.65*np.clip(duck*3, 0, 1)
end = t >= TL.END_VOICE + TL.END_HOLD
bed = (mus*0.55 + amb*0.6)*duck
bed[end] *= np.exp(-(t[end] - TL.END_VOICE - TL.END_HOLD)*1.2)
mix = vo*1.0 + bed + sfx*0.8
mix = mix[:S(TL.TOTAL)]
mix /= max(1e-6, np.abs(mix).max())/0.9
w = wave.open('svid_mix.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close(); print('mix', round(len(mix)/SR, 2))
