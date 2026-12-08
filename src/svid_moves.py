"""Reel of every movement the «Свидетель» rig can do, on a plain background, with labels."""
import cairo, math, subprocess, random
from scene2 import col, ease, setfont, rrect, chip, OUT
import svid_chars as C

W, H, FPS = 1080, 1920, 30
FLOOR = 1500

def cl(x): return max(0.0, min(1.0, x))
def lerp(a, b, k): return a + (b - a)*k
def blink(t, per=3.1, off=0.0):
    d = (t + off) % per
    return [0.5, 1, 1, 0.5][int(d*30)] if d < 4/30 else 0
def br(t, off=0): return 3*math.sin((t + off)*2.7)
def person(ctx, fn, x, floor, st, s=1.0):
    ctx.save(); ctx.translate(x, floor); ctx.scale(s, s); ctx.translate(-x, -floor); fn(ctx, x, floor, st); ctx.restore()
SOS = lambda c, x, f, st: C.draw_sosed(c, x, f, st, night=False)
SOSN = lambda c, x, f, st: C.draw_sosed(c, x, f, st, night=True)
def text(ctx, t, x, y, size, c):
    setfont(ctx, size); tw = ctx.text_extents(t).x_advance; ctx.move_to(x - tw/2, y); col(ctx, c); ctx.show_text(t)

def bg(ctx):
    col(ctx, '#efe6d2'); ctx.paint()
    ctx.rectangle(0, FLOOR, W, H - FLOOR); col(ctx, '#ddd0b4'); ctx.fill()
    ctx.move_to(0, FLOOR); ctx.line_to(W, FLOOR); ctx.set_line_width(4); col(ctx, '#b9a888'); ctx.stroke()

def F(**k):
    d = dict(look=(0.1, 0.05), mouth='X', brow=0.0, blink=0); d.update(k); return d

# ------------------------------------------------------------------ segments (title, duration, fn(ctx, t, lt) -> sub-label)
def s_breath(ctx, t, lt):
    for i, (fn, x, s) in enumerate(((C.draw_ty, 170, 0.62), (SOS, 420, 0.62), (C.draw_mama, 680, 0.62), (C.draw_liza, 920, 0.62))):
        person(ctx, fn, x, FLOOR, dict(drop=br(t, i), tilt=2*math.sin(t*1.3 + i), face=F(blink=blink(t, 2.4, i*0.7), look=(0.1*math.sin(t + i), 0.05))), s)
    return 'стоят, дышат, моргают'

def s_look(ctx, t, lt):
    k = math.sin(lt*2.2)
    person(ctx, C.draw_ty, 330, FLOOR, dict(drop=br(t), tilt=-6*k, face=F(look=(k, 0.2*math.cos(lt*3)), blink=blink(t))), 1.0)
    person(ctx, C.draw_liza, 760, FLOOR, dict(drop=br(t, 1), tilt=6*k, face=F(look=(-k, 0.1), blink=blink(t, 2.7, 1))), 0.95)
    return 'смотрят по сторонам, голова за взглядом'

EMO = [('спокойно', F()), ('страх', F(brow=-1.2, pup=0.5, mouth='M')), ('шок', F(brow=-1.4, pup=0.4, mouth='O')),
       ('злость', F(brow=1.0, squint=0.35, mouth='F')), ('ухмылка', F(brow=0.4, squint=0.3, mouth='S')),
       ('радость', F(brow=-0.3, mouth='E')), ('крик', F(brow=-1.2, pup=0.6, mouth='A'))]
def s_emo(ctx, t, lt):
    i = min(int(lt/0.85), len(EMO) - 1); name, f = EMO[i]
    ctx.save(); ctx.translate(540, 1000); ctx.scale(1.9, 1.9); ctx.translate(-540, -1000)
    person(ctx, C.draw_ty, 540, 1560, dict(drop=br(t), tilt=-3, torch=False, face=f), 1.0); ctx.restore()
    return 'эмоции: ' + name

def s_talk(ctx, t, lt):
    m = 'AOEMAEXO'[int(lt*9) % 8]
    ctx.save(); ctx.translate(540, 1000); ctx.scale(1.8, 1.8); ctx.translate(-540, -1000)
    person(ctx, C.draw_mama, 360, 1560, dict(drop=br(t), tilt=3*math.sin(t*2), face=F(mouth=m, look=(0.5, 0), blink=blink(t, 2.2))), 1.0)
    person(ctx, C.draw_liza, 740, 1560, dict(drop=br(t, 1), face=F(mouth='M', look=(-0.6, 0), brow=-0.6, blink=blink(t, 2.9, 1))), 0.95)
    ctx.restore()
    return 'говорят: рот по громкости голоса'

def s_lean(ctx, t, lt):
    k = math.sin(lt*2.4)
    person(ctx, C.draw_ty, 300, FLOOR, dict(lean=12*k, tilt=10*k, face=F(look=(k*0.6, 0), blink=blink(t))), 1.0)
    person(ctx, SOS, 770, FLOOR, dict(lean=-8*k, tilt=-8*k, face=F(look=(-k*0.5, 0.1), squint=0.2, mouth='S')), 0.95)
    return 'наклон корпуса и головы'

def s_drop(ctx, t, lt):
    k = abs(math.sin(lt*3.2))
    person(ctx, C.draw_ty, 330, FLOOR, dict(drop=60*k, lean=8*k, face=F(brow=-1.0*k, pup=1 - 0.5*k, mouth='O' if k > 0.6 else 'X')), 1.0)
    u = ease(cl((lt % 1.2)/0.25), 'b')
    person(ctx, C.draw_liza, 760, FLOOR, dict(drop=-20*math.sin(u*math.pi), tilt=4*math.sin(lt*6), face=F(brow=-1.2, pup=0.5, mouth='O')), 0.95)
    return 'присед, пружина, вздрагивание'

def s_walk(ctx, t, lt):
    x1 = lerp(-120, 1200, lt/3.6); x2 = lerp(1250, -150, lt/3.6)
    person(ctx, C.draw_ty, x1, FLOOR, dict(walk=t*9, drop=abs(math.sin(t*9))*14, tilt=-4 + 4*math.sin(t*9), tR=(80 + 50*math.sin(t*9), 230), tL=(-80 - 50*math.sin(t*9), 240), face=F(look=(0.8, 0), blink=blink(t))), 0.9)
    person(ctx, C.draw_mama, x2, FLOOR - 40, dict(walk=t*8, wdir=-1, drop=abs(math.sin(t*8))*12, face=F(look=(-0.8, 0), blink=blink(t, 2.6))), 0.8)
    return 'ходьба в обе стороны'

ARMS = [('руки опущены', (-90, 250), (70, 250)), ('машет', (-90, 250), None), ('показывает', (-90, 250), (260, -40)),
        ('руки вверх', (-150, -260), (150, -260)), ('за голову', (-60, -180), (60, -180)), ('фонарик', (-90, 250), (70, 110))]
def s_arms(ctx, t, lt):
    i = min(int(lt/0.9), len(ARMS) - 1); name, L, R = ARMS[i]
    if R is None: R = (160 + 40*math.sin(lt*14), -230)
    person(ctx, C.draw_ty, 540, FLOOR, dict(drop=br(t), tL=L, tR=R, torch=(name == 'фонарик'),
                                            face=F(look=(0.3, -0.2), mouth='E' if name == 'машет' else 'X', blink=blink(t))), 1.15)
    return 'руки: ' + name

def soil(ctx, t, t0, x, y, n, seed):
    rnd = random.Random(seed); u = t - t0
    if u < 0 or u > 0.7: return
    for k in range(n):
        vx = rnd.uniform(-160, 160); vy = rnd.uniform(-420, -200)
        ctx.new_path(); ctx.arc(x + vx*u, y + vy*u + 900*u*u, rnd.uniform(4, 9), 0, 6.3); col(ctx, '#5a4030'); ctx.fill()
def s_dig(ctx, t, lt):
    ctx.new_path(); ctx.save(); ctx.translate(420, FLOOR); ctx.scale(150, 26); ctx.arc(0, 0, 1, 0, 6.3); ctx.restore(); col(ctx, '#3a2a1c'); ctx.fill()
    p = (lt*0.9) % 1
    lean = 14 if p < 0.32 else 10 if p < 0.55 else -6 if p < 0.82 else 4
    person(ctx, SOSN, 600, FLOOR, dict(dph=p, lean=lean, drop=12 if p < 0.4 else 4, tilt=8, face=F(look=(-0.4, 0.6), mouth='S', squint=0.2)), 1.0)
    n = math.floor(lt*0.9)
    for m in (n - 1, n): soil(ctx, lt, (m + 0.76)/0.9, 600 + 230, FLOOR - 440, 12, m)
    return 'копает лопатой: воткнуть → поддеть → бросить'

def s_gleb(ctx, t, lt):
    k = ease(cl(lt/1.2), 'io')
    ctx.save(); ctx.translate(540, 760); ctx.scale(lerp(1.1, 1.8, k), lerp(1.1, 1.8, k)); ctx.translate(-540, -760)
    person(ctx, SOS, 540, 1500, dict(drop=br(t), tilt=4, face=F(look=(-0.15, 0.15), squint=lerp(0, 0.45, k), brow=lerp(0, 0.7, k), mouth='S' if lt > 1.0 else 'X')), 1.0)
    ctx.restore()
    return 'прищур и ухмылка + наезд камеры'

def s_door(ctx, t, lt):
    rrect(ctx, 330, 560, 420, 940, 10); col(ctx, '#7a3c2e'); ctx.fill_preserve(); ctx.set_line_width(8); col(ctx, OUT); ctx.stroke()
    k = ease(cl(lt/0.6), 'o'); w = 400*k
    ctx.rectangle(340, 570, w, 920); col(ctx, '#111216'); ctx.fill()
    s = ease(cl((lt - 0.6)/1.6), 'o')
    ctx.save()
    if s < 0.35: ctx.rectangle(340, 570, w, 920); ctx.clip()
    person(ctx, SOS, 540, lerp(1480, 1720, s), dict(walk=t*7 if 0.02 < s < 0.97 else None, drop=abs(math.sin(t*7))*10, face=F(look=(0, 0.2), squint=0.3, mouth='S')), lerp(0.9, 1.25, s))
    ctx.restore()
    return 'открывает дверь и выходит на камеру'

HIT = [0.4, 1.4]
def s_cam(ctx, t, lt):
    z = 1 + 0.12*lt
    sx = sy = 0
    for h0 in HIT:
        d = lt - h0
        if 0 <= d < 0.35:
            q = (1 - d/0.35)**2; r = random.Random(int(t*30)); sx += r.uniform(-1, 1)*24*q; sy += r.uniform(-1, 1)*24*q
    ctx.save(); ctx.translate(540 + sx, 1100 + sy); ctx.scale(z, z); ctx.translate(-540, -1100)
    person(ctx, C.draw_ty, 540, FLOOR, dict(drop=br(t), face=F(brow=-1.2, pup=0.5, mouth='O' if lt > 0.4 else 'X')), 1.0)
    ctx.restore()
    for h0, w in zip(HIT, ('ЩЁЛК', 'БАМ!')):
        if h0 <= lt < h0 + 0.7:
            s = max(0.02, ease(cl((lt - h0)/0.18), 'b'))
            ctx.save(); ctx.translate(540, 520); ctx.rotate(-0.08); ctx.scale(s, s)
            setfont(ctx, 140); tw = ctx.text_extents(w).x_advance; ctx.move_to(-tw/2, 45); ctx.text_path(w)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(24); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#f6c21c'); ctx.fill(); ctx.restore()
    return 'камера: наезд, тряска, слово-звук'

SEG = [('ДЫХАНИЕ', 3.0, s_breath), ('ВЗГЛЯД', 3.0, s_look), ('ЭМОЦИИ', 6.0, s_emo), ('РЕЧЬ', 3.0, s_talk),
       ('НАКЛОН', 3.0, s_lean), ('ПРУЖИНА', 3.0, s_drop), ('ХОДЬБА', 3.6, s_walk), ('РУКИ', 5.4, s_arms),
       ('ЛОПАТА', 4.4, s_dig), ('ВЗГЛЯД ГЛЕБА', 2.6, s_gleb), ('ДВЕРЬ', 3.0, s_door), ('КАМЕРА', 2.4, s_cam)]
TOT = sum(d for _, d, _ in SEG)

def render(ctx, t):
    acc = 0
    for i, (name, d, fn) in enumerate(SEG):
        if t < acc + d or i == len(SEG) - 1: break
        acc += d
    lt = t - acc
    bg(ctx); sub = fn(ctx, t, lt); ctx.identity_matrix()
    chip(ctx, f'{i + 1} · {name}', W/2, 230, 44, '#d43b30')
    setfont(ctx, 46); tw = ctx.text_extents(sub).x_advance; sc = min(1, 980/tw)
    ctx.save(); ctx.translate(W/2, 1760); ctx.scale(sc, sc); ctx.move_to(-tw/2, 0); ctx.text_path(sub)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(10); col(ctx, '#1a1820'); ctx.stroke_preserve(); col(ctx, '#ffffff'); ctx.fill(); ctx.restore()
    if lt < 0.12: col(ctx, '#ffffff', 0.5*(1 - lt/0.12)); ctx.paint()

if __name__ == '__main__':
    import sys
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
    if len(sys.argv) > 1:
        for x in sys.argv[1:]:
            c = cairo.Context(surf); render(c, float(x)); surf.write_to_png(f'mv_{float(x):05.1f}.png')
    else:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr0', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=stereo', '-shortest',
                               '-c:v', 'libx264', '-crf', '20', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', 'Svidetel dvizheniya.mp4'], stdin=subprocess.PIPE)
        for f in range(int(TOT*FPS)):
            c = cairo.Context(surf); render(c, f/FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
        ff.stdin.close(); ff.wait(); print('done', TOT)
