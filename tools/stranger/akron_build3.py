"""Akron rough cut 3 - paragraphs 1-13. EN version in the style of her Persian reference.
Rules: footage under narration is muted + clean (no baked subtitles/graphics, no red caption-bar edge, no gore, no family photos);
subtitles ONLY on original-sound clips; motion graphics are our own (typed dossier card, counter).
usage: WORK=/tmp/x CLEAN=/dir/with/partN_clean.mp4 python akron_build3.py OUT.mp4"""
import subprocess, sys, os, textwrap, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; W = os.environ.get('WORK', '/tmp/akf/b3'); os.makedirs(W, exist_ok=True)
A = '/home/user/Negin/assets/stranger-files/akron/'
V = A + 'voice/lines/'
CL = os.environ.get('CLEAN', '/tmp/akf') + '/part%d_clean.mp4'
F_MONO = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
F_JB = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'
F_INTER = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_SANS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def run(cmd): subprocess.run(cmd, check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
GRADE = 'eq=saturation=0.82:contrast=1.06:brightness=-0.03,vignette=PI/5'
CROP = 'crop=1805:1015:57:0,scale=1920:1080:flags=lanczos'   # drops the bottom 6%: the YouTuber's red caption-bar edge
ENC = ['-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2']
SR = 44100; GAP = 0.45

def cap(text, t0, t1, y='h-270'):
    t = '\n'.join(textwrap.wrap(text, 30)).replace("'", '\u2019').replace(':', '\\:')
    return (f"drawtext=fontfile={F_SANS}:text='{t}':fontcolor=white:fontsize=66:line_spacing=8:x=(w-text_w)/2:y={y}:box=1:boxcolor=black:boxborderw=26:enable='between(t,{t0},{t1})'")
def tag(text, t0, t1):  # name tag: bottom-left corner, thin red rule, never on faces
    return (f"drawbox=x=90:y=h-150:w=6:h=70:color=0xD0021B:t=fill:enable='between(t,{t0},{t1})',"
            f"drawtext=fontfile={F_INTER}:text='{text}':fontcolor=white:fontsize=46:x=116:y=h-148:box=1:boxcolor=black@0.72:boxborderw=14:enable='between(t,{t0},{t1})'")

def wavout(path, a):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
def click(rng, L=0.03, f=180, g=0.5):
    n = int(L * SR); env = np.exp(-np.linspace(0, 9, n))
    return ((rng.standard_normal(n) * 0.55 + np.sin(2 * np.pi * f * np.arange(n) / SR) * 0.6) * env * g).astype(np.float32)
def thump(g=0.8):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (60 - 30 * t) * t) * np.exp(-t * 7) * g).astype(np.float32)

def frames_to_mp4(gen, total, out):
    n = int(total * 30)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(gen(f / 30.0).tobytes())
    p.stdin.close(); p.wait()
def bg(t, seed=1):
    im = Image.new('RGB', (1920, 1080), (7, 7, 9))
    return im

def card_dossier(lines, total, out):
    """typed case-file card. lines: [(text, style)] style h=big white, m=mono grey, r=mono red"""
    rng = np.random.default_rng(5); per = 0.06; t = 0.5; sched = []
    for tx, st in lines:
        sched.append((t, tx, st)); t += len(tx) * per + 0.35
    fonts = {'h': ImageFont.truetype(F_INTER, 128), 'm': ImageFont.truetype(F_JB, 66), 'r': ImageFont.truetype(F_JB, 60)}
    cols = {'h': (240, 240, 240), 'm': (170, 170, 175), 'r': (208, 2, 27)}
    ys = {}; y = 300
    for i, (tx, st) in enumerate(lines):
        ys[i] = y; y += 185 if st == 'h' else 104
    def gen(tt):
        im = bg(tt); d = ImageDraw.Draw(im)
        d.rectangle([220, 250, 226, ys[len(lines) - 1] + 90], fill=(208, 2, 27))
        cur = None
        for i, (t0, tx, st) in enumerate(sched):
            k = max(0, min(len(tx), int((tt - t0) / per) + 1)) if tt >= t0 else 0
            if k: d.text((270, ys[i]), tx[:k], font=fonts[st], fill=cols[st]); cur = (i, k)
        if cur and int(tt * 2) % 2 == 0:
            i, k = cur; st = lines[i][1]; x = 270 + d.textlength(lines[i][0][:k], font=fonts[st])
            d.rectangle([x + 6, ys[i] + 6, x + 6 + (30 if st != 'h' else 40), ys[i] + (60 if st != 'h' else 100)], fill=cols[st])
        return np.asarray(im)
    frames_to_mp4(gen, total, out)
    a = np.zeros(int(total * SR), np.float32)
    for t0, tx, st in sched:
        for j, ch in enumerate(tx):
            if ch == ' ': continue
            ts = int((t0 + j * per) * SR); c = click(rng)
            if ts + len(c) < len(a): a[ts:ts + len(c)] += c * 0.5
    return a

def card_counter(n, label, sub, total, out):
    rng = np.random.default_rng(9); big = ImageFont.truetype(F_INTER, 520); lf = ImageFont.truetype(F_JB, 58); sf = ImageFont.truetype(F_SANS, 46)
    t_start, t_end = 0.7, 3.0; per = 0.05; lab_t = 3.2
    def val(tt):
        if tt < t_start: return 0
        x = min(1, (tt - t_start) / (t_end - t_start)); return int(round(n * (1 - (1 - x) ** 2)))
    def gen(tt):
        im = bg(tt); d = ImageDraw.Draw(im); v = val(tt)
        s = str(v); w = d.textlength(s, font=big)
        d.text(((1920 - w) / 2, 150), s, font=big, fill=(240, 240, 240))
        k = max(0, min(len(label), int((tt - lab_t) / per) + 1)) if tt >= lab_t else 0
        lw = d.textlength(label, font=lf)
        d.text(((1920 - lw) / 2, 760), label[:k], font=lf, fill=(208, 2, 27))
        if tt >= lab_t + len(label) * per + 0.4:
            sw = d.textlength(sub, font=sf); d.text(((1920 - sw) / 2, 850), sub, font=sf, fill=(170, 170, 175))
        return np.asarray(im)
    frames_to_mp4(gen, total, out)
    a = np.zeros(int(total * SR), np.float32); last = 0
    for f in range(int(total * 30)):
        v = val(f / 30.0)
        if v != last:
            ts = int(f / 30 * SR); c = click(rng, 0.02, 320, 0.45)
            if ts + len(c) < len(a): a[ts:ts + len(c)] += c
            last = v
    ts = int(t_end * SR); th = thump()
    if ts + len(th) < len(a): a[ts:ts + len(th)] += th
    for j, ch in enumerate(label):
        if ch == ' ': continue
        ts = int((lab_t + j * per) * SR); c = click(rng)
        if ts + len(c) < len(a): a[ts:ts + len(c)] += c * 0.5
    return a

def card_timeline(nodes, total, out):
    rng = np.random.default_rng(11); lf = ImageFont.truetype(F_JB, 62); tf = ImageFont.truetype(F_INTER, 92); per = 0.045
    xs = [560, 1360]; y0 = 470; starts = [0.8, 0.8 + 6.0]
    def gen(tt):
        im = bg(tt); d = ImageDraw.Draw(im)
        prog = min(1.0, max(0.0, (tt - 0.3) / 1.0)); d.rectangle([260, y0, 260 + int(1400 * prog), y0 + 5], fill=(80, 80, 86))
        for (lab, txt), x, t0 in zip(nodes, xs, starts):
            if tt < t0: continue
            red = (208, 2, 27); r = 20
            d.ellipse([x - r, y0 + 2 - r, x + r, y0 + 2 + r], fill=red)
            k = max(0, min(len(lab), int((tt - t0 - 0.3) / per) + 1)); d.text((x - d.textlength(lab, font=lf) / 2, y0 - 120), lab[:k], font=lf, fill=(170, 170, 175))
            if tt > t0 + 0.3 + len(lab) * per + 0.3:
                k2 = max(0, min(len(txt), int((tt - t0 - 0.3 - len(lab) * per - 0.3) / per) + 1)); lines = textwrap.wrap(txt, 14); 
                shown = txt[:k2]; ln = textwrap.wrap(shown, 12) if shown else []
                for i, l in enumerate(ln): d.text((x - d.textlength(l, font=tf) / 2, y0 + 80 + i * 105), l, font=tf, fill=(240, 240, 240))
        return np.asarray(im)
    frames_to_mp4(gen, total, out)
    a = np.zeros(int(total * SR), np.float32)
    for (lab, txt), t0 in zip(nodes, starts):
        ts = int(t0 * SR); th = thump(0.5)
        if ts + len(th) < len(a): a[ts:ts + len(th)] += th
        for j, ch in enumerate(lab + ' ' + txt):
            if ch == ' ': continue
            ts = int((t0 + 0.3 + j * per) * SR); c = click(rng)
            if ts + len(c) < len(a): a[ts:ts + len(c)] += c * 0.35
    return a

def foot(cuts, vd, out, tmp):
    """cuts: [(part, start, dur, zoom)] -> one muted clip of length vd (last cut stretched/trimmed)"""
    segs = []; got = 0
    for j, (p, s, d, z) in enumerate(cuts):
        if j == len(cuts) - 1: d = max(0.5, vd - got)
        o = f'{tmp}_{j}.mp4'
        vf = CROP
        if z: vf += ",fps=30,scale=w='trunc(1920*min(1.07,1+0.00035*n)/2)*2':h='trunc(1080*min(1.07,1+0.00035*n)/2)*2':eval=frame,crop=1920:1080"
        vf += ',fps=30,' + GRADE + ',format=yuv420p'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', f'{d:.3f}', '-i', CL % p, '-an', '-vf', vf, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', o])
        segs.append(o); got += d
    lst = tmp + '.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', out])

def mux(video, voice, vd, bedwav, out, vf='null'):
    if bedwav:
        run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', voice, '-i', bedwav, '-filter_complex', '[1:a]apad[v];[2:a]volume=0.55[b];[v][b]amix=inputs=2:duration=first:normalize=0[a]', '-map', '0:v', '-map', '[a]', '-vf', vf, '-t', f'{vd:.3f}'] + ENC + [out])
    else:
        run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', voice, '-vf', vf, '-af', 'apad', '-t', f'{vd:.3f}'] + ENC + [out])

def norm(src, out):
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=1920:1080,fps=30,format=yuv420p'] + ENC + [out])

# ---------- opening (001-004): hook, typed card, Sarah, voice 001-004 -------------
HV = ','.join([cap('Hands, motherf***er, hands!', 1.30, 2.95), cap('Hands, motherf***er!', 3.05, 3.98)])
run(['ffmpeg', '-v', 'error', '-y', '-ss', '88.3', '-t', '4.02', '-i', CL % 8, '-vf', CROP + ',fps=30,format=yuv420p,' + HV, '-af', 'afade=t=out:st=3.94:d=0.08'] + ENC + [W + '/s1.mp4'])
fc = ('[0:v]split=3[a][b][c];[a]trim=0:1.70,setpts=PTS-STARTPTS[v0];'
      '[b]trim=1.60:1.634,setpts=PTS-STARTPTS,loop=loop=6:size=1:start=0[v1];'
      '[c]trim=1.933:7.46,setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0,fps=30,format=yuv420p,' + CROP + ',' + ','.join([
          cap('So I had to come in here. These back doors are locked.', 0.55, 3.0),
          cap('These doors are unlocked. These doors open right here.', 3.1, 5.55),
          cap('It is not normal.', 5.65, 7.1),
          tag('SARAH EVANS', 0.4, 4.5)]) + '[v]')
run(['ffmpeg', '-v', 'error', '-y', '-ss', '21.9', '-t', '7.46', '-i', CL % 1, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', 'afade=t=in:d=0.03,afade=t=out:st=7.38:d=0.08'] + ENC + [W + '/s3.mp4'])
# typed "A month and a half before..." (same as before)
TXT = 'A month and a half before...'; total = 3.4; fnt = ImageFont.truetype(F_MONO, 92); t0, per = 0.45, 0.075
def g2(tt):
    k = max(0, min(len(TXT), int((tt - t0) / per) + 1)) if tt >= t0 else 0
    im = Image.new('RGB', (1920, 1080), (0, 0, 0)); d = ImageDraw.Draw(im); s = TXT[:k]
    bw = d.textlength(TXT, font=fnt); x = (1920 - bw) / 2; d.text((x, 480), s, font=fnt, fill=(235, 235, 235))
    cx = x + d.textlength(s, font=fnt) + 4
    if int(tt * 2) % 2 == 0 or k < len(TXT): d.rectangle([cx, 490, cx + 42, 590], fill=(235, 235, 235))
    return np.asarray(im)
frames_to_mp4(g2, total, W + '/s2v.mp4')
rng = np.random.default_rng(3); a = np.zeros(int(total * SR), np.float32)
for i, ch in enumerate(TXT):
    if ch == ' ': continue
    ts = int((t0 + i * per) * SR); c = click(rng)
    if ts + len(c) < len(a): a[ts:ts + len(c)] += c * 0.5
wavout(W + '/s2a.wav', a)
run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/s2v.mp4', '-i', W + '/s2a.wav', '-shortest'] + ENC + [W + '/s2.mp4'])

# ---------- narration sections -------------
# kind 'foot': cuts [(part,start,dur,zoom)] ; kind 'dossier'/'counter' graphic. all footage muted and clean (checked frame by frame)
SECT = [
 ('001', 'foot', [(1, 99, 2.0, 0), (1, 104, 8.0, 0), (1, 119, 6.0, 0), (1, 211, 4.0, 0)], None),
 ('002', 'foot', [(2, 12, 11.0, 1)], None),
 ('003', 'foot', [(7, 96, 8.0, 0), (7, 108, 8.0, 0), (7, 132, 12.0, 0)], None),
 ('004', 'foot', [(1, 223, 5.5, 0), (2, 43, 2.0, 0), (1, 104, 8.0, 0)], 'AKRON, OHIO  |  APRIL 8, 2020'),
 ('005', 'foot', [(1, 99, 14.5, 0)], None),
 ('006', 'dossier', [('VICTIM', 'r'), ('BENNY KING', 'h'), ('AGE 69', 'm'), ('APRIL 8, 2020', 'm')], 3.0),
 ('007', 'counter', (33, 'STAB WOUNDS', '69-year-old Benny King'), None),
 ('008', 'foot', [(1, 197, 11.0, 0), (1, 208, 3.0, 0), (1, 211, 4.0, 0)], None),
 ('009', 'foot', [(1, 191, 3.5, 0), (1, 216, 2.5, 0), (1, 119, 2.8, 0), (1, 154, 1.9, 0), (1, 197, 6.0, 1), (1, 208, 7.0, 1)], None),
 ('010', 'foot', [(1, 211, 4.5, 1), (1, 216, 2.5, 0), (1, 191, 3.5, 0)], None),
 ('011', 'foot', [(2, 43, 2.5, 0), (1, 223, 5.5, 0), (1, 106, 7.0, 0)], None),
 ('012', 'foot', [(2, 14, 12.0, 1)], None),
 ('013', 'timeline', [('FIRST VISIT', 'Doors locked.'), ('SECOND VISIT', 'Both doors open.')], None),
]
for vid, kind, spec, extra in SECT:
    vd = dur(V + vid + '.mp3') + GAP; vv = f'{W}/v_{vid}.mp4'; bed = None
    if kind == 'foot':
        foot(spec, vd, vv, f'{W}/c_{vid}')
    elif kind == 'dossier':
        # footage lead-in (stairs) then typed card
        lead = extra
        foot([(1, 122, lead, 0)], lead, f'{W}/lead_{vid}.mp4', f'{W}/lc_{vid}')
        cardlen = vd - lead; card = f'{W}/card_{vid}.mp4'
        a = card_dossier(spec, cardlen, card)
        full = np.zeros(int(vd * SR), np.float32); full[int(lead * SR):int(lead * SR) + len(a)] += a[:len(full) - int(lead * SR)]
        bed = f'{W}/bed_{vid}.wav'; wavout(bed, full)
        lst = f'{W}/l_{vid}.txt'; open(lst, 'w').write(f"file '{W}/lead_{vid}.mp4'\nfile '{card}'\n")
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vv])
    elif kind == 'timeline':
        a = card_timeline(spec, vd, vv); bed = f'{W}/bed_{vid}.wav'; wavout(bed, a)
    elif kind == 'counter':
        a = card_counter(*spec, vd, vv); bed = f'{W}/bed_{vid}.wav'; wavout(bed, a)
    vf = 'null'
    if extra and kind == 'foot' and isinstance(extra, str):
        vf = f"drawtext=fontfile={F_JB}:text='{extra}':fontcolor=white:fontsize=40:x=90:y=h-130:box=1:boxcolor=black@0.6:boxborderw=16:enable='between(t,0.6,{vd-1.0:.2f})'"
    mux(vv, V + vid + '.mp3', vd, bed, f'{W}/s_{vid}.mp4', vf)
final = [W + '/s1.mp4', W + '/s2.mp4', W + '/s3.mp4'] + [f'{W}/s_{v}.mp4' for v, *_ in SECT]
lst = W + '/final.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in final))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11'] + ENC + ['-movflags', '+faststart', OUT])
print('ok', dur(OUT))
