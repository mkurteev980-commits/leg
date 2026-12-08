"""Episode scene v3: shots with close-ups, dad walks out, door slam, twist ending."""
import cairo, math, sys, subprocess, os, numpy as np
from scene2 import (W, H, FPS, OUT, SKIN, FLOOR_Y, hx, col, ease, K, blink, rot, ik, path, fill_stroke, poly,
                    ellipse_path, ellipse, rrect, tube, seg_angle, suitcase, sconce, PLANKS, DUST,
                    setfont, cap_word, chip, vignette, MOM_FACE, DAD_FACE)
import scene2

N = 400
MX, DX = 200, 960
CS = 0.9
RELEASE, LAND, SLAM = 41, 58, 336
DOOR = (450, 900, 545)

# ---------------- hands ----------------
def hand(ctx, p, ang, r=26, shape='fist'):
    ctx.save(); ctx.translate(*p); ctx.rotate(ang)
    if shape == 'point':
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for lw, c in ((r*0.62+12, OUT), (r*0.62, SKIN)):
            ctx.move_to(r*0.4, -r*0.25); ctx.line_to(r*1.9, -r*0.3); ctx.set_line_width(lw); col(ctx, c); ctx.stroke()
    if shape == 'open':
        for k, a in enumerate((-0.55, -0.18, 0.18, 0.5)):
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            q = (r*1.45*math.cos(a), r*1.45*math.sin(a))
            for lw, c in ((r*0.5+11, OUT), (r*0.5, SKIN)):
                ctx.move_to(r*0.3, 0); ctx.line_to(*q); ctx.set_line_width(lw); col(ctx, c); ctx.stroke()
        ellipse(ctx, 0, 0, r*1.05, r*0.95, SKIN, 6)
        ctx.restore(); return
    ellipse(ctx, 0, 0, r*1.08, r, SKIN, 6)
    ctx.arc(-r*0.25, -r*0.1, r*0.45, math.pi*0.9, math.pi*1.6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.restore()

# ---------------- face ----------------
def face(ctx, sp, S):
    look, bl, mouth, brow = S['look'], S['blink'], S['mouth'], S['brow']
    pup, squint, lid0 = S.get('pup', 1), S.get('squint', 0), S.get('lid', sp['lid'])
    er, ex0, ey = sp['er'], sp['ex'], sp['ey']
    for sx in (-1, 1):
        ex = sx*ex0
        if sp.get('bags'):
            ctx.save(); ctx.translate(ex, ey + er*0.95); ctx.scale(er*0.95, er*0.42)
            ctx.arc(0, 0, 1, 0, math.pi); ctx.restore(); col(ctx, '#7d5848', 0.33); ctx.fill()
        ctx.save(); ctx.arc(ex, ey, er, 0, 2*math.pi); col(ctx, '#ffffff'); ctx.fill_preserve(); ctx.clip()
        ix, iy = ex + look[0]*er*0.42, ey + look[1]*er*0.3
        ctx.arc(ix, iy, er*0.56*pup, 0, 2*math.pi); col(ctx, sp['iris']); ctx.fill_preserve()
        ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
        ctx.arc(ix, iy, er*0.28*pup, 0, 2*math.pi); col(ctx, '#15121a'); ctx.fill()
        ctx.arc(ix+er*0.18*pup, iy-er*0.2*pup, er*0.13, 0, 2*math.pi); col(ctx, '#ffffff'); ctx.fill()
        lid = lid0 + (1-lid0)*bl
        if lid > 0:
            yl = ey - er + 2*er*lid
            ctx.rectangle(ex-er-4, ey-er-4, 2*er+8, yl-(ey-er)+4); col(ctx, SKIN); ctx.fill()
            ctx.move_to(ex-er, yl); ctx.line_to(ex+er, yl); ctx.set_line_width(6.5); col(ctx, OUT); ctx.stroke()
        if squint > 0 and bl < 0.9:
            yb = ey + er - 2*er*squint
            ctx.rectangle(ex-er-4, yb, 2*er+8, er*2); col(ctx, SKIN); ctx.fill()
            ctx.move_to(ex-er, yb); ctx.curve_to(ex-er*0.3, yb-4, ex+er*0.3, yb-4, ex+er, yb); ctx.set_line_width(4.5); col(ctx, OUT); ctx.stroke()
        ctx.restore()
        ctx.arc(ex, ey, er, 0, 2*math.pi); ctx.set_line_width(5.5); col(ctx, OUT); ctx.stroke()
        if sp.get('lashes'):
            for k in range(2):
                a0 = -0.35 - k*0.45
                px, py = ex + sx*er*math.cos(a0), ey + er*math.sin(a0)
                ctx.move_to(px, py); ctx.line_to(px + sx*11, py - 7 - k*2)
                ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, OUT); ctx.stroke()
        by = ey - er - 12
        ctx.move_to(ex - sx*er*0.95, by + brow*9)
        ctx.curve_to(ex - sx*er*0.3, by - 6 + brow*3, ex + sx*er*0.4, by - 7 - brow*2, ex + sx*er*1.05, by + 2 - brow*4)
        ctx.set_line_width(sp['bw']); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, sp['bc']); ctx.stroke()
    ctx.move_to(-2, ey+er*0.9); ctx.curve_to(-8, ey+er*1.5, -4, ey+er*1.75, 6, ey+er*1.7)
    ctx.set_line_width(3.5); col(ctx, '#b88468'); ctx.stroke()
    blush = S.get('blush', 0.4 if sp.get('blush') else 0)
    if blush:
        for sx in (-1, 1): ellipse(ctx, sx*ex0*1.45, ey+er*1.35, 13, 8, '#e8606a', 0, blush)
    my = sp['my']; k = sp['mk']
    if mouth == 'S':   # smug smirk
        ctx.move_to(-16, my+2); ctx.curve_to(-4, my+6, 10, my+2, 20, my-8)
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, OUT); ctx.stroke()
        ctx.move_to(17, my-11); ctx.line_to(23, my-5); ctx.set_line_width(4); ctx.stroke()
        return
    if mouth == 'F':   # frown
        ctx.move_to(-16, my+5); ctx.curve_to(-6, my-4, 6, my-4, 16, my+5)
        ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); col(ctx, OUT); ctx.stroke(); return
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

def sweat(ctx, x, y, s=1):
    ctx.move_to(x, y-16*s); ctx.curve_to(x+12*s, y, x+10*s, y+12*s, x, y+12*s)
    ctx.curve_to(x-10*s, y+12*s, x-12*s, y, x, y-16*s); fill_stroke(ctx, '#bfe3ff', 4)

def contact_shadow(ctx, x, y, rx, a=0.28):
    ellipse(ctx, x, y, rx, rx*0.13, '#2a1a10', 0, a)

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

def cs(p, cx, scale=CS, base=FLOOR_Y):
    return np.array([cx + (p[0]-cx)*scale, base + (p[1]-base)*scale])

def mom(ctx, S):
    ctx.save(); ctx.translate(MX, FLOOR_Y); ctx.scale(CS, CS); ctx.translate(-MX, -FLOOR_Y)
    contact_shadow(ctx, MX, FLOOR_Y-2, 120)
    hip = np.array([MX, FLOOR_Y - 385 + S['drop']])
    sh, u, n = frame_of(hip, S['lean'], 300)
    sL, sR = sh - n*70, sh + n*70
    eL, hL = ik(sL, S['hL'], 160, 152, 1)
    eR, hR = ik(sR, S['hR'], 160, 152, -1)
    head = sh + u*96; ha = S['lean']*0.55 + S['tilt']; sw = S['sway']
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha))
    ctx.move_to(-66, -30); ctx.curve_to(-72, -100, 72, -100, 66, -30)
    ctx.line_to(74+sw, 165); ctx.line_to(-74+sw, 165); ctx.close_path(); fill_stroke(ctx, '#d9b25e', 6)
    ctx.restore()
    legs(ctx, hip, [(MX-34, FLOOR_Y), (MX+34, FLOOR_Y)], 196, '#2c2b44', '#4a4a6e', '#7d2634', 58, 30)
    tube(ctx, [sL, eL, hL], 42, '#8c2a3e', '#b4566b'); hand(ctx, hL, seg_angle(eL, hL), 26, S.get('handL', 'fist'))
    nb = sh + u*6; nt = sh + u*40
    poly(ctx, [nb - n*15, nb + n*15, nt + n*13, nt - n*13], SKIN, 5)
    hem = n*sw*0.35   # blazer hem lags behind (follow-through)
    bt = [hip - n*76 + hem + u*-4, hip + n*76 + hem + u*-4, sh + n*82, sh - n*82]
    poly(ctx, bt, '#8c2a3e')
    poly(ctx, [hip - n*28 + u*4 + hem*0.6, hip + n*28 + u*4 + hem*0.6, sh + n*30, sh - n*30], '#f3ede6', 5)
    for sx in (-1, 1):
        ctx.move_to(*(sh + n*sx*30)); ctx.line_to(*(sh + n*sx*42 - u*130)); ctx.line_to(*(hip + n*sx*28 + u*4 + hem*0.6))
        ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
        ctx.move_to(*(hip + n*sx*70 + u*20 + hem)); ctx.line_to(*(sh + n*sx*78 - u*20)); ctx.set_line_width(7); col(ctx, '#a8455a', 0.7); ctx.stroke()
    for k in (120, 200):
        p = sh - u*k + n*40; ctx.arc(p[0], p[1], 5, 0, 2*math.pi); fill_stroke(ctx, '#5e1726', 3)
    c0, c1 = sh + n*16 + u*30, sh - n*16 + u*30; pd = sh - u*45
    ctx.move_to(*c0); ctx.curve_to(*(c0 - u*45), *(pd + n*14), *pd); ctx.curve_to(*(pd - n*14), *(c1 - u*45), *c1)
    ctx.set_line_width(3); col(ctx, '#d6a63a'); ctx.stroke()
    ctx.arc(pd[0], pd[1]+8, 8, 0, 2*math.pi); fill_stroke(ctx, '#e0b23a', 3.5)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha))
    ctx.move_to(-52, -30); ctx.curve_to(-54, -82, 54, -82, 52, -30)
    ctx.curve_to(52, 22, 30, 70, 0, 76); ctx.curve_to(-30, 70, -52, 22, -52, -30); fill_stroke(ctx, SKIN, 6)
    face(ctx, MOM_FACE, S)
    for sx in (-1, 1):
        ctx.move_to(sx*2, -66); ctx.curve_to(sx*40, -70, sx*60, -50, sx*62, -10)
        ctx.line_to(sx*66 + sw*0.9, 150); ctx.line_to(sx*48 + sw*0.9, 150)
        ctx.curve_to(sx*48, 40, sx*46, -10, sx*30, -40); ctx.curve_to(sx*20, -52, sx*8, -58, sx*2, -60)
        ctx.close_path(); fill_stroke(ctx, '#d9b25e', 6)
        ctx.move_to(sx*50, -30); ctx.line_to(sx*56 + sw*0.5, 120); ctx.set_line_width(3); col(ctx, '#b38c3e'); ctx.stroke()
        ctx.move_to(sx*22, -58); ctx.curve_to(sx*40, -62, sx*50, -48, sx*52, -30); ctx.set_line_width(5); col(ctx, '#f2d98f'); ctx.stroke()
        ctx.arc(sx*50, 22, 7, 0, 2*math.pi); fill_stroke(ctx, '#e0b23a', 4)
    ctx.restore()
    if S['case'] is not None: suitcase(ctx, *S['case'])
    tube(ctx, [sR, eR, hR], 42, '#8c2a3e', '#b4566b'); hand(ctx, hR, seg_angle(eR, hR), 26, S.get('handR', 'fist'))
    ctx.restore()
    return cs(head, MX)

def dad(ctx, S):
    x, sc, yo = S['x'], S['scale'], S['yoff']
    base = FLOOR_Y + yo
    ctx.save(); ctx.translate(x, base); ctx.scale(CS*sc, CS*sc); ctx.translate(-x, -FLOOR_Y)
    contact_shadow(ctx, x, FLOOR_Y-2, 140)
    hip = np.array([x, FLOOR_Y - 392 + S['drop']])
    sh, u, n = frame_of(hip, S['lean'], 330)
    shr = S.get('shrug', 0)
    sL, sR = sh - n*90 + u*shr*12, sh + n*90 + u*shr*12
    eL, hL = ik(sL, S['hL'], 172, 165, 1)
    eR, hR = ik(sR, S['hR'], 172, 165, -1)
    legs(ctx, hip, S['feet'], 200, '#2c3346', '#46506b', '#4a3122', 66, 36)
    tube(ctx, [sL, eL, hL], 52, '#3e6e9e', '#6b98c8'); hand(ctx, hL, seg_angle(eL, hL), 29, S.get('handL', 'fist'))
    hem = n*S['sway']*0.3
    bt = [hip - n*92 + hem, hip + n*92 + hem, sh + n*98, sh - n*98]
    poly(ctx, bt, '#3e6e9e')
    path(ctx, [hip - n*92 + hem, hip + n*92 + hem, hip + n*92 + u*26 + hem, hip - n*92 + u*26 + hem]); col(ctx, '#355f8a'); ctx.fill()
    ctx.move_to(*(hip - n*90 + u*26 + hem)); ctx.line_to(*(hip + n*90 + u*26 + hem)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    for cx in (-40, 40):
        for k in range(5):
            c = sh - u*(80 + k*48) + n*cx
            ctx.move_to(*(c - n*12 + u*8)); ctx.line_to(*c); ctx.line_to(*(c + n*12 + u*8))
            ctx.set_line_width(4); col(ctx, '#2b5580'); ctx.stroke()
    for sx in (-1, 1):
        ctx.move_to(*(hip + n*sx*84 + u*40 + hem)); ctx.line_to(*(sh + n*sx*90 - u*30)); ctx.set_line_width(8); col(ctx, '#5f8fc0', 0.55); ctx.stroke()
    poly(ctx, [sh - n*42 + u*(2+shr*10), sh + n*42 + u*(2+shr*10), sh + n*36 + u*34, sh - n*36 + u*34], '#3a679a', 5)
    head = sh + u*(104 - shr*26); ha = S['lean']*0.5 + S['tilt']
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(ha))
    for sx in (-1, 1): ellipse(ctx, sx*60, 4, 11, 17, SKIN, 5)
    ctx.move_to(-60, -34); ctx.curve_to(-62, -88, 62, -88, 60, -34)
    ctx.curve_to(60, 30, 40, 76, 0, 82); ctx.curve_to(-40, 76, -60, 30, -60, -34); fill_stroke(ctx, SKIN, 6)
    face(ctx, DAD_FACE, S)
    ctx.move_to(-62, -22); ctx.curve_to(-70, -98, 70, -98, 62, -22)
    ctx.curve_to(56, -46, 30, -52, 0, -50); ctx.curve_to(-30, -50, -52, -44, -62, -22); fill_stroke(ctx, '#7a4a2a', 6)
    ctx.move_to(-30, -66); ctx.curve_to(-10, -76, 20, -76, 38, -68); ctx.set_line_width(6); col(ctx, '#9c6842'); ctx.stroke()
    if S.get('sweat', 0) > 0: sweat(ctx, 50, -40 + S['sweat']*30, 1.1)
    ctx.restore()
    tube(ctx, [sR, eR, hR], 52, '#3e6e9e', '#6b98c8'); hand(ctx, hR, seg_angle(eR, hR), 29, S.get('handR', 'fist'))
    ctx.restore()
    return np.array([x + (head[0]-x)*CS*sc, base + (head[1]-FLOOR_Y)*CS*sc])

# ---------------- background (split so dad can walk *through* the doorway) ----------------
def bg_back(ctx, f, par):
    ctx.save(); ctx.translate(*par)
    col(ctx, '#e6dfcf'); ctx.rectangle(-400, -300, W+800, 560); ctx.fill()
    col(ctx, '#ead9b3'); ctx.rectangle(-400, 262, W+800, FLOOR_Y-262); ctx.fill()
    col(ctx, '#d5c194')
    for row, yy in enumerate(range(330, FLOOR_Y, 150)):
        for xx in range(-390, W+400, 130): sconce(ctx, xx + (65 if row % 2 else 0), yy)
    col(ctx, '#f2ece0'); ctx.rectangle(-400, 244, W+800, 22); ctx.fill()
    for yy in (244, 266):
        ctx.move_to(-400, yy); ctx.line_to(W+400, yy); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.restore()
    dx0, dx1, dy0 = DOOR
    g = cairo.LinearGradient(0, dy0, 0, 1150); g.add_color_stop_rgb(0, *hx('#466657')); g.add_color_stop_rgb(1, *hx('#3a574b'))
    ctx.rectangle(dx0, dy0, dx1-dx0, 1150-dy0); ctx.set_source(g); ctx.fill()
    col(ctx, '#a6aaa6'); ctx.rectangle(dx0, 1150, dx1-dx0, FLOOR_Y-1150); ctx.fill()
    ctx.move_to(dx0, 1150); ctx.line_to(dx1, 1150); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for k in range(5):
        yy = 1420 + k*34; ctx.move_to(dx0, yy); ctx.line_to(dx1, yy); ctx.set_line_width(4); col(ctx, '#868a87'); ctx.stroke()
    for x, y, r, ph in DUST:
        if dx0 < x < dx1 and y < 1150:
            ctx.arc(x + math.sin(f*0.02+ph)*8, y + math.sin(f*0.03+ph)*12, r*0.8, 0, 2*math.pi); col(ctx, '#ffffff', 0.25); ctx.fill()

def railing(ctx):
    dx0, dx1, _ = DOOR
    for k in range(7):
        xx = dx0+35+k*64
        ctx.move_to(xx, 1395 - (xx-dx0)*0.62); ctx.line_to(xx, 1420); ctx.set_line_width(7); col(ctx, '#222226'); ctx.stroke()
    ctx.move_to(dx0, 1395); ctx.line_to(dx1, 1395 - (dx1-dx0)*0.62)
    ctx.set_line_width(16); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(9); col(ctx, '#6e4426'); ctx.stroke()

def door_leaf(ctx, t):
    """t=0 open (swung into room), t=1 closed in the frame."""
    hinge_t, hinge_b = np.array([450, 548]), np.array([450, FLOOR_Y-4])
    et = np.array([300, 500])*(1-t) + np.array([900, 548])*t
    eb = np.array([300, FLOOR_Y+34])*(1-t) + np.array([900, FLOOR_Y-4])*t
    def Pt(uu, vv):
        top = et*(1-uu) + hinge_t*uu; bot = eb*(1-uu) + hinge_b*uu
        return top*(1-vv) + bot*vv
    shade = '#7b4b30' if t < 0.5 else '#83522f'
    poly(ctx, [hinge_t, et, eb, hinge_b], shade)
    for v0, v1 in ((0.08, 0.45), (0.52, 0.9)):
        poly(ctx, [Pt(0.15, v0), Pt(0.85, v0), Pt(0.85, v1), Pt(0.15, v1)], '#8a5838', 5)
    k = Pt(0.08, 0.55); ellipse(ctx, k[0], k[1], 8, 10, '#d8b36a', 4)

def bg_front(ctx, f, lamp_ang, door_t):
    dx0, dx1, dy0 = DOOR
    ctx.rectangle(dx0-14, dy0-14, dx1-dx0+28, FLOOR_Y-dy0); ctx.set_line_width(28); col(ctx, '#efe8da'); ctx.stroke()
    ctx.rectangle(dx0-28, dy0-28, dx1-dx0+56, FLOOR_Y-dy0+20); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    ctx.rectangle(dx0, dy0, dx1-dx0, FLOOR_Y-dy0+40); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for cx0, cx1, c in ((-40, 70, '#6a5aa8'), (40, 150, '#3f4352'), (130, 250, '#c9954a')):
        ctx.move_to(cx0+20, 640); ctx.line_to(cx1-20, 640); ctx.line_to(cx1+8, 1240); ctx.line_to(cx0-8, 1240); ctx.close_path(); fill_stroke(ctx, c, 6)
        ctx.move_to((cx0+cx1)/2, 660); ctx.line_to((cx0+cx1)/2, 1230); ctx.set_line_width(4); col(ctx, OUT, 0.5); ctx.stroke()
    ctx.rectangle(-60, 612, 360, 26); fill_stroke(ctx, '#7a4c2c', 6)
    ellipse(ctx, 60, 588, 62, 30, '#d65446', 6); ellipse(ctx, 60, 548, 18, 18, '#f1ece4', 5)
    rrect(ctx, 165, 568, 110, 44, 16); fill_stroke(ctx, '#3a3d48', 6)
    ctx.rectangle(-60, 1330, 360, 22); fill_stroke(ctx, '#7a4c2c', 6)
    for sx0, c in ((-10, '#e9e6e0'), (90, '#7d5a8a'), (190, '#3b3b44')): ellipse(ctx, sx0+30, 1312, 42, 18, c, 5)
    poly(ctx, [(1040, 640), (1140, 640), (1140, FLOOR_Y), (1040, FLOOR_Y)], '#7a4a2c')
    poly(ctx, [(1020, 612), (1140, 612), (1140, 642), (1020, 642)], '#5e3820')
    col(ctx, '#f1ebdf'); ctx.rectangle(-400, FLOOR_Y-30, W+800, 30); ctx.fill_preserve(); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for x, y, L, c in PLANKS:
        ctx.rectangle(x, y, L, 48); col(ctx, c); ctx.fill_preserve(); ctx.set_line_width(2.5); col(ctx, '#7c4c2a'); ctx.stroke()
    door_leaf(ctx, door_t)
    poly(ctx, [(520, FLOOR_Y+14), (860, FLOOR_Y+14), (890, FLOOR_Y+78), (495, FLOOR_Y+78)], '#a24e5c', 5)
    setfont(ctx, 34); t = 'WELCOME'; tw = ctx.text_extents(t).x_advance
    ctx.move_to(692-tw/2, FLOOR_Y+60); col(ctx, '#e5b3ba', 0.8); ctx.show_text(t)
    ctx.save(); ctx.translate(550, 266); ctx.rotate(math.radians(lamp_ang))
    ctx.move_to(0, 0); ctx.line_to(0, 140); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 0, 236, 30, 12, '#fff3cc', 4)
    ctx.move_to(-48, 140); ctx.curve_to(-60, 160, -80, 200, -88, 228); ctx.line_to(88, 228); ctx.curve_to(80, 200, 60, 160, 48, 140); ctx.close_path()
    fill_stroke(ctx, '#f2e2b4', 6)
    for k in range(-3, 4):
        ctx.move_to(k*14, 146); ctx.line_to(k*24, 226); ctx.set_line_width(2.5); col(ctx, '#cbb98a'); ctx.stroke()
    ctx.restore()
    light = 0.14*(1-door_t)
    if light > 0.01:
        ctx.move_to(500, FLOOR_Y); ctx.line_to(860, FLOOR_Y); ctx.line_to(1000, H+300); ctx.line_to(360, H+300); ctx.close_path()
        col(ctx, '#fff0c8', light); ctx.fill()

# ---------------- animation ----------------
def mom_state(f):
    lean = float(K(f, [(0, 0), (28, -12), (35, -14), (40, 15, 'i'), (45, 20, 'o'), (58, 3), (68, 6), (80, 4),
                       (148, 4), (156, 9, 'o'), (175, 6), (200, 8), (212, 3), (330, 3), (338, -4, 'o'), (346, 2), (400, 2)]))
    drop = float(K(f, [(0, 4), (28, 26), (35, 30), (40, -8, 'i'), (46, 6, 'o'), (58, 16), (72, 6), (148, 6),
                       (155, 18, 'o'), (166, 8), (206, 8), (214, 2), (336, 2), (339, -6, 'o'), (346, 4), (360, 10), (400, 10)]))
    tilt = float(K(f, [(0, 0), (30, -4), (44, 6), (60, 0), (150, 0), (158, 8), (190, 6), (206, 9), (220, 4),
                       (330, 4), (360, 9), (400, 12, 'l')]))
    oL = K(f, [(0, (-50, 140)), (12, (-60, 60)), (28, (-55, -215), 'o'), (35, (-58, -225)), (39, (10, -210), 'i'),
               (42, (110, -110), 'l'), (48, (150, 120), 'o'), (60, (-90, 290)), (72, (-95, 285)),
               (148, (-95, 285)), (156, (-120, 215), 'o'), (400, (-120, 215))])
    oR = K(f, [(0, (50, 140)), (12, (60, 60)), (28, (55, -220), 'o'), (35, (58, -230)), (39, (120, -200), 'i'),
               (42, (230, -70), 'l'), (48, (235, 110), 'o'), (60, (92, 290)), (72, (95, 285)),
               (146, (95, 285)), (151, (150, 80), 'i'), (156, (300, -40), 'b'), (204, (295, -30)),
               (210, (200, 120), 'i'), (216, (120, 215), 'o'), (400, (120, 215))])
    # where she looks: at dad, then follows him out, then at the camera for the twist
    look = K(f, [(0, (0.8, 0)), (26, (0.3, -0.8)), (40, (0.9, -0.3)), (58, (1, 0.3)), (70, (1, 0)), (210, (1, 0)),
                 (262, (1, -0.1)), (300, (1, -0.3)), (336, (0.9, -0.2)), (352, (0.1, 0.1)), (400, (0, 0.1))])
    mouth = 'X'
    for t, m in [(0, 'X'), (5, 'E'), (13, 'X'), (30, 'E'), (38, 'A'), (50, 'E'), (56, 'X'),
                 (154, 'O'), (158, 'A'), (161, 'O'), (165, 'M'), (168, 'E'), (172, 'X'),
                 (176, 'E'), (179, 'E'), (183, 'M'), (186, 'A'), (190, 'E'), (193, 'E'), (198, 'X'),
                 (210, 'F'), (352, 'X'), (362, 'S')]:
        if f >= t: mouth = m
    angry = float(K(f, [(0, 0.45), (150, 0.45), (158, 0.85), (206, 0.85), (220, 0.5), (352, 0.4), (400, 0.4)]))
    squint = float(K(f, [(0, 0), (150, 0), (158, 0.32), (204, 0.32), (214, 0), (356, 0), (366, 0.25), (400, 0.25)]))
    lid = float(K(f, [(0, 0.22), (356, 0.22), (366, 0.42), (400, 0.42)]))
    brow = float(K(f, [(0, 0.9), (150, 0.9), (158, 1.3), (206, 1.2), (220, 0.8), (356, 0.8), (366, 0.2), (400, 0.2)]))
    return dict(lean=lean, drop=drop, tilt=tilt, oL=oL, oR=oR, look=look, mouth=mouth, brow=brow,
                blush=angry, squint=squint, lid=lid, blink=blink(f, [12, 104, 222, 290, 337, 380]),
                handR='point' if 154 <= f < 208 else 'fist', handL='fist')

STEPS = [(214, 226, 0, 918, 788), (226, 238, 1, 1002, 872), (238, 250, 0, 788, 658), (250, 262, 1, 872, 742),
         (262, 272, 0, 658, 672), (272, 282, 1, 742, 728),
         (282, 294, 0, 672, 802), (294, 306, 1, 728, 858), (306, 318, 0, 802, 932), (318, 330, 1, 858, 988)]

def walk(f):
    feet = [918.0, 1002.0]; lift = [0.0, 0.0]; bob = 0
    for s, e, i, a, b in STEPS:
        if f >= e: feet[i] = b
        elif f >= s:
            t = (f-s)/(e-s); feet[i] = a + (b-a)*ease(t, 'io'); lift[i] = 22*math.sin(math.pi*t)
            bob = 9 - 16*math.sin(math.pi*t)
    x = float(K(f, [(0, DX), (214, DX), (262, 700, 'l'), (282, 700), (330, 960, 'l')]))
    sc = float(K(f, [(0, 1), (262, 1), (282, 0.85), (330, 0.8)]))
    yo = float(K(f, [(0, 0), (262, 0), (282, -40), (330, -150, 'l')]))
    return x, [(feet[0], FLOOR_Y - lift[0]), (feet[1], FLOOR_Y - lift[1])], bob, sc, yo

def dad_state(f):
    lean = float(K(f, [(0, 0), (56, 0), (59, -9, 'o'), (64, -12), (78, -5), (92, -3), (100, 7), (118, 9),
                       (140, 6), (150, 0), (160, -4, 'o'), (200, -3), (210, -6), (216, -9, 'o'), (262, -7),
                       (282, 4), (330, 6)]))
    drop = float(K(f, [(0, 0), (57, 0), (59, -14, 'o'), (64, 18), (78, 10), (92, 4), (100, 14), (140, 10),
                       (152, 4), (206, 4), (213, 14), (330, 10)]))
    tilt = float(K(f, [(0, 0), (58, 0), (62, -5), (80, -3), (98, 4), (114, -6), (128, 5), (145, 0),
                       (160, -5), (205, -6), (214, -10), (330, -8)]))
    shrug = float(K(f, [(0, 0), (58, 0), (61, 1.1, 'o'), (70, 1.0), (88, 0.3), (96, 0), (150, 0), (165, 0.6), (206, 0.5),
                        (214, 0.8), (330, 0.7)]))
    # new shock pose: hands snap to the chest, shoulders up, head sinks in
    oL = K(f, [(0, (-112, 325)), (57, (-112, 325)), (59, (-90, 200), 'o'), (63, (-40, 115), 'b'), (80, (-45, 125)),
               (92, (-110, 230)), (100, (-200, 190)), (114, (-225, 120), 'o'), (122, (-205, 170)), (145, (-200, 180)),
               (160, (-115, 320)), (206, (-110, 325)), (330, (-110, 325))])
    oR = K(f, [(0, (112, 325)), (57, (112, 325)), (59, (90, 190), 'o'), (63, (30, 105), 'b'), (80, (35, 115)),
               (92, (115, 230)), (100, (200, 180)), (114, (230, 110), 'o'), (122, (205, 165)), (145, (200, 175)),
               (160, (115, 320)), (206, (112, 325)), (330, (112, 325))])
    mouth = 'X'
    for t, m in [(0, 'X'), (59, 'O'), (90, 'X'),
                 (96, 'M'), (99, 'E'), (103, 'E'), (106, 'E'), (110, 'M'), (113, 'O'), (119, 'E'),
                 (123, 'M'), (126, 'O'), (134, 'X'), (162, 'F')]:
        if f >= t: mouth = m
    brow = float(K(f, [(0, -0.4), (57, -0.4), (60, -1.4, 'o'), (90, -0.9), (110, -1.1), (150, -0.7), (165, -1.3), (330, -1.3)]))
    pup = float(K(f, [(0, 1), (58, 1), (60, 0.55, 'o'), (84, 0.6), (96, 1), (400, 1)]))
    sw_ = float(K(f, [(0, 0), (60, 0), (64, 1, 'o'), (84, 1), (92, 0)]))
    x, feet, bob, sc, yo = walk(f)
    # open palms while he argues
    hs = 'open' if 100 <= f < 150 else 'fist'
    look = None
    return dict(lean=lean, drop=drop + bob, tilt=tilt, oL=oL, oR=oR, mouth=mouth, brow=brow, pup=pup, sweat=sw_,
                shrug=shrug, blink=blink(f, [22, 88, 163, 230, 300]), x=x, feet=feet, scale=sc, yoff=yo,
                handL=hs, handR=hs)

def world_hands(S, hipx, L, base):
    hip = np.array([hipx, FLOOR_Y - base + S['drop']])
    sh = hip + rot((0, -1), S['lean'])*L
    return sh + rot(S['oL'], S['lean']), sh + rot(S['oR'], S['lean'])

def case_held(S, hL, hR):
    return (hL + hR)/2 + rot((0, -58), S['lean']), S['lean']

P_LAND = np.array([660, 1480]); P_REL = None
def case_at(f, held_pos, held_ang):
    if f <= RELEASE: return (held_pos[0], held_pos[1], held_ang, 1, 1, 1)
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

def spring(vals, k=0.12, damp=0.82, gain=0.9, lim=40):
    out = []; pos = vel = 0; prev = None
    for v in vals:
        acc = 0 if prev is None else v - prev; prev = v
        vel = vel*damp - acc*gain - pos*k; pos = max(-lim, min(lim, pos + vel)); out.append(pos)
    return out

def debris(f):
    items = [((-8, -15), '#c8343a', 46, 16), ((5, -18), '#f2f2f2', 38, 15), ((11, -11), '#25252c', 44, 16)]
    res = []; d = f - LAND
    if d < 0: return res
    for (vx, vy), c, w, h in items:
        y0 = P_LAND[1]-40; floor = 1500; t = d; y = y0 + vy*t + t*t
        if y > floor: t = (-vy + math.sqrt(vy*vy + 4*(floor-y0)))/2; y = floor
        res.append((P_LAND[0] + vx*t, y, vx*t*4, c, w, h))
    return res

# shots: (start, end, (z0, c0), (z1, c1))
SHOTS = [
    (0, 58, (1.0, (540, 980)), (1.03, (540, 980))),
    (58, 86, (2.25, (930, 880)), (2.4, (930, 870))),          # CU dad: shock
    (86, 148, (1.5, (905, 1010)), (1.6, (915, 990))),         # medium dad: "ты серьёзно?!"
    (148, 208, (1.9, (320, 950)), (2.05, (320, 930))),        # CU mom: "уходи"
    (208, 334, (1.0, (540, 980)), (1.02, (600, 980))),        # wide: he walks out
    (334, 356, (1.0, (560, 980)), (1.0, (560, 980))),         # slam
    (356, 400, (2.25, (215, 920)), (2.45, (215, 905))),       # CU mom: twist
]
def camera(f):
    for s, e, (z0, c0), (z1, c1) in SHOTS:
        if s <= f < e:
            t = ease((f-s)/(e-s), 'io'); return z0 + (z1-z0)*t, np.array(c0) + (np.array(c1)-np.array(c0))*t, s
    return SHOTS[-1][3][0], np.array(SHOTS[-1][3][1]), SHOTS[-1][0]

PAGES = [
    (0, 31, [[('МАМА', 0, 0), ('ВЫШВЫРИВАЕТ', 8, 1)], [('ПАПИН', 21, 0)]]),
    (31, 90, [[('ЧЕМОДАН', 31, 1), ('НА', 41, 0)], [('ЛЕСТНИЦУ:', 46, 0)]]),
    (94, 146, [[('«ТЫ', 96, 0), ('СЕРЬЁЗНО?!»', 102, 1)]]),
    (150, 206, [[('«УХОДИ.', 154, 1)], [('СЕЙЧАС', 176, 0), ('ЖЕ.»', 190, 0)]]),
    (214, 330, [[('ПАПА', 216, 0), ('МОЛЧА', 230, 0)], [('УХОДИТ.', 246, 1)]]),
    (360, 400, [[('А', 362, 0), ('МАМА', 366, 0)], [('УЛЫБАЕТСЯ.', 374, 1)]]),
]

def caption(ctx, f, page, y0=1530, size=86):
    t0, t1, lines = page
    if not (t0 <= f < t1): return
    a = min(1, (f-t0+1)/3 if t0 > 0 else 1, (t1-f)/3 if t1 < N else 1)
    ctx.push_group()
    for li, line in enumerate(lines):
        setfont(ctx, size); sp = ctx.text_extents('  ').x_advance*0.75
        wid = [ctx.text_extents(w).x_advance for w, _, _ in line]
        x = W/2 - (sum(wid) + sp*(len(line)-1))/2
        for (w, ts, key), ww in zip(line, wid):
            c = '#8e8e9e' if f < ts else ('#ff2a2a' if key else '#ffffff')
            sc = 1 + 0.1*max(0, 1-(f-ts)/4) if f >= ts else 1
            ctx.save(); ctx.translate(x + ww/2, y0 + li*size*1.06); ctx.scale(sc, sc)
            cap_word(ctx, w, -ww/2, 0, size, c); ctx.restore(); x += ww + sp
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def big_word(ctx, f, t0, t1, txt, x, y, rotz, size=150):
    if not (t0 <= f < t1): return
    s = max(0.05, ease((f-t0+1)/6, 'b')); a = min(1, (t1-f)/6)
    ctx.push_group(); ctx.translate(x, y); ctx.rotate(rotz); ctx.scale(s, s)
    setfont(ctx, size); tw = ctx.text_extents(txt).x_advance
    ctx.move_to(-tw/2, size*0.33); ctx.text_path(txt); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(26); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#f6c21c'); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

def render(f, ctx, msway, dsway):
    M = mom_state(f); D = dad_state(f); M['sway'] = msway[f]; D['sway'] = dsway[f]
    mL, mR = world_hands(M, MX, 300, 385); M['hL'], M['hR'] = mL, mR
    dL, dR = world_hands(D, D['x'], 330, 392); D['hL'], D['hR'] = dL, dR
    hp, ha = case_held(M, mL, mR); C = case_at(f, hp, ha)
    M['case'] = C if f <= RELEASE else None
    if 36 <= f <= LAND + 4:
        cp = cs(C[:2], MX) if f <= RELEASE else np.array(C[:2])
        d = cp - np.array([DX, 800]); D['look'] = d/np.linalg.norm(d)
    else:
        D['look'] = K(f, [(0, (-1, 0.1)), (62, (-0.2, 0.4)), (84, (-0.4, 0.3)), (96, (-0.9, 0.2)), (206, (-1, 0.15)),
                          (214, (-1, 0.2)), (262, (-0.6, 0)), (282, (0.8, -0.2)), (330, (1, -0.2))])
    door_t = float(K(f, [(0, 0), (SLAM-8, 0), (SLAM, 1, 'i'), (SLAM+3, 0.94, 'o'), (SLAM+7, 1, 'io')]))
    z, c, shot0 = camera(f)
    shake = np.zeros(2)
    for t0, amp in ((LAND, 22), (SLAM, 26)):
        d = f - t0
        if 0 <= d < 16: shake += amp*math.exp(-d/3.5)*np.array([math.sin(d*2.7), math.cos(d*3.3)])
    ctx.save()
    ctx.translate(W/2 + shake[0], H/2 + shake[1]); ctx.scale(z, z); ctx.translate(-c[0], -c[1])
    par = (np.array(c) - np.array([540, 980]))*0.08          # wall sits a bit "further" than the doorway
    lamp = 0
    for t0, amp in ((LAND, 7), (SLAM, 9)):
        d = f - t0
        if d >= 0: lamp += amp*math.exp(-d/18)*math.sin(d*0.35)
    bg_back(ctx, f, par)
    inside = 262 <= f < 332
    case_back = f > RELEASE and C[0] > 470
    if case_back:
        for x, y, ang, cc, w, h in debris(f):
            ctx.save(); ctx.translate(x, y); ctx.rotate(math.radians(ang)); rrect(ctx, -w/2, -h/2, w, h, 6); fill_stroke(ctx, cc, 5); ctx.restore()
        if f >= LAND: contact_shadow(ctx, P_LAND[0], P_LAND[1]+62, 90, 0.3)
        suitcase(ctx, C[0], C[1], C[2], C[3], C[4], C[5])
    if inside:
        ctx.save(); ctx.rectangle(DOOR[0], DOOR[2], DOOR[1]-DOOR[0], FLOOR_Y-30-DOOR[2]); ctx.clip()
        dh = dad(ctx, D); ctx.restore()
    if not (262 <= f < 332): dh = np.array([DX, 700])
    railing(ctx)
    bg_front(ctx, f, lamp, door_t)
    if f > RELEASE and not case_back:
        for k in (3, 2, 1):
            pc = case_at(f - k*0.5, hp, ha); ctx.push_group(); suitcase(ctx, pc[0], pc[1], pc[2], sc=pc[5])
            ctx.pop_group_to_source(); ctx.paint_with_alpha(0.12*k)
        suitcase(ctx, C[0], C[1], C[2], C[3], C[4], C[5])
    if not inside and f < 262: dh = dad(ctx, D)
    mh = mom(ctx, M)
    if RELEASE-2 <= f <= RELEASE+3:
        for k in range(3):
            q = cs(mR, MX); ctx.move_to(q[0]-50, q[1]-30+k*28); ctx.line_to(q[0]-140, q[1]+10+k*28)
            ctx.set_line_width(6); col(ctx, '#ffffff', 0.8); ctx.stroke()
    for x, y, r, ph in DUST:
        ctx.arc(x + math.sin(f*0.02+ph)*10, y + math.sin(f*0.025+ph*1.3)*14, r, 0, 2*math.pi); col(ctx, '#ffffff', 0.2); ctx.fill()
    for t0, t1, txt, hd, bc in ((94, 146, 'ПАПА', dh, '#5b8ff0'), (150, 206, 'МАМА', mh, '#ff6b8a')):
        if t0 <= f < t1:
            s = max(0.05, ease((f-t0+1)/6, 'b')); a = min(1, (t1-f)/4)
            chip(ctx, txt, min(hd[0], 935), hd[1]-150, 30, bc, True, s, a)
    ctx.restore()
    vignette(ctx)
    if shot0 in (0, 208, 334): chip(ctx, 'НОЧЬ · 01:12', W/2, 225, 38, '#7b84ff')
    big_word(ctx, f, LAND, 84, 'БАМ!', 330, 560, -0.1)
    big_word(ctx, f, SLAM, SLAM+22, 'БАХ!', 670, 1000, 0.08, 170)
    for page in PAGES: caption(ctx, f, page)

def main():
    global P_REL
    msway = spring([MX + math.sin(math.radians(mom_state(f)['lean']))*400 for f in range(N)])
    dsway = spring([dad_state(f)['x'] + math.sin(math.radians(dad_state(f)['lean']))*400 for f in range(N)], lim=30)
    M0 = mom_state(RELEASE); a, b = world_hands(M0, MX, 300, 385); p, an = case_held(M0, a, b); P_REL = (cs(p, MX), an)
    only = [int(x) for x in sys.argv[1:]]
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ff = None
    if not only:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}',
                               '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
                               '-pix_fmt', 'yuv420p', 'scene3_tmp.mp4'], stdin=subprocess.PIPE)
    for f in (only or range(N)):
        ctx = cairo.Context(surf); render(f, ctx, msway, dsway); surf.flush()
        if only: surf.write_to_png(f'test_{f:03d}.png')
        else: ff.stdin.write(bytes(surf.get_data()))
    if ff:
        ff.stdin.close(); ff.wait()
        if ff.returncode == 0: os.replace('scene3_tmp.mp4', 'scene3_video.mp4')

if __name__ == '__main__':
    main()
