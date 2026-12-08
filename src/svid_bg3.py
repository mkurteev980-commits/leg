"""«Свидетель» — detail pass v3: textures, wear, lived-in clutter, more story hints."""
import cairo, math, random
from scene2 import OUT, hx, col, path, fill_stroke, poly, ellipse, rrect, chip
from pilot_bg2 import text, specks
import svid_bg2 as V
from svid_bg import glow, grad

W, H = 1080, 1920

def crack(ctx, x, y, n, rnd, c='#000000', a=0.25, w=2.5):
    ctx.move_to(x, y)
    for k in range(n):
        x += rnd.uniform(-14, 14); y += rnd.uniform(8, 22); ctx.line_to(x, y)
    ctx.set_line_width(w); col(ctx, c, a); ctx.stroke()

def stain(ctx, x, y, r, rnd, c, a):
    for k in range(5):
        ellipse(ctx, x + rnd.uniform(-r, r)*0.5, y + rnd.uniform(-r, r)*0.4, r*rnd.uniform(0.5, 1), r*rnd.uniform(0.3, 0.7), c, 0, a)

def planks(ctx, y0, y1, c, rnd, n=7):
    """wood grain lines + knots on a floor band"""
    for k in range(n + 1):
        y = y0 + (y1 - y0)*k/n
        ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(3); col(ctx, '#000000', 0.25); ctx.stroke()
        for j in range(3):
            x = rnd.uniform(0, W); ctx.move_to(x, y); ctx.line_to(x, y + (y1 - y0)/n); ctx.set_line_width(2); col(ctx, '#000000', 0.18); ctx.stroke()
        for j in range(4):
            yy = y + rnd.uniform(8, (y1 - y0)/n - 8); x = rnd.uniform(0, W - 200)
            ctx.move_to(x, yy); ctx.curve_to(x + 60, yy - 4, x + 120, yy + 5, x + 200, yy); ctx.set_line_width(1.5); col(ctx, c, 0.35); ctx.stroke()
        if rnd.random() < 0.6:
            x = rnd.uniform(40, W - 40); ellipse(ctx, x, y + (y1 - y0)/n/2, 9, 5, '#000000', 0, 0.2)

def window_life(ctx, x, y, w, h, kind, rnd):
    """lit window interior: curtains, lamp, plant, tv glow, cat"""
    if kind == 'curt':
        for sx in (x, x + w*0.72):
            ctx.rectangle(sx, y, w*0.28, h); col(ctx, rnd.choice(['#d4794a', '#c95a5a', '#8a6fb0', '#4f9a8a']), 0.85); ctx.fill()
    elif kind == 'lamp':
        ctx.move_to(x + w/2, y); ctx.line_to(x + w/2, y + h*0.3); ctx.set_line_width(2); col(ctx, '#3a2a20'); ctx.stroke()
        poly(ctx, [(x + w/2 - 14, y + h*0.42), (x + w/2 + 14, y + h*0.42), (x + w/2 + 8, y + h*0.3), (x + w/2 - 8, y + h*0.3)], '#d43b30', 0)
    elif kind == 'plant':
        for k in range(3):
            px = x + 12 + k*(w - 24)/2; rrect(ctx, px - 8, y + h - 18, 16, 16, 3); col(ctx, '#a0522d'); ctx.fill()
            ellipse(ctx, px, y + h - 26, 10, 12, '#3f8f4f', 0)
    elif kind == 'tv':
        ctx.rectangle(x, y, w, h); col(ctx, '#6bb8ff', 0.35); ctx.fill()
    elif kind == 'cat':
        ellipse(ctx, x + w*0.7, y + h - 16, 14, 12, '#1a1a1a', 0)
        poly(ctx, [(x + w*0.7 - 12, y + h - 24), (x + w*0.7 - 6, y + h - 38), (x + w*0.7, y + h - 26)], '#1a1a1a', 0)
        poly(ctx, [(x + w*0.7 + 12, y + h - 24), (x + w*0.7 + 6, y + h - 38), (x + w*0.7, y + h - 26)], '#1a1a1a', 0)

# ================================================================ room
def room(finish=True):
    s, ctx = V.room(finish=False); rnd = random.Random(301)
    ctx.save(); ctx.rectangle(0, 1560, W, 360); ctx.new_sub_path(); ctx.save(); ctx.translate(440, 1760); ctx.scale(400, 130); ctx.arc_negative(0, 0, 1, 0, -2*math.pi); ctx.restore(); ctx.clip()
    planks(ctx, 1560, 1920, '#c8845c', rnd, 6); ctx.restore()
    # cracks + a damp stain in the ceiling corner, cables along the skirting
    crack(ctx, 1040, 245, 7, rnd, '#000000', 0.3); crack(ctx, 30, 250, 5, rnd, '#000000', 0.3)
    stain(ctx, 980, 290, 70, rnd, '#8a7a5a', 0.06)
    ctx.move_to(0, 1548); ctx.curve_to(200, 1556, 300, 1540, 520, 1550); ctx.curve_to(700, 1560, 820, 1545, 1080, 1552)
    ctx.set_line_width(5); col(ctx, '#1a1d24'); ctx.stroke()
    # model plane on a string from the ceiling
    ctx.move_to(600, 240); ctx.line_to(600, 420); ctx.set_line_width(1.5); col(ctx, '#d9d2c2', 0.7); ctx.stroke()
    poly(ctx, [(540, 430), (670, 420), (680, 432), (550, 444)], '#e3b23c', 3)
    poly(ctx, [(590, 426), (620, 390), (635, 392), (615, 430)], '#d43b30', 3)
    poly(ctx, [(540, 430), (526, 410), (538, 408), (554, 428)], '#d43b30', 3)
    # stickers stuck on the poster and wall
    for (x, y, c, a) in ((90, 610, '#ffe066', 0.2), (150, 640, '#6bd3ff', -0.3), (990, 620, '#ff6b9a', 0.15)):
        ctx.save(); ctx.translate(x, y); ctx.rotate(a); ellipse(ctx, 0, 0, 16, 16, c, 2.5); ctx.restore()
    # clothes pile + sneaker + charger cable + a crumpled paper ball on the floor
    for (x, y, rx, c) in ((80, 1700, 70, '#3f5f8a'), (120, 1680, 50, '#d43b30'), (60, 1670, 40, '#e9e4d8')):
        ellipse(ctx, x, y, rx, rx*0.4, c, 3)
    poly(ctx, [(780, 1830), (880, 1830), (890, 1860), (770, 1860)], '#e9e4d8', 3); poly(ctx, [(780, 1830), (820, 1800), (860, 1806), (880, 1830)], '#d43b30', 3)
    for k in range(3): ctx.move_to(800 + k*14, 1818); ctx.line_to(812 + k*14, 1826); ctx.set_line_width(2); col(ctx, '#ffffff'); ctx.stroke()
    ctx.move_to(1000, 1450); ctx.curve_to(1040, 1560, 900, 1600, 960, 1700); ctx.set_line_width(3); col(ctx, '#e9e4d8', 0.8); ctx.stroke()
    for (x, y) in ((560, 1880), (640, 1760)):
        ellipse(ctx, x, y, 18, 15, '#fbfaf6', 2.5)
        ctx.move_to(x - 8, y - 4); ctx.line_to(x + 6, y + 3); ctx.move_to(x - 2, y - 10); ctx.line_to(x + 4, y + 8); ctx.set_line_width(1.5); col(ctx, '#a9a294'); ctx.stroke()
    # torn notebook page on the floor: "02:47 — копает"
    ctx.save(); ctx.translate(380, 1840); ctx.rotate(-0.15); ctx.rectangle(-70, -40, 140, 80); fill_stroke(ctx, '#fbfaf6', 3)
    for k in range(3): ctx.move_to(-62, -16 + k*20); ctx.line_to(62, -16 + k*20); ctx.set_line_width(1); col(ctx, '#9fb4cc'); ctx.stroke()
    text(ctx, '02:47 — копает', 0, -2, 16, '#2f63b8'); text(ctx, 'что??', 0, 20, 16, '#d43b30'); ctx.restore()
    # dust in the moonbeam
    for k in range(40):
        ellipse(ctx, 560 + rnd.uniform(-180, 180), 1100 + rnd.uniform(0, 600), 2, 2, '#ffffff', 0, rnd.uniform(0.15, 0.4))
    if not finish: return s, ctx
    chip(ctx, 'НОЧЬ · 02:47', W/2, 225, 38, '#26a39d'); s.write_to_png('svid_room_v3.png')

# ================================================================ yard
def yard(finish=True):
    s, ctx = V.yard(finish=False); rnd = random.Random(302)
    # more stars + a plane blinking + wires between poles
    for k in range(70): ellipse(ctx, rnd.uniform(0, W), rnd.uniform(0, 400), 1.5, 1.5, '#ffffff', 0, rnd.uniform(0.3, 0.9))
    ellipse(ctx, 180, 150, 4, 4, '#ff5a5a', 0); glow(ctx, 180, 150, 20, '#ff5a5a', 0.5); ellipse(ctx, 200, 152, 3, 3, '#ffffff', 0)
    ctx.move_to(0, 330); ctx.curve_to(300, 380, 700, 380, 1080, 320); ctx.set_line_width(2); col(ctx, '#0a0c12', 0.8); ctx.stroke()
    for k in range(3): ellipse(ctx, 320 + k*26, 368, 6, 5, '#0a0c12', 0)   # birds on the wire
    # panel seams + stains on the facade
    for y in range(470, 1300, 150):
        ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(2); col(ctx, '#000000', 0.18); ctx.stroke()
    for k in range(6): stain(ctx, rnd.uniform(0, W), rnd.uniform(500, 1200), 40, rnd, '#000000', 0.05)
    # life in the lit windows (sampled from the base windows grid)
    for (x, y, w, h, kind) in ((940, 470, 110, 90, 'curt'), (780, 620, 110, 90, 'lamp'), (480, 770, 110, 90, 'plant'),
                               (940, 920, 110, 90, 'cat'), (40, 920, 110, 90, 'tv')):
        window_life(ctx, x, y, w, h, kind, rnd)
    # garage roofs: tyres + a crow; graffiti tag fixed fully on the garage
    for x in (60, 120): ellipse(ctx, x, 1150, 24, 10, '#1d1f26', 3)
    # puddle reflection of the moon + leaves
    ellipse(ctx, 210, 1840, 16, 6, '#fbfaf6', 0, 0.5)
    for k in range(40):
        x = rnd.uniform(0, W); y = rnd.uniform(1300, 1920)
        ctx.save(); ctx.translate(x, y); ctx.rotate(rnd.uniform(0, 3)); ellipse(ctx, 0, 0, 7, 3.5, rnd.choice(['#c8752c', '#d4a23c', '#8a4a2a']), 0, 0.75); ctx.restore()
    # grass tufts
    for k in range(60):
        x = rnd.uniform(0, W); y = rnd.uniform(1320, 1920)
        if 280 < x < 520: continue
        for a in (-0.4, 0, 0.4):
            ctx.move_to(x, y); ctx.line_to(x + 18*math.sin(a), y - 18*math.cos(a)); ctx.set_line_width(2); col(ctx, '#3f6a4a', 0.6); ctx.stroke()
    # dropped glove by the hole — a clue
    ctx.save(); ctx.translate(620, 1560); ctx.rotate(0.4)
    rrect(ctx, -22, -14, 44, 28, 8); fill_stroke(ctx, '#1d1f26', 3)
    for k in range(4): rrect(ctx, -20 + k*11, -30, 9, 20, 4); fill_stroke(ctx, '#1d1f26', 2.5)
    ctx.restore()
    # torch beam from your window? -> a tiny red dot of the neighbour's cigarette by the car
    glow(ctx, 760, 1240, 18, '#ff6b3a', 0.8); ellipse(ctx, 760, 1240, 3, 3, '#ffb08a', 0)
    if not finish: return s, ctx
    chip(ctx, 'ДВОР · 02:47', W/2, 225, 38, '#ff5a5a'); s.write_to_png('svid_yard_v3.png')

# ================================================================ kitchen
def kitchen(finish=True):
    s, ctx = V.kitchen(finish=False); rnd = random.Random(303)
    # under the apple tree in the window: a fresh patch of dug soil (daylight)
    ellipse(ctx, 560, 830, 70, 12, '#6b4a30', 2.5); ellipse(ctx, 540, 826, 16, 5, '#8a6a4a', 0)
    # floor tile cracks + crumbs, grout lines on wall tiles
    for k in range(3): crack(ctx, rnd.uniform(100, 1000), rnd.uniform(1600, 1800), 4, rnd, '#000000', 0.2)
    for k in range(25): ellipse(ctx, 560 + rnd.uniform(-200, 200), 1600 + rnd.uniform(0, 40), 3, 2, '#c8a46a', 0, 0.8)
    # stove top on the counter with kettle + steam
    rrect(ctx, 30, 1110, 200, 30, 4); fill_stroke(ctx, '#e9e4d8', 3)
    # newspaper on the table: headline about the missing man
    ctx.save(); ctx.translate(660, 1495); ctx.rotate(0.06); ctx.rectangle(-90, -34, 180, 68); fill_stroke(ctx, '#f2efe6', 3)
    text(ctx, 'ВЕЧЕРНИЙ ГОРОД', 0, -14, 11, '#2a2a2a'); text(ctx, 'ПРОПАЛ ЧЕЛОВЕК', 0, 6, 15, '#d43b30')
    for k in range(3): ctx.move_to(-80, 16 + k*7); ctx.line_to(80, 16 + k*7); ctx.set_line_width(1.5); col(ctx, '#8a8f99'); ctx.stroke()
    ctx.restore()
    # fridge: more magnets + kid drawing + shopping list
    for (x, y, c) in ((880, 640, '#3f8f4f'), (1000, 700, '#e3b23c'), (900, 1000, '#d43b30'), (1020, 1060, '#2f63b8')):
        ellipse(ctx, x, y, 11, 11, c, 2.5)
    ctx.save(); ctx.translate(960, 1150); ctx.rotate(0.05); ctx.rectangle(-55, -45, 110, 90); fill_stroke(ctx, '#fbfaf6', 3)
    for i, t in enumerate(('хлеб', 'молоко', 'корм коту')): text(ctx, '— ' + t, 0, -18 + i*20, 13, '#2f63b8')
    ctx.restore()
    # wall: a power socket with a charger + a hanging cable, a fly swatter, a small mirror
    rrect(ctx, 250, 1000, 44, 44, 6); fill_stroke(ctx, '#fbfaf6', 3); ellipse(ctx, 265, 1022, 3, 4, OUT, 0); ellipse(ctx, 279, 1022, 3, 4, OUT, 0)
    ctx.move_to(272, 1044); ctx.curve_to(270, 1120, 330, 1140, 320, 1190); ctx.set_line_width(3); col(ctx, '#fbfaf6'); ctx.stroke()
    # grease stains above the counter, tea rings on the table
    for k in range(4): stain(ctx, rnd.uniform(40, 300), rnd.uniform(860, 1080), 22, rnd, '#8a6a3a', 0.05)
    for (x, y) in ((560, 1470), (880, 1500)):
        ctx.new_path(); ctx.arc(x, y, 16, 0, 2*math.pi); ctx.set_line_width(2.5); col(ctx, '#7a4a2a', 0.35); ctx.stroke()
    # a fly + a bird on the window sill outside
    ellipse(ctx, 700, 560, 4, 3, '#1a1a1a', 0); ellipse(ctx, 697, 556, 3, 2, '#ffffff', 0, 0.6)
    ellipse(ctx, 470, 890, 16, 12, '#5a5a6a', 2); ellipse(ctx, 484, 880, 8, 8, '#5a5a6a', 2); poly(ctx, [(492, 880), (502, 883), (492, 886)], '#e3b23c', 0)
    if not finish: return s, ctx
    chip(ctx, 'КУХНЯ · 07:30', W/2, 225, 38, '#e3b23c'); s.write_to_png('svid_kitchen_v3.png')

# ================================================================ landing
def landing(finish=True):
    s, ctx = V.landing(finish=False); rnd = random.Random(304)
    # peeling paint, cracks and drips on both wall bands
    for k in range(8):
        x = rnd.uniform(0, W); y = rnd.uniform(300, 880)
        if 60 < x < 1010 and 560 < y: continue
        poly(ctx, [(x, y), (x + rnd.uniform(20, 40), y + 4), (x + 30, y + rnd.uniform(14, 26)), (x + 6, y + 20)], '#e4ebe2', 2)
    crack(ctx, 300, 300, 9, rnd, '#000000', 0.25); crack(ctx, 860, 600, 6, rnd, '#000000', 0.25)
    for k in range(10):
        x = rnd.uniform(0, W); ctx.move_to(x, 900); ctx.line_to(x, 900 + rnd.uniform(20, 80)); ctx.set_line_width(3); col(ctx, '#2a5a4a', 0.35); ctx.stroke()
    # bare bulb light cone
    g = grad(ctx, 0, 300, 0, 1560, [(0, '#fff1c4', 0.18), (1, '#fff1c4', 0)])
    path(ctx, [(500, 300), (560, 300), (900, 1560), (160, 1560)]); ctx.set_source(g); ctx.fill()
    # floor: tile cracks, cigarette butts, a chewing gum, a lost glove (matches the yard!)
    for k in range(4): crack(ctx, rnd.uniform(60, 1000), rnd.uniform(1600, 1760), 4, rnd, '#000000', 0.25)
    for k in range(4):
        x = rnd.uniform(380, 820); y = rnd.uniform(1820, 1900)
        ctx.save(); ctx.translate(x, y); ctx.rotate(rnd.uniform(0, 3)); ctx.rectangle(-12, -3, 24, 6); col(ctx, '#fbfaf6'); ctx.fill(); ctx.rectangle(4, -3, 8, 6); col(ctx, '#e3a23c'); ctx.fill(); ctx.restore()
    # door 24: quilted panel stitches, a peephole cover, a new lock plate shining
    for yy in range(600, 1500, 60):
        for xx in range(690, 960, 60):
            ellipse(ctx, xx, yy, 3, 3, '#3a4458', 0, 0.7)
    rrect(ctx, 732, 1100, 40, 60, 5); col(ctx, '#e3d28a', 0.35); ctx.fill()
    # door 23: wreath of dried flowers + a kid's drawing taped on; boots by the mat
    ctx.new_path(); ctx.arc(250, 760, 46, 0, 2*math.pi); ctx.set_line_width(14); col(ctx, '#7a6a3a'); ctx.stroke()
    for k in range(10):
        a = k*0.63; ellipse(ctx, 250 + 46*math.cos(a), 760 + 46*math.sin(a), 7, 7, ['#d43b30', '#e3b23c', '#fbfaf6'][k % 3], 1.5)
    for x in (130, 190):
        poly(ctx, [(x, 1640), (x + 40, 1640), (x + 48, 1690), (x - 4, 1690)], '#5a3a2a', 3)
    # mailbox 24 stuffed with a fat envelope, box 23 with ads
    poly(ctx, [(560, 735), (640, 728), (642, 744), (562, 750)], '#fbfaf6', 2.5)
    # dirty footprints going INTO door 24 (heel to toe)
    for k in range(5):
        x = 960 - k*60; y = 1620 + (k % 2)*30
        ctx.save(); ctx.translate(x, y); ctx.rotate(-1.4); ellipse(ctx, 0, 0, 20, 9, '#5a4030', 0, 0.55); ellipse(ctx, 26, 0, 8, 8, '#5a4030', 0, 0.55); ctx.restore()
    # stair railing on the right edge
    for k in range(6):
        ctx.move_to(1030 + k*10, 1300 + k*40); ctx.line_to(1030 + k*10, 1560); ctx.set_line_width(5); col(ctx, '#3a3a3a'); ctx.stroke()
    ctx.move_to(1020, 1290); ctx.line_to(1090, 1520); ctx.set_line_width(14); col(ctx, '#8a5838'); ctx.stroke()
    if not finish: return s, ctx
    chip(ctx, 'ПЛОЩАДКА · 5 ЭТАЖ', W/2, 225, 38, '#8a8f5a'); s.write_to_png('svid_landing_v3.png')

if __name__ == '__main__':
    room(); yard(); kitchen(); landing(); print('ok')
