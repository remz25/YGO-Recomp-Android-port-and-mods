#!/usr/bin/env python3
"""Plays "The Shadow's Invitation" (masters.toml, the sixth Card Master) in an emulator (mGBA): what counts, the invitation, victory with its five cards, defeat, the way back.

usage: test_shadow.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_masters as K, test_usurper as U
from test_masters import *
from test_masters import page as masters_page
from test_usurper import MAIN, SIDE_, deck_sound, to_campaign
from test_cup import deck_of, his, over

M = ALL_[5]; SLIFER, OBELISK, RA = 1145, 1146, 1158; CHANT, SUN = 1188, 1190
GODS = (SLIFER, OBELISK, RA)                                       # `data` checks them
def with_gods(where):
    """where: {number: word}; the Main Deck keeps its size. None of the save's own."""
    base = U.cards_in(dict(where))
    def change(x):
        for c in {*GODS}:
            v = struct.unpack_from("<I", x, 8 + 4 * c)[0]; struct.pack_into("<I", x, 8 + 4 * c, 0)
            for _ in range(v >> 10 & 3):
                n = next(n for n in range(1, 1000) if n not in {*GODS, CHANT, SUN, *U.BLUE, U.ULTIMATE, U.TOON} and struct.unpack_from("<I", x, 8 + 4 * n)[0] == 0); struct.pack_into("<I", x, 8 + 4 * n, MAIN)
        base(x)
    return change
def game(where={SLIFER: MAIN}, wins=5, told=32, won=0, day=10, **k): return T.Game(day, blk=blk(victories=30), change=with_gods(where), more=record(card_wins=(0, 0, 0, 0, 0, wins) + (0,) * 2, **k), events=dict(masters=won, masters_told=told))
def page(g):
    ok = masters_page(g)
    for _ in range(5): g.press("down", 20)
    return ok and g.u8(CURSOR) == 5
def wins(g): return g.progress()["card_wins"][5]
def begin(**k): g = game(**k); ok = page(g); g.shot(); g.press("a", 60); return g if ok else None
P_RISE = 49                                                        # hack/city.c
PRIZE = list(range(1186, 1191))


def data():
    check("the five cards of the proposal", sorted(numbers(M["reward"])) == PRIZE, M["reward"]); n = sum(M["deck"].values()); check("Marik's deck: 40 cards, all five in it and Ra", n == 40 and set(M["reward"]) | {M["card"]} <= set(M["deck"]), n)
    check("what counts: the three Gods", sorted(numbers([M["card"], *M["also"]])) == sorted(GODS), sorted(numbers([M["card"], *M["also"]])))
    of = lambda *l: sum(M["deck"].get(x, 0) for x in l); check("  Ra once, and cards that find him", of("The Winged Dragon of Ra") == 1 and of("Ancient Chant", "The True Sun God") >= 4 and of("Reactor Slime") >= 2, M["deck"])


def counts(part):
    cases = [("Slifer in the Main Deck, won", {SLIFER: MAIN}, "won", 3), ("Obelisk", {OBELISK: MAIN}, "won", 3), ("Ra", {RA: MAIN}, "won", 3), ("all three: one victory", {SLIFER: MAIN, OBELISK: MAIN, RA: MAIN}, "won", 3), ("a card that only names Ra", {CHANT: MAIN}, "won", 2),
             ("only in the trunk", {SLIFER: 1}, "won", 2), ("only in the Side Deck", {RA: SIDE_}, "won", 2), ("none", {}, "won", 2), ("lost", {SLIFER: MAIN}, "lost", 2), ("The True Sun God alone", {SUN: MAIN}, "won", 2)]
    for name, where, how, want in cases[(part - 1) * 5:part * 5]:
        g = game(where, wins=2, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check(f"{name}: {want} of 5", wins(g) == want, g.progress()["card_wins"])


def call():
    g = game(wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.page() == P_SAY, "a", 60); g.run(200)
    for _ in range(12):
        if g.on(P_MASTERS): break
        g.shot(); g.press("a", 100); g.run(60)
    there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("the fifth victory: Marik speaks, then the invitation is shown", ok and there and g.u8(CURSOR) == 5, (ok, there, g.page(), g.u8(CURSOR), wins(g))); check("  remembered", g.behind()["masters_told"] == 32, g.behind())
    g.sheet("shadow_call", 5)


def win():
    g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot(); want = his(M["deck"])
    check("Marik sits there with his own deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)), (deck_of(g) - want, want - deck_of(g)))
    inside = g.chip(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(10): g.shot(); g.press("a", 100); g.run(60)
    over(g); end = g.chip(); check("won: the five cards, the day has passed", [owned(g, x) for x in PRIZE] == [1] * 5 and g.cards() == n + 5 and g.behind()["masters"] == 32 and g.day() == 11, ([owned(g, x) for x in PRIZE], g.cards() - n, g.behind(), g.day()))
    for name, x in (("while he speaks", c), ("afterwards", end)): h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"  switched off {name}: exactly once", [owned(h, x) for x in PRIZE] == [1] * 5 and h.cards() == n + 5, (h.cards() - n, [owned(h, x) for x in PRIZE]))
    ok = page(h); h.shot(); h.press("a", 60); h.until(lambda: h.page() == P_SAY, "", 40); ok &= h.to_duel(); want = his(M["deck"]); check("a rematch at any time", ok and any(deck_of(h) == want or h.run(20) for _ in range(12)))
    g.pictures += h.pictures; g.sheet("shadow_win", 5)
    h = T.Game(chip=inside); h.map(); check("switched off in the duel: nothing won, nothing lost", h.cards() == n and h.behind()["masters"] == 0, (h.behind(), h.cards() - n))


def power():
    """Switched off at many moments after the victory: always the five cards, each once."""
    g = begin(); n = g.cards(); g.to_duel(); g.end("won"); chips = []
    for i in range(60):
        c = g.chip()
        if not chips or c != chips[-1]: chips.append(c)
        g.press("a", 6) if i > 12 and i % 3 == 0 else g.run(20)
    over(g); chips.append(g.chip()); bad = []
    for k, x in enumerate(chips[-8:]):
        h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); r = ([owned(h, c) for c in PRIZE], h.cards() - n)
        if r not in (([1] * 5, 5), ([0] * 5, 0)) or (k and r[1] < last): bad.append((k, r))
        last = r[1]
    check(f"{len(chips)} different states of the save chip: all five or none", not bad and last == 5, bad)


def rise():
    """Ra's picture between Marik's last words and the duel"""
    g = begin(); g.until(lambda: g.page() == P_SAY, "", 40); g.until(lambda: g.page() == P_RISE, "a", 60, 5); g.run(24); g.shot(); n = 0
    while g.page() == P_RISE and n < 60: g.run(10); n += 1; g.shot() if n in (3, 6) else None
    check("Ra appears, and it goes on by itself", 5 <= n < 25, n); ok = g.to_duel(); want = his(M["deck"]); g.shot(); check("  then the duel, with his deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)))
    g = begin(); g.until(lambda: g.page() == P_SAY, "", 40); g.until(lambda: g.page() == P_RISE, "a", 60, 5); g.run(50); g.press("a", 6); g.run(30); check("  a key goes on at once", g.page() != P_RISE, g.page())
    x = begin(); x.until(lambda: x.page() == P_SAY, "", 40); x.until(lambda: x.page() == P_RISE, "a", 60, 5); x.run(30); h = T.Game(chip=x.chip()); h.map(); check("  switched off there: nothing won, nothing lost", h.behind()["masters"] == 0 and h.cards() == g.cards(), h.behind())
    g.pictures += x.pictures[-1:]; g.sheet("shadow_rise", 5)


def lost():
    g = begin(); n = g.cards(); g.to_duel(); g.end("lost"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260)
    for _ in range(4): g.shot(); g.press("a", 100); g.run(60)
    over(g); check("lost: nothing is taken, the day has passed", g.cards() == n and owned(g, SLIFER) == 1 and all(deck_sound(g)) and g.day() == 11 and g.behind()["masters"] == 0, (g.cards() - n, g.day()))
    ok = page(g); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); check("  again at once", ok and g.to_duel() and wins(g) == 5, wins(g))
    g = begin(); g.to_duel(); g.end("drawn"); over(g); check("drawn: nothing changes", g.cards() == n and g.day() == 11 and g.behind()["masters"] == 0, (g.behind(), g.day()))
    g.sheet("shadow_lost", 5)


def again():
    g = begin(won=32); n = g.cards(); g.to_duel(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); over(g); check("a second victory: one more of each", [owned(g, x) for x in PRIZE] == [1] * 5 and g.cards() == n + 5, [owned(g, x) for x in PRIZE])
    g = game({}); page(g); g.shot(); g.press("a", 90); g.shot(); check("without a God in the deck: not yet", g.on(P_MASTERS))
    g = game({OBELISK: MAIN}); page(g); g.press("a", 60); check("Obelisk is enough", g.until(lambda: g.page() == P_SAY, "", 40))
    g = game(wins=3, told=0); page(g); g.shot(); g.press("a", 90); check("three victories: not yet", g.on(P_MASTERS))
    g.sheet("shadow_again", 4)


def plays(wait=0):
    import test_opponents as O
    g = begin(); g.run(wait)
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, "Marik")


PARTS = dict(data=data, counts_1=lambda: counts(1), counts_2=lambda: counts(2), call=call, win=win, power=power, rise=rise, lost=lost, again=again, plays=plays, plays_2=lambda: plays(37), plays_3=lambda: plays(101))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
