#!/usr/bin/env python3
"""The card catalogue in the running game (mGBA).

usage: test_catalogue.py <finished .gba> <saved game> [tests ...] [--pictures folder]
"""
import os
import struct
import make_wwe, sources
import test_wwe as T
from test_wwe import check, SAVE
from test_converge import name_of
from test_recipes import word, owns, decks, line, at

P_CITY, P_CATALOGUE, P_THEMES, P_FILTERS, P_WORD, P_CARDS, P_CARD, P_WHERE = 7, *range(36, 43)
ALL, MINE, MISSING, NEWEST, MARKED, THEMES, FUSIONS, FILTERED = range(8)
KINDS = sources.KINDS
OWNED, LIST = 0x5200, 0x0202B600 + 512
LISTED = LIST + 2 * 1280 + 96
CARD, VALUE = LISTED + 2, LISTED + 6; WORD = VALUE + 10; LINE = (WORD + 13 + 7 + 1) & ~1
def tables():
    if not sources.RESULT: make_wwe.patch(open(os.environ["WWE_ORIGINAL"], "rb").read())
    return sources.RESULT
def listed(g): return list(struct.unpack("<%dH" % g.u16(LISTED), g.read(LIST, 2 * g.u16(LISTED))))
def whole(chip):
    """The collection as this program reads it -> seen, marked, newest [(card, day)]"""
    best = None
    for copy in (0, 1):
        q = chip[OWNED + 512 * copy:][:512]; s = 0x1505
        for x in q[:-4]: s = (s * 33 + x) & 0xFFFFFFFF
        mark, counter, version, news = struct.unpack_from("<2I2H", q)
        if mark == 0x4C4F4357 and version == 1 and s == struct.unpack_from("<I", q, 508)[0] and (best is None or counter > best[0]): best = counter, q, news
    if not best: return None
    q, news = best[1:]; bits = lambda a: {i for i in range(1184) if q[a + (i >> 3)] >> (i & 7) & 1}
    return bits(12), bits(160), [struct.unpack_from("<2H", q, 308 + 4 * ((news - 1 - i) % 40)) for i in range(min(news, 40))]
def open_(g):
    if not g.overview(): return False
    line(g, g.u8(T.ROOM + 7) - 1); g.press("a", 40); g.until(lambda: g.on(P_CITY), "", 20)
    line(g, 13); g.press("a", 40)
    return g.until(lambda: g.on(P_CATALOGUE), "", 20)
def section(g, i): line(g, i); g.press("a", 24)
def to_line(g, n):
    """In a long list, by pages of ten."""
    while (c := g.u16(LINE)) != n: g.press("right" if n >= c + 10 else "left" if n <= c - 10 else "down" if n > c else "up", 6)
def named(l): return [name_of(n) for n in l]
def real(): return sorted(tables()["of"], key=lambda n: (name_of(n).lower(), n))


def lists():
    """Each section against what this program finds in the save."""
    g = T.Game(3); own = owns(g); r = real(); ok = open_(g); g.shot(); check("Battle City, Card Catalogue", ok)
    for i, want in ((ALL, r), (MINE, [n for n in r if own.get(n)]), (MISSING, [n for n in r if not own.get(n)]), (FUSIONS, [n for n in r if (s := g.stat(n)) >> 20 & 31 < 21 and s >> 18 & 3 == 2])):
        section(g, i); g.shot(); check(f"  section {i}: {len(want)} cards", at(g, P_CARDS) and listed(g) == want, len(listed(g))); g.press("b", 20)
    section(g, NEWEST); g.shot(); check("  a save from before: nothing is new", listed(g) == []); g.press("b", 20)
    section(g, THEMES); g.shot(); check("  themes", at(g, P_THEMES))
    for i, (name, cards) in enumerate(tables()["themes"]):
        line(g, i); g.press("a", 16)
        if i < 3: g.shot()
        if listed(g) != cards: check("  theme " + name, False, named(listed(g)))
        g.press("b", 16)
    check("  all of them hold their cards", True); g.press("b", 20); check("  B: back at its line", at(g, P_CATALOGUE) and g.u8(T.CURSOR) == THEMES); g.press("b", 60)
    check("B: Battle City, on the line it was left", g.until(lambda: g.on(P_CITY), "", 10) and g.u8(T.CURSOR) == 13); g.shot(); g.sheet("catalogue_lists")


def card():
    """The page of a card, its picture, every place it comes from, marks."""
    g = T.Game(3); open_(g); section(g, ALL); r = real()
    for n in (next(n for n in r if name_of(n) == x) for x in ("Blue-Eyes White Dragon", "Cyber End Dragon", "Dark Hole", "Slifer the Sky Dragon", "Temporal Reversal", "Thousand Dragon", "Buster Blader", "Relinquished")):
        to_line(g, r.index(n)); g.press("a", 24); g.shot(); ok = at(g, P_CARD) and g.u16(CARD) == n
        if name_of(n) == "Relinquished": g.press("r", 16); g.shot(); g.press("r", 16); check("  its text is longer than a page: R, and back", len(set(p.tobytes() for p in g.pictures[-2:])) == 2)
        p = T.ROM[0x1400000 + 4320 * n:][:4320]; pal = struct.unpack_from("<64H", T.ROM, 0xC01E00 + 128 * n); im = g.pictures[-1 if name_of(n) != "Relinquished" else -2]
        dots = [v >> s & 63 for i in range(0, 4320, 3) for v in [p[i] | p[i + 1] << 8 | p[i + 2] << 16] for s in (0, 6, 12, 18)]
        good = sum(tuple(c >> 3 for c in im.getpixel((8 + i // 64 % 9 * 8 + i % 8, 16 + i // 64 // 9 * 8 + i % 64 // 8))) == tuple(pal[d] >> s & 31 for s in (0, 5, 10)) for i, d in enumerate(dots))
        check(f"{name_of(n)}: its picture, every pixel", good == 5760, good)
        g.press("a", 24); g.shot(); of = tables()["of"][n]; shown = struct.unpack("<%dH" % len(of), g.read(LIST + 2560, 2 * len(of)))
        check(f"{name_of(n)}: {len(of)} sources", ok and at(g, P_WHERE) and sorted(shown) == sorted(of))
        for _ in range(len(of) // 5): g.press("right", 8); g.shot()
        g.press("b", 24); back = at(g, P_CARD); g.press("b", 24); check("  and back to the list", back and at(g, P_CARDS) and g.u16(LINE) == r.index(n))
    g.sheet("catalogue_card", 6); g.pictures.clear(); to_line(g, 0); own, deck = owns(g), decks(g)
    g.press("a", 24); [g.press(k, 24) for k in ("left", "left", "right")]; check("left from the first card: the last ones", g.u16(LINE) == len(r) - 1 and g.u16(CARD) == r[-1])
    g.press("select", 12); g.press("right", 24); g.press("b", 24); g.press("select", 12); g.shot(); marks = whole(g.chip())[1]; check("SELECT marks, on the page and in the list", marks == {r[0], r[-1]}, marks)
    g.press("select", 12); check("  again: no more", whole(g.chip())[1] == {r[-1]}); g.press("b", 20); section(g, MARKED); g.shot(); check("  Favourites", listed(g) == [r[-1]])
    check("nothing but the marks changed", owns(g) == own and decks(g) == deck)
    g = T.Game(chip=g.chip()); open_(g); section(g, MARKED); check("after switching off: still marked", listed(g) == [r[-1]]); g.sheet("catalogue_marks")
def filters():
    """Each filter alone and some together, against the cards' numbers."""
    g = T.Game(3); own = owns(g); r = real(); open_(g); section(g, FILTERED); g.shot(); value = [0] * 10; word_ = [""]
    kind = lambda n: g.stat(n) >> 20 & 31
    def fits(n):
        s = g.stat(n); m = kind(n) < 21; f = s >> 18 & 3; c = own.get(n, 0); v = value
        return ([True, c, not c, c < 3, False][v[0]] and [True, m, m and not f, m and f == 1, m and f == 2, m and f == 3, kind(n) == 22, kind(n) == 21][v[1]] and (not (v[2] or v[3] or v[4] or v[5]) or m)
            and (not v[2] or s >> 29 == v[2]) and (not v[3] or kind(n) == v[3]) and (not v[4] or s >> 25 & 15 == v[4]) and (s >> 9 & 511) * 10 >= 500 * v[5] * bool(v[5]) and word_[0].lower() in name_of(n).lower())
    def by(l):
        s, m = g.stat, lambda n: kind(n) < 21
        return {0: lambda n: 0, 1: lambda n: n, 2: lambda n: -(1 + (s(n) >> 9 & 511)) * m(n), 3: lambda n: -(1 + (s(n) & 511)) * m(n), 4: lambda n: -(1 + (s(n) >> 25 & 15)) * m(n)}[value[7]]
    def set_(**v):
        for k, x in v.items():
            i = ("own", "kind", "attribute", "type", "level", "atk", "", "sort").index(k); line(g, i)
            while g.u8(VALUE + i) != x: g.press("right", 6)
            value[i] = x
    def look(what, shot=False):
        line(g, 9); g.press("a", 30); l = listed(g); want = [n for n in r if fits(n)]; key = by(want)
        ok = at(g, P_CARDS) and sorted(l) == sorted(want) and [key(n) for n in l] == sorted(key(n) for n in want)
        if value[7] == 0: ok = ok and l == want
        check(f"{what}: {len(want)}", ok, (len(l), named(l[:4]), named(want[:4])))
        if shot: g.shot()
        g.press("b", 20)
    def clear(): line(g, 8); g.press("a", 12); value[:] = [0] * 10; word_[0] = ""
    for i in range(1, 4): set_(own=i); look(f"owned {i}")
    clear()
    for i in range(1, 8): set_(kind=i); look(f"kind {i}", i == 5)
    clear()
    for i in range(1, 7): set_(attribute=i); look(f"Attribute {i}")
    clear()
    for i in range(1, 21): set_(type=i); look(f"Type {i}")
    clear()
    for i in (1, 4, 8, 12): set_(level=i); look(f"Level {i}")
    clear()
    for i in (1, 3, 6): set_(atk=i); look(f"ATK {500 * i}")
    clear()
    for i in (1, 2, 3, 4): set_(sort=i); look(f"sorted by {i}", True)
    clear(); set_(kind=3, attribute=2, level=4, sort=2); g.shot(); look("several together", True)
    clear(); line(g, 6); g.press("a", 20); g.shot(); check("Name", at(g, P_WORD)); [g.press(k, 8) for k in ("left", "a", "right", "down", "down", "a")]; g.shot(); g.press("start", 20)
    word_[0] = g.read(WORD, 13).split(b"\0")[0].decode(); look(f"with '{word_[0]}'", True); check("  it is a word", len(word_[0]) == 2)
    g.sheet("catalogue_filters")
def newest():
    """What is new, over days and over switching off; a damaged block; a new game."""
    g = T.Game(3); g.map(); chip = g.chip(); own = owns(g); s = whole(chip); check("a save from before: what is owned was seen, nothing is new", s and s[0] == set(own) and not s[2])
    x = [n for n in real() if n not in own][:50]
    def again(chip, cards):
        def change(q):
            for n in cards: struct.pack_into("<I", q, 8 + 4 * n, struct.unpack_from("<I", q, 8 + 4 * n)[0] + 1)
        q = bytearray(chip); y = bytearray(q[:0x21E0]); change(y); q[:0x21E0] = T.seal(y)[:0x21E0]; return bytes(q)
    chip = again(chip, x[:3]); g = T.Game(chip=chip); g.map(); day = g.day(); s = whole(g.chip()); check("three new cards", s[2] == [(n, day) for n in reversed(x[:3])], s[2])
    chip = again(g.chip(), x[:1]); g = T.Game(chip=chip); g.map(); check("  a second copy is not new", whole(g.chip())[2] == s[2])
    open_(g); section(g, NEWEST); g.shot(); check("  the list", listed(g) == x[2::-1]); g.press("a", 24); g.press("a", 24); g.shot()
    chip = again(g.chip(), x[3:]); g = T.Game(chip=chip); g.map(); s = whole(g.chip()); check("50 new ones: the last 40", [n for n, _ in s[2]] == sorted(x[3:])[::-1][:40])
    chip = g.chip()
    for what, a, b in (("the older copy", 0, 512), ("both", 0, 1024)):
        q = bytearray(chip); c = [struct.unpack_from("<I", q, OWNED + 512 * i + 4)[0] for i in (0, 1)]; at_ = OWNED + 512 * (c[0] > c[1] if b == 512 else 0); q[at_ + 20:at_ + b - 100] = b"\x55" * (b - 120)
        g = T.Game(chip=bytes(q)); g.map(); t = whole(g.chip()); check(f"{what} damaged: " + ("nothing is lost" if b == 512 else "it begins again, cards and decks stay"), t and t[0] == s[0] and (t[2] == s[2] if b == 512 else not t[2]) and owns(g) == owns(T.Game(chip=chip)))
    g.sheet("catalogue_newest")


T.Game.stat = lambda g, n: struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0]
if __name__ == "__main__": T.main(__doc__, dict(lists=lists, card=card, filters=filters, newest=newest))
