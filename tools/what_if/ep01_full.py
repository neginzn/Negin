"""What If ep01 FULL build: all 47 voice files + 130 shots -> one video.
Usage: python ep01_full.py OUT.mp4            (full render, 4 parallel workers)
       ONLY_T=12.5,300 python ep01_full.py x   (stills at those times)
       DRY=1 python ep01_full.py x             (timeline report only)
Rules approved by the user: no captions/speaker labels/whoosh/music; HUD v2; science panels beside a picture card;
voice silences: only true long silences are shortened (energy based). Never edit her words.
"""
import json, re, subprocess, sys, math, os, glob, difflib, random, itertools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

REPO = '/home/user/Negin'
SHOTS = REPO + '/assets/what-if/shots/ep01/'
VOICE = REPO + '/assets/what-if/voice/ep01/'
WORDS = json.load(open(os.environ.get('WORDS_JSON', REPO + '/research/what-if/voice/words_ep01.json')))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'full.mp4'
W, H, FPS, SR = 1920, 1080, 30, 44100
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
CYAN = (90, 210, 255); RED = (255, 70, 60); AMBER = (255, 176, 60); WHITE = (255, 255, 255); ICE = (200, 235, 255)
GOLD = (255, 205, 80); GREEN = (90, 210, 130)
PX0, PY0, PX1, PY1 = 1020, 150, 1860, 860
MOVES = {'in': (1.00, 1.15, 0, 0, 0.0, 0.0), 'out': (1.16, 1.00, 0, 0, 0, 0), 'fast': (1.00, 1.24, 0, 0, 0, 0),
         'panR': (1.13, 1.13, -0.85, 0.85, 0, 0), 'panL': (1.13, 1.13, 0.85, -0.85, 0, 0)}

# ---------------------------------------------------------------- voice list (speaking order)
VOICES = [  # key, file, speaker, section
    ('hook_bo', '01_hook_BO', 'BO', 'hook'), ('d1_bo1', '02_day1_BO_a', 'BO', 'd1'), ('d1_prof1', '03_day1_PROF_a', 'PROF', 'd1'),
    ('d1_bo2', '04_day1_BO_b', 'BO', 'd1'), ('d1_prof2', '05_day1_PROF_b', 'PROF', 'd1'), ('d1_bo3', '06_day1_BO_c', 'BO', 'd1'),
    ('d3_bo', '07_day3_BO', 'BO', 'd3'),
    ('w1_bo1', '08_week1_BO_a', 'BO', 'w1'), ('w1_prof1', '09_week1_PROF_a', 'PROF', 'w1'), ('w1_bo2', '10_week1_BO_b', 'BO', 'w1'),
    ('w1_prof2', '11_week1_PROF_b', 'PROF', 'w1'), ('w1_bo3', '12_week1_BO_c', 'BO', 'w1'),
    ('m1_bo', '13_month1_BO', 'BO', 'm1'),
    ('m3_bo1', '14_month3_BO_a', 'BO', 'm3'), ('m3_prof1', '15_month3_PROF_a', 'PROF', 'm3'), ('m3_bo2', '16_month3_BO_b', 'BO', 'm3'),
    ('m3_prof2', '17_month3_PROF_b', 'PROF', 'm3'), ('m3_bo3', '18_month3_BO_c', 'BO', 'm3'), ('m3_prof3', '19_month3_PROF_c', 'PROF', 'm3'),
    ('m3_bo4', '20_month3_BO_d', 'BO', 'm3'),
    ('y1_bo', '22_year1_BO', 'BO', 'y1'),
    ('y5_bo1', '23_year5_BO_a', 'BO', 'y5'), ('y5_prof1', '24_year5_PROF_a', 'PROF', 'y5'), ('y5_bo2', '25_year5_BO_b', 'BO', 'y5'),
    ('y10_bo1', '26_year10_BO_a', 'BO', 'y10'), ('y10_prof1', '27_year10_PROF_a', 'PROF', 'y10'), ('y10_bo2', '28_year10_BO_b', 'BO', 'y10'),
    ('y10_prof2', '29_year10_PROF_b', 'PROF', 'y10'), ('y10_bo3', '30_year10_BO_c', 'BO', 'y10'),
    ('y25_bo1', '31_year25_BO_a', 'BO', 'y25'), ('y25_prof1', '32_year25_PROF_a', 'PROF', 'y25'), ('y25_bo2', '33_year25_BO_b', 'BO', 'y25'),
    ('y50_bo1', '34_year50_BO_a', 'BO', 'y50'), ('y50_prof1', '35_year50_PROF_a', 'PROF', 'y50'), ('y50_bo2', '36_year50_BO_b', 'BO', 'y50'),
    ('y100_bo1', '37_year100_BO_a', 'BO', 'y100'), ('y100_prof', '38_year100_PROF_a', 'PROF', 'y100'),
    ('y1000_bo1', '39_year1000_BO_a', 'BO', 'y1000'), ('y1000_prof1', '40_year1000_PROF_a', 'PROF', 'y1000'), ('y1000_bo2', '41_year1000_BO_b', 'BO', 'y1000'),
    ('hc_bo1', '42_howcould_BO_a', 'BO', 'hc'), ('hc_prof1', '43_howcould_PROF_a', 'PROF', 'hc'), ('hc_bo2', '44_howcould_BO_b', 'BO', 'hc'),
    ('hc_prof3', '45_howcould_PROF_b', 'PROF', 'hc'), ('hc_bo3', '46_howcould_BO_c', 'BO', 'hc'),
    ('outro_bo', '47_outro_BO', 'BO', 'outro'),
]
ORDER = [v[0] for v in VOICES]
FILES = {v[0]: (v[1] + '.mp3', v[2]) for v in VOICES}
SECT = {v[0]: v[3] for v in VOICES}
SEC_GAP = {'hook': 0.55, 'd1': 1.25, 'd3': 1.30, 'w1': 1.2, 'm1': 1.2, 'm3': 1.2, 'sv': 1.2, 'y1': 1.2, 'y5': 1.5, 'y10': 1.3,
           'y25': 1.2, 'y50': 1.2, 'y100': 1.2, 'y1000': 1.3, 'hc': 1.3, 'outro': 1.5}
PADS = {'y5_bo2': [('thats year five', 1.0)]}       # extra dramatic silence before this phrase (seconds)
TAIL = 1.2
_mask_cache = {}
F = {n: ImageFont.truetype(p, s) for n, p, s in [
    ('lab', FM, 18), ('hud', FB, 52), ('hudm', FB, 36), ('hudn', FB, 30), ('hudu', FB, 30), ('title', FB, 150), ('pl', FB, 30), ('pls', FB, 22),
    ('plb', FB, 64), ('plx', FB, 90), ('plm', FB, 44)]}
def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())

def load_wav(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def find_silences(wav, ws, ts, te, thr_ratio=0.03):
    fr = int(0.01 * SR); n = len(wav) // fr
    e = np.array([np.sqrt(np.mean(wav[i * fr:(i + 1) * fr] ** 2)) for i in range(n)])
    sp = np.sqrt(np.mean(wav[int(ws[0][1] * SR):int(ws[-1][2] * SR)] ** 2)) + 1e-9
    sil = e < thr_ratio * sp
    runs = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            runs.append((i * 0.01, j * 0.01)); i = j
        else: i += 1
    return [(a_, b_) for a_, b_ in runs if a_ > ts + 0.05 and b_ < te - 0.05]

def smooth(x):
    return x * x * (3 - 2 * x)

def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)

def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3

def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)

def prog(t, t0, dur): return clamp((t - t0) / dur)

def rr_mask(w, h, r):
    k = (w, h, r)
    if k not in _mask_cache:
        m = np.zeros((h, w), np.uint8)
        cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
        for cx, cy in [(r, r), (w - r, r), (r, h - r), (w - r, h - r)]: cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
        _mask_cache[k] = (m.astype(np.float32) / 255)[..., None]
    return _mask_cache[k]

def glass(fr, x0, y0, x1, y1, a, r=26, dark=0.80, tint=(6, 14, 30)):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    x0c, y0c = max(0, x0), max(0, y0); x1c, y1c = min(W, x1), min(H, y1)
    if x1c <= x0c or y1c <= y0c or a <= 0: return
    reg = fr[y0c:y1c, x0c:x1c].astype(np.float32)
    bl = cv2.GaussianBlur(reg, (0, 0), 16)
    gl = bl * (1 - dark) + np.array(tint, np.float32) * dark
    m = rr_mask(x1 - x0, y1 - y0, r)[y0c - y0:y1c - y0, x0c - x0:x1c - x0] * a
    fr[y0c:y1c, x0c:x1c] = (reg * (1 - m) + gl * m).astype(np.uint8)

class Gfx:
    def __init__(self):
        self.lay = np.zeros((H, W, 4), np.uint8); self.tx = []
    def C(self, rgb, al=1.0): return (int(rgb[0]), int(rgb[1]), int(rgb[2]), int(255 * clamp(al)))
    def line(self, p, q, rgb, al, th=3): cv2.line(self.lay, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), self.C(rgb, al), th, cv2.LINE_AA)
    def circ(self, c, r, rgb, al, th=-1): cv2.circle(self.lay, (int(c[0]), int(c[1])), int(r), self.C(rgb, al), th, cv2.LINE_AA)
    def poly(self, pts, rgb, al, fill=True, th=3):
        p = np.array(pts, np.int32)
        if fill: cv2.fillPoly(self.lay, [p], self.C(rgb, al), cv2.LINE_AA)
        else: cv2.polylines(self.lay, [p], True, self.C(rgb, al), th, cv2.LINE_AA)
    def arc(self, c, ax, a0, a1, rgb, al, th=3): cv2.ellipse(self.lay, (int(c[0]), int(c[1])), (int(ax[0]), int(ax[1])), 0, a0, a1, self.C(rgb, al), th, cv2.LINE_AA)
    def rrect(self, x0, y0, x1, y1, r, rgb, al, th=-1):
        c = self.C(rgb, al); x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        if th < 0:
            cv2.rectangle(self.lay, (x0 + r, y0), (x1 - r, y1), c, -1); cv2.rectangle(self.lay, (x0, y0 + r), (x1, y1 - r), c, -1)
            for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)]: cv2.circle(self.lay, (cx, cy), r, c, -1, cv2.LINE_AA)
        else:
            cv2.line(self.lay, (x0 + r, y0), (x1 - r, y0), c, th, cv2.LINE_AA); cv2.line(self.lay, (x0 + r, y1), (x1 - r, y1), c, th, cv2.LINE_AA)
            cv2.line(self.lay, (x0, y0 + r), (x0, y1 - r), c, th, cv2.LINE_AA); cv2.line(self.lay, (x1, y0 + r), (x1, y1 - r), c, th, cv2.LINE_AA)
            for (cx, cy), a0 in [((x0 + r, y0 + r), 180), ((x1 - r, y0 + r), 270), ((x1 - r, y1 - r), 0), ((x0 + r, y1 - r), 90)]:
                cv2.ellipse(self.lay, (cx, cy), (r, r), 0, a0, a0 + 90, c, th, cv2.LINE_AA)
    def arrow(self, p, q, rgb, al, th=4, head=16):
        self.line(p, q, rgb, al, th)
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        for s in (-0.5, 0.5):
            self.line(q, (q[0] - head * math.cos(ang + s), q[1] - head * math.sin(ang + s)), rgb, al, th)
    def text(self, x, y, s, font, rgb, al=1.0, anchor='la', shadow=False):
        self.tx.append((x, y, s, F[font], self.C(rgb, al), anchor, shadow))
    def finish(self):
        pil = Image.fromarray(self.lay); d = ImageDraw.Draw(pil)
        for x, y, s, f, c, an, sh in self.tx:
            if sh: d.text((x + 4, y + 4), s, font=f, fill=(0, 0, 0, int(c[3] * 0.6)), anchor=an)
            d.text((x, y), s, font=f, fill=c, anchor=an)
        return np.asarray(pil)

def composite(fr, lay):
    a = lay[..., 3:4].astype(np.float32) / 255
    return (fr.astype(np.float32) * (1 - a) + lay[..., :3].astype(np.float32) * a).astype(np.uint8)

def panel_alpha(t, t0, t1):
    return ease_out((t - t0) / 0.45) * (1 - ease_out((t - (t1 - 0.2)) / 0.4))

def shirt(g, cx, cy, s, fill, edge, al):
    pts = [(-30, -50), (-12, -50), (0, -38), (12, -50), (30, -50), (58, -28), (44, -4), (30, -14), (30, 52), (-30, 52), (-30, -14), (-44, -4), (-58, -28)]
    P = [(cx + px * s, cy + py * s) for px, py in pts]
    g.poly(P, fill, al, True); g.poly(P, edge, al, False, 4)

def draw_shirts(fr, g, t, t0, t1, a):
    c = CUES['shirts']; cx = (PX0 + PX1) // 2; cy = 520
    g.text(cx, PY0 + 40, 'WHITE vs BLACK', 'pl', ICE, a, 'ma')
    sunx, suny = cx, PY0 + 140
    g.circ((sunx, suny), 34, (255, 210, 60), a); [g.line((sunx + 44 * math.cos(k * math.pi / 4), suny + 44 * math.sin(k * math.pi / 4)), (sunx + 58 * math.cos(k * math.pi / 4), suny + 58 * math.sin(k * math.pi / 4)), (255, 210, 60), a, 4) for k in range(8)]
    # white shirt
    xw, xb = cx - 190, cx + 190
    wa = a * ease_out((t - (t0 + 0.2)) / 0.5)
    shirt(g, xw, cy, 2.6, (245, 247, 250), (200, 215, 230), wa)
    g.arrow((sunx - 40, suny + 40), (xw + 20, cy - 115), (255, 220, 90), wa, 5)
    # reflected arrows (animated dash)
    ph = (t * 1.6) % 1.0
    for k in range(3):
        u = (ph + k / 3) % 1.0
        x0, y0 = xw - 10 + k * 10, cy - 80
        g.arrow((x0, y0 - 0), (x0 + 60 * u + 20, y0 - 150 * u - 20), (255, 235, 140), wa * (1 - u), 4, 14)
    cw = a * ease_out((t - c['cool']) / 0.5)
    g.text(xw, cy + 175, 'COOLER', 'pl', CYAN, cw, 'ma')
    g.rrect(xw - 90, cy + 220, xw + 90, cy + 236, 8, WHITE, cw * 0.25)
    g.rrect(xw - 90, cy + 220, xw - 90 + int(70 * ease_out((t - c['cool']) / 0.8)), cy + 236, 8, CYAN, cw)
    # black shirt
    ba = a * ease_out((t - c['black']) / 0.5)
    shirt(g, xb, cy, 2.6, (28, 28, 34), (90, 95, 110), ba)
    g.arrow((sunx + 40, suny + 40), (xb - 20, cy - 115), (255, 220, 90), ba, 5)
    for k in range(3):
        u = (t * 1.2 + k / 3) % 1.0
        g.circ((xb - 50 + 50 * k, cy - 20 - 40 * u), 8 + 4 * u, (255, 120, 40), ba * (1 - u) * 0.9)
    g.text(xb, cy + 175, 'HOTTER', 'pl', (255, 140, 70), ba, 'ma')
    g.rrect(xb - 90, cy + 220, xb + 90, cy + 236, 8, WHITE, ba * 0.25)
    g.rrect(xb - 90, cy + 220, xb - 90 + int(176 * ease_out((t - c['black'] - 0.2) / 0.8)), cy + 236, 8, (255, 120, 40), ba)
    if t >= c['bounce']:
        k = ease_out((t - c['bounce']) / 0.4)
        g.text(xw - 60, cy - 215, 'BOUNCES BACK', 'pls', (255, 235, 140), a * k, 'ma')

def draw_gauge(fr, g, t, t0, t1, a):
    c = CUES['gauge']; cx = (PX0 + PX1) // 2; cy = 490
    g.text(cx, PY0 + 40, 'SUNLIGHT REFLECTED BY FRESH SNOW', 'pls', ICE, a, 'ma')
    fill = ease_io((t - c['n80']) / 1.6) * 0.85
    R = 170
    g.arc((cx, cy), (R, R), 0, 360, WHITE, a * 0.18, 40)
    if fill > 0.002: g.arc((cx, cy), (R, R), -90, -90 + 360 * fill, CYAN, a, 40)
    # band 80-90 marker
    for pct in (0.80, 0.90):
        ang = math.radians(-90 + 360 * pct)
        g.line((cx + (R - 30) * math.cos(ang), cy + (R - 30) * math.sin(ang)), (cx + (R + 30) * math.cos(ang), cy + (R + 30) * math.sin(ang)), (255, 255, 255), a * 0.9, 3)
    done = t - c['n80'] > 1.7
    if done: g.text(cx, cy + 6, '80–90%', 'plb', WHITE, a * ease_out((t - c['n80'] - 1.7) / 0.3), 'mm')
    else: g.text(cx, cy + 6, f'{int(fill / 0.85 * 85)}%', 'plb', WHITE, a, 'mm')
    g.text(cx, cy + 250, 'BOUNCES BACK INTO THE SKY', 'pl', (255, 235, 140), a * ease_out((t - c['n80'] - 0.3) / 0.5), 'ma')
    # beams going down and bouncing up
    ph = (t * 1.0) % 1.0
    for k in range(4):
        u = (ph + k / 4) % 1.0; bx = cx - 255 + k * 28
        g.arrow((bx, cy - 235 + 70 * u), (bx + 30, cy - 175 + 70 * u), (255, 220, 90), a * 0.8 * (1 - 0.5 * u), 4, 12)

def draw_loop(fr, g, t, t0, t1, a):
    c = CUES['loop']; cx = (PX0 + PX1) // 2; cy = 470; ax, ay = 235, 135
    nl = a * ease_out((t - t0) / 0.4)
    g.text(cx, PY0 + 40, 'FEEDBACK LOOP', 'pl', ICE, a * ease_out((t - c['sci'] + 1.0) / 0.4), 'ma')
    top = ease_out((t - c['mc']) / 0.8); bot = ease_out((t - c['ms']) / 0.8)
    if top > 0: g.arc((cx, cy), (ax, ay), 195, 195 + 150 * top, CYAN, a, 6)
    if bot > 0: g.arc((cx, cy), (ax, ay), 15, 15 + 150 * bot, CYAN, a, 6)
    def tip(th, d):
        r = math.radians(th); p = (cx + ax * math.cos(r), cy + ay * math.sin(r))
        tg = (-ax * math.sin(r), ay * math.cos(r)); L = math.hypot(*tg); tg = (tg[0] / L, tg[1] / L)
        return p, tg
    for th, k in ((345, top), (165, bot)):
        if k > 0.95:
            p, tg = tip(th, 1); n_ = (-tg[1], tg[0])
            g.poly([(p[0] + tg[0] * 20, p[1] + tg[1] * 20), (p[0] + n_[0] * 12, p[1] + n_[1] * 12), (p[0] - n_[0] * 12, p[1] - n_[1] * 12)], CYAN, a)
    if bot > 0.95:
        for i in range(2):
            ang = math.radians(195 + 150 * ((t * 0.5 + i * 0.5) % 1.0)); g.circ((cx + ax * math.cos(ang), cy + ay * math.sin(ang)), 8, WHITE, a * 0.9)
            ang = math.radians(15 + 150 * ((t * 0.5 + i * 0.5) % 1.0)); g.circ((cx + ax * math.cos(ang), cy + ay * math.sin(ang)), 8, WHITE, a * 0.9)
    # nodes
    g.rrect(cx - ax - 130, cy - 46, cx - ax + 130, cy + 46, 24, (240, 248, 255), nl)
    g.text(cx - ax, cy, 'MORE SNOW', 'pl', (20, 40, 70), nl, 'mm')
    na = a * ease_out((t - c['mc']) / 0.5)
    g.rrect(cx + ax - 130, cy - 46, cx + ax + 130, cy + 46, 24, (60, 130, 230), na)
    g.text(cx + ax, cy, 'MORE COLD', 'pl', WHITE, na, 'mm')
    if t >= c['sci']:
        k = ease_out((t - c['sci']) / 0.5)
        g.text(cx, cy + 250, 'ICE-ALBEDO FEEDBACK', 'plm', WHITE, a * k, 'mm')
        g.line((cx - 300, cy + 292), (cx - 300 + 600 * k, cy + 292), CYAN, a, 4)
    if t >= c['fin']:
        g.text(cx, cy + 345, 'WINTER, FEEDING ITSELF', 'pl', ICE, a * ease_out((t - c['fin']) / 0.5), 'mm')

def draw_tilt(fr, g, t, t0, t1, a):
    c = CUES['tilt']; ecx, ecy = PX0 + 560, 560; R = 112
    sunx = PX0 + 110
    g.text((PX0 + PX1) // 2, PY0 + 40, 'WHY WE HAVE SEASONS', 'pl', ICE, a, 'ma')
    g.circ((sunx, ecy), 56, (255, 205, 60), a)
    for k in range(12):
        an = k * math.pi / 6; g.line((sunx + 72 * math.cos(an), ecy + 72 * math.sin(an)), (sunx + 92 * math.cos(an), ecy + 92 * math.sin(an)), (255, 205, 60), a, 5)
    for dy in (-80, -40, 0, 40, 80):
        g.arrow((sunx + 105, ecy + dy), (ecx - R - 30, ecy + dy * 0.9), (255, 225, 120), a * 0.55, 3, 10)
    # earth
    g.circ((ecx, ecy), R, (45, 105, 215), a)
    g.circ((ecx, ecy), R, (150, 205, 255), a, 4)
    g.arc((ecx, ecy), (R - 6, R - 6), -90, 90, (12, 30, 70), a * 0.45, 12)   # night side
    phi = 23.5 * ease_io((t - c['tilt']) / 1.4)
    r = math.radians(phi)
    up = (math.sin(r), -math.cos(r))
    g.line((ecx - up[0] * (R + 50), ecy - up[1] * (R + 50)), (ecx + up[0] * (R + 70), ecy + up[1] * (R + 70)), WHITE, a, 6)
    # vertical dashed reference
    for k in range(8): g.line((ecx, ecy - R - 90 + k * 22), (ecx, ecy - R - 90 + k * 22 + 12), (255, 255, 255), a * 0.55, 3)
    g.arc((ecx, ecy), (R + 82, R + 82), -90, -90 + phi, (255, 120, 90), a, 5)
    lk = ease_out((t - c['deg']) / 0.5)
    g.text(ecx - 150, ecy - R - 125, f'{23.5 * ease_io((t - c["tilt"]) / 1.4):0.1f}°', 'plb', (255, 150, 110), a * ease_out((t - c['tilt']) / 0.4), 'ma')
    if t >= c['half']:
        k = ease_out((t - c['half']) / 0.5)
        g.rrect(ecx + 30, ecy - R - 150, ecx + 190, ecy - R - 108, 20, (60, 130, 230), a * k)
        g.text(ecx + 110, ecy - R - 129, 'WINTER', 'pls', WHITE, a * k, 'mm')
    # distance (crossed out)
    if t >= c['dist'] - 0.2:
        k = ease_out((t - c['dist'] + 0.2) / 0.4)
        y = ecy + 235
        g.line((sunx, y), (ecx, y), WHITE, a * k * 0.8, 4); g.arrow((ecx - 20, y), (ecx, y), WHITE, a * k * 0.8, 4, 12); g.arrow((sunx + 20, y), (sunx, y), WHITE, a * k * 0.8, 4, 12)
        g.text((sunx + ecx) // 2, y - 46, 'DISTANCE', 'pl', WHITE, a * k, 'ma')
        kx = ease_out((t - c['dist'] - 0.5) / 0.35)
        mx = (sunx + ecx) // 2
        g.line((mx - 120, y - 54 + 0), (mx - 120 + 240 * kx, y + 6), RED, a * kx, 8)
        g.line((mx + 120, y - 54), (mx + 120 - 240 * kx, y + 6), RED, a * kx, 8)

def glitch_fx(fr, k):
    out = fr.copy()
    if k < 0.45:
        a = 1 - k / 0.45; s = int(26 * a)
        out[:, :, 0] = np.roll(fr[:, :, 0], s, axis=1); out[:, :, 2] = np.roll(fr[:, :, 2], -s, axis=1)
        rng = np.random.RandomState(int(k * 30))
        for _ in range(7):
            y = rng.randint(0, H - 60); h = rng.randint(8, 60); sh = rng.randint(-90, 90)
            out[y:y + h] = np.roll(out[y:y + h], int(sh * a), axis=1)
        out = (out.astype(np.float32) * np.array([1.0, 1 - 0.35 * a, 1 - 0.35 * a])).clip(0, 255).astype(np.uint8)
        if k < 0.12: out = (out.astype(np.float32) * 0.4 + 255 * 0.6).clip(0, 255).astype(np.uint8)
    return out

def env(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def whoosh(dur=0.7, f0=300, f1=2400):
    n = int(dur * SR); t = np.arange(n) / SR
    rng = np.random.RandomState(3); nz = rng.randn(n).astype(np.float32)
    # sweeping band via moving-average blend (cheap): low-pass noise multiplied by rising sine envelope
    k = np.exp(-((t - dur * 0.55) ** 2) / (2 * (dur * 0.22) ** 2))
    sig = np.convolve(nz, np.ones(24) / 24, mode='same') * k
    return (sig / (np.abs(sig).max() + 1e-9) * 0.5).astype(np.float32)

def hit(dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 70 * np.exp(-t * 1.6) + 38
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    click = np.random.RandomState(5).randn(n) * np.exp(-t / 0.012) * 0.6
    return ((s * 0.9 + click) * 0.8).astype(np.float32)

def tick(f=2600):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006) * 0.35).astype(np.float32)

def blip():
    n = int(0.18 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 880 * t) + 0.5 * np.sin(2 * np.pi * 1320 * t)) * np.exp(-t / 0.05) * 0.25).astype(np.float32)

def glitch_snd():
    n = int(0.4 * SR); t = np.arange(n) / SR
    rng = np.random.RandomState(9)
    s = np.sign(np.sin(2 * np.pi * (300 + 900 * rng.rand(8)[np.minimum(7, (t * 20).astype(int))]) * t)) * 0.2
    return (s * np.exp(-t / 0.18)).astype(np.float32)
# ---------------------------------------------------------------- audio build
def audible_bounds(wav, ws, ratio=0.03):
    fr = int(0.01 * SR); n = len(wav) // fr
    e = np.array([np.sqrt(np.mean(wav[i * fr:(i + 1) * fr] ** 2)) for i in range(n)])
    sp = np.sqrt(np.mean(wav[int(ws[0][1] * SR):int(ws[-1][2] * SR)] ** 2)) + 1e-9
    idx = np.where(e > ratio * sp)[0]
    last_w = int(ws[-1][2] / 0.01)
    # last audible frame near/after the last recognised word (limited to 0.7 s after it)
    tail = [i for i in idx if last_w - 20 <= i <= last_w + 70]
    return (idx[0] * 0.01 if len(idx) else 0.0), ((max(tail) + 1) * 0.01 if tail else ws[-1][2])

place = {}
t = 0.0
LONG = float(os.environ.get('SIL_LONG', 0.55)); KEEP = float(os.environ.get('SIL_KEEP', 0.30))
HOOK_LONG = float(os.environ.get('SIL_HOOK_LONG', 0.80)); HOOK_KEEP = float(os.environ.get('SIL_HOOK_KEEP', 0.55))
prev_key = None
for k in ORDER:
    wav = load_wav(VOICE + FILES[k][0])
    ws = WORDS[k]
    fa, la = audible_bounds(wav, ws)
    ts = max(0.0, min(ws[0][1] - 0.10, fa - 0.06)); te = min(len(wav) / SR, max(ws[-1][2] + 0.20, la + 0.12))
    removed = []
    lg, kp = (HOOK_LONG, HOOK_KEEP) if k == 'hook_bo' else (LONG, KEEP)
    for a_, b_ in find_silences(wav, ws, ts, te):
        if b_ - a_ > lg: removed.append((a_ + kp / 2, b_ - kp / 2))
    items = []; cur = ts
    for r0, r1 in removed:
        items.append(('w', cur, r0)); cur = r1
    items.append(('w', cur, te))
    for phrase, pad in PADS.get(k, []):
        toks = [norm(x) for x in phrase.split()]; wn = [norm(w[0]) for w in ws]
        i = next(i for i in range(len(ws)) if wn[i:i + len(toks)] == toks)
        m = ws[i][1] - 0.10
        out_items = []
        for it in items:
            if it[0] == 'w' and it[1] < m < it[2]:
                out_items += [('w', it[1], m), ('z', pad), ('w', m, it[2])]
            else: out_items.append(it)
        items = out_items
    segs = []; new_start = 0.0; plist = []; fd = int(0.006 * SR)
    for it in items:
        if it[0] == 'z':
            p = np.zeros(int(it[1] * SR), np.float32); new_start += it[1]; segs.append(p); continue
        p = wav[int(it[1] * SR):int(it[2] * SR)].copy()
        if len(p) > 2 * fd: p[:fd] *= np.linspace(0, 1, fd); p[-fd:] *= np.linspace(1, 0, fd)
        plist.append((it[1], it[2], new_start)); new_start += len(p) / SR; segs.append(p)
    seg = np.concatenate(segs)
    rms = np.sqrt(np.mean(seg[np.abs(seg) > 0] ** 2)) + 1e-9
    seg *= 0.085 / rms
    if prev_key is None: gap = SEC_GAP[SECT[k]]
    elif SECT[k] != SECT[prev_key]: gap = SEC_GAP[SECT[k]]
    elif FILES[k][1] != FILES[prev_key][1]: gap = 0.30
    else: gap = 0.38
    t += gap
    place[k] = dict(g0=t, ts=ts, dur=len(seg) / SR, seg=seg, pieces=plist)
    t += len(seg) / SR; prev_key = k
END_VOICE = t
TOTAL = END_VOICE + TAIL

def gtime(k, orig):
    p = place[k]
    for a_, b_, ns in p['pieces']:
        if orig <= b_ + 1e-6: return p['g0'] + ns + max(0.0, orig - a_)
    a_, b_, ns = p['pieces'][-1]
    return p['g0'] + ns + (b_ - a_)

MISSING = []
def find(k, phrase):
    toks = [norm(x) for x in phrase.split()]
    ws = WORDS[k]; wn = [norm(w[0]) for w in ws]
    for i in range(len(ws) - len(toks) + 1):
        if wn[i:i + len(toks)] == toks: return i, gtime(k, ws[i][1])
    return None
def T(k, phrase=None, frac=0.0):
    """global time of a phrase inside voice file k (start of file if phrase is None)."""
    if phrase is None: return place[k]['g0']
    r = find(k, phrase)
    if r is None:
        MISSING.append((k, phrase)); return place[k]['g0'] + frac * place[k]['dur']
    return r[1]
def END(k): return place[k]['g0'] + place[k]['dur']

# ---------------------------------------------------------------- shot timeline
SPEC = [  # id, voice key, phrase (None = file start), lead (s before), move (None = auto)
    # HOOK
    ('H1', 'hook_bo', None, 0.45, 'in'), ('H2', 'hook_bo', 'but the snow', 0, 'in'), ('H3', 'hook_bo', 'not tomorrow', 0, 'in'),
    ('H4', 'hook_bo', 'not next year', 0, 'in'), ('H5', 'hook_bo', 'not ever', 0, 'out'), ('H6', 'hook_bo', 'if winter never', 0, 'in'),
    ('H7a', 'hook_bo', 'not the first', 0, 'in'), ('H7b', 'hook_bo', 'not even the', 0, 'fast'), ('H8', 'hook_bo', 'year five', 0, 'in'),
    ('H9', 'hook_bo', 'but first day', 0, 'panR'),
    # DAY 1
    ('D1', 'd1_bo1', None, 0.55, 'in'), ('D2', 'd1_bo1', 'snow on every', 0, 'in'), ('D3', 'd1_bo1', 'quiet streets', 0, 'panR'),
    ('D4', 'd1_bo1', 'schools closed', 0, 'in'), ('D5a', 'd1_bo1', 'but the heaters', 0, 'in'), ('D5b', 'd1_bo1', 'never turn off', 0, 'out'),
    ('D6', 'd1_bo1', 'power grids', 0, 'panR'), ('D7', 'd1_bo1', 'professor why does', 0, 'in'),
    ('D8a', 'd1_prof1', 'think of a', 0, 'in'), ('D8b', 'd1_prof1', 'fresh snow is', 0, 'in'), ('D9a', 'd1_prof1', 'so more snow', 0, 'in'),
    ('D9b', 'd1_prof1', 'and more cold', 0, 'in'), ('D10', 'd1_prof1', 'scientists call it', 0, 'in'), ('D11', 'd1_bo2', None, 0, 'in'),
    ('D12', 'd1_prof2', None, 0, 'in'), ('D13', 'd1_prof2', 'so for winter', 0, 'panL'), ('D14', 'd1_bo3', None, 0, 'in'),
    # DAY 3
    ('S1', 'd3_bo', None, 0.55, 'in'), ('S2a', 'd3_bo', 'snow plows run', 0, 'panR'), ('S2b', 'd3_bo', 'and airports close', 0, 'in'),
    ('T1', 'd3_bo', 'and that matters', 0, 'in'), ('S3a', 'd3_bo', 'most supermarkets keep', 0, 'in'), ('S3a#2', 'd3_bo', 'the rest is', 0, 'panL'), ('S3b', 'd3_bo', 'so when the', 0, 'in'),
    ('S3c', 'd3_bo', 'not in a', 0, 'fast'),
    # WEEK 1
    ('W1', 'w1_bo1', None, 0.5, 'in'), ('W2a', 'w1_bo1', 'ponds rivers', 0, None), ('W2b', 'w1_bo1', 'even the water', 0, None),
    ('W3a', 'w1_bo1', 'and heres a', 0, 'in'), ('W3b', 'w1_prof1', None, 0, 'in'), ('W4', 'w1_prof1', 'melt it first', 0, 'in'),
    ('W5a', 'w1_bo2', None, 0, 'panR'), ('W5b', 'w1_prof2', None, 0, 'in'), ('W5a#2', 'w1_prof2', 'you cant see', 0, 'panL'),
    ('W5b#2', 'w1_bo3', None, 0, 'out'),
    # MONTH 1
    ('M1', 'm1_bo', None, 0.5, 'in'), ('M2', 'm1_bo', 'the flowers that', 0, None), ('M3', 'm1_bo', 'the insects that', 0, None),
    ('M4', 'm1_bo', 'birds that came', 0, None), ('M5', 'm1_bo', 'forests that should', 0, None), ('M6', 'm1_bo', 'its the missing', 0, 'in'),
    # MONTH 3
    ('Y1', 'm3_bo1', None, 0.5, 'in'), ('Y2', 'm3_bo1', 'professor how much', 0, 'in'), ('N1', 'm3_prof1', None, 0, 'in'),
    ('M3a', 'm3_bo2', None, 0, 'in'), ('M3b', 'm3_prof2', None, 0, 'in'), ('Y3', 'm3_bo3', None, 0, 'panR'),
    ('Y4', 'm3_bo3', 'this isnt pure', 0, 'in'), ('Y5', 'm3_prof3', None, 0, 'in'), ('Y6', 'm3_prof3', 'snow in june', 0, 'panR'),
    ('Y7', 'm3_prof3', 'crops failed', 0, 'in'), ('Y8', 'm3_prof3', 'and the planet', 0, 'in'), ('Y9', 'm3_bo4', None, 0, 'in'),
    # YEAR 1
    ('A1', 'y1_bo', None, 0.5, 'in'), ('A2', 'y1_bo', 'cities in the', 0, None), ('A3', 'y1_bo', 'some of the', 0, None),
    ('A4', 'y1_bo', 'when their farms', 0, None), ('A5', 'y1_bo', 'the tropics would', 0, None), ('A6', 'y1_bo', 'and thats where', 0, 'out'),
    # YEAR 5 (peak)
    ('B1', 'y5_bo1', None, 0.5, 'in'), ('B2', 'y5_bo1', 'even wealthy countries', 0, 'fast'), ('B3', 'y5_bo1', 'poorer countries face', 0, 'in'),
    ('B4', 'y5_bo1', 'supermarket shelves stand', 0, 'panR'), ('B5', 'y5_bo1', 'people wait in', 0, 'fast'),
    ('B6', 'y5_bo1', 'and some countries', 0, 'in'), ('B7', 'y5_bo1', 'russia banned grain', 0, 'in'), ('B8', 'y5_bo1', 'now imagine dozens', 0, 'out'),
    ('N2', 'y5_bo1', 'professor why would', 0, 'in'),
    ('B9', 'y5_bo2', None, 0, 'fast'), ('B10', 'y5_bo2', 'whole districts would', 0, 'in'), ('B11', 'y5_bo2', 'and the warm regions', 0, 'panR'),
    ('B12', 'y5_bo2', 'long columns of', 0, 'panL'), ('B13', 'y5_bo2', 'thats the moment', 0, 'fast'), ('B14', 'y5_bo2', 'thats year five', 0.0, 'in'),
    ('B15', 'y5_bo2', 'but humans dont', 0, 'in'),
    # YEAR 10
    ('C1', 'y10_bo1', None, 0.5, 'in'), ('C2', 'y10_bo1', 'solar panels buried', 0, None), ('C3', 'y10_bo1', 'but geothermal and', 0, None),
    ('C4', 'y10_bo1', 'the ones that', 0, 'panR'), ('N3', 'y10_bo1', 'professor what is', 0, 'in'), ('C3#2', 'y10_prof1', 'nuclear plants are', 0, 'in'),
    ('C5', 'y10_bo2', None, 0, 'in'), ('C6', 'y10_bo2', 'greenhouses spread heated', 0, None), ('C7', 'y10_bo2', 'this is already', 0, None),
    ('C8', 'y10_bo2', 'fresh vegetables become', 0, None), ('C9', 'y10_bo2', 'but feeding billions', 0, 'out'), ('C9#2', 'y10_prof2', None, 0, 'panR'),
    ('C10', 'y10_bo3', None, 0, 'in'),
    # YEAR 25
    ('Q1', 'y25_bo1', None, 0.5, 'in'), ('Q2', 'y25_bo1', 'for them snow', 0, None), ('Q3', 'y25_bo1', 'cities change shape', 0, None),
    ('R1', 'y25_bo1', 'why do people', 0, 'in'), ('R1#2', 'y25_prof1', 'its like a', 0, 'panR'), ('M25', 'y25_bo2', None, 0, 'in'), ('NP', 'y25_bo2', 'countries that were rich', 0, 'in'),
    ('Q4', 'y25_bo2', 'countries near the', 0, None), ('Q5', 'y25_bo2', 'nothing is fair', 0, 'out'),
    # YEAR 50
    ('E1', 'y50_bo1', None, 0.5, 'in'), ('E2', 'y50_bo1', 'cold adapted animals', 0, None), ('E3', 'y50_bo1', 'but heres a', 0, None),
    ('E4', 'y50_bo1', 'in the last', 0, None), ('R2', 'y50_bo1', 'professor why would', 0, 'in'), ('E5', 'y50_bo2', None, 0, 'in'),
    ('E6', 'y50_bo2', 'so even the', 0, None), ('B13#2', 'y50_bo2', 'which brings us', 0, 'out'),
    # YEAR 100
    ('F1', 'y100_bo1', None, 0.5, 'in'), ('F2', 'y100_bo1', 'earth was roughly', 0, None), ('F3', 'y100_bo1', 'and people survived', 0, None),
    ('F4', 'y100_bo1', 'wed have far', 0, None), ('N4', 'y100_bo1', 'now one honest', 0, 'in'), ('F5', 'y100_prof', 'after a hundred', 0, 'in'),
    # YEAR 1,000+
    ('G1', 'y1000_bo1', None, 0.5, 'in'), ('G2', 'y1000_bo1', 'giant ice sheets', 0, None), ('G3', 'y1000_bo1', 'so much water', 0, None),
    ('R3', 'y1000_bo1', 'wait professor how', 0, 'in'), ('G4', 'y1000_bo2', None, 0, 'panR'), ('G5', 'y1000_bo2', 'maybe our descendants', 0, 'in'),
    ('G6', 'y1000_bo2', 'a different planet', 0, 'out'),
    # HOW COULD IT HAPPEN
    ('K1', 'hc_bo1', None, 0.5, 'in'), ('N5', 'hc_prof1', None, 0, 'in'), ('X1', 'hc_prof1', 'a huge volcano', 0, 'in'),
    ('X2', 'hc_prof1', 'or a giant', 0, 'in'), ('N5#2', 'hc_prof1', 'the dust blocks', 0, 'panR'), ('N5#3', 'hc_prof1', 'but the dust', 0, 'out'),
    ('K2', 'hc_bo2', None, 0, 'in'), ('K3', 'hc_prof3', None, 0, 'in'), ('X3', 'hc_prof3', 'a dimmer sun', 0, 'in'),
    ('K4', 'hc_bo3', None, 0, 'in'), ('K5', 'hc_bo3', 'but the question', 0, 'in'),
    # OUTRO
    ('O1', 'outro_bo', None, 0.3, 'in'), ('Z2', 'outro_bo', 'we would survive', 0, 'in'), ('Z3', 'outro_bo', 'would you move', 0, 'in'),
]
AUTO = itertools.cycle(['in', 'panR', 'out', 'in', 'panL'])
SHOTS_T = []
for sid, k, ph, lead, mv in SPEC:
    t0 = T(k, ph) - lead
    if SHOTS_T and t0 < SHOTS_T[-1][1] + 0.9:
        t0 = SHOTS_T[-1][1] + 0.9
    SHOTS_T.append([sid, max(0.0, t0), mv or next(AUTO)])
SHOTS_T[0][1] = 0.0
for i in range(len(SHOTS_T)):
    SHOTS_T[i].append(SHOTS_T[i + 1][1] if i + 1 < len(SHOTS_T) else TOTAL)
# long holds (> 8.5 s): re-cut the same image with a different framing (punch-in) so the picture keeps moving
MOVES['punch'] = (1.12, 1.26, 0, 0, 0, 0); MOVES['punchL'] = (1.18, 1.18, 0.8, -0.8, 0, 0)
_split = []
for sid, t0, mv, t1 in SHOTS_T:
    n = int((t1 - t0) // 8.5)
    if n >= 1:
        parts = n + 1; d = (t1 - t0) / parts
        for j in range(parts):
            _split.append([sid, t0 + j * d, mv if j == 0 else ('punch' if j % 2 else 'punchL'), t0 + (j + 1) * d])
    else: _split.append([sid, t0, mv, t1])
SHOTS_T = _split
# ---------------------------------------------------------------- HUD (sections) and titles
# local air temperature in a snowy northern city (deg C), always below zero; falls through the episode, levels off after year 25
SECS = [('d1', 'DAY 1', -2.0, 0, CYAN), ('d3', 'DAY 3', -6.0, 1, CYAN), ('w1', 'WEEK 1', -11.0, 2, CYAN), ('m1', 'MONTH 1', -17.0, 3, CYAN),
        ('m3', 'MONTH 3', -24.0, 4, CYAN), ('y1', 'YEAR 1', -28.0, 5, CYAN), ('y5', 'YEAR 5', -31.0, 6, RED), ('y10', 'YEAR 10', -33.0, 7, AMBER),
        ('y25', 'YEAR 25', -35.0, 8, AMBER), ('y50', 'YEAR 50', -37.0, 9, CYAN), ('y100', 'YEAR 100', -40.0, 10, CYAN), ('y1000', 'YEAR 1,000+', None, 11, CYAN)]
def first_key(sec): return next(v[0] for v in VOICES if v[3] == sec)
SEC_T = [(first_key(s[0]) and place[first_key(s[0])]['g0'] - 0.55, s) for s in SECS]
T_HC = place['hc_bo1']['g0'] - 0.5
t_y5_hook = [s for s in SHOTS_T if s[0] == 'H8'][0][1]
t_h9 = [s for s in SHOTS_T if s[0] == 'H9'][0][1]
t_y5_sec = place['y5_bo1']['g0'] - 0.55
T_THATS5 = gtime('y5_bo2', WORDS['y5_bo2'][next(i for i, w in enumerate(WORDS['y5_bo2']) if norm(w[0]) == 'thats' and norm(WORDS['y5_bo2'][i + 1][0]) == 'year')][1])
TITLES = [(place[first_key(s)]['g0'] - 0.35, txt, f) for s, txt, f in [
    ('d1', 'DAY 1', 'title'), ('d3', 'DAY 3', 'title'), ('w1', 'WEEK 1', 'title'), ('m1', 'MONTH 1', 'title'), ('m3', 'MONTH 3', 'title'),
    ('y1', 'YEAR 1', 'title'), ('y5', 'YEAR 5', 'title'), ('y10', 'YEAR 10', 'title'),
    ('y25', 'YEAR 25', 'title'), ('y50', 'YEAR 50', 'title'), ('y100', 'YEAR 100', 'title'), ('y1000', 'YEAR 1,000+', 'title'),
    ('hc', 'HOW COULD IT HAPPEN?', 'plx')]]
def lerp(a, b, k): return a + (b - a) * k
def hud_state(t):
    if t_y5_hook - 0.02 <= t < t_h9 - 0.05:
        on = int((t - t_y5_hook) * 14) % 5 != 3 or (t - t_y5_hook) > 1.0
        return ('YEAR 5', -31.0, RED, 1.0, 6.0, 0, True) if on else None
    if t < SEC_T[0][0] or t >= T_HC: return None
    cur = max(i for i, (ts_, s) in enumerate(SEC_T) if t >= ts_)
    ts_, s = SEC_T[cur]
    slide = ease_out((t - SEC_T[0][0]) / 0.55) * (1 - ease_out((t - T_HC) / 0.4)) if t < T_HC else 0
    if cur == 0:
        return (s[1], s[2], s[4], slide, float(s[3]), 0, True)
    p = SEC_T[cur - 1][1]
    k_lab = (t - ts_) - 0.3
    lab = s[1] if k_lab >= 0 else p[1]
    gl = max(0.0, 1 - (t - ts_ - 0.3) / 0.45) if 0 <= k_lab < 0.45 else 0
    if gl > 0 and int(t * 30) % 2 == 0:
        lab = ''.join(random.Random(int(t * 30)).choice([c, '@', '0', c]) if c.isalpha() else c for c in s[1])
    kk = ease_io((t - ts_ - 0.5) / 1.4)
    tv = None if s[2] is None else (lerp(p[2], s[2], kk) if p[2] is not None else s[2])
    col = tuple(int(lerp(p[4][i], s[4][i], ease_io((t - ts_) / 0.8))) for i in range(3))
    idx = lerp(p[3], s[3], ease_io((t - ts_ - 0.2) / 0.9))
    return (lab, tv, col, slide, idx, gl, tv is not None)

def draw_hud(fr, g, t):
    st = hud_state(t)
    if not st: return
    lab, tv, col, slide, idx, gl, show = st
    if HUD_OFF[0] <= t < HUD_OFF[1]: return
    if HUD_OFF[1] <= t < HUD_OFF[1] + 0.6: slide *= ease_out((t - HUD_OFF[1]) / 0.5)
    elif HUD_OFF[0] - 0.3 <= t < HUD_OFF[0]: slide *= 1 - ease_out((t - (HUD_OFF[0] - 0.3)) / 0.3)
    x = int(-680 + (48 + 680) * slide); y = 40; pw, ph = 640, 178
    glass(fr, x, y, x + pw, y + ph, 1.0 * clamp(slide * 2), r=24)
    g.rrect(x, y, x + pw, y + ph, 24, col, 0.9, 2)
    g.rrect(x + 22, y + 18, x + 22 + 60, y + 24, 3, col, 1.0)
    tx_, ty_ = x + 46, y + 38
    g.rrect(tx_ - 9, ty_, tx_ + 9, ty_ + 96, 9, WHITE, 0.25)
    frac = clamp(((tv if tv is not None else -50.0) + 50.0) / 50.0)
    top = ty_ + 96 - int(88 * frac)
    g.rrect(tx_ - 5, top, tx_ + 5, ty_ + 96, 5, col, 1.0)
    g.circ((tx_, ty_ + 108), 16, WHITE, 0.25); g.circ((tx_, ty_ + 108), 12, col, 1.0)
    g.text(x + 100, y + 30, 'TIME', 'lab', (150, 190, 215), 1.0)
    g.text(x + 100, y + (54 if len(lab) < 7 else 66), lab, 'hud' if len(lab) < 7 else ('hudm' if len(lab) < 10 else 'hudn'), WHITE, 1.0)
    g.text(x + 360, y + 30, 'TEMPERATURE', 'lab', (150, 190, 215), 1.0)
    if show:
        ts_ = f'{tv:.0f}'.replace('-', '\u2212'); g.text(x + 360, y + 54, ts_, 'hud', WHITE, 1.0); g.text(x + 360 + F['hud'].getlength(ts_) + 6, y + 76, '°C', 'hudu', col, 1.0)
    else:
        g.text(x + 360, y + 62, 'ICE AGE', 'hudm', WHITE, 1.0)
    n = len(SECS); bx0, bx1, by = x + 100, x + pw - 30, y + 140
    g.line((bx0, by), (bx1, by), WHITE, 0.25, 4)
    xi = lambda i: bx0 + (bx1 - bx0) * i / (n - 1)
    g.line((bx0, by), (xi(idx), by), col, 1.0, 4)
    for i in range(n):
        on = i <= idx + 0.01
        g.circ((xi(i), by), 7 if abs(i - idx) < 0.5 else 4, col if on else WHITE, 1.0 if on else 0.35)
    g.circ((xi(idx), by), 13, col, 0.35)

def section_title(g, t):
    for t0, txt, f in TITLES:
        k = t - t0
        dur = 3.8 if f == 'plx' else 2.0
        if 0 <= k < dur:
            a = ease_out(k / 0.35) * (1 - clamp((k - (dur - 0.4)) / 0.4))
            ox = int(-80 * (1 - ease_out(k / 0.5)))
            g.text(140 + ox, 430, txt, f, WHITE, a, 'la', True)
            ln = int(520 * ease_out(k / 0.6)); g.line((140, 603 if f == 'title' else 560), (140 + ln, 603 if f == 'title' else 560), CYAN, a, 6)

# ---------------------------------------------------------------- panels
CUE_DEF = {
    'snow_body': ('w1_prof1', dict(eat='eating snow', cool='can cool your', melt='melt it first')),
    'co': ('w1_prof2', dict(co='carbon monoxide', see='you cant see', smell='you cant smell')),
    'fridge': ('m3_prof1', dict(fr='think of your', giant='one giant fridge', hold='it holds roughly', after='after that')),
    'fridge2': ('m3_prof2', dict(empty='then the fridge', clock='thats the clock')),
    'tambora': ('m3_prof3', dict(y1816='in 1816', june='snow in june', crops='crops failed', cool='and the planet', deg='less than one')),
    'keep_food': ('y5_prof1', dict(keep='you keep the', every='but every country', nobody='nobody can buy')),
    'geo': ('y10_prof1', dict(heat='heat from deep', drill='we drill a', rises='hot water rises', snow='snow on top', nuc='nuclear plants are')),
    'lamps': ('y10_prof2', dict(sun='plants need sunlight', none='underground there is', lamps='with lamps', thousands='thousands of lamps')),
    'ground': ('y25_prof1', dict(ground='because the ground', ten='ten meters down', cave='its like a')),
    'coldair': ('y50_prof1', dict(cold='cold air holds', less='less water in', rain='less rain smaller')),
    'icechart': ('y100_prof', dict(snowball='think of a', temp='temperature can drop', ice='ice sheets grow', hundred='after a hundred')),
    'sealevel': ('y1000_prof1', dict(water='the water has', snow='rain falls as', take='take enough water')),
    'dust': ('hc_prof1', dict(dusty='think of a dusty', vol='a huge volcano', ast='or a giant', sci='scientists say', fall='but the dust')),
    'orbit': ('hc_prof3', dict(diff='thats different', path='tiny slow changes', years='tens of thousands', dim='a dimmer sun', fact='in fact the sun')),
}
p1 = 'd1_prof1'; p2 = 'd1_prof2'
PANELS = [
    ('shirts', T(p1, 'think of a') - 0.1, T(p1, 'fresh snow is') + 0.2),
    ('gauge', T(p1, 'fresh snow is') + 0.15, T(p1, 'so more snow') + 0.1),
    ('loop', T(p1, 'so more snow') + 0.05, END(p1) + 0.6),
    ('tilt', place[p2]['g0'] - 0.05, T(p2, 'so for winter') + 0.35),
]
CUES = {
    'shirts': dict(cool=T(p1, 'it stays cooler'), black=T(p1, 'than a black'), bounce=T(p1, 'white bounces')),
    'gauge': dict(n80=T(p1, 'about 80'), pct=T(p1, 'percent of the')),
    'loop': dict(mc=T(p1, 'means more cold'), ms=T(p1, 'and more cold'), sci=T(p1, 'scientists call it'), fin=T(p1, 'winter feeding')),
    'tilt': dict(tilt=T(p2, 'earth is tilted'), half=T(p2, 'when your half'), deg=T(p2, 'the tilt is'), dist=T(p2, 'distance has nothing')),
}
OVERLAY_KINDS = ()
NO_PANEL = {'fridge', 'fridge2', 'tambora', 'snow_body', 'co', 'dust', 'orbit'}
OVERLAYS = []
for kind, (key, d) in CUE_DEF.items():
    if kind in NO_PANEL: continue
    CUES[kind] = {n: T(key, ph) for n, ph in d.items()}
    if kind in OVERLAY_KINDS: OVERLAYS.append((kind, place[key]['g0'] - 0.05, END(key) + 0.3))
    else: PANELS.append((kind, place[key]['g0'] - 0.05, END(key) + 0.3))
PANELS.sort(key=lambda p: p[1])

def kk(t, c, d=0.5): return ease_out((t - c) / d)
def house(g, x, y, s, rgb, al):
    g.poly([(x - 40 * s, y), (x, y - 38 * s), (x + 40 * s, y)], (180, 90, 80), al); g.rrect(x - 32 * s, y, x + 32 * s, y + 46 * s, 4, rgb, al)
def lock(g, x, y, s, rgb, al):
    g.arc((x, y - 4 * s), (13 * s, 14 * s), 180, 360, rgb, al, max(2, int(4 * s))); g.rrect(x - 17 * s, y, x + 17 * s, y + 24 * s, 4, rgb, al)
def cloud(g, x, y, s, rgb, al):
    for dx, dy, r in [(-30, 4, 24), (0, -10, 32), (32, 4, 24)]: g.circ((x + dx * s, y + dy * s), r * s, rgb, al)
    g.rrect(x - 40 * s, y, x + 40 * s, y + 26 * s, int(12 * s), rgb, al)
def tree(g, x, y, s, rgb, al):
    g.rrect(x - 5 * s, y, x + 5 * s, y + 26 * s, 2, (130, 90, 60), al); g.poly([(x - 26 * s, y + 4 * s), (x, y - 46 * s), (x + 26 * s, y + 4 * s)], rgb, al)
def cross(g, x, y, r, al, th=8):
    g.line((x - r, y - r), (x + r, y + r), RED, al, th); g.line((x + r, y - r), (x - r, y + r), RED, al, th)
def check(g, x, y, s, al):
    g.line((x - 30 * s, y), (x - 8 * s, y + 24 * s), GREEN, al, 9); g.line((x - 8 * s, y + 24 * s), (x + 34 * s, y - 28 * s), GREEN, al, 9)
def months_bar(g, cx, y, a, filled, cell=44, gap=6):
    n = 12; x0 = cx - (n * cell + (n - 1) * gap) / 2
    for i in range(n):
        f = clamp(filled - i); xx = x0 + i * (cell + gap)
        g.rrect(xx, y, xx + cell, y + 46, 8, WHITE, a * 0.2)
        if f > 0: g.rrect(xx, y, xx + cell * f, y + 46, 8, GOLD, a)
    return x0
CX, CY = 1440, 505

def draw_snow_body(fr, g, t, t0, t1, a):
    c = CUES['snow_body']; cy = CY + 15
    g.text(CX, PY0 + 40, 'EATING SNOW', 'pl', ICE, a, 'ma')
    kc = ease_io((t - c['cool']) / 1.5); body = (int(255 - 135 * kc), 170, int(120 + 135 * kc)); px = CX - 190; sx = CX + 190
    g.circ((px, cy - 120), 46, body, a); g.rrect(px - 60, cy - 60, px + 60, cy + 140, 40, body, a)
    sa = a * (1 - ease_out((t - c['melt']) / 0.8)); g.circ((sx, cy + 40), 78, (245, 250, 255), sa)
    if t >= c['eat']:
        ph = (t * 1.2) % 1.0
        for i in range(3):
            u = (ph + i / 3) % 1.0; xx = px + 70 + u * (sx - 70 - px - 70)
            g.circ((xx, cy + 10 + i * 30), 9, (255, 140, 70), a * (1 - u) * (1 - kc * 0.6))
    g.text(px, cy + 185, 'BODY HEAT', 'pls', ICE, a, 'ma'); bw = 200
    g.rrect(px - bw // 2, cy + 215, px + bw // 2, cy + 231, 8, WHITE, a * 0.25)
    g.rrect(px - bw // 2, cy + 215, px - bw // 2 + int(bw * (1 - 0.7 * kc)), cy + 231, 8, body, a)
    if t >= c['cool']: g.text(px, cy - 215, 'COLDER', 'pl', CYAN, a * kk(t, c['cool'], 0.4), 'ma')
    if t >= c['melt']:
        k = kk(t, c['melt'], 0.6); g.circ((sx, cy + 60), 30, (80, 160, 255), a * k)
        g.text(sx, cy + 185, 'MELT IT FIRST', 'pl', GREEN, a * k, 'ma'); check(g, sx, cy - 70, 1.0, a * k)

def draw_co(fr, g, t, t0, t1, a):
    c = CUES['co']; cy = CY - 20
    g.text(CX, PY0 + 40, 'CARBON MONOXIDE', 'pl', ICE, a, 'ma')
    g.rrect(CX - 310, cy - 170, CX + 310, cy + 170, 20, (200, 220, 240), a * 0.8, 4)
    g.rrect(CX - 270, cy + 90, CX - 150, cy + 160, 10, (70, 70, 80), a); g.circ((CX - 210, cy + 85), 22, (255, 130, 50), a * (0.6 + 0.4 * math.sin(t * 6)))
    if t >= c['co']:
        ka = a * 0.7 * kk(t, c['co'], 1.0)
        for i in range(24):
            ph = (t * 0.12 + i / 24) % 1.0
            g.circ((CX - 210 + 470 * ph * 0.9 + 40 * math.sin(t * 1.3 + i), cy + 60 - 200 * ((i * 0.37) % 1.0) * ph * 1.2), 7 + (i % 3), (190, 190, 200), ka)
    ex = CX - 170; nx = CX + 170; yy = cy + 235
    g.arc((ex, yy), (46, 26), 0, 360, WHITE, a, 4); g.circ((ex, yy), 12, WHITE, a)
    ks = kk(t, c['see'], 0.4)
    if ks > 0: g.line((ex - 56, yy + 30), (ex - 56 + 112 * ks, yy - 30 * (2 * ks - 1) + 0), RED, a * ks, 8)
    g.text(ex, yy + 52, 'INVISIBLE', 'pls', WHITE, a * clamp(0.3 + ks), 'ma')
    for i in range(3):
        g.arc((nx - 30 + i * 30, yy), (10, 22), 90, 270 + 180, WHITE, a, 4)
    km = kk(t, c['smell'], 0.4)
    if km > 0: g.line((nx - 56, yy + 30), (nx - 56 + 112 * km, yy - 30 * (2 * km - 1)), RED, a * km, 8)
    g.text(nx, yy + 52, 'NO SMELL', 'pls', WHITE, a * clamp(0.3 + km), 'ma')

def draw_fridge(fr, g, t, t0, t1, a):
    c = CUES['fridge']; base = CY + 10
    g.text(CX, PY0 + 40, "THE WORLD'S FRIDGE", 'pl', ICE, a, 'ma')
    sc = 1 + 0.35 * ease_io((t - c['giant']) / 0.9); w = 55 * sc; h = 150 * sc
    g.rrect(CX - w, base - h, CX + w, base, 14, (225, 235, 245), a)
    g.line((CX - w, base - h * 0.62), (CX + w, base - h * 0.62), (150, 170, 190), a, 4)
    g.rrect(CX + w - 16, base - h * 0.9, CX + w - 10, base - h * 0.7, 3, (120, 140, 160), a); g.rrect(CX + w - 16, base - h * 0.45, CX + w - 10, base - h * 0.2, 3, (120, 140, 160), a)
    g.text(CX, base + 36, 'ONE GIANT FRIDGE' if t >= c['giant'] else 'YOUR FRIDGE', 'pls', GOLD, a, 'ma')
    y = base + 130; fill = 3.5 * ease_io((t - c['hold']) / 1.4) if t >= c['hold'] else 0
    x0 = months_bar(g, CX, y, a, fill)
    g.text(CX, y + 62, 'MONTHS', 'pls', ICE, a, 'ma')
    if t >= c['hold']: g.text(CX, y + 98, 'GRAIN IN STORAGE: A FEW MONTHS', 'pls', GOLD, a * kk(t, c['hold'] + 0.8, 0.5), 'ma')
    if t >= c['after']:
        k = kk(t, c['after'], 0.4); xx = x0 + 3.5 * 50 + 22
        g.arrow((xx, y - 70 + 8 * math.sin(t * 6)), (xx, y - 6), CYAN, a * k, 6, 18); g.text(xx, y - 100, 'NEXT HARVEST', 'pls', CYAN, a * k, 'ma')

def draw_fridge2(fr, g, t, t0, t1, a):
    c = CUES['fridge2']; base = CY + 40
    g.text(CX, PY0 + 40, 'THE FRIDGE RUNS EMPTY', 'pl', ICE, a, 'ma')
    g.rrect(CX - 100, base - 240, CX + 100, base - 20, 14, (225, 235, 245), a); g.rrect(CX - 80, base - 222, CX + 80, base - 38, 8, (30, 45, 70), a)
    left = max(0.0, 3.5 - 3.5 * ease_io((t - c['empty']) / 2.2)); y = base + 90
    months_bar(g, CX, y, a, left)
    for i in range(3): g.rrect(CX - 60 + i * 50, base - 90, CX - 20 + i * 50, base - 50, 6, GOLD, a * clamp(left / 3.5) * 0.9)
    if t >= c['clock']:
        k = kk(t, c['clock'], 0.5); cc = (CX + 190, base - 150)
        g.circ(cc, 62, WHITE, a * k, 6); ang = (t - c['clock']) * 4.0
        g.line(cc, (cc[0] + 42 * math.sin(ang), cc[1] - 42 * math.cos(ang)), CYAN, a * k, 6); g.line(cc, (cc[0] + 24 * math.sin(ang / 12), cc[1] - 24 * math.cos(ang / 12)), WHITE, a * k, 6)
        g.text(CX, y + 76, 'RACING THE CLOCK', 'pl', CYAN, a * k, 'ma')

def draw_tambora(fr, g, t, t0, t1, a):
    c = CUES['tambora']
    g.text(CX, PY0 + 40, 'TAMBORA → 1816', 'pl', ICE, a, 'ma')
    vx, vy = CX - 230, CY - 40
    g.poly([(vx - 120, vy + 150), (vx - 28, vy - 30), (vx + 28, vy - 30), (vx + 120, vy + 150)], (90, 80, 78), a)
    for i in range(5):
        u = (t * 0.5 + i / 5) % 1.0
        g.circ((vx + 30 * math.sin(i * 2 + t), vy - 40 - 150 * u), 26 + 40 * u, (70, 70, 80), a * 0.8 * (1 - u * 0.5))
    g.circ((vx, vy - 32), 14, (255, 120, 50), a * (0.6 + 0.4 * math.sin(t * 8)))
    if t >= c['y1816']:
        k = kk(t, c['y1816'], 0.5); g.text(CX + 190, vy - 70, '1816', 'plb', WHITE, a * k, 'mm'); g.text(CX + 190, vy - 20, 'THE YEAR WITHOUT A SUMMER', 'pls', CYAN, a * k, 'mm')
    if t >= c['june']:
        k = kk(t, c['june'], 0.5)
        for i in range(8): g.circ((CX + 90 + i * 46, vy + 30 + 24 * ((t * 1.1 + i * 0.37) % 1.0) * 6), 7, WHITE, a * k * 0.9)
        g.text(CX + 190, vy + 120, 'SNOW IN JUNE', 'pl', ICE, a * k, 'mm')
    if t >= c['crops']:
        for i, txt in enumerate(['CROPS FAILED', 'PRICES EXPLODED', 'FAMINE SPREAD']):
            k = kk(t, c['crops'] + i * 0.55, 0.4); xx = CX - 250 + i * 250
            g.rrect(xx - 112, CY + 175, xx + 112, CY + 225, 18, (120, 40, 40), a * k); g.text(xx, CY + 200, txt, 'pls', WHITE, a * k, 'mm')
    if t >= c['cool']:
        k = kk(t, c['cool'], 0.5); g.text(CX, CY + 285, 'COOLED BY LESS THAN 1°C', 'pl', AMBER, a * k, 'mm')

def draw_keep_food(fr, g, t, t0, t1, a):
    c = CUES['keep_food']
    g.text(CX, PY0 + 40, 'WHY KEEP YOUR OWN FOOD?', 'pl', ICE, a, 'ma')
    hx, hy = CX, CY - 20
    house(g, hx, hy, 2.4, (230, 225, 210), a); g.circ((hx, hy + 60), 30, GOLD, a)
    if t >= c['keep']: k = kk(t, c['keep'], 0.4); lock(g, hx + 90, hy + 20, 1.6, WHITE, a * k); g.text(hx, hy + 140, 'KEEP IT AT HOME', 'pl', GOLD, a * k, 'ma')
    if t >= c['every']:
        k = kk(t, c['every'], 0.6)
        for i in range(4):
            xx = CX - 300 + i * 200; house(g, xx, CY + 215, 1.0, (230, 225, 210), a * k); lock(g, xx + 36, CY + 225, 0.8, WHITE, a * k)
    if t >= c['nobody']:
        k = kk(t, c['nobody'], 0.5)
        for i in range(3): g.arrow((CX - 250 + i * 250, CY + 150), (CX - 250 + i * 250 + 120, CY + 150), WHITE, a * k * 0.5, 4, 12)
        cross(g, CX, CY + 150, 38, a * k, 10); g.text(CX, CY + 300, 'NOBODY CAN BUY', 'pl', RED, a * k, 'mm')

def draw_geo(fr, g, t, t0, t1, a):
    c = CUES['geo']; gy = CY - 120
    g.text(CX, PY0 + 40, 'GEOTHERMAL: HEAT FROM BELOW', 'pls', ICE, a, 'ma')
    g.rrect(CX - 330, gy - 60, CX + 330, gy, 6, (245, 250, 255), a)                       # snow
    g.rrect(CX - 330, gy, CX + 330, CY + 260, 6, (110, 80, 60), a)                          # ground
    kh = kk(t, c['heat'], 0.8)
    for i in range(14): g.rrect(CX - 330 + i * 47, CY + 170, CX - 330 + i * 47 + 47, CY + 260, 3, (255, int(90 + 60 * math.sin(t * 2 + i)), 40), a * kh)
    kd = ease_io((t - c['drill']) / 1.2); bx = CX - 100
    if kd > 0: g.line((bx, gy), (bx, gy + (CY + 175 - gy) * kd), (40, 30, 30), a, 10)
    if t >= c['rises']:
        for i in range(8):
            u = (t * 0.5 + i / 8) % 1.0; g.circ((bx, CY + 170 - (CY + 170 - gy) * u), 8, (255, 160, 60) if u > 0.5 else (255, 100, 50), a)
    house(g, CX + 120, gy - 40, 1.4, (240, 230, 200), a * kk(t, c['rises'] + 0.6, 0.6))
    if t >= c['snow']:
        k = kk(t, c['snow'], 0.5); g.text(CX - 230, gy - 90, 'SNOW ON TOP: IRRELEVANT', 'pls', WHITE, a * k, 'mm')
    if t >= c['nuc']:
        k = kk(t, c['nuc'], 0.5); g.rrect(CX + 160, CY + 70, CX + 320, CY + 150, 16, (60, 130, 230), a * k); g.text(CX + 240, CY + 110, 'NO SUN NEEDED', 'pls', WHITE, a * k, 'mm')

def draw_lamps(fr, g, t, t0, t1, a):
    c = CUES['lamps']
    g.text(CX, PY0 + 40, 'INDOOR FARM: NO SUNLIGHT', 'pl', ICE, a, 'ma')
    if t >= c['sun']:
        k = kk(t, c['sun'], 0.4); sun_icon(g, CX + 260, PY0 + 118, 26, a * k, GOLD); xmark(g, CX + 260, PY0 + 118, 50, a * kk(t, c['none'], 0.4), RED, 9)
    g.rrect(CX - 340, CY - 150, CX + 340, CY + 215, 18, (24, 34, 56), a)
    lit = clamp((t - c['lamps']) / 2.2) * 14 if t >= c['lamps'] else 0.0
    for r in range(2):
        for i in range(7):
            n = r * 7 + i; on = clamp(lit - n); x = CX - 270 + i * 90; y = CY - 105 + r * 170
            if on > 0.05: g.poly([(x - 14, y + 28), (x + 14, y + 28), (x + 44, y + 92), (x - 44, y + 92)], (255, 150, 220), a * 0.12 * on)
            bulb_icon(g, x, y, 17, a, on, (255, 170, 230)); tree(g, x, y + 80, 0.5, (60, 190, 90), a)
    if t >= c['thousands'] - 0.4:
        k = kk(t, c['thousands'] - 0.4, 0.5); cnt = int(12480 * ease_io((t - c['thousands']) / 1.6)) if t >= c['thousands'] else 0
        g.text(CX - 10, CY + 262, f'{cnt:,} LAMPS', 'plm', (255, 170, 230), a * k, 'mm')
        fillw = int(560 * ease_io((t - c['thousands']) / 1.6)); g.text(CX - 280, CY + 316, 'ENERGY', 'pls', ICE, a * k, 'lm'); g.rrect(CX - 180, CY + 304, CX + 300, CY + 326, 11, WHITE, a * 0.22 * k)
        g.rrect(CX - 180, CY + 304, CX - 180 + int(480 * fillw / 560), CY + 326, 11, (255, 200, 80), a * k)
        bx, by = CX + 330, CY + 316; g.poly([(bx - 6, by - 20), (bx + 12, by - 20), (bx + 2, by - 2), (bx + 14, by - 2), (bx - 10, by + 22), (bx - 2, by + 2), (bx - 12, by + 2)], (255, 220, 90), a * k)

def draw_ground(fr, g, t, t0, t1, a):
    c = CUES['ground']
    g.text(CX, PY0 + 40, 'TEMPERATURE THROUGH THE YEAR', 'pls', ICE, a, 'ma')
    x0, x1 = CX - 320, CX + 320
    for yy, rgb, amp, lab, kc in [(CY - 110, CYAN, 80, 'SURFACE', 0.0), (CY + 110, GREEN, 8, '10 m DOWN', c['ten'])]:
        g.line((x0, yy), (x1, yy), WHITE, a * 0.25, 2)
        if t >= kc:
            prog_ = ease_io((t - kc) / 2.0 if kc else (t - c['ground']) / 2.0)
            pts = [(x0 + (x1 - x0) * i / 120, yy + amp * math.sin(i / 120 * 4 * math.pi)) for i in range(int(121 * prog_) + 1)]
            for p, q in zip(pts, pts[1:]): g.line(p, q, rgb, a, 6)
            g.text(x0, yy - amp - 40, lab, 'pls', rgb, a, 'la')
    if t >= c['cave']:
        k = kk(t, c['cave'], 0.5); g.rrect(CX - 170, CY + 200, CX + 170, CY + 260, 24, (60, 130, 230), a * k); g.text(CX, CY + 230, 'COZY LIKE A CAVE', 'pls', WHITE, a * k, 'mm')

def draw_coldair(fr, g, t, t0, t1, a):
    c = CUES['coldair']
    g.text(CX, PY0 + 40, 'COLD AIR HOLDS LESS WATER', 'pls', ICE, a, 'ma')
    for side, (xx, rgb, n, lab) in enumerate([(CX - 200, (255, 170, 110), 18, 'WARM AIR'), (CX + 200, (120, 180, 255), 6, 'COLD AIR')]):
        kc = 1.0 if side == 0 else kk(t, c['cold'], 0.6)
        g.rrect(xx - 150, CY - 190, xx + 150, CY + 20, 20, rgb, a * 0.18 * kc, 3)
        for i in range(int(n)): g.circ((xx - 110 + (i % 6) * 44, CY - 160 + (i // 6) * 50 + 4 * math.sin(t * 2 + i)), 9, (150, 210, 255), a * kc)
        g.text(xx, CY + 50, lab, 'pls', rgb, a * kc, 'mm')
    if t >= c['rain']:
        k = kk(t, c['rain'], 0.5)
        for side, (xx, n) in enumerate([(CX - 200, 9), (CX + 200, 3)]):
            for i in range(n):
                u = (t * 0.9 + i / n) % 1.0; g.line((xx - 100 + i * (200 / max(1, n - 1)), CY + 90 + 80 * u), (xx - 100 + i * (200 / max(1, n - 1)), CY + 108 + 80 * u), (150, 210, 255), a * k, 4)
        for i, xx in enumerate((CX - 200, CX + 200)):
            for j in range(4 if i == 0 else 2): tree(g, xx - 90 + j * 60, CY + 250, 0.9 if i == 0 else 0.6, (60, 190, 90), a * k)
        g.text(CX, CY + 330, 'LESS RAIN → SMALLER FORESTS', 'pls', GREEN, a * k, 'mm')

def draw_icechart(fr, g, t, t0, t1, a):
    c = CUES['icechart']
    g.text(CX, PY0 + 40, 'FAST COLD, SLOW ICE', 'pl', ICE, a, 'ma')
    ks = ease_io((t - c['snowball']) / 1.0) * (1 - ease_out((t - c['temp'] + 0.2) / 0.5))
    if ks > 0.01:
        prog_ = clamp((t - c['snowball']) / max(1.0, c['temp'] - c['snowball']))
        g.line((CX - 320, CY - 120), (CX + 320, CY + 100), (180, 190, 210), a * ks, 8)
        bx = CX - 320 + 640 * prog_; by = CY - 120 + 220 * prog_ - 20 - 30 * prog_
        g.circ((bx, by - 10), 14 + 52 * prog_, (245, 250, 255), a * ks)
    kt = ease_out((t - c['temp'] + 0.2) / 0.5)
    if kt > 0.01:
        x0, x1, y0, y1 = CX - 300, CX + 300, CY - 150, CY + 170
        g.line((x0, y1), (x1, y1), WHITE, a * kt, 4); g.line((x0, y0), (x0, y1), WHITE, a * kt, 4)
        g.text(x0 + 10, y0 - 10, 'CHANGE', 'pls', ICE, a * kt, 'la')
        pt = clamp((t - c['temp']) / 1.5); pi = clamp((t - c['ice']) / 2.5)
        for i in range(int(60 * pt)):
            u = i / 60; u2 = (i + 1) / 60; f = lambda u_: 1 - math.exp(-5 * u_)
            g.line((x0 + 600 * u, y1 - 270 * f(u)), (x0 + 600 * u2, y1 - 270 * f(u2)), CYAN, a * kt, 7)
        for i in range(int(60 * pi)):
            u = i / 60; u2 = (i + 1) / 60
            g.line((x0 + 600 * u, y1 - 270 * 0.9 * u ** 1.6), (x0 + 600 * u2, y1 - 270 * 0.9 * u2 ** 1.6), WHITE, a * kt, 7)
        if pt > 0.2: g.text(x0 + 140, y0 + 60, 'TEMPERATURE', 'pls', CYAN, a * kt, 'la')
        if pi > 0.3: g.text(x0 + 470, y1 - 195, 'ICE SHEETS', 'pls', WHITE, a * kt, 'la')
        if t >= c['hundred']:
            k = kk(t, c['hundred'], 0.5); xx = x0 + 600 * 0.06
            g.line((xx, y0 + 30), (xx, y1), AMBER, a * k, 4); g.text(xx, y1 + 20, '100 YEARS', 'pls', AMBER, a * k, 'la')
            g.text(x1, y1 + 20, 'THOUSANDS OF YEARS →', 'pls', ICE, a * k, 'ra')

def draw_sealevel(fr, g, t, t0, t1, a):
    c = CUES['sealevel']
    g.text(CX, PY0 + 40, 'WHERE DOES THE SEA GO?', 'pl', ICE, a, 'ma')
    drop = 90 * ease_io((t - c['take']) / 2.2); top0 = CY + 20
    g.rrect(CX - 330, top0 + drop, CX - 40, CY + 250, 8, (40, 110, 220), a)
    g.line((CX - 330, top0), (CX - 40, top0), WHITE, a * 0.7, 3); g.text(CX - 330, top0 - 26, 'OLD SEA LEVEL', 'pls', ICE, a * 0.8, 'la')
    g.poly([(CX - 40, CY + 250), (CX - 40, CY + 60), (CX + 80, CY + 60), (CX + 330, CY + 120), (CX + 330, CY + 250)], (120, 90, 70), a)
    kk_ = ease_io((t - c['water']) / 1.6) * 90
    g.rrect(CX + 20, CY - 20 - kk_ * 0.9 + 80, CX + 300, CY + 60, 10, (245, 250, 255), a * clamp(kk_ / 40))
    if t >= c['snow']:
        k = kk(t, c['snow'], 0.5); cloud(g, CX + 150, CY - 150, 1.4, (150, 165, 190), a * k)
        for i in range(8):
            u = (t * 0.6 + i / 8) % 1.0; g.circ((CX + 60 + i * 34, CY - 100 + 130 * u), 6, WHITE, a * k * (1 - u * 0.4))
        g.text(CX + 190, CY - 230, 'SNOW STAYS ON LAND', 'pls', WHITE, a * k, 'mm')
    if t >= c['take']:
        k = kk(t, c['take'], 0.5); g.arrow((CX - 185, CY - 30), (CX - 185, CY + 20 + drop - 14), CYAN, a * k, 6, 18); g.text(CX - 185, CY - 70, 'SEA GETS LOWER', 'pls', CYAN, a * k, 'mm')

def draw_dust(fr, g, t, t0, t1, a):
    c = CUES['dust']
    g.text(CX, PY0 + 40, 'DUST BLOCKS THE SUN', 'pl', ICE, a, 'ma')
    dust = clamp((t - c['dusty']) / 2.5) * (1 - ease_io((t - c['fall']) / 2.0))
    sunr = 60 * (1 - 0.35 * dust)
    g.circ((CX, CY - 40), sunr, GOLD, a * (1 - 0.6 * dust))
    g.rrect(CX - 280, CY - 220, CX + 280, CY + 150, 14, WHITE, a * 0.8, 6); g.line((CX, CY - 220), (CX, CY + 150), WHITE, a * 0.8, 6); g.line((CX - 280, CY - 35), (CX + 280, CY - 35), WHITE, a * 0.8, 6)
    rng = random.Random(4)
    for i in range(int(160 * dust)):
        px = CX - 270 + rng.random() * 540; py = CY - 210 + rng.random() * 350; fy = (t - c['fall']) * 60 if t >= c['fall'] else 0
        g.circ((px, py + max(0, fy) * rng.random()), 2 + rng.random() * 3, (190, 175, 150), a * 0.8)
    for txt, key_, yy in [('VOLCANO', 'vol', CY + 200), ('ASTEROID', 'ast', CY + 255), ('NUCLEAR WAR (SMOKE)', 'sci', CY + 310)]:
        k = kk(t, c[key_], 0.4)
        if k > 0: g.rrect(CX - 200, yy - 22, CX + 200, yy + 22, 18, (120, 70, 50), a * k); g.text(CX, yy, txt, 'pls', WHITE, a * k, 'mm')
    if t >= c['fall']: g.text(CX, CY - 250, 'THE SUN COMES BACK', 'pls', GOLD, a * kk(t, c['fall'] + 0.8, 0.5), 'mm')

def draw_orbit(fr, g, t, t0, t1, a):
    c = CUES['orbit']
    g.text(CX, PY0 + 40, 'WHAT CHANGES AN ICE AGE?', 'pl', ICE, a, 'ma')
    sx, sy = CX - 40, CY - 30; wob = 0.5 + 0.5 * math.sin((t - c['path']) * 0.9) if t >= c['path'] else 0.0
    ax, ay = 250, 150 - 55 * wob
    g.circ((sx, sy), 40, GOLD, a)
    g.arc((sx + 40, sy), (ax, ay), 0, 360, WHITE, a * 0.6, 3)
    ang = t * 0.8; g.circ((sx + 40 + ax * math.cos(ang), sy + ay * math.sin(ang)), 14, (70, 140, 230), a)
    if t >= c['path']: g.text(CX, CY + 190, 'TINY, SLOW CHANGES', 'pl', CYAN, a * kk(t, c['path'], 0.5), 'mm')
    if t >= c['years']: g.text(CX, CY + 240, 'OVER TENS OF THOUSANDS OF YEARS', 'pls', ICE, a * kk(t, c['years'], 0.5), 'mm')
    if t >= c['dim']:
        k = kk(t, c['dim'], 0.4); g.rrect(CX - 210, CY - 260, CX + 210, CY - 214, 20, (80, 60, 50), a * k); g.text(CX, CY - 237, 'DIMMER SUN? UNLIKELY', 'pls', WHITE, a * k, 'mm')
    if t >= c['fact']:
        k = kk(t, c['fact'], 0.5); g.arrow((CX + 250, CY - 100), (CX + 250, CY - 190 - 10 * math.sin(t * 4)), GOLD, a * k, 7, 20); g.text(CX + 250, CY - 215, 'SLOWLY BRIGHTER', 'pls', GOLD, a * k, 'mm')

# ---------------------------------------------------------------- on-picture overlays (Month 3) and one-time Professor intro
def pill(fr, g, x0, y0, x1, y1, a, rgb=CYAN):
    if a <= 0.01: return
    glass(fr, x0, y0, x1, y1, a, r=(y1 - y0) // 2, dark=0.70); g.rrect(x0, y0, x1, y1, (y1 - y0) // 2, rgb, a * 0.8, 2)
def ov_months(fr, g, a, filled, label, lab_col, cell_col):
    cell, gap, n = 36, 5, 12; w = n * cell + (n - 1) * gap; x0 = 1850 - w; y = 972
    pill(fr, g, x0 - 28, y - 96, 1878, y + 52, a)
    g.text(x0, y - 66, label, 'pls', lab_col, a, 'la')
    for i in range(n):
        f = clamp(filled - i); xx = x0 + i * (cell + gap)
        g.rrect(xx, y, xx + cell, y + 34, 6, WHITE, a * 0.2)
        if f > 0: g.rrect(xx, y, xx + cell * f, y + 34, 6, cell_col, a)
def ov_fridge(fr, g, t, a):
    c = CUES['fridge']; fill = 3.5 * ease_io((t - c['hold']) / 1.4) if t >= c['hold'] else 0.0
    lab = 'THEN: NEXT HARVEST NEEDED' if t >= c['after'] else 'GRAIN STORAGE: A FEW MONTHS'
    ov_months(fr, g, a, fill, lab, CYAN if t >= c['after'] else GOLD, GOLD)
def ov_fridge2(fr, g, t, a):
    c = CUES['fridge2']; left = max(0.0, 3.5 - 3.5 * ease_io((t - c['empty']) / 2.2))
    lab = 'RACING THE CLOCK' if t >= c['clock'] else 'THE FRIDGE RUNS EMPTY'
    ov_months(fr, g, a, left, lab, RED if t >= c['clock'] else GOLD, (255, 110, 80) if left < 1.2 else GOLD)
def ov_tambora(fr, g, t, a):
    c = CUES['tambora']
    def ph(t0, t1): return ease_out((t - t0) / 0.4) * (1 - ease_out((t - (t1 - 0.3)) / 0.3)) * a if t0 <= t < t1 else 0.0
    k = ph(c['y1816'], c['june'])
    if k > 0.01: pill(fr, g, 1380, 60, 1860, 170, k); g.text(1430, 112, '1816', 'plb', WHITE, k, 'lm'); g.text(1640, 112, 'AFTER TAMBORA', 'pls', ICE, k, 'lm')
    k = ph(c['june'], c['crops'])
    if k > 0.01: pill(fr, g, 1290, 60, 1860, 150, k); g.text(1575, 105, 'SNOW IN JUNE · NEW ENGLAND', 'pls', WHITE, k, 'mm')
    for i, (txt, x0, x1) in enumerate([('CROPS FAILED', 760, 1080), ('PRICES EXPLODED', 1100, 1480), ('FAMINE SPREAD', 1500, 1860)]):
        k = ph(c['crops'] + i * 0.6, c['cool'])
        if k > 0.01: pill(fr, g, x0, 60, x1, 140, k, (255, 110, 90)); g.text((x0 + x1) // 2, 100, txt, 'pls', WHITE, k, 'mm')
    k = ph(c['cool'], END('m3_prof3') + 0.3)
    if k > 0.01:
        pill(fr, g, 120, 470, 860, 570, k, AMBER); g.text(490, 520, 'COOLED BY LESS THAN 1\u00b0C', 'pl', AMBER, k, 'mm')
OV = {'fridge': ov_fridge, 'fridge2': ov_fridge2, 'tambora': ov_tambora}
T_PROF_INTRO = T('d1_bo1', 'professor why does')
def draw_prof_intro(fr, g, t):
    k = t - T_PROF_INTRO
    if not (0 <= k < 3.6): return
    a = ease_out(k / 0.4) * (1 - ease_out((k - 3.2) / 0.4)); x = int(-60 * (1 - ease_out(k / 0.5)))
    pill(fr, g, 60 + x, 930, 440 + x, 996, a, GREEN); g.circ((92 + x, 963), 9, GREEN, a); g.text(116 + x, 963, 'THE PROFESSOR', 'pl', WHITE, a, 'lm')
# ================================================================ NEW OVERLAY SYSTEM (feedback round 3)
CLICKS = []
def reg_click(t): CLICKS.append(t)
for _n, _s in (('plt', 26), ('sm', 20), ('lbl', 24)): F[_n] = ImageFont.truetype(FB, _s)
def tw(font, s): return F[font].getlength(s)
def card(fr, g, x0, y0, x1, y1, a, rgb=CYAN, r=22, dark=0.74):
    if a <= 0.01: return
    glass(fr, x0, y0, x1, y1, a, r=r, dark=dark); g.rrect(x0, y0, x1, y1, r, rgb, a * 0.85, 2)
def vis(t, t0, t1, d_in=0.35, d_out=0.35):
    if t < t0 or t >= t1: return 0.0
    return ease_out((t - t0) / d_in) * (1 - ease_out((t - (t1 - d_out)) / d_out))
def pp(t, t0, d=0.3): return ease_out((t - t0) / d)
def shot_state(t):
    for sid, t0, mv, t1 in SHOTS_T:
        if t0 <= t < t1: return sid, mv, (t - t0) / max(0.01, t1 - t0)
    sid, t0, mv, t1 = SHOTS_T[-1]; return sid, mv, 1.0
def shot_of(t): return shot_state(t)[0].split('#')[0]
def anchor_xy(sid, mv, u, uu, vv):
    z0, z1, cx0, cx1, cy0, cy1 = MOVES[mv]
    e = ease_io(u) if mv in ('in', 'out', 'fast') else clamp(u)
    z = z0 + (z1 - z0) * e; cx = cx0 + (cx1 - cx0) * e; cy = cy0 + (cy1 - cy0) * e
    ch, cw = 1296 / z, 2304 / z; maxx, maxy = (2304 - cw) / 2, (1296 - ch) / 2
    x0 = 1152 - cw / 2 + cx * maxx; y0 = 648 - ch / 2 + cy * maxy
    return (uu * 2304 - x0) * W / cw, (vv * 1296 - y0) * H / ch
# ---- icons
def sun_icon(g, cx, cy, r, al, rgb=GOLD, rot=0.0):
    g.circ((cx, cy), r, rgb, al)
    for i in range(8):
        a_ = rot + i * math.pi / 4
        g.line((cx + (r + 5) * math.cos(a_), cy + (r + 5) * math.sin(a_)), (cx + (r * 1.65) * math.cos(a_), cy + (r * 1.65) * math.sin(a_)), rgb, al, max(2, int(r / 6)))
def snowflake(g, cx, cy, r, al, rgb=ICE):
    for i in range(3):
        a_ = i * math.pi / 3; g.line((cx - r * math.cos(a_), cy - r * math.sin(a_)), (cx + r * math.cos(a_), cy + r * math.sin(a_)), rgb, al, max(2, int(r / 7)))
def xmark(g, cx, cy, r, al, rgb=RED, th=7):
    g.line((cx - r, cy - r), (cx + r, cy + r), rgb, al, th); g.line((cx + r, cy - r), (cx - r, cy + r), rgb, al, th)
def sack_icon(g, cx, cy, s, al, rgb=(215, 175, 95)):
    g.rrect(cx - 26 * s, cy - 14 * s, cx + 26 * s, cy + 34 * s, int(14 * s), rgb, al)
    g.poly([(cx - 14 * s, cy - 14 * s), (cx - 20 * s, cy - 34 * s), (cx - 4 * s, cy - 22 * s), (cx + 4 * s, cy - 22 * s), (cx + 20 * s, cy - 34 * s), (cx + 14 * s, cy - 14 * s)], rgb, al)
    g.line((cx - 15 * s, cy - 14 * s), (cx + 15 * s, cy - 14 * s), (120, 80, 40), al, max(2, int(3 * s)))
def bulb_icon(g, cx, cy, r, al, on=1.0, rgb=(255, 225, 120)):
    if on > 0.05:
        g.circ((cx, cy), r * 1.9, rgb, al * 0.20 * on)
        for i in range(8):
            a_ = i * math.pi / 4 + math.pi / 8; g.line((cx + r * 1.3 * math.cos(a_), cy + r * 1.3 * math.sin(a_)), (cx + r * 1.8 * math.cos(a_), cy + r * 1.8 * math.sin(a_)), rgb, al * on, max(2, int(r / 6)))
    g.circ((cx, cy), r, rgb if on > 0.5 else (110, 115, 130), al)
    g.rrect(cx - r * 0.5, cy + r * 0.85, cx + r * 0.5, cy + r * 1.35, 3, (170, 175, 190), al)
def pin_icon(g, cx, cy, s, al, rgb=RED):
    g.poly([(cx - 10 * s, cy), (cx + 10 * s, cy), (cx, cy + 26 * s)], rgb, al); g.circ((cx, cy - 4 * s), 12 * s, rgb, al); g.circ((cx, cy - 4 * s), 5 * s, WHITE, al)
def cal_icon(g, x, y, w, h, al, month='JUN', day='15'):
    g.rrect(x, y, x + w, y + h, 12, (245, 248, 252), al); g.rrect(x, y, x + w, y + h * 0.30, 12, (220, 60, 55), al)
    g.rrect(x, y + h * 0.16, x + w, y + h * 0.30, 0, (220, 60, 55), al)
    g.text(x + w / 2, y + h * 0.15, month, 'plt', WHITE, al, 'mm'); g.text(x + w / 2, y + h * 0.66, day, 'plb', (30, 40, 70), al, 'mm')
def volcano_icon(g, cx, cy, s, al, t=0.0):
    g.poly([(cx - 52 * s, cy + 30 * s), (cx - 12 * s, cy - 24 * s), (cx + 12 * s, cy - 24 * s), (cx + 52 * s, cy + 30 * s)], (110, 95, 90), al)
    g.poly([(cx - 12 * s, cy - 24 * s), (cx - 3 * s, cy + 8 * s), (cx + 3 * s, cy - 2 * s), (cx + 12 * s, cy - 24 * s)], (255, 120, 50), al)
    for i in range(3):
        u = (t * 0.8 + i / 3) % 1.0; g.circ((cx + 8 * s * math.sin(i * 2 + t * 2), cy - 30 * s - 46 * s * u), (10 + 14 * u) * s, (150, 150, 160), al * (1 - u) * 0.9)
def wheat_icon(g, cx, cy, s, al, rgb=GOLD):
    g.line((cx, cy + 34 * s), (cx, cy - 26 * s), rgb, al, max(2, int(3 * s)))
    for i in range(4):
        yy = cy - 22 * s + i * 14 * s; g.circ((cx - 9 * s, yy), 6 * s, rgb, al); g.circ((cx + 9 * s, yy + 5 * s), 6 * s, rgb, al)
    g.circ((cx, cy - 32 * s), 6 * s, rgb, al)
def bars_icon(g, cx, cy, s, al, rgb=RED, up=1.0):
    for i in range(4):
        h = (14 + 16 * i) * s * (0.4 + 0.6 * up); g.rrect(cx - 40 * s + i * 22 * s, cy + 30 * s - h, cx - 40 * s + i * 22 * s + 16 * s, cy + 30 * s, 3, rgb, al)
def bowl_icon(g, cx, cy, s, al, rgb=(220, 220, 230)):
    g.arc((cx, cy), (36 * s, 30 * s), 0, 180, rgb, al, max(3, int(6 * s))); g.line((cx - 36 * s, cy), (cx + 36 * s, cy), rgb, al, max(3, int(6 * s)))
def thermo_icon(g, cx, cy, s, al, level, rgb=CYAN):
    g.rrect(cx - 9 * s, cy - 60 * s, cx + 9 * s, cy + 40 * s, int(9 * s), WHITE, al * 0.3)
    top = cy + 40 * s - (96 * s) * clamp(level); g.rrect(cx - 5 * s, top, cx + 5 * s, cy + 40 * s, int(5 * s), rgb, al)
    g.circ((cx, cy + 52 * s), 17 * s, WHITE, al * 0.3); g.circ((cx, cy + 52 * s), 12 * s, rgb, al)
def eye_icon(g, cx, cy, s, al, rgb=WHITE):
    g.arc((cx, cy + 6 * s), (34 * s, 22 * s), 200, 340, rgb, al, max(3, int(5 * s))); g.arc((cx, cy - 6 * s), (34 * s, 22 * s), 20, 160, rgb, al, max(3, int(5 * s))); g.circ((cx, cy), 9 * s, rgb, al)
def nose_icon(g, cx, cy, s, al, rgb=WHITE):
    g.line((cx - 4 * s, cy - 26 * s), (cx + 6 * s, cy + 14 * s), rgb, al, max(3, int(5 * s))); g.arc((cx, cy + 16 * s), (18 * s, 12 * s), 0, 180, rgb, al, max(3, int(5 * s)))
def clock_icon(g, cx, cy, r, al, ang, rgb=CYAN):
    g.circ((cx, cy), r, WHITE, al, 5); g.line((cx, cy), (cx + r * 0.7 * math.sin(ang), cy - r * 0.7 * math.cos(ang)), rgb, al, 5); g.line((cx, cy), (cx + r * 0.45 * math.sin(ang / 12), cy - r * 0.45 * math.cos(ang / 12)), WHITE, al, 5)
def pot_icon(g, cx, cy, s, al, t=0.0):
    g.rrect(cx - 36 * s, cy - 8 * s, cx + 36 * s, cy + 30 * s, int(8 * s), (90, 95, 110), al); g.line((cx - 36 * s, cy - 2 * s), (cx - 52 * s, cy - 8 * s), (90, 95, 110), al, 5); g.line((cx + 36 * s, cy - 2 * s), (cx + 52 * s, cy - 8 * s), (90, 95, 110), al, 5)
    for i in range(3):
        u = (t * 0.9 + i / 3) % 1.0; g.line((cx - 16 * s + i * 16 * s + 4 * math.sin(t * 5 + i), cy - 14 * s - 40 * s * u), (cx - 16 * s + i * 16 * s - 4 * math.sin(t * 5 + i), cy - 30 * s - 40 * s * u), (210, 225, 240), al * (1 - u), 4)
    g.poly([(cx - 8 * s, cy + 52 * s), (cx, cy + 34 * s), (cx + 8 * s, cy + 52 * s)], (255, 140, 40), al)
def check_icon(g, cx, cy, s, al):
    g.line((cx - 22 * s, cy), (cx - 6 * s, cy + 18 * s), GREEN, al, 8); g.line((cx - 6 * s, cy + 18 * s), (cx + 26 * s, cy - 20 * s), GREEN, al, 8)
def warn_icon(g, cx, cy, s, al, rgb=AMBER):
    g.poly([(cx, cy - 46 * s), (cx + 48 * s, cy + 38 * s), (cx - 48 * s, cy + 38 * s)], rgb, al)
    g.poly([(cx, cy - 30 * s), (cx + 36 * s, cy + 32 * s), (cx - 36 * s, cy + 32 * s)], (30, 25, 20), al)
    g.line((cx, cy - 14 * s), (cx, cy + 8 * s), rgb, al, max(4, int(7 * s))); g.circ((cx, cy + 22 * s), 4.5 * s, rgb, al)
def months_strip(g, x, y, w, a, filled, tcol=GOLD, empty_q=0.0, drain_from=None, h=46, qfrom=99):
    cw = w / 12
    for i in range(12):
        xx = x + i * cw; f = clamp(filled - i)
        g.rrect(xx + 2, y, xx + cw - 2, y + h, 8, WHITE, a * 0.2)
        if f > 0: g.rrect(xx + 2, y, xx + 2 + (cw - 4) * f, y + h, 8, tcol, a)
        if i < qfrom: g.text(xx + cw / 2, y + h / 2, 'JFMAMJJASOND'[i], 'lbl', (20, 30, 50) if f > 0.5 else (200, 215, 235), a * (0.95 if f > 0.5 else 0.6), 'mm')
    return cw
# ---- time cues (None-safe)
def TT(k, ph, fb=0.0):
    r = find(k, ph)
    if r is None: MISSING.append((k, ph)); return place[k]['g0'] + fb
    return r[1]
EV = []   # (t0, t1, fn(fr, g, t, a))
def ev(t0, t1, fn): EV.append((t0, t1, fn))
# ---------------- Day 1: Professor tag + thought cloud
T_PROF_INTRO = TT('d1_bo1', 'professor why does')
def draw_prof_intro(fr, g, t):
    k = t - T_PROF_INTRO
    if not (0 <= k < 3.8): return
    a = ease_out(k / 0.4) * (1 - ease_out((k - 3.4) / 0.4)); sid, mv, u = shot_state(t)
    hx, hy = anchor_xy(sid, mv, u, 0.575, 0.275)
    tx, ty = hx, hy - 125; bw = 350
    card(fr, g, tx - bw / 2, ty - 30, tx + bw / 2, ty + 30, a, GREEN, r=30)
    g.circ((tx - bw / 2 + 28, ty), 8, GREEN, a); g.text(tx + 18, ty, 'THE PROFESSOR', 'pl', WHITE, a, 'mm')
    g.arrow((tx, ty + 34), (hx, hy - 10 + 7 * math.sin(k * 7)), GREEN, a, 6, 22)
reg_click(T_PROF_INTRO + 0.05)
T_WT = TT('d1_bo3', 'what then'); T_TH0 = place['d1_bo3']['g0'] - 0.1; T_TH1 = END('d1_bo3') + 1.0
def draw_thought(fr, g, t):
    if not (T_TH0 <= t < T_TH1): return
    a = vis(t, T_TH0, T_TH1, 0.4, 0.45); sid, mv, u = shot_state(t)
    cx, cy = anchor_xy(sid, mv, u, 0.80, 0.215); hx, hy = anchor_xy(sid, mv, u, 0.615, 0.30)
    for f, r in ((0.12, 9), (0.40, 15), (0.70, 23)):
        px = hx + (cx - 150 - hx) * f; py = hy + (cy + 80 - hy) * f
        g.circ((px, py), r + 3, CYAN, a * 0.9); g.circ((px, py), r, (245, 249, 255), a)
    sc = 1.0 + 0.025 * math.sin(t * 3)
    blobs = [(-175, 18, 62), (-100, -34, 78), (0, -52, 88), (105, -30, 78), (175, 20, 62), (60, 42, 74), (-70, 42, 70)]
    for dx, dy, r in blobs: g.circ((cx + dx * sc, cy + dy * sc), (r + 4) * sc, CYAN, a * 0.9)
    for dx, dy, r in blobs: g.circ((cx + dx * sc, cy + dy * sc), r * sc, (246, 250, 255), a)
    n = int(clamp((t - T_WT) / 0.55) * 10) if t >= T_WT else 0
    s = 'WHAT THEN?'[:n]
    g.text(cx, cy + 2, s, 'plm', (30, 55, 105), a, 'mm')
ev(T_TH0, T_TH1, None)  # handled by dedicated draw (kept for the clicks timeline)
EV.pop()
reg_click(T_WT)
# ---------------- Week 1: eating snow (picture W3b) and carbon monoxide (W5b/W5a)
ZS = (768, 32, 1498, 248)
Tw0 = place['w1_prof1']['g0']; Tw_melt = TT('w1_prof1', 'melt it first'); Tw1 = END('w1_prof1') + 0.2
def ev_snow(fr, g, t, a):
    x0, y0, x1, y1 = ZS; card(fr, g, x0, y0, x1, y1, a, CYAN); cx = x0 + 150; cy = (y0 + y1) / 2
    if t < Tw_melt:
        lvl = 0.85 - 0.55 * ease_io((t - TT('w1_prof1', 'can cool')) / 1.4) if t >= TT('w1_prof1', 'can cool') else 0.85
        g.circ((cx - 70, cy + 6), 34, (245, 250, 255), a); snowflake(g, cx - 70, cy + 6, 22, a, (120, 170, 220))
        g.arrow((cx - 28, cy + 6), (cx + 12, cy + 6), WHITE, a, 5, 14); thermo_icon(g, cx + 60, cy - 8, 1.0, a, lvl)
        g.text(x0 + 300, cy - 34, 'EATING SNOW', 'pl', ICE, a, 'lm'); g.text(x0 + 300, cy + 6, 'COOLS YOUR BODY DOWN', 'pls', WHITE, a, 'lm')
        g.text(x0 + 300, cy + 44, 'BODY HEAT ↓', 'pls', CYAN, a * clamp(0.3 + lvl * 0 + (1 - lvl)), 'lm')
    else:
        k = pp(t, Tw_melt); pot_icon(g, cx - 10, cy - 8, 1.25, a * k, t); check_icon(g, cx + 80, cy - 26, 1.0, a * pp(t, Tw_melt + 0.5))
        g.text(x0 + 300, cy - 24, 'MELT IT FIRST.', 'pl', GREEN, a * k, 'lm'); g.text(x0 + 300, cy + 22, 'THEN DRINK.', 'pl', WHITE, a * pp(t, TT('w1_prof1', 'then drink', 0.4)), 'lm')
ev(Tw0 + 0.1, Tw1, ev_snow); reg_click(Tw0 + 0.2); reg_click(Tw_melt)
ZC = (864, 43, 1536, 324)
Tc0 = place['w1_prof2']['g0']; Tc_co = TT('w1_prof2', 'carbon monoxide'); Tc_kill = TT('w1_prof2', 'silent killers'); Tc_see = TT('w1_prof2', 'you cant see'); Tc_sm = TT('w1_prof2', 'you cant smell'); Tc1 = END('w1_prof2') + 0.5
def ev_co(fr, g, t, a):
    x0, y0, x1, y1 = ZC; y1 = y0 + (310 if t >= Tc_see else (195 if t >= Tc_kill else 125)); card(fr, g, x0, y0, x1, y1, a, AMBER)
    k = pp(t, Tc_co - 0.3)
    mx, my = x0 + 70, y0 + 66
    g.line((mx + 30, my - 6), (mx + 78, my - 6), WHITE, a * k, 5); g.line((mx + 30, my + 6), (mx + 78, my + 6), WHITE, a * k, 5)
    g.circ((mx, my), 30, (70, 75, 90), a * k); g.circ((mx + 108, my), 30, (230, 70, 60), a * k)
    g.text(mx, my, 'C', 'pl', WHITE, a * k, 'mm'); g.text(mx + 108, my, 'O', 'pl', WHITE, a * k, 'mm')
    g.text(x0 + 220, y0 + 50, 'CARBON MONOXIDE', 'pl', WHITE, a * k, 'lm'); g.text(x0 + 220, y0 + 86, 'FROM BURNING INDOORS', 'sm', ICE, a * k, 'lm')
    ky = pp(t, Tc_kill)
    if ky > 0.01: card(fr, g, x0 + 24, y0 + 126, x1 - 24, y0 + 176, a * ky, RED, r=25); g.text((x0 + x1) / 2, y0 + 151, 'ONE OF THE BIGGEST SILENT KILLERS', 'lbl', WHITE, a * ky, 'mm')
    ks = pp(t, Tc_see); km = pp(t, Tc_sm)
    if ks > 0.01: eye_icon(g, x0 + 130, y0 + 244, 1.1, a * ks); xmark(g, x0 + 130, y0 + 244, 36, a * ks); g.text(x0 + 130, y0 + 290, 'NO COLOR', 'lbl', WHITE, a * ks, 'mm')
    if km > 0.01: nose_icon(g, x0 + 380, y0 + 238, 1.1, a * km); xmark(g, x0 + 380, y0 + 244, 36, a * km); g.text(x0 + 380, y0 + 290, 'NO SMELL', 'lbl', WHITE, a * km, 'mm')
ev(Tc0 + 0.1, Tc1, ev_co); [reg_click(x) for x in (Tc_co - 0.3, Tc_kill, Tc_see, Tc_sm)]
# ---------------- Month 1: warning on the half-and-half tree
T_M6 = TT('m1_bo', 'its the missing'); T_M6E = END('m1_bo') + 0.2
ZW = (1152, 54, 1862, 324)
def ev_warn(fr, g, t, a):
    x0, y0, x1, y1 = ZW; pul = 0.5 + 0.5 * math.sin((t - T_M6) * 5)
    card(fr, g, x0, y0, x1, y1, a, AMBER, dark=0.78); g.rrect(x0 - 3, y0 - 3, x1 + 3, y1 + 3, 24, AMBER, a * 0.25 * pul, 6)
    warn_icon(g, x0 + 110, y0 + 135, 1.9 + 0.06 * pul, a)
    g.text(x0 + 235, y0 + 82, 'WARNING', 'pls', AMBER, a, 'lm'); g.text(x0 + 235, y0 + 136, 'HALF OF THE', 'pl', WHITE, a, 'lm'); g.text(x0 + 235, y0 + 178, 'CYCLE IS MISSING', 'pl', WHITE, a, 'lm')
    g.text(x0 + 235, y0 + 226, 'SPRING NEVER ARRIVES', 'sm', ICE, a * pp(t, T_M6 + 1.0), 'lm')
ev(T_M6, T_M6E, ev_warn); reg_click(T_M6)
HUD_OFF = (T_M6 - 0.25, T_M6E + 0.2)
# ---------------- Month 3
def stripcard(fr, g, box, a, title, filled, drain=False, flag=False, q=False, clock=None, tcol=GOLD, qfrom=99):
    x0, y0, x1, y1 = box; card(fr, g, x0, y0, x1, y1, a, tcol)
    g.text(x0 + 26, y0 + 34, title, 'pls', tcol, a, 'lm')
    cw = months_strip(g, x0 + 24, y0 + 74, x1 - x0 - 48, a, filled, tcol, qfrom=qfrom)
    return cw
ZM = (960, 40, 1870, 250)
# frozen soil (Y1 start)
Tm1s = TT('m3_bo1', 'seeds cant sprout'); Tm1e = TT('m3_bo1', 'professor how much') - 0.1
ZSeed = (1344, 43, 1882, 300)
def ev_seed(fr, g, t, a):
    x0, y0, x1, y1 = ZSeed; card(fr, g, x0, y0, x1, y1, a, CYAN); cx = x0 + 90; cy = (y0 + y1) / 2
    g.circ((cx, cy + 6), 28, (150, 100, 55), a); g.arc((cx, cy - 22), (26, 34), 200, 340, GREEN, a * pp(t, Tm1s + 0.8), 6)
    snowflake(g, cx + 30, cy - 36, 26, a, ICE); xmark(g, cx, cy + 6, 44, a * pp(t, Tm1s + 0.5), RED, 8)
    g.text(x0 + 170, cy - 26, 'SEEDS CAN’T', 'pl', WHITE, a, 'lm'); g.text(x0 + 170, cy + 14, 'SPROUT IN', 'pl', WHITE, a, 'lm'); g.text(x0 + 170, cy + 54, 'FROZEN SOIL', 'pl', CYAN, a, 'lm')
ev(Tm1s - 0.2, Tm1e, ev_seed); reg_click(Tm1s - 0.2)
# silo question
Tq0 = TT('m3_bo1', 'professor how much'); Tq1 = END('m3_bo1') + 0.3
ZQ = (40, 650, 760, 880)
def ev_q(fr, g, t, a):
    x0, y0, x1, y1 = ZQ; card(fr, g, x0, y0, x1, y1, a, GOLD); sack_icon(g, x0 + 100, y0 + 120, 2.0, a)
    g.text(x0 + 200, y0 + 70, 'HOW MUCH FOOD', 'pl', WHITE, a, 'lm'); g.text(x0 + 200, y0 + 112, 'DOES THE WORLD', 'pl', WHITE, a, 'lm'); g.text(x0 + 200, y0 + 154, 'KEEP IN STORAGE?', 'pl', GOLD, a, 'lm')
    g.text(x1 - 60, y0 + 170, '?', 'plx', GOLD, a * (0.6 + 0.4 * math.sin(t * 5)), 'mm')
ev(Tq0, Tq1, ev_q); reg_click(Tq0)
# fridge calendar (N1)
Tf0 = place['m3_prof1']['g0']; Tf_giant = TT('m3_prof1', 'one giant fridge'); Tf_hold = TT('m3_prof1', 'it holds roughly'); Tf_after = TT('m3_prof1', 'after that we need'); Tf1 = END('m3_prof1') + 0.3
def ev_store(fr, g, t, a):
    x0, y0, x1, y1 = ZM; stripcard(fr, g, ZM, a, 'WORLD GRAIN STORAGE', 3.0 * ease_io((t - Tf_hold) / 1.2) if t >= Tf_hold else 0.0)
    s = 0.9 + 0.3 * ease_io((t - Tf_giant) / 0.8)
    g.rrect(x1 - 90, y0 + 62 - 50 * s, x1 - 90 + 40 * s, y0 + 62, 6, (225, 235, 245), a); g.line((x1 - 90, y0 + 62 - 26 * s), (x1 - 90 + 40 * s, y0 + 62 - 26 * s), (150, 170, 190), a, 3)
    if t >= Tf_hold:
        k = pp(t, Tf_hold + 1.0); g.text(x0 + 26, y1 - 30, 'ONLY A FEW MONTHS OF GRAIN', 'pls', GOLD, a * k, 'lm')
    if t >= Tf_after:
        k = pp(t, Tf_after); cwid = (x1 - x0 - 48) / 12; fx = x0 + 24 + 11 * cwid + cwid / 2
        g.line((fx, y0 + 70), (fx, y0 + 52), GREEN, a * k, 4); g.poly([(fx, y0 + 52), (fx + 34, y0 + 60), (fx, y0 + 68)], GREEN, a * k)
        g.arrow((x0 + 24 + 3 * cwid + 4, y0 + 148), (fx - 6, y0 + 148), CYAN, a * k * 0.9, 4, 12); g.text(fx, y1 - 30, 'NEXT HARVEST', 'pls', GREEN, a * k, 'rm' if False else 'mm')
ev(Tf0 + 0.1, Tf1, ev_store); reg_click(Tf0 + 0.1); reg_click(Tf_hold); reg_click(Tf_after)
# if the next harvest never comes (new shot M3a, zone like Y1 top-right)
Th0 = place['m3_bo2']['g0']; Th1 = END('m3_bo2') + 0.3
ZH = (1000, 40, 1870, 235)
def ev_never(fr, g, t, a):
    x0, y0, x1, y1 = ZH; stripcard(fr, g, ZH, a, 'NEXT HARVEST ARRIVES IN…', 3.0, tcol=GOLD, qfrom=3)
    cw = (x1 - x0 - 48) / 12
    for i in range(3, 12):
        xx = x0 + 24 + i * cw; g.text(xx + cw / 2, y0 + 97, '?', 'pl', RED, a * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 6 - i))), 'mm')
    g.text((x0 + x1) / 2, y1 - 40, 'NEVER?', 'plm', RED, a * pp(t, Th0 + 1.2), 'mm')
ev(Th0, Th1, ev_never); reg_click(Th0)
# the fridge runs empty
Te0 = place['m3_prof2']['g0']; Te_e = TT('m3_prof2', 'then the fridge'); Te_c = TT('m3_prof2', 'thats the clock'); Te1 = END('m3_prof2') + 0.3
ZE = (960, 40, 1870, 270)
def ev_empty(fr, g, t, a):
    x0, y0, x1, y1 = ZE; left = max(0.0, 3.0 - 3.0 * ease_io((t - Te_e - 0.3) / 2.2))
    stripcard(fr, g, ZE, a, 'GRAIN LEFT', left, tcol=RED if left < 1.5 else GOLD)
    g.text(x1 - 40, y0 + 34, f'{left:.1f} MONTHS', 'pls', RED if left < 1.5 else GOLD, a, 'rm')
    if t >= Te_c:
        k = pp(t, Te_c); clock_icon(g, x0 + 80, y1 - 52, 34, a * k, (t - Te_c) * 5.0, RED); g.text(x0 + 140, y1 - 52, 'THE CLOCK EVERYONE IS RACING', 'lbl', WHITE, a * k, 'lm')
ev(Te0, Te1, ev_empty); reg_click(Te0); reg_click(Te_c)
# Tambora
Tt = {k: TT('m3_prof3', p) for k, p in dict(y1816='in 1816', volc='tambora volcano', summer='summer nearly', eu='across europe', na='north america', june='snow in june', ne='new england', crops='crops failed', price='food prices', fam='famine spread', cool='and the planet', less='less than one').items()}
Tt1 = END('m3_prof3') + 0.3
ZT = (1190, 32, 1882, 215)
def ev_tam_a(fr, g, t, a):
    x0, y0, x1, y1 = ZT; card(fr, g, x0, y0, x1, y1, a, (255, 130, 70)); volcano_icon(g, x0 + 80, y0 + 100, 1.2, a, t)
    g.text(x0 + 170, y0 + 74, '1816', 'plb', WHITE, a, 'lm'); g.text(x0 + 360, y0 + 62, 'TAMBORA', 'pl', (255, 150, 90), a * pp(t, Tt['volc']), 'lm'); g.text(x0 + 360, y0 + 100, 'ERUPTS', 'pl', WHITE, a * pp(t, Tt['volc'] + 0.2), 'lm')
ev(Tt['y1816'] - 0.1, Tt['summer'] - 0.1, ev_tam_a); reg_click(Tt['y1816']); reg_click(Tt['volc'])
def ev_tam_b(fr, g, t, a):
    x0, y0, x1, y1 = ZT; card(fr, g, x0, y0, x1, y1, a, GOLD); sun_icon(g, x0 + 70, y0 + 66, 26, a, GOLD); xmark(g, x0 + 70, y0 + 66, 40, a, RED, 7)
    g.text(x0 + 140, y0 + 50, 'SUMMER NEARLY', 'pl', WHITE, a, 'lm'); g.text(x0 + 140, y0 + 88, 'DISAPPEARED', 'pl', GOLD, a, 'lm')
    for i, (txt, key) in enumerate((('EUROPE', 'eu'), ('NORTH AMERICA', 'na'))):
        k = pp(t, Tt[key]); xx0 = x0 + 30 + i * 220; card(fr, g, xx0, y0 + 126, xx0 + (190 if i == 0 else 270), y0 + 168, a * k, CYAN, r=21)
        g.text(xx0 + (95 if i == 0 else 135), y0 + 147, txt, 'lbl', WHITE, a * k, 'mm')
ev(Tt['summer'] - 0.1, Tt['june'] - 0.1, ev_tam_b); reg_click(Tt['summer']); reg_click(Tt['eu']); reg_click(Tt['na'])
def ev_tam_c(fr, g, t, a):
    x0, y0, x1, y1 = ZT; card(fr, g, x0, y0, x1, y1, a, ICE); cal_icon(g, x0 + 24, y0 + 22, 112, 128, a)
    for i in range(7): g.circ((x0 + 36 + (i * 17) % 90 + 4 * math.sin(t * 3 + i), y0 + 70 + ((t * 70 + i * 23) % 70)), 4, (170, 200, 240), a * 0.9)
    g.text(x0 + 165, y0 + 56, 'SNOW IN JUNE', 'pl', WHITE, a, 'lm')
    k = pp(t, Tt['ne']); card(fr, g, x0 + 160, y0 + 100, x0 + 420, y0 + 150, a * k, RED, r=25); pin_icon(g, x0 + 190, y0 + 118, 0.9, a * k); g.text(x0 + 305, y0 + 126, 'NEW ENGLAND', 'lbl', WHITE, a * k, 'mm')
ev(Tt['june'] - 0.1, Tt['crops'] - 0.1, ev_tam_c); reg_click(Tt['june']); reg_click(Tt['ne'])
ZTc = (600, 835, 1880, 1040)
def ev_tam_d(fr, g, t, a):
    x0, y0, x1, y1 = ZTc; items = [('CROPS FAILED', 'crops'), ('PRICES EXPLODED', 'price'), ('FAMINE SPREADS', 'fam')]
    for i, (txt, key) in enumerate(items):
        k = pp(t, Tt[key]); xx0 = x0 + i * 440; ya = y0 + 14 * (1 - k)
        card(fr, g, xx0, ya, xx0 + 400, ya + 200, a * k, (255, 110, 90)); cx, cy = xx0 + 200, ya + 78
        if i == 0: wheat_icon(g, cx, cy, 1.3, a * k); xmark(g, cx, cy, 40, a * k)
        elif i == 1: bars_icon(g, cx - 10, cy, 1.3, a * k, RED, ease_out((t - Tt[key]) / 1.0)); g.arrow((cx + 30, cy + 20), (cx + 74, cy - 40), RED, a * k, 6, 16)
        else:
            bowl_icon(g, cx, cy + 10, 1.4, a * k)
            for r_ in (46, 70): g.arc((cx, cy + 10), (r_, r_ * 0.7), 0, 360, (255, 110, 90), a * k * (0.8 - 0.35 * ((t * 1.2) % 1.0)), 3)
        g.text(cx, ya + 168, txt, 'plt', WHITE, a * k, 'mm')
ev(Tt['crops'] - 0.1, Tt['cool'] - 0.1, ev_tam_d); [reg_click(Tt[k]) for k in ('crops', 'price', 'fam')]
ZTh = (1440, 250, 1862, 830)
def ev_tam_e(fr, g, t, a):
    x0, y0, x1, y1 = ZTh; card(fr, g, x0, y0, x1, y1, a, CYAN); cx = x0 + 100
    thermo_icon(g, cx, y0 + 270, 3.0, a, 0.60 - 0.12 * ease_io((t - Tt['cool']) / 1.5))
    g.arrow((cx + 70, y0 + 110), (cx + 70, y0 + 232), CYAN, a, 7, 20)
    g.text(x0 + 285, y0 + 190, '< 1°C', 'plb', WHITE, a * pp(t, Tt['less'] - 0.3), 'mm'); g.text(x0 + 285, y0 + 255, 'COLDER ON', 'pls', ICE, a * pp(t, Tt['cool']), 'mm'); g.text(x0 + 285, y0 + 288, 'AVERAGE', 'pls', ICE, a * pp(t, Tt['cool']), 'mm')
ev(Tt['cool'] - 0.1, Tt1, ev_tam_e); reg_click(Tt['cool']); reg_click(Tt['less'])
# ---------------- Year 5: country cards (Russia 2010, India 2022)
Ty = {k: TT('y5_bo1', p) for k, p in dict(ru='russia banned', ru_y='2010', ind='india restricted', ind_y='in 2022', now='now imagine dozens').items()}
def ev_cards(fr, g, t, a):
    x0 = 1190; y0 = 32
    for i, (nm, txt, yr, ck, yk) in enumerate((('RUSSIA', 'GRAIN EXPORT BAN', '2010', 'ru', 'ru_y'), ('INDIA', 'WHEAT EXPORTS RESTRICTED', '2022', 'ind', 'ind_y'))):
        k = pp(t, Ty[ck]); 
        if k <= 0.01: continue
        ya = y0 + i * 98 + 12 * (1 - k); card(fr, g, x0, ya, x0 + 692, ya + 86, a * k, (255, 140, 80), r=20)
        g.text(x0 + 26, ya + 43, nm, 'pl', WHITE, a * k, 'lm'); g.text(x0 + 232, ya + 30, txt, 'sm', (255, 175, 120), a * k, 'lm')
        ky = pp(t, Ty[yk]); g.text(x0 + 232, ya + 62, yr, 'plt', WHITE, a * ky, 'lm'); wheat_icon(g, x0 + 640, ya + 44, 0.8, a * k); xmark(g, x0 + 640, ya + 44, 26, a * k, RED, 5)
ev(Ty['ru'] - 0.1, Ty['now'] + 0.6, ev_cards); [reg_click(Ty[k]) for k in ('ru', 'ru_y', 'ind', 'ind_y')]
# ---------------- Year 50: share or fight
T_SF = TT('y50_bo2', 'share or fight'); T_SQ = TT('y50_bo2', 'that same question'); T_SF1 = END('y50_bo2') + 0.5
ZB = (960, 864, 1882, 1037)
def ev_sf(fr, g, t, a):
    x0, y0, x1, y1 = ZB; ks = pp(t, T_SF); kf = pp(t, T_SF + 0.55); ky = pp(t, T_SQ)
    if ky > 0.01: card(fr, g, x0 + 250, y0 - 52, x0 + 670, y0 - 6, a * ky, CYAN, r=23); g.text(x0 + 460, y0 - 29, 'THE SAME QUESTION', 'lbl', WHITE, a * ky, 'mm')
    if ks > 0.01:
        yy = y0 + 20 + 14 * (1 - ks); card(fr, g, x0 + 20, yy, x0 + 400, yy + 120, a * ks, GREEN, r=30, dark=0.55)
        g.text(x0 + 210, yy + 60, 'SHARE', 'plb', GREEN, a * ks, 'mm')
    if kf > 0.01:
        yy = y0 + 20 + 14 * (1 - kf); card(fr, g, x0 + 520, yy, x0 + 900, yy + 120, a * kf, RED, r=30, dark=0.55)
        g.text(x0 + 710, yy + 60, 'FIGHT', 'plb', RED, a * kf, 'mm')
    if ks > 0.01: g.text(x0 + 460, y0 + 80, 'OR', 'plt', WHITE, a * kf, 'mm')
ev(T_SF - 0.3, T_SF1, ev_sf); reg_click(T_SF); reg_click(T_SF + 0.55); reg_click(T_SQ)
# ---------------- Year 1000+: ice-age map
Tm = {k: TT('y1000_bo2', p) for k, p in dict(ice='in the last ice age', uk='britain was connected', dry='by dry land', asia='asia was connected', ber='bering strait', walk='maybe our descendants').items()}
MAPC = (1655, 258); MAPR = 150
POLY_NA = [(-168, 66), (-162, 70), (-156, 71.5), (-141, 70), (-128, 70), (-115, 68), (-100, 68), (-95, 72), (-85, 70), (-82, 65), (-92, 58), (-95, 53), (-82, 52), (-79, 56), (-77, 62), (-70, 60), (-64, 60), (-60, 55), (-56, 52), (-60, 47), (-66, 44), (-70, 42), (-74, 39), (-76, 35), (-81, 31), (-80, 26), (-83, 29), (-90, 30), (-97, 28), (-97, 22), (-92, 18), (-88, 21), (-87, 16), (-83, 10), (-92, 15), (-100, 17), (-106, 23), (-110, 28), (-115, 31), (-118, 34), (-122, 37), (-124, 42), (-124, 48), (-130, 54), (-138, 59), (-148, 60), (-155, 57), (-163, 55), (-165, 60)]
POLY_GR = [(-72, 78), (-60, 82), (-35, 83), (-20, 81), (-20, 72), (-30, 68), (-43, 60), (-50, 62), (-55, 67), (-60, 70)]
POLY_EA = [(-9, 43), (-2, 47), (-4, 48), (2, 51), (5, 53), (9, 55), (8, 57), (11, 59), (7, 62), (15, 68), (20, 70), (30, 71), (41, 67), (44, 68), (55, 69), (68, 69), (72, 73), (80, 73), (95, 76), (105, 77), (113, 74), (125, 73), (140, 72), (160, 70), (170, 69), (180, 67), (170, 64), (163, 60), (155, 59), (143, 59), (139, 54), (135, 43), (129, 35), (122, 31), (120, 23), (120, 20), (60, 20), (20, 20), (-10, 20), (-17, 28), (-10, 36)]
POLY_UK = [(-5, 50), (-3, 54), (-6, 56), (-5, 58.5), (-2, 57.5), (0, 53), (1.5, 52.5), (1, 51), (-3, 51)]
def polar(lon, lat):
    lat = max(lat, 45.0); r = (90 - lat) / 45.0 * MAPR; a_ = math.radians(lon); return MAPC[0] + r * math.sin(a_), MAPC[1] - r * math.cos(a_)
def ev_map(fr, g, t, a):
    x0, y0, x1, y1 = 1420, 30, 1890, 540; card(fr, g, x0, y0, x1, y1, a, ICE)
    g.circ(MAPC, MAPR + 8, (22, 60, 120), a); g.circ(MAPC, MAPR + 8, ICE, a, 3)
    for rr in (0.5,): g.circ(MAPC, MAPR * rr, (60, 110, 170), a * 0.5, 1)
    for poly, col in ((POLY_EA, (232, 208, 156)), (POLY_NA, (232, 208, 156)), (POLY_GR, (232, 240, 250)), (POLY_UK, (232, 208, 156))):
        pts = [polar(lo, la) for lo, la in poly]
        g.poly(pts, col, a, True); g.poly(pts, (150, 120, 70), a * 0.9, False, 2)
    g.text(MAPC[0] - 104, MAPC[1] + 6, 'AMERICA', 'sm', WHITE, a, 'mm', True); g.text(MAPC[0] + 104, MAPC[1] + 6, 'ASIA', 'sm', WHITE, a, 'mm', True); g.text(MAPC[0] + 6, MAPC[1] - 124, 'EUROPE', 'sm', WHITE, a, 'mm', True)
    uk = polar(-2, 53); eu = polar(5, 51)
    k1 = pp(t, Tm['uk'])
    if k1 > 0.01:
        pul = 0.6 + 0.4 * math.sin(t * 7); mx = (uk[0] + eu[0]) / 2; my = (uk[1] + eu[1]) / 2
        g.circ((mx, my), 16, AMBER, a * k1 * pul, 4); g.line(uk, eu, AMBER, a * k1, 6)
        chip_y = y0 + 22; card(fr, g, x0 + 20, chip_y, x0 + 300, chip_y + 44, a * k1, AMBER, r=22); g.text(x0 + 160, chip_y + 22, 'BRITAIN \u2194 EUROPE', 'lbl', WHITE, a * k1, 'mm')
        g.line((x0 + 160, chip_y + 44), (mx, my - 16), AMBER, a * k1 * 0.8, 3)
    k2 = pp(t, Tm['asia'])
    if k2 > 0.01:
        bA = polar(-168, 66); bB = polar(172, 66); mid = ((bA[0] + bB[0]) / 2, (bA[1] + bB[1]) / 2 + 4)
        pul = 0.6 + 0.4 * math.sin(t * 7); g.circ(mid, 16, AMBER, a * k2 * pul, 4); g.line(bA, bB, AMBER, a * k2, 6)
        chip_y = y1 - 118; card(fr, g, x0 + 20, chip_y, x1 - 20, chip_y + 44, a * k2, AMBER, r=22); g.text((x0 + x1) / 2, chip_y + 22, 'ASIA \u2194 NORTH AMERICA', 'lbl', WHITE, a * k2, 'mm')
        g.line(((x0 + x1) / 2, chip_y), (mid[0], mid[1] + 16), AMBER, a * k2 * 0.8, 3)
        g.text((x0 + x1) / 2, y1 - 40, 'BERING LAND BRIDGE', 'sm', ICE, a * pp(t, Tm['ber']), 'mm')
    g.text((x0 + x1) / 2, y1 - 24, 'LAST ICE AGE: SEA LEVEL \u2193', 'sm', ICE, a * (1.0 - k2), 'mm')
ev(Tm['ice'] - 0.4, Tm['walk'] - 0.2, ev_map); reg_click(Tm['ice'] - 0.4); reg_click(Tm['uk']); reg_click(Tm['asia'])
# ---------------- How could it happen
Th = {k: TT('hc_prof1', p) for k, p in dict(dusty='think of a dusty', vol='a huge volcano', ast='or a giant', blocks='the dust blocks', sci='scientists say', war='nuclear war', nw='they call it', fall='but the dust falls', back='the sun comes back').items()}
Th['p1'] = place['hc_prof1']['g0']; Th['p1e'] = END('hc_prof1') + 0.3
KEYS_SUN = [(Th['p1'], 5.0), (Th['dusty'], 4.4), (Th['vol'], 3.2), (Th['ast'], 2.0), (Th['blocks'], 1.2), (Th['war'], 0.9), (Th['fall'], 1.0), (Th['back'], 5.0)]
def sun_level(t):
    ks = KEYS_SUN
    if t <= ks[0][0]: return ks[0][1]
    for (ta, va), (tb, vb) in zip(ks, ks[1:]):
        if ta <= t < tb: return va + (vb - va) * ease_io((t - ta) / max(0.1, min(1.4, tb - ta)))
    return ks[-1][1]
def meter_card(fr, g, box, a, t, label, icon_fn=None, tcol=GOLD):
    x0, y0, x1, y1 = box; card(fr, g, x0, y0, x1, y1, a, tcol); lv = sun_level(t)
    sun_icon(g, x0 + 62, y0 + 78, 24 - 6 * (1 - lv / 5), a, tcol if lv > 2 else (255, 130, 70))
    g.text(x0 + 120, y0 + 36, label, 'pls', WHITE, a, 'lm')
    bw = (x1 - x0 - 150) / 5
    for i in range(5):
        f = clamp(lv - i); xx = x0 + 120 + i * bw; g.rrect(xx, y0 + 62, xx + bw - 8, y0 + 100, 8, WHITE, a * 0.2)
        if f > 0: g.rrect(xx, y0 + 62, xx + (bw - 8) * f, y0 + 100, 8, tcol if lv > 2 else (255, 130, 70), a)
    g.text(x0 + 120, y0 + 124, 'SUNLIGHT REACHING EARTH', 'sm', ICE, a, 'lm')
    return lv
ZN5 = (640, 866, 1250, 1046)
def ev_dust(fr, g, t, a):
    sid = shot_of(t)
    if sid == 'X1': box = (1267, 324, 1882, 520); lab = 'VOLCANO: ASH IN THE SKY'
    elif sid == 'X2': box = (58, 54, 700, 250); lab = 'ASTEROID: DUST IN THE SKY'
    else:
        box = ZN5
        lab = 'DUST BLOCKS THE SUN' if t < Th['war'] else ('NUCLEAR WAR → SMOKE' if t < Th['nw'] else 'NUCLEAR WINTER')
        if t >= Th['fall']: lab = 'THE DUST FALLS…'
    lv = meter_card(fr, g, box, a, t, lab)
    if t >= Th['back']: g.text((box[0] + box[2]) / 2, box[1] - 26, 'THE SUN COMES BACK', 'pl', GOLD, a * pp(t, Th['back']), 'mm')
ev(Th['p1'] + 1.1, Th['p1e'], ev_dust); reg_click(Th['p1'] + 1.1); reg_click(Th['vol']); reg_click(Th['ast']); reg_click(Th['war']); reg_click(Th['nw']); reg_click(Th['back'])
T_K1 = place['hc_bo1']['g0'] + 4.0; T_K1e = END('hc_bo1') + 0.3; ZK1 = (1020, 700, 1882, 960)
def ev_k1(fr, g, t, a):
    x0, y0, x1, y1 = ZK1; card(fr, g, x0, y0, x1, y1, a, CYAN); sun_icon(g, x0 + 100, y0 + 120, 34, a, GOLD)
    for dx, dy, r in ((-20, 10, 36), (20, 0, 44), (62, 14, 34)): g.circ((x0 + 120 + dx, y0 + 130 + dy), r, (95, 105, 125), a)
    g.text(x0 + 240, y0 + 90, 'WHAT COULD', 'pl', WHITE, a, 'lm'); g.text(x0 + 240, y0 + 132, 'BLOCK THE SUN?', 'pl', GOLD, a, 'lm'); g.text(x1 - 50, y1 - 50, '?', 'plx', GOLD, a * (0.6 + 0.4 * math.sin(t * 5)), 'mm')
ev(T_K1, T_K1e, ev_k1); reg_click(T_K1)
Ti = {k: TT('hc_prof3', p) for k, p in dict(diff='thats different', path='tiny slow changes', years='tens of thousands', dim='a dimmer sun', fact='in fact the sun').items()}
Ti['p3'] = place['hc_prof3']['g0']; Ti['p3e'] = END('hc_prof3') + 0.3
ZK3 = (58, 54, 691, 432); ZX3 = (998, 32, 1882, 324)
def ev_orbit(fr, g, t, a):
    sid = shot_of(t)
    if sid == 'K3':
        x0, y0, x1, y1 = ZK3; card(fr, g, x0, y0, x1, y1, a, CYAN); g.text(x0 + 30, y0 + 38, 'ICE AGES', 'pl', WHITE, a, 'lm')
        wob = 0.5 + 0.5 * math.sin((t - Ti['path']) * 1.1) if t >= Ti['path'] else 0.0; cx, cy = x0 + 190, y0 + 170
        g.arc((cx, cy), (130, 80 - 36 * wob), 0, 360, ICE, a * 0.8, 4); ang = t * 1.2; g.circ((cx + 130 * math.cos(ang), cy + (80 - 36 * wob) * math.sin(ang)), 11, (70, 150, 240), a); sun_icon(g, cx, cy, 15, a, GOLD)
        g.text(x0 + 30, y0 + 300, 'TINY, SLOW CHANGES', 'pls', CYAN, a * pp(t, Ti['path']), 'lm')
        pr = clamp((t - Ti['years']) / 2.2); g.rrect(x0 + 30, y0 + 336, x1 - 30, y0 + 354, 9, WHITE, a * 0.2); g.rrect(x0 + 30, y0 + 336, x0 + 30 + (x1 - x0 - 60) * pr, y0 + 354, 9, CYAN, a)
        g.text(x0 + 30, y0 + 388, '10,000s OF YEARS', 'sm', ICE, a * pp(t, Ti['years']), 'lm')
    else:
        x0, y0, x1, y1 = ZX3; card(fr, g, x0, y0, x1, y1, a, GOLD); sun_icon(g, x0 + 90, y0 + 150, 38, a, GOLD)
        k = pp(t, Ti['dim']); g.text(x0 + 200, y0 + 70, 'A DIMMER SUN?', 'pl', WHITE, a * k, 'lm'); g.text(x0 + 200, y0 + 112, 'LEAST LIKELY', 'pls', (255, 150, 100), a * k, 'lm')
        k2 = pp(t, Ti['fact']); g.arrow((x0 + 520, y0 + 245), (x0 + 520, y0 + 180 - 6 * math.sin(t * 5)), GOLD, a * k2, 8, 24); g.text(x0 + 200, y0 + 210, 'IN FACT: SLOWLY', 'pl', GOLD, a * k2, 'lm'); g.text(x0 + 200, y0 + 250, 'GETTING BRIGHTER', 'pl', GOLD, a * k2, 'lm')
ev(Ti['p3'] + 0.3, Ti['p3e'], ev_orbit); reg_click(Ti['p3'] + 0.3); reg_click(Ti['dim']); reg_click(Ti['fact'])

DRAW = {'shirts': draw_shirts, 'gauge': draw_gauge, 'loop': draw_loop, 'tilt': draw_tilt, 'snow_body': draw_snow_body, 'co': draw_co,
        'fridge': draw_fridge, 'fridge2': draw_fridge2, 'tambora': draw_tambora, 'keep_food': draw_keep_food, 'geo': draw_geo,
        'lamps': draw_lamps, 'ground': draw_ground, 'coldair': draw_coldair, 'icechart': draw_icechart, 'sealevel': draw_sealevel,
        'dust': draw_dust, 'orbit': draw_orbit}
# ---------------------------------------------------------------- SFX placement
def thump(f=62, dur=0.4, g_=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    fr_ = f * np.exp(-tt * 6) + 34
    return (np.sin(2 * np.pi * np.cumsum(fr_) / SR) * np.exp(-tt / 0.11) * g_).astype(np.float32)
def heartbeat():
    out = np.zeros(int(1.0 * SR), np.float32); a_ = thump(62, 0.4, 1.0); b_ = thump(52, 0.4, 0.75)
    out[:len(a_)] += a_; i = int(0.32 * SR); out[i:i + len(b_)] += b_
    return out
def stinger():
    n = int(1.4 * SR); tt = np.arange(n) / SR
    low = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-tt * 9) + 45) / SR) * np.exp(-tt / 0.28)
    ping = (np.sin(2 * np.pi * 1320 * tt) * 0.5 + np.sin(2 * np.pi * 1980 * tt) * 0.25) * np.exp(-tt / 0.16)
    click = np.random.RandomState(8).randn(n) * np.exp(-tt / 0.006) * 0.35
    return (low * 0.9 + ping * 0.45 + click).astype(np.float32)
def ui_click():
    n = int(0.09 * SR); tt = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 1900 * tt) * np.exp(-tt / 0.012)
    nz = np.random.RandomState(3).randn(n) * np.exp(-tt / 0.004) * 0.5
    return ((tone * 0.7 + nz) * 0.6).astype(np.float32)
def honk(dur=0.38, f=392.0, vol=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    s1 = np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + np.sin(2 * np.pi * f * tt) * 0.5
    s2 = np.sign(np.sin(2 * np.pi * f * 1.26 * tt)) * 0.5 + np.sin(2 * np.pi * f * 1.26 * tt) * 0.5
    x = (s1 + s2) * 0.5; k = 60; x = np.convolve(x, np.ones(k) / k, mode='same') * 1.6
    env_ = np.minimum(1, tt / 0.02) * np.minimum(1, (dur - tt) / 0.04)
    return (x * env_ * 0.55 * vol).astype(np.float32)
def alert():
    out = np.zeros(int(0.7 * SR), np.float32)
    for i, f in enumerate((880, 660)):
        n = int(0.16 * SR); tt = np.arange(n) / SR; b = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.07) * 0.6
        j = int(i * 0.2 * SR); out[j:j + n] += b
    return out
def crackle(dur, seed=21):
    n = int(dur * SR); rng = np.random.RandomState(seed); out = np.zeros(n, np.float32)
    for _ in range(int(dur * 26)):
        i = rng.randint(0, max(1, n - 2000)); ln = rng.randint(120, 900); tt = np.arange(ln) / SR
        pop = rng.randn(ln) * np.exp(-tt / rng.uniform(0.002, 0.012)) * rng.uniform(0.15, 0.7); out[i:i + ln] += pop.astype(np.float32)
    k = 8; out = out - np.convolve(out, np.ones(k) / k, mode='same') * 0.6
    envf = np.minimum(1, np.arange(n) / (0.4 * SR)) * np.minimum(1, (n - np.arange(n)) / (0.6 * SR))
    return (out * envf).astype(np.float32)
def wind(dur=3.4, seed=11):
    n = int(dur * SR); rng = np.random.RandomState(seed); x = rng.randn(n).astype(np.float32)
    k = 220; y = np.convolve(x, np.ones(k) / k, mode='same'); y = np.convolve(y, np.ones(k) / k, mode='same')
    tt = np.arange(n) / SR; env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2 * (0.75 + 0.25 * np.sin(2 * np.pi * 0.7 * tt))
    y = y * env; y /= (np.abs(y).max() + 1e-9)
    return (y * 0.5).astype(np.float32)

sfx = np.zeros(int(TOTAL * SR) + SR * 3, dtype=np.float32)
def put(snd, tt, g_=1.0):
    i = int(max(0, tt) * SR); sfx[i:i + len(snd)] += snd[:len(sfx) - i] * g_
put(heartbeat(), t_y5_hook - 0.05, 0.9); put(heartbeat(), t_y5_hook + 0.95, 0.7)
for st, s in SEC_T:
    key = s[0]
    if key == 'd1': put(blip(), st + 0.65, 0.8)
    elif key == 'd3':
        put(glitch_snd(), st + 0.4, 0.5)
        for j in range(3): put(tick(), st + 0.95 + j * 0.4, 0.8)
    elif key == 'y5': put(heartbeat(), st + 0.5, 0.9); put(heartbeat(), st + 1.45, 0.7)
    else: put(blip(), st + 0.65, 0.5)
put(hit(1.0), [s for s in SHOTS_T if s[0] == 'S3c'][0][1] - 0.04, 0.55)
put(heartbeat(), T_THATS5 - 1.1, 0.8)
put(stinger(), T('y1000_bo2', 'new land appears') - 0.02, 0.9)
put(alert(), place['w1_bo2']['g0'] - 0.05, 0.7)   # 'second trap' (user request)
put(crackle(2.0), T('w1_prof2', 'carbon monoxide') - 0.6, 0.45)   # wood fire while carbon monoxide is explained
for tt_ in CLICKS: put(ui_click(), tt_, 0.75)   # sudden pop on the new-land scene (user request)               # heartbeat as the silence begins
put(wind(), T('d1_bo1', 'quiet streets') - 0.3, 0.22)   # quiet-street wind (user request)

mix = np.zeros_like(sfx)
for k in ORDER:
    p = place[k]; i = int(p['g0'] * SR); mix[i:i + len(p['seg'])] += p['seg']
mix += sfx * 0.9
mix = mix[:int(TOTAL * SR)]
fo = int(1.0 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
peak = np.abs(mix).max(); mix = mix / peak * 0.89
RAW_AUDIO = os.environ.get('MIX_OUT', 'mix_full.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', RAW_AUDIO], input=mix.astype(np.float32).tobytes(), check=True)

# ---------------------------------------------------------------- images / camera
from collections import OrderedDict
_IMG = OrderedDict()
FALLBACK = {'T1': 'A2', 'K1': 'D13', 'K2': 'G2', 'K3': 'F2', 'K4': 'E1', 'K5': 'B14', 'O1': 'Z2', 'M3a': 'Y1', 'M3b': 'N1', 'M25': 'A4', 'NP': 'A2'}
def img(sid):
    sid = sid.split('#')[0]
    if not os.path.exists(SHOTS + sid + '.jpg'): sid = FALLBACK[sid]
    if sid not in _IMG:
        a = cv2.cvtColor(cv2.imread(SHOTS + sid + '.jpg'), cv2.COLOR_BGR2RGB)
        _IMG[sid] = cv2.resize(a, (2304, 1296), interpolation=cv2.INTER_AREA)
        while len(_IMG) > 8: _IMG.popitem(last=False)
    return _IMG[sid]
def shot_frame(sid, mv, u):
    z0, z1, cx0, cx1, cy0, cy1 = MOVES[mv]
    e = ease_io(u) if mv in ('in', 'out', 'fast') else clamp(u)
    z = z0 + (z1 - z0) * e; cx = cx0 + (cx1 - cx0) * e; cy = cy0 + (cy1 - cy0) * e
    src = img(sid); ch, cw = 1296 / z, 2304 / z; maxx, maxy = (2304 - cw) / 2, (1296 - ch) / 2
    x0 = 1152 - cw / 2 + cx * maxx; y0 = 648 - ch / 2 + cy * maxy
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------------------------------------------------------------- frame rendering
CX0, CY0, CX1, CY1 = 40, 290, 1150, 914
PXN, PYN, PWN = 1190, 310, 690
PHN = int(710 * PWN / 840)
XF = 0.16
_yy, _xx = np.mgrid[0:H, 0:W]
VIGN = (np.clip(np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
def frame_at(t):
    cur = None
    for i, (sid, t0, mv, t1) in enumerate(SHOTS_T):
        if t0 <= t < t1: cur = i; break
    if cur is None: cur = len(SHOTS_T) - 1
    sid, t0, mv, t1 = SHOTS_T[cur]
    fr = shot_frame(sid, mv, (t - t0) / max(0.01, t1 - t0))
    if cur > 0 and t - t0 < XF:
        psid, p0, pmv, p1 = SHOTS_T[cur - 1]
        pf = shot_frame(psid, pmv, (t - p0) / max(0.01, p1 - p0)); a = (t - t0) / XF
        fr = cv2.addWeighted(pf, 1 - a, fr, a, 0)
    return fr, sid
def glitch_apply(fr, k): return glitch_fx(fr, k)
T_Y5_END = END('y5_bo2')
def render_frame(t):
    fr, sid = frame_at(t)
    if sid == 'H8': fr = glitch_fx(fr, t - t_y5_hook)
    if 0 <= t - (t_y5_sec + 0.5) < 0.45: fr = glitch_fx(fr, t - (t_y5_sec + 0.5))
    if 0 <= t - T_THATS5 < 0.45: fr = glitch_fx(fr, t - T_THATS5)
    if t > TOTAL - 1.0: fr = (fr.astype(np.float32) * max(0, (TOTAL - t) / 1.0)).astype(np.uint8)
    if t_y5_sec <= t < T_Y5_END + 0.5:   # peak: red pulsing vignette
        pul = 0.55 + 0.45 * math.sin(t * 3.2)
        fr = np.clip(fr.astype(np.float32) * (1 - 0.40 * VIGN) + VIGN * np.array([90, 0, 0], np.float32) * 0.55 * pul, 0, 255).astype(np.uint8)
    fr = np.ascontiguousarray(fr)
    g = Gfx(); act = None
    for kind, p0, p1 in PANELS:
        if p0 - 0.05 <= t < p1 + 0.5:
            a = panel_alpha(t, p0, p1)
            if a > 0.01: act = (kind, p0, p1, a)
    if act:
        kind, p0, p1, a = act; e = ease_io(a)
        small = cv2.resize(fr, (480, 270), interpolation=cv2.INTER_AREA)
        bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
        bg = (bg.astype(np.float32) * 0.30 + np.array([6, 12, 26], np.float32) * 0.70).astype(np.uint8)
        base = cv2.addWeighted(fr, 1 - e, bg, e, 0)
        x0 = int(CX0 * e); y0 = int(CY0 * e); x1 = int(W + (CX1 - W) * e); y1 = int(H + (CY1 - H) * e)
        cw, ch = x1 - x0, y1 - y0
        card = cv2.resize(fr, (cw, ch), interpolation=cv2.INTER_AREA); m = rr_mask(cw, ch, max(2, int(24 * e)))
        reg = base[y0:y1, x0:x1].astype(np.float32)
        base[y0:y1, x0:x1] = (card.astype(np.float32) * m + reg * (1 - m)).astype(np.uint8); fr = base
        g.rrect(x0, y0, x1, y1, max(2, int(24 * e)), CYAN, e * 0.85, 2)
        g.rrect(PXN, PYN, PXN + PWN, PYN + PHN, 30, CYAN, e * 0.6, 2)
        g2 = Gfx(); DRAW[kind](fr, g2, t, p0, p1, a)
        lay2 = np.ascontiguousarray(g2.finish()[PY0:PY1, PX0:PX1]); sp = cv2.resize(lay2, (PWN, PHN), interpolation=cv2.INTER_AREA)
        reg = fr[PYN:PYN + PHN, PXN:PXN + PWN]; fr[PYN:PYN + PHN, PXN:PXN + PWN] = composite(np.ascontiguousarray(reg), sp)
    for kind, p0, p1 in OVERLAYS:
        if p0 <= t < p1:
            a = ease_out((t - p0) / 0.4) * (1 - ease_out((t - (p1 - 0.3)) / 0.3)); OV[kind](fr, g, t, a)
    for t0_, t1_, fn_ in EV:
        if fn_ is not None and t0_ <= t < t1_: fn_(fr, g, t, vis(t, t0_, t1_))
    draw_prof_intro(fr, g, t); draw_thought(fr, g, t)
    draw_hud(fr, g, t); section_title(g, t)
    return composite(fr, g.finish())

def render_range(args):
    i0, i1, path = args
    cv2.setNumThreads(1)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', path]
    pr_ = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(i0, i1):
        pr_.stdin.write(np.asarray(render_frame(n / FPS)).tobytes())
        if n % 600 == 0: print('frame', n, flush=True)
    pr_.stdin.close(); pr_.wait(); return path

if __name__ == '__main__':
    print('TOTAL', round(TOTAL, 1), 's  shots', len(SHOTS_T), ' panels', len(PANELS), ' missing phrases:', MISSING)
    if os.environ.get('CHAPTERS'):
        for t_, s_ in SEC_T: print('CH', s_[1], round(t_ + 0.55, 1))
        print('CH HOW COULD IT HAPPEN', round(place['hc_bo1']['g0'], 1)); print('CH OUTRO', round(place['outro_bo']['g0'], 1)); print('CH TOTAL', round(TOTAL, 1)); sys.exit(0)
    if os.environ.get('LISTEV'):
        for t0_, t1_, f_ in sorted(EV, key=lambda e: e[0]): print('EV', f_.__name__ if f_ else None, round(t0_, 1), round(t1_, 1))
        print('EV prof_intro', round(T_PROF_INTRO, 1), 'thought', round(T_TH0, 1), round(T_TH1, 1), 'HUD_OFF', [round(x, 1) for x in HUD_OFF])
        sys.exit(0)
    if os.environ.get('DRY'):
        for s in SHOTS_T: print(s[0], round(s[1], 1), round(s[3], 1), s[2])
        for p in PANELS: print('panel', p[0], round(p[1], 1), round(p[2], 1))
        sys.exit(0)
    ONLY = os.environ.get('ONLY_T')
    if ONLY:
        for tt in [float(x) for x in ONLY.split(',')]:
            cv2.imwrite(f'still_{tt:.1f}.png', cv2.cvtColor(render_frame(tt), cv2.COLOR_RGB2BGR)); print('still', tt)
        sys.exit(0)
    import multiprocessing as mp
    NF = int(TOTAL * FPS); NW = 4; step = (NF + NW - 1) // NW
    jobs = [(i * step, min(NF, (i + 1) * step), f'seg_{i}.mp4') for i in range(NW)]
    with mp.get_context('fork').Pool(NW) as pool: segs = pool.map(render_range, jobs)
    open('segs.txt', 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', 'segs.txt', '-i', RAW_AUDIO, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
    print('done', OUT, round(TOTAL, 1))
