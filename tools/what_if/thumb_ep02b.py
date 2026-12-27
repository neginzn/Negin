"""EP02 thumbnails v2 from her two Flow bases (F earth network, G split world). Usage: python thumb_ep02b.py FONT OUT_DIR"""
import sys, math
sys.argv = [sys.argv[0], 'x', sys.argv[1], sys.argv[2]]
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
exec(open('/home/user/Negin/tools/what_if/thumb_ep02.py').read().split("RED2 =")[0].split("base = Image.open")[0].replace("BASE, FONT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]", "FONT, OUT = sys.argv[2], sys.argv[3]"))
src = open('/home/user/Negin/tools/what_if/thumb_ep02.py').read()
exec(src[src.index("def arrow_layer"):src.index("RED2 =")])
D = '/home/user/Negin/assets/what-if/thumbs/ep02/'
def load(n): return ImageEnhance.Color(ImageEnhance.Contrast(Image.open(D+n).convert('RGB').resize((1280, 720), Image.LANCZOS)).enhance(1.08)).enhance(1.08)
def grad(im, x0, x1, side, strength, col=(3, 7, 18)):
    a = np.asarray(im).astype(np.float32); x = np.linspace(0, 1, 1280)[None, :, None]
    g = (np.clip((x - x0) / (x1 - x0), 0, 1) if side == 'r' else np.clip((x1 - x) / (x1 - x0), 0, 1)) ** 1.1 * strength
    return Image.fromarray((a * (1 - g) + np.array(col, np.float32) * g).clip(0, 255).astype(np.uint8))
def vgrad(im, y1, strength, col=(3, 7, 18)):
    a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, 720)[:, None, None]
    g = np.clip((y1 - y) / y1, 0, 1) ** 1.3 * strength
    return Image.fromarray((a * (1 - g) + np.array(col, np.float32) * g).clip(0, 255).astype(np.uint8))
RED2 = (232, 42, 52); WH = (255, 255, 255); GOLD = (255, 205, 80)
# F: earth + network. text bottom-right on darkened right side
F = grad(load('base_F_earth_network.png'), 0.60, 0.98, 'r', 0.82)
txt(F, (1250, 262), 'AI RULES', 150, WH); txt(F, (1250, 400), 'THE WORLD', 150, WH); txt(F, (1250, 540), 'YEAR 7 IS THE DANGER', 50, RED2)
F.save(OUT + '/F1_EARTH_AI_RULES.jpg', quality=93)
F2 = grad(load('base_F_earth_network.png'), 0.60, 0.98, 'r', 0.82)
txt(F2, (1250, 262), 'YEAR 7', 200, RED2); txt(F2, (1250, 440), 'AI BREAKS', 120, WH); txt(F2, (1250, 556), 'WHAT IF IT RAN EVERYTHING?', 42, GOLD)
F2.save(OUT + '/F2_EARTH_YEAR_7.jpg', quality=93)
# G: split world. text top-left (bright sky) with darkening + top-right dark side
G = vgrad(load('base_G_split_world.png'), 330, 0.55)
txt(G, (28, -8), 'AI RULES', 142, WH, 'la'); txt(G, (28, 118), 'THE WORLD', 142, WH, 'la')
ARWG = arrow_layer(np.array((300., 322.)), np.array((330., 420.)), np.array((400., 470.)), np.array((470., 430.)))
G.save(OUT + '/G1_SPLIT_AI_RULES.jpg', quality=93)
G2 = vgrad(load('base_G_split_world.png'), 330, 0.55)
txt(G2, (28, -8), 'HUMANS', 128, WH, 'la'); txt(G2, (1252, 560), 'AI', 190, RED2, 'rs') if False else None
txt(G2, (28, 106), 'vs', 70, GOLD, 'la'); txt(G2, (28, 168), 'THE MACHINE', 108, RED2, 'la')
G2.save(OUT + '/G2_HUMANS_VS_MACHINE.jpg', quality=93)
