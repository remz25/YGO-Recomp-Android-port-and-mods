#!/usr/bin/env python3
"""The new ATK and DEF, and the reach of the search effects, in an emulator (mGBA).   usage: test_stats.py <finished .gba> <saved game> [parts] [--pictures folder]"""
import struct
import test_wwe as T, stats, added_cards
from test_converge import *
def old(n): return struct.unpack_from("<I", ORIGINAL, added_cards.STATS + 4 * n)[0]
def new(n): return struct.unpack_from("<I", T.ROM, added_cards.NEW + 4 * n)[0]


def values():
    """Every card of the game: what may differ from the original, and nothing else."""
    want, _ = stats.values(); want = {c.lower(): v for c, v in want.items()}; changed, wrong, seen = 0, [], set()
    for n in range(1, 1087):
        a, b, c = old(n), new(n), name_of(n).lower()
        kind = (0, 1 << 18) if name_of(n) in ("Bone Mouse", "Clown Zombie") else (0,)
        if c in want: seen.add(c); right = a >> 18 << 18 | want[c][0] // 10 << 9 | want[c][1] // 10; changed += b & 0x3FFFF != a & 0x3FFFF
        else: right = a
        if b not in [right | k for k in kind]: wrong.append(name_of(n))
    check(f"{changed} cards have new values, those of the lists, and no other card differs", not wrong and seen == set(want), (wrong[:9], set(want) - seen))
    odd = [name_of(n) for n in range(1, 1146) if 1 <= new(n) >> 20 & 31 <= 20 and any(v % 10 and v < 511 for v in (new(n) >> 9 & 511, new(n) & 511)) and "Token" not in name_of(n)]
    check("every monster has full hundreds", not odd, odd)


def choose(d):                                                      # the one card a search offers
    g = d.g
    for _ in range(40):
        if quiet(g): return
        if resolving(g) and g.u8(STEP) == 0x7D and not message(g): g.shot(); g.press("right", 14); g.press("a", 40)
        else: d.resolve()


def reach():
    """What the searches offer: 1700 yes, 1800 no."""
    d = Duel(later=True); learn(d); g = d.g
    def plain(test, attribute=None): return [n for n in range(1, 1087) if 1 <= new(n) >> 20 & 31 <= 20 and not new(n) >> 18 & 3 and test(new(n) >> 9 & 511) and (attribute is None or new(n) >> 29 == attribute)]
    strong = plain(lambda a: a == 290)[0] if plain(lambda a: a == 290) else plain(lambda a: 250 <= a < 511)[0]
    for c, attribute in (("Giant Rat", 5), ("Mystic Tomato", 2), ("Mother Grizzly", 3), ("UFO Turtle", 4), ("Flying Kamakiri #1", 6), ("Shining Fairy", 1), ("Sangan", None)):
        near, far = (plain(lambda a: a == 170, attribute) or plain(lambda a: a == 160, attribute))[0], (plain(lambda a: a == 180, attribute) or plain(lambda a: a == 190, attribute) or plain(lambda a: 180 < a < 511, attribute))[0]
        me = named(c)[0]
        d.case([me], [strong], deck=[far] * 3 + [near] + [far] * 3)
        battle(d, 0, 0); choose(d)
        have = on_field(g, 0)[:5] + in_pile(g, 0, HAND)
        check(f"{c} brings {name_of(near)} ({(new(near) >> 9 & 511) * 10}), not {name_of(far)} ({(new(far) >> 9 & 511) * 10})", near in have and far not in have, (have, in_pile(g, 0, HAND)))
        d.case([me], [strong], deck=[far] * 7); battle(d, 0, 0); choose(d); have = on_field(g, 0)[:5] + in_pile(g, 0, HAND)
        check("  with nothing that weak in the Deck: nothing", far not in have, have)
    g.sheet("stats_reach", 6)


def texts():
    d = Duel(); g = d.g
    for c in ("Sangan", "Giant Rat", "Mystic Tomato", "Mother Grizzly", "UFO Turtle", "Flying Kamakiri #1", "Shining Fairy"):
        n = named(c)[0]; t = []
        for table, base in added_cards.TEXTS: p = struct.unpack_from("<I", T.ROM, table + 4 * n)[0] + base; t.append(T.ROM[p:T.ROM.index(b"\0", p)])
        check(f"{c}: 1700 in all six languages", all(any(w in x for w in [stats.NEW_LIMIT(o, 1700) for o in stats.OLD_LIMIT]) and not any(o in x for o in stats.OLD_LIMIT) for x in t))


PARTS = dict(values=values, reach=reach, texts=texts)
if __name__ == "__main__":
    import os
    ORIGINAL = open(os.environ["WWE_ORIGINAL"], "rb").read()
    T.main(__doc__, PARTS)
