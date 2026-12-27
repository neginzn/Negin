"""EP02 step 1: build the voice track + timeline from the per-line clips.
Output (in WORK dir): voice.wav, timeline.json (lines with global times + word times), lines_words.json (cache)
usage: python ep02_timeline.py WORKDIR
Rules (approved on EP01): only TRUE long silences are shortened (energy based), never edit her words.
"""
import json, re, subprocess, sys, os, difflib, glob
import numpy as np

REPO = '/home/user/Negin'
LINES = REPO + '/assets/what-if/voice/ep02/lines/'
VL = REPO + '/research/what-if/ep02-VOICE-LIST.md'
WORK = sys.argv[1]
SR = 44100
os.makedirs(WORK, exist_ok=True)

# ---- script text per line (from the numbered voice list)
TEXT = {}; SPK = {}
for l in open(VL, encoding='utf8'):
    m = re.match(r'(\d{3}) \| (BO|PROF) \| (.+)', l)
    if m and int(m.group(1)) not in TEXT:
        TEXT[int(m.group(1))] = m.group(3); SPK[int(m.group(1))] = m.group(2)
TEXT['62b'] = "It's not a prediction, it's a warning about badly defined goals."; SPK['62b'] = 'PROF'
TEXT[140] = "Are we using AI to make better decisions, or are we slowly letting it decide what matters?"

ORDER = [i for i in range(1, 144) if i not in (138, 139)]
SECTION_START = {1: 'hook', 8: 'deal', 22: 'hour1', 30: 'day1', 40: 'week1', 51: 'month1', 64: 'month3', 73: 'year1',
                 82: 'year7', 96: 'year10', 107: 'year25', 115: 'year100', 125: 'how', 140: 'outro'}
SEC_GAP = {8: 1.7, 22: 1.4, 30: 1.3, 40: 1.3, 51: 1.3, 64: 1.3, 73: 1.3, 82: 2.2, 96: 1.5, 107: 1.3, 115: 1.3, 125: 1.4, 140: 1.5}

def fname(i):
    return LINES + (f'062b_PROF.mp3' if i == '62b' else f'{i:03d}_{SPK[i]}.mp3')

def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

def clean(w):
    """trim head/tail, shorten only true long silences, normalise level"""
    fr = int(0.01 * SR); n = len(w) // fr
    e = np.sqrt(np.mean(w[:n * fr].reshape(n, fr) ** 2, axis=1))
    sp = np.sqrt(np.mean(w ** 2)) + 1e-9
    act = np.where(e > 0.06 * sp)[0]
    a = max(0, act[0] - 5); b = min(n, act[-1] + 8)
    seg = w[a * fr:b * fr]; e = e[a:b]
    sil = e < 0.03 * sp
    out = []; i = 0
    while i < len(e):
        j = i
        if sil[i]:
            while j < len(e) and sil[j]: j += 1
            run = j - i
            keep = run if run <= 55 else 30          # >0.55 s -> 0.30 s
            out.append(seg[i * fr:(i + keep) * fr])
        else:
            while j < len(e) and not sil[j]: j += 1
            out.append(seg[i * fr:j * fr])
        i = j
    y = np.concatenate(out)
    rms = np.sqrt(np.mean(y[np.abs(y) > 0.02] ** 2)) if (np.abs(y) > 0.02).any() else 0.1
    y = y * (0.115 / rms)
    # tiny fades
    f = int(0.012 * SR); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return np.tanh(y * 1.1) / 1.1

# ---- per-line fixes (Negin heard a 'bug' at 4:17-4:18: a quiet hiss blip + a 1 s dead pause between lines 37 and 38)
HEAD_SKIP = {'38': 0.12}      # drop the hiss blip before 'Scientists'
TAIL_CUT = {'37': 0.30}       # keep only 0.30 s after 'dark.'
cache_p0 = WORK + '/lines_words.json'
cache0 = json.load(open(cache_p0)) if os.path.exists(cache_p0) else {}
if '38' in cache0: del cache0['38']
json.dump(cache0, open(cache_p0, 'w'))
# ---- build
placed = []; t = 0.5; chunks = []
prev = None
for k, i in enumerate(ORDER):
    y = clean(load(fname(i)))
    if str(i) in TAIL_CUT and str(i) in cache0 and cache0[str(i)]:
        e_ = int((cache0[str(i)][-1][2] + TAIL_CUT[str(i)]) * SR); y = y[:e_].copy(); f_ = int(0.02 * SR); y[-f_:] *= np.linspace(1, 0, f_)
    if str(i) in HEAD_SKIP:
        y = y[int(HEAD_SKIP[str(i)] * SR):].copy(); f_ = int(0.012 * SR); y[:f_] *= np.linspace(0, 1, f_)
    if prev is not None:
        if i in SEC_GAP: gap = SEC_GAP[i]
        elif i == '62b': gap = 0.12
        else: gap = 0.30 if SPK[i] == SPK[prev] else 0.40
        chunks.append(np.zeros(int(gap * SR), np.float32)); t += gap
    else:
        chunks.append(np.zeros(int(0.5 * SR), np.float32))
    placed.append(dict(id=str(i), spk=SPK[i], g0=round(t, 3), g1=round(t + len(y) / SR, 3), text=TEXT[i],
                       section=SECTION_START.get(i)))
    chunks.append(y); t += len(y) / SR; prev = i
TAIL = 10.0
chunks.append(np.zeros(int(TAIL * SR), np.float32))
voice = np.concatenate(chunks)
total = len(voice) / SR
print('voice duration', round(total, 1), 's =', round(total / 60, 2), 'min; speech ends', round(placed[-1]['g1'], 1))

# ---- whisper words per cleaned line (local times), cache
cache_p = WORK + '/lines_words.json'
cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
from faster_whisper import WhisperModel
model = None
import wave
tmp = WORK + '/_l.wav'
for p in placed:
    if p['id'] in cache: continue
    if model is None: model = WhisperModel('small.en', compute_type='int8')
    a = int((p['g0']) * SR); b = int((p['g1']) * SR)
    seg = voice[a:b]
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(seg, -1, 1) * 32767).astype(np.int16).tobytes())
    segs, _ = model.transcribe(tmp, language='en', word_timestamps=True, vad_filter=False)
    cache[p['id']] = [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for s in segs for w in s.words]
json.dump(cache, open(cache_p, 'w'))

norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
NUMW = {'25': 'twentyfive', '20': 'twenty', '100': 'hundred', '99': 'ninetynine', '200': 'twohundred', '50': 'fifty', '1': 'one', '10': 'ten', '3': 'three', '2003': '2003', '7': 'seven'}
for p in placed:
    sw = [norm(x) for x in p['text'].split() if norm(x)]
    sw_raw = [x for x in p['text'].split() if norm(x)]
    tw = [(norm(w), s, e) for w, s, e in cache[p['id']] if norm(w)]
    sm = difflib.SequenceMatcher(None, sw, [w[0] for w in tw], autojunk=False)
    start = [None] * len(sw); end = [None] * len(sw)
    for i, j, k in sm.get_matching_blocks():
        for q in range(k): start[i + q] = tw[j + q][1]; end[i + q] = tw[j + q][2]
    # interpolate unmatched
    L = p['g1'] - p['g0']
    known = [i for i in range(len(sw)) if start[i] is not None]
    for i in range(len(sw)):
        if start[i] is None:
            lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
            if lo is None and hi is None: start[i] = L * i / len(sw); end[i] = L * (i + 1) / len(sw)
            elif lo is None: start[i] = max(0.0, start[hi] - 0.25 * (hi - i)); end[i] = start[i] + 0.2
            elif hi is None: start[i] = min(L, end[lo] + 0.05 * (i - lo)); end[i] = start[i] + 0.2
            else:
                f = (i - lo) / (hi - lo); start[i] = end[lo] + (start[hi] - end[lo]) * (f - 0.5 / (hi - lo)); end[i] = start[i] + 0.2
    p['words'] = [dict(w=sw_raw[i], s=round(p['g0'] + start[i], 3), e=round(p['g0'] + end[i], 3)) for i in range(len(sw))]

import soundfile as sf
sf.write(WORK + '/voice.wav', voice, SR)
json.dump(dict(total=total, tail=TAIL, lines=placed), open(WORK + '/timeline.json', 'w'), indent=1)
print('ok', len(placed), 'lines')
