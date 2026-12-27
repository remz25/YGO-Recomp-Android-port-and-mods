#!/usr/bin/env python3
"""Plays "The Red-Eyes Cup" (masters.toml, the third Card Master) in an emulator (mGBA): what counts, the invitation, the semi-final, the final, victory, defeat, the way back.

usage: test_cup.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct, tomllib, collections
import test_masters as K, test_usurper as U
from test_masters import *
from test_masters import page as masters_page
from test_usurper import MAIN, SIDE_, FUSE, deck_sound, to_campaign

M = ALL_[2]; RED, METAL_RED = 1061, 1062
JOEY, REX = "Joey Wheeler", "Rex Raptor"
def with_red(where):
    """where: {number: word} for the two dragons; the Main Deck keeps its size."""
    base = U.cards_in({k: v for k, v in where.items()})
    def change(x):
        for c in (RED, METAL_RED):                                  # none of the save's own, before cards_in counts
            v = struct.unpack_from("<I", x, 8 + 4 * c)[0]; struct.pack_into("<I", x, 8 + 4 * c, 0)
            for _ in range(v >> 10 & 3):
                n = next(n for n in range(1, 1000) if n not in U.BLUE + (U.ULTIMATE, U.TOON) and struct.unpack_from("<I", x, 8 + 4 * n)[0] == 0); struct.pack_into("<I", x, 8 + 4 * n, MAIN)
        base(x)
    return change
def game(where={RED: MAIN}, wins=5, told=4, won=0, final=0, day=10, **k):
    return T.Game(day, blk=blk(victories=30), change=with_red(where), more=record(card_wins=(0, 0, wins) + (0,) * 5, **k), events=dict(masters=won, masters_told=told, finals=final))
def page(g):
    ok = masters_page(g)
    for _ in range(2): g.press("down", 20)
    return ok and g.u8(CURSOR) == 2
def wins(g): return g.progress()["card_wins"][2]
def begin(**k): g = game(**k); ok = page(g); g.shot(); g.press("a", 60); return g if ok else None
def finals(g): return g.behind()["finals"]
def deck_of(g):
    piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
    return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
def his(d): return collections.Counter(dict(zip(numbers(d), d.values())))
def over(g): g.until(lambda: calm(g), "a", 60, 60); g.map(); g.run(60)


def data():
    check("the five cards are his, and in his own deck", numbers(M["reward"]) == list(range(1170, 1175)) and set(M["reward"]) <= set(M["deck"]), M["reward"])
    for who, d in (("Joey", M["deck"]), ("Rex", M["semi"]["deck"])): n = sum(d.values()); check(f"{who}: 40 cards or more", 40 <= n <= 60, n)
    luck = {"Graceful Dice", "Skull Dice", "Time Wizard", "Fairy Box", "Gamble"}; gear = {"Axe of Despair", "Dragon Treasure", "Black Pendant", "Mage Power", "Black Metal Dragon"}; draw = {"Pot of Greed", "Graceful Charity", "Jar of Greed", "Upstart Goblin"}
    check("Joey's deck: Red-Eyes, luck, equips and draws", all(x <= set(M["deck"]) for x in (luck, gear, draw)) and M["deck"]["Red-Eyes B. Dragon"] == 3)


def counts():
    for name, where, how, want in (("Red-Eyes in the Main Deck, won", {RED: MAIN}, "won", 3), ("Red-Eyes Black Metal Dragon", {METAL_RED: MAIN}, "won", 3), ("both: one victory", {RED: MAIN, METAL_RED: MAIN}, "won", 3),
            ("only in the trunk", {RED: 2}, "won", 2), ("only in the Side Deck", {RED: SIDE_}, "won", 2), ("none", {}, "won", 2), ("lost", {RED: MAIN}, "lost", 2)):
        g = game(where, wins=2, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check(f"{name}: {want} of 5", wins(g) == want and g.progress()["card_wins"][:2] == (0, 0) or wins(g) == want and list(g.progress()["card_wins"][:2]) == [0, 0], g.progress()["card_wins"])


def call():
    g = game(wins=4, told=0); to_campaign(g); g.write(PLAYED, [0]); g.end("won"); ok = g.until(lambda: g.page() == P_SAY, "a", 60); g.run(200)
    for _ in range(12):
        if g.on(P_MASTERS): break
        g.shot(); g.press("a", 100); g.run(60)
    there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("the fifth victory: Joey speaks, then the invitation is shown", ok and there and g.u8(CURSOR) == 2, (ok, there, g.page(), g.u8(CURSOR), wins(g))); check("  remembered", g.behind()["masters_told"] == 4, g.behind())
    g.sheet("cup_call", 5)


def rounds():
    """Semi-final, final: who sits there, with which deck; nothing is taken, the five cards come once, then all again."""
    g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot(); want = his(M["semi"]["deck"])
    check("first the semi-final: Rex Raptor with his own deck", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)), (deck_of(g) - want, want - deck_of(g)))
    g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip(); g.shot(); over(g); end = g.chip()
    check("  won: the final is next, no cards yet, the day has passed", finals(g) == 4 and g.cards() == n and g.day() == 11 and g.behind()["masters"] == 0, (g.behind(), g.cards(), n, g.day()))
    h = T.Game(chip=c); h.map(); h.run(60); check("  switched off while he speaks: the same", finals(h) == 4 and h.day() == 11 and h.cards() == n, (h.behind(), h.day()))
    g = T.Game(chip=end); g.map(); ok = page(g); g.shot(); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok &= g.to_duel(); g.shot(); want = his(M["deck"])
    check("then the final: Joey Wheeler with his", ok and any(deck_of(g) == want or g.run(20) for _ in range(12)), (deck_of(g) - want, want - deck_of(g)))
    inside = g.chip()
    g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); c = g.chip()
    for _ in range(6): g.shot(); g.press("a", 100); g.run(60)
    over(g); end = g.chip(); cards = numbers(M["reward"])
    check("  won: the five Red-Eyes cards", [owned(g, x) for x in cards] == [1] * 5 and g.cards() == n + 5 and g.behind()["masters"] == 4 and finals(g) == 0 and g.day() == 12, ([owned(g, x) for x in cards], g.behind(), g.day()))
    for name, x in (("while he speaks", c), ("afterwards", end)): h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"  switched off {name}: exactly once", [owned(h, x) for x in cards] == [1] * 5 and h.cards() == n + 5, h.cards() - n)
    ok = page(h); h.shot(); h.press("a", 60); h.until(lambda: h.page() == P_SAY, "", 40); ok &= h.to_duel(); want = his(M["semi"]["deck"]); check("once more: from the semi-final again", ok and any(deck_of(h) == want or h.run(20) for _ in range(12)))
    g.pictures += h.pictures; g.sheet("cup_rounds", 5)
    h = T.Game(chip=inside); h.map(); check("switched off in the final: still in it", finals(h) == 4 and h.day() == 11 and h.cards() == n, (h.behind(), h.day()))


def lost():
    for name, final in (("semi-final", 0), ("final", 4)):
        g = begin(final=final); n, w = g.cards(), owned(g, RED); g.to_duel(); g.end("lost"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(260); g.shot(); over(g)
        check(f"{name} lost: nothing is taken, the day has passed", g.cards() == n and owned(g, RED) == w == 1 and all(deck_sound(g)) and g.day() == 11, (g.cards(), n, g.day()))
        ok = page(g); g.shot(); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); ok &= g.to_duel(); want = his(M["semi"]["deck"])
        check("  again from round 1, at once and without a new invitation", ok and finals(g) == 0 and wins(g) == 5 and any(deck_of(g) == want or g.run(20) for _ in range(12)), (g.behind(), wins(g)))
    for name, final in (("semi-final", 0), ("final", 4)):
        g = begin(final=final); g.to_duel(); g.end("drawn"); over(g); check(f"{name} drawn: the same round again", finals(g) == final and g.day() == 11, (g.behind(), g.day()))
    g.sheet("cup_lost", 5)


def again():
    """After the first victory: one more of each card below three."""
    g = begin(won=4, final=4); cards = numbers(M["reward"]); n = g.cards(); g.to_duel(); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); over(g); check("a second victory: one more of each", [owned(g, x) for x in cards] == [1] * 5 and g.cards() == n + 5 and finals(g) == 0, ([owned(g, x) for x in cards], g.behind()))
    g = game({}, final=0); page(g); g.shot(); g.press("a", 90); check("without a Red-Eyes in the deck: not yet", g.on(P_MASTERS))
    g = game(wins=3, told=0); page(g); g.shot(); g.press("a", 90); check("three victories: not yet", g.on(P_MASTERS))
    g.sheet("cup_again", 4)


def plays(wait=0, final=4, who="Joey"):
    import test_opponents as O
    g = begin(final=final); g.run(wait)                             # another moment, another duel
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, who)


PARTS = dict(data=data, counts=counts, call=call, rounds=rounds, lost=lost, again=again, plays=plays, plays_2=lambda: plays(37), plays_3=lambda: plays(101), plays_rex=lambda: plays(0, 0, "Rex"))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
