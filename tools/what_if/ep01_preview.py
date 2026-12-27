"""What If ep01 preview: Hook + Day 1 + Day 3 with voices, camera moves, HUD, captions and SFX.
Run with the scratchpad venv (numpy, opencv-headless, pillow). Usage: python ep01_preview.py OUT.mp4
Voices are the user's ElevenLabs mp3 files; word timings come from words.json (faster-whisper).
"""
import json, re, subprocess, sys, math, os, glob, difflib, random
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

REPO = '/home/user/Negin'
SHOTS = REPO + '/assets/what-if/shots/ep01/'
VOICE = REPO + '/assets/what-if/voice/ep01/'
WORDS = json.load(open(os.environ.get('WORDS_JSON', 'words.json')))
SCRIPT = REPO + '/research/what-if/ep01-SCRIPT-FINAL.txt'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'preview.mp4'
W, H, FPS, SR = 1920, 1080, 30, 44100
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'

# ---------------------------------------------------------------- script text per voice file
lines = [(m.group(1), m.group(2).strip()) for l in open(SCRIPT) if (m := re.match(r'^(BO|PROF): (.*)', l.rstrip()))]
bo = [t for s, t in lines[:25] if s == 'BO']
pr = [t for s, t in lines[:25] if s == 'PROF']
hook = [t for s, t in lines[:7]]
d1 = lines[7:20]
d1_bo = [t for s, t in d1 if s == 'BO']       # 7 lines
d1_pr = [t for s, t in d1 if s == 'PROF']     # 6 lines
d3 = [t for s, t in lines[20:26]]
TEXT = {
    'hook_bo': ' '.join(hook),
    'd1_bo1': ' '.join(d1_bo[0:5]),
    'd1_prof1': ' '.join(d1_pr[0:3]),
    'd1_bo2': d1_bo[5],
    'd1_prof2': ' '.join(d1_pr[3:6]),
    'd1_bo3': d1_bo[6],
    'd3_bo': ' '.join(d3),
}
FILES = {  # key -> (mp3 name, speaker)
    'hook_bo': ('01_hook_BO.mp3', 'BO'), 'd1_bo1': ('02_day1_BO_a.mp3', 'BO'),
    'd1_prof1': ('03_day1_PROF_a.mp3', 'PROF'), 'd1_bo2': ('04_day1_BO_b.mp3', 'BO'),
    'd1_prof2': ('05_day1_PROF_b.mp3', 'PROF'), 'd1_bo3': ('06_day1_BO_c.mp3', 'BO'),
    'd3_bo': ('07_day3_BO.mp3', 'BO'),
}
ORDER = ['hook_bo', 'd1_bo1', 'd1_prof1', 'd1_bo2', 'd1_prof2', 'd1_bo3', 'd3_bo']
GAP_BEFORE = {'hook_bo': 0.55, 'd1_bo1': 1.25, 'd1_prof1': 0.30, 'd1_bo2': 0.28, 'd1_prof2': 0.30, 'd1_bo3': 0.30, 'd3_bo': 1.30}
TAIL = 1.0

def norm(w):
    return re.sub(r'[^a-z0-9]', '', w.lower())

# ---------------------------------------------------------------- audio
def load_wav(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

place = {}   # key -> dict(g0, ts, dur, seg, pieces)
t = 0.0
voice_len = 0
clips = {}
LONG = float(os.environ.get('SIL_LONG', 0.55))    # only silences longer than this (true silence, by sound level) are touched
KEEP = float(os.environ.get('SIL_KEEP', 0.30))    # a touched silence is shortened to this length
HOOK_LONG = float(os.environ.get('SIL_HOOK_LONG', 0.80)); HOOK_KEEP = float(os.environ.get('SIL_HOOK_KEEP', 0.55))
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
for k in ORDER:
    wav = load_wav(VOICE + FILES[k][0])
    ws = WORDS[k]
    ts = max(0.0, ws[0][1] - 0.10); te = min(len(wav) / SR, ws[-1][2] + 0.20)
    removed = []
    lg, kp = (HOOK_LONG, HOOK_KEEP) if k == 'hook_bo' else (LONG, KEEP)
    for a_, b_ in find_silences(wav, ws, ts, te):
        if b_ - a_ > lg:
            removed.append((a_ + kp / 2, b_ - kp / 2))
    pieces = []; cur = ts
    for r0, r1 in removed:
        pieces.append((cur, r0)); cur = r1
    pieces.append((cur, te))
    segs = []; new_start = 0.0; plist = []
    fd = int(0.006 * SR)
    for a_, b_ in pieces:
        p = wav[int(a_ * SR):int(b_ * SR)].copy()
        if len(p) > 2 * fd: p[:fd] *= np.linspace(0, 1, fd); p[-fd:] *= np.linspace(1, 0, fd)
        plist.append((a_, b_, new_start)); new_start += len(p) / SR; segs.append(p)
    seg = np.concatenate(segs)
    rms = np.sqrt(np.mean(seg ** 2)) + 1e-9
    seg *= 0.085 / rms
    t += GAP_BEFORE[k]
    place[k] = dict(g0=t, ts=ts, dur=len(seg) / SR, seg=seg, pieces=plist)
    t += len(seg) / SR
END_VOICE = t
TOTAL = END_VOICE + TAIL

def gtime(k, orig):
    p = place[k]
    for a_, b_, ns in p['pieces']:
        if orig <= b_ + 1e-6:
            return p['g0'] + ns + max(0.0, orig - a_)
    a_, b_, ns = p['pieces'][-1]
    return p['g0'] + ns + (b_ - a_)

def find(k, phrase, after=0):
    toks = [norm(x) for x in phrase.split()]
    ws = WORDS[k]
    wn = [norm(w[0]) for w in ws]
    for i in range(after, len(ws) - len(toks) + 1):
        if wn[i:i + len(toks)] == toks:
            return i, gtime(k, ws[i][1])
    raise SystemExit(f'anchor not found: {k} "{phrase}"')

# ---------------------------------------------------------------- shot timeline
# (id, file, phrase or None(start of file), lead, move)
SHOT_DEF = [
    ('H1', 'hook_bo', None, 0.45, 'in'), ('H2', 'hook_bo', 'but the snow', 0, 'in'),
    ('H3', 'hook_bo', 'not tomorrow', 0, 'in'), ('H4', 'hook_bo', 'not next year', 0, 'in'),
    ('H5', 'hook_bo', 'not ever', 0, 'out'), ('H6', 'hook_bo', 'if winter never', 0, 'in'),
    ('H7a', 'hook_bo', 'not the first', 0, 'in'), ('H7b', 'hook_bo', 'not even the', 0, 'fast'),
    ('H8', 'hook_bo', 'year five', 0, 'in'), ('H9', 'hook_bo', 'but first day', 0, 'panR'),
    ('D1', 'd1_bo1', None, 0.55, 'in'), ('D2', 'd1_bo1', 'snow on every', 0, 'in'),
    ('D3', 'd1_bo1', 'quiet streets', 0, 'panR'), ('D4', 'd1_bo1', 'schools closed', 0, 'in'),
    ('D5a', 'd1_bo1', 'but the heaters', 0, 'in'), ('D5b', 'd1_bo1', 'never turn off', 0, 'out'),
    ('D6', 'd1_bo1', 'power grids', 0, 'panR'), ('D7', 'd1_bo1', 'professor why does', 0, 'in'),
    ('D8a', 'd1_prof1', 'think of a', 0, 'in'), ('D8b', 'd1_prof1', 'fresh snow is', 0, 'in'),
    ('D9a', 'd1_prof1', 'so more snow', 0, 'in'), ('D9b', 'd1_prof1', 'and more cold', 0, 'in'),
    ('D10', 'd1_prof1', 'scientists call it', 0, 'in'), ('D11', 'd1_bo2', None, 0.0, 'in'),
    ('D12', 'd1_prof2', None, 0.0, 'in'), ('D13', 'd1_prof2', 'so for winter', 0, 'panL'),
    ('D14', 'd1_bo3', None, 0.0, 'in'),
    ('S1', 'd3_bo', None, 0.55, 'in'), ('S2a', 'd3_bo', 'snow plows run', 0, 'panR'),
    ('S2b', 'd3_bo', 'and airports close', 0, 'in'), ('S3a', 'd3_bo', 'and that matters', 0, 'in'),
    ('S3a2', 'd3_bo', 'the rest is', 0, 'panL'), ('S3b', 'd3_bo', 'so when the', 0, 'in'),
    ('S3c', 'd3_bo', 'not in a', 0, 'fast'),
]
SHOTS_T = []
for sid, k, ph, lead, mv in SHOT_DEF:
    if ph is None:
        t0 = place[k]['g0'] - lead
    else:
        t0 = find(k, ph)[1] - lead
    SHOTS_T.append([sid, t0, mv])
SHOTS_T[0][1] = 0.0
for i in range(len(SHOTS_T)):
    SHOTS_T[i].append(SHOTS_T[i + 1][1] if i + 1 < len(SHOTS_T) else TOTAL)
# [sid, t0, move, t1]
MOVES = {  # zoom0, zoom1, cx0, cx1, cy0, cy1  (c in -1..1 of free travel)
    'in': (1.00, 1.15, 0, 0, 0.0, 0.0), 'out': (1.16, 1.00, 0, 0, 0, 0), 'fast': (1.00, 1.24, 0, 0, 0, 0),
    'panR': (1.13, 1.13, -0.85, 0.85, 0, 0), 'panL': (1.13, 1.13, 0.85, -0.85, 0, 0),
}
IMG = {}
def img(sid):
    sid = 'S3a' if sid == 'S3a2' else sid
    if sid not in IMG:
        a = cv2.imread(SHOTS + sid + '.jpg')
        a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB)
        IMG[sid] = cv2.resize(a, (2304, 1296), interpolation=cv2.INTER_AREA)
    return IMG[sid]

def smooth(x):
    return x * x * (3 - 2 * x)

def shot_frame(sid, mv, u):
    """u in 0..1 progress of the shot"""
    z0, z1, cx0, cx1, cy0, cy1 = MOVES[mv]
    if sid == 'S3a2': mv = 'panL'; z0, z1, cx0, cx1, cy0, cy1 = MOVES['panL']
    e = smooth(min(max(u, 0), 1)) if mv in ('in', 'out', 'fast') else min(max(u, 0), 1)
    z = z0 + (z1 - z0) * e
    cx = cx0 + (cx1 - cx0) * e; cy = cy0 + (cy1 - cy0) * e
    src = img(sid)
    ch, cw = 1296 / z, 2304 / z
    maxx, maxy = (2304 - cw) / 2, (1296 - ch) / 2
    x0 = 1152 - cw / 2 + cx * maxx; y0 = 648 - ch / 2 + cy * maxy
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---------------------------------------------------------------- graphics (HUD v2 + science panels). No captions, no speaker labels.
F = {n: ImageFont.truetype(p, s) for n, p, s in [
    ('lab', FM, 18), ('hud', FB, 52), ('hudu', FB, 30), ('title', FB, 150), ('pl', FB, 30), ('pls', FB, 22),
    ('plb', FB, 64), ('plx', FB, 90), ('plm', FB, 44)]}
t_day1 = place['d1_bo1']['g0'] - 0.55
t_day3 = place['d3_bo']['g0'] - 0.55
t_y5 = [s for s in SHOTS_T if s[0] == 'H8'][0][1]
t_h9 = [s for s in SHOTS_T if s[0] == 'H9'][0][1]
CYAN = (90, 210, 255); RED = (255, 70, 60); AMBER = (255, 176, 60); WHITE = (255, 255, 255); ICE = (200, 235, 255)
CHAPTERS = ['DAY 1', 'DAY 3', 'WEEK 1', 'MONTH 1', 'MONTH 3', 'YEAR 1', 'YEAR 5', 'YEAR 10', 'YEAR 25', 'YEAR 50', 'YEAR 100', 'YEAR 1,000+']

def clamp(x, a=0.0, b=1.0): return min(max(x, a), b)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def prog(t, t0, dur): return clamp((t - t0) / dur)

def cue(k, phrase): return find(k, phrase)[1]

# panels: (kind, t0, t1)
p1 = 'd1_prof1'; p2 = 'd1_prof2'
PANELS = [
    ('shirts', cue(p1, 'think of a') - 0.1, cue(p1, 'fresh snow is') + 0.2),
    ('gauge', cue(p1, 'fresh snow is') + 0.15, cue(p1, 'so more snow') + 0.1),
    ('loop', cue(p1, 'so more snow') + 0.05, place[p1]['g0'] + place[p1]['dur'] + 0.6),
    ('tilt', place[p2]['g0'] - 0.05, cue(p2, 'so for winter') + 0.35),
]
CUES = {
    'shirts': dict(cool=cue(p1, 'it stays cooler'), black=cue(p1, 'than a black'), bounce=cue(p1, 'white bounces')),
    'gauge': dict(n80=cue(p1, 'about 80'), pct=cue(p1, 'percent of the')),
    'loop': dict(mc=cue(p1, 'means more cold'), ms=cue(p1, 'and more cold'), sci=cue(p1, 'scientists call it'), fin=cue(p1, 'winter feeding')),
    'tilt': dict(tilt=cue(p2, 'earth is tilted'), half=cue(p2, 'when your half'), deg=cue(p2, 'the tilt is'), dist=cue(p2, 'distance has nothing')),
}
PX0, PY0, PX1, PY1 = 1020, 150, 1860, 860
_mask_cache = {}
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

# ---- HUD v2
def hud_state(t):
    if t_y5 - 0.02 <= t < t_h9 - 0.05:
        on = int((t - t_y5) * 14) % 5 != 3 or (t - t_y5) > 1.0
        return ('YEAR 5', 10.5, RED, 1.0, 6, 0) if on else None
    if t >= t_day1:
        if t < t_day3: return ('DAY 1', 15.0, CYAN, ease_out((t - t_day1) / 0.55), 0, 0)
        k = t - t_day3
        return ('DAY 3', 15.0 - 0.2 * ease_io((k - 0.5) / 1.2), CYAN, 1.0, 1, max(0, 1 - k / 0.45))
    return None

def draw_hud(fr, g, t):
    st = hud_state(t)
    if not st: return
    lab, tv, col, slide, idx, gl = st
    x = int(-680 + (48 + 680) * slide); y = 40; pw, ph = 640, 178
    glass(fr, x, y, x + pw, y + ph, 1.0 * clamp(slide * 2), r=24)
    g.rrect(x, y, x + pw, y + ph, 24, col, 0.9, 2)
    g.rrect(x + 22, y + 18, x + 22 + 60, y + 24, 3, col, 1.0)
    # thermometer
    tx_, ty_ = x + 46, y + 38
    g.rrect(tx_ - 9, ty_, tx_ + 9, ty_ + 96, 9, WHITE, 0.25)
    frac = clamp((tv - 8) / 8.0)
    top = ty_ + 96 - int(88 * frac)
    g.rrect(tx_ - 5, top, tx_ + 5, ty_ + 96, 5, col, 1.0)
    g.circ((tx_, ty_ + 108), 16, WHITE, 0.25); g.circ((tx_, ty_ + 108), 12, col, 1.0)
    # texts
    g.text(x + 100, y + 30, 'TIME', 'lab', (150, 190, 215), 1.0)
    L = lab
    if gl > 0 and int((t - t_day3) * 30) % 2 == 0: L = random.choice(['D@Y 3', 'DAY 3', '0AY 3'])
    g.text(x + 100, y + 54, L, 'hud', WHITE, 1.0)
    g.text(x + 360, y + 30, 'AVG TEMP', 'lab', (150, 190, 215), 1.0)
    g.text(x + 360, y + 54, f'{tv:4.1f}', 'hud', WHITE, 1.0)
    g.text(x + 360 + 128, y + 76, '°C', 'hudu', col, 1.0)
    # timeline strip
    n = len(CHAPTERS); bx0, bx1, by = x + 100, x + pw - 30, y + 140
    g.line((bx0, by), (bx1, by), WHITE, 0.25, 4)
    xi = lambda i: bx0 + (bx1 - bx0) * i / (n - 1)
    g.line((bx0, by), (xi(idx), by), col, 1.0, 4)
    for i in range(n):
        on = i <= idx
        g.circ((xi(i), by), 7 if i == idx else 4, col if on else WHITE, 1.0 if on else 0.35)
    g.circ((xi(idx), by), 13, col, 0.35)

# ---- science panels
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

DRAW = {'shirts': draw_shirts, 'gauge': draw_gauge, 'loop': draw_loop, 'tilt': draw_tilt}

def section_title(g, t):
    for t0, txt in [(t_day1, 'DAY 1'), (t_day3, 'DAY 3')]:
        k = t - (t0 + 0.2)
        if 0 <= k < 1.7:
            a = ease_out(k / 0.35) * (1 - clamp((k - 1.3) / 0.4))
            ox = int(-80 * (1 - ease_out(k / 0.5)))
            g.text(140 + ox, 430, txt, 'title', WHITE, a, 'la', True)
            ln = int(520 * ease_out(k / 0.6))
            g.line((140, 603), (140 + ln, 603), CYAN, a, 6)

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

# ---------------------------------------------------------------- SFX (short, discrete; no noise beds)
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

sfx = np.zeros(int(TOTAL * SR) + SR * 2, dtype=np.float32)
def put(snd, t, g=1.0):
    i = int(max(0, t) * SR); sfx[i:i + len(snd)] += snd[:len(sfx) - i] * g
put(hit(), t_y5 - 0.05, 0.9); put(glitch_snd(), t_y5, 0.8)
put(blip(), t_day1 + 0.1, 0.8)
put(glitch_snd(), t_day3 + 0.1, 0.5)
for j in range(3): put(tick(), t_day3 + 0.5 + j * 0.4, 0.8)
put(hit(1.0), [s for s in SHOTS_T if s[0] == 'S3c'][0][1] - 0.04, 0.55)

# ---------------------------------------------------------------- mix audio
mix = np.zeros_like(sfx)
for k in ORDER:
    p = place[k]; i = int(p['g0'] * SR); mix[i:i + len(p['seg'])] += p['seg']
mix += sfx * 0.9
mix = mix[:int(TOTAL * SR)]
# fade out last 0.6s
fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
peak = np.abs(mix).max(); mix = mix / peak * 0.89
raw_audio = 'mix_tmp.wav'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', raw_audio], input=mix.astype(np.float32).tobytes(), check=True)

# ---------------------------------------------------------------- render
NF = int(TOTAL * FPS)
cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-i', raw_audio, '-c:v', 'libx264', '-preset', 'medium', '-crf', '22', '-pix_fmt', 'yuv420p',
       '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT]
pr_ = subprocess.Popen(cmd, stdin=subprocess.PIPE)
XF = 0.16
def frame_at(t):
    cur = None
    for i, (sid, t0, mv, t1) in enumerate(SHOTS_T):
        if t0 <= t < t1: cur = i; break
    if cur is None: cur = len(SHOTS_T) - 1
    sid, t0, mv, t1 = SHOTS_T[cur]
    fr = shot_frame(sid, mv, (t - t0) / max(0.01, t1 - t0))
    if cur > 0 and t - t0 < XF:
        psid, p0, pmv, p1 = SHOTS_T[cur - 1]
        pf = shot_frame(psid, pmv, (t - p0) / max(0.01, p1 - p0))
        a = (t - t0) / XF
        fr = cv2.addWeighted(pf, 1 - a, fr, a, 0)
    return fr, sid
ONLY = os.environ.get('ONLY_T')  # for stills: comma list of times -> png
times = [float(x) for x in ONLY.split(',')] if ONLY else None
CX0, CY0, CX1, CY1 = 40, 290, 1150, 914        # picture card (science mode)
PXN, PYN, PWN = 1190, 310, 690                   # science panel placement
PHN = int(710 * PWN / 840)

def render_frame(t):
    fr, sid = frame_at(t)
    if sid == 'H8': fr = glitch_fx(fr, t - t_y5)
    if t > TOTAL - 0.6: fr = (fr.astype(np.float32) * max(0, (TOTAL - t) / 0.6)).astype(np.uint8)
    fr = np.ascontiguousarray(fr)
    g = Gfx()
    act = None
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
        card = cv2.resize(fr, (cw, ch), interpolation=cv2.INTER_AREA)
        m = rr_mask(cw, ch, max(2, int(24 * e)))
        reg = base[y0:y1, x0:x1].astype(np.float32)
        base[y0:y1, x0:x1] = (card.astype(np.float32) * m + reg * (1 - m)).astype(np.uint8)
        fr = base
        g.rrect(x0, y0, x1, y1, max(2, int(24 * e)), CYAN, e * 0.85, 2)
        g.rrect(PXN, PYN, PXN + PWN, PYN + PHN, 30, CYAN, e * 0.6, 2)
        g2 = Gfx()
        DRAW[kind](fr, g2, t, p0, p1, a)
        lay2 = np.ascontiguousarray(g2.finish()[PY0:PY1, PX0:PX1])
        sp = cv2.resize(lay2, (PWN, PHN), interpolation=cv2.INTER_AREA)
        reg = fr[PYN:PYN + PHN, PXN:PXN + PWN]
        fr[PYN:PYN + PHN, PXN:PXN + PWN] = composite(np.ascontiguousarray(reg), sp)
    draw_hud(fr, g, t)
    section_title(g, t)
    return composite(fr, g.finish())
if times:
    for tt in times:
        cv2.imwrite(f'still_{tt:.1f}.png', cv2.cvtColor(render_frame(tt), cv2.COLOR_RGB2BGR)); print('still', tt)
    pr_.stdin.close(); pr_.kill(); sys.exit(0)
for n in range(NF):
    t = n / FPS
    pr_.stdin.write(np.asarray(render_frame(t)).tobytes())
    if n % 300 == 0: print('frame', n, '/', NF, flush=True)
pr_.stdin.close(); pr_.wait()
print('done', OUT, 'duration', round(TOTAL, 1))
for s in SHOTS_T: print(s[0], round(s[1], 2), round(s[3], 2))
