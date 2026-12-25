"""Test of the deck recipes, duel fields, card backs and the starter deck (custom/custom.c): its menu is used with keys, its texts are read.

    pip install unicorn
    python3 cards/tests/deck_recipes.py path/to/your_rom.gba

The routines for pictures, fades and sounds are left out; those for the save memory are the game's own.
"""
import re, struct, sys, tomllib
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
from championship_emulator import *

SAVE, SRAM, C = 0x2010010, 0xE000000, 0x8D00000
MODE = struct.unpack_from("<I", ROM, 0xD00000)[0] | 1
FIELD = struct.unpack_from("<I", ROM, 0xD00008)[0] | 1
CHAMPIONSHIP = struct.unpack_from("<I", ROM, struct.unpack_from("<I", ROM, 0xD0000C)[0] - 0x8000000)[0]
KEY = dict(A=1, B=2, SELECT=4, START=8, RIGHT=16, LEFT=32, UP=64, DOWN=128, R=256, L=512)
SILENT = {0x808F374: 0, 0x808F618: 0, 0x808F5B8: 0, 0x808F5AC: 0, 0x8083A88: 1, 0x8083A10: 1, 0x80819B4: 0, 0x80828C8: 0, 0x8082A08: 0, 0x80858AC: 0}
FUSION = [c for c in range(1, 1139) if (w := struct.unpack_from("<I", ROM, 0x663A00 + 4 * c)[0]) >> 20 & 31 not in (21, 22) and w >> 18 & 3 == 2]
MAIN = [c for c in range(1, 1139) if c not in FUSION and not (struct.unpack_from("<I", ROM, 0x663A00 + 4 * c)[0] == 0)]


class PowerOff(Exception): pass


class Game(G):
    def __init__(self, sram=None, save=None):
        super().__init__()
        self.u.mem_map(0x5000000, 0x1000), self.u.mem_map(0x6000000, 0x20000)
        self.w(SRAM, sram or b"\xff" * 0x10000)
        if save is None:
            save = bytearray(0x14B0)
            save[4] = 1
            save[6:6 + 0x800] = b"\x03" * 0x800
            save[0x806:0x806 + 0x800] = b"\x03" * 0x800
        self.w(SAVE, save)
        self.texts, self.old, self.left, self.cut = [], [], None, False
        for at, result in SILENT.items():
            self.u.hook_add(UC_HOOK_CODE, self.skip, result, at, at)
        self.u.hook_add(UC_HOOK_MEM_WRITE, self.write, None, SRAM, SRAM + 0xFFFF)

    def skip(self, u, at, size, result):
        if at == 0x80819B4: self.texts = []
        if at == 0x80828C8:
            t = bytes(u.mem_read(u.reg_read(UC_ARM_REG_R3), 64)).split(b"\0")[0].decode("latin1")
            x, y = u.reg_read(UC_ARM_REG_R0), u.reg_read(UC_ARM_REG_R1)
            self.texts.append((x, y, u.reg_read(UC_ARM_REG_R2), t))
        u.reg_write(UC_ARM_REG_R0, result)
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    def write(self, u, kind, at, size, value, _):
        if self.left is None: return
        if self.left == 0 and not self.cut:
            self.cut, self.image = True, self.r(SRAM, 0x8000)       # all from here on is lost
        self.left -= 1

    def frame(self, key=0):
        self.w(0x3000044, struct.pack("<HH", key, key))
        self.call(MODE)

    def open(self):
        self.w(0x3000290, struct.pack("<I", MODE)), self.w(0x30046FB, [0])
        for _ in range(4): self.frame()
        return self

    def keys(self, *names):
        for n in " ".join(names).split():
            self.frame(KEY[n]), self.frame()
            for _ in range(6): self.r(0x30046FB, 1)[0] != 3 and self.r(0x3000290, 4) == struct.pack("<I", MODE) and self.frame()
        return self

    def sees(self, *wanted):
        shown = [t for *_, t in self.texts]
        for t in wanted: assert any(t in s for s in shown), (t, shown)
        return self

    def deck(self, d, cards=None):
        if cards is not None:
            self.w(SAVE + 0x100A + 256 * d, struct.pack("<128H", *cards, *[0] * (128 - len(cards)))), self.w(SAVE + 0x140A + 2 * d, struct.pack("<H", len(cards)))
        n = struct.unpack("<H", self.r(SAVE + 0x140A + 2 * d, 2))[0]
        return list(struct.unpack("<%dH" % n, self.r(SAVE + 0x100A + 256 * d, 2 * n)))

    def sram(self): return self.r(SRAM, 0x8000)
    def names(self): return {i + 1: r["name"] for i, r in enumerate(recipes(self.sram())) if r}


def recipes(sram):
    out = []
    for i in range(24):
        best = None
        for copy in range(2):
            b = sram[0x2400 + 0x1200 * copy + 192 * i:][:192]
            h = 0x1505
            for x in b[:188]: h = (h * 33 + x) & 0xFFFFFFFF
            if b[:2] == b"RD" and struct.unpack("<I", b[188:])[0] == h and (not best or b[4:8] > best["b"][4:8]):
                best = dict(b=b, name=b[8:24].split(b"\0")[0].decode(), cards=list(struct.unpack("<%dH" % b[3], b[24:24 + 2 * b[3]])))
        out.append(best if best and best["cards"] else None)
    return out


def test_save_load():
    main = [MAIN[i // 3 * 7 + 5] for i in range(60)]
    for cards in (main[:40], main, main + [FUSION[i // 3] for i in range(20)]):
        g = Game()
        g.deck(1, cards)
        campaign = g.r(SAVE, 0x14B0)
        g.open().sees("Convergence Championship", "Deck Recipes", "Duel Field")
        g.keys("DOWN A").sees("- empty -").keys("A DOWN A").sees("Recipe 1_").keys("SELECT START").sees("Dragon Deck", f"{min(len(cards), 60)}+{max(0, len(cards) - 60)}")
        assert g.r(SAVE, 0x14B0) == campaign, "saving a recipe must not change the campaign"
        g = Game(g.sram(), campaign)                                # after switching off
        g.deck(0, [])
        g.open().keys("DOWN A A").sees("Load into a deck").keys("A").sees("Main Deck", "Fusion Deck").keys("A").sees("Replace which deck?").keys("UP " * 0 + "A").sees("in your deck now")
        assert sorted(g.deck(0)) == sorted(cards) and g.deck(1) == cards
        after, before = bytearray(g.r(SAVE, 0x14B0)), bytearray(campaign)
        for a in (after, before): a[0x100A:0x110A] = bytes(256); a[0x140A:0x140C] = bytes(2); a[0x14AE:] = bytes(2)
        assert after == before, "loading may change the deck and nothing else"
        assert g.sram()[:0x14AE] == g.r(SAVE, 0x14AE), "and is saved"


def test_places():
    cards = [MAIN[i // 3] for i in range(40)]
    g = Game(); g.deck(0, cards)
    g.open().keys("DOWN A")
    for i in range(24):
        g.keys("A A", *["SELECT"] * (i % 5 + 1), "START", "DOWN")
    assert len(g.names()) == 24 and g.r(0xE000000 + 0x4800, 0x100) == b"\xff" * 0x100
    g.keys("A DOWN DOWN DOWN DOWN A").sees("All 24 places are taken.").keys("A")
    g.keys("UP A UP A").sees("Delete this recipe?").keys("B").sees("Load into a deck")
    assert len(g.names()) == 24
    g.keys("B A UP A A")                                            # delete the last one
    assert sorted(g.names()) == list(range(1, 24)), g.names()
    g.keys("DOWN A UP UP A")                                          # copy the first one: comes to the free place
    n = g.names()
    assert len(n) == 24 and n[24] == n[1] and recipes(g.sram())[23]["cards"] == cards
    g.keys("A DOWN DOWN A", *["B"] * 15, "A A R DOWN A START").sees("AA N")
    n = g.names()
    assert n[24] == "AA N" and n[1] != "AA N"
    assert Game(g.sram()).open().keys("DOWN A").sees(n[1]).names() == n
    g.keys("B A", *["B"] * 15, "START")                              # (an empty name gets the usual one)
    return g


def test_missing():
    a, b, c, f = MAIN[10], MAIN[20], MAIN[30], FUSION[0]
    rest = [MAIN[i // 3 + 100] for i in range(36)]
    g = Game(); g.deck(0, [a] * 3 + [b] * 2 + rest + [f])
    g.open().keys("DOWN A A A START")
    g.w(SAVE + 6 + a, [1]), g.w(SAVE + 0x806 + b, [0]), g.w(SAVE + 6 + f, [0])
    old = g.deck(0)
    g.keys("A A").sees("Not everything fits", "own 1", "limit 0", "own 0").keys("B").sees("Load into a deck")
    assert g.deck(0) == old
    g.keys("A A").sees("Missing cards are left out.").keys("A").sees("the deck is not ready")
    assert sorted(g.deck(0)) == sorted([a] + rest)
    assert recipes(g.sram())[0]["cards"] == [a] * 3 + [b] * 2 + rest + [f], "the recipe stays whole"


def test_bad_decks():
    for n, text in ((0, "This deck is empty."), (81, "This deck has more than 80 cards.")):
        g = Game(); g.deck(0, [MAIN[i // 3] for i in range(n)])
        g.open().keys("DOWN A A A").sees(text)
        assert not g.names()
    g = Game(); g.deck(0, [MAIN[i // 3] for i in range(39)])
    g.open().keys("A").sees("Your deck is not ready:")
    g.deck(0, [MAIN[i // 3] for i in range(40)])
    g.keys("A A")
    assert struct.unpack("<I", g.r(0x3000290, 4))[0] == CHAMPIONSHIP


def test_power_cut():
    cards = [MAIN[i // 3] for i in range(40)]
    g = Game(); g.deck(0, cards)
    g.open().keys("DOWN A A A SELECT START")
    before, new = g.sram(), [MAIN[i // 3 + 50] for i in range(43)]
    for n in list(range(0, 200, 3)) + [189, 190, 191, 192]:
        g = Game(before); g.deck(0, new)
        g.open().keys("DOWN A A DOWN DOWN DOWN A")
        g.left = n
        g.keys("A")
        image = g.image if g.cut else g.sram()
        got = Game(image).open().keys("DOWN A").sees("Dragon Deck") and recipes(image)[0]["cards"]
        assert got == (new if n >= 192 else cards), n                # the renaming afterwards is a write of its own
    for at in (0, 3, 5, 9, 30, 191):                                  # a damaged newest copy: the one before counts
        g = Game(before); g.deck(0, new); g.open().keys("DOWN A A DOWN DOWN DOWN A A")
        s = bytearray(g.sram())
        newest = max((0x2400, 0x3600), key=lambda p: s[p + 4]); s[newest + at] ^= 0x10
        assert recipes(s)[0]["cards"] == cards
        Game(bytes(s)).open().keys("DOWN A").sees("Dragon Deck", "40+0")
    g = Game(bytes(range(256)) * 256).open().keys("DOWN A").sees("- empty -")
    assert not g.names()


def test_fields():
    fields = tomllib.loads((HERE / "custom/fields.toml").read_text("utf-8"))["field"]
    pictures = struct.unpack_from("<7I", ROM, 0xC4EA4C)

    def behind(g, number=2):
        g.u.reg_write(UC_ARM_REG_R4, number)
        found = []
        h = g.u.hook_add(UC_HOOK_CODE, lambda u, at, *_: (found.append(u.reg_read(UC_ARM_REG_R3)), u.emu_stop()), None, 0x807A25C, 0x807A25C)
        g.w(0x50000A0, b"\x11" * 32), g.u.reg_write(UC_ARM_REG_SP, 0x3007E00)
        g.u.emu_start(FIELD, 0, count=200000), g.u.hook_del(h)
        return found[0]

    for k in range(7): assert behind(Game(), k) == pictures[k]
    for i, f in enumerate(fields):
        g = Game().open().keys("DOWN DOWN A", *["DOWN"] * (i + 1))
        is_open = not f.get("after") and not f.get("champion")
        g.sees(f["name"] if is_open else f["how"]).keys("A")
        assert (behind(g) != pictures[2]) == (is_open and f["picture"] != 2), f["name"]
        g = Game()
        for a, b in f.get("after", []):
            for o in range(a, b + 1): g.w(SAVE + 0x1412 + 4 * o + 1, [1])
        if f.get("champion"):
            b = bytearray(b"CVCH") + bytes(60); b[58] = 1; h = 0x1505
            for x in b[:60]: h = (h * 33 + x) & 0xFFFFFFFF
            b[60:] = struct.pack("<I", h); g.w(SRAM + 0x2100, b)
        g.open().keys("DOWN DOWN A", *["DOWN"] * (i + 1), "A").sees(f["name"], "chosen").keys("B").sees(f["name"], "Deck Recipes")
        p = behind(g)
        assert p == pictures[f["picture"]] if isinstance(f["picture"], int) else p >= C, f["name"]
        assert (g.r(0x50000A0, 32) != b"\x11" * 32) == ("mat" in f)
        for a, b in f.get("after", [])[:1]:
            g.w(SAVE + 0x1412 + 4 * a + 1, [0])
            g.open().keys("DOWN DOWN A").sees("To open it:")


def test_backs():
    backs = tomllib.loads((HERE / "custom/fields.toml").read_text("utf-8"))["back"]
    from_rom, seen = struct.unpack_from("<16H", ROM, 0x67838C), set()

    def shown(g):
        """The two palettes of cards face down once the duel's screen is set up."""
        g.w(0x5000020, struct.pack("<16H", *from_rom)), g.w(0x5000200, struct.pack("<16H", *from_rom))
        g.u.reg_write(UC_ARM_REG_R4, 2), g.u.reg_write(UC_ARM_REG_SP, 0x3007E00)
        h = g.u.hook_add(UC_HOOK_CODE, lambda u, *_: u.emu_stop(), None, 0x807A25C, 0x807A25C)
        g.u.emu_start(FIELD, 0, count=200000), g.u.hook_del(h)
        a, b = (struct.unpack("<16H", g.r(at, 32)) for at in (0x5000020, 0x5000200))
        assert a == b
        return a

    assert shown(Game()) == from_rom
    for i, b in enumerate(backs):
        g = Game().open().keys("DOWN DOWN DOWN A", *["DOWN"] * (i + 1)).sees(b["how"]).keys("A")
        assert shown(g) == from_rom
        g = Game()
        for first, last in b.get("after", []):
            for o in range(first, last + 1): g.w(SAVE + 0x1412 + 4 * o + 1, [1])
        if b.get("champion"):
            x = bytearray(b"CVCH") + bytes(60); x[58] = 1; h = 0x1505
            for c in x[:60]: h = (h * 33 + c) & 0xFFFFFFFF
            x[60:] = struct.pack("<I", h); g.w(SRAM + 0x2100, x)
        g.open().keys("DOWN DOWN DOWN A", *["DOWN"] * (i + 1), "A").sees(b["name"], "chosen").keys("B").sees(b["name"], "Card Back")
        p = shown(g)
        assert p[:5] == from_rom[:5] and p[12:] == from_rom[12:] and p[5:12] != from_rom[5:12]      # frames of cards use the others
        seen.add(p[5:12])
    assert len(seen) == len(backs)


def test_starter_deck():
    """The end of the game's routine that draws the decks of a new campaign: ours take their places."""
    want = tomllib.loads((HERE / "starter_decks.toml").read_text("utf-8"))["deck"]
    name = lambda c: (at := 0x56E00C + struct.unpack_from("<I", ROM, 0x58ACF4 + 24 * (c - 1) + 4)[0], ROM[at:ROM.index(0, at)].decode("latin1"))[1]
    for size in (40, 45):
        drawn = [MAIN[7 * i % 60 + 100 * d] for d in range(3) for i in range(size)]
        save = bytearray(0x14B0); save[4] = 1
        for i, c in enumerate(drawn):
            save[6 + c] += 1
            struct.pack_into("<H", save, 0x100A + 256 * (i // size) + 2 * (i % size), c)
        struct.pack_into("<3H", save, 0x140A, size, size, size)
        g = Game(save=save)
        stack = 0x3007D00; g.w(stack, struct.pack("<8I", *range(8, 16)))
        g.u.reg_write(UC_ARM_REG_SP, stack)
        stop = g.u.hook_add(UC_HOOK_CODE, lambda u, *_: u.emu_stop(), None, 0x8080754, 0x8080754)
        g.u.emu_start(0x808074C | 1, 0, count=200000), g.u.hook_del(stop)
        assert g.u.reg_read(UC_ARM_REG_PC) & ~1 == 0x8080754 and g.u.reg_read(UC_ARM_REG_SP) == stack + 12
        assert [g.u.reg_read(r) for r in (UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10)] == [8, 9, 10]
        now = g.r(SAVE, 0x14B0)
        own = [0] * 0x800
        for d in range(3):
            n = struct.unpack_from("<H", now, 0x140A + 2 * d)[0]
            cards = struct.unpack_from("<128H", now, 0x100A + 256 * d)
            if d < len(want):
                found = {}
                for c in cards[:n]: found[name(c)] = found.get(name(c), 0) + 1
                assert found == {k: v for group in ("monsters", "spells", "traps", "fusion") for k, v in want[d][group].items()}
            else:
                assert list(cards[:n]) == drawn[d * size:(d + 1) * size]
            assert not any(cards[n:])
            for c in cards[:n]: own[c] += 1
        assert list(now[6:0x806]) == own and now[0x1410:] == bytes(save[0x1410:])
        g.w(SAVE + 0x806, b"\x03" * 0x800)
        for d in range(3): assert g.call(0x8085758, d) & 0xFF == 0        # the game itself accepts the decks


def test_view():
    cards = [MAIN[i * 5] for i in range(60)] + FUSION[:20]
    g = Game(); g.deck(0, cards); g.open().keys("DOWN A A A START A DOWN A")
    seen = []
    for _ in range(90):
        seen += [t for x, y, s, t in g.texts if x == 32]; g.keys("DOWN")
    assert len(set(seen)) == 80


for name, test in list(globals().items()):
    if name.startswith("test_") and (len(sys.argv) < 3 or name[5:] in sys.argv[2:]):
        test()
        print("PASS", name[5:], flush=True)
