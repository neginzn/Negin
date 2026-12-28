"""Akron build 7: sentence-synced shot list, no clip used twice, purpose-built graphics (akron_gfx2).
usage: WORK=/tmp/w python akron_build7.py OUT.mp4 [036 037 ...]
Shot: (end_time, source, start[, slow[, {crop, cx, cy, eq}]]) - source 'pN' = her recording part N, 'sID' = Pexels clip, or ('g', kind, spec).
end_time is on the paragraph's voice clock (None = end of paragraph)."""
import subprocess, sys, os, json
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A = R + '/assets/stranger-files/akron/'; H = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1]; W = os.environ.get('WORK', '/tmp/ak7'); os.makedirs(W, exist_ok=True); GAP = .45
RAW = os.environ.get('RAW')  # folder with full-quality partN_raw.mov; without it the 960x540 proxies are used
GRADE = 'eq=saturation=0.82:contrast=1.06:brightness=-0.02,vignette=PI/6'
STOCK = 'eq=saturation=0.55:contrast=1.08:brightness=-0.10,vignette=PI/4.5'
IMG = {'jason': 'jason_2020_police.jpg', 'j16': 'jason_2016_sheriff.jpg', 'sarah': 'sarah_interview.jpg', 'room': 'interrogation_room.jpg', 'porch': 'sarah_porch.jpg', 'map': 'akron_map_dark.png'}
SHOTS = {
 '004': [(4.15, 'p1', 234.65, 1.2), (7.9, ('g', 'place', {}), 0), (11.2, 'p1', 26.3, 1.2), (12.9, 'p1', 57.05, 1.5), (None, ('g', 'dial', {'at': [.2, .42, .64]}), 0)],
 '005': [(4.0, 'p1', 99.1, 1, {'crop': .88, 'cx': 0, 'cy': 1}), (6.9, 'p1', 23.45, 1.25), (8.7, 'p1', 111.3, 1.5), (11.1, 'p1', 208.1), (None, 'p1', 213.5, 1.35)],
 '036': [(2.95, ('g', 'calendar', {'step': .14}), 0), (5.25, 's32538553', 7.0), (9.55, 'p7', 4.95, 1.21, {'cx': 0}), (12.15, 's5211616', 7.5), (None, 'p2', 21.5)],
 '037': [(5.10, ('g', 'call', {'end': 5.0}), 0), (8.60, 's8060389', 9.0, 1, {'crop': .72, 'cx': .1, 'cy': 1, 'eq': 'eq=saturation=0.7:contrast=1.08:brightness=-0.08,vignette=PI/6'}), (13.95, ('g', 'openline', {'amp': 120, 'name': 4.4}), 0), (18.45, 'p7', 28.6), (None, ('g', 'missing', {'txt': 1.0}), 0)],
 '038': [(3.80, ('g', 'records', {'second': .9}), 0), (6.25, 's5466769', 6.0), (8.15, 'p7', 286.3), (11.35, ('g', 'release', {'multi': 1.5}), 0), (15.05, 's9902178', 1.0), (None, 's11839713', 14.0, 1, {'eq': 'eq=saturation=0.7:gamma=1.45:contrast=1.05'})],
 '060a': [(5.55, 'p9', 166.2), (8.45, 'p9', 74.2, 1.15, {'crop': .62, 'cx': .12, 'cy': .5}), (12.45, 'p9', 84.0), (None, ('g', 'camera', {'txt': 3.2}), 0)],
 '060c': [(None, 'p9', 152.2, 1.35, {'crop': .9})],
}
# A paragraph split around a clip: part name -> (voice file, from, to). The cut sits in a silence; no word is changed.
VOICE = {'060a': ('060', 0, 18.6), '060c': ('060', 18.6, None)}
# Original-sound clips: played in name order (060a voice, 060b clip, 060c voice), with the footage's own audio and black-box captions.
# segs = (part, from, to); caps = (from, to, J = other speaker on top / D = detective at the bottom, line, line) in the part's own clock.
CLIPS = {
 '060b': dict(segs=[('p9', 181.6, 187.0), ('p9', 189.75, 205.9)], caps=[
  (182.7, 184.2, 'J', 'Turn this sh*t off.'), (184.2, 186.6, 'D', 'You want me to turn it off?'), (189.7, 191.72, 'J', 'Erase the first one.'),
  (191.35, 193.2, 'D', 'I\u2019m not erasing anything.'), (192.85, 194.2, 'J', 'You erase the first one.'), (194.2, 195.9, 'D', 'I\u2019m not erasing anything.'),
  (195.9, 196.9, 'D', 'That\u2019s evidence.'), (196.9, 198.2, 'D', 'I can\u2019t do both.'), (197.85, 198.9, 'J', 'If you erase it, I\u2019m gonna say it.'),
  (198.9, 200.85, 'J', 'If you erase the first one,'), (200.85, 203.35, 'J', 'I\u2019m going to tell you', 'what really happened.'), (204.2, 206, 'D', 'There, it\u2019s completely off.')]),
}
# The real 911 call over the phone graphic: voice range in the part, dark background footage, captions (S = Sarah, D = dispatcher).
CALLS = {
 '004b': dict(src=('p1', 82.12, 98.5), tail=.9, bg=('p1', 197.0, 1.62), caps=[
  (82.1, 84.6, 'D', 'Akron 911, what\u2019s the location', 'of your emergency?'), (84.6, 86.0, 'S', 'Oh my God...'), (86.0, 87.9, 'S', 'What is happening?'),
  (87.9, 90.1, 'D', 'What\u2019s the problem, ma\u2019am?'), (90.1, 92.95, 'S', 'My neighbor\u2019s dead on the stairs,', 'on the floor.'), (92.95, 93.6, 'S', 'Help!'),
  (93.6, 95.1, 'D', 'Ma\u2019am, is he breathing?'), (95.1, 97.1, 'S', 'No, I don\u2019t know...'), (97.1, 98.6, 'S', 'Oh my God.')]),
}
# Realistic sounds only, few and quiet: (file, at, offset in file, length, volume dB, fade out). No whoosh, no beeps, no hum. Files are licensed and never committed.
SFX = {'004': [('creak.mp3', .2, 0, 4.2, -9, 1.2), ('lowhit.mp3', 4.15, 0, 4.3, -6, 1.5), ('ring_us.wav', 14.05, 0, 1.75, -17, .05)],
       '004b': [('hangup.mp3', 16.55, .05, .7, 4, .2)],
       '005': [('siren.mp3', 0, 3, 6.5, -19, 3.0)]}
PAUSE = {'004': 1.6}  # longer silence than GAP after the paragraph
OVER = {'037': [(5.75, 8.55, 'chip', {})]}
def run(c): subprocess.run(c, check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def voice(v): f, a, b = VOICE.get(v, (v, 0, None)); f = A + f'voice/lines/{f}.mp3'; return f, a, b or dur(f)
def path(s): return (f'{RAW}/part{s[1:]}_raw.mov' if RAW else A + f'footage/part{s[1:]}.mp4') if s[0] == 'p' else A + f'stock/pexels_{s[1:]}.mp4'
sel = sys.argv[2:] or sorted([*SHOTS, *CLIPS, *CALLS]); plan, used, jobs = {}, [], []
for v in sorted(SHOTS):
    _, va, vb = voice(v); L = vb - va + PAUSE.get(v, GAP); t = 0; plan[v] = (L, [])
    for n, s in enumerate(SHOTS[v]):
        e = s[0] or L; f0, f1 = round(t * 30), round(e * 30); nf = f1 - f0; o = f'{W}/{v}_{n}'
        if isinstance(s[1], tuple): jobs.append(dict(kind=s[1][1], spec=s[1][2], dur=nf / 30, out=o, v=v))
        else:
            slow = s[3] if len(s) > 3 else 1; used.append((s[1], s[2], s[2] + nf / 30 / slow, v))
            assert s[2] + nf / 30 / slow <= dur(path(s[1])), ('clip too short', v, s)
        plan[v][1].append((s, nf, o)); t = e
for v, C in CLIPS.items():
    off, cs = 0, []
    for p, a, b in C['segs']:
        used.append((p, a, b, v)); cs += [(max(x, a) - a + off, min(y, b) - a + off, *r) for x, y, *r in C['caps'] if x < b and y > a]; off += b - a
    plan[v] = (off, []); jobs.append(dict(kind='caps', spec={'caps': cs}, dur=round(off * 30) / 30, out=f'{W}/{v}_caps', alpha=1, v=v))
def envelope(p, a, b):
    import array
    x = array.array('h', subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(b - a), '-i', path(p), '-vn', '-af', 'highpass=f=600,lowpass=f=3400', '-ac', '1', '-ar', '6000', '-f', 's16le', '-']))
    e = [max(map(abs, x[i:i + 200]), default=0) for i in range(0, len(x), 200)]; m = sorted(e)[int(len(e) * .97)] or 1
    return [round(min(1, (y / m) ** .8), 3) for y in e]
for v, C in CALLS.items():
    p, a, b = C['src']; L = b - a + C['tail']; q, qa, slow = C['bg']; used.append((q, qa, qa + L / slow, v)); plan[v] = (L, [])
    jobs.append(dict(kind='call911', spec={'env': envelope(p, a, b) if v in sel else [], 'end': b - a, 'caps': [(max(0, x - a), y - a, *r) for x, y, *r in C['caps']]}, dur=round(L * 30) / 30, out=f'{W}/{v}_call', alpha=1, v=v))
for i, a in enumerate(used):   # hard rule: no second of footage may appear twice in the film
    for b in used[i + 1:]: assert not (a[0] == b[0] and a[1] < b[2] and b[1] < a[2]), ('REPEATED FOOTAGE', a, b)
for v in OVER:
    for n, (a, b, k, sp) in enumerate(OVER[v]): jobs.append(dict(kind=k, spec=sp, dur=round((b - a) * 30) / 30, out=f'{W}/{v}_ov{n}', alpha=1, v=v))
json.dump({'images': {k: A + 'img/' + x for k, x in IMG.items()}, 'jobs': [j for j in jobs if j['v'] in sel]}, open(W + '/jobs.json', 'w'))
run(['node', H + '/akron_gfx2.js', W + '/jobs.json'])
X = ['-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30']
def shot(a):
    s, nf, o = a
    if isinstance(s[1], tuple): return run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', o + '/%04d.jpg', '-frames:v', str(nf), '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p'] + X + [o + '.mp4'])
    slow = s[3] if len(s) > 3 else 1; own = s[1][0] == 'p'
    op = s[4] if len(s) > 4 else {}; z = op.get('crop', .94 if own else 1)
    vf = f"crop=iw*{z}:ih*{z}:(iw-ow)*{op.get('cx', .5)}:(ih-oh)*{op.get('cy', .5)}," + 'scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,' + (f'setpts={slow}*PTS,' if slow != 1 else '') + 'fps=30,' + op.get('eq', 'unsharp=5:5:0.5,' + GRADE if own else STOCK)
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s[2]), '-i', path(s[1]), '-an', '-vf', vf, '-frames:v', str(nf)] + X + [o + '.mp4'])
with ThreadPoolExecutor(2) as ex: list(ex.map(shot, [a for v in sel for a in plan[v][1]]))
def sfx(v, k):  # -> extra inputs, filter that turns [a] into [am]; k = index of the first extra input
    if v not in SFX: return [], ';[a]anull[am]'
    c, f = [], ''
    for i, (name, at, off, d, db, fo) in enumerate(SFX[v]):
        c += ['-ss', str(off), '-t', str(d), '-i', A + 'sfx/' + name]
        f += f';[{k + i}:a]aresample=44100,aformat=channel_layouts=stereo,volume={db}dB,afade=t=out:st={d - fo:.2f}:d={fo},adelay={int(at * 1000)}:all=1[s{i}]'
    return c, f + ';[a]aresample=44100,aformat=channel_layouts=stereo[am0];[am0]' + ''.join(f'[s{i}]' for i in range(len(SFX[v]))) + f'amix=inputs={len(SFX[v]) + 1}:normalize=0:duration=first[am]'
def callclip(v):
    C = CALLS[v]; L = plan[v][0]; p, a, b = C['src']; q, qa, slow = C['bg']; T = f'{round(L * 30) / 30:.4f}'; xi, xf = sfx(v, 3)
    fc = f"[0:v]crop=iw*.94:ih*.94,scale=1920:1080:flags=lanczos,setpts={slow}*PTS,fps=30,eq=saturation=0.35:contrast=1.05:brightness=-0.27,vignette=PI/4[b];[b][2:v]overlay=eof_action=pass[vo];[1:a]highpass=f=320,highpass=f=320,lowpass=f=3400,bandreject=f=430:width_type=h:w=70,loudnorm=I=-17:TP=-2:LRA=9,afade=t=in:d=0.05,afade=t=out:st={b - a - .1:.2f}:d=0.1,apad[a]" + xf
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(qa), '-i', path(q), '-ss', str(a), '-t', f'{b - a:.3f}', '-i', path(p), '-framerate', '30', '-i', f'{W}/{v}_call/%04d.png'] + xi + ['-filter_complex', fc, '-map', '[vo]', '-map', '[am]', '-t', T] + X + ['-c:a', 'pcm_s16le', '-ar', '44100', '-ac', '2', f'{W}/{v}.mov'])
def soundclip(v):
    L = plan[v][0]; c = ['ffmpeg', '-v', 'error', '-y']; fc = ''; n = len(CLIPS[v]['segs'])
    for i, (p, a, b) in enumerate(CLIPS[v]['segs']):
        c += ['-ss', str(a), '-t', f'{b - a:.3f}', '-i', path(p)]
        fc += f'[{i}:v]scale=1920:1080:flags=lanczos,fps=30,setsar=1,unsharp=5:5:0.5,{GRADE}[v{i}];[{i}:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=in:d=0.04,afade=t=out:st={b - a - .06:.3f}:d=0.06[a{i}];'
    fc += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a];[v][{n}:v]overlay=eof_action=pass[vo];[a]loudnorm=I=-17:TP=-2:LRA=9,afade=t=out:st={L - .3:.3f}:d=0.3[ao]'
    run(c + ['-framerate', '30', '-i', f'{W}/{v}_caps/%04d.png', '-filter_complex', fc, '-map', '[vo]', '-map', '[ao]', '-t', f'{round(L * 30) / 30:.4f}'] + X + ['-c:a', 'pcm_s16le', '-ar', '44100', '-ac', '2', f'{W}/{v}.mov'])
def para(v):
    if v in CLIPS: return soundclip(v)
    if v in CALLS: return callclip(v)
    L, ss = plan[v]; vf_, va, vb = voice(v); open(f'{W}/{v}.txt', 'w').write(''.join(f"file '{o}.mp4'\n" for _, _, o in ss)); c = ['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{W}/{v}.txt', '-i', vf_]; fc = '[0:v]null[v0]'; k = 0
    for n, (a, b, _, _) in enumerate(OVER.get(v, [])): c += ['-itsoffset', str(a), '-framerate', '30', '-i', f'{W}/{v}_ov{n}/%04d.png']; fc += f';[v{k}][{n + 2}:v]overlay=eof_action=pass[v{k + 1}]'; k += 1
    xi, xf = sfx(v, 2 + len(OVER.get(v, []))); c += xi
    run(c + ['-filter_complex', fc + f';[1:a]atrim={va}:{vb},asetpts=PTS-STARTPTS,apad[a]' + xf, '-map', f'[v{k}]', '-map', '[am]', '-t', f'{round(L * 30) / 30:.4f}'] + X + ['-c:a', 'pcm_s16le', '-ar', '44100', '-ac', '2', f'{W}/{v}.mov'])
with ThreadPoolExecutor(2) as ex: list(ex.map(para, sel))
open(W + '/all.txt', 'w').write(''.join(f"file '{W}/{v}.mov'\n" for v in sel))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/all.txt', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', OUT])
print('ok', dur(OUT), 'clips', len(used), 'all different')
