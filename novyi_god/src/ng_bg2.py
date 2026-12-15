"""Детальный проход по фонам: забиваем пустоты предметами, фактура стен, AO по углам, тени от предметов."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo, numpy as np
import ng_bg as B
from ng_bg import W, H, OUT, col, fill_stroke, poly, ellipse, rrect, text, glow, grad, path

def np_of(s):
    return np.ndarray((H, W, 4), np.uint8, s.get_data(), strides=(s.get_stride(), 4, 1))

def texture(s, seed, amt=10, region=None):
    """мелкая фактура (штукатурка/обои), без «зерна» в кадре — статичная и мягкая"""
    s.flush(); a = np_of(s); rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H//24 + 1, W//24 + 1)).astype(np.float32)
    n = np.kron(n, np.ones((24, 24), np.float32))[:H, :W]
    import cv2; n = cv2.GaussianBlur(n, (0, 0), 14)
    m = np.ones((H, W), np.float32) if region is None else region
    for c in range(3): a[..., c] = np.clip(a[..., c].astype(np.float32) + n*amt*m, 0, 255).astype(np.uint8)
    s.mark_dirty()

def ao_rect(ctx, x, y, w, h, side, depth=60, a=0.35):
    """мягкая тень-«окклюзия» вдоль края: side in t/b/l/r"""
    if side == 't': g = grad(ctx, 0, y, 0, y + depth, [(0, '#000000', a), (1, '#000000', 0)]); ctx.rectangle(x, y, w, depth)
    if side == 'b': g = grad(ctx, 0, y + h, 0, y + h - depth, [(0, '#000000', a), (1, '#000000', 0)]); ctx.rectangle(x, y + h - depth, w, depth)
    if side == 'l': g = grad(ctx, x, 0, x + depth, 0, [(0, '#000000', a), (1, '#000000', 0)]); ctx.rectangle(x, y, depth, h)
    if side == 'r': g = grad(ctx, x + w, 0, x + w - depth, 0, [(0, '#000000', a), (1, '#000000', 0)]); ctx.rectangle(x + w - depth, y, depth, h)
    ctx.set_source(g); ctx.fill()

def drop(ctx, x, y, w, h, r=10, dx=10, dy=12, a=0.28):
    ctx.new_path(); rrect(ctx, x + dx, y + dy, w, h, r); col(ctx, '#000000', a); ctx.fill()

def frame_pic(ctx, x, y, w, h, kind, seed, frame='#c9a043'):
    drop(ctx, x, y, w, h, 4, 8, 10, 0.3)
    ctx.new_path(); rrect(ctx, x, y, w, h, 4); fill_stroke(ctx, frame, 5)
    ix, iy, iw, ih = x + 12, y + 12, w - 24, h - 24; rnd = random.Random(seed)
    ctx.save(); ctx.rectangle(ix, iy, iw, ih); ctx.clip()
    if kind == 'land':                                         # пейзаж: горы, лес
        ctx.rectangle(ix, iy, iw, ih); ctx.set_source(grad(ctx, 0, iy, 0, iy + ih, [(0, '#f0b87a'), (1, '#9ac0d8')])); ctx.fill()
        poly(ctx, [(ix, iy + ih), (ix + iw*0.35, iy + ih*0.35), (ix + iw*0.6, iy + ih*0.7), (ix + iw*0.8, iy + ih*0.45), (ix + iw, iy + ih)], '#5a7a8a', 0)
        for k in range(8): poly(ctx, [(ix + k*iw/7 - 10, iy + ih), (ix + k*iw/7, iy + ih*0.6), (ix + k*iw/7 + 10, iy + ih)], '#2f5a3a', 0)
    elif kind == 'kid':                                        # детский рисунок
        ctx.rectangle(ix, iy, iw, ih); col(ctx, '#ffffff'); ctx.fill()
        ellipse(ctx, ix + iw*0.8, iy + ih*0.2, 14, 14, '#ffd23a', 0)
        poly(ctx, [(ix + 20, iy + ih - 20), (ix + iw*0.5, iy + ih - 20), (ix + iw*0.5, iy + ih*0.45), (ix + 20, iy + ih*0.45)], '#e8404a', 3)
        poly(ctx, [(ix + 10, iy + ih*0.45), (ix + iw*0.55, iy + ih*0.45), (ix + iw*0.32, iy + ih*0.15)], '#4a7ad0', 3)
    elif kind == 'portrait':
        ctx.rectangle(ix, iy, iw, ih); col(ctx, '#7a6a5a'); ctx.fill()
        ellipse(ctx, ix + iw/2, iy + ih*0.42, iw*0.22, ih*0.24, '#e6c09a', 3); ctx.rectangle(ix + iw*0.2, iy + ih*0.68, iw*0.6, ih); col(ctx, '#2a2a34'); ctx.fill()
    elif kind == 'sea':
        ctx.rectangle(ix, iy, iw, ih); ctx.set_source(grad(ctx, 0, iy, 0, iy + ih, [(0, '#9ad0f0'), (0.55, '#f4f1ea'), (0.56, '#2a7ab0'), (1, '#1a4a7a')])); ctx.fill()
        ellipse(ctx, ix + iw*0.7, iy + ih*0.3, 16, 16, '#ffe080', 0)
    ctx.restore()
    ctx.new_path(); ctx.rectangle(ix, iy, iw, ih); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    glass = grad(ctx, ix, iy, ix + iw, iy + ih, [(0, '#ffffff', 0.25), (0.4, '#ffffff', 0), (1, '#ffffff', 0)]); ctx.rectangle(ix, iy, iw, ih); ctx.set_source(glass); ctx.fill()

def shoe(ctx, x, y, c, side=1, kind='boot'):
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1); ctx.new_path()
    ellipse(ctx, 6, 6, 40, 6, '#000000', 0, 0.3)
    if kind == 'boot': ctx.move_to(-26, 4); ctx.line_to(-26, -50); ctx.line_to(8, -50); ctx.curve_to(12, -20, 40, -16, 42, 4)
    elif kind == 'sneak': ctx.move_to(-28, 4); ctx.curve_to(-28, -24, 10, -28, 26, -14); ctx.curve_to(42, -10, 46, 0, 44, 4)
    else: ctx.move_to(-28, 4); ctx.curve_to(-26, -14, 20, -18, 40, 0); ctx.line_to(40, 4)
    ctx.close_path(); fill_stroke(ctx, c, 5)
    ctx.new_path(); ctx.rectangle(-28, 0, 72, 7); fill_stroke(ctx, '#1d1b22' if kind != 'sneak' else '#f4f1ea', 3)
    ctx.restore()

def jar(ctx, x, y, w, h, fill, lid='#c0322e', label=None):
    ctx.new_path(); rrect(ctx, x, y, w, h, 8); col(ctx, '#dfe9ee', 0.75); ctx.fill_preserve(); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.new_path(); rrect(ctx, x + 4, y + h*0.35, w - 8, h*0.6, 6); col(ctx, fill); ctx.fill()
    ctx.new_path(); rrect(ctx, x - 3, y - 12, w + 6, 16, 4); fill_stroke(ctx, lid, 3)
    if label: ctx.new_path(); ctx.rectangle(x + 6, y + h*0.4, w - 12, 18); fill_stroke(ctx, '#fbf7ea', 2); text(ctx, label, x + w/2, y + h*0.4 + 14, 11, '#2a2a2a')
    ctx.new_path(); ctx.move_to(x + 7, y + 6); ctx.line_to(x + 7, y + h - 10); ctx.set_line_width(4); col(ctx, '#ffffff', 0.6); ctx.stroke()

def books(ctx, x, y, w, hmax, seed):
    rnd = random.Random(seed); xx = x
    while xx < x + w - 10:
        bw = rnd.uniform(14, 26); bh = rnd.uniform(hmax*0.65, hmax); c = rnd.choice(['#8a2a2a', '#2f5d8a', '#3f7a4f', '#c9a043', '#5a3a6a', '#d4794a', '#2a2a34', '#e8e0c8'])
        if rnd.random() < 0.12 and xx + bh < x + w:          # лежащая книга
            ctx.new_path(); ctx.rectangle(xx, y - bw, bh, bw); fill_stroke(ctx, c, 3); xx += bh + 2; continue
        ctx.new_path(); ctx.rectangle(xx, y - bh, bw, bh); fill_stroke(ctx, c, 3)
        ctx.new_path(); ctx.move_to(xx + 3, y - bh + 10); ctx.line_to(xx + bw - 3, y - bh + 10); ctx.set_line_width(2); col(ctx, '#e3b23c', 0.8); ctx.stroke()
        xx += bw + 1

def plant(ctx, x, y, s=1.0, pot='#b0522d', seed=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); rnd = random.Random(seed)
    for k in range(9):
        a = -math.pi/2 + rnd.uniform(-1.2, 1.2); L = rnd.uniform(50, 100)
        ctx.new_path(); ctx.move_to(0, -30); ctx.curve_to(math.cos(a)*L*0.4, -30 + math.sin(a)*L*0.4, math.cos(a)*L*0.8, -30 + math.sin(a)*L, math.cos(a)*L, -30 + math.sin(a)*L*0.9)
        ctx.set_line_width(4); col(ctx, '#2f6a3a'); ctx.stroke()
        ctx.save(); ctx.translate(math.cos(a)*L, -30 + math.sin(a)*L*0.9); ctx.rotate(a); ellipse(ctx, 0, 0, 22, 10, rnd.choice(['#3f8f4f', '#4fa05a', '#357a42']), 3); ctx.restore()
    ctx.new_path(); poly(ctx, [(-34, -34), (34, -34), (26, 20), (-26, 20)], pot, 5)
    ctx.new_path(); ctx.rectangle(-38, -40, 76, 12); fill_stroke(ctx, pot, 4)
    ctx.restore()

def cable(ctx, pts, c='#1d1b22', w=4):
    ctx.new_path(); ctx.move_to(*pts[0])
    for a, b, d in zip(pts[1::3], pts[2::3], pts[3::3]): ctx.curve_to(*a, *b, *d)
    ctx.set_line_width(w); col(ctx, c); ctx.stroke()

def socket(ctx, x, y, plug=False):
    ctx.new_path(); rrect(ctx, x - 30, y - 30, 60, 60, 8); fill_stroke(ctx, '#f4f1ea', 4)
    for dx in (-10, 10): ellipse(ctx, x + dx, y, 4, 4, OUT, 0)
    if plug: ctx.new_path(); rrect(ctx, x - 16, y - 14, 32, 34, 6); fill_stroke(ctx, '#2a2a34', 3); cable(ctx, [(x, y + 20), (x, y + 80), (x + 30, y + 120), (x + 60, y + 140)])

def poster(ctx, x, y, w, h, ang, bg, lines, fg='#2a2a2a', torn=True, seed=1):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); rnd = random.Random(seed)
    ctx.new_path(); ctx.move_to(-w/2, -h/2)
    for k in range(8): ctx.line_to(-w/2 + w*(k+1)/8, -h/2 + (rnd.uniform(-3, 3) if torn else 0))
    for k in range(8): ctx.line_to(w/2 + (rnd.uniform(-3, 3) if torn else 0), -h/2 + h*(k+1)/8)
    for k in range(8): ctx.line_to(w/2 - w*(k+1)/8, h/2 + (rnd.uniform(-4, 4) if torn else 0))
    ctx.close_path(); fill_stroke(ctx, bg, 3)
    for i, (t, sz) in enumerate(lines): text(ctx, t, 0, -h/2 + 30 + i*(sz + 10), sz, fg)
    if torn:
        for k in range(6): ctx.new_path(); ctx.rectangle(-w/2 + 8 + k*(w - 16)/6, h/2 - 30, 4, 26); col(ctx, fg, 0.5); ctx.fill()
    ctx.restore()

# ============================================================ ПРИХОЖАЯ
def prihozhaya(t=0, lamp=1.0):
    s, ctx = B.prihozhaya(t, lamp)
    ctx.new_path()
    # полка над вешалкой: коробки, шапки, зонт
    ctx.new_path(); rrect(ctx, 10, 380, 260, 20, 4); fill_stroke(ctx, '#8a5a32', 4)
    for k, (bx, bw, bh, c) in enumerate(((20, 90, 60, '#c9a87a'), (116, 70, 44, '#e8d8b8'), (190, 70, 70, '#7a6a5a'))):
        drop(ctx, bx, 380 - bh, bw, bh, 2, 6, 4, 0.25); ctx.new_path(); ctx.rectangle(bx, 380 - bh, bw, bh); fill_stroke(ctx, c, 4)
        ctx.new_path(); ctx.move_to(bx + 6, 380 - bh + 12); ctx.line_to(bx + bw - 6, 380 - bh + 12); ctx.set_line_width(2); col(ctx, OUT, 0.4); ctx.stroke()
    text(ctx, 'ЁЛКА', 155, 360, 14, '#8a2a2a')
    # детские рисунки скотчем, под календарём
    for k, (dx, dy, ang, kind) in enumerate(((20, 1200, -0.08, 'kid'), (150, 1230, 0.07, 'kid'))):
        ctx.save(); ctx.translate(dx + 60, dy + 60); ctx.rotate(ang); frame_pic(ctx, -60, -60, 120, 120, kind, k + 3, '#fbf7ea'); ctx.restore()
        ctx.new_path(); ctx.rectangle(dx + 40, dy - 8, 40, 14); col(ctx, '#e8e0b8', 0.8); ctx.fill()
    # зонт-трость и подставка, в левом углу
    ctx.new_path(); rrect(ctx, 20, 1380, 70, 130, 8); fill_stroke(ctx, '#5a5a62', 5)
    for k, c in enumerate(('#2f63b8', '#2a2a34')):
        ctx.new_path(); ctx.move_to(40 + k*24, 1380); ctx.line_to(36 + k*24, 1240); ctx.set_line_width(14); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(8); col(ctx, c); ctx.stroke()
        ctx.new_path(); ctx.arc(28 + k*24, 1240, 10, math.pi, 2*math.pi); ctx.set_line_width(6); col(ctx, '#6a4a2a'); ctx.stroke()
    # обувница слева внизу: много обуви в два ряда
    ctx.new_path(); rrect(ctx, 0, 1700, 300, 120, 6); fill_stroke(ctx, '#6a4a2a', 5)
    ctx.new_path(); ctx.rectangle(0, 1756, 300, 8); col(ctx, OUT); ctx.fill()
    for k, (sx, c, kd) in enumerate(((40, '#2a1a14', 'boot'), (110, '#7a2a2a', 'shoe'), (180, '#f4f1ea', 'sneak'), (250, '#3a4a6a', 'sneak'))):
        shoe(ctx, sx, 1752, c, 1, kd)
    for k, (sx, c, kd) in enumerate(((50, '#8a5a32', 'shoe'), (130, '#1d1b22', 'boot'), (220, '#e8a0b8', 'shoe'))):
        shoe(ctx, sx, 1812, c, -1 if k % 2 else 1, kd)
    # санки у правой стены и пакет с мандаринами у тумбы
    ctx.new_path(); ctx.save(); ctx.translate(1000, 1640); ctx.rotate(-0.35)
    for k in range(5): ctx.new_path(); rrect(ctx, -60 + k*24, -150, 18, 260, 6); fill_stroke(ctx, '#c0322e', 4)
    ctx.new_path(); ctx.move_to(-80, 120); ctx.curve_to(-80, 150, 80, 150, 90, 100); ctx.set_line_width(14); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(8); col(ctx, '#c8ced6'); ctx.stroke()
    ctx.restore()
    ctx.new_path(); ctx.move_to(720, 1500); ctx.curve_to(700, 1400, 790, 1380, 800, 1430); ctx.line_to(820, 1500); ctx.close_path(); fill_stroke(ctx, '#f4f1ea', 4)
    for k in range(4): ellipse(ctx, 735 + k*18, 1450 + (k % 2)*16, 15, 14, '#f28c28', 3)
    # розетка с зарядкой, выключатель с потёртостью, электросчётчик-щиток над дверью сбоку
    socket(ctx, 760, 1450, True)
    ellipse(ctx, 800, 932, 40, 50, '#000000', 0, 0.06)
    ctx.new_path(); rrect(ctx, 30, 140, 130, 170, 8); fill_stroke(ctx, '#d9d5c8', 5)
    ctx.new_path(); rrect(ctx, 52, 166, 86, 50, 4); fill_stroke(ctx, '#2a2a34', 3); text(ctx, '0 4 7 2 1', 95, 198, 18, '#9cff8a')
    for k in range(3): ctx.new_path(); rrect(ctx, 52 + k*30, 236, 22, 40, 3); fill_stroke(ctx, '#f4f1ea', 3)
    cable(ctx, [(95, 140), (95, 120), (140, 110), (200, 104)], '#3a3a3a', 5)
    # картины на правой стене под зеркалом и над тумбой
    frame_pic(ctx, 846, 890, 150, 120, 'land', 5)
    # сумка мамы забыта? — нет: висит папин шарф на ручке двери
    # трещина/отклеившиеся обои у потолка, следы от стула
    B.crack(ctx, 300, 100, 6, random.Random(3), '#000000', 0.3)
    ctx.new_path(); poly(ctx, [(560, 98), (620, 98), (600, 150)], '#d9e8c8', 3)
    # AO: под потолком, у пола, в углах, вокруг дверного проёма
    ao_rect(ctx, 0, 96, W, 200, 't', 90, 0.35)
    ao_rect(ctx, 0, 1300, W, 200, 'b', 90, 0.3)
    ao_rect(ctx, 0, 96, 200, 1404, 'l', 110, 0.35); ao_rect(ctx, W - 200, 96, 200, 1404, 'r', 110, 0.3)
    ao_rect(ctx, 0, 1520, W, 400, 'b', 160, 0.3)
    texture(s, 1, 5)
    return s, ctx

# ============================================================ ГОСТИНАЯ
def gostinaya(t=0, tv='news'):
    s, ctx = B.gostinaya(t, tv)
    # люстра под потолком
    ctx.new_path(); ctx.move_to(540, 0); ctx.line_to(540, 60); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    for k in range(5):
        a = math.pi*(0.15 + k*0.175); x = 540 + math.cos(a)*110; y = 80 + math.sin(a)*24
        ctx.new_path(); ctx.move_to(540, 60); ctx.curve_to(540, 80, x, 60, x, y); ctx.set_line_width(5); col(ctx, '#c9a043'); ctx.stroke()
        ctx.new_path(); poly(ctx, [(x - 18, y + 30), (x + 18, y + 30), (x + 10, y), (x - 10, y)], '#f6e2a8', 4)
        glow(ctx, x, y + 20, 60, '#ffe6a0', 0.35)
    for k in range(9): ellipse(ctx, 470 + k*18, 100 + (k % 2)*8, 4, 8, '#e8f4ff', 2)
    # бра по сторонам ковра
    for bx in (40, 680):
        pass
    # на тумбе с ТВ: ваза с еловыми ветками, пульт, фигурка, видеоприставка
    ctx.new_path(); rrect(ctx, 120, 1100, 230, 36, 4); fill_stroke(ctx, '#2a2a34', 4); ellipse(ctx, 330, 1118, 5, 5, '#ff3030', 0)
    plant(ctx, 545, 1080, 0.55, '#2f63b8', 4)
    # видеокассеты/диски в отделениях тумбы
    for k in range(2):
        for j in range(5): ctx.new_path(); ctx.rectangle(96 + k*210 + j*34, 1300, 26, 110); fill_stroke(ctx, ['#2a2a34', '#c0322e', '#2f5d8a', '#e8e0c8', '#3f7a4f'][j], 3)
    # подоконник с горшками и котом
    ctx.new_path(); rrect(ctx, 680, 720, 380, 22, 4); fill_stroke(ctx, '#f1ede3', 4)
    plant(ctx, 740, 722, 0.6, '#b0522d', 2)
    ctx.new_path(); ellipse(ctx, 1000, 700, 44, 26, '#3a3a40', 4); ellipse(ctx, 966, 680, 20, 18, '#3a3a40', 4)
    poly(ctx, [(952, 672), (958, 652), (968, 668)], '#3a3a40', 3); poly(ctx, [(970, 668), (980, 650), (984, 670)], '#3a3a40', 3)
    ctx.new_path(); ctx.move_to(1040, 708); ctx.curve_to(1070, 700, 1060, 740, 1040, 740); ctx.set_line_width(10); col(ctx, '#3a3a40'); ctx.stroke()
    for sx in (-6, 6): ellipse(ctx, 962 + sx, 680, 3, 2, '#9cff8a', 0)
    # игрушки и тапки на полу, газета
    ctx.new_path(); ctx.save(); ctx.translate(560, 1520); ctx.rotate(0.1); rrect(ctx, -40, -24, 80, 40, 8); fill_stroke(ctx, '#e8404a', 4)
    ellipse(ctx, -24, 18, 12, 12, '#2a2a34', 3); ellipse(ctx, 24, 18, 12, 12, '#2a2a34', 3); rrect(ctx, -10, -40, 40, 20, 4); fill_stroke(ctx, '#6bb8ff', 3); ctx.restore()
    for k, (bx, c) in enumerate(((640, '#ffd23a'), (676, '#3f8f4f'), (656, '#2f63b8'))):
        ctx.new_path(); ctx.rectangle(bx, 1500 - (k == 2)*34, 32, 32); fill_stroke(ctx, c, 3); text(ctx, 'АБВ'[k], bx + 16, 1526 - (k == 2)*34, 20, '#ffffff')
    ctx.new_path(); ctx.save(); ctx.translate(980, 1880); ctx.rotate(-0.3); ctx.rectangle(-70, -40, 140, 80); fill_stroke(ctx, '#e8e0c8', 3)
    for k in range(5): ctx.new_path(); ctx.rectangle(-60, -30 + k*14, 60 + (k % 2)*50, 5); col(ctx, '#2a2a2a', 0.5); ctx.fill()
    ctx.restore()
    # мишура и бумажные снежинки на стене, электрогирлянда по ковру
    for k, (sx, sy) in enumerate(((40, 1100), (30, 400), (660, 1060), (610, 160), (200, 120))):
        ctx.new_path(); ctx.save(); ctx.translate(sx, sy); ctx.rotate(k)
        for a in range(6):
            ctx.rotate(math.pi/3); ctx.move_to(0, 0); ctx.line_to(0, -26); ctx.move_to(0, -16); ctx.line_to(8, -22); ctx.move_to(0, -16); ctx.line_to(-8, -22)
        ctx.set_line_width(5); col(ctx, '#ffffff', 0.9); ctx.stroke(); ctx.restore()
    B.fairy_lights(ctx, 90, 250, 630, 250, 50, 12, t)
    socket(ctx, 40, 1380, True)
    # AO и тени
    ao_rect(ctx, 0, 0, W, 300, 't', 120, 0.35)
    ao_rect(ctx, 0, 1300, W, 160, 'b', 80, 0.3)
    ao_rect(ctx, 0, 0, 200, 1460, 'l', 120, 0.35); ao_rect(ctx, W - 200, 0, 200, 1460, 'r', 100, 0.25)
    texture(s, 2, 5)
    return s, ctx

# ============================================================ КУХНЯ
def kuhnya(t=0):
    s, ctx = B.kuhnya(t)
    # над шкафами: корзинки, банки, тарелки на ребре
    for k, (bx, bw, bh, c) in enumerate(((30, 120, 70, '#b8864a'), (180, 90, 100, '#dfe9ee'), (300, 110, 60, '#c0322e'), (440, 80, 110, '#3f7a4f'), (560, 140, 80, '#b8864a'))):
        drop(ctx, bx, 140 - bh, bw, bh, 6, 6, 0, 0.2); ctx.new_path(); rrect(ctx, bx, 140 - bh, bw, bh, 8); fill_stroke(ctx, c, 4)
        if c == '#b8864a':
            for j in range(4): ctx.new_path(); ctx.move_to(bx + 6, 140 - bh + 14 + j*14); ctx.line_to(bx + bw - 6, 140 - bh + 14 + j*14); ctx.set_line_width(2); col(ctx, '#7a5a2a'); ctx.stroke()
    # полка между шкафами и фартуком: банки с крупами, специи
    ctx.new_path(); rrect(ctx, 10, 670, 380, 18, 4); fill_stroke(ctx, '#8a5a32', 4)
    for k, (fc, lb) in enumerate((('#f2e2a0', 'РИС'), ('#a0522d', 'ГРЕЧКА'), ('#fbf7ea', 'САХАР'), ('#e8c070', 'МУКА'), ('#3a2a20', 'КОФЕ'))):
        jar(ctx, 20 + k*74, 596, 60, 74, fc, ['#c0322e', '#e3b23c', '#2f63b8', '#3f8f4f', '#c0322e'][k], lb)
    for k in range(8): ctx.new_path(); rrect(ctx, 400 + k*36, 630, 26, 40, 4); fill_stroke(ctx, ['#c0322e', '#e3b23c', '#3f8f4f', '#a0522d'][k % 4], 3)
    ctx.new_path(); rrect(ctx, 392, 670, 300, 14, 3); fill_stroke(ctx, '#8a5a32', 3)
    # рейлинг с половниками и прихватками
    ctx.new_path(); ctx.move_to(40, 760); ctx.line_to(400, 760); ctx.set_line_width(8); col(ctx, '#c8ced6'); ctx.stroke()
    for k, kind in enumerate(('ladle', 'spat', 'whisk', 'mitt', 'ladle')):
        x = 70 + k*70; ctx.new_path(); ctx.move_to(x, 760); ctx.line_to(x, 780); ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
        if kind == 'mitt': ctx.new_path(); rrect(ctx, x - 26, 780, 52, 80, 20); fill_stroke(ctx, '#c0322e', 4); continue
        ctx.new_path(); ctx.rectangle(x - 5, 780, 10, 120); fill_stroke(ctx, '#c8ced6', 3)
        if kind == 'ladle': ellipse(ctx, x, 910, 22, 16, '#c8ced6', 4)
        if kind == 'spat': ctx.new_path(); rrect(ctx, x - 16, 890, 32, 40, 4); fill_stroke(ctx, '#2a2a34', 3)
        if kind == 'whisk': ellipse(ctx, x, 916, 16, 30, '#ffffff', 3, 0.3)
    # на столешнице: чайник, микроволновка, разделочная доска, хлебница
    ctx.new_path(); rrect(ctx, 10, 980, 210, 120, 10); fill_stroke(ctx, '#e8e4da', 5)
    ctx.new_path(); rrect(ctx, 26, 996, 130, 88, 6); fill_stroke(ctx, '#2a2a34', 3); text(ctx, '0:00', 188, 1030, 16, '#9cff8a')
    ctx.new_path(); ellipse(ctx, 300, 1060, 50, 44, '#c0322e', 5); poly(ctx, [(340, 1050), (380, 1030), (384, 1040), (346, 1066)], '#c0322e', 4)
    ctx.new_path(); ctx.arc(300, 1020, 30, math.pi, 2*math.pi); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
    ctx.new_path(); ctx.save(); ctx.translate(690, 1040); ctx.rotate(0.08); rrect(ctx, -60, -60, 120, 120, 14); fill_stroke(ctx, '#c8945a', 4); ellipse(ctx, 0, -40, 10, 10, '#000000', 0, 0.3); ctx.restore()
    # полотенце на ручке духовки, плита с конфорками
    ctx.new_path(); ctx.rectangle(220, 1170, 60, 120); fill_stroke(ctx, '#f4f1ea', 4)
    for k in range(4): ctx.new_path(); ctx.rectangle(220, 1180 + k*28, 60, 10); col(ctx, '#c0322e', 0.8); ctx.fill()
    # стулья у стола, кошачья миска, мешок картошки
    for cx_ in (90, 760):
        ctx.new_path(); rrect(ctx, cx_ - 70, 1440, 140, 220, 10); fill_stroke(ctx, '#8a5a32', 5)
        for j in range(3): ctx.new_path(); ctx.rectangle(cx_ - 56, 1460 + j*50, 112, 14); col(ctx, '#6a3e22'); ctx.fill()
    ctx.new_path(); ellipse(ctx, 980, 1880, 46, 16, '#2f63b8', 4); ellipse(ctx, 980, 1874, 34, 8, '#a0522d', 0)
    # окно: горшки на подоконнике
    plant(ctx, 840, 580, 0.45, '#b0522d', 7); plant(ctx, 990, 580, 0.4, '#2f63b8', 9)
    # ещё магниты/открытки на холодильнике
    for k, (mx, my, c) in enumerate(((850, 660, '#ffd23a'), (1030, 690, '#6bb8ff'), (1040, 900, '#e8404a'), (860, 920, '#3f8f4f'))):
        ellipse(ctx, mx, my, 14, 14, c, 4)
    ctx.new_path(); ctx.save(); ctx.translate(1000, 900); ctx.rotate(0.1); ctx.rectangle(-30, -40, 60, 80); fill_stroke(ctx, '#d43b30', 3); text(ctx, 'С НГ', 0, 6, 16, '#ffffff'); ctx.restore()
    ao_rect(ctx, 0, 0, W, 160, 't', 120, 0.3); ao_rect(ctx, 0, 1100, 800, 40, 't', 40, 0.4)
    ao_rect(ctx, 0, 0, 200, 1500, 'l', 100, 0.3); ao_rect(ctx, 0, 1500, W, 420, 'b', 160, 0.3)
    texture(s, 3, 5)
    return s, ctx

# ============================================================ ПОДЪЕЗД
def podezd(t=0, flicker=True):
    s, ctx = B.podezd(t, flicker)
    # трубы и кабели вдоль стены
    for k, (y, w_, c) in enumerate(((60, 26, '#6a6a62'), (100, 14, '#8a3a2a'))):
        ctx.new_path(); ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(w_ + 10); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(w_); col(ctx, c); ctx.stroke()
        for x in range(80, W, 220): ctx.new_path(); ctx.rectangle(x, y - w_/2 - 8, 16, w_ + 16); fill_stroke(ctx, '#4a4a44', 3)
    ctx.new_path(); ctx.move_to(40, 0); ctx.line_to(40, 1000); ctx.set_line_width(30); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(20); col(ctx, '#7a7a72'); ctx.stroke()
    for k in range(6): cable(ctx, [(460 + k*14, 120), (470 + k*14, 220), (480 + k*14, 300), (500 + k*14, 380)], ['#1d1b22', '#3a3a3a', '#d43b30', '#2a2a2a', '#3a4a6a', '#1d1b22'][k], 4)
    # объявления
    poster(ctx, 820, 760, 180, 170, 0.06, '#fbf7ea', [('ВНИМАНИЕ!', 22), ('31.12 отключение', 14), ('горячей воды', 14)], seed=2)
    poster(ctx, 360, 860, 150, 120, -0.1, '#f2e26a', [('ПОТЕРЯЛСЯ', 18), ('КОТ', 26)], seed=3)
    poster(ctx, 160, 760, 140, 110, 0.12, '#ffd2d2', [('ДЕД МОРОЗ', 16), ('на дом', 16), ('ЗВОНИТЕ', 14)], '#c0322e', seed=4)
    # граффити и сердечки
    ctx.save(); ctx.translate(660, 940); ctx.rotate(-0.15); B.setfont(ctx, 40); ctx.move_to(0, 0); col(ctx, '#2a2a2a', 0.45); ctx.show_text('ЛЁХА + 25'); ctx.restore()
    # батарея, коляска, ведро, санки
    for k in range(8): ctx.new_path(); rrect(ctx, 620 + k*26, 1040, 22, 140, 8); fill_stroke(ctx, '#c8c4ba', 4)
    ctx.new_path(); ctx.arc(230, 1600, 34, 0, 2*math.pi); fill_stroke(ctx, '#2a2a2a', 5); ctx.new_path(); ctx.arc(400, 1600, 34, 0, 2*math.pi); fill_stroke(ctx, '#2a2a2a', 5)
    ctx.new_path(); ctx.move_to(180, 1440); ctx.curve_to(180, 1580, 450, 1580, 450, 1440); ctx.close_path(); fill_stroke(ctx, '#3a5a8a', 6)
    ctx.new_path(); ctx.move_to(450, 1450); ctx.line_to(500, 1380); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
    ctx.new_path(); poly(ctx, [(880, 1760), (960, 1760), (950, 1660), (890, 1660)], '#8a8a92', 5)
    ctx.new_path(); ctx.arc(920, 1660, 36, math.pi, 2*math.pi); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    # коврики у дверей, окурки, следы
    ctx.new_path(); rrect(ctx, 500, 1360, 260, 60, 8); fill_stroke(ctx, '#5a3a2a', 4)
    for k, (cx, cy) in enumerate(((600, 1820), (650, 1840), (720, 1760))): ellipse(ctx, cx, cy, 10, 3, '#e8e0c8', 2)
    ao_rect(ctx, 0, 0, W, 300, 't', 160, 0.4); ao_rect(ctx, 0, 0, 200, 1920, 'l', 160, 0.4); ao_rect(ctx, W - 200, 0, 200, 1920, 'r', 160, 0.4)
    texture(s, 4, 5)
    return s, ctx

def sheet(out):
    import ng_chars as C
    items = []
    s, c = B.look(prihozhaya(0.5)[0], 0.5, ((540, 200, 520, '#ffe6a0'), (540, 1620, 300, '#ffe6a0'))); B.timer(c, '23:04'); items.append((s, 'ПРИХОЖАЯ'))
    s, c = B.look(gostinaya(0.5, 'alert')[0], 0.5, ((280, 940, 420, '#ff3030'), (830, 1100, 420, '#ffd166'), (540, 100, 400, '#ffe6a0'))); items.append((s, 'ГОСТИНАЯ'))
    k0, _ = kuhnya(0.5); s, c = B.look(k0, 0.5, ((540, 400, 600, '#ffd9a0'),)); c.set_operator(cairo.OPERATOR_HSL_COLOR); col(c, '#a07a4a', 0.55); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    c.new_path(); rrect(c, 340, 230, 400, 90, 20); col(c, '#000000', 0.6); c.fill(); text(c, 'ЧАС НАЗАД', 540, 292, 56, '#ffffff'); items.append((s, 'КУХНЯ · флешбэк'))
    s, c = podezd(0.2); s, c = B.look(s, 0.2, ((540, 170, 600, '#ffe6a0'),)); c.save(); c.translate(560, 2180); c.scale(1.25, 1.25); C.draw_ded(c, 0, 0, {'bag': True}); c.restore()
    s, c = B.glazok(s, 540, 900, 520); items.append((s, 'ПОДЪЕЗД В ГЛАЗОК'))
    os.makedirs('fony', exist_ok=True)
    for (s, name), fn in zip(items, ('prihozhaya', 'gostinaya', 'kuhnya', 'glazok')): s.write_to_png(f'fony/{fn}.png')
    sc = 0.5; Wd = int(W*sc*4 + 40*5); Hd = int(H*sc + 140)
    big = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(big)
    ctx.rectangle(0, 0, Wd, Hd); col(ctx, '#12141c'); ctx.fill()
    for i, (s, name) in enumerate(items):
        x = 40 + i*(W*sc + 40)
        ctx.save(); ctx.translate(x, 40); ctx.scale(sc, sc); ctx.set_source_surface(s); ctx.paint(); ctx.restore()
        text(ctx, name, x + W*sc/2, 40 + H*sc + 60, 30, '#ffffff')
    big.write_to_png(out)

if __name__ == '__main__':
    sheet('fony.png'); print('ok')
