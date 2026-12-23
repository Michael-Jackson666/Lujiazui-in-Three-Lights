from studio import *


def details(phase):
    day = phase in ("cloud", "day")
    night = phase in ("night", "violet")
    vivid = phase == "violet"
    # Window frames are filtered by their projected pixel footprint in Cycles.
    rng = np.random.default_rng(733)
    h, w = 32, 16
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    facade = np.ones((32, h, 64, w, 4), np.float32)
    pane = np.where((x > 0.054) & (x < 0.948) & (y > 0.18) & (y < 0.84), 0.19, 0.97)
    pane = np.where((y > 0.82) & (y < 0.91), 0.05, pane)
    pane = np.where((y > 0.69) & (y < 0.76), 0.4, pane)
    variation = rng.uniform(0.52, 1.2, (32, 1, 64, 1, 1))
    floors = rng.uniform(0.67, 1.18, (32, 1, 1, 1, 1))
    if day:
        vals = pane[None, :, None, :, None] * variation * floors
        facade[:, :, :, :, :3] = vals * (0.88, 0.95, 1)
    else:
        q = rng.random((32, 1, 64, 1, 1))
        lit = ((y > 0.22) & (y < 0.81) & (x > 0.08) & (x < 0.94)) * (0.26 + y)
        lit += ((y > 0.73) & (y < 0.8) & (x > 0.14) & (x < 0.87)) * 0.61
        offices = lit[None, :, None, :, None] * np.where(
            q > 0.85, 1.08, np.where(q > 0.56, 0.49, 0.075)
        )
        strips = np.where((y > 0.81) & (y < 0.91), 0.4, 0.004)[None, :, None, :, None]
        facade[:, :, :, :, :3] = (offices + strips) * floors * variation * (1, 0.72, 0.46)
    im = bpy.data.images.new(
        "Bays  •  " + phase, width=w * 64, height=h * 32, float_buffer=True, alpha=True
    )
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(facade.ravel())
    im.update()
    im.pack()
    for name, m in M.items():
        tree = m.node_tree
        em = next(n for n in tree.nodes if n.type == "EMISSION" and n.name != "Distant air")
        if night and name in [
            "Limestone",
            "Portland stone",
            "Indiana limestone",
            "Bund piers",
            "Copper patina",
            "Clockface",
            "Glass pearl",
        ]:
            if name == "Clockface":
                setin(em, 0, (1.75, 1.21, 0.61, 1))
                setin(em, 1, 1)
                continue
            col = {
                "Limestone": (0.35, 0.279, 0.18, 1),
                "Indiana limestone": (0.48, 0.284, 0.105, 1),
                "Portland stone": (0.88, 0.587, 0.28, 1),
                "Glass pearl": (0.047, 0.145, 0.182, 1),
                "Copper patina": (0.096, 0.187, 0.163, 1),
            }.get(name, (0.21, 0.13, 0.075, 1))
            setin(em, 0, col)
            setin(em, 1, 0.079)
        if night and name == "Violet":
            setin(em, 0, (0.743, 0.046, 2.1, 1) if vivid else (0.33, 0.231, 0.86, 1))
        if night and name == "Pearl ring":
            setin(em, 0, (0.45, 0.039, 0.841, 1) if vivid else (0.125, 0.129, 0.332, 1))
        if night and name == "Garnet":
            setin(em, 0, (0.16, 0.025, 0.047, 1))
        if name.startswith("City") and name != "City • granite":
            a = node(tree, "TexImage", -1490, 274)
            a.image = im
            if day:
                d = next(n for n in tree.nodes if n.type == "BSDF_DIFFUSE")
                mix = node(tree, "MixRGB", -653, 377)
                mix.blend_type = "MULTIPLY"
                setin(mix, 0, 0.87)
                setin(mix, 1, tuple(d.inputs[0].default_value))
                wire(tree, a, 0, mix, 2)
                wire(tree, mix, 0, d, 0)
            else:
                mix = next(n for n in tree.nodes if n.type == "MIX_RGB" and n.blend_type == "ADD")
                new = node(tree, "MixRGB", -264, 90)
                new.blend_type = "ADD"
                base = 0.52 if vivid else 0.248 if night else 0.09
                setin(
                    new, 0, base * (0.48 if name in ("City • concrete", "City • housing") else 1.0)
                )
                wire(tree, mix, 0, new, 1)
                wire(tree, a, 0, new, 2)
                wire(tree, new, 0, em, 0)
        if name == "River":
            bump = next(n for n in tree.nodes if n.type == "BUMP")
            setin(bump, "Strength", 0.48 if night else 0.52)
            setin(bump, "Distance", 0.52)
            noise = next(n for n in tree.nodes if n.type == "TEX_NOISE")
            setin(noise, "Scale", 0.86)
            gl = next(n for n in tree.nodes if "Anisotropic" in n.bl_idname)
            setin(gl, "Roughness", 0.095)
            setin(gl, 0, (0.714, 0.795, 0.871, 1))
        if night and name == "Band":
            setin(em, 1, 0.79 if vivid else 0.49)
        if night and name == "Stone":
            setin(em, 1, 0.32)
        if night and name == "Leaf":
            setin(em, 1, 0.58)
        if night and name == "Gold wall":
            setin(em, 0, (0.35, 0.132, 0.017, 1))
            setin(em, 1, 0.92 if vivid else 0.33)
    if night:
        t = S.world.node_tree
        if vivid:
            color = next(n for n in t.nodes if n.type == "MIX_RGB" and n.location.y > 1000)
            setin(color, 1, (0.084, 0.036, 0.113, 1))
            setin(color, 2, (0.159, 0.058, 0.137, 1))
            tone = next(n for n in t.nodes if n.type == "MIX_RGB" and n.blend_type == "MULTIPLY")
            setin(tone, 2, (0.032, 0.027, 0.065, 1))
