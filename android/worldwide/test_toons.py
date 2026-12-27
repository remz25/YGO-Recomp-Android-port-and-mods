#!/usr/bin/env python3
"""Plays the Toon cards (hack/toons.c), Pegasus's prizes in "The Creator's Challenge", in an emulator (mGBA).

usage: test_toons.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_mai import *
from test_converge import battle as attack
from test_joey import settle
from test_themed import chosen
from test_wwe import check

MAGE, CONTENTS, COMIC, KINGDOM = 1183, 1184, 1185, 1113
ALLIGATOR, SKULL, RYURAN, MERMAID, WORLD, DRAGON = 608, 609, 610, 611, 612, 801
L = (0x6E, 0x7E)
def world(d, p=0, z=8): lay(d.g, p, z, WORLD, True); d.g.run(6)
def kingdom(d, p=0): lay(d.g, p, 10, KINGDOM, True); d.g.run(6)
def size(g, p=0): return g.u8(SIDE(p) + DECK[1])
def cards_of(g, p): return len(in_pile(g, p, HAND)) + len(in_pile(g, p, GRAVE)) + size(g, p) + sum(1 for c in on_field(g, p) if c)
def put(g, p, *at):                                                 # comic hand in zone at[0] of p holds monster zone at[1] of p
    pass
def comic(d, i=0, z=0):
    """Comic Hand out of the hand on the opponent's monster z. -> offered?"""
    g = d.g
    if not hand(d, i, ACTIVATE): return False
    g.until(lambda: message(g), "", 10, 30)
    for _ in range(6):
        if message(g): g.press("a", 40)
    to(g, 1, 0, z); g.shot(); g.press("a", 60); settle(d); g.run(60); g.shot(); return True


def shown():
    d = Duel(later=True); learn(d); g = d.g; d.case([MAGE]); s = stat(MAGE)
    check("Toon Dark Magician: 2500/2100, DARK, Spellcaster, Level 7", d.worth(0, 0) == (2500, 2100) and (s >> 29, s >> 20 & 31, s >> 25 & 15) == (2, 18, 7), (d.worth(0, 0), hex(s)))
    for c, w in ((CONTENTS, (22, 0)), (COMIC, (22, 3)), (KINGDOM, (22, 2))): s = stat(c); check(f"{name_of(c)}: the right kind of card", (s >> 20 & 31, s >> 17 & 7) == w, (s >> 20 & 31, s >> 17 & 7))
    for c in (MAGE, CONTENTS, COMIC, KINGDOM): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("toons_shown", 6)


def contents():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    for c in (ALLIGATOR, SKULL, RYURAN, MERMAID, WORLD, DRAGON, KINGDOM, MAGE, CONTENTS):
        d.case([a], [b], hand=[22, CONTENTS], deck=[23, c, COMIC, 24]); ok = use(d, 1, ACTIVATE); check(f"Toon Table of Contents: {name_of(c)}", ok and in_pile(g, 0, HAND) == [22, c] and dead(g) == [CONTENTS] and size(g) == 3, state(g))
    d.case([a], [b], hand=[CONTENTS, 22], deck=[23, WORLD, MERMAID, 24]); ok = use(d, 0, ACTIVATE, pick=[1]); check("  the player chooses", ok and in_pile(g, 0, HAND) == [22, MERMAID], state(g))
    d.case([a], [b], hand=[CONTENTS, 22], deck=[23, COMIC, 24]); check("  no Toon card in the Deck: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    g.sheet("toon_contents", 6)


def realm():
    """Toon Kingdom"""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); hole, raigeki, snatch, change, smash, kill = named("Dark Hole", "Raigeki", "Snatch Steal", "Change of Heart", "Fissure", "Tribute to The Doomed")
    deck = [31, 32, 33, 34, 35, 36]; d.case([a, SKULL], [b], hand=[22, KINGDOM], deck=deck); n = cards_of(g, 0); ok = use(d, 1, ACTIVATE); g.shot()
    check("Toon Kingdom activated: the top three cards of the Deck are out of play", ok and in_pile(g, 0, DECK) == deck[3:] and dead(g) == [] and on_field(g, 0)[10] == KINGDOM and cards_of(g, 0) == n - 3, state(g))
    check("  500 more for the Toon", d.worth(0, 1) == (atk(SKULL) + 500, dfn(SKULL) + 500) and d.worth(0, 0) == (atk(a), dfn(a)), (d.worth(0, 1), d.worth(0, 0)))
    d.case([a], [b], hand=[KINGDOM, 22], deck=[23, 24]); check("  two cards in the Deck: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([a], [b], hand=[KINGDOM, 22], deck=[23, 24, 25, 26]); ok = play(d, 0, SET); g.run(60); r = on_field(g, 0)[10]; check("  Set: nothing is removed", r == KINGDOM and size(g) == 4, state(g))
    # it is a Toon World
    d.case([], [b], hand=[MERMAID, 22]); m = offered(g, 0); d.leave(); d.case([], [b], hand=[MERMAID, 22]); kingdom(d); m2 = offered(g, 0); check("it counts as Toon World: Toon Mermaid can be Summoned", not m & 0xF20 and bool(m2 & 0xF20), (hex(m), hex(m2))); d.leave()
    # its protection: destruction
    for what, h in (("Dark Hole", hole),):
        d.case([SKULL, a, MERMAID], [b], hand=[h, 22], deck=deck); kingdom(d); use(d, 0, ACTIVATE); g.run(60)
        check(f"  {what}: the Toons stay, two cards of the Deck go", standing(g) == [SKULL, MERMAID] and standing(g, 1) == [] and in_pile(g, 0, DECK) == deck[2:] and dead(g) == sorted([a, h]), state(g))
    d.case([a], [SKULL, b], hand=[raigeki, 22]); kingdom(d, 1); pile(g, 1, DECK, deck); g.run(6); use(d, 0, ACTIVATE); g.run(60); check("  the opponent's Toon under Raigeki: the same", standing(g, 1) == [SKULL] and in_pile(g, 1, DECK) == deck[1:], (state(g), in_pile(g, 1, DECK)))
    d.case([a], [SKULL, b], hand=[raigeki, 22]); kingdom(d, 0); pile(g, 1, DECK, deck); g.run(6); use(d, 0, ACTIVATE); g.run(60); check("  not when the Kingdom is the other side's", standing(g, 1) == [], state(g))
    d.case([SKULL], [b], hand=[hole, 22], deck=[31]); kingdom(d); use(d, 0, ACTIVATE); g.run(60); check("  the last card of the Deck is never paid: destroyed", standing(g) == [] and size(g) == 1, state(g))
    # targets
    d.case([a], [SKULL], hand=[snatch, 22]); m = offered(g, 0); d.leave(); d.case([a], [SKULL], hand=[snatch, 22]); kingdom(d, 1); m2 = offered(g, 0); check("  Snatch Steal finds no target in its Toon", bool(m & ACTIVATE) and not m2 & ACTIVATE, (hex(m), hex(m2))); d.leave()
    d.case([a], [SKULL, b], hand=[change, 22]); kingdom(d, 1); hand(d, 0, ACTIVATE); g.until(lambda: message(g), "", 10, 30)
    for _ in range(6):
        if message(g): g.press("a", 40)
    to(g, 1, 0, 0); g.press("a", 40); to(g, 1, 0, 1); g.press("a", 60); settle(d); check("  Change of Heart: only the other monster can be chosen", b in standing(g) and standing(g, 1) == [SKULL], state(g))
    d.case([SKULL], [b], hand=[named("Axe of Despair")[0], 22]); kingdom(d); check("  its own Equip Cards can", bool(offered(g, 0) & ACTIVATE)); d.leave()
    g.sheet("toon_kingdom", 6)


def fights():
    """Battles: the Kingdom's protection, direct attacks, the turn it comes"""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); wall = cards(1, atk=2900, most=2900, least=1)[0] if False else cards(1, atk=2700)[0]; deck = [31, 32, 33, 34, 35, 36]
    d.case([wall], [SKULL]); kingdom(d, 1); pile(g, 1, DECK, deck); g.write(zone(1, 0) + 6, [2]); n = lp(g, 1); w = d.worth(1, 0)[0]
    big = 380 if atk(380) == 3000 else wall; ok = attack(d, 0, 0); g.run(100); d.resolve(); g.run(60)
    lost_ = atk(wall) - w; print("       ", wall, atk(wall), w, state(g), in_pile(g, 1, DECK), n - lp(g, 1))
    if lost_ > 0: check("destroyed by battle: the Toon stays, one card of the Deck goes, the damage counts", standing(g, 1) == [SKULL] and in_pile(g, 1, DECK) == deck[1:] and n - lp(g, 1) == lost_, (state(g), n - lp(g, 1)))
    d.case([802], [MERMAID]); kingdom(d, 1); pile(g, 1, DECK, deck); n = lp(g, 1); w = d.worth(1, 0)[0]; attack(d, 0, 0); g.run(100); d.resolve(); g.run(60)
    check("destroyed by battle: Toon Mermaid stays, one card of the Deck goes, the damage counts", standing(g, 1) == [MERMAID] and in_pile(g, 1, DECK) == deck[1:] and n - lp(g, 1) == atk(802) - w, (state(g), in_pile(g, 1, DECK), n - lp(g, 1), w))
    d.case([802], [MERMAID]); n = lp(g, 1); attack(d, 0, 0); g.run(100); check("  without the Kingdom: destroyed", standing(g, 1) == [], state(g))
    d.case([802], [a]); kingdom(d, 1); pile(g, 1, DECK, deck); attack(d, 0, 0); g.run(100); check("  another monster: destroyed", standing(g, 1) == [] and size(g, 1) == 6, state(g))
    # direct attacks
    for why, w, t, direct in (("Toon World, no Toon over there", 1, [802], True), ("no Toon World", 0, [a], False), ("a Toon over there", 1, [ALLIGATOR, MERMAID], False)):
        d.case([MAGE], t); (world(d) if w else None); n = lp(g, 1); ok = attack(d, 0, None if direct else 0); g.run(120); check(f"Toon Dark Magician, {why}: {'directly' if direct else 'the monster is attacked'}", (n - lp(g, 1) == 2500 and standing(g, 1) == t) if direct else (len(standing(g, 1)) == len(t) - 1), (n - lp(g, 1), state(g)))
    d.case([MAGE], [802]); kingdom(d); n, m = lp(g, 1), lp(g, 0); attack(d, 0, None); g.run(120); check("  with Toon Kingdom: directly, for 3000, without a price", n - lp(g, 1) == 3000 and lp(g, 0) == m, (n - lp(g, 1), m - lp(g, 0)))
    d.case([SKULL], [802]); kingdom(d); n, m = lp(g, 1), lp(g, 0); attack(d, 0, None); g.run(300); check("  Toon Summoned Skull with Toon Kingdom: directly, for 500 Life Points as ever", n - lp(g, 1) == 3000 and m - lp(g, 0) == 500, (n - lp(g, 1), m - lp(g, 0)))
    d.case([a, b], [], hand=[MAGE, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, MAGE); d.resolve(); g.run(150); there = MAGE in standing(g); check("  Tribute Summoned like any monster, without Toon World", there, state(g)); check("  no attack in the turn it comes", there and not in_battle(d, on_field(g, 0).index(MAGE)), state(g))
    d.case([MAGE], []); check("  (later it may)", in_battle(d, 0))
    g.sheet("toon_fights", 6)


def leaves():
    """Toon World and Toon Kingdom leave the field"""
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); mst, mountain = named("Mystical Space Typhoon", "Mountain")
    def kill(z, p=0): hand(d, 0, ACTIVATE); g.until(lambda: message(g), "", 10, 30); [g.press("a", 40) for _ in range(6) if message(g)]; to(g, p, 10 if z == 10 else 5, 0 if z == 10 else z - 5); g.press("a", 60); settle(d); g.run(60)
    d.case([SKULL, a, MAGE], [b], hand=[mst, 22]); kingdom(d); kill(10); check("Toon Kingdom destroyed: Toon Summoned Skull goes with it, Toon Dark Magician stays", on_field(g, 0)[10] == 0 and standing(g) == [a, MAGE] and dead(g) == sorted([mst, KINGDOM, SKULL]), state(g))
    d.case([SKULL, a], [b], hand=[mst, 22]); world(d); kill(8); check("Toon World destroyed: as ever", standing(g) == [a] and WORLD in dead(g), state(g))
    d.case([SKULL, a], [b], hand=[mst, 22]); world(d); kingdom(d); kill(8); check("  the Kingdom remains: the Toon too", standing(g) == [SKULL, a] and WORLD in dead(g), state(g))
    d.case([SKULL, a], [b], hand=[mst, 22]); world(d); kingdom(d); kill(10); check("  the World remains: the Toon too", standing(g) == [SKULL, a] and KINGDOM in dead(g), state(g))
    d.case([SKULL, a], [b], hand=[mountain, 22]); kingdom(d); use(d, 0, ACTIVATE); g.run(60); check("another Field Spell takes its place: the Toon goes", on_field(g, 0)[10] == mountain and standing(g) == [a], state(g))
    d.case([a], [SKULL, b], hand=[mst, 22]); kingdom(d, 1); kill(10, 1); check("the opponent's Kingdom: its Toon goes", standing(g, 1) == [b], state(g))
    g.sheet("toon_leaves", 6)


def hand_():
    """Comic Hand"""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); mst, hole = named("Mystical Space Typhoon", "Heavy Storm"); obelisk = 1146
    d.case([a], [802, b], hand=[22, COMIC, 23]); world(d); ok = comic(d, 1, 0); check("Comic Hand: the opponent's Blue-Eyes changes sides", ok and 802 in standing(g) and standing(g, 1) == [b] and COMIC in on_field(g, 0)[5:10] and in_pile(g, 0, HAND) == [22, 23], state(g))
    z = on_field(g, 0).index(802) if 802 in standing(g) else 0; n, m = lp(g, 1), lp(g, 0); attack(d, z, None); g.run(120); check("  it attacks directly, without a price", n - lp(g, 1) == 3000 and lp(g, 0) == m and standing(g, 1) == [b], (n - lp(g, 1), m - lp(g, 0), state(g)))
    d.case([a], [802, b], hand=[COMIC, 22]); kingdom(d); ok = comic(d); z = on_field(g, 0).index(802) if 802 in standing(g) else 0; check("  with Toon Kingdom: 500 more, it is a Toon", ok and d.worth(0, z) == (3500, 3000), (d.worth(0, z), state(g)))
    d.case([a], [802, MERMAID], hand=[COMIC, 22]); world(d); ok = comic(d); z = on_field(g, 0).index(802) if 802 in standing(g) else 0; attack(d, z, 1); g.run(120); check("  a Toon over there: no direct attack", ok and standing(g, 1) == [], state(g))
    for why, w, t in (("no Toon World", 0, [802]), ("no monster", 1, [])): d.case([a], t, hand=[COMIC, 22]); (world(d) if w else None); check(f"  {why}: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([a], [802], hand=[COMIC, 22]); world(d, 1); check("  the opponent's Toon World is not enough", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([a, a, a, a, a], [802], hand=[COMIC, 22]); world(d); check("  no free zone: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([a], [SKULL], hand=[COMIC, 22]); world(d); kingdom(d, 1); check("  a Toon under the opponent's Kingdom: no target", not offered(g, 0) & ACTIVATE); d.leave()
    def typhoon(i, p, row, z): hand(d, i, ACTIVATE); g.until(lambda: message(g), "", 10, 30); [g.press("a", 40) for _ in range(6) if message(g)]; to(g, p, row, z); g.press("a", 60); settle(d); g.run(100); d.resolve(); g.run(60)
    d.case([a], [802, b], hand=[COMIC, mst, 22]); world(d); comic(d); typhoon(0, 0, 5, on_field(g, 0)[5:10].index(COMIC)); check("Comic Hand destroyed: the monster goes back", 802 in standing(g, 1) and standing(g) == [a] and COMIC in dead(g), state(g))
    d.case([a], [802, b], hand=[COMIC, mst, 22]); world(d); comic(d); typhoon(0, 0, 5, 3); check("Toon World destroyed: Comic Hand too, the monster goes back", 802 in standing(g, 1) and standing(g) == [a] and dead(g) == sorted([COMIC, WORLD, mst]), state(g))
    d.case([a], [802, b], hand=[COMIC, mst, 22]); world(d); kingdom(d); comic(d); typhoon(0, 0, 5, 3); check("  not while Toon Kingdom is there", 802 in standing(g) and COMIC in on_field(g, 0)[5:10], state(g))
    d.case([a], [802, b], hand=[COMIC, 22], deck=[22] * 9); world(d); comic(d); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); through(d); g.run(60); check("  the next turn: still there", 802 in standing(g) and COMIC in on_field(g, 0)[5:10], state(g))
    d.case([a], [obelisk], hand=[COMIC, 22]); world(d); print("       Obelisk:", hex(offered(g, 0))); d.leave()
    g.sheet("comic_hand", 6)


def mage():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    for w in (SKULL, RYURAN, MERMAID, DRAGON):
        d.case([MAGE, a], [b], hand=[22, WORLD, 23], deck=[24, w, 25]); ok = monster(d, 0, lists=L); check(f"Toon Dark Magician: {name_of(w)} out of the Deck", ok and w in standing(g) and dead(g) == [WORLD] and in_pile(g, 0, HAND) == [22, 23], state(g))
    check("  once per turn", not act(d, 0)); d.leave()
    d.case([MAGE], [b], hand=[MERMAID, 22, CONTENTS], deck=[24, SKULL, WORLD, 25]); ok = monster(d, 0, lists=L, pick=[1], no=[0x6C]); check("  No: a Toon Spell Card is Set out of the Deck, the chosen card goes", ok and WORLD in on_field(g, 0)[5:10] and not up(g, 0, on_field(g, 0).index(WORLD)) and dead(g) == [CONTENTS] and in_pile(g, 0, HAND) == [MERMAID, 22], state(g))
    d.case([MAGE], [b], hand=[MERMAID, 22, 23], deck=[24, KINGDOM, 25]); ok = monster(d, 0, lists=L); check("  no Toon monster in the Deck: at once the Spell; Toon Kingdom into the Field Zone", ok and on_field(g, 0)[10] == KINGDOM and not up(g, 0, 10) and in_pile(g, 0, HAND) == [22, 23], state(g))
    d.case([MAGE], [b], hand=[MERMAID, 22, 23], deck=[24, WORLD, 25]); monster(d, 0, lists=L); z = on_field(g, 0).index(WORLD) - 5 if WORLD in on_field(g, 0) else 0; ok = field_action(d, z); g.run(60); check("  and it can be activated", ok and up(g, 0, 5 + z), state(g))
    for why, h, k in (("no Toon card in the hand", [22, COMIC], [SKULL]), ("only itself and other cards in the Deck", [MERMAID], [MAGE, 22, COMIC])): d.case([MAGE], [b], hand=h, deck=k); r = act(d, 0); d.leave(); check(f"  {why}: not offered", not r)
    d.case([MAGE, a, a, a, a], [b], hand=[MERMAID], deck=[SKULL, 22]); check("  no free zone and no Spell: not offered", not act(d, 0)); d.leave()
    g.sheet("toon_magician", 6)


def places():
    """Cards that go from the hand to the field by themselves: the right one goes, wherever it lies in the hand (wrong in 0.17 and 0.18)"""
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); RED, METAL, pet = 1061, 1170, PET
    d.case([-a], [RED], hand=[22]); pile(g, 1, HAND, [23, 24, METAL]); pile(g, 1, DECK, [22] * 9); pile(g, 0, DECK, [22] * 9); g.run(4); computer_turn(d); f, h = on_field(g, 1), in_pile(g, 1, HAND)
    check("the computer's Black Metal Dragon, third in its hand", METAL in f[5:10] and METAL not in h and {23, 24} <= set(h + f), (f, h))
    d.case([QUEEN], [], hand=[22, 23, STORM], deck=[22] * 9); pile(g, 1, HAND, [22]); lay(g, 1, 0, pet, True); pile(g, 1, DECK, [22] * 9); g.run(10); g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60); k = lambda: bool(g.u8(zone(1, 0) + 0x91) & 8)
    for _ in range(300):
        if phase(g)[0] == 1 and k(): break
        if message(g): g.press("a", 30)
        else: g.run(6)
    g.run(30); check("Feather Storm in the computer's turn, third in the hand", k() and in_pile(g, 0, HAND)[:2] == [22, 23] and STORM not in in_pile(g, 0, HAND), state(g))
    g.sheet("toon_places", 4)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); wall = cards(1, atk=2700)[0]
    def turn(mine, theirs, h, deck=(22,) * 20, my_spells=(), before=lambda: 0):
        d.case(list(mine), list(theirs), list(my_spells), [], hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, DECK, list(deck)); pile(g, 0, DECK, [22] * 9); before(); n = lp(g, 0)
        g.run(4); computer_turn(d); g.shot(); return on_field(g, 1), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND), n - lp(g, 0)
    r = turn([wall], [], [23, CONTENTS], deck=[22, 24, KINGDOM, MERMAID, *[23] * 16]); check("the computer: Table of Contents brings Toon Kingdom, and that is played", CONTENTS in r[1] and r[0][10] == KINGDOM, r)
    r = turn([wall], [], [23, KINGDOM, MERMAID]); check("  Kingdom, then Toon Mermaid out of the hand", r[0][10] == KINGDOM and MERMAID in r[0][:5], r)
    r = turn([wall], [b], [23, COMIC], before=lambda: world(d, 1)); check("  Comic Hand takes the strong monster and attacks directly", wall in r[0][:5] and COMIC in r[0] and r[3] >= atk(wall), (r, on_field(g, 0)))
    r = turn([wall], [b], [23, COMIC]); check("  not without Toon World", COMIC in r[2], r)
    r = turn([wall], [MAGE], [23, CONTENTS, MERMAID], deck=[22, DRAGON, *[23] * 18], before=lambda: kingdom(d, 1)); check("  Toon Dark Magician brings Blue-Eyes Toon Dragon and attacks past the player's monster", DRAGON in r[0] + r[2] and r[3] >= 3000, r); print("       ", r)
    r = turn([wall], [SKULL], [23], before=lambda: kingdom(d, 1)); check("  Toon Summoned Skull attacks directly", r[3] >= 2500, r)
    g.sheet("toon_computer_2", 4)


PARTS = dict(shown=shown, contents=contents, realm=realm, fights=fights, leaves=leaves, comic=hand_, mage=mage, places=places, computer=computer)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
