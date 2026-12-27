#!/usr/bin/env python3
"""Plays "The Creator's Challenge" (masters.toml, the fifth Card Master) in an emulator (mGBA): what counts, the invitation, victory with its five cards, defeat, the way back.

usage: test_creator.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_masters as K, test_usurper as U
from test_masters import *
from test_masters import page as masters_page
from test_usurper import MAIN, SIDE_, deck_sound, to_campaign
from test_cup import deck_of, his, over

M = ALL_[4]; KINGDOM, DRAGON, SKULL, MAGE, WORLD, RYU_RAN = 1113, 801, 609, 1183, 612, 610; ULTIMATE = U.ULTIMATE
TOONS = (608, SKULL, RYU_RAN, 611, DRAGON, MAGE)                   # `data` checks them
def with_toons(where):
    """where: {number: word}; the Main Deck keeps its size. None of the save's own."""
    base = U.cards_in(dict(where))
    def change(x):
        for c in {*TOONS, KINGDOM, WORLD}:
            v = struct.unpack_from("<I", x, 8 + 4 * c)[0]; struct.pack_into("<I", x, 8 + 4 * c, 0)
            for _ in range(v >> 10 & 3):
                n = next(n for n in range(1, 1000) if n not in {*TOONS, KINGDOM, WORLD, *U.BLUE, U.ULTIMATE, U.TOON} and struct.unpack_from("<I", x, 8 + 4 * n)[0] == 0); struct.pack_into("<I", x, 8 + 4 * n, MAIN)
        base(x)
    return change
def game(where={SKULL: MAIN}, wins=5, told=16, won=0, day=10, **k): return T.Game(day, blk=blk(victories=30), change=with_toons(where), more=record(card_wins=(0, 0, 0, 0, wins) + (0,) * 3, **k), events=dict(masters=won, masters_told=told))
def page(g):
    ok = masters_page(g)
    for _ in range(4): g.press("down", 20)
    return ok and g.u8(CURSOR) == 4
def wins(g): return g.progress()["card_wins"][4]
def begin(**k): g = game(**k); ok = page(g); g.shot(); g.press("a", 60); return g if ok else None
PRIZE = sorted([1183, 1113, 610, 1184, 1185])


def data():
    check("the five cards of the proposal", sorted(numbers(M["reward"])) == PRIZE, M["reward"]); n = sum(M["deck"].values()); check("Pegasus's deck: 40 cards or more, all five in it", 40 <= n <= 60 and set(M["reward"]) <= set(M["deck"]), n)
    check("what counts: every Toon monster", sorted(numbers([M["card"], *M["also"]])) == sorted(TOONS), sorted(numbers([M["card"], *M["also"]])))
    of = lambda *l: sum(M["deck"].get(x, 0) for x in l); check("  his deck fits together", of("Toon World", "Toon Kingdom", "Toon Table of Contents") >= 6 and of("Comic Hand") >= 1, M["deck"])


def counts(part):
    cases = [("a Toon in the Main Deck, won", {SKULL: MAIN}, "won", 3), ("Blue-Eyes Toon Dragon", {DRAGON: MAIN}, "won", 3), ("Toon Dark Magician", {MAGE: MAIN}, "won", 3), ("Toon Kingdom alone: no monster", {KINGDOM: MAIN}, "won", 2), ("two of them: one victory", {SKULL: MAIN, MAGE: MAIN}, "won", 3),
             ("only in the trunk", {SKULL: 2}, "won", 2), ("only in the Side Deck", {SKULL: SIDE_}, "won", 2), ("none", {}, "won", 2), ("lost", {SKULL: MAIN}, "lost", 2), ("Toon World alone: no monster", {WORLD: MAIN}, "won", 2)]
    for name, where, how, want in cases[(part - 1) * 5:part * 5]:
        g = game(where, wins=2, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check(f"{name}: {want} of 5", wins(g) == want, g.progress()["card_wins"])


def call():
    g = game(wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.page() == P_SAY, "a", 60); g.run(200)
    for _ in range(12):
        if g.on(P_MASTERS): break
        g.shot(); g.press("a", 100); g.run(60)
    there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("the fifth victory: Pegasus speaks, then the invitation is shown", ok and there and g.u8(CURSOR) == 4, (ok, there, g.page(), g.u8(CURSOR), wins(g))); check("  remembered", g.behind()["masters_told"] == 16, g.behind())
    g.sheet("creator_call", 5)


def win():
    g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot(); want = his(M["deck"])
    check("Pegasus sits there with his own deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)), (deck_of(g) - want, want - deck_of(g)))
    inside = g.chip(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(10): g.shot(); g.press("a", 100); g.run(60)
    over(g); end = g.chip(); check("won: the five cards, the day has passed", [owned(g, x) for x in PRIZE] == [1] * 5 and g.cards() == n + 5 and g.behind()["masters"] == 16 and g.day() == 11, ([owned(g, x) for x in PRIZE], g.cards() - n, g.behind(), g.day()))
    for name, x in (("while he speaks", c), ("afterwards", end)): h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"  switched off {name}: exactly once", [owned(h, x) for x in PRIZE] == [1] * 5 and h.cards() == n + 5, (h.cards() - n, [owned(h, x) for x in PRIZE]))
    ok = page(h); h.shot(); h.press("a", 60); h.until(lambda: h.page() == P_SAY, "", 40); ok &= h.to_duel(); want = his(M["deck"]); check("a rematch at any time", ok and any(deck_of(h) == want or h.run(20) for _ in range(12)))
    g.pictures += h.pictures; g.sheet("creator_win", 5)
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


def lost():
    g = begin(); n = g.cards(); g.to_duel(); g.end("lost"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260)
    for _ in range(4): g.shot(); g.press("a", 100); g.run(60)
    over(g); check("lost: nothing is taken, the day has passed", g.cards() == n and owned(g, SKULL) == 1 and all(deck_sound(g)) and g.day() == 11 and g.behind()["masters"] == 0, (g.cards() - n, g.day()))
    ok = page(g); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); check("  again at once", ok and g.to_duel() and wins(g) == 5, wins(g))
    g = begin(); g.to_duel(); g.end("drawn"); over(g); check("drawn: nothing changes", g.cards() == n and g.day() == 11 and g.behind()["masters"] == 0, (g.behind(), g.day()))
    g.sheet("creator_lost", 5)


def again():
    g = begin(won=16); n = g.cards(); g.to_duel(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); over(g); check("a second victory: one more of each", [owned(g, x) for x in PRIZE] == [1] * 5 and g.cards() == n + 5, [owned(g, x) for x in PRIZE])
    g = game({}); page(g); g.shot(); g.press("a", 90); g.shot(); check("without a Toon monster in the deck: not yet", g.on(P_MASTERS))
    g = game({MAGE: MAIN}); page(g); g.press("a", 60); check("Toon Dark Magician is enough", g.until(lambda: g.page() == P_SAY, "", 40))
    g = game(wins=3, told=0); page(g); g.shot(); g.press("a", 90); check("three victories: not yet", g.on(P_MASTERS))
    g.sheet("creator_again", 4)


def plays(wait=0):
    import test_opponents as O
    g = begin(); g.run(wait)
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, "Pegasus")


PARTS = dict(data=data, counts_1=lambda: counts(1), counts_2=lambda: counts(2), call=call, win=win, power=power, lost=lost, again=again, plays=plays, plays_2=lambda: plays(37), plays_3=lambda: plays(101))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
