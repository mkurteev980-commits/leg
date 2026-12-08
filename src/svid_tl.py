"""«Свидетель» серия 1 — voice timeline: clips placed one after another, captions from real word timings."""
import numpy as np, wave

FPS = 30
# word start times (s) per voice, in spoken order (tags/pauses removed)
WORDS = {
 'narr': [.24, .48, .8, 1.04, 2.08, 2.2, 2.32, 3.6, 3.76, 4.04, 4.32, 5.6, 5.84, 6.88, 7.84, 9.12, 9.36, 9.68, 9.8, 10.08,
          10.96, 11.36, 12.48, 12.72, 13.04, 14.48, 14.64, 15.12, 15.48, 15.6, 15.92, 16.96, 17.12, 17.68, 18.72, 19.04, 19.4,
          20.32, 21.01, 21.28, 22.06, 22.16, 22.24, 23.12, 23.56, 24.64, 24.8, 25.16, 25.28, 26.32, 26.52, 26.96, 27.04, 27.24,
          28.0, 28.16, 29.12, 29.44, 29.56, 29.92, 30.88, 31.12, 31.52, 32.0],
 'mama': [0.0, .4, .8, 1.16, 1.28, 2.0, 2.2, 2.8],
 'liza': [.08, .32, .64, .96, 1.84, 3.093, 3.52, 3.76, 4.12],
 'gleb': [.32, .48, 1.08, 1.2, 2.48],
}
# (voice, cut_a, cut_b, gap_before_s, [caption pages])   '/' = line break, '*' = red key word, '—' is not a spoken word
CLIPS = [
 ('narr', 0.10, 2.92, 1.0, ["ДВА СОРОК СЕМЬ / НОЧИ.", "ТЫ *НЕ СПИШЬ."]),
 ('narr', 3.48, 4.98, 0.45, ["ВО ДВОРЕ КТО-ТО / *КОПАЕТ."]),
 ('narr', 5.48, 8.86, 0.35, ["ПОД *ЯБЛОНЕЙ.", "ТИХО. *ЛОПАТОЙ."]),
 ('narr', 9.02, 12.32, 0.55, ["ЭТО СОСЕД / С ПЯТОГО ЭТАЖА.", "*КАПИТАН ПОЛИЦИИ."]),
 ('narr', 12.40, 14.30, 0.45, ["ОН ЧТО-ТО / *ЗАКАПЫВАЕТ…"]),
 ('narr', 14.40, 16.82, 0.55, ["И СМОТРИТ ПРЯМО / НА *ТВОЁ ОКНО."]),
 ('narr', 16.88, 18.56, 0.55, ["ТЫ ВЫКЛЮЧАЕШЬ / *ФОНАРИК."]),
 ('narr', 18.64, 20.12, 1.10, ["УТРОМ МАМА / ГОВОРИТ:"]),
 ('mama', 0.0, 3.40, 0.25, ["«*ГЛЕБ СЕГОДНЯ / ПРИДЁТ НА УЖИН.", "БУДЬ ВЕЖЛИВЫМ, / ЛАДНО?»"]),
 ('narr', 20.22, 21.92, 0.45, ["*ГЛЕБ — / ЭТО *ОН."]),
 ('narr', 21.98, 24.32, 0.55, ["А В ГАЗЕТЕ:", "«*ПРОПАЛ / ЧЕЛОВЕК»."]),
 ('narr', 24.56, 26.16, 0.70, ["ТЫ ВЫХОДИШЬ / НА ПЛОЩАДКУ."]),
 ('narr', 26.24, 28.96, 0.40, ["ОТ ЛЕСТНИЦЫ / К ЕГО ДВЕРИ —", "*СЛЕДЫ ЗЕМЛИ."]),
 ('liza', 0.0, 2.46, 0.60, ["«ТЫ ТОЖЕ / ВИДЕЛ, ДА?", "*НОЧЬЮ.»"]),
 ('narr', 29.04, 30.70, 0.30, ["ЛИЗА ИЗ / *ДВАДЦАТЬ ТРЕТЬЕЙ."]),
 ('liza', 3.04, 4.74, 0.35, ["«ТОЛЬКО ОН / ВИДЕЛ *МЕНЯ.»"]),
 ('narr', 30.80, 33.00, 0.80, ["ДВЕРЬ *ДВАДЦАТЬ ЧЕТЫРЕ / ОТКРЫВАЕТСЯ."]),
 ('gleb', 0.22, 3.62, 1.30, ["«НЕ СПИТСЯ / ПО НОЧАМ…", "*СВИДЕТЕЛЬ?»"]),
]
END_HOLD = 1.6      # after last line: heartbeat + hit, then end card
CARD = 3.2

def _env(name):
    w = wave.open(f'svid/vo/{name}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
    hop = w.getframerate()//100
    e = np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()) for i in range(len(x)//hop)]); return e/e.max()

def _snap(E, a, b, lo, hi, thr=0.03):
    ia, ib = int(a*100), int(b*100)
    while ia > int(lo*100) and E[ia-1] > thr: ia -= 1
    while ib < min(len(E), int(hi*100)) and E[ib] > thr: ib += 1
    return ia/100, ib/100

def build():
    env = {n: _env(n) for n in WORDS}
    cur = 0.0; out = []; used = {n: 0 for n in WORDS}; pages = []
    for i, (v, a, b, gap, pg) in enumerate(CLIPS):
        # neighbours in the same file bound the snap
        prev_b = max([c[2] for c in CLIPS if c[0] == v and c[2] <= a] + [0])
        nxt_a = min([c[1] for c in CLIPS if c[0] == v and c[1] >= b] + [len(env[v])/100])
        a2, b2 = _snap(env[v], a, b, max(prev_b, a - 0.2), min(nxt_a, b + 0.3))
        start = cur + gap
        out.append(dict(v=v, a=a2, b=b2, t=start, i=i))
        # caption pages: assign words in order
        ws = [w for w in WORDS[v] if a - 0.05 <= w < b]
        k = 0; pc = []
        for p in pg:
            toks = []
            for li, line in enumerate(p.split('/')):
                L = []
                for wd in line.split():
                    if wd == '—': L.append(('—', None, False)); continue
                    key = '*' in wd; L.append((wd.replace('*', ''), start + ws[min(k, len(ws)-1)] - a2, key)); k += 1
                toks.append(L)
            pc.append(toks)
        for j, toks in enumerate(pc):
            t0 = min(t for L in toks for _, t, _ in L if t is not None) - 0.12
            t1 = (min(t for L in pc[j+1] for _, t, _ in L if t is not None) - 0.12) if j + 1 < len(pc) else start + (b2 - a2) + min(0.5, CLIPS[i+1][3] if i + 1 < len(CLIPS) else 0.5)
            fill = [[(w, (t if t is not None else (toks[li][wi-1][1] if wi else t0)), kk) for wi, (w, t, kk) in enumerate(L)] for li, L in enumerate(toks)]
            pages.append((t0, t1, fill))
        cur = start + (b2 - a2)
    end_voice = cur
    total = end_voice + END_HOLD + CARD
    return out, pages, end_voice, total, env

CL, PAGES, END_VOICE, TOTAL, ENV = build()
N = int(TOTAL*FPS)
def T(i): return CL[i]['t']                 # start of clip i (s)
def TE(i): return CL[i]['t'] + CL[i]['b'] - CL[i]['a']

def amp(v, t):
    """voice loudness 0..1 of voice v at output time t (for lip sync)"""
    for c in CL:
        if c['v'] == v and c['t'] <= t < c['t'] + c['b'] - c['a']:
            E = ENV[v]; k = int((c['a'] + t - c['t'])*100); return E[min(k, len(E)-1)]
    return 0.0

if __name__ == '__main__':
    for c in CL: print(c['i'], c['v'], round(c['t'], 2), round(c['b']-c['a'], 2))
    print('voice end', round(END_VOICE, 2), 'total', round(TOTAL, 2))
    for p in PAGES: print(round(p[0], 2), round(p[1], 2), ' '.join(w for L in p[2] for w, _, _ in L))
