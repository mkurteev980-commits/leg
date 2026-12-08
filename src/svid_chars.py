import random
import math
"""«Свидетель» — cast: ты, сосед (форма / ночью), мама, Лиза. Same house style as «Подработка»."""
import cairo, math, numpy as np
from scene2 import OUT, hx, col, rot, ik, path, fill_stroke, poly, ellipse, rrect, setfont, chip
from scene3 import hand, face, frame_of, contact_shadow
from pilot_chars2 import tube, body_shade, sneaker, boot, legs, head_base, neck, shade, F

SK_A, SK_B, SK_C = '#f3cfb0', '#e9bd98', '#f0c8a6'

def flat(ctx, x, y, side, c):   # simple ballet flat / slipper
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1)
    ctx.move_to(-28, 2); ctx.curve_to(-28, -20, 30, -22, 44, -4); ctx.line_to(44, 4); ctx.close_path(); fill_stroke(ctx, c, 6)
    ctx.restore()

# ------------------------------------------------------------------ ТЫ (14)
def _feet(x, floor, a, b, st):
    """walk: st['walk'] = phase (rad); feet swing and lift"""
    w = st.get('walk')
    if w is None: return [(x + a, floor), (x + b, floor)]
    d = st.get('wdir', 1); out = []
    for i, off in enumerate((a, b)):
        p = w + (math.pi if i else 0)
        out.append((x + off + d*math.sin(p)*46, floor - max(0, -math.cos(p))*34))
    return out

def draw_ty(ctx, x, floor, st={}):
    hip = np.array([x, floor - 336 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 2), 256)
    legs(ctx, hip, _feet(x, floor, -36, 40, st), 164, '#3b4a6b', 54, 26, lambda c, a, b, s: sneaker(c, a, b, s, '#ffffff', '#d43b30', '#d43b30'), weight=1)
    poly(ctx, [sh - n*58 + u*6, sh + n*58 + u*6, sh + n*46 + u*56, sh - n*46 + u*56], '#1f8f8a', 6)   # hood
    neck(ctx, sh, u, n, 17, SK_A)
    bt = [hip - n*80, hip + n*80, sh + n*74, sh - n*74]
    body_shade(ctx, bt, '#26a39d')
    p0 = hip + u*34; poly(ctx, [p0 - n*60, p0 + n*60, p0 + n*48 + u*90, p0 - n*48 + u*90], '#1f8f8a', 5)
    # white chest stripe
    a, b = sh - u*70 - n*74, sh - u*70 + n*74
    ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(18); col(ctx, '#f4f1ea'); ctx.stroke()
    for sx in (-1, 1):
        aa = sh + n*sx*14 + u*6; bb = aa - u*90; ctx.move_to(*aa); ctx.line_to(*bb); ctx.set_line_width(4); col(ctx, '#f4f1ea'); ctx.stroke()
    sL, sR = sh - n*68, sh + n*68
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-96, 250))), 134, 128, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (60, 120))), 134, 128, -1)
    tube(ctx, [sL, eL, hL], 42, '#26a39d'); hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 24)
    tube(ctx, [sR, eR, hR], 42, '#26a39d')
    if st.get('torch', True):     # flashlight
        ctx.save(); ctx.translate(hR[0]+6, hR[1]-6); ctx.rotate(-0.5)
        rrect(ctx, -12, -60, 24, 70, 6); fill_stroke(ctx, '#3a3d48', 5); rrect(ctx, -16, -72, 32, 18, 5); fill_stroke(ctx, '#c8ced6', 4)
        ctx.restore()
    hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 24)
    head = sh + u*92
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', -4)))
    head_base(ctx, 54, 72, SK_A, 0.62)
    for k, (dx, dy) in enumerate(((-30, 26), (-38, 18), (-24, 16), (30, 26), (38, 18), (24, 16))):   # freckles
        ellipse(ctx, dx, dy, 2.6, 2.6, '#c8845c', 0, 0.8)
    face(ctx, dict(er=21, ex=23, ey=-8, iris='#4f8fbf', lid=0.12, lashes=False, bags=st.get('bags', True), bw=6, bc='#8a6a3a', my=42, mk=0.85, blush=False),
         F(**{**dict(look=(-0.5, -0.1), mouth='O', brow=-1.0, pup=0.8), **st.get('face', {})}))
    # light blond hair with a cowlick
    ctx.move_to(-60, -18); ctx.curve_to(-70, -100, 66, -110, 62, -22)
    ctx.curve_to(40, -58, 0, -62, -20, -50); ctx.curve_to(-36, -44, -50, -34, -60, -18); fill_stroke(ctx, '#e9c46a', 6)
    ctx.move_to(4, -86); ctx.curve_to(-4, -120, 30, -128, 24, -100); ctx.curve_to(20, -112, 8, -104, 4, -86); fill_stroke(ctx, '#e9c46a', 5)
    for a_, b_ in (((-40, -70), (-10, -56)), ((10, -78), (36, -60))):
        ctx.move_to(*a_); ctx.line_to(*b_); ctx.set_line_width(4); col(ctx, '#c9a043'); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ СОСЕД, капитан полиции
def sosed_head(ctx, st, night=False):
    head_base(ctx, 66, 86, SK_B, 0.84)
    ctx.move_to(-64, 26); ctx.curve_to(-58, 92, 58, 92, 64, 26); ctx.curve_to(40, 66, -40, 66, -64, 26); col(ctx, '#5a4a40', 0.22); ctx.fill()
    face(ctx, dict(er=17, ex=26, ey=-8, iris='#7d9aa8', lid=0.34, lashes=False, bags=False, bw=8, bc='#3a3028', my=50, mk=0.9, blush=False),
         F(**{**dict(look=(0.1, 0.05), mouth='S', brow=0.2, squint=0.12), **st.get('face', {})}))
    # neat short hair, grey temples, side part
    ctx.move_to(-68, -20); ctx.curve_to(-74, -104, 74, -104, 68, -20)
    ctx.curve_to(60, -52, 30, -62, 6, -60); ctx.curve_to(-26, -58, -56, -46, -68, -20); fill_stroke(ctx, '#3b302a', 6)
    for sx in (-1, 1):
        ctx.move_to(sx*64, -40); ctx.line_to(sx*66, -16); ctx.set_line_width(10); col(ctx, '#b9b4ad'); ctx.stroke()
    ctx.move_to(-20, -92); ctx.curve_to(-14, -76, -10, -66, -8, -60); ctx.set_line_width(3); col(ctx, '#6b5a4e'); ctx.stroke()
    if not night:
        poly(ctx, [(-76, -46), (76, -46), (66, -112), (-66, -112)], '#1f2f52', 6)          # police cap
        poly(ctx, [(-80, -46), (80, -46), (100, -30), (-60, -30)], '#121a2e', 6)
        ctx.rectangle(-76, -60, 152, 14); col(ctx, '#c0392b'); ctx.fill()
        ellipse(ctx, 0, -84, 14, 16, '#e3b23c', 4)

def draw_sosed(ctx, x, floor, st={}, night=False):
    hip = np.array([x, floor - 352 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 0), 330)
    pants = '#2e3340' if night else '#263a66'
    legs(ctx, hip, _feet(x, floor, -50, 50, st), 172, pants, 74, 40, lambda c, a, b, s: boot(c, a, b, s, '#141414'), weight=0)
    if not night:
        for k in (0, 1):
            pass
    neck(ctx, sh, u, n, 28, SK_B)
    top = '#3a404e' if night else '#2b4478'
    bt = [hip - n*104, hip + n*104, sh + n*112, sh - n*112]
    body_shade(ctx, bt, top)
    if night:
        # black turtleneck knit ribs + dirt stains
        for k in range(6):
            a, b = hip + u*(30 + k*45) - n*96, hip + u*(30 + k*45) + n*96
            ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(3); col(ctx, '#2c313c'); ctx.stroke()
        poly(ctx, [sh - n*40 + u*2, sh + n*40 + u*2, sh + n*34 + u*36, sh - n*34 + u*36], '#3a404e', 5)
        for dx, dy, r in ((-40, 80, 16), (50, 40, 12), (20, 140, 10)):
            p = hip + n*dx + u*dy; ellipse(ctx, p[0], p[1], r*1.4, r, '#5a4030', 0, 0.8)
    else:
        # uniform shirt: collar, tie, pockets, epaulets, badge
        for sx in (-1, 1):
            poly(ctx, [sh + n*sx*6, sh + n*sx*44, sh + n*sx*30 - u*46], '#3a5590', 5)
            pk = sh - u*120 + n*sx*56; rrect(ctx, pk[0]-32, pk[1]-26, 64, 56, 6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
            ctx.move_to(pk[0]-32, pk[1]-8); ctx.line_to(pk[0]+32, pk[1]-8); ctx.stroke()
            q = sh + n*sx*96 - u*6; rrect(ctx, q[0]-30, q[1]-10, 60, 20, 5); fill_stroke(ctx, '#1f2f52', 4)
            for k in range(3): ellipse(ctx, q[0] - 14 + k*14, q[1], 3.5, 3.5, '#e3b23c', 0)
        poly(ctx, [sh - u*4 + n*-10, sh - u*4 + n*10, sh - u*130 + n*12, sh - u*150, sh - u*130 + n*-12], '#1f2f52', 4)
        b = sh - u*110 + n*-56; ellipse(ctx, b[0], b[1]-34, 14, 16, '#e3b23c', 4)
        path(ctx, [hip - n*106 + u*12, hip + n*106 + u*12, hip + n*106 + u*38, hip - n*106 + u*38]); fill_stroke(ctx, '#121212', 5)
        bb = hip + u*25; rrect(ctx, bb[0]-20, bb[1]-13, 40, 26, 4); fill_stroke(ctx, '#c8ced6', 4)
    sL, sR = sh - n*100, sh + n*100
    sleeve = top
    if night and 'dph' in st:   # real digging cycle: drive in -> lift -> toss right -> back
        p = st['dph'] % 1.0
        K = [(0.0, -140, -290, -64), (0.30, -135, -115, -74), (0.50, -150, -330, -32), (0.62, -40, -430, -8), (0.78, 230, -440, -168), (1.0, -140, -290, -64 - 360)]
        for (p0, x0, y0, a0), (p1, x1, y1, a1) in zip(K, K[1:]):
            if p0 <= p <= p1:
                k = (p - p0)/(p1 - p0); k = k*k*(3 - 2*k)
                tx, ty, th = x0 + (x1 - x0)*k, y0 + (y1 - y0)*k, a0 + (a1 - a0)*k; break
        th = math.radians(th); d = np.array((math.cos(th), math.sin(th)))
        tip = np.array((x + tx, floor + ty)); gA = tip + d*290; gB = tip + d*450
        # shaft + blade
        ctx.save(); ctx.translate(*tip); ctx.rotate(th - math.pi/2)
        ctx.rectangle(-8, 30, 16, 470); fill_stroke(ctx, '#8a5a32', 5)
        rrect(ctx, -26, 490, 52, 18, 6); fill_stroke(ctx, '#6a4426', 4)
        poly(ctx, [(-42, 60), (42, 60), (36, -30), (0, -58), (-36, -30)], '#9aa3aa', 6)
        if 0.36 < p < 0.76:   # soil on the blade
            ellipse(ctx, 0, 10, 46, 30, '#5a4030', 5); ellipse(ctx, -12, 0, 14, 10, '#7a5a40', 0)
        ctx.restore()
        eL, hL = ik(sL, gA, 170, 162, 1)
        eR, hR = ik(sR, gB, 170, 162, -1)
        tube(ctx, [sL, eL, hL], 60, sleeve); tube(ctx, [sR, eR, hR], 60, sleeve)
        for h_, e_ in ((hL, eL), (hR, eR)):
            ctx.save(); ctx.translate(*h_); ctx.rotate(math.atan2(*(h_-e_)[::-1])); ellipse(ctx, 0, 0, 32, 28, '#1d1f26', 6); ctx.restore()
    elif night:   # holding a shovel diagonally
        dg = st.get('dig', 0)
        eL, hL = ik(sL, sh + np.array((-40, 200 + dg*60)), 170, 162, 1)
        eR, hR = ik(sR, sh + np.array((120 - dg*30, 60 + dg*110)), 170, 162, -1)
        ctx.save(); ctx.translate(*hR); ctx.rotate(1.95 + dg*0.35)
        ctx.rectangle(-8, -40, 16, 520); fill_stroke(ctx, '#8a5a32', 5)
        poly(ctx, [(-40, 470), (40, 470), (34, 580), (0, 610), (-34, 580)], '#9aa3aa', 6)
        ctx.move_to(-30, 520); ctx.line_to(30, 560); ctx.set_line_width(4); col(ctx, '#5a4030', 0.8); ctx.stroke()
        ctx.restore()
        tube(ctx, [sL, eL, hL], 60, sleeve); tube(ctx, [sR, eR, hR], 60, sleeve)
        for h_, e_ in ((hL, eL), (hR, eR)):     # dark gloves
            ctx.save(); ctx.translate(*h_); ctx.rotate(math.atan2(*(h_-e_)[::-1])); ellipse(ctx, 0, 0, 32, 28, '#1d1f26', 6); ctx.restore()
    else:
        eL, hL = ik(sL, sh + np.array((-120, 300)), 170, 162, 1)
        eR, hR = ik(sR, sh + np.array((80, 170)), 170, 162, -1)
        tube(ctx, [sL, eL, hL], 60, sleeve); tube(ctx, [sR, eR, hR], 60, sleeve)
        hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 30)
        ctx.save(); ctx.translate(hR[0]+10, hR[1]-30); rrect(ctx, -30, -20, 60, 44, 10); fill_stroke(ctx, '#f4f1ea', 5)   # coffee mug
        ctx.arc(34, 2, 14, -1.3, 1.3); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke(); ctx.restore()
        hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 30)
    head = sh + u*106
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 3)))
    sosed_head(ctx, st, night)
    ctx.restore()

# ------------------------------------------------------------------ МАМА (медсестра)
def draw_mama(ctx, x, floor, st={}):
    hip = np.array([x, floor - 350 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', -2), 286)
    legs(ctx, hip, _feet(x, floor, -34, 34, st), 172, '#7fb8c9', 54, 28, lambda c, a, b, s: flat(c, a, b, s, '#f4f1ea'), weight=0)
    neck(ctx, sh, u, n, 16, SK_C)
    bt = [hip - n*76, hip + n*76, sh + n*76, sh - n*76]
    body_shade(ctx, bt, '#7fb8c9')                     # scrubs
    poly(ctx, [sh - n*30, sh + n*30, sh - u*70], SK_C, 5)                       # V-neck
    pk = sh - u*96 + n*-44; rrect(ctx, pk[0]-26, pk[1]-20, 52, 44, 6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.rectangle(pk[0]-14, pk[1]-32, 6, 22); fill_stroke(ctx, '#d43b30', 2); ctx.rectangle(pk[0]-2, pk[1]-30, 6, 20); fill_stroke(ctx, '#2f63b8', 2)
    bd = sh - u*96 + n*48; rrect(ctx, bd[0]-28, bd[1]-16, 56, 34, 4); fill_stroke(ctx, '#ffffff', 3); ctx.rectangle(bd[0]-20, bd[1]-6, 18, 18); col(ctx, '#7fb8c9'); ctx.fill()
    # stethoscope
    ctx.move_to(*(sh + n*-26 + u*6)); ctx.curve_to(*(sh + n*-40 - u*80), *(sh + n*40 - u*80), *(sh + n*26 + u*6)); ctx.set_line_width(6); col(ctx, '#2a2d36'); ctx.stroke()
    c = sh - u*62; ctx.move_to(*c); ctx.line_to(*(c - u*70 + n*20)); ctx.stroke(); e = c - u*70 + n*20; ellipse(ctx, e[0], e[1], 14, 14, '#c8ced6', 4)
    sL, sR = sh - n*72, sh + n*72
    eL, hL = ik(sL, sh + np.array((-60, 220)), 140, 134, 1)
    eR, hR = ik(sR, sh + np.array((70, 230)), 140, 134, -1)
    tube(ctx, [sL, eL], 44, '#7fb8c9'); tube(ctx, [eL, hL], 38, SK_C, light=False)
    tube(ctx, [sR, eR], 44, '#7fb8c9'); tube(ctx, [eR, hR], 38, SK_C, light=False)
    ctx.save(); ctx.translate((hL[0]+hR[0])/2, (hL[1]+hR[1])/2 - 10); rrect(ctx, -60, -40, 120, 80, 10); fill_stroke(ctx, '#8a3a52', 5)   # handbag
    ctx.arc(0, -40, 36, math.pi, 0); ctx.set_line_width(7); col(ctx, OUT); ctx.stroke(); ctx.restore()
    hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 24); hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 24)
    head = sh + u*96
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 4)))
    ctx.move_to(-66, -20); ctx.curve_to(-74, -100, 74, -100, 66, -20); ctx.line_to(70, 44); ctx.line_to(-70, 44); ctx.close_path(); fill_stroke(ctx, '#7a3b22', 6)   # bob back
    head_base(ctx, 52, 72, SK_C, 0.6)
    face(ctx, dict(er=20, ex=22, ey=-8, iris='#6b8f4a', lid=0.28, lashes=True, bags=True, bw=4, bc='#5a2e1a', my=42, mk=0.9, blush=True),
         F(**{**dict(look=(0.4, 0.1), mouth='X', brow=-0.3), **st.get('face', {})}))
    ctx.move_to(-62, 30); ctx.curve_to(-70, -96, 70, -96, 62, 30); ctx.curve_to(50, -30, 30, -56, 0, -58); ctx.curve_to(-30, -56, -50, -30, -62, 30)   # auburn bob with bangs
    fill_stroke(ctx, '#8a4526', 6)
    ctx.move_to(-46, -40); ctx.curve_to(-20, -50, 20, -50, 46, -40); ctx.set_line_width(5); col(ctx, '#b0623a'); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ ЛИЗА (дочь соседа)
def draw_liza(ctx, x, floor, st={}):
    hip = np.array([x, floor - 330 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 3), 250)
    legs(ctx, hip, _feet(x, floor, -30, 34, st), 160, '#2d2a33', 48, 24, lambda c, a, b, s: boot(c, a, b, s, '#6b2b3a'), weight=1)
    # plaid skirt
    poly(ctx, [hip - n*80 + u*30, hip + n*80 + u*30, hip + n*100 - u*70, hip - n*100 - u*70], '#7d2a3a', 6)
    for k in range(-3, 4):
        a = hip + n*k*26 + u*30; b = hip + n*k*32 - u*70; ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(3); col(ctx, '#e3b23c', 0.6); ctx.stroke()
    neck(ctx, sh, u, n, 15, SK_A)
    bt = [hip - n*70 + u*30, hip + n*70 + u*30, sh + n*72, sh - n*72]
    body_shade(ctx, bt, '#f2e6c9')                   # cream knit sweater
    for k in range(5):
        a = sh - u*(40 + k*40) - n*60; b = sh - u*(40 + k*40) + n*60; ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(3); col(ctx, '#d9c9a2'); ctx.stroke()
    sL, sR = sh - n*66, sh + n*66
    eL, hL = ik(sL, sh + np.array((30, 150)), 130, 124, 1)        # arms hugging a notebook
    eR, hR = ik(sR, sh + np.array((-20, 140)), 130, 124, -1)
    tube(ctx, [sL, eL, hL], 40, '#f2e6c9'); tube(ctx, [sR, eR, hR], 40, '#f2e6c9')
    nb = sh - u*150; rrect(ctx, nb[0]-56, nb[1]-80, 112, 150, 8); fill_stroke(ctx, '#2f63b8', 5)
    rrect(ctx, nb[0]-30, nb[1]-40, 60, 30, 4); fill_stroke(ctx, '#ffffff', 3)
    hand(ctx, hL, 0.3, 23); hand(ctx, hR, 2.8, 23)
    head = sh + u*90
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', -6)))
    for sx in (-1, 1):   # two braids
        for k in range(4):
            ellipse(ctx, sx*58, 30 + k*34, 16, 20, '#2a1d18', 4)
        ellipse(ctx, sx*58, 30 + 4*34 - 8, 10, 8, '#d43b30', 3)
    head_base(ctx, 50, 70, SK_A, 0.58)
    face(ctx, dict(er=21, ex=22, ey=-8, iris='#5a4636', lid=0.2, lashes=True, bags=False, bw=5, bc='#2a1d18', my=42, mk=0.8, blush=True),
         F(**{**dict(look=(-0.7, 0.2), mouth='M', brow=-0.6), **st.get('face', {})}))
    ctx.move_to(-56, 10); ctx.curve_to(-66, -96, 66, -96, 56, 10); ctx.curve_to(46, -36, 20, -52, 0, -54); ctx.curve_to(-20, -52, -46, -36, -56, 10)
    fill_stroke(ctx, '#2a1d18', 6)
    ctx.move_to(0, -88); ctx.line_to(0, -54); ctx.set_line_width(3); col(ctx, '#4a362c'); ctx.stroke()
    rrect(ctx, -60, -40, 36, 12, 4); fill_stroke(ctx, '#d43b30', 3)        # hair clip
    # round glasses
    for sx in (-1, 1): ellipse(ctx, sx*22, -8, 27, 27, '#ffffff', 5, 0.05)
    ctx.move_to(-0+(-1)*-0, -10); ctx.move_to(-5, -10); ctx.line_to(5, -10); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.restore()

def lineup(out='Svidetel geroi.png'):
    Wd, Hd = 2700, 1500
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, Hd); g.add_color_stop_rgb(0, *hx('#1e2433')); g.add_color_stop_rgb(1, *hx('#12141c'))
    ctx.rectangle(0, 0, Wd, Hd); ctx.set_source(g); ctx.fill()
    for xx in range(0, Wd, 80):
        ctx.move_to(xx, 0); ctx.line_to(xx, Hd); ctx.set_line_width(1); col(ctx, '#ffffff', 0.04); ctx.stroke()
    floor = 1330
    ctx.move_to(0, floor+6); ctx.line_to(Wd, floor+6); ctx.set_line_width(3); col(ctx, '#ffffff', 0.15); ctx.stroke()
    setfont(ctx, 58); t = 'СВИДЕТЕЛЬ · ГЕРОИ'; ctx.move_to(Wd/2 - ctx.text_extents(t).x_advance/2, 110); col(ctx, '#ffffff'); ctx.show_text(t)
    cast = [(330, lambda c, x, f: draw_ty(c, x, f), 'ТЫ', '14 лет · видел всё из окна', '#26a39d'),
            (870, lambda c, x, f: draw_sosed(c, x, f), 'СОСЕД', 'капитан полиции · днём', '#5b8ff0'),
            (1410, lambda c, x, f: draw_sosed(c, x, f, night=True), 'СОСЕД', 'в 02:47 · с лопатой', '#ff5a5a'),
            (1930, lambda c, x, f: draw_mama(c, x, f), 'МАМА', 'медсестра · ночные смены', '#7fb8c9'),
            (2400, lambda c, x, f: draw_liza(c, x, f), 'ЛИЗА', 'его дочь · твоя одноклассница', '#e3b23c')]
    for x, fn, name, sub, c in cast:
        contact_shadow(ctx, x, floor - 2, 150, 0.4)
        fn(ctx, x, floor)
        chip(ctx, name, x, 205, 40, c)
        setfont(ctx, 28); tw = ctx.text_extents(sub).x_advance; ctx.move_to(x - tw/2, floor + 90); col(ctx, '#c9cbd6'); ctx.show_text(sub)
    surf.write_to_png(out)

if __name__ == '__main__':
    lineup(); print('ok')

# ------------------------------------------------------------------ ВОЛКОВ (пропавший, фото в газете)
SK_V = '#eab894'
def volkov_head(ctx, st={}):
    head_base(ctx, 64, 84, SK_V, 0.8)
    face(ctx, dict(er=16, ex=25, ey=-6, iris='#6b4a2e', lid=0.12, lashes=False, bags=True, bw=9, bc='#4a3426', my=46, mk=0.8, blush=True),
         F(**{**dict(look=(0.0, 0.05), mouth='X', brow=0.15, pup=1.1), **st.get('face', {})}))
    # beard + moustache
    ctx.new_path(); ctx.move_to(-64, 10); ctx.curve_to(-66, 70, -30, 98, 0, 100); ctx.curve_to(30, 98, 66, 70, 64, 10)
    ctx.curve_to(50, 40, 30, 60, 18, 58); ctx.curve_to(10, 50, -10, 50, -18, 58); ctx.curve_to(-30, 60, -50, 40, -64, 10); fill_stroke(ctx, '#5a3a26', 5)
    ctx.save(); ctx.move_to(-64, 10); ctx.curve_to(-66, 70, -30, 98, 0, 100); ctx.curve_to(30, 98, 66, 70, 64, 10); ctx.close_path(); ctx.clip()
    rnd = random.Random(4)
    for k in range(26):
        x0 = rnd.uniform(-58, 58); y0 = rnd.uniform(30, 92)
        ctx.move_to(x0, y0); ctx.line_to(x0 + rnd.uniform(-4, 4), y0 + 10); ctx.set_line_width(2.5); col(ctx, '#3a2418', 0.6); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.move_to(-30, 40); ctx.curve_to(-16, 30, 16, 30, 30, 40); ctx.curve_to(16, 36, -16, 36, -30, 40); fill_stroke(ctx, '#4a2e1e', 4)
    # knit beanie with a fold and ribs
    ctx.new_path(); ctx.move_to(-72, -36); ctx.curve_to(-80, -132, 80, -132, 72, -36); ctx.close_path(); fill_stroke(ctx, '#2f3a56', 6)
    ctx.save(); ctx.move_to(-72, -36); ctx.curve_to(-80, -132, 80, -132, 72, -36); ctx.close_path(); ctx.clip()
    for k in range(-6, 7): ctx.move_to(k*13, -130); ctx.line_to(k*12, -40); ctx.set_line_width(3); col(ctx, '#1f2840', 0.7); ctx.stroke()
    ctx.restore()
    rrect(ctx, -76, -58, 152, 30, 10); fill_stroke(ctx, '#3d4a6c', 5)
    for k in range(-5, 6): ctx.move_to(k*13, -56); ctx.line_to(k*13, -30); ctx.set_line_width(3); col(ctx, '#2a3450', 0.7); ctx.stroke()
    # a few hair strands from under the beanie
    for sx in (-1, 1):
        ctx.move_to(sx*66, -30); ctx.curve_to(sx*70, -14, sx*66, 0, sx*62, 6); ctx.set_line_width(9); col(ctx, '#5a3a26'); ctx.stroke()

def volkov_bust(ctx, cx, cy, s=1.0):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    # parka: shoulders, hood with fur trim, zipper, collar of a check shirt
    poly(ctx, [(-190, 260), (190, 260), (176, 140), (120, 96), (60, 84), (-60, 84), (-120, 96), (-176, 140)], '#5e6b3a', 7)
    for sx in (-1, 1):
        ctx.move_to(sx*150, 150); ctx.curve_to(sx*140, 190, sx*150, 230, sx*160, 260); ctx.set_line_width(4); col(ctx, '#3e4a26'); ctx.stroke()
    ctx.new_path(); ctx.move_to(-110, 98); ctx.curve_to(-120, 60, 120, 60, 110, 98); ctx.curve_to(60, 120, -60, 120, -110, 98); fill_stroke(ctx, '#c9b48a', 6)
    rnd = random.Random(8)
    for k in range(18): ellipse(ctx, rnd.uniform(-100, 100), rnd.uniform(78, 108), 7, 5, '#a8946a', 0, 0.8)
    poly(ctx, [(-34, 100), (0, 150), (34, 100), (20, 92), (-20, 92)], '#b8423a', 5)
    for k in range(3): ctx.move_to(-30 + k*20, 96); ctx.line_to(-16 + k*20, 140); ctx.set_line_width(3); col(ctx, '#7a2a24'); ctx.stroke()
    ctx.move_to(0, 150); ctx.line_to(0, 260); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    rrect(ctx, -8, 160, 16, 26, 4); fill_stroke(ctx, '#c8ced6', 3)
    ctx.rectangle(-26, 50, 52, 50); fill_stroke(ctx, SK_V, 6)
    ctx.translate(0, -20); volkov_head(ctx)
    ctx.restore()
