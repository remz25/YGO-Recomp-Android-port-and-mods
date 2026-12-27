#!/usr/bin/env python3
"""Plays the Red-Eyes cards (hack/joey.c), prizes of the Red-Eyes Cup, in an emulator (mGBA).

usage: test_joey.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import struct
import test_wwe as T
from test_converge import *
from test_others import hand, play, field_action, SET, SUMMON, ACTIVATE
from test_themed import tribute
from test_gods import field, small, reborn, act, named, computer_turn, in_battle
from test_themed import battle
from test_magician import through, nowhere, spot
from test_progress import chosen; T.NET = True
from test_wwe import check
from test_masters import name_of
from test_converge import learn

METAL, WYVERN, RED_SPIRIT, INFERNO, DARKNESS = range(1170, 1175)
RED, BLACK_METAL_RED = 1061, 1062
def state(g): return on_field(g, 0), on_field(g, 1), in_pile(g, 0, HAND), in_pile(g, 0, GRAVE), hex(g.u8(STEP)), g.u8(CHAIN), message(g)
def lp(g, p): return g.u16(SIDE(p))
def settle(d, targets=()): d.resolve(targets); d.g.run(100); d.resolve(targets); d.g.run(60)
def equip(d, z=0, from_hand=True):                                   # the game's own question for the target of an Equip Card
    g = d.g
    g.until(lambda: message(g), "", 10, 30)
    for _ in range(6):
        if message(g): g.press("a", 40)
    to(g, 0, 0, z); g.shot(); g.press("a", 60); settle(d); g.shot()
def offered(g, i): to(g, 0, 11, i); g.press("a", 60); m = g.u32(MENU) >> 10 & 0xFFFF; g.shot(); g.press("b", 50); return m


def shown():
    d = Duel(later=True); learn(d); g = d.g
    for c, w, a, l in ((METAL, (600, 600), DARK, 1), (WYVERN, (1800, 1600), WIND, 4), (DARKNESS, (2400, 2000), DARK, 9)):
        d.case([c]); s = stat(c); check(f"{name_of(c)}: {w}, Attribute, Dragon, Level", d.worth(0, 0) == w and (s >> 29, s >> 20 & 31, s >> 25 & 15) == (a, 1, l), (d.worth(0, 0), s >> 29, s >> 20 & 31, s >> 25 & 15))
    for c in range(METAL, DARKNESS + 1): d.case(hand=[c]); to(g, 0, 11, 0); g.shot(); g.press("a", 60); g.press("a", 90); g.shot(); g.press("down", 40); g.shot(); g.press("b", 60)
    g.sheet("joey_shown", 6)


def metal():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); storm, hole, axe, metalmorph = named("Heavy Storm", "Dark Hole", "Axe of Despair", "Metalmorph"); deck = [23, RED, 24, 25]
    d.case([RED, a], [b], hand=[METAL, 22]); ok = hand(d, 0, ACTIVATE); equip(d)
    check("Black Metal Dragon out of the hand: equipped, 600 ATK", ok and METAL in on_field(g, 0)[5:10] and d.worth(0, 0) == (3000, 2000) and in_pile(g, 0, HAND) == [22], (ok, d.worth(0, 0), state(g)))
    d.case([RED, METAL], [b], hand=[22]); ok = act(d, 1); equip(d)
    check("  from the Monster Zone", ok and METAL in on_field(g, 0)[5:10] and METAL not in on_field(g, 0)[:5] and d.worth(0, 0) == (3000, 2000), (ok, d.worth(0, 0), state(g)))
    d.case([a, RED], [b], hand=[METAL, METAL, 22]); hand(d, 0, ACTIVATE); equip(d, 1); hand(d, 0, ACTIVATE); equip(d, 1); check("  two of them: 1200", d.worth(0, 1) == (3600, 2000), (d.worth(0, 1), state(g)))
    for c, w in ((WYVERN, 2400), (DARKNESS, 3000), (BLACK_METAL_RED, 3400)): d.case([c], [b], hand=[METAL, 22]); ok = hand(d, 0, ACTIVATE); equip(d); check(f"  {name_of(c)}: {w}", ok and d.worth(0, 0)[0] == w, (ok, d.worth(0, 0), state(g)))
    for why, m in (("no Red-Eyes monster", [a]), ("it is face-down", [-RED]), ("another Black Metal Dragon is none", [METAL])): d.case(m, [b], hand=[METAL, 22]); m_ = offered(g, 0); check(f"  {why}: not offered", not m_ & ACTIVATE and bool(m_ & SUMMON), hex(m_)); d.leave()
    d.case([a], [RED], hand=[METAL, 22]); check("  the opponent's does not count", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([RED], [b], [-22] * 5, hand=[METAL]); check("  no free Spell and Trap Zone: not offered", not offered(g, 0) & ACTIVATE, state(g)); d.leave()
    d.case([RED, a], [b], hand=[METAL, storm, 22], deck=deck); hand(d, 0, ACTIVATE); equip(d); play(d, 0, ACTIVATE); settle(d); check("  destroyed by Heavy Storm: a Red-Eyes card out of the Deck, the ATK is gone", METAL in in_pile(g, 0, GRAVE) and RED in in_pile(g, 0, HAND) and d.worth(0, 0) == (2400, 2000), (d.worth(0, 0), state(g)))
    d.case([RED, a], [b], hand=[METAL, hole, 22], deck=deck); hand(d, 0, ACTIVATE); equip(d); play(d, 0, ACTIVATE); settle(d); check("  the dragon is destroyed: it goes too, and searches", METAL in in_pile(g, 0, GRAVE) and RED in in_pile(g, 0, HAND) and on_field(g, 0)[5:10] == [0] * 5, state(g))
    for c in (RED_SPIRIT, WYVERN, DARKNESS, BLACK_METAL_RED): d.case([METAL], [b], hand=[hole, 22], deck=[23, c, 24]); play(d, 0, ACTIVATE); settle(d); check(f"  as a monster: finds {name_of(c)}", c in in_pile(g, 0, HAND) and c not in in_pile(g, 0, DECK), state(g))
    d.case([METAL], [b], hand=[hole, 22], deck=[23, METAL, INFERNO]); play(d, 0, ACTIVATE); settle(d); check("  none of the others: nothing, and the duel goes on", in_pile(g, 0, HAND) == [22] and quiet(g), state(g))
    d.case([METAL], [b], hand=[22, METAL], deck=deck); ok = play(d, 1, SUMMON); d.resolve(); check("  Summoned like any monster", ok and on_field(g, 0)[:5].count(METAL) == 2, state(g))
    g.sheet("black_metal", 6)


def spirit():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    for c in (RED, WYVERN):
        d.case([a], [b], [-RED_SPIRIT], grave=[a, c]); ok = field_action(d, 0); settle(d); check(f"Red-Eyes Spirit: {name_of(c)} comes back", ok and c in on_field(g, 0)[:5] and RED_SPIRIT in in_pile(g, 0, GRAVE) and c not in in_pile(g, 0, GRAVE), state(g))
    for why, m, gr in (("another Dragon", [a], [802]), ("Black Metal Dragon", [a], [METAL]), ("Darkness Dragon cannot be brought back", [a], [DARKNESS]), ("Red-Eyes Black Metal Dragon, which the game itself never lets back", [a], [BLACK_METAL_RED]), ("no place", [a] * 5, [RED])): d.case(m, [b], [-RED_SPIRIT], grave=gr); check(f"  {why}: cannot be activated", not field_action(d, 0) and RED_SPIRIT in on_field(g, 0)[5:10], state(g)); d.leave()
    d.case([a], [b], hand=[RED_SPIRIT, 22], grave=[RED]); m = offered(g, 0); check("  a Trap: only Set out of the hand", m & (SET | ACTIVATE) == SET, hex(m)); d.leave()
    g.sheet("red_spirit", 6)


def inferno():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    d.case([a, RED], [b], hand=[INFERNO, 22]); n = lp(g, 1); ok = play(d, 0, ACTIVATE); settle(d); check("Inferno Fire Blast: 2400 damage", ok and lp(g, 1) == n - 2400 and INFERNO in in_pile(g, 0, GRAVE) and RED in on_field(g, 0)[:5], (n, lp(g, 1), state(g)))
    check("  the dragon cannot attack in this turn", not in_battle(d, 1)); check("  another monster can", in_battle(d, 0))
    d.case([a, RED], [b], hand=[22]); check("    (without it: yes)", in_battle(d, 1))
    d.case([a, RED], [b], hand=[METAL, INFERNO, 22]); hand(d, 0, ACTIVATE); equip(d, 1); n = lp(g, 1); play(d, 0, ACTIVATE); settle(d); check("  the original ATK counts, not the 3000 of now", d.worth(0, 1)[0] == 3000 and lp(g, 1) == n - 2400, (d.worth(0, 1), n, lp(g, 1)))
    for why, m, t in (("no Red-Eyes B. Dragon", [a, BLACK_METAL_RED], [b]), ("face-down", [-RED], [b]), ("only the opponent has one", [a], [RED])): d.case(m, t, hand=[INFERNO, 22]); check(f"  {why}: cannot be activated", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([RED], [], hand=[INFERNO, 22]); g.write(SIDE(1), struct.pack("<H", 2400)); play(d, 0, ACTIVATE); g.run(200); check("  it can win the duel", lp(g, 1) == 0, lp(g, 1))
    for c, want in ((RED, False), (a, True)):
        d.case([c, RED], [], hand=[INFERNO, 22]); battle(d, 0, None); g.press("b", 60); g.press("a", 90); g.until(lambda: phase(g)[1] == 4 and quiet(g), times=30); m = offered(g, 0)
        check("  Main Phase 2: not once the dragon has attacked" if c == RED else "    after another monster's attack: yes", phase(g) == (0, 4) and lp(g, 1) < 8000 and bool(m & ACTIVATE) == want, (phase(g), lp(g, 1), hex(m)))
        d.leave()
    g.sheet("inferno", 6)


def darkness():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); again, ask_, change = named("Monster Reborn", "Dark Hole", "Change of Heart"); dragons = [n for n in range(1, 1087) if type_(n) == 1][:3]
    def special(i=0): m = hand(d, i, 0x800); g.press("a", 60); g.run(120); settle(d); return m
    d.case([a, RED], [b], hand=[DARKNESS, 22]); m = offered(g, 0); check("Darkness Dragon: no Normal Summon and no Set, only the Special Summon", m & (SUMMON | SET) == 0 and m & 0x800, hex(m))
    ok = special(); g.shot(); check("  the Red-Eyes B. Dragon is Tributed; 300 for it", ok and DARKNESS in on_field(g, 0)[:5] and RED in in_pile(g, 0, GRAVE) and a in on_field(g, 0)[:5] and in_pile(g, 0, HAND) == [22] and d.worth(0, spot(g, 0, DARKNESS)) == (2700, 2000), (ok, state(g)))
    d.case([RED], [b], hand=[DARKNESS, a], grave=[*dragons, WYVERN, 22], deck=[23]); special(); z = spot(g, 0, DARKNESS); check("  five Dragons in the Graveyard: 3900", z is not None and d.worth(0, z) == (3900, 2000), (z, state(g)))
    ok = play(d, 0, SUMMON); check("  the turn's Normal Summon is still free", ok and a in on_field(g, 0)[:5], state(g))
    pile(g, 1, GRAVE, dragons); g.run(10); check("  the opponent's Dragons do not count", d.worth(0, z) == (3900, 2000), d.worth(0, z))
    d.case([RED, a, a, a, a], [b], hand=[DARKNESS, 22]); check("  with a full field: he makes the place", special() and DARKNESS in on_field(g, 0)[:5], state(g))
    for why, m, t in (("no Red-Eyes B. Dragon", [a, BLACK_METAL_RED, WYVERN], [b]), ("face-down", [-RED], [b]), ("only the opponent has one", [a], [RED])): d.case(m, t, hand=[DARKNESS, 22]); m_ = offered(g, 0); check(f"  {why}: not offered", not m_ & (0x800 | SUMMON | SET), hex(m_)); d.leave()
    d.case([], [b], hand=[again, 22], grave=[DARKNESS]); check("  Monster Reborn cannot bring him back", not offered(g, 0) & ACTIVATE); d.leave()
    d.case([DARKNESS], [b], hand=[METAL, 22]); hand(d, 0, ACTIVATE); equip(d); check("  with Black Metal Dragon on top: 3000", d.worth(0, 0) == (3000, 2000), d.worth(0, 0))
    g.sheet("darkness", 6)


def wyvern():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2)
    def end(mine, h, gr, answers=(), before=None, stop=lambda: False):
        d.case(mine, [], hand=h, grave=gr); pile(g, 1, HAND, [-0 or 22]); pile(g, 1, DECK, [22] * 9); pile(g, 0, DECK, [22] * 9); g.run(4)
        if before: before()
        return through(d, stop, answers)
    seen = lambda: phase(g)[0] == 1
    ok = end([a], [22], [WYVERN, RED], stop=seen); check("Red-Eyes Wyvern, own End Phase: out of play, the dragon comes back", ok and RED in on_field(g, 0)[:5] and nowhere(g, WYVERN), state(g))
    end([a], [22], [WYVERN, RED], answers=[0], stop=seen); check("  No: both stay", in_pile(g, 0, GRAVE) == [WYVERN, RED], state(g))
    end([a], [b, 22], [WYVERN, RED], before=lambda: play(d, 0, SUMMON), stop=seen); check("  after a Normal Summon: not asked", in_pile(g, 0, GRAVE) == [WYVERN, RED] and b in on_field(g, 0)[:5], state(g))
    end([a], [b, 22], [WYVERN, RED], before=lambda: play(d, 0, SET), stop=seen); check("  after a Set: not asked", in_pile(g, 0, GRAVE) == [WYVERN, RED], state(g))
    end([a], [22], [WYVERN], stop=seen); check("  not for himself", in_pile(g, 0, GRAVE) == [WYVERN], state(g))
    end([a], [22], [WYVERN, DARKNESS, 802], stop=seen); check("  not for Darkness Dragon or other Dragons", in_pile(g, 0, GRAVE) == [WYVERN, DARKNESS, 802], state(g))
    end([a] * 5, [22], [WYVERN, RED], stop=seen); check("  no place: not asked", in_pile(g, 0, GRAVE) == [WYVERN, RED], state(g))
    end([a], [22], [WYVERN, WYVERN, RED], stop=seen); check("  two of them: only once in a turn", in_pile(g, 0, GRAVE).count(WYVERN) + on_field(g, 0)[:5].count(WYVERN) == 1, state(g))
    end([a], [22], [WYVERN, WYVERN], stop=seen); check("  one brings back the other", WYVERN in on_field(g, 0)[:5] and in_pile(g, 0, GRAVE) == [], state(g))
    end([a], [22], [WYVERN, RED], stop=seen); g.until(lambda: not phase(g)[0], "", 60, 60); check("  the opponent's End Phase: nothing more", quiet(g) or phase(g)[0] == 0, state(g))
    g.sheet("wyvern", 6)


def computer():
    d = Duel(later=True); learn(d); g = d.g; a, b = small(2); jar = named("Dark Hole")[0]; blue = 802
    def turn(mine, theirs, h, deck=(22,) * 9, gr=(), spells=(), life=None):
        d.case(list(mine), list(theirs), [], list(spells), hand=[22]); pile(g, 1, HAND, list(h)); pile(g, 1, DECK, list(deck)); pile(g, 1, GRAVE, list(gr)); pile(g, 0, DECK, [22] * 9)
        for i in range(len(spells)): g.write(zone(1, 5 + i) + 0x91, [4])
        if life: g.write(SIDE(0), struct.pack("<H", life))
        g.run(4); computer_turn(d); g.shot(); return on_field(g, 1), in_pile(g, 1, GRAVE), in_pile(g, 1, HAND)
    f, gr, h = turn([-a], [RED], [METAL]); check("the computer equips Black Metal Dragon", METAL in f[5:10] and RED in f[:5], (f, gr, h)); check("  3000 ATK", d.worth(1, f.index(RED)) == (3000, 2000) if RED in f else False, state(g))
    f, gr, h = turn([blue], [RED], [DARKNESS], gr=[blue, blue]); check("  Tributes the dragon for Darkness Dragon", DARKNESS in f[:5] and RED in gr, (f, gr, h))
    f, gr, h = turn([-a], [], [22], gr=[RED], spells=[-RED_SPIRIT]); check("  Red-Eyes Spirit", RED in f[:5] and RED_SPIRIT in gr, (f, gr, h))
    jinzo = named("Jinzo")[0]; f, gr, h = turn([jinzo], [], [22], gr=[RED], spells=[-RED_SPIRIT]); check("    not while Jinzo stands there", f[5] == RED_SPIRIT and RED not in f[:5], (f, gr, h))
    n = 6000; f, gr, h = turn([blue], [RED], [INFERNO], life=n); check("  Inferno Fire Blast, when a stronger monster stands there", INFERNO in gr and lp(g, 0) <= n - 2400, (f, gr, h, lp(g, 0)))
    f, gr, h = turn([], [], [22], gr=[WYVERN, RED]); check("  Red-Eyes Wyvern at the end of the turn", RED in f[:5] and WYVERN not in gr, (f, gr, h))
    f, gr, h = turn([a], [22], [METAL, DARKNESS, RED_SPIRIT, INFERNO]); check("  none of it without a Red-Eyes: the turn goes on", DARKNESS in h and INFERNO not in gr, (f, gr, h))
    g.sheet("joey_computer", 4)


PARTS = dict(shown=shown, metal=metal, spirit=spirit, inferno=inferno, darkness=darkness, wyvern=wyvern, computer=computer)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
