from studio import *


def luminous(mode):
    night = mode in ("night", "violet")
    vivid = mode == "violet"
    c = collection("08   江岸灯光与屋顶   /   Practical lights")
    if night:
        for key, col in [
            ("Cathay", (0.89, 0.53, 0.289)),
            ("Rim", (2.18, 1.232, 0.681)),
            ("Quartz", (0.852, 1.054, 1.39)),
            ("Wine", (0.912, 0.186, 0.169)),
            ("Marine", (0.092, 0.54, 1.23)),
            ("Pearl LEDs", (0.862, 0.11, 2.68)),
        ]:
            p = 0.85 if vivid else 0.34
            material(key, tuple(v * p for v in col))
        for name in [
            "Limestone",
            "Portland stone",
            "Indiana limestone",
            "Bund piers",
            "Copper patina",
            "Glass pearl",
            "Leaf",
            "Stone",
        ]:
            t = M[name].node_tree
            em = next(n for n in t.nodes if n.type == "EMISSION" and n.name != "Distant air")
            prev = em.outputs[0].links[0].to_socket
            diff = node(t, "BsdfDiffuse", -160, 443)
            col = (
                (0.14, 0.22, 0.087)
                if name == "Leaf"
                else (0.089, 0.14, 0.14)
                if name == "Copper patina"
                else (0.5, 0.447, 0.354)
            )
            setin(diff, 0, rgb(col))
            mix = node(t, "AddShader", 48, 365)
            wire(t, em, 0, mix, 0)
            wire(t, diff, 0, mix, 1)
            t.links.new(mix.outputs[0], prev)

        def fill(p, target, w, size=5):
            d = bpy.data.lights.new("照壁 • amber", "AREA")
            d.shape = "DISK"
            d.size = size
            d.energy = w * 0.37
            d["arcade_balanced"] = True
            d.specular_factor = 0.0
            d.color = (1, 0.649, 0.343)
            d.use_custom_distance = True
            d.cutoff_distance = 52
            o = bpy.data.objects.new("照壁  |  Arcade", d)
            c.objects.link(o)
            o.visible_glossy = False
            o.visible_camera = False
            o.location = p
            o.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

        for x, y, h, w in [
            (-1460, 267, 31, 81),
            (-1470, 337, 36, 49),
            (-1477, 389, 34, 44),
            (-1442, 204, 24, 28),
            (-1487, 444, 22, 37),
            (-1500, 614, 53, 38),
            (-1499, 656, 65, 38),
        ]:
            for j in range(-2, 3):
                yy = y + w * j * 0.17
                xx = x - 0.143 * w * j * 0.17
                fill((xx + 6, yy, h * 0.31), (xx, yy, h * 0.7), 5300, 2.9)
                fill((xx + 5, yy, h + 2), (xx, yy, h - 4), 1700, 4)
        for x, y, z in [
            (-1457, 261, 41),
            (-1456, 275, 40),
            (-1461, 329, 53),
            (-1461, 342, 53),
            (-1469, 337, 69),
        ]:
            fill((x, y, z), (x - 10, y, z + 3), 11400, 5.8)
        for y in range(212, 430, 22):
            fill((-1398, y, 10), (-1418, y, 9), 1900, 7)
        for i in range(6):
            y = 600 + i * 25
            x = -879 + (y - 667) * 0.403
            fill((x - 12, y, 13), (x, y, 22), 18800, 7.2)
        S.cycles.use_light_tree = True
    m = Mesh()
    rng = random.Random(2784)
    # Metal ribs, vertical corner fins and residential floor lines in the first row.
    for obj in list(D.objects):
        if not obj.name.startswith(("楼群", "浦东与浦西")):
            continue
        geo = obj.data
        for poly in geo.polygons:
            if poly.loop_total != 4 or poly.normal.z > 0.05:
                continue
            a, b, bh, ah = [tuple(geo.vertices[i].co) for i in poly.vertices]
            x = (a[0] + b[0]) * 0.5
            y = (a[1] + b[1]) * 0.5
            if x > 330 or x < -970 or y > 1130 or y < -330 or bh[2] < 20:
                continue
            L = math.dist(a, b)
            z = bh[2]
            if L < 3:
                continue
            u = (b[1] - a[1]) / L
            v = (a[0] - b[0]) / L

            def pt(k, h, e=0.14):
                return (a[0] + (b[0] - a[0]) * k + u * e, a[1] + (b[1] - a[1]) * k + v * e, h)

            accent = (
                ["Cathay", "Quartz", "Marine", "Rim", "Wine"][round(z * 5) % 5] if night else "Opal"
            )
            if x > -380 and z < 100:
                continue
            for i in range(0, int(L / 2.6) + 1):
                f = i / max(1, int(L / 2.6))
                chosen = i % 4 == 0 and int(z * 3) % 4 == 0
                m.strip(
                    pt(f, 3),
                    pt(f + 0.37 / L, 3),
                    pt(f + 0.37 / L, z),
                    pt(f, z),
                    accent if chosen else "Stone",
                )
            for j in range(5, int(z), 4):
                col = accent if (j > z - 12 or j % 16 == 5) else "Stone"
                m.strip(
                    pt(0, j, 0.19),
                    pt(1, j, 0.19),
                    pt(1, j + 0.76, 0.19),
                    pt(0, j + 0.76, 0.19),
                    col,
                )
            if z > 80:
                m.strip(
                    pt(0.19, z - 6, 0.4),
                    pt(0.76, z - 6, 0.4),
                    pt(0.76, z - 4.78, 0.4),
                    pt(0.19, z - 4.78, 0.4),
                    accent,
                )
    m.finish("建筑立面二次分格   |   Riverside facade fins", c)
    if night:
        for i in range(3):
            a = tau * i / 3
            for s in (-1, 0, 1):
                x = -569.6 + 13.5 * cos(a + s * 0.16)
                y = 700.1 + 13.5 * sin(a + s * 0.16)
                m.tube((x, y, 12), (x, y, 275), 0.57, "Pearl LEDs" if vivid else "Quartz", 4)
        for z, r in [(93, 25.65), (272, 23.1)]:
            for j in range(15):
                a = (j - 7) * 0.16
                h = z + r * sin(a)
                w = r * cos(a)
                g = circle(w, h, 56, -569.6, 700.1)
                m.loft(g, at(g, h + 0.64), "Pearl LEDs" if vivid else "Pearl ring")
        m.finish("明珠  |  球面灯阵", c)
        for k in range(1, 44):
            a = k * 0.131
            m.box(-893 + cos(a) * 25, 408 + sin(a) * 25, 59, 1.1, 0.87, 15, "Quartz")
        for j in range(300):
            a = j / 300
            x = -991 + 64 * (a - 0.55) ** 2 * 5
            y = 300 + a * 346
            if 357 < y < 635:
                m.box(x, y, 6.1, 0.43, 0.46, 0.35, "Quartz" if j % 5 else "Rim")
        m.finish("陆家嘴  |  岸灯", c)
