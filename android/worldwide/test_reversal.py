#!/usr/bin/env python3
"""Temporal Reversal in the running game (mGBA), against the player and against the computer.

usage: test_reversal.py <finished .gba> <saved game> [tests ...] [--pictures folder]
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import field_action, play, hand, ACTIVATE, SET

REVERSAL = 1159
def ready(g, p, z): g.write(zone(p, 5 + z) + 0x91, [4])             # Set in an earlier turn
def types(name): return next(n for n in range(1, 1087) if T.ROM[0xC00000 + 4 * n:0xC00004 + 4 * n] and struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0] >> 20 & 31 == name and struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0] >> 18 & 3 == 0)
TYPE = {n: i + 1 for i, n in enumerate("Dragon Spellcaster Zombie Warrior Beast-Warrior Beast Winged-Beast Fiend Fairy Insect Dinosaur Reptile Fish Sea-Serpent Machine Thunder Aqua Pyro Rock Plant".split())}


def computer(part):
    """The player activates a card; the computer has Temporal Reversal Set."""
    d = Duel(later=True); g = d.g; low, high = cards(1, most=1000, level=4)[0], cards(1, least=5, most=2400)[0]; pot = named("Pot of Greed")[0]
    # card, the computer's monsters, its other Spells and Traps, the player's monsters, targets, is it answered?
    cases = [("Raigeki", [low], [], [], (), 1), ("Dark Hole", [low], [], [high], (), 1), ("Fissure", [low], [], [], (), 1), ("Heavy Storm", [], [], [], (), 1), ("Harpie's Feather Duster", [], [], [], (), 1),
             ("Mystical Space Typhoon", [], [], [], [(1, 5, 0)], 1), ("Offerings to the Doomed", [low], [], [], [(1, 0, 0)], 1), ("Nobleman of Crossout", [-low], [], [], [(1, 0, 0)], 1),
             ("Tribute to The Doomed", [low], [], [], [(1, 0, 0)], 1),
             ("Dark Hole", [], [], [high], (), 0), ("Offerings to the Doomed", [low], [], [high], [(0, 0, 0)], 0), ("Nobleman of Crossout", [low], [], [-high], [(0, 0, 0)], 0), ("Pot of Greed", [low], [], [], (), 0),
             ("Tremendous Fire", [low], [], [], (), 0)]
    for name, his, more, mine, targets, answered in cases[(part - 1) * 5:part * 5]:
        c = named(name)[0]; d.case(mine, his, [-c], [-REVERSAL] + more, deck=[22] * 9, hand=[23, 24]); ready(g, 1, 0); before = on_field(g, 1)[:5], on_field(g, 0)[:5]
        g.write(zone(0, 5) + 0x91, [4]); to(g, 0, 5, 0); g.press("a", 40); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; ok = bool(m & ACTIVATE)
        for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
        g.press("a", 60)
        for k in range(14):                                         # the cost, the cursor on its target
            if c in in_pile(g, 0, GRAVE) or not targets: break
            if message(g): g.press("a", 30); continue
            to(g, *targets[0]); g.press("a", 40); d.resolve(targets)
        d.resolve(targets); g.until(lambda: c in in_pile(g, 0, GRAVE), "", 80, 10); g.run(120); d.resolve(); g.shot(); now = on_field(g, 1)[:5], on_field(g, 0)[:5]; used = REVERSAL in in_pile(g, 1, GRAVE) and c in in_pile(g, 0, GRAVE)
        if answered: check(f"{name}: the computer reverses it, nothing else is lost", ok and used and now == before and quiet(g), (ok, before, now, in_pile(g, 0, GRAVE), in_pile(g, 1, GRAVE)))
        else: check(f"{name} on nothing of the computer's{' own' if targets else ''}: not answered", ok and c in in_pile(g, 0, GRAVE) and on_field(g, 1)[5] == REVERSAL and quiet(g), (ok, before, now, in_pile(g, 0, GRAVE), on_field(g, 1)[5]))
    g.sheet(f"reversal_computer_{part}", 6)


def turn(d, zone_=0, answer=True, limit=1100):
    """The computer's turn; the player answers with the Set card as soon as the game lets them. -> how often it was offered"""
    g = d.g; offered = 0; seen = 0; g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60)
    for i in range(limit):
        p = phase(g)
        if p[0] == 1: seen = 1
        elif seen: break
        if p[0] == 1 and g.u8(CHAIN) & 1 and not message(g) and number_there(g, zone_) == REVERSAL and offered < (3 if answer else 1):
            to(g, 0, 5, zone_); g.press("a", 24); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF
            if g.u8(MENU) & 3 and m & ACTIVATE:
                offered += 1; g.shot()
                if answer:
                    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
                    g.press("a", 40); continue
            g.press("b", 30); continue
        if message(g): g.press("b" if offered and not answer else "a", 12)
        elif offered and not answer and g.u8(CHAIN) & 1: g.press("b", 20)
        else: g.run(12)
    return offered
def number_there(g, z): return g.u32(zone(0, 5 + z)) & 0x7FF


def player(part):
    """The computer plays a card in its own turn; the player has Temporal Reversal Set."""
    d = Duel(later=True); g = d.g; low, high = cards(1, most=1000, level=4)[0], cards(1, least=5, most=2400)[0]; wall = cards(1, atk=2900)[0]
    cases = [("Raigeki", [high], 1), ("Dark Hole", [wall], 1), ("Fissure", [high], 1), ("Heavy Storm", [], 1), ("Pot of Greed", [high], 0), ("Graceful Charity", [high], 0)]
    for name, mine, wanted in cases[(part - 1) * 2:part * 2]:
        c = named(name)[0]; d.case(mine, [], [-REVERSAL] + ([-named("Pot of Greed")[0]] * 3 if name == "Heavy Storm" else []), deck=[22] * 9, hand=[]); ready(g, 0, 0); pile(g, 1, HAND, [c]); pile(g, 1, DECK, [22] * 20)
        if name[0] == "H": lay(g, 1, 0, high)                       # something to attack with, or the computer sees no use in it
        g.run(5); turn(d)
        used, played = REVERSAL in in_pile(g, 0, GRAVE), c in in_pile(g, 1, GRAVE)
        if wanted: check(f"the computer's {name}: reversed by the player", played and used and on_field(g, 0)[:len(mine)] == mine and (points(g, 0) == 8000 or name[0] == "H" and all(on_field(g, 0)[6:9])), (played, used, on_field(g, 0)[:7], points(g, 0)))
        else: check(f"the computer's {name}: the card cannot answer it", played and not used and on_field(g, 0)[5] == REVERSAL, (played, used, on_field(g, 0)[:7], in_pile(g, 1, HAND)))
    g.sheet(f"reversal_player_{part}", 6)


def refused():
    """Not by itself, not in the turn it was Set, not under Jinzo; and it does not answer one's own card."""
    d = Duel(later=True); g = d.g; low, high = cards(1, most=1000, level=4)[0], cards(1, least=5, most=2400)[0]; raigeki, jinzo = named("Raigeki", "Jinzo")
    d.case([high], [low], [-REVERSAL]); check("cannot be activated by itself", not field_action(d, 0) and on_field(g, 0)[5] == REVERSAL)
    d.case([], [], hand=[REVERSAL]); check("cannot be activated from the hand", not play(d, 0, ACTIVATE)); check("  but Set", play(d, 0, SET) and REVERSAL in on_field(g, 0)[5:10])
    d.case([jinzo], [low], [-raigeki], [-REVERSAL]); ready(g, 1, 0); field_action(d, 0); g.until(lambda: raigeki in in_pile(g, 0, GRAVE), "", 80, 10); g.run(120); check("the computer's stays Set under Jinzo", not any(on_field(g, 1)[:5]) and on_field(g, 1)[5] == REVERSAL, on_field(g, 1)[:6])
    d.case([], [low], [-raigeki], [-REVERSAL]); g.write(zone(1, 5) + 0x91, [0]); field_action(d, 0); g.until(lambda: raigeki in in_pile(g, 0, GRAVE), "", 80, 10); g.run(120); check("nor in the turn it was Set", not any(on_field(g, 1)[:5]) and on_field(g, 1)[5] == REVERSAL, on_field(g, 1)[:6])
    d.case([high], [jinzo], [-REVERSAL]); ready(g, 0, 0); pile(g, 1, HAND, [raigeki]); pile(g, 1, DECK, [22] * 20); g.run(5); turn(d)
    check("the player's cannot be used under Jinzo", on_field(g, 0)[5] == REVERSAL and on_field(g, 0)[0] == 0, on_field(g, 0)[:6])
    d.case([high], [], [-REVERSAL]); ready(g, 0, 0); pile(g, 1, HAND, [raigeki]); pile(g, 1, DECK, [22] * 20); g.run(5); n = turn(d, answer=False)
    check("offered, and left alone: Raigeki works", n and on_field(g, 0)[0] == 0 and on_field(g, 0)[5] == REVERSAL, (n, on_field(g, 0)[:6]))
    g.sheet("reversal_refused", 6)


def traps():
    """Trap Cards as an answer: Mirror Force, Trap Hole, and Temporal Reversal against Temporal Reversal."""
    d = Duel(later=True); g = d.g; low, high = cards(1, most=1000, level=4)[0], cards(1, least=5, most=2400)[0]; mirror, hole, raigeki, strong = *named("Mirror Force", "Trap Hole", "Raigeki"), cards(1, atk=1900, level=4)[0]
    for him, me, what in ((-mirror, 0, "Mirror Force"), (-hole, 1, "Trap Hole")):
        d.case([] if me else [strong], [low], [-REVERSAL], [him], hand=[strong] if me else [], deck=[22] * 9); ready(g, 0, 0); ready(g, 1, 0)
        if me: play_until(d, 0x20)
        else: g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60); to(g, 0, 0, 0); g.press("a", 60); g.press("right", 16); g.press("a", 60); g.shot(); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60); g.shot()
        for i in range(90):
            if g.u8(CHAIN) & 1 and number_there(g, 0) == REVERSAL and not message(g):
                to(g, 0, 5, 0); g.press("a", 24); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF
                if g.u8(MENU) & 3 and m & ACTIVATE:
                    g.shot()
                    for _ in range(bin(m & ACTIVATE - 1).count("1")): g.press("right", 16)
                    g.press("a", 40); break
                g.press("b", 20)
            elif message(g): g.press("b" if offered and not answer else "a", 12)
            else: g.run(12)
        g.until(lambda: -him in in_pile(g, 1, GRAVE), "", 80, 10); g.run(200); d.resolve(); g.shot()
        check(f"the computer's {what}: reversed by the player", REVERSAL in in_pile(g, 0, GRAVE) and -him in in_pile(g, 1, GRAVE) and strong in on_field(g, 0)[:5], (in_pile(g, 0, GRAVE), in_pile(g, 1, GRAVE), on_field(g, 0)[:6]))
    g.sheet("reversal_traps", 6)
def play_until(d, bit): hand(d, 0, bit); d.g.press("a", 60)


PARTS = dict(computer_1=lambda: computer(1), computer_2=lambda: computer(2), computer_3=lambda: computer(3), player_1=lambda: player(1), player_2=lambda: player(2), player_3=lambda: player(3), refused=refused, traps=traps)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
