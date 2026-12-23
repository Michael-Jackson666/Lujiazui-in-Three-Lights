"""Passenger launches and plane trees on the two promenades. Units are metres."""

from studio import *
import bmesh


def _paint(name, parent, base, diffuse=None, gloss=None):
    # Keep the phase's existing aerial perspective, sun response and falloff.
    m = M[parent].copy()
    m.name = "浦江 | " + name
    M[name] = m
    for n in m.node_tree.nodes:
        if n.type == "EMISSION" and n.name != "Distant air":
            setin(n, 0, rgb(base))
            setin(n, 1, 1.0)
        elif n.type == "BSDF_DIFFUSE" and diffuse:
            setin(n, 0, rgb(diffuse))
        elif "Anisotropic" in n.bl_idname and gloss:
            setin(n, 0, rgb(gloss))
            setin(n, "Roughness", 0.21)


def _palette(phase):
    night = phase in ("night", "violet")
    dk = 1 if night else 0.42 if phase == "sunset" else 0.05
    _paint(
        "Ivory", "Stone", (0.127, 0.113, 0.09) if night else (0.21, 0.22, 0.21), (0.60, 0.58, 0.52)
    )
    _paint("Teak", "Stone", (0.073, 0.037, 0.012), (0.27, 0.143, 0.056))
    _paint("Hull", "Obsidian", (0.005, 0.012, 0.024), (0.016, 0.039, 0.065), (0.046, 0.069, 0.08))
    _paint(
        "Wake", "Stone", (0.091, 0.098, 0.112) if night else (0.27, 0.31, 0.31), (0.46, 0.51, 0.53)
    )
    _paint(
        "Wash",
        "Stone",
        (0.037, 0.048, 0.071) if night else (0.153, 0.211, 0.23),
        (0.25, 0.34, 0.34),
    )
    for i, color in enumerate(
        [(0.016, 0.034, 0.052), (0.47, 0.198, 0.073), (1.2, 0.57, 0.19), (1.89, 1.03, 0.44)]
    ):
        _paint(
            "Salon" + str(i),
            "Opal",
            tuple(c * dk for c in color),
            (0.022, 0.047, 0.056),
            (0.094, 0.153, 0.191),
        )
    _paint("Deck LED", "Warm line", tuple(c * dk for c in (1.85, 0.86, 0.29)), (0.5, 0.34, 0.15))
    _paint("Port light", "Warm line", (2.5, 0.036, 0.008))
    _paint("Starboard light", "Warm line", (0.019, 1.67, 0.48))
    for i, (a, b) in enumerate(
        [
            ((0.006, 0.016, 0.013), (0.028, 0.071, 0.034)),
            ((0.011, 0.028, 0.019), (0.063, 0.134, 0.042)),
            ((0.023, 0.046, 0.029), (0.101, 0.194, 0.05)),
            ((0.048, 0.073, 0.031), (0.161, 0.223, 0.057)),
            ((0.07, 0.101, 0.049), (0.239, 0.31, 0.091)),
        ]
    ):
        _paint("Plane" + str(i), "Leaf", tuple(c * (0.43 if night else 1.0) for c in a), b)


def _round(a, b, r, z):
    # Half beam r, four quarter circles with short straight end faces.
    k = min(r * 0.74, (b - a) * 0.32)
    return [
        (x + k * cos(t), y + k * sin(t), z)
        for j, (x, y) in enumerate(
            ((b - k, -r + k), (b - k, r - k), (a + k, r - k), (a + k, -r + k))
        )
        for t in (j * pi / 2 + q * pi / 8 for q in (-4, -3, -2, -1, 0))
    ]


def _rail(m, ring, luxe):
    z = ring[0][2]
    for h in (0.54, 1.02) if luxe else (1.01,):
        m.loft(at(ring, z + h), at(ring, z + h + 0.092), "Ivory")
    for a, b in zip(ring, ring[1:] + ring[:1]):
        n = max(1, math.ceil(math.dist(a, b) / 2.4))
        for j in range(n):
            p = morph(a, b, j / n)
            m.tube(p, (*p[:2], z + 1.05), 0.047, "Ivory", 4)


def _wake(m, L, w, rng):
    # Two narrow bow crests and tapering train of broken stern waves over
    # the water plane at -0.34. No time-dependent random sampling.
    for s in (-1, 1):
        for j in range(4):
            count = 36 if j else 25
            prev = None
            for k in range(count + 1):
                t = k / count
                x = L * (0.44 - 0.94 * t if j == 0 else -0.43 - (1.2 + 0.18 * j) * t)
                y = w * ((0.48 + 0.85 * t) if j == 0 else (0.11 * j + (0.22 + 0.54 * j) * t))
                y += 0.32 * sin(17 * t + j) + rng.uniform(-0.25, 0.25)
                z = -0.279 + 0.014 * j + 0.025 * sin(t * 10 + j)
                r = (0.3 if j == 0 else 1.02) * (1 - t) ** 0.75 * rng.uniform(0.56, 1.39)
                edge = [(x, s * (y + d * r), z + (0.052 if d == 0 else 0)) for d in (-1, 0, 1)]
                if prev and (t < 0.47 or rng.random() > t * 0.68):
                    for i in (0, 1):
                        m.strip(
                            prev[i],
                            prev[i + 1],
                            edge[i + 1],
                            edge[i],
                            "Wake" if i and t < 0.69 else "Wash",
                        )
                prev = edge


def _ship(L, j):
    m = Mesh()
    rng = random.Random(7411 + j)
    w = L * 0.177
    luxe = L >= 60
    # Flared bow, narrow waterline, rubbing strake and continuous sheer.
    hull = [
        (-0.49, -0.33),
        (-0.46, -0.48),
        (-0.36, -0.5),
        (0.22, -0.5),
        (0.312, -0.46),
        (0.392, -0.369),
        (0.455, -0.217),
        (0.50, 0),
    ]
    g = [(L * x, w * y) for x, y in hull + [(x, -y) for x, y in hull[-2::-1]]]
    m.loft(scale(g, 0.917, -0.94), at(g, 1.44), "Hull")
    m.loft(at(g, 1.44), scale(g, 1.006, 1.67), "Ivory")
    m.loft(scale(g, 1.006, 1.67), at(g, 1.9), "Hull", cap="Teak")
    _rail(m, scale(g, 0.964, 1.9), luxe)
    for side in (-1, 1):
        for i in range(int(L * 0.31)):
            x = -0.338 * L + i * 1.76
            m.tube(
                (x, side * w * 0.457, 0.88),
                (x, side * w * 0.506, 0.88),
                0.192,
                "Salon1" if i % 4 else "Salon0",
                7,
            )
    levels = 2 if L >= 45 else 1
    for level in range(levels):
        z = 1.9 + level * 2.86
        a = -(0.43 - 0.048 * level) * L
        b = (0.31 - 0.039 * level) * L
        r = (0.386 - 0.057 * level) * w
        ring = _round(a, b, r, z)
        m.loft(ring, at(ring, z + 2.58), "Hull", cap="Teak")
        for side in (-1, 1):
            lo = a + r * 0.78
            hi = b - r * 0.78
            n = max(4, round((hi - lo) / 2.35))
            pitch = (hi - lo) / n
            for i in range(n):
                x = lo + (i + 0.5) * pitch
                if not i % 3:
                    room = rng.choice([0, 1, 2, 2, 3])
                col = "Salon" + str(rng.choice([room, room, room, 1, 2]))
                m.box(x, side * (r + 0.025), z + 0.49, pitch - 0.18, 0.075, 1.62, col)
                m.box(x - pitch * 0.5, side * (r + 0.09), z, 0.123, 0.13, 2.57, "Ivory")
                if i % 4 == 0:
                    m.box(x, side * (r + 0.088), z + 0.47, 0.084, 0.12, 1.73, "Teak")
            m.box((lo + hi) / 2, side * (r + 0.115), z + 2.19, hi - lo, 0.09, 0.114, "Deck LED")
        roof = _round(a - 0.013 * L, b + 0.008 * L, r + w * 0.053, z + 2.56)
        m.loft(roof, at(roof, z + 2.86), "Ivory", cap="Teak")
        _rail(m, at(roof, z + 2.86), luxe)
    # Raked wheelhouse glazing, flying bridge, radar arch and navigation lights.
    z = 1.9 + 2.86 * levels
    ring = _round(0.069 * L, 0.246 * L, w * 0.242, z)
    m.loft(ring, at(ring, z + 0.74), "Ivory")
    upper = scale(ring, 1.14, z + 1.99, (0.14 * L, 0))
    m.loft(at(ring, z + 0.74), upper, "Salon0")
    for p, q in zip(ring[::2], upper[::2]):
        m.tube((*p[:2], z + 0.72), q, 0.082, "Ivory", 4)
    m.loft(upper, at(upper, z + 2.29), "Ivory", cap="Ivory")
    for side in (-1, 1):
        m.box(
            L * 0.164,
            side * w * 0.285,
            z + 2.14,
            0.52,
            0.27,
            0.25,
            "Port light" if side == 1 else "Starboard light",
        )
        m.tube(
            (0.077 * L, side * 1.29, z + 2.28), (0.05 * L, side * 0.71, z + 3.6), 0.138, "Ivory", 6
        )
    m.box(0.05 * L, 0, z + 3.55, 0.51, 2.3, 0.22, "Ivory")
    m.tube((0.05 * L, 0, z + 3.75), (0.05 * L, 0, z + 4.92), 0.077, "Hull", 6)
    ball(m, 0.05 * L, 0, z + 4.94, 0.171, "Deck LED", 8)
    if luxe:
        # Glass canopy with a light overhang above the aft viewing deck.
        roof = _round(-0.318 * L, 0.012 * L, w * 0.264, z + 2.19)
        m.loft(roof, at(roof, z + 2.44), "Ivory", cap="Ivory")
        for side in (-1, 1):
            for i in range(6):
                u = L * (-0.286 + 0.053 * i)
                m.tube(
                    (u, w * 0.22 * side, z), (u - 0.43, w * 0.24 * side, z + 2.2), 0.11, "Ivory", 5
                )
                m.box(u, w * 0.157 * side, z, 1.73, 0.62, 0.75, "Teak")
            m.box(-0.153 * L, w * 0.261 * side, z + 2.1, 0.268 * L, 0.12, 0.133, "Deck LED")
    _wake(m, L, w, rng)
    return m


def _crown(m, rng, x, y, z, r, tone):
    # Interlocking irregular clusters with brighter sun-facing top leaves.
    a = rng.uniform(-pi, pi)
    outline = [a + i * tau / 6 + rng.uniform(-0.19, 0.19) for i in range(6)]
    lo = [
        (x + 0.8 * r * cos(t), y + 0.8 * r * sin(t), z + r * rng.uniform(-0.52, -0.19))
        for t in outline
    ]
    hi = [
        (x + r * cos(t + 0.36), y + r * sin(t + 0.36), z + r * rng.uniform(0.17, 0.55))
        for t in outline
    ]
    base = (x - 0.12 * r, y, z - 0.9 * r)
    tip = (x + 0.21 * r, y, z + r * rng.uniform(0.83, 1.17))
    for i in range(6):
        m.face([base, lo[i], lo[i - 1]], "Plane" + str(max(0, tone - 1)))
        m.strip(lo[i - 1], lo[i], hi[i], hi[i - 1], "Plane" + str(max(0, tone - rng.randrange(2))))
        m.face([hi[i - 1], hi[i], tip], "Plane" + str(min(4, tone + rng.randrange(2))))


def _groves(col):
    rng = random.Random(1709)
    total = 0
    for ob in list(E.objects):
        if not ob.name.endswith("岸线"):
            continue
        geo = ob.data
        idx = geo.materials.find("Leaf")
        if idx < 0:
            continue
        centers = [
            tuple(p.center)
            for p in geo.polygons
            if p.normal.z > 0.98 and abs(p.center.z - 9) < 0.01
        ]
        if not centers:
            continue
        # Mesh.face emits separate vertices per polygon. Remove only the
        # original low-poly crowns and preserve the quay, trunks and lights.
        bm = bmesh.new()
        bm.from_mesh(geo)
        verts = [v for p in bm.faces if p.material_index == idx for v in p.verts]
        bmesh.ops.delete(bm, geom=verts, context="VERTS")
        bm.to_mesh(geo)
        bm.free()
        geo.update()
        m = Mesh()
        for x, y, z in centers:
            near = x < -1300 and 148 < y < 535
            n = 28 if near else 13
            radius = rng.uniform(2.19, 3.27)
            top = z + rng.uniform(0.24, 2.66)
            a = rng.uniform(0, tau)
            for j in range(n):
                t = a + j * 2.399963
                u = math.sqrt((j + 0.5) / n)
                r = u * radius
                h = top + radius * (0.47 - u * u * 0.82) + rng.uniform(-0.69, 0.69)
                tx = x + cos(t) * r
                ty = y + sin(t) * r
                if j % 4 == 0:
                    m.tube((x, y, z - 1.57), (tx, ty, h), 0.129, "Teak", 4, 0.053)
                _crown(
                    m,
                    rng,
                    tx,
                    ty,
                    h,
                    rng.uniform(0.68, 1.4) * (1.06 if near else 1.24),
                    min(3, max(1, int(2.32 + 0.57 * (h - top) + rng.uniform(-0.77, 0.93)))),
                )
        total += len(m.f)
        m.finish("梧桐 | " + ob.name, col)
    return total


def boats(phase):
    col = collection("09   浦江夜游   /   Harbor")
    _palette(phase)
    total = 0
    # Nominal lengths from the original quays.port fleet. Reuse every
    # original centerline except the featured vessel, referenced at f528.
    sizes = (43, 29, 63, 49, 34, 51, 79, 66, 50, 41, 36)
    for old in list(E.objects):
        if not old.name.startswith("浦江航船"):
            continue
        j = int(old.name.split()[-1]) - 1
        angle = old.rotation_euler.z
        speed = 3.5 + 0.15 * j
        curve = old.animation_data.action.layers[0].strips[0].channelbags[0].fcurves
        x, y = [
            next(fc for fc in curve if fc.data_path == "location" and fc.array_index == i).evaluate(
                1
            )
            for i in (0, 1)
        ]
        ref = 1
        if j == 7:
            x, y, angle, speed, ref = -1224, 500, -1.538, 5.2, 528
        m = _ship(sizes[j], j)
        total += len(m.f)
        ob = m.finish("观光轮  %02d" % (j + 1), col, (x, y, 0), angle)
        for frame in (1, 960):
            u = (frame - ref) / 24 * speed
            ob.location = (x + u * cos(angle), y + u * sin(angle), 0)
            ob.keyframe_insert(data_path="location", frame=frame)
        for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for key in fc.keyframe_points:
                key.interpolation = "LINEAR"
        bpy.data.objects.remove(old, do_unlink=True)
    trees = _groves(col)
    print("HARBOR | vessels", total, "canopy", trees, "gross", trees + total, flush=True)
