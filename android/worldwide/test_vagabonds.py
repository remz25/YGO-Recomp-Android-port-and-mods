#!/usr/bin/env python3
"""The Vagabonds (vagabonds.toml, hack/vagabonds.c) in an emulator (mGBA): where they stand, what the map shows, what they say and play, the save.
usage: test_vagabonds.py <finished .gba> <saved game> [parts] [--pictures folder]        parts: see PARTS at the end"""
import collections, os, struct, sys, tomllib
import test_wwe as T
from test_wwe import *
from test_quests import name_of
from test_progress import record
from test_economy import blk
from test_pharaoh import P_NEWS
from test_quests import P_GOT
V = tomllib.load(open(os.path.join(T.HERE, "vagabonds.toml"), "rb")); P = tomllib.load(open(os.path.join(T.HERE, "progress.toml"), "rb")); WHO = V["vagabond"]; HERE_ = [q for q in WHO if "opens" not in q]; JADEN = WHO[7]
VAGABOND, KIND, MAP = 14, 5, 0x0201F8B0                             # playing, hack/wwe.c; a kind of the map's own list


def game(day=3, won=(), lost=(), **k):
    full = lambda l: [*l, *[0] * 7][:7]
    return T.Game(day, blk=blk(**{**dict(victories=30), **k}), more=record(), events=dict(won=full(won), lost=full(lost), rival_at=1 << 20))
def rows(g, p): return [k for k in g.read(MAP + 0xABA + 8 * p, 6)]
def places(g): return [p for p in range(14) if KIND in rows(g, p)]
def where(day):                                                     # as place_today() in hack/vagabonds.c
    step = (1, 3, 5, 9, 11, 13)[day % 6]; return [(day * 5 + (day // 7 + 1) * 3 + i * step) % 14 for i in range(7)]
def hero_day(): step = (1, 3, 5, 9, 11, 13); return next(d for d in range(3, 200) if (d * 5 + (d // 7 + 1) * 3 + 7 * step[d % 6]) % 14 == 0 and 1 <= d % 7 <= 5)
def heroes(n=5, told=1, won=0, day=None, **k):                      # Convergence Summons so far
    return T.Game(day or hero_day(), blk=blk(**{**dict(victories=30), **k}), more=record(total=[0] * 15 + [n]), events=dict(hero_told=told, hero_won=won, rival_at=1 << 20))
def go(g, i):
    """Before number i of the list: his place is made the player's by a day on which he is there. -> through what the map shows, to his row"""
    g.press("a", 60); r = rows(g, 0); g.until(lambda: (g.u8(MAP + 0xB29) & 7) == r.index(KIND) + 1, "down", 4, 20); g.run(30); g.shot()
def day_of(i, more=lambda day: True):                               # on which the player, who begins at place 0, finds him right there
    return next(d for d in range(3, 200) if where(d)[i] == 0 and 1 <= d % 7 <= 5 and more(d))
def meets(i, **k):
    g = game(day_of(i), **k); g.map(); n = g.day(); go(g, i); g.press("a", 40); return g, n
def names(g): return bytes(g.read(g.u32(0x0202E000 + 0), 1))
def brought(won):                                                   # DP of the feats these victories stand for, and of the duel itself
    six = sum(w > 0 for w in won[:6]); done = (six > 0, six > 2, six > 5, won[6] > 0, sum(won) >= 20, min(won) > 2)
    return P["duel"] + sum(f["dp"] for f, d in zip(P["feat"][32:], done) if d)
def into(g): g.run(60); g.shot(); return g.until(g.dueling, "a", 200, 12)
def owned(g, l): return [g.u32(T.SAVE + 8 + 4 * c) & 1023 for c in l]
def takes(g):                                                       # the page with the cards, and on to the map
    for _ in range(60):
        if g.on(P_GOT): g.run(60); g.shot(); break
        if not g.block()["reward"]: break
        g.press("a", 20)
    g.map(); g.run(60)
def after(g, i, what): return g.until(lambda: (g.behind() or {}).get(what, [0] * 7)[i], "", 60, 20)


def stand(part):
    """Six different places a day, others the next day; on the game's own special days nobody of its own is pushed away."""
    days = list(range(2 + part, 44, 4)); all_ = collections.defaultdict(set)
    for day in days:
        g = game(day); g.map(); d = g.u16(0x02011C20 + 0x2150); got = places(g); want = sorted(where(d)[:6])
        busy = [p for p in want if p not in got]
        check(f"day {d}: they are where they should be", set(got) <= set(want) and all(len([k for k in rows(g, p) if k]) > 2 and rows(g, p)[2] != KIND for p in busy), (got, want, [rows(g, p) for p in busy]))
        if busy: print("       taken by an encounter:", [(p, rows(g, p)) for p in busy])
        check("  the game's own two rows are untouched", all(rows(g, p)[0] in (1, 2, 3) and rows(g, p)[1] for p in range(14)))
        for i, p in enumerate(where(d)[:6]): all_[i].add(p)
    check("over the days each is at many places", min(len(v) for v in all_.values()) >= 5, {i: len(v) for i, v in all_.items()})


def leader():
    """He waits for the six, and for his deck."""
    for won in ((1, 1, 1, 1, 1, 0), (1, 1, 1, 1, 1, 1)):
        g = game(day_of(6, lambda d: True), won=won); g.map(); there = KIND in rows(g, 0); want = all(won) and len(HERE_) == 7
        check(f"{sum(won)} of six beaten: the leader is {'there' if want else 'not there'}", there == want, rows(g, 0)); g.shot()
    g.sheet("vagabonds_leader", 2)


def duel(i):
    """The way to the duel and what a victory brings."""
    q = HERE_[i]; old = [1] * 6 + [0] if i == 6 else [0] * 7; g, n = meets(i, won=old, dp=100); g.run(200); g.shot(); check(f"{q['name']}: speaks", g.block()["playing"] == VAGABOND, g.block()["playing"]); ok = into(g); names_ = collections.Counter(q["cards"])
    def has():
        piles = [x for at, k in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + k), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + k)))]
        return collections.Counter(name_of(x & 0x7FF) for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * k) for k in range(11)] if x & 0x7FF)
    check("  the duel begins with exactly his deck", ok and any(has() == names_ or g.run(20) for _ in range(12)), (has() - names_, names_ - has())); g.shot()
    g.end("won"); after(g, i, "won"); m, b = g.behind(), g.block()
    check("  one victory, for him alone, and his DP", list(m["won"]) == [old[k] + (k == i) for k in range(7)] and not any(m["lost"]) and b["dp"] == 100 + V["first"] + brought(m["won"]), (m["won"], m["lost"], b["dp"]))
    want = [c for c in b["card"] if c]; check("  three different cards of his deck are owed", b["reward"] == 1 and len(want) == len(set(want)) == 3 and {name_of(c) for c in want} <= set(q["cards"]), (b["reward"], [name_of(c) for c in want]))
    chip = g.chip()
    g.run(300); g.shot(); has = owned(g, want); takes(g); check("  they are there, one more of each", owned(g, want) == [x + 1 for x in has] and g.block()["reward"] == 0, (has, owned(g, want), g.block()["reward"]))
    g.map(); check("  one day has passed", g.day() == n + 1, (g.day(), n))
    p = g.progress(); check("  the duel counts, he is nobody in the records", p["total"][6] == 1 and not p["met"], (p["total"][6], p["met"]))
    if i in (0, 6):                                                 # the emulator holds one game, so this comes last
        h = T.Game(chip=chip); has = owned(h, want); takes(h); check("  switched off before that: they come after switching on, once", owned(h, want) == [x + 1 for x in has] and h.block()["reward"] == 0 and h.day() == n + 1, (has, owned(h, want), h.day(), n))
    g.sheet(f"vagabonds_{i}", 5)


def again():
    for how, what in (("won", "won"), ("lost", "lost"), ("draw", None)):
        g, n = meets(1, won=(0, 3), lost=(0, 2), dp=100); g.run(300); g.shot(); into(g); g.end(how); g.until(lambda: g.block()["playing"] == 0, "", 40, 20); g.run(200); m, b = g.behind(), g.block()
        check(f"met again, {how}: counted, {'DP' if how == 'won' else 'nothing lost'}", (m["won"][1], m["lost"][1]) == (3 + (what == "won"), 2 + (what == "lost")) and b["dp"] == 100 + V["again"] * (how == "won") + brought(m["won"]), (m["won"], m["lost"], b["dp"])); g.shot()
        g.map(); check("  one day has passed", g.day() == n + 1, (g.day(), n))
    g, n = meets(1, won=(0, 255), lost=(0, 255)); into(g); g.end("won"); g.until(lambda: g.block()["playing"] == 0, "", 40, 20); check("255 victories: stays there", g.behind()["won"][1] == 255, g.behind()["won"])
    g, n = meets(0); into(g); h = T.Game(chip=g.chip()); h.map(); check("switched off in the duel: no day, no loss", h.day() == n and not any(h.behind()["lost"]) and h.block()["playing"] == 0, (h.day(), n, h.behind()["lost"]))
    g.sheet("vagabonds_again", 4)


def fewest():
    """The cards: those of his deck there are the fewest of; whoever has all of them equally often gets three all the same; nothing for a defeat or a draw."""
    from test_masters import numbers
    for i, few in ((1, ("Ember Fox", "Ookazi", "Raigeki")), (5, ("Moss Golem", "Wasteland", "Bell of Destruction")), (3, ())):
        g, n = meets(i); all_ = numbers(list(HERE_[i]["cards"])); trunk = lambda c: T.SAVE + 8 + 4 * c
        for c in all_: g.write(trunk(c), struct.pack("<I", g.u32(trunk(c)) & ~1023 | (0 if name_of(c) in few else 3)))
        into(g); g.end("won"); after(g, i, "won"); got = [c for c in g.block()["card"] if c]
        check(f"{HERE_[i]['name']}: {'the three that were missing' if few else 'three different ones when none is missing'}", len(set(got)) == 3 and set(got) <= set(all_) and (not few or {name_of(c) for c in got} == set(few)), [name_of(c) for c in got])
    for how in ("lost", "draw"):
        g, n = meets(2); into(g); g.end(how); g.until(lambda: g.block()["playing"] == 0, "", 40, 20); b = g.block(); check(f"{how}: no cards", b["reward"] == 0, (b["reward"], b["card"]))


def shown():
    """The rows beside each other: the game's own keep their names and counts, also after his was chosen; also seen from the place next to it."""
    g = game(day_of(0), won=(12, 0), lost=(7, 0)); g.map(); g.shot(); g.press("a", 60); g.shot()
    for _ in range(4): g.press("down", 30); g.shot()
    g.press("up", 30); g.shot(); g.press("b", 40)
    for way in ("right", "left", "up", "down"): g.press(way, 50); g.shot(); g.press("a", 50); g.shot(); g.press("b", 40)
    check("still on the map", g.mode() in ("day", "map"), g.mode())
    g.press("select", 60); g.shot(); g.press("b", 60); g.run(60); check("back from the overview they are still there", len(places(g)) >= 5, places(g)); g.shot(); g.sheet("vagabonds_shown", 5)


def prizes():
    """Titles and feats: exactly those that the victories stand for; told on a page; also with a save from before that had none."""
    from test_progress import progress, TITLES
    first = next(i for i, q in enumerate(P["title"]) if "vagabond" in q); feats = [f["name"] for f in P["feat"]][32:]
    for won, want in (((0,) * 7, ()), ((0, 1), (0,)), ((1, 0, 2, 0, 1), (0, 1)), ((1,) * 6, (0, 1, 2)), ((1,) * 7, (0, 1, 2, 3)), ((15, 1, 1, 1, 1, 1), (0, 1, 2, 4)), ((3,) * 7, range(6)), ((3,) * 6 + (2,), (0, 1, 2, 3, 4))):
        won = [*won, *[0] * 7][:7]
        g = T.Game(3, blk=dict(victories=80), more=record(**{**T.NOTHING_LEFT, "titles": T.ALL & ~(127 << first), "titles_told": T.ALL & ~(127 << first)}), events=dict(won=won, rival_at=1 << 20)); g.until(lambda: g.page() == P_NEWS, "", 20, 10); g.run(40); g.shot(); g.map(); g.run(60); g.shot()
        p = progress(g); titles = [bool(p["titles"] >> first + i & 1) for i in range(7)]
        check(f"{won}: titles", titles == [bool(w) for w in won], titles); check(f"  feats {[feats[i] for i in want]}", p["feats_2"] == sum(1 << i for i in want), bin(p["feats_2"]))
    dp = sum(f["dp"] for f in P["feat"][32:]); check("  and what they are worth", p["milestones"] == sum(P["feat"][32 + i]["dp"] for i in want), (p["milestones"], dp))
    g.sheet("vagabonds_prizes", 6)


def through(i, k):
    """A whole duel against that deck; the player only draws, with 30000 Life Points."""
    import test_opponents as O
    q = HERE_[i]; g = game(day_of(i), won=[int(i == 6)] * 6); g.map(); g.run(37 * k); go(g, i); g.press("a", 40); check(f"{q['name']}: the duel begins", into(g)); g.run(13 * k); O.through(g, q["name"])


def jaden():
    """He comes with the fifth Convergence Summon, says so once, and stays."""
    for n, told, want, speaks in ((4, 0, 0, 0), (5, 0, 1, 1), (5, 1, 1, 0), (200, 1, 1, 0)):
        g = heroes(n, told); g.run(300); g.shot(); g.map(); g.run(60); there = KIND in rows(g, 0); m = g.behind()
        check(f"{n} Convergence Summons: {'he is there' if want else 'not there'}", there == bool(want), rows(g, 0)); check(f"  he said so: {bool(told or speaks)}", m["hero_told"] == int(told or speaks), m["hero_told"]); g.shot()
    h = T.Game(chip=g.chip()); h.map(); check("  after switching on too", KIND in rows(h, 0), rows(h, 0))
    g.sheet("jaden_comes", 4)


def jaden_duel(k=0):
    """The duel, and the pack of five: all of his cards can be in it, first those never owned."""
    from test_masters import numbers
    g = heroes(won=k, dp=100); g.map(); n = g.day(); go(g, 7); g.press("a", 40); g.run(200); g.shot(); check("Jaden speaks", g.block()["playing"] == VAGABOND, g.block()["playing"]); all_ = sorted(numbers(list(JADEN["cards"]))); check("  his pool is his whole deck", len(all_) == 36, len(all_))
    few = all_[3::7][:5] if k else []; trunk = lambda c: T.SAVE + 8 + 4 * c
    if k:                                                           # all owned but five
        for c in all_: g.write(trunk(c), struct.pack("<I", g.u32(trunk(c)) & ~0xFFFF | (0 if c in few else 3)))
    names_ = collections.Counter(JADEN["cards"]); ok = into(g)
    def has():
        piles = [x for at, j in ((0x684, 2), (0x7C4, 3), (0x904, 4), (0xA44, 5)) for x in struct.unpack("<%dI" % g.u8(SIDE(1) + j), g.read(SIDE(1) + at, 4 * g.u8(SIDE(1) + j)))]
        return collections.Counter(name_of(x & 0x7FF) for x in piles + [g.u32(SIDE(1) + 0x28 + 0x94 * j) for j in range(11)] if x & 0x7FF)
    check("  the duel begins with exactly his deck, ten Fusion Monsters too", ok and any(has() == names_ or g.run(20) for _ in range(12)), (has() - names_, names_ - has())); g.shot()
    g.end("won"); g.until(lambda: (g.behind() or {}).get("hero_won") == k + 1, "", 60, 20); m, b = g.behind(), g.block(); want = [c for c in b["card"] if c]
    check("  a victory for him alone", m["hero_won"] == k + 1 and not any(m["won"] + m["lost"]) and b["dp"] >= 100 + V["again" if k else "first"], (m["hero_won"], m["won"], b["dp"]))
    check("  five different cards of his are owed", b["reward"] == 1 and len(want) == len(set(want)) == 5 and set(want) <= set(all_), (b["reward"], [name_of(c) for c in want]))
    if k: check("  those that were missing", set(want) == set(few), ([name_of(c) for c in want], [name_of(c) for c in few]))
    chip = g.chip(); g.run(200); had = owned(g, want)
    for _ in range(14): g.shot(); g.press("a", 45)
    g.map(); g.run(60); check("  the pack opens, one more of each", owned(g, want) == [x + 1 for x in had] and g.block()["reward"] == 0, (had, owned(g, want), g.block()["reward"])); check("  one day has passed", g.day() == n + 1, (g.day(), n)); g.sheet(f"jaden_duel{k}", 6)
    h = T.Game(chip=chip); had = owned(h, want); takes(h); check("  switched off before that: the pack comes after switching on, once", owned(h, want) == [x + 1 for x in had] and h.block()["reward"] == 0, (had, owned(h, want)))


def jaden_loses():
    for how in ("lost", "draw"):
        g = heroes(dp=100); g.map(); go(g, 7); g.press("a", 40); into(g); g.end(how); g.until(lambda: g.block()["playing"] == 0, "", 40, 20); g.run(200); g.shot(); m, b = g.behind(), g.block(); check(f"{how}: no cards, only the DP of any duel", (m["hero_won"], m["hero_lost"], b["reward"], b["dp"]) == (0, int(how == "lost"), 0, 100 + P["duel"]), (m["hero_won"], m["hero_lost"], b["reward"], b["dp"]))
    g.sheet("jaden_loses", 2)


def jaden_counts():
    """A Convergence Summon in a real duel counts once the duel is over: the fifth one brings him."""
    from test_converge import Duel, pile, FUSION, lay, phase, quiet, to
    from test_heroes import FLAME, AVIAN, BURST
    for how in ("won", "lost"):
        g = T.Game(day_of(0), blk=blk(victories=30), more=record(total=[0] * 15 + [4]), events=dict(rival_at=1 << 20)); g.map(); go(g, 0); g.press("a", 40); into(g); g.run(200)
        d = Duel.__new__(Duel); d.g = g
        for _ in range(400):
            if phase(g) == (0, 2) and quiet(g): break
            if phase(g)[0]: g.press("a", 20)
            else: to(g, 0, 13); g.press("a", 40)
        for z in range(5): lay(g, 0, z, 0, 0)
        lay(g, 0, 0, AVIAN); lay(g, 0, 1, BURST); pile(g, 0, FUSION, [FLAME]); g.run(10); ok = d.summon((0, 1)); g.press("a", 60); d.resolve(); g.run(60); now = g.u16(0x0202DC04 + 30)
        g.end(how); g.until(lambda: g.progress()["total"][15] == 5, "", 60, 20); check(f"{how}: one Convergence Summon counts one", ok and now == 1 and g.progress()["total"][15] == 5, (ok, now, g.progress()["total"]))
        for _ in range(60):
            if g.behind()["hero_told"]: break
            g.press("a", 30)
        g.run(100); g.shot(); g.map(); check("  and Jaden comes at once", g.behind()["hero_told"] == 1 and len(places(g)) >= 1, g.behind()["hero_told"])
    g.sheet("jaden_counts", 4)


def jaden_through(k):
    import test_opponents as O
    g = heroes(); g.map(); g.run(37 * k); go(g, 7); g.press("a", 40); check("Jaden: the duel begins", into(g)); g.run(13 * k); O.through(g, "Jaden")


PARTS = {"jaden": jaden, "jaden_duel0": jaden_duel, "jaden_duel1": lambda: jaden_duel(1), "jaden_loses": jaden_loses, "jaden_counts": jaden_counts, **{f"jaden_through{k}": lambda k=k: jaden_through(k) for k in range(8)}, **{f"leader{k}": lambda k=k: through(6, k) for k in range(1, 5)}, **{f"stand{i}": lambda i=i: stand(i) for i in range(4)}, "leader": leader, **{f"duel{i}": lambda i=i: duel(i) for i in range(len(HERE_))}, "again": again, "fewest": fewest, "shown": shown, "prizes": prizes,
         **{f"through{i}": lambda i=i: through(i, 0) for i in range(len(HERE_))}}
if __name__ == "__main__": T.main(__doc__, PARTS)
