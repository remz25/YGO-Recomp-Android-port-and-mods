#!/usr/bin/env python3
"""Plays the cards of the Nameless Duelist's decks (hack/nameless.c) in an emulator (mGBA), and lets the computer play them.

usage: test_nameless.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_gods import reborn as reborn_, small, act, named, computer_turn, in_battle
from test_themed import battle, tribute
from test_magician import through, nowhere, spot, up
from test_mai import standing, defends, dead
from test_wwe import check
from test_masters import name_of
from test_joey import state, lp, settle, offered
T.NET = True

METAL, CAPTAIN, BOUNDER, LUSTER, LUSTER_2, LORD, CAVE, BEHEMOTH, SPEAR, FLUTE, BREAKER, COMMANDER, ENVOY, LADY, REAPER = range(1197, 1212)
SPECIAL, BLUE, KYCOO = 0x800, 802, 1052
VALUES = {METAL: (2800, 2400, 2, 1, 10), CAPTAIN: (1200, 400, 5, 15, 3), BOUNDER: (1700, 1000, 1, 7, 4), LUSTER: (1900, 1600, 6, 1, 4), LUSTER_2: (2400, 1400, 6, 1, 6), LORD: (1200, 1100, 2, 18, 4), CAVE: (2000, 100, 6, 1, 4),
          BEHEMOTH: (1500, 1200, 6, 1, 3), SPEAR: (1900, 0, 6, 1, 4), BREAKER: (1600, 1000, 2, 18, 4), COMMANDER: (2400, 1900, 1, 18, 6), ENVOY: (3000, 2500, 1, 15, 8), LADY: (1500, 1600, 1, 15, 4), REAPER: (300, 200, 2, 2, 3)}
def start(): d = Duel(later=True); learn(d); return (d, d.g, *small(2))
def their(g, h=(), gr=(), deck=(22,) * 9): pile(g, 1, HAND, list(h)); pile(g, 1, GRAVE, list(gr)); pile(g, 1, DECK, list(deck)); pile(g, 0, DECK, [22] * 9); g.run(4)
def answer(d, yes=True):                                            # the next question
    g = d.g; g.until(lambda: message(g), "", 40, 15); g.shot()
    if not yes: g.press("right", 16)
    g.press("a", 60)
def pick(d, n=0):                                                   # out of a list, card n; a message may come first
    g = d.g; g.until(lambda: message(g), "", 12, 10); g.until(lambda: not message(g), "a", 6, 40); g.run(50)
    for _ in range(n): g.press("down", 14)
    g.shot(); g.press("right", 14); g.press("a", 60)
def special(d, i, *where):                                          # Special Summon out of the hand; where: the zone, or places in the two lists
    g = d.g
    if not hand(d, i, SPECIAL): return False
    return True
def over(d): g = d.g; g.press("b", 60); g.press("a", 90); g.run(100)       # the Battle Phase ends
def spells_of(g, p): return [c for c in on_field(g, p)[5:11] if c]


def shown():
    d, g, a, b = start()
    for c, (k, f, at, t, l) in VALUES.items():
        d.case([c]); s = stat(c); w = d.worth(0, 0); check(f"{name_of(c)}: {k}/{f}, Attribute, Type, Level", w == (k, f) and (s >> 29, s >> 20 & 31, s >> 25 & 15) == (at, t, l), (w, s >> 29, s >> 20 & 31, s >> 25 & 15))
    for c in (LUSTER, LUSTER_2): check(f"{name_of(c)} is a Normal Monster", stat(c) >> 18 & 3 == 0)
    for c in range(METAL, REAPER + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("nameless_shown", 9)


def metal():
    d, g, a, b = start(); reborn, change = named("Monster Reborn", "Change of Heart")
    d.case([LUSTER, a], [b], hand=[METAL, b]); ok = hand(d, 0, SPECIAL); g.press("a", 60); to(g, 0, 0, 1); g.press("a", 40); check("Darkness Metal Dragon: another Type is refused", METAL in in_pile(g, 0, HAND) and a in standing(g), state(g))
    to(g, 0, 0, 0); g.press("a", 60); g.run(120); g.press("a", 60); settle(d); g.shot()
    check("  Special Summoned for a Dragon, which is out of play", ok and METAL in standing(g) and nowhere(g, LUSTER) and in_pile(g, 0, HAND) == [b], state(g))
    ok = play(d, 0, SUMMON); check("  the turn's Normal Summon is still free", b in on_field(g, 0)[:5], state(g))
    for why, m, t in (("no Dragon", [a], [b]), ("it is face-down", [-LUSTER], [b]), ("only the opponent has one", [a], [LUSTER])): d.case(m, t, hand=[METAL, 22]); m_ = offered(g, 0); check(f"  {why}: not offered", not m_ & SPECIAL, hex(m_)); d.leave()
    d.case([LUSTER, SPEAR], [b], hand=[METAL, METAL, 22]); hand(d, 0, SPECIAL); g.press("a", 60); to(g, 0, 0, 0); g.press("a", 60); g.run(120); g.press("a", 60); settle(d); m_ = offered(g, 0); check("  only once in a turn", METAL in standing(g) and not m_ & SPECIAL, (hex(m_), state(g))); d.leave()
    d.case([LUSTER], [b], hand=[METAL, 22]); hand(d, 0, SPECIAL); g.press("a", 60); g.press("b", 60); d.leave(); check("  B: nothing happens", standing(g) == [LUSTER] and METAL in in_pile(g, 0, HAND), state(g))
    d.case([METAL], [b], hand=[22, LUSTER], grave=[a, BLUE, METAL]); ok = act(d, 0); pick(d, 1); g.run(60); g.press("a", 60); settle(d); check("his effect: a Dragon of the Graveyard", ok and BLUE in standing(g) and METAL in in_pile(g, 0, GRAVE), state(g))
    check("  once in a turn", not act(d, 0)); check("  and he may attack", in_battle(d, 0))
    d.case([METAL], [b], hand=[22, LUSTER], grave=[a]); ok = act(d, 0); g.run(60); settle(d); check("  of the hand", ok and LUSTER in standing(g) and in_pile(g, 0, HAND) == [22], state(g))
    d.case([METAL], [b], hand=[22, METAL], grave=[a, METAL]); check("  not another one of his name", not act(d, 0), state(g)); d.leave()
    d.case([], [b], hand=[reborn, 22], grave=[METAL]); reborn_(d); settle(d); check("  Monster Reborn brings him back", METAL in standing(g), state(g))
    g.sheet("dark_metal", 6)


def captain():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]; hit = atk(big); raider = named("Axe Raider")[0]
    d.case([], [b], hand=[CAPTAIN, LUSTER, BLUE, 22]); hand(d, 0, SUMMON); g.press("a", 60); answer(d); pick(d, 0); g.run(80); g.press("a", 60); settle(d); check("Marauding Captain: Level 4 out of the hand", CAPTAIN in standing(g) and LUSTER in standing(g) and BLUE in in_pile(g, 0, HAND), state(g))
    d.case([], [b], hand=[CAPTAIN, LUSTER, 22]); hand(d, 0, SUMMON); g.press("a", 60); answer(d, False); settle(d); check("  No: only he", standing(g) == [CAPTAIN], state(g))
    d.case([], [b], hand=[CAPTAIN, BLUE]); play(d, 0, SUMMON); check("  nothing of Level 4: not asked", standing(g) == [CAPTAIN] and quiet(g), state(g))
    d.case([big], [CAPTAIN, raider, b]); battle(d, 0, 1); check("  the other Warrior cannot be attacked", raider in on_field(g, 1) and lp(g, 1) == 8000, state(g)); to(g, 1, 0, 2); g.press("a", 60); g.run(260); settle(d); check("  another monster can", b in in_pile(g, 1, GRAVE), state(g))
    d.case([big], [CAPTAIN, raider]); battle(d, 0, 0); check("  he himself can", CAPTAIN in in_pile(g, 1, GRAVE), state(g))
    d.case([big], [CAPTAIN, CAPTAIN]); check("  two of them: nobody can be attacked", not in_battle(d, 0))
    for mine, want in (([CAPTAIN, raider], CAPTAIN), ([CAPTAIN, CAPTAIN], 0)):
        d.case(mine, [big]); their(g); computer_turn(d); lost = in_pile(g, 0, GRAVE); check("  the computer attacks the Captain, not the one behind him" if want else "  and nobody behind two of them", lost == ([want] if want else []), state(g))
    g.sheet("captain", 6)


def bounder():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]; hit = atk(big)
    d.case([big], [BOUNDER]); battle(d, 0, 0); settle(d); check("Reflect Bounder, attacked: the attacker's ATK as damage, and it is gone", (lp(g, 0), lp(g, 1)) == (8000 - atk(big), 8000 - atk(big) + 1700) and BOUNDER in in_pile(g, 1, GRAVE), (lp(g, 0), lp(g, 1), state(g)))
    d.case([a], [BOUNDER]); battle(d, 0, 0); settle(d); check("  it wins the battle and is destroyed all the same", lp(g, 0) == 8000 - (1700 - atk(a)) - atk(a) and BOUNDER in in_pile(g, 1, GRAVE) and a in in_pile(g, 0, GRAVE), (lp(g, 0), state(g)))
    d.case([big], [-BOUNDER]); g.write(zone(1, 0) + 6, [1]); battle(d, 0, 0); settle(d); check("  face-down: nothing of that", lp(g, 0) == 8000 and BOUNDER in in_pile(g, 1, GRAVE), (lp(g, 0), state(g)))
    d.case([BOUNDER], [b]); battle(d, 0, 0); settle(d); check("  when it attacks itself: nothing", lp(g, 0) == 8000 and BOUNDER in standing(g), state(g))
    g.sheet("bounder", 6)


def lord():
    d, g, a, b = start(); axe, change, hole, soul = named("Axe of Despair", "Change of Heart", "Dark Hole", "Snatch Steal")
    d.case([a], [LUSTER, LORD], hand=[change, 22]); play(d, 0, ACTIVATE, [(1, 0, 0)]); settle(d, [(1, 0, 1)]); check("Lord of D.: Change of Heart cannot take the Dragon", LUSTER in standing(g, 1), state(g))
    d.case([a], [LUSTER, b], hand=[change, 22]); hand(d, 0, ACTIVATE); g.press("a", 60); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); settle(d); check("    (without him: yes)", LUSTER in standing(g), state(g))
    d.case([BREAKER], [LUSTER, LORD], hand=[hole]); play(d, 0, ACTIVATE); settle(d); check("  Dark Hole chooses nobody: it takes all", not standing(g, 1), state(g))
    d.case([LUSTER, LORD], [LUSTER, b], hand=[change, 22]); hand(d, 0, ACTIVATE); g.press("a", 60); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); check("  mine protects the opponent's Dragons too", LUSTER in standing(g, 1), state(g)); d.leave()
    d.case([a], [LORD, LUSTER], hand=[FLUTE, LUSTER, BLUE, 22]); hand(d, 0, ACTIVATE); g.press("a", 60); g.run(60); pick(d, 0); g.run(100); g.press("a", 60); answer(d); g.run(60); settle(d)
    check("The Flute of Summoning Dragon: two Dragons, also with the opponent's Lord of D.", LUSTER in standing(g) and BLUE in standing(g) and FLUTE in in_pile(g, 0, GRAVE), state(g))
    d.case([LORD], [b], hand=[FLUTE, LUSTER, BLUE, 22]); hand(d, 0, ACTIVATE); g.press("a", 60); g.run(60); pick(d, 1); g.run(100); g.press("a", 60); g.until(lambda: not message(g), "", 10, 10); g.until(lambda: message(g), "", 40, 10); g.run(40); g.press("right", 16); g.press("a", 60); settle(d); check("  only one, if that is wanted", standing(g) == [LORD, BLUE] and LUSTER in in_pile(g, 0, HAND), state(g))
    for why, m, h in (("no Lord of D.", [a], [FLUTE, LUSTER]), ("no Dragon in the hand", [LORD], [FLUTE, a])): d.case(m, [b], hand=h); check(f"  {why}: cannot be activated", not offered(g, 0) & ACTIVATE); d.leave()
    g.sheet("lord", 6)


def cave():
    d, g, a, b = start(); weak = small(1)[0]
    d.case([], [b], hand=[CAVE, 22]); check("Cave Dragon: Summoned onto an empty field", play(d, 0, SUMMON) and standing(g) == [CAVE], state(g)); check("  alone he cannot attack", not in_battle(d, 0))
    d.case([a], [b], hand=[CAVE, 22]); m = offered(g, 0); check("  not beside another monster", not m & (SUMMON | SET), hex(m)); d.leave()
    d.case([CAVE, LUSTER], [weak]); check("  beside another Dragon he can attack", in_battle(d, 0)); d.case([CAVE, a], [weak]); check("  beside another Type he cannot", not in_battle(d, 0))
    d.case([], [CAVE]); their(g); computer_turn(d); check("  the computer keeps to it: no attack alone", lp(g, 0) == 8000, lp(g, 0)); d.case([], [CAVE, LUSTER]); their(g); computer_turn(d); check("  with another Dragon both attack", lp(g, 0) == 4100, lp(g, 0))
    g.sheet("cave", 6)


def spear():
    d, g, a, b = start(); wall = -next(n for n in range(1, 1087) if type_(n) < 21 and dfn(n) == 1000 and kind(n) == 0 and stat(n) >> 25 & 15 < 5)
    d.case([SPEAR], [wall]); g.write(zone(1, 0) + 6, [1]); battle(d, 0, 0); settle(d); over(d); check("Spear Dragon: 900 through a defence of 1000, then he defends", lp(g, 1) == 7100 and defends(g, 0, 0), (lp(g, 1), defends(g, 0, 0), state(g)))
    d.case([SPEAR], []); battle(d, 0, None); settle(d); over(d); check("  directly: 1900, then he defends", lp(g, 1) == 6100 and defends(g, 0, 0), (lp(g, 1), state(g)))
    d.case([], [SPEAR]); their(g); computer_turn(d); check("  the computer's too", lp(g, 0) == 6100 and defends(g, 1, 0), (lp(g, 0), state(g)))
    g.sheet("spear", 6)


def behemoth():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]; hit = atk(big); hole = named("Dark Hole")[0]; z = lambda p=0: spot(g, p, BEHEMOTH)
    mine = lambda: g.until(lambda: phase(g) == (0, 2) and quiet(g), "a", 100, 30)
    d.case([BEHEMOTH, a], [b], hand=[hole, 22]); their(g); play(d, 0, ACTIVATE); check("Twin-Headed Behemoth, destroyed by Dark Hole", in_pile(g, 0, GRAVE).count(BEHEMOTH) == 1, state(g)); through(d, lambda: phase(g)[0] == 1 and quiet(g)); check("  he is back in the End Phase", z() is not None, state(g))
    mine(); check("  with 1000 and 1000", z() is not None and d.worth(0, z()) == (1000, 1000), state(g))
    pile(g, 0, HAND, [hole, 22]); g.run(10); play(d, 0, ACTIVATE); gone = z() is None; through(d, lambda: phase(g)[0] == 1 and quiet(g)); mine(); check("  only once in a duel", gone and z() is None and BEHEMOTH in in_pile(g, 0, GRAVE), state(g))
    d.case([big], [BEHEMOTH]); their(g); battle(d, 0, 0); settle(d); check("  the computer's, lost in battle", BEHEMOTH in in_pile(g, 1, GRAVE), state(g)); through(d, lambda: phase(g)[0] == 1 and phase(g)[1] == 2 and quiet(g)); check("    comes back too", BEHEMOTH in standing(g, 1), state(g))
    d.case([BEHEMOTH, a], [b], hand=[LUSTER_2, 22]); their(g); tribute(d, 0, 0); check("  Tributed", BEHEMOTH in in_pile(g, 0, GRAVE) and LUSTER_2 in standing(g), state(g)); through(d, lambda: phase(g)[0] == 1 and quiet(g)); check("    he stays there", z() is None, state(g))
    g.sheet("behemoth", 6)


def breaker():
    d, g, a, b = start(); storm = named("Raigeki")[0]; z = lambda: spot(g, 0, BREAKER)
    d.case([a], [b], [], [-287, -storm], hand=[BREAKER, 22]); play(d, 0, SUMMON); check("Breaker, Normal Summoned: a counter, 1900 ATK", z() is not None and d.worth(0, z()) == (1900, 1000), state(g)); g.shot()
    ok = act(d, z()); settle(d, [(1, 5, 1)]); check("  the counter destroys the chosen Set card", ok and storm in in_pile(g, 1, GRAVE) and 287 in on_field(g, 1), state(g)); check("  1600 ATK, and nothing more", d.worth(0, z()) == (1600, 1000) and not act(d, z()), d.worth(0, z()))
    d.case([a], [b], hand=[BREAKER, 22]); play(d, 0, SUMMON); check("  no Spell or Trap there: not offered", not act(d, z())); d.leave()
    d.case([BREAKER], [b], [], [-287]); check("  without a counter: nothing", d.worth(0, 0) == (1600, 1000) and not act(d, 0)); d.leave()
    d.case([a], [b], [], [-287], hand=[BREAKER, 22]); play(d, 0, SET); check("  Set: no counter", not up(g, 0, z()) and not act(d, z()), state(g)); d.leave()
    g.sheet("breaker", 6)


def commander():
    d, g, a, b = start(); change = named("Change of Heart")[0]; eater, = named("Man-Eater Bug")
    d.case([ENVOY], [COMMANDER]); ok = act(d, 0); settle(d, [(1, 0, 0)]); check("Chaos Command Magician: the Envoy's effect is negated", ok and COMMANDER in standing(g, 1), state(g))
    d.case([ENVOY], [b]); ok = act(d, 0); settle(d, [(1, 0, 0)]); check("    (another monster: out of play)", ok and nowhere(g, b), state(g))
    d.case([-eater], [COMMANDER, b]); to(g, 0, 0, 0); g.press("a", 60); g.press("a", 60); g.run(80); d.resolve([(1, 0, 0)]); g.until(lambda: not message(g), "a", 6, 40); to(g, 1, 0, 0); g.press("a", 60); settle(d); check("  Man-Eater Bug's too", COMMANDER in standing(g, 1), state(g))
    d.case([a], [COMMANDER], hand=[change, 22]); hand(d, 0, ACTIVATE); g.press("a", 60); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); settle(d); check("  a Spell Card works", COMMANDER in standing(g), state(g))
    g.sheet("commander", 6)


def envoy():
    d, g, a, b = start(); light, light2 = cards(2, attribute=1) if False else [n for n in range(1, 1087) if type_(n) < 21 and attribute(n) == 1 and kind(n) == 0][:2]; dark = next(n for n in range(1, 1087) if type_(n) < 21 and attribute(n) == 2 and kind(n) == 0); reborn = named("Monster Reborn")[0]
    d.case([a], [b], hand=[ENVOY, b], grave=[light, a, light2, dark]); m = offered(g, 0); check("Envoy of the Beginning: only the Special Summon", m & (SUMMON | SET) == 0 and m & SPECIAL, hex(m)); d.leave()
    hand(d, 0, SPECIAL); pick(d, 1); pick(d, 0); g.run(120); g.press("a", 60); settle(d); check("  the chosen LIGHT monster and a DARK one are out of play", ENVOY in standing(g) and in_pile(g, 0, GRAVE) == [light, a], state(g))
    z = spot(g, 0, ENVOY); check("  the turn's Normal Summon is free", play(d, 0, SUMMON) and b in standing(g), state(g))
    ok = act(d, z); settle(d, [(1, 0, 0)]); check("  removes a monster from play", ok and not standing(g, 1), state(g)); check("  and does not attack in this turn, nor again", not act(d, z) and not in_battle(d, z))
    for why, gr, t in (("no DARK monster", [light], [b]), ("no LIGHT monster", [dark], [b]), ("the opponent's Kycoo guards the Graveyard", [light, dark], [KYCOO])): d.case([a], t, hand=[ENVOY, 22], grave=gr); check(f"  {why}: not offered", not offered(g, 0) & SPECIAL); d.leave()
    d.case([a], [b], hand=[reborn, 22], grave=[ENVOY]); check("  Monster Reborn cannot bring him back", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([ENVOY], [a, b]); battle(d, 0, 0); settle(d); check("  he has won a battle: one more attack", in_battle(d, 0), state(g)); battle(d, 0, 1); settle(d); check("    also won; and no third one", not standing(g, 1) and not in_battle(d, 0), (state(g), lp(g, 1)))
    d.case([ENVOY], []); battle(d, 0, None); settle(d); check("  after a direct attack: no second one", lp(g, 1) == 5000 and not in_battle(d, 0), lp(g, 1))
    g.sheet("envoy", 6)


def lady():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]; hit = atk(big)
    d.case([LADY], [big]); battle(d, 0, 0); settle(d); check("D.D. Warrior Lady lost against 2000: both out of play", nowhere(g, LADY) and nowhere(g, big) and lp(g, 0) == 8000 - hit + 1500, state(g))
    d.case([LADY], [b]); battle(d, 0, 0); settle(d); check("  won: both, if that is wanted", nowhere(g, LADY) and nowhere(g, b), state(g))
    d.case([LADY], [b]); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60); to(g, 0, 0, 0); g.press("a", 40); g.press("right", 16); g.press("a", 40); g.run(40); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); answer(d, False); settle(d); check("  No: an ordinary battle", LADY in standing(g) and b in in_pile(g, 1, GRAVE), state(g))
    d.case([LADY], []); battle(d, 0, None); settle(d); check("  a direct attack: nothing", LADY in standing(g) and lp(g, 1) == 6500, state(g))
    d.case([big], [LADY]); battle(d, 0, 0); settle(d); check("  the computer's takes the stronger one with her", nowhere(g, LADY) and nowhere(g, big), state(g))
    d.case([a], [LADY]); battle(d, 0, 0); settle(d); check("  and does not, when she has won", LADY in standing(g, 1) and a in in_pile(g, 0, GRAVE), state(g))
    g.sheet("lady", 6)


def reaper():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]; hit = atk(big); axe, hole, change = named("Axe of Despair", "Dark Hole", "Change of Heart")
    d.case([big], [REAPER]); battle(d, 0, 0); settle(d); check("Spirit Reaper: the first battle does not destroy it, the damage counts", REAPER in standing(g, 1) and lp(g, 1) == 8000 - hit + 300, (lp(g, 1), state(g)))
    d.case([big, BLUE], [REAPER]); battle(d, 0, 0); settle(d); one = REAPER in standing(g, 1); battle(d, 1, 0); settle(d); check("  the second battle of the same turn does", one and not standing(g, 1) and REAPER in in_pile(g, 1, GRAVE), state(g))
    d.case([REAPER], [big]); their(g); computer_turn(d); one = REAPER in standing(g); computer_turn(d); check("  one attack in each of two turns: it stays", one and REAPER in standing(g), state(g))
    d.case([REAPER], [big, BLUE]); their(g); computer_turn(d); check("  two attackers of the computer: gone", REAPER in in_pile(g, 0, GRAVE), state(g))
    d.case([REAPER], [], hand=[22]); their(g, [a, b]); battle(d, 0, None); settle(d); check("  a direct attack: 300, and a card of the hand", lp(g, 1) == 7700 and len(in_pile(g, 1, HAND)) == 1 and len(in_pile(g, 1, GRAVE)) == 1, (lp(g, 1), state(g)))
    d.case([REAPER], [b], hand=[axe, 22]); hand(d, 0, ACTIVATE); g.run(30); g.press("a", 40); to(g, 0, 0, 0); g.press("a", 60); settle(d); check("  chosen as a target: destroyed", REAPER in in_pile(g, 0, GRAVE), state(g))
    d.case([ENVOY], [REAPER, b]); act(d, 0); settle(d, [(1, 0, 1)]); check("  another one is the target: he stays", REAPER in standing(g, 1), state(g))
    d.case([REAPER], [b], hand=[hole, 22]); play(d, 0, ACTIVATE); settle(d); check("  Dark Hole: destroyed", REAPER in in_pile(g, 0, GRAVE), state(g))
    g.sheet("reaper", 6)


def computer(part):
    d, g, a, b = start(); light = LADY; dark = REAPER
    def turn(mine, theirs, h, gr=(), spells=(), my_grave=(), deck=(22,) * 9, my_hand=(22,), life=None):
        d.case(list(mine), list(theirs), list(spells), [], hand=list(my_hand), grave=list(my_grave)); their(g, h, gr, deck)
        if life: g.write(SIDE(0), struct.pack("<H", life))
        computer_turn(d); g.shot(); return on_field(g, 1), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND), on_field(g, 0), lp(g, 0)
    if part == 0:
        f = turn([BLUE], [LUSTER], [METAL], gr=[]); check("the computer: Darkness Metal Dragon for its Dragon", METAL in f[0][:5] and nowhere(g, LUSTER), f)
        f = turn([], [METAL], [22], gr=[BLUE]); check("  his effect: Blue-Eyes out of the Graveyard", BLUE in f[0][:5], f)
        f = turn([], [], [LORD, FLUTE, BLUE, LUSTER_2, 22]); check("  Lord of D. and the Flute: two Dragons at once", {LORD, BLUE, LUSTER_2} <= set(f[0][:5]) and FLUTE in f[1], f)
        f = turn([], [], [CAPTAIN, LUSTER]); check("  Marauding Captain brings another one", {CAPTAIN, LUSTER} <= set(f[0][:5]) or LUSTER in f[0][:5], f)
    if part == 1:
        f = turn([], [], [BREAKER, 22], spells=[-287]); check("  Breaker destroys a Set card", BREAKER in f[0][:5] and 287 not in f[3], f)
        f = turn([], [], [ENVOY, 22], gr=[light, dark, a]); check("  the Envoy comes, and attacks", ENVOY in f[0][:5] and f[1] == [a] and f[4] == 5000, f)
        f = turn([METAL + 0, a], [ENVOY], [22]); check("  he attacks twice when he has won", f[4] < 8000 and not any(f[3][:5]), f)
        obelisk = 1146; f = turn([BLUE, 1061], [ENVOY], [22]); check("  and removes what he cannot beat, or attacks", f[3][:5].count(0) >= 4, f)
        f = turn([], [KYCOO], [22], my_grave=[BLUE, a, b]); check("Kycoo hits for the computer: it removes two itself, the strongest first", f[4] == 6200 and in_pile(g, 0, GRAVE) in ([a], [b]), (f, in_pile(g, 0, GRAVE)))
        f = turn([a], [LADY], [22]); check("  Warrior Lady attacks", a in in_pile(g, 0, GRAVE), f)
        f = turn([], [REAPER], [22], my_hand=(22, 23)); check("  Spirit Reaper takes a card of the hand", f[4] == 7700 and len(in_pile(g, 0, HAND)) <= 2 and len(in_pile(g, 0, GRAVE)) == 1, (f, state(g)))
    if part == 2:
        curtain, energy, noble, hayabusa, bass, magician = named("Dark Magic Curtain", "Dark Energy", "Nobleman of Extermination", "Hayabusa Knight", "Mech Bass", "Dark Magician")
        f = turn([], [], [curtain, 22], deck=(22, magician, 22, 22, 22, 22, 22)); check("Dark Magic Curtain by the computer: Dark Magician, for half of its Life Points", magician in f[0][:5] and g.u16(SIDE(1)) == 4000, (f, g.u16(SIDE(1))))
        f = turn([], [KYCOO], [energy, 22]); check("Dark Energy stays in the hand: no Fiend there", energy in f[2], f)
        f = turn([cards(1, atk=2000)[0]], [a], [noble, 22], spells=[-287]); check("Nobleman of Extermination: the player's Set card", noble in f[1] and 287 not in f[3], f)
        f = turn([], [hayabusa], [22]); check("Hayabusa Knight attacks twice for the computer", f[4] == 6000, f)
        f = turn([], [bass], [22]); check("Mech Bass attacks", f[4] < 8000, f)
    g.sheet(f"nameless_computer{part}", 6)


PARTS = dict(shown=shown, metal=metal, captain=captain, bounder=bounder, lord=lord, cave=cave, spear=spear, behemoth=behemoth, breaker=breaker, commander=commander, envoy=envoy, lady=lady, reaper=reaper, **{f"computer{i}": lambda i=i: computer(i) for i in range(3)})
if __name__ == "__main__":
    T.main(__doc__, PARTS)
