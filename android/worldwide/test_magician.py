#!/usr/bin/env python3
"""Plays the Dark Magician's cards (hack/magician.c), which Arkana gives, in an emulator (mGBA).

usage: test_magician.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_themed import tribute, RAIZA
from test_gods import field, small, reborn, act
from test_progress import chosen; T.NET = True
from test_wwe import check

CHAOS, DEDICATION, TRAP, SKILLED, CIRCLE = range(1160, 1165)
DARK, GIRL, KNIVES, CURTAIN = 789, 792, 324, 262
STATE = 0x0202DF80                                                  # struct Themed
def counters(g, p=0): return list(g.read(STATE + 33 + 5 * p, 5))
def spot(g, p, c): f = on_field(g, p); return f.index(c) if c in f else None
def up(g, p, z): return bool(g.u8(zone(p, z) + 6) & 2)
def nowhere(g, c): return all(c not in in_pile(g, p, w) for p in (0, 1) for w in (HAND, DECK, GRAVE)) and c not in on_field(g, 0) + on_field(g, 1)
def older(g, p, z): g.write(zone(p, 5 + z) + 0x91, [4])


def through(d, stop=lambda: False, answers=(), limit=500):
    """Ends the player's turn; lists and questions are answered as in Duel.resolve. -> True when it is the player's turn again (or stop())"""
    g = d.g; answers = list(answers); seen = 0; g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60)
    for _ in range(limit):
        if stop(): return True
        t, ph = phase(g); s = g.u8(STEP)
        if t: seen = 1
        elif seen and ph == 2 and quiet(g): return True
        if message(g):
            if s == 0x78: g.run(60)
            if s == 0x78 and answers and not answers.pop(0): g.press("right", 20)
            g.shot(); g.press("a", 30)
        elif resolving(g) and s == 0x7E: g.shot(); g.press("right", 14); g.press("a", 30)
        elif seen and not t: to(g, 0, 13); g.press("a", 20)
        else: g.run(12)
    return False


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w in ((CHAOS, (2800, 2600)), (SKILLED, (1900, 1700))): d.case([c, 1]); check(f"{name_of(c)}: {w}", d.worth(0, 0) == w, d.worth(0, 0)); s = stat(c); check("  DARK Spellcaster with an effect", (s >> 29, s >> 20 & 31, s >> 18 & 3, s >> 25 & 15) == (DARK_, 18, 1, 8 if c == CHAOS else 4), hex(s))
    for c in range(CHAOS, CIRCLE + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("magician_shown", 6)
DARK_ = 2


def chaos_end():
    """The End Phase of the turn he came."""
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); pot, raigeki, again = named("Pot of Greed", "Raigeki", "Monster Reborn"); trap = named("Trap Hole")[0]
    def quiet_enemy(): pile(g, 1, HAND, []); pile(g, 1, DECK, [trap] * 20); pile(g, 0, DECK, [22] * 20)
    def twice(): d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, CHAOS); d.resolve(); g.run(100)
    d.case([a, b], hand=[CHAOS], grave=[pot]); quiet_enemy(); twice(); check("Tribute Summoned", CHAOS in on_field(g, 0)[:5], on_field(g, 0)[:5]); ok = through(d); g.shot()
    check("End Phase: the Spell Card comes back to the hand", ok and pot in in_pile(g, 0, HAND) and pot not in in_pile(g, 0, GRAVE), (ok, in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    pile(g, 0, GRAVE, [raigeki]); g.run(5); ok = through(d); check("  not in the next turn", ok and raigeki in in_pile(g, 0, GRAVE), (ok, in_pile(g, 0, GRAVE)))
    d.case([a, b], hand=[CHAOS], grave=[pot]); quiet_enemy(); twice(); ok = through(d, answers=[0]); check("  it can be declined", ok and pot in in_pile(g, 0, GRAVE), (ok, in_pile(g, 0, HAND)))
    d.case([a, b], hand=[CHAOS], grave=[trap]); quiet_enemy(); twice(); ok = through(d); check("  a Trap Card does not come back", ok and trap in in_pile(g, 0, GRAVE), ok)
    d.case([], hand=[again], grave=[CHAOS]); quiet_enemy(); reborn(d); g.run(200); d.resolve(); check("Special Summoned", CHAOS in on_field(g, 0)[:5]); ok = through(d); check("  End Phase: Monster Reborn itself comes back", ok and again in in_pile(g, 0, HAND), (ok, in_pile(g, 0, HAND), in_pile(g, 0, GRAVE)))
    d.case([a, b], hand=[CHAOS], grave=[pot]); quiet_enemy(); d.listed = True; hand(d, 0, SET); g.press("a", 60); chosen(d, CHAOS); d.resolve(); g.run(100); ok = through(d); check("Set: nothing", ok and CHAOS in on_field(g, 0)[:5] and pot in in_pile(g, 0, GRAVE), (ok, on_field(g, 0)[:5]))
    d.case([CHAOS], grave=[pot]); quiet_enemy(); ok = through(d); check("there since earlier: nothing", ok and pot in in_pile(g, 0, GRAVE), ok)
    g.sheet("chaos_end", 6)


def chaos_leaves():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); big = named("Blue-Eyes White Dragon")[0]; six = cards(1, atk=2300, level=6, least=5)[0]
    hole, raigeki, penguin, offer, heart = named("Dark Hole", "Raigeki", "Penguin Soldier", "Tribute to The Doomed", "Change of Heart"); sangan = named("Sangan")[0]
    d.case([CHAOS, a], [b], hand=[hole, 22]); ok = play(d, 0, ACTIVATE); check("Dark Hole: he goes out of play, the others to the Graveyard", ok and nowhere(g, CHAOS) and a in in_pile(g, 0, GRAVE) and b in in_pile(g, 1, GRAVE), (on_field(g, 0)[:5], in_pile(g, 0, GRAVE)))
    d.case([], [CHAOS, a], hand=[raigeki, 22]); ok = play(d, 0, ACTIVATE); check("Raigeki on the opponent's", ok and nowhere(g, CHAOS) and a in in_pile(g, 1, GRAVE), in_pile(g, 1, GRAVE))
    d.case([], [-CHAOS], hand=[raigeki, 22]); ok = play(d, 0, ACTIVATE); check("  face-down: to the Graveyard", ok and CHAOS in in_pile(g, 1, GRAVE), in_pile(g, 1, GRAVE))
    d.case([CHAOS], [], hand=[six, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, six); d.resolve(); check("Tributed: out of play", six in on_field(g, 0)[:5] and nowhere(g, CHAOS), (on_field(g, 0)[:5], in_pile(g, 0, GRAVE)))
    d.case([a], [], hand=[six, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, six); d.resolve(); check("  another Tribute: Graveyard", in_pile(g, 0, GRAVE) == [a], in_pile(g, 0, GRAVE))
    d.case([-penguin, a], [CHAOS, b]); d.resolve(); to(g, 0, 0, 0); g.press("a", 60); m = g.u32(MENU) >> 10 & 0xFFFF; [g.press("right", 16) for _ in range(bin(m & 7).count("1"))]; g.press("a", 60)
    two = [(1, 0, 0), (1, 0, 1)]
    for _ in range(80):
        if quiet(g): break
        if message(g): g.press("a", 30)
        elif two and g.u8(CHAIN) == 11 and not commands(g): g.shot(); to(g, *two.pop(0)); g.press("a", 40)
        else: g.run(12)
    check("sent back to the hand: out of play, the other one goes to the hand", nowhere(g, CHAOS) and b in in_pile(g, 1, HAND), (hex(m), two, g.u8(STEP), on_field(g, 1)[:5], in_pile(g, 1, HAND)))
    d.case([a], [CHAOS], hand=[RAIZA, 22]); ok = tribute(d, 0, 0, [(1, 0, 0)]); check("Raiza puts him on the Deck: out of play", ok and nowhere(g, CHAOS), (ok, on_field(g, 1)[:5], in_pile(g, 1, DECK)))
    d.case([CHAOS], [a]); ok = battle(d, 0, 0); check("a monster he destroys in battle is removed from play", ok and nowhere(g, a) and points(g, 1) == 8000 - 2800 + atk(a) and spot(g, 0, CHAOS) == 0, (ok, in_pile(g, 1, GRAVE), points(g, 1)))
    d.case([big], [a]); battle(d, 0, 0); check("  (another monster's: Graveyard)", a in in_pile(g, 1, GRAVE), in_pile(g, 1, GRAVE))
    d.case([CHAOS], [sangan]); ok = battle(d, 0, 0); check("  Sangan's effect does not start then", ok and nowhere(g, sangan) and phase(g)[1] == 3, (ok, in_pile(g, 1, GRAVE)))
    d.case([big], [CHAOS]); ok = battle(d, 0, 0); check("destroyed in battle: out of play", ok and nowhere(g, CHAOS) and points(g, 1) == 7800, (ok, in_pile(g, 1, GRAVE), points(g, 1)))
    d.case([CHAOS], [CHAOS]); ok = battle(d, 0, 0); check("two against each other: both", ok and nowhere(g, CHAOS), (ok, on_field(g, 0)[:5], on_field(g, 1)[:5]))
    d.case([CHAOS], [], hand=[22]); pile(g, 1, HAND, [raigeki]); pile(g, 1, DECK, [22] * 9); g.run(4); computer_turn(d); check("the computer's Raigeki", nowhere(g, CHAOS) and raigeki in in_pile(g, 1, GRAVE), (on_field(g, 0)[:5], in_pile(g, 0, GRAVE)))
    g.sheet("chaos_leaves", 6)


def dedication():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    for n in (789, 790, 791):
        d.case([a, n], [b], hand=[DEDICATION, 22], deck=[23, CHAOS, 24]); ok = play(d, 0, ACTIVATE); check(f"Dedication, picture {n}: Tribute, Chaos out of the Deck", ok and CHAOS in on_field(g, 0)[:5] and n in in_pile(g, 0, GRAVE) and a in on_field(g, 0)[:5] and sorted(in_pile(g, 0, DECK)) == [23, 24], (ok, on_field(g, 0)[:5], in_pile(g, 0, GRAVE), in_pile(g, 0, DECK)))
    d.case([DARK], [b], hand=[DEDICATION, CHAOS, 22], deck=[23, 24]); ok = play(d, 0, ACTIVATE); check("  out of the hand", ok and CHAOS in on_field(g, 0)[:5] and in_pile(g, 0, HAND) == [22], (ok, on_field(g, 0)[:5], in_pile(g, 0, HAND)))
    d.case([DARK], [b], hand=[DEDICATION, 22], deck=[23, 24], grave=[CHAOS]); ok = play(d, 0, ACTIVATE); check("  out of the Graveyard", ok and CHAOS in on_field(g, 0)[:5] and CHAOS not in in_pile(g, 0, GRAVE), (ok, on_field(g, 0)[:5], in_pile(g, 0, GRAVE)))
    d.case([DARK], [b], hand=[DEDICATION, CHAOS], deck=[23, CHAOS], grave=[CHAOS]); ok = play(d, 0, ACTIVATE); check("  several: one is chosen from a list", ok and on_field(g, 0)[:5].count(CHAOS) == 1 and sum(in_pile(g, 0, w).count(CHAOS) for w in (HAND, DECK, GRAVE)) == 2, (ok, on_field(g, 0)[:5]))
    d.case([DARK, a, a, a, a], [b], hand=[DEDICATION], deck=[CHAOS]); ok = play(d, 0, ACTIVATE); check("  with a full field: he makes the place", ok and CHAOS in on_field(g, 0)[:5], (ok, on_field(g, 0)[:5]))
    for why, m, deck in (("no Dark Magician", [GIRL], [CHAOS]), ("face-down", [-DARK], [CHAOS]), ("no Chaos anywhere", [DARK], [22, 23])): d.case(m, [b], hand=[DEDICATION], deck=deck); check(f"  {why}: cannot be activated", not hand(d, 0, ACTIVATE)); d.leave()
    d.case([DARK], [b], [-DEDICATION], deck=[CHAOS]); ok = field_action(d, 0); check("  Set and activated later", ok and CHAOS in on_field(g, 0)[:5], (ok, on_field(g, 0)[:5]))
    g.sheet("dedication", 6)


def skilled():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); pot, hole, raigeki, fissure = named("Pot of Greed", "Dark Hole", "Raigeki", "Fissure"); solemn = named("Magic Jammer")[0]
    d.case([SKILLED], [b], hand=[pot, pot, pot, pot, 22], deck=[22] * 9 + [DARK] + [22] * 3); got = [counters(g)[0]]
    offered = []
    for i in range(4):
        i > 2 or offered.append(act(d, 0)); d.leave(); play(d, 0, ACTIVATE); g.run(40); got.append(counters(g)[0]); to(g, 0, 0, 1); g.run(20); g.shot()
    check("Skilled Dark Magician: one Spell Counter for each Spell Card, three at most", got == [0, 1, 2, 3, 3], got); check("  before the third his effect is not offered", not any(offered), offered)
    ok = act(d, 0); g.shot(); d.resolve(); f = on_field(g, 0)[:5]; check("  three: Tribute, Dark Magician out of the Deck", ok and DARK in f and SKILLED not in f and SKILLED in in_pile(g, 0, GRAVE) and DARK not in in_pile(g, 0, DECK), (ok, f, in_pile(g, 0, GRAVE))); check("  the counters are gone with him", counters(g) == [0] * 5, counters(g))
    def full(z=0, **k): d.case([0] * z + [SKILLED], [b], **k); w = g.u32(zone(0, z)) & 0xFFF; g.write(STATE + 33 + z, [3]); fields = STATE + SK; g.write(fields + 2 * z, struct.pack("<H", w)); g.run(10)
    full(2, hand=[791, 22], deck=[22, 23]); ok = act(d, 2); d.resolve(); check("  out of the hand, from another place", ok and 791 in on_field(g, 0)[:5] and in_pile(g, 0, HAND) == [22], (ok, on_field(g, 0)[:5]))
    full(hand=[22], deck=[22, 23], grave=[790]); ok = act(d, 0); d.resolve(); check("  out of the Graveyard", ok and 790 in on_field(g, 0)[:5], (ok, on_field(g, 0)[:5]))
    full(hand=[22], deck=[22, 23]); check("  no Dark Magician anywhere: not offered", not act(d, 0)); d.leave()
    d.case([SKILLED, SKILLED], [b], hand=[pot], deck=[22] * 9); play(d, 0, ACTIVATE); g.run(40); check("two of them: each gets one", counters(g)[:2] == [1, 1], counters(g))
    d.case([-SKILLED], [b], hand=[pot], deck=[22] * 9); play(d, 0, ACTIVATE); g.run(40); check("face-down: none", counters(g) == [0] * 5, counters(g))
    d.case([SKILLED], [SKILLED], hand=[pot], deck=[22] * 9); play(d, 0, ACTIVATE); g.run(40); check("the opponent's gets one too", counters(g)[0] == 1 and counters(g, 1)[0] == 1, (counters(g), counters(g, 1)))
    hornet = named("Trap Hole")[0]; d.case([SKILLED], [], [-named("Reckless Greed")[0]] if "Reckless Greed" in [name(n) for n in range(1, FIRST)] else [-named("Jar of Greed")[0]], deck=[22] * 9); ok = field_action(d, 0); g.run(40); check("a Trap Card: none", ok and counters(g) == [0] * 5, (ok, counters(g)))
    d.case([SKILLED], [b], hand=[pot, 23], deck=[22] * 9, their_spells=[-solemn]); pile(g, 1, HAND, [23, 24]); older(g, 1, 0); play(d, 0, ACTIVATE); g.run(60); d.resolve(); neg = solemn in in_pile(g, 1, GRAVE); print("       Magic Jammer answered:", neg); check("a negated Spell Card: none", not neg or counters(g) == [0] * 5, (neg, counters(g), in_pile(g, 0, HAND)))
    g.sheet("skilled", 6)


def circle():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); again, trap = named("Monster Reborn", "Trap Hole")
    d.case([], [b], hand=[CIRCLE, 22], deck=[23, KNIVES, 24, 25]); ok = play(d, 0, ACTIVATE); g.shot(); check("Dark Magical Circle: it stays on the field", ok and CIRCLE in on_field(g, 0)[5:10], on_field(g, 0)[5:10]); print("       hand", in_pile(g, 0, HAND), "deck", in_pile(g, 0, DECK))
    for want in (DARK, 791, KNIVES, CURTAIN, DEDICATION, CIRCLE):
        d.case([], [b], hand=[CIRCLE, 22], deck=[want, 23, 24, 25]); ok = play(d, 0, ACTIVATE); check(f"  {name_of(want)} on top: to the hand", ok and in_pile(g, 0, HAND) == [22, want] and in_pile(g, 0, DECK) == [23, 24, 25], (in_pile(g, 0, HAND), in_pile(g, 0, DECK)))
    d.case([], [b], hand=[CIRCLE, 22], deck=[GIRL, 23, 24, KNIVES]); hand(d, 0, ACTIVATE); g.press("a", 60); times = 0
    for _ in range(60):
        if quiet(g): break
        s = g.u8(STEP)
        if message(g):
            if s == 0x7C: times += 1; g.shot(); times < 2 or g.press("right", 10)
            g.press("a", 30)
        elif s == 0x7E: g.shot(); g.press("right", 14); g.press("a", 30)
        else: g.run(12)
    check("  another card is refused, and one may look again; the fourth card is not shown", times == 2 and in_pile(g, 0, HAND) == [22] and in_pile(g, 0, DECK) == [GIRL, 23, 24, KNIVES], (times, in_pile(g, 0, HAND), in_pile(g, 0, DECK)))
    d.case([], [b], hand=[CIRCLE, CIRCLE], deck=[DARK, KNIVES, 24, 25]); play(d, 0, ACTIVATE); play(d, 0, ACTIVATE); check("  a second one in the same turn: no look", in_pile(g, 0, HAND) == [DARK] and on_field(g, 0)[5:10].count(CIRCLE) == 2, (in_pile(g, 0, HAND), on_field(g, 0)[5:10]))
    def comes(targets, stop=False, mine=(), their=(), hand_=(again, 22), grave=(DARK,), spells=(CIRCLE,), again_=0): d.case(list(mine), [b, -c], list(spells), list(their), hand=list(hand_), grave=list(grave)); reborn(d); g.run(60); d.resolve(targets, stop); g.run(120); d.resolve(targets, stop); return DARK in on_field(g, 0)[:5]
    ok = comes([(1, 0, 1)]); check("Dark Magician Special Summoned: a face-down monster out of play", ok and nowhere(g, c) and on_field(g, 1)[0] == b, (ok, on_field(g, 1)[:5], in_pile(g, 1, GRAVE)))
    ok = comes([(1, 5, 0)], their=[-trap]); check("  a Set Trap", ok and on_field(g, 1)[5] == 0 and trap not in in_pile(g, 1, GRAVE), (ok, on_field(g, 1)))
    d.case([], [b, c], [CIRCLE], hand=[again, 22], grave=[DARK]); reborn(d); stopped = 0
    for _ in range(60):
        if quiet(g): break
        if message(g): g.press("a", 30)
        elif g.u8(STEP) == 0x7F and resolving(g): g.press("b", 30); stopped = 1
        else: g.run(12)
    check("  B: none", on_field(g, 1)[:2] == [b, c] and quiet(g), (on_field(g, 1)[:5], stopped))
    ok = comes([(1, 0, 0)], spells=[-CIRCLE]); check("  the Circle face-down: nothing", ok and on_field(g, 1)[:2] == [b, c], on_field(g, 1)[:5])
    ok = comes([(1, 0, 0)], grave=[a]); check("  another monster: nothing", a in on_field(g, 0)[:5] and on_field(g, 1)[:2] == [b, c], on_field(g, 1)[:5])
    ok = comes([(1, 0, 0), (1, 0, 1)], hand_=(again, again, 22), grave=(DARK, 790)); g.run(60); reborn(d); g.run(60); d.resolve([(1, 0, 1)]); check("  once per turn", sum(x in (789, 790) for x in on_field(g, 0)[:5]) == 2 and sum(map(bool, on_field(g, 1)[:5])) == 1, (on_field(g, 0)[:5], on_field(g, 1)[:5]))
    d.case([a, a], [b, c], [CIRCLE], hand=[DARK, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, DARK); d.resolve([(1, 0, 0)]); g.run(120); d.resolve([(1, 0, 0)]); check("  Tribute Summoned", DARK in on_field(g, 0)[:5] and nowhere(g, b) and on_field(g, 1)[1] == c, (on_field(g, 0)[:5], on_field(g, 1)[:5]))
    d.case([a, a], [], [CIRCLE], hand=[DARK, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); chosen(d, DARK); d.resolve(); check("  the opponent has no card: the game goes on", DARK in on_field(g, 0)[:5] and quiet(g))
    g.sheet("circle", 6)


def trap():
    """Magician's Circle: the player's in the own attack and in the computer's; the computer's."""
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); mage, weak = named("Neo the Magic Swordsman", "Rogue Doll"); elf = named("Gemini Elf")[0]
    def mine(attacker, deck, theirs, limit=70):                     # the player attacks, and turns it over when the game lets them
        d.case([attacker], [b], [-TRAP], deck=deck, hand=[22]); pile(g, 1, DECK, theirs); older(g, 0, 0); g.run(5); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 3, times=20); g.run(60); to(g, 0, 0, 0); g.press("a", 40); g.press("right", 16); g.press("a", 40); g.run(40); g.until(lambda: not message(g), times=6, wait=40); to(g, 1, 0, 0); g.press("a", 60)
        return answer(limit)
    def answer(limit):
        used = 0
        for i in range(limit):
            if quiet(g) and (used or i > 6): break
            if not used and i and phase(g)[1] == 3 and not message(g) and not g.u8(STEP) and on_field(g, 0)[5] == TRAP and not up(g, 0, 5):
                to(g, 0, 5, 0); g.press("a", 24); m = g.u32(MENU) >> 10 & 0xFFFF
                if g.u8(MENU) & 3 and m & ACTIVATE: g.shot(); [g.press("right", 16) for _ in range(bin(m & ACTIVATE - 1).count("1"))]; g.press("a", 40); used = 1; continue
                g.press("b", 30); continue
            if message(g): g.shot(); g.press("a", 24)
            elif resolving(g) and g.u8(STEP) == 0x7E: g.shot(); g.press("right", 14); g.press("a", 30)
            else: g.run(12)
        return used
    u = mine(mage, [22, weak, DARK, elf], [22, weak, 23]); check("the own Spellcaster attacks: each player gets one from the Deck", u and any(x in on_field(g, 0)[:5] for x in (weak, elf)) and weak in on_field(g, 1)[:5] and TRAP in in_pile(g, 0, GRAVE), (u, on_field(g, 0)[:5], on_field(g, 1)[:5], in_pile(g, 0, GRAVE)))
    u = mine(a, [22, weak], [weak]); check("  another monster attacks: not offered", type_(a) == 18 or not u and on_field(g, 0)[5] == TRAP, (u, on_field(g, 0)[:6]))
    u = mine(mage, [22, DARK, CHAOS], [weak]); check("  nobody with 2000 ATK or less in the own Deck: not offered", not u, (u, on_field(g, 0)[:6]))
    u = mine(mage, [22, weak], [22, DARK]); check("  the opponent has none: only the player gets one", u and weak in on_field(g, 0)[:5] and sum(map(bool, on_field(g, 1)[:5])) <= 1, (u, on_field(g, 0)[:5], on_field(g, 1)[:5]))
    def theirs(attacker, my_set, his_set, my_deck, his_deck, mine_=(1,)):
        d.case(list(mine_), [attacker], [-TRAP] if my_set else [], [-TRAP] if his_set else [], deck=my_deck); pile(g, 1, HAND, []); pile(g, 1, DECK, his_deck); [older(g, p, 0) for p in (0, 1)]; g.run(5)
        g.press("b", 60); g.press("down", 12) if message(g) else 0; g.press("a", 60); used = seen = 0
        for _ in range(700):
            t = phase(g)[0]; seen |= t
            if seen and not t: break
            if t and not used and my_set and phase(g)[1] == 3 and not message(g) and not g.u8(STEP) and on_field(g, 0)[5] == TRAP:
                to(g, 0, 5, 0); g.press("a", 24); m = g.u32(MENU) >> 10 & 0xFFFF
                if g.u8(MENU) & 3 and m & ACTIVATE: g.shot(); [g.press("right", 16) for _ in range(bin(m & ACTIVATE - 1).count("1"))]; g.press("a", 40); used = 1; continue
                g.press("b", 30); continue
            if message(g): g.shot(); g.press("a", 24)
            elif t and resolving(g) and g.u8(STEP) == 0x7E: g.shot(); g.press("right", 14); g.press("a", 30)
            else: g.run(12)
        return used
    low = cards(1, most=500, level=4)[0]
    u = theirs(elf, 1, 0, [22, weak, 23, 24], [22] * 9 + [mage], (low,)); check("the computer's Spellcaster attacks: the player's answer", u and TRAP in in_pile(g, 0, GRAVE) and weak in on_field(g, 0)[:5] + in_pile(g, 0, GRAVE) and mage in on_field(g, 1)[:5], (u, on_field(g, 0)[:5], on_field(g, 1)[:5], in_pile(g, 0, GRAVE)))
    theirs(elf, 0, 1, [22, weak, 23, 24], [22] * 9 + [mage], (low,)); check("the computer turns its own over in its attack", TRAP in in_pile(g, 1, GRAVE) and mage in on_field(g, 1)[:5], (on_field(g, 1), in_pile(g, 1, GRAVE)))
    d.case([elf], [low], their_spells=[-TRAP], deck=[22, weak]); pile(g, 1, DECK, [22, mage]); older(g, 1, 0); battle(d, 0, 0); g.run(60); d.resolve(); check("  and in the player's", TRAP in in_pile(g, 1, GRAVE) and mage in on_field(g, 1)[:5] and weak in on_field(g, 0)[:5], (on_field(g, 0)[:5], on_field(g, 1)[:6], in_pile(g, 1, GRAVE)))
    g.sheet("circle_trap", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); pot = named("Pot of Greed")[0]; big = cards(1, atk=2000)[0]; low = cards(1, most=500, level=4)[0]
    def turn(hand_, mine=(low,), theirs=(), deck=(), grave=(), spells=()): d.case(list(mine), list(theirs), their_spells=list(spells), hand=[22]); pile(g, 1, HAND, list(hand_)); pile(g, 1, DECK, list(deck) or [named("Polymerization")[0]] * 12); pile(g, 1, GRAVE, list(grave)); g.run(5); r = computer_turn(d); return r and phase(g) == (0, 2) and quiet(g)
    ok = turn([DEDICATION], theirs=[DARK], deck=[named("Polymerization")[0]] * 8 + [CHAOS]); check("the computer plays Dedication", ok and CHAOS in on_field(g, 1)[:5] and DARK in in_pile(g, 1, GRAVE), (ok, on_field(g, 1)[:5], in_pile(g, 1, GRAVE))); check("  and in the End Phase takes a Spell Card back", in_pile(g, 1, HAND) + on_field(g, 1)[5:10] != [] and DEDICATION in in_pile(g, 1, HAND) + on_field(g, 1)[5:10], (in_pile(g, 1, HAND), on_field(g, 1)[5:10], in_pile(g, 1, GRAVE)))
    ok = turn([CIRCLE, CIRCLE], deck=[DARK] + [named("Polymerization")[0]] * 9); check("Dark Magical Circle: one is laid open, the card taken", ok and on_field(g, 1)[5:10].count(CIRCLE) >= 1 and DARK in in_pile(g, 1, HAND), (ok, on_field(g, 1)[5:10], in_pile(g, 1, HAND)))
    ok = turn([named("Monster Reborn")[0]], mine=[big, low], grave=[DARK], spells=[CIRCLE]); check("  Dark Magician comes: the strongest monster out of play", ok and DARK in on_field(g, 1)[:5] and nowhere(g, big), (ok, on_field(g, 0)[:5], on_field(g, 1)[:5], in_pile(g, 0, GRAVE)))
    ok = turn([KNIVES], mine=[big, low], theirs=[DARK]); check("Thousand Knives", ok and KNIVES in in_pile(g, 1, GRAVE) and big in in_pile(g, 0, GRAVE), (ok, on_field(g, 0)[:5], in_pile(g, 1, GRAVE)))
    ok = turn([KNIVES], mine=[big], theirs=[low]); check("  without Dark Magician it keeps it", ok and KNIVES not in in_pile(g, 1, GRAVE), in_pile(g, 1, GRAVE))
    d.case([low], [SKILLED], hand=[22]); pile(g, 1, HAND, [CIRCLE]); pile(g, 1, DECK, [22] * 8 + [DARK]); w = g.u32(zone(1, 0)) & 0xFFF; g.write(STATE + 38, [2]); g.write(STATE + SK + 10, struct.pack("<H", w)); g.run(5); computer_turn(d)
    check("Skilled Dark Magician: with the third counter it calls Dark Magician", DARK in on_field(g, 1)[:5] and SKILLED in in_pile(g, 1, GRAVE) and quiet(g), (on_field(g, 1)[:5], in_pile(g, 1, GRAVE), counters(g, 1)))
    g.sheet("magician_computer", 6)
SK = 54                                                             # Themed.skilled


PARTS = dict(shown=shown, chaos_end=chaos_end, chaos_leaves=chaos_leaves, dedication=dedication, skilled=skilled, circle=circle, trap=trap, computer=computer)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
