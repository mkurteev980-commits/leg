"""Detail pass over the three pilot backgrounds."""
import cairo, math, random, numpy as np
from scene2 import OUT, hx, col, path, fill_stroke, poly, ellipse, rrect, setfont, chip, vignette
from scene3 import contact_shadow
import pilot_assets as A

W, H, FL = 1080, 1920, 1560

def text(ctx, t, x, y, size, c, center=True):
    setfont(ctx, size); tw = ctx.text_extents(t).x_advance
    ctx.move_to(x - tw/2 if center else x, y); col(ctx, c); ctx.show_text(t)

def clock(ctx, x, y, r, hh, mm, face='#fbf7ea'):
    ellipse(ctx, x, y, r, r, face, 6)
    for k in range(12):
        a = k/12*2*math.pi; ctx.move_to(x + r*0.8*math.cos(a), y + r*0.8*math.sin(a)); ctx.line_to(x + r*0.9*math.cos(a), y + r*0.9*math.sin(a))
        ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    am = (mm/60)*2*math.pi - math.pi/2; ah = ((hh % 12) + mm/60)/12*2*math.pi - math.pi/2
    ctx.move_to(x, y); ctx.line_to(x + r*0.75*math.cos(am), y + r*0.75*math.sin(am)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.move_to(x, y); ctx.line_to(x + r*0.5*math.cos(ah), y + r*0.5*math.sin(ah)); ctx.set_line_width(6); ctx.stroke()
    ellipse(ctx, x, y, 5, 5, '#d43b30', 0)

def extinguisher(ctx, x, y, s=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -26, -150, 52, 150, 22); fill_stroke(ctx, '#d43b30', 6)
    ctx.rectangle(-14, -172, 28, 24); fill_stroke(ctx, '#2a2a2e', 5)
    ctx.move_to(14, -164); ctx.curve_to(50, -160, 50, -80, 30, -60); ctx.set_line_width(7); col(ctx, OUT); ctx.stroke()
    rrect(ctx, -18, -110, 36, 40, 4); fill_stroke(ctx, '#f4f1ea', 3)
    ctx.move_to(-14, -134); ctx.line_to(-14, -20); ctx.set_line_width(5); col(ctx, '#ff8a80', 0.7); ctx.stroke()
    ctx.restore()

def wet_sign(ctx, x, y):
    poly(ctx, [(x-50, y), (x-14, y-150), (x+14, y-150), (x+50, y)], '#f2c230', 6)
    ctx.move_to(x-30, y-60); ctx.line_to(x+30, y-60); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    poly(ctx, [(x, y-120), (x-14, y-84), (x+14, y-84)], '#1d1b22', 3)
    text(ctx, '!', x, y-90, 26, '#f2c230')
    text(ctx, 'МОКРЫЙ', x, y-30, 15, OUT)

def ao(ctx, y, h=70, a=0.28):
    g = cairo.LinearGradient(0, y-h, 0, y); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.rectangle(-50, y-h, W+100, h); ctx.set_source(g); ctx.fill()
    g = cairo.LinearGradient(0, y, 0, y+50); g.add_color_stop_rgba(0, 0, 0, 0, a*0.9); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    ctx.rectangle(-50, y, W+100, 50); ctx.set_source(g); ctx.fill()

def specks(ctx, region, n, seed, c='#000000', a=0.06, r=(2, 7)):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(region[0], region[2]); y = rnd.uniform(region[1], region[3])
        ellipse(ctx, x, y, rnd.uniform(*r)*1.6, rnd.uniform(*r), c, 0, a)

def polaroid(ctx, x, y, ang, who=('#7a4a2a', '#1f2a3a')):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.rectangle(-46, -54, 92, 108); fill_stroke(ctx, '#fbfaf6', 4)
    ctx.rectangle(-38, -46, 76, 70); col(ctx, '#8fc1e0'); ctx.fill()
    ctx.rectangle(-38, 4, 76, 20); col(ctx, '#7fb069'); ctx.fill()
    for k, (hair, cap) in enumerate(((None, '#1d1714'), (None, '#1f2a3a'))):
        cx = -16 + k*32
        ellipse(ctx, cx, -12, 11, 13, '#e2b48f', 3); ellipse(ctx, cx, 16, 15, 12, '#f4f1ea' if k == 0 else '#263347', 3)
        poly(ctx, [(cx-12, -18), (cx+12, -18), (cx+10, -26), (cx-10, -26)], cap, 2)
    ctx.move_to(-38, -46); ctx.line_to(38, -46); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    text(ctx, 'с братом', 0, 44, 13, '#444444')
    ctx.restore()

def sticky(ctx, x, y, ang, c='#ffe066', lines=3, label=None, w=72):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.rectangle(-w/2, -36, w, 72); fill_stroke(ctx, c, 3)
    if label:
        for i, part in enumerate(label.split('|')): text(ctx, part, 0, 2 + i*18 - (len(label.split('|'))-1)*9, 15, '#b8322a')
    else:
        for k in range(lines):
            ctx.move_to(-24, -16 + k*14); ctx.line_to(20 - (k % 2)*12, -16 + k*14); ctx.set_line_width(3); col(ctx, '#7a6a3a'); ctx.stroke()
    ctx.restore()

# ------------------------------------------------------------------ warehouse
def warehouse(finish=True):
    s, ctx = A.warehouse(finish=False)
    # grime along the bottom of the walls + contact shadow under racks
    g = cairo.LinearGradient(0, FL-260, 0, FL); g.add_color_stop_rgba(0, 0.15, 0.12, 0.08, 0); g.add_color_stop_rgba(1, 0.15, 0.12, 0.08, 0.35)
    ctx.rectangle(0, FL-260, W, 260); ctx.set_source(g); ctx.fill()
    ao(ctx, FL, 60, 0.3)
    # hanging cables between trusses
    for x0, x1, sag in ((0, 380, 40), (380, 760, 30), (760, 1080, 46)):
        ctx.move_to(x0, 200); ctx.curve_to(x0+(x1-x0)*0.3, 200+sag, x0+(x1-x0)*0.7, 200+sag, x1, 200)
        ctx.set_line_width(4); col(ctx, '#1d1f26'); ctx.stroke()
    # rack location labels + a clipboard on an upright
    for rx0 in (-40, 700):
        for lv, y in enumerate((560, 860, 1160, 1460)):
            for k, bx in enumerate(range(rx0+60, rx0+420, 130)):
                rrect(ctx, bx, y+4, 54, 18, 3); col(ctx, '#ffffff'); ctx.fill()
                text(ctx, f"{'АБ'[rx0 > 0]}-{lv+1}{k+1}", bx+27, y+19, 14, OUT)
    ctx.save(); ctx.translate(735, 1000); ctx.rotate(0.04)
    rrect(ctx, -34, -46, 68, 92, 4); fill_stroke(ctx, '#8a5838', 4); ctx.rectangle(-28, -34, 56, 74); fill_stroke(ctx, '#ffffff', 3)
    for k in range(5): ctx.move_to(-20, -22+k*12); ctx.line_to(18, -22+k*12); ctx.set_line_width(2.5); col(ctx, '#9a9a9a'); ctx.stroke()
    rrect(ctx, -16, -52, 32, 14, 4); fill_stroke(ctx, '#c8ced6', 3); ctx.restore()
    # exit sign above the roller door, safety notice taped on it, clock
    rrect(ctx, 480, 650, 140, 44, 6); fill_stroke(ctx, '#1f9d55', 4); text(ctx, 'ВЫХОД', 550, 682, 26, '#ffffff')
    ctx.save(); ctx.translate(500, 780); ctx.rotate(-0.04)
    ctx.rectangle(0, 0, 110, 150); fill_stroke(ctx, '#ffffff', 4); ctx.rectangle(0, 0, 110, 34); col(ctx, '#d43b30'); ctx.fill()
    text(ctx, 'ТЕХНИКА', 55, 16, 13, '#ffffff'); text(ctx, 'БЕЗОПАСН.', 55, 30, 13, '#ffffff')
    for k in range(6): ctx.move_to(12, 50+k*15); ctx.line_to(96 - (k % 2)*20, 50+k*15); ctx.set_line_width(3); col(ctx, '#bbbbbb'); ctx.stroke()
    for cx, cy in ((4, 4), (106, 4)): ctx.rectangle(cx-12, cy-6, 24, 12); col(ctx, '#d9d2b8', 0.9); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.translate(640, 850); ctx.rotate(0.05)
    ctx.translate(20, -60); ctx.rectangle(-30, -40, 60, 80); fill_stroke(ctx, '#f4efe4', 3); text(ctx, 'ЗАРПЛАТА', 0, -16, 10, '#b8322a'); text(ctx, 'ПТ 20:00', 0, 4, 12, OUT)
    ctx.restore()
    extinguisher(ctx, 452, 1548, 0.9)
    # floor life: stains, tyre marks, cardboard scraps, film rolls, tape, wet-floor sign
    specks(ctx, (0, FL+20, W, H), 26, 4, '#3a3a3a', 0.12, (10, 26))
    for k in range(2):
        ctx.move_to(260 + k*30, H); ctx.curve_to(320 + k*30, 1800, 520 + k*30, 1700, 620 + k*30, FL+20)
        ctx.set_line_width(14); col(ctx, '#2a2a2a', 0.12); ctx.stroke()
    for x, y, a in ((600, 1820, 0.3), (860, 1640, -0.5), (330, 1770, 0.9)):
        ctx.save(); ctx.translate(x, y); ctx.rotate(a); poly(ctx, [(-36, -14), (40, -18), (30, 16), (-30, 12)], '#c89a62', 4); ctx.restore()
    for x in (40, 110):
        ellipse(ctx, x, 1680, 30, 12, '#cfd8e0', 4); ctx.rectangle(x-30, 1560, 60, 120); fill_stroke(ctx, '#e8eef3', 4)
        ellipse(ctx, x, 1560, 30, 12, '#dfe6ec', 4); ellipse(ctx, x, 1560, 10, 5, '#8a8a8a', 0)
    ellipse(ctx, 500, 1880, 28, 14, '#c9a96e', 5); ellipse(ctx, 500, 1880, 12, 6, '#6d7178', 0)
    wet_sign(ctx, 1010, 1900)
    A.dust(ctx, 50, 11, a=0.18)
    if not finish: return s
    vignette(ctx); chip(ctx, 'СКЛАД · 19:58', W/2, 225, 38, '#f2c230')
    s.write_to_png('bg_warehouse_v2.png')

# ------------------------------------------------------------------ office
def office(finish=True):
    s, ctx = A.office(finish=False)
    ao(ctx, FL, 60, 0.3)
    clock(ctx, 660, 700, 62, 20, 0)
    # AC unit + cable
    rrect(ctx, 820, 255, 230, 80, 12); fill_stroke(ctx, '#f6f6f2', 5)
    for k in range(4): ctx.move_to(836, 300+k*8); ctx.line_to(1034, 300+k*8); ctx.set_line_width(2); col(ctx, '#bfbfb8'); ctx.stroke()
    ellipse(ctx, 1030, 275, 4, 4, '#2ec27e', 0)
    # cork board with shift schedule, sticky notes, the brothers photo (plot hint)
    rrect(ctx, 740, 650, 310, 250, 8); fill_stroke(ctx, '#c49a6c', 6)
    specks(ctx, (750, 660, 1040, 890), 60, 2, '#7a5530', 0.25, (1.5, 3))
    ctx.save(); ctx.translate(810, 740); ctx.rotate(-0.04)
    ctx.rectangle(-50, -60, 110, 140); fill_stroke(ctx, '#ffffff', 3); text(ctx, 'ГРАФИК', 5, -38, 14, OUT)
    for r in range(5):
        for c_ in range(3):
            ctx.rectangle(-40 + c_*32, -24 + r*20, 26, 14); col(ctx, ['#ff7a1a', '#cfd6da', '#5fae8f'][(r+c_) % 3]); ctx.fill()
    ctx.restore()
    polaroid(ctx, 940, 740, 0.08)
    sticky(ctx, 890, 850, -0.1, '#ffe066'); sticky(ctx, 990, 860, 0.12, '#ff9fb2', label='ДОЛГИ')
    for px, py in ((810, 684), (940, 690), (890, 818), (990, 828)): ellipse(ctx, px, py, 6, 6, '#d43b30', 2)
    # framed-photo + desk lamp + phone + mug + binders on the desk
    poly(ctx, [(130, 1180), (170, 1060), (190, 1066), (160, 1180)], '#2a2a2e', 4)
    poly(ctx, [(140, 1060), (230, 1020), (250, 1060), (170, 1080)], '#2a2a2e', 4)
    g = cairo.RadialGradient(230, 1090, 10, 230, 1100, 260); g.add_color_stop_rgba(0, 1, 0.92, 0.6, 0.35); g.add_color_stop_rgba(1, 1, 0.92, 0.6, 0)
    ctx.rectangle(0, 900, 600, 400); ctx.set_source(g); ctx.fill()
    rrect(ctx, 220, 1150, 60, 30, 6); fill_stroke(ctx, '#1d1f26', 4)
    rrect(ctx, 560, 1130, 46, 52, 8); fill_stroke(ctx, '#f4f1ea', 4); ctx.arc(608, 1154, 14, -1.4, 1.4); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    for k in range(3):
        ctx.move_to(572 + k*10, 1120); ctx.curve_to(566 + k*10, 1100, 582 + k*10, 1090, 574 + k*10, 1070); ctx.set_line_width(3); col(ctx, '#ffffff', 0.5); ctx.stroke()
    # binder shelf above coat hook gap
    ctx.rectangle(30, 1002, 380, 18); fill_stroke(ctx, '#5f3a22', 4)
    for k, c_ in enumerate(('#d43b30', '#2f63b8', '#2ec27e', '#f2c230', '#7d5a8a', '#3a3d48')):
        rrect(ctx, 44 + k*58, 882, 48, 120, 4); fill_stroke(ctx, c_, 4)
        ctx.rectangle(52 + k*58, 912, 32, 26); col(ctx, '#ffffff', 0.85); ctx.fill()
    # sticky note on the safe + brand plate
    sticky(ctx, 990, 1300, 0.1, '#ffe066', label='НЕ|ТРОГАТЬ', w=84)
    rrect(ctx, 820, 1300, 120, 26, 4); fill_stroke(ctx, '#c9a23c', 3); text(ctx, 'СЕЙФ-ПРО', 880, 1320, 16, OUT)
    # rug, trash bin with crumpled paper, plant
    poly(ctx, [(120, 1600), (760, 1600), (860, 1800), (40, 1800)], '#6b3a3e', 5)
    for k in range(3):
        ctx.move_to(150 + k*30, 1620 + k*28); ctx.line_to(740 + k*30, 1620 + k*28); ctx.set_line_width(4); col(ctx, '#8a5a52', 0.7); ctx.stroke()
    poly(ctx, [(640, 1500), (720, 1500), (710, 1600), (650, 1600)], '#3a3d48', 5)
    for x, y in ((662, 1494), (690, 1488), (704, 1500)): ellipse(ctx, x, y, 14, 12, '#f4f1ea', 3)
    ellipse(ctx, 760, 1640, 14, 12, '#f4f1ea', 3)
    poly(ctx, [(10, 1540), (110, 1540), (96, 1660), (24, 1660)], '#b8632e', 5)
    for a, L, c_ in ((-1.9, 200, '#3f8f4f'), (-1.4, 240, '#2f7a42'), (-1.0, 210, '#3f8f4f'), (-2.3, 170, '#2f7a42'), (-0.7, 160, '#4fa35f')):
        bx, by = 60, 1540; tx, ty = bx + L*math.cos(a), by + L*math.sin(a)
        ctx.move_to(bx, by); ctx.curve_to(bx + (tx-bx)*0.3 - 30, by + (ty-by)*0.5, tx - 20, ty + 20, tx, ty)
        ctx.curve_to(tx + 26, ty + 30, bx + (tx-bx)*0.4 + 30, by + (ty-by)*0.4, bx, by); fill_stroke(ctx, c_, 4)
    # power cable from laptop
    ctx.move_to(500, 1196); ctx.curve_to(560, 1260, 540, 1520, 600, 1570); ctx.set_line_width(5); col(ctx, '#1d1f26'); ctx.stroke()
    contact_shadow(ctx, 60, 1660, 70, 0.3)
    A.dust(ctx, 30, 6, a=0.16)
    if not finish: return s
    vignette(ctx); chip(ctx, 'КАБИНЕТ АРТУРА · 20:00', W/2, 225, 38, '#e3b23c')
    s.write_to_png('bg_office_v2.png')

# ------------------------------------------------------------------ checkpoint
def checkpoint(finish=True):
    s, ctx = A.checkpoint(finish=False)
    ao(ctx, FL, 60, 0.28)
    # cable tray along the ceiling
    ctx.rectangle(0, 240, W, 26); fill_stroke(ctx, '#9aa3a9', 4)
    for xx in range(0, W, 60): ctx.move_to(xx, 240); ctx.line_to(xx, 266); ctx.set_line_width(3); col(ctx, '#7d868c'); ctx.stroke()
    # night + rain behind the exit door glass, push bar
    ctx.save(); ctx.rectangle(590, 600, 240, 380); ctx.clip()
    g = cairo.LinearGradient(0, 600, 0, 980); g.add_color_stop_rgb(0, *hx('#16202c')); g.add_color_stop_rgb(1, *hx('#24384a')); ctx.rectangle(590, 600, 240, 380); ctx.set_source(g); ctx.fill()
    g = cairo.RadialGradient(780, 660, 4, 780, 660, 120); g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.8); g.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
    ctx.rectangle(590, 600, 240, 380); ctx.set_source(g); ctx.fill()
    ctx.move_to(780, 668); ctx.line_to(780, 980); ctx.set_line_width(6); col(ctx, '#0c1218'); ctx.stroke()
    rnd = random.Random(5)
    for _ in range(40):
        x = rnd.uniform(590, 830); y = rnd.uniform(600, 980); ctx.move_to(x, y); ctx.line_to(x-6, y+28); ctx.set_line_width(2); col(ctx, '#9fc4e8', 0.45); ctx.stroke()
    ctx.restore()
    ctx.rectangle(590, 600, 240, 380); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 600, 1060, 220, 26, 10); fill_stroke(ctx, '#c8ced6', 4)
    poly(ctx, [(570, FL), (850, FL), (870, FL+40), (550, FL+40)], '#3a3d48', 4)
    # wall clock + extinguisher + notice
    clock(ctx, 960, 470, 48, 20, 7)
    extinguisher(ctx, 490, 1540, 0.85)
    rrect(ctx, 860, 640, 180, 120, 6); fill_stroke(ctx, '#ffffff', 4)
    text(ctx, 'БЕЗ ПРОПУСКА', 950, 690, 20, '#b8322a'); text(ctx, 'НЕ ВЫПУСКАЕМ', 950, 720, 20, '#b8322a')
    # booth inside: keys board, chair, kettle + mug, photo taped to the glass (plot hint)
    ctx.save(); ctx.rectangle(20, 760, 360, 300); ctx.clip()
    rrect(ctx, 250, 790, 110, 80, 4); fill_stroke(ctx, '#c49a6c', 4)
    for r in range(2):
        for c_ in range(3):
            kx, ky = 268 + c_*34, 808 + r*34; ellipse(ctx, kx, ky, 3, 3, OUT, 0)
            ctx.move_to(kx, ky); ctx.line_to(kx, ky+18); ctx.set_line_width(4); col(ctx, '#d7b24a'); ctx.stroke()
    rrect(ctx, 230, 930, 120, 140, 20); fill_stroke(ctx, '#15181d', 4)
    poly(ctx, [(70, 1050), (120, 1050), (116, 1000), (74, 1000)], '#c8ced6', 4); ctx.arc(120, 1024, 12, -1.3, 1.3); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 150, 1012, 30, 38, 5); fill_stroke(ctx, '#d43b30', 3)
    ctx.restore()
    polaroid(ctx, 330, 1000, -0.1)
    ctx.save(); ctx.rectangle(20, 760, 360, 300); ctx.clip()
    for k in range(3):
        ctx.move_to(20 + k*120, 760); ctx.line_to(140 + k*120, 1060); ctx.set_line_width(10); col(ctx, '#ffffff', 0.08); ctx.stroke()
    ctx.restore()
    # counter: logbook with pen on a string, pass cards
    poly(ctx, [(30, 1060), (170, 1052), (180, 1088), (40, 1094)], '#f4efe4', 4)
    ctx.move_to(104, 1056); ctx.line_to(110, 1090); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    for k in range(3): ctx.move_to(46, 1066+k*8); ctx.line_to(96, 1064+k*8); ctx.set_line_width(2); col(ctx, '#9a9a9a'); ctx.stroke()
    ctx.move_to(200, 1070); ctx.line_to(210, 1080); ctx.set_line_width(5); col(ctx, '#1c4fa0'); ctx.stroke()
    ctx.move_to(210, 1080); ctx.curve_to(220, 1120, 180, 1140, 170, 1100); ctx.set_line_width(2); col(ctx, OUT); ctx.stroke()
    for k in range(3):
        rrect(ctx, 260 + k*12, 1058 - k*4, 60, 34, 4); fill_stroke(ctx, ['#ffffff', '#cfe8ff', '#ffe0e0'][k], 3)
    # booth front sticker
    rrect(ctx, 60, 1200, 320, 70, 8); fill_stroke(ctx, '#f2c230', 4)
    text(ctx, 'ВХОД ТОЛЬКО ПО ПРОПУСКУ', 220, 1244, 20, OUT)
    # floor: trash bin, scuffs, wet-floor sign
    poly(ctx, [(780, 1480), (850, 1480), (842, 1580), (788, 1580)], '#5a6470', 5)
    specks(ctx, (0, FL+30, W, H), 22, 7, '#3a3a3a', 0.1, (8, 22))
    wet_sign(ctx, 140, 1880)
    A.dust(ctx, 25, 13, a=0.14)
    if not finish: return s
    vignette(ctx); chip(ctx, 'ПРОХОДНАЯ · 20:07', W/2, 225, 38, '#6b8fd6')
    s.write_to_png('bg_checkpoint_v2.png')

if __name__ == '__main__':
    warehouse(); office(); checkpoint(); print('ok')
