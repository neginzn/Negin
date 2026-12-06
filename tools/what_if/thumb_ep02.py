"""EP02 thumbnails: base V1 (Bo + tally + Core) + right-side gradient + text + curved red arrow to the tally board.
Usage: python thumb_ep02.py BASE.jpg FONT.woff OUT_DIR"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
f = lambda s: ImageFont.truetype(FONT, s)
base = Image.open(BASE).convert('RGB').resize((1280, 720), Image.LANCZOS)
base = ImageEnhance.Color(ImageEnhance.Contrast(base).enhance(1.12)).enhance(1.12)
def with_grad(im, strength=0.78):
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, 1280)[None, :, None]
    g = np.clip((x - 0.46) / 0.40, 0, 1) ** 1.2 * strength
    a = a * (1 - g) + np.array([4, 8, 20], np.float32) * g
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
def arrow_layer(P0, P1, P2, P3, col=(196, 18, 32), W0=12, W1=32, HL=84, HW=40, S=4):
    t = np.linspace(0, 1, 1200)[:, None]
    Cv = (1-t)**3*P0 + 3*(1-t)**2*t*P1 + 3*(1-t)*t**2*P2 + t**3*P3
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(Cv, axis=0).T))]; tot = d[-1]
    tip = Cv[-1]; td = Cv[-1] - Cv[np.searchsorted(d, tot-40)]; td /= np.hypot(*td); bc = tip - td*HL
    body = Cv[d <= tot-HL+6][::4]; n = len(body)
    tg = np.gradient(body, axis=0); tg /= np.hypot(tg[:, 0], tg[:, 1])[:, None]; N = np.stack([-tg[:, 1], tg[:, 0]], 1)
    def polys(e):
        w = (W0+(W1-W0)*np.arange(n)/n)+e
        strip = [tuple(p) for p in np.vstack([body+N*(w[:, None]/2), (body-N*(w[:, None]/2))[::-1]])]
        r = (W0+e)/2; c = body[0]; cap = [(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 48)]
        nx, ny = -td[1], td[0]; ee = e*1.0
        tri = [tip+td*ee*1.5, (bc[0]+nx*(HW+ee), bc[1]+ny*(HW+ee)), (bc[0]-nx*(HW+ee), bc[1]-ny*(HW+ee))]
        return strip, cap, tri
    def render(c, e):
        lay = Image.new('RGBA', (1280*S, 720*S), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
        for poly in polys(e): dr.polygon([(x*S, y*S) for x, y in poly], fill=c)
        return lay
    sh = render((0, 0, 0, 170), 10).filter(ImageFilter.GaussianBlur(14)).transform((1280*S, 720*S), Image.AFFINE, (1, 0, -6*S, 0, 1, -12*S))
    return Image.alpha_composite(Image.alpha_composite(sh, render((255, 255, 255, 255), 6.5)), render(col+(255,), 0)).resize((1280, 720), Image.LANCZOS)
def txt(im, xy, tx, size, fill, anchor='ra'):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.text((xy[0]+3, xy[1]+7), tx, font=f(size), fill=(0, 10, 40, 200), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(5)); im.paste(lay, (0, 0), lay)
    ImageDraw.Draw(im).text(xy, tx, font=f(size), fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 8, 30))
RED2 = (232, 42, 52); WH = (255, 255, 255); GOLD = (255, 205, 80)
ARW = arrow_layer(np.array((925., 520.)), np.array((820., 640.)), np.array((700., 650.)), np.array((606., 520.)))
ARW_B = arrow_layer(np.array((930., 400.)), np.array((830., 520.)), np.array((700., 540.)), np.array((620., 452.)))
# A  AI RULES / THE WORLD + HOUR 1 TO YEAR 100
A = with_grad(base); txt(A, (1245, 6), 'AI RULES', 158, WH); txt(A, (1245, 142), 'THE WORLD', 158, WH); txt(A, (1245, 282), 'HOUR 1 TO YEAR 100', 56, RED2)
A.paste(ARW, (0, 0), ARW); A.save(OUT+'/E1_AI_RULES_THE_WORLD.jpg', quality=93)
# B  YEAR 7 / AI BREAKS
B = with_grad(base); txt(B, (1245, -6), 'YEAR 7', 230, RED2); txt(B, (1245, 192), 'AI BREAKS', 150, WH); txt(B, (1245, 330), 'WHAT IF IT RAN EVERYTHING?', 54, GOLD)
B.paste(ARW_B, (0, 0), ARW_B); B.save(OUT+'/E2_YEAR_7.jpg', quality=93)
# C  NOT EVIL ROBOTS (no arrow)
C = with_grad(base); txt(C, (1245, -6), 'NOT EVIL', 190, WH); txt(C, (1245, 150), 'ROBOTS', 190, WH); txt(C, (1245, 330), 'THE DANGER ARRIVES IN YEAR 7', 52, RED2)
C.paste(ARW_B, (0, 0), ARW_B); C.save(OUT+'/E3_NOT_EVIL_ROBOTS.jpg', quality=93)
