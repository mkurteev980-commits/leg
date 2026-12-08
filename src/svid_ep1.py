"""«СВИДЕТЕЛЬ» — серия 1. 1080x1920 @30, cairo. Timeline from svid_tl.py (voice-driven)."""
import cairo, math, sys, os, subprocess, random, numpy as np
from scene2 import SKIN, OUT, hx, col, ease, path, fill_stroke, poly, ellipse, rrect, setfont, cap_word, chip
from scene3 import hand
import svid_chars as C
import svid_bg as _B0
_B0.NO_SHOVEL = True
import svid_bg3 as B
import svid_tl as TL
from svid_tl import T, TE

W, H, FPS = 1080, 1920, 30
N = TL.N
TOT = TL.TOTAL
EV = TL.END_VOICE

BG = {}
def bg(name):
    if name not in BG: BG[name] = getattr(B, name)(finish=False)[0]
    return BG[name]
BLUR = {}
def blurred(name, k=10):
    if name not in BLUR:
        sm = cairo.ImageSurface(cairo.FORMAT_RGB24, W//k, H//k); c = cairo.Context(sm); c.scale(1/k, 1/k); c.set_source_surface(bg(name)); c.paint()
        big = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(big); c.scale(k, k); c.set_source_surface(sm); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint()
        BLUR[name] = big
    return BLUR[name]

def cam(ctx, z, c):
    hw, hh = W/2/z, H/2/z
    c = (min(max(c[0], hw), W - hw), min(max(c[1], hh), H - hh))
    ctx.translate(W/2, H/2); ctx.scale(z, z); ctx.translate(-c[0], -c[1])
def paint(ctx, name):
    ctx.set_source_surface(bg(name), 0, 0); ctx.paint()
def lerp(a, b, k): return a + (b - a)*k
def cl(x): return max(0.0, min(1.0, x))
def pop(t, t0, d=0.25): return max(0.02, ease(cl((t - t0)/d), 'b')) if t >= t0 else 0.02

def text(ctx, t, x, y, size, c, center=True):
    setfont(ctx, size); tw = ctx.text_extents(t).x_advance
    ctx.move_to(x - tw/2 if center else x, y); col(ctx, c); ctx.show_text(t); return tw

def blink(t, per=3.1, off=0.0):
    d = (t + off) % per
    return [0.5, 1, 1, 0.5][int(d*30)] if d < 4/30 else 0
def mouth(v, t):
    a = TL.amp(v, t)
    if a < 0.06: return 'M' if a > 0.025 else 'X'
    return ('A' if a > 0.4 else 'O' if a > 0.22 else 'E') if int(t*30) % 3 else 'E'
def br(t, off=0): return 3*math.sin((t + off)*2.7)

def person(ctx, fn, x, floor, st, s=1.0):
    ctx.save(); ctx.translate(x, floor); ctx.scale(s, s); ctx.translate(-x, -floor); fn(ctx, x, floor, st); ctx.restore()
def sosed(night):
    return lambda c, x, fl, st: C.draw_sosed(c, x, fl, st, night=night)

# ------------------------------------------------------------------ props
def bag(ctx, x, y, s=1.0, a=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s)
    ctx.move_to(-60, 0); ctx.curve_to(-70, -70, -30, -100, -10, -96); ctx.line_to(-16, -120); ctx.line_to(14, -120); ctx.line_to(10, -96)
    ctx.curve_to(40, -100, 72, -60, 60, 0); ctx.curve_to(40, 24, -40, 24, -60, 0); fill_stroke(ctx, '#15161c', 5)
    ctx.move_to(-30, -60); ctx.curve_to(-20, -30, -26, -10, -36, 4); ctx.set_line_width(3); col(ctx, '#3a3d4a'); ctx.stroke()
    ellipse(ctx, 26, -50, 10, 22, '#4a4e5e', 0, 0.6)
    ctx.restore()

def soil(ctx, t, t0, x, y, n=10, seed=1):
    rnd = random.Random(seed); u = t - t0
    if u < 0 or u > 0.7: return
    for k in range(n):
        vx = rnd.uniform(-160, 160); vy = rnd.uniform(-420, -200)
        px = x + vx*u; py = y + vy*u + 900*u*u
        ellipse(ctx, px, py, rnd.uniform(4, 9), rnd.uniform(3, 7), '#5a4030', 0)

def binocular_mask(ctx):
    ctx.save(); ctx.identity_matrix()
    ctx.push_group(); col(ctx, '#050608'); ctx.paint(); ctx.set_operator(cairo.OPERATOR_CLEAR)
    for cx in (330, 750): ctx.new_path(); ctx.arc(cx, 900, 330, 0, 2*math.pi); ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER); ctx.pop_group_to_source(); ctx.paint()
    for cx in (330, 750):
        g = cairo.RadialGradient(cx, 900, 250, cx, 900, 332); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.85)
        ctx.new_path(); ctx.arc(cx, 900, 332, 0, 2*math.pi); ctx.set_source(g); ctx.fill()
    ctx.move_to(100, 1360); ctx.line_to(980, 1360); ctx.set_line_width(4); col(ctx, '#ff3b30', 0.0); ctx.stroke()
    ctx.restore()

def torch_beam(ctx, x, y, tx, ty, a=0.28):
    g = cairo.LinearGradient(x, y, tx, ty); g.add_color_stop_rgba(0, 1, 0.95, 0.7, a); g.add_color_stop_rgba(1, 1, 0.95, 0.7, 0)
    d = np.array([tx - x, ty - y]); n = np.array([-d[1], d[0]])/np.linalg.norm(d)
    path(ctx, [(x + n[0]*10, y + n[1]*10), (tx + n[0]*170, ty + n[1]*170), (tx - n[0]*170, ty - n[1]*170), (x - n[0]*10, y - n[1]*10)]); ctx.set_source(g); ctx.fill()

def pov_hands(ctx, lx, ly, rx, ry, sleeve='#26a39d'):
    for (x, y, s) in ((lx, ly, -1), (rx, ry, 1)):
        a = np.array([x + s*120, 2050]); b = np.array([x, y])
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(150); col(ctx, OUT); ctx.stroke()
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(138); col(ctx, sleeve); ctx.stroke()
        ctx.move_to(*(a + np.array([s*-30, 0]))); ctx.line_to(*(b + np.array([s*-30, 30]))); ctx.set_line_width(20); col(ctx, '#000000', 0.2); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        hand(ctx, (x, y - 40), math.atan2(y - 40 - 2050, x - a[0]), 60)

# ------------------------------------------------------------------ shots   (ctx, t, lt)
def room_ty(ctx, t, st=None, dark=False):
    paint(ctx, 'room')
    s = dict(tilt=-4 + 2*math.sin(t*1.3), drop=br(t), tR=(70, 110), tL=(-90, 250),
             face=dict(look=(-0.8, -0.3), mouth='X', brow=-0.9, pup=0.7, blink=blink(t)))
    if st: s.update(st)
    if not dark: torch_beam(ctx, 650, 1300, 430, 820)
    person(ctx, C.draw_ty, 600, 1830, s)

def in_window(ctx, t):
    ctx.save(); ctx.rectangle(300, 340, 470, 740); ctx.clip()
    glow(ctx, 470, 1000, 160, '#ffd98a', 0.35)
    p = (t*0.9) % 1
    person(ctx, sosed(True), 470, 1060, dict(dph=p, lean=dig_lean(p), drop=12 if p < 0.4 else 4, tilt=8, face=dict(look=(0.2, 0.7), mouth='S', brow=0.4, squint=0.2)), 0.26)
    ellipse(ctx, 420, 1062, 40, 8, '#2a1c14', 0); ctx.restore()
def sh_open(ctx, t, lt):
    z = 1.0 + 0.025*lt; cam(ctx, z, (560, 1060)); paint(ctx, 'room'); in_window(ctx, t)
    s_ = dict(tilt=-4 + 2*math.sin(t*1.3), drop=br(t), tR=(70, 110), tL=(-90, 250), face=dict(look=(-0.8, -0.3), mouth='X', brow=-0.9, pup=0.7, blink=blink(t)))
    torch_beam(ctx, 650, 1300, 430, 820); person(ctx, C.draw_ty, 760, 1830, s_)
def sh_clock(ctx, t, lt):
    cam(ctx, 3.0 + 0.08*lt, (150, 1135)); paint(ctx, 'room')
    if int(t*2) % 2: ctx.rectangle(60, 1100, 190, 80); col(ctx, '#ff3b30', 0.08); ctx.fill()

DIG_RATE = 0.9
def dig_lean(p):
    return 14 if p < 0.32 else 10 if p < 0.55 else -6 if p < 0.82 else 4
def yard_sosed(ctx, t, dig=True, sc=0.46, st=None):
    paint(ctx, 'yard')
    p = (t*DIG_RATE) % 1
    s = dict(dph=p, lean=dig_lean(p), drop=12 if p < 0.4 else 4, tilt=8 if p < 0.55 else -2,
             face=dict(look=(-0.4, 0.6) if p < 0.6 else (0.4, 0.2), mouth='S', brow=0.4, squint=0.2, blink=blink(t, 3.7))) if dig else \
        dict(dig=0, lean=-2, tilt=6, face=dict(look=(0.2, 0.7), mouth='S', brow=0.4, squint=0.2, blink=blink(t, 3.7)))
    if st: s.update(st)
    person(ctx, sosed(True), 660, 1600, s, sc)
    if dig:
        n = math.floor(t*DIG_RATE)
        for m in (n - 1, n):
            t0 = (m + 0.76)/DIG_RATE
            soil(ctx, t, t0, 660 + sc*230, 1600 - sc*440, 12, m + 50)
            if 0 <= t - (m + 0.3)/DIG_RATE < 0.35: soil(ctx, t, (m + 0.3)/DIG_RATE, 660 - sc*135, 1600 - sc*115, 5, m + 90)

def sh_binoc(ctx, t, lt):
    sway = 14*math.sin(t*2.1)
    cam(ctx, 2.0 + 0.06*lt, (560 + sway, 1380 + 8*math.cos(t*1.7))); yard_sosed(ctx, t)
    binocular_mask(ctx)
def sh_dig(ctx, t, lt):
    cam(ctx, 1.25 + 0.04*lt, (600, 1290)); yard_sosed(ctx, t)
def sh_sosed_mid(ctx, t, lt):
    cam(ctx, 2.7 + 0.05*lt, (650, 1330)); yard_sosed(ctx, t, dig=False, st=dict(face=dict(look=(-0.3, 0.2), mouth='X', brow=0.5, squint=0.25, blink=blink(t, 3.7))))

def sh_idcard(ctx, t, lt):
    ctx.set_source_surface(blurred('yard'), 0, 0); ctx.paint(); col(ctx, '#05060c', 0.45); ctx.paint()
    s = pop(t, T(3) + 1.82, 0.3)*(1 + 0.02*lt)
    ctx.translate(540, 900); ctx.scale(s, s); ctx.rotate(-0.04)
    rrect(ctx, -420, -270, 840, 540, 26); fill_stroke(ctx, '#8a1f24', 8)
    rrect(ctx, -400, -250, 390, 500, 16); fill_stroke(ctx, '#f2efe6', 5); rrect(ctx, 10, -250, 390, 500, 16); fill_stroke(ctx, '#f2efe6', 5)
    rrect(ctx, -360, -200, 220, 280, 10); fill_stroke(ctx, '#c9d6e8', 5)
    ctx.save(); ctx.rectangle(-360, -200, 220, 280); ctx.clip(); ctx.translate(-250, -40); ctx.scale(0.95, 0.95)
    C.sosed_head(ctx, dict(face=dict(look=(0, 0), mouth='X', brow=0.3, squint=0.1)), night=False); ctx.restore()
    text(ctx, 'МВД РОССИИ', -250, 150, 30, '#8a1f24'); ctx.new_path(); ellipse(ctx, -250, 205, 34, 34, '#e3b23c', 5)
    text(ctx, 'УДОСТОВЕРЕНИЕ', 205, -170, 30, '#2a2a2a')
    for i, (l, v) in enumerate((('Фамилия', 'СОКОЛОВ'), ('Имя', 'ГЛЕБ'), ('Звание', 'КАПИТАН'), ('Должность', 'УЧАСТКОВЫЙ'))):
        text(ctx, l, 205, -100 + i*84, 20, '#8a8f99'); text(ctx, v, 205, -66 + i*84, 36, '#d43b30' if v == 'КАПИТАН' else '#1d1f26')

def sh_hole(ctx, t, lt):
    cam(ctx, 3.3 + 0.06*lt, (585, 1520)); paint(ctx, 'yard')
    person(ctx, sosed(True), 720, 1600, dict(dig=0.2, lean=-14, tilt=12, face=dict(look=(-0.5, 0.8), mouth='X', brow=0.5, squint=0.3)), 0.46)
    t0 = T(4) + 0.25; u = cl((t - t0)/0.45)
    bag(ctx, 585, lerp(1440, 1548, ease(u, 'i')), 0.32*(1 - 0.25*u), 0.3*u)
    if t > t0 + 0.45: soil(ctx, t, t0 + 0.45, 585, 1540, 14, 7)

def sh_lookup(ctx, t, lt):
    cam(ctx, 3.0 + 0.1*lt, (660, 1290)); paint(ctx, 'yard')
    k = ease(cl(lt/0.6), 'o')
    person(ctx, sosed(True), 660, 1600, dict(dig=0, lean=-2, tilt=lerp(6, -10, k), face=dict(look=(lerp(0.2, 0.0, k), lerp(0.7, -1.0, k)), mouth='X', brow=lerp(0.4, -0.2, k), squint=0.35, blink=0)), 0.46)
def sh_window_pov(ctx, t, lt):
    cam(ctx, 4.2 + 0.3*lt, (690, 668)); paint(ctx, 'yard')
    ctx.save(); ctx.rectangle(648, 628, 84, 78); ctx.clip(); ctx.rectangle(648, 628, 84, 78); col(ctx, '#ffe7a8'); ctx.fill()
    person(ctx, C.draw_ty, 690, 845, dict(tR=(70, 40), tL=(-90, 250), face=dict(look=(0.2, 0.6), mouth='O', brow=-1.2, pup=0.6)), 0.25)
    glow(ctx, 700, 668, 22, '#ffffff', 0.8); ctx.restore()

def glow(ctx, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 1, x, y, r); g.add_color_stop_rgba(0, *hx(c), a); g.add_color_stop_rgba(1, *hx(c), 0)
    ctx.rectangle(x - r, y - r, 2*r, 2*r); ctx.set_source(g); ctx.fill()

CLICK = TE(6) - 0.05
def sh_click(ctx, t, lt):
    ctx.set_source_surface(blurred('room', 8), 0, 0); ctx.paint()
    on = t < CLICK
    if not on: col(ctx, '#02030a', 0.75); ctx.paint()
    else: torch_beam(ctx, 560, 760, 560, -200, 0.35)
    ctx.save(); ctx.translate(560, 980 + 4*math.sin(t*20)*(1 if on else 0)); ctx.rotate(-0.08)
    rrect(ctx, -60, -260, 120, 420, 30); fill_stroke(ctx, '#3a3a44', 7)          # torch body
    rrect(ctx, -82, -330, 164, 90, 20); fill_stroke(ctx, '#5a5a66', 7)
    ellipse(ctx, 0, -330, 70, 18, '#fff6cc' if on else '#555a66', 5)
    if on: glow(ctx, 0, -330, 160, '#fff1c4', 0.7)
    for k in range(5): ctx.move_to(-60, -200 + k*40); ctx.line_to(60, -200 + k*40); ctx.set_line_width(3); col(ctx, '#000000', 0.25); ctx.stroke()
    press = ease(cl((t - (CLICK - 0.18))/0.18), 'i') if t < CLICK + 0.1 else 1 - ease(cl((t - CLICK - 0.1)/0.15), 'o')
    rrect(ctx, -18, -150 + 6*press, 36, 46, 10); fill_stroke(ctx, '#d43b30', 5)   # button
    ctx.restore()
    # hand wrapped around the torch + thumb
    ctx.save(); ctx.translate(560, 1000)
    rrect(ctx, -110, -60, 220, 260, 80); fill_stroke(ctx, SKIN, 7)
    for k in range(3): ctx.move_to(-110, 0 + k*55); ctx.line_to(-40, 10 + k*55); ctx.set_line_width(4); col(ctx, OUT, 0.6); ctx.stroke()
    ctx.restore()
    ctx.save(); ctx.translate(590, 860 + 30*press); ctx.rotate(-0.25)
    rrect(ctx, -34, -90, 68, 150, 32); fill_stroke(ctx, SKIN, 7); ellipse(ctx, 0, -66, 18, 14, '#f7d9c4', 0)
    ctx.restore()
    ctx.move_to(480, 1950); ctx.line_to(540, 1180); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(190); col(ctx, OUT); ctx.stroke()
    ctx.move_to(480, 1950); ctx.line_to(540, 1180); ctx.set_line_width(176); col(ctx, '#26a39d'); ctx.stroke(); ctx.set_line_cap(cairo.LINE_CAP_BUTT)
def sh_torch(ctx, t, lt):
    dark = t >= CLICK
    cam(ctx, 2.1 + 0.05*lt, (610, 1270))
    room_ty(ctx, t, dict(face=dict(look=(-0.2, -0.1), mouth='O' if dark else 'X', brow=-1.2, pup=0.5, blink=0 if t < CLICK + 0.3 else blink(t))), dark=dark)
    if dark:
        ctx.save(); ctx.identity_matrix(); col(ctx, '#03040a', 0.72); ctx.paint(); ctx.restore()

def kitchen_scene(ctx, t, z, c):
    cam(ctx, z, c); paint(ctx, 'kitchen')
    k = ease(cl((t - (T(7) - 0.2))/1.3), 'o'); wlk = k < 0.98
    mx = lerp(-160, 360, k)
    person(ctx, C.draw_mama, mx, 1820, dict(drop=abs(math.sin(t*8))*14 if wlk else br(t), walk=t*8 if wlk else None, tilt=4 + 3*math.sin(t*1.1), face=dict(look=(0.5, 0.1), mouth=mouth('mama', t), brow=-0.2, blink=blink(t, 2.9))))
    person(ctx, C.draw_ty, 820, 1850, dict(drop=br(t, 1), torch=False, tilt=-6, tR=(60, 230), tL=(-80, 240),
                                            face=dict(look=(-0.8, 0.0), mouth='X', brow=-1.0, pup=0.75, blink=blink(t, 3.3, 1))))
def sh_kitchen(ctx, t, lt): kitchen_scene(ctx, t, 1.05 + 0.03*lt, (560, 1180))
def sh_mama_cu(ctx, t, lt): kitchen_scene(ctx, t, 2.2 + 0.05*lt, (380, 1180))
def sh_calendar(ctx, t, lt):
    cam(ctx, 3.4 + 0.15*lt, (180, 425)); paint(ctx, 'kitchen')
    ctx.save(); ctx.translate(180, 395)
    rrect(ctx, -80, -85, 160, 228, 4); fill_stroke(ctx, '#ffffff', 3); ctx.rectangle(-80, -85, 160, 36); col(ctx, '#d43b30'); ctx.fill()
    text(ctx, 'ОКТЯБРЬ', 0, -60, 16, '#ffffff')
    for i, d in enumerate(('ПН', 'ВТ', 'СР', 'ЧТ', 'ПТ', 'СБ', 'ВС')): text(ctx, d, -66 + i*22, -36, 7, '#d43b30' if i > 4 else '#8a8f99')
    for day in range(1, 32):
        k = day + 1; r, c = k//7, k % 7; x, y = -66 + c*22, -16 + r*24
        hit = day == 14
        text(ctx, str(day), x, y, 12 if hit else 10, '#d43b30' if hit or c > 4 else '#2a2a2a')
    p = 0.5 + 0.5*math.sin(t*8); x, y = -66 + (15 % 7)*22, -16 + (15//7)*24 - 4
    ctx.new_path(); ctx.arc(x, y, 11 + 1.5*p, 0, 2*math.pi); ctx.set_line_width(2.5); col(ctx, '#ff2a2a', 0.7 + 0.3*p); ctx.stroke()
    ctx.save(); ctx.translate(-34, 122); ctx.rotate(-0.06)
    ctx.select_font_face('Caveat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(18); ctx.move_to(-8, 0); col(ctx, '#d43b30'); ctx.show_text('Глеб 19:00')
    ctx.restore(); ctx.restore()

def missing_man(ctx, cx, cy, s=1.0):
    """photo portrait: Андрей Волков, 34 — dark beanie, short beard, glasses, olive parka"""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    poly(ctx, [(-140, 200), (140, 200), (120, 110), (50, 70), (-50, 70), (-120, 110)], '#5e6b3a', 6)          # parka
    poly(ctx, [(-50, 70), (0, 130), (50, 70)], '#d8cfb8', 5)                                                     # collar / shirt
    ctx.rectangle(-26, 30, 52, 50); fill_stroke(ctx, SKIN, 5)                                                    # neck
    ellipse(ctx, 0, -40, 78, 92, SKIN, 6)                                                                         # head
    for sx in (-1, 1): ellipse(ctx, sx*78, -30, 14, 20, SKIN, 5)
    ctx.new_path(); ctx.move_to(-70, -10); ctx.curve_to(-70, 60, -30, 70, 0, 70); ctx.curve_to(30, 70, 70, 60, 70, -10)
    ctx.curve_to(50, 20, 20, 30, 0, 26); ctx.curve_to(-20, 30, -50, 20, -70, -10); fill_stroke(ctx, '#4a3426', 5)  # beard
    ctx.new_path(); ctx.move_to(-84, -60); ctx.curve_to(-90, -150, 90, -150, 84, -60); ctx.close_path(); fill_stroke(ctx, '#2f3a52', 6)   # beanie
    rrect(ctx, -88, -78, 176, 28, 10); fill_stroke(ctx, '#3e4c6a', 5)
    for sx in (-1, 1):
        ellipse(ctx, sx*30, -30, 14, 14, '#ffffff', 4); ellipse(ctx, sx*30 + 2, -28, 6, 6, '#3a2a20', 0)
        ctx.new_path(); ctx.arc(sx*30, -30, 24, 0, 2*math.pi); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.move_to(-6, -30); ctx.line_to(6, -30); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(-14, 30); ctx.curve_to(-4, 36, 4, 36, 14, 30); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.restore()

def grip_hand(ctx, x, y, side, front):
    """POV hand holding the sheet's side edge: palm/fingers behind (front=False), thumb over the paper (front=True)"""
    if not front:
        a = (x + side*260, 2080)
        ctx.move_to(*a); ctx.line_to(x + side*40, y + 120); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(170); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(156); col(ctx, '#26a39d'); ctx.stroke()
        ctx.move_to(a[0] - side*40, a[1]); ctx.line_to(x + side*10, y + 140); ctx.set_line_width(22); col(ctx, '#5fd0c4', 0.6); ctx.stroke()
        ctx.set_line_cap(cairo.LINE_CAP_BUTT)
        rrect(ctx, x + side*40 - 80, y + 70, 160, 40, 14); fill_stroke(ctx, '#1f8f8a', 6)                   # cuff
        ctx.save(); ctx.translate(x + side*20, y); ctx.rotate(side*-0.15)
        rrect(ctx, -70, -70, 140, 160, 55); fill_stroke(ctx, SKIN, 7)                                         # palm
        for k in range(4):                                                                                    # fingertips peeking past the edge
            ctx.save(); ctx.translate(-side*58, -50 + k*34); rrect(ctx, -side*26 - 22, -14, 44, 28, 13); fill_stroke(ctx, SKIN, 5); ctx.restore()
        ctx.restore()
    else:
        ctx.save(); ctx.translate(x - side*30, y - 30); ctx.rotate(side*0.5)
        rrect(ctx, -26, -70, 52, 120, 26); fill_stroke(ctx, SKIN, 7)                                          # thumb on the front
        ellipse(ctx, 0, -46, 15, 18, '#f7d9c4', 0); ctx.new_path(); ctx.move_to(-16, -20); ctx.line_to(16, -20); ctx.set_line_width(3); col(ctx, OUT, 0.5); ctx.stroke()
        ctx.restore()

def sh_paper(ctx, t, lt):
    ctx.set_source_surface(blurred('kitchen'), 0, 0); ctx.paint()
    y = 980 + 6*math.sin(t*2) + (1 - ease(cl((t - T(10))/0.45), 'b'))*1150
    rot = 0.03 + 0.01*math.sin(t*1.7)
    def at(px, py):   # paper-local -> screen
        c, s_ = math.cos(rot), math.sin(rot); return 540 + px*c - py*s_, y + px*s_ + py*c
    hl, hr = at(-430, 300), at(430, 300)
    grip_hand(ctx, *hl, -1, False); grip_hand(ctx, *hr, 1, False)
    ctx.save(); ctx.translate(540, y); ctx.rotate(rot)
    rrect(ctx, -430, -520, 860, 1040, 8); fill_stroke(ctx, '#f2efe6', 6)
    text(ctx, 'ВЕЧЕРНИЙ ГОРОД', 0, -440, 56, '#1d1f26'); ctx.move_to(-400, -415); ctx.line_to(400, -415); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    text(ctx, '№ 41 · 14 октября', 0, -380, 24, '#8a8f99')
    k = cl((t - T(10) - 0.9)/0.2)
    ctx.save(); ctx.translate(0, -290); ctx.scale(1 + 0.15*(1 - k) if k > 0 else 1, 1 + 0.15*(1 - k) if k > 0 else 1)
    text(ctx, 'ПРОПАЛ ЧЕЛОВЕК', 0, 0, 84, '#d43b30'); ctx.restore()
    rrect(ctx, -380, -230, 300, 360, 6); fill_stroke(ctx, '#c9d3dc', 5)
    ctx.save(); ctx.rectangle(-380, -230, 300, 360); ctx.clip(); C.volkov_bust(ctx, -230, 10, 1.22); ctx.restore()
    rrect(ctx, -380, -230, 300, 360, 6); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    text(ctx, 'ВОЛКОВ', -30, -190, 40, '#1d1f26', center=False); text(ctx, 'Андрей, 34 года', -30, -148, 28, '#1d1f26', center=False)
    for i, ln in enumerate(('Ушёл из дома', '12 октября', 'и не вернулся.', 'Тёмная шапка,', 'зелёная куртка.')):
        text(ctx, ln, -30, -96 + i*40, 26, '#4a4a52', center=False)
    text(ctx, 'Последний раз его видели', 0, 230, 34, '#1d1f26'); text(ctx, 'во дворе дома 12…', 0, 280, 34, '#d43b30')
    for i in range(4):
        ctx.move_to(-380, 340 + i*40); ctx.line_to(380 - (i % 2)*120, 340 + i*40); ctx.set_line_width(10); col(ctx, '#bdb8aa'); ctx.stroke()
    ctx.restore()
    grip_hand(ctx, *hl, -1, True); grip_hand(ctx, *hr, 1, True)

def landing_ty(ctx, t, x, walk=False):
    bob = abs(math.sin(t*9))*14 if walk else br(t)
    sw_ = 50*math.sin(t*9) if walk else 0
    person(ctx, C.draw_ty, x, 1840, dict(drop=bob, torch=False, walk=t*9 if walk else None, tilt=-6 + (4*math.sin(t*9) if walk else 0), tR=(80 + sw_, 230), tL=(-80 - sw_, 240),
                                         face=dict(look=(0.8, 0.3), mouth='X', brow=-0.8, pup=0.8, blink=blink(t, 3.0))))
def sh_landing(ctx, t, lt):
    cam(ctx, 1.05 + 0.02*lt, (540, 1150)); paint(ctx, 'landing')
    x = lerp(-150, 330, ease(cl(lt/1.4), 'o')); landing_ty(ctx, t, x, walk=lt < 1.4)
def sh_trail(ctx, t, lt):
    k = ease(cl(lt/2.6), 'io')
    cam(ctx, 2.5, (lerp(1000, 760, k), lerp(1700, 1430, k))); paint(ctx, 'landing')

def liza_st(t, look=(-0.7, 0.1), speak=True):
    return dict(drop=br(t, 2), tilt=-6 + 3*math.sin(t*1.7), face=dict(look=look, mouth=mouth('liza', t) if speak else 'M', brow=-0.9, pup=0.75, blink=blink(t, 2.6, 0.5)))
def door23_open(ctx, k):
    if k <= 0.01: return
    x0, x1, y0, y1 = 100, 390, 590, 1555
    w = (x1 - x0)*k
    ctx.rectangle(x0, y0, w, y1 - y0); col(ctx, '#2a1e18'); ctx.fill()
    glow(ctx, x0 + w/2, 1100, 260, '#ffd98a', 0.25*k)
    ctx.save(); ctx.rectangle(x0 + w, y0, x1 - x0 - w, y1 - y0); ctx.clip(); ctx.set_source_surface(bg('landing'), 0, 0); ctx.paint(); ctx.restore()
    ctx.move_to(x0 + w, y0); ctx.line_to(x0 + w, y1); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
def sh_two(ctx, t, lt):
    cam(ctx, 1.3 + 0.03*lt, (480, 1260)); paint(ctx, 'landing')
    k = ease(cl(lt/1.0), 'o'); wlk = k < 0.98
    st_ = liza_st(t, (0.8, 0.1)); st_.update(walk=t*8 if wlk else None, drop=abs(math.sin(t*8))*12 if wlk else br(t, 2))
    door23_open(ctx, 1 - ease(cl((lt - 1.0)/0.5), 'io') if lt > 1.0 else ease(cl(lt/0.3), 'o'))
    person(ctx, C.draw_liza, lerp(210, 300, k), 1830, st_)
    landing_ty(ctx, t, 720)
def sh_liza_cu(ctx, t, lt, look=(0.6, 0.1)):
    cam(ctx, 2.5 + 0.06*lt, (260, 1160)); paint(ctx, 'landing')
    person(ctx, C.draw_liza, 250, 1830, liza_st(t, look))
def sh_liza_scared(ctx, t, lt): sh_liza_cu(ctx, t, lt, (1.0, -0.1))

def door_open(ctx, k, inside=None):
    x0, x1, y0, y1 = 642, 972, 588, 1552
    w = (x1 - x0)*k
    ctx.rectangle(x1 - w, y0, w, y1 - y0); col(ctx, '#0b0c10'); ctx.fill()
    if inside: inside(ctx)
    # door leaf swinging inward (hinge on the right): a thin panel strip
    if k < 0.98:
        ctx.save(); ctx.rectangle(x0, y0, x1 - x0 - w, y1 - y0); ctx.clip()
        ctx.set_source_surface(bg('landing'), 0, 0); ctx.paint(); ctx.restore()
        ctx.move_to(x1 - w, y0); ctx.line_to(x1 - w, y1); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
    g = cairo.LinearGradient(0, y1, 0, y1 + 120); g.add_color_stop_rgba(0, 0, 0, 0, 0.35*k); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.rectangle(x1 - w - 40, y1, w + 80, 120); ctx.set_source(g); ctx.fill()

SKRIP = T(16) + 0.35
def sh_door(ctx, t, lt):
    cam(ctx, 1.9 + 0.08*lt, (807, 1080)); paint(ctx, 'landing')
    k = 0.08*cl((t - SKRIP)/0.4) + 0.22*cl((t - SKRIP - 1.2)/1.2)
    door_open(ctx, k)
    if t < SKRIP + 0.3:   # handle turns
        a = 0.6*cl((t - SKRIP + 0.4)/0.3); ctx.save(); ctx.translate(752, 1130); ctx.rotate(a); rrect(ctx, -8, -4, 52, 14, 6); fill_stroke(ctx, '#c8ced6', 3); ctx.restore()

def gleb_inside(t, z_eye=False):
    def f(ctx):
        k = ease(cl((t - T(17) - 0.1)/1.2), 'o')
        ctx.save()
        if k < 0.35: ctx.rectangle(642, 588, 330, 964); ctx.clip()
        st = dict(drop=br(t), tilt=4 + 2*math.sin(t*0.8), face=dict(look=(-0.15, 0.15), mouth=mouth('gleb', t), brow=0.6, squint=0.25 + 0.15*cl((t - T(17) - 2)/0.4), blink=blink(t, 4.3)))
        st['walk'] = t*7 if 0.02 < k < 0.97 else None
        if st['walk'] is not None: st['drop'] = abs(math.sin(t*7))*12
        person(ctx, sosed(False), 810, lerp(1560, 1700, k), st, lerp(0.98, 1.12, k))
        ctx.restore()
    return f
def sh_gleb(ctx, t, lt):
    k = ease(cl((t - T(17) - 2.0)/1.2), 'io')
    cam(ctx, lerp(1.9, 3.4, k), (810, lerp(1000, 840, k))); paint(ctx, 'landing')
    door_open(ctx, 0.85, gleb_inside(t))

def sh_end(ctx, t, lt):
    col(ctx, '#0b0b10'); ctx.paint()
    a = cl(lt/0.4)
    ctx.push_group()
    text(ctx, 'ПРОДОЛЖЕНИЕ СЛЕДУЕТ…', 540, 820, 64, '#ffffff')
    rrect(ctx, 300, 890, 480, 90, 14); col(ctx, '#d43b30'); ctx.fill()
    text(ctx, 'СЕРИЯ 2 — СКОРО', 540, 952, 44, '#ffffff')
    text(ctx, 'СВИДЕТЕЛЬ · СЕРИЯ 1', 540, 1080, 34, '#8e8e9e')
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# (start, end, fn, chip)
NIGHT, YARD, KIT, LAND = ('НОЧЬ · 02:47', '#26a39d'), ('ДВОР · 02:47', '#ff5a5a'), ('УТРО · 07:30', '#e3b23c'), ('ПЛОЩАДКА · 5 ЭТАЖ', '#8a8f5a')
SHOTS = [
    (0, 2.86, sh_open, NIGHT),
    (2.86, T(1), sh_clock, None),
    (T(1), T(2), sh_binoc, None),
    (T(2), T(3), sh_dig, YARD),
    (T(3), T(3) + 1.82, sh_sosed_mid, YARD),
    (T(3) + 1.82, T(4), sh_idcard, None),
    (T(4), T(5), sh_hole, None),
    (T(5), T(5) + 1.15, sh_lookup, None),
    (T(5) + 1.15, T(6), sh_window_pov, None),
    (T(6), T(7) - 0.2, sh_torch, NIGHT),
    (T(7) - 0.2, T(8) + 0.1, sh_kitchen, KIT),
    (T(8) + 0.1, T(9), sh_mama_cu, KIT),
    (T(9), T(10), sh_calendar, None),
    (T(10), T(11), sh_paper, None),
    (T(11), T(12), sh_landing, LAND),
    (T(12), T(13), sh_trail, None),
    (T(13), T(14), sh_two, LAND),
    (T(14), T(15), sh_liza_cu, None),
    (T(15), T(16), sh_liza_scared, None),
    (T(16), T(17), sh_door, None),
    (T(17), EV + TL.END_HOLD, sh_gleb, None),
    (EV + TL.END_HOLD, TOT + 1, sh_end, None),
]
CUTS = [s for s, _, _, _ in SHOTS[1:]]

# sound words + camera hits:  (t, word, x, y, angle)
DIG_T = [(m + 0.3)/0.9 for m in range(int(T(1)*0.9), int(T(3)*0.9) + 1)]
WORDS = [(T(2) + 0.25, 'ХРУСТ', 300, 520, -0.12), (T(2) + 1.5, 'ХРУСТ', 760, 600, 0.1),
         (T(4) + 0.68, 'ШУРХ!', 560, 560, -0.08), (CLICK, 'ЩЁЛК', 540, 560, -0.1),
         (SKRIP, 'СКРИП…', 560, 480, 0.06), (EV + 0.15, 'ТУК-ТУК', 540, 520, -0.05)]
HITS = [(T(2) + 0.25, 10), (T(2) + 1.5, 10), (T(4) + 0.68, 16), (CLICK, 22), (SKRIP, 14), (EV + 0.15, 18), (EV + 0.9, 30)]

def sound_word(ctx, t):
    for (t0, w, x, y, a) in WORDS:
        if t0 <= t < t0 + 0.8:
            s = pop(t, t0, 0.18); al = cl((t0 + 0.8 - t)/0.2)
            ctx.push_group(); ctx.translate(x, y); ctx.rotate(a); ctx.scale(s, s)
            setfont(ctx, 130); tw = ctx.text_extents(w).x_advance; ctx.move_to(-tw/2, 45); ctx.text_path(w)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(24); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#f6c21c'); ctx.fill()
            ctx.pop_group_to_source(); ctx.paint_with_alpha(al)

def caption(ctx, t):
    pg = None
    for p in TL.PAGES:
        if p[0] <= t < p[1]: pg = p
    if not pg: return
    lines = pg[2]; size = 78
    setfont(ctx, size); sp0 = ctx.text_extents('  ').x_advance*1.05
    mw = max(sum(ctx.text_extents(w).x_advance for w, _, _ in L) + sp0*(len(L) - 1) for L in lines)
    if mw > 990: size *= 990/mw
    y0 = 1560 - (len(lines) - 1)*size*0.5
    for li, L in enumerate(lines):
        setfont(ctx, size); sp = ctx.text_extents('  ').x_advance*1.05
        wid = [ctx.text_extents(w).x_advance for w, _, _ in L]
        x = W/2 - (sum(wid) + sp*(len(L) - 1))/2
        for (w, ts, key), ww in zip(L, wid):
            c = '#8e8e9e' if t < ts else ('#ff2a2a' if key else '#ffffff')
            sc = 1 + 0.1*max(0, 1 - (t - ts)/0.13) if t >= ts else 1
            ctx.save(); ctx.translate(x + ww/2, y0 + li*size*1.06); ctx.scale(sc, sc); cap_word(ctx, w, -ww/2, 0, size, c); ctx.restore()
            x += ww + sp

def title(ctx, t):
    if t > 2.9: return
    a = cl((2.9 - t)/0.3)
    ctx.push_group()
    s = pop(t, 0.05, 0.35)
    ctx.translate(540, 470); ctx.scale(s, s); ctx.rotate(-0.04)
    rnd = random.Random(5)
    for k in range(14):   # red paint splash behind
        ellipse(ctx, rnd.uniform(-380, 380), rnd.uniform(-70, 60), rnd.uniform(60, 150), rnd.uniform(30, 70), '#c81e24', 0, 0.95)
    for k in range(7):
        x = rnd.uniform(-330, 330); h = rnd.uniform(60, 170); ctx.rectangle(x, 30, 14, h); col(ctx, '#c81e24'); ctx.fill(); ellipse(ctx, x + 7, 30 + h, 10, 12, '#c81e24', 0)
    setfont(ctx, 150); tw = ctx.text_extents('СВИДЕТЕЛЬ').x_advance; sc = min(1, 900/tw); ctx.save(); ctx.scale(sc, sc)
    ctx.move_to(-tw/2, 52); ctx.text_path('СВИДЕТЕЛЬ'); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(22); col(ctx, '#121116'); ctx.stroke_preserve(); col(ctx, '#ffffff'); ctx.fill(); ctx.restore()
    rrect(ctx, -140, 110, 280, 84, 10); fill_stroke(ctx, '#e0262b', 5)
    text(ctx, 'ЧАСТЬ 1', 0, 168, 50, '#ffffff')
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

TMP = {}
def render(ctx, t):
    i = 0
    for j, (s_, e_, f_, c_) in enumerate(SHOTS):
        if s_ <= t < e_: i = j; break
    else: i = len(SHOTS) - 1
    s_, e_, f_, c_ = SHOTS[i]; D = 0.22
    if i > 0 and t - s_ < D and f_ is not sh_end and SHOTS[i-1][2] is not sh_click and f_ is not sh_click:
        if 'a' not in TMP: TMP['a'] = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        a = TMP['a']; ca = cairo.Context(a); render_shot(ca, SHOTS[i-1], t)
        render_shot(ctx, SHOTS[i], t, base=a, k=(t - s_)/D)
    else: render_shot(ctx, SHOTS[i], t)
    overlays(ctx, t, SHOTS[i])

def render_shot(ctx, shot, t, base=None, k=1.0):
    s, e, fn, ch = shot; lt = t - s
    if base is not None: ctx.push_group()
    sx = sy = 0.0
    for (h0, amp_) in HITS:
        d = t - h0
        if 0 <= d < 0.35:
            q = (1 - d/0.35)**2; r = random.Random(int(t*30)); sx += r.uniform(-1, 1)*amp_*q; sy += r.uniform(-1, 1)*amp_*q
    kick = 1 + 0.04*max(0, 1 - lt/0.3)**2 if fn is not sh_end else 1
    ctx.save(); ctx.translate(W/2 + sx, H/2 + sy); ctx.scale(kick, kick); ctx.translate(-W/2, -H/2)
    col(ctx, '#000000'); ctx.paint(); fn(ctx, t, lt); ctx.restore(); ctx.identity_matrix()
    if base is not None:
        pat = ctx.pop_group(); ctx.set_source_surface(base, 0, 0); ctx.paint(); ctx.set_source(pat); ctx.paint_with_alpha(ease(min(1, k), 'io'))

def overlays(ctx, t, shot):
    s, e, fn, ch = shot; lt = t - s
    if fn is not sh_end:
        if ch and t > 2.9: chip(ctx, ch[0], W/2, 225, 38, ch[1])
        sound_word(ctx, t); caption(ctx, t); title(ctx, t)
        if EV + 0.9 <= t < EV + TL.END_HOLD:
            u = (t - EV - 0.9)/(TL.END_HOLD - 0.9); col(ctx, '#d0101a', 0.5*(1 - u)); ctx.paint(); col(ctx, '#000000', u); ctx.paint()

def render_old(ctx, t):
    cur = None
    for s, e, fn, ch in SHOTS:
        if s <= t < e: cur = (s, e, fn, ch); break
    if cur is None: cur = SHOTS[-1]
    s, e, fn, ch = cur
    lt = t - s
    # shake
    sx = sy = 0.0
    for (h0, amp_) in HITS:
        d = t - h0
        if 0 <= d < 0.35:
            k = (1 - d/0.35)**2; r = random.Random(int(t*30)); sx += r.uniform(-1, 1)*amp_*k; sy += r.uniform(-1, 1)*amp_*k
    kick = 1 + 0.05*max(0, 1 - lt/0.25)**2 if fn is not sh_end else 1
    ctx.save(); ctx.translate(W/2 + sx, H/2 + sy); ctx.scale(kick, kick); ctx.translate(-W/2, -H/2)
    fn(ctx, t, lt); ctx.restore(); ctx.identity_matrix()
    if fn is not sh_end:
        if ch and t > 2.9: chip(ctx, ch[0], W/2, 225, 38, ch[1])
        sound_word(ctx, t); caption(ctx, t); title(ctx, t)
        if s > 0 and lt < 0.07: col(ctx, '#ffffff', 0.55*(1 - lt/0.07)); ctx.paint()
        if EV + 0.9 <= t < EV + TL.END_HOLD:   # final hit: red flash then black
            u = (t - EV - 0.9)/(TL.END_HOLD - 0.9); col(ctx, '#d0101a', 0.5*(1 - u)); ctx.paint(); col(ctx, '#000000', u); ctx.paint()

def main():
    only = [float(x) for x in sys.argv[1:]]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ff = None
    if not only:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', 'svid_tmp.mp4'], stdin=subprocess.PIPE)
    frames = [int(x*FPS) for x in only] if only else range(N)
    for f in frames:
        ctx = cairo.Context(surf); col(ctx, '#000000'); ctx.paint(); render(ctx, f/FPS); surf.flush()
        if only: surf.write_to_png(f'sv_{f:04d}.png')
        else: ff.stdin.write(bytes(surf.get_data()))
    if ff:
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.replace('svid_tmp.mp4', 'svid_video.mp4')

if __name__ == '__main__':
    main()
