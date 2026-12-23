"""Render each half of the day/dusk and dusk/night cuts under both skies.

Reuse the complete keyed camera object from the adjacent project, including
the shutter movement. Both renders use the exact same timeline frame.
"""

import bpy, os, runpy
from pathlib import Path

root = Path(__file__).resolve().parents[1]
key = int(os.environ["SHOT"])
donor = root / "scenes" / ("Film-" + os.environ["DONOR"] + ".blend")
s = bpy.context.scene
marker = next(m for m in s.timeline_markers if m.frame == 1 + (key - 1) * 96)
name = marker.camera.name
with bpy.data.libraries.load(str(donor), link=False) as (src, dest):
    assert name in src.objects
    dest.objects = [name]
c = dest.objects[0]
s.collection.objects.link(c)
assert c.animation_data and c.animation_data.action and c.data.animation_data
marker.camera = c
s.camera = c
print("Transition", donor.name, name, c.name, flush=True)
runpy.run_path(str(root / "src/render.py"), run_name="__main__")
