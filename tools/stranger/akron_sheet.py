"""python akron_sheet.py OUTDIR : first / middle / last frame of every footage shot with its crop, before any rendering."""
import sys, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from akron_shots import SHOTS, VOICE
A = H + '/../../assets/stranger-files/akron/'; O = sys.argv[1]; os.makedirs(O, exist_ok=True); F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 17)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
J = []
for v in sorted(SHOTS):
    f, a, b = VOICE.get(v, (v, 0, None)); L = 3 if not f else (b or dur(A + f'voice/lines/{f}.mp3')) - a; t = 0
    for s in SHOTS[v]:
        e = s[0] or L
        if not isinstance(s[1], tuple):
            d = (e - t) / (s[3] if len(s) > 3 else 1); J.append([(v, s, x) for x in (s[2] + .05, s[2] + d / 2, s[2] + d - .05)])
        t = e
def fr(q):
    v, s, x = q; own = s[1][0] == 'p'; op = s[4] if len(s) > 4 else {}; z = op.get('crop', .94 if own else 1); p = A + (f'footage/part{s[1][1:]}.mp4' if own else f'stock/pexels_{s[1][1:]}.mp4')
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{x:.2f}', '-i', p, '-frames:v', '1', '-vf', f"crop=iw*{z}:ih*{z}:(iw-ow)*{op.get('cx', .5)}:(ih-oh)*{op.get('cy', .5)},scale=208:117:force_original_aspect_ratio=increase,crop=208:117", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (208, 117), b) if len(b) == 73008 else Image.new('RGB', (208, 117), 'red'); ImageDraw.Draw(im).text((2, 0), f'{v} {s[1]} {x:.1f}', fill='yellow', font=F, stroke_width=2, stroke_fill='black'); return im
with ThreadPoolExecutor(4) as ex: L = list(ex.map(fr, [q for j in J for q in j]))
n = 9; per = n * 21
for k in range(0, len(L), per):
    P = L[k:k + per]; o = Image.new('RGB', (208 * n, 117 * -(-len(P) // n)))
    for i, m in enumerate(P): o.paste(m, (i % n * 208, i // n * 117))
    o.save(f'{O}/s{k // per}.jpg', quality=85)
print(len(J), 'shots')
