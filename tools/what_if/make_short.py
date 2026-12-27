"""Vertical Short from a 16:9 episode file: blurred fill + centred picture + 2-line headline (Bebas Neue, flat, outline) + brand tag.
usage: python make_short.py SRC.mp4 START END "LINE1" "LINE2" OUT.mp4 [line2_color r,g,b]"""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, t0, t1, l1, l2, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
c2 = tuple(int(v) for v in sys.argv[7].split(',')) if len(sys.argv) > 7 else (0, 238, 255)
FONT = '/home/user/Negin/tools/what_if/bebas.woff'
W, H = 1080, 1920
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
def put(txt, y, size, fill, stroke=11, emb=3):
    f = ImageFont.truetype(FONT, size); d = ImageDraw.Draw(ov); x = (W - f.getlength(txt)) / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 5, y + 10), txt, font=f, fill=(0, 0, 0, 210), stroke_width=stroke + emb, stroke_fill=(0, 0, 0, 210))
    sh = sh.filter(ImageFilter.GaussianBlur(7)); ov.alpha_composite(sh)
    d = ImageDraw.Draw(ov); d.text((x, y), txt, font=f, fill=(0, 0, 0), stroke_width=stroke + emb, stroke_fill=(0, 0, 0)); d.text((x, y), txt, font=f, fill=fill, stroke_width=emb, stroke_fill=fill)
sz = 150
while ImageFont.truetype(FONT, sz).getlength(max(l1, l2, key=len)) > 960: sz -= 6
put(l1, 250, sz, (255, 255, 255)); put(l2, 250 + int(sz * 0.98), sz, c2)
put('WHAT IF WITH BO', 1500, 62, (255, 255, 255), stroke=7, emb=2)
png = out.rsplit('.', 1)[0] + '_overlay.png'; ov.save(png)
dur = t1 - t0
fc = ("[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,gblur=sigma=45,eq=brightness=-0.18:saturation=1.1[bg];"
      "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[v0];[v0][1:v]overlay=0:0,format=yuv420p[v]")
cmd = ['ffmpeg', '-y', '-v', 'error', '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', src, '-loop', '1', '-t', f'{dur:.3f}', '-i', png,
       '-filter_complex', fc, '-map', '[v]', '-map', '0:a', '-af', f'afade=t=in:d=0.05,afade=t=out:st={dur-0.3:.2f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=9',
       '-r', '30', '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out]
subprocess.run(cmd, check=True); print('ok', out)
