"""EP01 thumbnail: Flow base (Bo beside thermometer) + arc arrow + text.
Usage: python thumb_ep01.py BASE.jpg FONT.woff OUT_DIR   (Bebas Neue font)
"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
f = lambda s: ImageFont.truetype(FONT, s)
base0 = ImageEnhance.Contrast(Image.open(BASE).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(1.05)
P0 = np.array((772, 238.)); P1 = np.array((772, 58.)); P2 = np.array((474, 34.)); P3 = np.array((426, 348.))
t = np.linspace(0, 1, 1200)[:, None]
Cv = (1-t)**3*P0 + 3*(1-t)**2*t*P1 + 3*(1-t)*t**2*P2 + t**3*P3
d = np.r_[0, np.cumsum(np.hypot(*np.diff(Cv, axis=0).T))]; tot = d[-1]
HL, HW = 86, 42
tip = Cv[-1]; tipdir = Cv[-1] - Cv[np.searchsorted(d, tot-40)]; tipdir /= np.hypot(*tipdir)
basec = tip - tipdir*HL
body = Cv[d <= tot-HL+6][::4]; n = len(body)
def nrm(P):
    tg = np.gradient(P, axis=0); tg /= np.hypot(tg[:, 0], tg[:, 1])[:, None]; return np.stack([-tg[:, 1], tg[:, 0]], 1)
N = nrm(body); W0, W1 = 12, 34
def strip(e):
    w = (W0+(W1-W0)*np.arange(n)/n)+e
    return [tuple(p) for p in np.vstack([body+N*(w[:, None]/2), (body-N*(w[:, None]/2))[::-1]])]
def cap(e):
    r = (W0+e)/2; c = body[0]
    return [(c[0]+r*math.cos(a), c[1]+r*math.sin(a)) for a in np.linspace(0, 2*math.pi, 48)]
def tri(e):
    nx, ny = -tipdir[1], tipdir[0]
    V = [tip, (basec[0]+nx*HW, basec[1]+ny*HW), (basec[0]-nx*HW, basec[1]-ny*HW)]
    if e == 0: return V
    cen = np.mean(V, axis=0); L = []
    for i in range(3):
        a = np.array(V[i]); b = np.array(V[(i+1) % 3]); ed = (b-a)/np.hypot(*(b-a)); nn = np.array([ed[1], -ed[0]])
        if np.dot(nn, (a+b)/2-cen) < 0: nn = -nn
        L.append((a+nn*e, ed))
    out = []
    for i in range(3):
        (p1, e1), (p2, e2) = L[i], L[(i+1) % 3]
        tt = np.linalg.solve(np.array([e1, -e2]).T, p2-p1); out.append(tuple(p1+e1*tt[0]))
    return [out[2], out[0], out[1]]
S = 4
def render(col, e):
    lay = Image.new('RGBA', (1280*S, 720*S), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    for poly in (strip(e), cap(e), tri(e)): dr.polygon([(x*S, y*S) for x, y in poly], fill=col)
    return lay
RED = (196, 18, 32)
sh = render((0, 0, 0, 170), 10).filter(ImageFilter.GaussianBlur(14)).transform((1280*S, 720*S), Image.AFFINE, (1, 0, -6*S, 0, 1, -12*S))
ov = Image.alpha_composite(Image.alpha_composite(sh, render((255, 255, 255, 255), 6.5)), render(RED+(255,), 0)).resize((1280, 720), Image.LANCZOS)
def txt(im, xy, tx, size, fill, anchor='ra'):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); dd = ImageDraw.Draw(lay)
    dd.text((xy[0]+3, xy[1]+7), tx, font=f(size), fill=(0, 10, 40, 200), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(5)); im.paste(lay, (0, 0), lay)
    ImageDraw.Draw(im).text(xy, tx, font=f(size), fill=fill, anchor=anchor, stroke_width=2, stroke_fill=(0, 8, 30))
SUB = (226, 40, 50); WH = (255, 255, 255)
A = base0.copy(); A.paste(ov, (0, 0), ov)
txt(A, (1245, 0), 'WINTER', 190, WH); txt(A, (1245, 150), 'APOCALYPSE', 118, WH); txt(A, (1245, 272), 'DAY 1 TO YEAR 1000', 62, SUB)
A.save(OUT+'/P1_WINTER_APOCALYPSE.jpg', quality=93)
B = base0.copy(); B.paste(ov, (0, 0), ov)
txt(B, (1245, 0), 'NEVER', 190, WH); txt(B, (1245, 148), 'ENDS', 190, WH); txt(B, (1245, 326), 'DAY 1 TO YEAR 1000', 62, SUB)
B.save(OUT+'/P2_NEVER_ENDS.jpg', quality=93)
