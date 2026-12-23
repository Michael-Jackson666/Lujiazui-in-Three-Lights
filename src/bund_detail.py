"""Architectural relief for the Bund, based on the Customs House and former HSBC building.

Call ornament(phase) after accents.luminous(). X is the outward wall normal.
The light setup stays with the scene. All panelling is static and object-local.
"""

from studio import M, Mesh, at, ball, circle, collection, cos, pi, random, rgb, sin, tau

ASH = "Bund / ashlar"
PALE = "Bund / pale return"
SHADE = "Bund / recessed stone"
DARK = "Bund / undercut"
BRONZE = "Bund / oxidised bronze"
SASH = "Bund / mullions"
WINDOW = "Bund / cold glass"
HONEY = "Bund / reading room"
LAMP = "Bund / carriage glass"
MILK = "Bund / opal clock"
BRASS = "Bund / cast brass"
RED = "Bund / enamel"


def finishes(phase):
    night = phase in ("violet", "night")

    # Copy the finished air and shadow nodes. Keep the added surfaces matte.
    def tint(name, base, day, dusk, reflect):
        m = M[base].copy()
        m.name = name
        M[name] = m
        for node in m.node_tree.nodes:
            if node.type == "EMISSION" and node.name != "Distant air":
                node.inputs[0].default_value = rgb(dusk if night else day)
                node.inputs[1].default_value = 1
            elif node.type == "BSDF_DIFFUSE":
                node.inputs[0].default_value = rgb(reflect)
            elif node.type in ("BSDF_ANISOTROPIC", "BSDF_GLOSSY"):
                node.inputs["Color"].default_value = (0.007, 0.008, 0.009, 1)
                node.inputs["Roughness"].default_value = 0.38

    stone = "Indiana limestone"
    tint(ASH, stone, (0.154, 0.130, 0.103), (0.062, 0.036, 0.016), (0.42, 0.35, 0.265))
    tint(PALE, stone, (0.25, 0.217, 0.176), (0.081, 0.049, 0.026), (0.56, 0.493, 0.39))
    tint(SHADE, stone, (0.088, 0.074, 0.060), (0.025, 0.014, 0.007), (0.245, 0.19, 0.119))
    tint(DARK, stone, (0.038, 0.030, 0.026), (0.014, 0.008, 0.006), (0.092, 0.068, 0.052))
    tint(BRONZE, stone, (0.036, 0.066, 0.065), (0.013, 0.019, 0.015), (0.081, 0.145, 0.137))
    tint(BRASS, stone, (0.232, 0.145, 0.052), (0.244, 0.108, 0.027), (0.43, 0.287, 0.114))
    tint(RED, stone, (0.38, 0.032, 0.019), (0.291, 0.014, 0.005), (0.53, 0.037, 0.013))
    tint(SASH, "Obsidian", (0.011, 0.015, 0.021), (0.006, 0.005, 0.004), (0.024, 0.03, 0.037))
    tint(WINDOW, "Obsidian", (0.039, 0.063, 0.096), (0.016, 0.022, 0.027), (0.031, 0.05, 0.082))
    tint(HONEY, "Obsidian", (0.065, 0.085, 0.10), (0.42, 0.198, 0.061), (0.057, 0.074, 0.092))
    tint(LAMP, "Obsidian", (0.235, 0.228, 0.189), (1.86, 0.96, 0.35), (0.315, 0.283, 0.196))
    tint(MILK, "Obsidian", (0.46, 0.438, 0.352), (1.21, 0.81, 0.46), (0.46, 0.41, 0.345))


def arch(m, x, y, z, r, spring, col):
    # Mirror reveals and single-piece semicircular fanlight with cut-stone rim.
    h = z + spring
    m.box(x, y, z, 0.19, 2 * r, spring, col)

    def point(a, rad, d):
        return (x + d, y + rad * cos(a), h + rad * sin(a))

    m.face([point(i * pi / 14, r, 0.105) for i in range(15)], col)
    for k in range(13):
        a, b = pi * k / 13, pi * (k + 1) / 13
        outer = r + (0.47 if k == 6 else 0.31)
        m.face(
            [point(a, r, 0.16), point(a, outer, 0.16), point(b, outer, 0.16), point(b, r, 0.16)],
            PALE if k % 2 == 0 else ASH,
        )
        m.face(
            [point(a, r, 0.16), point(b, r, 0.16), point(b, r, -0.24), point(a, r, -0.24)], SHADE
        )
    m.box(x + 0.17, y, h - 0.08, 0.17, 2 * r, 0.16, SASH)
    for sign in (-1, 1):
        m.box(x, y + sign * (r + 0.16), z, 0.49, 0.30, spring, ASH)
        m.box(x + 0.18, y + sign * r * 0.39, z, 0.12, 0.12, spring, SASH)
        m.box(x + 0.04, y + sign * (r + 0.16), h - 0.21, 0.61, 0.51, 0.24, PALE)
    for u in (3, 6, 9):
        m.tube((x + 0.18, y, h), point(pi * u / 12, r, 0.18), 0.064, SASH, 5)


def pediment(m, x, y, z, w, h):
    m.face([(x, y - w / 2, z), (x, y + w / 2, z), (x, y, z + h)], SHADE)
    m.box(x, y, z - 0.26, 0.94, w + 0.47, 0.31, PALE)
    for sign in (-1, 1):
        m.tube((x + 0.1, y + sign * w / 2, z), (x + 0.1, y, z + h), 0.235, PALE, 6)


def dial(m, a):
    # Back-lit opal disk, bronze bezel and the star-shaped leaded tracery.
    def point(d, u, v):
        return (-3 + d * cos(a) - u * sin(a), d * sin(a) + u * cos(a), 63.9 + v)

    def radial(d, r, t):
        return point(d, r * sin(t), r * cos(t))

    def stroke(p, q, w, col=SASH):
        m.tube(p, q, w, col, 6)

    for start, end, r, col in [
        (8.4, 9.33, 5.52, BRONZE),
        (9.33, 9.43, 5.35, SASH),
        (9.43, 9.48, 5.06, MILK),
    ]:
        m.tube(point(start, 0, 0), point(end, 0, 0), r, col, 64)
    for radius, width, col in [(2.97, 0.11, DARK), (4.49, 0.148, SASH), (5.27, 0.117, BRASS)]:
        for k in range(60):
            t, b = k * tau / 60, (k + 1) * tau / 60
            m.face(
                [radial(9.51, radius + s, p) for s, p in [(0, t), (width, t), (width, b), (0, b)]],
                col,
            )
    for k in range(60):
        t = k * tau / 60
        stroke(radial(9.55, 4.57, t), radial(9.55, 5.13, t), 0.105 if k % 5 == 0 else 0.066)
    for j, numeral in enumerate(
        ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    ):
        t = j * pi / 6
        p = radial(9.54, 1.34, t)
        for s in [-1, 1]:
            q = radial(9.54, 2.14, t + s * pi / 12)
            stroke(p, q, 0.067, DARK)
            stroke(q, radial(9.54, 3.03, t), 0.068, DARK)
        stroke(p, radial(9.54, 1.34, t + pi / 6), 0.074, DARK)
        for i, char in enumerate(numeral):
            offset = (i - (len(numeral) - 1) * 0.5) * 0.49

            def glyph(u, v):
                return point(
                    9.585, (u + offset) * cos(t) + v * sin(t), v * cos(t) - (u + offset) * sin(t)
                )

            if char == "I":
                stroke(glyph(0, 3.16), glyph(0, 4.42), 0.105)
            else:
                for sign in (-1, 1):
                    stroke(
                        glyph(-0.219 * sign if char == "X" else 0, 3.16),
                        glyph(sign * 0.219, 4.42),
                        0.087,
                    )
    for t, length, width in [(pi / 3, 4.17, 0.157), (-0.94, 2.79, 0.202)]:
        stroke(radial(9.75, -0.63, t), radial(9.75, length, t), width)
    m.tube(point(9.75, 0, 0), point(9.98, 0, 0), 0.39, SASH, 16)
    m.tube(point(9.98, 0, 0), point(10.06, 0, 0), 0.18, BRASS, 12)


def customs(m):
    # Recessed lantern and stepped square roof over the existing coarse cone.
    for z, w, h, col in [
        (36.2, 29.84, 0.6, SHADE),
        (40.88, 29.47, 0.36, DARK),
        (41.2, 30.48, 0.56, PALE),
        (42, 25.6, 3.31, ASH),
        (45.18, 26.1, 0.49, SHADE),
        (45.67, 26.52, 0.52, PALE),
        (46.19, 19.49, 9.73, ASH),
        (55.38, 19.85, 0.43, SHADE),
        (55.82, 20.73, 0.43, PALE),
        (56.4, 20.99, 0.31, DARK),
        (57, 20.42, 0.39, PALE),
        (57.5, 17.42, 0.37, SHADE),
        (69.73, 17.35, 0.51, ASH),
        (70.31, 18.18, 0.55, DARK),
        (70.93, 19.06, 0.69, PALE),
        (71.83, 18.63, 0.53, ASH),
        (72.34, 15.1, 5.64, SHADE),
        (77.84, 15.49, 0.49, BRONZE),
        (78.26, 15.7, 0.49, PALE),
        (78.71, 10.27, 0.71, BRONZE),
        (79.33, 8.41, 4.58, ASH),
        (83.81, 8.83, 0.33, SHADE),
        (84.15, 9.1, 0.42, PALE),
        (84.56, 6.25, 0.64, BRONZE),
        (85.2, 5.05, 0.47, PALE),
    ]:
        m.box(-3, 0, z, w, w, h, col)
    m.tube((-3, 0, 85), (-3, 0, 92), 0.24, PALE, 8, 0.152)
    ball(m, -3, 0, 92, 0.31, BRASS, 8)
    for a in (0, pi / 2, pi, 3 * pi / 2):

        def box(d, y, z, depth, w, h, col):
            m.box(-3 + d * cos(a) - y * sin(a), d * sin(a) + y * cos(a), z, depth, w, h, col, a)

        dial(m, a)
        for side in [-1, 1]:
            box(8.5, side * 7.41, 57.91, 0.41, 1.32, 11.8, ASH)
            box(9.84, side * 8.76, 46.34, 0.49, 1.18, 9.03, PALE)
            box(8.44, side * 6.14, 58.07, 0.205, 0.93, 11.51, ASH)
        for y in (-4.36, 0, 4.36):
            box(9.82, y, 46.52, 0.27, 2.45, 8.62, DARK)
            box(9.99, y, 46.73, 0.205, 2, 8.23, WINDOW)
            for z in (48.67, 50.87, 52.96):
                box(10.159, y, z, 0.21, 2.06, 0.201, BRONZE)
            box(10.132, y, 46.71, 0.16, 0.144, 8.17, BRONZE)
            box(10.09, y, 54.94, 0.53, 2.52, 0.275, PALE)
        for y in (-3.29, 0, 3.29):
            box(7.62, y, 73.33, 0.24, 2.65, 3.4, WINDOW)
            box(7.85, y, 76.6, 0.51, 3.11, 0.23, PALE)
            box(7.85, y, 73.23, 0.51, 3.05, 0.27, ASH)
        for y in (-1.77, 0, 1.77):
            box(4.32, y, 79.86, 0.25, 1.37, 3.43, HONEY)
            box(4.52, y, 81.35, 0.16, 1.38, 0.166, BRONZE)
        for y in (-9, -6, -3, 0, 3, 6, 9):
            box(12.91, y, 42.31, 0.43, 1.54, 2.65, SHADE)
            box(13.12, y, 42.51, 0.29, 1.14, 2.29, WINDOW)
            box(13.13, y, 44.8, 0.64, 1.79, 0.27, PALE)
        for y in (-12.82, 12.82):
            for z, w, h, col in [
                (41.55, 3.73, 0.65, PALE),
                (42.2, 3.37, 3.65, ASH),
                (45.85, 3.83, 0.39, SHADE),
                (46.24, 4.16, 0.43, PALE),
                (46.68, 2.85, 0.87, ASH),
                (47.55, 3.62, 0.49, PALE),
            ]:
                box(12.82, y, z, w, w, h, col)
    for y in (-11.4, -7.6, -3.8, 0, 3.8, 7.6, 11.4):
        arch(m, 11.68, y, 36.81, 1.04, 2.38, HONEY if abs(y) < 5 else WINDOW)
        if abs(y) in (0, 7.6):
            pediment(m, 12.07, y, 40.46, 3.42, 0.73)


def rotunda(m):
    # Octagonal projecting bays, alternately ashlar and leaded glass.
    for z, r, h, col in [
        (33.67, 16.85, 0.57, PALE),
        (36.34, 16.71, 0.41, SHADE),
        (39.88, 16.46, 0.37, PALE),
        (41.48, 16.83, 0.52, ASH),
        (42.03, 17.14, 0.45, PALE),
        (42.49, 16.45, 0.55, DARK),
        (43.02, 16.72, 0.43, PALE),
    ]:
        ring = [
            (-10 + r * cos((k + 0.5) * pi / 4), r * sin((k + 0.5) * pi / 4), z) for k in range(8)
        ]
        m.loft(ring, at(ring, z + h), col, cap=col)
    for i in range(8):
        a = i * pi / 4

        def box(d, y, z, dx, w, h, col):
            m.box(-10 + d * cos(a) - y * sin(a), d * sin(a) + y * cos(a), z, dx, w, h, col, a)

        box(14.32, 0, 33.77, 1.21, 12.46, 8.21, ASH)
        for y in (-4.79, 4.79):
            box(15.22, y, 33.95, 1.25, 1.52, 8.73, PALE)
            box(15.89, y, 36.71, 0.28, 0.91, 4.39, ASH)
            box(15.33, y, 42.55, 1.92, 2.03, 0.83, PALE)
            box(15.33, y, 43.38, 1.37, 1.45, 1.12, ASH)
        for y in (-2.41, 0, 2.41):
            box(15.06, y, 34.67, 0.41, 2.12, 5.01, DARK)
            box(15.28, y, 34.9, 0.23, 1.79, 4.54, HONEY if abs(y) < 1 else WINDOW)
            box(15.55, y, 37.62, 0.21, 1.88, 0.19, BRONZE)
        for y in (-3.62, -1.19, 1.19, 3.62):
            box(15.66, y, 34.19, 0.97, 0.57, 5.73, PALE)
            box(15.74, y, 39.25, 1.19, 0.91, 0.52, ASH)
        box(15.81, 0, 39.75, 1.18, 8.75, 0.52, PALE)
        box(15.58, 0, 40.31, 0.87, 7.82, 1.1, SHADE)
        for k in range(-5, 6):
            box(16.09, k * 0.69, 40.28, 0.49, 0.26, 1.19, PALE)
        if i == 0:
            pediment(m, 6.55, 0, 40.21, 9.46, 1.44)
    # The upper lantern and star atop the spire.
    for z, r, h, col in [
        (54.91, 3.28, 0.39, SHADE),
        (55.32, 2.71, 2.46, BRONZE),
        (57.75, 3.39, 0.39, SHADE),
        (58.15, 3.62, 0.59, PALE),
        (58.73, 1.18, 1.79, ASH),
    ]:
        m.tube((-10, 0, z), (-10, 0, z + h), r, col, 24)
    for k in range(10):
        a = k * tau / 10
        m.box(-10 + 2.79 * cos(a), 2.79 * sin(a), 55.34, 0.47, 0.51, 2.51, PALE, a)
    star = [
        (
            -10,
            (1.13 if j % 2 == 0 else 0.465) * sin(j * pi / 5),
            64.26 + (1.13 if j % 2 == 0 else 0.465) * cos(j * pi / 5),
        )
        for j in range(10)
    ]
    for i in range(10):
        m.face([(-9.75, 0, 64.26), star[i], star[i - 1]], RED)


def arcade(m, y, width, height, levels, night):
    count = round(width / 3.38)
    bay = width / count
    floor = height / levels
    rng = random.Random(y)
    # Cut blocks sit behind the existing window sills. Their differences in
    # colour are broad enough to survive motion and denoising in the wide shot.
    for k in range(1, levels):
        for j in range(count):
            u = (j + 0.5 - count / 2) * bay
            z = floor * k
            # Recessed glass stays behind the existing dark mullions.
            if night:
                room = HONEY if rng.random() < 0.26 else WINDOW
                m.box(6.711, u, z + 0.82, 0.035, 1.766, floor * 0.61, room)
            m.box(6.558, u, z + 0.13, 0.061, bay - 0.037, 0.56, rng.choice((ASH, ASH, SHADE)))
            m.box(6.951, u, z + 0.84 + floor * 0.61, 0.685, 2.29, 0.247, ASH)
            m.box(6.88, u, z + 0.6, 0.56, 2.39, 0.17, SHADE)
            if k in (2, levels - 1) and (j % 3 == 0 or j == count - 1):
                pediment(m, 7.215, u, z + 1.17 + floor * 0.61, 2.77, 0.44)
    for z in (floor * 2, height - floor, height):
        m.box(7.19, 0, z - 0.22, 1.07, width + 0.54, 0.285, SHADE)
        m.box(7.17, 0, z + 0.18, 1.67, width + 1.24, 0.364, PALE)
        for i in range(-int(width * 0.45), int(width * 0.45) + 1):
            m.box(7.38, i * 1.08, z - 0.34, 0.71, 0.51, 0.42, ASH)
    for s in (-1, 1):
        side = s * (width / 2 + 0.094)
        for i in range(12):
            dx = 3.1 - i * 4.29
            for k in range(1, levels):
                room = HONEY if night and rng.random() < 0.18 else WINDOW
                m.box(dx, side, k * floor + 0.84, 0.06 + 1.75, 0.16, floor * 0.606, room)
                m.box(dx, side + s * 0.12, k * floor + 0.61, 2.18, 0.59, 0.23, PALE)
                m.box(dx, side + s * 0.12, k * floor + 0.84, 0.144, 0.21, floor * 0.606, BRONZE)
        for z in (2 * floor, height - floor, height):
            m.box(-21, side, z - 0.22, 55, 0.72, 0.34, SHADE)
            m.box(-21, side, z + 0.17, 55, 0.96, 0.37, PALE)
        for u in (width * 0.47, width * 0.363):
            m.box(7.21, s * u, floor * 2 + 0.53, 1.03, 1.52, height - 2 * floor - 0.52, ASH)
            for j in range(2, levels):
                m.box(7.56, s * u, j * floor + 0.54, 1.02, 1.88, 0.34, PALE)
            m.box(7.21, s * u, height, 2.24, 2.6, 1.22, ASH)
            m.box(7.21, s * u, height + 1.22, 2.52, 2.93, 0.32, PALE)
    if y not in (267, 337):
        return
    n = 6 if y == 267 else 8
    h = height - 6.47
    for i in range(n):
        u = (i - (n - 1) / 2) * 4.42
        m.tube((8.29, u, 6.94), (8.29, u, h - 0.79), 0.887, PALE, 20, 0.773)
        for z, r, q, d, col in [
            (6.59, 1.14, 1.03, 0.68, ASH),
            (7.18, 1.02, 0.89, 0.48, PALE),
            (h - 1.55, 0.825, 0.948, 0.27, ASH),
            (h - 1.24, 0.94, 1.17, 0.87, PALE),
        ]:
            m.tube((8.29, u, z), (8.29, u, z + d), r, col, 16, q)
        for sign in (-1, 1):
            m.tube(
                (8.2, u + sign * 0.81, h - 0.78), (9.38, u + sign * 0.81, h - 0.78), 0.35, ASH, 10
            )
        m.box(8.24, u, h - 0.41, 2.61, 2.46, 0.47, PALE)
    m.box(8.34, 0, h + 0.61, 3.35, n * 4.49 + 0.5, 0.67, ASH)
    m.box(8.25, 0, h + 1.27, 3.75, n * 4.49 + 1.12, 0.31, PALE)
    if y == 267:
        m.box(8.175, 0, 0, 2.32, 17.91, 7, ASH)
        for u in (-5.68, 0, 5.68):
            arch(m, 9.58, u, 0.51, 1.91, 4.05, HONEY if u == 0 else WINDOW)
        m.box(8.23, 0, 7.04, 3.46, 18.61, 0.38, PALE)
    else:
        for k in range(-2, 3):
            arch(m, 7.73, k * 5.82, 0.53, 1.67, 4.13, HONEY)


def lanterns(m):
    # The lamps sit on the real parapet spacing defined in riverfront.enrich().
    for x, y, u, v in [
        (-1323, 100, -1374, 220),
        (-1374, 220, -1404, 320),
        (-1404, 320, -1420, 429),
    ]:
        length = ((x - u) ** 2 + (y - v) ** 2) ** 0.5
        n = int(length / 3)
        for j in range(1, n, 5):
            px = x + j * (u - x) / n - (v - y) / length * 4
            py = y + j * (v - y) / n + (u - x) / length * 4
            if not 162 < py < 425:
                continue
            m.tube((px, py, 4.2), (px, py, 5.84), 0.31, BRONZE, 8, 0.185)
            m.tube((px, py, 5.84), (px, py, 8.26), 0.164, BRONZE, 8, 0.126)
            for yoff in (-0.88, 0.88):
                m.tube((px, py, 6.91), (px, py + yoff, 7.62), 0.112, BRONZE, 6)
                m.tube((px, py + yoff, 7.62), (px, py + yoff, 7.81), 0.31, BRONZE, 8)
                ball(m, px, py + yoff, 8.07, 0.296, LAMP, 8, 0.385)
            m.tube((px, py, 8.78), (px, py, 9.02), 0.438, BRONZE, 8, 0.082)


def ornament(phase):
    finishes(phase)
    group = collection("09   外滩石作   /   The Bund • masonry")
    for title, x, y, w, h, n in [
        ("原汇丰银行 · 鼓座", -1467, 267, 81, 31, 6),
        ("江海关 · 四面钟", -1477, 337, 49, 36, 8),
        ("交通银行 · 檐口", -1484, 389, 44, 34, 6),
    ]:
        m = Mesh()
        if y == 337:
            customs(m)
        if y == 267:
            rotunda(m)
        arcade(m, y, w, h, n, phase in ("violet", "night"))
        m.finish(title, group, (x, y, 0), 0.143)
    m = Mesh()
    lanterns(m)
    m.finish("中山东一路 · 铸铁灯台", group)
    print("Bund ornament polygons", sum(len(ob.data.polygons) for ob in group.objects), flush=True)
