#!/usr/bin/env python3
"""Tries the Battle City screen in an emulator (mGBA).   usage: test_city.py <finished .gba> <saved game> [parts] [--pictures folder]"""
import os, struct, tomllib
import test_wwe as T
from test_wwe import *
from test_converge import name_of, on_field, points
CITY = tomllib.load(open(os.path.join(T.HERE, "city.toml"), "rb"))
P = CITY["points"]
N = {}
for n in range(1144, 0, -1): N[name_of(n) if n > 1086 else None] = n
def names():
    for n in range(1086, 0, -1): N[T.ROM[0x385524 + 64 * n:][:64].split(b"\0")[0].decode("latin1").strip()] = n
PLACE = lambda n: SAVE + 8 + 4 * n
ALL = (1 << 9) - 1


def page(g, which):
    """From the map to a page of the Battle City screen."""
    if not g.overview(): return False
    g.item(6); g.until(lambda: g.on(P_CITY), "", 20)
    for _ in range(which - P_CITY - 1): g.press("down", 10)
    if which != P_CITY: g.press("a", 40)
    return g.until(lambda: g.on(which), "", 20)
def row(g, i):
    for _ in range(i): g.press("down", 10)
    g.run(10); g.shot()
def own(g, cards):
    for c in cards: g.write(PLACE(c), [1])


def pages():
    names(); g = T.Game(3, blk=dict(points=200, money=57, rank=3, victories=23, beaten=0b111, times=(5, 1, 1) + (0,) * 13, challenges=0b101, titles=1))
    for q in range(P_CITY, P_BACK + 1):
        ok = page(g, q); g.shot()
        for _ in range(13): g.press("down", 8)
        g.shot(); check(f"page {q} opens", ok)
        g.press("b", 50)
        if q != P_CITY: check("  B: back to the menu, on the same line", g.on(P_CITY) and g.u8(OURS + 135) == q - P_CITY - 1, g.u8(OURS + 135)); g.press("b", 50)
        check("  B: back to the overview", g.until(lambda: g.on(P_WEEK), "", 10)); g.press("b", 50)
    g.map(); check("nothing of it took a day", g.day() == 3)
    g.sheet("city_pages", 4)


def rank():
    g = T.Game(3, blk=dict(points=29, money=29, victories=9, pending=1, called=1)); g.map()
    before = g.block(); ordinary(g, "won"); g.map(); b = g.block()
    check("a victory counts, even while a boss is waiting", (b["points"], b["money"], b["victories"]) == (31, 31, 10), b)
    check("the new rank is announced once", b["rank"] == 1, b["rank"]); g.shot()
    ordinary(g, "lost"); g.map(); check("a defeat costs nothing and brings nothing", g.block()["points"] == 31)
    g = T.Game(3, blk=dict(points=9999, money=9999, rank=7)); g.map(); ordinary(g, "won"); g.map(); b = g.block(); check("points stop at 9999", b["points"] == b["money"] == 9999, b)
    g.sheet("city_rank")


def shop():
    names(); g = T.Game(3, blk=dict(money=26, points=26, beaten=1)); n = g.cards()
    page(g, P_SHOP); row(g, 1); g.press("a", 60); seen = g.block()
    check("bought: 10 points less, 5 cards owed, in one store", seen["money"] == 16 and seen["reward"] and seen["points"] == 26, seen)
    chip = g.chip(); g.shot(); g.until(lambda: g.mode() in ("day", "map"), snap=6); g.map()
    kinds = [struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * c)[0] >> 20 & 31 for c in seen["card"]]
    check("5 cards of the pack's Type came, all different", g.cards() == n + 5 and set(kinds) == {18} and len(set(seen["card"])) == 5, (g.cards() - n, kinds))
    check("no day has passed", g.day() == 3); left = g.block()
    check("nothing is owed anymore", left["reward"] == 0 and left["money"] == 16, left)
    page(g, P_SHOP); row(g, 11); g.press("a", 60); g.until(lambda: g.mode() in ("day", "map")); g.map()
    theme = {N[c] for c in CONFIG["boss"][0]["theme"]}
    check("the pack of a beaten boss: 15 points, its cards", g.block()["money"] == 1 and set(g.block()["card"]) <= theme, g.block())
    page(g, P_SHOP); row(g, 0); g.press("a", 60); check("too few points: refused", g.on(P_SHOP) and g.block()["money"] == 1 and g.block()["reward"] == 0)
    g = T.Game(chip=chip); m = g.cards(); g.until(lambda: g.mode() in ("day", "map") and g.block()["reward"] == 0); g.map()
    check("switched off after buying: the cards still come, once", g.cards() == m + 5 and g.block()["money"] == 16, (g.cards() - m, g.block()))
    g = T.Game(3, blk=dict(money=99, beaten=1)); page(g, P_SHOP); row(g, 12); g.press("a", 60); check("the pack of a boss not beaten: refused", g.on(P_SHOP) and g.block()["money"] == 99)
    g.sheet("city_shop")


def sets():
    names(); g = T.Game(3, blk=dict(points=20)); g.map()
    skulls = [N[c] for c in CITY["collection"][0]["cards"]]
    page(g, P_SETS); row(g, 0); g.press("a", 40); check("incomplete: nothing", g.block()["sets"] == 0)
    own(g, skulls); g.press("a", 40); b = g.block(); g.shot()
    check("complete: 15 points", b["sets"] == 1 and b["points"] == 35 and b["money"] == 15, b)
    g.press("a", 40); check("  only once", g.block()["points"] == 35)
    g.sheet("city_sets")


def mat():
    g = T.Game(3, blk=dict(beaten=0b10)); g.map(); page(g, P_MAT); row(g, 1); g.press("a", 40); check("the field of a boss not beaten: refused", g.block()["mat"] == 0)
    g.press("down", 10); g.press("a", 40); g.shot(); check("chosen", g.block()["mat"] == 2)
    for _ in range(3): g.press("b", 50)
    g.map(); chip = g.chip(); own_ = lambda: g.read(0x05000000, 0x200)
    looks = []
    for m in (2, 0):
        g = T.Game(chip=chip) if m else T.Game(3); g.map(); g.to_duel(); g.shot(); looks.append(g.pictures[-1].tobytes())
        check(f"an ordinary duel begins with mat {m}", g.dueling()); 
        if m: g.end("won"); g.map(); check("  and ends as ever", g.block()["victories"] == 1)
    check("the two look different", looks[0] != looks[1])
    g.sheet("city_mat")


def backs():
    g = T.Game(3, blk=dict(points=100, rank=2)); g.map(); page(g, P_BACK); row(g, 3); g.press("a", 40); check("a colour of a higher rank: refused", g.block()["back"] == 0)
    g.press("up", 10); g.press("a", 40); check("one of the own rank: chosen", g.block()["back"] == 2)
    seen = []
    for k in range(6):
        g = T.Game(3, blk=dict(points=1200, rank=7, back=k)); g.map(); g.to_duel(); g.shot(); p = g.read(0x05000020, 32); seen.append(p)
        check(f"colours {k}: field and hand alike, the rest of the palette untouched", p == g.read(0x05000200, 32) and p[24:] == T.ROM[0x9AEEAC:0x9AEEB4])
    check("six different ones, the first is the game's", len(set(seen)) == 6 and seen[0] == T.ROM[0x9AEE94:0x9AEEB4])
    g.sheet("city_backs", 4)


def challenge(i, how="won", again=False, deck=None):
    """-> game after it"""
    q = CITY["challenge"][i]
    g = T.Game(3, blk=dict(challenges=again << i, rank=7)); g.map()
    if deck: deck(g)
    page(g, P_CHALLENGES); row(g, i); g.press("a", 60)
    return g, q
def main_deck(g, cards):                                            # the player's deck: exactly these
    for c in range(1, 1145):
        t = g.u32(PLACE(c)); g.write(PLACE(c), struct.pack("<I", t & 0xFFFF0000 | t & 0x33FF))
    for c, n in cards.items(): g.write(PLACE(c), struct.pack("<I", g.u32(PLACE(c)) | n << (14 if struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * c)[0] >> 18 & 3 == 2 and c not in SPELLS else 10)))
SPELLS = set()
def pool(f, k=14):
    out = []
    for n in range(1, 1087):
        s = struct.unpack_from("<I", T.ROM, 0xC00000 + 4 * n)[0]
        if f(s) and s >> 18 & 3 == 0 and s >> 25 & 15 < 5 and s >> 9 & 511 > 0 and s >> 20 & 31 < 21: out.append(n)
    return out[:k]


def rules():
    names(); trap, spell, fusion = N["Waboku"], N["Sogen"], N["Flame Swordsman"]
    SPELLS.update((trap, spell))
    cases = {"no Spells": (lambda s: 1, spell), "no Traps": (lambda s: 1, trap), "low Levels": (lambda s: 1, N["Summoned Skull"]), "no Fusion Deck": (lambda s: 1, fusion),
             "Dragon": (lambda s: s >> 20 & 31 == 1, N["Skull Servant"]), "WATER": (lambda s: s >> 29 == 3, N["Skull Servant"])}
    for i, q in enumerate(CITY["challenge"]):
        if q.get("rule") not in cases: continue
        f, bad = cases.pop(q["rule"]); good = {c: 3 for c in pool(f)}
        for what in ("bad", "good"):
            deck = dict(good)
            if what == "bad": deck[bad] = 1
            g, _ = challenge(i, deck=lambda g: main_deck(g, deck))
            shut = g.on(P_CHALLENGES)
            if what == "bad": check(f"{q['rule']}: a deck with one wrong card is refused", shut and g.block()["playing"] == 0)
            else: check(f"{q['rule']}: a deck that keeps to it duels", not shut and g.to_duel() and g.block()["playing"] == 3, (shut, g.block()["playing"]))
    check("all kinds tried", not cases, cases); g.sheet("city_rules", 4)


def duels(which):
    names()
    for i in which:
        q = CITY["challenge"][i]
        g, _ = challenge(i, deck=lambda g: main_deck(g, {c: 3 for c in pool({"Dragon": lambda s: s >> 20 & 31 == 1, "Machine": lambda s: s >> 20 & 31 == 7, "WATER": lambda s: s >> 29 == 3, "EARTH": lambda s: s >> 29 == 5}.get(q.get("rule"), lambda s: 1))}))
        n = g.cards(); ok = g.to_duel(); g.run(200); g.shot()
        lp = (g.u16(SIDE(0)), g.u16(SIDE(1))); there = on_field(g, 1)[:5]
        check(f"{q['name']}: against {q['duelist']}, Life Points", ok and g.u32(0x0300487C + 0x40 - 0x40) is not None and lp == (q.get("you", 8000), q.get("foe", 8000)), lp)
        for _ in range(3 * ('start' in q)): g.press('up', 20)
        if "start" in q: g.shot(); check(f"  {q['start']} is there, on the opponent's side", N[q["start"]] in there and not any(on_field(g, 0)[:5]), there)
        g.end("won"); g.map(); b = g.block()
        check("  won: 15 points, the prize, 5 cards, a day", b["points"] == 15 and b["challenges"] == 1 << i and b["card"][0] == N[q["prize"]] and g.cards() == n + 5 and g.day() == 4, (b, g.cards() - n, g.day()))
    g.sheet("city_duels_%d" % which[0], 4)


def played(i):
    """The computer plays a Legend to the end against a player who only draws and ends the turn."""
    import test_converge as V
    names(); g, q = challenge(i, deck=lambda g: main_deck(g, {c: 3 for c in pool(lambda s: 1)})); g.to_duel()
    over = lambda: g.mode() != "ours" or g.page() != P_DUEL
    last, still, turn = None, 0, 0
    for k in range(6000):
        if over() or still > 250: break
        now = g.u16(V.TURN), V.phase(g); turn = max(turn, now[0])
        still = 0 if now != last else still + 1; last = now
        side, part = V.phase(g)
        if side and still > 120: g.press(("b", "right", "a", "start", "a")[k % 5], 30)
        elif side: g.press("a", 8) if V.message(g) else g.run(12)
        elif part < 2 and not V.message(g): V.to(g, 0, 13); g.press("a", 16)
        elif V.quiet(g): g.press("b", 50); g.press("a", 40)
        else: g.press("a" if k % 3 else "b", 12)
    ended = over(); g.map(); b = g.block()
    check(f"{q['name']}: played to the end by the computer (turn {turn}), lost, a day", ended and b["points"] == 0 and b["playing"] == 0 and g.day() == 4, (last, still, b))


def again():
    names(); d = lambda g: main_deck(g, {c: 3 for c in pool(lambda s: 1)})
    g, q = challenge(8, deck=d); g.to_duel(); g.run(200); g.shot()
    for k in ('up', 'up', 'up'): g.press(k, 20)
    g.shot(); g.sheet('city_half'); g.pictures.clear()
    g, q = challenge(8, again=True, deck=d); n = g.cards(); g.end("won"); g.map(); b = g.block()
    check("won again: 3 points, no pack", b["points"] == 3 and g.cards() == n and g.day() == 4, (b, g.cards() - n))
    for how in ("lost", "drawn"):
        g, q = challenge(8, deck=d); g.end(how); g.map(); b = g.block(); check(f"{how}: nothing, but the day", b["points"] == 0 and b["challenges"] == 0 and g.day() == 4, b)
    g, q = challenge(8, deck=d); g.to_duel(); g = T.Game(chip=g.chip()); g.map(); b = g.block()
    check("switched off in the middle: nothing won, nothing lost", b["playing"] == 0 and b["challenges"] == 0 and g.day() == 3, b)


def ladder(steps=(0, 3)):
    names(); order = [next(i for i, b in enumerate(CONFIG["boss"]) if b["duelist"] == d) for d in CITY["ladder"]["order"]]
    if 8 not in steps:
        g = T.Game(3, blk=dict(beaten=ALL ^ 4)); page(g, P_LADDER); g.shot(); g.press("a", 60); check("closed until all bosses are beaten", g.on(P_LADDER) and not g.block()["playing"])
    for step in steps:
        g = T.Game(3, blk=dict(beaten=ALL, ladder=step, rank=7, wins=2, times=(1,) * 9 + (0,) * 7)); n = g.cards()
        page(g, P_LADDER); g.shot(); g.press("a", 60); ok = g.to_duel(); g.run(200); g.shot()
        check(f"step {step + 1}: the boss has {CITY['ladder']['points'][step]} Life Points", ok and g.u16(SIDE(1)) == CITY["ladder"]["points"][step] and g.u16(SIDE(0)) == 8000, g.u16(SIDE(1)))
        g.end("won"); g.until(lambda: g.mode() in ("day", "map"), snap=8); g.map(); b = g.block()
        want = (step + 1, 0, 10) if step < 8 else (0, 1, 60)
        check("  won: one step on, a pack, points", (b["ladder"], b["crowns"], b["points"]) == want and g.cards() == n + 5 and b["times"][order[step]] == 2 and b["wins"] == 2, (b, g.cards() - n))
    if 8 in steps:
        g = T.Game(3, blk=dict(beaten=ALL, ladder=4, rank=7)); page(g, P_LADDER); g.press("a", 60); g.end("lost"); g.map(); check("lost: the step stays", g.block()["ladder"] == 4 and g.day() == 4, g.block())
    g.sheet("city_ladder_%d" % steps[0], 6)


def rival():
    g = T.Game(3, blk=dict(beaten=1, rank=7, times=(4,) + (0,) * 15)); g.overview(); g.item(3); g.until(lambda: g.on(P_BOSSES), "", 20); g.press("a", 60); g.run(200); g.shot()
    check("asked for again: words of their own first", g.page() == P_SAY); g.end("won"); g.until(lambda: g.page() == P_SAY, "", 100); g.run(300); g.shot(); g.map(); b = g.block()
    check("the fifth victory: 4 + 10 points", b["times"][0] == 5 and b["points"] == 14, b)
    g.sheet("city_rival")


PARTS = dict(pages=pages, rank=rank, shop=shop, sets=sets, mat=mat, backs=backs, rules=rules, duels_1=lambda: duels((0, 1, 2, 3, 4)), duels_2=lambda: duels((5, 6, 7, 8, 9)), duels_3=lambda: duels((10, 11, 12, 13)), played_1=lambda: played(11), played_2=lambda: played(12), played_3=lambda: played(13), again=again, ladder_1=ladder, ladder_2=lambda: ladder((8,)), rival=rival)
if __name__ == "__main__":
    T.main(__doc__, PARTS)
