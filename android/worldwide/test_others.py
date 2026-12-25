#!/usr/bin/env python3
"""Plays the added cards that are not Convergence Monsters, and Bone Mouse and Clown Zombie, in an emulator (mGBA).

usage: test_others.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: suppression monsters servants rituals spells computer plain
"""
import struct
import test_wwe as T
from test_converge import *

SUPPRESSION, AVENGER, COLLECTOR, LIGHT_, LORD, CALLING, OFFERING, RECOVERY, EYES, REBIRTH = range(1129, 1139)
MOUSE, CLOWN, SERVANT = 840, 859, 1075
SET, SUMMON, ACTIVATE = 0x10, 0x20, 0x40


def hand(d, i, bit):                                                # chooses an action in the menu of a card in the hand -> was it offered?
    g = d.g; to(g, 0, 11, i); g.press("a", 60); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; g.shot()
    if not m & bit: g.press("b", 50); return False
    for _ in range(bin(m & bit - 1).count("1")): g.press("right", 16)
    g.press("a", 60); return True
def play(d, i, bit, targets=()):                                    # and carries it out; a place on the field is asked for with A
    if not hand(d, i, bit): return False
    d.g.press("a", 60); d.resolve(targets); d.g.run(60); d.resolve(targets); return True
def field_action(d, z):                                             # activates a card that lies face-down, not since this turn only
    g = d.g; g.write(zone(0, 5 + z) + 0x91, [4]); to(g, 0, 5, z); g.press("a", 40); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; ok = bool(m & ACTIVATE); g.shot()
    if ok:
        for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
        g.press("a", 60); d.resolve()
    else: d.leave()
    return ok


def suppression():
    d = Duel(later=True); g = d.g; pot, reborn, mirror, raigeki = named("Pot of Greed", "Monster Reborn", "Mirror Force", "Raigeki")
    d.case([], [SUPPRESSION], [-raigeki], hand=[pot], deck=[22] * 9)
    check("Arcane Suppression: the opponent's Spell cannot be activated from the hand", not play(d, 0, ACTIVATE) and in_pile(g, 0, HAND) == [pot], in_pile(g, 0, HAND))
    check("  nor from the field", not field_action(d, 0) and on_field(g, 1)[0] == SUPPRESSION, on_field(g, 1)[:5])
    d.case([], [1], [-raigeki]); check("    (without it: yes)", field_action(d, 0) and on_field(g, 1)[0] == 0, on_field(g, 1)[:5])
    d.case([], [SUPPRESSION], hand=[pot]); ok = play(d, 0, SET); check("  but it can still be Set", ok and pot in on_field(g, 0)[5:10], on_field(g, 0)[5:10])
    d.case([], [-SUPPRESSION], hand=[pot], deck=[22] * 9); check("  face-down it stops nothing", play(d, 0, ACTIVATE) and len(in_pile(g, 0, HAND)) == 2, in_pile(g, 0, HAND))
    d.case([SUPPRESSION], [], hand=[pot], deck=[22] * 9); check("  its owner's Spells work", play(d, 0, ACTIVATE) and len(in_pile(g, 0, HAND)) == 2, in_pile(g, 0, HAND))
    # the computer holds Raigeki and Pot of Greed against it
    d.case([SUPPRESSION], [], ()); pile(g, 1, HAND, [raigeki, pot]); pile(g, 1, DECK, [22] * 20); g.run(5); computer_turn(d)
    check("  the computer cannot activate any either, and plays on", on_field(g, 0)[0] == SUPPRESSION and raigeki not in in_pile(g, 1, GRAVE) and pot not in in_pile(g, 1, GRAVE) and phase(g) == (0, 2), (on_field(g, 0)[:5], in_pile(g, 1, GRAVE), phase(g)))
    d.case([], [], ()); pile(g, 1, HAND, [pot]); pile(g, 1, DECK, [22] * 20); g.run(5); computer_turn(d); check("  without it the computer does", pot in in_pile(g, 1, GRAVE), in_pile(g, 1, GRAVE))
    lure = cards(1, most=1000, level=4)[0]
    d.case([lure, SUPPRESSION], [cards(1, atk=1900, level=4)[0]], [-mirror]); g.write(zone(0, 5) + 0x91, [4]); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 20); g.run(5)
    computer_turn(d)                                                # it attacks, and the game waits: a card to answer with?
    to(g, 0, 5, 0)
    for k in ("a", "right", "a"): g.press(k, 40); g.shot()
    g.run(300); check("  Trap Cards are not touched", mirror in in_pile(g, 0, GRAVE) and not any(on_field(g, 1)[:5]), (in_pile(g, 0, GRAVE), on_field(g, 1)[:5]))
    g.sheet("suppression", 6)


def monsters():
    d = Duel(later=True); learn(d); g = d.g; weak, strong = cards(1, most=1000, level=4, type=11)[0], cards(1, atk=2900)[0]; hole, raigeki, tribute = named("Dark Hole", "Raigeki", "Tribute to The Doomed")
    d.case([AVENGER], [weak]); battle(d, 0, 0)
    check("Crimson Avenger: 500 damage after it destroyed a monster by battle", points(g, 1) == 8000 - (atk(AVENGER) - atk(weak)) - 500 and points(g, 0) == 8000, (points(g, 0), points(g, 1)))
    d.case([AVENGER], [strong]); battle(d, 0, 0); check("  nothing when it loses", points(g, 1) == 8000 and points(g, 0) == 8000 - (atk(strong) - atk(AVENGER)), (points(g, 0), points(g, 1)))

    d.case([COLLECTOR, weak, weak], [strong, strong]); battle(d, 1, 0); lost = atk(strong) - atk(weak)
    check("Abyssal Collector: 300 Life Points when another monster goes to the Graveyard", points(g, 0) == 8000 - lost + 300, points(g, 0))
    battle(d, 2, 1); check("  only once per turn", points(g, 0) == 8000 - 2 * lost + 300, points(g, 0))
    big = cards(1, least=5, most=2200, type=11)[0] if cards(1, least=5, most=2200, type=11, few=True) else cards(1, least=5, most=2200)[0]
    d.case([COLLECTOR, weak, weak], [strong], [-hole]); field_action(d, 0); check("  nothing when it is destroyed as well (Dark Hole)", points(g, 0) == 8000 and not any(on_field(g, 0)[:5]), (points(g, 0), on_field(g, 0)[:5]))
    d.case([weak, 0, 0, 0], [COLLECTOR, weak]); battle(d, 0, 1); check("  the opponent's works for him only", points(g, 1) in (8000, 8300), points(g, 1))

    # Guardian of the Last Light: the computer destroys a monster of the player by an effect
    fissure = named("Fissure")[0]
    d.case([LIGHT_, weak], [], ()); pile(g, 1, HAND, [fissure]); pile(g, 1, DECK, [22] * 20); g.run(5); computer_turn(d)
    check("Guardian of the Last Light: 1000 Life Points after the opponent's Fissure", weak not in on_field(g, 0)[:5] and points(g, 0) == 9000, (on_field(g, 0)[:5], points(g, 0)))
    d.case([LIGHT_, weak], [strong]); battle(d, 1, 0); check("  nothing after a battle", points(g, 0) == 8000 - lost, points(g, 0))
    g.sheet("monsters", 6)


def servants():
    d = Duel(later=True); learn(d); g = d.g; strong = cards(1, atk=2900)[0]
    d.case([MOUSE], [strong], deck=[22, SERVANT, 23, SERVANT, 24]); battle(d, 0, 0); lost = atk(strong) - atk(MOUSE)
    check("Bone Mouse: a Skull Servant from the Deck to the hand", in_pile(g, 0, HAND) == [SERVANT] and sorted(in_pile(g, 0, DECK)) == [22, 23, 24, SERVANT] and points(g, 0) == 8000 - lost, (in_pile(g, 0, HAND), in_pile(g, 0, DECK), points(g, 0)))
    d.case([MOUSE], [strong], deck=[22, 23]); battle(d, 0, 0); check("  without one in the Deck nothing happens", in_pile(g, 0, HAND) == [] and quiet(g), in_pile(g, 0, HAND))
    d.case([], [], hand=[CLOWN], grave=[SERVANT, 22], deck=[22] * 5); ok = play(d, 0, SUMMON); f = on_field(g, 0)[:5]
    check("Clown Zombie: a Skull Servant from the Graveyard", ok and CLOWN in f and SERVANT in f and in_pile(g, 0, GRAVE) == [22], (ok, f, in_pile(g, 0, GRAVE)))
    d.case([], [], hand=[CLOWN, 22, SERVANT], deck=[22] * 5); ok = play(d, 0, SUMMON); f = on_field(g, 0)[:5]
    check("  or from the hand", ok and CLOWN in f and SERVANT in f and in_pile(g, 0, HAND) == [22], (ok, f, in_pile(g, 0, HAND)))
    d.case([], [], hand=[CLOWN, 22], deck=[22] * 5); ok = play(d, 0, SUMMON); check("  without one nothing is asked", ok and on_field(g, 0)[:5].count(0) == 4 and quiet(g), (ok, message(g), resolving(g), on_field(g, 0)[:5], g.read(zone(0, 0), 8).hex()))
    d.case([], [], hand=[CLOWN], grave=[SERVANT], deck=[22] * 5); ok = play(d, 0, SET); d.leave(); check("  Set: nothing", ok and not g.u32(zone(0, 0) + 4) >> 17 & 1 and on_field(g, 0)[:5].count(0) == 4 and quiet(g), (ok, message(g), resolving(g), on_field(g, 0)[:5], g.read(zone(0, 0), 8).hex()))
    d.case([LORD, 1], [], grave=[SERVANT, MOUSE, 22, SERVANT]); w = d.worth(0, 0); check("Lord of the Skull Servants: 600 ATK for each in the Graveyard", w[0] == 1800, w)
    d.case([LORD, 1], [cards(1, atk=1700, level=4)[0]], grave=[SERVANT, MOUSE, 22, SERVANT]); battle(d, 0, 0); check("  and in battle", on_field(g, 1)[0] == 0 and points(g, 1) == 7900, (on_field(g, 1)[:5], points(g, 1)))
    d.case([], []); pile(g, 1, HAND, [CLOWN]); pile(g, 1, GRAVE, [SERVANT]); pile(g, 1, DECK, cards(1, most=400, level=3) * 20); g.run(5); seen = computer_turn(d)
    check("the computer's Clown Zombie brings one too", any(SERVANT in f for f in seen), seen)
    g.sheet("servants", 6)


def rituals():
    d = Duel(later=True); g = d.g; soldier, ritual = named("Black Luster Soldier", "Black Luster Ritual"); big = cards(2, least=5, most=2200)
    d.case([], [], hand=[CALLING], deck=[22, soldier, 23, 24]); ok = play(d, 0, ACTIVATE)
    check("Ritual Calling: a Ritual Monster from the Deck to the hand", ok and in_pile(g, 0, HAND) == [soldier] and sorted(in_pile(g, 0, DECK)) == [22, 23, 24] and in_pile(g, 0, GRAVE) == [CALLING], (ok, in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    d.case([], [], hand=[CALLING], deck=[22, 23]); check("  without one in the Deck it cannot be activated", not play(d, 0, ACTIVATE))
    d.case([], [], hand=[RECOVERY], grave=[22, ritual, CALLING]); ok = play(d, 0, ACTIVATE)
    check("Forbidden Ritual Recovery: a Ritual Magic Card from the Graveyard to the hand", ok and in_pile(g, 0, HAND) == [ritual] and in_pile(g, 0, GRAVE) == [22, CALLING, RECOVERY], (ok, in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    d.case([], [], hand=[RECOVERY], grave=[22, CALLING]); check("  without one it cannot be activated", not play(d, 0, ACTIVATE))
    d.case(big, [], hand=[EYES, ritual, soldier], deck=[22] * 6); ok = play(d, 0, ACTIVATE)
    check("Thousand-Eyes Offering stays on the field", ok and EYES in on_field(g, 0)[5:10], (ok, on_field(g, 0)[5:10]))
    ok = hand(d, 0, ACTIVATE)
    for k in range(60):                                             # Black Luster Ritual: its monster, then the Tributes
        if quiet(g) and soldier in on_field(g, 0)[:5]: break
        g.shot()
        for z in range(5):
            if on_field(g, 0)[z] in big: to(g, 0, 0, z); break
        g.press("a", 40)
    g.run(120); d.resolve(); check("  one card for a Ritual Summon", ok and soldier in on_field(g, 0)[:5] and in_pile(g, 0, HAND) == [22], (ok, on_field(g, 0)[:5], in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    d.case([], [], hand=[1, 23], deck=[22] * 6); lay(g, 0, 5, EYES); play(d, 0, SUMMON); check("  nothing for another summon", 1 in on_field(g, 0)[:5] and in_pile(g, 0, HAND) == [23], (on_field(g, 0)[:5], in_pile(g, 0, HAND)))
    g.sheet("rituals", 6)


def spells():
    d = Duel(later=True); g = d.g; small, high = cards(1, level=4, atk=1500)[0], cards(1, least=7, type=1)[0]
    d.case([], [], hand=[OFFERING], grave=[high, small]); ok = play(d, 0, ACTIVATE); f = on_field(g, 0)[:5]
    check("Sacrificial Offering: a Level 4 or lower monster from the Graveyard", ok and small in f and in_pile(g, 0, GRAVE) == [high, OFFERING], (ok, f, in_pile(g, 0, GRAVE)))
    d.case([], [], hand=[OFFERING], grave=[high]); check("  not with higher ones alone", not play(d, 0, ACTIVATE))
    d.case([1, 1, 1, 1, 1], [], hand=[OFFERING], grave=[small]); check("  not without a free place", not play(d, 0, ACTIVATE))
    l = [high, small, 1, 22, 23, 24]
    d.case([], [], hand=[REBIRTH], grave=l, deck=[40, 41, 42]); ok = play(d, 0, ACTIVATE); h, k, gr = in_pile(g, 0, HAND), in_pile(g, 0, DECK), in_pile(g, 0, GRAVE)
    check("Graveyard Rebirth: 5 cards into the Deck, then 2 are drawn", ok and len(h) == 2 and len(k) == 6 and len(gr) == 2 and gr[-1] == REBIRTH and sorted(h + k + gr) == sorted(l + [40, 41, 42, REBIRTH]), (ok, h, k, gr))
    d.case([], [], hand=[REBIRTH], grave=l[:4]); check("  not with 4 cards", not play(d, 0, ACTIVATE))
    d.case([], [], hand=[REBIRTH], grave=l[:5], deck=[]); ok = play(d, 0, ACTIVATE); check("  with exactly 5 and an empty Deck", ok and len(in_pile(g, 0, HAND)) == 2 and in_pile(g, 0, GRAVE) == [REBIRTH], (ok, in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    g.sheet("spells", 6)


def computer():                                                     # each of the five Spell Cards in the computer's hand
    d = Duel(later=True); g = d.g; soldier, ritual = named("Black Luster Soldier", "Black Luster Ritual"); small = cards(1, level=4, atk=1500)[0]
    for c, grave, deck in ((CALLING, [], [22] * 5 + [soldier] + [22] * 4), (OFFERING, [small], [22] * 9), (RECOVERY, [ritual], [22] * 9), (REBIRTH, [1, 22, 23, 24, small], [22] * 9)):
        d.case([], []); pile(g, 1, HAND, [c]); pile(g, 1, GRAVE, grave); pile(g, 1, DECK, deck); g.run(5); seen = computer_turn(d); gr, h, k = in_pile(g, 1, GRAVE), in_pile(g, 1, HAND), in_pile(g, 1, DECK)
        ok = {CALLING: soldier in h, OFFERING: any(small in f for f in seen), RECOVERY: ritual in h, REBIRTH: small not in gr}[c]
        check(name_of(c) + ": the computer uses it, and the duel goes on", c in gr and ok and phase(g) == (0, 2) and quiet(g), (gr, h, seen, phase(g)))
    d.case([], []); pile(g, 1, HAND, [EYES, EYES]); pile(g, 1, DECK, [22] * 9); g.run(5); computer_turn(d); f = on_field(g, 1)[5:10]
    check(name_of(EYES) + ": one is laid open", any(x == EYES and g.u8(zone(1, 5 + z) + 6) & 2 for z, x in enumerate(f)), f)
    g.sheet("others_computer", 6)


def plain():                                                        # the six without an effect, and what the cards show
    d = Duel(later=True); learn(d); g = d.g
    for c in range(1139, 1145):
        d.case([c, 1], []); w = d.worth(0, 0); check(f"{name_of(c)}: {atk(c)} / {dfn(c)}", w == (atk(c), dfn(c)), w)
        d.case([], [], hand=[c]); to(g, 0, 11, 0); g.press("a", 60); g.press("a", 90); g.shot(); g.press("b", 60)
    for c in list(range(1129, 1139)) + [MOUSE, CLOWN]:
        d.case([], [], hand=[c]); to(g, 0, 11, 0); g.press("a", 60); g.press("a", 90); g.shot(); g.press("b", 60)
    g.sheet("plain", 6)


PARTS = dict(suppression=suppression, monsters=monsters, servants=servants, rituals=rituals, spells=spells, computer=computer, plain=plain)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
