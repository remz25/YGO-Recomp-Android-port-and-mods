#!/usr/bin/env python3
"""Plays the Egyptian Gods and their quests in an emulator (mGBA).

usage: test_gods.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct, tomllib, os
import test_wwe as T
from test_converge import *
from test_others import hand, play, SET, SUMMON, ACTIVATE

from test_animations import LIST, watch

SLIFER, GODS = 1145, 0x0202DF00                                      # GODS: struct Gods in hack/gods.c
def lost(g): return struct.unpack("<10H", g.read(GODS, 20))
def small(k, **w): return cards(k, most=1000, level=4, **w)


def god_summon(d, i=0, zones=(0, 1, 2), answer=True):
    """The Summon of the hand's card i, the three Tributes, the question. -> was it offered and asked?"""
    g = d.g
    if not hand(d, i, SUMMON): return False
    g.press("a", 60)
    for z in zones: to(g, 0, 0, z); g.press("a", 40)
    g.shot(); asked = bool(message(g))
    if not answer: g.press("right", 16)
    g.press("a", 60); g.run(120); return asked


def field(d, mine=(), theirs=(), their_hand=(), **w):
    d.case(mine, theirs, **w); pile(d.g, 1, HAND, list(their_hand)); d.g.run(4)


def reborn(d):
    """Activates the Monster Reborn that is the first card of the hand, for the first monster in the Graveyard."""
    ok = hand(d, 0, ACTIVATE); d.g.press("a", 20); watch(d.g, lambda: None, [LIST]); d.resolve(); return ok


def view():
    """The card view: name, picture, DIVINE, Divine-Beast, Level 10."""
    d = Duel(later=True); g = d.g; d.case(hand=[SLIFER, 22]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.shot(); g.press("a", 80); g.shot()
    for k in ("down", "down", "right", "right"): g.press(k, 50); g.shot()
    g.sheet("god_view", 4); s = stat(SLIFER)
    check("Slifer: Attribute 7, Level 10, an effect monster", (s >> 29, s >> 25 & 15, s >> 18 & 3) == (7, 10, 1), hex(s))


def summon():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); f = cards(1, atk=1500, level=4)[0]
    d.case([a, b], hand=[SLIFER, 22]); check("two monsters are not enough: neither Summon nor Set is offered", not hand(d, 0, SUMMON | SET)); d.leave()
    d.case([a, b, c, e], hand=[22, SLIFER, 23, 24]); check("with three it cannot be Set", not hand(d, 1, SET)); d.leave()
    ok = god_summon(d, 1, (0, 1, 3), answer=False); check("the question answered with No: nothing is lost", ok and on_field(g, 0)[:4] == [a, b, c, e] and SLIFER in in_pile(g, 0, HAND), on_field(g, 0)[:5])
    d.case([a, b, c, e], hand=[f, SLIFER, 23, 24]); ok = god_summon(d, 1, (0, 1, 3)); d.resolve(); w = d.worth(0, on_field(g, 0).index(SLIFER) if SLIFER in on_field(g, 0) else 0)
    check("Slifer is Normal Summoned by three Tributes, those chosen", ok and SLIFER in on_field(g, 0)[:5] and c in on_field(g, 0)[:5] and sorted(in_pile(g, 0, GRAVE)) == sorted([a, b, e]), (ok, on_field(g, 0)[:5], in_pile(g, 0, GRAVE)))
    z = on_field(g, 0).index(SLIFER) if SLIFER in on_field(g, 0) else 0; check("  face-up in Attack Position", g.u8(zone(0, z) + 6) & 3 == 2, g.u8(zone(0, z) + 6))
    check("ATK and DEF: 1000 for each of the 3 cards in the hand", w == (3000, 3000), w)
    check("that was the turn's Normal Summon", not hand(d, 0, SUMMON | SET)); d.leave()
    pile(g, 0, HAND, [22, 23, 24, 22, 23]); check("two more cards in the hand: 5000", d.worth(0, on_field(g, 0).index(SLIFER)) == (5000, 5000))
    pile(g, 0, HAND, []); check("an empty hand: 0", d.worth(0, on_field(g, 0).index(SLIFER)) == (0, 0))
    d.case([a, b, c], hand=[SLIFER]); g.write(SIDE(0) + 8, [g.u8(SIDE(0) + 8) | 0x10]); check("after another Normal Summon in this turn: no", not hand(d, 0, SUMMON)); d.leave()
    hole = named("Trap Hole")[0]
    d.case([a, b, c], [], hand=[SLIFER, 22, 23], their_spells=[-hole]); g.write(zone(1, 5) + 0x91, [4]); god_summon(d); d.resolve(); g.run(200)
    check("the opponent's Trap Hole cannot answer it", SLIFER in on_field(g, 0)[:5] and hole in on_field(g, 1)[5:10], (on_field(g, 0)[:5], on_field(g, 1)[5:10]))
    d.case([], [], hand=[f], their_spells=[-hole]); g.write(zone(1, 5) + 0x91, [4]); play(d, 0, SUMMON); g.run(200); d.resolve()
    check("  (an ordinary monster it does)", f not in on_field(g, 0)[:5] and hole not in on_field(g, 1)[5:10], (on_field(g, 0)[:5], on_field(g, 1)[5:10]))
    d.case([SLIFER], [e], hand=[22, 23]); battle(d, 0, 0); check("in battle it hits with 2000", points(g, 1) == 8000 - 2000 + atk(e) and SLIFER in on_field(g, 0), points(g, 1))
    g.sheet("god_summon", 6)


def effect():
    """The second mouth: what the opponent summons in Attack Position loses 2000 ATK."""
    d = Duel(later=True); learn(d); g = d.g; w = cards(1, atk=1500, level=4)[0]
    # the computer's turn. In front of 6000 ATK it Sets its monster, in front of 0 (an empty hand) it Summons it to attack.
    def turn(hand): field(d, [SLIFER], [], hand=hand, their_hand=[w]); pile(g, 1, DECK, [w] * 20); return any(w in f for f in computer_turn(d))
    came = turn([22, 23, 24, 22, 23, 24]); check("the computer Sets 1500 ATK in front of 6000: nothing happens", came and w in on_field(g, 1)[:5] and not in_pile(g, 1, GRAVE), (came, on_field(g, 1)[:5]))
    came = turn([]); check("the computer Summons 1500 ATK in front of 0: destroyed before it attacks", came and in_pile(g, 1, GRAVE) == [w] and SLIFER in on_field(g, 0) and points(g, 0) == 8000, (came, in_pile(g, 1, GRAVE), on_field(g, 0)[:5], points(g, 0)))
    g.sheet("god_effect", 6)
    # Special Summon of a big one: Monster Reborn, played by the player against a Slifer of the computer
    big, again = cards(1, atk=3000)[0], named("Monster Reborn")[0]
    field(d, [], [SLIFER], hand=[again], grave=[big], their_hand=[22, 23, 24]); reborn(d)
    f = on_field(g, 0)[:5]; ok = big in f; v = d.worth(0, f.index(big)) if ok else None
    check("3000 ATK by Special Summon: 1000 are left, DEF as before", ok and v == (1000, dfn(big)), (f, v, lost(g)))
    if ok:
        d.g.write(zone(0, f.index(big)), bytes(8)); g.run(30); check("  gone from the field: the loss is forgotten", not any(lost(g)), lost(g))
    field(d, [], [SLIFER], hand=[w, 22], their_hand=[22, 23, 24]); play(d, 0, SUMMON); g.run(200); d.resolve(); check("1500 ATK, Normal Summoned by the player: destroyed", w in in_pile(g, 0, GRAVE) and w not in on_field(g, 0), on_field(g, 0)[:5])
    field(d, [], [SLIFER], hand=[w, 22], their_hand=[22, 23, 24]); play(d, 0, SET); g.run(200); d.resolve(); check("Set: nothing happens", w in on_field(g, 0)[:5] and not any(lost(g)), on_field(g, 0)[:5])
    field(d, [SLIFER], [], hand=[w, 22]); play(d, 0, SUMMON); g.run(200); d.resolve(); check("the own monsters are spared", w in on_field(g, 0)[:5] and not any(lost(g)), on_field(g, 0)[:5])
    field(d, [], [], hand=[w, 22]); play(d, 0, SUMMON); g.run(200); d.resolve(); check("no Slifer, no effect", w in on_field(g, 0)[:5])


def special():
    """Reborn he stays until the End Phase; Sangan's kin cannot fetch what a Reptile could: he is a Divine-Beast."""
    d = Duel(later=True); learn(d); g = d.g; again = named("Monster Reborn")[0]
    field(d, [], [], hand=[again, 22, 23], grave=[SLIFER]); reborn(d)
    f = on_field(g, 0)[:5]; ok = SLIFER in f; check("Monster Reborn brings him, with 2000", ok and d.worth(0, f.index(SLIFER)) == (2000, 2000), (f, ok and d.worth(0, f.index(SLIFER))))
    pile(g, 1, HAND, [22]); pile(g, 1, DECK, [24] * 20); computer_turn(d); check("  in the End Phase he goes to the Graveyard", SLIFER in in_pile(g, 0, GRAVE) and SLIFER not in on_field(g, 0), (in_pile(g, 0, GRAVE), on_field(g, 0)[:5]))
    a, b, c = small(3); field(d, [a, b, c], [], hand=[SLIFER, 22, 23, 24]); god_summon(d); d.resolve(); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [24] * 20); computer_turn(d)
    check("Normal Summoned he stays", SLIFER in on_field(g, 0)[:5], on_field(g, 0)[:5])
    g.sheet("god_special", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4)
    def turn(mine, theirs, hand): field(d, mine, theirs, hand=[22], their_hand=hand); pile(d.g, 1, DECK, [24] * 20); return computer_turn(d)
    turn([], [a, b, c], [SLIFER, 22, 23, 24, 22]); check("the computer Tributes three and Summons Slifer", SLIFER in on_field(g, 1)[:5] and sorted(x for x in in_pile(g, 1, GRAVE) if x in (a, b, c)) == sorted((a, b, c)), (on_field(g, 1)[:5], in_pile(g, 1, GRAVE)))
    g.sheet("god_computer", 6)
    turn([], [a, b], [SLIFER, 22, 23, 24]); check("two monsters: it keeps him", SLIFER in in_pile(g, 1, HAND) and SLIFER not in on_field(g, 1)[:5], on_field(g, 1)[:5])
    turn([], [a, b, c], [SLIFER]); check("a hand that would be empty: it keeps him", SLIFER not in on_field(g, 1)[:5], on_field(g, 1)[:5])


def deck():
    """Out of the trunk into the deck, through the save, into a duel. Nothing else is in the trunk, so he is the first in its list."""
    g = T.Game(1); g.map(); at = lambda c: T.SAVE + 8 + 4 * c
    for c in range(1, 1146): g.write(at(c), struct.pack("<H", g.u16(at(c)) & ~1023))
    out = next(c for c in range(1, 1087) if g.u16(at(c)) >> 10 & 3); g.write(at(out), struct.pack("<H", g.u16(at(out)) - (1 << 10)))        # and one place in the deck
    g.write(at(SLIFER), [1]); g.press("r", 60); g.press("a", 90); g.shot(); g.press("a", 60); g.shot()
    for k in ("right", "a", "a"): g.press(k, 60); g.shot()
    check("Slifer goes from the trunk into the deck, not into the Fusion Deck", g.u16(at(SLIFER)) == 1 << 10, hex(g.u16(at(SLIFER))))
    for _ in range(3): g.press("b", 60); g.shot()
    g.map(); g = T.Game(chip=g.chip()); g.map(); check("saved and loaded", g.u16(at(SLIFER)) == 1 << 10, hex(g.u16(at(SLIFER))))
    g.to_duel(); check("he is in the deck of the next duel", (in_pile(g, 0, DECK) + in_pile(g, 0, HAND)).count(SLIFER) == 1, in_pile(g, 0, HAND)); g.sheet("god_deck", 4)


PARTS = {k: v for k, v in list(globals().items()) if k in ("view", "summon", "effect", "special", "computer", "deck")}
if __name__ == "__main__":
    T.main(__doc__, PARTS)
