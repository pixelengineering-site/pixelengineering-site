import math, random
from PIL import Image
import make_icon_engine as ie
P = ie.P
ie.SH.update({'teal': ('teal', 'teal', 'teal2'), 'tealb': ('teal', 'teal', 'teal'),
              'red': ('rust2', 'pulley_mid', 'rust'), 'water': ('teal2', 'teal2', 'teal2'),
              'steam': ('paint', 'steel2', 'steel'), 'conc': ('steel2', 'steel', 'gun2')})
P['pulley_mid'] = (150, 70, 28)

def sprite(boxes, name, N=64, fill=0.84, wear=None, seed=1):
    ie.B[:] = boxes
    ie.A = 1.0
    us, ws = [], []
    for b in boxes:
        for X in (b[0], b[3]):
            for Y in (b[1], b[4]):
                for Z in (b[2], b[5]):
                    us.append(X - Y); ws.append((X + Y) / 2 - Z)
    ext = max(max(us) - min(us), max(ws) - min(ws))
    ie.A = N * fill / ext
    out, _ = ie.render(N, 0, 0)
    img = Image.new('RGBA', (N, N), (0, 0, 0, 0)); px = img.load()
    for (x, y), (bi, c) in out.items():
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            q = (x + dx, y + dy)
            if q not in out and 0 <= q[0] < N and 0 <= q[1] < N: px[q] = P['void'] + (255,)
    r = random.Random(seed)
    for (x, y), (bi, c) in out.items():
        col = c
        if wear and boxes[bi][6] in wear and r.random() < 0.05: col = r.choice(['rust2', 'gun2', 'oil'])
        px[x, y] = P[col] + (255,)
    img.save(f'site/assets/cart_{name}.png', optimize=True)
    return img

icons = {}
# MECHANICAL: upright gear facing +X (plane Y-Z), thickness along X
def gearbox(y0, z0, y1, z1, kind='yellow'): return (0, y0, z0, 3, y1, z1, kind)
c0 = 8; g = [(-1, -1, -0.3, 5, 17, 0, 'pan'), (0.8, 5, 0, 2.2, 11, 0.6, 'block')]
g += [gearbox(4, 2.5, 12, 13.5), gearbox(2.5, 4, 13.5, 12)]              # octagon body
g += [gearbox(6.6, 0.6, 9.4, 2.5), gearbox(6.6, 13.5, 9.4, 15.4), gearbox(0.6, 6.6, 2.5, 9.4), gearbox(13.5, 6.6, 15.4, 9.4)]  # N S E W teeth
for (yy, zz) in [(2.1, 2.1), (11.9, 2.1), (2.1, 11.9), (11.9, 11.9)]:     # diagonal teeth
    g.append(gearbox(yy - 0.1, zz - 0.1, yy + 2.1, zz + 2.1))
g += [(3, 5.6, 5.6, 3.8, 10.4, 10.4, 'block'), (3.8, 7, 7, 3.9, 9, 9, 'dark')]  # hub + axle hole
icons['mech'] = sprite(g, 'mech', wear={'yellow'})
# AUTOMOTIVE: low-poly teal car
c = [(0, 1, 1.4, 14, 7, 4.4, 'teal'), (3.5, 1.6, 4.4, 10, 6.4, 7.4, 'teal'),
     (4.3, 6.4, 5, 6.5, 6.6, 6.9, 'dark'), (7.1, 6.4, 5, 9.3, 6.6, 6.9, 'dark'), (10, 2.2, 5, 10.2, 5.8, 6.9, 'dark'),
     (1.8, 0.6, 0, 5, 7.4, 3, 'dark'), (9.4, 0.6, 0, 12.6, 7.4, 3, 'dark'),
     (2.9, 7.4, 1, 3.9, 7.6, 2, 'bolt'), (10.5, 7.4, 1, 11.5, 7.6, 2, 'bolt'),
     (14, 1.5, 3, 14.3, 2.9, 3.9, 'paint'), (14, 5.1, 3, 14.3, 6.5, 3.9, 'paint'), (14, 1, 1.4, 14.6, 7, 2.2, 'block'),
     (0, 7, 3.2, 14, 7.1, 3.6, 'yellow')]
icons['auto'] = sprite(c, 'auto')
# AEROSPACE: jet
j = [(0, 3, 3, 15, 5, 5, 'block'), (15, 3.4, 3.3, 18, 4.6, 4.6, 'block'), (18, 3.8, 3.7, 19, 4.2, 4.2, 'dark'),
     (11, 3.3, 5, 14, 4.7, 6, 'tealb'),
     (6, -4, 3.8, 9, 12, 4.4, 'head'), (8.5, -1, 3.8, 11, 9, 4.4, 'head'),
     (0, 3.7, 5, 2.8, 4.3, 9, 'head'), (0, 3.7, 8, 1.5, 4.3, 9, 'yellow'), (0, 1, 4, 2.8, 7, 4.5, 'head'),
     (6, -4, 3.8, 7, -3, 4.5, 'yellow'), (6, 11, 3.8, 7, 12, 4.5, 'yellow'), (-0.6, 3.4, 3.4, 0, 4.6, 4.6, 'glowbox')]
ie.SH['glowbox'] = ('gold', 'glow', 'orange')
icons['aero'] = sprite(j, 'aero')
# NUCLEAR: cooling tower with steam + reactor building
t = [(-1, -1, -0.4, 17, 11, 0, 'pan')]
for k in range(12):
    w = 2.6 + 2.2 * ((k - 8) / 8) ** 2
    t.append((5 - w, 5 - w, k, 5 + w, 5 + w, k + 1, 'conc'))
t[-1] = t[-1][:6] + ('yellow',)
t += [(3.5, 3.5, 12, 6.5, 6.5, 14, 'steam'), (4.6, 2.6, 13.6, 7.6, 5.6, 16, 'steam'), (2.6, 4.6, 15, 5.2, 7.2, 17.2, 'steam'), (5, 4, 16.5, 7, 6, 18.2, 'steam'),
      (10.5, 2, 0, 15.5, 7, 3.5, 'conc'), (11.2, 2.7, 3.5, 14.8, 6.3, 4.8, 'steam'), (11.9, 3.4, 4.8, 14.1, 5.6, 5.6, 'steam'), (12, 7, 1, 13, 7.2, 2.6, 'yellow')]
icons['nuke'] = sprite(t, 'nuke')
# CIVIL: red suspension bridge over water
br = [(-1, -1, -0.5, 21, 9, 0, 'water'), (0, 3, 3, 20, 6, 4, 'red')]
for tx in (4, 14.5):
    br += [(tx, 2.5, 0, tx + 1.5, 3.3, 11, 'red'), (tx, 5.7, 0, tx + 1.5, 6.5, 11, 'red'), (tx, 2.5, 9.5, tx + 1.5, 6.5, 10.5, 'red'), (tx, 2.5, 6, tx + 1.5, 6.5, 6.8, 'red')]
x = 5.5
while x < 14.5:
    z = 4.4 + 6.0 * ((x + 0.37 - 10) / 4.5) ** 2
    br.append((x, 6.1, z, x + 0.75, 6.5, z + 0.6, 'dark'))
    if int(x * 4) % 6 == 0 and z > 4.8: br.append((x + 0.25, 6.2, 4, x + 0.45, 6.4, z, 'dark'))
    x += 0.75
for x0, x1, zA, zB in [(0, 4, 4.4, 10.6), (16, 20, 10.6, 4.4)]:
    x = x0
    while x < x1:
        z = zA + (zB - zA) * (x - x0) / (x1 - x0)
        br.append((x, 6.1, z, x + 0.75, 6.5, z + 0.6, 'dark')); x += 0.75
icons['civil'] = sprite(br, 'civil')
# CODE: CRT computer with prompt + keyboard
cd = [(3, 3, 0, 9, 8, 1, 'head'), (5, 4.5, 1, 7, 6.5, 2, 'head'), (1, 1.5, 2, 11, 8, 10, 'block'),
      (2, 8, 3.4, 10, 8.3, 9, 'dark'),
      (3, 8.3, 7.2, 3.6, 8.45, 7.8, 'tealb'), (3.6, 8.3, 6.6, 4.2, 8.45, 7.2, 'tealb'), (3, 8.3, 6.0, 3.6, 8.45, 6.6, 'tealb'),
      (4.8, 8.3, 6.0, 6.8, 8.45, 6.5, 'tealb'), (3, 8.3, 4.6, 8.2, 8.45, 5.0, 'teal'),
      (1, 10, 0, 11, 13.5, 0.9, 'head'), (1.6, 10.6, 0.9, 10.4, 12.9, 1.15, 'bolt'), (11, 3, 1, 11.4, 5, 9, 'yellow')]
icons['code'] = sprite(cd, 'code')

# preview on cream labels
sheet = Image.new('RGB', (6 * 140, 150), (17, 16, 14))
for i, k in enumerate(['mech', 'auto', 'aero', 'nuke', 'civil', 'code']):
    lab = Image.new('RGB', (128, 128), (226, 216, 194))
    im = icons[k].resize((128, 128), Image.NEAREST); lab.paste(im, (0, 0), im)
    sheet.paste(lab, (i * 140 + 6, 11))
sheet.save('carts_preview.png')
