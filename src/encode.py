"""Build the 60-second picture cut from the original frame sequences in Blender VSE."""

from pathlib import Path
import sys, os, bpy, math

sys.path.insert(0, str(Path(__file__).resolve().parent))
from story import *

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
r = s.render
r.engine = "CYCLES"
r.compositor_device = "CPU"
s.cycles.device = "CPU"
s.view_settings.view_transform = "Standard"
s.view_settings.look = "None"
s.sequencer_colorspace_settings.name = "sRGB"
r.fps = 24
r.fps_base = 1
s.frame_start = 1
r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"
r.ffmpeg.codec = "H264"
r.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"
r.ffmpeg.ffmpeg_preset = "GOOD"
r.ffmpeg.gopsize = 24
r.ffmpeg.audio_codec = "NONE"
r.resolution_x = 1920
r.resolution_y = 1080
r.resolution_percentage = 100
r.use_sequencer = True
r.use_compositing = False
folder = os.getenv("INPUT", "full")
clips = s.sequence_editor_create().strips


def strip(title, paths, channel, f):
    bad = [p for p in paths if not complete(p)]
    if bad:
        raise IOError(f"Invalid input frames {bad[:3]}")
    item = clips.new_image(title, str(paths[0]), channel, f)
    for p in paths[1:]:
        item.elements.append(p.name)
    item.frame_final_duration = len(paths)
    return item


cursor = 1
for part in CUTS:
    for cam in CUTS[part]:
        label = TITLES[part] + "   /   " + ANGLES[cam - 1]
        s.timeline_markers.new(label, frame=cursor)
        item = strip(label, sequence(part, cam, folder), 1, cursor)
        if hasattr(item, "color_saturation"):
            item.color_saturation = {"cloud": 1.078, "sunset": 1.034, "violet": 1.071}[part]
        cursor += 96
s.frame_end = cursor - 1
assert s.frame_end == 1440
for dst, files, reverse in motion_bridges():
    clip = strip("同机位换光   /   " + str(dst), files, 2, dst)
    clip.blend_type = "ALPHA_OVER"
    if hasattr(clip, "color_saturation"):
        clip.color_saturation = {"cloud": 1.078, "sunset": 1.034, "violet": 1.071}[
            files[0].name.split("-")[0]
        ]
    for j in range(12):
        u = ((11 - j if reverse else j) + 0.5) / 24
        clip.blend_alpha = 0.5 - 0.5 * math.cos(u * math.pi)
        clip.keyframe_insert("blend_alpha", frame=dst + j)
s.name = "浦江三时 · 陆家嘴"
s["Attribution"] = (
    "Map data © OpenStreetMap contributors (ODbL), © OpenMapTiles, OpenFreeMap. Sky HDRI: Poly Haven (CC0)."
)
out = ROOT / "exports/Lujiazui.mp4"
out.parent.mkdir(exist_ok=True)
r.filepath = str(out)
s.frame_set(1)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.type = "SEQUENCE_EDITOR"
        area.spaces.active.view_type = "SEQUENCER_PREVIEW"
blend = ROOT / "scenes/Edit.blend"
blend.parent.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(blend), compress=True, relative_remap=True)
if os.getenv("ENCODE") == "1":
    r.filepath = str(out)
    expected = s.frame_end
    bpy.ops.render.render(animation=True)
    print("DONE", out, out.stat().st_size, flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    movie = bpy.context.scene.sequence_editor_create().strips.new_movie("Check", str(out), 1, 1)
    print(
        "CHECK",
        movie.frame_duration,
        movie.elements[0].orig_width,
        movie.elements[0].orig_height,
        movie.fps,
        flush=True,
    )
    assert movie.frame_duration == expected
    assert abs(movie.fps - 24) < 0.001 and (
        movie.elements[0].orig_width,
        movie.elements[0].orig_height,
    ) == (1920, 1080)
