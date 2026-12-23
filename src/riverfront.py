from studio import *


def enrich(phase):
    night = phase in ("violet", "night")
    vivid = phase == "violet"

    def feature(name, color, spec=(0.095, 0.087, 0.10)):
        return material(name, color, spec, 0)

    feature("Limestone", (0.174, 0.155, 0.131), (0.046, 0.044, 0.041))
    feature("Bund piers", (0.149, 0.129, 0.102), (0.044, 0.046, 0.05))
    feature("Copper patina", (0.043, 0.091, 0.083), (0.11, 0.17, 0.139))
    feature("Granite glass", (0.011, 0.026, 0.042), (0.23, 0.34, 0.38))
    feature("Gold wall", (0.116, 0.07, 0.023), (0.68, 0.423, 0.094))
    feature("Glass pearl", (0.026, 0.06, 0.088), (0.27, 0.44, 0.435))
    for name, v in [
        ("Violet", (0.79, 0.144, 2.57) if vivid else (0.339, 0.32, 0.86)),
        ("Band", (1.82, 1.056, 0.438)),
        ("Beacon glass", (0.33, 0.75, 1.4)),
        ("Lantern", (2.95, 1.53, 0.421)),
        ("Pearl ring", (1.24, 0.42, 1.85) if vivid else (0.576, 0.437, 0.85)),
        ("Cobalt", (0.132, 0.499, 1.95)),
        ("Quiet rooms", (0.88, 0.438, 0.147)),
    ]:
        material(name, v if night else (0.17, 0.172, 0.19), (0.08, 0.08, 0.08))
    if night:
        for o in D.objects:
            if "Oriental Pearl" not in o.name:
                continue
            for slot in o.material_slots:
                if slot.material.name in (
                    "Neon",
                    "Garnet",
                    "Stone",
                    "Opal",
                    "Porcelain",
                    "Brushed silver",
                ):
                    slot.material = M[
                        {
                            "Neon": "Violet",
                            "Garnet": "Pearl ring",
                            "Stone": "Steel • flange",
                            "Opal": "Violet",
                            "Porcelain": "Pearl ring",
                            "Brushed silver": "Violet",
                        }[slot.material.name]
                    ]
    # The spherical glazed skins, triangulated lattice, and the three steel legs.
    pearl = Mesh()
    for z, r in [(93, 25.3), (272, 22.8), (342, 8.45)]:
        for j in range(17):
            v = -1.31 + j * 0.155
            w = v + 0.155
            for k in range(36):
                a = k * tau / 36 + (0.5 if j % 2 else 0) * tau / 36

                def pt(u, v):
                    return (r * cos(v) * cos(u), r * cos(v) * sin(u), z + r * sin(v))

                for b in [a - pi / 36, a + pi / 36]:
                    pearl.tube(
                        pt(a, v),
                        pt(b, w),
                        0.203,
                        "Porcelain" if j % 4 == 0 else "Steel • flange",
                        4,
                    )
                if k % 2 == 0 and j % 2:
                    ball(pearl, *pt(a, v), 0.29, "Porcelain", 4)
        for u in [-0.56, -0.42, -0.12, 0.05, 0.41, 0.52]:
            h = z + r * u
            rr = r * sqrt(1 - u * u) + 0.18
            pearl.loft(
                circle(rr, h, 48), circle(rr, h + 0.84, 48), "Violet" if night else "Steel • flange"
            )
    for j in range(3):
        a = tau * j / 3
        for q in [-0.31, 0.31]:
            u = 13 * cos(a + q)
            v = 13 * sin(a + q)
            pearl.tube((u, v, 16), (u, v, 269), 0.73, "Violet", 6)
        for z in (132, 160, 190, 220, 243):
            pearl.box(12 * cos(a), 12 * sin(a), z, 1.6, 4.1, 15.1, "Pearl ring", a)
    pearl.finish("东方明珠  |  点阵与球幕", D, (-569.6, 700.1, 0))
    # Riverside conference centre; symmetrical globe foyers flank a continuous colonnade.
    m = Mesh()
    m.box(0, 0, 0, 65, 146, 33, "Limestone")
    for side in [-1, 1]:
        y = side * 68
        r = 22.6 if side == 1 else 18.8
        m.box(0, y, 0, 66, 41, 19, "Stone")
        ball(m, 0, y, 27, r, "Glass pearl", 36, r * 0.96)
        for z in np.arange(21, 27 + r, 2):
            rr = sqrt(max(0, r * r - ((z - 27) / 0.96) ** 2)) + 0.15
            m.loft(circle(rr, z, 48, 0, y), circle(rr, z + 0.19, 48, 0, y), "Opal")
        for i in range(36):
            a = tau * i / 36
            for j in range(9):

                def p(t):
                    return (r * cos(a) * cos(t), y + r * sin(a) * cos(t), 27 + r * 0.96 * sin(t))

                m.tube(p(j * 0.17), p((j + 1) * 0.17), 0.145, "Brushed silver", 4)
        for z in [11.7, 20, 31, 33]:
            m.box(34 * side, 0, z, 0.54, 135, 0.57, "Band")
        for y in range(-57, 58, 6):
            m.box(33.2 * side, y, 6, 0.37, 4.58, 23, "Granite glass")
            m.box(33.81 * side, y + 2.95, 3, 1.8, 1.36, 27, "Limestone")
            m.box(34.81 * side, y + 2.95, 3, 0.19, 0.66, 25, "Band")
    m.finish("上海国际会议中心   |   Globe halls", D, (-851, 667, 0), -0.375)
    for x, y, r, h, col in [
        (-571, 105, 27, 185, "Gold wall"),
        (-556, 163, 24, 169, "Glass pearl"),
        (-512, 23, 31, 181, "Granite glass"),
    ]:

        def plan(k, z):
            if col != "Granite glass":
                return [
                    (x + k * r * cos(a), y + 1.23 * k * r * sin(a), z)
                    for a in np.linspace(0, tau, 48, endpoint=False)
                ]
            return [
                (x + r * k * u, y + r * k * v, z)
                for u, v in [(-1, -1), (0.78, -1), (1, -0.78), (1, 1), (-0.75, 1), (-1, 0.76)]
            ]

        m.loft(plan(1, 0.3), plan(1, h), col, cap="Stone")
        for j in range(3, h, 4):
            m.loft(
                plan(1.008, j),
                plan(1.008, j + 1.45),
                "City • west" if col != "Gold wall" else "Gold • champagne",
            )
            if j > h - 27 or j % 16 == 3:
                m.loft(
                    plan(1.013, j + 1.51),
                    plan(1.013, j + 1.95),
                    "Band" if col == "Gold wall" else "Beacon glass",
                )
        for j, p in enumerate(plan(1.011, 0)):
            m.tube(p, (*p[:2], h), 0.176, "Band" if col == "Gold wall" and j % 2 else "Opal", 5)
        m.loft(plan(1.018, h - 0.85), plan(1.018, h + 0.7), "Band")
        m.finish("滨江幕墙  |  " + col, D)
    # Deliberate skyline accents, kept separate from office interiors.
    from landmarks import JM, SW, AZ

    if night:
        for j in range(14, 603, 4):
            if not vivid and j % 12 != 2:
                continue
            # Sample coordinates directly from the same 144-module outer skin.
            ob = next(o for o in A.objects if "144 modules" in o.name)
            f = round(j / 605 * (len(ob.data.polygons) // 144 - 1))
            for i in range(144):
                p = ob.data.polygons[f * 144 + i]
                a, b, c, d = [tuple(ob.data.vertices[k].co) for k in p.vertices]
                g = scale([a, b, c, d], 1.0065)
                m.face(
                    (
                        g[0],
                        g[1],
                        morph(g[1], g[2], 0.23 if j > 559 else 0.092),
                        morph(g[0], g[3], 0.23 if j > 559 else 0.092),
                    ),
                    "Violet" if j >= 575 else "Band" if vivid else "Beacon glass",
                )
        m.finish("上海中心  |  楼层灯光", A)
        # Horizontal bands on the IFC pair.
        for x, y, r, h in [(-420, 332, 22, 250), (-332, 390, 26, 260)]:
            for j in range(38, h, 6):
                g = [
                    (
                        x + r * math.copysign(abs(cos(a)) ** 0.54, cos(a)),
                        y + r * 1.12 * math.copysign(abs(sin(a)) ** 0.54, sin(a)),
                        j,
                    )
                    for a in np.linspace(0, tau, 24, endpoint=False)
                ]
                m.loft(g, at(g, j + 0.88), "Band")
            m.finish("国金双塔  |  灯带 " + str(h), D)
    # Continuous quay lighting, trees and guard rails in actual shoreline order.
    banks = [
        [
            (-675, 0),
            (-773, 100),
            (-871, 180),
            (-901, 249),
            (-940, 300),
            (-978, 366),
            (-997, 448),
            (-999, 550),
            (-981, 618),
            (-939, 694),
            (-895, 755),
            (-836, 801),
            (-711, 880),
            (-541, 955),
        ],
        [
            (-1323, 100),
            (-1374, 220),
            (-1404, 320),
            (-1420, 429),
            (-1425, 534),
            (-1419, 651),
            (-1407, 730),
            (-1384, 824),
        ],
    ]
    rng = random.Random(1912)
    for k, g in enumerate(banks):
        side = 1 if not k else -1
        for (x, y), (u, v) in zip(g, g[1:]):
            l = hypot(u - x, v - y)

            def loc(t, b, h):
                return (
                    x + t * (u - x) + side * (v - y) / l * b,
                    y + t * (v - y) - side * (u - x) / l * b,
                    h,
                )

            m.strip(loc(0, 0, -1), loc(1, 0, -1), loc(1, 0, 4.2), loc(0, 0, 4.2), "Stone")
            m.strip(loc(0, 0, 4.2), loc(1, 0, 4.2), loc(1, 19, 4.2), loc(0, 19, 4.2), "Stone")
            for z in [4.6, 5.3]:
                m.tube(loc(0, 0, z), loc(1, 0, z), 0.083, "Steel • flange", 4)
            for j in range(int(l / 3)):
                f = j / int(l / 3)
                m.tube(loc(f, 0, 4.2), loc(f, 0, 5.4), 0.09, "Opal", 4)
                if j % 5 == 1:
                    m.tube(loc(f, 4, 4.2), loc(f, 4, 8.4), 0.106, "Obsidian", 5)
                    ball(m, *loc(f, 4, 8.5), 0.39, "Porcelain", 6)
                    m.box(*loc(f, -0.22, 2.9), 0.66, 2.1, 0.72, "Porcelain")
                if j % 2 == 0:
                    pt = loc(f, 14, 9)
                    m.tube(loc(f, 14, 4.2), pt, 0.22, "Steel • flange", 4)
                    for a in range(13):
                        ball(
                            m,
                            pt[0] + rng.uniform(-2.25, 2.25),
                            pt[1] + rng.uniform(-2.25, 2.25),
                            pt[2] + rng.uniform(-1.49, 1.5),
                            rng.uniform(0.85, 1.92),
                            "Leaf",
                            5,
                        )
        m.finish(["滨江大道", "中山东一路"][k] + "  |  岸线", E)
