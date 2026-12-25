#!/usr/bin/env python3
"""Plays the lifetime counters and milestones in an emulator (mGBA): what is counted in a duel, when it counts, what it pays, the save.

usage: test_progress.py <finished .gba> <saved game> [tests ...] [--pictures folder]        tests: see PARTS at the end
"""
import os, struct, tomllib
import test_wwe as T
from test_wwe import *
import test_economy as E, test_city as Q, test_converge as V
from test_economy import blk, stand, settle_down
from test_converge import Duel, STEP, name_of, on_field, in_pile, zone, phase, message, quiet, to, pile, HAND, DECK, GRAVE, cards, battle, learn, save, load
from test_others import hand, play, SET, SUMMON, ACTIVATE
from test_gods import named, computer_turn, reborn, god_summon, small, SLIFER

SPELLS, TRAPS, SUMMONS, TRIBUTES, FUSIONS, ATTACKS, DUELS, WINS, SPECIALS, RITUALS, FLIPS, GIVEN_UP = range(12)
NAMES = "spells traps summons tributes fusions attacks duels wins specials rituals flips given_up".split()
PROGRESS = tomllib.load(open(os.path.join(HERE, "progress.toml"), "rb")); LADDERS, DUEL = PROGRESS["ladder"], PROGRESS["duel"]
CD, SAVED = 0x0202DC00, 0x2400


def now(g): return {n: v for n, v in zip(NAMES, struct.unpack("<12H", g.read(CD + 4, 24))) if v}
def progress(g, chip=None):
    """What the save chip holds: the newer good copy. -> None if there is none"""
    q = chip or g.chip(); best = None
    for i in (0, 1):
        c = q[SAVED + 512 * i:SAVED + 512 * (i + 1)]
        if struct.unpack_from("<I", c)[0] != 0x47504757 or struct.unpack_from("<I", c, 508)[0] != total(c[:508]): continue
        if best is None or struct.unpack_from("<I", c, 4)[0] > struct.unpack_from("<I", best, 4)[0]: best = c
    if not best: return None
    c = best; t = struct.unpack_from("<16I", c, 44)
    return dict(total={n: v for n, v in zip(NAMES, t) if v}, promised={n: v for n, v in zip(NAMES, struct.unpack_from("<12H", c, 12)) if v}, earned=struct.unpack_from("<I", c, 108)[0],
                milestones=struct.unpack_from("<I", c, 112)[0], met=struct.unpack_from("<I", c, 116)[0], paid=list(c[120:120 + len(LADDERS)]), told=list(c[136:136 + len(LADDERS)]))
def total(b):
    h = 0x1505
    for c in b: h = h * 33 + c & 0xFFFFFFFF
    return h
def record(totals=(), earned=0, milestones=0, paid=(), told=None, counter=1):
    """A block as the save holds it."""
    c = bytearray(512); struct.pack_into("<IIHH", c, 0, 0x47504757, counter, 1, 0)
    for n, v in dict(totals).items(): struct.pack_into("<I", c, 44 + 4 * NAMES.index(n), v)
    struct.pack_into("<II", c, 108, earned, milestones); paid = list(paid); c[120:120 + len(paid)] = bytes(paid); told = paid if told is None else told; c[136:136 + len(told)] = bytes(told)
    struct.pack_into("<I", c, 508, total(c[:508])); return bytes(c)
def game(day=10, r=None, **k):
    x = bytearray(BASE_()); struct.pack_into("<H", x, 0x2150, day); struct.pack_into("<H", x, 0x215C, 0)
    chip = bytes(seal(x)[:0x21E0]).ljust(0x2300, b"\0") + block(**blk(**k)); return T.Game(chip=chip.ljust(SAVED, b"\0") + (r or b""))
def BASE_(): return T.BASE
def due(i, n): return sum(dp for at, dp in LADDERS[i]["steps"] if at <= n), sum(at <= n for at, _ in LADDERS[i]["steps"])


def counted(what, d, want):
    got = now(d.g); check(f"{what}: {', '.join(f'{v} {k}' for k, v in want.items()) or 'nothing'}", got == want, got)


def chosen(d, card, zones=(0, 1)):
    """Closes the messages, takes the card in a list, gives the monsters, until the card is on the field."""
    g = d.g; zones = list(zones)
    for _ in range(16):
        if card in on_field(g, 0)[:5]: return True
        if message(g): g.press("a", 60)
        elif g.u8(STEP) == 126 and not d.listed: d.listed = True; g.run(40); g.press("right", 16); g.press("a", 60)
        elif zones: z = next((z for z in zones if on_field(g, 0)[z]), 0); zones = zones[1:] + zones[:1]; to(g, 0, 0, z); g.press("a", 60)
        else: g.press("a", 60)
        g.shot()


def summons():
    d = Duel(later=True); learn(d); g = d.g; a, b, c = small(3); hi = cards(1, atk=2400, level=6)[0]; seven = cards(1, atk=2500, level=7)[0]
    d.case(hand=[a, 22]); play(d, 0, SUMMON); d.resolve(); counted("Normal Summon", d, dict(summons=1))
    d.case(hand=[a, 22]); play(d, 0, SET); d.resolve(); counted("a monster Set", d, {})
    d.case([a], hand=[hi, 22]); hand(d, 0, SUMMON); g.press("a", 60); to(g, 0, 0, 0); g.press("a", 60); g.press("a", 60); d.resolve(); g.run(200); counted("Tribute Summon, one Tribute", d, dict(summons=1, tributes=1)); g.shot()
    d.case([a, b], hand=[seven, 22]); d.listed = True; hand(d, 0, SUMMON); g.press("a", 60); g.shot()
    chosen(d, seven)
    d.resolve(); g.run(200); print("      ", on_field(g, 0)[:5]); counted("Tribute Summon, two Tributes", d, dict(summons=1, tributes=1)); g.shot()
    d.case([a], hand=[hi, 22]); hand(d, 0, SET); g.press("a", 60); to(g, 0, 0, 0); g.press("a", 60); g.press("a", 60); d.resolve(); g.run(200); counted("Set with a Tribute", d, {})
    d.case([a, b, c], hand=[SLIFER, 22]); god_summon(d); d.resolve(); g.run(150); counted("a God, three Tributes", d, dict(summons=1, tributes=1))
    d.case([-a], hand=[22]); to(g, 0, 0, 0); g.press("a", 60); g.shot(); m = g.u32(0x0201AB0C) >> 10 & 0xFFFF; print("       menu", hex(m)); flip = 8 if m & 8 else 2
    for _ in range(bin(m & flip - 1).count("1")): g.press("right", 16)
    g.press("a", 60); d.resolve(); g.run(200); counted("Flip Summon", d, dict(summons=1, flips=1)); g.shot(); print("      ", on_field(g, 0)[:2], g.u8(zone(0, 0) + 6))
    d.case(hand=[named("Monster Reborn")[0], 22], grave=[a]); reborn(d); g.run(200); counted("Monster Reborn", d, dict(spells=1, summons=1, specials=1))
    g.sheet("count_summons", 5)


def fusion():
    d = Duel(later=True); learn(d); g = d.g; a, b, f = named("Flame Manipulator")[0], named("Masaki the Legendary Swordsman")[0], named("Flame Swordsman")[0]; poly = named("Polymerization")[0]
    d.case([a, b], hand=[poly, 22], fusion=[f]); d.listed = False; ok = hand(d, 0, ACTIVATE); g.shot()
    chosen(d, f)
    d.resolve([(0, 0, 0), (0, 0, 1), (0, 0, 2)]); g.run(300); d.resolve(); g.shot()
    check("Polymerization brings the Fusion Monster", ok and f in on_field(g, 0)[:5], on_field(g, 0)); counted("Fusion Summon", d, dict(spells=1, summons=1, specials=1, fusions=1)); g.sheet("count_fusion", 6)


def spells():
    d = Duel(later=True); learn(d); g = d.g; w, w3 = cards(2, atk=1500, level=4)
    for c in ("Raigeki", "Pot of Greed", "Wasteland", "Swords of Revealing Light", "Messenger of Peace", "Axe of Despair", "Rush Recklessly"):
        d.case([w], [w3], hand=[named(c)[0], 22]); play(d, 0, ACTIVATE); g.run(300); d.resolve([(0, 0, 0)] * 2); g.run(100); counted(c, d, dict(spells=1))
    d.case([w], [w3], hand=[named("Raigeki")[0], 22]); play(d, 0, SET); g.run(60); counted("a Spell Set", d, {})
    d.case([w], [w3], my_spells=[-named("Raigeki")[0]], hand=[22]); from test_others import field_action; field_action(d, 0); g.run(300); d.resolve(); counted("  activated on the field", d, dict(spells=1))
    d.case([w], [w3], my_spells=[named("Messenger of Peace")[0]], hand=[22]); g.run(200); counted("a Continuous Spell that lies there", d, {})
    d.case([w], [w3], hand=[named("Raigeki")[0], 22], their_spells=[-named("Magic Jammer")[0]]); pile(g, 1, HAND, [23, 24]); g.write(zone(1, 5) + 0x91, [4]); play(d, 0, ACTIVATE); g.run(300); d.resolve(); g.run(100)
    counted("Raigeki, negated by the computer's Magic Jammer: it was activated", d, dict(spells=1)); check("  (it was negated)", w3 in on_field(g, 1)[:5], on_field(g, 1))


def answer(d, trap):
    """The computer's turn; the player's set Trap in the first zone is activated when the game asks."""
    g = d.g; g.press("b", 60)
    if message(g): g.press("down", 12)
    g.press("a", 60); there = False
    for t in range(300):
        there |= phase(g)[0] == 1
        if there and phase(g)[0] == 0: break
        if phase(g)[0] == 1 and trap in on_field(g, 0)[5:10]:
            if g.u8(V.CHAIN) & 1 and not message(g): to(g, 0, 5, 0)
            if g.u8(V.MENU) & 3: g.press("right", 12)
            g.press("a", 16)
        elif message(g): g.press("a", 12)
        else: g.run(12)
    g.run(60)


def traps():
    """The player's Trap in the computer's turn; the computer's cards do not count."""
    d = Duel(later=True); learn(d); g = d.g; w = cards(1, atk=1500, level=4)[0]; big = cards(1, atk=2400)[0]
    for trap in ("Trap Hole", "Mirror Force"):
        d.case([w] if trap == "Mirror Force" else [], [big] if trap == "Mirror Force" else [], my_spells=[-named(trap)[0]], hand=[22]); g.write(zone(0, 5) + 0x91, [4]); pile(g, 1, HAND, [big if 0 else w]); pile(g, 1, DECK, [24] * 20); answer(d, named(trap)[0]); g.shot()
        got = now(g); check(f"{trap} of the player in the computer's turn: one Trap, none of the computer's Summons or attacks", got == dict(traps=1) and named(trap)[0] in in_pile(g, 0, GRAVE), (got, on_field(g, 0), in_pile(g, 0, GRAVE)))
    d.case([], [big], hand=[22]); pile(g, 1, HAND, [named("Fissure")[0], w]); pile(g, 1, DECK, [24] * 20); computer_turn(d); counted("the computer Summons, casts and attacks", d, {})
    g.sheet("count_traps", 4)


def attacks():
    d = Duel(later=True); learn(d); g = d.g; a, b = cards(2, atk=1500, level=4); s = small(1)[0]
    d.case([a, b], [s], hand=[22]); battle(d, 0, 0); counted("an attack at a monster", d, dict(attacks=1)); battle(d, 1, None); counted("  and a direct one", d, dict(attacks=2))
    d.case([a], [], hand=[22], their_spells=[-named("Mirror Force")[0]]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, None); g.run(200); d.resolve(); counted("an attack that Mirror Force ends: it was declared", d, dict(attacks=1))
    check("  (it did not reach)", g.u16(SIDE(1)) == 8000 and a not in on_field(g, 0)[:5], (g.u16(SIDE(1)), on_field(g, 0)))


def boss(r=None, how="won", **k):
    g = game(3, r, pending=1, called=1, **k); g.overview(); g.item(2); return g


def ends():
    """Results of our own duels: a boss. Then the same on the map, where the game saves later."""
    for how in ("won", "lost", "drawn"):
        g = boss(); g.to_duel(); g.write(CD + 4, struct.pack("<6H", 3, 2, 4, 1, 0, 5)); before = g.block()["dp"]; g.end(how); settle_down(g); g.run(60); p, b = progress(g), g.block()
        want = {k: v for k, v in dict(spells=3, traps=2, summons=4, tributes=1, attacks=5, duels=1, wins=int(how == "won")).items() if v}
        pay = DUEL + due(4, 1)[0]; reward = 750 if how == "won" else 0
        check(f"a boss, {how}: all actions count, the duel once", p and p["total"] == want and not p["promised"], p); check(f"  {DUEL} DP for the duel and the first Tribute Summon's {due(4, 1)[0]}", b["dp"] == reward + pay == b["taken"] + reward and p["earned"] == pay, (b["dp"], p))
        c = g.chip(); h = T.Game(chip=c); h.map(); h.run(60); check("  switched off and on: the same", progress(h)["total"] == want and h.block()["dp"] == b["dp"], (progress(h), h.block()["dp"]))
    g.sheet("count_ends", 5)


def surrender():
    g = boss(); g.to_duel(); g.write(CD + 4, struct.pack("<6H", 9, 9, 9, 9, 9, 9)); g.until(lambda: phase(g) == (0, 2), "a", 60, 25); g.run(60)
    g.press("up", 20)
    for _ in range(5): g.press("right", 20)
    for _ in range(3): g.press("a", 90); g.shot()
    g.run(200); settle_down(g); g.run(60); p, b = progress(g), g.block(); check("given up: no DP, no duel, no action counts; the day is over", p and p["total"] == dict(given_up=1) and p["earned"] == 0 == b["dp"] and g.day() == 4, (p, b["dp"], g.day())); g.sheet("count_surrender", 4)


def off():
    """Switched off in a duel: nothing counts."""
    g = boss(); g.to_duel(); g.write(CD + 4, struct.pack("<6H", 9, 9, 9, 9, 9, 9)); h = T.Game(chip=g.chip()); h.map(); h.run(60); p = progress(h); check("switched off in the duel: nothing counts", not p or p["total"] == {} and p["earned"] == 0, p)
    h.overview(); h.item(2); h.end("won"); settle_down(h); p = progress(h); check("  the duel played again counts once", p["total"] == dict(duels=1, wins=1), p)


def ordinary_duel():
    """A duel on the map: promised until the game has saved the day."""
    for how in ("won", "lost"):
        g = game(3); g.map(); chips = []; T.ordinary(g, how); g.write(CD + 4, struct.pack("<2H", 5, 1))
        for i in range(400):
            c = g.chip(); 
            if not chips or c != chips[-1][0]: chips.append((c, i))
            if g.mode() in ("map", "day") and g.u8(0x030048B8) == 3 and g.day() == 4: break
            g.press("b" if i % 7 > 3 else "a", 10)
        g.map(); g.run(90); p, b = progress(g), g.block(); dp = b["dp"]; check(f"an ordinary duel, {how}: counted once the day is over", p["total"].get("duels") == 1 and p["total"].get("spells") == 5 and not p["promised"], p)
        bad = []
        for c, i in chips + [(g.chip(), 999)]:
            h = T.Game(chip=c); h.map(); h.run(90); q, e = progress(h), h.block(); n = (q or {"total": {}})["total"].get("duels", 0)
            if n != h.day() - 3 or (e["dp"] != 0) != (h.day() == 4) or h.day() == 4 and e["dp"] != dp: bad.append((i, h.day(), n, e["dp"]))
        check(f"  switched off at each of {len(chips) + 1} states of the save: a saved day has its count and its DP, an unsaved one neither", not bad, bad[:4])


def boss_with(l, i, start, plus):
    """The calculation without a duel played for each: totals are put into memory in front of the duel's end."""
    g = STATE.get("g")
    if not g: g = STATE["g"] = boss(record()); g.to_duel(); STATE["p"] = save(g)
    load(g, STATE["p"]); g.run(2); PG = 0x0202DA00; k = NAMES.index(l["count"])
    r = record({l["count"]: start}, 0, 0, [0] * i + [due(i, start)[1]], counter=50); C.memmove(g.chip_at + SAVED, r, 512); C.memmove(g.chip_at + SAVED + 512, bytes(512), 512); g.write(PG, r)
    g.write(CD + 4, bytes(24)); g.write(CD + 4 + 2 * k, struct.pack("<H", plus)); g.write(SIDE(1), b"\0\0"); g.until(lambda: g.u32(PG + 4) > 50, "a", 300, 10); g.run(10)
    return progress(g), g.block()
STATE = {}


def news():
    """The page that tells of a milestone comes once; the records show where the player stands."""
    g = boss(record(dict(spells=39, traps=4, duels=9, attacks=700), 0, 0, [6, 0, 0, 0, 0, 6, 1])); g.to_duel(); g.write(CD + 4, struct.pack("<3H", 12, 1, 4)); g.end("lost"); ok = g.until(lambda: g.on(P_NEWS), "a", 80, 20); g.run(30); g.shot()
    p = progress(g); want = 200 + 250 + 25 + 75; check("the page comes, with 40 and 50 Spells, 5 Traps, 10 duels", ok and p["paid"] == [8, 1, 0, 0, 0, 6, 2] and p["milestones"] == want and g.block()["dp"] == want + DUEL, (ok, p, g.block()["dp"]))
    c = g.chip(); g.press("a", 60); g.map(); g.run(60); g.shot(); check("  A: seen, back to the map", progress(g)["told"] == p["paid"], progress(g)); h = T.Game(chip=g.chip()); h.run(200); check("  not again", h.page() != P_NEWS and h.map() and h.block()["dp"] == want + DUEL)
    h = T.Game(chip=c); ok = h.until(lambda: h.on(P_NEWS), "", 60, 10); h.press("a", 60); h.map(); h.run(60); check("  switched off on the page: shown again, not paid again", ok and h.block()["dp"] == want + DUEL and progress(h)["earned"] == want + DUEL, (ok, h.block()["dp"]))
    g = h; Q.page(g, P_CITY); g.shot(); g.press("up", 20); g.shot(); g.press("a", 60); ok = g.until(lambda: g.on(P_RECORDS), "", 20); g.shot(); check("Battle City, Duelist Records", ok); g.press("b", 60); check("  B leads back to its line", g.until(lambda: g.on(P_CITY), "", 20) and g.u8(CURSOR) == 8, g.u8(CURSOR))
    g = game(3, record({n: 0 for n in NAMES})); g.map(); Q.page(g, P_CITY); g.press("up", 20); g.press("a", 90); g.shot(); g.sheet("progress_pages", 4)


def saves():
    """Older saves, a damaged copy, the DP handed over after an interruption."""
    g = T.Game(10, blk=blk(dp=777, victories=5)); g.map(); g.run(60); b = g.block(); check("a save without counters: nothing changes, nothing is paid", b["dp"] == 777 and b["victories"] == 5 and b["taken"] == 0, b)
    good, newer = record(dict(spells=7), 50, 50, [1], counter=4), record(dict(spells=9), 50, 50, [1], counter=5)
    def two(a, c, **k): x = bytearray(T.BASE); struct.pack_into("<H", x, 0x2150, 10); struct.pack_into("<H", x, 0x215C, 0); return T.Game(chip=(bytes(seal(x)[:0x21E0]).ljust(0x2300, b"\0") + block(**blk(**k))).ljust(SAVED, b"\0") + a + c)
    broken = newer[:50] + b"\x55" + newer[51:]
    for name, a, c, want in (("the newer copy counts, first", newer, good, 9), ("  second", good, newer, 9), ("damaged newer copy: the other one, first", broken, good, 7), ("  second", good, broken, 7)):
        g = two(a, c, taken=50); g.map(); g.run(30); n = g.u32(0x0202DA00 + 44); check(name, n == want, n)
    g = two(broken, broken, dp=300, taken=50); g.map(); g.run(30); check("both damaged: counting begins anew, no DP are lost or paid twice", g.u32(0x0202DA00 + 44) == 0 and g.block()["dp"] == 300 and g.u32(0x0202DA00 + 108) == 50)
    g = two(record(dict(spells=5), 70, 50, [1], counter=4), bytes(512), dp=100, taken=20); g.map(); g.run(60); b = g.block(); check("earned 70, handed over 20: the missing 50 come once", b["dp"] == 150 and b["taken"] == 70, b)
    h = T.Game(chip=g.chip()); h.map(); h.run(60); check("  and not again", h.block()["dp"] == 150)


def match():
    """Best of three: the Saturday tournament counts each duel, a raid and a limitation test too."""
    g, got = E.tournament(6, 0, 1); g.map(); g.run(90); p = progress(g); check("Saturday tournament won, two duels: both count", p["total"].get("duels") == 2 and p["earned"] == 2 * DUEL and got[0][1] == 2, (p, got))
    for won in (True, False):
        g = T.Game(10, blk=blk(dp=0)); g.map(); E.started(g, 42, won); g.map(); g.run(90); p = progress(g); check(f"limitation test {'won' if won else 'lost'}: one duel", p["total"].get("duels") == 1 and p["total"].get("wins", 0) == won, p)


def under():
    """Underground, the Grand Championship, a quest."""
    import test_quests as Z
    g = Z.game(quest=(1, 0, 0)); Z.meet(g, 0, 1); g.press("a", 60); g.end("lost"); settle_down(g); g.run(60); p = progress(g); check("a quest's duel, lost: counted, 20 DP", p["total"] == dict(duels=1) and g.block()["dp"] == DUEL, (p, g.block()["dp"]))


PARTS = dict(summons=summons, fusion=fusion, spells=spells, traps=traps, attacks=attacks, ends=ends, surrender=surrender, off=off, ordinary=ordinary_duel, news=news, saves=saves, match=match, under=under)
for _i, _l in enumerate(LADDERS): PARTS["ladder_" + _l["count"]] = lambda i=_i: one_ladder(i)
def one_ladder(i):
    bad = []; l = LADDERS[i]; name = l["count"]
    for k, (at, dp) in enumerate(l["steps"]):
        for start, plus in ([(at - 2, 0), (at - 1, 0)] if name == "duels" else [(at - 1, 0), (at - 1, 1)]):
            p, b = boss_with(l, i, start, plus); reach = start + (1 if name == "duels" else plus); pay = due(i, reach)[0] - due(i, start)[0]
            others = 0
            if p["paid"][i] != due(i, reach)[1] or p["milestones"] != pay or p["earned"] != pay + DUEL or p["total"].get(name, 0) != reach: bad.append((at, start, plus, p, pay))
    p, b = boss_with(l, i, 0, 0 if name == "duels" else l["steps"][-1][0])
    if name != "duels" and p["milestones"] != due(i, 10 ** 6)[0]: bad.append(("all at once", p))
    p, b = boss_with(l, i, l["steps"][-1][0], 1)
    if p["milestones"]: bad.append(("past the last", p))
    check(f"{l['name']}: {len(l['steps'])} thresholds, one short and reached; all at once; past the last one", not bad, bad[:2])

if __name__ == "__main__":
    a = sys.argv[1:]
    if "--pictures" in a: i = a.index("--pictures"); T.FOLDER = a[i + 1]; del a[i:i + 2]
    T.ROM = open(a[0], "rb").read(); T.BASE = open(a[1], "rb").read()[:0x21E0]
    for n in a[2:] or PARTS: print(n); Game.pictures = []; PARTS[n]()
    print("all passed" if not failed else f"{len(failed)} failed")
    sys.exit(bool(failed))
