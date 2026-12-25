#!/usr/bin/env python3
"""Events, weekly tasks, boss trials and the challenges of build 0.12 in the running game (mGBA).

usage: test_events.py <finished .gba> <saved game> [tests ...] [--pictures folder]
"""
import os
import struct
import tomllib
import test_wwe as T
from test_wwe import check, SAVE, P_SAY, P_DUEL
from test_converge import name_of, on_field
from test_recipes import line, at, owns

P_CITY, P_EVENTS, P_EVENT, P_TRIALS, P_TASKS = 7, 43, 44, 45, 46
OPEN, WON, LOST = range(3)
E = tomllib.load(open(os.path.join(T.HERE, "events.toml"), "rb"))
EV, TRIAL, TASK = E["event"], E["trial"], E["task"]
WEEKLY = [e for e in EV if "weekly" in e]; ONCE = EV[len(WEEKLY):]
DP = tomllib.load(open(os.path.join(T.HERE, "economy.toml"), "rb"))["dp"]
def of_week(w): l = [e for e in WEEKLY if e["weekly"] == w % 4]; return l[w // 4 % len(l)]
def prize_of(e, w):
    if isinstance(e["prize"], str): return e["prize"]
    return e["prize"][w // 4 // len([x for x in WEEKLY if x["weekly"] == e["weekly"]]) % len(e["prize"])]
def life(g, p): return g.u16(T.SIDE(p))
def city(g, menu):
    if not g.overview(): return False
    line(g, g.u8(T.ROOM + 7) - 1); g.press("a", 40); g.until(lambda: g.on(P_CITY), "", 20); line(g, menu); g.press("a", 40); return g.until(lambda: (g.page() or 0) >= P_EVENTS and g.u8(T.ROOM + 1) == 2, "", 20)
def look(g, row): line(g, row); g.press("a", 40); return g.until(lambda: g.on(P_EVENT), "", 20)
def monsters(*n):                                                   # -> change of a save: a deck of 40 of these cards and nothing else
    def change(x):
        for i in range(1, 1160): a = 8 + 4 * i; struct.pack_into("<I", x, a, struct.unpack_from("<I", x, a)[0] & 1023)
        l = [c for c in n for _ in range(3)][:40]
        for c in set(l): a = 8 + 4 * c; struct.pack_into("<I", x, a, struct.unpack_from("<I", x, a)[0] & 1023 | l.count(c) << 10)
        x[0x2008:0x2008 + 80] = struct.pack("<40H", *l); struct.pack_into("<3H", x, 0x20C8, 40, 0, 0)
    return change
stat = lambda n: struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0]
def fitting(f): return [n for n in range(1, 1087) if 1 <= stat(n) >> 20 & 31 < 21 and stat(n) >> 18 & 3 < 2 and f(stat(n))][:14]
def result(g): g.map(); return g.block(), g.behind()


def calendar():
    """Which event, which prize, for a year of weeks; the states of the page."""
    ok = []
    for w in (1, 2, 3, 4, 5, 6, 7, 8, 9, 14, 17, 28, 44):
        g = T.Game(7 * (w - 1) + 1, blk=dict(victories=60, cup_number=w // 4, cup=6)); city(g, 10); e, x = of_week(w), of_week(w + 1)
        i = lambda e: EV.index(e); s = g.u32(0x0202D400); ev = [g.behind()] ; g.shot(); a = look(g, 0); g.shot(); n = g.day(); ok.append((w, a, g.day() == 7 * (w - 1) + 1)); g.press("b", 40)
    check("every week has its event", all(a and b for _, a, b in ok), ok); g.sheet("events_calendar", 6); g.pictures.clear()
    g = T.Game(8, blk=dict(victories=14)); ok = city(g, 10); g.shot(); check("the page", ok and at(g, P_EVENTS))
    ok = look(g, 1); g.shot(); g.press("a", 40); check("next week's event can be looked at, not begun", ok and at(g, P_EVENT)); g.press("b", 40); check("  B: back on its line", g.until(lambda: g.on(P_EVENTS), "", 10) and g.u8(T.CURSOR) == 1)
    look(g, 4); g.shot(); g.press("a", 40); check("a locked one neither", at(g, P_EVENT)); g.press("b", 40); g.sheet("events_page")
def once():
    """An event of one duel: Life Points, reward, once only, over switching off."""
    g = T.Game(10, blk=dict(victories=4, dp=0)); n, own = g.cards(), owns(g); city(g, 10); line(g, 2); g.shot(); look(g, 2); g.shot(); g.press("a", 40); ok = g.to_duel(); g.run(200); g.shot()
    check("A New Rival: Mokuba with 10,000 LP", ok and life(g, 1) == 10000 and life(g, 0) == 8000 and g.u16(0x030048BC) >> 12 == 1, (life(g, 0), life(g, 1)))
    chip = g.chip(); g.end("won"); b, m = result(g); new = {c: k - own.get(c, 0) for c, k in owns(g).items() if k != own.get(c, 0)}; g.shot()
    check("  won: DP, the prize, five cards, a day", b["dp"] == 200 and "Kaiser Dragon" in map(name_of, new) and g.cards() == n + 5 and g.day() == 11 and b["reward"] == 0, (b["dp"], list(map(name_of, new)), g.cards() - n, g.day()))
    check("  once: never again", m["once"] == 1, m); city(g, 10); look(g, 2); g.shot(); g.press("a", 40); check("  its page: claimed", at(g, P_EVENT))
    g = T.Game(chip=g.chip()); g.map(); check("  after switching off the same", g.behind()["once"] == 1 and g.block()["dp"] == 200 and g.cards() == n + 5)
    g = T.Game(chip=chip); b, m = result(g); check("switched off in the duel: nothing won or lost, it is still there", m["once"] == 0 and b["dp"] == 0 and g.day() == 10 and b["playing"] == 0, (m, b["dp"], g.day()))
    for how in ("lost", "drawn"):
        g = T.Game(10, blk=dict(victories=4, dp=0)); n = g.cards(); city(g, 10); look(g, 2); g.press("a", 40); g.end(how); b, m = result(g); check(f"  {how}: a day, nothing else", m["once"] == 0 and b["dp"] == 0 and g.cards() == n and g.day() == 11, (m, b["dp"], g.day()))
    g.sheet("events_once")
def cup():
    """The knockout of three duels."""
    def begin(**k): g = T.Game(10, blk=dict(victories=8, dp=0), events=k.get("events")); city(g, 10); look(g, 0); g.press("a", 40); return g
    g = begin(); n = g.cards(); e = of_week(2); s = []
    for i in range(3):
        ok = g.to_duel(); s.append((g.u32(0x030048BC) >> 12 & 31) if ok else None); g.end("won")
        if i < 2: ok = g.until(lambda: g.on(P_EVENT)); g.shot(); check(f"{e['name']}: duel {i + 1} won, the page, the same day", ok and g.behind()["stage"] == i + 1 and g.day() == 10, (g.behind(), g.day()))
        if i == 0: chip = g.chip()
        if i < 2: g.press("a", 40)
    b, m = result(g); check("  all three: once this week, DP, cards, a day", m["state"] == WON and m["cleared"] == 1 and b["dp"] == e["dp"] and g.cards() == n + 5 and g.day() == 11, (m, b["dp"], g.cards() - n, g.day()))
    check("  three different opponents", len(set(s)) == 3 and None not in s, s)
    city(g, 10); g.shot(); look(g, 0); g.press("a", 40); g.shot(); check("  cannot be entered again this week", at(g, P_EVENT))
    g = T.Game(chip=chip); g.map(); m = g.behind(); city(g, 10); look(g, 0); g.shot(); g.press("a", 40); ok = g.to_duel(); check("switched off between the duels: on with the second", ok and m["stage"] == 1 and (g.u32(0x030048BC) >> 12 & 31) == s[1])
    g.end("lost"); b, m = result(g); check("  lost: over for this week, a day", m["state"] == LOST and b["dp"] == 0 and g.day() == 11, (m, b["dp"], g.day())); city(g, 10); look(g, 0); g.shot(); g.press("a", 40); check("  cannot be entered again", at(g, P_EVENT))
    chip = bytearray(g.chip()); struct.pack_into("<H", chip, 0x2150, 14); chip[:0x21E0] = T.seal(chip[:0x21E0])[:0x21E0]; g = T.Game(chip=bytes(chip)); g.map(); city(g, 10); g.shot(); look(g, 0); g.shot(); check("  next week begins anew", at(g, P_EVENT)); g.press("a", 40)
    g.sheet("events_cup", 6)
def shadow():
    """A Shadow Invasion: more Life Points, a waiting monster, its own field; it leaves the Shadow Encounters alone."""
    g = T.Game(15, blk=dict(victories=12, dp=0, pending=2, called=1, wins=0, beaten=1), events=dict(week=3, stage=1)); e = of_week(3); city(g, 10); look(g, 0); g.shot(); g.press("a", 40); ok = g.to_duel(); g.run(300); g.shot(); d = e["duel"][1]
    check(e["name"] + ": the monster waits", d["start"] in [name_of(c) for c in on_field(g, 1)[:5] if c], on_field(g, 1)); check("  Life Points", ok and life(g, 1) == d["foe"], life(g, 1)); g.end("won"); b, m = result(g)
    check("  won: DP; the waiting boss and the wins as before", b["dp"] == e["dp"] and b["pending"] == 2 and b["beaten"] == 1 and m["state"] == WON, (b["dp"], b["pending"], m))
    g = T.Game(15, blk=dict(victories=12, dp=0), events=dict(week=3, stage=1)); city(g, 10); look(g, 0); g.press("a", 40); g.end("lost"); b, m = result(g); check("  lost: this duel can be tried again", m["state"] == OPEN and m["stage"] == 1 and b["dp"] == 0, m)
    g.sheet("events_shadow")
def rules():
    """The deck rules of the week and of the new challenges: a deck that fits, one that does not."""
    earth = fitting(lambda s: s >> 29 == 5 and s >> 25 & 15 < 5); mixed = fitting(lambda s: True)
    g = T.Game(1, blk=dict(victories=3), change=monsters(*earth)); city(g, 10); look(g, 0); g.shot(); g.press("a", 40); check("Week of the Elements, all EARTH: begins", g.to_duel())
    g = T.Game(1, blk=dict(victories=3), change=monsters(*earth[:13], fitting(lambda s: s >> 29 == 2)[0])); city(g, 10); look(g, 0); g.shot(); g.press("a", 40); check("  one DARK card among them: refused", at(g, P_EVENT))
    g.sheet("events_rules")
def news():
    """The announcements: once, over switching off."""
    g = T.Game(3, blk=dict(victories=3), events=dict(told=0, week_told=0, week_was_told=0)); ok = g.until(lambda: g.page() == P_SAY, "", 30); g.run(120); g.shot(); g.map(); m = g.behind(); check("the weekly events are announced", ok and m["week_was_told"] == 1 and m["told"] == 0, m)
    g = T.Game(chip=g.chip()); check("  once", not g.until(lambda: g.page() == P_SAY, "", 12))
    g = T.Game(3, blk=dict(victories=13), events=dict(told=0)); ok = g.until(lambda: g.page() == P_SAY, "", 30); g.map(); check("two others together, one speech", ok and g.behind()["told"] == 3, g.behind()); g = T.Game(chip=g.chip()); check("  once", not g.until(lambda: g.page() == P_SAY, "", 12))
    g.sheet("events_news")

def trials():
    """Boss trials: the harder rule, its DP once, the boss and the encounters as before."""
    def begin(i, **k):
        g = T.Game(10, blk=dict(dp=0, beaten=511, times=(1,) * 9 + (0,) * 7, victories=2, wins=2), events=dict(trials=k.get("trials", 0)), change=k.get("change")); city(g, 12); line(g, i); g.shot(); g.press("a", 40); return g
    for i in (0, 3, 8):
        g = begin(i); ok = g.to_duel(); g.run(120); q = TRIAL[i]; check(f"{q['boss']}: Life Points", ok and (life(g, 0), life(g, 1)) == (q.get("you", 8000), q.get("foe", 8000)), (life(g, 0), life(g, 1))); g.shot()
        g.end("won"); b, m = result(g); check("  won: its DP and those of a rematch", m["trials"] == 1 << i and b["dp"] == q["dp"] + DP["boss_again"], (m["trials"], b["dp"])); check("  the encounters go on as before", b["pending"] == 0 and b["wins"] == 2 and b["times"][i] == 2, b)
    g = begin(0, trials=1); g.end("won"); b, m = result(g); check("a second time: only those of a rematch", b["dp"] == DP["boss_again"] and m["trials"] == 1, b["dp"])
    g = begin(0); g.end("lost"); b, m = result(g); check("lost: nothing", b["dp"] == 0 and m["trials"] == 0)
    g = begin(2); g.shot(); check("Mako, with Traps in the deck: refused", at(g, P_TRIALS)); g = begin(2, change=monsters(*fitting(lambda s: s >> 25 & 15 < 5))); check("  without: he comes", g.to_duel())
    g = T.Game(10, blk=dict(beaten=0b10)); city(g, 12); g.shot(); g.press("a", 40); check("not beaten yet: refused", at(g, P_TRIALS)); g.sheet("events_trials", 6)
def tasks():
    """The three tasks of a week: paid once, a new start each week, also for duels on the game's own days."""
    COUNT = ["spells", "traps", "summons", "tributes", "fusions", "attacks", "duels", "wins", "specials", "rituals", "flips", "", "strong", "tournaments", "destroyed"]
    def of(w): return [(l := [t for t in TASK if t["part"] == k])[(w + k) % len(l)] for k in range(3)]
    full = {**T.NOTHING_LEFT}
    def state(g): c = max((g.chip()[0x2400 + 512 * i:][:512] for i in (0, 1)), key=lambda c: struct.unpack_from("<I", c, 4)[0]); return struct.unpack_from("<3I2BxxH", c, 344)[:0] or struct.unpack_from("<3IHBBH", c, 344)
    total = [0] * 16; w = 2; t = of(w); g = T.Game(10, blk=dict(dp=0), more=T.record(**full, total=[100] * 16)); g.map(); s = state(g); check("the week begins with the counters as they are", s[:4] == (100, 100, 100, 2) and s[4] == 0, s)
    chip = bytearray(g.chip()); k = max((0, 1), key=lambda i: struct.unpack_from("<I", chip, 0x2404 + 512 * i)[0]); a = 0x2400 + 512 * k
    def raised(chip, a, by):
        q = bytearray(chip)
        for n, v in by.items(): i = COUNT.index(n); struct.pack_into("<I", q, a + 48 + 4 * i, struct.unpack_from("<I", q, a + 48 + 4 * i)[0] + v)
        struct.pack_into("<I", q, a + 508, T.hashed(q[a:a + 508])); return bytes(q)
    g = T.Game(chip=raised(chip, a, {t[0]["count"]: t[0]["need"] - 1})); g.map(); check("one short: nothing", state(g)[4] == 0 and g.block()["dp"] == 0); city(g, 11); g.shot()
    q = raised(chip, a, {x["count"]: x["need"] for x in t}); T.NET = False; g = T.Game(chip=q); g.map(); dp = g.block()["dp"]; check(f"all three: {sum(x['dp'] for x in t)} DP", state(g)[4] == 7 and dp == sum(x["dp"] for x in t), (state(g), dp)); g.shot(); city(g, 11); g.shot()
    q = g.chip(); g = T.Game(chip=q); g.map(); check("  once, over switching off", g.block()["dp"] == dp and state(g)[4] == 7)
    y = bytearray(q); struct.pack_into("<H", y, 0x2150, 15); y[:0x21E0] = T.seal(y[:0x21E0])[:0x21E0]; g = T.Game(chip=bytes(y)); g.map(); s = state(g); check("the next week: three new ones from zero", s[3] == 3 and s[4] == 0 and g.block()["dp"] == dp, s); city(g, 11); g.shot()
    g = T.Game(10, blk=dict(dp=0, victories=30), more=T.record(**full)); T.ordinary(g, "won"); g.until(lambda: g.day() == 11, times=60); g.map(); s = state(g); check("a duel on the map counts once its day is saved", g.progress()["total"][6] == 1 and s[3] == 2 and s[:3] == (0, 0, 0), (s, g.progress()["total"][6])); T.NET = True
    g.sheet("events_tasks")
def saves():
    """What lies behind the block: damaged, from before, power off at any byte of its writing."""
    g = T.Game(10, blk=dict(dp=0, victories=2), events="none"); g.map(); g.overview(); m = g.behind(); check("a save of build 0.11: it begins at zero, the rest stays", m is None or (m["once"] == 0 and m["trials"] == 0), m)
    g = T.Game(10, blk=dict(victories=2), events=dict(trials=5, challenges=3, once=1, once_stage=(0, 0, 0, 2, 0, 0, 0, 0))); g.map()
    city(g, 10); g.press("b", 40); g.press("b", 40); g.press("b", 60); g.map(); chip = g.chip(); one, two = (chip[0x2200 + 256 * i:][:256] for i in (0, 1))
    q = bytearray(chip); q[0x2200 + 144 + 20] ^= 1; g = T.Game(chip=bytes(q)); city(g, 12); g.shot(); check("its bytes damaged: the page still opens, the block is good", at(g, P_TRIALS) and g.block()["victories"] == 2)
    g = T.Game(10, blk=dict(victories=2, dp=0, beaten=511, times=(1,) * 9 + (0,) * 7), events=dict(trials=0)); city(g, 12); before = g.chip(); g.press("a", 40); g.end("won"); g.until(lambda: g.day() == 11); g.map(); after = g.chip(); old = max((0, 1), key=lambda i: struct.unpack_from("<I", before, 0x2204 + 256 * i)[0])
    bad = []
    for cut in (1, 20, 60, 111, 112, 113, 150, 200, 250):               # the new pair half written over the older copy: first what lies behind (112), then the block
        x = bytearray(before); to = 0x2200 + 256 * (1 - old); new = bytearray(after[0x2200 + 256 * max((0, 1), key=lambda i: struct.unpack_from("<I", after, 0x2204 + 256 * i)[0]):][:256])
        c = struct.unpack_from("<I", before, 0x2204 + 256 * old)[0] + 1; struct.pack_into("<I", new, 4, c); struct.pack_into("<I", new, 148, c); struct.pack_into("<I", new, 252, T.hashed(new[144:252])); struct.pack_into("<I", new, 140, T.hashed(new[:140]))
        x[to + 144:to + 144 + min(cut, 112)] = new[144:144 + min(cut, 112)]
        if cut > 112: x[to:to + cut - 112] = new[:cut - 112]
        g = T.Game(chip=bytes(x)); g.overview(); b = {"dp": g.u32(0x0202E000 + 112)}; m = {"trials": struct.unpack("<I", g.read(0x0202D400 + 12, 4))[0]}
        if (b["dp"], m["trials"]) not in ((0, 0),): bad.append((cut, b["dp"], m))
    check("power off at nine moments of writing: DP and the trial always belong together", not bad, bad); g.sheet("events_saves")


def together():
    """The whole way: the catalogue names the event, the event is won, the card is in the collection, its source is claimed, it goes into the deck; all of it over switching off."""
    import test_catalogue as C
    who = next(n for n in range(1, 1087) if name_of(n) == "Kaiser Dragon")
    g = T.Game(10, blk=dict(victories=4, dp=0)); own = owns(g); C.open_(g); g = T.Game(chip=g.chip()); g.map(); seen = C.whole(g.chip())
    check("the prize is not owned", not own.get(who) and seen and who not in seen[0] and not seen[2], (own.get(who), seen and seen[2]))
    def source(g, what):                                            # -> the page of its sources, as a picture
        C.open_(g); C.section(g, C.MISSING if what == "missing" else C.MINE); l = C.listed(g); ok = who in l
        if ok: C.to_line(g, l.index(who)); g.press("a", 24); g.shot(); g.press("a", 24); g.shot(); pic = g.pictures[-1].copy()
        return ok, ok and pic
    a, before = source(g, "missing"); check("  it stands among the missing cards, with the event as a source", a)
    pics = g.pictures[:]; g = T.Game(chip=g.chip()); g.map()
    city(g, 10); look(g, 2); g.press("a", 40); g.to_duel(); g.end("won"); b, m = result(g); now = owns(g)
    check("  the event is won: one copy", now.get(who) == own.get(who, 0) + 1 and b["dp"] == 200, (now.get(who), b["dp"]))
    a, after = source(g, "mine"); check("  it stands in the collection now, and its source looks different: claimed", a and before.tobytes() != after.tobytes())
    new = C.whole(g.chip())[2]; fresh = {c for c in now if not own.get(c)}; check("  the newest cards: exactly those owned for the first time", {c for c, _ in new} == fresh and who in fresh, (new, fresh))
    h = T.Game(chip=g.chip()); h.map(); a, again = source(h, "mine"); check("  after switching off: the same", a and again.tobytes() == after.tobytes() and owns(h) == now and C.whole(h.chip())[2] == new and h.block()["dp"] == 200)
    h.pictures[:0] = pics + g.pictures; h.sheet("events_together", 6)


if __name__ == "__main__": T.main(__doc__, dict(calendar=calendar, once=once, cup=cup, shadow=shadow, rules=rules, news=news, trials=trials, tasks=tasks, saves=saves, together=together))
