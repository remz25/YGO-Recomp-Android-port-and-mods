#!/usr/bin/env python3
"""Begins a new game with each of the three deck boxes, in an emulator (mGBA).   usage: test_starters.py <finished .gba> <saved game> [WATER FIRE EARTH] [--pictures folder]"""
import collections, os, struct, tomllib
import test_wwe as T
from test_converge import *


class Fresh(T.Game):
    def run(self, n=1, *k):
        T.Game.run(self, n, *k)
        if n == 600 and not hasattr(self, "on_"): self.on_ = 1; raise StopIteration      # switched on; the title screen is ours


def starter(box):
    decks = tomllib.load(open(os.path.join(T.HERE, "starter_decks.toml"), "rb"))["deck"]; d = decks[box]
    numbers = {}
    for n in range(1159, 0, -1): numbers[name_of(n)] = n
    g = Fresh.__new__(Fresh)
    try: g.__init__(chip=bytes(0x8000))
    except StopIteration: pass
    g.opening()
    for i in range(11): g.press("a", 60)                             # New Game, the announcer
    g.press("a", 90)
    if box != 1: g.press("left" if box == 0 else "right", 40)
    g.shot(); g.press("a", 60); g.shot()
    for _ in range(80):
        if g.mode() in ("day", "map"): break
        g.press("a", 60)
    want = collections.Counter({numbers[c]: n for k in ("monsters", "spells", "traps", "fusion") for c, n in d[k].items()})
    def cards_of(g): return {c: (w & 1023, w >> 10 & 3, w >> 12 & 3, w >> 14 & 3) for c in range(1, 1160) for w in [g.u32(T.SAVE + 8 + 4 * c) & 0xFFFF] if w}
    own = cards_of(g); main = collections.Counter({c: b + f for c, (t, b, s, f) in own.items() if b + f})
    check(f"{d['box']}: exactly the {sum(want.values())} cards of {d['name']}, in the deck, none left over", main == want and not any(t or s for t, b, s, f in own.values()), (main - want, want - main, [x for x in own.items() if x[1][0]]))
    g.map(); again = T.Game(chip=g.chip()); g = again; g.map(); check("  saved and loaded: the same", cards_of(g) == own)
    g.until(g.dueling, "a", 400, 10); g.run(300); g.shot()
    piles = collections.Counter(x & 0x7FF for p in (HAND, DECK, FUSION) for x in in_pile(g, 0, p)) + collections.Counter(on_field(g, 0))
    del piles[0]; check("  and the first duel is played with them", piles == want, (piles - want, want - piles))
    g.sheet("starter_" + d["box"])


PARTS = dict(WATER=lambda: starter(0), FIRE=lambda: starter(1), EARTH=lambda: starter(2))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
