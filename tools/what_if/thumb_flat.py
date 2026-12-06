"""Her reference style: huge flat Anton letters, white + cyan, thick black outline, soft shadow, no tilt, no 3D.
Usage: python thumb_flat.py BASE OUT.jpg [LINE1 LINE2 x y size pitch]"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
BASE, OUT = sys.argv[1], sys.argv[2]
L1 = sys.argv[3] if len(sys.argv) > 3 else 'TOTAL'; L2 = sys.argv[4] if len(sys.argv) > 4 else 'CONTROL'
X = int(sys.argv[5]) if len(sys.argv) > 5 else 40; Y = int(sys.argv[6]) if len(sys.argv) > 6 else 10
SZ = int(sys.argv[7]) if len(sys.argv) > 7 else 118; PITCH = int(sys.argv[8]) if len(sys.argv) > 8 else 104
C2 = tuple(int(v) for v in (sys.argv[9].split(',') if len(sys.argv) > 9 else (0, 238, 255)))
FONT = '/home/user/Negin/tools/what_if/anton.woff'
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(BASE).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(1.06)).enhance(1.08)
def put(im, xy, tx, size, fill, stroke=11):
    f = ImageFont.truetype(FONT, size)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 5, xy[1] + 10), tx, font=f, fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(7)); im.paste(sh, (0, 0), sh)
    ImageDraw.Draw(im).text(xy, tx, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
put(im, (X, Y), L1, SZ, (255, 255, 255)); put(im, (X, Y + PITCH), L2, SZ, C2)
im.save(OUT, quality=94)
