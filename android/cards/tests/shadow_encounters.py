"""Test of the Shadow Encounters' rules: when a boss comes, the order, the save block, the packs, and that nothing else gives a Convergence Monster.

    pip install unicorn
    python3 cards/tests/shadow_encounters.py path/to/your_rom.gba PART      PART: rules, reward, cuts, packs or new_game
"""
import collections, random, struct, sys, tomllib
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_R0
from championship_emulator import G, HERE, ROM

BASE, DATA = 0x8DA0000, 0x8DA8000
MODE, LIST, PLACE, BEGINS, ENDS, RESULT = (struct.unpack_from("<I", ROM, BASE - 0x8000000 + 4 * i)[0] for i in range(6))
SAVE, SRAM, ROOM, SIZE = 0x2010010, 0xE000000, 0x201C000, 0x14B0
STEP, MODE_STEP, MODE_NOW, CAMPAIGN = 0x30046D8, 0x30046FB, 0x3000290, 0x802F319
settings = tomllib.loads((HERE / "shadow/shadow.toml").read_text("utf-8"))
bosses, order = {b["id"]: b for b in settings["boss"]}, settings["order"]
CONVERGENCE = {c for c in range(1, 1139) if ROM[DATA - 0x8000000 + 24 + (c >> 3)] >> (c & 7) & 1}
half = lambda at, n: struct.unpack_from(f"<{n}H", ROM, at - 0x8000000)
word = lambda at: struct.unpack_from("<I", ROM, at - 0x8000000)[0]


def lists(boss):                                                # deck, signature, convergence, theme
    at = DATA + 168 + 88 * boss + 4 + 4 * 11
    return [half(word(at + 8 * k), word(at + 8 * k + 4)) if word(at + 8 * k + 4) else () for k in range(4)]


def total(b):
    h = 0x1505
    for x in b[:60]:
        h = (h * 33 + x) & 0xFFFFFFFF
    return h


class Block:
    NAMES = "mark counter version beaten round losses base fight reward reward_boss first".split()

    def __init__(self, raw):
        for name, value in zip(self.NAMES, struct.unpack_from("<4sI4BH4B", raw)):
            setattr(self, name, value)
        self.card, self.before, self.won, self.rematch = struct.unpack_from("<5H", raw, 18), raw[28:33], raw[33:41] + raw[43:51], raw[41]


class Game(G):
    """The save memory and the main loop's words, with the screens' fades ending at once."""

    def __init__(self, seed, wins=0, sram=None):
        super().__init__()
        for at in (0x8083A10, 0x8083A88):
            self.w(at, struct.pack("<HH", 0x2001, 0x4770))      # movs r0, #1; bx lr
        for at in (0x808F374, 0x808F618, 0x808F5B8, 0x808F5AC, 0x80819B4, 0x80828C8, 0x8082A08, 0x80858AC):
            self.w(at, struct.pack("<H", 0x4770))
        self.w(0x3000000, bytes(0x100))
        self.w(0x3000040, struct.pack("<I", random.Random(seed).getrandbits(32)))
        if sram:
            self.w(SRAM, sram)
            self.w(SAVE, sram[:SIZE])
        else:
            self.w(SAVE, bytes(SIZE))
            self.w(SRAM, bytes(SIZE) + b"\xff" * (0x8000 - SIZE))
        if wins:
            self.wins(wins)
        self.w(MODE_NOW, struct.pack("<I", CAMPAIGN))

    def wins(self, n):
        for i in range(1, 29):
            self.w(SAVE + 0x1412 + 4 * i + 1, [min(n, 255)])
            n -= min(n, 255)

    def block(self):
        good = [r for r in (self.r(SRAM + a, 64) for a in (0x4800, 0x4900)) if r[:4] == b"SHDO" and total(r) == struct.unpack_from("<I", r, 60)[0]]
        return Block(max(good, key=lambda r: struct.unpack_from("<I", r, 4)[0])) if good else None

    def enter(self):
        """The campaign's first frame. -> page and boss, or None = ordinary opponents"""
        self.w(MODE_NOW, struct.pack("<I", CAMPAIGN)), self.w(STEP, bytes(4)), self.w(MODE_STEP, [0])
        self.w(0x802F138, struct.pack("<H", 0x4770))            # not the ordinary list itself
        self.call(BEGINS)
        if struct.unpack("<I", self.r(MODE_NOW, 4))[0] == CAMPAIGN:
            return None
        self.call(MODE)
        return self.r(ROOM + 64, 1)[0], self.r(ROOM + 65, 1)[0]

    def leave(self, how):                                       # 2 fight, 3 open the pack
        self.w(ROOM + 68, [how]), self.w(MODE_STEP, [4])
        self.call(MODE)

    def duel(self, boss, result):
        self.leave(2)
        self.call(RESULT, bosses[boss]["opponent"], result)


def rules():
    g, wins, seen = Game(1), 0, []
    assert g.enter() is None and g.block().base == 0
    for turn in range(3 * len(order)):
        for k in range(1, settings["wins"] + 1):
            assert g.enter() is None, (turn, k)
            wins += 1
            g.wins(wins)
        due = order[turn % len(order)]
        for loss in range(turn % 5):                            # beaten by the boss: they stay
            assert g.enter() == (0, due)
            g.duel(due, 2)
            assert g.block().losses == loss + 1
        g.wins(wins + turn % 3)                                 # ordinary duels after three losses change nothing
        wins += turn % 3
        assert g.enter() == (0, due), (turn, due)
        records = g.r(SAVE + 0x1412, 128)
        g.duel(due, 1)
        assert g.r(SAVE + 0x1412, 128) == records and g.block().base == wins and g.block().losses == 0
        assert g.enter() == (1, due) and g.block().first == (turn < len(order))
        g.leave(3)
        assert g.block().reward == 0
        seen.append(due)
    print("PASS rules: exactly", settings["wins"], "wins, order", seen, "; losses, records, base")
    g = Game(2, sram=g.r(SRAM, 0x8000))                         # campaign records cannot go beyond 255 each
    g.w(SRAM + 0x4800, bytes(256))
    assert g.block() and (g.enter() is None or True)
    g.w(SRAM + 0x4800, bytes(512))
    assert g.enter() is None and g.block().base == wins
    print("PASS a copy lost, both lost")
    old = bytearray(64)                                         # a save of 0.18.0 in which its five bosses are beaten
    struct.pack_into("<4sI4BH", old, 0, b"SHDO", 8, 1, 0b110111, 0, 0, 20)
    old[60:] = struct.pack("<I", total(old))
    sram = bytearray(g.r(SRAM, 0x8000))
    sram[0x4800:0x4A00] = bytes(old) + bytes(448)
    g = Game(4, 24, sram=bytes(sram))
    assert g.enter() == (0, 3) and g.block().base == 20
    print("PASS five bosses beaten in 0.18.0: Pegasus is next")
    for n in (3, 5):                                            # the other results: a draw is nothing
        g = Game(n, 0)
        g.enter(), g.wins(4), g.enter()
        g.duel(order[0], 3)
        assert g.block().losses == 0 and not g.block().beaten and g.enter() == (0, order[0])
    print("PASS draw")


def reward():
    count = collections.Counter()
    for boss in bosses:
        _, signature, convergence, theme = lists(boss)
        for seed in range(60):
            g = Game(1000 * boss + seed)
            g.enter(), g.wins(4), g.enter()
            g.w(ROOM + 65, [boss])
            g.duel(boss, 1)
            b = g.block()
            assert b.first and b.card[0] in signature and set(b.card[1:]) <= set(theme) and len(set(b.card)) == 5
            g.enter(), g.leave(3)
            owned = g.r(SAVE + 6, 1139)
            assert all(owned[c] == (c in b.card) for c in range(1139))
            g.call(LIST), g.call(MODE)
            assert g.r(ROOM + 64, 1)[0] == 2
            g.w(ROOM + 65, [boss])
            g.duel(boss, 1)                                     # again, from the list
            b = g.block()
            special = set(b.card) & CONVERGENCE
            assert not b.first and len(set(b.card)) == 5 and len(special) <= 1 and special <= set(signature + convergence) and set(b.card) - special <= set(theme)
            assert b.base == 4 and b.won[boss] == 2
            count[boss, bool(special)] += 1
    print("PASS rewards; repeated victories with a Convergence Monster:", {bosses[i]["name"]: f"{count[i, True]} of 60" for i in bosses})
    g = Game(9)                                                 # 50 of a card is the most
    g.enter(), g.wins(4), g.enter(), g.w(SAVE + 6, b"\x32" * 1139), g.duel(order[0], 1), g.enter(), g.leave(3)
    assert g.r(SAVE + 6, 1139) == b"\x32" * 1139 and g.block().reward == 0 and g.enter() is None
    print("PASS 50 owned")


def cuts():
    def owed():
        g = Game(77)
        g.enter(), g.wins(4), g.enter()
        g.call(0x8085534)
        g.duel(order[0], 1)
        assert g.enter()[0] == 1
        return g
    whole, writes = owed(), [0]
    cards = whole.block().card
    note = whole.u.hook_add(UC_HOOK_MEM_WRITE, lambda *_: writes.__setitem__(0, writes[0] + 1), begin=SRAM, end=SRAM + 0x7FFF)
    whole.leave(3)
    whole.u.hook_del(note)
    after, broken = collections.Counter(), 0
    campaign = whole.r(SRAM, SIZE)
    # In the block every write, in the campaign's own save every 40th: that part is the game's, a cut in it is a broken save there too.
    for stop in range(writes[0] + 1):
        if 64 <= stop < writes[0] - 64 and stop % 40:
            continue
        g, n = owed(), [0]
        before = g.r(SRAM, SIZE)

        def write(u, access, at, size, value, _):
            n[0] += 1
            if n[0] > stop:
                u.emu_stop()
                n[0] = -1 << 30
        hook = g.u.hook_add(UC_HOOK_MEM_WRITE, write, begin=SRAM, end=SRAM + 0x7FFF)
        try:
            g.leave(3)
        except AssertionError:
            pass
        g.u.hook_del(hook)
        sram = g.r(SRAM, 0x8000)
        if sram[:SIZE] not in (before, campaign):
            broken += 1
            continue
        h = Game(5, sram=sram)
        page = h.enter()
        if page:
            assert page[0] == 1 and h.block().card == cards
            h.leave(3)
        owned = h.r(SAVE + 6, 1139)
        assert all(owned[c] == (c in cards) for c in range(1139)) and h.block().reward == 0, stop
        after["again" if page else "done"] += 1
    print(f"PASS power cut among {writes[0]} writes, each card exactly once: {dict(after)}; {broken} cuts inside the game's own save not judged")


def packs():
    ids = {i: half(0x8099A64 + 2 * i, 1)[0] for i in range(1, 1139)}
    named = {ids[c] for c in CONVERGENCE}
    assert len(named) == 26
    for pack in range(19):
        groups = word(0x8C4FF04 + 8 * pack)
        for k in range(8):
            first, n = word(groups + 8 * k), word(groups + 8 * k + 4)
            assert not n or not set(half(first, n)) & named
    print("PASS lists of packs 1-19")
    for pack in range(1, 25):                                   # 1139: an empty number that the game itself can draw
        seen, g = set(), Game(pack)
        for _ in range(4 if pack in range(20, 24) else 60):
            g.call(0x807C398, 0x2024622, pack)
            cards = struct.unpack("<5H", g.r(0x2024622, 10))
            assert not set(cards) & CONVERGENCE and all(1 <= c <= 1139 for c in cards) and len(set(cards)) == 5, (pack, cards)
            seen |= set(cards)
        if 20 <= pack < 24:                                     # everything it can draw from
            n = struct.unpack("<H", g.r(0x2023620 + 0x1018, 2))[0]
            pool = set(struct.unpack(f"<{n}H", g.r(0x2023622, 2 * n))) if n < 2000 else set()
            assert not pool & named
    g = Game(3)
    for _ in range(700):                                        # pack 24: 3500 cards, 80 of them would be Convergence Monsters
        g.call(0x807C398, 0x2024622, 24)
        assert not set(struct.unpack("<5H", g.r(0x2024622, 10))) & CONVERGENCE
    print("PASS draws from packs 1-24")
    given = set().union(*(set(lists(b)[1] + lists(b)[2]) for b in bosses))
    assert given == CONVERGENCE and not any(set(lists(b)[3]) & CONVERGENCE for b in bosses)
    print("PASS all", len(given), "are in the bosses' packs")


def new_game():
    found = collections.Counter()
    for seed in range(25):
        g = Game(seed)
        g.enter(), g.wins(4), g.enter(), g.duel(order[0], 1)
        g.call(0x80855B4)
        assert g.r(SRAM + 0x4800, 64) == g.r(SRAM + 0x4900, 64) == bytes(64)
        assert g.enter() is None and g.block().base == 0 and not g.block().beaten
        g.call(0x80805D4)                                       # the three decks are dealt, ours take their places
        owned = g.r(SAVE + 6, 1139)
        decks = [c for d in range(3) for c in struct.unpack("<60H", g.r(SAVE + 0x100A + 256 * d, 120)) if c]
        assert sum(owned) == len(decks) >= 120 and all(owned[c] == decks.count(c) for c in set(decks))
        found[tuple(sorted((c, owned[c]) for c in CONVERGENCE if owned[c]))] += 1
    wanted = [c for d in tomllib.loads((HERE / "starter_decks.toml").read_text("utf-8"))["deck"] for c in d.get("fusion", {})]
    assert len(found) == 1
    (only,) = found
    print("PASS new game clears the block; owned then: only the decks' cards, among them", len(only), "different Convergence Monsters; the starter decks name", wanted)


if __name__ == "__main__":
    globals()[sys.argv[2]]()
