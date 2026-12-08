import cairo, math, sys, subprocess, os, random, numpy as np

W, H, FPS, N = 1080, 1920, 30, 222
OUT = '#1d1b22'
SKIN = '#ecc6a6'
FLOOR_Y = 1580
MX, DX = 200, 960          # hip x of mom / dad

# ---------------- helpers ----------------
def hx(c):
    c = c.lstrip('#'); return tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))
def col(ctx, c, a=1):
    r, g, b = hx(c); ctx.set_source_rgba(r, g, b, a)

def ease(t, e):
    t = min(max(t, 0), 1)
    if e == 'l': return t
    if e == 'i': return t*t*t
    if e == 'o': return 1-(1-t)**3
    if e == 'b':
        s = 1.9; t -= 1; return t*t*((s+1)*t+s)+1
    return t*t*(3-2*t)

def K(f, keys):
    if f <= keys[0][0]: return np.array(keys[0][1], float)
    for i in range(len(keys)-1):
        f0, v0 = keys[i][0], np.array(keys[i][1], float)
        f1, v1 = keys[i+1][0], np.array(keys[i+1][1], float)
        e = keys[i+1][2] if len(keys[i+1]) > 2 else 'io'
        if f <= f1: return v0 + (v1-v0)*ease((f-f0)/(f1-f0), e)
    return np.array(keys[-1][1], float)

def blink(f, starts):
    for s in starts:
        d = f - s
        if 0 <= d < 4: return [0.5, 1, 1, 0.5][int(d)]
    return 0

def rot(v, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([v[0]*c - v[1]*s, v[0]*s + v[1]*c])

def ik(s, t, l1, l2, sign):
    s, t = np.array(s, float), np.array(t, float)
    d = t - s; dist = np.linalg.norm(d)
    dist = min(max(dist, abs(l1-l2)+1), (l1+l2)*0.999)
    a = math.atan2(d[1], d[0])
    A = math.acos((l1*l1 + dist*dist - l2*l2)/(2*l1*dist))
    e = s + l1*np.array([math.cos(a+sign*A), math.sin(a+sign*A)])
    h = s + dist*np.array([math.cos(a), math.sin(a)])
    return e, h

def path(ctx, pts, close=True):
    ctx.move_to(*pts[0])
    for p in pts[1:]: ctx.line_to(*p)
    if close: ctx.close_path()

def fill_stroke(ctx, c, lw=7, a=1):
    col(ctx, c, a); ctx.fill_preserve()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(lw); col(ctx, OUT); ctx.stroke()

def poly(ctx, pts, c, lw=7):
    path(ctx, pts); fill_stroke(ctx, c, lw)

def ellipse_path(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()

def ellipse(ctx, x, y, rx, ry, c, lw=7, a=1):
    ellipse_path(ctx, x, y, rx, ry)
    if lw: fill_stroke(ctx, c, lw, a)
    else: col(ctx, c, a); ctx.fill()

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x+w-r, y+r, r, -math.pi/2, 0); ctx.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    ctx.arc(x+r, y+h-r, r, math.pi/2, math.pi); ctx.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    ctx.close_path()

def tube(ctx, pts, w, c, hi):
    """Sleeve / trouser tube with the glossy highlight stripe used in the reference."""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, cc in ((w+14, OUT), (w, c)):
        path(ctx, pts, False); ctx.set_line_width(lw); col(ctx, cc); ctx.stroke()
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a), np.array(b); d = b-a; L = np.linalg.norm(d)
        if L < 30: continue
        n = np.array([-d[1], d[0]])/L
        p0 = a + d*0.18 - n*w*0.24; p1 = a + d*0.78 - n*w*0.24
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.set_line_width(w*0.16); col(ctx, hi, 0.75); ctx.stroke()

def mitt(ctx, p, ang, r=26):
    ctx.save(); ctx.translate(*p); ctx.rotate(ang)
    ellipse(ctx, 0, 0, r*1.08, r, SKIN, 6)
    ctx.arc(-r*0.25, -r*0.1, r*0.45, math.pi*0.9, math.pi*1.6)
    ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.restore()

def seg_angle(a, b):
    return math.atan2(b[1]-a[1], b[0]-a[0])

# ---------------- face ----------------
def face(ctx, sp, look, bl, mouth, brow):
    er, ex0, ey = sp['er'], sp['ex'], sp['ey']
    for sx in (-1, 1):
        ex = sx*ex0
        if sp.get('bags'):
            ctx.save(); ctx.translate(ex, ey + er*0.95); ctx.scale(er*0.95, er*0.42)
            ctx.arc(0, 0, 1, 0, math.pi); ctx.restore(); col(ctx, '#7d5848', 0.33); ctx.fill()
        ctx.save(); ctx.arc(ex, ey, er, 0, 2*math.pi); col(ctx, '#ffffff'); ctx.fill_preserve()
        ctx.clip();
        ix, iy = ex + look[0]*er*0.42, ey + look[1]*er*0.3
        ctx.arc(ix, iy, er*0.56, 0, 2*math.pi); col(ctx, sp['iris']); ctx.fill_preserve()
        ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
        ctx.arc(ix, iy, er*0.28, 0, 2*math.pi); col(ctx, '#15121a'); ctx.fill()
        ctx.arc(ix+er*0.18, iy-er*0.2, er*0.13, 0, 2*math.pi); col(ctx, '#ffffff'); ctx.fill()
        lid = sp['lid'] + (1-sp['lid'])*bl
        if lid > 0:
            yl = ey - er + 2*er*lid
            ctx.rectangle(ex-er-4, ey-er-4, 2*er+8, yl-(ey-er)+4); col(ctx, SKIN); ctx.fill()
            ctx.move_to(ex-er, yl); ctx.line_to(ex+er, yl); ctx.set_line_width(6 if bl < 0.9 else 7); col(ctx, OUT); ctx.stroke()
        ctx.restore()
        ctx.arc(ex, ey, er, 0, 2*math.pi); ctx.set_line_width(5.5); col(ctx, OUT); ctx.stroke()
        if sp.get('lashes'):
            for k in range(2):
                a0 = -0.35 - k*0.45
                px, py = ex + sx*er*math.cos(a0), ey + er*math.sin(a0)
                ctx.move_to(px, py); ctx.line_to(px + sx*11, py - 7 - k*2)
                ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, OUT); ctx.stroke()
        # brows: brow>0 angry (inner down), <0 worried (inner up)
        by = ey - er - 12
        ctx.move_to(ex - sx*er*0.95, by + brow*9);
        ctx.curve_to(ex - sx*er*0.3, by - 6 + brow*3, ex + sx*er*0.4, by - 7 - brow*2, ex + sx*er*1.05, by + 2 - brow*4)
        ctx.set_line_width(sp['bw']); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, sp['bc']); ctx.stroke()
    # nose
    ctx.move_to(-2, ey+er*0.9); ctx.curve_to(-8, ey+er*1.5, -4, ey+er*1.75, 6, ey+er*1.7)
    ctx.set_line_width(3.5); col(ctx, '#b88468'); ctx.stroke()
    if sp.get('blush'):
        for sx in (-1, 1): ellipse(ctx, sx*ex0*1.45, ey+er*1.35, 12, 7, '#ee8c8c', 0, 0.4)
    my = sp['my']; k = sp['mk']
    shapes = {'X': (20, 2), 'M': (14, 4), 'E': (22, 9), 'A': (18, 20), 'O': (10, 13)}
    mw, mh = shapes[mouth]; mw *= k; mh *= k
    if mouth == 'X':
        ctx.move_to(-mw, my); ctx.curve_to(-6, my+3, 6, my+3, mw, my)
        ctx.set_line_width(4.5); col(ctx, OUT); ctx.stroke()
    else:
        ellipse_path(ctx, 0, my, mw, mh); col(ctx, '#8c1f2c'); ctx.fill_preserve()
        ctx.save(); ctx.clip_preserve(); ctx.new_path()
        if mh > 9: ellipse(ctx, 0, my+mh*0.75, mw*0.7, mh*0.5, '#e45f6e', 0)
        if mh > 6: ctx.rectangle(-mw, my-mh, 2*mw, mh*0.38); col(ctx, '#ffffff'); ctx.fill()
        ctx.restore()
        ellipse_path(ctx, 0, my, mw, mh); ctx.set_line_width(4.5); col(ctx, OUT); ctx.stroke()

# ---------------- characters ----------------
def legs(ctx, hip, feet, l, pants, hi, shoe, w, sep):
    for i, (fx, fy) in enumerate(feet):
        h = hip + np.array([(-1 if i == 0 else 1)*sep, 0])
        k, a = ik(h, (fx, fy-16), l, l, 1 if i == 0 else -1)
        k = (h+a)/2 + (k-(h+a)/2)*0.3
        tube(ctx, [h, k, a], w, pants, hi)
    for i, (fx, fy) in enumerate(feet):
        ellipse(ctx, fx + (-12 if i == 0 else 12), fy-8, 40, 15, shoe, 6)

def frame_of(hip, lean, L):
    u = rot((0, -1), lean); n = rot((1, 0), lean)
    return hip + u*L, u, n

MOM_FACE = dict(er=21, ex=22, ey=-8, iris='#4f7fb0', lid=0.22, lashes=True, bags=False,
                bw=4, bc='#8a6a3a', my=42, mk=0.95, blush=True)
DAD_FACE = dict(er=20, ex=25, ey=-6, iris='#5f4c40', lid=0.3, lashes=False, bags=True,
                bw=7, bc='#2a1d16', my=46, mk=0.9, blush=False)

def mom_head(ctx, sway, S):
    # face shape (narrow, tapered chin), ears hidden by hair
    ctx.move_to(-52, -30); ctx.curve_to(-54, -82, 54, -82, 52, -30)
    ctx.curve_to(52, 22, 30, 70, 0, 76); ctx.curve_to(-30, 70, -52, 22, -52, -30)
    fill_stroke(ctx, SKIN, 6)
    face(ctx, MOM_FACE, S['look'], S['blink'], S['mouth'], S['brow'])
    # front hair: centre part + strands framing the face
    for sx in (-1, 1):
        ctx.move_to(sx*2, -66); ctx.curve_to(sx*40, -70, sx*60, -50, sx*62, -10)
        ctx.line_to(sx*66 + sway*0.9, 150); ctx.line_to(sx*48 + sway*0.9, 150)
        ctx.curve_to(sx*48, 40, sx*46, -10, sx*30, -40); ctx.curve_to(sx*20, -52, sx*8, -58, sx*2, -60)
        ctx.close_path(); fill_stroke(ctx, '#d9b25e', 6)
        ctx.move_to(sx*50, -30); ctx.line_to(sx*56 + sway*0.5, 120); ctx.set_line_width(3); col(ctx, '#b38c3e'); ctx.stroke()
        ctx.move_to(sx*22, -58); ctx.curve_to(sx*40, -62, sx*50, -48, sx*52, -30); ctx.set_line_width(5); col(ctx, '#f2d98f'); ctx.stroke()
        # gold earrings
        ctx.arc(sx*50, 22, 7, 0, 2*math.pi); fill_stroke(ctx, '#e0b23a', 4)

CS = 0.9
def cs(p, cx):
    return np.array([cx + (p[0]-cx)*CS, FLOOR_Y + (p[1]-FLOOR_Y)*CS])

def mom(ctx, f, S):
    ctx.save(); ctx.translate(MX, FLOOR_Y); ctx.scale(CS, CS); ctx.translate(-MX, -FLOOR_Y)
    hip = np.array([MX, FLOOR_Y - 385 + S['drop']])
    sh, u, n = frame_of(hip, S['lean'], 300)
    sL, sR = sh - n*70, sh + n*70
    eL, hL = ik(sL, S['hL'], 160, 152, 1)
    eR, hR = ik(sR, S['hR'], 160, 152, -1)
    head = sh + u*96; ha = S['lean']*0.55 + S['tilt']
    # hair behind body
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha))
    ctx.move_to(-66, -30); ctx.curve_to(-72, -100, 72, -100, 66, -30)
    ctx.line_to(74+S['sway'], 165); ctx.line_to(-74+S['sway'], 165); ctx.close_path(); fill_stroke(ctx, '#d9b25e', 6)
    ctx.restore()
    legs(ctx, hip, [(MX-34, FLOOR_Y), (MX+34, FLOOR_Y)], 196, '#2c2b44', '#4a4a6e', '#7d2634', 58, 30)
    tube(ctx, [sL, eL, hL], 42, '#8c2a3e', '#b4566b'); mitt(ctx, hL, seg_angle(eL, hL))
    # neck
    nb = sh + u*6; nt = sh + u*40
    poly(ctx, [nb - n*15, nb + n*15, nt + n*13, nt - n*13], SKIN, 5)
    # blazer
    bt = [hip - n*74 + u*0, hip + n*74, sh + n*82, sh - n*82]
    poly(ctx, bt, '#8c2a3e')
    poly(ctx, [hip - n*28 + u*4, hip + n*28 + u*4, sh + n*30, sh - n*30], '#f3ede6', 5)
    for sx in (-1, 1):  # lapels
        ctx.move_to(*(sh + n*sx*30)); ctx.line_to(*(sh + n*sx*42 - u*130)); ctx.line_to(*(hip + n*sx*28 + u*4))
        ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
        ctx.move_to(*(hip + n*sx*70 + u*20)); ctx.line_to(*(sh + n*sx*78 - u*20)); ctx.set_line_width(7); col(ctx, '#a8455a', 0.7); ctx.stroke()
    for k in (120, 200):
        p = sh - u*k + n*40; ctx.arc(p[0], p[1], 5, 0, 2*math.pi); fill_stroke(ctx, '#5e1726', 3)
    # necklace
    c0, c1 = sh + n*16 + u*30, sh - n*16 + u*30; pd = sh - u*45
    ctx.move_to(*c0); ctx.curve_to(*(c0 - u*45), *(pd + n*14), *pd); ctx.curve_to(*(pd - n*14), *(c1 - u*45), *c1)
    ctx.set_line_width(3); col(ctx, '#d6a63a'); ctx.stroke()
    ctx.arc(pd[0], pd[1]+8, 8, 0, 2*math.pi); fill_stroke(ctx, '#e0b23a', 3.5)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha)); mom_head(ctx, S['sway'], S); ctx.restore()
    if S['case'] is not None: suitcase(ctx, *S['case'])
    tube(ctx, [sR, eR, hR], 42, '#8c2a3e', '#b4566b'); mitt(ctx, hR, seg_angle(eR, hR))
    ctx.restore()
    return cs(head, MX)

def dad(ctx, f, S):
    ctx.save(); ctx.translate(DX, FLOOR_Y); ctx.scale(CS, CS); ctx.translate(-DX, -FLOOR_Y)
    hip = np.array([DX, FLOOR_Y - 392 + S['drop']])
    sh, u, n = frame_of(hip, S['lean'], 330)
    sL, sR = sh - n*90, sh + n*90
    eL, hL = ik(sL, S['hL'], 172, 165, 1)
    eR, hR = ik(sR, S['hR'], 172, 165, -1)
    legs(ctx, hip, [(DX-42, FLOOR_Y), (DX+42, FLOOR_Y)], 200, '#2c3346', '#46506b', '#4a3122', 66, 36)
    tube(ctx, [sL, eL, hL], 52, '#3e6e9e', '#6b98c8'); mitt(ctx, hL, seg_angle(eL, hL), 29)
    bt = [hip - n*92, hip + n*92, sh + n*98, sh - n*98]
    poly(ctx, bt, '#3e6e9e')
    # hem rib + cable-knit chevrons
    path(ctx, [hip - n*92, hip + n*92, hip + n*92 + u*26, hip - n*92 + u*26]); col(ctx, '#355f8a'); ctx.fill()
    ctx.move_to(*(hip - n*90 + u*26)); ctx.line_to(*(hip + n*90 + u*26)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    for cx in (-40, 40):
        for k in range(5):
            c = sh - u*(80 + k*48) + n*cx
            ctx.move_to(*(c - n*12 + u*8)); ctx.line_to(*c); ctx.line_to(*(c + n*12 + u*8))
            ctx.set_line_width(4); col(ctx, '#2b5580'); ctx.stroke()
    for sx in (-1, 1):
        ctx.move_to(*(hip + n*sx*84 + u*40)); ctx.line_to(*(sh + n*sx*90 - u*30)); ctx.set_line_width(8); col(ctx, '#5f8fc0', 0.55); ctx.stroke()
    # turtleneck
    poly(ctx, [sh - n*42 + u*2, sh + n*42 + u*2, sh + n*36 + u*34, sh - n*36 + u*34], '#3a679a', 5)
    head = sh + u*104; ha = S['lean']*0.5 + S['tilt']
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha))
    for sx in (-1, 1): ellipse(ctx, sx*60, 4, 11, 17, SKIN, 5)
    ctx.move_to(-60, -34); ctx.curve_to(-62, -88, 62, -88, 60, -34)
    ctx.curve_to(60, 30, 40, 76, 0, 82); ctx.curve_to(-40, 76, -60, 30, -60, -34)
    fill_stroke(ctx, SKIN, 6)
    face(ctx, DAD_FACE, S['look'], S['blink'], S['mouth'], S['brow'])
    ctx.move_to(-62, -22); ctx.curve_to(-70, -98, 70, -98, 62, -22)
    ctx.curve_to(56, -46, 30, -52, 0, -50); ctx.curve_to(-30, -50, -52, -44, -62, -22)
    fill_stroke(ctx, '#7a4a2a', 6)
    ctx.move_to(-30, -66); ctx.curve_to(-10, -76, 20, -76, 38, -68); ctx.set_line_width(6); col(ctx, '#9c6842'); ctx.stroke()
    ctx.restore()
    tube(ctx, [sR, eR, hR], 52, '#3e6e9e', '#6b98c8'); mitt(ctx, hR, seg_angle(eR, hR), 29)
    ctx.restore()
    return cs(head, DX)

def suitcase(ctx, x, y, ang, sx=1, sy=1, sc=1):
    ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(ang)); ctx.scale(sx*sc, sy*sc)
    rrect(ctx, -24, -74, 48, 26, 8); ctx.set_line_width(11); col(ctx, OUT); ctx.stroke_preserve()
    ctx.set_line_width(4); col(ctx, '#3a3f4f'); ctx.stroke()
    for wx in (-62, 62): ellipse(ctx, wx, 58, 10, 10, '#2a2a33', 5)
    rrect(ctx, -90, -52, 180, 110, 16); fill_stroke(ctx, '#2d4b7a', 7)
    for k in range(4):
        yy = -30 + k*24; ctx.move_to(-82, yy); ctx.line_to(82, yy); ctx.set_line_width(4); col(ctx, '#203a63'); ctx.stroke()
    ctx.move_to(-70, -40); ctx.line_to(-20, -40); ctx.set_line_width(6); col(ctx, '#5a7fb5', 0.8); ctx.stroke()
    ctx.restore()

# ---------------- background ----------------
random.seed(7)
PLANKS = []
for r, yy in enumerate(range(FLOOR_Y, H+300, 48)):
    x = -300 + random.randint(0, 160)
    while x < W+300:
        L = random.randint(150, 270)
        PLANKS.append((x, yy, L, random.choice(['#b97f4b', '#ad7443', '#c28a55', '#a46a3d', '#b67b47'])))
        x += L
DUST = [(random.uniform(0, W), random.uniform(250, FLOOR_Y), random.uniform(1.5, 4), random.uniform(0, 6.28)) for _ in range(55)]

def sconce(ctx, cx, cy):
    ctx.arc(cx, cy-26, 6, 0, 2*math.pi); ctx.fill()
    ctx.move_to(cx-15, cy-14); ctx.curve_to(cx-18, cy+8, cx-8, cy+18, cx, cy+20)
    ctx.curve_to(cx+8, cy+18, cx+18, cy+8, cx+15, cy-14); ctx.close_path(); ctx.fill()
    ctx.rectangle(cx-4, cy+18, 8, 10); ctx.fill()
    ctx.move_to(cx-12, cy+30); ctx.line_to(cx+12, cy+30); ctx.set_line_width(4); ctx.stroke()

def background(ctx, f, lamp_ang):
    col(ctx, '#e6dfcf'); ctx.rectangle(-300, -300, W+600, 560); ctx.fill()
    col(ctx, '#ead9b3'); ctx.rectangle(-300, 262, W+600, FLOOR_Y-262); ctx.fill()
    col(ctx, '#d5c194')
    for row, yy in enumerate(range(330, FLOOR_Y, 150)):
        for xx in range(-300, W+300, 130):
            sconce(ctx, xx + (65 if row % 2 else 0), yy)
    # moulding
    col(ctx, '#f2ece0'); ctx.rectangle(-300, 244, W+600, 22); ctx.fill()
    for yy in (244, 266):
        ctx.move_to(-300, yy); ctx.line_to(W+300, yy); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    # stairwell in the doorway
    dx0, dx1, dy0 = 450, 900, 545
    g = cairo.LinearGradient(0, dy0, 0, 1150); g.add_color_stop_rgb(0, *hx('#466657')); g.add_color_stop_rgb(1, *hx('#3a574b'))
    ctx.rectangle(dx0, dy0, dx1-dx0, 1150-dy0); ctx.set_source(g); ctx.fill()
    col(ctx, '#a6aaa6'); ctx.rectangle(dx0, 1150, dx1-dx0, FLOOR_Y-1150); ctx.fill()
    ctx.move_to(dx0, 1150); ctx.line_to(dx1, 1150); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for k in range(5):
        yy = 1420 + k*34; ctx.move_to(dx0, yy); ctx.line_to(dx1, yy); ctx.set_line_width(4); col(ctx, '#868a87'); ctx.stroke()
    for k in range(7):
        xx = dx0+35+k*64; top = 1130 - (xx-dx0)*0.55*0
        ctx.move_to(xx, 1395 - (xx-dx0)*0.62); ctx.line_to(xx, 1420); ctx.set_line_width(7); col(ctx, '#222226'); ctx.stroke()
    ctx.move_to(dx0, 1395); ctx.line_to(dx1, 1395 - (dx1-dx0)*0.62)
    ctx.set_line_width(16); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(9); col(ctx, '#6e4426'); ctx.stroke()
    for x, y, r, ph in DUST:
        if dx0 < x < dx1 and y < 1150:
            yy = y + math.sin(f*0.03 + ph)*12; ctx.arc(x + math.sin(f*0.02+ph)*8, yy, r*0.8, 0, 2*math.pi); col(ctx, '#ffffff', 0.25); ctx.fill()
    # frame
    ctx.rectangle(dx0-14, dy0-14, dx1-dx0+28, FLOOR_Y-dy0); ctx.set_line_width(28); col(ctx, '#efe8da'); ctx.stroke()
    ctx.rectangle(dx0-28, dy0-28, dx1-dx0+56, FLOOR_Y-dy0+20); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.rectangle(dx0, dy0, dx1-dx0, FLOOR_Y-dy0+40); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    # coat rack (left)
    for cx0, cx1, c in ((-40, 70, '#6a5aa8'), (40, 150, '#3f4352'), (130, 250, '#c9954a')):
        ctx.move_to(cx0+20, 640); ctx.line_to(cx1-20, 640); ctx.line_to(cx1+8, 1240); ctx.line_to(cx0-8, 1240); ctx.close_path(); fill_stroke(ctx, c, 6)
        ctx.move_to((cx0+cx1)/2, 660); ctx.line_to((cx0+cx1)/2, 1230); ctx.set_line_width(4); col(ctx, OUT, 0.5); ctx.stroke()
    ctx.rectangle(-60, 612, 360, 26); fill_stroke(ctx, '#7a4c2c', 6)
    ellipse(ctx, 60, 588, 62, 30, '#d65446', 6); ellipse(ctx, 60, 548, 18, 18, '#f1ece4', 5)
    rrect(ctx, 165, 568, 110, 44, 16); fill_stroke(ctx, '#3a3d48', 6)
    ctx.rectangle(-60, 1330, 360, 22); fill_stroke(ctx, '#7a4c2c', 6)
    for sx0, c in ((-10, '#e9e6e0'), (90, '#7d5a8a'), (190, '#3b3b44')):
        ellipse(ctx, sx0+30, 1312, 42, 18, c, 5)
    # wardrobe edge (right)
    poly(ctx, [(1040, 640), (1120, 640), (1120, FLOOR_Y), (1040, FLOOR_Y)], '#7a4a2c')
    poly(ctx, [(1020, 612), (1120, 612), (1120, 642), (1020, 642)], '#5e3820')
    # baseboard
    col(ctx, '#f1ebdf'); ctx.rectangle(-300, FLOOR_Y-30, W+600, 30); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    # parquet
    for x, y, L, c in PLANKS:
        ctx.rectangle(x, y, L, 48); col(ctx, c); ctx.fill_preserve(); ctx.set_line_width(2.5); col(ctx, '#7c4c2a'); ctx.stroke()
    # door leaf (hinged at left jamb, swung into the room)
    poly(ctx, [(470, 572), (300, 500), (300, FLOOR_Y+34), (470, FLOOR_Y-6)], '#7b4b30')
    poly(ctx, [(445, 640), (330, 590), (330, 1020), (445, 1050)], '#8a5838', 5)
    poly(ctx, [(445, 1110), (330, 1090), (330, 1480), (445, 1480)], '#8a5838', 5)
    ellipse(ctx, 318, 1110, 8, 10, '#d8b36a', 4)
    # welcome mat
    poly(ctx, [(520, FLOOR_Y+14), (860, FLOOR_Y+14), (890, FLOOR_Y+78), (495, FLOOR_Y+78)], '#a24e5c', 5)
    ctx.select_font_face('Inter Black'); ctx.set_font_size(34); t = 'WELCOME'
    tw = ctx.text_extents(t).x_advance; ctx.move_to(692-tw/2, FLOOR_Y+60); col(ctx, '#e5b3ba', 0.8); ctx.show_text(t)
    # lamp (pendulum)
    ctx.save(); ctx.translate(550, 266); ctx.rotate(math.radians(lamp_ang))
    ctx.move_to(0, 0); ctx.line_to(0, 140); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 0, 236, 30, 12, '#fff3cc', 4)
    ctx.move_to(-48, 140); ctx.curve_to(-60, 160, -80, 200, -88, 228); ctx.line_to(88, 228); ctx.curve_to(80, 200, 60, 160, 48, 140); ctx.close_path()
    fill_stroke(ctx, '#f2e2b4', 6)
    for k in range(-3, 4):
        ctx.move_to(k*14, 146); ctx.line_to(k*24, 226); ctx.set_line_width(2.5); col(ctx, '#cbb98a'); ctx.stroke()
    ctx.restore()
    # light cone from the doorway
    ctx.move_to(500, FLOOR_Y); ctx.line_to(860, FLOOR_Y); ctx.line_to(1000, H+200); ctx.line_to(360, H+200); ctx.close_path()
    col(ctx, '#fff0c8', 0.14); ctx.fill()

def foreground_fx(ctx, f):
    for x, y, r, ph in DUST:
        ctx.arc(x + math.sin(f*0.02+ph)*10, y + math.sin(f*0.025+ph*1.3)*14, r, 0, 2*math.pi); col(ctx, '#ffffff', 0.22); ctx.fill()

def vignette(ctx):
    g = cairo.RadialGradient(W/2, H*0.48, 500, W/2, H*0.48, 1250)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.32)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()

# ---------------- overlays ----------------
FONT = 'Inter Black'
def setfont(ctx, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); ctx.set_font_size(size)

def cap_word(ctx, s, x, y, size, fill):
    setfont(ctx, size)
    for dy, a in ((10, 0.18), (7, 0.25), (4, 0.35)):
        ctx.move_to(x, y+dy); ctx.text_path(s); col(ctx, '#0d0c12', a); ctx.fill()
    ctx.move_to(x, y); ctx.text_path(s); ctx.set_line_width(5); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, fill); ctx.fill()

def caption(ctx, f, page, y0=1530, size=86):
    t0, t1, lines = page
    if not (t0 <= f < t1): return
    a = min(1, (f-t0+1)/3 if t0 > 0 else 1, (t1-f)/3)
    ctx.push_group()
    for li, line in enumerate(lines):
        setfont(ctx, size); sp = ctx.text_extents('  ').x_advance*0.75
        wid = [ctx.text_extents(w).x_advance for w, _, _ in line]
        x = W/2 - (sum(wid) + sp*(len(line)-1))/2
        for (w, ts, key), ww in zip(line, wid):
            if f < ts: c = '#8e8e9e'
            else: c = '#ff2a2a' if key else '#ffffff'
            sc = 1 + 0.1*max(0, 1-(f-ts)/4) if f >= ts else 1
            ctx.save(); ctx.translate(x + ww/2, y0 + li*size*1.06); ctx.scale(sc, sc)
            cap_word(ctx, w, -ww/2, 0, size, c); ctx.restore(); x += ww + sp
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def chip(ctx, text, cx, cy, size, border, pointer=False, scale=1, alpha=1):
    setfont(ctx, size); tw = ctx.text_extents(text).x_advance
    w, h = tw + size*1.3, size*1.75
    ctx.push_group(); ctx.translate(cx, cy); ctx.scale(scale, scale)
    if pointer:
        path(ctx, [(-14, h/2-2), (14, h/2-2), (0, h/2+16)]); col(ctx, border); ctx.fill()
    rrect(ctx, -w/2, -h/2, w, h, size*0.45); col(ctx, '#121117'); ctx.fill_preserve()
    ctx.set_line_width(size*0.16); col(ctx, border); ctx.stroke()
    ctx.move_to(-tw/2, size*0.36); ctx.text_path(text); col(ctx, '#ffffff'); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(alpha)

# ---------------- animation ----------------
RELEASE, LAND = 41, 58

def mom_state(f):
    lean = float(K(f, [(0, 0), (28, -12), (35, -14), (40, 15, 'i'), (45, 20, 'o'), (58, 3), (68, 6), (80, 4),
                       (148, 4), (156, 8, 'o'), (175, 5), (200, 7), (221, 6)]))
    drop = float(K(f, [(0, 4), (28, 26), (35, 30), (40, -8, 'i'), (46, 6, 'o'), (58, 16), (72, 6), (148, 6),
                       (155, 16, 'o'), (166, 8), (221, 8)]))
    tilt = float(K(f, [(0, 0), (30, -4), (44, 6), (60, 0), (150, 0), (158, 8), (190, 6), (221, 9)]))
    oL = K(f, [(0, (-50, 140)), (12, (-60, 60)), (28, (-55, -215), 'o'), (35, (-58, -225)), (39, (10, -210), 'i'),
               (42, (110, -110), 'l'), (48, (150, 120), 'o'), (60, (-90, 290)), (72, (-95, 285)),
               (148, (-95, 285)), (156, (-120, 215), 'o'), (221, (-120, 215))])
    oR = K(f, [(0, (50, 140)), (12, (60, 60)), (28, (55, -220), 'o'), (35, (58, -230)), (39, (120, -200), 'i'),
               (42, (230, -70), 'l'), (48, (235, 110), 'o'), (60, (92, 290)), (72, (95, 285)),
               (146, (95, 285)), (151, (150, 80), 'i'), (156, (300, -40), 'b'), (221, (295, -30))])
    look = K(f, [(0, (0.8, 0)), (26, (0.3, -0.8)), (40, (0.9, -0.3)), (58, (1, 0.3)), (70, (1, 0)), (221, (1, 0))])
    mouth = 'X'
    for t, m in [(0, 'X'), (5, 'E'), (13, 'X'), (30, 'E'), (38, 'A'), (50, 'E'), (56, 'X'),
                 (154, 'O'), (158, 'A'), (161, 'O'), (165, 'M'), (168, 'E'), (172, 'X'),
                 (176, 'E'), (179, 'E'), (183, 'M'), (186, 'A'), (190, 'E'), (193, 'E'), (198, 'X')]:
        if f >= t: mouth = m
    return dict(lean=lean, drop=drop, tilt=tilt, oL=oL, oR=oR, look=look, mouth=mouth,
                brow=0.9, blink=blink(f, [12, 104, 183]))

def dad_state(f):
    lean = float(K(f, [(0, 0), (56, 0), (59, -9, 'o'), (64, -11), (76, -4), (92, -3), (100, 7), (118, 9),
                       (140, 6), (150, 0), (160, -4, 'o'), (175, -2), (221, -3)]))
    drop = float(K(f, [(0, 0), (57, 0), (59, -14, 'o'), (64, 16), (76, 6), (92, 4), (100, 14), (140, 10),
                       (152, 4), (221, 4)]))
    tilt = float(K(f, [(0, 0), (58, 0), (62, -6), (80, -3), (98, 4), (114, -6), (128, 5), (145, 0),
                       (160, -5), (221, -4)]))
    oL = K(f, [(0, (-112, 325)), (57, (-112, 325)), (59, (-150, 180), 'o'), (64, (-215, -70), 'b'), (76, (-195, -40)),
               (92, (-180, 10)), (100, (-200, 190)), (114, (-225, 120), 'o'), (122, (-205, 170)), (145, (-200, 180)),
               (160, (-115, 320)), (221, (-115, 320))])
    oR = K(f, [(0, (112, 325)), (57, (112, 325)), (59, (150, 180), 'o'), (64, (215, -75), 'b'), (76, (195, -45)),
               (92, (185, 10)), (100, (200, 180)), (114, (230, 110), 'o'), (122, (205, 165)), (145, (200, 175)),
               (160, (115, 320)), (221, (115, 320))])
    mouth = 'X'
    for t, m in [(0, 'X'), (59, 'O'), (90, 'X'),
                 (96, 'M'), (99, 'E'), (103, 'E'), (106, 'E'), (110, 'M'), (113, 'O'), (119, 'E'),
                 (123, 'M'), (126, 'O'), (134, 'X')]:
        if f >= t: mouth = m
    brow = float(K(f, [(0, -0.4), (57, -0.4), (60, -1.3, 'o'), (90, -0.9), (110, -1.1), (150, -0.7), (165, -1.2), (221, -1.2)]))
    return dict(lean=lean, drop=drop, tilt=tilt, oL=oL, oR=oR, mouth=mouth, brow=brow,
                blink=blink(f, [22, 88, 163]))

def world_hands(S, hipx, L, base):
    hip = np.array([hipx, FLOOR_Y - base + S['drop']])
    sh = hip + rot((0, -1), S['lean'])*L
    return sh + rot(S['oL'], S['lean']), sh + rot(S['oR'], S['lean'])

def case_held(S, hL, hR):
    return (hL + hR)/2 + rot((0, -58), S['lean']), S['lean']

P_LAND = np.array([660, 1480]); P_REL = None
def case_at(f, held_pos, held_ang):
    if f <= RELEASE: return (held_pos[0], held_pos[1], held_ang, 1, 1, 1)
    p0w, _ = P_REL
    p0, a0 = P_REL
    if f <= LAND:
        t = (f-RELEASE)/(LAND-RELEASE)
        x = p0[0] + (P_LAND[0]-p0[0])*t
        y = p0[1] + (P_LAND[1]-p0[1])*t - 4*240*t*(1-t)
        return (x, y, a0 + (360-a0)*t, 1, 1, CS*(1-0.25*t))
    d = f-LAND
    sx = 1 + 0.28*math.exp(-d/2.2)*math.cos(d*1.1); sy = 2 - sx
    bounce = -16*math.sin((d-3)/9*math.pi) if 3 < d < 12 else 0
    return (P_LAND[0], P_LAND[1] + bounce, 360, sx, sy, CS*0.75)

def sway_sim():
    out = []; pos = 0; vel = 0; prev = None
    for f in range(N):
        S = mom_state(f)
        hx_ = MX + math.sin(math.radians(S['lean']))*400
        acc = 0 if prev is None else (hx_ - prev)
        prev = hx_
        vel = vel*0.82 - acc*0.9 - pos*0.12
        pos = max(-40, min(40, pos + vel))
        out.append(pos)
    return out

def debris(f):
    items = [((-8, -15), '#c8343a', 46, 16), ((5, -18), '#f2f2f2', 38, 15), ((11, -11), '#25252c', 44, 16)]
    res = []; d = f - LAND
    if d < 0: return res
    for (vx, vy), c, w, h in items:
        y0 = P_LAND[1]-40; floor = 1500
        t = d; y = y0 + vy*t + t*t
        if y > floor:
            t = (-vy + math.sqrt(vy*vy + 4*(floor-y0)))/2; y = floor
        res.append((P_LAND[0] + vx*t, y, vx*t*4, c, w, h))
    return res

def render(f, ctx, sway):
    M = mom_state(f); D = dad_state(f); M['sway'] = sway[f]
    mL, mR = world_hands(M, MX, 300, 385); M['hL'], M['hR'] = mL, mR
    dL, dR = world_hands(D, DX, 330, 392); D['hL'], D['hR'] = dL, dR
    hp, ha = case_held(M, mL, mR); C = case_at(f, hp, ha)
    M['case'] = C if f <= RELEASE else None
    if 36 <= f <= LAND + 6:
        cp = cs(C[:2], MX) if f <= RELEASE else np.array(C[:2])
        d = cp - np.array([DX, 800]); D['look'] = d/np.linalg.norm(d)
    else:
        D['look'] = K(f, [(0, (-1, 0.1)), (70, (-1, 0.1)), (96, (-0.9, 0.2)), (221, (-1, 0.15))])
    z = float(K(f, [(0, 1.0), (56, 1.03, 'l'), (148, 1.05, 'l'), (166, 1.12), (221, 1.14, 'l')]))
    c = K(f, [(0, (540, 980)), (148, (560, 980), 'l'), (166, (420, 960)), (221, (410, 955), 'l')])
    d = f - LAND; shake = np.zeros(2)
    if 0 <= d < 14: shake = 22*math.exp(-d/3.5)*np.array([math.sin(d*2.7), math.cos(d*3.3)])
    ctx.save()
    ctx.translate(W/2 + shake[0], H/2 + shake[1]); ctx.scale(z, z); ctx.translate(-c[0], -c[1])
    lamp = 7*math.exp(-d/18)*math.sin(d*0.35) if d >= 0 else 0
    background(ctx, f, lamp)
    for x, y, ang, cc, w, h in debris(f):
        ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(ang)); rrect(ctx, -w/2, -h/2, w, h, 6)
        fill_stroke(ctx, cc, 5); ctx.restore()
    if f > RELEASE:
        if f <= RELEASE + 6:
            for k in (3, 2, 1):
                pc = case_at(f - k*0.5, hp, ha); ctx.push_group(); suitcase(ctx, pc[0], pc[1], pc[2], sc=pc[5])
                ctx.pop_group_to_source(); ctx.paint_with_alpha(0.12*k)
        suitcase(ctx, C[0], C[1], C[2], C[3], C[4], C[5])
    dh = dad(ctx, f, D)
    mh = mom(ctx, f, M)
    if RELEASE-2 <= f <= RELEASE+3:
        for k in range(3):
            ctx.move_to(mR[0]-60, mR[1]-30+k*30); ctx.line_to(mR[0]-150, mR[1]+10+k*30)
            ctx.set_line_width(6); col(ctx, '#ffffff', 0.8); ctx.stroke()
    foreground_fx(ctx, f)
    # speaker tags (world space, follow the head)
    for t0, t1, txt, hd, bc in ((94, 150, 'ПАПА', dh, '#5b8ff0'), (151, N, 'МАМА', mh, '#ff6b8a')):
        if t0 <= f < t1:
            s = max(0.05, ease((f-t0+1)/6, 'b')); a = min(1, (t1-f)/4)
            chip(ctx, txt, min(hd[0], 935), hd[1]-150, 34, bc, True, s, a)
    ctx.restore()
    vignette(ctx)
    chip(ctx, 'НОЧЬ · 01:12', W/2, 225, 38, '#7b84ff')
    if LAND <= f < 86:
        s = max(0.05, ease((f-LAND+1)/6, 'b')); a = min(1, (86-f)/6)
        ctx.push_group(); ctx.translate(700, 1060); ctx.rotate(-0.06); ctx.scale(s, s)
        setfont(ctx, 150); tw = ctx.text_extents('БАМ!').x_advance
        ctx.move_to(-tw/2, 50); ctx.text_path('БАМ!'); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(26); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#f6c21c'); ctx.fill()
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    for page in PAGES: caption(ctx, f, page)

PAGES = [
    (0, 31, [[('МАМА', 0, 0), ('ВЫШВЫРИВАЕТ', 8, 1)], [('ПАПИН', 21, 0)]]),
    (31, 90, [[('ЧЕМОДАН', 31, 1), ('НА', 41, 0)], [('ЛЕСТНИЦУ:', 46, 0)]]),
    (94, 150, [[('«ТЫ', 96, 0), ('СЕРЬЁЗНО?!»', 102, 1)]]),
    (152, N, [[('«УХОДИ.', 154, 1)], [('СЕЙЧАС', 176, 0), ('ЖЕ.»', 190, 0)]]),
]

def main():
    global P_REL
    sway = sway_sim()
    M0 = mom_state(RELEASE); a, b = world_hands(M0, MX, 300, 385); p, an = case_held(M0, a, b); P_REL = (cs(p, MX), an)
    only = [int(x) for x in sys.argv[1:]]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    ff = None
    if not only:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                               '-pix_fmt', 'yuv420p', 'scene2_tmp.mp4'], stdin=subprocess.PIPE)
    for f in (only or range(N)):
        ctx = cairo.Context(surf); render(f, ctx, sway); surf.flush()
        if only: surf.write_to_png(f'test_{f:03d}.png')
        else: ff.stdin.write(bytes(surf.get_data()))
    if ff:
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.replace('scene2_tmp.mp4', 'scene2_video.mp4')

if __name__ == '__main__':
    main()
