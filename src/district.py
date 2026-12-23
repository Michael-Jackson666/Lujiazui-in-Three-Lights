"""© OpenStreetMap contributors. OSM tile footprints in local plan coordinates.
Unspecified heights are inferred visually, with deterministic decor per building.
"""

from studio import *
import gzip
import streets


def orient():
    with gzip.open(ROOT / "data/pudong.json.gz", "rt", encoding="utf-8") as f:
        raw = json.load(f)
    return {
        name: [(tag, [(x + 405, y - 223) for x, y in g]) for tag, g in v] for name, v in raw.items()
    }


def pearl():
    b = Mesh()

    def pole(z, t, r, w, col):
        b.loft(circle(r, z, 36), circle(w, t, 36), col, cap=col)

    for j in range(3):
        a = j * tau / 3
        x = 9 * cos(a)
        y = 9 * sin(a)
        b.tube((x, y, 0), (x, y, 286), 4.6, "Stone", 20)
        b.tube((x * 8, y * 8, 0), (x, y, 107), 4.55, "Opal", 20)
        b.tube((x * 1.36, y * 1.36, 100), (x * 1.36, y * 1.36, 269), 0.8, "Porcelain", 6)
        ball(b, x * 8, y * 8, 10, 10, "Garnet")
    for z in (140, 161, 182, 203, 224):
        ball(b, 0, 0, z, 13.75, "Steel • flange", 16, 8.5)
        pole(z - 0.65, z + 0.65, 13.93, 13.93, "Warm line")
    for z, r in [(93, 25), (272, 22.5), (342, 8)]:
        ball(b, 0, 0, z, r, "Garnet", 36)
        for s in [-0.49, -0.29, 0, 0.28, 0.48]:
            w = r * sqrt(1 - s * s) + 0.12
            pole(z + r * s - 0.53, z + r * s + 0.53, w, w, "Neon" if s else "Porcelain")
    pole(270, 344, 6.3, 4, "Opal")
    pole(348, 407, 4, 2.35, "Porcelain")
    pole(407, 468, 2.35, 0.28, "Brushed silver")
    for j in range(13):
        z = 354 + j * 8.45
        pole(z, z + 3, 4 - (z - 350) * 0.029, 4 - (z - 350) * 0.029, "Neon")
    ball(b, 0, 0, 468, 0.9, "Beacons", 8)
    b.finish("东方明珠   |   Oriental Pearl", D, (-569.6, 700.1, 0))


def build():
    raw = orient()
    city = Mesh()
    roof = Mesh()
    close = Mesh()
    base = Mesh()
    lights = Mesh()
    base.face(
        [
            (-11500, -11500, -0.7),
            (11500, -11500, -0.7),
            (11500, 11500, -0.7),
            (-11500, 11500, -0.7),
        ],
        "Slate",
    )
    for layer, m, z in [("water", "River", -0.34), ("landcover", "Leaf", -0.27)]:
        for t, g in raw[layer]:
            if len(g) > 2 and streets.area(g) < -80:
                base.face(at(g, z + random.random() * 0.012)[::-1], m)
    base.finish("浦江水系与绿地   |   River", E)
    n = 0
    seen = set()
    for tag, g in raw["building"]:
        x, y = streets.center(g)
        d = hypot(x, y)
        s = -streets.area(g)
        h = tag["render_height"]
        if (
            (-1580 < x < -1430 and 195 < y < 734)
            or (-920 < x < -796 and 598 < y < 751)
            or (-640 < x < -490 and 71 < y < 145)
            or (-570 < x < -466 and 0 < y < 64)
        ):
            continue
        if x < -1450 and x > -1950 and y > 128 and y < 862 and h > 100:
            h = 48
        if d > 3750 or s < 110 or (d > 1900 and s < 262):
            continue
        if min(hypot(x - a, y - b) for a, b in [(0, 0), (14, 183), (171, 108), (-570, 700)]) < 55:
            continue
        if tag["render_min_height"] > 4:
            continue
        key = round(x / 5), round(y / 5), round(s / 100)
        if key in seen:
            continue
        seen.add(key)
        if h == 5:
            if x < -530 and y > 390 and y < 850 and x > -980:
                h = 21 if x < -630 else 34
            elif x < -1390 and x > -2000 and -50 < y < 940:
                h = random.choice([16, 24, 28, 33, 43])
            elif d < 320:
                h = random.choice([16, 21, 27, 32])
            elif s > 4500:
                h = random.choice([18, 23, 29, 33])
            elif s < 440:
                h = random.choice([7, 12, 19, 22])
            else:
                cbd = y > 35 and x < 1040 and d < 1300
                h = random.choice(
                    [48, 89, 104, 118, 162, 169, 184, 105, 84, 125, 53]
                    if cbd
                    else [12, 18, 21, 21, 25, 33, 39, 53, 63, 74, 95, 114]
                )
        h += random.uniform(-0.5, 0.5)
        g = g[::-1]
        c = random.choice(
            ["City • east", "City • west", "City • slate"]
            if h > 70
            else ["City • concrete", "City • housing", "City • west", "City • housing"]
        )
        n += 1
        tall = h > 84 and d < 1800
        city.loft(
            at(g, -0.5),
            at(g, h),
            c,
            random.uniform(1.4, 2.8),
            random.uniform(3.1, 4.6),
            random.randrange(63),
            "Terrace" if h > 50 else "Stone",
        )
        if tall or (d < 1300 and s > 500):
            k = random.uniform(0.36, 0.74)
            top = scale(g, k, h, (x, y))
            h2 = h + random.uniform(3, 9)
            roof.loft(top, at(top, h2), "Steel • flange" if h > 50 else "Stone", cap="Stone")
            for i in range(random.randint(1, 4)):
                a, b, _ = random.choice(top)
                roof.box(
                    (a + x) / 2,
                    (b + y) / 2,
                    h2,
                    random.uniform(2, 5),
                    random.uniform(2, 6),
                    1.8,
                    "Steel • flange",
                )
            if tall:
                col = random.choice(["Warm line", "Porcelain", "Opal", "Ice", "Stone", "Lobby"])
                if random.random() < 0.43:
                    roof.loft(scale(g, 1.003, h - 0.9, (x, y)), scale(g, 1.003, h, (x, y)), col)
                if s < 3100 and random.random() < 0.55:
                    for j, (a, b) in enumerate(g[:: max(1, len(g) // 7)]):
                        roof.tube((a, b, 3), (a, b, h), 0.6, "Steel • flange", 4)
                        if random.random() < 0.35:
                            roof.tube((a, b, h * 0.2), (a, b, h), 0.69, col, 4)
                if h > 122:
                    roof.box(x, y, h2, 0.48, 0.48, 8, "Brushed silver")
                    roof.box(x, y, h2 + 8, 0.72, 0.72, 0.76, "Beacons")
                if d < 1150:
                    step = random.choice([4.5, 8, 12, 22])
                    for floor in np.arange(8, h - 3, step):
                        roof.loft(
                            scale(g, 1.005, floor, (x, y)),
                            scale(g, 1.005, floor + 0.45, (x, y)),
                            "Stone",
                        )
        if n % 700 == 0:
            city.finish("楼群  |  Block %02d" % (n // 700), D)
    city.finish("浦东与浦西   |   City", D)
    roof.finish("屋顶机房与天际线   |   MEP", D)
    print("MAP BUILDINGS", n)
    road = Mesh()
    lamps = Mesh()
    traffic = Mesh()
    n = 0
    for t, g in raw["transportation"]:
        w = {
            "motorway": 16,
            "trunk": 15,
            "primary": 12,
            "secondary": 11,
            "minor": 7,
            "tertiary": 9,
            "service": 4,
            "path": 2,
        }.get(t.get("class"))
        if not w or t.get("brunnel") == "tunnel" or t.get("layer", 0) < 0:
            continue
        x, y = streets.center(g)
        if hypot(x, y) > (3800 if w >= 11 else 1550 if w >= 6 else 640):
            continue
        if t.get("oneway"):
            w *= 0.72
        z = -0.07 + w * 0.019 + random.random() * 0.015 + (6 if t.get("brunnel") == "bridge" else 0)
        for a, b in zip(g, g[1:]):
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            L = hypot(dx, dy)
            if L < 0.5:
                continue

            def q(f, k, h=0):
                return (a[0] + dx * f - dy * k / L, a[1] + dy * f + dx * k / L, z + h)

            line(road, q(0, 0), q(1, 0), w, "Asphalt" if w >= 5 else "Stone")
            if w < 5:
                continue
            n += 1
            if w > 6:
                line(road, q(0, 0, 0.036), q(1, 0, 0.036), 0.23, "Stone")
                for side in [-1, 1]:
                    line(
                        road,
                        q(0, w * 0.46 * side, 0.03),
                        q(1, w * 0.46 * side, 0.03),
                        0.18,
                        "Jin • steel",
                    )
                    for j in range(int(L / 29 + random.random())):
                        p = q(min(0.99, (j + 0.42) * 29 / L), w * 0.46 * side, 6.35)
                        lamps.box(*p, 1.65, 0.75, 0.52, "Sodium" if (n // 20) % 2 else "Headlight")
                        if hypot(x, y) < 950:
                            lamps.tube((p[0], p[1], z), p, 0.106, "Steel • flange", 4)
                    for j in range(int(L / random.uniform(12, 38) + random.random())):
                        f = random.random()
                        k = w * side * random.uniform(0.14, 0.33)
                        if hypot(x, y) < 1550:
                            traffic.box(
                                *q(f, k, 0.1),
                                4,
                                1.87,
                                1.22,
                                random.choice(["Opal", "Stone", "Terrace", "Obsidian"]),
                                atan2(dy, dx),
                            )
                        for sign, col in [(1, "Tail"), (-1, "Headlight")]:
                            line(
                                traffic,
                                q(f + side * sign * 1.36 / L, k, 1.35),
                                q(f + side * sign * 2.34 / L, k, 1.35),
                                1.53,
                                col,
                            )
    print("MAP SEGMENTS", n)
    road.finish("道路与桥梁   |   Road network", E)
    lamps.finish("沿街路灯   |   Street lights", E)
    traffic.finish("晚高峰   |   Traffic", E)
    # A restrained backdrop beyond the extract to keep the high-angle skyline continuous.
    rng = random.Random(314)
    for i in range(5400):
        a = rng.random() * tau
        r = rng.uniform(3260, 8800)
        x = r * cos(a)
        y = r * sin(a)
        if -3780 < x < 3940 and -2980 < y < 2650 and r < 3700:
            continue
        w = rng.uniform(18, 57)
        h = rng.choice([21, 29, 32, 40, 68, 79, 99, 130, 156, 210]) * rng.uniform(0.6, 1.1)
        close.box(
            x,
            y,
            -0.6,
            w,
            rng.uniform(20, 62),
            h,
            rng.choice(["City • west", "City • east", "City • housing", "City • slate"]),
            a,
        )
    close.finish("远景延伸   |   Indicative skyline", D)
    pearl()
    # A denser tree line and low-rise terraces at the river and central park.
    m = Mesh()
    rng = random.Random(2319)
    for t, g in raw["landcover"]:
        x, y = streets.center(g)
        if hypot(x, y) > 1490 or streets.area(g) > -120:
            continue
        for a, b in zip(g, g[1:] + g[:1]):
            L = math.dist(a, b)
            for i in range(int(min(30, L / 8))):
                u, v = morph(a, b, i * 8 / L)
                if min(hypot(u - cx, v - cy) for cx, cy in [(60, 95), (-1390, 442)]) < 65:
                    continue
                h = rng.uniform(2, 5)
                if -1070 < u < -634 and -36 < v < 1030:
                    continue  # Custom quay has the accurate second row.
                ball(m, u, v, h + 1, h, "Leaf", 5)
    m.finish("中央绿地与行道树", E)
