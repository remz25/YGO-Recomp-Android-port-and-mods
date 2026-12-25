#!/usr/bin/env python3
"""Tries Duelist Points, merchants and Underground Duels in an emulator (mGBA).   usage: test_economy.py <finished .gba> <saved game> [parts] [--pictures folder]"""
import os, struct, tomllib
import test_wwe as T
from test_wwe import *
import test_city as Q
from test_converge import name_of
E = tomllib.load(open(os.path.join(T.HERE, "economy.toml"), "rb"))
D, WHERE, WEEKS = E["dp"], E["map"]["places"], E["map"]["weeks"]
MERCHANT = [m["name"] for m in E["merchant"]]
AREA = 0x0201F8B0 + 0xAB4
new = lambda n: struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0]
place = lambda who, day: WHERE.index(WEEKS[day // 7 % len(WEEKS)][who])
RELICS = [n for n in range(1087, 1129) if n != 1113]


def blk(**k): return {**dict(economy=1, rank=7), **k}
def stand(g, p): g.map(); g.write(AREA, [p | 0x80]); g.press("r", 60); g.press("b", 90); g.map(); g.run(30)
def visit(g, who):
    """To the place of a merchant (4: Underground Duels), L."""
    stand(g, place(who, g.day())); g.press("l", 60)
    return g.until(lambda: g.on(P_UNDER if who == 4 else P_MERCHANT), "", 20)
def choose(g, row): 
    for _ in range(row): g.press("down", 10)
    g.run(10); g.shot(); g.press("a", 50)
    return g.on(P_ASK)
def buy(g, who, row): visit(g, who); ok = choose(g, row); g.shot(); g.press("a", 60); return ok
def settle_down(g): g.until(lambda: g.mode() in ("day", "map")); g.map()


def screens():
    g = T.Game(8, blk=blk(dp=12345, beaten=0b11, under=(3, 3, 3))); g.map(); g.run(30); g.shot()
    for w in range(5): stand(g, place(w, 8)); g.shot(); g.press("l", 60); ok = g.on(P_UNDER if w == 4 else P_MERCHANT); check(f"L opens {(MERCHANT + ['the Underground'])[w]} at their place", ok); g.shot(); g.press("a", 50); g.shot(); g.press("b", 50); g.press("b", 60)
    check("the shops take no day", g.map() and g.day() == 8)
    Q.page(g, P_PLACES); g.shot(); g.sheet("eco_screens", 5)


def card_list(at):
    out = []
    while (c := struct.unpack_from("<H", T.ROM, (at & 0xFFFFFF) + 2 * len(out))[0]): out.append(c)
    return out
def wares():
    """What the ROM's tables say: [(kind, once, needs, price, list)] for each merchant."""
    u32 = lambda a: struct.unpack_from("<I", T.ROM, a & 0xFFFFFF)[0]
    city = u32(0xBD0000 + 8 + 16 * 36 + 4 * 24 + 24 + 12); eco = u32(city + 16 + 16 + 16 + 32); m = u32(eco + 40 + 24 + 8); out = []
    for i in range(4):
        w, n = u32(m + 16 * i + 8), T.ROM[(m & 0xFFFFFF) + 16 * i + 12]; l = []
        for k in range(n):
            kind, once, needs, _, price, count, at, _ = struct.unpack_from("<4B2H2I", T.ROM, (w & 0xFFFFFF) + 16 * k)
            l.append((kind, once, needs, price, card_list(at)))
        out.append(l)
    return out, eco & 0xFFFFFF


def data():
    w, eco = wares(); u32 = lambda a: struct.unpack_from("<I", T.ROM, a & 0xFFFFFF)[0]
    check("every price is as in economy.toml", [[x[3] for x in m] for m in w] == [[x["price"] for x in m["ware"]] for m in E["merchant"]])
    ordinary = [c for i, m in enumerate(w) for x in m if x[0] in (0, 2) for c in x[4]] + card_list(u32(eco + 64 + 20)) + card_list(u32(eco + 64 + 24))
    check("no Convergence Monster in any other ware, nor among the four cards beside one", not set(ordinary) & set(RELICS) and len(ordinary) > 1000, len(ordinary))
    for i in range(32):
        pack = u32(0x23D298 + 8 * i)
        for k in range(8 if pack >> 24 == 8 else 0):
            at, n = struct.unpack_from("<2I", T.ROM, (pack & 0xFFFFFF) + 8 * k)
            if at >> 24 == 8: ordinary += struct.unpack_from(f"<{n}H", T.ROM, at & 0xFFFFFF)
    check("nor any new card's ID in the game's own packs", all(c < 0x700 or c >= 0x7D0 for c in ordinary[-1:] ) and not {c for c in ordinary if 0x700 <= c < 0x700 + 60} - set(range(1, 1087)))
    relic = w[3][1][4]; check("the featured one: all 41, a different one each week, in 41 weeks", sorted(relic) == RELICS and w[3][1][0] == 4)
    check("five different places in every week", all(len(set(r)) == 5 for r in WEEKS))
    far = 0
    NEXT = [[T.ROM[0x173A88 + 4 * p + d] for d in range(4)] for p in range(14)]
    reach = {0}
    while (more := reach | {n for p in reach for n in NEXT[p] if n < 14}) != reach: reach = more
    check("every place can be reached from the first one", reach == set(range(14)), reach)


def opponent(g): return g.u32(0x030048BC) >> 12 & 31
def duelist(k): return next(n for n in range(1))
def names_of():
    u32 = lambda a: struct.unpack_from("<I", T.ROM, a & 0xFFFFFF)[0]
    out = []
    for k in range(24): a = u32(0x22FD04 + 24 * k + 4) & 0xFFFFFF; out.append(T.ROM[a:T.ROM.index(b"\0", a)].decode("latin1").strip())
    return out
def worth(name): return D["major" if name in E["opponents"]["major"] else "strong" if name in E["opponents"]["strong"] else "win"]


def wins():
    WHO = names_of(); check("the duelists of the table exist", set(E["opponents"]["strong"] + E["opponents"]["major"]) <= set(WHO))
    for want in (None, "Mai Valentine", "Yugi Muto"):
        g = T.Game(3, blk=blk(dp=100)); g.map(); g.until(g.dueling, "a", 300, 10)
        if want: g.write(0x030048BC, struct.pack("<I", g.u32(0x030048BC) & ~(31 << 12) | WHO.index(want) << 12))
        name = WHO[opponent(g)]; g.end("won"); early = g.chip(); g.map(); g.run(20); g.shot(); b = g.block()
        check(f"won against {name}: {worth(name)} DP, once", b["dp"] == 100 + worth(name) and g.day() == 4, b["dp"])
        g.press("select", 50); g.press("b", 60); g.press("r", 60); g.press("b", 90); g.map(); check("  not again when the map comes back", g.block()["dp"] == 100 + worth(name))
        late = g.chip(); g = T.Game(chip=late); g.map(); check("  nor after switching off", g.block()["dp"] == 100 + worth(name) and g.day() == 4, (g.block()["dp"], g.day()))
    g = T.Game(chip=early); g.map(); d, day = g.block()["dp"], g.day()
    check("switched off right behind the duel: day and DP go together", (d == 100) == (day == 3), (d, day))
    for how in ("lost", "drawn"):
        g = T.Game(3, blk=blk(dp=100)); ordinary(g, how); g.map(); check(f"{how}: nothing", g.block()["dp"] == 100 and g.day() == 4)
    g = T.Game(3, blk=blk(dp=999990)); ordinary(g, "won"); g.map(); g.run(20); g.shot(); b = g.block(); check("DP stop at 999,999", b["dp"] + b["taken"] == 999999, b)
    g.sheet("eco_wins", 5)


def cut():
    """Switched off at many moments between the end of a duel and the next day: always both the day and its DP, or neither."""
    g = T.Game(3, blk=blk(dp=0)); g.map(); g.until(g.dueling, "a", 300, 10); g.run(100); chips = [g.chip()]; g.write(SIDE(1), b"\0\0")
    for _ in range(900):
        c = g.chip()
        if not chips or c != chips[-1]: chips.append(c)
        g.press("a", 4)
        if g.day() == 4 and g.u8(0x030048B8) == 3 and g.block()["dp"]: chips.append(g.chip()); break
    seen = set()
    for c in chips[:12]: h = T.Game(chip=c); h.map(); seen.add((h.day(), h.block()["dp"] > 0))
    check(f"{len(chips)} different states of the save chip: always both the day and its DP, or neither", seen <= {(3, False), (4, True)} and len(seen) == 2, seen)


def old_save():
    g = T.Game(3, blk=dict(points=60, money=57, rank=1)); g.overview(); g.item(6); g.until(lambda: g.on(P_CITY), "", 20); g.shot(); g.press("b", 50); g.press("b", 50)
    ordinary(g, "won"); g.map(); b = g.block(); first = b["dp"]
    check("57 Battle Points of build 0.5 are 1,425 DP, the rank's points stay", first - 57 * 25 in (50, 100, 200) and b["money"] == 0 and b["points"] == 62 and b["economy"] == 1, b)
    g = T.Game(chip=g.chip()); g.map(); check("  only once", g.block()["dp"] == first)
    g = T.Game(3, blk=None); g.map(); b = g.block(); check("a save without our block begins with 0 DP", b["dp"] == 0); g.sheet("eco_old")


def packs():
    g = T.Game(8, blk=blk(dp=300)); g.map(); n = g.cards(); ok = buy(g, 0, 0); seen = g.block(); chip = g.chip()
    check("a pack: asked first, then 250 DP less and 5 cards owed in one store", ok and seen["dp"] == 50 and seen["reward"] in (1, 2) and all(seen["card"]), seen)
    settle_down(g); check("  5 cards, no day", g.cards() == n + 5 and g.day() == 8 and g.block()["reward"] == 0 and g.block()["dp"] == 50, g.cards() - n)
    visit(g, 0); check("  50 DP left: refused, nothing happens", not choose(g, 0) and g.on(P_MERCHANT) and g.block()["dp"] == 50); g.shot(); have = g.cards()
    g = T.Game(chip=chip); settle_down(g); check("  switched off right behind the purchase: the cards still come, once", g.cards() == n + 5 and g.block()["dp"] == 50, g.cards() - n)
    g = T.Game(8, blk=blk(dp=300)); visit(g, 0); choose(g, 0); g.press("b", 50); check("  B at the question: nothing", g.on(P_MERCHANT) and g.block()["dp"] == 300 and g.block()["reward"] == 0)
    for who, row, price in ((1, 0, 750), (2, 0, 375), (3, 2, 375)):
        g = T.Game(8, blk=blk(dp=price, beaten=1)); g.map(); n = g.cards(); buy(g, who, row); settle_down(g)
        check(f"{MERCHANT[who]}, row {row + 1}: exactly {price} DP are enough, 5 cards", g.block()["dp"] == 0 and g.cards() == n + 5, (g.block()["dp"], g.cards() - n))
    g = T.Game(8, blk=blk(dp=5000)); visit(g, 2); check("Champion's Case without a title: refused", not choose(g, 4)); g.shot()
    g = T.Game(8, blk=blk(dp=600, titles=1)); g.map(); n = g.cards(); buy(g, 2, 4); settle_down(g); check("  with one: 5 cards", g.cards() == n + 5 and g.block()["dp"] == 0)
    g.sheet("eco_packs", 5)


def singles():
    w, _ = wares(); day = 8; g = T.Game(day, blk=blk(dp=5000)); g.map(); n = g.cards(); buy(g, 0, 5); g.run(30); g.shot(); b = g.block(); c = b["card"][0]
    l = w[0][5][4]; salt = 6
    check(f"a single card ({name_of(c)}): 300 DP, one card, in the trunk", b["dp"] == 4700 and g.cards() == n + 1 and c in l and g.on(P_GOT) and b["reward"] == 0, (b, g.cards() - n))
    g.press("a", 60); check("  back at the merchant, sold out", g.on(P_MERCHANT) and not choose(g, 0) and g.block()["dp"] == 4700 and g.block()["bought"] == 1, g.block()); g.press("b", 60); g.map()
    chip = g.chip(); g = T.Game(chip=chip); visit(g, 0); check("  still sold out after switching off, the card is there", not choose(g, 5) and g.cards() == n + 1)
    g.press("b", 60); g.map(); g.write(SAVE + 0x2150, struct.pack("<H", 13)); visit(g, 0); check("  and on the last day of the week", not choose(g, 5)); g.press("b", 60)
    g.write(SAVE + 0x2150, struct.pack("<H", 15)); visit(g, 0); ok = choose(g, 5); g.press("a", 60); g.run(30); b = g.block(); check("  next week: another card", ok and b["card"][0] != c and b["dp"] == 4400 and b["stock_week"] == 3, b)
    for who, row, price in ((0, 6, 300), (1, 1, 800), (1, 2, 1500), (2, 2, 500), (2, 3, 500)):
        g = T.Game(8, blk=blk(dp=price)); g.map(); n = g.cards(); buy(g, who, row); g.run(30); g.shot(); b = g.block()
        check(f"{MERCHANT[who]}: {name_of(b['card'][0])}, {price} DP", b["dp"] == 0 and g.cards() == n + 1 and b["card"][0] in w[who][row][4], b)
    g = T.Game(8, blk=blk(dp=5000, under=(1, 1, 0))); visit(g, 1); check("the dealer's last card with 2 Underground wins: refused", not choose(g, 3))
    g = T.Game(8, blk=blk(dp=5000, under=(1, 1, 1))); buy(g, 1, 3); g.run(30); check("  with 3: sold", g.block()["dp"] == 3800)
    # interrupted between payment and card
    g = T.Game(8, blk=blk(dp=5000, reward=1, reward_from=6, card=(5, 0, 0, 0, 0))); m = g.cards(); g.until(lambda: g.block()["reward"] == 0); g.map(); check("a card that was paid but not given comes later, once", g.cards() == m + 1 and g.block()["dp"] == 5000, g.cards() - m)
    g = T.Game(8, blk=blk(dp=5000, reward=2, reward_from=6, owned=g.cards() - 1, card=(5, 0, 0, 0, 0))); 
    m = g.cards(); g.map(); check("  one whose arrival was already saved does not come again", g.cards() == m or g.block()["owned"] >= m, (g.cards(), m))
    g.sheet("eco_singles", 5)


def relics():
    g = T.Game(8, blk=blk(dp=20000)); stand(g, place(3, 8)); g.press("l", 60); check("no Relic Merchant before the first boss", not g.on(P_MERCHANT)); g.shot()
    g = T.Game(8, blk=blk(dp=20000, beaten=1)); g.map(); n = g.cards(); before = {c for c in RELICS if g.u16(Q.PLACE(c))}; buy(g, 3, 0); b = g.block(); settle_down(g)
    check("Convergence Pack: 2,000 DP, one that was not owned, four ordinary cards", b["dp"] == 18000 and b["card"][0] in set(RELICS) - before and not set(b["card"][1:]) & set(RELICS) and g.cards() == n + 5 and max(b["card"][1:]) < 1087, b)
    owned = RELICS[:-1]
    g = T.Game(8, blk=blk(dp=20000, beaten=1)); g.map(); Q.own(g, owned); buy(g, 3, 0); check("  with 40 of 41 owned: the last one", g.block()["card"][0] == RELICS[-1], g.block()["card"]); settle_down(g)
    Q.own(g, RELICS); visit(g, 3); check("  with all: refused", not choose(g, 0) and g.block()["dp"] == 18000, g.block()["dp"])
    seen = []
    for week in (0, 1, 2):
        g = T.Game(7 * week + 1, blk=blk(dp=8000, beaten=1)); g.map(); n = g.cards(); buy(g, 3, 1); g.run(30); g.shot(); b = g.block(); seen.append(b["card"][0]); check(f"week {week + 1}: {name_of(seen[-1])} for 8,000 DP", b["dp"] == 0 and g.cards() == n + 1 and seen[-1] in RELICS, b)
    check("  three different ones", len(set(seen)) == 3)
    g = T.Game(8, blk=blk(dp=7999, beaten=1)); visit(g, 3); check("  1 DP short: refused", not choose(g, 1)); g.shot(); g.sheet("eco_relics", 5)


def moves():
    for day in (0, 7, 14, 41, 83, 84):
        g = T.Game(day, blk=blk(dp=1, beaten=1)); g.map(); g.run(20); g.shot(); g.overview(); g.press("b", 60)
        where = []
        for d in (day // 7 * 7 + 1, day // 7 * 7 + 5):
            g.map(); g.write(SAVE + 0x2150, struct.pack("<H", d)); ok = visit(g, day // 7 % 5); g.press("b", 60); where.append(ok)
        check(f"week {day // 7 + 1}: at the place of the table, early and late in the week", all(where), where)
    g = T.Game(8, blk=blk(dp=1, beaten=1)); empty = next(p for p in range(14) if p not in [place(k, 8) for k in range(5)]); stand(g, empty); g.shot(); g.press("l", 60); check("L where nobody is: nothing", g.mode() in ("day", "map")); g.map()
    g.sheet("eco_moves", 4)


def wager(row, dp, day=10, **k): g = T.Game(day, blk=blk(dp=dp, **k)); visit(g, 4); return g, choose(g, row)
def under(rows=(0, 1, 2)):
    for row in rows:
        t = E["tier"][row]; s = t["stake"]
        for how, left in (("won", 2 * s), ("lost", 0), ("drawn", s)):
            g, ok = wager(row, s + 7); g.shot(); n = g.cards(); g.press("a", 60); early = g.block(); g.to_duel(); mid = g.block(); g.shot(); g.end(how); g.until(lambda: g.on(P_DONE), "a", 60); g.shot(); g.map(); b = g.block()
            check(f"{t['name']}, {how}: {s} DP at stake once the hands are dealt, then {left} back, a day", ok and early["dp"] == s + 7 and mid["dp"] == 7 and mid["wager"] == row + 0x81 and b["dp"] == 7 + left and b["wager"] == 0 and g.day() == 11 and g.cards() == n
                  and b["under"][row] == (how == "won") and b["playing"] == 0, (early["dp"], mid["dp"], b, g.day()))
            g = T.Game(chip=g.chip()); g.map(); check("  the same after switching off", g.block()["dp"] == 7 + left and g.day() == 11)
        g, ok = wager(row, s - 1); g.shot(); check(f"  {s - 1} DP: refused", not ok and g.on(P_UNDER))
    g.sheet("eco_under_%d" % rows[0], 4)


def leaving():
    g, ok = wager(1, 600); g.press("a", 60); chip = g.chip(); g = T.Game(chip=chip); g.map(); b = g.block(); check("switched off while the opponent still talks: nothing is lost", b["dp"] == 600 and b["playing"] == 0 and b["wager"] == 0 and g.day() == 10, b)
    g, ok = wager(1, 600); g.press("a", 60); g.to_duel(); g = T.Game(chip=g.chip()); said = g.until(lambda: g.page() == P_SAY, "", 40); g.run(200); g.shot(); g.map(); b = g.block()
    check("switched off in the duel: the stake is lost, and it is said", said and b["dp"] == 100 and b["playing"] == 0 and b["wager"] == 0, (said, b))
    g = T.Game(chip=g.chip()); g.map(); check("  only once", g.block()["dp"] == 100)
    g.sheet("eco_leaving")


def hidden():
    g, ok = wager(3, 5000, under=(7, 0, 0)); g.shot(); check("the hidden champion after 7 victories: not yet", not ok)
    g, ok = wager(3, 5000, under=(7, 1, 0)); n = g.cards(); g.press("a", 60); g.end("won"); g.until(lambda: g.on(P_DONE), "a", 60); g.shot(); b = g.block(); settle_down(g); e = g.block()
    check("  after 8: won, 1,000 DP more, the prize and four cards", ok and e["dp"] == 6000 and e["hidden"] == 1 and name_of(b["card"][0]) == E["underground"]["hidden_prize"] and g.cards() == n + 5, (e, g.cards() - n))
    g, ok = wager(3, 5000, under=(7, 1, 0), hidden=1); n = g.cards(); g.press("a", 60); g.end("won"); settle_down(g); check("  a second time: only DP", g.block()["dp"] == 6000 and g.cards() == n, g.cards() - n)
    g.sheet("eco_hidden")


def rewards():
    """The Expanded Championship's own events."""
    g = T.Game(1, blk=blk(pending=1, called=1)); g.overview(); g.item(2); g.end("won"); settle_down(g); check("first victory over a boss: 750 DP", g.block()["dp"] == 750, g.block()["dp"])
    g = T.Game(1, blk=blk(pending=1, called=1, beaten=1, times=(4,) + (0,) * 15)); g.overview(); g.item(2); g.end("won"); settle_down(g); check("the fifth: 200 + 250 DP", g.block()["dp"] == 450, g.block()["dp"])
    g = T.Game(3, blk=blk(beaten=511, ladder=8)); Q.page(g, P_LADDER); g.press("a", 60); g.end("won"); settle_down(g); check("the Ladder's last step: 200 + 250 + 500 DP", g.block()["dp"] == 950, g.block()["dp"])
    Q.names()
    for again, dp in ((0, 250), (1, 50)):
        g, q = Q.challenge(8, again=again, deck=lambda g: Q.main_deck(g, {c: 3 for c in Q.pool(lambda s: 1)})); before = g.block()["dp"]; g.end("won"); settle_down(g); check(f"a challenge{' again' * again}: {dp} DP", g.block()["dp"] - before == dp, g.block()["dp"])
    g = T.Game(3, blk=blk()); g.map(); Q.page(g, P_SETS); Q.own(g, [Q.N[c] for c in Q.CITY["collection"][0]["cards"]]); g.press("a", 40); check("a collection: 375 DP", g.block()["dp"] == 375)


def tournament(day, points, rounds, how="won"):
    """The game's own tournaments, best of three, by its own way in: A on a place, then the tournament's mark. -> (kind, duels, DP, day) of each round"""
    g = T.Game(day, points=points, blk=blk(dp=0)); got = []; M = 0x0201F8B0; kind = lambda: g.u32(0x030048BC) >> 2 & 7
    for r in range(rounds):
        g.map(); now, before = g.day(), g.block()["dp"]
        p = (now // 7) % 14 if rounds == 1 else 13 if points else 0                     # Saturday's moves; the Challenge Cup is at the last place, the K.C. Cup at the first
        stand(g, p); g.press("a", 40); g.shot()
        for k in ("down", "right", "left", "up"):
            if g.u8(M + 0xB29) & 7 == 3: break
            g.press(k, 20)
        g.shot(); what, duels = 0, 0
        for k in range(700):
            event, step = g.u8(0x030048B8), g.u8(0x030048B9)
            if g.day() != now and event == 3: break
            if g.dueling() and g.day() == now:
                what = kind(); g.run(120); g.shot(); g.write(SIDE(how == "won"), b"\0\0"); duels += 1; g.run(10); g.until(lambda: not g.dueling(), "a", 40, 14)
            g.press("b" if event == 32 and step == 3 or step > 9 and k % 5 > 2 else "a", 18)      # step 3: the deck between two duels, B leaves it; later the prize
        g.map(); got.append((what, duels, g.block()["dp"] - before, g.day() - now))
    return g, got
def started(g, event, won, duels=0):                                # an event of the day's list, begun by its number, as nothing on the map leads there on a chosen day
    g.write(0x030048BC, struct.pack("<I", g.u32(0x030048BC) & ~(31 << 12 | 7 << 2) | 6 << 12 | 4 << 2)); g.write(0x030048B8, bytes([event, 0])); now = g.day()
    for i in range(160):
        if g.dueling(): g.run(120); g.write(SIDE(won), b"\0\0"); g.run(10); g.until(lambda: not g.dueling(), "a", 40, 14)
        if g.day() == now + 1 and g.u8(0x030048B8) == 3: break
        g.press("b" if i % 5 > 2 else "a", 18)
    g.run(60)
def limits():
    for won, dp in ((True, 150), (False, 0)):
        g = T.Game(10, blk=blk(dp=0)); g.map(); started(g, 42, won); b = g.block(); check(f"limitation test {'passed' if won else 'failed'}: {dp} DP", (g.day(), b["dp"] + b["money"]) == (11, dp), (g.day(), b))
def raid():
    """The game does not save between a raid's duels until the next one begins."""
    g = T.Game(10, blk=blk(dp=0)); g.map(); chips = []
    for k in range(3):
        g.write(0x02011C20 + 0x215A, bytes([g.u8(0x02011C20 + 0x215A) & 0xF0 | k + 1])); started(g, 36, True); b = g.block(); chips.append(g.chip())
        check(f"raid, duel {k + 1} won: 150 DP more, paid or promised", (g.day(), b["dp"] + b["money"]) == (11 + k, 150 * (k + 1)), (g.day(), b))
    ordinary(g, "won"); g.map(); g.run(60); b = g.block(); check("the day after, all are paid", b["dp"] - 450 in (50, 100, 200) and not b["money"], b)
    for k, c in enumerate(chips):
        h = T.Game(chip=c); h.map(); h.run(60); b = h.block(); check(f"  switched off after duel {k + 1}: as many DP as saved days", b["dp"] == 150 * (h.day() - 10) and not b["money"], (h.day(), b))


def saturday():
    g, got = tournament(6, 0, 1); check("Saturday tournament won, two duels: 150 + 150 DP", got == [(1, 2, 300, 1)], got); g.run(20); g.shot()
    g, got = tournament(6, 0, 1, "lost"); check("  lost: nothing", got == [(1, 2, 0, 1)], got); g.sheet("eco_saturday", 6)
def cup_1():
    g, got = tournament(89, 200, 3); check("Challenge Cup, three rounds: 150, 150, 150 + 500 DP", got == [(2, 2, 150, 1), (2, 2, 150, 1), (2, 2, 650, 1)], got); g.sheet("eco_cup_1", 6)
def cup_2():
    g, got = tournament(166, 0, 3); check("K.C. Cup, three rounds: 150, 150, 150 + 500 DP", got == [(3, 2, 150, 1), (3, 2, 150, 1), (3, 2, 650, 1)], got); g.sheet("eco_cup_2", 6)


PARTS = dict(screens=screens, data=data, wins=wins, cut=cut, old_save=old_save, packs=packs, singles=singles, relics=relics, moves=moves, under_1=lambda: under((0,)), under_2=lambda: under((1,)), under_3=lambda: under((2,)), leaving=leaving, hidden=hidden,
             rewards=rewards, limits=limits, raid=raid, saturday=saturday, cup_1=cup_1, cup_2=cup_2)
if __name__ == "__main__": T.main(__doc__, PARTS)
