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

T.NET = False
SPELLS, TRAPS, SUMMONS, TRIBUTES, FUSIONS, ATTACKS, DUELS, WINS, SPECIALS, RITUALS, FLIPS, GIVEN_UP, STRONG, TOURNAMENTS, DESTROYED = range(15)
NAMES = "spells traps summons tributes fusions attacks duels wins specials rituals flips given_up strong tournaments destroyed".split()
PROGRESS = tomllib.load(open(os.path.join(HERE, "progress.toml"), "rb")); LADDERS, DUEL = PROGRESS["ladder"], PROGRESS["duel"]
CD, SAVED, PG = 0x0202DC00, 0x2400, 0x0202DA00
FEATS, TITLES = PROGRESS["feat"], PROGRESS["title"]


def now(g): return {n: v for n, v in zip(NAMES, struct.unpack("<15H", g.read(CD + 4, 30))) if v}
def named_(v): return {n: x for n, x in zip(NAMES, v) if x}
def progress(g, chip=None):
    """What the save chip holds: the newer good copy. -> None if there is none"""
    p = g.progress(chip)
    if p: n = len(LADDERS); p.update(total=named_(p["total"]), promised=named_(p["promised"]), paid=list(p["paid"]), told=list(p["told"]), ladders=list(p["paid"][:n]), ladders_told=list(p["told"][:n]))
    return p
def record(totals=(), earned=0, milestones=0, paid=(), told=None, counter=1, open_=False, **more):
    """A block as the save holds it. The seven ladders are as told, all else has nothing left to pay - or everything, if open_."""
    n = len(LADDERS); paid = list(paid) + [0] * (n - len(paid)) if len(paid) <= n else list(paid); told = paid if told is None else list(told) + [0] * (n - len(told))
    q = dict(T.NOTHING_LEFT) if not open_ else {}
    rest = [0 if open_ else 255] * 64
    q.update(total=[dict(totals).get(k, 0) for k in NAMES] + [0] * (16 - len(NAMES)), earned=earned, milestones=milestones, paid=(paid + rest)[:64], told=(told + rest)[:64], counter=counter); q.update(more)
    return T.record(**q)
def game(day=10, r=None, **k): return T.Game(day, blk=blk(**k), more=record() if r is None else r)
def BASE_(): return T.BASE
def due(i, n): return sum(dp for at, dp in LADDERS[i]["steps"] if at <= n), sum(at <= n for at, _ in LADDERS[i]["steps"])


def counted(what, d, want):
    got = now(d.g)
    if "destroyed" not in want: got.pop("destroyed", None)          # counted since the feats, checked with them
    check(f"{what}: {', '.join(f'{v} {k}' for k, v in want.items()) or 'nothing'}", got == want, got)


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
        got = now(g); got.pop("destroyed", None); check(f"{trap} of the player in the computer's turn: one Trap, none of the computer's Summons or attacks", got == dict(traps=1) and named(trap)[0] in in_pile(g, 0, GRAVE), (got, on_field(g, 0), in_pile(g, 0, GRAVE)))
    d.case([], [big], hand=[22]); pile(g, 1, HAND, [named("Fissure")[0], w]); pile(g, 1, DECK, [24] * 20); computer_turn(d); counted("the computer Summons, casts and attacks", d, {})
    g.sheet("count_traps", 4)


def attacks():
    d = Duel(later=True); learn(d); g = d.g; a, b = cards(2, atk=1500, level=4); s = small(1)[0]
    d.case([a, b], [s], hand=[22]); battle(d, 0, 0); counted("an attack at a monster", d, dict(attacks=1)); battle(d, 1, None); counted("  and a direct one", d, dict(attacks=2))
    d.case([a], [], hand=[22], their_spells=[-named("Mirror Force")[0]]); g.write(zone(1, 5) + 0x91, [4]); battle(d, 0, None); g.run(200); d.resolve(); counted("an attack that Mirror Force ends: it was declared", d, dict(attacks=1))
    check("  (it did not reach)", g.u16(SIDE(1)) == 8000 and a not in on_field(g, 0)[:5], (g.u16(SIDE(1)), on_field(g, 0)))


def at_line(g, n):
    for _ in range(20):
        if g.u8(T.CURSOR) == n: break
        g.press("down" if g.u8(T.CURSOR) < n else "up", 12)


def boss(r=None, how="won", **k):
    g = game(3, r, pending=1, called=1, **k); g.overview(); g.item(2); return g


def ends():
    """Results of our own duels: a boss. Then the same on the map, where the game saves later."""
    for how in ("won", "lost", "drawn"):
        g = boss(); g.to_duel(); g.write(CD + 4, struct.pack("<6H", 3, 2, 4, 1, 0, 5)); before = g.block()["dp"]; g.end(how); settle_down(g); g.run(60); p, b = progress(g), g.block()
        want = {k: v for k, v in dict(spells=3, traps=2, summons=4, tributes=1, attacks=5, duels=1, wins=int(how == "won"), strong=int(how == "won")).items() if v}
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
    h.overview(); h.item(2); h.end("won"); settle_down(h); p = progress(h); check("  the duel played again counts once", p["total"] == dict(duels=1, wins=1, strong=1), p)


def ordinary_duel():
    """A duel on the map: promised until the game has saved the day."""
    for how in ("won", "lost"):
        g = game(3); g.map(); chips = []; g.until(lambda: g.u8(0x030048B8) == 0x1C and g.u8(0x03004898) >= 1, "a", 60, 30); g.to_duel(); g.write(CD + 4, struct.pack("<2H", 5, 1)); g.end(how)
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
    load(g, STATE["p"]); g.run(2); k = NAMES.index(l["count"])
    r = record({l["count"]: start}, 0, 0, [0] * i + [due(i, start)[1]], counter=50); C.memmove(g.chip_at + SAVED, r, 512); C.memmove(g.chip_at + SAVED + 512, bytes(512), 512); g.write(PG, r)
    g.write(CD + 4, bytes(24)); g.write(CD + 4 + 2 * k, struct.pack("<H", plus)); g.write(SIDE(1), b"\0\0"); g.until(lambda: g.u32(PG + 4) > 50, "a", 300, 10); g.run(60)
    return progress(g), g.block()
STATE = {}


DRAGONS = 1
def tracks():
    """(name, steps [(at, DP, pack name)], test of a card) for every track of the collection, from the ROM's own tables."""
    at = lambda a: a - 0x08000000; R = T.ROM; u32 = lambda a: struct.unpack_from("<I", R, at(a))[0]; string = lambda a: R[at(a):].split(b"\0")[0].decode("latin1") if False else R[at(a):at(a) + 80].split(b"\0")[0].decode("latin1")
    q = progression(); out = []
    packs = [string(u32(q["pack"] + 12 * i)) for i in range(q["packs"])]
    for i in range(q["tracks"]):
        name, step, cards_, n, kind, what, _ = struct.unpack_from("<3I4B", R, at(q["track"] + 16 * i))
        steps = [struct.unpack_from("<3H", R, at(step + 6 * k)) for k in range(n)]
        out.append((string(name), [(a, d, packs[p - 1] if p else None) for a, d, p in steps], kind, what, cards_))
    return out
def progression():
    R = T.ROM; u32 = lambda a: struct.unpack_from("<I", R, a - 0x08000000)[0]
    for a in range(0xBD0000, 0xC00000, 4):                          # the only place with these numbers in a row
        if struct.unpack_from("<6B", R, a + 24)[1:4] == (len(LADDERS), len(FEATS), len(TITLES)) and struct.unpack_from("<H", R, a + 30)[0] == DUEL and struct.unpack_from("<8H", R, a + 32) == tuple(PROGRESS["xp"][k] for k in "duel win strong challenge major tournament boss quest".split()):
            v = struct.unpack_from("<6I6B", R, a); return dict(zip("track feat title pack pool common tracks ladders feats titles packs strength".split(), v))
def held(g, chip=None):
    """The save's different cards: all, by Attribute, by Type; Python's own count."""
    q = chip or g.chip(); pool = progression()["pool"] - 0x08000000; n = 0; a = [0] * 8; t = [0] * 32; own = set()
    for i in range(1, 1160):
        if not struct.unpack_from("<H", q, 8 + 4 * i)[0]: continue
        w = struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * i)[0]; n += 1; own.add(i)
        if (w >> 20 & 31) <= 20 and T.ROM[pool + i // 8] >> i % 8 & 1: a[w >> 29] += 1; t[w >> 20 & 31] += 1
    return n, a, t, own
def reached(g):
    n, a, t, own = held(g); out = []
    for name, steps, kind, what, l in tracks():
        if kind < 2: out.append(None); continue
        v = n if kind == 2 else a[what] if kind == 3 else t[what] if kind == 4 else None
        if v is None: v = sum(c in own for c in cards_at(l))
        out.append([x for x in steps if x[0] <= v])
    return out
def cards_at(l):
    out = []; l -= 0x08000000
    while T.ROM[l] | T.ROM[l + 1]: out.append(struct.unpack_from("<H", T.ROM, l)[0]); l += 2
    return out
def collection_worth(g): return sum(x[1] for r in reached(g) if r for x in r)


def news():
    """The page that tells of a milestone comes once; the records show where the player stands."""
    g = boss(record(dict(spells=39, traps=4, duels=9, attacks=700), 0, 0, [6, 0, 0, 0, 0, 6, 1])); g.to_duel(); g.write(CD + 4, struct.pack("<3H", 12, 1, 4)); g.end("lost"); ok = g.until(lambda: g.on(P_NEWS), "a", 80, 20); g.run(30); g.shot()
    p = progress(g); want = 200 + 250 + 25 + 75; check("the page comes, with 40 and 50 Spells, 5 Traps, 10 duels", ok and p["ladders"] == [8, 1, 0, 0, 0, 6, 2] and p["milestones"] == want and g.block()["dp"] == want + DUEL, (ok, p, g.block()["dp"]))
    c = g.chip(); g.press("a", 60); g.map(); g.run(60); g.shot(); check("  A: seen, back to the map", progress(g)["ladders_told"] == p["ladders"], progress(g)); h = T.Game(chip=g.chip()); h.run(200); check("  not again", h.page() != P_NEWS and h.map() and h.block()["dp"] == want + DUEL)
    h = T.Game(chip=c); ok = h.until(lambda: h.on(P_NEWS), "", 60, 10); h.press("a", 60); h.map(); h.run(60); check("  switched off on the page: shown again, not paid again", ok and h.block()["dp"] == want + DUEL and progress(h)["earned"] == want + DUEL, (ok, h.block()["dp"]))
    g = h; Q.page(g, P_CITY); g.shot(); at_line(g, 9); g.shot(); g.press("a", 60); g.press("up", 12); g.press("a", 60); ok = g.until(lambda: g.on(P_RECORDS), "", 20); g.shot(); check("Battle City, Duelist Profile, Duelist Records", ok); g.press("b", 60); g.press("b", 60); check("  B leads back to its line", g.until(lambda: g.on(P_CITY), "", 20) and g.u8(CURSOR) == 9, g.u8(CURSOR))
    g = game(3, record({n: 0 for n in NAMES})); g.map(); Q.page(g, P_CITY); at_line(g, 9); g.press("a", 90); g.shot(); g.sheet("progress_pages", 4)


def saves():
    """Older saves, a damaged copy, the DP handed over after an interruption."""
    more_cards = lambda x: [struct.pack_into("<I", x, 8 + 4 * i, 1) for i in range(1, 160)]; g = T.Game(10, blk=blk(dp=777, victories=5), more=b"", change=more_cards); g.until(lambda: g.page() == P_NEWS, "", 60, 10); g.run(20); b, p = g.block(), progress(g); check("a save of before: only what its cards are worth comes, once", b["dp"] - 777 == p["earned"] == b["taken"] and b["victories"] == 5 and not p["total"] and p["milestones"] == p["earned"] == collection_worth(g), (b, p, collection_worth(g)))
    h = T.Game(chip=g.chip()); h.map(); h.run(60); check("  and not again", h.block()["dp"] == b["dp"])
    good, newer = record(dict(spells=7), 50, 50, [1], counter=4), record(dict(spells=9), 50, 50, [1], counter=5)
    def two(a, c, **k): x = bytearray(T.BASE); [struct.pack_into("<I", x, 8 + 4 * i, 1) for i in range(1, 160)] if k.get("beaten") else 0; struct.pack_into("<H", x, 0x2150, 10); struct.pack_into("<H", x, 0x215C, 0); return T.Game(chip=(bytes(seal(x)[:0x21E0]).ljust(0x2300, b"\0") + block(**blk(**k))).ljust(SAVED, b"\0") + a + c)
    broken = newer[:50] + b"\x55" + newer[51:]
    for name, a, c, want in (("the newer copy counts, first", newer, good, 9), ("  second", good, newer, 9), ("damaged newer copy: the other one, first", broken, good, 7), ("  second", good, broken, 7)):
        g = two(a, c, taken=50); g.map(); g.run(30); n = g.u32(PG + 48); check(name, n == want, n)
    g = two(broken, broken, dp=300, taken=50, beaten=7, titles=1); g.map(); g.run(30); p = progress(g); check("  nothing that is reached is paid again, nothing is announced", p["quiet"] == 0 and p["paid"] == p["told"] and p["paid"][8] and p["xp"] == 0 and p["bosses"] == 3, p); check("both damaged: counting begins anew, no DP are lost or paid twice", g.u32(PG + 48) == 0 and g.block()["dp"] == 300 and g.u32(PG + 112) == 50)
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


def level_of(xp):
    n = 1
    while n < 100 and xp >= 20 + 2 * n: xp -= 20 + 2 * n; n += 1
    return n
XP_OF = lambda n: sum(20 + 2 * k for k in range(1, n))              # needed for level n
NO_LEVELS = dict(xp=0, paid=[0] * 7 + [0] + [255] * 56, told=[0] * 7 + [0] + [255] * 56)


def levels():
    """XP of each kind of duel; every reward of the levels at its boundary; the highest level."""
    for how, want in (("won", 35), ("lost", 10), ("drawn", 10)):
        g = boss(record(**NO_LEVELS), how); g.to_duel(); g.end(how); settle_down(g); g.run(30); p = progress(g); check(f"a boss, {how}: {want} XP", p["xp"] == want, p["xp"])
    g = boss(record(**{**NO_LEVELS, "bosses": 0})); g.to_duel(); g.end("won"); settle_down(g); g.run(30); p = progress(g); check("a boss beaten for the first time: 100 more", p["xp"] == 135 and p["bosses"] == 1 and level_of(135) == 6 and p["paid"][7] == 1, p); g.shot()
    steps = PROGRESS["level"]["steps"]; bad = []
    for k, (at, dp, *pack) in enumerate(steps):
        for short in (1, 0):
            p, b = duel_with(xp=XP_OF(at) - 35 - short, paid=[255] * 7 + [k] + [255] * 56); q = 0 if short else 1
            if p["paid"][7] != k + q or p["milestones"] != dp * q or p["packs"] != (len(pack) if q else 0) or level_of(p["xp"]) != at - short: bad.append((at, short, p["paid"][7], p["milestones"], p["packs"], p["xp"]))
    check(f"{len(steps)} level rewards, one XP short and reached", not bad, bad[:3])
    p, b = duel_with(xp=XP_OF(100) - 1, paid=[255] * 7 + [15] + [255] * 56); check("level 100", p["paid"][7] == 16 and level_of(p["xp"]) == 100, p["xp"])
    p, b = duel_with(xp=999990, paid=[255] * 7 + [16] + [255] * 56); check("  XP go no further than 999,999, nothing more is paid", p["xp"] == 999999 and p["milestones"] == 0 and b["dp"] == 750 + DUEL, (p["xp"], b["dp"]))
    g.sheet("levels", 4)


def duel_with(more=None, own=None, foe=0, counts={}, cd=(), piles=(), boss_=0, win=True, **values):
    """A boss's duel that ends now, with these values in the save and in memory. The part before is played once."""
    g = STATE.get("g2")
    if not g: g = STATE["g2"] = boss(record()); g.to_duel(); STATE["p2"] = save(g)
    load(g, STATE["p2"]); g.run(2)
    r = T.record(**{**T.NOTHING_LEFT, "counter": 50, "task_week": (g.day() - 1) // 7 + 1, "tasks": 7, **values}); C.memmove(g.chip_at + SAVED, r, 512); C.memmove(g.chip_at + SAVED + 512, bytes(512), 512); g.write(PG, r)
    c = bytearray(g.read(CD, 86)); c[4:36] = bytes(32)
    for k, v in counts.items(): struct.pack_into("<H", c, 4 + 2 * NAMES.index(k), v)
    for at, f, v in cd: struct.pack_into("<" + f, c, at, v)
    g.write(CD, c)
    for a, v in piles: g.write(a, v)
    if own: g.write(SIDE(0), struct.pack("<H", own))
    g.write(SIDE(1 if win else 0), b"\0\0"); g.until(lambda: g.u32(PG + 4) > 50, "a", 300, 10); g.run(60)
    return progress(g), g.block()


F = {f["name"]: i for i, f in enumerate(FEATS)}
LOST, BATTLE_, LOW, HITTER, MANY, DECK_ = (71, "B"), (76, "I"), (80, "H"), (82, "H"), (84, "B"), (85, "B")
TURN = 0x0201AAF0
def feat(name, yes, no):
    i = F[name]; f = FEATS[i]; open_ = T.ALL & ~(1 << i); dp = f["dp"]; xp = PROGRESS["xp"]["major" if f.get("hidden") or f["tier"] == "Gold" else "challenge"]
    p, b = duel_with(feats=open_, xp=5000, **yes); ok = p["feats"] == T.ALL and p["milestones"] == dp and p["earned"] == dp + DUEL and p["xp"] == 5035 + xp
    q, _ = duel_with(feats=open_, xp=5000, **no); no_ = q["feats"] == open_ and q["milestones"] == 0
    r, _ = duel_with(xp=5000, **yes); once = r["milestones"] == 0 and r["xp"] == 5035
    l, _ = duel_with(feats=open_, xp=5000, **yes, win=False); lost = l["feats"] == open_ and l["milestones"] == 0
    check(f"{name}: done {dp} DP and {xp} XP; just missed: nothing; a second time: nothing; duel lost: nothing", ok and no_ and once and lost, (ok, no_, once, lost, hex(p["feats"]), p["milestones"], p["xp"], hex(q["feats"])))
def did(**k): return dict(counts=k)
def feats_1():
    s = 1; feat("Last Stand", dict(own=1000), dict(own=1001)); feat("Untouchable", dict(cd=[(*LOST, 0)]), dict(cd=[(*LOST, 1)])); feat("Comeback King", dict(cd=[(*LOW, 999)]), dict(cd=[(*LOW, 1000)]))
    feat("Heavy Hitter", dict(cd=[(*BATTLE_, 4000)]), dict(cd=[(*BATTLE_, 3999)])); feat("Monster Breaker", did(destroyed=5), did(destroyed=4)); feat("Fusion Frenzy", did(fusions=3), did(fusions=2)); feat("Tribute Master", did(tributes=3), did(tributes=2))
    feat("Special Delivery", did(specials=5), did(specials=4))
def feats_2():
    feat("One-Monster Victory", dict(cd=[(*BATTLE_, 100), (*MANY, 0)]), dict(cd=[(*BATTLE_, 100), (*MANY, 1)])); feat("One-Monster Victory", dict(cd=[(*BATTLE_, 100)]), dict(cd=[(*BATTLE_, 0)]))
    feat("Spellbound", did(summons=3, specials=2, flips=1), did(summons=4, specials=2, flips=1)); feat("Spellbound", did(), did(summons=1, tributes=1)); feat("Trap Tactician", did(traps=3), did(traps=2))
    feat("Empty Hand", dict(piles=[(SIDE(0) + 2, [0])]), dict(piles=[(SIDE(0) + 2, [1])]))
    for name, b in (("Pure Monsters", 1), ("Monster Horde", 2), ("Common Ground", 4), ("One Element", 8), ("One Tribe", 16)): feat(name, dict(cd=[(*DECK_, b)]), dict(cd=[(*DECK_, 31 & ~b)]))
def feats_3():
    feat("The Impossible Comeback", dict(cd=[(*LOW, 100)]), dict(cd=[(*LOW, 101)])); feat("No Magic Needed", did(), did(spells=1)); feat("No Traps Needed", did(), did(traps=1))
    feat("The Long Game", dict(piles=[(TURN, struct.pack("<H", 29))]), dict(piles=[(TURN, struct.pack("<H", 28))]))
    feat("Perfect Summoner", did(summons=4, tributes=1, flips=1, specials=1), did(summons=3, tributes=1, flips=1, specials=1)); feat("Perfect Summoner", did(summons=4, tributes=1, flips=1, specials=1), did(summons=4, tributes=1, specials=1))
    feat("The Last Card", dict(piles=[(SIDE(0) + 3, [1])]), dict(piles=[(SIDE(0) + 3, [2])]))


def fields(g): c = g.read(CD, 88); return dict(lost=c[71], battle=struct.unpack_from("<I", c, 76)[0], low=struct.unpack_from("<H", c, 80)[0], many=c[84])
def seen():
    """The same facts, watched in duels that are really played."""
    d = Duel(later=True); learn(d); g = d.g; case = d.case
    def fresh(*l, **k): case(*l, **k); g.write(CD + 71, [0]); g.write(CD + 80, b"\xff\xff"); return g
    d.case = fresh; a, b = cards(2, atk=1500, level=4); s = small(1)[0]; big = cards(1, atk=2400)[0]
    d.case([a, b], [s], hand=[22]); battle(d, 0, 0); hurt = 8000 - g.u16(SIDE(1)); f, k = fields(g), now(g); check("an attack at a weaker monster: its damage, one monster destroyed", hurt and f["battle"] == hurt and not f["many"] and not f["lost"] and k.get("destroyed") == 1, (f, k, hurt))
    battle(d, 1, None); f = fields(g); check("  another one attacks directly: both sums, and no longer one monster alone", f["battle"] == 8000 - g.u16(SIDE(1)) and f["many"] == 1, f)
    d.case([a], [], hand=[22]); battle(d, 0, None); f = fields(g); check("a direct attack", f["battle"] == 8000 - g.u16(SIDE(1)) > 0 and not f["many"], f)
    d.case([a], [big], hand=[22]); battle(d, 0, 0); g.run(60); f, k = fields(g), now(g); check("an attack at a stronger one: Life Points lost, no damage dealt, nothing destroyed", f["lost"] and not f["battle"] and "destroyed" not in k, (f, k))
    d.case([a], [s, big], hand=[named("Raigeki")[0], 22]); play(d, 0, ACTIVATE); g.run(300); d.resolve(); k = now(g); check("Raigeki destroys two", k.get("destroyed") == 2, k)
    d.case([a], [], hand=[named("Hinotama")[0], 22]); play(d, 0, ACTIVATE); g.run(300); d.resolve(); f = fields(g); check("Hinotama: no battle damage, no own loss", g.u16(SIDE(1)) < 8000 and not f["battle"] and not f["lost"], (f, g.u16(SIDE(1))))
    d.case([], [big], hand=[22]); g.write(SIDE(0), struct.pack("<H", 8000)); pile(g, 1, HAND, [24]); pile(g, 1, DECK, [24] * 20); computer_turn(d); g.run(60); f, left = fields(g), g.u16(SIDE(0)); check("the computer attacks: Life Points lost, the lowest are remembered", f["lost"] and f["low"] == left < 8000 and not f["battle"], (f, left))
    d.case([a], [], hand=[22]); pile(g, 1, HAND, [24]); g.write(zone(0, 0) + 0x91, [4]); g.sheet("feats_seen", 4)


def deck():
    """What the deck fits is found out when the duel begins."""
    def change(l):
        def f(x):
            for i in range(1, 1160): struct.pack_into("<I", x, 8 + 4 * i, struct.unpack_from("<I", x, 8 + 4 * i)[0] & 1023)
            for c, m in l.items(): struct.pack_into("<I", x, 8 + 4 * c, m << 10)
            struct.pack_into("<H", x, 0x20C8, sum(l.values()))
        return f
    q = progression(); common = lambda c: T.ROM[q["common"] - 0x08000000 + c // 8] >> c % 8 & 1; W = lambda c: struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * c)[0]
    kind, at = lambda c: W(c) >> 20 & 31, lambda c: W(c) >> 29; M = [c for c in range(1, 1087) if 1 <= kind(c) <= 20 and W(c) >> 18 & 3 == 0 and common(c)]
    of = lambda f, n: {c: 3 for c in [c for c in M if f(c)][:n]}; mixed = of(lambda c: kind(c) == 15, 7) | of(lambda c: kind(c) == 2, 7); spell = [c for c in range(1, 1087) if kind(c) == 22 and common(c)]; rare = [c for c in range(1, 1087) if 1 <= kind(c) <= 20 and not common(c) and W(c) >> 18 & 3 == 0]
    for name, l, want in (("42 common Warriors of different Attributes", of(lambda c: kind(c) == 15, 14), None), ("42 common EARTH monsters", of(lambda c: at(c) == 5, 14), None), ("Warriors and Zombies", mixed, None),
                          ("29 monsters, 11 Spells", {**dict.fromkeys(list(mixed)[:9], 3), list(mixed)[10]: 2, **dict.fromkeys(spell[:3], 3), spell[3]: 2}, None), ("30 monsters, 10 Spells", {**dict.fromkeys(list(mixed)[:10], 3), **dict.fromkeys(spell[:3], 3), spell[3]: 1}, None),
                          ("one rare card among them", {**dict.fromkeys(list(mixed)[:13], 3), rare[0]: 1}, None)):
        m = [c for c in l if kind(c) <= 20]; monsters = sum(l[c] for c in m)
        want = (len(m) == len(l)) | (monsters >= 30) << 1 | all(map(common, l)) << 2 | (len({at(c) for c in m}) == 1) << 3 | (len({kind(c) for c in m}) == 1) << 4
        g = T.Game(3, blk=blk(pending=1, called=1), change=change(l)); g.overview(); g.item(2); g.to_duel(); got = g.u8(CD + 85); check(f"{name}: {', '.join(x for i, x in enumerate(('no Spells or Traps', '30 monsters', 'common', 'one Attribute', 'one Type')) if want >> i & 1) or 'nothing'}", got == want, (got, want, sum(l.values())))


def title_tests():
    """Each title at its condition; wearing one."""
    ladder = [255] * 64
    def won(i, **k): p, b = duel_with(titles=T.ALL & ~(1 << i), **k); return p["titles"] == T.ALL
    for i, t in enumerate(TITLES):
        if "level" in t: ok = won(i, xp=XP_OF(t["level"]) - 35), won(i, xp=XP_OF(t["level"]) - 36)
        elif set(t) & {"spells", "traps", "summons"}:
            k = next(iter(set(t) & {"spells", "traps", "summons"})); ok = [won(i, total=[(t[k] - m if x == k else 0) for x in NAMES] + [0]) for m in (0, 1)]
        elif "tournaments" in t: ok = [won(i, total=[(m if x == "tournaments" else 0) for x in NAMES] + [0]) for m in (5, 4)]
        else: continue
        check(f"{t['name']}: reached, and one short", tuple(ok) == (True, False), ok)
    all_ = [x[0] for x in tracks()]; n = len(all_); q = tracks()
    def with_(paid, **k): g = T.Game(3, blk=blk(**k), more=record(titles=0, titles_told=0, paid=paid, told=[255] * 64)); g.until(lambda: g.page() == P_NEWS, "", 40, 10); g.run(20); return g, progress(g)["titles"]
    name = lambda bits_: [t["name"] for i, t in enumerate(TITLES) if bits_ >> i & 1]; none = [0] * 7 + [255] + [0] * 56
    done = lambda kinds, m: [255 if i < 8 or q[i][2] in kinds and sum(q[j][2] in kinds for j in range(i)) < m else 0 for i in range(n)]
    base = {"The Beginner", "Veteran Duelist", "Duel Master", "Legendary Duelist"}; tests = [("one Championship won", dict(titles=1), none, {"Grand Champion"}), ("all bosses beaten", dict(beaten=511), none, {"Shadow Slayer"}), ("8 bosses", dict(beaten=255), none, set()),
        ("six Attributes complete", {}, done((3,), 6), {"Attribute Master"}), ("five", {}, done((3,), 5), set()), ("five Types complete", {}, done((4,), 5), {"Type Collector", "Dragon Master"}), ("four", {}, done((4,), 4), {"Dragon Master"}), ("500 cards", {}, [255] * 8 + [7] + [0] * 55, {"Collector"}), ("400", {}, [255] * 8 + [6] + [0] * 55, set())]
    for what, k, paid, want in tests: g, t = with_(paid, **k); check(f"{what}: {', '.join(want) or 'no title of the kind'}", set(name(t)) - base == want, name(t))
    check("the Pharaoh's Chosen stays locked: his challenge does not exist yet", all(not t >> 11 & 1 for t in [with_([255] * 64, titles=9, beaten=511)[1]]))
    g = game(3, record(titles=0b10011, titles_told=0b10011, xp=0)); profile(g); g.shot(); g.press("a", 60); ok = g.on(P_TITLES); g.press("down", 12); g.shot(); g.press("a", 40); p = progress(g); check("a title is worn, and saved", ok and p["title"] == 2, p["title"]); g.shot()
    g.press("down", 12); g.press("a", 40); check("  a locked one is refused, the old one stays", progress(g)["title"] == 2); g.press("down", 12); g.press("down", 12); g.press("a", 40); check("  another one takes its place", progress(g)["title"] == 5); g.press("a", 40); check("  A again takes it off", progress(g)["title"] == 0); g.press("a", 40)
    g.press("b", 60); g.shot(); c = g.chip(); h = T.Game(chip=c); profile(h); h.shot(); check("  worn after switching off", progress(h)["title"] == 5); h.press("b", 60); h.shot(); check("  B leads back to Battle City, to its line", h.on(P_CITY) and h.u8(CURSOR) == 9); h.sheet("titles", 4)
def profile(g, row=None):
    Q.page(g, P_CITY); at_line(g, 9); g.press("a", 60); ok = g.until(lambda: g.on(P_PROFILE), "", 20)
    if row is not None:
        for _ in range(row): g.press("down", 10)
        g.press("a", 60)
    return ok


def collection():
    """Cards counted in the save by the game and by Python; each step once; pages."""
    import random
    for want in (60, 300, 700, 1074, 1159):
        r = random.Random(want); q = progression(); pick = r.sample(range(1, 1160), want)
        def change(x):
            for i in range(1, 1160): struct.pack_into("<I", x, 8 + 4 * i, 0)
            for i in pick: struct.pack_into("<I", x, 8 + 4 * i, r.choice((1, 3, 1 << 10, 5 | 1 << 14)))
            for i in pick[:14]: struct.pack_into("<I", x, 8 + 4 * i, 3 << 10)
        g = T.Game(10, blk=blk(), change=change, more=record(paid=[255] * 8, told=[255] * 8 + [0] * 56)[:0] or T.record(**{**T.NOTHING_LEFT, "paid": [255] * 8 + [0] * 56, "told": [255] * 8 + [0] * 56})); g.until(lambda: g.page() == P_NEWS, "", 60, 10); g.run(20); g.shot(); p, w = progress(g), reached(g); n = len(w)
        ok = p["paid"][8:n] == [len(x) for x in w[8:]] and p["earned"] == p["milestones"] == collection_worth(g) == g.block()["dp"]; packs = sum(bool(y[2]) for x in w[8:] for y in x)
        check(f"{want} different cards: {sum(len(x) for x in w[8:])} steps, {p['earned']} DP, {packs} packs, as counted by hand", ok and p["packs"] == packs, (p["paid"][8:n], [len(x) for x in w[8:]], p["earned"], collection_worth(g), p["packs"], packs))
        if want == 700: point = g.chip()
        if want == 1159: everything = g.chip(); full = g
    check("with every card, every step of every set can be reached", all(len(x) == len(s[1]) for x, s in zip(w[8:], tracks()[8:])))
    g = T.Game(chip=point); pages = 0; bad = []
    for _ in range(12):
        if not g.until(lambda: g.page() == P_NEWS, "", 40, 10): break
        g.run(20); pages += 1; g.shot(); v = g.read(0x06000000, 0x4000); g.write(0x06000000, b"\x11" * 0x4000); g.run(2); bad += [pages] if g.read(0x06000000, 0x4000) != b"\x11" * 0x4000 or g.pictures[-1].convert("RGB").getpixel((5, 60)) != g.pictures[-1].convert("RGB").getpixel((234, 20)) else []; g.write(0x06000000, v); g.press("a", 60)
    p = progress(g); check("the page is drawn whole, also straight after loading", not bad, bad); check(f"what is new is told on {pages} pages, then never again", p["told"] == p["paid"], [(a, b) for a, b in zip(p["told"], p["paid"]) if a != b]); g.sheet("collection", 4)
def packs():
    """The packs that wait are opened one after the other; switched off in between, none is lost and none comes twice."""
    g = T.Game(10, blk=blk(), more=T.record(**{**T.NOTHING_LEFT, "packs": 3, "queue": [0, 5, 2] + [0] * 61})); q = progression(); R = T.ROM; got = []
    pool = lambda k: set(cards_at(struct.unpack_from("<I", R, q["pack"] - 0x08000000 + 12 * k + 4)[0])); before = g.cards()
    for k in (0, 5, 2):
        ok = g.until(lambda: g.page() == P_SAY and g.block()["reward"] == 1, "", 100, 10); b = g.block(); c = [x for x in b["card"] if x]; fresh = [x for x in c if not g.u32(SAVE + 8 + 4 * x) & 0xFFFF]; own = {x for x in pool(k) if g.u32(SAVE + 8 + 4 * x) & 0xFFFF}
        check(f"pack {k}: five cards of its list, new ones first", ok and len(set(c)) == 5 and set(c) <= pool(k) and len(fresh) == min(5, len(pool(k) - own)), (c, fresh, len(pool(k)))); g.shot()
        chip = g.chip(); h = T.Game(chip=chip); h.until(lambda: h.page() == P_SAY, "", 100, 10); check("  switched off before it is opened: the same cards wait", h.block()["card"] == b["card"] and h.block()["packs_taken"] == b["packs_taken"], (h.block()["card"], b["card"]))
        n = h.cards(); h.until(lambda: h.page() == P_PACK, "a", 60); h.until(lambda: h.page() != P_PACK, "a", 200); h.run(60); h.shot(); check("  five cards more", h.cards() == n + 5, (n, h.cards())); g = h
    g.map(); check("none is left", g.block()["packs_taken"] == 3 and g.block()["reward"] == 0 and g.cards() == before + 15, (g.block()["packs_taken"], g.cards() - before)); g.sheet("packs", 5)
def all_packs():
    q = progression(); R = T.ROM; bad = []
    for k in range(q["packs"]): l = cards_at(struct.unpack_from("<I", R, q["pack"] - 0x08000000 + 12 * k + 4)[0]); bad += [k] if len(l) < 10 or len(set(l)) != len(l) or max(l) > 1144 else []
    check(f"{q['packs']} packs: ten cards at least, each once, no God", not bad, bad)
def eye():
    g = T.Game(10, blk=blk(sets=1), more=T.record(**{**T.NOTHING_LEFT, "feats": T.ALL & ~(1 << 23), "xp": 100})); g.until(lambda: g.page() == P_NEWS, "", 60, 10); g.run(20); g.shot(); p = progress(g); check("a themed set taken in Battle City: The Collector's Eye, 50 XP and a pack", p["feats"] == T.ALL and p["xp"] == 150 and p["packs"] == 1, (p["xp"], p["packs"]))
    g = T.Game(10, blk=blk(), more=T.record(**{**T.NOTHING_LEFT, "feats": T.ALL & ~(1 << 23), "xp": 100, "paid": [255] * 8 + [0] * 56, "told": [255] * 64})); g.map(); check("  not without one", progress(g)["feats"] != T.ALL or tracks()[-1][1][0][0] <= 5 and len(reached(g)[-1]))
def older():
    """XP for what an older save has reached."""
    g = T.Game(10, blk=blk(beaten=0b111, titles=2, challenges=0b11, quest=(4, 0, 0)), more=T.record(**{**T.NOTHING_LEFT, "xp": 0, "bosses": 0, "champion": 0, "challenges": 0, "quests": 0, "paid": [255] * 7 + [0] + [255] * 56, "told": [255] * 64}))
    g.map(); g.run(30); p = progress(g); want = 3 * 100 + 2 * 100 + 2 * 25 + 75; check(f"3 bosses, 2 Championships, 2 challenges, one quest: {want} XP, 2 tournaments", p["xp"] == want and p["total"] == dict(tournaments=2), (p["xp"], p["total"])); q, e = p["paid"][7], p["earned"]
    check("  with the rewards of the levels", q == sum(level_of(want) >= s[0] for s in PROGRESS["level"]["steps"]) and e == sum(s[1] for s in PROGRESS["level"]["steps"][:q]), (q, e)); h = T.Game(chip=g.chip()); h.map(); h.run(30); check("  once", progress(h)["xp"] == want and progress(h)["earned"] == e)
def pages():
    names = []
    for r, k in ((record(open_=True, paid=[0] * 64), {}), (record(dict(spells=39, duels=57, wins=31), 3210, 3210, [6, 0, 0, 0, 0, 0, 4] + [4] + [3] + [1, 2, 0, 1, 3, 0] + [1] * 20 + [0], told=[255] * 64, xp=1234, feats=0x24013, feats_told=T.ALL, titles=0b11, titles_told=T.ALL, title=2, bosses=2, champion=1, open_=True, met=0x1234), dict(beaten=3, titles=1, dp=3210, taken=3210)),
                 (record(), {})):
        g = T.Game(10, blk=blk(**k), more=r); ok = profile(g); g.shot(); check("the profile", ok)
        for row, page in enumerate((P_TITLES, P_FEATS, P_TRACKS, P_RECORDS)):
            g.press("a", 90); ok = g.on(page); g.shot(); last = progress_rows(g, page)
            for _ in range(last - 1): g.press("down", 8)
            if last: ok &= g.u8(CURSOR) == last - 1; g.shot(); g.press("down", 12); ok &= g.u8(CURSOR) == 0
            g.press("b", 60); check(f"  page {page}: opens, {last} rows, B leads back to its line", ok and g.on(P_PROFILE) and g.u8(CURSOR) == row, (g.page(), g.u8(CURSOR))); g.press("down", 12)
    Game.pictures = g.pictures; g.sheet("profile_pages", 6)
def progress_rows(g, page):
    p = progress(g); known = p["feats"] if p else 0
    return {P_TITLES: len(TITLES), P_FEATS: sum(not f.get("hidden") or known >> i & 1 for i, f in enumerate(FEATS)), P_TRACKS: progression()["tracks"] - len(LADDERS) - 1}.get(page, 0)


def feats_4():
    feat("Spell Storm", did(spells=7), did(spells=6)); feat("Surprise Party", did(flips=3), did(flips=2)); feat("Old Rites", did(rituals=1), did())
    feat("Swift Victory", dict(piles=[(TURN, struct.pack("<H", 7))]), dict(piles=[(TURN, struct.pack("<H", 8))])); feat("Demolition", did(destroyed=10), did(destroyed=9))
    feat("Overkill", dict(cd=[(*BATTLE_, 8000)]), dict(cd=[(*BATTLE_, 7999)])); feat("Patient Hand", did(attacks=3), did(attacks=4)); feat("Walking Library", dict(piles=[(T.SAVE + 0x20C8, struct.pack("<H", 60))]), dict(piles=[(T.SAVE + 0x20C8, struct.pack("<H", 59))]))
PARTS = dict(feats_4=feats_4, levels=levels, feats_1=feats_1, feats_2=feats_2, feats_3=feats_3, seen=seen, deck=deck, titles=title_tests, collection=collection, packs=packs, all_packs=all_packs, eye=eye, older=older, pages=pages, summons=summons, fusion=fusion, spells=spells, traps=traps, attacks=attacks, ends=ends, surrender=surrender, off=off, ordinary=ordinary_duel, news=news, saves=saves, match=match, under=under)
for _i, _l in enumerate(LADDERS): PARTS["ladder_" + _l["count"]] = lambda i=_i: one_ladder(i)
def one_ladder(i):
    bad = []; l = LADDERS[i]; name = l["count"]
    for k, (at, dp) in enumerate(l["steps"]):
        for start, plus in ([(at - 2, 0), (at - 1, 0)] if name == "duels" else [(at - 1, 0), (at - 1, 1)]):
            p, b = boss_with(l, i, start, plus); reach = start + (1 if name == "duels" else plus); pay = due(i, reach)[0] - due(i, start)[0]
            others = 0
            if p["ladders"][i] != due(i, reach)[1] or p["milestones"] != pay or p["earned"] != pay + DUEL or p["total"].get(name, 0) != reach: bad.append((at, start, plus, p, pay))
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
