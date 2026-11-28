"""PIXELENGINEERING brand v2: grounded, grimy industrial palette."""
import math, random
import make_brand as mb
from make_brand import Canvas, text, text_w, gear, BAYER

P = mb.PAL
P.clear()
P.update({
    'void':   (17, 16, 14),    # soot
    'iron':   (38, 36, 32),
    'gun':    (56, 54, 49),    # gunmetal
    'gun2':   (74, 72, 66),
    'steel':  (112, 110, 101),
    'steel2': (150, 147, 136),
    'smog1':  (58, 48, 38),
    'smog2':  (92, 70, 50),
    'smog3':  (138, 94, 56),
    'rust':   (122, 56, 24),
    'rust2':  (176, 86, 34),
    'orange': (206, 112, 40),  # used by gear shading
    'amber':  (234, 176, 30),  # hazard yellow
    'gold':   (255, 218, 104),
    'brown':  (118, 74, 14),
    'oil':    (44, 34, 24),
    'paint':  (226, 216, 194),
    'teal':   (96, 166, 136),  # patina
    'teal2':  (46, 94, 78),
    'glow':   (255, 150, 50),
})

def grime(cv, x0, y0, w, h, base, dirt, p=0.06, seed=1):
    r = random.Random(seed)
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if cv.get(x, y) == base and r.random() < p:
                cv.set(x, y, dirt)

def rivet(cv, x, y):
    cv.set(x, y, 'steel2'); cv.set(x + 1, y, 'steel'); cv.set(x, y + 1, 'steel')
    cv.set(x + 1, y + 1, 'iron')

def hazard_strip(cv, x0, y0, w, h, phase=0):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            k = (x + (y - y0) + phase) % 12
            cv.set(x, y, 'amber' if k < 6 else 'void')
    # worn paint chips
    r = random.Random(x0 * 7 + y0)
    for _ in range(w * h // 18):
        x, y = x0 + r.randrange(w), y0 + r.randrange(h)
        cv.set(x, y, r.choice(['rust', 'gun', 'brown']))

def worn_gear(cv, cx, cy, ro, rr, rh, n, rot, seed):
    gear(cv, cx, cy, ro, rr, rh, n, rot=rot)
    r = random.Random(seed)
    R = int(ro) + 1
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            c = cv.get(x, y) if 0 <= x < cv.w and 0 <= y < cv.h else None
            if c in ('amber', 'orange') and r.random() < 0.07:
                cv.set(x, y, r.choice(['rust2', 'brown', 'rust2', 'gun2']))

# =====================================================================
def make_icon():
    N = 80
    cv = Canvas(N, N, 'iron')
    # steel plate panels with seams
    for y in range(N):
        for x in range(N):
            if x in (26, 53) or y in (26, 53):
                cv.set(x, y, 'void')
            elif x in (27, 54) or y in (27, 54):
                cv.set(x, y, 'gun')
    # vertical brushed streaks + oil grime
    r = random.Random(3)
    for _ in range(40):
        x = r.randrange(N); y = r.randrange(N); L = r.randrange(3, 10)
        for k in range(L):
            if cv.get(x, min(N - 1, y + k)) == 'iron': cv.set(x, min(N - 1, y + k), 'gun')
    grime(cv, 0, 0, N, N, 'iron', 'oil', 0.08, seed=5)
    # vignette (soot) via dither
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + .5 - 40, y + .5 - 40) / 56
            if d > 0.58 + 0.3 * BAYER[y % 4][x % 4]:
                cv.set(x, y, 'void')
    # rivets on panel crossings (inside circle crop)
    for (x, y) in [(22, 22), (57, 22), (22, 57), (57, 57), (40, 8), (8, 40), (71, 40), (40, 71)]:
        rivet(cv, x, y)
    # gear drop shadow
    sh = Canvas(N, N, 'void')
    gear(sh, 42, 43, 29, 23, 0, 10, rot=0.16, flat='iron')
    for y in range(N):
        for x in range(N):
            if sh.get(x, y) == 'iron': cv.set(x, y, 'void')
    worn_gear(cv, 40, 40, 29, 23, 13, 10, 0.16, seed=11)
    # hub: dark recess with hazard ring
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + .5 - 40, y + .5 - 40)
            if d < 13:
                a = math.atan2(y + .5 - 40, x + .5 - 40)
                if d > 11.3:
                    cv.set(x, y, 'amber' if int((a + math.pi) / (2 * math.pi) * 16) % 2 else 'void')
                else:
                    cv.set(x, y, 'iron' if (x + y) % 2 else 'void')
    text(cv, 'P', 35, 33, 'teal', sc=2, shadow='teal2')
    cv.rect(35, 33, 2, 2, 'paint')
    # scratches/chips on the P
    cv.set(38, 41, 'teal2'); cv.set(42, 36, 'teal2')
    return cv

# =====================================================================
def make_banner(sign=True):
    W, H = 512, 288
    cv = Canvas(W, H, 'void')
    horizon = 200
    # smoggy industrial dusk
    for a, b, y0, y1 in [('void', 'iron', 0, 60), ('iron', 'smog1', 60, 115),
                         ('smog1', 'smog2', 115, 160), ('smog2', 'smog3', 160, 190),
                         ('smog3', 'rust2', 190, horizon)]:
        cv.dither_v(0, y0, W, y1 - y0, a, b)
    rnd = random.Random(7)
    for _ in range(35):   # few dim stars through the smog
        cv.set(rnd.randrange(W), rnd.randrange(0, 55), rnd.choice(['gun2', 'steel', 'gun2']))
    # hazy low sun, half eaten by smog
    cx, cy, rad = 300, horizon - 6, 40
    for y in range(cy - rad, cy + 1):
        for x in range(cx - rad, cx + rad):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if d < rad:
                fog = (cy - y) / rad
                if BAYER[y % 4][x % 4] > 0.15 + 0.75 * fog * 0.9:
                    cv.set(x, y, 'glow' if d < rad - 6 else 'orange')
    # drifting smog bands
    for (yb, ph) in [(120, 0), (146, 9), (172, 3)]:
        for x in range(W):
            yy = yb + int(3 * math.sin((x + ph * 13) / 37))
            for k in range(3):
                if (x + k) % 3 != 0: continue
                cv.set(x, yy + k, 'smog2' if yb < 150 else 'smog3')

    S, S2 = 'void', 'iron'
    deck = horizon - 10
    # --- truss bridge (left) ---
    cv.rect(0, deck, 170, 3, S)
    for i, x0 in enumerate(range(0, 168, 14)):
        top = deck - 26
        cv.line(x0, deck, x0 + 7, top, S); cv.line(x0 + 7, top, x0 + 14, deck, S)
    cv.rect(0, deck - 27, 170, 2, S)
    for px_ in (20, 90, 160):
        cv.rect(px_ - 3, deck + 3, 7, horizon - deck - 3, S)
    # --- tower crane ---
    cx0 = 196
    cv.rect(cx0, horizon - 104, 4, 104, S)
    for y in range(horizon - 104, horizon, 6):
        cv.line(cx0, y, cx0 + 3, y + 6, S2)
    cv.rect(cx0 - 46, horizon - 106, 86, 3, S)     # jib
    cv.line(cx0 + 2, horizon - 116, cx0 - 44, horizon - 105, S)
    cv.line(cx0 + 2, horizon - 116, cx0 + 38, horizon - 105, S)
    cv.rect(cx0 + 1, horizon - 118, 2, 14, S)
    cv.rect(cx0 + 26, horizon - 103, 10, 8, S)     # counterweight
    cv.line(cx0 - 30, horizon - 103, cx0 - 30, horizon - 60, S)  # cable
    cv.rect(cx0 - 36, horizon - 60, 12, 6, S)      # load (girder)
    cv.set(cx0 + 2, horizon - 119, 'rust2')       # warning lamp
    # --- factory with saw-tooth roof + smokestacks ---
    fx = 222
    cv.rect(fx, horizon - 26, 84, 26, S)
    for k in range(6):
        x = fx + k * 14
        cv.poly([(x, horizon - 26), (x + 14, horizon - 26), (x + 14, horizon - 38)], S)
    for (sx, sh_) in [(250, 64), (264, 56)]:
        cv.rect(sx, horizon - sh_, 6, sh_, S)
        cv.rect(sx - 1, horizon - sh_, 8, 2, S)
        for k in range(16):  # soot plume blowing right
            r_ = 3 + k * 0.7
            ox, oy = sx + 3 + k * 3.2, horizon - sh_ - 3 - k * 2.0 + 2 * math.sin(k * .8)
            for y in range(int(oy - r_), int(oy + r_)):
                for x in range(int(ox - r_), int(ox + r_)):
                    if math.hypot(x - ox, y - oy) < r_ and (x * 3 + y) % (2 if k < 6 else 3) == 0:
                        if cv.get(x, y) != S: cv.set(x, y, 'iron' if k < 8 else 'smog1')
    for wy in range(horizon - 20, horizon - 4, 5):
        for wx in range(fx + 4, fx + 80, 6):
            if rnd.random() < .45: cv.set(wx, wy, 'glow'); cv.set(wx + 1, wy, 'amber')
    # --- cooling towers ---
    def tower(x0, w, h):
        for j in range(h):
            t = j / h
            half = w / 2 * (0.6 + 0.4 * (2 * t - 1) ** 2)
            cv.rect(x0 + w / 2 - half, horizon - j, 2 * half, 1, S)
    tower(334, 40, 58); tower(372, 32, 46)
    for (sx, sy) in [(354, horizon - 62), (388, horizon - 50)]:
        for k in range(12):
            r_ = 4 + k * 0.7
            ox, oy = sx + k * 1.6, sy - k * 3.0
            for y in range(int(oy - r_), int(oy + r_)):
                for x in range(int(ox - r_), int(ox + r_)):
                    if math.hypot(x - ox, y - oy) < r_ and (x + y) % 2 == 0 and cv.get(x, y) != S:
                        cv.set(x, y, 'steel' if k < 5 else 'gun2')
    # --- rocket on gantry ---
    rx = 446
    cv.rect(rx - 15, horizon - 96, 4, 96, S)
    for y in range(horizon - 96, horizon, 6): cv.line(rx - 15, y, rx - 12, y + 6, S2)
    cv.rect(rx - 4, horizon - 72, 9, 64, S)
    cv.poly([(rx - 4, horizon - 72), (rx + 5, horizon - 72), (rx + .5, horizon - 88)], S)
    cv.poly([(rx - 4, horizon - 20), (rx - 10, horizon - 6), (rx - 4, horizon - 8)], S)
    cv.poly([(rx + 5, horizon - 20), (rx + 11, horizon - 6), (rx + 5, horizon - 8)], S)
    cv.rect(rx - 22, horizon - 6, 46, 6, S)
    cv.set(rx - 13, horizon - 97, 'rust2')
    # --- jet ---
    jx, jy = 474, 72
    cv.poly([(jx - 16, jy), (jx + 14, jy - 1), (jx + 18, jy + 1), (jx - 16, jy + 2)], S)
    cv.poly([(jx - 2, jy), (jx + 6, jy), (jx - 6, jy - 10)], S)
    cv.poly([(jx - 2, jy + 2), (jx + 6, jy + 2), (jx - 6, jy + 12)], S)
    cv.poly([(jx - 16, jy), (jx - 12, jy), (jx - 18, jy - 6)], S)
    # --- pylons + power lines (right edge) ---
    for (px_, ph) in [(488, 60), (420, 40)]:
        cv.line(px_, horizon, px_ + 6, horizon - ph, S); cv.line(px_ + 12, horizon, px_ + 6, horizon - ph, S)
        cv.rect(px_ - 1, horizon - ph + 8, 15, 1, S)
    for x in range(400, W):
        t = (x - 400) / 112
        cv.set(x, int(horizon - 32 + 10 * 4 * t * (1 - t) * 0.6 - 14 * t), S)
    worn_gear(cv, 34, 46, 10, 8, 3, 8, 0.2, seed=3)
    # --- ground: oily concrete yard + rail track + hazard edge ---
    cv.rect(0, horizon, W, H - horizon, 'iron')
    grime(cv, 0, horizon, W, H - horizon, 'iron', 'gun', 0.10, seed=9)
    grime(cv, 0, horizon, W, H - horizon, 'iron', 'oil', 0.12, seed=10)
    hazard_strip(cv, 0, horizon, W, 4)
    for x in range(W): cv.set(x, horizon + 4, 'void')
    # expansion joints in perspective
    vx = W / 2
    for k in range(-14, 15):
        cv.line(vx + k * 6, horizon + 5, vx + k * 46, H - 1, 'void')
    y, gap = horizon + 7, 3.0
    while y < H:
        for x in range(W): cv.set(x, int(y), 'void')
        gap *= 1.45; y += gap
    yy, g = horizon + 8, 3.0
    while yy < H:
        t = (yy - horizon) / (H - horizon)
        hw = 10 + 66 * t
        cv.rect(vx - hw, yy, 2 * hw, max(1, int(g / 3)), 'rust')
        g *= 1.3; yy += g
    # rails
    for k, off in enumerate((-1, 1)):
        cv.line(vx + off * 10, horizon + 5, vx + off * 70, H - 1, 'steel2')
        cv.line(vx + off * 10 + off, horizon + 5, vx + off * 70 + off * 2, H - 1, 'steel')
    # oil puddles
    for (px_, py_, rw) in [(90, 236, 22), (420, 252, 30), (180, 268, 18)]:
        for y in range(py_ - 3, py_ + 4):
            for x in range(px_ - rw, px_ + rw):
                if ((x - px_) / rw) ** 2 + ((y - py_) / 3.5) ** 2 < 1:
                    cv.set(x, y, 'smog3' if (y == py_ - 2 and abs(x - px_ + rw // 3) < rw // 4) else 'oil')

    if not sign:
        return cv
    # --- riveted steel sign in safe area ---
    title, sc = 'PIXELENGINEERING', 3
    tw = text_w(title, sc)
    tx, ty = (W - tw) // 2, 114
    bx0, by0, bw, bh = tx - 12, ty - 12, tw + 24, 7 * sc + 31
    cv.rect(bx0 + 2, by0 + 2, bw, bh, 'void')           # shadow
    cv.rect(bx0, by0, bw, bh, 'gun')
    for x in range(bx0, bx0 + bw): cv.set(x, by0, 'steel'); cv.set(x, by0 + bh - 1, 'iron')
    for y in range(by0, by0 + bh): cv.set(bx0, y, 'steel'); cv.set(bx0 + bw - 1, y, 'iron')
    grime(cv, bx0 + 1, by0 + 1, bw - 2, bh - 2, 'gun', 'gun2', 0.05, seed=21)
    grime(cv, bx0 + 1, by0 + 1, bw - 2, bh - 2, 'gun', 'iron', 0.05, seed=22)
    # rust streaks dripping from rivets
    for rx_ in range(bx0 + 4, bx0 + bw - 4, 22):
        rivet(cv, rx_, by0 + 2); rivet(cv, rx_, by0 + bh - 4)
        for k in range(rnd.randrange(2, 7)):
            if cv.get(rx_, by0 + 4 + k) in ('gun', 'gun2', 'iron'): cv.set(rx_, by0 + 4 + k, 'rust')
    hazard_strip(cv, bx0 + 1, by0 + 5, bw - 2, 3, phase=2)
    text(cv, 'PIXEL', tx, ty, 'teal', sc, shadow='void')
    text(cv, 'ENGINEERING', tx + 5 * 6 * sc, ty, 'amber', sc, shadow='void')
    # worn paint chips on lettering
    r2 = random.Random(31)
    for y in range(ty, ty + 7 * sc):
        for x in range(tx, tx + tw):
            if cv.get(x, y) in ('teal', 'amber') and r2.random() < 0.05:
                cv.set(x, y, 'gun2')
    tag = 'HOW THINGS WORK, ONE PIXEL AT A TIME'
    text(cv, tag, (W - text_w(tag)) // 2, ty + 7 * sc + 6, 'paint')
    return cv

if __name__ == '__main__':
    make_icon().save('out/pixelengineering_icon_800.png', 10)
    make_banner().save('out/pixelengineering_banner_2560x1440.png', 5)
