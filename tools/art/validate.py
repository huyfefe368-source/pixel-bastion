"""Validate sprite PNGs against the Bastion-40 palette and alpha rules.

Spec 15.2: only palette colors; alpha only 0 or 255, except the ground
shadow at ~45% alpha. Usage: python tools/art/validate.py [path ...]
Defaults to game/assets. Exits 1 on any violation.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import PALETTE_RGB  # noqa: E402

SHADOW_ALPHA = range(102, 129)  # ~45% of 255
MAX_SIZE = 512


def validate_file(path):
    from PIL import Image

    errors = []
    with Image.open(path) as img:
        if img.width == 0 or img.height == 0 or img.width > MAX_SIZE or img.height > MAX_SIZE:
            errors.append(f"size {img.width}x{img.height} outside 1..{MAX_SIZE}")
        rgba = img.convert("RGBA")
        for rgb, count in _color_counts(rgba):
            r, g, b, a = rgb
            if a == 0:
                continue
            if a != 255 and a not in SHADOW_ALPHA:
                errors.append(f"alpha {a} not allowed ({count} px)")
            elif a == 255 and (r, g, b) not in PALETTE_RGB:
                errors.append(f"color #{r:02x}{g:02x}{b:02x} not in Bastion-40 ({count} px)")
    return errors


def _color_counts(img):
    colors = img.getcolors(maxcolors=1 << 24)
    if colors is None:  # too many colors; fall back to per-pixel scan
        from collections import Counter
        return [(px, n) for px, n in Counter(img.getdata()).items()]
    return [(px, n) for n, px in colors]


def main(argv):
    roots = [Path(p) for p in argv[1:]] or [Path("game/assets")]
    files = []
    for root in roots:
        files.extend(sorted(root.rglob("*.png")) if root.is_dir() else [root])
    failures = 0
    for f in files:
        for err in validate_file(f):
            print(f"FAIL {f}: {err}")
            failures += 1
    print(f"validate: {len(files)} PNG file(s), {failures} violation(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
