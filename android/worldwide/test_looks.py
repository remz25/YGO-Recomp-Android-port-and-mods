#!/usr/bin/env python3
"""The duel mats and card backs of looks.toml in an emulator (mGBA): the lists, what brings each one, how they look in a duel, the save.
usage: test_looks.py <finished .gba> <saved game> [parts] [--pictures folder]        parts: see PARTS at the end"""
import os, struct, sys, tomllib
import test_wwe as T
from test_wwe import *
from test_city import page
from test_converge import *
from test_progress import record
import looks as L
LOOKS = tomllib.load(open(os.path.join(T.HERE, "looks.toml"), "rb")); MATS, BACKS = LOOKS["mat"], LOOKS["back"]
QUESTS = [len(q["stage"]) for q in tomllib.load(open(os.path.join(T.HERE, "quests.toml"), "rb"))["quest"]]
BOSSES, OLD, FIRST = 9, 7, 64
LEGACY = 1 << 12
OWN = lambda k: [T.ROM[a:a + 512] for a in [L.TILES + 512 * k for k in range(4)] + [L.TILES + L.DECK]][k]
FIELD, HAND = [0x06004000 + 32 * (112 + 16 * k) for k in range(4)] + [0x06004000 + 32 * 560], [0x06010000 + 32 * (64 + 16 * k) for k in range(4)]
def plain(b): return [c & 0x7FFF for c in struct.unpack(f"<{len(b) // 2}H", b)]
def built():                                                        # the finished ROM's own tables
    r = open(sys.argv[1], "rb").read(); w = lambda a: struct.unpack_from("<I", r, a)[0] & 0x1FFFFFF; s = lambda a: r[a:r.index(b"\0", a)].decode("latin1"); m, b = struct.unpack_from("<2I", r, L.AT)
    mats = [(w(a), s(w(a + 4)), s(w(a + 8))) for a in range(L.AT + 8, L.AT + 8 + 16 * m, 16)]; at = L.AT + 8 + 16 * m
    return r, mats, [(r[a:a + 32], w(a + 32), s(w(a + 36)), s(w(a + 40))) for a in range(at, at + 48 * b, 48)]


def table():
    r, mats, backs = built()
    check("every mat and every back is there, in order", [m[1] for m in mats] == [m["name"] for m in MATS] and [b[2] for b in backs[OLD:]] == [b["name"] for b in BACKS] and len(backs) == OLD + len(BACKS))
    check("no picture twice", len({r[m[0] + 0x30:m[0] + 0x230] for m in mats}) == len(mats) and len({r[b[1]:b[1] + 2560] for b in backs[OLD:]}) == len(BACKS))
    check("the first back is the game's own", plain(backs[0][0][2:]) == plain(T.ROM[L.COLOURS + 2:L.COLOURS + 32]) and backs[0][1] == 0)
    check("white, greys and black stay in all of them", all(b[0][24:] == T.ROM[L.COLOURS + 24:L.COLOURS + 32] for b in backs))
    same = lambda a, b: all((not x & 15) == (not y & 15) and (not x >> 4) == (not y >> 4) for x, y in zip(a, b))
    check("every view keeps the outline of the card", all(same(r[b[1] + 512 * k:b[1] + 512 * k + 512], OWN(k)) for b in backs[OLD:] for k in range(5)))
    check("the hints have room", all(len(x) <= 44 for x in [m[2] for m in mats] + [b[3] for b in backs]), [x for x in [m[2] for m in mats] + [b[3] for b in backs] if len(x) > 44])


def feats():
    yield "nothing", dict(), dict()
    for i in range(7): yield f"master {i}", dict(), dict(masters=1 << i, masters_told=(1 << i) * 3)
    for i in range(3): yield f"quest {i}", dict(quest=tuple(QUESTS[k] if k == i else 0 for k in range(3))), dict()
    yield "quests short of one stage", dict(quest=tuple(q - 1 for q in QUESTS)), dict()
    yield "pharaoh", dict(themed=LEGACY), dict()
    yield "champion", dict(titles=1), dict()
    yield "ladder", dict(crowns=1), dict()
    yield "themed 0 1 8", dict(themed=0b100000011), dict()
    yield "themed 2 3 4 5 6 7", dict(themed=0b011111100), dict()
    yield "themed, one missing of each", dict(themed=0b001111101), dict()
def expected(name, l):
    (k, v), = l["by"].items()
    return name == (k if v is True else f"themed {' '.join(map(str, v))}" if k == "themed" else f"{k} {v}")
def unlocks(part):
    for name, blk_, events in list(feats())[part::4]:
        g = T.Game(3, blk=dict(blk_), events=events, more=record(**T.NOTHING_LEFT)); g.map()
        for which, field, start, all_ in ((P_MAT, "mat", FIRST, MATS), (P_BACK, "back", OLD, BACKS)):
            page(g, which); got = set(); skip = 1 + BOSSES if which == P_MAT else OLD
            for i in range(skip + len(all_)):
                g.press("a", 12); v = g.block()[field]
                if v >= start: got.add(v - start)
                g.press("down", 8)
            if which == P_MAT: g.shot()
            want = {i for i, l in enumerate(all_) if expected(name, l)}; gold = which == P_BACK and name == "pharaoh"
            check(f"{name}: {field}s {sorted(all_[i]['name'] for i in want)}", got == want and (not gold or 1), (got, want)); check("  the list goes round", g.u8(T.CURSOR) == 0, g.u8(T.CURSOR))
            for _ in range(3): g.press("b", 50)
            g.map()
    g.sheet(f"looks_unlocks{part}", 3)


def menu():
    """Preview, scrolling, choosing, the save."""
    r, mats, backs = built()
    g = T.Game(3, blk=dict(beaten=0b10), events=dict(masters=0b10, masters_told=0b110)); g.map(); page(g, P_MAT); pal = lambda k: g.read(0x05000080 + 32 * k, 32); g.shot()
    check("the preview: the game's own field and back", plain(pal(1)[2:]) == plain(T.ROM[L.COLOURS + 2:L.COLOURS + 32]))
    g.press("down", 20); g.shot(); check("  a boss not beaten: no preview", len(g.pictures[-1].convert("RGB").crop((162, 70, 234, 100)).getcolors()) == 1)
    for _ in range(1 + BOSSES): g.press("down", 12)
    g.run(10); g.shot(); check("  a mat: its colours", pal(0) == r[mats[1][0] + 8:mats[1][0] + 40]); g.press("a", 30); check("  chosen", g.block()["mat"] == FIRST + 1, g.block()["mat"])
    g.press("down", 20); g.shot(); check("  one not earned: shown all the same", pal(0) == r[mats[2][0] + 8:mats[2][0] + 40]); g.press("a", 30); check("  but refused", g.block()["mat"] == FIRST + 1)
    g.press("b", 60); check("back in the menu: the layer is off", g.on(P_CITY) and g.u16(0x04000000) == 0x100); g.shot(); g.press("down", 10); g.press("a", 60)
    for _ in range(OLD + 1): g.press("down", 12)
    g.press("a", 30); g.shot(); check("a back: chosen, with the mat behind it", g.block()["back"] == OLD + 1 and pal(1) == backs[OLD + 1][0] and pal(0) == r[mats[1][0] + 8:mats[1][0] + 40])
    for _ in range(3): g.press("b", 50)
    g.map(); h = T.Game(chip=g.chip()); h.map(); b = h.block(); check("both are in the save", (b["mat"], b["back"]) == (FIRST + 1, OLD + 1), b)
    h.to_duel(); h.run(60); h.shot(); check("  and in the next duel", h.dueling() and h.read(HAND[0], 512) == r[backs[OLD + 1][1]:][:512]); g.pictures += h.pictures if h.pictures is not g.pictures else []; g.sheet("looks_menu", 4)


def duel(part):
    """Every back in a duel: all five views on the field and in the hand, and nothing else in the picture memory."""
    r, mats, backs = built(); ref = None
    for k in [0] + list(range(OLD, OLD + len(BACKS)))[part::3]:
        g = T.Game(3, blk=dict(points=1200, rank=7, back=k)); g.map(); g.to_duel(); g.run(60); v = g.read(0x06000000, 0x18000); at = backs[k][1]
        if not k: ref = v; continue
        ours = [r[at + 512 * i:at + 512 * i + 512] for i in range(5)]
        check(f"{backs[k][2]}: field, hand and deck", [g.read(a, 512) for a in FIELD] == ours and [g.read(a, 512) for a in HAND] == ours[:4], [i for i, a in enumerate(FIELD + HAND) if g.read(a, 512) != (ours + ours[:4])[i]])
        check("  colours", g.read(0x05000022, 30) == g.read(0x05000202, 30) == backs[k][0][2:])
        mine = [a - 0x06000000 for a in FIELD + HAND]; other = [i for i in range(0, 0x18000, 32) if v[i:i + 32] != ref[i:i + 32] and not any(a <= i < a + 512 for a in mine)]
        check("  nothing else has changed", len(other) == 0, (len(other), [hex(i) for i in other[:6]])); g.shot()
    g.sheet(f"looks_duel{part}", 5)


def play():
    """Set from the hand, attacked and turned over, in the opponent's turn: the new back stays in all of it."""
    from test_others import hand, SET
    r, mats, backs = built(); d = Duel(later=True); g = d.g; k = OLD + 1; ours = [r[backs[k][1] + 512 * i:][:512] for i in range(5)]
    where = FIELD + HAND; want = ours + ours[:4]; whole = lambda: [g.read(a, 512) for a in where] == want
    names_ = {T.ROM[0x385524 + 64 * n:][:64].split(b"\0")[0].decode("latin1").strip(): n for n in range(1086, 0, -1)}; wolf, sogen = names_["Silver Fang"], names_["Sogen"]
    def case(*a, **w):
        d.case(*a, **w, deck=[wolf] * 9); g.write(0x0202E06E, [FIRST + 1, k]); to(g, 0, 0, 1); g.press("a", 40); g.press("a", 60); g.press("b", 60); g.press("b", 30); g.shot()       # a look at a card: all of it is drawn anew
    case([0, wolf], [-wolf, -wolf, 0, -wolf], [-sogen], [-sogen, -sogen], hand=[wolf, sogen]); check("cards set on both sides", whole())
    ok = hand(d, 0, SET); g.press("a", 20); g.shot(); g.run(15); g.shot(); g.run(80); g.shot(); check("one more from the hand", ok and on_field(g, 0)[0] == wolf and whole(), on_field(g, 0))
    d.case([wolf], [-wolf], [-sogen], [-sogen], deck=[wolf] * 9); g.write(0x0202E06E, [FIRST + 1, k]); g.run(30); seen, bad, run = [], [], g.run
    def watched(n, k=""):                                               # two frames at a time: which backs lie there while the field is on the screen
        for _ in range(0, n, 2):
            run(2, k)
            if len(set(bytes(g.picture[0])[::97])) > 12: (bad if any(g.read(a, 512) == OWN(v) for v, a in enumerate(FIELD)) else seen).append(1)
            if len(seen) % 25 == 0: g.shot()
    g.run = watched; battle(d, 0, 0); del g.run
    g.run(60); g.shot(); check("a set monster attacked and turned over: never the game's own back in between", len(seen) > 150 and not bad and not on_field(g, 1)[0], (len(seen), len(bad), on_field(g, 1))); check("  and afterwards", whole())
    case([0, wolf], [-wolf], [-sogen], [-sogen], hand=[wolf, sogen])
    for i in range(3): g.press("b", 50); g.press("a", 60)
    for i in range(24):
        g.run(25)
        if i % 4 == 0: g.shot()
        if message(g): g.press("a", 20)
    check("in the opponent's turn", whole(), phase(g)); g.sheet("looks_play", 5)


PARTS = dict(table=table, menu=menu, play=play, **{f"unlocks{i}": lambda i=i: unlocks(i) for i in range(4)}, **{f"duel{i}": lambda i=i: duel(i) for i in range(3)})
if __name__ == "__main__": T.main(__doc__, PARTS)
