import os, bpy, time, sys
from pathlib import Path

S = bpy.context.scene
R = S.render
R.compositor_device = "CPU"
S.cycles.device = "CPU"
if os.getenv("GPU") == "1":
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "METAL"
    p.refresh_devices()
    for g in p.devices:
        g.use = g.type == "METAL"
    if not any(d.use for d in p.devices):
        raise RuntimeError("Metal unavailable")
    if hasattr(p, "use_metalrt"):
        p.use_metalrt = "ON"
    print("GPU", [(d.name, d.use) for d in p.devices], flush=True)
    S.cycles.device = "GPU"
    S.cycles.denoising_use_gpu = True
    R.compositor_device = "GPU"
P = Path(bpy.data.filepath).parent.parent / os.getenv("OUT", "renders/study")
P.mkdir(parents=True, exist_ok=True)
R.resolution_percentage = int(os.getenv("PCT", 35))
if os.getenv("WIDTH"):
    R.resolution_percentage = 100
    R.resolution_x = int(os.getenv("WIDTH"))
    R.resolution_y = R.resolution_x * 9 // 16
S.cycles.samples = int(os.getenv("SPP", 4))
if "QUALITY" in os.environ:
    S.cycles.use_adaptive_sampling = True
    S.cycles.adaptive_threshold = 0.045
    S.cycles.adaptive_min_samples = 8
    S.cycles.filter_width = 2.24
    R.motion_blur_shutter = 0.69
if "BOUNCE" in os.environ:
    S.cycles.max_bounces = int(os.environ["BOUNCE"])
if "ROT" in os.environ:
    S.world.node_tree.nodes["SUN AZIMUTH"].inputs["Angle"].default_value = (
        float(os.environ["ROT"]) * 0.01745329252
    )
if "EXPO" in os.environ:
    S.view_settings.exposure = float(os.getenv("EXPO"))
R.use_persistent_data = True
for ob in S.objects:
    if ob.type == "LIGHT" and ob.data.type == "AREA" and not ob.data.get("arcade_balanced"):
        ob.data.energy *= 0.37
        ob.visible_glossy = False
        ob.visible_camera = False
        ob.data.specular_factor = 0.0
        ob.data["arcade_balanced"] = True
R.image_settings.file_format = "PNG"
R.image_settings.compression = 24
R.image_settings.color_mode = "RGB"
if "NOCOMP" in os.environ:
    S.compositing_node_group = None
sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import complete

for item in os.getenv("TEST", str(S.frame_current)).split(","):
    if "-" in item:
        l, h = map(int, item.split("-"))
    else:
        l = h = int(item)
    for f in range(l, h + 1):
        dest = P / (os.getenv("PREFIX", "") + f"{f:04d}.png")
        if "SKIP" in os.environ and complete(dest):
            continue
        S.frame_set(f)
        R.filepath = str(dest)
        start = time.monotonic()
        bpy.ops.render.render(write_still=True)
        print("EXPOSURE", f, S.camera.name, round(time.monotonic() - start, 2), "s", flush=True)
