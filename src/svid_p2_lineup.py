import cairo
import svid_p2 as P, svid_ep1 as E
from scene2 import col
s = cairo.ImageSurface(cairo.FORMAT_RGB24, 2160, 1920); c = cairo.Context(s)
c.save(); c.scale(2, 1); c.set_source_surface(E.bg('landing')); c.paint(); c.restore(); col(c, '#e6d7b8', 0.2); c.paint()
t = 0.4
P.P2(c, 240, 1800, 860, dict(P.TY, emo='fear', look=0.6, pR=P.torch, mR='hold'), t)
P.P2(c, 680, 1800, 1000, dict(P.GLEB, look=-0.5, mL='fist', mR='fist'), t)
P.P2(c, 1120, 1800, 1000, dict(P.GLEB_N, look=0.3, pR=P.shovel, mR='hold', hR=(0.6, 2.6), mL='fist'), t)
P.P2(c, 1560, 1800, 900, dict(P.MAMA, look=0.4, mo=0.6, pR=P.mug, mR='hold', hR=(-0.6, 2.2)), t)
P.P2(c, 1940, 1800, 780, dict(P.LIZA, look=-0.6, pL=P.notebook, mL='hold', hL=(0.8, 1.7), hR=(-0.9, 1.8), mR='hold', frontArm='L'), t)
s.write_to_png('Svidetel geroi v3.png')
