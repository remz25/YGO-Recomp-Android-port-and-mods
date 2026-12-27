#!/usr/bin/env python3
"""Plays the Harpie cards (hack/mai.c), Mai's prizes in "The Queen of the Sky", in an emulator (mGBA).

usage: test_mai.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_gods import small, act, named, computer_turn, in_battle, reborn
from test_themed import battle
from test_magician import through, up, older
from test_joey import offered, lp, state; T.NET = True
from test_wwe import check
from test_masters import name_of
from test_converge import learn

QUEEN, HUNTING, ICARUS, CHANNELER, SIGN, DANCER, STORM, REST = range(1175, 1183)
BROTHER, PET, DUSTER, LADY, CYBER, SISTERS = 675, 680, 681, 682, 683, 684
def go(d, at=(), pick=(), no=(), lists=(0x7E,), limit=140):
    """Carries on until nothing happens. at: [(step, (player, row, zone))], the next cursor of each step; pick: how far down in each list, in order; no: steps whose question is answered with No, once each"""
    g = d.g; at, pick, no = list(at), list(pick), list(no)
    for _ in range(limit):
        if quiet(g): return True
        s = g.u8(STEP)
        if message(g):
            g.run(30)
            if s in no: no.remove(s); g.press("right", 14)
            g.shot(); g.press("a", 40)
        elif resolving(g) and s in lists:
            for _ in range(pick.pop(0) if pick else 0): g.press("down", 14)
            g.shot(); g.press("right", 14); g.press("a", 40)
        elif resolving(g) and any(k == s for k, _ in at): i = next(i for i, (k, _) in enumerate(at) if k == s); to(g, *at.pop(i)[1]); g.shot(); g.press("a", 40)
        else: g.run(12)
    return False
def use(d, i, bit, **k): ok = hand(d, i, bit); d.g.press("a", 60); go(d, **k); d.g.run(60); go(d, **k if not ok else {}); return ok      # out of the hand
def turn_over(d, z, **k):                                            # a Set card
    g = d.g; g.write(zone(0, 5 + z) + 0x91, [4]); to(g, 0, 5, z); g.press("a", 40); m = g.u32(MENU) >> 10 & 0xFFFF; g.shot()
    if not m & ACTIVATE: d.leave(); return False
    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
    g.press("a", 60); go(d, **k); return True
def monster(d, z, **k): ok = act(d, z); go(d, **k); return ok
def ground(d, z=10): g = d.g; lay(g, 0, z, HUNTING, True); g.run(10)
def dead(g, p=0): return sorted(in_pile(g, p, GRAVE))
def standing(g, p=0): return [c for c in on_field(g, p)[:5] if c]
def defends(g, p, z): return g.u8(zone(p, z) + 6) & 1


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w in ((QUEEN, (1900, 1200)), (CHANNELER, (1400, 1300)), (DANCER, (1200, 1000))):
        d.case([c]); s = stat(c); check(f"{name_of(c)}: {w}, WIND, Winged Beast, Level 4", d.worth(0, 0) == w and (s >> 29, s >> 20 & 31, s >> 25 & 15) == (6, 16, 4), (d.worth(0, 0), hex(s)))
    for c, w in ((HUNTING, (22, 2)), (ICARUS, (21, 0)), (SIGN, (22, 4)), (STORM, (21, 0)), (REST, (22, 0))): s = stat(c); check(f"{name_of(c)}: the right kind of card", (s >> 20 & 31, s >> 17 & 7) == w, (s >> 20 & 31, s >> 17 & 7))
    for c in range(QUEEN, REST + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("mai_shown", 6)


def queen():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    d.case([a], [b], hand=[QUEEN, a], deck=[23, HUNTING, 24]); ok = use(d, 0, ACTIVATE)
    check("Harpie Queen: discarded, the Hunting Ground out of the Deck", ok and sorted(in_pile(g, 0, HAND)) == [a, HUNTING] and dead(g) == [QUEEN] and HUNTING not in in_pile(g, 0, DECK), state(g))
    check("  the turn's Normal Summon is still free", bool(offered(g, 0) & SUMMON or offered(g, 1) & SUMMON), state(g))
    d.case([a], [b], [-22] * 5, hand=[QUEEN, 22], deck=[HUNTING, 24]); check("  with five Spells and Traps on the field: also", use(d, 0, ACTIVATE) and HUNTING in in_pile(g, 0, HAND), state(g))
    d.case([a], [b], hand=[QUEEN, 22], deck=[23, 24]); m = offered(g, 0); check("  no Hunting Ground in the Deck: not offered; the Summon is", not m & ACTIVATE and bool(m & SUMMON), hex(m)); d.leave()
    d.case([a], [b], hand=[QUEEN, 22], deck=[HUNTING]); ok = play(d, 0, SUMMON); check("  Summoned like any monster", ok and QUEEN in standing(g), state(g))
    g.sheet("harpie_queen", 6)


def names():
    """Harpie Lady on the field: Elegant Egotist, Harpie's Pet Dragon, Cyber Shield."""
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); ego, shield = named("Elegant Egotist", "Cyber Shield")
    for c in (LADY, QUEEN, CHANNELER, DANCER):
        d.case([c], [b], hand=[ego, 22], deck=[23, SISTERS, 24]); ok = use(d, 0, ACTIVATE); check(f"Elegant Egotist with {name_of(c)}: the Sisters come", ok and SISTERS in standing(g), state(g))
    d.case([a], [b], hand=[ego, 22], deck=[SISTERS]); check("  without a Harpie Lady: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([-QUEEN], [b], hand=[ego, 22], deck=[SISTERS]); check("  face-down she has no name", not offered(g, 0) & ACTIVATE); d.leave()
    for l, want in (([PET], 2400), ([PET, LADY], 2700), ([PET, QUEEN], 2700), ([PET, QUEEN, CHANNELER, DANCER], 3300)): d.case(l, [b]); check(f"Harpie's Pet Dragon beside {len(l) - 1}: {want}", d.worth(0, 0)[0] == want, d.worth(0, 0))
    d.case([PET], [QUEEN]); check("  those of the opponent count too, as in the game", d.worth(0, 0)[0] == 2700, d.worth(0, 0))
    for c in (LADY, QUEEN, DANCER):
        d.case([c, a], [b], hand=[shield, 22]); hand(d, 0, ACTIVATE); g.until(lambda: message(g), "", 10, 30)
        for _ in range(6):
            if message(g): g.press("a", 40)
        to(g, 0, 0, 0); g.press("a", 60); go(d); g.run(60); check(f"Cyber Shield on {name_of(c)}: 500 more", d.worth(0, 0)[0] == atk(c) + 500, (d.worth(0, 0), state(g)))
    d.case([a], [b], hand=[shield, 22]); m = offered(g, 0); print("       Cyber Shield without a Harpie:", hex(m)); d.leave()
    g.sheet("harpie_names", 6)


def hunting():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); storm, again, ego = named("Mystical Space Typhoon", "Monster Reborn", "Elegant Egotist")
    d.case([QUEEN, a], [CYBER], hand=[HUNTING, 22]); ok = use(d, 0, ACTIVATE); g.run(60)
    check("Harpies' Hunting Ground: 200 ATK and DEF for Winged Beasts of both sides", ok and on_field(g, 0)[10] == HUNTING and d.worth(0, 0) == (2100, 1400) and d.worth(1, 0) == (atk(CYBER) + 200, dfn(CYBER) + 200) and d.worth(0, 1) == (atk(a), dfn(a)), (d.worth(0, 0), d.worth(1, 0), d.worth(0, 1), state(g)))
    for c in (LADY, CYBER, QUEEN, CHANNELER, DANCER):
        d.case([], [b], [], [-22, -23], hand=[c, 22]); ground(d); ok = use(d, 0, SUMMON, at=[(0x7F, (1, 5, 1))]); check(f"  {name_of(c)} Normal Summoned: the chosen card is destroyed", ok and on_field(g, 1)[5:7] == [22, 0] and c in standing(g) and HUNTING == on_field(g, 0)[10], state(g))
    d.case([], [b], [], [-22], hand=[a, 22]); ground(d); use(d, 0, SUMMON); check("  another monster: nothing", on_field(g, 1)[5] == 22 and a in standing(g), state(g))
    d.case([], [b], [], [-22], hand=[QUEEN, 22]); ground(d); use(d, 0, SET); check("  Set: nothing", on_field(g, 1)[5] == 22, state(g))
    d.case([], [b], [], [-22], hand=[again, 22], grave=[QUEEN]); ground(d); reborn(d); g.run(60); go(d, at=[(0x7F, (1, 5, 0))]); check("  Special Summoned by Monster Reborn: too", QUEEN in standing(g) and on_field(g, 1)[5] == 0, state(g))
    d.case([LADY], [b], [], [-22], hand=[ego, 23], deck=[SISTERS, 24]); ground(d); use(d, 0, ACTIVATE, at=[(0x7F, (1, 5, 0))]); check("  Harpie Lady Sisters", SISTERS in standing(g) and on_field(g, 1)[5] == 0, state(g))
    d.case([], [b], hand=[QUEEN, 22]); ground(d); use(d, 0, SUMMON, at=[(0x7F, (0, 10, 0))]); check("  nothing else there: it destroys itself, she must", on_field(g, 0)[10] == 0 and HUNTING in dead(g), state(g))
    d.case([], [b], hand=[QUEEN, 22]); lay(g, 1, 10, HUNTING, True); g.run(10); lay(g, 1, 5, 23, False); g.run(10); use(d, 0, SUMMON, at=[(0x7F, (1, 5, 0))]); check("  the opponent's Hunting Ground: who Summons chooses", on_field(g, 1)[5] == 0 and on_field(g, 1)[10] == HUNTING, state(g))
    g.sheet("hunting_ground", 6)


def icarus():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3)
    d.case([QUEEN, a], [b, c], [-ICARUS], [-22]); ok = turn_over(d, 0, at=[(0x7F, (0, 0, 0)), (0x7D, (1, 0, 1)), (0x7C, (1, 5, 0))]); g.run(60)
    check("Icarus Attack: a Winged Beast Tributed, a monster and a Set card destroyed", ok and standing(g) == [a] and standing(g, 1) == [b] and on_field(g, 1)[5] == 0 and dead(g) == sorted([QUEEN, ICARUS]) and sorted(in_pile(g, 1, GRAVE)) == sorted([c, 22]), state(g))
    d.case([QUEEN, BROTHER], [b, c], [-ICARUS], []); ok = turn_over(d, 0, at=[(0x7F, (0, 0, 1)), (0x7D, (1, 0, 0)), (0x7C, (1, 0, 0)), (0x7C, (0, 5, 0)), (0x7C, (0, 0, 0))]); g.run(60)
    check("  not the same card twice, not itself; an own one is allowed", ok and standing(g) == [] and standing(g, 1) == [c], state(g))
    d.case([a, QUEEN], [b, c], [-ICARUS], []); ok = turn_over(d, 0, at=[(0x7F, (0, 0, 0)), (0x7F, (0, 0, 1)), (0x7D, (1, 0, 0)), (0x7C, (1, 0, 1))]); check("  only a Winged Beast can be Tributed", ok and standing(g) == [a] and standing(g, 1) == [], state(g))
    for why, m, t in (("no Winged Beast", [a], [b, c]), ("face-down", [-QUEEN], [b, c]), ("only one other card", [QUEEN], [b])): d.case(m, t, [-ICARUS]); check(f"  {why}: cannot be activated", not field_action(d, 0) and on_field(g, 0)[5] == ICARUS, state(g))
    g.sheet("icarus_attack", 6)


def channeler():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); bind = named("Gravity Bind")[0]; L = (0x6E, 0x7E)
    for w in (PET, QUEEN, LADY, CYBER, BROTHER):
        d.case([CHANNELER, a], [b], hand=[22, DUSTER, 23], deck=[24, w, 25]); ok = monster(d, 0, lists=L); f = on_field(g, 0)[:5]
        check(f"Harpie Channeler: {name_of(w)} out of the Deck, face-up in Defense", ok and w in f and defends(g, 0, f.index(w)) and up(g, 0, f.index(w)) and dead(g) == [DUSTER] and in_pile(g, 0, HAND) == [22, 23], state(g))
    g.shot(); m = offered(g, 0) ; check("  once per turn", not act(d, 0)); d.leave()
    d.case([CHANNELER], [b], hand=[QUEEN, LADY, 22], deck=[QUEEN, 24]); ok = monster(d, 0, lists=L, pick=[1]); check("  the player chooses what goes", ok and dead(g) == [LADY] and QUEEN in standing(g), state(g))
    for why, h, k in (("no Harpie card in the hand", [22], [QUEEN]), ("only Channeler and Spells in the Deck", [LADY], [CHANNELER, DUSTER, HUNTING, 22]), ("nor Harpie Lady Sisters, whom only Elegant Egotist brings", [LADY], [SISTERS])): d.case([CHANNELER], [b], hand=h, deck=k); r = act(d, 0); d.leave(); check(f"  {why}: not offered", not r, state(g))
    d.case([CHANNELER, a, a, a, a], [b], hand=[LADY], deck=[QUEEN]); check("  no free zone: not offered", not act(d, 0)); d.leave()
    d.case([CHANNELER], [b], [], [-22], hand=[LADY, 22], deck=[QUEEN, 24]); ground(d); monster(d, 0, lists=L, at=[(0x7F, (1, 5, 0))]); check("  with the Hunting Ground: a card is destroyed", on_field(g, 1)[5] == 0 and QUEEN in standing(g), state(g))
    dragon = next(n for n in range(1, 1087) if type_(n) == 1 and level(n) < 4 and not kind(n))
    d.case([CHANNELER, dragon], [], hand=[22]); check("  beside a Dragon she attacks as always", in_battle(d, 0)); lay(g, 1, 5, bind, True); g.run(10); check("  under Gravity Bind not, her Level is 7", not in_battle(d, 0)); check("    (the small Dragon may)", in_battle(d, 1))
    g.sheet("channeler", 6)
def level(n): return stat(n) >> 25 & 15


def sign():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); ego, duster, ladies = named("Elegant Egotist", "Heavy Storm", "Harpie Lady")
    d.case([a], [b], hand=[SIGN, 22], deck=[23, ego, 24]); ok = use(d, 0, ACTIVATE); check("Hysteric Sign: Elegant Egotist out of the Deck, the Sign stays", ok and in_pile(g, 0, HAND) == [22, ego] and SIGN in on_field(g, 0)[5:10], state(g))
    d.case([a], [b], hand=[SIGN, 22], deck=[23], grave=[ego, 24]); ok = use(d, 0, ACTIVATE); check("  out of the Graveyard", ok and in_pile(g, 0, HAND) == [22, ego] and dead(g) == [24], state(g))
    d.case([a], [b], hand=[SIGN, 22], deck=[23, ego], grave=[ego]); use(d, 0, ACTIVATE); check("  in both: Yes takes the one in the Graveyard", dead(g) == [] and ego in in_pile(g, 0, DECK) and ego in in_pile(g, 0, HAND), state(g))
    d.case([a], [b], hand=[SIGN, 22], deck=[23, ego], grave=[ego]); use(d, 0, ACTIVATE, no=[0x7F]); check("    No the one in the Deck", dead(g) == [ego] and in_pile(g, 0, DECK) == [23] and ego in in_pile(g, 0, HAND), state(g))
    d.case([a], [b], hand=[SIGN, 22], deck=[23]); check("  none in either: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([a], [b], hand=[SIGN, SIGN, 22], deck=[23, ego, ego]); use(d, 0, ACTIVATE); m = offered(g, 0); check("  a second one in the same turn: not offered", not m & ACTIVATE, (hex(m), state(g))); d.leave()
    deck = [22, 23, QUEEN, QUEEN, LADY, DUSTER, HUNTING, 24]
    def end(**k):                                                    # the End Phase of this turn
        g.press("b", 60)
        if message(g): g.press("down", 12)
        g.press("a", 60); no, picks = list(k.get("no", ())), 0
        for _ in range(200):
            if phase(g)[0] == 1: return picks
            s = g.u8(STEP)
            if message(g):
                if s in no: g.run(30); no.remove(s); g.press("right", 14)
                g.shot(); g.press("a", 40)
            elif resolving(g) and s == 0x7E: picks += 1; g.shot(); g.press("right", 14); g.press("a", 40)
            else: g.run(12)
        return picks
    def begin(mine, **k): d.case(mine, [], **k); pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); g.run(30)
    begin([a], my_spells=[SIGN], hand=[duster], deck=deck); use(d, 0, ACTIVATE); check("destroyed on the field: nothing yet", SIGN in dead(g) and in_pile(g, 0, HAND) == [], state(g)); n = end(); h = in_pile(g, 0, HAND)
    check("  in the End Phase three Harpie cards with different names", n == 3 and standing(g)[:1] == [a] and len(h) == 3 and len(set(h)) == 3 and set(h) <= {QUEEN, LADY, DUSTER, HUNTING}, (n, state(g)))
    begin([a], my_spells=[SIGN], hand=[duster], deck=deck); use(d, 0, ACTIVATE); n = end(no=[0x7B]); check("  or fewer", n == 1 and len(in_pile(g, 0, HAND)) == 1, (n, state(g)))
    begin([a], my_spells=[SIGN], hand=[duster], deck=[QUEEN, QUEEN, 22, 23, 24]); use(d, 0, ACTIVATE); n = end(); check("  two alike: only one of them", n == 1 and in_pile(g, 0, HAND) == [QUEEN], (n, state(g)))
    begin([CHANNELER, a], hand=[LADY, SIGN], deck=[QUEEN, *deck]); m = monster(d, 0, lists=(0x6E, 0x7E)); check("(the Sign is no \"Harpie\" card: Channeler cannot discard it)", SIGN in in_pile(g, 0, HAND), state(g))
    grace = named("Graceful Charity")[0]; begin([a], hand=[grace, SIGN, 22], deck=[23, 24, 25, *deck]); hand(d, 0, ACTIVATE); g.press("a", 60)
    for _ in range(80):                                             # three cards drawn, two discarded: the first two of the hand
        if quiet(g): break
        g.press("a", 30)
    if SIGN in dead(g): n = end(); check("discarded from the hand: the End Phase search too", n == 3, (n, state(g)))
    else: check("discarded from the hand: the End Phase search too", False, state(g))
    begin([a], hand=[SIGN, duster], deck=[ego, *deck]); use(d, 0, ACTIVATE); use(d, 0, ACTIVATE); n = end(); check("activated and destroyed in the same turn: only the first effect", SIGN in dead(g) and n == 0, (n, state(g)))
    begin([a], hand=[22], deck=deck, grave=[SIGN]); n = end(); check("a Sign that has lain there: nothing", n == 0, (n, state(g)))
    g.sheet("hysteric_sign", 6)


def dancer():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); raiza = next(n for n in range(1, 1186) if name_of(n) == "Raiza the Storm Monarch"); L = (0x7B,)
    d.case([DANCER, LADY], [b], hand=[QUEEN, 22]); ok = monster(d, 0, at=[(0x7F, (0, 0, 1))], lists=L); check("Harpie Dancer: a WIND monster to the hand, another one Normal Summoned", ok and sorted(standing(g)) == sorted([DANCER, QUEEN]) and sorted(in_pile(g, 0, HAND)) == [22, LADY], state(g))
    check("  the turn's own Normal Summon is still there", bool(offered(g, in_pile(g, 0, HAND).index(LADY)) & SUMMON), state(g)); check("  once per turn", not act(d, 0)); d.leave()
    d.case([DANCER, a], [b], hand=[LADY, QUEEN, 22]); play(d, 0, SUMMON); z = on_field(g, 0).index(LADY); ok = monster(d, 0, at=[(0x7F, (0, 0, z))], lists=L); check("  also after the turn's Normal Summon", ok and QUEEN in standing(g) and LADY in in_pile(g, 0, HAND), state(g)); check("    and that one is used up", not offered(g, in_pile(g, 0, HAND).index(LADY)) & SUMMON, state(g)); d.leave()
    d.case([DANCER], [b], hand=[QUEEN, 22]); ok = monster(d, 0, at=[(0x7F, (0, 0, 0))], lists=L); check("  she herself can go back", ok and standing(g) == [QUEEN] and DANCER in in_pile(g, 0, HAND), state(g))
    d.case([DANCER, LADY], [b], hand=[QUEEN, 22]); ok = monster(d, 0, at=[(0x7F, (0, 0, 1))], lists=L, no=[0x7D]); check("  No: only the return", ok and standing(g) == [DANCER] and QUEEN in in_pile(g, 0, HAND), state(g))
    d.case([DANCER, a, LADY], [b], hand=[22]); ok = monster(d, 0, at=[(0x7F, (0, 0, 1)), (0x7F, (0, 0, 2))], lists=L); check("  only WIND monsters", ok and a in standing(g) and LADY in standing(g), state(g))
    d.case([DANCER, LADY, a], [b, b], hand=[raiza, 22]); ok = monster(d, 0, at=[(0x7F, (0, 0, 1)), (0x7A, (0, 0, 2)), (0x7F, (1, 0, 0))], lists=L, pick=[0]); g.run(100); go(d, at=[(0x7F, (1, 0, 0))]); print("       ", state(g))
    check("  a Tribute Summon: Raiza, with his effect", raiza in standing(g) and a in dead(g) and len(standing(g, 1)) == 1, state(g))
    d.case([DANCER, LADY], [b], [], [-22], hand=[22, 23]); ground(d); ok = monster(d, 0, at=[(0x7F, (0, 0, 1)), (0x7F, (1, 5, 0))], lists=L); g.run(60); go(d, at=[(0x7F, (1, 5, 0))]); check("  back and Summoned again: the Hunting Ground hunts once more", LADY in standing(g) and on_field(g, 1)[5] == 0, state(g))
    g.sheet("harpie_dancer", 6)


def storm():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); jinzo, cannon = named("Jinzo", "Cannon Soldier"); boss = FIRST + 6
    d.case([QUEEN], [jinzo, b], hand=[STORM, 22]); check("Jinzo stands there: no Trap out of the hand", not offered(g, 0) & ACTIVATE); d.leave()
    lord = named("Command Knight")[0] if any(name(n) == "Command Knight" for n in range(1, 1087)) else None
    pet = PET
    d.case([QUEEN], [pet, LADY], hand=[STORM, 22]); before = d.worth(1, 0); ok = use(d, 0, ACTIVATE); g.run(60); check("Harpie's Feather Storm out of the hand: the opponent's Pet Dragon loses its bonus", ok and before[0] == 3000 and d.worth(1, 0)[0] == 2400 and STORM in dead(g), (before, d.worth(1, 0), state(g)))
    k = lambda: [bool(g.u8(zone(1, z) + 0x91) & 8) for z in range(5)]; check("  only the Effect Monster is struck", k()[:2] == [True, False], k())
    pile(g, 1, HAND, [22]); pile(g, 1, DECK, [22] * 9); pile(g, 0, DECK, [22] * 9); through(d); g.run(60); w = d.worth(1, on_field(g, 1).index(pet)) if pet in on_field(g, 1) else 0; check("  the next turn: it is over", not any(k()) and w and w[0] >= 2700, (w, k(), state(g)))
    d.case([QUEEN], [pet], [-STORM]); ok = turn_over(d, 0); check("  Set and turned over", ok and k()[0] and STORM in dead(g), (k(), state(g)))
    wind = next(n for n in range(1, 1087) if type_(n) == 16 and stat(n) >> 29 == 6 and n not in (675, *range(680, 685)))
    d.case([wind], [pet], [-STORM], hand=[STORM, 22]); m = offered(g, 0); d.leave(); check(f"  with {name_of(wind)}: not from the hand, but when it was Set", not m & ACTIVATE and turn_over(d, 0) and k()[0], (hex(m), state(g)))
    for why, m, t in (("no Winged Beast", [a], [pet]), ("no Effect Monster over there", [QUEEN], [b]), ("a face-down one does not count", [QUEEN], [-pet])): d.case(m, t, hand=[STORM, 22]); r = offered(g, 0); d.leave(); check(f"  {why}: not offered", not r & ACTIVATE, hex(r))
    # an effect the computer activates while the Storm is over its monster; here the player's own monster under a Storm of the other side
    d.case([cannon, a], [QUEEN], hand=[22]); check("(Cannon Soldier can act)", act(d, 0)); d.leave()
    for yes in (1, 0):
        d.case([QUEEN], [], hand=[STORM, 22], deck=[22] * 9); pile(g, 1, HAND, [22]); lay(g, 1, 0, pet, True); pile(g, 1, DECK, [22] * 9); g.run(10); asked = 0; g.press("b", 60)
        if message(g): g.press("down", 12)
        g.press("a", 60)
        for _ in range(300):
            if phase(g)[0] == 1 and message(g): g.run(40); g.shot(); asked += 1; g.press("a", 60) if yes else (g.press("right", 14), g.press("a", 60))
            elif phase(g)[0] == 1 and any(k()): break
            elif message(g): g.press("a", 20)
            elif asked and phase(g)[0] == 0: break
            else: g.run(6)
        g.run(20); g.shot(); r = (asked, k(), state(g))
        if yes: check("the computer's turn: the player is asked for the card in the hand", asked == 1 and k()[0] and STORM not in in_pile(g, 0, HAND), r)
        else: check("  No: asked once, the card stays", asked == 1 and not any(k()) and STORM in in_pile(g, 0, HAND), r)
    g.sheet("feather_storm", 6)


def rest():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); deck = [23, 24, 25, 26]
    d.case([a], [b], hand=[REST, 22], grave=[QUEEN, LADY, a, CYBER, DUSTER], deck=deck); ok = use(d, 0, ACTIVATE); check("Harpie's Feather Rest: three Harpies into the Deck, one card drawn", ok and dead(g) == sorted([a, DUSTER, REST]) and len(in_pile(g, 0, HAND)) == 2 and len(in_pile(g, 0, DECK)) == 6, state(g))
    dragon = next(n for n in range(1, 1087) if type_(n) == 1 and level(n) < 4 and not kind(n))
    for why, m, n in (("with Harpie's Pet Dragon", [PET], 2), ("with Harpie Lady Sisters", [SISTERS], 2), ("with Channeler beside a Dragon, Level 7", [CHANNELER, dragon], 2), ("with Channeler alone", [CHANNELER], 1), ("with another monster of Level 5 or more", [802], 1)):
        d.case(m, [b], hand=[REST, 22], grave=[QUEEN, LADY, CYBER], deck=deck); use(d, 0, ACTIVATE); check(f"  {why}: {n}", len(in_pile(g, 0, HAND)) == 1 + n and len(in_pile(g, 0, DECK)) == 7 - n, state(g))
    d.case([a], [b], hand=[REST, 22], grave=[QUEEN, LADY, DUSTER, a], deck=deck); check("  two Harpie monsters: not offered", not offered(g, 0) & ACTIVATE); d.leave()
    g.sheet("feather_rest", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); ego = named("Elegant Egotist")[0]; wall = cards(1, atk=2900)[0]
    def turn(mine, theirs, h, deck=(22,) * 9, gr=(), spells=(), my_spells=()):
        d.case(list(mine), list(theirs), list(my_spells), list(spells), hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, DECK, list(deck)); pile(g, 1, GRAVE, list(gr)); pile(g, 0, DECK, [22] * 9)
        for i in range(len(spells)): g.write(zone(1, 5 + i) + 0x91, [4])
        g.run(4); computer_turn(d); g.shot(); return on_field(g, 1), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND)
    f, gr, h = turn([], [], [QUEEN, LADY], deck=[22, HUNTING, *[23] * 8]); check("the computer: Queen fetches the Hunting Ground when another Harpie is there", QUEEN in gr and HUNTING in f + gr + h and LADY in f, (f, gr, h))
    f, gr, h = turn([], [], [QUEEN], deck=[22, HUNTING, *[23] * 8]); check("  alone she is Summoned", QUEEN in f and HUNTING not in h, (f, gr, h))
    f, gr, h = turn([wall], [], [HUNTING, QUEEN], my_spells=[-23]); check("  Hunting Ground before the Harpie: the player's Set card falls", on_field(g, 0)[5] == 0 and HUNTING in f, (f, gr, h, on_field(g, 0)))
    f, gr, h = turn([wall], [], [SIGN, LADY], deck=[22, ego, SISTERS, *[23] * 8]); check("  Hysteric Sign", SIGN in f and (ego in h + gr), (f, gr, h)); print("       ", f, gr, h)
    f, gr, h = turn([wall], [CHANNELER], [LADY, 22], deck=[22, PET, *[23] * 8]); check("  Channeler brings a Harpie in Defense", PET in f and LADY in gr, (f, gr, h))
    f, gr, h = turn([wall], [DANCER], [HUNTING, QUEEN], my_spells=[-23, -24]); print("       Dancer:", f, gr, h, on_field(g, 0)); check("  Hunting Ground and Dancer: both Set cards", on_field(g, 0)[5:7] == [0, 0], (f, gr, h, on_field(g, 0)))
    f, gr, h = turn([wall], [], [REST, 22], gr=[QUEEN, LADY, CYBER]); check("  Feather Rest", REST in gr and len(gr) >= 1 and QUEEN not in gr, (f, gr, h))
    f, gr, h = turn([wall, 802], [LADY], [22], spells=[-ICARUS]); check("  Icarus Attack on the two strongest", ICARUS in gr and standing(g) == [], (f, gr, h, on_field(g, 0)))
    f, gr, h = turn([a], [QUEEN], [22], spells=[-ICARUS]); check("    not for one card", f[5] == ICARUS, (f, gr, h))
    f, gr, h = turn([wall], [a], [REST, SIGN, HUNTING, STORM, 22], gr=[QUEEN]); check("  none of it without need: the turn goes on", REST not in gr, (f, gr, h))
    # its answer to the player's effect
    cannon = named("Cannon Soldier")[0]; d.case([cannon, b], [QUEEN], [], [-STORM], hand=[22]); older(g, 1, 0); n = lp(g, 1); ok = act(d, 0)
    for _ in range(40):
        if message(g): g.press("a", 30)
        elif resolving(g): to(g, 0, 0, 1); g.press("a", 40)
        else: g.run(12)
    check("  Feather Storm answers Cannon Soldier: no damage", ok and STORM in in_pile(g, 1, GRAVE) and lp(g, 1) == n, (ok, n, lp(g, 1), state(g), in_pile(g, 1, GRAVE)))
    g.sheet("mai_computer", 4)


PARTS = dict(shown=shown, queen=queen, names=names, hunting=hunting, icarus=icarus, channeler=channeler, sign=sign, dancer=dancer, storm=storm, rest=rest, computer=computer)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
