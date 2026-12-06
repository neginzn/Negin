"""Brighten Bo in base M2 WITHOUT washing him out: exposure + S-curve + saturation + local sharpening, soft mask, full resolution."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D='/home/user/Negin/assets/what-if/thumbs/ep02/'
src = Image.open(D+'base_M2_earth_scared.jpg').convert('RGB')          # 2000x1115
W, H = src.size; s = W / 1280.0
a = np.asarray(src).astype(np.float32) / 255
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
sc = lambda pts: [(x * s, y * s) for x, y in pts]
d.ellipse((190*s, 180*s, 345*s, 335*s), fill=255)
d.polygon(sc([(150, 345), (400, 345), (420, 500), (400, 640), (210, 690), (140, 520)]), fill=255)
d.rectangle((140*s, 470*s, 420*s, 680*s), fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(22*s))).astype(np.float32)[..., None] / 255
# exposure +0.45 stop, then S-curve for contrast, saturation boost
e = np.clip(a * 1.37, 0, 1)
e = e ** 0.9
e = e + 0.16 * np.sin((e - 0.5) * np.pi) * 0.5            # mild S-curve
g = (e * np.array([0.299, 0.587, 0.114], np.float32)).sum(2, keepdims=True)
e = np.clip(g + (e - g) * 1.28, 0, 1)
out = a * (1 - m) + e * m
img = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))
# local sharpening only on Bo (keep texture/detail)
sh = img.filter(ImageFilter.UnsharpMask(radius=2.2 * s, percent=140, threshold=2))
mm = Image.fromarray((m[..., 0] * 255).astype(np.uint8))
img = Image.composite(sh, img, mm)
img.save(D+'base_M2_bright.jpg', quality=96)
