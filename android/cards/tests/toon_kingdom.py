"""Test of Toon Kingdom: +500 ATK and DEF for Toon monsters on both sides, for nobody else, and nothing left of the card it replaces.

    pip install unicorn
    python3 cards/tests/toon_kingdom.py path/to/your_rom.gba
"""
import struct
from championship_emulator import G, ROM

name = lambda c: (at := 0x56E00C + struct.unpack_from("<I", ROM, 0x58ACF4 + 24 * (c - 1) + 4)[0], ROM[at:ROM.index(0, at)].decode("cp1252"))[1]
NUMBER = {}
for c in range(1, 1139):
    NUMBER.setdefault(name(c), c)
ZONE = lambda p, z: 0x201BFD0 + 0x13C4 * p + 0x98 * z
FIELD = NUMBER["Toon Kingdom"]
TOONS = ["Toon Mermaid", "Toon Summoned Skull", "Manga Ryu-Ran", "Blue-Eyes Toon Dragon", "Toon Alligator"]
OTHERS = ["Summoned Skull", "Blue-Eyes White Dragon", "Ryu-Ran", "Gemini Elf", "Relinquished"]


def values(monster, owner, field, field_owner, up=True, off=False):
    """ATK and DEF as the duel counts them, 0x0801CAD8 and the routine behind it."""
    g = G()
    g.w(0x3000000, bytes(0x8000)), g.w(0x2000000, bytes(0x40000))
    g.w(ZONE(owner, 0), struct.pack("<HB5xBxBBB", NUMBER[monster], 4, 0, 2, 0, 0))
    if field:
        z = bytearray(0x98)
        struct.pack_into("<H", z, 0, NUMBER[field] | 0x8000)
        z[2], z[8], z[10], z[11], z[0x94], z[0x95] = 1, 4, 2 if up else 0, 0x20, 0xC0, 3 | (8 if off else 0)
        g.w(ZONE(field_owner, 10), z)
    return tuple(g.call(f, owner, 0) & 0xFFFF for f in ATK_DEF)


def find():                                             # the DEF routine: the caller's twin beside the ATK one
    global ATK_DEF
    for at in range(0x801CAD8, 0x801CC00, 2):
        if ROM[at - 0x8000000 + 1] == 0xB5 and at != 0x801CAD8:
            ATK_DEF = 0x801CAD8, at
            try:
                if values("Gemini Elf", 0, None, 0) == (1900, 900):
                    return
            except Exception:
                pass
    raise SystemExit("DEF routine not found")


find()
print("routines", [hex(a) for a in ATK_DEF])
for owner in (0, 1):
    for field_owner in (0, 1):
        for m in TOONS + OTHERS:
            plain, now = values(m, owner, None, 0), values(m, owner, "Toon Kingdom", field_owner)
            more = 500 if m in TOONS else 0
            assert now == (plain[0] + more, plain[1] + more), (m, plain, now)
print("PASS +500/+500 for", TOONS, "on both sides; none for", OTHERS)
for m in TOONS + OTHERS:
    assert values(m, 0, "Toon Kingdom", 1, up=False) == values(m, 0, None, 0) == values(m, 0, "Toon Kingdom", 1, off=True)
print("PASS nothing face-down or switched off")
assert values("Harpie's Brother", 0, "Rising Air Current", 1) == (2300, 200) and values("Dark Elf", 0, "Yami", 1) == (2200, 1000)
print("PASS the game's own Field Spells as before")
