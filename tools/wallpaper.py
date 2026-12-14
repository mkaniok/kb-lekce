"""Generates the pixel-art figures and palm for the wallpapers in index.html.

Usage: python wallpaper.py path/to/index.html [--print NAME]
Rewrites `const FIGS={...};` and `const PALM=[...];` in the page.
Letters: o outline, s skin, l skin light, d skin shade, h hair, k/K kettlebell,
p/P suit and its shade, w suit stripe, b headband, r lips.
"""
import math, re, sys

W, H = 64, 118
g = []

def new():
    global g
    g = [['.'] * W for _ in range(H)]

def put(x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c

def ellipse(cx, cy, rx, ry, c='s', shade=True):
    for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            nx, ny = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            d = nx * nx + ny * ny
            if d <= 1:
                col = c
                if shade and c == 's':
                    if d > .5 and (nx * .6 + ny) > .55: col = 'd'
                    elif d < .45 and (nx * .7 + ny) < -.35: col = 'l'
                put(x, y, col)

def capsule(x1, y1, x2, y2, r1, r2=None, c='s', shade=True):
    r2 = r1 if r2 is None else r2
    vx, vy = x2 - x1, y2 - y1
    L2 = vx * vx + vy * vy or 1e-6
    L = math.sqrt(L2)
    nxn, nyn = -vy / L, vx / L
    rmax = max(r1, r2) + 1
    for y in range(int(min(y1, y2) - rmax), int(max(y1, y2) + rmax) + 1):
        for x in range(int(min(x1, x2) - rmax), int(max(x1, x2) + rmax) + 1):
            px, py = x + .5 - x1, y + .5 - y1
            t = max(0, min(1, (px * vx + py * vy) / L2))
            r = r1 + (r2 - r1) * t
            dx, dy = px - t * vx, py - t * vy
            if dx * dx + dy * dy <= r * r:
                col = c
                if shade and c == 's':
                    side = (dx * nxn + dy * nyn) / r
                    if side > .5: col = 'd'
                    elif side < -.45: col = 'l'
                put(x, y, col)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(W):
            px, py = x + .5, y + .5
            inside = False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside: put(x, y, c)

def line(pts, c):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        for i in range(n + 1):
            t = i / n
            put(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, c)

def kb_bell(cx, cy):
    ellipse(cx, cy, 7.5, 6, 'k', False)
    line([(cx - 5, cy - 3.5), (cx - 3, cy - 5.5), (cx + 3, cy - 5.5)], 'K')
    ellipse(cx - 2.5, cy - 1.5, 1.6, 1.4, 'K', False)

def kb_handle(x0, y0, w=7, h=5):
    x0, y0 = int(round(x0)), int(round(y0))
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + h):
            put(x, y, '.' if (x0 + 2 <= x <= x0 + w - 3 and y0 + 1 <= y <= y0 + h - 2) else 'k')

def outline():
    global g
    out = [row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] in 'sldhpPwbr':
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < W and 0 <= yy < H) or g[yy][xx] == '.':
                        out[y][x] = 'o'; break
    g = out

def figure(sex='m', pose='overhead_flex', suit='trunks', stripes=False, hair='short',
           mustache=False, headband=False):
    new()
    F = sex == 'f'
    m = .8 if F else 1.0
    SL, SR = ((17, 41), (47, 41)) if F else ((14, 40), (50, 40))

    # long hair behind head and shoulders
    if F and hair == 'long':
        ellipse(32, 20, 10.5, 11, 'h', False)
        poly([(22, 18), (42, 18), (44, 37), (20, 37)], 'h')

    # legs, bare feet
    for s in (-1, 1):
        cx = 32 + s * (8 if F else 7.5)
        ellipse(cx + s * 1, 99, 5.5 * (.88 if F else 1), 9)
        capsule(cx, 100, cx - s * .5, 109, 3.6 * (.9 if F else 1), 2.8)
        ellipse(cx + s * 1.2, 82, 7.8 * (.88 if F else 1), 13)
        ellipse(cx - s * 2.5, 89, 4.5 * m, 6)
        ellipse(cx, 96, 3.3, 2.4, 'l', False)
        ellipse(cx + s * .8, 110.5, 4.3, 2, 's', False)
        if not F: line([(cx + s * 1, 74), (cx - s * 1, 92)], 'd')

    # torso
    if F:
        poly([(16, 40), (48, 40), (45, 50), (40, 58), (39, 62), (45, 69), (19, 69), (25, 62), (24, 58), (19, 50)], 's')
    else:
        poly([(13, 40), (51, 40), (48, 52), (42, 62), (40, 67), (24, 67), (22, 62), (16, 52)], 's')
        poly([(15, 47), (19, 47), (23, 62), (21, 62)], 'd')
        poly([(49, 47), (45, 47), (41, 62), (43, 62)], 'd')
    for i in range(3):
        line([(20 + i, 50 + i * 3), (22 + i, 52 + i * 3)], 'd')
        line([(44 - i, 50 + i * 3), (42 - i, 52 + i * 3)], 'd')
    for r in range(3):
        for s in (-1, 1):
            ellipse(32 + s * 3 * (.9 if F else 1), 51.5 + r * 4.5, 2.6 * (.9 if F else 1), 2, 's', True)
    line([(32, 49), (32, 64)], 'd')
    line([(25, 60), (29, 66)], 'd'); line([(39, 60), (35, 66)], 'd')
    if F:
        ellipse(26.5, 44.5, 5.8, 4.4); ellipse(37.5, 44.5, 5.8, 4.4)
        poly([(22, 40), (28, 33), (36, 33), (42, 40)], 's')
        capsule(32, 26, 32, 35, 4, 4.6)
    else:
        ellipse(25, 43, 9, 5.5); ellipse(39, 43, 9, 5.5)
        line([(32, 39), (32, 47)], 'd')
        poly([(20, 38), (27, 31), (37, 31), (44, 38)], 's')
        capsule(32, 26, 32, 35, 5.5, 6.5)
        line([(28, 33), (31, 37)], 'd'); line([(36, 33), (33, 37)], 'd')

    # swimwear
    if suit == 'trunks':
        poly([(19, 66), (45, 66), (47, 80), (34, 81), (32, 76), (30, 81), (17, 80)], 'p')
        if stripes:
            for y in (70, 74, 78): line([(17, y), (47, y)], 'w')
            poly([(31, 76), (33, 76), (34, 82), (30, 82)], '.')
        line([(32, 70), (32, 76)], 'P')
        line([(19, 66), (45, 66)], 'P')
    elif suit == 'onepiece':
        poly([(20, 41), (26, 41), (32, 47), (38, 41), (44, 41), (44, 50), (40, 58), (39, 62), (45, 68),
              (36, 75), (32, 78), (28, 75), (19, 68), (25, 62), (24, 58), (20, 50)], 'p')
        line([(21, 41), (22, 34)], 'p'); line([(43, 41), (42, 34)], 'p')
        line([(22, 46), (25, 49), (30, 49)], 'P'); line([(42, 46), (39, 49), (34, 49)], 'P')
        if stripes:
            line([(21, 52), (27, 72)], 'w'); line([(43, 52), (37, 72)], 'w')
    elif suit == 'bikini':
        ellipse(26.5, 45, 4.8, 3.4, 'p', False); ellipse(37.5, 45, 4.8, 3.4, 'p', False)
        line([(31, 45), (33, 45)], 'p')
        line([(23, 42), (28, 35)], 'p'); line([(41, 42), (36, 35)], 'p')
        poly([(20, 66), (44, 66), (41, 72), (34, 77), (30, 77), (23, 72)], 'p')
        line([(20, 66), (44, 66)], 'P')
        if stripes: line([(22, 68), (42, 68)], 'w')

    def delts():
        ellipse(SL[0] + 1, SL[1] - 1, 6.5 * m, 6 * m)
        ellipse(SR[0] - 1, SR[1] - 1, 6.5 * m, 6 * m)

    def overhead_left():
        dx = SL[0] - 14
        capsule(14 + dx, 40, 9 + dx, 28, 5.5 * m, 4.8 * m)
        ellipse(10 + dx, 31, 4.5 * m, 6)
        capsule(9 + dx, 28, 9 + dx, 17, 4.2 * m, 3.4 * m)
        kb_bell(9 + dx, 5.5)
        kb_handle(6 + dx, 10)
        ellipse(9 + dx, 16, 3.6 * (.9 if F else 1), 3.2)

    if pose == 'overhead_flex':
        overhead_left()
        dx = SR[0] - 50
        capsule(50 + dx, 40, 58 + dx, 34, 5.5 * m, 5 * m)
        ellipse(53.5 + dx, 32.5, 7 * m, 5.8 * m)
        capsule(58 + dx, 34, 57 + dx, 20, 5 * m, 4 * m)
        ellipse(57 + dx, 15.5, 5 * (.85 if F else 1), 4.6 * (.85 if F else 1), 's', False)
        ellipse(58.5 + dx, 13.5, 2.2, 1.8, 'l', False)
        for fy in (13, 15, 17): line([(54 + dx, fy), (57 + dx, fy)], 'd')
        ellipse(53.2 + dx, 17, 1.9, 2.4)
        line([(54 + dx, 20), (60 + dx, 20)], 'd')
        delts()
    elif pose == 'press_hip':
        overhead_left()
        ex, ey = SR[0] + 7, 53
        capsule(SR[0], SR[1], ex, ey, 5.5 * m, 4.8 * m)
        capsule(ex, ey, SR[0] - 3, 64, 4.2 * m, 3.6 * m)
        ellipse(SR[0] - 4, 64.5, 3.2, 3)
        delts()
    elif pose == 'goblet':
        for s, S in ((-1, SL), (1, SR)):
            ex = S[0] - s * 2
            capsule(S[0], S[1], ex, 57, 5.5 * m, 5 * m)
            ellipse(S[0] - s * 1, 48, 4.8 * m, 6 * m)
            capsule(ex, 57, 32 + s * 5, 47, 4.6 * m, 3.8 * m)
        delts()
        kb_bell(32, 54)
        kb_handle(26, 42, 13, 6)
        ellipse(27, 46, 3.3, 3); ellipse(37, 46, 3.3, 3)
    elif pose == 'farmer':
        for s, S in ((-1, SL), (1, SR)):
            ex = S[0] + s * 2
            capsule(S[0], S[1], ex, 56, 5.5 * m, 5 * m)
            ellipse(S[0] + s * 1, 48, 4.8 * m, 6 * m)
            hx = ex - s * 1
            capsule(ex, 56, hx, 70, 4.6 * m, 3.8 * m)
            kb_handle(hx - 3, 72, 7, 5)
            kb_bell(hx, 82)
            ellipse(hx, 72, 3.3, 3.2)
        delts()

    # head
    if F:
        ellipse(32, 20, 6.6, 8, 's', False)
        for y in range(9, 16):
            for x in range(23, 42):
                nx, ny = (x + .5 - 32) / 7.6, (y + .5 - 19.5) / 9
                if nx * nx + ny * ny <= 1 and (y < 14 or abs(x + .5 - 32) > 5.5):
                    put(x, y, 'h')
        if headband: line([(25, 14), (39, 14)], 'b'); line([(25, 15), (39, 15)], 'b')
        for x in (29, 30, 34, 35): put(x, 19, 'o')
        put(28, 18, 'o'); put(36, 18, 'o')
        put(32, 22, 'd')
        line([(30, 25), (34, 25)], 'r'); put(29, 24, 'r'); put(35, 24, 'r')
    else:
        ellipse(32, 20, 7, 8.5, 's', False)
        for x in range(24, 41):
            for y in range(10, 17):
                nx, ny = (x + .5 - 32) / 7.3, (y + .5 - 19) / 8.5
                if nx * nx + ny * ny <= 1 and (y < 15 or abs(x + .5 - 32) > 6):
                    put(x, y, 'h')
        if headband: line([(25, 15), (39, 15)], 'b')
        for x in (24, 39): put(x, 21, 's'); put(x, 22, 's')
        for x in (29, 30, 34, 35): put(x, 19, 'o')
        line([(29, 18), (30, 18)], 'h'); line([(34, 18), (35, 18)], 'h')
        put(32, 22, 'd'); put(32, 21, 'd')
        if mustache:
            line([(29, 24), (35, 24)], 'h'); put(29, 25, 'h'); put(35, 25, 'h')
            line([(31, 26), (33, 26)], 'o')
        else:
            line([(30, 25), (34, 25)], 'o'); put(29, 24, 'o'); put(35, 24, 'o')
        line([(27, 27), (32, 29), (37, 27)], 'd')
    outline()
    rows = [''.join(r) for r in g]
    while rows and set(rows[-1]) == {'.'}: rows.pop()
    return rows

def palm():
    global W, H
    W0, H0 = W, H
    W, H = 46, 76
    new()
    def bez(p0, p1, p2, t):
        return ((1-t)**2*p0[0] + 2*(1-t)*t*p1[0] + t*t*p2[0], (1-t)**2*p0[1] + 2*(1-t)*t*p1[1] + t*t*p2[1])
    prev = None
    for i in range(41):
        t = i / 40
        y = 74 - t * 54; x = 14 + 9 * t * t; r = 3.4 - 1.2 * t
        if prev: capsule(prev[0], prev[1], x, y, r + .1, r, 't', False)
        prev = (x, y)
    for i in range(13):
        t = (i + .5) / 13
        y = int(74 - t * 54); x = 14 + 9 * t * t; r = 3.4 - 1.2 * t
        line([(x - r + 1, y), (x + r - 1, y)], 'T')
    top = (23.5, 19)
    for end, ctrl in [((2, 30), (8, 8)), ((4, 14), (12, 4)), ((16, 3), (18, 6)), ((31, 3), (28, 5)),
                      ((43, 13), (36, 3)), ((44, 30), (40, 8)), ((14, 34), (14, 14)), ((34, 34), (34, 14))]:
        pts = [bez(top, ctrl, end, k / 30) for k in range(31)]
        for k in range(30):
            r = 2.6 - 2.0 * k / 30
            capsule(pts[k][0], pts[k][1], pts[k+1][0], pts[k+1][1], r, r, 'g', False)
        for k in range(4, 30, 3):
            x, y = pts[k]; put(x, y + 1.5, 'G')
    for cx, cy in ((21.5, 22), (25.5, 22.5), (23.5, 24.5)):
        ellipse(cx, cy, 1.9, 1.9, 'c', False); put(cx - .5, cy - 1, 'C')
    out = [row[:] for row in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != '.':
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    xx, yy = x + dx, y + dy
                    if not (0 <= xx < W and 0 <= yy < H) or g[yy][xx] == '.':
                        out[y][x] = 'O' if g[y][x] in 'gG' else 'o'; break
    rows = [''.join(r) for r in out]
    W, H = W0, H0
    return rows

FIGURES = {
    'muz1':  dict(sex='m', pose='overhead_flex', suit='trunks'),
    'zena1': dict(sex='f', pose='goblet', suit='onepiece', stripes=True, hair='long', headband=True),
    'muz2':  dict(sex='m', pose='farmer', suit='trunks', stripes=True, mustache=True),
    'zena2': dict(sex='f', pose='press_hip', suit='bikini', stripes=True, hair='long'),
    'muz3':  dict(sex='m', pose='goblet', suit='trunks', headband=True),
    'zena3': dict(sex='f', pose='overhead_flex', suit='onepiece', hair='long'),
}

if __name__ == '__main__':
    figs = {k: figure(**v) for k, v in FIGURES.items()}
    if '--print' in sys.argv:
        for r in figs[sys.argv[sys.argv.index('--print') + 1]]: print(r)
        sys.exit()
    p = sys.argv[1]
    js = 'const FIGS={\n' + ',\n'.join('%s:[\n%s]' % (k, ',\n'.join('"%s"' % r for r in v)) for k, v in figs.items()) + '};'
    pj = 'const PALM=[\n' + ',\n'.join('"%s"' % r for r in palm()) + '];'
    src = open(p, encoding='utf-8').read()
    src, n = re.subn(r'const (GUY|FIGS)=[\[{].*?[\]}];\n', lambda m: js + '\n', src, count=1, flags=re.S)
    assert n == 1, 'FIGS block not found'
    src = re.sub(r'const PALM=\[.*?\];', lambda m: pj, src, flags=re.S)
    open(p, 'w', encoding='utf-8').write(src)
    print('ok', {k: len(v) for k, v in figs.items()})
