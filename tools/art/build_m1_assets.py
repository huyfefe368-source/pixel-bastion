"""Generate M1 pixel art by code (spec 15): hero, zombie z01, pistol
g101 in 32 angles (RotSprite method, spec 5.2), map tiles, FX.
No AI images; every pixel is placed by shapes/ASCII maps in Bastion-40.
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


def C(name):
    return PALETTE[name] + (255,)


def canvas(w=32, h=32):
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


def rect(d, box, color):
    d.rectangle(box, fill=C(color))


def hero_frame(direction, pose, frame):
    """Xạ Thủ: green uniform, cap, chest strap (spec 15.6 c03).
    direction: down/up/side; pose: idle/walk/death."""
    img = canvas()
    d = ImageDraw.Draw(img)
    bob = 1 if pose == "walk" and frame % 2 == 1 else 0
    leg = [0, 2, 0, -2][frame % 4] if pose == "walk" else 0
    if pose == "death":
        # Lying body, sinking over 4 frames.
        sink = frame
        rect(d, [4, 20 + sink // 2, 12, 27], "sk2")          # head
        rect(d, [4, 20 + sink // 2, 12, 22], "gr1")          # cap
        rect(d, [13, 21, 24, 27], "gr1")                     # torso
        rect(d, [13, 21, 24, 23], "gr2")
        rect(d, [25, 22, 30, 25], "gr0")                     # legs
        rect(d, [29, 22, 31, 24], "br0")                     # boots
        if frame >= 2:
            rect(d, [6, 24, 7, 25], "ink0")                  # X eye
            rect(d, [8, 24, 9, 25], "ink0")
        return outline(img)
    y = bob
    # Legs + boots.
    if direction == "side":
        rect(d, [13 + leg, 24, 16 + leg, 29], "gr0")
        rect(d, [17 - leg, 24, 20 - leg, 29], "gr0")
        rect(d, [13 + leg, 29, 17 + leg, 30], "br0")
        rect(d, [17 - leg, 29, 21 - leg, 30], "br0")
    else:
        rect(d, [11, 24, 14, 29 - max(0, leg)], "gr0")
        rect(d, [18, 24, 21, 29 - max(0, -leg)], "gr0")
        rect(d, [10, 29 - max(0, leg), 15, 30 - max(0, leg)], "br0")
        rect(d, [17, 29 - max(0, -leg), 22, 30 - max(0, -leg)], "br0")
    # Torso.
    rect(d, [10, 14 + y, 22, 24 + y], "gr1")
    rect(d, [10, 14 + y, 22, 16 + y], "gr2")
    rect(d, [10, 22 + y, 22, 24 + y], "br1")                 # belt
    rect(d, [15, 22 + y, 17, 24 + y], "ye1")                 # buckle
    if direction == "down":
        for i in range(7):                                   # chest strap
            rect(d, [11 + i, 15 + y + i, 13 + i, 16 + y + i], "br2")
        rect(d, [18, 19 + y, 20, 21 + y], "or2")             # ammo pouch
    if direction == "up":
        rect(d, [12, 15 + y, 20, 22 + y], "gr0")             # backpack
        rect(d, [14, 17 + y, 18, 19 + y], "gr2")
    # Arms (hands empty; gun is a separate sprite, spec 5.3).
    swing = leg if pose == "walk" else 0
    if direction == "side":
        rect(d, [18, 16 + y, 24, 19 + y], "gr1")             # forward arm
        rect(d, [24, 17 + y, 26, 19 + y], "sk2")             # hand at grip
        rect(d, [11, 16 + y + swing // 2, 13, 21 + y], "gr0")
    else:
        rect(d, [7, 15 + y - swing // 2, 9, 21 + y], "gr1")
        rect(d, [23, 15 + y + swing // 2, 25, 21 + y], "gr1")
        rect(d, [7, 21 + y, 9, 23 + y], "sk2")
        rect(d, [23, 21 + y, 25, 23 + y], "sk2")
    # Head + cap.
    rect(d, [11, 4 + y, 21, 14 + y], "sk2")
    rect(d, [11, 4 + y, 21, 6 + y], "sk3")
    if direction == "down":
        rect(d, [10, 2 + y, 22, 6 + y], "gr1")               # cap
        rect(d, [10, 6 + y, 22, 7 + y], "gr0")               # brim shadow
        rect(d, [13, 9 + y, 14, 11 + y], "ink0")             # eyes
        rect(d, [18, 9 + y, 19, 11 + y], "ink0")
        rect(d, [15, 12 + y, 17, 12 + y], "sk0")             # mouth
    elif direction == "up":
        rect(d, [10, 2 + y, 22, 10 + y], "gr1")              # cap back
        rect(d, [10, 2 + y, 22, 4 + y], "gr2")
        rect(d, [11, 10 + y, 21, 14 + y], "br1")             # hair
    else:
        rect(d, [11, 2 + y, 21, 6 + y], "gr1")
        rect(d, [20, 5 + y, 25, 7 + y], "gr0")               # brim right
        rect(d, [18, 9 + y, 19, 11 + y], "ink0")             # eye
        rect(d, [20, 12 + y, 21, 12 + y], "sk0")
    return outline(img)


def zombie_frame(direction, pose, frame):
    """Lê Lết z01: thin, zo1 skin, hunched, arms hanging (spec 15.6)."""
    img = canvas()
    d = ImageDraw.Draw(img)
    if pose == "death":
        sink = frame
        rect(d, [3, 21 + sink // 2, 10, 27], "zo1")
        rect(d, [11, 22, 22, 27], "ink3")
        rect(d, [23, 23, 30, 26], "ink2")
        rect(d, [5, 24, 6, 25], "rd1")
        if frame >= 2:
            rect(d, [14, 24, 18, 25], "zo0")
        return outline(img)
    bob = 1 if frame % 2 == 1 else 0
    leg = [0, 2, 0, -2][frame % 4]
    y = bob
    if direction == "side":
        rect(d, [13 + leg, 24, 15 + leg, 29], "ink2")
        rect(d, [17 - leg, 24, 19 - leg, 29], "ink2")
        rect(d, [12 + leg, 29, 16 + leg, 30], "br0")
        rect(d, [17 - leg, 29, 21 - leg, 30], "br0")
    else:
        rect(d, [12, 24, 14, 29 - max(0, leg)], "ink2")
        rect(d, [18, 24, 20, 29 - max(0, -leg)], "ink2")
        rect(d, [11, 29 - max(0, leg), 15, 30 - max(0, leg)], "br0")
        rect(d, [17, 29 - max(0, -leg), 21, 30 - max(0, -leg)], "br0")
    # Torn shirt torso, hunched.
    rect(d, [11, 14 + y, 21, 24 + y], "ink3")
    rect(d, [11, 14 + y, 21, 16 + y], "ink4")
    rect(d, [13, 19 + y, 16, 22 + y], "zo1")                 # tear -> skin
    rect(d, [18, 17 + y, 20, 19 + y], "rd1")                 # wound
    # Arms: hanging when walking, reaching when attacking.
    reach = 3 if pose == "attack" else 0
    if direction == "side":
        rect(d, [18, 16 + y, 25 + reach, 18 + y], "zo1")
        rect(d, [25 + reach, 16 + y, 27 + reach, 19 + y], "zo2")
        rect(d, [11, 16 + y, 13, 22 + y], "zo0")
    elif direction == "down":
        rect(d, [8, 15 + y, 10, 22 + y + reach], "zo1")
        rect(d, [22, 15 + y, 24, 22 + y + reach], "zo1")
        rect(d, [8, 22 + y + reach, 10, 24 + y + reach], "zo2")
        rect(d, [22, 22 + y + reach, 24, 24 + y + reach], "zo2")
    else:
        rect(d, [8, 15 + y, 10, 21 + y], "zo0")
        rect(d, [22, 15 + y, 24, 21 + y], "zo0")
    # Head.
    rect(d, [12, 5 + y, 20, 14 + y], "zo1")
    rect(d, [12, 5 + y, 20, 7 + y], "zo2")
    rect(d, [12, 4 + y, 15, 6 + y], "zo0")                   # hair tuft
    if direction == "down":
        rect(d, [14, 9 + y, 15, 11 + y], "rd2")              # eyes
        rect(d, [18, 9 + y, 19, 11 + y], "white")
        rect(d, [15, 12 + y, 18, 13 + y], "zo0")             # mouth
        rect(d, [16, 13 + y, 17, 14 + y], "rd1")             # drool/blood
    elif direction == "side":
        rect(d, [18, 9 + y, 19, 11 + y], "rd2")
        rect(d, [19, 12 + y, 21, 13 + y], "zo0")
    else:
        rect(d, [12, 8 + y, 20, 11 + y], "zo0")
    return outline(img)


def build_sheet(frame_fn, path):
    """Rows: down/up/side. Cols: idle0,idle1,walk0..3,extra0..3 where
    extra = death for hero, attack0,attack1,death0,death1... handled by
    caller mapping. Here: cols 0-1 idle, 2-5 walk, 6-9 death (hero) or
    attack/death mix passed via frame_fn pose names list."""
    sheet = canvas(32 * 10, 32 * 3)
    for row, direction in enumerate(["down", "up", "side"]):
        poses = [("idle", 0), ("idle", 1)] + [("walk", i) for i in range(4)] \
            + [("death", i) for i in range(4)]
        for col, (pose, frame) in enumerate(poses):
            sheet.alpha_composite(frame_fn(direction, pose, frame),
                                  (col * 32, row * 32))
    sheet.save(path)
    return sheet


def build_zombie_sheet(path):
    sheet = canvas(32 * 10, 32 * 3)
    for row, direction in enumerate(["down", "up", "side"]):
        poses = [("walk", i) for i in range(4)] \
            + [("attack", i) for i in range(2)] \
            + [("death", i) for i in range(4)]
        for col, (pose, frame) in enumerate(poses):
            sheet.alpha_composite(zombie_frame(direction, pose, frame),
                                  (col * 32, row * 32))
    sheet.save(path)
    return sheet


GRIP = (9, 17)
MUZZLE = (27, 14)


def gun_base():
    """Pistol g101 pointing right in a 32x32 frame (spec 15.4)."""
    img = canvas()
    d = ImageDraw.Draw(img)
    rect(d, [8, 12, 26, 15], "st1")          # slide
    rect(d, [8, 12, 26, 13], "st2")          # slide highlight
    rect(d, [24, 13, 27, 15], "ink2")        # muzzle
    rect(d, [22, 10, 24, 12], "st2")         # front sight
    rect(d, [9, 10, 11, 12], "st2")          # rear sight
    rect(d, [8, 15, 18, 17], "ink2")         # frame
    rect(d, [12, 15, 14, 17], "ye1")         # accent
    # Grip angled down-back from GRIP.
    for i in range(7):
        rect(d, [7 - i // 3, 16 + i, 10 - i // 3, 17 + i], "br1")
    rect(d, [5, 22, 9, 24], "br0")           # magazine base
    rect(d, [13, 17, 16, 19], "st1")         # trigger guard
    return outline(img)


def rotsprite(src, angle_deg, grip=GRIP):
    """RotSprite (spec 5.2): upscale x8 nearest, rotate, downscale by
    majority vote per 8x8 block. angle_deg clockwise on screen."""
    big = src.resize((256, 256), Image.NEAREST)
    rotated = big.rotate(-angle_deg, resample=Image.NEAREST,
                         center=(grip[0] * 8 + 4, grip[1] * 8 + 4))
    out = canvas()
    rp = rotated.load()
    op = out.load()
    for y in range(32):
        for x in range(32):
            counts = {}
            for by in range(8):
                for bx in range(8):
                    px = rp[x * 8 + bx, y * 8 + by]
                    counts[px] = counts.get(px, 0) + 1
            best = max(counts.items(), key=lambda kv: kv[1])[0]
            # Keep a pixel only if it wins a real share of the block.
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
    # Flip around the grip row so the grip stays put.
    shift = 2 * GRIP[1] - 31
    flipped_src = flipped_src.transform(
        (32, 32), Image.AFFINE, (1, 0, 0, 0, 1, -shift))
    sheet = canvas(32 * 8, 32 * 4)
    anchors = []
    for idx in range(32):
        angle = idx * 11.25
        flipped = 9 <= idx <= 23
        frame = rotsprite(flipped_src if flipped else base, angle)
        sheet.alpha_composite(frame, ((idx % 8) * 32, (idx // 8) * 32))
        anchors.append({
            "frame": idx,
            "grip": list(GRIP),
            "muzzle": rotate_point(MUZZLE, angle, flipped=flipped),
            "behind_body": 20 <= idx <= 28,
            "flipped": flipped,
        })
    sheet.save(SPRITES / "gun_g101.png")
    data = {"content_version": "m1", "schema_version": 1,
            "guns": {"g101": {"frame_size": 32, "cols": 8,
                              "frames": anchors}}}
    (DATA / "gun_anchors.json").write_text(
        json.dumps(data, indent=1, sort_keys=True) + "\n")
    return sheet


def build_tiles():
    """Sheet 8x2 of 32px tiles: floor variants, details, wall, gate."""
    rng = random.Random(20261209)
    sheet = canvas(32 * 8, 32 * 2)
    for variant in range(5):
        tile = canvas()
        d = ImageDraw.Draw(tile)
        rect(d, [0, 0, 31, 31], "ink2" if variant % 2 == 0 else "ink1")
        rect(d, [0, 0, 31, 1], "ink3")       # slab edge light
        rect(d, [0, 30, 31, 31], "ink0")
        rect(d, [0, 0, 1, 31], "ink3")
        rect(d, [30, 0, 31, 31], "ink0")
        for _ in range(6):
            x, y = rng.randrange(3, 29), rng.randrange(3, 29)
            rect(d, [x, y, x + 1, y], rng.choice(["ink3", "ink3", "st1"]))
        if variant == 2:                     # crack
            for i in range(8):
                rect(d, [6 + i * 2, 8 + i, 7 + i * 2, 8 + i], "ink0")
        if variant == 3:                     # stain
            d.ellipse([8, 10, 22, 20], fill=C("ink1"))
            d.ellipse([12, 13, 18, 17], fill=C("zo0"))
        if variant == 4:                     # grass tufts
            for gx in (6, 20, 26):
                for i in range(4):
                    rect(d, [gx + i, 24 - i, gx + i, 27], "gr2")
        sheet.alpha_composite(tile, (variant * 32, 0))
    # Wall top + wall front.
    wall_top = canvas()
    d = ImageDraw.Draw(wall_top)
    rect(d, [0, 0, 31, 31], "st1")
    rect(d, [0, 0, 31, 3], "st2")
    rect(d, [0, 28, 31, 31], "ink2")
    for x in range(0, 32, 8):
        rect(d, [x, 0, x, 31], "ink2")
    for _ in range(10):
        x, y = rng.randrange(2, 29), rng.randrange(5, 26)
        rect(d, [x, y, x + 2, y], "st2")
    sheet.alpha_composite(wall_top, (5 * 32, 0))
    wall_front = canvas()
    d = ImageDraw.Draw(wall_front)
    rect(d, [0, 0, 31, 31], "ink3")
    rect(d, [0, 0, 31, 5], "st1")
    rect(d, [0, 0, 31, 1], "st2")
    for row in range(3):
        y = 10 + row * 8
        rect(d, [0, y, 31, y], "ink1")
        for x in range((row % 2) * 8, 32, 16):
            rect(d, [x, y, x, y + 7], "ink1")
    sheet.alpha_composite(wall_front, (6 * 32, 0))
    # Spawn gate floor marking.
    gate = canvas()
    d = ImageDraw.Draw(gate)
    rect(d, [0, 0, 31, 31], "ink1")
    for i in range(3):
        y = 6 + i * 8
        d.polygon([(8, y), (16, y + 5), (24, y), (24, y + 3),
                   (16, y + 8), (8, y + 3)], fill=C("rd1"))
    rect(d, [2, 2, 29, 3], "ye1")
    rect(d, [2, 28, 29, 29], "ye1")
    sheet.alpha_composite(gate, (7 * 32, 0))
    sheet.save(TILES / "tiles_m01.png")
    return sheet


def build_fx():
    """Sheet 8x1: muzzle flash x3, hit spark x2, bullet, shadow, diamond."""
    sheet = canvas(32 * 8, 32)
    for i, r in enumerate([7, 10, 5]):
        img = canvas()
        d = ImageDraw.Draw(img)
        cx, cy = 16, 16
        d.polygon([(cx - r, cy), (cx, cy - r // 2), (cx + r + 4, cy),
                   (cx, cy + r // 2)], fill=C("or2"))
        d.polygon([(cx - r // 2, cy), (cx, cy - r // 3), (cx + r, cy),
                   (cx, cy + r // 3)], fill=C("ye1"))
        rect(d, [cx - 2, cy - 2, cx + 2, cy + 2], "ye2")
        sheet.alpha_composite(img, (i * 32, 0))
    for i, r in enumerate([6, 9]):
        img = canvas()
        d = ImageDraw.Draw(img)
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]:
            d.line([16, 16, 16 + dx * r, 16 + dy * r], fill=C("rd2"), width=2)
        rect(d, [14, 14, 18, 18], "ye2")
        sheet.alpha_composite(img, ((3 + i) * 32, 0))
    bullet = canvas()
    d = ImageDraw.Draw(bullet)
    rect(d, [10, 14, 20, 17], "ye1")
    rect(d, [20, 15, 23, 16], "ye2")
    rect(d, [6, 15, 10, 16], "or2")
    sheet.alpha_composite(outline(bullet), (5 * 32, 0))
    shadow = canvas()
    d = ImageDraw.Draw(shadow)
    d.ellipse([5, 10, 27, 22], fill=PALETTE["ink0"] + (115,))
    sheet.alpha_composite(shadow, (6 * 32, 0))
    diamond = canvas()
    d = ImageDraw.Draw(diamond)
    d.polygon([(16, 6), (24, 14), (16, 26), (8, 14)], fill=C("cy2"))
    d.polygon([(16, 6), (20, 14), (16, 26), (12, 14)], fill=C("cy3"))
    sheet.alpha_composite(outline(diamond), (7 * 32, 0))
    sheet.save(SPRITES / "fx.png")
    return sheet


def contact_sheet(hero, zombie, gun, tiles, fx):
    scale = 3
    W, H = 1024, 640
    img = Image.new("RGBA", (W, H), C("ink1"))
    d = ImageDraw.Draw(img)
    font_path = ROOT / "game" / "assets" / "fonts" / "VT323-Regular.ttf"
    title = ImageFont.truetype(str(font_path), 36)
    label = ImageFont.truetype(str(font_path), 24)
    d.text((24, 14), "PIXEL BASTION - M1 ASSETS", font=title, fill=C("ye1"))
    d.text((24, 58), "Hero Xa Thu (down/up/side: idle, walk, death)",
           font=label, fill=C("white"))
    img.alpha_composite(hero.resize((320 * 2, 96 * 2), Image.NEAREST), (24, 88))
    d.text((24, 292), "Zombie z01 Le Let (walk, attack, death)",
           font=label, fill=C("white"))
    img.alpha_composite(zombie.resize((320 * 2, 96 * 2), Image.NEAREST),
                        (24, 322))
    # Right column: gun 32 angles + tiles + fx.
    d.text((688, 58), "Pistol g101 x32", font=label, fill=C("white"))
    img.alpha_composite(gun.resize((256, 128), Image.NEAREST), (688, 88))
    d.text((688, 224), "Tiles m01", font=label, fill=C("white"))
    img.alpha_composite(tiles.resize((256, 64), Image.NEAREST), (688, 254))
    d.text((688, 326), "FX", font=label, fill=C("white"))
    img.alpha_composite(fx.resize((256, 32), Image.NEAREST), (688, 356))
    d.text((688, 400), "Bastion-40 palette", font=label, fill=C("white"))
    names = list(PALETTE.keys())
    for i, name in enumerate(names):
        x = 688 + (i % 8) * 38
        y = 432 + (i // 8) * 38
        d.rectangle([x, y, x + 32, y + 32], fill=C(name),
                    outline=C("ink0"))
    d.text((24, 520), "Art generated by code (tools/art/build_m1_assets.py),"
           " no AI images.", font=label, fill=C("ink5"))
    SCREENS.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(SCREENS / "m1-assets.png")
    return img


def main():
    SPRITES.mkdir(parents=True, exist_ok=True)
    TILES.mkdir(parents=True, exist_ok=True)
    hero = build_sheet(hero_frame, SPRITES / "hero_c03.png")
    zombie = build_zombie_sheet(SPRITES / "zombie_z01.png")
    gun = build_gun()
    tiles = build_tiles()
    fx = build_fx()
    contact_sheet(hero, zombie, gun, tiles, fx)
    print("build_m1_assets: hero, zombie, gun x32, tiles, fx, contact sheet")


if __name__ == "__main__":
    main()
