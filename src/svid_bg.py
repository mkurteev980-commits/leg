"""«Свидетель» — locations: room at night, yard at 02:47, kitchen in the morning, stair landing."""
import cairo, math, random, numpy as np
from scene2 import OUT, hx, col, path, fill_stroke, poly, ellipse, rrect, setfont, chip
from scene3 import contact_shadow
from pilot_bg2 import text, clock, specks, ao

W, H = 1080, 1920
def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)
def grad(ctx, x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c, *a in stops: g.add_color_stop_rgba(o, *hx(c), a[0] if a else 1)
    return g
def glow(ctx, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 1, x, y, r); g.add_color_stop_rgba(0, *hx(c), a); g.add_color_stop_rgba(1, *hx(c), 0)
    ctx.rectangle(x - r, y - r, 2*r, 2*r); ctx.set_source(g); ctx.fill()

# -------------------------------------------------------------- shared pieces
def apple_tree(ctx, x, y, s=1.0, night=True, apples=True):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    trunk = '#3b2a20' if night else '#6b4a30'
    poly(ctx, [(-34, 0), (34, 0), (24, -200), (70, -300), (50, -310), (10, -230), (-10, -320), (-34, -310), (-14, -200)], trunk, 6)
    leaf = ['#1f3b34', '#244a3e', '#2b5546'] if night else ['#3f8f4f', '#4fa35f', '#367f45']
    rnd = random.Random(4)
    for k in range(26):
        a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(40, 190)
        cx, cy = r*math.cos(a)*1.25, -330 + r*math.sin(a)*0.8
        ellipse(ctx, cx, cy, rnd.uniform(60, 95), rnd.uniform(50, 80), leaf[k % 3], 5)
    if apples:
        for k in range(14):
            a = rnd.uniform(0, 2*math.pi); r = rnd.uniform(40, 170)
            ellipse(ctx, r*math.cos(a)*1.2, -330 + r*math.sin(a)*0.75, 11, 11, '#8a2a2a' if night else '#d43b30', 3)
    ctx.restore()

def building_windows(ctx, x0, y0, cols, rows, w, h, gx, gy, lit_set, seed=1, night=True):
    rnd = random.Random(seed)
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c*(w + gx), y0 + r*(h + gy)
            lit = (r, c) in lit_set or (night and rnd.random() < 0.12)
            ctx.rectangle(x, y, w, h)
            col(ctx, '#ffd98a' if lit else ('#223049' if night else '#a9c7d8')); ctx.fill_preserve(); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
            ctx.move_to(x + w/2, y); ctx.line_to(x + w/2, y + h); ctx.move_to(x, y + h*0.4); ctx.line_to(x + w, y + h*0.4)
            ctx.set_line_width(3); col(ctx, OUT, 0.7); ctx.stroke()
            if lit:
                ctx.rectangle(x + 4, y + 4, w*0.3, h - 8); col(ctx, '#c76b4a', 0.6); ctx.fill()

# -------------------------------------------------------------- 1. room at night
def room(finish=True):
    s, ctx = canvas(); FL = 1560
    ctx.rectangle(0, 0, W, FL); ctx.set_source(grad(ctx, 0, 0, 0, FL, [(0, '#2a3550'), (1, '#1d2538')])); ctx.fill()
    col(ctx, '#33405e')      # wallpaper: small stars / dots
    for row, yy in enumerate(range(260, FL, 70)):
        for xx in range(0, W + 70, 70):
            ellipse(ctx, xx + (35 if row % 2 else 0), yy, 5, 5, '#3a4868', 0)
    ctx.rectangle(0, 0, W, 230); col(ctx, '#232c42'); ctx.fill()
    ctx.move_to(0, 232); ctx.line_to(W, 232); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    # big window with the yard outside
    wx0, wy0, wx1, wy1 = 260, 330, 820, 1080
    ctx.save(); ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.clip()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.set_source(grad(ctx, 0, wy0, 0, wy1, [(0, '#0e1630'), (1, '#24365a')])); ctx.fill()
    ellipse(ctx, 700, 420, 46, 46, '#f4f1d8', 0); glow(ctx, 700, 420, 160, '#cfe0ff', 0.25)
    for k in range(30): ellipse(ctx, random.Random(k).uniform(wx0, wx1), random.Random(k+50).uniform(wy0, 620), 2, 2, '#ffffff', 0, 0.7)
    poly(ctx, [(wx0, 700), (wx0 + 180, 700), (wx0 + 180, 560), (wx0 + 300, 560), (wx0 + 300, 700), (wx1, 700), (wx1, wy1), (wx0, wy1)], '#121a2c', 4)
    building_windows(ctx, wx0 + 20, 590, 2, 1, 50, 60, 30, 0, {(0, 1)}, 2)
    col(ctx, '#1b2a2a'); ctx.rectangle(wx0, 880, wx1 - wx0, 200); ctx.fill()
    glow(ctx, 380, 760, 190, '#ffd98a', 0.35)                       # street lamp
    ctx.move_to(380, 1080); ctx.line_to(380, 770); ctx.set_line_width(8); col(ctx, '#0b0f18'); ctx.stroke()
    ellipse(ctx, 380, 765, 18, 10, '#ffe7a8', 3)
    apple_tree(ctx, 620, 990, 0.62)
    ellipse(ctx, 560, 1000, 70, 14, '#4a3324', 0)                   # fresh dug earth
    # the neighbour digging: tiny silhouette with a torch beam
    poly(ctx, [(498, 1000), (520, 1000), (522, 950), (504, 950)], '#0a0c12', 0)
    ellipse(ctx, 512, 940, 10, 10, '#0a0c12', 0)
    ctx.move_to(520, 960); ctx.line_to(552, 990); ctx.set_line_width(4); col(ctx, '#0a0c12'); ctx.stroke()
    ctx.move_to(506, 952); ctx.line_to(440, 1000); ctx.line_to(480, 1010); ctx.close_path(); col(ctx, '#fff2b0', 0.35); ctx.fill()
    ctx.restore()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.set_line_width(26); col(ctx, '#e9e4d8'); ctx.stroke()
    ctx.rectangle(wx0 - 13, wy0 - 13, wx1 - wx0 + 26, wy1 - wy0 + 26); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.move_to(540, wy0); ctx.line_to(540, wy1); ctx.move_to(wx0, 650); ctx.line_to(wx1, 650); ctx.set_line_width(14); col(ctx, '#e9e4d8'); ctx.stroke()
    rrect(ctx, wx0 - 40, wy1 + 6, wx1 - wx0 + 80, 34, 6); fill_stroke(ctx, '#d9d2c2', 5)            # sill
    for k, c in enumerate(('#c8845c', '#5fae8f')):                                                  # pots
        poly(ctx, [(300 + k*80, wy1 + 6), (350 + k*80, wy1 + 6), (344 + k*80, wy1 - 44), (306 + k*80, wy1 - 44)], c, 4)
        ellipse(ctx, 325 + k*80, wy1 - 60, 26, 22, '#3f8f4f', 4)
    # curtains (polka dots)
    for x0, x1, sgn in ((150, 300, 1), (780, 930, -1)):
        ctx.move_to(x0, 280); ctx.line_to(x1, 280); ctx.curve_to(x1 - 30*sgn, 700, x1 + 10*sgn, 1000, x1 - 20*sgn, 1180); ctx.line_to(x0, 1180); ctx.close_path()
        fill_stroke(ctx, '#7a3b4a', 6)
        for yy in range(320, 1160, 60):
            for xx in range(x0 + 20, x1 - 10, 50): ellipse(ctx, xx + (yy//60 % 2)*20, yy, 6, 6, '#a65a6a', 0)
    ctx.rectangle(120, 266, 840, 14); fill_stroke(ctx, '#8a8f99', 4)
    # radiator under the window
    rrect(ctx, 340, 1150, 400, 200, 10); fill_stroke(ctx, '#d9d2c2', 5)
    for k in range(9): rrect(ctx, 356 + k*42, 1164, 30, 172, 12); ctx.set_line_width(3); col(ctx, '#a9a294'); ctx.stroke()
    # desk with lamp, laptop, alarm clock 02:47, phone charging
    ctx.rectangle(0, 1180, 260, 24); fill_stroke(ctx, '#8a5838', 5); ctx.rectangle(20, 1204, 30, 360); fill_stroke(ctx, '#7a4c2c', 5)
    rrect(ctx, 70, 1100, 140, 80, 10); fill_stroke(ctx, '#1d1f26', 5)
    setfont(ctx, 52); ctx.move_to(78, 1160); col(ctx, '#ff4d3d'); ctx.show_text('02:47'); glow(ctx, 140, 1140, 120, '#ff4d3d', 0.18)
    poly(ctx, [(40, 1180), (60, 1060), (80, 1060), (70, 1180)], '#2a2d36', 4)
    rrect(ctx, 150, 1172, 90, 10, 3); fill_stroke(ctx, '#3a3d48', 3)
    ctx.move_to(195, 1180); ctx.curve_to(220, 1260, 180, 1360, 240, 1420); ctx.set_line_width(4); col(ctx, '#e8e8e8'); ctx.stroke()
    # bed on the right with a striped blanket
    poly(ctx, [(860, 1300), (1080, 1300), (1080, 1560), (860, 1560)], '#5a3a28')
    rrect(ctx, 880, 1180, 220, 130, 16); fill_stroke(ctx, '#e9e4d8', 5)
    poly(ctx, [(840, 1300), (1080, 1300), (1080, 1460), (820, 1460)], '#3f6f9a', 5)
    for k in range(4):
        ctx.move_to(840 + k*60, 1300); ctx.line_to(820 + k*65, 1460); ctx.set_line_width(14); col(ctx, '#e3b23c', 0.8); ctx.stroke()
    # posters on the wall
    for (x, y, w, h, c, t) in ((40, 360, 170, 230, '#d43b30', 'ROCK'), (900, 380, 150, 200, '#2f63b8', '★')):
        ctx.save(); ctx.translate(x + w/2, y + h/2); ctx.rotate(0.04 if x < 500 else -0.05)
        ctx.rectangle(-w/2, -h/2, w, h); fill_stroke(ctx, c, 5); text(ctx, t, 0, 20, 48, '#ffffff'); ctx.restore()
    # floor + rug + slippers
    ctx.rectangle(0, FL, W, H - FL); col(ctx, '#5a3a28'); ctx.fill()
    for k in range(8):
        y = FL + 10 + k*48; ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(3); col(ctx, '#4a2e20'); ctx.stroke()
    ctx.rectangle(0, FL - 30, W, 30); fill_stroke(ctx, '#e9e4d8', 4)
    ellipse(ctx, 540, 1760, 380, 110, '#8a3a52', 5); ellipse(ctx, 540, 1760, 300, 80, '#a65a6a', 0); ellipse(ctx, 540, 1760, 200, 50, '#8a3a52', 0)
    for dx in (-30, 40): ellipse(ctx, 300 + dx, 1680, 40, 18, '#26a39d', 4)
    ao(ctx, FL, 60, 0.35)
    # moonlight shaft through the window
    ctx.move_to(wx0 + 40, wy1); ctx.line_to(wx1 - 40, wy1); ctx.line_to(wx1 + 160, H); ctx.line_to(wx0 - 60, H); ctx.close_path()
    col(ctx, '#bcd2ff', 0.08); ctx.fill()
    specks(ctx, (300, 1100, 860, 1900), 40, 3, '#ffffff', 0.12, (1.5, 3))
    if not finish: return s, ctx
    chip(ctx, 'НОЧЬ · 02:47', W/2, 225, 38, '#26a39d')
    s.write_to_png('svid_room.png')

# -------------------------------------------------------------- 2. yard at 02:47
def yard(finish=True):
    s, ctx = canvas(); GY = 1280
    ctx.rectangle(0, 0, W, GY); ctx.set_source(grad(ctx, 0, 0, 0, GY, [(0, '#0b1226'), (1, '#1f2f4f')])); ctx.fill()
    rnd = random.Random(7)
    for k in range(70): ellipse(ctx, rnd.uniform(0, W), rnd.uniform(0, 520), rnd.uniform(1, 2.5), rnd.uniform(1, 2.5), '#ffffff', 0, rnd.uniform(0.4, 0.9))
    ellipse(ctx, 860, 300, 60, 60, '#f4f1d8', 0); glow(ctx, 860, 300, 240, '#cfe0ff', 0.22)
    # apartment block behind (panel house) with one lit window = yours
    poly(ctx, [(-20, 420), (1100, 420), (1100, GY), (-20, GY)], '#2a3552', 6)
    for yy in range(500, GY, 150):
        ctx.move_to(-20, yy - 20); ctx.line_to(1100, yy - 20); ctx.set_line_width(3); col(ctx, '#222c45'); ctx.stroke()
    building_windows(ctx, 30, 470, 7, 5, 110, 90, 42, 60, {(1, 4)}, 5)
    rrect(ctx, 640, 610, 116, 96, 6); ctx.set_line_width(6); col(ctx, '#26a39d'); ctx.stroke()   # your window highlighted
    # entrance with a canopy and lamp
    poly(ctx, [(160, 1080), (420, 1080), (420, GY), (160, GY)], '#3b2a20')
    poly(ctx, [(130, 1060), (450, 1060), (430, 1020), (150, 1020)], '#4a5570', 5)
    rrect(ctx, 220, 1100, 140, 180, 6); fill_stroke(ctx, '#5a3a28', 5); ellipse(ctx, 340, 1190, 7, 7, '#d8b36a', 3)
    glow(ctx, 290, 1050, 160, '#ffd98a', 0.4); ellipse(ctx, 290, 1040, 20, 10, '#ffe7a8', 3)
    rrect(ctx, 232, 1000, 116, 18, 4); fill_stroke(ctx, '#2f63b8', 3); text(ctx, 'ПОДЪЕЗД 2', 290, 1015, 14, '#ffffff')
    # ground: earth + grass + path
    ctx.rectangle(0, GY, W, H - GY); ctx.set_source(grad(ctx, 0, GY, 0, H, [(0, '#1f3328'), (1, '#16241c')])); ctx.fill()
    poly(ctx, [(240, GY), (340, GY), (520, H), (60, H)], '#3a3f48', 0)
    for k in range(60):
        x = rnd.uniform(0, W); y = rnd.uniform(GY + 20, H)
        ctx.move_to(x, y); ctx.line_to(x + rnd.uniform(-6, 6), y - rnd.uniform(10, 22)); ctx.set_line_width(3); col(ctx, '#2f4a38'); ctx.stroke()
    # garages on the left
    for k in range(2):
        x = -40 + k*200; poly(ctx, [(x, 1160), (x + 190, 1160), (x + 190, 1330), (x, 1330)], '#4a5260', 5)
        ctx.rectangle(x + 20, 1190, 150, 130); fill_stroke(ctx, '#5c6573', 4)
        for yy in range(1200, 1320, 18): ctx.move_to(x + 24, yy); ctx.line_to(x + 166, yy); ctx.set_line_width(2); col(ctx, '#47505d'); ctx.stroke()
    # the old apple tree + fresh dug hole + shovel stuck in the ground + torch on the ground
    apple_tree(ctx, 700, 1500, 1.25)
    ellipse(ctx, 600, 1540, 170, 38, '#4a3324', 5); ellipse(ctx, 600, 1530, 110, 20, '#2a1c14', 0)
    for k in range(10): ellipse(ctx, 480 + rnd.uniform(0, 240), 1520 + rnd.uniform(-20, 30), rnd.uniform(8, 16), rnd.uniform(6, 10), '#5a4030', 3)
    if not globals().get('NO_SHOVEL'):
        ctx.save(); ctx.translate(760, 1540); ctx.rotate(0.25); ctx.rectangle(-7, -280, 14, 280); fill_stroke(ctx, '#8a5a32', 4)
        poly(ctx, [(-30, -10), (30, -10), (26, 60), (0, 80), (-26, 60)], '#9aa3aa', 5); ctx.restore()
    rrect(ctx, 420, 1560, 70, 26, 6); fill_stroke(ctx, '#2a2d36', 4)
    ctx.move_to(490, 1566); ctx.line_to(700, 1520); ctx.line_to(700, 1600); ctx.line_to(490, 1584); ctx.close_path(); col(ctx, '#fff2b0', 0.28); ctx.fill()
    # bench, swing, bins, police car (his), cat with glowing eyes
    ctx.rectangle(860, 1640, 200, 18); fill_stroke(ctx, '#7a4c2c', 4); ctx.rectangle(860, 1600, 200, 16); fill_stroke(ctx, '#7a4c2c', 4)
    for x in (876, 1036): ctx.rectangle(x, 1658, 12, 60); fill_stroke(ctx, '#2a2d36', 3)
    ctx.move_to(40, 1380); ctx.line_to(140, 1380); ctx.set_line_width(8); col(ctx, '#5c6573'); ctx.stroke()
    for x in (50, 130): ctx.move_to(x, 1380); ctx.line_to(x - 20, 1560); ctx.stroke()
    ctx.move_to(80, 1380); ctx.line_to(80, 1480); ctx.move_to(110, 1380); ctx.line_to(110, 1480); ctx.set_line_width(3); col(ctx, '#8a8f99'); ctx.stroke()
    rrect(ctx, 66, 1478, 58, 12, 3); fill_stroke(ctx, '#d43b30', 3)
    for k, c in enumerate(('#2f6b55', '#2f6b55')):
        poly(ctx, [(900 + k*90, 1300), (980 + k*90, 1300), (972 + k*90, 1420), (908 + k*90, 1420)], c, 5)
    poly(ctx, [(430, 1330), (760, 1330), (740, 1270), (640, 1240), (520, 1240), (470, 1270)], '#e9e4d8', 5)   # car body
    poly(ctx, [(520, 1250), (640, 1250), (700, 1280), (490, 1280)], '#2a3552', 4)
    ctx.rectangle(430, 1300, 330, 14); col(ctx, '#2f63b8'); ctx.fill(); text(ctx, 'ПОЛИЦИЯ', 595, 1296, 18, '#2f63b8')
    rrect(ctx, 570, 1226, 50, 14, 4); fill_stroke(ctx, '#d43b30', 3)
    for x in (490, 700): ellipse(ctx, x, 1334, 24, 24, '#1d1f26', 4)
    ellipse(ctx, 980, 1290, 22, 16, '#14161c', 0); ellipse(ctx, 970, 1286, 4, 4, '#ffe066', 0); ellipse(ctx, 986, 1286, 4, 4, '#ffe066', 0)
    poly(ctx, [(962, 1278), (968, 1266), (974, 1278)], '#14161c', 0); poly(ctx, [(984, 1278), (990, 1266), (996, 1278)], '#14161c', 0)
    # puddle with the moon, fallen apples, boot prints from the hole to the entrance
    ellipse(ctx, 220, 1800, 150, 34, '#24365a', 4); ellipse(ctx, 260, 1796, 22, 8, '#f4f1d8', 0, 0.8)
    for x, y in ((820, 1620), (900, 1560), (540, 1640), (980, 1700), (660, 1700)): ellipse(ctx, x, y, 12, 11, '#8a2a2a', 3)
    for k in range(8):
        t = k/7; x = 560 + (300 - 560)*t + (12 if k % 2 else -12); y = 1600 + (1300 - 1600)*t
        ctx.save(); ctx.translate(x, y); ctx.rotate(-0.6); ellipse(ctx, 0, 0, 13 - 4*t, 7 - 2*t, '#4a3324', 0, 0.9); ctx.restore()
    for k in range(120):
        x = rnd.uniform(0, W); y = rnd.uniform(1600, H)
        ctx.move_to(x, y); ctx.line_to(x + rnd.uniform(-8, 8), y - rnd.uniform(14, 30)); ctx.set_line_width(3); col(ctx, '#2a4434'); ctx.stroke()
    for k in range(14):
        x = rnd.uniform(0, W); y = rnd.uniform(1450, H); ctx.save(); ctx.translate(x, y); ctx.rotate(rnd.uniform(0, 3))
        ellipse(ctx, 0, 0, 10, 5, rnd.choice(['#8a6a2a', '#6b4a2a', '#9a5a2a']), 0, 0.9); ctx.restore()
    specks(ctx, (0, 600, W, 1500), 35, 9, '#ffffff', 0.12, (1.5, 3))
    if not finish: return s, ctx
    chip(ctx, 'ДВОР · 02:47', W/2, 225, 38, '#ff5a5a')
    s.write_to_png('svid_yard.png')

# -------------------------------------------------------------- 3. kitchen, morning
def kitchen(finish=True):
    s, ctx = canvas(); FL = 1560
    col(ctx, '#efe3c6'); ctx.rectangle(0, 0, W, FL); ctx.fill()
    for row, yy in enumerate(range(260, 1000, 60)):          # small lemon-pattern wallpaper
        for xx in range(0, W + 60, 60): ellipse(ctx, xx + (30 if row % 2 else 0), yy, 9, 6, '#e3cf9a', 0)
    for yy in range(1000, FL, 70):                              # tiles (checker)
        for xx in range(0, W, 70):
            ctx.rectangle(xx, yy, 70, 70); col(ctx, '#e9eef0' if ((xx + yy)//70) % 2 else '#b9d8d6'); ctx.fill()
    ctx.move_to(0, 1000); ctx.line_to(W, 1000); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    col(ctx, '#e3d6b6'); ctx.rectangle(0, 0, W, 230); ctx.fill(); ctx.move_to(0, 232); ctx.line_to(W, 232); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    # window with morning yard: the apple tree and a fresh patch of earth
    wx0, wy0, wx1, wy1 = 330, 330, 800, 900
    ctx.save(); ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.clip()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.set_source(grad(ctx, 0, wy0, 0, wy1, [(0, '#bfe0f5'), (1, '#f6e2b8')])); ctx.fill()
    poly(ctx, [(wx0, 640), (wx1, 600), (wx1, wy1), (wx0, wy1)], '#7fb069', 0)
    apple_tree(ctx, 600, 820, 0.62, night=False)
    ellipse(ctx, 560, 830, 70, 14, '#6b4a30', 3)
    poly(ctx, [(wx0, 560), (wx0 + 120, 560), (wx0 + 120, 700), (wx0, 700)], '#c9b79a', 3)
    ctx.restore()
    ctx.rectangle(wx0, wy0, wx1 - wx0, wy1 - wy0); ctx.set_line_width(24); col(ctx, '#ffffff'); ctx.stroke()
    ctx.rectangle(wx0 - 12, wy0 - 12, wx1 - wx0 + 24, wy1 - wy0 + 24); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.move_to(565, wy0); ctx.line_to(565, wy1); ctx.set_line_width(12); col(ctx, '#ffffff'); ctx.stroke()
    for x0, x1 in ((260, 360), (770, 870)):                    # short gingham curtains
        ctx.rectangle(x0, 300, x1 - x0, 260); fill_stroke(ctx, '#d43b30', 5)
        for k in range(0, x1 - x0, 25):
            ctx.move_to(x0 + k, 300); ctx.line_to(x0 + k, 560); ctx.set_line_width(8); col(ctx, '#ffffff', 0.45); ctx.stroke()
    glow(ctx, 565, 620, 420, '#fff1c4', 0.3)
    clock(ctx, 940, 420, 60, 7, 30)
    # fridge with magnets & a drawing
    rrect(ctx, 830, 560, 230, 1000, 20); fill_stroke(ctx, '#f6f6f2', 6)
    ctx.move_to(830, 900); ctx.line_to(1060, 900); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for y in (700, 1040): rrect(ctx, 850, y, 16, 120, 6); fill_stroke(ctx, '#c8ced6', 3)
    for (x, y, c) in ((900, 620, '#d43b30'), (980, 650, '#2f63b8'), (930, 760, '#e3b23c')): ellipse(ctx, x, y, 14, 14, c, 3)
    ctx.save(); ctx.translate(960, 1000); ctx.rotate(0.06); ctx.rectangle(-60, -70, 120, 140); fill_stroke(ctx, '#ffffff', 4)
    ellipse(ctx, -20, -10, 18, 22, '#f3cfb0', 3); ellipse(ctx, 26, -14, 20, 24, '#f0c8a6', 3); text(ctx, 'МАМА И Я', 0, 56, 14, '#2f63b8'); ctx.restore()
    # counter with kettle, bread, and the neighbour's police cap left on the table
    ctx.rectangle(0, 1180, 330, 380); fill_stroke(ctx, '#7fb8c9', 5); ctx.rectangle(0, 1160, 340, 26); fill_stroke(ctx, '#e9e4d8', 5)
    for x in (20, 175): rrect(ctx, x, 1210, 135, 320, 6); ctx.set_line_width(4); col(ctx, '#5f97a8'); ctx.stroke()
    ellipse(ctx, 120, 1110, 60, 50, '#d43b30', 5); ctx.arc(170, 1110, 22, -1.4, 1.4); ctx.set_line_width(7); col(ctx, OUT); ctx.stroke()
    ctx.move_to(100, 1060); ctx.curve_to(90, 1020, 120, 1000, 104, 960); ctx.set_line_width(5); col(ctx, '#ffffff', 0.5); ctx.stroke()
    ellipse(ctx, 260, 1130, 50, 26, '#c8845c', 4)
    # table with oilcloth, two mugs, plate of blini, cap
    ellipse(ctx, 560, 1480, 380, 70, '#d43b30', 6)
    for k in range(-6, 7):
        ctx.move_to(560 + k*55, 1412); ctx.line_to(560 + k*62, 1548); ctx.set_line_width(10); col(ctx, '#ffffff', 0.35); ctx.stroke()
    ctx.move_to(220, 1480); ctx.line_to(900, 1480); ctx.set_line_width(10); col(ctx, '#ffffff', 0.35); ctx.stroke()
    for x, c in ((420, '#f4f1ea'), (700, '#2f63b8')):
        rrect(ctx, x - 30, 1390, 60, 64, 10); fill_stroke(ctx, c, 5); ctx.arc(x + 34, 1420, 16, -1.3, 1.3); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
        for k in range(2):
            ctx.move_to(x - 10 + k*16, 1380); ctx.curve_to(x - 18 + k*16, 1350, x + k*16, 1340, x - 8 + k*16, 1310); ctx.set_line_width(3); col(ctx, '#ffffff', 0.6); ctx.stroke()
    ellipse(ctx, 560, 1452, 90, 26, '#ffffff', 5); ellipse(ctx, 560, 1440, 70, 18, '#e8b860', 4)
    poly(ctx, [(760, 1452), (880, 1452), (870, 1420), (770, 1420)], '#1f2f52', 4); ctx.rectangle(764, 1428, 112, 8); col(ctx, '#c0392b'); ctx.fill()
    # chairs + floor linoleum
    for x in (180, 940): rrect(ctx, x - 50, 1360, 100, 200, 14); fill_stroke(ctx, '#8a5838', 5)
    ctx.rectangle(0, FL, W, H - FL); col(ctx, '#c9a27a'); ctx.fill()
    for yy in range(FL, H, 60):
        for xx in range(0, W, 60):
            if ((xx + yy)//60) % 2: ctx.rectangle(xx, yy, 60, 60); col(ctx, '#b88f66'); ctx.fill()
    ctx.move_to(0, FL); ctx.line_to(W, FL); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ao(ctx, FL, 50, 0.25)
    # sunbeam from the window
    ctx.move_to(wx0, wy1); ctx.line_to(wx1, wy1); ctx.line_to(wx1 + 240, H); ctx.line_to(wx0 + 40, H); ctx.close_path(); col(ctx, '#fff1c4', 0.13); ctx.fill()
    specks(ctx, (360, 900, 1000, 1800), 40, 4, '#ffffff', 0.25, (1.5, 3))
    if not finish: return s, ctx
    chip(ctx, 'КУХНЯ · 07:30', W/2, 225, 38, '#e3b23c')
    s.write_to_png('svid_kitchen.png')

# -------------------------------------------------------------- 4. stair landing
def landing(finish=True):
    s, ctx = canvas(); FL = 1560
    col(ctx, '#c9d6c8'); ctx.rectangle(0, 0, W, FL); ctx.fill()
    col(ctx, '#3f6f62'); ctx.rectangle(0, 900, W, FL - 900); ctx.fill()                # painted lower wall
    ctx.move_to(0, 900); ctx.line_to(W, 900); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    specks(ctx, (0, 300, W, FL), 40, 6, '#4a5a48', 0.15, (6, 18))                      # stains
    for x, y, L in ((120, 400, 90), (980, 700, 70)):                                    # cracks
        ctx.move_to(x, y); ctx.line_to(x + 20, y + L*0.4); ctx.line_to(x + 5, y + L*0.7); ctx.line_to(x + 25, y + L); ctx.set_line_width(3); col(ctx, '#7d8a7a'); ctx.stroke()
    col(ctx, '#b9c6b8'); ctx.rectangle(0, 0, W, 230); ctx.fill(); ctx.move_to(0, 232); ctx.line_to(W, 232); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.move_to(540, 232); ctx.line_to(540, 300); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke(); ellipse(ctx, 540, 318, 26, 20, '#fff6d0', 4)
    glow(ctx, 540, 330, 380, '#fff1c4', 0.25)
    # your door 23 (padded leatherette) and his door 24 (steel, peephole, mud on the mat)
    poly(ctx, [(70, 560), (420, 560), (420, FL), (70, FL)], '#e9e4d8')
    poly(ctx, [(100, 590), (390, 590), (390, FL), (100, FL)], '#7a2f3a', 5)
    for r in range(5):
        for c in range(3):
            x, y = 150 + c*95, 680 + r*170; ellipse(ctx, x, y, 8, 8, '#c8a04a', 3)
            if c < 2: ctx.move_to(x, y); ctx.line_to(x + 95, y); ctx.set_line_width(2); col(ctx, '#5e1f28'); ctx.stroke()
    rrect(ctx, 210, 620, 70, 34, 4); fill_stroke(ctx, '#c8a04a', 3); text(ctx, '23', 245, 648, 24, OUT)
    ctx.new_path(); ellipse(ctx, 360, 1120, 12, 12, '#c8a04a', 3)
    poly(ctx, [(640, 560), (1000, 560), (1000, FL), (640, FL)], '#e9e4d8')
    poly(ctx, [(670, 590), (970, 590), (970, FL), (670, FL)], '#5c6573', 5)
    rrect(ctx, 700, 640, 240, 380, 8); ctx.set_line_width(4); col(ctx, '#47505d'); ctx.stroke()
    rrect(ctx, 700, 1060, 240, 440, 8); ctx.set_line_width(4); col(ctx, '#47505d'); ctx.stroke()
    ellipse(ctx, 820, 820, 13, 13, '#2a2d36', 4); ellipse(ctx, 820, 820, 5, 5, '#ffd98a', 0)          # peephole (light inside)
    rrect(ctx, 785, 600, 70, 34, 4); fill_stroke(ctx, '#c8ced6', 3); text(ctx, '24', 820, 628, 24, OUT)
    rrect(ctx, 690, 1120, 40, 70, 8); fill_stroke(ctx, '#c8ced6', 4); rrect(ctx, 700, 1200, 20, 40, 4); fill_stroke(ctx, '#2a2d36', 3)
    ctx.rectangle(0, FL, W, H - FL); col(ctx, '#8a8a80'); ctx.fill()
    for yy in range(FL, H, 45):
        for xx in range(0, W, 45):
            if ((xx + yy)//45) % 2: ctx.rectangle(xx, yy, 45, 45); col(ctx, '#7a7a70'); ctx.fill()
    ctx.move_to(0, FL); ctx.line_to(W, FL); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ao(ctx, FL, 50, 0.3)
    # door mats; his has muddy boot prints and soil crumbs
    poly(ctx, [(80, FL + 20), (410, FL + 20), (430, FL + 90), (60, FL + 90)], '#6b5a3a', 4)
    poly(ctx, [(640, FL + 20), (990, FL + 20), (1010, FL + 90), (620, FL + 90)], '#3a3d48', 4)
    for k in range(4):
        x = 690 + k*70; ellipse(ctx, x, FL + 54, 20, 11, '#5a4030', 0, 0.9); ellipse(ctx, x + 6, FL + 40, 7, 6, '#5a4030', 0, 0.9)
    for k in range(5): ellipse(ctx, 600 + k*40, FL + 140 + (k % 2)*30, 18, 7, '#5a4030', 0, 0.8)
    # mail boxes between the doors, radiator, stairs going down
    rrect(ctx, 450, 700, 160, 260, 6); fill_stroke(ctx, '#8a8f5a', 5)
    for r in range(4):
        for c in range(2):
            x, y = 460 + c*76, 712 + r*62; ctx.rectangle(x, y, 64, 52); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
            ctx.rectangle(x + 10, y + 8, 44, 6); col(ctx, '#2a2d36'); ctx.fill(); text(ctx, str(21 + r*2 + c), x + 32, y + 44, 14, OUT)
    ctx.save(); ctx.translate(536 + 38, 712 + 62 + 26); ctx.rotate(-0.2); ctx.rectangle(0, -8, 36, 22); fill_stroke(ctx, '#ffffff', 2); ctx.restore()   # note sticking out of box 24
    rrect(ctx, 450, 1100, 160, 160, 8); fill_stroke(ctx, '#d9d2c2', 4)
    for k in range(4): rrect(ctx, 462 + k*36, 1112, 26, 136, 10); ctx.set_line_width(3); col(ctx, '#a9a294'); ctx.stroke()
    specks(ctx, (0, 300, W, 1500), 25, 8, '#ffffff', 0.15, (1.5, 3))
    if not finish: return s, ctx
    chip(ctx, 'ПЛОЩАДКА · 5 ЭТАЖ', W/2, 225, 38, '#8a8f5a')
    s.write_to_png('svid_landing.png')

if __name__ == '__main__':
    room(); yard(); kitchen(); landing(); print('ok')
