"""PIXELENGINEERING brand assets: profile icon + banner, drawn as true pixel art."""
import math, random
import numpy as np
from PIL import Image

# ---------- palette ----------
PAL = {
    'void':   (18, 12, 26),
    'plum':   (32, 22, 45),
    'plum2':  (52, 34, 70),
    'grid':   (66, 44, 88),
    'mauve':  (112, 62, 110),
    'rose':   (196, 76, 92),
    'orange': (255, 112, 38),
    'amber':  (255, 176, 0),
    'gold':   (255, 214, 92),
    'cream':  (255, 241, 214),
    'teal':   (46, 196, 182),
    'teal2':  (22, 120, 120),
    'shadow': (120, 52, 20),
    'brown':  (176, 78, 18),
    'steel':  (150, 140, 170),
    'steel2': (92, 80, 112),
}
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0

class Canvas:
    def __init__(s, w, h, fill='void'):
        s.w, s.h = w, h
        s.px = [[fill] * w for _ in range(h)]
    def set(s, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h and c is not None:
            s.px[y][x] = c
    def get(s, x, y):
        return s.px[int(y)][int(x)]
    def rect(s, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                s.set(i, j, c)
    def line(s, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = map(int, (x0, y0, x1, y1))
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            s.set(x0, y0, c)
            if x0 == x1 and y0 == y1: break
            e2 = 2 * err
            if e2 >= dy: err += dy; x0 += sx
            if e2 <= dx: err += dx; y0 += sy
    def poly(s, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for k in range(n):
                (xa, ya), (xb, yb) = pts[k], pts[(k + 1) % n]
                if (ya <= y + .5 < yb) or (yb <= y + .5 < ya):
                    xs.append(xa + (y + .5 - ya) * (xb - xa) / (yb - ya))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(int(round(a)), int(round(b))):
                    s.set(x, y, c)
    def dither_v(s, x, y, w, h, c_top, c_bot, t0=0.0, t1=1.0):
        for j in range(int(y), int(y + h)):
            t = t0 + (t1 - t0) * (j - y) / max(1, h - 1)
            for i in range(int(x), int(x + w)):
                s.set(i, j, c_bot if t > BAYER[j % 4][i % 4] else c_top)
    def save(s, path, scale):
        arr = np.array([[PAL[c] for c in row] for row in s.px], dtype=np.uint8)
        img = Image.fromarray(arr, 'RGB').resize((s.w * scale, s.h * scale), Image.NEAREST)
        img.save(path)
        return img

# ---------- 5x7 pixel font ----------
F = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01111","10000","10000","10000","10000","10000","01111"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01111","10000","10000","10011","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["11111","00100","00100","00100","00100","00100","11111"],
 'J':["00111","00010","00010","00010","00010","10010","01100"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","10101","01010"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 'Z':["11111","00001","00010","00100","01000","10000","11111"],
 '0':["01110","10011","10101","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '.':["00000","00000","00000","00000","00000","01100","01100"],
 ',':["00000","00000","00000","00000","01100","00100","01000"],
 '-':["00000","00000","00000","01110","00000","00000","00000"],
 '!':["00100","00100","00100","00100","00100","00000","00100"],
 '>':["01000","00100","00010","00001","00010","00100","01000"],
 '/':["00001","00010","00010","00100","01000","01000","10000"],
 ' ':["00000"]*7,
}
def text_w(t, sc=1, sp=1):
    return len(t) * (5 + sp) * sc - sp * sc
def text(cv, t, x, y, c, sc=1, sp=1, shadow=None, sdx=1, sdy=1):
    if shadow:
        text(cv, t, x + sdx * sc, y + sdy * sc, shadow, sc, sp)
    for k, ch in enumerate(t):
        g = F[ch]
        for j, row in enumerate(g):
            for i, b in enumerate(row):
                if b == '1':
                    cv.rect(x + (k * (5 + sp) + i) * sc, y + j * sc, sc, sc, c)

# ---------- gear ----------
def gear_mask(cx, cy, r_out, r_root, r_hole, teeth, rot, R):
    m = {}
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x + .5 - cx, y + .5 - cy
            d = math.hypot(dx, dy)
            a = math.atan2(dy, dx) - rot
            ph = (a * teeth / (2 * math.pi)) % 1.0
            # trapezoid teeth: full width at root, narrower at tip
            w = 0.5 - 0.12 * max(0.0, (d - r_root) / max(1e-6, r_out - r_root))
            tooth = abs(ph - 0.5) < w / 2 + 0.06
            edge = r_out if tooth else r_root
            m[(x, y)] = (r_hole <= d <= edge)
    return m

def gear(cv, cx, cy, r_out, r_root, r_hole, teeth, rot=0.0, light=None, flat=None):
    R = int(r_out) + 2
    m = gear_mask(cx, cy, r_out, r_root, r_hole, teeth, rot, R)
    inside = lambda x, y: m.get((x, y), False)
    for (x, y), v in m.items():
        if not v: continue
        if flat: cv.set(x, y, flat); continue
        if not inside(x - 1, y - 1) or not inside(x, y - 1) and not inside(x - 1, y):
            c = 'gold'
        elif not inside(x + 1, y + 1) or not inside(x + 1, y) and not inside(x, y + 1):
            c = 'brown'
        elif not inside(x + 2, y + 2):
            c = 'orange'
        else:
            c = 'amber'
        cv.set(x, y, c)
    # concentric groove ring on the face
    rg = (r_root + r_hole) / 2 + 1
    for (x, y), v in m.items():
        if v and abs(math.hypot(x + .5 - cx, y + .5 - cy) - rg) < 0.6 and cv.get(x, y) == 'amber':
            cv.set(x, y, 'orange')

def bg_grid(cv, step, c, c_bg):
    for y in range(cv.h):
        for x in range(cv.w):
            if x % step == 0 or y % step == 0:
                if cv.get(x, y) == c_bg:
                    cv.set(x, y, c)

# =====================================================================
# PROFILE ICON  (80x80 native -> 800x800)
# =====================================================================
def make_icon():
    N = 80
    cv = Canvas(N, N, 'plum')
    # radial vignette via dither
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + .5 - 40, y + .5 - 40) / 56
            if d > 0.55 + 0.35 * BAYER[y % 4][x % 4]:
                cv.set(x, y, 'void')
    for y in range(N):
        for x in range(N):
            if (x % 8 == 4 or y % 8 == 4) and cv.get(x, y) == 'plum':
                cv.set(x, y, 'plum2')
    # sparkle pixels
    for (x, y) in [(13, 17), (66, 14), (63, 64), (16, 62), (70, 40)]:
        cv.set(x, y, 'teal'); cv.set(x - 1, y, 'teal2'); cv.set(x + 1, y, 'teal2')
        cv.set(x, y - 1, 'teal2'); cv.set(x, y + 1, 'teal2')
    # drop shadow of gear
    sh = Canvas(N, N, 'void')
    gear(sh, 42, 42, 29, 23, 0, 10, rot=0.16, flat='plum')
    for y in range(N):
        for x in range(N):
            if sh.get(x, y) == 'plum':
                cv.set(x, y, 'void')
    gear(cv, 40, 40, 29, 23, 13, 10, rot=0.16)
    # hole interior: dark screen with teal "P"
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + .5 - 40, y + .5 - 40)
            if d < 13:
                cv.set(x, y, 'void' if (x + y) % 2 or d > 11.5 else 'plum')
    # P monogram, scale 2 -> 10x14
    text(cv, 'P', 35, 33, 'teal', sc=2, shadow='teal2', sdx=1, sdy=1)
    cv.rect(35, 33, 2, 2, 'cream')   # glint
    return cv

# =====================================================================
# BANNER  (512x288 native -> 2560x1440)
# safe area for all devices: centre 1546x423 => native ~309x85 at (101..410, 101..186)
# =====================================================================
def make_banner():
    W, H = 512, 288
    cv = Canvas(W, H, 'void')
    horizon = 196
    # sky: void -> plum -> mauve -> rose -> orange near horizon
    bands = [('void', 'plum', 0, 70), ('plum', 'plum2', 70, 110), ('plum2', 'mauve', 110, 150),
             ('mauve', 'rose', 150, 178), ('rose', 'orange', 178, horizon)]
    for a, b, y0, y1 in bands:
        cv.dither_v(0, y0, W, y1 - y0, a, b)
    random.seed(7)
    for _ in range(140):
        x, y = random.randrange(W), random.randrange(0, 120)
        cv.set(x, y, random.choice(['cream', 'steel', 'steel2', 'steel2', 'teal2']))
    for (x, y) in [(40, 22), (470, 30), (300, 12), (150, 40)]:
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]:
            cv.set(x + dx, y + dy, 'cream' if (dx, dy) == (0, 0) else 'steel')
    # big pixel sun behind centre, striped (synthwave-ish but warm)
    cx, cy, r = 256, horizon, 70
    for y in range(cy - r, cy):
        for x in range(cx - r, cx + r):
            if math.hypot(x + .5 - cx, y + .5 - cy) < r:
                stripe = (cy - y) < 30 and ((cy - y) % 6) < (1 + (30 - (cy - y)) // 8)
                if stripe: continue
                t = (y - (cy - r)) / r
                cv.set(x, y, 'orange' if t > 0.55 + 0.3 * (BAYER[y % 4][x % 4] - .5) else 'amber')

    # ---------- skyline silhouettes (engineering) ----------
    S = 'void'; S2 = 'plum'
    # LEFT: suspension bridge
    deck = horizon - 10
    for x in range(0, 170): cv.set(x, deck, S); cv.set(x, deck + 1, S)
    for tx in (40, 128):
        cv.rect(tx - 2, deck - 52, 5, 62, S)
        cv.rect(tx - 3, deck - 54, 7, 3, S)
        cv.rect(tx - 2, deck - 30, 5, 2, S2)
    def cable(xa, xb, ya, sag):
        for x in range(xa, xb + 1):
            t = (x - xa) / (xb - xa)
            y = ya + sag * 4 * t * (1 - t)
            cv.set(x, y, S)
            if x % 6 == 0:
                cv.line(x, y, x, deck, S)
    cable(40, 128, deck - 52, 44)
    for x in range(0, 40):
        y = deck - 52 + (40 - x) * 0.9
        cv.set(x, y, S)
        if x % 6 == 0 and y < deck: cv.line(x, y, x, deck, S)
    for x in range(128, 170):
        y = deck - 52 + (x - 128) * 1.1
        if y < deck: cv.set(x, y, S)
        if x % 6 == 0 and y < deck: cv.line(x, y, x, deck, S)
    # wind turbines
    for (tx, th, ang) in [(176, 70, 0.3), (196, 54, 1.2)]:
        cv.rect(tx, horizon - th, 2, th, S)
        hx, hy = tx + 1, horizon - th
        for k in range(3):
            a = ang + k * 2 * math.pi / 3
            cv.line(hx, hy, hx + 18 * math.cos(a), hy + 18 * math.sin(a), S)
            cv.line(hx + 1, hy, hx + 1 + 17 * math.cos(a), hy + 17 * math.sin(a), S)
        cv.rect(hx - 1, hy - 1, 3, 3, S)
    # RIGHT: cooling towers (nuclear) with steam
    def tower(x0, w, h):
        for j in range(h):
            t = j / h
            half = w / 2 * (0.62 + 0.38 * (2 * t - 1) ** 2 * (1 if t > .5 else 1.0))
            yy = horizon - j
            cv.rect(x0 + w / 2 - half, yy, 2 * half, 1, S)
    tower(330, 40, 58); tower(368, 32, 46)
    for (sx, sy) in [(350, horizon - 62), (384, horizon - 50)]:
        for k in range(14):
            r_ = 4 + k * 0.6
            ox = sx + k * 2.2 + 2 * math.sin(k)
            oy = sy - k * 3.2
            for y in range(int(oy - r_), int(oy + r_)):
                for x in range(int(ox - r_), int(ox + r_)):
                    if math.hypot(x - ox, y - oy) < r_ and (x + y) % (2 if k < 7 else 3) == 0:
                        if cv.get(x, y) not in (S,): cv.set(x, y, 'steel2' if k > 4 else 'steel')
    # rocket on pad
    rx = 440
    cv.rect(rx - 14, horizon - 92, 3, 92, S)            # tower
    for y in range(horizon - 92, horizon, 6): cv.line(rx - 14, y, rx - 11, y + 6, S2)
    cv.rect(rx - 4, horizon - 70, 9, 62, S)              # body
    cv.poly([(rx - 4, horizon - 70), (rx + 5, horizon - 70), (rx + .5, horizon - 86)], S)
    cv.poly([(rx - 4, horizon - 20), (rx - 10, horizon - 6), (rx - 4, horizon - 8)], S)
    cv.poly([(rx + 5, horizon - 20), (rx + 11, horizon - 6), (rx + 5, horizon - 8)], S)
    cv.rect(rx - 20, horizon - 6, 42, 6, S)
    cv.rect(rx - 1, horizon - 60, 3, 3, 'amber')         # window light
    # jet in sky (right) and plane trail
    jx, jy = 470, 70
    cv.poly([(jx - 16, jy), (jx + 14, jy - 1), (jx + 18, jy + 1), (jx - 16, jy + 2)], S)
    cv.poly([(jx - 2, jy), (jx + 6, jy), (jx - 6, jy - 10)], S)
    cv.poly([(jx - 2, jy + 2), (jx + 6, jy + 2), (jx - 6, jy + 12)], S)
    cv.poly([(jx - 16, jy), (jx - 12, jy), (jx - 18, jy - 6)], S)
    for x in range(jx - 60, jx - 18):
        if (x // 2) % 3: cv.set(x, jy + 1, 'steel2')
    # small gears on the far left sky edge (cogs floating like moons)
    gear(cv, 30, 50, 10, 8, 3, 8, rot=0.2)
    # skyline filler: low factory blocks so edges aren't empty
    for (x0, w, h) in [(206, 18, 14), (226, 10, 22), (238, 22, 10), (262, 16, 18), (280, 26, 12),
                       (308, 18, 20), (404, 16, 16), (480, 32, 10)]:
        cv.rect(x0, horizon - h, w, h, S)
        for wy in range(horizon - h + 3, horizon - 2, 4):
            for wx in range(x0 + 2, x0 + w - 2, 4):
                if random.random() < .35: cv.set(wx, wy, 'amber')
    cv.rect(226 + 4, horizon - 34, 3, 12, S)   # chimney
    # ---------- ground: blueprint perspective grid ----------
    cv.rect(0, horizon, W, H - horizon, 'void')
    for x in range(W): cv.set(x, horizon, 'orange')
    vx = W / 2
    for k in range(-24, 25):
        xb = vx + k * 26
        cv.line(vx + k * 3, horizon + 1, xb, H - 1, 'plum2')
    y, gap = horizon + 2, 2.0
    while y < H:
        for x in range(W): cv.set(x, int(y), 'grid' if gap > 6 else 'plum2')
        gap *= 1.32; y += gap
    for x in range(W):
        if cv.get(x, horizon + 1) == 'void': cv.set(x, horizon + 1, 'rose')

    # ---------- title plate in the SAFE AREA ----------
    title = 'PIXELENGINEERING'
    sc = 3
    tw = text_w(title, sc)
    tx, ty = (W - tw) // 2, 113
    # plate behind text for legibility
    cv.rect(tx - 10, ty - 8, tw + 20, 7 * sc + 34, 'void')
    for x in range(tx - 10, tx + tw + 10):
        cv.set(x, ty - 8, 'amber'); cv.set(x, ty + 7 * sc + 25, 'amber')
    for y in range(ty - 8, ty + 7 * sc + 26):
        cv.set(tx - 10, y, 'amber'); cv.set(tx + tw + 9, y, 'amber')
    for (px_, py_) in [(tx - 10, ty - 8), (tx + tw + 9, ty - 8), (tx - 10, ty + 7 * sc + 25), (tx + tw + 9, ty + 7 * sc + 25)]:
        cv.set(px_, py_, 'void')
    # two-tone title: PIXEL in teal, ENGINEERING in amber
    text(cv, 'PIXEL', tx, ty, 'teal', sc, shadow='teal2')
    text(cv, 'ENGINEERING', tx + 5 * 6 * sc, ty, 'amber', sc, shadow='brown')
    tag = 'HOW THINGS WORK, ONE PIXEL AT A TIME'
    tw2 = text_w(tag, 1)
    text(cv, tag, (W - tw2) // 2, ty + 7 * sc + 8, 'cream')
    sub = 'NEW EXPLAINERS EVERY WEEK'
    text(cv, sub, (W - text_w(sub)) // 2, ty + 7 * sc + 17, 'steel')
    return cv

if __name__ == '__main__':
    import os
    os.makedirs('out', exist_ok=True)
    icon = make_icon()
    icon.save('out/pixelengineering_icon_800.png', 10)
    banner = make_banner()
    banner.save('out/pixelengineering_banner_2560x1440.png', 5)
