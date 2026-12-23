"""Each entry is a Blender camera index. Each camera has four seconds at 24fps."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUTS = {"cloud": (2, 6, 10, 7, 5), "sunset": (5, 4, 10, 8, 7), "violet": (7, 2, 5, 10, 6)}
TITLES = {"cloud": "云从塔间过", "sunset": "落日照浦江", "violet": "灯火渡江"}
ANGLES = ["沿江", "天心", "浦西", "云端", "框景", "江面", "陆家嘴", "向西", "北外滩", "外滩钟楼"]


def indices(cam):
    return range(96 * (cam - 1) + 1, cam * 96 + 1)


def sequence(mood, cam, folder="full"):
    return [ROOT / "renders" / folder / f"{mood}-{i:04d}.png" for i in indices(cam)]


def transitions():
    # First output frame, lighting, borrowed camera, source offset
    for start, incoming, outgoing, b0, b1 in [
        (481, "sunset", "cloud", 469, 385),
        (961, "violet", "sunset", 661, 577),
    ]:
        for dst, light, camera, frame, reverse in (
            (start - 12, incoming, outgoing, b0, False),
            (start, outgoing, incoming, b1, True),
        ):
            yield dst, light, camera, frame, reverse


def motion_bridges():
    for dst, light, camera, frame, reverse in transitions():
        files = [
            ROOT / "renders" / "bridges" / f"{light}-{camera}-{i:04d}.png"
            for i in range(frame, frame + 12)
        ]
        yield dst, files, reverse


def complete(f):
    try:
        with f.open("rb") as src:
            header = src.read(24)
            src.seek(-12, 2)
            return (
                header[:8] == b"\x89PNG\r\n\x1a\n"
                and header[16:24] == bytes.fromhex("0000078000000438")
                and src.read() == bytes.fromhex("0000000049454e44ae426082")
            )
    except OSError:
        return False
