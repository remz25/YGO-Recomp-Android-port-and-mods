#!/usr/bin/env python3
"""Plays the Pharaoh's Challenge (hack/pharaoh.c, pharaoh.toml) in an emulator (mGBA).

usage: test_pharaoh.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import collections, os, struct, tomllib
import test_wwe as T
from test_wwe import *
import test_city as Q
import test_converge as V
from test_economy import blk, stand
from test_quests import spot, calm, PLACES

P = tomllib.load(open(os.path.join(HERE, "pharaoh.toml"), "rb")); TRIALS = P["trial"]; GODS_ = {1145: 1, 1146: 1, 1158: 1}
ATTEMPT, LEGACY = 1 << 11, 1 << 12
AT = lambda t: ATTEMPT | t << 9
def game(day=10, quest=(4, 4, 5), change=None, **k):
    def gods(q):                                                    # one of each God in the trunk
        for c in GODS_: struct.pack_into("<I", q, 8 + 4 * c, struct.unpack_from("<I", q, 8 + 4 * c)[0] | 1)
        if change: change(q)
    return T.Game(day, blk=blk(**{**dict(victories=80, quest=quest), **k}), change=gods)
def bit(g): return g.block()["themed"]
def there(g): stand(g, PLACES.index(P["place"])); g.press("l", 60); return g.on(P_TRIAL)
def owned(g, c): t = g.u16(SAVE + 8 + 4 * c); return (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3)
def gods_there(g): return [owned(g, c) for c in GODS_]
def through(g, how):
    """The trial that is due: from its page to the page or map after it."""
    g.press("a", 60); ok = g.end(how); g.until(lambda: g.page() == P_SAY, "", 80, 5); g.run(200); g.shot(); return ok
def on(g): g.until(lambda: g.on(P_TRIAL) or calm(g), "a", 120, 10); g.run(20)


def opening():
    """All three Gods open it, one or two do not; said once; the sign, the page, the line of the log."""
    for quest, want in (((4, 0, 0), 0), ((4, 4, 0), 0), ((4, 4, 4), 0), ((0, 4, 5), 0), ((4, 4, 5), 1)):
        g = game(quest=quest, invited=0); ok = g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot() if want else 0; g.map(); b = g.block()
        check(f"quests at {quest}: {'the invitation' if want else 'nothing'}", ok == bool(want) and b["invited"] == want, (ok, b["invited"]))
        check("  and its place is " + ("open" if want else "empty"), there(g) == bool(want)); g.shot()
    g.press("b", 60); check("B: back to the map, nothing has begun", g.map() and bit(g) == 0 and g.day() == 10); g.run(30); g.shot(); h = T.Game(chip=g.chip()); h.map(); h.run(60); check("  the invitation comes once", h.block()["invited"] == 1 and h.block()["counter"] == g.block()["counter"])
    for quest, k in (((4, 4, 4), {}), ((4, 4, 5), {}), ((4, 4, 5), dict(themed=LEGACY))):
        g2 = game(quest=quest, invited=int(quest[2] == 5), **k); g2.map(); Q.page(g2, P_QUESTS); [g2.press("down", 12) for _ in range(3)]; g2.shot()
        g2.press("a", 60); check(f"the log, {quest}{' passed' if k else ''}: " + ("A leads there again" if k else "only the place is shown"), g2.on(P_TRIAL) == bool(k)); g2.shot()
    g.sheet("pharaoh_opening", 5)


def whole():
    """All four in a row: right order, right decks, no map in between, one day, the reward once."""
    g = game(); n = g.cards(); old = {c: owned(g, V.named(c)[0]) for c in P["cards"]}; had = gods_there(g); there(g); g.shot(); names = {V.name_of(i): i for i in range(1158, 0, -1)}
    for t, q in enumerate(TRIALS):
        g.press("a", 60); g.run(200); g.shot(); ok = g.to_duel(); want = collections.Counter({names[c]: k for c, k in q["deck"].items()})
        def has():
            piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
            return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
        check(f"trial {t + 1}, {q['name']}: with exactly the deck of pharaoh.toml", ok and any(has() == want or g.run(20) for _ in range(12)) and g.block()["playing"] == 9 and bit(g) == AT(t), (has() - want, want - has(), bit(g)))
        g.end("won"); g.until(lambda: g.page() == P_SAY, "", 80, 5); g.run(200); g.shot()
        if t == 3: break
        on(g); g.shot(); check("  won: straight to the next one, no map, no day", g.on(P_TRIAL) and bit(g) == AT(t + 1) and g.day() == 10 and g.cards() == n, (g.page(), bit(g), g.day()))
        g.press("b", 60); g.press("l", 60); g.press("select", 60); check("  B, L and SELECT lead nowhere", g.on(P_TRIAL), g.page())
    b = g.block(); check("Atem is beaten: passed and the reward owed in the same save", b["themed"] == LEGACY and b["reward"] == 1 and b["card"] == tuple(V.named(c)[0] for c in P["cards"]), b)
    chips = [("while Atem speaks", g.chip())]; g.until(lambda: g.page() == P_PACK, "a", 120, 10); g.run(60); g.shot(); chips.append(("before the pack", g.chip())); g.until(lambda: calm(g), "a", 200, 10); g.map(); chips.append(("afterwards", g.chip()))
    good = lambda h: {c: owned(h, V.named(c)[0]) - k for c, k in old.items()} == dict.fromkeys(P["cards"], 1) and gods_there(h) == had and h.block()["reward"] == 0 and h.block()["themed"] == LEGACY
    check("the five cards come once, the Gods are untouched, one day is gone", good(g) and g.day() == 11, ({c: owned(g, V.named(c)[0]) - k for c, k in old.items()}, gods_there(g), g.day()))
    for when, c in chips: h = T.Game(chip=c); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 200); h.map(); check(f"switched off {when}: the same", good(h))
    check("the sign is gone from the map", not there(g)); g.press("b", 40)
    g.sheet("pharaoh_whole", 6)


def ends():
    """A defeat at each trial; a draw; switched off within and between."""
    for t in range(4):
        g = game(themed=AT(t)); had = gods_there(g); g.until(lambda: g.on(P_TRIAL), "", 60, 5); g.shot(); check(f"a save in the attempt, trial {t + 1}: it goes on there", g.on(P_TRIAL)); through(g, "lost"); on(g); g.map(); b = g.block()
        check("  lost: the attempt is over, only the day is gone", b["themed"] == 0 and g.day() == 11 and gods_there(g) == had and b["quest"] == (4, 4, 5) and b["reward"] == 0, (b["themed"], g.day()))
        check("  and it can begin again, with the first one", there(g) and (g.press("a", 60), g.to_duel(), bit(g))[2] == AT(0), bit(g))
    g.sheet("pharaoh_lost", 6)


def cut():
    g = game(themed=AT(1)); g.until(lambda: g.on(P_TRIAL), "", 60, 5); through(g, "drawn"); on(g); check("a draw: the same trial again, no day", g.on(P_TRIAL) and bit(g) == AT(1) and g.day() == 10, (g.page(), bit(g), g.day()))
    g.press("a", 60); g.to_duel(); c = g.chip(); h = T.Game(chip=c); ok = h.until(lambda: h.page() == P_SAY, "", 60, 5); h.run(200); h.shot(); on(h); h.shot()
    check("switched off in the duel: said, and the same trial again", ok and h.on(P_TRIAL) and bit(h) == AT(1) and h.block()["playing"] == 0 and h.day() == 10, (ok, h.page(), h.block()))
    c = h.chip(); h = T.Game(chip=c); ok = h.until(lambda: h.on(P_TRIAL), "", 60, 5); check("switched off on the page: it is there again", ok and bit(h) == AT(1)); h.press("a", 60); check("  and goes on", h.to_duel() and h.block()["playing"] == 9 and bit(h) == AT(1))
    g = game(themed=LEGACY); n = g.cards(); g.map(); Q.page(g, P_QUESTS); [g.press("down", 12) for _ in range(3)]; g.press("a", 60); g.shot()
    for t in range(4): through(g, "won"); on(g)
    g.map(); check("passed a second time: no second reward, one day", bit(g) == LEGACY and g.cards() == n and g.block()["reward"] == 0 and g.day() == 11, (bit(g), g.cards() - n, g.day())); h.sheet("pharaoh_cut", 4)


def boundary():
    """Switched off at every state of the save between the last victory and the map."""
    g = game(themed=AT(3)); n = g.cards(); g.until(lambda: g.on(P_TRIAL), "", 60, 5); g.press("a", 60); g.end("won"); chips, last = [], None
    for _ in range(500):
        c = g.chip()
        if c != last: chips.append(c); last = c
        if calm(g) and g.block()["reward"] == 0 and bit(g) == LEGACY: break
        g.press("a", 2); g.run(5)
    out = []
    for c in chips: h = T.Game(chip=c); h.until(lambda: h.on(P_TRIAL) or calm(h) and h.block()["reward"] == 0, "a", 200, 10); out.append((bit(h), h.cards() - n))
    check(f"{len(chips)} states: all five cards with the victory, or the last trial still waits", set(out) <= {(LEGACY, 5), (AT(3), 0)} and out[-1] == (LEGACY, 5), out)


def title():
    from test_progress import progress, TITLES
    g2 = T.Game(3, blk=blk(victories=80, quest=(4, 4, 5), themed=LEGACY), more=T.record(**{**T.NOTHING_LEFT, "titles": 0, "titles_told": 0})); g2.until(lambda: g2.page() == P_NEWS, "", 60, 10); g2.run(20); g2.shot()
    t = progress(g2)["titles"]; got = {q["name"] for i, q in enumerate(TITLES) if t >> i & 1}; check("both titles come with it", {"Pharaoh's Chosen", "Pharaoh's Legacy"} <= got, got)
    g2 = T.Game(3, blk=blk(victories=80, quest=(4, 4, 5)), more=T.record(**{**T.NOTHING_LEFT, "titles": 0, "titles_told": 0})); g2.map(); t = progress(g2)["titles"]; got = {q["name"] for i, q in enumerate(TITLES) if t >> i & 1}; check("  and not before", not {"Pharaoh's Chosen", "Pharaoh's Legacy"} & got, got)


def back():
    """The golden card back: only with the victory over Atem; how it looks in a duel."""
    g = game(themed=0, points=9999); g.map(); Q.page(g, P_BACK); [g.press("down", 12) for _ in range(6)]; g.shot(); g.press("a", 40); check("not before, whatever the rank", g.block()["back"] == 0 and g.u8(T.CURSOR) == 6, (g.block()["back"], g.u8(T.CURSOR)))
    g = game(themed=LEGACY); g.map(); Q.page(g, P_BACK); [g.press("down", 12) for _ in range(6)]; g.press("a", 40); g.shot(); check("afterwards it can be chosen", g.block()["back"] == 6, g.block()["back"])
    h = T.Game(chip=g.chip()); h.map(); T.ordinary(h, "won") if 0 else h.until(h.dueling, "a", 300, 10); h.run(250); h.shot(); check("  and stays, in a duel too", h.block()["back"] == 6); h.sheet("pharaoh_back", 3)


def collection():
    """The Egyptian Gods as a collection: 500 DP and a pack, once, only with all three."""
    from test_progress import progress, tracks
    i = len(tracks()) - 1; none = dict(T.NOTHING_LEFT, paid=[255] * i + [0] + [255] * (63 - i), told=[255] * i + [0] + [255] * (63 - i))
    for miss in (0, 1158):
        def gods(q):
            for c in GODS_: struct.pack_into("<I", q, 8 + 4 * c, int(c != miss))
        g = T.Game(3, blk=blk(victories=80, quest=(4, 4, 5)), change=gods, more=T.record(**none)); ok = g.until(lambda: g.page() == P_NEWS, "", 60, 10); g.run(20); g.shot(); p = progress(g)["paid"][i]; dp = g.block()["dp"]
        check("two of three: nothing" if miss else "all three: said, 500 DP", (p, ok) == ((0, False) if miss else (1, True)) and dp == (0 if miss else 500), (p, ok, dp))
        if not miss: h = T.Game(chip=g.chip()); h.map(); check("  not twice", h.block()["dp"] == 500, h.block()["dp"])
    g.sheet("pharaoh_collection", 2)


def plays(t):
    import test_opponents as O
    g = game(themed=AT(t)); g.until(lambda: g.on(P_TRIAL), "", 60, 5); g.press("a", 60)
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, TRIALS[t]["name"])


PARTS = dict(opening=opening, whole=whole, ends=ends, cut=cut, boundary=boundary, title=title, collection=collection, back=back, **{f"trial_{t}": lambda t=t: plays(t) for t in range(4)})
if __name__ == "__main__":
    T.main(__doc__, PARTS)
