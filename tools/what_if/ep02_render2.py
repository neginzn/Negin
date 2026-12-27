"""EP02 build v2.
Changes after Negin's review of v1:
 - no heartbeat pulse in the hook
 - HUD v2 (segmented AI CONTROL / HUMAN SAY meters, scanner line, status line) placed in the emptiest corner of every shot
 - motion graphics never sit on the footage: while an explainer is on, the picture shrinks into a card on the left and the
   graphic lives in its own panel on the right (like EP01); small corner tags only where the corner is empty
 - long shots are cut every ~5 s (wide -> hand-picked crop -> wide ...), never a static picture for 10+ seconds
usage: python ep02_render2.py WORK OUT.mp4          full render
       ONLY_T=12.5,300 python ep02_render2.py WORK x   stills -> WORK/<STILLDIR>/
       DRY=1 ...                                      timeline report
       PREVIEW=1 ...                                  640x360
"""
import json, os, sys, math, subprocess, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ep02_shots import SHOTS, HUD, SECTION_TITLES
from ep02_extra import EXTRA
import ep02_panels as PN

REPO = '/home/user/Negin'
IMG = REPO + '/assets/what-if/shots/ep02/'
WORK = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else 'ep02.mp4'
PREV = bool(os.environ.get('PREVIEW'))
W, H, FPS, SR = (640, 360, 30, 44100) if PREV else (1920, 1080, 30, 44100)
K = W / 1920.0
TL = json.load(open(WORK + '/timeline.json'))
LINES = {l['id']: l for l in TL['lines']}
TOTAL = TL['total']
CY = (90, 214, 255); RED = (255, 72, 62); AMB = (255, 178, 60); WHT = (255, 255, 255); GRN = (96, 228, 140); ICE = (200, 235, 255); GLD = (255, 207, 90)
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
def X(v): return int(round(v * K))

# ------------------------------------------------------------------ shot timeline
def P(line, phrase=None, off=0.0):
    l = LINES[str(line)]
    if phrase is None: return l['words'][0]['s'] + off
    pt = [norm(x) for x in phrase.split() if norm(x)]
    ws = [norm(w['w']) for w in l['words']]
    for i in range(len(ws) - len(pt) + 1):
        if ws[i:i + len(pt)] == pt: return l['words'][i]['s'] + off
    raise KeyError((line, phrase))

def lkey(i): return float(str(i).replace('62b', '62.5'))
FIRST = set(SECTION_TITLES) | {'O2'}
sh = []
for i, (sid, line, phrase, tr, cam) in enumerate(SHOTS):
    if i == 0: t0 = 0.0
    elif sid in FIRST: t0 = max(l['g1'] for l in TL['lines'] if lkey(l['id']) < lkey(line)) + 0.45
    else: t0 = P(line, phrase) - 0.10
    sh.append(dict(id=sid, line=line, tr=tr, cam=cam, t0=t0))
for i, s in enumerate(sh): s['t1'] = sh[i + 1]['t0'] if i + 1 < len(sh) else TOTAL
SHOT = {s['id']: s for s in sh}
def S(sid, off=0.0): return SHOT[sid]['t0'] + off
def E(sid, off=0.0): return SHOT[sid]['t1'] + off

# ------------------------------------------------------------------ camera segments
def cam_of(style):
    # (zoom0, zoom1, cx0, cy0, cx1, cy1): only gentle moves (Negin: too many zooms are not wanted)
    return {'in': (1.0, 1.06, .5, .5, .5, .5), 'out': (1.07, 1.0, .5, .5, .5, .5), 'punch': (1.0, 1.12, .5, .5, .5, .5),
            'inL': (1.03, 1.08, .53, .5, .47, .5), 'inR': (1.03, 1.08, .47, .5, .53, .5), 'panL': (1.06, 1.06, .54, .5, .46, .5),
            'panR': (1.06, 1.06, .46, .5, .54, .5), 'up': (1.05, 1.05, .5, .54, .5, .46)}[style]
def sentence_cuts(s, n):
    """times (n-1) near even splits that sit on sentence starts of the spoken words"""
    ws = [w for l in TL['lines'] if l['g1'] > s['t0'] and l['g0'] < s['t1'] for w in l['words'] if s['t0'] + 1.0 < w['s'] < s['t1'] - 1.0]
    starts = [ws[i]['s'] for i in range(1, len(ws)) if ws[i - 1]['w'].rstrip('"\u201d\u2019\'').endswith(('.', '?', '!'))]
    d = s['t1'] - s['t0']; cuts = []
    for j in range(1, n):
        tgt = s['t0'] + d * j / n
        cands = [t for t in starts if t > (cuts[-1] if cuts else s['t0']) + 2.5]
        cuts.append(min(cands, key=lambda t: abs(t - tgt)) - 0.12 if cands else tgt)
    return cuts
segs = []
SEGIMG = []
for s in sh:
    d = s['t1'] - s['t0']
    extra = [e for e in EXTRA.get(s['id'], []) if os.path.exists(IMG + e + '.jpg')]
    ids = [s['id']] + extra
    cuts = sentence_cuts(s, len(ids)) if len(ids) > 1 else []
    bounds = [s['t0']] + cuts + [s['t1']]
    for j, iid in enumerate(ids):
        style = s['cam'] if j == 0 else ['in', 'inL', 'out', 'inR'][j % 4]
        segs.append(dict(shot=s, a=bounds[j], b=bounds[j + 1], cam=cam_of(style), j=j, crop=False, img=iid))

_img = {}
def load_img(sid):
    if sid not in _img: _img[sid] = cv2.cvtColor(cv2.imread(IMG + sid + '.jpg'), cv2.COLOR_BGR2RGB)
    return _img[sid]

def render_seg(sg, t, w=None, h=None):
    w = w or W; h = h or H
    im = load_img(sg['img']); ih, iw = im.shape[:2]
    p = eio(clamp((t - sg['a']) / max(0.01, sg['b'] - sg['a'])))
    z0, z1, x0, y0, x1, y1 = sg['cam']
    z = lerp(z0, z1, p); cx = lerp(x0, x1, p); cy = lerp(y0, y1, p)
    cw0 = min(iw, ih * 16 / 9); ch0 = cw0 * 9 / 16
    cw = cw0 / z; chh = cw * 9 / 16
    px = clamp(cx * iw, cw / 2, iw - cw / 2); py = clamp(cy * ih, chh / 2, ih - chh / 2)
    s = w / cw
    M = np.array([[s, 0, -s * (px - cw / 2)], [0, s, -s * (py - chh / 2)]], np.float32)
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA if s < 0.9 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# ------------------------------------------------------------------ corner choice for HUD / tags
CORNERS = ['TL', 'TR', 'BL', 'BR']
def corner_scores(sg):
    fr = render_seg(sg, (sg['a'] + sg['b']) / 2, 480, 270)
    lab = cv2.cvtColor(cv2.GaussianBlur(fr, (0, 0), 2), cv2.COLOR_RGB2LAB).astype(np.float32)
    dist = np.linalg.norm(lab - cv2.GaussianBlur(lab, (0, 0), 25), axis=2)
    lap = np.abs(cv2.Laplacian(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY).astype(np.float32), cv2.CV_32F))
    sal = cv2.GaussianBlur(dist, (0, 0), 3) * 1.0 + cv2.GaussianBlur(lap, (0, 0), 3) * 2.0
    rw, rh = int(480 * 640 / 1920), int(270 * 140 / 1080); mx, my = int(480 * 44 / 1920), int(270 * 40 / 1080)
    reg = {'TL': (mx, my), 'TR': (480 - mx - rw, my), 'BL': (mx, 270 - my - rh), 'BR': (480 - mx - rw, 270 - my - rh)}
    return {c: float(sal[y:y + rh, x:x + rw].mean()) * (1.0 + 0.10 * CORNERS.index(c)) for c, (x, y) in reg.items()}

HUDC = []     # chosen HUD corner per segment (hysteresis)
SEGSC = []
_prev = 'TL'
for sg in segs:
    sc = corner_scores(sg); SEGSC.append(sc)
    best = min(sc, key=sc.get)
    c = _prev if sc[_prev] <= 1.30 * sc[best] else best
    HUDC.append(c); _prev = c
SEGT = [sg['a'] for sg in segs]
def seg_index(t):
    lo, hi = 0, len(segs) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if segs[mid]['a'] <= t + 1e-6: lo = mid
        else: hi = mid - 1
    return lo
def corner_xy(c, w, h):
    return {'TL': (44, 40), 'TR': (1920 - 44 - w, 40), 'BL': (44, 1080 - 40 - h), 'BR': (1920 - 44 - w, 1080 - 40 - h)}[c]
def free_corner(si, exclude):
    sc = SEGSC[si]
    return min((c for c in CORNERS if c not in exclude), key=lambda c: sc[c])

# ------------------------------------------------------------------ drawing helpers
def region(x, y, w, h): return max(0, X(x)), max(0, X(y)), min(W, X(x + w)), min(H, X(y + h))
def glass(fr, x, y, w, h, a=1.0, r=20, accent=CY, dark=0.74, border=True):
    if a <= 0.01: return
    x0, y0, x1, y1 = region(x, y, w, h)
    if x1 <= x0 or y1 <= y0: return
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    bl = cv2.GaussianBlur(reg, (0, 0), max(2, 12 * K))
    g = bl * (1 - dark) + np.array((6, 14, 30), np.float32) * dark
    m = np.zeros((y1 - y0, x1 - x0), np.float32); rr = X(r)
    cv2.rectangle(m, (rr, 0), (x1 - x0 - rr, y1 - y0), 1, -1); cv2.rectangle(m, (0, rr), (x1 - x0, y1 - y0 - rr), 1, -1)
    for cx_, cy_ in [(rr, rr), (x1 - x0 - rr, rr), (rr, y1 - y0 - rr), (x1 - x0 - rr, y1 - y0 - rr)]: cv2.circle(m, (cx_, cy_), rr, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.7)[..., None] * a
    fr[y0:y1, x0:x1] = (reg * (1 - m) + g * m).astype(np.uint8)
    if border:
        sub = fr[y0:y1, x0:x1]; ov = sub.copy()
        cv2.rectangle(ov, (rr // 3, rr // 3), (x1 - x0 - rr // 3, y1 - y0 - rr // 3), accent, max(1, X(2)), cv2.LINE_AA)
        fr[y0:y1, x0:x1] = cv2.addWeighted(ov, 0.30 * a, sub, 1 - 0.30 * a, 0)
def shade(fr, a):
    if a > 0.001: cv2.convertScaleAbs(fr, dst=fr, alpha=1 - a)
def blend(fr, x, y, w, h, fn, a=1.0):
    x0, y0, x1, y1 = region(x, y, w, h)
    if x1 <= x0 or y1 <= y0 or a <= 0.01: return
    sub = fr[y0:y1, x0:x1]; c = sub.copy(); fn(c, x0, y0)
    fr[y0:y1, x0:x1] = cv2.addWeighted(c, a, sub, 1 - a, 0)
def text(fr, x, y, s, f, col=WHT, a=1.0, anchor='la', sh_=True):
    if a <= 0.01 or not s: return
    ft = font(*f); bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), s, font=ft, anchor=anchor)
    pad = 8; px, py = X(x) + bb[0] - pad, X(y) + bb[1] - pad
    x0, y0, x1, y1 = max(0, px), max(0, py), min(W, px + bb[2] - bb[0] + 2 * pad), min(H, py + bb[3] - bb[1] + 2 * pad)
    if x1 <= x0 or y1 <= y0: return
    im = Image.fromarray(fr[y0:y1, x0:x1].copy()); d = ImageDraw.Draw(im); ox, oy = X(x) - x0, X(y) - y0
    if sh_: d.text((ox + max(1, X(3)), oy + max(1, X(3))), s, font=ft, fill=(0, 0, 0), anchor=anchor)
    d.text((ox, oy), s, font=ft, fill=col, anchor=anchor)
    arr = np.asarray(im); fr[y0:y1, x0:x1] = cv2.addWeighted(arr, a, fr[y0:y1, x0:x1], 1 - a, 0) if a < 1 else arr
def tw(s, f): return font(*f).getlength(s) / K

# ------------------------------------------------------------------ HUD v2
HK = []
for s_ in sh:
    if s_['id'] in HUD:
        v = HUD[s_['id']]; HK.append((s_['t0'], v[0], v[1], v[2], v[3] if len(v) > 3 else None))
HUD_ON = S('D1') + 0.3
HUD_HIDE = [(S('Q6'), S('O2')), (S('O4'), 1e9)]
STATUS = [  # (t0, t1, text, colour)
 (S('V3', 1.8), S('V4'), 'UPDATE FAILED', RED), (S('V4', 0.3), S('V5'), 'BUG IN THE CODE', RED), (S('V5', 0.2), S('V6'), 'TRAFFIC LIGHTS: NO RESPONSE', RED),
 (S('V6', 0.2), S('V7'), 'TRAINS: STOPPED', RED), (S('V7', 0.2), S('V8'), 'HOSPITALS: FROZEN', RED), (S('V8', 0.5), S('V9'), 'POWER STATIONS: OFF', RED),
 (S('V9', 0.4), S('V10'), 'RECOVERY FAILED', RED), (S('V10', 0.2), S('V13'), 'NO INSTRUCTIONS LEFT', AMB)]
def hud_values(t):
    cur = max([i for i, k in enumerate(HK) if t >= k[0] - 1e-6], default=0)
    k = HK[cur]; pk = HK[cur - 1] if cur > 0 else (0, k[1], k[2], k[3], None)
    p = eio((t - k[0]) / (0.5 if k[1] == pk[1] and abs(k[2] - pk[2]) < 25 else 1.3))
    return (k[1] if (p > 0.3 or k[1] == pk[1]) else pk[1]), lerp(pk[2], k[2], p), lerp(pk[3], k[3], p), k[4]

HW, HH = 640, 140
def draw_hud(fr, t, si, m_panel):
    if t < HUD_ON: return
    for a, b in HUD_HIDE:
        if a <= t < b: return
    lab, ai, hu, mode = hud_values(t)
    sl = eo((t - HUD_ON) / 0.7)
    c = HUDC[si]; x, y = corner_xy(c, HW, HH)
    px, py = (56, 140)                    # fixed spot above the picture card while an explainer is up
    # slide between corners at a cut, and into the panel position
    prev_c = HUDC[si - 1] if si > 0 else c; tt = t - segs[si]['a']
    if prev_c != c and tt < 0.35:
        x0, y0 = corner_xy(prev_c, HW, HH); q = eo(tt / 0.35); x = lerp(x0, x, q); y = lerp(y0, y, q)
    x = lerp(x, px, m_panel); y = lerp(y, py, m_panel)
    off = (1 - sl) * (-HW - 60 if x < 900 else HW + 60)
    x += off
    err = mode == 'err'; aic = RED if (err or ai > 85) else (AMB if ai >= 60 else CY)
    glass(fr, x, y, HW, HH, 1.0, r=18, accent=RED if err else CY, dark=0.80)
    # header
    blink = 0.55 + 0.45 * math.sin(t * 6)
    stat = next((s for s in STATUS if s[0] <= t < s[1]), None)
    blend(fr, x + 16, y + 14, 14, 14, lambda c_, ox, oy: cv2.circle(c_, (X(x + 23) - ox, X(y + 21) - oy), X(6), (RED if (err or stat) else GRN), -1, cv2.LINE_AA), 0.4 + 0.6 * blink)
    text(fr, x + 40, y + 9, lab, ('Inter-ExtraBold', 26), ICE, 1.0, 'la', False)
    if stat:
        on = int((t - stat[0]) * 4) % 2 == 0 or (t - stat[0]) < 0.3
        text(fr, x + HW - 18, y + 11, stat[2], ('Inter-ExtraBold', 19), stat[3], 1.0 if on else 0.35, 'ra', False)
    else:
        text(fr, x + HW - 18, y + 11, 'SYSTEM ONLINE' if not err else 'UNSTABLE', ('Inter-SemiBold', 16), (130, 175, 205), 0.9, 'ra', False)
    # two segmented meters
    NSEG = 32
    for row, (nm, val, col) in enumerate((('AI CONTROL', ai, aic), ('HUMAN SAY', hu, GRN if hu >= 30 else (AMB if hu >= 10 else RED)))):
        yy = y + 52 + row * 42
        if mode == 'good' and row == 1: col = GRN
        text(fr, x + 20, yy, nm, ('Inter-Bold', 19), (150, 195, 225), 1.0, 'la', False)
        vtxt = 'ERR' if (err and row == 0 and ai < 50 and int(t * 6) % 2 == 0) else f'{val:.0f}%'
        text(fr, x + HW - 18, yy - 6, vtxt, ('Inter-ExtraBold', 28), col, 1.0, 'ra', False)
        bx0 = x + 190; bw = HW - 190 - 118; sw = bw / NSEG
        def fn(c_, ox, oy, bx0=bx0, yy=yy, sw=sw, col=col, val=val, row=row):
            on_n = val / 100 * NSEG
            for i in range(NSEG):
                lit = i < int(on_n) or (i < on_n and (on_n - int(on_n)) > 0.5)
                flick = err and row == 0 and (int(t * 20 + i * 3) % 11 == 0)
                cc = col if (lit and not flick) else (62, 82, 108)
                hh = 22 if (lit and not flick) else 12
                x0_ = X(bx0 + i * sw) - ox; x1_ = X(bx0 + i * sw + sw * 0.72) - ox; cy_ = X(yy + 16) - oy
                cv2.rectangle(c_, (x0_, cy_ - X(hh / 2)), (x1_, cy_ + X(hh / 2)), cc, -1)
        blend(fr, bx0 - 4, yy - 4, bw + 8, 40, fn, 1.0)
    # scanner sweep
    sx = x + 12 + ((t * 0.5) % 1.0) * (HW - 24)
    blend(fr, x, y, HW, HH, lambda c_, ox, oy: cv2.line(c_, (X(sx) - ox, X(y + 6) - oy), (X(sx) - ox, X(y + HH - 6) - oy), (190, 240, 255), max(1, X(2)), cv2.LINE_AA), 0.16)

# ------------------------------------------------------------------ explainer panels (own space, never on the footage)
CARD = (56, 300, 1080, 608)
PNL = (1196, 76)
PANEL_SPECS = []
def pspec(name, t0, t1, cues=None): PANEL_SPECS.append(dict(name=name, t0=t0, t1=t1, cu=cues or {}))
def build_panels():
    c = lambda line, ph, base: P(line, ph) - base
    t = S('D2') - 0.1; pspec('handed', t, E('D4c') + 0.35, dict(r0=0.0, r1=S('D3') - t + 0.3, r2=S('D4a') - t, r3=S('D4b') - t, r4=S('D4c') - t))
    t = S('D5') + 0.2; pspec('network', t, E('D5') - 0.15, dict(merge=c(10, 'one global AI', t) - 0.6))
    t = S('D7a'); pspec('authority', t, E('D7c') + 0.4, dict(s2=S('D7b') - t, s3=S('D7c') - t))
    t = S('D13') + 0.2; pspec('protein', t, E('D13') - 0.2)
    t = S('R5') + 0.1; pspec('decisions', t, E('R5') - 0.05)
    t = S('Y2a') + 0.3; pspec('food', t, E('Y2b') - 0.15, dict(waste=c(31, 'Roughly a third', t), send=c(31, 'The AI tracks', t)))
    t = P(37, 'Some AI systems') - 0.2; pspec('blackbox', t, E('Y5') - 0.1, dict(out=c(37, 'You see what comes out', t), dark=c(37, 'The middle is dark', t)))
    t = P(40, 'Who gets hired') - 0.7; pspec('decided', t, E('W1') + 0.2, dict(l0=P(40, 'Who gets hired') - t, l1=P(40, 'who gets a loan') - t, l2=P(40, 'who gets a place') - t, end=99))
    t = P(48, 'And applies') - 0.3; pspec('multiply', t, E('W5') - 0.1)
    t = S('M2') + 0.3; pspec('race', t, E('M2') - 0.3)
    t = S('M5') + 0.1; pspec('survey', t, E('M5') - 0.05, dict(gone=c(59, 'to stop unhappy', t)))
    t = S('M7') + 0.3; pspec('clips', t, E('M7') - 0.3)
    t = S('J2') + 0.2; pspec('verdict', t, E('J2') - 0.1, dict(verdict=c(66, 'the same recommendation', t)))
    t = P(70, 'A system can show') - 0.3; pspec('conf', t, E('J4') - 0.05, dict(truth=c(70, 'But confidence', t)))
    t = S('K2') + 0.8; pspec('perday', t, E('K2') - 0.1, dict(shift=P(74, 'No comparing') - t - 0.3))
    t = P(77, 'Think of a map') - 0.3; pspec('compass', t, E('K4') - 0.1, dict(lost=c(77, 'struggle to find', t)))
    t = P(79, 'Planning a budget') - 0.4; pspec('handedover', t, E('K5') + 0.2, dict(r0=0.4, r1=P(79, 'Choosing a career') - t, r2=P(79, 'Comparing information') - t, r3=P(79, 'Even deciding') - t, end=99))
    t = S('V2') + 0.2; pspec('hub', t, E('V2') - 0.1, dict(crash=99, **{f'n{i}': 0.3 + i * 1.5 for i in range(6)}))
    t = S('V14') + 0.2; pspec('blackout', t, E('V14') - 0.1)
    t = S('V15') + 0.05; pspec('chain', t, E('V15') + 0.1, dict(c0=c(91, 'A failed alarm', t), c1=c(91, 'missed warnings', t), c2=c(91, 'a chain of', t), c3=c(91, 'let the failure', t), end=99))
    t = S('T2') + 3.3; pspec('rules', t, E('T4') - 0.1, dict(r0=0.1, r1=S('T3') - t + 0.1, r2=S('T4') - t + 0.1, safe=P(97, 'And people are trained') - t))
    t = P(98, 'If the AI is right') - 0.3; pspec('ninetynine', t, E('T5') - 0.05)
    t = S('T9') + 0.1; pspec('mutual', t, E('T9') - 0.05, dict(end=P(103, 'It\'s each one') - t if False else 3.5))
    t = S('P2') + 0.3; pspec('ways', t, E('P2') - 0.05)
    for sid, n, kind, ln, ph in (('Q7', 1, 'goal', 133, 'ask who set'), ('Q8', 2, 'skill', 134, 'Keep one skill'), ('Q9', 3, 'check', 135, 'Double-check'), ('Q10', 4, 'human', 136, 'ask whether')):
        t = S(sid) + 0.1; pspec('tip', t, E(sid) - 0.05, dict(kind=kind, n=n))
build_panels()
PANEL_SPECS.sort(key=lambda p: p['t0'])
PIN, POUT = 0.65, 0.5

def panel_state(t):
    for p in PANEL_SPECS:
        if p['t0'] - 0.05 <= t < p['t1'] + POUT:
            m = min(eio((t - p['t0']) / PIN), eio((p['t1'] + POUT - t) / POUT) if t > p['t1'] else 1.0)
            return p, clamp(m)
        if p['t0'] > t: break
    return None, 0.0

_bgbase = None
def compose_panel(fr, t, p, m):
    k = t - p['t0']; d = p['t1'] - p['t0']
    small = cv2.resize(fr, (max(8, W // 20), max(8, H // 20)), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1.2), (W, H), interpolation=cv2.INTER_CUBIC)
    bg = (bg.astype(np.float32) * 0.30 + np.array((6, 10, 22), np.float32) * 0.70).astype(np.uint8)
    out = cv2.addWeighted(fr, 1 - m, bg, m, 0)
    # picture -> card
    x0 = lerp(0, X(CARD[0]), m); y0 = lerp(0, X(CARD[1]), m); w = lerp(W, X(CARD[2]), m); h = lerp(H, X(CARD[3]), m)
    ix0, iy0, iw, ih = int(round(x0)), int(round(y0)), max(8, int(round(w))), max(8, int(round(h)))
    pic = cv2.resize(fr, (iw, ih), interpolation=cv2.INTER_AREA)
    if m > 0.02:
        mask = np.zeros((ih, iw), np.float32); rr = max(2, int(X(22) * m)); cv2.rectangle(mask, (rr, 0), (iw - rr, ih), 1, -1); cv2.rectangle(mask, (0, rr), (iw, ih - rr), 1, -1)
        for cx_, cy_ in ((rr, rr), (iw - rr, rr), (rr, ih - rr), (iw - rr, ih - rr)): cv2.circle(mask, (cx_, cy_), rr, 1, -1, cv2.LINE_AA)
        mask = cv2.GaussianBlur(mask, (0, 0), 0.8)[..., None]
        # glow
        gl = np.zeros_like(out); cv2.rectangle(gl, (ix0 - 4, iy0 - 4), (ix0 + iw + 4, iy0 + ih + 4), (60, 160, 255), max(2, X(6)))
        out = cv2.add(out, cv2.convertScaleAbs(cv2.GaussianBlur(gl, (0, 0), max(2, X(14))), alpha=0.55 * m))
        ya, yb, xa, xb = max(0, iy0), min(H, iy0 + ih), max(0, ix0), min(W, ix0 + iw)
        sub = out[ya:yb, xa:xb].astype(np.float32); pm = pic[ya - iy0:yb - iy0, xa - ix0:xb - ix0].astype(np.float32); mm = mask[ya - iy0:yb - iy0, xa - ix0:xb - ix0]
        out[ya:yb, xa:xb] = (sub * (1 - mm) + pm * mm).astype(np.uint8)
        cv2.rectangle(out, (ix0, iy0), (ix0 + iw, iy0 + ih), (110, 200, 255), max(1, X(2)), cv2.LINE_AA) if m > 0.98 else None
    # panel on the right
    pm_ = eo(m)
    if pm_ > 0.02:
        img = PN.render(p['name'], max(0.0, k), d, p['cu'])
        pw, ph_ = X(PN.PW), X(PN.PH)
        if (pw, ph_) != (img.shape[1], img.shape[0]): img = cv2.resize(img, (pw, ph_), interpolation=cv2.INTER_AREA)
        px = X(PNL[0]) + int((1 - pm_) * X(260)); py = X(PNL[1])
        xa, xb = max(0, px), min(W, px + pw)
        if xb > xa:
            sub = out[py:py + ph_, xa:xb]; pi = img[:, xa - px:xb - px]
            rm = np.zeros((ph_, pw), np.float32); rr = X(26); cv2.rectangle(rm, (rr, 0), (pw - rr, ph_), 1, -1); cv2.rectangle(rm, (0, rr), (pw, ph_ - rr), 1, -1)
            for cx_, cy_ in ((rr, rr), (pw - rr, rr), (rr, ph_ - rr), (pw - rr, ph_ - rr)): cv2.circle(rm, (cx_, cy_), rr, 1, -1, cv2.LINE_AA)
            rm = (cv2.GaussianBlur(rm, (0, 0), 0.8)[:, xa - px:xb - px, None]) * pm_
            out[py:py + ph_, xa:xb] = (sub.astype(np.float32) * (1 - rm) + pi.astype(np.float32) * rm).astype(np.uint8)
            cv2.rectangle(out, (px, py), (px + pw, py + ph_), (110, 200, 255), max(1, X(2)), cv2.LINE_AA) if pm_ > 0.98 else None
    return out

# ------------------------------------------------------------------ overlays that stay on footage (small, in the emptiest corner)
OVS = []; SFX = []
def ov(t0, d, fn, **kw): OVS.append(dict(t0=t0, t1=t0 + d, fn=fn, kw=kw))
def sfx(t, kind, vol=1.0): SFX.append((t, kind, vol))
def fade(k, d, i=0.3, o=0.35): return eo(k / i) * (1 - eo((k - (d - o)) / o)) if d > i + o else eo(k / i)

def o_title(fr, k, d, a, txt, col=WHT, size=190, **_):
    shade(fr, 0.38 * a)
    ox = -90 * (1 - eo(k / 0.5)); lw = tw(txt, ('Inter-Black', size))
    text(fr, 150 + ox, 440, txt, ('Inter-Black', size), col, a, 'la', True)
    ln = lw * eo((k - 0.1) / 0.7)
    blend(fr, 150, 700, ln + 10, 16, lambda c, ox_, oy_: cv2.rectangle(c, (X(150) - ox_, X(704) - oy_), (X(150 + ln) - ox_, X(712) - oy_), CY, -1), a)

def o_tag(fr, k, d, a, txt, col=CY, big=None, si=0, **_):
    """compact tag in the emptiest corner that is not used by the HUD"""
    excl = {HUDC[si]}
    c = free_corner(si, excl); wv = tw(txt, ('Inter-ExtraBold', 34)) + 120 + (tw(big, ('Inter-Black', 54)) + 24 if big else 0); h_ = 96
    x, y = corner_xy(c, wv, h_); s = eo(k / 0.25); x += (1 - s) * (160 if 'R' in c else -160)
    glass(fr, x, y, wv, h_, a * s, accent=col, dark=0.82)
    blend(fr, x + 22, y + 26, 44, 44, lambda c_, ox, oy: cv2.circle(c_, (X(x + 44) - ox, X(y + 48) - oy), X(14), col, -1, cv2.LINE_AA), a * s * (0.5 + 0.5 * math.sin(k * 8) ** 2))
    xx = x + 84
    if big: text(fr, xx, y + 14, big, ('Inter-Black', 54), col, a * s, 'la', False); xx += tw(big, ('Inter-Black', 54)) + 24
    text(fr, xx, y + 28, txt, ('Inter-ExtraBold', 34), WHT, a * s, 'la', False)

def o_opt2(fr, k, d, a, t_a, t_b, **_):
    """two-option card for the question 'better decisions OR letting it decide' (bottom, beside Bo, on the empty floor)"""
    s = eo(k / 0.4); x0 = 640; y0 = 770 + (1 - s) * 120; w = 560; h = 200
    for i, (nm, sub, col, tt) in enumerate((('A', 'BETTER DECISIONS', GRN, t_a), ('B', 'LETTING IT DECIDE', RED, t_b))):
        xx = x0 + i * (w + 30) - 20 if False else 700 + i * 590
        on = k >= tt; pulse = 0.5 + 0.5 * math.sin((k - tt) * 7) if on else 0
        glass(fr, xx, y0, 560, h, a * s, accent=col if on else (110, 140, 170), dark=0.84)
        text(fr, xx + 34, y0 + 20, nm, ('Inter-Black', 96), col if on else (120, 150, 180), a * s, 'la', False)
        text(fr, xx + 150, y0 + 46, sub, ('Inter-ExtraBold', 38), WHT if on else (150, 175, 200), a * s, 'la', False)
        text(fr, xx + 150, y0 + 104, 'MORE CONTROL FOR US' if nm == 'A' else 'THE MACHINE DECIDES WHAT MATTERS', ('Inter-SemiBold', 22), col if on else (110, 140, 170), a * s, 'la', False)
        if on:
            blend(fr, xx, y0 + h - 14, 560, 10, lambda c_, ox, oy: cv2.rectangle(c_, (X(xx + 30) - ox, X(y0 + h - 12) - oy), (X(xx + 30 + 500 * eo((k - tt) / 0.6)) - ox, X(y0 + h - 6) - oy), col, -1), a * s * (0.5 + 0.5 * pulse))
    text(fr, 1180 - 30 + 30, y0 + 70, 'OR', ('Inter-Black', 36), ICE, a * s, 'ma', False) if False else None

def o_cta(fr, k, d, a, items, **_):
    n = len(items); w = 300; gap = 22; x0 = (1920 - (n * w + (n - 1) * gap)) / 2; y = 900
    for i, (txt_, t_on) in enumerate(items):
        p_ = eo((k - t_on) / 0.3)
        glass(fr, x0 + i * (w + gap), y + (1 - p_) * 40, w, 96, a * p_, accent=CY)
        text(fr, x0 + i * (w + gap) + w / 2, y + 26 + (1 - p_) * 40, txt_, ('Inter-ExtraBold', 40), WHT, a * p_, 'ma', False)

def o_next(fr, k, d, a, line1, line2, **_):
    s = eo(k / 0.4); xx = 90 - (1 - s) * 200
    glass(fr, xx, 820, 900, 170, a * s, accent=GLD)
    text(fr, xx + 40, 842, line1, ('Inter-SemiBold', 30), (170, 205, 230), a * s, 'la', False)
    text(fr, xx + 40, 890, line2, ('Inter-Black', 62), WHT, a * s, 'la', False)

def o_flash(fr, k, d, a, col=RED, **_):
    blend(fr, 0, 0, 1920, 1080, lambda c, ox, oy: cv2.rectangle(c, (0, 0), (W, H), col, -1), 0.35 * (1 - eo(k / d)))

def build_overlays():
    for sid, txt_ in SECTION_TITLES.items():
        t0 = S(sid, 0.05); ov(t0, 2.7, o_title, txt=txt_, col=RED if sid == 'V1' else WHT, size=150 if len(txt_) > 12 else 190); sfx(t0, 'title', 0.9)
    ov(S('H3', 0.0), 0.5, o_flash, col=RED); ov(S('H3', 0.45), 1.9, o_tag, txt='BRIBE REJECTED', col=RED); sfx(S('H3', 0.45), 'alert', 0.8)
    ov(S('H6', 1.0), 3.0, o_tag, txt='PROBLEMS FOUND', col=GRN, big='0'); sfx(S('H6', 1.0), 'chime', 0.7)
    ov(S('H8', 0.4), 2.8, o_tag, txt='EVIL ROBOTS DETECTED', col=GRN, big='0')
    for sid, n in (('D2', 0), ('D3', 0), ('D4a', 0), ('D4b', 0), ('D4c', 0)): sfx(S(sid, 0.35), 'chime', 0.55)
    for sid in ('D7a', 'D7b', 'D7c'): sfx(S(sid, 0.12), 'blip', 0.8)
    ov(S('V3', 0.1), 0.5, o_flash, col=RED); sfx(S('V3', 2.3), 'error', 1.0); sfx(S('V8', -0.35), 'powerdown', 1.0); sfx(S('V9', 0.4), 'error', 0.8)
    for sid in ('Q7', 'Q8', 'Q9', 'Q10'): sfx(S(sid, 0.15), 'blip', 0.9)
    for p in PANEL_SPECS: sfx(p['t0'] + 0.15, 'tick', 0.9)
    # the two-option question (Bo), bottom beside him
    ta = P(140, 'better decisions') - S('O2'); tb = P(140, 'slowly letting') - S('O2')
    ov(S('O2', 0.3), E('O2') - S('O2', 0.3) - 0.1, o_opt2, t_a=ta - 0.3, t_b=tb - 0.3)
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
        v = (1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.6).clip(0, 1); _vig = (np.repeat(v[..., None], 3, 2) * 255).astype(np.uint8)
    cv2.multiply(fr, _vig, dst=fr, scale=1 / 255.0, dtype=cv2.CV_8U)
CRISIS = (S('V3'), S('T2'))
def glitch(fr, k):
    if k >= 1: return
    a = 1 - k; s = max(1, int(30 * a * K)); out = fr
    out[:, :, 0] = np.roll(fr[:, :, 0], s, axis=1); out[:, :, 2] = np.roll(fr[:, :, 2], -s, axis=1)
    rng = np.random.RandomState(int(k * 40))
    for _ in range(8):
        y = rng.randint(0, H - 40); hh = rng.randint(6, max(8, int(70 * K))); out[y:y + hh] = np.roll(out[y:y + hh], int(rng.randint(-100, 100) * a * K), axis=1)
def grade(fr, t):
    if CRISIS[0] <= t < CRISIS[1]:
        ramp = eio((t - CRISIS[0]) / 1.5) * (1 - eio((t - (CRISIS[1] - 1.5)) / 1.5))
        g = cv2.cvtColor(cv2.cvtColor(fr, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB); cv2.addWeighted(g, 0.42 * ramp, fr, 1 - 0.42 * ramp, 0, dst=fr)
    if S('V8') <= t < S('V9') + 1.0:
        f = 0.55 + 0.45 * abs(math.sin((t - S('V8')) * 11)) if (t - S('V8')) < 2.2 else 0.62; cv2.convertScaleAbs(fr, dst=fr, alpha=f)
    if S('V3') <= t < S('V3') + 0.5 or S('V9') <= t < S('V9') + 0.35:
        glitch(fr, (t - (S('V3') if t < S('V9') else S('V9'))) / 0.5)

TR_D = {'cut': 0.0, 'dis': 0.26, 'dip': 0.7, 'flash': 0.2, 'glitch': 0.34, 'black': 0.9}
def footage(t, si):
    sg = segs[si]; s = sg['shot']
    fr = render_seg(sg, min(t, sg['b'] + 5)).copy(); k = t - sg['a']
    if sg['j'] > 0 and k < 0.4 and si > 0:               # dissolve into the next picture of the same shot
        pv = render_seg(segs[si - 1], segs[si - 1]['b']); cv2.addWeighted(fr, eio(k / 0.4), pv, 1 - eio(k / 0.4), 0, dst=fr)
    elif sg['j'] == 0 and si > 0:
        tr = s['tr']; d = TR_D[tr]; kk = t - s['t0']
        if tr == 'dis' and kk < d:
            pv = render_seg(segs[si - 1], segs[si - 1]['b']); cv2.addWeighted(fr, eio(kk / d), pv, 1 - eio(kk / d), 0, dst=fr)
        elif tr == 'dip' and kk < d: shade(fr, 1 - eio(kk / d))
        elif tr == 'flash' and kk < d: cv2.addWeighted(fr, 1 - 0.7 * (1 - kk / d), np.full_like(fr, 255), 0.7 * (1 - kk / d), 0, dst=fr)
        elif tr == 'glitch' and kk < d: glitch(fr, kk / d)
        elif tr == 'black' and kk < d: shade(fr, 1 - eio(kk / d))
    if si + 1 < len(segs) and segs[si + 1]['j'] == 0:
        nx = segs[si + 1]['shot']
        if nx['tr'] in ('dip', 'black') and nx['t0'] - t < 0.35: shade(fr, 1 - (nx['t0'] - t) / 0.35)
    grade(fr, t); vignette(fr)
    return fr

def frame_at(t):
    si = seg_index(t)
    fr = footage(t, si)
    p, m = panel_state(t)
    if p is not None and m > 0.0: fr = compose_panel(fr, t, p, m)
    for o in OVS:
        if o['t0'] <= t < o['t1']:
            kk = t - o['t0']; d = o['t1'] - o['t0']
            if p is not None and m > 0.2 and o['fn'] not in (o_title, o_flash): continue
            o['fn'](fr, kk, d, fade(kk, d), si=si, **o['kw'])
        elif o['t0'] > t: break
    draw_hud(fr, t, si, m if p is not None else 0.0)
    return fr

# ------------------------------------------------------------------ audio
def synth(kind):
    rng = np.random.RandomState(7)
    if kind == 'tick': n = int(0.05 * SR); t_ = np.arange(n) / SR; return (np.sin(2 * np.pi * 1800 * t_) + 0.4 * np.sin(2 * np.pi * 2700 * t_)) * np.exp(-t_ / 0.012) * 0.22
    if kind == 'blip': n = int(0.2 * SR); t_ = np.arange(n) / SR; return (np.sin(2 * np.pi * 880 * t_) + 0.5 * np.sin(2 * np.pi * 1320 * t_)) * np.exp(-t_ / 0.06) * 0.22
    if kind == 'chime': n = int(0.5 * SR); t_ = np.arange(n) / SR; return (np.sin(2 * np.pi * 988 * t_) + 0.6 * np.sin(2 * np.pi * 1480 * t_)) * np.exp(-t_ / 0.14) * 0.2
    if kind == 'alert': n = int(0.5 * SR); t_ = np.arange(n) / SR; f = np.where((t_ % 0.25) < 0.12, 740, 520); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.5) * 0.22
    if kind == 'error':
        n = int(0.55 * SR); t_ = np.arange(n) / SR
        return np.sign(np.sin(2 * np.pi * 150 * t_)) * np.exp(-t_ / 0.2) * 0.18 + np.sin(2 * np.pi * 300 * t_) * np.exp(-t_ / 0.12) * 0.1
    if kind == 'title':
        n = int(1.1 * SR); t_ = np.arange(n) / SR; f = 90 * np.exp(-t_ * 2.0) + 42
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.4) * 0.5 + rng.randn(n) * np.exp(-t_ / 0.01) * 0.12
    if kind == 'powerdown':
        n = int(1.8 * SR); t_ = np.arange(n) / SR; f = 520 * np.exp(-t_ * 2.4) + 30
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t_ / 0.9) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR) * np.exp(-t_ / 0.5) * 0.12
    raise KeyError(kind)

def build_audio(path):
    import soundfile as sf
    v, _ = sf.read(WORK + '/voice.wav'); n = int(TOTAL * SR) + SR
    mix = np.zeros(n, np.float32); mix[:len(v)] += v.astype(np.float32)
    for t, kind, vol in SFX:
        y = synth(kind).astype(np.float32) * vol; i = int(t * SR)
        if i < 0 or i >= n: continue
        mm = min(len(y), n - i); mix[i:i + mm] += y[:mm]
    sf.write(path, np.stack([np.tanh(mix), np.tanh(mix)], 1), SR)

def render_range(args):
    a, b, outp = args
    q = os.environ.get('CRF', '18' if not PREV else '28')
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'fast'), '-crf', q, '-pix_fmt', 'yuv420p', outp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(a, b): p.stdin.write(np.ascontiguousarray(frame_at(f / FPS)).tobytes())
    p.stdin.close(); p.wait(); return outp

if __name__ == '__main__':
    if os.environ.get('DRY'):
        for s in sh: print(f"{s['t0']:8.2f} {s['t1']:8.2f} {s['id']:5s} line {s['line']} {s['tr']}")
        mx = max(sg['b'] - sg['a'] for sg in segs); print('segments', len(segs), 'longest static', round(mx, 1), 'panels', len(PANEL_SPECS), 'total', round(TOTAL, 1)); sys.exit()
    if os.environ.get('ONLY_T'):
        sd = WORK + '/' + os.environ.get('STILLDIR', 'stills'); os.makedirs(sd, exist_ok=True)
        for tt in os.environ['ONLY_T'].split(','): Image.fromarray(frame_at(float(tt))).save(sd + f'/t{float(tt):08.2f}.png')
        sys.exit()
    n = int(TOTAL * FPS); NW = int(os.environ.get('WORKERS', 4)); cuts = [int(n * i / NW) for i in range(NW + 1)]
    parts = [(cuts[i], cuts[i + 1], WORK + f'/v2part{i}.mp4') for i in range(NW)]
    from multiprocessing import Pool
    with Pool(NW) as pool: files = pool.map(render_range, parts)
    open(WORK + '/list2.txt', 'w').write(''.join(f"file '{f}'\n" for f in files))
    build_audio(WORK + '/audio2.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', WORK + '/list2.txt', '-i', WORK + '/audio2.wav', '-filter_complex', '[1:a]loudnorm=I=-16:TP=-1.5:LRA=9[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
    print('done', OUT)
