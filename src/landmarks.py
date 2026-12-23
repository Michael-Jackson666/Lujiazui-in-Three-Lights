from studio import *

JM = (14.45, 183.5, 0)
SW = (170.9, 108.4, 0)
AZ = radians(50.0)


def shanghai():
    # Rounded triangle with the leading glass fin. Arc-length resampling into bays.
    cp = np.array(
        [
            (-39, -33),
            (-49, -14),
            (-40, 6),
            (-20, 30),
            (5, 49),
            (16, 49),
            (31, 31),
            (51, -5),
            (54, -20),
            (47, -32),
            (26, -41),
            (-4, -46),
            (-28, -42),
        ],
        float,
    )[::-1]
    raw = []
    for i, b in enumerate(cp):
        a = cp[i - 1]
        c = cp[(i + 1) % len(cp)]
        raw.extend(
            [
                0.5 * (1 - t) ** 2 * (a + b) + 2 * t * (1 - t) * b + 0.5 * t * t * (c + b)
                for t in np.arange(0, 1, 0.025)
            ]
        )
    curve = np.array(raw + [raw[0]])
    ds = np.r_[0, np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))]
    pts = [np.interp(np.linspace(0, ds[-1], 145)[:-1], ds, v) for v in curve.T]
    proto = list(zip(*pts))
    seam = min(range(144), key=lambda i: abs(atan2(proto[i][1], proto[i][0]) + 2.41))
    proto = proto[seam:] + proto[:seam]

    def point(i, z, k=1):
        a, b = proto[i % 144]
        u = max(0, min(1, (z - 45) / 560))
        r = k * (1 - 0.4414 * (0.67 * u + 0.33 * u * u))
        t = -2 * pi / 3 * u
        return ((a * cos(t) - b * sin(t)) * r, (a * sin(t) + b * cos(t)) * r, z)

    def rim(i):
        a = i / 144 * tau
        return 625.5 + 6.5 * cos(a + 0.15) - 3.6 * sin(a) ** 4

    zones = [0, 100, 179, 258, 334, 409, 480, 552, 579, 605]
    levels = []
    for l, h in zip(zones, zones[1:]):
        N = round((h - l) / 4.45)
        levels += [l + (h - l) * j / N for j in range(N)]
    levels += [605]
    skin = Mesh()
    rings = Mesh()
    ribs = Mesh()
    fin = Mesh()
    lantern = Mesh()
    for j, (z, top) in enumerate(zip(levels, levels[1:])):
        band = any(0 < round(stop - z, 4) < 9 for stop in zones[1:-2])
        for i in range(144):
            mat = (
                "Pearl • smoke"
                if 0 <= i < 3
                else "Pearl • spandrel"
                if band
                else "Pearl • laminated"
            )
            if z >= 579:
                mat = "Pearl • lantern" if z >= 587 else "Pearl • smoke"
            a = point(i, z)
            b = point(i + 1, z)
            c = point(i + 1, top)
            d = point(i, top)
            skin.wall(a, b, c, d, mat, i, j, i + 1, j + 1)
            k = 1.002
            wide = 0.56 if band else 0.155
            rings.strip(
                point(i, z, k),
                point(i + 1, z, k),
                point(i + 1, z + wide, k),
                point(i, z + wide, k),
                "Obsidian" if band else "Steel • flange",
            )
            if z in zones[1:] or (band and z > 400):
                rings.strip(
                    point(i, z + 0.58, 1.004),
                    point(i + 1, z + 0.58, 1.004),
                    point(i + 1, z + 0.91, 1.004),
                    point(i, z + 0.91, 1.004),
                    "Porcelain" if z in zones[1:] else "Opal",
                )
            if i % 3 == 0 or z > 568 or i < 5:
                w = 0.035 if z < 570 else 0.082
                ribs.strip(
                    point(i, z, k),
                    morph(point(i, z, k), point(i + 1, z, k), w),
                    morph(point(i, top, k), point(i + 1, top, k), w),
                    point(i, top, k),
                    "Brushed silver",
                )
        for i, k, m in [
            (0, 1.08, "Brushed silver"),
            (1, 1.057, "Pearl • smoke"),
            (3, 1.023, "Steel • flange"),
        ]:
            fin.strip(point(i, z, 1.001), point(i, z, k), point(i, top, k), point(i, top, 1.001), m)
            fin.strip(
                point(i, z, k),
                point(i + 1, z, k - 0.02),
                point(i + 1, top, k - 0.02),
                point(i, top, k),
                "Opal" if not i else "Pearl • smoke",
            )
        if z > 15:
            fin.strip(
                point(0, z, 1.081),
                morph(point(0, z, 1.081), point(1, z, 1.06), 0.16),
                morph(point(0, top, 1.081), point(1, top, 1.06), 0.16),
                point(0, top, 1.081),
                "Porcelain",
            )
    # The sloping crown is a curved open parapet with a recessed machinery floor.
    lantern.face([point(i, 605) for i in range(144)], "Terrace")
    for i in range(144):
        za, zb = rim(i), rim(i + 1)
        lantern.wall(
            point(i, 605),
            point(i + 1, 605),
            point(i + 1, zb),
            point(i, za),
            "Pearl • lantern",
            i,
            2,
            i + 1,
            2 + (za - 605) / 4.6,
        )
        for h in [0, 2.8, 5.6, 8.4, 11.2, 14, 16.8, 19.6, 22.4, 25.2]:
            if za - h < 605:
                continue
            lantern.strip(
                point(i, za - h, 1.006),
                point(i + 1, zb - h, 1.006),
                point(i + 1, zb - h - 0.28, 1.006),
                point(i, za - h - 0.28, 1.006),
                "Porcelain" if h == 0 else "Brushed silver",
            )
        lantern.strip(
            point(i, 605, 1.006),
            morph(point(i, 605, 1.006), point(i + 1, 605, 1.006), 0.19),
            morph(point(i, za, 1.006), point(i + 1, zb, 1.006), 0.19),
            point(i, za, 1.006),
            "Opal",
        )
        if i % 3 == 0:
            for z in [606.5, 611, 615.5, 620, 624.5, 629]:
                if min(za, zb) > z + 2.3:
                    lantern.strip(
                        point(i, z, 1.009),
                        point(i + 1, z, 1.009),
                        point(i + 1, z + 2.3, 1.009),
                        point(i, z + 2.3, 1.009),
                        "Steel • flange",
                    )
        if i % 24 == 20:
            ball(lantern, *point(i, za), 0.32, "Beacons", 8)
    lantern.loft(circle(15, 605), circle(15, 616), "Steel • flange", cap="Terrace")
    for g, n in [
        (skin, "01 • 双层幕墙外皮 | 144 modules"),
        (ribs, "02 • 垂直玻璃肋"),
        (fin, "03 • 旋转翼缘"),
        (rings, "04 • 分区环梁"),
        (lantern, "05 • 螺旋塔冠"),
    ]:
        g.finish(n, A)


def jin():
    # Deep cross-shaped central fins framing a stack of stepped corner bays.
    body = Mesh()
    fins = Mesh()
    belts = Mesh()
    crown = Mesh()

    def q(w, p, z):
        a = w * 0.308
        e = w * 0.082
        r = w * 0.025
        corner = [
            (p, -a),
            (p, a),
            (w - e, a),
            (w - e, a + e),
            (w, a + e),
            (w, w - r),
            (w - r, w),
            (a + e, w),
            (a + e, w - e),
            (a, w - e),
        ]
        return [
            (round(x * cos(t) - y * sin(t), 5), round(x * sin(t) + y * cos(t), 5), z)
            for t in (0, pi / 2, pi, 3 * pi / 2)
            for x, y in corner
        ]

    sizes = [
        (0, 28.8, 38),
        (158, 27.8, 33.5),
        (193, 26.8, 33),
        (224, 25.8, 32),
        (251, 24.8, 31),
        (275, 23.6, 30),
        (296, 22.2, 28.7),
        (314, 20.8, 27.3),
        (329, 19.2, 25.2),
        (342, 17.4, 22.4),
        (353, 15.3, 19.4),
        (362, 12.7, 16.7),
        (369, 10.4, 14.3),
        (375, 8.4, 11.5),
        (380, 6, 8),
        (384, 4.4, 6.5),
        (387, 3.5, 4.2),
    ]
    for stage, ((z, w, p), (top, _, _)) in enumerate(zip(sizes, sizes[1:])):
        lo = q(w, p, z)
        hi = at(lo, top)
        body.face(hi, "Stone")
        h = (top - z) / max(1, round((top - z) / 4.1))
        for i in range(len(lo)):
            k = (i + 1) % len(lo)
            a, b, c, d = lo[i], lo[k], hi[k], hi[i]
            L = math.dist(a, b)
            count = max(1, round(L / 1.48))
            body.wall(
                a,
                b,
                c,
                d,
                "Jin • dark" if i % 10 in (0, 1, 9) else "Jin • warm",
                i * 4,
                z / h,
                i * 4 + count,
                top / h,
            )
            if L < 1:
                continue
            for j in range(count):
                width = 0.29 if not j or i % 10 == 0 and j % 3 == 0 else 0.10
                f = j / count
                u = f + width / L

                def ex(t, h):
                    x, y, _ = morph(a, b, t)
                    return (x + (b[1] - a[1]) * 0.23 / L, y - (b[0] - a[0]) * 0.23 / L, h)

                fins.strip(
                    ex(f, z),
                    ex(u, z),
                    ex(u, top + 0.6),
                    ex(f, top + 0.6),
                    "Warm line"
                    if j == 0 and stage >= 9
                    else "Gold • champagne"
                    if j == 0
                    else "Jin • steel",
                )
                if i % 10 in (0, 4, 6) and not j:
                    fins.tube(
                        ex(f, z),
                        ex(f, top + 1),
                        0.19,
                        "Porcelain" if stage >= 10 else "Brushed silver",
                        4,
                    )
        N = max(1, round((top - z) / h))
        for f in range(N):
            for dz, size, mat in [
                (0, 0.60, "Jin • louvres"),
                (0.84, 0.145, "Brushed silver"),
                (1.23, 0.12, "Jin • steel"),
            ]:
                start = z + f * h + dz
                belts.loft(scale(lo, 1.008, start), scale(lo, 1.008, start + size), mat)
        if stage >= 6:
            for i, a in enumerate(hi):
                if i % 10 not in (0, 1, 4, 7):
                    continue
                p0 = (a[0] * 1.023, a[1] * 1.023, z)
                belts.tube(
                    p0,
                    (*p0[:2], top + 1.35),
                    0.107 if stage < 9 else 0.175,
                    "Warm line" if stage < 9 else "Porcelain",
                    4,
                )
        for dz, mat in [
            (-1, "Steel • flange"),
            (-0.44, "Warm line" if stage > 8 else "Jin • steel"),
            (0.06, "Porcelain" if stage > 8 else "Gold • champagne"),
        ]:
            belts.loft(scale(lo, 1.018, top + dz), scale(lo, 1.018, top + dz + 0.37), mat)
    for j in range(8):
        a = j * tau / 8
        crown.tube(
            (cos(a) * 4, sin(a) * 4, 382),
            (cos(a) * 8.5, sin(a) * 8.5, 397 + (j % 2) * 3),
            0.95,
            "Porcelain",
            6,
            0.16,
        )
    crown.tube((0, 0, 383), (0, 0, 420.5), 2, "Gold • champagne", 12, 0.25)
    for j in range(25):
        z = 386 + j * 1.39
        r = 2.7 - 0.081 * j
        crown.tube((0, 0, z), (0, 0, z + 0.31), r, "Porcelain", 12)
    ball(crown, 0, 0, 420.45, 0.42, "Beacons", 8)
    for g, n in [
        (body, "01 • 叠涩塔身"),
        (fins, "02 • 竖向钢肋"),
        (belts, "03 • 退台横带"),
        (crown, "04 • 八角塔刹"),
    ]:
        g.finish(n, B, JM)


def swfc():
    shell = Mesh()
    strips = Mesh()
    inner = Mesh()
    edge = Mesh()
    # Square diagonal 58 sqrt(2), clipped on two sides by curved planes.
    half = 58 / sqrt(2)

    def depth(z):
        return half - (half - 5.1) * (0.48 * z / 492 + 0.52 * (z / 492) ** 2)

    def W(z):
        return half - depth(z)

    def hole(z):
        return 17.8 + 9.7 * (z - 432) / 41

    def p(x, s, z, eps=0):
        return (x, s * (min(half - abs(x), depth(z)) + eps), z)

    marks = sorted(set([0, 432, 473, 492] + [i * 4 for i in range(1, 123) if abs(i * 4 - 473) > 1]))
    for z, t in zip(marks, marks[1:]):
        opened = 432 <= z < 473
        for s in [-1, 1]:
            for r in [-1, 1]:
                corners = [
                    ((0, 0) if not opened else (hole(z), hole(t)), (W(z), W(t)), "SW • glacier"),
                    ((W(z), W(t)), (half, half), "SW • indigo"),
                ]
                for (x, y), (xx, yy), mat in corners:

                    def panel(f, g, e):
                        return [
                            p(r * (x + (y - x) * f), s, z + (t - z) * f, e),
                            p(r * (xx + (yy - xx) * f), s, z + (t - z) * f, e),
                            p(r * (xx + (yy - xx) * g), s, z + (t - z) * g, e),
                            p(r * (x + (y - x) * g), s, z + (t - z) * g, e),
                        ]

                    a, b, c, d = panel(0, 1, 0)
                    shell.wall(a, b, c, d, mat, 22 + r * x / 1.65, z / 4, 22 + r * xx / 1.65, t / 4)
                    for start, width, col in [(0, 0.145, "Steel • flange"), (0.15, 0.04, "Opal")]:
                        strips.face(panel(start, start + width, 0.099), col)
                    if mat == "SW • glacier" and z > 87 and z % 8 == 0:
                        strips.face(panel(0.19, 0.238, 0.15), "Azure" if z > 300 else "Opal")
                    if mat == "SW • glacier":
                        edge.tube(b, c, 0.33, "Ice" if z > 195 else "Brushed silver", 5)
                        if opened:
                            inner.strip(
                                a, d, p(r * y, -s, t), p(r * x, -s, z), "SW • reveal"
                            ) if s == 1 else None
                            edge.tube(a, d, 0.33, "Brushed silver", 5)
                if s == 1:
                    edge.tube((r * half, 0, z), (r * half, 0, t), 0.42, "Azure", 5)
    for z in [432, 473, 492]:
        w = hole(z) if z < 492 else W(z)
        inner.face([p(w, 1, z), p(-w, 1, z), p(-w, -1, z), p(w, -1, z)], "Stone")
        for s in [-1, 1]:
            for i in range(4):
                edge.tube(
                    p(-w, s, z - 0.46 * i, 0.12),
                    p(w, s, z - 0.46 * i, 0.12),
                    0.21,
                    "Ice" if i == 0 else "SW • reveal",
                    6,
                )
        if z == 492:
            for r in (-1, 1):
                inner.face([p(w * r, 1, z), p(w * r, -1, z), (r * half, 0, z)], "Steel • flange")
                ball(edge, r * half, 0, z, 0.36, "Beacons", 8)
    # Recessed box truss, glass balustrades and the metal reveals of the upper bridge.
    for s in [-1, 1]:
        for x in range(-26, 27, 2):
            edge.tube(p(x, s, 473, 0.21), p(x, s, 492, 0.21), 0.078, "Brushed silver", 4)
        for z in [431, 474.1, 478, 486.5, 490.9]:
            w = W(z) - 0.25
            edge.tube(p(-w, s, z, 0.18), p(w, s, z, 0.18), 0.112, "Brushed silver", 5)
        for i in range(25):
            x = -26 + i * 2.12
            edge.tube(p(x, s, 474.1, 0.14), p(x + 2.12, s, 477.96, 0.14), 0.087, "Opal", 4)
            edge.tube(p(x + 2.12, s, 474.1, 0.14), p(x, s, 477.96, 0.14), 0.087, "Opal", 4)
            if i % 3 == 0:
                edge.tube(p(x, s, 474.6, 0.26), p(x + 1.54, s, 474.6, 0.26), 0.09, "Porcelain", 4)
        for j in range(6):
            r = j / 5
            z = 432 + 41 * r
            inner.tube(
                (s * hole(z), -depth(z), z), (s * hole(z), depth(z), z), 0.24, "Brushed silver", 4
            )
        for j in range(7):
            u = -0.96 + j * 0.32
            inner.tube(
                (s * hole(432), depth(432) * u, 432),
                (s * hole(473), depth(473) * u, 473),
                0.16,
                "Opal",
                4,
            )
        for z in [432, 473]:
            w = hole(z)
            for j in range(6):
                u = depth(z) * j / 6 * s
                inner.tube((-w, u, z), (w, u, z), 0.11, "Brushed silver", 4)
        for z in [439, 446, 452, 459, 465]:
            edge.tube(
                p(s * hole(z), 1, z, 0.22), p(s * W(z), 1, z, 0.22), 0.13, "Brushed silver", 4
            )
        for i in range(41):
            x = -17.7 + i * 0.885
            inner.tube(p(x, s, 432, 0.13), p(x, s, 433.4, 0.12), 0.057, "Brushed silver", 4)
        inner.tube(p(-17.7, s, 433.4, 0.13), p(17.7, s, 433.4, 0.13), 0.112, "Opal", 4)
    for j in range(-3, 4):
        edge.tube((j * 2, 0, 492), (j * 2, 0, 495 - abs(j) * 0.6), 0.117, "Steel • flange", 5)
    for g, n in [
        (shell, "01 • 方柱与双弧面"),
        (strips, "02 • 水平遮阳带"),
        (edge, "03 • 观光桥与轮廓灯"),
        (inner, "04 • 天窗内壁"),
    ]:
        g.finish(n, C, SW, AZ)
