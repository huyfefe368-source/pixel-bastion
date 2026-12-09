"""Generate M1 pixel art by code — art direction v2.

Style (user reference: Pixel Zombie Arena, original art in that
style, nothing copied): chibi anime hero with huge teal hair and big
eyes, cute pale-green chibi zombie, BRIGHT clean rooftop floor,
saturated flat colors, bold dark outline, big effects. 64px frames.
No AI images. Outputs PNG sheets + gun anchors + asset contact sheet.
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
CHAR = 64
FEET = 60
INK = "bz_ink"


def C(name, alpha=255):
    return PALETTE[name] + (alpha,)


def canvas(w=CHAR, h=CHAR):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def outline(img, passes=2):
    """Bold outline: dilate silhouette `passes` px in ink color."""
    for _ in range(passes):
        src = img.copy().load()
        px = img.load()
        for y in range(img.height):
            for x in range(img.width):
                if src[x, y][3] != 0:
                    continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < img.width and 0 <= ny < img.height \
                            and src[nx, ny][3] != 0:
                        px[x, y] = C(INK)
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


WALK_BOB = [0, -2, -3, -2, 0, -2, -3, -2]
WALK_SWING = [0, 4, 6, 3, 0, -4, -6, -3]
WALK_LIFT = [0, 3, 4, 1, 0, 3, 4, 1]


# ---------------------------------------------------------------- hero
def _hero_legs(d, direction, pose, frame):
    swing = WALK_SWING[frame % 8] if pose == "walk" else 0
    lift = WALK_LIFT[frame % 8] if pose == "walk" else 0
    lift2 = WALK_LIFT[(frame + 4) % 8] if pose == "walk" else 0
    if direction == "side":
        for dx, lf, pants in ((-swing, lift2, "bz_navy2"),
                              (swing, lift, "bz_navy")):
            hipx, footx = 30 + dx // 2, 29 + dx
            P(d, [(hipx, 46), (hipx + 8, 46), (footx + 7, FEET - 5 - lf),
                  (footx, FEET - 5 - lf)], pants)
            R(d, [footx - 1, FEET - 6 - lf, footx + 10, FEET - 2 - lf],
              "bz_orange")
            R(d, [footx - 1, FEET - 3 - lf, footx + 10, FEET - 1 - lf],
              "white")
    else:
        for side, lf in ((-1, lift), (1, lift2)):
            x = 32 + side * 7
            R(d, [x - 5, 46, x + 4, FEET - 6 - lf],
              "bz_navy2" if side < 0 else "bz_navy")
            R(d, [x - 6, FEET - 7 - lf, x + 5, FEET - 3 - lf], "bz_orange")
            R(d, [x - 6, FEET - 4 - lf, x + 5, FEET - 1 - lf], "white")
            R(d, [x - 6, FEET - 7 - lf, x - 2, FEET - 6 - lf], "bz_yellow")


def _hero_body(d, direction, y, pose, frame):
    swing = WALK_SWING[frame % 8] if pose == "walk" else 0
    if direction == "side":
        P(d, [(24, 34 + y), (40, 33 + y), (42, 50 + y), (25, 51 + y)],
          "bz_navy")
        P(d, [(24, 34 + y), (31, 33 + y), (31, 51 + y), (25, 51 + y)],
          "bz_blue")
        R(d, [20, 35 + y, 26, 48 + y], "bz_orange")          # backpack
        R(d, [21, 37 + y, 25, 41 + y], "bz_yellow")
        R(d, [25, 47 + y, 42, 51 + y], "bz_navy2")
        # Rear arm swings, front arm reaches to gun grip.
        P(d, [(27, 36 + y), (33, 36 + y), (29 - swing // 2, 48 + y),
              (23 - swing // 2, 47 + y)], "bz_navy2")
        E(d, [22 - swing // 2, 45 + y, 29 - swing // 2, 52 + y], "bz_skin")
        P(d, [(36, 35 + y), (42, 36 + y), (50, 43 + y), (44, 47 + y)],
          "bz_navy")
        E(d, [46, 41 + y, 54, 49 + y], "bz_skin")
        return
    # Tiny chibi torso.
    R(d, [22, 36 + y, 42, 51 + y], "bz_navy")
    R(d, [22, 36 + y, 28, 51 + y], "bz_blue")
    R(d, [38, 36 + y, 42, 51 + y], "bz_navy2")
    R(d, [22, 47 + y, 42, 51 + y], "bz_navy2")
    R(d, [29, 47 + y, 35, 51 + y], "bz_yellow")
    if direction == "down":
        P(d, [(27, 36 + y), (37, 36 + y), (32, 44 + y)], "bz_orange")
        R(d, [30, 40 + y, 34, 46 + y], "white")             # shirt V
        R(d, [24, 42 + y, 28, 46 + y], "bz_yellow")         # pocket
    else:
        R(d, [25, 37 + y, 39, 49 + y], "bz_orange")         # backpack
        R(d, [25, 37 + y, 39, 41 + y], "bz_yellow")
        R(d, [29, 42 + y, 35, 47 + y], "bz_navy")
    for side, sw in ((-1, swing), (1, -swing)):
        x = 32 + side * 12
        hy = 47 + y + (sw // 2 if pose == "walk" else 0)
        P(d, [(x - 4, 36 + y), (x + 4, 36 + y), (x + 4, 45 + y),
              (x - 4, 45 + y)], "bz_navy" if side < 0 else "bz_navy2")
        E(d, [x - 4, hy - 4, x + 4, hy + 4], "bz_skin")


def _big_eye(d, x, y, iris="bz_teal2", blink=False):
    if blink:
        L(d, [(x, y + 5), (x + 7, y + 5)], INK, width=3)
        return
    E(d, [x, y, x + 8, y + 11], "white")
    E(d, [x + 1, y + 2, x + 7, y + 11], iris)
    E(d, [x + 3, y + 4, x + 6, y + 9], INK)
    R(d, [x + 2, y + 2, x + 4, y + 4], "white")
    R(d, [x + 5, y + 8, x + 6, y + 9], "white")
    L(d, [(x - 1, y + 1), (x + 4, y - 2), (x + 9, y + 1)], INK, width=3)


def _hero_head(d, direction, y, blink, sway):
    if direction == "side":
        # Huge hair mass flowing back.
        P(d, [(34, 4 + y), (16, 6 + y), (8, 20 + y), (12, 38 + y),
              (6, 46 + y), (18, 44 + y), (20, 52 + y), (28, 42 + y),
              (30, 22 + y)], "bz_teal")
        P(d, [(30, 6 + y), (18, 9 + y), (13, 24 + y), (17, 40 + y),
              (23, 30 + y), (25, 14 + y)], "bz_teal2")
        L(d, [(20, 10 + y), (15, 26 + y)], "bz_teal3", width=3)
        E(d, [24, 10 + y, 52, 40 + y], "bz_skin")           # face
        P(d, [(24, 16 + y), (30, 4 + y), (48, 5 + y), (54, 14 + y),
              (46, 12 + y), (44, 19 + y), (38, 11 + y), (34, 19 + y),
              (28, 12 + y)], "bz_teal")                     # fringe spikes
        L(d, [(34, 7 + y), (44, 8 + y)], "bz_teal3", width=3)
        _big_eye(d, 40, 22 + y, blink=blink)
        E(d, [44, 32 + y, 51, 36 + y], "bz_blush")
        L(d, [(48, 34 + y), (52, 33 + y)], "bz_skin2", width=2)
        P(d, [(38, 2 + y), (44, -2 + y), (46, 4 + y)], "bz_teal")  # ahoge
        return
    if direction == "up":
        # Hair covers whole head and back, twin tails.
        E(d, [14, 4 + y, 50, 42 + y], "bz_teal")
        P(d, [(14, 20 + y), (8, 44 + y), (16, 50 + y), (20, 34 + y)],
          "bz_teal")
        P(d, [(50, 20 + y), (56, 44 + y), (48, 50 + y), (44, 34 + y)],
          "bz_teal")
        P(d, [(20, 8 + y), (32, 4 + y), (30, 40 + y), (22, 38 + y)],
          "bz_teal3")
        P(d, [(38, 6 + y), (46, 14 + y), (44, 40 + y), (36, 38 + y)],
          "bz_teal2")
        L(d, [(32, 6 + y), (32, 38 + y)], "bz_teal2", width=2)
        for x in (20, 28, 38, 45):
            L(d, [(x, 14 + y), (x - 2, 34 + y)], "bz_teal2", width=2)
        P(d, [(30, 3 + y), (36, -2 + y), (39, 4 + y)], "bz_teal")
        E(d, [26, 8 + y, 33, 14 + y], "bz_yellow")          # hair star base
        return
    # Down: face first, hair around it.
    E(d, [15, 12 + y, 49, 42 + y], "bz_skin")
    # Side locks.
    P(d, [(16, 10 + y), (9, 26 + y), (11, 48 + y), (18, 44 + y),
          (19, 24 + y)], "bz_teal")
    P(d, [(48, 10 + y), (55, 26 + y), (53, 48 + y), (46, 44 + y),
          (45, 24 + y)], "bz_teal")
    L(d, [(14, 18 + y), (14, 40 + y)], "bz_teal3", width=3)
    L(d, [(50, 18 + y), (50, 40 + y)], "bz_teal2", width=3)
    # Fringe with spikes.
    P(d, [(13, 22 + y), (15, 6 + y), (28, 2 + y), (44, 4 + y),
          (52, 14 + y), (51, 24 + y), (44, 15 + y), (42, 25 + y),
          (35, 14 + y), (32, 24 + y), (26, 14 + y), (22, 24 + y),
          (18, 15 + y)], "bz_teal")
    P(d, [(18, 8 + y), (30, 4 + y), (28, 13 + y), (20, 14 + y)], "bz_teal3")
    P(d, [(40, 6 + y), (48, 12 + y), (44, 14 + y), (38, 10 + y)], "bz_teal2")
    P(d, [(30, 3 + y), (36, -2 + y), (39, 4 + y)], "bz_teal")  # ahoge
    # Star hairpin.
    cx, cy = 47 + sway, 12 + y
    P(d, [(cx, cy - 5), (cx + 2, cy - 1), (cx + 6, cy - 1), (cx + 3, cy + 2),
          (cx + 4, cy + 6), (cx, cy + 3), (cx - 4, cy + 6), (cx - 3, cy + 2),
          (cx - 6, cy - 1), (cx - 2, cy - 1)], "bz_yellow")
    _big_eye(d, 21, 25 + y, blink=blink)
    _big_eye(d, 35, 25 + y, blink=blink)
    E(d, [17, 34 + y, 24, 38 + y], "bz_blush")
    E(d, [40, 34 + y, 47, 38 + y], "bz_blush")
    L(d, [(30, 37 + y), (34, 37 + y)], "bz_skin2", width=2)  # mouth
    R(d, [31, 33 + y, 33, 34 + y], "bz_skin2")              # nose dot


def hero_frame(direction, pose, frame):
    if pose == "death":
        return _death_transform(hero_frame(direction, "idle", 0), frame,
                                side=direction == "side")
    img = canvas()
    d = ImageDraw.Draw(img)
    if pose == "walk":
        y = WALK_BOB[frame % 8]
        sway = [0, 1, 1, 0, 0, -1, -1, 0][frame % 8]
    else:
        y = [0, 0, -1, 0][frame % 4]
        sway = 0
    _hero_legs(d, direction, pose, frame)
    _hero_body(d, direction, y, pose, frame)
    _hero_head(d, direction, y, blink=(pose == "idle" and frame == 3),
               sway=sway)
    return outline(img)


# -------------------------------------------------------------- zombie
Z_SWAY = [-2, -1, 1, 2, 1, -1, -2, -1]
Z_BOB = [0, 2, 2, 0, 0, 2, 2, 0]


def _zombie_legs(d, direction, frame, attack):
    swing = 0 if attack else WALK_SWING[frame % 8] // 2
    lift = WALK_LIFT[frame % 8] if not attack else 0
    lift2 = WALK_LIFT[(frame + 4) % 8] if not attack else 0
    if direction == "side":
        for dx, lf, pants in ((-swing, lift2, "bz_navy2"),
                              (swing, lift, "bz_shirt2")):
            hipx, footx = 30 + dx // 2, 28 + dx
            P(d, [(hipx, 46), (hipx + 7, 46), (footx + 6, FEET - 4 - lf),
                  (footx, FEET - 4 - lf)], pants)
            R(d, [footx, FEET - 5 - lf, footx + 10, FEET - 1 - lf],
              "bz_zskin2")
    else:
        for side, lf in ((-1, lift), (1, lift2)):
            x = 32 + side * 6
            R(d, [x - 4, 46, x + 4, FEET - 5 - lf],
              "bz_navy2" if side < 0 else "bz_shirt2")
            R(d, [x - 5, FEET - 6 - lf, x + 5, FEET - 1 - lf], "bz_zskin2")
            R(d, [x - 5, FEET - 3 - lf, x + 5, FEET - 2 - lf], "bz_zskin3")


def _zombie_body(d, direction, y, sway, frame, attack):
    reach = [0, 4, 8, 3][frame % 4] if attack else 0
    if direction == "side":
        P(d, [(25 + sway, 34 + y), (41 + sway, 33 + y), (42 + sway, 50 + y),
              (26 + sway, 51 + y)], "bz_shirt")
        P(d, [(25 + sway, 34 + y), (32 + sway, 33 + y), (32 + sway, 51 + y),
              (26 + sway, 51 + y)], "bz_shirt2")
        P(d, [(34 + sway, 42 + y), (40 + sway, 42 + y), (37 + sway, 48 + y)],
          "bz_zskin2")                                      # tear
        # Both arms reach forward.
        for dy, col in ((4, "bz_zskin3"), (0, "bz_zskin2")):
            P(d, [(38, 36 + y + dy), (44, 37 + y + dy),
                  (54 + reach, 42 + y + dy), (52 + reach, 47 + y + dy),
                  (42, 43 + y + dy)], col)
            E(d, [51 + reach, 40 + y + dy, 59 + reach, 48 + y + dy],
              "bz_zskin")
        return
    x0 = 23 + sway
    R(d, [x0, 36 + y, x0 + 18, 51 + y], "bz_shirt")
    R(d, [x0, 36 + y, x0 + 6, 51 + y], "bz_shirt2")
    for i in range(4):                                      # torn hem
        P(d, [(x0 + i * 5, 50 + y), (x0 + i * 5 + 5, 50 + y),
              (x0 + i * 5 + 2, 54 + y - (i % 2) * 2)], "bz_shirt")
    if direction == "down":
        P(d, [(x0 + 6, 40 + y), (x0 + 12, 40 + y), (x0 + 9, 47 + y)],
          "bz_zskin2")
        R(d, [x0 + 12, 37 + y, x0 + 16, 41 + y], "bz_red")  # wound patch
    # Arms hang/reach forward (down) or back (up).
    for side in (-1, 1):
        x = 32 + side * 12 + sway
        hy = 50 + y + (reach // 2 if direction == "down" else 0)
        P(d, [(x - 4, 37 + y), (x + 4, 37 + y), (x + 4, 46 + y),
              (x - 4, 46 + y)], "bz_shirt2")
        P(d, [(x - 4, 43 + y), (x + 4, 43 + y), (x + 4, hy),
              (x - 4, hy)], "bz_zskin2" if side < 0 else "bz_zskin3")
        E(d, [x - 5, hy - 3, x + 5, hy + 5], "bz_zskin")


def _zombie_head(d, direction, y, sway, attack, frame):
    lunge = [0, 2, 4, 1][frame % 4] if attack else 0
    if direction == "side":
        hx = 22 + sway + lunge
        E(d, [hx, 6 + y, hx + 34, 40 + y], "bz_zskin")
        E(d, [hx + 4, 9 + y, hx + 18, 20 + y], "bz_zskin2")
        E(d, [hx + 24, 28 + y, hx + 34, 39 + y], "bz_zskin2")
        E(d, [hx + 8, 8 + y, hx + 16, 13 + y], "white")     # bald shine
        # Red eye + brow.
        E(d, [hx + 23, 20 + y, hx + 30, 28 + y], "white")
        E(d, [hx + 25, 22 + y, hx + 29, 27 + y], "bz_red")
        R(d, [hx + 26, 23 + y, hx + 27, 24 + y], "white")
        L(d, [(hx + 21, 18 + y), (hx + 30, 20 + y)], "bz_zskin3", width=3)
        E(d, [hx + 26, 31 + y, hx + 34, 37 + y], "rd0")     # mouth
        R(d, [hx + 28, 31 + y, hx + 30, 34 + y], "white")
        E(d, [hx + 2, 20 + y, hx + 8, 27 + y], "bz_zskin2")  # ear
        return
    hx = 15 + sway
    E(d, [hx, 5 + y, hx + 34, 41 + y], "bz_zskin")
    E(d, [hx + 3, 8 + y, hx + 16, 19 + y], "bz_zskin2")
    E(d, [hx + 24, 27 + y, hx + 34, 40 + y], "bz_zskin2")
    E(d, [hx + 7, 7 + y, hx + 16, 12 + y], "white")
    E(d, [hx - 2, 20 + y, hx + 4, 28 + y], "bz_zskin2")     # ears
    E(d, [hx + 30, 20 + y, hx + 36, 28 + y], "bz_zskin2")
    if direction == "up":
        E(d, [hx + 10, 14 + y, hx + 24, 28 + y], "bz_zskin2")
        R(d, [hx + 14, 18 + y, hx + 20, 23 + y], "bz_zskin3")
        return
    for ex in (hx + 7, hx + 20):
        E(d, [ex, 19 + y, ex + 8, 28 + y], "white")
        E(d, [ex + 2, 21 + y, ex + 6, 27 + y], "bz_red")
        R(d, [ex + 3, 22 + y, ex + 4, 23 + y], "white")
        L(d, [(ex - 1, 17 + y), (ex + 8, 19 + y)], "bz_zskin3", width=3)
    E(d, [hx + 13, 31 + y, hx + 22, 38 + y], "rd0")         # open mouth
    R(d, [hx + 15, 31 + y, hx + 17, 34 + y], "white")
    R(d, [hx + 19, 31 + y, hx + 20, 33 + y], "white")
    E(d, [hx + 4, 29 + y, hx + 9, 33 + y], "bz_zskin3")     # cheek patch


def zombie_frame(direction, pose, frame):
    if pose == "death":
        return _death_transform(zombie_frame(direction, "walk", 0), frame,
                                side=direction == "side", blood=True)
    img = canvas()
    d = ImageDraw.Draw(img)
    attack = pose == "attack"
    y = Z_BOB[frame % 8]
    sway = Z_SWAY[frame % 8]
    _zombie_legs(d, direction, frame, attack)
    _zombie_body(d, direction, y, sway, frame, attack)
    _zombie_head(d, direction, y, sway, attack, frame)
    return outline(img)


def _death_transform(base, frame, side=False, blood=False):
    img = canvas()
    d = ImageDraw.Draw(img)
    if blood and frame >= 1:
        w = 8 + frame * 6
        E(d, [32 - w, 52, 32 + w, 62], "rd1")
        E(d, [32 - w // 2, 55, 32 + w // 2, 60], "bz_red")
    if side:
        angle = [0, -18, -42, -68, -86, -90][frame]
        img.alpha_composite(base.rotate(angle, resample=Image.NEAREST,
                                        center=(32, FEET)), (0, 0))
    else:
        squash = [1.0, 0.86, 0.68, 0.5, 0.38, 0.34][frame]
        spread = [1.0, 1.04, 1.1, 1.16, 1.22, 1.26][frame]
        w, h = int(CHAR * spread), max(5, int(CHAR * squash))
        img.alpha_composite(base.resize((w, h), Image.NEAREST),
                            ((CHAR - w) // 2, CHAR - 2 - h))
    return img


def _sheet(frame_fn, path, layout):
    """54 frames (3 dirs x 18) packed 8 cols -> 512x448 (validate cap)."""
    sheet = canvas(CHAR * 8, CHAR * 7)
    for dir_row, direction in enumerate(["down", "up", "side"]):
        for i, (pose, frame) in enumerate(layout):
            idx = dir_row * 18 + i
            sheet.alpha_composite(frame_fn(direction, pose, frame),
                                  ((idx % 8) * CHAR, (idx // 8) * CHAR))
    sheet.save(path)
    return sheet


HERO_LAYOUT = ([("idle", i) for i in range(4)]
               + [("walk", i) for i in range(8)]
               + [("death", i) for i in range(6)])
ZOMBIE_LAYOUT = ([("walk", i) for i in range(8)]
                 + [("attack", i) for i in range(4)]
                 + [("death", i) for i in range(6)])


# ----------------------------------------------------------------- gun
GRIP = (28, 38)
MUZZLE = (59, 30)


def gun_base():
    """Chunky toy-like pistol g101 pointing right, 64px frame."""
    img = canvas()
    d = ImageDraw.Draw(img)
    P(d, [(14, 24), (56, 24), (60, 28), (60, 34), (14, 34)], "bz_shirt2")
    R(d, [14, 24, 56, 28], "bz_wall3")
    R(d, [14, 32, 60, 34], "bz_navy2")
    R(d, [34, 26, 44, 31], "bz_navy2")                      # port
    R(d, [36, 27, 42, 29], "bz_yellow")                     # brass
    R(d, [52, 22, 56, 25], "bz_red")                        # front sight
    R(d, [15, 21, 21, 24], "bz_shirt2")
    R(d, [24, 28, 32, 31], "bz_orange")                     # accent
    R(d, [14, 34, 50, 38], "bz_navy")
    P(d, [(30, 38), (42, 38), (40, 45), (31, 45)], "bz_navy2")
    P(d, [(33, 39), (39, 39), (38, 44), (33, 44)], "bz_floor3")
    P(d, [(16, 37), (28, 37), (24, 58), (12, 58)], "bz_orange")
    P(d, [(16, 37), (21, 37), (17, 58), (12, 58)], "bz_yellow")
    P(d, [(25, 37), (28, 37), (24, 58), (21, 58)], "or1")
    R(d, [11, 57, 25, 61], "bz_navy2")
    return outline(img)


def rotsprite(src, angle_deg, grip=GRIP, size=CHAR):
    big = src.resize((size * 8, size * 8), Image.NEAREST)
    rotated = big.rotate(-angle_deg, resample=Image.NEAREST,
                         center=(grip[0] * 8 + 4, grip[1] * 8 + 4))
    out = canvas(size, size)
    rp, op = rotated.load(), out.load()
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
    dx, dy = pt[0] - grip[0], pt[1] - grip[1]
    if flipped:
        dy = -dy
    a = math.radians(angle_deg)
    return [round(grip[0] + dx * math.cos(a) - dy * math.sin(a)),
            round(grip[1] + dx * math.sin(a) + dy * math.cos(a))]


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
        anchors.append({"frame": idx, "grip": list(GRIP),
                        "muzzle": rotate_point(MUZZLE, angle,
                                               flipped=flipped),
                        "behind_body": 20 <= idx <= 28,
                        "flipped": flipped})
    sheet.save(SPRITES / "gun_g101.png")
    data = {"content_version": "m1", "schema_version": 1,
            "guns": {"g101": {"frame_size": CHAR, "cols": 8,
                              "frames": anchors}}}
    (DATA / "gun_anchors.json").write_text(
        json.dumps(data, indent=1, sort_keys=True) + "\n")
    return sheet


# --------------------------------------------------------------- tiles
TILE_NAMES = ["floor_a", "floor_b", "floor_crack", "floor_stain",
              "floor_grass", "floor_debris", "floor_plate", "floor_worn",
              "wall_top", "wall_front", "gate", "wall_top_crack",
              "wall_front_dmg", "floor_dark", "floor_hazard", "drain",
              "crate", "barrel", "sandbags", "lamp", "rubble",
              "grass_big", "ammo_box", "puddle"]


def _floor(d, base="bz_floor"):
    R(d, [0, 0, 31, 31], base)
    R(d, [0, 0, 31, 0], "bz_grid")
    R(d, [0, 0, 0, 31], "bz_grid")
    R(d, [1, 1, 30, 1], "bz_floor3")


def build_tiles():
    rng = random.Random(20261209)
    tiles = {}

    def make(name):
        img = canvas(32, 32)
        tiles[name] = img
        return img, ImageDraw.Draw(img)

    _, d = make("floor_a")
    _floor(d)
    _, d = make("floor_b")
    _floor(d, "bz_floor2")
    _, d = make("floor_crack")
    _floor(d)
    L(d, [(6, 8), (13, 13), (19, 12), (25, 19)], "bz_grid", width=2)
    _, d = make("floor_stain")
    _floor(d)
    E(d, [9, 11, 23, 20], "bz_floor2")
    _, d = make("floor_grass")
    _floor(d)
    for gx, gy in [(6, 20), (20, 8), (25, 22)]:
        for i in range(4):
            L(d, [(gx + i * 2, gy + 6), (gx + i * 2 - 1, gy)], "bz_zskin3",
              width=2)
    _, d = make("floor_debris")
    _floor(d, "bz_floor2")
    for x, y in [(7, 9), (20, 18), (12, 24)]:
        P(d, [(x, y + 4), (x + 3, y), (x + 7, y + 4)], "bz_grid")
    _, d = make("floor_plate")
    R(d, [0, 0, 31, 31], "bz_wall")
    R(d, [2, 2, 29, 29], "bz_wall3")
    for x, y in [(4, 4), (26, 4), (4, 26), (26, 26)]:
        E(d, [x, y, x + 3, y + 3], "bz_wall2")
    _, d = make("floor_worn")
    _floor(d, "bz_floor3")
    E(d, [5, 14, 18, 25], "bz_floor")

    def wall_top(name, cracked):
        _, d = make(name)
        R(d, [0, 0, 31, 31], "bz_wall")
        R(d, [0, 0, 31, 5], "bz_wall3")
        R(d, [0, 26, 31, 31], "bz_wall2")
        R(d, [4, 7, 27, 24], "bz_wall2")
        R(d, [4, 7, 27, 10], "bz_wall3")
        if cracked:
            L(d, [(9, 5), (15, 14), (12, 24)], "bz_navy2", width=2)
    wall_top("wall_top", False)
    wall_top("wall_top_crack", True)

    def wall_front(name, damaged):
        _, d = make(name)
        R(d, [0, 0, 31, 31], "bz_wall2")
        R(d, [0, 0, 31, 6], "bz_wall3")
        R(d, [0, 6, 31, 8], "bz_navy2")
        for row in range(2):
            y = 12 + row * 10
            R(d, [0, y + 7, 31, y + 8], "bz_navy2")
            for x in range((row % 2) * 8, 32, 16):
                R(d, [x + 15, y, x + 15, y + 7], "bz_navy2")
        if damaged:
            L(d, [(21, 8), (16, 18), (19, 28)], "bz_navy2", width=2)
    wall_front("wall_front", False)
    wall_front("wall_front_dmg", True)

    _, d = make("gate")
    _floor(d, "bz_floor2")
    R(d, [1, 1, 30, 5], "bz_yellow")
    R(d, [1, 26, 30, 30], "bz_yellow")
    for i in range(3):
        y = 8 + i * 6
        P(d, [(7, y), (16, y + 5), (25, y), (25, y + 3), (16, y + 8),
              (7, y + 3)], "bz_red")
    _, d = make("floor_dark")
    _floor(d, "bz_floor2")
    _, d = make("floor_hazard")
    for i in range(-2, 6):
        P(d, [(i * 8, 31), (i * 8 + 8, 0), (i * 8 + 12, 0), (i * 8 + 4, 31)],
          "bz_yellow" if i % 2 == 0 else "bz_ink")
    _, d = make("drain")
    _floor(d)
    R(d, [5, 8, 27, 24], "bz_wall2")
    for i in range(5):
        R(d, [7 + i * 4, 10, 9 + i * 4, 22], "bz_wall3")

    img, d = make("crate")
    R(d, [4, 7, 28, 29], "br2")
    R(d, [4, 7, 28, 12], "br3")
    L(d, [(5, 8), (27, 28)], "br1", width=3)
    L(d, [(27, 8), (5, 28)], "br1", width=3)
    R(d, [13, 15, 19, 21], "bz_yellow")
    outline(img)
    img, d = make("barrel")
    E(d, [8, 3, 24, 10], "bz_blue")
    R(d, [8, 7, 24, 27], "cy1")
    R(d, [8, 7, 13, 27], "bz_blue")
    for y in (12, 20):
        R(d, [8, y, 24, y + 3], "bz_wall3")
    E(d, [8, 25, 24, 30], "cy1")
    R(d, [14, 14, 18, 18], "bz_yellow")
    outline(img)
    img, d = make("sandbags")
    for row, (y, n, off) in enumerate([(21, 3, 1), (15, 3, 4), (9, 2, 8)]):
        for i in range(n):
            x = off + i * 10
            E(d, [x, y, x + 12, y + 9], "br3" if (i + row) % 2 else "br2")
            E(d, [x + 2, y + 1, x + 7, y + 4], "bz_skin")
    outline(img)
    img, d = make("lamp")
    R(d, [14, 12, 18, 30], "bz_navy2")
    R(d, [10, 29, 22, 31], "bz_navy2")
    E(d, [8, 1, 24, 14], "bz_yellow")
    E(d, [12, 4, 20, 11], "ye2")
    outline(img)
    img, d = make("rubble")
    for x, y, w, h in [(3, 19, 11, 8), (13, 14, 13, 12), (22, 20, 9, 7)]:
        P(d, [(x, y + h), (x + 3, y), (x + w - 2, y + 1), (x + w, y + h)],
          "bz_wall")
        R(d, [x + 3, y + 1, x + 6, y + 3], "bz_wall3")
    outline(img)
    img, d = make("grass_big")
    for gx in range(4, 28, 3):
        h = 12 + (gx * 7) % 10
        L(d, [(gx, 30), (gx - 2, 30 - h)], "bz_zskin3", width=3)
        L(d, [(gx + 1, 30), (gx + 4, 32 - h)], "bz_green", width=3)
    outline(img)
    img, d = make("ammo_box")
    R(d, [4, 12, 28, 28], "gr1")
    R(d, [4, 12, 28, 17], "bz_green")
    R(d, [13, 9, 19, 13], "bz_navy2")
    for i in range(3):
        R(d, [9 + i * 6, 20, 11 + i * 6, 25], "bz_yellow")
    outline(img)
    img, d = make("puddle")
    E(d, [3, 10, 29, 24], "bz_blue")
    E(d, [8, 12, 24, 20], "cy2")
    R(d, [11, 14, 16, 15], "white")

    sheet = canvas(32 * 8, 32 * 3)
    for i, name in enumerate(TILE_NAMES):
        sheet.alpha_composite(tiles[name], ((i % 8) * 32, (i // 8) * 32))
    sheet.save(TILES / "tiles_m01.png")
    return sheet


# ------------------------------------------------------------------ FX
def build_fx():
    sheet = canvas(32 * 16, 32)
    for i, r in enumerate([8, 14, 11, 6]):                  # muzzle star
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        cx, cy = 11, 16
        for dx, dy, ln in [(1, 0, r + 9), (1, -1, r), (0, -1, r - 2),
                           (-1, -1, r - 4), (-1, 0, r - 3), (-1, 1, r - 4),
                           (0, 1, r - 2), (1, 1, r)]:
            L(d, [(cx, cy), (cx + dx * ln, cy + dy * ln * 2 // 3)],
              "bz_orange", width=5)
        E(d, [cx - 5, cy - 5, cx + 6, cy + 5], "bz_yellow")
        E(d, [cx - 2, cy - 2, cx + 3, cy + 2], "white")
        sheet.alpha_composite(img, (i * 32, 0))
    for i, r in enumerate([7, 12, 9]):                      # hit burst
        img = canvas(32, 32)
        d = ImageDraw.Draw(img)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (-1, -1), (1, -1), (-1, 1)]:
            L(d, [16, 16, 16 + dx * r, 16 + dy * r], "bz_red", width=4)
            R(d, [16 + dx * r - 1, 16 + dy * r - 1,
                  16 + dx * r + 1, 16 + dy * r + 1], "bz_yellow")
        E(d, [12, 12, 20, 20], "bz_yellow")
        sheet.alpha_composite(img, ((4 + i) * 32, 0))
    bullet = canvas(32, 32)
    d = ImageDraw.Draw(bullet)
    P(d, [(0, 14), (20, 13), (20, 19), (0, 18)], "bz_orange")
    P(d, [(10, 14), (26, 14), (30, 16), (26, 18), (10, 18)], "bz_yellow")
    R(d, [25, 15, 29, 16], "white")
    sheet.alpha_composite(bullet, (7 * 32, 0))
    shadow = canvas(32, 32)
    ImageDraw.Draw(shadow).ellipse([2, 8, 30, 24],
                                   fill=PALETTE[INK] + (115,))
    sheet.alpha_composite(shadow, (8 * 32, 0))
    diamond = canvas(32, 32)
    d = ImageDraw.Draw(diamond)
    P(d, [(16, 2), (26, 12), (16, 30), (6, 12)], "bz_blue")
    P(d, [(16, 2), (21, 12), (16, 30), (11, 12)], "cy3")
    L(d, [(6, 12), (26, 12)], "white", width=2)
    sheet.alpha_composite(outline(diamond), (9 * 32, 0))
    shell = canvas(32, 32)
    d = ImageDraw.Draw(shell)
    R(d, [12, 12, 20, 19], "bz_yellow")
    R(d, [18, 12, 21, 19], "bz_orange")
    sheet.alpha_composite(outline(shell), (10 * 32, 0))
    glow = canvas(32, 32)
    d = ImageDraw.Draw(glow)
    d.ellipse([3, 3, 29, 29], fill=PALETTE["bz_yellow"] + (115,))
    d.ellipse([10, 10, 22, 22], fill=PALETTE["ye2"] + (115,))
    sheet.alpha_composite(glow, (11 * 32, 0))
    splat = canvas(32, 32)
    d = ImageDraw.Draw(splat)
    E(d, [7, 10, 25, 23], "rd1")
    E(d, [11, 12, 22, 20], "bz_red")
    for x, y in [(4, 8), (25, 7), (27, 20), (5, 23)]:
        E(d, [x, y, x + 4, y + 4], "bz_red")
    sheet.alpha_composite(splat, (12 * 32, 0))
    smoke = canvas(32, 32)
    d = ImageDraw.Draw(smoke)
    for box in [(7, 11, 21, 25), (14, 7, 27, 20), (4, 15, 15, 25)]:
        d.ellipse(box, fill=PALETTE["bz_wall3"] + (115,))
    sheet.alpha_composite(smoke, (13 * 32, 0))
    sparkle = canvas(32, 32)
    d = ImageDraw.Draw(sparkle)
    P(d, [(16, 2), (19, 13), (30, 16), (19, 19), (16, 30), (13, 19),
          (2, 16), (13, 13)], "bz_yellow")
    E(d, [13, 13, 19, 19], "white")
    sheet.alpha_composite(sparkle, (14 * 32, 0))
    heart = canvas(32, 32)
    d = ImageDraw.Draw(heart)
    E(d, [6, 7, 17, 18], "bz_red")
    E(d, [15, 7, 26, 18], "bz_red")
    P(d, [(6, 14), (26, 14), (16, 28)], "bz_red")
    E(d, [9, 9, 14, 14], "bz_pink")
    sheet.alpha_composite(outline(heart), (15 * 32, 0))
    sheet.save(SPRITES / "fx.png")
    return sheet


def contact_sheet(hero, zombie, gun, tiles, fx):
    W, H = 1280, 1020
    img = Image.new("RGBA", (W, H), C("bz_floor3"))
    d = ImageDraw.Draw(img)
    font_path = ROOT / "game" / "assets" / "fonts" / "VT323-Regular.ttf"
    title = ImageFont.truetype(str(font_path), 42)
    label = ImageFont.truetype(str(font_path), 26)
    d.text((24, 10), "PIXEL BASTION - M1 ASSETS (art v2 chibi)",
           font=title, fill=C("bz_navy2"))
    # Hero: down row frames 0..17 at 64px.
    d.text((24, 58), "Hero Xa Thu 64px chibi: idle x4, walk x8, death x6",
           font=label, fill=C("bz_navy2"))
    for i in range(18):
        fr = hero.crop(((i % 8) * 64, (i // 8) * 64,
                        (i % 8) * 64 + 64, (i // 8) * 64 + 64))
        img.alpha_composite(fr, (24 + i * 68, 88))
    d.text((24, 160), "Hero up / side (walk)", font=label, fill=C("bz_navy2"))
    for i in range(8):
        for row, base in enumerate((18, 36)):
            idx = base + 4 + i
            fr = hero.crop(((idx % 8) * 64, (idx // 8) * 64,
                            (idx % 8) * 64 + 64, (idx // 8) * 64 + 64))
            img.alpha_composite(fr, (24 + i * 68, 190 + row * 68))
    d.text((24, 334), "Zombie z01 64px chibi: walk x8, attack x4, death x6",
           font=label, fill=C("bz_navy2"))
    for i in range(18):
        fr = zombie.crop(((i % 8) * 64, (i // 8) * 64,
                          (i % 8) * 64 + 64, (i // 8) * 64 + 64))
        img.alpha_composite(fr, (24 + i * 68, 364))
    d.text((24, 436), "Zombie up / side (walk)", font=label,
           fill=C("bz_navy2"))
    for i in range(8):
        for row, base in enumerate((18, 36)):
            idx = base + i
            fr = zombie.crop(((idx % 8) * 64, (idx // 8) * 64,
                              (idx % 8) * 64 + 64, (idx // 8) * 64 + 64))
            img.alpha_composite(fr, (24 + i * 68, 466 + row * 68))
    d.text((24, 610), "Pistol g101 x32 angles (64px)", font=label,
           fill=C("bz_navy2"))
    img.alpha_composite(gun, (24, 640))
    d.text((576, 610), "Tiles + props m01 (bright rooftop)", font=label,
           fill=C("bz_navy2"))
    img.alpha_composite(tiles.resize((512, 192), Image.NEAREST), (576, 640))
    d.text((576, 842), "FX", font=label, fill=C("bz_navy2"))
    img.alpha_composite(fx, (576, 872))
    d.text((24, 972), "Art generated by code, no AI images. "
           "Original chibi style.", font=label, fill=C("bz_wall2"))
    SCREENS.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(SCREENS / "m1-assets.png")


def main():
    SPRITES.mkdir(parents=True, exist_ok=True)
    TILES.mkdir(parents=True, exist_ok=True)
    hero = _sheet(hero_frame, SPRITES / "hero_c03.png", HERO_LAYOUT)
    zombie = _sheet(zombie_frame, SPRITES / "zombie_z01.png", ZOMBIE_LAYOUT)
    gun = build_gun()
    tiles = build_tiles()
    fx = build_fx()
    contact_sheet(hero, zombie, gun, tiles, fx)
    print("build_m1_assets v2: chibi hero/zombie 64px, gun x32, "
          "bright tiles+props, fx, contact sheet")


if __name__ == "__main__":
    main()
