"""«Свидетель» — detail pass v2: more objects, texture, light, and story hints."""
import cairo, math, random, numpy as np
from scene2 import OUT, hx, col, path, fill_stroke, poly, ellipse, rrect, setfont, chip
from scene3 import contact_shadow
from pilot_bg2 import text, clock, specks, ao
import svid_bg as B
from svid_bg import glow, grad

W, H = 1080, 1920
R = random.Random(21)

def book_row(ctx, x, y, w, h_max, seed):
    rnd = random.Random(seed); xx = x
    while xx < x + w - 12:
        bw = rnd.randint(14, 26); bh = rnd.randint(int(h_max*0.65), h_max)
        if rnd.random() < 0.12:   # leaning book
            ctx.save(); ctx.translate(xx, y); ctx.rotate(-0.25); ctx.rectangle(0, -bh, bw, bh); fill_stroke(ctx, rnd.choice(['#d43b30', '#2f63b8', '#e3b23c', '#3f8f4f', '#7d5a8a']), 3); ctx.restore(); xx += bw + 14; continue
        ctx.rectangle(xx, y - bh, bw, bh); fill_stroke(ctx, rnd.choice(['#d43b30', '#2f63b8', '#e3b23c', '#3f8f4f', '#7d5a8a', '#e9e4d8', '#c8845c']), 3)
        ctx.move_to(xx + 3, y - bh + 10); ctx.line_to(xx + bw - 3, y - bh + 10); ctx.set_line_width(2); col(ctx, '#ffffff', 0.5); ctx.stroke()
        xx += bw + 2

def fairy_lights(ctx, x0, y0, x1, y1, sag, n, f=0):
    ctx.move_to(x0, y0); ctx.curve_to(x0 + (x1-x0)*0.3, y0 + sag, x0 + (x1-x0)*0.7, y1 + sag, x1, y1); ctx.set_line_width(2.5); col(ctx, '#1a1d24'); ctx.stroke()
    for k in range(n):
        t = (k + 0.5)/n; x = (1-t)**3*x0 + 3*(1-t)**2*t*(x0+(x1-x0)*0.3) + 3*(1-t)*t*t*(x0+(x1-x0)*0.7) + t**3*x1
        y = (1-t)**3*y0 + 3*(1-t)**2*t*(y0+sag) + 3*(1-t)*t*t*(y1+sag) + t**3*y1
        c = ['#ffd166', '#ff6b6b', '#6bd3ff', '#9cff8a'][k % 4]; glow(ctx, x, y + 6, 26, c, 0.45); ellipse(ctx, x, y + 6, 5, 7, c, 2)

def note(ctx, x, y, ang, c, lines, size=15, w=110, h=None):
    ctx.new_path()
    h = h or (24 + 20*len(lines))
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.rectangle(-w/2, -h/2, w, h); fill_stroke(ctx, c, 3)
    for i, t in enumerate(lines): text(ctx, t, 0, -h/2 + 22 + i*20, size, '#2a2a2a')
    ctx.rectangle(-14, -h/2 - 6, 28, 12); col(ctx, '#d9d2b8', 0.85); ctx.fill(); ctx.restore()

# ================================================================ room
def room(finish=True):
    s, ctx = B.room(finish=False)
    # bookshelf on the upper left wall with a globe and a trophy
    for i, y in enumerate((700, 860)):
        ctx.rectangle(0, y, 250, 16); fill_stroke(ctx, '#6b4a30', 4)
    book_row(ctx, 6, 700, 150, 90, 1); book_row(ctx, 6, 860, 120, 80, 2)
    ellipse(ctx, 200, 664, 30, 30, '#2f8fbf', 4); ctx.move_to(176, 650); ctx.curve_to(196, 640, 214, 668, 226, 660); ctx.set_line_width(5); col(ctx, '#3f8f4f'); ctx.stroke()
    ctx.rectangle(196, 694, 8, 8); fill_stroke(ctx, '#6b4a30', 2)
    poly(ctx, [(170, 860), (210, 860), (204, 840), (176, 840)], '#e3b23c', 3); ellipse(ctx, 190, 820, 18, 16, '#e3b23c', 3)
    # fairy lights over the window, pinned photos on a string
    fairy_lights(ctx, 120, 300, 960, 300, 70, 16)
    for k, x in enumerate((430, 520, 610)):
        ctx.save(); ctx.translate(x, 330 + (k % 2)*10); ctx.rotate([-0.08, 0.05, -0.04][k])
        ctx.rectangle(-30, 0, 60, 70); fill_stroke(ctx, '#fbfaf6', 3); ctx.rectangle(-24, 6, 48, 44); col(ctx, ['#8fc1e0', '#e8b4a0', '#a0d0a0'][k]); ctx.fill(); ctx.restore()
    # binoculars on the sill (you watch the yard) + a notebook "НАБЛЮДЕНИЯ"
    for dx in (0, 34):
        rrect(ctx, 600 + dx, 1050, 30, 44, 8); fill_stroke(ctx, '#2a2d36', 4); ellipse(ctx, 615 + dx, 1050, 13, 6, '#6bd3ff', 3)
    ctx.rectangle(626, 1066, 10, 12); fill_stroke(ctx, '#2a2d36', 2)
    ctx.save(); ctx.translate(720, 1076); ctx.rotate(-0.06); rrect(ctx, -46, -22, 92, 44, 4); fill_stroke(ctx, '#e3b23c', 3)
    text(ctx, 'НАБЛЮДЕНИЯ', 0, 6, 11, '#2a2a2a'); ctx.restore()
    # desk clutter: headphones, cup with pencils, sticky notes on the wall
    ctx.new_path(); ctx.arc(1000, 1370, 30, math.pi, 0); ctx.set_line_width(8); col(ctx, '#d43b30'); ctx.stroke()
    for x in (970, 1030): ellipse(ctx, x, 1382, 12, 14, '#2a2d36', 3)
    rrect(ctx, 222, 1188, 30, 40, 6); fill_stroke(ctx, '#26a39d', 3)
    for k, c in enumerate(('#d43b30', '#2f63b8', '#e3b23c')): ctx.move_to(228 + k*8, 1188); ctx.line_to(224 + k*11, 1156); ctx.set_line_width(5); col(ctx, c); ctx.stroke()
    note(ctx, 60, 990, -0.1, '#ffe066', ['контрольная', 'вторник'], 12, 100)
    note(ctx, 180, 1010, 0.08, '#ff9fb2', ['мама до 8:00'], 12, 110)
    # chair with a hoodie, backpack and skateboard on the floor, socks
    ctx.rectangle(230, 1300, 120, 18); fill_stroke(ctx, '#8a5838', 4); ctx.rectangle(240, 1180, 14, 380); fill_stroke(ctx, '#7a4c2c', 3)
    poly(ctx, [(236, 1190), (300, 1190), (330, 1320), (226, 1330)], '#7d5a8a', 4)
    rrect(ctx, 690, 1560, 150, 170, 26); fill_stroke(ctx, '#2f63b8', 5); rrect(ctx, 715, 1620, 100, 60, 12); fill_stroke(ctx, '#2a4f9a', 4)
    ctx.save(); ctx.translate(960, 1660); ctx.rotate(-1.2); rrect(ctx, -26, -160, 52, 320, 26); fill_stroke(ctx, '#e3b23c', 5)
    for y in (-110, 110): ellipse(ctx, -30, y, 9, 9, '#ffffff', 3); ellipse(ctx, 30, y, 9, 9, '#ffffff', 3)
    ctx.restore()
    for x, y in ((420, 1830), (470, 1860)): ellipse(ctx, x, y, 28, 12, '#e9e4d8', 3)
    # window-frame shadow cross on the floor (moonlight)
    for (a, b) in (((560, 1590), (720, 1920)), ((330, 1700), (940, 1700))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(22); col(ctx, '#0b0f1a', 0.35); ctx.stroke()
    # bed: pillow + phone glowing face-down on the blanket
    rrect(ctx, 930, 1400, 70, 36, 8); fill_stroke(ctx, '#1d1f26', 3); glow(ctx, 965, 1418, 70, '#6bd3ff', 0.2)
    specks(ctx, (0, 240, W, 1540), 60, 31, '#ffffff', 0.05, (6, 14))
    if not finish: return s, ctx
    chip(ctx, 'НОЧЬ · 02:47', W/2, 225, 38, '#26a39d'); s.write_to_png('svid_room_v2.png')

# ================================================================ yard
def yard(finish=True):
    s, ctx = B.yard(finish=False)
    # balconies with laundry, plants, satellite dishes, AC units on the panel house
    for (x, y) in ((30, 640), (330, 790), (790, 940), (180, 1090)):
        rrect(ctx, x - 10, y + 88, 132, 46, 4); fill_stroke(ctx, '#3a4562', 4)
        for k in range(5): ctx.move_to(x + k*28, y + 92); ctx.line_to(x + k*28, y + 130); ctx.set_line_width(3); col(ctx, '#222c45'); ctx.stroke()
    ctx.move_to(40, 610); ctx.line_to(150, 610); ctx.set_line_width(2); col(ctx, '#8a8f99'); ctx.stroke()
    for k, c in enumerate(('#d43b30', '#e9e4d8', '#2f63b8')):
        poly(ctx, [(52 + k*34, 610), (78 + k*34, 610), (80 + k*34, 650), (50 + k*34, 650)], c, 2)
    for (x, y) in ((900, 480), (190, 780)):
        ellipse(ctx, x, y, 26, 30, '#c8ced6', 4); ctx.move_to(x, y); ctx.line_to(x + 22, y - 12); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    for (x, y) in ((470, 700), (820, 1010), (40, 1000)):
        rrect(ctx, x, y, 70, 46, 6); fill_stroke(ctx, '#d9d2c2', 4)
        for k in range(4): ctx.move_to(x + 8, y + 10 + k*9); ctx.line_to(x + 62, y + 10 + k*9); ctx.set_line_width(2); col(ctx, '#a9a294'); ctx.stroke()
    # a curtain-twitch silhouette in a dark window — someone else is watching
    ctx.rectangle(870, 790, 110, 90); col(ctx, '#2a3a5a'); ctx.fill()
    ellipse(ctx, 940, 820, 16, 18, '#0a0c12', 0); poly(ctx, [(918, 880), (962, 880), (956, 838), (924, 838)], '#0a0c12', 0)
    ctx.move_to(880, 790); ctx.curve_to(900, 820, 890, 850, 906, 880); ctx.set_line_width(10); col(ctx, '#e9e4d8', 0.7); ctx.stroke()
    # graffiti + posters on garages, bicycle, sandbox, hopscotch, manhole
    ctx.select_font_face('Caveat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(26)
    ctx.move_to(8, 1180); col(ctx, '#ff6b9a', 0.85); ctx.show_text('ВАСЯ БЫЛ ТУТ')
    ctx.save(); ctx.translate(250, 1220); ctx.rotate(0.05); ctx.rectangle(-30, -36, 60, 72); fill_stroke(ctx, '#fbfaf6', 3)
    text(ctx, 'ПРОПАЛ', 0, -14, 12, '#d43b30'); ellipse(ctx, 0, 12, 14, 12, '#c8845c', 2); ctx.restore()
    for x in (120, 230): ellipse(ctx, x, 1660, 38, 38, '#1d1f26', 5); ellipse(ctx, x, 1660, 26, 26, '#16241c', 0)
    ctx.move_to(120, 1660); ctx.line_to(170, 1600); ctx.line_to(230, 1660); ctx.move_to(170, 1600); ctx.line_to(150, 1580); ctx.move_to(170, 1600); ctx.line_to(205, 1590)
    ctx.set_line_width(7); col(ctx, '#d43b30'); ctx.stroke()
    poly(ctx, [(30, 1720), (210, 1720), (230, 1790), (10, 1790)], '#8a6a3a', 5); poly(ctx, [(44, 1730), (198, 1730), (212, 1780), (28, 1780)], '#d9c08a', 0)
    ellipse(ctx, 120, 1756, 18, 8, '#d43b30', 3)
    for k in range(4):
        ctx.rectangle(330 + k*12 + (k % 2)*40, 1420 + k*70, 56, 50); ctx.set_line_width(3); col(ctx, '#d9d2c2', 0.6); ctx.stroke()
        text(ctx, str(k + 1), 358 + k*12 + (k % 2)*40, 1454 + k*70, 22, '#d9d2c2')
    ellipse(ctx, 440, 1880, 60, 20, '#2a2d36', 4)
    # ground fog
    for k in range(5):
        y = 1460 + k*60; g = grad(ctx, 0, y - 40, 0, y + 40, [(0, '#9fb4cc', 0), (0.5, '#9fb4cc', 0.07), (1, '#9fb4cc', 0)])
        ctx.rectangle(0, y - 40, W, 80); ctx.set_source(g); ctx.fill()
    # moths around the entrance lamp
    for k in range(5): ellipse(ctx, 270 + R.uniform(-60, 60), 1050 + R.uniform(-50, 30), 4, 3, '#ffffff', 0, 0.8)
    if not finish: return s, ctx
    chip(ctx, 'ДВОР · 02:47', W/2, 225, 38, '#ff5a5a'); s.write_to_png('svid_yard_v2.png')

# ================================================================ kitchen
def kitchen(finish=True):
    s, ctx = B.kitchen(finish=False)
    # wall shelf with plates, jars and spices
    ctx.rectangle(20, 560, 280, 16); fill_stroke(ctx, '#8a5838', 4); ctx.rectangle(20, 760, 280, 16); fill_stroke(ctx, '#8a5838', 4)
    for k, c in enumerate(('#2f63b8', '#ffffff', '#d43b30')): ellipse(ctx, 60 + k*80, 500, 36, 56, c, 4); ellipse(ctx, 60 + k*80, 500, 20, 34, '#ffffff', 0, 0.4)
    for k, (c, lab) in enumerate((('#e8b860', 'МУКА'), ('#c8845c', 'ЧАЙ'), ('#d9d2c2', 'СОЛЬ'), ('#7fb069', 'ГРЕЧА'))):
        rrect(ctx, 30 + k*66, 680, 54, 80, 8); fill_stroke(ctx, '#e9eef0', 3); ctx.rectangle(34 + k*66, 712, 46, 44); col(ctx, c); ctx.fill()
        rrect(ctx, 28 + k*66, 670, 58, 16, 4); fill_stroke(ctx, '#d43b30', 3); text(ctx, lab, 57 + k*66, 708, 11, '#2a2a2a')
    # hanging utensils rail
    ctx.move_to(40, 860); ctx.line_to(300, 860); ctx.set_line_width(6); col(ctx, '#8a8f99'); ctx.stroke()
    for k, kind in enumerate(('ladle', 'spatula', 'whisk', 'pan')):
        x = 70 + k*64; ctx.move_to(x, 860); ctx.line_to(x, 940); ctx.set_line_width(5); col(ctx, '#5c6573'); ctx.stroke()
        if kind == 'ladle': ellipse(ctx, x, 950, 18, 12, '#9aa3aa', 3)
        elif kind == 'spatula': rrect(ctx, x - 12, 940, 24, 40, 4); fill_stroke(ctx, '#2a2d36', 3)
        elif kind == 'whisk': ellipse(ctx, x, 958, 12, 22, '#ffffff', 3, 0.2)
        else: ellipse(ctx, x, 964, 30, 28, '#2a2d36', 4)
    # calendar with a date circled + radio on the fridge
    ctx.rectangle(840, 220 + 300, 0, 0)
    ctx.save(); ctx.translate(180, 380); ctx.rectangle(-70, -70, 140, 170); fill_stroke(ctx, '#ffffff', 4); ctx.rectangle(-70, -70, 140, 40); col(ctx, '#d43b30'); ctx.fill()
    text(ctx, 'ОКТЯБРЬ', 0, -42, 16, '#ffffff')
    for r in range(4):
        for c in range(5): ellipse(ctx, -52 + c*26, -6 + r*26, 4, 4, '#a9a294', 0)
    ctx.arc(-52 + 3*26, -6 + 2*26, 13, 0, 2*math.pi); ctx.set_line_width(4); col(ctx, '#d43b30'); ctx.stroke()
    text(ctx, 'ГЛЕБ', -52 + 3*26, -6 + 2*26 + 28, 11, '#d43b30'); ctx.restore()
    rrect(ctx, 880, 500, 150, 60, 10); fill_stroke(ctx, '#c8845c', 4); ellipse(ctx, 920, 530, 18, 18, '#2a2d36', 3)
    for k in range(4): ctx.move_to(950, 516 + k*8); ctx.line_to(1010, 516 + k*8); ctx.set_line_width(2); col(ctx, '#2a2d36'); ctx.stroke()
    ctx.move_to(1010, 500); ctx.line_to(1030, 450); ctx.set_line_width(3); col(ctx, '#8a8f99'); ctx.stroke()
    # fridge note + more magnets
    note(ctx, 900, 820, -0.06, '#ffe066', ['Ключ —', 'под ковриком', '— мама'], 13, 120)
    for (x, y, c) in ((1010, 760, '#3f8f4f'), (870, 1120, '#7d5a8a'), (1030, 1200, '#e3b23c')): rrect(ctx, x - 14, y - 10, 28, 20, 5); fill_stroke(ctx, c, 3)
    # window sill: jars with pickles and a cactus, towel on the oven, cat bowls
    for k in range(3):
        rrect(ctx, 400 + k*60, 860, 44, 40, 6); fill_stroke(ctx, '#e9eef0', 3); ctx.rectangle(404 + k*60, 870, 36, 26); col(ctx, ['#7fb069', '#d43b30', '#e8b860'][k]); ctx.fill()
    rrect(ctx, 650, 860, 40, 40, 4); fill_stroke(ctx, '#c8845c', 3); rrect(ctx, 658, 820, 24, 44, 10); fill_stroke(ctx, '#4fa35f', 3)
    poly(ctx, [(30, 1186), (110, 1186), (104, 1290), (36, 1290)], '#ffffff', 3)
    for y in (1210, 1240): ctx.move_to(32, y); ctx.line_to(108, y); ctx.set_line_width(5); col(ctx, '#d43b30'); ctx.stroke()
    for x, c in ((380, '#2f63b8'), (450, '#d43b30')): ellipse(ctx, x, 1600, 34, 12, c, 4)
    # sun patches on the wall and floor
    for (x, y, w, h) in ((380, 1010, 160, 200), (590, 1010, 160, 200)):
        path(ctx, [(x, y), (x + w, y), (x + w + 60, y + h), (x + 60, y + h)]); col(ctx, '#fff6d8', 0.28); ctx.fill()
    for (x, y) in ((470, 1680), (700, 1680)):
        path(ctx, [(x, y), (x + 170, y), (x + 220, y + 200), (x + 40, y + 200)]); col(ctx, '#fff1c4', 0.3); ctx.fill()
    ctx.save(); ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    glow(ctx, 600, 1200, 500, '#fff1c4', 0.25); ctx.restore()
    if not finish: return s, ctx
    chip(ctx, 'КУХНЯ · 07:30', W/2, 225, 38, '#e3b23c'); s.write_to_png('svid_kitchen_v2.png')

# ================================================================ landing
def landing(finish=True):
    s, ctx = B.landing(finish=False)
    # wires along the ceiling + electric cabinet with tangled cables
    for k, c in enumerate(('#1d1f26', '#8a8f99', '#d43b30')):
        ctx.move_to(0, 250 + k*10); ctx.line_to(W, 250 + k*10); ctx.set_line_width(4); col(ctx, c); ctx.stroke()
    rrect(ctx, 450, 330, 160, 240, 6); fill_stroke(ctx, '#b9c6b8', 5); rrect(ctx, 462, 342, 136, 216, 4); ctx.set_line_width(3); col(ctx, '#8a968a'); ctx.stroke()
    poly(ctx, [(530, 380), (514, 420), (532, 420), (516, 460)], '#e3b23c', 3); ellipse(ctx, 590, 450, 6, 10, '#8a8f99', 2)
    for k in range(3):
        ctx.move_to(470 + k*40, 570); ctx.curve_to(450 + k*40, 620, 520, 640, 480 + k*30, 700); ctx.set_line_width(4); col(ctx, ['#1d1f26', '#2f63b8', '#d43b30'][k]); ctx.stroke()
    # notices taped to the wall
    note(ctx, 530, 1010, -0.05, '#ffffff', ['СОБРАНИЕ', 'ЖИЛЬЦОВ', 'пт 19:00'], 13, 110)
    note(ctx, 470, 1300, 0.08, '#ffe066', ['САНТЕХНИК', '8-9XX-...'], 11, 100)
    ctx.save(); ctx.translate(590, 1330); ctx.rotate(-0.06); ctx.rectangle(-44, -60, 88, 120); fill_stroke(ctx, '#ffffff', 3)
    text(ctx, 'ПРОПАЛ', 0, -36, 13, '#d43b30'); ellipse(ctx, 0, 0, 22, 18, '#c8845c', 2); ellipse(ctx, -8, -4, 3, 3, OUT, 0); ellipse(ctx, 8, -4, 3, 3, OUT, 0)
    for k in range(5): ctx.rectangle(-40 + k*17, 40, 12, 20); col(ctx, '#e9e4d8'); ctx.fill_preserve(); ctx.set_line_width(1.5); col(ctx, '#a9a294'); ctx.stroke()
    ctx.restore()
    # scribbles and scratches on the paint
    ctx.select_font_face('Caveat', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(30)
    ctx.move_to(30, 1000); col(ctx, '#1d1f26', 0.5); ctx.show_text('Лена + Дима')
    for k in range(6):
        x = R.uniform(0, W); y = R.uniform(950, 1500); ctx.move_to(x, y); ctx.line_to(x + R.uniform(10, 40), y + R.uniform(-6, 6)); ctx.set_line_width(2); col(ctx, '#c9d6c8', 0.6); ctx.stroke()
    # fresh scratches around his lock + a smear of soil on the handle
    for k in range(4): ctx.move_to(684 + k*6, 1130); ctx.line_to(700 + k*7, 1170); ctx.set_line_width(2); col(ctx, '#c8ced6'); ctx.stroke()
    ellipse(ctx, 712, 1150, 14, 20, '#5a4030', 0, 0.7)
    # soil trail from the stairs to his door
    for k in range(9):
        x = 1060 - k*40; y = 1700 - k*16 + (k % 2)*14
        ctx.save(); ctx.translate(x, y); ctx.rotate(0.3); ellipse(ctx, 0, 0, 16, 8, '#5a4030', 0, 0.8); ctx.restore()
    # pram parked by the wall, potted ficus, fire-hose box
    for x in (130, 230): ellipse(ctx, x, 1880, 26, 26, '#1d1f26', 4)
    poly(ctx, [(100, 1850), (260, 1850), (270, 1760), (90, 1760)], '#7d5a8a', 5)
    ctx.arc(100, 1770, 70, math.pi, 1.5*math.pi); ctx.line_to(100, 1770); ctx.close_path(); fill_stroke(ctx, '#5e4470', 5)
    ctx.move_to(270, 1760); ctx.line_to(310, 1700); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    poly(ctx, [(980, 1500), (1060, 1500), (1050, 1560), (990, 1560)], '#c8845c', 4)
    for a in (-2.2, -1.8, -1.4, -1.0):
        ctx.move_to(1020, 1500); ctx.line_to(1020 + 90*math.cos(a), 1500 + 90*math.sin(a)); ctx.set_line_width(16); col(ctx, '#3f8f4f'); ctx.stroke()
    rrect(ctx, 20, 380, 120, 150, 6); fill_stroke(ctx, '#d43b30', 5); ellipse(ctx, 80, 450, 36, 36, '#ffffff', 3, 0.3)
    text(ctx, 'ПК', 80, 512, 16, '#ffffff')
    if not finish: return s, ctx
    chip(ctx, 'ПЛОЩАДКА · 5 ЭТАЖ', W/2, 225, 38, '#8a8f5a'); s.write_to_png('svid_landing_v2.png')

if __name__ == '__main__':
    room(); yard(); kitchen(); landing(); print('ok')
