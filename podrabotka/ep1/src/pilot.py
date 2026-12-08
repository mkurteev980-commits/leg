"""ПОДРАБОТКА — Часть 1 «Паспорт в сейфе». 19 shots, ~71 s, 1080x1920 @30."""
import cairo, math, sys, os, subprocess, random, numpy as np
from scene2 import OUT, SKIN, hx, col, ease, K, rot, ik, path, fill_stroke, poly, ellipse_path, ellipse, rrect, setfont, cap_word, chip, vignette
from scene3 import hand
import pilot_chars2 as C
import pilot_bg2 as B

W, H, FPS = 1080, 1920, 30
N = 2130
BG = {}
def bg(name):
    if name not in BG: BG[name] = getattr(B, name)(finish=False)
    return BG[name]

# ---------------------------------------------------------------- helpers
def cam(ctx, z, c):
    ctx.translate(W/2, H/2); ctx.scale(z, z); ctx.translate(-c[0], -c[1])

def paint_bg(ctx, name):
    ctx.set_source_surface(bg(name), 0, 0); ctx.paint()

def text(ctx, t, x, y, size, c, center=True, font=None):
    setfont(ctx, size) if font is None else (ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD), ctx.set_font_size(size))
    tw = ctx.text_extents(t).x_advance
    ctx.move_to(x - tw/2 if center else x, y); col(ctx, c); ctx.show_text(t)
    return tw

def pop(f, t0, d=6):
    return max(0.05, ease((f - t0 + 1)/d, 'b')) if f >= t0 else 0.01

def blink_at(f, period=83, off=0):
    d = int(f + off) % period
    return [0.5, 1, 1, 0.5][d] if d < 4 else 0

TALK = 'EOAMEOEAMO'
def _talk_cycle(f, t0, t1):
    if not (t0 <= f < t1): return 'X'
    return TALK[int((f - t0)//3) % len(TALK)]
VOICE = None
def talk(f, t0, t1):
    if VOICE is None: return _talk_cycle(f, t0, t1)
    hit = [c for c in VOICE['clips'] if c[0] != 'narr' and c[4] < t1 + 20 and c[5] > t0 - 20]
    if not hit: return _talk_cycle(f, t0, t1)
    fo = VOICE['src2out'](f)
    for name, a, b, start, s0, s1 in hit:
        k = int(round(fo - start*30))
        if 0 <= k < int((b - a)*30):
            amp = VOICE['env'][name][min(len(VOICE['env'][name])-1, int(a*30) + k)]
            if amp < 0.06: return 'M' if amp > 0.02 else 'X'
            return ('A' if amp > 0.35 else 'O' if amp > 0.2 else 'E') if (int(fo)//2) % 3 else 'E'
    return 'X'

def breathe(f, off=0):
    return 3*math.sin((f + off)*0.09)

def person(ctx, fn, x, floor, st, s=1.0):
    ctx.save(); ctx.translate(x, floor); ctx.scale(s, s); ctx.translate(-x, -floor)
    fn(ctx, x, floor, st); ctx.restore()

def star(ctx, x, y, r, c='#f6c21c'):
    for k in range(10):
        a = -math.pi/2 + k*math.pi/5; rr = r if k % 2 == 0 else r*0.45
        (ctx.move_to if k == 0 else ctx.line_to)(x + rr*math.cos(a), y + rr*math.sin(a))
    ctx.close_path(); fill_stroke(ctx, c, 3)

def check(ctx, x, y, s, c='#2ec27e'):
    ellipse(ctx, x, y, s, s, c, 5)
    ctx.move_to(x - s*0.45, y); ctx.line_to(x - s*0.1, y + s*0.38); ctx.line_to(x + s*0.5, y - s*0.35)
    ctx.set_line_width(s*0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, '#ffffff'); ctx.stroke()

def cross(ctx, x, y, s, c='#ff3b30'):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for a, b in (((-1, -1), (1, 1)), ((1, -1), (-1, 1))):
        ctx.move_to(x + a[0]*s, y + a[1]*s); ctx.line_to(x + b[0]*s, y + b[1]*s)
        ctx.set_line_width(s*0.55); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(s*0.34); col(ctx, c); ctx.stroke()

def passport(ctx, x, y, ang=0, s=1):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -55, -75, 110, 150, 10); fill_stroke(ctx, '#8e1c2b', 6)
    ellipse(ctx, 0, -12, 26, 26, '#c9a23c', 4); ellipse(ctx, 0, -12, 14, 14, '#8e1c2b', 0)
    text(ctx, 'ПАСПОРТ', 0, 44, 17, '#e3c46a')
    ctx.restore()

def sleeve_arm(ctx, a, b, w, c, skin=False):
    """forearm from a (off-screen) to b; white rolled sleeve (Artur) or green hoodie (hero)."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for lw, cc in ((w+14, OUT), (w, c)):
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(lw); col(ctx, cc); ctx.stroke()

def dark_card_bg(ctx, f, accent='#ff3b30'):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hx('#1b1d2a')); g.add_color_stop_rgb(1, *hx('#0f1018'))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    for xx in range(0, W, 60):
        ctx.move_to(xx, 0); ctx.line_to(xx, H); ctx.set_line_width(1); col(ctx, '#ffffff', 0.035); ctx.stroke()
    for yy in range(0, H, 60):
        ctx.move_to(0, yy); ctx.line_to(W, yy); ctx.set_line_width(1); col(ctx, '#ffffff', 0.035); ctx.stroke()

# ---------------------------------------------------------------- captions
def page_words(t0, t1, txt):
    lines = []; words = [w for line in txt.split('/') for w in line.split()]
    span = (t1 - t0)*0.62; step = span/max(1, len(words)); i = 0
    for line in txt.split('/'):
        L = []
        for w in line.split():
            key = '*' in w; w = w.replace('*', '')
            L.append((w, int(t0 + 2 + i*step), key)); i += 1
        lines.append(L)
    return (t0, t1, lines)

def caption(ctx, f, page, y0=1530, size=80):
    t0, t1, lines = page
    if not (t0 <= f < t1): return
    a = 1
    setfont(ctx, size); sp0 = ctx.text_extents('  ').x_advance*1.05
    mw = max(sum(ctx.text_extents(w).x_advance for w, _, _ in line) + sp0*(len(line)-1) for line in lines)
    if mw > 990: size = size*990/mw
    ctx.push_group()
    for li, line in enumerate(lines):
        setfont(ctx, size); sp = ctx.text_extents('  ').x_advance*1.05
        wid = [ctx.text_extents(w).x_advance for w, _, _ in line]
        x = W/2 - (sum(wid) + sp*(len(line)-1))/2
        for (w, ts, key), ww in zip(line, wid):
            c = '#8e8e9e' if f < ts else ('#ff2a2a' if key else '#ffffff')
            sc = 1 + 0.1*max(0, 1-(f-ts)/4) if f >= ts else 1
            ctx.save(); ctx.translate(x + ww/2, y0 + li*size*1.06); ctx.scale(sc, sc)
            cap_word(ctx, w, -ww/2, 0, size, c); ctx.restore(); x += ww + sp
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

PAGES = [page_words(*p) for p in [
    (0, 48, "НАЧАЛЬНИК *ЗАБИРАЕТ / ТВОЙ ПАСПОРТ"), (48, 100, "И ЗАПИРАЕТ ЕГО / В *СЕЙФ."),
    (100, 160, "«ДЛЯ *ОФОРМЛЕНИЯ», / — УЛЫБАЕТСЯ ОН."),
    (160, 205, "НЕДЕЛЮ НАЗАД / В ШКОЛЬНОМ ЧАТЕ:"), (205, 260, "СКЛАД, *2500 ЗА СМЕНУ, / БЕЗ ОПЫТА, С 16."),
    (260, 350, "АРТУР — *ЛУЧШИЙ / НАЧАЛЬНИК."),
    (350, 420, "КАЖДУЮ *ПЯТНИЦУ В 20:00 — / ЗАРПЛАТА В КОНВЕРТАХ."),
    (420, 470, "СЕГОДНЯ ПЯТНИЦА."), (470, 510, "ТВОЙ КОНВЕРТ / *ПУСТОЙ."),
    (510, 600, "«*ШТРАФ. ЗА ОПОЗДАНИЕ. / ЗА КОРОБКУ. ЗА ФОРМУ.»"),
    (600, 650, "ПРАВИЛО *ПЕРВОЕ:"), (650, 780, "ПАСПОРТ *ПОКАЗЫВАЮТ, / НО НЕ ОТДАЮТ."),
    (780, 870, "ТИМУР: «Я *УХОЖУ»."),
    (870, 925, "«УЙДЁШЬ — ПАСПОРТ / *НЕ ПОЛУЧИШЬ.»"), (925, 990, "«И ТЫ МНЕ *ДОЛЖЕН / 15 000.»"),
    (990, 1040, "ПРАВИЛО *ВТОРОЕ:"), (1040, 1170, "ВСЁ, О ЧЁМ ДОГОВОРИЛИСЬ, / — *ПИСЬМЕННО."),
    (1170, 1260, "ТЫ ОТКРЫВАЕШЬ ЧАТ. / ОБЪЯВЛЕНИЕ *УДАЛЕНО."),
    (1260, 1330, "НО У ТЕБЯ ОСТАЛСЯ / *СКРИН С ПЕРВОГО ДНЯ."),
    (1330, 1380, "ПРАВИЛО *ТРЕТЬЕ:"), (1380, 1500, "ВЗРОСЛОМУ ГОВОРЯТ *СРАЗУ, / А НЕ КОГДА СТАЛО ПЛОХО."),
    (1500, 1550, "ТЫ БЕЖИШЬ / НА *ПРОХОДНУЮ:"), (1550, 1620, "«ОН НЕ ОТДАЁТ / *ПАСПОРТ!»"),
    (1620, 1680, "ОХРАННИК МОЛЧА / *ЗВОНИТ:"), (1680, 1740, "«АРТУР, ТУТ ТВОЙ / *ОПЯТЬ.»"),
    (1740, 1800, "«ОТРАБОТАЕШЬ / *МЕСЯЦ —"), (1800, 1860, "— И ВСЁ ВЕРНУ. / *ДОГОВОРИЛИСЬ?»"),
    (1860, 1930, "ЧТО ТЫ / *ВЫБЕРЕШЬ?"), (1930, 2010, "ПИШИ *1 ИЛИ *2 / В КОММЕНТАРИЯХ."),
]]

# ---------------------------------------------------------------- phone UI
def phone_frame(ctx, f, title, sub, draw_body, tilt=0.0):
    paint_bg(ctx, 'warehouse')
    ctx.rectangle(0, 0, W, H); col(ctx, '#0b0c12', 0.72); ctx.fill()
    ctx.save(); ctx.translate(540, 930); ctx.rotate(tilt)
    # sleeves + hands holding the phone
    for sx in (-1, 1):
        a = np.array([sx*360, 1100]); b = np.array([sx*318, 400])
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for lw, cc in ((150, OUT), (136, '#36775f')):
            ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(lw); col(ctx, cc); ctx.stroke()
        ctx.move_to(*(a*0.7+b*0.3 + np.array([sx*-30, 0]))); ctx.line_to(*(a*0.2+b*0.8 + np.array([sx*-30, 0])))
        ctx.set_line_width(14); col(ctx, '#5fae8f', 0.8); ctx.stroke()
    rrect(ctx, -300, -520, 600, 1040, 64); fill_stroke(ctx, '#15161c', 8)
    rrect(ctx, -276, -496, 552, 992, 46); col(ctx, '#f3f1ec'); ctx.fill()
    ctx.new_path(); ctx.save(); rrect(ctx, -276, -496, 552, 992, 46); ctx.clip()
    rrect(ctx, -60, -486, 120, 30, 15); col(ctx, '#15161c'); ctx.fill()
    text(ctx, '19:41' if 'ЧАТ' in title.upper() or True else '', -200, -456, 22, OUT)
    ctx.rectangle(-276, -430, 552, 100); col(ctx, '#2f7f62'); ctx.fill()
    ellipse(ctx, -210, -380, 30, 30, '#f2c230', 4); text(ctx, title[0], -210, -370, 26, OUT)
    text(ctx, title, -160, -384, 28, '#ffffff', center=False); text(ctx, sub, -160, -350, 20, '#cfe8dc', center=False)
    ctx.new_path(); draw_body(ctx); ctx.new_path()
    ctx.restore(); ctx.restore(); ctx.new_path()
    for sx in (-1, 1):   # hands gripping the phone edges
        ctx.new_path(); hand(ctx, (540 + sx*300, 930 + 330), (-1.2 if sx < 0 else math.pi + 1.2), 56)

def bubble(ctx, x, y, w, lines, mine=False, a=1, s=1, deleted=False):
    ctx.push_group(); ctx.translate(x, y); ctx.scale(s, s)
    h = 30 + 38*len(lines)
    rrect(ctx, 0, 0, w, h, 22); col(ctx, '#d8f5c6' if mine else '#ffffff'); ctx.fill_preserve()
    ctx.set_line_width(3); col(ctx, '#c9c6bd'); ctx.stroke()
    for i, (t, c) in enumerate(lines):
        ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC if deleted else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(26); ctx.move_to(22, 46 + i*38); col(ctx, c); ctx.show_text(t)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    return h

AD = [('Артур (склад)', '#2f7f62'), ('СРОЧНО! Склад, 2500 ₽', '#1d1b22'), ('за смену. Без опыта,', '#1d1b22'),
      ('с 16 лет. Пиши в лс', '#1d1b22')]

def chat_body(f, t_ad, deleted_at=None):
    def body(ctx):
        y = -300
        bubble(ctx, -250, y, 330, [('Лиза', '#8a5ad6'), ('кто на подработку летом?', '#1d1b22')]); y += 130
        bubble(ctx, -40, y, 300, [('я!! денег 0 😅'.replace('😅', ':('), '#1d1b22')], mine=True); y += 100
        if f >= t_ad:
            s = pop(f, t_ad, 7)
            if deleted_at is not None and f >= deleted_at:
                k = min(1, (f - deleted_at)/8)
                if k < 1: bubble(ctx, -250, y, 440, AD, a=1-k, s=s)
                bubble(ctx, -250, y, 440, [('Сообщение удалено', '#8a8a8a')], a=k, deleted=True)
                if k >= 1:
                    text(ctx, '🗑'.replace('🗑', ''), 0, 0, 10, OUT)
            else:
                bubble(ctx, -250, y, 440, AD, s=s)
                if f >= t_ad + 25: text(ctx, 'Ты и ещё 14 сохранили объявление'[:0], 0, 0, 10, OUT)
        rrect(ctx, -256, 410, 512, 64, 32); col(ctx, '#ffffff'); ctx.fill_preserve(); ctx.set_line_width(3); col(ctx, '#c9c6bd'); ctx.stroke()
        text(ctx, 'Сообщение', -220, 452, 24, '#9a9a9a', center=False)
    return body

def gallery_body(f, t0):
    def body(ctx):
        text(ctx, 'Скриншоты', -240, -280, 30, OUT, center=False)
        for r in range(3):
            for c_ in range(3):
                x, y = -250 + c_*172, -240 + r*230
                hl = (r == 0 and c_ == 0)
                rrect(ctx, x, y, 160, 220, 10)
                col(ctx, ['#c9d6e8', '#e8d6c9', '#d6e8c9'][(r+c_) % 3]); ctx.fill()
                if hl:
                    for i, (t, cc) in enumerate(AD):
                        ctx.rectangle(x+14, y+30+i*34, 132 - (i % 2)*30, 16); col(ctx, '#7d8a9a'); ctx.fill()
                    if f >= t0 + 12:
                        k = pop(f, t0 + 12, 8)
                        rrect(ctx, x-8, y-8, 176, 236, 14); ctx.set_line_width(10*k); col(ctx, '#2ec27e'); ctx.stroke()
                        ctx.save(); ctx.translate(x+150, y+10); ctx.scale(k, k); check(ctx, 0, 0, 34); ctx.restore()
        if f >= t0 + 22:
            a = min(1, (f - t0 - 22)/6)
            rrect(ctx, -230, 470 - 80, 460, 60, 30); col(ctx, '#2ec27e', a); ctx.fill()
            ctx.push_group(); text(ctx, 'Сохранено: 1 июля, 14:02', 0, 430, 24, '#ffffff'); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    return body

def call_body(f):
    def body(ctx):
        ctx.rectangle(-276, -430, 552, 960); g = cairo.LinearGradient(0, -430, 0, 500)
        g.add_color_stop_rgb(0, *hx('#2a3446')); g.add_color_stop_rgb(1, *hx('#12161e')); ctx.set_source(g); ctx.fill()
        p = 1 + 0.06*math.sin(f*0.4)
        for k in range(3):
            ellipse(ctx, 0, -160, (110 + k*30)*p, (110 + k*30)*p, '#3a86ff', 0, 0.12)
        ellipse(ctx, 0, -160, 100, 100, '#1f2a3a', 6); text(ctx, 'Б', 0, -130, 90, '#e3b23c')
        text(ctx, 'БРАТ', 0, 20, 64, '#ffffff'); text(ctx, 'вызов…', 0, 70, 30, '#9fb4cc')
        ellipse(ctx, 0, 330, 56, 56, '#ff3b30', 5); text(ctx, '✕'.replace('✕', 'x'), 0, 345, 46, '#ffffff')
    return body

# ---------------------------------------------------------------- rule cards
def card(ctx, y, h, kind, label, badge, a=1, s=1):
    c = '#ff3b30' if kind == 'bad' else '#2ec27e'
    ctx.push_group(); ctx.translate(540, y + h/2); ctx.scale(s, s); ctx.translate(-540, -(y + h/2))
    rrect(ctx, 60, y, 960, h, 30); col(ctx, '#171925'); ctx.fill_preserve(); ctx.set_line_width(8); col(ctx, c); ctx.stroke()
    rrect(ctx, 60, y, 960, 74, 30); col(ctx, c); ctx.fill()
    ctx.rectangle(60, y+40, 960, 34); col(ctx, c); ctx.fill()
    text(ctx, label, 100, y + 52, 32, '#ffffff', center=False)
    rrect(ctx, 830, y + 16, 160, 44, 12); col(ctx, '#ffffff'); ctx.fill(); text(ctx, badge, 910, y + 47, 26, c)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def rule(ctx, f, t0, num, bad, good, accent):
    dark_card_bg(ctx, f)
    s = pop(f, t0, 6); ctx.save(); ctx.translate(540, 300); ctx.scale(s, s); chip(ctx, f'ПРАВИЛО {num}', 0, 0, 40, accent); ctx.restore()
    for (kind, y, tt, data) in (('bad', 400, t0 + 18, bad), ('good', 940, t0 + 60, good)):
        if f < tt:
            rrect(ctx, 60, y, 960, 500, 30); ctx.set_line_width(4); ctx.set_dash([18, 14]); col(ctx, '#ffffff', 0.15); ctx.stroke(); ctx.set_dash([])
            continue
        k = pop(f, tt, 7)
        card(ctx, y, 500, kind, data[0], 'НЕЛЬЗЯ' if kind == 'bad' else 'МОЖНО', 1, k)
        ctx.save(); ctx.translate(540, y + 290); ctx.scale(k, k); data[1](ctx, f - tt); ctx.restore()

def icon_r1_bad(ctx, lf):
    t = min(1, lf/18)
    sleeve_arm(ctx, (420, -40), (170, 0), 70, '#f4f1ea'); hand(ctx, (150, 0), math.pi, 46)
    passport(ctx, -160 + 260*ease(t, 'io'), 10, 0.2*(1-t), 1.1)
    if lf > 22: s = pop(lf, 22, 6); ctx.save(); ctx.scale(s, s); cross(ctx, -250, -110, 54); ctx.restore()
def icon_r1_good(ctx, lf):
    sleeve_arm(ctx, (-460, 120), (-210, 40), 70, '#36775f'); passport(ctx, -170, 0, -0.15, 1.1); hand(ctx, (-210, 60), -0.3, 46)
    rrect(ctx, 60, -150, 190, 300, 26); fill_stroke(ctx, '#15161c', 6); rrect(ctx, 76, -130, 158, 260, 14); col(ctx, '#f3f1ec'); ctx.fill()
    passport(ctx, 155, 0, 0, 0.7); text(ctx, 'фото', 155, 112, 22, '#5a5a5a')
    if lf > 12: s = pop(lf, 12, 6); ctx.save(); ctx.translate(-20, -150); ctx.scale(s, s); check(ctx, 0, 0, 50); ctx.restore()
    text(ctx, 'показать или дать копию', 0, 190, 30, '#cfd3e0')
def icon_r2_bad(ctx, lf):
    rrect(ctx, -320, -120, 520, 150, 40); fill_stroke(ctx, '#ffffff', 6)
    poly(ctx, [(-220, 28), (-180, 28), (-240, 80)], '#ffffff', 6)
    text(ctx, '«ну, на словах', -60, -60, 34, OUT); text(ctx, 'обещали 2500…»', -60, -14, 34, OUT)
    text(ctx, '?', 280, 10, 160, '#ff3b30')
    if lf > 18: s = pop(lf, 18, 6); ctx.save(); ctx.scale(s, s); cross(ctx, 300, -130, 46); ctx.restore()
def icon_r2_good(ctx, lf):
    poly(ctx, [(-190, -60), (-90, -60), (-70, -90), (190, -90), (190, 140), (-190, 140)], '#f2c230', 6)
    text(ctx, 'ДОКАЗАТЕЛЬСТВА', 0, 70, 30, OUT)
    for i in range(3):
        t = min(1, max(0, (lf - i*10)/16)); e = ease(t, 'io')
        x0, y0 = -380 + i*60, -200 + i*30; x1, y1 = 0 + i*20, -40
        x = x0 + (x1-x0)*e; y = y0 + (y1-y0)*e - 120*math.sin(math.pi*t)
        if t < 1:
            ctx.save(); ctx.translate(x, y); ctx.rotate(-0.3*(1-t)); ctx.scale(1-0.4*e, 1-0.4*e)
            rrect(ctx, -55, -90, 110, 180, 12); fill_stroke(ctx, '#ffffff', 5)
            for k in range(4): ctx.rectangle(-40, -64 + k*34, 80 - (k % 2)*24, 14); col(ctx, ['#2f7f62', '#7d8a9a'][k > 0]); ctx.fill()
            ctx.restore()
    text(ctx, 'скрины: объявление, сумма, график', 0, 200, 28, '#cfd3e0')
    if lf > 50: s = pop(lf, 50, 6); ctx.save(); ctx.translate(230, -110); ctx.scale(s, s); check(ctx, 0, 0, 50); ctx.restore()
def icon_r3_bad(ctx, lf):
    ctx.save(); ctx.translate(-200, 0); ctx.scale(1.3, 1.3)
    ellipse(ctx, 0, 0, 70, 84, C.SK_HERO, 6); ellipse(ctx, -22, -6, 14, 14, '#ffffff', 4); ellipse(ctx, 22, -6, 14, 14, '#ffffff', 4)
    ellipse(ctx, -22, -2, 6, 6, OUT, 0); ellipse(ctx, 22, -2, 6, 6, OUT, 0)
    ctx.move_to(-60, -50); ctx.curve_to(-40, -110, 50, -110, 64, -40); ctx.line_to(30, -60); ctx.line_to(-60, -40); ctx.close_path(); fill_stroke(ctx, '#1f1b24', 5)
    ctx.restore()
    rrect(ctx, 0, -120, 330, 120, 50); fill_stroke(ctx, '#ffffff', 6)
    for k, (dx, dy, r) in enumerate(((-10, 20, 16), (-40, 50, 10))): ellipse(ctx, dx, dy, r, r, '#ffffff', 5)
    text(ctx, '«разберусь', 165, -72, 34, OUT); text(ctx, 'сам…»', 165, -28, 34, OUT)
    if lf > 16: s = pop(lf, 16, 6); ctx.save(); ctx.scale(s, s); cross(ctx, 330, -140, 46); ctx.restore()
def icon_r3_good(ctx, lf):
    rrect(ctx, -130, -180, 260, 360, 34); fill_stroke(ctx, '#15161c', 6); rrect(ctx, -112, -160, 224, 320, 22); col(ctx, '#2a3446'); ctx.fill()
    p = 1 + 0.06*math.sin(lf*0.4)
    ellipse(ctx, 0, -50, 60*p, 60*p, '#2ec27e', 0, 0.2); ellipse(ctx, 0, -50, 48, 48, '#ff9fb2', 5); text(ctx, 'М', 0, -34, 46, OUT)
    text(ctx, 'Мама', 0, 50, 40, '#ffffff'); ellipse(ctx, 0, 120, 30, 30, '#2ec27e', 4)
    text(ctx, 'маме, папе или тому, кому доверяешь', 0, 220, 26, '#cfd3e0')
    if lf > 12: s = pop(lf, 12, 6); ctx.save(); ctx.translate(200, -150); ctx.scale(s, s); check(ctx, 0, 0, 50); ctx.restore()

# ---------------------------------------------------------------- shots
def sh_safe(ctx, f):                                   # 0-100
    z = 2.6 + 0.15*f/100; cam(ctx, z, (900, 1405)); paint_bg(ctx, 'office')
    door_t = float(K(f, [(0, 0), (30, 0), (46, 1.04, 'i'), (50, 1)]))
    if door_t < 1:
        rrect(ctx, 776, 1276, 248, 268, 8); col(ctx, '#15171b'); ctx.fill()
        ctx.rectangle(786, 1404, 228, 10); col(ctx, '#3a3f46'); ctx.fill()
        for k in range(3): rrect(ctx, 800 + k*20, 1330 - k*6, 120, 16, 3); fill_stroke(ctx, '#f1e6c8', 2)   # envelopes inside
    pp = float(K(f, [(0, 0), (26, 1, 'o')]))
    if f < 46: passport(ctx, 700 + 200*pp, 1410 + 40*pp, 0.25*(1-pp), 0.9 - 0.15*pp)
    if f < 40:
        hx_ = 700 + 200*pp - float(K(f, [(0, 0), (26, 0), (40, 260, 'i')]))
        sleeve_arm(ctx, (hx_ - 380, 1560), (hx_ - 60, 1440), 60, '#e2b48f'); hand(ctx, (hx_ - 40, 1430), -0.3, 34)
    if door_t < 1:
        w = 250*(1 - min(door_t, 1))
        poly(ctx, [(1040, 1266), (1040, 1554), (1040 + w*0.9, 1600), (1040 + w*0.9, 1220)], '#7b828c', 6)
        if w > 60: ellipse(ctx, 1040 + w*0.45, 1410, 26*w/250, 30, '#c8ced6', 5)
    # key turns, then is pulled out
    kt = float(K(f, [(0, 0), (54, 0), (66, 1, 'io')])); kout = float(K(f, [(0, 0), (72, 0), (88, 1, 'i')]))
    if f >= 52:
        kx, ky = 880 - 90*kout, 1490 - 40*kout
        ctx.save(); ctx.translate(kx, ky); ctx.rotate(math.pi/2*kt)
        ctx.rectangle(-5, -4, 40, 8); fill_stroke(ctx, '#d7b24a', 3); ellipse(ctx, -16, 0, 14, 14, '#d7b24a', 4); ctx.restore()
        sleeve_arm(ctx, (kx - 260, ky + 160), (kx - 34, ky + 10), 58, '#e2b48f'); hand(ctx, (kx - 22, ky), -0.5, 30)

def sh_artur_cu(ctx, f, lf):
    cam(ctx, 2.15, (530, 1085)); paint_bg(ctx, 'office')
    person(ctx, C.draw_artur, 520, 1800, dict(drop=breathe(f), tilt=3*math.sin(lf*0.12),
           face=dict(mouth=talk(f, 108, 150) if talk(f, 108, 150) != 'X' else 'S', blink=blink_at(f, 70, 12), look=(0.2, 0.1))))

def sh_phone_ad(ctx, f, lf):
    phone_frame(ctx, f, 'Школа №7 · 10Б', '28 участников', chat_body(f, 175), tilt=0.02*math.sin(lf*0.08))
    chip(ctx, 'НЕДЕЛЮ НАЗАД', W/2, 225, 38, '#5fae8f')

def sh_wh_wide(ctx, f, lf):
    cam(ctx, 1.0 + 0.03*lf/90, (540, 990)); paint_bg(ctx, 'warehouse')
    person(ctx, C.draw_hero, 250, 1800, dict(phone=False, drop=breathe(f), face=dict(mouth='E', brow=0.0, look=(0.8, 0), blink=blink_at(f, 77, 5))), 0.92)
    person(ctx, C.draw_timur, 520, 1800, dict(drop=breathe(f, 20), face=dict(mouth='E', look=(0.8, 0), blink=blink_at(f, 81, 30))), 0.92)
    person(ctx, C.draw_artur, 830, 1800, dict(drop=breathe(f, 40), face=dict(mouth='S', look=(-0.7, 0.1), blink=blink_at(f, 73, 50))), 0.92)
    s = pop(f, 268, 7)
    ctx.save(); ctx.translate(830, 900); ctx.scale(s, s)
    rrect(ctx, -170, -40, 340, 80, 20); col(ctx, '#121117'); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, '#e3b23c'); ctx.stroke()
    text(ctx, 'ЛУЧШИЙ НАЧАЛЬНИК', 0, -2, 26, '#ffffff')
    for k in range(5): star(ctx, -64 + k*32, 22, 12)
    ctx.restore()
    ctx.identity_matrix(); vignette(ctx); chip(ctx, 'СКЛАД · ПОНЕДЕЛЬНИК', W/2, 225, 38, '#f2c230')

def sh_note(ctx, f, lf):
    cam(ctx, 3.6 + 0.3*lf/70, (640, 800)); paint_bg(ctx, 'warehouse')
    s = 1 + 0.06*math.sin(lf*0.5) if lf > 20 else 1
    ctx.save(); ctx.translate(660, 790); ctx.rotate(0.05); ctx.scale(s, s)
    ctx.rectangle(-36, -44, 72, 88); ctx.set_line_width(5); col(ctx, '#ff3b30', 0.9 if lf > 20 else 0); ctx.stroke(); ctx.restore()

def sh_envelope(ctx, f, lf):
    cam(ctx, 1.6, (540, 1150)); paint_bg(ctx, 'office'); ctx.identity_matrix()
    ctx.rectangle(0, 0, W, H); col(ctx, '#0b0c12', 0.55); ctx.fill()
    flap = float(K(lf, [(0, 0), (10, 0), (24, 1, 'o')])); turn = float(K(lf, [(0, 0), (34, 0), (52, 1, 'io')]))
    shake = 8*math.sin(lf*1.7) if 52 < lf < 78 else 0
    ctx.save(); ctx.translate(540 + shake, 900); ctx.rotate(math.pi*turn*0.95)
    for sx in (-1, 1):
        sleeve_arm(ctx, (sx*330, 900 if turn < 0.5 else -900), (sx*262, 60), 110, '#36775f')
    rrect(ctx, -280, -170, 560, 340, 14); fill_stroke(ctx, '#efe2c2', 7)
    ctx.move_to(-280, -170); ctx.line_to(0, -20 if flap < 0.5 else -170 - 160*(flap-0.5)*2); ctx.line_to(280, -170)
    col(ctx, '#e2d2ac'); ctx.fill_preserve(); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    ctx.select_font_face('Inter', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(54)
    ctx.move_to(-60, 90); col(ctx, '#3a3a6a'); ctx.show_text('ТЫ')
    for sx in (-1, 1): hand(ctx, (sx*260, 40), 0 if sx < 0 else math.pi, 56)
    ctx.restore()
    if lf > 60:     # nothing falls out — a lonely bit of dust
        y = 1080 + (lf-60)*9; ellipse(ctx, 560, y, 4, 4, '#ffffff', 0, 0.6)
    chip(ctx, 'ПЯТНИЦА · 20:00', W/2, 225, 38, '#e3b23c')

def fines_badge(ctx, x, y, amount, why, s):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -130, -36, 260, 72, 18); col(ctx, '#ff3b30'); ctx.fill_preserve(); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    text(ctx, amount, -50, 13, 34, '#ffffff'); text(ctx, why, 62, 9, 20, '#ffe0dc')
    ctx.restore()

def sh_fines(ctx, f, lf):
    cam(ctx, 1.35, (560, 1250)); paint_bg(ctx, 'office')
    person(ctx, C.draw_artur, 520, 1800, dict(drop=breathe(f), tilt=2*math.sin(lf*0.2), tR=(130, 90), key=False, handR='open',
           face=dict(mouth=talk(f, 514, 596), brow=0.4, look=(0.5, 0.15), blink=blink_at(f, 70, 3))))
    for i, (t0, amt, why) in enumerate(((524, '−1000', 'опоздание'), (548, '−1500', 'коробка'), (572, '−2500', 'форма'))):
        if f >= t0: fines_badge(ctx, 800, 880 + i*100, amt, why, pop(f, t0, 6))

def sh_timur(ctx, f, lf):
    cam(ctx, 1.55, (420, 1200)); paint_bg(ctx, 'warehouse')
    person(ctx, C.draw_hero, 240, 1800, dict(phone=False, drop=breathe(f), face=dict(mouth='O' if lf > 30 else 'X', brow=-1.0, look=(0.8, 0), pup=0.8, blink=blink_at(f, 64, 9))), 0.95)
    vest = lf < 12
    person(ctx, C.draw_timur, 560, 1800, dict(box=False, vest=vest, vest_in_hand=not vest, drop=breathe(f, 20), tilt=-4,
           tR=(110, 250), face=dict(mouth=talk(f, 792, 822), brow=0.8, look=(0.9, 0), blink=blink_at(f, 50, 0))), 0.95)

def sh_threat(ctx, f, lf):
    z = 1.5 + 0.25*lf/120; cam(ctx, z, (650, 1250)); paint_bg(ctx, 'office')
    person(ctx, C.draw_artur, 520, 1800, dict(drop=breathe(f) + 6, lean=4, tilt=-4, tR=(110, 300), key=False, handR='fist',
           face=dict(mouth=talk(f, 876, 985), brow=1.3, squint=0.3, lid=0.32, look=(0.2, 0.2), blink=blink_at(f, 90, 0))))

def sh_hero_run(ctx, f, lf):
    cam(ctx, 1.0, (540, 980)); paint_bg(ctx, 'checkpoint')
    person(ctx, C.draw_guard, 230, 1800, dict(drop=breathe(f), face=dict(look=(1, 0.1), mouth='F', blink=blink_at(f, 88, 40))), 0.95)
    run = float(K(lf, [(0, 0), (45, 1, 'o')])); x = 1080 - 440*run
    bob = -14*abs(math.sin(lf*0.55)) if lf < 45 else 0
    person(ctx, C.draw_hero, x, 1800, dict(phone=False, drop=bob + breathe(f), lean=-10*(1-run) - 2, tR=(130, 150),
           face=dict(mouth=talk(f, 1556, 1600) if lf > 50 else 'O', brow=-1.4, look=(-1, 0), pup=0.7, blink=blink_at(f, 97, 3))), 0.95)
    ctx.identity_matrix(); vignette(ctx); chip(ctx, 'ПРОХОДНАЯ · 20:07', W/2, 225, 38, '#6b8fd6')

def sh_call(ctx, f, lf):
    phone_frame(ctx, f, 'Вызов', 'охрана · пост 1', call_body(f))

def sh_guard_cu(ctx, f, lf):
    cam(ctx, 2.1, (232, 1030)); paint_bg(ctx, 'checkpoint')
    person(ctx, C.draw_guard, 230, 1800, dict(phone=True, drop=breathe(f), tilt=3, face=dict(mouth=talk(f, 1684, 1730), look=(0.6, 0.2), brow=1.0, blink=blink_at(f, 60, 10))), 0.95)

def sh_shoulder(ctx, f, lf):
    cam(ctx, 2.2 + 0.2*lf/120, (640, 1110)); paint_bg(ctx, 'checkpoint')
    blinkred = (lf // 8) % 2 == 0
    ellipse(ctx, 605, 1230, 16, 16, '#ff3b30' if blinkred else '#5a1a18', 0)
    if blinkred:
        g = cairo.RadialGradient(605, 1230, 4, 605, 1230, 90); g.add_color_stop_rgba(0, 1, 0.2, 0.2, 0.5); g.add_color_stop_rgba(1, 1, 0.2, 0.2, 0)
        ctx.rectangle(400, 1000, 400, 400); ctx.set_source(g); ctx.fill()
    person(ctx, C.draw_hero, 620, 1800, dict(phone=False, drop=breathe(f) + float(K(lf, [(0, 0), (20, 0), (24, 10, 'o'), (40, 6)])), tilt=-4,
           face=dict(mouth='X' if lf < 20 else 'M', brow=-1.5, look=(0.7, 0.2) if lf > 22 else (-0.6, 0), pup=0.55, blink=blink_at(f, 55, 2))), 0.95)
    ht = float(K(lf, [(0, 0), (10, 0), (22, 1, 'o')]))
    hx_ = 1000 - 290*ht; hy = 1300 - 120*ht
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    sleeve_arm(ctx, (hx_ + 420, hy + 160), (hx_ + 160, hy + 60), 70, '#f4f1ea')
    sleeve_arm(ctx, (hx_ + 170, hy + 64), (hx_ + 20, hy + 6), 54, '#e2b48f')
    ctx.save(); ctx.translate(hx_ + 110, hy + 40); ctx.rotate(0.38); rrect(ctx, -12, -34, 24, 68, 6); fill_stroke(ctx, '#f0c24a', 4); ctx.restore()
    hand(ctx, (hx_, hy), math.pi + 0.5, 40, 'open')
    if lf > 22:
        for k in range(3):
            a = -2.4 + k*0.35; ctx.move_to(hx_ + 60*math.cos(a), hy + 60*math.sin(a)); ctx.line_to(hx_ + 86*math.cos(a), hy + 86*math.sin(a))
            ctx.set_line_width(6); col(ctx, '#ff3b30', 0.8); ctx.stroke()

def portrait(ctx, cx, cy, r, st):
    ctx.save(); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.clip()
    ctx.rectangle(cx-r, cy-r, 2*r, 2*r); col(ctx, '#2a3446'); ctx.fill()
    ctx.translate(cx, cy); ctx.scale(1.25, 1.25); ctx.translate(-380 - 4, -(1330 - 690))
    C.draw_hero(ctx, 380, 1330, st)
    ctx.restore()
    ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()

def choice_pic(ctx, cx, cy, r, kind, lf):
    ctx.save(); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.clip()
    if kind == 1:      # stay a month: warehouse + "30 days" calendar + locked passport
        ctx.save(); ctx.translate(cx, cy); ctx.scale(0.42, 0.42); ctx.translate(-550, -1050); paint_bg(ctx, 'warehouse'); ctx.restore()
        ctx.rectangle(cx-r, cy-r, 2*r, 2*r); col(ctx, '#0b0c12', 0.35); ctx.fill()
        rrect(ctx, cx-70, cy-82, 120, 130, 12); fill_stroke(ctx, '#ffffff', 5)
        ctx.rectangle(cx-70, cy-82, 120, 36); col(ctx, '#d43b30'); ctx.fill()
        text(ctx, 'ДНЕЙ', cx-10, cy-56, 20, '#ffffff'); text(ctx, '30', cx-10, cy+26, 64, OUT)
        for k in range(3): ellipse(ctx, cx-46+k*36, cy-82, 6, 6, '#c8ced6', 3)
        passport(ctx, cx+58, cy+52, 0.15, 0.5)
        for k in range(4):
            ctx.move_to(cx+30+k*18, cy+8); ctx.line_to(cx+30+k*18, cy+98); ctx.set_line_width(6); col(ctx, '#3a3f46'); ctx.stroke()
    else:              # leave: exit door + calling mum
        ctx.save(); ctx.translate(cx, cy); ctx.scale(0.5, 0.5); ctx.translate(-710, -820); paint_bg(ctx, 'checkpoint'); ctx.restore()
        ctx.rectangle(cx-r, cy-r, 2*r, 2*r); col(ctx, '#0b0c12', 0.25); ctx.fill()
        ctx.save(); ctx.translate(cx+50, cy+30); ctx.rotate(0.15)
        rrect(ctx, -40, -70, 80, 140, 14); fill_stroke(ctx, '#15161c', 5); rrect(ctx, -32, -60, 64, 120, 8); col(ctx, '#2a3446'); ctx.fill()
        p = 1 + 0.08*math.sin(lf*0.4)
        ellipse(ctx, 0, -18, 22*p, 22*p, '#2ec27e', 0, 0.3); ellipse(ctx, 0, -18, 17, 17, '#ff9fb2', 3); text(ctx, 'М', 0, -11, 18, OUT)
        text(ctx, 'Мама', 0, 24, 16, '#ffffff'); ellipse(ctx, 0, 46, 9, 9, '#2ec27e', 2)
        ctx.restore()
        for k in range(3):
            ctx.arc(cx+50, cy+10, 60 + k*16, -0.8, 0.2); ctx.set_line_width(5); col(ctx, '#2ec27e', 0.8 - k*0.25); ctx.stroke()
    ctx.restore()
    ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()

def sh_choice(ctx, f, lf):
    paint_bg(ctx, 'checkpoint'); ctx.rectangle(0, 0, W, H); col(ctx, '#0b0c12', 0.75); ctx.fill()
    s = pop(f, 1862, 6); ctx.save(); ctx.translate(540, 330); ctx.scale(s, s); text(ctx, 'ЧТО ТЫ ВЫБЕРЕШЬ?', 0, 0, 64, '#f6c21c'); ctx.restore()
    opts = ((1868, 470, '#2ec27e', '1', 'ОСТАТЬСЯ НА МЕСЯЦ', 'и вернуть паспорт', dict(phone=False, face=dict(mouth='F', brow=-1.2, look=(0, 0.2)))),
            (1882, 880, '#ff3b30', '2', 'ПОЗВОНИТЬ МАМЕ', 'и уйти без паспорта', dict(phone=False, face=dict(mouth='X', brow=0.6, look=(0, 0)))))
    for t0, y, c, num, a, b, st in opts:
        if f < t0: continue
        k = pop(f, t0, 7)
        ctx.push_group(); ctx.translate(540, y + 160); ctx.scale(k, k); ctx.translate(-540, -(y + 160))
        rrect(ctx, 60, y, 960, 320, 36); col(ctx, '#14151d'); ctx.fill_preserve(); ctx.set_line_width(8); col(ctx, c); ctx.stroke()
        choice_pic(ctx, 230, y + 160, 120, int(num), lf)
        text(ctx, a, 630, y + 150, 38, '#ffffff'); text(ctx, b, 630, y + 200, 30, '#b9bccb')
        ctx.new_path(); ellipse(ctx, 950, y + 60, 36, 36, c, 5); text(ctx, num, 950, y + 76, 44, '#ffffff')
        ctx.pop_group_to_source(); ctx.paint()
    if f >= 1876:
        ctx.new_path(); ellipse(ctx, 540, 840, 34, 34, '#14151d', 5); text(ctx, 'или', 540, 848, 22, '#ffffff')
    if f >= 1900:
        a = min(1, (f-1900)/6); rrect(ctx, 170, 1260, 740, 80, 20); col(ctx, '#14151d', a); ctx.fill_preserve(); ctx.set_line_width(4); col(ctx, '#ffffff', 0.4*a); ctx.stroke()
        ctx.push_group(); text(ctx, 'ПИШИ 1 ИЛИ 2 В КОММЕНТАРИЯХ', 540, 1312, 32, '#ffffff'); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def sh_end(ctx, f, lf):
    col(ctx, '#0c0d13'); ctx.paint()
    a = min(1, lf/8)
    ctx.push_group()
    text(ctx, 'СЛЕДУЮЩАЯ ПЯТНИЦА · 20:00', 540, 640, 28, '#ff6b6b')
    text(ctx, 'ЧАСТЬ 2', 540, 740, 96, '#ffffff'); text(ctx, 'ПОДРАБОТКА', 540, 830, 56, '#f6c21c')
    rrect(ctx, 90, 920, 900, 420, 28); col(ctx, '#171925'); ctx.fill_preserve(); ctx.set_line_width(4); col(ctx, '#ffffff', 0.2); ctx.stroke()
    text(ctx, 'Работодатель не имеет права', 540, 1000, 34, '#ffffff'); text(ctx, 'забирать твой паспорт.', 540, 1046, 34, '#ffffff')
    text(ctx, 'Если с тобой так поступили — скажи родителям.', 540, 1110, 28, '#cfd3e0')
    text(ctx, '112 — экстренный вызов', 540, 1190, 32, '#ff6b6b')
    text(ctx, '8-800-2000-122 — детский телефон доверия', 540, 1244, 30, '#ffffff')
    text(ctx, 'бесплатно, анонимно, круглосуточно', 540, 1292, 24, '#9a9eb0')
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

SHOTS = [
    (0, 100, lambda c, f, lf: sh_safe(c, f)),
    (100, 160, sh_artur_cu), (160, 260, sh_phone_ad), (260, 350, sh_wh_wide), (350, 420, sh_note),
    (420, 510, sh_envelope), (510, 600, sh_fines),
    (600, 780, lambda c, f, lf: rule(c, f, 600, 1, ('ОТДАТЬ ОРИГИНАЛ', icon_r1_bad), ('ПОКАЗАТЬ ИЛИ ДАТЬ КОПИЮ', icon_r1_good), '#ff6b8a')),
    (780, 870, sh_timur), (870, 990, sh_threat),
    (990, 1170, lambda c, f, lf: rule(c, f, 990, 2, ('ДОГОВОРИЛИСЬ НА СЛОВАХ', icon_r2_bad), ('СКРИНЫ ВСЕГО', icon_r2_good), '#f2c230')),
    (1170, 1260, lambda c, f, lf: phone_frame(c, f, 'Школа №7 · 10Б', '28 участников', chat_body(f, 0, 1190))),
    (1260, 1330, lambda c, f, lf: phone_frame(c, f, 'Галерея', 'Скриншоты · 48', gallery_body(f, 1260))),
    (1330, 1500, lambda c, f, lf: rule(c, f, 1330, 3, ('ТЕРПЕТЬ И МОЛЧАТЬ', icon_r3_bad), ('СКАЗАТЬ ВЗРОСЛОМУ СРАЗУ', icon_r3_good), '#5fae8f')),
    (1500, 1620, sh_hero_run), (1620, 1680, sh_call), (1680, 1740, sh_guard_cu), (1740, 1860, sh_shoulder),
    (1860, 2010, sh_choice), (2010, N, sh_end),
]

def render(ctx, f):
    for s, e, fn in SHOTS:
        if s <= f < e:
            ctx.save(); fn(ctx, f, f - s); ctx.restore(); break
    ctx.identity_matrix()
    if f < 2010 and not (600 <= f < 780 or 990 <= f < 1170 or 1330 <= f < 1500 or 1860 <= f < 2010): vignette(ctx)
    if 48 <= f < 72:   # ЩЁЛК!
        s = pop(f, 48, 5); a = min(1, (72-f)/5)
        ctx.push_group(); ctx.translate(540, 470); ctx.rotate(-0.08); ctx.scale(s, s)
        setfont(ctx, 150); tw = ctx.text_extents('ЩЁЛК!').x_advance; ctx.move_to(-tw/2, 50); ctx.text_path('ЩЁЛК!')
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(26); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#f6c21c'); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    for p in PAGES: caption(ctx, f, p)

def setup_voice():
    global VOICE, PAGES, N
    import voice_tl as V, wave as wv
    env = {}
    for name in ('narr', 'artur', 'timur', 'hero', 'guard', 'final'):
        w = wv.open(f'vo/{name}.wav'); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float)/32768; sr = w.getframerate()
        hop = sr//30; e = np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean() + 1e-12) for i in range(len(x)//hop)])
        env[name] = e/max(e.max(), 1e-6)
    clips = [(n, a, b, st, V.out2src(st*30), V.out2src((st + b - a)*30)) for n, a, b, st in V.CLIPS]
    VOICE = dict(clips=clips, env=env, src2out=V.src2out)
    PAGES = V.pages_src(); N = V.N_OUT
    return V.out2src

def main():
    out2src = setup_voice() if os.environ.get('VOICE') else (lambda x: x)
    only = [int(x) for x in sys.argv[1:]]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ff = None
    if not only:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'pilot_tmp.mp4'],
                              stdin=subprocess.PIPE)
    for f in (only or range(N)):
        ctx = cairo.Context(surf); col(ctx, '#000000'); ctx.paint(); render(ctx, out2src(f)); surf.flush()
        if only: surf.write_to_png(f'pt_{f:04d}.png')
        else: ff.stdin.write(bytes(surf.get_data()))
    if ff:
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.replace('pilot_tmp.mp4', 'pilot_video.mp4')


# ======================================================================== richer rule screens
def rule_bg(ctx, f, lf, loc, accent, num):
    z = 1.25 + 0.04*lf/180
    ctx.save(); cam(ctx, z, (540, 1100)); paint_bg(ctx, loc); ctx.restore()
    ctx.rectangle(0, 0, W, H); col(ctx, '#0b0c14', 0.72); ctx.fill()
    r, g, b = hx(accent)
    gr = cairo.LinearGradient(0, 0, W, H); gr.add_color_stop_rgba(0, r, g, b, 0.22); gr.add_color_stop_rgba(0.6, r, g, b, 0.0); gr.add_color_stop_rgba(1, r, g, b, 0.18)
    ctx.rectangle(0, 0, W, H); ctx.set_source(gr); ctx.fill()
    ctx.save(); ctx.rectangle(0, 0, W, H); ctx.clip()           # moving diagonal stripes
    off = (lf*2) % 80
    for k in range(-30, 40):
        x = k*80 + off; ctx.move_to(x, 0); ctx.line_to(x + 600, H); ctx.set_line_width(18); col(ctx, accent, 0.035); ctx.stroke()
    ctx.restore()
    setfont(ctx, 900); ctx.move_to(560, 1500); ctx.text_path(str(num)); col(ctx, accent, 0.07); ctx.fill()

SCN = dict(x0=60, y0=414, w=960, h=446)      # scene area inside a card (y0 adds per card)
def mini_scene(ctx, card_y, world_rect, draw_world, lf):
    wx, wy, ww = world_rect; sc = 960/ww
    ctx.save(); rrect(ctx, 64, card_y + 74, 952, 442, 26); ctx.clip()
    ctx.translate(60, card_y + 74); ctx.scale(sc, sc); ctx.translate(-wx, -wy)
    draw_world(ctx, lf)
    ctx.restore()

def stamp(ctx, x, y, kind, lf, t0):
    if lf < t0: return
    s = 1.6 - 0.6*ease((lf - t0)/5, 'o'); a = min(1, (lf - t0 + 1)/3)
    ctx.push_group(); ctx.translate(x, y); ctx.rotate(-0.15); ctx.scale(s, s)
    if kind == 'bad': cross(ctx, 0, 0, 58)
    else: check(ctx, 0, 0, 58)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def card2(ctx, y, kind, label, k):
    c = '#ff3b30' if kind == 'bad' else '#2ec27e'
    ctx.translate(540, y + 260); ctx.scale(k, k); ctx.translate(-540, -(y + 260))
    rrect(ctx, 60, y, 960, 520, 30); col(ctx, '#11121a'); ctx.fill_preserve(); ctx.set_line_width(9); col(ctx, c); ctx.stroke()
    rrect(ctx, 60, y, 960, 80, 30); col(ctx, c); ctx.fill(); ctx.rectangle(60, y + 44, 960, 36); col(ctx, c); ctx.fill()
    text(ctx, label, 100, y + 54, 32, '#ffffff', center=False)
    rrect(ctx, 830, y + 18, 160, 46, 12); col(ctx, '#ffffff'); ctx.fill(); text(ctx, 'НЕЛЬЗЯ' if kind == 'bad' else 'МОЖНО', 910, y + 51, 26, c)

def rule2(ctx, f, t0, num, loc, accent, bad, good):
    lf = f - t0
    rule_bg(ctx, f, lf, loc, accent, num)
    s = pop(f, t0, 6); ctx.save(); ctx.translate(540, 270); ctx.scale(s, s); chip(ctx, f'ПРАВИЛО {num}', 0, 0, 44, accent); ctx.restore()
    for kind, y, tt, (label, rect, fn, mark) in (('bad', 340, t0 + 16, bad), ('good', 900, t0 + 62, good)):
        if f < tt:
            rrect(ctx, 60, y, 960, 520, 30); ctx.set_line_width(4); ctx.set_dash([18, 14]); col(ctx, '#ffffff', 0.18); ctx.stroke(); ctx.set_dash([])
            continue
        k = pop(f, tt, 7); ctx.save(); card2(ctx, y, kind, label, k)
        mini_scene(ctx, y, rect, fn, f - tt)
        stamp(ctx, 940, y + 170, kind, f - tt, mark)
        ctx.restore()

# --- mini-scenes (world coordinates of the location backgrounds) ---
def ms_r1_bad(ctx, lf):          # you hand the passport over, it disappears into his hand
    paint_bg(ctx, 'office')
    t = float(K(lf, [(0, 0), (10, 0), (28, 1, 'io')]))
    person(ctx, C.draw_hero, 330, 1800, dict(phone=False, tR=(200 - 60*t, 150), face=dict(mouth='M', brow=-0.4, look=(1, 0), blink=blink_at(lf, 60, 5))), 0.95)
    person(ctx, C.draw_artur, 790, 1800, dict(tR=(-40 + 40*t, 160), key=False, handR='open' if t < 0.9 else 'fist',
           face=dict(mouth='S', look=(-0.8, 0.1), blink=blink_at(lf, 70, 30))), 0.95)
    px = 560 + 170*t; passport(ctx, px, 1300 - 20*t, 0.3 - 0.3*t, 0.75)
def ms_r1_good(ctx, lf):         # you only show it / take a photo, it stays in your hand
    paint_bg(ctx, 'office')
    person(ctx, C.draw_artur, 800, 1800, dict(key=True, face=dict(mouth='F', brow=0.9, look=(-0.8, 0.1), blink=blink_at(lf, 70, 30))), 0.95)
    person(ctx, C.draw_hero, 340, 1800, dict(phone=True, face=dict(mouth='X', brow=0.2, look=(0.4, -0.3), blink=blink_at(lf, 60, 9))), 0.95)
    passport(ctx, 560, 1260, -0.1, 0.8)
    if 14 <= lf < 18:                 # camera flash
        ctx.rectangle(0, 0, 2000, 3000); col(ctx, '#ffffff', 0.7); ctx.fill()
    if lf >= 18:
        rrect(ctx, 470, 1070, 180, 60, 16); fill_stroke(ctx, '#2ec27e', 4); text(ctx, 'КОПИЯ', 560, 1112, 30, '#ffffff')
def ms_r2_bad(ctx, lf):          # verbal promise only
    paint_bg(ctx, 'warehouse')
    person(ctx, C.draw_hero, 330, 1800, dict(phone=False, face=dict(mouth='E', look=(1, 0), blink=blink_at(lf, 60, 5))), 0.95)
    person(ctx, C.draw_artur, 800, 1800, dict(face=dict(mouth=talk(lf, 2, 30), look=(-0.8, 0), blink=blink_at(lf, 70, 30))), 0.95)
    a = 1 if lf < 34 else max(0, 1 - (lf - 34)/10)
    ctx.push_group(); rrect(ctx, 400, 1190, 400, 110, 40); fill_stroke(ctx, '#ffffff', 6)
    poly(ctx, [(700, 1190), (740, 1190), (770, 1150)], '#ffffff', 5)
    text(ctx, '«2500, отвечаю!»', 600, 1258, 38, OUT); ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    if lf >= 34: text(ctx, '?', 600, 1320, 170, '#ff3b30')
def ms_r2_good(ctx, lf):         # you screenshot everything
    paint_bg(ctx, 'warehouse')
    person(ctx, C.draw_hero, 420, 1800, dict(phone=True, face=dict(mouth='X', brow=0.4, look=(0.5, -0.4), blink=blink_at(lf, 60, 9))), 0.95)
    for k, t0 in enumerate((10, 26, 42)):
        if t0 <= lf < t0 + 3: ctx.rectangle(0, 0, 2000, 3000); col(ctx, '#ffffff', 0.55); ctx.fill()
        if lf >= t0:
            t = min(1, (lf - t0)/14); x = 500 + (820 - 500)*ease(t, 'io'); y = 1150 + (1020 - 1150)*ease(t, 'io') - 80*math.sin(math.pi*t)
            ctx.save(); ctx.translate(x + k*18, y); ctx.rotate(0.2*(1-t)); rrect(ctx, -34, -56, 68, 112, 8); fill_stroke(ctx, '#ffffff', 4)
            for j in range(3): ctx.rectangle(-24, -40 + j*26, 48 - (j % 2)*14, 10); col(ctx, ['#2f7f62', '#7d8a9a', '#7d8a9a'][j]); ctx.fill()
            ctx.restore()
    poly(ctx, [(740, 1100), (790, 1100), (802, 1082), (930, 1082), (930, 1230), (740, 1230)], '#f2c230', 5)
    text(ctx, 'ДОКАЗ.', 835, 1190, 30, OUT)
def ms_r3_bad(ctx, lf):          # you stay silent and alone
    paint_bg(ctx, 'checkpoint')
    person(ctx, C.draw_hero, 520, 1800, dict(phone=False, drop=10, tilt=-12, face=dict(mouth='F', brow=-1.2, look=(0, 0.8), lid=0.4, blink=blink_at(lf, 50, 5))), 0.95)
    rrect(ctx, 590, 1040, 360, 130, 50); fill_stroke(ctx, '#ffffff', 6)
    for dx, dy, r in ((600, 1190, 18), (580, 1220, 11)): ellipse(ctx, dx, dy, r, r, '#ffffff', 5)
    text(ctx, '«разберусь', 770, 1094, 34, OUT); text(ctx, 'сам…»', 770, 1138, 34, OUT)
def ms_r3_good(ctx, lf):         # you call mum right away
    paint_bg(ctx, 'checkpoint')
    person(ctx, C.draw_hero, 400, 1800, dict(phone=True, tR=(40, -40), tilt=6, face=dict(mouth=talk(lf, 18, 60), brow=-0.3, look=(0.6, 0), blink=blink_at(lf, 60, 9))), 0.95)
    p = 1 + 0.06*math.sin(lf*0.4)
    rrect(ctx, 640, 960, 300, 250, 30); fill_stroke(ctx, '#1e2635', 5)
    ellipse(ctx, 790, 1050, 52*p, 52*p, '#2ec27e', 0, 0.25); ellipse(ctx, 790, 1050, 42, 42, '#ff9fb2', 5); text(ctx, 'М', 790, 1066, 44, OUT)
    text(ctx, 'Мама', 790, 1150, 40, '#ffffff'); text(ctx, 'на связи', 790, 1190, 26, '#9fe0b8')
    for k in range(3):
        ctx.arc(520, 1000, 40 + k*22, -0.9, 0.3); ctx.set_line_width(6); col(ctx, '#2ec27e', 0.7 - k*0.2); ctx.stroke()

RECT = (0, 935, 1080)   # world x, y and width shown in a card (waist-up framing)
RULES = {
    600: (1, 'office', '#ff6b8a', ('ОТДАТЬ ОРИГИНАЛ', RECT, ms_r1_bad, 32), ('ПОКАЗАТЬ ИЛИ СФОТКАТЬ', RECT, ms_r1_good, 26)),
    990: (2, 'warehouse', '#f2c230', ('ДОГОВОРИЛИСЬ НА СЛОВАХ', RECT, ms_r2_bad, 40), ('СКРИНЫ ВСЕГО', RECT, ms_r2_good, 58)),
    1330: (3, 'checkpoint', '#5fae8f', ('ТЕРПЕТЬ И МОЛЧАТЬ', RECT, ms_r3_bad, 24), ('СКАЗАТЬ ВЗРОСЛОМУ СРАЗУ', RECT, ms_r3_good, 30)),
}
for i, (s_, e_, fn) in enumerate(SHOTS):
    if s_ in RULES:
        num, loc, acc, bad, good = RULES[s_]
        SHOTS[i] = (s_, e_, (lambda t0, num, loc, acc, bad, good: (lambda c, f, lf: rule2(c, f, t0, num, loc, acc, bad, good)))(s_, num, loc, acc, bad, good))

if __name__ == '__main__':
    main()
