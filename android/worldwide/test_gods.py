#!/usr/bin/env python3
"""Plays the Egyptian Gods and their quests in an emulator (mGBA).

usage: test_gods.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct, tomllib, os
import test_wwe as T
from test_converge import *
from test_others import hand, play, SET, SUMMON, ACTIVATE

from test_animations import LIST, watch

SLIFER, OBELISK, RA, GODS, SUN = 1145, 1146, 1158, 0x0202DF00, 52                                      # GODS: struct Gods in hack/gods.c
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


def deck(card=SLIFER, fusion=False):
    """Out of the trunk into the deck, through the save, into a duel. Nothing else is in the trunk, so he is the first in its list."""
    PLACE_ = 1 << (14 if fusion else 10); g = T.Game(1); g.map(); at = lambda c: T.SAVE + 8 + 4 * c
    for c in range(1, 1160): g.write(at(c), struct.pack("<H", g.u16(at(c)) & ~1023))
    out = next(c for c in range(1, 1087) if g.u16(at(c)) >> 10 & 3); g.write(at(out), struct.pack("<H", g.u16(at(out)) - (1 << 10)))        # and one place in the deck
    g.write(at(card), [1]); g.press("r", 60); g.press("a", 90); g.shot(); g.press("a", 60); g.shot()
    for k in ("right", "a", "a"): g.press(k, 60); g.shot()
    check(f"{name_of(card)} goes from the trunk into the {'Fusion Deck' if fusion else 'deck, not into the Fusion Deck'}", g.u16(at(card)) == PLACE_, hex(g.u16(at(card))))
    for _ in range(3): g.press("b", 60); g.shot()
    g.map(); g = T.Game(chip=g.chip()); g.map(); check("saved and loaded", g.u16(at(card)) == PLACE_, hex(g.u16(at(card))))
    g.to_duel(); check("he is in the deck of the next duel", (in_pile(g, 0, FUSION) if fusion else in_pile(g, 0, DECK) + in_pile(g, 0, HAND)).count(card) == 1, in_pile(g, 0, HAND)); g.sheet(f"deck_{card}", 4)


def act(d, z):
    """Activates the monster's effect in its menu. -> offered?"""
    g = d.g; to(g, 0, 0, z); g.press("a", 60); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; g.shot()
    if not m & ACTIVATE: g.press("b", 50); return False
    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
    g.press("a", 60); return True
def in_battle(d, z):
    """The menu of the monster in the Battle Phase: may it attack?"""
    g = d.g
    if phase(g)[1] != 3: g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60)
    to(g, 0, 0, z); g.press("a", 60); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; g.shot(); g.press("b", 50); return bool(m & 0x80)


def obelisk():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); big = cards(1, atk=3000)[0]
    d.case(hand=[OBELISK, 22]); to(g, 0, 11, 0); g.press("a", 60); g.press("a", 80); g.shot()
    d.case([a, b, c], hand=[OBELISK, 22]); ok = god_summon(d); d.resolve(); f = on_field(g, 0)[:5]
    check("three Tributes: Obelisk, 4000 and 4000", ok and OBELISK in f and d.worth(0, f.index(OBELISK)) == (4000, 4000) and sorted(in_pile(g, 0, GRAVE)) == sorted([a, b, c]), f)
    d.case([OBELISK, a, b, c], [big, -e, 24]); ok = act(d, 0); d.resolve([(0, 0, 1), (0, 0, 3)]); g.run(150); d.resolve(); g.shot()
    check("his effect: two chosen monsters are Tributed, all of the opponent's destroyed, face-down too", ok and on_field(g, 0)[:5] == [OBELISK, 0, b, 0, 0] and not any(on_field(g, 1)[:5]) and sorted(in_pile(g, 1, GRAVE)) == sorted([big, e, 24]), (ok, on_field(g, 0)[:5], on_field(g, 1)[:5]))
    check("  no attack in this turn", not in_battle(d, 0)); check("  the other monster may attack", in_battle(d, 2))
    g.press("b", 60); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [24] * 20); computer_turn(d); f = on_field(g, 0)[:5]; check("  in the next turn he may again", f[0] == OBELISK and in_battle(d, 0), f)
    d.case([OBELISK, a, b], [big]); ok = act(d, 0); d.resolve([(0, 0, 0)]); g.press("b", 60); d.resolve(); check("he cannot be his own Tribute, B stops: nothing is lost", ok and on_field(g, 0)[:3] == [OBELISK, a, b] and on_field(g, 1)[0] == big, (ok, on_field(g, 0)[:5], on_field(g, 1)[0]))
    check("  and he may still attack", in_battle(d, 0))
    d.case([OBELISK, a], [big]); check("one other monster: not offered", not act(d, 0))
    d.case([OBELISK, a, b], []); check("nothing to destroy: not offered", not act(d, 0))
    d.case([OBELISK], [big]); battle(d, 0, 0); check("in battle: 1000 against 3000", points(g, 1) == 7000 and OBELISK in on_field(g, 0), points(g, 1))
    g.sheet("obelisk", 5)


# Not here: Nobleman of Crossout, which is wasted on any face-up monster chosen with it, in the original game too; Bell of Destruction, a Trap.
def targets(who):
    """Cards that target. Against Obelisk alone they cannot be activated; next to him the cursor takes the other one only."""
    d = Duel(later=True); learn(d); g = d.g; w = cards(1, atk=1500, level=4)[0]
    CASES = dict(theirs=[("Change of Heart", 1), ("Snatch Steal", 1), ("Tribute to The Doomed", 1), ("Offerings to the Doomed", 1)], more=[("Rush Recklessly", 0), ("Stop Defense", 1), ("Block Attack", 1)] )[who]
    for c, side in CASES:
        n = named(c)[0]; back = c in ("Stop Defense", "Nobleman of Crossout")
        def case(*l):
            d.case([], list(l), hand=[n, 23, 24]) if side else d.case(list(l), [], hand=[n, 23, 24])
            for z in range(len(l)):
                if c == "Stop Defense": g.write(zone(side, z) + 6, [g.u8(zone(side, z) + 6) | 1])
        W = -w if c == "Nobleman of Crossout" else w
        case(W); ordinary = hand(d, 0, ACTIVATE); d.leave()
        case(OBELISK); alone = hand(d, 0, ACTIVATE); d.leave()
        if not ordinary: print(f"  NOT TESTED  {c}: cannot be activated from the hand at all here"); continue
        case(OBELISK, W); before = [bytes(g.read(zone(side, 0) + 4, 0x90)), points(g, 0), points(g, 1)]
        offered = hand(d, 0, ACTIVATE); g.press("a", 60)
        for _ in range(12):                                         # up to the cursor, then on Obelisk
            if not message(g): break
            g.press("a", 40)
        to(g, side, 0, 0); g.press("a", 60); g.shot(); g.run(60); still = on_field(g, side)[0] == OBELISK and n in on_field(g, 0)[5:10] + in_pile(g, 0, HAND)
        to(g, side, 0, 1); g.press("a", 60); d.resolve([(side, 0, 1)] * 3); g.run(200); d.resolve([(side, 0, 1)] * 3)
        check(f"{c}: ordinary monster yes, Obelisk alone no, next to him he is refused and untouched", ordinary and not alone and offered and still and on_field(g, side)[0] == OBELISK and d.worth(side, 0)[0] == 4000 and n in in_pile(g, 0, GRAVE) + on_field(g, 0)[5:10], (ordinary, alone, offered, still, on_field(g, side)[:5], on_field(g, 0)[:10], in_pile(g, 0, GRAVE)))
    g.sheet("targets_" + who, 6)


def untargeted():
    """What does not target takes him like any other: Dark Hole, Fissure."""
    d = Duel(later=True); learn(d); g = d.g
    for c in ("Raigeki", "Fissure"):
        d.case([], [OBELISK], hand=[named(c)[0], 23]); ok = play(d, 0, ACTIVATE); g.run(300); d.resolve(); check(f"{c} destroys him", ok and OBELISK in in_pile(g, 1, GRAVE), (ok, on_field(g, 1)[:5]))
    again = named("Monster Reborn")[0]; d.case([], [], hand=[again, 23], grave=[OBELISK]); reborn(d); check("Monster Reborn brings him (he is no target there: it chooses in the Graveyard)", OBELISK in on_field(g, 0)[:5])
    pile(g, 1, HAND, [22]); pile(g, 1, DECK, [24] * 20); computer_turn(d); check("  and he leaves in the End Phase", OBELISK in in_pile(g, 0, GRAVE))
    cylinder = named("Magic Cylinder")[0]
    for m, want in ((OBELISK, False), (cards(1, atk=3000)[0], True)):
        d.case([m], [], their_spells=[-cylinder]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, None); g.run(200); d.resolve(); used = cylinder in in_pile(g, 1, GRAVE)
        check(f"the computer's Magic Cylinder against {'Obelisk' if m == OBELISK else 'another monster'}: {'activated' if want else 'not activated, 4000 damage'}", used == want and points(g, 1) == (8000 if want else 4000), (used, points(g, 0), points(g, 1)))


def computer_obelisk():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); big = cards(1, atk=3000)[0]
    def turn(mine, theirs, hand): field(d, mine, theirs, hand=[22], their_hand=hand); pile(g, 1, DECK, [24] * 20); return computer_turn(d)
    turn([big], [a, b, c], [OBELISK, 22]); check("the computer Summons Obelisk", OBELISK in on_field(g, 1)[:5], on_field(g, 1)[:5]); check("  and attacks with him", big in in_pile(g, 0, GRAVE), (on_field(g, 0)[:5], points(g, 0)))
    turn([big, big, big], [OBELISK, a, b], []); check("against three monsters it uses his effect with two others, and does not attack with him", not any(on_field(g, 0)[:5]) and OBELISK in on_field(g, 1)[:5] and a in in_pile(g, 1, GRAVE) and b in in_pile(g, 1, GRAVE) and points(g, 0) > 4000, (on_field(g, 0)[:5], on_field(g, 1)[:5], points(g, 0)))
    turn([big], [OBELISK, a, b], []); check("against one weaker monster it attacks instead", a in on_field(g, 1)[:5] + in_pile(g, 1, GRAVE) and big in in_pile(g, 0, GRAVE) and points(g, 0) < 8000, (on_field(g, 0)[:5], on_field(g, 1)[:5], points(g, 0)))
    for card in ("Change of Heart", "Snatch Steal", "Tribute to The Doomed"):
        n = named(card)[0]
        turn([OBELISK], [], [n, 22, 22]); alone = on_field(g, 0)[0] == OBELISK and OBELISK not in on_field(g, 1)
        turn([big], [], [n, 22, 22]); other = big not in on_field(g, 0)[:5]
        turn([OBELISK, big], [], [n, 22, 22]); beside = OBELISK in on_field(g, 0)[:5]
        check(f"the computer's {card}: never at Obelisk" + ("" if other else " (it did not play it against another monster either)"), alone and beside, (alone, other, beside, on_field(g, 0)[:5]))
    g.sheet("obelisk_computer", 6)


def life(g, p, n): g.write(T.SIDE(p), struct.pack("<H", n)); g.run(2)
def swap(g, answer):
    """The question of the Life Points, once it is on the screen."""
    g.until(lambda: message(g), "", 100, 5); g.run(20); g.shot()
    if not answer: g.press("right", 20)
    g.press("a", 60); g.until(lambda: points(g, 0) == (100 if answer else 8000), "", 80, 5); g.run(60)


def ra():
    """His summon, the Life Points, the 1000 for a monster, what he cannot do."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); big = cards(1, atk=3000)[0]; again, trap = named("Monster Reborn", "Trap Hole")
    d.case(hand=[RA, 22]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.shot(); g.press("a", 80); g.shot(); check("without three monsters: no Summon, no Set", not hand(d, 0, SUMMON) and not hand(d, 0, SET))
    d.case([a, b, c], hand=[RA, 22]); ok = god_summon(d); swap(g, True); d.resolve(); f = on_field(g, 0)[:5]; z = f.index(RA) if RA in f else 0; g.shot()
    check("three Tributes, all but 100 Life Points: 7900 and 7900", ok and RA in f and points(g, 0) == 100 and d.worth(0, z) == (7900, 7900) and sorted(in_pile(g, 0, GRAVE)) == sorted([a, b, c]), (f, points(g, 0), d.worth(0, z)))
    check("  with 100 left his other effect is not offered", not act(d, z)); g.press("b", 60); d.resolve()
    pile(g, 1, HAND, [22]); pile(g, 1, DECK, [24] * 20); computer_turn(d); check("  it stays in the next turns", RA in on_field(g, 0)[:5] and d.worth(0, on_field(g, 0).index(RA))[0] == 7900, (on_field(g, 0)[:5], points(g, 0)))
    d.case([a, b, c], hand=[RA, 22]); ok = god_summon(d); swap(g, False); d.resolve(); f = on_field(g, 0)[:5]; z = f.index(RA) if RA in f else 0
    check("answered No: 0 and 0, nothing paid", ok and RA in f and points(g, 0) == 8000 and d.worth(0, z) == (0, 0), (f, points(g, 0), d.worth(0, z)))
    d.case([a, b, c], [], hand=[RA, 22]); life(g, 0, 100); ok = god_summon(d); g.run(60); d.resolve(); f = on_field(g, 0)[:5]; check("with 100 Life Points nothing is asked", RA in f and points(g, 0) == 100 and not message(g), (f, points(g, 0)))
    d.case([a, b, c], [], hand=[RA, 22]); life(g, 0, 12000); ok = god_summon(d); swap(g, True); d.resolve(); f = on_field(g, 0)[:5]; z = f.index(RA) if RA in f else 0; to(g, 0, 0, z); g.run(30); g.shot(); check("12000 Life Points: 11900 (two digits of it in front of the place the others need)", points(g, 0) == 100 and g.u16(GODS + SUN + 2 * z) == 11900, (d.worth(0, z), g.u16(GODS + SUN + 2 * z))); g.press("a", 60); g.shot(); g.press("b", 40)
    d.case([RA, a], [big, -e]); ok = act(d, 0); g.shot(); d.resolve([(1, 0, 0)]); g.run(100); d.resolve(); check("1000 Life Points: a chosen monster is destroyed", ok and points(g, 0) == 7000 and on_field(g, 1)[0] == 0 and on_field(g, 1)[1] != 0 and in_pile(g, 1, GRAVE) == [big], (ok, points(g, 0), on_field(g, 1)[:3]))
    ok = act(d, 0); d.resolve([(1, 0, 1)]); g.run(100); d.resolve(); check("  again in the same turn, a face-down one", ok and points(g, 0) == 6000 and not any(on_field(g, 1)[:5]), (points(g, 0), on_field(g, 1)[:3]))
    d.case([RA, a], [big]); ok = act(d, 0); g.run(40); g.press("b", 60); d.resolve(); check("  B: nothing is paid, nothing destroyed", ok and points(g, 0) == 8000 and on_field(g, 1)[0] == big, (points(g, 0), on_field(g, 1)[:2]))
    d.case([RA, a], [big]); life(g, 0, 1000); check("  not with 1000 Life Points", not act(d, 0))
    d.case([RA], [OBELISK, a]); ok = act(d, 0); g.run(40); to(g, 1, 0, 0); g.press("a", 60); still = on_field(g, 1)[0] == OBELISK and points(g, 0) == 8000; g.press("b", 60); d.resolve(); check("  Obelisk cannot be chosen", ok and still, (on_field(g, 1)[:2], points(g, 0)))
    d.case(hand=[again, 22]); pile(g, 0, GRAVE, [RA]); check("Monster Reborn does not find him", not hand(d, 0, ACTIVATE))
    d.case([a, b, c], hand=[RA, 22]); d.g.run(4); pile(g, 1, HAND, [22]); g.run(4)
    g.sheet("ra", 6)


def ra_changes():
    """What becomes of the paid ATK when he changes sides, is turned face-down or leaves."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); heart = named("Change of Heart")[0]
    d.case([a, b, c], hand=[RA, 22]); god_summon(d); swap(g, True); d.resolve(); f = on_field(g, 0)[:5]; z = f.index(RA) if RA in f else 0
    pile(g, 1, HAND, [heart, 22]); pile(g, 1, DECK, [24] * 20); life(g, 1, 12000)
    computer_turn(d)
    f = on_field(g, 0)[:5]; check("the computer's Change of Heart: with his 7900 he hits the player" if points(g, 0) == 0 else "the computer did not take him", points(g, 0) == 0 or RA in f and d.worth(0, f.index(RA))[0] == 7900, (f, points(g, 0)))
    d.case([], [RA], hand=[heart, 22]); g.write(GODS + SUN + 2 * 5, struct.pack("<H", 5000)); g.write(GODS + SUN + 20 + 2 * 5, struct.pack("<H", g.u16(T.SIDE(1) + 0x28) & 0xFFF)); g.run(4); before = d.worth(1, 0)[0]
    ok = hand(d, 0, ACTIVATE); g.press("a", 60); g.press("a", 200); to(g, 1, 0, 0); g.press("a", 60); g.run(300); f = on_field(g, 0)[:5]; g.shot(); check("the player's Change of Heart: the ATK comes along", before == 5000 and ok and RA in f and d.worth(0, f.index(RA))[0] == 5000, (before, f, d.worth(0, f.index(RA)) if RA in f else 0))
    g.sheet("ra_changes", 4)


def computer_ra():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); big = cards(1, atk=3000)[0]
    def turn(mine, theirs, hand_, lp=8000, his=8000): field(d, mine, theirs, hand=[22], their_hand=hand_); life(g, 1, lp); life(g, 0, his); pile(g, 1, DECK, [24] * 20); return computer_turn(d)
    turn([big], [a, b, c], [RA, 22]); check("8000 Life Points: the computer Summons Ra, pays and attacks", RA in on_field(g, 1)[:5] and points(g, 1) == 100 and big in in_pile(g, 0, GRAVE) and points(g, 0) == 8000 - 4900, (on_field(g, 1)[:5], points(g, 0), points(g, 1)))
    turn([big], [a, b, c], [RA, 22], 3500); check("3500: he stays in the hand", RA in in_pile(g, 1, HAND) and points(g, 1) > 2000, (on_field(g, 1)[:5], points(g, 1)))
    turn([], [a, b, c], [RA, 22], 3500, 3000); check("3500, but the blow ends the duel: he comes", points(g, 0) == 0, (on_field(g, 1)[:5], points(g, 0), points(g, 1)))
    turn([big], [RA, a], [22], 8000); check("Ra on the field and 8000 Life Points: 1000 of them for the monster in his way", big in in_pile(g, 0, GRAVE) and points(g, 1) == 7000, (on_field(g, 0)[:5], points(g, 1)))
    g.sheet("ra_computer", 5)


PARTS = {k: v for k, v in list(globals().items()) if k in ("view", "summon", "effect", "special", "computer", "deck", "obelisk", "untargeted", "computer_obelisk", "ra", "ra_changes", "computer_ra")}
PARTS.update({f"deck_{c}": lambda c=c: deck(c, c in (1148, 1149)) for c in range(1147, 1160)}, targets_1=lambda: targets("theirs"), targets_2=lambda: targets("more"))
if __name__ == "__main__":
    T.main(__doc__, PARTS)
