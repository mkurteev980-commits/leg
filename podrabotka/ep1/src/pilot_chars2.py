"""Improved character designs for "ПОДРАБОТКА": distinct builds, poses with weight shift, shading, props."""
import cairo, math, numpy as np
from scene2 import OUT, SKIN, hx, col, rot, ik, path, fill_stroke, poly, ellipse_path, ellipse, rrect, setfont, chip
from scene3 import hand, face, frame_of, contact_shadow

SK_HERO, SK_TIM, SK_ART, SK_GRD = '#efc7a6', '#c98f68', '#e2b48f', '#dcae8a'

def shade(c, k):
    r, g, b = hx(c); return '#%02x%02x%02x' % tuple(int(max(0, min(255, v*255*k))) for v in (r, g, b))

def tube(ctx, pts, w, c, light=True):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, cc in ((w+14, OUT), (w, c)):
        path(ctx, pts, False); ctx.set_line_width(lw); col(ctx, cc); ctx.stroke()
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d)
        if L < 30: continue
        nrm = np.array([-d[1], d[0]])/L
        if nrm[0] > 0: nrm = -nrm            # light from the upper left
        s0, s1 = a + d*0.12 - nrm*w*0.3, a + d*0.88 - nrm*w*0.3     # shadow side
        ctx.move_to(*s0); ctx.line_to(*s1); ctx.set_line_width(w*0.28); col(ctx, shade(c, 0.78), 0.9); ctx.stroke()
        if light:
            h0, h1 = a + d*0.2 + nrm*w*0.24, a + d*0.7 + nrm*w*0.24
            ctx.move_to(*h0); ctx.line_to(*h1); ctx.set_line_width(w*0.14); col(ctx, shade(c, 1.25), 0.85); ctx.stroke()

def body_shade(ctx, pts, c):
    path(ctx, pts); fill_stroke(ctx, c, 7)
    ctx.save(); path(ctx, pts); ctx.clip()
    xs = [p[0] for p in pts]; cx = (min(xs)+max(xs))/2; w = max(xs)-min(xs)
    g = cairo.LinearGradient(cx - w/2, 0, cx + w/2, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.10); g.add_color_stop_rgba(0.55, 0, 0, 0, 0); g.add_color_stop_rgba(0.72, 0, 0, 0, 0.16); g.add_color_stop_rgba(1, 0, 0, 0, 0.2)
    ctx.rectangle(cx - w, -5000, 2*w, 10000); ctx.set_source(g); ctx.fill(); ctx.restore()
    path(ctx, pts); ctx.set_line_width(7); col(ctx, OUT); ctx.stroke()

def sneaker(ctx, x, y, side, c='#f1efe9', sole='#d9d5cc', lace='#9aa3ad'):
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1)
    ctx.move_to(-30, -4); ctx.curve_to(-30, -30, 10, -34, 28, -16); ctx.curve_to(48, -10, 52, 0, 48, 4); ctx.line_to(-30, 4); ctx.close_path()
    fill_stroke(ctx, c, 6)
    ctx.rectangle(-32, -2, 84, 12); fill_stroke(ctx, sole, 5)
    for k in range(3):
        ctx.move_to(-6+k*9, -26+k*3); ctx.line_to(4+k*9, -20+k*3); ctx.set_line_width(3); col(ctx, lace); ctx.stroke()
    ctx.restore()

def boot(ctx, x, y, side, c='#1d1a1c'):
    ctx.save(); ctx.translate(x, y); ctx.scale(side, 1)
    ctx.move_to(-28, 4); ctx.line_to(-28, -34); ctx.line_to(14, -34); ctx.curve_to(20, -14, 50, -12, 52, 4); ctx.close_path()
    fill_stroke(ctx, c, 6); ctx.rectangle(-30, -2, 84, 10); fill_stroke(ctx, '#0c0c0c', 4)
    ctx.move_to(-20, -26); ctx.curve_to(-10, -30, 2, -30, 10, -26); ctx.set_line_width(4); col(ctx, shade(c, 1.8), 0.7); ctx.stroke()
    ctx.restore()

def legs(ctx, hip, feet, lens, pants, w, sep, shoe_fn, weight):
    """weight: index of the supporting (straight) leg; the other knee relaxes forward/out."""
    for i, (fx, fy) in enumerate(feet):
        h = hip + np.array([(-1 if i == 0 else 1)*sep, 0])
        k, a = ik(h, (fx, fy-22), lens, lens, 1 if i == 0 else -1)
        bend = 0.15 if i == weight else 0.55
        k = (h+a)/2 + (k-(h+a)/2)*bend
        tube(ctx, [h, k, a], w, pants)
        # cuff
        ctx.move_to(a[0]-w*0.48, a[1]+4); ctx.line_to(a[0]+w*0.48, a[1]+4); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for i, (fx, fy) in enumerate(feet):
        shoe_fn(ctx, fx + (-10 if i == 0 else 10), fy-6, -1 if i == 0 else 1)

def head_base(ctx, rx, ry, skin, jaw=0.66):
    for sx in (-1, 1):
        ellipse(ctx, sx*(rx-2), 8, 12, 18, skin, 5)
        ctx.arc(sx*(rx-1), 8, 6, -0.5*math.pi if sx > 0 else 0.5*math.pi, 0.5*math.pi if sx > 0 else 1.5*math.pi)
        ctx.set_line_width(3); col(ctx, shade(skin, 0.75)); ctx.stroke()
    ctx.move_to(-rx, -34); ctx.curve_to(-rx-2, -ry-6, rx+2, -ry-6, rx, -34)
    ctx.curve_to(rx, 30, rx*jaw, ry-6, 0, ry); ctx.curve_to(-rx*jaw, ry-6, -rx, 30, -rx, -34)
    fill_stroke(ctx, skin, 6)
    ctx.save(); ctx.move_to(-rx, -34); ctx.curve_to(-rx-2, -ry-6, rx+2, -ry-6, rx, -34)
    ctx.curve_to(rx, 30, rx*jaw, ry-6, 0, ry); ctx.curve_to(-rx*jaw, ry-6, -rx, 30, -rx, -34); ctx.clip()
    ellipse(ctx, rx*0.95, 20, rx*0.35, ry*1.1, shade(skin, 0.86), 0, 0.6)      # cheek shadow
    ctx.restore()
    ctx.move_to(-rx, -34); ctx.curve_to(-rx-2, -ry-6, rx+2, -ry-6, rx, -34)
    ctx.curve_to(rx, 30, rx*jaw, ry-6, 0, ry); ctx.curve_to(-rx*jaw, ry-6, -rx, 30, -rx, -34)
    ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()

def neck(ctx, sh, u, n, w, skin):
    poly(ctx, [sh - n*w + u*2, sh + n*w + u*2, sh + n*(w-3) + u*42, sh - n*(w-3) + u*42], skin, 5)
    poly(ctx, [sh + n*2 + u*2, sh + n*w + u*2, sh + n*(w-3) + u*30, sh + n*4 + u*30], shade(skin, 0.85), 0)

def F(look=(0.15, 0.1), mouth='X', brow=0.0, **kw):
    d = dict(look=look, blink=0, mouth=mouth, brow=brow); d.update(kw); return d

# ====================================================================== ТЫ
def draw_hero(ctx, x, floor, st={}):
    hip = np.array([x + 8, floor - 352 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, -3 + st.get('lean', 0), 268)
    feet = [(x - 44, floor), (x + 30, floor)]
    legs(ctx, hip, feet, 172, '#5f7fa8', 56, 26, lambda c, a, b, s: sneaker(c, a, b, s), weight=0)
    # hood behind the head
    poly(ctx, [sh - n*62 + u*8, sh + n*62 + u*8, sh + n*50 + u*60, sh - n*50 + u*60], '#2a604c', 6)
    neck(ctx, sh, u, n, 18, SK_HERO)
    bt = [hip - n*84, hip + n*84, sh + n*78, sh - n*78]
    body_shade(ctx, bt, '#36775f')
    # rib hem + seams + drawstrings
    path(ctx, [hip - n*84, hip + n*84, hip + n*84 + u*24, hip - n*84 + u*24]); col(ctx, '#2a604c'); ctx.fill()
    ctx.move_to(*(hip - n*82 + u*24)); ctx.line_to(*(hip + n*82 + u*24)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    for sx in (-1, 1):
        a = sh + n*sx*14 + u*6; b = a - u*100
        ctx.move_to(*a); ctx.curve_to(*(a - u*40 + n*sx*4), *(b + u*30), *b); ctx.set_line_width(4); col(ctx, '#f1ece4'); ctx.stroke()
        ctx.arc(b[0], b[1], 5, 0, 2*math.pi); fill_stroke(ctx, '#d9d2c4', 3)
    head = sh + u*94
    # left arm: hand tucked into the kangaroo pocket
    sL = sh - n*70; tL = hip + u*70 - n*30
    eL, hL = ik(sL, tL, 140, 132, 1)
    tube(ctx, [sL, eL, hL], 44, '#36775f')
    p0 = hip + u*36
    pk = [p0 - n*64, p0 + n*64, p0 + n*52 + u*96, p0 - n*52 + u*96]
    poly(ctx, pk, '#2f6b55', 5)
    ctx.move_to(*(p0 - n*40 + u*92)); ctx.line_to(*(p0 - n*56 + u*10)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    # right arm: holding a phone, glancing at it
    sR = sh + n*70; tR = (sh + np.array(st['tR']) if 'tR' in st else sh + n*50 + u*-215) if st.get('phone', True) else sh + np.array(st.get('tR', (96, 262)))
    eR, hR = ik(sR, tR, 140, 132, -1)
    tube(ctx, [sR, eR, hR], 44, '#36775f')
    if st.get('phone', True):
        ctx.save(); ctx.translate(hR[0]+4, hR[1]-40); ctx.rotate(0.15)
        rrect(ctx, -22, -40, 44, 82, 8); fill_stroke(ctx, '#1d1f26', 5); rrect(ctx, -16, -32, 32, 62, 4); col(ctx, '#7fc4ff'); ctx.fill()
        ctx.restore()
    hand(ctx, hR, math.atan2(*(hR - eR)[::-1]), 25)
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-6 + st.get('tilt', 0)))
    head_base(ctx, 56, 74, SK_HERO, 0.6)
    face(ctx, dict(er=21, ex=23, ey=-8, iris='#6b4a32', lid=0.1, lashes=False, bags=False, bw=6, bc='#2a1d16', my=42, mk=0.85, blush=True),
         F(**{**dict(look=(0.55, -0.35), mouth='M', brow=-0.8, pup=0.9), **st.get('face', {})}))
    # messy hair, two tones
    pts = [(-70, -56), (-54, -98), (-32, -84), (-16, -112), (6, -92), (26, -110), (42, -86), (66, -90), (68, -44), (60, -16)]
    ctx.move_to(-62, -14)
    for p in pts: ctx.line_to(*p)
    ctx.curve_to(40, -40, 14, -28, -8, -46); ctx.curve_to(-26, -30, -48, -28, -62, -14)
    fill_stroke(ctx, '#1f1b24', 6)
    for a, b in (((-40, -80), (-10, -60)), ((4, -86), (30, -62)), ((-60, -50), (-40, -36))):
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(4); col(ctx, '#3f3a4c'); ctx.stroke()
    ctx.restore()

# ====================================================================== ТИМУР
def draw_timur(ctx, x, floor, st={}):
    hip = np.array([x - 6, floor - 340 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, 2 + st.get('lean', 0), 270)
    feet = [(x - 34, floor), (x + 46, floor)]
    legs(ctx, hip, feet, 166, '#2e3240', 62, 30, lambda c, a, b, s: sneaker(c, a, b, s, '#d0402e', '#f4f1ea', '#f4f1ea'), weight=1)
    neck(ctx, sh, u, n, 22, SK_TIM)
    bt = [hip - n*92, hip + n*92, sh + n*90, sh - n*90]
    body_shade(ctx, bt, '#7c818c')
    # hi-vis vest with reflective strips + name badge
    for sx in ((-1, 1) if st.get('vest', True) else ()):
        vp = [hip + n*sx*10, hip + n*sx*92, sh + n*sx*86 - u*6, sh + n*sx*34]
        body_shade(ctx, vp, '#ff7a1a')
        for yy in (70, 140):
            a, b = hip + n*sx*14 + u*yy, hip + n*sx*90 + u*yy
            ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(16); col(ctx, OUT); ctx.stroke()
            ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(10); col(ctx, '#e8edf2'); ctx.stroke()
    if st.get('vest', True):
        bd = sh - u*60 + n*-50; rrect(ctx, bd[0]-34, bd[1]-14, 68, 28, 5); fill_stroke(ctx, '#ffffff', 4)
        setfont(ctx, 14); ctx.move_to(bd[0]-26, bd[1]+5); col(ctx, OUT); ctx.show_text('ТИМУР')
    # carrying a box against the hip
    sL, sR = sh - n*80, sh + n*80
    bx = hip + n*10 + u*20
    box_on = st.get('box', True)
    eL, hL = ik(sL, bx + np.array([-96, 0]) if box_on else sh + np.array(st.get('tL', (-100, 268))), 150, 144, 1)
    eR, hR = ik(sR, bx + np.array([100, -20]) if box_on else sh + np.array(st.get('tR', (104, 268))), 150, 144, -1)
    tube(ctx, [sL, eL, hL], 48, '#7c818c'); tube(ctx, [sR, eR, hR], 48, '#7c818c')
    if not box_on:
        if st.get('vest_in_hand'):
            poly(ctx, [hR + np.array([-40, 10]), hR + np.array([30, 10]), hR + np.array([40, 140]), hR + np.array([-30, 150])], '#ff7a1a', 5)
            ctx.move_to(*(hR + np.array([-34, 80]))); ctx.line_to(*(hR + np.array([36, 76]))); ctx.set_line_width(10); col(ctx, '#e8edf2'); ctx.stroke()
        hand(ctx, hL, math.atan2(*(hL-eL)[::-1]), 26); hand(ctx, hR, math.atan2(*(hR-eR)[::-1]), 26)
    if box_on:
      rrect(ctx, bx[0]-90, bx[1]-90, 190, 150, 6); fill_stroke(ctx, '#c89a62', 6)
      ctx.move_to(bx[0]+5, bx[1]-90); ctx.line_to(bx[0]+5, bx[1]-30); ctx.set_line_width(10); col(ctx, '#e2c48e'); ctx.stroke()
      rrect(ctx, bx[0]-70, bx[1]-10, 70, 40, 3); col(ctx, '#f4efe4'); ctx.fill()
      for k in range(3):
          ctx.move_to(bx[0]-64, bx[1]-2+k*10); ctx.line_to(bx[0]-14, bx[1]-2+k*10); ctx.set_line_width(3); col(ctx, '#8a8a8a'); ctx.stroke()
      hand(ctx, hL, 0.2, 26); hand(ctx, hR, 2.6, 26)
    head = sh + u*98
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(5 + st.get('tilt', 0)))
    head_base(ctx, 60, 78, SK_TIM, 0.72)
    face(ctx, dict(er=19, ex=24, ey=-6, iris='#3b2a22', lid=0.18, lashes=False, bags=False, bw=8, bc='#1d1410', my=46, mk=0.9, blush=False),
         F(**{**dict(look=(-0.5, 0.05), mouth='E', brow=-0.3), **st.get('face', {})}))
    for cx, cy, r in [(-58, -28, 16), (-50, -52, 22), (-30, -74, 24), (-4, -84, 25), (22, -80, 24), (46, -62, 22), (60, -34, 17)]:
        ellipse(ctx, cx, cy, r, r, '#231915', 5)
    ctx.move_to(-58, -30); ctx.curve_to(-30, -56, 30, -56, 58, -30); ctx.line_to(58, -64); ctx.line_to(-58, -64); ctx.close_path(); col(ctx, '#231915'); ctx.fill()
    for cx, cy in ((-30, -80), (0, -92), (24, -86), (-50, -58)):
        ctx.arc(cx, cy, 8, math.pi*1.1, math.pi*1.8); ctx.set_line_width(4); col(ctx, '#4a362c'); ctx.stroke()
    ctx.restore()

# ====================================================================== АРТУР
def draw_artur(ctx, x, floor, st={}):
    hip = np.array([x + 10, floor - 340 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, -5 + st.get('lean', 0), 316)
    feet = [(x - 50, floor), (x + 44, floor)]
    legs(ctx, hip, feet, 166, '#3a3436', 72, 40, lambda c, a, b, s: boot(c, a, b, s, '#2a1f1c'), weight=0)
    neck(ctx, sh, u, n, 26, SK_ART)
    # belly: wider at the bottom, shirt tucked
    bt = [hip - n*108 + u*-6, hip + n*112 + u*-6, hip + n*118 + u*120, sh + n*102, sh - n*102, hip - n*112 + u*120]
    body_shade(ctx, bt, '#f4f1ea')
    poly(ctx, [sh - n*36, sh + n*36, sh + n*12 - u*78, sh - n*12 - u*78], SK_ART, 5)
    for sx in (-1, 1): poly(ctx, [sh + n*sx*8 - u*64, sh + n*sx*40, sh + n*sx*64 - u*26], '#ffffff', 5)
    c = sh - u*34
    for w_, cc in ((7, '#8a6a1a'), (5, '#f0c24a')):
        ctx.arc(c[0], c[1]+6, 30, 0.2*math.pi, 0.8*math.pi); ctx.set_line_width(w_); col(ctx, cc); ctx.stroke()
    pd = c + np.array([0, 38]); rrect(ctx, pd[0]-8, pd[1]-4, 16, 20, 3); fill_stroke(ctx, '#f0c24a', 3)
    for k in range(1, 5):
        p = sh - u*(70 + k*50) + n*4; ctx.arc(p[0], p[1], 4.5, 0, 2*math.pi); fill_stroke(ctx, '#d9d4c8', 2.5)
    ctx.move_to(*(sh - u*80 + n*4)); ctx.line_to(*(hip + u*20 + n*4)); ctx.set_line_width(3); col(ctx, OUT, 0.6); ctx.stroke()
    path(ctx, [hip - n*112 + u*4, hip + n*114 + u*4, hip + n*114 + u*30, hip - n*112 + u*30]); fill_stroke(ctx, '#2a2320', 5)
    b = hip + u*17 + n*4; rrect(ctx, b[0]-24, b[1]-15, 48, 30, 5); fill_stroke(ctx, '#f0c24a', 4)
    ctx.rectangle(b[0]-12, b[1]-6, 24, 12); ctx.set_line_width(3); col(ctx, '#8a6a1a'); ctx.stroke()
    p = sh - u*96 + n*-56; rrect(ctx, p[0]-24, p[1]-20, 48, 42, 6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    ctx.rectangle(p[0]-14, p[1]-30, 8, 22); fill_stroke(ctx, '#1c4fa0', 3)   # pen in pocket
    # left hand in trouser pocket (only the sleeve + wrist show)
    sL = sh - n*92; tL = hip - n*92 + u*-30
    eL, hL = ik(sL, tL, 150, 140, 1)
    tube(ctx, [sL, eL], 56, '#f4f1ea'); tube(ctx, [eL, hL], 46, SK_ART, light=False)
    ctx.move_to(*(eL - (eL-sL)/np.linalg.norm(eL-sL)*4 + np.array([-30, 0]))); ctx.line_to(*(eL + np.array([30, 0])))
    ctx.set_line_width(14); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(8); col(ctx, '#e6e1d6'); ctx.stroke()   # rolled cuff
    pk = hL + np.array([0, 8]); ctx.move_to(pk[0]-34, pk[1]-10); ctx.curve_to(pk[0]-10, pk[1]+10, pk[0]+20, pk[1]+10, pk[0]+34, pk[1]-6)
    ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    # right arm: twirling the safe key on a ring at chest height
    sR = sh + n*92; tR = sh + rot(st.get('tR', (110, 215)), -5 + st.get('lean', 0))
    eR, hR = ik(sR, tR, 150, 140, -1)
    tube(ctx, [sR, eR], 56, '#f4f1ea'); tube(ctx, [eR, hR], 46, SK_ART, light=False)
    ctx.move_to(eR[0]-30, eR[1]-6); ctx.line_to(eR[0]+30, eR[1]+6); ctx.set_line_width(14); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(8); col(ctx, '#e6e1d6'); ctx.stroke()
    wv = hR + (eR-hR)*0.22; ctx.save(); ctx.translate(*wv); ctx.rotate(math.atan2(*(hR-eR)[::-1]) + math.pi/2)
    rrect(ctx, -30, -9, 60, 18, 6); fill_stroke(ctx, '#f0c24a', 4); ellipse(ctx, 0, 0, 12, 12, '#1e2a3a', 3); ctx.restore()
    hand(ctx, hR, math.atan2(*(hR - eR)[::-1]), 29, st.get('handR', 'point'))
    if st.get('key', True):
        kr = hR + rot((60, -10), math.degrees(math.atan2(*(hR - eR)[::-1]))) + np.array([0, 14]); ellipse(ctx, kr[0], kr[1], 16, 16, '#e8e0c8', 5)
        ctx.save(); ctx.translate(kr[0]+10, kr[1]+12); ctx.rotate(-0.6)
        ellipse(ctx, 0, 0, 12, 12, '#d7b24a', 4); ctx.rectangle(-4, 10, 8, 40); fill_stroke(ctx, '#d7b24a', 4)
        ctx.rectangle(4, 34, 10, 6); fill_stroke(ctx, '#d7b24a', 3); ctx.restore()
        for k in range(3):    # twirl motion lines
            ctx.arc(kr[0], kr[1], 34+k*8, -2.6+k*0.1, -1.6+k*0.1); ctx.set_line_width(3); col(ctx, '#ffffff', 0.6-k*0.15); ctx.stroke()
    head = sh + u*96
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(-8 + st.get('tilt', 0)))
    head_base(ctx, 68, 86, SK_ART, 0.78)
    ctx.move_to(-64, 18); ctx.curve_to(-58, 96, 58, 96, 64, 18); ctx.curve_to(40, 62, -40, 62, -64, 18); col(ctx, '#2a1f1a', 0.45); ctx.fill()
    face(ctx, dict(er=18, ex=26, ey=-8, iris='#2e2420', lid=0.4, lashes=False, bags=False, bw=9, bc='#16110e', my=50, mk=0.9, blush=False),
         F(**{**dict(look=(0.5, 0.1), mouth='S', brow=0.6, squint=0.18), **st.get('face', {})}))
    # one brow raised higher (smug)
    ctx.move_to(4, -46); ctx.curve_to(16, -60, 36, -62, 50, -52); ctx.set_line_width(9); col(ctx, '#16110e'); ctx.stroke()
    ctx.move_to(-68, -24); ctx.curve_to(-76, -108, 76, -108, 68, -24)
    ctx.curve_to(60, -60, 20, -72, -10, -68); ctx.curve_to(-40, -64, -60, -52, -68, -24); fill_stroke(ctx, '#1d1714', 6)
    for k in range(4):
        ctx.move_to(-40+k*20, -88+k*3); ctx.curve_to(-6+k*18, -100, 30+k*12, -94, 54, -74+k*4); ctx.set_line_width(3); col(ctx, '#5a4c44'); ctx.stroke()
    ctx.restore()

# ====================================================================== ОХРАНА
def draw_guard(ctx, x, floor, st={}):
    hip = np.array([x, floor - 352 + st.get('drop', 0)])
    sh, u, n = frame_of(hip, st.get('lean', 0), 330)
    feet = [(x - 58, floor), (x + 58, floor)]
    legs(ctx, hip, feet, 172, '#3b4150', 80, 46, lambda c, a, b, s: boot(c, a, b, s), weight=0)
    neck(ctx, sh, u, n, 34, SK_GRD)
    bt = [hip - n*112, hip + n*112, sh + n*124, sh - n*124]
    body_shade(ctx, bt, '#263347')
    poly(ctx, [sh - n*44 + u*2, sh + n*44 + u*2, sh + n*34 + u*30, sh - n*34 + u*30], '#1a2433', 5)
    ctx.move_to(*hip); ctx.line_to(*sh); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    for sx in (-1, 1):
        q = sh + n*sx*104 - u*8; rrect(ctx, q[0]-30, q[1]-11, 60, 22, 6); fill_stroke(ctx, '#151d29', 4)
        pk = sh - u*150 + n*sx*60; rrect(ctx, pk[0]-34, pk[1]-26, 68, 56, 6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
        ctx.move_to(pk[0]-34, pk[1]-8); ctx.line_to(pk[0]+34, pk[1]-8); ctx.stroke()
    p = sh - u*92 + n*-58; rrect(ctx, p[0]-50, p[1]-20, 100, 38, 8); fill_stroke(ctx, '#e3b23c', 4)
    setfont(ctx, 22); t = 'ОХРАНА'; tw = ctx.text_extents(t).x_advance; ctx.move_to(p[0]-tw/2, p[1]+8); col(ctx, '#1a1412'); ctx.show_text(t)
    r = sh - u*90 + n*60; rrect(ctx, r[0]-18, r[1]-30, 36, 62, 6); fill_stroke(ctx, '#2a2a2e', 4)
    ctx.move_to(r[0]+10, r[1]-30); ctx.line_to(r[0]+10, r[1]-60); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    ctx.move_to(r[0]-10, r[1]-30); ctx.curve_to(r[0]-40, r[1]-80, sh[0]+30, sh[1]+10, sh[0]+20, sh[1]+20); ctx.set_line_width(4); col(ctx, '#121212'); ctx.stroke()
    path(ctx, [hip - n*114 + u*14, hip + n*114 + u*14, hip + n*114 + u*42, hip - n*114 + u*42]); fill_stroke(ctx, '#121212', 5)
    b = hip + u*28; rrect(ctx, b[0]-22, b[1]-14, 44, 28, 4); fill_stroke(ctx, '#a9b0b8', 4)
    # baton on the hip
    ctx.save(); ctx.translate(*(hip + n*120 + u*10)); ctx.rotate(0.12)
    rrect(ctx, -10, 0, 20, 170, 9); fill_stroke(ctx, '#151515', 5); ctx.restore()
    # thumbs hooked in the belt
    sL, sR = sh - n*112, sh + n*112
    eL, hL = ik(sL, hip - n*70 + u*32, 176, 168, 1)
    ph = st.get('phone', False)
    eR, hR = ik(sR, hip + n*70 + u*32 if not ph else sh + n*80 + u*70, 176, 168, -1)
    tube(ctx, [sL, eL, hL], 64, '#263347'); tube(ctx, [sR, eR, hR], 64, '#263347')
    hand(ctx, hL, -0.4, 32)
    if ph:
        ctx.save(); ctx.translate(hR[0]-14, hR[1]-30); ctx.rotate(-0.2); rrect(ctx, -22, -46, 44, 92, 8); fill_stroke(ctx, '#1d1f26', 5); ctx.restore()
        hand(ctx, hR, 2.2, 32)
    else: hand(ctx, hR, math.pi + 0.4, 32)
    head = sh + u*112
    ctx.save(); ctx.translate(*head); ctx.rotate(math.radians(2 + st.get('tilt', 0)))
    head_base(ctx, 74, 86, SK_GRD, 0.85)
    face(ctx, dict(er=16, ex=26, ey=-4, iris='#3a2c26', lid=0.34, lashes=False, bags=True, bw=11, bc='#1a1412', my=56, mk=0.8, blush=False),
         F(**{**dict(look=(-0.4, 0.2), mouth='F', brow=1.1, squint=0.15), **st.get('face', {})}))
    ctx.move_to(-38, 40); ctx.curve_to(-22, 22, 22, 22, 38, 40); ctx.curve_to(26, 50, 8, 44, 0, 40); ctx.curve_to(-8, 44, -26, 50, -38, 40)
    fill_stroke(ctx, '#3a2a22', 5)
    ctx.move_to(-74, -40); ctx.curve_to(-76, -114, 76, -114, 74, -40); ctx.close_path(); body_shade(ctx, [(-74, -40), (-60, -100), (60, -100), (74, -40)], '#1f2a3a')
    poly(ctx, [(-78, -40), (78, -40), (108, -24), (-64, -24)], '#151d29', 6)
    rrect(ctx, -24, -90, 48, 32, 6); fill_stroke(ctx, '#e3b23c', 4)
    ctx.restore()

def lineup(out='Podrabotka characters v2.png'):
    Wd, Hd = 2400, 1500
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, Hd); g.add_color_stop_rgb(0, *hx('#2b2d3a')); g.add_color_stop_rgb(1, *hx('#171820'))
    ctx.rectangle(0, 0, Wd, Hd); ctx.set_source(g); ctx.fill()
    for xx in range(0, Wd, 80):
        ctx.move_to(xx, 0); ctx.line_to(xx, Hd); ctx.set_line_width(1); col(ctx, '#ffffff', 0.04); ctx.stroke()
    floor = 1330
    ctx.move_to(0, floor+6); ctx.line_to(Wd, floor+6); ctx.set_line_width(3); col(ctx, '#ffffff', 0.15); ctx.stroke()
    setfont(ctx, 58); t = 'ПОДРАБОТКА · ГЕРОИ'; ctx.move_to(Wd/2 - ctx.text_extents(t).x_advance/2, 110); col(ctx, '#ffffff'); ctx.show_text(t)
    cast = [(380, draw_hero, 'ТЫ', '16 лет · новичок на складе', '#5fae8f'),
            (950, draw_timur, 'ТИМУР', 'лучший друг · хочет уйти', '#ff7a1a'),
            (1500, draw_artur, 'АРТУР', 'начальник склада · «лучший босс»', '#e3b23c'),
            (2060, draw_guard, 'ОХРАНА', 'на проходной · брат Артура', '#6b8fd6')]
    for x, fn, name, sub, c in cast:
        contact_shadow(ctx, x, floor - 2, 150, 0.4)
        fn(ctx, x, floor)
        chip(ctx, name, x, 205, 40, c)
        setfont(ctx, 30); tw = ctx.text_extents(sub).x_advance
        ctx.move_to(x - tw/2, floor + 90); col(ctx, '#c9cbd6'); ctx.show_text(sub)
    surf.write_to_png(out)

if __name__ == '__main__':
    lineup(); print('ok')
