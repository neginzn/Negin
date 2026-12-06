"""Her flat style, right-aligned bottom-right. Usage: python thumb_flat_r.py BASE OUT L1 L2 [size pitch y right_x color2]"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE, OUT, L1, L2 = sys.argv[1:5]
SZ = int(sys.argv[5]) if len(sys.argv) > 5 else 132; PITCH = int(sys.argv[6]) if len(sys.argv) > 6 else 108
Y = int(sys.argv[7]) if len(sys.argv) > 7 else 440; RX = int(sys.argv[8]) if len(sys.argv) > 8 else 1250
C2 = tuple(int(v) for v in sys.argv[9].split(',')) if len(sys.argv) > 9 else (0, 238, 255)
import os
FONT = os.environ.get('FONT', '/home/user/Negin/tools/what_if/oswald700.woff'); EMB = int(os.environ.get('EMB', '3'))
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(BASE).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(1.06)).enhance(1.08)
f = ImageFont.truetype(FONT, SZ)
def put(xy, tx, fill, stroke=11):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 10), tx, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(7)); im.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(im); d.text(xy, tx, font=f, fill=(0, 0, 0), stroke_width=stroke + EMB, stroke_fill=(0, 0, 0)); d.text(xy, tx, font=f, fill=fill, stroke_width=EMB, stroke_fill=fill)
for i, (tx, col) in enumerate(((L1, (255, 255, 255)), (L2, C2))):
    put((RX - f.getlength(tx) - EMB, Y + i * PITCH), tx, col)
im.save(OUT, quality=94)
