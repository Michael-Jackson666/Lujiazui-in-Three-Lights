from studio import *


def new(n, k, x, y):
    p = n.nodes.new("ShaderNode" + k)
    p.location = x, y
    return p


def air_color(t, world=False):
    # Incoming is the reverse viewing vector for camera rays.
    geo = new(t, "NewGeometry", -1480, 1110)
    dot = new(t, "VectorMath", -1250, 1130)
    dot.operation = "DOT_PRODUCT"
    wire(t, geo, "Incoming", dot, 0)
    setin(dot, 1, (0.986, 0.167, 0))
    p = new(t, "Math", -1040, 1180)
    p.operation = "MAXIMUM"
    setin(p, 1, 0)
    wire(t, dot, 1, p, 0)
    power = new(t, "Math", -829, 1180)
    power.operation = "POWER"
    setin(power, 1, 3)
    wire(t, p, 0, power, 0)
    m = new(t, "MixRGB", -610, 1170)
    setin(m, 1, (0.289, 0.218, 0.269, 1))
    setin(m, 2, (1.45, 0.663, 0.337, 1))
    wire(t, power, 0, m, 0)
    return m, geo


def refine():
    w = S.world
    t = w.node_tree
    env = next(a for a in t.nodes if a.type == "TEX_ENVIRONMENT")
    bg = next(a for a in t.nodes if a.type == "BACKGROUND")
    t.nodes["SUN AZIMUTH"].inputs["Angle"].default_value = radians(130)
    tone = new(t, "MixRGB", -119, 185)
    tone.blend_type = "MULTIPLY"
    setin(tone, 0, 1)
    setin(tone, 2, (0.15, 0.196, 0.256, 1))
    wire(t, env, 0, tone, 1)
    air, geo = air_color(t, True)
    z = new(t, "SeparateXYZ", -800, 824)
    wire(t, geo, "Incoming", z, 0)
    fac = new(t, "MapRange", -345, 845)
    fac.interpolation_type = "SMOOTHERSTEP"
    wire(t, z, 2, fac, "Value")
    setin(fac, "From Min", -0.167)
    setin(fac, "From Max", 0.046)
    mix = new(t, "MixRGB", 72, 610)
    wire(t, fac, 0, mix, 0)
    wire(t, tone, 0, mix, 1)
    wire(t, air, 0, mix, 2)
    bg.location = (388, 600)
    wire(t, mix, 0, bg, 0)
    setin(bg, 1, 1.0)
    for m in M.values():
        t = m.node_tree
        air, geo = air_color(t)
        em = t.nodes["Distant air"]
        fall = t.nodes["Haze per metre"]
        wire(t, air, 0, em, 0)
        lp = next(x for x in t.nodes if x.type == "LIGHT_PATH")
        # Exponential attenuation with long-range aerial perspective.
        p = new(t, "Math", -520, 718)
        p.operation = "POWER"
        setin(p, 1, 1.82)
        wire(t, lp, "Ray Length", p, 0)
        wire(t, p, 0, fall, 0)
        setin(fall, 1, -0.000000346)
        lp.location = (-800, 608)
        for n in t.nodes:
            if n.type == "EMISSION" and n != em:
                power = 1 if n.inputs[0].default_value[0] > 0.4 else 0.53
                if m.name.startswith("City"):
                    power = 0.74
                setin(n, 1, power)
        if m.name.startswith("Jin"):
            for n in t.nodes:
                if n.type == "BSDF_ANISOTROPIC":
                    setin(n, 0, tuple(v * 0.52 for v in n.inputs[0].default_value[:3]) + (1,))
    S.view_settings.look = "AgX - High Contrast"
    S.view_settings.exposure = -0.34
