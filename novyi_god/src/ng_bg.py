"""«Как выжить в новогоднюю ночь» — локации 1080×1920: прихожая, гостиная (ёлка, ТВ), кухня (флешбэк), подъезд (за глазком).
Каждая функция f(t=0) возвращает (surface, ctx); t — секунды, для живых деталей (гирлянда, снег, ТВ-помехи)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
import cairo, numpy as np
from scene2 import OUT, hx, col, path, fill_stroke, poly, ellipse, rrect, setfont
from pilot_bg2 import text as _text, clock as _clock, specks
def text(ctx,*a,**k): ctx.new_path(); _text(ctx,*a,**k); ctx.new_path()
def clock(ctx,*a,**k): ctx.new_path(); _clock(ctx,*a,**k); ctx.new_path()
from svid_bg import glow, grad
from svid_bg2 import fairy_lights
from svid_bg3 import planks, crack, stain

W, H = 1080, 1920
def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)

def wallpaper(ctx, x0, y0, x1, y1, base, motif, seed, kind='damask'):
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); col(ctx, base); ctx.fill()
    for k, x in enumerate(range(int(x0), int(x1), 90)):
        ctx.rectangle(x, y0, 42, y1 - y0); col(ctx, motif, 0.12); ctx.fill()
        for y in range(int(y0) + (k % 2)*60, int(y1), 120):
            if kind == 'damask':
                ctx.save(); ctx.translate(x + 66, y); ctx.scale(1, 1.4)
                for a in range(4):
                    ctx.rotate(math.pi/2); ellipse(ctx, 0, -12, 6, 12, motif, 0, 0.35)
                ctx.restore()
            else:
                ellipse(ctx, x + 66, y, 5, 5, motif, 0, 0.4)
    specks(ctx, (x0, y0, x1, y1), 80, seed, '#000000', 0.04)

def snow_window(ctx, x, y, w, h, t, seed, night=True, city=True):
    """окно с ночным городом, падающим снегом и инеем по углам"""
    ctx.save(); rrect(ctx, x, y, w, h, 6); ctx.clip()
    ctx.rectangle(x, y, w, h); ctx.set_source(grad(ctx, 0, y, 0, y + h, [(0, '#0c1630'), (1, '#2a3a6a')])); ctx.fill()
    rnd = random.Random(seed)
    if city:
        bx = x
        while bx < x + w:
            bw = rnd.uniform(70, 140); bh = rnd.uniform(h*0.3, h*0.75)
            ctx.rectangle(bx, y + h - bh, bw, bh); col(ctx, '#141b30'); ctx.fill()
            for wy in range(int(y + h - bh + 16), int(y + h - 10), 28):
                for wx in range(int(bx + 10), int(bx + bw - 14), 22):
                    if rnd.random() < 0.45:
                        c = rnd.choice(['#ffd27a', '#ffb35a', '#9fd0ff', '#ff8a8a'])
                        blink = 1 if (rnd.random() < 0.85 or math.sin(t*3 + wx) > 0) else 0.2
                        ctx.rectangle(wx, wy, 12, 16); col(ctx, c, 0.8*blink); ctx.fill()
            bx += bw + rnd.uniform(4, 20)
    for k in range(70):                                          # снег
        sx = x + (rnd.uniform(0, w) + math.sin(t*0.8 + k)*14) % w
        sy = y + (rnd.uniform(0, h) + t*rnd.uniform(40, 90)) % h
        ellipse(ctx, sx, sy, rnd.uniform(2, 4.5), rnd.uniform(2, 4.5), '#ffffff', 0, 0.85)
    for cx, cy in ((x, y), (x + w, y), (x, y + h), (x + w, y + h)):   # иней
        glow(ctx, cx, cy, 120, '#e8f4ff', 0.55)
    ctx.restore()
    rrect(ctx, x, y, w, h, 6); ctx.set_line_width(22); col(ctx, '#f1ede3'); ctx.stroke()
    rrect(ctx, x, y, w, h, 6); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.move_to(x + w/2, y); ctx.line_to(x + w/2, y + h); ctx.move_to(x, y + h*0.38); ctx.line_to(x + w, y + h*0.38)
    ctx.set_line_width(14); col(ctx, '#f1ede3'); ctx.stroke_preserve(); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()

def tinsel(ctx, x0, y0, x1, y1, sag, c, t=0):
    for k in range(40):
        tt = k/39; xx = x0 + (x1 - x0)*tt; yy = y0 + (y1 - y0)*tt + math.sin(tt*math.pi)*sag
        for j in range(5):
            a = j*1.26 + t*0.5; ctx.move_to(xx, yy); ctx.line_to(xx + math.cos(a)*14, yy + math.sin(a)*14); ctx.set_line_width(3); col(ctx, c, 0.9); ctx.stroke()

# ============================================================ ПРИХОЖАЯ
DOOR = (300, 560, 480, 1060)        # x, y, w, h входной двери
def prihozhaya(t=0, lamp=1.0):
    s, ctx = canvas(); rnd = random.Random(21)
    wallpaper(ctx, 0, 0, W, 1520, '#3e6b5a', '#c9e0b0', 4)
    ctx.rectangle(0, 0, W, 90); col(ctx, '#e9e2d0'); ctx.fill(); ctx.rectangle(0, 86, W, 10); col(ctx, OUT); ctx.fill()
    # пол: линолеум «паркет» + дорожка
    ctx.rectangle(0, 1520, W, 400); col(ctx, '#9a6a42'); ctx.fill()
    for y in range(1530, 1920, 46):
        for x in range(-((y//46) % 2)*60, W, 120):
            ctx.rectangle(x, y, 118, 44); ctx.set_line_width(2); col(ctx, '#6e4a2c', 0.6); ctx.stroke()
    poly(ctx, [(330, 1520), (750, 1520), (900, 1920), (180, 1920)], '#8a2a2e', 6)
    for k in range(6):
        yy = 1540 + k*64; ctx.move_to(330 - (yy - 1520)*0.37 + 20, yy); ctx.line_to(750 + (yy - 1520)*0.37 - 20, yy); ctx.set_line_width(6); col(ctx, '#e3b23c', 0.6); ctx.stroke()
    ctx.rectangle(0, 1500, W, 24); fill_stroke(ctx, '#e9e2d0', 5)   # плинтус
    # дверь: обитая дерматином, «ромбы» с гвоздиками
    x, y, w, h = DOOR
    rrect(ctx, x - 30, y - 30, w + 60, h + 30, 6); fill_stroke(ctx, '#e9e2d0', 6)
    rrect(ctx, x, y, w, h, 8); fill_stroke(ctx, '#5a2a1e', 7)
    ctx.save(); rrect(ctx, x, y, w, h, 8); ctx.clip()
    ctx.set_source(grad(ctx, x, 0, x + w, 0, [(0, '#ffffff', 0.08), (0.6, '#000000', 0), (1, '#000000', 0.25)])); ctx.paint()
    for i in range(-4, 9):
        ctx.move_to(x + i*90, y); ctx.line_to(x + i*90 + h*0.6, y + h); ctx.move_to(x + w - i*90, y); ctx.line_to(x + w - i*90 - h*0.6, y + h)
    ctx.set_line_width(3); col(ctx, '#3a1a12'); ctx.stroke()
    for i in range(0, 6):
        for j in range(0, 12):
            ellipse(ctx, x + 40 + i*90 - (j % 2)*45, y + 40 + j*90, 6, 6, '#d9b45a', 2)
    ctx.restore()
    ex, ey = x + w/2, y + 300                                   # глазок
    ellipse(ctx, ex, ey, 20, 20, '#c9a043', 5); ellipse(ctx, ex, ey, 9, 9, '#1a1d26', 0)
    glow(ctx, ex, ey, 30, '#fff2c0', 0.25)
    hx_, hy_ = x + w - 70, y + 560                              # ручка, замок, цепочка
    rrect(ctx, hx_ - 18, hy_ - 60, 36, 140, 8); fill_stroke(ctx, '#c9a043', 5)
    rrect(ctx, hx_ - 76, hy_ - 14, 86, 26, 12); fill_stroke(ctx, '#e0c060', 5)
    ellipse(ctx, hx_, hy_ + 50, 7, 12, '#1a1d26', 0)
    rrect(ctx, hx_ - 8, y + 380, 30, 60, 6); fill_stroke(ctx, '#c9a043', 4)
    for k in range(7):
        ellipse(ctx, x + w + 4 - k*12, y + 410 + math.sin(k*0.7)*16 + k*6, 6, 4, '#c8ced6', 3)
    rrect(ctx, ex - 40, y + 150, 80, 40, 4); fill_stroke(ctx, '#c9a043', 4); text(ctx, '25', ex, y + 182, 30, OUT)
    # мишура над дверью и полоска света из-под двери
    tinsel(ctx, x - 40, y - 50, x + w + 40, y - 50, 40, '#d43b30', t)
    tinsel(ctx, x - 40, y - 60, x + w + 40, y - 60, 30, '#e3b23c', t + 1)
    glow(ctx, x + w/2, y + h + 4, 160, '#ffe6a0', 0.35)
    ctx.rectangle(x + 10, y + h - 6, w - 20, 8); col(ctx, '#ffe6a0', 0.7); ctx.fill()
    # слева: вешалка с куртками и шарфом, полка с шапками
    rrect(ctx, 20, 500, 240, 26, 6); fill_stroke(ctx, '#8a5a32', 5)
    for k, (cc, ln) in enumerate((('#2f63b8', 520), ('#c0322e', 440), ('#e3b23c', 380))):
        cx = 60 + k*80; ellipse(ctx, cx, 520, 10, 10, '#c9a043', 4)
        poly(ctx, [(cx - 40, 540), (cx + 40, 540), (cx + 56, 540 + ln), (cx - 56, 540 + ln)], cc, 6)
        ctx.move_to(cx, 540); ctx.line_to(cx, 540 + ln - 20); ctx.set_line_width(4); col(ctx, OUT, 0.5); ctx.stroke()
    for k in range(6):                                          # шарф в полоску
        ctx.rectangle(200, 560 + k*40, 34, 40); col(ctx, '#f4f1ea' if k % 2 else '#3f8f4f'); ctx.fill()
    ctx.rectangle(200, 560, 34, 240); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 90, 470, 54, 36, '#c0322e', 5); ellipse(ctx, 90, 436, 16, 16, '#f4f1ea', 4)      # шапка-помпон
    # обувь под вешалкой
    for k, cc in enumerate(('#2a1a14', '#6b2b3a', '#f4f1ea', '#d43b30')):
        ctx.save(); ctx.translate(50 + k*62, 1540 + (k % 2)*14); ellipse(ctx, 0, 0, 30, 14, cc, 5); ctx.restore()
    # справа: зеркало, настенные часы, выключатель, тумба с телефоном-проводным и ключницей
    rrect(ctx, 830, 380, 200, 300, 90); fill_stroke(ctx, '#c9a043', 8)
    rrect(ctx, 846, 396, 168, 268, 80); ctx.set_source(grad(ctx, 846, 396, 1014, 664, [(0, '#c8d8e8'), (1, '#6a7a94')])); ctx.fill()
    ctx.move_to(880, 440); ctx.line_to(940, 400); ctx.move_to(890, 500); ctx.line_to(990, 430); ctx.set_line_width(6); col(ctx, '#ffffff', 0.4); ctx.stroke()
    rrect(ctx, 800, 1150, 260, 360, 8); fill_stroke(ctx, '#8a5a32', 6)
    for k in range(2): rrect(ctx, 816, 1170 + k*170, 228, 150, 6); fill_stroke(ctx, '#9a6a42', 4); ellipse(ctx, 930, 1245 + k*170, 10, 8, '#c9a043', 3)
    rrect(ctx, 840, 1090, 140, 70, 14); fill_stroke(ctx, '#c0322e', 5)              # телефон
    rrect(ctx, 830, 1060, 160, 30, 14); fill_stroke(ctx, '#a02824', 5)
    rrect(ctx, 870, 1100, 80, 50, 6); fill_stroke(ctx, '#f4f1ea', 3)
    ctx.move_to(990, 1080); ctx.curve_to(1040, 1120, 1000, 1150, 1050, 1180); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 840, 760, 160, 100, 8); fill_stroke(ctx, '#8a5a32', 5)                # ключница
    text(ctx, 'КЛЮЧИ', 920, 790, 20, '#f4f1ea')
    for k in range(4):
        hx0 = 864 + k*36; ctx.new_path(); ctx.arc(hx0, 812, 6, math.pi, 2*math.pi); ctx.set_line_width(5); col(ctx, '#c9a043'); ctx.stroke()
        if k != 2:                                                   # 3-й крючок пустой — родители уехали
            ctx.new_path(); ctx.arc(hx0, 826, 9, 0, 2*math.pi); ctx.set_line_width(4); col(ctx, '#c8ced6'); ctx.stroke()
            poly(ctx, [(hx0 - 4, 834), (hx0 + 4, 834), (hx0 + 4, 870), (hx0 + 10, 870), (hx0 + 10, 878), (hx0 - 4, 878)], ['#d9d2b8', '#c9a043', '#c8ced6', '#d9d2b8'][k], 3)
    ctx.new_path(); ctx.arc(936, 826, 10, 0, 2*math.pi); ctx.set_line_width(3); col(ctx, '#d43b30', 0.0); ctx.stroke()
    rrect(ctx, 780, 900, 40, 64, 6); fill_stroke(ctx, '#f4f1ea', 4); rrect(ctx, 790, 914, 20, 22, 4); fill_stroke(ctx, '#e9e2d0', 3)
    # потолочная лампа-плафон (свет)
    sw = math.sin(t*1.3)*0.04
    ctx.save(); ctx.translate(540, 96); ctx.rotate(sw)
    ctx.move_to(0, 0); ctx.line_to(0, 90); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    poly(ctx, [(-70, 150), (70, 150), (36, 90), (-36, 90)], '#f2c84b', 5)
    ctx.restore()
    glow(ctx, 540 + sw*150, 170, 520, '#ffe6a0', 0.22*lamp)
    # календарь
    ctx.rectangle(150, 1000, 130, 160); fill_stroke(ctx, '#fbf7ea', 4); ctx.rectangle(150, 1000, 130, 40); fill_stroke(ctx, '#c0322e', 4)
    text(ctx, 'ДЕКАБРЬ', 215, 1028, 20, '#ffffff'); text(ctx, '31', 215, 1120, 66, '#2a2a2a')
    ctx.new_path(); ctx.save(); ctx.translate(215, 1098); ctx.rotate(-0.15); ctx.scale(1.25, 1)
    ctx.arc(0, 0, 44, 0.3, 2*math.pi + 0.6); ctx.restore(); ctx.set_line_width(6); col(ctx, '#e01e1e'); ctx.stroke()
    # записка мамы на двери
    ctx.new_path(); ctx.save(); ctx.translate(DOOR[0] + DOOR[2]/2 - 20, DOOR[1] + 460); ctx.rotate(-0.06)
    ctx.rectangle(-130, -70, 260, 140); fill_stroke(ctx, '#fbf7ea', 4)
    ctx.rectangle(-30, -82, 60, 22); col(ctx, '#d9d2b8', 0.9); ctx.fill()
    ctx.save(); ctx.scale(1, 1.15); text(ctx, 'НИКОМУ', 0, -18, 36, '#e01e1e'); text(ctx, 'НЕ ОТКРЫВАТЬ!', 0, 24, 27, '#e01e1e'); ctx.restore()
    ctx.new_path(); ctx.move_to(-100, 56); ctx.curve_to(-40, 64, 40, 50, 100, 58); ctx.set_line_width(5); col(ctx, '#e01e1e'); ctx.stroke()
    text(ctx, 'мама ♥', 80, 62, 16, '#2a2a2a'); ctx.restore()
    # гирлянда по краю стены (под потолком и по правому краю); цвета меняются каждые 0,5 с
    ph = int(t*2)
    pal = ['#ff4a4a', '#ffd166', '#6bd3ff', '#9cff8a']
    for k in range(18):
        xx = 30 + k*58; yy = 112 + math.sin(k*1.1)*12; c = pal[(k + ph) % 4]
        if k: ctx.new_path(); ctx.move_to(xx - 58, 112 + math.sin((k-1)*1.1)*12); ctx.line_to(xx, yy); ctx.set_line_width(2.5); col(ctx, '#1a1d24'); ctx.stroke()
        glow(ctx, xx, yy + 8, 34, c, 0.55); ellipse(ctx, xx, yy + 8, 6, 9, c, 2)
    for k in range(12):
        yy = 150 + k*110; xx = 1060 + math.sin(k*1.3)*8; c = pal[(k + ph + 2) % 4]
        glow(ctx, xx, yy, 34, c, 0.5); ellipse(ctx, xx, yy, 6, 9, c, 2)
    # коврик у двери, тапочки, детские валенки
    rrect(ctx, 380, 1580, 320, 90, 12); fill_stroke(ctx, '#4a3a2a', 5)
    for k in range(7): ctx.new_path(); ctx.move_to(396 + k*44, 1590); ctx.line_to(396 + k*44, 1660); ctx.set_line_width(4); col(ctx, '#6a5a42'); ctx.stroke()
    text(ctx, 'WELCOME', 540, 1640, 26, '#8a7a5a')
    for k, (vx, c) in enumerate(((720, '#6a6a72'), (790, '#6a6a72'))):          # валенки
        ctx.new_path(); ctx.move_to(vx, 1640); ctx.line_to(vx, 1530); ctx.line_to(vx + 50, 1530); ctx.line_to(vx + 50, 1610); ctx.curve_to(vx + 90, 1610, vx + 96, 1640, vx + 90, 1650); ctx.line_to(vx, 1650); ctx.close_path(); fill_stroke(ctx, c, 6)
        ctx.new_path(); ctx.rectangle(vx, 1530, 50, 18); fill_stroke(ctx, '#d43b30', 4)
    for k, (sx_, c) in enumerate(((240, '#e8a0b8'), (300, '#e8a0b8'))):         # тапочки
        ctx.new_path(); ellipse(ctx, sx_, 1700, 32, 18, c, 5); ellipse(ctx, sx_ + 6, 1690, 14, 8, '#ffffff', 0, 0.8)
    return s, ctx

# ============================================================ ГОСТИНАЯ (ёлка, ТВ)
def gostinaya(t=0, tv='news'):
    """tv: 'news' — эфир, 'alert' — ЭКСТРЕННО, 'noise' — помехи, 'off' — погас"""
    s, ctx = canvas(); rnd = random.Random(33)
    wallpaper(ctx, 0, 0, W, 1460, '#7a3a3e', '#f0c89a', 9, 'dots')
    # ковёр на стене
    rrect(ctx, 80, 240, 560, 760, 8); fill_stroke(ctx, '#8a1f26', 6)
    rrect(ctx, 110, 270, 500, 700, 6); fill_stroke(ctx, '#c0322e', 4)
    for k in range(5):
        cy = 330 + k*150; ctx.save(); ctx.translate(360, cy); ctx.rotate(math.pi/4)
        ctx.rectangle(-60, -60, 120, 120); fill_stroke(ctx, ['#1f4f9a', '#e3b23c', '#2f7a4f', '#e3b23c', '#1f4f9a'][k], 4)
        ctx.rectangle(-30, -30, 60, 60); fill_stroke(ctx, '#f4f1ea', 3); ctx.restore()
    for sx in (150, 570):
        for k in range(5): ellipse(ctx, sx, 340 + k*150, 18, 18, '#e3b23c', 3)
    # окно справа
    snow_window(ctx, 700, 200, 340, 520, t, 7)
    for k in range(2):                                          # шторы
        xx = 670 if k == 0 else 1020
        ctx.rectangle(xx, 170, 60, 640); col(ctx, '#d4a04a'); ctx.fill()
        for j in range(4): ctx.move_to(xx + 10 + j*14, 170); ctx.line_to(xx + 8 + j*14, 810); ctx.set_line_width(3); col(ctx, '#a8782e'); ctx.stroke()
        ctx.rectangle(xx, 170, 60, 640); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.rectangle(640, 150, 440, 24); fill_stroke(ctx, '#8a5a32', 4)
    fairy_lights(ctx, 680, 190, 1060, 190, 60, 10, t)
    # пол + палас
    ctx.rectangle(0, 1460, W, 460); col(ctx, '#a06a40'); ctx.fill(); planks(ctx, 1460, 1920, '#7a4a2a', rnd, 6)
    ctx.save(); ctx.translate(540, 1720); ctx.scale(1, 0.32); ellipse(ctx, 0, 0, 520, 520, '#2f5d8a', 6)
    for r in (420, 320): ellipse(ctx, 0, 0, r, r, '#f4f1ea' if r == 420 else '#e3b23c', 0, 0.5)
    ctx.restore()
    ctx.rectangle(0, 1446, W, 20); fill_stroke(ctx, '#e9e2d0', 4)
    # ТВ на тумбе (слева-центр)
    rrect(ctx, 60, 1080, 440, 380, 10); fill_stroke(ctx, '#6a3e22', 6)
    for k in range(2): rrect(ctx, 80 + k*210, 1230, 190, 200, 6); fill_stroke(ctx, '#7a4a2a', 4)
    rrect(ctx, 90, 800, 380, 290, 18); fill_stroke(ctx, '#22252e', 7)
    sx, sy, sw_, sh_ = 112, 822, 336, 240
    ctx.save(); rrect(ctx, sx, sy, sw_, sh_, 12); ctx.clip()
    if tv == 'off':
        ctx.rectangle(sx, sy, sw_, sh_); col(ctx, '#0e1016'); ctx.fill(); ellipse(ctx, sx + sw_/2, sy + sh_/2, 8, 3, '#ffffff', 0, 0.8)
    else:
        ctx.rectangle(sx, sy, sw_, sh_); col(ctx, '#1f3f7a' if tv != 'noise' else '#555'); ctx.fill()
        if tv in ('news', 'alert'):
            rrect(ctx, sx + 120, sy + 40, 100, 140, 30); fill_stroke(ctx, '#2a2d36', 4)    # силуэт диктора
            ellipse(ctx, sx + 170, sy + 40, 34, 40, '#d9b494', 4)
            ctx.rectangle(sx, sy + 170, sw_, 70); col(ctx, '#0e1530'); ctx.fill()
        if tv == 'alert':
            ctx.rectangle(sx, sy + 150, sw_, 54); col(ctx, '#d42020'); ctx.fill()
            text(ctx, 'ЭКСТРЕННО', sx + sw_/2, sy + 190, 38, '#ffffff')
            tick = 'НЕ ОТКРЫВАЙТЕ ДВЕРЬ · НЕ ОТКРЫВАЙТЕ ДВЕРЬ · '
            setfont(ctx, 22); ctx.move_to(sx - (t*120 % 500), sy + 232); col(ctx, '#ffe066'); ctx.show_text(tick*2)
        r2 = random.Random(int(t*30))
        for k in range(160 if tv == 'noise' else 50):
            ctx.rectangle(sx + r2.uniform(0, sw_), sy + r2.uniform(0, sh_), r2.uniform(2, 14), 2); col(ctx, '#ffffff', r2.uniform(0.1, 0.5)); ctx.fill()
        for k in range(0, sh_, 4): ctx.rectangle(sx, sy + k, sw_, 1.5); col(ctx, '#000000', 0.18); ctx.fill()
    ctx.restore()
    glow(ctx, 280, 940, 360, '#d42020' if tv == 'alert' else '#6bb8ff', 0.0 if tv == 'off' else 0.18)
    for sx2 in (-1, 1): ctx.move_to(280, 800); ctx.line_to(280 + sx2*90, 690); ctx.set_line_width(5); col(ctx, '#9aa3aa'); ctx.stroke()
    # ёлка справа, гирлянда мигает, подарки
    tx, ty = 830, 1460
    ctx.rectangle(tx - 70, ty - 60, 140, 60); fill_stroke(ctx, '#c0322e', 5)
    for k, (wd, yy) in enumerate(((330, 1400), (270, 1240), (210, 1090), (150, 950))):
        poly(ctx, [(tx - wd, yy), (tx + wd, yy), (tx + 30, yy - 220), (tx - 30, yy - 220)] if k < 3 else [(tx - wd, yy), (tx + wd, yy), (tx, yy - 200)], ['#1f6a3a', '#24783f', '#2a8646', '#30924d'][k], 6)
        for j in range(8):
            xx = tx - wd + 30 + j*(2*wd - 60)/7; ctx.move_to(xx, yy - 2); ctx.line_to(xx + 14, yy - 30); ctx.set_line_width(3); col(ctx, '#174f2a'); ctx.stroke()
    star = [(tx + math.cos(a)*(46 if k % 2 == 0 else 20), 740 + math.sin(a)*(46 if k % 2 == 0 else 20)) for k, a in enumerate([-math.pi/2 + j*math.pi/5 for j in range(10)])]
    glow(ctx, tx, 740, 120, '#ffd166', 0.5); poly(ctx, star, '#ffd166', 5)
    for k, (a, b, yy) in enumerate(((-140, 140, 860), (-220, 220, 1030), (-280, 280, 1190), (-320, 300, 1340))):
        ph = 0.5 + 0.5*math.sin(t*4 + k*1.7)
        fairy_lights(ctx, tx + a, yy, tx + b, yy + 30, 40, 7 + k*2, t)
        glow(ctx, tx, yy + 20, 200, ['#ff6b6b', '#ffd166', '#6bd3ff', '#9cff8a'][k], 0.12*ph)
    for k, (bx, by, c) in enumerate(((-180, 1050, '#e3b23c'), (120, 1000, '#c0322e'), (-60, 1180, '#6bb8ff'), (200, 1170, '#e3b23c'), (-230, 1320, '#c0322e'), (60, 1330, '#f4f1ea'))):
        ellipse(ctx, tx + bx, by, 24, 24, c, 5); ellipse(ctx, tx + bx - 8, by - 8, 7, 5, '#ffffff', 0, 0.7)
    ctx.new_path(); ctx.save(); ctx.translate(tx, 1440); ctx.scale(1, 0.25); ellipse(ctx, 0, 0, 220, 220, '#f4f1ea', 4); ctx.restore()   # пустая подставка-снег: подарков нет
    for bx, bw, bh, c, rc in ():
        ctx.rectangle(bx, 1460 - bh, bw, bh); fill_stroke(ctx, c, 5)
        ctx.rectangle(bx + bw/2 - 9, 1460 - bh, 18, bh); col(ctx, rc); ctx.fill(); ctx.rectangle(bx, 1460 - bh/2 - 9, bw, 18); ctx.fill()
        ellipse(ctx, bx + bw/2 - 18, 1460 - bh - 10, 18, 12, rc, 4); ellipse(ctx, bx + bw/2 + 18, 1460 - bh - 10, 18, 12, rc, 4)
    # диван на переднем плане (спинка внизу кадра)
    rrect(ctx, -40, 1560, 760, 420, 60); fill_stroke(ctx, '#5a7a3a', 7)
    for k in range(3): rrect(ctx, 0 + k*230, 1600, 220, 200, 40); fill_stroke(ctx, '#6a8a46', 5)
    rrect(ctx, 520, 1590, 160, 120, 30); fill_stroke(ctx, '#e3b23c', 5)           # подушка
    for k in range(5): ctx.move_to(540 + k*28, 1600); ctx.line_to(540 + k*28, 1700); ctx.set_line_width(3); col(ctx, '#c0322e'); ctx.stroke()
    # плед на диване (клетка)
    ctx.new_path(); poly(ctx, [(20, 1580), (300, 1570), (340, 1920), (40, 1920)], '#3a6aa8', 5)
    ctx.save(); path(ctx, [(20, 1580), (300, 1570), (340, 1920), (40, 1920)]); ctx.clip()
    for k in range(8):
        ctx.new_path(); ctx.rectangle(20 + k*44, 1560, 14, 400); col(ctx, '#f4f1ea', 0.5); ctx.fill()
        ctx.rectangle(0, 1590 + k*44, 400, 14); col(ctx, '#c0322e', 0.5); ctx.fill()
    ctx.restore()
    # столик с миской мандаринов
    ctx.new_path(); rrect(ctx, 740, 1620, 300, 30, 8); fill_stroke(ctx, '#7a4a2a', 5)
    for lx in (770, 1000): ctx.new_path(); ctx.rectangle(lx, 1650, 20, 200); fill_stroke(ctx, '#6a3e22', 4)
    ctx.new_path(); ctx.move_to(800, 1600); ctx.curve_to(810, 1640, 970, 1640, 980, 1600); ctx.close_path(); fill_stroke(ctx, '#f4f1ea', 5)
    for k, (dx, dy) in enumerate(((830, 1588), (870, 1580), (910, 1584), (950, 1590), (850, 1560), (895, 1556), (935, 1562))):
        ellipse(ctx, dx, dy, 22, 20, '#f28c28', 4); ellipse(ctx, dx - 6, dy - 8, 5, 3, '#ffd2a0', 0)
    ellipse(ctx, 895, 1538, 10, 5, '#3f8f4f', 3)
    # семейное фото на стене
    ctx.new_path(); ctx.save(); ctx.translate(470, 640); ctx.rotate(0.04)
    rrect(ctx, -110, -90, 220, 180, 6); fill_stroke(ctx, '#c9a043', 7); ctx.rectangle(-94, -74, 188, 148); col(ctx, '#a8d0e8'); ctx.fill()
    ctx.rectangle(-94, 30, 188, 44); col(ctx, '#6aa860'); ctx.fill()
    for (px, py, r, c, hc) in ((-56, -4, 20, '#7a4e32', '#e0b870'), (-14, -10, 22, '#2f5d4a', '#e8a33a'), (26, 12, 16, '#c0322e', '#4a2c1a'), (58, 22, 12, '#f7c9d6', '#c98a4a')):
        ctx.rectangle(px - r*0.8, py + r*0.8, r*1.6, 74 - py - r*0.8); col(ctx, c); ctx.fill()
        ellipse(ctx, px, py, r*0.75, r*0.85, '#f1c9a5', 2.5); ellipse(ctx, px, py - r*0.55, r*0.8, r*0.4, hc, 0)
    ctx.restore()
    clock(ctx, 400, 140, 60, 11, int(4 + t/60) % 60)
    return s, ctx

# ============================================================ КУХНЯ (флешбэк, «час назад»)
def kuhnya(t=0):
    s, ctx = canvas(); rnd = random.Random(44)
    ctx.rectangle(0, 0, W, 1500); col(ctx, '#f2e2b8'); ctx.fill()
    for y in range(700, 1100, 60):                               # фартук-плитка
        for x in range(0, W, 60):
            ctx.rectangle(x, y, 58, 58); col(ctx, '#d9ecef' if (x//60 + y//60) % 2 else '#f4f1ea'); ctx.fill()
    ctx.rectangle(0, 700, W, 400); ctx.set_line_width(3); col(ctx, '#9ab8c0'); ctx.stroke()
    # верхние шкафы
    for k in range(4):
        rrect(ctx, 20 + k*190, 140, 180, 420, 8); fill_stroke(ctx, '#e8a35a', 6)
        rrect(ctx, 40 + k*190, 160, 140, 380, 6); fill_stroke(ctx, '#f0b874', 3); rrect(ctx, 150 + k*190, 480, 14, 40, 5); fill_stroke(ctx, '#c8ced6', 3)
    # окно со снегом и сумерками
    snow_window(ctx, 790, 160, 260, 420, t, 12)
    poly(ctx, [(780, 150), (1060, 150), (1060, 240), (780, 240)], '#c0322e', 5)
    for k in range(7): ellipse(ctx, 800 + k*40, 240, 20, 12, '#c0322e', 4)
    # холодильник с магнитами и рисунком Кати
    rrect(ctx, 820, 640, 240, 860, 30); fill_stroke(ctx, '#f4f6f8', 7)
    ctx.move_to(820, 960); ctx.line_to(1060, 960); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 840, 700, 14, 200, 6); fill_stroke(ctx, '#c8ced6', 3)
    ctx.save(); ctx.translate(950, 780); ctx.rotate(0.06); ctx.rectangle(-70, -60, 140, 120); fill_stroke(ctx, '#ffffff', 3)
    poly(ctx, [(-50, 50), (10, 50), (-8, -6), (-32, -6)], '#e01e1e', 3); ellipse(ctx, -20, -20, 16, 16, '#f3cfb0', 3)
    poly(ctx, [(-34, -30), (-6, -30), (-20, -56)], '#e01e1e', 3); ellipse(ctx, -20, 0, 14, 14, '#ffffff', 2)
    text(ctx, 'ДЕД', 38, -10, 18, '#2f63b8'); text(ctx, 'МОРОЗ', 38, 14, 16, '#2f63b8'); ctx.restore()
    ctx.new_path(); ctx.save(); ctx.translate(940, 1150); ctx.rotate(-0.05); ctx.rectangle(-100, -120, 200, 240); fill_stroke(ctx, '#fff8d8', 3)
    text(ctx, 'КУПИТЬ:', 0, -78, 28, '#2a2a2a')
    for i, ln in enumerate(('подарок Кате', 'торт', 'шампанское')):
        text(ctx, '• ' + ln, 0, -30 + i*44, 22, '#2f63b8')
        if i: ctx.new_path(); ctx.move_to(-60, -38 + i*44); ctx.line_to(60, -38 + i*44); ctx.set_line_width(3); col(ctx, '#2a2a2a', 0.7); ctx.stroke()
    ellipse(ctx, 0, -126, 14, 14, '#e8404a', 4); ctx.restore()
    # столешница + плита с кастрюлей (пар)
    ctx.rectangle(0, 1100, 800, 40); fill_stroke(ctx, '#8a5a32', 5)
    ctx.rectangle(0, 1140, 800, 360); col(ctx, '#e8a35a'); ctx.fill()
    for k in range(4): rrect(ctx, 16 + k*196, 1160, 180, 320, 6); fill_stroke(ctx, '#f0b874', 4)
    rrect(ctx, 420, 980, 200, 130, 14); fill_stroke(ctx, '#d0d4da', 5); rrect(ctx, 400, 970, 240, 24, 10); fill_stroke(ctx, '#b0b6be', 4)
    for k in range(3):
        ph = (t*0.6 + k/3) % 1
        ctx.move_to(470 + k*50, 960 - ph*200); ctx.curve_to(450 + k*50, 900 - ph*200, 490 + k*50, 860 - ph*200, 470 + k*50, 820 - ph*200)
        ctx.set_line_width(14); col(ctx, '#ffffff', 0.35*(1 - ph)); ctx.stroke()
    # пол-плитка
    ctx.rectangle(0, 1500, W, 420); col(ctx, '#c9b48a'); ctx.fill()
    for y in range(1500, 1920, 80):
        for x in range(-(y//80 % 2)*40, W, 80): ctx.rectangle(x, y, 80, 80); ctx.set_line_width(3); col(ctx, '#a08a62'); ctx.stroke()
    # стол с салатами на переднем плане
    ellipse(ctx, 380, 1700, 420, 120, '#f4f1ea', 6)
    for k in range(9): ctx.move_to(0 + k*90, 1600); ctx.line_to(20 + k*90, 1820); ctx.set_line_width(3); col(ctx, '#c0322e', 0.4); ctx.stroke()
    for bx, c in ((220, '#f2e2a0'), (420, '#c0322e'), (600, '#8a3a52')):
        ellipse(ctx, bx, 1680, 80, 30, '#ffffff', 5); ellipse(ctx, bx, 1668, 66, 22, c, 3)
        for j in range(6): ellipse(ctx, bx - 40 + j*16, 1664 + (j % 2)*6, 5, 4, '#3f8f4f' if c != '#c0322e' else '#f4f1ea', 0)
    rrect(ctx, 310, 1560, 50, 120, 10); fill_stroke(ctx, '#3f8f4f', 5); rrect(ctx, 322, 1520, 26, 44, 4); fill_stroke(ctx, '#e3b23c', 4)   # шампанское
    # календарь, часы, мандарины
    ctx.rectangle(60, 600, 120, 90); fill_stroke(ctx, '#fbf7ea', 3); text(ctx, '31 ДЕК', 120, 656, 22, '#c0322e')
    clock(ctx, 690, 300, 56, 10, 4)
    for k in range(5): ellipse(ctx, 120 + k*34, 1080 - (k % 2)*20, 22, 20, '#f28c28', 4)
    glow(ctx, 540, 400, 700, '#ffd9a0', 0.2)
    return s, ctx

# ============================================================ ПОДЪЕЗД (за дверью; вид в глазок)
def podezd(t=0, flicker=True):
    s, ctx = canvas(); rnd = random.Random(55)
    ctx.rectangle(0, 0, W, 1000); col(ctx, '#3f6f63'); ctx.fill()                  # крашеная стена
    ctx.rectangle(0, 1000, W, 920); col(ctx, '#2e5a50'); ctx.fill()
    ctx.rectangle(0, 990, W, 14); col(ctx, '#1d3a33'); ctx.fill()
    specks(ctx, (0, 0, W, 1920), 160, 3, '#000000', 0.08)
    for k in range(6): crack(ctx, rnd.uniform(0, W), rnd.uniform(100, 900), 8, rnd, '#000000', 0.25)
    stain(ctx, 200, 300, 120, rnd, '#5a4a30', 0.08)
    # надписи на стене, почтовые ящики, щиток
    ctx.save(); ctx.translate(800, 380); ctx.rotate(-0.08); setfont(ctx, 54); ctx.move_to(0, 0); col(ctx, '#e8e0c8', 0.5); ctx.show_text('С НГ!'); ctx.restore()
    for i in range(4):
        for j in range(3):
            rrect(ctx, 60 + i*110, 1060 + j*110, 100, 100, 4); fill_stroke(ctx, '#5a6a78', 4)
            ctx.rectangle(80 + i*110, 1080 + j*110, 60, 10); col(ctx, '#1d1b22'); ctx.fill(); text(ctx, str(20 + i + j*4), 110 + i*110, 1140 + j*110, 22, '#e8e0c8')
    rrect(ctx, 760, 1040, 260, 340, 6); fill_stroke(ctx, '#7a8a96', 5)
    text(ctx, '⚡', 890, 1240, 90, '#e3b23c')
    # двери соседей, лестница вниз, перила
    rrect(ctx, 520, 380, 220, 620, 6); fill_stroke(ctx, '#6a4a32', 6); ellipse(ctx, 700, 700, 12, 12, '#c9a043', 4); text(ctx, '26', 630, 460, 30, '#e8e0c8')
    for k in range(9):
        y0 = 1420 + k*56; ctx.rectangle(0, y0, W - k*40, 56); fill_stroke(ctx, '#7a7068' if k % 2 else '#6a6058', 4)
    ctx.move_to(W - 60, 1300); ctx.line_to(600, 1920); ctx.set_line_width(18); col(ctx, '#3a2a20'); ctx.stroke()
    for k in range(8): ctx.move_to(W - 60 - k*60, 1300 + k*86); ctx.line_to(W - 60 - k*60, 1420 + k*86); ctx.set_line_width(6); col(ctx, '#1d1b22'); ctx.stroke()
    # окно подъезда с метелью
    snow_window(ctx, 120, 200, 300, 380, t*1.6, 3, city=False)
    # мигающая лампа на проводе
    on = 1.0 if not flicker else (0.25 if (math.sin(t*23) > 0.85 or 1.6 < (t % 4) < 1.75) else 1.0)
    ctx.move_to(540, 0); ctx.line_to(540, 150); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 540, 170, 26, 30, '#fff2c0' if on > 0.5 else '#6a6050', 4)
    glow(ctx, 540, 170, 700, '#ffe6a0', 0.3*on)
    if on < 0.5:
        ctx.rectangle(0, 0, W, H); col(ctx, '#000000', 0.45); ctx.fill()
    # следы мокрого снега на полу к двери 25
    for k in range(6): ellipse(ctx, 300 + k*70, 1900 - k*90, 22, 12, '#d0e4f0', 0, 0.35)
    return s, ctx

def glazok(src_surface, cx=540, cy=900, r=480):
    """рыбий глаз: искажаем кадр сферой, тёмная латунная рамка вокруг"""
    import numpy as np
    buf = np.ndarray((H, W, 4), np.uint8, src_surface.get_data(), strides=(src_surface.get_stride(), 4, 1)).copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx)/r, (yy - cy)/r; d = np.sqrt(dx*dx + dy*dy)
    k = np.where(d < 1, np.sin(d*math.pi/2)/np.maximum(d, 1e-4)*0.75, 1)
    sx = np.clip(cx + dx*k*r*1.25, 0, W - 1).astype(np.int32); sy = np.clip(cy + dy*k*r*1.25, 0, H - 1).astype(np.int32)
    out = buf[sy, sx]; out[d >= 1] = 0
    s = cairo.ImageSurface.create_for_data(memoryview(out.copy()), cairo.FORMAT_RGB24, W, H)
    s2, ctx = canvas(); ctx.set_source_surface(s); ctx.paint()
    g = cairo.RadialGradient(cx, cy, r*0.55, cx, cy, r); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
    ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.set_source(g); ctx.fill()
    ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.set_line_width(26); col(ctx, '#6a5426'); ctx.stroke()
    ctx.arc(cx - r*0.3, cy - r*0.35, r*0.25, 3.6, 4.6); ctx.set_line_width(18); col(ctx, '#ffffff', 0.25); ctx.stroke()
    return s2, ctx


def timer(ctx, hhmm='23:04', x=780, y=260, on=1.0):
    ctx.new_path(); rrect(ctx, x, y, 260, 110, 22); col(ctx, '#0c0d12', 0.92); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, '#3a1a1a'); ctx.stroke()
    setfont(ctx, 84); tw = ctx.text_extents('88:88').x_advance
    ctx.move_to(x + 130 - tw/2, y + 86); ctx.text_path('88:88'); col(ctx, '#ff2a2a', 0.08); ctx.fill()
    ctx.move_to(x + 130 - tw/2, y + 86); ctx.text_path(hhmm); col(ctx, '#ff2a2a', on); ctx.fill()
    glow(ctx, x + 130, y + 55, 180, '#ff2a2a', 0.18*on)

def look(src, t=0, lights=(), seed=1):
    """фон на ~17% темнее и тусклее; световые пятна (screen); пылинки 20–30 шт, 20%; виньетка 0→45%"""
    s, ctx = canvas(); ctx.set_source_surface(src); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); col(ctx, '#7a7a7a', 0.2); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER); col(ctx, '#000000', 0.17); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    for (x, y, r, c) in lights: glow(ctx, x, y, r, c, 0.35)
    ctx.set_operator(cairo.OPERATOR_OVER)
    rnd = random.Random(seed)
    for k in range(26):
        x = (rnd.uniform(0, W) + math.sin(t*0.5 + k)*30) % W; y = (rnd.uniform(0, H) + t*rnd.uniform(10, 30)) % H
        ellipse(ctx, x, y, rnd.uniform(2, 5), rnd.uniform(2, 5), '#ffffff', 0, 0.2)
    g = cairo.RadialGradient(W/2, H/2, H*0.28, W/2, H/2, H*0.62); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    return s, ctx

def safe_zones(ctx):
    for r in ((0, 0, W, 200), (0, H - 380, W, 380), (W - 140, 200, 140, H - 580)):
        ctx.new_path(); ctx.rectangle(*r); col(ctx, '#ff00ff', 0.10); ctx.fill()

# ============================================================ лист с фонами
def sheet(out):
    import ng_chars as C
    from scene3 import contact_shadow
    items = []
    s, c = look(prihozhaya(0.5)[0], 0.5, ((540, 200, 520, '#ffe6a0'), (540, 1620, 300, '#ffe6a0'))); timer(c, '23:04'); items.append((s, 'ПРИХОЖАЯ · записка, ключи, таймер'))
    s, c = look(gostinaya(0.5, 'alert')[0], 0.5, ((280, 940, 420, '#ff3030'), (830, 1100, 420, '#ffd166'))); items.append((s, 'ГОСТИНАЯ · ёлка, ТВ, фото, мандарины'))
    k0, _ = kuhnya(0.5); s, c = look(k0, 0.5, ((540, 400, 600, '#ffd9a0'),)); c.set_operator(cairo.OPERATOR_HSL_COLOR); col(c, '#a07a4a', 0.55); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    rrect(c, 340, 230, 400, 90, 20); col(c, '#000000', 0.6); c.fill(); text(c, 'ЧАС НАЗАД', 540, 292, 56, '#ffffff'); items.append((s, 'КУХНЯ · флешбэк, сепия, список'))
    s, c = podezd(0.2); s, c = look(s, 0.2, ((540, 170, 600, '#ffe6a0'),)); c.save(); c.translate(560, 2180); c.scale(1.25, 1.25); C.draw_ded(c, 0, 0, {'bag': True}); c.restore()
    s, c = glazok(s, 540, 900, 520); items.append((s, 'ПОДЪЕЗД В ГЛАЗОК · Дед за дверью'))
    sc = 0.45; Wd = int(W*sc*4 + 50*5); Hd = int(H*sc + 160)
    big = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(big)
    ctx.rectangle(0, 0, Wd, Hd); col(ctx, '#12141c'); ctx.fill()
    for i, (s, name) in enumerate(items):
        x = 50 + i*(W*sc + 50)
        ctx.save(); ctx.translate(x, 60); ctx.scale(sc, sc); ctx.set_source_surface(s); ctx.paint(); ctx.restore()
        text(ctx, name, x + W*sc/2, 60 + H*sc + 60, 26, '#ffffff')
    big.write_to_png(out)
    for s, name in items: pass

if __name__ == '__main__':
    os.makedirs('fony', exist_ok=True)
    for name, fn in (('prihozhaya', lambda: prihozhaya(0.5)), ('gostinaya', lambda: gostinaya(0.5, 'alert')), ('kuhnya', lambda: kuhnya(0.5)), ('podezd', lambda: podezd(0.2, False))):
        fn()[0].write_to_png(f'fony/{name}.png')
    sheet('fony.png'); print('ok')
