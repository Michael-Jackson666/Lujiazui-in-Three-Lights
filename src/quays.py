from studio import *


def port():
    m = M["River"]
    t = m.node_tree
    g = node(t, "NewGeometry", -1400, -350)
    noise = node(t, "TexNoise", -1120, -335)
    wire(t, g, "Position", noise, 0)
    setin(noise, "Scale", 0.24)
    setin(noise, "Detail", 3.4)
    setin(noise, "Roughness", 0.68)
    bump = node(t, "Bump", -570, -360)
    setin(bump, "Strength", 0.42)
    setin(bump, "Distance", 0.43)
    wire(t, noise, "Fac", bump, "Height")
    gloss = next(n for n in t.nodes if "Anisotropic" in n.bl_idname)
    wire(t, bump, 0, gloss, "Normal")
    sc = Mesh()
    # Linear paths in mid-channel. All craft are built in vessel-local coordinates.
    for j, (x, y, ang, L) in enumerate(
        [
            (-966, -145, -0.8, 43),
            (-824, -134, 2.23, 29),
            (-611, -394, 2.44, 63),
            (-393, -493, -0.83, 49),
            (-273, -708, 2.27, 34),
            (75, -994, -0.75, 51),
            (-1156, 185, -1.2, 79),
            (-1188, 522, 1.24, 66),
            (-886, 995, 0.2, 50),
            (-1061, 762, 1.86, 41),
            (-43, -841, -0.76, 36),
        ]
    ):
        w = L * 0.175
        loop = [
            (-0.5 * L, -w / 2),
            (0.29 * L, -w / 2),
            (0.51 * L, 0),
            (0.29 * L, w / 2),
            (-0.5 * L, w / 2),
        ]
        sc.loft(at(loop, -0.5), at(loop, 1.56), "Obsidian", cap="Stone")
        sc.box(-L * 0.065, 0, 1.6, L * 0.72, w * 0.87, 2.6, "Opal")
        sc.box(-L * 0.16, 0, 4.2, L * 0.47, w * 0.7, 1.8, "Stone")
        sc.box(-L * 0.15, 0, 6, L * 0.32, w * 0.54, 1.2, "Obsidian")
        for side in [-1, 1]:
            for i in range(9):
                sc.box(
                    L * (-0.39 + i * 0.075),
                    w * 0.441 * side,
                    2.13,
                    L * 0.053,
                    0.15,
                    1.36,
                    "Warm line",
                )
            wake = random.Random(421 + j)
            for k in range(68):
                u = wake.random() ** 1.7
                a = -L * (0.49 + 1.55 * u)
                b = side * w * (0.45 + 1.19 * u + wake.uniform(-0.15, 0.15))
                line(
                    sc,
                    (a, b, -0.18 + k * 0.001),
                    (a + 0.4 + wake.uniform(0.16, 2), b, -0.18 + k * 0.001),
                    (0.24 + wake.random() * 0.7) * (1 - 0.86 * u),
                    "Pearl • lantern" if k % 3 else "Opal",
                )
            sc.box(-0.21 * L, w * 0.36 * side, 4.9, L * 0.33, 0.47, 1.6, "Porcelain")
        sc.box(0.45 * L, 0, 2, 0.85, 0.86, 0.7, "Sodium")
        ship = sc.finish("浦江航船  %02d" % (j + 1), E, (x, y, 0), ang)
        for f in (1, 480):
            u = (f - 180) / 24 * (3.5 + j * 0.15)
            ship.location = (x + cos(ang) * u, y + sin(ang) * u, 0)
            ship.keyframe_insert(data_path="location", frame=f)
    for i in range(3):
        for k in range(12):
            x, y = (-386 - 12 * k, -256 + 10 * k)
            sc.box(x, y, 0, 2.5, 2.5, 1.4 + i * 0.3, "Sodium" if k % 2 else "Porcelain")
    sc.finish("滨江引导灯", E)


def streetscape():
    rng = random.Random(4242)
    m = Mesh()
    # Edges of the roof terraces, stone cladding, louvers and entrances.
    for x, y, a, w, h, z in [
        (-46, 184, 0, 49, 131, 19),
        (-62, 10, 0.07, 75, 72, 21),
        (207, 66, 0.10, 71, 84, 20),
    ]:
        shape = [
            (-w * 0.5, -h * 0.4),
            (-w * 0.41, -h * 0.5),
            (w * 0.38, -h * 0.5),
            (w * 0.5, -h * 0.42),
            (w * 0.5, h * 0.44),
            (w * 0.42, h * 0.5),
            (-w * 0.45, h * 0.5),
            (-w * 0.5, h * 0.43),
        ]
        g = [(x + u * cos(a) - v * sin(a), y + v * cos(a) + u * sin(a)) for u, v in shape]
        m.loft(at(g, 0.15), at(g, z + 0.3), "Jin • warm", cap="Stone")
        for j in range(17):
            b = 5 + j * 0.91
            m.loft(
                scale(g, 1.004, b, (x, y)),
                scale(g, 1.004, b + 0.44, (x, y)),
                "Gold • champagne" if y < 50 else "Brushed silver",
            )
        for b in (4.5, z + 0.22):
            m.loft(scale(g, 1.01, b, (x, y)), scale(g, 1.01, b + 0.32, (x, y)), "Warm line")
        for u in range(-2, 3):
            m.box(x, y + h * u * 0.163, z + 0.3, w * 0.57, h * 0.117, 0.75, "Steel • flange", a)
            for j in range(4):
                m.box(
                    x + w * (j - 1.5) * 0.13,
                    y + h * u * 0.163,
                    z + 1.05,
                    0.22,
                    h * 0.117,
                    0.23,
                    "Opal",
                    a,
                )
    m.finish("裙楼   |   Podium studies", E)
    for x0, y0, x1, y1 in [
        (-357, 124, 69, 71),
        (-357, 143, 69, 91),
        (66, 88, 66, 232),
        (102, 98, 102, 247),
        (107, 72, 140, -77),
        (-313, 299, -74, 349),
        (-170, 225, -260, 164),
        (-87, 112, -101, 216),
        (-449, 229, -502, 94),
        (-449, 76, -395, -113),
        (-134, -96, -46, -60),
    ]:
        for j in range(int(hypot(x0 - x1, y0 - y1) / 5.8)):
            f = j * 5.8 / hypot(x0 - x1, y0 - y1)
            x = x0 + f * (x1 - x0) + rng.uniform(-1, 1)
            y = y0 + f * (y1 - y0) + rng.uniform(-1, 1)
            h = rng.uniform(5, 9)
            m.tube((x, y, 0), (x, y, h), 0.31, "Stone", 4)
            ball(m, x, y, h, rng.uniform(2.65, 4.6), "Leaf", 6, 3.4)
            if j % 4 == 0:
                m.box(x, y, 1.57, 0.69, 0.69, 1.66, "Lobby")
    m.finish("香樟   |   Boulevard trees", E)


def lighting():
    # Architectural illumination is grouped so the cut can be re-graded at night.
    for name in ("SW • glacier", "SW • indigo", "Pearl • laminated", "Jin • warm"):
        t = M[name].node_tree
        img = next(n for n in t.nodes if n.type == "TEX_IMAGE")
        # Vary the angle of reflected light across panel joints.
        vec = node(t, "TexCoord", -1680, -450)
        mult = node(t, "VectorMath", -1470, -450)
        mult.operation = "MULTIPLY"
        setin(mult, 1, (64, 32, 1))
        wire(t, vec, "UV", mult, 0)
        grid = node(t, "VectorMath", -1240, -450)
        grid.operation = "FLOOR"
        wire(t, mult, 0, grid, 0)
        jitter = node(t, "TexWhiteNoise", -1020, -450)
        wire(t, grid, 0, jitter, "Vector")
        bias = node(t, "VectorMath", -800, -450)
        bias.operation = "SUBTRACT"
        setin(bias, 1, (0.5, 0.5, 0.5))
        wire(t, jitter, "Color", bias, 0)
        factor = node(t, "VectorMath", -580, -450)
        factor.operation = "SCALE"
        setin(factor, "Scale", 0.0082)
        wire(t, bias, 0, factor, 0)
        geo = node(t, "NewGeometry", -610, -725)
        add = node(t, "VectorMath", -360, -386)
        add.operation = "ADD"
        wire(t, factor, 0, add, 0)
        wire(t, geo, "Normal", add, 1)
        gl = next(n for n in t.nodes if "Anisotropic" in n.bl_idname)
        wire(t, add, 0, gl, "Normal")
