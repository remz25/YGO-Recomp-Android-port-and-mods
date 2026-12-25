#!/usr/bin/env python3
"""Tests of the ordinary opponents' decks (opponents.toml) in the ROM that make_wwe.py makes: each of the 26 lists in a real duel in mGBA.

    python3 worldwide/test_opponents.py expanded.gba campaign.sav [--measure] [list ...]     (WWE_ORIGINAL = the original ROM)

The player only draws and ends the turn, and has 30000 Life Points, so the computer shows what it does with its cards and how fast it wins.
--measure only plays and prints (for a ROM with other decks).
"""
import collections, os, struct, sys
import test_wwe as T, test_converge as V
import opponents
from make_wwe import way

DECK_NUMBER = 0x6B29E                                               # lsrs r0, r0, #0x1b: the number of the list out of the campaign's data
TURNS = 60


def play(k, expected, measure):
    rom = bytearray(PLAIN); rom[DECK_NUMBER:DECK_NUMBER + 2] = struct.pack("<H", 0x2000 | k); T.ROM = bytes(rom)
    g = T.Game(1); g.map()
    if not g.until(g.dueling, "a", 300, 10): return T.check(f"list {k}: the duel starts", False)
    style = g.u32(0x02015BEC)
    cards = collections.Counter(c for w in (V.HAND, V.DECK, V.FUSION) for c in V.in_pile(g, 1, w))
    if not measure: T.check(f"list {k}: the {sum(cards.values())} cards of its deck and nothing else, play {style:#x}", cards == collections.Counter(expected[0]) and style == (expected[1] | (way("campaign", k) & 0x7FFF) << 16),
                            (style, {V.name_of(c): n for c, n in ((cards - collections.Counter(expected[0])) + (collections.Counter(expected[0]) - cards)).items()}))
    through(g, f"list {k}", measure)


def through(g, name, measure=False):
    """The player does nothing, the computer plays on until it is over."""
    g.run(200); g.write(T.SIDE(0), struct.pack("<H", 30000)); seen, last, still = set(), None, 0
    over = lambda: g.u8(0x030048B0) >> 6 or V.points(g, 0) == 0 or V.points(g, 1) == 0
    for i in range(3000):
        if over() or g.u16(V.TURN) > TURNS: break
        now = g.u16(V.TURN), V.phase(g)
        still = 0 if now != last else still + 1; last = now
        if still > 250: break
        seen |= {c for c in V.on_field(g, 1) + V.in_pile(g, 1, V.GRAVE) if c}
        side, part = V.phase(g)
        if not side and still > 100 and still % 20 == 0: g.press("b", 60); g.press("right", 14); g.press("a", 40); continue       # "Resolve it as part of a Chain?": NO
        if side and still == 121: print(f"       {name}: asks the player in turn {g.u16(V.TURN)}")
        if side and still > 120: g.press(("b", "right", "a", "start", "a")[i % 5], 30)       # the player has to choose something, a card to discard perhaps
        elif side: g.press("a", 8) if V.message(g) else g.run(12)
        elif part < 2 and not V.message(g): V.to(g, 0, 13); g.press("a", 16)
        elif V.quiet(g):                                            # end the turn; in the End Phase it may be asked whether to activate something: NO
            g.press("b", 50)
            if part == 5 and still > 20 and V.message(g): g.press("right", 14)
            g.press("a", 40)
        else: g.press("a" if i % 3 else "b", 12)
    won = V.points(g, 0) == 0
    print(f"       {name}: {'won' if won else 'not won'} in turn {g.u16(V.TURN)}; {V.points(g, 0)} : {V.points(g, 1)}; {len(seen)} different cards used: "
          + ", ".join(sorted(V.name_of(c) for c in seen)), flush=True)
    if not measure: T.check(f"{name}: the computer plays the duel through", over() or g.u16(V.TURN) > TURNS, (last, V.on_field(g, 0), V.on_field(g, 1)))


if __name__ == "__main__":
    a = sys.argv[1:]; measure = "--measure" in a; a = [x for x in a if x != "--measure"]
    if "--pictures" in a: i = a.index("--pictures"); del a[i:i + 2]   # it takes none
    if len(a) < 2: sys.exit(__doc__)
    PLAIN, T.BASE = open(a[0], "rb").read(), open(a[1], "rb").read()[:0x21E0]; T.ROM = PLAIN
    number = {V.name(n): n for n in range(1086, 0, -1)}
    lists = opponents.read(open(os.environ["WWE_ORIGINAL"], "rb").read(), number, T.CONFIG["boss"]) if not measure else {}
    for k in map(int, a[2:] or range(1, 27)): play(k, lists.get(k), measure)
    print("%d failed" % len(T.failed) if T.failed else "done"); sys.exit(bool(T.failed))
