#!/usr/bin/env python3
"""A summon out of the menu whose cost comes first, while the player could answer something: Rush Recklessly in the hand or Set. (In 0.13 to 0.25 the game asked for an answer to
the Tribute, and the monster never came: reported by a player.)
usage: test_answers.py <finished .gba> <saved game> [parts] [--pictures folder]        parts: see PARTS at the end"""
import struct
import test_wwe as T
from test_wwe import check
from test_converge import *
from test_others import hand, SUMMON
from test_gods import named, small, computer_turn
from test_gods import god_summon
from test_joey import state, settle
from test_masters import numbers
T.NET = True
RUSH = 623; SPECIAL = 0x800


def asking(g): return g.u8(0x02017740 + 0x490)                        # the game's question whether to answer: 2 asked, 10 which card
def finish(d, wanted, yes, spend=()):
    """Answers every question the same way, until the monster is there and nothing more is asked. -> how often an answer was offered before it was there"""
    g, early = d.g, 0
    for _ in range(260):
        there = wanted in on_field(g, 0)[:5]
        if quiet(g) and not asking(g) in (1, 2, 10):                # an effect may be about to begin, or its chain is being shown
            if there and not any(g.run(90) or not quiet(g) for _ in range(9)): break
        if message(g):
            text = g.u8(STEP)
            if not there and not text and g.u8(0x02017740 + 0x490) == 2: early += 1
            if not yes: g.press("right", 10)
            g.press("a", 30)
        elif resolving(g) and g.u8(STEP) == 0x7E: g.press("right", 14); g.press("a", 30)
        elif resolving(g) and g.u8(STEP) in (0x7F, 0x7C): to(g, 0, 0, next(z for z in range(5) if on_field(g, 0)[z])); g.press("a", 30)
        elif asking(g) == 11 and RUSH in on_field(g, 0)[5:10] and there: g.run(60); to(g, 0, 0, on_field(g, 0).index(wanted)) if not message(g) else 0; g.press("a", 40)      # which monster?
        elif asking(g) == 10 and not yes: g.press("b", 30)
        elif asking(g) == 10:                                       # which card? the one that can answer; its menu: view, activate
            to(g, 0, 11, in_pile(g, 0, HAND).index(RUSH)) if RUSH in in_pile(g, 0, HAND) else to(g, 0, 5, 0)
            g.press("a", 40); g.press("right", 16); g.press("a", 60)
        else: g.run(12)
    g.shot(); return early


def tried(d, what, wanted, begin, **case):
    """begin: from the menu to the paid cost"""
    for where in ("in the hand", "Set"):
        for yes in (False, True):
            h = list(case.get("hand", ())); c = {**case, "hand": h + [RUSH] if where == "in the hand" else h + [22]}
            if where == "Set": c["my_spells"] = [-RUSH]
            d.case(**c); g = d.g
            ok = begin(); early = finish(d, wanted, yes); check(f"{what}, Rush Recklessly {where}, {'used' if yes else 'not used'}: it comes", ok is not False and wanted in on_field(g, 0)[:5] and wanted not in in_pile(g, 0, HAND) + in_pile(g, 0, FUSION), state(g))
            check("  nothing is asked before it is there", not early, early)
            if where == "in the hand": check(f"  and Rush Recklessly was {'used' if yes else 'kept'}", (RUSH in in_pile(g, 0, GRAVE)) == yes, state(g))
def start(): d = Duel(later=True); return (d, d.g, *small(3))


def convergence():
    d, g, a, b, c = start(); two = cards(2, attribute=EARTH, least=3, level=4); ours = next(n for n in range(FIRST, FIRST + 26) if attribute(n) == EARTH); sangan, witch = named("Sangan", "Witch of the Black Forest")
    def go(): ok = d.summon(); g.press("a", 60); return ok
    tried(d, "Convergence Summon", ours, go, mine=[*two, a], theirs=[a], fusion=[ours])
    tried(d, "Convergence Summon with a full field", ours, go, mine=[*two, a, a, a], theirs=[a], fusion=[ours])
    dark = next(n for n in range(FIRST, FIRST + 26) if attribute(n) == DARK)
    tried(d, "Convergence Summon with Sangan and the Witch as Tributes", dark, go, mine=[sangan, witch], theirs=[a], fusion=[dark], deck=[a, b, c, a, b, c])
    g.sheet("answers_convergence", 4)
def collection():
    d, g, a, b, c = start(); n = next(n for n in range(FIRST, 1150) if "Radiant Aegis" in T.name_of(n)) if hasattr(T, "name_of") else FIRST + 27; two = cards(2, attribute=attribute(n), least=3, level=4)
    def go(): ok = d.summon(); g.press("a", 60); return ok
    tried(d, name_of(n), n, go, mine=[*two], theirs=[a], fusion=[n]); g.sheet("answers_collection", 4)
def god(i):
    d, g, a, b, c = start(); n = numbers([("Slifer the Sky Dragon", "Obelisk the Tormentor", "The Winged Dragon of Ra")[i]])[0]
    def go(): return god_summon(d)
    tried(d, name_of(n), n, go, mine=[a, b, c], theirs=[a], hand=[n]); g.sheet(f"answers_god{i}", 4)
def cyber():
    d, g, a, b, c = start(); n = numbers(["Cyber Dragon"])[0]
    tried(d, "Cyber Dragon", n, lambda: hand(d, 0, SPECIAL), mine=[], theirs=[a], hand=[n]); g.sheet("answers_cyber", 4)
def dragons():
    d, g, a, b, c = start(); dark, metal, luster, red = numbers(["Red-Eyes Darkness Dragon", "Red-Eyes Darkness Metal Dragon", "Luster Dragon", "Red-Eyes B. Dragon"])
    tried(d, "Red-Eyes Darkness Dragon", dark, lambda: hand(d, 0, SPECIAL), mine=[red], theirs=[a], hand=[dark])
    def go(): ok = hand(d, 0, SPECIAL); g.press("a", 60); to(g, 0, 0, 0); g.press("a", 60); return ok
    tried(d, "Darkness Metal Dragon", metal, go, mine=[luster], theirs=[a], hand=[metal]); g.sheet("answers_dragons", 4)
def others():
    from test_nameless import pick
    d, g, a, b, c = start(); envoy, blue, horse = numbers(["Black Luster Soldier - Envoy of the Beginning", "Blue-Eyes White Dragon", "Kaiser Sea Horse"]); light, dark = (next(n for n in range(1, 1087) if type_(n) < 21 and attribute(n) == k and kind(n) == 0) for k in (LIGHT, DARK))
    def go(): ok = hand(d, 0, SPECIAL); pick(d, 0); pick(d, 0); return ok
    tried(d, "Envoy of the Beginning", envoy, go, mine=[a], theirs=[a], hand=[envoy], grave=[light, dark])
    def go2(): ok = hand(d, 0, SUMMON); g.run(60); g.press("a", 60); return ok
    tried(d, "Blue-Eyes for Kaiser Sea Horse", blue, go2, mine=[horse], theirs=[a], hand=[blue]); g.sheet("answers_others", 4)

def after():
    """What waited is made up for: Sangan and the Witch find their monsters, Rush Recklessly works. And the computer's own Convergence Summon, when the player could answer it."""
    d, g, a, b, c = start(); sangan, witch = numbers(["Sangan", "Witch of the Black Forest"]); dark = next(n for n in range(FIRST, FIRST + 26) if attribute(n) == DARK); low = next(n for n in cards(9, most=1000) if dfn(n) <= 1500)
    for where in ("in the hand", "nowhere"):
        d.case(mine=[sangan, witch], theirs=[a], fusion=[dark], deck=[low] * 9, hand=[RUSH if where == "in the hand" else 22]); d.summon(); g.press("a", 60); finish(d, dark, False)
        check(f"Rush Recklessly {where}: Sangan and the Witch have each found a monster", in_pile(g, 0, HAND).count(low) == 2 and dark in on_field(g, 0)[:5], state(g))
    two = cards(2, attribute=EARTH, least=3, level=4); ours = next(n for n in range(FIRST, FIRST + 26) if attribute(n) == EARTH)
    for where in ("in the hand", "Set"):
        d.case(mine=[], theirs=two, my_spells=[-RUSH] if where == "Set" else [], hand=[RUSH] if where == "in the hand" else [22]); pile(g, 1, FUSION, [ours]); pile(g, 1, HAND, [22]); pile(g, 0, DECK, [22] * 9); pile(g, 1, DECK, [22] * 9); g.run(4)
        g.press("b", 60); g.press("a", 60); early = 0
        for _ in range(400):                                        # B: nothing is answered
            if phase(g)[0] == 0 and ours in on_field(g, 1): break
            if message(g):
                early += phase(g)[0] == 1 and phase(g)[1] == 2 and ours not in on_field(g, 1)
                g.press("right", 10); g.press("a", 20)
            else: g.run(12)
        check("  nothing is asked between its Tributes and the monster", not early, early); check(f"the computer's Convergence Summon, Rush Recklessly {where}: it comes", ours in on_field(g, 1)[:5] and ours not in in_pile(g, 1, FUSION), (on_field(g, 1), in_pile(g, 1, FUSION), in_pile(g, 1, GRAVE)))
    g.sheet("answers_after", 4)


PARTS = dict(after=after, convergence=convergence, collection=collection, god0=lambda: god(0), god1=lambda: god(1), god2=lambda: god(2), cyber=cyber, dragons=dragons, others=others)
if __name__ == "__main__": T.main(__doc__, PARTS)
