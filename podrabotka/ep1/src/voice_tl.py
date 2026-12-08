"""Voice timeline: stretches caption pages so every line fits, maps output frames <-> source animation frames."""
import math, numpy as np

FPS = 30
N_SRC = 2130
LEAD, GAP, TAIL = 3, 6, 7
MIN_KEEP = 0.5          # a page may shrink to half its drawn length if the voice is shorter

# (src_start, src_end, caption text, [(voice file, start s, end s), ...])
PAGES = [
    (0, 48, "НАЧАЛЬНИК *ЗАБИРАЕТ / ТВОЙ ПАСПОРТ", [('narr', 0.13, 1.92)]),
    (48, 100, "И ЗАПИРАЕТ ЕГО / В *СЕЙФ.", [('narr', 2.62, 4.12)]),
    (100, 160, "«ДЛЯ *ОФОРМЛЕНИЯ», / — УЛЫБАЕТСЯ ОН.", [('artur', 0.32, 1.48), ('narr', 4.37, 5.52)]),
    (160, 205, "НЕДЕЛЮ НАЗАД / В ШКОЛЬНОМ ЧАТЕ:", [('narr', 5.92, 7.76)]),
    (205, 260, "СКЛАД, *2500 ЗА СМЕНУ, / БЕЗ ОПЫТА, С 16.", [('narr', 8.08, 12.0)]),
    (260, 350, "АРТУР — *ЛУЧШИЙ / НАЧАЛЬНИК.", [('narr', 12.32, 14.2)]),
    (350, 420, "КАЖДУЮ *ПЯТНИЦУ В 20:00 — / ЗАРПЛАТА В КОНВЕРТАХ.", [('narr', 14.46, 17.52)]),
    (420, 470, "СЕГОДНЯ ПЯТНИЦА.", [('narr', 17.84, 19.0)]),
    (470, 510, "ТВОЙ КОНВЕРТ / *ПУСТОЙ.", [('narr', 19.26, 20.84)]),
    (510, 600, "«*ШТРАФ. ЗА ОПОЗДАНИЕ. / ЗА КОРОБКУ. ЗА ФОРМУ.»", [('artur', 2.32, 6.04)]),
    (600, 650, "ПРАВИЛО *ПЕРВОЕ:", [('narr', 21.12, 22.12)]),
    (650, 780, "ПАСПОРТ *ПОКАЗЫВАЮТ, / НО НЕ ОТДАЮТ.", [('narr', 22.51, 24.68)]),
    (780, 870, "ТИМУР: «Я *УХОЖУ».", [('timur', 0.24, 1.12)]),
    (870, 925, "«УЙДЁШЬ — ПАСПОРТ / *НЕ ПОЛУЧИШЬ.»", [('artur', 6.72, 8.76)]),
    (925, 990, "«И ТЫ МНЕ *ДОЛЖЕН / 15 000.»", [('artur', 9.36, 11.55)]),
    (990, 1040, "ПРАВИЛО *ВТОРОЕ:", [('narr', 25.07, 25.92)]),
    (1040, 1170, "ВСЁ, О ЧЁМ ДОГОВОРИЛИСЬ, / — *ПИСЬМЕННО.", [('narr', 26.14, 28.28)]),
    (1170, 1260, "ТЫ ОТКРЫВАЕШЬ ЧАТ. / ОБЪЯВЛЕНИЕ *УДАЛЕНО.", [('narr', 28.56, 31.24)]),
    (1260, 1330, "НО У ТЕБЯ ОСТАЛСЯ / *СКРИН С ПЕРВОГО ДНЯ.", [('narr', 31.5, 33.6)]),
    (1330, 1380, "ПРАВИЛО *ТРЕТЬЕ:", [('narr', 33.84, 34.88)]),
    (1380, 1500, "ВЗРОСЛОМУ ГОВОРЯТ *СРАЗУ, / А НЕ КОГДА СТАЛО ПЛОХО.", [('narr', 35.10, 38.0)]),
    (1500, 1550, "ТЫ БЕЖИШЬ / НА *ПРОХОДНУЮ:", [('narr', 38.24, 39.52)]),
    (1550, 1620, "«ОН НЕ ОТДАЁТ / *ПАСПОРТ!»", [('hero', 0.08, 1.76)]),
    (1620, 1680, "ОХРАННИК МОЛЧА / *ЗВОНИТ:", [('narr', 39.76, 41.36)]),
    (1680, 1740, "«АРТУР, ТУТ ТВОЙ / *ОПЯТЬ.»", [('guard', 0.08, 2.0)]),
    (1740, 1800, "«ОТРАБОТАЕШЬ МЕСЯЦ — / И ВСЁ *ВЕРНУ.»", [('artur', 12.08, 14.52)]),
    (1800, 1860, "«*ДОГОВОРИЛИСЬ?»", [('artur', 14.8, 15.76)]),
    (1860, 1930, "ОСТАТЬСЯ НА *МЕСЯЦ… / ИЛИ ПОЗВОНИТЬ *МАМЕ?", [('final', 0.16, 2.0), ('final', 2.56, 3.87)]),
    (1930, 2010, "ЧТО ВЫБЕРЕШЬ ТЫ? / ПИШИ В *КОММЕНТАРИЯХ.", [('final', 4.64, 5.76), ('final', 6.06, 7.28)]),
]

import wave as _wv
_E = {}
def _env(name):
    if name not in _E:
        w = _wv.open(f'vo/{name}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768
        hop = w.getframerate()//100
        e = np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()) for i in range(len(x)//hop)]); _E[name] = e/e.max()
    return _E[name]

def snap(name, a, b, thr=0.035):
    """move cut points out into real silence so no word is clipped."""
    E = _env(name); ia, ib = int(a*100), int(b*100)
    lo = max(0, ia - 45)
    while ia > lo and E[ia-1] > thr: ia -= 1
    ia = max(0, ia - 2)
    hi = min(len(E), ib + 45)
    while ib < hi and E[ib] > thr: ib += 1
    ib = min(len(E), ib + 4)
    return ia/100, ib/100

PAGES = [(s, e, t, [(n,) + snap(n, a, b) for n, a, b in cl]) for s, e, t, cl in PAGES]

def build():
    knots = [(0.0, 0.0)]; out = 0.0; prev_end = 0; clips = []; spans = []
    for s, e, text, cl in PAGES:
        out += s - prev_end                      # untouched gap between pages
        if s - prev_end > 0: knots.append((out, float(s)))
        need = LEAD + sum((b - a)*FPS for _, a, b in cl) + GAP*(len(cl)-1) + TAIL
        L = max((e - s)*MIN_KEEP, math.ceil(need))
        t = out + LEAD; sp = []
        for name, a, b in cl:
            clips.append((name, a, b, t/FPS)); sp.append((t, t + (b - a)*FPS)); t += (b - a)*FPS + GAP
        spans.append(sp)
        out += L; knots.append((out, float(e))); prev_end = e
    out += N_SRC - prev_end; knots.append((out, float(N_SRC)))
    return knots, int(round(out)), clips, spans

KNOTS, N_OUT, CLIPS, SPANS = build()
_ko = np.array([k[0] for k in KNOTS]); _ks = np.array([k[1] for k in KNOTS])
def out2src(fo): return float(np.interp(fo, _ko, _ks))
def src2out(fs): return float(np.interp(fs, _ks, _ko))

def pages_src():
    """caption pages in source frames, word highlights spread over the spoken span."""
    res = []
    for (s, e, text, cl), sp in zip(PAGES, SPANS):
        lines = [l.split() for l in text.split('/')]
        groups = [lines] if len(sp) == 1 else [[l] for l in lines]      # one voice clip per caption line
        L = []
        for grp, (v0, v1) in zip(groups, sp):
            v0 += 3; v1 -= 4                                              # skip the padded silence
            words = [w for l in grp for w in l]
            lens = [len(w.replace('*', '')) + 2 for w in words]; tot = sum(lens); acc = 0; i = 0
            for line in grp:
                row = []
                for w in line:
                    to = v0 + (v1 - v0)*acc/tot; acc += lens[i]; i += 1
                    row.append((w.replace('*', ''), out2src(to), '*' in w))
                L.append(row)
        res.append((s, e, L))
    return res

if __name__ == '__main__':
    print('N_OUT', N_OUT, 'sec', N_OUT/FPS)
    for (s, e, t, c), sp in zip(PAGES, SPANS):
        print(s, e, '->', round(src2out(s)), round(src2out(e)), t[:30])
