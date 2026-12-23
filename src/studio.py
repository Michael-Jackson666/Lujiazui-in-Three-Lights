"""Blender 5.3 • local architectural geometry and Cycles materials."""

import bpy, math, random, json, os, sys, time
from mathutils import Vector, Quaternion
import numpy as np
from pathlib import Path
from math import cos, sin, pi, tau, atan2, radians, sqrt, hypot

ROOT = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.name = "灯初上  |  AFTERGLOW"
S.unit_settings.system = "METRIC"
R = S.render
R.engine = "CYCLES"
R.compositor_device = "CPU"
S.cycles.device = "CPU"
R.resolution_x = 1920
R.resolution_y = 1080
R.resolution_percentage = 100
R.fps = 24
S.frame_start = 1
S.frame_end = 960
R.image_settings.file_format = "PNG"
R.image_settings.compression = 15
R.use_persistent_data = True
S.cycles.samples = 24
S.cycles.preview_samples = 8
S.cycles.max_bounces = 2
S.cycles.glossy_bounces = 2
S.cycles.diffuse_bounces = 0
S.cycles.use_denoising = False
S.cycles.sample_clamp_indirect = 8
S.cycles.use_adaptive_sampling = False
S.cycles.use_light_tree = False
S.cycles.blur_glossy = 0
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
R.film_transparent = False
random.seed(412)


def collection(name):
    c = bpy.data.collections.new(name)
    S.collection.children.link(c)
    return c


A = collection("01   上海中心   /   Shanghai Tower")
B = collection("02   金茂大厦   /   Jin Mao")
C = collection("03   环球金融中心   /   SWFC")
D = collection("04   黄浦江两岸   /   Shanghai")
E = collection("05   滨江与道路   /   Infrastructure")
F = collection("06   机位   /   Cameras")
M = {}


def node(t, k, x, y):
    a = t.nodes.new("ShaderNode" + k)
    a.location = x, y
    return a


def wire(t, n, out, a, slot):
    t.links.new(n.outputs[out], a.inputs[slot])


def setin(n, i, v):
    n.inputs[i].default_value = v


def rgb(a):
    return (*a, 1)


def sky(hdri="belfast_sunset_puresky", rotation=122, power=0.345):
    w = bpy.data.worlds.new("01   浦江晚霞   /   " + hdri)
    S.world = w
    t = w.node_tree
    t.nodes.clear()
    xyz = node(t, "TexCoord", -900, 0)
    rot = node(t, "VectorRotate", -650, 0)
    rot.rotation_type = "Z_AXIS"
    rot.name = "SUN AZIMUTH"
    setin(rot, "Angle", radians(rotation))
    wire(t, xyz, "Generated", rot, "Vector")
    env = node(t, "TexEnvironment", -395, 0)
    # Use the bundled 1K copy only for the first-run sunset study.
    if os.getenv("STUDY") == "1":
        assert hdri == "belfast_sunset_puresky"
        path = ROOT / "data" / (hdri + "_1k.hdr")
    else:
        path = ROOT / "assets" / (hdri + "_4k.hdr")
    img = bpy.data.images.load(str(path))
    img.pack()
    env.image = img
    wire(t, rot, "Vector", env, "Vector")
    bg = node(t, "Background", -15, 0)
    setin(bg, "Strength", power)
    wire(t, env, "Color", bg, "Color")
    out = node(t, "OutputWorld", 225, 0)
    wire(t, bg, "Background", out, "Surface")
    return w


def interiors():
    # A parametric office module, 64 facade bays by 32 floors. Linear emission.
    rng = np.random.default_rng(733)
    h, w = 48, 32
    out = np.zeros((h * 32, 64 * w, 4), dtype=np.float32)
    out[:, :, 3] = 1.0
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    lamp_colors = [
        (1, 0.59, 0.29),
        (1, 0.79, 0.52),
        (0.78, 0.89, 1),
        (1, 0.45, 0.18),
        (0.47, 0.71, 1),
        (0.83, 0.83, 0.73),
    ]
    for j in range(32):
        since = 0
        for i in range(64):
            if since == 0:
                since = int(rng.integers(2, 10))
                col = rng.choice(lamp_colors, p=[0.22, 0.22, 0.14, 0.1, 0.13, 0.19])
                power = rng.choice(
                    [0.013, 0.045, 0.15, 0.39, 1.1, 2.7], p=[0.38, 0.2, 0.13, 0.13, 0.12, 0.04]
                )
                if j in (6, 17):
                    power *= 0.06
                if j in (10, 25):
                    power *= 1.8
                line = rng.uniform(0.46, 0.72)
            since -= 1
            power2 = power * rng.uniform(0.5, 1.18)
            val = (0.12 + 0.55 * y) * np.ones_like(x)
            val += ((y > line) & (y < line + 0.06) & (x > 0.12) & (x < 0.91)) * 1.45
            val += ((y > 0.3) & (y < 0.42) & (x > 0.35) & (x < 0.85)) * 0.24
            if rng.random() < 0.5:
                val *= np.where(y < rng.uniform(0.17, 0.4), 0.28, 1)
            if rng.random() < 0.32:
                val *= np.where(y > rng.uniform(0.2, 0.8), 0.42 + 0.12 * np.cos(y * 110), 1)
            if rng.random() < 0.32:
                val *= np.where(abs(x - rng.uniform(0.1, 0.9)) < 0.06, 0.21, 1)
            val *= np.where((y < 0.12) | (y > 0.84), 0.025, 1)
            val *= np.where((x < 0.048) | (x > 0.97), 0.095, 1)
            out[j * h : (j + 1) * h, i * w : (i + 1) * w, :3] = val[:, :, None] * col * power2
    img = bpy.data.images.new(
        "Offices  |  2048 procedural bays",
        width=w * 64,
        height=h * 32,
        float_buffer=True,
        alpha=True,
    )
    img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(out.ravel())
    img.update()
    img.pack()
    return img


atlas = interiors()


def material(name, base, spec=None, windows=0, smog=True, rough=0, light=False):
    m = bpy.data.materials.new(name)
    M[name] = m
    m.cycles.emission_sampling = "NONE"
    m.diffuse_color = (*[min(1, f**0.60 + 0.05) for f in (spec or base)], 1)
    t = m.node_tree
    t.nodes.clear()
    out = node(t, "OutputMaterial", 1130, 20)
    em = node(t, "Emission", -60, 110)
    setin(em, 0, rgb(base))
    if windows:
        tex = node(t, "TexImage", -920, 225)
        tex.image = atlas
        tex.interpolation = "Linear"
        mix = node(t, "MixRGB", -490, 200)
        mix.blend_type = "ADD"
        setin(mix, 0, windows)
        setin(mix, 1, rgb(base))
        wire(t, tex, "Color", mix, 2)
        wire(t, mix, 0, em, 0)
    surface = em
    if spec:
        gl = node(t, "BsdfAnisotropic", -60, -95)
        setin(gl, "Color", rgb(spec))
        setin(gl, "Roughness", rough)
        add = node(t, "AddShader", 185, 60)
        wire(t, em, 0, add, 0)
        wire(t, gl, 0, add, 1)
        surface = add
    if smog:
        lp = node(t, "LightPath", -40, 660)
        fall = node(t, "Math", 220, 605)
        fall.operation = "MULTIPLY"
        wire(t, lp, "Ray Length", fall, 0)
        setin(fall, 1, -0.000305 if not light else -0.00039)
        fall.name = "Haze per metre"
        factor = node(t, "Math", 438, 591)
        factor.operation = "EXPONENT"
        wire(t, fall, 0, factor, 0)
        air = node(t, "Emission", 426, 246)
        setin(air, 0, (0.247, 0.257, 0.341, 1))
        air.name = "Distant air"
        mix = node(t, "MixShader", 816, 232)
        wire(t, factor, 0, mix, 0)
        wire(t, air, 0, mix, 1)
        wire(t, surface, 0, mix, 2)
        surface = mix
    wire(t, surface, 0, out, "Surface")
    return m


def palette():
    material("Pearl • laminated", (0.013, 0.027, 0.044), (0.28, 0.41, 0.53), 0.245)
    material("Pearl • spandrel", (0.016, 0.032, 0.051), (0.20, 0.29, 0.395), 0.043)
    material("Pearl • lantern", (0.049, 0.055, 0.064), (0.34, 0.40, 0.47), 0.4)
    material("Pearl • smoke", (0.009, 0.013, 0.021), (0.084, 0.105, 0.155), 0.082)
    material("Brushed silver", (0.082, 0.096, 0.122), (0.49, 0.49, 0.47), rough=0.077)
    material("Obsidian", (0.006, 0.011, 0.021), (0.064, 0.094, 0.124))
    material("Opal", (0.085, 0.123, 0.152), (0.32, 0.38, 0.42))
    material("Gold • champagne", (0.202, 0.142, 0.086), (0.54, 0.33, 0.21), rough=0.08)
    material("Jin • warm", (0.031, 0.032, 0.039), (0.32, 0.27, 0.24), 0.45)
    material("Jin • dark", (0.012, 0.017, 0.026), (0.135, 0.129, 0.151), 0.28)
    material("Jin • steel", (0.097, 0.082, 0.067), (0.38, 0.344, 0.265), rough=0.08)
    material("Jin • louvres", (0.106, 0.109, 0.112), (0.33, 0.29, 0.27))
    material("Steel • flange", (0.022, 0.031, 0.053), (0.157, 0.19, 0.256))
    material("SW • indigo", (0.009, 0.023, 0.047), (0.17, 0.29, 0.46), 0.31)
    material("SW • glacier", (0.009, 0.029, 0.057), (0.25, 0.385, 0.535), 0.345)
    material("SW • reveal", (0.035, 0.047, 0.071), (0.25, 0.36, 0.5), 0.09)
    material("City • east", (0.023, 0.033, 0.051), (0.114, 0.169, 0.238), 0.4)
    material("City • west", (0.038, 0.042, 0.048), (0.161, 0.18, 0.193), 0.56)
    material("City • slate", (0.01, 0.018, 0.038), (0.072, 0.106, 0.172), 0.6)
    material("City • concrete", (0.11, 0.094, 0.086), (0.054, 0.049, 0.039), 0.31)
    material("City • housing", (0.081, 0.068, 0.065), (0.035, 0.039, 0.05), 0.24)
    material("City • granite", (0.055, 0.056, 0.069), (0.048, 0.053, 0.058))
    material("Terrace", (0.025, 0.029, 0.037), (0.016, 0.021, 0.034))
    material("Stone", (0.061, 0.065, 0.073), (0.053, 0.061, 0.072))
    material("Leaf", (0.013, 0.032, 0.023))
    material("Asphalt", (0.018, 0.022, 0.032), (0.022, 0.028, 0.043))
    material("Slate", (0.033, 0.036, 0.045))
    material("Garnet", (0.22, 0.038, 0.067), (0.49, 0.22, 0.28))
    material("River", (0.016, 0.035, 0.074), (0.47, 0.53, 0.63), rough=0.064)
    for n, col in [
        ("Warm line", (2.95, 1.38, 0.52)),
        ("Lobby", (1.15, 0.52, 0.204)),
        ("Porcelain", (2.84, 2.32, 1.67)),
        ("Ice", (0.54, 1.26, 2.6)),
        ("Azure", (0.118, 1.06, 3.6)),
        ("Beacons", (21, 0.053, 0.015)),
        ("Tail", (6.95, 0.165, 0.034)),
        ("Sodium", (5.6, 2.245, 0.59)),
        ("Headlight", (5.6, 4.64, 3.94)),
        ("Neon", (2.3, 0.086, 0.64)),
    ]:
        material(n, col, light=True)


class Mesh:
    def __init__(self):
        self.v = []
        self.f = []
        self.mi = []
        self.mt = {}
        self.uv = []

    def face(self, verts, mat, uv=None):
        l = len(self.v)
        self.v.extend(verts)
        self.f.append(tuple(range(l, len(self.v))))
        self.mi.append(self.mt.setdefault(mat, len(self.mt)))
        if uv is None:
            self.uv.extend([(0, 0)] * len(verts))
        else:
            self.uv.extend(uv)

    def wall(self, a, b, c, d, mat, u, v, u1, v1):
        self.face(
            (a, b, c, d),
            mat,
            ((u / 64, v / 32), (u1 / 64, v / 32), (u1 / 64, v1 / 32), (u / 64, v1 / 32)),
        )

    def strip(self, a, b, c, d, mat):
        self.face((a, b, c, d), mat)

    def loft(self, lo, hi, mat, div=2, h=4.15, offset=0, cap=None):
        u = offset
        for j, a in enumerate(lo):
            i = (j + 1) % len(lo)
            b = lo[i]
            u2 = u + math.dist(a, b) / div
            self.wall(a, b, hi[i], hi[j], mat, u, a[2] / h, u2, hi[i][2] / h)
            u = u2
        if cap:
            self.face(hi, cap)

    def box(self, x, y, z, dx, dy, dz, mat, ang=0):
        c = cos(ang)
        s = sin(ang)
        p = [
            (x + u * c - v * s, y + u * s + v * c, z)
            for u, v in [(-dx / 2, -dy / 2), (dx / 2, -dy / 2), (dx / 2, dy / 2), (-dx / 2, dy / 2)]
        ]
        self.loft(p, at(p, z + dz), mat, cap=mat)
        self.face(p[::-1], mat)

    def tube(self, a, b, r, mat, N=5, top=None):
        axis = (Vector(b) - Vector(a)).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        dirs = [cos(i * tau / N) * u + sin(i * tau / N) * v for i in range(N)]
        p = [tuple(Vector(a) + r * d) for d in dirs]
        q = [tuple(Vector(b) + (r if top is None else top) * d) for d in dirs]
        for i in range(N):
            self.face((p[i - 1], p[i], q[i], q[i - 1]), mat)
        self.face(q, mat)

    def finish(self, name, col, pos=(0, 0, 0), ang=0):
        if not self.f:
            return
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        for key in self.mt:
            mesh.materials.append(M[key])
        mesh.polygons.foreach_set("material_index", np.asarray(self.mi, np.int32))
        uv = mesh.uv_layers.new(name="Facade")
        uv.data.foreach_set("uv", np.ascontiguousarray(self.uv, dtype=np.float32).ravel())
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        col.objects.link(ob)
        ob.location = pos
        ob.rotation_euler.z = ang
        self.__init__()
        return ob


def at(loop, z):
    return [(a[0], a[1], z) for a in loop]


def circle(r, z, n=64, x=0, y=0):
    return [(x + r * cos(tau * i / n), y + r * sin(tau * i / n), z) for i in range(n)]


def morph(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def scale(g, k, z=None, center=(0, 0)):
    return [
        (
            center[0] + (p[0] - center[0]) * k,
            center[1] + (p[1] - center[1]) * k,
            z if z != None else p[2],
        )
        for p in g
    ]


def ball(m, x, y, z, r, mat, n=16, h=None):
    for j in range(n // 2):
        a, b = pi * 2 * j / n - pi / 2, pi * 2 * (j + 1) / n - pi / 2
        m.loft(
            circle(r * cos(a), z + (h or r) * sin(a), n, x, y),
            circle(r * cos(b), z + (h or r) * sin(b), n, x, y),
            mat,
        )


def line(m, a, b, width, mat):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    k = width * 0.5 / max(0.001, hypot(dx, dy))

    def o(p, i):
        return (p[0] - i * dy * k, p[1] + i * dx * k, p[2])

    m.face([o(a, -1), o(b, -1), o(b, 1), o(a, 1)], mat)
