"""Bastion palette: spec 15.3 base 40 + bright extension (art v2,
2026-12-09 user reference Pixel Zombie Arena: bright floors, chibi,
saturated flat colors). See docs/DECISIONS.md."""

PALETTE_HEX = {
    "ink0": "14111f", "ink1": "231d38", "ink2": "342c52", "ink3": "4d4574",
    "ink4": "7b72a3", "ink5": "b3adce", "white": "f7f3ff",
    "sk0": "8f4a3c", "sk1": "c9785a", "sk2": "eaa57c", "sk3": "ffd2a8",
    "gr0": "2a3d2e", "gr1": "466b3a", "gr2": "6f9a44", "gr3": "a4c95a",
    "zo0": "28423f", "zo1": "4c7a68", "zo2": "86b08a", "zo3": "c5dba4",
    "br0": "3a2230", "br1": "6b3f33", "br2": "a06a43", "br3": "d19a63",
    "rd0": "5a1f3a", "rd1": "a02e3c", "rd2": "e0503f", "rd3": "ff9a73",
    "or1": "d9621e", "or2": "f59a2a", "ye1": "ffd23f", "ye2": "fff3a3",
    "cy0": "1e4a7a", "cy1": "2f86b8", "cy2": "5ac8e0", "cy3": "b5f0f2",
    "pu0": "3d2a6b", "pu1": "6b44a8", "pu2": "a475d8",
    "st1": "5d6a8f", "st2": "98a6c4",
    "bz_ink": "1b1b2e", "bz_floor": "b9b3a4", "bz_floor2": "a8a294",
    "bz_floor3": "c9c3b4", "bz_grid": "8f8a7c", "bz_wall": "7e8aa0",
    "bz_wall2": "5d6a82", "bz_wall3": "9fb0c4", "bz_skin": "ffe3c2",
    "bz_skin2": "ffc79b", "bz_blush": "ff9db0", "bz_teal": "19c8c0",
    "bz_teal2": "0e8f96", "bz_teal3": "8ff5ec", "bz_navy": "2b3a67",
    "bz_navy2": "1d2749", "bz_orange": "ff8a1e", "bz_yellow": "ffcf3f",
    "bz_red": "ff3b30", "bz_pink": "ff6fa5", "bz_zskin": "b7e39a",
    "bz_zskin2": "8fce72", "bz_zskin3": "5da34e", "bz_shirt": "8d99ae",
    "bz_shirt2": "64748c", "bz_green": "37d67a", "bz_blue": "35a7ff",
}


def hex_to_rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


PALETTE = {name: hex_to_rgb(value) for name, value in PALETTE_HEX.items()}
PALETTE_RGB = frozenset(PALETTE.values())

