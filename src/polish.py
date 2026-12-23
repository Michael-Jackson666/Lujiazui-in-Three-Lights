from studio import *


def atmosphere(phase):
    # Make the distant streets and mist meet the sky at the far plane.
    if phase == "violet":
        near = (0.063, 0.034, 0.103, 1)
        far = (0.113, 0.051, 0.124, 1)
        for t in [S.world.node_tree] + [m.node_tree for m in M.values()]:
            a = next((n for n in t.nodes if n.type == "MIX_RGB" and n.location.y > 1000), None)
            if a:
                setin(a, 1, near)
                setin(a, 2, far)
            if "Haze per metre" in t.nodes:
                fall = t.nodes["Haze per metre"]
                if fall.inputs[0].is_linked and fall.inputs[0].links[0].from_node.type == "MATH":
                    setin(fall, 1, -0.000000365)
        t = S.world.node_tree
        fac = next(n for n in t.nodes if n.type == "MAP_RANGE")
        setin(fac, "From Min", -0.184)
        setin(fac, "From Max", -0.018)
    # Long, irregular river glints. A second moving ripple scale is anchored
    # to the surface in metres, so it doesn't slide with the camera.
    t = M["River"].node_tree
    n = next(k for k in t.nodes if k.type == "TEX_NOISE")
    geo = next(k for k in t.nodes if k.type == "NEW_GEOMETRY" and k.location.y < 0)
    bump = next(k for k in t.nodes if k.type == "BUMP")
    m = node(t, "VectorMath", -1750, -705)
    m.operation = "MULTIPLY"
    setin(m, 1, (0.87, 0.27, 1))
    wire(t, geo, "Position", m, 0)
    offset = node(t, "VectorMath", -1540, -705)
    offset.operation = "ADD"
    wire(t, m, 0, offset, 0)
    for f in (0, 960):
        setin(offset, 1, (f * 0.0038, -0.0064 * f, 0))
        offset.inputs[1].keyframe_insert("default_value", frame=f)
    r = node(t, "TexNoise", -1300, -763)
    wire(t, offset, 0, r, 0)
    setin(r, "Scale", 0.88)
    setin(r, "Detail", 2.0)
    setin(r, "Roughness", 0.49)
    mix = node(t, "MixRGB", -887, -602)
    setin(mix, 0, 0.49)
    wire(t, n, 0, mix, 1)
    wire(t, r, 0, mix, 2)
    wire(t, mix, 0, bump, "Height")
    setin(n, "Detail", 2.55)
    setin(n, "Roughness", 0.58)
    setin(bump, "Strength", 0.40)
    gloss = next(k for k in t.nodes if "Anisotropic" in k.bl_idname)
    setin(gloss, "Roughness", 0.065)
    if phase == "violet":
        setin(gloss, 0, (0.82, 0.84, 0.94, 1))
        for name, linear in [
            ("Violet", (0.922, 0.039, 3.46, 1)),
            ("Pearl ring", (0.5, 0.013, 1.42, 1)),
            ("Pearl LEDs", (0.738, 0.07, 3.48, 1)),
        ]:
            e = next(
                n
                for n in M[name].node_tree.nodes
                if n.type == "EMISSION" and n.name != "Distant air"
            )
            setin(e, 0, linear)
    if phase == "sunset":
        t = S.world.node_tree
        sun = Vector((-0.983, -0.17, 0.051)).normalized()
        lamp = next(o for o in S.objects if o.type == "LIGHT" and o.data.type == "SUN")
        lamp.rotation_euler = (-sun).to_track_quat("-Z", "Y").to_euler()
        incoming = node(t, "NewGeometry", -972, -541)
        dot = node(t, "VectorMath", -702, -535)
        dot.operation = "DOT_PRODUCT"
        setin(dot, 1, tuple(-sun))
        wire(t, incoming, "Incoming", dot, 0)
        bg = next(n for n in t.nodes if n.type == "BACKGROUND")
        last = bg.inputs[0].links[0].from_socket
        diffz = node(t, "SeparateXYZ", -740, -935)
        wire(t, incoming, "Incoming", diffz, 0)
        haze = node(t, "MapRange", -510, -1544)
        haze.interpolation_type = "SMOOTHERSTEP"
        wire(t, diffz, 2, haze, "Value")
        setin(haze, "From Min", -0.050)
        setin(haze, "From Max", 0.018)
        setin(haze, "To Min", 1)
        setin(haze, "To Max", 0)
        for num, (outer, inner, c) in enumerate(
            [
                (0.22, 0.005, (0.71, 0.254, 0.064, 1)),
                (0.047, 0.001, (1.03, 0.485, 0.117, 1)),
                (0.0094, 0.0081, (46, 27, 11, 1)),
            ]
        ):
            ramp = node(t, "MapRange", -407, -580 - 264 * num)
            ramp.interpolation_type = "SMOOTHERSTEP"
            setin(ramp, "From Min", cos(outer))
            setin(ramp, "From Max", cos(inner))
            wire(t, dot, 1, ramp, "Value")
            add = node(t, "MixRGB", 364 + 223 * num, 440)
            add.blend_type = "ADD"
            setin(add, 2, c)
            fade = node(t, "Math", -138, -580 - 264 * num)
            fade.operation = "MULTIPLY"
            wire(t, haze, 0, fade, 0)
            wire(t, ramp, 0, fade, 1)
            t.links.new(last, add.inputs[1])
            wire(t, fade, 0, add, 0)
            last = add.outputs[0]
        t.links.new(last, bg.inputs[0])
    if phase == "cloud":
        for name in (
            "City • east",
            "City • west",
            "City • housing",
            "City • concrete",
            "City • slate",
            "Jin • steel",
            "SW • glacier",
            "SW • indigo",
            "Jin • warm",
            "Pearl • laminated",
        ):
            setin(M[name].node_tree.nodes["Haze per metre"], 1, -0.000000114)
        T = M["Leaf"].node_tree
        setin(next(k for k in T.nodes if k.type == "BSDF_DIFFUSE"), 0, (0.045, 0.104, 0.041, 1))
    # Stone joints, bollards and recessed golden landing lights on the Pudong side.
    quay = Mesh()
    points = [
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
    ]
    for (x, y), (xx, yy) in zip(points, points[1:]):
        L = hypot(xx - x, yy - y)
        a = atan2(yy - y, xx - x)

        def pt(q, s, z):
            return (x + q * cos(a) - s * sin(a), y + q * sin(a) + s * cos(a), z)

        for h, w, col in [
            (1.28, 0.42, "Slate"),
            (3.98, 0.41, "Bund piers"),
            (3.46, 0.23, "Cathay" if phase == "violet" else "Granite glass"),
        ]:
            quay.box(*pt(L / 2, 0.17, h), L + 0.27, 0.46, w, col, a)
        for i in range(round(L / 6.0)):
            p = pt(3 + i * 6, 0.15, 0)
            quay.box(*p, 0.44, 0.7, 4.07, "Slate", a)
            if i % 3 == 1:
                quay.box(
                    *pt(3 + i * 6, 0.56, 2.92),
                    1.62,
                    0.46,
                    0.48,
                    "Rim" if phase == "violet" else "Portland stone",
                    a,
                )
                quay.box(*pt(3 + i * 6, -1, 4.23), 0.84, 0.74, 0.61, "Bund piers", a)
    quay.finish("浦东亲水平台   |   Granite steps", E)
    S.cycles.filter_width = 2.24
    R.motion_blur_shutter = 0.69
