#!/usr/bin/env python3
"""The Nameless Duelist (rival.toml, hack/rival.c) in an emulator (mGBA): when he comes, what he says and plays, what it brings, the save.
usage: test_rival.py <finished .gba> <saved game> [parts] [--pictures folder]        parts: see PARTS at the end"""
import collections, os, struct, sys, tomllib
import test_wwe as T
from test_quests import name_of
from test_wwe import *
from test_masters import numbers
from test_progress import record
from test_economy import blk
R = tomllib.load(open(os.path.join(T.HERE, "rival.toml"), "rb")); S_ = R["stage"]; DECKS = R["deck"]
RIVAL = 13                                                          # playing, hack/wwe.c
MAP = 0x0201F8B0; DRAWN = 0x0202D431                               # which deck, hack/events.h


def game(duels=5, at=0, stage=0, day=3, **k):
    return T.Game(day, blk=blk(**{**dict(victories=30), **k}), more=record(total=(0,) * 6 + (duels, duels) + (0,) * 8), events=dict(rival_at=at, rival=stage))
def kinds(g): a = g.u8(MAP + 0xAB4) & 15; return [g.u8(MAP + 0xABA + 8 * a - 1 + i) for i in range(1, 4)]
def pick(g, want):
    """To the choice of that kind at a place that has one, and A. -> is there one?"""
    for way in ("", "right", "down", "up", "left"):
        if way: g.press("b", 40); g.press(way, 40)
        g.press("a", 60); a = kinds(g)
        if want in a: break
    else: return False
    g.until(lambda: (g.u8(MAP + 0xB29) & 7) == a.index(want) + 1, "down", 4, 20); g.shot(); g.press("a", 40); return True
def meets(g): return g.until(lambda: g.block()["playing"] == RIVAL, "", 6, 20)
def into(g):                                                        # through what he says, into the duel
    g.run(60); g.shot(); return g.until(g.dueling, "a", 200, 12)


def comes():
    for duels, at, want in ((4, 0, 0), (5, 0, 1), (9, 5, 0), (10, 5, 1), (4, 5, 0), (200, 0, 1)):
        g = game(duels, at); g.map(); ok = pick(g, 2); check(f"{duels} duels, last met at {at}: {'he comes' if want else 'an ordinary passer-by'}", ok and bool(meets(g)) == bool(want), (ok, g.block()["playing"], kinds(g)))
        if want and at: g.run(150); g.shot()
    g = game(5); g.map(); ok = pick(g, 1); check("a duelist chosen: the duelist, not him", ok and not meets(g), (ok, g.block()["playing"]))
    g.sheet("rival_comes", 4)


def pool_(): return numbers(R["pool"])
def drawn(g): return g.u8(DRAWN)
def with_deck(i, stage=0):                                          # he is met with deck i
    g = game(5, stage=stage); g.map(); pick(g, 2); meets(g); g.write(DRAWN, [i]); return g
def decks():
    """Each of the five decks: the duel begins with exactly the cards of rival.toml, those above the limits too, and his picture stands there."""
    for i, q in enumerate(DECKS):
        g = with_deck(i, i); g.run(260); g.shot(); ok = into(g); names = collections.Counter(q["cards"])
        def has():
            piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
            return collections.Counter(name_of(x & 0x7FF) for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
        check(f"{q['name']}: the duel begins with exactly his deck", ok and any(has() == names or g.run(20) for _ in range(12)), (has() - names, names - has())); g.shot()
    g.sheet("rival_decks", 4)


def after(g, n): return g.until(lambda: (g.behind() or {}).get("rival_at") == n, "", 60, 20)          # the save has the result
def won(stages):
    for i in stages:
        q = S_[i] if i < 5 else None; g = game(7, at=1, stage=i, dp=100); g.map(); n = g.day(); pick(g, 2); check(f"stage {i + 1}: he comes", into(g))
        g.end("won"); check("  not again before five more duels", after(g, 8), g.behind()); b, m = g.block(), g.behind(); want = [c for c in b["card"] if c]; more = q["dp"] if q else R["again"]
        check("  the next stage, three different cards of his fifteen, his DP", m["rival"] == min(i + 1, 5) and len(set(want)) == len(want) == 3 and set(want) <= set(pool_()) and b["dp"] == 100 + more, (m["rival"], b["card"], want, b["dp"]))
        g.run(300); g.shot(); has = [g.u32(T.SAVE + 8 + 4 * c) & 1023 for c in want]
        for k in range(40):
            if g.on(P_PACK): g.run(60); g.shot(); break
            g.press("a", 20)
        g.map(); g.shot(); check("  one day has passed", g.day() == n + 1 and g.block()["reward"] == 0, (g.day(), n, g.block()["reward"]))
        p = g.progress(); check("  the duel counts, he is nobody in the records", p["total"][6] == 8 and not p["met"], (p["total"][6], p["met"]))
        if want: check("  the cards are there, one each", [g.u32(T.SAVE + 8 + 4 * c) & 1023 for c in want] == [x + 1 for x in has], has)
    g.sheet(f"rival_won{stages[0]}", 5)


def chance():
    """Which deck: over many meetings each one about equally often, and the save keeps it."""
    seen = collections.Counter(); g = game(5); g.map(); state = g.save_state() if hasattr(g, "save_state") else None
    from test_converge import save, load
    point = save(g)
    for i in range(100):
        load(g, point); g.run(i * 7 % 97 + i // 10); pick_fast(g); seen[drawn(g) % 5] += 1
    print("   ", dict(seen)); check("100 meetings: every deck comes, none far more often than another", len(seen) == 5 and min(seen.values()) >= 9 and max(seen.values()) <= 34, dict(seen))
def pick_fast(g):
    pick(g, 2); g.until(lambda: g.block()["playing"] == RIVAL, "", 12, 5)


def pool():
    """The cards: always the ones there are the fewest of."""
    POOL = pool_(); few = POOL[4], POOL[9], POOL[14]
    g = game(7, at=1, stage=5); g.map(); g.until(lambda: g.mode() in ("day", "map")); trunk = lambda c: T.SAVE + 8 + 4 * c
    for c in POOL: g.write(trunk(c), struct.pack("<I", g.u32(trunk(c)) & ~1023 | (0 if c in few else 3)))
    pick(g, 2); into(g); g.end("won"); after(g, 8); b = g.block(); check("three he gives are the three that were missing", sorted(b["card"][:3]) == sorted(few), b["card"])


def warned():
    """On the day of a big duel a warning comes first; whoever goes on meets him all the same."""
    cup = dict(cup_number=1, cup=T.GROUPS, cup_round=1, who=[0, 1, 2, 3, 4, 5, 6, 7], lot=list(range(8)), result=[1] * 12)
    g = game(5, day=27, **cup); g.until(lambda: g.page() == P_SAY, "", 40); g.map(); pick(g, 2); check("the last day of a tournament: a warning first", g.until(lambda: g.on(P_WARNING), "", 20, 20), (g.page(), g.mode())); g.shot(); g.press("a", 60); check("  going on: he comes", meets(g), (g.block()["playing"], g.mode(), g.page())); g.run(200); g.shot(); check("  and the duel begins", into(g)); g.sheet("rival_warned", 3)


def lost():
    for how in ("lost", "draw"):
        g = game(5, stage=2, dp=100); g.map(); n = g.day(); pick(g, 2); into(g); g.end(how); after(g, 6); b, m = g.block(), g.behind(); g.run(300); g.shot()
        check(f"{how}: nothing lost, the same stage waits", (m["rival"], m["rival_at"], b["reward"]) == (2, 6, 0) and b["dp"] == 100, (m["rival"], m["rival_at"], b["reward"], b["dp"])); g.map(); check("  one day has passed", g.day() == n + 1)
    g = game(5, stage=1); g.map(); n = g.day(); pick(g, 2); into(g); h = T.Game(chip=g.chip()); h.map(); check("switched off in the duel: no day, no loss, he still waits", h.day() == n and h.behind()["rival"] == 1 and h.block()["playing"] == 0); pick(h, 2); check("  and comes again", meets(h))
    g.sheet("rival_lost", 4)


def final():
    """After the last victory: mat, back, titles."""
    from test_progress import progress, TITLES
    for stage in (3, 4, 5):
        g = T.Game(3, blk=dict(victories=80), more=record(**{**T.NOTHING_LEFT, "titles": 0, "titles_told": 0}), events=dict(rival=stage, rival_at=1 << 20)); g.map(); t = progress(g)["titles"]; got = {q["name"] for i, q in enumerate(TITLES) if t >> i & 1} & {"Worthy Rival", "Beyond Battle City"}
        check(f"{stage} stages won: titles {sorted(got)}", got == ({"Worthy Rival"} if stage > 3 else set()) | ({"Beyond Battle City"} if stage > 4 else set()), got)


def through(i):
    """A whole duel against that deck; the player only draws, with 30000 Life Points."""
    import test_opponents as O
    g = with_deck(i); check(f"{DECKS[i]['name']}: the duel begins", into(g)); O.through(g, DECKS[i]["name"]); g.sheet(f"rival_through{i}", 6)


def plays(part):
    """The computer with the cards none of the game's own opponents used: strong equips on its own Warrior, Snatch Steal, Dust Tornado against the player's cards."""
    from test_gods import Duel, field, small, named, computer_turn, HAND, on_field, in_pile, learn
    from test_converge import pile, cards, DECK, GRAVE
    d = Duel(later=True); learn(d); g = d.g; raider = named("Axe Raider")[0]; strong = cards(1, atk=2000)[0]; card = lambda c: named(c)[0]
    def turn(c, mine=(strong,), theirs=(raider,), spells=(), life=8000, turns=1):
        field(d, list(mine), list(theirs), hand=[22], their_hand=[card(c)], my_spells=list(spells)); pile(g, 0, DECK, [22] * 9); pile(g, 1, DECK, [22] * 9); g.write(SIDE(1), struct.pack("<H", life))
        for _ in range(turns): computer_turn(d)
        g.shot(); return on_field(g, 1), in_pile(g, 1, HAND), in_pile(g, 1, GRAVE), on_field(g, 0)
    if part == 0:
        for c, more in (("Malevolent Nuzzler", 700), ("Lightning Blade", 800), ("United We Stand", 800), ("Mage Power", 500), ("Axe of Despair", 1000)):
            f = turn(c); check(f"{c}: on its own Warrior, {more} stronger", card(c) in f[0][5:10] and raider in f[0][:5] and d.worth(1, f[0].index(raider))[0] == 1700 + more, f)
    if part == 1:
        f = turn("Megamorph", life=4000); check("Megamorph, while it is behind: doubled", card("Megamorph") in f[0][5:10] and d.worth(1, f[0].index(raider))[0] == 3400, f)
        f = turn("Megamorph"); check("  not while it is not: it would lose half", card("Megamorph") in f[1], f)
        f = turn("Snatch Steal"); check("Snatch Steal: takes the player's stronger monster", card("Snatch Steal") in f[0][5:10] and strong in f[0][:5] and strong not in f[3], f)
        f = turn("Buster Blader", theirs=(card("Celtic Guardian"),) * 2); check("Buster Blader: Tribute Summoned when it is worth it", card("Buster Blader") in f[0][:5], f)
    if part == 2:
        dust = card("Dust Tornado"); f = turn("Dust Tornado", spells=[-287]); check("Dust Tornado: Set first", dust in f[0][5:10] and 287 in f[3], f)
        f = turn("Dust Tornado", spells=[-287], turns=2); check("  a turn later the player's card is gone", dust in f[2] and 287 not in f[3], f)
        f = turn("Dust Tornado", turns=2); check("  with nothing to destroy it waits", dust in f[0][5:10], f)
        from test_mai import turn_over
        from test_converge import to
        d.case([], [], [-dust], [-287, -624]); turn_over(d, 0, limit=4)
        for _ in range(12):
            if not on_field(g, 1)[6]: break
            to(g, 1, 5, 1); g.press("a", 60); g.shot()
        for _ in range(8): g.press("a", 40)
        check("  the player's own is as it was: the player chooses", on_field(g, 1)[5:7] == [287, 0] and not on_field(g, 0)[5], (on_field(g, 0), on_field(g, 1)))
    g.sheet(f"rival_plays{part}", 6)


PARTS = dict(**{f"through{i}": lambda i=i: through(i) for i in range(5)}, plays0=lambda: plays(0), plays1=lambda: plays(1), plays2=lambda: plays(2), comes=comes, decks=decks, chance=chance, pool=pool, won0=lambda: won((0, 1)), won1=lambda: won((2, 3)), won2=lambda: won((4, 5)), lost=lost, warned=warned, final=final)
if __name__ == "__main__": T.main(__doc__, PARTS)
