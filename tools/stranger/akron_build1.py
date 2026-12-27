"""Akron rough cut 1: hook -> typed card -> Sarah clip -> voice 001-004 over clean footage.
usage: python akron_build1.py OUT.mp4   (needs /tmp/akf/clean/partN.mp4, voice lines, hook/sarah clips)"""
import subprocess, sys, os, numpy as np, wave
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; W = '/tmp/akf/b1'; os.makedirs(W, exist_ok=True)
A = '/home/user/Negin/assets/stranger-files/akron/'
V = A + 'voice/lines/'
CL = '/tmp/akf/clean/part%d.mp4'
FONT = '/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf'
def run(cmd): subprocess.run(cmd, check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
GRADE = 'eq=saturation=0.82:contrast=1.06:brightness=-0.03,vignette=PI/5'
ENC = ['-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2']
parts = []
def norm(src, out, extra_vf=''):
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', 'scale=1920:1080,fps=30,format=yuv420p' + extra_vf] + ENC + [out])
# 1 hook, 3 sarah (original sound)
norm(A + 'hook_kick.mp4', W + '/s1.mp4')
# Sarah clip rebuilt from the clean part: hide the YouTuber's 2-frame chromatic transition (source 23.60-23.80) by holding the last good frame
fc = ('[0:v]split=3[a][b][c];[a]trim=0:1.70,setpts=PTS-STARTPTS[v0];'
      '[b]trim=1.60:1.634,setpts=PTS-STARTPTS,loop=loop=6:size=1:start=0[v1];'
      '[c]trim=1.933:7.46,setpts=PTS-STARTPTS[v2];[v0][v1][v2]concat=n=3:v=1:a=0,fps=30,format=yuv420p[v]')
run(['ffmpeg', '-v', 'error', '-y', '-ss', '21.9', '-t', '7.46', '-i', CL % 1, '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', 'afade=t=in:d=0.03,afade=t=out:st=7.38:d=0.08'] + ENC + [W + '/s3.mp4'])
# 2 typed card
TXT = 'A month and a half before...'
fps = 30; total = 3.4; n = int(total * fps); SR = 44100
audio = np.zeros(int(total * SR), np.float32); rng = np.random.default_rng(3)
font = ImageFont.truetype(FONT, 92)
t0, per = 0.45, 0.075
frames = []
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', W + '/s2v.mp4'], stdin=subprocess.PIPE)
for f in range(n):
    t = f / fps; k = max(0, min(len(TXT), int((t - t0) / per) + 1)) if t >= t0 else 0
    im = Image.new('RGB', (1920, 1080), (0, 0, 0)); d = ImageDraw.Draw(im)
    s = TXT[:k]; bw = d.textlength(TXT, font=font); x = (1920 - bw) / 2
    d.text((x, 480), s, font=font, fill=(235, 235, 235))
    cx = x + d.textlength(s, font=font) + 4
    if int(t * 2) % 2 == 0 or k < len(TXT): d.rectangle([cx, 490, cx + 42, 590], fill=(235, 235, 235))
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()
for i, ch in enumerate(TXT):
    if ch == ' ': continue
    ts = int((t0 + i * per) * SR); L = int(0.03 * SR)
    if ts + L >= len(audio): break
    env = np.exp(-np.linspace(0, 9, L)); click = (rng.standard_normal(L) * 0.55 + np.sin(2 * np.pi * 180 * np.arange(L) / SR) * 0.6) * env
    audio[ts:ts + L] += click.astype(np.float32) * 0.5
with wave.open(W + '/s2a.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/s2v.mp4', '-i', W + '/s2a.wav', '-shortest'] + ENC + [W + '/s2.mp4'])
# voice sections: (voice id, [(part, start, dur), ...], lower_third)
SECT = [
 ('001', [(1, 29.4, 2.0), (1, 104, 8.0), (1, 38, 6.0), (1, 44, 4.0)], None),
 ('002', [(3, 118, 10.5)], None),
 ('003', [(7, 154, 23.2)], None),
 ('004', [(1, 0, 14.4)], 'AKRON, OHIO  |  APRIL 8, 2020'),
]
GAP = 0.45
for vid, cuts, lt in SECT:
    vd = dur(V + vid + '.mp3') + GAP
    segs = []; got = 0
    for j, (p, s, d) in enumerate(cuts):
        if j == len(cuts) - 1: d = vd - got
        o = f'{W}/c_{vid}_{j}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-t', f'{d:.3f}', '-i', CL % p, '-an', '-vf', 'scale=1920:1080,fps=30,' + GRADE + ',format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', o])
        segs.append(o); got += d
    lst = f'{W}/l_{vid}.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in segs))
    vv = f'{W}/v_{vid}.mp4'
    vf = 'null'
    if lt:
        vf = f"drawtext=fontfile={FONT}:text='{lt}':fontcolor=white:fontsize=44:x=90:y=h-130:box=1:boxcolor=black@0.55:boxborderw=18:enable='between(t,0.6,{vd-1.0:.2f})':alpha='if(lt(t,1.0),(t-0.6)/0.4,1)'"
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', V + vid + '.mp3', '-vf', vf, '-af', 'apad', '-t', f'{vd:.3f}'] + ENC + [f'{W}/s_{vid}.mp4'])
final = [W + '/s1.mp4', W + '/s2.mp4', W + '/s3.mp4'] + [f'{W}/s_{v}.mp4' for v, _, _ in SECT]
lst = W + '/final.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in final))
run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11'] + ENC + [OUT])
print('ok', dur(OUT))
