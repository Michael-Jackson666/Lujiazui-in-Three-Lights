from studio import *
from air import refine

phase = os.getenv("LIGHT", "sunset")
isday = phase in ("day", "cloud")
night = phase in ("night", "violet")
hdr = {
    "cloud": "kloofendal_48d_partly_cloudy_puresky",
    "day": "kloofendal_43d_clear_puresky",
    "violet": "kloppenheim_06_puresky",
    "sunset": "belfast_sunset_puresky",
    "night": "kloppenheim_06_puresky",
}[phase]


def rig():
    refine()
    w = S.world
    w.cycles.sampling_method = "NONE"
    t = w.node_tree
    rot = {"cloud": 102, "violet": 86, "day": 114, "sunset": 124, "night": 90}[phase]
    setin(t.nodes["SUN AZIMUTH"], "Angle", radians(rot))
    tone = next(n for n in t.nodes if n.type == "MIX_RGB" and n.blend_type == "MULTIPLY")
    airm = next(n for n in t.nodes if n.type == "MIX_RGB" and n.location.y > 1000)
    horizon = next(n for n in t.nodes if n.type == "MAP_RANGE")
    if isday:
        setin(tone, 2, (1.18, 1.26, 1.36, 1))
        near = (0.76, 0.97, 1.28, 1)
        far = (1.32, 1.38, 1.49, 1)
        setin(horizon, "From Min", -0.098)
        setin(horizon, "From Max", 0.054)
    elif night:
        setin(tone, 2, (0.018, 0.030, 0.078, 1))
        near = (0.027, 0.049, 0.11, 1)
        far = (0.067, 0.055, 0.13, 1)
        setin(horizon, "From Min", -0.19)
        setin(horizon, "From Max", 0.028)
    else:
        near = (0.227, 0.205, 0.285, 1)
        far = (1.61, 0.595, 0.213, 1)
        setin(tone, 2, (0.172, 0.189, 0.236, 1))
    setin(airm, 1, near)
    setin(airm, 2, far)
    for name, m in M.items():
        tree = m.node_tree
        am = next(n for n in tree.nodes if n.type == "MIX_RGB" and n.location.y > 1000)
        setin(am, 1, near)
        setin(am, 2, far)
        fall = tree.nodes["Haze per metre"]
        setin(fall, 1, -0.000000137 if isday else -0.000000294)
        em = next(n for n in tree.nodes if n.type == "EMISSION" and n.name != "Distant air")
        v = tuple(em.inputs[0].default_value[:3])
        led = max(v) > 0.5
        tex = next((n for n in tree.nodes if n.type == "TEX_IMAGE"), None)
        glass = (
            "Pearl •" in name or "SW •" in name or name in ("Jin • warm", "Jin • dark", "Garnet")
        )
        direct = em.outputs[0].links[0].to_socket
        if led:
            setin(
                em,
                "Strength",
                0.006 if isday else ((0.46 if phase == "night" else 0.8) if night else 0.5),
            )
            if name in ("Tail", "Headlight", "Sodium"):
                setin(em, "Strength", 0.0 if isday else (0.21 if night else 0.17))
            v = (0.25, 0.244, 0.225)
        elif isday:
            setin(em, "Strength", 0.78)
            if tex:
                mix = em.inputs[0].links[0].from_node
                setin(mix, 0, 0.025)
                if not glass:
                    setin(mix, 1, rgb(tuple(i * 0.82 for i in v)))
        elif night:
            if tex:
                mix = em.inputs[0].links[0].from_node
                setin(mix, 1, rgb(tuple(0.076 * x for x in v)))
                setin(mix, 0, 0.27 if not glass else 0.42)
                setin(em, 1, 0.965)
            else:
                setin(em, 1, 0.16 if name not in ("Garnet", "Gold • champagne") else 0.77)
        if not night:
            # Real sun occlusion, a cool skylight fill, and a distinct glass reflection lobe.
            if glass:
                v = (0.026, 0.041, 0.056) if name != "Garnet" else (0.53, 0.034, 0.068)
            elif name.startswith("City"):
                if name in ("City • concrete", "City • housing"):
                    v = (0.46, 0.43, 0.386)
                elif name == "City • east":
                    v = (0.038, 0.09, 0.116)
                elif name == "City • slate":
                    v = (0.043, 0.067, 0.092)
                else:
                    v = (0.173, 0.195, 0.195)
            elif name in ("Stone", "Terrace", "Slate"):
                v = (0.237, 0.244, 0.256)
            elif name == "Leaf":
                v = (0.061, 0.17, 0.046)
            elif name == "River":
                v = (0.018, 0.045, 0.043)
            else:
                v = tuple(min(0.67, k * 2.75) for k in v)
            bs = node(tree, "BsdfDiffuse", -320, 340)
            setin(bs, 0, rgb(v))
            setin(bs, 1, 0.25)
            mix = node(tree, "AddShader", 45, 323)
            wire(tree, em, 0, mix, 0)
            wire(tree, bs, 0, mix, 1)
            tree.links.new(mix.outputs[0], direct)
    if night:
        for name in (
            "City • concrete",
            "City • housing",
            "City • east",
            "City • west",
            "City • slate",
        ):
            t = M[name].node_tree
            n = next(x for x in t.nodes if x.type == "MIX_RGB" and x.blend_type == "ADD")
            setin(n, 0, 0.145)
    if not night:
        d = bpy.data.lights.new("Sun • 晴日" if isday else "Sun • 落照", "SUN")
        ob = bpy.data.objects.new(d.name, d)
        S.collection.objects.link(ob)
        angle = radians(-34 - rot if isday else -38 - rot)
        el = radians(48 if isday else 8.5)
        ob.location = (cos(angle) * cos(el) * 1200, sin(angle) * cos(el) * 1200, sin(el) * 1200)
        ob.rotation_euler = (-ob.location).to_track_quat("-Z", "Y").to_euler()
        d.energy = (5.7 if phase == "day" else 3.3) if isday else 1.6
        d.color = (1, 0.908, 0.808) if isday else (1, 0.47, 0.19)
        d.angle = radians(5.4 if phase == "cloud" else 1.15)
        d.cycles.max_bounces = 1
    S.view_settings.look = "AgX - Medium High Contrast" if isday else "AgX - High Contrast"
    S.view_settings.exposure = {
        "cloud": -0.11,
        "violet": -0.23,
        "day": -0.14,
        "sunset": -0.36,
        "night": 0.07,
    }[phase]
    S.cycles.use_animated_seed = False
    S.cycles.seed = 17
    S.cycles.filter_width = 2.1
    S.cycles.sample_clamp_indirect = 4.5
    S.cycles.sample_clamp_direct = 8.0
    S.cycles.samples = 48
    S.cycles.use_denoising = True
    S.cycles.denoising_use_gpu = False
    S.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    R.use_motion_blur = True
    R.motion_blur_shutter = 0.63
    R.resolution_x = 1920
    R.resolution_y = 1080
    S.name = {"cloud": "多云", "violet": "紫夜", "night": "入夜", "sunset": "落日", "day": "晴空"}[
        phase
    ] + " | LUJIAZUI"
