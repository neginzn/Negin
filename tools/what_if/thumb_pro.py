"""Pro-style thumbnail text: gradient fill + thick outline + 3D extrusion + glow + slight tilt (no boxes).
Usage: python thumb_pro.py OUT_DIR"""
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
OUT = sys.argv[1]
FONT = '/home/user/Negin/tools/what_if/anton.woff'
D = '/home/user/Negin/assets/what-if/thumbs/ep02/'
S = 3
def load(p, c=1.08, col=1.1):
    return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(p).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(c)).enhance(col)
def pro_text(im, xy, tx, size, top, bot, edge=(8, 12, 30), glow=(70, 160, 255), ext=(150, 20, 25), angle=-3.0, outline=9, depth=14, anchor='la'):
    W, H = im.size
    f = ImageFont.truetype(FONT, size * S)
    dm = ImageDraw.Draw(Image.new('L', (1, 1)))
    bb = dm.textbbox((0, 0), tx, font=f, anchor='la')
    pad = (outline + depth + 30) * S
    tw_, th_ = bb[2] - bb[0] + pad * 2, bb[3] - bb[1] + pad * 2
    m = Image.new('L', (tw_, th_), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), tx, font=f, fill=255, anchor='la')
    outl = m.filter(ImageFilter.MaxFilter(outline * S * 2 + 1))
    layers = Image.new('RGBA', (tw_, th_), (0, 0, 0, 0))
    # glow
    g = outl.filter(ImageFilter.GaussianBlur(14 * S)); gl = Image.new('RGBA', (tw_, th_), glow + (0,)); gl.putalpha(g.point(lambda v: int(v * 0.85))); layers = Image.alpha_composite(layers, gl)
    # 3D extrusion (offset copies of the outline, darker colour)
    for k in range(depth * S, 0, -1):
        ex = Image.new('RGBA', (tw_, th_), ext + (0,)); a = ImageChops.offset(outl, int(k * 0.55), k); ex.putalpha(a); layers = Image.alpha_composite(layers, ex)
    # outline
    ol = Image.new('RGBA', (tw_, th_), edge + (255,)); ol.putalpha(outl); layers = Image.alpha_composite(layers, ol)
    # thin light rim just inside the outline
    rim = m.filter(ImageFilter.MaxFilter(5 * S | 1)); rl = Image.new('RGBA', (tw_, th_), (255, 255, 255, 255)); rl.putalpha(rim); layers = Image.alpha_composite(layers, rl)
    # gradient fill
    grad = np.zeros((th_, tw_, 3), np.float32); t = np.clip((np.arange(th_) - pad) / max(1, bb[3] - bb[1]), 0, 1)[:, None]
    for c in range(3): grad[:, :, c] = (top[c] * (1 - t) + bot[c] * t)
    fl = Image.fromarray(grad.astype(np.uint8)).convert('RGBA'); fl.putalpha(m); layers = Image.alpha_composite(layers, fl)
    # glossy highlight on upper half
    hl = Image.new('RGBA', (tw_, th_), (255, 255, 255, 0)); hm = ImageChops.multiply(m, Image.fromarray((np.clip(1 - (np.arange(th_) - pad) / (0.5 * (bb[3] - bb[1])), 0, 1)[:, None] * np.ones((1, tw_)) * 90).astype(np.uint8))); hl.putalpha(hm); layers = Image.alpha_composite(layers, hl)
    layers = layers.rotate(angle, resample=Image.BICUBIC, expand=True)
    layers = layers.resize((layers.width // S, layers.height // S), Image.LANCZOS)
    x, y = xy
    if anchor == 'ra': x -= layers.width - pad // S
    im.paste(layers, (int(x - pad // S), int(y - pad // S)), layers)
def vignette_dark(im, strength=0.35):
    a = np.asarray(im).astype(np.float32); yy, xx = np.mgrid[0:720, 0:1280]; r = np.hypot((xx - 640) / 640, (yy - 360) / 360)
    v = 1 - strength * np.clip(r - 0.6, 0, 1) ** 1.5; return Image.fromarray((a * v[..., None]).clip(0, 255).astype(np.uint8))
WHT = (255, 255, 255); ICE = (200, 230, 255); YEL = (255, 232, 70); ORG = (255, 140, 20); RED = (255, 70, 60); DRED = (200, 20, 25)
# J1: night-space base: ONE line in the big empty sky: TOTAL (white) + CONTROL (yellow->orange)
fnt = ImageFont.truetype(FONT, 118)
J = vignette_dark(load(D + 'base_J_night_space.jpg'))
w1 = fnt.getlength('TOTAL ') ; 
pro_text(J, (48, 14), 'TOTAL', 108, WHT, ICE, glow=(80, 170, 255), ext=(20, 60, 140), angle=-1.5, depth=10)
pro_text(J, (48, 122), 'CONTROL', 108, YEL, ORG, glow=(255, 150, 40), ext=(170, 60, 10), angle=-1.5, depth=10)
J.save(OUT + '/J1_TOTAL_CONTROL_PRO.jpg', quality=94)
# J2: two lines, correct line pitch
J2 = vignette_dark(load(D + 'base_J_night_space.jpg'))
pro_text(J2, (48, 18), 'NOBODY', 100, WHT, ICE, glow=(80, 170, 255), ext=(20, 60, 140), angle=-1.5, depth=9)
pro_text(J2, (48, 124), 'CAN FIX IT', 100, (255, 120, 90), RED, glow=(255, 60, 40), ext=(110, 8, 12), angle=-1.5, depth=9)
J2.save(OUT + '/J2_NOBODY_CAN_FIX_IT_PRO.jpg', quality=94)
# J3: her earth base, text bottom-right (pro style)
K = vignette_dark(load(D + 'base_F_earth_network.png'), 0.3)
a = np.asarray(K).astype(np.float32); x = np.linspace(0, 1, 1280)[None, :, None]; g = np.clip((x - 0.62) / 0.36, 0, 1) * 0.55
K = Image.fromarray((a * (1 - g) + np.array([3, 7, 18], np.float32) * g).clip(0, 255).astype(np.uint8))
pro_text(K, (1262, 392), 'TOTAL', 150, WHT, ICE, glow=(80, 170, 255), ext=(20, 60, 140), angle=-2.0, depth=11, anchor='ra')
pro_text(K, (1262, 528), 'CONTROL', 150, YEL, ORG, glow=(255, 150, 40), ext=(170, 60, 10), angle=-2.0, depth=11, anchor='ra')
K.save(OUT + '/J3_EARTH_TOTAL_CONTROL_PRO.jpg', quality=94)
