"""EP02 explainer panels v2 (replaces the weak ones after Negin's review of v3).
Importing this module registers the new panels into ep02_panels.PANELS."""
import math, random
import numpy as np, cv2
import ep02_panels as PN
from ep02_panels import (PC, PW, PH, CY, BL, VI, GR, AM, RD, WH, DIM, ICE, GD, PK, eo, eio, lerp, clamp, mix, mul,
                         i_traffic, i_bolt, i_pulse, i_wheat, i_coins, i_person, i_robot, i_check, i_x, i_chip, i_hand, i_bell, i_eye, i_drop, i_train)

# ------------------------------------------------------------------ flags (simple, recognisable, drawn with shapes)
def star(p, cx, cy, r, col, al=1.0):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    p.poly(pts, col, -1, gl=0, al=al)

def flag(p, code, cx, cy, w=104, h=68, al=1.0):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    def R(a, b, c, d, col): p.rect(x0 + a * w, y0 + b * h, x0 + c * w, y0 + d * h, col, -1, r=0, gl=0, al=al)
    if code == 'US':
        for i in range(13): R(0, i / 13, 1, (i + 1) / 13, (200, 40, 50) if i % 2 == 0 else (245, 245, 250))
        R(0, 0, 0.42, 7 / 13, (40, 60, 150))
        for i in range(3):
            for j in range(4): p.circ((x0 + w * (0.07 + 0.09 * j), y0 + h * (0.08 + 0.13 * i)), 1.8, WH, -1, gl=0, al=al)
    elif code == 'CA':
        R(0, 0, 1, 1, (245, 245, 250)); R(0, 0, 0.25, 1, (215, 30, 45)); R(0.75, 0, 1, 1, (215, 30, 45))
        pts = [(0, -1), (0.22, -0.55), (0.55, -0.7), (0.4, -0.2), (0.75, -0.3), (0.55, 0.15), (0.78, 0.35), (0.12, 0.45), (0.1, 0.9), (-0.1, 0.9), (-0.12, 0.45), (-0.78, 0.35), (-0.55, 0.15), (-0.75, -0.3), (-0.4, -0.2), (-0.55, -0.7), (-0.22, -0.55)]
        p.poly([(cx + a * w * 0.17, cy + b * h * 0.38) for a, b in pts], (215, 30, 45), -1, gl=0, al=al)
    elif code == 'FR':
        R(0, 0, 1 / 3, 1, (40, 70, 170)); R(1 / 3, 0, 2 / 3, 1, (245, 245, 250)); R(2 / 3, 0, 1, 1, (215, 40, 50))
    elif code == 'DE':
        R(0, 0, 1, 1 / 3, (20, 20, 22)); R(0, 1 / 3, 1, 2 / 3, (215, 30, 40)); R(0, 2 / 3, 1, 1, (255, 205, 40))
    elif code == 'IT':
        R(0, 0, 1 / 3, 1, (30, 140, 80)); R(1 / 3, 0, 2 / 3, 1, (245, 245, 250)); R(2 / 3, 0, 1, 1, (210, 40, 50))
    elif code == 'JP':
        R(0, 0, 1, 1, (245, 245, 250)); p.circ((cx, cy), h * 0.28, (205, 30, 50), -1, gl=0, al=al)
    elif code == 'BR':
        R(0, 0, 1, 1, (20, 150, 70)); p.poly([(cx, y0 + h * 0.1), (x1 - w * 0.08, cy), (cx, y1 - h * 0.1), (x0 + w * 0.08, cy)], (250, 215, 40), -1, gl=0, al=al); p.circ((cx, cy), h * 0.22, (30, 60, 150), -1, gl=0, al=al)
    elif code == 'IN':
        R(0, 0, 1, 1 / 3, (255, 150, 50)); R(0, 1 / 3, 1, 2 / 3, (245, 245, 250)); R(0, 2 / 3, 1, 1, (30, 140, 60)); p.circ((cx, cy), h * 0.1, (40, 60, 170), 2, gl=0, al=al)
    elif code == 'CN':
        R(0, 0, 1, 1, (210, 35, 40)); star(p, x0 + w * 0.18, y0 + h * 0.3, h * 0.18, (255, 220, 60), al)
    elif code == 'GB':
        R(0, 0, 1, 1, (40, 60, 140))
        p.line((x0, y0), (x1, y1), WH, int(h * 0.2), 0, al=al); p.line((x0, y1), (x1, y0), WH, int(h * 0.2), 0, al=al)
        p.line((x0, y0), (x1, y1), (205, 40, 50), int(h * 0.08), 0, al=al); p.line((x0, y1), (x1, y0), (205, 40, 50), int(h * 0.08), 0, al=al)
        R(0.4, 0, 0.6, 1, WH); R(0, 0.36, 1, 0.64, WH); R(0.44, 0, 0.56, 1, (205, 40, 50)); R(0, 0.42, 1, 0.58, (205, 40, 50))
    p.rect(x0, y0, x1, y1, ICE, 2, r=4, gl=0, al=al * 0.7)

# ------------------------------------------------------------------ D5: countries share systems -> one global AI
def p_network2(P):
    k = P.k; P.title('ONE GLOBAL AI', 'COUNTRIES SHARE THEIR SYSTEMS')
    codes = ['US', 'CA', 'FR', 'DE', 'IT', 'JP', 'BR', 'IN']
    hub = (PW / 2, 470); R = 205
    t_s = P.cue('share', 2.2); t_c = P.cue('coord', 5.6)
    ph = eio((k - t_s) / 1.8); pc = eo((k - t_c) / 0.7)
    for i, c in enumerate(codes):
        a = -math.pi / 2 + i / 8 * 2 * math.pi; x = hub[0] + math.cos(a) * R; y = hub[1] + math.sin(a) * R * 0.95
        pr = eo((k - 0.15 * i) / 0.4)
        col = mix(DIM, CY, ph)
        # own little system box under each flag
        P.rect(x - 34, y + 42, x + 34, y + 70, col, 3, r=6, gl=0.3 * ph, al=pr)
        P.text(x, y + 56, 'SYSTEM', ('Inter-Bold', 14), col, 'mm', pr)
        # link to hub
        if ph > 0.01:
            ex = lerp(x, hub[0], 0.0); P.line((lerp(hub[0], x, ph), lerp(hub[1], y, ph)), (hub[0], hub[1]), CY, 3, 0.7, al=0.8)
            P.line((x, y + 70), (lerp(x, hub[0], ph), lerp(y + 70, hub[1], ph)), CY, 2, 0.4, al=0.0)
        # data pulses along link
        if pc > 0.01:
            for q in range(2):
                f = ((k * 0.7 + q * 0.5 + i * 0.11) % 1.0); P.circ((lerp(x, hub[0], f), lerp(y, hub[1], f)), 6, GD, -1, al=pc)
                f2 = 1 - f; P.circ((lerp(x, hub[0], f2 * 0.9), lerp(y, hub[1], f2 * 0.9)), 4, GR, -1, al=pc * 0.8)
        flag(P, c, x, y, 96, 62, pr)
    # hub
    for r_ in (46, 70, 96):
        P.arc(hub, r_ + 5 * math.sin(k * 2 + r_), 0, 360, CY, 2, al=ph * 0.7)
    P.circ(hub, 40 + 10 * ph, (10, 40, 70), -1, gl=0); P.circ(hub, 40 + 10 * ph, mix(DIM, CY, ph), 5, al=1.0)
    i_robot(P, hub[0], hub[1], 56 + 14 * ph, mix(DIM, WH, ph), 1.0)
    lab1 = 'SEPARATE SYSTEMS'; lab2 = 'ONE GLOBAL AI'
    P.text(PW / 2, 850, lab1, ('Inter-ExtraBold', 30), DIM, 'mm', 1 - ph)
    P.text(PW / 2, 850, lab2, ('Inter-ExtraBold', 34), CY, 'mm', ph)
    P.text(PW / 2, 894, 'COORDINATING EVERYTHING THAT AFFECTS EVERYONE', ('Inter-SemiBold', 15), ICE, 'mm', pc)

# ------------------------------------------------------------------ D13: AlphaFold
def _helix(P, t, cx, cy, scale, folded, cols, th=7):
    n = 46; pts = []
    for i in range(n):
        u = i / (n - 1)
        # unfolded: gently wavy line
        ux = cx - 250 * scale + u * 500 * scale; uy = cy + math.sin(u * 18) * 22 * scale
        # folded: compact helical coil with a bend
        a = u * 6.283 * 3.2; fx = cx + math.cos(a) * (95 * scale) * (1 - 0.35 * u) + (u - 0.5) * 110 * scale
        fy = cy + (u - 0.5) * 260 * scale + math.sin(a) * 38 * scale
        pts.append((lerp(ux, fx, folded), lerp(uy, fy, folded)))
    for i in range(n - 1): P.line(pts[i], pts[i + 1], cols(i / n), th, 0.9)
    for i in range(0, n, 3): P.circ(pts[i], th * 0.9, cols(i / n), -1, gl=0.6)

def p_protein2(P):
    k = P.k; P.title('PREDICTING PROTEINS', 'ALPHAFOLD  ·  A PATTERN FINDER')
    t_dec = P.cue('decades', 99.0); cols = lambda u: mix(CY, PK, u)
    ph = eio((k - 0.8) / 2.2)
    if k < t_dec:
        _helix(P, k, PW / 2, 330, 1.0, ph, cols)
        P.text(PW / 2, 560, 'A STRING OF ATOMS  >  A 3D SHAPE', ('Inter-SemiBold', 19), DIM, 'mm')
        n = 60; show = int(n * eio((k - 2.6) / max(1.0, t_dec - 3.4)))
        for j in range(n):
            gx = 56 + (j % 10) * 57; gy = 600 + (j // 10) * 40
            if j < show:
                f = 0.35 + 0.65 * ((j * 7) % 10) / 10
                P.circ((gx, gy), 14, mix(CY, PK, (j % 7) / 7), -1, gl=0.5, al=0.9); P.circ((gx, gy), 6, WH, -1, gl=0, al=0.7 * f)
            else: P.circ((gx, gy), 4, DIM, -1, gl=0, al=0.35)
        v = int(200_000_000 * eio((k - 2.0) / max(1.0, t_dec - 2.6)))
        P.text(PW / 2, 878, f'{v:,}', ('Inter-Black', 60), WH, 'mm'); P.text(PW / 2, 838, 'PROTEIN SHAPES', ('Inter-Bold', 20), CY, 'mm')
    else:
        q = k - t_dec; f = eio(q / 3.0) * 0.8
        # scientists: slow, one at a time
        _helix(P, k, PW / 2, 280, 0.8, f, cols, 6)
        P.text(PW / 2, 450, 'ONE BY ONE', ('Inter-Black', 56), WH, 'mm')
        # calendar pages flipping = decades
        yrs = int(10 * eio(q / max(1.5, P.d - t_dec - 0.5)))
        for i in range(10):
            x = 54 + i * 56; on = i < yrs
            P.rect(x, 560, x + 46, 640, GD if on else DIM, 3 if not on else -1, r=8, gl=0.4 if on else 0, al=0.9 if on else 0.4)
            if on: P.text(x + 23, 600, 'Y', ('Inter-ExtraBold', 26), (30, 25, 5), 'mm')
        P.text(PW / 2, 700, 'DECADES', ('Inter-Black', 84), GD, 'mm'); P.text(PW / 2, 780, 'OF SCIENTISTS\' WORK', ('Inter-Bold', 22), ICE, 'mm')
        P.text(PW / 2, 850, 'AI:  A FRACTION OF THE TIME', ('Inter-ExtraBold', 26), CY, 'mm', eo((q - 2.0) / .5))

# ------------------------------------------------------------------ R5: blink
def p_decisions2(P):
    k = P.k; P.title('ONE BLINK', 'THOUSANDS OF DECISIONS')
    c = (PW / 2, 400); t_b = P.cue('blink', 2.3)
    lid = 1.0
    if t_b - 0.12 < k < t_b + 0.28: lid = abs((k - t_b) / 0.2)
    lid = clamp(lid)
    # eye
    cv2.ellipse(P.c, (int(c[0]), int(c[1])), (170, int(90 * lid + 3)), 0, 0, 360, mul(ICE, 1.0), 6, cv2.LINE_AA); cv2.ellipse(P.g, (int(c[0]), int(c[1])), (170, int(90 * lid + 3)), 0, 0, 360, mul(CY, .8), 8, cv2.LINE_AA)
    if lid > 0.25: P.circ(c, 52 * lid, (14, 40, 70), -1, gl=0); P.circ(c, 52 * lid, CY, 5, al=1.0); P.circ(c, 20 * lid, WH, -1, gl=0)
    # decisions burst on every blink phase: icons fly out in rapid fire
    icons = [i_traffic, i_bolt, i_pulse, i_wheat, i_train, i_drop, i_coins, i_robot]
    for j in range(40):
        t0 = 0.4 + j * 0.05 + (t_b - 1.2 if False else 0)
        u = (k - t0) / 0.9
        if u < 0 or u > 1: continue
        a = j * 2.4; r = 110 + 270 * eo(u)
        icons[j % 8](P, c[0] + math.cos(a) * r * 1.05, c[1] + math.sin(a) * r * 0.62, 46, al=1 - u * 0.8) if False else icons[j % 8](P, c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.9, 44, al=max(0.0, 1 - u * 0.85))
    n = int(clamp(k / max(1.0, P.d - 0.4)) * 5000)
    P.text(PW / 2, 770, f'{n:,}+', ('Inter-Black', 76), WH, 'mm', eo(k / 0.4)); P.text(PW / 2, 835, 'DECISIONS', ('Inter-ExtraBold', 30), CY, 'mm')
    P.text(PW / 2, 880, 'IN THE TIME OF A BLINK', ('Inter-SemiBold', 20), DIM, 'mm')

# ------------------------------------------------------------------ Y2: food
def p_food2(P):
    k = P.k; P.title('FOOD', 'LOST OR WASTED  >  SENT WHERE NEEDED')
    t_s = P.cue('send', 4.6)
    if k < t_s:
        P.text(PW / 2, 150, 'ROUGHLY ONE THIRD', ('Inter-ExtraBold', 30), AM, 'mm', eo(k / .4))
        # 3 crates in a row, the last 1/3 spoils
        for i in range(3):
            x = 110 + i * 190; y = 330; bad = i == 2
            f = eio((k - 1.4) / 1.0) if bad else 0
            col = mix(GR, (110, 100, 90), f)
            P.rect(x - 70, y - 70, x + 70, y + 70, col, -1, r=14, gl=0.6 * (1 - f))
            for q in range(4): P.circ((x - 40 + (q % 2) * 80, y - 28 + (q // 2) * 56), 14, mix((255, 120, 70), (80, 80, 80), f), -1, gl=0)
            if bad and f > 0.4:
                for q in range(5): P.circ((x - 30 + q * 15, y - 100 - 14 * math.sin(k * 4 + q)), 5, (150, 160, 120), -1, gl=0, al=0.7 * f)
                P.text(x, y + 100, 'WASTED', ('Inter-ExtraBold', 24), RD, 'mm', f)
        P.arc((PW / 2, 600), 70, 0, 360, (60, 80, 110), 14, gl=0); P.arc((PW / 2, 600), 70, -90, -90 + 120 * eio((k - 1.4) / 1.0), RD, 14)
        P.text(PW / 2, 600, '1/3', ('Inter-Black', 52), WH, 'mm', eo((k - 1.4) / .5))
        P.text(PW / 2, 740, 'LOST OR WASTED', ('Inter-Black', 44), WH, 'mm', eo((k - 1.4) / .5)); P.text(PW / 2, 790, 'BY SOME ESTIMATES', ('Inter-SemiBold', 20), DIM, 'mm')
    else:
        q = k - t_s
        P.text(PW / 2, 150, 'THE AI TRACKS EVERY DELIVERY', ('Inter-ExtraBold', 24), CY, 'mm')
        # warehouse -> store A (too much) -> store B (needed)
        pts = {'W': (110, 330), 'A': (PW - 130, 270), 'B': (PW - 130, 600)}
        for nm, (x, y), lab, col in (('W', pts['W'], 'WAREHOUSE', ICE), ('A', pts['A'], 'TOO MUCH MILK', AM), ('B', pts['B'], 'NEEDED', RD)):
            P.rect(x - 78, y - 62, x + 78, y + 62, col, 3, r=14, gl=0.4)
            P.text(x, y + 82, lab, ('Inter-Bold', 17), col, 'mm')
        for i in range(6): P.rect(pts['W'][0] - 56 + (i % 3) * 38, pts['W'][1] - 38 + (i // 3) * 40, pts['W'][0] - 56 + (i % 3) * 38 + 30, pts['W'][1] - 38 + (i // 3) * 40 + 30, ICE, -1, r=5, gl=0.3)
        for i in range(6): P.rect(pts['A'][0] - 56 + (i % 3) * 38, pts['A'][1] - 38 + (i // 3) * 40, pts['A'][0] - 56 + (i % 3) * 38 + 30, pts['A'][1] - 38 + (i // 3) * 40 + 30, AM if q < 2.0 else GR, -1, r=5, gl=0.3)
        for i in range(6):
            sx = pts['B'][0] - 56 + (i % 3) * 38; sy = pts['B'][1] - 38 + (i // 3) * 40
            P.rect(sx, sy, sx + 30, sy + 30, DIM, 2, r=5, gl=0, al=0.3)
        mv = eio((q - 1.4) / 2.2)
        sx, sy = pts['A']; ex, ey = pts['B']
        P.line((sx, sy + 66), (ex, ey - 66), CY, 4, .6, al=0.5)
        for i in range(3):
            f = clamp(mv - i * 0.12)
            if f > 0: P.rect(lerp(sx, ex, f) - 18, lerp(sy + 66, ey - 66, f) - 16, lerp(sx, ex, f) + 18, lerp(sy + 66, ey - 66, f) + 16, GR, -1, r=5, gl=0.5)
        if mv > 0.95:
            for i in range(6):
                sx2 = pts['B'][0] - 56 + (i % 3) * 38; sy2 = pts['B'][1] - 38 + (i // 3) * 40
                P.rect(sx2, sy2, sx2 + 30, sy2 + 30, GR, -1, r=5, gl=0.4)
            i_check(P, PW - 130, 700, 36, GR, 1.0, eio((q - 3.6) / .4))
        # expiry clock
        a = (q * 1.4) % 6.283; P.circ((PW / 2 - 40, 520), 46, AM, 4); P.line((PW / 2 - 40, 520), (PW / 2 - 40 + math.cos(a) * 34, 520 + math.sin(a) * 34), AM, 4)
        P.text(PW / 2 - 40, 590, 'BEFORE THEY EXPIRE', ('Inter-Bold', 16), AM, 'mm')
        P.text(PW / 2, 820, 'SUPPLIES GO WHERE', ('Inter-ExtraBold', 30), WH, 'mm'); P.text(PW / 2, 862, 'THEY ARE ABOUT TO BE NEEDED', ('Inter-ExtraBold', 24), GR, 'mm')

# ------------------------------------------------------------------ W5: the same mistake, thousands of people
def p_multiply2(P):
    k = P.k; P.title('THE SAME MISTAKE', 'APPLIED TO THOUSANDS OF PEOPLE')
    cols, rows = 11, 12; x0, y0 = 70, 245; dx, dy = 52, 45
    spread = eio((k - 0.6) / max(1.5, P.d - 1.8)) ** 1.6
    order = sorted(range(cols * rows), key=lambda i: (abs(i % cols - 1) * 1.0 + abs(i // cols - 1) * 1.0))
    n = int(1 + (cols * rows - 1) * spread)
    for rank, i in enumerate(order):
        x = x0 + (i % cols) * dx; y = y0 + (i // cols) * dy
        hit = rank < n
        i_person(P, x, y, 40, RD if hit else ICE, 0.95 if hit else 0.45)
        if hit and rank > n - 8: P.circ((x, y), 26 + 10 * (n - rank) / 8, RD, 2, al=0.8)
    # stamp
    P.rect(170, 128, PW - 170, 186, RD, 4, r=10, al=0.95); P.text(PW / 2, 157, 'REJECTED', ('Inter-Black', 40), RD, 'mm', 0.95)
    v = int(lerp(1, 10000, spread ** 2)); P.text(PW / 2, 835, f'{v:,}+', ('Inter-Black', 64), WH, 'mm')
    P.text(PW / 2, 886, 'BEFORE ANYONE NOTICES', ('Inter-ExtraBold', 24), AM, 'mm')
    i_eye(P, 70, 886, 44, DIM, 0.9, True)

# ------------------------------------------------------------------ M2: the boat race
def p_race2(P):
    k = P.k; P.title('GOAL: MAX POINTS', 'A BOAT RACING VIDEO GAME')
    t_f = P.cue('find', 5.5)
    # game screen
    P.rect(30, 130, PW - 30, 600, (20, 60, 110), -1, r=22, gl=0); P.rect(30, 130, PW - 30, 600, CY, 3, r=22, gl=.3)
    # track
    P.rect(70, 170, PW - 70, 560, (30, 90, 150), 6, r=170, gl=.2, al=.8)
    # finish line (checkered)
    for i in range(8):
        for j in range(2):
            P.rect(PW - 76 + j * 12, 340 + i * 12, PW - 76 + j * 12 + 12, 340 + i * 12 + 12, WH if (i + j) % 2 else (20, 20, 20), -1, r=0, gl=0)
    P.text(PW - 100, 322, 'FINISH', ('Inter-Bold', 15), WH, 'mm')
    # lagoon with targets
    lc = (170, 455); P.circ(lc, 88, (40, 130, 170), -1, gl=0, al=0.5)
    tgt = [(lc[0] + math.cos(j / 5 * 6.283) * 76, lc[1] + math.sin(j / 5 * 6.283) * 76) for j in range(5)]
    # boat position
    if k < t_f:
        u = clamp(k / t_f); pos = (lerp(110, 150, u) + 0, lerp(250, 360, u)); ang = 1.2 + 0.3 * u
        # heads toward lagoon, veering
    else:
        a = (k - t_f) * 7.0; pos = (lc[0] + math.cos(a) * 76, lc[1] + math.sin(a) * 76); ang = a + 1.57
    for j, (tx, ty) in enumerate(tgt):
        lit = k >= t_f and int((k - t_f) * 9) % 5 == j
        P.circ((tx, ty), 15, GD if not lit else WH, -1, gl=0.9 if lit else .4)
        if lit: P.arc((tx, ty), 27, 0, 360, GD, 3, al=0.8)
    # boat hull
    ca, sa = math.cos(ang), math.sin(ang)
    hull = [(pos[0] + ca * 38, pos[1] + sa * 38), (pos[0] - ca * 26 - sa * 20, pos[1] - sa * 26 + ca * 20), (pos[0] - ca * 26 + sa * 20, pos[1] - sa * 26 - ca * 20)]
    if k >= t_f:
        for q in range(10): P.circ((lc[0] + math.cos((k - t_f) * 7.0 - q * 0.2) * 76, lc[1] + math.sin((k - t_f) * 7.0 - q * 0.2) * 76), max(1, 12 - q * 1.0), WH, -1, gl=0, al=0.4 - q * 0.04)
    P.poly(hull, RD if k >= t_f else WH, -1, gl=0.5)
    # arrow showing the loop it never leaves
    P.text(lc[0] + 10, 400, '', ('Inter-Bold', 14), ICE, 'mm')
    sc = int(0 if k < t_f else (k - t_f) * 9400); P.text(60, 640, 'SCORE', ('Inter-Bold', 18), DIM, 'la'); P.text(60, 664, f'{sc:,}', ('Inter-Black', 62), GD, 'la')
    P.text(PW - 60, 640, 'FINISHED', ('Inter-Bold', 18), DIM, 'ra'); P.text(PW - 60, 664, '0', ('Inter-Black', 62), RD, 'ra')
    P.text(PW / 2, 780, 'SPINS IN CIRCLES' if k >= t_f else 'LOOKING FOR POINTS', ('Inter-ExtraBold', 34), AM if k >= t_f else ICE, 'mm')
    P.text(PW / 2, 830, 'HITS THE SAME TARGETS AGAIN AND AGAIN', ('Inter-SemiBold', 17), DIM, 'mm', eo((k - t_f - .6) / .4))
    t_n = P.cue('never', 99)
    P.rect(70, 860, PW - 70, 912, RD, 3, r=14, gl=.5, al=eo((k - t_n) / .4)); P.text(PW / 2, 886, 'NEVER CROSSES THE FINISH LINE', ('Inter-ExtraBold', 24), RD, 'mm', eo((k - t_n) / .4))

# ------------------------------------------------------------------ M7: paperclips
def _tree(P, x, y, s, al=1.0): P.rect(x - s * .08, y, x + s * .08, y + s * .4, (120, 80, 40), -1, r=2, gl=0, al=al); P.poly([(x, y - s * .5), (x - s * .38, y + s * .1), (x + s * .38, y + s * .1)], GR, -1, al=al)
def _house(P, x, y, s, al=1.0): P.rect(x - s * .34, y - s * .05, x + s * .34, y + s * .36, AM, -1, r=3, gl=0, al=al); P.poly([(x - s * .44, y - s * .02), (x, y - s * .42), (x + s * .44, y - s * .02)], RD, -1, al=al)
def _car(P, x, y, s, al=1.0): P.rect(x - s * .4, y - s * .08, x + s * .4, y + s * .22, BL, -1, r=int(s * .08), al=al); P.rect(x - s * .24, y - s * .28, x + s * .24, y - s * .06, BL, -1, r=int(s * .08), gl=0, al=al); P.circ((x - s * .22, y + s * .24), s * .09, WH, -1, gl=0, al=al); P.circ((x + s * .22, y + s * .24), s * .09, WH, -1, gl=0, al=al)
def _clip(P, x, y, s, col=ICE, al=1.0):
    pts = [(-.2, .3), (-.2, -.3), (-.1, -.46), (.05, -.5), (.2, -.4), (.22, -.25), (.22, .3), (.12, .46), (0, .5), (-.1, .42), (-.1, -.2), (0, -.3), (.1, -.2), (.1, .2)]
    P.pline([(x + a * s * 1.3, y + b * s * 1.3) for a, b in pts], col, max(3, int(s * .1)), .6, al=al)

def p_clips2(P):
    k = P.k; P.title('MAKE PAPERCLIPS', 'AND NOTHING ELSE')
    t_l = P.cue('limits', 5.0); t_w = P.cue('warn', 10.5)
    # goal tag
    P.rect(34, 130, PW - 34, 200, AM, 3, r=18, gl=.5); P.text(PW / 2, 165, 'GOAL:  MAKE PAPERCLIPS', ('Inter-ExtraBold', 30), WH, 'mm')
    # conveyor
    P.rect(40, 500, PW - 40, 530, DIM, -1, r=8, gl=0, al=0.5)
    for i in range(14): P.line((50 + i * 43 + (k * 40) % 43, 504), (50 + i * 43 + (k * 40) % 43, 526), (30, 40, 60), 3, 0)
    # machine
    mx = PW / 2; P.rect(mx - 95, 340, mx + 95, 530, CY, 4, r=18, gl=.5); P.rect(mx - 95, 340, mx + 95, 530, (10, 30, 56), -1, r=18, gl=0, al=0.8); i_chip(P, mx, 435, 100, CY, 1.0, txt=False)
    P.text(mx, 520, '', ('Inter-Bold', 14), CY, 'mm')
    rate = 1.0 if k < t_l else 2.8; items = [_tree, _house, _car, lambda p, x, y, s, al=1: i_drop(p, x, y, s, BL, al)]
    nres = 0; clips = 0
    for j in range(40):
        t0 = 0.6 + j / (1.0 if k < t_l else 1.0) * (0.9 if j < 6 else 0.35)
        u = (k - t0) / 3.2
        if u < 0: continue
        if u < 0.5:   # resource travelling to machine
            x = lerp(60, mx - 100, u * 2); items[j % 4](P, x, 470, 76, 1.0)
        elif u < 1.0: # clip leaving
            x = lerp(mx + 100, PW - 70, (u - 0.5) * 2); _clip(P, x, 470, 56, ICE, 1.0)
        nres += 1 if u >= 0.5 else 0; clips += 1 if u >= 1.0 else 0
    # resources left bar
    left = clamp(1.0 - nres / 36.0)
    P.text(40, 600, 'RESOURCES ON EARTH', ('Inter-Bold', 18), DIM, 'la'); P.rect(40, 632, PW - 40, 660, DIM, 2, r=12, gl=0, al=0.5); P.rect(44, 636, 44 + (PW - 88) * left, 656, GR if left > .4 else RD, -1, r=10, gl=.4)
    n = int(10 ** (lerp(0, 10, clamp(k / max(1.0, t_w + 1.0))) )); P.text(40, 700, 'PAPERCLIPS', ('Inter-Bold', 18), DIM, 'la'); P.text(PW - 40, 690, f'{n:,}', ('Inter-Black', 52), AM, 'ra')
    P.text(PW / 2, 790, 'NO LIMITS', ('Inter-Black', 56), RD, 'mm', eo((k - t_l) / .4)) if k >= t_l else None
    P.rect(34, 830, PW - 34, 900, RD, 3, r=18, gl=.6, al=eo((k - t_w) / .5)); P.text(PW / 2, 852, 'NOT A PREDICTION', ('Inter-ExtraBold', 22), WH, 'mm', eo((k - t_w) / .5)); P.text(PW / 2, 880, 'A WARNING ABOUT BADLY DEFINED GOALS', ('Inter-ExtraBold', 18), RD, 'mm', eo((k - t_w) / .5))

# ------------------------------------------------------------------ J2: consistent verdicts (two scenes)
def i_face(P, x, y, s, mood='angry', col=RD, al=1.0):
    P.circ((x, y), s * .5, col, 4, al=al)
    P.circ((x - s * .17, y - s * .08), s * .05, col, -1, gl=0, al=al); P.circ((x + s * .17, y - s * .08), s * .05, col, -1, gl=0, al=al)
    if mood == 'angry':
        P.line((x - s * .28, y - s * .26), (x - s * .08, y - s * .16), col, 4, 0, al=al); P.line((x + s * .28, y - s * .26), (x + s * .08, y - s * .16), col, 4, 0, al=al)
        P.arc((x, y + s * .3), s * .22, 200, 340, col, 4, al=al)
    else:
        P.arc((x, y + s * .05), s * .24, 20, 160, col, 4, al=al)
def i_burger(P, x, y, s, col=AM, al=1.0):
    P.arc((x, y - s * .02), s * .42, 180, 360, col, 8, al=al); P.line((x - s * .42, y + s * .04), (x + s * .42, y + s * .04), GR, 8, 0, al=al); P.line((x - s * .4, y + s * .18), (x + s * .4, y + s * .18), RD, 8, 0, al=al); P.arc((x, y + s * .26), s * .42, 0, 180, col, 8, al=al)

def p_verdict2(P):
    k = P.k; P.title('CONSISTENT', 'THE SAME ACT  >  THE SAME RESULT')
    t_b = P.cue('mood', 5.4)
    if k < t_b:
        # two different people, same act -> same verdict
        for i, (x, nm) in enumerate(((150, 'PERSON A'), (PW - 150, 'PERSON B'))):
            pr = eo((k - 0.4 - i * 0.5) / .5)
            P.circ((x, 260), 58, (14, 30, 54), -1, gl=0); P.circ((x, 260), 58, CY, 4, al=pr); i_person(P, x, 262, 90, ICE if i == 0 else AM, pr)
            P.text(x, 345, nm, ('Inter-Bold', 18), ICE, 'mm', pr)
            P.rect(x - 62, 390, x + 62, 470, ICE, 3, r=10, gl=0, al=pr); P.text(x, 430, 'SAME ACT', ('Inter-ExtraBold', 20), WH, 'mm', pr)
        pj = eio((k - 1.6) / 1.2)
        for i, x in enumerate((150, PW - 150)):
            P.line((x, 480), (lerp(x, PW / 2, pj), lerp(480, 600, pj)), CY, 4, .6, al=pj)
        P.rect(PW / 2 - 130, 590, PW / 2 + 130, 700, GR, 4, r=18, gl=.7, al=pj); P.text(PW / 2, 625, 'SAME', ('Inter-Black', 30), GR, 'mm', pj); P.text(PW / 2, 668, 'RECOMMENDATION', ('Inter-ExtraBold', 24), WH, 'mm', pj)
        # equals sign
        P.rect(PW / 2 - 30, 300, PW / 2 + 30, 310, WH, -1, r=2, gl=.4, al=pj); P.rect(PW / 2 - 30, 330, PW / 2 + 30, 340, WH, -1, r=2, gl=.4, al=pj)
        P.text(PW / 2, 800, '2 PEOPLE  ·  1 RESULT', ('Inter-ExtraBold', 28), GR, 'mm', pj)
    else:
        q = k - t_b
        P.text(PW / 2, 160, 'NO JUDGE IN A BAD MOOD', ('Inter-ExtraBold', 24), WH, 'mm', eo(q / .4))
        i_face(P, 150, 300, 150, 'angry', RD, eo(q / .4)); i_x(P, 150, 300, 150, RD, eo((q - .4) / .3) * 0.9)
        P.text(PW / 2 + 20, 430, 'NO JUDGE AFTER A LONG LUNCH', ('Inter-ExtraBold', 22), WH, 'mm', eo((q - 2.0) / .4))
        i_burger(P, PW - 160, 300, 160, AM, eo((q - 2.0) / .4)); i_x(P, PW - 160, 300, 150, RD, eo((q - 2.4) / .3) * 0.9)
        t3 = 4.2
        P.circ((PW / 2, 610), 88, (14, 30, 54), -1, gl=0, al=eo((q - t3) / .4)); P.circ((PW / 2, 610), 88, CY, 5, al=eo((q - t3) / .4)); i_robot(P, PW / 2, 612, 120, WH, eo((q - t3) / .4))
        i_check(P, PW / 2 + 90, 540, 40, GR, eo((q - t3 - .3) / .3), eio((q - t3 - .3) / .4))
        P.text(PW / 2, 770, 'ALWAYS THE SAME', ('Inter-Black', 52), GR, 'mm', eo((q - t3) / .4)); P.text(PW / 2, 830, 'EVERY DAY  ·  EVERY CASE', ('Inter-SemiBold', 22), DIM, 'mm', eo((q - t3 - .3) / .4))

# ------------------------------------------------------------------ K2: the assistant plans your day
def p_assistant(P):
    k = P.k; P.title('YOUR AI ASSISTANT', 'ALREADY PLANNED YOUR DAY')
    cards = [('LEAVE NOW', 'Fastest route · no traffic', 'c0', lambda p, x, y, s: i_train(p, x, y, s, CY)),
             ('MILK IS LOW', 'Added to your cart', 'c1', lambda p, x, y, s: i_drop(p, x, y, s, BL)),
             ('BILL PAID', 'Power · water · phone', 'c2', lambda p, x, y, s: i_coins(p, x, y, s, GD)),
             ('NO FORMS', 'No comparing prices', 'c3', lambda p, x, y, s: i_check(p, x, y, s * .8, GR))]
    for i, (a, b, cn, ic) in enumerate(cards):
        t0 = P.cue(cn, 0.6 + i * 1.9); pr = eo((k - t0) / .45); y = 190 + i * 160
        if pr <= 0: continue
        xo = (1 - pr) * 300
        P.rect(34 + xo, y - 62, PW - 34 + xo, y + 62, CY if i < 3 else GR, 3, r=20, gl=.5, al=pr)
        P.rect(36 + xo, y - 60, PW - 36 + xo, y + 60, (10, 26, 50), -1, r=18, gl=0, al=pr * 0.8)
        P.circ((100 + xo, y), 40, (20, 50, 90), -1, gl=0, al=pr); ic(P, 100 + xo, y, 60)
        P.text(170 + xo, y - 30, a, ('Inter-ExtraBold', 28), WH, 'la', pr); P.text(170 + xo, y + 10, b, ('Inter-SemiBold', 19), (160, 200, 225), 'la', pr)
        i_check(P, PW - 80 + xo, y, 28, GR, pr, eio((k - t0 - .5) / .35))
    P.text(PW / 2, 880, 'EVERYTHING IS EASIER', ('Inter-ExtraBold', 30), GR, 'mm', eo((k - P.cue('end', 8.0)) / .5))

# ------------------------------------------------------------------ V14: 2003 blackout with the two countries' flags
def p_blackout2(P):
    k = P.k; P.title('THE 2003 BLACKOUT', 'UNITED STATES  +  CANADA')
    t_o = P.cue('out', 3.8); off_all = eio((k - t_o - 1.2) / .8)
    flag(P, 'US', PW / 2 - 110, 210, 190, 124, eo(k / .4) * (1 - 0.7 * off_all)); flag(P, 'CA', PW / 2 + 110, 210, 190, 124, eo((k - .2) / .4) * (1 - 0.7 * off_all))
    # skyline of lit windows going dark in a wave from the middle
    cols, rows = 22, 13; x0, y0 = 42, 350; dx, dy = 27.4, 34
    for c_ in range(cols):
        for r_ in range(rows):
            d = abs(c_ - cols / 2); off = eio((k - t_o - d * 0.08) / 0.4)
            hgt = 6 + (c_ * 5 + 3) % 7
            if r_ < 13 - hgt: continue
            col = mix(GD, (30, 36, 50), off)
            if 0 < off < 1: col = RD
            P.rect(x0 + c_ * dx, y0 + r_ * dy, x0 + c_ * dx + 18, y0 + r_ * dy + 24, col, -1, r=2, gl=0.5 * (1 - off), al=1.0 if off < 1 else .8)
    P.text(PW / 2, 810, f'{int(50_000_000 * eio((k - t_o) / 3.0)):,}', ('Inter-Black', 66), RD if k > t_o else WH, 'mm')
    P.text(PW / 2, 868, 'PEOPLE WITHOUT POWER', ('Inter-ExtraBold', 26), ICE, 'mm'); P.text(PW / 2, 904, '2003', ('Inter-Bold', 18), DIM, 'mm')


def p_notrobots(P):
    k = P.k; P.title('EVIL ROBOTS?', 'MARCHING THROUGH THE STREETS', RD)
    c = (PW / 2, 390); pulse = 0.5 + 0.5 * math.sin(k * 6)
    for q in range(4): P.arc(c, 150 + q * 22 + 8 * math.sin(k * 3 + q), 0, 360, RD, 3, al=0.35 - q * 0.07)
    i_robot(P, c[0], c[1], 210, (255, 150, 140), 1.0)
    P.circ(c, 170, RD, 14, al=0.9 + 0.1 * pulse); P.line((c[0] - 120, c[1] - 120), (c[0] + 120, c[1] + 120), RD, 14, al=0.95)
    P.text(PW / 2, 650, 'NOT THE', ('Inter-ExtraBold', 34), ICE, 'mm', eo((k - .5) / .4)); P.text(PW / 2, 725, 'REAL DANGER', ('Inter-Black', 62), RD, 'mm', eo((k - .8) / .4))
    P.rect(70, 790, PW - 70, 870, RD, 3, r=18, gl=.6, al=eo((k - 1.4) / .4)); P.text(PW / 2, 830, 'THE PROBLEM IS SOMETHING ELSE', ('Inter-ExtraBold', 21), WH, 'mm', eo((k - 1.4) / .4))

PN.PANELS.update({'notrobots': p_notrobots, 'network': p_network2, 'protein': p_protein2, 'decisions': p_decisions2, 'food': p_food2, 'multiply': p_multiply2, 'race': p_race2,
                  'clips': p_clips2, 'verdict': p_verdict2, 'perday': p_assistant, 'blackout': p_blackout2})

if __name__ == '__main__':
    import sys
    names = sys.argv[1:]
    tiles = []
    for n in names:
        row = [PN.render(n, kk, 11.0, {}) for kk in (1.0, 3.0, 5.5, 8.0)]
        tiles.append(np.hstack([cv2.resize(r, (329, 464)) for r in row]))
    cv2.imwrite('/tmp/claude-0/ep02/panels2_test.png', cv2.cvtColor(np.vstack(tiles), cv2.COLOR_RGB2BGR))
