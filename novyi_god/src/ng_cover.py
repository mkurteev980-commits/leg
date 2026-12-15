"""Обложки «Как выжить в новогоднюю ночь · Часть 1»: 3 варианта 1080×1920."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cairo, numpy as np, cv2
import ng_ep1 as E, ng_chars as C, ng_bg as B
from scene2 import col, rrect
W, H = 1080, 1920

def haze(ctx):
    for (x, y, r) in ((0, 1920, 900), (1080, 1920, 900), (540, 2100, 1000), (0, 300, 600), (1080, 300, 600)):
        B.glow(ctx, x, y, r, '#8a2be2', 0.55)
    ctx.rectangle(0, 0, W, H); col(ctx, '#0a1440', 0.18); ctx.fill()

def red_under(ctx, x, y): B.glow(ctx, x, y, 700, '#ff1a1a', 0.45)

def title(ctx, y=1080):
    E.setf(ctx, 128); txt = 'НОВОГОДНЯЯ'; t2 = 'НОЧЬ'
    for i, ln in enumerate((txt, t2)):
        tw = ctx.text_extents(ln).x_advance; x = W/2 - tw/2; yy = y + i*130
        ctx.move_to(x + 10, yy + 12); ctx.text_path(ln); col(ctx, '#000000', 0.85); ctx.fill()
        ctx.move_to(x, yy); ctx.text_path(ln); ctx.set_line_width(20); ctx.set_line_join(cairo.LINE_JOIN_ROUND); col(ctx, '#ffffff'); ctx.stroke_preserve(); col(ctx, '#E8202A'); ctx.fill()
    E.setf(ctx, 64); q = '«Лёша… открой»'; tw = ctx.text_extents(q).x_advance
    ctx.move_to(W/2 - tw/2 + 5, y + 250 + 6); ctx.text_path(q); col(ctx, '#000000', 0.8); ctx.fill()
    ctx.move_to(W/2 - tw/2, y + 250); ctx.text_path(q); ctx.set_line_width(10); col(ctx, '#000000'); ctx.stroke_preserve(); col(ctx, '#ffffff'); ctx.fill()

def pill(ctx, y=1500):
    E.setf(ctx, 70); t = 'ЧАСТЬ 1'; tw = ctx.text_extents(t).x_advance
    rrect(ctx, W/2 - tw/2 - 50, y - 64, tw + 100, 104, 52); col(ctx, '#E8202A'); ctx.fill_preserve(); ctx.set_line_width(7); col(ctx, '#ffffff'); ctx.stroke()
    ctx.move_to(W/2 - tw/2, y + 12); col(ctx, '#ffffff'); ctx.show_text(t)

def lesha_small(ctx, x=880, fl=1880, s=0.62):
    E.put(ctx, C.draw_lesha, x, fl, s, E.emo('страх', phone=False, tL=(-60, 150), tR=(60, 120), lean=-8, face=dict(look=(-0.9, -0.5), mouth='O', brow=-1.6, pup=0.4)))

def punch(s):
    s.flush(); a = E.surf_np(s); hsv = cv2.cvtColor(a[..., :3].copy(), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1]*1.18, 0, 255); bgr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    bgr = np.clip((bgr - 128)*1.18 + 128, 0, 255).astype(np.uint8); a[..., :3] = bgr; s.mark_dirty()

def v1():                                       # лицо Деда в глазке
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    E.blit(ctx, E.bg('pri', 0)); col(ctx, '#0a1440', 0.6); ctx.paint()
    ctx.save(); ctx.translate(540, 640); ctx.scale(1.08, 1.08); ctx.translate(-540, -900)
    ctx.arc(540, 900, 530, 0, 2*math.pi); ctx.clip(); E.blit(ctx, E.glazok_img('face')); ctx.restore()
    red_under(ctx, 540, 1150); haze(ctx); title(ctx, 1220); pill(ctx, 1640); punch(s); return s

def v2():                                       # Дед во весь рост у двери, Лёша внутри
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    E.blit(ctx, E.bg('pod', 0)); col(ctx, '#0a1440', 0.45); ctx.paint()
    red_under(ctx, 540, 1700)
    E.put(ctx, C.draw_ded, 520, 1960, 1.3, {'bag': True})
    haze(ctx)
    ctx.save(); rrect(ctx, 740, 1430, 300, 340, 26); ctx.clip()
    E.blit(ctx, E.bg('pri', 0)); col(ctx, '#0a1440', 0.35); ctx.paint(); lesha_small(ctx, 890, 1890, 0.62); ctx.restore()
    rrect(ctx, 740, 1430, 300, 340, 26); ctx.set_line_width(9); col(ctx, '#ffffff'); ctx.stroke()
    title(ctx, 1130); pill(ctx, 1640); punch(s); return s

def v3():                                       # Катя тянется к замку, огромная тень Деда
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(s)
    E.blit(ctx, E.bg('pri', 0)); col(ctx, '#0a1440', 0.5); ctx.paint()
    ctx.push_group(); E.put(ctx, C.draw_ded, 560, 1900, 1.55, {'bag': False, 'tL': (-200, 120), 'tR': (220, 100)}); g = ctx.pop_group()
    ctx.set_source_rgba(0, 0, 0, 0.78); ctx.mask(g)
    red_under(ctx, 640, 1900)
    E.put(ctx, C.draw_katya, 640, 1980, 2.0, E.emo('спокойствие', letter=False, tL=(-40, 100), tR=(60, -60), tilt=-12, face=dict(look=(0.6, -0.7), mouth='E', brow=-0.4, pup=1.0)))
    haze(ctx); title(ctx, 760); pill(ctx, 1690); punch(s); return s

if __name__ == '__main__':
    out = os.path.join(HERE, '..', 'ep1'); fs = []
    for k, fn in enumerate((v1, v2, v3), 1):
        p = os.path.join(out, f'oblozhka_{k}.png'); fn().write_to_png(p); fs.append(p)
    ims = [cv2.resize(cv2.imread(f), (360, 640)) for f in fs]; cv2.imwrite(os.path.join(out, 'oblozhki.png'), np.hstack(ims)); print('ok')
