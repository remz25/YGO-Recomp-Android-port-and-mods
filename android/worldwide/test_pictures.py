#!/usr/bin/env python3
"""Whole duels against the bosses in mGBA, looking at the small cards all the time: does every face-up card on the field show its own picture,
in its colours, and does the game stay as fast as without pictures?

    python3 worldwide/test_pictures.py expanded.gba campaign.sav [part ...] [--pictures folder]

Parts: crowded, then boss_1 to boss_9."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_wwe as T, test_converge as V

check = T.check
STATE, THUMBS, FIELD_MAP, PLACES, FACES_AT = 0x0202E100, 0xD10000, 0x03001C5C, 0x23BD00, (0x74E94, 0x74FC0)
colour = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31)


def picture(card):                                                  # as make_wwe.py laid it down: 25 lines of 16 colours
    b = T.ROM[THUMBS + 236 * (card - 1):][:236]
    c, p = [colour(x) for x in struct.unpack_from("<11H", b)], b[36:]
    return [[c[p[(y * 16 + x) >> 1] >> 4 * (x & 1) & 15] for x in range(16)] for y in range(25)]


def shown(g, tiles, colours, p, z):                                 # the same area of the card in this zone, as it is on the screen
    x, y = struct.unpack_from("<2i", T.ROM, PLACES + 128 * p + 8 * z)
    entry = [struct.unpack("<4H", g.read(FIELD_MAP + 2 * (32 * (y // 8 + line) + x // 8), 8)) for line in range(4)]
    if not entry[1][1]: return None                                 # taken from the field, its animation still runs
    def at(x, y):
        e = entry[y >> 3][x >> 3]; n = tiles[32 * (e & 1023) + 4 * (y & 7) + (x & 7) // 2] >> 4 * (x & 1) & 15
        return colour(colours[16 * (e >> 12) + n])
    turned = bool(g.u8(V.zone(p, z) + 6) & 1) and z < 5
    if turned: return [[at(4 + line, 23 - i) for i in range(16)] for line in range(25)]
    return [[at(8 + i, 3 + line) for i in range(16)] for line in range(25)]


# Up to five different cards have colours of their own; more of them share, which costs a little (6 is hardly to be seen; a wrong picture has 9 to 20).
def look(g):                                                        # -> for each face-up card: how far its colours are off on average, 0 to 31
    tiles, colours, out = g.read(0x06004000, 0x8000), struct.unpack("<256H", g.read(0x05000000, 512)), {}
    for p in range(2):
        for z in range(10):
            card = g.u32(V.zone(p, z)) & 0x7FF
            if not card or not g.u8(V.zone(p, z) + 6) & 2: continue
            a, b = shown(g, tiles, colours, p, z), picture(card)
            if not a: continue
            out[p, z, card] = sum(abs(u - v) for r, s in zip(a, b) for i, j in zip(r, s) for u, v in zip(i, j)) / 1200
    return out


def settled(g):
    return not g.u8(0x02035C00) and (not V.busy(g) and g.u16(0x04000000) & 0x407 == 0x400 and g.u16(0x0400000C) == 0x8305 and g.u8(STATE + 6))          # nor an animation: it darkens the field (test_animations.py: FX)


def crowded():
    d = V.Duel(); g = d.g
    for mine, theirs in (([1087, 1090, 1095, 1, 22], [-1100, -10, 31, 1112, 50]), ([1088, 1089, 1091, 1092, 1093], [1094, -1096, 1097, 1098, 1099])):
        g = d.case(mine, [31, 339, 1100], theirs, [339, 14, 20, 30, 40])
        V.to(g, 0, 11, 2); g.press("a", 40); g.press("a", 60); g.press("b", 60); g.press("b", 40); g.press("b", 40)      # into the card view and back: all is drawn anew
        got = look(g); g.shot()
        check(f"{len(got)} cards on the field: every one shows its picture", len(got) >= 14 and max(got.values()) < 6, sorted((round(v, 1), k) for k, v in got.items())[-4:])
    g.sheet("crowded", 2)


def duel(boss, steps=1500, off=None):                              # an idle player with refilled Life Points -> what was seen, frames without a new picture
    rom = T.ROM
    if off:                                                         # {address: the original's 8 bytes}, without the hooks that tell which card it is: all black, to compare the speed
        T.ROM = bytearray(rom)
        for at in FACES_AT: T.ROM[at:at + 8] = off[at]
        T.ROM = bytes(T.ROM)
    g = T.Game(10, blk=dict(pending=boss, called=1, wins=4)); T.ROM = rom
    g.map(); g.run(3); g.overview(); g.item(2); g.to_duel()
    seen, late, frames, last, wrong, sprites = {}, 0, 0, g.u32(STATE + 8), [], 0
    def go(n):
        nonlocal late, frames, last
        g.run(n); now = g.u32(STATE + 8); frames += n; late += max(0, n - (now - last)); last = now
    g.write(T.SIDE(0), b"\x40\x1f"); again = None
    for i in range(steps):
        if g.u8(0x030048B0) >> 6 or len(seen) > 200: break
        if g.u16(T.SIDE(0)) < 4000: g.write(T.SIDE(0), b"\x40\x1f")
        if not off and settled(g):
            now = look(g); bad = {k: round(v, 1) for k, v in now.items() if v >= 6}
            if bad and again == bad: wrong.append((i, bad)); g.shot()
            again = bad
            for k, v in now.items(): seen[k[2]] = max(seen.get(k[2], 0), v)
        if V.phase(g) == (0, 0) and not V.message(g): V.to(g, 0, 13); g.press("a", 0); go(6)
        elif V.phase(g) == (0, 2) and not V.message(g): g.press("b", 0); go(20); g.press("a", 0); go(10)
        elif V.resolving(g) and i % 8 == 7: g.press("right", 0); go(12)
        else: g.press("a" if i % 50 < 40 else "b", 0); go(8)
        if i % 250 == 249: g.shot()
    return g, seen, wrong, late, frames


def boss(n):
    g, seen, wrong, late, frames = duel(n)
    check(f"boss {n}: {len(seen)} different cards came to the field, all with their own pictures", len(seen) > 2 and not wrong, wrong[:2])
    print("    colours off (of 31): most", round(max(seen.values(), default=0), 1), "- frames without a new picture:", late, "of", frames)
    g.sheet(f"pictures_{n}", 4)


PARTS = {"crowded": crowded, **{f"boss_{n}": lambda n=n: boss(n) for n in range(1, 10)}}
if __name__ == "__main__":
    T.main(__doc__, PARTS)
