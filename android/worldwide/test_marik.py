#!/usr/bin/env python3
"""Plays the cards around Ra (hack/marik.c), Yami Marik's prizes in "The Shadow's Invitation", in an emulator (mGBA).

usage: test_marik.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_mai import *
from test_converge import battle as attack
from test_joey import settle
from test_gods import god_summon, swap, life
from test_wwe import check
import test_reversal as reversal

REACTOR, GUARDIAN, CHANT, CROSSING, SUN = range(1186, 1191); SLIFER, OBELISK, RA, TOKEN = 1145, 1146, 1158, 1086
L = (0x6E, 0x7E)
def size(g, p=0): return g.u8(SIDE(p) + DECK[1])
def sun(d, p=0, z=7): lay(d.g, p, z, SUN, True); d.g.run(6)
def turns(d, yes=True, limit=500):
    """Ends the player's turn. The questions of these cards come between two actions, outside any effect: all answered with yes or No. -> how many there were"""
    g = d.g; asked = seen = 0; g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60)
    for _ in range(limit):
        t, ph = phase(g)
        if t: seen = 1
        elif seen and ph == 2 and quiet(g): break
        if message(g):
            if not resolving(g): asked += 1; g.run(30); g.shot(); (None if yes else g.press("right", 20))
            g.press("a", 40)
        elif resolving(g) and g.u8(STEP) in L: g.press("right", 14); g.press("a", 40)
        elif seen and not t: to(g, 0, 13); g.press("a", 20)          # the player draws
        else: g.run(12)
    return asked
def worths(d, p=0): return [d.worth(p, z) for z in range(5) if on_field(d.g, p)[z]]


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w, l in ((REACTOR, (500, 500), 4), (GUARDIAN, (0, 0), 10)): d.case([c]); s = stat(c); check(f"{name_of(c)}: {w}, WATER, Aqua, Level {l}", d.worth(0, 0) == w and (s >> 20 & 31, s >> 25 & 15) == (stat(TOKEN) >> 20 & 31, l) and s >> 29 == stat(TOKEN) >> 29, (d.worth(0, 0), hex(s)))
    for c, w in ((CHANT, (22, 0)), (CROSSING, (22, 5)), (SUN, (22, 4))): s = stat(c); check(f"{name_of(c)}: the right kind of card", (s >> 20 & 31, s >> 17 & 7) == w, (s >> 20 & 31, s >> 17 & 7))
    for c in range(REACTOR, SUN + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("marik_shown", 8)


def reactor():
    """The two tokens and what is forbidden after them"""
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); reborn_ = named("Monster Reborn")[0]
    d.case([REACTOR], [b], hand=[a, RA, 22, reborn_], grave=[a]); m = offered(g, 0); r = offered(g, 3); ok = monster(d, 0); g.run(100); d.resolve(); g.shot()
    check("Reactor Slime: two Slime Tokens", ok and standing(g) == [REACTOR, TOKEN, TOKEN], state(g)); check("  500/500 each", worths(d) == [(500, 500)] * 3, worths(d))
    check("  no other monster can be Summoned this turn", bool(m & SUMMON) and not offered(g, 0) & SUMMON, hex(offered(g, 0))); check("  nor Special Summoned", bool(r & ACTIVATE) and not offered(g, 3) & ACTIVATE)
    check("  once per turn", not act(d, 0)); d.leave()
    ok = (d.leave(), god_summon(d, 1))[1]; swap(g, True); d.resolve(); f = standing(g); check("  but Ra can: the three as Tributes", ok and f == [RA] and points(g, 0) == 100, state(g))
    d.case([REACTOR], [], hand=[a, 22]); monster(d, 0); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); pile(g, 0, DECK, [22] * 9); turns(d, False); check("the next turn: Summons are allowed again", bool(offered(g, 0) & SUMMON), (state(g), hex(offered(g, 0)))); d.leave()
    check("  and the tokens can come again", REACTOR in on_field(g, 0) and act(d, on_field(g, 0).index(REACTOR)), state(g)); d.leave()
    d.case([REACTOR, a, a, a], [b], hand=[22]); check("one free zone: not offered", not act(d, 0)); d.leave()
    d.case([a], [b], hand=[REACTOR, 22]); ok = play(d, 0, SUMMON); d.resolve(); z = on_field(g, 0).index(REACTOR) if REACTOR in standing(g) else 0; ok = monster(d, z); g.run(60); check("in the turn of its Normal Summon", ok and standing(g).count(TOKEN) == 2, state(g))
    g.sheet("reactor", 6)


def wall():
    """The token with 3000 DEF in the opponent's Battle Phase"""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); strong = cards(1, atk=2000, most=2400)[0]
    def turn(answers, theirs, mine=(REACTOR,)):
        d.case(list(mine), theirs, hand=[22], deck=[22] * 9); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); g.run(4); r = turns(d, bool(answers[0])); g.shot(); return r
    ok = turn([1], [strong]); f = standing(g); z = on_field(g, 0).index(TOKEN) if TOKEN in f else 0
    check("Reactor Slime Tributed: a Slime Token stands in Defense", f == [TOKEN] and REACTOR in dead(g) and defends(g, 0, z), state(g)); check("  0 ATK, 3000 DEF, and it held", d.worth(0, z) == (0, 3000) and points(g, 0) == 8000, (d.worth(0, z), points(g, 0)))
    turn([0], [strong]); check("answered No: nothing", TOKEN not in standing(g), state(g))
    g.sheet("reactor_wall", 6)


def chant():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); six = cards(1, atk=2300, most=2400, least=5, level=6)[0]
    d.case([a], [b], hand=[22, CHANT], deck=[23, RA, 24]); ok = use(d, 1, ACTIVATE); check("Ancient Chant: Ra out of the Deck", ok and in_pile(g, 0, HAND) == [22, RA] and dead(g) == [CHANT] and size(g) == 2, state(g))
    d.case([a], [b], hand=[22, CHANT], deck=[23, 24], grave=[RA]); ok = use(d, 1, ACTIVATE); check("  out of the Graveyard", ok and in_pile(g, 0, HAND) == [22, RA] and dead(g) == [CHANT] and size(g) == 2, state(g))
    d.case([a], [b], hand=[22, CHANT], deck=[23, 24]); check("  no Ra: not offered", not offered(g, 1) & ACTIVATE); d.leave()
    d.case([a, b], [c], hand=[e, CHANT, six, 22], deck=[23, RA, 24]); use(d, 1, ACTIVATE); ok = play(d, 0, SUMMON); d.resolve(); g.run(60); h = in_pile(g, 0, HAND)
    check("  after the Normal Summon there is one more", ok and e in standing(g) and h == [six, 22, RA] and bool(offered(g, 0) & SUMMON), (state(g), h)); d.leave()
    ok = god_summon(d, 2); check("  that one Summons Ra; the Chant in the Graveyard is asked about", ok, state(g)); g.run(100); g.shot(); print("       ", state(g))
    g.until(lambda: message(g), "", 100, 5); go(d, no=[0x7F]); g.run(60); want = (sum(map(atk, (a, b, e))), sum(map(dfn, (a, b, e))))
    z = on_field(g, 0).index(RA) if RA in standing(g) else 0; check("  he has what the three had, the Chant is out of play", standing(g) == [RA] and d.worth(0, z) == want and CHANT not in dead(g) and points(g, 0) == 8000, (d.worth(0, z), want, state(g)))
    g.sheet("chant", 6)


def crossing():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); s, t = cards(2, atk=2300, most=2900)
    def cross(i, where, god=None):
        hand(d, i, ACTIVATE); g.run(60); d.resolve() if False else None; g.shot()
        for _ in range(4):
            if message(g): g.press("a", 60)
        for p, z in where: to(g, p, 0, z); g.press("a", 40)
        g.shot(); g.run(200); settle(d); g.shot()
    d.case([a], [s, t], hand=[22, CROSSING, OBELISK]); ok = bool(offered(g, 1) & ACTIVATE); cross(1, ((1, 0), (1, 1), (0, 0))); check("Soul Crossing: Obelisk for two of the opponent's and one of yours", ok and OBELISK in standing(g) and standing(g, 1) == [] and dead(g, 1) == sorted([s, t]) and dead(g) == sorted([a, CROSSING]), state(g))
    d.case([], [s, t, a], hand=[22, CROSSING, OBELISK, e]); cross(1, ((1, 0), (1, 1), (1, 2))); check("  three of the opponent's", OBELISK in standing(g) and standing(g, 1) == [], state(g)); check("  your Normal Summon is still there", bool(offered(g, 1) & SUMMON), state(g)); d.leave()
    for why, m, t_, h in (("only two monsters", [a], [b], OBELISK), ("no God in the hand", [a, b], [c, e], 24), ("your field is full of the opponent's", [], [], OBELISK)): d.case(m, t_, hand=[CROSSING, h]); check(f"  {why}: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    greed, rain = named("Pot of Greed", "Dark Hole")
    d.case([a], [s, t], hand=[CROSSING, OBELISK, greed, greed], deck=[22] * 9); cross(0, ((1, 0), (1, 1), (0, 0))); h = in_pile(g, 0, HAND); m = offered(g, h.index(greed)); d.leave(); ok = use(d, h.index(greed), ACTIVATE); h = in_pile(g, 0, HAND)
    check("afterwards one card a turn", bool(m & ACTIVATE) and ok and greed in h and not offered(g, h.index(greed)) & ACTIVATE, (hex(m), ok, h)); d.leave()
    g.sheet("crossing", 6)


def truesun():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); hole, reborn_ = named("Dark Hole", "Monster Reborn")
    for w in (RA, CHANT, GUARDIAN): d.case([a], [b], hand=[22, SUN], deck=[23, w, SUN, 24]); ok = use(d, 1, ACTIVATE); check(f"The True Sun God: {name_of(w)} out of the Deck", ok and in_pile(g, 0, HAND) == [22, w] and SUN in on_field(g, 0)[5:10] and size(g) == 3, state(g))
    d.case([a], [b], hand=[22, SUN], deck=[23, RA, CHANT, 24]); ok = use(d, 1, ACTIVATE, pick=[1]); check("  the player chooses", ok and in_pile(g, 0, HAND) == [22, CHANT], state(g))
    d.case([a], [], hand=[reborn_, 22], grave=[c]); sun(d); reborn(d); g.run(60); z = on_field(g, 0).index(c) if c in standing(g) else 1; check("a Special Summoned monster cannot attack in that turn", c in standing(g) and not in_battle(d, z) and in_battle(d, 0), state(g))
    d.case([a], [], hand=[reborn_, 22], grave=[c]); reborn(d); g.run(60); z = on_field(g, 0).index(c) if c in standing(g) else 1; check("  without The True Sun God it can", c in standing(g) and in_battle(d, z), state(g))
    d.case([RA, a], [b], hand=[hole, 22]); sun(d); use(d, 0, ACTIVATE); g.run(100); g.shot(); d.resolve(); g.run(100); d.resolve(); check("Ra destroyed: this card goes, he returns to the hand", RA in in_pile(g, 0, HAND) and SUN in dead(g) and SUN not in on_field(g, 0), state(g))
    d.case([RA, a], [b], hand=[hole, 22]); use(d, 0, ACTIVATE); g.run(200); d.resolve(); check("  without it he stays in the Graveyard", RA in dead(g), state(g))
    g.sheet("truesun", 6)


def guardian():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); strong = cards(1, atk=2000, most=2400)[0]; hole = named("Dark Hole")[0]
    def turn(answers, theirs, h, deck=(22,) * 9, mine=()):
        d.case(list(mine), theirs, hand=list(h), deck=list(deck)); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); g.run(4); r = turns(d, bool(answers[0])); g.shot(); return r
    turn([1], [strong], [23, GUARDIAN]); check("battle damage: Guardian Slime comes out of the hand", GUARDIAN in standing(g) and points(g, 0) == 8000 - atk(strong), (state(g), points(g, 0)))
    turn([0], [strong], [23, GUARDIAN]); check("  answered No: it stays in the hand", GUARDIAN in in_pile(g, 0, HAND), state(g))
    d.case([GUARDIAN, a], [b], hand=[hole, 22], deck=[23, CHANT, SUN, RA]); use(d, 0, ACTIVATE); g.run(100); d.resolve(); g.run(100); check("destroyed: Ancient Chant out of the Deck", CHANT in in_pile(g, 0, HAND) and GUARDIAN in dead(g), state(g))
    grace, storm = named("Graceful Charity", "Heavy Storm")
    d.case([a], [b], hand=[grace, GUARDIAN, 22], deck=[23, 24, 25, CHANT, SUN, 26]); use(d, 0, ACTIVATE, lists=L); g.run(100); print("       Graceful Charity:", state(g))
    turn([1], [strong, strong], [GUARDIAN, GUARDIAN]); check("  once per turn: the second one stays in the hand", standing(g) + in_pile(g, 0, HAND)[:9] and in_pile(g, 0, HAND).count(GUARDIAN) == 1, state(g))
    d.case([a, GUARDIAN], [b], hand=[hole, 22], deck=[23, 24, RA]); use(d, 0, ACTIVATE); g.run(100); check("  no such card in the Deck: nothing", in_pile(g, 0, HAND) == [22] and size(g) == 3, state(g))
    d.case([], [strong], hand=[22, 23], deck=[22] * 9); pile(g, 1, HAND, [22]); n = turns(d); check("  without it in the hand nothing is asked", n == 0, n)
    burn = named("Ookazi")[0]; d.case([a], [], hand=[burn, GUARDIAN, 22]); use(d, 0, ACTIVATE); g.run(100); check("  the damage of your own card to the opponent: nothing", GUARDIAN in in_pile(g, 0, HAND), state(g))
    d.case([a], [], hand=[22, GUARDIAN], deck=[22] * 9); pile(g, 1, HAND, [burn]); pile(g, 1, DECK, [22] * 9); n = turns(d); check("  damage by a card of the opponent's", GUARDIAN in standing(g) and points(g, 0) < 8000, (n, state(g), points(g, 0)))
    g.sheet("guardian", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); wall_ = cards(1, atk=2700)[0]
    def turn(mine, theirs, h, deck=(22,) * 20, gr=(), before=lambda: 0, spells=()):
        d.case(list(mine), list(theirs), [], list(spells), hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, DECK, list(deck)); pile(g, 1, GRAVE, list(gr)); pile(g, 0, DECK, [22] * 9); before(); n = lp(g, 0)
        g.run(4); computer_turn(d); g.shot(); return on_field(g, 1), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND), n - lp(g, 0), lp(g, 1)
    r = turn([wall_], [], [23, SUN], deck=[22, 24, CHANT, RA, *[23] * 16]); check("the computer: The True Sun God, then Ancient Chant, and Ra is in its hand", SUN in r[0] and CHANT in r[1] and RA in r[2], r)
    r = turn([wall_], [a, b, c], [CHANT, 23], deck=[22, 24, RA, *[23] * 16]); check("  Chant with three monsters: Ra comes at once", RA in r[0][:5] + r[1] and CHANT not in r[2], r); print("       ", r)
    r = turn([wall_], [REACTOR], [RA, 23]); check("  Reactor Slime's tokens, then Ra", RA in r[0][:5] and r[3] > 0, r); print("       ", r)
    r = turn([wall_], [], [RA, REACTOR]); check("  Reactor Slime out of the hand, tokens, and Ra waits or comes", TOKEN in r[0] or RA in r[0], r); print("       ", r)
    r = turn([wall_, wall_], [a], [RA, CROSSING]); check("  Soul Crossing with the player's two strong monsters", RA in r[0][:5] and wall_ not in on_field(g, 0)[:5], (r, on_field(g, 0))); print("       ", r)
    g.sheet("marik_computer", 4)


def pressure():
    """The player removes, negates and attacks: the computer goes on"""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); hole, jammer, trap, typhoon = named("Dark Hole", "Solemn Judgment", "Trap Hole", "Mystical Space Typhoon"); strong = cards(1, atk=2700)[0]
    def board(mine, theirs, h, his_hand=(22,), deck=(22,) * 20, his_spells=(), my_spells=()):
        d.case(list(mine), list(theirs), list(my_spells), list(his_spells), hand=list(h), deck=[22] * 9); pile(g, 1, HAND, list(his_hand)); pile(g, 1, DECK, list(deck)); g.write(zone(0, 5) + 0x91, [4]); g.run(4)
    board([a], [RA, b], [hole, 22], his_spells=[SUN]); use(d, 0, ACTIVATE); g.run(100); d.resolve(); g.run(100); check("Ra destroyed by the player: The True Sun God takes him back to the computer's hand", RA in in_pile(g, 1, HAND) and SUN in dead(g, 1), state(g))
    board([a], [RA], [hole, 22], his_hand=[CHANT, 22]); use(d, 0, ACTIVATE); g.run(100); d.resolve(); computer_turn(d); check("  without it: Ancient Chant finds him in the Graveyard", RA in in_pile(g, 1, HAND) + on_field(g, 1)[:5] and CHANT in dead(g, 1), (state(g), in_pile(g, 1, HAND), dead(g, 1)))
    board([strong], [], [22], his_hand=[GUARDIAN, 22], deck=[22, CHANT, RA, *[22] * 9]); attack(d, 0, None); g.run(150); d.resolve(); f = on_field(g, 1); check("attacked directly: Guardian Slime comes, in Defense", GUARDIAN in f[:5] and defends(g, 1, f.index(GUARDIAN)) and points(g, 1) == 8000 - atk(strong), (f, points(g, 1)))
    board([strong, strong], [GUARDIAN], [22], his_hand=[22], deck=[22, CHANT, RA, *[22] * 9]); attack(d, 0, 0); g.run(150); d.resolve(); check("  destroyed in battle: Ancient Chant to the computer's hand", CHANT in in_pile(g, 1, HAND) and GUARDIAN in dead(g, 1), (in_pile(g, 1, HAND), dead(g, 1)))
    board([strong], [REACTOR], [22]); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(200); f = on_field(g, 1); check("in the player's Battle Phase the computer builds the wall", TOKEN in f[:5] and d.worth(1, f.index(TOKEN)) == (0, 3000), f)
    board([a], [b, b, c], [22, 23], his_hand=[CHANT, 22], deck=[22, RA, *[22] * 9], my_spells=[-jammer]); reversal.REVERSAL = jammer; n = reversal.turn(d); g.run(60); check("Ancient Chant negated by Solemn Judgment: Ra stays in the Deck, no second Summon, the computer goes on", CHANT in dead(g, 1) and jammer in dead(g) and RA not in on_field(g, 1) and RA not in in_pile(g, 1, HAND) and phase(g)[0] == 0, (state(g), dead(g, 1), in_pile(g, 1, HAND)))
    board([strong], [a, b, c], [22], his_hand=[RA, 22]); life(g, 1, 1500); life(g, 0, 8000); computer_turn(d); check("with few Life Points it does not pay for Ra", points(g, 1) >= 1500 or RA not in on_field(g, 1), (on_field(g, 1), points(g, 1)))
    board([a], [REACTOR, b], [hole, 22], his_hand=[CHANT, 22, 23], deck=[22, RA, *[22] * 9]); use(d, 0, ACTIVATE); g.run(60); computer_turn(d); check("its Tributes gone: it plays on", phase(g)[0] == 0 and RA in in_pile(g, 1, HAND), (state(g), in_pile(g, 1, HAND)))
    g.sheet("marik_pressure", 6)


PARTS = dict(shown=shown, reactor=reactor, wall=wall, chant=chant, crossing=crossing, truesun=truesun, guardian=guardian, computer=computer, pressure=pressure)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
