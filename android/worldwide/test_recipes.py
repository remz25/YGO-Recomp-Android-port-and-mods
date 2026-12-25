#!/usr/bin/env python3
"""Deck Recipes in the running game (mGBA).

usage: test_recipes.py <finished .gba> <saved game> [tests ...] [--pictures folder]
"""
import ctypes as C
import struct
import test_wwe as T
from test_wwe import check, P_WEEK, SAVE
from test_converge import name_of

P_RECIPES, P_RECIPE, P_CONTENT, P_LOAD, P_NAME, P_SURE = range(30, 36)
AT, SIZE, MARK = 0x2800, 224, 0x4452
word = lambda g, c: g.u16(SAVE + 8 + 4 * c)
def owns(g): return {c: (w & 1023) + sum(w >> s & 3 for s in (10, 12, 14)) for c in range(1, 1160) for w in [word(g, c)] if w}
def decks(g): return tuple({c: word(g, c) >> s & 3 for c in range(1, 1160) if word(g, c) >> s & 3} for s in (10, 12, 14))            # Main, Side, Fusion Deck
def counts(g): return g.u16(SAVE + 0x20C8), g.u16(SAVE + 0x20CA), g.u16(SAVE + 0x20CC)
def lists(g):
    """The game's own three lists must say the same as the numbers with each card."""
    out = []
    for at, n in zip((0x2008, 0x2080, 0x209E), counts(g)):
        d = {}
        for c in struct.unpack("<%dH" % n, g.read(SAVE + at, 2 * n)): d[c] = d.get(c, 0) + 1
        out.append(d)
    return tuple(out)
def whole(chip, i):
    """Recipe i as this program reads it: -> (name, Main, Side, Fusion) or None"""
    best = None
    for copy in (0, 1):
        q = chip[AT + 0x1500 * copy + SIZE * i:][:SIZE]; s = 0x1505
        for x in q[:-4]: s = (s * 33 + x) & 0xFFFFFFFF
        mark, version, _, counter = struct.unpack_from("<HBBI", q)
        if mark == MARK and version == 1 and s == struct.unpack_from("<I", q, 220)[0] and (best is None or counter > best[0]): best = counter, q
    if not best or not best[1][27]: return None
    q = best[1]; a, b, c, n = q[24:28]; l = struct.unpack_from("<%dH" % n, q, 28); out = []
    for part in (l[:a], l[a:a + b], l[a + b:]):
        d = {}
        for x in part: d[x] = d.get(x, 0) + 1
        out.append(d)
    return q[8:24].split(b"\0")[0].decode(), *out
def line(g, n):
    for _ in range(40):
        c = g.u8(T.CURSOR)
        if c == n: return
        g.press("down" if n > c else "up", 6)
def open_(g):
    if not g.overview(): return False
    items = g.u8(T.ROOM + 7); line(g, items - 2); g.press("a", 40)
    return g.until(lambda: g.on(P_RECIPES), "", 20)
def at(g, page): g.run(12); return g.page() == page
def save_here(g, i, name=True):
    line(g, i); g.press("a", 20)
    if name: g.press("start", 20)
def recipe(g, i): line(g, i); g.press("a", 20); return at(g, P_RECIPE)
def sealed(name, main=(), side=(), fusion=(), counter=1):
    l = list(main) + list(side) + list(fusion)
    q = struct.pack("<HBBI16s4B95HH", MARK, 1, 0, counter, name.encode(), len(main), len(side), len(fusion), len(l), *(l + [0] * (95 - len(l))), 0); s = 0x1505
    for x in q: s = (s * 33 + x) & 0xFFFFFFFF
    return q + struct.pack("<I", s)
def put(chip, i, q, copy=0): chip = bytearray(chip); a = AT + 0x1500 * copy + SIZE * i; chip[a:a + SIZE] = q; return bytes(chip)


def basic():
    """Save the deck, name it, change the deck, load it, over switching off."""
    g = T.Game(1); ok = open_(g); g.shot(); check("Weekly Overview, Deck Recipes", ok); own, deck = owns(g), decks(g)
    check("  the game's lists fit its numbers", lists(g) == deck and counts(g) == tuple(sum(d.values()) for d in deck), counts(g))
    save_here(g, 0, False); g.shot(); check("an empty place: the deck is saved, now its name", at(g, P_NAME) and whole(g.chip(), 0) == ("Recipe 1", *deck), whole(g.chip(), 0))
    for _ in range(8): g.press("b", 6)
    for k in ("right", "a", "down", "a", "r", "down", "down", "down", "a"): g.press(k, 8)  # B, O, space, 1
    g.shot(); g.press("start", 20); check("  letters, space, digits", whole(g.chip(), 0)[0] == "BO 1", whole(g.chip(), 0)[0]); g.shot()
    check("  the deck and the cards are as before", owns(g) == own and decks(g) == deck and at(g, P_RECIPES))
    ok = recipe(g, 0); g.shot(); g.press("down", 8); g.press("a", 20); g.shot(); check("Look at the cards", ok and at(g, P_CONTENT))
    for _ in range(30): g.press("down", 4)
    g.shot(); g.press("b", 20); check("  B: back", at(g, P_RECIPE))
    g.press("b", 20); g.press("b", 60); check("  B, B: the overview, then the map", g.until(lambda: g.on(P_WEEK), "", 10)); g.press("b", 60); g.map()
    # another deck: 40 cards out of the trunk, by the test's own hand into the save
    chip = bytearray(g.chip()); out = [c for c in deck[0]][:3]
    h = T.Game(chip=bytes(chip), change=lambda q: None); h.map()
    for c in out:                                                   # three cards go to the trunk by the game's own routines' rules
        w = word(h, c); n = w >> 10 & 3; h.write(SAVE + 8 + 4 * c, struct.pack("<H", (w & ~0xC00) + n))
    l = [c for c, n in lists(h)[0].items() for _ in range(n) if c not in out]; h.write(SAVE + 0x2008, struct.pack("<60H", *(l + [0] * (60 - len(l))))); h.write(SAVE + 0x20C8, struct.pack("<H", len(l)))
    check("the deck was changed", decks(h) != deck and owns(h) == own); open_(h); ok = recipe(h, 0); h.press("a", 20); h.shot(); ok &= at(h, P_LOAD); h.press("a", 40); h.shot()
    check("Load: exactly the recipe's deck, no card more or fewer", ok and at(h, P_SURE) and decks(h) == deck and owns(h) == own and lists(h) == deck and counts(h) == tuple(sum(d.values()) for d in deck), (counts(h), decks(h) == deck, owns(h) == own))
    k = T.Game(chip=h.chip()); k.map(); check("  after switching off too", decks(k) == deck and owns(k) == own and lists(k) == deck)
    k.to_duel(); have = [x & 0x7FF for at_, n in ((0x7C4, 3), (0x684, 2)) for x in struct.unpack("<%dI" % k.u8(T.SIDE(0) + n), k.read(T.SIDE(0) + at_, 4 * k.u8(T.SIDE(0) + n)))]
    check("  and in the next duel", sorted(have) == sorted(c for c, n in deck[0].items() for _ in range(n)), len(have)); g.sheet("recipes", 5)


def loading():
    """Recipes with cards that are missing or against the rules, with all three parts, with nothing."""
    g = T.Game(1); g.map(); chip, own = g.chip(), owns(g); mine = [c for c in own for _ in range(own[c])]; fusions = [c for c in range(1, 1087) if struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * c)[0] >> 18 & 3 == 2]
    plain = [c for c in own if c not in fusions]; missing = [c for c in range(1, 1087) if c not in own and c not in fusions][:2]; main = [c for c in plain for _ in range(own[c])][:40]; extra = [c for c in range(1, 1087) if c not in own and c not in fusions][5:7]
    def load(q, more=None, i=3):
        c = bytearray(put(chip, i, q))
        if more: more(c); T.seal(c)
        h = T.Game(chip=bytes(c)); h.map(); before = owns(h); open_(h); ok = recipe(h, i); h.shot(); h.press("a", 20); h.shot(); ok &= at(h, P_LOAD); h.press("a", 40); h.shot(); return h, ok and at(h, P_SURE) and owns(h) == before and lists(h) == decks(h)
    count = lambda l: {c: l.count(c) for c in l}
    h, ok = load(sealed("Two missing", main[:40] + [missing[0], missing[1], missing[1]])); check("three cards that are not there: the rest is loaded, nothing takes their place", ok and decks(h) == (count(main[:40]), {}, {}) and h.u16(0x0202D600 + 224 + 16 + 10) == 3, (ok, counts(h), h.u16(0x0202D600 + 250)))
    h, ok = load(sealed("Short", main[:30])); check("30 cards: loaded, and it says 40 are needed", ok and counts(h)[0] == 30)
    def rich(q):
        for c in fusions[:2] + extra: struct.pack_into("<H", q, 8 + 4 * c, struct.unpack_from("<H", q, 8 + 4 * c)[0] + 3)
    side = extra; h, ok = load(sealed("All parts", main[:40], side, [fusions[0], fusions[0], fusions[1]]), rich)
    check("Main, Side and Fusion Deck, each card in its place", ok and decks(h) == (count(main[:40]), count(side), {fusions[0]: 2, fusions[1]: 1}), (ok, counts(h), decks(h)[1:], side, fusions[:2]))
    pot = next(n for n in range(1, 1087) if name_of(n) == "Pot of Greed")
    def pots(q): struct.pack_into("<H", q, 8 + 4 * pot, (struct.unpack_from("<H", q, 8 + 4 * pot)[0] & ~1023) + 5)
    h, ok = load(sealed("Too many", [c for c in main if c != pot][:39] + [pot] * 3), pots); check("three Pots of Greed: one is allowed, two stay in the trunk", ok and decks(h)[0].get(pot) == 1 and counts(h)[0] == len([c for c in main if c != pot][:39]) + 1, (ok, counts(h), decks(h)[0].get(pot)))
    a = T.Game(chip=put(chip, 3, sealed("Cancel", main[:30]))); a.map(); d = decks(a); open_(a); recipe(a, 3); a.press("a", 20); a.press("b", 20); check("B instead: the deck stays", at(a, P_RECIPE) and decks(a) == d)
    g.pictures[:] = g.pictures[-20:]; h.sheet("recipes_loading", 5)


def places():
    """All 24 places, copies, deleting, saving over one, renaming."""
    g = T.Game(1); open_(g); deck = decks(g)
    for i in range(3): save_here(g, i)
    line(g, 0); recipe(g, 0); line(g, 4); g.press("a", 30); check("Copy: into the first empty place", at(g, P_RECIPES) and g.u8(T.CURSOR) == 3 and whole(g.chip(), 3) == whole(g.chip(), 0), whole(g.chip(), 3))
    recipe(g, 1); line(g, 5); g.press("a", 20); g.shot(); g.press("b", 20); check("Delete, B: nothing happens", at(g, P_RECIPE) and whole(g.chip(), 1)); line(g, 5); g.press("a", 20); g.press("a", 20)
    check("  A: the place is empty, the others stay", at(g, P_RECIPES) and g.u8(T.CURSOR) == 1 and whole(g.chip(), 1) is None and all(whole(g.chip(), k) for k in (0, 2, 3))); g.shot()
    recipe(g, 2); line(g, 2); g.press("a", 20); [g.press("b", 6) for _ in range(20)]; g.press("select", 10); g.press("start", 20); check("Rename, with a suggestion", whole(g.chip(), 2)[0] == "Dragon Deck" and at(g, P_RECIPE), whole(g.chip(), 2)[0]); g.shot(); g.press("b", 20)
    chip = g.chip()
    for i in range(24): chip = put(put(chip, i, sealed(f"Number {i + 1}", [i + 1] * 3, counter=9), 1), i, b"\xff" * SIZE)
    h = T.Game(chip=chip); h.map(); open_(h); h.shot(); line(h, 23); h.shot(); recipe(h, 23); line(h, 4); h.press("a", 30); h.shot(); check("Copy with 24 recipes: refused", at(h, P_SURE) and all(whole(h.chip(), k)[0] == f"Number {k + 1}" for k in range(24))); h.press("a", 20)
    line(h, 3); h.press("a", 20); h.shot(); h.press("a", 30); check("Save my deck here, over a recipe: name kept, cards new", whole(h.chip(), 23) == ("Number 24", *deck) and at(h, P_RECIPE), whole(h.chip(), 23)[0])
    check("  the other 23 are untouched", all(whole(h.chip(), k)[0] == f"Number {k + 1}" and whole(h.chip(), k)[1] == {k + 1: 3} for k in range(23)))
    old = g.chip(); new = h.chip(); same = lambda a, b: old[a:b] == new[a:b]
    check("  nothing outside the recipes was written", same(0, 0x21DC) and new[0x5200:] == old[0x5200:] and T.Game(chip=new).map(), [hex(i) for i in range(0x8000) if old[i] != new[i] and not 0x2800 <= i < 0x5200][:6]); h.sheet("recipes_places", 5)


def damage():
    """Every byte of the newer copy damaged, and every moment of writing it: the older one counts. Then both."""
    g = T.Game(1); g.map(); chip = g.chip(); one, two = sealed("First", [5] * 3, counter=4), sealed("Second", [6] * 3, counter=5); bad = []; open_(g)
    full = put(put(chip, 0, one, 0), 0, two, 1); base = AT + 0x1500
    def name(q):                                                    # what the running game makes of these bytes: rc->r after it has drawn the list
        C.memmove(g.chip_at, bytes(q), 0x8000); g.press("down", 8); g.press("up", 8); return g.read(0x0202D600 + 8, 16).split(b"\0")[0].decode()
    check("the newer copy counts", name(full) == "Second")
    for i in range(SIZE):
        q = bytearray(full); q[base + i] ^= 0x41; got = name(q)
        if got != "First": bad.append((i, got))
    check("one byte wrong in it: the one before", not bad, bad); bad = []
    for i in range(1, SIZE):
        q = bytearray(full); q[base:base + SIZE] = two[:i] + b"\0" * (SIZE - i); got = name(q)
        if got != "First": bad.append((i, got))
    check("switched off while it was written: the one before", not bad, bad)
    q = bytearray(full); q[base + 40] ^= 1; q[AT + 40] ^= 1; check("both wrong: an empty place, and the game goes on", name(q) == "" and g.on(P_RECIPES))


def others():
    """An empty deck, a new game, and the memory next to it."""
    def none(q):
        for c in range(1, 1160): w = struct.unpack_from("<H", q, 8 + 4 * c)[0]; struct.pack_into("<H", q, 8 + 4 * c, (w & 1023) + (w >> 10 & 3) + (w >> 12 & 3) + (w >> 14 & 3))
        struct.pack_into("<3H", q, 0x20C8, 0, 0, 0)
    g = T.Game(1, change=none); g.map(); open_(g); save_here(g, 0, False); g.shot(); check("an empty deck is not saved", at(g, P_SURE) and whole(g.chip(), 0) is None); g.press("a", 20); check("  A: back to the list", at(g, P_RECIPES))
    h = T.Game(1); open_(h); before = h.read(0x0202DA00, 0x200); save_here(h, 0); recipe(h, 0); [h.press(k, 8) for k in ("down", "a", "right", "right", "b")]; check("the lifetime counters behind it in memory are untouched", h.read(0x0202DA00, 0x200) == before); g.sheet("recipes_others", 4)


PARTS = dict(basic=basic, loading=loading, places=places, damage=damage, others=others)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
