"""Split Negin's grouped ElevenLabs files (True_crime_<nums>.mp3) into per-paragraph clips.
usage: python split_akron_voice.py VOICELIST.md RAWDIR OUTDIR"""
import re, sys, os, subprocess, difflib, glob
from faster_whisper import WhisperModel
vl, raw, out = sys.argv[1:4]
lines = {}
for l in open(vl, encoding='utf8'):
    m = re.match(r'(\d{3}) \| (.+)', l)
    if m: lines[int(m.group(1))] = m.group(2)
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
def nums(name):
    s = re.sub(r'^[0-9a-f]{8}-True_crime_', '', name)[:-4]
    if '_and_' in s: return [int(x) for x in s.replace('_and_', ' ').split()]
    s = s.replace('_', '')
    return [int(s[i:i+2]) if len(s) % 2 == 0 and len(s) in (4,) else int(s[i:i+2]) for i in range(0, len(s), 2)] if len(s) == 4 else [int(s[i:i+2]) for i in range(0, len(s), 2)] if len(s)==6 else [int(s)]
model = WhisperModel('small.en', compute_type='int8')
for f in sorted(glob.glob(raw + '/*.mp3')):
    name = os.path.basename(f); ns = nums(name)
    if len(ns) == 1 and ns[0] > 99: ns = [int(str(ns[0])[i:i+2]) for i in range(0, len(str(ns[0])), 2)]
    a, b = min(ns), max(ns); ns = list(range(a, b + 1))
    segs, _ = model.transcribe(f, word_timestamps=True, language='en')
    ws = [(norm(w.word), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
    ref = []; idx = []
    for n in ns:
        for w in lines[n].split():
            if norm(w): ref.append(norm(w)); idx.append(n)
    sm = difflib.SequenceMatcher(None, ref, [w[0] for w in ws], autojunk=False)
    st = {}; en = {}
    for i, j, k in sm.get_matching_blocks():
        for t in range(k):
            n = idx[i + t]; en[n] = ws[j + t][2]; st.setdefault(n, ws[j + t][1])
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
    for k, n in enumerate(ns):
        s0 = 0 if k == 0 else (en[ns[k-1]] + st[n]) / 2
        e0 = dur if k == len(ns) - 1 else (en[n] + st[ns[k+1]]) / 2
        o = f'{out}/{n:03d}.mp3'
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f, '-ss', f'{max(s0-0.02,0):.3f}', '-to', f'{min(e0+0.02,dur):.3f}', '-c:a', 'libmp3lame', '-q:a', '2', o], check=True)
        words = len(lines[n].split()); d = e0 - s0
        print(n, round(d, 2), words, round(d / words, 2), '  <<CHECK' if not 0.25 < d / words < 0.65 else '')
