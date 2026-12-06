import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
D='/home/user/Negin/assets/what-if/thumbs/ep02/'
im = Image.open(D+'base_M2_earth_scared.jpg').convert('RGB').resize((1280, 720), Image.LANCZOS)
a = np.asarray(im).astype(np.float32)/255
# soft mask around Bo (head+body), feathered
m = Image.new('L', (1280, 720), 0); d = ImageDraw.Draw(m)
d.ellipse((190, 180, 345, 330), fill=255)            # beanie + face
d.polygon([(150, 345), (400, 345), (420, 500), (400, 640), (210, 690), (140, 520)], fill=255)  # body + legs
d.rectangle((140, 470, 420, 680), fill=255)
m = np.asarray(m.filter(ImageFilter.GaussianBlur(26))).astype(np.float32)/255
m = m[..., None]
lift = np.clip(a, 0, 1) ** 0.62                      # gamma lift (shadows up)
lift = np.clip((lift - 0.5) * 1.12 + 0.5 + 0.05, 0, 1)   # a bit more contrast and exposure
warm = lift * np.array([1.05, 1.0, 0.95], np.float32)
out = a * (1 - m) + np.clip(warm, 0, 1) * m
# gentle rim light on the right edge of Bo (cyan from the cables)
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(D+'base_M2_bright.jpg', quality=95)
