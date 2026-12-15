"""«Как выжить в новогоднюю ночь» · Часть 1 — видео 1080×1920, 30 fps.
python3 ng_ep1.py            — полный рендер в ../ep1/frames.mp4 (без звука)
python3 ng_ep1.py 5.3 26.4   — стоп-кадры в /tmp/ng_XXXX.png"""
import sys, os, math, random, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cairo, numpy as np, cv2
import ng_bg as B, ng_bg2 as B2, ng_chars as C
from ng_tl import CLIPS, SFX, HITS, FEAR, CUT_FLASH, DUR, STORY_DUR, speaking, story
from scene2 import OUT, col, poly, ellipse, rrect, path, fill_stroke
from scene3 import frame_of

W, H, FPS = 1080, 1920, 30
FONT = 'Inter Black'

def setf(ctx, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)

def ease(x): x = max(0., min(1., x)); return x*x*(3 - 2*x)
def back_out(x, s=1.7):
    x = max(0., min(1., x)) - 1; return x*x*((s + 1)*x + s) + 1
def lerp(a, b, k): return a + (b - a)*k

# ------------------------------------------------------------------ фоны (кэш на процесс)
_CACHE = {}
def darken(src, lights=()):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s); ctx.set_source_surface(src); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); col(ctx, '#7a7a7a', 0.2); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_OVER); col(ctx, '#000000', 0.17); ctx.paint()
    ctx.set_operator(cairo.OPERATOR_SCREEN)
    for (x, y, r, c) in lights: B.glow(ctx, x, y, r, c, 0.35)
    return s

def bg(name, t):
    if name == 'pri': key = ('pri', int(t*2) % 4)
    elif name == 'gos': key = ('gos', int(t*2) % 4)
    else: key = (name,)
    if key not in _CACHE:
        if name == 'pri':
            s = darken(B2.prihozhaya(key[1]/2 + 0.01)[0], ((540, 200, 520, '#ffe6a0'), (540, 1620, 300, '#ffe6a0')))
        elif name == 'gos':
            s = darken(B2.gostinaya(key[1]/2 + 0.01, 'off')[0], ((830, 1100, 420, '#ffd166'), (540, 100, 400, '#ffe6a0')))
        elif name == 'kuh':
            s = darken(B2.kuhnya(0.5)[0], ((540, 400, 600, '#ffd9a0'),)); c = cairo.Context(s)
            c.set_operator(cairo.OPERATOR_HSL_COLOR); col(c, '#a07a4a', 0.55); c.paint()
        elif name == 'pod':
            s = darken(B2.podezd(0.2, False)[0], ((540, 170, 600, '#ffe6a0'),))
        _CACHE[key] = s
    return _CACHE[key]

# ------------------------------------------------------------------ глазок (рыбий глаз), кэш
def ded_head_pos(x, floor, s):
    hip = np.array([0., -500.]); sh, u, n = frame_of(hip, 14, 380); hd = sh + u*100 + n*30
    return x + hd[0]*s, floor + hd[1]*s

_FISH = {}
def fisheye_maps(cx, cy, r):
    if (cx, cy, r) not in _FISH:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx, dy = (xx - cx)/r, (yy - cy)/r; d = np.sqrt(dx*dx + dy*dy)
        k = np.where(d < 1, np.sin(np.minimum(d, 1)*math.pi/2)/np.maximum(d, 1e-4)*0.75, 1).astype(np.float32)
        _FISH[(cx, cy, r)] = ((cx + dx*k*r*1.25).astype(np.float32), (cy + dy*k*r*1.25).astype(np.float32), d < 1)
    return _FISH[(cx, cy, r)]

def surf_np(s):
    s.flush(); return np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))

def glazok_img(kind):
    key = ('glz', kind)
    if key in _CACHE: return _CACHE[key]
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    ctx.set_source_surface(bg('pod', 0)); ctx.paint()
    sc = 3.0 if kind == 'face' else 1.25
    target = (540, 860) if kind == 'face' else (560, 600)
    hx, hy = ded_head_pos(0, 0, sc)
    ctx.save(); ctx.translate(target[0] - hx, target[1] - hy); ctx.scale(sc, sc)
    C.draw_ded(ctx, 0, 0, {'bag': True, 'tilt': 4 if kind == 'face' else 14})
    ctx.restore()
    B.glow(ctx, 540, 1300, 700, '#ff2020', 0.12)
    mx, my, inside = fisheye_maps(540, 900, 520)
    a = surf_np(s)[..., :3].copy()
    out = cv2.remap(a, mx, my, cv2.INTER_LINEAR); out[~inside] = 0
    o4 = np.zeros((H, W, 4), np.uint8); o4[..., :3] = out
    s2 = cairo.ImageSurface.create_for_data(memoryview(o4), cairo.FORMAT_RGB24, W, H)
    s3 = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s3); c.set_source_surface(s2); c.paint()
    g = cairo.RadialGradient(540, 900, 520*0.55, 540, 900, 520); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
    c.arc(540, 900, 520, 0, 2*math.pi); c.set_source(g); c.fill()
    c.arc(540, 900, 520, 0, 2*math.pi); c.set_line_width(26); col(c, '#6a5426'); c.stroke()
    c.arc(540 - 156, 900 - 182, 130, 3.6, 4.6); c.set_line_width(18); col(c, '#ffffff', 0.25); c.stroke()
    _CACHE[key] = s3; return s3

# ------------------------------------------------------------------ персонажи с эмоциями и губами
def mouth_for(who, t, base='X'):
    if not speaking(who, t): return base
    return 'AOEMAOE'[int(t*11) % 7]

def emo(name, who=None, t=0, **over):
    e = C.EMO[name]; st = {'face': dict(e['face']), 'sp': dict(e.get('sp', {}))}
    if e.get('sweat'): st['sweat'] = True
    if who and speaking(who, t):
        m = mouth_for(who, t)
        if name == 'шёпот': m = 'OOMO'[int(t*9) % 4]
        if name == 'крик': m = 'AAOA'[int(t*9) % 4]
        st['face']['mouth'] = m
    st.update(over); return st

def put(ctx, fn, x, floor, s, st, *a):
    ctx.save(); ctx.translate(x, floor); ctx.scale(s, s); fn(ctx, 0, 0, st, *a); ctx.restore()

def shadow(ctx, x, y, rx):
    ctx.save(); ctx.translate(x, y); ctx.scale(1, 0.18); g = cairo.RadialGradient(0, 0, 1, 0, 0, rx)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.3); g.add_color_stop_rgba(1, 0, 0, 0, 0); ctx.arc(0, 0, rx, 0, 2*math.pi); ctx.set_source(g); ctx.fill(); ctx.restore()

def rel(world, x, floor, s, sh_off):
    """мировая точка → координаты руки относительно плеч персонажа"""
    return ((world[0] - x)/s, (world[1] - floor)/s - sh_off)

LESHA_SH = -526.; KATYA_SH = -340.

# ------------------------------------------------------------------ камера
def cam(ctx, cx, cy, z):
    ctx.translate(W/2, H/2); ctx.scale(z, z); ctx.translate(-cx, -cy)

def blit(ctx, s):
    ctx.set_source_surface(s); ctx.get_source().set_filter(cairo.FILTER_BILINEAR); ctx.paint()

# ------------------------------------------------------------------ живые детали
def anchor(ctx, cx, cy, t):
    """диктор новостей: пиджак, галстук, чёткое лицо, говорит"""
    from pilot_chars2 import head_base, F
    from scene3 import face
    ctx.save(); ctx.translate(cx, cy)
    ctx.rectangle(-170, -80, 340, 160); ctx.set_source(B.grad(ctx, 0, -80, 0, 80, [(0, '#2a4a8a'), (1, '#14264e')])); ctx.fill()
    for k in range(6): ctx.rectangle(-170 + k*60, -80, 2, 160); col(ctx, '#ffffff', 0.06); ctx.fill()
    ctx.save(); ctx.translate(0, 6); ctx.scale(0.72, 0.72)
    poly(ctx, [(-150, 160), (150, 160), (130, 70), (60, 48), (-60, 48), (-130, 70)], '#20232c', 5)
    poly(ctx, [(-32, 48), (32, 48), (0, 110)], '#f4f1ea', 4); poly(ctx, [(-10, 54), (10, 54), (14, 120), (0, 140), (-14, 120)], '#b01c22', 3)
    ctx.rectangle(-22, 22, 44, 34); fill_stroke(ctx, '#e8bf9a', 5)
    ctx.translate(0, -40)
    head_base(ctx, 54, 68, '#e8bf9a', 0.72)
    talk = speaking('dictor', t)
    face(ctx, dict(er=16, ex=22, ey=-6, iris='#4a3a2a', lid=0.25, lashes=False, bags=False, bw=7, bc='#2a2018', my=40, mk=0.9, blush=False),
         F(look=(0.0, 0.0), mouth=('AOEMO'[int(t*11) % 5] if talk else 'M'), brow=0.5 + 0.3*math.sin(t*3), blink=1.0 if (t % 3.1) < 0.12 else 0))
    ctx.move_to(-56, -16); ctx.curve_to(-62, -92, 62, -96, 56, -16); ctx.curve_to(40, -50, 10, -58, -20, -50); ctx.curve_to(-40, -44, -52, -30, -56, -16)
    fill_stroke(ctx, '#3a2a20', 5)
    ctx.move_to(-20, -50); ctx.curve_to(0, -66, 30, -64, 50, -46); ctx.set_line_width(3); col(ctx, '#5a4030'); ctx.stroke()
    ctx.restore(); ctx.restore()

def ded_pic(ctx, cx, cy, t):
    """фото Деда Мороза в новостях (врезка справа)"""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(0.03*math.sin(t*2))
    rrect(ctx, -66, -66, 132, 132, 6); col(ctx, '#ffffff'); ctx.fill_preserve(); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.save(); ctx.rectangle(-58, -58, 116, 116); ctx.clip(); col(ctx, '#2e5a50'); ctx.paint()
    ctx.translate(0, 8); ctx.scale(0.42, 0.42); C.ded_head(ctx, {}); ctx.restore()
    rrect(ctx, -60, 44, 120, 24, 4); col(ctx, '#d42020'); ctx.fill()
    setf(ctx, 17); tw = ctx.text_extents('ОПАСЕН').x_advance; ctx.move_to(-tw/2, 62); col(ctx, '#ffffff'); ctx.show_text('ОПАСЕН')
    ctx.restore()

def tv_screen(ctx, t, mode):
    sx, sy, sw, sh = 112, 822, 336, 240
    ctx.save(); rrect(ctx, sx, sy, sw, sh, 12); ctx.clip()
    if mode == 'off':
        ctx.rectangle(sx, sy, sw, sh); col(ctx, '#0b0c10'); ctx.fill()
    else:
        ctx.rectangle(sx, sy, sw, sh); col(ctx, '#1f3f7a'); ctx.fill()
        anchor(ctx, sx + 104, sy + 78, t)
        ded_pic(ctx, sx + 252, sy + 72, t)
        ctx.rectangle(sx, sy + 150, sw, 54); col(ctx, '#d42020' if int(t*4) % 2 else '#ff3030'); ctx.fill()
        setf(ctx, 38); tw = ctx.text_extents('ЭКСТРЕННО').x_advance; ctx.move_to(sx + sw/2 - tw/2, sy + 190); col(ctx, '#ffffff'); ctx.show_text('ЭКСТРЕННО')
        ctx.rectangle(sx, sy + 204, sw, 36); col(ctx, '#0e1530'); ctx.fill()
        setf(ctx, 22); ctx.move_to(sx - (t*140 % 620), sy + 230); col(ctx, '#ffe066'); ctx.show_text('НЕ ОТКРЫВАЙТЕ ДВЕРЬ · ДЕД МОРОЗ · НЕ ОТКРЫВАЙТЕ ДВЕРЬ · ДЕД МОРОЗ ·')
        r = random.Random(int(t*30))
        for k in range(70):
            ctx.rectangle(sx + r.uniform(0, sw), sy + r.uniform(0, sh), r.uniform(2, 18), 2); col(ctx, '#ffffff', r.uniform(0.1, 0.5)); ctx.fill()
        yb = sy + (t*300 % sh); ctx.rectangle(sx, yb, sw, 14); col(ctx, '#ffffff', 0.12); ctx.fill()
        for k in range(0, sh, 4): ctx.rectangle(sx, sy + k, sw, 1.5); col(ctx, '#000000', 0.18); ctx.fill()
    ctx.restore()
    if mode != 'off': B.glow(ctx, 280, 940, 420, '#ff2a2a', 0.22 + 0.08*math.sin(t*20))

def handle(ctx, ang):
    """ручка двери (поверх фона), ang — поворот вниз 0..1"""
    hx, hy = 710, 1120
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang*0.9)
    rrect(ctx, -76, -14, 86, 26, 12); fill_stroke(ctx, '#e0c060', 5); ctx.restore()

def gift(ctx, x, y, s=1.0, tag=False, open_k=0.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, 6, 100, 14, '#000000', 0, 0.35)
    ctx.rectangle(-90, -110, 180, 110); fill_stroke(ctx, '#c4161c', 7)
    ctx.rectangle(-90, -110, 180, 110); ctx.set_source(B.grad(ctx, -90, 0, 90, 0, [(0, '#ffffff', 0.12), (0.6, '#000000', 0), (1, '#000000', 0.3)])); ctx.fill()
    ctx.save(); ctx.translate(0, -110 - open_k*30); ctx.rotate(-open_k*0.25)
    ctx.rectangle(-98, -24, 196, 26); fill_stroke(ctx, '#d41f26', 6)
    ctx.rectangle(-12, -24, 24, 26); col(ctx, '#f0c040'); ctx.fill()
    for sx in (-1, 1):
        ctx.save(); ctx.scale(sx, 1); ctx.move_to(0, -26); ctx.curve_to(30, -80, 80, -60, 50, -30); ctx.close_path(); fill_stroke(ctx, '#f0c040', 5); ctx.restore()
    ellipse(ctx, 0, -28, 14, 12, '#e0a820', 4)
    ctx.restore()
    ctx.rectangle(-12, -110, 24, 110); col(ctx, '#f0c040'); ctx.fill(); ctx.rectangle(-12, -110, 24, 110); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    if tag:
        ctx.move_to(12, -100); ctx.curve_to(60, -80, 90, -40, 110, -20); ctx.set_line_width(3); col(ctx, '#3a2a20'); ctx.stroke()
        ctx.save(); ctx.translate(140, -10); ctx.rotate(0.18)
        ctx.move_to(-40, -26); ctx.line_to(60, -26); ctx.line_to(60, 26); ctx.line_to(-40, 26); ctx.line_to(-56, 0); ctx.close_path(); fill_stroke(ctx, '#f6ecd0', 3)
        ellipse(ctx, -40, 0, 5, 5, '#3a2a20', 0)
        setf(ctx, 13); ctx.move_to(-30, -6); col(ctx, '#8a1010'); ctx.show_text('Кате.')
        setf(ctx, 9); ctx.move_to(-30, 12); col(ctx, '#2a2a2a'); ctx.show_text('Открой до полуночи')
        ctx.restore()
    ctx.restore()

# ------------------------------------------------------------------ ОВЕРЛЕИ
def timer(ctx, t):
    hh = '23:04' if t < 48.5 else '23:11'
    on = 1.0
    for f in FEAR + [48.5]:
        if f <= t < f + 0.6: on = 1.0 if int((t - f)*6.6) % 2 == 0 else 0.15
    B.timer(ctx, hh, 780, 260, on)

SUBF = 'Montserrat Black'
def subf(ctx, size):
    ctx.select_font_face(SUBF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)

def _cap_word(ctx, w, x, y, size, fill):
    subf(ctx, size)
    for dy, a in ((12, 0.25), (8, 0.3), (4, 0.4)):
        ctx.move_to(x + dy*0.3, y + dy); ctx.text_path(w); col(ctx, '#05040a', a); ctx.fill()
    ctx.move_to(x, y); ctx.text_path(w); ctx.set_line_width(4); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    col(ctx, '#0d0c12', 0.7); ctx.stroke_preserve(); col(ctx, fill); ctx.fill()

SUBSIZE, SUBMAXW = 132, 960
_PAGES = None
def pages():
    """страницы до 2 строк крупным шрифтом: (t0, t1, [[(СЛОВО, старт, ключ)]])"""
    global _PAGES
    if _PAGES is not None: return _PAGES
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, 10, 10); ctx = cairo.Context(s); subf(ctx, SUBSIZE)
    sp = SUBSIZE*0.28; out = []
    for c in CLIPS:
        ws = [(w.lstrip('*').upper(), c['t'] + a, w.startswith('*'), c['t'] + b) for w, a, b in c['words']]
        lines, cur, wid = [], [], 0
        for w in ws:
            tw = ctx.text_extents(w[0]).x_advance
            if cur and (wid + sp + tw > SUBMAXW or len(cur) >= 3): lines.append(cur); cur, wid = [], 0
            wid += (sp if cur else 0) + tw; cur.append(w)
        lines.append(cur)
        for k in range(0, len(lines), 2):
            pg = lines[k:k + 2]; out.append([pg[0][0][1] - 0.05, pg[-1][-1][3] + 0.35, [[(w, ts, key) for w, ts, key, _ in L] for L in pg]])
    for a, b in zip(out, out[1:]):
        a[1] = min(a[1], b[0])
    _PAGES = out; return out

def subtitles(ctx, t):
    pg = None
    for p in pages():
        if p[0] <= t < p[1]: pg = p
    if not pg: return
    lines = pg[2]; size = SUBSIZE
    subf(ctx, size); sp0 = size*0.28
    mw = max(sum(ctx.text_extents(w).x_advance for w, _, _ in L) + sp0*(len(L) - 1) for L in lines)
    if mw > 1000: size *= 1000/mw
    lh = size*1.02; y0 = 1520 - (len(lines) - 1)*lh/2 + size*0.36
    for li, L in enumerate(lines):
        subf(ctx, size); sp = size*0.28
        wid = [ctx.text_extents(w).x_advance for w, _, _ in L]
        x = W/2 - (sum(wid) + sp*(len(L) - 1))/2
        for (w, ts, key), ww in zip(L, wid):
            c = '#9a9cad' if t < ts else ('#ff3b2a' if key else '#ffffff')
            sc = 1 + 0.12*max(0, 1 - (t - ts)/0.13) if t >= ts else 1
            ctx.save(); ctx.translate(x + ww/2, y0 + li*lh); ctx.scale(sc, sc); _cap_word(ctx, w, -ww/2, 0, size, c); ctx.restore()
            x += ww + sp

def sfx_words(ctx, t):
    for ts, txt, x, y, size, rotd in SFX:
        dt = t - ts
        if not (0 <= dt < 0.75): continue
        sc = back_out(dt/0.18)*(1 + 0.05*dt); a = 1 if dt < 0.5 else 1 - (dt - 0.5)/0.25
        ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(rotd)); ctx.scale(sc, sc)
        setf(ctx, size); tw = ctx.text_extents(txt).x_advance
        ctx.push_group()
        ctx.move_to(-tw/2 + 8, size*0.35 + 8); ctx.text_path(txt); col(ctx, '#000000', 0.6); ctx.fill()
        ctx.move_to(-tw/2, size*0.35); ctx.text_path(txt); ctx.set_line_width(size*0.16); ctx.set_line_join(cairo.LINE_JOIN_ROUND); col(ctx, '#1a0a0a'); ctx.stroke_preserve()
        g = B.grad(ctx, 0, -size*0.4, 0, size*0.4, [(0, '#fff2a0'), (1, '#ff3a1a')]); ctx.set_source(g); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(max(0, a)); ctx.restore()

def particles(ctx, t, n=26):
    rnd = random.Random(7)
    for k in range(n):
        x = (rnd.uniform(0, W) + math.sin(t*0.5 + k)*30) % W; y = (rnd.uniform(0, H) + t*rnd.uniform(12, 34)) % H
        ellipse(ctx, x, y, rnd.uniform(2, 5), rnd.uniform(2, 5), '#ffffff', 0, 0.2)

_VIG = None
def vignette(ctx):
    global _VIG
    if _VIG is None:
        _VIG = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(_VIG)
        g = cairo.RadialGradient(W/2, H/2, H*0.26, W/2, H/2, H*0.62); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
        c.rectangle(0, 0, W, H); c.set_source(g); c.fill()
    ctx.set_source_surface(_VIG); ctx.paint()

def title_card(ctx, lt):
    a = min(1, lt/0.15) * (1 if lt < 2.3 else max(0, 1 - (lt - 2.3)/0.3))
    if a <= 0: return
    ctx.push_group()
    setf(ctx, 64)
    for i, ln in enumerate(('КАК ВЫЖИТЬ', 'В НОВОГОДНЮЮ НОЧЬ')):
        tw = ctx.text_extents(ln).x_advance; y = 420 + i*76
        ctx.move_to(W/2 - tw/2 + 5, y + 6); ctx.text_path(ln); col(ctx, '#000000', 0.6); ctx.fill()
        ctx.move_to(W/2 - tw/2, y); ctx.text_path(ln); ctx.set_line_width(12); ctx.set_line_join(cairo.LINE_JOIN_ROUND); col(ctx, '#000000'); ctx.stroke_preserve(); col(ctx, '#ffffff'); ctx.fill()
    s = back_out(lt/0.3); ctx.save(); ctx.translate(W/2, 556); ctx.scale(s, s)
    setf(ctx, 46); t = 'ЧАСТЬ 1'; tw = ctx.text_extents(t).x_advance
    rrect(ctx, -tw/2 - 34, -38, tw + 68, 70, 35); col(ctx, '#e8202a'); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, '#ffffff'); ctx.stroke()
    ctx.move_to(-tw/2, 16); col(ctx, '#ffffff'); ctx.show_text(t); ctx.restore()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def flash_label(ctx, txt, lt):
    a = min(1, lt/0.15)
    ctx.push_group(); setf(ctx, 58); tw = ctx.text_extents(txt).x_advance
    rrect(ctx, W/2 - tw/2 - 40, 262, tw + 80, 92, 22); col(ctx, '#000000', 0.65); ctx.fill()
    ctx.move_to(W/2 - tw/2, 328); col(ctx, '#ffffff'); ctx.show_text(txt)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ------------------------------------------------------------------ ПЛАНЫ
# каждый план: f(ctx, t, lt) рисует в мировых координатах сцены (камера уже применена внешней функцией через возвращаемый view)
def hall(ctx, t, door_handle=0.0):
    blit(ctx, bg('pri', t)); handle(ctx, door_handle)

GZ = (540, 1050, 440)        # центр и радиус глазка на экране
def door_close(ctx, t):
    """дверь изнутри очень близко: обивка с ромбами, гвоздики, табличка 25, свечение гирлянды"""
    ctx.save(); cam(ctx, 540, 900, 3.4); blit(ctx, bg('pri', t)); ctx.restore()
    ctx.rectangle(0, 0, W, H); col(ctx, '#3a160e', 0.25); ctx.fill()
    ph = int(t*2)
    for k, (x, y) in enumerate(((0, 500), (0, 1300), (W, 800), (W, 1600))):
        c = ['#ff4a4a', '#ffd166', '#6bd3ff', '#9cff8a'][(k + ph) % 4]; B.glow(ctx, x, y, 420, c, 0.28)
    pass

def peephole(ctx, t, z=1.0):
    cx, cy, r = GZ
    ctx.save(); ctx.arc(cx, cy, r, 0, 2*math.pi); ctx.clip()
    ctx.translate(cx, cy); ctx.scale(r/520*z, r/520*z); ctx.translate(-540, -900); blit(ctx, glazok_img('face')); ctx.restore()
    for lw, c in ((58, OUT), (48, '#b8902e'), (20, '#f0d070')):
        ctx.arc(cx, cy, r + 26, 0, 2*math.pi); ctx.set_line_width(lw); col(ctx, c); ctx.stroke()
    ctx.arc(cx, cy, r + 50, 0, 2*math.pi); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    ctx.arc(cx - r*0.3, cy - r*0.35, r*0.25, 3.6, 4.6); ctx.set_line_width(16); col(ctx, '#ffffff', 0.25); ctx.stroke()

def sh_glazok_face(ctx, t, lt):
    door_close(ctx, t)
    z = 1.0 + 0.1*ease(lt/2.8)
    if t >= 34.2: z = 1.0 + 0.3*ease((t - 34.2)/0.2)
    peephole(ctx, t, z)
    if t < 3: title_card(ctx, lt)
    return 'present'

def sh_lesha_back(ctx, t, lt):                 # 2.8–5.3: Лёша пятится от двери
    k = back_out(lt/0.35); z = 1.22 + 0.06*ease(lt/2.5)
    ctx.save(); cam(ctx, 540, 1150, z); hall(ctx, t)
    x = lerp(600, 420, k) - 30*ease((lt - 0.6)/1.9); fl = 1700; s = 1.25
    tr = 6*math.sin(t*38)
    shadow(ctx, x, fl, 160)
    put(ctx, C.draw_lesha, x, fl, s, emo('страх', 'lesha', t, walk=lt*6 if lt > 0.6 else None, wdir=-1, lean=-14*k + 4*ease((lt - 0.6)/1),
        drop=-40*math.sin(min(1, lt/0.35)*math.pi), tL=(-40, 70 + tr), tR=(50, 60 - tr), phone=False, tilt=-8))
    ctx.restore(); return 'present'

def sh_lesha_fall(ctx, t, lt):                 # 5.3–8.3: падает на пол, шепчет
    drop = 180*back_out(lt/0.25)
    if lt < 1.4:
        z = 1.3*(1 + 0.3*ease(lt/0.2)) - 0.3*ease((lt - 0.4)/1.0)*1.3
        cx, cy = 430, 1150 + drop*0.6
    else:
        z = 2.3 + 0.1*ease((lt - 1.4)/1.6); cx, cy = 400, 1700 - (614 - 180)*1.25 + 60
    ctx.save(); cam(ctx, cx, cy, z); hall(ctx, t)
    shadow(ctx, 400, 1700, 180)
    put(ctx, C.draw_lesha, 400, 1700, 1.25, emo('шёпот' if lt > 0.5 else 'страх', 'lesha', t, drop=drop, lean=-10, tL=(-150, 300), tR=(30 + 20*ease((lt - 1.2)/0.6), 300 - 230*ease((lt - 1.2)/0.6)), phone=False, tilt=-10, sweat=True))
    ctx.restore(); return 'present'

def sh_flashback(ctx, t, lt):                  # 8.3–12.6 кухня, «час назад»
    if lt < 2.1: z, cx, cy = 1.08 + 0.05*ease(lt/2.1), 540, 1150
    else: z, cx, cy = 1.9 + 0.08*ease((lt - 2.1)/2.2), 330, 860
    ctx.save(); cam(ctx, cx, cy, z); blit(ctx, bg('kuh', t))
    shadow(ctx, 320, 1820, 180); shadow(ctx, 780, 1830, 190)
    mst = {'face': dict(look=(0.5, 0.1), mouth=mouth_for('mama', t, 'X'), brow=0.4), 'tR': (100, 40 + 20*math.sin(t*6)), 'hR': 'point', 'walk': None}
    pst = {'face': dict(look=(-0.5, 0.1), mouth='M', brow=0.1), 'tR': (70 + 10*math.sin(t*14), 30 + 14*abs(math.sin(t*14)))}
    put(ctx, C.draw_papa, 780, 1830, 1.05, pst)
    put(ctx, C.draw_mama, 320, 1820, 1.05, mst)
    ctx.restore()
    c2 = cairo.Context(ctx.get_target()); c2.set_operator(cairo.OPERATOR_HSL_COLOR)
    col(c2, '#a07a4a', 0.5); c2.paint()
    flash_label(ctx, 'ЧАС НАЗАД', lt)
    return 'flash'

def sofa_kids(ctx, t, fear_k, lesha_emo='страх', katya_emo='страх'):
    put(ctx, C.draw_katya, 600, 1830, 1.05, emo(katya_emo, 'katya', t, drop=40, tL=(-40, 120), tR=(40, 120), letter=True, tilt=-6 + 4*math.sin(t*3)))
    put(ctx, C.draw_lesha, 330, 1850, 1.05, emo(lesha_emo, 'lesha', t, drop=70, tL=(-40, 150 + 5*math.sin(t*30)), tR=(190, 140), phone=False, tilt=6))

def sh_room(ctx, t, lt):                       # 12.6–14.8 гостиная, ТВ «экстренно»
    z = 1.0 + 0.08*ease(lt/2.2)
    ctx.save(); cam(ctx, 540, 1100, z); blit(ctx, bg('gos', t)); tv_screen(ctx, t, 'alert'); sofa_kids(ctx, t, 0, 'спокойствие' if lt < 0.4 else 'страх', 'спокойствие'); ctx.restore()
    return 'present'

def sh_tv(ctx, t, lt):                          # 14.8–17.3 крупно ТВ, 17.3 гаснет
    z = 2.7 + 0.2*ease(lt/2.5)
    ctx.save(); cam(ctx, 285, 945, z); blit(ctx, bg('gos', t)); tv_screen(ctx, t, 'alert'); ctx.restore()
    return 'present'

def sh_kids_close(ctx, t, lt):                  # 17.0–18.0 ТВ гаснет, лица детей
    z = 1.75 + 0.05*lt
    ctx.save(); cam(ctx, 470, 1280, z); blit(ctx, bg('gos', t)); tv_screen(ctx, t, 'off' if t > 17.3 else 'alert'); sofa_kids(ctx, t, 1); ctx.restore()
    if 17.3 <= t < 17.45: col(ctx, '#000000', 0.5); ctx.paint()
    return 'present'

# ---- экраны правил
def rule_scene(ctx, which, side, t):
    """мини-сцена в мировых координатах прихожей"""
    blit(ctx, bg('pri', t)); handle(ctx, 0)
    if which == 1 and side == 'bad':
        ctx.rectangle(300, 560, 480, 1060); col(ctx, '#0a0b10'); ctx.fill()
        ctx.save(); ctx.rectangle(300, 560, 480, 1060); ctx.clip(); B.glow(ctx, 540, 700, 400, '#3a6a5a', 0.4)
        put(ctx, C.draw_ded, 560, 1600, 0.55, {'bag': False, 'staff': False, 'tL': (-60, 260), 'tR': (40, 250)}); ctx.restore()
        poly(ctx, [(300, 560), (230, 520), (230, 1660), (300, 1620)], '#5a2a1e', 6)
        put(ctx, C.draw_lesha, 880, 1600, 0.8, emo('спокойствие', tL=(-200, 60), tR=(80, 200), phone=False))
    elif which == 1:
        put(ctx, C.draw_lesha, 540 - 40*math.sin(t*2), 1600, 0.8, emo('страх', lean=-10, tL=(-60, 150), tR=(60, 150), phone=False, walk=t*5, wdir=-1))
    elif side == 'bad':
        ctx.save(); ctx.translate(300, 1180); ctx.scale(0.85, 0.85); rrect(ctx, -230, -70, 460, 120, 40); fill_stroke(ctx, '#ffffff', 5)
        poly(ctx, [(-40, 48), (10, 48), (-50, 100)], '#ffffff', 5); ctx.rectangle(-46, 40, 52, 12); col(ctx, '#ffffff'); ctx.fill()
        setf(ctx, 36); txt = '«Лёшенька, это я…»'; tw = ctx.text_extents(txt).x_advance; ctx.move_to(-tw/2, 2); col(ctx, '#c01818'); ctx.show_text(txt); ctx.restore()
        put(ctx, C.draw_lesha, 560, 1600, 0.8, emo('спокойствие', tR=rel((700, 1180), 560, 1600, 0.8, LESHA_SH), tL=(-80, 210), phone=False, lean=6))
    else:
        put(ctx, C.draw_lesha, 300, 1600, 0.8, emo('страх', lean=-10, tL=(-60, 150), tR=(60, 150), phone=False))
        ctx.save(); ctx.translate(740, 1300); ctx.scale(0.4, 0.4); ctx.translate(-540, -900)
        ctx.arc(540, 900, 520, 0, 2*math.pi); ctx.clip(); blit(ctx, glazok_img('face')); ctx.restore()
        ctx.arc(740, 1300, 208, 0, 2*math.pi); ctx.set_line_width(8); col(ctx, '#c9a043'); ctx.stroke()

def badge(ctx, x, y, good):
    txt = 'МОЖНО' if good else 'НЕЛЬЗЯ'; c = '#22b04a' if good else '#e0202a'
    setf(ctx, 44); tw = ctx.text_extents(txt).x_advance
    rrect(ctx, x, y, tw + 120, 76, 38); col(ctx, c); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, '#ffffff'); ctx.stroke()
    ctx.save(); ctx.translate(x + 44, y + 38); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, '#ffffff')
    if good: ctx.move_to(-16, 0); ctx.line_to(-4, 13); ctx.line_to(18, -14)
    else: ctx.move_to(-14, -14); ctx.line_to(14, 14); ctx.move_to(14, -14); ctx.line_to(-14, 14)
    ctx.stroke(); ctx.restore()
    ctx.move_to(x + 82, y + 54); col(ctx, '#ffffff'); ctx.show_text(txt)

RULE_TXT = {1: ('ОТКРЫТЬ ДЕДУ МОРОЗУ', 'ПОСМОТРЕТЬ В ГЛАЗОК И ОТОЙТИ'),
            2: ('ПОВЕРИТЬ «МАМИНОМУ» ГОЛОСУ', 'ПРОВЕРИТЬ ГЛАЗОК — ЭТО ОН')}

def blurred_hall():
    if 'blur' not in _CACHE:
        a = surf_np(bg('pri', 0))[..., :3].copy(); a = cv2.GaussianBlur(a, (0, 0), 26)
        a = (a.astype(np.float32)*0.4).astype(np.uint8); o = np.zeros((H, W, 4), np.uint8); o[..., :3] = a
        s0 = cairo.ImageSurface.create_for_data(memoryview(o), cairo.FORMAT_RGB24, W, H)
        s1 = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s1); c.set_source_surface(s0); c.paint(); _CACHE['blur'] = s1
    return _CACHE['blur']

def rule_screen(ctx, t, lt, which):
    ctx.save(); cam(ctx, 540, 960, 1.0 + 0.03*lt); blit(ctx, blurred_hall()); ctx.restore()
    for k, (side, y0, frm) in enumerate((('bad', 300, '#e0202a'), ('good', 830, '#22b04a'))):
        d = lt - (0.15 + k*0.35); kk = back_out(d/0.3) if d > 0 else 0
        if kk <= 0: continue
        off = (1 - kk)*(-1100 if k == 0 else 1100)
        ctx.save(); ctx.translate(off, 0)
        x0, w, h = 30, 1020, 500
        ctx.save(); rrect(ctx, x0, y0, w, h, 26); ctx.clip()
        ctx.translate(x0, y0); s = w/1080; ctx.scale(s, s); ctx.translate(0, -(1612 - h/s))
        rule_scene(ctx, which, side, t); ctx.restore()
        ctx.rectangle(x0, y0 + h - 90, w, 90); col(ctx, '#000000', 0.55); ctx.fill()
        setf(ctx, 36); txt = RULE_TXT[which][k]; tw = ctx.text_extents(txt).x_advance; ctx.move_to(540 - tw/2, y0 + h - 32); col(ctx, '#ffffff'); ctx.show_text(txt)
        rrect(ctx, x0, y0, w, h, 26); ctx.set_line_width(8); col(ctx, frm); ctx.stroke()
        badge(ctx, x0 + 24, y0 + 22, side == 'good')
        if side == 'bad' and d > 0.35:                      # перечёркивание
            kx = ease((d - 0.35)/0.25); ctx.set_line_width(22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, '#e0202a', 0.85)
            ctx.move_to(x0 + 120, y0 + 120); ctx.line_to(x0 + 120 + (w - 240)*kx, y0 + 120 + (h - 260)*kx); ctx.stroke()
        ctx.restore()
    s = back_out(lt/0.25); ctx.save(); ctx.translate(540, 224); ctx.scale(s, s)
    setf(ctx, 54); txt = f'ПРАВИЛО {which}'; tw = ctx.text_extents(txt).x_advance
    rrect(ctx, -tw/2 - 40, -46, tw + 80, 86, 30); col(ctx, '#f1dfb0'); ctx.fill_preserve(); ctx.set_line_width(6); col(ctx, '#3a2a10'); ctx.stroke()
    ctx.move_to(-tw/2, 18); col(ctx, '#2a1a08'); ctx.show_text(txt); ctx.restore()
    return 'rule'

def sh_rule1(ctx, t, lt): return rule_screen(ctx, t, lt, 1)
def sh_rule2(ctx, t, lt): return rule_screen(ctx, t, lt, 2)

def sh_knock2(ctx, t, lt):                      # 22.0–24.0 стук, Катя бежит к двери
    z = 1.05 + 0.04*lt
    ctx.save(); cam(ctx, 560, 1120, z); hall(ctx, t)
    kx = lerp(980, 640, ease(lt/1.6)); shadow(ctx, kx, 1720, 110); shadow(ctx, 230, 1720, 160)
    put(ctx, C.draw_lesha, 230, 1720, 1.25, emo('страх', tL=(-50, 80), tR=(60, 70), phone=False, lean=-8, drop=-30*math.sin(min(1, ((t - 22.1) % 0.3)/0.3)*math.pi) if t < 23 else 0))
    put(ctx, C.draw_katya, kx, 1720, 1.25, emo('спокойствие', 'katya', t, walk=lt*11 if lt < 1.6 else None, wdir=-1, letter=True, face=dict(look=(-0.8, -0.3), mouth=mouth_for('katya', t, 'E'), brow=-0.3, pup=1.0)))
    ctx.restore(); return 'present'

def sh_katya_lock(ctx, t, lt):                  # 24.0–26.0 Катя тянется к замку
    z = 1.75 + 0.08*ease(lt/2)
    ctx.save(); cam(ctx, 650, 1300, z); hall(ctx, t)
    reach = ease(lt/0.8)
    tR = rel((700, 1110), 640, 1720, 1.25, KATYA_SH); tR = (lerp(40, tR[0], reach), lerp(110, tR[1], reach))
    shadow(ctx, 640, 1720, 110)
    put(ctx, C.draw_katya, 640, 1720, 1.25, emo('спокойствие', 'katya', t, letter=False, tL=(-40, 100), tR=tR, tilt=-12, face=dict(look=(0.6, -0.6), mouth=mouth_for('katya', t, 'E'), brow=-0.4, pup=1.0)))
    ctx.restore(); return 'present'

def sh_grab(ctx, t, lt):                        # 26.0–28.5 Лёша прыжком хватает Катю
    k = back_out(lt/0.28)
    z = 1.35 if t < 26.3 else 1.35*(1 + 0.3*ease((t - 26.3)/0.2)) - 0.25*ease((t - 26.6)/1.2)
    ctx.save(); cam(ctx, 560, 1240, z); hall(ctx, t)
    lx = lerp(250, 470, k); shadow(ctx, lx, 1720, 160); shadow(ctx, 640 - 40*k, 1720, 110)
    put(ctx, C.draw_katya, 640 - 40*k, 1720, 1.25, emo('страх', letter=False, tL=(-60, 40 + 60*k), tR=(60, 110), tilt=8*k))
    tR = rel((600 - 40*k, 1400), lx, 1720, 1.25, LESHA_SH)
    put(ctx, C.draw_lesha, lx, 1720, 1.25, emo('крик', 'lesha', t, tR=tR, tL=(-90, 120), phone=False, lean=12*(1 - k) + 4, drop=-30*math.sin(min(1, lt/0.3)*math.pi)))
    if lt < 0.3:
        for i in range(5): ctx.move_to(lx - 160 - i*30, 1050 + i*60); ctx.line_to(lx - 320 - i*30, 1050 + i*60); ctx.set_line_width(6); col(ctx, '#ffffff', 0.6); ctx.stroke()
    ctx.restore(); return 'present'

def sh_door_voice(ctx, t, lt):                  # 28.5–31.0 дверь крупно, «мамин» голос
    z = 1.9 + 0.2*ease(lt/2.5)
    ctx.save(); cam(ctx, 540, 900, z); hall(ctx, t); ctx.restore()
    B.glow(ctx, 540, 900, 500, '#203040', 0.2)
    return 'present'

def sh_reach(ctx, t, lt):                       # 31.0–33.4 Лёша тянется к ручке
    z = 1.5 + 0.1*ease(lt/2.4)
    ctx.save(); cam(ctx, 600, 1180, z); hall(ctx, t)
    k = ease(lt/2.2); tR0 = (80, 190); tR1 = rel((700, 1118), 500, 1720, 1.25, LESHA_SH)
    shadow(ctx, 500, 1720, 160)
    put(ctx, C.draw_katya, 290, 1720, 1.2, emo('страх', letter=False, tL=(80, 60), tR=(100, 80)))
    put(ctx, C.draw_lesha, 500, 1720, 1.25, emo('спокойствие', tR=(lerp(tR0[0], tR1[0], k), lerp(tR0[1], tR1[1], k)), tL=(-80, 210), phone=False, lean=8*k, face=dict(look=(0.8, -0.2), mouth='M', brow=-0.6, pup=0.9)))
    ctx.restore(); return 'present'

def sh_eyes(ctx, t, lt):                        # 33.4–34.2 глаза Лёши крупно
    z = 4.2 + 0.4*lt
    ctx.save(); cam(ctx, 500, 1720 - 614*1.25 + 5, z); hall(ctx, t)
    put(ctx, C.draw_lesha, 500, 1720, 1.25, emo('страх', face=dict(look=(0.9, -0.3), mouth='X', brow=-1.2, pup=0.6), phone=False))
    ctx.restore(); return 'present'

def phone_ui(ctx, x, y, s, t, ring=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    if ring: ctx.rotate(math.sin(t*60)*0.02)
    rrect(ctx, -210, -420, 420, 840, 60); fill_stroke(ctx, '#15171e', 10)
    rrect(ctx, -186, -396, 372, 792, 44); ctx.set_source(B.grad(ctx, 0, -396, 0, 396, [(0, '#2a3a6a'), (1, '#0e1430')])); ctx.fill()
    setf(ctx, 26); t1 = 'входящий вызов'; tw = ctx.text_extents(t1).x_advance; ctx.move_to(-tw/2, -260); col(ctx, '#c8d0e8'); ctx.show_text(t1)
    ellipse(ctx, 0, -130, 86, 86, '#e0b870', 6); ellipse(ctx, 0, -150, 34, 38, '#f0c8a8', 4); ctx.arc(0, -70, 56, math.pi, 2*math.pi); col(ctx, '#7a4e32'); ctx.fill()
    setf(ctx, 72); t2 = 'Мама'; tw = ctx.text_extents(t2).x_advance; ctx.move_to(-tw/2, 40); col(ctx, '#ffffff'); ctx.show_text(t2)
    pul = 1 + 0.08*math.sin(t*10)
    for bx, c, ic in ((-110, '#e02a2a', 'x'), (110, '#22c04a', 'ok')):
        ctx.save(); ctx.translate(bx, 270); ctx.scale(pul, pul); ellipse(ctx, 0, 0, 56, 56, c, 5)
        ctx.rotate(2.4 if ic == 'x' else 0); rrect(ctx, -26, -9, 52, 18, 9); col(ctx, '#ffffff'); ctx.fill(); ctx.restore()
    ctx.restore()

def sh_phone(ctx, t, lt):                       # 39.6–41.6 телефон от первого лица
    ctx.save(); cam(ctx, 540, 1000, 1.3); hall(ctx, t); ctx.restore()
    col(ctx, '#000000', 0.45); ctx.paint()
    up = back_out(lt/0.35); y = lerp(1700, 980, up)
    phone_ui(ctx, 540, y, 1.0, t)
    for sx in (-1, 1):                                  # пальцы по бокам
        for k in range(3): ellipse(ctx, 540 + sx*222, y + 40 + k*80, 30, 34, '#f1c9a5', 6)
    ctx.move_to(300, 1920); ctx.curve_to(320, y + 500, 760, y + 500, 780, 1920); ctx.close_path(); fill_stroke(ctx, '#f1c9a5', 7)
    ctx.move_to(240, 1920); ctx.line_to(300, y + 640); ctx.line_to(780, y + 640); ctx.line_to(840, 1920); ctx.close_path(); fill_stroke(ctx, '#c0322e', 7)
    return 'present'

def sh_call(ctx, t, lt):                        # 41.6–45.8 Лёша слушает маму по телефону
    if lt < 2.1: z, cx, cy = 1.5, 500, 1180
    else: z, cx, cy = 2.5 + 0.1*ease((lt - 2.1)/2), 470, 1720 - 614*1.25 + 60
    ctx.save(); cam(ctx, cx, cy, z); hall(ctx, t)
    shadow(ctx, 470, 1720, 160)
    put(ctx, C.draw_lesha, 470 + 6*math.sin(t*1.3), 1720, 1.25, emo('страх', tR=(70, -40), tL=(30, 170), phone=True, tilt=10, lean=-3 + 3*math.sin(t*1.7), face=dict(look=(-0.4, 0.2), mouth='O', brow=-1.4, pup=0.5)))
    ctx.restore()
    if t < 43: B.glow(ctx, 540, 600, 500, '#a0c8ff', 0.08)
    return 'present'

def sh_who(ctx, t, lt):                         # 45.8–48.3 опускает телефон, смотрит на дверь
    k = ease(lt/1.0); z = 1.45 + 0.12*ease(lt/2.5)
    ctx.save(); cam(ctx, 560, 1160, z); hall(ctx, t)
    shadow(ctx, 330, 1720, 160)
    put(ctx, C.draw_lesha, 330, 1720, 1.25, emo('шёпот', 'lesha', t, tR=(lerp(60, 90, k), lerp(-10, 200, k)), tL=(-80, 210), phone=True, tilt=lerp(8, -4, k), face=dict(look=(0.9, -0.2), mouth=mouth_for('lesha', t, 'X'), brow=-1.3, pup=0.55)))
    ctx.restore(); return 'present'

def sh_silence(ctx, t, lt):                     # 48.3–50.0 тишина, таймер 23:11
    z = 1.0 + 0.05*lt
    ctx.save(); cam(ctx, 540, 1000, z); hall(ctx, t)
    put(ctx, C.draw_katya, 300, 1720, 1.15, emo('страх', letter=False, tL=(60, 60), tR=(80, 70)))
    put(ctx, C.draw_lesha, 420, 1720, 1.2, emo('страх', tL=(-150, 110), tR=(40, 120 + 4*math.sin(t*35)), phone=True, lean=-5, face=dict(look=(0.9, -0.1), mouth='X', brow=-1.4, pup=0.45)))
    ctx.restore(); return 'present'

def sh_handle(ctx, t, lt):                      # 50.0–52.3 ручка опускается сама
    z = 3.0 + 0.2*lt
    ctx.save(); cam(ctx, 680, 1110, z); hall(ctx, t, ease((lt - 0.2)/1.8)*0.9); ctx.restore()
    return 'present'

def sh_hide(ctx, t, lt):                        # 52.3–53.5 Катя прячется за Лёшу
    k = ease(lt/0.6); b = ease(lt/1.1)
    ctx.save(); cam(ctx, 460, 1240, 1.55 + 0.05*lt); hall(ctx, t, 0.8)
    put(ctx, C.draw_katya, lerp(260, 300, k), 1700, 1.2, emo('страх', letter=False, tL=(60, 40), tR=(90, 60), tilt=10))
    put(ctx, C.draw_lesha, lerp(520, 400, b), 1720, 1.25, emo('страх', tL=(-170, 120), tR=(110, 50), phone=False, lean=-12, walk=lt*7 if lt < 1.1 else None, wdir=-1,
        face=dict(look=(0.9, -0.2), mouth='O', brow=-1.6, pup=0.4)))
    ctx.restore(); return 'present'

def sh_box_floor(ctx, t, lt):                   # 53.5–56.0 коробка выползает из-под двери
    ctx.save(); cam(ctx, 540, 1560, 2.4 + 0.1*lt); hall(ctx, t, 0.8)
    k = ease(lt/2.2); jitter = 3*math.sin(t*40) if any(abs(t - s) < 0.12 for s in (54.0, 55.0)) else 0
    ctx.save(); ctx.rectangle(0, 1612, W, 400); ctx.clip()
    gift(ctx, 540 + jitter, lerp(1610, 1760, k), 0.75)
    ctx.restore()
    ctx.restore(); return 'present'

def sh_tag(ctx, t, lt):                         # 56.0–57.8 бирка крупно
    ctx.save(); cam(ctx, 580, 1730, 3.4 + 0.2*lt); hall(ctx, t, 0.8)
    jitter = 4*math.sin(t*50) if abs(t - 56.2) < 0.12 else 0
    gift(ctx, 500 + jitter, 1760, 0.75, tag=True); ctx.restore()
    return 'present'

def sh_open(ctx, t, lt):                        # 57.8–59.5 Катя тянет бант / крик Лёши
    if t < 58.3:
        ctx.save(); cam(ctx, 560, 1720 - 426*1.6 + 160, 2.3); hall(ctx, t, 0.8)
        put(ctx, C.draw_katya, 560, 1720, 1.6, emo('спокойствие', letter=False, tL=(-60, 140), tR=(60, 120 - 30*ease(lt/0.6)), face=dict(look=(0, 0.7), mouth='E', brow=-0.2, pup=1.0)))
        gift(ctx, 560, 1430, 0.6, open_k=ease(lt/0.7)*0.4)
        ctx.restore()
    else:
        z = 2.3*(1 + 0.3*ease((t - 58.3)/0.2))
        ctx.save(); cam(ctx, 450, 1720 - 614*1.25 + 80, z); hall(ctx, t, 0.8)
        put(ctx, C.draw_lesha, 450, 1720, 1.25, emo('крик', 'lesha', t, tL=(-120, 40), tR=(160, 60), phone=False, lean=10, sweat=True))
        ctx.restore()
    return 'present'

def sh_final(ctx, t, lt):                       # 59.3–61.0 стоп-кадр крика + надпись
    sh_open(ctx, 59.25, 59.25 - 57.8)
    col(ctx, '#000000', 0.6*ease(lt/0.25)); ctx.paint()
    a = ease(lt/0.3); ctx.push_group()
    B.glow(ctx, 540, 960, 700, '#6a0a14', 0.4)
    setf(ctx, 78)
    for i, ln in enumerate(('ПРОДОЛЖЕНИЕ', 'СЛЕДУЕТ…')):
        tw = ctx.text_extents(ln).x_advance; ctx.move_to(540 - tw/2, 820 + i*96); ctx.text_path(ln); ctx.set_line_width(10); col(ctx, '#000000'); ctx.stroke_preserve(); col(ctx, '#ffffff'); ctx.fill()
    s = back_out((lt - 0.15)/0.3); ctx.save(); ctx.translate(540, 1050); ctx.scale(s, s)
    setf(ctx, 48); txt = 'ЧАСТЬ 2 — В ПРОФИЛЕ'; tw = ctx.text_extents(txt).x_advance
    rrect(ctx, -tw/2 - 36, -46, tw + 72, 80, 40); col(ctx, '#e8202a'); ctx.fill(); ctx.move_to(-tw/2, 14); col(ctx, '#ffffff'); ctx.show_text(txt); ctx.restore()
    setf(ctx, 30); txt = 'КАК ВЫЖИТЬ В НОВОГОДНЮЮ НОЧЬ · ЧАСТЬ 1'; tw = ctx.text_extents(txt).x_advance; ctx.move_to(540 - tw/2, 1200); col(ctx, '#9aa0b4'); ctx.show_text(txt)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    return 'final'

SHOTS = [(0.0, 2.8, sh_glazok_face), (2.8, 5.3, sh_lesha_back), (5.3, 8.3, sh_lesha_fall), (8.3, 12.6, sh_flashback),
         (12.6, 14.8, sh_room), (14.8, 17.0, sh_tv), (17.0, 18.0, sh_kids_close), (18.0, 22.0, sh_rule1),
         (22.0, 24.0, sh_knock2), (24.0, 26.0, sh_katya_lock), (26.0, 28.5, sh_grab), (28.5, 31.0, sh_door_voice),
         (31.0, 33.4, sh_reach), (33.4, 34.2, sh_eyes), (34.2, 35.6, sh_glazok_face), (35.6, 39.6, sh_rule2),
         (39.6, 41.6, sh_phone), (41.6, 45.8, sh_call), (45.8, 48.3, sh_who), (48.3, 50.0, sh_silence),
         (50.0, 52.3, sh_handle), (52.3, 53.5, sh_hide), (53.5, 56.0, sh_box_floor), (56.0, 57.8, sh_tag),
         (57.8, 59.3, sh_open), (59.3, STORY_DUR + 5, sh_final)]

def frame(i):
    tvid = i/FPS; t = story(tvid)
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    for a, b, fn in SHOTS:
        if a <= t < b or (fn is sh_final and t >= a): break
    lt = t - a
    # камера: рывок 1.05→1 на склейке + тряска по HITS
    z = 1 + 0.05*(1 - ease(lt/0.25)); sx = sy = 0
    for h in HITS:
        if 0 <= t - h < 0.35:
            amp = 12*(1 - (t - h)/0.35); sx += math.sin(t*90)*amp; sy += math.cos(t*77)*amp
    for f in FEAR:
        if 0 <= t - f < 0.6:
            amp = 6*(1 - (t - f)/0.6); sx += math.sin(t*110)*amp; sy += math.cos(t*97)*amp
    ctx.save(); ctx.translate(W/2 + sx, H/2 + sy); ctx.scale(z, z); ctx.translate(-W/2, -H/2)
    kind = fn(ctx, t, lt)
    ctx.restore()
    if kind in ('present', 'flash'): particles(ctx, t)
    vignette(ctx)
    if kind == 'present' and not (39.6 <= t < 41.6): timer(ctx, t)
    if kind != 'final': sfx_words(ctx, t); subtitles(ctx, tvid)
    # белая вспышка 0.07 с на склейке; флешбэк — 3 кадра
    fl = 0.1 if any(abs(t - c) < 0.1 for c in CUT_FLASH) else 0.07
    if lt < fl and a > 0 and fn is not sh_final: col(ctx, '#ffffff', 0.85*(1 - lt/fl)); ctx.paint()
    s.flush()
    return bytes(s.get_data())

def render(out):
    from multiprocessing import Pool
    N = int(DUR*FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    with Pool(2) as pool:
        for k, b in enumerate(pool.imap(frame, range(N), chunksize=6)):
            p.stdin.write(b)
            if k % 150 == 0: print(f'{k}/{N}', flush=True)
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] != 'render':
        for a in sys.argv[1:]:
            i = int(float(a)*FPS); b = frame(i)
            arr = np.frombuffer(b, np.uint8).reshape(H, W, 4)
            cv2.imwrite(f'/tmp/ng_{i:04d}.png', arr[..., :3])
        print('ok')
    else:
        os.makedirs(os.path.join(HERE, '..', 'ep1'), exist_ok=True)
        render(os.path.join(HERE, '..', 'ep1', 'frames.mp4'))
