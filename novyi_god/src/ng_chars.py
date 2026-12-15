"""«Как выжить в новогоднюю ночь» — герои: Лёша (12), Катя (6), Дед Мороз (варианты А/Б/В), мама, папа.
Тот же домашний стиль, что «Свидетель» / «Подработка» (pycairo)."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src'))
import cairo, numpy as np
from scene2 import OUT, hx, col, ik, path, fill_stroke, poly, ellipse, ellipse_path, rrect, setfont, chip
from scene3 import hand, face, frame_of, contact_shadow, sweat
from pilot_chars2 import tube, body_shade, sneaker, boot, legs, head_base, neck, shade, F

SK_L, SK_K, SK_M, SK_P = '#f1c9a5', '#f6d3b6', '#f0c8a8', '#e4b28e'

def _feet(x, floor, a, b, st):
    w = st.get('walk')
    if w is None: return [(x + a, floor), (x + b, floor)]
    d = st.get('wdir', 1); out = []
    for i, off in enumerate((a, b)):
        p = w + (math.pi if i else 0)
        out.append((x + off + d*math.sin(p)*40, floor - max(0, -math.cos(p))*30))
    return out

def sock(ctx, x, y, side, c='#9a3a3a'):            # шерстяной носок (дома)
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1)
    ctx.move_to(-24, 4); ctx.line_to(-24, -30); ctx.line_to(10, -30); ctx.curve_to(16, -12, 40, -14, 42, 4); ctx.close_path(); fill_stroke(ctx, c, 6)
    for k in range(3): ctx.move_to(-22, -24 + k*8); ctx.line_to(8, -24 + k*8); ctx.set_line_width(3); col(ctx, '#f4f1ea', 0.8); ctx.stroke()
    ctx.restore()

def bunny_slipper(ctx, x, y, side):
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1)
    ellipse(ctx, 8, -12, 34, 18, '#f7d9e3', 5)
    for dx in (0, 14):
        ctx.save(); ctx.translate(18 + dx, -26); ctx.rotate(-0.5 + dx*0.02); ellipse(ctx, 0, -14, 7, 17, '#f7d9e3', 4); ellipse(ctx, 0, -14, 3, 10, '#f08aa8', 0); ctx.restore()
    ellipse(ctx, 30, -14, 3, 3, OUT, 0); ellipse(ctx, 40, -8, 4, 3, '#f08aa8', 0)
    ctx.restore()

def knit_pattern(ctx, a, b, n, c, size=9):
    """полоса снежинок/оленей-зигзагов на свитере вдоль отрезка a-b"""
    for k in range(n):
        p = a + (b - a)*(k + 0.5)/n
        for ang in (0, math.pi/3, 2*math.pi/3):
            ctx.move_to(p[0] - math.cos(ang)*size, p[1] - math.sin(ang)*size); ctx.line_to(p[0] + math.cos(ang)*size, p[1] + math.sin(ang)*size)
            ctx.set_line_width(3); col(ctx, c); ctx.stroke()

# ============================================================== ЛЁША (12)
def draw_lesha(ctx, x, floor, st={}):
    hip = np.array([x, floor - 300 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', -2), 226)
    legs(ctx, hip, _feet(x, floor, -32, 36, st), 146, '#6f7682', 50, 24, lambda c, a, b, s: sock(c, a, b, s, '#3d6fa8'), weight=1)
    # треники: лампасы
    neck(ctx, sh, u, n, 16, SK_L)
    bt = [hip - n*72 + u*10, hip + n*72 + u*10, sh + n*70, sh - n*70]
    body_shade(ctx, bt, '#c0322e')                                   # красный новогодний свитер
    a = sh - u*58 - n*66; b = sh - u*58 + n*66
    ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(30); col(ctx, '#f4f1ea'); ctx.stroke()
    knit_pattern(ctx, a, b, 6, '#c0322e', 8)
    for k in range(3):                                               # резинка свитера
        p = hip + u*(14 + k*7); ctx.move_to(*(p - n*70)); ctx.line_to(*(p + n*70)); ctx.set_line_width(3); col(ctx, '#8f2422'); ctx.stroke()
    for sx in (-1, 1):                                               # складки
        p = hip + u*60 + n*sx*30; ctx.move_to(*p); ctx.curve_to(*(p + u*20 + n*sx*8), *(p + u*34), *(p + u*44 - n*sx*6)); ctx.set_line_width(3); col(ctx, '#8f2422'); ctx.stroke()
    poly(ctx, [sh - n*34 + u*2, sh + n*34 + u*2, sh + n*30 - u*14, sh - n*30 - u*14], '#f4f1ea', 5)   # горловина
    sL, sR = sh - n*64, sh + n*64
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-90, 210))), 118, 112, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (84, 200))), 118, 112, -1)
    tube(ctx, [sL, eL, hL], 40, '#c0322e'); tube(ctx, [sR, eR, hR], 40, '#c0322e')
    for h_, e_ in ((hL, eL), (hR, eR)):
        d = (h_ - e_)/np.linalg.norm(h_ - e_); c = h_ - d*14
        ctx.move_to(*(c - np.array([-d[1], d[0]])*20)); ctx.line_to(*(c + np.array([-d[1], d[0]])*20)); ctx.set_line_width(10); col(ctx, '#f4f1ea'); ctx.stroke()
    if st.get('phone', True):
        ctx.save(); ctx.translate(hR[0] + 4, hR[1] - 16); ctx.rotate(0.15); rrect(ctx, -18, -34, 36, 64, 6); fill_stroke(ctx, '#22252e', 5)
        rrect(ctx, -13, -28, 26, 50, 3); col(ctx, '#7fd0ff', 0.9); ctx.fill(); ctx.restore()
    hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 22, st.get('hL', 'fist')); hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 22)
    head = sh + u*88
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 3)))
    # большие уши, круглая голова
    head_base(ctx, 56, 66, SK_L, 0.7)
    for sx in (-1, 1): ellipse(ctx, sx*58, 6, 16, 22, SK_L, 5)
    face(ctx, {**dict(er=22, ex=24, ey=-4, iris='#7a5230', lid=0.1, lashes=False, bags=False, bw=6, bc='#3a2416', my=40, mk=0.85, blush=True), **st.get('sp', {})},
         F(**{**dict(look=(0.4, 0.0), mouth='O', brow=-0.9, pup=0.75), **st.get('face', {})}))
    # тёмно-каштановые волосы: косая чёлка на глаз + вихры на макушке
    ctx.move_to(-62, -6); ctx.curve_to(-74, -98, 70, -104, 62, -10); ctx.curve_to(56, -36, 40, -40, 30, -34)
    ctx.curve_to(10, -26, -24, -30, -44, -16); ctx.curve_to(-52, -10, -58, -8, -62, -6); fill_stroke(ctx, '#4a2c1a', 6)
    for dx, h_ in ((-20, 30), (4, 38), (26, 28)):
        ctx.move_to(dx - 12, -78); ctx.curve_to(dx - 6, -78 - h_, dx + 8, -78 - h_, dx + 14, -76); fill_stroke(ctx, '#4a2c1a', 5)
    ctx.move_to(-30, -64); ctx.curve_to(-10, -54, 10, -50, 30, -52); ctx.set_line_width(4); col(ctx, '#6e4428'); ctx.stroke()
    if st.get('sweat'): sweat(ctx, 50, -40)
    ctx.restore()

# ============================================================== КАТЯ (6)
def draw_katya(ctx, x, floor, st={}):
    hip = np.array([x, floor - 190 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 3), 150)
    legs(ctx, hip, _feet(x, floor, -22, 26, st), 90, '#f2b8c8', 40, 18, bunny_slipper, weight=0)
    for k in range(3):                                                # пижамные штанишки: зайчики-горошки
        pass
    neck(ctx, sh, u, n, 12, SK_K)
    bt = [hip - n*60 + u*6, hip + n*60 + u*6, sh + n*54, sh - n*54]
    body_shade(ctx, bt, '#f7c9d6')                                     # пижама с зайцами
    rnd = random.Random(6)
    ctx.save(); path(ctx, bt); ctx.clip()
    for k in range(7):
        p = hip + u*rnd.uniform(20, 140) + n*rnd.uniform(-48, 48)
        ellipse(ctx, p[0], p[1], 9, 8, '#ffffff', 2); ellipse(ctx, p[0]-4, p[1]-12, 3, 7, '#ffffff', 2); ellipse(ctx, p[0]+4, p[1]-12, 3, 7, '#ffffff', 2)
    ctx.restore()
    for k in range(3):                                                 # пуговки
        p = sh - u*(30 + k*36); ellipse(ctx, p[0], p[1], 6, 6, '#ffffff', 3)
    poly(ctx, [sh - n*36, sh + n*2, sh - n*20 - u*24], '#ffffff', 4); poly(ctx, [sh + n*36, sh - n*2, sh + n*20 - u*24], '#ffffff', 4)
    sL, sR = sh - n*52, sh + n*52
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-30, 110))), 74, 70, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (30, 116))), 74, 70, -1)
    tube(ctx, [sL, eL, hL], 32, '#f7c9d6'); tube(ctx, [sR, eR, hR], 32, '#f7c9d6')
    if st.get('letter', True):                                         # письмо Деду Морозу
        c = (hL + hR)/2; ctx.save(); ctx.translate(c[0], c[1] - 18); ctx.rotate(-0.12)
        ctx.rectangle(-46, -32, 92, 64); fill_stroke(ctx, '#fbf7ea', 4)
        for k in range(4): ctx.move_to(-34, -16 + k*12); ctx.line_to(30 - (k == 3)*24, -16 + k*12); ctx.set_line_width(2.5); col(ctx, '#4a7ad0'); ctx.stroke()
        ctx.move_to(14, 18); ctx.curve_to(10, 8, 26, 6, 24, 16); ctx.curve_to(30, 6, 42, 12, 26, 26); ctx.close_path(); col(ctx, '#e8404a'); ctx.fill()
        ctx.restore()
    hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 17); hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 17)
    head = sh + u*86
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', -7)))
    # два пышных хвостика высоко, с красными резинками-шариками
    for sx in (-1, 1):
        ctx.save(); ctx.translate(sx*64, -54); ctx.rotate(sx*0.5)
        for k, r in enumerate((26, 30, 24)): ellipse(ctx, sx*k*14, -10 + k*14, r, r*0.9, '#c98a4a', 5)
        ctx.restore(); ellipse(ctx, sx*56, -48, 10, 10, '#e03a3a', 4)
    head_base(ctx, 60, 64, SK_K, 0.78)
    face(ctx, {**dict(er=25, ex=25, ey=0, iris='#3f7fc0', lid=0.0, lashes=True, bags=False, bw=5, bc='#9a6030', my=40, mk=0.7, blush=True), **st.get('sp', {})},
         F(**{**dict(look=(-0.3, -0.2), mouth='E', brow=-0.4, pup=1.0, blush=0.7), **st.get('face', {})}))
    if st.get('tears'):
        for sx in (-1, 1):
            for k in range(2):
                ctx.move_to(sx*(18 + k*12), 22); ctx.curve_to(sx*(20 + k*12), 50, sx*(14 + k*12), 70, sx*(18 + k*12), 96)
                ctx.set_line_width(7); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, '#6bc6ff', 0.85); ctx.stroke()
    if st.get('sweat'): sweat(ctx, 54, -30, 0.8)
    # чёлка ровная, с проборчиком
    ctx.move_to(-62, -4); ctx.curve_to(-70, -92, 70, -92, 62, -4); ctx.curve_to(58, -30, 40, -34, 30, -30); ctx.line_to(-30, -30)
    ctx.curve_to(-40, -34, -58, -30, -62, -4); fill_stroke(ctx, '#c98a4a', 6)
    for k in range(5): ctx.move_to(-30 + k*15, -30); ctx.line_to(-28 + k*15, -46); ctx.set_line_width(3); col(ctx, '#a06a32'); ctx.stroke()
    ctx.restore()

# ============================================================== ДЕД МОРОЗ
def creepy_smile(ctx, my, w=46, gums=False):
    ctx.move_to(-w, my - 10); ctx.curve_to(-w*0.5, my + 26, w*0.5, my + 26, w, my - 10); ctx.curve_to(w*0.4, my + 6, -w*0.4, my + 6, -w, my - 10)
    fill_stroke(ctx, '#f6f1e2', 5)
    for k in range(-4, 5):                                             # зубы
        xx = k*w*0.2; ctx.move_to(xx, my + 2 - abs(k)*1.6); ctx.line_to(xx, my + 18 - abs(k)*3); ctx.set_line_width(2.5); col(ctx, '#6b6050'); ctx.stroke()
    if gums: ctx.move_to(-w*0.8, my - 3); ctx.curve_to(-w*0.3, my + 6, w*0.3, my + 6, w*0.8, my - 3); ctx.set_line_width(3); col(ctx, '#b04050'); ctx.stroke()

def ded_head(ctx, st, var='A'):
    skin = {'A': '#efd2c4', 'B': '#f3ead8', 'C': '#d9dde4'}[var]
    coat = {'A': '#b3201f', 'B': '#8e2a26', 'C': '#1f4f9a'}[var]
    fur = '#f7f5ef' if var != 'B' else '#e6dcc4'
    head_base(ctx, 62, 80, skin, 0.8)
    if var == 'B':                                                     # пластиковая маска: блик и шов
        ellipse(ctx, -24, -40, 20, 10, '#ffffff', 0, 0.5)
        ctx.move_to(-62, -10); ctx.curve_to(-70, 10, -66, 30, -58, 44); ctx.set_line_width(3); col(ctx, '#b0a68e'); ctx.stroke()
    # глаза: не моргают, крошечные зрачки, тёмные круги
    for sx in (-1, 1):
        ellipse(ctx, sx*26, -6, 26, 22, shade(skin, 0.72), 0, 0.7)
        if var == 'B':
            ellipse(ctx, sx*26, -8, 18, 14, '#0c0a0e', 5)
            ellipse(ctx, sx*26 + 4, -10, 3, 3, '#ffffff', 0, 0.9)
        else:
            ellipse(ctx, sx*26, -8, 19, 19, '#ffffff', 5)
            ellipse(ctx, sx*26 + st.get('look', 0)*6, -8, 4.5, 4.5, '#0c0a0e', 0)
        ctx.move_to(sx*8, -34); ctx.curve_to(sx*20, -40, sx*36, -38, sx*46, -30); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, fur); ctx.stroke()
        ctx.move_to(sx*8, -34); ctx.curve_to(sx*20, -40, sx*36, -38, sx*46, -30); ctx.set_line_width(2); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 0, 18, 16, 13, '#e08a8a' if var != 'C' else '#a9b8d8', 5)          # красный нос
    for sx in (-1, 1): ellipse(ctx, sx*44, 22, 14, 9, '#e8606a' if var == 'A' else '#c08080', 0, 0.6 if var == 'A' else 0.35)
    # борода — большая, клочьями, рот в бороде
    ctx.move_to(-64, 10); ctx.curve_to(-80, 120, -40, 190, 0, 210); ctx.curve_to(40, 190, 80, 120, 64, 10)
    ctx.curve_to(50, 40, 30, 50, 0, 50); ctx.curve_to(-30, 50, -50, 40, -64, 10); fill_stroke(ctx, fur, 6)
    rnd = random.Random(11)
    for k in range(22):
        x0 = rnd.uniform(-52, 52); y0 = rnd.uniform(70, 180 - abs(x0))
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 4, y0 + 10, x0 - 4, y0 + 18, x0 + 2, y0 + 26); ctx.set_line_width(2.5); col(ctx, shade(fur, 0.82)); ctx.stroke()
    for sx in (-1, 1):                                                 # усы
        ctx.move_to(0, 34); ctx.curve_to(sx*20, 22, sx*50, 26, sx*62, 44); ctx.curve_to(sx*44, 46, sx*20, 46, 0, 40); fill_stroke(ctx, fur, 5)
    creepy_smile(ctx, 62, 44 if var != 'C' else 52, var == 'C')
    # шапка
    ctx.move_to(-70, -40); ctx.curve_to(-74, -140, 74, -140, 70, -40); ctx.close_path(); fill_stroke(ctx, coat, 6)
    ctx.save(); ctx.move_to(-70, -40); ctx.curve_to(-74, -140, 74, -140, 70, -40); ctx.close_path(); ctx.clip()
    ellipse(ctx, 40, -90, 30, 60, '#000000', 0, 0.18)
    ctx.restore()
    rrect(ctx, -80, -62, 160, 36, 16); fill_stroke(ctx, fur, 6)
    if var == 'C':                                                     # синяя шапка: серебряные снежинки
        knit_pattern(ctx, np.array([-50., -98]), np.array([50., -98]), 3, '#cfe2ff', 9)

def draw_ded(ctx, x, floor, st={}, var='A'):
    coat = {'A': '#b3201f', 'B': '#8e2a26', 'C': '#1f4f9a'}[var]
    fur = '#f7f5ef' if var != 'B' else '#e6dcc4'
    tall = 1.0 if var != 'C' else 1.1
    hip = np.array([x, floor - 380*tall + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 1), 330*tall)
    # шуба до пола: трапеция, мех по низу и по запаху
    hem = floor - 20
    pts = [(x - 150, hem), (x + 150, hem), sh + n*104, sh - n*104]
    boot(ctx, x - 60, floor - 4, -1, '#2a1a14'); boot(ctx, x + 60, floor - 4, 1, '#2a1a14')
    body_shade(ctx, pts, coat)
    for k in range(4):                                                 # складки шубы
        ax = x - 90 + k*60; ctx.move_to(ax, hem - 10); ctx.curve_to(ax - 6, hem - 120, ax + 8, hem - 220, ax - 2*(k - 1.5)*6, sh[1] + 150); ctx.set_line_width(3.5); col(ctx, shade(coat, 0.68)); ctx.stroke()
    rrect(ctx, x - 160, hem - 34, 320, 44, 18); fill_stroke(ctx, fur, 6)
    ctx.move_to(sh[0], sh[1] + 20); ctx.line_to(x, hem - 30); ctx.set_line_width(34); col(ctx, OUT); ctx.stroke()
    ctx.move_to(sh[0], sh[1] + 20); ctx.line_to(x, hem - 30); ctx.set_line_width(24); col(ctx, fur); ctx.stroke()
    belt = hip + u*10; rrect(ctx, belt[0] - 120, belt[1] - 14, 240, 28, 8); fill_stroke(ctx, '#e3b23c' if var != 'B' else '#8a7a50', 5)
    if var == 'B':                                                     # грязь и заплатка
        for dx, dy in ((-80, 200), (60, 300), (-30, 420)): ellipse(ctx, x + dx, hip[1] + dy - 100, 22, 14, '#3a2a22', 0, 0.35)
        rrect(ctx, x + 50, hip[1] + 100, 50, 44, 4); fill_stroke(ctx, '#6b4a3a', 4)
        for k in range(3): ctx.move_to(x + 52, hip[1] + 108 + k*12); ctx.line_to(x + 98, hip[1] + 108 + k*12); ctx.set_line_width(2); col(ctx, OUT); ctx.stroke()
    if var == 'C':
        for k in range(8):
            p = (x + random.Random(k).uniform(-110, 110), hip[1] + random.Random(k + 9).uniform(40, 330))
            knit_pattern(ctx, np.array(p) - (6, 0), np.array(p) + (6, 0), 1, '#cfe2ff', 10)
    sL, sR = sh - n*96, sh + n*96
    # левая — посох, правая — мешок за спиной или рука к двери
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-130, 300))), 160, 150, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (120, 300))), 160, 150, -1)
    if st.get('bag', True):
        ctx.save(); ctx.translate(sh[0] + 170, sh[1] + 120)
        ctx.move_to(-70, 160); ctx.curve_to(-110, 20, -40, -60, 0, -70); ctx.curve_to(40, -60, 110, 20, 70, 160); ctx.close_path(); fill_stroke(ctx, '#8a2a22' if var != 'C' else '#c0322e', 6)
        ctx.move_to(-20, -66); ctx.line_to(20, -66); ctx.set_line_width(10); col(ctx, '#e3b23c'); ctx.stroke()
        ctx.move_to(-40, 40); ctx.curve_to(-20, 50, 10, 30, 30, 60); ctx.set_line_width(3); col(ctx, OUT, 0.5); ctx.stroke()
        ctx.restore()
    tube(ctx, [sL, eL, hL], 58, coat); tube(ctx, [sR, eR, hR], 58, coat)
    for h_, e_ in ((hL, eL), (hR, eR)):
        d = (h_ - e_)/np.linalg.norm(h_ - e_); c = h_ - d*20; nn = np.array([-d[1], d[0]])
        ctx.move_to(*(c - nn*36)); ctx.line_to(*(c + nn*36)); ctx.set_line_width(26); col(ctx, OUT); ctx.stroke()
        ctx.move_to(*(c - nn*34)); ctx.line_to(*(c + nn*34)); ctx.set_line_width(20); col(ctx, fur); ctx.stroke()
    if st.get('staff', True):                                          # посох с ледяной звездой
        ctx.move_to(hL[0], hL[1] - 300); ctx.line_to(hL[0] + 10, floor); ctx.set_line_width(22); col(ctx, OUT); ctx.stroke()
        ctx.move_to(hL[0], hL[1] - 300); ctx.line_to(hL[0] + 10, floor); ctx.set_line_width(13); col(ctx, '#c9cfd8' if var != 'B' else '#8a6a4a'); ctx.stroke()
        sx_, sy_ = hL[0], hL[1] - 320
        star = [(sx_ + math.cos(a)*(34 if k % 2 == 0 else 14), sy_ + math.sin(a)*(34 if k % 2 == 0 else 14)) for k, a in enumerate([-math.pi/2 + j*math.pi/5 for j in range(10)])]
        poly(ctx, star, '#bfe8ff' if var != 'B' else '#d9c070', 5)
    # митенки: длинные пальцы у варианта В
    for h_, e_ in ((hL, eL), (hR, eR)):
        ang = math.atan2(*(h_-e_)[::-1])
        ctx.save(); ctx.translate(*h_); ctx.rotate(ang)
        if var == 'C':
            for a in (-0.4, -0.12, 0.14, 0.4):
                for lw, c in ((13, OUT), (6, '#d9dde4')):
                    ctx.move_to(14, 0); ctx.line_to(14 + 62*math.cos(a), 62*math.sin(a)); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, c); ctx.stroke()
        ellipse(ctx, 0, 0, 32, 28, coat if var != 'C' else '#d9dde4', 6)
        ctx.restore()
    neck(ctx, sh, u, n, 30, '#efd2c4')
    head = sh + u*108
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 6 if var != 'B' else 14)))
    ded_head(ctx, st, var)
    ctx.restore()

# ============================================================== МАМА (в шубе) и ПАПА (ключи)
def draw_mama(ctx, x, floor, st={}):
    hip = np.array([x, floor - 352 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', -2), 280)
    legs(ctx, hip, _feet(x, floor, -30, 32, st), 172, '#2a2730', 40, 24, lambda c, a, b, s: boot(c, a, b, s, '#5a3424'), weight=0)
    neck(ctx, sh, u, n, 16, SK_M)
    pts = [hip - n*96 + u*-90, hip + n*96 + u*-90, sh + n*84, sh - n*84]
    pts = [hip - n*96 - u*-0 + np.array([0, 90]), hip + n*96 + np.array([0, 90]), sh + n*84, sh - n*84]
    body_shade(ctx, pts, '#7a4e32')                                    # коричневая шуба
    rnd = random.Random(3)
    ctx.save(); path(ctx, pts); ctx.clip()
    for k in range(60):
        p = np.array([rnd.uniform(x - 100, x + 100), rnd.uniform(sh[1], hip[1] + 90)])
        ctx.move_to(*p); ctx.line_to(p[0] + 4, p[1] + 14); ctx.set_line_width(3); col(ctx, '#5a3420', 0.6); ctx.stroke()
    ctx.restore()
    ellipse(ctx, sh[0], sh[1] - 6, 60, 26, '#d9c4a0', 5)                # меховой воротник
    sL, sR = sh - n*80, sh + n*80
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-80, 230))), 140, 134, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (90, 70))), 140, 134, -1)
    tube(ctx, [sL, eL, hL], 50, '#7a4e32'); tube(ctx, [sR, eR, hR], 50, '#7a4e32')
    hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 23); hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 23, st.get('hR', 'point'))
    head = sh + u*94
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', -4)))
    head_base(ctx, 50, 70, SK_M, 0.6)
    face(ctx, dict(er=20, ex=22, ey=-8, iris='#4f7fa0', lid=0.22, lashes=True, bags=False, bw=4, bc='#8a6a3a', my=42, mk=0.9, blush=True),
         F(**{**dict(look=(0.5, 0.1), mouth='A', brow=0.5), **st.get('face', {})}))
    ctx.move_to(-58, 20); ctx.curve_to(-66, -40, 66, -40, 58, 20); ctx.line_to(60, -30); ctx.line_to(-60, -30); ctx.close_path(); fill_stroke(ctx, '#e0b870', 6)
    ctx.move_to(-50, -36); ctx.curve_to(-30, -4, -10, -10, 0, -20); ctx.curve_to(10, -6, 30, -6, 46, -30); ctx.line_to(46, -44); ctx.line_to(-50, -44); ctx.close_path(); fill_stroke(ctx, '#e0b870', 5)   # чёлка из-под шапки
    ctx.move_to(-64, -34); ctx.curve_to(-70, -130, 70, -130, 64, -34); ctx.close_path(); fill_stroke(ctx, '#d9c4a0', 6)   # меховая шапка
    rnd2 = random.Random(5)
    for k in range(30): ctx.move_to(rnd2.uniform(-56, 56), rnd2.uniform(-110, -42)); ctx.rel_line_to(3, 10); ctx.set_line_width(3); col(ctx, '#b8a07a'); ctx.stroke()
    for sx in (-1, 1):
        ctx.arc(sx*56, 44, 13, 0, 2*math.pi); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(4); col(ctx, '#e3b23c'); ctx.stroke()   # серьги-кольца
    ctx.restore()

def draw_papa(ctx, x, floor, st={}):
    hip = np.array([x, floor - 362 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 2), 300)
    legs(ctx, hip, _feet(x, floor, -44, 44, st), 172, '#2f3a4e', 62, 34, lambda c, a, b, s: boot(c, a, b, s, '#1d1a1c'), weight=1)
    neck(ctx, sh, u, n, 22, SK_P)
    bt = [hip - n*100 + u*-10, hip + n*100 + u*-10, sh + n*104, sh - n*104]
    body_shade(ctx, bt, '#2f5d4a')                                     # зелёный пуховик, стёганый
    for k in range(5):
        a_, b_ = hip + u*(30 + k*56) - n*100, hip + u*(30 + k*56) + n*100
        ctx.move_to(*a_); ctx.curve_to(*(a_ + n*60 + u*8), *(b_ - n*60 + u*8), *b_); ctx.set_line_width(4); col(ctx, '#1f3f32'); ctx.stroke()
    ctx.move_to(*sh); ctx.line_to(*(hip + u*-10)); ctx.set_line_width(5); col(ctx, '#c8ced6'); ctx.stroke()
    sL, sR = sh - n*98, sh + n*98
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-110, 260))), 160, 152, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (60, 40))), 160, 152, -1)
    tube(ctx, [sL, eL, hL], 58, '#2f5d4a'); tube(ctx, [sR, eR, hR], 58, '#2f5d4a')
    hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 28)
    if st.get('keys', True):                                           # звенящие ключи от машины
        ctx.save(); ctx.translate(hR[0], hR[1] + 24)
        ctx.arc(0, 0, 14, 0, 2*math.pi); ctx.set_line_width(4); col(ctx, '#c8ced6'); ctx.stroke()
        rrect(ctx, -12, 12, 24, 40, 8); fill_stroke(ctx, '#22252e', 4); ellipse(ctx, 0, 28, 5, 5, '#d43b30', 0)
        poly(ctx, [(8, 6), (14, 6), (16, 50), (24, 50), (24, 58), (10, 58)], '#d9d2b8', 3); ctx.restore()
    hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 28)
    head = sh + u*104
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 2)))
    head_base(ctx, 62, 80, SK_P, 0.82)
    ctx.move_to(-60, 20); ctx.curve_to(-56, 90, 56, 90, 60, 20); ctx.curve_to(40, 60, -40, 60, -60, 20); col(ctx, '#3a2a20', 0.28); ctx.fill()   # щетина
    face(ctx, dict(er=17, ex=26, ey=-6, iris='#5a4636', lid=0.2, lashes=False, bags=True, bw=8, bc='#2a1d18', my=52, mk=0.9, blush=False),
         F(**{**dict(look=(-0.4, 0.1), mouth='M', brow=0.0), **st.get('face', {})}))
    rr = random.Random(2)
    for k in range(70):
        px, py = rr.uniform(-54, 54), rr.uniform(30, 76)
        if abs(px) < 60 - (py - 30)*0.6: ellipse(ctx, px, py, 1.6, 1.6, '#3a2a20', 0, 0.6)
    ctx.move_to(-34, 40); ctx.curve_to(-20, 26, 20, 26, 34, 40); ctx.curve_to(20, 36, 4, 38, 0, 34); ctx.curve_to(-4, 38, -20, 36, -34, 40); fill_stroke(ctx, '#3a2a20', 4)   # усы
    for sx in (-1, 1): rrect(ctx, sx*26 - 24, -28, 48, 38, 10); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()   # очки
    ctx.move_to(-2, -12); ctx.line_to(2, -12); ctx.set_line_width(5); ctx.stroke()
    # вязаная шапка-бини
    ctx.move_to(-66, -30); ctx.curve_to(-72, -128, 72, -128, 66, -30); ctx.close_path(); fill_stroke(ctx, '#e8a33a', 6)
    rrect(ctx, -70, -50, 140, 28, 8); fill_stroke(ctx, '#d48a26', 5); ellipse(ctx, 0, -120, 18, 16, '#f4f1ea', 5)
    ctx.restore()


# ============================================================== ДЕД МОРОЗ (итог: вариант Б)
COAT, COAT_D, FUR, FUR_D, MASK = '#8e2a26', '#5e1a18', '#e6dcc4', '#b9ac8c', '#f3ead8'

def matted(ctx, pts_fn, n, r, seed):
    """свалявшийся мех: комки вдоль линии"""
    rnd = random.Random(seed)
    for k in range(n):
        x, y = pts_fn(k/(n - 1)); rr = r*rnd.uniform(0.7, 1.25)
        ellipse(ctx, x + rnd.uniform(-4, 4), y + rnd.uniform(-5, 5), rr, rr*rnd.uniform(0.7, 1.1), FUR if k % 3 else FUR_D, 4)

def torn_mitten(ctx, p, ang, fingers=True):
    ctx.save(); ctx.translate(*p); ctx.rotate(ang)
    if fingers:                                                  # пальцы в 1,5 раза длиннее, торчат из дыры
        for a in (-0.42, -0.14, 0.14, 0.4):
            for lw, c in ((14, OUT), (7, '#d9d3c4')):
                ctx.move_to(18, a*20); ctx.line_to(18 + 92*math.cos(a), 92*math.sin(a)); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, c); ctx.stroke()
            ellipse(ctx, 18 + 92*math.cos(a), 92*math.sin(a), 4, 3, '#4a3a30', 0)      # грязные ногти
    ctx.move_to(-30, -26); ctx.line_to(14, -28); ctx.line_to(24, -14); ctx.line_to(16, -4); ctx.line_to(28, 6); ctx.line_to(18, 16); ctx.line_to(22, 26); ctx.line_to(-30, 26); ctx.close_path()
    fill_stroke(ctx, COAT_D, 6)
    for k in range(3): ctx.move_to(-20 + k*10, -20); ctx.line_to(-24 + k*10, 18); ctx.set_line_width(2); col(ctx, '#000000', 0.3); ctx.stroke()
    ctx.move_to(-6, -26); ctx.line_to(-2, -14); ctx.line_to(-8, -6); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()   # шов-дыра
    ctx.restore()

def ded_head(ctx, st):
    head_base(ctx, 66, 84, MASK, 0.8)
    ellipse(ctx, -26, -44, 22, 10, '#ffffff', 0, 0.55)           # блик пластика
    ctx.move_to(-66, -10); ctx.curve_to(-72, 10, -68, 30, -60, 44); ctx.set_line_width(3); col(ctx, '#b0a68e'); ctx.stroke()
    ctx.move_to(40, -60); ctx.line_to(52, -40); ctx.line_to(46, -30); ctx.set_line_width(2.5); col(ctx, '#8a7a60'); ctx.stroke()   # трещина
    for sx in (-1, 1):                                            # тёмные круги + чёрные точки без бликов
        ellipse(ctx, sx*27, -6, 30, 26, '#3a2a30', 0, 0.45)
        ellipse(ctx, sx*27, -6, 20, 17, '#2a1c22', 0, 0.55)
        ellipse(ctx, sx*27 + st.get('look', 0)*4, -6, 7.5, 7.5, '#050405', 0)
        ctx.move_to(sx*8, -38); ctx.curve_to(sx*22, -44, sx*38, -42, sx*50, -32); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, FUR); ctx.stroke()
        ctx.move_to(sx*8, -38); ctx.curve_to(sx*22, -44, sx*38, -42, sx*50, -32); ctx.set_line_width(2); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 0, 20, 15, 12, '#d07070', 5)
    for sx in (-1, 1): ellipse(ctx, sx*46, 24, 15, 9, '#c07070', 0, 0.45)
    # борода: свалявшаяся, клочьями
    ctx.move_to(-66, 10); ctx.curve_to(-84, 120, -44, 196, 0, 214); ctx.curve_to(44, 196, 84, 120, 66, 10)
    ctx.curve_to(52, 40, 30, 52, 0, 52); ctx.curve_to(-30, 52, -52, 40, -66, 10); fill_stroke(ctx, FUR, 6)
    rnd = random.Random(11)
    for k in range(14):                                           # колтуны
        x0 = rnd.uniform(-50, 50); y0 = rnd.uniform(90, 190 - abs(x0)*0.8)
        ellipse(ctx, x0, y0, rnd.uniform(8, 14), rnd.uniform(10, 18), FUR_D, 3, 0.9)
    for k in range(24):
        x0 = rnd.uniform(-56, 56); y0 = rnd.uniform(70, 180 - abs(x0))
        ctx.move_to(x0, y0); ctx.curve_to(x0 + 4, y0 + 10, x0 - 4, y0 + 18, x0 + 2, y0 + 26); ctx.set_line_width(2.5); col(ctx, '#8a7a5a'); ctx.stroke()
    for sx in (-1, 1):                                            # клочья на краю бороды
        for k in range(4):
            yy = 60 + k*36; xx = sx*(70 - k*12)
            poly(ctx, [(xx, yy), (xx + sx*14, yy + 10), (xx - sx*2, yy + 22)], FUR, 4)
    # улыбка ДО УШЕЙ поверх бороды — не двигается
    w = 70; my = 58
    ctx.move_to(-w, my - 22); ctx.curve_to(-w*0.55, my + 34, w*0.55, my + 34, w, my - 22); ctx.curve_to(w*0.45, my + 4, -w*0.45, my + 4, -w, my - 22)
    fill_stroke(ctx, '#f6f1e2', 5)
    for k in range(-6, 7):
        xx = k*w*0.15; yy = my + 2 - abs(k)*2.2
        ctx.move_to(xx, yy - 2); ctx.line_to(xx, yy + 18 - abs(k)*1.6); ctx.set_line_width(2.5); col(ctx, '#6b6050'); ctx.stroke()
    ctx.move_to(-w*0.8, my - 8); ctx.curve_to(-w*0.3, my + 4, w*0.3, my + 4, w*0.8, my - 8); ctx.set_line_width(3); col(ctx, '#8a3040'); ctx.stroke()
    for sx in (-1, 1): ctx.move_to(sx*w, my - 22); ctx.line_to(sx*(w + 8), my - 32); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    # шапка: мятая, с проплешинами
    ctx.move_to(-72, -40); ctx.curve_to(-80, -150, 60, -160, 72, -40); ctx.close_path(); fill_stroke(ctx, COAT, 6)
    ellipse(ctx, 24, -100, 14, 10, COAT_D, 0, 0.8); ellipse(ctx, -30, -80, 10, 7, '#2a1a14', 0, 0.5)
    matted(ctx, lambda t: (-84 + 168*t, -44 + math.sin(t*9)*3), 12, 18, 4)

def draw_ded(ctx, x, floor, st={}):
    """рост ≈1,3× папы (~1100 px), сгорблен, шуба до пола с пятнами, мешок за спиной"""
    hip = np.array([x, floor - 500 + st.get('drop', 0)])
    hunch = st.get('hunch', 14)
    sh, u, n = frame_of(hip, hunch, 380)
    hem = floor - 18
    pts = [(x - 176, hem), (x + 170, hem), sh + n*122, sh - n*122]
    boot(ctx, x - 70, floor - 4, -1, '#2a1a14'); boot(ctx, x + 70, floor - 4, 1, '#2a1a14')
    if st.get('bag', True):
        ctx.save(); ctx.translate(sh[0] - 150, sh[1] + 170); ctx.rotate(-0.2)
        ctx.move_to(-80, 200); ctx.curve_to(-130, 20, -50, -80, 0, -90); ctx.curve_to(50, -80, 130, 20, 80, 200); ctx.close_path(); fill_stroke(ctx, '#6b2a22', 6)
        ellipse(ctx, 20, 80, 30, 20, '#2a1a14', 0, 0.4); ctx.move_to(-24, -84); ctx.line_to(24, -84); ctx.set_line_width(10); col(ctx, '#8a7a50'); ctx.stroke()
        ctx.restore()
    body_shade(ctx, pts, COAT)
    for k in range(5):
        ax = x - 120 + k*60; ctx.move_to(ax, hem - 10); ctx.curve_to(ax - 6, hem - 140, ax + 8, hem - 260, ax + (k - 2)*10, sh[1] + 170); ctx.set_line_width(3.5); col(ctx, COAT_D); ctx.stroke()
    ctx.save(); path(ctx, pts); ctx.clip()                       # 3 тёмных пятна
    for dx, dy, r in ((-90, 220, 34), (70, 420, 28), (-30, 640, 40)):
        for j in range(4): ellipse(ctx, x + dx + j*7 - 10, sh[1] + dy + (j % 2)*8, r*(1 - j*0.15), r*0.7*(1 - j*0.1), '#2a1210', 0, 0.35)
    ctx.restore()
    matted(ctx, lambda t: (x - 186 + 362*t, hem - 10), 18, 24, 7)             # мех по низу
    a_, b_ = (sh[0], sh[1] + 30), (x, hem - 40)
    for lw, c in ((40, OUT), (28, FUR)): ctx.move_to(*a_); ctx.line_to(*b_); ctx.set_line_width(lw); col(ctx, c); ctx.stroke()
    rr = random.Random(9)
    for k in range(9):
        t = rr.uniform(0.05, 0.95); ellipse(ctx, a_[0] + (b_[0]-a_[0])*t + rr.uniform(-8, 8), a_[1] + (b_[1]-a_[1])*t, rr.uniform(10, 16), rr.uniform(12, 20), FUR_D, 3, 0.85)
    belt = hip + u*10; rrect(ctx, belt[0] - 136, belt[1] - 14, 272, 28, 8); fill_stroke(ctx, '#6a5a3a', 5)
    rrect(ctx, x + 60, hip[1] + 150, 56, 48, 4); fill_stroke(ctx, '#5a3a2a', 4)   # заплатка
    for k in range(3): ctx.move_to(x + 62, hip[1] + 160 + k*13); ctx.line_to(x + 114, hip[1] + 160 + k*13); ctx.set_line_width(2); col(ctx, OUT); ctx.stroke()
    sL, sR = sh - n*112, sh + n*112
    eL, hL = ik(sL, sh + np.array(st.get('tL', (-120, 330))), 190, 180, 1)
    eR, hR = ik(sR, sh + np.array(st.get('tR', (150, 320))), 190, 180, -1)
    tube(ctx, [sL, eL, hL], 64, COAT); tube(ctx, [sR, eR, hR], 64, COAT)
    if st.get('staff', True):
        ctx.move_to(hL[0], hL[1] - 340); ctx.line_to(hL[0] + 12, floor); ctx.set_line_width(22); col(ctx, OUT); ctx.stroke()
        ctx.move_to(hL[0], hL[1] - 340); ctx.line_to(hL[0] + 12, floor); ctx.set_line_width(13); col(ctx, '#8a6a4a'); ctx.stroke()
        sx_, sy_ = hL[0], hL[1] - 360
        star = [(sx_ + math.cos(a)*(36 if k % 2 == 0 else 15), sy_ + math.sin(a)*(36 if k % 2 == 0 else 15)) for k, a in enumerate([-math.pi/2 + j*math.pi/5 for j in range(10)])]
        poly(ctx, star, '#b8a050', 5)
    for h_, e_ in ((hL, eL), (hR, eR)):
        d = (h_ - e_)/np.linalg.norm(h_ - e_); c = h_ - d*22; nn = np.array([-d[1], d[0]])
        matted(ctx, lambda t, c=c, nn=nn: tuple(c - nn*38 + nn*76*t), 5, 13, int(c[0]))
        torn_mitten(ctx, h_, math.atan2(*(h_-e_)[::-1]), fingers=True)
    neck(ctx, sh, u, n, 32, MASK)
    matted(ctx, lambda t: tuple(sh - n*80 + n*160*t + u*6), 9, 18, 3)
    head = sh + u*100 + n*30                                      # голова вперёд — сутулость
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(st.get('tilt', 14)))
    ctx.scale(1.08, 1.08); ded_head(ctx, st)
    ctx.restore()

# ============================================================== эмоции
EMO = {
    'спокойствие': dict(face=dict(look=(0.2, 0.1), mouth='X', brow=0.0, pup=1.0)),
    'страх':       dict(face=dict(look=(0.0, 0.0), mouth='O', brow=-1.6, pup=0.42), sp=dict(er=26), sweat=True),
    'крик':        dict(face=dict(look=(0.0, -0.1), mouth='A', brow=-2.2, pup=0.6), sp=dict(mk=1.3, er=25)),
    'шёпот':       dict(face=dict(look=(-0.9, 0.2), mouth='O', brow=-0.5, pup=0.9), sp=dict(mk=0.5)),
}

def lineup(out):
    Wd, Hd = 2800, 1700
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, Hd); g.add_color_stop_rgb(0, *hx('#1b2236')); g.add_color_stop_rgb(1, *hx('#0e1018'))
    ctx.rectangle(0, 0, Wd, Hd); ctx.set_source(g); ctx.fill()
    rnd = random.Random(1)
    for _ in range(160): ellipse(ctx, rnd.uniform(0, Wd), rnd.uniform(0, Hd), 3, 3, '#ffffff', 0, rnd.uniform(0.1, 0.35))
    floor = 1530
    ctx.move_to(0, floor + 6); ctx.line_to(Wd, floor + 6); ctx.set_line_width(3); col(ctx, '#ffffff', 0.15); ctx.stroke()
    setfont(ctx, 60); t = 'КАК ВЫЖИТЬ В НОВОГОДНЮЮ НОЧЬ · ГЕРОИ'; ctx.move_to(Wd/2 - ctx.text_extents(t).x_advance/2, 90); col(ctx, '#ffffff'); ctx.show_text(t)
    cast = [(300, lambda c, x, f: draw_lesha(c, x, f), 'ЛЁША', '12 лет · старший', '#e8404a'),
            (640, lambda c, x, f: draw_katya(c, x, f), 'КАТЯ', '6 лет · письмо Деду', '#f08aa8'),
            (1250, lambda c, x, f: draw_ded(c, x, f), 'ДЕД МОРОЗ', 'в 1,3 раза выше папы · сгорблен · маска', '#ff5a5a'),
            (1920, lambda c, x, f: draw_mama(c, x, f), 'МАМА', 'чёлка из-под шапки · серьги-кольца', '#e0b870'),
            (2420, lambda c, x, f: draw_papa(c, x, f), 'ПАПА', 'щетина и усы · ключи', '#5fbf8f')]
    for x, fn, name, sub, c in cast:
        contact_shadow(ctx, x, floor - 2, 170, 0.4)
        fn(ctx, x, floor)
        chip(ctx, name, x, 170, 36, c)
        for i, ln in enumerate(sub.split(' · ')):
            setfont(ctx, 26); tw = ctx.text_extents(ln).x_advance; ctx.move_to(x - tw/2, floor + 60 + i*34); col(ctx, '#c9cbd6'); ctx.show_text(ln)
    surf.write_to_png(out)

def emotions(out):
    """крупные планы (голова и плечи): Лёша и Катя × 4 эмоции + слёзы Кати"""
    cw, ch = 520, 640
    Wd, Hd = cw*5 + 40, ch*2 + 140
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(surf)
    ctx.rectangle(0, 0, Wd, Hd); col(ctx, '#12141c'); ctx.fill()
    setfont(ctx, 50); t = 'ЭМОЦИИ'; ctx.move_to(Wd/2 - ctx.text_extents(t).x_advance/2, 70); col(ctx, '#ffffff'); ctx.show_text(t)
    rows = [('ЛЁША', draw_lesha, 1.7, 614 + 200/1.7, {}), ('КАТЯ', draw_katya, 1.9, 426 + 200/1.9, {'letter': False})]
    for r, (name, fn, sc, fl, extra) in enumerate(rows):
        items = list(EMO.items()) + ([('слёзы (часть 2)', dict(face=dict(look=(0, 0.3), mouth='F', brow=-1.8, pup=0.9), tears=True))] if r == 1 else [])
        for i, (emo, st) in enumerate(items):
            x0, y0 = 20 + i*cw, 110 + r*ch
            rrect(ctx, x0 + 8, y0, cw - 16, ch - 20, 20); col(ctx, '#232a3d'); ctx.fill()
            ctx.save(); rrect(ctx, x0 + 8, y0, cw - 16, ch - 20, 20); ctx.clip()
            ctx.translate(x0 + cw/2, y0 + 40); ctx.scale(sc, sc)
            fn(ctx, 0, fl, {**st, **extra, 'phone': False, 'tL': (-60, 240), 'tR': (60, 240)})
            ctx.restore()
            chip(ctx, f'{name} · {emo.upper()}', x0 + cw/2, y0 + ch - 70, 26, '#e8404a' if r == 0 else '#f08aa8')
    surf.write_to_png(out)

if __name__ == '__main__':
    lineup('geroi.png'); emotions('emocii.png'); print('ok')
