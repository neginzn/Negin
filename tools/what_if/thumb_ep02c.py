"""EP02 thumbnails v3: short curiosity hooks that do NOT repeat the title, bold text on colour boxes, big contrast.
Usage: python thumb_ep02c.py FONT OUT_DIR"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FONT, OUT = sys.argv[1], sys.argv[2]
S_ = '/home/user/Negin/assets/what-if/'
f = lambda s: ImageFont.truetype(FONT, s)
def load(p, c=1.1, col=1.12):
    return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(p).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(c)).enhance(col)
def glow_text(im, xy, tx, size, fill, anchor='la', box=None, pad=(22, 6), stroke=7, rot=0):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox(xy, tx, font=f(size), anchor=anchor, stroke_width=stroke)
    if box:
        d.rounded_rectangle((bb[0]-pad[0], bb[1]-pad[1]+8, bb[2]+pad[0], bb[3]+pad[1]-4), 14, fill=box)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((xy[0]+4, xy[1]+9), tx, font=f(size), fill=(0, 0, 0, 230), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(6)); im.paste(sh, (0, 0), sh); im.paste(lay, (0, 0), lay)
    ImageDraw.Draw(im).text(xy, tx, font=f(size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(5, 5, 12))
def band(im, y0, y1, a=0.55, col=(0, 0, 0)):
    ar = np.asarray(im).astype(np.float32); y = np.arange(720)[:, None, None]
    m = np.clip(1 - np.abs((y - (y0+y1)/2)) / ((y1-y0)/2), 0, 1) ** 0.6 * a
    return Image.fromarray((ar*(1-m) + np.array(col, np.float32)*m).clip(0, 255).astype(np.uint8))
RED = (235, 30, 40); YEL = (255, 214, 20); WH = (255, 255, 255); GRN = (40, 220, 90); BLK = (10, 10, 14)
# ---- H1  split world: YEAR 1 (green tick) vs YEAR 7 (red X)
G = load(S_ + 'thumbs/ep02/base_G_split_world.png')
glow_text(G, (40, 46), 'YEAR 1', 150, WH, box=(20, 150, 70, 235))
glow_text(G, (1240, 46), 'YEAR 7', 150, WH, 'ra', box=(215, 20, 30, 240))
dr = ImageDraw.Draw(G)
# big tick (left) and X (right) near the labels
dr.line([(66, 250), (110, 296), (190, 206)], fill=GRN, width=22, joint='curve'); 
dr.line([(1090, 212), (1170, 292)], fill=RED, width=22); dr.line([(1170, 212), (1090, 292)], fill=RED, width=22)
G.save(OUT + '/H1_YEAR1_VS_YEAR7.jpg', quality=93)
# ---- H2  broken Core: NOBODY CAN FIX IT
V = load(S_ + 'shots/ep02/V9.jpg', 1.12, 1.15)
glow_text(V, (30, 28), 'NOBODY', 165, WH, box=(215, 20, 30, 240)); glow_text(V, (30, 190), 'CAN FIX IT', 138, YEL, box=(0, 0, 0, 215))
V.save(OUT + '/H2_NOBODY_CAN_FIX_IT.jpg', quality=93)
# ---- H3  Bo + Core: YOU'D VOTE FOR IT  (hook line from the video)
F = load(S_ + 'thumbs/ep02/base_F_earth_network.png')
glow_text(F, (1250, 452), "YOU'D VOTE", 150, WH, 'ra', box=(0, 0, 0, 200)); glow_text(F, (1250, 580), 'FOR IT?', 170, YEL, 'ra', box=(215, 20, 30, 235))
F.save(OUT + '/H3_YOUD_VOTE_FOR_IT.jpg', quality=93)
# ---- H4  broken Core, question
V2 = load(S_ + 'shots/ep02/V9.jpg', 1.12, 1.15)
glow_text(V2, (30, 28), 'PERFECT', 150, WH, box=(20, 150, 70, 235)); glow_text(V2, (30, 176), 'UNTIL YEAR 7', 112, WH, box=(215, 20, 30, 240))
V2.save(OUT + '/H4_PERFECT_UNTIL_YEAR_7.jpg', quality=93)
