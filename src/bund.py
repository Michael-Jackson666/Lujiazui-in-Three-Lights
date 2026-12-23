"""The Bund façades from the river. Local +X faces the promenade."""

from studio import *


def embankment(night):
    W = collection("07   外滩   /   The Bund")
    cut = "Granite glass"
    lit = "Quiet rooms"
    lamp = "Band"
    cap = "Copper patina"
    wall = "Indiana limestone"
    edge = "Portland stone"
    material(wall, (0.195, 0.163, 0.125), (0.038, 0.032, 0.025))
    material(edge, (0.325, 0.274, 0.202), (0.052, 0.046, 0.044))
    material("Clockface", (0.67, 0.567, 0.39), (0.031, 0.032, 0.034))
    rng = random.Random(93)
    for title, x, y, w, z, n in [
        ("工部局街角", -1449, 204, 28, 24, 5),
        ("汇丰银行大楼", -1467, 267, 81, 31, 6),
        ("江海关钟楼", -1477, 337, 49, 36, 8),
        ("交通银行大楼", -1484, 389, 44, 34, 6),
        ("华俄道胜银行", -1494, 444, 39, 22, 4),
        ("台湾银行", -1497, 481, 25, 21, 4),
        ("字林大楼", -1502, 510, 27, 34, 7),
        ("麦加利银行", -1506, 536, 21, 27, 6),
        ("汇中饭店", -1507, 564, 33, 30, 6),
        ("沙逊大厦", -1507, 614, 41, 53, 11),
        ("中国银行", -1506, 656, 39, 65, 14),
        ("横滨正金银行", -1500, 693, 29, 27, 5),
        ("扬子大楼", -1494, 724, 25, 27, 5),
    ]:
        m = Mesh()
        hr = z / n

        def block(cx, cy, h, u, v, d, col):
            m.box(cx, cy, h, u, v, d, col)

        block(-21, 0, 0, 55, w, z, wall)
        block(-16, 0, z, 29, w * 0.77, 3, "Stone")
        # Horizontal stone joints, sills, and projected cornices
        for level in (0, 1, 2, n - 1, n):
            for dz, k in ((0, 0.58), (0.71, 0.18)):
                block(6.66, 0, hr * level + dz, 1.2, w + 0.55, k, edge)
        for i in range(1, int(z / 0.82)):
            block(6.515, 0, i * 0.82, 0.045, w, 0.044, "Stone")
        count = round(w / 3.38)
        for i in range(count):
            Y = (i + 0.5 - count / 2) * w / count
            for j in range(n):
                Z = j * hr + 0.82
                col = lit if night and rng.random() < 0.29 else cut
                width = 1.77 if j else 1.93
                block(6.597, Y, Z, 0.17, width, hr * 0.61, col)
                block(6.771, Y, Z - 0.16, 0.5, width + 0.54, 0.19, edge)
                block(6.725, Y, Z + 0.42 * hr, 0.17, width, 0.095, "Bund piers")
                block(6.73, Y, Z, 0.16, 0.064, hr * 0.61, "Bund piers")
                for s in [-1, 1]:
                    block(
                        6.739,
                        Y + s * (width / 2 + 0.092),
                        Z - 0.152,
                        0.38,
                        0.159,
                        0.62 * hr + 0.24,
                        edge,
                    )
                if j == 0:
                    for k in range(9):

                        def pt(a):
                            return (
                                6.8,
                                Y + (width * 0.5) * cos(a),
                                Z + hr * 0.61 + (width * 0.49) * sin(a),
                            )

                        m.tube(pt(k * pi / 9), pt((k + 1) * pi / 9), 0.142, edge, 5)
            if i % 2 == 0:
                block(6.9, Y + w / count * 0.5, hr * 2, 0.73, 0.55, z - hr * 3, edge)
                if night:
                    block(7.33, Y + w / count * 0.5, hr * 2, 0.1, 0.16, z - hr * 3, "Lobby")
        for j in range(2):
            X = 7.25 + 1.22 * j
            block(X, 0, 0, 2.4, w * 0.97, 0.86 - j * 0.34, edge)
        if y in (267, 337):
            qty = 6 if y == 267 else 8
            for i in range(qty):
                v = (i - (qty - 1) / 2) * 4.42
                m.tube((8.06, v, 7), (8.06, v, z - 6.2), 0.754, edge, 14, 0.61)
                for h in (6.46, 6.89, 7.55, z - 7.65, z - 7.22, z - 6.8):
                    m.tube((8.06, v, h), (8.06, v, h + 0.39), 0.947, wall, 14)
                if night:
                    m.tube((8.88, v, 7), (8.75, v, z - 6.3), 0.16, lamp, 6)
            block(7.25, 0, z - 6.47, 4.6, qty * 4.44, 0.724, edge)
            block(7.25, 0, z - 5.77, 4.78, qty * 4.49, 0.11, lamp if night else edge)
        if y == 267:
            # Drum and half-dome
            for h, r, d, col in [
                (31, 16.1, 3, wall),
                (34, 13.55, 8.45, edge),
                (41.87, 14.55, 1.4, wall),
            ]:
                g = circle(r, h, 36, -10, 0)
                m.loft(g, at(g, h + d), col, cap=col)
            for k in range(24):
                a = k * tau / 24
                cx = -10 + 13.65 * cos(a)
                cy = 13.65 * sin(a)
                m.tube((cx, cy, 34), (cx, cy, 42.1), 0.57, edge, 8)
            for i in range(13):

                def dome(k):
                    return circle(
                        13.6 * cos(1.39 * k / 13), 43.27 + 11.7 * sin(1.39 * k / 13), 36, -10, 0
                    )

                m.loft(dome(i), dome(i + 1), cap)
            for j in range(16):
                a = j * tau / 16

                def arc(u):
                    return (
                        -10 + 13.66 * cos(u) * cos(a),
                        13.66 * cos(u) * sin(a),
                        43.27 + 11.83 * sin(u),
                    )

                for k in range(9):
                    m.tube(arc(k * 0.156), arc((k + 1) * 0.156), 0.132, edge, 4)
            m.tube((-10, 0, 54), (-10, 0, 58), 2.5, wall, 12)
            m.tube((-10, 0, 58), (-10, 0, 58.8), 3.1, edge, 12)
            m.tube((-10, 0, 58.8), (-10, 0, 64), 0.56, cap, 9, 0.2)
        if y == 337:
            for h, u, d, col in [
                (36, 29, 6, wall),
                (42, 25, 4, edge),
                (46, 19, 10, wall),
                (56, 20, 1.2, edge),
                (57.2, 16.8, 13.4, wall),
                (70.6, 18, 1.5, edge),
                (72.1, 12.9, 2, cap),
            ]:
                block(-3, 0, h, u, u, d, col)
                if night:
                    block(-3, 0, h + d - 0.3, u + 0.32, u + 0.32, 0.28, lamp)
            for v in [-6, -3, 0, 3, 6]:
                block(6.55, v, 47, 0.12, 1.14, 8, cut)
            for i in range(4):
                a = i * pi / 2

                def face(r, b, u, v):
                    return (
                        -3 + (8.5 + r) * cos(a) - sin(a) * u,
                        (8.5 + r) * sin(a) + cos(a) * u,
                        63.9 + v + b,
                    )

                m.tube(face(0.1, 0, 0, 0), face(0.43, 0, 0, 0), 5.27, cut, 48)
                m.tube(face(0.43, 0, 0, 0), face(0.51, 0, 0, 0), 4.84, "Clockface", 48)
                for k in range(12):
                    u, v = sin(k * tau / 12), cos(k * tau / 12)
                    m.tube(
                        face(0.56, 0, u * 3.68, v * 3.68),
                        face(0.56, 0, u * 4.59, v * 4.59),
                        0.159,
                        "Obsidian",
                        5,
                    )
                for u, v in [(3.2, 1.58), (-2.07, 1.23)]:
                    m.tube(face(0.61, 0, 0, 0), face(0.61, 0, u, v), 0.185, "Obsidian", 6)
            m.tube((-3, 0, 74), (-3, 0, 79), 7.3, cap, 8, 4.6)
            m.tube((-3, 0, 79), (-3, 0, 84), 3.4, wall, 8, 2.9)
            m.tube((-3, 0, 84), (-3, 0, 90), 0.245, edge, 8)
        if y in (614, 656):
            block(-7, 0, z, 22, 24, 7, wall)
            if y == 614:
                m.tube((-7, 0, z + 7), (-7, 0, 77), 16, cap, 4, 1.1)
            else:
                block(-7, 0, 72, 19, 20, 3, cap)
                block(-7, 0, 75, 17, 18, 2, edge)
        m.finish(title, W, (x, y, 0), 0.143 if y < 520 else -0.02)
