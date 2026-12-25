"""Test of the Duelist Cup, shadow/cup.c: the draw, the four rounds, the save block, a duel that is left, the prize.

    pip install unicorn
    python3 cards/tests/duelist_cup.py path/to/your_rom.gba PART            PART: cups or cuts
"""
import collections, random, struct, sys
from unicorn import UC_HOOK_MEM_WRITE
import shadow_encounters as E
from shadow_encounters import BASE, CONVERGENCE, MODE_NOW, MODE_STEP, RESULT, ROM, ROOM, SAVE, SIZE, SRAM, STEP, bosses, lists, total

OPEN, MODE = struct.unpack_from("<2I", ROM, BASE - 0x8000000 + 40)
THEMES = set().union(*(lists(b)[3] for b in bosses))
FIGHT, PACK, SHOW, AGAIN = 2, 3, 10, 11


class Cup:
    def __init__(self, raw):
        self.raw, self.counter = raw, struct.unpack_from("<I", raw, 4)[0]
        self.fight, self.reward, self.titles = raw[9:12]
        self.who, (self.played, self.second), self.card = raw[12:28], struct.unpack_from("<2H", raw, 28), struct.unpack_from("<5H", raw, 32)

    def rounds(self):
        """The bracket worked out anew: for each round its places (opponent, None = open), and the results."""
        places, bit, out = list(self.who), 0, []
        while len(places) > 1:
            out.append(places)
            after = []
            for a, b in zip(places[::2], places[1::2]):
                after.append((b if self.second >> bit & 1 else a) if self.played >> bit & 1 else None)
                assert after[-1] is None or None not in (a, b)
                bit += 1
            places = after
        return out, places[0]


class Game(E.Game):
    def cup(self):
        good = [r for r in (self.r(SRAM + a, 64) for a in (0x4A00, 0x4B00)) if r[:4] == b"DCUP" and total(r) == struct.unpack_from("<I", r, 60)[0]]
        return Cup(max(good, key=lambda r: struct.unpack_from("<I", r, 4)[0])) if good else None

    def visit(self):                                            # -> page: 0 table, 1 opponent, 2 prize
        self.w(MODE_STEP, [0]), self.w(STEP, bytes(4))
        self.call(OPEN), self.call(MODE)
        return self.r(ROOM + 64, 1)[0]

    def go(self, how):
        self.w(ROOM + 67, [how]), self.w(MODE_STEP, [4])
        self.call(MODE)

    def play(self, how):
        self.go(FIGHT)
        who = self.cup().fight
        assert who and self.r(0x30046F0, 1)[0] >> 1 & 31 == who
        if how:
            self.call(RESULT, who, how)
        return who


def cups():
    met, results, prizes, champions = collections.defaultdict(set), collections.Counter(), collections.Counter(), collections.Counter()
    chance = random.Random(6)
    titles = 0
    g = Game(1)
    campaign, encounters = g.r(SAVE, SIZE), g.r(SRAM + 0x4800, 0x200)
    for n in range(400):
        if n % 100 == 50:
            g = Game(n, sram=g.r(SRAM, 0x8000))                 # switched off and on
        assert g.visit() == 0
        cup = g.cup()
        assert cup.played == cup.second == 0 and cup.who[0] == 0 and len(set(cup.who)) == 16 and all(1 <= w <= 28 for w in cup.who[1:])
        band = [0] + [1 if w < 11 else 2 if w < 20 else 3 for w in cup.who[1:]]
        assert band[1] == 1 and sorted(band[2:4]) == [1, 2] and sorted(band[4:8]) == [1, 2, 2, 3] and sorted(band[8:]) == [1, 1, 2, 2, 3, 3, 3, 3]
        for r in range(4):
            while True:
                before = g.cup()
                how = chance.choices((1, 2, 3, 0), (75, 10, 10, 5))[0]      # 0: the duel is left
                who = g.play(how)
                assert before.rounds()[0][r][:2] == [0, who]
                met[r].add(who)
                page = g.visit()
                cup = g.cup()
                assert cup.fight == 0 and cup.who == before.who and cup.played & before.played == before.played and cup.second & before.played == before.second
                if how != 3:
                    break
                assert cup.played == before.played
            results[how] += 1
            rounds, winner = cup.rounds()
            if how != 1:
                assert winner and cup.played == 0x7FFF and page == 0 and not cup.reward and rounds[r + 1][0] == who if r < 3 else winner == who
                break
            assert cup.played == (0xFF, 0xFFF, 0x3FFF, 0x7FFF)[r]
        champions[winner] += 1
        if not winner:
            titles += 1
            assert page == 2 and cup.reward == 1 and len(set(cup.card)) == 5 and set(cup.card) <= THEMES and not set(cup.card) & CONVERGENCE
            owned = g.r(SAVE + 6, 1139)
            fresh = sum(not owned[c] for c in cup.card)
            prizes[fresh] += 1
            g.go(PACK)
            assert struct.unpack("<5H", g.r(0x2023620 + 0x1002, 10)) == cup.card
            assert all(b - a == (c in cup.card) for c, (a, b) in enumerate(zip(owned, g.r(SAVE + 6, 1139))))
            assert g.visit() == 0 and not g.cup().reward
        assert g.cup().titles == min(titles, 255)
        g.go(AGAIN)
    now = g.r(SAVE, SIZE)                                       # its last two bytes are its checksum
    assert now[:6] == campaign[:6] and now[6 + 1139:-2] == campaign[6 + 1139:-2] and g.r(SRAM + 0x4800, 0x200) == encounters
    print("PASS 400 cups: draw, rounds, replayed draws, duels left, prize;", dict(results), "; cups won", titles, "; new cards in a prize", dict(prizes))
    print("PASS campaign, its records and the Shadow Encounters unchanged but for the cards; opponents met by round", [len(met[r]) for r in range(4)])
    odds = [data for data in ROM[E.DATA - 0x8000000 + 168 + 16 * 88:][:29]]
    assert odds[0] == 0 and odds[28] == 86 and min(odds[1:]) == 20
    wins = lambda a, b: sum(champions[i] for i in range(a, b))
    print("champions among the others: 1-10", wins(1, 11), " 11-19", wins(11, 20), " 20-28", wins(20, 29))
    raw = [bytearray(g.r(SRAM + a, 64)) for a in (0x4A00, 0x4B00)]
    good = g.cup().raw
    newest = 0 if bytes(raw[0]) == good else 1
    for i in range(64):                                         # any byte of the newest copy damaged: the older one is used
        h = Game(3, sram=g.r(SRAM, 0x8000))
        h.w(SRAM + (0x4A00, 0x4B00)[newest] + i, [good[i] ^ 0x55])
        h.visit()
        assert h.cup().raw == bytes(raw[1 - newest])
    h.w(SRAM + 0x4A00, bytes(0x200))
    assert h.visit() == 0 and h.cup().titles == 0
    h.call(0x80855B4)
    assert h.r(SRAM + 0x4800, 64) + h.r(SRAM + 0x4900, 64) + h.r(SRAM + 0x4A00, 64) + h.r(SRAM + 0x4B00, 64) == bytes(256)
    print("PASS damaged and lost copies, new game")


def cuts():
    """The power goes while the prize is written: every card exactly once."""
    g = Game(5)
    g.call(0x8085534)
    g.visit()
    for _ in range(4):
        g.play(1), g.visit()
    start, cards = g.r(SRAM, 0x8000), g.cup().card
    writes = [0]
    note = g.u.hook_add(UC_HOOK_MEM_WRITE, lambda *_: writes.__setitem__(0, writes[0] + 1), begin=SRAM, end=SRAM + 0x7FFF)
    g.go(PACK)
    g.u.hook_del(note)
    done, after, broken = g.r(SRAM, SIZE), collections.Counter(), 0
    for stop in range(writes[0] + 1):
        if 64 <= stop < writes[0] - 64 and stop % 40:
            continue
        g, n = Game(5, sram=start), [0]
        g.visit()

        def write(u, access, at, size, value, _):
            n[0] += 1
            if n[0] > stop:
                u.emu_stop()
                n[0] = -1 << 30
        hook = g.u.hook_add(UC_HOOK_MEM_WRITE, write, begin=SRAM, end=SRAM + 0x7FFF)
        try:
            g.go(PACK)
        except AssertionError:
            pass
        g.u.hook_del(hook)
        sram = g.r(SRAM, 0x8000)
        if sram[:SIZE] not in (start[:SIZE], done):
            broken += 1
            continue
        h = Game(6, sram=sram)
        page = h.visit()
        if page == 2:
            assert h.cup().card == cards
            h.go(PACK)
        owned = h.r(SAVE + 6, 1139)
        assert all(owned[c] == (c in cards) for c in range(1139)) and not h.cup().reward and h.cup().titles == 1, stop
        after["again" if page else "done"] += 1
    print(f"PASS power cut among {writes[0]} writes, each card exactly once: {dict(after)}; {broken} cuts inside the game's own save not judged")


if __name__ == "__main__":
    {"cups": cups, "cuts": cuts}[sys.argv[2]]()
