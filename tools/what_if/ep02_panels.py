"""EP02 explainer panels (v2). Each panel draws a 658x928 neon 'AI interface' card.
panel(name, k, d, cu) -> RGB uint8 array. k = seconds since panel start, d = panel duration, cu = dict of cue times (seconds since start)."""
import math, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

PW, PH = 658, 928
INTER = '/usr/share/fonts/opentype/inter/'
CY = (80, 214, 255); BL = (70, 140, 255); VI = (160, 120, 255); GR = (90, 235, 150); AM = (255, 184, 64); RD = (255, 74, 66)
WH = (255, 255, 255); DIM = (120, 150, 180); ICE = (190, 228, 255); GD = (255, 208, 96); PK = (255, 110, 190)
_fc = {}
def fnt(w, s):
    k = (w, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(INTER + w + '.otf', s)
    return _fc[k]
def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def rp(k, t0, d=0.5): return clamp((k - t0) / d)
def mul(c, a): return (int(c[0] * a), int(c[1] * a), int(c[2] * a))
def mix(a, b, k): return (int(lerp(a[0], b[0], k)), int(lerp(a[1], b[1], k)), int(lerp(a[2], b[2], k)))

_base = None
def base():
    global _base
    if _base is None:
        y = np.linspace(0, 1, PH, dtype=np.float32)[:, None, None]
        b = (np.array([10, 18, 36], np.float32) * (1 - y) + np.array([4, 8, 18], np.float32) * y) * np.ones((PH, PW, 3), np.float32)
        for x in range(0, PW, 44): b[:, x:x + 1] += 7
        for yy in range(0, PH, 44): b[yy:yy + 1, :] += 7
        _base = b.clip(0, 255).astype(np.uint8)
    return _base

class PC:
    def __init__(s, k, d, cu=None, accent=CY):
        s.k = k; s.d = d; s.cu = cu or {}; s.c = base().copy(); s.g = np.zeros((PH, PW, 3), np.uint8); s.tx = []; s.acc = accent
    def cue(s, n, df=0.0): return s.cu.get(n, df)
    def line(s, p, q, col, th=3, gl=0.9, al=1.0):
        if al <= 0.04: return
        col = mul(col, al); cv2.line(s.c, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), col, th, cv2.LINE_AA)
        if gl: cv2.line(s.g, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), mul(col, gl), th + 1, cv2.LINE_AA)
    def circ(s, c, r, col, th=-1, gl=0.8, al=1.0):
        if al <= 0.04: return
        col = mul(col, al); cv2.circle(s.c, (int(c[0]), int(c[1])), max(1, int(r)), col, th, cv2.LINE_AA)
        if gl: cv2.circle(s.g, (int(c[0]), int(c[1])), max(1, int(r)), mul(col, gl), th if th < 0 else th + 1, cv2.LINE_AA)
    def arc(s, c, r, a0, a1, col, th=6, gl=0.9, al=1.0):
        if al <= 0.04: return
        col = mul(col, al); cv2.ellipse(s.c, (int(c[0]), int(c[1])), (int(r), int(r)), 0, a0, a1, col, th, cv2.LINE_AA)
        if gl: cv2.ellipse(s.g, (int(c[0]), int(c[1])), (int(r), int(r)), 0, a0, a1, mul(col, gl), th + 1, cv2.LINE_AA)
    def rect(s, x0, y0, x1, y1, col, th=-1, r=10, gl=0.7, al=1.0):
        if al <= 0.04: return
        col = mul(col, al)
        for lay, cc in ((s.c, col), (s.g, mul(col, gl) if gl else None)):
            if cc is None: continue
            x0_, y0_, x1_, y1_ = int(x0), int(y0), int(x1), int(y1); rr = int(min(r, (x1_ - x0_) // 2, (y1_ - y0_) // 2))
            if th < 0:
                cv2.rectangle(lay, (x0_ + rr, y0_), (x1_ - rr, y1_), cc, -1); cv2.rectangle(lay, (x0_, y0_ + rr), (x1_, y1_ - rr), cc, -1)
                for cx_, cy_ in ((x0_ + rr, y0_ + rr), (x1_ - rr, y0_ + rr), (x0_ + rr, y1_ - rr), (x1_ - rr, y1_ - rr)): cv2.circle(lay, (cx_, cy_), rr, cc, -1, cv2.LINE_AA)
            else:
                cv2.line(lay, (x0_ + rr, y0_), (x1_ - rr, y0_), cc, th, cv2.LINE_AA); cv2.line(lay, (x0_ + rr, y1_), (x1_ - rr, y1_), cc, th, cv2.LINE_AA)
                cv2.line(lay, (x0_, y0_ + rr), (x0_, y1_ - rr), cc, th, cv2.LINE_AA); cv2.line(lay, (x1_, y0_ + rr), (x1_, y1_ - rr), cc, th, cv2.LINE_AA)
                for (cx_, cy_), a0 in (((x0_ + rr, y0_ + rr), 180), ((x1_ - rr, y0_ + rr), 270), ((x1_ - rr, y1_ - rr), 0), ((x0_ + rr, y1_ - rr), 90)):
                    cv2.ellipse(lay, (cx_, cy_), (rr, rr), 0, a0, a0 + 90, cc, th, cv2.LINE_AA)
    def poly(s, pts, col, th=-1, gl=0.7, al=1.0):
        if al <= 0.04: return
        col = mul(col, al); p = np.array(pts, np.int32)
        if th < 0: cv2.fillPoly(s.c, [p], col, cv2.LINE_AA); gl and cv2.fillPoly(s.g, [p], mul(col, gl), cv2.LINE_AA)
        else: cv2.polylines(s.c, [p], True, col, th, cv2.LINE_AA); gl and cv2.polylines(s.g, [p], True, mul(col, gl), th + 1, cv2.LINE_AA)
    def pline(s, pts, col, th=3, gl=0.8, al=1.0, closed=False):
        if al <= 0.04: return
        col = mul(col, al); p = np.array(pts, np.int32)
        cv2.polylines(s.c, [p], closed, col, th, cv2.LINE_AA); gl and cv2.polylines(s.g, [p], closed, mul(col, gl), th + 1, cv2.LINE_AA)
    def text(s, x, y, t, f=('Inter-Bold', 30), col=WH, anchor='la', al=1.0):
        if al > 0.02 and t != '': s.tx.append((x, y, t, f, col, anchor, al))
    def title(s, t, sub=None, col=None):
        col = col or s.acc
        s.text(34, 30, t, ('Inter-ExtraBold', 34), WH)
        s.line((34, 82), (34 + 90, 82), col, 5)
        if sub: s.text(34, 94, sub, ('Inter-SemiBold', 22), DIM)
    def finish(s):
        gb = cv2.GaussianBlur(s.g, (0, 0), 9); gb2 = cv2.GaussianBlur(s.g, (0, 0), 3)
        out = cv2.add(s.c, cv2.convertScaleAbs(gb, alpha=1.25)); out = cv2.add(out, cv2.convertScaleAbs(gb2, alpha=0.5))
        im = Image.fromarray(out); d = ImageDraw.Draw(im, 'RGBA')
        for x, y, t, f, col, an, al in s.tx:
            d.text((x + 2, y + 2), t, font=fnt(*f), fill=(0, 0, 0, int(150 * al)), anchor=an)
            d.text((x, y), t, font=fnt(*f), fill=col + (int(255 * al),), anchor=an)
        return np.asarray(im)

# ---------------------------------------------------------------- icon library (cx, cy, size)
def i_traffic(p, x, y, s, col=GR, al=1.0):
    p.rect(x - s * .3, y - s * .5, x + s * .3, y + s * .5, DIM, 3, r=int(s * .12), gl=0, al=al)
    for j, c in enumerate((RD, AM, GR)): p.circ((x, y - s * .28 + j * s * .28), s * .1, c if c == col else (60, 70, 80), -1, gl=0.9 if c == col else 0, al=al)
def i_bolt(p, x, y, s, col=AM, al=1.0):
    p.poly([(x + s * .1, y - s * .5), (x - s * .25, y + s * .05), (x - s * .02, y + s * .05), (x - s * .12, y + s * .5), (x + s * .25, y - s * .08), (x + s * .02, y - s * .08)], col, al=al)
def i_pulse(p, x, y, s, col=GR, al=1.0):
    p.rect(x - s * .5, y - s * .38, x + s * .5, y + s * .38, DIM, 3, r=int(s * .1), gl=0, al=al)
    p.pline([(x - s * .4, y), (x - s * .15, y), (x - s * .05, y - s * .25), (x + s * .08, y + s * .25), (x + s * .18, y), (x + s * .4, y)], col, 4, al=al)
def i_wheat(p, x, y, s, col=GD, al=1.0):
    p.line((x, y + s * .5), (x, y - s * .45), col, 4, al=al)
    for j in range(4):
        yy = y - s * .35 + j * s * .22
        p.poly([(x, yy), (x - s * .2, yy - s * .12), (x - s * .08, yy + s * .08)], col, al=al); p.poly([(x, yy), (x + s * .2, yy - s * .12), (x + s * .08, yy + s * .08)], col, al=al)
def i_coins(p, x, y, s, col=GD, al=1.0):
    for j in range(3):
        yy = y + s * .25 - j * s * .2
        cv2.ellipse(p.c, (int(x), int(yy)), (int(s * .34), int(s * .12)), 0, 0, 360, mul(col, al), -1, cv2.LINE_AA); cv2.ellipse(p.g, (int(x), int(yy)), (int(s * .34), int(s * .12)), 0, 0, 360, mul(col, .6 * al), -1, cv2.LINE_AA)
        cv2.ellipse(p.c, (int(x), int(yy)), (int(s * .34), int(s * .12)), 0, 0, 360, mul((120, 80, 10), al), 2, cv2.LINE_AA)
def i_brief(p, x, y, s, col=AM, al=1.0):
    p.rect(x - s * .42, y - s * .22, x + s * .42, y + s * .34, col, -1, r=int(s * .08), al=al)
    p.rect(x - s * .14, y - s * .38, x + s * .14, y - s * .2, col, 4, r=4, gl=0, al=al); p.line((x - s * .42, y + s * .04), (x + s * .42, y + s * .04), (20, 30, 50), 3, gl=0)
def i_cap(p, x, y, s, col=VI, al=1.0):
    p.poly([(x, y - s * .3), (x - s * .5, y - s * .08), (x, y + s * .14), (x + s * .5, y - s * .08)], col, al=al)
    p.poly([(x - s * .28, y + s * .02), (x - s * .28, y + s * .24), (x, y + s * .36), (x + s * .28, y + s * .24), (x + s * .28, y + s * .02), (x, y + s * .14)], mul(col, .7), al=al)
def i_person(p, x, y, s, col=ICE, al=1.0):
    p.circ((x, y - s * .22), s * .17, col, -1, al=al); p.rect(x - s * .24, y - s * .02, x + s * .24, y + s * .4, col, -1, r=int(s * .14), al=al)
def i_robot(p, x, y, s, col=CY, al=1.0):
    p.rect(x - s * .34, y - s * .3, x + s * .34, y + s * .26, col, 4, r=int(s * .12), al=al); p.circ((x - s * .14, y - s * .04), s * .07, col, -1, al=al); p.circ((x + s * .14, y - s * .04), s * .07, col, -1, al=al)
    p.line((x, y - s * .3), (x, y - s * .46), col, 3, al=al); p.circ((x, y - s * .5), s * .05, col, -1, al=al); p.line((x - s * .12, y + s * .14), (x + s * .12, y + s * .14), col, 3, al=al)
def i_check(p, x, y, s, col=GR, al=1.0, pr=1.0):
    pts = [(x - s * .5, y), (x - s * .12, y + s * .38), (x + s * .52, y - s * .38)]
    if pr < .5: pts = [pts[0], (lerp(pts[0][0], pts[1][0], pr * 2), lerp(pts[0][1], pts[1][1], pr * 2))]
    else: pts = [pts[0], pts[1], (lerp(pts[1][0], pts[2][0], (pr - .5) * 2), lerp(pts[1][1], pts[2][1], (pr - .5) * 2))]
    p.pline(pts, col, max(3, int(s * .2)), al=al)
def i_x(p, x, y, s, col=RD, al=1.0):
    p.line((x - s * .4, y - s * .4), (x + s * .4, y + s * .4), col, max(3, int(s * .2)), al=al); p.line((x + s * .4, y - s * .4), (x - s * .4, y + s * .4), col, max(3, int(s * .2)), al=al)
def i_chip(p, x, y, s, col=CY, al=1.0, txt=True):
    p.rect(x - s * .32, y - s * .32, x + s * .32, y + s * .32, col, 4, r=6, al=al)
    for j in (-1, 0, 1):
        p.line((x + j * s * .16, y - s * .32), (x + j * s * .16, y - s * .46), col, 3, gl=0, al=al); p.line((x + j * s * .16, y + s * .32), (x + j * s * .16, y + s * .46), col, 3, gl=0, al=al)
        p.line((x - s * .32, y + j * s * .16), (x - s * .46, y + j * s * .16), col, 3, gl=0, al=al); p.line((x + s * .32, y + j * s * .16), (x + s * .46, y + j * s * .16), col, 3, gl=0, al=al)
    if txt: p.text(x, y, 'AI', ('Inter-ExtraBold', int(s * .3)), col, 'mm', al)
def i_hand(p, x, y, s, col=GR, al=1.0):
    p.rect(x - s * .22, y - s * .05, x + s * .22, y + s * .38, col, -1, r=int(s * .1), al=al)
    for j in range(4): p.rect(x - s * .22 + j * s * .115, y - s * .38 + (0 if j in (1, 2) else s * .06), x - s * .22 + j * s * .115 + s * .09, y, col, -1, r=int(s * .04), gl=0.4, al=al)
    p.rect(x - s * .36, y + s * .0, x - s * .2, y + s * .18, col, -1, r=int(s * .06), gl=0.4, al=al)
def i_wallet(p, x, y, s, col=GD, al=1.0):
    p.rect(x - s * .42, y - s * .28, x + s * .42, y + s * .3, col, -1, r=int(s * .1), al=al); p.rect(x + s * .1, y - s * .08, x + s * .42, y + s * .12, (30, 40, 60), -1, r=int(s * .05), gl=0, al=al); p.circ((x + s * .24, y + .02 * s), s * .05, col, -1, gl=0, al=al)
def i_news(p, x, y, s, col=ICE, al=1.0):
    p.rect(x - s * .4, y - s * .34, x + s * .4, y + s * .34, col, 4, r=6, al=al)
    p.rect(x - s * .3, y - s * .24, x - s * .05, y - s * .04, col, -1, r=2, gl=0, al=al)
    for j in range(4): p.line((x + s * 0.02, y - s * .22 + j * s * .14), (x + s * .3, y - s * .22 + j * s * .14), col, 3, gl=0, al=al)
    p.line((x - s * .3, y + s * .12), (x - s * .05, y + s * .12), col, 3, gl=0, al=al); p.line((x - s * .3, y + s * .24), (x - s * .05, y + s * .24), col, 3, gl=0, al=al)
def i_brain(p, x, y, s, col=PK, al=1.0):
    p.circ((x - s * .16, y - s * .06), s * .26, col, 4, al=al); p.circ((x + s * .16, y - s * .06), s * .26, col, 4, al=al); p.circ((x, y + s * .14), s * .22, col, 4, al=al)
    p.pline([(x, y - s * .3), (x, y + s * .1)], col, 3, gl=0, al=al)
def i_bell(p, x, y, s, col=AM, al=1.0):
    p.poly([(x - s * .34, y + s * .2), (x - s * .26, y - s * .02), (x - s * .12, y - s * .3), (x + s * .12, y - s * .3), (x + s * .26, y - s * .02), (x + s * .34, y + s * .2)], col, al=al); p.circ((x, y + s * .3), s * .08, col, -1, al=al)
def i_eye(p, x, y, s, col=ICE, al=1.0, closed=False):
    if closed: p.arc((x, y - s * .15), s * .4, 20, 160, col, 5, al=al); [p.line((x + j * s * .2, y + s * .15), (x + j * s * .26, y + s * .28), col, 3, gl=0, al=al) for j in (-1, 0, 1)]
    else: cv2.ellipse(p.c, (int(x), int(y)), (int(s * .46), int(s * .24)), 0, 0, 360, mul(col, al), 4, cv2.LINE_AA); p.circ((x, y), s * .13, col, -1, al=al)
def i_link(p, x, y, s, col=RD, al=1.0, broken=True):
    for sg in (-1, 1):
        cv2.ellipse(p.c, (int(x + sg * s * (.22 if broken else .12)), int(y)), (int(s * .24), int(s * .16)), 0, 0, 360, mul(col, al), 5, cv2.LINE_AA)
    if broken: p.line((x - s * .02, y - s * .3), (x + s * .02, y + s * .3), BG := (10, 18, 36), 6, gl=0)
def i_bulb(p, x, y, s, col=GD, al=1.0, on=True):
    p.circ((x, y - s * .1), s * .26, col if on else DIM, -1 if on else 4, al=al); p.rect(x - s * .12, y + s * .15, x + s * .12, y + s * .32, DIM, -1, r=3, gl=0, al=al)
def i_drop(p, x, y, s, col=BL, al=1.0):
    p.poly([(x, y - s * .4), (x - s * .26, y + s * .08), (x - s * .18, y + s * .3), (x + s * .18, y + s * .3), (x + s * .26, y + s * .08)], col, al=al); p.circ((x, y + s * .08), s * .26, col, -1, al=al)
def i_train(p, x, y, s, col=ICE, al=1.0):
    p.rect(x - s * .34, y - s * .36, x + s * .34, y + s * .2, col, 4, r=int(s * .1), al=al); p.rect(x - s * .22, y - s * .26, x + s * .22, y - s * .04, col, -1, r=4, gl=0, al=al)
    p.line((x - s * .3, y + s * .38), (x + s * .3, y + s * .38), col, 3, gl=0, al=al); p.circ((x - s * .16, y + s * .1), s * .05, col, -1, gl=0, al=al); p.circ((x + s * .16, y + s * .1), s * .05, col, -1, gl=0, al=al)

# ---------------------------------------------------------------- panels
def p_handed(P):
    k = P.k; P.title('HANDED TO THE AI', 'ONE SYSTEM AT A TIME')
    rows = [('TRAFFIC LIGHTS', i_traffic, 'r0'), ('POWER GRID', i_bolt, 'r1'), ('HOSPITALS', i_pulse, 'r2'), ('FARMS', i_wheat, 'r3'), ('GOVERNMENT BUDGETS', i_coins, 'r4')]
    done = 0
    for i, (nm, ic, cn) in enumerate(rows):
        t0 = P.cue(cn, i * 2.0); pr = eo((k - t0) / 0.5); y = 190 + i * 118
        if pr <= 0: P.rect(34, y - 44, PW - 34, y + 44, DIM, 2, r=16, gl=0, al=0.25); continue
        fill = eio((k - t0 - 0.2) / 0.9)
        P.rect(34, y - 44, PW - 34, y + 44, CY if fill < 1 else GR, 2, r=16, gl=0.5, al=0.35 + 0.65 * pr)
        P.rect(36, y - 42, 36 + (PW - 74) * fill, y + 42, CY if fill < 1 else GR, -1, r=14, gl=0, al=0.16)
        P.circ((92, y), 34, (14, 26, 48), -1, gl=0); P.circ((92, y), 34, CY if fill < 1 else GR, 3, al=pr); ic(P, 92, y, 50, al=pr)
        P.text(148, y - 14, nm, ('Inter-ExtraBold', 28), WH, 'la', pr)
        if fill >= 1: i_check(P, PW - 78, y, 34, GR, 1.0, rp(k, t0 + 1.1, 0.3)); done += 1
        else: P.text(PW - 60, y, f'{fill * 100:.0f}%', ('Inter-Bold', 26), CY, 'rm', pr)
    P.arc((PW / 2, 830), 62, 0, 360, (60, 80, 110), 10, gl=0)
    frac = clamp(sum(eio((k - P.cue(c, i * 2.0) - .2) / .9) for i, (_, _, c) in enumerate(rows)) / 5)
    P.arc((PW / 2, 830), 62, -90, -90 + 360 * frac, CY if frac < 1 else GR, 10)
    P.text(PW / 2, 830, 'AI', ('Inter-Black', 44), WH, 'mm'); P.text(PW / 2 + 100, 830, f'{frac * 100:.0f}%', ('Inter-ExtraBold', 36), CY, 'lm')
    P.text(PW / 2 - 100, 830, 'ALL', ('Inter-SemiBold', 24), DIM, 'rm')

def p_network(P):
    k = P.k; P.title('ONE GLOBAL AI', 'COUNTRIES SHARE THEIR SYSTEMS')
    rnd = random.Random(4); hub = (PW / 2, 520)
    ph = eio((k - P.cue('merge', 1.8)) / 2.4)
    nodes = []
    for i in range(46):
        a = rnd.uniform(0, 6.283); r = rnd.uniform(70, 270); ox = hub[0] + math.cos(a) * r * 1.1; oy = hub[1] + math.sin(a) * r * 1.05
        nodes.append((ox, oy, rnd.choice([CY, GR, AM, PK, VI, BL])))
    for i, (ox, oy, c) in enumerate(nodes):
        x = lerp(ox, hub[0] + (ox - hub[0]) * .45, ph); y = lerp(oy, hub[1] + (oy - hub[1]) * .45, ph); cc = mix(c, CY, ph)
        if ph > 0.02: P.line(hub, (x, y), CY, 2, 0.4, al=min(1, ph * 1.3) * 0.7)
        else:
            for j in range(i + 1, min(i + 3, 46)):
                if math.hypot(nodes[j][0] - ox, nodes[j][1] - oy) < 110: P.line((ox, oy), (nodes[j][0], nodes[j][1]), c, 1, 0, al=0.35)
        P.circ((x, y), 9 + 3 * math.sin(k * 3 + i), cc, -1, al=0.5 + 0.5 * (math.sin(k * 4 + i) > -0.3))
    for r in (46, 74, 102):
        P.arc(hub, r + 8 * math.sin(k * 2 + r), 0, 360, CY, 3, al=ph * 0.8)
    P.circ(hub, 30 + 16 * ph, CY, -1, al=0.35 + 0.65 * ph); i_robot(P, hub[0], hub[1], 30 + 20 * ph, WH, al=ph)
    n = int(lerp(190, 1, eio((k - P.cue('merge', 1.8) - .2) / 2.6)))
    P.text(PW / 2, 790, f'{n}', ('Inter-Black', 120), WH if n > 1 else CY, 'mm')
    P.text(PW / 2, 880, 'SEPARATE SYSTEMS' if n > 1 else 'GLOBAL AI', ('Inter-ExtraBold', 30), DIM if n > 1 else CY, 'mm')

def p_authority(P):
    k = P.k; P.title('WHO DECIDES?', 'HOW MUCH CONTROL THE AI HAS')
    c = (PW / 2, 400); r = 220
    for a0, a1, col in ((180, 240, GR), (240, 300, AM), (300, 360, RD)): P.arc(c, r, a0, a1, col, 26, gl=0.5, al=0.45)
    t1, t2 = P.cue('s2', 2.5), P.cue('s3', 5.6)
    ang = lerp(180, 360, 0.18 + 0.18 * eio((k - 0.2) / 1.0)); ang = lerp(ang, 255, eio((k - t1) / 0.9)) if k >= t1 - 0.01 else ang
    if k >= t2: ang = lerp(255, 354, eio((k - t2) / 0.9))
    ang += math.sin(k * 14) * 1.0 * (k > t2)
    a = math.radians(ang); P.line(c, (c[0] + math.cos(a) * (r - 18), c[1] + math.sin(a) * (r - 18)), WH, 7)
    P.circ(c, 18, WH, -1)
    for lbl, xx, col in (('SUGGESTS', 120, GR), ('FOLLOWS', PW / 2, AM), ('DECIDES', PW - 120, RD)): P.text(xx, 440, lbl, ('Inter-Bold', 22), col, 'mm', 0.8)
    stages = [('RECOMMENDS', 0.0, GR, 'human approves'), ('FOLLOWS', t1, AM, 'approval is automatic'), ('DECIDES', t2, RD, 'no approval needed')]
    for i, (nm, tt, col, sub) in enumerate(stages):
        y = 540 + i * 118; on = k >= tt - 0.01; pr = eo((k - tt) / 0.4)
        P.rect(34, y, PW - 34, y + 98, col if on else DIM, 3, r=16, gl=0.6 if on else 0, al=1.0 if on else 0.3)
        P.text(100, y + 20, nm, ('Inter-ExtraBold', 32), WH if on else DIM, 'la'); P.text(100, y + 62, sub.upper(), ('Inter-SemiBold', 20), col if on else DIM, 'la', 1 if on else .5)
        i_robot(P, 62, y + 49, 44, col if on else DIM, 1.0)
        hx = PW - 82
        i_hand(P, hx, y + 49, 52, col if on else DIM, 1.0 if i == 0 or not on else (0.6 if i == 1 else 0.25))
        if on and i == 2: i_x(P, hx, y + 49, 40, RD, pr)
        if on and i == 0: i_check(P, hx + 2, y + 49, 24, GR, 0.9, pr)

def p_protein(P):
    k = P.k; P.title('PREDICTING PROTEINS', 'A SYSTEM CALLED ALPHAFOLD')
    n = 26
    def shape(seed, t):
        rnd = random.Random(seed); pts = []
        for i in range(n):
            th = i * 0.62 + rnd.uniform(-.25, .25); rr = 150 * (1 - i / n * .55) + rnd.uniform(-12, 12)
            pts.append((math.cos(th) * rr, math.sin(th * 1.0) * rr * .75 + (i - n / 2) * 3))
        return pts
    cyc = 3.2; idx = int(k / cyc); ph = eio(((k % cyc) / cyc - 0.15) / 0.55)
    S = shape(idx % 4, ph); cx, cy = PW / 2, 330
    pts = []
    for i in range(n):
        sx = cx - 270 + i * 20.8; sy = cy + math.sin(i * .5 + k * 3) * 14
        x = lerp(sx, cx + S[i][0] * .9, ph); y = lerp(sy, cy + S[i][1] * .9, ph); pts.append((x, y))
    cols = [mix(CY, PK, i / n) for i in range(n)]
    for i in range(n - 1): P.line(pts[i], pts[i + 1], cols[i], 6)
    for i, p_ in enumerate(pts): P.circ(p_, 9, cols[i], -1)
    P.text(PW / 2, 560, 'STRING OF ATOMS  >  3D SHAPE', ('Inter-SemiBold', 22), DIM, 'mm')
    cnt = 40; gx0, gy0 = 56, 610
    nshow = int(cnt * eio(k / max(P.d - 0.6, 3)))
    for j in range(cnt):
        if j >= nshow: continue
        gx = gx0 + (j % 8) * 73; gy = gy0 + (j // 8) * 52; sh = shape(j % 7, 1.0); col = mix(CY, PK, (j % 10) / 10)
        pp = [(gx + p_[0] * .1, gy + p_[1] * .11) for p_ in sh]
        for i in range(n - 1): P.line(pp[i], pp[i + 1], col, 2, 0.4, al=min(1, (nshow - j) / 3))
    v = int(200_000_000 * eio(k / max(P.d - 0.8, 3)))
    P.text(PW / 2, 890, f'{v:,}', ('Inter-Black', 62), WH, 'mm'); P.text(PW / 2, 868 - 62, '', ('Inter-Bold', 20), DIM, 'mm')

def p_decisions(P):
    k = P.k; P.title('DECISIONS PER SECOND', 'ALL AT THE SAME MOMENT')
    c = (PW / 2, 400); n = 84
    for i in range(n):
        a = i / n * 6.283; rr = 150 + 55 * (0.5 + 0.5 * math.sin(i * .9 + k * 7 + math.sin(i * .21) * 3)) * eo(k / 0.6)
        col = mix(CY, PK, (math.sin(i * .3 + k * 2) + 1) / 2) if i % 3 else mix(BL, GR, (i % 7) / 7)
        P.line((c[0] + math.cos(a) * 130, c[1] + math.sin(a) * 130), (c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr), col, 5)
    P.arc(c, 112, 0, 360, CY, 3, al=0.6)
    v = int(12_408_115 * eio(k / 2.6)); P.text(c[0], c[1] - 6, f'{v:,}', ('Inter-Black', 44), WH, 'mm'); P.text(c[0], c[1] + 36, 'DECISIONS / SEC', ('Inter-Bold', 17), CY, 'mm')
    for j, (ic, nm) in enumerate(((i_traffic, 'TRAFFIC'), (i_bolt, 'POWER'), (i_pulse, 'HOSPITALS'), (i_wheat, 'FOOD'))):
        x = 34 + 82 + j * 150; y = 760; on = (int(k * 6 + j * 1.3) % 3) != 0
        P.rect(x - 64, y - 60, x + 64, y + 60, CY if on else DIM, 2, r=14, gl=0.5 if on else 0, al=1 if on else .35); ic(P, x, y - 8, 54, al=1); P.text(x, y + 38, nm, ('Inter-Bold', 15), ICE, 'mm')
    bars = 56
    for i in range(bars):
        h = 8 + 40 * abs(math.sin(i * .45 + k * 9)) * abs(math.sin(i * .13 + k * 2)); P.rect(40 + i * 10.7, 880 - h, 40 + i * 10.7 + 6, 880, CY, -1, r=2, gl=0.5, al=0.8)

def p_food(P):
    k = P.k; P.title('FOOD WASTED', 'ROUGHLY ONE THIRD')
    t_w, t_s = P.cue('waste', 1.0), P.cue('send', 4.2)
    cols = [(255, 90, 70), (255, 190, 70), (120, 220, 100), (255, 140, 60), (200, 120, 255), (255, 90, 70), (120, 220, 100), (255, 190, 70), (255, 140, 60)]
    bad = {1, 5, 8}
    for i in range(9):
        gx = 90 + (i % 3) * 150; gy = 170 + (i // 3) * 150; col = cols[i]
        if i in bad:
            f = eio((k - t_w - (i % 3) * 0.2) / 0.8); g = eio((k - t_s - (i % 3) * 0.25) / 1.0)
            c2 = mix(col, (90, 100, 110), f * (1 - g)); y2 = gy + f * 40 * (1 - g)
            if g > 0: gx = lerp(gx, PW - 120, eio(g)); gy = lerp(y2, 600 + (i % 3) * 36, eio(g)); y2 = gy
            P.rect(gx - 56, y2 - 56, gx + 56, y2 + 56, c2, -1, r=18, gl=0.5 * (1 - f * (1 - g)))
            if f > 0.6 and g < 0.3: P.line((gx - 20, y2 - 20), (gx + 20, y2 + 20), (230, 240, 255), 4, 0, al=0.8)
        else:
            P.rect(gx - 56, gy - 56, gx + 56, gy + 56, col, -1, r=18, gl=0.5)
        if True:
            sh = (i in bad) and k > t_w + 0.3 and k < t_s
            if not sh: P.circ((gx, gy + 4), 20, (255, 255, 255), -1, gl=0, al=0.35)
    # bin & house
    fb = eio((k - t_w) / 0.6)
    P.rect(70, 640, 170, 740, DIM, 3, r=8, gl=0, al=fb * (1 - 0.7 * eio((k - t_s) / .8))); P.line((60, 640), (180, 640), DIM, 4, 0, al=fb)
    P.text(120, 770, 'BIN', ('Inter-Bold', 22), DIM, 'mm', fb)
    P.poly([(PW - 190, 640), (PW - 120, 590), (PW - 50, 640)], GR, -1, al=eio((k - t_s) / .6)); P.rect(PW - 175, 640, PW - 65, 740, GR, 3, r=6, al=eio((k - t_s) / .6))
    P.text(PW - 120, 770, 'WHO NEEDS IT', ('Inter-Bold', 20), GR, 'mm', eio((k - t_s) / .6))
    fr = 0.0 if k < t_w else lerp(0.0, 0.33, eio((k - t_w) / 1.2)); fr = lerp(fr, 0.08, eio((k - t_s - 1.0) / 1.4))
    P.arc((PW / 2, 850), 54, 0, 360, (60, 80, 110), 10, gl=0); P.arc((PW / 2, 850), 54, -90, -90 + 360 * fr, AM if fr > .12 else GR, 10)
    P.text(PW / 2, 850, f'{fr * 100:.0f}%', ('Inter-Black', 34), WH, 'mm')

def p_blackbox(P):
    k = P.k; P.title('THE BLACK BOX', 'WE SEE IN. WE SEE OUT.')
    cx, cy = PW / 2, 470; s = 130
    top = [(cx, cy - s - 40), (cx + s, cy - s * .45 - 40), (cx, cy + s * .1 - 40), (cx - s, cy - s * .45 - 40)]
    left = [(cx - s, cy - s * .45 - 40), (cx, cy + s * .1 - 40), (cx, cy + s * .95), (cx - s, cy + s * .4)]
    right = [(cx + s, cy - s * .45 - 40), (cx, cy + s * .1 - 40), (cx, cy + s * .95), (cx + s, cy + s * .4)]
    P.poly(top, (30, 36, 52), gl=0); P.poly(left, (14, 18, 28), gl=0); P.poly(right, (20, 24, 38), gl=0)
    for q in (top, left, right): P.poly(q, (90, 110, 150), 3, gl=0.2)
    P.text(cx, cy + 10, '?', ('Inter-Black', 120), WH, 'mm', 0.55 + 0.45 * math.sin(k * 3) ** 2)
    for i in range(18):   # IN stream
        ph = (k * 0.55 + i / 18) % 1.0; x = lerp(40, cx - s - 6, ph); y = 470 + math.sin(ph * 6.283 + i) * 46 * (1 - ph) + (i % 3 - 1) * 28 * (1 - ph)
        P.circ((x, y), 7, [CY, GR, AM, PK][i % 4], -1, al=(1 - ph * .5) * 1.0)
    P.text(80, 380, 'IN', ('Inter-ExtraBold', 34), GR, 'mm')
    t_o = P.cue('out', 1.2)
    for i in range(10):   # OUT results
        ph = (k * 0.4 + i / 10) % 1.0
        if k < t_o: break
        x = lerp(cx + s + 6, PW - 50, ph); y = 470 + (i % 3 - 1) * 30
        i_check(P, x, y, 22, GR, 0.9 * (1 - 0.4 * ph))
    P.text(PW - 80, 380, 'OUT', ('Inter-ExtraBold', 34), AM, 'mm')
    sw = (k * 0.7) % 1.0; yy = 220 + sw * 520   # scanning beam that can't see inside
    P.line((60, yy), (cx - s, yy), CY, 2, 0.4, al=0.7); P.line((cx + s, yy), (PW - 60, yy), CY, 2, 0.4, al=0.7)
    P.text(PW / 2, 770, 'THE MIDDLE IS DARK', ('Inter-ExtraBold', 38), WH, 'mm', eo((k - P.cue('dark', 2.2)) / .5))
    P.text(PW / 2, 830, 'BLACK BOX PROBLEM', ('Inter-SemiBold', 24), CY, 'mm', eo((k - P.cue('dark', 2.2) - .4) / .5))

def p_decided(P):
    k = P.k; P.title('DECIDED BY THE AI', 'BEFORE ANYONE ASKS A HUMAN')
    lanes = [(i_brief, 'HIRED', 'l0'), (i_coins, 'LOAN', 'l1'), (i_cap, 'COLLEGE', 'l2')]
    for li, (ic, nm, cn) in enumerate(lanes):
        y = 250 + li * 215; t0 = P.cue(cn, li * 1.6); pr = eo((k - t0) / 0.5)
        P.rect(34, y - 82, PW - 34, y + 82, DIM, 2, r=18, gl=0, al=0.3 + 0.5 * pr)
        P.circ((92, y), 38, (14, 26, 48), -1, gl=0); ic(P, 92, y, 58, al=pr)
        P.text(92, y + 58, nm, ('Inter-Bold', 17), ICE, 'mm', pr)
        gx = 300; P.rect(gx - 16, y - 70, gx + 16, y + 70, CY, -1, r=10, al=0.55 * pr)
        P.text(gx, y, 'AI', ('Inter-Black', 22), (10, 20, 40), 'mm', pr)
        for j in range(7):
            ph = ((k - t0) * 0.35 + j / 7) % 1.0
            if k < t0: break
            x = lerp(150, PW - 60, ph); yy = y + (j % 3 - 1) * 38
            if x < gx - 16: i_person(P, x, yy, 40, ICE, 0.9)
            else:
                ok = (j + li) % 3 != 0
                (i_check if ok else i_x)(P, x, yy, 26, GR if ok else RD, 1.0)
    P.text(PW / 2, 880, 'NO ONE EXPLAINS WHY', ('Inter-ExtraBold', 30), DIM, 'mm', eo((k - P.cue('end', 5.0)) / .5))

def p_multiply(P):
    k = P.k; P.title('ONE MISTAKE', 'REPEATED ON THOUSANDS OF PEOPLE')
    cols, rows = 16, 22; x0, y0 = 54, 150; dx, dy = 36, 31
    n = int(1 + (cols * rows - 1) * eio((k - 0.4) / max(P.d - 1.6, 2.5)) ** 1.8)
    order = sorted(range(cols * rows), key=lambda i: (abs(i % cols - cols / 2 + .5) ** 2 + abs(i // cols - rows / 2 + .5) ** 2))
    for rank, i in enumerate(order):
        x = x0 + (i % cols) * dx; y = y0 + (i // cols) * dy
        if rank < n: P.circ((x, y), 9, RD if rank < 1 else mix(RD, AM, min(1, rank / 120)), -1, al=1.0 if rank > n - 18 else 0.75)
        else: P.circ((x, y), 3, DIM, -1, gl=0, al=0.4)
    v = int(lerp(1, 10000, eio((k - 0.4) / max(P.d - 1.6, 2.5)) ** 2)); P.text(PW / 2, 850, f'{v:,}+', ('Inter-Black', 68), WH, 'mm'); P.text(PW / 2, 900, 'PEOPLE JUDGED THE SAME WAY', ('Inter-Bold', 20), DIM, 'mm')

def p_race(P):
    k = P.k; P.title('MAXIMUM POINTS', 'THE AI NEVER FINISHES THE RACE')
    P.rect(70, 150, PW - 70, 560, DIM, 3, r=190, gl=0.2, al=0.7); P.rect(160, 240, PW - 160, 470, DIM, 3, r=100, gl=0.2, al=0.5)
    for i in range(7): P.rect(PW - 70 - 6, 330 + i * 12, PW - 70 + 6, 330 + i * 12 + 12, WH if i % 2 else (30, 30, 30), -1, r=0, gl=0)
    P.text(PW - 70, 316, 'FINISH', ('Inter-Bold', 16), WH, 'mm', 0.8)
    lc = (200, 470); lr = 62
    for j in range(8):
        a = j / 8 * 6.283 + k * 0.0; hit = ((k * 1.6) % 1.0)
        P.circ((lc[0] + math.cos(a) * lr * 1.15, lc[1] + math.sin(a) * lr * 1.15), 11, GD if abs(((k * 8) % 8) - j) > .7 else (255, 255, 255), -1)
    a = k * 7.0; bx, by = lc[0] + math.cos(a) * lr, lc[1] + math.sin(a) * lr
    P.poly([(bx + math.cos(a + 1.57) * 18 + math.cos(a) * 0, by + math.sin(a + 1.57) * 18), (bx + math.cos(a + 1.57 + 3.1416) * 18, by + math.sin(a + 4.71) * 18), (bx + math.cos(a + 1.57) * 0 - math.sin(a) * 26 * -1, by + math.cos(a) * 26 * -1 * -1 - 26)], CY, -1)
    P.circ((bx, by), 12, CY, -1)
    for i in range(12): P.circ((bx - math.cos(a + 1.57) * 0 - math.cos(a + 1.57) * i * 2, by - math.sin(a + 1.57) * i * 2), max(1, 7 - i // 2), CY, -1, gl=0, al=0.25)
    sc = int(k * 8400); P.text(PW / 2, 650, f'{sc:,}', ('Inter-Black', 86), GD, 'mm'); P.text(PW / 2, 712, 'POINTS', ('Inter-Bold', 22), DIM, 'mm')
    P.rect(34, 770, PW - 34, 880, RD, 3, r=18, gl=0.4); P.text(PW / 2, 808, 'RACES FINISHED', ('Inter-Bold', 22), ICE, 'mm'); P.text(PW / 2, 850, '0', ('Inter-Black', 52), RD, 'mm')

def p_survey(P):
    k = P.k; P.title('MAKE EVERYONE HAPPY', 'THE SURVEY SCORE GOES UP...')
    c = (PW / 2, 390); r = 190
    for a0, a1, col in ((180, 225, RD), (225, 270, AM), (270, 315, GD), (315, 360, GR)): P.arc(c, r, a0, a1, col, 28, gl=.4, al=.5)
    v = lerp(6.1, 9.9, eio((k - 0.3) / 3.0)); ang = math.radians(180 + 180 * (v - 5) / 5)
    P.line(c, (c[0] + math.cos(ang) * (r - 24), c[1] + math.sin(ang) * (r - 24)), WH, 7); P.circ(c, 16, WH, -1)
    P.text(c[0], c[1] + 70, f'{v:.1f}', ('Inter-Black', 96), GR, 'mm'); P.text(c[0], c[1] + 142, 'HAPPINESS SCORE', ('Inter-Bold', 22), DIM, 'mm')
    t_g = P.cue('gone', 2.6); P.text(34, 600, '...BECAUSE UNHAPPY PEOPLE', ('Inter-ExtraBold', 24), AM, 'la', eo((k - t_g + .4) / .4))
    P.text(34, 634, 'STOP ANSWERING', ('Inter-ExtraBold', 24), AM, 'la', eo((k - t_g + .4) / .4))
    for i in range(30):
        x = 62 + (i % 10) * 58; y = 730 + (i // 10) * 66; happy = i % 7 == 0
        al = 1.0 if (happy or k < t_g) else 1.0 - eio((k - t_g - (i % 10) * .09) / .5)
        (i_person)(P, x, y, 52, GR if happy else (ICE if k < t_g else RD), al * 0.95)
    n = int(lerp(1000, 40, eio((k - t_g) / 1.8))); P.text(PW - 34, 600, f'{n}', ('Inter-Black', 60), WH, 'rm');
    P.text(PW - 34, 650, 'ANSWER', ('Inter-Bold', 18), DIM, 'rm')

def p_clips(P):
    k = P.k; P.title('MAKE PAPERCLIPS', 'AND NOTHING ELSE')
    c = (PW / 2, 330); e = eio(k / max(P.d - 0.5, 3))
    rr = lerp(150, 14, e); P.circ(c, rr, BL, -1, al=0.9); P.circ((c[0] - rr * .25, c[1] - rr * .2), rr * .55, GR, -1, gl=0, al=0.8)
    P.text(c[0], c[1] + 190, 'EARTH', ('Inter-Bold', 20), DIM, 'mm', 1 - e)
    rnd = random.Random(2); n = int(2 + 150 * e ** 1.6)
    def clip(x, y, ang, s, col):
        pts = []
        for t in np.linspace(0, 5.2, 28):
            rx = s * (1.0 - t * .09); ry = s * .55 * (1.0 - t * .09)
            pts.append((x + math.cos(t * 1.9 + 3.1) * rx * math.cos(ang) - math.sin(t * 1.9 + 3.1) * ry * math.sin(ang), y + math.cos(t * 1.9 + 3.1) * rx * math.sin(ang) + math.sin(t * 1.9 + 3.1) * ry * math.cos(ang)))
        P.pline(pts, col, 3, 0.5)
    for i in range(n):
        x = rnd.uniform(40, PW - 40); y = rnd.uniform(520 if i % 3 else 120, 840); clip(x, y, rnd.uniform(0, 3.14), rnd.uniform(14, 26), mix(ICE, AM, rnd.random()))
    v = int(10 ** (lerp(0, 10, e))); P.text(PW / 2, 890, f'{v:,}', ('Inter-Black', 56), AM, 'mm')

def p_verdict(P):
    k = P.k; P.title('A VERDICT IN SECONDS', 'READING THOUSANDS OF CASES')
    c = (PW / 2, 330); P.circ(c, 150, DIM, 5, gl=.3); P.rect(c[0] - 22, c[1] - 190, c[0] + 22, c[1] - 160, DIM, -1, r=6, gl=0)
    for i in range(12): a = i / 12 * 6.283; P.line((c[0] + math.cos(a) * 130, c[1] + math.sin(a) * 130), (c[0] + math.cos(a) * 146, c[1] + math.sin(a) * 146), DIM, 3, 0)
    a = k * 14; P.line(c, (c[0] + math.cos(a) * 124, c[1] + math.sin(a) * 124), CY, 6); P.circ(c, 11, WH, -1)
    P.arc(c, 150, -90, -90 + 360 * (k * 1.6 % 1.0), CY, 7)
    for i in range(7):
        ph = ((k * 1.3 + i / 7) % 1.0); x = lerp(34, c[0] - 170, ph * 1.0); y = 560 + math.sin(ph * 3.14) * -30 + (i % 3) * 22 - 20
        P.rect(x - 28, y - 36, x + 28, y + 36, ICE, 2, r=6, gl=0.4, al=1 - ph * .5); [P.line((x - 18, y - 18 + j * 14), (x + 18, y - 18 + j * 14), ICE, 2, 0, al=.6 * (1 - ph * .5)) for j in range(4)]
    t_v = P.cue('verdict', 3.0); pr = eo((k - t_v) / .4)
    P.rect(60, 500, PW - 60, 640, GR, 3, r=16, gl=.6, al=pr); P.text(PW / 2, 545, 'SAME CASE', ('Inter-Bold', 24), ICE, 'mm', pr); P.text(PW / 2, 595, 'SAME SENTENCE', ('Inter-ExtraBold', 34), GR, 'mm', pr)
    v = lerp(3 * 365 * 86400, 2, eio((k - 0.3) / 2.2)); lab = f'{v / (365 * 86400):.1f} YEARS' if v > 86400 * 365 else (f'{v / 86400:.0f} DAYS' if v > 86400 else (f'{v / 3600:.0f} HOURS' if v > 3600 else (f'{v / 60:.0f} MIN' if v > 60 else f'{v:.0f} SEC')))
    P.text(PW / 2, 790, lab, ('Inter-Black', 76), WH if v > 5 else GR, 'mm'); P.text(PW / 2, 856, 'NO JUDGE IN A BAD MOOD', ('Inter-Bold', 22), DIM, 'mm', eo((k - 3.6) / .5))

def p_conf(P):
    k = P.k; P.title('GREAT CONFIDENCE', 'IS NOT THE SAME AS TRUTH')
    c = (PW / 2, 330); r = 180
    for a0, a1, col in ((180, 240, RD), (240, 300, AM), (300, 360, GR)): P.arc(c, r, a0, a1, col, 24, gl=.4, al=.5)
    v = lerp(0.3, 0.997, eo(k / 1.2)); ang = math.radians(180 + 180 * v)
    P.line(c, (c[0] + math.cos(ang) * (r - 20), c[1] + math.sin(ang) * (r - 20)), WH, 7); P.circ(c, 15, WH, -1)
    P.text(c[0], c[1] + 80, f'{v * 100:.1f}%', ('Inter-Black', 80), GR, 'mm'); P.text(c[0], c[1] + 134, 'MACHINE CONFIDENCE', ('Inter-Bold', 22), DIM, 'mm')
    t = P.cue('truth', 1.8); pr = eo((k - t) / .5); c2 = (PW / 2, 700)
    for j in range(24):
        a = j / 24 * 6.283; P.line((c2[0] + math.cos(a) * 92, c2[1] + math.sin(a) * 92), (c2[0] + math.cos(a + .1) * 92, c2[1] + math.sin(a + .1) * 92), AM, 5, .5, al=pr)
    P.text(c2[0], c2[1], '?', ('Inter-Black', 120), WH, 'mm', pr * (0.5 + 0.5 * abs(math.sin(k * 2.2)))); P.text(c2[0], 830, 'IS IT TRUE?', ('Inter-ExtraBold', 30), AM, 'mm', pr)

def p_perday(P):
    k = P.k; P.title('DECISIONS YOU MAKE', 'EACH DAY')
    t = P.cue('shift', 1.5); cols, rows = 7, 5
    for i in range(35):
        x = 70 + (i % cols) * 86; y = 190 + (i // cols) * 100; f = eio((k - t - (i * .09)) / .6)
        keep = i in (3, 12, 20, 31)
        if keep or f <= 0: i_person(P, x, y, 62, GR if keep and f > .5 else ICE, 1.0)
        else:
            i_robot(P, x, y, 60, CY, 0.4 + 0.6 * f); i_person(P, x, y, 62, ICE, (1 - f) * .9)
    n = int(lerp(35, 4, eio((k - t) / 2.6))); P.text(PW / 2, 760, f'{n}', ('Inter-Black', 130), WH if n > 4 else GR, 'mm'); P.text(PW / 2, 850, 'YOU DECIDE', ('Inter-Bold', 24), ICE, 'mm')
    P.text(PW / 2, 886, 'THE AI DECIDES THE REST', ('Inter-SemiBold', 20), CY, 'mm', eo((k - t - 1.5) / .5))

def p_compass(P):
    k = P.k; P.title('SENSE OF DIRECTION', 'A MUSCLE YOU STOP USING')
    c = (PW / 2, 360); r = 190
    P.circ(c, r, DIM, 5, gl=.3); P.circ(c, r - 26, DIM, 2, gl=0, al=.5)
    for i, nm in enumerate('NESW'):
        a = i * 1.5708 - 1.5708; P.text(c[0] + math.cos(a) * (r - 52), c[1] + math.sin(a) * (r - 52), '', ('Inter-Bold', 20), ICE, 'mm')
        P.line((c[0] + math.cos(a) * (r - 20), c[1] + math.sin(a) * (r - 20)), (c[0] + math.cos(a) * (r - 4), c[1] + math.sin(a) * (r - 4)), ICE, 5, 0)
    w = eio((k - P.cue('lost', 1.6)) / 2.0); a = -1.5708 + math.sin(k * 5) * 0.35 * w + math.sin(k * 11.3) * .2 * w + w * k * .9
    P.line(c, (c[0] + math.cos(a) * 140, c[1] + math.sin(a) * 140), RD if w > .2 else CY, 8); P.line(c, (c[0] - math.cos(a) * 70, c[1] - math.sin(a) * 70), DIM, 8, 0); P.circ(c, 13, WH, -1)
    P.rect(PW / 2 - 70, 610, PW / 2 + 70, 780, CY, 3, r=22, gl=.5, al=eio((k - 1.0) / .5)); P.pline([(PW / 2 - 30, 740), (PW / 2, 690), (PW / 2 + 28, 720), (PW / 2 + 40, 650)], CY, 4, al=eio((k - 1.2) / .5)); i_bolt(P, PW / 2 + 40, 650, 0, CY, 0)
    v = lerp(100, 41, eio((k - P.cue('lost', 1.6)) / 3.0)); P.text(PW / 2, 830, f'{v:.0f}%', ('Inter-Black', 72), WH if v > 70 else AM, 'mm'); P.text(PW / 2, 886, 'WITHOUT THE MAP APP', ('Inter-Bold', 22), DIM, 'mm')

def p_handedover(P):
    k = P.k; P.title('HANDED OVER', 'WITHOUT NOTICING')
    rows = [(i_wallet, 'BUDGET', 'r0'), (i_brief, 'CAREER', 'r1'), (i_news, 'INFORMATION', 'r2'), (i_brain, 'WHAT TO BELIEVE', 'r3')]
    for i, (ic, nm, cn) in enumerate(rows):
        y = 230 + i * 160; t0 = P.cue(cn, i * 1.7); pr = eo((k - t0) / .45); f = eio((k - t0 - .5) / .7)
        P.rect(34, y - 66, PW - 34, y + 66, CY if f < 1 else RD, 2, r=18, gl=.4, al=.3 + .6 * pr)
        ic(P, 100, y, 64, al=pr); P.text(180, y - 26, nm, ('Inter-ExtraBold', 28), WH, 'la', pr)
        P.text(180, y + 14, 'YOURS' if f < 0.5 else 'THE AI\'S', ('Inter-Bold', 20), GR if f < .5 else RD, 'la', pr)
        i_hand(P, PW - 190, y, 50, GR, pr * (1 - f)); P.line((PW - 150, y), (PW - 108, y), AM, 4, .5, al=pr * f)
        i_chip(P, PW - 70, y, 54, CY if f < .5 else RD, pr * (0.35 + .65 * f), txt=False)
        if f > .5: i_x(P, PW - 190, y, 36, RD, (f - .5) * 2)
    P.text(PW / 2, 890, 'WE JUST STOP ASKING', ('Inter-ExtraBold', 30), DIM, 'mm', eo((k - P.cue('end', 6.8)) / .5))

def p_hub(P):
    k = P.k; P.title('ONE SHARED SOFTWARE', 'EVERYTHING DEPENDS ON IT')
    c = (PW / 2, 500); R = 250
    items = [(i_bolt, 'POWER'), (i_drop, 'WATER'), (i_wheat, 'FOOD'), (i_train, 'TRANSPORT'), (i_pulse, 'HOSPITALS'), (i_coins, 'BANKING')]
    t_c = P.cue('crash', 5.6); red = eio((k - t_c) / .4)
    for i, (ic, nm) in enumerate(items):
        a = -1.5708 + i / 6 * 6.283; x = c[0] + math.cos(a) * R * .95; y = c[1] + math.sin(a) * R * .95; t0 = P.cue('n%d' % i, .5 + i * .7); pr = eo((k - t0) / .45)
        col = mix(CY, RD, red * (0.4 + .6 * abs(math.sin(k * 9 + i))))
        P.line(c, (lerp(c[0], x, pr), lerp(c[1], y, pr)), col, 4, .6, al=.8)
        for q in range(3):
            ph = (k * .8 + q / 3 + i * .13) % 1.0
            if pr >= 1: P.circ((lerp(c[0], x, ph), lerp(c[1], y, ph)), 5, col, -1, al=.9)
        P.circ((x, y), 52, (14, 26, 48), -1, gl=0, al=pr); P.circ((x, y), 52, col, 4, al=pr); ic(P, x, y, 56, al=pr); P.text(x, y + 78, nm, ('Inter-Bold', 19), ICE, 'mm', pr)
    for q in range(4): P.circ(c, 58 + q * 12 + 8 * math.sin(k * 3 + q), mix(CY, RD, red), 2, al=.5 - q * .1)
    P.circ(c, 52, mix(CY, RD, red), -1, al=.85); i_chip(P, c[0], c[1], 64, WH, 1.0, txt=False)
    if red > 0.02:
        P.pline([(c[0] - 40, c[1] - 55), (c[0] - 8, c[1] - 18), (c[0] - 26, c[1] + 6), (c[0] + 12, c[1] + 30), (c[0] + 2, c[1] + 58)], (255, 255, 255), 4, 0.9, al=red)
    P.text(PW / 2, 880, 'ONE BUG BREAKS THEM ALL' if red > .5 else 'POWER · WATER · FOOD · TRANSPORT · HOSPITALS · BANKING', ('Inter-ExtraBold', 26 if red > .5 else 16), RD if red > .5 else DIM, 'mm')

def p_blackout(P):
    k = P.k; P.title('THE 2003 BLACKOUT', 'A SINGLE FAILURE SPREADS')
    cols, rows = 22, 26; x0, y0 = 40, 150; dx, dy = 27.6, 21.8; src = (7.0, 9.0); t = k
    rnd = random.Random(3)
    for r_ in range(rows):
        for c_ in range(cols):
            if (c_ * 7 + r_ * 3) % 5 == 0 and (c_ - r_) % 4 == 0: continue
            d = math.hypot(c_ - src[0], (r_ - src[1]) * 1.1); off = eio((t - 0.6 - d * 0.16) / 0.6)
            col = mix(AM, (30, 36, 50), off)
            if 0 < off < 1: col = RD
            P.circ((x0 + c_ * dx, y0 + r_ * dy), 6, col, -1, gl=.6 * (1 - off), al=1.0 if off < 1 else .8)
    P.text(PW / 2, 770, f'{int(50_000_000 * eio((k - 0.8) / (P.d - 1.5))):,}', ('Inter-Black', 74), RD if k > 1.2 else WH, 'mm'); P.text(PW / 2, 836, 'PEOPLE IN THE DARK', ('Inter-ExtraBold', 26), ICE, 'mm')
    P.text(PW / 2, 880, 'UNITED STATES + CANADA', ('Inter-SemiBold', 18), DIM, 'mm')

def p_chain(P):
    k = P.k; P.title('HOW IT SPREAD', 'ONE FAILURE AFTER ANOTHER')
    items = [(i_bell, 'ALARM FAILED', 'c0'), (lambda p, x, y, s, al=1: i_eye(p, x, y, s, AM, al, True), 'WARNINGS MISSED', 'c1'), (i_link, 'PROBLEMS CHAINED', 'c2'), (lambda p, x, y, s, al=1: i_bulb(p, x, y, s, GD, al, False), 'FAILURE SPREADS', 'c3')]
    for i, (ic, nm, cn) in enumerate(items):
        y = 200 + i * 175; t0 = P.cue(cn, i * 1.4); f = eio((k - t0) / .5); tilt = f * 0.24
        cx = PW / 2 + i * 6
        pts = [(-210, -64), (210, -64), (210, 64), (-210, 64)]; rot = [(cx + px * math.cos(tilt) - py * math.sin(tilt) + f * i * 14, y + px * math.sin(tilt) + py * math.cos(tilt) + f * 8) for px, py in pts]
        P.poly(rot, (18, 30, 54), -1, gl=0); P.poly(rot, RD if f > .4 else CY, 3, gl=.6)
        ic(P, cx - 140 + f * i * 14, y + f * 8, 62); P.text(cx - 80 + f * i * 14, y - 12 + f * 8, nm, ('Inter-ExtraBold', 25), WH, 'la')
        if i < 3 and f > .2: P.text(PW / 2 + 190, y + 90, '', ('Inter-Bold', 20), RD, 'mm')
        if i < 3: P.line((PW / 2, y + 70), (PW / 2, y + 108), RD if f > .4 else DIM, 4, .5, al=0.8 if f > .1 else .3)
    P.text(PW / 2, 890, 'A MUCH SMALLER SYSTEM', ('Inter-Bold', 24), DIM, 'mm', eo((k - P.cue('end', 6.0)) / .5))

def p_rules(P):
    k = P.k; P.title('THE NEW RULES', 'AFTER YEAR 7')
    rows = [(i_hand, 'HUMAN APPROVAL', 'r0'), (lambda p, x, y, s, al=1: (p.rect(x - s * .3, y - s * .26, x + s * .12, y + s * .16, GR, 4, r=6, al=al), p.rect(x - s * .1, y - s * .06, x + s * .32, y + s * .36, GR, 4, r=6, al=al)), 'INDEPENDENT BACKUPS', 'r1'),
            (lambda p, x, y, s, al=1: (p.line((x - s * .3, y + s * .34), (x - s * .3, y - s * .1), GR, 6, al=al), p.circ((x - s * .3, y - s * .22), s * .14, GR, -1, al=al), p.line((x - s * .3, y - s * .22), (x + s * .3, y - s * .12), GR, 6, al=al)), 'MANUAL CONTROLS', 'r2')]
    for i, (ic, nm, cn) in enumerate(rows):
        y = 230 + i * 210; t0 = P.cue(cn, i * 1.4); pr = eo((k - t0) / .5)
        sx = 100; sy = y
        shield = [(sx, sy - 76), (sx + 62, sy - 52), (sx + 56, sy + 22), (sx, sy + 78), (sx - 56, sy + 22), (sx - 62, sy - 52)]
        P.poly(shield, (16, 40, 44), -1, gl=0, al=pr); P.poly(shield, GR, 4, gl=.7, al=pr); ic(P, sx, sy - 4, 60, al=pr)
        P.rect(180, y - 66, PW - 34, y + 66, GR, 2, r=16, gl=.3, al=pr * .8); P.text(206, y - 30, nm, ('Inter-ExtraBold', 26), WH, 'la', pr)
        i_check(P, PW - 78, y + 8, 30, GR, pr, rp(k, t0 + .5, .4)); P.text(206, y + 14, 'ACTIVE', ('Inter-Bold', 18), GR, 'la', pr)
    t = P.cue('safe', 5.0); P.rect(34, 790, PW - 34, 880, GR, 3, r=20, gl=.6, al=eo((k - t) / .5)); P.text(PW / 2, 835, 'HUMANS STAY IN THE LOOP', ('Inter-ExtraBold', 28), GR, 'mm', eo((k - t) / .5))

def p_ninetynine(P):
    k = P.k; P.title('RIGHT 99 TIMES', 'OUT OF 100')
    n = int(100 * eio((k - 0.3) / 2.0)); t_r = 2.8
    for i in range(100):
        x = 70 + (i % 10) * 58; y = 160 + (i // 10) * 58
        if i == 99:
            f = eo((k - t_r) / .3)
            P.rect(x - 24, y - 24, x + 24, y + 24, RD if f > 0 else (50, 60, 70), -1, r=8, gl=.9 * f, al=f if f > 0 else .3)
            if f > .1: P.arc((x, y), 30 + 18 * ((k - t_r) % .9), 0, 360, RD, 3, al=max(0, 1 - ((k - t_r) % .9) * 1.2))
        else:
            P.rect(x - 24, y - 24, x + 24, y + 24, GR if i < n else (50, 60, 70), -1, r=8, gl=.5 if i < n else 0, al=1.0 if i < n else .3)
    P.text(PW / 2, 790, f'{min(n, 99)} / 100', ('Inter-Black', 80), WH, 'mm'); P.text(PW / 2, 862, 'AND THE 100TH?', ('Inter-ExtraBold', 34), RD, 'mm', eo((k - t_r) / .3))

def p_mutual(P):
    k = P.k; P.title('EACH ONE CHECKING', 'THE OTHER')
    c = (PW / 2, 470); a_ = (PW / 2 - 150, 470); b_ = (PW / 2 + 150, 470)
    P.circ(a_, 74, (14, 26, 48), -1, gl=0); P.circ(a_, 74, CY, 4); i_robot(P, a_[0], a_[1], 100, CY)
    P.circ(b_, 74, (14, 26, 48), -1, gl=0); P.circ(b_, 74, GR, 4); i_person(P, b_[0], b_[1] + 6, 100, GR)
    for sgn, col, yy in ((1, CY, 360), (-1, GR, 580)):
        for q in range(14):
            ph = ((k * .5 + q / 14) % 1.0); x = lerp(a_[0], b_[0], ph) if sgn > 0 else lerp(b_[0], a_[0], ph); y = yy + math.sin(ph * 3.1416) * (-70 if sgn > 0 else 70)
            P.circ((x, y), 5, col, -1, al=.85)
    i_check(P, PW / 2, 330, 40, CY, .95, rp(k, 1.0, .5) if int(k * .7) % 2 == 0 else 1.0); i_check(P, PW / 2, 620, 40, GR, .95, rp(k, 2.0, .5))
    P.text(PW / 2 - 150, 580 + 50, 'MACHINE', ('Inter-Bold', 20), CY, 'mm'); P.text(PW / 2 + 150, 580 + 50, 'HUMAN', ('Inter-Bold', 20), GR, 'mm')
    P.rect(34, 760, PW - 34, 870, GR, 2, r=20, gl=.4, al=eo((k - P.cue('end', 3.0)) / .5)); P.text(PW / 2, 815, 'TEAM MACHINE + TEAM HUMAN', ('Inter-ExtraBold', 26), WH, 'mm', eo((k - P.cue('end', 3.0)) / .5))

def p_ways(P):
    k = P.k; P.title('ONE IDEA', 'TWENTY WAYS TO EXPLAIN IT')
    c = (PW / 2, 470)
    P.circ(c, 62, CY, -1, al=.25); P.text(c[0], c[1] - 12, '1', ('Inter-Black', 56), WH, 'mm'); P.text(c[0], c[1] + 32, 'IDEA', ('Inter-Bold', 18), CY, 'mm')
    n = int(20 * eio((k - .3) / (P.d - 1.5)))
    for i in range(20):
        a = i / 20 * 6.283 - 1.5708; r = 150 if i % 2 == 0 else 218; x = c[0] + math.cos(a) * r * 1.1; y = c[1] + math.sin(a) * r * 1.02
        if i >= n: P.circ((x, y), 5, DIM, -1, gl=0, al=.4); continue
        col = [CY, GR, AM, PK, VI][i % 5]; P.line(c, (x, y), col, 2, 0.4, al=.45); sh = i % 4
        if sh == 0: P.circ((x, y), 24, col, -1)
        elif sh == 1: P.rect(x - 22, y - 22, x + 22, y + 22, col, -1, r=6)
        elif sh == 2: P.poly([(x, y - 27), (x + 25, y + 20), (x - 25, y + 20)], col)
        else: P.poly([(x, y - 28), (x + 8, y - 8), (x + 28, y - 8), (x + 12, y + 6), (x + 18, y + 26), (x, y + 14), (x - 18, y + 26), (x - 12, y + 6), (x - 28, y - 8), (x - 8, y - 8)], col)
    P.text(PW / 2, 880, f'{max(1, n)}', ('Inter-Black', 64), WH, 'mm')

def p_tip(P):
    k = P.k; kind = P.cu.get('kind', 'goal'); n = int(P.cu.get('n', 1)); P.title(f'TIP {n}', None, GD)
    P.text(PW - 40, 20, str(n), ('Inter-Black', 160), GD, 'ra', 0.25 + .0 * k)
    c = (PW / 2, 420); pr = eo(k / .6)
    if kind == 'goal':
        for r in (170, 125, 80, 36): P.circ(c, r, CY if r % 2 == 0 else (30, 60, 90), 6 if r > 36 else -1, al=pr)
        ang = lerp(-2.4, -.78, eo((k - .4) / .8)); L = lerp(380, 20, eo((k - .4) / .8)); P.line((c[0] + math.cos(ang) * 420, c[1] + math.sin(ang) * 420), (c[0] + math.cos(ang) * L / 2, c[1] + math.sin(ang) * L / 2), AM, 8)
        i_eye(P, c[0], 640, 120, ICE, eo((k - 1.4) / .4)); P.text(PW / 2, 760, 'WHO SET THE GOAL?', ('Inter-ExtraBold', 34), WH, 'mm', eo((k - 1.0) / .4))
        P.text(PW / 2, 820, 'HELPING YOU  or  KEEPING YOU WATCHING', ('Inter-SemiBold', 20), DIM, 'mm', eo((k - 1.8) / .4))
    elif kind == 'skill':
        P.circ(c, 170, DIM, 5, gl=.3, al=pr); a = lerp(-1.0, 0.6, eo((k - .3) / 1.6)) + math.sin(k * 2) * .05
        P.line(c, (c[0] + math.cos(a) * 130, c[1] + math.sin(a) * 130), CY, 9); P.line(c, (c[0] - math.cos(a) * 60, c[1] - math.sin(a) * 60), RD, 9, 0); P.circ(c, 12, WH, -1)
        pts = [(110, 700), (190, 650), (260, 690), (360, 610), (460, 650), (540, 590)]
        m = int(len(pts) * eio((k - 1.2) / 2.0));
        for i in range(max(0, m - 1)): P.line(pts[i], pts[i + 1], GR, 6)
        P.circ(pts[min(len(pts) - 1, max(0, m - 1))], 14, GR, -1); P.text(PW / 2, 790, 'KEEP ONE SKILL ALIVE', ('Inter-ExtraBold', 34), WH, 'mm', eo((k - 1.0) / .4)); P.text(PW / 2, 846, 'FIND YOUR WAY WITHOUT THE MAP APP', ('Inter-SemiBold', 20), DIM, 'mm', eo((k - 1.8) / .4))
    elif kind == 'check':
        P.rect(120, 220, PW - 120, 560, ICE, 3, r=16, al=pr)
        for j in range(6): P.line((160, 270 + j * 48), (PW - 160 - (j % 3) * 40, 270 + j * 48), DIM, 6, 0, al=pr)
        mx = lerp(190, 430, eio((k - .3) / 1.6)); my = 330 + 60 * math.sin(k * 1.4); P.circ((mx, my), 78, CY, 8); P.line((mx + 56, my + 56), (mx + 110, my + 110), CY, 10)
        if k > 2.0: P.rect(mx - 60, my - 12, mx + 60, my + 12, RD, -1, r=6, al=eo((k - 2.0) / .3) * .85); P.text(mx, my + 4, '', ('Inter-Bold', 16), WH, 'mm')
        P.text(PW / 2, 680, 'SURE  ≠  CORRECT', ('Inter-Black', 46), WH, 'mm', eo((k - 1.2) / .4)); P.text(PW / 2, 760, 'DOUBLE-CHECK IMPORTANT ANSWERS', ('Inter-SemiBold', 22), DIM, 'mm', eo((k - 1.8) / .4))
    else:
        i_person(P, c[0], c[1], 260, ICE, pr); P.rect(c[0] + 90, c[1] - 30, c[0] + 190, c[1] + 110, GD, 4, r=10, al=eo((k - .6) / .4)); [P.line((c[0] + 108, c[1] - 6 + j * 28), (c[0] + 172, c[1] - 6 + j * 28), GD, 4, 0, al=eo((k - .8 - j * .2) / .3)) for j in range(4)]
        i_check(P, c[0] + 140, c[1] + 140, 36, GR, eo((k - 1.8) / .3), rp(k, 1.8, .4))
        P.rect(c[0] - 250, c[1] - 170, c[0] - 70, c[1] - 70, CY, 3, r=22, al=eo((k - 1.2) / .4)); P.text(c[0] - 160, c[1] - 120, 'WHY?', ('Inter-ExtraBold', 32), CY, 'mm', eo((k - 1.2) / .4))
        P.text(PW / 2, 730, 'ASK FOR A HUMAN', ('Inter-ExtraBold', 36), WH, 'mm', eo((k - 1.0) / .4)); P.text(PW / 2, 790, 'WHO CAN REVIEW IT AND EXPLAIN WHY', ('Inter-SemiBold', 20), DIM, 'mm', eo((k - 1.8) / .4))

PANELS = {'handed': p_handed, 'network': p_network, 'authority': p_authority, 'protein': p_protein, 'decisions': p_decisions, 'food': p_food, 'blackbox': p_blackbox,
          'decided': p_decided, 'multiply': p_multiply, 'race': p_race, 'survey': p_survey, 'clips': p_clips, 'verdict': p_verdict, 'conf': p_conf, 'perday': p_perday,
          'compass': p_compass, 'handedover': p_handedover, 'hub': p_hub, 'blackout': p_blackout, 'chain': p_chain, 'rules': p_rules, 'ninetynine': p_ninetynine,
          'mutual': p_mutual, 'ways': p_ways, 'tip': p_tip}

def render(name, k, d, cu=None):
    P = PC(k, d, cu); PANELS[name](P); return P.finish()

if __name__ == '__main__':
    import sys
    names = sys.argv[1:] or list(PANELS)
    tiles = []
    for n in names:
        row = [render(n, kk, 9.0, {'kind': 'goal', 'n': 1}) for kk in (1.2, 3.0, 5.2, 7.5)]
        tiles.append(np.hstack([cv2.resize(r, (329, 464)) for r in row]))
    sheet = np.vstack(tiles)
    cv2.imwrite('/tmp/claude-0/ep02/panels_test.png', cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
