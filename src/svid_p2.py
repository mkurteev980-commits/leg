"""«Свидетель» — characters in the user's reference style (port of P2/head3 from «Один дома» v3):
head ~1/7, long body, long tube arms with a light stripe, big mitten hands, round eyes with iris + glint,
thick dark outline, slippers/shoes as rounded blocks."""
import cairo, math, random
import numpy as np

OL = '#1E1A24'; OLW = 7

def hexc(c):
    c = c.lstrip('#'); return [int(c[i:i+2], 16) for i in (0, 2, 4)]
def rgb(ctx, c, a=1.0):
    if isinstance(c, tuple): ctx.set_source_rgba(c[0]/255, c[1]/255, c[2]/255, a)
    else: r, g, b = hexc(c); ctx.set_source_rgba(r/255, g/255, b/255, a)
def sh(c, k): return tuple(max(0, min(255, round(v*k))) for v in (hexc(c) if isinstance(c, str) else c))
def lt(c, k): return tuple(round(v + (255 - v)*k) for v in (hexc(c) if isinstance(c, str) else c))
def _rnd(i): return (math.sin(i*12.9898 + 78.233)*43758.5453) % 1

def ell(ctx, x, y, rx, ry, r=0):
    ctx.new_path(); ctx.save(); ctx.translate(x, y); ctx.rotate(r); ctx.scale(max(abs(rx), 1e-3), max(abs(ry), 1e-3)); ctx.arc(0, 0, 1, 0, 2*math.pi); ctx.restore()
def rr(ctx, x, y, w, h, r):
    if not isinstance(r, (list, tuple)): r = [r]*4
    r = [min(q, abs(w)/2, abs(h)/2) for q in r]
    ctx.new_path(); ctx.move_to(x + r[0], y)
    ctx.line_to(x + w - r[1], y); ctx.arc(x + w - r[1], y + r[1], r[1], -math.pi/2, 0)
    ctx.line_to(x + w, y + h - r[2]); ctx.arc(x + w - r[2], y + h - r[2], r[2], 0, math.pi/2)
    ctx.line_to(x + r[3], y + h); ctx.arc(x + r[3], y + h - r[3], r[3], math.pi/2, math.pi)
    ctx.line_to(x, y + r[0]); ctx.arc(x + r[0], y + r[0], r[0], math.pi, 1.5*math.pi); ctx.close_path()
def poly(ctx, p):
    ctx.new_path(); ctx.move_to(*p[0])
    for q in p[1:]: ctx.line_to(*q)
    ctx.close_path()
def F(ctx, c, w=None, a=1.0):
    rgb(ctx, c, a); ctx.fill_preserve(); ctx.set_line_width(OLW if w is None else w); rgb(ctx, OL); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
def L(ctx, p, w, c, a=1.0):
    ctx.new_path(); ctx.move_to(*p[0])
    for q in p[1:]: ctx.line_to(*q)
    ctx.set_line_width(w); rgb(ctx, c, a); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()

def ik(sx, sy, tx, ty, l1, l2, bend):
    dx, dy = tx - sx, ty - sy; d = math.hypot(dx, dy); m = (l1 + l2)*0.995
    if d > m: dx *= m/d; dy *= m/d; d = m
    d = max(d, 1); a = math.atan2(dy, dx); c = max(-1, min(1, (l1*l1 + d*d - l2*l2)/(2*l1*d))); b = math.acos(c)*bend
    return (sx + math.cos(a + b)*l1, sy + math.sin(a + b)*l1), (sx + dx, sy + dy)

def hose(ctx, a, e, b, w, col):
    c = (2*e[0] - (a[0] + b[0])/2, 2*e[1] - (a[1] + b[1])/2)
    def p():
        ctx.new_path(); ctx.move_to(*a); ctx.curve_to(a[0] + (c[0] - a[0])*2/3, a[1] + (c[1] - a[1])*2/3, b[0] + (c[0] - b[0])*2/3, b[1] + (c[1] - b[1])*2/3, *b)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    p(); ctx.set_line_width(w + OLW*2); rgb(ctx, OL); ctx.stroke()
    p(); ctx.set_line_width(w); rgb(ctx, col); ctx.stroke()
    L(ctx, [(a[0] - w*0.2, a[1] + w*0.3), ((b[0] + c[0])/2 - w*0.2, (b[1] + c[1])/2)], w*0.22, lt(col, 0.5), 0.35)
    return c

def limb(ctx, a, e, b, w, col):
    L(ctx, [a, e, b], w + OLW*2, OL); L(ctx, [a, e, b], w, col)
    L(ctx, [(a[0] - w*0.2, a[1]), (e[0] - w*0.2, e[1])], w*0.22, lt(col, 0.5), 0.35)
    L(ctx, [(e[0] - w*0.2, e[1]), (b[0] - w*0.2 + (e[0] - b[0])*0.25, b[1] + (e[1] - b[1])*0.25)], w*0.22, lt(col, 0.5), 0.35)
    return e

def finger(ctx, x0, y0, x1, y1, w, skin):
    L(ctx, [(x0, y0), (x1, y1)], w + 10, OL); L(ctx, [(x0, y0), (x1, y1)], w, skin)

def hand4(ctx, x, y, h, a, skin, mode='open', t=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); s = h*0.27
    if mode == 'fist':
        rr(ctx, -s, -s*0.7, s*2, s*1.7, s*0.7); F(ctx, skin)
        ctx.new_path(); ctx.arc(-s*0.35, s*0.45, s*0.32, math.pi*0.9, math.pi*2.0); ctx.set_line_width(3.5); rgb(ctx, (80, 40, 40), 0.7); ctx.stroke()   # curl (thumb)
        for k in (0.2, 0.6): ctx.new_path(); ctx.arc(k*s, s*0.62, s*0.2, math.pi, 0); ctx.set_line_width(3); rgb(ctx, (80, 40, 40), 0.55); ctx.stroke()
    elif mode == 'point':
        finger(ctx, -s*0.2, s*0.6, -s*0.2, s*2.1, s*0.5, skin); rr(ctx, -s, -s*0.7, s*2, s*1.6, s*0.7); F(ctx, skin)
    elif mode == 'hold':
        rr(ctx, -s, -s*0.6, s*2, s*1.9, s*0.75); F(ctx, skin)
        for k in (-0.45, 0, 0.45): L(ctx, [(k*s, s*0.9), (k*s, s*1.25)], 3, (80, 40, 40), 0.55)
    else:
        rr(ctx, -s, -s*0.6, s*2, s*2.1, s*0.75); F(ctx, skin)
        for k in (-0.45, 0, 0.45): L(ctx, [(k*s, s*0.7), (k*s, s*1.35)], 3, (80, 40, 40), 0.55)
        ell(ctx, -s*0.95, s*0.35, s*0.32, s*0.55, 0.5); F(ctx, skin)
    ctx.restore()

# ------------------------------------------------------------------------------ head
def head3(ctx, cx, cy, h, o, t):
    w = h*0.72; s = o['skin']; em = o.get('emo', 'calm')
    blink = (not o.get('noblink')) and (o.get('blink') or ((t*0.55 + o.get('ph', 0)) % 3.3) < 0.08)
    hs = o.get('hairS')
    if hs in ('long', 'braids'):
        for sd in (-1, 1):
            if hs == 'long':
                ctx.new_path(); ctx.move_to(cx + sd*w*0.3, cy - h*0.42)
                ctx.curve_to(cx + sd*w*0.6, cy - h*0.3, cx + sd*w*0.74, cy + h*0.2, cx + sd*w*0.72, cy + h*0.7)
                ctx.curve_to(cx + sd*w*0.71, cy + h*0.9, cx + sd*w*0.55, cy + h*0.97, cx + sd*w*0.42, cy + h*0.95)
                ctx.curve_to(cx + sd*w*0.39, cy + h*0.5, cx + sd*w*0.35, cy, cx + sd*w*0.3, cy - h*0.42); F(ctx, o['hair'])
            else:
                for k in range(5):
                    ell(ctx, cx + sd*w*0.62, cy + h*0.15 + k*h*0.2, h*0.11, h*0.12); F(ctx, o['hair'], 5)
                ell(ctx, cx + sd*w*0.62, cy + h*1.12, h*0.07, h*0.05); F(ctx, o.get('band', '#C8302A'), 3)
    for sd in (-1, 1):   # ears
        ell(ctx, cx + sd*w*0.5, cy + h*0.02, h*0.11, h*0.15); F(ctx, s)
        ctx.new_path(); ctx.arc(cx + sd*w*0.5, cy + h*0.02, h*0.055, -1.3 if sd > 0 else 1.8, 1.3 if sd > 0 else 4.5); ctx.set_line_width(3); rgb(ctx, (190, 100, 100), 0.8); ctx.stroke()
        if o.get('earring'):
            ctx.new_path(); ctx.arc(cx + sd*w*0.52, cy + h*0.2, h*0.06, 0, 7); ctx.set_line_width(5); rgb(ctx, '#E8B020'); ctx.stroke()
    jaw = o.get('jaw', 0.48)
    def face_path():
        ctx.new_path(); ctx.move_to(cx - w*0.5, cy - h*0.1)
        ctx.curve_to(cx - w*0.51, cy - h*0.38, cx - w*0.35, cy - h*0.52, cx, cy - h*0.52)
        ctx.curve_to(cx + w*0.35, cy - h*0.52, cx + w*0.51, cy - h*0.38, cx + w*0.5, cy - h*0.1)
        ctx.curve_to(cx + w*0.49, cy + h*0.2, cx + w*jaw*0.7, cy + h*0.46, cx, cy + h*0.5)
        ctx.curve_to(cx - w*jaw*0.7, cy + h*0.46, cx - w*0.49, cy + h*0.2, cx - w*0.5, cy - h*0.1); ctx.close_path()
    face_path(); F(ctx, s)
    ctx.save(); face_path(); ctx.clip(); ell(ctx, cx + w*0.42, cy + h*0.05, w*0.16, h*0.6); rgb(ctx, (120, 60, 50), 0.12); ctx.fill(); ctx.restore()
    if o.get('blush', True):
        for sd in (-1, 1): ell(ctx, cx + sd*w*0.3, cy + h*0.16, w*0.1, h*0.05); rgb(ctx, (230, 120, 120), 0.3); ctx.fill()
    if o.get('freckles'):
        for i in range(12):
            sd = -1 if i < 6 else 1; ell(ctx, cx + sd*(w*0.2 + _rnd(i)*w*0.12), cy + h*0.12 + _rnd(i + 20)*h*0.08, 2.4, 2.4); rgb(ctx, (170, 90, 60), 0.75); ctx.fill()
    if o.get('bags'):
        for sd in (-1, 1): ell(ctx, cx + sd*w*0.22, cy + h*0.11, w*0.13, h*0.04); rgb(ctx, (110, 70, 110), 0.28); ctx.fill()
    ey = cy - h*0.02; eo = w*0.24; er = h*(0.145 if em in ('fear', 'shock') else 0.13)
    lk = o.get('look', 0); lky = o.get('looky', 0)
    for sd in (-1, 1):
        x = cx + sd*eo
        if blink: L(ctx, [(x - er, ey), (x + er, ey)], OLW*0.7, OL)
        else:
            ell(ctx, x, ey, er, er); rgb(ctx, '#ffffff'); ctx.fill_preserve(); ctx.save(); ctx.clip()
            lx = lk*er*0.4; ly = lky*er*0.3
            ir = er*0.62*(0.8 if em == 'shock' else 1)
            ell(ctx, x + lx, ey + er*0.12 + ly, ir, ir); rgb(ctx, o['iris']); ctx.fill()
            pr = er*(0.2 if em in ('fear', 'shock') else 0.32)
            ell(ctx, x + lx, ey + er*0.12 + ly, pr, pr); rgb(ctx, '#0E0A10'); ctx.fill()
            ell(ctx, x + lx - er*0.25, ey - er*0.15 + ly, er*0.16, er*0.16); rgb(ctx, '#ffffff'); ctx.fill()
            if em in ('smirk', 'tired', 'cold'):
                rgb(ctx, s); ctx.rectangle(x - er, ey - er, er*2, er*(0.85 if em == 'cold' else 0.8)); ctx.fill()
            ctx.restore()
            ell(ctx, x, ey, er, er); ctx.set_line_width(OLW*0.65); rgb(ctx, OL); ctx.stroke()
            if em in ('smirk', 'tired', 'cold'):
                L(ctx, [(x - er, ey - er*0.2), (x + er, ey - er*0.2 + (sd*er*0.15 if em == 'cold' else 0))], OLW*0.8, OL)
            else:
                ctx.new_path(); ctx.arc(x, ey, er*1.02, math.pi*1.1, math.pi*1.9); ctx.set_line_width(OLW*1.05); rgb(ctx, OL); ctx.stroke()
            if o.get('tears'):
                ctx.new_path(); ctx.move_to(x - er*0.2, ey + er*0.9); ctx.curve_to(x - er*0.35, ey + er*1.6, x - er*0.1, ey + er*2.2, x - er*0.25, ey + er*2.6)
                ctx.set_line_width(h*0.05); rgb(ctx, '#7AC8F0', 0.9); ctx.stroke()
        a = sd*{'angry': 0.4, 'cold': 0.28, 'fear': -0.32, 'worry': -0.32, 'shock': -0.2}.get(em, 0.0)
        if em == 'smirk': a = -0.2 if sd > 0 else 0.1
        ctx.save(); ctx.translate(x, ey - er - h*0.07); ctx.rotate(a); rr(ctx, -er*0.9, -h*0.018, er*1.8, h*0.036, h*0.018); rgb(ctx, sh(o.get('brow', o['hair']), 0.55)); ctx.fill(); ctx.restore()
    if o.get('glasses'):
        for sd in (-1, 1):
            ctx.new_path(); ctx.arc(cx + sd*eo, ey, er*1.42, 0, 2*math.pi); ctx.set_line_width(OLW*0.9); rgb(ctx, '#2A2030'); ctx.stroke()
        L(ctx, [(cx - eo + er*1.42, ey), (cx + eo - er*1.42, ey)], OLW*0.8, '#2A2030')
    ell(ctx, cx + w*0.03, cy + h*0.18, w*0.07, h*0.1); rgb(ctx, (150, 80, 60), 0.25); ctx.fill()
    L(ctx, [(cx + w*0.06, cy + h*0.12), (cx + w*0.08, cy + h*0.25), (cx, cy + h*0.27)], 3, (110, 55, 45), 0.55)
    if o.get('stubble'):
        for i in range(60):
            a = 0.3 + _rnd(i + 90)*2.5; r = 0.3 + _rnd(i + 91)*0.15
            ell(ctx, cx + math.cos(a)*w*r*1.2, cy + h*0.22 + math.sin(a)*h*r*0.55, 1.8, 1.8); rgb(ctx, (40, 30, 30), 0.45); ctx.fill()
    my = cy + h*0.36; mw = w*0.12; mo = o.get('mo', 0)
    if mo > 0.12:
        ell(ctx, cx, my + h*0.02*mo, mw*(0.6 + 0.35*mo), h*(0.03 + 0.075*mo)); F(ctx, '#4A1820', 4)
        ctx.save(); ell(ctx, cx, my + h*0.02*mo, mw*(0.6 + 0.35*mo), h*(0.03 + 0.075*mo)); ctx.clip()
        rgb(ctx, '#ffffff'); ctx.rectangle(cx - mw, my + h*0.02*mo - h*(0.03 + 0.075*mo), 2*mw, h*0.03); ctx.fill()
        ell(ctx, cx, my + h*0.06*mo + h*0.03, mw*0.5, h*0.03); rgb(ctx, '#D8606A'); ctx.fill(); ctx.restore()
    elif em in ('fear', 'shock'):
        ell(ctx, cx, my, mw*0.55, h*(0.045 if em == 'fear' else 0.065)); F(ctx, '#4A1820', 4)
    elif em == 'smirk' or em == 'cold':
        ctx.new_path(); ctx.move_to(cx - mw, my); ctx.curve_to(cx - mw*0.3, my + h*0.02, cx + mw*0.6, my + h*0.01, cx + mw*1.25, my - h*0.05)
        ctx.set_line_width(OLW*0.7); rgb(ctx, OL); ctx.stroke()
    elif em in ('worry', 'angry'):
        ctx.new_path(); ctx.arc(cx, my + h*0.05, mw, math.pi*1.2, math.pi*1.8); ctx.set_line_width(OLW*0.7); rgb(ctx, OL); ctx.stroke()
    elif em == 'smile':
        ctx.new_path(); ctx.arc(cx, my - h*0.03, mw, math.pi*0.15, math.pi*0.85); ctx.set_line_width(OLW*0.7); rgb(ctx, OL); ctx.stroke()
    else: L(ctx, [(cx - mw*0.7, my), (cx + mw*0.7, my)], OLW*0.7, OL)
    if em in ('fear', 'worry') and o.get('sweat', True):
        k = (t*0.5 + o.get('ph', 0)) % 1; sx_, sy_ = cx + w*0.5, cy - h*0.25 + k*h*0.3
        ctx.new_path(); ctx.move_to(sx_, sy_ - h*0.06); ctx.curve_to(sx_ + h*0.05, sy_, sx_ + h*0.04, sy_ + h*0.05, sx_, sy_ + h*0.05)
        ctx.curve_to(sx_ - h*0.04, sy_ + h*0.05, sx_ - h*0.05, sy_, sx_, sy_ - h*0.06); F(ctx, '#A8DCFF', 3)
    c = o['hair']
    if hs == 'cowlick':      # blond, swept fringe + tuft on top
        ctx.new_path(); ctx.move_to(cx - w*0.53, cy - h*0.02)
        ctx.curve_to(cx - w*0.62, cy - h*0.5, cx - w*0.3, cy - h*0.68, cx + w*0.05, cy - h*0.66)
        ctx.curve_to(cx + w*0.45, cy - h*0.66, cx + w*0.62, cy - h*0.45, cx + w*0.53, cy - h*0.02)
        ctx.line_to(cx + w*0.44, cy - h*0.3); ctx.line_to(cx + w*0.3, cy - h*0.26); ctx.line_to(cx + w*0.2, cy - h*0.36)
        ctx.line_to(cx + w*0.02, cy - h*0.28); ctx.line_to(cx - w*0.1, cy - h*0.4); ctx.line_to(cx - w*0.28, cy - h*0.3)
        ctx.line_to(cx - w*0.42, cy - h*0.36); ctx.close_path(); F(ctx, c)
        ctx.new_path(); ctx.move_to(cx - w*0.02, cy - h*0.64); ctx.curve_to(cx - w*0.04, cy - h*0.9, cx + w*0.2, cy - h*0.95, cx + w*0.26, cy - h*0.84)
        ctx.curve_to(cx + w*0.16, cy - h*0.82, cx + w*0.1, cy - h*0.74, cx + w*0.14, cy - h*0.64); F(ctx, c, 5)
        L(ctx, [(cx - w*0.25, cy - h*0.58), (cx - w*0.05, cy - h*0.45)], 3, lt(c, 0.45))
        L(ctx, [(cx + w*0.1, cy - h*0.6), (cx + w*0.28, cy - h*0.48)], 3, lt(c, 0.45))
    elif hs == 'side':
        ctx.new_path(); ctx.move_to(cx - w*0.52, cy - h*0.05); ctx.curve_to(cx - w*0.6, cy - h*0.62, cx - w*0.3, cy - h*0.68, cx, cy - h*0.66)
        ctx.curve_to(cx + w*0.4, cy - h*0.68, cx + w*0.6, cy - h*0.5, cx + w*0.52, cy - h*0.08)
        ctx.curve_to(cx + w*0.4, cy - h*0.38, cx + w*0.2, cy - h*0.42, cx - w*0.12, cy - h*0.4)
        ctx.curve_to(cx - w*0.35, cy - h*0.37, cx - w*0.45, cy - h*0.25, cx - w*0.52, cy - h*0.05); F(ctx, c)
        L(ctx, [(cx - w*0.12, cy - h*0.62), (cx + w*0.1, cy - h*0.42)], 3, lt(c, 0.3))
    elif hs in ('long', 'braids'):
        ctx.new_path(); ctx.move_to(cx - w*0.56, cy + h*0.1); ctx.curve_to(cx - w*0.62, cy - h*0.6, cx - w*0.3, cy - h*0.7, cx + w*0.05, cy - h*0.66)
        ctx.curve_to(cx + w*0.45, cy - h*0.66, cx + w*0.62, cy - h*0.5, cx + w*0.56, cy + h*0.1)
        ctx.curve_to(cx + w*0.5, cy - h*0.2, cx + w*0.35, cy - h*0.33, cx + w*0.18, cy - h*0.34)
        ctx.line_to(cx, cy - h*0.24); ctx.line_to(cx - w*0.14, cy - h*0.36)
        ctx.curve_to(cx - w*0.4, cy - h*0.35, cx - w*0.52, cy - h*0.15, cx - w*0.56, cy + h*0.1); F(ctx, c)
        if hs == 'braids': L(ctx, [(cx, cy - h*0.66), (cx, cy - h*0.3)], 3, lt(c, 0.25))
    elif hs == 'bob':
        ctx.new_path(); ctx.move_to(cx - w*0.6, cy + h*0.35); ctx.curve_to(cx - w*0.7, cy - h*0.6, cx - w*0.2, cy - h*0.72, cx + w*0.1, cy - h*0.68)
        ctx.curve_to(cx + w*0.6, cy - h*0.64, cx + w*0.72, cy - h*0.2, cx + w*0.6, cy + h*0.35)
        ctx.line_to(cx + w*0.48, cy + h*0.35); ctx.curve_to(cx + w*0.52, cy - h*0.1, cx + w*0.4, cy - h*0.35, cx + w*0.05, cy - h*0.36)
        ctx.curve_to(cx - w*0.3, cy - h*0.3, cx - w*0.48, cy - h*0.1, cx - w*0.48, cy + h*0.35); ctx.close_path(); F(ctx, c)
    elif hs == 'short':
        ctx.new_path(); ctx.move_to(cx - w*0.52, cy - h*0.08); ctx.curve_to(cx - w*0.58, cy - h*0.58, cx - w*0.3, cy - h*0.62, cx, cy - h*0.6)
        ctx.curve_to(cx + w*0.3, cy - h*0.62, cx + w*0.58, cy - h*0.58, cx + w*0.52, cy - h*0.08)
        ctx.curve_to(cx + w*0.4, cy - h*0.38, cx + w*0.2, cy - h*0.42, cx, cy - h*0.42)
        ctx.curve_to(cx - w*0.2, cy - h*0.42, cx - w*0.4, cy - h*0.38, cx - w*0.52, cy - h*0.08); F(ctx, c)
        for sd in (-1, 1): L(ctx, [(cx + sd*w*0.5, cy - h*0.2), (cx + sd*w*0.5, cy + h*0.05)], 4, sh(c, 1.0))   # sideburns
    if o.get('police_cap'):
        cc = '#2E3F7A'
        ctx.new_path(); ctx.move_to(cx - w*0.66, cy - h*0.48); ctx.curve_to(cx - w*0.9, cy - h*0.95, cx + w*0.9, cy - h*0.95, cx + w*0.66, cy - h*0.48); ctx.close_path(); F(ctx, cc)
        rr(ctx, cx - w*0.6, cy - h*0.56, w*1.2, h*0.13, h*0.05); F(ctx, '#C8302A', 5)
        ctx.new_path(); ctx.move_to(cx - w*0.6, cy - h*0.44); ctx.curve_to(cx - w*0.3, cy - h*0.3, cx + w*0.3, cy - h*0.3, cx + w*0.6, cy - h*0.44)
        ctx.curve_to(cx + w*0.4, cy - h*0.48, cx - w*0.4, cy - h*0.48, cx - w*0.6, cy - h*0.44); F(ctx, '#18203A', 5)
        ell(ctx, cx, cy - h*0.72, w*0.09, h*0.07); F(ctx, '#E8C040', 4)
        L(ctx, [(cx - w*0.4, cy - h*0.82), (cx - w*0.1, cy - h*0.86)], 4, lt(cc, 0.35), 0.6)

# ------------------------------------------------------------------------------ body
def P2(ctx, x, y, Hh, o, t):
    """o: skin hair hairS iris top topT(jacket|hoodie|uniform|sweater|scrubs|pajama) inner bot shoe ...
    hL/hR hand target from shoulder in head units, mL/mR hand mode, walk phase, dir, lean, tilt, mo, emo, look."""
    h = Hh/o.get('hk', 6.9); b = o.get('build', 1); sb = math.sqrt(b); wk = o.get('walk'); dr = o.get('dir', 1)
    bob = abs(math.sin(wk))*h*0.1 if wk is not None else 0
    br = math.sin(t*2.2 + o.get('ph', 0))*h*0.03
    ctx.save(); ctx.translate(x, y)
    ell(ctx, 0, h*0.05, h*1.25*b, h*0.13); rgb(ctx, '#000000', 0.18); ctx.fill()
    ctx.rotate(o.get('lean', 0)); ctx.translate(0, -o.get('dy', 0))
    U = br - bob; hy = -Hh + h*0.5 + U; nk = hy + h*0.45; sy = nk + h*0.32; sw = h*0.86*b**0.6; hipY = sy + h*2.75
    # legs (one tube each, round knees hidden, straight when standing)
    for sd in (-1, 1):
        hx_ = sd*h*0.3*sb; fx = sd*h*0.32*sb; fy = -h*0.14
        if wk is not None:
            p = wk + (math.pi if sd > 0 else 0); fx += dr*math.sin(p)*h*0.3; fy -= max(0, -math.cos(p))*h*0.3
        ft = o.get('fL' if sd < 0 else 'fR')
        if ft: fx, fy = ft[0]*h, ft[1]*h
        kn, f = ik(hx_, hipY, fx, fy, h*1.42, h*1.42, -dr if wk is not None else -sd)
        if wk is None and not ft: f = (fx, fy); kn = ((hx_ + fx)/2, (hipY + fy)/2)
        hose(ctx, (hx_, hipY), kn, f, h*0.5*sb, o['bot'])
        rr(ctx, f[0] - h*0.42 + sd*h*0.1, f[1] - h*0.16, h*0.84, h*0.3, h*0.15); F(ctx, o['shoe'])
        L(ctx, [(f[0] - h*0.35 + sd*h*0.1, f[1] + h*0.07), (f[0] + h*0.35 + sd*h*0.1, f[1] + h*0.07)], 4, sh(o['shoe'], 0.78))
    # neck + torso
    rr(ctx, -h*0.14, nk - h*0.1, h*0.28, h*0.45, h*0.06); F(ctx, sh(o['skin'], 0.92))
    top = o['top']
    def tb():
        ctx.new_path(); ctx.move_to(-sw*0.5, sy); ctx.curve_to(-sw*0.85, sy, -sw, sy + h*0.2, -sw, sy + h*0.55)
        ctx.line_to(-sw*0.82, hipY + h*0.1); ctx.line_to(sw*0.82, hipY + h*0.1); ctx.line_to(sw, sy + h*0.55)
        ctx.curve_to(sw, sy + h*0.2, sw*0.85, sy, sw*0.5, sy); ctx.close_path()
    tb(); F(ctx, top)
    ctx.save(); tb(); ctx.clip()
    rgb(ctx, '#000000', 0.09); ctx.rectangle(sw*0.45, sy, sw, hipY); ctx.fill()
    if o.get('stripes'):
        for k in range(-6, 7): L(ctx, [(k*h*0.2, sy), (k*h*0.2, hipY + h*0.2)], h*0.07, o['stripes'], 0.5)
    if o.get('knit'):
        for r_ in range(8):
            for c_ in (-1, 1):
                yy = sy + h*0.4 + r_*h*0.3; xx = c_*sw*0.4
                L(ctx, [(xx - h*0.1, yy), (xx, yy + h*0.1), (xx + h*0.1, yy)], 3, sh(top, 0.7))
    for k in (0.9, 1.7): L(ctx, [(-sw*0.7, sy + h*k), (-sw*0.35, sy + h*(k + 0.12))], 3, '#000000', 0.18)
    for fn in o.get('torso', []): fn(ctx, h, sw, sy, hipY, o, t)
    ctx.restore()
    tt = o.get('topT')
    if tt == 'jacket':
        rr(ctx, -h*0.4, sy + h*0.02, h*0.8, hipY - sy + h*0.06, h*0.06); F(ctx, o['inner'])
        L(ctx, [(-h*0.4, sy + h*0.05), (-h*0.42, hipY + h*0.08)], OLW, OL)
        for k in (0.6, 1.3, 2.0): ell(ctx, -h*0.56, sy + h*k, h*0.065, h*0.065); F(ctx, '#F2E6C8', 3)
        poly(ctx, [(-h*0.42, sy + h*0.02), (-h*0.1, sy + h*0.42), (-h*0.02, sy + h*0.02)]); F(ctx, lt(top, 0.12), 4)
        poly(ctx, [(h*0.42, sy + h*0.02), (h*0.1, sy + h*0.42), (h*0.02, sy + h*0.02)]); F(ctx, sh(top, 0.9), 4)
    elif tt == 'hoodie':
        rr(ctx, -sw*0.6, hipY - h*1.05, sw*1.2, h*0.95, h*0.12); F(ctx, sh(top, 0.88))       # pouch pocket
        ctx.new_path(); ctx.move_to(-h*0.42, sy + h*0.04); ctx.curve_to(-h*0.2, sy + h*0.35, h*0.2, sy + h*0.35, h*0.42, sy + h*0.04); ctx.set_line_width(OLW); rgb(ctx, OL); ctx.stroke()
        ctx.new_path(); ctx.move_to(-sw*0.72, sy + h*0.06); ctx.curve_to(-sw*0.4, sy - h*0.25, sw*0.4, sy - h*0.25, sw*0.72, sy + h*0.06); ctx.set_line_width(OLW); rgb(ctx, OL); ctx.stroke()
        if o.get('band'):
            ctx.save(); tb(); ctx.clip(); rgb(ctx, o['band']); ctx.rectangle(-sw, sy + h*1.05, sw*2, h*0.28); ctx.fill()
            L(ctx, [(-sw, sy + h*1.05), (sw, sy + h*1.05)], 4, OL); L(ctx, [(-sw, sy + h*1.33), (sw, sy + h*1.33)], 4, OL); ctx.restore()
            rr(ctx, -sw*0.6, hipY - h*1.05, sw*1.2, h*0.95, h*0.12); F(ctx, sh(top, 0.88))
        for sd in (-1, 1):
            L(ctx, [(sd*h*0.16, sy + h*0.22), (sd*h*0.18, sy + h*0.85)], h*0.05, '#ffffff')
            ell(ctx, sd*h*0.18, sy + h*0.9, h*0.05, h*0.05); F(ctx, '#ffffff', 3)
    elif tt == 'uniform':
        poly(ctx, [(-h*0.36, sy + h*0.0), (0, sy + h*0.36), (h*0.36, sy + h*0.0), (h*0.2, sy - h*0.06), (0, sy + h*0.14), (-h*0.2, sy - h*0.06)]); F(ctx, lt(top, 0.25), 5)
        poly(ctx, [(-h*0.07, sy + h*0.16), (h*0.07, sy + h*0.16), (h*0.1, sy + h*1.35), (0, sy + h*1.5), (-h*0.1, sy + h*1.35)]); F(ctx, '#1E2A50', 4)
        for k in (0.6, 1.2, 1.8, 2.4): ell(ctx, h*0.24, sy + h*k, h*0.05, h*0.05); F(ctx, '#E8C040', 3)
        for sd in (-1, 1):
            rr(ctx, sd*sw*0.5 - h*0.3, sy + h*0.8, h*0.6, h*0.45, h*0.05); ctx.set_line_width(4); rgb(ctx, OL); ctx.stroke()
            L(ctx, [(sd*sw*0.5 - h*0.3, sy + h*0.95), (sd*sw*0.5 + h*0.3, sy + h*0.95)], 4, OL)
        ctx.save(); ctx.translate(sw*0.5, sy + h*0.55)
        poly(ctx, [(-h*0.13, -h*0.12), (h*0.13, -h*0.12), (h*0.13, h*0.04), (0, h*0.16), (-h*0.13, h*0.04)]); F(ctx, '#E8C040', 4)
        ell(ctx, 0, 0, h*0.05, h*0.05); rgb(ctx, '#C8302A'); ctx.fill(); ctx.restore()
        rr(ctx, -sw*0.5 - h*0.3, sy + h*0.5, h*0.6, h*0.16, h*0.03); F(ctx, '#F2EEE4', 3)
        rr(ctx, -sw*0.82, hipY - h*0.08, sw*1.64, h*0.22, h*0.04); F(ctx, '#1E2A50', 5)
        rr(ctx, -h*0.15, hipY - h*0.06, h*0.3, h*0.18, h*0.03); F(ctx, '#C8CED8', 3)
        for sd in (-1, 1):  # epaulets
            ctx.save(); ctx.translate(sd*sw*0.62, sy + h*0.1); ctx.rotate(sd*0.15)
            rr(ctx, -h*0.32, -h*0.08, h*0.64, h*0.16, h*0.05); F(ctx, '#1E2A50', 4)
            for k in range(4): ell(ctx, -h*0.2 + k*h*0.13, 0, h*0.03, h*0.03); rgb(ctx, '#E8C040'); ctx.fill()
            ctx.restore()
    elif tt == 'scrubs':
        poly(ctx, [(-h*0.32, sy), (0, sy + h*0.45), (h*0.32, sy)]); ctx.set_line_width(OLW); rgb(ctx, OL); ctx.stroke()
        rr(ctx, sw*0.2, sy + h*0.9, h*0.45, h*0.4, h*0.05); ctx.set_line_width(4); rgb(ctx, OL); ctx.stroke()
        ctx.new_path(); ctx.move_to(-h*0.3, sy - h*0.02); ctx.curve_to(-sw*0.8, sy + h*0.6, -sw*0.4, sy + h*1.2, -h*0.2, sy + h*1.1)
        ctx.set_line_width(h*0.06); rgb(ctx, '#2A2E38'); ctx.stroke(); ell(ctx, -h*0.2, sy + h*1.16, h*0.08, h*0.08); F(ctx, '#C8CED8', 3)
    if tt != 'uniform': rr(ctx, -sw*0.82, hipY - h*0.08, sw*1.64, h*0.22, h*0.06); F(ctx, sh(top, 0.78))
    for fn in o.get('front', []): fn(ctx, h, sw, sy, hipY, o, t)
    aw = h*0.36*min(b, 1.2)
    def arm(sd):
        sx_ = sd*(sw - aw*0.45); sy2 = sy + aw*0.5
        tg = list(o.get('hL' if sd < 0 else 'hR') or (sd*0.3, 3.36))
        if wk is not None and not o.get('hL' if sd < 0 else 'hR'): tg[0] += dr*math.sin(wk + (0 if sd > 0 else math.pi))*0.55
        bd = o.get('bL' if sd < 0 else 'bR')
        r1 = ik(sx_, sy2, sx_ + tg[0]*h, sy2 + tg[1]*h, h*1.72, h*1.72, bd or -sd)
        if not bd:
            r2 = ik(sx_, sy2, sx_ + tg[0]*h, sy2 + tg[1]*h, h*1.72, h*1.72, sd)
            sc = lambda r: (r[0][1] - sy2) + sd*(r[0][0] - sx_)*0.8
            if sc(r2) > sc(r1): r1 = r2
        e, hp = r1
        c = limb(ctx, (sx_, sy2), e, hp, aw, top)
        ang = math.atan2(hp[1] - c[1], hp[0] - c[0])
        cx_, cy_ = hp[0] - math.cos(ang)*h*0.18, hp[1] - math.sin(ang)*h*0.18
        cuff = [(cx_, cy_), (hp[0] - math.cos(ang)*h*0.02, hp[1] - math.sin(ang)*h*0.02)]
        L(ctx, cuff, aw*1.08 + OLW*2, OL); L(ctx, cuff, aw*1.08, sh(top, 0.82))
        pr = o.get('pL' if sd < 0 else 'pR'); ha = ang - math.pi/2 + (o.get('aL' if sd < 0 else 'aR') or 0)
        if pr and getattr(pr, 'under', False): pr(ctx, hp[0], hp[1], ha, h, t)
        hand4(ctx, hp[0], hp[1], h, ha, o.get('gloves') or o['skin'], o.get('mL' if sd < 0 else 'mR') or 'open', t)
        if pr and not getattr(pr, 'under', False): pr(ctx, hp[0], hp[1], ha, h, t)
        if o.get('gloves') and o.get('dirt'):
            for i in range(6): ell(ctx, hp[0] + (_rnd(i + sd*7) - 0.5)*h*0.4, hp[1] + _rnd(i + 3)*h*0.4, 5, 4); rgb(ctx, '#6B4A30'); ctx.fill()
    order = (1, -1) if o.get('frontArm') == 'L' else (-1, 1)
    arm(order[0])
    ctx.save(); ctx.translate(0, nk); ctx.rotate(o.get('tilt', 0) + math.sin(t*1.3 + o.get('ph', 0))*0.025); ctx.translate(0, -nk)
    hsc = o.get('headK', 1.32); ctx.translate(0, nk); ctx.scale(hsc, hsc); ctx.translate(0, -nk)
    head3(ctx, 0, hy + h*0.08, h, o, t); ctx.restore()
    arm(order[1])
    for fn in o.get('after', []): fn(ctx, h, sw, sy, hipY, o, t)
    ctx.restore()
    return h, hy, nk

# ------------------------------------------------------------------------------ props
def shovel(ctx, x, y, a, h, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a)
    L(ctx, [(0, -h*1.6), (0, h*2.6)], h*0.14 + 10, OL); L(ctx, [(0, -h*1.6), (0, h*2.6)], h*0.14, '#9A6A3C')
    poly(ctx, [(-h*0.3, h*2.55), (h*0.3, h*2.55), (h*0.28, h*3.2), (0, h*3.45), (-h*0.28, h*3.2)]); F(ctx, '#8A929E')
    ctx.restore()
shovel.under = True
def torch(ctx, x, y, a, h, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.translate(0, h*0.3)
    rr(ctx, -h*0.12, -h*0.1, h*0.24, h*0.75, h*0.05); F(ctx, '#3A3A44'); rr(ctx, -h*0.17, h*0.6, h*0.34, h*0.2, h*0.04); F(ctx, '#5A5A66')
    ctx.restore()
torch.under = True
def notebook(ctx, x, y, a, h, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(a); ctx.translate(0, h*0.35)
    rr(ctx, -h*0.4, -h*0.5, h*0.8, h*1.0, h*0.05); F(ctx, '#2F63B8'); rr(ctx, -h*0.28, -h*0.38, h*0.56, h*0.18, h*0.02); F(ctx, '#F2EEE4', 3)
    ctx.restore()
notebook.under = True
def mug(ctx, x, y, a, h, t):
    ctx.save(); ctx.translate(x, y + h*0.2); rr(ctx, -h*0.22, -h*0.2, h*0.44, h*0.5, h*0.06); F(ctx, '#F2EEE4')
    ctx.new_path(); ctx.arc(h*0.26, h*0.05, h*0.1, -1.3, 1.3); ctx.set_line_width(OLW); rgb(ctx, OL); ctx.stroke(); ctx.restore()
def binoculars(ctx, x, y, a, h, t):
    ctx.save(); ctx.translate(x, y + h*0.1)
    for sd in (-1, 1): rr(ctx, sd*h*0.24 - h*0.18, -h*0.25, h*0.36, h*0.55, h*0.12); F(ctx, '#2A2A32')
    ctx.restore()

# ------------------------------------------------------------------------------ cast
TY = dict(skin='#F2CFB0', hair='#E2B65A', hairS='cowlick', brow='#B08A3A', iris='#5A8AD8', top='#3E9A94', topT='hoodie', band='#ECE6DA',
          bot='#2E3A5A', shoe='#E2DED6', freckles=True, emo='worry', ph=0.3)
GLEB = dict(skin='#E2B08C', hair='#3A2A22', hairS='short', iris='#7A93AE', top='#3E5AA8', topT='uniform', bot='#1E2A50', shoe='#1A1A22',
            stubble=True, bags=True, police_cap=True, emo='cold', build=1.12, hk=7.2, ph=1.6)
GLEB_N = dict(GLEB, top='#3A3E48', topT='sweater', knit=True, police_cap=False, gloves='#1E1E24', dirt=True, bot='#2A2E36', emo='cold')
MAMA = dict(skin='#F0C8A8', hair='#A8502E', hairS='bob', iris='#3A6A4A', top='#5E9EB2', topT='scrubs', bot='#4E8AA0', shoe='#ECE6DA',
            earring=True, emo='smile', ph=0.7, hk=7.0)
LIZA = dict(skin='#F4D0B0', hair='#2E2422', hairS='braids', iris='#6A4A30', top='#E6DCC4', topT='sweater', knit=True, bot='#3A3442',
            shoe='#5A2E2A', glasses=True, emo='fear', ph=2.0, hk=6.6)

def skirt(ctx, h, sw, sy, hipY, o, t):
    poly(ctx, [(-sw*0.85, hipY - h*0.05), (sw*0.85, hipY - h*0.05), (sw*1.05, hipY + h*0.9), (-sw*1.05, hipY + h*0.9)]); F(ctx, '#8A3A3E')
    ctx.save(); poly(ctx, [(-sw*0.85, hipY - h*0.05), (sw*0.85, hipY - h*0.05), (sw*1.05, hipY + h*0.9), (-sw*1.05, hipY + h*0.9)]); ctx.clip()
    for k in range(-6, 7): L(ctx, [(k*h*0.18, hipY), (k*h*0.22, hipY + h*0.9)], 4, '#5A2226', 0.6)
    for k in range(3): L(ctx, [(-sw*1.1, hipY + h*0.15 + k*h*0.28), (sw*1.1, hipY + h*0.15 + k*h*0.28)], 4, '#D8A24A', 0.6)
    ctx.restore()
LIZA['front'] = [skirt]
