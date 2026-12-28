"""Prepares two stretches of the police interview room (fixed camera) for use under narration: where a caption sat on the wall,
the same wall from a caption-free frame of the same shot is laid in. The source stays credited. usage: python3 akron_uncaption.py part6.mp4 OUTDIR"""
import subprocess, sys, numpy as np
src, out = sys.argv[1:3]; W, H = 960, 540
def read(a, d): return np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', src, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']), np.uint8).reshape(-1, H, W, 3)
def shift(p, f):   # how far the picture moved since the clean frame, from the still right and left walls
    P, F = [np.fft.fft2((x[200:520, 640:].mean(2) - x[200:520, 640:].mean())) for x in (p, f)]; c = np.fft.ifft2(F * np.conj(P) / (np.abs(F * np.conj(P)) + 1e-6)).real; y, x = np.unravel_index(c.argmax(), c.shape); y, x = (y - c.shape[0] if y > c.shape[0] // 2 else y), (x - c.shape[1] if x > c.shape[1] // 2 else x); return (y, x) if max(abs(y), abs(x)) < 12 else (0, 0)
SHOTS = {'sarahA': (45.03, 12.0, 45.05, [(.20, .80, .02, .150), (.24, .62, .14, .255), (.60, .765, .14, .232)]), 'sarahB': (98.3, 5.1, 101.8, [(.18, .83, .01, .150), (.235, .775, .14, .255)])}
for n, (a, d, clean, boxes) in SHOTS.items():
    V = read(a, d); C = read(clean, .45).astype(np.float32); z = C[:, 10:135, 230:700]; q = ((z[..., 2] - z[..., 0] > 40) | (z.max(3) < 45)).sum((1, 2)); C = C[np.argsort(q)[:3]]; plate = np.median(C, 0); print('caption pixels in the clean frame', q.min()); m = np.zeros((H, W), np.float32)
    for x0, x1, y0, y1 in boxes: m[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1
    box = m; B9 = lambda v, n: np.apply_along_axis(lambda u: np.convolve(u, np.ones(n) / n, 'same'), 0, np.apply_along_axis(lambda u: np.convolve(u, np.ones(n) / n, 'same'), 1, v))
    ys, xs = np.where(box > 0); y0, y1, x0, x1 = 0, ys.max() + 30, max(0, xs.min() - 30), xs.max() + 30
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'{out}/pexels_{n}.mp4'], stdin=subprocess.PIPE); S = []
    for f in V:
        f = f.astype(np.float32).copy(); s = shift(plate, f); S.append(s); g = f[y0:y1, x0:x1]; p = np.roll(plate, s, (0, 1))[y0:y1, x0:x1]
        t = (np.abs(g - p).max(2) > 16) * box[y0:y1, x0:x1]; t = (B9(t, 5) > .13) * 1.; t = np.clip(B9(t, 13) * 2.4, 0, 1)[..., None]   # caption, its shadow and a soft edge
        f[y0:y1, x0:x1] = g * (1 - t) + p * t; w.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
    w.stdin.close(); w.wait(); print(n, len(V), 'frames; largest shift', np.abs(S).max(0))
