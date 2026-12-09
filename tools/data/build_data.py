"""Build game/data/*.json from the Markdown tables in docs/SPEC.md.

M0 skeleton: verifies the spec is present and reports the planned outputs
(spec section 17). Table parsing and count/reference validation land with
the content milestones. Usage: python tools/data/build_data.py [--check]
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "docs" / "SPEC.md"
DATA_DIR = ROOT / "game" / "data"

PLANNED = [
    "weapons.json", "weapon_system.json", "classes.json", "enemies.json",
    "affixes.json", "bosses.json", "maps.json", "raids.json", "events.json",
    "mutators.json", "pets.json", "crates.json", "economy.json",
    "quests.json", "redeem_codes.json", "items.json", "waves.json",
    "gun_anchors.json",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="only verify inputs, write nothing")
    args = parser.parse_args()

    if not SPEC.is_file():
        print(f"FAIL: spec not found at {SPEC}", file=sys.stderr)
        return 1
    text = SPEC.read_text(encoding="utf-8")
    if "Pixel Bastion" not in text:
        print("FAIL: docs/SPEC.md does not look like the Pixel Bastion spec",
              file=sys.stderr)
        return 1
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    mode = "check" if args.check else "skeleton"
    print(f"build_data ({mode}): spec OK ({len(text)} chars); "
          f"{len(PLANNED)} JSON outputs planned, parsing not yet implemented (M0)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
