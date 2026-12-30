"""Shortens the silences between sentences in the joined film. Sound: the middle of each long silence is taken out (soft joins).
Picture: the same time is taken out evenly over a few seconds around it, so nothing jumps. Clips with original sound and the typed card stay untouched.
usage: python3 akron_tighten.py FOLDER_WITH_joined.mov+audio.wav+marks.json OUT.mp4 [HEIGHT] [CRF]"""
import json, subprocess, sys, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from akron_shots import CLIPS, CALLS
F, OUT = sys.argv[1].rstrip('/') + '/', sys.argv[2]; H = int((sys.argv + ['720'])[3]) if len(sys.argv) > 3 else 720; CRF = sys.argv[4] if len(sys.argv) > 4 else '23'; Wd = H * 16 // 9
LONG, INNER, BORDER, END = .42, .34, .50, 1.6      # silences longer than LONG are cut to INNER (sentences) or BORDER (between paragraphs)
SR = 48000; X = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', F + 'audio.wav', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-']), np.int16).reshape(-1, 2).astype(np.float32)
NF = int(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', F + 'joined.mov']).strip().strip(b','))
marks = json.load(open(F + 'marks.json')); st = [s for s, _ in marks] + [NF / 30]; keep = {k for k in [*CLIPS, *CALLS, '000b']}
prot = [(st[i], st[i + 1]) for i, (_, k) in enumerate(marks) if k in keep]
free, t = [], 0
for a, b in prot + [(NF / 30, NF / 30)]:
    if a - t > .05: free.append((t, a))
    t = b
h = SR // 100; m = X[:len(X) // h * h].mean(1).reshape(-1, h) / 32768; q = 20 * np.log10(np.sqrt((m ** 2).mean(1)) + 1e-7) < -42
d = np.diff(np.r_[0, q, 0].astype(int)); A, B = np.where(d == 1)[0] / 100, np.where(d == -1)[0] / 100; cuts = []
for a, b in zip(A, B):
    for s, e in free:
        i, j = max(a, s), min(b, e)
        if j - i <= LONG: continue
        want = END if j > NF / 30 - .3 else BORDER if min(abs(x - y) for x in st for y in (i, j, (i + j) / 2)) < .5 else INNER
        if j - i > want + .04: c = i + want * .42; cuts.append((c, c + (j - i - want), s, e))
rem = sum(y - x for x, y, *_ in cuts); print(f'{len(cuts)} silences shortened, {rem:.1f} s out, {NF / 30:.1f} -> {NF / 30 - rem:.1f} s')
# sound
f = int(.012 * SR); out = X[:int(cuts[0][0] * SR)].copy(); parts = [out]
for n, (a, b, *_) in enumerate(cuts):
    z = X[int(b * SR):int((cuts[n + 1][0] if n + 1 < len(cuts) else NF / 30) * SR)].copy(); g = np.linspace(0, 1, f)[:, None]; tail = parts[-1][-f:]; k = X[int(b * SR) - f:int(b * SR)]; parts[-1][-f:] = tail * (1 - g) + k * g; parts.append(z)
Y = np.concatenate(parts); Y.astype(np.int16).tofile(F + 'tight.pcm')
# picture: removal density per input frame, spread over +-2.5 s inside its own block
T = np.arange(NF) / 30; D = np.zeros(NF)
for a, b, s, e in cuts:
    c = (a + b) / 2; w = np.clip(1 - np.abs(T - c) / 2.5, 0, 1) * (T >= s) * (T < e); D += w / w.sum() * (b - a) * 30
R = np.r_[0, np.cumsum(D)]; pos = np.arange(NF) - R[:-1]; NO = round(len(Y) / SR * 30); K = np.zeros(NF, bool); K[np.clip(np.searchsorted(pos, np.arange(NO) - .5), 0, NF - 1)] = 1
print('fastest moment x%.2f' % (1 / (1 - D.max())), 'frames kept', K.sum(), 'wanted', NO); json.dump([[round(a, 3), round(b, 3)] for a, b, *_ in cuts], open(F + 'tight.json', 'w'))
n = 4; edge = [round(NF * i / n) for i in range(n + 1)]; fs = Wd * H * 3 // 2
def seg(i):
    a, b = edge[i], edge[i + 1]; ss = ['-ss', f'{(a - .5) / 30:.4f}'] if a else []
    r = subprocess.Popen(['ffmpeg', '-v', 'error', *ss, '-i', F + 'joined.mov', '-an', '-frames:v', str(b - a), '-fps_mode', 'passthrough', '-vf', f'scale={Wd}:{H}:flags=area', '-pix_fmt', 'yuv420p', '-threads', '2', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'yuv420p', '-s', f'{Wd}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', CRF, '-preset', 'veryfast', '-threads', '2', f'{F}tight{i}.mp4'], stdin=subprocess.PIPE); c = 0
    while len(x := r.stdout.read(fs)) == fs:
        if K[a + c]: w.stdin.write(x)
        c += 1
    w.stdin.close(); w.wait(); assert c == b - a, (i, c, b - a)
with ThreadPoolExecutor(n) as ex: list(ex.map(seg, range(n)))
open(F + 'tight.txt', 'w').write(''.join(f"file '{F}tight{i}.mp4'\n" for i in range(n)))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', F + 'tight.txt', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', F + 'tight.pcm', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT], check=True); print('done', OUT, round(os.path.getsize(OUT) / 1e6), 'MB')
