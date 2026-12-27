"""EP02 thumbnails v4: 'TOTAL CONTROL' on her two Flow bases. Usage: python thumb_ep02d.py FONT OUT_DIR"""
import sys
FONT, OUT = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], FONT, OUT]
src = open('/home/user/Negin/tools/what_if/thumb_ep02c.py').read()
exec(src[:src.index('# ---- H1')])
D = '/home/user/Negin/assets/what-if/thumbs/ep02/'
def mk(base, name, y1=410, y2=536, s1=140, s2=140):
    im = load(D + base, 1.1, 1.12)
    glow_text(im, (1236, y1), 'TOTAL', s1, WH, 'ra', box=(215, 20, 30, 242))
    glow_text(im, (1236, y2), 'CONTROL', s2, YEL, 'ra', box=(0, 0, 0, 225))
    im.save(OUT + '/' + name, quality=93)
mk('base_I_purple_sky.png', 'I1_TOTAL_CONTROL_PURPLE.jpg')
mk('base_F_earth_network.png', 'I2_TOTAL_CONTROL_EARTH.jpg')
