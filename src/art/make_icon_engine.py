"""Isometric low-poly pixel engine icon (raycast boxes -> pixel art)."""
import math, random
import make_brand_v2 as v2
from make_brand import Canvas, BAYER

P = v2.P
P.update({'haz_dk': (178, 124, 14), 'haz_mid': (214, 156, 22)})

# shade sets: (top, +X face, +Y face)
SH = {
    'yellow': ('gold', 'amber', 'haz_dk'),
    'block':  ('steel2', 'steel', 'gun2'),
    'head':   ('steel', 'gun2', 'gun'),
    'pan':    ('gun2', 'gun', 'iron'),
    'rust':   ('rust2', 'rust', 'oil'),
    'pulley': ('rust2', 'rust', 'brown'),
    'paint':  ('paint', 'paint', 'steel2'),
    'dark':   ('gun', 'iron', 'void'),
    'bolt':   ('steel2', 'steel2', 'steel'),
}

# boxes: (x0,y0,z0, x1,y1,z1, shade)  units; +X right-down, +Y left-down, +Z up
B = [
    (2, 3, 0, 14, 11, 2, 'pan'),        # oil pan
    (1, 2, 2, 15, 12, 7, 'block'),      # engine block
    (2, 0, 5, 14, 3, 9, 'head'),        # left head
    (2, 11, 5, 14, 14, 9, 'head'),      # right head
    (2, 3, 7, 14, 11, 11, 'yellow'),    # intake / cover (the "red top" in the ref)
    (4.5, 4.5, 11, 11.5, 9.5, 12, 'dark'),  # filter base
    (5, 5, 12, 11, 9, 14, 'block'),      # air filter
    (6.5, 6.5, 14, 9.5, 7.5, 14.6, 'bolt'),  # filter nut
    # grille slats on the front (+Y) face of the cover
    (4, 11, 8, 5, 11.6, 10, 'paint'),
    (6, 11, 8, 7, 11.6, 10, 'paint'),
    (8, 11, 8, 9, 11.6, 10, 'paint'),
    (10, 11, 8, 11, 11.6, 10, 'paint'),
    # front: timing cover + pulleys on +X end
    (15, 4, 2, 16, 10, 8, 'dark'),
    (16, 5, 4, 17, 8, 7, 'pulley'),
    (16, 8.5, 2.5, 17, 10.5, 4.5, 'pulley'),
    # exhaust headers on the +Y side (visible, left-down)
    (4, 14, 5, 5, 15.5, 7, 'rust'),
    (7, 14, 5, 8, 15.5, 7, 'rust'),
    (10, 14, 5, 11, 15.5, 7, 'rust'),
    (3, 15.5, 3, 13, 16.5, 5, 'rust'),  # collector pipe
    # bolts on the cover top
    (3, 4, 11, 4, 5, 11.4, 'bolt'), (12, 4, 11, 13, 5, 11.4, 'bolt'),
    (3, 9, 11, 4, 10, 11.4, 'bolt'), (12, 9, 11, 13, 10, 11.4, 'bolt'),
    # spark plug leads on the visible head side
    (3, 14, 8.5, 4, 14.6, 9.2, 'dark'), (6, 14, 8.5, 7, 14.6, 9.2, 'dark'),
    (9, 14, 8.5, 10, 14.6, 9.2, 'dark'), (12, 14, 8.5, 13, 14.6, 9.2, 'dark'),
]

A = 2.0  # pixels per unit
def render(N=80, offx=0, offy=0):
    # projection: u=(X-Y)A, w=(X+Y)A/2 - Z*A ; view dir (1,1,1/1)
    def proj(X, Y, Z): return ((X - Y) * A, (X + Y) * A / 2 - Z * A)
    us, ws = [], []
    for b in B:
        for X in (b[0], b[3]):
            for Y in (b[1], b[4]):
                for Z in (b[2], b[5]):
                    u, w = proj(X, Y, Z); us.append(u); ws.append(w)
    cu = (min(us) + max(us)) / 2; cw = (min(ws) + max(ws)) / 2
    D = (1.0, 1.0, 1.0)
    out = {}
    for py in range(N):
        for px in range(N):
            u = px + .5 - N / 2 + cu - offx
            w = py + .5 - N / 2 + cw - offy
            # point on Z=0: X-Y = u/A, X+Y = 2w/A
            X0 = (u / A + 2 * w / A) / 2; Y0 = (2 * w / A - u / A) / 2; Z0 = 0.0
            # direction (1,1,1) keeps u fixed; w: (1+1)/2*A - A = 0 ✓
            best = None
            for bi, b in enumerate(B):
                tn, tf, nf = -1e9, 1e9, None
                for ax, (o, lo, hi) in enumerate([(X0, b[0], b[3]), (Y0, b[1], b[4]), (Z0, b[2], b[5])]):
                    t1, t2 = (lo - o), (hi - o)   # D component = 1
                    lo_t, hi_t = min(t1, t2), max(t1, t2)
                    tn = max(tn, lo_t)
                    if hi_t < tf: tf, nf = hi_t, ax
                if tn <= tf and (best is None or tf > best[0]):
                    best = (tf, bi, nf)
            if best:
                _, bi, ax = best
                top, fx, fy = SH[B[bi][6]]
                out[(px, py)] = (bi, {2: top, 0: fx, 1: fy}[ax])
    def to_px(X, Y, Z):
        u, w = proj(X, Y, Z)
        return (u - cu + offx + N / 2, w - cw + offy + N / 2)
    return out, to_px

def make_icon():
    N = 80
    cv = Canvas(N, N, 'iron')
    for y in range(N):
        for x in range(N):
            if x in (26, 53) or y in (26, 53): cv.set(x, y, 'void')
            elif x in (27, 54) or y in (27, 54): cv.set(x, y, 'gun')
    r = random.Random(3)
    for _ in range(40):
        x, y, L = r.randrange(N), r.randrange(N), r.randrange(3, 10)
        for k in range(L):
            if cv.get(x, min(N - 1, y + k)) == 'iron': cv.set(x, min(N - 1, y + k), 'gun')
    v2.grime(cv, 0, 0, N, N, 'iron', 'oil', 0.08, seed=5)
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + .5 - 40, y + .5 - 40) / 56
            if d > 0.58 + 0.3 * BAYER[y % 4][x % 4]: cv.set(x, y, 'void')
    for (x, y) in [(22, 22), (57, 22), (40, 8), (8, 40), (71, 40)]:
        v2.rivet(cv, x, y)
    # hazard floor plate under the engine (iso diamond), dithered oil shadow
    eng, to_px = render(N, offx=0, offy=-3)
    m = 0.9
    floor = [to_px(1 - m, 0 - m, 0), to_px(17 + m, 0 - m, 0), to_px(17 + m, 16.5 + m, 0), to_px(1 - m, 16.5 + m, 0)]
    fill = Canvas(N, N, 'void'); fill.poly(floor, 'iron')
    inner = [to_px(1 - m + 0.9, -m + 0.9, 0), to_px(17 + m - 0.9, -m + 0.9, 0), to_px(17 + m - 0.9, 16.5 + m - 0.9, 0), to_px(1 - m + 0.9, 16.5 + m - 0.9, 0)]
    fin = Canvas(N, N, 'void'); fin.poly(inner, 'iron')
    for y in range(N):
        for x in range(N):
            if fill.get(x, y) == 'iron':
                if fin.get(x, y) == 'iron':
                    cv.set(x, y, 'oil' if (x + y) % 3 else 'void')
                else:
                    cv.set(x, y, 'amber' if ((x + 2 * y) // 3) % 2 else 'void')
    # silhouette outline
    for (x, y) in list(eng):
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            q = (x + dx, y + dy)
            if q not in eng and 0 <= q[0] < N and 0 <= q[1] < N:
                cv.set(*q, 'void')
    for (x, y), (bi, c) in eng.items():
        cv.set(x, y, c)
    # inner edge darkening between different boxes (crisp low-poly seams)
    for (x, y), (bi, c) in eng.items():
        n = eng.get((x, y - 1))
        if n and n[0] != bi and B[n[0]][6] != B[bi][6] and c not in ('paint',):
            pass
    # wear: chips on yellow, rust drips
    r = random.Random(17)
    for (x, y), (bi, c) in eng.items():
        if B[bi][6] == 'yellow' and r.random() < 0.03:
            cv.set(x, y, r.choice(['rust2', 'gun2', 'haz_dk']))
        if B[bi][6] in ('block', 'head') and r.random() < 0.03:
            cv.set(x, y, 'oil')
    # glowing exhaust tip spark
    return cv, eng

if __name__ == '__main__':
    cv, eng = make_icon()
    cv.save('out/pixelengineering_icon_800.png', 10)
