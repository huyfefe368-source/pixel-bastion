"""Bastion-40 palette (spec section 15.3). Single source of truth for art tools."""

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
}


def hex_to_rgb(value):
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


PALETTE = {name: hex_to_rgb(value) for name, value in PALETTE_HEX.items()}
PALETTE_RGB = frozenset(PALETTE.values())

assert len(PALETTE) == 40, f"Bastion palette must have 40 colors, got {len(PALETTE)}"
