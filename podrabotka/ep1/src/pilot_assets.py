"""Character line-up + three backgrounds for the pilot "ПОДРАБОТКА"."""
import cairo, math, random, numpy as np
from scene2 import (OUT, SKIN, hx, col, rot, ik, path, fill_stroke, poly, ellipse_path, ellipse, rrect, tube,
                    seg_angle, setfont, chip, vignette)
from scene3 import hand, face, legs, frame_of, contact_shadow

SK2 = '#c98f68'   # warmer skin tone

# ------------------------------------------------------------------ characters
def person(ctx, x, floor, sp):
    """Generic standing character in the house style. sp holds all design choices."""
    s = sp.get('scale', 1)
    ctx.save(); ctx.translate(x, floor); ctx.scale(s, s); ctx.translate(-x, -floor)
    contact_shadow(ctx, x, floor-2, 130)
    hip = np.array([x, floor - sp['leg'] - 10])
    sh, u, n = frame_of(hip, sp.get('lean', 0), sp['torso'])
    sw, hw = sp['shw'], sp['hipw']
    sL, sR = sh - n*(sw-10), sh + n*(sw-10)
    eL, hL = ik(sL, sh + np.array(sp['hL']), sp['arm'][0], sp['arm'][1], 1)
    eR, hR = ik(sR, sh + np.array(sp['hR']), sp['arm'][0], sp['arm'][1], -1)
    legs(ctx, hip, [(x-sp['feet'], floor), (x+sp['feet'], floor)], sp['leg']/2+6, sp['pants'], sp['pants_hi'],
         sp['shoes'], sp['legw'], sp['feet']-6)
    body = [hip - n*hw, hip + n*hw, sh + n*sw, sh - n*sw]
    poly(ctx, body, sp['top'])
    sp['torso_fx'](ctx, hip, sh, u, n, sp)
    head = sh + u*sp['neck']
    ctx.save(); ctx.translate(*head)
    sp['head_fx'](ctx, sp)
    ctx.restore()
    tube(ctx, [sL, eL, hL], sp['armw'], sp['sleeve'], sp['sleeve_hi']); hand(ctx, hL, seg_angle(eL, hL), sp['handr'], sp.get('handL', 'fist'))
    tube(ctx, [sR, eR, hR], sp['armw'], sp['sleeve'], sp['sleeve_hi'])
    if sp.get('prop'): sp['prop'](ctx, hR)
    hand(ctx, hR, seg_angle(eR, hR), sp['handr'], sp.get('handR', 'fist'))
    ctx.restore()

def head_base(ctx, rx, ry, skin, ears=True):
    if ears:
        for sx in (-1, 1): ellipse(ctx, sx*(rx-2), 6, 11, 17, skin, 5)
    ctx.move_to(-rx, -34); ctx.curve_to(-rx-2, -ry-6, rx+2, -ry-6, rx, -34)
    ctx.curve_to(rx, 30, rx*0.66, ry-6, 0, ry); ctx.curve_to(-rx*0.66, ry-6, -rx, 30, -rx, -34)
    fill_stroke(ctx, skin, 6)

def S(look=(0.15, 0.1), mouth='X', brow=0.0, **kw):
    d = dict(look=look, blink=0, mouth=mouth, brow=brow); d.update(kw); return d

# --- Ты (hero, 16) ---
HERO_FACE = dict(er=20, ex=23, ey=-8, iris='#6b4a32', lid=0.12, lashes=False, bags=False,
                 bw=6, bc='#2a1d16', my=44, mk=0.85, blush=True)
def hero_head(ctx, sp):
    global SKIN
    head_base(ctx, 56, 76, SKIN)
    face(ctx, HERO_FACE, S(mouth='X', brow=-0.5))
    # messy black hair with spikes
    ctx.move_to(-62, -18)
    pts = [(-70, -60), (-52, -96), (-30, -86), (-14, -108), (6, -90), (26, -106), (40, -84), (62, -88), (66, -44), (60, -18)]
    for p in pts: ctx.line_to(*p)
    ctx.curve_to(40, -40, 10, -30, -10, -46); ctx.curve_to(-30, -34, -50, -30, -62, -18)
    fill_stroke(ctx, '#1f1b24', 6)
    ctx.move_to(-30, -76); ctx.curve_to(-10, -86, 16, -86, 34, -78); ctx.set_line_width(5); col(ctx, '#3d3848'); ctx.stroke()

def hoodie_fx(ctx, hip, sh, u, n, sp):
    # hood behind neck, pocket, drawstrings, cuff band
    poly(ctx, [sh - n*58 + u*4, sh + n*58 + u*4, sh + n*40 + u*40, sh - n*40 + u*40], '#2f6b55', 6)
    p0 = hip + u*40
    poly(ctx, [p0 - n*62, p0 + n*62, p0 + n*50 + u*90, p0 - n*50 + u*90], '#2a604c', 5)
    for sx in (-1, 1):
        a = sh + n*sx*16 + u*10; b = a - u*95
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(4); col(ctx, '#f1ece4'); ctx.stroke()
        ctx.arc(b[0], b[1], 5, 0, 2*math.pi); fill_stroke(ctx, '#f1ece4', 3)
        ctx.move_to(*(hip + n*sx*80 + u*30)); ctx.line_to(*(sh + n*sx*86 - u*30)); ctx.set_line_width(8); col(ctx, '#4f9a7d', 0.55); ctx.stroke()
    path(ctx, [hip - n*86, hip + n*86, hip + n*86 + u*24, hip - n*86 + u*24]); col(ctx, '#285a47'); ctx.fill()
    ctx.move_to(*(hip - n*84 + u*24)); ctx.line_to(*(hip + n*84 + u*24)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()

HERO = dict(leg=380, torso=300, neck=96, shw=88, hipw=86, arm=(158, 150), armw=46, legw=60, feet=36,
            hL=(-100, 300), hR=(100, 300), handr=26,
            top='#36775f', sleeve='#36775f', sleeve_hi='#5fae8f', pants='#5f7fa8', pants_hi='#86a3c8', shoes='#f1efe9',
            torso_fx=hoodie_fx, head_fx=hero_head)

# --- Тимур (friend) ---
TIM_FACE = dict(er=19, ex=23, ey=-6, iris='#3b2a22', lid=0.15, lashes=False, bags=False,
                bw=7, bc='#1d1410', my=46, mk=0.9, blush=False)
def timur_head(ctx, sp):
    head_base(ctx, 58, 78, SK2)
    face(ctx, TIM_FACE, S(mouth='E', brow=-0.2, look=(-0.3, 0.1)))
    # curly hair: overlapping circles
    for cx, cy, r in [(-50, -46, 22), (-30, -70, 24), (-4, -80, 25), (22, -76, 24), (46, -58, 22), (58, -32, 16), (-60, -24, 15)]:
        ellipse(ctx, cx, cy, r, r, '#231915', 5)
    ctx.move_to(-56, -30); ctx.curve_to(-30, -54, 30, -54, 56, -30); ctx.line_to(56, -60); ctx.line_to(-56, -60); ctx.close_path()
    col(ctx, '#231915'); ctx.fill()

def vest_fx(ctx, hip, sh, u, n, sp):
    poly(ctx, [sh - n*30 + u*2, sh + n*30 + u*2, sh + n*22 + u*30, sh - n*22 + u*30], '#8a8f99', 5)
    for sx in (-1, 1):
        poly(ctx, [hip + n*sx*8, hip + n*sx*84, sh + n*sx*80 - u*10, sh + n*sx*30], '#ff7a1a', 6)
        a, b = hip + n*sx*12 + u*150, hip + n*sx*80 + u*150
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(14); col(ctx, '#e8edf2'); ctx.stroke()
        a, b = hip + n*sx*12 + u*80, hip + n*sx*80 + u*80
        ctx.move_to(*a); ctx.line_to(*b); ctx.set_line_width(14); col(ctx, '#e8edf2'); ctx.stroke()
    ctx.move_to(*(hip + u*0)); ctx.line_to(*(sh + u*-6)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()

TIMUR = dict(leg=372, torso=296, neck=98, shw=86, hipw=84, arm=(156, 150), armw=46, legw=62, feet=38,
             hL=(-102, 296), hR=(118, 270), handr=26,
             top='#7c818c', sleeve='#7c818c', sleeve_hi='#a2a7b1', pants='#2e3240', pants_hi='#4d5266', shoes='#d0402e',
             torso_fx=vest_fx, head_fx=timur_head)

# --- Артур (boss) ---
ART_FACE = dict(er=18, ex=25, ey=-8, iris='#2e2420', lid=0.38, lashes=False, bags=False,
                bw=8, bc='#16110e', my=50, mk=0.9, blush=False)
def artur_head(ctx, sp):
    head_base(ctx, 66, 84, '#e2b48f')
    # stubble beard
    ctx.move_to(-62, 20); ctx.curve_to(-56, 92, 56, 92, 62, 20); ctx.curve_to(40, 62, -40, 62, -62, 20)
    col(ctx, '#2a1f1a', 0.45); ctx.fill()
    face(ctx, ART_FACE, S(mouth='S', brow=0.7, look=(0.25, 0.05)))
    # slicked-back hair with shine
    ctx.move_to(-66, -26); ctx.curve_to(-74, -104, 74, -104, 66, -26)
    ctx.curve_to(58, -60, 20, -70, -10, -66); ctx.curve_to(-40, -62, -58, -50, -66, -26)
    fill_stroke(ctx, '#1d1714', 6)
    for k in range(3):
        ctx.move_to(-30+k*18, -88+k*2); ctx.curve_to(0+k*18, -96, 30+k*14, -92, 48, -76+k*4); ctx.set_line_width(3); col(ctx, '#4a3e38'); ctx.stroke()

def shirt_fx(ctx, hip, sh, u, n, sp):
    # open collar, gold chain, belt with buckle, chest pocket
    poly(ctx, [sh - n*34, sh + n*34, sh + n*10 - u*70, sh - n*10 - u*70], '#e2b48f', 5)
    for sx in (-1, 1):
        poly(ctx, [sh + n*sx*8 - u*60, sh + n*sx*38, sh + n*sx*60 - u*24], '#f4f1ea', 5)
    c = sh - u*30
    ctx.arc(c[0], c[1]+6, 26, 0.25*math.pi, 0.75*math.pi); ctx.set_line_width(6); col(ctx, '#e3b23c'); ctx.stroke()
    ctx.arc(c[0], c[1]+6, 26, 0.25*math.pi, 0.75*math.pi); ctx.set_line_width(2); col(ctx, '#8a6a1a'); ctx.stroke()
    for k in range(1, 5):
        p = sh - u*(60 + k*48); ctx.arc(p[0], p[1], 4, 0, 2*math.pi); fill_stroke(ctx, '#d9d4c8', 2.5)
    path(ctx, [hip - n*92 + u*12, hip + n*92 + u*12, hip + n*92 + u*36, hip - n*92 + u*36]); fill_stroke(ctx, '#2a2320', 5)
    b = hip + u*24; rrect(ctx, b[0]-20, b[1]-14, 40, 28, 5); fill_stroke(ctx, '#e3b23c', 4)
    p = sh - u*90 + n*-50; rrect(ctx, p[0]-22, p[1]-18, 44, 40, 6); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()

def key_prop(ctx, h):
    ctx.save(); ctx.translate(h[0]+6, h[1]-40); ctx.rotate(0.25)
    ellipse(ctx, 0, 0, 14, 14, '#d7b24a', 5); ctx.rectangle(-4, 10, 8, 40); fill_stroke(ctx, '#d7b24a', 4)
    ctx.rectangle(4, 36, 10, 6); fill_stroke(ctx, '#d7b24a', 3); ctx.restore()

ARTUR = dict(leg=360, torso=320, neck=106, shw=100, hipw=100, arm=(166, 160), armw=54, legw=70, feet=42,
             hL=(-118, 314), hR=(70, 170), handr=30, lean=-2,
             top='#f4f1ea', sleeve='#f4f1ea', sleeve_hi='#ffffff', pants='#3a3436', pants_hi='#5c5456', shoes='#1d1a1c',
             torso_fx=shirt_fx, head_fx=artur_head, prop=key_prop)

# --- Охранник (Artur's brother) ---
GRD_FACE = dict(er=16, ex=24, ey=-4, iris='#3a2c26', lid=0.3, lashes=False, bags=True,
                bw=10, bc='#1a1412', my=54, mk=0.8, blush=False)
def guard_head(ctx, sp):
    head_base(ctx, 70, 84, '#dcae8a')
    face(ctx, GRD_FACE, S(mouth='F', brow=0.9, look=(-0.2, 0.15)))
    # thick moustache
    ctx.move_to(-34, 40); ctx.curve_to(-20, 26, 20, 26, 34, 40); ctx.curve_to(20, 46, -20, 46, -34, 40)
    fill_stroke(ctx, '#3a2a22', 5)
    # buzz cut + cap
    ctx.move_to(-70, -40); ctx.curve_to(-72, -110, 72, -110, 70, -40); ctx.close_path(); fill_stroke(ctx, '#1f2a3a', 6)
    poly(ctx, [(-74, -40), (74, -40), (100, -26), (-60, -26)], '#151d29', 6)
    rrect(ctx, -22, -86, 44, 30, 6); fill_stroke(ctx, '#e3b23c', 4)

def guard_fx(ctx, hip, sh, u, n, sp):
    poly(ctx, [sh - n*40 + u*2, sh + n*40 + u*2, sh + n*30 + u*30, sh - n*30 + u*30], '#1a2433', 5)
    ctx.move_to(*(hip)); ctx.line_to(*(sh)); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
    p = sh - u*90 + n*-52
    rrect(ctx, p[0]-44, p[1]-20, 88, 38, 8); fill_stroke(ctx, '#e3b23c', 4)
    setfont(ctx, 20); t = 'ОХРАНА'; tw = ctx.text_extents(t).x_advance
    ctx.move_to(p[0]-tw/2, p[1]+7); col(ctx, '#1a1412'); ctx.show_text(t)
    for sx in (-1, 1):
        q = sh + n*sx*96 - u*10; rrect(ctx, q[0]-24, q[1]-10, 48, 20, 6); fill_stroke(ctx, '#151d29', 4)
    q = sh - u*100 + n*50; ctx.move_to(q[0], q[1]); ctx.line_to(q[0]+14, q[1]+60); ctx.set_line_width(6); col(ctx, '#222222'); ctx.stroke()
    rrect(ctx, q[0]-4, q[1]+52, 34, 56, 6); fill_stroke(ctx, '#2a2a2e', 4)   # radio
    path(ctx, [hip - n*104 + u*12, hip + n*104 + u*12, hip + n*104 + u*38, hip - n*104 + u*38]); fill_stroke(ctx, '#121212', 5)

GUARD = dict(leg=372, torso=330, neck=110, shw=112, hipw=106, arm=(172, 166), armw=62, legw=74, feet=44,
             hL=(-128, 300), hR=(128, 300), handr=32,
             top='#263347', sleeve='#263347', sleeve_hi='#41557a', pants='#3b4150', pants_hi='#5a6174', shoes='#141414',
             torso_fx=guard_fx, head_fx=guard_head)

def lineup():
    Wd, Hd = 2400, 1500
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, Wd, Hd); ctx = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, Hd); g.add_color_stop_rgb(0, *hx('#2b2d3a')); g.add_color_stop_rgb(1, *hx('#171820'))
    ctx.rectangle(0, 0, Wd, Hd); ctx.set_source(g); ctx.fill()
    for xx in range(0, Wd, 80):
        ctx.move_to(xx, 0); ctx.line_to(xx, Hd); ctx.set_line_width(1); col(ctx, '#ffffff', 0.04); ctx.stroke()
    floor = 1330
    ctx.move_to(0, floor+6); ctx.line_to(Wd, floor+6); ctx.set_line_width(3); col(ctx, '#ffffff', 0.15); ctx.stroke()
    setfont(ctx, 58); t = 'ПОДРАБОТКА · ГЕРОИ'; ctx.move_to(Wd/2 - ctx.text_extents(t).x_advance/2, 110); col(ctx, '#ffffff'); ctx.show_text(t)
    cast = [(380, HERO, 'ТЫ', '16 лет · новичок на складе', '#5fae8f'),
            (960, TIMUR, 'ТИМУР', 'лучший друг · хочет уйти', '#ff7a1a'),
            (1520, ARTUR, 'АРТУР', 'начальник склада · «лучший босс»', '#e3b23c'),
            (2060, GUARD, 'ОХРАНА', 'на проходной · брат Артура', '#6b8fd6')]
    for x, sp, name, sub, c in cast:
        person(ctx, x, floor, sp)
        chip(ctx, name, x, 205, 40, c)
        setfont(ctx, 30); tw = ctx.text_extents(sub).x_advance
        ctx.move_to(x - tw/2, floor + 90); col(ctx, '#c9cbd6'); ctx.show_text(sub)
    surf.write_to_png('pilot_characters.png')

# ------------------------------------------------------------------ backgrounds
W, H = 1080, 1920
def canvas():
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); return s, cairo.Context(s)

def dust(ctx, n=50, seed=1, region=(0, 0, W, H), a=0.22):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(region[0], region[2]); y = rnd.uniform(region[1], region[3]); r = rnd.uniform(1.5, 4)
        ctx.arc(x, y, r, 0, 2*math.pi); col(ctx, '#ffffff', a); ctx.fill()

def box(ctx, x, y, w, h, c='#c89a62'):
    rrect(ctx, x, y, w, h, 4); fill_stroke(ctx, c, 5)
    ctx.move_to(x+w*0.5, y); ctx.line_to(x+w*0.5, y+h*0.35); ctx.set_line_width(8); col(ctx, '#e2c48e'); ctx.stroke()
    ctx.rectangle(x+w*0.12, y+h*0.55, w*0.3, h*0.22); col(ctx, '#f4efe4'); ctx.fill()

def warehouse(finish=True):
    s, ctx = canvas(); FL = 1560
    g = cairo.LinearGradient(0, 0, 0, FL); g.add_color_stop_rgb(0, *hx('#3c4250')); g.add_color_stop_rgb(1, *hx('#5b6270'))
    ctx.rectangle(0, 0, W, FL); ctx.set_source(g); ctx.fill()
    # corrugated wall panels
    for xx in range(0, W, 46):
        ctx.move_to(xx, 260); ctx.line_to(xx, FL); ctx.set_line_width(3); col(ctx, '#2f3440', 0.6); ctx.stroke()
    # roof trusses
    for k in range(4):
        y = 90 + k*30; ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(6); col(ctx, '#2a2e38'); ctx.stroke()
    for xx in range(0, W+100, 120):
        ctx.move_to(xx, 90); ctx.line_to(xx+60, 180); ctx.line_to(xx+120, 90); ctx.set_line_width(5); col(ctx, '#2a2e38'); ctx.stroke()
    # big racks (two, left and right), orange beams, blue uprights
    for rx0, rx1 in ((-40, 380), (700, 1120)):
        for lv, y in enumerate((560, 860, 1160, 1460)):
            for bx in range(rx0+20, rx1-40, 130):
                hh = 150 + (bx % 3)*30
                box(ctx, bx, y-hh, 112, hh, ['#c89a62', '#b8874f', '#d2a873'][(bx//130 + lv) % 3])
            ctx.rectangle(rx0, y, rx1-rx0, 26); fill_stroke(ctx, '#f07b22', 5)
        for ux in (rx0+6, (rx0+rx1)//2, rx1-30):
            ctx.rectangle(ux, 300, 26, FL-300); fill_stroke(ctx, '#2f63b8', 5)
            for yy in range(320, FL, 40):
                ctx.arc(ux+13, yy, 4, 0, 2*math.pi); col(ctx, '#1b3a6e'); ctx.fill()
    # back wall sign
    rrect(ctx, 395, 360, 310, 90, 10); fill_stroke(ctx, '#f2c230', 6)
    setfont(ctx, 46); t = 'СКЛАД №3'; ctx.move_to(550 - ctx.text_extents(t).x_advance/2, 422); col(ctx, OUT); ctx.show_text(t)
    rrect(ctx, 440, 520, 220, 120, 8); fill_stroke(ctx, '#f4f1ea', 5)
    setfont(ctx, 22)
    for i, t in enumerate(('ПОСТОРОННИМ', 'ВХОД', 'ВОСПРЕЩЁН')):
        ctx.move_to(550 - ctx.text_extents(t).x_advance/2, 560 + i*28); col(ctx, '#c0302a'); ctx.show_text(t)
    # roller door in the middle back
    ctx.rectangle(420, 700, 260, FL-700); fill_stroke(ctx, '#7d8593', 6)
    for yy in range(730, FL, 34):
        ctx.move_to(424, yy); ctx.line_to(676, yy); ctx.set_line_width(3); col(ctx, '#5d6573'); ctx.stroke()
    # floor: concrete + yellow safety lines + perspective
    g = cairo.LinearGradient(0, FL, 0, H); g.add_color_stop_rgb(0, *hx('#8c9097')); g.add_color_stop_rgb(1, *hx('#6d7178'))
    ctx.rectangle(0, FL, W, H-FL); ctx.set_source(g); ctx.fill()
    ctx.move_to(0, FL); ctx.line_to(W, FL); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    for x0, x1 in ((400, 200), (700, 900)):
        ctx.move_to(x0, FL); ctx.line_to(x1, H); ctx.set_line_width(16); col(ctx, '#f2c230'); ctx.stroke()
    for k in range(5):
        y = FL + 40 + k*70; ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(2); col(ctx, '#7a7e85'); ctx.stroke()
    # pallet with wrapped boxes + pallet jack
    ctx.rectangle(120, 1640, 300, 34); fill_stroke(ctx, '#a57843', 5)
    for k in range(3): box(ctx, 130 + k*96, 1500, 90, 140)
    rrect(ctx, 125, 1495, 290, 150, 8); col(ctx, '#ffffff', 0.18); ctx.fill_preserve(); ctx.set_line_width(3); col(ctx, '#ffffff', 0.4); ctx.stroke()
    poly(ctx, [(720, 1700), (980, 1700), (980, 1730), (720, 1730)], '#d43b30')
    ctx.move_to(960, 1700); ctx.line_to(1010, 1560); ctx.set_line_width(14); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(8); col(ctx, '#d43b30'); ctx.stroke()
    ellipse(ctx, 750, 1742, 14, 14, '#222222', 4); ellipse(ctx, 950, 1742, 14, 14, '#222222', 4)
    # industrial lamps + light cones
    for lx in (200, 550, 900):
        ctx.move_to(lx, 140); ctx.line_to(lx, 230); ctx.set_line_width(4); col(ctx, OUT); ctx.stroke()
        poly(ctx, [(lx-30, 230), (lx+30, 230), (lx+70, 280), (lx-70, 280)], '#4b505c', 5)
        ellipse(ctx, lx, 284, 40, 8, '#fff6d6', 0)
        ctx.move_to(lx-60, 284); ctx.line_to(lx+60, 284); ctx.line_to(lx+260, FL+120); ctx.line_to(lx-260, FL+120); ctx.close_path()
        col(ctx, '#fff4cf', 0.07); ctx.fill()
    dust(ctx, 70, 3)
    if not finish: return s, ctx
    vignette(ctx)
    chip(ctx, 'СКЛАД · 19:58', W/2, 225, 38, '#f2c230')
    s.write_to_png('bg_warehouse.png')

def office(finish=True):
    s, ctx = canvas(); FL = 1560
    col(ctx, '#e7dcc4'); ctx.rectangle(0, 0, W, FL); ctx.fill()
    # wood panelling lower wall
    ctx.rectangle(0, 1050, W, FL-1050); fill_stroke(ctx, '#7a4e30', 5)
    for xx in range(0, W, 150):
        rrect(ctx, xx+16, 1080, 118, FL-1120, 6); ctx.set_line_width(4); col(ctx, '#5f3a22'); ctx.stroke()
    ctx.rectangle(0, 1040, W, 18); fill_stroke(ctx, '#5f3a22', 4)
    # ceiling strip + fluorescent panel
    col(ctx, '#d9cfb8'); ctx.rectangle(0, 0, W, 230); ctx.fill()
    ctx.move_to(0, 230); ctx.line_to(W, 230); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 360, 120, 360, 50, 8); fill_stroke(ctx, '#fbf7ea', 5)
    # window with blinds (evening)
    ctx.rectangle(80, 380, 360, 440); g = cairo.LinearGradient(0, 380, 0, 820)
    g.add_color_stop_rgb(0, *hx('#f08a5d')); g.add_color_stop_rgb(1, *hx('#6b4f8a')); ctx.set_source(g); ctx.fill()
    for yy in range(390, 820, 28):
        ctx.move_to(84, yy); ctx.line_to(436, yy); ctx.set_line_width(9); col(ctx, '#efe7d6', 0.9); ctx.stroke()
    ctx.rectangle(80, 380, 360, 440); ctx.set_line_width(14); col(ctx, '#f4efe4'); ctx.stroke()
    ctx.rectangle(72, 372, 376, 456); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    # certificate + calendar + clock
    ctx.rectangle(560, 400, 200, 150); fill_stroke(ctx, '#f6f0df', 6)
    ctx.rectangle(574, 414, 172, 122); ctx.set_line_width(4); col(ctx, '#c9a23c'); ctx.stroke()
    setfont(ctx, 20)
    for i, t in enumerate(('ЛУЧШИЙ', 'СКЛАД 2025')):
        ctx.move_to(660 - ctx.text_extents(t).x_advance/2, 466 + i*28); col(ctx, '#b8322a'); ctx.show_text(t)
    ctx.rectangle(820, 380, 180, 220); fill_stroke(ctx, '#ffffff', 6)
    ctx.rectangle(820, 380, 180, 50); fill_stroke(ctx, '#d43b30', 6)
    setfont(ctx, 26); t = 'ИЮЛЬ'; ctx.move_to(910 - ctx.text_extents(t).x_advance/2, 415); col(ctx, '#ffffff'); ctx.show_text(t)
    for r in range(4):
        for c in range(5):
            ctx.arc(845 + c*32, 460 + r*36, 6, 0, 2*math.pi); col(ctx, '#c6c0b6'); ctx.fill()
    ctx.move_to(855+4*32-10, 460+3*36-10); ctx.line_to(855+4*32+10, 460+3*36+10); ctx.set_line_width(4); col(ctx, '#d43b30'); ctx.stroke()
    ellipse(ctx, 660, 700, 62, 62, '#fbf7ea', 7)
    ctx.move_to(660, 700); ctx.line_to(660, 652); ctx.move_to(660, 700); ctx.line_to(660, 670); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    ctx.move_to(660, 700); ctx.line_to(660, 650); ctx.set_line_width(4); ctx.stroke()
    # coat hook with leather jacket
    ctx.rectangle(470, 860, 70, 14); fill_stroke(ctx, '#5f3a22', 4)
    poly(ctx, [(470, 880), (540, 880), (568, 1180), (440, 1180)], '#2a2422', 6)
    rrect(ctx, 430, 930, 220, 260, 30); fill_stroke(ctx, '#1f1f24', 6)   # chair behind the desk
    # desk
    poly(ctx, [(120, 1180), (960, 1180), (1000, 1250), (80, 1250)], '#8a5838', 6)
    ctx.rectangle(110, 1250, 860, 260); fill_stroke(ctx, '#7a4c2c', 6)
    for xx in (160, 560):
        rrect(ctx, xx, 1290, 360, 90, 6); ctx.set_line_width(4); col(ctx, '#5f3a22'); ctx.stroke()
        rrect(ctx, xx+150, 1326, 60, 14, 6); fill_stroke(ctx, '#d8b36a', 3)
    # laptop, papers, energy cans, envelope stack
    poly(ctx, [(300, 1180), (520, 1180), (500, 1040), (320, 1040)], '#3a3d48')
    poly(ctx, [(330, 1052), (490, 1052), (506, 1166), (314, 1166)], '#9fd4ff', 4)
    poly(ctx, [(270, 1178), (550, 1178), (560, 1196), (260, 1196)], '#2b2d36', 5)
    for k, c in enumerate(('#2ec27e', '#2ec27e', '#3a86ff')):
        rrect(ctx, 620 + k*44, 1110, 36, 74, 8); fill_stroke(ctx, c, 5)
        ctx.move_to(624 + k*44, 1134); ctx.line_to(652 + k*44, 1134); ctx.set_line_width(6); col(ctx, '#ffffff', 0.8); ctx.stroke()
    for k in range(5):
        poly(ctx, [(780, 1168 - k*10), (920, 1168 - k*10), (930, 1182 - k*10), (770, 1182 - k*10)], '#f1e6c8', 3)
    poly(ctx, [(150, 1176), (250, 1170), (258, 1184), (150, 1190)], '#ffffff', 3)
    # big safe on the right
    rrect(ctx, 760, 1260, 280, 300, 12); fill_stroke(ctx, '#6f7680', 7)
    rrect(ctx, 780, 1280, 240, 260, 8); fill_stroke(ctx, '#848c96', 5)
    ellipse(ctx, 880, 1400, 46, 46, '#c8ced6', 6); ellipse(ctx, 880, 1400, 14, 14, '#3a3f46', 4)
    for k in range(12):
        a = k/12*2*math.pi; ctx.move_to(880 + 36*math.cos(a), 1400 + 36*math.sin(a)); ctx.line_to(880 + 44*math.cos(a), 1400 + 44*math.sin(a))
        ctx.set_line_width(3); col(ctx, OUT); ctx.stroke()
    rrect(ctx, 960, 1360, 26, 80, 8); fill_stroke(ctx, '#c8ced6', 5)
    rrect(ctx, 830, 1480, 100, 20, 4); fill_stroke(ctx, '#c8ced6', 4)   # keyhole plate
    # floor: linoleum
    col(ctx, '#8a7a66'); ctx.rectangle(0, FL, W, H-FL); ctx.fill()
    for k in range(8):
        y = FL + 20 + k*48; ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(2); col(ctx, '#77695a'); ctx.stroke()
    ctx.move_to(0, FL); ctx.line_to(W, FL); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    contact_shadow(ctx, 900, FL+4, 170, 0.3)
    # warm desk-lamp glow
    g = cairo.RadialGradient(540, 1150, 50, 540, 1150, 700); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.18); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    dust(ctx, 40, 5)
    if not finish: return s, ctx
    vignette(ctx)
    chip(ctx, 'КАБИНЕТ АРТУРА · 20:00', W/2, 225, 38, '#e3b23c')
    s.write_to_png('bg_office.png')

def checkpoint(finish=True):
    s, ctx = canvas(); FL = 1560
    col(ctx, '#cfd6da'); ctx.rectangle(0, 0, W, FL); ctx.fill()
    ctx.rectangle(0, 1100, W, FL-1100); col(ctx, '#3f6f7a'); ctx.fill()    # painted lower wall
    ctx.move_to(0, 1100); ctx.line_to(W, 1100); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    col(ctx, '#bfc7cc'); ctx.rectangle(0, 0, W, 230); ctx.fill()
    ctx.move_to(0, 230); ctx.line_to(W, 230); ctx.set_line_width(5); col(ctx, OUT); ctx.stroke()
    for lx in (220, 760):
        rrect(ctx, lx, 120, 260, 44, 8); fill_stroke(ctx, '#f6fbff', 5)
    # exit door at the back with green sign
    ctx.rectangle(560, 560, 300, FL-560); fill_stroke(ctx, '#8c9aa3', 6)
    ctx.rectangle(590, 600, 240, 380); fill_stroke(ctx, '#2a3a44', 5)
    g = cairo.LinearGradient(590, 600, 830, 980); g.add_color_stop_rgba(0, 1, 1, 1, 0.25); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    ctx.rectangle(590, 600, 240, 380); ctx.set_source(g); ctx.fill()
    rrect(ctx, 800, 1150, 40, 14, 6); fill_stroke(ctx, '#c8ced6', 4)
    rrect(ctx, 600, 470, 220, 70, 8); fill_stroke(ctx, '#1f9d55', 5)
    setfont(ctx, 40); t = 'ВЫХОД'; ctx.move_to(710 - ctx.text_extents(t).x_advance/2, 520); col(ctx, '#ffffff'); ctx.show_text(t)
    # CCTV camera
    poly(ctx, [(940, 300), (1040, 330), (1030, 370), (930, 340)], '#e8ecef')
    ellipse(ctx, 934, 322, 12, 20, '#222222', 4); ctx.move_to(1030, 340); ctx.line_to(1080, 320); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
    ellipse(ctx, 1010, 338, 6, 6, '#e0302a', 0)
    # poster
    ctx.rectangle(80, 340, 250, 320); fill_stroke(ctx, '#ffffff', 6)
    ctx.rectangle(80, 340, 250, 70); fill_stroke(ctx, '#d43b30', 6)
    setfont(ctx, 26); t = 'ПРОПУСКНОЙ'; ctx.move_to(205 - ctx.text_extents(t).x_advance/2, 386); col(ctx, '#ffffff'); ctx.show_text(t)
    setfont(ctx, 22); t = 'РЕЖИМ'; ctx.move_to(205 - ctx.text_extents(t).x_advance/2, 440); col(ctx, OUT); ctx.show_text(t)
    for i in range(5):
        ctx.move_to(110, 482 + i*32); ctx.line_to(300 - (i % 2)*40, 482 + i*32); ctx.set_line_width(8); col(ctx, '#c2c8cc'); ctx.stroke()
    # guard booth (left) with glass window and monitor
    ctx.rectangle(-20, 720, 440, FL-720); fill_stroke(ctx, '#b9c2c8', 6)
    ctx.rectangle(20, 760, 360, 300); fill_stroke(ctx, '#2c3e4a', 6)
    rrect(ctx, 60, 800, 160, 110, 8); fill_stroke(ctx, '#1b1f24', 5)
    for k in range(4):
        cx, cy = 66 + (k % 2)*76, 806 + (k//2)*52
        ctx.rectangle(cx, cy, 72, 48); col(ctx, ['#5a7a86', '#4d6470', '#61808c', '#405a66'][k]); ctx.fill()
    ctx.move_to(20, 760); ctx.line_to(140, 1060); ctx.set_line_width(14); col(ctx, '#ffffff', 0.12); ctx.stroke()
    ctx.rectangle(-20, 1060, 440, 30); fill_stroke(ctx, '#8c969c', 5)
    rrect(ctx, 100, 680, 220, 64, 8); fill_stroke(ctx, '#1a2433', 5)
    setfont(ctx, 34); t = 'ОХРАНА'; ctx.move_to(210 - ctx.text_extents(t).x_advance/2, 724); col(ctx, '#e3b23c'); ctx.show_text(t)
    # turnstile (front right)
    poly(ctx, [(560, 1180), (700, 1180), (700, FL+40), (560, FL+40)], '#a9b3ba')
    rrect(ctx, 575, 1200, 110, 60, 8); fill_stroke(ctx, '#1b1f24', 5)
    ellipse(ctx, 605, 1230, 14, 14, '#e0302a', 4); ellipse(ctx, 655, 1230, 14, 14, '#3a4a40', 4)
    ellipse(ctx, 700, 1340, 26, 26, '#c8ced6', 6)
    for a in (-0.15, 2.0, 4.1):
        ctx.move_to(700, 1340); ctx.line_to(700 + 230*math.cos(a), 1340 + 70*math.sin(a))
        ctx.set_line_width(20); col(ctx, OUT); ctx.stroke_preserve(); ctx.set_line_width(12); col(ctx, '#dfe4e8'); ctx.stroke()
    poly(ctx, [(980, 1180), (1080, 1180), (1080, FL+40), (980, FL+40)], '#a9b3ba')
    # floor tiles
    col(ctx, '#b8b0a4'); ctx.rectangle(0, FL, W, H-FL); ctx.fill()
    for k in range(9):
        y = FL + k*45; ctx.move_to(0, y); ctx.line_to(W, y); ctx.set_line_width(3); col(ctx, '#9a9286'); ctx.stroke()
    for xx in range(-400, W+400, 120):
        ctx.move_to(540 + (xx-540)*0.55, FL); ctx.line_to(xx, H); ctx.set_line_width(3); col(ctx, '#9a9286'); ctx.stroke()
    ctx.move_to(0, FL); ctx.line_to(W, FL); ctx.set_line_width(6); col(ctx, OUT); ctx.stroke()
    contact_shadow(ctx, 630, FL+44, 120, 0.3)
    dust(ctx, 30, 9, a=0.15)
    if not finish: return s, ctx
    vignette(ctx)
    chip(ctx, 'ПРОХОДНАЯ · 20:07', W/2, 225, 38, '#6b8fd6')
    s.write_to_png('bg_checkpoint.png')

if __name__ == '__main__':
    lineup(); warehouse(); office(); checkpoint(); print('ok')
