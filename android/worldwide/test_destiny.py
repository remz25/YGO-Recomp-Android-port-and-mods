#!/usr/bin/env python3
"""Plays "Destiny's Meeting" (masters.toml, the seventh Card Master) in an emulator (mGBA): what counts, the invitation, victory with its six cards, defeat, the way back.

usage: test_destiny.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_masters as K, test_usurper as U
from test_masters import *
from test_masters import page as masters_page
from test_usurper import MAIN, SIDE_, deck_sound, to_campaign
from test_cup import deck_of, his, over

M = ALL_[6]; BOARD, NECRO, CURSE = 68, 503, 1194; MASTERY, SANCTUARY = 1191, 1193
COUNT = (BOARD, NECRO, CURSE)                                       # `data` checks them
def with_cards(where):
    """where: {number: word}; the Main Deck keeps its size. None of the save's own."""
    base = U.cards_in(dict(where))
    def change(x):
        for c in {*COUNT}:
            v = struct.unpack_from("<I", x, 8 + 4 * c)[0]; struct.pack_into("<I", x, 8 + 4 * c, 0)
            for _ in range(v >> 10 & 3):
                n = next(n for n in range(1, 1000) if n not in {*COUNT, MASTERY, SANCTUARY, *U.BLUE, U.ULTIMATE, U.TOON} and struct.unpack_from("<I", x, 8 + 4 * n)[0] == 0); struct.pack_into("<I", x, 8 + 4 * n, MAIN)
        base(x)
    return change
def game(where={BOARD: MAIN}, wins=5, told=64, won=0, day=10, **k): return T.Game(day, blk=blk(victories=30), change=with_cards(where), more=record(card_wins=(0,) * 6 + (wins, 0), **k), events=dict(masters=won, masters_told=told))
def page(g):
    ok = masters_page(g)
    for _ in range(6): g.press("down", 20)
    return ok and g.u8(CURSOR) == 6
def wins(g): return g.progress()["card_wins"][6]
def begin(**k): g = game(**k); ok = page(g); g.shot(); g.press("a", 60); return g if ok else None
P_RISE = 49                                                        # hack/city.c
PRIZE = list(range(1191, 1197))


def data():
    check("the six cards of the proposal", sorted(numbers(M["reward"])) == PRIZE, M["reward"]); n = sum(M["deck"].values()); check("Bakura's deck: 40 cards, all six in it, Destiny Board and Dark Necrofear", n == 40 and set(M["reward"]) | {M["card"]} <= set(M["deck"]), n)
    check("what counts: Destiny Board, Dark Necrofear, Curse Necrofear", sorted(numbers([M["card"], *M["also"]])) == sorted(COUNT), sorted(numbers([M["card"], *M["also"]])))
    of = lambda *l: sum(M["deck"].get(x, 0) for x in l); check("  Destiny Board with one of each message, and cards that find it", of("Destiny Board") >= 2 and all(of(f'Spirit Message "{x}"') == 1 for x in "INAL") and of("Dark Spirit's Mastery") == 3 and of("Dark Sanctuary") >= 2, M["deck"])


def counts(part):
    cases = [("Destiny Board in the Main Deck, won", {BOARD: MAIN}, "won", 3), ("Dark Necrofear", {NECRO: MAIN}, "won", 3), ("Curse Necrofear", {CURSE: MAIN}, "won", 3), ("all three: one victory", {BOARD: MAIN, NECRO: MAIN, CURSE: MAIN}, "won", 3), ("a card that only names it", {MASTERY: MAIN}, "won", 2),
             ("only in the trunk", {BOARD: 1}, "won", 2), ("only in the Side Deck", {CURSE: SIDE_}, "won", 2), ("none", {}, "won", 2), ("lost", {BOARD: MAIN}, "lost", 2), ("Dark Sanctuary alone", {SANCTUARY: MAIN}, "won", 2)]
    for name, where, how, want in cases[(part - 1) * 5:part * 5]:
        g = game(where, wins=2, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check(f"{name}: {want} of 5", wins(g) == want, g.progress()["card_wins"])


def call():
    g = game(wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.page() == P_SAY, "a", 60); g.run(200)
    for _ in range(12):
        if g.on(P_MASTERS): break
        g.shot(); g.press("a", 100); g.run(60)
    there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("the fifth victory: Bakura speaks, then the invitation is shown", ok and there and g.u8(CURSOR) == 6, (ok, there, g.page(), g.u8(CURSOR), wins(g))); check("  remembered", g.behind()["masters_told"] == 64, g.behind())
    g.sheet("destiny_call", 5)


def win():
    g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot(); want = his(M["deck"])
    check("Bakura sits there with his own deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)), (deck_of(g) - want, want - deck_of(g)))
    inside = g.chip(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(10): g.shot(); g.press("a", 100); g.run(60)
    over(g); end = g.chip(); check("won: the six cards, the day has passed", [owned(g, x) for x in PRIZE] == [1] * 6 and g.cards() == n + 6 and g.behind()["masters"] == 64 and g.day() == 11, ([owned(g, x) for x in PRIZE], g.cards() - n, g.behind(), g.day()))
    for name, x in (("while he speaks", c), ("afterwards", end)): h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"  switched off {name}: exactly once", [owned(h, x) for x in PRIZE] == [1] * 6 and h.cards() == n + 6, (h.cards() - n, [owned(h, x) for x in PRIZE]))
    ok = page(h); h.shot(); h.press("a", 60); h.until(lambda: h.page() == P_SAY, "", 40); ok &= h.to_duel(); want = his(M["deck"]); check("a rematch at any time", ok and any(deck_of(h) == want or h.run(20) for _ in range(12)))
    g.pictures += h.pictures; g.sheet("destiny_win", 5)
    h = T.Game(chip=inside); h.map(); check("switched off in the duel: nothing won, nothing lost", h.cards() == n and h.behind()["masters"] == 0, (h.behind(), h.cards() - n))


def power():
    """Switched off at many moments after the victory: always the six cards, each once."""
    g = begin(); n = g.cards(); g.to_duel(); g.end("won"); chips = []
    for i in range(60):
        c = g.chip()
        if not chips or c != chips[-1]: chips.append(c)
        g.press("a", 6) if i > 12 and i % 3 == 0 else g.run(20)
    over(g); chips.append(g.chip()); bad = []
    for k, x in enumerate(chips[-8:]):
        h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); r = ([owned(h, c) for c in PRIZE], h.cards() - n)
        if r not in (([1] * 6, 6), ([0] * 6, 0)) or (k and r[1] < last): bad.append((k, r))
        last = r[1]
    check(f"{len(chips)} different states of the save chip: all six or none", not bad and last == 6, bad)


def rise():
    """The Millennium Ring between Bakura's last words and the duel"""
    g = begin(); g.until(lambda: g.page() == P_SAY, "", 40); g.until(lambda: g.page() == P_RISE, "a", 60, 5); g.run(24); g.shot(); n = 0
    while g.page() == P_RISE and n < 60: g.run(10); n += 1; g.shot() if n in (3, 6) else None
    check("the Ring glows, and it goes on by itself", 5 <= n < 25, n); ok = g.to_duel(); want = his(M["deck"]); g.shot(); check("  then the duel, with his deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)))
    g = begin(); g.until(lambda: g.page() == P_SAY, "", 40); g.until(lambda: g.page() == P_RISE, "a", 60, 5); g.run(50); g.press("a", 6); g.run(30); check("  a key goes on at once", g.page() != P_RISE, g.page())
    x = begin(); x.until(lambda: x.page() == P_SAY, "", 40); x.until(lambda: x.page() == P_RISE, "a", 60, 5); x.run(30); h = T.Game(chip=x.chip()); h.map(); check("  switched off there: nothing won, nothing lost", h.behind()["masters"] == 0 and h.cards() == g.cards(), h.behind())
    g.pictures += x.pictures[-1:]; g.sheet("destiny_rise", 5)


def lost():
    g = begin(); n = g.cards(); g.to_duel(); g.end("lost"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260)
    for _ in range(4): g.shot(); g.press("a", 100); g.run(60)
    over(g); check("lost: nothing is taken, the day has passed", g.cards() == n and owned(g, BOARD) == 1 and all(deck_sound(g)) and g.day() == 11 and g.behind()["masters"] == 0, (g.cards() - n, g.day()))
    ok = page(g); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); check("  again at once", ok and g.to_duel() and wins(g) == 5, wins(g))
    g = begin(); g.to_duel(); g.end("drawn"); over(g); check("drawn: nothing changes", g.cards() == n and g.day() == 11 and g.behind()["masters"] == 0, (g.behind(), g.day()))
    g.sheet("destiny_lost", 5)


def again():
    g = begin(won=64); n = g.cards(); g.to_duel(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); over(g); check("a second victory: one more of each", [owned(g, x) for x in PRIZE] == [1] * 6 and g.cards() == n + 6, [owned(g, x) for x in PRIZE])
    g = game({}); page(g); g.shot(); g.press("a", 90); g.shot(); check("without one of them in the deck: not yet", g.on(P_MASTERS))
    g = game({NECRO: MAIN}); page(g); g.press("a", 60); check("Dark Necrofear is enough", g.until(lambda: g.page() == P_SAY, "", 40))
    g = game(wins=3, told=0); page(g); g.shot(); g.press("a", 90); check("three victories: not yet", g.on(P_MASTERS))
    g.sheet("destiny_again", 4)


def plays(wait=0):
    import test_opponents as O
    g = begin(); g.run(wait)
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, "Bakura"); f = [V.name_of(c)[-2] for c in V.on_field(g, 1) if 364 <= c <= 367]
    if V.points(g, 0): check("  not by Life Points: F I N A L", g.u8(0x030048B0) >> 6 and sorted(f) == sorted("INAL") and BOARD in V.on_field(g, 1), (V.on_field(g, 1), V.points(g, 0)))


PARTS = dict(data=data, counts_1=lambda: counts(1), counts_2=lambda: counts(2), call=call, win=win, power=power, rise=rise, lost=lost, again=again, plays=plays, plays_2=lambda: plays(37), plays_3=lambda: plays(101))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
