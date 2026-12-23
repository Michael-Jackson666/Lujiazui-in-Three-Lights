"""Build an editable lighting setup. The default study uses only bundled data."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SKIES = json.loads((ROOT / "data/skies.json").read_text(encoding="utf-8"))
STILLS = {"study": 721, "cloud": 121, "sunset": 721, "violet": 517}


def blender():
    candidate = os.environ.get("BLENDER") or shutil.which("blender")
    if not candidate and sys.platform == "darwin":
        candidate = "/Applications/Blender.app/Contents/MacOS/Blender"
    if not candidate or not shutil.which(candidate):
        raise SystemExit("Set BLENDER to the Blender executable or add blender to PATH.")
    return str(Path(shutil.which(candidate)).absolute())


def sky_for(phase, fetch):
    meta = SKIES[phase]
    dest = ROOT / meta["path"]
    if dest.is_file():
        data = dest.read_bytes()
    elif fetch:
        print("Downloading", dest.name, flush=True)
        request = Request(meta["url"], headers={"User-Agent": "Lujiazui-in-Three-Lights/1.0"})
        with urlopen(request, timeout=90) as response:
            data = response.read(meta["size"] + 1)
    else:
        raise SystemExit(f"Missing {dest.name}. Add --fetch to get the 4K HDRI from Poly Haven.")
    if len(data) != meta["size"] or hashlib.sha256(data).hexdigest() != meta["sha256"]:
        raise SystemExit(
            f"Unexpected file for {phase}. Check data/skies.json. No file overwritten."
        )
    if not dest.exists():
        dest.parent.mkdir(exist_ok=True)
        with dest.open("xb") as stream:
            stream.write(data)


def run_blender(script, env, scene=None):
    # Do not inherit an unrelated test frame list, output directory or device override.
    clean = os.environ.copy()
    for key in (
        "TEST",
        "OUT",
        "PREFIX",
        "STUDY",
        "START",
        "LIGHT",
        "WIDTH",
        "PCT",
        "SPP",
        "SKIP",
        "QUALITY",
        "ROT",
        "EXPO",
        "NOCOMP",
        "BOUNCE",
        "GPU",
        "DONOR",
        "SHOT",
    ):
        clean.pop(key, None)
    cmd = [blender(), "--background", "--factory-startup", "--disable-autoexec"]
    if scene:
        cmd.append(str(scene))
    cmd += ["--python-exit-code", "1", "--python", str(ROOT / "src" / script)]
    subprocess.run(cmd, cwd=ROOT, env={**clean, **env}, check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", nargs="?", default="study", choices=[*STILLS, "all"])
    p.add_argument(
        "--fetch", action="store_true", help="Download missing 4K skies from Poly Haven."
    )
    p.add_argument("--preview", action="store_true", help="Also render a 960 x 540 CPU proof.")
    p.add_argument("--frame", type=int, help="Blender frame number, from 1 to 960.")
    p.add_argument(
        "--replace", action="store_true", help="Replace matching generated .blend files."
    )
    args = p.parse_args()
    if args.frame is not None and not 1 <= args.frame <= 960:
        p.error("frame must be between 1 and 960")
    blender()
    modes = list(SKIES) if args.mode == "all" else [args.mode]
    for mode in modes:
        name = "Study" if mode == "study" else "Film-" + mode
        output = ROOT / "scenes" / (name + ".blend")
        if output.exists() and not args.replace:
            p.error(f"{output.name} exists. Save your edits separately before using --replace.")
    for mode in modes:
        if mode != "study":
            sky_for(mode, args.fetch)
    for mode in modes:
        frame = str(args.frame or STILLS[mode])
        env = dict(
            LIGHT="sunset" if mode == "study" else mode,
            START=frame,
            STUDY=str(int(mode == "study")),
        )
        if args.preview:
            env.update(TEST=frame, WIDTH="960", SPP="8", OUT="renders/study", PREFIX=mode + "-")
        run_blender("build.py", env)


if __name__ == "__main__":
    main()
