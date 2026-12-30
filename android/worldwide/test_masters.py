#!/usr/bin/env python3
"""Plays the Card Masters (masters.toml, hack/masters.c) in an emulator (mGBA): what counts, the call, the duel, its cards and title, the save.

usage: test_masters.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import collections, os, struct, tomllib
import test_wwe as T
from test_wwe import *
import test_city as Q, test_converge as V
from test_economy import blk
from test_converge import Duel, name_of, on_field, in_pile, points, learn, HAND
from test_others import hand, play, SET, SUMMON, ACTIVATE
from test_gods import named, computer_turn, reborn, small, field
from test_progress import chosen, record; T.NET = True             # DP without the 20 of each duel

ALL_ = tomllib.load(open(os.path.join(HERE, "masters.toml"), "rb"))["master"]; M = ALL_[0]
MAGICIAN = (789, 790, 791)                                          # one for each picture
CD, PG = 0x0202DC00, 0x0202DA00; PLAYED, WINS = CD + 86, CD + 88
P_MASTERS = 47                                                      # hack/city.c
PLACE = lambda n: SAVE + 8 + 4 * n
def owned(g, c): t = g.u32(PLACE(c)); return (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3)
def numbers(l): N = {name_of(n): n for n in range(1211, 0, -1)}; return [N[c] for c in l]
def with_card(n=789):                                               # one of the save's cards leaves the Main Deck, n takes its place
    def change(x):
        at = lambda c: struct.unpack_from("<I", x, 8 + 4 * c)[0]
        for m in MAGICIAN: struct.pack_into("<I", x, 8 + 4 * m, 0) if n else None
        old = next(c for c in range(1, 1087) if c not in MAGICIAN and at(c) >> 10 & 3)
        if n: struct.pack_into("<I", x, 8 + 4 * old, at(old) - (1 << 10) + 1); struct.pack_into("<I", x, 8 + 4 * n, 1 << 10)
    return change
def game(day=10, wins=5, told=1, won=0, card=789, more=None, **k):
    return T.Game(day, blk=blk(**{**dict(victories=30), **k}), change=with_card(card), more=record(card_wins=(wins,) + (0,) * 7, **(more or {})), events=dict(masters=won, masters_told=told))
def page(g): return Q.page(g, P_CITY) and (g.press("up", 12), g.press("a", 60), g.until(lambda: g.on(P_MASTERS), "", 20))[-1]
def calm(g): return g.mode() in ("day", "map")
def wins(g): return g.progress()["card_wins"][0]


def data():
    check("one name, three numbers: every picture of the Dark Magician", [n for n in range(1, 1212) if name_of(n) == M["card"]] == list(MAGICIAN))
    check("the reward: the five cards made for it, in his own deck", numbers(M["reward"]) == list(range(1160, 1165)) and set(M["reward"]) <= set(M["deck"]), M["reward"])


def counts():
    """What brings the card into play, and what does not."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); again = named("Monster Reborn")[0]; got = lambda: g.u8(PLAYED)
    d.case(hand=[a, 22]); play(d, 0, SUMMON); d.resolve(); check("another monster: not counted", got() == 0, got())
    for n in MAGICIAN:
        d.case([a, b], hand=[n, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, n); d.resolve(); g.run(100); check(f"Dark Magician, number {n}, Tribute Summoned: counted", got() == 1 and n in on_field(g, 0)[:5], (got(), on_field(g, 0)[:5]))
    g.shot(); d.case([a, b], hand=[789, 22]); check("only in the hand: not counted", got() == 0, got())
    d.case([], hand=[again, 22], grave=[789]); reborn(d); g.run(200); d.resolve(); check("brought back by Monster Reborn: counted", got() == 1 and 789 in on_field(g, 0)[:5], (got(), on_field(g, 0)[:5]))
    field(d, [a], [], hand=[22], their_hand=[again]); V.pile(g, 1, V.DECK, [again] * 20); V.pile(g, 0, V.GRAVE, []); V.pile(g, 1, V.GRAVE, [789]); computer_turn(d); f = on_field(g, 1)[:5]; check("the computer Summons one: not the player's", 789 in f and got() == 0, (f, got()))
    g.sheet("master_counts", 5)


def results():
    """Only a victory counts, and only once the game has saved the day."""
    for how, mark, want in (("won", 1, 3), ("won", 0, 2), ("lost", 1, 2), ("drawn", 1, 2)):
        g = game(wins=2, told=0); g.map(); g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel(); g.write(PLAYED, [mark]); g.end(how); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60)
        check(f"a duel of the campaign {how}, {'with' if mark else 'without'} the card: {want} of 5", wins(g) == want, g.progress()["card_wins"])
    g = game(wins=2, told=0); g.map(); g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel(); g.write(PLAYED, [1]); c = g.chip()
    h = T.Game(chip=c); h.map(); check("switched off in the duel: nothing counts", wins(h) == 2 and h.day() == 10, (wins(h), h.day()))
    g = game(wins=2, told=0, themed=1); g.map(); Q.page(g, P_CITY); [g.press("down", 12) for _ in range(8)]; g.press("a", 60); g.until(lambda: g.on(P_THEMED), "", 20); g.press("a", 60); ok = g.to_duel(); g.write(PLAYED, [1]); g.end("won"); g.until(lambda: calm(g)); g.map(); g.run(60)
    check("a themed duel won with the card counts too", ok and wins(g) == 3, wins(g))
    g = game(wins=250, told=1); g.map(); g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel(); g.write(PLAYED, [1]); g.end("won"); g.until(lambda: g.day() == 11, times=60); g.map(); g.run(60); check("it stops at 250", wins(g) == 250, wins(g))


def call():
    g = game(wins=0, told=0); g.map(); page(g); g.shot()
    g = game(wins=4, told=0); g.map(); g.run(60); check("4 victories: nobody calls", g.behind()["masters_told"] == 0); check("  the page opens and gives nothing away", page(g)); g.shot(); g.press("a", 60); check("  and no duel begins", g.on(P_MASTERS))
    g = game(wins=5, told=0); ok = g.until(lambda: g.page() == P_SAY, "", 200, 5); g.run(260); g.shot(); [(g.press("a", 90), g.shot()) for _ in range(2)]; c = g.chip(); there = g.until(lambda: g.on(P_MASTERS)); g.shot(); check("5 victories: Arkana speaks, then his invitation is shown", ok and there and g.u8(CURSOR) == 0)
    n = g.day(); g.press("b", 60); g.map(); check("  B: later. No day passes", g.day() == n and g.behind()["masters_told"] == 1, g.behind())
    for x in (c, g.chip()):
        g = T.Game(chip=x); said = g.until(lambda: g.page() == P_SAY or calm(g) and g.u8(0x030048B8) == 3, "a", 120, 5) and g.page() == P_SAY; check("switched off: he does not call twice", not said)
    ok = page(g); check("  the invitation waits in Battle City", ok); g.press("b", 60); check("  B: back to its line of the menu", g.on(P_CITY) and g.u8(CURSOR) == 14, g.u8(CURSOR)); g.shot(); g.sheet("master_call", 5)


def needs():
    """The card must be in the Main Deck."""
    def tried(g): page(g); g.shot(); g.press("a", 90); g.run(60); return not g.on(P_MASTERS)
    def only(where):
        def change(x):
            with_card(0)(x)
            for m in MAGICIAN: struct.pack_into("<I", x, 8 + 4 * m, 0)
            struct.pack_into("<I", x, 8 + 4 * 789, where)
        return change
    for name, where in (("not owned", 0), ("in the trunk only", 3), ("in the Side Deck only", 1 << 12)):
        g = T.Game(10, blk=blk(victories=30), change=only(where), more=record(card_wins=(5,) + (0,) * 7), events=dict(masters_told=1)); check(f"{name}: refused", not tried(g))
    for n in MAGICIAN: check(f"number {n} in the deck: the duel begins", tried(game(card=n)))
    g = game(); page(g); g.write(OURS + FIELDS["reward"][0], [1]); g.press("a", 90); check("another reward still owed: refused", g.on(P_MASTERS)); g.sheet("master_needs", 4)


def begin(**k): g = game(**k); page(g); g.press("a", 60); return g
def duel():
    want = collections.Counter(dict(zip(numbers(M["deck"]), M["deck"].values())))
    g = begin(); n = g.cards(); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); ok = g.to_duel(); g.shot()
    def has():
        piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
        return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
    check("the duel begins, with exactly the deck of masters.toml", ok and any(has() == want or g.run(20) for _ in range(12)), (has() - want, want - has()))
    c = g.chip(); h = T.Game(chip=c); h.map(); b = h.block(); check("  switched off in it: nothing given, no day passes, the invitation waits", b["reward"] == b["playing"] == 0 and h.day() == 10 and h.cards() == n and h.behind()["masters"] == 0 and page(h), b)
    for how in ("lost", "drawn"):
        g = begin(); g.end(how); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot(); g.until(lambda: calm(g)); g.map(); b = g.block()
        check(f"  {how}: the day passes, nothing else; it can be played again", g.day() == 11 and g.cards() == n and b["reward"] == 0 and b["dp"] == 0 and g.behind()["masters"] == 0 and page(g), (b, g.day()))
    g.sheet("master_duel", 4)


def reward():
    cards = numbers(M["reward"]); title = next(i for i, q in enumerate(tomllib.load(open(os.path.join(HERE, "progress.toml"), "rb"))["title"]) if "master" in q); free = T.ALL & ~(1 << title)
    g = begin(more=dict(titles=free, titles_told=free)); n, had = g.cards(), [owned(g, c) for c in cards]; g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(300); g.shot(); g.press("a", 90); g.shot(); g.press("a", 90); g.shot(); c = g.chip(); b = g.block()
    check("won: remembered, and the cards owed in the same save", b["reward"] == 1 and list(b["card"]) == cards and g.behind()["masters"] == 1 and g.day() == 11, (b, g.behind()))
    g.until(lambda: g.page() == P_GOT); g.run(90); g.shot(); a = g.chip(); news = g.until(lambda: g.on(P_NEWS), "a", 60); g.run(20); g.shot(); g.until(lambda: calm(g)); g.map(); end = g.chip(); p = g.progress()
    check("five cards, one of each", [owned(g, x) for x in cards] == [x + 1 for x in had] and g.cards() == n + 5, [owned(g, x) for x in cards]); check("the title is told and earned", news and p["titles"] >> title & 1, hex(p["titles"])); check("DP and points of a challenge", g.block()["dp"] > 0 and g.block()["points"] > 0, g.block())
    for name, x in (("before the cards", c), ("while they are shown", a), ("afterwards", end)):
        h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"switched off {name}: exactly once", [owned(h, x) for x in cards] == [x + 1 for x in had] and h.cards() == n + 5, h.cards() - n)
    page(h); h.shot(); h.press("b", 60); h.press("b", 60); g.pictures = g.pictures; g.sheet("master_reward", 4)


def again():
    cards = numbers(M["reward"])
    for own, want in (((3, 1, 3, 2, 3), (3, 2, 3, 3, 3)), ((3,) * 5, (3,) * 5)):
        g = game(won=1); g.map(); [g.write(PLACE(c), struct.pack("<I", k)) for c, k in zip(cards, own)]; page(g); g.shot(); g.press("a", 60); g.end("won"); g.until(lambda: calm(g)); g.map()
        check(f"a rematch with {own} copies: {want}", tuple(owned(g, c) for c in cards) == want and g.block()["reward"] == 0 and g.day() == 11, [owned(g, c) for c in cards])
    g.sheet("master_again", 4)


def plays():
    import test_opponents as O
    g = begin()
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, "Arkana")


def before():
    """A save of build 0.13, which knows none of this, goes on."""
    g = T.Game(10, blk=blk(victories=30, dp=777, themed=3), more=record(dict(duels=57, wins=31), 0, 0)); g.map(); g.run(60); b, p = g.block(), g.progress(); v = (b["dp"], b["themed"], b["victories"], p["total"][6], wins(g), g.behind()["masters_told"]); check("nothing is lost, nothing is counted yet, nobody calls", v[1:] == (3, 30, 57, 0, 0) and v[0] >= 777, v)


PARTS = dict(data=data, counts=counts, results=results, call=call, needs=needs, duel=duel, reward=reward, again=again, plays=plays, before=before)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
