"""Akron rough cut 5 (SAMPLE: opening + paragraphs 001-003) - crime-doc motion graphics (akron_gfx.js) mixed with clean footage.
Per-sentence design: every sentence of the script gets footage/graphic that says the same thing. Original-sound clips only are captioned.
usage: WORK=/tmp/w CLEAN=/dir/with/partN_clean.mp4 B4=/dir/with/s1.mp4,s2.mp4 python akron_build5.py OUT.mp4 [sections...]"""
import subprocess, sys, os, json, hashlib, textwrap, numpy as np, wave
from concurrent.futures import ThreadPoolExecutor
OUT = sys.argv[1]; W = os.environ.get('WORK', '/tmp/akf/b5'); os.makedirs(W, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
A = '/home/user/Negin/assets/stranger-files/akron/'; V = A + 'voice/lines/'
CL = os.environ.get('CLEAN', '/tmp/akf') + '/part%d_clean.mp4'
B4 = os.environ.get('B4', '/tmp/akf/b4')
F_SANS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CROP = 'crop=1805:1015:57:0,scale=1920:1080:flags=lanczos'   # drops bottom 6% (YouTuber caption-bar edge)
GRADE = 'eq=saturation=0.80:contrast=1.08:brightness=-0.03,vignette=PI/5,noise=alls=7:allf=t'
ENC = ['-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2']
SR = 44100; GAP = 0.45
NODE_ENV = dict(os.environ, NODE_PATH=subprocess.check_output(['npm', 'root', '-g']).decode().strip())
def run(cmd): subprocess.run(cmd, check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------- sfx ----------
def wavout(path, a):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
def sfx(kind, rng):
    if kind == 'click':
        n = int(.03 * SR); env = np.exp(-np.linspace(0, 9, n)); return ((rng.standard_normal(n) * .55 + np.sin(2 * np.pi * 180 * np.arange(n) / SR) * .6) * env * .35).astype(np.float32)
    if kind == 'thump':
        n = int(.6 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (70 - 35 * t) * t) * np.exp(-t * 6) * .9 + rng.standard_normal(n) * np.exp(-t * 40) * .25).astype(np.float32)
    if kind == 'whoosh':
        n = int(.55 * SR); t = np.arange(n) / SR; x = rng.standard_normal(n); k = np.hanning(n)
        y = np.convolve(x, np.ones(40) / 40, 'same') * k; return (y * 1.4).astype(np.float32)
    if kind == 'tick':
        n = int(.02 * SR); env = np.exp(-np.linspace(0, 8, n)); return (np.sin(2 * np.pi * 1400 * np.arange(n) / SR) * env * .3).astype(np.float32)
    if kind == 'riser':
        n = int(2.0 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (80 + 160 * t ** 2) * t) * (t / 2) ** 2 * .35).astype(np.float32)
def sfx_track(events, total, seed=1):
    rng = np.random.default_rng(seed); a = np.zeros(int(total * SR) + SR, np.float32)
    for t, k in events:
        s = sfx(k, rng); i = int(t * SR)
        if i < len(a) - len(s): a[i:i + len(s)] += s
    p = f'{W}/sfx_{hashlib.md5(str(events).encode()).hexdigest()[:8]}.wav'; wavout(p, a[:int(total * SR)]); return p
def typed_clicks(t0, n, cps):  # one click per typed char
    return [(t0 + i / cps, 'click') for i in range(n)]

# ---------- graphics (cached PNG sequences) ----------
def gfx(kind, spec, d):
    key = hashlib.md5(json.dumps([kind, spec, d], sort_keys=True).encode()).hexdigest()[:10]; out = f'{W}/g_{kind}_{key}'
    if not os.path.isdir(out) or len(os.listdir(out)) < int(round(d * 30)):
        sp = out + '.json'; json.dump(spec, open(sp, 'w'))
        subprocess.run(['node', HERE + '/akron_gfx.js', kind, sp, str(d), out], check=True, env=NODE_ENV, stdout=subprocess.DEVNULL)
    return out

def clip(part, start, d, zoom, out):
    vf = CROP
    if zoom: vf += ",fps=30,scale=w='trunc(1920*min(1.08,1+0.0004*n)/2)*2':h='trunc(1080*min(1.08,1+0.0004*n)/2)*2':eval=frame,crop=1920:1080"
    vf += ',fps=30,' + GRADE + ',format=yuv420p'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', f'{d:.3f}', '-i', CL % part, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', out])
def card_clip(kind, spec, d, out):
    g = gfx(kind, spec, d)
    run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', g + '/%04d.png', '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', out])

def section(vid, base, overlays, events, voice=True, extra_vf='null'):
    """base: [('f',part,start,dur,zoom) | ('g',kind,spec,dur)]; overlays: [(kind,spec,start,dur)] (spec times relative to overlay start);
    events: sfx [(t,kind)] in section time."""
    vd = dur(V + vid + '.mp3') + GAP if voice else None
    tot = sum(b[3] for b in base)
    if voice and abs(tot - vd) > .06:  # stretch the last footage item so the base matches the voice
        for i in range(len(base) - 1, -1, -1):
            if base[i][0] == 'f':
                b = list(base[i]); b[3] += vd - tot; base[i] = tuple(b); break
    segs = []
    for n, b in enumerate(base):
        o = f'{W}/{vid}_b{n}.mp4'
        if b[0] == 'f': clip(b[1], b[2], b[3], b[4], o)
        else: card_clip(b[1], b[2], b[3], o)
        segs.append(o)
    lst = f'{W}/{vid}_l.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
    bv = f'{W}/{vid}_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', bv])
    cur = bv
    for k, (kind, spec, st, d) in enumerate(overlays):
        g = gfx(kind, spec, d); o = f'{W}/{vid}_o{k}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', cur, '-itsoffset', f'{st}', '-framerate', '30', '-i', g + '/%04d.png',
             '-filter_complex', '[0:v][1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-r', '30', o])
        cur = o
    total = vd
    sp = sfx_track(events, total)
    out = f'{W}/s_{vid}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', cur, '-i', V + vid + '.mp3', '-i', sp, '-filter_complex', '[1:a]apad[v];[2:a]volume=0.7[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]',
         '-map', '0:v', '-map', '[a]', '-vf', extra_vf, '-t', f'{total:.3f}'] + ENC + [out])
    return out

# ---------- opening: hook (reused), typed card (reused), Sarah clip with red callout ----------
def cap(text, t0, t1, y='h-270'):
    t = '\n'.join(textwrap.wrap(text, 30)).replace("'", '\u2019').replace(':', '\\:')
    return (f"drawtext=fontfile={F_SANS}:text='{t}':fontcolor=white:fontsize=66:line_spacing=8:x=(w-text_w)/2:y={y}:box=1:boxcolor=black:boxborderw=26:enable='between(t,{t0},{t1})'")
def sarah_clip():
    fc = ('[0:v]split=3[a][b][c];[a]trim=0:1.70,setpts=PTS-STARTPTS[v0];[b]trim=1.60:1.634,setpts=PTS-STARTPTS,loop=loop=6:size=1:start=0[v1];'
          '[c]trim=1.933:7.46,setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0,fps=30,format=yuv420p,' + CROP + ',' + ','.join([
              cap('So I had to come in here. These back doors are locked.', 0.55, 3.0),
              cap('These doors are unlocked. These doors open right here.', 3.1, 5.55),
              cap('It is not normal.', 5.65, 7.1)]) + '[v]')
    base = f'{W}/sarah_base.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '21.9', '-t', '7.46', '-i', CL % 1, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', 'afade=t=in:d=0.03,afade=t=out:st=7.38:d=0.08'] + ENC + [base])
    spec = {'t0': 1.9, 't1': 4.0, 'label': 'SARAH EVANS', 'sub': '911 CALLER', 'side': 'right',
            'keys': [[1.9, 200, 440, 480, 620], [2.7, 80, 240, 600, 820], [3.5, 40, 360, 800, 700], [4.2, 1000, 20, 920, 1060]]}
    g = gfx('callout', spec, 4.2); out = f'{W}/s3.mp4'
    sw = sfx_track([(1.95, 'whoosh'), (2.4, 'tick')] + typed_clicks(2.4, 11, 34), 7.46, 4)
    run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-framerate', '30', '-i', g + '/%04d.png', '-i', sw, '-filter_complex',
         '[0:v][1:v]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v];[2:a]volume=0.8[b];[0:a][b]amix=inputs=2:duration=first:normalize=0[a]', '-map', '[v]', '-map', '[a]'] + ENC + [out])
    return out

SELECT = sys.argv[2:] or ['001', '002', '003']
parts = [B4 + '/s1.mp4', B4 + '/s2.mp4']; parts.append(sarah_clip())

if '001' in SELECT:
    sx = 'Sarah'
    parts.append(section('001',
        [('f', 2, 42.7, 2.7, 0), ('f', 1, 112.0, 0.7, 0), ('g', 'dossier', {'rows': [['VICTIM', 'BENNY KING'], ['AGE', '69'], ['RELATION TO WITNESS', 'FRIEND OF SARAH EVANS', 62], ['FOUND', 'APRIL 8, 2020']], 'stamp': ['VICTIM', 'HOMICIDE', 2.8], 'foot': 'AKRON, OHIO  /  APRIL 2020'}, 5.5),
         ('f', 1, 122.0, 2.0, 0), ('f', 1, 191.0, 3.0, 0), ('f', 1, 211.0, 3.0, 0), ('f', 7, 96.0, 3.53, 0)],
        [('callout', {'t0': .15, 't1': 2.75, 'label': 'SARAH EVANS', 'sub': '911 CALLER', 'side': 'left', 'keys': [[0, 1235, 470, 300, 610], [2.6, 1245, 455, 300, 625]]}, 0.0, 2.9),
         ('tally', {'t0': .1, 't1': 7.4, 'n': 30, 'plus': 1}, 9.1, 7.5),
         ('notrace', {'t0': .1, 't1': 3.4}, 16.95, 3.5)],
        [(.3, 'whoosh')] + typed_clicks(.75, 11, 34) + [(3.4 + 2.8, 'thump'), (9.3, 'riser')] + [(9.5 + i * .075, 'tick') for i in range(30)] + [(17.05, 'whoosh'), (18.6, 'thump')]
        + [(3.4 + .8 + i * .9 + j / 26, 'click') for i in range(4) for j in range(8)]))
if '002' in SELECT:
    parts.append(section('002',
        [('g', 'blame', {'t1': 'NO ONE WOULD TAKE THE BLAME', 't2': '', 'stamp': ['X', '']}, 6.2), ('f', 1, 208.0, 3.0, 0), ('f', 1, 211.0, 2.0, 0)],
        [('stampov', {'t0': .3, 'text': 'UNSOLVED', 'sub': 'APRIL 2020  -  NO ARREST'}, 6.2, 4.75)],
        [(1.0 + i * .25, 'click') for i in range(4)] + [(3.0 + i * .62, 'whoosh') for i in range(4)] + [(6.5, 'thump')]))
if '003' in SELECT:
    parts.append(section('003', [('g', 'map', {}, 23.57)], [],
        [(.6, 'tick'), (2.4, 'thump'), (5.1, 'whoosh'), (8.6, 'riser'), (12.4, 'thump'), (16.9, 'whoosh')]))

lst = W + '/final.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11'] + ENC + ['-movflags', '+faststart', OUT])
print('ok', dur(OUT))
