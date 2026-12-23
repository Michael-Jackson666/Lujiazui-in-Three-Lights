"""Rebuild just the picture track. See docs/production.md for cost and prerequisites."""

import argparse
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

from build import ROOT, run_blender

sys.path.insert(0, str(ROOT / "src"))
from story import CUTS, indices, transitions, sequence, complete


def render(metal):
    projects = {m: ROOT / "scenes" / f"Film-{m}.blend" for m in CUTS}
    if not all(f.is_file() for f in projects.values()):
        raise SystemExit("Build all three Film projects first with tools/build.py all --fetch.")
    common = dict(WIDTH="1920", SPP="24", QUALITY="1", SKIP="1", GPU="1" if metal else "0")
    for mood, cameras in CUTS.items():
        for cam in cameras:
            frames = indices(cam)
            if all(map(complete, sequence(mood, cam))):
                continue
            settings = dict(
                common, TEST=f"{frames[0]}-{frames[-1]}", OUT="renders/full", PREFIX=mood + "-"
            )
            run_blender("render.py", settings, projects[mood])
    for _, light, donor, start, _ in transitions():
        settings = dict(
            common,
            OUT="renders/bridges",
            TEST=f"{start}-{start + 11}",
            DONOR=donor,
            SHOT=str(1 + (start - 1) // 96),
            PREFIX=f"{light}-{donor}-",
        )
        run_blender("bridge.py", settings, projects[light])


def stabilize():
    # Build against a local libpng. The filter only sees one 96-frame take at a time.
    exe = ROOT / "renders/bin/steady"
    exe.parent.mkdir(parents=True, exist_ok=True)
    flags = ["-lpng"]
    if os.environ.get("PNG_HOME"):
        prefix = Path(os.environ["PNG_HOME"]).resolve()
        flags = [f"-I{prefix}/include", f"-L{prefix}/lib", f"-Wl,-rpath,{prefix}/lib", "-lpng"]
    elif shutil.which("pkg-config"):
        flags = shlex.split(
            subprocess.check_output(["pkg-config", "--cflags", "--libs", "libpng"], text=True)
        )
    subprocess.run(
        [
            os.environ.get("CXX", "c++"),
            "-std=c++17",
            "-O3",
            "-ffast-math",
            str(ROOT / "src/steady.cpp"),
            *flags,
            "-o",
            str(exe),
        ],
        check=True,
    )
    for mood, cameras in CUTS.items():
        strength = {"cloud": "0.235", "sunset": "0.26", "violet": "0.314"}[mood]
        for cam in cameras:
            if not all(map(complete, sequence(mood, cam))):
                raise SystemExit(f"Incomplete take {mood}/{cam}. Finish rendering first.")
            span = indices(cam)
            subprocess.run(
                [
                    str(exe),
                    "renders/full",
                    "renders/stable",
                    mood + "-",
                    str(span[0]),
                    str(span[-1]),
                    strength,
                ],
                cwd=ROOT,
                check=True,
            )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    tasks = p.add_subparsers(dest="task", required=True)
    r = tasks.add_parser("render", help="Render 1,440 source frames plus 48 transition frames.")
    r.add_argument("--metal", action="store_true", help="Use Apple Metal instead of the CPU.")
    tasks.add_parser("filter", help="Optional 1080p temporal pass. Requires C++17 and libpng.")
    e = tasks.add_parser("edit", help="Build an editable 60-second Blender timeline.")
    e.add_argument("--stable", action="store_true", help="Use the output from the filter step.")
    e.add_argument("--encode", action="store_true", help="Also export a silent H.264 MP4.")
    e.add_argument("--replace", action="store_true", help="Overwrite an existing generated edit.")
    args = p.parse_args()
    if args.task == "render":
        render(args.metal)
    elif args.task == "filter":
        stabilize()
    else:
        targets = [ROOT / "scenes/Edit.blend"]
        if args.encode:
            targets.append(ROOT / "exports/Lujiazui.mp4")
        if not args.replace and any(path.exists() for path in targets):
            p.error("Edit already exists. Save any changes separately before using --replace.")
        run_blender(
            "encode.py",
            {"INPUT": "stable" if args.stable else "full", "ENCODE": "1" if args.encode else "0"},
        )


if __name__ == "__main__":
    main()
