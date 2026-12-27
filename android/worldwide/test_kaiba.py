#!/usr/bin/env python3
"""Plays the cards of the Blue-Eyes White Dragon (hack/kaiba.c), which Kaiba gives, in an emulator (mGBA).

usage: test_kaiba.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_themed import tribute
from test_gods import field, small, reborn, act, named, computer_turn
from test_magician import through, nowhere, spot
from test_progress import chosen; T.NET = True
from test_wwe import check
from test_masters import name_of
from test_converge import learn

SPIRIT, RULES, STONE, KAISER, MAN = range(1165, 1170)
BLUE, BLUE2 = 802, 803
def state(g): return on_field(g, 0), on_field(g, 1), in_pile(g, 0, HAND), in_pile(g, 0, GRAVE), hex(g.u8(STEP)), g.u8(CHAIN), message(g)


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w, t, l in ((SPIRIT, (2500, 2000), 1, 8), (STONE, (300, 200), 1, 1), (KAISER, (1700, 1600), 5, 4), (MAN, (200, 700), 15, 3)):
        d.case([c, 1]); s = stat(c); check(f"{name_of(c)}: {w}, LIGHT, Type and Level", d.worth(0, 0) == w and (s >> 29, s >> 20 & 31, s >> 25 & 15) == (LIGHT, t, l), (d.worth(0, 0), s >> 29, s >> 20 & 31, s >> 25 & 15))
    for c in range(SPIRIT, MAN + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("kaiba_shown", 6)


def man():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    for n in (BLUE, BLUE2):
        d.case([a, MAN], [b], hand=[n, 22]); ok = act(d, 1); d.resolve(); g.run(100); d.resolve(); check(f"Kaibaman: Tribute, Blue-Eyes White Dragon ({n}) out of the hand", ok and n in on_field(g, 0)[:5] and MAN in in_pile(g, 0, GRAVE) and in_pile(g, 0, HAND) == [22] and a in on_field(g, 0)[:5], state(g))
    d.case([MAN, a, a, a, a], [], hand=[BLUE]); ok = act(d, 0); d.resolve(); g.run(100); d.resolve(); check("  with a full field: he makes the place", ok and BLUE in on_field(g, 0)[:5], state(g))
    d.case([MAN], [], hand=[BLUE, BLUE2, 22]); ok = act(d, 0); d.resolve(); g.run(100); d.resolve(); check("  two in the hand: one comes", ok and sum(c in (BLUE, BLUE2) for c in on_field(g, 0)[:5]) == 1 and len(in_pile(g, 0, HAND)) == 2, state(g))
    for why, m, h, k in (("none in the hand", [MAN], [22], {}), ("only in the Deck and Graveyard", [MAN], [22], dict(deck=[BLUE, 22], grave=[BLUE])), ("face-down", [-MAN], [BLUE], {}), ("Ultimate and Toon Dragon do not count", [MAN], [801, 22], {})):
        d.case(m, [b], hand=h, **k); check(f"  {why}: not offered", not act(d, 0)); d.leave()
    d.case([BLUE], [b], hand=[MAN, BLUE]); ok = play(d, 0, SUMMON); g.run(60); ok2 = act(d, spot(g, 0, MAN) or 0); d.resolve(); g.run(100); d.resolve(); check("  in the turn he was Summoned too", ok and ok2 and on_field(g, 0)[:5].count(BLUE) == 2, state(g))
    g.sheet("kaibaman", 6)


def rules():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); five = cards(1, level=5, least=5)[0]; fx = next(n for n in range(1, 1087) if type_(n) <= 20 and kind(n) == 1 and level(n) == 6)
    for c in (BLUE, five, SPIRIT):
        d.case([], [b], hand=[RULES, c, 22, fx]); ok = play(d, 0, ACTIVATE); g.run(100); d.resolve(); check(f"Ancient Rules: {name_of(c)} out of the hand", ok and c in on_field(g, 0)[:5] and RULES in in_pile(g, 0, GRAVE) and sorted(in_pile(g, 0, HAND)) == sorted([22, fx]), state(g))
    d.case([a], [b], hand=[RULES, BLUE, SPIRIT, 22]); ok = play(d, 0, ACTIVATE); g.run(100); d.resolve(); check("  two that fit: one comes", ok and sum(c in (BLUE, SPIRIT) for c in on_field(g, 0)[:5]) == 1, state(g))
    for why, m, h in (("only Effect Monsters and small ones", [a], [RULES, fx, b]), ("no place", [a] * 5, [RULES, BLUE])): d.case(m, [b], hand=h); check(f"  {why}: cannot be activated", not hand(d, 0, ACTIVATE)); d.leave()
    d.case([a], [b], [-RULES], hand=[BLUE]); ok = field_action(d, 0); g.run(100); d.resolve(); check("  Set and activated later", ok and BLUE in on_field(g, 0)[:5], state(g))
    d.case([a], [b], hand=[RULES, BLUE, BLUE]); play(d, 0, ACTIVATE); g.run(100); d.resolve(); i = in_pile(g, 0, HAND).index(BLUE); check("  the turn's Normal Summon is still free", tribute(d, i, 0) is not None and phase(g)[1] == 2, state(g)); d.leave()
    g.sheet("rules", 6)


def stone():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); hole, raigeki, card_d, again = named("Dark Hole", "Raigeki", "Card Destruction", "Monster Reborn"); big = named("Vorse Raider")[0]; six = cards(1, level=6, least=5)[0]; tomato = named("Graceful Charity")[0]
    def got(n=1): g.run(120); d.resolve(); return in_pile(g, 0, HAND).count(BLUE) == n
    d.case([STONE], [b], hand=[hole, 22], deck=[23, BLUE, 24]); ok = play(d, 0, ACTIVATE); check("White Stone: destroyed on the field, the dragon comes to the hand", ok and got() and sorted(in_pile(g, 0, DECK)) == [23, 24], state(g)); g.shot()
    d.case([STONE, STONE], [b], hand=[hole, 22], deck=[23, BLUE, 24, BLUE, 25]); play(d, 0, ACTIVATE); g.run(120); d.resolve(); check("  two at once: two dragons", got(2), state(g))
    d.case([STONE], [b], hand=[hole, 22], deck=[23, 24]); ok = play(d, 0, ACTIVATE); check("  none in the Deck: nothing, and the duel goes on", ok and got(0) and STONE in in_pile(g, 0, GRAVE) and quiet(g), state(g))
    d.case([STONE], [b], hand=[six, 22], deck=[23, BLUE, 24]); ok = tribute(d, 0, 0); check("  Tributed", ok and got() and six in on_field(g, 0)[:5], state(g))
    d.case([], [b], hand=[card_d, STONE, 22], deck=[23, 24, 25, 26, BLUE, 27, 28]); ok = play(d, 0, ACTIVATE); check("  discarded from the hand", ok and got(), state(g))
    d.case([-STONE], [b], hand=[hole], deck=[23, BLUE, 24]); play(d, 0, ACTIVATE); check("  face-down", got(), state(g))
    d.case([STONE], [], hand=[22], deck=[23, 24, 25, 26, BLUE, 27, 28]); pile(g, 1, HAND, [big]); pile(g, 1, DECK, [22] * 9); computer_turn(d); check("  destroyed in battle by the computer", STONE in in_pile(g, 0, GRAVE) and got(), state(g))
    d.case([a], [STONE], hand=[raigeki]); pile(g, 1, DECK, [23, BLUE, 24]); pile(g, 1, HAND, [22]); play(d, 0, ACTIVATE); g.run(120); d.resolve(); check("  the opponent's: the opponent gets its own", BLUE in in_pile(g, 1, HAND) and BLUE not in in_pile(g, 0, HAND), in_pile(g, 1, HAND))
    d.case([], [b], hand=[again, hole], grave=[STONE], deck=[23, BLUE, 24, BLUE, 25]); g.run(100); d.resolve(); n = in_pile(g, 0, HAND).count(BLUE); reborn(d); g.run(100); d.resolve(); play(d, 0, ACTIVATE); check("  brought back and destroyed again: again", got(n + 1), state(g))
    g.sheet("white_stone", 6)


def kaiser():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); dark7 = next(n for n in range(1, 1087) if type_(n) <= 20 and kind(n) == 0 and level(n) >= 7 and attribute(n) != LIGHT); six = cards(1, level=6, least=5)[0]
    def offered(i=0): to(g, 0, 11, i); g.press("a", 60); m = g.u32(MENU) >> 10 & 0xFFFF; g.press("b", 50); return m
    for n in (BLUE, BLUE2, SPIRIT, 833):
        d.case([KAISER], [b], hand=[n, 22]); ok = hand(d, 0, SUMMON); g.run(60); asked = message(g); g.shot(); d.resolve(); g.run(150); d.resolve(); check(f"Kaiser Sea Horse alone: {name_of(n)}", ok and asked and n in on_field(g, 0)[:5] and KAISER in in_pile(g, 0, GRAVE) and n not in in_pile(g, 0, HAND) and b in on_field(g, 1), state(g))
    d.case([KAISER], [b], hand=[BLUE, BLUE, a]); hand(d, 0, SUMMON); g.run(60); d.resolve(); g.run(150); d.resolve(); check("  it was the turn's Normal Summon", not offered(1) & (SUMMON | SET), offered(1)); d.leave()
    d.case([a, 0, KAISER], [b], hand=[BLUE, 22]); hand(d, 0, SUMMON); g.run(60); d.resolve(); g.run(150); d.resolve(); check("  with another monster: only he is Tributed", BLUE in on_field(g, 0)[:5] and a in on_field(g, 0)[:5] and KAISER in in_pile(g, 0, GRAVE), state(g))
    d.case([a, KAISER, b], [b], hand=[BLUE, 22]); hand(d, 0, SUMMON); g.run(60); g.press("right", 20); g.press("a", 60); g.shot(); d.listed = True
    for z in (0, 2): to(g, 0, 0, z); g.press("a", 60)
    chosen(d, BLUE, (0, 2)); d.resolve(); check("  answered No: two others, as always", BLUE in on_field(g, 0)[:5] and KAISER in on_field(g, 0)[:5] and a in in_pile(g, 0, GRAVE) and b in in_pile(g, 0, GRAVE), state(g))
    d.case([KAISER], [b], hand=[BLUE, 22]); hand(d, 0, SUMMON); g.run(60); g.press("right", 20); g.press("a", 60); d.leave(); g.run(60); check("  No, and there are no others: nothing happens", KAISER in on_field(g, 0)[:5] and BLUE in in_pile(g, 0, HAND) and quiet(g), state(g)); check("    and it can still be done", bool(offered() & SUMMON)); d.leave()
    for why, m, h in (("not for another Attribute", [KAISER], [dark7]), ("not face-down", [-KAISER], [BLUE]), ("nobody else counts twice", [a], [BLUE]), ("not for the Toon Dragon", [KAISER], [801])): d.case(m, [b], hand=h + [22]); m_ = offered(); check(f"  {why}", not m_ & SUMMON, hex(m_)); d.leave()
    d.case([KAISER], [b], hand=[six, 22]); ok = tribute(d, 0, 0); check("  a Level 6 takes him as one Tribute", ok and six in on_field(g, 0)[:5], state(g))
    d.case([KAISER, a], [b], hand=[dark7, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, dark7); d.resolve(); check("  another Attribute with two Tributes, as always", dark7 in on_field(g, 0)[:5], state(g))
    g.sheet("kaiser", 6)


def spirit():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); trap, again = named("Trap Hole", "Monster Reborn"); jar = named("Waboku")[0]
    d.case([], [b], hand=[again, 22], grave=[SPIRIT], their_spells=[-jar]); reborn(d); g.run(60); d.resolve([(1, 5, 0)]); g.run(120); d.resolve([(1, 5, 0)]); check("Dragon Spirit Special Summoned: a Set card out of play", SPIRIT in on_field(g, 0)[:5] and nowhere(g, jar), state(g))
    d.case([a, b], [b], hand=[SPIRIT, 22], their_spells=[-jar, -jar]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, SPIRIT); d.resolve([(1, 5, 1)]); g.run(120); d.resolve([(1, 5, 1)]); check("  Tribute Summoned: one of two", SPIRIT in on_field(g, 0)[:5] and on_field(g, 1)[5] == jar and not on_field(g, 1)[6] and jar not in in_pile(g, 1, GRAVE), state(g))
    d.case([], [b], hand=[again, 22], grave=[SPIRIT]); reborn(d); g.run(100); d.resolve(); check("  no Spell or Trap there: nothing is asked", SPIRIT in on_field(g, 0)[:5] and quiet(g), state(g))
    d.case([], [b], hand=[RULES, SPIRIT, 22], their_spells=[-jar]); hand(d, 0, ACTIVATE); g.press("a", 60); stopped = 0
    for _ in range(60):
        if quiet(g): break
        if message(g): g.press("a", 30)
        elif g.u8(STEP) == 0x7F and resolving(g) and SPIRIT in on_field(g, 0)[:5]: g.press("b", 30); stopped += 1
        elif g.u8(STEP) == 0x7E: g.press("right", 14); g.press("a", 30)
        else: g.run(12)
    check("  B: it can be declined", stopped == 1 and on_field(g, 1)[5] == jar and SPIRIT in on_field(g, 0)[:5], (stopped, state(g)))
    d.case([SPIRIT], [b], hand=[BLUE, 22]); ok = act(d, 0); d.resolve(); g.run(100); d.resolve(); check("own Main Phase: Tribute, the dragon out of the hand", ok and BLUE in on_field(g, 0)[:5] and SPIRIT in in_pile(g, 0, GRAVE), state(g))
    for why, t, h in (("the opponent has no monster", [], [BLUE]), ("no dragon in the hand", [b], [22])): d.case([SPIRIT], t, hand=h); check(f"  {why}: not offered", not act(d, 0)); d.leave()
    def theirs(answer, mine=(SPIRIT,), h=(BLUE, 22), attacker=None):
        d.case(list(mine), [BLUE2], hand=list(h)); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); pile(g, 0, DECK, [22] * 9); g.run(4); asked = 0; seen = 0
        g.press("b", 60)
        if message(g): g.press("down", 12)
        g.press("a", 60)
        for _ in range(500):
            t, ph = phase(g)
            if t: seen = 1
            elif seen and ph == 2 and quiet(g): break
            if message(g):
                if g.u8(STEP) == 0x71: g.run(60); asked += 1; g.shot(); answer or g.press("right", 20)
                g.press("a", 30)
            elif resolving(g) and g.u8(STEP) == 0x7E: g.press("right", 14); g.press("a", 30)
            elif seen and not t: to(g, 0, 13); g.press("a", 20)
            else: g.run(12)
        return asked
    n = theirs(1); check("the opponent's Battle Phase begins: asked, and the dragon comes", n == 1 and BLUE in on_field(g, 0)[:5] and SPIRIT in in_pile(g, 0, GRAVE), (n, state(g)))
    n = theirs(0); check("  No: nothing", n == 1 and SPIRIT in on_field(g, 0)[:5] + in_pile(g, 0, GRAVE) and BLUE in in_pile(g, 0, HAND), (n, state(g)))
    n = theirs(1, h=(22,)); check("  no dragon in the hand: not asked", n == 0, (n, state(g)))
    g.sheet("dragon_spirit", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); jar = named("Dark Hole")[0]
    def turn(mine, theirs, h, deck=(22,) * 9, spells=()): d.case(list(mine), list(theirs), list(spells), hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, DECK, list(deck)); pile(g, 1, GRAVE, []); pile(g, 0, DECK, [22] * 9); g.run(4); computer_turn(d); g.shot(); return on_field(g, 1)[:5], in_pile(g, 1, GRAVE), in_pile(g, 1, HAND)
    f, gr, h = turn([a], [MAN], [BLUE]); check("the computer's Kaibaman calls the dragon", BLUE in f and MAN in gr, (f, gr, h))
    f, gr, h = turn([a], [], [MAN, BLUE]); check("  Summoned and used in the same turn", BLUE in f and MAN in gr, (f, gr, h))
    f, gr, h = turn([a], [KAISER], [BLUE]); check("  Kaiser Sea Horse for the dragon", BLUE in f and KAISER in gr, (f, gr, h))
    f, gr, h = turn([a], [], [RULES, BLUE]); check("  Ancient Rules", BLUE in f and RULES in gr, (f, gr, h))
    f, gr, h = turn([a], [], [RULES, SPIRIT, BLUE], spells=[-jar]); check("  Ancient Rules takes the strongest", BLUE in f, (f, gr, h))
    f, gr, h = turn([a], [], [RULES, SPIRIT], spells=[-jar]); check("  the Spirit removes a card of the player", SPIRIT in f and nowhere(g, jar), (f, gr, h, on_field(g, 0)[5:10]))
    f, gr, h = turn([a], [SPIRIT], [BLUE]); check("  the Spirit calls the dragon", BLUE in f and SPIRIT in gr, (f, gr, h))
    f, gr, h = turn([a], [MAN], [22]); check("  without a dragon Kaibaman stays", MAN in f + gr and BLUE not in f, (f, gr, h))
    g.sheet("kaiba_computer", 4)


PARTS = dict(shown=shown, man=man, rules=rules, stone=stone, kaiser=kaiser, spirit=spirit, computer=computer)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
