#!/usr/bin/env python3
"""Plays "The Blue-Eyes Usurper" (masters.toml, the second Card Master) in an emulator (mGBA): what counts, the call, the warning, victory, defeat and what it takes, the way back.

usage: test_usurper.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct, tomllib, collections
import test_masters as K
from test_masters import *
from test_masters import page as masters_page

M = ALL_[1]; BLUE = (802, 803); ULTIMATE, TOON = 800, 801; P_STAKE = 48
MAIN, SIDE_, FUSE = 1 << 10, 1 << 12, 1 << 14
LISTS = ((10, 0x2008, 0x20C8), (12, 0x2080, 0x20CA), (14, 0x209E, 0x20CC))
def cards_in(where, more=lambda x: None):                           # where: {number: word}; the Main Deck keeps its size
    def change(x):
        at = lambda c: struct.unpack_from("<I", x, 8 + 4 * c)[0]; put = lambda c, v: struct.pack_into("<I", x, 8 + 4 * c, v)
        for c in (*BLUE, ULTIMATE, TOON): put(c, 0)
        need = sum(v >> 10 & 3 for v in where.values())
        for c in range(1, 1087):
            if c in where or c in (*BLUE, ULTIMATE, TOON): continue
            while need and at(c) >> 10 & 3: put(c, at(c) - MAIN + 1); need -= 1
        for c, v in where.items(): put(c, v)
        for shift, at_, n_ in LISTS:                                # the game's own list of each deck, and what is in the trunk
            l = [c for c in range(1, 1175) for _ in range(at(c) >> shift & 3)]; struct.pack_into(f"<{len(l)}H", x, at_, *l); struct.pack_into("<H", x, n_, len(l))
        struct.pack_into("<H", x, 0x20C6, sum(at(c) & 1023 for c in range(1, 1175)))
    return change
def game(where={802: MAIN}, wins=5, told=2, won=0, day=10, **k):
    return T.Game(day, blk=blk(victories=30), change=cards_in(where), more=record(card_wins=(0, wins) + (0,) * 6, **k), events=dict(masters=won, masters_told=told))
def page(g): ok = masters_page(g); g.press("down", 20); return ok and g.u8(CURSOR) == 1
def wins(g): return g.progress()["card_wins"][1]
def stake(g): page(g); g.press("a", 90); g.run(30); return g.on(P_STAKE)
def begin(**k): g = game(**k); ok = stake(g); g.shot(); g.press("a", 60); return g if ok else None
def deck_list(g, k=0): _, at, n = LISTS[k]; n = g.u16(SAVE + n); return struct.unpack(f"<{n}H", g.read(SAVE + at, 2 * n))
main_list = deck_list
def deck_sound(g):                                                  # the game's own lists and sums agree with each card's numbers
    w = [g.u32(PLACE(n)) for n in range(1, 1175)]
    return [collections.Counter(deck_list(g, k)) == collections.Counter({n: w[n - 1] >> s & 3 for n in range(1, 1175) if w[n - 1] >> s & 3}) for k, (s, _, _) in enumerate(LISTS)] + [g.u16(SAVE + 0x20C6) == sum(x & 1023 for x in w)]
def to_campaign(g): g.map(); g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel()


def data():
    check("the five cards are his, and in his own deck", numbers(M["reward"]) == list(range(1165, 1170)) and set(M["reward"]) <= set(M["deck"]), M["reward"])
    check("the script", M["opens"].startswith("YOU! I've been looking for you!") and M["lost"].endswith("ME! SETO KAIBA!"))


def counts():
    for name, where, how, mark, want in (("White Dragon in the Main Deck, won", {802: MAIN}, "won", 0, 3), ("the other picture", {803: MAIN}, "won", 0, 3), ("Ultimate Dragon in the Fusion Deck", {ULTIMATE: FUSE}, "won", 0, 3), ("both: one victory", {802: MAIN * 3, ULTIMATE: FUSE}, "won", 0, 3),
            ("only in the trunk", {802: 2}, "won", 0, 2), ("only in the Side Deck", {802: SIDE_}, "won", 0, 2), ("Toon Dragon", {TOON: MAIN}, "won", 0, 2), ("Ultimate Dragon came into play", {}, "won", 2, 3), ("lost", {802: MAIN}, "lost", 0, 2)):
        g = game(where, wins=2, told=0); to_campaign(g); g.write(PLAYED, [mark]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check(f"{name}: {want} of 5", wins(g) == want and g.progress()["card_wins"][0] == 0, g.progress()["card_wins"])


def call():
    g = game(wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.page() == P_SAY, "a", 60); g.run(200)
    for _ in range(9): g.shot(); g.press("a", 100); g.run(60)
    there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("the fifth victory: Kaiba speaks, then his invitation is shown", ok and there and g.u8(CURSOR) == 1, (ok, there, g.page(), wins(g))); check("  remembered", g.behind()["masters_told"] == 2, g.behind())
    g.press("a", 90); g.run(30); g.shot(); check("  A: first the warning", g.on(P_STAKE)); n, day = g.cards(), g.day(); g.press("b", 90); g.run(30); check("  B: back, nothing has happened", g.on(P_MASTERS) and g.u8(CURSOR) == 1 and g.cards() == n and g.day() == day, (g.page(), g.u8(CURSOR)))
    g = game({ULTIMATE: FUSE}, told=2); page(g); g.shot(); g.press("a", 90); check("without a White Dragon in the deck: not yet", g.on(P_MASTERS))
    g.sheet("usurper_call", 5)


def duel():
    want = collections.Counter(dict(zip(numbers(M["deck"]), M["deck"].values()))); g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot()
    def has():
        piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
        return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
    check("the duel begins, with exactly the deck of masters.toml", ok and any(has() == want or g.run(20) for _ in range(12)), (has() - want, want - has()))
    h = T.Game(chip=g.chip()); h.map(); check("  switched off in it: nothing taken, nothing given, he waits", h.cards() == n and h.day() == 10 and h.behind()["masters"] == 0 and page(h) and owned(h, 802) == 1, (h.cards(), n))
    g = begin(); g.end("drawn"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.until(lambda: calm(g)); g.map(); check("drawn: the day passes, nothing is taken; it can be played again", g.day() == 11 and g.cards() == n and owned(g, 802) == 1 and page(g))
    g.sheet("usurper_duel", 4)


def loses():
    full = {802: MAIN * 2 + SIDE_ + 3, 803: MAIN + 1, ULTIMATE: FUSE + 2, TOON: MAIN + 1}
    g = begin(where=full); n, d = g.cards(), len(main_list(g)); others = [owned(g, c) for c in range(1, 1175) if c not in BLUE]; check("before: 8 copies, and the deck is sound", owned(g, 802) + owned(g, 803) == 8 and all(deck_sound(g)), (owned(g, 802), owned(g, 803), deck_sound(g)))
    g.end("lost"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(5): g.shot(); g.press("a", 100); g.run(60)
    g.until(lambda: calm(g)); g.map(); g.run(60); end = g.chip()
    check("lost: every copy is gone, deck, Side Deck and trunk", all(g.u32(PLACE(x)) & 0xFFFF == 0 for x in BLUE), [hex(g.u32(PLACE(x))) for x in BLUE]); check("  every other card is untouched, the Ultimate and the Toon Dragon too", [owned(g, x) for x in range(1, 1175) if x not in BLUE] == others and g.cards() == n - 8, (g.cards(), n))
    check("  the deck is three cards smaller, and the game's own list agrees", len(main_list(g)) == d - 3 and all(deck_sound(g)), (len(main_list(g)), d, deck_sound(g))); check("  the day has passed; he has to be called again", g.day() == 11 and wins(g) == 0 and g.behind()["masters_told"] & 2 == 0 and g.behind()["masters"] == 0, (g.day(), wins(g), g.behind()))
    page(g); g.shot(); g.press("a", 60); check("  no duel from the page now", g.on(P_MASTERS))
    for name, x in (("while he speaks", c), ("afterwards", end)):
        h = T.Game(chip=x); h.map(); h.run(60); check(f"  switched off {name}: gone all the same, once", owned(h, 802) + owned(h, 803) == 0 and h.cards() == n - 8 and h.day() == 11 and all(deck_sound(h)) and wins(h) == 0, (h.cards(), n, h.day(), wins(h)))
    g.sheet("usurper_lost", 5)


def back():
    """After a defeat: a dragon again, five more victories, and he calls again."""
    g = game({802: MAIN}, wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.on(P_MASTERS), "a", 60, 90); check("the call after five more victories", ok and g.behind()["masters_told"] == 2 and wins(g) == 5, (g.page(), wins(g)))
    g = begin(where={802: MAIN}); g.end("lost"); g.until(lambda: calm(g), "a", 60, 60); g.map(); g.run(60); chip = g.chip()
    h = T.Game(chip=chip); to_campaign(h); h.write(PLAYED, [0]); h.end("won"); h.until(lambda: h.day() == 12, times=60); h.map(); h.run(60); check("  a victory without the dragon does not count towards it", wins(h) == 0, wins(h))


def reward():
    cards = numbers(M["reward"]); titles = tomllib.load(open(os.path.join(HERE, "progress.toml"), "rb"))["title"]
    g = begin(); n = g.cards(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(5): g.shot(); g.press("a", 100); g.run(60)
    g.until(lambda: g.page() == P_GOT); g.run(90); g.shot(); a = g.chip(); g.until(lambda: calm(g), "a", 60); g.map(); g.run(60); end = g.chip()
    check("won: five cards, one of each, and the dragon stays", [owned(g, x) for x in cards] == [1] * 5 and g.cards() == n + 5 and owned(g, 802) == 1, ([owned(g, x) for x in cards], g.cards(), n)); check("  remembered; the day has passed", g.behind()["masters"] == 2 and g.day() == 11, (g.behind(), g.day()))
    for name, x in (("while he speaks", c), ("while the cards are shown", a), ("afterwards", end)):
        h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"  switched off {name}: exactly once", [owned(h, x) for x in cards] == [1] * 5 and h.cards() == n + 5, h.cards() - n)
    ok = page(h); h.shot(); h.press("a", 90); check("  it is over for good: no second duel", ok and h.on(P_MASTERS)); g.pictures += h.pictures; g.sheet("usurper_reward", 5)


def plays():
    import test_opponents as O
    g = begin()
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, "Kaiba")


def small_deck():
    """Fewer than 40 cards after the defeat: what the campaign does, and how one gets out of it."""
    g = begin(where={802: MAIN * 3}); g.end("lost"); g.until(lambda: calm(g), "a", 60, 60); g.map(); g.run(60); n = len(main_list(g)); g.shot(); check("37 cards", n == 37, n)
    for _ in range(12): g.press("a", 60); g.run(30); g.shot()
    check("  the referee sends the player away, no duel and no day", not g.dueling() and calm(g) and g.day() == 11, (g.mode(), g.day()))
    g.sheet("usurper_small", 5)


PARTS = dict(small=small_deck, data=data, counts=counts, call=call, duel=duel, loses=loses, back=back, reward=reward, plays=plays)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
