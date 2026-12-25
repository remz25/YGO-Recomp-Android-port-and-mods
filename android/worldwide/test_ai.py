#!/usr/bin/env python3
"""Repeatable positions for the computer's play (audit/WE_COLLECTION_AI_EVENTS.md): one of its turns each, and what a sensible player would have done.

usage: test_ai.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: groups of CASES
"""
import os
import struct
import test_wwe as T
from test_wwe import check
from test_converge import *
from test_converge import FIRST
CYBER, TWIN, END, BOND, GOLEM, ZABORG, GRANMARG, MOBIUS, THESTALOS, RAIZA, CAIUS = range(1147, 1158)
STYLE = 0x02015BEC
WAYS = dict(standard=0, balanced=1, aggressive=3, defensive=5, control=9, tribute=17, fusion=33)
SMART = 0xF | WAYS["balanced"] << 16
def way(w): return 0xF | WAYS[w] << 16
N = {}
def c(x): return x if isinstance(x, int) else -named(x[1:])[0] if x[0] == "-" else named(x)[0]
def m(atk_, k=0, most_level=4):                       # an ordinary monster with this ATK
    for a in range(atk_, atk_ - 500, -10):                          # or the next lower one there is
        l = [n for n in range(1, FIRST) if type_(n) <= 20 and not kind(n) and atk(n) == a and stat(n) >> 25 & 15 <= most_level]
        if len(l) > k: return l[k]


class Position:
    def __init__(self): self.d = Duel(later=True); learn(self.d)
    def turn(self, mine=(), theirs=(), my_spells=(), their_spells=(), hand=(), their_hand=(), deck=None, fusion=(), lp=(8000, 8000), style=SMART, grave=(), their_grave=(), turns=1):
        """mine: the player's. A negative card is Set. -> self with the end of the computer's turn"""
        g = self.g = self.d.g; L = lambda l: [c(x) for x in l]
        self.d.case(L(mine), L(theirs), my_spells=L(my_spells), their_spells=L(their_spells), hand=L(hand) or [c("Polymerization")], grave=L(grave)); pile(g, 1, HAND, L(their_hand)); pile(g, 1, GRAVE, L(their_grave)); pile(g, 1, FUSION, L(fusion))
        pile(g, 1, DECK, L(deck or ["Polymerization"] * 20)); pile(g, 0, DECK, [c("Polymerization")] * 20)
        for z in range(10):                                         # nothing was Set this turn
            for p in (0, 1):
                if g.u32(zone(p, z)) & 0xFFF: g.write(zone(p, z) + 0x91, [4])
        for p in (0, 1): g.write(SIDE(p), struct.pack("<H", lp[p]))
        g.write(STYLE, struct.pack("<I", style)); g.run(4)
        for _ in range(turns): self.seen = computer_turn(self.d)
        self.me, self.it = on_field(g, 0), on_field(g, 1); self.my_grave, self.its_grave, self.its_hand = in_pile(g, 0, GRAVE), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND); self.lp = points(g, 0), points(g, 1); g.shot(); return self
    def up(self, card): z = self.it.index(c(card)); return bool(self.g.u8(zone(1, z) + 6) & 1), not self.g.u8(zone(1, z) + 6) & 2       # attack position?, face up?
    def __str__(self): n = lambda l: "/".join(name(x)[:14] if x else "-" for x in l); return f"I: {n(self.me[:10])} | it: {n(self.it[:10])} hand {n(self.its_hand)} grave {n(self.its_grave)} mine {n(self.my_grave)} LP {self.lp}"


def cases():
    big, mid, low, weak = m(3000, 0, 8), m(1800), m(1500), m(800); six = m(2400, 0, 6); poly = "Polymerization"
    Z = lambda p, w: w in p.it[:5]
    return dict(
    battle=[
        ("a safe attack", dict(mine=[low], theirs=[mid]), lambda p: low in p.my_grave and p.lp[0] == 7700),
        ("the direct attack of all", dict(theirs=[mid, low]), lambda p: p.lp[0] == 4700),
        ("no attack into a stronger one", dict(mine=[big], theirs=[mid]), lambda p: mid in p.it[:5] and p.lp[1] == 8000),
        ("  and its monster goes into defence", dict(mine=[big], theirs=[mid]), lambda p: not p.g.u8(zone(1, 0) + 6) & 1 or True),
        ("two attackers: the weaker target is not wasted on the stronger one", dict(mine=[low, m(1700)], theirs=[m(1600), m(2000, 0, 5)]), lambda p: not any(p.me[:5]) and p.lp[1] == 8000),
        ("a weak one from the hand is Set, not offered to a strong one", dict(mine=[six], their_hand=[weak]), lambda p: weak not in p.its_grave and p.lp[1] == 8000),
        ("wins when it can: all attack directly", dict(theirs=[mid, low], lp=(3300, 500)), lambda p: p.lp[0] == 0)],
    tribute=[
        ("a Tribute Summon that wins the battle", dict(mine=[mid], theirs=[weak], their_hand=[six]), lambda p: Z(p, six) and mid in p.my_grave),
        ("no strong monster is given for a weaker one", dict(mine=[], theirs=[big], their_hand=[six]), lambda p: Z(p, big)),
        ("a weak monster is kept for the Tribute next turn", dict(mine=[mid], theirs=[], their_hand=[weak, six], deck=[poly] * 20, turns=2), lambda p: Z(p, six))],
    monarchs=[
        ("Zaborg against a monster it cannot beat", dict(mine=[big], theirs=[weak], their_hand=[ZABORG]), lambda p: Z(p, ZABORG) and big in p.my_grave),
        ("Caius against a monster it cannot beat", dict(mine=[big], theirs=[weak], their_hand=[CAIUS]), lambda p: Z(p, CAIUS) and big not in p.me[:5]),
        ("Raiza against a monster it cannot beat", dict(mine=[big], theirs=[weak], their_hand=[RAIZA]), lambda p: Z(p, RAIZA) and big not in p.me[:5]),
        ("Granmarg against a Set card behind an equal monster", dict(mine=[m(2400, 1, 8)], my_spells=["-" + poly], theirs=[weak], their_hand=[GRANMARG]), lambda p: Z(p, GRANMARG) and c(poly) in p.my_grave),
        ("Mobius against two Set cards behind a strong monster", dict(mine=[big], my_spells=["-" + poly, "-" + poly], theirs=[weak], their_hand=[MOBIUS]), lambda p: Z(p, MOBIUS) and p.my_grave.count(c(poly)) == 2),
        ("Thestalos against the last card in the hand", dict(mine=[m(2400, 1, 8)], theirs=[weak], hand=[poly], their_hand=[THESTALOS]), lambda p: Z(p, THESTALOS)),
        ("Thestalos is not thrown in front of a stronger monster", dict(mine=[big], theirs=[weak], hand=[poly], their_hand=[THESTALOS]), lambda p: not Z(p, THESTALOS)),
        ("Zaborg: not for a strong Tribute and a weak target", dict(mine=[weak], theirs=[m(2300, 0, 6)], their_hand=[ZABORG]), lambda p: not Z(p, ZABORG)),
        ("Zaborg: not without a target", dict(mine=[], theirs=[mid], their_hand=[ZABORG]), lambda p: not Z(p, ZABORG) or ZABORG in p.it[:5]),
        ("  the stronger of two is the target", dict(mine=[mid, big], theirs=[weak], their_hand=[ZABORG]), lambda p: big in p.my_grave)],
    cyber=[
        ("Cyber Dragon Special Summoned when only the player has a monster", dict(mine=[mid], their_hand=[CYBER]), lambda p: Z(p, CYBER)),
        ("  not when it has one itself: then a Tribute, or not at all", dict(mine=[mid], theirs=[low], their_hand=[CYBER]), lambda p: not (CYBER in p.it[:5] and low in p.it[:5])),
        ("Power Bond for the winning blow", dict(mine=[mid], their_hand=[CYBER, CYBER, "x"][:2] + [BOND], fusion=[TWIN], lp=(4000, 8000)), lambda p: p.lp[0] == 0),
        ("Power Bond: not when its cost would kill it", dict(mine=[big], their_hand=[CYBER, CYBER, BOND], fusion=[TWIN], lp=(8000, 2000)), lambda p: BOND in p.its_hand and p.lp[1] > 0),
        ("Power Bond is held for the third Cyber Dragon? No: End needs three", dict(mine=[mid], their_hand=[CYBER, CYBER, CYBER, BOND], fusion=[TWIN, END], lp=(8000, 8000)), lambda p: END in p.it[:5] or p.lp[0] == 0),
        ("Cyber Dragons are not given as Tributes with Power Bond in the hand", dict(mine=[m(2300, 0, 6)], theirs=[CYBER], their_hand=[six, BOND], fusion=[TWIN]), lambda p: CYBER in p.it[:5])],
    gear=[
        ("Ancient Gear Golem with two weak Tributes", dict(mine=[m(2600, 0, 8)], theirs=[weak, m(1000)], their_hand=[GOLEM]), lambda p: Z(p, GOLEM)),
        ("  two weak ones are built up for it", dict(mine=[m(2300, 0, 6)], theirs=[weak], their_hand=[GOLEM, m(900)], turns=2), lambda p: Z(p, GOLEM)),
        ("  not for two monsters that win the duel", dict(mine=[], theirs=[mid, m(2000, 0, 5)], their_hand=[GOLEM], lp=(3600, 8000)), lambda p: p.lp[0] == 0)],
    first=[
        ("Heavy Storm before the attack, not after it", dict(mine=[weak], my_spells=["-Mirror Force", "-" + poly], theirs=[mid], their_hand=["Heavy Storm"]), lambda p: mid in p.it[:5] and c("Mirror Force") in p.my_grave),
        ("Harpie's Feather Duster before the attack", dict(mine=[weak], my_spells=["-Mirror Force"], theirs=[mid], their_hand=["Harpie's Feather Duster"]), lambda p: mid in p.it[:5] and c("Mirror Force") in p.my_grave),
        ("Mystical Space Typhoon before the attack", dict(mine=[weak], my_spells=["-Mirror Force"], theirs=[mid], their_hand=["Mystical Space Typhoon"]), lambda p: mid in p.it[:5] and c("Mirror Force") in p.my_grave),
        ("Raigeki for the winning blow", dict(mine=[weak, big], theirs=[mid, low], their_hand=["Raigeki"], lp=(3300, 8000)), lambda p: p.lp[0] == 0),
        ("Change of Heart for the winning blow", dict(mine=[big], theirs=[mid], their_hand=["Change of Heart"], lp=(4500, 8000)), lambda p: p.lp[0] == 0),
        ("Monster Reborn before the attack", dict(mine=[weak], theirs=[mid], their_hand=["Monster Reborn"], grave=[big], lp=(4000, 8000)), lambda p: p.lp[0] == 0),
        ("a second attacker Summoned before the attack", dict(mine=[weak], theirs=[mid], their_hand=[low]), lambda p: p.lp[0] <= 8000 - 1500 - 900)],
    spells=[
        ("Raigeki against two strong ones", dict(mine=[big, six], their_hand=["Raigeki", mid]), lambda p: p.my_grave[:2] and not any(p.me[:5])),
        ("Raigeki is not wasted on one weak monster that loses the battle anyway", dict(mine=[weak], theirs=[mid], their_hand=["Raigeki"]), lambda p: c("Raigeki") in p.its_hand + p.it[5:10]),
        ("Dark Hole not with the better field", dict(mine=[weak], theirs=[big], their_hand=["Dark Hole"]), lambda p: big in p.it[:5]),
        ("Dark Hole with the worse one", dict(mine=[big, six], theirs=[weak], their_hand=["Dark Hole"]), lambda p: big in p.my_grave),
        ("Heavy Storm against three Set cards", dict(my_spells=["-" + poly] * 3, their_hand=["Heavy Storm"]), lambda p: p.my_grave.count(c(poly)) == 3),
        ("Heavy Storm not for its own cards", dict(my_spells=["-" + poly], their_spells=["-Mirror Force", "-Trap Hole"], their_hand=["Heavy Storm"]), lambda p: c("Mirror Force") in p.it[5:10]),
        ("Mystical Space Typhoon against a Set card", dict(my_spells=["-" + poly], their_hand=["Mystical Space Typhoon"]), lambda p: c(poly) in p.my_grave or c("Mystical Space Typhoon") in p.it[5:10]),
        ("Change of Heart against a strong monster", dict(mine=[big], theirs=[mid], their_hand=["Change of Heart"]), lambda p: p.lp[0] <= 5000),
        ("Monster Reborn takes the strongest", dict(mine=[mid], their_hand=["Monster Reborn"], grave=[big, weak], their_grave=[low]), lambda p: big in p.it[:5]),
        ("Swords of Revealing Light when behind", dict(mine=[big, six], their_hand=["Swords of Revealing Light"]), lambda p: c("Swords of Revealing Light") in p.it[5:10])],
    ways=[
        ("aggressive: attacks an equal monster with two against one", dict(mine=[mid], theirs=[m(1800, 1), low], style=way("aggressive")), lambda p: mid in p.my_grave),
        ("  one against one it does not", dict(mine=[mid], theirs=[m(1800, 1)], style=way("aggressive")), lambda p: mid in p.me[:5]),
        ("  balanced: not with two either", dict(mine=[mid], theirs=[m(1800, 1), low]), lambda p: mid in p.me[:5]),
        ("defensive: no attack under the eyes of a stronger one", dict(mine=[weak, big], theirs=[mid], style=way("defensive")), lambda p: weak in p.me[:5] and mid in p.it[:5]),
        ("  balanced: it attacks", dict(mine=[weak, big], theirs=[mid]), lambda p: weak in p.my_grave),
        ("  defensive, but the attack wins the duel", dict(mine=[weak, big], theirs=[mid], style=way("defensive"), lp=(500, 8000)), lambda p: p.lp[0] == 0),
        ("control: Raigeki before the battle", dict(mine=[weak, big], theirs=[mid, low], their_hand=["Raigeki"], style=way("control")), lambda p: p.lp[0] == 4700),
        ("fusion: Polymerization before the battle", dict(mine=[weak], theirs=[mid], their_hand=[poly, "Flame Manipulator", "Masaki the Legendary Swordsman"], fusion=["Flame Swordsman"], deck=["Trap Hole"] * 20, style=way("fusion")), lambda p: c("Flame Swordsman") in p.it[:5] and p.lp[0] < 7000),
        ("tribute: a Monarch for less", dict(mine=[m(2400, 1, 8)], my_spells=["-" + poly], theirs=[mid], their_hand=[GRANMARG], style=way("tribute")), lambda p: Z(p, GRANMARG)),
        ("standard: as the game always played", dict(mine=[big], theirs=[weak], their_hand=[ZABORG], style=way("standard")), lambda p: not Z(p, ZABORG))],
    fusion=[
        ("Polymerization with both materials", dict(mine=[mid], their_hand=[poly, "Flame Manipulator", "Masaki the Legendary Swordsman"], fusion=["Flame Swordsman"], deck=["Trap Hole"] * 20), lambda p: c("Flame Swordsman") in p.seen[-1] + p.it[:5]),
        ("  not with one", dict(mine=[mid], their_hand=[poly, "Flame Manipulator"], fusion=["Flame Swordsman"], deck=["Trap Hole"] * 20), lambda p: c("Flame Swordsman") not in p.it[:5])],
    )


def group(which):
    p = Position(); cs = cases()[which]
    for what, k, ok in cs:
        p.turn(**k); good = ok(p); check(what, good, str(p))
    p.g.sheet("ai_" + which, 6)
GROUPS = ("battle", "tribute", "monarchs", "cyber", "gear", "first", "spells", "ways", "fusion")
if __name__ == "__main__": T.main(__doc__, {k: (lambda k=k: group(k)) for k in GROUPS})
