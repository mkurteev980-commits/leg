"""Звук серии: дрон+шкатулка, метель, часы, звуки по словам, голоса, ducking. → ../ep1/audio.wav"""
import os, sys, subprocess, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from scipy import signal
from scipy.io import wavfile
from ng_tl import CLIPS, DUR, S

SR = 48000; N = int(DUR*SR) + SR
rng = np.random.default_rng(3)
def tt(d): return np.arange(int(d*SR))/SR
def env(n, a=0.005, r=0.2):
    t = np.arange(n)/SR; return np.minimum(1, t/max(a, 1e-4))*np.exp(-t/max(r, 1e-4))
def lp(x, f, o=2): b, a = signal.butter(o, min(f/(SR/2), 0.99)); return signal.lfilter(b, a, x)
def hp(x, f, o=2): b, a = signal.butter(o, f/(SR/2), 'high'); return signal.lfilter(b, a, x)
def bp(x, f1, f2): b, a = signal.butter(2, [f1/(SR/2), f2/(SR/2)], 'band'); return signal.lfilter(b, a, x)
def add(buf, x, t0, g=1.0, raw=False):
    if not raw: t0 = S(t0)
    i = int(t0*SR); j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]*g
def noise(d): return rng.standard_normal(int(d*SR))

# ------------------------------------------------------------------ звуки
def knock():
    t = tt(0.45); x = np.sin(2*np.pi*(62 + 40*np.exp(-t*30))*t)*env(len(t), 0.002, 0.12)
    x += lp(noise(0.45), 900)*env(len(t), 0.001, 0.03)*1.5
    x += np.sin(2*np.pi*140*t)*env(len(t), 0.002, 0.05)*0.4
    return x*0.9
def slap():
    x = knock()*0.5; n = int(0.2*SR); x[:n] += lp(noise(0.2), 2500)*env(n, 0.001, 0.04)*0.9; return x
def creak(d=0.6, f0=420):
    t = tt(d); f = f0 + 160*np.sin(2*np.pi*1.3*t) + 40*rng.standard_normal(len(t)).cumsum()/np.sqrt(len(t))*3
    ph = 2*np.pi*np.cumsum(f)/SR; x = signal.sawtooth(ph)*(0.5 + 0.5*np.abs(np.sin(2*np.pi*13*t)))
    x = bp(x, 300, 2600)*np.minimum(1, t/0.05)*np.minimum(1, (d - t)/0.1); return x*0.35
def slam():
    n = int(0.8*SR); x = lp(noise(0.8), 400)*env(n, 0.002, 0.25)*0.8; k = knock(); x[:len(k)] += k*1.4; return x
def click():
    t = tt(0.12); return (hp(noise(0.12), 2000)*env(len(t), 0.0005, 0.008) + np.sin(2*np.pi*2400*t)*env(len(t), 0.0005, 0.03)*0.5)*0.8
def tv_beep():
    t = tt(1.6); x = np.sin(2*np.pi*1000*t)*((t % 0.4) < 0.25)*0.35; x += bp(noise(1.6), 1500, 6000)*0.12; return x
def tv_off(): t = tt(0.6); return bp(noise(0.6), 800, 7000)*np.exp(-t*7)*0.5 + np.sin(2*np.pi*15600*t)*np.exp(-t*12)*0.05
def boom():
    t = tt(1.4); return np.sin(2*np.pi*(45 + 30*np.exp(-t*8))*t)*env(len(t), 0.003, 0.5)*1.0 + lp(noise(1.4), 300)*env(len(t), 0.002, 0.15)*0.5
def bzzt(): t = tt(0.45); return lp(signal.square(2*np.pi*110*t), 3000)*env(len(t), 0.005, 0.3)*0.35
def ding():
    t = tt(1.6); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*d)*a for f, d, a in ((1760, 3, 0.4), (2640, 5, 0.2), (3520, 7, 0.12)))
def whoosh():
    t = tt(0.5); n = noise(0.5); x = np.zeros_like(n)
    for k in range(5):
        seg = slice(k*len(n)//5, (k + 1)*len(n)//5); x[seg] = bp(n, 400 + k*500, 900 + k*800)[seg]
    return x*np.sin(np.pi*t/0.5)*0.6
def ringtone(d=2.0):
    t = tt(d); notes = [1318, 1568, 1976, 1568]; x = np.zeros_like(t)
    for k in range(int(d/0.15)):
        f = notes[k % 4]; seg = (t >= k*0.15) & (t < k*0.15 + 0.13)
        x[seg] += np.sin(2*np.pi*f*t[seg])*0.25 + np.sin(4*np.pi*f*t[seg])*0.08
    return x*((t % 1.0) < 0.62)
def violin_hit():
    t = tt(2.0); x = sum(signal.sawtooth(2*np.pi*f*t*(1 + 0.004*np.sin(2*np.pi*6*t))) for f in (311, 329.6, 440, 466, 622))
    y = lp(x, 4000)*env(len(t), 0.004, 0.6)*0.22; b = boom(); y[:len(b)] += b*0.5; return y
def tick(): t = tt(0.05); return hp(noise(0.05), 3000)*np.exp(-t*300)*0.5 + np.sin(2*np.pi*3200*t)*np.exp(-t*200)*0.15
def box_tick(): t = tt(0.12); return (hp(noise(0.12), 1500)*np.exp(-t*120) + np.sin(2*np.pi*1900*t)*np.exp(-t*60)*0.4)*0.6
def pik(): t = tt(0.15); return np.sin(2*np.pi*2200*t)*(t < 0.1)*0.3
def heartbeat():
    t = tt(0.9); b = np.sin(2*np.pi*55*t)*np.exp(-t*20)
    x = np.zeros(int(0.9*SR)); x[:len(b)] += b; s2 = int(0.22*SR); x[s2:] += b[:len(x) - s2]*0.7; return lp(x, 200)*1.2

# ------------------------------------------------------------------ музыка и эмбиент
def music_box(notes, t0, step, buf, g=0.12, detune=1.0):
    for i, (n, d) in enumerate(notes):
        if n is None: continue
        f = 440*2**((n - 69)/12)*detune; t = tt(1.4)
        x = sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(3 + h*2))/h for h in (1, 2, 3.01, 4.2))
        add(buf, x*(1 + 0.02*np.sin(2*np.pi*5*t)), t0 + i*step, g)

def build():
    mus = np.zeros(N); amb = np.zeros(N); fx = np.zeros(N); vo = np.zeros(N)
    T = np.arange(N)/SR
    # дрон: ля-минор + тритон, медленный LFO; громче к финалу
    dr = sum(np.sin(2*np.pi*f*T + 0.3*np.sin(2*np.pi*0.07*T*k)) for k, f in enumerate((55, 82.41, 77.78, 110), 1))
    dr = lp(dr, 600)*(0.5 + 0.5*np.sin(2*np.pi*0.11*T))**2
    mus += dr*0.10*(1 + T/DUR)
    # шкатулка «В лесу родилась ёлочка», замедленная и расстроенная
    mel = [(72, 1), (81, 1), (81, 1), (79, 1), (81, 1), (77, 1), (72, 1), (72, 1), (72, 1), (81, 1), (81, 1), (82, 1), (79, 1), (84, 2), (None, 1)]
    music_box(mel, 0.9, 0.42, mus, 0.10, 0.985)
    music_box(mel[:8], 12.8, 0.5, mus, 0.07, 0.97)
    music_box(mel, 22.2, 0.4, mus, 0.07, 0.99)
    music_box(mel[:6], 53.4, 0.6, mus, 0.08, 0.96)
    # метель (кроме флешбэка и финала), сильнее в звонке
    wind = lp(noise(DUR + 1), 700)*0.6 + bp(noise(DUR + 1), 600, 1800)*0.2*(0.5 + 0.5*np.sin(2*np.pi*0.23*T[:int((DUR + 1)*SR)]))
    wind = wind[:N]; wmask = np.ones(N)*0.18
    wmask[(T > 8.3) & (T < 12.6)] = 0.04; wmask[(T > S(41.6)) & (T < S(45.8))] = 0.5; wmask[T > S(59.3)] = 0
    amb += wind*signal.savgol_filter(wmask, 4801, 2)
    # часы: тик-так в прихожей; гул лампы
    for k in np.arange(2.8, 59.3, 0.5):
        if 8.3 < k < 12.6 or 18 < k < 22 or 35.6 < k < 39.6: continue
        add(amb, tick(), k, 0.8 if k % 1 < 0.5 else 0.55)
    amb += np.sin(2*np.pi*100*T)*0.006
    # звуки по сцене
    for t0 in (0.0, 0.3, 0.6, 22.1, 22.4, 22.7): add(fx, knock(), t0, 1.0)
    add(fx, slap(), 5.3); add(fx, creak(0.5, 380), 5.55, 0.9)
    add(fx, slam(), 12.05); add(fx, click(), 12.35, 1.2)
    add(fx, tv_beep(), 12.7, 0.8); add(fx, tv_beep()[:int(1.0*SR)], 15.0, 0.4); add(fx, tv_off(), 17.3)
    for t0, (b1, b2) in ((18.0, (18.15, 18.5)), (35.6, (35.75, 36.1))):
        add(fx, boom(), t0, 0.9); add(fx, bzzt(), b1); add(fx, ding(), b2, 0.6)
    add(fx, whoosh(), 26.0); add(fx, slap(), 26.3, 0.8)
    add(fx, violin_hit(), 34.2, 1.0)
    add(fx, ringtone(2.0), 39.6, 0.9)
    add(fx, pik(), 48.5); add(fx, creak(1.9, 300), 50.2, 1.0)
    for t0 in (54.0, 55.0, 56.2, 56.9, 57.5, 58.0, 58.4): add(fx, box_tick(), t0, 1.0)
    add(fx, slap(), 58.3, 0.6)
    add(fx, boom(), 59.3, 1.3)
    for k in range(2): add(fx, heartbeat(), 59.6 + k*0.6, 0.9)
    # голоса
    for c in CLIPS:
        if not c['file']: continue
        tmp = '/tmp/ng_v.wav'
        af = 'aresample=48000'
        if c['who'] == 'ded': af = 'asetrate=48000*0.92,aresample=48000,aecho=0.8:0.6:60|120:0.3|0.2'
        if c['who'] == 'fake': af = 'asetrate=48000*0.95,aresample=48000,aecho=0.8:0.7:40|90:0.35|0.25'
        if c['who'] == 'mama_phone': af = 'aresample=48000,highpass=f=400,lowpass=f=3200'
        if c['who'] == 'dictor': af = 'aresample=48000,highpass=f=250,lowpass=f=4500'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', c['file'], '-af', af, '-ac', '1', '-ar', str(SR), tmp], check=True)
        sr, x = wavfile.read(tmp); x = x.astype(np.float32)/32768
        add(vo, x, c['t'], 1.0, raw=True)
    # ducking музыки и ветра под голос; тишина 48.3–49.4 (только часы)
    envv = signal.savgol_filter(np.abs(vo), 9601, 1); duck = 1 - 0.65*np.clip(envv*8, 0, 1)
    mus *= duck; wind_part = amb*1.0
    sil = (T > S(48.3)) & (T < S(49.4)); mus[sil] = 0
    mix = mus + amb*np.where(sil, 0.0, 1.0) + fx + vo
    for k in np.arange(48.3, 49.4, 0.5): add(mix, tick(), k, 1.2)
    mix[T > DUR] = 0
    mix = mix/np.max(np.abs(mix))*0.92
    st = np.stack([mix, mix], 1)
    out = os.path.join(HERE, '..', 'ep1', 'audio.wav')
    wavfile.write(out, SR, (st*32767).astype(np.int16)); print('ok', out)

if __name__ == '__main__':
    build()
