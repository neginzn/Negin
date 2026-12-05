"""EP02 FULL build: voice timeline (ep02_timeline.py) + 138 stills -> one video.
usage: python ep02_render.py WORK OUT.mp4            full render (4 parallel workers)
       ONLY_T=12.5,300 python ep02_render.py WORK x    stills at those seconds -> WORK/stills/
       DRY=1 python ep02_render.py WORK x              timeline report only
       PREVIEW=1 ...                                   640x360 fast render
Rules (Negin): no music, no captions, no speaker labels; strong motion graphics; HUD AI CONTROL vs HUMAN SAY;
overlays never cover the characters' faces (they live in the top-right / lower areas); 10 s clean tail for end screens.
"""
import json, os, sys, math, subprocess, random, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep02_shots import SHOTS, HUD, SECTION_TITLES

REPO = '/home/user/Negin'
IMG = REPO + '/assets/what-if/shots/ep02/'
WORK = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else 'ep02.mp4'
PREV = bool(os.environ.get('PREVIEW'))
W, H, FPS, SR = (640, 360, 30, 44100) if PREV else (1920, 1080, 30, 44100)
K = W / 1920.0                       # layout scale (all layout coordinates are written for 1920x1080)
TL = json.load(open(WORK + '/timeline.json'))
LINES = {l['id']: l for l in TL['lines']}
TOTAL = TL['total']
CY = (90, 210, 255); RED = (255, 72, 62); AMB = (255, 178, 60); WHT = (255, 255, 255); GRN = (96, 224, 140); ICE = (200, 235, 255); GLD = (255, 207, 90)
INTER = '/usr/share/fonts/opentype/inter/'
_f = {}
def font(n, s):
    k = (n, int(s * K))
    if k not in _f: _f[k] = ImageFont.truetype(INTER + n + '.otf', max(6, int(s * K)))
    return _f[k]
def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def eio(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())

# ------------------------------------------------------------------ timeline of shots
def P(line, phrase=None, off=0.0):
    l = LINES[str(line)]
    if phrase is None: return l['words'][0]['s'] + off
    pt = [norm(x) for x in phrase.split() if norm(x)]
    ws = [norm(w['w']) for w in l['words']]
    for i in range(len(ws) - len(pt) + 1):
        if ws[i:i + len(pt)] == pt: return l['words'][i]['s'] + off
    raise KeyError((line, phrase))

FIRST = set(SECTION_TITLES) | {'O2'}
sh = []
for i, (sid, line, phrase, tr, cam) in enumerate(SHOTS):
    if i == 0: t0 = 0.0
    elif sid in FIRST:
        prev_end = LINES[str(SHOTS[i - 1][1])]['g1'] if False else max(l['g1'] for l in TL['lines'] if float(l['id'].replace('62b', '62.5')) < float(str(line).replace('62b', '62.5')))
        t0 = prev_end + 0.45
    else: t0 = P(line, phrase) - 0.10
    sh.append(dict(id=sid, line=line, tr=tr, cam=cam, t0=t0))
for i, s in enumerate(sh):
    s['t1'] = sh[i + 1]['t0'] if i + 1 < len(sh) else TOTAL
SHOT = {s['id']: s for s in sh}
def S(sid, off=0.0): return SHOT[sid]['t0'] + off
def E(sid, off=0.0): return SHOT[sid]['t1'] + off

# camera segments (long shots are split into several angles; same picture, new framing)
CYCLE = ['panL', 'in', 'inR', 'out', 'panR', 'inL']
def cam_params(style):
    return {'in': (1.0, 1.11, 0, 0, 0, 0), 'out': (1.12, 1.0, 0, 0, 0, 0), 'inL': (1.02, 1.15, 0.5, 0.1, -0.55, -0.05),
            'inR': (1.02, 1.15, -0.5, 0.1, 0.55, -0.05), 'panL': (1.12, 1.12, 0.8, 0, -0.8, 0), 'panR': (1.12, 1.12, -0.8, 0, 0.8, 0),
            'punch': (1.0, 1.2, 0, 0, 0, 0), 'up': (1.1, 1.1, 0, 0.8, 0, -0.8)}[style]
segs = []
for s in sh:
    d = s['t1'] - s['t0']; n = max(1, int(math.ceil(d / 7.0))) if d > 8.5 else 1
    for j in range(n):
        st = s['cam'] if j == 0 else CYCLE[(len(segs) + j) % len(CYCLE)]
        if j > 0 and st == segs[-1]['style']: st = CYCLE[(CYCLE.index(st) + 1) % len(CYCLE)]
        segs.append(dict(shot=s, a=s['t0'] + d * j / n, b=s['t0'] + d * (j + 1) / n, style=st, j=j))
SEGT = [x['a'] for x in segs]

# ------------------------------------------------------------------ images
_img = {}
def load_img(sid):
    if sid not in _img:
        im = cv2.cvtColor(cv2.imread(IMG + sid + '.jpg'), cv2.COLOR_BGR2RGB)
        _img[sid] = im
    return _img[sid]

def render_seg(sg, t):
    im = load_img(sg['shot']['id']); h, w = im.shape[:2]
    p = eio(clamp((t - sg['a']) / max(0.01, sg['b'] - sg['a'])))
    z0, z1, x0, y0, x1, y1 = cam_params(sg['style'])
    z = lerp(z0, z1, p); ox = lerp(x0, x1, p); oy = lerp(y0, y1, p)
    # heartbeat pulse in the hook
    z *= 1 + HB(t)
    cw0 = min(w, h * 16 / 9); ch0 = cw0 * 9 / 16
    cw = cw0 / z; ch = cw * 9 / 16
    cx = w / 2 + ox * max(0.0, (w - cw)) / 2; cy = h / 2 + oy * max(0.0, (h - ch)) / 2
    s = W / cw
    M = np.array([[s, 0, -s * (cx - cw / 2)], [0, s, -s * (cy - ch / 2)]], np.float32)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 0.9 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# heartbeat (hook only): lub-dub with accelerating tempo
BEATS = []
def _beats():
    t = 0.45; per = 0.98
    end = S('H10') + 1.8 if 'H10' in SHOT else 30
    while t < end:
        BEATS.append(t); t += per; per = max(0.62, per - 0.018)
_beats()
def HB(t):
    if t > BEATS[-1] + 0.6: return 0.0
    v = 0.0
    for b in BEATS:
        if -0.05 < t - b < 0.5:
            u = t - b; v += math.exp(-u * 14) * 0.011 + (math.exp(-(u - 0.22) * 16) * 0.006 if u > 0.22 else 0)
    return v

# ------------------------------------------------------------------ drawing helpers (frame is RGB uint8)
def X(v): return int(v * K)
def region(fr, x, y, w, h):
    x0, y0, x1, y1 = max(0, X(x)), max(0, X(y)), min(W, X(x + w)), min(H, X(y + h))
    return x0, y0, x1, y1

def glass(fr, x, y, w, h, a=1.0, r=22, accent=CY, dark=0.74, border=True):
    if a <= 0.01: return
    x0, y0, x1, y1 = region(fr, x, y, w, h)
    if x1 <= x0 or y1 <= y0: return
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    bl = cv2.GaussianBlur(reg, (0, 0), max(2, 12 * K))
    tint = np.array((6, 14, 30), np.float32)
    g = bl * (1 - dark) + tint * dark
    m = np.zeros((y1 - y0, x1 - x0), np.float32)
    rr = X(r)
    cv2.rectangle(m, (rr, 0), (x1 - x0 - rr, y1 - y0), 1, -1); cv2.rectangle(m, (0, rr), (x1 - x0, y1 - y0 - rr), 1, -1)
    for cx_, cy_ in [(rr, rr), (x1 - x0 - rr, rr), (rr, y1 - y0 - rr), (x1 - x0 - rr, y1 - y0 - rr)]: cv2.circle(m, (cx_, cy_), rr, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None] * a
    out = reg * (1 - m) + g * m
    fr[y0:y1, x0:x1] = out.astype(np.uint8)
    if border:
        sub = fr[y0:y1, x0:x1]
        ov = sub.copy()
        cv2.rectangle(ov, (rr // 3, rr // 3), (x1 - x0 - rr // 3, y1 - y0 - rr // 3), accent, max(1, X(2)), cv2.LINE_AA)
        fr[y0:y1, x0:x1] = cv2.addWeighted(ov, 0.28 * a, sub, 1 - 0.28 * a, 0)

def shade(fr, a):    # darken whole frame
    if a > 0.001: cv2.convertScaleAbs(fr, dst=fr, alpha=1 - a)

def blend(fr, x, y, w, h, fn, a=1.0):
    """draw opaque shapes with cv2 in fn(crop) then blend with alpha a"""
    x0, y0, x1, y1 = region(fr, x, y, w, h)
    if x1 <= x0 or y1 <= y0 or a <= 0.01: return
    sub = fr[y0:y1, x0:x1]; c = sub.copy(); fn(c, x0, y0)
    fr[y0:y1, x0:x1] = cv2.addWeighted(c, a, sub, 1 - a, 0)

def text(fr, x, y, s, f, col=WHT, a=1.0, anchor='la', sh=True):
    if a <= 0.01 or not s: return
    ft = font(*f); bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), s, font=ft, anchor=anchor)
    pad = 8; w = bb[2] - bb[0] + 2 * pad; h = bb[3] - bb[1] + 2 * pad
    px, py = X(x) + bb[0] - pad, X(y) + bb[1] - pad
    x0, y0, x1, y1 = max(0, px), max(0, py), min(W, px + w), min(H, py + h)
    if x1 <= x0 or y1 <= y0: return
    im = Image.fromarray(fr[y0:y1, x0:x1].copy()); d = ImageDraw.Draw(im)
    ox, oy = X(x) - x0, X(y) - y0
    if sh: d.text((ox + max(1, X(3)), oy + max(1, X(3))), s, font=ft, fill=(0, 0, 0), anchor=anchor)
    d.text((ox, oy), s, font=ft, fill=col, anchor=anchor)
    arr = np.asarray(im)
    fr[y0:y1, x0:x1] = cv2.addWeighted(arr, a, fr[y0:y1, x0:x1], 1 - a, 0) if a < 1 else arr

def tw(s, f): return font(*f).getlength(s) / K

def rbar(fr, x, y, w, h, frac, col, a=1.0, back=(255, 255, 255), backa=0.18, glow=True):
    def fn(c, ox, oy):
        r = X(h) // 2
        bx0, by0, bx1, by1 = X(x) - ox, X(y) - oy, X(x + w) - ox, X(y + h) - oy
        tr = c.copy()
        cv2.rectangle(tr, (bx0 + r, by0), (bx1 - r, by1), back, -1); cv2.circle(tr, (bx0 + r, (by0 + by1) // 2), r, back, -1, cv2.LINE_AA); cv2.circle(tr, (bx1 - r, (by0 + by1) // 2), r, back, -1, cv2.LINE_AA)
        c[:] = cv2.addWeighted(tr, backa, c, 1 - backa, 0)
        fw = max(0.0, frac) * (bx1 - bx0 - 2 * r)
        if frac > 0.003:
            cv2.rectangle(c, (bx0 + r, by0), (int(bx0 + r + fw), by1), col, -1); cv2.circle(c, (bx0 + r, (by0 + by1) // 2), r, col, -1, cv2.LINE_AA)
            cv2.circle(c, (int(bx0 + r + fw), (by0 + by1) // 2), r, col, -1, cv2.LINE_AA)
    blend(fr, x - 10, y - 10, w + 20, h + 20, fn, a)

def icon_check(fr, cx, cy, s, col=GRN, a=1.0, p=1.0):
    def fn(c, ox, oy):
        pts = [(cx - s * 0.5, cy), (cx - s * 0.12, cy + s * 0.4), (cx + s * 0.55, cy - s * 0.4)]
        pts = [(X(px) - ox, X(py) - oy) for px, py in pts]
        if p < 0.5: pts = [pts[0], tuple(int(lerp(pts[0][i], pts[1][i], p * 2)) for i in (0, 1))]
        else: pts = [pts[0], pts[1], tuple(int(lerp(pts[1][i], pts[2][i], (p - 0.5) * 2)) for i in (0, 1))]
        cv2.polylines(c, [np.array(pts, np.int32)], False, col, max(2, X(s * 0.22)), cv2.LINE_AA)
    blend(fr, cx - s, cy - s, 2 * s, 2 * s, fn, a)

def icon_x(fr, cx, cy, s, col=RED, a=1.0, p=1.0):
    def fn(c, ox, oy):
        t = max(2, X(s * 0.22)); d = s * 0.45 * (0.4 + 0.6 * p)
        cv2.line(c, (X(cx - d) - ox, X(cy - d) - oy), (X(cx + d) - ox, X(cy + d) - oy), col, t, cv2.LINE_AA)
        cv2.line(c, (X(cx + d) - ox, X(cy - d) - oy), (X(cx - d) - ox, X(cy + d) - oy), col, t, cv2.LINE_AA)
    blend(fr, cx - s, cy - s, 2 * s, 2 * s, fn, a)

def ring(fr, cx, cy, r, frac, col, a=1.0, th=14):
    def fn(c, ox, oy):
        cv2.ellipse(c, (X(cx) - ox, X(cy) - oy), (X(r), X(r)), 0, 0, 360, (90, 110, 130), max(2, X(th)), cv2.LINE_AA)
        if frac > 0.005: cv2.ellipse(c, (X(cx) - ox, X(cy) - oy), (X(r), X(r)), -90, 0, 360 * frac, col, max(2, X(th)), cv2.LINE_AA)
    blend(fr, cx - r - th, cy - r - th, 2 * r + 2 * th, 2 * r + 2 * th, fn, a)

# ------------------------------------------------------------------ HUD
HK = []   # (t0, label, ai, hu, mode)
for s_ in sh:
    if s_['id'] in HUD:
        v = HUD[s_['id']]; HK.append((s_['t0'], v[0], v[1], v[2], v[3] if len(v) > 3 else None))
HUD_ON = S('D1') - 0.05
HUD_HIDE = [(S('Q6'), S('O2')), (S('O4'), 1e9)]
def hud_state(t):
    if t < HUD_ON: return None
    for a, b in HUD_HIDE:
        if a <= t < b: return None
    cur = max([i for i, k in enumerate(HK) if t >= k[0] - 1e-6], default=0)
    k = HK[cur]; pk = HK[cur - 1] if cur > 0 else (0, k[1], k[2], k[3], None)
    p = eio((t - k[0]) / (0.5 if k[1] == pk[1] and abs(k[2] - pk[2]) < 25 else 1.2))
    ai = lerp(pk[2], k[2], p); hu = lerp(pk[3], k[3], p)
    return k[1] if p > 0.3 or k[1] == pk[1] else pk[1], ai, hu, k[4], t - k[0], pk[1] != k[1]

def draw_hud(fr, t):
    st = hud_state(t)
    if not st: return
    lab, ai, hu, mode, since, newlab = st
    slide = eo((t - HUD_ON) / 0.7)
    for a, b in HUD_HIDE:
        slide = min(slide, 1 - eo((t - (a - 0.01)) / 0.35)) if a <= t < b else slide
    x = -700 + (44 + 700) * slide; y = 38; w = 640; h = 172
    glass(fr, x, y, w, h, 1.0 * clamp(slide * 2), r=24, accent=RED if mode == 'err' else CY)
    glitch = mode == 'err' and (int(t * 18) % 7 in (0, 3))
    text(fr, x + 30, y + 16, lab, ('Inter-ExtraBold', 30), ICE, 1.0, 'la', False)
    # AI CONTROL bar
    aic = CY if ai < 60 else (AMB if ai < 85 else RED)
    if mode == 'err': aic = RED
    txt_ai = 'ERR' if (mode == 'err' and ai < 50 and int(t * 6) % 2 == 0) else f'{ai:.0f}%'
    text(fr, x + 30, y + 62, 'AI CONTROL', ('Inter-SemiBold', 22), (160, 200, 225), 1.0, 'la', False)
    text(fr, x + w - 30, y + 54, txt_ai, ('Inter-ExtraBold', 34), aic if not glitch else WHT, 1.0, 'ra', False)
    rbar(fr, x + 30, y + 94, w - 60, 12, (ai + (random.Random(int(t * 24)).uniform(-14, 14) if glitch else 0)) / 100, aic)
    hc = GRN if hu >= 30 else (AMB if hu >= 10 else RED)
    if mode == 'good': hc = GRN
    text(fr, x + 30, y + 118, 'HUMAN SAY', ('Inter-SemiBold', 22), (160, 200, 225), 1.0, 'la', False)
    text(fr, x + w - 30, y + 110, f'{hu:.0f}%', ('Inter-ExtraBold', 34), hc, 1.0, 'ra', False)
    rbar(fr, x + 30, y + 148, w - 60, 12, hu / 100, hc)

# ------------------------------------------------------------------ overlays
OVS = []    # dict(t0,t1,fn)
SFX = []    # (t, kind, vol)
def ov(t0, d, fn, **kw): OVS.append(dict(t0=t0, t1=t0 + d, fn=fn, kw=kw))
def sfx(t, kind, vol=1.0): SFX.append((t, kind, vol))
def fade(k, d, i=0.3, o=0.35): return eo(k / i) * (1 - eo((k - (d - o)) / o)) if d > i + o else eo(k / i)

def o_title(fr, k, d, a, txt, col=WHT, size=190):
    shade(fr, 0.38 * a)
    ox = -90 * (1 - eo(k / 0.5)); n = len(txt)
    lw = tw(txt, ('Inter-Black', size))
    x = 150 + ox
    text(fr, x, 440, txt, ('Inter-Black', size), col, a, 'la', True)
    ln = lw * eo((k - 0.1) / 0.7)
    blend(fr, 150, 700, ln + 10, 16, lambda c, ox_, oy_: cv2.rectangle(c, (X(150) - ox_, X(704) - oy_), (X(150 + ln) - ox_, X(712) - oy_), CY, -1), a)

def o_chip(fr, k, d, a, label, value, col=CY, x=1290, y=70, w=570, icon=None, sub=None, big=True):
    s = eo(k / 0.3); xx = x + (1 - s) * 80
    glass(fr, xx, y, w, 128, a * s, accent=col)
    text(fr, xx + 32, y + 18, label, ('Inter-SemiBold', 24), (160, 200, 225), a * s, 'la', False)
    text(fr, xx + 32, y + 50, value, ('Inter-ExtraBold', 58 if big else 44), col if col != CY else WHT, a * s, 'la', False)
    if sub: text(fr, xx + w - 30, y + 88, sub, ('Inter-Bold', 24), col, a * s, 'ra', False)

def o_count(fr, k, d, a, label, v0, v1, fmt='{:,.0f}', col=CY, x=1290, y=70, w=570, dur=2.2, sub=None, unit=''):
    v = lerp(v0, v1, eio(k / dur))
    o_chip(fr, k, d, a, label, fmt.format(v) + unit, col, x, y, w, sub=sub)

def o_list(fr, k, d, a, items, x=1290, y=70, w=570, col=GRN, title=None):
    n = len(items); hh = 78 * n + (52 if title else 20)
    s = eo(k / 0.3); xx = x + (1 - s) * 80
    glass(fr, xx, y, w, hh, a * s, accent=col)
    yy = y + 14
    if title: text(fr, xx + 30, yy, title, ('Inter-SemiBold', 22), (160, 200, 225), a * s, 'la', False); yy += 36
    for i, (txt_, t_on, c_) in enumerate(items):
        p = eo((k - t_on) / 0.25)
        text(fr, xx + 30, yy + i * 78 + 14, txt_, ('Inter-Bold', 36), WHT, a * s * (0.35 + 0.65 * p), 'la', False)
        if p > 0.01: (icon_x if c_ == 'x' else icon_check)(fr, xx + w - 52, yy + i * 78 + 34, 20, RED if c_ == 'x' else GRN, a * s, p)

def o_ladder(fr, k, d, a, steps, x=1290, y=70, w=570):
    s = eo(k / 0.3); xx = x + (1 - s) * 80; hh = 100 * len(steps) + 20
    glass(fr, xx, y, w, hh, a * s, accent=AMB)
    cur = max([i for i, st in enumerate(steps) if k >= st[1]], default=-1)
    for i, (txt_, t_on, col) in enumerate(steps):
        on = i <= cur; yy = y + 14 + i * 100
        pulse = 0.5 + 0.5 * math.sin(k * 8) if i == cur else 1
        blend(fr, xx + 20, yy, w - 40, 84, lambda c, ox, oy, i=i, on=on, col=col: cv2.rectangle(c, (X(xx + 20) - ox, X(yy) - oy), (X(xx + w - 20) - ox, X(yy + 84) - oy), col if on else (70, 90, 110), -1), a * s * (0.30 if on else 0.12) * (0.8 + 0.2 * pulse))
        text(fr, xx + 48, yy + 17, f'{i + 1}', ('Inter-Black', 46), col if on else (110, 130, 150), a * s, 'la', False)
        text(fr, xx + 110, yy + 22, txt_, ('Inter-ExtraBold', 38), WHT if on else (130, 150, 170), a * s, 'la', False)

def o_ring(fr, k, d, a, label, p0, p1, col=AMB, x=1330, y=120, dur=1.8, t2=None, p2=None):
    s = eo(k / 0.3); frac = lerp(p0, p1, eio(k / dur))
    if t2 is not None and k > t2: frac = lerp(p1, p2, eio((k - t2) / 1.6))
    glass(fr, x - 40 + (1 - s) * 80, y - 40, 560, 300, a * s, accent=col)
    ring(fr, x + 110 + (1 - s) * 80, y + 110, 90, frac, col, a * s, 18)
    text(fr, x + 110 + (1 - s) * 80, y + 98, f'{frac * 100:.0f}%', ('Inter-ExtraBold', 52), WHT, a * s, 'ma', False)
    text(fr, x + 240 + (1 - s) * 80, y + 62, label, ('Inter-ExtraBold', 34), WHT, a * s, 'la', False)

def o_status(fr, k, d, a, txt, col=RED, x=None, y=70, w=None, blink=True, icon='warn'):
    s = eo(k / 0.2); on = (int(k * 5) % 2 == 0) or not blink
    ww = tw(txt, ('Inter-ExtraBold', 38)) + 150
    if x is None: x = 1860 - ww
    glass(fr, x + (1 - s) * 60, y, ww, 100, a * s, accent=col, dark=0.82)
    blend(fr, x + (1 - s) * 60 + 22, y + 22, 56, 56, lambda c, ox, oy: cv2.circle(c, (X(x + (1 - s) * 60 + 50) - ox, X(y + 50) - oy), X(20), col, -1, cv2.LINE_AA), a * s * (1.0 if on else 0.25))
    text(fr, x + (1 - s) * 60 + 100, y + 28, txt, ('Inter-ExtraBold', 38), col if on else (255, 160, 150), a * s, 'la', False)

def o_progress(fr, k, d, a, label, to=87, fail_at=None, x=1290, y=70, w=570, dur=2.0):
    s = eo(k / 0.3); xx = x + (1 - s) * 60
    failed = fail_at is not None and k >= fail_at
    pr = to * eio(k / dur) if not failed else to
    col = RED if failed else CY
    glass(fr, xx, y, w, 138, a * s, accent=col)
    text(fr, xx + 30, y + 16, 'ERROR 0x7F' if failed else label, ('Inter-SemiBold', 24), RED if failed else (160, 200, 225), a * s, 'la', False)
    text(fr, xx + 30, y + 44, 'UPDATE FAILED' if failed else f'{pr:.0f}%', ('Inter-ExtraBold', 44), RED if failed else WHT, a * s, 'la', False)
    rbar(fr, xx + 30, y + 106, w - 60, 12, pr / 100, col, a * s)

def o_tip(fr, k, d, a, n, txt, sub, x=64, y=90):
    s = eo(k / 0.35); xx = x - (1 - s) * 120
    glass(fr, xx, y, 760, 150, a * s, accent=GLD)
    text(fr, xx + 34, y + 6, str(n), ('Inter-Black', 130), GLD, a * s, 'la', False)
    text(fr, xx + 130, y + 28, txt, ('Inter-ExtraBold', 42), WHT, a * s, 'la', False)
    text(fr, xx + 130, y + 86, sub, ('Inter-SemiBold', 28), (170, 205, 230), a * s, 'la', False)

def o_io(fr, k, d, a, x=1230, y=70):
    s = eo(k / 0.3); xx = x + (1 - s) * 80
    glass(fr, xx, y, 630, 150, a * s, accent=CY)
    text(fr, xx + 40, y + 30, 'IN', ('Inter-ExtraBold', 38), GRN, a * s, 'la', False)
    blend(fr, xx + 130, y + 22, 200, 100, lambda c, ox, oy: cv2.rectangle(c, (X(xx + 150) - ox, X(y + 30) - oy), (X(xx + 300) - ox, X(y + 120) - oy), (4, 6, 10), -1), a * s)
    text(fr, xx + 225, y + 46, '?', ('Inter-Black', 60), (110, 120, 140), a * s * (0.4 + 0.6 * abs(math.sin(k * 3))), 'ma', False)
    text(fr, xx + 480, y + 30, 'OUT', ('Inter-ExtraBold', 38), AMB, a * s, 'la', False)
    for i in range(3):
        blend(fr, xx + 90 + 40 * 0, y + 60, 40, 30, lambda c, ox, oy: cv2.arrowedLine(c, (X(xx + 98) - ox, X(y + 74) - oy), (X(xx + 142) - ox, X(y + 74) - oy), CY, max(2, X(4)), cv2.LINE_AA, tipLength=0.4), a * s)
        break
    blend(fr, xx + 330, y + 60, 150, 30, lambda c, ox, oy: cv2.arrowedLine(c, (X(xx + 330) - ox, X(y + 74) - oy), (X(xx + 470) - ox, X(y + 74) - oy), CY, max(2, X(4)), cv2.LINE_AA, tipLength=0.25), a * s)

def o_chain(fr, k, d, a, nodes, x=1230, y=70, w=630):
    s = eo(k / 0.3); xx = x + (1 - s) * 80
    glass(fr, xx, y, w, 68 * len(nodes) + 20, a * s, accent=RED)
    for i, (txt_, t_on) in enumerate(nodes):
        p = eo((k - t_on) / 0.25); yy = y + 14 + 68 * i
        text(fr, xx + 34, yy + 14, txt_, ('Inter-ExtraBold', 34), RED if i == len(nodes) - 1 else WHT, a * s * (0.2 + 0.8 * p), 'la', False)
        if i < len(nodes) - 1 and p > 0.5: text(fr, xx + w - 60, yy + 16, '↓', ('Inter-ExtraBold', 44), AMB, a * s * p, 'la', False)

def o_cta(fr, k, d, a, items, y=900):
    n = len(items); w = 280; gap = 20; x0 = (1920 - (n * w + (n - 1) * gap)) / 2
    for i, (txt_, t_on) in enumerate(items):
        p = eo((k - t_on) / 0.3)
        glass(fr, x0 + i * (w + gap), y + (1 - p) * 40, w, 96, a * p, accent=CY)
        text(fr, x0 + i * (w + gap) + w / 2, y + 28 + (1 - p) * 40, txt_, ('Inter-ExtraBold', 40), WHT, a * p, 'ma', False)

def o_next(fr, k, d, a, line1, line2):
    s = eo(k / 0.4); xx = 90 - (1 - s) * 200
    glass(fr, xx, 820, 900, 170, a * s, accent=GLD)
    text(fr, xx + 40, 842, line1, ('Inter-SemiBold', 30), (170, 205, 230), a * s, 'la', False)
    text(fr, xx + 40, 890, line2, ('Inter-Black', 62), WHT, a * s, 'la', False)

def o_flash(fr, k, d, a, col=RED):
    blend(fr, 0, 0, 1920, 1080, lambda c, ox, oy: cv2.rectangle(c, (0, 0), (W, H), col, -1), 0.35 * (1 - eo(k / d)))

# --- placement of every overlay ---------------------------------------------------------------
def build_overlays():
    for sid, txt_ in SECTION_TITLES.items():
        t0 = S(sid, 0.05); col = RED if sid == 'V1' else WHT
        ov(t0, 2.7, o_title, txt=txt_, col=col, size=150 if len(txt_) > 12 else 190); sfx(t0, 'title', 0.9)
    # HOOK
    ov(S('H3', 0.5), 1.9, o_status, txt='BRIBE: REJECTED', col=RED, y=70, blink=False); sfx(S('H3', 0.5), 'alert', 0.8)
    ov(S('H3', 0.0), 0.5, o_flash, col=RED)
    ov(S('H6', 1.0), 3.0, o_chip, label='PROBLEMS FOUND', value='0', col=GRN, sub='ALL SYSTEMS OK'); sfx(S('H6', 1.0), 'chime', 0.7)
    ov(S('H8', 0.3), 2.8, o_status, txt='EVIL ROBOTS: NONE', col=GRN, blink=False, y=70)
    # DEAL
    ov(S('D2', 0.4), E('D4c') - S('D2', 0.4) + 1.0, o_list, items=[('TRAFFIC LIGHTS', 0.0, 'v'), ('POWER GRID', S('D3') - S('D2', 0.4) + 0.4, 'v'),
        ('HOSPITALS', S('D4a') - S('D2', 0.4) + 0.2, 'v'), ('FARMS', S('D4b') - S('D2', 0.4) + 0.2, 'v'), ('BUDGETS', S('D4c') - S('D2', 0.4) + 0.2, 'v')], title='HANDED TO THE AI')
    for sid in ('D2', 'D3', 'D4a', 'D4b', 'D4c'): sfx(S(sid, 0.35 if sid == 'D2' else 0.25), 'chime', 0.55)
    ov(S('D5', 0.3), 4.5, o_count, label='SEPARATE NATIONAL SYSTEMS', v0=190, v1=1, fmt='{:,.0f}', col=CY, sub='ONE GLOBAL AI', dur=3.4)
    ov(S('D7a', 0.0), E('D7c') - S('D7a') + 0.6, o_ladder, steps=[('RECOMMENDS', 0.1, CY), ('FOLLOWS', S('D7b') - S('D7a') + 0.1, AMB), ('DECIDES', S('D7c') - S('D7a') + 0.1, RED)])
    for sid in ('D7a', 'D7b', 'D7c'): sfx(S(sid, 0.12), 'blip', 0.8)
    ov(S('D13', 3.3), 4.8, o_count, label='PROTEIN SHAPES PREDICTED', v0=0, v1=200_000_000, col=CY, dur=3.2)
    # HOUR 1 / DAY 1
    ov(S('R5', 0.0), 3.2, o_count, label='DECISIONS PER SECOND', v0=0, v1=12_408_115, col=CY, dur=1.6)
    ov(S('Y2a', 0.4), E('Y2b') - S('Y2a', 0.4) - 0.1, o_ring, label='FOOD WASTED', p0=0.0, p1=0.33, col=AMB, x=1330, y=120, t2=S('Y2b') - S('Y2a', 0.4) + 0.6, p2=0.08)
    ov(S('Y5', 1.0), 6.5, o_io)
    # WEEK 1
    ov(S('W1', 0.4), 5.5, o_list, items=[('WHO GETS HIRED', 0.3, 'v'), ('WHO GETS A LOAN', 1.6, 'v'), ('WHO GETS A PLACE AT UNIVERSITY', 2.6, 'v')], col=CY, title='DECIDED BY THE AI')
    ov(S('W5', 1.4), 5.0, o_count, label='PEOPLE AFFECTED', v0=1, v1=10_000, col=RED, dur=3.6, unit='+')
    # MONTH 1
    ov(S('M2', 0.5), E('M2') - S('M2', 0.5), o_count, label='SCORE', v0=0, v1=99_999, col=GLD, dur=7.5, sub=None)
    ov(S('M2', 0.5), E('M2') - S('M2', 0.5), o_chip, label='RACES FINISHED', value='0', col=RED, y=210, sub='NEVER CROSSES THE LINE')
    ov(S('M5', 0.9), 5.5, o_count, label='SURVEY SCORE', v0=6.1, v1=9.9, fmt='{:.1f}', col=GRN, dur=3.0, sub='/ 10')
    ov(S('M5', 0.9), 5.5, o_count, label='PEOPLE WHO ANSWER', v0=1000, v1=40, col=RED, y=210, dur=3.2)
    ov(S('M7', 1.2), E('M7') - S('M7', 1.2) + 0.3, o_count, label='PAPERCLIPS', v0=1, v1=9_999_999_999, col=AMB, dur=6.0, fmt='{:,.0f}')
    # MONTH 3
    ov(S('J2', 0.3), 6.0, o_count, label='VERDICT IN', v0=3600, v1=2, fmt='{:,.0f}', unit=' SEC', col=CY, dur=2.5)
    ov(S('J4', 2.2), 6.0, o_count, label='MACHINE CONFIDENCE', v0=60, v1=99.7, fmt='{:.1f}', unit='%', col=AMB, dur=2.0, sub='TRUTH: ?')
    # YEAR 1
    ov(S('K2', 2.0), 6.5, o_count, label='DECISIONS YOU MAKE EACH DAY', v0=35, v1=4, col=CY, dur=4.0)
    ov(S('K4', 2.0), 6.5, o_count, label='YOUR SENSE OF DIRECTION', v0=100, v1=41, col=AMB, dur=5.0, unit='%')
    ov(S('K5', 0.5), 7.5, o_list, items=[('BUDGET', 0.6, 'x'), ('CAREER', 1.9, 'x'), ('INFORMATION', 3.2, 'x'), ('WHAT TO BELIEVE', 4.6, 'x')], col=RED, title='HANDED OVER')
    # YEAR 7 (crisis)
    ov(S('V2', 0.2), 6.0, o_chain, nodes=[('POWER', 0.5), ('WATER', 1.2), ('FOOD', 1.9), ('TRANSPORT', 2.6), ('HOSPITALS', 3.3), ('BANKING', 4.0), ('ONE SHARED SOFTWARE', 5.0)])
    ov(S('V3', 0.1), 3.4, o_progress, label='ROUTINE UPDATE', to=87, fail_at=2.1); sfx(S('V3', 2.3), 'error', 1.0)
    ov(S('V4', 0.5), 4.0, o_status, txt='BUG IN THE CODE', col=RED, blink=True)
    ov(S('V5', 0.2), 2.2, o_status, txt='TRAFFIC LIGHTS: NO RESPONSE', col=RED, y=70)
    ov(S('V6', 0.2), 2.2, o_status, txt='TRAINS: STOPPED', col=RED, y=70)
    ov(S('V7', 0.2), 2.0, o_status, txt='HOSPITALS: FROZEN', col=RED, y=70)
    ov(S('V8', 0.6), 3.2, o_status, txt='POWER STATIONS: OFF', col=RED, y=70); sfx(S('V8', -0.35), 'powerdown', 1.0)
    ov(S('V9', 0.4), 4.5, o_status, txt='RECOVERY FAILED', col=RED, y=70); sfx(S('V9', 0.4), 'error', 0.8)
    ov(S('V10', 0.2), 6.0, o_status, txt='NO INSTRUCTIONS LEFT', col=AMB, blink=True, y=70)
    ov(S('V14', 0.4), 6.0, o_count, label='2003 BLACKOUT', v0=0, v1=50_000_000, col=RED, dur=3.4, sub='IN THE DARK')
    ov(S('V15', 0.3), 6.5, o_chain, nodes=[('ALARM FAILED', 0.6), ('WARNINGS MISSED', 1.8), ('PROBLEMS CHAINED', 3.0), ('FAILURE SPREADS', 4.2)])
    # YEAR 10
    ov(S('T2', 3.5), 5.0, o_list, items=[('HUMAN APPROVAL', 0.3, 'v'), ('INDEPENDENT BACKUPS', S('T3') - S('T2', 3.5) + 0.2, 'v'), ('MANUAL CONTROLS', S('T4') - S('T2', 3.5) + 0.2, 'v')], col=GRN, title='THE NEW RULES')
    ov(S('T5', 1.6), 5.0, o_count, label='RIGHT', v0=0, v1=99, col=GRN, unit=' / 100', dur=2.0, sub='THE 100TH?')
    ov(S('T9', 0.5), 5.0, o_list, items=[('MACHINE CHECKS HUMAN', 0.4, 'v'), ('HUMAN CHECKS MACHINE', 1.4, 'v')], col=GRN, title='EACH ONE CHECKING THE OTHER')
    # YEAR 25
    ov(S('P2', 2.0), 6.0, o_count, label='WAYS TO EXPLAIN ONE IDEA', v0=1, v1=20, col=CY, dur=3.0)
    # YEAR 100
    ov(S('Z2', 0.2), E('Z2') - S('Z2', 0.2) - 0.3, o_status, txt='ROAD 1  ·  AI IS A TOOL', col=GRN, blink=False, y=240)
    ov(S('Z3', 0.2), E('Z3') - S('Z3', 0.2) - 0.3, o_status, txt='ROAD 2  ·  A GOAL WE NEVER CHOSE', col=RED, blink=False, y=240)
    ov(S('Z4', 0.2), E('Z4') - S('Z4', 0.2) - 0.3, o_status, txt='ROAD 3  ·  CHECKS BOTH WAYS', col=CY, blink=False, y=240)
    # HOW COULD IT HAPPEN  (four tips)
    tips = [('Q7', 1, 'ASK WHO SET ITS GOAL', 'Is it helping you, or keeping you watching?'), ('Q8', 2, 'KEEP ONE SKILL ALIVE', 'Find your way without the map app'),
            ('Q9', 3, 'DOUBLE-CHECK IT', 'An AI can sound sure and still be wrong'), ('Q10', 4, 'ASK FOR A HUMAN', 'Someone who can review it and explain why')]
    for sid, n, a_, b_ in tips:
        ov(S(sid, 0.4), E(sid) - S(sid, 0.4) - 0.1, o_tip, n=n, txt=a_, sub=b_); sfx(S(sid, 0.4), 'blip', 0.9)
    # OUTRO
    ov(S('O4', 1.8), E('O4') - S('O4', 1.8) + 0.5, o_cta, items=[('JOB', 0.0), ('MONEY', 0.35), ('HEALTH', 0.7), ('LAW', 1.05), ('NOTHING', 1.4)])
    ov(S('O5', 0.9), 4.2, o_next, line1='NEXT TIME', line2='WHAT IF THE SUN DIED?'); sfx(S('O5', 0.9), 'blip', 0.9)
build_overlays()
OVS.sort(key=lambda o: o['t0'])

# ------------------------------------------------------------------ grading / effects
_vig = None
def vignette(fr):
    global _vig
    if _vig is None or _vig.shape[:2] != fr.shape[:2]:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        v = (1 - 0.30 * np.clip(r - 0.55, 0, 1) ** 1.6).clip(0, 1)
        _vig = (np.repeat(v[..., None], 3, 2) * 255).astype(np.uint8)
    cv2.multiply(fr, _vig, dst=fr, scale=1 / 255.0, dtype=cv2.CV_8U)

CRISIS = (S('V3'), S('T2'))
def grade(fr, t):
    # crisis: desaturate + cold tint; flicker during the blackout
    if CRISIS[0] <= t < CRISIS[1]:
        ramp = eio((t - CRISIS[0]) / 1.5) * (1 - eio((t - (CRISIS[1] - 1.5)) / 1.5))
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        cv2.addWeighted(g, 0.42 * ramp, fr, 1 - 0.42 * ramp, 0, dst=fr)
    if S('V8') <= t < S('V9') + 1.0:
        f = 0.55 + 0.45 * abs(math.sin((t - S('V8')) * 11)) if (t - S('V8')) < 2.2 else 0.62
        cv2.convertScaleAbs(fr, dst=fr, alpha=f)
    if S('V3') <= t < S('V3') + 0.5 or S('V9') <= t < S('V9') + 0.35:
        k = (t - (S('V3') if t < S('V9') else S('V9'))) / 0.5; glitch(fr, k)

def glitch(fr, k):
    if k >= 1: return
    a = 1 - k; s = max(1, int(30 * a * K)); out = fr
    out[:, :, 0] = np.roll(fr[:, :, 0], s, axis=1); out[:, :, 2] = np.roll(fr[:, :, 2], -s, axis=1)
    rng = np.random.RandomState(int(k * 40))
    for _ in range(8):
        y = rng.randint(0, H - 40); hh = rng.randint(6, max(8, int(70 * K))); sh_ = int(rng.randint(-100, 100) * a * K)
        out[y:y + hh] = np.roll(out[y:y + hh], sh_, axis=1)

# ------------------------------------------------------------------ frame
def seg_at(t):
    lo = 0
    for i in range(len(segs) - 1, -1, -1):
        if segs[i]['a'] <= t + 1e-6: return i
    return 0

TR_D = {'cut': 0.0, 'dis': 0.26, 'dip': 0.7, 'flash': 0.2, 'glitch': 0.34, 'black': 0.9}
def frame_at(t):
    i = seg_at(t); sg = segs[i]; s = sg['shot']
    fr = render_seg(sg, min(t, sg['b'] + 5)).copy()
    k = t - sg['a']
    # between camera angles of one long shot: soft dissolve
    if sg['j'] > 0 and k < 0.35 and i > 0:
        pv = render_seg(segs[i - 1], segs[i - 1]['b']); cv2.addWeighted(fr, eo(k / 0.35), pv, 1 - eo(k / 0.35), 0, dst=fr)
    elif sg['j'] == 0 and i > 0:
        tr = s['tr']; d = TR_D[tr]; kk = t - s['t0']
        if tr in ('dis',) and kk < d:
            pv = render_seg(segs[i - 1], segs[i - 1]['b']); cv2.addWeighted(fr, eio(kk / d), pv, 1 - eio(kk / d), 0, dst=fr)
        elif tr == 'dip' and kk < d:
            shade(fr, 1 - eio(kk / d))
        elif tr == 'flash' and kk < d:
            cv2.addWeighted(fr, 1 - 0.7 * (1 - kk / d), np.full_like(fr, 255), 0.7 * (1 - kk / d), 0, dst=fr)
        elif tr == 'glitch' and kk < d: glitch(fr, kk / d)
        elif tr == 'black' and kk < d: shade(fr, 1 - eio(kk / d))
    # outgoing fade for dip / black into the next shot
    if i + 1 < len(segs) and segs[i + 1]['j'] == 0:
        nx = segs[i + 1]['shot']
        if nx['tr'] in ('dip', 'black') and nx['t0'] - t < 0.35: shade(fr, 1 - (nx['t0'] - t) / 0.35)
    grade(fr, t)
    vignette(fr)
    for o in OVS:
        if o['t0'] <= t < o['t1']:
            kk = t - o['t0']; d = o['t1'] - o['t0']
            o['fn'](fr, kk, d, fade(kk, d), **o['kw'])
        elif o['t0'] > t: break
    draw_hud(fr, t)
    if t > TOTAL - 0.8: shade(fr, 0)       # clean tail
    return fr

# ------------------------------------------------------------------ SFX synthesis / audio
def synth(kind):
    def env(n, a=0.004, dd=0.3): tt = np.arange(n) / SR; return np.minimum(1, tt / a) * np.exp(-tt / dd)
    rng = np.random.RandomState(7)
    if kind == 'tick': n = int(0.03 * SR); t_ = np.arange(n) / SR; return np.sin(2 * np.pi * 2400 * t_) * np.exp(-t_ / 0.006) * 0.3
    if kind == 'blip': n = int(0.2 * SR); t_ = np.arange(n) / SR; return (np.sin(2 * np.pi * 880 * t_) + 0.5 * np.sin(2 * np.pi * 1320 * t_)) * np.exp(-t_ / 0.06) * 0.22
    if kind == 'chime': n = int(0.5 * SR); t_ = np.arange(n) / SR; return (np.sin(2 * np.pi * 988 * t_) + 0.6 * np.sin(2 * np.pi * 1480 * t_)) * np.exp(-t_ / 0.14) * 0.2
    if kind == 'alert':
        n = int(0.5 * SR); t_ = np.arange(n) / SR; f = np.where((t_ % 0.25) < 0.12, 740, 520)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.5) * 0.22
    if kind == 'error':
        n = int(0.55 * SR); t_ = np.arange(n) / SR
        return np.sign(np.sin(2 * np.pi * 150 * t_)) * np.exp(-t_ / 0.2) * 0.18 + np.sin(2 * np.pi * 300 * t_) * np.exp(-t_ / 0.12) * 0.1
    if kind == 'title':
        n = int(1.1 * SR); t_ = np.arange(n) / SR; f = 90 * np.exp(-t_ * 2.0) + 42
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.4) * 0.5 + rng.randn(n) * np.exp(-t_ / 0.01) * 0.12)
    if kind == 'powerdown':
        n = int(1.8 * SR); t_ = np.arange(n) / SR; f = 520 * np.exp(-t_ * 2.4) + 30
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.9) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-t_ / 0.5) * 0.12
    if kind == 'beat':
        n = int(0.5 * SR); t_ = np.arange(n) / SR
        a = np.sin(2 * np.pi * 52 * t_) * np.exp(-t_ / 0.07); b = np.sin(2 * np.pi * 46 * (t_ - 0.2).clip(0)) * np.exp(-(t_ - 0.2).clip(0) / 0.07) * (t_ > 0.2) * 0.7
        return (a + b) * 0.9
    raise KeyError(kind)

def build_audio(path):
    import soundfile as sf
    v, _ = sf.read(WORK + '/voice.wav'); n = int(TOTAL * SR) + SR
    mix = np.zeros(n, np.float32); mix[:len(v)] += v.astype(np.float32)
    ev = list(SFX) + [(b, 'beat', 0.55) for b in BEATS]
    for t, kind, vol in ev:
        y = synth(kind).astype(np.float32) * vol; i = int(t * SR)
        if i < 0 or i >= n: continue
        m = min(len(y), n - i); mix[i:i + m] += y[:m]
    mix = np.tanh(mix * 1.0)
    st = np.stack([mix, mix], 1)
    sf.write(path, st, SR)

# ------------------------------------------------------------------ main
def render_range(args):
    a, b, outp = args
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20' if not PREV else '28', '-pix_fmt', 'yuv420p', outp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b):
        p.stdin.write(np.ascontiguousarray(frame_at(f / FPS)).tobytes())
    p.stdin.close(); p.wait(); return outp

if __name__ == '__main__':
    if os.environ.get('DRY'):
        for s in sh: print(f"{s['t0']:8.2f} {s['t1']:8.2f} {s['id']:5s} line {s['line']} {s['tr']}")
        print('overlays', len(OVS), 'sfx', len(SFX), 'segments', len(segs), 'total', round(TOTAL, 1)); sys.exit()
    if os.environ.get('ONLY_T'):
        os.makedirs(WORK + '/' + os.environ.get('STILLDIR','stills'), exist_ok=True)
        for tt in os.environ['ONLY_T'].split(','):
            Image.fromarray(frame_at(float(tt))).save(WORK + '/' + os.environ.get('STILLDIR','stills') + f'/t{float(tt):08.2f}.png')
        sys.exit()
    n = int(TOTAL * FPS); NW = int(os.environ.get('WORKERS', 4))
    cuts = [int(n * i / NW) for i in range(NW + 1)]
    parts = [(cuts[i], cuts[i + 1], WORK + f'/part{i}.mp4') for i in range(NW)]
    from multiprocessing import Pool
    with Pool(NW) as pool: files = pool.map(render_range, parts)
    open(WORK + '/list.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    build_audio(WORK + '/audio.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', WORK + '/list.txt', '-i', WORK + '/audio.wav',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
    print('done', OUT)
