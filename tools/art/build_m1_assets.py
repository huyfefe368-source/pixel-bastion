"""Generate M1 pixel art by code (spec 15), art-overhaul edition.

Detailed 48px character frames (hero idle 4 / walk 8 / death 6 per
direction, zombie walk 8 / attack 4 / death 6), pistol g101 in 32
angles (RotSprite, spec 5.2), varied map tiles + props, FX sheet.
No AI images; every pixel is placed by shapes in Bastion-40 palette.
Outputs PNG sheets into game/assets + gun anchors JSON + asset sheet.
"""
import json
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import PALETTE  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SPRITES = ROOT / "game" / "assets" / "sprites"
TILES = ROOT / "game" / "assets" / "tiles"
DATA = ROOT / "game" / "data"
SCREENS = ROOT / "docs" / "screens"
CHAR = 48          # character frame size (art pixels)
FEET = 45          # baseline y inside a character frame


def C(name, alpha=255):
    return PALETTE[name] + (alpha,)


def canvas(w=CHAR, h=CHAR):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def outline(img, color="ink0"):
    """1px dark outline around opaque pixels (spec 15.2)."""
    px = img.load()
    src = img.copy().load()
    for y in range(img.height):
        for x in range(img.width):
            if src[x, y][3] != 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < img.width and 0 <= ny < img.height \
                        and src[nx, ny][3] != 0:
                    px[x, y] = C(color)
                    break
    return img


def R(d, box, color):
    d.rectangle(box, fill=C(color))


def P(d, pts, color):
    d.polygon(pts, fill=C(color))


def L(d, pts, color, width=1):
    d.line(pts, fill=C(color), width=width)


def E(d, box, color):
    d.ellipse(box, fill=C(color))


# ---------------------------------------------------------------- hero
WALK_SWING = [0, 3, 4, 3, 0, -3, -4, -3]     # leg swing per walk frame
WALK_LIFT = [0, 2, 3, 1, 0, 2, 3, 1]         # foot lift, alternating
WALK_BOB = [0, -1, -2, -1, 0, -1, -2, -1]    # body bob (up = negative)


def _hero_legs(d, direction, pose, frame):
    swing = WALK_SWING[frame % 8] if pose == "walk" else 0
    lift = WALK_LIFT[frame % 8] if pose == "walk" else 0
    lift2 = WALK_LIFT[(frame + 4) % 8] if pose == "walk" else 0
    if direction == "side":
        # Back leg (darker), then front leg; boots point right.
        for dx, lf, pants, boot in ((-swing, lift2, "gr0", "br0"),
                                    (swing, lift, "gr1", "br1")):
            hipx = 22 + dx // 2
            footx = 21 + dx
            P(d, [(hipx, 32), (hipx + 6, 32), (footx + 5, FEET - 3 - lf),
                  (footx, FEET - 3 - lf)], pants)
            R(d, [footx - 1, FEET - 4 - lf, footx + 7, FEET - 1 - lf], boot)
            R(d, [footx - 1, FEET - 1 - lf, footx + 7, FEET - lf], "br0")
            R(d, [footx + 4, FEET - 4 - lf, footx + 7, FEET - 3 - lf], "br2")
    else:
        for side, lf in ((-1, lift), (1, lift2)):
            x = 24 + side * 6
            R(d, [x - 4, 32, x + 3, FEET - 4 - lf], "gr0" if side < 0 else "gr1")
            R(d, [x - 4, 32, x - 2, FEET - 4 - lf], "gr2" if side > 0 else "gr1")
            R(d, [x - 3, 36, x + 2, 38], "gr0")            # knee pad shadow
            R(d, [x - 5, FEET - 4 - lf, x + 4, FEET - 1 - lf], "br1")
            R(d, [x - 5, FEET - 1 - lf, x + 4, FEET - lf], "br0")
            R(d, [x - 5, FEET - 4 - lf, x - 2, FEET - 3 - lf], "br2")
            for i in range(3):                              # boot laces
                R(d, [x - 2 + i * 2, FEET - 4 - lf, x - 1 + i * 2,
                      FEET - 4 - lf], "ink0")


def _hero_torso(d, direction, y, breathe):
    if direction == "side":
        P(d, [(17, 18 + y), (30, 17 + y), (32, 33 + y), (18, 34 + y)], "gr1")
        P(d, [(17, 18 + y), (23, 17 + y), (23, 34 + y), (18, 34 + y)], "gr2")
        P(d, [(28, 17 + y), (32, 33 + y), (29, 33 + y), (26, 18 + y)], "gr0")
        R(d, [14, 19 + y, 19, 31 + y], "gr0")               # backpack
        R(d, [15, 21 + y, 18, 25 + y], "gr1")
        R(d, [15, 27 + y, 18, 29 + y], "or2")               # bedroll strap
        R(d, [18, 31 + y, 32, 34 + y], "br0")               # belt
        R(d, [25, 31 + y, 28, 34 + y], "ye1")
        for i in range(5):                                  # chest strap
            R(d, [24 + i, 19 + y + i * 2, 26 + i, 20 + y + i * 2], "br2")
        R(d, [28, 26 + y, 31, 30 + y], "br1")               # pouch
        R(d, [28, 26 + y, 31, 27 + y], "br2")
        return
    # Front / back torso with vest panels.
    R(d, [14, 17 + y, 34, 34 + y], "gr1")
    R(d, [14, 17 + y, 20, 34 + y], "gr2")                   # lit left side
    R(d, [30, 17 + y, 34, 34 + y], "gr0")                   # shadow right
    R(d, [14, 17 + y, 34, 19 + y], "gr2")                   # shoulders
    R(d, [14, 31 + y, 34, 34 + y], "br0")                   # belt
    R(d, [22, 31 + y, 26, 34 + y], "ye1")                   # buckle
    R(d, [23, 32 + y, 25, 33 + y], "br0")
    if direction == "down":
        R(d, [18, 20 + y + breathe, 30, 30 + y], "gr0")     # vest
        R(d, [18, 20 + y + breathe, 30, 22 + y + breathe], "gr1")
        for i in range(4):                                  # MOLLE rows
            R(d, [19, 23 + y + i * 2, 29, 23 + y + i * 2], "gr1")
        for i in range(8):                                  # diagonal strap
            R(d, [16 + i * 2, 18 + y + i, 18 + i * 2, 19 + y + i], "br2")
            R(d, [16 + i * 2, 19 + y + i, 17 + i * 2, 19 + y + i], "br3")
        R(d, [27, 25 + y, 32, 30 + y], "or2")               # ammo pouch
        R(d, [27, 25 + y, 32, 27 + y], "or1")
        R(d, [29, 27 + y, 30, 28 + y], "ye1")
        R(d, [15, 26 + y, 19, 30 + y], "br1")               # side pouch
        R(d, [15, 26 + y, 19, 27 + y], "br2")
        R(d, [20, 17 + y, 28, 19 + y], "gr0")               # collar
        R(d, [22, 18 + y, 26, 20 + y], "sk1")               # neck
    else:  # up: backpack with straps, bedroll, canteen
        R(d, [16, 18 + y, 32, 32 + y], "gr0")
        R(d, [16, 18 + y, 32, 21 + y], "gr1")
        R(d, [18, 22 + y, 30, 28 + y], "gr1")
        R(d, [18, 22 + y, 24, 28 + y], "gr2")
        R(d, [20, 24 + y, 28, 25 + y], "gr0")
        R(d, [17, 29 + y, 31, 32 + y], "or2")               # bedroll
        R(d, [17, 29 + y, 31, 30 + y], "or1")
        R(d, [21, 29 + y, 22, 32 + y], "br0")
        R(d, [27, 29 + y, 28, 32 + y], "br0")
        R(d, [31, 24 + y, 34, 29 + y], "cy1")               # canteen
        R(d, [32, 23 + y, 33, 24 + y], "st2")


def _hero_arms(d, direction, y, pose, frame):
    swing = WALK_SWING[frame % 8] if pose == "walk" else 0
    idle_sway = [0, 1, 1, 0][frame % 4] if pose == "idle" else 0
    if direction == "side":
        # Rear arm swings; front arm reaches forward to the gun grip.
        P(d, [(19, 19 + y), (24, 19 + y), (22 - swing // 2, 31 + y),
              (17 - swing // 2, 30 + y)], "gr0")
        E(d, [16 - swing // 2, 29 + y, 21 - swing // 2, 34 + y], "sk1")
        P(d, [(27, 19 + y), (33, 20 + y), (40, 27 + y), (35, 30 + y)], "gr1")
        P(d, [(27, 19 + y), (31, 19 + y), (37, 25 + y), (34, 27 + y)], "gr2")
        E(d, [37, 26 + y, 43, 32 + y], "sk2")               # hand on grip
        R(d, [39, 27 + y, 42, 28 + y], "sk3")
        return
    for side, sw in ((-1, swing), (1, -swing)):
        x = 24 + side * 11
        hand_y = 31 + y + (sw // 2 if pose == "walk" else idle_sway)
        P(d, [(x - 3, 18 + y), (x + 3, 18 + y), (x + 3, 27 + y),
              (x - 3, 27 + y)], "gr1" if side < 0 else "gr0")
        R(d, [x - 3, 18 + y, x - 1, 27 + y], "gr2" if side < 0 else "gr1")
        R(d, [x - 3, 24 + y, x + 3, 26 + y], "gr0")         # cuff
        E(d, [x - 3, hand_y - 3, x + 3, hand_y + 3], "sk2")
        R(d, [x - 2, hand_y - 2, x, hand_y - 1], "sk3")
        for i in range(3):                                  # fingers
            R(d, [x - 2 + i * 2, hand_y + 2, x - 1 + i * 2, hand_y + 3], "sk1")


def _hero_head(d, direction, y, blink):
    if direction == "side":
        E(d, [17, 3 + y, 34, 19 + y], "sk2")                # skull/face
        P(d, [(30, 10 + y), (36, 13 + y), (30, 15 + y)], "sk2")  # nose
        R(d, [26, 14 + y, 34, 19 + y], "sk1")               # jaw shade
        R(d, [19, 6 + y, 24, 12 + y], "sk3")                # cheek light
        E(d, [21, 11 + y, 25, 15 + y], "sk1")               # ear
        R(d, [22, 12 + y, 23, 13 + y], "sk0")
        if blink:
            R(d, [28, 10 + y, 31, 10 + y], "ink0")
        else:
            R(d, [28, 9 + y, 30, 12 + y], "ink0")
            R(d, [28, 9 + y, 29, 10 + y], "white")
        R(d, [27, 7 + y, 31, 8 + y], "br0")                 # brow
        R(d, [30, 16 + y, 33, 16 + y], "sk0")               # mouth
        for i in range(4):                                  # stubble
            R(d, [27 + i * 2, 17 + y, 27 + i * 2, 17 + y], "br1")
        # Cap with forward brim.
        P(d, [(16, 8 + y), (18, 2 + y), (31, 2 + y), (34, 8 + y)], "gr1")
        P(d, [(16, 8 + y), (18, 2 + y), (25, 2 + y), (25, 8 + y)], "gr2")
        R(d, [30, 7 + y, 40, 9 + y], "gr0")                 # brim
        R(d, [30, 7 + y, 40, 7 + y], "gr1")
        R(d, [23, 3 + y, 26, 5 + y], "ye1")                 # badge
        R(d, [16, 8 + y, 20, 13 + y], "br1")                # hair back
        return
    E(d, [15, 3 + y, 33, 20 + y], "sk2")
    R(d, [15, 12 + y, 18, 18 + y], "sk3")                   # left light
    R(d, [29, 10 + y, 33, 19 + y], "sk1")                   # right shade
    E(d, [13, 10 + y, 16, 15 + y], "sk2")                   # ears
    E(d, [32, 10 + y, 35, 15 + y], "sk1")
    if direction == "up":
        P(d, [(14, 10 + y), (16, 2 + y), (32, 2 + y), (34, 10 + y)], "gr1")
        P(d, [(14, 10 + y), (16, 2 + y), (24, 2 + y), (24, 10 + y)], "gr2")
        R(d, [14, 9 + y, 34, 11 + y], "gr0")
        R(d, [21, 4 + y, 27, 7 + y], "gr0")                 # cap strap
        R(d, [23, 5 + y, 25, 6 + y], "st2")
        R(d, [16, 11 + y, 32, 17 + y], "br1")               # hair
        R(d, [16, 11 + y, 22, 17 + y], "br2")
        for i in range(5):
            R(d, [18 + i * 3, 16 + y, 19 + i * 3, 18 + y], "br0")
        R(d, [20, 17 + y, 28, 20 + y], "sk1")               # neck
        return
    # Face: eyes, brows, nose, mouth, stubble.
    for ex in (19, 27):
        R(d, [ex - 1, 7 + y, ex + 3, 8 + y], "br0")         # brow
        if blink:
            R(d, [ex, 11 + y, ex + 2, 11 + y], "ink0")
        else:
            R(d, [ex, 10 + y, ex + 2, 13 + y], "ink0")
            R(d, [ex, 10 + y, ex, 11 + y], "white")
    R(d, [23, 12 + y, 25, 15 + y], "sk1")                   # nose
    R(d, [23, 15 + y, 25, 15 + y], "sk0")
    R(d, [21, 17 + y, 27, 17 + y], "sk0")                   # mouth
    R(d, [22, 18 + y, 26, 18 + y], "sk1")
    for i in range(6):
        R(d, [18 + i * 2, 19 + y, 18 + i * 2, 19 + y], "br1")
    # Cap.
    P(d, [(14, 8 + y), (16, 1 + y), (32, 1 + y), (34, 8 + y)], "gr1")
    P(d, [(14, 8 + y), (16, 1 + y), (24, 1 + y), (24, 8 + y)], "gr2")
    R(d, [13, 7 + y, 35, 9 + y], "gr0")                     # brim
    R(d, [13, 7 + y, 35, 7 + y], "gr1")
    R(d, [22, 3 + y, 26, 6 + y], "ye1")                     # badge
    R(d, [23, 4 + y, 25, 5 + y], "or2")
    L(d, [(24, 1 + y), (24, 7 + y)], "gr0")                 # cap seam


def hero_frame(direction, pose, frame):
    if pose == "death":
        base = hero_frame(direction, "idle", 0)
        return _death_transform(base, frame, side=direction == "side")
    img = canvas()
    d = ImageDraw.Draw(img)
    if pose == "walk":
        y = WALK_BOB[frame % 8]
        breathe = 0
    else:
        y = [0, 0, -1, 0][frame % 4]
        breathe = [0, 1, 1, 0][frame % 4]
    lean = 1 if direction == "side" and pose == "walk" else 0
    _hero_legs(d, direction, pose, frame)
    _hero_arms(d, direction, y, pose, frame)
    _hero_torso(d, direction, y, breathe)
    if direction == "side":
        _hero_arms(d, direction, y, pose, frame)  # front arm over torso
    _hero_head(d, direction, y + lean * 0, blink=(pose == "idle" and frame == 3))
    return outline(img)


# -------------------------------------------------------------- zombie
Z_SWAY = [-1, 0, 1, 1, 0, -1, -1, 0]
Z_BOB = [0, 1, 1, 0, 0, 1, 1, 0]
Z_SWING = [0, 2, 3, 1, 0, -2, -3, -1]


def _zombie_legs(d, direction, frame, attack):
    swing = 0 if attack else Z_SWING[frame % 8]
    lift = WALK_LIFT[frame % 8] if not attack else 0
    lift2 = WALK_LIFT[(frame + 3) % 8] if not attack else 0
    if direction == "side":
        for dx, lf, pants in ((-swing, lift2, "ink2"), (swing, lift, "ink3")):
            hipx = 22 + dx // 2
            footx = 20 + dx
            P(d, [(hipx, 32), (hipx + 5, 32), (footx + 4, FEET - 3 - lf),
                  (footx, FEET - 3 - lf)], pants)
            R(d, [footx, FEET - 3 - lf, footx + 7, FEET - 1 - lf], "zo1")
            for i in range(3):                              # toes
                R(d, [footx + 6, FEET - 3 - lf + i, footx + 8,
                      FEET - 3 - lf + i], "zo2")
            R(d, [hipx, 36, hipx + 3, 38], "zo1")           # torn knee
    else:
        for side, lf in ((-1, lift), (1, lift2)):
            x = 24 + side * 5
            R(d, [x - 3, 32, x + 3, FEET - 3 - lf],
              "ink2" if side < 0 else "ink3")
            R(d, [x - 3, 37, x + 1, 39], "zo1")             # tear
            R(d, [x - 4, FEET - 3 - lf, x + 4, FEET - 1 - lf], "zo1")
            for i in range(3):
                R(d, [x - 3 + i * 3, FEET - 1 - lf, x - 2 + i * 3,
                      FEET - lf], "zo2")


def _zombie_torso(d, direction, y, sway):
    x0 = 15 + sway
    if direction == "side":
        P(d, [(18 + sway, 19 + y), (31 + sway, 17 + y), (30 + sway, 34 + y),
              (17 + sway, 34 + y)], "br1")                 # hunched shirt
        P(d, [(18 + sway, 19 + y), (24 + sway, 18 + y), (23 + sway, 34 + y),
              (17 + sway, 34 + y)], "br2")
        R(d, [24 + sway, 24 + y, 29 + sway, 29 + y], "zo1")  # belly tear
        R(d, [26 + sway, 26 + y, 28 + sway, 30 + y], "rd1")  # wound
        R(d, [27 + sway, 30 + y, 27 + sway, 33 + y], "rd2")  # drip
        R(d, [17 + sway, 32 + y, 30 + sway, 34 + y], "br0")
        return
    R(d, [x0, 18 + y, x0 + 18, 34 + y], "br1")
    R(d, [x0, 18 + y, x0 + 6, 34 + y], "br2")
    R(d, [x0 + 14, 18 + y, x0 + 18, 34 + y], "br0")
    # Jagged torn hem.
    for i in range(6):
        P(d, [(x0 + i * 3, 34 + y), (x0 + i * 3 + 3, 34 + y),
              (x0 + i * 3 + 1, 37 + y - (i % 2))], "br1")
    if direction == "down":
        R(d, [x0 + 4, 23 + y, x0 + 10, 29 + y], "zo1")      # chest tear
        R(d, [x0 + 6, 25 + y, x0 + 9, 30 + y], "rd1")
        R(d, [x0 + 7, 30 + y, x0 + 7, 33 + y], "rd2")
        R(d, [x0 + 12, 20 + y, x0 + 15, 23 + y], "zo2")     # shoulder hole
        for i in range(3):                                  # ribs hint
            L(d, [(x0 + 5, 24 + y + i * 2), (x0 + 9, 24 + y + i * 2)], "zo3")
    else:
        R(d, [x0 + 5, 21 + y, x0 + 13, 30 + y], "br0")     # back tear
        R(d, [x0 + 7, 23 + y, x0 + 11, 28 + y], "zo0")
        L(d, [(x0 + 9, 20 + y), (x0 + 9, 31 + y)], "zo1")   # spine
        for i in range(4):
            R(d, [x0 + 8, 22 + y + i * 2, x0 + 10, 22 + y + i * 2], "zo2")


def _zombie_arms(d, direction, y, frame, attack):
    # attack frame 0..3: windup, reach, lunge, recover
    reach = [0, 3, 6, 2][frame % 4] if attack else 0
    sway = Z_SWAY[frame % 8]
    droop = [0, 1, 2, 1, 0, 1, 2, 1][frame % 8]
    if direction == "side":
        # Far arm hangs, near arm reaches forward with claws.
        P(d, [(20, 20 + y), (24, 20 + y), (21 + sway, 33 + y),
              (17 + sway, 32 + y)], "zo0")
        E(d, [16 + sway, 31 + y, 21 + sway, 36 + y], "zo1")
        ex = 38 + reach
        P(d, [(28, 19 + y), (33, 20 + y), (ex, 25 + y - reach // 2),
              (ex - 3, 29 + y)], "zo1")
        P(d, [(28, 19 + y), (32, 19 + y), (ex - 2, 23 + y), (ex - 5, 26 + y)],
          "zo2")
        E(d, [ex - 2, 23 + y - reach // 2, ex + 4, 29 + y], "zo2")
        for i in range(3):                                  # claws
            L(d, [(ex + 3, 24 + y + i * 2), (ex + 7, 23 + y + i * 2)], "zo3")
        R(d, [30, 21 + y, 33, 24 + y], "br1")              # sleeve remnant
        return
    for side in (-1, 1):
        x = 24 + side * 10 + sway
        hand_y = 34 + y + droop + (reach if direction == "down" else 0)
        P(d, [(x - 3, 19 + y), (x + 3, 19 + y),
              (x + 2 + side, hand_y - 4), (x - 3 + side, hand_y - 4)],
          "zo1" if side < 0 else "zo0")
        R(d, [x - 3, 19 + y, x + 3, 23 + y], "br1")        # torn sleeve
        E(d, [x - 3 + side, hand_y - 5, x + 3 + side, hand_y + 1], "zo2")
        for i in range(3):
            L(d, [(x - 2 + side + i * 2, hand_y),
                  (x - 2 + side + i * 2, hand_y + 3)], "zo3")


def _zombie_head(d, direction, y, sway, attack, frame):
    tilt = sway
    if direction == "side":
        hx = 22 + tilt + ([0, 1, 3, 1][frame % 4] if attack else 0)
        E(d, [hx, 5 + y, hx + 16, 20 + y], "zo1")
        P(d, [(hx + 12, 12 + y), (hx + 19, 15 + y), (hx + 12, 17 + y)], "zo1")
        R(d, [hx + 8, 15 + y, hx + 16, 20 + y], "zo0")      # jaw shade
        R(d, [hx + 2, 7 + y, hx + 7, 12 + y], "zo2")        # scalp light
        R(d, [hx + 1, 4 + y, hx + 8, 7 + y], "br0")         # hair patch
        R(d, [hx + 9, 3 + y, hx + 13, 6 + y], "br0")
        # Glowing eye.
        R(d, [hx + 11, 10 + y, hx + 14, 13 + y], "rd2")
        R(d, [hx + 12, 11 + y, hx + 13, 12 + y], "ye1")
        R(d, [hx + 10, 8 + y, hx + 15, 9 + y], "zo0")       # brow ridge
        # Open mouth with teeth.
        R(d, [hx + 12, 16 + y, hx + 18, 19 + y], "rd0")
        for i in range(3):
            R(d, [hx + 13 + i * 2, 16 + y, hx + 14 + i * 2, 17 + y], "white")
        R(d, [hx + 15, 19 + y, hx + 15, 22 + y], "rd1")     # drool
        R(d, [hx + 3, 13 + y, hx + 6, 16 + y], "rd1")       # cheek wound
        E(d, [hx + 4, 11 + y, hx + 8, 15 + y], "zo0")       # ear hole
        return
    hx = 16 + tilt
    E(d, [hx, 4 + y, hx + 17, 21 + y], "zo1")
    R(d, [hx, 10 + y, hx + 4, 18 + y], "zo2")
    R(d, [hx + 13, 9 + y, hx + 17, 20 + y], "zo0")
    R(d, [hx + 1, 3 + y, hx + 7, 7 + y], "br0")             # hair tufts
    R(d, [hx + 10, 2 + y, hx + 15, 6 + y], "br0")
    R(d, [hx + 6, 4 + y, hx + 10, 6 + y], "zo0")
    if direction == "up":
        R(d, [hx + 3, 8 + y, hx + 14, 15 + y], "zo0")
        R(d, [hx + 5, 15 + y, hx + 12, 19 + y], "zo1")
        R(d, [hx + 7, 12 + y, hx + 10, 14 + y], "rd1")
        return
    # Glowing mismatched eyes.
    R(d, [hx + 3, 10 + y, hx + 6, 13 + y], "rd2")
    R(d, [hx + 4, 11 + y, hx + 5, 12 + y], "ye1")
    R(d, [hx + 11, 10 + y, hx + 14, 13 + y], "ye1")
    R(d, [hx + 12, 11 + y, hx + 13, 12 + y], "rd2")
    R(d, [hx + 2, 8 + y, hx + 7, 9 + y], "zo0")
    R(d, [hx + 10, 8 + y, hx + 15, 9 + y], "zo0")
    R(d, [hx + 7, 13 + y, hx + 9, 15 + y], "zo0")           # nose
    # Gaping mouth, teeth, blood.
    E(d, [hx + 5, 16 + y, hx + 13, 21 + y], "rd0")
    for i in range(4):
        R(d, [hx + 6 + i * 2, 16 + y, hx + 7 + i * 2, 17 + y], "white")
    R(d, [hx + 8, 20 + y, hx + 9, 23 + y], "rd1")
    R(d, [hx + 1, 14 + y, hx + 4, 17 + y], "rd1")           # cheek wound
    L(d, [(hx + 2, 17 + y), (hx + 2, 20 + y)], "rd2")


def zombie_frame(direction, pose, frame):
    if pose == "death":
        base = zombie_frame(direction, "walk", 0)
        return _death_transform(base, frame, side=direction == "side",
                                blood=True)
    img = canvas()
    d = ImageDraw.Draw(img)
    attack = pose == "attack"
    y = Z_BOB[frame % 8] + ([0, -1, 1, 0][frame % 4] if attack else 0)
    sway = Z_SWAY[frame % 8]
    lunge = [0, 1, 3, 1][frame % 4] if attack else 0
    _zombie_legs(d, direction, frame, attack)
    _zombie_arms(d, direction, y, frame, attack)
    _zombie_torso(d, direction, y, sway + (lunge if direction == "side" else 0))
    _zombie_head(d, direction, y, sway, attack, frame)
    return outline(img)


def _death_transform(base, frame, side=False, blood=False):
    """Collapse: squash toward the ground (front/back) or topple
    sideways (profile), with a growing blood pool for zombies."""
    img = canvas()
    d = ImageDraw.Draw(img)
    if blood and frame >= 1:
        w = 6 + frame * 5
        E(d, [24 - w, 40, 24 + w, 47], "rd0")
        E(d, [24 - w // 2, 42, 24 + w // 2, 46], "rd1")
        for i in range(frame):
            E(d, [10 + i * 7, 43 + (i % 2), 14 + i * 7, 46], "rd1")
    if side:
        angle = [0, -18, -42, -68, -86, -90][frame]
        rotated = base.rotate(angle, resample=Image.NEAREST,
                              center=(24, FEET))
        img.alpha_composite(rotated, (0, 2 if frame >= 4 else 0))
    else:
        squash = [1.0, 0.86, 0.68, 0.5, 0.38, 0.34][frame]
        spread = [1.0, 1.04, 1.1, 1.16, 1.22, 1.26][frame]
        w = int(CHAR * spread)
        h = max(4, int(CHAR * squash))
        body = base.resize((w, h), Image.NEAREST)
        img.alpha_composite(body, ((CHAR - w) // 2, CHAR - 2 - h))
    return img


def _sheet(frame_fn, path, layout):
    """layout: per direction list of (pose, frame) in reading order,
    wrapped 9 columns x 2 rows per direction (sheet 432x288)."""
    sheet = canvas(CHAR * 9, CHAR * 6)
    for row_dir, direction in enumerate(["down", "up", "side"]):
        for i, (pose, frame) in enumerate(layout):
            col, sub = i % 9, i // 9
            sheet.alpha_composite(frame_fn(direction, pose, frame),
                                  (col * CHAR, (row_dir * 2 + sub) * CHAR))
    sheet.save(path)
    return sheet


HERO_LAYOUT = ([("idle", i) for i in range(4)]
               + [("walk", i) for i in range(8)]
               + [("death", i) for i in range(6)])
ZOMBIE_LAYOUT = ([("walk", i) for i in range(8)]
                 + [("attack", i) for i in range(4)]
                 + [("death", i) for i in range(6)])


# ----------------------------------------------------------------- gun
GRIP = (16, 27)
MUZZLE = (43, 21)


def gun_base():
    """Detailed pistol g101 pointing right in a 48px frame."""
    img = canvas()
    d = ImageDraw.Draw(img)
    # Slide with bevel, serrations, ejection port.
    P(d, [(10, 18), (42, 18), (44, 20), (44, 24), (10, 24)], "st1")
    R(d, [10, 18, 42, 20], "st2")
    R(d, [10, 23, 44, 24], "ink2")
    for i in range(4):                                      # rear serrations
        L(d, [(13 + i * 2, 19), (12 + i * 2, 23)], "ink2")
    R(d, [26, 19, 33, 22], "ink2")                          # ejection port
    R(d, [27, 20, 32, 21], "ye1")                           # brass inside
    R(d, [40, 20, 44, 23], "ink1")                          # muzzle
    R(d, [42, 21, 44, 22], "ink0")                          # bore
    R(d, [38, 15, 40, 18], "st2")                           # front sight
    R(d, [39, 15, 39, 16], "rd2")
    R(d, [11, 15, 15, 18], "st1")                           # rear sight
    R(d, [12, 16, 12, 17], "ink0")
    R(d, [14, 16, 14, 17], "ink0")
    R(d, [8, 19, 10, 23], "st1")                            # hammer
    R(d, [8, 19, 9, 20], "st2")
    # Frame + accessory rail.
    R(d, [10, 24, 38, 27], "ink2")
    R(d, [10, 24, 38, 25], "st1")
    for i in range(4):
        R(d, [28 + i * 3, 26, 29 + i * 3, 27], "ink0")
    R(d, [18, 25, 22, 26], "ye1")                           # accent stripe
    R(d, [14, 25, 15, 26], "st2")                           # takedown pin
    # Trigger + guard.
    P(d, [(22, 27), (30, 27), (29, 32), (23, 32)], "ink2")
    P(d, [(24, 28), (28, 28), (27, 31), (24, 31)], "ink0")
    L(d, [(26, 28), (25, 31)], "st2", width=2)
    # Grip with checkered panels, angled back.
    P(d, [(11, 26), (19, 26), (16, 42), (8, 42)], "br1")
    P(d, [(11, 26), (14, 26), (11, 42), (8, 42)], "br2")
    P(d, [(17, 26), (19, 26), (16, 42), (14, 42)], "br0")
    for row in range(5):
        for col in range(3):
            x = 10 + col * 3 - row // 2
            y = 29 + row * 3
            if (row + col) % 2 == 0:
                R(d, [x, y, x + 1, y + 1], "br0")
    R(d, [13, 27, 15, 29], "st2")                           # mag release
    R(d, [7, 42, 17, 45], "ink2")                           # magazine base
    R(d, [7, 42, 17, 43], "st1")
    return outline(img)


def rotsprite(src, angle_deg, grip=GRIP, size=CHAR):
    """RotSprite (spec 5.2): upscale x8 nearest, rotate, downscale by
    majority vote. angle_deg clockwise on screen."""
    big = src.resize((size * 8, size * 8), Image.NEAREST)
    rotated = big.rotate(-angle_deg, resample=Image.NEAREST,
                         center=(grip[0] * 8 + 4, grip[1] * 8 + 4))
    out = canvas(size, size)
    rp = rotated.load()
    op = out.load()
    for y in range(size):
        for x in range(size):
            counts = {}
            for by in range(8):
                for bx in range(8):
                    px = rp[x * 8 + bx, y * 8 + by]
                    counts[px] = counts.get(px, 0) + 1
            best = max(counts.items(), key=lambda kv: kv[1])[0]
            if counts[best] >= 12:
                op[x, y] = best
    return out


def rotate_point(pt, angle_deg, grip=GRIP, flipped=False):
    dx = pt[0] - grip[0]
    dy = pt[1] - grip[1]
    if flipped:
        dy = -dy
    a = math.radians(angle_deg)
    x = grip[0] + dx * math.cos(a) - dy * math.sin(a)
    y = grip[1] + dx * math.sin(a) + dy * math.cos(a)
    return [round(x), round(y)]


def build_gun():
    base = gun_base()
    flipped_src = base.transpose(Image.FLIP_TOP_BOTTOM)
    shift = 2 * GRIP[1] - (CHAR - 1)
    flipped_src = flipped_src.transform(
        (CHAR, CHAR), Image.AFFINE, (1, 0, 0, 0, 1, -shift))
    sheet = canvas(CHAR * 8, CHAR * 4)
    anchors = []
    for idx in range(32):
        angle = idx * 11.25
        flipped = 9 <= idx <= 23
        frame = rotsprite(flipped_src if flipped else base, angle)
        sheet.alpha_composite(frame, ((idx % 8) * CHAR, (idx // 8) * CHAR))
        anchors.append({
            "frame": idx,
            "grip": list(GRIP),
            "muzzle": rotate_point(MUZZLE, angle, flipped=flipped),
            "behind_body": 20 <= idx <= 28,
            "flipped": flipped,
        })
    sheet.save(SPRITES / "gun_g101.png")
    data = {"content_version": "m1", "schema_version": 1,
            "guns": {"g101": {"frame_size": CHAR, "cols": 8,
                              "frames": anchors}}}
    (DATA / "gun_anchors.json").write_text(
        json.dumps(data, indent=1, sort_keys=True) + "\n")
    return sheet


# --------------------------------------------------------------- tiles
# Tile indices (8 cols): row0 floor variants 0-7; row1 wall/gate/etc
# 8-15; row2 props 16-23. View mirrors these constants.
TILE_NAMES = ["floor_a", "floor_b", "floor_crack", "floor_stain",
              "floor_grass", "floor_debris", "floor_plate", "floor_worn",
              "wall_top", "wall_front", "gate", "wall_top_crack",
              "wall_front_dmg", "floor_dark", "floor_hazard", "drain",
              "crate", "barrel", "sandbags", "lamp", "rubble",
              "grass_big", "ammo_box", "puddle"]


def _floor_base(d, base="ink2", edge="ink3"):
    R(d, [0, 0, 31, 31], base)
    R(d, [0, 0, 31, 1], edge)
    R(d, [0, 0, 1, 31], edge)
    R(d, [0, 30, 31, 31], "ink0")
    R(d, [30, 0, 31, 31], "ink0")
    R(d, [2, 2, 29, 2], "ink1")
    R(d, [2, 2, 2, 29], "ink1")


def _speckle(d, rng, n, colors):
    for _ in range(n):
        x, y = rng.randrange(3, 28), rng.randrange(3, 28)
        R(d, [x, y, x + rng.choice([0, 1, 2]), y], rng.choice(colors))


def build_tiles():
    rng = random.Random(20261209)
    tiles = {}

    def make(name):
        img = canvas(32, 32)
        tiles[name] = img
        return img, ImageDraw.Draw(img)

    _, d = make("floor_a")
    _floor_base(d)
    _speckle(d, rng, 14, ["ink3", "ink3", "st1", "ink1"])
    _, d = make("floor_b")
    _floor_base(d, "ink2", "ink3")
    for i in range(4):                                      # slab seams
        R(d, [8 * i, 0, 8 * i, 31], "ink2")
        R(d, [0, 8 * i, 31, 8 * i], "ink2")
    _speckle(d, rng, 10, ["ink2", "ink3"])
    _, d = make("floor_crack")
    _floor_base(d)
    pts = [(4, 6), (10, 10), (14, 9), (19, 15), (24, 14), (28, 20)]
    L(d, pts, "ink0", width=2)
    L(d, [(14, 9), (16, 16), (15, 23)], "ink0")
    L(d, [(19, 15), (23, 21)], "ink0")
    _speckle(d, rng, 8, ["ink3", "st1"])
    _, d = make("floor_stain")
    _floor_base(d, "ink1", "ink2")
    E(d, [7, 10, 23, 21], "ink1")
    E(d, [10, 12, 20, 19], "zo0")
    E(d, [13, 14, 17, 17], "ink1")
    for x, y in [(7, 22), (24, 10), (20, 24)]:
        E(d, [x, y, x + 3, y + 2], "zo0")
    _, d = make("floor_grass")
    _floor_base(d)
    for gx, gy in [(5, 22), (13, 8), (21, 20), (26, 6), (9, 14)]:
        for i in range(5):
            L(d, [(gx + i, gy + 6), (gx + i - 1, gy + (i % 3))],
              "gr2" if i % 2 else "gr1")
        R(d, [gx + 1, gy + 5, gx + 4, gy + 6], "gr0")
    _speckle(d, rng, 6, ["ink3"])
    _, d = make("floor_debris")
    _floor_base(d, "ink1", "ink2")
    for x, y, w, c in [(5, 7, 5, "st1"), (18, 5, 4, "ink3"), (10, 18, 6, "br1"),
                       (22, 20, 5, "st1"), (6, 25, 4, "ink3")]:
        P(d, [(x, y + 3), (x + 2, y), (x + w, y + 1), (x + w - 1, y + 4)], c)
        R(d, [x + 1, y + 1, x + 3, y + 1], "st2")
    _speckle(d, rng, 12, ["ink3", "br2"])
    _, d = make("floor_plate")
    R(d, [0, 0, 31, 31], "ink3")
    R(d, [2, 2, 29, 29], "ink2")
    R(d, [2, 2, 29, 4], "ink4")
    for x, y in [(4, 4), (26, 4), (4, 26), (26, 26), (15, 4), (15, 26)]:
        E(d, [x, y, x + 2, y + 2], "st2")
        R(d, [x, y, x, y], "white")
    L(d, [(2, 16), (29, 16)], "ink1")
    _speckle(d, rng, 6, ["ink4", "st1"])
    _, d = make("floor_worn")
    _floor_base(d)
    E(d, [3, 12, 16, 26], "ink1")                           # worn patches
    E(d, [17, 4, 29, 15], "ink3")
    E(d, [8, 6, 18, 13], "ink1")
    _speckle(d, rng, 16, ["ink3", "ink1", "br1"])

    def wall_top(name, cracked):
        _, d = make(name)
        R(d, [0, 0, 31, 31], "st1")
        R(d, [0, 0, 31, 4], "st2")                          # top bevel light
        R(d, [0, 0, 3, 31], "st2")
        R(d, [0, 27, 31, 31], "ink2")                       # front shadow lip
        R(d, [27, 0, 31, 31], "ink3")
        R(d, [5, 6, 26, 25], "ink3")                        # inset panel
        R(d, [5, 6, 26, 8], "ink4")
        for x, y in [(7, 8), (23, 8), (7, 22), (23, 22)]:
            E(d, [x, y, x + 2, y + 2], "st2")
        _speckle(d, rng, 8, ["st2", "ink4"])
        if cracked:
            L(d, [(8, 4), (13, 12), (11, 19), (16, 27)], "ink0", width=2)
            L(d, [(13, 12), (20, 15)], "ink0")
            E(d, [20, 20, 27, 26], "ink2")
    wall_top("wall_top", False)
    wall_top("wall_top_crack", True)

    def wall_front(name, damaged):
        _, d = make(name)
        R(d, [0, 0, 31, 31], "ink3")
        R(d, [0, 0, 31, 5], "st1")                          # cap stone
        R(d, [0, 0, 31, 2], "st2")
        R(d, [0, 5, 31, 6], "ink1")
        for row in range(3):                                # brick courses
            y = 8 + row * 8
            R(d, [0, y + 6, 31, y + 7], "ink1")
            for x in range((row % 2) * 8 - 8, 32, 16):
                R(d, [x + 15, y, x + 15, y + 6], "ink1")
                R(d, [x + 1, y, x + 6, y + 1], "ink4")
        R(d, [0, 28, 31, 31], "ink1")                       # grime
        for i in range(6):
            R(d, [3 + i * 5, 26 + (i % 3), 4 + i * 5, 31], "zo0")
        if damaged:
            L(d, [(20, 6), (16, 14), (19, 22), (15, 31)], "ink0", width=2)
            E(d, [4, 16, 12, 23], "ink2")
            R(d, [6, 18, 9, 20], "ink1")
    wall_front("wall_front", False)
    wall_front("wall_front_dmg", True)

    _, d = make("gate")
    _floor_base(d, "ink1", "ink2")
    R(d, [2, 2, 29, 4], "ye1")
    R(d, [2, 27, 29, 29], "ye1")
    for i in range(4):                                      # hazard ticks
        P(d, [(3 + i * 7, 4), (7 + i * 7, 4), (5 + i * 7, 2), (2 + i * 7, 2)],
          "ink0")
        P(d, [(3 + i * 7, 29), (7 + i * 7, 29), (5 + i * 7, 27),
              (2 + i * 7, 27)], "ink0")
    for i in range(3):                                      # chevrons
        y = 8 + i * 6
        P(d, [(7, y), (16, y + 5), (25, y), (25, y + 3), (16, y + 8),
              (7, y + 3)], "rd1")
        P(d, [(10, y + 1), (16, y + 4), (22, y + 1), (22, y + 2),
              (16, y + 5), (10, y + 2)], "rd2")
    R(d, [2, 2, 4, 29], "st1")
    R(d, [27, 2, 29, 29], "st1")
    _, d = make("floor_dark")
    _floor_base(d, "ink1", "ink1")
    _speckle(d, rng, 8, ["ink2"])
    _, d = make("floor_hazard")
    _floor_base(d)
    for i in range(-2, 6):
        P(d, [(i * 8, 31), (i * 8 + 8, 0), (i * 8 + 12, 0), (i * 8 + 4, 31)],
          "ye1" if i % 2 == 0 else "ink0")
    R(d, [0, 0, 31, 2], "ink0")
    R(d, [0, 29, 31, 31], "ink0")
    _, d = make("drain")
    _floor_base(d)
    R(d, [5, 7, 27, 25], "ink0")
    R(d, [5, 7, 27, 9], "st1")
    for i in range(5):
        R(d, [7 + i * 4, 9, 9 + i * 4, 23], "st1")
        R(d, [7 + i * 4, 9, 7 + i * 4, 23], "st2")
    E(d, [8, 24, 24, 29], "zo0")

    # Props (transparent background, drawn over floor/wall).
    img, d = make("crate")
    R(d, [4, 8, 28, 29], "br1")
    R(d, [4, 8, 28, 12], "br2")
    R(d, [4, 8, 9, 29], "br2")
    R(d, [23, 8, 28, 29], "br0")
    for y in (15, 21):
        R(d, [4, y, 28, y + 1], "br0")
    L(d, [(5, 9), (27, 28)], "br0", width=2)
    L(d, [(27, 9), (5, 28)], "br0", width=2)
    R(d, [13, 16, 19, 21], "ye1")
    R(d, [14, 17, 18, 20], "br2")
    outline(img)
    img, d = make("barrel")
    E(d, [8, 4, 24, 10], "cy1")
    R(d, [8, 7, 24, 27], "cy0")
    R(d, [8, 7, 12, 27], "cy1")
    R(d, [20, 7, 24, 27], "ink2")
    for y in (12, 19, 25):
        R(d, [8, y, 24, y + 2], "st1")
        R(d, [8, y, 24, y], "st2")
    E(d, [8, 25, 24, 30], "cy0")
    R(d, [14, 14, 18, 18], "ye1")
    R(d, [15, 15, 17, 17], "rd1")
    outline(img)
    img, d = make("sandbags")
    for row, (y, n, off) in enumerate([(22, 3, 2), (16, 3, 5), (10, 2, 8)]):
        for i in range(n):
            x = off + i * 9
            E(d, [x, y, x + 11, y + 8], "br2" if (i + row) % 2 else "br3")
            E(d, [x + 2, y + 1, x + 7, y + 4], "br3")
            R(d, [x + 4, y + 6, x + 8, y + 7], "br1")
    outline(img)
    img, d = make("lamp")
    R(d, [14, 12, 17, 30], "ink2")
    R(d, [11, 29, 20, 31], "ink1")
    E(d, [9, 2, 22, 13], "ye1")
    E(d, [12, 4, 19, 11], "ye2")
    R(d, [14, 6, 17, 9], "white")
    P(d, [(8, 3), (23, 3), (20, 0), (11, 0)], "ink2")
    outline(img)
    img, d = make("rubble")
    for x, y, w, h, c in [(3, 20, 10, 7, "st1"), (13, 16, 12, 10, "ink3"),
                          (22, 21, 8, 6, "st1"), (8, 12, 7, 6, "ink4")]:
        P(d, [(x, y + h), (x + 2, y), (x + w - 2, y + 1), (x + w, y + h)], c)
        R(d, [x + 2, y + 1, x + 5, y + 2], "st2")
    _speckle(d, rng, 8, ["st2", "ink4"])
    outline(img)
    img, d = make("grass_big")
    for gx in range(4, 28, 3):
        h = 10 + (gx * 7) % 9
        L(d, [(gx, 30), (gx - 2, 30 - h)], "gr1", width=2)
        L(d, [(gx + 1, 30), (gx + 3, 32 - h)], "gr2", width=2)
    E(d, [4, 27, 28, 31], "gr0")
    outline(img)
    img, d = make("ammo_box")
    R(d, [4, 13, 28, 28], "gr0")
    R(d, [4, 13, 28, 17], "gr1")
    R(d, [4, 13, 8, 28], "gr1")
    R(d, [13, 10, 19, 14], "ink2")
    R(d, [14, 11, 18, 12], "st1")
    for i in range(3):
        R(d, [9 + i * 6, 20, 11 + i * 6, 25], "ye1")
        R(d, [9 + i * 6, 20, 11 + i * 6, 21], "or2")
    outline(img)
    img, d = make("puddle")
    E(d, [3, 10, 29, 24], "cy0")
    E(d, [7, 12, 25, 21], "cy1")
    E(d, [11, 13, 20, 17], "cy2")
    R(d, [12, 14, 16, 14], "cy3")
    R(d, [20, 18, 23, 18], "cy3")

    sheet = canvas(32 * 8, 32 * 3)
    for i, name in enumerate(TILE_NAMES):
        sheet.alpha_composite(tiles[name], ((i % 8) * 32, (i // 8) * 32))
    sheet.save(TILES / "tiles_m01.png")
    return sheet


# ------------------------------------------------------------------ FX
# FX indices: 0-3 muzzle, 4-6 hit spark, 7 bullet, 8 shadow,
# 9 diamond, 10 shell, 11 glow, 12 blood splat, 13 smoke, 14 sparkle,
# 15 heart.
def build_fx():
    sheet = canvas(32 * 16, 32)
    for i, r in enumerate([6, 11, 8, 4]):                   # muzzle flash
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        cx, cy = 13, 16
        P(d, [(cx - r, cy), (cx, cy - r // 2 - 2), (cx + r + 7, cy),
              (cx, cy + r // 2 + 2)], "or1")
        P(d, [(cx - r // 2, cy), (cx, cy - r // 3), (cx + r + 3, cy),
              (cx, cy + r // 3)], "or2")
        P(d, [(cx - 3, cy), (cx, cy - 3), (cx + r, cy), (cx, cy + 3)], "ye1")
        E(d, [cx - 3, cy - 3, cx + 3, cy + 3], "ye2")
        sheet.alpha_composite(img, (i * 32, 0))
    for i, r in enumerate([5, 9, 7]):                       # hit sparks
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (-1, -1), (1, -1), (-1, 1)]:
            L(d, [16, 16, 16 + dx * r, 16 + dy * r], "rd2", width=2)
            R(d, [16 + dx * r - 1, 16 + dy * r - 1,
                  16 + dx * r, 16 + dy * r], "ye1")
        E(d, [13, 13, 19, 19], "ye2")
        sheet.alpha_composite(img, ((4 + i) * 32, 0))
    bullet = canvas(32, 32)                                 # tracer bullet
    d = ImageDraw.Draw(bullet)
    P(d, [(2, 15), (18, 14), (18, 18), (2, 17)], "or1")
    P(d, [(8, 15), (22, 14), (26, 16), (22, 18), (8, 17)], "ye1")
    P(d, [(16, 15), (24, 15), (27, 16), (24, 17), (16, 17)], "ye2")
    R(d, [24, 15, 27, 16], "white")
    sheet.alpha_composite(bullet, (7 * 32, 0))
    shadow = canvas(32, 32)
    d = ImageDraw.Draw(shadow)
    d.ellipse([2, 8, 30, 24], fill=PALETTE["ink0"] + (115,))
    sheet.alpha_composite(shadow, (8 * 32, 0))
    diamond = canvas(32, 32)
    d = ImageDraw.Draw(diamond)
    P(d, [(16, 3), (25, 12), (16, 29), (7, 12)], "cy2")
    P(d, [(16, 3), (20, 12), (16, 29), (12, 12)], "cy3")
    P(d, [(7, 12), (25, 12), (20, 12), (16, 29)], "cy1")
    L(d, [(7, 12), (25, 12)], "white")
    R(d, [13, 7, 14, 8], "white")
    sheet.alpha_composite(outline(diamond), (9 * 32, 0))
    shell = canvas(32, 32)
    d = ImageDraw.Draw(shell)
    R(d, [13, 13, 19, 18], "ye1")
    R(d, [13, 13, 19, 14], "or2")
    R(d, [18, 13, 20, 18], "br2")
    sheet.alpha_composite(outline(shell), (10 * 32, 0))
    glow = canvas(32, 32)
    d = ImageDraw.Draw(glow)
    d.ellipse([4, 4, 28, 28], fill=PALETTE["ye1"] + (115,))
    d.ellipse([10, 10, 22, 22], fill=PALETTE["ye2"] + (115,))
    sheet.alpha_composite(glow, (11 * 32, 0))
    splat = canvas(32, 32)
    d = ImageDraw.Draw(splat)
    E(d, [8, 11, 24, 22], "rd0")
    E(d, [12, 13, 21, 20], "rd1")
    for x, y in [(5, 9), (25, 8), (27, 20), (6, 23), (16, 5)]:
        E(d, [x, y, x + 3, y + 3], "rd1")
    sheet.alpha_composite(splat, (12 * 32, 0))
    smoke = canvas(32, 32)
    d = ImageDraw.Draw(smoke)
    for box in [(8, 12, 20, 24), (14, 8, 26, 20), (5, 16, 15, 25)]:
        d.ellipse(box, fill=PALETTE["ink4"] + (115,))
    sheet.alpha_composite(smoke, (13 * 32, 0))
    sparkle = canvas(32, 32)
    d = ImageDraw.Draw(sparkle)
    P(d, [(16, 4), (18, 14), (28, 16), (18, 18), (16, 28), (14, 18),
          (4, 16), (14, 14)], "ye1")
    E(d, [14, 14, 18, 18], "ye2")
    sheet.alpha_composite(sparkle, (14 * 32, 0))
    heart = canvas(32, 32)
    d = ImageDraw.Draw(heart)
    E(d, [7, 8, 17, 18], "rd2")
    E(d, [15, 8, 25, 18], "rd2")
    P(d, [(7, 14), (25, 14), (16, 27)], "rd2")
    E(d, [10, 10, 14, 14], "rd3")
    sheet.alpha_composite(outline(heart), (15 * 32, 0))
    sheet.save(SPRITES / "fx.png")
    return sheet


def contact_sheet(hero, zombie, gun, tiles, fx):
    W, H = 1280, 1020
    img = Image.new("RGBA", (W, H), C("ink1"))
    d = ImageDraw.Draw(img)
    font_path = ROOT / "game" / "assets" / "fonts" / "VT323-Regular.ttf"
    title = ImageFont.truetype(str(font_path), 40)
    label = ImageFont.truetype(str(font_path), 25)
    d.text((24, 12), "PIXEL BASTION - M1 ASSETS (art overhaul)",
           font=title, fill=C("ye1"))
    d.text((24, 58), "Hero Xa Thu 48px: idle x4, walk x8, death x6 "
           "(down / up / side)", font=label, fill=C("white"))
    img.alpha_composite(hero.resize((432 * 2, 288), Image.NEAREST), (24, 88))
    d.text((24, 384), "Zombie z01 Le Let 48px: walk x8, attack x4, death x6",
           font=label, fill=C("white"))
    img.alpha_composite(zombie.resize((432 * 2, 288), Image.NEAREST), (24, 414))
    d.text((24, 712), "Pistol g101 x32 angles (48px frames)",
           font=label, fill=C("white"))
    img.alpha_composite(gun.resize((384, 192), Image.NEAREST), (24, 742))
    d.text((448, 712), "Tiles + props m01", font=label, fill=C("white"))
    img.alpha_composite(tiles.resize((384, 144), Image.NEAREST), (448, 742))
    d.text((872, 58), "FX", font=label, fill=C("white"))
    img.alpha_composite(fx.resize((384, 24), Image.NEAREST), (872, 88))
    d.text((872, 124), "Bastion-40 palette", font=label, fill=C("white"))
    for i, name in enumerate(PALETTE):
        x = 872 + (i % 8) * 48
        y = 156 + (i // 8) * 48
        d.rectangle([x, y, x + 42, y + 42], fill=C(name), outline=C("ink0"))
    d.text((872, 410), "Art generated by code,", font=label, fill=C("ink5"))
    d.text((872, 438), "no AI images.", font=label, fill=C("ink5"))
    d.text((872, 742), "Tiles/props/FX at x1.5,", font=label, fill=C("ink5"))
    d.text((872, 770), "characters at x2 wide.", font=label, fill=C("ink5"))
    SCREENS.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(SCREENS / "m1-assets.png")
    return img


def main():
    SPRITES.mkdir(parents=True, exist_ok=True)
    TILES.mkdir(parents=True, exist_ok=True)
    hero = _sheet(hero_frame, SPRITES / "hero_c03.png", HERO_LAYOUT)
    zombie = _sheet(zombie_frame, SPRITES / "zombie_z01.png", ZOMBIE_LAYOUT)
    gun = build_gun()
    tiles = build_tiles()
    fx = build_fx()
    contact_sheet(hero, zombie, gun, tiles, fx)
    print("build_m1_assets: hero/zombie 48px anim sheets, gun x32, "
          "tiles+props, fx, contact sheet")


if __name__ == "__main__":
    main()
