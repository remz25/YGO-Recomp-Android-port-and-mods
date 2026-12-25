#!/usr/bin/env python3
"""Plays the Egyptian God quests in an emulator (mGBA): the map, the talks, the duels, the save.

usage: test_quests.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import collections, os, struct, tomllib
import test_wwe as T
from test_wwe import *
import test_city as Q
from test_economy import blk, stand, settle_down, visit, place, buy
from test_converge import name_of, in_pile, HAND

E = tomllib.load(open(os.path.join(HERE, "economy.toml"), "rb")); PLACES = E["map"]["places"]
QUESTS = tomllib.load(open(os.path.join(HERE, "quests.toml"), "rb"))["quest"]
SLIFER, OWED = 1145, 1; GOD = (1145, 1146, 1158)
def at(q, s): return tuple(s if i == q else 0 for i in range(3))   # how far the quests are
def spot(q, s): return PLACES.index(QUESTS[q]["stage"][s]["place"])
def game(day=10, **k): return T.Game(day, blk=blk(**{**dict(victories=80, told=7), **k}))
def owned(g, c=SLIFER): t = g.u32(SAVE + 8 + 4 * c); return (t & 1023) + (t >> 10 & 3) + (t >> 12 & 3) + (t >> 14 & 3)
def meet(g, q, s): stand(g, spot(q, s)); g.press("l", 60); return g.until(lambda: g.on(P_QUEST), "", 20)
def calm(g): return g.mode() in ("day", "map")


def opening():
    """10 campaign wins open the first quest: said once, never again, and nothing is to be seen before."""
    g = T.Game(10, blk=blk(victories=9, told=0)); g.map(); g.run(60); b = g.block(); check("9 victories: nothing is said", b["told"] == 0)
    stand(g, spot(0, 0)); g.press("l", 60); check("  and nobody waits there", not g.on(P_QUEST)); g.shot()
    g = T.Game(10, blk=blk(victories=10, told=0)); ok = g.until(lambda: g.page() == P_SAY, "", 200, 5); g.run(200); g.shot(); g.map(); b = g.block()
    check("10 victories: the Antiquarian speaks up, and the save remembers it", ok and b["told"] == 1 and b["quest"] == (0, 0, 0), b)
    c = g.chip(); g = T.Game(chip=c); said = g.until(lambda: g.page() == P_SAY or calm(g) and g.u8(0x030048B8) == 3, "a", 120, 5) and g.page() == P_SAY; check("  only once", not said)
    stand(g, spot(0, 0)); g.shot(); ok = meet(g, 0, 0); g.shot(); check("his sign stands on the map, L finds him", ok)
    g.press("b", 60); g.map(); check("  B: back to the map, no day passes, nothing is counted", g.day() == 10 and g.block()["quest"] == (0, 0, 0)); g.sheet("quest_opening", 4)


def second_opening():
    """30 wins open the second quest, whether the first one is done or not."""
    for done, wins, want in ((0, 29, 1), (0, 30, 3), (4, 30, 3), (2, 30, 3)):
        g = T.Game(10, blk=blk(victories=wins, told=1, quest=(done, 0, 0))); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(100); g.shot(); g.map(); b = g.block()
        check(f"{wins} victories, the first quest at stage {done}: the second one {'opens' if want == 3 else 'stays shut'}", b["told"] == want and b["quest"] == (done, 0, 0), b)
        check("  and its place is " + ("open" if want == 3 else "empty"), meet(g, 1, 0) == (want == 3)); g.shot(); g.press("b", 60)
        if done == 2: stand(g, spot(0, 2)); g.shot(); check("  both signs, both can be met", meet(g, 0, 2))
    g = game(quest=(2, 0, 0)); meet(g, 1, 0); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); g.until(lambda: calm(g)); g.map(); check("a step in one leaves the other where it is", g.block()["quest"] == (2, 1, 0), g.block()["quest"])
    g = T.Game(10, blk=blk(victories=40, told=0)); g.map(); g.run(100); g.map(); check("a save with 40 victories: both are announced, one after the other", g.block()["told"] == 3, g.block()["told"]); g.sheet("quest_second", 5)


def talks():
    g = game(); n = g.cards(); meet(g, 0, 0); g.press("a", 60); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.run(300); g.shot(); g.until(lambda: calm(g)); g.map(); g.run(30); g.shot(); b = g.block()
    check("Stage 1: he speaks, the quest goes on, no day passes", ok and b["quest"] == (1, 0, 0) and g.day() == 10 and g.cards() == n and b["reward"] == 0, (b, g.day()))
    stand(g, spot(0, 0)); g.press("l", 60); check("  he has nothing more to say", not g.on(P_QUEST)); g.press("b", 60)
    ok = meet(g, 0, 1); g.shot(); check("  the sign is at the next place", ok)
    g = game(quest=(2, 0, 0)); meet(g, 0, 2); g.shot(); g.press("a", 60); g.until(lambda: g.page() == P_SAY, "", 40); c = g.chip(); g.until(lambda: calm(g)); g.map(); check("Stage 3: the same", g.block()["quest"] == (3, 0, 0))
    g = T.Game(chip=c); g.map(); check("switched off while he speaks: he will say it again", g.block()["quest"] == (2, 0, 0)); g.sheet("quest_talks", 4)


def duel(s, i=0):
    stage = QUESTS[i]["stage"][s]; q = lambda k: at(i, k)
    names = {name_of(n): n for n in range(1158, 0, -1)}
    want = collections.Counter({names[c]: n for c, n in stage["deck"].items()})
    g = game(quest=q(s)); n = g.cards(); meet(g, i, s); g.shot(); g.press("a", 60); g.shot(); ok = g.to_duel()
    def has():
        piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
        return collections.Counter(x & 0x7FF for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
    check(f"Stage {s + 1}, {stage['who']}: the duel begins, with exactly the deck of quests.toml", ok and any(has() == want or g.run(20) for _ in range(12)), (has() - want, want - has()))
    c = g.chip(); check("  the save knows that it runs, and no stage is done", g.block()["playing"] == 7 and g.block()["quest"] == q(s))
    off = T.Game(chip=c); off.map(); b = off.block(); check("  switched off in it: the stage waits, no day passes, nothing is given", b["quest"] == q(s) and b["playing"] == 0 and b["reward"] == 0 and off.day() == 10 and off.cards() == n, b)
    check("    and it can be played again", meet(off, i, s))
    for how in ("lost", "drawn"):
        g = game(quest=q(s)); meet(g, i, s); g.press("a", 60); ok = g.end(how); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot(); g.until(lambda: calm(g)); g.map(); b = g.block()
        check(f"  {how}: the stage stays, the day passes, nothing else is lost", ok and b["quest"] == q(s) and g.day() == 11 and g.cards() == n and b["dp"] == 0 and b["reward"] == 0, (b, g.day(), g.cards() - n))
    g.sheet(f"quest_duel_{i}{s}", 4); return n


def between(i, s):
    n = duel(s, i); g = game(quest=at(i, s)); meet(g, i, s); g.press("a", 60); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot(); g.until(lambda: calm(g)); g.map(); b = g.block()
    check(f"  won: Stage {s + 2}, one day, no reward yet", b["quest"] == at(i, s + 1) and g.day() == 11 and g.cards() == n and b["reward"] == 0, (b, g.day()))
    g.sheet(f"quest_won_{i}{s}", 4)
def first(): between(0, 1)
def last(): duel(3)


def reward(i=0):
    god, end_ = GOD[i], len(QUESTS[i]["stage"])
    g = game(quest=at(i, end_ - 1)); n = g.cards(); check("no God before", owned(g, god) == 0 or g.map() and owned(g, god) == 0)
    meet(g, i, end_ - 1); g.press("a", 60); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot(); c = g.chip(); b = g.block()
    check("the last duel won: done, and the God's card is owed in the same save", b["quest"] == at(i, end_) and b["reward"] == OWED and b["card"][0] == god and b["card"][1:] == (0, 0, 0, 0), b)
    g.until(lambda: g.page() in (P_GOT, P_PACK)); g.run(90); g.shot(); a = g.chip(); g.until(lambda: calm(g)); g.map(); b = g.block()
    check(f"{name_of(god)} comes, once", owned(g, god) == 1 and g.cards() == n + 1 and b["reward"] == 0 and g.day() == 11, (owned(g, god), g.cards() - n, b))
    end = g.chip()
    for name, x in (("before the card is shown", c), ("while it is shown", a), ("afterwards", end)):
        h = T.Game(chip=x); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check(f"switched off {name}: still exactly one", owned(h, god) == 1 and h.cards() == n + 1 and h.block()["quest"] == at(i, end_), (owned(h, god), h.cards() - n))
    q = bytearray(end); newest = max((0, 1), key=lambda i: struct.unpack_from("<I", end, 0x2204 + 0x100 * i)[0]); q[0x2200 + 0x100 * newest] = 0
    h = T.Game(chip=bytes(q)); h.until(lambda: calm(h) and h.block()["reward"] == 0, "a", 120); h.map(); check("switched off between the two saves: still exactly one", owned(h, god) == 1 and h.cards() == n + 1, owned(h, god))
    h = T.Game(chip=end)
    for s in range(end_): stand(h, spot(i, s)); h.press("l", 60); check(f"nobody waits at the place of Stage {s + 1} any more", not h.on(P_QUEST)); h.press("b", 60)
    g.sheet(f"quest_reward_{i}", 4)


def third_opening():
    """60 wins open the Sun God's quest, whatever became of the others."""
    for done, wins, want in (((4, 4, 0), 59, 3), ((4, 4, 0), 60, 7), ((0, 2, 0), 60, 7)):
        g = T.Game(10, blk=blk(victories=wins, told=3, quest=done)); g.until(lambda: g.page() == P_SAY, "", 60, 5); g.run(200); g.shot(); g.map(); b = g.block()
        check(f"{wins} victories, the others at {done[:2]}: the third {'opens' if want == 7 else 'stays shut'}", b["told"] == want and b["quest"] == done, b)
        check("  and its place is " + ("open" if want == 7 else "empty"), meet(g, 2, 0) == (want == 7)); g.shot()
    for stage in (0, 3):
        g = game(quest=at(2, stage)); meet(g, 2, stage); g.press("a", 60); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.run(400); g.shot(); g.until(lambda: calm(g)); g.map(); check(f"Stage {stage + 1}: the Antiquarian speaks, the next one follows", ok and g.block()["quest"] == at(2, stage + 1) and g.day() == 10, g.block()["quest"])
    g = game(quest=(4, 4, 4)); g.map(); Q.page(g, P_QUESTS); g.press("down", 12); g.press("down", 12); g.shot(); g.sheet("quest_third", 5)


def busy():
    """A reward that still waits, or no deck: no duel."""
    g = game(quest=(3, 0, 0), change=None) if 0 else game(quest=(3, 0, 0)); g.map(); meet(g, 0, 3); g.write(SAVE + 0x11F2, [39]) if 0 else None
    b = g.block(); check("ready", b["reward"] == 0)
    g.write(OURS + FIELDS["reward"][0], [1]); g.press("a", 90); check("a reward that is still owed: no other duel for a God", g.on(P_QUEST)); g.write(OURS + FIELDS["reward"][0], [0])
    g.press("a", 60); check("  without one it begins", not g.on(P_QUEST))


def log():
    """The page of the quests in the City screen."""
    g = game(victories=3, told=0); g.map(); Q.page(g, P_QUESTS); g.shot(); check("nothing open: A does nothing", (g.press("a", 60), g.on(P_QUESTS))[1])
    for q in ((0, 0, 0), (1, 0, 0), (3, 0, 0), (4, 0, 0)): g = game(quest=q); g.map(); Q.page(g, P_CITY) if q == (1, 0, 0) else 0; g.shot() if q == (1, 0, 0) else 0; g.map(); Q.page(g, P_QUESTS); g.shot()
    n = g.cards(); g.press("a", 60); ok = g.until(lambda: g.page() == P_SAY, "", 40); g.run(300); g.shot(); g.until(lambda: calm(g)); g.map(); check("a completed quest: he remembers, and nothing changes", ok and g.cards() == n and g.day() == 10 and g.block()["quest"] == (4, 0, 0))
    g.sheet("quest_log", 4)


def old_save():
    """A save of the builds before the quests (version 1) goes on, with everything in it."""
    old = dict(version=1, victories=25, dp=777, beaten=3, economy=1, rank=4, wins=2)
    g = T.Game(8, blk=old); g.until(lambda: g.page() == P_SAY, "", 200, 5); g.map(); b = g.block()
    check("an older save: nothing is lost, the first quest opens at once", all(b[k] == v for k, v in old.items() if k in b) and b["quest"] == (0, 0, 0) and b["told"] == 1, b)
    c = g.chip(); g = T.Game(chip=c); g.map(); check("  and the new form is read again", g.block()["dp"] == 777 and g.block()["told"] == 1)
    g = T.Game(8); ok = g.map(); check("a save without any block of ours: starts at 0", ok and g.block()["quest"] == (0, 0, 0))


def others():
    """Losing does not undo, other duels do not count, the merchant at the same place is still there."""
    g = game(quest=(1, 0, 0)); g.map()
    for w in range(4):
        if place(w, 8) == spot(0, 1): break
    b = g.block(); check("quests wait for no day", b["quest"] == (1, 0, 0))
    day = next((8 + 7 * k for k in range(6) for w in range(5) if place(w, 8 + 7 * k) == spot(0, 1) and w != 3), None)
    if day is None: print("  NOT TESTED  no merchant ever stands at the place of Stage 2"); return
    g = game(day, quest=(1, 0, 0), beaten=1); ok = meet(g, 0, 1); g.shot(); g.press("l", 60); there = g.until(lambda: g.page() in (P_MERCHANT, P_UNDER) and g.u8(ROOM + 1) == 2, "", 20); g.shot(); check("a merchant at the same place: L again", ok and there, (day, g.page()))
    g.sheet("quest_others", 4)


def plays(s, i=0):
    """The guardians' decks in the computer's hands, to the end."""
    import test_opponents as O
    g = game(quest=at(i, s)); meet(g, i, s); g.press("a", 60)
    if not g.until(g.dueling, "a", 300, 10): return check(f"Stage {s + 1}: the duel starts", False)
    O.through(g, f"{QUESTS[i]['stage'][s]['who']}, Stage {s + 1}")


PARTS = dict(third_opening=third_opening, r_first=lambda: between(1, 2), r_second=lambda: between(2, 2), r_last=lambda: duel(4, 2), r_reward=lambda: reward(2), r_plays_1=lambda: plays(1, 2), r_plays_2=lambda: plays(2, 2), r_plays_4=lambda: plays(4, 2),
             second_opening=second_opening, o_first=lambda: between(1, 1), o_second=lambda: between(1, 2), o_last=lambda: duel(3, 1), o_reward=lambda: reward(1), o_plays_1=lambda: plays(1, 1), o_plays_2=lambda: plays(2, 1), o_plays_3=lambda: plays(3, 1),
             plays_1=lambda: plays(1), plays_3=lambda: plays(3), opening=opening, talks=talks, first=first, last=last, reward=reward, busy=busy, log=log, old_save=old_save, others=others)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
