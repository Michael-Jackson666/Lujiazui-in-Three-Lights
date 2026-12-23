"""Assemble the film geometry in a fresh Blender session. Run via tools/build.py."""

from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmarks import *


def cam(name, f0, f1, fn):
    d = bpy.data.cameras.new(name)
    d.sensor_fit = "HORIZONTAL"
    d.sensor_width = 36
    d.clip_end = 22000
    d.clip_start = 0.24
    c = bpy.data.objects.new(name, d)
    F.objects.link(c)
    if f0 in (1, 481):
        d.shift_y = 0.126 if f0 == 1 else 0.161
    c.rotation_mode = "QUATERNION"
    last = None
    for f in range(f0, f1 + 1):
        l, t, mm = fn((f - f0) / max(1, f1 - f0))
        c.location = l
        d.lens = mm
        q = t if isinstance(t, Quaternion) else (Vector(t) - Vector(l)).to_track_quat("-Z", "Y")
        if last is not None and last.dot(q) < 0:
            q.negate()
        c.rotation_quaternion = q
        last = q
        for k in ["location", "rotation_quaternion"]:
            c.keyframe_insert(data_path=k, frame=f)
        d.keyframe_insert(data_path="lens", frame=f)
    marker = S.timeline_markers.new(name, frame=f0)
    marker.camera = c
    return c


def grade(phase):
    tree = bpy.data.node_groups.new("Silver halation", "CompositorNodeTree")
    S.compositing_node_group = tree
    tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    layers = tree.nodes.new("CompositorNodeRLayers")
    post = tree.nodes.new("CompositorNodeGlare")
    post.location = (285, 0)
    for k, v in {
        "Type": "Fog Glow",
        "Quality": "Medium",
        "Threshold": 0.92 if phase == "violet" else 1.43,
        "Size": 0.57,
        "Strength": 0.17 if phase == "night" else 0.37 if phase == "violet" else 0.18,
    }.items():
        setin(post, k, v)
    out = tree.nodes.new("NodeGroupOutput")
    out.location = (540, 0)
    wire(tree, layers, 0, post, 0)
    wire(tree, post, 0, out, 0)


def run():
    from sunlight import hdr, rig, night, phase

    palette()
    sky(hdr)
    shanghai()
    jin()
    swfc()
    from district import build

    build()
    from quays import port, streetscape, lighting

    port()
    streetscape()
    lighting()
    from cinematography import cameras as wide_cameras
    from riverfront import enrich

    enrich(phase)
    from bund import embankment

    embankment(night)
    rig()
    from surface import details

    details(phase)
    from accents import luminous

    luminous(phase)
    from polish import atmosphere
    from bund_detail import ornament
    from harbor_detail import boats

    atmosphere(phase)
    ornament(phase)
    boats(phase)
    wide_cameras(cam)
    grade(phase)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            v = area.spaces.active
            v.clip_end = 24000
            v.clip_start = 0.25
            v.shading.color_type = "MATERIAL"
            v.overlay.show_overlays = False
            v.region_3d.view_perspective = "CAMERA"
            v.region_3d.view_distance = 880
            v.region_3d.view_location = (62, 95, 300)
    print(
        "STATS",
        sum(len(o.data.polygons) for o in S.objects if o.type == "MESH"),
        len(S.objects),
        S.camera,
    )
    R.filepath = "//../renders/frame-"
    S["Location"] = "Shanghai | Pudong | local metres east, north, up"
    S["Attribution"] = (
        "Map data © OpenStreetMap contributors, OpenMapTiles / OpenFreeMap — ODbL. Sky — Poly Haven CC0."
    )
    from story import CUTS

    S["Layout"] = "1920 x 1080 | 24 fps | native progressive"
    S["Chapter"] = " / ".join(f"{i:02d}" for i in CUTS[phase])
    S["Cut"] = "5 shots x 96 frames. Selected camera numbers in Chapter."
    assert len(S.timeline_markers) == 10 and S.camera
    assert (R.resolution_x, R.resolution_y, R.fps) == (1920, 1080, 24)
    project = "Study" if os.getenv("STUDY") == "1" else "Film-" + phase
    output = ROOT / "scenes" / (project + ".blend")
    output.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True, relative_remap=True)
    if "TEST" in os.environ:
        import runpy

        runpy.run_path(str(ROOT / "src/render.py"), run_name="__main__")


run()
