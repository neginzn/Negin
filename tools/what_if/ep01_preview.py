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

place = {}   # key -> dict(start_global, trim_start, dur, wav)
t = 0.0
voice_len = 0
clips = {}
for k in ORDER:
    wav = load_wav(VOICE + FILES[k][0])
    ws = WORDS[k]
    ts = max(0.0, ws[0][1] - 0.10); te = min(len(wav) / SR, ws[-1][2] + 0.20)
    seg = wav[int(ts * SR):int(te * SR)].copy()
    rms = np.sqrt(np.mean(seg ** 2)) + 1e-9
    seg *= 0.085 / rms
    fade = int(0.008 * SR); seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
    t += GAP_BEFORE[k]
    place[k] = dict(g0=t, ts=ts, dur=len(seg) / SR, seg=seg)
    t += len(seg) / SR
END_VOICE = t
TOTAL = END_VOICE + TAIL

def gtime(k, orig):
    p = place[k]; return p['g0'] + (orig - p['ts'])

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

# ---------------------------------------------------------------- captions (script text aligned to whisper words)
def align_words(k):
    script = TEXT[k].split()
    sn = [norm(x) for x in script]
    ws = WORDS[k]
    wn = [norm(w[0]) for w in ws]
    # whisper splits "t -shirt" etc: merge by using sequence matching over normalized tokens
    sm = difflib.SequenceMatcher(None, sn, wn, autojunk=False)
    t_start = [None] * len(script); t_end = [None] * len(script)
    for a, b, n in sm.get_matching_blocks():
        for i in range(n):
            t_start[a + i] = ws[b + i][1]; t_end[a + i] = ws[b + i][2]
    # interpolate
    last_t = ws[0][1]
    idx = [i for i, v in enumerate(t_start) if v is not None]
    for i in range(len(script)):
        if t_start[i] is None:
            prev = max([j for j in idx if j < i], default=None); nxt = min([j for j in idx if j > i], default=None)
            tp = t_end[prev] if prev is not None else ws[0][1]
            tn = t_start[nxt] if nxt is not None else ws[-1][2]
            lo = prev if prev is not None else -1; hi = nxt if nxt is not None else len(script)
            gap = [j for j in range(lo + 1, hi)]
            f = gap.index(i) if i in gap else 0
            t_start[i] = tp + (tn - tp) * f / max(1, len(gap)); t_end[i] = tp + (tn - tp) * (f + 1) / max(1, len(gap))
    return script, t_start, t_end

CAPS = []  # (g0, g1, text, speaker)
for k in ORDER:
    sc, ts_, te_ = align_words(k)
    chunk = []; cs = None
    def flush(last_i):
        global chunk, cs
        if chunk:
            txt = ' '.join(chunk).rstrip('.,;:')
            CAPS.append([gtime(k, cs), gtime(k, te_[last_i]) + 0.06, txt, FILES[k][1]])
        chunk = []; cs = None
    for i, w in enumerate(sc):
        if cs is None: cs = ts_[i]
        chunk.append(w)
        if re.search(r'[.,;:?!]$', w) and len(chunk) >= 3 or len(chunk) >= 9:
            flush(i)
    flush(len(sc) - 1)
for i in range(len(CAPS) - 1):  # no overlaps
    CAPS[i][1] = min(CAPS[i][1], CAPS[i + 1][0] - 0.02) if CAPS[i + 1][0] > CAPS[i][0] else CAPS[i][1]

# ---------------------------------------------------------------- HUD / overlays
F = {n: ImageFont.truetype(p, s) for n, p, s in [('cap', FB, 50), ('lab', FM, 20), ('big', FM, 56), ('chip', FB, 26), ('title', FB, 150), ('sub', FM, 34)]}
t_day1 = place['d1_bo1']['g0'] - 0.55
t_day3 = place['d3_bo']['g0'] - 0.55
t_y5 = [s for s in SHOTS_T if s[0] == 'H8'][0][1]
t_h9 = [s for s in SHOTS_T if s[0] == 'H9'][0][1]
TEMPS = [(t_day1, 'DAY 1', 15.0, 15.0), (t_day3, 'DAY 3', 15.0, 14.8)]
CYAN = (90, 210, 255); RED = (255, 70, 60); AMBER = (255, 176, 60)

def ease_out(x):
    x = min(max(x, 0), 1); return 1 - (1 - x) ** 3

def hud(img_pil, t):
    d = ImageDraw.Draw(img_pil, 'RGBA')
    state = None
    if t_y5 - 0.02 <= t < t_h9 - 0.05:      # red flicker tease in the hook
        on = int((t - t_y5) * 14) % 5 != 3 or (t - t_y5) > 1.0
        if on: state = ('YEAR 5', 10.5, RED, 1.0, 0.0)
    elif t >= t_day1:
        col = CYAN
        if t < t_day3:
            lab, tv = 'DAY 1', 15.0
            slide = ease_out((t - t_day1) / 0.55)
            glitch = 0
        else:
            lab = 'DAY 3'; k = (t - t_day3)
            tv = 15.0 - 0.2 * min(1, max(0, (k - 0.5) / 1.2))
            slide = 1.0
            glitch = max(0, 1 - k / 0.45)
            if glitch > 0 and int(k * 30) % 2 == 0: lab = random.choice(['D@Y 3', 'DAY 3', '0AY 3'])
        state = (lab, tv, col, slide, glitch)
    if not state: return
    lab, tv, col, slide, glitch = state
    x = int(-620 + (48 + 620) * slide); y = 44
    pw, ph = 560, 172
    d.rounded_rectangle((x, y, x + pw, y + ph), 18, fill=(8, 14, 26, 205), outline=col + (230,), width=3)
    d.rectangle((x + 16, y + 14, x + 52, y + 18), fill=col + (255,))
    d.text((x + 24, y + 26), 'TIME', font=F['lab'], fill=(150, 190, 210, 255))
    d.text((x + 24, y + 54), lab, font=F['big'], fill=(255, 255, 255, 255))
    d.text((x + 318, y + 26), 'AVG TEMP', font=F['lab'], fill=(150, 190, 210, 255))
    d.text((x + 318, y + 54), f'{tv:4.1f}°C', font=F['big'], fill=(255, 255, 255, 255))
    frac = min(1, max(0, (tv - 8) / 8.0))
    bx0, bx1, by = x + 24, x + pw - 24, y + 138
    d.rounded_rectangle((bx0, by, bx1, by + 12), 6, fill=(255, 255, 255, 50))
    fx = bx0 + int((bx1 - bx0) * frac)
    d.rounded_rectangle((bx0, by, max(bx0 + 12, fx), by + 12), 6, fill=col + (255,))
    for i in range(1, 8): d.line((bx0 + (bx1 - bx0) * i / 8, by + 14, bx0 + (bx1 - bx0) * i / 8, by + 20), fill=(255, 255, 255, 90), width=2)

def section_title(img_pil, t):
    for t0, txt, sub in [(t_day1, 'DAY 1', 'The first day'), (t_day3, 'DAY 3', 'Three days in')]:
        k = t - (t0 + 0.2)
        if 0 <= k < 1.7:
            a = ease_out(k / 0.35) * (1 - min(1, max(0, (k - 1.3) / 0.4)))
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            ox = int(-80 * (1 - ease_out(k / 0.5)))
            d.text((140 + ox + 4, 430 + 4), txt, font=F['title'], fill=(0, 0, 0, int(160 * a)))
            d.text((140 + ox, 430), txt, font=F['title'], fill=(255, 255, 255, int(255 * a)))
            ln = int(520 * ease_out(k / 0.6))
            d.rectangle((140, 600, 140 + ln, 606), fill=CYAN + (int(255 * a),))
            img_pil.alpha_composite(lay)

def captions(img_pil, t):
    for c in CAPS:
        if c[0] <= t < c[1]:
            txt = c[2]
            lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            bb = d.textbbox((0, 0), txt, font=F['cap'])
            tw = bb[2] - bb[0]
            if tw > 1640:  # two lines
                words = txt.split(); mid = len(words) // 2
                ls = [' '.join(words[:mid]), ' '.join(words[mid:])]
            else:
                ls = [txt]
            y = H - 150 - 62 * (len(ls) - 1)
            for ln in ls:
                b2 = d.textbbox((0, 0), ln, font=F['cap']); w2 = b2[2] - b2[0]
                d.text(((W - w2) / 2, y), ln, font=F['cap'], fill=(255, 255, 255, 255), stroke_width=5, stroke_fill=(0, 0, 0, 255))
                y += 62
            img_pil.alpha_composite(lay)
            # speaker chip
            sp = c[3]; label = 'BO' if sp == 'BO' else 'PROFESSOR'; colr = (70, 140, 255) if sp == 'BO' else (60, 200, 120)
            d2 = ImageDraw.Draw(img_pil, 'RGBA')
            wch = d2.textbbox((0, 0), label, font=F['chip'])[2] + 70
            x0, y0 = 60, H - 150 - 62 * (len(ls) - 1) - 74
            d2.rounded_rectangle((x0, y0, x0 + wch, y0 + 52), 26, fill=(8, 14, 26, 215), outline=colr + (255,), width=3)
            pulse = 0.5 + 0.5 * math.sin(t * 9)
            d2.ellipse((x0 + 16, y0 + 17, x0 + 34, y0 + 35), fill=colr + (int(150 + 105 * pulse),))
            d2.text((x0 + 46, y0 + 10), label, font=F['chip'], fill=(255, 255, 255, 255))
            return

def glitch_fx(fr, k):
    """k seconds since H8 start"""
    out = fr.copy()
    if k < 0.45:
        a = 1 - k / 0.45
        s = int(26 * a)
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
for sid in ('H7a', 'H7b'): put(whoosh(0.5), [s for s in SHOTS_T if s[0] == sid][0][1] - 0.12, 0.35)
put(whoosh(0.9), t_day1 - 0.25, 0.5); put(blip(), t_day1 + 0.1, 0.8)
put(whoosh(0.9), t_day3 - 0.25, 0.5); put(glitch_snd(), t_day3 + 0.1, 0.5)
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
for n in range(NF):
    t = n / FPS
    fr, sid = frame_at(t)
    if sid == 'H8': fr = glitch_fx(fr, t - t_y5)
    if t > TOTAL - 0.6: fr = (fr.astype(np.float32) * max(0, (TOTAL - t) / 0.6)).astype(np.uint8)
    im = Image.fromarray(fr).convert('RGBA')
    section_title(im, t); hud(im, t); captions(im, t)
    pr_.stdin.write(np.asarray(im.convert('RGB')).tobytes())
    if n % 300 == 0: print('frame', n, '/', NF, flush=True)
pr_.stdin.close(); pr_.wait()
print('done', OUT, 'duration', round(TOTAL, 1))
for s in SHOTS_T: print(s[0], round(s[1], 2), round(s[3], 2))
