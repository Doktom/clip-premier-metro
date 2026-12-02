import os, sys, math, subprocess
import numpy as np
from PIL import Image
import imageio_ffmpeg

W, H, FPS, DUR, XF = 1280, 720, 24, 30.0, 1.2
MEDIA = sys.argv[1]
AUDIO = os.path.join(MEDIA, 'Premier métro.mp3')
OUT = sys.argv[2]
SEG = DUR / 6

# per shot: (zoom0, cx0, cy0, zoom1, cx1, cy1), centres as fractions of the image
MOVES = [
    (1.00, .50, .50, 1.18, .62, .47),
    (1.16, .42, .52, 1.04, .55, .48),
    (1.05, .40, .50, 1.18, .60, .47),
    (1.18, .40, .60, 1.08, .58, .43),
    (1.04, .55, .52, 1.18, .42, .50),
    (1.22, .48, .60, 1.00, .50, .50),
]
imgs = [Image.open(os.path.join(MEDIA, 'ordre', f'{i}.png')).convert('RGB') for i in range(6)]

def shot(i, t):
    u = min(max((t - i * SEG + XF / 2) / (SEG + XF), 0), 1)
    u = u * .7 + .3 * u * u * (3 - 2 * u)
    a = MOVES[i]
    z, cx, cy = (a[k] + (a[k + 3] - a[k]) * u for k in range(3))
    im = imgs[i]
    base = min(im.width / W, im.height / H) / z
    cw, ch = W * base, H * base
    x = min(max(cx * im.width - cw / 2, 0), im.width - cw)
    y = min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return np.asarray(im.transform((W, H), Image.AFFINE, (base, 0, x, 0, base, y),
                                   Image.BICUBIC), np.float32)

rng = np.random.default_rng(7)
N = 90
px, py = rng.uniform(0, W, N), rng.uniform(0, H, N)
pr, ps = rng.uniform(2, 7, N), rng.uniform(8, 30, N)
ph = rng.uniform(0, 6.28, N)
gold = np.array([255, 226, 150], np.float32)

def particles(frame, t):
    for k in range(N):
        x = (px[k] + ps[k] * .6 * t + 14 * math.sin(t * .7 + ph[k])) % W
        y = (py[k] - ps[k] * t) % H
        r = pr[k]
        x0, x1 = max(int(x - 2 * r), 0), min(int(x + 2 * r) + 1, W)
        y0, y1 = max(int(y - 2 * r), 0), min(int(y + 2 * r) + 1, H)
        if x1 <= x0 or y1 <= y0:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1]
        al = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (r * r * .6))
        al = (al * (.35 + .3 * math.sin(t * 2.1 + ph[k])))[..., None]
        reg = frame[y0:y1, x0:x1]
        reg += (gold - reg) * al

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
white = np.array([252, 249, 242], np.float32)

cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error',
       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
       '-t', str(DUR), '-i', AUDIO, '-map', '0:v', '-map', '1:a',
       '-af', 'afade=t=in:d=0.3,afade=t=out:st=27:d=3',
       '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-t', str(DUR), '-movflags', '+faststart', OUT]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for n in range(int(DUR * FPS)):
    t = n / FPS
    i = min(int(t / SEG), 5)
    f = shot(i, t)
    edge = round(t / SEG)
    d = t - edge * SEG
    if 0 < edge < 6 and abs(d) < XF / 2:
        m = d / XF + .5
        m = m * m * (3 - 2 * m)
        f = shot(edge - 1, t) * (1 - m) + shot(edge, t) * m
        f += (white - f) * (.25 * math.sin(math.pi * m))
    # slow drifting halo of light
    hx, hy = W * (.2 + .6 * t / DUR), H * (.3 + .08 * math.sin(t * .5))
    halo = np.exp(-((xx - hx) ** 2 + (yy - hy) ** 2) / (2 * 260.0 ** 2))
    f += (255 - f) * (halo * (.12 + .06 * math.sin(t * 1.3)))[..., None]
    particles(f, t)
    fade = min(t / 1.5, (DUR - t) / 2.0, 1)
    f = white + (f - white) * max(fade, 0)
    p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
p.stdin.close()
sys.exit(p.wait())
