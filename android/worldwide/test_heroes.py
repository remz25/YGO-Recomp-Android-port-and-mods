#!/usr/bin/env python3
"""Plays Koyo's Elemental HEROes (hack/heroes.c) in an emulator (mGBA), and lets the computer play them.

usage: test_heroes.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_gods import reborn as reborn_, small, act, named, computer_turn, in_battle
from test_themed import battle
from test_magician import through, nowhere, up
from test_mai import standing, defends, dead, go, use, monster, turn_over
from test_wwe import check
from test_masters import name_of
from test_joey import state, lp, settle, offered
T.NET = True

(AVIAN, BURST, CLAY, SPARK, BUBBLE, WILD, BLADE, WOODSMAN, STRATOS, SHADE, WINGED, WROUGHT, EMERGENCY, RECOVERY, MIRACLE, REINFORCE, SKYSCRAPER, JUSTICE, SIGNAL,
 FLAME, THUNDER, STEAM, RAMPART, WILD_WING, WILDEDGE, TEMPEST, ELECTRUM, SHINING, SHAMAN) = range(1212, 1241)
SPECIAL, POLY, BLUE = 0x800, 1007, 802
MADE = {FLAME: (AVIAN, BURST), THUNDER: (SPARK, CLAY), STEAM: (BURST, BUBBLE), RAMPART: (CLAY, BURST), WILD_WING: (WILD, AVIAN), WILDEDGE: (WILD, BLADE), TEMPEST: (AVIAN, SPARK, BUBBLE), ELECTRUM: (AVIAN, BURST, CLAY, BUBBLE), SHINING: (FLAME, SPARK), SHAMAN: (WILD, SHADE)}
VALUES = {AVIAN: (1000, 1000, 6, 15, 3), BURST: (1200, 800, 4, 15, 3), CLAY: (800, 2000, 5, 15, 4), SPARK: (1600, 1400, 1, 15, 4), BUBBLE: (800, 1200, 3, 15, 4), WILD: (1500, 1600, 5, 15, 4), BLADE: (2600, 1800, 5, 15, 7),
          STRATOS: (1800, 300, 6, 15, 4), SHADE: (1600, 1800, 2, 15, 5), ELECTRUM: (2900, 2600, 1, 15, 10)}
def start(): d = Duel(later=True); learn(d); return (d, d.g, *small(2))
def their(g, h=(), gr=(), deck=(22,) * 9): pile(g, 1, HAND, list(h)); pile(g, 1, GRAVE, list(gr)); pile(g, 1, DECK, list(deck)); pile(g, 0, DECK, [22] * 9); g.run(4)
def fusions(g, p=0): return in_pile(g, p, FUSION)
def look(d, z=0): return d.worth(0, z)[0]


def answers(d, z=5, stop=lambda: False, limit=300):                 # yes to 'activate a Trap card?', and then the Set card
    g = d.g
    for _ in range(limit):
        if stop(): return True
        if message(g): g.press("a", 50)
        elif resolving(g) and g.u8(STEP) == 0x7E: g.press("right", 14); g.press("a", 40)
        elif on_field(g, 0)[z] == SIGNAL and SIGNAL in on_field(g, 0) and (phase(g)[0] or _ > 4): to(g, 0, 5, z - 5); g.press("a", 40); g.shot(); g.press("right", 14); g.press("a", 40)
        else: g.run(20)
    return False


def shown():
    d, g, a, b = start()
    for c, w in VALUES.items(): s = stat(c); d.case([c]); v = d.worth(0, 0); check(f"{name_of(c)}: {w}", v == w[:2] and (s >> 29, s >> 20 & 31, s >> 25 & 15) == w[2:], (v, s >> 29, s >> 20 & 31, s >> 25 & 15))
    check("ten Fusion Monsters", all(stat(c) >> 18 & 3 == 2 for c in range(FLAME, SHAMAN + 1)) and not any(stat(c) >> 18 & 3 == 2 for c in range(AVIAN, FLAME)), [hex(stat(c)) for c in range(AVIAN, SHAMAN + 1)])
    for c in (STRATOS, SKYSCRAPER, SIGNAL): d.case(hand=[c]); to(g, 0, 11, 0); g.press("a", 60); g.press("b", 40); g.shot()
    g.sheet("heroes_shown", 7)


def poly(part):
    d, g, a, b = start()
    for f, m in list(MADE.items())[part::2]:
        for where in ("hand", "field", "both"):
            if len(m) == 4 and where == "hand": pass
            mine = m if where == "field" else m[:1] if where == "both" else (); rest = [c for c in m if c not in mine]
            d.case(mine, [b], fusion=[f], hand=[POLY, *rest, 22]); their(g)
            ok = hand(d, 0, ACTIVATE); listed = 0
            for _ in range(90):
                if f in standing(g) or (_ > 4 and quiet(g)): break
                if message(g): g.press("a", 50)
                elif g.u8(STEP) == 126 and listed < 2: listed += 1; g.run(40); g.shot(); g.press("right", 16); g.press("a", 60)
                elif resolving(g) or phase(g) == (0, 2):
                    q = [z for z, c in enumerate(on_field(g, 0)[:5]) if c in m]; h = [i for i, c in enumerate(in_pile(g, 0, HAND)) if c in m]; k = [(0, 0, z) for z in q] + [(0, 11, i) for i in h]
                    if k and resolving(g): to(g, *k[_ % len(k)]); g.press("a", 50)
                    else: g.run(30)
            g.run(100); go(d, at=[(0x7F, (1, 0, 0)), (0x7C, (1, 0, 0))]); g.shot()
            check(f"Polymerization, {where}: {name_of(f)}", ok and f in standing(g) and not set(m) & set(standing(g) + in_pile(g, 0, HAND)) and (f == ELECTRUM or set(m) <= set(dead(g))) and fusions(g) == [] and in_pile(g, 0, HAND) == [22], state(g))
        d.case(m[:-1], [b], fusion=[f], hand=[POLY, 22]); check("  one is missing: not offered", not offered(g, 0) & ACTIVATE)
    g.sheet(f"heroes_poly{part}", 8)


def converge(part):
    d, g, a, b = start()
    for f, m in list(MADE.items())[part::2]:
        d.case(m, [b], fusion=[f], hand=[22]); their(g)
        ok = d.summon(range(len(m))); g.press("a", 60); go(d, at=[(0x7F, (1, 0, 0)), (0x7C, (1, 0, 0))]); g.shot()
        check(f"Convergence Summon: {name_of(f)}", ok and standing(g) == [f] and (f == ELECTRUM or set(m) <= set(dead(g))) and fusions(g) == [], state(g))
    f, m = list(MADE.items())[part]
    d.case([m[0], a], [b], fusion=[f], hand=[22]); d.summon((0, 1)); d.leave(); check("  another monster does not count", f not in standing(g) and a in standing(g), state(g))
    g.sheet(f"heroes_converge{part}", 6)


def bubble():
    d, g, a, b = start()
    d.case([], [b], hand=[BUBBLE], deck=[22, 23, 24]); ok = use(d, 0, SPECIAL); check("Bubbleman, the only card in the hand: Special Summoned, two cards drawn", ok and standing(g) == [BUBBLE] and len(in_pile(g, 0, HAND)) == 2, state(g))
    ok = play(d, 0, SUMMON); d.case([a], [b], hand=[BUBBLE], deck=[22, 23, 24]); ok = use(d, 0, SPECIAL); check("  with another monster: no cards", ok and in_pile(g, 0, HAND) == [], state(g))
    d.case([], [b], hand=[BUBBLE, 22]); check("  with another card in the hand: not offered", not offered(g, 0) & SPECIAL)
    d.case([], [b], hand=[BUBBLE], deck=[22, 23, 24]); ok = play(d, 0, SUMMON); go(d); check("  Normal Summoned alone: two cards too", ok and len(in_pile(g, 0, HAND)) == 2, state(g))
    g.sheet("heroes_bubble", 6)


def wild():
    d, g, a, b = start(); mirror, ruin, torrent = named("Mirror Force", "Widespread Ruin", "Torrential Tribute")
    for c, other in ((mirror, "Mirror Force"), (ruin, "Widespread Ruin")):
        for m, falls in ((SPARK, 1), (WILD, 0)):
            d.case([m], [b], their_spells=[-c], hand=[22]); their(g); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, 0); go(d)
            check(f"{other} against {name_of(m)}: {'falls' if falls else 'stays'}", (m not in standing(g)) == bool(falls), (state(g), on_field(g, 1)))
    g.sheet("heroes_wild", 6)


def woodsman():
    d, g, a, b = start()
    for where, deck, gr in (("Deck", [22, POLY, 22, 22, 22], []), ("Graveyard", [22] * 5, [POLY])):
        d.case([WOODSMAN], [], hand=[22], deck=deck, grave=gr); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 9); through(d, answers=()); check(f"Woodsman in the Standby Phase: Polymerization out of the {where}", POLY in in_pile(g, 0, HAND), state(g))
    d.case([WOODSMAN], [], hand=[22], deck=[22] * 6); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 9); ok = through(d); check("  none there: the turn goes on", phase(g) == (0, 2) and POLY not in in_pile(g, 0, HAND), (ok, phase(g), g.u16(TURN), state(g)))
    g.sheet("heroes_woodsman", 6)


def stratos():
    d, g, a, b = start(); deck = [22, SPARK, AVIAN, 22, BLADE, FLAME - 100]
    d.case([], [b], hand=[STRATOS, 22], deck=deck); ok = play(d, 0, SUMMON); go(d); check("Stratos alone: a HERO out of the Deck", ok and SPARK in in_pile(g, 0, HAND), state(g))
    d.case([AVIAN, CLAY], [b], their_spells=[-287, -288, -289], hand=[STRATOS, 22], deck=deck); ok = hand(d, 0, SUMMON); g.press("a", 60); go(d, at=[(0x7F, (1, 5, 0)), (0x7F, (1, 5, 1)), (0x7F, (1, 5, 2))])
    check("  with two others: destroys two, not three", ok and [c for c in on_field(g, 1)[5:10] if c] == [289] and len(in_pile(g, 0, HAND)) == 1, (on_field(g, 1), state(g)))
    d.case([AVIAN, CLAY], [b], their_spells=[-287, -288], hand=[STRATOS, 22], deck=deck); ok = hand(d, 0, SUMMON); g.press("a", 60)
    for _ in range(40):
        if message(g): g.run(30); g.shot(); g.press("right", 14); g.press("a", 60); break
        g.run(10)
    go(d); check("  No: a HERO out of the Deck", on_field(g, 1)[5:7] == [287, 288] and SPARK in in_pile(g, 0, HAND), (on_field(g, 1), state(g)))
    d.case([], [b], hand=[named("Monster Reborn")[0], 22], grave=[STRATOS], deck=deck); reborn_(d); go(d); check("  Special Summoned too", STRATOS in standing(g) and len(in_pile(g, 0, HAND)) == 2, state(g))
    g.sheet("heroes_stratos", 7)


def shade():
    d, g, a, b = start()
    d.case([], [b], hand=[BLADE, BLADE, 22], grave=[SHADE]); ok = play(d, 0, SUMMON); go(d); check("Necroshade in the Graveyard: Bladedge without a Tribute", ok and standing(g) == [BLADE] and up(g, 0, on_field(g, 0).index(BLADE)), state(g))
    check("  that was the turn's Normal Summon", not offered(g, 0) & SUMMON)
    through(d); m = offered(g, in_pile(g, 0, HAND).index(BLADE)); check("  and only once", not m & SUMMON, (hex(m), state(g)))
    d.case([], [b], hand=[BLADE, 22], grave=[SPARK]); check("  without him: not offered", not offered(g, 0) & SUMMON)
    d.case([], [b], hand=[BLUE, 22], grave=[SHADE]); check("  no HERO: not offered", not offered(g, 0) & SUMMON)
    g.sheet("heroes_shade", 6)


def winged():
    d, g, a, b = start(); big, huge = cards(2, atk=2000)
    d.case([WINGED], [], hand=[22]); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 9); lay(g, 1, 0, BLUE); lay(g, 1, 1, big); g.run(5); g.write(SIDE(0), struct.pack("<H", 8000)); through(d)
    lost = 8000 - lp(g, 0); check("Winged Kuriboh falls: nothing more in that turn", WINGED in dead(g) and lost in (3000 - 300, atk(big) - 300), (lost, state(g)))
    d.case([CLAY], [], hand=[22]); pile(g, 1, HAND, []); pile(g, 1, DECK, [22] * 9); lay(g, 1, 0, BLUE); lay(g, 1, 1, big); g.run(5); through(d); check("  without it, it hurts", lp(g, 0) == 8000 - (3000 - 800) - atk(big), lp(g, 0))
    g.sheet("heroes_winged", 6)


def wrought():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]
    d.case([WROUGHT], [big], hand=[22], grave=[AVIAN, POLY]); their(g); battle(d, 0, 0); go(d); check("Wroughtweiler: a HERO and Polymerization come back", sorted(in_pile(g, 0, HAND)) == sorted([22, AVIAN, POLY]), state(g))
    d.case([WROUGHT], [big], hand=[22], grave=[AVIAN]); their(g); battle(d, 0, 0); go(d); check("  both must be there", in_pile(g, 0, HAND) == [22] and WROUGHT in dead(g), state(g))
    g.sheet("heroes_wrought", 4)


def spells():
    d, g, a, b = start(); deck = [22, SPARK, 22, BLADE, 22]
    d.case([], [b], hand=[EMERGENCY, 22], deck=deck); ok = use(d, 0, ACTIVATE); check("E - Emergency Call: a HERO", ok and SPARK in in_pile(g, 0, HAND), state(g))
    d.case([], [b], hand=[EMERGENCY, 22], deck=[22] * 4); check("  none in the Deck: not offered", not offered(g, 0) & ACTIVATE)
    d.case([], [b], hand=[REINFORCE, 22], deck=[BLADE, 22, WILD]); ok = use(d, 0, ACTIVATE); check("Reinforcement of the Army: Level 4 or lower", ok and WILD in in_pile(g, 0, HAND) and BLADE not in in_pile(g, 0, HAND), state(g))
    d.case([AVIAN], [b], their_spells=[-287, -288], hand=[JUSTICE, 22]); ok = hand(d, 0, ACTIVATE); g.press("a", 60); go(d, at=[(0x7F, (1, 5, 1)), (0x7F, (1, 5, 0))]); check("R - Righteous Justice: one for one HERO", ok and on_field(g, 1)[5:7] == [287, 0], (on_field(g, 1), state(g)))
    d.case([a], [b], their_spells=[-287], hand=[JUSTICE, 22]); check("  no HERO: not offered", not offered(g, 0) & ACTIVATE)
    d.case([AVIAN], [b], hand=[JUSTICE, 22]); check("  nothing to destroy: not offered", not offered(g, 0) & ACTIVATE)
    d.case([], [b], hand=[RECOVERY, 22], grave=[AVIAN, POLY]); check("Fusion Recovery: he was no material: not offered", not offered(g, 0) & ACTIVATE)
    d.case([AVIAN, BURST], [b], fusion=[FLAME], hand=[POLY, RECOVERY]); their(g); d2 = hand(d, 0, ACTIVATE)
    for _ in range(80):
        if FLAME in standing(g): break
        if message(g): g.press("a", 50)
        elif g.u8(STEP) == 126: g.run(40); g.press("right", 16); g.press("a", 60)
        elif resolving(g): to(g, 0, 0, _ % 2); g.press("a", 50)
        else: g.run(30)
    g.run(100); go(d); ok = use(d, 0, ACTIVATE); check("  after a Fusion: Polymerization and a material", ok and POLY in in_pile(g, 0, HAND) and len(in_pile(g, 0, HAND)) == 2 and len({AVIAN, BURST} & set(in_pile(g, 0, HAND))) == 1, state(g))
    g.sheet("heroes_spells", 8)


def miracle():
    d, g, a, b = start()
    d.case([BURST], [b], fusion=[FLAME, THUNDER], hand=[MIRACLE, 22], grave=[AVIAN, a]); ok = use(d, 0, ACTIVATE); go(d); check("Miracle Fusion: one of the Graveyard, one of the field, both out of play", ok and standing(g) == [FLAME] and nowhere(g, AVIAN) and nowhere(g, BURST) and a in dead(g), state(g))
    d.case([], [b], fusion=[ELECTRUM], hand=[MIRACLE, 22], grave=[AVIAN, a, BURST, CLAY, BUBBLE], deck=[22] * 5); ok = use(d, 0, ACTIVATE); go(d)
    check("  Electrum: what was removed goes back to the Deck", ok and standing(g) == [ELECTRUM] and {AVIAN, BURST, CLAY, BUBBLE} <= set(in_pile(g, 0, DECK)) and len(in_pile(g, 0, DECK)) == 9, (state(g), in_pile(g, 0, DECK)))
    d.case([], [b], fusion=[FLAME], hand=[MIRACLE, 22], grave=[AVIAN]); check("  a material is missing: not offered", not offered(g, 0) & ACTIVATE)
    g.sheet("heroes_miracle", 6)


def skyscraper():
    d, g, a, b = start(); big, big2 = cards(2, atk=2000); k = atk(big)
    d.case([SPARK], [big], hand=[SKYSCRAPER, 22]); their(g); ok = use(d, 0, ACTIVATE); g.run(60); g.shot(); check("Skyscraper lies there", ok and on_field(g, 0)[10] == SKYSCRAPER, on_field(g, 0))
    battle(d, 0, 0); go(d); check("  a HERO beats a stronger monster", SPARK in standing(g) and big in dead(g, 1) and lp(g, 1) == 8000 - (2600 - k), (lp(g, 1), state(g))); g.run(60); check("  afterwards he is as he was", look(d) == 1600, look(d))
    d.case([a], [big], hand=[SKYSCRAPER, 22]); their(g); use(d, 0, ACTIVATE); battle(d, 0, 0); go(d); check("  no HERO: nothing", a in dead(g), state(g))
    d.case([SPARK], [a], hand=[SKYSCRAPER, 22]); their(g); use(d, 0, ACTIVATE); battle(d, 0, 0); go(d); check("  against a weaker one: nothing", lp(g, 1) == 8000 - 1600 + atk(a), lp(g, 1))
    g.sheet("heroes_skyscraper", 6)


def signal():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]
    d.case([a], [big], my_spells=[-SIGNAL], hand=[22], deck=[22, BLADE, 22, 22]); check("Hero Signal: not without a battle", not turn_over(d, 0), state(g))
    for deck, h, what in (([22, BLADE, SPARK, 22], [22], "out of the Deck"), ([22, BLADE, 22, 22], [22, SPARK], "out of the hand")):
        d.case([a], [big], my_spells=[-SIGNAL], hand=h, deck=[22, SPARK, 22, 22]); g.write(zone(0, 5) + 0x91, [4]); their(g); pile(g, 0, DECK, deck); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60)
        to(g, 0, 0, 0); g.press("a", 40); g.press("right", 16); g.press("a", 40); g.run(40); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); g.until(lambda: a in dead(g), "", 60, 8)
        answers(d, stop=lambda: SPARK in standing(g), limit=30); g.run(100); check(f"  my monster fell in battle: a HERO {what}", SPARK in standing(g) and SIGNAL in dead(g) and BLADE not in standing(g), state(g))
    g.sheet("heroes_signal", 8)


def fights():
    d, g, a, b = start(); wall = cards(1, atk=1500)[0]
    for f, me, you in ((FLAME, 8000, 8000 - 2100), (SHINING, 8000, 8000 - 2500), (STEAM, 8000 + atk(wall), 8000 - 1800 + atk(wall))):
        d.case([f], [wall], hand=[22]); their(g); battle(d, 0, 0); go(d); check(f"{name_of(f)} destroys a monster", wall in dead(g, 1) and (lp(g, 0), lp(g, 1)) == (me, you), (lp(g, 0), lp(g, 1)))
    d.case([SHINING], [b], grave=[AVIAN, BURST, a, FLAME]); check("Shining Flare Wingman: 300 for each HERO in the Graveyard", look(d) == 3400, look(d))
    d.case([BLADE], [], hand=[22]); lay(g, 1, 0, a); g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1]); their(g); battle(d, 0, 0); go(d); check("Bladedge: damage through Defense Position", lp(g, 1) < 8000 and a in dead(g, 1), lp(g, 1))
    d.case([ELECTRUM], [b], hand=[22]); their(g); battle(d, 0, 0); go(d); light = stat(b) >> 29 not in (2, 7); check("Electrum: 300 more", lp(g, 1) == 8000 - 2900 - 300 * light + atk(b), (lp(g, 1), atk(b), stat(b) >> 29))
    d.case([WILDEDGE], [a, b], hand=[22]); their(g); battle(d, 0, 0); go(d); ok = in_battle(d, 0); battle(d, 0, 1); go(d); check("Wildedge: one after the other", ok and not standing(g, 1), state(g)); check("  and then no more", not in_battle(d, 0), lp(g, 1))
    d.case([WILDEDGE], [], hand=[22]); their(g); battle(d, 0, None); go(d); check("  directly only once", lp(g, 1) == 5400 and not in_battle(d, 0), lp(g, 1))
    g.sheet("heroes_fights", 8)


def acts():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]
    d.case([THUNDER], [big, BLUE], hand=[22, 23]); ok = act(d, 0); go(d, lists=(0x7E, 0x6E), at=[(0x7F, (1, 0, 0))]); check("Thunder Giant: a card for a weaker monster", ok and standing(g, 1) == [BLUE] and len(in_pile(g, 0, HAND)) == 1, state(g)); check("  once a turn", not act(d, 0)); check("  and he may attack", in_battle(d, 0))
    d.case([THUNDER], [BLUE], hand=[22]); check("  none is weaker: not offered", not act(d, 0))
    d.case([WILD_WING], [b], their_spells=[-287, -288], hand=[22, 23]); ok = act(d, 0); go(d, at=[(0x7F, (1, 5, 0))]); ok &= act(d, 0); go(d, at=[(0x7F, (1, 5, 1))]); check("Wild Wingman: a card for a Spell or Trap, again and again", ok and not any(on_field(g, 1)[5:]) and in_pile(g, 0, HAND) == [], (on_field(g, 1), state(g)))
    d.case([RAMPART], [b], hand=[22]); check("Rampart Blaster in Attack Position: not offered", not act(d, 0)); d.case([RAMPART], [b], hand=[22]); g.write(zone(0, 0) + 6, [g.u8(zone(0, 0) + 6) | 1]); ok = act(d, 0); go(d); check("  in Defense Position: 1000", ok and lp(g, 1) == 7000 and not act(d, 0), lp(g, 1))
    d.case([TEMPEST, AVIAN], [BLUE], my_spells=[-287], hand=[22]); their(g); ok = act(d, 0); go(d, at=[(0x7F, (0, 5, 0)), (0x5D, (0, 0, 1))]); check("Tempest: gives a card", ok and 287 in dead(g) and AVIAN in standing(g), state(g)); battle(d, 1, 0); go(d); check("  the chosen one does not fall", AVIAN in standing(g) and lp(g, 0) == 6000, (state(g), lp(g, 0)))
    d.case([TEMPEST, AVIAN], [BLUE], my_spells=[-287], hand=[22]); their(g); battle(d, 1, 0); go(d); check("  without it he falls", AVIAN in dead(g), state(g))
    g.sheet("heroes_acts", 8)


def shaman():
    d, g, a, b = start(); big = cards(1, atk=2000)[0]
    d.case([WILD, SHADE], [BLUE], fusion=[SHAMAN], hand=[22]); their(g, gr=[a]); d.summon((0, 1)); g.press("a", 60); go(d, at=[(0x7F, (1, 0, 0))], lists=(0x7E, 0x5D)); check("Necroid Shaman: a monster for another of their Graveyard", standing(g) == [SHAMAN] and len(standing(g, 1)) == 1 and BLUE in dead(g, 1) + standing(g, 1), (state(g), in_pile(g, 1, GRAVE)))
    g.sheet("heroes_shaman", 6)


def computer(part):
    """What it does with them in one turn."""
    d, g, a, b = start(); big = cards(1, atk=2000)[0]
    def turn(name, ok, mine=(), theirs=(), h=(), gr=(), deck=(22,) * 9, fusion=(), spells=(), own=(), lies=False):
        d.case(mine, theirs, my_spells=spells, their_spells=own, hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, GRAVE, list(gr)); pile(g, 1, DECK, list(deck)); pile(g, 1, FUSION, list(fusion)); pile(g, 0, DECK, [22] * 9)
        for z in range(5): g.write(zone(1, 5 + z) + 0x91, [4])
        if lies: g.write(zone(1, 0) + 6, [g.u8(zone(1, 0) + 6) | 1])
        g.run(4); f = computer_turn(d); r = dict(field=on_field(g, 1), mine=on_field(g, 0), hand=in_pile(g, 1, HAND), grave=in_pile(g, 1, GRAVE), lp=(lp(g, 0), lp(g, 1)), seen=f); check(name, ok(r), r)
    if part == 0:
        turn("Polymerization: Flame Wingman", lambda r: FLAME in r["field"], h=[POLY, AVIAN, BURST], fusion=[FLAME, THUNDER])
        turn("Polymerization: Electrum, of four", lambda r: ELECTRUM in r["field"], theirs=[BUBBLE], h=[POLY, AVIAN, BURST, CLAY], fusion=[ELECTRUM])
        turn("Convergence Summon: Thunder Giant", lambda r: THUNDER in r["field"], theirs=[SPARK, CLAY], h=[22], fusion=[THUNDER])
        turn("Miracle Fusion", lambda r: TEMPEST in r["field"], h=[MIRACLE, 22], gr=[AVIAN, SPARK, BUBBLE], fusion=[TEMPEST])
    if part == 1:
        turn("E - Emergency Call for the missing one, then the Fusion", lambda r: FLAME in r["field"], h=[POLY, AVIAN, EMERGENCY], deck=[22, SPARK, BURST, BLADE, 22, 22], fusion=[FLAME])
        turn("Stratos looks for a HERO", lambda r: STRATOS in r["field"] and any(c in r["hand"] for c in (SPARK, BLADE)), h=[STRATOS, 22], deck=[22, SPARK, 22, 22, 22])
        turn("Bubbleman alone in the hand", lambda r: BUBBLE in r["field"], h=[], deck=[22, 22, 22, 22, 22, BUBBLE][::-1])
        turn("Bladedge without a Tribute", lambda r: BLADE in r["field"], h=[BLADE, 287], gr=[SHADE])
    if part == 2:
        turn("Hero Signal when its monster fell", lambda r: SIGNAL in r["grave"], mine=[a], theirs=[AVIAN], own=[-SIGNAL], h=[22], deck=[22, SPARK, 22, 22, 22]) if False else None
        turn("R - Righteous Justice", lambda r: not r["mine"][5], mine=[a], theirs=[SPARK, AVIAN], h=[JUSTICE, 22], spells=[-287])
        turn("Skyscraper, and the attack of a new HERO on a stronger monster", lambda r: big in in_pile(g, 0, GRAVE) and r["field"][10] == SKYSCRAPER, mine=[big], theirs=[], h=[SKYSCRAPER, STRATOS], deck=(22,) * 9)
        turn("Thunder Giant clears the way", lambda r: big in in_pile(g, 0, GRAVE), mine=[big], theirs=[THUNDER], h=[22, 23, 22])
        turn("Wildedge attacks both", lambda r: not any(r["mine"][:5]), mine=[a, b], theirs=[WILDEDGE], h=[22])
    if part == 3:
        turn("Rampart Blaster's fire", lambda r: r["lp"][0] < 8000, mine=[BLUE], theirs=[RAMPART], h=[22], lies=True)
        d.case([big], [AVIAN], their_spells=[-SIGNAL], hand=[22]); their(g, deck=[22, SPARK, 22, 22]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, 0); go(d); g.run(200); check("Hero Signal in my own turn", SPARK in standing(g, 1) and SIGNAL in dead(g, 1), (on_field(g, 1), in_pile(g, 1, GRAVE)))
        turn("Fusion Recovery is not played without a Fusion", lambda r: RECOVERY in r["hand"] + r["field"], h=[RECOVERY, 22], gr=[POLY, AVIAN])
        turn("Wild Wingman breaks a Set card", lambda r: not r["mine"][5], mine=[BLUE], theirs=[WILD_WING], h=[22, 23, 22], spells=[-287])
    g.sheet(f"heroes_computer{part}", 7)


PARTS = dict(shown=shown, bubble=bubble, wild=wild, woodsman=woodsman, stratos=stratos, shade=shade, winged=winged, wrought=wrought, spells=spells, miracle=miracle, skyscraper=skyscraper, signal=signal, fights=fights, acts=acts, shaman=shaman,
             **{f"poly{i}": lambda i=i: poly(i) for i in range(2)}, **{f"converge{i}": lambda i=i: converge(i) for i in range(2)}, **{f"computer{i}": lambda i=i: computer(i) for i in range(4)})
if __name__ == "__main__":
    T.main(__doc__, PARTS)
