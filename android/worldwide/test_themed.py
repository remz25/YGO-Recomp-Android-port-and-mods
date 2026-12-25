#!/usr/bin/env python3
"""Plays the themed cards (hack/themed.c) in an emulator (mGBA).

usage: test_themed.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import collections, os, struct, tomllib
import test_wwe as T
import test_converge as V
import test_city as Q
from test_economy import blk
from test_converge import *
from test_others import hand, play, SET, SUMMON, ACTIVATE
from test_gods import field, small, reborn
from test_progress import chosen; T.NET = True                       # DP without the 20 of each duel
from test_animations import LIST, watch
from test_wwe import check
E_ = tomllib.load(open(os.path.join(T.HERE, "economy.toml"), "rb"))["dp"]

CYBER, TWIN, END, BOND, GOLEM, ZABORG, GRANMARG, MOBIUS, THESTALOS, RAIZA, CAIUS = range(1147, 1158)
THEMED, SPECIAL = 0x0202DF80, 3                                     # struct Themed; the two Special Summons in the menu


def state(g): return struct.unpack("<12H4B2B", g.read(THEMED, 30))
def menu(d, row, z):
    g = d.g; to(g, 0, row, z); g.press("a", 60); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; g.shot(); return m
def pick(d, bit):                                                   # in the open menu
    m = d.g.u32(0x0201AB0C) >> 10 & 0xFFFF
    for _ in range(bin(m & bit - 1).count("1")): d.g.press("right", 16)
    d.g.press("a", 60)


def tribute(d, i, zone=0, targets=(), stop=False, bit=SUMMON):
    """Tribute Summon of the hand's card i with one Tribute, then its effect."""
    g = d.g
    if not hand(d, i, bit): return False
    g.press("a", 60); to(g, 0, 0, zone); g.press("a", 60)
    g.press("a", 60)
    d.resolve(targets, stop); g.run(120); d.resolve(targets, stop); return True


def monarchs():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); trap = named("Trap Hole")[0]; spell = named("Heavy Storm")[0]
    dark = next(n for n in cards(1, atk=1500, level=4, attribute=2) or []) if False else next(n for n in range(1, 1087) if stat(n) >> 29 == 2 and stat(n) >> 20 & 31 < 20 and stat(n) >> 25 & 15 == 4 and stat(n) >> 18 & 3 == 0)
    out = lambda p: in_pile(g, p, GRAVE)
    def case(who, theirs=(), spells=(), targets=(), stop=False, their_hand=(), mine=(a,), own=()):
        d.case(mine, theirs, hand=[who, 22], their_spells=spells, my_spells=own); pile(g, 1, HAND, list(their_hand)); pile(g, 1, GRAVE, []); g.run(4)
        ok = tribute(d, 0, 0, targets, stop); g.shot(); return ok and who in on_field(g, 0)[:5]
    ok = case(ZABORG, [b, c], targets=[(1, 0, 1)]); check("Zaborg destroys the chosen monster only", ok and on_field(g, 1)[:2] == [b, 0] and out(1) == [c], (ok, on_field(g, 1)[:5], out(1)))
    f = on_field(g, 0)[:5]; check("  2400 ATK, 1000 DEF", ZABORG in f and d.worth(0, f.index(ZABORG)) == (2400, 1000))
    ok = case(ZABORG, [-b], targets=[(1, 0, 0)]); check("  a face-down one too", ok and out(1) == [b], (ok, out(1)))
    ok = case(ZABORG, [], targets=[(0, 0, i) for i in (0, 1, 2)]); check("  no other monster: he must destroy himself, as the real card", ok is False and ZABORG in out(0), (on_field(g, 0)[:5], out(0)))
    ok = case(GRANMARG, [b, -c], [-trap], targets=[(1, 0, 0), (1, 5, 0)]); check("Granmarg: a face-up card is refused, the Set Trap destroyed", ok and on_field(g, 1)[:2] == [b, c] and out(1) == [trap], (ok, on_field(g, 1), out(1)))
    ok = case(GRANMARG, [b]); check("  nothing Set: nothing happens", ok and on_field(g, 1)[0] == b)
    ok = case(MOBIUS, [b], [-trap, -spell, -trap], targets=[(1, 5, 0), (1, 5, 1)]); check("Mobius destroys two Spells or Traps", ok and on_field(g, 1)[5:8] == [0, 0, trap] and sorted(out(1)) == sorted([trap, spell]), (ok, on_field(g, 1), out(1)))
    ok = case(MOBIUS, [b], [-trap, -spell], targets=[(1, 5, 0)], stop=True); check("  only one if you stop", ok and on_field(g, 1)[5:7] == [0, spell], (ok, on_field(g, 1)))
    ok = case(THESTALOS, [], their_hand=[e]); lv = stat(e) >> 25 & 15; check("Thestalos: a monster discarded, Level x 100 damage", ok and out(1) == [e] and points(g, 1) == 8000 - 100 * lv, (ok, out(1), points(g, 1), lv))
    ok = case(THESTALOS, [], their_hand=[spell]); check("  a Spell discarded: no damage", ok and out(1) == [spell] and points(g, 1) == 8000, (ok, out(1), points(g, 1)))
    ok = case(THESTALOS, [], their_hand=[]); check("  an empty hand: nothing", ok and points(g, 1) == 8000)
    ok = case(RAIZA, [b, c], targets=[(1, 0, 1)]); check("Raiza: the card goes on top of its owner's Deck", ok and on_field(g, 1)[:2] == [b, 0] and out(1) == [] and c in (in_pile(g, 1, DECK)[0], in_pile(g, 1, DECK)[-1]), (ok, on_field(g, 1)[:2], in_pile(g, 1, DECK)[:3], in_pile(g, 1, DECK)[-3:]))
    check("  and is the next card drawn", True if (pile(g, 1, HAND, []), computer_turn(d)) and c in in_pile(g, 1, HAND) + on_field(g, 1) + out(1) else False, (in_pile(g, 1, HAND), on_field(g, 1)))
    ok = case(CAIUS, [dark, b], targets=[(1, 0, 0)]); check("Caius: a DARK monster is removed from play, 1000 damage", ok and on_field(g, 1)[:2] == [0, b] and out(1) == [] and points(g, 1) == 7000, (ok, on_field(g, 1)[:2], out(1), points(g, 1)))
    ok = case(CAIUS, [b], [-trap], targets=[(1, 5, 0)]); check("  a Trap: removed, no damage", ok and on_field(g, 1)[5] == 0 and out(1) == [] and points(g, 1) == 8000, (ok, on_field(g, 1), out(1), points(g, 1)))
    g.sheet("themed_monarchs", 6)


def not_tributed():
    """No effect when Set, Special Summoned or Normal Summoned without a Tribute; nor for another Tribute Summon."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); again = named("Monster Reborn")[0]; six = cards(1, atk=2400, level=6)[0]
    d.case([a], [b, c], hand=[ZABORG, 22]); ok = tribute(d, 0, bit=SET); check("Set with a Tribute: no effect", ok and ZABORG in on_field(g, 0)[:5] and on_field(g, 1)[:2] == [b, c], (ok, on_field(g, 0)[:5], on_field(g, 1)[:5]))
    d.case([], [b, c], hand=[again, 22], grave=[CAIUS]); reborn(d); g.run(100); d.resolve(); check("Monster Reborn: no effect", CAIUS in on_field(g, 0)[:5] and on_field(g, 1)[:2] == [b, c], (on_field(g, 0)[:5], on_field(g, 1)[:5]))
    d.case([a], [b, c], hand=[six, 22]); ok = tribute(d, 0); check("another monster Tribute Summoned: nothing", ok and six in on_field(g, 0)[:5] and on_field(g, 1)[:2] == [b, c])
    d.case([], [b, c], hand=[ZABORG, 22]); check("without a monster it cannot be Summoned", not hand(d, 0, SUMMON)); d.leave()
    g.sheet("themed_not_tributed", 6)


def monarch_computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); hole = named("Heavy Storm")[0]
    def turn(who, mine=(), spells=(), theirs=(a,), hand_=(22, 23)):
        field(d, list(mine), list(theirs), hand=list(hand_), their_hand=[who]); [g.write(SIDE(p), struct.pack("<H", 8000)) for p in (0, 1)]; [lay(g, 0, 5 + z, abs(s), s > 0) for z, s in enumerate(spells)]; pile(g, 1, DECK, [named("Polymerization")[0]] * 20); pile(g, 0, GRAVE, []); pile(g, 1, GRAVE, []); computer_turn(d); return who in on_field(g, 1)[:5]
    big = cards(1, atk=2000)[0]
    for who, n in ((ZABORG, "Zaborg"), (CAIUS, "Caius"), (RAIZA, "Raiza")):
        ok = turn(who, [b, big]); check(f"the computer's {n} takes the strongest of the player's monsters", ok and big not in on_field(g, 0)[:5], (ok, on_field(g, 0)[:5], in_pile(g, 0, GRAVE), on_field(g, 1)[:5]))
    ok = turn(THESTALOS, [b]); check("Thestalos: the player discards", ok and len(in_pile(g, 0, GRAVE)) >= 1, (ok, in_pile(g, 0, GRAVE), in_pile(g, 0, HAND)))
    ok = turn(MOBIUS, [b], [-hole, -hole]); check("Mobius: both set cards of the player", not any(on_field(g, 0)[5:10]), (ok, on_field(g, 0), on_field(g, 1)[:5]))
    ok = turn(GRANMARG, [b], [-hole]); check("Granmarg: the set card", not any(on_field(g, 0)[5:10]), (ok, on_field(g, 0), on_field(g, 1)[:5]))
    ok = turn(ZABORG, []); check("nothing for Zaborg to hit: it does not destroy its own", ZABORG not in in_pile(g, 1, GRAVE) and a not in in_pile(g, 1, GRAVE), (on_field(g, 1)[:5], in_pile(g, 1, GRAVE), in_pile(g, 1, HAND)))
    g.sheet("themed_monarch_computer", 6)


def cyber():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3)
    d.case([], [b], hand=[CYBER, 22]); m = menu(d, 11, 0); print("       menu", hex(m)); g.press("b", 50)
    check("the opponent has a monster, you none: Special Summon is offered", m & 0x1800 == 0x800, hex(m))
    for name, mine, theirs in (("you have a monster", [a], [b]), ("nobody has one", [], [])):
        d.case(mine, theirs, hand=[CYBER, 22]); m = menu(d, 11, 0); g.press("b", 50); check(f"{name}: not offered", not m & 0x1800, hex(m))
    for bit, name, want in ((0, "Attack Position", 2), (1, "Defense Position", 3)):
        d.case([], [b], hand=[22, CYBER, 23]); menu(d, 11, 1); pick(d, 0x800); g.until(lambda: message(g), times=20); g.run(40); g.shot(); [g.press("right", 14) for _ in range(bit)]; g.press("a", 60); g.run(150); d.resolve(); f = on_field(g, 0)[:5]
        p = g.u8(zone(0, f.index(CYBER)) + 6) & 3 if CYBER in f else None
        check(f"{name}: he comes out of the hand, the other cards stay", CYBER in f and in_pile(g, 0, HAND) == [22, 23], (f, in_pile(g, 0, HAND))); check("  position", p == want, p)
        if CYBER in f:
            check("  2100 and 1600", d.worth(0, f.index(CYBER)) == (2100, 1600)); check("  the Normal Summon is still free", bool(menu(d, 11, 0) >= 0) and not g.u8(SIDE(0) + 8) & 0x10); g.press("b", 50)
    d.case([], [b], hand=[a, CYBER, CYBER]); menu(d, 11, 1); pick(d, 0x800); g.run(200); d.resolve(); m = menu(d, 11, 1); g.press("b", 50); check("a second one: no longer, you have a monster", not m & 0x1800, hex(m))
    ok = play(d, 0, SUMMON); check("and a Normal Summon after him", ok and {a, CYBER} <= set(on_field(g, 0)[:5]), on_field(g, 0)[:5])
    d.case([a], [b], hand=[CYBER, 22]); ok = tribute(d, 0); check("he can be Tribute Summoned like any Level 5", ok and CYBER in on_field(g, 0)[:5], on_field(g, 0)[:5])
    g.sheet("themed_cyber", 6)


def cyber_computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3)
    def turn(mine, theirs, hand_): field(d, mine, theirs, hand=[22, 23], their_hand=hand_); pile(g, 1, DECK, [24] * 20); pile(g, 1, GRAVE, []); return computer_turn(d)
    turn([a], [], [CYBER, b]); f = on_field(g, 1)[:5]; check("the computer Special Summons him, and its Normal Summon follows", CYBER in f and sum(map(bool, f)) == 2, f)
    turn([a], [b], [CYBER]); f = on_field(g, 1)[:5]; check("with a monster of its own: no Special Summon", not (CYBER in f and b in f), f)
    turn([a], [], [CYBER, CYBER]); f = on_field(g, 1)[:5]; check("two in the hand: one", f.count(CYBER) == 1, f)
    turn([], [], [CYBER]); f = on_field(g, 1)[:5]; check("the player has no monster: none", CYBER not in f, f)
    g.sheet("themed_cyber_computer", 6)


def golem():
    d = Duel(later=True); learn(d); g = d.g; a, b, c, e = small(4); again, mirror = named("Monster Reborn")[0], named("Mirror Force")[0]
    wall = next(n for n in range(1, 1087) if stat(n) >> 18 & 3 == 0 and stat(n) >> 20 & 31 < 20 and dfn(n) == 2000 and atk(n) < 2000)
    d.case([a, b], hand=[GOLEM, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, GOLEM); d.resolve(); g.run(150); f = on_field(g, 0)[:5]; check("two Tributes: 3000 and 3000", GOLEM in f and d.worth(0, f.index(GOLEM)) == (3000, 3000), f)
    d.case([], [b], hand=[again, 22], grave=[GOLEM]); ok = hand(d, 0, ACTIVATE); check("Monster Reborn cannot bring it", not ok, on_field(g, 0)[:5]); d.leave()
    d.case([], [b], hand=[again, 22], grave=[a]); check("  (another monster it can)", hand(d, 0, ACTIVATE)); d.leave()
    d.case([GOLEM], [wall]); g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1]); battle(d, 0, 0); check("it attacks 2000 DEF: the difference is damage", points(g, 1) == 7000 and on_field(g, 1)[0] == 0, (points(g, 1), on_field(g, 1)[:2]))
    big = cards(1, atk=3000)[0]
    d.case([big], [wall]); g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1]); battle(d, 0, 0); check("  (3000 ATK of another monster: none)", points(g, 1) == 8000, points(g, 1))
    d.case([GOLEM], [b], their_spells=[-mirror]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, 0); g.run(100); d.resolve()
    check("it attacks: the opponent's Mirror Force cannot answer", GOLEM in on_field(g, 0)[:5] and mirror in on_field(g, 1)[5:10] and b not in on_field(g, 1)[:5], (on_field(g, 0)[:5], on_field(g, 1)))
    d.case([big], [b], their_spells=[-mirror]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, 0); g.run(100); d.resolve(); check("  (another monster's attack it answers)", big not in on_field(g, 0)[:5] and mirror not in on_field(g, 1)[5:10], (on_field(g, 0)[:5], on_field(g, 1)))
    d.case([GOLEM, big], [b, c], their_spells=[-mirror]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, 0); g.run(60); battle(d, 1, 1); g.run(100); d.resolve()
    check("  after its battle the Trap works again: against the second attack", big not in on_field(g, 0)[:5] and mirror not in on_field(g, 1)[5:10], (on_field(g, 0)[:5], on_field(g, 1)))
    g.sheet("themed_golem", 6)


def fuse(d, spell, monster, i=0, zones=()):
    """The Spell Card i of the hand, the monster out of the list, its materials. -> was it offered?"""
    g = d.g
    if not hand(d, i, ACTIVATE): d.leave(); return False
    listed = False; zones = list(zones)
    for _ in range(60):
        if monster in on_field(g, 0)[:5]: break
        if message(g): g.press("a", 60)
        elif g.u8(STEP) == 126 and not listed: listed = True; g.run(40); g.shot(); g.press("right", 16); g.press("a", 60)
        elif zones and resolving(g): z = zones.pop(0); zones.append(z); to(g, *z); g.press("a", 60)
        elif quiet(g): break
        else: g.run(30)
        g.shot()
    g.run(200); d.resolve(); g.run(60); g.shot(); return True


def fusions():
    """Polymerization and Power Bond: Cyber Twin of two, Cyber End of three; the wrong and the missing materials; the cost."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); poly = named("Polymerization")[0]
    def case(mine, hand_, fusion=(TWIN, END), theirs=()): d.case(mine, theirs, hand=hand_, fusion=list(fusion)); pile(g, 0, GRAVE, []); g.run(4)
    case([CYBER, CYBER], [poly, 22], [TWIN]); ok = fuse(d, poly, TWIN, zones=[(0, 0, 0), (0, 0, 1)]); f = on_field(g, 0)[:5]
    check("Polymerization, two Cyber Dragons of the field: Cyber Twin Dragon", ok and TWIN in f and CYBER not in f and in_pile(g, 0, GRAVE).count(CYBER) == 2 and in_pile(g, 0, FUSION) == [], (ok, f, in_pile(g, 0, GRAVE), in_pile(g, 0, HAND)))
    if TWIN in f: check("  2800 and 2100", d.worth(0, f.index(TWIN)) == (2800, 2100))
    case([CYBER], [poly, CYBER, 22], [TWIN]); ok = fuse(d, poly, TWIN, zones=[(0, 0, 0), (0, 11, 0)]); f = on_field(g, 0)[:5]; check("one of the field, one of the hand", ok and TWIN in f and CYBER not in f + in_pile(g, 0, HAND) and 22 in in_pile(g, 0, HAND), (ok, f, in_pile(g, 0, HAND)))
    case([CYBER, CYBER], [poly, CYBER, 22], [END]); ok = fuse(d, poly, END, zones=[(0, 0, 0), (0, 0, 1), (0, 11, 0)]); f = on_field(g, 0)[:5]; check("three: Cyber End Dragon", ok and END in f and CYBER not in f and in_pile(g, 0, GRAVE).count(CYBER) == 3, (ok, f, in_pile(g, 0, GRAVE), in_pile(g, 0, HAND)))
    if END in f: check("  4000 and 2800", d.worth(0, f.index(END)) == (4000, 2800))
    for name, mine, hand_, fu in (("one Cyber Dragon and another Machine", [CYBER, a], [poly, 22], [TWIN]), ("two for Cyber End", [CYBER, CYBER], [poly, 22], [END]), ("a substitute monster", [CYBER], [poly, named("Goddess with the Third Eye")[0], 22], [TWIN]), ("no Fusion Monster", [CYBER, CYBER], [poly, 22], [])):
        case(mine, hand_, fu); check(f"{name}: not offered", not hand(d, 0, ACTIVATE)); d.leave()
        case(mine, [BOND] + hand_[1:], fu); check("  nor Power Bond", not hand(d, 0, ACTIVATE)); d.leave()
    g.sheet("themed_fusions", 6)


def bonds():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); f_, m1, m2 = named("Flame Swordsman")[0], named("Flame Manipulator")[0], named("Masaki the Legendary Swordsman")[0]
    def case(mine, hand_, fusion=(TWIN, END), theirs=()): d.case(mine, theirs, hand=hand_, fusion=list(fusion)); pile(g, 0, GRAVE, []); g.run(4)
    poly = named("Polymerization")[0]
    def end(): [g.write(zone(1, z), bytes(0x94)) for z in range(5)]; pile(g, 1, HAND, [poly]); pile(g, 1, DECK, [poly] * 20); pile(g, 0, DECK, [22] * 20); return computer_turn(d)
    case([CYBER, CYBER], [BOND, 22], [TWIN]); ok = fuse(d, BOND, TWIN, zones=[(0, 0, 0), (0, 0, 1)]); f = on_field(g, 0)[:5]
    check("Power Bond: Cyber Twin Dragon with twice his ATK", ok and TWIN in f and d.worth(0, f.index(TWIN)) == (5600, 2100), (ok, f, state(g)))
    p = points(g, 0); end(); check("  2800 damage in the End Phase, once", points(g, 0) == p - 2800 and not state(g)[10], (p, points(g, 0), state(g)))
    f = on_field(g, 0)[:5]; check("  the ATK stays", TWIN in f and d.worth(0, f.index(TWIN))[0] == 5600, f)
    case([CYBER, CYBER], [BOND, CYBER], [END], [b]); g.write(SIDE(0), struct.pack("<H", 8000)); ok = fuse(d, BOND, END, zones=[(0, 0, 0), (0, 0, 1), (0, 11, 0)]); f = on_field(g, 0)[:5]
    check("Cyber End Dragon: 8000", ok and END in f and d.worth(0, f.index(END))[0] == 8000, f)
    if END in f: g.write(zone(0, f.index(END)), bytes(0x94)); g.run(30)
    end(); check("  he is gone before the End Phase: the damage comes all the same", points(g, 0) == 4000, points(g, 0))
    case([m1, m2], [BOND, 22], [f_]); check("a Warrior Fusion Monster: Power Bond is not offered", not hand(d, 0, ACTIVATE)); d.leave()
    case([CYBER, CYBER], [BOND, 22], [TWIN]); g.write(SIDE(0), struct.pack("<H", 2000)); fuse(d, BOND, TWIN, zones=[(0, 0, 0), (0, 0, 1)]); g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60)
    for _ in range(60): g.press("a", 12) if message(g) else g.run(12)
    check("2000 Life Points: the cost loses the duel", points(g, 0) == 0, points(g, 0)); g.shot()
    g.sheet("themed_bonds", 6)


def attacks():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); wall = next(n for n in range(1, 1087) if stat(n) >> 18 & 3 == 0 and stat(n) >> 20 & 31 < 20 and dfn(n) == 2000 and atk(n) < 2000)
    d.case([TWIN], [b, c]); battle(d, 0, 0); battle(d, 0, 1); check("Cyber Twin Dragon attacks twice", not any(on_field(g, 1)[:5]) and points(g, 1) == 8000 - 5600 + atk(b) + atk(c), (on_field(g, 1)[:5], points(g, 1)))
    lp = points(g, 1); battle(d, 0, None); check("  not a third time", points(g, 1) == lp, points(g, 1))
    d.case([END], [wall]); g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1]); battle(d, 0, 0); check("Cyber End Dragon through 2000 DEF: 2000 damage", points(g, 1) == 6000, points(g, 1))
    d.case([END], [b, c]); battle(d, 0, 0); lp = points(g, 1); battle(d, 0, 1); check("  he attacks once", points(g, 1) == lp and on_field(g, 1)[1] == c)
    g.sheet("themed_attacks", 6)


def bond_computer():
    """Its Power Bond: when it is worth the price; what it Fusion Summons; its End Phase; and Ancient Gear Golem in its hands."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); poly, mirror = named("Polymerization")[0], named("Mirror Force")[0]; big = cards(1, atk=3000)[0]
    def turn(theirs, hand_, fusion, mine=(big,), lp=8000, my=8000):
        field(d, list(mine), list(theirs), hand=[22, 23], their_hand=hand_); pile(g, 1, FUSION, list(fusion)); pile(g, 1, DECK, [mirror] * 20); pile(g, 1, GRAVE, [])
        g.write(SIDE(1), struct.pack("<H", lp)); g.write(SIDE(0), struct.pack("<H", my)); computer_turn(d); return on_field(g, 1)[:5]
    f = turn([CYBER, CYBER], [BOND], [TWIN]); check("the computer Fusion Summons Cyber Twin with Power Bond, attacks with 5600, twice", TWIN in f and BOND in in_pile(g, 1, GRAVE) and points(g, 0) == 0, (f, points(g, 0), points(g, 1), in_pile(g, 1, GRAVE)))
    f = turn([CYBER, CYBER], [BOND, CYBER], [TWIN, END]); check("three: Cyber End, the strongest", END in f and TWIN not in f, (f, points(g, 0), points(g, 1)))
    f = turn([CYBER, CYBER], [BOND], [TWIN], lp=2500); check("2500 Life Points, no victory by it: it keeps the card", BOND in in_pile(g, 1, HAND) + on_field(g, 1) and TWIN not in f, (f, in_pile(g, 1, HAND)))
    f = turn([CYBER], [BOND], [TWIN]); check("one Cyber Dragon: nothing", TWIN not in f and BOND not in in_pile(g, 1, GRAVE), f)
    f = turn([a, b], [GOLEM], [], mine=[cards(1, atk=2000)[0]]); check("it Summons Ancient Gear Golem with two Tributes", GOLEM in f and in_pile(g, 1, GRAVE)[:2].count(a) + in_pile(g, 1, GRAVE)[:2].count(b) == 2, (f, in_pile(g, 1, GRAVE)))
    field(d, [c], [GOLEM], hand=[22], their_hand=[poly]); lay(g, 0, 5, mirror, 0); g.write(zone(0, 5) + 0x91, [4]); pile(g, 1, DECK, [poly] * 20); computer_turn(d)
    check("its Golem attacks: the player is not asked about Mirror Force", mirror in on_field(g, 0)[5:10] and GOLEM in on_field(g, 1)[:5] and c not in on_field(g, 0)[:5], (on_field(g, 0), on_field(g, 1)[:5]))
    g.sheet("themed_bond_computer", 6)


# ---- the nine duels ----
DUELS = tomllib.load(open(os.path.join(T.HERE, "themed.toml"), "rb"))["duel"]
number_ = lambda c: V.named(c)[0] if c not in NAMES else NAMES[c]
NAMES = {c: 1147 + i for i, c in enumerate(tomllib.load(open(os.path.join(T.HERE, "convergence.toml"), "rb"))["themed"])}
def copies(g, c): t = g.u16(T.SAVE + 8 + 4 * c); return (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3)
def themed_page(g):
    Q.page(g, T.P_CITY); [g.press('down', 10) for _ in range(8)]; g.press('a', 40); return g.until(lambda: g.on(T.P_THEMED), '', 20)
def start(i, day=10, **k): g = T.Game(day, blk=blk(**{**dict(victories=80), **k})); g.map(); themed_page(g); [g.press("down", 12) for _ in range(i)]; return g


def page_():
    """What is open and what is not; the menu of Battle City; locked duels cannot be begun; nothing is lost by looking."""
    for wins in (0, 5, 40, 80):
        g = start(0, victories=wins); g.shot(); n = sum(q["wins"] <= wins for q in DUELS)
        for i in range(9):
            if i >= n: g.press("a", 50); check(f"{wins} victories: {DUELS[i]['name']} is locked", g.on(T.P_THEMED) and not g.block()["playing"]) if i == n else None
            if i == min(n, 8): g.shot()
            g.press("down", 12)
    g.press("b", 60); check("B leads back to Battle City, on the same line", g.on(T.P_CITY) and g.u8(T.CURSOR) == 8); g.shot()
    g.press("down", 20); g.press("a", 60); check("the Duelist Profile below it", g.on(T.P_PROFILE)); g.sheet("themed_page", 4)


def news():
    """Said once when one opens, never again; several at once: one speech."""
    g = T.Game(10, blk=blk(victories=4, themed_told=0)); g.map(); g.run(60); check("4 victories: nothing is said", g.block()["themed_told"] == 0)
    for wins, n in ((5, 1), (20, 2), (80, 9)):
        g = T.Game(10, blk=blk(victories=wins, themed_told=n - 1 if n < 9 else 0)); ok = g.until(lambda: g.page() == T.P_SAY, "", 200, 5); g.run(200); g.shot(); g.map(); b = g.block()
        check(f"{wins} victories: it is said, the save knows it", ok and b["themed_told"] == n, b["themed_told"])
        h = T.Game(chip=g.chip()); h.map(); h.run(60); check("  not again", h.block()["counter"] == b["counter"] or h.block()["themed_told"] == n)
    g = T.Game(3, blk=blk(victories=4, wins=0, themed_told=0)); ok = T.ordinary(g, "won")
    s = g.until(lambda: g.page() == T.P_SAY); g.shot(); check("the fifth victory, on the map: it is said the next morning", s and g.block()["themed_told"] == 1, (s, g.block()["victories"], g.block()["themed_told"], g.mode(), g.day()))
    g.sheet("themed_news", 4)


def duels(part):
    """Each duel: greeting, name, deck, victory, reward, the end of the day; then a rematch and what it brings."""
    for i in part:
        q = DUELS[i]; g = start(i); before = {c: copies(g, number_(c)) for c in q["reward"]}; day = g.day(); dp = g.block()["dp"]; points_ = g.block()["points"]
        g.shot(); g.press("a", 60); g.run(150); g.shot(); ok = g.to_duel(); b = g.block()
        want = collections.Counter({c: n for c, n in q["deck"].items()}); inside = collections.Counter(c for w in (V.HAND, V.DECK, V.FUSION) for c in in_pile(g, 1, w)); want = collections.Counter({number_(c): n for c, n in q["deck"].items()})
        same = sum(inside.values()) == sum(want.values()) and inside == want
        check(f"{q['name']}: the duel begins, with exactly this deck", ok and b["playing"] == 8 and same, (b["playing"], {k: v for k, v in ((inside - want) + (want - inside)).items()}))
        check("  the opponent's strongest cards are not in the Fusion Deck by mistake", all(stat(c) >> 18 & 3 == 2 for c in in_pile(g, 1, V.FUSION)))
        g.end("won"); got = g.until(lambda: g.page() == T.P_GOT, "a", 200, 10); g.run(60); g.shot(); b = g.block()
        now_ = {c: copies(g, number_(c)) for c in q["reward"]}; want = {c: before[c] + q["reward"].count(c) for c in q["reward"]}
        check(f"  victory: {q['prize']}", got and now_ == want, (before, now_)); g.map(); b = g.block()
        check("  remembered, nothing owed, one day gone, points and DP", b["themed"] == 1 << i and b["reward"] == 0 and b["playing"] == 0 and g.day() == day + 1 and b["dp"] == dp + E_["challenge_first"] and b["points"] > points_, (b["themed"], b["reward"], day, g.day(), dp, b["dp"]))
        h = T.Game(chip=g.chip()); h.map(); check("  switched off and on: the same cards, not more", {c: copies(h, number_(c)) for c in q["reward"]} == want)
        g = h
        for k in range(2):
            themed_page(g); [g.press("down", 12) for _ in range(i)]; g.shot() if not k else 0; old = {c: copies(g, number_(c)) for c in q["reward"]}; dp = g.block()["dp"]
            g.press("a", 60); g.end("won"); g.until(lambda: g.mode() in ("day", "map"), "a", 200, 10); g.map(); now_ = {c: copies(g, number_(c)) for c in q["reward"]}
            check(f"  rematch {k + 1}: one more of each until there are three", now_ == {c: min(3, n + 1) for c, n in old.items()} and g.block()["dp"] == dp + E_["challenge_again"], (old, now_, dp, g.block()["dp"]))
    g.sheet(f"themed_duels_{part[0]}", 6)


def ends():
    """Lost, drawn, given up, switched off in the duel, switched off at the reward."""
    for how in ("lost", "drawn"):
        g = start(3); day = g.day(); old = copies(g, GRANMARG); g.press("a", 60); g.end(how); g.run(100); g.shot(); g.map(); b = g.block()
        check(f"{how}: no card, no victory, the day is gone", b["themed"] == 0 and b["reward"] == 0 and copies(g, GRANMARG) == old and g.day() == day + 1, (b["themed"], g.day(), day))
    g = start(3); day = g.day(); g.press("a", 60); g.to_duel(); c = g.chip(); g = T.Game(chip=c); g.map(); b = g.block(); check("switched off in the duel: nothing gained, it can be played again", b["playing"] == 0 and b["themed"] == 0 and copies(g, GRANMARG) == 0 and g.day() == day, b)
    g = start(0); g.press("a", 60); g.end("won"); g.until(lambda: g.block()["reward"] == 1, "", 200, 2); b = g.block(); check("won: victory and reward are owed in one step", b["themed"] == 1 and b["reward"] == 1 and b["card"] == (CYBER, CYBER, CYBER, 0, 0), b)
    c = g.chip(); g = T.Game(chip=c); g.until(lambda: g.page() == T.P_GOT, "a", 200, 10); g.shot(); g.map(); check("  switched off before the cards came: they come at the next start, once", copies(g, CYBER) == 3 and g.block()["reward"] == 0, (copies(g, CYBER), g.block()))
    g = T.Game(chip=g.chip()); g.map(); check("  and not again", copies(g, CYBER) == 3); g.sheet("themed_ends", 5)


def boundary(i=0):
    """Switched off at every moment between the victory and the map: always the same end."""
    g = start(i); g.press("a", 60); g.end("won"); chips, last = [], None
    for _ in range(400):
        c = g.chip()
        if c != last: chips.append(c); last = c
        if g.mode() in ("day", "map") and g.block()["reward"] == 0 and g.block()["themed"]: break
        g.press("a", 2); g.run(4)
    out = []
    for c in chips:
        h = T.Game(chip=c); h.map(); b = h.block(); out.append((b["themed"], b["reward"], copies(h, CYBER)))
    check(f"{len(chips)} states of the save chip: all three cards with the victory, or neither", set(out) <= {(1, 0, 3), (0, 0, 0)} and out[-1] == (1, 0, 3), out)


def plays(i):
    """The computer plays the deck against somebody who does nothing, to the end."""
    import test_opponents as O
    g = start(i); g.press("a", 60)
    if not g.until(g.dueling, "a", 300, 10): return check("the duel starts", False)
    O.through(g, DUELS[i]["name"])


PARTS = {k: v for k, v in list(globals().items()) if k in ("monarchs", "not_tributed", "monarch_computer", "cyber", "cyber_computer", "golem", "fusions", "bonds", "attacks", "bond_computer", "news", "ends", "boundary")}
PARTS.update(page=page_, **{f"duels_{k}": lambda k=k: duels([k]) for k in range(9)}, **{f"plays_{k}": lambda k=k: plays(k) for k in range(9)})
if __name__ == "__main__":
    T.main(__doc__, PARTS)
